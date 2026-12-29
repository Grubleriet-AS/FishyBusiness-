// The middle version of a boat model (lodm: the other players' boats and the fleet within 150 m, and your own at a middle distance) made
// from her near one (lod0) in a GLB that is already exported, without Blender (steg 309, 28.12.2026). bpyutil.export_boat makes it with
// Blender's Decimate where the script builds none of its own (mid=): that takes the corners of a flat face first, and the line where two
// paints meet runs across the flat side of a hull, so the paint's edges came out in teeth; it also works out new normals for the few
// triangles left, so the walls looked crumpled (Jonas 28.12.2026: «Andre sine båter ser ganske dårlige ut»).
//
// Here the corners are welded by place and paint only, so the simplifier (meshoptimizer, MIT) sees each paint's edge as a seam: it may
// slide along the seam and never across it, and no triangle gets corners from two paints. Every corner left is one of the near model's
// own, and takes that corner's normal, shade and colour: of the ones at the place, the one that fits the triangle's own face best.
//
//     npm ci                                                       (once: package.json has meshoptimizer)
//     node tools/boats/mellom.mjs teinekat [juksebat ...] [--dry]  writes src/data/boat-<name>.b64 (--ut=<folder>: there instead): only
//                                                                  lodm is changed, every other part's bytes are as they were (qa/glbdiff.py)
//     node tools/boats/mellom.mjs --maal teinekat [...]            only measures how far lodm is from lod0 (avvik)
//
// The number of triangles is the one lodm had (never more than 40 000 with the moving parts). Run it again after each new export of a
// boat whose script gives export_boat no mid. A script that builds its own middle version (snekke23.py, havkit.py) does not need it.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = path.join(path.dirname(fileURLToPath(import.meta.url)), '..', '..');
const NC = {SCALAR:1, VEC2:2, VEC3:3, VEC4:4}, SZ = {5120:1, 5121:1, 5122:2, 5123:2, 5125:4, 5126:4};
const RD = {5120:'readInt8', 5121:'readUInt8', 5122:'readInt16LE', 5123:'readUInt16LE', 5125:'readUInt32LE', 5126:'readFloatLE'};

export function readGlb(raw){
  if (raw.readUInt32LE(0) !== 0x46546C67) throw new Error('not a GLB');
  const jl = raw.readUInt32LE(12), J = JSON.parse(raw.subarray(20, 20 + jl)); return {J, bin:raw.subarray(28 + jl, 28 + jl + raw.readUInt32LE(20 + jl))};
}
// a part's raw numbers as they are in the file (whole numbers), and its places in metres
export function readPart({J, bin}, name){
  const nd = J.nodes.find(q => q.name === name); if (!nd) return null; const pr = J.meshes[nd.mesh].primitives[0];
  const raw = i => { const A = J.accessors[i], V = J.bufferViews[A.bufferView], n = NC[A.type], s = SZ[A.componentType], st = V.byteStride || n * s, off = (V.byteOffset || 0) + (A.byteOffset || 0), o = new Int32Array(A.count * n);
    for (let k = 0; k < A.count; k++) for (let c = 0; c < n; c++) o[k * n + c] = bin[RD[A.componentType]](off + k * st + c * s); return o; };
  const q = raw(pr.attributes.POSITION), t = nd.translation || [0, 0, 0], s = nd.scale || [1, 1, 1], pos = new Float32Array(q.length);
  for (let i = 0; i < q.length; i++) pos[i] = Math.max(q[i] / 32767, -1) * s[i % 3] + t[i % 3];
  return {pos, q, nor:raw(pr.attributes.NORMAL), col:raw(pr.attributes.COLOR_0), pnt:raw(pr.attributes._PAINT), idx:Uint32Array.from(raw(pr.indices)), nd};
}
// the paint of a corner without the baked shade: rgb 0-255
const bare = (M, i) => { const a = Math.max(M.pnt[i * 4 + 1], 13) / 255; return [M.col[i * 4] / a, M.col[i * 4 + 1] / a, M.col[i * 4 + 2] / a]; };
const LIKE = 20;     // two corners at one place are the same paint when their zone is the same and no channel of the bare paint is further apart

