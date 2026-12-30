// The two kinds of yard (steg 326, core/06c-steder.js YARD_SMALL, YARD_QUAY, YARD_UP): the small yard takes boats of up to 21 m and the big one every
// boat; the real quay says which a place is; an ocean vessel always has a big yard within reach of the plants that take her; a refusal names the nearest
// yard that does; and a ship bought at a small yard, or lying at one, is put where she fits.
import { readFileSync } from 'node:fs';
export default function (t){
  const K = t.K, {PORTS, UNITS, VESSELS, NM} = K, d = (a, b) => Math.hypot(a.x - b.x, a.y - b.y);
  K.set('mapReadyAt', () => false);   // (no map packs here: the room to turn is asked in the game, tests/havtur.py)
  const V = PORTS.filter(p => p.stor !== undefined), sm = V.filter(p => !p.stor), st = V.filter(p => p.stor), hav = Object.keys(VESSELS).filter(k => VESSELS[k].cls === 'hav'), kyst = Object.keys(VESSELS).filter(k => VESSELS[k].cls !== 'hav');
  t.ok(sm.length > 50 && st.length > 40 && sm.length + st.length === PORTS.filter(p => p.sted === 'verft').length, 'hvert verft er enten lite eller stort (' + sm.length + ' små, ' + st.length + ' store)');
  t.ok(sm.every(p => / småbåtverft( (nord|sør|øst|vest))?( \d+)?$/.test(p.name)) && st.every(p => / storbåtverft( (nord|sør|øst|vest))?( \d+)?$/.test(p.name)), 'navnet sier hvilket slag det er, for eksempel ' + sm[0].name + ' og ' + st[0].name);
  t.ok(kyst.every(k => VESSELS[k].len <= K.YARD_SMALL) && hav.every(k => VESSELS[k].len > K.YARD_SMALL), 'kystbåtene er på 21 m eller mindre, havfiskebåtene er lengre');
  { const feil = []; for (const p of sm){ for (const k of hav) if (!K.placeWhy(p, k)) feil.push(p.name + ' ' + k); for (const k of kyst){ const w = K.placeWhy(p, k); if (w && /Småbåtverftet/.test(w[0])) feil.push(p.name + ' ' + k); } }
    t.ok(!feil.length, 'småbåtverftene tar alle kystbåtene og ingen havfiskebåt' + (feil.length ? ': ' + feil.slice(0, 5).join(', ') : '')); }
  { const feil = []; for (const p of st) for (const k in VESSELS){ const w = K.placeWhy(p, k); if (w && /Småbåtverftet/.test(w[0])) feil.push(p.name + ' ' + k); } t.ok(!feil.length, 'ingen båt får nei av lengden på et storbåtverft'); }
  // from every plant that takes an ocean vessel: how far to the nearest yard that takes her
  { let worst = [0]; const uten = []; for (const k of hav) for (const p of PORTS.filter(q => (q.mottak || q.havOnly) && !K.portWhy(q, k) && !K.innWhy(q, k))){ const y = K.nearestYard(p.p, k); if (!y){ uten.push(p.name + ' ' + k); continue; } const km = d(p.p, y.p); if (km > worst[0]) worst = [km, p.name, k, y.name]; }
    t.ok(!uten.length && worst[0] <= 90, 'ingen havfiskebåt har mer enn 90 km fra et mottak som tar henne til et verft som tar henne (lengst ' + worst[0].toFixed(0) + ' km: ' + worst.slice(1).join(', ') + ')'); }
  { const p = sm[0], w = K.placeWhy(p, 'bunntral'), y = K.nearestYard(p.p, 'bunntral'); t.ok(w && w[0].includes(y.name) && w[1].includes(y.name) && w[0].includes(Math.round(d(p.p, y.p) / NM) + ' nm'), 'neiet sier hvor nærmeste verft for båten er: ' + (w || [''])[0]); }
  t.ok(st.some(p => p.name === 'Longyearbyen storbåtverft'), 'Svalbard har et verft for alle båter: til fastlandet er det 500 nm');
  // the footprint and the looks
  t.ok(sm.every(p => { const U = UNITS[p.id]; return K.ugeo(U) === K.UNIT_V && 'vw'.includes(U.v) && U.c >= 0 && U.c < 4 && U.f[0] === K.UNIT_V.E; }) && st.every(p => K.ugeo(UNITS[p.id]) === K.UNIT_Y && UNITS[p.id].v === 'y'), 'småbåtverftene har den korte kaia og to utseender, storbåtverftene den lange');
  { const nv = sm.filter(p => UNITS[p.id].v === 'v').length; t.ok(nv > sm.length * 0.3 && nv < sm.length * 0.7, 'begge småbåtverftene er i bruk langs kysten (' + nv + ' med slipp, ' + (sm.length - nv) + ' med båtheis)'); }
  t.eq([K.yardLine(sm[0])[0], K.yardLine(PORTS.find(p => p.mottak))], ['Tar båter opp til 21 m', null], 'linja der verftet åpnes');
  t.ok(st.filter(p => K.yardLine(p)[0] === 'Tar alle båter').length > st.length * 0.8, 'de aller fleste storbåtverftene tar alle båter (' + st.filter(p => K.yardLine(p)[0] !== 'Tar alle båter').map(p => p.name + ': ' + K.yardLine(p)[0]).join(', ') + ')');
  // bought or lying at a small yard
  { K.set('S', K.newState()); const S = K.get('S'), p = sm[3]; t.eq([K.yardFor('sjark', p.id), K.yardFor('bunntral', p.id) !== p.id, K.portById(K.yardFor('bunntral', p.id)).stor], [p.id, true, true], 'en sjark leveres der hun kjøpes, en tråler ved et storbåtverft');
    S.boat.status = 'port'; S.boat.port = p.id; S.boat.type = 'sjark'; const a = K.yardMove(); S.boat.type = 'bunntral'; const b = K.yardMove();
    t.ok(a === null && b && b.stor && S.boat.port === b.id && S.boat.pos.x === b.p.x && S.trail[0].port === b.id, 'en båt som ikke hører til på småbåtverftet, flyttes, den andre ligger der hun lå');
    S.boat.pos = {...p.p}; S.boat.port = p.id; t.ok(!K.placesNear(p.p, 'verft', 1000).some(x => x.pt.stor === false && x.pt !== p), 'og hun får bare verft som tar henne, foreslått'); }
  // no way round it (Codex' control of #1131, 30.12.2026: a trawler was delivered to Avaldsnes småbåtverft): the delivery, the broker, the mooring by hand, the end of
  // a route and a tow ask the length too, and a save from before is put right
  { K.set('S', K.newState()); const S = K.get('S'); K.ensureFleet(); S.me = S.cur; S.cash = 1e7; S.boat.status = 'port'; const p = sm.find(q => q.name === 'Avaldsnes småbåtverft') || sm[0], big = K.yardFor('bunntral', p.id), langt = st.find(q => q.id !== big && !K.placeWhy(q, 'bunntral') && d(q.p, p.p) > 60);
    const T = K.newVesselObj('bunntral', langt.id), J = K.newVesselObj('sjark', langt.id), bT = K.vget(T, 'boat'), bJ = K.vget(J, 'boat'); bT.status = bJ.status = 'port'; const c0 = S.cash;
    t.eq([K.mktDeliver(T.id, p.id), S.cash], ['small', c0], 'levering: en tråler til ' + p.name + ' får nei før noe er betalt'); t.eq([K.mktDeliver(T.id, big), K.mktDeliver(J.id, p.id)], [null, null], 'til verftet som tar henne går det, og sjarken får komme til småbåtverftet');
    const M = K.mktState(); M.del = [{vid:T.id, from:langt.id, to:p.id, H1:5, kr:9000}]; K.mktHour(5); t.eq([bT.port, M.del.length], [big, 0], 'en levering fra før regelen ender på verftet som tar henne');
    t.eq([K.mbYardNear(p.p, 'bunntral').id, K.mbYardNear(p.p, 'sjark').id, K.mbYardNear(p.p).id], [big, p.id, p.id], 'Kystmegleren: hun legges ut ved et verft som tar henne');
    const n = S.fleet.length; K.mbApply([{id:91, kind:'boat', listing:9, kr:0, data:{vessel:{type:'bunntral', name:'Storegg', equip:{}, lic:null}, from:p.id, port:p.id, price:1, name:'Storegg'}}, {id:92, kind:'boat', listing:10, kr:0, data:{vessel:{type:'bunntral', name:'Haltens', equip:{}, lic:null}, from:langt.id, port:p.id, price:1, name:'Haltens'}}]);
    const [a, b] = S.fleet.slice(n), D = M.del.find(x => x.vid === b.id); t.eq([K.vget(a, 'boat').port, K.vget(b, 'boat').port, D && D.to], [big, langt.id, big], 'og en som er kjøpt der, eller seiles dit, kommer til samme verft');
    // a save from before: the delivery and the sale follow her when she is moved herself; there and back to one place is called off and paid back
    M.del = [{vid:T.id, from:p.id, to:langt.id, H1:9, kr:7000}, {vid:a.id, from:p.id, to:big, H1:9, kr:4000}]; bT.port = big; bT.sale = {port:p.id}; K.mktYardFix(); delete bT.sale.x; t.eq([M.del[0].from, M.del[0].to, bT.sale.port, M.del[1].from], [big, langt.id, big, p.id], 'en lagring fra før: leveringen og salget følger henne'); bT.sale = null;
    const c1 = S.cash; K.mktHour(8); t.eq([M.del.length, S.cash - c1], [1, 4000], 'leveringen til der hun nå ligger, avlyses, og pengene kommer tilbake');
    // by hand, by a route and in tow
    K.set('berthPose', () => null); const kan = ty => { S.boat.type = ty; return K.moorAll(p.p, 0.2).some(o => o.id === p.id); }; t.eq([kan('bunntral'), kan('kyst21')], [false, true], 'for hånd: småbåtverftet er ikke et sted å fortøye for tråleren, men for båten på 21 m');
    const inn = ty => { S.boat.type = ty; S.boat.status = 'sailing'; S.boat.port = null; S.boat.pos = {...p.p}; S.trail = []; const w = {x:p.p.x, y:p.p.y, port:p.id, fish:0}; S.plan = {wps:[w], idx:0, speed:6}; K.arrive(w); return [S.boat.status, S.boat.port]; };
    t.eq([inn('bunntral'), inn('kyst21')], [['idle', null], ['port', p.id]], 'en rute dit stopper utenfor for tråleren'); S.boat.type = 'bunntral'; S.boat.status = 'idle'; K.dock(p.id); t.eq(S.boat.port, big, 'et slep dit ender på verftet som tar henne');
    S.boat.status = 'tow'; S.log = []; K.towDone({port:p.id, keep:true, fee:0}); t.ok(S.boat.port === big && S.log.some(l => l.no.includes(K.portById(big).name)) && !S.log.some(l => l.no.includes('Slept inn til ' + p.name)), 'og redningsskøyta sier stedet hun faktisk ligger', S.log.map(l => l.no));
    t.eq([K.nearestPort(p.p).id, K.nearestPort(p.p, 'kyst21').id, K.yardSmall(K.nearestPort(p.p, 'bunntral'), 'bunntral')], [p.id, p.id, false], 'nærmeste havn på hjemturen er aldri et verft som ikke tar henne'); }
  const py = [...readFileSync(new URL('../../tools/steder/fotavtrykk.py', import.meta.url), 'utf8').match(/^VERFT_OPP = \{(.*)\}/m)[1].matchAll(/'([\w-]+)'/g)].map(m => m[1]);
  t.ok(py.sort().join() === [...K.YARD_UP].sort().join(), 'fotavtrykk.py kjenner de samme fem som er store tross kort kai');
  // the bench's long trips (tools/autonav/langeturer.json), each with its own boat: a place that does not take her is a trip nobody sails
  { const L = JSON.parse(readFileSync(new URL('../../tools/autonav/langeturer.json', import.meta.url), 'utf8')), T = Array.isArray(L) ? L : Object.values(L).find(Array.isArray), nei = [];
    for (const s of T) for (const e of [s.fra, s.til]) if (e.port){ const p = PORTS.find(q => q.id === e.port); if (!p || K.placeWhy(p, s.bat)) nei.push(s.id + ' ' + s.bat + ' ' + (p ? p.name : e.port)); }
    t.ok(T.length >= 41 && !nei.length, 'langturene i autonav-prøven går bare mellom steder som tar båten' + (nei.length ? ': ' + nei.join(', ') : '')); }
}
