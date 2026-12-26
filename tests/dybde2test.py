# The chart's own depths round the harbours, the same for all who ask (DY2, steg 288, 23.12.2026; docs/planer/dybde-naer-land.md):
#   1. With the try-out #dybde2 depthF, depthNav, Autonav's farbDepth, its field (worked out in the worker, both ways a tile can be gathered) and the 3D view's ground (terrH,
#      the renderer in a closure of its own over the same map, no picture drawn) give the same depth at the same place, at most 0.3 m
#      apart: 250 points of water at each of seven harbours in the south, the middle and the north, and the window's edge without a step.
#      The shore texture has it too, cell by cell, where two windows lie over each other as well.
#   2. Without it no window is fetched, and the numbers are the ones the game had: `python3 tests/dybde2test.py av` prints them as one
#      figure a harbour (every bit of every number counts), to hold against a build from before (KYST_DIST=<folder>).
import asyncio, json, sys
from playwright.async_api import async_playwright
from _env import GAME_TUT, boot
AV = len(sys.argv) > 1 and sys.argv[1] == 'av'
# (the window's middle in the game's metres: tools/map/sjokart.py's manifest)
PLACES = [('Egersund', 225065, 1535575), ('Lindesnes', 287340, 1589740), ('Ålesund', 294360, 1092200), ('Mausund', 439090, 952165), ('Træna', 620400, 671845), ('Kamøyvær', 1143110, 132380), ('Båtsfjord', 1290200, 148065)]

# the renderer's ground read without a picture: the built page's own G3, in a closure of its own, with the ground's packs taken as in
GROUND = r"""() => { const src = Array.from(document.scripts, s => s.textContent).find(s => s.includes('const G3 = (() => {') && s.includes('function terrRaw(')), a = src.indexOf('const G3 = (() => {'), b = src.indexOf('\n})();', a);
  return src.slice(a, b).replace('function terrRaw(', "window.T3 = {at:async (x, z) => { HG = true; gl = gl || new Proxy({}, {get:() => () => ({})}); bv.x = x; bv.z = z; await Promise.all(mapPacksIn('view', x / 1000 - 1.2, z / 1000 - 1.2, x / 1000 + 1.2, z / 1000 + 1.2).map(mapLoad)); SITEK = ''; SITES = null; }, h:terrH, lm:(...a) => lmSjo(...a), shoal:(n, f) => { const J = {S2:n, st:5, dat:new Uint8Array(n * n * 4)}; shoalPrep(J); for (let k = 0; k < n * n; k++) shoalCell(J, k, ...f(k % n)); while (!shoalSweep(J, 0)); return Array.from(J.T.slice(0, n)); }};\n  function terrRaw(") + "\n})();"; }"""

