// ---------- other vessels (deterministic, so every player sees the same traffic) ----------
const NPC_ROUTES = {"ferry":[[53.208,23.505],[53.225,23.475],[53.875,22.425],[57.575,12.575],[57.725,12.475],[58.425,12.425],[58.925,12.625],[59.025,12.775]],"sjark":[[[43.811,19.839],[43.825,19.875],[43.825,19.925],[43.825,19.975],[43.825,20.025],[43.725,20.075],[43.575,20.025],[43.175,19.275],[42.125,13.525],[42.925,9.425],[44.05,8.35]],[[36.662,25.316],[37.125,24.975],[37.025,23.075],[32.35,18.65]],[[19.851,39.709],[19.875,39.675],[19.825,39.625],[19.775,39.625],[19.625,39.575],[17.875,39.625],[17.325,40.125],[9.475,39.425],[9.15,39.15]],[[53.208,23.505],[53.275,23.475],[53.325,23.475],[53.375,23.475],[55.325,22.025],[59.65,19.35]]]};
NPC_ROUTES.ferry = NPC_ROUTES.ferry.map(LGa); NPC_ROUTES.sjark = NPC_ROUTES.sjark.map(r => r.map(LGa));   // legacy km into the game's frame
function prepRoute(r){ const pts = r.map(q => ({x:q[0], y:q[1]})), cum = [0]; for (let i = 1; i < pts.length; i++) cum.push(cum[i - 1] + dist(pts[i - 1], pts[i])); return {pts, cum, len:cum[cum.length - 1]}; }
function atRoute(R, s){
  s = clamp(s, 0, R.len); let i = 1; while (i < R.pts.length - 1 && R.cum[i] < s) i++;
  const a = R.pts[i - 1], b = R.pts[i], seg = (R.cum[i] - R.cum[i - 1]) || 1, u = clamp((s - R.cum[i - 1]) / seg, 0, 1);
  return {p:{x:a.x + (b.x - a.x) * u, y:a.y + (b.y - a.y) * u}, hd:Math.atan2(b.x - a.x, -(b.y - a.y))};
}
const NPCR = {ferry:prepRoute(NPC_ROUTES.ferry), ferryRev:prepRoute(NPC_ROUTES.ferry.slice().reverse()), sjark:NPC_ROUTES.sjark.map(prepRoute), sjarkRev:NPC_ROUTES.sjark.map(r => prepRoute(r.slice().reverse()))};
const FLEET = [{"n":"Havørn","home":"husoy","hp":[43.838,19.863],"L":10.99,"B":4.2,"T":1.8,"cs":"LK4417","reg":"T-54-BG","own":"Havørn Fiskeri AS","rt":[[[43.838,19.863],[43.825,19.925],[43.825,19.975],[43.812,20.013],[43.788,20.038],[43.763,20.038],[43.738,20.038],[43.713,20.038],[43.675,20.075],[43.475,19.875],[42.071,17.429]],[[43.838,19.863],[43.825,19.925],[43.825,19.975],[43.812,20.013],[43.788,20.038],[43.763,20.038],[43.738,20.038],[43.713,20.038],[43.675,20.075],[43.475,19.875],[43.175,19.275],[42.125,13.525],[42.125,13.375],[42.225,13.325],[44.688,13.463],[44.775,13.525],[45.725,15.175],[47.853,19.464]]]},{"n":"Mefjordingen","home":"senjahopen","hp":[36.662,25.316],"L":14.9,"B":6.0,"T":2.6,"cs":"LM2291","reg":"T-21-BG","own":"Mefjord Kystfiske AS","rt":[[[36.662,25.316],[37.125,24.975],[37.025,23.075],[36.425,22.525],[34.675,21.475],[32.775,20.475],[31.075,20.025],[29.925,19.775],[29.725,19.825],[25.375,24.475],[25.275,24.875],[26.325,28.475],[28.375,30.425],[29.225,30.875],[32.675,31.875],[34.125,31.775],[34.155,31.715]],[[36.662,25.316],[37.125,24.975],[36.875,20.325],[35.657,19.103]]]},{"n":"Grylle","home":"gryllefjord","hp":[19.888,39.688],"L":10.7,"B":3.9,"T":1.6,"cs":"LJ6604","reg":"T-8-TK","own":"Grylle Fiskeri AS","rt":[[[19.888,39.688],[19.888,39.663],[19.863,39.638],[19.825,39.625],[19.775,39.625],[19.625,39.575],[18.875,39.575],[18.575,39.925],[17.362,41.742]],[[19.888,39.688],[19.888,39.663],[19.863,39.638],[19.825,39.625],[19.775,39.625],[19.625,39.575],[17.875,39.625],[17.325,40.125],[14.462,41.561]]]},{"n":"Botnværing","home":"botnhamn","hp":[53.208,23.505],"L":12.2,"B":4.6,"T":2.0,"cs":"LG3308","reg":"T-112-LK","own":"Botnværing AS","rt":[[[53.208,23.505],[53.275,23.475],[53.338,23.463],[53.338,23.438],[53.363,23.413],[53.388,23.438],[53.388,23.488],[53.363,23.513],[53.375,23.475],[53.525,23.625],[51.681,26.334]],[[53.208,23.505],[53.225,23.475],[55.54,21.199]]]},{"n":"Senjaværing","home":"finnsnes","hp":[55.838,54.288],"L":10.99,"B":4.4,"T":1.9,"cs":"LK9052","reg":"T-37-LK","own":"Gisund Sjark AS","rt":[[[55.838,54.288],[55.825,54.325],[55.825,54.375],[55.825,54.425],[55.825,54.475],[55.625,54.725],[55.975,56.625],[57.215,57.878]],[[55.838,54.288],[55.825,54.325],[55.825,54.375],[55.825,54.425],[55.825,54.475],[55.625,54.725],[56.075,57.075],[57.275,58.325],[57.375,58.725],[57.589,60.492]]]},{"n":"Nordstjerna","home":"Torsken","hp":[21.338,42.788],"L":14.5,"B":5.8,"T":2.4,"cs":"LM5170","reg":"T-15-TK","own":"Nordstjerna Fiskeri AS","rt":[[[21.338,42.788],[21.263,42.788],[21.263,42.788],[21.225,42.825],[21.175,42.825],[21.075,42.875],[17.738,43.138]],[[21.338,42.788],[21.263,42.788],[21.263,42.788],[21.225,42.825],[21.175,42.825],[21.075,42.875],[20.025,42.625],[17.919,40.182]]]},{"n":"Kvitholmen","home":"Torsken","hp":[21.338,42.788],"L":9.9,"B":3.6,"T":1.5,"cs":"LJ2788","reg":"T-40-TK","own":"Kvitholmen Fiske AS","rt":[[[21.338,42.788],[21.263,42.788],[21.263,42.788],[21.225,42.825],[21.175,42.825],[21.075,42.875],[17.562,42.972]],[[21.338,42.788],[21.263,42.788],[21.263,42.788],[21.225,42.825],[21.175,42.825],[21.075,42.875],[20.025,42.625],[17.88,40.107]]]},{"n":"Bergsfjord","home":"Skaland","hp":[29.263,30.763],"L":10.4,"B":3.8,"T":1.7,"cs":"LG7741","reg":"T-66-BG","own":"Bergsfjord Sjark AS","rt":[[[29.263,30.763],[29.312,30.763],[29.312,30.788],[29.338,30.812],[29.363,30.788],[29.363,30.763],[29.375,30.775],[29.413,30.763],[29.438,30.788],[29.475,30.825],[32.019,32.066]],[[29.263,30.763],[29.263,30.788],[29.225,30.825],[29.175,30.825],[25.648,29.782]]]},{"n":"Tindvær","home":"Mefjordvær","hp":[34.988,22.288],"L":20.9,"B":7.2,"T":3.4,"cs":"LNQE","reg":"T-3-BG","own":"Tindvær Havfiske AS","rt":[[[34.988,22.288],[35.013,22.288],[35.062,22.238],[35.038,22.213],[35.013,22.213],[35.013,22.213],[35.025,22.175],[36.023,19.454]],[[34.988,22.288],[35.013,22.288],[35.062,22.238],[35.038,22.213],[35.013,22.213],[35.013,22.213],[35.025,22.175],[35.025,21.775],[34.675,21.475],[32.104,19.56]]]},{"n":"Sølvtind","home":"Mefjordvær","hp":[34.988,22.288],"L":10.99,"B":4.3,"T":1.8,"cs":"LK1360","reg":"T-88-BG","own":"Sølvtind Fiskeri AS","rt":[[[34.988,22.288],[34.988,22.263],[35.013,22.288],[35.038,22.263],[35.062,22.288],[35.087,22.263],[36.575,22.575],[38.003,24.042]],[[34.988,22.288],[35.013,22.288],[35.062,22.238],[35.038,22.213],[35.013,22.213],[35.013,22.213],[35.025,22.175],[35.776,19.329]]]},{"n":"Hamnvær","home":"Hamn","hp":[24.213,33.788],"L":9.5,"B":3.5,"T":1.4,"cs":"LJ4029","reg":"T-19-BG","own":"Hamnvær Fiske AS","rt":[[[24.213,33.788],[24.175,33.775],[24.125,33.775],[24.075,33.775],[24.013,33.812],[24.038,33.812],[24.062,33.837],[24.062,33.863],[24.013,33.913],[23.975,33.875],[23.925,33.875],[23.875,33.875],[23.825,33.875],[21.225,33.325],[21.179,33.267]],[[24.213,33.788],[24.175,33.775],[24.125,33.775],[24.075,33.775],[24.013,33.812],[24.038,33.812],[24.062,33.837],[24.062,33.863],[24.013,33.913],[23.975,33.875],[23.925,33.875],[23.875,33.875],[23.825,33.825],[23.825,33.775],[23.825,33.225],[23.838,33.163],[23.838,33.163],[23.875,33.125],[23.913,33.163],[23.938,33.163],[23.963,33.138],[23.963,33.113],[23.925,33.075],[23.963,33.038],[23.925,33.025],[23.925,32.825],[23.925,32.775],[23.975,32.725],[23.975,32.675],[23.975,32.525],[24.025,32.475],[24.038,32.438],[24.075,32.425],[24.138,32.413],[24.163,32.388],[24.138,32.363],[24.138,32.363],[24.125,32.325],[24.163,31.963],[24.163,31.938],[24.138,31.913],[24.113,31.913],[24.075,31.875],[24.025,31.825],[24.025,31.775],[24.025,31.175],[23.975,31.125],[23.925,31.075],[23.925,31.025],[23.925,30.975],[23.975,30.925],[23.975,30.875],[23.975,30.825],[23.975,30.775],[23.975,30.725],[23.975,30.575],[23.975,30.525],[23.975,30.475],[23.975,30.425],[23.975,30.375],[23.975,30.325],[23.975,30.275],[23.975,30.225],[23.229,28.647]]]},{"n":"Vesterfjord","home":"Skrolsvik","hp":[19.662,71.888],"L":12.8,"B":5.0,"T":2.1,"cs":"LM8453","reg":"T-27-TN","own":"Vesterfjord Kystfiske AS","rt":[[[19.662,71.888],[19.675,71.925],[19.525,72.325],[18.988,72.463],[18.825,72.625],[18.312,72.663],[18.288,72.688],[18.225,72.675],[16.363,72.232]],[[19.662,71.888],[19.675,71.925],[19.125,73.325],[18.175,74.625],[18.109,75.476]]]},{"n":"Laukvik","home":"gryllefjord","hp":[19.888,39.688],"L":14.9,"B":6.2,"T":2.7,"cs":"LG5519","reg":"T-61-TK","own":"Laukvik Havfiske AS","rt":[[[19.888,39.688],[19.888,39.663],[19.863,39.638],[19.825,39.625],[19.775,39.625],[19.625,39.575],[18.425,39.575],[16.997,41.025]],[[19.888,39.688],[19.888,39.663],[19.863,39.638],[19.825,39.625],[19.775,39.625],[19.625,39.575],[18.875,39.575],[18.575,39.925],[18.425,40.475],[18.725,41.325],[19.975,42.525],[20.575,42.775],[21.791,43.013]]]},{"n":"Solbris","home":"finnsnes","hp":[55.838,54.288],"L":8.9,"B":3.2,"T":1.3,"cs":"LJ9964","reg":"T-97-LK","own":"Solbris Sjark AS","rt":[[[55.838,54.288],[55.825,54.325],[55.825,54.375],[55.825,54.425],[55.825,54.475],[55.625,54.725],[55.925,56.375],[57.491,57.903]],[[55.838,54.288],[55.825,54.325],[55.825,54.375],[55.825,54.425],[55.825,54.475],[55.625,54.725],[56.075,57.075],[57.275,58.325],[57.375,58.725],[57.401,60.545]]]}];
for (const f of FLEET){ f.hp = LGa(f.hp); f.rt = f.rt.map(r => r.map(LGa)); }   // legacy km into the game's frame
const HOMES = {"finnsnes":[55.838,54.288],"botnhamn":[53.208,23.505],"husoy":[43.838,19.863],"senjahopen":[36.662,25.316],"gryllefjord":[19.888,39.688],"Torsken":[21.338,42.788],"Skaland":[29.263,30.763],"Mefjordv\u00e6r":[34.988,22.288],"Hamn":[24.213,33.788],"Skrolsvik":[19.662,71.888]};
const HOME_NAMES = {finnsnes:'Finnsnes', botnhamn:'Botnhamn', husoy:'Husøy', senjahopen:'Senjahopen', gryllefjord:'Gryllefjord'};
// vessels of 15 m or more may not fish inside the fjord line (høstingsforskriften § 31): keep only their grounds outside it
onCoast(() => FLEET.forEach(f => { if (f.L >= 15){ const out = f.rt.filter(r => { const q = r[r.length - 1]; return !insideFjord({x:q[0], y:q[1]}); }); if (out.length) f.rt = out; } }));
onCoast(() => FLEET.forEach(f => { f.R = f.rt.map(prepRoute); f.RR = f.rt.map(r => prepRoute(r.slice().reverse())); f.homeName = HOME_NAMES[f.home] || f.home; }));
// where fleet vessel i is at time H: harbour speed near home, its own cruising speed at sea (slower in big waves),
// and jig fishing on the bank: drift with the wind, then steam back up for a new drift
const DRIFT = new Map();
// every vessel has its own place along the quay, clear of the harbour point where you moor; the offset fades out over 150 m
const BERTHS = {};
function hashStr(t){ let h = 2166136261; for (let k = 0; k < t.length; k++) h = Math.imul(h ^ t.charCodeAt(k), 16777619); return h >>> 0; }
const BERTH_USED = {};
function berthSlot(q, key, big){
  const ck = q.id + '|' + key; if (BERTHS[ck]) return BERTHS[ck];
  const sh = q.shore ? {x:q.shore[0] - q.p.x, y:q.shore[1] - q.p.y} : {x:0, y:1}, l = Math.hypot(sh.x, sh.y) || 1, n = {x:sh.x / l, y:sh.y / l}, a = {x:-n.y, y:n.x};
  const h = hashStr(key), base = big ? 0.07 : 0.03 + 0.016 * (h % 3), s0 = (h >> 3) % 2 ? 1 : -1, used = BERTH_USED[q.id] || (BERTH_USED[q.id] = []);
  const cand = [];
  for (const sc of [1, 0.75, 1.4, 1.9]) for (const sg of [s0, -s0]) cand.push({x:a.x * base * sc * sg, y:a.y * base * sc * sg});
  for (const k of [0, 1, 2, 3]) for (const sg of [s0, -s0]) cand.push({x:-n.x * (0.035 + 0.02 * k) + a.x * 0.018 * sg, y:-n.y * (0.035 + 0.02 * k) + a.y * 0.018 * sg});
  let out = null;
  for (const o of cand){ if (used.some(u => Math.hypot(u.x - o.x, u.y - o.y) < 0.02)) continue;
    if (!isLand({x:q.p.x + o.x, y:q.p.y + o.y}) && !isLand({x:q.p.x + o.x / 2, y:q.p.y + o.y / 2})){ out = o; break; } }
  if (!out) out = {x:-n.x * (0.05 + 0.02 * used.length), y:-n.y * (0.05 + 0.02 * used.length)};
  used.push(out); return BERTHS[ck] = out;
}
function berthShift(p, key, big){
  let best = null, bd = 0.15; for (const q of PORTS){ if (Math.abs(p.x - q.p.x) >= bd || Math.abs(p.y - q.p.y) >= bd) continue; const d = dist(p, q.p); if (d < bd){ bd = d; best = q; } }   // (the box first: a distance to every port for every boat a frame was garbage, 05.11.2026)
  if (!best) return p; const f = 1 - bd / 0.15, o = berthSlot(best, key, big); return {x:p.x + o.x * f, y:p.y + o.y * f};
}
// at home the boat lies at a quay face of the map data that stands in 3D and fits her (npcBerths, 07-harbours.js), and goes from
// there to the way out over its first 450 m (and back). Without the packs (the artifact, the Senja-only test build) off the harbour
// point as before (berthShift); with them and no such face, she is not shown in port (L1, 01.11.2026: no boat lies in the fjære) and
// her day starts at the harbour point.
function fleetBerth(i){
  const f = FLEET[i], mates = f.mates || (f.mates = FLEET.map((g, j) => ({key:'f' + j, L:g.L, B:g.B, T:g.T, home:g.home})).filter(g => g.home === f.home));
  return npcBerths('fleet:' + f.home, {x:f.hp[0], y:f.hp[1]}, mates)['f' + i] || null;
}
const fleetPacks = f => { if (!MAPD.man) return false; const T = MAPD.man.tile; return !!vecTile(Math.floor(f.hp[0] / T), Math.floor(f.hp[1] / T)); };
// A boat of the fleet that cannot be within FLEET_SEEN km of the boat you follow, wherever on her day she is, is left out of the
// list of all the boats (npcStates without a name; Ø3b, 10.11.2026). Nobody sees her there: the AIS shows the fleet within AIS_KM
// (15 km), the 3D view draws it within 30 km of a camera at most 8 km from the boat, and the rules of the road take the boats near
// by. Her state asked her harbour's quays of the vec tiles (fleetBerth, fleetPacks) in every frame, from Bodø as from Husøy: those
// were the readers that kept Senja's tiles coming back every minute far from Senja (the lag of 04.11.2026, point 4: each time
// VEC.ver moved twice, and all that is keyed on it was worked out again). Asked for by name (the chart's track of one boat, the
// rules' look back) she answers as before. Her reach: the longest of her routes and 5 km for the drift on the bank.
const FLEET_SEEN = 45;
function fleetOff(f, p){
  if (f.reach === undefined){ if (!f.R || !f.RR) return false; let r = 0; for (const R of f.R.concat(f.RR)) if (R && R.len > r) r = R.len; f.reach = r + 5; }
  const d = FLEET_SEEN + f.reach; return Math.abs(p.x - f.hp[0]) > d || Math.abs(p.y - f.hp[1]) > d;
}
function fleetState(i, H){
  const s = fleetState0(i, H), f = FLEET[i], home = {x:f.hp[0], y:f.hp[1]}, bp = fleetBerth(i);
  if (!bp){ if (!fleetPacks(f)){ s.p = berthShift(s.p, 'f' + i, false); return s; } return s.st === 'port' ? {p:home, hd:s.hd, st:'port', hidden:true} : s; }
  if (s.st === 'port') return {p:bp.p, hd:bp.hd, st:'port', berth:bp.face.id, face:bp.face};
  const d = dist(s.p, home); if (d < 0.45 && (s.st === 'out' || s.st === 'in')){ const u = d / 0.45; s.p = {x:bp.p.x + (s.p.x - bp.p.x) * u, y:bp.p.y + (s.p.y - bp.p.y) * u}; }
  return s;
}
// where a fleet boat's day starts, for its weather (V4)
const FHP = f => ({x:f.hp[0], y:f.hp[1]});
function fleetState0(i, H){
  const f = FLEET[i], big = f.L >= 14, g = gDate(H), hod = g.getUTCHours() + g.getUTCMinutes() / 60 + g.getUTCSeconds() / 3600;
  const dep = 4.5 + hash(i * 13 + 5) * 2.5, e = ((hod - dep) % 24 + 24) % 24, day0 = H - e, dI = Math.floor((day0 + 6) / 24);
  const k = f.R.length > 1 && hash(dI * 31 + i) < 0.5 ? 1 : 0, R = f.R[k], RR = f.RR[k];
  const moored = () => { const q = f.R[0] ? atRoute(f.R[0], 0) : {p:{x:f.hp[0], y:f.hp[1]}, hd:0}; return {p:q.p, hd:q.hd + Math.PI, st:'port'}; };
  if (!R || hash(dI * 17 + i * 7) < 0.12 || windAt(day0, FHP(f)) >= (big ? 15 : f.L >= 12 ? 13.5 : 12)) return moored();
  const cs = ((big ? 9.8 : 7.8) + hash(i * 3 + 1) * 1.8) * clamp(1 - (hsOpen(day0, FHP(f)) - 1.2) * 0.12, 0.65, 1) * NM, hsp = 5 * NM;
  const hz = Math.min(0.45, R.len * 0.25), tH = hz / hsp, T = tH + (R.len - hz) / cs, fishH = 5 + hash(dI * 7 + i * 3) * 3.5;
  if (e < T){ const sd = e < tH ? e * hsp : hz + (e - tH) * cs, a = atRoute(R, sd); return {p:a.p, hd:a.hd, st:'out'}; }
  if (e < T + fishH){
    const tf = e - T, C = 0.75, kc = Math.floor(tf / C), u = tf - kc * C, spot = R.pts[R.pts.length - 1];
    const dk = i + '|' + dI + '|' + kc; let D = DRIFT.get(dk);
    if (!D){
      // drift downwind over the bank, but never onto land: try nearby directions, then a shorter drift
      const jx = (hash(dI * 97 + i * 11 + kc) - 0.5) * 0.3, jy = (hash(dI * 89 + i * 5 + kc) - 0.5) * 0.3, st0 = {x:spot.x + jx, y:spot.y + jy};
      const Hc = day0 + T + kc * C, wd = (windDir(Hc, spot) - gridGamma(spot) + 180) * Math.PI / 180; let run = (0.35 + 0.075 * windAt(Hc, spot)) * NM * 0.62, end = st0, dd = wd;
      const ok = (a, b) => { for (let q = 1; q <= 8; q++){ const p = {x:a.x + (b.x - a.x) * q / 8, y:a.y + (b.y - a.y) * q / 8}; if (isLandFar(p) || coastDistFar(p) < 0.12) return false; } return true; };   // the core only: the fleet works anywhere
      search: for (let tries = 0; tries < 3; tries++, run *= 0.5) for (const off of [0, 0.5, -0.5, 1, -1, 1.6, -1.6, Math.PI]){ const a = wd + off, e2 = {x:st0.x + Math.sin(a) * run, y:st0.y - Math.cos(a) * run}; if (ok(st0, e2)){ end = e2; dd = a; break search; } }
      D = {st0, end, dd}; if (DRIFT.size > 3000) DRIFT.clear(); DRIFT.set(dk, D);
    }
    const st0 = D.st0, end = D.end, dd = D.dd;
    if (u < 0.62){ const q = u / 0.62; return {p:{x:st0.x + (end.x - st0.x) * q, y:st0.y + (end.y - st0.y) * q}, hd:dd + Math.PI / 2, st:'fishing'}; }
    const q = (u - 0.62) / 0.13; return {p:{x:end.x + (st0.x - end.x) * q, y:end.y + (st0.y - end.y) * q}, hd:dd + Math.PI, st:'fishing'};
  }
  const eb = e - T - fishH;
  if (eb < T){ const tb = (RR.len - hz) / cs, sd = eb < tb ? eb * cs : RR.len - hz + (eb - tb) * hsp, a = atRoute(RR, sd); return {p:a.p, hd:a.hd, st:'in'}; }
  return moored();
}
// ===== the NPC traffic along the coast (part 5 of the coast-wide plan, 03.10.2026; the user: full traffic along the coast, but only
// within the player's AIS range) =====
// The harbours, boats, grounds and routes come with the tiles' vec packs (tools/map/npc.py, 01c-vec.js t.npc), and where a boat is, is
// a function of the clock alone, as FLEET's: out in the morning from her berth to the harbour's mouth and along the route to one of
// her grounds, jigging there in drifts with the wind, home in the afternoon; in port in a gale (a bigger boat goes out in worse) or on
// a day off. Only the boats within AIS_KM of the boat you follow are worked out (coastNear), and their packs are asked for as she
// goes. They take no fish from the simulation's stock (only FLEET's do, which every player has).
const AIS_KM = 15;
// what the AIS shows (the chart, the 3D plotter): the coast's boats are already only those within AIS_KM (coastNear); Senja's own fleet,
// Senja's ferry are sailed everywhere (the fleet's fishing takes from the stock, 03-simulation.js), but shown only within AIS_KM of the
// boat you follow too (Jonas 09.10.2026: «Jeg er langt oppe i Finnmarka, men kan enda se NPC-båtene som er på Senja»); the coastal
// route's ships are only those within AIS_KM already (ferjeNear, 05b-ferje.js)
const aisShown = n => !(n.fleet || n.id === 'ferje') || !S.boat || dist(n.p, S.boat.pos) <= AIS_KM;
const hodOf = H => { const g = gDate(H); return g.getUTCHours() + g.getUTCMinutes() / 60 + g.getUTCSeconds() / 3600; };
// the way from a coast boat's berth out to the harbour mouth m0 (and back): straight where that leg is clear of the piers, docks, marks
// (obsSegHit, 3 m) and land, else straight out from the face first, 25 or 60 m, and on to m0; as before when neither is clear. Kept per
// boat, mooring version and mouth: {k, pts, len}
function coastWay(b, moored, m0){
  const k = MOOR.ver + ':' + m0.x + ':' + m0.y; if (b.way && b.way.k === k) return b.way;
  if (moored.none) return (b.way = {k, pts:[m0, m0], len:1e-6});   // no place in the harbour (L1): her day starts and ends at the mouth
  const p = moored.p, clear = (a, c) => { if (obsSegHit(a, c, 3)) return false; const n = Math.ceil(dist(a, c) * 1000 / 15); for (let i = 1; i < n; i++){ const u = i / n; if (coastLand({x:a.x + (c.x - a.x) * u, y:a.y + (c.y - a.y) * u})) return false; } return true; };
  let pts = [p, m0];
  if (!moored.buoy){
    // (out from the side she lies with to the water: across her heading, the side with water 15 m off)
    const sn = Math.sin(moored.hd || 0), cs = Math.cos(moored.hd || 0); let nr = null;
    for (const sg of [1, -1]) if (!nr && !coastLand({x:p.x + cs * sg * 0.015, y:p.y + sn * sg * 0.015})) nr = [cs * sg, sn * sg];
    const st = nr ? {x:p.x + nr[0] * 0.004, y:p.y + nr[1] * 0.004} : p;
    if (nr && !clear(st, m0)){
      for (const d of [0.025, 0.06]){ const o = {x:p.x + nr[0] * d, y:p.y + nr[1] * d}; if (!coastLand(o) && clear(st, o) && clear(o, m0)){ pts = [p, o, m0]; break; } }
      // else through the water cells of the 25 m mask to the mouth (a point of land between), pulled straight where the legs are clear
      if (pts.length === 2){ const W = coastCells(st, m0); if (W){ const P = [st]; let i = 0;
        while (i < W.length - 1){ let j = W.length - 1; while (j > i + 1 && !clear(W[i], W[j])) j--; P.push(W[j]); i = j; }
        // (only a way clear all along: else the straight line stands, as before)
        if (P.every((q, k) => !k || clear(P[k - 1], q))) pts = [p].concat(P.slice(0, -1), [m0]); } }
    }
  }
  let len = 0; for (let i = 1; i < pts.length; i++) len += dist(pts[i - 1], pts[i]);
  return (b.way = {k, pts, len: Math.max(len, 1e-6)});
}
// a way a to z (km) through the water cells of the 25 m mask within 300 m of the two (8 neighbours, no corner of a land cell cut, no
// breakwater thinner than a cell crossed: coastSegHit), as the cells' middles from a to z; null when there is none
function coastCells(a, z){
  const M = MAPD.L.mask; if (!M) return null; const c = M.c, x0 = Math.floor((Math.min(a.x, z.x) - 0.3) / c), y0 = Math.floor((Math.min(a.y, z.y) - 0.3) / c), x1 = Math.ceil((Math.max(a.x, z.x) + 0.3) / c), y1 = Math.ceil((Math.max(a.y, z.y) + 0.3) / c);
  const W = x1 - x0 + 1, at = (x, y) => ({x:(x + 0.5) * c, y:(y + 0.5) * c}), LM = new Map(), land = (x, y) => { const k = y * W + x; let v = LM.get(k); if (v === undefined){ v = coastLand(at(x0 + x, y0 + y)); LM.set(k, v); } return v; };
  const sx = Math.floor(a.x / c) - x0, sy = Math.floor(a.y / c) - y0, ex = Math.floor(z.x / c) - x0, ey = Math.floor(z.y / c) - y0, s0 = sy * W + sx, e0 = ey * W + ex;
  const prev = new Map([[s0, -1]]), Q = [s0];
  for (let h = 0; h < Q.length && h < 40000; h++){ const k = Q[h]; if (k === e0) break; const x = k % W, y = (k - x) / W;
    for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1], [1, 1], [1, -1], [-1, 1], [-1, -1]]){ const X = x + dx, Y = y + dy, kk = Y * W + X;
      if (X < 0 || Y < 0 || X >= W || Y > y1 - y0 || prev.has(kk) || (kk !== e0 && land(X, Y))) continue;
      if (dx && dy && (land(X, y) || land(x, Y))) continue;
      if (coastSegHit(at(x0 + x, y0 + y), at(x0 + X, y0 + Y))) continue;
      prev.set(kk, k); Q.push(kk); } }
  if (!prev.has(e0)) return null;
  const out = []; for (let k = e0; k !== -1; k = prev.get(k)){ const x = k % W; out.push(k === s0 ? {...a} : k === e0 ? {...z} : at(x0 + x, y0 + (k - x) / W)); }
  return out.reverse();
}
// where on that way at the share u of it (back: coming in, the heading turned about)
function coastWayAt(w, u, back){
  let d = clamp(u, 0, 1) * w.len;
  for (let i = 1; i < w.pts.length; i++){ const a = w.pts[i - 1], c = w.pts[i], L = dist(a, c);
    if (d <= L || i === w.pts.length - 1){ const t = L > 0 ? Math.min(1, d / L) : 1, hd = Math.atan2(c.x - a.x, -(c.y - a.y)); return {p:{x:a.x + (c.x - a.x) * t, y:a.y + (c.y - a.y) * t}, hd:back ? hd + Math.PI : hd}; }
    d -= L; }
  return {p:{...w.pts[w.pts.length - 1]}, hd:0};
}
// ===== One national coastal fleet (L2/N1 of docs/planer/bestand-og-flaate.md, 02.11.2026) =====
// The boats in the harbours along the coast are the vessel register's active boats under 28 m, kommune by kommune (tools/npc/flaate.py ->
// src/data/flaate.json, from fiske.json kom and Geonorge's kommuner), on the berths of the map's harbours (npc.py), the biggest boats on
// the biggest berths; a harbour whose kommune has no boats left for it lies empty. Each boat has its length group (lg) and main gear. A
// boat under 11 m fishes in the open group by a draw (about OPENF.n of them along the coast) and stays in port when the group is stopped
// and the boats are done (trykkOpenScale); the boats that answer to the rights players hold (the register on the server, npcReg) are
// not shown; and the ground of the day is drawn by the fleet's pressure there (fleetF, 03g-trykk.js).
let FLAATE_T = null; onCoast(D => { FLAATE_T = D.flaate; });
const FLAATE = {d:null, stop:new Map()};
function flaateData(){
  if (FLAATE.d !== null) return FLAATE.d;
  try { FLAATE.d = typeof FLAATE_T === 'string' ? JSON.parse(FLAATE_T) : false; } catch (e){ FLAATE.d = false; }
  return FLAATE.d;
}
const LG_OF = L => L < 11 ? 0 : L < 15 ? 1 : L < 21 ? 2 : 3;
function flaateApply(t){
  const D = flaateData(); if (!D || !t.npc) return;
  // Senja's square's harbours (tools/npc/senja.py: npc.py's rule run on the packs, the square let in), after the pack's own
  const X = D.x && D.x[t.tx + ':' + t.ty];
  if (X){ const ox = t.tx * MAPD.man.tile * 1000, oz = t.ty * MAPD.man.tile * 1000, k = (x, z) => ({x:(ox + x) / 1000, y:(oz + z) / 1000}), n0 = t.npc.length;
    X.forEach((h, j) => { const hi = n0 + j;
      t.npc.push({x:(ox + h.x) / 1000, y:(oz + h.z) / 1000, senja:true,
        boats:h.b.map((b, bi) => ({id:'c' + t.tx + ':' + t.ty + '.' + hi + '.' + bi, L:b[0], B:b[1], T:b[2], p:k(b[3], b[4]), hd:b[5], name:b[6], liv:(hi * 7 + bi) % 4})),
        grounds:h.g.map(g => { const pts = []; for (let i = 0; i + 1 < g[2].length; i += 2) pts.push(k(g[2][i], g[2][i + 1])); return {p:k(g[0], g[1]), pts}; })}); }); }
  t.npc.forEach((h, hi) => {
    const e = D.h[t.tx + ':' + t.ty + '.' + hi], slots = h.boats; if (!e){ h.boats = []; return; }
    h.boats = e.map(([bi, L, g]) => { const s = slots[bi]; if (!s) return null;
      const lg = LG_OF(L), b = Object.assign({}, s, {L, B:Math.round((0.3 * L + 0.9) * 10) / 10, T:Math.round((0.09 * L + 0.6) * 10) / 10, gear:D.meta.gear[g] || 'annet', lg});
      // the berth was placed for the breadth of the boat npc.py put there: a narrower boat comes in to the quay by half the difference
      if (s.B > b.B && t.quays){ const x = s.p.x * 1000, z = s.p.y * 1000; let best = null;
        for (const f of t.quays){ const a = (x - f.x) * f.ux + (z - f.z) * f.uz, o = (x - f.x) * f.nx + (z - f.z) * f.nz; if (Math.abs(a) <= f.hl && o > 0 && o < s.B / 2 + 3 && (!best || o < best.o)) best = {f, o}; }
        if (best){ const d = (s.B - b.B) / 2 / 1000; b.p = {x:s.p.x - best.f.nx * d, y:s.p.y - best.f.nz * d}; } }
      b.open = lg === 0 && hash(hashStr(b.id) % 1000003 * 3 + 11) < (D.meta.openShare || 0); return b; }).filter(Boolean);
  });
}
// whether the open group's boats are done on a day: the group stopped and its catch that day about nothing (kept per day)
function openDone(day0){
  const d = Math.floor(day0 / 24); let v = FLAATE.stop.get(d); if (v !== undefined) return v;
  v = typeof trykkOpenScale === 'function' && trykkOpenScale(d * 24 + 12) < 0.05; if (FLAATE.stop.size > 400) FLAATE.stop.clear(); FLAATE.stop.set(d, v); return v;
}
// the boats behind the rights the players hold, by length group: the register's NPC owners gone (u7-h10 under 11 m, h14 11-14.99, h20 15-20.99)
function heldShare(lg){
  const D = flaateData(); if (!D || !D.meta.lgN) return 0; const R = npcReg(), gone = id => Math.max(0, (REGN[id] || 0) - (R[id] || 0));
  const held = lg === 0 ? gone('u7') + gone('h7') + gone('h8') + gone('h9') + gone('h10') : lg === 1 ? gone('h14') : lg === 2 ? gone('h20') : 0;
  return held / Math.max(1, D.meta.lgN[lg] || 1);
}
// the ground of the day, drawn by the fleet's pressure there (cod, saithe and haddock), each ground at least a little
function coastGround(G, dI, i, H){
  if (G.length < 2 || typeof fleetF !== 'function') return G[Math.floor(hash(dI * 31 + i) * G.length)];
  const w = G.map(g => { const k = 'fw' + dI; if (g[k] === undefined){ g[k] = 0.2 + fleetF('torsk', g.p, H) + fleetF('sei', g.p, H) + fleetF('hyse', g.p, H); } return g[k]; });
  let r = hash(dI * 31 + i) * w.reduce((a, v) => a + v, 0); for (let j = 0; j < G.length; j++){ r -= w[j]; if (r <= 0) return G[j]; } return G[G.length - 1];
}
function coastState(b, H, hod = hodOf(H)){
  const i = b.seed || (b.seed = hashStr(b.id) % 1000003);
  const dep = 4 + hash(i * 13 + 5) * 4, e = ((hod - dep) % 24 + 24) % 24, day0 = H - e, dI = Math.floor((day0 + 6) / 24), G = b.h.grounds;
  const moored = coastMoor(b), pk = G.length ? coastGearKind(b) : null, set = pk ? coastSet(b, pk, Math.floor(dI / PASSIVE[pk].per), i, day0 + 12) : null;
  // (nets and pots lie in the sea between the days out; a line only while she is out with it)
  const home = set && pk !== 'line' ? Object.assign({}, moored, {set:{a:set.a, b:set.b, k:pk}}) : moored;
  // a day out is at most 17 hours (the weather is not asked at night)
  if (e > 17 || !G.length || hash(dI * 17 + i * 7) < 0.3 || windAt(day0, b.p) >= (b.L >= 15 ? 15 : b.L >= 12 ? 13.5 : 12) || (b.open && openDone(day0))) return home;
  const gr = set ? set.gr : coastGround(G, dI, i, day0 + 12), R = gr.R || (gr.R = prepRoute(gr.pts.map(q => [q.x, q.y]))), RR = gr.RR || (gr.RR = prepRoute(gr.pts.map(q => [q.x, q.y]).reverse()));
  const cs = ((b.L >= 14 ? 9.8 : 7.8) + hash(i * 3 + 1) * 1.8) * clamp(1 - (hsOpen(day0, b.p) - 1.2) * 0.12, 0.65, 1) * NM, hsp = 5 * NM;
  const m0 = R.pts[0], wy = coastWay(b, moored, m0), t0 = wy.len / hsp, tr = R.len / cs, T = t0 + tr, fishH = 5 + hash(dI * 7 + i * 3) * 3.5;
  const along = (a, c, u) => ({p:{x:a.x + (c.x - a.x) * u, y:a.y + (c.y - a.y) * u}, hd:Math.atan2(c.x - a.x, -(c.y - a.y))});
  const gs = set && pk !== 'line' ? {a:set.a, b:set.b, k:pk} : undefined;
  if (e < t0){ const q = coastWayAt(wy, e / t0, false); return {p:q.p, hd:q.hd, st:'out', set:gs}; }
  if (e < T){ const a = atRoute(R, (e - t0) * cs); return {p:a.p, hd:a.hd, st:'out', set:gs}; }
  if (set){
    // the passive gear: over to the set's end a, then (nets, pots) hauled a to b and set again b to a, or (a line) set a to b, standing
    // a few hours by its end, hauled b to a; back to the ground's centre and home. The part of the string in the sea goes with her.
    const tin = Math.max(1e-3, dist(gr.p, set.a) / cs), tback = tin, fH = fishH, A = set.a, Bp = set.b, line = pk === 'line';
    if (e < T + tin){ const q = along(gr.p, A, (e - T) / tin); return {p:q.p, hd:q.hd, st:'out', set:gs}; }
    if (e < T + tin + fH){ const u = (e - T - tin) / fH;
      if (line){
        if (u < 0.15){ const q = along(A, Bp, u / 0.15); return {p:q.p, hd:q.hd, st:'fishing', set:{a:A, b:q.p, k:pk}}; }
        if (u < 0.55) return {p:{...Bp}, hd:Math.atan2(Bp.x - A.x, -(Bp.y - A.y)), st:'fishing', set:{a:A, b:Bp, k:pk}};
        const q = along(Bp, A, (u - 0.55) / 0.45); return {p:q.p, hd:q.hd, st:'fishing', set:{a:A, b:q.p, k:pk}}; }
      if (u < 0.65){ const q = along(A, Bp, u / 0.65); return {p:q.p, hd:q.hd, st:'fishing', set:{a:q.p, b:Bp, k:pk}}; }
      const q = along(Bp, A, (u - 0.65) / 0.35); return {p:q.p, hd:q.hd, st:'fishing', set:{a:q.p, b:Bp, k:pk}}; }
    if (e < T + tin + fH + tback){ const q = along(A, gr.p, (e - T - tin - fH) / tback); return {p:q.p, hd:q.hd, st:'in', set:gs}; }
    const eb = e - T - tin - fH - tback;
    if (eb < tr){ const a = atRoute(RR, eb * cs); return {p:a.p, hd:a.hd, st:'in', set:gs}; }
    if (eb < tr + t0){ const q = coastWayAt(wy, 1 - (eb - tr) / t0, true); return {p:q.p, hd:q.hd, st:'in', set:gs}; }
    return home;
  }
  // on the ground: over to the boat's own spot, whole casts drifting off it (each cast ends where the next starts), back to the centre
  const spot = coastSpot(gr, dI, i), C = 0.75, nc = Math.max(1, Math.round(fishH / C)), fH = nc * C, tin = Math.max(1e-3, dist(gr.p, spot) / cs);
  if (e < T + tin){ const q = along(gr.p, spot, (e - T) / tin); return {p:q.p, hd:q.hd, st:'out'}; }
  if (e < T + tin + fH){
    const tf = e - T - tin, kc = Math.min(nc - 1, Math.floor(tf / C)), u = tf - kc * C, Hc = day0 + T + tin + kc * C, c = coastCast(b, gr, dI, i, kc, Hc, spot);
    if (u < 0.62){ const q = u / 0.62; return {p:{x:c.A.x + (c.E.x - c.A.x) * q, y:c.A.y + (c.E.y - c.A.y) * q}, hd:c.dir + Math.PI / 2, st:'fishing'}; }
    const nx = kc + 1 < nc ? coastCast(b, gr, dI, i, kc + 1, Hc + C, spot).A : gr.p, q = along(c.E, nx, Math.min(1, (u - 0.62) / 0.13)); return {p:q.p, hd:q.hd, st:'fishing'};
  }
  const eb = e - T - tin - fH;
  if (eb < tr){ const a = atRoute(RR, eb * cs); return {p:a.p, hd:a.hd, st:'in'}; }
  if (eb < tr + t0){ const q = coastWayAt(wy, 1 - (eb - tr) / t0, true); return {p:q.p, hd:q.hd, st:'in'}; }
  return moored;
}
// ===== where a coast boat lies at home (Jonas 18.10.2026: «npc-båter mange plasser er plassert i landmassen når de ligger ved kai»;
// «aldri konflikt med andre båter, verft, fiskemottak, utstyrsbutikk, naust, rorbuer eller landmasse») =====
// The pack's berth (npc.py) is alongside a quay face of the map data, which the fine coast that is drawn may put a few metres off, so
// half of the boats lay with one side ashore. Once the fine coast is in round the harbour, each boat's place is checked: the hull with
// a margin (L + 2 m by B + 1 m, 15 points) on water, its middle line clear of piers, quays on piles and sea marks (obsSegHit), away from
// the places the players lie at (the plants, yards, shops, rorbuer, Father's naust and the harbour units), and clear of the harbour's
// boats placed before it. A boat that does not fit is moved off the face the least that frees her (up to 8 m, then along the face),
// and one that still does not is put on a mooring buoy in the basin (as small boats lie in Norwegian harbours), swinging to the
// harbour's mouth. Until the coast is in, the pack's place stands (nothing is drawn so near anyway).
const MOOR = {ver:-1, PEN:3, SMALL:11, LED:16, FORE:13.5};   // PEN: the mooring pennant from the buoy to the bow (m); SMALL: under it a boat may lie at a dock or a buoy
// (LED, Jonas 27.11.2026, «Fri led forbi»: the free water a buoy leaves between the circle she swings on and the foreshore, m;
// FORE: how far the foreshore reaches from the coast's line, 17-farbar.js. The buoy lay her length and 8 m from the nearest land,
// and so in the middle of passages 20-30 m of water wide: Gamvik's way out and the mouth of Værøy verft's basin, where nothing
// bigger than a skiff had a way past her. The lane is asked on her nearest side, so it is there whatever lies on the other. The
// width of the water through the buoy was tried first and did not do it: the buoys moved to other places that shut the way.
// A boat with no such place is not shown in port, as before)
const moorBuoyRoom = L => L + MOOR.PEN + MOOR.FORE + MOOR.LED;
// a hull of half length r about x, z in a harbour unit's block (with its fill behind), its basin or its landing and bunker berths (L1,
// choice 3: the rest of the plant's quay is the harbour's boats' too)
function unitHit(x, z, r){
  for (const U of UNITA){ if (Math.abs(U.o[0] - x) > 240 || Math.abs(U.o[1] - z) > 240) continue; const [lx, lz] = unitL(U, x, z), g = ugeo(U);
    if (Math.abs(lx) <= g.basinX + r + 2 && lz >= -g.B - 4 && lz <= g.basinZ + 4) return true;
    for (const k in g.berth){ const b = g.berth[k]; if (Math.abs(lx - b[0]) <= b[1] / 2 + r + 2 && lz >= -4 && lz <= 30) return true; } }
  return false;
}
// inside a harbour, for a floating dock (L1): a quay face that stands in 3D within 80 m, or a breakwater within 120 m (x, z in m;
// not inHarbour of 01-world.js, which is the harbour pocket a route may cross)
function dockInHarbour(x, z){
  for (const t of vecTilesIn(x - 130, z - 130, x + 130, z + 130)){
    for (const f of t.quays){ if (!quayReal(f)) continue; const a = clamp((x - f.x) * f.ux + (z - f.z) * f.uz, -f.hl, f.hl); if (Math.hypot(f.x + f.ux * a - x, f.z + f.uz * a - z) <= 80) return true; }
    for (const P of t.molos || []) for (let i = 1; i < P.length; i++){ const [ax, az] = P[i - 1], [bx, bz] = P[i], dx = bx - ax, dz = bz - az, l2 = dx * dx + dz * dz || 1, u = clamp(((x - ax) * dx + (z - az) * dz) / l2, 0, 1); if (Math.hypot(ax + dx * u - x, az + dz * u - z) <= 120) return true; } }
  return false;
}
function moorBlocked(x, z, r){
  for (const q of PORTS) if (Math.abs(q.p.x * 1000 - x) < r + 60 && Math.abs(q.p.y * 1000 - z) < r + 60 && Math.hypot(q.p.x * 1000 - x, q.p.y * 1000 - z) < r + 45) return true;
  if (unitHit(x, z, r)) return true;
  if (typeof havnBlocked === 'function' && havnBlocked(x, z, r)) return true;   // the berths the players hold (07e-havn.js)
  const nh = S && S.naust && S.naust.o; if (nh && Math.hypot(nh[0] - x, nh[1] - z) < r + 45) return true;
  for (const R of rorbuIn(x / 1000 - 0.3, z / 1000 - 0.3, x / 1000 + 0.3, z / 1000 + 0.3)){ const s = R.site, o = s && s.o; if (Math.hypot((o ? o[0] : R.cand.x * 1000) - x, (o ? o[1] : R.cand.y * 1000) - z) < r + 35) return true; }
  return false;
}
// whether a hull of L x B m with its middle at p (km) and heading hd lies free; others: the boats placed already [{p, hd, L, B}]
function moorFree(p, hd, L, B, others){
  const s = Math.sin(hd), c = Math.cos(hd), hl = L / 2 + 1, hb = B / 2 + 0.5;
  for (const fa of [-1, -0.5, 0, 0.5, 1]) for (const ab of [-1, 0, 1]) if (isLand({x:p.x + (s * fa * hl + c * ab * hb) / 1000, y:p.y + (-c * fa * hl + s * ab * hb) / 1000})) return false;
  if (obsSegHit({x:p.x + s * hl / 1000, y:p.y - c * hl / 1000}, {x:p.x - s * hl / 1000, y:p.y + c * hl / 1000}, hb)) return false;
  if (moorBlocked(p.x * 1000, p.y * 1000, L / 2)) return false;
  for (const o of others){ const dx = (p.x - o.p.x) * 1000, dz = (p.y - o.p.y) * 1000, d = Math.hypot(dx, dz); if (d > (L + o.L) / 2 + 3) continue;
    // in the other's frame: along her and across her; free when apart either way (with a metre between), or wholly when one swings on a buoy
    const os = Math.sin(o.hd), oc = Math.cos(o.hd), al = Math.abs(dx * os - dz * oc), ac = Math.abs(dx * oc + dz * os);
    if (o.buoy || al < (L + o.L) / 2 + 1 && ac < (B + o.B) / 2 + 1) return false; }
  return !berthKept(p, hd, L, B);   // (the player's berths and the way in to them, 07-harbours.js)
}
// what the harbours' places are fixed on: the map that is in, and with #autonav2 the types of boats whose berths they keep off (07-harbours.js berthKeep)
const moorVer = () => VEC.ver * 1000 + COAST.built + berthKeep() * 1e10;
// whether the quay built out from the face f at a (m along it) to out m from the face (face.out: as the 3D view draws it, drawDocks
// quayMod, from 3 m in on the land out to her side, her length and 2 m more at each end) keeps clear of every boat placed already
// (others' items with q are quays, not boats). Jonas 13.11.2026: «vi kan ikke ha det sånn at det er kaier på innsiden av andre kaier. Da
// må heller den innerste kaien fjernes slik at båtene ligger … realistisk fortøyd … i den kaien som faktisk vises»: a boat whose quay
// would stand over a boat lying there already does not get that place (moorHarbour tries the next, then a dock or a buoy)
function quayClear(f, a, L, out, others){
  if (!(out > 0.3)) return true;
  const fx = f.x + f.ux * a, fz = f.z + f.uz * a, hl = L / 2 + 2;
  for (const o of others){ if (o.q) continue; const dx0 = o.p.x * 1000 - fx, dz0 = o.p.y * 1000 - fz; if (Math.hypot(dx0, dz0) > hl + out + o.L + 10) continue;
    const s = Math.sin(o.hd), c = Math.cos(o.hd), ohl = o.L / 2, ohb = o.B / 2;
    for (const fa of [-1, -0.5, 0, 0.5, 1]) for (const ab of [-1, 0, 1]){ const x = dx0 + s * fa * ohl + c * ab * ohb, z = dz0 - c * fa * ohl + s * ab * ohb, al = x * f.ux + z * f.uz, ac = x * f.nx + z * f.nz;
      if (Math.abs(al) < hl && ac > -3 && ac < out) return false; } }
  return true;
}
// the floating docks (tools/harbour/brygge.py): where a harbour's quays hold too few of its boats, a dock of the common kind is laid
// out from a straight bit of shore near it: the abutment on the shoreline, the 10 m gangway down to a row of 12 m pontoons running
// out to sea, and the boats alongside it on both sides, bow out. The dock is laid only where all of it is on water (the pontoons, and
// the boats with their margins), clear of piers, marks, the players' places and the boats placed already; else the boats go on
// buoys. A dock: {o, n (out to sea), u, s0 (where the pontoons start, m out from the shoreline), np (pontoons), h (its harbour)}
const FDOCK = {PL:12, PW:2.4, FB:0.5, GL:10, QTOP:2.4, ver:0};
FDOCK.GH = Math.sqrt(FDOCK.GL * FDOCK.GL - (FDOCK.QTOP - FDOCK.FB) ** 2);   // the gangway's run over the water
// the docks of the harbours in the tiles that are in (the obstacles and the 3D view read them)
function docksIn(x0, z0, x1, z1){ const out = []; for (const t of vecTilesIn(x0, z0, x1, z1)) for (const h of t.npc || []) for (const d of h.docks || []) out.push(d); return out; }
function dockFree(d, others, placed){
  const [ox, oz] = d.o, [nx, nz] = d.n, [ux, uz] = d.u, s1 = d.s0 + d.np * FDOCK.PL, P = (s, c) => ({x:(ox + nx * s + ux * c) / 1000, y:(oz + nz * s + uz * c) / 1000});
  for (let s = d.s0; s <= s1 + 0.01; s += 3) for (const c of [-1.5, 0, 1.5]){ const p = P(s, c); if (isLand(p) || depthF(p) < 1.2) return false; }
  if (obsSegHit(P(d.s0, 0), P(s1 + 1, 0), FDOCK.PW / 2 + 1)) return false;
  // Leave a passage beyond the boats (Urangsvåg). The bow may project 2 m beyond the last pontoon.
  // Centre a strip of open water past it, clear of the foreshore even on a sloping opposite bank.
  const half = MOOR.LED / 2, room = MOOR.FORE + half;
  for (const c of [0, -5, 5]){
    const p = P(s1 + 2 + half, c), gap = coastDistM(p, room);
    if (isLand(p) || (gap >= 0 && gap < room)) return false;
  }
  for (let s = 0; s <= s1; s += 6) if (moorBlocked(ox + nx * s, oz + nz * s, 15)) return false;
  // the boats placed already (at the quays round it, or swinging on buoys) clear of the dock and the boats that will lie along it: her
  // hull's points in the dock's frame outside the gangway and pontoons with 5 m each side for those alongside and 2 m off the end
  for (const o of placed || []){ const os = Math.sin(o.hd), oc = Math.cos(o.hd), hl = o.L / 2 + 1, hb = o.B / 2 + 1;
    if (Math.hypot(o.p.x * 1000 - ox, o.p.y * 1000 - oz) > s1 + o.L + 20) continue;
    for (const fa of [-1, -0.5, 0, 0.5, 1]) for (const ab of [-1, 0, 1]){ const dx = o.p.x * 1000 + os * fa * hl + oc * ab * hb - ox, dz = o.p.y * 1000 - oc * fa * hl + os * ab * hb - oz;
      const al = dx * nx + dz * nz, ac = Math.abs(dx * ux + dz * uz); if (al > -2 && al < s1 + 4 && ac < FDOCK.PW / 2 + 5) return false; } }
  // other docks within 300 m: 10 m apart at least, the pontoons' lines
  for (const e of others){ if (e === d || Math.hypot(e.o[0] - ox, e.o[1] - oz) > 300) continue; const e1 = e.s0 + e.np * FDOCK.PL;
    for (let s = 0; s <= s1; s += 3){ const px = ox + nx * s, pz = oz + nz * s; for (let q = 0; q <= e1; q += 3) if (Math.hypot(px - e.o[0] - e.n[0] * q, pz - e.o[1] - e.n[1] * q) < 10) return false; } }
  return true;
}
// the boats of other harbours fixed already within 600 m of p (km): they keep their places, the new ones keep off them
function moorAround(h, p){ const out = []; for (const t of vecTilesIn(p.x * 1000 - 600, p.y * 1000 - 600, p.x * 1000 + 600, p.y * 1000 + 600)) for (const g of t.npc || []){ if (g === h || g.moorVer !== MOOR.ver) continue;
  for (const b of g.boats) if (b.moored && !b.moored.none && dist(b.moored.p, p) < 0.6){ const q = b.moored.buoy, D = b.L * 2 + 2 * MOOR.PEN;
    out.push(q ? {p:q, hd:b.moored.hd, L:D, B:D, buoy:true} : {p:b.moored.p, hd:b.moored.hd, L:b.L, B:b.B}); } }
  // Senja's named boats (FLEET) at their berths: the square's coast boats (senja.py) keep off them
  if (h.senja) FLEET.forEach((f, i) => { if (dist({x:f.hp[0], y:f.hp[1]}, p) > 1.2) return; const m = fleetBerth(i); if (!m) return; out.push({p:m.p, hd:m.hd, L:f.L, B:f.B});
    const F = m.face; if (F && F.out > 0.3){ const c = (F.out - 3) / 2; out.push({p:{x:(F.x + F.nx * c) / 1000, y:(F.z + F.nz * c) / 1000}, hd:m.hd, L:f.L + 4, B:F.out + 3, q:true}); } });   // (and the quay built out to her)
  return out; }
