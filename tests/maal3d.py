"""Where the 3D view's start goes (O6 of docs/planer/oppstart.md, Magnus 14.12.2026: the players' «Start her» to the picture is 2-7 s
with no download in it). first3d (ui/11-boot.js boot3dShown) carries t3d: ms from the ask to the 3D view's start (pre), each stage
of it (view3d/18-setup.js init), from its end to the loading screen gone (vis), and the two frames after (f1).
Checks: t3d is there with every stage; its parts add up to wait_s (within the rounding and a frame); no page errors. Prints the parts,
largest first (SwiftShader here: the shaders are compiled on the CPU, so this ranks them only roughly; the players' numbers decide).
KYST_3D_FULL=1 draws the whole scene (trees, wildlife, wind, beach: as the players get it), else the minimal one.
python3 tests/maal3d.py. Prints OK or FEIL."""
import asyncio, json, os
from _env import GAME3D_MIN, GAME, boot
from playwright.async_api import async_playwright

URL = GAME if os.environ.get('KYST_3D_FULL') else GAME3D_MIN
STAGES = ['pre', 'gl', 'bygg', 'terreng', 'kai', 'båt', 'skiff', 'flagg', 'sjø', 'liv', 'havn', 'fortøying', 'mottak', 'folk', 'bunkers', 'merker', 'vis', 'f1']
bad = []


def check(c, msg, d=None):
    if not c: bad.append(msg)
    print(('OK   ' if c else 'FEIL ') + msg + ' ' + (json.dumps(d, ensure_ascii=False) if d is not None else ''), flush=True)


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        pg = await br.new_page(viewport={'width': 900, 'height': 800}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg, URL)
        await pg.evaluate("G3.show(true)")
        await pg.wait_for_function("B3D.res", timeout=600000)
        r = await pg.evaluate("B3D.res")
        t = r.get('t3d') or {}
        check(all(isinstance(t.get(k), int) and t[k] >= 0 for k in STAGES), 'first3d carries every stage of the 3D start (t3d)', sorted(set(STAGES) - set(t)))
        tot = sum(v for v in t.values() if isinstance(v, int))
        check(abs(tot - r['wait_s'] * 1000) <= 150, 'the parts add up to wait_s', {'sum_ms': tot, 'wait_s': r['wait_s']})
        print('t3d', ', '.join('%s %d' % kv for kv in sorted(t.items(), key=lambda kv: -kv[1])))
        check(errs == [], 'sidefeil []', errs[:3])
        await br.close()
    print('FEIL %d' % len(bad) if bad else 'OK alt')

asyncio.run(main())