MEASURE = r"""async ([X, Z, on]) => {
  const p0 = {x:X / 1000, y:Z / 1000}, sleep = ms => new Promise(r => setTimeout(r, ms));
  S.boat.pos = {...p0};
  await mapNeed(p0, 3); if (!await farbNeed([p0], 1.6)) return {err:'farbNeed'};
  for (let k = 0; k < 40; k++){ let l = null; try { l = rorbuSoon(p0, 4); } catch (e){} if (l && !l.pend) break; await sleep(20); }
  await T3.at(X, Z);
  // the points: water, out to the window's edge, the same in every build (a generator of their own)
  let s = 12345; const rnd = () => (s = (Math.imul(s, 1103515245) + 12345) >>> 0) / 4294967296, P = [];
  for (let n = 0; n < 20000 && P.length < 250; n++){ const x = X + (rnd() - 0.5) * 1700, z = Z + (rnd() - 0.5) * 1700; if (!isLand({x:x / 1000, y:z / 1000})) P.push([x, z]); }
  // every bit of a number into a running figure
  const F = new Float64Array(1), B = new Uint32Array(F.buffer), mix = (h, v) => { F[0] = v; h = Math.imul(h ^ B[0], 16777619) >>> 0; return Math.imul(h ^ B[1], 16777619) >>> 0; };
  const R = {n:P.length, layer:0, edge:0, dry:0, unsure:0, F:2166136261, N:2166136261, A:2166136261, G:2166136261, dN:0, dA:0, dG:0, over:[], built:0};
  const fine = typeof depthFineM === 'function' ? depthFineM : () => null;
  for (const [x, z] of P){ const p = {x:x / 1000, y:z / 1000}, d = depthF(p), n = depthNav(p), a = farbDepth(x, z), g = -T3.h(x, z) - farbZC(x, z);
    R.F = mix(R.F, d); R.N = mix(R.N, n); R.A = mix(R.A, a); R.G = mix(R.G, g);
    const f = fine(x, z); if (!f) continue; if (f.b > 0){ R.edge++; continue; }
    R.layer++; if (d < 0) R.dry++; if (f.k === 2) R.unsure++;
    // (what is built stands in the picture as itself: a unit's block, the bed up to its walls' foot, 9 m down, within 6 m, and its fill's slope down to it, 1 in 1.6)
    if (unitsAt(x, z).some(U => { const [lx, lz] = unitL(U, x, z), q = ugeo(U); return blockOut(lx, lz, q) < 6 || fillOut(U, lx, lz) < (d + farbZC(x, z) + 4) / 0.62; })) R.built++;
    else { R.dG = Math.max(R.dG, Math.abs(g - d)); if (Math.abs(g - d) > 0.3) R.over.push(['3D', Math.round(x), Math.round(z), +d.toFixed(2), +g.toFixed(2)]); }
    R.dN = Math.max(R.dN, Math.abs(n - d)); R.dA = Math.max(R.dA, Math.abs(a - d)); if (Math.abs(n - d) > 0.3 || Math.abs(a - d) > 0.3) R.over.push(['sim', Math.round(x), Math.round(z), +d.toFixed(2), +n.toFixed(2), +a.toFixed(2)]); }
  // Autonav's field in the worker, the tile over the harbour's middle: a cell has the least water at its own middle and its eight neighbours'
  // (and once more off the lattice, `lat`: where a tile has no coast, no depth block or lies at the depth layer's edge, farbFieldJob)
  const field = async lat => { FARB.F.lattice = lat; FARB.F.fld.clear(); const c = 2, F2 = FARB.F, T = F2.N * c, fx = Math.floor(X / T), fz = Math.floor(Z / T); let ok = false; for (let k = 0; k < 6 && !ok; k++) ok = await farbFieldNeed(fx * T + 1, fz * T + 1, (fx + 1) * T - 1, (fz + 1) * T - 1, c);
    const Y = farbFieldTile(c, fx, fz); let h = 2166136261, w = 0, m = 0, dry = 0; if (Y && Y.z) for (let k = 0; k < Y.z.length; k++) h = Math.imul(h ^ Y.z[k], 16777619) >>> 0;
    if (Y && Y.z) for (let q = 0; q < 400; q++){ const i = 1 + Math.floor(rnd() * (F2.N - 2)), j = 1 + Math.floor(rnd() * (F2.N - 2)); let v = Infinity, lay = true;
      for (let b = -1; b <= 1; b++) for (let a = -1; a <= 1; a++){ const x = (fx * F2.N + i + a + 0.5) * c, z = (fz * F2.N + j + b + 0.5) * c; if (on){ const f = fine(x, z); if (!f || f.b > 0) lay = false; } if (isLand({x:x / 1000, y:z / 1000})) lay = false; v = Math.min(v, farbDepth(x, z)); }
      if (!lay || (Y.m && Y.m[j * F2.N + i] !== 255)) continue; m++; const got = Y.z[j * F2.N + i] / F2.zs, want = Math.max(0, Math.min(12.7, v)); if (v <= 0) dry++; w = Math.max(w, Math.abs(got - want)); }
    return {built:!!(Y && Y.z), n:m, worst:+w.toFixed(3), dry, sum:h, here:!(FARB.F.worker)}; };
  R.field = await field(false); if (on){ R.lat = await field(true);
    // what that lattice holds: the bed before the windows and before anything is dredged, for the worker mixes the first in and dredges after
    const c = 2, T = FARB.F.N * c, x0 = Math.floor(X / T) * T, z0 = Math.floor(Z / T) * T, J = await farbRunA(farbFieldJob(c, x0 / T, z0 / T)), q = J && J.dep; let w = 0, m = 0, dug = 0;
    if (q) for (let k = 0; k < q.v.length; k++){ if (q.v[k] < 0) continue; const p = {x:(x0 + (k % q.n) * q.step) / 1000, y:(z0 + Math.floor(k / q.n) * q.step) / 1000}, bed = Math.max(0.8, tileDepth(p, depthWater(p))); m++; w = Math.max(w, Math.abs(q.v[k] - bed)); if (depthOld(p) > bed + 0.1) dug++; }
    R.bed = {n:m, dug, worst:+w.toFixed(4)}; FARB.F.lattice = false; FARB.F.fld.clear(); }
  // over the window's edge, half a metre at a time, in the four readers: the greatest step beside what the bed itself has
  if (on){ let big = 0, n = 0; const lines = [[X - 850, Z, 1, 0], [X + 850, Z, 1, 0], [X, Z - 850, 0, 1], [X, Z + 850, 0, 1]];
    for (const [x0, z0, ux, uz] of lines) for (const off of [-300, 0, 300]){ let last = null; for (let q = -65; q <= 65; q += 0.5){ const x = x0 + ux * q + uz * off, z = z0 + uz * q + ux * off, f = fine(x, z), b = f ? f.b : 1; if (last !== null){ big = Math.max(big, Math.abs(b - last)); n++; } last = b; } }
    R.edgeStep = +big.toFixed(3); R.edgeN = n; }
  // the shore texture's part from the windows (lmSjo, which cuts the ground where the tide stands over it), three pixels a cell, against
  // the depth at each cell's middle: also where two windows lie over each other with other depths (Båtsfjord)
  if (on){ const cv = document.createElement('canvas'), n = 366, c0 = Math.round((X - 915) / 5) * 5, r0 = Math.round((Z - 915) / 5) * 5; cv.width = cv.height = n * 3; const g = cv.getContext('2d', {willReadFrequently:true}); T3.lm(g, c0, r0, n * 5, 0.6);
    const D = g.getImageData(0, 0, n * 3, n * 3).data, zc = farbZC(X, Z), W = sjoIn((X - 915) / 1000, (Z - 915) / 1000, (X + 915) / 1000, (Z + 915) / 1000).map(sjoWin).filter(Boolean); let m = 0, two = 0, w = 0, bad = 0; const V = new Float64Array(n * n).fill(NaN);
    for (let j = 0; j < n; j++) for (let i = 0; i < n; i++){ const f = fine(c0 + i * 5 + 2.5, r0 + j * 5 + 2.5); if (f && f.b === 0) V[j * n + i] = Math.max(-4, Math.min(4, -sjoMix(f, 46) - zc)); }
    for (let j = 1; j < n - 1; j++) for (let i = 1; i < n - 1; i++){ const v = V[j * n + i]; if (v !== v) continue; const k = ((j * 3 + 1) * n * 3 + i * 3 + 1) * 4, d = Math.abs(D[k] / 255 * 8 - 4 - v), a = c0 / 5 + i, b = r0 / 5 + j;
      // (the canvas scales in sixteenths of a cell: an eighth of the way to the neighbours is its own rounding, not another depth)
      let by = 0; for (let q = -1; q <= 1; q++) for (let p = -1; p <= 1; p++){ const u = V[(j + q) * n + i + p]; if (u === u) by = Math.max(by, Math.abs(u - v)); }
      m++; if (W.filter(q => a >= q.i0 && b >= q.j0 && a < q.i0 + q.nx && b < q.j0 + q.nz).length > 1) two++; const over = d - by / 8; w = Math.max(w, over); if (over > 0.05 || D[k + 3] < 250) bad++; }
    R.shore = {n:m, two, worst:+w.toFixed(3), bad}; }
  // the sea by the shore (14-sea.js): the swell's travel time from the land over a flat that dries, which is water there too
  if (on) R.shoal = T3.shoal(8, i => i < 2 ? [true, 0] : [false, i < 6 ? -1.4 : 5]).map(v => +v.toFixed(1));
  R.fetched = MAPD.packs.filter(pk => pk.kind === 'sjo' && pk.buf).length; R.kB = Math.round(MAPD.packs.filter(pk => pk.kind === 'sjo' && pk.buf).reduce((q, pk) => q + pk.bytes, 0) / 1000);
  for (const k of ['dN', 'dA', 'dG']) R[k] = +R[k].toFixed(4); R.nOver = R.over.length; R.over = R.over.slice(0, 6); return R; }"""