function moorHarbour(h){
  // fixed again: its own docks and buoys out of the obstacles first (they would push its boats about)
  if ((h.docks && h.docks.length) || h.boats.some(b => b.moored && b.moored.buoy)){ h.docks = []; FDOCK.ver++; }
  h.moorVer = -1;
  const placed = moorAround(h, h), mouth = h.grounds.length ? h.grounds[0].pts[0] : null, need = [], cx = h.x * 1000, cz = h.y * 1000;
  // the quay faces of the harbour that stand in 3D (quayReal) with room left (quayFree), the one her pack's place is at first (the
  // pack laid her at a face of the map data; the fine coast may put it a few metres off): along each from that place outward in 2 m
  // steps, off its reserved parts (faceReserved), off the face by her half beam and 0.4 m and up to 8 m further out, the hull free
  const faces = [];
  for (const t of vecTilesIn(cx - 450, cz - 450, cx + 450, cz + 450)) for (const f of t.quays) if (quayReal(f) && quayFree(f) && Math.hypot(f.x - cx, f.z - cz) < 450 + f.hl) faces.push(f);
  for (const b of h.boats){
    const bx = b.p.x * 1000, bz = b.p.y * 1000, dOf = f => { const a = clamp((bx - f.x) * f.ux + (bz - f.z) * f.uz, -f.hl, f.hl); return Math.hypot(f.x + f.ux * a - bx, f.z + f.uz * a - bz); };
    faces.sort((f, g) => dOf(f) - dOf(g) || (f.id < g.id ? -1 : 1));
    let m = null;
    for (const f of faces){
      if (!quayFit(f, b.L, b.T)) continue; const res = faceReserved(f), lim = f.hl - b.L / 2 - 1; if (lim < 0) continue;
      const a0 = clamp((bx - f.x) * f.ux + (bz - f.z) * f.uz, -lim, lim), hd0 = Math.atan2(f.ux, -f.uz);
      for (let s = 0; s <= lim * 2 && !m; s += 2) for (const a of s ? [a0 + s / 2, a0 - s / 2] : [a0]){
        if (Math.abs(a) > lim || resHit(res, a, b.L / 2 + 1)) continue;
        // (out from the face as far as the quay must be built out over the 3D shore, quayOut in 07-harbours.js)
        const g0 = quayOut(f, a, b.L); if (g0 < 0) continue;
        for (let off = b.B / 2 + 0.4 + g0; off <= b.B / 2 + 8.5 + g0 && !m; off += 1){ const p = {x:(f.x + f.ux * a + f.nx * off) / 1000, y:(f.z + f.uz * a + f.nz * off) / 1000}; if (moorFree(p, hd0, b.L, b.B, placed) && quayClear(f, a, b.L, off - b.B / 2 - 0.4, placed)) m = {p, hd:hd0 + (hash(hashStr(b.id)) < 0.5 ? Math.PI : 0), face:faceAt(f, a, b.L, off - b.B / 2 - 0.4)}; }
        if (m) break; }
      if (m) break;
    }
    if (m){ b.moored = {p:m.p, hd:m.hd, st:'port', face:m.face}; placed.push({p:m.p, hd:m.hd, L:b.L, B:b.B});
      // the quay built out to her (from 3 m in on the shore to her side) is in the way of the boats placed after her
      const F = m.face; if (F.out > 0.3){ const c = (F.out - 3) / 2; placed.push({p:{x:(F.x + F.nx * c) / 1000, y:(F.z + F.nz * c) / 1000}, hd:m.hd, L:b.L + 4, B:F.out + 3, q:true}); }
    } else need.push(b);
  }
  // a floating dock inside the harbour for the boats under 11 m the quays did not take (L1, choice 2: a bigger boat lies at a quay or
  // not at all; a dock on the open shore outside the harbour is no harbour)
  const dockable = need.filter(b => b.L < MOOR.SMALL);
  let shortened = false;
  if (dockable.length){
    const others = docksIn(cx - 400, cz - 400, cx + 400, cz + 400);
    const avoid = (x, z) => moorBlocked(x, z, 20) || !dockInHarbour(x, z);
    for (const [r0, r1] of [[15, 150], [150, 300], [300, 450]]){
      const sp = shoreSpot(cx, cz, r0, r1, {half:5, bend:3, out:[6, 12, 20, 30], inl:[4, 10], avoid, pref:r0}); if (!sp) continue;
      const d = {o:sp.o, u:sp.u, n:[-sp.u[1], sp.u[0]], s0:FDOCK.GH - 0.6, np:Math.min(4, Math.max(1, Math.ceil(dockable.reduce((a, b) => a + b.L + 1.5, 0) / 2 / FDOCK.PL))), h};
      const planned = d.np;
      for (; d.np >= 1 && !dockFree(d, others, placed); d.np--);
      if (d.np < 1) continue;
      // the boats along it, both sides, from the shore end out (a bow may stand 2 m past the last pontoon)
      const hd = Math.atan2(d.n[0], -d.n[1]), s1 = d.s0 + d.np * FDOCK.PL, at = [d.s0 + 1, d.s0 + 1], got = [];
      for (const b of dockable){
        for (const side of [0, 1]){
          const sc = at[side] + b.L / 2; if (sc + b.L / 2 > s1 + 2) continue;
          const off = (side ? -1 : 1) * (FDOCK.PW / 2 + b.B / 2 + 0.3), p = {x:(d.o[0] + d.n[0] * sc + d.u[0] * off) / 1000, y:(d.o[1] + d.n[1] * sc + d.u[1] * off) / 1000};
          if (!moorFree(p, hd, b.L, b.B, placed)) continue;
          b.moored = {p, hd, st:'port', dock:true}; placed.push({p, hd, L:b.L, B:b.B}); at[side] = sc + b.L / 2 + 1.5; got.push(b); break;
        }
      }
      if (!got.length) continue;
      shortened = d.np < planned;
      (h.docks = h.docks || []).push(d); FDOCK.ver++;
      for (const b of got) need.splice(need.indexOf(b), 1);
      break;
    }
  }
  // a mooring buoy in the basin for the rest under 11 m: water with room to swing and a way past her (moorBuoyRoom: her length, the pennant, the foreshore and MOOR.LED m from the coast), away from the
  // berths and the rest. A bigger boat with no quay gets no place (none): she is not shown in port, and her day starts at the mouth
  for (const b of need){
    let m = null; if (b.L >= MOOR.SMALL){ b.moored = {p:b.p, hd:b.hd, st:'port', none:true}; continue; }
    // A shortened dock may leave more boats to moor (Sørburøy). Try a finer sweep only if the usual one found no room.
    for (const steps of (shortened ? [16, 32] : [16])) for (let r = 40; r <= 420 && !m; r += 30) for (let k = 0; k < steps && !m; k++){
      const a = (k + hash(hashStr(b.id) + r) * 0.9) / steps * 2 * Math.PI, p = {x:h.x + Math.sin(a) * r / 1000, y:h.y - Math.cos(a) * r / 1000};
      if (!coastFine(p) || isLand(p) || coastDistM(p, 100) < moorBuoyRoom(b.L) || depthF(p) < b.T + 1.5) continue;
      const hd = mouth ? Math.atan2(mouth.x - p.x, -(mouth.y - p.y)) : b.hd;
      if (!docksIn(p.x * 1000 - 60, p.y * 1000 - 60, p.x * 1000 + 60, p.y * 1000 + 60).every(d => { const e1 = d.s0 + d.np * FDOCK.PL; for (let q = 0; q <= e1; q += 3) if (Math.hypot(p.x * 1000 - d.o[0] - d.n[0] * q, p.y * 1000 - d.o[1] - d.n[1] * q) < b.L + 8) return false; return true; })) continue;
      // p is the buoy; she lies to it by the bow on her mooring pennant and swings round it with the wind and the tide (the circle free)
      const pen = (b.L / 2 + MOOR.PEN) / 1000;
      if (moorFree(p, hd, b.L * 2 + 2 * MOOR.PEN, b.L * 2 + 2 * MOOR.PEN, placed)) m = {p:{x:p.x - Math.sin(hd) * pen, y:p.y + Math.cos(hd) * pen}, hd, buoy:p};
    }
    if (!m) m = {p:b.p, hd:b.hd, none:true};   // nowhere free: she keeps the pack's place (counted by the tests)
    b.moored = {p:m.p, hd:m.hd, st:'port', buoy:m.buoy || null, none:!!m.none};
    placed.push(m.buoy ? {p:m.buoy, hd:m.hd, L:b.L * 2 + 2 * MOOR.PEN, B:b.L * 2 + 2 * MOOR.PEN, buoy:true} : {p:m.p, hd:m.hd, L:b.L, B:b.B});
  }
  if (need.some(b => b.moored.buoy)) FDOCK.ver++;   // the new buoys into the obstacles
  h.moorVer = MOOR.ver; h.moorK = moorKey(h);
}
// What a harbour's places stand on (05.11.2026, the lag at sea after havsteget): the vec tiles round it (the quays moorHarbour reads
// within 450 m) and the coast index of its chart pack, each by the object it is. MOOR.ver changes with any tile or coast index anywhere,
// and every harbour in reach was moored again at once (off Skjervøy 32 harbours, 0.2-0.4 s on a desktop and seconds on a phone, each
// time a tile 100 km off came or went); now only a harbour whose own data is new is (a tile decoded again gives new harbour objects).
const MOORT = new WeakMap(); let MOORTN = 0;
const moorTag = o => { if (!o) return 0; let n = MOORT.get(o); if (!n){ n = ++MOORTN; MOORT.set(o, n); } return n; };
function moorKey(h){ const cx = h.x * 1000, cz = h.y * 1000;
  return vecTilesIn(cx - 450, cz - 450, cx + 450, cz + 450).map(moorTag).join(',') + '|' + moorTag(coastIndexAt({x:h.x, y:h.y}, false)) + (berthKeep() || ''); }
