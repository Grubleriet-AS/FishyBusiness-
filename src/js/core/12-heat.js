// ---------- the echo-sounder heat map: how much fish there is around the boat ----------
// What the echo sounder (or the sonar) of the vessel you follow sees in a disk around it. Cells sit on a fixed world grid, so the
// picture does not shimmer as the disk slides along, and they are worked out a few at a time between frames (ui/03c-heat.js draws
// them). A cell holds kg an hour for one person with a hand jig, split in cod, haddock, saithe and the rest, from the same density()
// the catch and the echo use, so the heat falls where the fish are taken and moves when they move. The signals are fresh goods: a
// cell the boat has passed fades out over half an hour of game time and is then forgotten.
const HEAT = {
  tiers:{
    basic:{r:0.5 * NM, cs:0.1, every:10, pick:false},    // the simple sounder every boat has: 1 nm across, coarse
    chirp:{r:0.75 * NM, cs:0.06, every:5, pick:true},    // CHIRP: 1.5 nm across, sharper, and it tells the species apart
    sonar:{r:1.5 * NM, cs:0.08, every:2, pick:true}},    // sonar: 3 nm across, and quick enough to see the schools move
  glow:30, slice:5, sp:['torsk', 'hyse', 'sei', 'lyr', 'lange', 'brosme', 'uer', 'kveite', 'blakveite', 'krabbe', 'makrell', 'taskekrabbe', 'sjokreps', 'hummer', 'breiflabb', 'leppefisk'], maxCells:40000};

