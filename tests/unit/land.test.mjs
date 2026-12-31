// The coast's law (steg 343, VK3 del a, core/01f-land.js): the game asks one rulebook, the one of the country the coast belongs to.
// Norway's own answers are held by rules, minstemal, kystvakt and the other tests of the regulations; here a coast made for the test
// (id «prove») with a small rulebook of its own gets its own answers from the same questions, and nothing Norwegian with them.
// Del b: the same coast has a quota system, a levy and a tax of its own (500 kg of mackerel a year and all the cod she can catch, 5 % to
// the sales channel, no VAT, 10 % tax), and fishes, lands with the page's own sell(), is paid and goes through a New Year on them.
import { readFileSync, readdirSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..', '..');
const START = 'coastStart(COAST_PACK, FRAME_PACK);\n', LAND = "const KYST_LAND = {norge:'no'}";
const BOK = `{at:q => ({v:'no', items:[{k:'f31', v:'no', no:'Prøvekysten: stengt her.', en:'The test coast: closed here.', ref:'Prøveloven, regel en', url:'', block:true}, {k:'kort', v:'warn', no:'Prøvekysten: lang tekst.', en:'The test coast: long text.', ref:'Prøveloven, regel to', url:''}],
  bits:0, inBL:false, F:false, nm:0, hom:null, lat:LL(q.p).lat, n62:false, sea:null}), byc:() => null, fjord:() => ({nets:7, hooks:70}), minMaal:() => 11, minCm:() => 11, minKg:() => 0.11, minArter:['torsk'], slipp:(sp, w) => w < 0.11,
  sesong:sp => sp !== 'uer', sesongNar:() => ['prøvetid', 'test time', 'Prøveloven'], tau:() => 0.33, begrens:() => true, kontroll:() => ({items:[{k:'f31', no:'Prøvekysten: funn.', en:'The test coast: a finding.', ref:'Prøveloven'}]}), kort:{kort:['Prøvekort', 'Test label']},
  setNei:x => x.n > 9 ? [gL('Prøvekysten: høyst ni.', 'The test coast: at most nine.')] : null, rokting:(s, a) => { s.prove = a; }, paamelding:s => { s.paameldt = true; },
  kvote:{adgang:() => 'egen', vederlag:() => 0.5, plass:sp => sp === 'makrell' ? Math.max(0, 500 - (quotaState().makrell || 0)) : Infinity, maalere:() => [{sp:'makrell', kind:'max', used:quotaState().makrell || 0, aboard:0, limit:500, left:Math.max(0, 500 - (quotaState().makrell || 0)), conf:0, state:'ok'}],
    inndras:(H, q) => { const k = S.hold.filter(x => x.sp === 'makrell').reduce((a, x) => a + x.kg, 0), ok = Math.min(k, Math.max(0, 500 - (q.makrell || 0))); return {confBy:k > ok ? {makrell:1 - ok / k} : {}}; }, blakveite:(p, inn) => inn, leppefisk:() => ({q:7, n:9, min:[0, 0, 0], max:[0, 0, 0]})},
  trekk:{lag:0.05, pens:0, prod:0, forsk:0, ress:0, ktrl:0, ktrlLen:Infinity}, mva:{rate:0, limit:Infinity},
  skatt:{av:P => ({P, carry:0, fd:0, skj:0, alm:0, tryg:0, trinn:0, sum:Math.round(Math.max(0, P) * 0.1)}), enkT:[], enkSettle:[0, 31], asT:[], asSettle:[8, 30], as:{rate:0.1, capital:1, fee:1, books:0}, fisk:{share:0, max:0, days:0}, dep:0.18, depF:1, skjerm:0, min:0, change:0.2, warnD:7},
  laer:() => [['Prøveregelen', 'The test rule', 'Prøvekysten: én regel.', 'The test coast: one rule.', 'Prøveloven, regel en', '', true], ['Resten', 'The rest', 'Prøvekysten: enda en regel.', 'The test coast: one more rule.', 'Prøveloven, regel to', '']], sted:() => [[['Sone', 'Zone'], ['prøvesonen', 'the test zone']]],
  aar:{sesonger:[], datoer:[], felles:[], fest:false},
  ord:{land:['Prøveland', 'Testland'], funn:{f31:'Prøveloven, regel en'}, tilsyn:['Prøvetilsynet', 'the Test Agency'], vakt:['prøvevakta', 'the test guard'], vaktskip:['prøveskipet', 'the test ship'], tapt:['prøvevakta', 'the test guard'], salgslag:['prøvelaget', 'the test sales body'],
    lagnavn:['Prøvelaget', 'the Test Sales Body'], trekk:['Trekk til prøvelaget', 'Levies to the test sales body'], skatt:['Prøveskatten', 'the Test Tax Office'], foretak:['Prøveregisteret', 'the Test Register'], hav:['Prøvehavet', 'the Test Sea Institute'],
    sjofart:['Prøvesjøfarten', 'the Test Maritime Office'], kart:['Prøvekartet', 'the Test Chart Office'], nett:'prove.test', kilde:() => ['Fra Prøvetilsynet.', 'From the Test Agency.'], landsdeler:{hele:['Prøvekysten', 'The test coast']}, landsdel:() => 'hele', deler:[['hele', 'Hele prøvekysten', 'The whole test coast']], del:() => 'hele', lov:{}, sjo:{}}}`;
// what only Norway has. On another coast none of them is asked, save by newsForDay, whose quota news the paper leaves out (pressList)
const BARE_NORGE = 'accessNo landConfNo rmMetersNo turRoomNo taxOfNo setNeiNo roktNo kvCheckNo brfClosedNo uerOpenNo licQ norQuota codChain bkSeason bkMax lbStop ffStart ffPlan openAdd kystOrd sorAcc hummerReg lepAgree'.split(' ');
// the authorities, the statutes and the country, in both languages: nothing of it may come from another coast's rulebook
const NORSK = /norge|norsk|norway|norwegian|fiskeridir|directorate of fisheries|lovdata|forskrift|FOR-\d{4}|\bJ-\d+-\d{4}|§|62 ?°|fjordlinje|fjord line|grunnlinj|oslofjord|lofot|finnmark/i;

// del c: every name that is Norway's own, in both languages: the country, its bodies, its register, its statutes, its lines at sea, its parts
// and its cod. tests/quotatest.py looks for the same list on the phone's pages. The places of the map itself are taken out first (the
// made-up coast lies on Norway's map); the game's own names (Kystposten, Kystradio, Kystbanken) are every coast's
const NAVN = /norge|norsk|norway|norwegian|fiskeridir|directorate of fish|skatteetat|kystvakt|coast ?guard|kystverk|coastal admin|mattilsyn|sjøfartsdir|maritime auth|innovasjon norge|kartverk|mapping auth|havinstitutt|ocean institute|salgslag|sales organi|råfisk|brønnøysundreg|fiskermannt|fishermen.s register|blad b\b|meteorologisk|lovdata|forskrift|deltakerlov|sjøloven|FOR-\d{4}|\bJ-\d+-\d{4}|§|62 ?°|fjordlinj|fjord line|grunnlinj|baseline|skrei|oslofjord|lofot|finnmark|troms|nordland|vestfjord|vestland|sørland|skagerrak|barents|senja/i;

export default function (t){
  const coast = (extra, land = "const KYST_LAND = {norge:'no', prove:'xx'}", etter = '') => t.edited(s => s.replace(LAND, land).replace(START, extra + "\ncoastStart({...COAST_PACK, id:'prove', rules:null}, FRAME_PACK);\n").replace(etter ? new RegExp('^const (?=(' + BARE_NORGE.join('|') + ') = )', 'gm') : '', etter ? 'let ' : '') + etter);
  const K = coast(`regelverk('xx', ${BOK});`), g = n => K.get(n); K.set('S', K.newState());
  const ST = {Kristiansand:[58.05, 8.05], Bergen:[60.4, 5], Borgund:[62.45, 6.3], Bodo:[67.27, 14.3], Senja:[69.45, 17], Vardo:[70.38, 31.2]}, H0 = g('S').t / 60, tekst = [], tall = new Set(), ta = v => { tekst.push(JSON.stringify(v)); return v; };
  for (const [la, lo] of Object.values(ST)){ const p = K.P(la, lo);
    for (const dag of [0, 60, 150, 240, 330]) for (const gear of ['juksa', 'line', 'garn', 'teiner', 'tral']){ const H = H0 + dag * 24, q = {p, H, len:21.5, gear, sp:'torsk'}, r = ta(K.rulesAt(q));
      ta(r.items.map(i => K.get('ruShort')(i))); ta(g('ruBlockMsg')(q)); ta(g('ruByc')(q)); ta(g('fjordLimits')(p, H)); ta(g('lepWhen')(p, H));
      tall.add([g('ruMinSize')('torsk', p), g('min47Cm')('torsk', p), g('minKgAt')('torsk', p), g('letGo')('torsk', 0.1, p, H), g('letGo')('hummer', 0.2, p, H), g('hummerOpen')(p, H), g('lepOpen')(p, H), g('fjordLimits')(p, H).nets, g('kveiteClosed')(H, p), g('uerOpen')(H, p), g('snvRopeMax')(p, {H, len:12})].join(' ')); } }
  ta(g('kvCheck')(g('S').boat).items);
  t.eq(tekst.filter(x => NORSK.test(x)).slice(0, 3), [], 'ingen norsk etat, lov eller norsk sted i svarene på prøvekysten (' + tekst.length + ' svar)');
  t.ok(tekst.filter(x => /Prøve/.test(x)).length > 300, 'svarene er prøvekystens egne');
  t.eq([...tall], ['11 11 0.11 true false true true 7 false false 0.33'], 'minstemål, sesongene, fjordgrensen, taulengden og hva som skal ut igjen er prøvekystens, hele året og på alle stedene');
  t.eq([g('SPECIES').torsk.minKg, K.get('ruShort')({k:'kort', no:'x', en:'x'}) !== 'x'], [0.11, true], 'arten har kystens minstevekt, og de korte tekstene er kystens');

  // a coast is never judged by another's rules in silence
  const stopp = f => { try { f(); return 'startet'; } catch (e){ return e.message; } };
  t.eq(stopp(() => coast('', LAND)), 'regelverk: kysten prove har ikke noe eget', 'en kyst uten land stopper oppstarten');
  t.eq(stopp(() => coast('')), 'regelverk: kysten prove har ikke noe eget', 'et land uten regelverk stopper oppstarten');
  t.eq(stopp(() => coast(`{ const b = ${BOK}; delete b.minCm; delete b.tau; delete b.mva.rate; regelverk('xx', b); }`)), 'regelverk: xx mangler minCm, tau, mva.rate', 'et regelverk som mangler et svar, stopper oppstarten');
  t.eq(stopp(() => coast(`{ const b = ${BOK}; delete b.sted; delete b.ord.vakt; b.ord.skatt = ['Prøveskatten']; delete b.aar.sesonger; regelverk('xx', b); }`)), 'regelverk: xx mangler ord.vakt, ord.skatt, aar.sesonger, sted', 'et navn, et engelsk navn eller en årstidsliste som mangler, stopper oppstarten');
  t.eq(stopp(() => coast(`regelverk('xx', ${BOK}); regelverk('xx', ${BOK});`)), 'regelverk: xx er skrevet to ganger', 'et regelverk skrevet to ganger stopper oppstarten');
  t.eq([t.K.get('RB') === t.K.get('REGELVERK').no, t.K.get('COAST_IN').id], [true, 'norge'], 'Norge har det norske');

  // del b: a whole fishery on the made-up coast's quota, levy and tax. The page's sell() is the real one, with the page's own words left out
  const s0 = readFileSync(join(ROOT, 'src/js/ui/08-actions.js'), 'utf8'), a0 = s0.indexOf('\nfunction sell(){'), SELL = s0.slice(a0, s0.indexOf('\n}\n', a0) + 3);
  const PAGE = "\nconst HJQ = {toastHvorfor(){}}, cashFx = () => {}, nameNudge = () => {}, pushAsk = () => {}, toast = () => {}, dayStr = H => String(H), DIRS = {no:Array(16).fill('N'), en:Array(16).fill('N')}, BFN = {no:[], en:[]}, dirName = d => String(d), p2 = n => String(n), coordStr = () => 'her', FEEDBACK = {nudge(){}};\n";
  const spurt = globalThis.__landSpurt = {}, Q = coast(`regelverk('xx', ${BOK});`, undefined, SELL + PAGE +
    BARE_NORGE.map(n => `{ const f = ${n}; ${n} = (...a) => { if (!/newsForDay/.test(new Error('x').stack)) globalThis.__landSpurt.${n} = 1; return f(...a); }; }\n`).join('')), h = n => Q.get(n);
  const Z = Q.newState(); Q.set('S', Z); Q.ensureFleet(); Z.me = Z.cur; Z.tripOwner = true; Z.quota = null; const SP = h('SPECIES'), havn = h('PORTS').find(p => p.mottak), dag0 = Math.round((Date.UTC(2027, 11, 21) - h('EPOCH')) / 6e4), salg = [], avis = [];
  Z.t = dag0; Z.tx = null; h('txInit')(Z.t / 60, 0);
  for (let i = 0; i < 24 * 21; i++){ Z.t += 60; const H = Z.t / 60; h('hourly')(); for (const n of ['seasonDay', 'pressDay', 'bkNews', 'lbNews', 'openAddNews', 'gearHour', 'stockHour', 'ordersTick', 'mktHour']) h(n)(H); h('turHour')(); h('kvHour')();
    if (i % 24 !== 7) continue; avis.push(...h('pressList')(false), ...h('pressList')(true)); h('rmNow')(); h('rmWarn')();
    Object.assign(Z.boat, {port:havn.id, status:'port', pos:{...havn.p}}); Z.hold = [['torsk', 900], ['makrell', 100], ['blakveite', 100], ['sei', 400]].map(([sp, kg]) => ({sp, kg, n:9, cls:SP[sp].ref, bled:true, iced:true, fresh:96, hr:0}));
    h('sell')(); const L = Z.lastSale; salg.push([h('yearH')(H), Math.round(L.confKg), L.tk.sum === Math.round(L.total * 0.05) && L.tk.lag === L.tk.sum, L.mva, Z.hold.length]); }
  t.eq([2027, 2028].map(y => { const A = salg.filter(x => x[0] === y); return [A.filter(x => !x[1]).length, [...new Set(A.slice(5).map(x => x[1]))]]; }), [[5, [100]], [5, [100]]], 'landets egen makrellkvote: fem leveringer går hele, så inndras den, og den er ny etter nyttår; torsken, seien og blåkveita går hele (' + salg.length + ' leveringer)');
  t.eq([h('rmStage')(), (() => { const s = Z.sales; Z.sales = s.slice(0, 5); const r = h('rmStage')(); Z.sales = s; return r; })(), h('bladB')()], [2, 1, false], 'trinnene i appene følger landingene, uten det norske registeret');
  t.ok(salg.length === 21 && salg.every(x => x[2] && x[3] === 0 && x[4] === 0), 'oppgjøret har landets 5 % til salgsleddet, ingen norske avgifter og ingen mva');
  const E = Z.txY[2027].enk; t.ok(E.P > 1000 && E.R.sum === Math.round(E.P * 0.1), 'årsskiftet regner landets skatt, 10 % av overskuddet (' + E.R.sum + ' av ' + E.P + ' kr)');
  for (let i = 0; i < 24 * 25; i++){ Z.t += 60; h('hourly')(); } t.ok(E.settled, 'skatteoppgjøret kommer på landets dag, 31. januar');
  const ord = JSON.stringify([Z.msgs, Z.log, avis]); t.eq(ord.match(/kvotepris|åpen gruppe|lukket gruppe|blad B|ferskfisk|direktefisk|maksimalkvote|kystfiskeordning|strukturkvote|hjemmel|62° N/gi), null, 'ingen melding, loggføring eller avisnyhet om de norske ordningene (' + Z.msgs.length + ' meldinger, ' + avis.length + ' nyheter)');
  t.eq([h('access')(), h('bladB')(), h('ffPct')(Z.t / 60), h('codLimits')(Z.t / 60).max, h('codOpen')(Z.t / 60), h('makLimit')('open'), h('baitOwnRoom')('makrell') === h('turRoom')('makrell', Z.t / 60), h('kmWhy')({v:Z.fleet[0]}), h('kmBuyWhy')({id:'h10', kind:'right'}, {how:'put', v:Z.fleet[0]}), h('rmBuy')({type:'sjark'}), h('havLicWhy')('autoliner') != null, h('mbBuyWhy')({type:Z.boat.type}), Z.fm.n, Z.lic],
    ['egen', false, 0, Infinity, true, Infinity, true, 'gone', 'gone', null, true, null, 0, null], 'ferskfiskordningen, blad B, kvotemarkedet, havtillatelsene og regelen om én båt i åpen gruppe er slått av');
  const set = {kind:'teine', pot:'lep', n:4, hu:true, a:havn.p, b:havn.p}; h('tend')(set, 60, havn.p); h('RB').paamelding(set); h('landLep')(5, havn.p, Z.t / 60, null);
  t.eq([h('setNei')({pot:'lep', n:12}, havn.p).length, h('setNei')({pot:'lep', n:4}, havn.p), set.prove, set.paameldt, Z.humReg, Z.lepReg, Z.quota.lep, h('bkPlant')(havn.id)], [1, null, 60, true, undefined, undefined, 7, !!(havn.mk && havn.mk.sp && havn.mk.sp.blakveite)], 'redskapet: landets grense for teiner, røkting, påmelding og leppefisk, og blåkveita der den tas imot');
  t.eq(Object.keys(spurt), [], 'ingen av de ' + BARE_NORGE.length + ' norske funksjonene ble spurt'); delete globalThis.__landSpurt;

  // del c: a whole year on the made-up coast, hour by hour: every message, log line, toast (a month in each
  // language) and call on the radio, the paper each day and the pub's talk. She lands every third day at a plant further along, and is sent to sea and boarded now and then
  { const TX = globalThis.__landTX = [], Y = coast(`regelverk('xx', ${BOK});`, undefined, SELL + PAGE.replace('toast = () => {}', "toast = x => { globalThis.__landTX.push(['skiltet', String(x)]); }") + "\n{ const X = globalThis.__landTX, a = msg, b = log, c = radio; msg = (...x) => { X.push(['msg', x[0], x[1], x[2]]); return a(...x); }; log = (...x) => { X.push(['log', x[0], x[1]]); return b(...x); }; radio = (...x) => { X.push(['radio', x[0], x[1]]); return c(...x); }; }\n"), y = n => Y.get(n);
    const A = Y.newState(); Y.set('S', A); Y.ensureFleet(); A.me = A.cur; A.tripOwner = true; const mot = y('PORTS').filter(p => p.mottak), steder = new RegExp(y('PORTS').map(p => p.name).sort((a, b) => b.length - a.length).map(n => n.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')).join('|'), 'g'), lest = {}, funn = {}; let avisaKv = false;
    const les = (k, v) => { lest[k] = (lest[k] || 0) + 1; const x = JSON.stringify(v).replace(steder, ''), m = x.match(NAVN); if (m) funn[k + ': ' + x.slice(Math.max(0, m.index - 60), m.index + 50)] = 1; };
    A.t = Math.round((Date.UTC(2027, 0, 1) - y('EPOCH')) / 6e4); A.cash = 1e6; A.tx = null; y('txInit')(A.t / 60, 0);
    for (let i = 0; i < 24 * 366; i++){ A.t += 60; const H = A.t / 60; A.lang = (i / 720 | 0) % 2 ? 'en' : 'no'; y('hourly')(); for (const n of ['seasonDay', 'pressDay', 'bkNews', 'lbNews', 'openAddNews', 'gearHour', 'stockHour', 'ordersTick', 'mktHour']) y(n)(H); y('turHour')(); y('kvHour')();
      if (i % 24 === 9){ for (const x of [...y('pressList')(false), ...y('pressList')(true)]){ les('avisa', x); if (/^Prøvevakta kontrollerte/.test(x.h[0]) && /Prøveloven, regel en/.test(x.ing[0])) avisaKv = true; } les('puben', y('seasonTalk')(H)); les('kalenderen', [y('seasonNext')(H, 9), y('seasonNews')(H / 24 | 0)]); }
      if (i % 72 === 7){ const q = mot[(i / 72 | 0) * 37 % mot.length]; Object.assign(A.boat, {port:q.id, status:'port', pos:{...q.p}}); A.hold = [['torsk', 700], ['makrell', 900], ['blakveite', 100], ['hyse', 200], ['sei', 400]].map(([sp, kg]) => ({sp, kg, n:9, cls:SP[sp].ref, bled:true, iced:true, fresh:96, hr:0})); y('sell')(); }
      if (i % 720 === 300){ y('kvArrive')(); for (let k = 0; k < 200 && A.kv.visit; k++){ A.t++; y('kvMinute')(A.t / 60); } } }
    for (const x of TX) les(x[0], x); delete globalThis.__landTX;
    t.eq(Object.keys(funn).slice(0, 5), [], 'et helt år uten et norsk navn på prøvekysten: ' + Object.entries(lest).map(([k, n]) => k + ' ' + n).join(', '));
    t.ok(lest.msg > 100 && lest.log > 100 && lest.avisa > 1000 && lest.skiltet > 20 && TX.some(x => /Prøvelaget/.test(x[1])) && TX.some(x => /Prøvevakta på VHF/.test(x[1])) && avisaKv, 'og meldingene er landets egne, også avisas om kontrollen');
    t.eq([y('SEASON_EV').length, y('SEASON_FIXED').length, y('EVENTS').length, y('festDays')(2027).H0, y('seasonNext')(A.t / 60, 9).length, y('pressSkreiH')(2027)], [0, 0, 0, Infinity, 0, Infinity], 'en kyst uten egne årstider har ingen: ikke Norges'); }

  // the code outside the rulebook that asks how far north a place is: how many times, and why it may. A new one is red here: a rule goes
  // in the rulebook, and what is nature or looks is added with its reason
  const IGJEN = {
    'core/03-simulation.js':[6, 'flaggtiden, og hvor blåkveita står'], 'core/03f-fiske.js':[2, 'skreiens vandring'],
    'core/06-services.js':[4, 'mobildekningen på Svalbard og Jan Mayen; et felt der det står skrei'], 'core/06b-coastports.js':[2, 'fargen på mottakene'],
    'core/06e-anchor.js':[2, 'kyststrømmen'], 'core/07c-naust.js':[3, 'fargen på naustene'], 'core/09h-press.js':[1, 'årets første skrei nord for Stad, en nyhet'],
    'core/10-gear.js':[5, 'hvor kongekrabben og spermhvalen er'], 'core/10d-snokrabbe.js':[1, 'hvor snøkrabben er'],
    'core/10f-trawl.js':[1, 'korall eller svamp på bunnen'], 'core/12s-fugl.js':[1, 'fuglene'], 'core/17c-plan.js':[1, 'ikke en breddegrad: avstanden til siden'],
    'ui/03f-search.js':[2, 'søket tar bare posisjoner i kartet, VK6'], 'ui/06f-fishguide.js':[1, 'Fiskeguiden, som skrives om i steg 344'],
    'ui/10x-lag.js':[1, 'hvor den norske torskekvoten gjelder (n62); spørres bare der kvNorsk() er sann'], 'ui/phone/04-kvote.js':[1, 'Norges kvoter sør for 62° N (kvSor), det samme'],
    'view3d/06-buildings-lights.js':[1, 'skogen på Kola'], 'view3d/14b-fft.js':[1, 'ikke en breddegrad: forsinkelsen'], 'view3d/17c-trees.js':[2, 'granskogen'], 'view3d/17e-life.js':[2, 'havørna'], 'view3d/17k-havneliv.js':[1, 'fiskehjellene']};
  const SRC = join(ROOT, 'src', 'js'), REGLER = /^(02-species-gear|03d-quota|03e-rules|09j-kystvakt)\.js$/, sett = {};
  const gaa = d => { for (const e of readdirSync(join(SRC, d), {withFileTypes:true})) if (e.isDirectory()) gaa(d + '/' + e.name); else if (e.name.endsWith('.js') && !REGLER.test(e.name) && e.name !== '07-patch.js'){
    let n = 0; for (const l of readFileSync(join(SRC, d, e.name), 'utf8').split('\n')) n += (l.replace(/\/\/.*$/, '').match(/\blat\s*[<>]=?\s*[\d.]+/g) || []).length; if (n) sett[d + '/' + e.name] = n; } };
  for (const d of ['core', 'ui', 'view3d']) gaa(d);
  const ulik = [...new Set([...Object.keys(sett), ...Object.keys(IGJEN)])].filter(f => (sett[f] || 0) !== (IGJEN[f] || [0])[0]).map(f => f + ': ' + (sett[f] || 0) + ', lista sier ' + (IGJEN[f] || [0])[0]);
  t.eq(ulik, [], 'breddegradene utenfor regelverket er de som står i lista, med grunnen');
}
