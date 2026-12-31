// ===== HOVEDLEDEN: THE LONG WAYS OVER A BAKED NET OF FAIRWAYS (Autonav 2.0 F4, steg 144, 27.12.2026) =====
// The planner (17c-plan.js) searches the map a few metres at a time, which is right for a harbour and the waters round it and far too much
// for a coast: Oslo to Kirkenes filled the page's memory with map and it died after a minute, before the search had begun. A long way
// is therefore taken in three: from where she is out to the fairway, along the net, and from the fairway in to where she is going. The
// two ends are planBane's own, with the harbour manoeuvre and the whole check; what lies between is laid beforehand.
// The net is src/data/hovedled.b64 (tools/leia/led.py): Kystverket's hovedled and biled as today's Autonav has them, straight short cuts
// over open water where the fairways go round, and ways of their own for the big boats where a fairway is too narrow or too shallow for
// them. Every leg was measured on the planner's own map and says what it has room for:
//   w: metres from the leg's line to the nearest thing nobody can pass or water shallower than each of the depths D (60 at most);
//   dm: the least water on it (m at chart datum, 12.7 at most); u: the lowest deck over it (m, from the highest tide; none: 99).
// A boat gets the legs that are wide, deep and high enough for her at the lowest tide there is, and turns from one to the next only where
// her hull has room to swing (hledTurn). So one net serves the skiff and the 75 m ship, and nothing of the coast between is read.
// The file is not in the page: it is fetched the first time a long way is asked for (hledGet), and only the new Autonav asks (planOn).
const HLED = {net:null, q:null, v:'', min:30, least:1, exp:1.5e6, direct:60, round:[1.1, 1.2, 1.3], most:1.6, near:6000, start:1500, sample:400, join:400, snar:[[16000, 24000], 100, 500, [32000, 24000]], tries:4, far:20000, grow:[1, 2], pond:[300, 1000, 2500], rMin:16, uTurn:2.3, swept:700, warm:'', warmR:3,
  deep:6, sea:{r:15000, cell:4000, few:40, step:1000, far:12000, end:2500, tries:12}, long:[1.15, 300, 1.1, 3], over:[0.97, 20000, 1.05], first:[10000, 1e5]};   // (hledSeaEnds, hledReady: m, and how many ways are tried)
// (first: from so many m as the crow flies the planner's own search looks at no more than so many places before the net is asked, where the way is to be shown at once; all of it is made behind that, planBane)
// (min: km as the crow flies before the net is asked first; least: km before it is asked at all, where the planner's own search has looked
// at exp places and is not there (two places 4 km apart by Hitra are 12 km apart by sea); direct: km up to which the planner searches the whole way itself where the net has
// none, or only a clear detour, held against the way by the chart's cells, round times as long: the second where the planner's search has already given up once, the third for a search with no limit of its own on the places it looks at; most: that search is over when all it has left costs so many times the length of the net's way (a metre in a narrow place costs up to two, and the rest of the way is weighed a little up); near: m from an end to where she comes on to the net, about; start: at least; join: m of the net on each
// side of where she comes on to it that are checked on the map with the ends; grow: how far round an end the chart is looked at,
// planCoarseM; snar: how far (m) in along the net's own way a shorter one from each end of a long trip is looked for, how close (m) together the places it may join it at are, and how near (m) the far end of that they are not; swept: m of a ready way out of a harbour, from the berth, that her hull is swept along when it is used, hledReady; pond: how far from her the way out by the chart may start, hledField; uTurn: the most she turns from one leg to the next, radians)

// ---- the file ----
// 'HLD1', the header's length (u32), the header as JSON {n, m, D, made, v, src}, and from the next whole word: X, Y (int32, n each, metres
// on the grid), A, B (uint16, m each: the leg's two places), I, J (uint16, t each: the two legs of a turn), W (uint8, m for each of D), DM (uint8, m:
// decimetres), U (uint8, m: quarter metres, 255 none), K (uint8, t: 8 x which of the header's boats [[L, B, T, squat, R] ...], and how many times her
// own radius is halved). The turns are those the legs' widths shut (hledTurn) and her whole hull, swept round them on the map, does not touch in
// After them, where the header has o {x0, y0, c, w, h, n}, the open water in n bytes (steg 142): squares of c m from x0, y0 (h rows of w) where all the water in them and 100 m to
// every side is 12 m deep or more, room for the biggest vessel, and nothing fixed stands. A row at a time: how many runs of them, and for each the squares from
// the last one's end to it and how many it is, numbers of 7 bits a byte (the eighth: there is more)
// Then, where it has k (the same), the squares of 100 m, written alike, where the chart's cells say she has room and she has not: something stands there that they do not show, or a harbour's own
// depths are less (tools/leia/havn.py skjult; hledClear). And last, where the header has l {n, q, p (the places' ids), t (the types), b (the boats they were searched for: [L, B, T, squat, R, the speed (m/s) of that squat])}, the ready
// ways between the places' berths and the net (steg 142, tools/leia/havn.py), n of them one after the other: place (u16), boat (u8), how many points (u8), leg (u16), length (u16, m),
// the radius she turns on to the leg with towards its B and towards its A (u8 each, m: 0 she cannot, 255 as she comes), the gate (u8: the ways of a place that leave the berth alike),
// then each point, from the berth to the leg: X, Y (int16, quarter metres from the leg's A), the radius (u8, m, 0 her own) and the speed (u8, tenths of m/s, 0 her own). And q
// manoeuvres (17c-plan.js planHavnPts): place (u16), type (u8), the gate and 128 for the way in (u8), where it meets the way (u8, half lengths past PLAN.havn's own distance), how many
// moves (u8), the moves, three bits each, the lowest first
function hledRead(b){
  if (!b || b.length < 12 || b[0] !== 72 || b[1] !== 76 || b[2] !== 68 || b[3] !== 49) throw new Error('hovedled: not the net');
  const hl = b[4] | b[5] << 8 | b[6] << 16 | b[7] << 24; let s = ''; for (let i = 0; i < hl; i++) s += String.fromCharCode(b[8 + i]);
  const h = JSON.parse(s), n = h.n, m = h.m, K = h.D.length, c = h.t || 0; let at = 8 + hl; at += (4 - at % 4) % 4;
  if (b.length < at + 8 * n + 4 * m + m * (K + 2) + 5 * c) throw new Error('hovedled: cut short');
  const buf = b.slice(at).buffer, X = new Int32Array(buf, 0, n), Y = new Int32Array(buf, 4 * n, n), A = new Uint16Array(buf, 8 * n, m), B = new Uint16Array(buf, 8 * n + 2 * m, m), T = 8 * n + 4 * m, o = T + 4 * c;
  return hledNet({n, m, D:h.D, v:h.v || '', X, Y, A, B, W:new Uint8Array(buf, o, m * K), DM:new Uint8Array(buf, o + m * K, m), U:new Uint8Array(buf, o + m * (K + 1), m),
    boats:h.boats || [], TI:new Uint16Array(buf, T, c), TJ:new Uint16Array(buf, T + 2 * c, c), TK:new Uint8Array(buf, o + m * (K + 2), c), sea:h.o ? hledSeaRead(h.o, new Uint8Array(buf, o + m * (K + 2) + c, h.o.n)) : null,
    hid:h.k ? hledSeaRead(h.k, new Uint8Array(buf, o + m * (K + 2) + c + h.o.n, h.k.n)) : null, veier:h.l ? hledLeads(h.l, new DataView(buf, o + m * (K + 2) + c + (h.o ? h.o.n : 0) + (h.k ? h.k.n : 0))) : null}); }
// the open water: {x0, y0, c, w, h, at (where each row's runs begin in E), E (each run's first square and the one after its last)}
function hledSeaRead(h, B){ const at = new Int32Array(h.h + 1), E = []; let i = 0; const num = () => { let v = 0, s = 0, b; do { b = B[i++]; v |= (b & 127) << s; s += 7; } while (b & 128); return v; };
  for (let j = 0; j < h.h; j++){ at[j] = E.length; let x = 0; for (let n = num(); n > 0; n--){ x += num(); E.push(x); x += num(); E.push(x); } } at[h.h] = E.length; return Object.assign({}, h, {at, E:Uint16Array.from(E)}); }
function hledSeaAt(O, x, z){ const i = Math.floor((x - O.x0) / O.c), j = Math.floor((z - O.y0) / O.c); if (j < 0 || j >= O.h || i < 0) return false; let lo = O.at[j], hi = O.at[j + 1]; const E = O.E; while (lo < hi){ const m = (lo + hi) >> 1; if (E[m] <= i) lo = m + 1; else hi = m; } return ((lo - O.at[j]) & 1) === 1; }
// the least depth (m) the chart's cells have in a square of 100 m, by its numbers from the frame's origin, and half a square round it: 0 where the coast's mask has land there, -1 where it is not in
function hledDeep(I, J){ const L = MAPD.L && MAPD.L.depth; if (!L) return -1; let lo = 1e9; for (let b = -1; b <= 2; b++) for (let a = -1; a <= 2; a++){ const u = 2 * I + a, v = 2 * J + b; let q = -1; try { q = u >= L.ix0 && u < L.ix0 + L.nx && v >= L.iy0 && v < L.iy0 + L.ny && mapPackOf(L, Math.floor(u / L.n), Math.floor(v / L.n)) ? rcell(L, u, v) : depthF({x:(u + 0.5) * L.c, y:(v + 0.5) * L.c}); } catch (e){ return -1; } if (q < lo) lo = q; if (lo <= 0) return lo; }
  const M = MAPD.L.mask; for (let b = -2; b < 6; b++) for (let a = -2; a < 6; a++){ const u = 4 * I + a, v = 4 * J + b; if (u < M.ix0 || v < M.iy0 || u >= M.ix0 + M.nx || v >= M.iy0 + M.ny || !mapPackOf(M, Math.floor(u / M.n), Math.floor(v / M.n))) continue; let q = 1; try { q = rcell(M, u, v); } catch (e){ return -1; } if (q === 1) return 0; } return lo; }
// whether a boat that needs `need` m of water has nothing to look out for at x, z: the cells have twice that, and HLED.deep at the least, and nothing they do not show is there (N.hid). Twice: a harbour's own depths
// may be down to half of what the cells say before the square is in N.hid (tools/leia/havn.js LED.skjult), so this and that go together
// (known: a Map of the squares asked already, for the same boat)
function hledClear(N, x, z, need, known){ if (N.sea && hledSeaAt(N.sea, x, z)) return true; const I = Math.floor(x / 100), J = Math.floor(z / 100), k = I * 65536 + J; let v = known && known.get(k); if (v === undefined){ v = !hledSeaAt(N.hid, x, z) && hledDeep(I, J) >= Math.max(2 * need, HLED.deep); if (known) known.set(k, v); } return v; }
// a straight line over it: how many metres from its start, and before its end, that are not known open; null where some lie between two that are. Asked for every
// half square: between two places asked she is 100 m at the most from one of them, which is what is kept to the sides
function hledSeaLine(O, x0, z0, x1, z1, most){ const L = Math.hypot(x1 - x0, z1 - z0), n = Math.max(1, Math.ceil(L / (O.c / 2))); let a = -1, last = -1; for (let k = 0; k <= n; k++){ const u = k / n; if (hledSeaAt(O, x0 + (x1 - x0) * u, z0 + (z1 - z0) * u)){ if (a < 0) a = k; else if (last < k - 1) return null; last = k; } else if (a < 0 && k * L / n > most) return null; }
  return a < 0 ? [L, 0] : [a ? Math.min(L, (a + 0.5) * L / n) : 0, last < n ? Math.min(L, (n - last + 0.5) * L / n) : 0]; }
