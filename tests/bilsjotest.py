"""The cars on the roads never drive into the sea (tilbakemelding #1590: at Melbu the cars drove down the ferry quay's ramp and into the
water, view3d/17e-life.js). At ferry quays along the coast (south, middle, north) the boat is put by the quay, the cars round the eye
are built, and every car's way is followed through a whole round of it in 2 m steps (G3._debug.carAt, the same the drawing uses): no step may have the ground under the car below 0.3 m, where the car is not drawn and has gone under. Needs the whole coast
in dist-vec/ (the roads are in the vec packs); not in run.py's lists: python3 tests/bilsjotest.py"""
import asyncio, json, os
from playwright.async_api import async_playwright
ROOT0 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('KYST_DIST', os.path.join(ROOT0, 'dist-vec'))
from _env import *

def check(c, what, extra=''): print(('OK  ' if c else 'FEIL') + ' ' + what + (('  ' + str(extra)) if extra else ''))
# name, lat, lon: the ferry quays
PLACES = [('melbu', 68.4977, 14.8016), ('halhjem', 60.1468, 5.4285), ('flakk', 63.4497, 10.2055), ('bodo', 67.2904, 14.3858)]

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        pg = await (await b.new_context(viewport={'width': 800, 'height': 600})).new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg, GAME + ',trees0,vind0,shore0,rocks0,marina0,near0')
        R = {}
        for k, (name, lat, lon) in enumerate(PLACES):
            await pg.evaluate("""async ([lat, lon, k]) => { const q = P(lat, lon); await mapNeed(q, MAPD.simR); const b = S.boat; b.status = 'idle'; b.port = null; S.plan = null; S.draft = [];
              b.pos = {x:q.x, y:q.y}; b.heading = 0; b.v = 0; S.t = Math.round((Date.UTC(2027, 5, 12, 0) + 13 * 3.6e6 - EPOCH) / 6e4) + k; if (!G3.isActive()) G3.show(true); }""", [lat, lon, k])
            await pg.wait_for_function("G3.isActive()", timeout=120000)
            try: await pg.wait_for_function("G3._debug.life.roads > 0 && Math.hypot(G3._debug.eye[0] - P(%f, %f).x * 1000, G3._debug.eye[2] - P(%f, %f).y * 1000) < 400" % (lat, lon, lat, lon), timeout=240000, polling=3000)
            except Exception as e: print('   (no cars came at', name, str(e)[:60], ')')
            await pg.wait_for_timeout(7000)
            R[name] = await pg.evaluate("""() => { const D = G3._debug, N = D.life.roads; let wet = 0, steps = 0; const ex = [];
              for (let i = 0; i < N; i++){ let n = 0, w = 0, at = null; const car = D.LIFE.cars[i], v = Math.abs(car.v), T = (car.back ? 2 : 1) * car.L / v;
                // a whole round of the car, in 2 m steps
                for (let t = 0; t <= T && n < 6000; t += 2 / v, n++){ const c = D.carAt(car, t); if (c[2] < 0.3){ w++; if (!at) at = [Math.round(c[0]), Math.round(c[1]), +c[2].toFixed(2)]; } }
                steps += n; if (w){ wet++; if (ex.length < 4) ex.push(at); } }
              return {cars:N, wet, steps, ex}; }""")
            print(name, json.dumps(R[name]))
        for name, *_ in PLACES:
            r = R[name]; check(r['cars'] > 0, f'{name}: cars on the roads round the quay', r['cars'])
            check(r['wet'] == 0, f'{name}: no car drives into the sea', r)
        check(not errs, 'no page errors', errs[:2])
        await b.close()
asyncio.run(main())
