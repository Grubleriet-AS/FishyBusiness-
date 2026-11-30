"""A WebGL context lost while the 3D view's shaders are made (klynge:4d33a61f, 30.11.2026).
The context is lost right after the sea's far pass has linked, so glSettle (view3d/18-setup.js) is the one that sees it. The loss is
the context listeners' to handle (they mark the start failed and start again when the browser gives the context back); init's catch
wrote it to console.error as well, and the error trap sent «Error: konteksten er mistet» to the error log on every such start.
Checks: no console.error of the lost context, the start failed with it, and the view comes up when the context is given back.
Prints OK or FEIL per check."""
import asyncio, json
from _env import GAME3D_MIN, boot
from playwright.async_api import async_playwright
# before the page's own scripts: every console.error kept (errtrap.js wraps this one), and the context lost once, right after a program
# with the sea's far pass ('#define FAR' in its fragment shader) is seen linked
INIT = """(() => { window.__ce = []; const ce = console.error;
  console.error = function(){ try { window.__ce.push(Array.from(arguments).map(a => String(a && a.stack || a)).join(' ').slice(0, 300)); } catch (e){} return ce.apply(console, arguments); };
  let lose = !/nolose/.test(location.hash); const src = new WeakMap(), far = new WeakSet();
  for (const C of [window.WebGLRenderingContext, window.WebGL2RenderingContext]){ if (!C) continue;
    const ss = C.prototype.shaderSource, at = C.prototype.attachShader, gp = C.prototype.getProgramParameter;
    C.prototype.shaderSource = function(sh, s){ src.set(sh, s); return ss.call(this, sh, s); };
    C.prototype.attachShader = function(p, sh){ if (/#define FAR\\n/.test(src.get(sh) || '')) far.add(p); return at.call(this, p, sh); };
    C.prototype.getProgramParameter = function(p, n){ const r = gp.call(this, p, n);
      if (lose && n === 0x8B82 && r && far.has(p)){ lose = false; window.__lc = this.getExtension('WEBGL_lose_context'); window.__lc.loseContext(); }
      return r; }; } })()"""
async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--disable-gpu-compositing', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        ctx = await br.new_context(viewport={'width': 900, 'height': 600}); await ctx.add_init_script(INIT); pg = await ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg, GAME3D_MIN)
        await pg.wait_for_function("window.__lc && typeof G3 !== 'undefined' && /konteksten er mistet/.test(G3.failWhy || '')", timeout=240000)
        await pg.wait_for_timeout(500)
        R = {'lost': await pg.evaluate("({why:G3.failWhy, active:G3.isActive(), ce:window.__ce.filter(s => /konteksten er mistet/.test(s))})")}
        await pg.evaluate("window.__lc.restoreContext()")
        await pg.wait_for_function("G3.isActive()", timeout=240000); await pg.wait_for_timeout(1000)
        R['back'] = await pg.evaluate("({active:G3.isActive(), why:G3.failWhy || '', ce:window.__ce.filter(s => /konteksten er mistet/.test(s))})")
        print(json.dumps(dict(R, errs=errs[:3]))[:1500])
        l, b = R['lost'], R['back']
        print(('OK  ' if not l['active'] and 'konteksten er mistet' in l['why'] else 'FEIL') + ' the context lost after the sea linked: the start stops on it (glSettle)')
        print(('OK  ' if not l['ce'] and not b['ce'] else 'FEIL') + ' the lost context is not written to console.error (the error log)')
        print(('OK  ' if b['active'] else 'FEIL') + ' the context given back: the view starts')
        print(('OK  ' if not errs else 'FEIL') + ' no page errors')
        await br.close()
asyncio.run(main())