// the ready ways by place: {id: {l:[{b (the boat), i (the leg), len, r:[towards B, towards A], g (the gate), n, at (its points' place in V)} ...], m:{type: {gate, 128 more for the way in: {k, mv}}}}}
function hledLeads(h, V){ const M = new Map(); let at = 0; const u8 = () => V.getUint8(at++), u16 = () => (at += 2, V.getUint16(at - 2, true)), of = () => { const id = h.p[u16()]; let e = M.get(id); if (!e) M.set(id, e = {l:[], m:{}}); return e; };
  for (let k = 0; k < h.n; k++){ const P = of(), b = h.b[u8()], n = u8(), i = u16(), len = u16(), r = [u8(), u8()], g = u8(); P.l.push({b, i, len, r, g, n, at}); at += 6 * n; }
  for (let k = 0; k < h.q; k++){ const P = of(), ty = h.t[u8()], g = u8(), kk = u8(), n = u8(), mv = []; for (let j = 0; j < n; j++){ const o = 3 * j, a = at + (o >> 3); mv.push((V.getUint8(a) | (a + 1 < V.byteLength ? V.getUint8(a + 1) << 8 : 0)) >> (o & 7) & 7); } at += Math.ceil(3 * n / 8); (P.m[ty] || (P.m[ty] = {}))[g] = {k:kk, mv}; }
  M.V = V; return M; }
// one of them as points [[X, Z, radius, speed] ...], from the berth out, for a boat of draught T that turns on R m. The ones slow for their water were so for the boat
// they were laid for, with her draught and her squat at that speed: that is the room this one has too (vAt(m, the most asked for)). A boat that comes faster than
// that one with more squat than she leaves room for has e.v m/s at the most all the way
function hledLeadPts(N, e, R, T, vAt){ const V = N.veier.V, b = e.b, x0 = N.X[N.A[e.i]], z0 = N.Y[N.A[e.i]], out = []; for (let k = 0; k < e.n; k++){ const p = e.at + 6 * k, r = V.getUint8(p + 4) || Math.floor(b[4]); let v = V.getUint8(p + 5) / 10; if (v && vAt && T < b[2] - 1e-6) v = vAt(b[2] + b[3] * (v / b[5]) ** 2 - T, v);
    out.push([x0 + V.getInt16(p, true) / 4, z0 + V.getInt16(p + 2, true) / 4, r < R ? r : 0, v && e.v ? Math.min(v, e.v) : v || e.v || 0]); } return out; }
// the legs' lengths, and the legs that meet at each place (off, adj)
function hledNet(N){ const {n, m, X, Y, A, B} = N, len = new Float64Array(m), off = new Int32Array(n + 1), adj = new Int32Array(2 * m);
  for (let i = 0; i < m; i++){ len[i] = Math.hypot(X[A[i]] - X[B[i]], Y[A[i]] - Y[B[i]]); off[A[i] + 1]++; off[B[i] + 1]++; }
  for (let i = 0; i < n; i++) off[i + 1] += off[i]; const p = off.slice(); for (let i = 0; i < m; i++){ adj[p[A[i]]++] = i; adj[p[B[i]]++] = i; }
  return Object.assign(N, {len, off, adj}); }
// the net, fetched once (null where it cannot be had: the planner then searches the whole way, as far as it reaches)
// (hledVer: the file's name, so a way laid on one net is never sailed on another: styrClearG)
function hledVer(){ if (!HLED.v){ let el = null; try { el = document.getElementById('hovedled'); } catch (e){} const m = el && el.dataset && /hovedled-([0-9a-f]+)\./.exec(el.dataset.src || ''); HLED.v = m ? m[1] : 'side'; } return HLED.v; }
function hledGet(){ hledVer(); if (HLED.net) return Promise.resolve(HLED.net); if (HLED.q) return HLED.q;
  HLED.q = (async () => { try { const el = typeof document !== 'undefined' && document.getElementById('hovedled'); if (!el) return null;
    let b = null; if (el.dataset && el.dataset.src){ await dataGet(el); b = DATAB.get('hovedled'); DATAB.delete('hovedled'); } else b = b64bytes(el.textContent.trim());
    return HLED.net = hledRead(b); } catch (e){ console.warn('hovedled', e); return null; } finally { HLED.q = null; } })();
  return HLED.q; }

// ---- what a boat can use ----
// What she asks of a leg: clr (m to each side: half her beam and the margin), kf and ks (which of the net's depths she must have at full
// speed, with her squat, and slowly; one past the last: none is deep enough), R and rMin (the widest and the tightest she turns), and L, B.
// The water is the chart's own at the lowest tide, so a leg she can use, she can use at any hour. vAt(m): the most speed her squat leaves her with that
// much water for it. The biggest at her top speed asks for more than the deepest the net knows (9.6 m of 9.4): vf is then what she may have over it, not
// slowly all the way (0: her own speed)
function hledNeeds(D, boat, sq, side, R, slow, vAt){ const at = z => { let k = 0; while (k < D.length && D[k] < z - 1e-9) k++; return k; }, z = boat.T + FARB.keel - FARB.eps, K = D.length;
  let kf = at(z + sq), vf = 0; if (kf === K && vAt && D[K - 1] > z){ const v = vAt(D[K - 1] - z); if (v > BANE.vSlow){ kf = K - 1; vf = v; } }
  return {clr:boat.B / 2 + side, side, kf, ks:at(z), vf, R, rMin:Math.max(boat.B / 2, R / HLED.rMin), L:boat.L, B:boat.B, slow:slow || 4}; }
// the most speed (m/s, vmax at most) at which her squat is no more than `room` m; at BANE.vSlow it counts as nothing (planSquat)
function hledV(P, vmax, room){ if (dynSquat(P, vmax, false) <= room) return vmax; let lo = Math.min(vmax, BANE.vSlow), hi = vmax; for (let k = 0; k < 20; k++){ const v = (lo + hi) / 2; if (dynSquat(P, v, false) <= room) lo = v; else hi = v; } return lo; }
// Per leg: 0 shut to her, 1 open at full speed, 2 open slowly (BANE.vSlow: she has the water without her squat). air(x, z): what she
// needs under a deck there, m from the highest tide
// (hledOpen, hledPath and hledField are work for tens of milliseconds on a phone: the G ones give the page a turn, farbRunA)
const hledOpen = (N, q, air) => farbRun(hledOpenG(N, q, air));
function* hledOpenG(N, q, air){ const K = N.D.length, o = new Uint8Array(N.m);
  for (let i = 0; i < N.m; i++){ if (!(i & 255)) yield; const f = q.kf < K && N.W[i * K + q.kf] >= q.clr, s = f || q.ks < K && N.W[i * K + q.ks] >= q.clr; if (!s) continue;
    if (N.U[i] !== 255 && N.U[i] / 4 < air((N.X[N.A[i]] + N.X[N.B[i]]) / 2, (N.Y[N.A[i]] + N.Y[N.B[i]]) / 2)) continue; o[i] = f ? 1 : 2; }
  return o; }
// how wide a leg is for her, m to each side: at the depth she uses it at
const hledW = (N, q, i, o) => N.W[i * N.D.length + (o === 1 ? q.kf : q.ks)];
// The radius (m) she turns f radians at from one leg to the next, w m of room to each side of both and l m of leg to turn on; 0 where
// she cannot. On an arc of radius r her middle leaves the legs' lines by r (1 - cos(f / 2)) at most, to the inner side; and turned by a, her
// stern lies L / 2 sin(a) - r (1 - cos(a)) out on the other side of the leg she comes from (her bow the same of the leg she goes to), the
// most where tan(a) = L / 2r or at the end of the turn. The room is to each side, so it is the greater of the two she needs, not both.
// Her own radius first, then tighter and slower
function hledTurn(q, f, w, l){ if (f < 0.02) return q.R; if (f > HLED.uTurn) return 0; const t = Math.tan(f / 2);
  for (let r = q.R; r >= q.rMin - 1e-9; r /= 2){ const e = Math.min(r, l / t); if (e < q.rMin - 1e-9) return 0;
    const a = Math.min(f, Math.atan(q.L / (2 * e))); if (q.clr + Math.max(e * (1 - Math.cos(f / 2)), q.L / 2 * Math.sin(a) - e * (1 - Math.cos(a))) <= w) return e; }
  return 0; }
// The turns she has though the widths say no: a leg's width is that of its narrower side, and in a turn the land is mostly on the inner side and
// open water where her ends swing out. {the two legs: her radius}: those swept with a boat as long, broad and deep as she is, or more so. They were swept at
// the speed that boat is mostly sent at; where she comes faster, with more squat, .v has the most speed (m/s) she may have in the turn
const hledKey = (N, i, j) => i < j ? i * N.m + j : j * N.m + i;
function hledTurns(N, q, boat, sq, vAt){ const T = new Map(), B = N.boats || []; T.v = new Map();
  const vb = B.map(b => { if (b[0] < boat.L - 1e-6 || b[1] < boat.B - 1e-6 || b[2] < boat.T - 1e-6) return -1; const room = b[2] + b[3] - boat.T; if (room >= sq - 1e-6) return 0; const v = vAt ? vAt(room) : 0; return v > 0 ? v : -1; });
  for (let c = 0; N.TI && c < N.TI.length; c++){ const n = N.TK[c], b = n >> 3, v = vb[b]; if (!(v >= 0)) continue; const r = Math.min(q.R, B[b][4] / (1 << (n & 7))), k = hledKey(N, N.TI[c], N.TJ[c]), r0 = T.get(k);
    if (r < q.rMin - 1e-9 || r0 > r || r0 === r && !(T.v.get(k) > 0 && (!v || v > T.v.get(k)))) continue; T.set(k, r); if (v) T.v.set(k, v); else T.v.delete(k); }
  return T; }
// from leg i to leg j: hledTurn's, or the turn swept
function hledTurnAt(N, q, open, i, j, f, l){ const r = hledTurn(q, f, Math.min(hledW(N, q, i, open[i]), hledW(N, q, j, open[j])), l); if (r || !q.t) return r;
  const e = Math.min(q.t.get(hledKey(N, i, j)) || 0, l / Math.tan(f / 2)); return e >= q.rMin - 1e-9 ? e : 0; }
// the most speed she may have in that turn (0: her own)
const hledTurnV = (N, q, open, i, j, f, l) => q.t && q.t.v && q.t.v.size && !hledTurn(q, f, Math.min(hledW(N, q, i, open[i]), hledW(N, q, j, open[j])), l) ? q.t.v.get(hledKey(N, i, j)) || 0 : 0;