// which instrument draws the heat now, if any: the sonar when it is fitted and on, else the echo sounder unless it is off
function heatTier(){
  const e = S.equip || {}, st = S.settings || {};
  if (e.sonar && st.sonar !== false) return 'sonar';
  if (st.echo === false) return null;
  return e.chirp ? 'chirp' : 'basic';
}
// the species shown: only CHIRP and sonar tell them apart
function heatSpecies(){ const t = heatTier(), v = S.settings && S.settings.heatSp; return t && HEAT.tiers[t].pick && HEAT.sp.includes(v) ? v : 'all'; }
// kg an hour for one person with a hand jig at a point: cod, haddock, saithe, the other fish together (3), and the Greenland halibut
// (4) on its own (the sounder sees it on the edge, though the jig hardly takes it; 07.10.2026), then each of the other species for the
// picker (5 to 9, tilbakemelding #41: pollack, ling, tusk, redfish and halibut on the CHIRP); the sum of all is the first five
// (10 is the king crab, tilbakemelding 08.10.2026: it has its own model with the pots, and is not part of «all fish»)
// (MK1, steg 178) the mackerel its own channel, and not in «all fish»: it stands high in the water and the jig for the bottom fish takes
// little of it, so «all» stays the bottom fish the plain jig fishes; picked on CHIRP and sonar it shows on its own
const HEATI = {torsk:0, hyse:1, sei:2, blakveite:4, lyr:5, lange:6, brosme:7, uer:8, kveite:9, krabbe:10, makrell:11, taskekrabbe:12, sjokreps:13, hummer:14, breiflabb:15, leppefisk:16};   // (the Norway lobster its own channel too, S6, the lobster, S4, the anglerfish, steg 192, and the wrasse, S5)
// What colour a species' kg an hour gets when it is picked (tilbakemelding 08.10.2026: pollack, ling, tusk, redfish, halibut and Greenland
// halibut never reached the first colour, 10 kg an hour, though they are all over their ground): each is shown against its own level,
// so that the thickest 2 % of the places where it is found sit at the green/yellow edge (30 kg an hour on the scale) and the best spots
// above. Measured 08.10.2026 over the coast from Rogaland to Varanger, four seasons and the shelf edge; «all fish» is the plain sum.
// (05.12.2026, Egersund to Varanger, four seasons: the saithe's 98th percentile is 32, so it stays at 1; the cod's is 17, so a field
// coloured under «all» came out white with cod picked, and cod got its own scale like the rest) Only the picture is scaled: the numbers behind it,
// and with them the catch, are as they were.
// (AR1, steg 172, 30.11.2026: the four whose depth and k moved stand thicker where they are thickest, so their scale went down by that:
// pollack x 1.5 at 60-100 m, ling x 1.76 at 300 m, tusk and redfish x 1.31; reckoned from k and depthFactor, not measured over the coast again)
// (S5) the wrasse's scale: the thickest 2 % of its places in August-September are 10 kg an hour on the plain scale off Egersund, 12.5
// off Bergen, 7.6 round Ålesund and 4.3 off Arendal, so about 30 shown as the other species are
const LEPSC = 3;
const HEATSC = {torsk:1.7, hyse:4, lyr:10, lange:7, brosme:8.4, uer:15, kveite:30, blakveite:5, krabbe:3, makrell:0.35, taskekrabbe:3, sjokreps:1, hummer:1.5, breiflabb:7, leppefisk:LEPSC};   // (breiflabb, steg 192: the thickest 2 % of its places round Ålesund over four seasons are 4.2 kg an hour on the plain scale, Bodø's 3.1, Egersund's 2.6; sjokreps, S6: the thickest 2 % of its places round Ålesund over four seasons are 30 kg an hour on the plain scale, Skagerrak's 7; hummer, S4: 21 round Ålesund, 19 off Egersund, 14 off Arendal in October-November; makrell: the best places off Egersund in August about 100 kg an hour on the plain scale, MK1)
function heatSample(p, H){
  const out = new Float64Array(17), q = denPlace(p); if (!q) return out;
  const T = denTime(H), c0 = q.c;
  // (discord:54, 29.12.2026) what the landing notes and the pots give is one value a 2 km cell, so the picture had hard squares where two
  // locations meet and round the pots. It is read between the four nearest cells, as the common stock (stockW); the catch is as it was
  const C = stockW(p).filter(k => k[1] > 0).map(([k, w]) => { const m = {x:(gridKeyX(k) + 0.5) * STK.c, y:(gridKeyY(k) + 0.5) * STK.c}; return {m, w, c:lokOfCell(m)}; });
  const L = C.every(a => a.c.l === c0.l) ? null : C;   // (all in one location: the place as it is, one sum a species)
  const at = (sp, a, f) => { q.c = a.c; q.skr = -1; const here = f(p); return here > 0 ? a.w * denSp(sp, q, H, T) * f(a.m) / here : 0; };
  const mix = (sp, A, f) => { if (!A){ q.c = c0; return denSp(sp, q, H, T); } let v = 0; for (const a of A) v += at(sp, a, f); return v; };
  for (const sp of SP){ const k = 30 * mix(sp, L, r => baseAt(r, sp, H)), i = HEATI[sp]; if ((i === undefined || i > 4) && !SPECIES[sp].ocean) out[3] += k; if (i !== undefined) out[i] += k; }
  for (const sp of SHELL){ const i = HEATI[sp]; if (i !== undefined) out[i] += 30 * mix(sp, L || (C.some(a => stockAt(a.m, sp, H) < 1) ? C : null), r => stockAt(r, sp, H)); }
  return out;
}
// the value as the map colours it: the fish that stand there, whatever the boat is rigged for (Jonas 21.10.2026, tilbakemelding #79:
// rigged for nets «havet blir svart», the map had shown what a net takes), the species against its own level (HEATSC)
const heatShown = (v, sp) => heatValue(v, sp) * (HEATSC[sp] || 1);
function heatValue(v, sp){ const i = HEATI[sp]; return i !== undefined ? v[i] || 0 : v[0] + v[1] + v[2] + v[3] + (v[4] || 0); }

