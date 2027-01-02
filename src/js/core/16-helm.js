// ===== MANUAL HELM (the user's wish 03.10.2026) =====
// With «Manuell styring» on in the settings, a throttle (ahead, neutral, astern; it stays where it is left) and a joystick (the rudder;
// it springs back) on the screen steer the boat themselves (ui/10d-helm.js). Touching them at sea takes over from a route or Autonav.
// The clock is the game's own (one for every player, the user 03.10.2026, so the helm cannot slow it): the boat moves every tick
// (200 ms) by the seconds that have passed at her own pace (boatRate, below), by the manoeuvring model (16b-dyn.js dynHelm) with the
// engine, the load and the turn below, burns fuel by fuelLph, and runs aground by groundCheck like the simulation. Slow near a harbour, «Fortøy» moors her; in port
// «Kast loss» lets go with the hand on the helm. S.helm = {on, thr (-1..1, the revolutions asked for), rud (-1..1), v (kn, negative
// astern), yaw (rad a game second)}; it is saved with S, so nothing new goes on it.
// HELM: t the wall time of the last helm step (ms), so the pose between ticks follows on; nm the distance for the tattoos; sh the shaft
// (shaftStep), par her hull as loaded (helmPar), tb and ts the bow and the stern thruster asked for (-1..1), pace her own pace (boatRate;
// null: the clock's), away the page hidden (helmHidden), lock the course lock (helmLock). None of it is saved: after a load the engine runs
// as the lever stands, the thrusters are still and the lock is off
const HELM = {t:0, nm:0, sh:null, par:null, tb:0, ts:0, pace:null, away:false, lock:null};
// the engine, the thrusters and the course lock let go: another hand, or none
function helmIdle(){ HELM.sh = null; HELM.tb = 0; HELM.ts = 0; HELM.lock = null; }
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
// ---- her own pace under the hand (S2 of docs/planer/styr-selv.md, 22.12.2026; Jonas: «Jeg mener fortsatt at båtene må kunne gå "like
// fort" som de gjør i dag, men det må gå ant å kontrollere båten til å fra kai på en kontrollert og realistisk måte uansett. Det må jo
// også være en følelse av å bygge fart») ----
// The world's clock runs six times real time for everyone (simRate), and Autonav's boat with it. Under the hand she goes at a pace of
// her own: real time when slow and always astern, the clock's from 0.8 of the speed she can make now, smoothly between. The model is
// reckoned in game seconds, so only how fast it is played changes: her turn, her stop and her drift are the same in metres. boatRate is
// for what shows or carries her own movement; whatever is the clock's (the minutes, the tide, the other boats, the work) has simRate.
// - kn, lo, hi: real time up to four knots, or 0.35 of top speed on the slow ones; the clock's at hi of the speed she can make;
// - up, down: how fast it goes up and down with her speed, a real second: she gathers way (V1: a quarter a second), and it slides down
//   from the clock's when the hand takes her from Autonav (free: back up to it when Autonav takes her);
// - yaw: under the rudder she never turns faster on the screen than this (rad a real second) but where she does in real time. At six
//   times the clock half a second is three of hers, and nobody could hold a course; weighed by the rudder (rud: the whole of it from a
//   tenth), so the sea that swings her about with the rudder amidships takes no speed from her; open and shut as up and down
const PACE = {kn:4, lo:0.35, hi:0.8, up:0.25, down:2.5, free:1, yaw:0.2, rud:0.1, open:0.3, shut:5};
function boatRate(){ return HELM.pace ? HELM.pace.r : simRate(); }
// the pace for the speed u (m/s, negative astern), with the top speed and the speed she can make now (cap: the sea, the load, shallow
// water), R the clock's
function paceAt(u, top, cap, R){
  if (!(R > 1)) return R;
  const lo = Math.min(PACE.kn * KN_MS, PACE.lo * top), hi = Math.max(1.25 * lo, PACE.hi * Math.min(top, cap)), x = clamp((u - lo) / (hi - lo), 0, 1);
  return 1 + (R - 1) * x * x * (3 - 2 * x);
}
// q = {v the pace by her speed, w the most her turn leaves, r the pace}, dt real seconds on; T paceAt's, yr her turn (rad a game second)
function paceStep(q, dt, T, yr, rud, R){
  const W = clamp(PACE.yaw / Math.max(1e-6, Math.abs(yr) * Math.min(1, Math.abs(rud) / PACE.rud)), Math.min(1, R), R);
  q.v = T > q.v ? Math.min(T, q.v + PACE.up * dt) : Math.max(T, q.v - PACE.down * dt);
  q.w = W > q.w ? Math.min(W, q.w + PACE.open * dt) : Math.max(W, q.w - PACE.shut * dt);
  q.r = Math.min(q.v, q.w); return q;
}
// the hand's boat dt real seconds on (dynTick, half a second at a time after a stall): moved at the pace the screen has carried her at
// since the last tick, then the pace for the next (no leap between them)
function helmRun(d, dt){
  const b = S.boat, R = simRate();
  for (let left = dt; left > 1e-6 && helmOn(); left -= 0.5){
    if (HELM.lock){ lockRun(d, Math.min(0.5, left)); continue; }
    const s = Math.min(0.5, left), top = BOAT.vmax * KN_MS, at = () => paceAt(d.u, top, DYN.env ? DYN.env.cap : top, R);
    if (!HELM.pace){ const r = at(); HELM.pace = {v:r, w:R, r}; }
    dynHelm(d, s * HELM.pace.r); if (helmOn()) paceStep(HELM.pace, s, at(), d.r, S.helm.rud, R);
  }
  // the page hidden and the way off her: nobody is at the helm (helmHidden)
  if (HELM.away && helmOn() && Math.abs(d.u) < 0.3) helmLeave();
}
// Autonav has her again: the pace slides back to the clock's, and is the clock's from there on
function paceFree(dt){ const q = HELM.pace, R = simRate(); if (!q) return; q.r = Math.min(R, q.r + PACE.free * dt); q.v = q.w = q.r; if (q.r >= R - 1e-9) HELM.pace = null; }
// her speed (knots) in the others' time, for what carries her on between two reports and meets her with them (ui/10h-world.js, sjvOwn)
function seenKn(b = S.boat){ return HELM.pace && b === S.boat ? (b.v || 0) * HELM.pace.r / simRate() : b.v || 0; }
function helmCan(){ const b = S.boat; return !!(S.settings && S.settings.manual) && (['sailing', 'idle'].includes(b.status) || trwHelm(b)) && !b.gop && !trwDeck(b) && !sleepAlone(); }   // (trwHelm: she tows, and the trawl follows her, 10f-trawl.js)
// the controls were touched: the hand takes the helm (from a route, Autonav or lying still), at the speed she has
function helmTake(){
  vesselWake();   // (at rest after a fault, 03-simulation.js vesselTry)
  const b = S.boat, had = helmOn(); if (!helmCan()) return false;   // (had: the hand has her already; after a route it has not, whatever S.helm.on was left at)
  if (b.anch){ weighAnchor(); toast(gL('Hiver ankeret først.', 'Weighing the anchor first.')); return false; }   // (06e-anchor.js: the helm when it is up)
  if (S.plan){ S.plan = null; log('Du tok roret. Ruta er stoppet.', 'You took the helm. The route is stopped.'); }
  if (!S.helm) S.helm = {on:false, thr:0, rud:0, v:0, yaw:0};
  const h = S.helm;
  // (from Autonav at the clock's pace, which slides down to her own; from lying still at her own at once, helmRun)
  const way = b.status === 'sailing' || !!b.slep;
  if (!had && !HELM.pace && way){ const R = simRate(); HELM.pace = {v:R, w:R, r:R}; }
  if (!had){ const v = way ? b.v || 0 : 0, u = b.dyn ? b.dyn.u : 0; h.on = true; h.v = u < 0 && Math.abs(u + v * KN_MS) < 0.01 ? -v : v; h.thr = helmLever(helmPar(b, dynCalOf(b)), h.v * KN_MS); h.rud = 0; h.yaw = 0; helmIdle(); }
  b.status = 'sailing'; b.fishUntil = null; HELM.t = Date.now();
  return true;
}
function helmOff(){ if (S.helm){ S.helm.on = false; S.helm.thr = 0; S.helm.rud = 0; S.helm.v = 0; S.helm.yaw = 0; } helmIdle(); }
// ---- the orders (S3 of docs/planer/styr-selv.md, 23.12.2026; Jonas: «gass til høyre og ror til venstre på mobil», a keyboard and the
// PS5's and the Xbox' controllers) ----
// The finger (ui/10d-helm.js), the keys and a controller (ui/10z-kontroll.js) all give the same orders, here, so she moves the same whatever
// gives them. Each takes the helm first (helmTake).
// - the telegraph: nine steps, −4 full astern to 4 full ahead (HELM_STEPS), 0 stop;
// - the wheel: notches of five degrees, −7 hard to port to 7 hard to starboard, as a helmsman gets it called. It stays where it is let go,
//   and a notch is its dead zone round the middle: a rudder a hair off it would hold her pace down for good (paceStep, PACE.rud);
// - the thrusters: only while held, and only what she has (VESSELS thrusters: 1 the bow's, 2 the stern's as well)
const HELM_TEL = [0, HELM_STEPS.meget, HELM_STEPS.sakte, HELM_STEPS.halv, HELM_STEPS.full], HELM_NOTCH = 7;
const telThr = i => Math.sign(i) * HELM_TEL[Math.min(4, Math.abs(i))];
// where the lever stands: the step nearest to it (between two after Autonav, helmLever)
function telAt(thr){ let k = 0; for (let i = -4; i <= 4; i++) if (Math.abs(telThr(i) - thr) < Math.abs(telThr(k) - thr) - 1e-9) k = i; return k; }
function helmOrder(i){ if (!helmTake()) return false; S.helm.thr = telThr(clamp(Math.round(i), -4, 4)); if (S.helm.thr < 0) helmUnlock(); return true; }
function helmStepBy(k){ if (!helmTake()) return false; const t = S.helm.thr; let i = k > 0 ? -4 : 4; while (Math.abs(i + k) <= 4 && (k > 0 ? telThr(i) <= t + 1e-9 : telThr(i) >= t - 1e-9)) i += k; return helmOrder(i); }
const wheelAt = () => S.helm ? Math.round(S.helm.rud * HELM_NOTCH) : 0;
function helmWheel(n){ if (!helmTake()) return false; helmUnlock(); S.helm.rud = clamp(Math.round(n), -HELM_NOTCH, HELM_NOTCH) / HELM_NOTCH || 0; return true; }
function helmWheelBy(k){ if (!helmTake()) return false; helmUnlock(); return helmWheel(wheelAt() + k); }
const helmThrusters = () => (VESSELS[S.boat.type] || {}).thrusters || 0;
function helmSide(bow, stern){ const n = helmOn() ? helmThrusters() : 0; HELM.tb = n > 0 ? clamp(bow || 0, -1, 1) : 0; HELM.ts = n > 1 ? clamp(stern || 0, -1, 1) : 0; }
// ---- the course lock (S3) ----
// Holds her bow on a true course by the wheel, as a small boat's autopilot does, while the telegraph is the hand's: she goes at the world's
// pace, as Autonav (V1), and the wheel, the engine astern or no steerage way takes it off. Land, shallows or ice within look game seconds
// ahead (ten seconds on the screen) take it off too, and it is said: it holds a course and looks out for nothing else.
// - kn: the way (knots) it needs, off once the engine is stopped and she is slower; h: the wheel is looked at this often (game s);
// - the wheel from the course's error and her turn, with Nomoto's K and T at the way she has, as Autonav's (dynAuto), and what a steady
//   wind asks for besides (ki: a share of the loop's own pace; imax: ten degrees of it at most);
// - lost: the wheel hard over this long (game s) while her bow does not come round (turn: rad a game second) and she cannot hold it: a small
//   boat dead slow in a gale is blown off whatever the wheel does, and a lock that stands «on» while she is, is worse than none
const LOCK = {kn:1, h:0.4, look:60, ki:0.12, imax:10 / 35, lost:30, turn:0.002};
const helmLocked = () => !!HELM.lock && helmOn();
const lockHd = (q, p) => (q.kurs - gridGamma(p)) * Math.PI / 180;
// off (the wheel amidships): the pace slides down from the clock's to her own (paceStep)
function helmUnlock(why){
  if (!HELM.lock) return; HELM.lock = null; if (!helmOn()) return; S.helm.rud = 0; if (!HELM.pace){ const R = simRate(); HELM.pace = {v:R, w:R, r:R}; }
  if (why){ log(why.no, why.en, 'nav'); if (typeof toast === 'function') toast(gL(why.no, why.en)); }
}
// on at the course she has, or off (on: false; no argument: the other of the two); false when it could not be put on
function helmLock(on){
  if (on == null) on = !helmLocked(); if (!on){ helmUnlock(); return true; }
  const no = (n, e) => { if (typeof toast === 'function') toast(gL(n, e)); return false; };
  // (asked before the helm is taken: a lock she cannot have does not stop her route either)
  const b = S.boat, had = helmOn(), v = b.status !== 'sailing' ? 0 : had ? S.helm.v : b.dyn && b.dyn.u < 0 ? -b.v : b.v;
  if (!(v >= LOCK.kn) || had && S.helm.thr < 0) return no('Kurslåsen trenger minst én knop forover.', 'The course lock needs at least one knot ahead.');
  const q = {kurs:Math.round(trueDeg(b.heading, b.pos)) % 360, i:0, chk:0, lost:0}, a = lockAhead(q, v * KN_MS); if (a) return no(a.no + '. Kurslåsen går ikke på.', a.en + '. The course lock stays off.');
  if (!helmTake()) return false; helmUnlock(); HELM.lock = q; return true;
}
function helmLockBy(k){ if (!helmLocked()) return false; HELM.lock.kurs = ((HELM.lock.kurs + k) % 360 + 360) % 360; HELM.lock.chk = 0; HELM.lock.lost = 0; return true; }
// what lies ahead of her on the locked course, u m/s: {no, en} or null. While she turns onto it her bow's own way counts only as far as
// she needs for the turn, so she can be turned off a shore; half her beam and three metres to each side
function lockAhead(q, u){
  const b = S.boat, B = BOAT.beam || 3, L = BOAT.len || 10, hd = lockHd(q, b.pos), err = Math.abs(dynAng(b.heading, hd));
  // (a few metres at a time and asked as she is asked herself where she runs aground (dynHelm): the land and the thin breakwaters first, since
  // groundCheck lets a harbour's own shore be (its fairways are dredged), and then the depth with her squat. Without it she ran onto
  // the shore in Finnsnes with the lock on and no word of it, tests/helmtest.py)
  const P = helmPar(b, dynCalOf(b)), sq = dynSquat(P, u, !!(DYN.env && DYN.env.narrow));
  const ray = (a, m) => { const s = Math.sin(a), c = Math.cos(a); for (const o of [0, B / 2 + 3, -B / 2 - 3]){ const n = Math.max(1, Math.ceil(m / (o ? 10 : 5))), at = i => ({x:b.pos.x + (c * o + s * m * i / n) / 1000, y:b.pos.y + (s * o - c * m * i / n) / 1000});
    for (let i = 1, p = at(0); i <= n; i++){ const p1 = at(i); let g = null, land = false; try { land = isLand(p1) || coastSegHit(p, p1); g = land ? p1 : groundCheck(p, p1, sq); } catch (e){}
      if (g) return {m:dist(b.pos, g) * 1000, ice:!!g.ice, land:land || !!g.shore}; p = p1; } } return null; };
  const g = ray(hd, L / 2 + u * LOCK.look) || (err > 0.15 ? ray(b.heading, 2 * L + u * 10) : null); if (!g) return null;
  const w = g.ice ? ['Is', 'Ice'] : g.land ? ['Land', 'Land'] : ['Grunne', 'Shallows'], m = Math.max(10, Math.round(g.m / 10) * 10);
  return {no:w[0] + ' forut, ' + m + ' m', en:w[1] + ' ahead, ' + m + ' m'};
}
// the wheel for the course (-1..1), h game seconds on
function lockWheel(q, d, P, cal, h){
  const N = cal.nom, u = Math.abs(d.u), us = clamp(u, N[0].u, N[N.length - 1].u); let j = 1; while (j < N.length - 1 && N[j].u < us) j++;
  const f = (us - N[j - 1].u) / Math.max(1e-6, N[j].u - N[j - 1].u), T = N[j - 1].T + (N[j].T - N[j - 1].T) * f, K = (N[j - 1].K + (N[j].K - N[j - 1].K) * f) * Math.max(u, 0.5 * N[0].u) / us;
  const w = Math.min(1.2 / T, 0.6), kp = w * w * T / K / DYN_RUD, kd = Math.max(0, (2 * w * T - 1) / K) / DYN_RUD, e = dynAng(d.psi, lockHd(q, S.boat.pos));
  if (Math.abs(e) < 0.2) q.i = clamp(q.i + LOCK.ki * w * kp * e * h, -LOCK.imax, LOCK.imax);
  return clamp(kp * e - kd * d.r + q.i, -1, 1);
}
// s real seconds on under the lock (helmRun): the wheel looked at several times a tick, at the clock's pace
function lockRun(d, s){
  const b = S.boat, cal = dynCalOf(b), P = helmPar(b, cal);
  for (let g = s * boatRate(); g > 1e-6 && helmLocked();){ const h = Math.min(LOCK.h, g); g -= h; const q = HELM.lock, w = S.helm.rud = lockWheel(q, d, P, cal, h); q.lost = Math.abs(w) > 0.97 && d.r * w < LOCK.turn ? q.lost + h : Math.max(0, q.lost - h); dynHelm(d, h); }
  if (!helmLocked()) return;
  paceFree(s); const q = HELM.lock, u = d.u;
  if (!S.helm.thr && u < LOCK.kn * KN_MS) return helmUnlock({no:'Kurslåsen er av: hun har ikke styrefart.', en:'The course lock is off: she has no steerage way.'});
  if (q.lost > LOCK.lost) return helmUnlock({no:'Kurslåsen er av: hun klarer ikke å holde kursen i denne farten.', en:'The course lock is off: she cannot hold the course at this speed.'});
  if ((q.chk -= s) <= 0){ q.chk = 1; const a = lockAhead(q, Math.max(0, u)); if (a) helmUnlock({no:a.no + '. Kurslåsen er av.', en:a.en + '. The course lock is off.'}); }
}
// Nobody at the helm any more: the game was closed or slept with the hand on it (the minute step, lieDrift), or the page is hidden and
// she has lost her way (helmRun). The engine in neutral, and she lies and drifts by the rules for a boat lying still (16b-dyn.js lieDrift)
function helmLeave(){
  const b = S.boat; if (b.slep){ trwFree(); return; }   // (with the trawl out she goes on towing by herself, 10f-trawl.js)
  helmOff(); HELM.pace = null; b.status = 'idle'; b.v = 0;
  log('Ingen står ved roret. Motoren går i fri, og båten driver.', 'Nobody is at the helm. The engine is in neutral, and the boat drifts.', 'nav');
}
// the page hidden (ui/08-actions.js, before the save): the rudder amidships and the engine in neutral at once, and she runs on with the
// way she has. She is not taken again when the page is back: the lever stands in neutral till the hand moves it
function helmHidden(hid){ HELM.away = !!hid; if (hid && S) helmSlip(); }
// nobody's hand on the controls (the page hidden, or the controller that steered gone): the engine in neutral, the rudder amidships, the
// thrusters still and the course lock off; she glides on with the way she has
function helmSlip(){ HELM.tb = 0; HELM.ts = 0; if (!helmOn()) return; helmUnlock(); if (S.boat.slep){ trwFree(); return; } S.helm.thr = 0; S.helm.rud = 0; }
// one step of dt real seconds, as a tick has it (the tests)
function helmStep(dt){
  // the manoeuvring model (16b-dyn.js) moves her with the throttle and the rudder, in game seconds
  const b = S.boat, h = S.helm; HELM.t = Date.now();
  if (b.fuel <= 0){ b.fuel = 0; b.status = 'adrift'; b.v = 0; h.v = 0; log('Tom for drivstoff. Båten driver.', 'Out of fuel. The boat is adrift.'); return; }
  DYN.on = true; const d = dynState(b); DYN.b = b; helmRun(d, Math.min(dt, 20));
}
// where she is between ticks: on along her course at her speed, turning at her rate
function helmPose(frac){
  if (dynLive()) return dynLivePose(frac);
  const b = S.boat, h = S.helm, s = Math.min(0.5, (Date.now() - HELM.t) / 1000) * boatRate(), hd = b.heading + h.yaw * s, d = h.v * NM / 3600 * s * gridScale(b.pos);
  return {p:{x:b.pos.x + Math.sin(hd) * d, y:b.pos.y - Math.cos(hd) * d}, hd, frac};
}
// the places to lie within r km of p, nearest first: a harbour (its berth or its harbour point), Father's naust or a rorbu's quay
// (07d-rorbu.js; Jonas 05.10.2026: «Det må også være mulig å fortøye i kaia, for å hvile»): [{id, name, x, y (where the way there
// ends), d, berth, kind}]. All of them, so the dock can offer the plant a few hundred metres off and not only the rorbu she just left
// (tilbakemelding #23)
function moorAll(p, r){
  const t = S.boat.type || 'skiff', out = [];
  const take = (id, name, at, d, berth, kind) => { if (d < r) out.push({id, name, x:at.x, y:at.y, d, berth, kind}); };
  for (const q of PORTS){ if (dist(p, q.p) > r + 0.5 || !portFits(q, t) || yardSmall(q, t)) continue; const bp = berthPose(q.id, t); take(q.id, q.name, q.p, bp ? Math.min(dist(p, bp), dist(p, q.p)) : dist(p, q.p), undefined, 'port'); }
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
  S.helm = {on:true, thr:0, rud:0, v:0, yaw:0, berth:true}; helmIdle(); HELM.pace = null; return true;
}
// when the lines are in (vesselStep): she starts from where she lay, not from the harbour point
function helmCastDone(pid, kind){
  const h = S.helm; if (!h || !h.berth) return; h.berth = false;
  const b = S.boat, bp = berthPose(pid, b.type || 'skiff', kind) || berthPose(pid, b.type || 'skiff'); if (bp){ b.pos = {x:bp.x, y:bp.y}; b.heading = bp.hd; }
  HELM.t = Date.now();
}