// ---- the way through the net ----
// a heap of [what to go by, what it is], the least first
function hledHeap(){ const HF = [], HS = [];
  const push = (f, s) => { let i = HF.length; HF.push(f); HS.push(s); while (i > 0){ const p = (i - 1) >> 1; if (HF[p] <= f) break; HF[i] = HF[p]; HS[i] = HS[p]; i = p; } HF[i] = f; HS[i] = s; };
  const pop = () => { const s = HS[0], lf = HF.pop(), ls = HS.pop(), k = HF.length; if (k){ let i = 0; for (;;){ let c = 2 * i + 1; if (c >= k) break; if (c + 1 < k && HF[c + 1] < HF[c]) c++; if (HF[c] >= lf) break; HF[i] = HF[c]; HS[i] = HS[c]; i = c; } HF[i] = lf; HS[i] = ls; } return s; };
  return {push, pop, HF}; }
// How far (m) every place is from the two ends of the coast over the net, whatever the boat: made once for a net. The coast bends, so as the crow flies
// says little of what is left of a long way, and this nearly all of it: no boat's way is shorter, since what is shut, slow or turned only makes it longer
function* hledEndsG(N){ const {n, X, Y, A, B, len} = N;
  function* far(p){ const d = new Float64Array(n).fill(Infinity), {push, pop, HF} = hledHeap(); let last = p, k = 0; d[p] = 0; push(0, p);
    while (HF.length){ const f = HF[0], q = pop(); if (f > d[q]) continue; last = q; if (!(++k & 63)) yield;
      for (let a = N.off[q]; a < N.off[q + 1]; a++){ const j = N.adj[a], o = A[j] === q ? B[j] : A[j], e = f + len[j]; if (e < d[o]){ d[o] = e; push(e, o); } } }
    return {d, last}; }
  let p = 0, v = -1; for (let i = 0; i < n; i++){ const x = X[i] - X[0], z = Y[i] - Y[0], q = x * x + z * z; if (q > v){ v = q; p = i; } }
  const a = yield* far(p), b = yield* far(a.last); return [a.d, b.d]; }
// The shortest way from any of the starts to any of the goals over the legs open to her. A start: {i (the leg), d (0: she goes from its
// A to its B, 1: the other way), x, z (where she comes on to it), c (m sailed by then)}; a goal the same, c what is left from there.
// Searched over the legs and not the places, since whether she can turn from one leg to the next is hers. Gives {len, legs:[[i, d] ...],
// s, g (the start and the goal taken), exp}; null where there is none
const hledPath = (N, q, open, S0, G0) => farbRun(hledPathG(N, q, open, S0, G0));
function* hledPathG(N, q, open, S0, G0){ const {m, X, Y, A, B, len} = N, g = new Float64Array(2 * m).fill(Infinity), par = new Int32Array(2 * m).fill(-1), from = new Int32Array(2 * m).fill(-1), done = new Uint8Array(2 * m);
  const cost = (i, l) => open[i] === 2 ? l * q.slow : l, tail = s => s & 1 ? B[s >> 1] : A[s >> 1], head = s => s & 1 ? A[s >> 1] : B[s >> 1], goal = new Map(), isG = new Uint8Array(2 * m), on = new Map(), {push, pop, HF} = hledHeap();   // (on: the goals by leg and way)
  for (let k = 0; k < G0.length; k++){ const e = G0[k], s = 2 * e.i + e.d, t = tail(s), c = cost(e.i, Math.hypot(e.x - X[t], e.z - Y[t])) + e.c, o = goal.get(s); if (!o || c < o.c) goal.set(s, {c, k}); isG[s] = 1; const a = on.get(s); if (a) a.push(k); else on.set(s, [k]); }
  // (what is left at the least: as the crow flies to the nearest place a goal can lie, or by how far she and the goals are from the ends of the coast, whichever
  // is more; so she looks towards the goal and not all along the coast. A place no goal can be come to from is Infinity; what cannot be said, NaN, counts for nothing)
  const E = N.ends || (N.ends = yield* hledEndsG(N)), gx = G0.length ? G0[0].x : 0, gz = G0.length ? G0[0].z : 0, gr = G0.reduce((v, e) => Math.min(v, e.c - Math.hypot(e.x - gx, e.z - gz)), Infinity);
  const EG = E.map(d => { let lo = Infinity, hi = -Infinity; for (const e of G0){ const t = tail(2 * e.i + e.d), c = Math.hypot(e.x - X[t], e.z - Y[t]) + e.c; lo = Math.min(lo, d[t] + c); hi = Math.max(hi, d[t] - c); } return [d, lo, hi]; });
  const left = h => { const x = X[h] - gx, z = Y[h] - gz; let v = Math.max(0, Math.sqrt(x * x + z * z) + gr); for (const [d, lo, hi] of EG){ const a = lo - d[h], b = d[h] - hi; if (a > v) v = a; if (b > v) v = b; } return v; };
  let best = Infinity, bs = -1, bg = -1, bp = -1, exp = 0;   // (bs: the last whole leg before the goal's; -1: she comes on to the net and leaves it on the same leg, bp the start)
  for (let k = 0; k < S0.length; k++){ const e = S0[k], s = 2 * e.i + e.d, h = head(s), l = Math.hypot(e.x - X[h], e.z - Y[h]), c = e.c + cost(e.i, l); if (c < g[s]){ g[s] = c; from[s] = k; push(c + left(h), s); }
    for (const j of on.get(s) || []){ const z = G0[j], lz = Math.hypot(z.x - X[h], z.z - Y[h]); if (lz > l) continue; const t = e.c + cost(e.i, l - lz) + z.c; if (t < best){ best = t; bs = -1; bg = j; bp = k; } } }
  while (HF.length){ const f0 = HF[0], s = pop(); if (done[s]) continue; if (f0 >= best) break; done[s] = 1; if (!(++exp & 63)) yield;
    const f = g[s], i = s >> 1, h = head(s), t = tail(s), ux = (X[h] - X[t]) / len[i], uz = (Y[h] - Y[t]) / len[i], l0 = from[s] >= 0 ? Math.hypot(S0[from[s]].x - X[h], S0[from[s]].z - Y[h]) : len[i];
    for (let a = N.off[h]; a < N.off[h + 1]; a++){ const j = N.adj[a]; if (j === i || !open[j]) continue; const s2 = 2 * j + (A[j] === h ? 0 : 1), c2 = cost(j, len[j]); if (f + c2 >= g[s2] && !isG[s2]) continue;   // (come to as cheaply before, or done: whatever the turn costs)
      const h2 = head(s2), fi = Math.acos(Math.max(-1, Math.min(1, ux * (X[h2] - X[h]) / len[j] + uz * (Y[h2] - Y[h]) / len[j]))), r = hledTurnAt(N, q, open, i, j, fi, Math.min(l0, len[j]) / 2); if (!r) continue;
      const base = f + (r < q.R ? (q.R - r) * fi * 2 : 0), G = isG[s2] ? goal.get(s2) : null; if (G && base + G.c < best){ best = base + G.c; bs = s; bg = G.k; }
      const nd = base + c2; if (nd < g[s2]){ g[s2] = nd; par[s2] = s; from[s2] = -1; push(nd + left(h2), s2); } } }
  if (best === Infinity) return null;
  const legs = [[G0[bg].i, G0[bg].d]]; let s = bs; if (bs < 0) return {len:best, legs, s:S0[bp], g:G0[bg], exp};
  for (;;){ legs.push([s >> 1, s & 1]); if (from[s] >= 0) break; s = par[s]; }
  return {len:best, legs:legs.reverse(), s:S0[from[s]], g:G0[bg], exp}; }
// The way as points [[x, z, radius, speed] ...] (m; as a bane's, 17b-bane.js), from where she comes on to the net to where she leaves
// it: the places she turns at with the radius she has room for (and the most speed in the turn, the fifth number), and those where her speed changes. A place she goes straight through is left out
function hledPts(N, q, open, P){ const out = [[P.s.x, P.s.z, 0, 0, 0]], vs = i => open[i] === 2 ? BANE.vSlow : q.vf || 0; let gone = [];
  // (straight through: every place left out lies within 0.6 m of the line from the last kept to the next; a leg cut in parts has its places rounded to the metre)
  const straight = (x, z) => { const a = out[out.length - 1]; return gone.every(p => farbSegD(p[0], p[1], a[0], a[1], x, z) < 0.6); };
  for (let k = 0; k < P.legs.length; k++){ const [i, d] = P.legs[k], last = k === P.legs.length - 1, h = d ? N.A[i] : N.B[i], x = last ? P.g.x : N.X[h], z = last ? P.g.z : N.Y[h]; let r = 0, vt = 0;
    if (!last){ const [j, d2] = P.legs[k + 1], t = d ? N.B[i] : N.A[i], h2 = d2 ? N.A[j] : N.B[j], f = Math.acos(Math.max(-1, Math.min(1, ((N.X[h] - N.X[t]) * (N.X[h2] - N.X[h]) + (N.Y[h] - N.Y[t]) * (N.Y[h2] - N.Y[h])) / (N.len[i] * N.len[j]))));
      gone.push([x, z]); if (f < 0.02 && vs(i) === vs(j) && straight(k + 2 === P.legs.length ? P.g.x : N.X[h2], k + 2 === P.legs.length ? P.g.z : N.Y[h2])) continue;
      const l = Math.min(k ? N.len[i] : Math.hypot(P.s.x - x, P.s.z - z), k + 2 === P.legs.length ? Math.hypot(P.g.x - x, P.g.z - z) : N.len[j]) / 2; r = hledTurnAt(N, q, open, i, j, f, l); vt = hledTurnV(N, q, open, i, j, f, l); if (r >= q.R - 1e-9) r = 0; }
    out.push([x, z, r, vs(i), vt]); gone = []; }
  return out; }

// The way between an end and the net came out a clear detour (`len` m against the `d` the chart's cells gave): for her there is no water where the chart
// has some. The places of that end round p and s (within 2 km), and those the chart's way to goes by p, cost what it takes from now on, and the whole way is
// asked again. true: ask again; false: no detour, or the same place was still the nearest, so the detour is the shortest there is and stands
function hledFar(e, len, d, p, s){ if (len <= d * 1.5 + 2000 || e.far.some(q => q[0] === p[0] && q[1] === p[1])) return false; e.far.push([p[0], p[1]]);
  for (const q of e.S){ const a = Math.hypot(q.x - p[0], q.z - p[1]); if (Math.min(a, Math.hypot(q.x - s.x, q.z - s.z)) < 2000 || d + a <= q.c0 * 1.1) q.c = Math.max(q.c, q.c0 + len - d); }
  return true; }

// The places an end may take kept to those within m metres of it by the chart: what lies farther off is then the net's to answer for, which knows how wide,
// deep and high it is, and the chart does not. true: some were taken out (none where all or no places are that near)
function hledClose(e, m){ const S = e.S.filter(q => q.c0 <= m); if (!S.length || S.length === e.S.length) return false; e.S = S; return true; }

