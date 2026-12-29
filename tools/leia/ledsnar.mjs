// Straight short cuts for the fairway net (led.py): between two places of the net that see each other over deep open water (out/kart.bin,
// ledkart.mjs: every cell of 100 m on the line and one to each side all water, 6 m or more) wherever the way along the net is more than
// `t` times as long as the straight line, the shortest first, so no way over the net goes round what lies open (a greedy spanner).
//   node tools/leia/ledsnar.mjs IN.json OUT.json [t] [the longest, m]     IN: {nodes:[[x, y] ...], legs:[[a, b] ...]}, OUT: [[a, b] ...]
import { readFileSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
const O = join(dirname(fileURLToPath(import.meta.url)), 'out'), [IN, OUT, t = '1.03', far = '30000'] = process.argv.slice(2), T = +t, R = +far;
const k = JSON.parse(readFileSync(join(O, 'kart.json'))), A = readFileSync(join(O, 'kart.bin')), N = JSON.parse(readFileSync(IN)), P = N.nodes, n = P.length, adj = Array.from({length:n}, () => []);
const len = (a, b) => Math.hypot(P[a][0] - P[b][0], P[a][1] - P[b][1]), put = (a, b) => { const d = len(a, b); adj[a].push([b, d]); adj[b].push([a, d]); };
for (const [a, b] of N.legs) put(a, b);
const at = (x, y) => { const i = Math.floor((x - k.x0) / k.c), j = Math.floor((y - k.y0) / k.c); return i < 0 || j < 0 || i >= k.w || j >= k.h ? 0 : A[j * k.w + i]; };
const sees = (a, b) => { const dx = P[b][0] - P[a][0], dy = P[b][1] - P[a][1], L = Math.hypot(dx, dy), m = Math.ceil(L / 50), nx = -dy / L * 100, ny = dx / L * 100; for (let i = 0; i <= m; i++){ const x = P[a][0] + dx * i / m, y = P[a][1] + dy * i / m; if (at(x, y) !== 3 || at(x + nx, y + ny) !== 3 || at(x - nx, y - ny) !== 3) return false; } return true; };
const I = [...P.keys()].filter(i => adj[i].length).sort((a, b) => P[a][0] - P[b][0]), V = [];
for (let p = 0; p < I.length; p++) for (let q = p + 1; q < I.length && P[I[q]][0] - P[I[p]][0] < R; q++){ const d = len(I[p], I[q]); if (d < R && d > 300 && sees(I[p], I[q])) V.push([d, I[p], I[q]]); }
V.sort((a, b) => a[0] - b[0]);
// how far along the net, no farther than lim
const D = new Float64Array(n).fill(Infinity); let was = [];
function along(a, b, lim){ for (const v of was) D[v] = Infinity; was = [a]; D[a] = 0; const H = [[0, a]];
  while (H.length){ const u = H[0], l = H.pop(); if (H.length){ let i = 0; for (;;){ let c = 2 * i + 1; if (c >= H.length) break; if (c + 1 < H.length && H[c + 1][0] < H[c][0]) c++; if (H[c][0] >= l[0]) break; H[i] = H[c]; i = c; } H[i] = l; }
    if (u[0] > D[u[1]]) continue; if (u[1] === b) return u[0];
    for (const [v, d] of adj[u[1]]){ const f = u[0] + d; if (f > lim || f >= D[v]) continue; if (D[v] === Infinity) was.push(v); D[v] = f; let i = H.length; H.push(null); while (i > 0){ const p = (i - 1) >> 1; if (H[p][0] <= f) break; H[i] = H[p]; i = p; } H[i] = [f, v]; } }
  return Infinity; }
const out = []; for (const [d, a, b] of V) if (along(a, b, d * T) > d * T){ put(a, b); out.push([a, b]); }
writeFileSync(OUT, JSON.stringify(out)); console.log(V.length + ' par ser hverandre, ' + out.length + ' snarveier');
