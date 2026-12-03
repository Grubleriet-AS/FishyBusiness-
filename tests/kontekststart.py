"""A context lost while the 3D view starts (klynge:87990057, 03.12.2026).
Windows PCs on Direct3D (Intel, NVIDIA, AMD through ANGLE) lost their WebGL context while the middle sea's shaders compiled. The lost
listener sees it, marks the middle sea off and tells the cloud, and the start goes again on the old level 1 when the browser gives the
context back (tests/mellomsjotest.py). But init's catch also wrote the shader's failure to console.error, which the error trap sent as
a fault («sjø middels VS: konteksten er mistet»), and put the shader's name in failWhy, the words the player gets in the toast.
Here the context is lost on the middle sea's vertex shader (WEBGL_lose_context, as in mellomsjotest.py) and given back:
- no console.error about the lost context,
- failWhy never names the shader (every value it has while the start fails is read), and
- the context given back, the 3D view comes up on the old level 1 with no page errors.
Prints OK or FEIL per check."""
import asyncio, json
from _env import GAME3D_MIN, boot
from playwright.async_api import async_playwright
# before the page's own scripts: a context lost on the middle sea's vertex shader (the lite one: the sea's uniforms without the wake)
# when t_losemid is set, once; and every value G3.failWhy takes while the start runs, read at each task and microtask turn we can get
INIT = """(() => { let lose = false; try { lose = !!localStorage.getItem('t_losemid'); } catch (e){}
  window.__why = [];
  const look = () => { try { const w = typeof G3 !== 'undefined' ? G3.failWhy : ''; if (w && window.__why[window.__why.length - 1] !== w) window.__why.push(w); } catch (e){} };
  setInterval(look, 1);
  for (const C of [window.WebGLRenderingContext, window.WebGL2RenderingContext]){ if (!C) continue;
    const ss = C.prototype.shaderSource, gs = C.prototype.getShaderParameter;
    C.prototype.shaderSource = function(sh, src){ const r = ss.call(this, sh, src);
      if (lose && /uNFD;/.test(src) && !/wakeH\\(/.test(src)){ lose = false; try { localStorage.removeItem('t_losemid'); } catch (e){}
        window.__lc = this.getExtension('WEBGL_lose_context'); window.__lc.loseContext(); }
      return r; };
    // (the status asked for is the moment init's catch is near: what failWhy says just after it, before the lost event comes)
    C.prototype.getShaderParameter = function(){ const r = gs.apply(this, arguments); if (this.isContextLost()){ Promise.resolve().then(look); setTimeout(look, 0); } return r; }; }
  // the lost event held back 400 ms (a GPU process that restarts tells the page later than the shader's status does), so what init's
  // catch leaves in failWhy before the listener's words come is seen; preventDefault as the view's own listener does (or no restore)
  let held = false;
  window.addEventListener('webglcontextlost', e => { if (held || !e.isTrusted) return; held = true; e.preventDefault(); e.stopImmediatePropagation(); const t = e.target;
    setTimeout(() => t.dispatchEvent(new Event('webglcontextlost', {cancelable:true})), 400); }, true);
  window.addEventListener('error', look, true); })()"""
async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--disable-gpu-compositing', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        ctx = await br.new_context(viewport={'width': 900, 'height': 600}); await ctx.add_init_script(INIT); pg = await ctx.new_page(); errs = []; cerr = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.on('console', lambda m: cerr.append(m.text) if m.type == 'error' and 'kontekst' in m.text else None)
        URL = GAME3D_MIN
        SITE = URL.split('#')[0].rsplit('/', 1)[0] + '/kilder.html'
        await pg.goto(SITE)
        await pg.evaluate("['dsb_sea', 'dsb_sea_try', 'dsb_sea_gone', 'dsb_sea_ok', 'dsb_sea_mid', 'dsb_sea_midtry', 'dsb_sea_midgone', 'dsb_sea_re'].forEach(k => localStorage.removeItem(k));"
                          "localStorage.setItem('dsb_sea', '1'); localStorage.setItem('dsb_sea_re', 'r1:no'); localStorage.setItem('t_losemid', '1')")
        await pg.goto('about:blank')
        await boot(pg, URL)
        await pg.wait_for_function("localStorage.getItem('dsb_sea_mid') === 'u2:no2'", timeout=180000); await pg.wait_for_timeout(1500)
        lost = await pg.evaluate("({lc:!!window.__lc, why:window.__why.slice(), now:G3.failWhy || ''})")
        await pg.evaluate("window.__lc && window.__lc.restoreContext()")
        await pg.wait_for_function("typeof G3 !== 'undefined' && G3.isActive()", timeout=180000); await pg.wait_for_timeout(1500)
        back = await pg.evaluate("({active:G3.isActive(), lvl:G3._debug.seaLvl, mid:!!G3._debug.seaMid, why:G3.failWhy || ''})")
        print(json.dumps({'lost': lost, 'back': back, 'console': cerr[:3], 'errs': errs[:3]}, ensure_ascii=False))
        print(('OK  ' if lost['lc'] and not cerr else 'FEIL') + ' a context lost on the middle sea writes no console.error (the error trap sends none)')
        print(('OK  ' if lost['lc'] and lost['why'] and not any(' VS' in w or 'shadere:' in w for w in lost['why']) else 'FEIL') + " failWhy never names the shader: the player gets the lost listener's words")
        print(('OK  ' if back['active'] and back['lvl'] == 1 and not back['mid'] and not back['why'] else 'FEIL') + ' the context given back: the 3D view comes up on the old level 1')
        print(('OK  ' if not errs else 'FEIL') + ' no page errors')
        await br.close()
asyncio.run(main())
