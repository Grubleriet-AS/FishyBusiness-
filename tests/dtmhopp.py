"""The detail map's window when the boat is moved far while one is being made (klynge:d411dbac, regresjon #677; dtmStep in
view3d/17-draw.js). The packs round the old place are let go at once (dtmStream), so the window under way there came out empty, and the
one for the new place had to wait for it: with a slow drawing the boat lay for minutes with no detail map. At Gryllefjord a window is
begun, and in the same frame the boat is moved to Bergen: the next window that is finished is the one round the boat, with data.
Needs the whole coast with the layer dtm, as dtmshot.py; a build without it says so and stops. 3D, GAME3D_MIN: a few minutes."""
import asyncio, json
from playwright.async_api import async_playwright
from _env import *
from dtmshot import check, place, WIN, SEA

# a new window asked for, and the boat moved to q in the frame the job is begun
JUMP = """(q) => new Promise((res, rej) => { const D = G3._debug, t0 = performance.now(), n0 = D.dtmWin.builds; D.dtmRebuild();
  const f = () => { const w = D.dtmWin; if (w.job && w.builds === n0){ S.boat.pos = {x:q.x, y:q.y}; S.boat.v = 0; res(n0); return; }
    if (performance.now() - t0 > 120000){ rej(new Error('no job begun')); return; } requestAnimationFrame(f); }; f(); })"""

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        pg = await (await b.new_context(viewport={'width': 640, 'height': 400})).new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg, GAME3D_MIN)
        if not await pg.evaluate("!!MAPD.L.dtm"):
            print('FEIL bygget har ikke laget dtm (hele kysten med laget: tools/map/game.py, node build.mjs)'); await b.close(); return
        await place(pg, 69.365, 17.07)
        await pg.wait_for_function(WIN, timeout=600000, polling=500)
        q = await pg.evaluate(SEA, [60.395, 5.30, 0.35])
        await pg.evaluate("(q) => mapNeed(q, MAPD.simR)", q)
        n0 = await pg.evaluate(JUMP, q)
        await pg.wait_for_function("G3._debug.dtmWin.builds > %d" % n0, timeout=600000, polling=100)
        r = await pg.evaluate("""(q) => { const w = G3._debug.dtmWin; return {km:+(Math.hypot(w.cx - q.x * 1000, w.cz - q.y * 1000) / 1000).toFixed(2), blokker:w.last.blocks, bilder:w.last.slices, tid:w.last.wall}; }""", q)
        check(r['km'] < 3, 'det første vinduet etter flyttingen ligger rundt båten (km fra henne)', json.dumps(r))
        check(r['blokker'] > 0, 'det første vinduet etter flyttingen har data (blokker)', r['blokker'])
        gl = await pg.evaluate("G3._debug.glErr()"); check(gl == 0, 'ingen GL-feil', gl)
        check(not errs, 'ingen sidefeil', errs[:2])
        await b.close()
if __name__ == "__main__": asyncio.run(main())
