"""The 3D view's late programs are compiled before the frames that need them (klynge:3d38e0da, 12.12.2026). The error list has
«Heng: spillet sto stille i 5–120 s · 3d» in some 1700 sessions a week, on every platform, with a frame that held the main thread
for seconds, often not the first one (g3.f1 false, lvl 3). Init starts the programs it always needs together and lets the driver
compile them on its own threads (KHR_parallel_shader_compile), but a dozen more were compiled in the frame that first wanted them
(the terrain's higher tiers, the trees, the near things, the wind turbines, the rocks' foam, the sea mask, the foam map, the inland
water ...): program() links and reads the status at once, and the main thread waits for the whole compile. A dear shader on a
Direct3D or a phone driver takes seconds, and several came in the same frame, or later when the quality stepped or the trees came.
Now initGL starts those too when the driver compiles in parallel, and program() takes the one already started.
SwiftShader has no KHR_parallel_shader_compile, so the page here is given one that answers «done» (the compile is synchronous there).
Checks, the 3D view at the start (full scene), 40 s:
  1. no program is linked inside a 3D frame (printed: those that were, with their fragment shader's length)
  2. programs started before were taken in the frames (their status first read in a frame): at least 3
  3. frames are drawn, and no page errors
python3 tests/hengshader.py. Prints OK or FEIL."""
import asyncio, json
from _env import GAME, boot
from playwright.async_api import async_playwright

# KPSC for the page, and a log of the links: in a 3D frame or not, and where a program's status was first read
HOOK = r"""(() => { const L = window.__lk = {inF:false, f:0, linkF:[], readF:0, longF:[]};
  const raf = window.requestAnimationFrame.bind(window);
  window.requestAnimationFrame = cb => raf(ts => { const a = typeof G3 !== 'undefined' && G3.isActive && G3.isActive(); L.inF = a; const t0 = performance.now();
    try { cb(ts); } finally { L.inF = false; if (a){ L.f++; const d = performance.now() - t0; if (d > 300 && L.longF.length < 12) L.longF.push([L.f, Math.round(d)]); } } });
  const K = {COMPLETION_STATUS_KHR:0x91B1, MAX_SHADER_COMPILER_THREADS_KHR:0x91B0, maxShaderCompilerThreadsKHR(){}};
  for (const C of [window.WebGL2RenderingContext, window.WebGLRenderingContext]){ if (!C) continue; const P = C.prototype;
    const ge = P.getExtension, lk = P.linkProgram, gp = P.getProgramParameter;
    P.getExtension = function(n){ return n === 'KHR_parallel_shader_compile' ? K : ge.call(this, n); };
    P.linkProgram = function(p){ p.__inF = L.inF; if (L.inF){ let n = 0; try { n = this.getShaderSource(this.getAttachedShaders(p)[1]).length; } catch (e){} L.linkF.push([L.f, n]); } return lk.call(this, p); };
    P.getProgramParameter = function(p, k){ if (k === 0x91B1) return true;
      if (k === 0x8B82 && !p.__read){ p.__read = 1; if (L.inF && !p.__inF) L.readF++; } return gp.call(this, p, k); }; } })()"""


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
        await pg.wait_for_timeout(40000)
        r = await pg.evaluate("({linkF:window.__lk.linkF, readF:window.__lk.readF, f:window.__lk.f, longF:window.__lk.longF})")
        check(not r['linkF'], 'ingen program lenkes inne i et 3D-bilde', {'lenket i bildet [bilde, FS-lengde]': r['linkF'][:12]})
        check(r['readF'] >= 3, 'programmer startet før tas i bruk i bildene', {'tatt': r['readF']})
        check(r['f'] > 5 and not errs, 'bildene tegnes, ingen sidefeil', {'bilder': r['f'], 'lange [bilde, ms]': r['longF'], 'feil': errs[:3]})
        await br.close()

asyncio.run(main())