// the places fixed before still stand on the same data: they are taken for the new version as they are
function moorStill(h){ if (!(h.moorVer > 0) || h.moorK == null || h.moorK !== moorKey(h)) return false; h.moorVer = MOOR.ver; return true; }
function coastMoor(b){
  const h = b.h; MOOR.ver = moorVer();   // new packs or coast indexes: the places are fixed again (rarely)
  if (h && h.moorVer === MOOR.ver && b.moored) return b.moored.none ? Object.assign({hidden:true}, b.moored) : b.moored;
  if (h && b.moored && moorStill(h)) return b.moored.none ? Object.assign({hidden:true}, b.moored) : b.moored;
  // the fine coast must be in round the harbour before the places are fixed; meanwhile the pack's place
  // (and the 25 m mask 500 m round the harbour, which the search for a dock or a buoy reads: a block not yet in would throw)
  if (h && coastFine(b.p) && coastIndexAt(b.p, false) && [[-0.5, -0.5], [0.5, -0.5], [-0.5, 0.5], [0.5, 0.5]].every(([dx, dy]) => { const q = {x:h.x + dx, y:h.y + dy}; return !mapSimAt(q) || mapReadyAt(q, 0); })){ moorHarbour(h); return b.moored.none ? Object.assign({hidden:true}, b.moored) : b.moored; }
  return {p:b.p, hd:b.hd, st:'port'};
}
// land for the coast's boats: the 25 m mask where its pack is in, else the national core's 200 m (always there)
const coastFine = p => mapSimAt(p) && mapReadyAt(p, 0), coastLand = p => coastFine(p) ? isLand(p) : isLandFar(p);
// a point on land walks back toward the ground's centre (a ground is 20 m deep or more)
function seaward(p, c){ for (let s = 0; s < 4 && coastLand(p); s++) p = {x:p.x + (c.x - p.x) * 0.4, y:p.y + (c.y - p.y) * 0.4}; return coastLand(p) ? {x:c.x, y:c.y} : p; }
// the boat's own spot for the day: 0.3 to 1.2 km off the ground's centre (they spread over the ground instead of stacking on it)
function coastSpot(gr, dI, i){ const a = hash(dI * 53 + i * 19) * 2 * Math.PI, r = 0.3 + hash(dI * 61 + i * 23) * 0.9; return seaward({x:gr.p.x + Math.sin(a) * r, y:gr.p.y - Math.cos(a) * r}, gr.p); }
// one cast: its start A near the spot and the end E of the drift downwind (each boat slants it its own way), turned about, across or
// shortened when the drift would reach the land, else the boat lies still. Kept per boat and cast; asked again once the 25 m mask is in
function coastCast(b, gr, dI, i, kc, Hc, spot){
  const key = (dI * 4096 + kc) * 2 + (coastFine(spot) ? 1 : 0), M = b.cc || (b.cc = new Map());
  let c = M.get(key); if (c) return c;
  if (M.size > 8) M.clear();
  const A = seaward({x:spot.x + (hash(dI * 97 + i * 11 + kc) - 0.5) * 0.3, y:spot.y + (hash(dI * 89 + i * 5 + kc) - 0.5) * 0.3}, gr.p);
  const wd = (windDir(Hc, gr.p) - gridGamma(gr.p) + 180) * Math.PI / 180 + (hash(i * 41 + 7) - 0.5) * 1.2, run = (0.35 + 0.075 * windAt(Hc, gr.p)) * NM * 0.62;
  c = {A, E:A, dir:wd};
  out: for (const f of [1, 0.5]) for (const t of [0, Math.PI, Math.PI / 2, -Math.PI / 2]){
    const a = wd + t, E = {x:A.x + Math.sin(a) * run * f, y:A.y - Math.cos(a) * run * f};
    if ([0.33, 0.66, 1].some(u => coastLand({x:A.x + (E.x - A.x) * u, y:A.y + (E.y - A.y) * u}))) continue;
    c = {A, E, dir:a}; break out;
  }
  M.set(key, c); return c;
}
// ===== The coast boats' own gear in the sea (Jonas 02.11.2026: «Garn, liner og annet utstyr skal være synlig og vises i kartplotteren») =====
// A boat whose main gear (flaate.json, the register's) is passive has her gear in the sea as Norwegian coast boats do: a garn boat a
// lenke of nets on her ground of the week, hauled and set again on each day out (and left soaking when the weather keeps her in); a pot
// boat a lenke of pots on her ground of the month; a line boat sets her line in the morning, lets it stand a few hours and hauls it the
// same day. 'blandet' is garn or line by a draw. The set is a function of the clock and the boat alone (every player sees the same),
// from her spot on the ground across the wind's way, turned until both ends and the line between are on water. The chart and the 3D
// view draw them as the other players' sets (NPCGEAR, filled by coastNear for the boats within reach).
const PASSIVE = {garn:{per:7, len:[0.35, 0.8]}, line:{per:1, len:[1.4, 3.0]}, teine:{per:28, len:[0.4, 0.9]}};
const NPCGEAR = [];
function coastGearKind(b){
  if (b.pk !== undefined) return b.pk; let g = b.gear;
  if (g === 'blandet') g = hash((hashStr(b.id) % 1000003) * 7 + 3) < 0.5 ? 'garn' : 'line';
  return (b.pk = PASSIVE[g] ? g : null);
}
// the boat's set of a period pI (a week for nets, a day for lines, a month for pots): {k, a, b, gr}
function coastSet(b, k, pI, i, H){
  const fine = coastFine(b.p) ? 1 : 0, key = k + ':' + pI + ':' + fine; if (b.cs && b.cs.key === key) return b.cs.v;
  const G = b.h.grounds, d0 = pI * PASSIVE[k].per, gr = coastGround(G, d0, i, H), a = coastSpot(gr, d0, i), R = PASSIVE[k].len;
  const L = R[0] + (R[1] - R[0]) * hash(pI * 71 + i * 13), a0 = hash(pI * 83 + i * 29) * 2 * Math.PI; let v = {k, a, b:a, gr};
  out: for (const f of [1, 0.6, 0.35]) for (let j = 0; j < 8; j++){ const an = a0 + j * Math.PI / 4, e = {x:a.x + Math.sin(an) * L * f, y:a.y - Math.cos(an) * L * f};
    if ([0.25, 0.5, 0.75, 1].some(u => coastLand({x:a.x + (e.x - a.x) * u, y:a.y + (e.y - a.y) * u}))) continue; v = {k, a, b:e, gr}; break out; }
  b.cs = {key, v}; return v;
}
const COASTM = {k:'', v:[], g:[]};
function coastNear(H, only){
  const b = S && S.boat; if (!b || !b.pos || !MAPD.man) return [];
  const R = AIS_KM, x = b.pos.x, y = b.pos.y, F = R + 25, k = H + '|' + x.toFixed(2) + ',' + y.toFixed(2) + '|' + VEC.ver;
  if (!only && COASTM.k === k) return COASTM.v;
  vecWant(x - F, y - F, x + F, y + F); vecPrune([b.pos], 120);
  const out = [], gear = [], hod = hodOf(H), hod1 = hodOf(H - 1 / 60);
  for (const t of vecTilesIn((x - F) * 1000, (y - F) * 1000, (x + F) * 1000, (y + F) * 1000)) for (const h of t.npc || []){
    // a harbour whose berths, routes and grounds all lie beyond the range is passed over (its reach: the farthest of them from its
    // middle, worked out once; a long waterfront is one harbour)
    if (h.reach === undefined){ h.reach = 0.3; for (const bt of h.boats) h.reach = Math.max(h.reach, dist(bt.p, h) + 0.1); for (const g of h.grounds) for (const q of g.pts.concat([g.p])) h.reach = Math.max(h.reach, dist(q, h) + 0.6); }
    if (dist(h, b.pos) - h.reach > R) continue;
    for (const bt of h.boats){
      if (only && only !== bt.id) continue;
      if (bt.lg != null && bt.lg < 3 && hash(hashStr(bt.id) % 1000003 * 5 + 17) < heldShare(bt.lg)) continue;   // a player holds that right
      bt.h = h; const A = coastState(bt, H, hod);
      if (!only && A.set && A.set.a !== A.set.b && Math.min(dist(A.set.a, b.pos), dist(A.set.b, b.pos)) <= R) gear.push({k:A.set.k, a:A.set.a, b:A.set.b, id:bt.id, name:bt.name});
      if (A.hidden || dist(A.p, b.pos) > R) continue;
      const P = A.st === 'port' ? A : coastState(bt, H - 1 / 60, hod1), dx = A.p.x - P.p.x, dy = A.p.y - P.p.y, sog = Math.hypot(dx, dy) / gridScale(A.p) / NM * 60;
      out.push({id:bt.id, name:bt.name, type:bt.L >= 14 ? 'kyst' : 'sjark', p:A.p, hd:A.hd, cog:sog > 0.15 ? Math.atan2(dx, -dy) : A.hd, v:Math.round(sog * 10) / 10, st:A.st, coast:true, L:bt.L, B:bt.B, T:bt.T, liv:bt.liv, mainGear:bt.gear});   // (the register's main gear: the 3D view draws her by it, view3d npcGearT; not «gear», which colregCls reads as her set being in the sea)
    }
  }
  if (!only){ COASTM.k = k; COASTM.v = out; COASTM.g = gear; }
  return out;
}
function npcStates(H, only){
  const out = [];
  // the coastal route's ships (Bergen - Kirkenes, one each way every day, by Entur's timetable; Senja's «MS Kystpilen» is one of them),
  // the car ferries, express boats and passenger ferries: Senja's own ferry (Botnhamn - Brensholmen, the summer season) and the coast's
  // within AIS range, by the timetable (05b-ferje.js)
  for (const n of ferjeNear(H, only)) out.push(n);
  // the local fleet: out early, fish on their banks, home in the afternoon; bigger boats go out in worse weather
  const fb = !only && S && S.boat && S.boat.pos;
  FLEET.forEach((f, i) => {
    if (only && only !== 'f' + i) return;
    if (fb && fleetOff(f, fb)) return;
    const A = fleetState(i, H); if (A.hidden) return; const B = fleetState(i, H - 1 / 60), dx = A.p.x - B.p.x, dy = A.p.y - B.p.y, sog = Math.hypot(dx, dy) / gridScale(A.p) / NM * 60;
    out.push({id:'f' + i, name:f.n, type:f.L >= 14 ? 'kyst' : 'sjark', p:A.p, hd:A.hd, cog:sog > 0.15 ? Math.atan2(dx, -dy) : A.hd, v:Math.round(sog * 10) / 10, st:A.st, fleet:true, fi:i, L:f.L, B:f.B, liv:i % 4});
  });
  // the coast's boats within AIS range of the boat you follow (part 5)
  if (!only || only[0] === 'c') for (const n of coastNear(H, only)) out.push(n);
  // the ocean fleet within AIS range (H1, 05d-hav.js), and the coast's and the ocean fleet's gear in the sea for the chart and the 3D view
  if ((!only || only[0] === 'v') && typeof havNear === 'function') for (const n of havNear(H, only)) out.push(n);
  if (!only){ NPCGEAR.length = 0; for (const g of COASTM.g) NPCGEAR.push(g); if (typeof HAV !== 'undefined') for (const g of HAV.gear) NPCGEAR.push(g); }
  // a boat in a mission: drifting with engine trouble, or on the tow line (09g-turer.js)
  if (!only || only[0] === 't') for (const n of turNpcs()) if (!only || only === n.id) out.push(n);
  // the coast guard's ship alongside during an inspection (09j-kystvakt.js)
  if (!only || only === 'kv') for (const n of kvNpcs(H)) out.push(n);
  // the old hands who went to a boat of their own, fishing out of their home port (14-crewlife.js alumniStates)
  if ((!only || only.startsWith('al')) && typeof alumniStates === 'function') for (const n of alumniStates(H)) if (!only || only === n.id) out.push(n);
  // the other players' boats near by (the shared world V3, ui/10h-world.js)
  if (!only || only[0] === 'p') for (const n of peerStates()) if (!only || only === n.id) out.push(n);
  // the rescue boat on her way to you and with you on the tow
  if (!only || only === 'rs'){ const r = rescueAis(H); if (r) out.push(r); }
  // the rules of the road (Ø11.1, 05e-sjovei.js): the classes, and the NPCs near the boat you follow that give way, where they are now
  return colregNpc(H, out, only);
}
// The other players' boats as the server last told them (ui/10h-world.js fills PEERS every 15 s, every minute while the relay is open: {id, boat, vtype, x, y, hd, v, st, liv,
// user, fs, at}: the owner's player name and sea time in points, core/09e-fartstid.js),
// carried on between the reports and eased onto each new one (PTRK below), so they glide with no jump. They
// look like the boat type they are (its length and beam pick the model, view3d.js npcKit) and carry the boat's name on the AIS.
const PEERS = [];
// The other players' sets standing in the sea near this boat (ui/10h-world.js, supabase gear_near): {k (garn, line, teine), a:{x, y}, b:{x, y}}, with
// nothing of the owner (tilbakemelding #35). The chart draws them in grey and the 3D view their buoys.
const PEERGEAR = [];
// another player's boat name goes into the chart's SVG and the AIS card as HTML, so nothing that could make markup is kept (the
// server strips the same, supabase/migrations/20261006020000_toplist.sql)
function peerName(s){ return String(s || '').replace(/[<>&"'`\\]/g, '').trim().slice(0, 24) || '–'; }
// another player's boat: the server gives '' for a name the word filter refuses (boat_show, CB5, steg 250; Jonas 14.12.2026), and for one
// it does not have: «Ukjent båt»
function peerBoat(s){ const n = peerName(s); return n === '–' ? (S.lang === 'en' ? 'Unknown boat' : 'Ukjent båt') : n; }
// Between the reports (every 15–60 s) a peer's boat is carried on along her heading at her speed, turning as she was turning between her last
// two reports (the turn dying out over PT_TURN s, so a turn at a route's corner is followed and then straightened), for up to PT_MAX s,
// after which she slows to a stop over PT_STOP s. When a new report comes, she is not moved there at once: the gap between where she is
// shown and where the new report puts her is taken up smoothly (PT_BLEND, longer for a bigger gap), so she glides onto the new track
// with no jump (Jonas 02.11.2026: «andre brukere sine båter … beveger seg i realtime uten hakking eller lagging»). A gap of more than
// PT_SNAP km (she has been towed, or reset) is jumped. PTRK holds the track per peer.
const PTRK = new Map();
const PT_TURN = 6;   // s: a turn dies out over this
// s at full speed with no new report: a far boat is heard once a minute when both games have the relay (ui/10h-world.js WORLD_RT_MS),
// so a report can be up to two minutes old when the next comes (35 until 17.11.2026, when the reports came every 15 s)
const PT_MAX = 125;
const PT_STOP = 10;   // s to slow to a stop after that
const PT_SNAP = 1.5;   // km: a bigger gap to a new report is jumped
const ptAng = (a, b) => { let d = (b - a) % (2 * Math.PI); if (d > Math.PI) d -= 2 * Math.PI; if (d < -Math.PI) d += 2 * Math.PI; return d; };
// the route a player's boat sends with her position (ui/10h-world.js worldTick): the chart plotter's waypoints from the leg she is on up to
// and with the first stop (wpStop: a port, a fishing ground, a set), at most 24 points and 40 km, as «x,y;x,y» in km with four decimals
function peerRouteStr(p, wps, idx){
  const out = []; let d = 0, q = p;
  for (let i = Math.max(0, idx | 0); i < (wps || []).length && out.length < 24; i++){
    const w = wps[i]; if (!w || !isFinite(w.x) || !isFinite(w.y)) break;
    d += dist(q, w); q = w; out.push(w.x.toFixed(4) + ',' + w.y.toFixed(4));
    if (wpStop(w) || d > 40) break;
  }
  return out.join(';').slice(0, 640);
}
// the route as points (null when there is none or it is not well formed)
function peerRoute(s){
  if (!s || typeof s !== 'string') return null; const out = [];
  for (const pr of s.split(';')){ const [x, y] = pr.split(',').map(Number); if (!isFinite(x) || !isFinite(y)) return null; out.push({x, y}); }
  return out.length ? out : null;
}
// along the route R from p by d km: {x, y, hd}, standing at its end (where she stops)
function routeWalk(p, R, d, hd0){
  let x = p.x, y = p.y, hd = hd0;
  for (const w of R){ const dx = w.x - x, dy = w.y - y, L = Math.hypot(dx, dy); if (L < 1e-7) continue;
    hd = Math.atan2(dx, -dy); if (d <= L){ return {x:x + dx / L * d, y:y + dy / L * d, hd}; } d -= L; x = w.x; y = w.y; }
  return {x, y, hd};
}
// where the report q puts her t real seconds after it: {x, y, hd}
function ptPred(q, w, t){
  const moving = q.st === 'sailing' && q.v > 0.2; if (!moving || t <= 0) return {x:q.x, y:q.y, hd:q.hd};
  // the time she has gone at full speed: all of it up to PT_MAX, then slowing to a stop over PT_STOP
  const spd = q.v * NM * GAME_RATE / 3600;   // km per real second
  // on her route: where the route puts her, for as long as the server keeps her report (two minutes); no guessing
  const R = q.R === undefined ? (q.R = peerRoute(q.rt)) : q.R;
  if (R) return routeWalk(q, R, spd * Math.min(t, 120), q.hd);
  const te = t <= PT_MAX ? t : PT_MAX + PT_STOP * (1 - Math.exp(-(t - PT_MAX) / PT_STOP));
  const hdAt = u => q.hd + w * PT_TURN * (1 - Math.exp(-u / PT_TURN));
  if (Math.abs(w) < 1e-4) return {x:q.x + Math.sin(q.hd) * spd * te, y:q.y - Math.cos(q.hd) * spd * te, hd:q.hd};
  const n = Math.min(24, 4 + Math.ceil(te / 2)), du = te / n; let x = q.x, y = q.y;
  for (let k = 0; k < n; k++){ const h = hdAt((k + 0.5) * du); x += Math.sin(h) * spd * du; y -= Math.cos(h) * spd * du; }
  return {x, y, hd:hdAt(te)};
}
// the track's pose at real time now (ms): the prediction from the last report plus what is left of the gap from the one before
function ptPose(T, now){
  const P = ptPred(T.q, T.w, (now - T.q.at) / 1000);
  if (T.off){ const u = (now - T.off.t0) / T.off.dur;
    if (u >= 1) T.off = null;
    else { const k = 1 - u * u * (3 - 2 * u); P.x += T.off.x * k; P.y += T.off.y * k; P.hd += T.off.hd * k; } }
  return P;
}
// a report into the track (ui/10h-world.js worldTick fills PEERS; here each peer's newest report is taken up once)
function ptTake(q, now){
  let T = PTRK.get(q.id);
  if (T && T.q.at === q.at && T.q.x === q.x && T.q.y === q.y) return T;
  // the same report again (the boat's page is hidden: the server keeps her last report for two minutes): her track stands
  if (T && Math.abs(T.q.at - q.at) < 1500 && T.q.x === q.x && T.q.y === q.y && T.q.hd === q.hd){ T.q = Object.assign({}, q, {at:T.q.at}); return T; }
  if (!T){ T = {q, w:0, off:null}; PTRK.set(q.id, T); return T; }
  const shown = ptPose(T, now), old = T.q, dt = (q.at - old.at) / 1000;
  // her turn rate from the last two reports (both under way, and not too far apart in time), as far as a boat turns
  T.w = !q.rt && q.st === 'sailing' && old.st === 'sailing' && dt > 2 && dt < PT_MAX + 10 ? clamp(ptAng(old.hd, q.hd) / dt, -0.25, 0.25) : 0;
  T.q = q; T.off = null;
  const P = ptPred(q, T.w, (now - q.at) / 1000), gx = shown.x - P.x, gy = shown.y - P.y, gd = Math.hypot(gx, gy), gh = ptAng(P.hd, shown.hd);
  if (gd < PT_SNAP && (gd > 1e-5 || Math.abs(gh) > 1e-3)) T.off = {x:gx, y:gy, hd:gh, t0:now, dur:1000 * clamp(1 + gd * 1000 / 70, 1.2, 6)};
  return T;
}
function peerStates(){
  const out = [], now = Date.now();
  for (const q of PEERS){
    const V = VESSELS[q.vtype] || VESSELS.trebat, moving = q.st === 'sailing' && q.v > 0.2;
    const T = ptTake(q, now), P = ptPose(T, now), p = {x:P.x, y:P.y}, age = (now - q.at) / 1000;
    const v = moving ? (q.rt || age <= PT_MAX ? q.v : q.v * Math.exp(-(age - PT_MAX) / PT_STOP)) : 0;
    out.push({id:'p' + q.id, name:peerBoat(q.boat), type:V.len >= 11 ? 'kyst' : 'sjark', p, hd:P.hd, cog:P.hd, v:Math.round(v * 10) / 10, st:q.st === 'fishing' ? 'fishing' : q.st === 'port' ? 'port' : 'out', player:true, vtype:q.vtype, L:V.len, B:V.beam || V.len / 3, liv:String(q.liv || '').slice(0, 160), lk:String(q.lk || '').slice(0, 64), ck:String(q.ck || '').slice(0, 300),
      user:q.user ? peerName(q.user).slice(0, 20) : '', fs:Math.max(0, +q.fs || 0)});
  }
  // the tracks of boats no longer heard go after two minutes
  if (PTRK.size > PEERS.length) for (const [id, T] of PTRK) if (now - T.q.at > 120000 && !PEERS.some(q => q.id === id)) PTRK.delete(id);
  return out;
}
const hooks = {};
let S;
const START_KR = 2000;   // what a new game starts with in the account (Jonas 09.11.2026, down from 15 000)
// The opening's funnel from the saves (Jonas 01.12.2026, «Tell fra lagringene»; supabase/migrations/20261201230000_apning.sql admin_opening).
// After the first trailers some 44 % of the new players went in the first minute, and that minute is blind to the usage statistics
// (asked after the letter and the boat's name). Counting it in the browser would read the device without consent (ekomloven § 3-15), so
// the server reads it from the save the game sends anyway (and the address's ?fra=, which the browser sends with the page's request; read as ?verv= is): a game begun from here carries op:1 and the link it came by (fra), and every
// save's summary (ui/10f-cloud.js saveSum) has openSum: how far the game has come in the letter, the start and the first trip.
// fraOf: the address's ?fra= (one per video or ad, trailer/TIKTOK-GUIDE.md), lower case, [a-z0-9-], at most 24 characters, '' without
function fraOf(search){
  const m = /[?&]fra=([^&#]*)/.exec(String(search || '')); if (!m) return '';
  let s = ''; try { s = decodeURIComponent(m[1]); } catch (e){ return ''; }
  return s.toLowerCase().replace(/[^a-z0-9-]/g, '').slice(0, 24);
}
// openSum: null for a game begun before (no op, and a game started again from Settings, which skips the letter: ui/08-actions.js reset);
// else tk, pk, mp (the letter's «Ta over», the start's «Start her», its chart in), ns or n3 (the naust in 3D, or given up without it), st (the first trip's steps done, of ids), f1 (the first fish aboard), ln (the landings), dn
// (the first trip done; then S.tut is 0 and the steps are gone, so dn stands for all of them) and fra
function openSum(o, ids){
  if (!o || !o.op) return null;
  // (the letter's clock is o.tutT until the boat is taken over and a copy in o.tut.T after; both are read, so an empty copy hides nothing;
  // the naust's marks are the guide's own, naustOpened or naustGaveUp, and tutNo3d keeps «without 3D» after the trip, when S.tut is 0)
  const tut = o.tut && typeof o.tut === 'object' ? o.tut : null, T = Object.assign({}, o.tutT || {}, (tut && tut.T) || {}), m = (tut && tut.m) || {};
  const n3 = m.naustGaveUp || o.tutNo3d ? 1 : 0;
  // (the letter's own marks, ui/08b-letter.js letterMark, steg 254: lt shown, le the envelope tapped, lr «Ta over» up; each step stands for
  // the ones before it, and «Ta over» for all three. lm: the letter was shown in an edition with the marks (its own mark lt), so the server
  // counts the letter's steps only among those games, not among games from before that passed it and still save. b: the second it was
  // shown, the game's beginning for the server's 36 hours, which a guest's registering does not move as it moves the account's created_at)
  const lr = T.read || T.take ? 1 : 0, le = T.env || lr ? 1 : 0, lt = T.lt || le ? 1 : 0, lm = T.lt ? 1 : 0;
  const r = {lm, lt, le, lr, tk:T.take ? 1 : 0, pk:T.pick ? 1 : 0, mp:T.map ? 1 : 0, ns:m.naustOpened && !n3 ? 1 : 0, n3,
    st:(ids || []).filter(k => m[k]), f1:m.fish1 ? 1 : 0, ln:Math.max(0, Math.min(99, o.landN | 0)), dn:o.tutDone ? 1 : 0};
  if (o.fra) r.fra = fraOf('?fra=' + o.fra);
  if (lm && Number.isFinite(+T.lt)) r.b = Math.round(+T.lt / 1000);
  return r;
}
function newState(){
  const home = PORTS[0];
  // a new game begins at the world's minute (core/01-world.js), on the seed everyone shares; with 2 000 kr (Jonas 09.11.2026, down from
  // 15 000): a tank of diesel and the ice before the first landing, so nobody starts on the overdraft, and the first landing is the money
  return {v:2, frame:'utm33', cal:CAL_NOW, t:WCLOCK.on ? worldT() : 0, lastReal:Date.now(), mult:1, lang:gameLang(), cash:START_KR,
    boat:{type:'trebat', pos:{x:home.p.x, y:home.p.y}, heading:0, v:0, fuel:60, ice:0, gear:true, status:'port', port:home.id, prev:null, engineUntil:0, fishUntil:null, engH:0, svcAt:0},
    equip:{vhf:false, ais:false, plotter:false, chirp:false, sonar:false, jukse:0, motor90:false}, crew:[], loan:null, member:false, msgs:[], sales:[], order:null, owned:['trebat'], lic:null, qseed:WCLOCK.on ? WORLD_SEED : Math.floor(Math.random() * 1e9), fm:{n:0, last:-1, kr:0, b:false}, haill:null, haillInv:{haill:0, luksus:0}, pubE:-1e9, target:'mix', streak:null, clothes:{olje:0, varme:0}, orders:null, rep:{}, bors:null, cevt:null, workLog:[], stock:initStock(), marks:[], navrows:[], incidents:[], lore:{}, tattoos:{}, tat:{}, pgear:newPGear(), sets:[], gseq:0, ops:null, company:'', boatName:'', tut:0, jobs:[], prep:{}, tripBuff:null, draftDep:null,
    plan:null, draft:[], draftSpeed:16, draftFull:true, trail:[{x:home.p.x, y:home.p.y, port:home.id}],
    settings:{deckFirst:true, autoOn:true, autoW:11, autoTo:'near', catchByWork:true, radarKit:true},
    hold:[], log:[], market:{}, stats:{revenue:0, costs:0, trips:0, kg:0}, lastSale:null, fishPlanH:3, lastIceWarn:-1e9, intro:false,
    bank:{kkOld:false},   // (a new game has no overdraft until the sea time; 03-simulation.js kkOpen)
    op:1, fra:fraOf(typeof location !== 'undefined' && location ? location.search : '')};   // (the opening's funnel: openSum above)
}
const KEEP_MIN = 60 * 24 * 60;
function log(no, en, k){ if (VTAG && S.fleet && S.fleet.length > 1 && S.boatName){ no = S.boatName + ': ' + no; en = S.boatName + ': ' + en; } S.log.push(k ? {t:S.t, no, en, k} : {t:S.t, no, en}); while (S.log.length > 4000 || (S.log.length && S.log[0].t < S.t - KEEP_MIN)) S.log.shift(); if (hooks.onLog) hooks.onLog(); }
// the deck log: one line every full hour at sea, and a noon observation in port
function navHour(){
  const b = S.boat, H = S.t / 60, hr = gDate(H).getUTCHours();
  if (b.status === 'port' && hr !== 12) return;
  S.navrows.push({t:S.t, port:b.status === 'port' ? b.port : null, st:b.status, hd:Math.round(trueDeg(b.heading, b.pos)) % 360, v:Math.round((b.status === 'sailing' ? b.v : 0) * 10) / 10, x:Math.round(b.pos.x * 1000) / 1000, y:Math.round(b.pos.y * 1000) / 1000, W:Math.round(windAt(H) * 10) / 10, wd:Math.round(windDir(H)), hs:Math.round(hsAt(b.pos, H) * 10) / 10, vis:Math.round(visibility(H))});
  while (S.navrows.length && S.navrows[0].t < S.t - KEEP_MIN) S.navrows.shift();
}
const holdTotal = () => S.hold.reduce((a, x) => a + x.kg, 0);
// the room a lot takes in the hold, one rule for every boat (Magnus 14.12.2026; from H2b, V2 A of docs/planer/havsteget-h2-autoline.md,
// 05.11.2026, only a freezer vessel's frozen fish): the fish as it will lie, gutted and headed by the species' conversion factor
// (SPECIES uh) once it is gutted or the deck will gut it, and in a hold with ice the ice on it, ICE_PER_KG per kg of that fish. Frozen
// fish, the RSW tanks and live crab take no ice. A lot still in the bleeding tub counts as it will lie, so an iced round hold does not
// fill past its room once the ice is on. The catch's kilos stay round weight everywhere else (the quota, the price, the orders); this is
// what fills the room (capHold), weighs on the boat and goes up on the pallets. (H3b) the snow crab's clusters by the year's factor
// (SPECIES.snokrabbe.uh); dead crab frozen round for meal (rund) by its round weight; the crab in the tanks (tank) is not in the room
const ICE_PER_KG = 0.3;
const iceRate = () => ICE_PER_KG * ((BOAT.fx && BOAT.fx.ice) || 1);
const lotGutted = x => x.gut ? !x.rund : !x.iced && !liveLot(x) && catchGut();
const prodKg = x => lotGutted(x) ? x.kg / ((SPECIES[x.sp] || {}).uh || 1) : x.kg;
const lotIce = x => x.frozen || x.tank || liveLot(x) || holdFreezes() || holdRSW() || !(x.iced || iceReady()) ? 0 : prodKg(x) * iceRate();
const lotRoom = x => x.tank ? 0 : prodKg(x) + lotIce(x);
const holdLoad = () => S.hold.reduce((a, x) => a + lotRoom(x), 0);
const holdIce = () => S.hold.reduce((a, x) => a + lotIce(x), 0);
// the room one round kg of a species coming over the rail takes once the deck has seen to it (as addCatch lays it down)
const roomPerKg = sp => lotRoom({sp, kg:1, gut:!!SPECIES[sp].whole, iced:holdRSW() && !SPECIES[sp].live});
// a lot the deck neither guts nor ices: a live species (king crab in the tub), or the snow crab in the tanks (H3b)
const liveLot = x => !!(x.tank || (SPECIES[x.sp] || {}).live);
// (with her type: not a small yard that does not take her, steg 326, nor a place the chart shuts to her, placeShut)
function nearestPort(p, type){ let best = null, bd = 1e9; for (const q of PORTS){ if (type && placeShut(q, type)) continue; const d = dist(p, q.p); if (d < bd){ bd = d; best = q; } } return best; }
// the nearest yard (portKind 'verft', 01-world.js): where a tow ends, since the hull wants mending after (Jonas 08.10.2026)
// (type: one that takes her: a small yard takes boats of up to 21 m, 06c-steder.js, and an ocean vessel goes by placeWhy)
function nearestYard(p, type){ let best = null, bd = 1e9; for (const q of PORTS){ if (portKind(q) !== 'verft' || (type && (yardSmall(q, type) || placeWhy(q, type)))) continue; const d = dist(p, q.p); if (d < bd){ bd = d; best = q; } } return best; }

function step(){
  if (!S.fleet || !S.fleet.length) ensureFleet();
  if (S.t % 60 === 0){ ordersTick(S.t / 60); turHour(); kvHour(); mktHour(S.t / 60); borsTick(S.t / 60); eachVessel(() => { shallowOut(); crewTick(S.t / 60); if (!(S.jobs && S.jobs.some(j => j.kind === 'hull' && j.until))) foulHour(S.t / 60); }); }   // (no fouling while she is on the slip)
  S.t += 1; const H = S.t / 60;
  stepPart(energyMinute);
  stepPart(turMinute);   // a tow made fast (09g-turer.js)
  stepPart(kvMinute);   // the coast guard alongside (09j-kystvakt.js)
  if (S.t % 60 === 0){ stepPart(hourly); eachVessel(navHour); eachVessel(loreHour); }
  if (S.t % 60 === 0) for (const pid in S.market) for (const sp in S.market[pid]) S.market[pid][sp] *= 0.97;
  if (S.t % 60 === 0 && S.stock) stockHour(H);
  if (S.t % 60 === 0) stepPart(() => gearHour(H));
  if (S.t % 2 === 0 && S.sets && S.sets.some(s => s.drift)) eachVessel(radarGearScan);   // the company's radars look for gear adrift (steg 183, 12r-radar.js)
  if (S.t % 60 === 0){ seasonDay(H); pressDay(H); bkNews(H); lbNews(H); openAddNews(H); }   // ... and the Greenland halibut's opening and stop (03d-quota.js)   // the seasons' news and the skrei festival (09c-seasons.js), a record price (09h-press.js)
  stepPart(() => folkPort(H));                        // Edvard on the quay in the home harbour (09d-folk.js)
  eachVessel(() => vesselStep(H));
  stepPart(lopTick);                          // the race Lindesnes–Nordkapp: the finish, the penalties, a tow (09o-kapplop.js)
  stepPart(achMinute);                        // the badges: rough weather, night fishing, players met (09f-merker.js)
  stepPart(fsMinute);                         // sea time with you aboard (09e-fartstid.js)
}
// the catch's minute aboard: the fish keeps (KEEP: a day in ice a day when iced, faster on deck in the warmth, not at all frozen; live
// crab by its own rates), the ice maker makes ice, and the hands on deck gut and ice. vesselStep each minute, and the hop over the rest
// of a route (06j-hopp.js) for each minute she would have sailed, with H and p where she would have been
function holdMinute(H, p){
  const kar = S.equip && S.equip.krabbekar; let rrs = null;
  for (const x of S.hold){ if (SPECIES[x.sp].live){ x.fresh = Math.max(0, x.fresh - (kar ? 0.4 : 2.5) / 60); continue; }
    // (the snow crab in the tanks lives or dies there: snoTankHour, H3b)
    if (x.frozen || x.tank) continue; if (!x.iced && rrs === null) rrs = keepRRS(H, p);
    x.fresh = Math.max(0, keepF(keepDay(x.fresh) + keepK(x, rrs) / 1440)); }
  iceMinute(); deckMinute();
}
// one vessel's minute: the catch keeps, the yard works, plans start, and the boat sails or fishes
function vesselStep(H){
  const b = S.boat;
  // a trim that has run its time (core BOOSTS): the speed goes back
  if (trimRec(b) && !trimOn(b)){ const T = BOOSTS[trimRec(b).k]; trimEnd(); if (T) log(T.no + ' er gått ut. Toppfarten er tilbake på ' + fmt(BOAT.vmax, 1) + ' knop.', 'The ' + T.en.toLowerCase() + ' has run out. Top speed is back at ' + fmt(BOAT.vmax, 1) + ' knots.'); }
  if (b.kast && !snvStill(b)) snvAbort('gone');   // a cast of the Danish seine she is no longer at: sailed off, towed, anchored (10g-snurrevad.js)
  if (b.gop && (b.status === 'idle' || b.status === 'sailing')) gopAbort('gone');   // a set or a haul she has left: the rest stands in the sea and can be hauled (tilbakemelding #1707; an engine stop only holds it)
  if (b.slep) trwWatch(b);   // a tow of the trawl: hauled before she goes anywhere (10f-trawl.js)
  const WA = workMinute();
  holdMinute(H, b.pos);
  if (S.t % 60 === 0 && BOAT.tank) snoTankHour(H);   // the live snow crab in the tanks (10e-krabbefabrikk.js, H3b)
  // a leak, the bilge pump, the water aboard (Fysikk 3, 16c-hull.js): every minute, also under tow and in port
  if (typeof hullMinute === 'function') hullMinute();
  // work queue at the yard and on the quay: runs while the boat is in port
  // (the crew's own jobs go at the pace of the hands on them this minute, core/13-work.js jobMinute: two or three baiting together are done
  // sooner, and nobody on it, it waits)
  // «Ferdig nå» kept (S.yardCredit, 10i-shop.js): the yard jobs running now are done at once, and the credit is used
  if (S.yardCredit > 0 && S.jobs && S.jobs.some(j => YARD_KINDS.includes(j.kind) && j.until != null && j.until > S.t)){ for (const j of S.jobs) if (YARD_KINDS.includes(j.kind) && j.until != null && j.until > S.t) j.until = S.t; S.yardCredit--; if (typeof yardUsed === 'function') yardUsed();   // (HS4: the credit is a grant on the server, told that it is used, ui/10i-shop.js)
    log('«Ferdig nå»: verftet gjør jobbene på «' + S.boatName + '» ferdig med én gang.', '«Done now»: the yard finishes the jobs on the «' + S.boatName + '» at once.'); }
  if (S.jobs && S.jobs.length && b.status === 'port' && typeof jobsCallMe === 'function') jobsCallMe();   // (15-energy.js: the job only you can do brings you down from the naust)
  if (S.restBack && typeof jobsRestBack === 'function') jobsRestBack();   // (and up again when it is done, or the rest you asked for while it waited)
  if (S.jobs && S.jobs.length && b.status === 'port'){ let done = null; for (const j of S.jobs){ jobOk(j); if (crewJob(j) ? jobMinute(j, WA) : ((j.until == null && (j.until = S.t + j.h * 60)), S.t >= j.until)) (done = done || []).push(j); }
    if (done){ S.jobs = S.jobs.filter(j => !done.includes(j)); done.forEach(finishJob); } }   // all side by side (06-services.js queueJob)
  // the crew's own jobs go on at sea with those who are free; the ones fishing, hauling or gutting are not (10b-gearcare.js seaWork)
  else if (S.jobs && S.jobs.length && seaWork()){ let done = null;
    for (const j of S.jobs){ if (!crewJob(j)) continue; jobOk(j); if (jobMinute(j, WA)) (done = done || []).push(j); }
    if (done){ S.jobs = S.jobs.filter(j => !done.includes(j)); done.forEach(finishJob); crewSay(null, 'workDone'); } }
  else if (S.jobs && S.jobs.length && b.status !== 'port') for (const j of S.jobs) if (crewJob(j)) jobWait(j);   // nobody free: it waits
  // the landing note comes when the catch is weighed in; the pump runs and the boat moves along the harbour
  if (b.land && S.t >= b.land.until) finishLanding();
  if (b.status === 'port'){ quayMinute(); shoreTick(); havnMinute(); }
  else if (typeof careTick === 'function' && S.pgear) careTick();   // the crew's upkeep and gear talk at sea (10b-gearcare.js seaWork)
  provMinute();   // an ocean vessel's provisions (04-crew.js, H2b)
  if (S.t % 60 === 0 && b.status !== 'port'){ autoFixHour(); tripHour(); }   // the autoline's hooks changed aboard (10b-gearcare.js) and the trip's limits (04-crew.js), H2b
  plan2Step(H);
  // planned departure
  if (S.plan && S.plan.depAt && S.t >= S.plan.depAt && (b.status === 'port' || b.status === 'idle')){
    const W0 = windAt(H);
    if (portBusy(b)){ S.plan.depAt = portBusy(b) + 1; log('Avgangen venter til arbeidet på kaia er ferdig.', 'Departure waits until the work at the quay is done.'); }
    else if (jobsLive().length && b.status === 'port'){ S.plan.depAt = (jobsDone() || S.t) + 1; log(jobsFreight() ? 'Avgangen venter til lasta er på plass.' : jobsCrewOnly() ? 'Avgangen venter til mannskapet er ferdig.' : 'Avgangen venter til verkstedet er ferdig.', jobsFreight() ? 'Departure waits until the freight is in place.' : jobsCrewOnly() ? 'Departure waits until the crew is done.' : 'Departure waits until the yard is done.'); }
    else if (!styrHeld(S.plan) && (W0 > windLim() || hsAt(b.pos, H) > seaLim()) && (S.plan.delays || 0) < 12){ S.plan.depAt += 60; S.plan.delays = (S.plan.delays || 0) + 1; log(W0 > windLim() ? 'Avgangen er utsatt en time. Vinden er ' + W0.toFixed(0) + ' m/s.' : 'Avgangen er utsatt en time. Sjøen er ' + hsAt(b.pos, H).toFixed(1).replace('.', ',') + ' m.', W0 > windLim() ? 'Departure postponed an hour. The wind is ' + W0.toFixed(0) + ' m/s.' : 'Departure postponed an hour. The sea is ' + hsAt(b.pos, H).toFixed(1) + ' m.'); }
    else depart();
  }
  if (planPortStuck()) planPortFree();   // a route left on a moored boat with no departure: taken away, so the chart is hers again
  if (b.status === 'unmooring'){ if (S.t >= b.castUntil){ const pid = b.port, q = quayPos(b), kind = berthKind(b); b.pos = {x:q.x, y:q.y}; b.status = 'sailing'; b.port = null;
      if (isBerth(pid)) havnFree(pid);   // a berth in a harbour is given up when she leaves it, unless it is her plan's home (07e-havn.js)
      // with the manoeuvring model running (the game open, 16b-dyn.js) she starts from the berth she lay at and backs out on the line
      const bp = typeof DYN !== 'undefined' && DYN.on && simRate() <= 12 && S.plan ? berthPose(pid, b.type || 'skiff', kind) || berthPose(pid, b.type || 'skiff') : null;
      if (bp){ b.pos = {x:bp.x, y:bp.y}; b.heading = bp.hd; DYN.dep = {bp, pid, naust:kind === 'naust'}; DYN.line = null; }
      b.castT = S.t;   // (the fenders and the lines are taken in and coiled on her way out, moorPhase 'stow')
      helmCastDone(pid, kind); } return; }
  if (b.status === 'port'){ if (b.landWait && b.port === b.landWait && mottakOpen(H)){ const pid = b.landWait; b.landWait = null; plan2Landed(pid); } return; }
  if (b.status === 'ptow'){ if (typeof ptowStep === 'function') ptowStep(); return; }   // towed by another player (ui/10o-ptow.js)
  if (b.status === 'tow'){ towStep(H); return; }        // the rescue boat comes and tows (rescue)
  // held for a hop (core/06j-hopp.js hopHeld; Jonas 12.11.2026: «stopper båten momentant som om den var fryst i tiden»): she stays where
  // she is, with no way, no diesel and no weather turning her, until the hop or the end of the hold
  if (hopHeld(b)){ b.v = 0; return; }
  const W = windAt(H), hs = hsAt(b.pos, H);
  // lying to (lieTo): the player taking her (a route, the helm) ends it; else she holds on till it eases
  if (b.hove){ if (b.status !== 'idle' || S.plan || helmOn()) b.hove = null; else lieToStep(W, hs); }
  if (['sailing', 'fishing', 'idle'].includes(b.status)) stabTick(H);
  if (b.status === 'engine' && S.t >= b.engineUntil){ b.status = b.prev || 'idle'; b.prev = null; log('Motoren startet igjen.', 'The engine is running again.'); }
  // the first trip waits in port for wind (the departure is put off) but does not turn back once out
  // (a save from before O3 that waits on the grounds for the luck: it fishes now, the first trip has no luck any more)
  if (b.tutWait){ if (b.status === 'idle'){ b.status = 'fishing'; b.fishUntil = S.t + b.tutWait * 60; log('Starter fiske i ' + b.tutWait + ' t.', 'Fishing for ' + b.tutWait + ' h.'); } b.tutWait = null; }
  // you are asleep alone aboard: nobody fishes, and the boat drifts (core/15-energy.js). On a route the autopilot holds her course and
  // she goes on to the route's end (tilbakemeldinger #47 and #48, 08.10.2026: asleep on Autonav to Honningsvåg, she drifted ashore)
  if (sleepAlone() && !b.anch && ['sailing', 'fishing', 'idle'].includes(b.status) && !(b.status === 'sailing' && S.plan)){ sleepDrift(H); risk(W, hs); return; }
  // (with the hand on the helm the skipper decides: no turning back by itself, 16-helm.js)
  // turning back by itself only when the wind rises over the limit while she is out (b.windArm: it has been under the limit since she
  // left); not when she casts off in a wind already over it, nor again after the skipper stopped the turn back, until it has dropped
  // (Vannareid 08.10.2026: in a steady gale every start, Stopp and «Sitter båten fast?» was turned straight back to the plant)
  // (a trip on the operations plan has the plan's own limits for wind and sea, plan2Wx in 06h-plan2-engine.js)
  // (an ocean vessel on her own trip works to her own limits, windLim and seaLim, and over them lies to at sea, as does any boat whose
  // nearest quay is far: lieTo)
  const wl = plan2Wx(), limW = wl ? wl.wind : windLim(), seaOver = wl ? hs > wl.hs : hs > seaLim();
  if (W <= limW && !seaOver) b.windArm = true;
  // (an ocean vessel on the operations plan, on a trip or waiting at sea, lies to over her own limits too, whatever the coast setting:
  // the plan's limits are for the gear, 06h-plan2-engine.js plan2Wx, H2c)
  if (b.slep && (W > limW || seaOver) && !helmOn()) trwHaul('vaer');   // (with the trawl out: hauled first, and then she lies to)
  if ((wl ? wl.shelter || wl.hav : true) && (W > limW || seaOver) && b.windArm && ['sailing','fishing','idle'].includes(b.status) && !(S.plan && S.plan.returning) && !S.tut && !helmOn() && !b.hove && !b.slep){
    b.windArm = false;
    if (wl ? wl.hav : (oceanBoat() || quayFar(b))){ lieTo(W, hs); if (hooks.onLieTo) hooks.onLieTo(W, hs, limW); return; }
    startReturn(true, W, false, seaOver && W <= limW ? hs : 0);
    // say it on the screen too, with where the limit is set (Vannareid 08.10.2026: the player did not know why the boat turned)
    if (hooks.onTurnBack) hooks.onTurnBack(!!wl, seaOver && W <= limW, W, hs, limW, wl ? wl.hs : 0);
  }
  if (b.status === 'sailing' || b.status === 'fishing') b.engH = (b.engH || 0) + (b.status === 'sailing' ? 1 : 0.25) / 60;
  if (b.status === 'sailing' && b.anch) b.v = 0;   // the anchor is coming up: the route or the helm waits for it (06e-anchor.js)
  else if (b.status === 'sailing' && b.slep) trwMinute(H, W, hs);   // (the wheel in the hand with the trawl out: helmStep moves her, the tow has its minute)
  else if (b.status === 'sailing'){ if (!helmOn()){ const p0 = b.pos; sail(H, W, hs); if (meAboard()) tatAdd('nm', kmTrue(p0, b.pos) / NM); } }   // by hand she moves every tick (helmStep)
  else if (b.status === 'fishing') fish(H, W, hs);
  else b.v = 0;
  if (typeof lieDrift === 'function' && !b.hove) lieDrift(H);   // with no way on she drifts with the wind and the sea (Fysikk 2, 16b-dyn.js)
  if (typeof gearWatch === 'function') gearWatch(b);   // a mile off her own gear: the alarm (U2)
  if (b.anch) anchorSwing(H);   // she lies to the anchor and swings round it with the wind and the current, or it comes up (06e-anchor.js)
  if (b.anch) anchorTick(H, W, hs);   // the anchor holds or drags
  plantFuel(b);
  risk(W, hs);
}
// the ocean vessel's own load at sea while she is not under way (H2b, 05.11.2026): the generators for the plate freezers, the factory's
// machines, the hydraulics and the hotel burn BOAT.plantLph litres an hour (under way the main engine's lph has them in). Calibrated so
// a trip of fishing and steaming burns about 3,700 litres a day (the profitability survey 2024, table G 14: 1.08 million litres a year
// for the conventional ocean vessels, 290 days in operation)
function plantFuel(b){ if (BOAT.plantLph && b.status !== 'sailing' && b.status !== 'adrift' && b.fuel > 0) fuelUse(b, BOAT.plantLph / 60); }
// speed for the coming minute: the boat speeds up and slows down gradually, and keeps to 5 knots within 250 m of a harbour
// (it starts slowing before it gets there)
function sailV(H, hs){
  const b = S.boat, pl = S.plan; if (!pl) return 0;
  // (the loss by where the sea comes from on the leg she is on, as the manoeuvring model has it: Fysikk 2, 03b-sea.js seaDirF)
  const w0 = pl.wps[pl.idx], cb = w0 && dist(b.pos, w0) > 1e-4 ? seaDirF(b.pos, H, Math.atan2(w0.x - b.pos.x, -(w0.y - b.pos.y))) : 1;
  let tgt = Math.min(pl.speed, speedCap(hs == null ? hsAt(b.pos, H) : hs, cb)), near = 1e9;
  for (const q of PORTS){ const d = dist(q.p, b.pos); if (d < near) near = d; }
  // brake before the next stop (a harbour or a fishing spot) or the route's end along the route, not when leaving
  let rem = 0, p0 = b.pos, stop = false; for (let i = pl.idx; i < pl.wps.length; i++){ const w = pl.wps[i]; rem += dist(p0, w); p0 = w; if (wpStop(w) || i === pl.wps.length - 1){ stop = true; break; } if (rem > 3) break; }
  if (near < 0.25 || (stop && rem < 0.25 + (b.v || 0) * NM / 60 * 1.1)) tgt = Math.min(tgt, 5);
  // the speed limit where she is and along the minute ahead at the speed she has (Ø11.8, 05e-sjovei.js fartAt): she is down to it
  // when she comes in, not a minute after, and a belt narrower than a minute's way is not crossed at speed
  // (inside the limit she is at it at once: a boat at these speeds stops her way in seconds, the minute's braking is for the harbour)
  const lim = fartLegKn(pl, b.pos, Math.max(b.v || 0, tgt) * NM / 60 * gridScale(b.pos), H), limHere = fartKn(b.pos, H); if (lim < tgt) tgt = lim;
  const acc = BOAT.accel || 3, prev = b.status === 'sailing' ? (b.v || 0) : 0;
  return Math.min(limHere, tgt > prev ? Math.min(tgt, prev + acc) : Math.max(tgt, prev - acc * 1.5));
}
function sail(H, W, hs){
  const b = S.boat, pl = S.plan;
  if (!pl){ b.status = 'idle'; b.v = 0; return; }
  if (b.fuel <= 0){ b.fuel = 0; b.status = 'adrift'; b.v = 0; log('Tom for drivstoff. Båten driver.', 'Out of fuel. The boat is adrift.'); return; }
  if (typeof dynLive === 'function' && dynLive()){ dynMinute(H, W); return; }   // the manoeuvring model has her on the tick (16b-dyn.js): the minute only books
  if (pl.replan){ b.v = 0; return; }   // a way round shallow water ahead is being found (sailReplan)
  styrAsk(pl, b);
  if (styrAlt(pl, b)){ b.v = 0; return; }
  if (pl.b2w && styrWait(pl)){ b.v = 0; return; }   // her banes are being found (Autonav 2.0, 17d-styr.js styrPlan): she lies where she is
  // (Autonav 2.0: the plan has a bane, and she follows it by the clock with the bane's own speeds, the sea's and the limits where
  // she is, as the boat model's tick does when the game is looked at: 17b-bane.js baneSail, baneCap; 17d-styr.js)
  if (pl.b2 && baneSail(pl, b, Infinity, W)) return;
  const v = sailV(H, hs); b.v = v;
  let left = v * NM / 60 * gridScale(b.pos);   // (true km on the grid: gridScale, H1b)
  fuelUse(b, fuelLph(v, W) / 60);
  obsSail(pl, b);   // round a bridge's pier, a pier or a mark on the leg ahead (11b-obstacles.js)
  if (sjvSail(pl, b, left)) return;   // giving way for a vessel she must (Ø11.1, 05e-sjovei.js): the minute is the manoeuvre's
  // (her squat at the minute's speed, in open water: the manoeuvring model has the narrow sounds when the game is open, Ø9 F5)
  let sq = 0; try { sq = dynSquat(dynCalOf(b).P, v * KN_MS, false); } catch (e){}
  while (left > 1e-9 && pl.idx < pl.wps.length){
    const w = pl.wps[pl.idx], d = dist(b.pos, w);
    if (d > 1e-6) b.heading = Math.atan2(w.x - b.pos.x, -(w.y - b.pos.y));
    const to = d <= left ? {x:w.x, y:w.y} : {x:b.pos.x + (w.x - b.pos.x) / d * left, y:b.pos.y + (w.y - b.pos.y) / d * left}, gp = groundCheck(b.pos, to, sq);
    if (gp){ if (!sailReplan(pl, b, gp)){ if (gp.ice) sailStop(pl, b, iceWhy(gp)); else runAground(gp); } return; }
    if (d <= left){ b.pos = to; left -= d; if (arrive(w)) return; }
    else { b.pos = to; left = 0; }
  }
}
// Shallow water or a skerry on the leg ahead, on a leg the route called safe (not one the player drew through it and cast off on
// anyway: pl.unsafe, ui/08-actions.js): the boat never runs aground on it. She stops 25 m short, and Autonav finds a way round from
// there to the next waypoint (leiaRoute, 11-route.js), spliced into the route; found none, she stops and the rest of the route goes
// back to the draft. Three tries a leg at most. (Tilbakemeldinger #47 and #48, 08.10.2026: a boat on Autonav must never end up on
// land. The legs are checked when the route is made; this is the net under them, also after a drift, a pause or a tow.)
// Returns true when she is held back here, false when the leg is the player's own unsafe one (then she grounds as before).
const SAIL_RP = {n:0, at:'', pl:null, wait:0, since:0, tgt:null, nT:0, gp:null};   // (the tries are counted per leg of this route: a new route with the same leg index and length begins at none)
// (and per shallow on the way to a point of the route, past the ways round put in before it: each way round that is found puts points in
// and begins the leg's count again, so one that leads back onto the same ground could go round for good. Eight ways round from within
// 300 m of each other to one point at most; other shallows further on count anew)
const SAIL_RPMAX = 8;
const SAIL_NONE = ['Grunt vann forut, og Autonav fant ingen trygg vei rundt. Båten ligger stille. Legg en ny rute.', 'Shallow water ahead, and Autonav found no safe way round. The boat lies still. Set a new route.'];
// a way round being found while the time away is played (ui/08-actions.js playMinutes): the minutes wait for it, as they wait for the
// map, so a boat that meets shallow water with the game closed goes round and on instead of lying still for the rest of the time away
// (tilbakemelding #97); a search that never answers holds them 20 s at most
function sailWaiting(){ return SAIL_RP.wait > 0 && Date.now() - SAIL_RP.since < 20000; }
function sailReplan(pl, b, gp){
  if (pl.unsafe && pl.unsafe[pl.idx]) return false;
  const w = pl.wps[pl.idx], d = dist(b.pos, gp);
  if (d > 0.03){ const f = (d - 0.025) / d, q = {x:b.pos.x + (gp.x - b.pos.x) * f, y:b.pos.y + (gp.y - b.pos.y) * f}; if (!groundCheck(b.pos, q)) b.pos = q; }
  b.v = 0;
  const key = pl.idx + '|' + pl.wps.length; if (SAIL_RP.at !== key || SAIL_RP.pl !== pl){ SAIL_RP.at = key; SAIL_RP.pl = pl; SAIL_RP.n = 0; }
  const none = gp.ice ? iceWhy(gp, true) : SAIL_NONE;
  let j = pl.idx; while (j < pl.wps.length - 1 && pl.wps[j].obs) j++; const tg = pl.wps[j];
  if (SAIL_RP.tgt !== tg || !SAIL_RP.gp || dist(SAIL_RP.gp, gp) > 0.3){ SAIL_RP.tgt = tg; SAIL_RP.nT = 0; } SAIL_RP.gp = {x:gp.x, y:gp.y};
  // (the way round found on this leg was the leg itself, no point put in: the same search again gives the same. The hands take her on
  // past the shallows along the line instead, the last way out, 16b-dyn.js dynHandsOn; Træna utstyrsbutikk, 14.11.2026)
  if (!gp.ice && pl.rpNone && pl.rpNone.tg === tg && S.t - pl.rpNone.t < 20 && typeof dynHandsOn === 'function' && dynHandsOn(pl)){ pl.rpNone = null; return true; }
  if (++SAIL_RP.n > 3 || ++SAIL_RP.nT > SAIL_RPMAX){ sailStop(pl, b, none); return true; }
  pl.replan = {t:S.t, w:Date.now(), ice:gp.ice ? {x:gp.x, y:gp.y} : null};   // (ice: what she waits at is ice, for the words if the search never answers, 16b-dyn.js)
  if (gp.ice){ const w = seaIceWords(gp); log(w.no + ' Autonav stopper og finner en vei rundt.', w.en + ' Autonav stops and finds a way round.', 'nav'); }
  else log('Grunt vann forut. Autonav stopper og finner en vei rundt.', 'Shallow water ahead. Autonav stops and finds a way round.', 'nav');
  const from = {x:b.pos.x, y:b.pos.y}, to = {x:w.x, y:w.y}, PL = pl, vid = S.cur;
  // on this vessel's state when the way is found (the player may be aboard another by then)
  const bound = fn => { const v = typeof vesselById === 'function' ? vesselById(vid) : null; if (v && v.id !== S.cur) onVessel(v, fn); else fn(); };
  let pr; try { pr = autoVei(from, to, null, w.port || null, planOn() ? {last:true} : undefined); } catch (e){ pr = Promise.resolve(null); }
  let open = true; const done = () => { if (open){ open = false; SAIL_RP.wait = Math.max(0, SAIL_RP.wait - 1); } };
  SAIL_RP.wait++; SAIL_RP.since = Date.now();
  pr.then(res => bound(() => { done();
    if (S.plan !== PL || !PL.replan) return;   // the route was changed meanwhile
    PL.replan = null;
    // (no way round from here on a leg the route itself called safe: the hands take her on past the shallows along the line, the last way
    // out (Jonas 14.11.2026), where the manoeuvring model has her; else she stops and says so. Tvedestrand verft, 14.11.2026)
    if (!res || res.why || !res.wps || !res.wps.length){ if (!gp.ice && typeof dynHandsOn === 'function' && dynHandsOn(PL)) return;
      // (and before she stops: a new way from where she lies to the route's end, the rest of the route dropped, as a player would set it.
      // At Tussøy utstyrsbutikk she lay 27 m short of a point of the route by the rocks, and no way to that point was found, while the way to
      // the shop from there was open; allesteder-15, seed 3, 16.11.2026. Once a route, and not for one that fishes or works on the way)
      const E = PL.wps[PL.wps.length - 1], rest = PL.wps.slice(PL.idx);
      if (!gp.ice && E !== w && !PL.rpEnd && rest.every(q => !(q.fish > 0) && !q.act && !q.anchor)){ PL.rpEnd = true; PL.replan = {t:S.t, w:Date.now(), ice:null}; SAIL_RP.wait++;
        let pr2; try { pr2 = autoVei({x:S.boat.pos.x, y:S.boat.pos.y}, {x:E.x, y:E.y}, null, E.port || null, planOn() ? {last:true} : undefined); } catch (e){ pr2 = Promise.resolve(null); }
        pr2.then(r2 => bound(() => { SAIL_RP.wait = Math.max(0, SAIL_RP.wait - 1); if (S.plan !== PL || !PL.replan) return; PL.replan = null;
          if (!r2 || r2.why || !r2.wps || !r2.wps.length){ sailStop(PL, S.boat, none); return; }
          const nw = r2.wps.slice(0, -1).map(q => ({x:q.x, y:q.y, port:null, fish:0, leia:true})).concat([E]);
          PL.wps.splice(PL.idx, PL.wps.length - PL.idx, ...nw); if (PL.unsafe) PL.unsafe.splice(PL.idx, PL.unsafe.length - PL.idx, ...nw.map(() => false)); PL.obsK = null;
          if (typeof DYN !== 'undefined' && DYN.line && DYN.line.plan === PL) DYN.line = null;
          log('Autonav fant en ny vei dit. Går videre.', 'Autonav found a new way there. Going on.', 'nav'); }))
          .catch(e => { SAIL_RP.wait = Math.max(0, SAIL_RP.wait - 1); console.error(e); bound(() => { if (S.plan === PL && PL.replan){ PL.replan = null; sailStop(PL, S.boat, none); } }); });
        return; }
      sailStop(PL, S.boat, none); return; }
    const ins = res.wps.slice(0, -1).map(q => ({x:q.x, y:q.y, port:null, fish:0, leia:true, obs:true}));
    PL.rpNone = ins.length ? null : {t:S.t, tg};
    // (the way round is the leg itself, from where she lies now: the model's line was drawn from where she was when the route last
    // changed, and that first piece of it crossed the islet she stopped for, 30 m off her, while the leg from her is clear. The line is
    // drawn again from her, 16b-dyn.js dynLineBuild; before, the same line met the same ground and she stopped, «fant ingen trygg vei
    // rundt»: Træna utstyrsbutikk, 14.11.2026, steg 126)
    if (!ins.length && typeof DYN !== 'undefined' && DYN.line && DYN.line.plan === PL && S.boat === b) DYN.line = null;
    PL.wps.splice(PL.idx, 0, ...ins); if (PL.unsafe) PL.unsafe.splice(PL.idx, 0, ...ins.map(() => false)); PL.obsK = null;
    log('Autonav fant en vei rundt. Går videre.', 'Autonav found a way round. Going on.', 'nav');   // (also when the way is the leg itself: she goes on along it, tests/dyntest.py 2c)
  })).catch(e => { done(); console.error(e); bound(() => { if (S.plan === PL && PL.replan){ PL.replan = null; sailStop(PL, S.boat, none); } }); });
  return true;
}
// the ice ahead (H1b R5): why she stops, with or without a try at a way round
function iceWhy(p, tried){ const w = seaIceWords(p); return tried ? [w.no + ' Autonav fant ingen vei rundt. Båten ligger stille. Legg en ny rute.', w.en + ' Autonav found no way round. The boat lies still. Set a new route.'] : [w.no + ' Båten ligger stille. Legg en ny rute.', w.en + ' The boat lies still. Set a new route.']; }
// the boat stops where she is, and what is left of the route goes back to the draft (as «pause» does, ui/03b-route.js routePause)
function sailStop(pl, b, why){
  // (a stop while she eases off after «Stopp», pl.halt: the rest of her route is in the draft already, ui/08-actions.js routeKeep)
  if (!pl.halt){ S.draft = pl.wps.slice(pl.idx).map(w => ({...w})); S.draftSpeed = pl.speed || S.draftSpeed; if (pl.full != null) S.draftFull = !!pl.full; if (typeof draftForget === 'function') draftForget(); }
  S.plan = null; b.status = 'idle'; b.v = 0;
  log(why[0], why[1], 'nav'); if (typeof toast === 'function') toast(S.lang === 'en' ? why[1] : why[0]);
}
// A route left on a boat that lies moored, with no departure set (tilbakemeldingene 262, 307, 341, 375, 386, 406, 20.–24.11.2026: «får
// ikke slettet waypoints», «hele ruta har låst seg»; five players pressed «Sitter båten fast?» with st port and plan true in the
// telemetry). Nothing sails it (the departure block above wants depAt, and she is not under way), the chart plotter can neither
// change nor delete it (ui/03b-route.js canEditDraft) and the dock has no «Avbryt» without a departure time, so the player could do
// nothing but have the boat moved out to sea. Every way a route is set from the quay ends in depart(), which casts off, sets depAt
// or takes the route away, so the state should not be; how it comes about is not found yet, and what the route was goes to the
// telemetry (plan_port) to find it. The route is taken away and no draft is made of it: what is left of it ends where she lies.
// The standing plan's route (ops) is the plan's own to end (06h-plan2-engine.js): told once, and left.
function planPortStuck(){ const b = S.boat; return !!(S.plan && !S.plan.depAt && b && b.status === 'port' && !portBusy(b)); }
function planPortFree(){
  const pl = S.plan, b = S.boat; if (!pl || pl.stuckTold) return null;
  const was = {idx:pl.idx == null ? null : pl.idx, n:(pl.wps || []).length, ops:!!pl.ops, k:pl.opsK || null, ret:!!pl.returning, halt:!!pl.halt, mob:!!pl.mob, p2:!!pl.p2, end:((pl.wps || [])[(pl.wps || []).length - 1] || {}).port === b.port, dep:pl.depAt === null ? 0 : pl.depAt === undefined ? -1 : 1};
  if (pl.ops) pl.stuckTold = true;
  else { S.plan = null; log('Ruta sto fast ved kaia og er tatt bort. Legg en ny rute i kartet.', 'The route was stuck at the quay and has been taken away. Lay a new route in the chart.', 'nav'); }
  if (typeof cloudEv === 'function') cloudEv('plan_port', was);
  return was;
}
// «Stopp» under way: the route from here to a point a little ahead on it, far enough to slack off and stop there (about a boat's
// stopping way at the speed she has; Jonas 06.10.2026: not «bråstoppe»). The 3D boat follows it and stops exactly on the point;
// need (km) is how far ahead she needs it to stop gently from where she is on the screen (G3.haltNeed).
function haltPlan(need){
  const b = S.boat, pl = S.plan; if (!pl || b.status !== 'sailing' || pl.idx >= pl.wps.length) return null;
  let left = Math.max(clamp((b.v || 0) * 0.012, 0.03, 0.3), need || 0), p0 = b.pos; const wps = [];
  for (let i = pl.idx; i < pl.wps.length; i++){
    const w = pl.wps[i], d = dist(p0, w);
    if (d >= left || w.port || i === pl.wps.length - 1){ const f = Math.min(1, left / Math.max(d, 1e-9)); wps.push({x:p0.x + (w.x - p0.x) * f, y:p0.y + (w.y - p0.y) * f}); break; }
    wps.push({x:w.x, y:w.y}); left -= d; p0 = w;
  }
  return {wps, idx:0, speed:pl.speed, full:pl.full, returning:false, depAt:null, unsafe:[], halt:true};
}
function arrive(w){
  const b = S.boat, pl = S.plan;
  // (a berth in one of the coast's harbours, shut to the players since 15.11.2026, HAVN.shut: passed as a point, never moored at; a way home
  // along the trail from before, or a plan from before, still named one, the kontroll of steg 126)
  if (w.port && typeof HAVN !== 'undefined' && HAVN.shut && isBerth(w.port)){ w.port = null; delete w.berth; log(HAVN_WHY[0], HAVN_WHY[1]); }
  // (and a small yard that does not take her, steg 326: she stops off it, and the log says where the nearest one that does is)
  if (w.port && yardFor(b.type, w.port, w.berth) !== w.port){ const y = placeWhy(portById(w.port), b.type); w.port = null; delete w.berth; log(y[0], y[1]); }
  S.trail.push({x:w.x, y:w.y, port:w.port || null});
  if (w.port){ dock(w.port, w.berth); return true; }
  pl.idx++;
  if (w.anchor){ S.plan = null; b.status = 'idle'; b.v = 0; if (!dropAnchor(true)) log('Fant ikke grunn å ankre på her.', 'Found no ground to anchor on here.'); return true; }   // a rest at anchor, or home at an anchorage (06h-plan2-engine.js)
  if (!(w.fish > 0) && pl.idx < pl.wps.length){ const nw = pl.wps[pl.idx], c = Math.round(trueDeg(Math.atan2(nw.x - w.x, -(nw.y - w.y)), w)) % 360; log('WP' + pl.idx + ' passert. Ny kurs ' + String(c).padStart(3, '0') + '°.', 'WP' + pl.idx + ' passed. New course ' + String(c).padStart(3, '0') + '°.', 'nav'); }
  // a person in the water (14b-sikkerhet.js mobWater): no work at the waypoint, the boat stops there (Discord 08.12.2026)
  if ((w.act || w.fish > 0) && !pl.mob && typeof mobWater === 'function' && mobWater()){ S.plan = null; b.status = 'idle'; b.v = 0; b.fishUntil = null; return true; }
  // work with passive gear at this waypoint: set or haul, then any fishing hours with the jig
  if (w.act){ b.status = 'idle'; const why = w.act.op === 'cycle' ? gearCycle(w, w.fish) : w.act.op === 'haul' ? startHaul(w.act.sid, w.act.reset, w.fish) : startSet(w.act.kind, w.act.spec, w.fish); if (!why) return true; log(why[0], why[0]); if (S.plan && S.plan.p2 && typeof plan2ActWhy === 'function') plan2ActWhy(w, why); if (!(w.fish > 0)) b.status = 'sailing'; }
  if (w.fish > 0){ b.status = 'fishing'; b.fishUntil = S.t + w.fish * 60; if ((rigJig() || (S.plan && S.plan.ops && !S.plan.noJig)) && vesselJigs()) log('Fremme på feltet. Starter fiske i ' + w.fish + ' t.', 'Arrived on the grounds. Fishing for ' + w.fish + ' h.'); else log('Fremme. Båten er rigget for ' + rigName(rigOf()).toLowerCase() + ', så den ligger og venter i ' + w.fish + ' t.', 'Arrived. The boat is rigged for ' + rigName(rigOf()).toLowerCase() + ', so it waits for ' + w.fish + ' h.'); return true; }
  if (pl.idx >= pl.wps.length){ S.plan = null; b.status = 'idle'; b.v = 0; if (pl.halt) log('Stoppet båten.', 'Stopped the boat.'); else log('Fremme ved siste veipunkt. Ligger stille.', 'Reached the last waypoint. Stopped.'); return true; }
  return false;
}
// «Sitter båten fast?» (the Redning app; tilbakemelding #49, 08.10.2026: in Vannareid the boat went ten metres and jumped back to the
// plant, by Autonav and by hand): the boat is put out on safe water just off where she is, the outer end of the harbour's way in or the
// nearest point at least 200 m from land and deep enough, and lies still there. Not under tow; at most every ten real minutes. What
// the boat's state was goes to the telemetry, so the cause of a boat that cannot get away can be found.
const UNSTUCK = {gap:10 * 60e3};
function unstuckWhy(){
  const b = S.boat;
  if (b.status === 'tow') return ['Redningsskøyta har deg på slep.', 'The rescue boat has you in tow.'];
  if (S.unstuckAt && Date.now() - S.unstuckAt < UNSTUCK.gap) return ['Vent noen minutter før du prøver igjen.', 'Wait a few minutes before you try again.'];
  return null;
}
function unstuckSpot(){
  const b = S.boat, sd = safeDepth(), pt = b.port ? portById(b.port) : null, near = pt || nearestPort(b.pos), from = b.status === 'port' && pt ? pt.p : b.pos;
  const ok = q => { try { return !isLand(q) && coastDist(q) >= 0.2 && depthF(q) >= sd + 1; } catch (e){ return false; } };
  if (near && dist(near.p, from) < 2){ let path = null; try { path = approachPath(near); } catch (e){} if (path && path.length && ok(path[0])) return path[0]; }
  for (const r of [0.3, 0.5, 0.75, 1, 1.5, 2, 3, 4]) for (let i = 0; i < 24; i++){ const a = i * Math.PI / 12, q = {x:from.x + Math.sin(a) * r, y:from.y - Math.cos(a) * r}; if (ok(q)) return q; }
  return null;
}
// Aground in the first weeks (Jonas 16.11.2026, before the launch: «de skal også få muligheten til å flytte båten ut på havet igjen uten
// skade på skrog da det er en stor sannsynlighet for at skaden skyldes spillet, ikke brukeren nå i startfasen»): every time, the hull
// as it was before she ran aground (b.agSnap, runAground in 01-world.js) and the boat out on safe water as «Sitter båten fast?» puts her.
// AG.free false takes the offer away again.
const AG = {free:true};
const agCan = () => AG.free && S.boat.status === 'aground' && !!S.boat.agSnap;
function agFree(){
  if (!agCan()) return ['Båten står ikke på grunn.', 'The boat is not aground.'];
  const b = S.boat, A = b.agSnap, dmg0 = b.dmg, at0 = S.unstuckAt;
  b.dmg = A.dmg ? JSON.parse(JSON.stringify(A.dmg)) : null; if (typeof hullSync === 'function') hullSync(b);
  S.unstuckAt = 0; const why = unstuck();
  if (why){ b.dmg = dmg0; if (typeof hullSync === 'function') hullSync(b); S.unstuckAt = at0; return why; }   // (no safe water near: as she was)
  b.tripBad = A.tripBad; b.agSnap = null; S.unstuckAt = at0;   // (and «Sitter båten fast?» is not held back by it)
  const inc = (S.incidents || []).filter(i => i.k === 'aground').pop(); if (inc) inc.freed = true;
  log('Skroget er som før grunnstøtingen.', 'The hull is as it was before she ran aground.', 'nav');
  return null;
}
// a boat at sea lying with her middle a few metres on land (a knock against a floating dock by the shore put her there: Myre,
// tilbakemelding #497, 07.12.2026): Autonav's search starts in no cell on land, so every tap said «Fant ingen rute dit». The nearest
// water within REFLOAT_KM where she floats, and the tap pulls her there (unstuck with that spot) before the route is found; null when
// she is not on land at sea, or none is that near (further inland is not a stranding but a fault, and «Sitter båten fast?» is for it)
const REFLOAT_KM = 0.06;
function refloatSpot(){
  const b = S.boat; if (!b || S.plan || (b.status !== 'idle' && b.status !== 'fishing')) return null;   // (not under way, in port, aground or in tow)
  try { if (!isLand(b.pos)) return null; } catch (e){ return null; }
  const H = S.t / 60, need = BOAT.draft + LEIA.minOver;
  const wet = q => { try { return !isLand(q) && depthF(q) + tideCD(H, q) >= need; } catch (e){ return false; } };
  for (let k = 1; k * 0.004 <= REFLOAT_KM + 1e-9; k++){ const r = k * 0.004;
    for (let i = 0; i < 24; i++){ const a = i * Math.PI / 12, q = {x:b.pos.x + Math.sin(a) * r, y:b.pos.y - Math.cos(a) * r}; if (wet(q)) return q; } }
  return null;
}
function unstuck(at){   // (at: the spot refloatSpot found; then no wait between tries, and «Sitter båten fast?» is not held back by it)
  const why = at ? null : unstuckWhy(); if (why) return why;
  const b = S.boat, to = at || unstuckSpot(); if (!to) return ['Fant ikke trygt vann i nærheten.', 'Found no safe water near by.'];
  const was = {st:b.status, port:b.port || null, berth:b.berth || null, plan:!!S.plan, idx:S.plan ? S.plan.idx : null, helm:!!(S.helm && S.helm.on), rest:!!S.rest, land:!!b.land, shift:!!b.shift, fuel:!!b.fueling, after:!!b.after, jobs:(S.jobs || []).map(j => j.kind), sleep:!!(S.sleep && S.t < S.sleep.until), dock:(S.dockLog || []).slice(-6), x:+b.pos.x.toFixed(3), y:+b.pos.y.toFixed(3)};
  if (S.rest) restEnd(true);
  if (typeof helmOff === 'function') helmOff();
  if (b.gop) gopAbort('return');
  b.land = b.shift = b.fueling = b.after = null; b.landWait = null; b.tow = null; b.castUntil = null; b.castT = null;
  S.plan = null; b.anch = null; b.pos = {x:to.x, y:to.y}; b.status = 'idle'; b.port = null; b.v = 0; b.fishUntil = null; b.berth = null; b.windArm = false;
  S.trail = [{x:to.x, y:to.y, port:null}]; if (!at) S.unstuckAt = Date.now();
  if (at) log('Båten ble dratt av land ut på vannet like ved.', 'The boat was pulled off the land into the water close by.', 'nav');
  else log('Båten ble flyttet ut på trygt vann og ligger stille.', 'The boat was moved out to safe water and lies still.', 'nav');
  if (typeof cloudEv === 'function') cloudEv('unstuck', at ? Object.assign(was, {refloat:true}) : was);
  return null;
}
// ---- making fast and casting off with people (OB2, 09.11.2026; docs/planer/om-bord.md F1-F3): the short spells round a quay, on the
// game's own clock, so nothing waits for the 3D view (the shared clock, catchUp, #no3d and the fleet on the operations plan go on as
// before). The work stations follow them (13-work.js: the helm is held and the hands are on the lines and the fenders), and the 3D view
// follows the stations (deckcrew.js, view3d/15-env-mooring.js). 'prep' the fenders out on the way in, the last 400 m of a route to a
// harbour; 'in' the first game minute alongside (in the 3D view she is still on her way in to the berth); 'lines' the lines on;
// 'out' the lines in while she casts off (CAST_MIN, also when she moves to the other quay); 'stow' the fenders in and the lines coiled,
// the first game minute clear of the quay. null otherwise
const MOOR_IN = 1, MOOR_LINES = 1, MOOR_STOW = 1, MOOR_PREP_KM = 0.4;
function moorPhase(b){
  b = b || S.boat; if (!b) return null;
  if (b.status === 'unmooring') return 'out';
  if (b.status === 'port'){ const sh = b.shift;
    if (sh){ if (S.t < sh.castUntil) return 'out'; if (S.t < sh.arriveAt) return 'in'; return S.t < sh.until ? 'lines' : null; }
    if (b.moorT == null) return null; const g = S.t - b.moorT; return g < 0 ? null : g < MOOR_IN ? 'in' : g < MOOR_IN + MOOR_LINES ? 'lines' : null; }
  if (b.status !== 'sailing') return null;
  if (b.castT != null && S.t - b.castT >= 0 && S.t - b.castT < MOOR_STOW) return 'stow';
  // on a route to a harbour (the first harbour on it is where she docks, 05-vessels.js sail): the fenders out the last stretch in
  const pl = S.plan; if (!pl || !pl.wps || !b.pos) return null;
  for (let i = pl.idx || 0; i < pl.wps.length; i++){ const w = pl.wps[i]; if (!w.port) continue;
    let d = dist(b.pos, pl.wps[pl.idx || 0]); for (let k = (pl.idx || 0) + 1; k <= i && d < MOOR_PREP_KM; k++) d += dist(pl.wps[k - 1], pl.wps[k]);
    return d < MOOR_PREP_KM ? 'prep' : null; }
  return null;
}
function dock(pid, berth){
  const b = S.boat; pid = yardFor(b.type, pid, berth);   // (towed to a small yard that does not take her: laid at the one that does, steg 326; a route and the hand on the helm never come here with one)
  const port = portById(pid); S.tripBuff = null; if (b.gop) gopAbort('dock');
  S.dockLog = (S.dockLog || []).concat([{t:S.t, pid, st:b.status}]).slice(-6);   // the last moorings, for «Sitter båten fast?» (unstuck)
  if (port.rorbu) rorbuSite(port);   // its berth is found before the boat is put there (07d-rorbu.js)
  if (isBerth(pid)){ havnHold(pid); b.hvDay = null; }   // a berth in a harbour: hers while she lies there, the day's due paid (07e-havn.js)
  b.anch = null; b.status = 'port'; b.port = pid; b.v = 0; b.fishUntil = null; b.pos = {x:port.p.x, y:port.p.y}; b.moorT = S.t; b.castT = null; b.shift = b.fueling = b.after = null;
  b.berth = berth === 'naust' && siteFits(b.type, pid) && quayFace(pid, 'naust') ? 'naust' : 'main';   // a route can end at Father's naust (07c-naust.js)
  if (typeof achVisitPort === 'function') achVisitPort(pid);
  if (typeof PTOW !== 'undefined') PTOW.docked(pid);   // moored with another player's boat in tow: the tow is done (ui/10o-ptow.js)   // «Havner besøkt» and the rest (09f-merker.js)
  const wasOps = S.plan && S.plan.ops, opsK = S.plan && S.plan.opsK;
  S.plan = null; S.trail = [{x:port.p.x, y:port.p.y, port:pid}];
  if (b.berth === 'naust') log('Fortøyd ved naustet i ' + port.name + '.', 'Moored at the boathouse in ' + port.name + '.');
  else if (port.rorbu) log('Fortøyd ved rorbua i ' + port.name + '.', 'Moored at the rorbu in ' + port.name + '.');   // 07d-rorbu.js
  else log('Fortøyd i ' + port.name + '.', 'Moored in ' + port.name + '.');
  // by Autonav (or any route) to a rorbu: the rest starts by itself on arrival when you are aboard and not rested (Jonas 08.10.2026);
  // the plan's trips are the crew's, who sleep at a rorbu on their own; with you aboard, Driftsplan 2 takes you in when she lies a while (plan2MeRest)
  if (port.rorbu && !wasOps && meAboard() && !(S.tut) && typeof S.energy === 'number' && S.energy < 98 && typeof restStart === 'function' && !resting()){
    const why = restStart(); if (why && typeof toast === 'function') toast(S.lang === 'no' ? why[0] : why[1]); }
  tatTripEnd(pid);
  turDock(pid);   // freight picked up or delivered (09g-turer.js)
  lopDock(pid);   // a checkpoint of the race (09o-kapplop.js)
  // the skipper starts landing and restocks straight away, on this vessel (a deferred call would act on whichever vessel is bound then)
  // (Driftsplan 2 is told at a rorbu too: a rorbu is often the plan's home, and a call it was not told of made the day again at once,
  // out again every quarter of an hour all night (GUI review F2, 05.11.2026))
  if (wasOps){ plan2Landed(pid, opsK); if (typeof refreshAll === 'function') setTimeout(refreshAll, 0); }
}
// What the boat makes of the fish where it is, besides the fish itself: effort (people, jigs, machines, the team), weather and
// sea, cold, hands busy on deck, and your own share while you play the jig game. fish() uses it, and so does the heat map's «Her nå» line.
function catchFactors(H, W, hs){
  // fishing feels the boat's motions (03c-stability.js): the wave height given, scaled by how she moves here
  const hw = hs * motionHere(H).f, wpen = Math.max(0.15, 1 - Math.max(0, hw - BOAT.risk[0] * 0.5) * 0.4 / (BOAT.risk[0] / 1.0) - Math.max(0, W - 8) * 0.03), jq = jigQ(), eff = fishEffort() * jq;   // worn pilk and hooks fish worse (10b-gearcare.js)
  // halibut is fished by hand on heavy gear: jigging machines do not help
  // the hands busy on deck are not at the rail: fishEffort counts only those at the Fiske station
  const keff = workTeam('fiske', 'juksa', 'fishing').sum * jq;
  // playing the jig game, your own share comes through your bites (ui/10-rod-acts.js) and is left out here
  const jig = !!(typeof window !== 'undefined' && window.jigActive), share = jig ? jigMeShare() : 0, cold = coldPen(H, hs), deck = 1;
  return {eff, keff, wpen, cold, deck, jig, jq, pen:(1 - cold) * deck * (1 - share)};
}
// The share of the stock left where the boat stands, for a species (1 = untouched): S.stock, what the players have fished down (and the
// other players' takes, wshTake), not the fleet's baseline (baseAt), which is the sea as it is; a species with a layer of its own
// (the Greenland halibut, the snow crab) or a shellfish has only that. For the trip's line (Ø8b S2): density() already holds it.
function stockDev(p, sp){
  const s = sp && SPECIES[sp]; if (s && (s.stk || s.shell)) return Math.max(0.05, stockAt(p, sp));
  if (!S.stock) return 1; let v = 0; for (const [k, w] of stockW(p)) v += stkGet(S.stock, k) * w; return Math.max(0.05, v);
}
// the trip's sums for the line on the landing note (Ø8b S2, core/04-crew.js tripSum): what the jig took and what the fish stood to
const tripJ = T => T.j || (T.j = {m:0, kg:0, top:0, fe:0, mk:0, hs:0, w:0, p0:0, pS:0, pW:0, pC:0, pJ:0, pL:0});
function fish(H, W, hs){
  const b = S.boat;
  if (b.kast){ snvMinute(H, W, hs); return; }   // a cast of the Danish seine goes on till the net is aboard, a full tub or not (10g-snurrevad.js)
  if (b.slep){ trwMinute(H, W, hs); return; }   // and a tow of the trawl till the bag is emptied (10f-trawl.js)
  // working the deck instead of fishing: until the tub is empty, then fish on (or leave the grounds)
  if (b.deckStop){
    if (deckPending() > 0.5 && deckHands() > 0){ if (b.fishUntil != null && !b.deckEnd) b.fishUntil += 1; return; }
    b.deckStop = false; if (b.deckEnd){ const why = b.deckEnd; b.deckEnd = null; endFishing(why); return; }
    log('Ferdig på dekk. Fisker videre.', 'Deck work done. Fishing on.'); if (hooks.onDeck && vSeen()) hooks.onDeck('go');
  }
  const tot = holdLoad(), done = !b.gop && b.fishUntil != null && S.t >= b.fishUntil, full = !b.gop && tot >= capHold() - 0.01;
  if (done || full){
    // alone, nobody can gut on the way: see to the catch before leaving the grounds
    if (S.settings.deckFirst !== false && handsAboard() < 2 && deckPending() > 0.5){ b.deckStop = true; b.deckEnd = full ? 'full' : 'done'; log('Tar unna fangsten før vi går videre.', 'Seeing to the catch before we move on.'); return; }
    endFishing(full ? 'full' : 'done'); return;
  }
  // (a set brings no fish aboard, so a full tub does not stop it: before, the gear stood at 0 of n until all was gutted, tilbakemelding #1047)
  if (deckPending() >= tubCap() && !(b.gop && b.gop.op === 'set')){ b.deckStop = true; log('Bløggekaret er fullt. Stopper fisket for å sløye og ise.', 'The bleeding tub is full. Stopping to gut and ice.'); crewSay(null, 'tubFull'); if (hooks.onDeck && vSeen()) hooks.onDeck('stop'); return; }
  // setting or hauling passive gear takes the place of jigging
  if (b.gop){ gearOpMinute(H, W, hs); return; }
  // (a plan with gear and no jigging waits by the gear, jig or none: before 09.12.2026 the check below came first, and on a boat with no jig
  // the wait ended at once with «Du har ingen juksa», and she hauled before the soak was up; the independent check of the jig besides the gear)
  if (S.plan && S.plan.noJig) return;
  // no jig line, no reels (the jig lost in rough sea, #60): nothing can bite, so fishing ends with the reason told instead of going on for nothing
  if (!b.gear && !(S.equip && S.equip.jukse > 0) && !(S.target === 'kveite' && b.kgear) && !(typeof tutOn === 'function' && tutOn())){ endFishing('gear'); if (typeof toast === 'function') toast(S.lang === 'no' ? 'Du har ingen juksa. Kjøp ny håndjuksa i utstyrsbutikken.' : 'You have no jig. Buy a new hand jig in the gear shop.'); return; }
  if (!vesselJigs()) return;   // an ocean vessel does not jig: she waits by her gear
  // jigging is always possible while the boat lies still, also with line, nets or pots in the sea (Jonas 09.10.2026): the dead time between
  // setting and hauling is spent on the jig. No room is kept in the hold for the gear in the sea (Jonas 27.11.2026: «Man burde kunne fylle
  // båten med juksa mens redskapet står i havet»): a hold that fills during the haul stops it, and the rest is hauled after the landing
  // (gearOpMinute and gopAbort in 10-gear.js)
  // where the rules stop the boat (03e-rules.js: the fjord lines by length, the baseline zones of J-187-2026 § 32, closed areas): it waits
  { const rq = {p:b.pos, len:BOAT.len, gear:'juksa', sp:S.target === 'kveite' ? 'kveite' : null, hand:!(S.equip && S.equip.jukse > 0)}, rb = (S.ruAt && S.ruAt.t > S.t - 10 && dist(S.ruAt.p, b.pos) < 0.05) ? S.ruAt.m : ruBlockMsg(rq);
    S.ruAt = {t:S.t, p:{x:b.pos.x, y:b.pos.y}, m:rb};
    if (rb){ if ((S.fjordWarn || -1e9) < S.t - 720){ S.fjordWarn = S.t; log(rb + ' Båten venter.', rb + ' The boat waits.'); } return; } }
  const {eff, keff, wpen, pen, jig, cold, jq} = catchFactors(H, W, hs);
  if (!S.fsess || dist(S.fsess, b.pos) > 0.3) S.fsess = {x:b.pos.x, y:b.pos.y, t0:S.t, kg:0};
  let got = 0; S.fcod = 0;   // (the minute's cod, for the bycatch share below)
  if (jig && meAboard()) S.deckMe = (S.deckMe || 0) + 1;   // jigging by hand counts as your own work on deck
  let room = capHold() - tot, dsum = 0, tsum = 0, gotTop = 0, gotFree = 0, m0 = 0, mS = 0, mL = 0;
  const dv0 = stockDev(b.pos), Eu = S.target === 'kveite' && b.kgear ? keff : eff;   // (the common stock's share is the same for every species: once a minute)
  S.facc = S.facc || {}; S.fnext = S.fnext || {};
  jigWear();   // the mounted set of pilk and hooks wears a little each minute of fishing (10b-gearcare.js)
  for (const sp of SP){
    const dn = density(sp, b.pos, H), tb = tutBonus(sp, b.pos); dsum += dn; tsum += tb;
    // the first trip: how much of the fish stood there of itself, for the landing note's «what fishing gives here» (Onboarding 2, O4)
    if (S.tut && S.tut.v === 2){ const F = S.tut.fk || (S.tut.fk = {d:0, t:0, m:0, top:0}); F.d += dn; F.t += tb; }
    const E = Eu, lk = luck(sp), tf = targetF(sp, H) * (jigHigh() ? jigHighF(sp, b.pos, H) : 1) /* (AR2: the jig fished high) */ * (jigMak() ? jigMakF(sp, b.pos, H) : 1) /* (MK1: the mackerel harp) */, jf = SPECIES[sp].jig != null ? SPECIES[sp].jig : 1, bf = biteF(sp, b.pos, H);
    S.facc[sp] = (S.facc[sp] || 0) + 30 * E * dn * lk * tf * jf * bf * wpen * pen * (0.5 + Math.random()) / 60;   // jig: what the jig takes of a species (the Greenland halibut next to none)
    // the trip's line (Ø8b S2): the minute's fish without the weather and the luck (mS), with the luck (mL), and as it stood before
    // the fishing down here (m0: the stock's share taken out of the stock's own part of density, not the first trip's patch)
    if (dn > 0){ const base = 30 * E * dn * tf * jf * bf / 60, dv = SPECIES[sp].stk || SPECIES[sp].shell ? stockDev(b.pos, sp) : dv0; mS += base; mL += base * lk; m0 += base * ((dn - tb) / dv + tb) / dn; }
    if (!S.fnext[sp]) S.fnext[sp] = sampleFish(sp, b.pos, H);
    while (S.facc[sp] >= S.fnext[sp] && room > 0){
      const w = S.fnext[sp]; S.facc[sp] -= w; S.fnext[sp] = sampleFish(sp, b.pos, H);
      if (letGo(sp, w, b.pos, H)){ S.stats.released = (S.stats.released || 0) + 1; if (sp === 'kveite' && w >= SPECIES.kveite.minKg && (S.kvRel || -1e9) < S.t - 720){ S.kvRel = S.t; log('Slapp en kveite på ' + fmt(w, 0) + ' kg' + (kveiteClosed(H) ? ' (fredningstid).' : ' (over 200 cm).'), 'Released a ' + fmt(w, 0) + ' kg halibut' + (kveiteClosed(H) ? ' (closed season).' : ' (over 200 cm).')); } continue; }
      if (relLive(sp, w, 'juksa', H)){ relNote(sp, w); continue; }   // (#341: alive over the quota, back to the sea and to the stock)
      const rpk = roomPerKg(sp) || 1, kg = Math.min(w, room / rpk); room -= kg * rpk; addCatch(sp, kg, clsOf(sp, w), true, {how:'juksa'}); got += kg; if (sp === 'torsk') S.fcod += kg; if (SPECIES[sp].nostk) gotFree += kg;
      if (typeof window !== 'undefined' && vSeen()){ const cq = window.CATCHQ || (window.CATCHQ = []); if (cq.length < 30) cq.push({sp, kg, t:performance.now()}); }
    }
  }
  // (the target is room in the hold, tutTarget = capHold × TUT_HOLD: the round kg wanted are the room left over the mix's room per kg)
  if (S.tut && S.tut.catch && room > 0 && holdLoad() < tutTarget()){
    const mix = Object.entries(tutMixOf()), rk = mix.reduce((a, [sp, f]) => a + f * (roomPerKg(sp) || 1), 0) / Math.max(1e-9, mix.reduce((a, [, f]) => a + f, 0)) || 1;
    const left = Math.max(1, (b.fishUntil != null ? b.fishUntil : S.t) - S.t - 1), want = Math.max(0, (tutTarget() - holdLoad()) / rk + got) / left;   // the patch's own mix (03-simulation.js)
    for (let k = 0; got < want && room > 0.01 && k < 40; k++){
      let r = Math.random(), sp = mix[0][0]; for (const [s2, pw] of mix){ if (r < pw){ sp = s2; break; } r -= pw; }
      const w = sampleFish(sp, b.pos, H); if (letGo(sp, w, b.pos, H)) continue;
      const rpk = roomPerKg(sp) || 1, kg = Math.min(w, room / rpk); room -= kg * rpk; addCatch(sp, kg, clsOf(sp, w), true, {how:'juksa'}); got += kg; gotTop += kg;
      if (typeof window !== 'undefined' && vSeen()){ const cq = window.CATCHQ || (window.CATCHQ = []); if (cq.length < 30) cq.push({sp, kg, t:performance.now()}); }
    }
    // want: this minute's share of what was left before it (the room before this minute's own catch), so the top-up adds
    // only what the jig fell short of, and the last minute fills the rest (Ø8b S0; before, the hold was reckoned after the catch, and the
    // last minute came short by what the jig took in it). It aims to be full a minute early: a tub that fills on the last minute stops the
    // jig without adding to fishUntil, and the time is out when the gutting is done (left is the minutes after this one)
    if (typeof window !== 'undefined') window.TUTTOP = (window.TUTTOP || 0) + gotTop;   // for the tests: how much the guarantee had to add
  }
  // the first trip: the minutes jigged and what the guarantee added, so «what fishing gives here» (tutNormKg, ui/07b-first-trip.js) is per
  // hour actually fished, also when the player stops early, and leaves out the top-up, which is most of a full hold (Ø8b S0)
  // (only counters begun with the trip: a save from the middle of a first trip before this has neither, and tutNormKg counts it as before)
  if (S.tut && S.tut.v === 2 && S.tut.fk && S.tut.fk.m != null){ S.tut.fk.m++; S.tut.fk.top = (S.tut.fk.top || 0) + gotTop; }
  // the trip's line (Ø8b S2, V2 A): the minutes jigged, what the fish stood to (p0) and what each step took of it, in turn: the stock
  // fished down here (pS), the sea and the wind (pW, wpen), the cold (pC), worn pilk and hooks (pJ, jigQ), and what the luck gave (pL).
  // Your own share in the jig game is in none of the steps: your bites come through addCatch and count in kg. The first trip is left out
  // (its line is tutNormKg's, ui/07b-first-trip.js)
  { const T = tripOf(b); if (S.tut && S.tut.catch) T.tut = 1;
    else { const J = tripJ(T), q = Math.max(0.01, jq), ws = wpen * (1 - cold), kv = Eu !== eff; J.m++; J.tl = S.t; J.top += gotTop; J.fe += Eu / q / JIG.hand; J.hs += hs; J.w += W;
      if (kv) J.kv = 1; else J.mk = Math.max(J.mk, (S.equip && S.equip.jukse) || 0);   // the rig the line names: halibut gear by hand, or the jig and the machines
      J.p0 += m0 / q; J.pS += mS / q; J.pW += mS / q * wpen; J.pC += mS / q * ws; J.pJ += mS * ws; J.pL += mL * ws; } }
  // only the stock's own share of the catch is taken from it: not the guide's skrei patch, nor what the guarantee tops up
  // (the mackerel has no local stock: gotFree, MK1)
  takeStock(b.pos, (got - gotTop - gotFree) * (dsum > 0 ? Math.max(0, (dsum - tsum) / dsum) : 1)); S.fsess.kg += got; if (got > 0) (b.tripGear = b.tripGear || {}).juksa = S.t;
  // (MK1) mackerel on a boat with no mackerel quota (13 m and over, or the owner not aboard): confiscated at the landing (J-191-2026 § 23:
  // no bycatch of mackerel unless it goes on the vessel's own quota). Said once a spell, so the player can change place or tackle
  if (gotFree > 0 && !S.fsess.mkTold && makLimit(access()) === 0){ S.fsess.mkTold = 1; const R = makNoAccess();
    log(R[0], R[1]); if (typeof toast === 'function' && vSeen()) toast(S.lang === 'no' ? R[0] : R[1], 8000); }
  // Ø10b: the cod where it may only be a bycatch (the Skagerrak outside the baseline, § 5: 5 % «i de enkelte fangster»). Over the share
  // in this spell on the place (S.fsess, from 20 kg), the game says so once for the spell, with the reason and the paragraph, and asks
  // the player to move; the boat is not stopped (the soft crab's way, sk5). The landing takes what is over (landConf)
  { const fs = S.fsess, k = got > 0 ? bycHere('juksa') : null;
    if (k){ fs.zk = (fs.zk || 0) + got; fs.zc = (fs.zc || 0) + (S.fcod || 0);
      // (Ø10c: the word and the share are the zone's, 03e-rules.js ruBycWarn: the Skagerrak 5 %, the North Sea 15 % once its 3 tonnes are
      // fished; nothing where the cod goes on a cap)
      // (said once a trip: the mark stands on the trip's count for the zone, b.byc[k], which goes when the hold is emptied; again only once
      // the share on a place has been under four fifths of the limit and goes over anew. Before, once a spell, S.fsess, and a spell starts
      // afresh each time she has drifted 300 m: four words in an evening, Discord 12.12.2026)
      const pc = Math.round(fs.zc / fs.zk * 100), R = fs.zk >= 20 ? ruBycWarn(k, pc) : null, c = (b.byc && b.byc[k]) || fs;
      if (R && fs.zc > R.share * fs.zk){ if (!c.zTold){ c.zTold = 1;
        log(R.no, R.en); msg('Regler', R.no + ' (' + R.ref + '; høstingsforskriften § 51)', R.en + ' (' + R.ref + '; høstingsforskriften § 51)');
        if (typeof toast === 'function' && vSeen()) toast(S.lang === 'no' ? R.tNo : R.tEn, 8000); } }
      else if (R && c.zTold && fs.zc < 0.8 * R.share * fs.zk) c.zTold = 0; } }
  // a plan's jig places in turn (06f-plan.js, wp.jc; feedback #57): each hour's catch is weighed against the first hour's here, and when it
  // has fallen to half the crew move on to the next place, taking the hours left with them
  { const pl = S.plan, w = pl && pl.ops && pl.wps[pl.idx - 1], fs = S.fsess;
    if (w && w.jc && w.jc < w.jn && b.fishUntil != null && S.t - (fs.ck || fs.t0) >= 60){
      const r = fs.kg - (fs.ckKg || 0); fs.ck = S.t; fs.ckKg = fs.kg;
      if (fs.r1 == null) fs.r1 = r;
      else if (r < 0.5 * fs.r1){ const nx = pl.wps.slice(pl.idx).find(q => q.jc && q.fish > 0);
        if (nx){ nx.fish = Math.round((nx.fish + Math.max(0, (b.fishUntil - S.t) / 60)) * 10) / 10; log('Fangsten faller. Flytter til neste juksplass.', 'The catch is falling. Moving on to the next jig place.'); endFishing('move'); return; } } } }
  // cod quota: warn once a day when the cod on board already fills what is left
  // (Ø10c: the cod taken south of 62° N is not on this quota, 03d-quota.js sorCodAboard; the North Sea's 3 tonnes say so themselves, once a day)
  const q = quotaState(), codHold = S.hold.filter(x => x.sp === 'torsk').reduce((a, x) => a + x.kg, 0) - sorCodAboard();
  if (bycHere('juksa') === 'nsjo' && sorAcc() !== 'none' && sorLeft('nsjo') <= 0 && (S.sorWarn || -1e9) < S.t - 1440){ S.sorWarn = S.t; log('Taket på 3 tonn torsk i Nordsjøen (maksimalkvoten) er nådd. Torsk kan bare være bifangst nå, høyst 15 % av fangsten.', 'The maximum quota of 3 tonnes of cod in the North Sea is full. Cod may only be a bycatch now, at most 15% of the catch.'); }
  // (steg 150: the quotas' warnings are rmWarn's, core/03l-room.js: at 80 % and when full, for each species with a quota, also while the
  // fresh-fish scheme runs. Before, one line a day for cod alone, and none from 29 June on. Not in the first trip)
  if (!S.tut) for (const w of rmWarn(H)) log(w.t[0], w.t[1]);
}
function endFishing(why){
  const b = S.boat; if (b.slep){ trwHaul('hal'); return; }   // (the trawl is hauled first, 10f-trawl.js)
  if (b.kast) snvAbort('stop'); b.fishUntil = null; b.deckStop = false; b.deckEnd = null;
  // lf: the luck aboard when the mark is made; ui/10l-share.js takes it out when the mark is shared (Ø6 funn 11)
  const fs = S.fsess; if (fs && S.t - fs.t0 >= 15){ { const kgph = Math.round(fs.kg / ((S.t - fs.t0) / 60)); S.marks.push({x:fs.x, y:fs.y, t:S.t, kgph, q:Math.round(kgph / (HEATG.fair.jig * heatRigFactor()) * 100) / 100, lf:luck()}); } if (S.marks.length > 80) S.marks.shift(); } S.fsess = null;
  if (b.gopQuiet){ b.gopQuiet = false; if (why === 'full') log('Lasten er full.', 'The hold is full.'); }
  else if (why === 'full') log('Lasten er full.', 'The hold is full.');
  else if (why === 'move'){}
  else if (why === 'gear') log('Kan ikke fiske uten juksa.', 'Cannot fish without a jig line.');
  else log('Ferdig med fisket. ' + Math.round(holdTotal()) + ' kg om bord.', 'Finished fishing. ' + Math.round(holdTotal()) + ' kg on board.');
  if (why === 'full') planFullHold();
  // a full hold sails past a plan's jig places still ahead (06f-plan.js, wp.jc) on the way to land
  if (why === 'full' && S.plan && S.plan.ops) for (let i = S.plan.idx; i < S.plan.wps.length; i++){ const w = S.plan.wps[i]; if (w.jc && w.fish > 0 && !w.act) w.fish = 0; }
  if (S.plan && S.plan.idx < S.plan.wps.length) b.status = 'sailing';
  else { S.plan = null; b.status = 'idle'; }
}
// the fish is bled as it comes over the rail (a cut and into the bleeding tub, no time lost) and lies in the tub, round and not iced,
// until someone guts and ices it
// Ø10b (11.11.2026): the hold knows what was taken where cod may only be a bycatch (03e-rules.js ruByc: the Skagerrak outside the
// baseline): b.byc = {skag:{kg, cod}}, all the fish taken there this trip and the cod in it, the boat's own (S.boat is a vessel's). It
// starts afresh with an empty hold, so every way the hold is emptied (the landing, a rescue) ends it. The place is asked once in ten
// game minutes and 50 m. how: the gear ('juksa', 'line', 'garn'; your own bites in the jig game come without)
let BYC_AT = null;
function bycHere(how){ const b = S.boat, gear = how || 'juksa';
  if (BYC_AT && BYC_AT.g === gear && BYC_AT.v === S.cur && Math.abs(BYC_AT.t - S.t) < 10 && dist(BYC_AT.p, b.pos) < 0.05) return BYC_AT.k;
  let k = null; try { k = ruByc({p:b.pos, len:BOAT.len, gear}); } catch (e){}
  BYC_AT = {g:gear, v:S.cur, t:S.t, p:{x:b.pos.x, y:b.pos.y}, k}; return k; }
function bycAdd(sp, kg, how){ const b = S.boat; if (!S.hold.length) delete b.byc;
  if (SPECIES[sp].shell || how === 'teine' || how === 'teiner') return; const k = bycHere(how); if (!k) return;
  const c = (b.byc = b.byc || {})[k] = (b.byc || {})[k] || bycNew(); bycPut(c, sp, kg); }
// the cod aboard over the bycatch share of what was taken there: {kg, by:{skag:kg}}, never more than the cod in the hold
function bycConf(){ const b = S.boat, by = {}; let kg = 0, left = S.hold.reduce((a, x) => a + (x.sp === 'torsk' ? x.kg : 0), 0);
  for (const k in (b.byc || {})){ const o = Math.min(left, bycOver(k, b.byc[k])); if (o > 0.01){ by[k] = o; kg += o; left -= o; } }
  return {kg, by}; }
// ---- the catch taken on purpose over the quota (steg 161, V1 of docs/planer/vederlag-tilsiktet.md; Jonas' choices V-A, V-B, V-C 29.11.2026)
// Forskrift om inndraging av fangst (FOR-2010-03-12-390) § 3 gives the 20 % compensation (CONF_PAY, 03l-room.js) only when the catch over
// the quota «ikkje var tilsikta», and does not say how that is decided. The game's rule: a lot is taken on purpose (x.ti) when, as it comes
// aboard, (1) the quota for the species is full: with this catch in the hold, landConf would confiscate some of the species now (the
// fresh-fish allowance and the bycatch rules are in it), and (2) the species is the main one where it is taken: at least TI.share of the
// fish the echo sounder measures there (V-A; what the plain sounder sums as «all fish», 12-heat.js heatSample, and a species it does not
// sum, as the snow crab, against that sum and itself). What the player has picked to see on the sounder plays no part. Gear standing in the
// sea (nets, lines, pots) is read when it is set (V-B, finishSet in 10-gear.js: s.ti, the species that were on purpose then); the jig and
// your own bites are read as they come aboard. The operations plan fishes through the same functions, so the same rule holds there (V-C).
// A marked lot is confiscated without compensation at the landing (sell, confPay in 03l-room.js); a lot without the mark (also every lot from before the
// rule, V-D) gets it as before. Species the sales organisation never confiscates (king crab, the wrasse with its count) are never marked.
const TI = {share:0.5};
// the sounder's «all fish» counts this species (heatSample: cod, haddock, saithe and the Greenland halibut, and every other bottom fish)
const tiInAll = sp => SP.includes(sp) && ([0, 1, 2, 4].includes(HEATI[sp]) || !SPECIES[sp].ocean);
// the species that are at least TI.share of what the sounder measures at p at the hour H (at most two)
function tiMain(p, H){
  const q = denPlace(p); if (!q) return [];
  const T = denTime(H), own = {}; let all = 0;
  for (const sp of SP.concat(SHELL)){ const d = denSp(sp, q, H, T); if (!(d > 0)) continue; own[sp] = d; if (tiInAll(sp)) all += d; }
  const out = []; for (const sp in own){ const den = all + (tiInAll(sp) ? 0 : own[sp]); if (den > 0 && own[sp] / den >= TI.share) out.push(sp); }
  return out;
}
// the quota for sp is full: kg more of it in the hold, and landConf would confiscate some of the species if she landed now
// at (a catch not taken yet: {p, gear}): it is counted in the zone where it would be taken, as bycAdd counts a catch that comes aboard
// (steg 162, the spot check at Kristiansand: inside the baseline east of Lindesnes the cod is free, and the North Sea and the Skagerrak
// count it against their caps, but without the zone a catch not taken yet went on the quota north of 62° N and was said to be on purpose)
function tiFull(sp, kg, H, at){
  const k0 = Math.max(1, kg || 0), lot = {sp, kg:k0, cls:SPECIES[sp].ref, n:1, fresh:100, bled:true, iced:false, hr:Math.floor(H), gut:false, hook:true};
  // (with the hold empty the counts from before are gone, as bycAdd drops them at the next catch: left after a landing in the south they
  // freed the cod of a place in the north, the spot check at Bodø)
  const b = S.boat, byc0 = b.byc, gear = at && (at.gear || 'juksa');
  // (only for a catch not taken yet: a catch coming aboard has its count from bycAdd already, with the old ones dropped)
  if (at && !S.hold.length) delete b.byc;
  if (at && !SPECIES[sp].shell && gear !== 'teine' && gear !== 'teiner'){ let z = null; try { z = ruByc({p:at.p, H, len:BOAT.len, gear}); } catch (e){}
    if (z){ const by = JSON.parse(JSON.stringify(b.byc || {})), c = by[z] = by[z] || bycNew(); bycPut(c, sp, k0); b.byc = by; } }
  S.hold.push(lot); let C = null;
  try { C = landConf(H, quotaState(), access()); } catch (e){ C = null; }
  S.hold.splice(S.hold.indexOf(lot), 1);
  if (byc0 === undefined) delete b.byc; else b.byc = byc0;
  return !!(C && C.confBy[sp] > 0);
}
// the rule for one catch of sp at p: both parts hold. Asked once a game minute for each species and place (50 m), the vessel's own
let TI_AT = null;
function catchIntent(sp, p, H, kg){
  if (!p || !SPECIES[sp]) return false;
  if (!TI_AT || TI_AT.S !== S || TI_AT.v !== S.cur || TI_AT.t !== S.t || dist(TI_AT.p, p) > 0.05) TI_AT = {S, v:S.cur, t:S.t, p:{x:p.x, y:p.y}, main:null, full:{}};
  if (!TI_AT.main) TI_AT.main = tiMain(p, H);
  if (!TI_AT.main.includes(sp)) return false;
  if (!(sp in TI_AT.full)) TI_AT.full[sp] = tiFull(sp, kg, H);
  return TI_AT.full[sp];
}
// the species on purpose where a string is set (V-B): stored on the set, and the haul marks its catch by it
function setIntent(p, H, gear){ TI_AT = null; return tiMain(p, H).filter(sp => tiFull(sp, 1, H, {p, gear})); }
// ---- the warnings, before the fish is taken and as it is (steg 162, V2 of docs/planer/vederlag-tilsiktet.md): the same words everywhere
// the source, and the rule in two sentences (the Kvote app and the Regler app)
const TI_REF = 'FOR-2010-03-12-390 § 3', TI_URL = 'https://lovdata.no/dokument/SF/forskrift/2010-03-12-390';
const TI_RULE = ['Fangst over kvoten inndras ved levering; var den ikke tilsiktet, får du 20 % av verdien i vederlag for å føre den i land (ikke for makrell). Fisker du der arten er minst halvparten av fisken etter at kvoten for den er full, er fangsten tilsiktet og inndras uten vederlag; garn, line og teiner regnes etter hvordan det var da de ble satt.',
  'Catch over the quota is confiscated at the landing; if it was not intended, you get 20% of its value as compensation for landing it (not for mackerel). If you fish where the species is at least half of the fish after its quota is full, the catch is intended and is confiscated without compensation; nets, lines and pots count by how it was when they were set.'];
// what a marked catch is, where the hold list, the quay and the landing note name it
const TI_WHY = ['tilsiktet over kvoten: fisket der arten var minst halvparten av fisken etter at kvoten for den var full', 'intended over the quota: fished where the species was at least half of the fish after its quota was full'];
// the species a catch at p would be taken on purpose now (as setIntent), kept a game minute for the vessel, the place (50 m) and the hold.
// The warning only: not those § 3 leaves out of the compensation (CONF_NOPAY: mackerel, herring, king crab), confiscated without it
// wherever they are taken (tilbakemelding #1636: «Kvoten for makrell er full …» stood over the chart, also with gear that takes none)
let TI_HERE = null;
function tiHere(p, H){
  if (!p) return [];
  const T = TI_HERE;
  if (T && T.S === S && T.v === S.cur && T.t === S.t && T.n === S.hold.length && dist(T.p, p) <= 0.05) return T.sp;
  let sp = [];
  try { sp = tiMain(p, H).filter(x => !CONF_NOPAY.includes(x) && tiFull(x, 1, H, {p, gear:'juksa'})); } catch (e){ sp = []; }
  TI_HERE = {S, v:S.cur, t:S.t, n:S.hold.length, p:{x:p.x, y:p.y}, sp};
  return sp;
}
// the warning for the species sps where she is, [no, en] or null: the species named in words, so it holds without CHIRP too
function tiWarn(sps){
  if (!sps || !sps.length) return null;
  // (in English a name that begins with a place keeps its capital: Greenland halibut, Norway lobster, European lobster)
  const low = (n, k) => k === 'en' && /^(Greenland|Norway|European)\b/.test(n) ? n : n.toLowerCase();
  const nm = k => sps.map(sp => low(SPECIES[sp][k], k)), no = nm('no'), en = nm('en'), two = sps.length > 1;
  const jn = (a, w) => a.length > 1 ? a.slice(0, -1).join(', ') + ' ' + w + ' ' + a[a.length - 1] : a[0], N = jn(no, 'og'), E = jn(en, 'and');
  return [(two ? 'Kvotene for ' + N + ' er fulle' : 'Kvoten for ' + N + ' er full') + ', og det er mest ' + N + ' her: ' + N + ' som tas her, inndras uten vederlag.',
    (two ? 'The quotas for ' + E + ' are full' : 'The quota for ' + E + ' is full') + ', and this is mostly ' + E + ': ' + E + ' taken here is confiscated without compensation.'];
}
// the jig and your own bites: said once a fishing spell, when the first catch taken on purpose comes aboard (the field and the deck said it before)
function tiTold(sp){
  const fs = S.fsess; if (!fs) return; fs.tiTold = fs.tiTold || [];
  if (fs.tiTold.includes(sp)) return; fs.tiTold.push(sp);
  const w = tiWarn([sp]); log(w[0], w[1]);
  if (typeof toast === 'function' && vSeen()) toast(S.lang === 'no' ? w[0] : w[1], 8000);
}
// is this catch on purpose: opt.ti when the caller knows; gear hauled reads what its set stored; the jig and your own bites the place now
function catchTi(sp, kg, opt){
  if (opt && opt.ti != null) return !!opt.ti;
  const how = opt && opt.how;
  if (how && how !== 'juksa'){ const g = S.boat.gop, s = g && g.op === 'haul' && (S.sets || []).find(x => x.id === g.sid); return !!(s && s.ti && s.ti.includes(sp)); }
  // (a rule that cannot be read here, a map block not loaded, never stops the catch: the lot is then not on purpose)
  try { return catchIntent(sp, S.boat.pos, S.t / 60, kg); } catch (e){ return false; }
}
function addCatch(sp, kg, cls, hook, opt){
  if (cls == null) cls = SPECIES[sp].ref;
  // the jig's catch for the trip's line (Ø8b S2): fish()'s, and your own bites in the jig game (ui/10-rod-acts.js, no opt) only in a minute
  // fish() counted (J.tl), so bites while the boat waits on the deck or a rule add no kilos to hours not counted; not the gear's
  if (hook !== false){ const how = opt && opt.how; if (how === 'juksa') tripJ(tripOf(S.boat)).kg += kg; else if (!how){ const J = tripJ(tripOf(S.boat)); if (J.tl != null && J.tl >= S.t - 1) J.kg += kg; } }
  bycAdd(sp, kg, opt && opt.how);   // where cod is only a bycatch: the catch taken there, with its cod (Ø10b)
  // taken on purpose over the quota (V1, catchTi above): asked after bycAdd, so the Skagerrak's bycatch share counts this catch
  const ti = catchTi(sp, kg, opt);
  // (steg 162: the jig says it as it is taken, and an operations plan says it in its word once a day, V-C; gear in the sea said it when it was set)
  if (ti){ const how = opt && opt.how; if (!how || how === 'juksa') tiTold(sp); plan2TiSay([sp]); }
  festCatch(sp, kg);   // the skrei festival's biggest cod (09c-seasons.js)
  achCatch(sp, cls);   // «Storfisken» (09f-merker.js)
  recCatch(sp, kg, opt && opt.how);   // the personal records (09b-records.js)
  // (another boat in the company: the card has her name, Discord 12.12.2026; and her fish go into no 3D queue above: vSeen)
  if (typeof catchFeed === 'function') catchFeed(sp, kg, VTAG && S.cur !== VFOL ? S.boatName || S.cur : null);   // the card over the sea as it comes aboard (ui/05j-catchfeed.js, U4)
  const trip = tripOf();
  if (!S.hold.length) delete trip.settled;
  trip.caught = true;
  if (trip.settled) trip.settled.added += kg;
  for (const c of crewAboard(null, true)) c.trip = 1;   // aboard for this catch: a share of it at the landing, or when let go before it (crewSettle)
  // (into chilled sea water the catch is chilled as it comes aboard: an RSW hold)
  // (whole: a species landed whole, never gutted; gut stands for «needs no gutting». H3b: opt.tank, the snow crab into the tanks alive;
  // opt.rund, dead snow crab frozen round for meal, not split)
  const tank = !!(opt && opt.tank), rund = !!(opt && opt.rund);
  const bled = true, iced = holdRSW() && !SPECIES[sp].live && !tank, gut = !!SPECIES[sp].whole || rund, hr = Math.floor(S.t / 60), start = opt && opt.fresh != null ? opt.fresh : 100; hook = hook !== false;
  let x = S.hold.find(h => h.sp === sp && h.cls === cls && h.bled === bled && h.iced === iced && !h.frozen && h.hr === hr && !!h.gut === gut && h.hook === hook && !!h.tank === tank && !!h.rund === rund && !!h.ti === ti);
  if (!x){ x = {sp, cls, kg:0, n:0, bled, iced, hr, fresh:start, gut, hook}; if (tank) x.tank = true; if (rund) x.rund = true; if (ti) x.ti = 1; S.hold.push(x); }
  x.n = (x.n || 0) + 1;
  x.fresh = (x.fresh * x.kg + start * kg) / (x.kg + kg); x.kg += kg;
  return x;
}
// ---- work on deck: gutting and icing take hands and time ----
// About 300 kg an hour per person to gut, wash and sort, and 800 to ice down (guesses: no good source for hand gutting was found).
// Alone you cannot gut while you steer or fish: fishing stops when the bleeding tub is full, or when you ask, and by default the catch
// is seen to before you leave the grounds. With two or more, one steers or fishes while the others work the deck.
const DECK = {gut:5, ice:800 / 60};
// the gutting pace a person at the table has on this boat: DECK.gut times the knives' tier (OPP1, core/02-species-gear.js knifeX; the
// gutting machine and the ocean fleet's factories go at their own pace)
const gutPace = () => DECK.gut * knifeX();
// the hold (VESSELS hold.kind): a freezer hold freezes what the crew put down, at the icing's pace and with no ice (plate freezers);
// chilled sea water (RSW) chills the catch as it comes aboard
const holdFreezes = () => !!(BOAT.hold && BOAT.hold.kind === 'frys');
const holdRSW = () => !!(BOAT.hold && BOAT.hold.kind === 'rsw');
const iceReady = () => catchIce() && (holdFreezes() || S.boat.ice > 0.5);
const tubCap = () => BOAT.tubCap || 150;
const handsAboard = () => (meAboard() ? 1 : 0) + crewAboard().length + (lagOf() ? lagN() : 0);   // (an ocean vessel's teams, 04-crew.js)
// the hands the gear can count on: those awake, and those in a bunk at sea, who get up the minute it is set or hauled (04-crew.js
// bunkMinute; Mannskapsstyring S3, the kontroll 09.12.2026: one asleep in a bunk made the nets «two aboard» short, and the haul stopped)
const gearHands = () => handsAboard() + (typeof bunkN === 'function' ? bunkN() : 0);
// the hands at the gutting and icing stations (core/13-work.js): under way one steers, fishing they follow their chains
function deckHands(){ return workAssign().filter(p => p.st === 'sloy' || p.st === 'is').length; }
// what is still to be done: gutting (when the catch is gutted on board) and icing (when there is ice)
// live crab is kept wet in tubs: it is neither gutted nor iced
function deckPending(){ const cg = catchGut(), icing = iceReady(); return S.hold.reduce((a, x) => a + (!liveLot(x) && ((cg && !x.gut && !x.iced) || (icing && !x.iced)) ? x.kg : 0), 0); }
function deckEta(hands){
  const cg = catchGut(), icing = iceReady(), e = hands ? workTeam(['sloy', 'is'], 'sloy').sum : 0; if (!e) return Infinity;
  const gp = gutPace(); let m = 0; for (const x of S.hold){ if (liveLot(x)) continue; if (cg && !x.gut && !x.iced) m += x.kg / gp; if (icing && !x.iced) m += x.kg / DECK.ice; } return m / e;
}
// move kg of a hold entry into the entry with the new state (gutted, iced), keeping its freshness
// (a lot taken on purpose over the quota, x.ti, stays apart from one that was not: steg 161)
function moveKg(x, kg, patch){
  if (kg <= 0.001) return; const y0 = {...x, ...patch}, n = (x.n || 0) * kg / x.kg;
  let y = S.hold.find(h => h !== x && h.sp === y0.sp && h.cls === y0.cls && h.bled === y0.bled && h.iced === y0.iced && !!h.frozen === !!y0.frozen && h.hr === y0.hr && !!h.gut === !!y0.gut && h.hook === y0.hook && !!h.ti === !!y0.ti);
  if (!y){ y = {...y0, kg:0, n:0}; S.hold.push(y); }
  y.fresh = (y.fresh * y.kg + x.fresh * kg) / (y.kg + kg); y.kg += kg; y.n = (y.n || 0) + n; x.kg -= kg; x.n = (x.n || 0) - n;
  if (x.kg < 0.01) S.hold.splice(S.hold.indexOf(x), 1);
}
// the ice machine (BOAT.iceMaker, kg a day; schema v2, the yard's UPGS.ice) fills the ice room at sea
function iceMinute(){ const b = S.boat; if (!BOAT.iceMaker || b.status === 'port' || (b.ice || 0) >= BOAT.iceCap) return; b.ice = Math.min(BOAT.iceCap, (b.ice || 0) + BOAT.iceMaker / 1440); }
// «Tom for is» (Ø8b M5 A, Jonas 06.11.2026, docs/systemer/folk-om-bord.md 5.19b): once when the ice runs out, then once a day while it
// stays out (before: every two hours, 12–15 like lines in three days in spilltest 4). The spell is S.lastIceWarn, a vessel's own (VKEYS):
// the last line's time, -1e9 when the ice is not out. It ends when the deck has iced what it can and a real stock is left (ICE_BACK of
// the ice room: the mottak's ice, or the ice machine catching up), not on the machine's trickle, which the next minute's catch takes;
// an old game in the middle of a spell (the line within two hours) goes on from it
const ICE_BACK = 0.05;
function iceOut(out){
  if (!out){ S.lastIceWarn = -1e9; return; }
  if (S.t - (S.lastIceWarn ?? -1e9) < 1440) return;
  log('Tom for is. Fangsten ises ikke.', 'Out of ice. The catch is not being iced.'); S.lastIceWarn = S.t;
}
// a minute of deck work: gut first, then ice down what is gutted (or, when landing round, what is bled)
function deckMinute(){
  const b = S.boat, cg = catchGut(b); if (!S.hold.length) return;
  const G = workTeam('sloy', 'sloy'), I = workTeam('is', 'is'); if (!G.n && !I.n) return;
  // the gutting machine (BOAT.gutMachine, kg an hour; schema v2) adds its throughput while someone feeds it; it ices nothing
  // (the knives' tier speeds the hands, not the machine: its kg an hour are counted in the hands' pace, gutPace)
  const gp = gutPace(); let pm = G.sum + (G.n && BOAT.gutMachine ? BOAT.gutMachine / 60 / gp : 0), worked = 0;
  if (cg) for (const x of S.hold.filter(x => !x.gut && !x.iced && !liveLot(x))){ if (pm <= 0.001) break; const kg = Math.min(x.kg, pm * gp); moveKg(x, kg, {gut:true}); pm -= kg / gp; worked += kg; }
  pm = Math.min(pm, G.sum) + I.sum;   // the gutters ice what they have gutted once the gutting is done
  const fz = holdFreezes();
  // the plate freezers (BOAT.freezeT, kg of product a day; H2b of docs/planer/havsteget-h2-autoline.md, 05.11.2026): the crew packs the
  // frames at their pace, but no more goes in than the freezers take in a minute; the rest waits in the bleeding tub, and the haul slows
  // (haulSlow). They run on the generators: with the tanks dry nothing is frozen
  let fzLeft = fz && BOAT.freezeT ? (b.fuel > 0 ? BOAT.freezeT / 1440 : 0) : Infinity;
  if (catchIce()) for (const x of S.hold.filter(x => !x.iced && (x.gut || !cg) && !liveLot(x))){
    if (pm <= 0.001 || fzLeft <= 1e-6) break; const ux = x.gut && !x.rund ? SPECIES[x.sp].uh || 1 : 1;
    const kg = Math.min(x.kg, pm * DECK.ice, fz ? fzLeft * ux : b.ice * ux / iceRate());
    if (kg <= 0.01){ if (!fz) iceOut(true); break; }
    if (fz){ moveKg(x, kg, {iced:true, frozen:true}); fzLeft -= kg / ux; } else { moveKg(x, kg, {iced:true}); const ik = Math.min(b.ice, kg / ux * iceRate()); b.ice -= ik; tripOf(b).iceKg += ik; }
    pm -= kg / DECK.ice; worked += kg;
  }
  if (catchIce() && !fz && (b.ice || 0) >= Math.max(1, ICE_BACK * (BOAT.iceCap || 0))) iceOut(false);
  // your own minutes on deck; when the deck was last worked (the crew's break: a deck to scrub, 13-work.js idleEnv); now and then a mistake (14-crewlife.js crewSlip)
  if (worked > 0 && (G.me || I.me)) S.deckMe = (S.deckMe || 0) + 1;
  if (worked > 0){ b.deckT = S.t; if (typeof crewSlip === 'function') crewSlip(G.crew.concat(I.crew).filter(c => !c.anon)); }
}
// ---------- lying to in a storm (H1b R8, 05.11.2026) ----------
// Jonas 05.11.2026: «Mange av de større havfiskebåtene er laget for å kunne være ute i orkan. Nå vet ikke jeg hva det verste været som
// kan bli i spillet er, så du får ta en vurdering». The worst the game's weather makes on the ocean grounds (ten years every 3 h,
// 05.11.2026): 35 m/s and 12.4 m at Vikingbanken and Shetland, 29–31 m/s by Bjørnøya and off Lofoten, about 25 m/s by Iceland and in
// the Barents Sea; at Vikingbanken 35 h a year over 24 m/s. So:
//  - an ocean vessel (cls 'hav', 38–75 m) on her own trip works to her own limits, the wind at BOAT.risk[2] and the sea halfway between
//    BOAT.risk[0] and [1] (24–26 m/s and 6,5–8,5 m: at Vikingbanken each about 35 h a year, where the sea over risk[0] alone is 130 h),
//    not to the coast's setting (autoW, 6–20 m/s); over them she lies to where she is and does not run for a quay
//  - any boat whose nearest quay is more than RIDE.h hours away does the same, rather than run hundreds of nm in the gale (from North
//    Iceland to Fosnavåg 675 nm, 68 h)
// Lying to she keeps her head to the sea at steerage way: she holds her place (no drift), burns the fuel of RIDE.kn knots, the sea's
// danger is a step lower (risk), and she goes on with her route when it has been under the limits (the wind RIDE.ease m/s under)
// for RIDE.calm minutes. A trip on the operations plan keeps the plan's own limits and shelter (06h-plan2-engine.js).
const RIDE = {h:8, kn:4, calm:60, ease:2};
const oceanBoat = () => BOAT.cls === 'hav';
// The coast's boats (17.11.2026; Jonas: «Fjern også denne funksjonen. Vinden er ikke så farlig. Vi må bare sørge for at vi har et
// sikkerhetssystem som prøver å berge spillerne, men det kan ikke være for konservativt heller»): no wind limit and no setting; she
// turns for shelter by herself, always, when the sea where she is comes to her danger limit (BOAT.risk[1], the red of the route's sea,
// a little under it as the plan's limit: SEA_SAFE). The old setting (autoOn, autoW) is no longer read on the coast
const SEA_SAFE = 0.95;
const windLim = () => oceanBoat() ? BOAT.risk[2] : Infinity;
const seaLim = () => oceanBoat() ? (BOAT.risk[0] + BOAT.risk[1]) / 2 : BOAT.risk[1] * SEA_SAFE;
function quayFar(b){
  let d = Infinity; for (const q of PORTS){ if (q.rorbu) continue; const k = dist(q.p, b.pos); if (k < d) d = k; }
  return d / NM / Math.max(4, (S.plan && S.plan.speed) || BOAT.vcruise || 6) > RIDE.h;
}
function lieTo(W, hs){
  const b = S.boat; if (b.gop) gopAbort('return');
  b.hove = {plan:S.plan, since:S.t, calm:0}; S.plan = null; b.status = 'idle'; b.v = 0; b.fishUntil = null;
  const why = W > windLim() ? ['Vinden er ' + W.toFixed(0) + ' m/s', 'The wind is ' + W.toFixed(0) + ' m/s'] : ['Sjøen er ' + hs.toFixed(1).replace('.', ',') + ' m', 'The sea is ' + hs.toFixed(1) + ' m'];
  log(why[0] + '. ' + (oceanBoat() ? 'Skipet' : 'Båten') + ' legger seg bi med baugen mot sjøen og venter til det løyer' + (oceanBoat() ? '.' : ', for det er langt til nærmeste kai.'),
    why[1] + '. ' + (oceanBoat() ? 'The ship' : 'The boat') + ' lies to, head to the sea, and waits for it to ease' + (oceanBoat() ? '.' : ', for the nearest quay is far off.'));
}
function lieToStep(W, hs){
  const b = S.boat, h = b.hove;
  fuelUse(b, fuelLph(Math.min(RIDE.kn, BOAT.vcruise || RIDE.kn), W) / 60); b.v = 0;
  if (b.fuel <= 0){ b.hove = null; b.status = 'adrift'; log('Tom for drivstoff. Båten driver.', 'Out of fuel. The boat is adrift.'); return; }
  h.calm = W <= windLim() - RIDE.ease && hs <= seaLim() ? h.calm + 1 : 0;
  if (h.calm < RIDE.calm) return;
  b.hove = null; const hrs = Math.round((S.t - h.since) / 60);
  if (h.plan && h.plan.idx < h.plan.wps.length){ S.plan = h.plan; b.status = 'sailing'; log('Det har løyet etter ' + hrs + ' timer. Fortsetter ruta.', 'It has eased after ' + hrs + ' hours. Going on with the route.'); }
  else log('Det har løyet etter ' + hrs + ' timer.', 'It has eased after ' + hrs + ' hours.');
}
function risk(W, hs){
  if (typeof mobRisk === 'function') mobRisk(W, hs);   // man overboard: the risk on deck and the event (Ø11.6, 14b-sikkerhet.js)
  const b = S.boat; if (b.status === 'port' || (S.tut && S.tut.catch)) return;
  const over = svcOverdue();
  if (over > 0 && b.status === 'sailing' && Math.random() < over * 0.02 / 60 && b.status !== 'engine'){ b.prev = b.status; b.status = 'engine'; b.engineUntil = S.t + 30 + Math.floor(Math.random() * 60); log('Motorstopp. Motoren trenger service.', 'Engine stopped. The engine needs a service.'); return; }
  // lying to, head to the sea, takes a step off (lieTo). On the coast the sea alone: the wind over a flat sea stopped the engine «i grov
  // sjø» and shipped water (Discord 08.12.2026; windLim has no wind limit there either)
  const lvl = Math.max(0, (oceanBoat() ? riskLevel(W, hs) : riskLevel(0, hs)) - (b.hove ? 1 : 0)); if (!lvl) return;
  if (Math.random() >= [0, 0.05, 0.2][lvl] / 60) return;
  const r = Math.random();
  if (r < 0.4){
    const tot = holdTotal();
    if (tot > 5){
      const frac = 0.15 + Math.random() * 0.2;
      S.hold.forEach(x => x.kg *= (1 - frac)); S.hold = S.hold.filter(x => x.kg > 0.05); bycLost(frac);
      log('Tok inn sjø over ripa. Mistet ' + Math.round(tot * frac) + ' kg fisk.', 'Shipped water over the gunwale. Lost ' + Math.round(tot * frac) + ' kg of fish.'); loreWater();
    } else log('Tok inn sjø, men fikk lenset.', 'Shipped water, but bailed it out.');
  } else if (r < 0.65){
    if (b.status !== 'engine' && b.status !== 'adrift'){
      b.prev = b.status; b.status = 'engine'; b.engineUntil = S.t + 20 + Math.floor(Math.random() * 40);
      log('Motorstopp i grov sjø.', 'Engine failure in rough seas.');
    }
  } else if (r < 0.85){
    log('Kraftig rulling, men ingen skade.', 'Heavy rolling, but no damage.');   // the jig is never lost at sea (Jonas 11.10.2026)
  } else {
    // the distress call needs the sea over what she takes: the coast's boats have no wind limit (windLim), and the wind alone called the
    // rescue boat at random, with the catch lost and the fee, again and again (tilbakemelding #388)
    if (lvl === 2 && (oceanBoat() || hs >= BOAT.risk[1])){ const sea = hs >= BOAT.risk[1];
      log((sea ? 'Sjøen er ' + hs.toFixed(1).replace('.', ',') + ' m' : 'Vinden er ' + W.toFixed(0) + ' m/s') + ', mer enn båten tåler. Mannskapet sendte nødanrop.', (sea ? 'The sea is ' + hs.toFixed(1) + ' m' : 'The wind is ' + W.toFixed(0) + ' m/s') + ', more than the boat can take. The crew sent a distress call.'); rescue(false); }
    else log('Kraftig rulling, men ingen skade.', 'Heavy rolling, but no damage.');
  }
}
// after a tow (towDone): a damaged hull is mended where she was towed (the nearest yard), the insurance and the first free repair
// counted (Fysikk 3, 16c-hull.js hullOrder); scratches alone wait for the player
function hullRepair(){ const b = S.boat; if (typeof hullOrder === 'function'){ hullOld(b); if (hullBad(b) && b.status === 'port') hullOrder(true); return; } if (!b.damage) return; b.damage = 0; const full = Math.round(VESSELS[b.type].price * 0.035), first = freeFirst('rep'), cost = first ? 0 : full; book('verft', -cost, 'Reparasjon av skroget', 'Hull repair'); queueJob({kind:'repair', h:8, no:'Reparasjon av skroget', en:'Hull repair'});
  if (first) msg('Verkstedet', 'Skroget har fått skader etter grunnstøtingen. Den første reparasjonen tar vi gratis, den tar 8 timer. Neste gang koster den ' + full + ' kr. Følg dybdene i kartet og hold avstand til skjær og grunner.', 'The hull was damaged when you ran aground. The first repair is on us; it takes 8 hours. Next time it costs NOK ' + full + '. Watch the depths on the chart and keep clear of rocks and shoals.');
  else msg('Verkstedet', 'Skroget har fått skader etter grunnstøtingen. Reparasjonen koster ' + cost + ' kr og tar 8 timer.', 'The hull was damaged when you ran aground. The repair costs NOK ' + cost + ' and takes 8 hours.'); }
function svcOverdue(){ const b = S.boat; return Math.max(0, ((b.engH || 0) - (b.svcAt || 0)) / BOAT.svcH - 1); }
// ---------- the rescue boat (plan E3, 05.10.2026) ----------
// It is called out from the nearest rescue station (the nearest harbour beyond 60 km of one), musters in TOW.muster minutes, comes at 25
// knots by the fairway, makes fast and tows you at 6 knots to the nearest harbour. The catch is kept with a tow and lost in a distress
// call; the cost is paid at the call. The ways are found by leiaRoute while the crew musters (TOWBUSY); a straight line when none is
// found. towPose gives where the rescue boat and your boat are between the minutes for the 3D (tools/boats/redning.py) and livePose.
// left(t): how far and how long the tow has left by its way, for the cards ('' till the way is found).
const TOW = {come:25, tow:6, muster:10, hook:5, line:0.06, left:t => { if (!t.P2) return ['', ''];
  const n = Math.max(0, towR(t, 'P2').len - (t.s || 0)) / NM, q = Math.round(n / TOW.tow * 60), w = (q >= 60 ? Math.floor(q / 60) + ' t ' : '') + q % 60 + ' min', nm = fmtC(n, n < 10 ? 1 : 0);
  return [(t.s ? ' Igjen: ' : ' Slepet er ') + nm + ' nautiske mil langs sjøveien, rundt ' + w + ' i ' + TOW.tow + ' knop.', (t.s ? ' Still to go: ' : ' The tow is ') + nm + ' nautical miles by sea, about ' + w.replace(' t ', ' h ') + ' at ' + TOW.tow + ' knots.']; }};
// The rescue stations along the whole coast (Jonas 07.10.2026: «stasjonert på strategiske plasser langs hele kysten slik at redningen
// alltid er relativt nær»): the towns of Redningsselskapet's stations from Hvaler to Kirkenes, about 50–100 km apart along the coast
// (redningsselskapet.no, Stasjoner; the list is the towns, not each station's boats, and to be checked against it). A station sails
// from the game's harbour nearest its town (within 35 km) and goes by that harbour's name; one without a harbour near (the inner
// Oslofjord has no fish plant) is left out, and two by the same harbour are one. Finnsnes and Gryllefjord are Senja's own harbours.
const RSTATIONS = [['Hvaler', 59.06, 11.02], ['Horten', 59.42, 10.48], ['Stavern', 59.00, 10.04], ['Kragerø', 58.87, 9.41], ['Arendal', 58.46, 8.77],
  ['Kristiansand', 58.15, 8.00], ['Farsund', 58.10, 6.80], ['Egersund', 58.45, 5.99], ['Tananger', 58.94, 5.58], ['Skudeneshavn', 59.15, 5.26],
  ['Haugesund', 59.41, 5.27], ['Bømlo', 59.78, 5.20], ['Bergen', 60.39, 5.32], ['Fedje', 60.78, 4.72], ['Florø', 61.60, 5.03], ['Måløy', 61.93, 5.11],
  ['Ålesund', 62.47, 6.15], ['Bud', 62.91, 6.91], ['Kristiansund', 63.11, 7.73], ['Frøya', 63.73, 8.83], ['Rørvik', 64.86, 11.24], ['Brønnøysund', 65.47, 12.21],
  ['Sandnessjøen', 66.02, 12.63], ['Ørnes', 66.87, 13.70], ['Bodø', 67.28, 14.40], ['Værøy', 67.67, 12.69], ['Ballstad', 68.07, 13.54], ['Svolvær', 68.23, 14.57],
  ['Andenes', 69.32, 16.12], ['Harstad', 68.80, 16.54], ['Finnsnes', 'finnsnes'], ['Gryllefjord', 'gryllefjord'], ['Tromsø', 69.65, 18.96],
  ['Skjervøy', 70.03, 20.97], ['Øksfjord', 70.24, 22.35], ['Hammerfest', 70.66, 23.68], ['Havøysund', 70.99, 24.66], ['Honningsvåg', 70.98, 25.97],
  ['Mehamn', 71.04, 27.85], ['Berlevåg', 70.86, 29.09], ['Båtsfjord', 70.63, 29.72], ['Vardø', 70.37, 31.11], ['Kirkenes', 69.73, 30.05],
  ['Longyearbyen', 78.23, 15.60, 'kv']];
// Who tows from a station: Redningsselskapet along the mainland coast, the Coast Guard at Svalbard (Jonas 05.11.2026, H1b R8: «Kystvakten
// skal slepe båter ved svalbard»; Redningsselskapet has no station there, and the tow came 850 km from Tromsø). The Coast Guard's
// ship sails from Longyearbyen in the game; the 3D view and the price are the rescue boat's for now (BACKLOG 10.3).
const RSORG = {rs:{org:['Kystredningen', 'The Coast Rescue'], boat:['Redningsskøyta', 'The rescue boat']}, kv:{org:['Kystvakten', 'The Coast Guard'], boat:['Kystvaktskipet', 'The Coast Guard ship']}};
const rsOrg = o => RSORG[o] || RSORG.rs;
let RSBASES = null;
function rescueBases(){
  if (RSBASES) return RSBASES; RSBASES = [];
  for (const [n, a, b, org] of RSTATIONS){
    let q = typeof a === 'string' ? portById(a) : null;
    if (!q && typeof a === 'number'){ const c = natP(a, b); let bd = 35; for (const pt of PORTS){ const d = dist(pt.p, c); if (d < bd){ bd = d; q = pt; } } }
    if (q && !RSBASES.some(r => r.id === q.id)) RSBASES.push({n:org ? n : q.name, id:q.id, p:q.p, st:n, org:org || 'rs'});   // (the Coast Guard's ship goes by the town, not the shop it lies by)
  }
  return RSBASES;
}
function rescueBase(p){
  let best = null;
  for (const r of rescueBases()){ const d = dist(r.p, p); if (!best || d < best.d) best = {n:r.n, id:r.id, p:r.p, d, org:r.org}; }
  if (!best || best.d > 100){ const q = nearestPort(p); best = {n:q.name, id:q.id, p:q.p, d:dist(q.p, p), org:flyPort(q) ? 'kv' : 'rs'}; }
  return best;
}
// the rescue boat on the AIS while she is out for you, from the call to the quay (not at her station otherwise)
function rescueAis(H){
  const t = S.boat && S.boat.tow, q = t && towPose(clamp(H * 60 - S.t, 0, 0.999)); if (!q) return null;
  return {id:'rs', name:gL(...rsOrg(t.org).boat) + ' ' + t.base, type:'rescue', p:q.r.p, hd:q.r.hd, cog:q.r.hd, v:q.r.v, st:t.ph === 'muster' ? 'port' : t.ph, rs:true, base:t.base, org:t.org || 'rs', to:t.port};
}
function rescue(keepCatch){
  if (S.boat.gop) gopAbort('return');
  if (lopOn() && S.lop.run.st === 'run') lopEnd('slep');   // a tow ends the race (09o-kapplop.js), also from the quay, where no 'tow' is seen
  // the first is free, with the catch kept (core/09f-merker.js freeFirst; Jonas 07.10.2026: learn without the consequences)
  const first = !S.member && freeFirst('tow'); if (first) keepCatch = true;
  // the tow goes to the nearest yard, where the hull is mended (Jonas 08.10.2026: a tow to a plant left a player stuck there, #48);
  // the nearest harbour of any kind only where there is no yard. Which yard is nearest by sea, towRoutes finds while the crew musters
  let b = S.boat, port = nearestYard(b.pos, b.type) || nearestYard(b.pos) || nearestPort(b.pos), base = rescueBase(b.pos), fee = S.member || first ? 0 : keepCatch ? PRICE.tow : PRICE.rescue;
  // (no overdraft yet, 03-simulation.js kkOpen: the tow takes what is on the account and no more, so a new player is never left in the
  // minus with nothing to buy diesel for; the economy check before the launch, 16.11.2026)
  if (typeof kkOpen === 'function' && !kkOpen()) fee = Math.min(fee, Math.max(0, Math.floor(S.cash / 100) * 100));
  if (first) msg(rsOrg(base.org).org[0], 'Det første slepet er gratis, og fangsten får du beholde. Neste gang koster et slep ' + kr(PRICE.tow) + ', og et nødanrop i farlig sjø ' + kr(PRICE.rescue) + ' og fangsten. Hold øye med dieselen og værmeldingen. Som medlem slipper du å betale.',
    'The first tow is free, and you keep the catch. Next time a tow costs ' + kr(PRICE.tow) + ', and a distress call in dangerous seas ' + kr(PRICE.rescue) + ' and the catch. Keep an eye on the diesel and the forecast. Members pay nothing.');
  book('forsikring', -fee, 'Slep til havn', 'Tow to harbour');
  let lost = 0; if (!keepCatch){ lost = Math.round(holdTotal()); S.hold = []; }
  b.prev = null; b.tripBad = true; if (meAboard()){ tatAdd('rescued', 1); checkTattoos(); }
  const t = {ph:'muster', t0:S.t, keep:keepCatch, fee, lost, port:port.id, base:base.n, org:base.org || 'rs', baseId:base.id, bp:{x:base.p.x, y:base.p.y}, at:{x:b.pos.x, y:b.pos.y}, P1:null, P2:null, r:0, s:0};
  if (b.status === 'port' || b.status === 'unmooring'){ t.port = b.port || port.id; towDone(t); return; }
  if (helmOn()) helmOff();
  S.plan = null; b.v = 0; b.status = 'tow'; b.tow = t;
  towRoutes(b);
  const eta = Math.round(base.d / (TOW.come * NM) * 60) + TOW.muster;
  log('Redningsskøyta går fra ' + base.n + ' og er hos deg om rundt ' + eta + ' min.', 'The rescue boat leaves ' + base.n + ' and will be with you in about ' + eta + ' min.');
}
const TOWBUSY = new Set(), TOWR = new WeakMap();
const towR = (t, k) => { let r = TOWR.get(t[k]); if (!r){ r = prepRoute(t[k]); TOWR.set(t[k], r); } return r; };
// a point at sea by p: a boat on the rocks is towed off from the nearest water
function towSea(p){
  try { if (!isLand(p)) return p;
    for (let r = 0.025; r <= 0.4; r += 0.025) for (let k = 0; k < 16; k++){ const a = k / 16 * Math.PI * 2, q = {x:p.x + Math.sin(a) * r, y:p.y - Math.cos(a) * r}; if (!isLand(q)) return q; } } catch (e){}
  return p;
}
// (behind #autonav2 both ways are checked banes: the rescue boat's for a hull of her length, the tow's for the boat she has in tow. Where there is none, as for a
// boat on the rocks, they go as before: the rescue comes whatever Autonav finds)
const TOW_LEN = 20, towHull = () => Object.keys(VESSELS).reduce((a, k) => Math.abs(VESSELS[k].len - TOW_LEN) < Math.abs(VESSELS[a].len - TOW_LEN) ? k : a);
function towRoutes(b){
  const t = b.tow; if (!t || TOWBUSY.has(t)) return; TOWBUSY.add(t);
  const sea = towSea(t.at), arr = w => w.map(q => [Math.round(q.x * 1e5) / 1e5, Math.round(q.y * 1e5) / 1e5]);
  const way = (a, c, aP, cP, ty) => { let pr; try { pr = autoVei(a, c, aP, cP, planOn() ? {type:ty || b.type, quick:true, fine:true, last:true} : undefined); } catch (e){ pr = Promise.resolve(null); }
    return pr.then(r => r && r.wps && !r.why ? [a].concat(r.wps) : null).catch(() => null); };
  // the yard with the shortest way by sea, not in a straight line over the land between two fjords (tilbakemelding #1582): the yards
  // nearest in a straight line are tried in turn till the next one is farther off that way than the best way found is long, six at most
  const yards = PORTS.filter(q => portKind(q) === 'verft' && !yardSmall(q, b.type) && !placeWhy(q, b.type)).map(q => ({q, d:dist(sea, q.p)})).sort((u, v) => u.d - v.d).slice(0, 6);
  const toYard = async () => { let best = null, len = Infinity;
    for (const {q, d} of yards){ if (d >= len || b.tow !== t) break; const w = await way(sea, q.p, null, q.id), l = w ? leiaLen(w) : Infinity; if (l < len){ len = l; best = {w, id:q.id}; } else if (!w && q === yards[0].q) len = 2 * d; }   // (no way to the nearest: another at most twice as far as she is in a straight line, never the mainland from Svalbard)
    return best || {w:await way(sea, portById(t.port).p, null, t.port) || [sea, portById(t.port).p], id:t.port}; };
  Promise.all([way(t.bp, sea, t.baseId, null, towHull()), toYard()]).then(([w0, y]) => {
    TOWBUSY.delete(t); if (b.tow !== t) return;
    const w1 = w0 || [t.bp, sea], w2 = y.w; t.port = y.id;
    t.P1 = arr(w1); t.P2 = arr(dist(sea, t.at) > 0.002 ? [t.at].concat(w2) : w2);
  });
}
// one minute of the rescue: the crew musters while the ways are found, the boat comes, makes fast, and tows
function towStep(H){
  const b = S.boat, t = b.tow;
  if (!t){ b.status = 'idle'; return; }
  b.v = 0;
  if (!t.P1 || !t.P2){ towRoutes(b); return; }
  const R1 = towR(t, 'P1'), R2 = towR(t, 'P2'), km = k => k * NM / 60, stop = Math.max(0, R1.len - TOW.line);
  if (t.ph === 'muster'){ if (S.t - t.t0 < TOW.muster) return; t.ph = 'come'; t.r = 0;
    const to = portById(t.port).name, w = TOW.left(t), eta = Math.round(stop / km(TOW.come));
    pressPut('rescue', {base:t.baseId, port:t.port, type:b.type});   // Kystposten (09h-press.js), now the yard is known
    log('Redningsskøyta er hos deg om rundt ' + eta + ' min og sleper deg til ' + to + '.' + w[0], 'The rescue boat is with you in about ' + eta + ' min and tows you to ' + to + '.' + w[1]); }
  if (t.ph === 'come'){ t.r = Math.min(stop, t.r + km(TOW.come)); if (t.r >= stop - 1e-9){ t.ph = 'hook'; t.th = S.t; log('Redningsskøyta er fremme og setter slepet.', 'The rescue boat is here and makes the tow fast.'); } return; }
  if (t.ph === 'hook'){ if (S.t - t.th >= TOW.hook){ t.ph = 'tow'; t.s = 0; } return; }
  t.s = Math.min(R2.len, t.s + km(TOW.tow)); const a = atRoute(R2, t.s); b.pos = {x:a.p.x, y:a.p.y}; b.heading = a.hd; b.v = TOW.tow;
  if (R2.len - t.s < 0.02) towDone(t);
}
const TOW_FUEL = 20;
function towDone(t){
  const b = S.boat, port = portById(yardFor(b.type, t.port)); b.tow = null; TOWBUSY.delete(t); dock(port.id); hullRepair();
  // a tank too low to get anywhere: the rescue boat leaves 20 L, so nobody is stuck in harbour with no diesel and no money for it (the
  // hand jig is aboard, and the next trip pays; the economy check before the launch, 16.11.2026)
  if (b.fuel < TOW_FUEL){ const add = Math.min(BOAT.fuelCap, TOW_FUEL) - b.fuel; if (add > 0.5){ b.fuel += add; log('Redningsskøyta lot deg få ' + fmt(add, 0) + ' L diesel, så du kommer deg ut igjen.', 'The rescue boat left you ' + fmt(add, 0) + ' L of diesel, so you can get out again.'); } }
  if (t.keep) log('Slept inn til ' + port.name + '. Kostnad ' + t.fee + ' kr.', 'Towed to ' + port.name + '. Cost NOK ' + t.fee + '.');
  else log('Redningsskøyta slepte båten til ' + port.name + ' i farlig sjø. Kostnad ' + t.fee + ' kr, mistet ' + t.lost + ' kg fisk.', 'A rescue boat towed you to ' + port.name + ' in dangerous seas. Cost NOK ' + t.fee + ', lost ' + t.lost + ' kg of fish.');
}
// where the rescue boat (r) and the towed boat (b, under tow only) are a fraction of a minute on: {r:{p, hd, v}, b, ph, slack}
function towPose(frac){
  const b = S.boat, t = b && b.tow; if (!t) return null; frac = frac || 0;
  if (!t.P1 || !t.P2) return {r:{p:{x:t.bp.x, y:t.bp.y}, hd:0, v:0}, b:null, ph:t.ph};
  const R1 = towR(t, 'P1'), R2 = towR(t, 'P2'), km = k => k * NM / 60 * frac, stop = Math.max(0, R1.len - TOW.line);
  if (t.ph === 'muster'){ const a = atRoute(R1, 0); return {r:{p:a.p, hd:a.hd, v:0}, b:null, ph:t.ph}; }
  if (t.ph === 'come'){ const a = atRoute(R1, Math.min(stop, t.r + km(TOW.come))); return {r:{p:a.p, hd:a.hd, v:TOW.come}, b:null, ph:t.ph}; }
  if (t.ph === 'hook'){ const u = clamp((S.t - t.th + frac) / TOW.hook, 0, 1), e = u * u * (3 - 2 * u), a = atRoute(R1, stop), c = atRoute(R2, TOW.line), dh = ((c.hd - a.hd + Math.PI * 3) % (Math.PI * 2)) - Math.PI;
    return {r:{p:{x:a.p.x + (c.p.x - a.p.x) * e, y:a.p.y + (c.p.y - a.p.y) * e}, hd:a.hd + dh * e, v:3}, b:null, ph:t.ph, slack:1 - e}; }
  const s = Math.min(R2.len, t.s + km(TOW.tow)), a = atRoute(R2, s), c = atRoute(R2, s + TOW.line);
  return {r:{p:c.p, hd:c.hd, v:TOW.tow}, b:{p:a.p, hd:a.hd}, ph:t.ph};
}
