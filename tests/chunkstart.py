"""The first 3D frame without a hang from the buildings (klynge:3d38e0da, 07.12.2026). The error list has «Heng: spillet sto stille
i 5–120 s · 3d» with the first frame of the 3D view as the longest (g3.f1, one frame drawn, 5-41 s of script in it), mostly right
after a new game's start place is chosen. The first frame built every 1 km square of houses, roads and trees round the boat at once
(view3d/06-buildings-lights.js updateChunks: 999 while none was built), up to some hundred squares, and in a town that is thousands of
houses in one stretch on the main thread. Now the first frame builds the nearest few, and the rest come two a frame as when the boat
moves, so the picture is the same once they are in.
Checks, the 3D view at the start (Vangshamn), each frame's chunk count read after the frame from the page's first script:
  1. the first frame that builds any squares builds at most 6
  2. the rest come: within 60 s there are more than 6, as many as the boat's surroundings have (printed)
  3. the view shown while the time away is played in behind the loading screen (D4-1c, ui/08-actions.js catchDark): one picture is drawn
     under it, the first, where the shaders are made, and no more; and one of where she is now is drawn before the screen goes: she
     came 300 m away while it was up, and is drawn where the game has her, not on her way there
  4. no page errors
python3 tests/chunkstart.py. Prints OK or FEIL."""
import asyncio, json
from _env import GAME, boot
from playwright.async_api import async_playwright

# after each animation frame while the 3D view is on: the number of squares built (G3._debug.vec.chunks), the first eight that change
HOOK = """(() => { const R = window.__ch = []; const raf = window.requestAnimationFrame.bind(window);
  window.requestAnimationFrame = cb => raf(ts => { try { cb(ts); } finally {
    try { if (typeof G3 !== 'undefined' && G3.isActive && G3.isActive()){ const n = G3._debug.vec.chunks; if (!R.length || R[R.length - 1] !== n) R.push(n); } } catch (e){} } }); })()"""


# the view shown anew with time left to play, as at a start (hooks.onView, catchHold): the pictures drawn when the last minute is played,
# and when the screen goes
UNDER = """() => new Promise(res => { const ld = document.getElementById('loader'), n = () => G3.hangInfo().n, R = {under:null, gone:null, ticks:0}, w = window.catchWatch;
  const b = S.boat, was = {pos:{...b.pos}, status:b.status, port:b.port}, off = () => { const v = G3._debug.bv; return Math.round(Math.hypot(v.px - b.pos.x * 1000, v.pz - b.pos.y * 1000)); };
  const done = () => { Object.assign(b, was); window.catchWatch = w; mo.disconnect(); clearTimeout(tm); res(R); }, tm = setTimeout(done, 240000);
  window.catchWatch = function(){ if (ld.classList.contains('gone')) return w(); R.ticks++; if (!CATCH_LEFT && R.under == null){ R.under = n(); Object.assign(b, {status:'idle', port:null, pos:{x:was.pos.x + 0.3, y:was.pos.y}}); R.at = off(); } return w(); };
  const mo = new MutationObserver(() => { if (R.under != null && ld.classList.contains('gone')){ R.gone = n(); R.off = off(); done(); } }); mo.observe(ld, {attributes:true, attributeFilter:['class']});
  G3.show(false); CATCH_LEFT = 20 * 1440; G3.show(true); R.up = !ld.classList.contains('gone'); })"""


def check(ok, what, extra=''):
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + json.dumps(extra, ensure_ascii=False)) if extra != '' else ''), flush=True)


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch()
        ctx = await br.new_context(viewport={'width': 1280, 'height': 800}); pg = await ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.add_init_script(HOOK)
        await boot(pg)
        await pg.wait_for_function("typeof G3 !== 'undefined' && G3.isActive()", timeout=600000)
        await pg.wait_for_function("window.__ch.some(n => n > 0)", timeout=300000)
        first = await pg.evaluate("window.__ch.find(n => n > 0)")
        try: await pg.wait_for_function("G3._debug.vec.chunks > 6", timeout=60000)
        except Exception: pass
        await pg.wait_for_timeout(5000)
        r = await pg.evaluate("({n:G3._debug.vec.chunks, steps:window.__ch.slice(0, 12)})")
        check(first <= 6, 'det første bildet som bygger hus, bygger høyst 6 ruter', {'første': first, 'trinn': r['steps']})
        check(r['n'] > 6, 'resten kommer etter', {'ruter': r['n']})
        u = await pg.evaluate(UNDER)
        check(u.get('up') and u['ticks'] > 3 and u['under'] == 1, 'fraværet spilles av bak lasteskjermen: bare det første bildet tegnes under den', u)
        check(u['gone'] is not None and u['under'] is not None and u['gone'] > u['under'] and u['at'] > 250 and u['off'] < 5, 'og båten er tegnet der hun er nå før skjermen går (off: meter unna)', u)
        check(not errs, 'ingen sidefeil', errs[:3])
        await br.close()

asyncio.run(main())