# (errs is the one list for the whole run: what a page throws while it is measured counts too, not only what it threw while it opened)
async def page(b, on, errs):
    c = await b.new_context(viewport={'width':1280, 'height':800}); pg = await c.new_page(); got = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:200])); pg.on('request', lambda r: got.append(r.url) if '/map/sjo-' in r.url else None)
    await boot(pg, GAME_TUT + ',vis1#notut,no3d' + (',dybde2' if on else ''))
    await pg.evaluate("S.paused = true"); src = await pg.evaluate(GROUND); await pg.evaluate('() => {\n' + src + '\n}'); return c, pg, got

# «Hvor står fars naust?» (ui/08c-start.js): the plants the new game's own boat cannot come in to by these depths (innWhy, steg 289) are not
# offered, neither at the top, by region nor in the search
START = """async () => { showStart(() => {}); for (let i = 0; i < 600 && !document.getElementById('stGo'); i++) await new Promise(r => setTimeout(r, 100));
  const ids = new Set([...document.querySelectorAll('#startPick [data-id]')].map(e => e.dataset.id)), shut = Object.keys((INNSEILING && INNSEILING.dybde) || {}).filter(id => INNSEILING.dybde[id][S.boat.type] && (portById(id) || {}).mottak);
  document.getElementById('startPick').remove(); return {boat:S.boat.type, n:ids.size, shut:shut.length, shown:shut.filter(id => ids.has(id)).length}; }"""