// ---- on to the net and off it ----
// How far it is by water from X, Z to the places round it, over the chart's cells (planCoarseG's: a cell with any water in it is water),
// straight and diagonal steps, m: {at(x, z, m)}. Which boat it is, the cells do not know: whether she can sail it, planBane says
const hledField = (co, X, Z, near) => farbRun(hledFieldG(co, X, Z, near));
function* hledFieldG(co, X, Z, near){ const {W, H, c, v} = co, D = new Float32Array(W * H).fill(Infinity), HF = [], HK = [], R2 = Math.SQRT2;
  const push = (f, k) => { let i = HF.length; HF.push(f); HK.push(k); while (i > 0){ const p = (i - 1) >> 1; if (HF[p] <= f) break; HF[i] = HF[p]; HK[i] = HK[p]; i = p; } HF[i] = f; HK[i] = k; };
  const pop = () => { const s = HK[0], lf = HF.pop(), ls = HK.pop(), k = HF.length; if (k){ let i = 0; for (;;){ let q = 2 * i + 1; if (q >= k) break; if (q + 1 < k && HF[q + 1] < HF[q]) q++; if (HF[q] >= lf) break; HF[i] = HF[q]; HK[i] = HK[q]; i = q; } HF[i] = lf; HK[i] = ls; } return s; };
  // (she may lie by a quay the chart's cells call land, or in a basin no wider than they are: every cell of water within `near` m of her is a start, as far off as it is)
  const gi = Math.floor((X - co.x0) / c), gj = Math.floor((Z - co.z0) / c), r = Math.ceil(near / c);
  for (let j = Math.max(0, gj - r); j <= Math.min(H - 1, gj + r); j++) for (let i = Math.max(0, gi - r); i <= Math.min(W - 1, gi + r); i++){ if (v[j * W + i] !== 1) continue; const d = Math.hypot((i + 0.5) * c + co.x0 - X, (j + 0.5) * c + co.z0 - Z); if (d <= near){ D[j * W + i] = d; push(d, j * W + i); } }
  for (let n = 0; HF.length;){ if (!(++n & 255)) yield; const f = HF[0], k = pop(); if (f > D[k]) continue; const i = k % W, j = (k - i) / W;
    for (let b = -1; b <= 1; b++) for (let a = -1; a <= 1; a++){ if (!a && !b) continue; const x = i + a, z = j + b; if (x < 0 || z < 0 || x >= W || z >= H) continue; const k2 = z * W + x; if (v[k2] !== 1) continue; const nd = Math.fround(f + c * (a && b ? R2 : 1)); if (nd < D[k2]){ D[k2] = nd; push(nd, k2); } } }
  // (at: at a place; or, with m, by a place that may be a quay on land, the least of what is within m of it)
  const at = (x, z, m) => { const i = Math.floor((x - co.x0) / c), j = Math.floor((z - co.z0) / c); let d = i < 0 || j < 0 || i >= W || j >= H ? Infinity : D[j * W + i]; if (!m || d < Infinity) return d;
    for (let b = -Math.ceil(m / c); b <= m / c; b++) for (let a = -Math.ceil(m / c); a <= m / c; a++){ const u = i + a, w = j + b; if (u >= 0 && w >= 0 && u < W && w < H) d = Math.min(d, D[w * W + u] + Math.hypot(a, b) * c); } return d; };
  return {D, at}; }
// The places on the legs open to her that lie within the chart round an end, as hledPath's starts (or its goals: end true): every
// HLED.sample m along a leg, both ways, but none nearer the end than HLED.start (the harbour's own waters are planBane's), nor by a place tried before (ban)
function hledNear(N, open, co, F, X, Z, end, ban){ const out = [], x0 = co.x0, z0 = co.z0, x1 = x0 + co.W * co.c, z1 = z0 + co.H * co.c;
  for (let i = 0; i < N.m; i++){ if (!open[i]) continue; const ax = N.X[N.A[i]], az = N.Y[N.A[i]], bx = N.X[N.B[i]], bz = N.Y[N.B[i]]; if (Math.max(ax, bx) < x0 || Math.min(ax, bx) > x1 || Math.max(az, bz) < z0 || Math.min(az, bz) > z1) continue;
    const n = Math.max(1, Math.ceil(N.len[i] / HLED.sample));
    for (let k = 0; k <= n; k++){ const x = Math.round((ax + (bx - ax) * k / n) * 100) / 100, z = Math.round((az + (bz - az) * k / n) * 100) / 100; if (x < x0 || x > x1 || z < z0 || z > z1 || Math.hypot(x - X, z - Z) < HLED.start) continue;
      const d = F.at(x, z); if (d === Infinity || (ban || []).some(q => Math.hypot(q[0] - x, q[1] - z) < 1000)) continue;
      for (const way of [0, 1]) if (!(end ? k === (way ? n : 0) : k === (way ? 0 : n))) out.push({i, d:way, x, z, c:d * 0.96, c0:d * 0.96, k:k / n}); } }   // (0.96: the cells' straight and diagonal steps come out up to 8 % longer than the way is. A place at the leg's far end belongs to the next one)
  return out; }
// Where she comes on to the way through the net, moved out along it as long as the way straight there is as short (F: the distances from the
// end), to about HLED.near m from the end: the planner then finds the whole of the way out of the harbour and its first miles in one, as
// natural as a short trip's, and does not go in to the nearest place on a leg first. pts: hledPts' (or, for the goal, turned round). Gives
// {k, x, z, d}: the place lies between pts[k] and pts[k + 1]
function hledOut(pts, F, c0){ let best = {k:0, x:pts[0][0], z:pts[0][1], d:c0}, s = c0;
  for (let k = 0; k + 1 < pts.length; k++){ const a = pts[k], b = pts[k + 1], L = Math.hypot(b[0] - a[0], b[1] - a[1]), n = Math.max(1, Math.ceil(L / HLED.sample));
    for (let j = 1; j <= n; j++){ if (k + 2 === pts.length && j === n) break; const x = a[0] + (b[0] - a[0]) * j / n, z = a[1] + (b[1] - a[1]) * j / n, d = F.at(x, z) * 0.96, w = s + L * j / n; if (!(d < Infinity) || w > HLED.near * 2.5) return best;
      // (never on a turn itself: she is to be on the leg when the net takes over)
      if (d <= HLED.near && d <= w * 1.01 + 100 && Math.min(j, n - j) * L / n >= Math.min(HLED.join, L / 3)) best = {k, x:Math.round(x * 100) / 100, z:Math.round(z * 100) / 100, d}; }
    s += L; }
  return best; }
// whether the net may be asked for a way (not for one of the net's own ends, opt.near, nor for the planner's second tries), and whether it is asked first: a long one
function hledMay(a, b, opt){ return !(opt && (opt.near || opt.soft || opt.keep || opt.net === false)) && Math.hypot(b.x - a.x, b.y - a.y) > HLED.least; }
function hledWant(a, b, opt){ return hledMay(a, b, opt) && Math.hypot(b.x - a.x, b.y - a.y) > HLED.min; }
// and whether it is asked for the ready ways alone, before the search (hledReady: a berth of a place, or a point at sea)
function hledQuick(a, b, opt){ return !(opt && (opt.near || opt.soft || opt.keep || opt.net === false || opt.from && !opt.from.id || opt.to && !opt.to.id)); }
// ---- from berth to berth by the ready ways (steg 142, the waiting time) ----
// The ends of a way over the net were searched each time, the chart round them, the field's tiles and the cells between: seconds on a fast machine and half a minute on a
// tablet, and the same answer every time. They are laid beforehand (tools/leia/havn.py), from each berth to where the net's ways part, with the planner's own search and check, at the lowest
// tide, for a few sizes of boat. What is left to do is the way through the net, the manoeuvre at each berth, and her hull swept along the HLED.swept m
// nearest it, as the map, the tide and the vessels are now.
// The ready ways of a place she can take: those laid for a boat as long, broad and deep as she is, or more so. A boat that comes faster than that one, with more squat, may have .v m/s on it. .man is
// her manoeuvre out of her berth to it (inn: into it); a gate she was found to have none for is not hers, and a type nobody laid any for searches it
function hledLeadsOf(N, id, ty, inn, boat, sq, vAt, open){ const out = [], P = N.veier && N.veier.get(id), M = P && P.m[ty]; for (const e of P ? P.l : []){ const b = e.b, man = M ? M[e.g + (inn ? 128 : 0)] : null; if (M && !man) continue; if (b[0] < boat.L - 1e-6 || b[1] < boat.B - 1e-6 || b[2] < boat.T - 1e-6 || !open[e.i]) continue; const room = b[2] + b[3] - boat.T, v = room >= sq - 1e-6 ? 0 : vAt ? vAt(room) : -1; if (v >= 0) out.push(Object.assign({v, man}, e)); } return out; }
// what a boat can use of the net, kept: the same for every trip she makes at the same speed
function hledFor(N, ty, boat, bb, side, sq, vAt){ const key = [ty, bb.vmax, side].join(), M = N.boat || (N.boat = new Map()); let e = M.get(key); if (e) return e;
  const q = hledNeeds(N.D, boat, sq, side, bb.R, Math.max(1.5, bb.vmax / BANE.vSlow), vAt); q.t = hledTurns(N, q, boat, sq, vAt);
  e = (async () => { const open = await farbRunA(hledOpenG(N, q, (x, z) => planBoat(ty, x, z).air + FARB.airOver)); return {q, open}; })(); M.set(key, e); return e; }
// Where an end lies at sea she goes straight to the net, over open water that is known to be so (N.sea), and nothing is asked of the map. Out of such water, at the end itself or by a
// place of the net near it, HLED.sea.end m of the line may be unknown: her hull is swept along that when the way is chosen. The places and the legs (every HLED.sea.step m) that can be
// come to so within HLED.sea.r m, farther where there are few: as hledPathG's starts, .sw the m to sweep from the end
function hledSeaEnds(N, open, x, z){ const O = N.sea, H = HLED.sea, G = N.grid || (N.grid = hledGrid(N, H.cell)), out = [], c = H.cell, i0 = Math.floor(x / c), j0 = Math.floor(z / c), in0 = hledSeaAt(O, x, z);
  const one = (i, k) => { const p = N.A[i], q = N.B[i], X = N.X[p] + (N.X[q] - N.X[p]) * k, Z = N.Y[p] + (N.Y[q] - N.Y[p]) * k, d = Math.hypot(X - x, Z - z), l = d < H.end || in0 || hledSeaAt(O, X, Z) ? hledSeaLine(O, x, z, X, Z, H.end) : null; if (!l || d > H.end && (l[0] > H.end || l[1] > 0)) return; const sw = l[1] > 0 || l[0] >= d ? d + 200 : l[0];
    for (const e of [0, 1]) if (k < 1 - e && !e || e && k > 0) out.push({i, d:e, x:X, z:Z, c:d, sw, sea:true}); };
  for (let r = 0, R = H.r; r <= 40; r++){ for (let j = -r; j <= r; j++) for (let k = -r; k <= r; k += Math.abs(j) === r ? 1 : 2 * r || 1) for (const i of G.get((i0 + k) * 4096 + j0 + j) || []) if (open[i]){ const n = Math.max(1, Math.ceil(N.len[i] / H.step)); for (let e = 0; e <= n; e++) one(i, e / n); }
    if ((r + 0.5) * c > R){ if (out.length >= H.few || R > 150000) break; R *= 2; } }
  // (farther out than that, the banks and the shelf's edge: the net's outer places she sees over open water, one for every HLED.sea.far m; hledPull draws the way tight after)
  if (in0 && !out.length) for (const L of N.outer || (N.outer = hledOuter(N, H.far))) for (const [i, k] of L) if (open[i]){ const n = out.length; one(i, k); if (out.length > n) break; }
  return out; }