// ---- the geometry both the making and the measuring use
const v = (M, i) => [M.pos[i * 3], M.pos[i * 3 + 1], M.pos[i * 3 + 2]], sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], R = 0.06, CELL = 0.12;
const cellKey = (x, y, z) => (x + 512) * 1048576 + (y + 512) * 1024 + (z + 512);
// the triangles of a part that come within R of a place, by cells of 12 cm: grid(M)(p)
function grid(M){
  const G = new Map(), h = CELL * 0.87;
  for (let t = 0; t < M.idx.length / 3; t++){ const p = [0, 1, 2].map(q => v(M, M.idx[t * 3 + q])), lo = [0, 1, 2].map(c => Math.floor((Math.min(p[0][c], p[1][c], p[2][c]) - R) / CELL)), hi = [0, 1, 2].map(c => Math.floor((Math.max(p[0][c], p[1][c], p[2][c]) + R) / CELL));
    const f = cross(sub(p[1], p[0]), sub(p[2], p[0])), fl = Math.hypot(...f) || 1;
    for (let x = lo[0]; x <= hi[0]; x++) for (let y = lo[1]; y <= hi[1]; y++) for (let z = lo[2]; z <= hi[2]; z++){
      if (Math.abs(dot(f, sub([(x + 0.5) * CELL, (y + 0.5) * CELL, (z + 0.5) * CELL], p[0]))) / fl > R + h) continue;   // (the face's plane does not come near the cell)
      const k = cellKey(x, y, z), L = G.get(k); if (L) L.push(t); else G.set(k, [t]); } }
  return p => G.get(cellKey(Math.floor(p[0] / CELL), Math.floor(p[1] / CELL), Math.floor(p[2] / CELL))) || [];
}
// is there a face looking the same way as n between a and b metres from p along n (Möller and Trumbore), one that ok(t) takes
const face = (M, L, p, n, a, b, ok) => L.some(t => { const o = v(M, M.idx[t * 3]), e1 = sub(v(M, M.idx[t * 3 + 1]), o), e2 = sub(v(M, M.idx[t * 3 + 2]), o), h = cross(n, e2), d = dot(e1, h); if (Math.abs(d) < 1e-12) return false;
  const s = sub(p, o), u = dot(s, h) / d; if (u < 0 || u > 1) return false; const q = cross(s, e1), w = dot(n, q) / d; if (w < 0 || u + w > 1) return false;
  const r = dot(e2, q) / d, f = cross(e1, e2); return r > a && r < b && dot(f, n) > 0.7 * Math.hypot(...f) && (!ok || ok(t)); });

// the near model as the simplifier is to see it: one point per place and paint
function weld(M){
  const n = M.pos.length / 3, at = new Map(), P = [], of = new Uint32Array(n), W = [];
  for (let i = 0; i < n; i++){
    const k = M.q[i * 3] + ',' + M.q[i * 3 + 1] + ',' + M.q[i * 3 + 2], b = bare(M, i), z = M.pnt[i * 4]; let L = at.get(k); if (!L) at.set(k, L = []);
    let w = L.find(j => P[j].z === z && P[j].b.every((v, c) => Math.abs(v - b[c]) <= LIKE));
    if (w === undefined){ w = P.length; P.push({z, b, i}); W.push([]); L.push(w); }
    of[i] = w; W[w].push(i);
  }
  return {of, W, n:P.length, first:P.map(p => p.i)};
}

