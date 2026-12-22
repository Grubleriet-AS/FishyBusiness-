"""The first 3D frames compile and read no shader on the main thread (klynge:f17c3d6e, 18.12.2026). The error list has «Spillet hang i
15 s · kart · port» from returning players right after the start (the trace: [0,"start"],[3,"catchup",12,10], nothing after), most on
Windows, where the browser's driver (ANGLE on Direct3D 11, and the software one) compiles a shader slowly; and «Heng: spillet sto stille
i 10–30 s · 3d» says the first 3D frame took 22.8 s (f1). The watchdog's last sign of life comes before the view is shown, so that hang
is told as «kart». init starts its own programs together, but the ones made when first needed (the sea's mask, the terrain's tier,
the wind turbines, the near objects, the light beams and cones, the foam map) were compiled and read one by one inside the first
frames: each status read waits for the driver, 1.8 s in all with the CPU slowed four times here, and more on those drivers. Now
initGL starts them after the sea (progAhead, view3d/18-setup.js), init reads them at its end, one a task (aheadRead,
view3d/01-shaders.js), and program() hands out the one read. SwiftShader has no KHR_parallel_shader_compile, so the compile itself
is not off the main thread here: the test sees that nothing is left for the frames, not the time a real driver saves.
Checks, a game saved in port and opened again, the full scene, CPU 4x:
  1. no program is linked inside a 3D frame in the first 15 s after the view is shown (progStart from frame0)
  2. no program's status is read inside a 3D frame in the first 15 s (progEnd from frame0), and the wait it was
  3. nothing of the 3D view falls away («faller bort» in the console: a program handed out wrong)
  4. no page errors
  5. the context lost while init reads them, and given back (at once, and after three seconds): the view comes up on the new context with
     no GL error (Codex on #824: init went on to ready with every program and buffer of the lost context)
python3 tests/hengshader.py. Prints OK or FEIL."""
import asyncio, json
from _env import GAME, GAME3D_MIN, boot
from playwright.async_api import async_playwright

# every linkProgram and every status read of a program, with where it was called from (the built page keeps the functions' names)
INIT = """(() => { window.__GL = [];
  for (const C of [window.WebGL2RenderingContext, window.WebGLRenderingContext]){ if (!C) continue; const P = C.prototype;
    for (const k of ['linkProgram', 'getProgramParameter', 'getShaderParameter']){ const f = P[k]; P[k] = function(){ const t0 = performance.now(); try { return f.apply(this, arguments); }
      finally { const st = String(new Error().stack || ''); window.__GL.push({k, t:t0, ms:performance.now() - t0, frame:/\\bframe0\\b/.test(st), start:/\\bprogStart\\b/.test(st), end:/\\bprogEnd\\b/.test(st), by:(/at program [^\\n]*\\n\\s*at (\\S+)/.exec(st) || [])[1] || ''}); } }; } } })()"""


# the 3D view's context is lost once, at the second program aheadRead reads, and given back BACK ms after the page has heard of it
LOSE = """(() => { window.__lost = 0; let n = 0;
  for (const C of [window.WebGL2RenderingContext, window.WebGLRenderingContext]){ if (!C) continue; const P = C.prototype, f = P.getShaderParameter;
    P.getShaderParameter = function(){ if (this.canvas && this.canvas.id === 'gl' && !window.__lost && /\\baheadRead\\b/.test(String(new Error().stack)) && ++n > 2){
        window.__lost = 1; const x = this.getExtension('WEBGL_lose_context');
        this.canvas.addEventListener('webglcontextlost', () => setTimeout(() => { window.__lost = 2; x.restoreContext(); }, BACK), {once:true}); x.loseContext(); }
      return f.apply(this, arguments); }; } })()"""


async def lost(br, back):
    ctx = await br.new_context(viewport={'width': 960, 'height': 640}); pg = await ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    await ctx.add_init_script(LOSE.replace('BACK', str(back)))
    await boot(pg, GAME3D_MIN)
    try: await pg.wait_for_function("window.__lost === 2 && G3.isActive()", timeout=240000, polling=250)
    except Exception: pass
    await pg.wait_for_timeout(3000)
    r = await pg.evaluate("""async () => { const c = document.getElementById('gl'), gl = c.getContext('webgl2') || c.getContext('webgl'); while (!gl.isContextLost() && gl.getError());
      await new Promise(q => setTimeout(q, 3000)); return {lost:window.__lost, on:G3.isActive(), fail:G3.failWhy || '', err:gl.getError()}; }""")
    check(r['lost'] == 2 and r['on'] and not r['fail'] and not r['err'] and not errs, 'konteksten mistet mens aheadRead leser, tilbake etter %d ms: 3D-bildet kommer på den nye' % back, dict(r, errs=errs[:3]))
    await ctx.close()


def check(ok, what, extra=''):
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + json.dumps(extra, ensure_ascii=False)) if extra != '' else ''), flush=True)


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch()
        ctx = await br.new_context(viewport={'width': 1280, 'height': 800}); pg = await ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e))); gone = []
        pg.on('console', lambda m: gone.append(m.text[:160]) if 'faller bort' in m.text else None)
        await ctx.add_init_script(INIT)
        await boot(pg, GAME)
        await pg.wait_for_function("G3.isActive()", timeout=300000)
        await pg.wait_for_timeout(2000)
        await pg.evaluate("save()")
        cdp = await ctx.new_cdp_session(pg)
        await pg.reload()
        await cdp.send('Emulation.setCPUThrottlingRate', {'rate': 4})
        await pg.wait_for_function("typeof G3 !== 'undefined' && G3.isActive()", timeout=600000, polling=250)
        t3 = await pg.evaluate("performance.now()")
        await pg.wait_for_timeout(15000)
        await cdp.send('Emulation.setCPUThrottlingRate', {'rate': 1})
        r = await pg.evaluate("({gl:window.__GL, st:S.boat.status})")
        gl = [g for g in r['gl'] if g['t'] <= t3 + 15000]
        links = [g['by'] for g in gl if g['k'] == 'linkProgram' and g['frame']]
        reads = [g for g in gl if g['frame'] and g['end']]
        wait = round(sum(g['ms'] for g in reads))
        check(r['st'] == 'port' and not links, 'ingen program lenkes inne i et 3D-bilde de første 15 s (de startes i initGL)', {'lenket_i_bildet': links, 'havn': r['st']})
        check(not reads, 'ingen status for et program leses inne i et 3D-bilde de første 15 s (aheadRead i init leser dem)', {'lest_i_bildet': sorted({g['by'] for g in reads}), 'venting_ms': wait})
        check(not gone, 'ingen del av 3D-bildet faller bort («faller bort» i konsollen)', gone[:3])
        check(not errs, 'ingen sidefeil', errs[:3])
        await ctx.close()
        for back in (0, 3000): await lost(br, back)
        await br.close()

asyncio.run(main())