// the net's ends of legs in open water by squares of c m: [[leg, 0 its A or 1 its B], ...] for each square, at most eight
function hledOuter(N, c){ const M = new Map(); for (let i = 0; i < N.m; i++) for (const k of [0, 1]){ const p = k ? N.B[i] : N.A[i]; if (!hledSeaAt(N.sea, N.X[p], N.Y[p])) continue; const q = Math.floor(N.X[p] / c) * 4096 + Math.floor(N.Y[p] / c), a = M.get(q); if (!a) M.set(q, [[i, k]]); else if (a.length < 8) a.push([i, k]); } return [...M.values()]; }
// the legs by squares of c m, each where its middle lies
function hledGrid(N, c){ const M = new Map(); for (let i = 0; i < N.m; i++){ const k = Math.floor((N.X[N.A[i]] + N.X[N.B[i]]) / 2 / c) * 4096 + Math.floor((N.Y[N.A[i]] + N.Y[N.B[i]]) / 2 / c), a = M.get(k); if (a) a.push(i); else M.set(k, [i]); } return M; }
// The way over the net drawn tight: from each of its points on to the farthest of those after it that lies straight ahead over open water
function hledPull(N, P){ const O = N.sea; if (!O) return P; const out = [P[0]]; let i = 0; while (i < P.length - 1){ let j = i + 1; if (hledSeaAt(O, P[i][0], P[i][1])) for (let k = i + 2, miss = 0; k < P.length && miss < 4; k++){ const l = hledSeaAt(O, P[k][0], P[k][1]) && hledSeaLine(O, P[i][0], P[i][1], P[k][0], P[k][1], 0); if (l && l[0] + l[1] === 0){ j = k; miss = 0; } else miss++; }
    out.push(j > i + 1 ? [P[j][0], P[j][1], P[j][2], 0, P[j][4]] : P[j]); i = j; } return out; }
// The way from a to b by them, where each end is a berth with ready ways or lies at sea. null where there is none, or none that holds today
async function hledReady(a, b, ty, opt, N, boat, bb, side, sq, P, vAt){ const from = opt && opt.from || null, to = opt && opt.to || null, t0 = performance.now(); for (const e of [from, to]) if (e ? !e.id || !N.veier : !N.sea) return null;
  const {q, open} = await hledFor(N, ty, boat, bb, side, sq, vAt), pt = p => ({x:p[0] / 1000, y:p[1] / 1000}), had = new Map(), ends = [a, b].map(p => [p.x * 1000, p.y * 1000]);
  const of = (e, p) => { if (!e) return hledSeaEnds(N, open, p[0], p[1]); const S = []; hledLeadsOf(N, e.id, ty, e === to, boat, sq, vAt, open).forEach(l => { const W = hledLeadPts(N, l, bb.R, boat.T, vAt), p = W[W.length - 1]; for (const d of [0, 1]) if (l.r[e === to ? 1 - d : d]) S.push({l, W, i:l.i, d, x:p[0], z:p[1], c:l.len}); }); return S; };
  // (she comes off the lead on to the leg towards its B, d 0, or its A; in from the net she comes along it from the other side)
  let SA = of(from, ends[0]), SB = of(to, ends[1]); if (!to) for (const s of SB) s.d = 1 - s.d;
  const lead = async (s, out, W) => { const k = s.l; if (had.has(k)) return had.get(k); const w = s.W.map(p => p.slice()); let R = null;
    if (out){ w[0] = [ends[0][0], ends[0][1], 0, 0]; R = await planBane(a, pt(w[w.length - 1]), ty, Object.assign({}, opt, {to:null, end:false, near:true, way:w, man:k.man && {d:k.man}})); }
    else { const v = w.map((p, i) => { const j = w.length - 1 - i; return [w[j][0], w[j][1], w[j][2], j + 1 < w.length ? w[j + 1][3] : 0]; }); v[v.length - 1] = [ends[1][0], ends[1][1], 0, v[v.length - 1][3]];
      const eta = (opt.hour != null ? opt.hour : S.t / 60) + W.len / (q.vf || bb.vmax) / 3600, o = Object.assign({}, opt, {from:null, near:true, seaA:true, way:v, man:k.man && {a:k.man}}); R = await planBane(pt(v[0]), b, ty, Object.assign({}, o, {hour:eta - 3, hrs:12.5})); if (!R.bane && R.cause === 'grunt') R = await planBane(pt(v[0]), b, ty, Object.assign({}, o, {hour:eta - 0.5, hrs:1.5})); }
    // (it does not hold today, a vessel lies in it: that one way is searched, from the berth to where the lead comes on to the net, and swept through where the two meet, below)
    if (!(R && R.bane) && R && R.cause !== 'ukjent'){ const n = pt(w[w.length - 1]), o = Object.assign({}, opt, {near:true, brief:true, under:k.len * 1.5 + 500}); R = await planBane(out ? a : n, out ? n : b, ty, Object.assign(o, out ? {to:null, end:false} : {from:null, seaA:true, hour:(opt.hour != null ? opt.hour : S.t / 60) + W.len / (q.vf || bb.vmax) / 3600 - 0.5, hrs:1.5})); if (R.bane) R.sought = true; }
    R = R && R.bane ? R : null; had.set(k, R); return R; };
  // (the two are near each other: a way that leaves the ready one before the net. least: how long the shortest over the chart's cells is; where that was more than the net's, and the net's did not hold, it is
  // asked again when it is not)
  // (few: to be shown at once, so only the first tries are made here, and led.cut says that the rest are left)
  const few = opt && opt.later ? {n:KORT.first, cut:false} : null, kort = (under, o) => kortWay(a, b, ty, o, N, boat, bb, side, sq, vAt, open, under, l => { least = l; });
  let least = 0, near = Math.hypot(ends[1][0] - ends[0][0], ends[1][1] - ends[0][1]) < KORT.r ? under => kort(under, Object.assign({}, opt, {few})) : null; const kort0 = !!near;
  // (a long trip: the first and the last 16 km of the net's way (HLED.snar; 24 where there is none in 16), where a shorter one over the chart's cells goes from the ready ways, or from her place at sea, to somewhere along it: the ready ways go
  // to the leg nearest the harbour, and that may lie the wrong way. The net's own part is as it was, pts to and from the point i where it is taken up (split puts it there). Asked once for each such place)
  const cuts = new Map(), split = (pts, e, far) => { for (let j = 0, d = 0; j + 1 < pts.length; j++){ const i = e ? pts.length - 1 - j : j, k = e ? i - 1 : i + 1, p = pts[i], r = pts[k], L = Math.hypot(r[0] - p[0], r[1] - p[1]), u = (far - d) / L, h = Math.max(i, k); if (u <= 1){ if (L * (1 - u) < 1) return k; pts.splice(h, 0, [p[0] + (r[0] - p[0]) * u, p[1] + (r[1] - p[1]) * u, 0, pts[h][3], 0]); return h; } d += L; } return -1; };
  const snar = async (e, W, pts, d) => { const i0 = split(pts, e, d), p0 = pts[i0]; if (i0 < 1 || i0 > pts.length - 2) return null; const key = e + ',' + p0[0] + ',' + p0[1]; if (cuts.has(key)) return cuts.get(key) && {R:cuts.get(key), p:p0}; const was = opt && opt.hour != null ? opt.hour : S.t / 60;
    // (the net's way from there towards the end, as a ready way: its points, and the speed on the way to each)
    const V = e ? pts.slice(i0) : pts.slice(0, i0 + 1).reverse().map((p, i, P) => [p[0], p[1], p[2], i ? P[i - 1][3] : 0, p[4] || 0]), at2 = []; let s = 0; for (let i = 1; i < V.length; i++){ const u = V[i - 1], v = V[i], L = Math.hypot(v[0] - u[0], v[1] - u[1]), m = Math.max(1, Math.ceil(L / HLED.snar[1])); for (let k = 1; k <= m; k++) if (s + L * k / m > HLED.snar[2]) at2.push({x:u[0] + (v[0] - u[0]) * k / m, z:u[1] + (v[1] - u[1]) * k / m, s:s + L * k / m, W:V, i, l:null}); s += L; }
    const c = pt(V[0]), hour = was + W.len / (q.vf || bb.vmax) / 3600 - 3, R = await kortWay(e ? c : a, e ? b : c, ty, Object.assign({}, opt, {few}, e ? {from:null, seaA:true, hour, hrs:12.5} : {to:null, end:false}), N, boat, bb, side, sq, vAt, open, d + ((e ? to : from) ? (e ? W.g : W.s).c : 0), null, e ? [at2, null] : [null, at2]), out = R && R.bane ? R : null; cuts.set(key, out); return out && {R:out, p:p0}; };
  // straight there, where both are at sea and nothing is known to lie between
  const line = !from && !to ? hledSeaLine(N.sea, ...ends[0], ...ends[1], HLED.sea.end) : null; let direct = line && (line[0] + line[1] === 0 || line[0] <= HLED.sea.end && line[1] <= HLED.sea.end) ? line : null;
  // (the net's ways do not hold, and they were shorter than the one over the chart's cells: that one, before the planner's own search is asked)
  // (nor there: over cells half as big, open also where only the coast's mask says there is water. In among skerries the first ones shut her in where she lies, and the search took ten seconds on a tablet
  // to find what is swept here in a tenth of one: in to Urangsvåg from the sound outside)
  // (hope.none is what the chart says, so not where a ready way is shut by what lies in it today: there may be room past it, and the search has all it is given otherwise)
  // (hope.rev: of two berths the one no ready way leaves is the one that is shut in, and the search starts there, planBane)
  const last = async () => { let R = kort0 && (near || few && few.cut) && await kort(Infinity, opt); if (!R && Math.hypot(ends[1][0] - ends[0][0], ends[1][1] - ends[0][1]) < KORT.may[2]){ R = await kortWay(a, b, ty, opt, N, boat, bb, side, sq, vAt, open, Infinity, null, null, true); if (!R && opt && opt.hope){ opt.hope.none = ![...had.values()].includes(null); if (from && to && !SA.length !== !SB.length) opt.hope.rev = !SB.length; } } return R || null; };
  for (let t = 0; t < HLED.sea.tries; t++){ const t1 = performance.now(); let W = null, pts; const cut = [0, 0];
    if (direct){ pts = ends.map(e => [e[0], e[1], 0, q.vf || 0, 0]); cut[0] = direct[0]; cut[1] = direct[1]; W = {len:Math.hypot(ends[1][0] - ends[0][0], ends[1][1] - ends[0][1]), legs:[], exp:0, s:{}, g:{}}; }
    else { W = SA.length && SB.length ? await farbRunA(hledPathG(N, q, open, SA, SB)) : null; const most = (W ? W.len : Infinity) / KORT.win[0] - KORT.win[1]; if (near && most > least){ const R = await near(W ? W.len : Infinity); if (R) return R; if (least < most) near = null; } if (!W) return last(); pts = hledPts(N, q, open, W); if (!from){ pts.unshift([ends[0][0], ends[0][1], 0, 0, 0]); cut[0] = W.s.sw; } if (!to){ pts.push([ends[1][0], ends[1][1], 0, q.vf || 0, 0]); cut[1] = W.g.sw; } }
    const ms = performance.now() - t1; let Ka = null, Kb = null; for (const d of opt && opt.snar || HLED.snar[0]) if (!direct && W.len >= d * 2.5){ Ka = Ka || await snar(0, W, pts, d); Kb = Kb || await snar(1, W, pts, d); }
    const Ra = Ka ? Ka.R : from ? await lead(W.s, true, W) : null, Rb = Kb ? Kb.R : to ? await lead(W.g, false, W) : null;
    if (Ka) cut[0] = 0; if (Kb) cut[1] = 0;
    if (from && !Ra || to && !Rb){ if (from && !Ra) SA = SA.filter(s => s.l !== W.s.l); if (to && !Rb) SB = SB.filter(s => s.l !== W.g.l); continue; }
    // all of it as one: at each joint the radius the way on to the leg was laid with
    const r2 = x => Math.round(x * 100) / 100, rad = (s, d) => { const r = s.l.r[d] === 255 ? s.l.b[4] : s.l.r[d]; return r >= bb.R ? 0 : r; }, m = pts.length, sp = pts[m - 1][3]; pts = hledPull(N, pts.slice(Ka ? pts.indexOf(Ka.p) : 0, Kb ? pts.indexOf(Kb.p) + 1 : undefined));
    let Q = Ra ? Ra.bane.Q.map(p => p.slice()) : []; if (Ka) Q.pop(); else if (Ra) Q[Q.length - 1][2] = rad(W.s, W.s.d); for (const p of pts.slice(from && !Ka ? 1 : 0, to && !Kb ? -1 : undefined)) Q.push([r2(p[0]), r2(p[1]), r2(p[2]), p[3], p[4] || 0, 0]);
    if (Kb) Q = Q.concat(Rb.bane.Q.slice(1).map(p => p.slice())); else if (Rb){ const Z = Rb.bane.Q.map(p => p.slice()); Z[0][2] = rad(W.g, 1 - W.g.d); Z[0][3] = sp; if (Q.length && Math.hypot(Q[Q.length - 1][0] - Z[0][0], Q[Q.length - 1][1] - Z[0][1]) < 0.02) Q.pop(); Q = Q.concat(Z); }
    const B = baneBuild(Q, Object.assign({}, bb, {end:!(opt && opt.end === false)})), own = R => Ka && R === Ka.R || Kb && R === Kb.R ? Math.floor(R.bane.len) : R.sought ? R.bane.len + HLED.join : Math.floor(Math.min(HLED.swept, R.bane.len) - 1), s0 = Ra ? own(Ra) : Math.ceil(cut[0]), s1 = B.len - (Rb ? own(Rb) : cut[1]); B.net = {s0:Math.min(s0, B.len), s1:Math.ceil(Math.max(s0, s1)), v:hledVer()};
    // where a way searched today meets the net: from half a kilometre before to HLED.join m after
    let hit = null; for (const [e, R] of [[0, Ra], [1, Rb]]) if (!hit && R && R.sought){ const u = [Math.max(0, R.bane.len - 500), R.bane.len + HLED.join], pr = (e ? u.map(v => B.len - v).reverse() : u).map(v => Math.max(0, Math.min(B.len, v))), c = pr.map(s => baneAt(B, s)).map(g => ({x:g.X / 1000, y:g.Z / 1000})), p = ends[e];
      if (!await farbNeed(c, 0.4)) return null; const {Hmin} = planLowWater(opt && opt.hour != null ? opt.hour : S.t / 60, 12.5, p[0], p[1]), sw = planSweepOpt(planBoat(ty, p[0], p[1]), side, sq, P, null); sw.part = [pr]; hit = await farbRunA(baneFriG(B, planBoat(ty, p[0], p[1]), Hmin, sw)); if (hit){ if (e) SB = SB.filter(s => s.l !== W.g.l); else SA = SA.filter(s => s.l !== W.s.l); } }
    if (hit) continue;
    // the ends at sea: her hull along what is not known to be open
    for (const e of [0, 1]) if (!hit && !(e ? to : from) && cut[e] > 0){ const p = ends[e], far = baneAt(B, e ? B.len - Math.min(B.len, cut[e]) : Math.min(B.len, cut[e])); if (!await farbNeed([pt(p), {x:far.X / 1000, y:far.Z / 1000}], 0.25)) return null; const {Hmin} = planLowWater(opt && opt.hour != null ? opt.hour : S.t / 60, opt && opt.hrs != null ? opt.hrs : 12.5, p[0], p[1]);
      const sw = planSweepOpt(planBoat(ty, p[0], p[1]), side, sq, P, null); sw.part = [e ? [B.len - cut[1], B.len] : [0, cut[0]]]; hit = await farbRunA(baneFriG(B, planBoat(ty, p[0], p[1]), Hmin, sw)); if (hit) hit.e = e; }
    if (hit){ if (direct){ direct = null; continue; }
      // (what goes over the same place on its way from that end is shut too)
      const e = hit.e, p = ends[e], hx = hit.px != null ? hit.px : hit.x, hz = hit.pz != null ? hit.pz : hit.z, own = e ? W.g : W.s, keep = s => s !== own && !(s.x === own.x && s.z === own.z) && !(s.sw > 0 && Math.hypot(hx - p[0], hz - p[1]) > 1 && farbSegD(hx, hz, p[0], p[1], s.x, s.z) < boat.B / 2 + side); if (e) SB = SB.filter(keep); else SA = SA.filter(keep); continue; }
    try { if (from || to) await lnetLoad(B.Q.map(pt)); } catch (e){ console.warn('hovedled', e); return null; }
    const led = {ms:+ms.toFixed(1), nm:+((B.net.s1 - B.net.s0) / 1852).toFixed(1), legs:W.legs.length, exp:W.exp, tries:t, ready:true, cut:!!(few && few.cut), least, snar:[Ka ? Math.round(Ka.R.bane.len) : 0, Kb ? Math.round(Kb.R.bane.len) : 0]}, hv = [Ra, Rb].filter(Boolean).map(r => r.havn); B.led = led; PLAN.n.plans++; const all = k => hv.reduce((o, h) => o.concat(h[k]), []);
    return {bane:B, pts:banePts(B), nm:B.len / 1852, ms:Math.round(performance.now() - t0), tiles:0, tries:0, exp:0, Hmin:Ra || Rb ? (Ra || Rb).Hmin : opt && opt.hour != null ? opt.hour : S.t / 60, swept:[Ra && Ra.Hmin, Rb && Rb.Hmin], need:(Ra || Rb || {}).need, shut:[], h0:0, led,
      havn:{dep:!!Ra && Ra.havn.dep, arr:!!Rb && Rb.havn.arr, n:hv.reduce((n, h) => n + h.n, 0), drop:all('drop'), why:all('why'), ban:hv.reduce((n, h) => n + h.ban, 0), n0:null}, ends:{a:{x:a.x, y:a.y}, b:{x:b.x, y:b.y}}}; }
  return last(); }

