// The net's detours (led.py tverr): from places of the net some kilometres apart, the shortest way by sea on the coast's grid (out/kart.bin,
// ledkart.mjs: cells of 100 m, all water of 6 m or more, dearer beside anything else) to the others, against the way along the net. Where the
// net's is more than `t` times as long and `more` m more, the pair is written out, the shortest first and each counted as a leg before the next
// is asked, so one missing way gives one pair and not all that would use it.
//   node tools/leia/ledtverr.mjs IN.json OUT.json [t] [the longest, m] [m between the places] [more]     IN: {nodes:[[x, y] ...], legs:[[a, b, m] ...]}, OUT: [[a, b, m by the grid, m by the net] ...]
import { readFileSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
const O = join(dirname(fileURLToPath(import.meta.url)), 'out'), [IN, OUT, t = '1.15', far = '45000', apart = '4000', more = '1500'] = process.argv.slice(2), T = +t, R = +far, GAP = +apart, MORE = +more;
const k = JSON.parse(readFileSync(join(O, 'kart.json'))), A = readFileSync(join(O, 'kart.bin')), N = JSON.parse(readFileSync(IN)), P = N.nodes, n = P.length, adj = Array.from({length:n}, () => []);
const put = (a, b, d) => { adj[a].push([b, d]); adj[b].push([a, d]); }; for (const [a, b, d] of N.legs) put(a, b, d);
// the places asked: the busiest first (where ways meet), none nearer another than GAP
const box = new Map(), key = (x, y) => Math.floor(x / GAP) + ',' + Math.floor(y / GAP), H = [], cell = p => { const i = Math.floor((p[0] - k.x0) / k.c), j = Math.floor((p[1] - k.y0) / k.c); return i < 1 || j < 1 || i >= k.w - 1 || j >= k.h - 1 ? -1 : j * k.w + i; };
const C = new Int32Array(n).fill(-1); { let c = 0; const size = []; for (let r = 0; r < n; r++) if (C[r] < 0){ C[r] = c; let m = 1; const st = [r]; while (st.length) for (const [v] of adj[st.pop()]) if (C[v] < 0){ C[v] = c; m++; st.push(v); } size.push(m); c++; } const main = size.indexOf(Math.max(...size)); for (let r = 0; r < n; r++) C[r] = C[r] === main ? 1 : 0; }
for (const i of [...P.keys()].filter(i => C[i] && cell(P[i]) >= 0 && A[cell(P[i])] === 3).sort((a, b) => adj[b].length - adj[a].length || a - b)){ const [x, y] = P[i]; let near = false; for (const u of [-1, 0, 1]) for (const v of [-1, 0, 1]) for (const q of box.get(key(x + u * GAP, y + v * GAP)) || []) if (Math.hypot(P[q][0] - x, P[q][1] - y) < GAP) near = true;
  if (near) continue; H.push(i); const b = key(x, y); if (!box.has(b)) box.set(b, []); box.get(b).push(i); }
// the grid from one place, no farther than R (a queue of steps of 10 m; a cell with anything but deep water beside it costs a quarter more)
const w = k.w, D = new Int32Array(A.length).fill(1 << 30), nb = [[1, 10], [-1, 10], [w, 10], [-w, 10], [w + 1, 14], [w - 1, 14], [1 - w, 14], [-w - 1, 14]], S = Math.floor(R / 10), Q = Array.from({length:32}, () => []);
const dear = new Uint8Array(A.length); for (let i = w + 1; i < A.length - w - 1; i++) if (A[i] === 3) dear[i] = nb.some(([o]) => A[i + o] !== 3) ? 2 : 1;
function flood(s){ const seen = [s]; D[s] = 0; Q[0].push(s); let left = 1; for (let d = 0; left && d <= S; d++){ const q = Q[d & 31]; while (q.length){ const c = q.pop(); left--; if (D[c] !== d) continue; for (const [o, m] of nb){ const e = c + o; if (!dear[e]) continue; const f = d + (dear[e] === 2 ? m + (m >> 2) : m); if (f < D[e] && f <= S){ if (D[e] === 1 << 30) seen.push(e); D[e] = f; Q[f & 31].push(e); left++; } } } } for (const q of Q) q.length = 0; return seen; }
const at = new Map(H.map((i, j) => [cell(P[i]), j])), V = []; H.forEach((i, j) => { const seen = flood(cell(P[i])); for (const c of seen){ const q = at.get(c); if (q > j) V.push([D[c] * 10 * 0.96, i, H[q]]); D[c] = 1 << 30; } });
V.sort((a, b) => a[0] - b[0]);
const L = new Float64Array(n).fill(Infinity); let was = [];
function along(a, b, lim){ for (const v of was) L[v] = Infinity; was = [a]; L[a] = 0; const h = [[0, a]];
  while (h.length){ const u = h[0], l = h.pop(); if (h.length){ let i = 0; for (;;){ let c = 2 * i + 1; if (c >= h.length) break; if (c + 1 < h.length && h[c + 1][0] < h[c][0]) c++; if (h[c][0] >= l[0]) break; h[i] = h[c]; i = c; } h[i] = l; }
    if (u[0] > L[u[1]]) continue; if (u[1] === b) return u[0];
    for (const [v, d] of adj[u[1]]){ const f = u[0] + d; if (f > lim || f >= L[v]) continue; if (L[v] === Infinity) was.push(v); L[v] = f; let i = h.length; h.push(null); while (i > 0){ const p = (i - 1) >> 1; if (h[p][0] <= f) break; h[i] = h[p]; i = p; } h[i] = [f, v]; } }
  return Infinity; }
const out = []; for (const [d, a, b] of V){ const lim = d * T + MORE; if (along(a, b, lim) <= lim) continue; out.push([a, b, Math.round(d), Math.round(Math.min(999999, along(a, b, d * 6 + 20000)))]); put(a, b, d); }
writeFileSync(OUT, JSON.stringify(out)); console.log(H.length + ' steder, ' + V.length + ' par, ' + out.length + ' omveier');
