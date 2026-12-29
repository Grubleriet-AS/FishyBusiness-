// The faces of a boat's GLB that one sees from behind (no Blender needed). The game draws both sides of a face and turns the light to the eye
// (view3d/12-skiff.js LITN_FS), so nothing is a hole; but the shade baked into the corners (bpyutil.bake_ao) is reckoned from the side the
// face turns to, so a turned face shows the dark of the inside or the light of the wrong side as a spot (the snekke's stern, 28.12.2026).
// The boat is drawn from every side, straight on, and where the nearest face turns its back to the eye, the points are gathered into places:
// the paint zone, where in the game's frame (x to starboard, y over the water, z aft), how large it looks from the worst side, and from where.
//
//     node tools/boats/qa/bakside.mjs src/data/boat-snekke23.b64 [...] [--part lod0|lodm|lod1] [--min cm2] [--all]
//
// bpyutil.turn_out runs it before the bake (--raw: how many points of each polygon are seen from the front and from behind) and turns the
// faces that are only ever seen from behind. What is left here are thin sheets and open tubes, seen from both sides. Places smaller than --min
// (1.5 cm² from the worst side) are only counted.
import fs from 'fs';
import { basename } from 'path';

const arg = process.argv.slice(2), opt = (k, d) => { const i = arg.indexOf(k); return i < 0 ? d : arg[i + 1]; };
const PART = opt('--part', 'lod0'), MIN = +opt('--min', 1.5), ALL = arg.includes('--all'), files = arg.filter(a => /\.(b64|glb)$/.test(a));

export function load(path, part = 'lod0'){
  let raw = fs.readFileSync(path); if (path.endsWith('.b64')) raw = Buffer.from(raw.toString(), 'base64');
  const jl = raw.readUInt32LE(12), J = JSON.parse(raw.subarray(20, 20 + jl).toString()), bo = 20 + jl + 8, nd = J.nodes.find(n => n.name === part); if (!nd) return null;
  const pr = J.meshes[nd.mesh].primitives[0], view = ai => { const A = J.accessors[ai], B = J.bufferViews[A.bufferView]; return [A, bo + (B.byteOffset || 0), B.byteLength]; };
  const [A, p0] = view(pr.attributes.POSITION), [, z0, zl] = view(pr.attributes._PAINT), [I, i0] = view(pr.indices), t = nd.translation || [0, 0, 0], s = nd.scale || [1, 1, 1];
  const V = new Float32Array(A.count * 3); for (let i = 0; i < A.count; i++) for (let k = 0; k < 3; k++) V[i * 3 + k] = t[k] + s[k] * raw.readInt16LE(p0 + i * 8 + k * 2) / 32767;
  const st = zl / A.count, zone = new Uint8Array(A.count); for (let i = 0; i < A.count; i++) zone[i] = raw[z0 + i * st];
  const idx = new Uint32Array(I.count), w = I.componentType === 5123; for (let i = 0; i < I.count; i++) idx[i] = w ? raw.readUInt16LE(i0 + i * 2) : I.componentType === 5122 ? raw.readInt16LE(i0 + i * 2) : raw.readUInt32LE(i0 + i * 4);
  if (I.extras && I.extras.hi) for (let i = 0, hi = 0; i < I.count; i++){ const x = idx[i] = hi - (idx[i] | 0); if (x >= hi) hi = x + 1; }   // (mellom.mjs told)
  return {V, zone, idx};
}

// one look at the boat along d (from the eye towards her), px metres to a point: hit(the triangle, whether it is seen from behind) for every point
function look({V, zone, idx}, d, px, hit){
  const up = Math.abs(d[1]) > 0.98 ? [0, 0, -1] : [0, 1, 0], cr = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], nm = a => { const l = Math.hypot(...a); return a.map(v => v / l); };
  const r = nm(cr(d, up)), u = cr(r, d), n = V.length / 3, S = new Float32Array(n * 3); let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9;
  for (let i = 0; i < n; i++){ const x = V[i * 3], y = V[i * 3 + 1], z = V[i * 3 + 2], a = (x * r[0] + y * r[1] + z * r[2]) / px, b = (x * u[0] + y * u[1] + z * u[2]) / px; S[i * 3] = a; S[i * 3 + 1] = b; S[i * 3 + 2] = x * d[0] + y * d[1] + z * d[2];
    if (a < x0) x0 = a; if (a > x1) x1 = a; if (b < y0) y0 = b; if (b > y1) y1 = b; }
  const W = Math.ceil(x1 - x0) + 2, H = Math.ceil(y1 - y0) + 2, Z = new Float32Array(W * H).fill(1e9), B = new Int32Array(W * H).fill(-1), K = new Uint8Array(W * H);
  for (let t = 0; t < idx.length; t += 3){
    const a = idx[t] * 3, b = idx[t + 1] * 3, c = idx[t + 2] * 3, ax = S[a] - x0, ay = S[a + 1] - y0, bx = S[b] - x0, by = S[b + 1] - y0, cx = S[c] - x0, cy = S[c + 1] - y0;
    const D = (bx - ax) * (cy - ay) - (cx - ax) * (by - ay); if (Math.abs(D) < 1e-7) continue; const back = D < 0;       // (right-handed: counter-clockwise faces the eye)
    const X0 = Math.max(0, Math.ceil(Math.min(ax, bx, cx) - 0.5)), X1 = Math.min(W - 1, Math.floor(Math.max(ax, bx, cx) - 0.5)), Y0 = Math.max(0, Math.ceil(Math.min(ay, by, cy) - 0.5)), Y1 = Math.min(H - 1, Math.floor(Math.max(ay, by, cy) - 0.5));
    for (let y = Y0; y <= Y1; y++) for (let x = X0; x <= X1; x++){ const X = x + 0.5, Y = y + 0.5, w1 = ((X - ax) * (cy - ay) - (cx - ax) * (Y - ay)) / D, w2 = ((bx - ax) * (Y - ay) - (X - ax) * (by - ay)) / D; if (w1 < 0 || w2 < 0 || w1 + w2 > 1) continue;
      // (a face lying on another, dirt on paint: half a millimetre is not in front)
      const z = S[a + 2] + w1 * (S[b + 2] - S[a + 2]) + w2 * (S[c + 2] - S[a + 2]) + (back ? 0.0005 : 0), q = y * W + x; if (z >= Z[q]) continue; Z[q] = z; B[q] = t; K[q] = back; } }
  for (let q = 0; q < W * H; q++) if (B[q] >= 0) hit(B[q], K[q]);
}

