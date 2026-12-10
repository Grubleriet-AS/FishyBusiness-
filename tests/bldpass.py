"""The houses, roads and windows drawn once a frame, not twice (tilbakemelding #409, 09.12.2026: the 3D view slow on an Android phone
even on low quality). The frame has two passes (view3d/24-cinema.js): the far pass with its far plane 170-260 km out, then the depth
cleared and the near pass out to nearFar (3 km at the least, always past the near grid's corners). Every 1 km square of buildings
(06-buildings-lights.js drawBuildings) was drawn in both, so in a harbour each house was shaded twice and the near pass painted over the
first. The far pass now leaves out a square whose box lies wholly inside the near pass's reach; the near pass draws them all as before,
so the picture is the same.
Checks, the 3D view at the start (Finnsnes), GAME3D_MIN, the draw calls counted by the vertex buffer they read, the far pass from the
clear of colour and depth to the clear of depth alone, the near pass after it, only to the screen (no framebuffer bound):
  1. the near pass draws every square's meshes once a frame (as before)
  2. the far pass draws less than half of the squares' draw calls the near pass draws (before: as many)
  3. no page errors
Prints the calls and triangles of both passes a frame. python3 tests/bldpass.py. Prints OK or FEIL."""
import asyncio, json
from _env import GAME3D_MIN, boot
from playwright.async_api import async_playwright

# every draw to the screen, by its position buffer and the pass it is in
HOOK = """(() => { const W = window.__gw = {on:false, pass:null, frames:0, want:0, far:new Map(), near:new Map()};
  for (const C of [window.WebGLRenderingContext, window.WebGL2RenderingContext]){ if (!C) continue; const P = C.prototype;
    const bb = P.bindBuffer, vap = P.vertexAttribPointer, de = P.drawElements, da = P.drawArrays, cl = P.clear, bf = P.bindFramebuffer;
    P.bindFramebuffer = function (t, f){ this.__fb = f; return bf.call(this, t, f); };
    P.bindBuffer = function (t, b){ if (t === 0x8892) this.__ab = b; return bb.call(this, t, b); };
    P.vertexAttribPointer = function (i, ...a){ if (i === 0) this.__pos = this.__ab; return vap.call(this, i, ...a); };
    P.clear = function (m){ if (!this.__fb){ if ((m & 0x4100) === 0x4100){ W.pass = 'far'; if (W.on){ if (W.frames >= W.want) W.on = false; else W.frames++; } } else if (m === 0x100) W.pass = 'near'; } return cl.call(this, m); };
    const count = (gl, n) => { if (!W.on || !W.frames || gl.__fb || !W.pass || !gl.__pos) return; const M = W[W.pass], r = M.get(gl.__pos) || [0, 0]; r[0]++; r[1] += n / 3; M.set(gl.__pos, r); };
    P.drawElements = function (mode, n, ...a){ count(this, n); return de.call(this, mode, n, ...a); };
    P.drawArrays = function (mode, f, n){ count(this, n); return da.call(this, mode, f, n); };
  } })()"""

# the squares' position buffers (each mesh and its parts), then the counts over the frames
READ = """() => { const W = window.__gw, B = new Set();
  const add = m => { if (!m) return; if (m.parts) m.parts.forEach(add); else if (m.pb) B.add(m.pb); };
  for (const c of G3._debug.CH.values()) for (const m of [c.mesh, c.rd, c.dm, c.gd, c.gl]) add(m);
  const sum = M => { let n = 0, t = 0, seen = 0; for (const b of B){ const r = M.get(b); if (r){ n += r[0]; t += r[1]; seen++; } } return {calls:n, tris:Math.round(t), bufs:seen}; };
  let all = [0, 0]; for (const r of W.near.values()){ all[0] += r[0]; all[1] += r[1]; }
  let allF = [0, 0]; for (const r of W.far.values()){ allF[0] += r[0]; allF[1] += r[1]; }
  return {frames:W.frames, chunks:G3._debug.CH.size, bufs:B.size, far:sum(W.far), near:sum(W.near), farAll:allF.map(Math.round), nearAll:all.map(Math.round)}; }"""


def check(ok, what, extra=''):
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + json.dumps(extra, ensure_ascii=False)) if extra != '' else ''), flush=True)


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch()
        ctx = await br.new_context(viewport={'width': 1280, 'height': 800}); pg = await ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.add_init_script(HOOK)
        await boot(pg, GAME3D_MIN)
        await pg.wait_for_function("typeof G3 !== 'undefined' && G3.isActive()", timeout=600000)
        try: await pg.wait_for_function("G3._debug.vec.chunks > 6", timeout=180000)
        except Exception: pass
        await pg.wait_for_timeout(8000)
        await pg.evaluate("() => { const W = window.__gw; W.far.clear(); W.near.clear(); W.frames = 0; W.want = 4; W.on = true; }")
        await pg.wait_for_function("window.__gw.frames >= 4 && !window.__gw.on", timeout=300000)
        r = await pg.evaluate(READ)
        f = max(1, r['frames'])   # (whole frames: from a clear of colour and depth to the next)
        per = {k: {'kall': round(r[k]['calls'] / f, 1), 'trekanter': round(r[k]['tris'] / f)} for k in ('far', 'near')}
        print('bilder', r['frames'], 'ruter', r['chunks'], 'buffere', r['bufs'], 'per bilde', json.dumps(per, ensure_ascii=False),
              'alt fjern/nær (kall, trekanter) per bilde', [round(v / f) for v in r['farAll']], [round(v / f) for v in r['nearAll']], flush=True)
        check(r['chunks'] > 0 and r['near']['bufs'] == r['bufs'], 'nærpasset tegner alle rutene med hus og veier', {'tegnet': r['near']['bufs'], 'alle': r['bufs']})
        check(r['near']['calls'] > 0 and r['far']['calls'] < 0.5 * r['near']['calls'], 'fjernpasset tegner ikke rutene nærpasset tegner hele', {'fjern': r['far']['calls'], 'nær': r['near']['calls']})
        check(not errs, 'ingen sidefeil', errs[:3])
        await br.close()

asyncio.run(main())
