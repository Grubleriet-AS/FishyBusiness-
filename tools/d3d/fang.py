"""Catch the shader programs the game links (the sea's above all), as the game hands them to WebGL, for tools/d3d/kompiler.py.
Runs here on SwiftShader: python3 tools/d3d/fang.py [hash...]  (each hash a start of its own, e.g. sealvl=0 seamid)
Writes tools/d3d/shadere.json: [{name, vs, fs, hash}] (the sources as linked, one entry per distinct program)."""
import asyncio, json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tests'))
from _env import GAME3D_MIN, boot
from playwright.async_api import async_playwright
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'shadere.json')
INIT = """(() => { const P = window.__P = []; const src = new WeakMap(), att = new WeakMap();
  for (const C of [window.WebGLRenderingContext, window.WebGL2RenderingContext]){ if (!C) continue;
    const ss = C.prototype.shaderSource, as = C.prototype.attachShader, lp = C.prototype.linkProgram, cs = C.prototype.createShader;
    C.prototype.createShader = function(t){ const s = cs.call(this, t); if (s) src.set(s, {t, s:''}); return s; };
    C.prototype.shaderSource = function(sh, s){ const o = src.get(sh); if (o) o.s = s; return ss.call(this, sh, s); };
    C.prototype.attachShader = function(p, sh){ const a = att.get(p) || []; a.push(sh); att.set(p, a); return as.call(this, p, sh); };
    C.prototype.linkProgram = function(p){ const a = att.get(p) || []; let vs = '', fs = '';
      for (const sh of a){ const o = src.get(sh); if (!o) continue; if (o.t === 0x8B31) vs = o.s; else fs = o.s; }
      P.push({vs, fs, gl2: this instanceof (window.WebGL2RenderingContext || function(){}), t: performance.now()}); return lp.call(this, p); }; } })()"""
async def main():
    hashes = sys.argv[1:] or ['sealvl=0', 'seamid', 'sealvl=1,nomid']
    seen, out = set(), []
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        for h in hashes:
            ctx = await br.new_context(viewport={'width': 800, 'height': 600}); await ctx.add_init_script(INIT); pg = await ctx.new_page()
            await boot(pg, GAME3D_MIN + ',' + h)
            await pg.wait_for_function("typeof G3 !== 'undefined' && G3.isActive()", timeout=300000); await pg.wait_for_timeout(1500)
            P = await pg.evaluate('window.__P'); n = 0
            for i, q in enumerate(P):
                k = q['vs'] + '\0' + q['fs']
                if k in seen: continue
                seen.add(k); n += 1
                out.append({'name': '%s_%02d' % (h.replace('=', '').replace(',', '_'), i), 'hash': h, 'vs': q['vs'], 'fs': q['fs'], 'gl2': q['gl2']})
            print(h, len(P), 'programs,', n, 'new'); await ctx.close()
        await br.close()
    json.dump(out, open(OUT, 'w'))
    for o in out: print(o['name'], len(o['vs']), len(o['fs']), 'SEA' if 'uWa[' in o['vs'] else '')
asyncio.run(main())
