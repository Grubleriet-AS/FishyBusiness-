// The hand on the helm (steg 291, S1 of docs/planer/styr-selv.md; core/16-helm.js, dynHelm in core/16b-dyn.js): the engine between the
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
    const h = S.helm = Object.assign(S.helm || {}, {on:true, v:o.u0 || 0, yaw:0}); if (o.thr != null) h.thr = o.thr; h.rud = o.rud || 0; if (K.HELM){ K.HELM.tb = o.tb || 0; K.HELM.ts = o.ts || 0; }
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
    t.ok(a > 3 && a < 7 && c > 7 && c < 13 && e > 12 && e < 25, 'fra full forover til halvt turtall bakover: ' + f(a) + ' s på 10,6 m, ' + f(c) + ' s på 30 m (en taubåt: 10 s), ' + f(e) + ' s på 60 m'); }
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
  // 8. against the trials of fishing vessels (docs/planer/styr-selv.md, «Fasiten»), in lengths between the perpendiculars, about 0.92 of
  // hers here: advance 2.2-3.75, tactical diameter 2.5-3.44, full astern from full ahead 4.6-10.1 lengths for three stern trawlers of
  // 63-85 m (60 s the one timed) and 13.8 lengths and 195 s for a purse seiner of 72.5 m, and the first swing past in a zig-zag
  // of 10 degrees 3.5-13.4 and of 20 degrees 11-25. The zig-zag is not fitted: it is the model's own answer
  { const LPP = 0.92, disp = ALL.filter(k => !V[k].planing), circ = k => { let a = null, td = null; go(k, {u0:V[k].vcruise, rud:1, s:900, till:d => { const q = d.psi; if (a == null && q > Math.PI / 2 && q < Math.PI) a = -(d.Y - 100000); if (td == null && q > Math.PI) td = d.X - 100000; return td != null; }}); return {a:a / V[k].len / LPP, td:td / V[k].len / LPP}; };
    const C = {}; for (const k of disp) C[k] = circ(k);
    t.ok(disp.every(k => C[k].a >= 2.2 && C[k].a <= 3.75 && C[k].td >= 2.5 && C[k].td <= 4), 'svingen er som fiskefartøyenes prøver, framløp og taktisk diameter (' + disp.map(k => k + ' ' + f(C[k].a) + '/' + f(C[k].td)).join(', ') + ')');
    t.ok(disp.filter(k => C[k].td <= 3.44).length >= disp.length - 1, 'høyst én er romsligere enn den romsligste av dem');
    const st = k => { const r = go(k, {u0:0.99 * V[k].vmax, thr:-1, s:1500, till:d => d.u <= 0.02}); return {L:r.way / r.L / LPP, T:r.T}; }, tr = st('bunntral'), se = st('pelagisk');
    t.ok(tr.L >= 4.2 && tr.L <= 10.1 && tr.T < 120, 'full bakk fra full fart: tråleren som hekktrålerne (' + f(tr.L) + ' lengder på ' + f(tr.T, 0) + ' s)'); t.ok(se.L > 9 && se.L < 14.5 && se.T > 140 && se.T < 240, 'og pelagisk som ringnotbåten (' + f(se.L) + ' lengder på ' + f(se.T, 0) + ' s)');
    const zz = (k, g) => { let s = 1, over = null, pk = 0; go(k, {u0:V[k].vcruise, rud:g / 35, s:400, by:(h, T, d) => { const q = d.psi * 180 / Math.PI; if (s > 0 && q >= g){ s = -1; h.rud = -g / 35; } if (s < 0) pk = Math.max(pk, q); }, till:d => s < 0 && d.r < 0}); return pk - g; };
    const Z = disp.map(k => [k, zz(k, 10), zz(k, 20)]); t.ok(Z.every(z => z[1] > 2.5 && z[1] < 13.4 && z[2] > 8 && z[2] < 25), 'sikksakk uten å være stemt: første utslag på 10 og 20 grader (' + Z.map(z => z[0] + ' ' + f(z[1]) + '/' + f(z[2])).join(', ') + ')'); }
  { const neu = go('sjark', {u0:3, thr:0, rud:1, s:15}), ah = go('sjark', {u0:3, thr:0.3, rud:1, s:15}), ast = go('sjark', {u0:3, thr:-0.3, rud:1, s:8}), n8 = go('sjark', {u0:3, thr:0, rud:1, s:8}); t.ok(neu.psi < 0.62 * ah.psi && ast.psi < 0.9 * n8.psi, 'i 3 knop svinger hun dårligere i fri enn med gass (' + f(neu.psi, 0) + '° mot ' + f(ah.psi, 0) + '°), og dårligst med propellen på bakk (' + f(ast.psi, 0) + '° mot ' + f(n8.psi, 0) + '° på 8 s)'); }
  // 9. the lever set to what she does when the hand takes her: no jump
  { const S = K.newState(); K.set('S', S); S.boat.type = 'sjark'; K.applyVessel(); S.boat.status = 'sailing'; S.boat.pos = {x:100, y:100}; S.boat.v = 7; S.settings.manual = true; S.plan = null; S.helm = null; K.set('stabLoad', () => ({hold:0, deck:0, gear:0, crew:[], pull:0})); K.helmTake(); const thr = S.helm.thr, d = K.dynState(S.boat); d.u = 7 * KN; for (let i = 0; i < 300; i++) K.dynHelm(d, 0.2); t.near(d.u / KN, 7, 0.4, 'tar du roret i 7 knop, holder hun farten (spaken på ' + f(100 * thr, 0) + ' %)'); }
  // the hand takes her again after a route: from the speed she has now, ahead or astern, and not from what she did under the hand before
  { const take = u => { const S = K.newState(), b = S.boat; K.set('S', S); b.type = 'sjark'; K.applyVessel(); b.status = 'sailing'; b.pos = {x:100, y:100}; b.v = 0; S.settings.manual = true; S.plan = null; K.HELM.sh = null; K.helmTake(); const d = K.dynState(b); S.helm.thr = -1; for (let i = 0; i < 150; i++) K.dynHelm(d, 0.2);
      S.plan = {wps:[{x:b.pos.x + 1, y:b.pos.y}], idx:0}; d.u = u * KN; d.v = 0; d.r = 0; K.dynWrite(b, d); K.helmTake(); for (let i = 0; i < 5; i++) K.dynHelm(K.dynState(b), 0.2); return d.u / KN; };
    const a = take(8), c = take(-2); t.ok(Math.abs(a - 8) < 0.3 && c < -1.4 && c > -2.1, 'tar du roret igjen etter en rute, holder hun farten hun har da (' + f(a) + ' kn av 8 forover, ' + f(c) + ' av -2 akterover)'); }
  { K.HELM.sh = {n:-1, g:-1, t:9}; const S = K.newState(), dep = K.depart; K.set('S', S); S.settings.manual = true; S.boat.status = 'port'; K.set('depart', () => true); K.helmCast(); K.set('depart', dep); const sh = K.helmShaft ? K.helmShaft(S.helm) : {}; t.ok(sh.n === 0 && sh.g === 0, '«Kast loss» begynner med motoren i fri'); }
  // what is saved of the helm (S.helm goes with S) is what it was before S1, and a thruster does not run on after a letting go
  { const S = K.newState(), b = S.boat, dep = K.depart, SAVED = 'on,rud,thr,v,yaw', keys = () => Object.keys(S.helm).filter(k => k !== 'berth').sort().join(); K.set('S', S); b.type = 'kyst21'; K.applyVessel(); b.status = 'sailing'; b.pos = {x:100, y:100}; b.v = 3; S.settings.manual = true; S.plan = null; S.helm = null;
    const H = K.HELM, on = () => { H.tb = 1; H.ts = -1; }, off = () => H.tb === 0 && H.ts === 0, r = []; on(); K.helmTake(); r.push(keys(), off()); on(); for (let i = 0; i < 5; i++) K.dynHelm(K.dynState(b), 0.2); r.push(keys()); K.helmOff(); r.push(keys(), off());
    b.status = 'port'; on(); K.set('depart', () => true); K.helmCast(); K.set('depart', dep); r.push(keys(), off()); t.ok(r.every(x => x === true || x === SAVED), 'det som lagres av roret, er som før S1, og sidepropellene står når hånda slipper eller tar roret (' + r.join(' ') + ')'); }
  // astern while she runs ahead: more revolutions brake her more, and any of them more than neutral
  { const br = (k, U, n) => { const P = K.helmHull(K.dynCal(k)), s = K.dynZero(), q = {thr:0, cap:0}; s.u = U * P.umax; K.screwAt(P, n, s.u, q); K.dynInt(P, s, q.thr, 0, 0.01, 1 + q.cap, E0, 0, 0); return U * P.umax - s.u; }, N = [0, -0.1, -0.2, -0.3, -0.45, -0.6, -0.8, -1], bad = [];
    for (const k of ALL) for (const U of [0.2, 0.5, 0.7, 0.85, 1]){ const B = N.map(n => br(k, U, n)); if (!B.every((v, i) => !i || v >= B[i - 1] - 1e-9)) bad.push(k + ' ' + U); } t.ok(!bad.length, 'mer bakk bremser mer i all fart, og alltid mer enn fri (' + (bad.length ? bad.length + ' tilfeller feil: ' + bad.slice(0, 6).join(', ') : 'alle båttypene') + ')'); }
  // a left-handed screw walks her the other way, astern and ahead
  { const w = (n, prop) => { const P = K.helmHull(K.dynCal('sjark')), s = K.dynZero(); if (prop) P.walk = -P.walk; for (let i = 0; i < 50; i++){ K.dynInt(P, s, n, 0, 0.2, 1, E0, 0, 0); K.dynMove(s, 0.2); } return s.psi; }; t.ok([-0.4, 0.4].every(n => Math.abs(w(n, 1) + w(n, 0)) < 1e-9 && Math.abs(w(n, 0)) > 1e-4), 'en venstredreid propell vandrer motsatt vei, både på bakk og forover'); }
  // 10. Autonav's boat: none of the hand's numbers on it, and the calibration's numbers as they were before S1 (frozen 22.12.2026)
  t.ok(ALL.every(k => ['walk', 'raceB', 'rudB', 'shade', 'uf', 'ast', 'kb', 'mvr', 'xf', 'vec', 'skeg'].every(q => K.dynCal(k).P[q] === undefined)), 'Autonavs båt har ingen av tallene for hånda');
  const FR = {skiff:[11.8006, 0.5574, 85.7794], sjark:[21.14, 1.5336, 30.3267], kyst21:[41.9976, 1.833, 137.7634], ringnot38:[77.0746, 0.7945, 822.9437]};
  for (const k in FR){ const c = K.dynCal(k), S = c.stop[c.stop.length - 1]; const got = [c.turn.R, c.P.rs, S]; t.ok(got.every((x, i) => Math.abs(x - FR[k][i]) < 1e-3), 'Autonavs ' + k + ' er som før (' + got.map(x => x.toFixed(4)).join(', ') + ')'); }
  // (and her step in wind, stream and sea, ahead, astern, hardly moving and on the thrusters: the walk, the race, the drag across her
  // and the damping's floor that Autonav has; frozen from the code before S1, 984051b)
  { const ENV = {wE:3, wN:-2, kT:0.95, kR:0.9, fe:0.04, fn:-0.03, dq:0.02, cm:0.05, cx:0.2, cy:-0.1}, LEG = [[0.8, 0.5, 0, 0, 40], [-0.5, 0, 0, 0, 60], [-0.3, 1, 0, 0, 40], [0, 0, 1, -1, 40], [0.15, -1, 0, 0, 40]];
    const run = k => { const P = K.dynCal(k).P, s = K.dynZero(), o = []; for (const [n, rud, tb, ts, T] of LEG){ for (let i = 0; i < T * 5; i++){ K.dynInt(P, s, n, rud, 0.2, 1.1, ENV, tb, ts); K.dynMove(s, 0.2, ENV); } o.push(s.u, s.v, s.psi); } return o; };
    const FS = {skiff:[9.0757, -0.5571, 9.1753, -6.1003, 0.0004, 9.5216, -3.8933, 0.0989, 6.0152, -1.2259, 0.0072, 5.8615, 2.5841, 0.3939, 0.504], sjark:[4.0799, -0.4831, 3.1105, -3.2574, 0, 3.5388, -2.8857, 0.1545, 1.8962, -0.9727, 0.0037, 1.7773, 2.0673, 0.4016, -0.1485],
      kyst21:[4.625, -0.5896, 1.0675, -1.8742, -0.0168, 1.5328, -2.9266, 0.1367, 1.0441, -2.0257, 0.0062, 0.9699, 0.0298, 0.0962, 0.8803], ringnot38:[2.0117, -0.2337, 0.3017, 0.5772, -0.0952, 0.5645, 0.0622, 0.0017, 0.5376, 0.1071, 0.039, 1.4899, 0.5118, 0.1081, 1.5012]};
    for (const k in FS){ const g = run(k); t.ok(g.every((x, i) => Math.abs(x - FS[k][i]) < 2e-4), 'Autonavs steg for ' + k + ' er som før i vind og strøm, på bakk, i lav fart og med sidepropeller'); }
  }
  for (const k in keep) K.set(k, keep[k]);
}