// the loose parts of a mesh (what hangs together by its places): which part each triangle is in, the hull (the one with the largest box), and
// what lies on the hull (30 % or more of its faces have the hull's face 0.5 mm to 2 cm behind them: the stripes, the draught marks, the
// thruster's sign, the plates round the scuppers)
function pieces(M){
  const {pos, idx:I} = M, n = pos.length / 3, par = Int32Array.from({length:n}, (_, i) => i), f = i => { while (par[i] !== i) i = par[i] = par[par[i]]; return i; }, at = new Map(), C = new Map(), G = grid(M);
  for (let i = 0; i < n; i++){ const k = pos[i * 3] + ',' + pos[i * 3 + 1] + ',' + pos[i * 3 + 2]; if (at.has(k)) par[f(i)] = f(at.get(k)); else at.set(k, i); }
  for (let k = 0; k < I.length; k += 3){ par[f(I[k])] = f(I[k + 1]); par[f(I[k + 2])] = f(I[k + 1]); }
  for (let k = 0; k < I.length; k += 3){ const r = f(I[k]); let c = C.get(r); if (!c) C.set(r, c = {T:[], lo:[Infinity, Infinity, Infinity], hi:[-Infinity, -Infinity, -Infinity], on:false}); c.T.push(k / 3); for (let q = 0; q < 3; q++) for (let e = 0; e < 3; e++){ const x = pos[I[k + q] * 3 + e]; if (x < c.lo[e]) c.lo[e] = x; if (x > c.hi[e]) c.hi[e] = x; } }
  let hull = null; for (const c of C.values()){ c.v = c.hi.reduce((s, x, e) => s * (x - c.lo[e]), 1); if (!hull || c.v > hull.v) hull = c; }
  for (const c of C.values()){ if (c === hull) continue; let on = 0, of = 0; const step = Math.max(1, Math.floor(c.T.length / 100));
    for (let j = 0; j < c.T.length; j += step){ const p = [0, 1, 2].map(q => v(M, I[c.T[j] * 3 + q])), m = [0, 1, 2].map(e => (p[0][e] + p[1][e] + p[2][e]) / 3), g = cross(sub(p[1], p[0]), sub(p[2], p[0])), l = Math.hypot(...g); if (!l) continue; of++;
      if (face(M, G(m), m, g.map(x => x / l), -0.02, -0.0005, t => C.get(f(I[t * 3])) === hull)) on++; }
    c.on = of > 0 && on / of >= 0.3; }
  return {of:i => C.get(f(i)), hull, G};
}
// how much a part's own error counts against the others', by scaling it before the simplifier sees it (the loose parts do not touch, so each
// may have its own scale): what lies on the hull ON times, for the straight pieces of a stripe cut into the curved hull, and the hull HULL times
const HULL = 2, ON = 4;
// the weights of the paint, the baked shade and the normal against the place, tuned on the five (more shade weight: the dark corners under the
// gunwale stay; more normal weight: round corners keep their faces, but thin stripes on the hull begin to sink)
const WC = 0.02, WA = 0.08, WN = 0.08;

