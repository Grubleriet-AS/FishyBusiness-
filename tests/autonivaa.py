"""Auto does not ping-pong between two levels (tilbakemelding #1169, 13.12.2026).

A device that holds 27 frames a second on High and 45 on Medium (a heavier scene in a harbour) went down after 4 s under 28, back up
after 30 s and 8 s over 40, down again 4 s later, and so on every half minute; each step rebuilds the terrain nets, the trees and the
rest at the new level, which is a stutter of its own (view3d/00-head.js qualTick). A level left again within a minute of climbing back
to it now doubles the wait before the next try (30 s, 60, 120, at most 240); a level that held, starts again at 30 s. qualTick is fed
the frame rate by hand from the level it is at. Prints OK/FEIL lines; 3D with GAME3D_MIN (logic, no picture)."""
import asyncio, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _env import GAME3D_MIN, boot
from playwright.async_api import async_playwright

ok = lambda c: 'OK  ' if c else 'FEIL'

RUN = """(() => { const D = G3._debug, Q = D.QUAL, keep = {fix:Q.fix, lvl:Q.lvl, cap:Q.cap, capT:Q.capT, q:S.settings.q3d}, R = {};
  let t = performance.now() + 1e6;
  // s seconds at 10 ticks a second, the frame rate by the level (fpsOf[lvl]); the times the level changed
  const run = (fpsOf, s) => { let n = 0, last = Q.lvl; for (let i = 0; i < s * 10; i++){ t += 100; D.qualTick(0.1, fpsOf[Q.lvl], t); if (Q.lvl !== last){ n++; last = Q.lvl; } } return n; };
  const start = () => { G3.quality('auto'); Q.fix = false; Q.lvl = 2; Q.cap = 2; Q.capT = -1e9; Q.bad = Q.good = 0; Q.upT = Q.hold = undefined; };
  try {
    start(); R.ping = run([60, 45, 27], 600);                                // 27 on High, 45 on Medium, ten minutes
    R.lvl = Q.lvl;
    start(); R.once = [run([60, 45, 20], 5), Q.lvl, run([60, 60, 60], 45), Q.lvl];   // a heavy moment, then light: back up after 30 s as before
    start(); run([60, 45, 27], 300); R.held = [run([60, 60, 60], 300), Q.lvl];       // the scene lighter again: back up within five minutes
    start(); run([60, 45, 20], 5); run([60, 60, 60], 45); run([60, 60, 60], 70);     // High held over a minute: the next drop waits 30 s again
    R.reset = [run([60, 45, 20], 5), Q.lvl, run([60, 60, 60], 45), Q.lvl];
  } finally { Q.fix = keep.fix; Q.lvl = keep.lvl; Q.cap = keep.cap; Q.capT = keep.capT; S.settings.q3d = keep.q; }
  return R; })()"""


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        pg = await (await br.new_context(viewport={'width': 1300, 'height': 900})).new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg, GAME3D_MIN.replace(',no3d', ''))
        await pg.wait_for_function("typeof G3 !== 'undefined' && G3.isActive && G3.isActive()", timeout=180000)
        await pg.wait_for_timeout(1500)
        r = await pg.evaluate(RUN); print(json.dumps(r))
        print(ok(r['ping'] <= 10), 'Auto, 27 b/s on High and 45 on Medium for ten minutes: at most 10 level changes, the waits 30, 60, 120, 240 s (was one every half minute, 33)', r['ping'])
        print(ok(r['once'] == [1, 1, 1, 2]), 'one heavy moment: down after 4 s, back up after 30 s and 8 s over 40, as before', r['once'])
        print(ok(r['held'][1] == 2), 'the scene lighter again after the ping-pong: back on High within five minutes', r['held'])
        print(ok(r['reset'] == [1, 1, 1, 2]), 'a level that held over a minute: the next drop waits 30 s again, not longer', r['reset'])
        print(ok(not errs), 'side errors', errs[:3])
        await br.close()

asyncio.run(main())
