"""The hang message names the part of the 3D frame that took the time (klynge:3d38e0da, 18.12.2026). The error list has had
«Heng: spillet sto stille i 5–120 s · 3d» in some 2000 sessions a week, on every platform, with the longest frame of the 3D view at
seconds (g3.max_ms), first or later, but g3.part was null: it was read only from the profile (#prof), which no player has on. Four
rettinger guessed at the cause (the houses, the shaders, the fish tables). Now every frame's parts are timed (view3d/24-cinema.js HM),
and the hang message names the one that took the most in the longest frame.
Checks, in the 3D view, a frame made slow on purpose (a busy wait of 700 ms in a function of the game, the first time a given part
calls it), read with G3.hangInfo() as hangWatch (ui/10f-cloud.js) reads it:
  1. slow in the sun's position (computeEnv): part 'env', and the longest frame over 600 ms
  2. slow in the season the houses and trees are built for (updateChunks): part 'chunks'
  3. no page errors
python3 tests/hengdel.py. Prints OK or FEIL."""
import asyncio, json
from _env import GAME3D_MIN, boot
from playwright.async_api import async_playwright

# wraps a function of the game so it waits ms once, the first time it is called from inside the function named by 'from'
SLOW = """([fn, from, ms]) => { const o = window[fn]; window.__slow = false;
  window[fn] = function (){ if (!window.__slow && (new Error().stack || '').includes(from)){ window.__slow = true; const e = performance.now() + ms; while (performance.now() < e); }
    return o.apply(this, arguments); }; window.__undo = () => { window[fn] = o; }; }"""


def check(ok, what, extra=''):
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + json.dumps(extra, ensure_ascii=False)) if extra != '' else ''), flush=True)


async def slow_part(pg, fn, frm):
    await pg.evaluate("G3.hangInfo()")   # (empties the longest frame, as each hang message does)
    await pg.evaluate(SLOW, [fn, frm, 700])
    await pg.wait_for_function("window.__slow === true", timeout=120000)
    await pg.wait_for_timeout(1500)   # (the frame that waited is over, and a few after it)
    await pg.evaluate("window.__undo()")
    return await pg.evaluate("G3.hangInfo()")


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch()
        ctx = await br.new_context(viewport={'width': 1280, 'height': 800}); pg = await ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg, GAME3D_MIN)
        await pg.wait_for_function("typeof G3 !== 'undefined' && G3.isActive() && G3._debug.vec.chunks > 0", timeout=600000)
        await pg.wait_for_timeout(3000)
        a = await slow_part(pg, 'sunAt', 'computeEnv')
        check(a.get('part') == 'env' and a.get('max_ms', 0) > 600, 'en treg ramme i sola og lyset: hengmeldingen sier «env»', a)
        b = await slow_part(pg, 'seasonAt', 'updateChunks')
        check(b.get('part') == 'chunks' and b.get('max_ms', 0) > 600, 'en treg ramme i husrutene: hengmeldingen sier «chunks»', b)
        check(not errs, 'ingen sidefeil', errs[:3])
        await br.close()

asyncio.run(main())