export async function simplify(M, target){
  const { MeshoptSimplifier:MS } = await import('meshoptimizer'); await MS.ready;
  const {of, W, n, first} = weld(M), pos = new Float32Array(n * 3), att = new Float32Array(n * 7);
  for (let w = 0; w < n; w++){ const i = first[w], b = bare(M, i); for (let c = 0; c < 3; c++){ pos[w * 3 + c] = M.pos[i * 3 + c]; att[w * 7 + c] = b[c] / 255; }
    att[w * 7 + 3] = W[w].reduce((s, j) => s + M.pnt[j * 4 + 1], 0) / W[w].length / 255;
    const m = [0, 1, 2].map(c => W[w].reduce((s, j) => s + M.nor[j * 3 + c], 0)), l = Math.hypot(...m) || 1; for (let c = 0; c < 3; c++) att[w * 7 + 4 + c] = m[c] / l; }
  const idx = []; for (let k = 0; k < M.idx.length; k += 3){ const a = of[M.idx[k]], b = of[M.idx[k + 1]], c = of[M.idx[k + 2]]; if (a !== b && b !== c && c !== a) idx.push(a, b, c); }
  const I = Uint32Array.from(idx), Q = pieces({pos, idx:I}), big = pos.map((x, i) => { const c = Q.of(Math.floor(i / 3)); return x * (!c ? 1 : c === Q.hull ? HULL : c.on ? ON : 1); }); let out = null, err = 0;
  for (const e of [0.0005, 0.001, 0.002, 0.004, 0.008, 0.016]){ [out, err] = MS.simplifyWithAttributes(I, big, 3, att, 7, [WC, WC, WC, WA, WN, WN, WN], null, target * 3, e, []); if (out.length <= target * 3) break; }
  if (out.length > target * 3) throw new Error('no further down than ' + out.length / 3 + ' triangles (wanted ' + target + ')');
  // back to the near model's own corners: the one at the place whose normal fits the triangle's face best
  const cor = new Uint32Array(out.length);
  for (let k = 0; k < out.length; k += 3){
    const [a, b, c] = [0, 1, 2].map(q => out[k + q] * 3), u = [0, 1, 2].map(q => pos[b + q] - pos[a + q]), v = [0, 1, 2].map(q => pos[c + q] - pos[a + q]);
    const f = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]];
    for (let q = 0; q < 3; q++){ let best = -1, bd = -Infinity; for (const i of W[out[k + q]]){ const d = f[0] * M.nor[i * 3] + f[1] * M.nor[i * 3 + 1] + f[2] * M.nor[i * 3 + 2]; if (d > bd){ bd = d; best = i; } } cor[k + q] = best; }
  }
  return {idx:cor, err:err * MS.getScale(big, 3)};
}

