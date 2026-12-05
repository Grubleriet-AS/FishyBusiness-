// #341: live fish over the quota goes back to the sea (høstingsforskriften FOR-2021-12-23-3910 § 51 a: «Levedyktig fangst høstet i strid
// med bestemmelser gitt i eller med hjemmel i havressursloven. Slik fangst skal straks slippes på sjøen»). One rule (relLive) asks landConf
// what one more fish would add to what is confiscated, and lets it go when the fish is alive for the gear: the jig always, the line a share
// (RELEASE), nets and the rest never; shellfish never (the snow crab over its minimum size is always landed). Dead fish is landed as before.
// The chart is not loaded here, so the place is stubbed as in haillbestand.test.mjs.
export default function (t){
  const K = t.K;
  const EPOCH = K.EPOCH, H = (Date.UTC(2027, 2, 10, 12) - EPOCH) / 36e5, p = {x:300.4, y:400.7};   // March: no fresh-fish allowance
  const seed = n => { let a = n; K.get('Math').random = () => { a = a + 0x6D2B79F5 | 0; let x = Math.imul(a ^ a >>> 15, 1 | a); x = x + Math.imul(x ^ x >>> 7, 61 | x) ^ x; return ((x ^ x >>> 14) >>> 0) / 4294967296; }; };
  const mk = () => { const S = K.newState(); K.set('S', S); K.ensureFleet(); K.applyVessel(); S.me = S.cur; S.tripOwner = true; S.lang = 'no'; S.tut = 0; S.t = Math.round(H * 60); return S; };
  const fish = (sp, kg) => ({sp, kg, fresh:90, bled:true, iced:true, cls:1, hook:true, hr:0, n:1});
  let S = mk();

  // ---- the jig (fish() in 05-vessels.js): only cod in the sea, the quota taken, two hours. Nothing comes aboard, the stock keeps what
  // went back, and the log says it once
  const jig = (used, mins) => { S = mk(); seed(7); K.quotaState().torsk = used ? K.codLimitNow(H) : 0;
    const b = S.boat; b.type = 'trebat'; K.applyVessel(); b.pos = {...p}; b.status = 'fishing'; b.fishUntil = null; b.gop = null; b.deckStop = false; b.trip = null;
    S.hold = []; S.facc = {}; S.fnext = {}; S.fsess = null; S.stock = {}; const log0 = (S.log || []).length;
    for (let m = 0; m < mins; m++){ S.t = Math.round(H * 60) + m; K.fish(S.t / 60, 5, 0.6); }
    const cod = S.hold.filter(x => x.sp === 'torsk').reduce((a, x) => a + x.kg, 0), said = (S.log || []).slice(log0).filter(l => /§ 51/.test(JSON.stringify(l))).length;
    return {cod, rel:(S.stats.relQ || {}).torsk || 0, said}; };
  K.set('isLand', () => false); K.set('depthF', () => 60); K.set('baseAt', () => 1); K.set('skreiShare', () => 0.3);
  K.set('density', sp => sp === 'torsk' ? 2 : 0);
  K.set('ruBlockMsg', () => null); K.set('recCatch', () => {}); K.set('biteF', () => 1); K.set('motionHere', () => ({f:1})); K.set('deckPending', () => 0); K.set('jigWear', () => {}); K.set('jigQ', () => 1);
  const JH = K.JIG.hand; K.set('workTeam', () => ({n:1, eff:1, sum:JH}));
  const full = jig(true, 120), room = jig(false, 120);
  t.ok(room.cod > 5 && room.rel === 0, 'juksa, kvoten ikke tatt: torsken kommer om bord (' + room.cod.toFixed(1) + ' kg)');
  t.ok(full.cod === 0 && full.rel > 5, 'juksa, kvoten tatt: ingen torsk om bord, ' + full.rel.toFixed(1) + ' kg sluppet levende');
  t.eq(full.said, 1, 'og loggen sier det én gang');

  // ---- the line (landFish in 10-gear.js): the quota taken, a haul of cod; most goes back alive, the dead share is landed (and confiscated)
  S = mk(); seed(5); K.quotaState().torsk = K.codLimitNow(H); S.hold = [];
  const g = {rel:0}; K.landFish('torsk', 400, 'line:hyse', 0, p, H, true, 100, g);
  const kept = S.hold.filter(x => x.sp === 'torsk').reduce((a, x) => a + x.kg, 0), back = (S.stats.relQ || {}).torsk || 0;
  t.ok(back > 0 && kept > 0 && kept / (kept + back) > 0.1 && kept / (kept + back) < 0.3 && g.rel > 0,
    'line, kvoten tatt: de fleste slippes levende (' + back.toFixed(0) + ' kg), den døde andelen landes (' + kept.toFixed(0) + ' kg), og trekket teller dem');

  t.ok(typeof K.relLive === 'function' && typeof K.confMore === 'function', 'relLive og confMore finnes');
  if (typeof K.relLive !== 'function' || typeof K.confMore !== 'function') return;
  S = mk();
  // ---- the rule
  K.quotaState().torsk = K.codLimitNow(H);   // the cod quota is taken
  S.hold = [fish('torsk', 40), fish('hyse', 20)]; S.boat.byc = {x:{kg:5, cod:1}};
  const hold0 = JSON.stringify(S.hold), byc0 = JSON.stringify(S.boat.byc);
  t.near(K.confMore('torsk', 4, H), 4, 1e-6, 'kvoten tatt: hele den neste torsken ville blitt inndratt');
  t.eq([JSON.stringify(S.hold), JSON.stringify(S.boat.byc)], [hold0, byc0], 'spørsmålet endrer ikke lasten eller bifangsttellingen');
  t.ok(K.relLive('torsk', 4, 'juksa', H), 'juksa: levende torsk over kvoten slippes');
  t.ok(!K.relLive('torsk', 4, 'garn', H), 'garn: fisken er død, den landes (og inndras)');
  t.ok(!K.relLive('hyse', 4, 'juksa', H), 'hysa innenfor reglene beholdes');
  t.ok(!K.relLive('snokrabbe', 1, 'juksa', H) && !K.relLive('krabbe', 1, 'teine', H), 'skalldyr slippes aldri her (snøkrabbe over minstemål skal alltid i land)');
  seed(3); let n = 0; for (let i = 0; i < 2000; i++) if (K.relLive('torsk', 4, 'line', H)) n++;
  t.ok(n / 2000 > 0.75 && n / 2000 < 0.85, 'line: en levedyktig andel slippes, resten er død og landes (' + (n / 20).toFixed(1) + ' %)');
  K.quotaState().torsk = 0;
  t.ok(!K.relLive('torsk', 4, 'juksa', H) && K.confMore('torsk', 4, H) < 1e-6, 'kvoten ikke tatt: torsken beholdes');

  // ---- the control of #341. A: a bycatch count left from an earlier hold (the hold emptied without a landing) does not count: bycAdd
  // clears it when the hold is empty, before the fish goes in, as addCatch does. F: landConf failing lets nothing go (land as before)
  S = mk(); K.quotaState().torsk = 0; S.hold = []; S.boat.byc = {skag:{kg:100, cod:60}};
  t.ok(K.confMore('torsk', 4, H) < 1e-6 && !K.relLive('torsk', 4, 'juksa', H), 'tom last med en gammel bifangsttelling: torsken beholdes');
  const LC = K.landConf; K.set('landConf', () => { throw new Error('prøve'); });
  let threw = false, r = null; try { r = K.relLive('torsk', 4, 'juksa', H); } catch (e){ threw = true; }
  t.ok(!threw && r === false, 'landConf feiler: ingenting slippes, fisket går videre');
  // B: the cost. Under the quota a haul asks landConf now and then, not twice for every fish; over it, a run of fish let go (the hold
  // unchanged) asks once
  let calls = 0; K.set('landConf', (...a) => { calls++; return LC(...a); });
  S = mk(); seed(9); K.quotaState().torsk = 0; S.hold = []; K.landFish('torsk', 400, 'line:hyse', 0, p, H, true, 100, {rel:0});
  const nIn = S.hold.reduce((a, x) => a + (x.sp === 'torsk' ? x.n : 0), 0), cIn = calls;
  t.ok(nIn > 50 && cIn <= 12, 'under kvoten: ' + cIn + ' spørsmål til landConf for ' + nIn + ' fisk');
  S = mk(); seed(9); K.quotaState().torsk = K.codLimitNow(H); S.hold = []; calls = 0; K.landFish('torsk', 400, 'line:hyse', 0, p, H, true, 100, {rel:0});
  const nOut = S.hold.reduce((a, x) => a + (x.sp === 'torsk' ? x.n : 0), 0) + Math.round(((S.stats.relQ || {}).torsk || 0) / 3);
  t.ok(calls < nOut, 'over kvoten: ' + calls + ' spørsmål for rundt ' + nOut + ' fisk (de som slippes etter hverandre, spør ikke på nytt)');
  K.set('landConf', LC);
}