// ---------- a usual haul, for the catch marks and the plan ----------
// The sounder shows the fish and never a figure for the catch (Jonas 09.10.2026: «Den skal ikke vise estimert fangstrate»; 21.10.2026:
// no figure worked out from the fish in the sea at all, only what was taken aboard). The figures the game shows are the catch marks
// (05-vessels.js, 10-gear.js: kg an hour on the jig, kg a net, tub or pot with its soak, where it was taken) and the plan's «du fikk X
// her» (06d-plan-felles.js planMark). HEATG.fair is a usual haul (a net, a tub or a pot at a good place after 24 h, a hand jig an hour), the
// marks' colour and the plan's neutral figure where there is no mark; it never reads the fish.
const HEATG = {T:24, fair:{garn:40, line:100, teine:20, jig:20}};   // (line 70 → 100 with the line's catchability, K2 05.11.2026; nets 30 → 40 with the nets' calibration the same day: ERS 15-21 m, all species a net, median 65 in February-April, 36 in October-January, 29 in May-September)
const heatSoakSum = (tau, T) => { let s = 0; for (let a = 1; a <= T; a++) s += Math.exp(-a / tau); return s; };
const heatPotSum = T => { let s = 0; for (let a = 1; a <= T; a++) s += Math.min(1, a / 6) * Math.exp(-a / 40); return s; };
// how much of a 24-hour haul a shorter soak gives
function heatSoakShare(kind, T){
  const f = kind === 'line' ? a => heatSoakSum(SOAK.line.tau, a) : kind === 'teine' ? heatPotSum : kind === 'brf' ? a => heatSoakSum(SOAK.brf.tau, a) : a => heatSoakSum(SOAK.garn.tau, a);   // (brf: the monkfish net's own, steg 192)   // (the gear's own curves, SOAK in 10-gear.js; 10 and 30 until ST1)
  return Math.min(1, f(Math.max(1, Math.min(HEATG.T, T))) / f(HEATG.T));
}
// your rig's share of what one person with a hand jig takes (several hands, jig machines)
function heatRigFactor(){ const e = typeof fishEffort === 'function' ? fishEffort() : 0; return e > 0 ? e / JIG.hand : 1; }