// how far the middle version is from the near one: points spread evenly over the near model's surface, and at each the nearest face of the
// middle version that looks the same way. farge: the share of the surface whose colour is more than 40 of 255 off in a channel (another
// paint, or a shade that is not there); skygge: the share whose normal is more than 20 degrees off (crumpled); borte: the share with
// nothing within 6 cm (a part left out); sunket: of what lies on the hull in another colour (pieces: the stripes, the marks) and is seen in
// the near model, the share that is covered or gone in the middle version
export function avvik(A, B, N = 24000){
  const GB = grid(B);
  const near = (p, a, b, c) => {   // the closest point of a triangle, as weights (Ericson)
    const ab = sub(b, a), ac = sub(c, a), ap = sub(p, a), d1 = dot(ab, ap), d2 = dot(ac, ap); if (d1 <= 0 && d2 <= 0) return [1, 0, 0];
    const bp = sub(p, b), d3 = dot(ab, bp), d4 = dot(ac, bp); if (d3 >= 0 && d4 <= d3) return [0, 1, 0];
    const vc = d1 * d4 - d3 * d2; if (vc <= 0 && d1 >= 0 && d3 <= 0){ const t = d1 / (d1 - d3); return [1 - t, t, 0]; }
    const cp = sub(p, c), d5 = dot(ab, cp), d6 = dot(ac, cp); if (d6 >= 0 && d5 <= d6) return [0, 0, 1];
    const vb = d5 * d2 - d1 * d6; if (vb <= 0 && d2 >= 0 && d6 <= 0){ const t = d2 / (d2 - d6); return [1 - t, 0, t]; }
    const va = d3 * d6 - d5 * d4; if (va <= 0 && d4 - d3 >= 0 && d5 - d6 >= 0){ const t = (d4 - d3) / (d4 - d3 + d5 - d6); return [0, 1 - t, t]; }
    const s = 1 / (va + vb + vc); return [1 - (vb + vc) * s, vb * s, vc * s]; };
  const mix = (M, arr, st, t, w, m) => { const o = [0, 0, 0]; for (let q = 0; q < 3; q++) for (let c = 0; c < 3; c++) o[c] += w[q] * arr[M.idx[t * 3 + q] * st + c] / m; return o; };
  const at = (M, t, w) => { const p = [0, 0, 0]; for (let q = 0; q < 3; q++){ const c = v(M, M.idx[t * 3 + q]); for (let e = 0; e < 3; e++) p[e] += w[q] * c[e]; } return p; };
  // n points evenly over the triangles T of the near model, and what the middle version has there: its nearest face that looks the same way
  const walk = (T, n, seen) => {
    const cum = []; let sum = 0, j = 0, s = 12345; const rnd = () => (s = (Math.imul(s, 1103515245) + 12345) >>> 0) / 4294967296;
    for (const t of T){ const p = [0, 1, 2].map(q => v(A, A.idx[t * 3 + q])); sum += Math.hypot(...cross(sub(p[1], p[0]), sub(p[2], p[0]))) / 2; cum.push(sum); }
    for (let k = 0; k < n; k++){
      const x = (k + 0.5) / n * sum; while (cum[j] < x) j++; let r1 = rnd(), r2 = rnd(); if (r1 + r2 > 1){ r1 = 1 - r1; r2 = 1 - r2; } const t = T[j], w = [1 - r1 - r2, r1, r2], p = at(A, t, w);
      const m = mix(A, A.nor, 3, t, w, 127), l = Math.hypot(...m) || 1, nn = m.map(q => q / l), c0 = mix(A, A.col, 4, t, w, 1); let bd = R, hit = null;
      for (const u of GB(p)){
        const g = near(p, v(B, B.idx[u * 3]), v(B, B.idx[u * 3 + 1]), v(B, B.idx[u * 3 + 2])), e = Math.hypot(...sub(p, at(B, u, g))); if (e >= bd) continue;
        const mb = mix(B, B.nor, 3, u, g, 127), d = dot(nn, mb) / (Math.hypot(...mb) || 1); if (d < 0.2) continue; bd = e; hit = {u, g, d}; }
      seen(p, nn, c0, hit); }
  };
  const all = Array.from({length:A.idx.length / 3}, (_, t) => t), off = (a, b, lim) => a.some((q, i) => Math.abs(q - b[i]) > lim); let farge = 0, skygge = 0, borte = 0, lagt = 0, sunket = 0;
  walk(all, N, (p, nn, c0, h) => { if (!h){ borte++; return; } if (off(c0, mix(B, B.col, 4, h.u, h.g, 1), 40)) farge++; if (h.d < Math.cos(20 * Math.PI / 180)) skygge++; });
  const P = pieces(A), on = all.filter(t => P.of(A.idx[t * 3]).on);
  // (only what is seen in the near model: a face of another colour behind it, and none in front of it)
  if (on.length) walk(on, N / 4, (p, nn, c0, h) => { const f = M => t => off(c0, [0, 1, 2].map(c => M.col[M.idx[t * 3] * 4 + c]), 60);
    if (!face(A, P.G(p), p, nn, -0.02, -0.0005, f(A)) || face(A, P.G(p), p, nn, 0.0002, 0.03)) return; lagt++;
    if (!h || off(c0, mix(B, B.col, 4, h.u, h.g, 1), 60)){ sunket++; return; } const q = at(B, h.u, h.g); if (face(B, GB(q), q, nn, 0.0002, 0.03, f(B))) sunket++; });
  return {farge:farge / N * 100, skygge:skygge / N * 100, borte:borte / N * 100, sunket:lagt ? sunket / lagt * 100 : 0, lagt};
}