// she, for the net: her hull, her bane's numbers, the room to her sides, and her squat (vAt(room, v): the most speed, v at most, it leaves her with that much water for it)
function hledShe(ty, a, opt){ const boat = planBoat(ty, a.x * 1000, a.y * 1000), bb = baneBoat(ty, opt && opt.kn), side = opt && opt.side != null ? opt.side : FARB.side; let P = null, sq = 0; try { P = dynCal(ty).P; sq = dynSquat(P, bb.vmax, false); } catch (e){} return {boat, bb, side, P, sq, vAt:(room, v) => hledV(P, v || bb.vmax, room)}; }
// What the first trip waits for, made ready while she lies there and the chart is opened (ui/03b-route.js renderRouteTools): the net read, what this boat can use of it, and the map
// round her. Then her way out of the berth, tried along the first of its ready ways (its manoeuvre and the HLED.swept m nearest the berth): the same whatever she is sent to, and with it the
// things that stand by it, the vessels that lie there and the code itself are ready. In turn with the plotter's own (styrFind), never beside it. Once for each boat, speed and place
async function planWarm(){ const b = S.boat, p = b.pos; if (!p) return false; const key = [b.type, BOAT.vmax, b.port || '', Math.round(p.x / 3), Math.round(p.y / 3)].join(); if (HLED.warm === key) return false; HLED.warm = key;
  try { const N = await hledGet(); planWorker(); if (N){ const {boat, bb, side, sq, vAt} = hledShe(b.type, p, {kn:BOAT.vmax}); const {open} = await hledFor(N, b.type, boat, bb, side, sq, vAt); if (N.sea && !N.grid) N.grid = hledGrid(N, HLED.sea.cell); if (!N.ends) N.ends = await farbRunA(hledEndsG(N)); if (HLED.warm === key) await farbNeed([p], HLED.warmR);
      const o = styrOrigin(b), e = o.port && o.point, l = e && N.veier && hledLeadsOf(N, e.id, b.type, false, boat, sq, vAt, open)[0]; if (l && HLED.warm === key){ const W = hledLeadPts(N, l, bb.R, boat.T, vAt), z = W[W.length - 1]; W[0] = [e.x * 1000, e.y * 1000, 0, 0];
        await styrFind(planBane, e, {x:z[0] / 1000, y:z[1] / 1000}, b.type, {kn:BOAT.vmax, from:e, to:null, end:false, exact:true, near:true, way:W, man:l.man && {d:l.man}}); } } return true; } catch (e){ return false; } }
// the ready ways alone, for a trip the planner's own search takes first (planBane): null where there are none
async function hledFast(a, b, type, opt){ try { const N = await hledGet(); if (!N || !N.veier && !N.sea) return null; const ty = type || S.boat.type, {boat, bb, side, P, sq, vAt} = hledShe(ty, a, opt); const R = await hledReady(a, b, ty, opt, N, boat, bb, side, sq, P, vAt); return R && await hledShorter(R, a, b, ty, opt); } catch (e){ console.warn('hovedled', e); return null; } }
// Whether a ready way R is clearly longer than the way by the chart's cells between its two ends: then the planner's own search is asked as well, with its limit, and the shorter of the two
// is hers. The net's own legs go round a skerry that a boat from the quay beside it goes inside of (Tufjord, 1.06 nautical miles and 2.08 by the net)
// (up to KORT.fine: held against the shortest there could be, kortMay, and the search is asked only where that would save something. Of 116 short trips on the bench's list, 29.12.2026, 26 were more than 3 % longer
// than what the search found, all through a sound the chart's cells shut, and it was asked for a third of them. Farther, or where that is not known: against the way by any water, kortSea, but not where kortWay looked and had
// nothing shorter with the water she needs, led.least. Where no water is known between them, a berth in a cell that is shut, only a way several times the distance, H[3], is asked about)
// (over the net, and long enough: looked at from farther in along it as well, HLED.snar's last. Altafjord to Øksfjord round Stjernøya was 82 km and is 78, and three more of 250 trips between harbours were 2 to 4 %
// shorter, 29.12.2026. It takes a second or two more, so it is asked for with the rest)
async function hledShorter(R, a, b, ty, opt){ if (opt && opt.snar) return R;
  // (some of the tries for the short way were left, KORT.first: all of it once more behind the one that is shown)
  if (R.led && R.led.cut && opt && opt.later){ R.more = async off => { const S = await hledFast(a, b, ty, Object.assign({}, opt, {later:false, off})); return S && S.bane.len < R.bane.len && !(S.bane.time > R.bane.time) ? S : R; }; return R; }
  const len = R.bane.len, F = HLED.snar[3], km = Math.hypot(b.x - a.x, b.y - a.y) * 1000, far = F && R.led && R.led.snar && len > F[1] * 2.5 && km < len * KORT.may[0] ? async off => { const S = await hledFast(a, b, ty, Object.assign({}, opt, {later:false, off, snar:F})); return S && S.bane.len < len - KORT.win[1] && !(S.bane.time > R.bane.time) ? S : R; } : null, find = await hledFind(R, a, b, ty, opt);
  // (over: the ready ways go off to the net at a few places, and there may be one that is much nearer, through a sound none of them takes, in to Egersund from the south: 28.2 nautical miles for 25.8, 29.12.2026. The net is asked
  // from both ends, which is cheap, and only where the way comes out clearly shorter than hers, HLED.over, is it planned)
  const V = HLED.over, over = R.led && R.led.ready && len > V[1] && km * V[2] < len ? async off => { const S = await hledBane(a, b, ty, Object.assign({}, opt, {later:false, off, than:len * V[0]})); return S && S.bane && S.bane.len < len - KORT.win[1] && !(S.bane.time > R.bane.time) ? S : R; } : null;
  const all = [far, find, over].filter(Boolean), more = all.length ? async off => { let Q = R; for (const f of all){ if (off && off()) break; const S = await f(off); if (S.bane.len < Q.bane.len) Q = S; } return Q; } : null; if (!more) return R; if (opt && opt.later){ R.more = more; return R; } return more(opt && opt.off); }