// the cells: key → {x, y (centre), v, t (game minute worked out), h (stock hour), seen (game minute last inside the disk)}
const HEATC = {key:'', tier:null, cs:0, cells:new Map(), queue:[], qi:0, busy:false, t:-1, at:null, rev:0, lastTick:0, stats:{slices:0, maxSlice:0, n:0, ms:0}};
const heatKey = gridKey;
function heatReset(){ HEATC.key = ''; HEATC.cells.clear(); HEATC.queue = []; HEATC.qi = 0; HEATC.rev++; }
// called from the UI's tick: mark what the disk covers, queue what is missing or stale (nearest first, and a little ahead of a
// boat under way), forget what has faded, and start the work
function heatTick(){
  const tier = heatTier(), b = S.boat;
  if (!tier){ if (HEATC.cells.size) heatReset(); return; }
  if (!DEPTH || b.status === 'port' || (typeof document !== 'undefined' && document.hidden) || !mapReadyAt(b.pos, MAPD.simR)) return;
  // at the fastest test paces the picture is worked out at most once a second
  const now = typeof performance !== 'undefined' ? performance.now() : Date.now();
  if (S.mult >= 300 && now - HEATC.lastTick < 1000) return; HEATC.lastTick = now;
  const T = HEAT.tiers[tier], key = S.cur + '|' + tier;
  if (key !== HEATC.key){ heatReset(); HEATC.key = key; HEATC.tier = tier; HEATC.cs = T.cs; }
  // a jump in time (catch-up after being away) makes every cell old news
  if (HEATC.t >= 0 && Math.abs(S.t - HEATC.t) > HEAT.glow){ HEATC.cells.clear(); HEATC.rev++; }
  // and so does a jump in place (a boat moved, not sailed: 20 km between two ticks). The picture is one box round every cell that glows
  // (03c-heat.js heatImage): with the cells of both places it covered all the coast between them, up to 3 GB, and the browser ran out
  if (HEATC.at && dist(HEATC.at, b.pos) > 20){ HEATC.cells.clear(); HEATC.rev++; }
  HEATC.t = S.t; HEATC.at = {x:b.pos.x, y:b.pos.y};
  // (the sounder's reach and what lies ahead are true km, k of them on the grid: gridScale, H1b of the ocean step)
  const cs = T.cs, p = b.pos, hr = Math.floor(S.t / 60), gk = gridScale(p), ahead = b.status === 'sailing' ? (b.v || 0) * NM / 60 * 2 * gk : 0, Tr = T.r * gk;
  const hx = Math.sin(b.heading || 0) * ahead, hy = -Math.cos(b.heading || 0) * ahead, R = Tr + cs, R2 = R * R, r2 = Tr * Tr, want = [];
  for (let ix = Math.floor((p.x - R - Math.abs(hx)) / cs); ix <= Math.ceil((p.x + R + Math.abs(hx)) / cs); ix++)
    for (let iy = Math.floor((p.y - R - Math.abs(hy)) / cs); iy <= Math.ceil((p.y + R + Math.abs(hy)) / cs); iy++){
      const x = (ix + 0.5) * cs, y = (iy + 0.5) * cs, d2 = (x - p.x) ** 2 + (y - p.y) ** 2, d2a = (x - p.x - hx) ** 2 + (y - p.y - hy) ** 2;
      if (d2 > R2 && d2a > R2) continue;
      const k = heatKey(ix, iy); let c = HEATC.cells.get(k);
      if (!c){ c = {x, y, v:null, t:-1e9, h:-1, seen:-1e9, near:1}; HEATC.cells.set(k, c); }
      // near: the closest the cell has come to the boat (a share of the radius) while it has stayed lit, so the picture can fade towards
      // the ring's edge (03c-heat.js heatImage)
      if (d2 <= r2){ const n = Math.sqrt(d2) / Tr; c.near = S.t - c.seen > HEAT.glow ? n : Math.min(c.near, n); c.seen = S.t; }
      if (!c.v || S.t - c.t >= T.every || c.h !== hr) want.push([Math.min(d2, d2a), c]);
    }
  // the afterglow fades, and old cells are let go
  for (const [k, c] of HEATC.cells) if (S.t - c.seen > HEAT.glow && (c.x - p.x) ** 2 + (c.y - p.y) ** 2 > R2) HEATC.cells.delete(k);
  if (HEATC.cells.size > HEAT.maxCells){ const old = [...HEATC.cells.entries()].sort((a, c) => a[1].seen - c[1].seen); for (let i = 0; i < old.length - HEAT.maxCells; i++) HEATC.cells.delete(old[i][0]); }
  want.sort((a, c) => a[0] - c[0]);
  HEATC.queue = want.map(w => w[1]); HEATC.qi = 0;
  if (HEATC.queue.length) heatWork();
}
// work through the queue in slices of a few milliseconds, the way Autonav searches (11-route.js), so frames stay smooth on a tablet
let heatLastHook = 0;
function heatWork(){
  if (HEATC.busy) return; HEATC.busy = true;
  const run = () => {
    const t0 = performance.now(), H = S.t / 60, hr = Math.floor(S.t / 60); let n = 0;
    // a cell that cannot be read (a map block not in yet) is skipped and tried again at the next tick: a throw here used to leave
    // HEATC.busy set, and the sounder stood still for the rest of the session (tilbakemelding #63)
    while (HEATC.qi < HEATC.queue.length && performance.now() - t0 < HEAT.slice){ const c = HEATC.queue[HEATC.qi++];
      try { c.v = heatSample(c, H); c.t = S.t; c.h = hr; n++; }
      catch (e){ if (e && e.pk && typeof mapLoad === 'function') mapLoad(e.pk).catch(() => {});
        if (typeof cloudErr === 'function') cloudErr('heat: ' + (e && e.message || e), 'heatWork', e && e.stack); } }
    const ms = performance.now() - t0, st = HEATC.stats; st.slices++; st.maxSlice = Math.max(st.maxSlice, ms); st.n += n; st.ms += ms; if (ms > 16) st.over = (st.over || 0) + 1;
    if (n) HEATC.rev++;
    const done = HEATC.qi >= HEATC.queue.length;
    if (done) HEATC.busy = false; else setTimeout(run, 0);
    if (typeof hooks !== 'undefined' && hooks.onHeat && (done || performance.now() - heatLastHook > 150)){ heatLastHook = performance.now(); hooks.onHeat(); }
  };
  setTimeout(run, 0);
}
// the heat at a point from the cells, as drawn: nearest cell (for the tests and the readout)
function heatAt(p){ const cs = HEATC.cs; if (!cs) return null; const c = HEATC.cells.get(heatKey(Math.floor(p.x / cs), Math.floor(p.y / cs))); return c && c.v ? c.v : null; }

// where a species' schools are swimming, and how fast (km an hour), for the sonar
function schoolDrift(sp, p, H){ const si = ALLSP.indexOf(sp); return {a:schoolHeading(sp, p, H), v:0.5 + 0.5 * h2(si, 741)}; }
