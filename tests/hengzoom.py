"""The chart zoomed out to the whole country without a hang from the coast's path (klynge:5d89f553, 01.01.2027). The error list had
«Spillet hang i 15 s · kart · sailing», with a trace that ends right after the chart was opened from 3D; what the wheel does is not in the
trace. Zoomed out, vecPath (ui/03a-chart.js) put every ring of the national coast in one Path2D, 15 800 rings and 224 000 points, and in
Chrome each closePath goes through all the points the path has already: the time grows with the rings times the points. Measured with the
whole coast: 1.6 s for one step of the zoom, 6.8 s with the CPU slowed four times, and a new path for each of three steps. Now the rings
are put in small paths that are joined.
Checks, in the chart view:
  1. with the CPU slowed four times, each of the national coast's paths is made in under 1.5 s (the hang message starts at 5 s)
  2. the coast is the same picture, pixel for pixel, as with every ring put in one path, at the same three steps
  3. no page errors
KYST_LITE=1 python3 tests/hengzoom.py. Prints OK or FEIL."""
import asyncio, json
from _env import GAME, boot
from playwright.async_api import async_playwright

URL = GAME if 'no3d' in GAME else GAME.replace('#notut', ',no3d#notut')
LOAD = """async () => { const pk = MAPD.chart0 || MAPD.core; if (!pk.buf) await mapLoad(pk); const v = mapVec(pk, 'coast0'), r = vReader(v.b), n = r.u(); let pts = 0;
  for (let k = 0; k < n; k++){ r.u(); const m = r.u(); pts += m; for (let j = 0; j < m; j++){ r.z(); r.z(); } } return {rings:n, pts}; }"""
# px: km a pixel, one for each step of the zoom (pathStep 0, 1 and 2)
TIME = """() => { CHARTV.paths.clear(); const o = {}; for (const px of [0.5, 1, 2]) for (const out of [false, true]){ const t = performance.now(); chartPath0(px, out);
  o[px + (out ? ' utenfor' : ' kysten')] = Math.round(performance.now() - t); } return o; }"""
# the same rings drawn from one path each time: vecPath's own points, every ring closed in the same path
SAME = """() => { const v = mapVec(MAPD.chart0 || MAPD.core, 'coast0'), one = (tol, out) => { const r = vReader(v.b), n = r.u(), p = new Path2D();
    for (let k = 0; k < n; k++){ r.u(); const m = r.u(), q = []; let x = 0, y = 0, lx = 0, ly = 0, ax = Infinity, ay = Infinity, bx = -Infinity, by = -Infinity;
      for (let j = 0; j < m; j++){ x += r.z(); y += r.z(); ax = Math.min(ax, x); bx = Math.max(bx, x); ay = Math.min(ay, y); by = Math.max(by, y); if (!j || Math.abs(x - lx) + Math.abs(y - ly) >= tol){ q.push(x, y); lx = x; ly = y; } }
      if (bx - ax < tol && by - ay < tol || C0IN(ax, ay, bx, by) === out) continue;
      for (let j = 0; j < q.length; j += 2) j ? p.lineTo(q[j] * 0.01, q[j + 1] * 0.01) : p.moveTo(q[j] * 0.01, q[j + 1] * 0.01); p.closePath(); }
    return p; };
  const pic = (p, px) => { const c = document.createElement('canvas'); c.width = c.height = 900; const g = c.getContext('2d', {willReadFrequently:true}); g.setTransform(1 / px, 0, 0, 1 / px, -500 / px, -500 / px);   // from 500 km in: the Helgeland coast and on
   
    g.fillStyle = '#e8d7a6'; g.strokeStyle = '#8f7d52'; g.lineWidth = px; g.stroke(p); g.fill(p); return g.getImageData(0, 0, 900, 900).data; };
  return [0.5, 1, 2].map(px => { const b = pathStep(px, 0.3); let bad = 0, drawn = 0; for (const out of [false, true]){ const a = pic(chartPath0(px, out), px), w = pic(one(b ? 30 * 2 ** b : 1e-9, out), px);
    for (let i = 0; i < a.length; i++){ if (a[i] !== w[i]) bad++; if (a[i]) drawn++; } } return {step:b, bad, drawn}; }); }"""


def check(ok, what, extra=''):
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + json.dumps(extra, ensure_ascii=False)) if extra != '' else ''), flush=True)


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(); ctx = await br.new_context(viewport={'width': 1280, 'height': 800}); pg = await ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e))); pg.set_default_timeout(180000)
        await boot(pg, URL); await pg.wait_for_function("typeof SIMREADY !== 'undefined' && SIMREADY"); await pg.wait_for_timeout(1500)
        n = await pg.evaluate(LOAD); cdp = await ctx.new_cdp_session(pg); await cdp.send('Emulation.setCPUThrottlingRate', {'rate': 4})
        t = await pg.evaluate(TIME); await cdp.send('Emulation.setCPUThrottlingRate', {'rate': 1})
        check(max(t.values()) < 1500, 'kysten for hele landet lages uten å holde siden', {**n, 'ms': t})
        s = await pg.evaluate(SAME)
        check([q['step'] for q in s] == [0, 1, 2] and all(q['drawn'] > 10000 and not q['bad'] for q in s), 'kysten er det samme bildet som med alle ringene i én bane', s)
        check(not errs, 'ingen sidefeil', errs[:3])
        await br.close()

asyncio.run(main())
