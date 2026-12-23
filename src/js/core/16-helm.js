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
// null: the clock's), away the page hidden (helmHidden), lock the course lock (helmLock), keel and sit her keel on the bottom (helmKeel), rk the
// rocks near her (helmRocks), warn what she is about to touch (helmWatch), look the real seconds to the next look, push the
// steps left since another boat shoved her (sjvNudge) and err the last error met in them. None of it is saved: after a load the engine runs
// as the lever stands, the thrusters are still and the lock is off
const HELM = {t:0, nm:0, sh:null, par:null, tb:0, ts:0, pace:null, away:false, lock:null, keel:null, sit:null, rk:null, warn:null, look:0, push:0, err:null};
// the engine, the thrusters and the course lock let go: another hand, or none
function helmIdle(){ HELM.sh = null; HELM.tb = 0; HELM.ts = 0; HELM.lock = null; HELM.keel = null; HELM.sit = null; HELM.warn = null; HELM.look = 0; HELM.push = 0; }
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
  if (helmOn()) helmWatch(d, helmPar(b, dynCalOf(b)), dt);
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
      if (g) return {m:dist(b.pos, g) * 1000, ice:!!g.ice, land}; p = p1; } } return null; };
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
// ---- the land, the bottom and the rocks under the hand (S4 of docs/planer/styr-selv.md, 23.12.2026; Jonas: «dybderegler og varsler») ----
// Autonav keeps off them by its line. The hand's boat meets them with her whole hull, after every step of the model (dynHelm), in three
// steps: a warning before (helmWatch), a scrape, and aground. Over TOUCH.hard knots straight into it she runs aground (01-world.js
// runAground, and «flytt ut» after it); slower she stays afloat, whatever she met:
// - the land (helmLand) takes the speed into it and gives none back, with a little friction along it, so she glides along a shore and can
//   always back off. She is put out of it at TOUCH.push m/s, never in a leap (a berth can lie a metre inside the coast as it is mapped);
// - the bottom (helmKeel) holds her by the keel, three points of it: harder the further up she drives (in0 of the engine's full thrust as
//   she touches, in1 more a metre up; at one and a half she stands still, and wall more a metre when over TOUCH.deep m of her is in it),
//   and hardly at all on the way out (out), so the engine she drove on with takes her off. Over 3 knots with deep m in it she is aground;
// - the rocks (helmRocks) are TOUCH.rock m round, as sea marks are. Not in a harbour, as groundCheck has it.
// A knot and more into it scratches the paint (16c-hull.js hullHit), under a knot nothing does her harm. The numbers are ours
const TOUCH = {hard:3, push:0.7, in0:0.3, in1:3, out:0.04, deep:0.5, wall:8, rock:3, keel:[0.42, 0, -0.45], gap:3};
// the hull's points against land, quays and piers: DYN_HULL's seven, and between them on a long hull so no two lie more than TOUCH.gap m
// apart (the head of a breakwater went in between them on a side of 34 m). Fractions of her length and beam
function helmPts(P){
  const k = P.L + '|' + P.B; if (helmPts.k === k) return helmPts.v;
  const D = DYN_HULL, ring = [0, 1, 3, 5, 6, 4, 2].map(i => D[i]), v = D.slice();
  ring.forEach((a, i) => { const b = ring[(i + 1) % ring.length], n = Math.ceil(Math.hypot((b[0] - a[0]) * P.L, (b[1] - a[1]) * P.B) / TOUCH.gap); for (let j = 1; j < n; j++) v.push([a[0] + (b[0] - a[0]) * j / n, a[1] + (b[1] - a[1]) * j / n]); });
  helmPts.k = k; return helmPts.v = v;
}
// from a point on land (m) to the water: {e, n (east, north), m} by the mean way to the water on the nearest ring that has some, or null
// (all land for 32 m). Where the water lies on both sides, a thin breakwater, the way to her middle (mx, mz)
function landOut(x, z, mx, mz){
  const dry = (e, n) => isLand({x:(x + e) / 1000, y:(z - n) / 1000});
  for (const r of [0.5, 1, 2, 4, 8, 16, 32]){
    let e = 0, n = 0, k = 0; for (let i = 0; i < 16; i++){ const a = i * Math.PI / 8, x1 = Math.sin(a), y1 = Math.cos(a); if (!dry(x1 * r, y1 * r)){ e += x1; n += y1; k++; } }
    if (!k) continue;
    let l = Math.hypot(e, n); if (l < 0.5){ e = mx - x; n = z - mz; l = Math.hypot(e, n) || 1; } e /= l; n /= l;
    let lo = 0, hi = r; if (dry(e * r, n * r)) return {e, n, m:r}; for (let i = 0; i < 5; i++){ const m = (lo + hi) / 2; if (dry(e * m, n * m)) lo = m; else hi = m; }
    return {e, n, m:hi};
  }
  return null;
}
// one step s (game seconds) against the land; true: hard aground
function helmLand(b, d, P, s, pts){
  // (nothing of the coast within reach of her: most of the time. −1: no fine coast there, and the coarse is asked point by point)
  const R = P.L / 2 + P.B / 2 + 2; if (coastDistM({x:d.X / 1000, y:d.Y / 1000}, R) >= R && !harbourNear(d.X, d.Y)) return false;
  const c = Math.cos(d.psi), sn = Math.sin(d.psi); let hit = null, left = TOUCH.push * s;
  for (const [fx, fy] of pts){
    const xc = fx * P.L, yc = fy * P.B, X = d.X + xc * sn + yc * c, Z = d.Y - (xc * c - yc * sn); if (!isLand({x:X / 1000, y:Z / 1000})) continue;
    const w = landOut(X, Z, d.X, d.Y); if (!w) continue;
    const vn = (d.u - d.r * yc) * (w.e * sn + w.n * c) + (d.v + d.r * xc) * (w.e * c - w.n * sn); if (-vn >= TOUCH.hard * KN_MS) return true;
    const q = dynHit(d, P, xc, yc, w.e, w.n, 0), m = Math.min(left, w.m + 0.02); d.X += w.e * m; d.Y -= w.n * m; left -= m;
    if (q){ const E = 0.5 * q.vn * q.vn / q.den; if (!hit || E > hit.E) hit = {E, kn:-q.vn / KN_MS, k:'land'}; }
  }
  if (hit) dynBlow(b, hit);
  return false;
}
// where the bottom is not asked: a dredged harbour, as groundCheck and Autonav have it (harbDeep, where the game has it, says no where the
// chart's own depths hold in the harbour: steg 288)
const helmDredged = p => typeof harbDeep === 'function' ? harbDeep(p) : inHarbour(p);
// the least depth (m, at chart datum, as depthNav has it) along her keel: {h, f (which of TOUCH.keel), x, z}. The points on land are the
// land's; with bed the ones that lie in a dredged harbour are left out too
function keelDeep(d, L, bed){
  const c = Math.cos(d.psi), sn = Math.sin(d.psi), q = {h:Infinity, f:0, x:d.X, z:d.Y};
  for (const f of TOUCH.keel){ const x = d.X + f * L * sn, z = d.Y - f * L * c, p = {x:x / 1000, y:z / 1000}, h = depthNav(p); if (h && h < q.h && !(bed && helmDredged(p))){ q.h = h; q.f = f; q.x = x; q.z = z; } }
  return q;
}
// one step s against the bottom; true: hard aground. HELM.keel is where she came from when she touched, {x, z} 200 m back along her way (m), back when she went astern:
// towards it the bottom hardly holds, however flat it is where she stands, so the way she came is always open. HELM.sit is how deep her
// keel stood in it when the hand took her (a tide gone out, a berth the map has shallow): that much she is let off
function helmKeel(b, d, P, s, narrow){
  const q = keelDeep(d, P.L, true), in1 = Math.max(0, BOAT.draft + dynSquat(P, d.u, narrow) - q.h - tideCD(S.t / 60)); HELM.sit = HELM.sit == null ? in1 : Math.min(HELM.sit, in1);
  const pen = in1 - HELM.sit; if (!(pen > 0)){ HELM.keel = null; return false; }
  // the way she goes there, and how much of it is further on: up the shoal, and not back where she came from
  const c = Math.cos(d.psi), sn = Math.sin(d.psi), v = d.v + d.r * q.f * P.L, vE = d.u * sn + v * c, vN = d.u * c - v * sn, sp = Math.hypot(vE, vN);
  if (!HELM.keel && sp < 0.1){ HELM.sit += pen; return false; }   // (she lies still and the tide goes out)
  if (sp < 1e-6) return false;
  const D = (x, z) => depthNav({x:(q.x + x) / 1000, y:(q.z + z) / 1000}) || 0, gE = D(6, 0) - D(-6, 0), gN = D(0, -6) - D(0, 6), g = Math.hypot(gE, gN), fresh = !HELM.keel; if (fresh) HELM.keel = {x:d.X - vE / sp * 200, z:d.Y + vN / sp * 200, back:d.u < 0};
  const hE = HELM.keel.x - d.X, hN = d.Y - HELM.keel.z, home = (vE * hE + vN * hN) / (Math.hypot(hE, hN) || 1) / sp, up = Math.min(g > 0.02 ? clamp(-(vE * gE + vN * gN) / g / sp, 0, 1) : 1, clamp(1 - 3 * home, 0, 1));
  if (fresh && up * sp >= TOUCH.hard * KN_MS || pen > TOUCH.deep && up > 0 && sp >= TOUCH.hard * KN_MS) return true;
  if (fresh && sp >= KN_MS) dynBlow(b, {E:0.5 * P.mx * sp * sp, kn:Math.min(sp / KN_MS, 2.9), k:'bunn'});
  const F = TOUCH.out + (Math.min(1.5, TOUCH.in0 + TOUCH.in1 * pen) + TOUCH.wall * Math.max(0, pen - TOUCH.deep) - TOUCH.out) * up, k = Math.max(0, 1 - F * P.Tmax / P.mx * s / sp); d.u *= k; d.v *= k; d.r *= k;
  return false;
}
// the rocks within 60 m of her hull, looked up again when she has moved 40 m
function helmRockList(d, L){
  const k = HELM.rk; if (k && k.ver === MARKS.ver && k.L === L && Math.hypot(d.X - k.x, d.Y - k.z) < 40) return k.v;
  const R = (L / 2 + 60) / 1000, x = d.X / 1000, y = d.Y / 1000, v = rocksIn(x - R, y - R, x + R, y + R).filter(q => Math.abs(q[0] - x) < R && Math.abs(q[1] - y) < R && !inHarbour({x:q[0], y:q[1]}));
  HELM.rk = {ver:MARKS.ver, L, x:d.X, z:d.Y, v}; return v;
}
function helmRocks(b, d, P, s){
  for (const q of helmRockList(d, P.L)){
    const x = q[0] * 1000, z = q[1] * 1000; if (Math.hypot(x - d.X, z - d.Y) > P.L * 0.6 + TOUCH.rock + 2) continue;
    const I = sjvSatC(sjvHullPts(d.X, d.Y, d.psi, P.L, P.B), x, z, TOUCH.rock); if (!I) continue;
    I.d = Math.min(I.d, TOUCH.push * s); const im = sjvImpulse(d, P, I, 0, 0, 0, 1); if (!im) continue;
    if (im.kn >= TOUCH.hard) return true; dynBlow(b, {E:im.E, kn:im.kn, k:'skjær'});
  }
  return false;
}
// one step s of the hand's boat against all of it (dynHelm); true: she ran aground. (a tile not in yet: nothing there, as in open water)
function helmGround(b, d, P, s, narrow, pts){ try { return helmLand(b, d, P, s, pts) || helmKeel(b, d, P, s, narrow) || helmRocks(b, d, P, s); } catch (e){ HELM.err = e; return false; } }
// ---- the warning: what she is about to touch (S4; Jonas: «varsler») ----
// Twice a real second the way she is on is looked along, as it curves, WATCH.look real seconds ahead (astern when she goes astern): from
// her stem, half her beam and a metre to each side, for the land; from her keel for the bottom with less than WATCH.keel m under it; and
// her whole length against the rocks. In a turn, or when she sets to one side, her shoulders and her quarters are looked from as well: a
// long stern swings out on to what the bow went clear of. HELM.warn = {k 'land', 'grunn' or 'skjær', m to it, s real seconds, w the
// least water under the keel on the way there (m; null: over WATCH.say), back, lvl 1 yellow or 2 red: WATCH.red seconds or her keel on
// the bottom, on: it is on the bottom} or null. The screen shows it (ui/10d-helm.js) and it is heard (ui/10e-sound.js). Nothing is said of
// a quay or a pier (V2: «Vi trenger ikke med hjelp»), nor of the land behind one: the look ends at it. Ten seconds is the least there
// should be at «Sakte». keep: how long it stands after the last look that had it, so it does not blink along an uneven shore
const WATCH = {look:15, red:6, every:0.5, keel:0.3, say:3, kn:0.3, keep:2, turn:0.05};
function helmAhead(d, P){
  const sp = Math.hypot(d.u, d.v), r = boatRate(), E = DYN.env || {}, need = BOAT.draft + dynSquat(P, d.u, E.narrow), tide = tideCD(S.t / 60), back = d.u < 0, L = P.L;
  const now = keelDeep(d, L).h + tide - need; if (HELM.keel) return {k:'grunn', m:0, s:0, w:Math.max(0, now), back:HELM.keel.back, lvl:2, on:true};
  if (sp < WATCH.kn * KN_MS) return null;
  const T = WATCH.look * r, n = clamp(Math.ceil(T * sp / 3), 8, 60), h = T / n, f = back ? -0.5 : 0.5, wd = P.B / 2 + 1, cx = E.cm ? E.cx : 0, cy = E.cm ? E.cy : 0;
  const wide = Math.abs(d.r) * T > WATCH.turn || Math.abs(d.v) + Math.hypot(cx, cy) > 0.1 * Math.abs(d.u), x0 = d.X / 1000, y0 = d.Y / 1000, R = (T * sp + L) / 1000;
  // the points looked from ([ahead, to starboard] m); stem: the look ends when that one meets a quay
  const pts = [[f * L, 0], [f * L, wd], [f * L, -wd]]; if (wide) for (const a of back ? [0.3, 0] : [0.3, 0, -0.45]) pts.push([a * L, wd], [a * L, -wd]);
  const keel = wide ? TOUCH.keel : [back ? -0.45 : 0.42], at = (X, Y, c, s, q) => ({x:(X + q[0] * s + q[1] * c) / 1000, y:(Y - q[0] * c + q[1] * s) / 1000});
  // (no coast within reach: only the depth and the rocks are looked at, as out at sea)
  const m0 = R * 1000 + 20, dry = coastDistM({x:x0, y:y0}, m0) < m0, O = dry ? dynObsNear(d.X, d.Y, Math.min(T * sp, 150) + L) : null, K = rocksIn(x0 - R, y0 - R, x0 + R, y0 + R).filter(q => Math.hypot(q[0] - x0, q[1] - y0) < R && !inHarbour({x:q[0], y:q[1]}));
  let X = d.X, Y = d.Y, psi = d.psi, c = Math.cos(psi), s = Math.sin(psi), w = now; const pre = pts.map(q => at(X, Y, c, s, q)), live = pre.map(p => dry && !dynInside(O, p.x * 1000, p.y * 1000));
  const hit = (k, i) => { const t = i * h / r; return {k, m:Math.round(i * h * sp), s:t, w:w < WATCH.say ? Math.max(0, w) : null, back, lvl:t <= WATCH.red ? 2 : 1, on:false}; };
  for (let i = 1; i <= n; i++){
    X += (d.u * s + d.v * c + cx) * h; Y -= (d.u * c - d.v * s - cy) * h; if (Math.abs(psi - d.psi) < Math.PI / 2){ psi += d.r * h; c = Math.cos(psi); s = Math.sin(psi); }
    for (let j = 0; j < pts.length; j++){ if (!live[j]) continue;
      const p = at(X, Y, c, s, pts[j]); if (dynInside(O, p.x * 1000, p.y * 1000) || onUnitGround(p)){ if (!j) return null; live[j] = false; continue; }   // (a quay or a pier: hers to see)
      if (isLand(p) || coastSegHit(pre[j], p)) return hit('land', i);
      pre[j] = p; }
    for (const a of keel){ const p = at(X, Y, c, s, [a * L, 0]), q = depthNav(p); if (q && !helmDredged(p)){ const u = q + tide - need + (HELM.sit || 0); if (u < w) w = u; if (u < WATCH.keel) return hit('grunn', i); } }
    for (const q of K){ const dx = q[0] * 1000 - X, dz = q[1] * 1000 - Y, a = clamp(dx * s - dz * c, -0.5 * L, 0.5 * L); if (Math.hypot(dx - a * s, dz + a * c) < wd + TOUCH.rock) return hit('skjær', i); }
  }
  return null;
}
// dt real seconds on (helmRun): the look when it is due
function helmWatch(d, P, dt){
  if ((HELM.look -= dt) > 0) return; HELM.look = WATCH.every; let q = null; try { q = helmAhead(d, P); } catch (e){ HELM.err = e; }
  if (q){ q.t = 0; q.at = Date.now(); } else if (HELM.warn && (HELM.warn.t += WATCH.every) < WATCH.keep && Math.hypot(d.u, d.v) > WATCH.kn * KN_MS) return;
  HELM.warn = q;
}
// the warning that stands now (none while the game is not run: the page hidden, another device at the helm), and its words: [what, how
// far, what more]
const helmWarn = () => helmOn() && HELM.warn && Date.now() - HELM.warn.at < 3000 ? HELM.warn : null;
function helmWarnSay(q){
  const m = q.m >= 100 ? Math.round(q.m / 10) * 10 : q.m, W = {land:['Land', 'Land'], grunn:['Grunt', 'Shallow'], 'skjær':['Skjær', 'Rock']}[q.k], keel = q.w == null ? null : [fmtC(q.w, 1) + ' m under kjølen', fmtC(q.w, 1) + ' m under the keel'];
  if (q.on) return {no:['Kjølen tar i bunnen', '', (q.back ? 'Gå fram' : 'Bakk') + ' eller sving av'], en:['The keel is on the bottom', '', 'Go ' + (q.back ? 'ahead' : 'astern') + ' or turn off']};
  return {no:[W[0] + (q.back ? ' akter' : ' forut'), m + ' m', keel ? keel[0] : 'om ' + Math.round(q.s) + ' s'], en:[W[1] + (q.back ? ' astern' : ' ahead'), m + ' m', keel ? keel[1] : 'in ' + Math.round(q.s) + ' s']};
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
  S.helm = {on:true, thr:0, rud:0, v:0, yaw:0, berth:true}; helmIdle(); HELM.pace = null; return true;
}
// when the lines are in (vesselStep): she starts from where she lay, not from the harbour point
function helmCastDone(pid, kind){
  const h = S.helm; if (!h || !h.berth) return; h.berth = false;
  const b = S.boat, bp = berthPose(pid, b.type || 'skiff', kind) || berthPose(pid, b.type || 'skiff'); if (bp){ b.pos = {x:bp.x, y:bp.y}; b.heading = bp.hd; }
  HELM.t = Date.now();
}
