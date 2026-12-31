// The coast's law (steg 343, VK3 del a, core/01f-land.js): the game asks one rulebook, the one of the country the coast belongs to.
// Norway's own answers are held by rules, minstemal, kystvakt and the other tests of the regulations; here a coast made for the test
// (id «prove») with a small rulebook of its own gets its own answers from the same questions, and nothing Norwegian with them.
import { readFileSync, readdirSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const START = 'coastStart(COAST_PACK, FRAME_PACK);\n', LAND = "const KYST_LAND = {norge:'no'}";
const BOK = `{at:q => ({v:'no', items:[{k:'f31', v:'no', no:'Prøvekysten: stengt her.', en:'The test coast: closed here.', ref:'Prøveloven, regel en', url:'', block:true}, {k:'kort', v:'warn', no:'Prøvekysten: lang tekst.', en:'The test coast: long text.', ref:'Prøveloven, regel to', url:''}],
  bits:0, inBL:false, F:false, nm:0, hom:null, lat:LL(q.p).lat, n62:false, sea:null}), byc:() => null, fjord:() => ({nets:7, hooks:70}), minMaal:() => 11, minCm:() => 11, minKg:() => 0.11, minArter:['torsk'], slipp:(sp, w) => w < 0.11,
  sesong:sp => sp !== 'uer', sesongNar:() => ['prøvetid', 'test time', 'Prøveloven'], tau:() => 0.33, begrens:() => true, kontroll:() => ({items:[{k:'f31', no:'Prøvekysten: funn.', en:'The test coast: a finding.', ref:'Prøveloven'}]}), kort:{kort:['Prøvekort', 'Test label']}}`;
// the authorities, the statutes and the country, in both languages: nothing of it may come from another coast's rulebook
const NORSK = /norge|norsk|norway|norwegian|fiskeridir|directorate of fisheries|lovdata|forskrift|FOR-\d{4}|\bJ-\d+-\d{4}|§|62 ?°|fjordlinje|fjord line|grunnlinj|oslofjord|lofot|finnmark/i;

export default function (t){
  const coast = (extra, land = "const KYST_LAND = {norge:'no', prove:'xx'}") => t.edited(s => s.replace(LAND, land).replace(START, extra + "\ncoastStart({...COAST_PACK, id:'prove', rules:null}, FRAME_PACK);\n"));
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
  t.eq(stopp(() => coast(`{ const b = ${BOK}; delete b.minCm; delete b.tau; regelverk('xx', b); }`)), 'regelverk: xx mangler minCm, tau', 'et regelverk som mangler et svar, stopper oppstarten');
  t.eq(stopp(() => coast(`regelverk('xx', ${BOK}); regelverk('xx', ${BOK});`)), 'regelverk: xx er skrevet to ganger', 'et regelverk skrevet to ganger stopper oppstarten');
  t.eq([t.K.get('RB') === t.K.get('REGELVERK').no, t.K.get('COAST_IN').id], [true, 'norge'], 'Norge har det norske');

  // the code outside the rulebook that asks how far north a place is: how many times, and why it may. A new one is red here: a rule goes
  // in the rulebook, and what is nature or looks is added with its reason
  const IGJEN = {
    'core/03-simulation.js':[7, 'flaggtiden, og hvor blåkveita står; mottakene som kjøper blåkveite (bkPlant) er kvotene, del b'], 'core/03f-fiske.js':[2, 'skreiens vandring'],
    'core/06-services.js':[4, 'mobildekningen på Svalbard og Jan Mayen; et felt der det står skrei'], 'core/06b-coastports.js':[3, 'mottakene som kjøper blåkveite er kvotene, del b; fargen på mottakene'],
    'core/06e-anchor.js':[2, 'kyststrømmen'], 'core/07c-naust.js':[3, 'fargen på naustene'], 'core/09h-press.js':[1, 'årets første skrei nord for Stad, en nyhet'],
    'core/10-gear.js':[6, 'hvor kongekrabben og spermhvalen er; breiflabbens fredning (brfClosed) er en regel og flyttes når #1189 har sluppet fila'], 'core/10d-snokrabbe.js':[1, 'hvor snøkrabben er'],
    'core/10f-trawl.js':[1, 'korall eller svamp på bunnen'], 'core/12s-fugl.js':[1, 'fuglene'], 'core/17c-plan.js':[1, 'ikke en breddegrad: avstanden til siden'],
    'ui/03f-search.js':[2, 'søket tar bare posisjoner i kartet, VK6'], 'ui/06f-fishguide.js':[1, 'Fiskeguiden, del c'], 'ui/10m-guestbook.js':[5, 'landsdelen i gjesteboka, del c'],
    'ui/10x-lag.js':[1, 'kvotene, del b'], 'ui/phone/04-kvote.js':[1, 'kvotene, del b'],
    'view3d/06-buildings-lights.js':[1, 'skogen på Kola'], 'view3d/14b-fft.js':[1, 'ikke en breddegrad: forsinkelsen'], 'view3d/17c-trees.js':[2, 'granskogen'], 'view3d/17e-life.js':[2, 'havørna'], 'view3d/17k-havneliv.js':[1, 'fiskehjellene']};
  const SRC = join(dirname(fileURLToPath(import.meta.url)), '..', '..', 'src', 'js'), REGLER = /^(02-species-gear|03d-quota|03e-rules|09j-kystvakt)\.js$/, sett = {};
  const gaa = d => { for (const e of readdirSync(join(SRC, d), {withFileTypes:true})) if (e.isDirectory()) gaa(d + '/' + e.name); else if (e.name.endsWith('.js') && !REGLER.test(e.name) && e.name !== '07-patch.js'){
    let n = 0; for (const l of readFileSync(join(SRC, d, e.name), 'utf8').split('\n')) n += (l.replace(/\/\/.*$/, '').match(/\blat\s*[<>]=?\s*[\d.]+/g) || []).length; if (n) sett[d + '/' + e.name] = n; } };
  for (const d of ['core', 'ui', 'view3d']) gaa(d);
  const ulik = [...new Set([...Object.keys(sett), ...Object.keys(IGJEN)])].filter(f => (sett[f] || 0) !== (IGJEN[f] || [0])[0]).map(f => f + ': ' + (sett[f] || 0) + ', lista sier ' + (IGJEN[f] || [0])[0]);
  t.eq(ulik, [], 'breddegradene utenfor regelverket er de som står i lista, med grunnen');
}
