// The hand on the helm (steg 287, S1 of docs/planer/styr-selv.md; core/16-helm.js, dynHelm in core/16b-dyn.js): the engine between the
// lever and the screw, the load, the screw's walk, the outboard, the thrusters, the turn; and Autonav's boat, which is what she was
export default function (t){
  const K = t.K, KN = K.NM * 1000 / 3600, V = K.VESSELS, ALL = Object.keys(V), f = (x, d = 1) => x.toFixed(d);
  // the boat runs through the game's own step (dynHelm), far out on open water, with no wind and no stream, from u0 knots
  const E0 = {wE:0, wN:0, kT:1, kR:1, fe:0, fn:0, dq:0, cm:0, cx:0, cy:0, capF:1, cap:99, narrow:false}; let E = E0;
  const keep = {}; for (const [k, v] of Object.entries({dynEnv:() => E, dynBank:() => {}, dynContact:() => {}, dynObsNear:() => ({boxes:[], units:[]}), isLand:() => false, coastSegHit:() => false, groundCheck:() => null, fuelUse:() => {}, gridScale:() => 1, tatAdd:() => {}})){ keep[k] = K[k]; K.set(k, v); }
  function go(type, o){
    const S = K.newState(); K.set('S', S); K.applyVessel && (S.boat.type = type, K.applyVessel()); S.t = (o.t || 0) + 600;
    if (o.kg) K.set('stabLoad', () => ({hold:o.kg, deck:0, gear:0, gp:{}, water:0, crew:[], pull:0})); else K.set('stabLoad', () => ({hold:0, deck:0, gear:0, gp:{}, water:0, crew:[], pull:0}));
    const b = S.boat; b.status = 'sailing'; b.pos = {x:100, y:100}; b.heading = 0; b.v = o.u0 || 0; b.dyn = null; S.settings.manual = true; S.plan = null; S.helm = null; K.helmTake && K.helmTake();
    const h = S.helm = Object.assign(S.helm || {}, {on:true, v:o.u0 || 0, yaw:0}); if (o.thr != null) h.thr = o.thr; h.rud = o.rud || 0; h.tb = o.tb || 0; h.ts = o.ts || 0;
    if (K.HELM){ K.HELM.par = null; K.HELM.sh = o.u0 && K.helmLever ? {n:K.helmLever(K.helmPar(b, K.dynCalOf(b)), o.u0 * KN), g:1, t:99} : null; }
    const d = K.dynState(b); d.u = (o.u0 || 0) * KN; let T = 0, way = 0, max = 0; const x0 = d.X, y0 = d.Y; let psi = 0, p0 = d.psi;
    while (T < (o.s || 600)){ if (o.by) o.by(h, T, d); const X = d.X, Y = d.Y; K.dynHelm(d, 0.2); way += Math.hypot(d.X - X, d.Y - Y); psi += K.dynAng(p0, d.psi); p0 = d.psi; T += 0.2; max = Math.max(max, Math.abs(d.u)); if (o.till && o.till(d, T)) break; }
    return {T, way, x:d.X - x0, y:-(d.Y - y0), kn:d.u / KN, psi:psi * 180 / Math.PI, max:max / KN, L:V[type].len};
  }
  const stop = (k, kg) => go(k, {u0:V[k].vcruise, thr:-1, s:1500, kg, till:d => d.u <= 0.02});
  // 1. the lever is the screw's revolutions: the telegraph's steps, each faster than the one before, and a dead slow that is slow
  const ST = K.HELM_STEPS || {meget:0.15, sakte:0.3, halv:0.6, full:1}, spd = {};
  for (const k of ALL) spd[k] = Object.values(ST).map(n => go(k, {thr:n, s:900}).kn);
  t.ok(spd.sjark[0] < 2.5 && spd.sjark[0] > 1, 'havsjarken holder under 2,5 knop på «Meget sakte» (' + f(spd.sjark[0]) + ' kn)');
  t.ok(ALL.every(k => spd[k].every((v, i) => !i || v > spd[k][i - 1] + 0.4)), 'hvert trinn på telegrafen gir mer fart, alle båttypene (sjarken ' + spd.sjark.map(v => f(v)).join(' / ') + ' kn)');
  t.ok(ALL.every(k => Math.abs(spd[k][3] / V[k].vmax - 1) < 0.03), 'Full holder toppfarten som før, alle båttypene');
  t.ok(ALL.every(k => spd[k][0] < 0.36 * V[k].vmax), '«Meget sakte» er under 36 % av toppfarten på alle');
  // 2. the engine takes its time: astern from full ahead is not at once, a bigger boat takes longer, and she stops in lengths a boat does
  const sp = {}; for (const k of ALL) sp[k] = stop(k);
  const Ls = sp.sjark.way / sp.sjark.L; t.ok(Ls >= 2 && Ls <= 4, 'full bakk fra marsjfart stopper havsjarken på 2–4 lengder (' + f(Ls) + ')');
  const big = ALL.filter(k => V[k].len > 30); t.ok(big.length >= 4 && big.every(k => { const q = sp[k].way / sp[k].L; return q > 3 && q <= 15; }), 'båtene over 30 m stopper på 3–15 lengder (' + big.map(k => k + ' ' + f(sp[k].way / sp[k].L)).join(', ') + ')');
  { const q = {n:1, g:1, t:9}, tm = L => { const s = {n:1, g:1, t:9}, C = K.shaftPar(L); let T = 0; while (s.n > -0.5 && T < 99){ K.shaftStep(s, -1, 0.05, C); T += 0.05; } return T; };
    const a = K.shaftPar ? tm(10.6) : 0, c = K.shaftPar ? tm(30) : 0, e = K.shaftPar ? tm(60) : 0;
    t.ok(a > 3 && a < 7 && c > 7 && c < 13 && e > 12 && e < 25, 'fra full forover til halv kraft bakover: ' + f(a) + ' s på 10,6 m, ' + f(c) + ' s på 30 m (en taubåt: 10 s), ' + f(e) + ' s på 60 m'); }
  { let first = null; go('sjark', {u0:8, thr:1, s:6, by:(h, T) => { if (T > 1) h.thr = -1; const n = (K.HELM.sh || {}).n; if (n < 0 && first == null) first = T; }}); t.ok(first > 2.5, 'propellen går gjennom fri før den går bakover (' + (first == null ? 'aldri sett' : f(first) + ' s') + ')'); }
  { const r = go('sjark', {thr:1, s:1}); t.ok(r.kn < 0.8, 'ett sekund med full gass skyter ikke båten fram (' + f(r.kn, 2) + ' kn)'); }
  // 3. the load is in it: a full hold makes the way to a stop longer and the turn slower to start
  const full = stop('sjark', V.sjark.holdCap); t.ok(full.way > 1.2 * sp.sjark.way, 'full last gir lengre stopp (' + f(sp.sjark.way, 0) + ' m tom, ' + f(full.way, 0) + ' m full)');
  { const a = go('sjark', {u0:6, thr:0.6, rud:1, s:6}), c = go('sjark', {u0:6, thr:0.6, rud:1, s:6, kg:V.sjark.holdCap}); t.ok(c.psi < 0.93 * a.psi, 'full last er tregere å svinge (' + f(a.psi, 0) + '° tom, ' + f(c.psi, 0) + '° full på 6 s)'); }
  // 4. in neutral the screw brakes her, and she keeps some way for long
  { const r = go('sjark', {u0:V.sjark.vcruise, thr:0, s:900, till:d => d.u < KN}); t.ok(r.way / r.L > 5 && r.way / r.L < 14, 'fri fra marsjfart til 1 knop: ' + f(r.way / r.L) + ' lengder, ' + f(r.T, 0) + ' s'); }
  // 5. the screw walks the stern to port astern (the bow to starboard), 5-15 degrees in the first length or so on a sjark; ahead hardly
  { const r = go('sjark', {thr:-0.6, s:20}), g = go('sjark', {thr:0.3, s:20}); t.ok(r.psi > 5 && r.psi < 25 && Math.abs(g.psi) < 0.35 * r.psi, 'bakk trekker hekken til babord (baugen ' + f(r.psi) + '° til styrbord på 20 s, forover ' + f(g.psi) + '°)');
    const a = go('sjark', {thr:-0.6, rud:1, s:8}), c = go('sjark', {thr:-0.6, rud:1, s:30}); t.ok(Math.abs(a.psi) < 4 && c.psi < -10, 'roret biter ikke på bakk før hun har fart akterover (' + f(a.psi) + '° etter 8 s, ' + f(c.psi) + '° etter 30 s)');
    const m = go('sjark', {thr:-1, s:120}); t.ok(-m.kn > 4 && -m.kn < 0.75 * V.sjark.vmax, 'full bakk er langt under toppfarten forover (' + f(-m.kn) + ' kn)'); }
  // 6. an outboard steers with its thrust: a kick turns her on the spot, she answers astern, and hardly in neutral
  { const kick = go('skiff', {thr:0.6, rud:1, s:6}), old = go('sjark', {thr:0.6, rud:1, s:6}), ast = go('skiff', {thr:-0.4, rud:1, s:10}), neu = go('skiff', {u0:3, thr:0, rud:1, s:6}), gas = go('skiff', {u0:3, thr:0.3, rud:1, s:6});
    t.ok(kick.psi > 25 && kick.psi > 1.3 * old.psi, 'påhengsmotoren svinger henne med et gasstøt (' + f(kick.psi, 0) + '° på 6 s, sjarken ' + f(old.psi, 0) + '°)');
    const acc = rud => { const P = K.helmHull ? K.helmHull(K.dynCal('skiff')) : K.dynCal('skiff').P, s = K.dynZero(); s.dl = rud * 35 * Math.PI / 180; K.dynInt(P, s, 1, rud, 0.1, 1, E0); return s.u; }; t.near(acc(1) / acc(0), Math.cos(35 * Math.PI / 180), 0.02, 'skyvet selv dreies: mindre framover med motoren hardt over');
    t.ok(ast.psi < -10 && ast.x > 0, 'på bakk går hekken dit motoren drar (' + f(ast.psi, 0) + '°, ' + f(ast.x) + ' m til styrbord)');
    t.ok(neu.psi < 0.6 * gas.psi, 'i fri styrer hun dårlig (' + f(neu.psi, 0) + '° mot ' + f(gas.psi, 0) + '° med gass)'); }
  // 7. the thrusters answer to the hand
  { const r = go('kyst21', {tb:1, ts:-1, thr:0, s:30}), s = go('kyst21', {tb:1, ts:1, thr:0, s:30}); t.ok(r.psi > 10 && Math.hypot(r.x, r.y) < 5, 'baug- og hekkpropellen virker for hånd: hun dreier på stedet (' + f(r.psi, 0) + '° på 30 s)'); t.ok(s.x > 4 && Math.abs(s.psi) < 12, 'og går sidelengs (' + f(s.x) + ' m)');
    const n = go('sjark', {tb:1, thr:0, s:30}); t.ok(Math.abs(n.psi) < 0.5, 'en båt uten har den ikke (' + f(n.psi) + '°)'); }
  // 8. the turn against the trials of three fishing vessels (advance 2.4-3.6 L, tactical diameter 2.9-3.9 L, IMO at most 4.5 and 5)
  { const circ = k => { let a = null, td = null; const r = go(k, {u0:V[k].vcruise, rud:1, s:900, till:(d, T) => { const q = d.psi; if (a == null && q > Math.PI / 2 && q < Math.PI) a = -(d.Y - 100000); if (td == null && q > Math.PI) td = d.X - 100000; return td != null; }}); return {a:a / V[k].len, td:td / V[k].len}; };
    const C = {}; for (const k of ALL) if (!V[k].planing) C[k] = circ(k); const ks = Object.keys(C);
    const inn = ks.filter(k => C[k].a <= 3.7 && C[k].td >= 2.9 && C[k].td <= 3.9); t.ok(inn.length >= ks.length - 2, 'svingen er som fiskefartøyenes prøver for ' + inn.length + ' av ' + ks.length + ' (' + ks.map(k => k + ' ' + f(C[k].a) + '/' + f(C[k].td)).join(', ') + ')');
    t.ok(ks.every(k => C[k].td < 5.5 && C[k].a < 4.8), 'og ingen går mye over IMOs 4,5 og 5 lengder'); }
  // 9. the lever set to what she does when the hand takes her: no jump
  { const S = K.newState(); K.set('S', S); S.boat.type = 'sjark'; K.applyVessel(); S.boat.status = 'sailing'; S.boat.pos = {x:100, y:100}; S.boat.v = 7; S.settings.manual = true; S.plan = null; S.helm = null; K.set('stabLoad', () => ({hold:0, deck:0, gear:0, crew:[], pull:0})); K.helmTake(); const thr = S.helm.thr, d = K.dynState(S.boat); d.u = 7 * KN; for (let i = 0; i < 300; i++) K.dynHelm(d, 0.2); t.near(d.u / KN, 7, 0.4, 'tar du roret i 7 knop, holder hun farten (spaken på ' + f(100 * thr, 0) + ' %)'); }
  // 10. Autonav's boat: none of the hand's numbers on it, and the calibration's numbers as they were before S1 (frozen 22.12.2026)
  t.ok(ALL.every(k => ['walk', 'raceB', 'rudB', 'uf', 'ast', 'kb', 'mvr', 'yvv', 'vec', 'skeg'].every(q => K.dynCal(k).P[q] === undefined)), 'Autonavs båt har ingen av tallene for hånda');
  const FR = {skiff:[11.8006, 0.5574, 85.7794], sjark:[21.14, 1.5336, 30.3267], kyst21:[41.9976, 1.833, 137.7634], ringnot38:[77.0746, 0.7945, 822.9437]};
  for (const k in FR){ const c = K.dynCal(k), S = c.stop[c.stop.length - 1]; const got = [c.turn.R, c.P.rs, S]; t.ok(got.every((x, i) => Math.abs(x - FR[k][i]) < 1e-3), 'Autonavs ' + k + ' er som før (' + got.map(x => x.toFixed(4)).join(', ') + ')'); }
  for (const k in keep) K.set(k, keep[k]);
}
