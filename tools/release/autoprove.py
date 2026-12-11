#!/usr/bin/env python3
"""The build that is about to go to the players, tried where it is served (live-drift fase 4, 18.11.2026; Jonas: «Verifisering av nøyaktig
det bygget som skal ut (main + rettingen) på test.detstorebla.no/auto/ inkludert oppstartstest og den nye testen før produksjon endres»).

.github/workflows/autofix.yml uploads the build of slipp/auto-<PR> (main + the fix, built as for the production) to /srv/detstorebla/auto,
then runs this against https://test.detstorebla.no/auto/:

1. version.json there is the build's own (the files reached what is served, through Caddy, compressed as the players get them);
2. the game starts from that address as a new player's does: Father's letter, «Hvor står fars naust?», «Ta over båten», the map in
   (SIMREADY), the clock stepping (within 60 s), and no page error. It opens with #nocloud, so it calls nothing in the database but
   the shared clock's time (sp_now, a read), and with the tests' seed and calm off. Not with #notut: the game takes that on localhost
   only, so the real address shows a player's first screens whatever the address says (steg 225).

The fix's own tests and the boot test run on the same bytes in the workflow (KYST_DIST=dist-pwa python3 tests/run.py smoke …).
Prints OK or FEIL lines (as the tests do) and exits 0 when all hold, 1 when not.

    python3 tools/release/autoprove.py https://test.detstorebla.no/auto/ dist-pwa/version.json
"""
import asyncio, json, os, sys, time, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'tests'))


def check(ok, what, extra=''):
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + json.dumps(extra, ensure_ascii=False, default=str)[:300]) if extra != '' else ''), flush=True)
    return ok


def served_version(base, tries=24):
    for _ in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(base + 'version.json?t=%d' % time.time(), headers={'User-Agent': 'autoprove', 'Cache-Control': 'no-cache'}), timeout=15) as r:
                return json.load(r)
        except Exception: time.sleep(5)
    return {}


# The first screens as a player meets them, each with the wait that tells it has come. «#notut» (the tests' way past them) is taken only
# on localhost (ui/08-actions.js NOTUT: a player cannot skip the first trip), so on the real address it did nothing: every trial from
# 22.11.2026 to 11.12.2026 stopped waiting 90 s for «Ta over båten» behind Father's letter (steg 225). The trial goes the player's way.
STEPS = [
    ("Father's letter (the envelope, #ltEnv)", "#ltEnv", 90000),
    ("the letter read («Ta over», #ltGo)", "#ltGo.on", 60000),
    ("«Hvor står fars naust?» with a place chosen (#stGo)", "#stGo", 90000),
    ("«Ta over båten» (#obGo)", "#obGo", 90000),
]


async def start(base, args=()):
    """Opens the game at base as a new player and returns what it saw. 'stopped' names the step it did not get past (None: all)."""
    from playwright.async_api import async_playwright
    import _env   # (the tests' guards: nothing reaches a live database from here)
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', *args])
        pg = await br.new_page(viewport={'width': 900, 'height': 700}); errs = []; calls = []
        r = {'stopped': None, 'why': '', 't0': None, 't1': None, 'errs': errs, 'db': calls, 'meta': ''}
        pg.on('pageerror', lambda e: errs.append(str(e)))
        # the shared clock's time (sp_now, a read of the server's time and nothing else) is the one call to the database a game with
        # #nocloud still makes; any other would be a fault here
        pg.on('request', lambda q: calls.append(q.url) if 'supabase' in q.url and not q.url.endswith('/rpc/sp_now') else None)
        pg.set_default_timeout(120000)
        step = 'the page (index.html)'
        try:
            await pg.goto(base + 'index.html#qfix,seed=1,ro0,nocloud')
            r['meta'] = await pg.evaluate("(document.querySelector('meta[name=dsb-version]') || {}).content || ''")
            for step, sel, ms in STEPS:
                await pg.wait_for_selector(sel, state='visible', timeout=ms)
                await pg.wait_for_timeout(300); await pg.click(sel)
            step = 'the game after «Ta over båten» (S.intro)'
            await pg.wait_for_function("S.intro === true && document.getElementById('modal').hidden", timeout=30000)
            step = 'the map in (SIMREADY)'
            await pg.wait_for_function('SIMREADY === true', timeout=90000)
            step = 'the clock stepping within 60 s (S.t)'
            r['t0'] = await pg.evaluate('S.t')
            await pg.wait_for_function('S.t !== %s' % json.dumps(r['t0']), timeout=60000, polling=1000)
            r['t1'] = await pg.evaluate('S.t')
        except Exception as e:
            r['stopped'] = step; r['why'] = (str(e).strip().splitlines() or [type(e).__name__])[0][:200]
        await br.close()
        r['errs'] = errs[:3]; r['db'] = calls[:3]
        return r


def main():
    if len(sys.argv) < 3: print(__doc__); return 2
    base = sys.argv[1].rstrip('/') + '/'
    want = json.load(open(sys.argv[2]))
    got = served_version(base)
    ok = check(got.get('v') == want.get('v') and not got.get('ch'), 'the address serves the build that goes out', {'served': got, 'built': want})
    if ok:
        r = asyncio.run(start(base))
        ok &= check(not r['stopped'], 'the game starts from that address as a new player\'s: the letter, the place, «Ta over båten», the map in' + (' (stopped at: %s)' % r['stopped'] if r['stopped'] else ''), r['why'])
        ok &= check(r['t0'] is not None and r['t1'] is not None and r['t1'] > r['t0'], 'its clock steps', [r['t0'], r['t1']])
        ok &= check(not r['errs'], 'no page error', r['errs'])
        ok &= check(r['meta'] == want.get('v'), 'the page is the build that goes out (its dsb-version)', r['meta'])
        ok &= check(not r['db'], 'it called nothing in the database but the clock\'s time (#nocloud)', r['db'])
    print('AUTO HOLDER' if ok else 'AUTO STOPPET')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
