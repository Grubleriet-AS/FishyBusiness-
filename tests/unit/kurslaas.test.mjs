// The orders the finger, the keys and a controller share (steg 294, S3 of docs/planer/styr-selv.md; core/16-helm.js): the telegraph's
// nine steps, the wheel in notches of five degrees that stays where it is let go, and the course lock
export default function (t){
  const K = t.K, KN = K.NM * 1000 / 3600, V = K.VESSELS, ALL = Object.keys(V), D = 180 / Math.PI, f = (x, d = 1) => x == null || !isFinite(x) ? '–' : x.toFixed(d);
  const E0 = {wE:0, wN:0, kT:1, kR:1, fe:0, fn:0, dq:0, cm:0, cx:0, cy:0, capF:1, cap:99, narrow:false}; let SEA = 0, WIND = 0, G = 0;
  globalThis.SIMREADY = true; const said = [], toast0 = globalThis.toast; globalThis.toast = m => said.push(m);
  // (the sea as 16b-dyn.js dynEnv has it at its worst, a quartering sea; the wind on her beam)
  const env = (b, d, cal, H, g) => { G += g; const E = Object.assign({}, E0, {cap:K.BOAT.vmax * KN, wE:WIND, dq:SEA ? 0.12 * SEA / 2 * 2.2 * (K.vn(G / 4, 991) - 0.5) : 0}); K.DYN.env = E; return E; };
  let ground = () => null;
  const stub = {dynEnv:env, dynBank:() => {}, dynContact:() => {}, dynObsNear:() => ({boxes:[], units:[]}), isLand:() => false, coastSegHit:() => false, groundCheck:(a, c) => ground(a, c), fuelUse:() => {}, gridScale:() => 1, gridGamma:() => 0, tatAdd:() => {}, simAreaReady:() => true, anvTick:() => {}, dynAuto:() => {}, styrTick:() => false, stabLoad:() => ({hold:0, deck:0, gear:0, gp:{}, water:0, crew:[], pull:0})};
  const keep = {}; for (const [k, v] of Object.entries(stub)){ keep[k] = K[k]; K.set(k, v); }
  const DT = 0.2;
  function boat(type, u0 = 0, o = {}){
    const S = K.newState(); K.set('S', S); S.boat.type = type; K.applyVessel(); S.t = 600; const b = S.boat; SEA = o.sea || 0; WIND = o.wind || 0; G = 0; ground = o.ground || (() => null);
    b.status = 'sailing'; b.port = null; b.pos = {x:100, y:100}; b.heading = o.hd || 0; b.v = u0; b.dyn = null; S.settings.manual = true; S.plan = null; K.HELM.pace = null; K.HELM.par = null; K.HELM.away = false; K.DYN.on = true;
    S.helm = {on:true, thr:0, rud:0, v:u0, yaw:0}; K.helmIdle(); const d = K.dynState(b); d.u = u0 * KN; if (u0){ const n = K.helmLever(K.helmPar(b, K.dynCalOf(b)), u0 * KN); S.helm.thr = n; K.HELM.sh = {n, g:1, t:99}; } said.length = 0; return {S, b, d, h:S.helm};
  }
  const run = (B, s, by) => { const R = []; for (let T = 0; T < s && B.b.status === 'sailing'; T += DT){ const X = B.d.X, Y = B.d.Y; K.dynTick(DT); R.push({T:T + DT, u:B.d.u, psi:B.d.psi, r:K.boatRate(), m:Math.hypot(B.d.X - X, B.d.Y - Y), rud:B.h.rud}); if (by && by(T + DT) === false) break; } return R; };
  const off = (psi, kurs) => Math.abs(Math.atan2(Math.sin(psi - kurs / D), Math.cos(psi - kurs / D))) * D;
  const bad = (a, fn) => ALL.filter(k => !fn(a[k], k));
  const has = typeof K.helmStepBy === 'function' && typeof K.helmLock === 'function'; t.ok(has, 'ordrene og kurslåsen finnes (helmStepBy, helmWheelBy, helmLock)'); if (!has){ for (const k in keep) K.set(k, keep[k]); globalThis.toast = toast0; return; }

  // ---- the telegraph ----
  { const B = boat('sjark'), up = [B.h.thr]; for (let i = 0; i < 5; i++){ K.helmStepBy(1); up.push(B.h.thr); } const dn = []; for (let i = 0; i < 9; i++){ K.helmStepBy(-1); dn.push(B.h.thr); }
    t.eq(up, [0, 0.15, 0.3, 0.6, 1, 1], 'fra stopp går telegrafen ett trinn om gangen til full forover, og ikke lenger');
    t.eq(dn, [0.6, 0.3, 0.15, 0, -0.15, -0.3, -0.6, -1, -1], 'og ned gjennom stopp til full akterover');
    const all = []; for (let i = -4; i <= 4; i++){ K.helmOrder(i); all.push(B.h.thr); } t.eq(all, [-1, -0.6, -0.3, -0.15, 0, 0.15, 0.3, 0.6, 1], 'de ni trinnene rett på');
    B.h.thr = 0.44; K.helmStepBy(1); const a = B.h.thr; B.h.thr = 0.44; K.helmStepBy(-1); t.eq([a, B.h.thr], [0.6, 0.3], 'mellom to trinn (roret tatt fra Autonav) går hun til nærmeste i den retningen'); }
  { const B = boat('sjark'); K.helmOrder(1); const R = run(B, 90); t.ok(R[R.length - 1].u / KN < 2.5 && R[R.length - 1].u / KN > 1, '«Meget sakte» holder havsjarken under 2,5 knop (' + f(R[R.length - 1].u / KN) + ' kn)'); }

  // ---- the wheel ----
  { const B = boat('sjark', 5), a = []; for (let i = 0; i < 9; i++){ K.helmWheelBy(1); a.push(Math.round(B.h.rud * 35)); } t.eq(a, [5, 10, 15, 20, 25, 30, 35, 35, 35], 'roret går fem grader om gangen til hardt over (35°)');
    K.helmWheel(-2); const R = run(B, 4); t.ok(R.every(q => Math.round(q.rud * 35) === -10) && Math.abs(B.d.dl * D + 10) < 0.5, 'roret blir stående der du slipper (' + f(B.d.dl * D) + '°)');
    K.helmWheel(0); t.ok(B.h.rud === 0, '«Midtskips» er rett fram'); K.helmWheel(0.4); t.ok(B.h.rud === 0, 'litt ut fra midten er midten'); }

  // ---- the thrusters: only what she has, and nothing of it is left when the hand is gone ----
  { let B = boat('kyst15'); K.helmSide(1, -1); t.eq([K.HELM.tb, K.HELM.ts], [1, -1], 'kystbåten har sidepropell for og akter'); K.helmHidden(true); t.eq([K.HELM.tb, K.HELM.ts], [0, 0], 'skjult fane slipper sidepropellene'); K.helmHidden(false);
    B = boat('sjark'); K.helmSide(1, 1); t.eq([K.HELM.tb, K.HELM.ts], [0, 0], 'havsjarken har ingen'); }

  // ---- the course lock ----
  const lock = (k, u, o) => { const B = boat(k, u, Object.assign({hd:40 / D}, o)); if (o && o.rud) B.d.r = o.rud; const ok = K.helmLock(); const R = run(B, o && o.s || 60); return {B, ok, R}; };
  const hold = o => { const r = {}; for (const k of ALL) for (const u of [0.5, 0.97]){ const {B, ok, R} = lock(k, u * V[k].vmax, o), late = R.filter(q => q.T > 15); const w = Math.max(...late.map(q => off(q.psi, 40))); r[k] = ok && K.helmLocked() ? Math.max(r[k] || 0, w) : 999; } return r; }, worst = o => ALL.reduce((a, k) => o[k] > o[a] ? k : a);
  { const o = hold({}), w = worst(o); t.eq(bad(o, q => q < 3), [], 'kurslåsen holder kursen innen 3° i stille, halv og full fart, alle båttypene (verst ' + w + ' ' + f(o[w], 2) + '°); avvik'); }
  { const o = hold({wind:10}), w = worst(o); t.eq(bad(o, q => q < 3), [], 'og med 10 m/s rett fra siden (verst ' + w + ' ' + f(o[w], 2) + '°); avvik'); }
  { const o = hold({sea:1.5, wind:8}), w = worst(o); t.eq(bad(o, q => q < 8), [], 'innen 8° i halvannen meter sjø (verst ' + w + ' ' + f(o[w], 2) + '°); avvik'); }
  // at «Sakte» the wind has more to say than the rudder: what it asks for all the time is laid on besides (LOCK.ki; without it 5° off)
  const slow = (k, thr, o) => { const B = boat(k, 0, Object.assign({hd:40 / D}, o)); B.h.thr = thr; for (let i = 0; i < 400; i++){ K.dynHelm(B.d, 0.4); B.d.psi = 40 / D; B.d.r = 0; } said.length = 0; return Object.assign(B, {ok:K.helmLock()}); };
  { const o = {}; for (const k of ALL){ const B = slow(k, 0.3, {wind:12, sea:1.5}), R = run(B, 45).filter(q => q.T > 20); o[k] = B.ok && K.helmLocked() ? Math.max(...R.map(q => off(q.psi, 40))) : 999; } const w = worst(o); t.eq(bad(o, q => q < 3), [], 'på «Sakte» i 12 m/s fra siden og halvannen meter sjø innen 3° (verst ' + w + ' ' + f(o[w], 2) + '°); avvik'); }
  // dead slow in a gale the small ones are blown off: then it lets go and says so, and never stands «on» while she is off her course
  { const o = {}; for (const k of ALL){ const B = slow(k, 0.15, {wind:12, sea:1}); if (!B.ok) continue; const R = run(B, 60, () => K.helmLocked()); o[k] = {on:K.helmLocked(), off:Math.max(...R.map(q => off(q.psi, 40))), s:R[R.length - 1].T, said:said.join(' ')}; } const L = Object.keys(o), let_ = L.filter(k => !o[k].on);
    t.eq([L.filter(k => o[k].on && o[k].off > 8), let_.filter(k => !/klarer ikke/.test(o[k].said) || o[k].s > 20), let_.length > 0], [[], [], true], 'på «Meget sakte» i liten kuling slipper den når hun ikke klarer kursen, innen 20 s og med beskjed (' + let_.join(', ') + ')'); }
  // but a long turn with the wheel hard over is no such thing
  { const o = {}; for (const k of ALL){ const B = slow(k, 0.3, {}); for (let i = 0; i < 12; i++) K.helmLockBy(10); run(B, 90); o[k] = {on:B.ok && K.helmLocked(), e:off(B.d.psi, 160)}; } t.eq(bad(o, q => q.on && q.e < 3), [], '120° om på «Sakte» kommer hun rundt uten at låsen slipper, også de tunge; avvik'); }
  { const o = {}; for (const k of ALL){ const B = boat(k, 0.5 * V[k].vmax); run(B, 1); const r0 = K.boatRate(); K.helmLock(); const R = run(B, 10), n = R.length; o[k] = {r:r0 < K.simRate() ? R[n - 1].r : 0, up:Math.max(...R.map((q, i) => i ? q.r - R[i - 1].r : 0))}; } t.eq(bad(o, q => q.r === K.simRate() && q.up <= 0.25), [], 'kurslåsen går i klokkas tempo også i halv fart, og glir opp til det; avvik'); }
  // the course turned a degree and ten at a time, the short way round, without running past it
  { const o = {}; for (const k of ALL){ const {B} = lock(k, 0.8 * V[k].vmax, {hd:350 / D, s:5}); K.helmLockBy(10); K.helmLockBy(10); K.helmLockBy(1); const kurs = K.HELM.lock.kurs, R = run(B, 60), over = Math.max(...R.map(q => { const e = Math.atan2(Math.sin(q.psi - 11 / D), Math.cos(q.psi - 11 / D)) * D; return e; })); o[k] = {kurs, end:off(B.d.psi, 11), over}; }
    t.eq(bad(o, q => q.kurs === 11 && q.end < 1.5), [], '350° og +10, +10, +1 er 011°, og hun kommer dit den korte veien; avvik'); const w = ALL.reduce((a, k) => o[k].over > o[a].over ? k : a); t.eq(bad(o, q => q.over < 5), [], 'hun svinger høyst 5° forbi (mest ' + w + ' ' + f(o[w].over) + '°); avvik'); }
  // what takes it off: the wheel, the engine astern, no way on, the hand gone; not another step ahead
  { let {B} = lock('sjark', 6, {s:3}); K.helmStepBy(1); run(B, 1); t.ok(K.helmLocked(), 'et trinn mer fart rører ikke kurslåsen'); B.h.rud = 0.4; K.helmWheelBy(1); t.ok(!K.helmLocked() && Math.round(B.h.rud * 35) === 5, 'roret tar den av, og begynner fra midtskips'); const R = run(B, 4); t.ok(Math.max(...R.map((q, i) => i ? Math.abs(q.r - R[i - 1].r) : 0)) <= 0.7, 'og tempoet glir ned derfra, uten hopp');
    ({B} = lock('sjark', 6, {s:3})); K.helmOrder(-1); t.ok(!K.helmLocked() && B.h.rud === 0, 'bakk tar den av, med roret midtskips');
    ({B} = lock('sjark', 6, {s:3})); K.helmOrder(0); run(B, 60); t.ok(!K.helmLocked() && said.length > 0, 'uten styrefart slår den seg av og sier fra (' + (said[said.length - 1] || '') + ')');
    ({B} = lock('sjark', 6, {s:3})); K.helmHidden(true); t.ok(!K.helmLocked() && B.h.thr === 0 && B.h.rud === 0, 'skjult fane tar den av, med gassen i fri'); K.helmHidden(false);
    B = boat('sjark', 0); t.ok(!K.helmLock() && said.length > 0, 'uten fart kan den ikke slås på (' + (said[0] || '') + ')');
    ({B} = lock('sjark', 6, {s:3})); K.helmLock(false); t.ok(!K.helmLocked() && B.h.thr > 0, 'av igjen med samme knapp, og gassen står'); }
  // land or shallows ahead: off in good time, the rudder amidships and the engine as it was
  { const o = {}; for (const k of ALL){ const shore = 3; let B = null; const g = (a, c) => { const y = 100 - shore; return a.y > y && c.y <= y ? {x:a.x + (c.x - a.x) * (a.y - y) / (a.y - c.y), y} : null; };
      B = boat(k, 0.97 * V[k].vmax, {ground:g}); K.helmLock(); const R = run(B, 400, () => K.helmLocked()); const left = (B.b.pos.y - (100 - shore)) * 1000; o[k] = {left, s:left / (R[R.length - 1].u * K.simRate()), on:K.helmLocked(), rud:B.h.rud, thr:B.h.thr, said:said.length}; }
    t.eq(bad(o, q => !q.on && q.s >= 9 && q.s < 20 && q.rud === 0 && q.thr > 0.5 && q.said > 0), [], 'grunne forut slår den av med minst ni sekunder igjen på skjermen (minst ' + f(Math.min(...ALL.map(k => o[k].s))) + ' s, havsjarken ' + f(o.sjark.left, 0) + ' m); avvik');
    const B = boat('sjark', 6, {ground:(a, c) => ({x:a.x, y:a.y - 0.05})}); t.ok(!K.helmLock() && said.length > 0, 'med land rett forut kan den ikke slås på (' + (said[0] || '') + ')'); }
  // a harbour's own shore: groundCheck lets it be (its fairways are dredged), but she runs aground on it (dynHelm), and so on a breakwater thinner
  // than the steps; and shallows are asked with her squat (found with tests/helmtest.py in Finnsnes: aground with the lock on, and not a word)
  { const r = {}; for (const [n, f] of [['strand', () => K.set('isLand', q => q.y < 99.9)], ['molo', () => K.set('coastSegHit', (a, c) => a.y > 99.9 && c.y <= 99.9)]]){ const B = boat('sjark', 6); f(); r[n] = [K.helmLock(), said[0] || '']; K.set('isLand', stub.isLand); K.set('coastSegHit', stub.coastSegHit); }
    const B = boat('sjark', 6); let sq = []; ground = null; K.set('groundCheck', (a, c, q) => { sq.push(q); return null; }); K.helmLock(); K.set('groundCheck', stub.groundCheck); ground = () => null;
    t.ok(r.strand[0] === false && r.molo[0] === false && /Land forut, (90|100|110) m/.test(r.strand[1]) && /Land forut, (90|100|110) m/.test(r.molo[1]) && sq.length > 20 && sq.every(q => q > 0.05), 'stranda i ei havn og en tynn molo er land for kurslåsen også, og dypet regnes med synkingen i fart (' + r.strand[1] + ')'); }
  // turning off a shore ahead: the lock does not let go because the shore is still ahead of the bow, when the new course is clear
  { const g = (a, c) => c.y < 99.785 ? {x:c.x, y:99.785} : null; const B = boat('sjark', 6, {}); K.helmLock(); run(B, 1); ground = g; for (let i = 0; i < 9; i++) K.helmLockBy(10); const R = run(B, 25); t.ok(K.helmLocked() && off(B.d.psi, 90) < 5, 'hun svinger av fra land 215 m forut med kurslåsen på (' + f(off(B.d.psi, 90)) + '° fra ny kurs, låsen ' + (K.helmLocked() ? 'på' : 'av') + ')'); }
  // the new course is clear, but the turn there goes in under the shore: her own bow is looked out from as well
  { const g = (a, c) => c.y < 99.955 ? {x:c.x, y:99.955} : null; const B = boat('sjark', 6, {hd:90 / D}); K.helmLock(); run(B, 1); ground = g; for (let i = 0; i < 17; i++) K.helmLockBy(-10); for (let i = 0; i < 5; i++) K.helmLockBy(-1); const k = K.HELM.lock.kurs; run(B, 60, () => K.helmLocked()); const m = (B.b.pos.y - 99.955) * 1000; t.ok(k === 275 && !K.helmLocked() && m > 20 && /forut/.test(said.join(' ')), 'svingen inn under land 45 m unna slår den av i tide (' + f(m, 0) + ' m igjen, ' + (said[said.length - 1] || '') + ')'); }
  // a route or Autonav takes her, and the hand takes her back: no old lock comes with her
  { const {B} = lock('sjark', 6, {s:3}); B.S.plan = {wps:[{x:100, y:90}], idx:0, speed:6}; t.ok(!K.helmLocked(), 'med en rute styrer ruta, ikke kurslåsen'); K.helmTake(); t.ok(!K.helmLocked() && K.helmOn(), 'og tar du roret etterpå, er låsen av'); }
  { const B = boat('sjark', 6), {S} = B; S.helm.on = false; S.plan = {wps:[{x:100, y:90}], idx:0, speed:6}; K.dynTick(DT); ground = (a, c) => ({x:a.x, y:a.y - 0.05}); t.ok(!K.helmLock() && S.plan, 'en kurslås som ikke kan slås på, stopper heller ikke ruta'); ground = () => null;
    t.ok(K.helmLock() && !S.plan && K.helmLocked(), 'fra ruta tar kurslåsen roret'); const R = run(B, 20); t.ok(R.every(q => q.r === K.simRate()) && Math.max(...R.map(q => off(q.psi, K.HELM.lock.kurs))) < 2, 'og hun går videre i samme tempo på samme kurs'); }
  { const B = boat('sjark', 6); K.helmLock(); t.eq(Object.keys(B.S.helm).sort(), ['on', 'rud', 'thr', 'v', 'yaw'], 'ingenting nytt i det som lagres'); }
  for (const k in keep) K.set(k, keep[k]); globalThis.toast = toast0;
}