// the file with lodm's five views written over: each other view's bytes are copied as they are
function writeLodm(G, M, cor){
  const {J, bin} = G, nd = J.nodes.find(q => q.name === 'lodm'), pr = J.meshes[nd.mesh].primitives[0], src = M.nd, map = new Map(), I = [], L = [];
  for (const i of cor){ let k = map.get(i); if (k === undefined){ k = L.length; map.set(i, k); L.push(i); } I.push(k); }
  const n = L.length, pb = Buffer.alloc(n * 8), nb = Buffer.alloc(n * 4), cb = Buffer.alloc(n * 4), qb = Buffer.alloc(n * 4), big = n > 65535, ib = Buffer.alloc(I.length * (big ? 4 : 2));
  L.forEach((i, k) => { for (let c = 0; c < 3; c++){ pb.writeInt16LE(M.q[i * 3 + c], k * 8 + c * 2); nb.writeInt8(M.nor[i * 3 + c], k * 4 + c); } for (let c = 0; c < 4; c++){ cb[k * 4 + c] = M.col[i * 4 + c]; qb[k * 4 + c] = M.pnt[i * 4 + c]; } });
  I.forEach((v, k) => big ? ib.writeUInt32LE(v, k * 4) : ib.writeUInt16LE(v, k * 2));
  nd.translation = src.translation; nd.scale = src.scale;   // (the near model's frame, so its whole numbers hold as they are)
  const a = pr.attributes, put = new Map([[a.POSITION, pb], [a.NORMAL, nb], [a.COLOR_0, cb], [a._PAINT, qb], [pr.indices, ib]].map(([i, b]) => { const A = J.accessors[i]; A.count = b === ib ? I.length : n; if (b === ib) A.componentType = big ? 5125 : 5123; return [A.bufferView, b]; }));
  const out = []; let off = 0; J.bufferViews.forEach((V, i) => { const b = put.get(i) || bin.subarray(V.byteOffset || 0, (V.byteOffset || 0) + V.byteLength), pad = (4 - off % 4) % 4; if (pad){ out.push(Buffer.alloc(pad)); off += pad; } V.byteOffset = off; V.byteLength = b.length; out.push(b); off += b.length; });
  if (off % 4){ out.push(Buffer.alloc(4 - off % 4)); off += 4 - off % 4; } J.buffers[0].byteLength = off;
  let j = Buffer.from(JSON.stringify(J)); if (j.length % 4) j = Buffer.concat([j, Buffer.alloc(4 - j.length % 4, 32)]);
  const h = Buffer.alloc(20), h2 = Buffer.alloc(8); h.writeUInt32LE(0x46546C67, 0); h.writeUInt32LE(2, 4); h.writeUInt32LE(28 + j.length + off, 8); h.writeUInt32LE(j.length, 12); h.writeUInt32LE(0x4E4F534A, 16); h2.writeUInt32LE(off, 0); h2.writeUInt32LE(0x004E4942, 4);
  return Buffer.concat([h, j, h2, ...out]);
}

const fmt = a => `colour ${a.farge.toFixed(2)} %, shade ${a.skygge.toFixed(2)} %, missing ${a.borte.toFixed(2)} %, sunk ${a.sunket.toFixed(1)} % of ${a.lagt}`;
async function main(){
  const arg = process.argv.slice(2), names = arg.filter(a => !a.startsWith('--')), only = arg.includes('--maal'), dry = arg.includes('--dry'), ut = (arg.find(a => a.startsWith('--ut=')) || '').slice(5);
  for (const nm of names){
    const f = path.join(ROOT, 'src', 'data', `boat-${nm}.b64`), old = Buffer.from(fs.readFileSync(f, 'utf8'), 'base64'), G = readGlb(old), A = readPart(G, 'lod0'), B = readPart(G, 'lodm');
    if (!A || !B){ console.log(`${nm}: no lod0 or lodm`); continue; }
    console.log(`${nm}: lod0 ${A.idx.length / 3}, lodm ${B.idx.length / 3} triangles: ${fmt(avvik(A, B))}`); if (only) continue;
    const {idx, err} = await simplify(A, B.idx.length / 3), raw = writeLodm(G, A, idx), C = readPart(readGlb(raw), 'lodm');
    console.log(`  new: ${C.idx.length / 3} triangles, ${C.pos.length / 3} corners, off by at most ${(err * 100).toFixed(1)} cm: ${fmt(avvik(A, C))}; ${(old.length / 1024).toFixed(0)} -> ${(raw.length / 1024).toFixed(0)} KB`);
    const to = ut ? path.join(ut, `boat-${nm}.b64`) : f; if (!dry) fs.writeFileSync(to, raw.toString('base64'));
  }
}
if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) await main();
