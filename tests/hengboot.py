"""The time away at the start played without a hang (klynge:38184905, 01.12.2026). The error list still had «Heng: spillet sto stille
i 5–30 s · kart» with the trace [0,"start"],[18.2,"catchup",14506,20160]: a game opened after two weeks away played all of it
(catchUp, two weeks of game minutes) in one stretch on the main thread at the start (ui/11-boot.js bootGame), 14.5 s on a phone. The
tick already played the time away in bits of 250 ms (tests/hengkart.py, a tab that slept); the start now does the same, and what is
left waits in CATCH_LEFT for the tick, so the page answers between the bits, and all of it is still played.
Checks, in the chart view, CPU 4x, the world's clock on (#world), for a save two weeks behind the world's clock, reloaded:
  1. the catch-up at the start holds the main thread under 1 s in one stretch (the trace's «catchup» ms)
  2. the longest stall of a 50 ms timer after the start while the time away is played is under 2 s (the hang message starts at 5 s)
  3. all the time away is played (S.t at the world's minute, CATCH_LEFT 0) within 120 s, and the time away is closed (awayEnd: AWAYR null, the card «Mens du var borte»)
  4. no page errors
KYST_LITE=1 python3 tests/hengboot.py. Prints OK or FEIL."""
import os, asyncio, json
from _env import GAME, boot
from playwright.async_api import async_playwright

AWAY_MIN = int(os.environ.get('HENG_MIN', str(14 * 24 * 60)))
URL = (GAME if 'no3d' in GAME else GAME.replace('#notut', ',no3d#notut')) + '#world'

# from the page's first script: a 50 ms timer that keeps the longest stall once the game's simulation is up (SIMREADY), counted from
# its first round after that, so the building of the game before it is not counted, only what comes after
WATCH = """(() => {
  let last = 0, armed = false; window.__heng = {max:0, n:0};
  setInterval(() => { const n = performance.now(); let up = false; try { up = typeof SIMREADY !== 'undefined' && !!SIMREADY; } catch (e){}
    if (!up) return; if (armed){ window.__heng.max = Math.max(window.__heng.max, n - last); window.__heng.n++; } armed = true; last = n; }, 50);
})()"""

WAIT = """(() => new Promise(res => { const t0 = performance.now();
  const done = () => { const over = performance.now() - t0 > 120000;
    if ((CATCH_LEFT === 0 && worldT() - S.t <= 2) || over){ res({over, behind:worldT() - S.t, left:CATCH_LEFT, wall:Math.round(performance.now() - t0), maxGap:Math.round(window.__heng.max), n:window.__heng.n,
        spor:DSB_ERRTRAP.spor().filter(e => e[1] === 'catchup'), kart:!G3.isActive(), away:AWAYR === null && !FS_AWAY}); }
    else setTimeout(done, 100); };
  done(); }))()"""


def check(ok, what, extra=''):
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + json.dumps(extra, ensure_ascii=False)) if extra != '' else ''), flush=True)


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch()
        ctx = await br.new_context(viewport={'width': 800, 'height': 1280}); pg = await ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg, URL); await pg.wait_for_timeout(1500)
        # a started game, two weeks behind the world's clock, saved; the page closing must not save it again
        await pg.evaluate("(m => { S.t = worldT() - m; S.intro = true; S.boatName = S.boatName || 'Prøve'; save(); window.removeEventListener('pagehide', save); })(%d)" % AWAY_MIN)
        await pg.add_init_script(WATCH)
        cdp = await ctx.new_cdp_session(pg); await cdp.send('Emulation.setCPUThrottlingRate', {'rate': 4})
        await pg.reload(); await pg.wait_for_function("typeof SIMREADY !== 'undefined' && SIMREADY", timeout=300000)
        r = await pg.evaluate(WAIT)
        await cdp.send('Emulation.setCPUThrottlingRate', {'rate': 1})
        ms = max([e[2] for e in r['spor'] if len(e) > 2 and e[2] is not None] or [0])
        check(r['spor'] and ms < 1000, f'oppstarten etter {AWAY_MIN} spillminutter borte: innhentingen holder hovedtråden under 1 s i ett strekk', {'catchup_ms': ms, 'spor': r['spor'][:3]})
        check(r['kart'] and r['n'] > 0 and r['maxGap'] < 2000, 'kartet: siden står aldri stille i 2 s eller mer mens borte-tida spilles etter oppstarten', {'lengste_ms': r['maxGap'], 'runder': r['n'], 'kart': r['kart']})
        check(not r['over'] and r['left'] == 0 and r['behind'] <= 2 and r['away'], 'all borte-tida er spilt innen 120 s, og borte-kortet er laget (awayEnd)', {'ms': r['wall'], 'bak': r['behind'], 'igjen': r['left'], 'borte': r['away']})
        check(not errs, 'ingen sidefeil', errs[:3])
        await br.close()

asyncio.run(main())
