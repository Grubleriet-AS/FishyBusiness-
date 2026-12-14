"""A WebGL 2 context that is lost the moment it is made (tilbakemelding #1293, an iPad in Safari as an app, 14.12.2026): the cloud's
error list had ten starts in twenty minutes from one Apple GPU on that version, each «3D webgl: konteksten er mistet (venter på at
nettleseren gir den tilbake)» from view3d/18-setup.js initGL, called by init, and the browser never gave it back. A canvas that has given
a WebGL 2 context gives no WebGL 1 one, and the fall back to WebGL 1 (gl1Mark) skipped a lost context, so every start asked for the same
lost WebGL 2 context and the 3D view never came. Here the first WebGL 2 context of the 3D view's canvas is lost as it is made, with
WEBGL_lose_context, which a browser never gives back by itself; WebGL 1 is untouched. Expected: a strike (dsb_gl1 'b:1'), this
session on WebGL 1, the page loaded again once, and the 3D view running. Prints OK or FEIL."""
import asyncio
from playwright.async_api import async_playwright
from _env import GAME3D_MIN

URL = GAME3D_MIN


def check(ok, what, extra=''):
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + str(extra)) if extra else ''))


# every WebGL 2 context of the canvas #gl is lost before the page gets it; the loads of the page are counted in this tab
BORN_LOST = """(() => {
  try { sessionStorage.setItem('t_loads', String((+sessionStorage.getItem('t_loads') || 0) + 1)); } catch (e){}
  const g = HTMLCanvasElement.prototype.getContext, seen = new WeakSet();
  HTMLCanvasElement.prototype.getContext = function (type, o){
    const c = g.call(this, type, o);
    if (c && type === 'webgl2' && this.id === 'gl' && !seen.has(c)){ seen.add(c); const x = c.getExtension('WEBGL_lose_context'); if (x) x.loseContext(); }
    return c; };
})()"""

STATE = "({on:G3.isActive(), gl2:G3._debug.gl2, gl1:localStorage.getItem('dsb_gl1'), ses:sessionStorage.getItem('dsb_gl1_s'), loads:+sessionStorage.getItem('t_loads'), fail:G3.failWhy})"


async def settle(pg, secs=400):
    """Through the reload a failed start makes, until 3D runs or has failed and stayed so; then the state."""
    t0 = asyncio.get_event_loop().time(); fails = 0
    while asyncio.get_event_loop().time() - t0 < secs:
        await pg.wait_for_timeout(2000)
        try:
            if await pg.locator('#obGo').is_visible():
                await pg.click('#obGo'); continue
            r = await pg.evaluate("(() => { if (typeof G3 === 'undefined' || typeof S === 'undefined' || !S) return null; if (G3.failWhy) return 'fail'; if (!G3.isActive()){ G3.show(true); return null; } return 'on'; })()")
        except Exception:
            continue   # (the page is loading again)
        if r == 'fail':
            fails += 1
            if fails < 6: continue   # (a reload may be on its way: 300 ms after the failure)
        if r:
            await pg.wait_for_timeout(2000)
            return await pg.evaluate(STATE)
    return None


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        errs = []
        pg = await (await b.new_context(viewport={'width': 960, 'height': 640})).new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.add_init_script(BORN_LOST)
        await pg.goto(URL)
        st = await settle(pg)
        check(st and st['on'] and not st['fail'], 'WebGL 2-konteksten mistet fra start: 3D-bildet kommer likevel', st)
        check(st and not st['gl2'] and st['gl1'] == 'b:1' and st['ses'] == '1', 'et prikk, og økta går på WebGL 1', st)
        check(st and st['loads'] == 2, 'siden lastet på nytt én gang, ikke i ring', st and st['loads'])
        await pg.context.close()
        check(not errs, 'ingen sidefeil', errs[:3])
        await b.close()

asyncio.run(main())
