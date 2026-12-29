// The coast as a grid of 100 m for the baking of the fairway net (led.py), out of the game's own packs (tools/map/out/game/: the layers
// `depth` of 50 m and `mask` of 25 m, as src/js/core/01b-mapdata.js reads them): out/kart.bin (a byte a cell) and out/kart.json
// ({x0, y0, c, w, h}). A cell: 0 no water in it (or no pack), 1 some water, 2 all of it water, 3 all of it water of 6 m or more, 4 of 12 m or more
// (havn.py aapent: open water for every boat).
// It says which lines are worth measuring and how long the shortest way by sea is; what goes into the net is measured on the planner's map.
import { readFileSync, writeFileSync, mkdirSync } from 'node:fs';
import { inflateRawSync } from 'node:zlib';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
const HERE = dirname(fileURLToPath(import.meta.url)), GAME = join(HERE, '..', 'map', 'out', 'game'), C = 100;
function med16(raw, n){ const N = n * n, q = new Int32Array(N);
  for (let r = 0; r < n; r++) for (let c = 0; c < n; c++){ const i = r * n + c, z = raw[i] | raw[N + i] << 8, a = c ? q[i - 1] : 0, b = r ? q[i - n] : 0, k = r && c ? q[i - n - 1] : 0, hi = a > b ? a : b, lo = a > b ? b : a; q[i] = (k >= hi ? lo : k <= lo ? hi : a + b - k) + ((z >>> 1) ^ -(z & 1)); }
  return q; }
const man = JSON.parse(readFileSync(join(GAME, 'manifest.json'), 'utf8')), T = man.tile * 1000, P = man.packs.filter(p => p.kind === 'sim');
const tx = P.map(p => p.tile[0]), ty = P.map(p => p.tile[1]), x0 = Math.min(...tx) * T, y0 = Math.min(...ty) * T, w = ((Math.max(...tx) + 1) * T - x0) / C, h = ((Math.max(...ty) + 1) * T - y0) / C, A = new Uint8Array(w * h);
for (const p of P){ const b = readFileSync(join(GAME, p.file)), n = b.readUInt32LE(4), head = JSON.parse(b.subarray(8, 8 + n)), at = 8 + n, D = new Map(), M = new Map();
  for (const e of head.blocks) if (e[0] === 'depth' || e[0] === 'mask') (e[0] === 'depth' ? D : M).set(e[1] + ',' + e[2], [e[1], e[2], inflateRawSync(b.subarray(at + e[3], at + e[3] + e[4]))]);
  for (const [k, [bx, by, raw]] of D){ const d = med16(raw, 200), m = M.get(k), i0 = (bx * 10000 - x0) / C, j0 = (by * 10000 - y0) / C;
    for (let j = 0; j < 100; j++) for (let i = 0; i < 100; i++){ let lo = 1e9, hi = -1e9, land = 0;
      for (let v = 0; v < 2; v++) for (let u = 0; u < 2; u++){ const q = d[(j * 2 + v) * 200 + i * 2 + u]; if (q < lo) lo = q; if (q > hi) hi = q; }
      if (m) for (let v = 0; v < 4; v++) for (let u = 0; u < 4; u++) land += m[2][(j * 4 + v) * 400 + i * 4 + u] === 1 ? 1 : 0;
      A[(j0 + j) * w + i0 + i] = land === 16 || hi <= 0 ? 0 : land || lo <= 0 ? 1 : lo >= 24 ? 4 : lo >= 12 ? 3 : 2; } } }
mkdirSync(join(HERE, 'out'), {recursive:true}); writeFileSync(join(HERE, 'out', 'kart.bin'), A); writeFileSync(join(HERE, 'out', 'kart.json'), JSON.stringify({x0, y0, c:C, w, h}));
const n = [0, 0, 0, 0, 0]; for (const v of A) n[v]++; console.log(w + ' x ' + h, n.map(v => (v / A.length * 100).toFixed(2) + ' %').join(', '));
