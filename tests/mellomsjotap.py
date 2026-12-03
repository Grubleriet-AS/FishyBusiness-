"""A context lost on the middle sea, given back by the browser a moment later, in the same start (klynge:5d49815b, 03.12.2026).
Windows on Direct3D 11 (Intel and NVIDIA alike) lost the WebGL context while the middle sea's shaders were made. The start threw
(«sjø middels VS: konteksten er mistet»), the view went to the chart with an error, and came back on its own when the browser gave
the context back. Now the start waits for the context to come back and goes on with it on the old level 1, with no error.
(The loss is made from the test with WEBGL_lose_context on the middle sea's vertex shader, and given back 1.5 s later.)
Prints OK or FEIL per check."""
import asyncio, json
from _env import GAME3D_MIN, boot
from playwright.async_api import async_playwright
# before the page's own scripts: a context lost on the middle sea's vertex shader (the lite one: the sea's uniforms without the wake)
# when t_losemid is set, once, and given back 1.5 s later; every console.error kept (window.__ce), the way the error log reads them
INIT = """(() => { let lose = false; try { lose = !!localStorage.getItem('t_losemid'); } catch (e){}
  window.__ce = []; const ce = console.error; console.error = function(){ try { window.__ce.push([].map.call(arguments, a => String(a && a.message || a)).join(' ')); } catch (e){} return ce.apply(this, arguments); };
  for (const C of [window.WebGLRenderingContext, window.WebGL2RenderingContext]){ if (!C) continue;
    const ss = C.prototype.shaderSource;
    C.prototype.shaderSource = function(sh, src){ const r = ss.call(this, sh, src);
      if (lose && /uNFD;/.test(src) && !/wakeH\\(/.test(src)){ lose = false; try { localStorage.removeItem('t_losemid'); } catch (e){}
        const lc = window.__lc = this.getExtension('WEBGL_lose_context'); lc.loseContext(); window.__lostAt = Date.now();
        setTimeout(() => { try { lc.restoreContext(); window.__backAt = Date.now(); } catch (e){ window.__backErr = String(e); } }, 1500); }
      return r; }; } })()"""
async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--disable-gpu-compositing', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        ctx = await br.new_context(viewport={'width': 900, 'height': 600}); await ctx.add_init_script(INIT); pg = await ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        URL = GAME3D_MIN
        SITE = URL.split('#')[0].rsplit('/', 1)[0] + '/kilder.html'
        # this GPU on level 1 with the full sea once more done with, so the middle sea is the first sea tried
        await pg.goto(SITE)
        await pg.evaluate("['dsb_sea', 'dsb_sea_try', 'dsb_sea_gone', 'dsb_sea_ok', 'dsb_sea_mid', 'dsb_sea_midtry', 'dsb_sea_midgone', 'dsb_sea_re', 't_losemid'].forEach(k => localStorage.removeItem(k));"
                          "localStorage.setItem('dsb_sea', '1'); localStorage.setItem('dsb_sea_re', 'r1:no'); localStorage.setItem('t_losemid', '1')")
        await pg.goto('about:blank')
        await boot(pg, URL)
        await pg.wait_for_function("typeof G3 !== 'undefined' && G3.isActive()", timeout=180000); await pg.wait_for_timeout(1500)
        R = await pg.evaluate("({lost:!!window.__lc, back:!!window.__backAt, backErr:window.__backErr || '', lvl:G3._debug.seaLvl, mid:!!G3._debug.seaMid, midMark:localStorage.getItem('dsb_sea_mid'),"
                              " tryLeft:localStorage.getItem('dsb_sea_try'), sea:localStorage.getItem('dsb_sea'), active:G3.isActive(), why:G3.failWhy || '', ce:window.__ce.filter(t => /konteksten|3D/.test(t)).slice(0, 4)})")
        print(json.dumps(dict(R, errs=errs[:3]), ensure_ascii=False))
        print(('OK  ' if R['lost'] and R['back'] else 'FEIL') + ' the context was lost on the middle sea and given back')
        print(('OK  ' if not R['ce'] else 'FEIL') + ' the start went on with the context given back: no error (no «konteksten er mistet» thrown out of the start)')
        print(('OK  ' if R['active'] and R['lvl'] == 1 and not R['mid'] and R['midMark'] == 'u2:no2' and R['sea'] == '1' and R['tryLeft'] is None and not R['why'] else 'FEIL') + ' the 3D view on the old level 1, the middle sea marked off, no level bump')
        print(('OK  ' if not errs else 'FEIL') + ' no page errors')
        await br.close()
asyncio.run(main())
