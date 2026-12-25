// The coast guard's ship stays where she lay when the boat leaves her, and an empty boat gets no check (Jonas 25.12.2026: «bygg at skipet
// blir liggende og dropp tomme kontroller»; tilbakemelding #1719 and #1489: she followed the boat out from the quay, 12 m off, for the rest
// of the half hour; core/09j-kystvakt.js kvGone, kvVisit, kvSomething). Before: her place was worked out from the boat's every minute
// whatever the boat did, and she hopped from its port side to its starboard side as the lines came in. Here the minutes are stepped as
// step() does it (the clock, then kvMinute). The way out past her is measured along the coast in the browser (docs/systemer/kvoter-og-regler.md 5.30).
export default function (t){
  const K = t.K, {KV, KVH, KVS, VESSELS, PORTS, kvNpcs, kvMinute, kvArrive, kvState, kvReady, kvHour, kvPose, weekOf, newState} = K;
  const said = S => S.msgs.filter(m => m.from === 'Kystvakta').map(m => m.no), hold = kg => [{sp:'torsk', cls:'m', kg, n:20}];
  const pt = PORTS.find(q => q.mottak), Q = {x:pt.p.x, y:pt.p.y, hd:0, side:1, fwd:{x:0, z:-1}, face:{nx:-1, nz:0}};   // (heading north, the quay to starboard, so she lies to the west)
  K.set('windAt', () => 6); K.set('berthBlocked', () => false); K.set('berthPose', () => Q); K.set('berthClear', () => true);
  const fresh = (o = {}) => { const S = cur = newState(); K.set('S', S); S.tut = 0; S.landN = 9; S.sets = []; S.hold = hold(200); const b = S.boat; b.type = 'sjark'; b.port = pt.id; b.status = 'port'; b.berth = 'main'; b.pos = {...pt.p}; b.v = 0; b.heading = 0; Object.assign(b, o); S.t = 50000; K.ensureFleet(); return S; };
  let cur = null; const min = (n = 1, each) => { for (let i = 0; i < n; i++){ cur.t += 1; kvMinute(); if (each) each(cur); } };
  const same = (p, q) => Math.hypot(p.x - q.x, p.y - q.y) * 1000 < 0.01;

  // ---- from the quay ----
  let S = fresh(), b = S.boat; kvArrive(); min(5);
  const n0 = kvNpcs(S.t / 60)[0], p0 = {...n0.p};
  t.ok(n0.p.x < Q.x && !n0.left, 'ved kai ligger hun på siden bort fra kaia', [n0.p.x - Q.x]);
  b.status = 'unmooring'; b.castUntil = S.t + 1; min();
  let n = kvNpcs(S.t / 60)[0];
  t.ok(n && same(n.p, p0) && n.hd === n0.hd, 'fortøyningene tas inn: hun ligger der hun lå (før hoppet hun over på den andre siden)', n && [(n.p.x - p0.x) * 1000, (n.p.y - p0.y) * 1000]);
  t.ok(said(S).length === 1 && /^Kontroll ved kai i /.test(said(S)[0]) && /avsluttet da dere dro/.test(said(S)[0]) && /Vi rakk å se på .*200 kg/.test(said(S)[0]), 'kontrollen avsluttes da, med stedet og det hun rakk å se', said(S));
  b.status = 'sailing'; b.port = null; b.v = 6; let most = 0, moving = 0;
  min(15, () => { b.pos = {x:b.pos.x - 0.18, y:b.pos.y}; b.heading = -1.5; const q = kvNpcs((S.t + 0.5) / 60)[0]; if (q){ most = Math.max(most, Math.hypot(q.p.x - p0.x, q.p.y - p0.y) * 1000); if (q.v > 0 || q.st !== 'idle') moving++; } });
  t.ok(kvNpcs(S.t / 60).length === 1 && most < 0.01 && !moving, 'båten seiler 2,7 km: skipet har ikke flyttet seg', [Math.round(most) + ' m', moving]);
  min(12); t.ok(!kvNpcs(S.t / 60).length && !S.kv.visit, 'og hun er borte når kontrollen skulle vært over');
  t.ok(said(S).length === 1 && S.kv.n === 1 && S.kv.nOk === 1, 'ett ord og én kontroll, ikke to', [said(S).length, S.kv.n]);
  // over to the other quay in the harbour: she does not come along there either
  S = fresh(); b = S.boat; kvArrive(); min(3); const p1 = {...kvNpcs(S.t / 60)[0].p}; b.shift = {from:'main', to:'bunker', t0:S.t}; min(); K.set('berthPose', () => ({...Q, x:Q.x + 0.09})); b.shift = null; b.berth = 'bunker'; min(2);
  t.ok(same(kvNpcs(S.t / 60)[0].p, p1) && said(S).length === 1, 'båten går over til bunkerskaia: skipet ligger der hun lå'); K.set('berthPose', () => Q);
  // the boat that stays gets the whole half hour and the word as before
  S = fresh(); kvArrive(); min(KV.visitMin - 1); t.ok(!said(S).length && kvNpcs(S.t / 60).length === 1, 'en båt som blir liggende: hun er der hele halvtimen'); min();
  t.ok(said(S).length === 1 && /Vi så på /.test(said(S)[0]) && !/avsluttet/.test(said(S)[0]) && !S.kv.visit, 'og sier ordet sitt som før', said(S));
  // the catch landed while she looks: she has seen it
  S = fresh(); kvArrive(); min(5); S.hold = []; min(30); t.ok(/200 kg/.test(said(S)[0]), 'fangsten levert mens hun ser på: hun så den', said(S));

  // ---- from the field ----
  const field = o => fresh({status:'fishing', port:null, berth:null, pos:{x:pt.p.x - 5, y:pt.p.y}, ...o});
  S = field(); b = S.boat; kvArrive(); min(4, () => { b.pos = {x:b.pos.x + 0.02, y:b.pos.y}; });
  const f0 = kvNpcs(S.t / 60)[0].p; t.near((f0.x - b.pos.x) * 1000, K.kvOff(VESSELS.sjark.beam, KVS.kyst, 'sjo') * 1000, 0.1, 'båten som fisker og driver: hun ligger ved siden, som før');
  min(); const f1 = {...kvNpcs(S.t / 60)[0].p}; b.status = 'sailing'; b.v = 6; b.pos = {x:b.pos.x - 0.02, y:b.pos.y}; const fh = kvNpcs((S.t + 0.5) / 60)[0];
  t.ok(same(fh.p, f1) && fh.left, 'også før neste minutt er regnet: hun går ikke med båten de første sekundene', Math.round((fh.p.x - f1.x) * 1000)); b.pos = {x:b.pos.x - 0.1, y:b.pos.y}; min(); const f2 = kvNpcs(S.t / 60)[0];
  t.ok(f2 && same(f2.p, f1) && !(f2.v > 0), 'båten seiler fra feltet: hun blir liggende', f2 && Math.round(Math.hypot(f2.p.x - f1.x, f2.p.y - f1.y) * 1000));
  t.ok(said(S).length === 1 && /juksa/.test(said(S)[0]) && /avsluttet da dere dro/.test(said(S)[0]), 'ordet er om fisket hun så, ikke om seilingen', said(S));
  b.status = 'fishing'; min(3); t.ok(same(kvNpcs(S.t / 60)[0].p, f1) && said(S).length === 1, 'fisker båten igjen et annet sted, kommer hun ikke etter');
  // the trawl steered by hand is «sailing» with the gear out: the boat has not left her
  S = field({status:'sailing', slep:{st:'slep'}, v:3}); b = S.boat; kvArrive(); min(3, () => { b.pos = {x:b.pos.x + 0.09, y:b.pos.y}; }); min();
  t.ok(!said(S).length && Math.abs(kvNpcs(S.t / 60)[0].p.x - b.pos.x) < 0.1 && kvNpcs(S.t / 60)[0].v === 3, 'trålen slepes for hånd: hun går med', [said(S).length]);
  b.slep = null; t.ok(kvNpcs(S.t / 60)[0].v === 0 && kvNpcs(S.t / 60)[0].st === 'idle', 'trålen er oppe og båten går videre: hun ligger stille med en gang');
  // a visit in a save from before: the boat already on its way with the ship after it
  S = field({status:'sailing', v:6}); b = S.boat; kvState().visit = {t0:S.t - 10, hav:null, p:{x:b.pos.x + 0.012, y:b.pos.y}, hd:0, v:6, key:'s|1|1|0|sjark', b:{...b.pos}}; b.pos = {x:b.pos.x - 0.1, y:b.pos.y}; min(3, () => { b.pos = {x:b.pos.x - 0.1, y:b.pos.y}; });
  t.ok(said(S).length === 1 && kvNpcs(S.t / 60)[0].v === 0, 'et besøk i en eldre lagring: hun stopper der hun er', said(S));

  // ---- at sea aboard an ocean vessel: she lies off, and her boat is hoisted in ----
  S = field({type:'snokrabbe'}); b = S.boat; kvArrive(); S.kv.visit.hav = true; S.kv.visit.key = null; min(20); const h0 = {...kvNpcs(S.t / 60)[0].p}; b.status = 'sailing'; b.v = 10; min(); const h1 = kvNpcs(S.t / 60)[0];
  t.ok(h1 && same(h1.p, h0) && h1.vtype === 'kv90' && K.kvRib(S.t - h1.rib.t0).ph === 'davit' && said(S).length === 1, 'til havs: skipet blir der hun lå, og lettbåten er heist inn', h1 && [Math.hypot(h1.p.x - h0.x, h1.p.y - h0.y) * 1000, said(S).length]);

  // ---- another of your vessels followed meanwhile: she lies by the one she came to ----
  S = fresh(); kvArrive(); min(2); const e0 = {...kvNpcs(S.t / 60)[0].p}, v2 = {id:'v2'}; K.storeVessel(S.fleet[0]); for (const k of K.VKEYS) v2[k] = S[k]; v2.boat = {...S.boat, status:'sailing', port:null, pos:{x:Q.x - 40, y:Q.y}}; v2.hold = []; v2.sets = undefined;
  S.fleet.push(v2); K.bindVessel(v2); min(3); t.ok(S.cur === 'v2' && same(kvNpcs(S.t / 60)[0].p, e0) && !said(S).length, 'følger du en annen av båtene dine: hun ligger ved den hun kom til', [S.cur, said(S)]);
  min(30); t.ok(said(S).length === 1 && /200 kg/.test(said(S)[0]) && !/avsluttet/.test(said(S)[0]), 'og ser på fangsten der', said(S));

  // ---- nothing to look at, no check ----
  const set = o => ({id:'s1', kind:'garn', n:20, vid:S.cur, a:{x:1, y:1}, b:{x:1.3, y:1}, tSet:S.t, depth:50, acc:{}, ...o});
  S = fresh(); S.hold = []; t.ok(!kvReady(), 'tom båt ved kai: ingen kontroll');
  S.hold = hold(0); t.ok(!kvReady(), '0 kg om bord er også tomt'); S.hold = hold(5); t.ok(kvReady(), 'fangst om bord: kontroll');
  S.hold = []; S.sets = [set()]; t.ok(kvReady(), 'redskap i sjøen: kontroll'); S.sets = [set({lost:true})]; t.ok(!kvReady(), 'tapt redskap teller ikke'); S.sets = [set({vid:'annen'})]; t.ok(!kvReady(), 'en annen båts redskap teller ikke');
  S.sets = []; S.boat.status = 'idle'; t.ok(!kvReady(), 'tom båt som ligger stille på sjøen: ingen kontroll'); S.boat.status = 'fishing'; t.ok(kvReady(), 'båten fisker: kontroll');
  // the week's check waits for something to look at, and lapses with the week
  S = fresh(); S.hold = []; const st = kvState(); st.wk = weekOf(S.t / 60); st.at = S.t - 60; kvHour(); t.ok(!st.visit && st.at != null, 'ukas kontroll venter mens båten er tom'); S.hold = hold(80); kvHour(); t.ok(!!st.visit && st.at == null, 'og kommer når det er fangst om bord');
  S = fresh(); S.hold = []; const s2 = kvState(); s2.wk = weekOf(S.t / 60); s2.at = S.t - 60; S.t += 168 * 60; const R = Math.random; Math.random = () => 0.99; kvHour(); Math.random = R; t.ok(s2.at == null && !s2.visit, 'og faller bort når uka er over');

  // ---- where she lies, and the way round her ----
  S = fresh(); b = S.boat; kvArrive(); const q = kvPose(b), sh = KVS.kyst, L = VESSELS.sjark.len, B = VESSELS.sjark.beam; let hit = 0;
  const W = [Q, {x:Q.x - (L / 2 + 1) / 1000, y:Q.y + 1.5 * L / 1000}, {x:Q.x - 0.3, y:Q.y + 0.05}];   // (astern and out from the quay, as berthPath has it, and out of the harbour)
  for (let i = 1; i < W.length; i++) for (let u = 0; u <= 1; u += 0.05){ const x = W[i - 1].x + (W[i].x - W[i - 1].x) * u, y = W[i - 1].y + (W[i].y - W[i - 1].y) * u, hd = i === 1 ? 0 : Math.atan2(W[i].x - W[i - 1].x, W[i - 1].y - W[i].y);
    for (const [f, r] of [[1, 1], [1, -1], [-1, 1], [-1, -1], [0, 1], [0, -1]]){ const X = x + (Math.sin(hd) * L / 2 * f + Math.cos(hd) * B / 2 * r) / 1000, Y = y + (-Math.cos(hd) * L / 2 * f + Math.sin(hd) * B / 2 * r) / 1000; if (Math.abs(X - q.p.x) * 1000 < sh.B / 2 && Math.abs(Y - q.p.y) * 1000 < sh.L / 2) hit++; } }
  t.ok(hit === 0, 'ved kai ligger hun så båten kommer ut uten å gå gjennom henne (før midt utenfor båten)', [hit, Math.round((q.p.x - Q.x) * 1e4) / 10, Math.round((Q.y - q.p.y) * 1e4) / 10]);
  t.ok((Q.x - q.p.x) * 1000 - B / 2 - sh.B / 2 >= KV.gap.kai - 1e-6, 'og aldri nærmere enn fendrene');
  t.ok(typeof K.kvRound === 'function' && !K.kvRound({x:Q.x, y:Q.y}, {x:Q.x - 1, y:Q.y}, B, L).length, 'så lenge båten ligger ved henne, regnes ingen vei rundt');
  b.status = 'unmooring'; min(); const v = kvNpcs(S.t / 60)[0], A = {x:v.p.x + 0.06, y:v.p.y}, Z = {x:v.p.x - 1, y:v.p.y}, R1 = K.kvRound ? K.kvRound(A, Z, B, L) : [], box = p => Math.abs(p.x - v.p.x) * 1000 < sh.B / 2 + 2 && Math.abs(p.y - v.p.y) * 1000 < sh.L / 2 + 2;
  let thru = R1.length ? 0 : 1; const P = [A, ...R1, Z]; for (let i = 1; i < P.length; i++) for (let u = 0; u <= 1; u += 0.002) if (box({x:P[i - 1].x + (P[i].x - P[i - 1].x) * u, y:P[i - 1].y + (P[i].y - P[i - 1].y) * u})) thru++;
  t.ok(!thru && R1.length <= 2, 'Autonav legger veien rundt skipet båten har forlatt, minst 2 m klar av skroget', [R1.length, thru]);
  t.ok(K.kvRound && !K.kvRound(A, {x:A.x + 1, y:A.y}, B, L).length, 'og rett fram når hun ikke er i veien');
  // (from beside her: north is the way both of them lie, she is to the west of the boat here)
  const E = {x:v.p.x + (sh.B / 2 + 6 + B / 2) / 1000, y:v.p.y}, go = (dx, dy) => K.kvRound ? K.kvRound(E, {x:E.x + dx, y:E.y + dy}, B, L) : [], over = go(-1, 0)[0], aft = go(0, 1)[0];
  t.ok(over && Math.abs(over.x - E.x) < 1e-9 && (v.p.y - over.y) * 1000 > sh.L / 2 + L / 2, 'fra siden av henne og over på den andre siden: først fram til baugen hennes er klar', over && Math.round((v.p.y - over.y) * 1000));
  t.ok(aft && (aft.x - E.x) * 1000 > 2 * L, 'og akterut: først ut på den frie siden, ikke rundt inn i henne', aft && Math.round((aft.x - E.x) * 1000));
  t.ok(!go(1, 0).length && !go(1, -1).length, 'og bort fra henne: rett dit');
  K.set('npcStates', () => kvNpcs(S.t / 60)); K.FIX.boats = null; const near = K.fixBoats(v.p.x * 1000, v.p.y * 1000).length; K.FIX.boats = null; S.kv.visit.left = null; b.status = 'port'; const by = K.fixBoats(v.p.x * 1000, v.p.y * 1000).length;
  t.ok(near === 1 && by === 0, 'veien blant bryggene kjenner henne når båten har dratt, ikke mens den ligger ved henne', [near, by]);
}
