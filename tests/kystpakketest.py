from _env import GAME, boot
# The coast's pack out of the page (VK2, steg 341, tools/oppstart/kystdel.mjs, ui/11-boot.js coastGet): it comes after the scripts are
# read. Late, broken or not at all, the game starts with the whole coast or says that it did not start, and the save is as it was.
import asyncio, json, os
from playwright.async_api import async_playwright

ok = lambda c: 'OK  ' if c else 'FEIL'
READY = "typeof SIMREADY !== 'undefined' && SIMREADY === true"
COAST = "({id:COAST_IN.id, ports:PORTS.length, rb:RORBUER.length, lights:SEAMARKS.lights.length, lp:SEAMARKS.lights.every(l => l.lp), ru:RU.ok, g3:typeof G3 === 'object'})"

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        async def side():
            pg = await b.new_page(viewport={'width': 900, 'height': 700}, locale='nb-NO'); pg.errs = []; pg.on('pageerror', lambda e: pg.errs.append(str(e)[:200])); return pg
        PK, asked = '**/data/kyst-*.bin', []
        # as it is
        pg = await side(); pg.on('request', lambda r: asked.append(r.url.split('/')[-1]) if '/data/kyst-' in r.url else None)
        try: await asyncio.wait_for(boot(pg), 45)
        except (Exception, asyncio.TimeoutError): print(ok(False), 'the game starts', pg.errs[:3]); await b.close(); return
        whole = await pg.evaluate(COAST)
        print(ok(whole['id'] == 'norge' and whole['ports'] > 300 and whole['rb'] > 50 and whole['lp'] and whole['ru'] and not pg.errs), 'the coast is in when the game stands', whole, pg.errs[:3])
        print(ok(len(asked) == 2 and len(set(asked)) == 2), 'each pack is fetched once, the preload is the one the start uses', asked)
        # the error list's map of the page (srcMapStr) still names the source's own line for the code right after the pack
        fn = 'function onCoast('; src = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'src/js/core/01-world.js')
        true = next(i for i, l in enumerate(open(src, encoding='utf-8'), 1) if l.startswith(fn))
        said = await pg.evaluate("(async fn => { const u = location.origin + location.pathname, l = (await (await fetch(u)).text()).split('\\n').findIndex(x => x.startsWith(fn)) + 1; return srcMapStr(u + ':' + l + ':1'); })", fn)
        print(ok(said == 'core/01-world.js:%d:1' % true), 'the error list points at the right line after the pack', said, true)
        await pg.evaluate("(() => { S.boatName = 'Prøve'; S.cash = 54321; save(); window.removeEventListener('pagehide', save); window.save = () => {}; })()")
        raw = await pg.evaluate('localStorage.getItem(KEY)')
        # late: the page's scripts, the 3D view's among them, are read long before it
        async def late(r): await asyncio.sleep(4); await r.continue_()
        await pg.route(PK, late); await pg.reload(); await pg.wait_for_timeout(2500)
        mid = await pg.evaluate("({d:COAST_IN.d, S:typeof S === 'undefined' ? null : S, boot:booting()})")
        await pg.evaluate("for (const e of ['resize', 'focus', 'online', 'pagehide']) window.dispatchEvent(new Event(e)); document.dispatchEvent(new Event('visibilitychange'))")
        await pg.wait_for_function(READY, timeout=40000); r = await pg.evaluate(COAST)
        print(ok(mid['d'] is None and not mid['S'] and mid['boot'] and r == whole and not pg.errs), 'four seconds late: the start waits, and the coast is the same', {'mid': mid}, pg.errs[:3])
        await pg.unroute(PK)
        # broken twice (a short answer, an error), then whole
        n = {'n': 0}
        async def broken(r):
            n['n'] += 1
            if n['n'] == 1: await r.fulfill(status=200, body='<html>logg inn</html>')
            elif n['n'] == 2: await r.fulfill(status=503, body='')
            else: await r.continue_()
        # (and the wrong answer kept for good, as the app's service worker does, is let go: it would be given first at every later start)
        await pg.evaluate("(async () => { const c = await caches.open('kyst-data'); await c.put(document.querySelector('link[href*=\"kyst-norge\"]').href, new Response('<html>logg inn</html>')); })()")
        await pg.route('**/data/kyst-norge-*.bin', broken); await pg.reload(); await pg.wait_for_function(READY, timeout=40000); r = await pg.evaluate(COAST)
        print(ok(n['n'] >= 3 and r == whole and not pg.errs), 'a wrong answer and an error are fetched again, and the game starts whole', n, pg.errs[:3])
        kept = await pg.evaluate("caches.open('kyst-data').then(c => c.keys()).then(k => k.map(q => q.url.split('/').pop()))")
        print(ok(not kept), 'the wrong answer is not kept for the next start', kept)
        await pg.unroute('**/data/kyst-norge-*.bin')
        # never: the game says so, and the save lies as it was
        raw = await pg.evaluate("(() => { window.removeEventListener('pagehide', save); window.save = () => {}; return localStorage.getItem(KEY); })()")
        async def gone(r): await r.fulfill(status=404, body='')
        await pg.route(PK, gone); await pg.reload(); await pg.wait_for_selector('#bfRetry', timeout=40000)
        r = await pg.evaluate("({d:COAST_IN.d, ports:PORTS.filter(q => q.coastal).length, text:document.getElementById('modal').innerText.replace(/\\s+/g, ' '), S:typeof S === 'undefined' ? null : S, raw:localStorage.getItem(KEY)})")
        same = r.pop('raw') == raw
        print(ok(r['d'] is None and r['ports'] == 0 and not r['S'] and same and 'Spillet startet ikke' in r['text'] and 'Prøv igjen' in r['text']), 'it never comes: no half coast, the game says so, the save is as it was', r, same)
        await pg.unroute(PK); await pg.click('#bfRetry'); await pg.wait_for_function(READY, timeout=40000); r = await pg.evaluate("({c:%s, name:S.boatName, cash:S.cash})" % COAST)
        print(ok(r['c'] == whole and r['name'] == 'Prøve'), '«Prøv igjen» starts the same game when the net is back', {'name': r['name'], 'cash': r['cash']})
        print('errors:', pg.errs[:4]); await b.close()
asyncio.run(main())