# The way in through the gap in Husøy's breakwater for the 21 m vessel by the real depths, at the lowest tide there is: the shallow side is shut round her first touch, a low bridge near by
# is then what the search ran into, and it gave up with «the bridge is too low» before its last, softer search (17c-plan.js planBane; 26.12.2026)
GAP = """async () => { S.boat.type = 'kyst21'; if (!S.owned.includes('kyst21')) S.owned.push('kyst21'); applyVessel(); tideH = (H, p) => -tideZC(p); window.ALS_LOW = true; WX_FORCE = {w:3, d:225};
  const q = portById('husoy'), z = {x:854.15362, y:333.51267}; await mapNeed(q.p, 1.4); await mapPreload([q.p], [['sim', 3], ['chart', 3], ['vec', 2]]); await farbNeed([q.p, z], 1.6);
  const at = planEnd('husoy', 'kyst21', 'main'), out = []; for (const [a, b, o] of [[at, z, {from:at}], [z, at, {to:at}]]){ const r = await planBane(a, b, null, Object.assign({kn:BOAT.vmax, exact:true}, o)); out.push(r.bane ? 'ok' : String(r.why[0])); } return out; }"""

async def main():
    bad = 0; errs = []
    def check(ok, msg):
        nonlocal bad; bad += not ok; print(('OK   ' if ok else 'FEIL ') + msg, flush=True)
    async with async_playwright() as p:
        b = await p.chromium.launch()
        c, pg, got = await page(b, False, errs); off = {}
        for name, x, z in PLACES: off[name] = r = await pg.evaluate(MEASURE, [x, z, False]); print('av ', name, json.dumps({k:r.get(k) for k in ('err', 'n', 'F', 'N', 'A', 'G')}), r.get('field', {}).get('sum'), flush=True)
        if AV: await b.close(); print('sidefeil', errs); return
        check(not got and all(not r.get('fetched') and not r.get('layer') for r in off.values()), f'av: ingen vinduer hentet ({len(got)}), ingen dybde fra dem')
        check(all(r['field']['built'] and r['field']['worst'] <= 0.051 for r in off.values()), 'av: bakgrunnstråden har samme dybde som farbDepth (' + ', '.join(str(r['field']['worst']) for r in off.values()) + ')')
        r = await pg.evaluate(START); check(r['shut'] > 0 and r['shown'] == r['shut'], f"av: startvalget har alle mottakene, også de {r['shut']} som er for grunne for båten ({r['boat']}) med de ekte dybdene ({r['shown']} av dem, {r['n']} i alt)")
        await c.close(); c, pg, got = await page(b, True, errs); on = {}
        for name, x, z in PLACES: on[name] = r = await pg.evaluate(MEASURE, [x, z, True]); print('på ', name, json.dumps(r), flush=True)
        n = sum(r['layer'] for r in on.values())
        check(n >= 1000, f'på: {n} punkter der kartets dybde gjelder helt, ved {len(on)} havner')
        check(all(r['dN'] <= 1e-6 for r in on.values()), 'på: depthNav er depthF (' + ', '.join(str(r['dN']) for r in on.values()) + ')')
        check(all(r['dA'] <= 1e-6 for r in on.values()), 'på: farbDepth er depthF, ingen antatt fjære (' + ', '.join(str(r['dA']) for r in on.values()) + ')')
        check(all(r['dG'] <= 0.3 for r in on.values()), 'på: bunnen i 3D høyst 0,3 m fra depthF (' + ', '.join(str(r['dG']) for r in on.values()) + '; ' + str(sum(r['built'] for r in on.values())) + ' punkter inntil et anlegg er ikke med)')
        check(all(r['field']['built'] and r['field']['n'] > 50 and r['field']['worst'] <= 0.051 for r in on.values()), 'på: bakgrunnstråden har samme dybde (' + ', '.join(f"{r['field']['n']}: {r['field']['worst']}" for r in on.values()) + ')')
        check(all(r['lat']['built'] and r['lat']['n'] > 50 and r['lat']['worst'] <= 0.051 for r in on.values()) and any(r['lat']['dry'] for r in on.values()), 'på: og der flisa bygges fra et rutenett i stedet for dybdelagets celler (' + ', '.join(f"{r['lat']['n']}: {r['lat']['worst']}, {r['lat']['dry']} tørre" for r in on.values()) + ')')
        check(all(r['bed']['n'] > 100 and r['bed']['worst'] < 1e-4 for r in on.values()) and any(r['bed']['dug'] for r in on.values()), 'på: rutenettet har bunnen før noe er mudret (' + ', '.join(f"{r['bed']['n']}, {r['bed']['dug']} mudret: {r['bed']['worst']}" for r in on.values()) + ')')
        check(all(r['edgeStep'] <= 0.021 for r in on.values()), 'på: over kanten av vinduet går laget jevnt ut, høyst 2 prosent per halvmeter (' + ', '.join(str(r['edgeStep']) for r in on.values()) + ')')
        check(all(r['shore']['n'] > 50000 and not r['shore']['bad'] for r in on.values()) and any(r['shore']['two'] > 10000 for r in on.values()), 'på: strandteksturen i 3D har samme dybde som leseren, også under to vinduer (' + ', '.join(f"{r['shore']['n']} ruter, {r['shore']['two']} under to: {r['shore']['worst']} m, {r['shore']['bad']} feil" for r in on.values()) + ')')
        check(all(r['shoal'][:2] == [0, 0] and all(a < b for a, b in zip(r['shoal'][1:], r['shoal'][2:])) for r in on.values()), 'på: dønningen kommer inn over det som tørker, det er ikke land (' + ' '.join(str(v) for v in r['shoal']) + ' s)')
        check(all(on[k]['F'] != off[k]['F'] for k in on), 'på: dybden er en annen enn uten')
        check(any(r['dry'] for r in on.values()), 'på: noe av det tørker ved laveste lavvann, og leserne er enige om det')
        check(0 < len(set(got)) <= 7 * 6, f'på: bare vinduene i nærheten er hentet ({len(set(got))} av 370)')
        r = await pg.evaluate(START); check(r['shut'] > 0 and r['shown'] == 0 and r['n'] > 140, f"på: startvalget viser ingen av dem ({r['shown']} av {r['shut']}, {r['n']} i alt)")
        r = await pg.evaluate(GAP); check(r == ['ok', 'ok'], f'på: båten på 21 m kommer ut og inn gjennom moloåpningen på Husøy ({r})')
        check(not errs, 'ingen sidefeil ' + str(errs[:3]))
        await b.close()
    print('ALT OK' if not bad else f'{bad} FEIL')
asyncio.run(main())