// the planner's own search, off => the shorter of the two, where it may have something: null where not
async function hledFind(R, a, b, ty, opt){ const km = Math.hypot(b.x - a.x, b.y - a.y), H = HLED.long, G = KORT.may, len = R.bane.len, much = m => m < len * G[0] && m < len - G[1]; if (km > HLED.direct || !much(km * 1000)) return null;
  // (long: a way of more than G[3] is searched for only where the shortest there could be is far less than she has, KORT.wide, and then for as long as the planner's search goes: 27.5 nautical miles round Vega with the
  // sjark for places 5.8 apart, and 18.4 through the skerries, 29.12.2026. Three of a thousand trips are such)
  // (where that is not so, it is asked for as any other where the shortest is not known, below: 85 km by the net with the sjark in Troms, and 75 through the sound, 30.12.2026)
  const long = len > G[3]; let may = km * 1000 <= KORT.fine && (!long || len > km * 1000 * KORT.wide[0]) ? await kortMay(a, b, Math.max(0.5, Math.ceil((planBoat(ty, a.x * 1000, a.y * 1000).T + FARB.keel) * 2) / 2)) : 0; if (long && !(may < len * KORT.wide[1])) may = 0; else if (may > 0 && !long && !much(may)) return null;
  if (!(may > 0)){ if (R.led && (R.led.short || R.led.least > 0 && len <= R.led.least * H[2] + H[1]) || len <= km * 1000 * H[0] + H[1]) return null; const h = await kortSea(a, b); if (h < Infinity ? len <= h * H[2] + H[1] : len <= km * 1000 * H[3] + H[1] * 10) return null; }
  // (opt.later: the way she has is given at once, and the search, which takes the most of the wait, is asked for afterwards by R.more(off): the plotter shows the one meanwhile)
  return async off => { const R2 = await planBane(a, b, ty, Object.assign({}, opt, {later:false, off, net:false, brief:!(long && may > 0), under:len, least:may, ask:long && may > 0 ? PLAN.maxExp : Math.min(KORT.ask[2], KORT.ask[0] + KORT.ask[1] * len)})); return R2.bane && R2.bane.len < len && !(R2.bane.time > R.bane.time) ? R2 : R; }; }
// The way from a to b over the net: what planBane gives, and bane.net {s0, s1 (m along: the net's own part, not swept again), v (the net's
// name)}, led {ms (the search in the net), nm, legs, exp}. late: the planner's own search has been tried. null where the net has none and the whole way can be searched; else {why ...}
async function hledBane(a, b, type, opt, late){ const t0 = performance.now(), N = await hledGet(), km = Math.hypot(b.x - a.x, b.y - a.y), ty = type || S.boat.type, none = r => km <= HLED.direct ? null : Object.assign({why:planWhy(r), cause:r.cause || r.why, at:r.at || null, ms:Math.round(performance.now() - t0)}, r.more || {});
  if (!N) return none({why:'ingen vei', cause:'led'});
  const ax = a.x * 1000, az = a.y * 1000, bx = b.x * 1000, bz = b.y * 1000, {boat, bb, side, P, sq, vAt} = hledShe(ty, a, opt), {q, open} = await hledFor(N, ty, boat, bb, side, sq, vAt); if (!late && !(opt && opt.than)){ const R = await hledReady(a, b, ty, opt, N, boat, bb, side, sq, P, vAt); if (R) return hledShorter(R, a, b, ty, opt); }
  // (the chart round the two ends, wider where the net was not in it)
  const chart = async (x, z, grow, x2 = x, z2 = z) => { try { const M = planCoarseM(x, z, x2, z2, grow), u0 = Math.min(x, x2) - M, u1 = Math.max(x, x2) + M, v0 = Math.min(z, z2) - M, v1 = Math.max(z, z2) + M;
      for (let v = v0; v < v1 + 6000; v += 6000) for (let u = u0; u < u1 + 6000; u += 6000) await mapNeed({x:Math.min(u, u1) / 1000, y:Math.min(v, v1) / 1000}, 4.5); await farbBlocks(u0, v0, u1, v1); return await farbRunA(planCoarseG(x, z, x2, z2, grow)); } catch (e){ return null; } };
  const E = {a:{x:ax, z:az, end:false, ban:[], far:[]}, b:{x:bx, z:bz, end:true, ban:[], far:[]}};
  let wide = false, close = late ? HLED.near : Infinity;   // (late: the planner's own search went by the same chart and did not get there)
  const reach = async e => { for (const g of HLED.grow){ if (e.g >= g) continue; e.g = g; e.co = await chart(e.x, e.z, g); e.S = []; if (e.co) for (const m of HLED.pond){ e.F = await farbRunA(hledFieldG(e.co, e.x, e.z, m)); e.S = hledNear(N, open, e.co, e.F, e.x, e.z, e.end, e.ban); if (e.S.length){ hledClose(e, close); return true; } } } return false; };
  if (!await reach(E.a)) return none({why:'ingen vei', cause:'led', at:[ax, az]}); if (!await reach(E.b)) return none({why:'ingen vei', cause:'led', at:[bx, bz]});
  // (the way between an end and a place on the net is asked for once: with no limit it is the one found with it, and by Grimstad with the purse seiner the same 25 km were looked for five times, two minutes on a tablet. The water as it then is counts, by the decimetre, not the hour)
  let ms = 0, fail = null, Ra = null, Rb = null; const had = new Map(), ask = async (p, z, o) => { const key = [p.x, p.y, z.x, z.y, o.hrs ? planLowWater(o.hour, o.hrs, p.x * 1000, p.y * 1000).lv.toFixed(1) : ''].join(), w = had.get(key); if (w && (w.bane || !w.brief)) return Object.assign({}, w); const R = await planBane(p, z, type, o); had.set(key, Object.assign({brief:!!o.brief}, R)); return R; };
  // (no way between the end e and the net at p. Where p had been moved out from the net's place s (hledOut), the net goes nearer than that, and from there on it does (still); else that
  // place and those round it are not asked again. It had asked for the same place three times over, 40 s each, by Haugesund. false: no more places)
  const shutAt = async (e, p, s) => { if (!e.still && Math.hypot(p[0] - s.x, p[1] - s.z) > 1){ e.still = true; return true; } e.ban.push([p[0], p[1]]); e.S = e.S.filter(q => Math.hypot(q.x - p[0], q.z - p[1]) >= 1000); return !!e.S.length || await reach(e); };
  for (let t = 0; t < HLED.tries; t++){ if (t === HLED.tries - 1) for (const e of [E.a, E.b]){ const S = e.S.filter(q => q.c > q.c0); if (S.length) e.S = S; }   // (the last: one of those that are known)
    const t1 = performance.now(), W = await farbRunA(hledPathG(N, q, open, E.a.S, E.b.S)); ms = Math.max(ms, performance.now() - t1);
    // (no way between the places near the two ends: those farther out as well, once. The net is shut to the 21 m vessel at Svelvik, by the chart's zero, and the fjord inside is a net of its own; the planner takes her through on the water there is)
    if (!W && close < Infinity && !wide){ wide = true; close = Infinity; for (const e of [E.a, E.b]) e.S = hledNear(N, open, e.co, e.F, e.x, e.z, e.end, e.ban); t--; continue; }
    if (!W){ if (!fail && (await reach(E.a) || await reach(E.b))) continue; return none(fail || {why:'ingen vei', cause:'led', at:[ax, az]}); }
    if (opt && opt.than && W.len > opt.than) return null;   // (hledShorter: no shorter than the way she has; nor where the way to the net or in from it came out longer than the chart said, more)
    const more = (...E) => opt && opt.than && W.len + E.reduce((s, [R, d]) => s + (R.bane ? Math.max(0, R.bane.len - d) : 0), 0) > opt.than;
    // (no nearer the other way: a clear detour against the straight line, where the planner can search the whole way itself)
    let pts = hledPts(N, q, open, W); const out = (e, P, s) => e.still ? {k:0, x:P[0][0], z:P[0][1], d:s.c0} : hledOut(P, e.F, s.c0), ia = out(E.a, pts, W.s), ib = out(E.b, pts.map(p => [p[0], p[1]]).reverse(), W.g), kb = pts.length - 2 - ib.k;
    if (ia.k < kb || ia.k === kb && Math.hypot(ia.x - pts[kb + 1][0], ia.z - pts[kb + 1][1]) > Math.hypot(ib.x - pts[kb + 1][0], ib.z - pts[kb + 1][1]) + 3 * HLED.join) pts = [[ia.x, ia.z, 0, 0]].concat(pts.slice(ia.k + 1, kb + 1), [[ib.x, ib.z, 0, pts[kb + 1][3]]]);
    // (the two ends meet, no net between them: the chart has water through a sound where she may have no room. The planner has looked, or will: here each keeps nearer its own end.
    // As near as they can be and it has looked: the net's own way between the two places, all of it. The autoliner at Arendal, 5 km by the chart and 12 by the net)
    else { close = Math.min(close, 2 * HLED.near) / 2; const c = hledClose(E.a, close); if (hledClose(E.b, close) || c) continue; if (!late || E.a.still && E.b.still || W.len < 3 * HLED.join) return none({why:'ingen vei', cause:'led', at:[ax, az]}); E.a.still = E.b.still = true; t--; continue; }
    const A = pts[0], Z = pts[pts.length - 1], pt = p => ({x:p[0] / 1000, y:p[1] / 1000});
    // The planner's own way between an end and the net is asked with the same limit as a short way that the net may have too (brief): where it does not come
    // through, the chart has water there that she cannot take: the places near that end are kept (hledClose), so the net answers for the rest, and where there
    // are none, or it was one of them, the places behind it cost HLED.far more. Only when the same place is still the nearest, or it is the last try, may the
    // search go on for as long as it takes (without the limit one approach took ten minutes and more)
    const brief = (e, p) => t < HLED.tries - 1 && !e.far.some(f => f[0] === p[0] && f[1] === p[1]) ? {brief:true} : {}, long = (e, R, d, p, s) => !R.bane && R.far && t < HLED.tries - 1 && (hledClose(e, HLED.near) || hledFar(e, d * 1.5 + HLED.far, d, p, s));
    // out to the net
    if (!Ra || Ra.px !== A[0] || Ra.pz !== A[1]){ Ra = await ask(a, pt(A), Object.assign({}, opt, {to:null, end:false, near:true}, brief(E.a, A))); Ra.px = A[0]; Ra.pz = A[1]; }
    if (long(E.a, Ra, ia.d, A, W.s)){ Ra = null; continue; } if (more([Ra, ia.d])) return null;
    if (Ra.bane && t < HLED.tries - 1 && hledFar(E.a, Ra.bane.len, ia.d, A, W.s)) continue;
    if (!Ra.bane){ fail = {why:'ingen vei', cause:Ra.cause, at:Ra.at, more:Ra}; if (!await shutAt(E.a, A, W.s)) return none(fail); Ra = null; continue; }
    // in from it. The hour she comes there is not known to the hour, so the lowest water of the tide's whole turn round it is asked, and
    // only where that leaves no way in, or a clear detour, the hour she comes by the bane's own speeds
    if (!Rb || Rb.px !== Z[0] || Rb.pz !== Z[1]){ const H0 = opt && opt.hour != null ? opt.hour : S.t / 60, eta = H0 + (Ra.bane.time + W.len / (q.vf || bb.vmax)) / 3600, o = Object.assign({}, opt, {from:null, near:true, seaA:true}, brief(E.b, Z));
      Rb = await ask(pt(Z), b, Object.assign({}, o, {hour:eta - 3, hrs:12.5}));
      // (a detour, and next to no more water then: the same one again)
      const lv = (h, hrs) => planLowWater(h, hrs, Z[0], Z[1]).lv; if (Rb.bane ? Rb.bane.len > ib.d * 1.5 + 2000 && lv(eta - 0.5, 1.5) > lv(eta - 3, 12.5) + 0.25 : Rb.cause === 'grunt' && !Rb.far){ const R = await ask(pt(Z), b, Object.assign({}, o, {hour:eta - 0.5, hrs:1.5})); if (R.bane && !(Rb.bane && Rb.bane.len <= R.bane.len * 1.1) || !Rb.bane) Rb = R; }
      Rb.px = Z[0]; Rb.pz = Z[1]; }
    if (long(E.b, Rb, ib.d, Z, W.g)){ Rb = null; continue; } if (more([Ra, ia.d], [Rb, ib.d])) return null;
    if (Rb.bane && t < HLED.tries - 1 && hledFar(E.b, Rb.bane.len, ib.d, Z, W.g)) continue;
    if (!Rb.bane){ fail = {why:'ingen vei', cause:Rb.cause, at:Rb.at, more:Rb}; if (!await shutAt(E.b, Z, W.g)) return none(fail); Rb = null; continue; }
    const B = await hledJoin(Ra, pts, Rb, Object.assign({}, bb, {end:!(opt && opt.end === false)}), {boat, side, sq, P}, hledVer());
    if (!B.bane){ fail = {why:'ingen vei', cause:B.cause, at:B.at}; if (!await shutAt(B.end ? E.b : E.a, B.end ? Z : A, B.end ? W.g : W.s)) return none(fail); if (B.end) Rb = null; else Ra = null; continue; }
    // (where the planner can search the whole way itself, and the net's is clearly longer than the way by the chart's cells: the shorter of the two)
    // (late: that search has been as far as exp places and was not there, so it is made from the other end, as far: a way in through a narrow place is found
    // from the one side and not from the other. All of it takes a minute, so only where the net's way is much longer)
    // (opt.later: the net's is given at once and this is R.more. In to Grimstad with the 21 m vessel it was 11 of 13 seconds, for one nautical mile of 24, 29.12.2026)
    const round = HLED.round[late ? 1 : 0]; let less = null;
    if (km <= HLED.direct && !(opt && opt.than) && B.bane.len > km * 1000 * round + 1000){ const co = await chart(ax, az, 0, bx, bz), f = co ? (await farbRunA(hledFieldG(co, ax, az, 1000))).at(bx, bz, 1000) * 0.96 : 0, blind = f === Infinity, h = blind ? km * 1000 : f;
      // (blind: the chart's cells see no way between the two at all, a sound narrower than they are. The straight line is then all there is to hold it against,
      // and only the search with a limit is made: in to the yard in Tvedestrand the net went 30 nautical miles of 23, and nothing was asked)
      if (!(B.bane.len <= h * round + 1000)) less = async off => { for (const o of [{brief:true, turn:!!late}, {}]){ const R = await planBane(a, b, type, Object.assign({}, opt, {net:false, under:B.bane.len, later:false, off}, o)); if (R.bane && R.bane.len < B.bane.len) return R; if (R.bane || blind || off && off() || !(late && B.bane.len > h * HLED.round[2] + 1000)) break; } return null; };
      if (less && !(opt && opt.later)){ const R = await less(opt && opt.off); if (R) return R; } }
    // (the chart, the route panel and the start of the game read the simulation's map along the whole of a plan, legClearMemo, draftHazards,
    // bootMapLoad, and a block that is not in stops them: the packs along the net's part are fetched as today's Autonav fetches its own)
    try { await lnetLoad(B.bane.Q.map(p => ({x:p[0] / 1000, y:p[1] / 1000}))); } catch (e){ console.warn('hovedled', e); return none({why:'ingen vei', cause:'ukjent', at:A}); }
    const led = {ms:+ms.toFixed(1), nm:+((B.bane.net.s1 - B.bane.net.s0) / 1852).toFixed(1), legs:W.legs.length, exp:W.exp, tries:t}; B.bane.led = led; PLAN.n.plans++;
    const net = {bane:B.bane, pts:banePts(B.bane), nm:B.bane.len / 1852, ms:Math.round(performance.now() - t0), tiles:Ra.tiles + Rb.tiles, tries:Ra.tries + Rb.tries, exp:Ra.exp + Rb.exp, Hmin:Ra.Hmin, swept:[Ra.Hmin, Rb.Hmin], need:Ra.need, shut:Ra.shut.concat(Rb.shut), h0:0, led,
      havn:{dep:Ra.havn.dep, arr:Rb.havn.arr, n:Ra.havn.n + Rb.havn.n, drop:Ra.havn.drop.concat(Rb.havn.drop), why:Ra.havn.why.concat(Rb.havn.why), ban:Ra.havn.ban + Rb.havn.ban, n0:null}, ends:{a:{x:a.x, y:a.y}, b:{x:b.x, y:b.y}}}; if (less) net.more = async off => await less(off) || net; return net; }
  return none(fail || {why:'for langt', cause:'led', at:[ax, az]}); }
