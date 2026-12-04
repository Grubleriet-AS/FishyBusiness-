"""The 3D view comes up without a frame of seconds (klynge:3d38e0da, 04.12.2026). The error list has «Heng: spillet sto stille i 5–10 s
· 3d» on every platform, the 3D view up a few seconds and the longest frame its first ones (some 5 s on the main thread). The houses,
roads and trees round the boat are built in 1 km chunks (view3d/06-buildings-lights.js updateChunks), two a frame as she goes; when
there were none yet, the frame built every one of them at once (999): 36 at Høy, 144 zoomed out, about a third of a second here and
many times that on a phone. Now that first fill takes a slice of each frame, the nearest first, until all are in.
Checks, a new game with the whole 3D scene, the camera zoomed out from the first, CPU 4x from when the start is pressed:
  1. no 3D frame takes 1 s or more on the main thread in the view's first 40 frames (G3.hangInfo, frame by frame)
  2. the houses come: the chunks round the boat are all built within those frames (G3._debug.CH)
  3. that fill is spread over the frames: no frame builds a quarter of the chunks or more
  4. no page errors
python3 tests/hengchunks.py. Prints OK or FEIL."""
import asyncio, json
from _env import GAME, boot
from playwright.async_api import async_playwright

# the longest frame on the main thread, read every frame (hangInfo gives it since the last read and starts again), and the chunks built;
# the camera zoomed out from the first (2.5 km, the near field's 12 km: 144 chunks), as a player who looks round before setting off
SAMP = """(() => { const R = window.__hc = {fr:[]}; let far = false;
  const tick = () => { try { if (!far && typeof G3 !== 'undefined' && G3._debug && G3._debug.cam){ G3._debug.cam.dist = 2500; far = true; } if (typeof G3 !== 'undefined' && G3.isActive() && R.fr.length < 400){ const h = G3.hangInfo(); R.fr.push([h.n, h.max_ms, G3._debug.CH.size]); } } catch (e){}
    requestAnimationFrame(tick); };
  requestAnimationFrame(tick); })()"""


def check(ok, what, extra=''):
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + json.dumps(extra, ensure_ascii=False)) if extra != '' else ''), flush=True)


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch()
        ctx = await br.new_context(viewport={'width': 800, 'height': 1280}); pg = await ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.add_init_script(SAMP)
        await boot(pg)
        cdp = await ctx.new_cdp_session(pg); await cdp.send('Emulation.setCPUThrottlingRate', {'rate': 4})
        await pg.wait_for_function("typeof G3 !== 'undefined' && G3.isActive()", timeout=240000)
        await pg.wait_for_function("window.__hc.fr.length && window.__hc.fr[window.__hc.fr.length - 1][0] >= 40", timeout=480000, polling=1000)
        await cdp.send('Emulation.setCPUThrottlingRate', {'rate': 1})
        fr = (await pg.evaluate("window.__hc.fr"))
        fr = [f for f in fr if f[0] <= 40]
        worst = max(fr, key=lambda f: f[1]) if fr else [None, 0]
        check(worst[1] < 1000, 'ingen 3D-ramme står 1 s eller mer på hovedtråden i de første 40', {'lengste_ms': worst[1], 'ramme': worst[0], 'over_300': [f for f in fr if f[1] >= 300]})
        ch = [f[2] for f in fr]; first = next((f[0] for f in fr if f[2]), None)
        check(len(fr) > 10 and ch and ch[-1] >= 20 and ch[-1] == max(ch), 'husene kommer: bitene rundt båten er bygd innen de 40 rammene',
              {'rammer': len(fr), 'biter': ch[-1] if ch else 0, 'forste_med_hus': first, 'biter_per_ramme': [f[2] for f in fr][:24]})
        jump = max([0] + [b - a for a, b in zip([0] + ch, ch)])
        check(ch and jump < ch[-1] / 4, 'den første fyllingen spres over rammene: ingen ramme bygger en firedel av bitene eller mer', {'mest_i_en_ramme': jump, 'av': ch[-1] if ch else 0})
        check(not errs, 'ingen sidefeil', errs[:3])
        await br.close()

asyncio.run(main())
