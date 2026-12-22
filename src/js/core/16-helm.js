// ===== MANUAL HELM (the user's wish 03.10.2026) =====
// With «Manuell styring» on in the settings, a throttle (ahead, neutral, astern; it stays where it is left) and a joystick (the rudder;
// it springs back) on the screen steer the boat themselves (ui/10d-helm.js). Touching them at sea takes over from a route or Autonav.
// The clock is the game's own (one for every player, the user 03.10.2026, so the helm cannot slow it): the boat moves every tick
// (200 ms) by the game seconds that have passed, by the manoeuvring model (16b-dyn.js dynHelm) with the engine, the load and the turn
// below, burns fuel by fuelLph, and runs aground by groundCheck like the simulation. Slow near a harbour, «Fortøy» moors her; in port
// «Kast loss» lets go with the hand on the helm. S.helm = {on, thr (-1..1, the revolutions asked for), rud (-1..1), v (kn, negative
// astern), yaw (rad a game second)}; it is saved with S, so nothing new goes on it.
// HELM: t the wall time of the last helm step (ms), so the pose between ticks follows on; nm the distance for the tattoos; sh the shaft
// (shaftStep), par her hull as loaded (helmPar), tb and ts the bow and the stern thruster asked for (-1..1). None of it is saved: after
// a load the engine runs as the lever stands and the thrusters are still
const HELM = {t:0, nm:0, sh:null, par:null, tb:0, ts:0};
// the engine and the thrusters let go: another hand, or none
function helmIdle(){ HELM.sh = null; HELM.tb = 0; HELM.ts = 0; }
// ---- the engine between the lever and the screw (S1 of docs/planer/styr-selv.md, 22.12.2026) ----
// The lever asks for revolutions, not for thrust. The telegraph's steps as a share of full revolutions, astern the same ones:
const HELM_STEPS = {meget:0.15, sakte:0.3, halv:0.6, full:1};
// The revolutions come up over some seconds (tau), and from ahead to astern the engine is eased down, the clutch goes out, stands a
// moment in neutral (gear) and in again the other way: to half the revolutions astern it is 5 s on a 10 m boat, 9 s at 30 m (a tug's is
// about 10 s in the sources), 14 s at 60 m. From neutral the clutch goes in at once. (The times by length are ours, fitted to the tug's.)
const shaftPar = L => ({tau:1.2 + L / 12, gear:1 + L / 20});
// q = {n the revolutions (-1..1), g the clutch (-1, 0, 1), t how long it has been out, s}; ord the lever; h seconds; C shaftPar's
function shaftStep(q, ord, h, C){
  const w = Math.sign(ord);
  if (q.g !== w && q.g){ q.n *= Math.exp(-h / (0.5 * C.tau)); if (Math.abs(q.n) <= HELM_STEPS.meget){ q.n = 0; q.g = 0; q.t = 0; } return q; }
  if (!q.g){ q.n = 0; q.t = Math.min(99, q.t + h); if (!w || q.t < C.gear) return q; q.g = w; }
  q.n += (ord - q.n) * (1 - Math.exp(-h / (Math.abs(ord) < Math.abs(q.n) ? 0.5 * C.tau : C.tau))); return q;
}
// what the screw gives at the revolutions n and the speed u (m/s): the thrust goes as n^2 less 0.35 n u (a propeller's straight thrust
// line; at full ahead what dynInt has), and turning slower than the water runs past it, it brakes: P.pd (helmHull) is the screw let go
// in neutral. Astern 0.6 of the thrust, less while she still runs ahead, when the screw works in its own torn wake (SCREW.lost); turned
// against her way it brakes from what the screw let go does up to that, more with every revolution (ours).
// {thr: the thrust for dynInt, cap: the braking, as more of the hull's resistance}
const SCREW = {fall:0.35, back:0.6, lost:0.5};
function screwAt(P, n, u, out = {thr:0, cap:0}){
  const a = Math.abs(n), U = u / P.umax, A = Math.abs(U), s = Math.sign(n), brake = P.pd * A * A * (s * U < 0 ? 1 - a * a : (1 - a) * (1 - a));
  let T = 0; if (s) T = s * U >= 0 ? a * a - SCREW.fall * a * A : a * a * (1 - (s < 0 ? SCREW.lost * Math.min(1, A) : 0));
  let D = brake; if (T < 0){ D -= T; T = 0; } if (s && s * U < 0){ T += brake / (s < 0 ? SCREW.back : 1); D = 0; }
  out.thr = s * T / (1 - SCREW.fall * Math.max(0, s * U)); out.cap = D > 0 && A > 1e-4 ? D * P.Tmax / (P.k2 * u * u * (1 + P.cw * dynHumpG(Math.abs(u) / P.sgL))) : 0;
  return out;
}
// the lever that holds the speed u (m/s) ahead in calm water: where she is when the hand takes the helm
function helmLever(P, u){
  if (!(u > 0.05)) return 0; let lo = 0, hi = 1; const q = {thr:0, cap:0};
  for (let i = 0; i < 24; i++){ const n = (lo + hi) / 2; screwAt(P, n, u, q); if (P.Tmax * q.thr * (1 - SCREW.fall * u / P.umax) < dynRes(P, u, 1 + q.cap)) lo = n; else hi = n; }
  return (lo + hi) / 2;
}
// ---- her hull under the hand: the calibration's numbers (dynCal, Autonav's), with what Autonav's line does not need ----
// - the load aboard (kg): heavier and deeper, so she gathers way, stops and turns slower. Her top speed is what it was;
// - the turn, as fishing vessels turn in the trials (docs/planer/styr-selv.md, «Fasiten»: eight of 27 to 85 m, full scale or model, an
//   advance of 2.2 to 3.8 lengths between the perpendiculars and a tactical diameter of 2.5 to 3.4; Autonav's big ones take 5 to 8). The
//   rudder is sized for a tactical diameter of 2.8 of her whole length, never so hard that she keeps under a third of her way
//   (helmRudder). For that the hull has:
//   the water across it strip by strip (xf, the cross-flow drag with a coefficient of 1); the way lost in the turn, 0.63 of her mass
//   beside the mass itself (mvr: the mean of six fishing hulls in Yoshimura and Ma 2003, table 3); and a rudder that never turns more
//   than 0.4 of the screw's thrust aside (race: ours; on the heavy ones the calibration's gave more than the whole thrust, and they
//   stopped and spun). A planing boat keeps the turn she has;
// - the screw's walk: 0.12 of the thrust astern (the sources give 5 to 14 %), to port, or to starboard with VESSELS prop:-1 (a
//   left-handed screw; none is given yet); and astern the screw throws its race away from the rudder, which gets a tenth of it (raceB), and
//   a rudder run backwards bites a third as well (rudB); the hull drags twice as much (kb) and runs less straight (ast), so the walk shows;
// - an outboard has no rudder: the thrust itself is turned, and the leg does what a rudder does with the way she has (skeg, set so her
//   turn at cruising speed is the one she had);
// - uf: Autonav's damping never goes under 12 % of top speed, which held her too stiff at a quay; the hand's goes down to 8 %;
// - shade: a screw let go stands in the rudder's water and takes 0.3 of its force (momentum theory on the disc under pd), and one going
//   astern while she runs ahead twice that: she steers poorly in neutral and hardly with the engine astern;
// - pd: the screw's drag at top speed over the full thrust when it is let go (0.3 on a disc of 0.6 of her draught)
const HELM_RS = {}, HELM_RACE = 0.4;
function helmHull(cal, kg = 0){
  const V = cal.V, P = Object.assign({}, cal.P), h = hullOf(cal.key.split('@')[0]), w = Math.max(0, kg) / 1000, dT = w / (1.025 * h.Awp);
  if (w){ const N = dynPar(Object.assign({}, V, {disp:V.disp + w, draft:V.draft + dT})); for (const k of ['T', 'Cb', 'm', 'mx', 'my', 'Iz', 'Yv', 'Yr', 'Nv', 'Nr', 'kNr', 'Nrr']) P[k] = N[k]; P.Tm += dT; P.AL = Math.max(0.5 * P.AL, P.AL - V.len * dT); }
  P.walk = (V.outboard ? 0.04 : 0.12) * (V.prop || 1); P.raceB = 0.1; P.rudB = 0.3; P.shade = 0.3; P.uf = 0.08; P.ast = 0.4; P.kb = 2; P.pd = Math.min(0.3, 0.5 * 1025 * 0.3 * Math.PI / 4 * (0.6 * V.draft) ** 2 * P.umax * P.umax / P.Tmax);
  P.mvr = 1.63 * P.m; P.xf = 0.5 * 1025 * P.Tm;
  if (V.outboard){ P.vec = 1; P.skeg = 1.1; }
  if (V.planing){ P.mvr = P.my; P.xf = 0; }
  else { P.rs = HELM_RS[cal.key] || (HELM_RS[cal.key] = w ? helmHull(cal).rs : helmRudder(cal, P)); P.race = HELM_RACE / (P.Ydc * P.rs * DYN_RUD); }   // (sized on the empty hull: the load is not to buy a bigger rudder)
  return P;
}
function helmRudder(cal, P){
  const Q = Object.assign({}, P), L = cal.V.len; let lo = 0.5 * cal.P.rs, hi = 12 * cal.P.rs;
  for (let i = 0; i < 12; i++){ Q.rs = Math.sqrt(lo * hi); Q.race = HELM_RACE / (Q.Ydc * Q.rs * DYN_RUD); const c = dynTurn(Q, cal.V); if (c.td / L > 2.8 && c.uss > c.Uc / 3) lo = Q.rs; else hi = Q.rs; }
  return lo;
}
// the same for the player's boat with what she carries now, weighed once a game minute, in steps of a hundredth of her weight
function helmPar(b, cal){
  const c = HELM.par, m = Math.floor(S.t); if (c && c.key === cal.key && c.m === m) return c.P;
  const l = typeof stabLoad === 'function' ? stabLoad(b) : null, kg = l ? (l.hold || 0) + (l.deck || 0) + (l.gear || 0) + (l.crew || []).length * STAB_P : 0, st = 10 * cal.V.disp, q = Math.round(kg / st) * st;
  const P = c && c.key === cal.key && c.kg === q ? c.P : helmHull(cal, q); HELM.par = {key:cal.key, m, kg:q, P}; return P;
}
// the shaft as the lever stands, when nothing has run it yet (after a load, or a speed put on her from outside)
function helmShaft(h){ return HELM.sh || (HELM.sh = Math.abs(h.v || 0) > 0.5 && h.thr * h.v > 0 ? {n:h.thr, g:Math.sign(h.thr), t:99} : {n:0, g:0, t:99}); }
function helmOn(){ const b = S.boat; return !!(S.settings && S.settings.manual && S.helm && S.helm.on && !S.plan && b.status === 'sailing'); }
// game minutes per real minute (the pace S.mult is the admin's, for tests)
function simRate(){ return GAME_RATE * (WCLOCK.on ? 1 : (S.mult || 1)); }   // (one clock for everyone: no pace of one's own, core/01-world.js)
function helmCan(){ const b = S.boat; return !!(S.settings && S.settings.manual) && ['sailing', 'idle'].includes(b.status) && !b.gop && !sleepAlone(); }
// the controls were touched: the hand takes the helm (from a route, Autonav or lying still), at the speed she has
function helmTake(){
  const b = S.boat, had = helmOn(); if (!helmCan()) return false;   // (had: the hand has her already; after a route it has not, whatever S.helm.on was left at)
  if (b.anch){ weighAnchor(); toast(gL('Hiver ankeret først.', 'Weighing the anchor first.')); return false; }   // (06e-anchor.js: the helm when it is up)
  if (S.plan){ S.plan = null; log('Du tok roret. Ruta er stoppet.', 'You took the helm. The route is stopped.'); }
  if (!S.helm) S.helm = {on:false, thr:0, rud:0, v:0, yaw:0};
  const h = S.helm;
  if (!had){ const v = b.status === 'sailing' ? b.v || 0 : 0, u = b.dyn ? b.dyn.u : 0; h.on = true; h.v = u < 0 && Math.abs(u + v * KN_MS) < 0.01 ? -v : v; h.thr = helmLever(helmPar(b, dynCalOf(b)), h.v * KN_MS); h.rud = 0; h.yaw = 0; helmIdle(); }
  b.status = 'sailing'; b.fishUntil = null; HELM.t = Date.now();
  return true;
}
function helmOff(){ if (S.helm){ S.helm.on = false; S.helm.thr = 0; S.helm.rud = 0; S.helm.v = 0; S.helm.yaw = 0; } helmIdle(); }
// one step of dt real seconds (from the tick), dt x the rate in game seconds
function helmStep(dt){
  // the manoeuvring model (16b-dyn.js) moves her with the throttle and the rudder, in game seconds
  const b = S.boat, h = S.helm; dt = Math.min(dt, 20) * simRate(); HELM.t = Date.now();
  if (b.fuel <= 0){ b.fuel = 0; b.status = 'adrift'; b.v = 0; h.v = 0; log('Tom for drivstoff. Båten driver.', 'Out of fuel. The boat is adrift.'); return; }
  DYN.on = true; const d = dynState(b); DYN.b = b; dynHelm(d, dt);
}
// where she is between ticks: on along her course at her speed, turning at her rate
function helmPose(frac){
  if (dynLive()) return dynLivePose(frac);
  const b = S.boat, h = S.helm, s = Math.min(0.5, (Date.now() - HELM.t) / 1000) * simRate(), hd = b.heading + h.yaw * s, d = h.v * NM / 3600 * s * gridScale(b.pos);
  return {p:{x:b.pos.x + Math.sin(hd) * d, y:b.pos.y - Math.cos(hd) * d}, hd, frac};
}
// the places to lie within r km of p, nearest first: a harbour (its berth or its harbour point), Father's naust or a rorbu's quay
// (07d-rorbu.js; Jonas 05.10.2026: «Det må også være mulig å fortøye i kaia, for å hvile»): [{id, name, x, y (where the way there
// ends), d, berth, kind}]. All of them, so the dock can offer the plant a few hundred metres off and not only the rorbu she just left
// (tilbakemelding #23)
function moorAll(p, r){
  const t = S.boat.type || 'skiff', out = [];
  const take = (id, name, at, d, berth, kind) => { if (d < r) out.push({id, name, x:at.x, y:at.y, d, berth, kind}); };
  for (const q of PORTS){ if (dist(p, q.p) > r + 0.5 || !portFits(q, t)) continue; const bp = berthPose(q.id, t); take(q.id, q.name, q.p, bp ? Math.min(dist(p, bp), dist(p, q.p)) : dist(p, q.p), undefined, 'port'); }
  const nt = naustTarget(p, r); if (nt) take(nt.port, S.lang === 'en' ? 'the boathouse' : 'naustet', nt, dist(p, nt), 'naust', 'naust');
  if (siteFits(t)) for (const R of rorbuSites(p, r + 0.1)){ if (!siteFits(t, R.id)) continue; const bp = berthPose(R.id, t, 'main'); if (bp) take(R.id, (S.lang === 'en' ? 'the rorbu at ' : 'rorbua i ') + R.name, R.p, dist(p, bp), undefined, 'rorbu'); }
  // a free berth in a harbour of the coast's packs (07e-havn.js): at a quay or a floating dock, before the plants (Jonas 23.10.2026)
  if (typeof havnFind === 'function'){ const f = havnFind(p, r + 0.3, t); if (f){ const bp = berthPose(f.place.id, t, 'main'); if (bp) take(f.place.id, f.place.name, f.place.p, dist(p, bp), undefined, 'havn'); } }
  return out.sort((a, b) => a.d - b.d);
}
const moorNear = (p, r) => moorAll(p, r)[0] || null;
// the place she can moor at under the hand: slow (under 3 knots), within 120 m
function helmMoorable(){
  if (!helmOn() || Math.abs(S.helm.v) > 3) return null;
  return moorNear(S.boat.pos, 0.12);
}
function helmMoor(){ const q = helmMoorable(); if (!q) return false; helmOff(); dock(q.id, q.berth); return true; }
// «Kast loss» with the hand on the helm: the lines come in, then she lies at the berth under your hand
function helmCast(){
  const b = S.boat; if (!(S.settings && S.settings.manual) || b.status !== 'port') return false;
  S.plan = null; if (!depart()) return false;
  S.helm = {on:true, thr:0, rud:0, v:0, yaw:0, berth:true}; helmIdle(); return true;
}
// when the lines are in (vesselStep): she starts from where she lay, not from the harbour point
function helmCastDone(pid, kind){
  const h = S.helm; if (!h || !h.berth) return; h.berth = false;
  const b = S.boat, bp = berthPose(pid, b.type || 'skiff', kind) || berthPose(pid, b.type || 'skiff'); if (bp){ b.pos = {x:bp.x, y:bp.y}; b.heading = bp.hd; }
  HELM.t = Date.now();
}
