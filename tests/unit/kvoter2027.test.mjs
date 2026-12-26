// The coast's quotas for 2027 as adopted (steg 298 KK27): «Forskrift om regulering av fisket etter torsk, hyse og sei nord for 62° N i 2027»,
// J-254-2026, read on fiskeridir.no 23.12.2026. The figures here are written off the regulation's own tables (tonnes), not worked out of the
// game's constants: § 2 and § 5 the groups, § 16 cod, § 18 haddock, § 19 saithe, §§ 21–23, 26 and 27 the open group, §§ 17 and 25 the
// fresh-fish scheme, §§ 6 a and 6 b the 10 % on the cod between the years. And what the game does with them: the landing (landConf), the
// meters (rmMeters), the plan's room (turRoom), a right moved in the company (mbMove, mbStruct), and a cooperation (coopPart)
import {readFileSync} from 'node:fs';
export default function (t){
  const K = t.K, {newState, ensureFleet, newVesselObj, vget, withVessel, HJ, licQ, licExtra, yearQuota, yearH, hOfDoy, doyOf, codLimits, codLimitNow, quotaState, landConf, rmMeters, PORTS, portServices} = K;
  const Hy = (y, d) => hOfDoy(y, d == null ? 100 : d), port = PORTS.find(p => portServices(p).mottak).id;
  const mk = (y, d) => { const S = newState(); S.qseed = K.get('WORLD_SEED'); S.t = Hy(y, d) * 60; K.set('S', S); ensureFleet(); S.boat.status = 'port'; S.boat.port = port; return S; };
  const boat = (S, type) => { S.boat.type = type; K.applyVessel(); };
  const L = (id, x) => { const l = Object.assign({id, hl:HJ[id].hl, since:2024, landY:2026, st:[]}, x || {}); licExtra(l); return l; };
  const fish = (sp, kg) => ({sp, kg, n:Math.round(kg / 3), fresh:90, bled:true, iced:true, cls:1, hook:true});

  // ---- the groups and the units (§§ 2, 5 and 16)
  mk(2027); const Y = yearQuota(2027);
  t.eq([Y.tac.torsk, Y.nor.torsk, Y.nor.hyse, Y.nor.sei], [325000, 156997, 88973, 114521], 'totalkvoten for torsk og Norges kvoter 2027 (§ 2)');
  t.eq([Y.open.Q, Y.open.ff], [10393, 965], 'åpen gruppe torsk 2027, og ferskfiskordningens del (§ 5)');
  t.near(Y.unit.u11, 7.7752, 1e-9, 'kvoteenheten under 11 m (§ 16)'); t.near(Y.unit.g11, 6.9836, 1e-9, '11–14,99 m'); t.near(Y.unit.g15, 7.0265, 1e-9, '15–20,99 m');
  // ---- the vessel quotas by quota length: cod (§ 16), haddock [most, guaranteed] and saithe (§§ 18 and 19), on a boat of her own length
  const R = {u7:[6.9, 9841, 105695, 5033, 122026, 3936], h7:[7.9, 11630, 123625, 5887, 142721, 4604], h8:[8.9, 13826, 147213, 7010, 170420, 5497], h9:[9.9, 16916, 182127, 8673, 210836, 6801],
    h10:[10.9, 18298, 194390, 9257, 225047, 7260], h14:[14.9, 37197, 117644, 19607, 46060, 15353], h20:[20.9, 73035, 106677, 35559, 62309, 31154]};
  t.eq(Object.keys(R).sort(), Object.keys(HJ).sort(), 'alle hjemmelslengdene i spillet er med i tabellen her');
  for (const id in R){ const [len, ...w] = R[id], q = licQ({id}, Hy(2027), len); t.eq([q.torsk, ...q.hyse, ...q.sei], w, HJ[id].hl + ' i 2027: torsk, hyse og sei som i §§ 16, 18 og 19'); }
  t.eq([licQ({id:'h10'}, Hy(2027), 11).hyse[0], licQ({id:'h10'}, Hy(2027), 11).sei[0], licQ({id:'h10'}, Hy(2027), 15).sei[0]], [101823, 116153, 61707], '10–10,9 m på en større båt: de andre kolonnene i §§ 18 og 19');
  t.eq([licQ({id:'h14'}, Hy(2027), 10.9).hyse[0], licQ({id:'h14'}, Hy(2027), 15).sei[0], licQ({id:'h20'}, Hy(2027), 21).sei[0]], [215681, 30706, 46731], '… og for 14–14,9 og 20–20,9 m');
  { const w = 73035 + 0.9 * 73035, q = licQ(L('h20', {st:[{id:'h20', kf:HJ.h20.kf * 0.9, from:2026, until:2046}]}), Hy(2027), 20.9).torsk; t.near(q, w, 5, 'en strukturkvote regnes med årets kvoteenhet og faktor (§ 16)'); }
  t.eq([licQ({id:'h14'}, Hy(2026), 14.9).torsk, licQ({id:'h14'}, Hy(2026), 14.9).sei[0]], [37994, 67140], '2026 står som før');
  // the admin page measures the players' landings against the same group quotas (src/admin/visning/okonomi.js HAVQ)
  { const src = readFileSync(new URL('../../src/admin/visning/okonomi.js', import.meta.url), 'utf8'), Q = new Function('return ' + src.match(/const HAVQ = (\{[\s\S]*?\}\});/)[1])()[2027];
    t.eq([Q['open:torsk'], Q['lukket:torsk'], Q['open:hyse'], Q['lukket:hyse'], Q['open:sei'], Q['lukket:sei']], [Y.chain.open, Y.chain.lukket, Y.nor.hyse, Y.nor.hyse, Y.nor.sei, Y.nor.sei], 'admin måler mot de samme gruppekvotene i 2027'); }
  // ---- the open group (§§ 21–23, 26 and 27)
  t.eq([Y.open.max, Y.open.guar, Y.open.kyst, Y.open.alder, Y.open.hyseG, Y.open.seiMax, Y.open.seiG], [[4, 5.6, 6.4], [3, 4.2, 4.8], 3, 2, [4, 5.6, 6.4], 30, 4], 'åpen gruppe 2027 (§§ 21–23, 26 og 27)');
  t.ok(yearQuota(2026).open.seiMax == null && K.openSeiMax(Hy(2026)) === Infinity && K.openSeiMax(Hy(2027)) === 30000, 'taket på seien i åpen gruppe: ingen i 2026, 30 t i 2027');
  { const a = yearQuota(2028), f = a.unit.g11 / 6.9836, n = a.nor.torsk / 156997; t.ok(Math.abs(f - n) < 0.06 * n && a.open.seiMax > 0, '2028 regnes ut fra 2027-reguleringen: enheten følger den norske kvoten (' + f.toFixed(2) + ' mot ' + n.toFixed(2) + ')'); }
  // ---- the fresh-fish scheme starts on the last Monday of June: 29 June 2026 and 28 June 2027 (§§ 17 and 25)
  t.eq([K.ffStart(2026), K.ffStart(2027)], [doyOf(2026, 6, 29), doyOf(2027, 6, 28)], 'ferskfiskordningen starter 29.6.2026 og 28.6.2027');
  t.eq([K.ffPlan(2027, 'open')[0][0], K.ffPlan(2027, 'lukket')[0][0]], [doyOf(2027, 6, 28), doyOf(2027, 6, 28)], 'og planen for begge gruppene følger den');

  // ---- the open group's saithe: 30 t, then 20 % of the landing (§ 27); what was taken south of 62° N is on no quota here
  { const S = mk(2027); boat(S, 'trebat'); S.lic = null; const q = K.freshQuota(), H = S.t / 60; q.sei = 29000; S.hold = [fish('sei', 5000), fish('lange', 1000)];
    let C = landConf(H, q, 'open'); t.near(C.confBy.sei * 5000, 3800, 1, '29 t landet og 5 t om bord med 1 t lange: 20 % av 6 t er lov, 3,8 t inndras'); t.ok(!C.confBy.lange, 'lange inndras ikke');
    q.sei = 27000; C = landConf(H, q, 'open'); t.near(C.confBy.sei * 5000, 2000, 1, '27 t landet: 3 t går på taket og 2 t inndras');
    q.sei = 1000; C = landConf(H, q, 'open'); t.ok(!C.confBy.sei, 'med god plass på taket inndras ingenting');
    let m = rmMeters(H).find(x => x.sp === 'sei'); t.ok(m && m.kind === 'max' && m.limit === 30000 && m.used === 1000 && m.aboard === 5000 && m.state === 'ok', 'måleren for seien i åpen gruppe: 30 t');
    q.sei = 0; S.hold = [fish('torsk', 500)]; t.ok(!rmMeters(H).find(x => x.sp === 'sei'), 'og ingen måler før hun har sei');
    q.sei = 29000; S.hold = [fish('sei', 5000), fish('lange', 1000)]; S.boat.byc = {nsjo:{kg:6000, cod:0}}; C = landConf(H, q, 'open'); t.ok(!C.confBy.sei && C.so.sei === 5000, 'samme fangst tatt sør for 62° N: ingenting inndras');
    m = rmMeters(H).find(x => x.sp === 'sei'); t.ok(m && m.aboard === 0, 'og måleren teller den ikke'); S.boat.byc = {};
    t.eq([K.turRoom('sei', H), (() => { q.sei = 31000; return K.turRoom('sei', H); })()], [1000, 0], 'planen for turen har plass til resten av taket');
    S.t = Hy(2026) * 60; t.ok(!landConf(Hy(2026), {...q, sei:90000}, 'open').confBy.sei, 'i 2026 er seien fri i åpen gruppe'); }
  // ---- the closed group: the maximum quotas of haddock (30 %) and saithe (20 %), south of 62° N not on them
  { const S = mk(2027); boat(S, 'kyst15'); S.lic = L('h14'); const q = K.freshQuota(), H = S.t / 60; q.hyse = 117644; S.hold = [fish('hyse', 6000), fish('lange', 4000)];
    let C = landConf(H, q, 'lukket'); t.near(C.confBy.hyse * 6000, 3000, 1, 'hyse over maksimalkvoten: 30 % av landingen er lov (§ 18), resten inndras');
    S.boat.byc = {nsjo:{kg:10000, cod:0}}; C = landConf(H, q, 'lukket'); t.ok(!C.confBy.hyse && C.so.hyse === 6000, 'hysa tatt sør for 62° N går ikke på maksimalkvoten'); S.boat.byc = {}; }

  // ---- the 10 % on the cod (§§ 6 a and 6 b): over this year, off the next; unused, on to the next
  { const S = mk(2026, 340); boat(S, 'kyst15'); S.lic = L('h14'); const q = K.freshQuota(); q.torsk = 37994 + 3000;
    t.eq(codLimitNow(S.t / 60), 37994 + 3799, '2026: fartøykvoten 37,994 t og 10 %'); t.eq(K.codOverKg(S.lic, S.t / 60, q), 3000, '3 t er fisket over');
    { S.hold = [fish('torsk', 1500)]; const C = landConf(S.t / 60, q, 'lukket'); t.near(C.codQ, 799, 1, 'av 1,5 t til er 0,8 t lov, og resten inndras'); t.near(C.codConf + C.codFF, 701, 1, 'resten er ikke på kvoten'); S.hold = []; }
    S.t = Hy(2027, 1) * 60; quotaState(); t.eq([S.lic.flex.y, S.lic.flex.kg], [2027, -3000], 'året etter er 3 t trukket fra'); t.eq(codLimitNow(S.t / 60), 37197 - 3000 + 3720, '2027: 37,197 t, minus 3 t, og 10 % på nytt');
    t.ok(S.log.some(x => /Kvotefleks på torsken for/.test(x.no || x[1] || JSON.stringify(x))), 'og loggen sier det'); const n = S.log.length; quotaState(); K.quotaNewYear(2027); t.eq([S.lic.flex.kg, S.log.length], [-3000, n], 'bare én gang'); }
  { const S = mk(2026, 340); boat(S, 'kyst15'); S.lic = L('h14'); K.freshQuota().torsk = 20000; S.t = Hy(2027, 1) * 60; quotaState(); t.eq(S.lic.flex.kg, 3799, 'mye ufisket: høyst 10 % av 2026-kvoten blir med'); }
  { const S = mk(2026, 340); boat(S, 'trebat'); S.lic = null; K.freshQuota().torsk = 1000; S.t = Hy(2027, 1) * 60; quotaState(); t.ok(!S.lic && codLimits(S.t / 60).max === Math.round((yearQuota(2027).open.max[K.lenGroup()]) * 1000) + K.openAdd(S.t / 60).sum, 'åpen gruppe har den ikke'); }
  // the boat that lay still all of 2027: its turn is taken year by year
  { const S = mk(2026, 340); boat(S, 'kyst15'); S.lic = L('h14'); K.freshQuota().torsk = 37994 + 3000; const l = S.lic, q = S.quota; K.codFlexTurn(l, q, 2028); t.eq([l.flex.y, l.flex.kg], [2028, 3720], 'lå stille hele 2027: overfisket fra 2026 er dekket av 2027-kvoten, og 10 % av den blir med til 2028'); }
  // the fleet's other boats get theirs at the turn of the year too, also when it is told before the boat is used
  { const S = mk(2026, 340), v = newVesselObj('kyst15', port); S.fleet.push(v); v.lic = L('h14'); v.quota = {y:2026, torsk:40000, hyse:0, sei:0}; S.t = Hy(2027, 1) * 60; K.quotaNewYear(2027);
    t.eq(v.lic.flex.kg, 37994 - 40000, 'en annen båt i rederiet: 2 t over er trukket fra'); withVessel(v, () => quotaState()); t.eq(v.lic.flex.kg, -2006, 'og ikke en gang til når hun tas i bruk'); }

  // ---- a right that is moved in the company takes its 10 % along: the debt is not lost by taking it off and putting it back
  { const S = mk(2026, 340), a = newVesselObj('kyst15', port), b = newVesselObj('kyst15', port); S.fleet.push(a, b); a.lic = L('h14'); a.quota = {y:2026, torsk:40000, hyse:0, sei:0}; S.t = Hy(2027, 5) * 60; K.quotaNewYear(2027);
    const r = K.mbMove({v:a}, {v:b}, S.t / 60); t.ok(r.ok && vget(b, 'lic').flex && vget(b, 'lic').flex.kg === -2006, 'flyttet til en annen båt: trekket følger med (' + (r.err || 'ok') + ')'); }
  { const S = mk(2026, 340), a = newVesselObj('kyst15', port), b = newVesselObj('kyst15', port); S.fleet.push(a, b); a.lic = L('h14'); a.quota = {y:2026, torsk:40000, hyse:0, sei:0};
    const r = K.mbMove({v:a}, {free:true}, S.t / 60), F = K.kmFreeList(); t.ok(r.ok && F.length === 1, 'tatt av før nyttår og satt på etter');
    S.t = Hy(2027, 5) * 60; K.quotaNewYear(2027); const r2 = K.mbMove({free:0}, {v:b}, S.t / 60); t.ok(r2.ok && vget(b, 'lic').flex && vget(b, 'lic').flex.y === 2027 && vget(b, 'lic').flex.kg === -2006, 'trekket er der likevel (' + JSON.stringify(vget(b, 'lic') && vget(b, 'lic').flex) + ')'); }

  // ---- a cooperation (§ 31): her own quota and what came over from last year first, then the partner's, then her own 10 %
  { const S = mk(2027); boat(S, 'trebat'); const l = L('h9', {coop:{y:2027, id:'h8', name:'x', crew:-1}, flex:{y:2027, kg:1000}}); S.lic = l; const H = S.t / 60, q = K.freshQuota(), P = 13826;
    t.near(codLimitNow(H), 16916 + P + 1000 + 1692, 2, 'taket: egen kvote, partnerens, 1 t fra i fjor og 10 % av egen');
    q.torsk = 17000; t.near(K.coopPart(l, H, q, 1500), 584, 1, 'egen kvote og fjorårets tonn først: 0,9 t igjen av dem, så 0,6 t på partnerens');
    q.coopT = 584; q.torsk = 18500; t.near(K.coopPart(l, H, q, 20000), P - 584, 2, 'aldri mer på partnerens enn det som er igjen av den');
    q.coopT = P; q.torsk = 17916 + P + 1000; t.near(K.codOverKg(l, H, q), 1000, 2, 'resten er hennes egne 10 %'); K.codFlexTurn(l, q, 2028); t.near(l.flex.kg, -1000, 2, 'og trekkes fra hennes kvote året etter');
    t.eq(K.coopPart({...l, coop:{...l.coop, end:true}}, H, q, 500), 0, 'et avsluttet samarbeid tar ingenting'); }
  { const S = mk(2027); S.lic = L('h9', {coop:{y:2027, id:'h8', name:'x', crew:-1}}); const q = {y:2027, torsk:16916 + 5000}; t.near(K.coopDone(S.lic, S.t / 60, q), 5000, 2, 'en lagring fra før: det over egen kvote regnes som landet på partnerens'); }

  // ---- what Codex found in the PR (23.12.2026)
  // saithe that becomes bait is on the same cap as saithe that is landed (§ 27); what was taken south of 62° N is on no quota here
  { const f0 = globalThis.fmt; globalThis.fmt = String; const S = mk(2027); boat(S, 'trebat'); S.lic = null; S.tripOwner = true; S.boat.byc = {}; const q = quotaState(); q.sei = 29000; S.hold = [fish('sei', 5000)];
    t.eq(K.access(), 'open', 'båten er i åpen gruppe'); t.near(K.baitOwnRoom('sei'), 1000, 0.01, 'åpen gruppe med 29 t sei på taket: 1 t til kan bli agn');
    t.near(K.baitFromHold('sei', 1500), 1000, 0.01, 'og ikke mer tas fra lasten'); t.near(q.sei, 30000, 0.01, 'agnet teller på taket'); t.near(K.baitOwnRoom('sei'), 0, 0.01, 'taket nådd: ingenting mer blir agn'); t.eq(K.baitFromHold('sei', 100), 0, 'heller ikke 100 kg');
    S.boat.byc = {nsjo:{kg:4000, cod:0, hyse:0, sei:3000}}; t.near(K.baitOwnRoom('sei'), 3000, 0.01, '3 t av seien om bord er tatt sør for 62° N: den kan bli agn');
    t.near(K.baitFromHold('sei', 500), 500, 0.01, '500 kg av den til agn'); t.near(q.sei, 30000, 0.01, 'og den teller ikke på taket'); t.near(K.sorThs().sei, 2500, 0.01, '2,5 t er igjen av den');
    // herring and mackerel that become bait take nothing off the saithe's count (Codex, 23.12.2026)
    S.hold = [fish('sei', 1000), fish('sild', 1000), fish('makrell', 1000)]; S.boat.byc = {nsjo:{kg:3000, cod:0, hyse:0, sei:1000}}; q.sei = 30000; const mak0 = q.makrell || 0;
    t.near(K.baitFromHold('sild', 1000), 1000, 0.01, '1 t sild til agn'); t.near(K.baitFromHold('makrell', 400), 400, 0.01, 'og 400 kg makrell'); t.near((q.makrell || 0) - mak0, 400, 0.01, 'makrellen teller på makrellkvoten');
    t.near(K.sorThs().sei, 1000, 0.01, 'seien fra sør er fortsatt 1 t'); t.ok(!landConf(S.t / 60, q, 'open').confBy.sei, 'og ingenting av den inndras');
    S.t = Hy(2026) * 60; S.quota = null; S.boat.byc = {}; t.eq(K.baitOwnRoom('sei'), Infinity, 'i 2026 er seien fri i åpen gruppe'); if (f0 === undefined) delete globalThis.fmt; else globalThis.fmt = f0; }
  // ---- what the fresh check of the whole step found (23.12.2026)
  // the quota as it is shown («igjen», «full») is without the 10 % against the next year, everywhere: codQuotaNow is the meters' own limit
  { const S = mk(2027); boat(S, 'kyst15'); S.lic = L('h14'); const H = S.t / 60, q = quotaState(); q.torsk = 37000; S.boat.byc = {}; S.hold = [fish('torsk', 3900)];
    const r = rmMeters(H).find(x => x.sp === 'torsk'); t.eq([Math.round(r.left), Math.round(K.codQuotaNow(H) - q.torsk)], [197, 197], 'stripa og kortet har samme «igjen»'); t.near(codLimitNow(H) - K.codQuotaNow(H), 3720, 1, 'de 10 prosentene står utenfor');
    S.lic = null; S.tripOwner = true; t.eq(K.codQuotaNow(H), codLimitNow(H), 'åpen gruppe har ingen 10 %'); }
  // the special scheme under 11 m: what the boat that is given up fished over last year, and what she has landed this year, follow her quota
  { const S = mk(2027, 20), y = 2027; boat(S, 'sjark'); const va = S.fleet.find(v => v.id === S.cur); S.lic = L('h10'); S.quota = {...K.freshQuota(), y, torsk:1000, hyse:10, sei:20};
    const vb = newVesselObj('sjark', port); S.fleet.push(vb); withVessel(vb, () => { S.lic = L('h9', {flex:{y, kg:-1826}}); S.quota = {...K.freshQuota(), y, torsk:5000, hyse:300, sei:40}; });
    const H = S.t / 60, a0 = codLimitNow(H); K.mbTwo(va, vb, H); const l = vget(va, 'lic'), q = vget(va, 'quota');
    t.eq([l.two, l.flex && l.flex.kg], ['h9', -1826], 'trekket fra i fjor følger kvoten'); t.eq([q.torsk, q.hyse, q.sei], [6000, 310, 60], 'og det som er landet på den i år');
    t.near(codLimitNow(H), 18298 + 16916 - 1826 + 0.1 * (18298 + 16916), 3, 'grensa er de to kvotene, trekket og 10 % av dem', a0); }
  { const S = mk(2027, 20), y = 2027; boat(S, 'sjark'); const va = S.fleet.find(v => v.id === S.cur); S.lic = L('h10', {flex:{y, kg:500}}); S.quota = {...K.freshQuota(), y, torsk:0};
    const vb = newVesselObj('sjark', port); S.fleet.push(vb); withVessel(vb, () => { S.lic = L('h9'); S.quota = {...K.freshQuota(), y:2026, torsk:licQ(L('h9'), Hy(2026, 200)).torsk + 700, hyse:9000, sei:9000}; });
    K.mbTwo(va, vb, S.t / 60); t.near(vget(va, 'lic').flex.kg, 500 - 700, 2, 'en båt som ikke er brukt i år: årsskiftet regnes før kvotene legges sammen'); t.eq([vget(va, 'quota').torsk, vget(va, 'quota').hyse], [0, 0], 'og fjorårets landinger følger ikke med'); }
  // a quota lent to a member of the lag, or a boat that fishes a partner's, cannot go into the special scheme that year: it would be fished twice
  { const y = 2027, coop = {y, id:'h8', name:'x', srv:1, kg:1000}, lent = {y, srv:3, q:13000, used:0, taken:true}, two = (a, b) => K.twoOK(L('h10', a), L('h9', b), y);
    t.eq([two({}, {}), two({}, {lent}), two({lent}, {}), two({}, {coop}), two({coop}, {}), two({}, {lent:{...lent, end:true}}), two({}, {lent:{...lent, y:2026}})], [true, false, false, false, false, false, true], 'den særlige ordningen under 11 m: ingen av kvotene i et kvotesamarbeid i år'); }
  // a loan at the turn of the year: 10 % of the whole vessel quota, and of an offer nobody took nothing is gone
  { const S = mk(2026), full = licQ(L('h10'), Hy(2026, 200)).torsk, f = lent => { const l = L('h10', lent ? {lent:{y:2026, q:13000, ...lent}} : {}); return K.codFlexTurn(l, {y:2026, torsk:5000}, 2027); }, lim = Math.round(0.1 * full);
    t.eq(f(null), lim, 'uten utlån: 10 % av kvoten følger med'); t.eq(f({srv:null, used:0}), lim, 'et tilbud ingen tok: det samme'); t.eq(f({srv:3, used:0, taken:true, end:true}), lim, 'et avsluttet lån ingen fisket på: det samme');
    t.near(f({srv:3, used:13000, taken:true, end:true}), full - 18000, 2, 'et avsluttet lån som er fisket: det som er igjen'); t.near(f({srv:3, used:200, taken:true}), full - 18000, 2, 'et lån som løper: alt regnes som fisket, for de siste landingene kan mangle'); }
  // fish that is lost from the hold goes off the south's count too, so fish from the north does not take its place there (Codex, 23.12.2026)
  { const f0 = globalThis.fmt; globalThis.fmt = String; const S = mk(2027); boat(S, 'trebat'); S.lic = null; S.tripOwner = true; S.crew = []; const q = quotaState(); q.sei = 30000; S.boat.status = 'sailing'; S.boat.port = null; delete S.tut;
    const m0 = K.get('mobRisk'), r0 = Math.random; S.hold = [fish('sei', 1000), fish('torsk', 200)]; S.boat.byc = {nsjo:{kg:1200, cod:200, hyse:0, sei:1000}};
    K.set('mobRisk', () => {}); Math.random = () => 0; try { K.risk(5, 99); } finally { Math.random = r0; K.set('mobRisk', m0); }
    t.near(S.hold[0].kg, 850, 0.01, 'sjø over ripa tar 15 % av lasten'); const c = S.boat.byc.nsjo; t.near(c.sei, 850, 0.01, 'og av tellingen av sei fra sør'); t.near(c.cod / c.kg, 200 / 1200, 1e-6, 'torskens andel av fangsten der er som før'); t.near(c.kg, 1020, 0.01, 'av alt som ble tatt der');
    S.hold.push(fish('sei', 1000)); t.near(K.sorThs().sei, 850, 0.01, '1 t sei fra nord etterpå: fortsatt bare 850 kg fra sør');
    t.near(landConf(S.t / 60, q, 'open').confBy.sei * 1850, 1000 - 0.2 * 2020, 0.1, 'taket er fisket: av seien fra nord er 20 % av leveringen lov, og resten inndras');
    // a fish the crew drops over the rail: from the south as much as the south's part of the saithe aboard
    S.hold = [{...fish('sei', 100), iced:false}, fish('torsk', 50)]; S.boat.byc = {nsjo:{kg:60, cod:10, hyse:0, sei:50}}; const k0 = ['crewRand', 'crewEffort', 'hsWork'].map(k => [k, K.get(k)]);
    K.set('crewRand', () => 0); K.set('crewEffort', () => ({f:1})); K.set('hsWork', () => 1); try { K.crewSlip([{name:'Ola N', fatigue:0}]); } finally { for (const [k, v] of k0) K.set(k, v); }
    t.near(S.hold[0].kg, 98.5, 0.01, 'en sei på 1,5 kg mistes over ripa'); t.near(S.boat.byc.nsjo.sei, 49.25, 0.01, 'halve seien om bord var fra sør: 0,75 kg av tellingen'); t.near(S.boat.byc.nsjo.kg, 59.25, 0.01, 'og av alt derfra'); t.near(S.boat.byc.nsjo.cod, 10, 0.01, 'torsken røres ikke');
    // a count from before the update (no haddock and saithe of their own) goes down as a whole
    S.boat.byc = {nsjo:{kg:1000, cod:100}}; K.bycLost(0.2); t.eq([S.boat.byc.nsjo.kg, S.boat.byc.nsjo.cod, 'sei' in S.boat.byc.nsjo], [800, 80, false], 'en telling fra før oppdateringen minker også');
    if (f0 === undefined) delete globalThis.fmt; else globalThis.fmt = f0; }
  // the hold knows haddock from saithe among what was taken south of 62° N, so on a trip on both sides neither is taken for the other
  { const S = mk(2027); boat(S, 'kyst15'); S.lic = L('h14'); const q = K.freshQuota(), H = S.t / 60, r0 = K.get('ruByc'); let z = 'nsjo'; K.set('ruByc', () => z); S.hold = []; delete S.boat.byc;
    const put = (sp, kg) => { S.t += 20; K.bycAdd(sp, kg, 'garn'); S.hold.push(fish(sp, kg)); };
    put('hyse', 6000); put('torsk', 100); z = null; put('sei', 6000); K.set('ruByc', r0);
    q.hyse = 117644; q.sei = licQ(S.lic, H).sei[0]; const C = landConf(H, q, 'lukket');
    t.eq([K.sorThs().hyse, K.sorThs().sei], [6000, 0], '6 t hyse fra sør og 6 t sei fra nord: bare hysa er utenom kvotene'); t.ok(!C.confBy.hyse, 'hysa inndras ikke');
    t.near(C.confBy.sei * 6000, 6000 - 0.2 * 12100, 1, 'av seien er 20 % av landingen lov, og resten inndras');
    // a trip under way from before the hold knew them apart: reckoned as before, and new catch does not make half a count
    S.hold = [fish('sei', 2000), fish('hyse', 3000)]; S.boat.byc = {nsjo:{kg:4000, cod:0}}; t.eq([K.sorThs().sei, K.sorThs().hyse], [2000, 2000], 'en tur fra før oppdateringen regnes som før');
    K.set('ruByc', () => 'nsjo'); S.t += 20; K.bycAdd('hyse', 100, 'garn'); K.set('ruByc', r0); S.hold.push(fish('hyse', 100)); t.eq([K.sorThs().sei, K.sorThs().hyse], [2000, 2100], 'og ny fangst på den samme turen går inn i det'); }
  // the cod fished over last year is taken off before the quota is lent to a cooperation, so the debt is not lent away
  { const S = mk(2027); boat(S, 'sjark'); const own = licQ(L('h10'), Hy(2027)).torsk, H = S.t / 60, l = L('h10', {flex:{y:2027, kg:-1000}});
    t.near(K.coopLend(l, H, 0), own - 1000, 0.5, 'med 1 t fisket over i fjor kan hun låne bort kvoten minus det tonnet'); t.near(K.coopLend(l, H, 5000), own - 6000, 0.5, 'og minus det hun har landet'); t.near(K.coopFull(l, H), own - 1000, 0.5, 'det serveren får, er det samme før landingene');
    t.near(K.coopLend(L('h10', {flex:{y:2027, kg:1000}}), H, 0), own, 0.5, 'ubrukt kvote fra i fjor lånes ikke bort: den er fartøyets egen'); t.near(K.coopLend(L('h10', {flex:{y:2026, kg:-1000}}), H, 0), own, 0.5, 'og et trekk fra et annet år teller ikke');
    l.lent = {y:2027, q:K.coopLend(l, H, 0)}; S.lic = l; t.near(K.codOwn(l, H) + K.codCarry(l, H), 0, 1, 'når alt er lånt bort, er trekket gjort opp og ingenting er igjen til henne'); }
}