// How far along the bane B a place p it turns at or passes is, m: the end of the piece that leads to it, or, with after, the start of the
// one that leads on, past the arc round it
function hledAlong(B, p, after){ let s = 0, bd = Infinity; for (const c of B.P){ if (c.k !== 'l') continue; for (const [x, z, at] of [[c.ax, c.az, c.s0], [c.bx, c.bz, c.s0 + c.len]]){ const d = Math.hypot(x - p[0], z - p[1]); if (d < bd - 0.02){ bd = d; s = at; } else if (d < bd + 0.02) s = after ? Math.max(s, at) : Math.min(s, at); } } return s; }
// The three as one bane, and the two places where they meet swept with her whole hull as the planner sweeps (17c-plan.js): from half a
// kilometre before each to HLED.join m into the net. An arc that touches there is made tighter, as the planner's are. Gives {bane}, or
// {cause, at, end (true: at the goal's end)}
async function hledJoin(Ra, pts, Rb, o, h, v){ const r2 = x => Math.round(x * 100) / 100, A = Ra.bane.Q, Z = Rb.bane.Q, J = HLED.join, put = (p, q, d) => { const l = Math.hypot(q[0] - p[0], q[1] - p[1]); return l > 2.5 * d ? [r2(p[0] + (q[0] - p[0]) * d / l), r2(p[1] + (q[1] - p[1]) * d / l)] : null; };
  const n = pts.length, i1 = put(pts[0], pts[1], J), i2 = put(pts[n - 1], pts[n - 2], J), mid = pts.slice(1, -1).map(p => [r2(p[0]), r2(p[1]), r2(p[2]), p[3], p[4] || 0, 0]), sp = k => pts[k][3];
  let Q = A.map(q => q.slice()); Q[Q.length - 1][2] = 0; if (i1) Q.push([i1[0], i1[1], 0, sp(1), 0, 0]); Q = Q.concat(mid); if (i2) Q.push([i2[0], i2[1], 0, sp(n - 1), 0, 0]); const z0 = Z[0].slice(); z0[2] = 0; z0[3] = sp(n - 1); Q.push(z0); for (const q of Z.slice(1)) Q.push(q.slice());
  const x1 = i1 || pts[1], x2 = i2 || pts[n - 2], sweep = Object.assign(planSweepOpt(h.boat, h.side, h.sq, h.P, null), {part:null}), rMin = Math.max(h.boat.B / 2, o.R / 16);
  const on = (p, q) => { if (!q) return p; const l = Math.hypot(q[0] - p[0], q[1] - p[1]), u = Math.min(1, 1.25 * J / l); return [p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u]; }, km = p => ({x:p[0] / 1000, y:p[1] / 1000});   // (on: the turn at x1 or x2 goes at most half a leg on past it, 500 m)
  await farbNeed([km(pts[0]), km(x1), km(on(x1, i1 ? null : pts[2]))], 1.7); await farbNeed([km(pts[n - 1]), km(x2), km(on(x2, i2 ? null : pts[n - 3]))], 1.7);   // (farbKnown looks 1.65 km round: with less, a place by the edge of a map tile is not known)
  for (let guard = 0; guard < 24; guard++){ const B = baneBuild(Q, o); Q = B.Q;
    // (with the net's first turn and its last where they come within reach: she has less of the leg to turn on than the net was measured for)
    const a0 = hledAlong(B, pts[0], false), a1 = hledAlong(B, x1, true), b1 = hledAlong(B, x2, false), b0 = hledAlong(B, pts[n - 1], true); B.net = {s0:Math.ceil(a1), s1:Math.max(Math.ceil(a1), Math.floor(b1)), v}; let hit = null, end = false;
    for (const [s0, s1, e, H] of [[a0 - 500, a1 + 1, false, Ra.Hmin], [b1 - 1, b0 + 500, true, Rb.Hmin]]){ sweep.part = [[Math.max(0, s0), Math.min(B.len, s1)]]; hit = await farbRunA(baneFriG(B, h.boat, H, sweep)); if (hit){ end = e; break; } }
    if (!hit) return {bane:B};
    const p = B.P[hit.i]; if (hit.what === 'ukjent' || !p || p.k !== 'a' || p.r / 2 < rMin) return {cause:hit.what === 'ukjent' ? 'ukjent' : hit.what === 'grunn' ? 'grunt' : 'trangt', at:[hit.x, hit.z], end};
    Q[p.c][2] = r2(p.r / 2); }
  return {cause:'trangt', at:[pts[0][0], pts[0][1]], end:false}; }