const DIRS = []; for (const el of [-20, 8, 30, 58]) for (let az = 0; az < 360; az += 30) DIRS.push([el, az]); DIRS.push([90, 0]);
const along = (el, az) => { const e = el * Math.PI / 180, a = az * Math.PI / 180; return [-Math.cos(e) * Math.sin(a), -Math.sin(e), Math.cos(e) * Math.cos(a)]; };    // (az 0: seen from ahead, 90: from starboard, 180: from astern)

export function backsides(M, px = 0.004, grid = 0.12){
  const {V, zone, idx} = M, P = new Map();
  for (const [el, az] of DIRS){ const C = new Map();
    look(M, along(el, az), px, (t, back) => { if (!back) return; const c = [0, 1, 2].map(k => (V[idx[t] * 3 + k] + V[idx[t + 1] * 3 + k] + V[idx[t + 2] * 3 + k]) / 3), k = zone[idx[t]] + ':' + c.map(v => Math.round(v / grid)).join(','); let r = C.get(k); if (!r) C.set(k, r = {n:0, c:[0, 0, 0]}); r.n++; for (let j = 0; j < 3; j++) r.c[j] += c[j]; });
    for (const [k, r] of C){ const cm = r.n * px * px * 1e4, p = P.get(k); if (!p || cm > p.cm) P.set(k, {cm, views:(p ? p.views : 0) + 1, zone:+k[0], at:r.c.map(v => +(v / r.n).toFixed(3)), el, az}); else p.views++; } }
  return [...P.values()].sort((a, b) => b.cm - a.cm);
}

// --raw in out: in = [points, triangles] u32, the points f32 x 3, the triangles u32 x 3, each triangle's polygon u32; out = for each polygon the
// points it is seen in from the front and from behind, u32 x 2
if (process.argv[1] && process.argv[1].endsWith('bakside.mjs') && arg[0] === '--raw'){
  const b = fs.readFileSync(arg[1]), ab = b.buffer.slice(b.byteOffset, b.byteOffset + b.length), [n, m] = new Uint32Array(ab, 0, 2), V = new Float32Array(ab, 8, n * 3), idx = new Uint32Array(ab, 8 + n * 12, m * 3), poly = new Uint32Array(ab, 8 + n * 12 + m * 12, m);
  let np = 0; for (const p of poly) np = Math.max(np, p + 1); const S = new Uint32Array(np * 2);
  for (const [el, az] of DIRS) for (const off of [0, 15]) if (el < 90 || !off) look({V, idx}, along(el + off / 2, az + off), 0.003, (t, back) => { S[poly[t / 3] * 2 + (back ? 1 : 0)]++; });
  fs.writeFileSync(arg[2], Buffer.from(S.buffer)); process.exit(0); }

if (process.argv[1] && process.argv[1].endsWith('bakside.mjs')){
  let bad = 0;
  for (const f of files){ const M = load(f, PART); if (!M){ console.log(basename(f), 'har ikke', PART); continue; }
    const L = backsides(M), big = L.filter(p => p.cm >= MIN); bad += big.length;
    console.log(`${basename(f).padEnd(28)} ${PART}  ${big.length} steder over ${MIN} cm², ${L.length - big.length} mindre`);
    for (const p of ALL ? L : big.slice(0, 60)) console.log(`   sone ${p.zone}  ${p.cm.toFixed(1).padStart(6)} cm²  (${p.at.join(', ')})  sett fra ${p.el}° høyde, ${p.az}° rundt, ${p.views} sider`); }
  process.exit(bad ? 1 : 0);
}
