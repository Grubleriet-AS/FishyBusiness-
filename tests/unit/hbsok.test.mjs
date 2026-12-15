// The handbook's search (OV2, 14.12.2026; ui/07d-oppslag.js OPPSLAG.sok): the questions players asked on Discord (the list at the end
// of docs/planer/handbok-oppslagsverk.md), written as they asked them, each find the page that answers it among the three first hits,
// though they use other words than the page's title. Run on the pages in src/handbok/ as the build reads them, with the core's own
// numbers filled in. Only the questions that have a page yet are here; OV3 and OV6 add theirs with their pages.
// Seen red before the change: against OV1's search (OPPSLAG.finn, the whole search text in a page's text) not one of the questions
// found its page (the test falls back to finn when sok is not there).
// Also: the link to another page ([[side-id]], no dot) and a fact's key ([[a.b]], a dot) are never mistaken for each other.
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { lesAlle, pakke, lenker, les } from '../../tools/handbok/sider.mjs';

const SRC = join(dirname(fileURLToPath(import.meta.url)), '..', '..', 'src');
const PAKKE = pakke(lesAlle(SRC));
export const scripts = ['js/ui/07d-oppslag.js'];
// (the pages as the game fetches them, handbok.json)
export const stubs = {fetch:() => Promise.resolve({ok:true, json:() => Promise.resolve(JSON.parse(PAKKE))})};

// [the question as a player wrote it, the page that answers it, the language]
const SPM = [
  ['Hvor lenge skal en line stå ute?', 'line-staatid'],
  ['Hvor lenge skal krabbeteiner stå?', 'line-staatid'],
  ['Hvor lenge lar mannskapet garna stå?', 'staatid-paa-planen'],   // (OV6: the plan's own soak, a page of its own; before, line-staatid)
  ['Betyr kg/t ekte timer eller spilltimer?', 'spilltid'],
  ['Hvor mange garn og stamper kan båten ha?', 'baatene-side-om-side'],
  // (OV3: the two questions of which boat comes next are answered by the veivalg «Neste båt», which links to the table)
  ['Plastsnekke eller vente til plastsjark?', 'neste-baat'],
  ['Havsjark eller hurtigsjark?', 'baatene-side-om-side'],
  ['Hva er neste båt etter havsjarken?', 'neste-baat'],
  ['Hvor mange juksamaskiner har hver båt?', 'baatene-side-om-side'],
  ['How long should a line stand?', 'line-staatid', 'en'],
  ['Is kg/h real hours or game hours?', 'spilltid', 'en'],
  ['How many jigging reels does each boat have?', 'baatene-side-om-side', 'en'],
  // (OV2b, 14.12.2026) the menus of the first ten minutes, asked as a new player would. Seen red before the eight pages were there
  ['Hvor leverer jeg fisken?', 'levere-fisken'],
  ['Hvorfor fikk jeg så lite betalt for fisken?', 'levere-fisken'],
  ['Hva er sluttseddelen?', 'sluttseddelen-og-trekkene'],   // (OV6: the landing note has a page of its own; before, levere-fisken)
  ['Hvor mye is trenger jeg?', 'is-og-kvalitet'],
  ['Hvor får jeg kjøpt is?', 'is-og-kvalitet'],
  ['Hvorfor blir fisken dårlig?', 'is-og-kvalitet'],
  ['Hvorfor er lasterommet fullt?', 'lasterommet-fullt'],
  ['Skal jeg sløye om bord?', 'lasterommet-fullt'],
  ['Hvor kjøper jeg garn og line?', 'fiskeutstyr'],
  ['Hvor mye torsk kan jeg fiske?', 'torskekvoten'],
  ['Hva skjer med torsk over kvoten?', 'torskekvoten'],
  ['Hva betyr rødt og gult i værvarselet?', 'vaeret-og-bolgene'],
  ['Hvor store bølger tåler båten?', 'vaeret-og-bolgene'],
  ['Hvilken fisk kan jeg fiske nå?', 'fiskeguiden'],
  ['Hvor stor må torsken være?', 'reglene-og-minstemaal'],
  ['Er det lov å fiske her?', 'reglene-og-minstemaal'],
  ['Where do I sell my fish?', 'levere-fisken', 'en'],
  ['How much ice do I need?', 'is-og-kvalitet', 'en'],
  ['Why is my hold full?', 'lasterommet-fullt', 'en'],
  ['What do the colours in the forecast mean?', 'vaeret-og-bolgene', 'en'],
  ['What is the minimum size for cod?', 'reglene-og-minstemaal', 'en'],
  // (the kontroll of OV2b: these two found another page first, or none)
  ['Hva er minstemålet for torsk?', 'reglene-og-minstemaal'],
  ['My fish went bad', 'is-og-kvalitet', 'en'],
  // (OV3, 14.12.2026) the questions 1–30 of the plan's list that had no page: quota, licence and changing boat; gear; the boats.
  // Seen red before the pages were there
  ['Hva gjør jeg når torskekvota er fisket opp?', 'kvota-er-full'],
  ['Vente eller kjøpe ny båt når kvota er full?', 'kvota-er-full'],
  ['Kan jeg la være å fiske torsk, eller kaste den når kvota er nådd?', 'kaste-torsk'],
  ['Hva er forskjellen på en båt med og uten hjemmel?', 'hjemmel'],
  ['Mister jeg kvota når jeg bytter inn båten?', 'kvoten-ved-baatbytte'],
  ['Kan jeg kjøpe en båt til med kvote, eller bare bytte inn?', 'flere-baater'],
  ['Kvota på den brukte båten er halvt brukt, finnes det en med full kvote?', 'kvoten-ved-baatbytte'],
  ['Bør jeg selge eller bytte inn båten uten hjemmel?', 'selge-eller-bytte-inn'],
  ['Selger jeg kvota, blir neste båt dyrere, eller trenger jeg mer egenkapital?', 'selge-kvoten'],
  ['Hvorfor ble fangsten inndratt ved levering?', 'inndratt'],
  ['Tjener man mer på line enn garn?', 'juksa-garn-eller-line'],
  ['Juksa, garn eller line: hva lønner seg?', 'juksa-garn-eller-line'],
  ['Kan jeg sette line og fiske med juksa imens?', 'flere-redskap-samtidig'],
  ['Hvorfor får jeg ikke satt lina (agn, egning)?', 'agn-og-egning'],
  ['Hvorfor viser garnet fisk, men ingenting kommer i båten?', 'garnet-tomt'],
  ['Hvorfor får jeg nesten ingenting på kveitepilk i rødt område?', 'kveitepilk'],
  ['Blir juksa slitt og fisker dårligere?', 'slitasje'],
  ['Må jeg kjøpe nye halere når jeg bytter båt?', 'innbytte'],
  ['Teller oppgraderingene i innbytteprisen?', 'innbytte'],
  ['Må autolineren mye lenger ut for å få fangst?', 'autoline'],
  ['Hvor kan den eldre kystbåten fiske?', 'kystbaaten'],
  // (the kontroll of OV3: question 29 had its page from OV2b, but the new pages took it first; seen red: selge-eller-bytte-inn first)
  ['Hvor mye sjø tåler båten?', 'vaeret-og-bolgene'],
  ['The quota is full, what now?', 'kvota-er-full', 'en'],
  ['Do I lose my quota if I trade in my boat?', 'kvoten-ved-baatbytte', 'en'],
  ['Jig, nets or longline: which pays?', 'juksa-garn-eller-line', 'en'],
  ['Why was my catch confiscated?', 'inndratt', 'en'],
  // (OV6, steg 245) the questions 31–45: the operations plan, where the fish is, the crew and rest; and the other new pages. Seen red
  // before the pages were there
  ['Kan jeg fiske med line eller garn på driftsplan mens jeg er borte?', 'driftsplanen'],
  ['Hvor mange mann trengs for døgndrift, og hvordan startes den?', 'dogndrift'],
  ['Kan jeg flytte settet i driftsplanen?', 'flytte-ringen'],
  ['Planen er klar, men båten går ikke (for mye sjø)', 'planen-og-vaeret'],
  ['Hvorfor lager driftsplanen en lang rute?', 'lang-rute'],
  ['Hvor lenge bør en driftsplan gå?', 'driftsplanen'],
  ['Hvor er det blåkveite, og hvor langt nord må jeg?', 'blaakveite'],
  ['Hvor er det torsk på Møre?', 'torsken'],
  ['Hvordan finner jeg gode fiskeplasser?', 'hvor-er-fisken'],
  ['Hvordan leser jeg ekkoloddet?', 'ekkoloddet'],
  ['Hvordan får mannskapet bedre mat?', 'maten-om-bord'],
  ['Hvordan flytter jeg mannskap mellom båter?', 'flytte-mannskap'],
  ['Hva koster mannskapet (lott)?', 'lott'],
  ['Hvor mye energi bruker jeg per time under seiling?', 'energi-og-hvile'],
  ['Hvor kan jeg kjøpe drivstoff?', 'havnene'],
  ['Hvordan blir skatten regnet?', 'skatten'],
  ['Hva gjør jeg ved mann over bord?', 'mann-over-bord'],
  ['Hva koster et slep?', 'redning'],
  ['Hvilken maskevidde skal garna ha?', 'garn'],
  ['Hva er forskjellen på hyseline og bankline?', 'line'],
  ['Trenger kongekrabben krabbekar?', 'teiner-og-krabbe'],
  ['Hvordan får jeg strukturkvote?', 'mer-kvote'],
  ['Can the crew fish with nets while I am offline?', 'driftsplanen', 'en'],
  ['How do I get round the clock fishing?', 'dogndrift', 'en'],
  ['Where is the Greenland halibut?', 'blaakveite', 'en'],
  ['How do I read the echo sounder?', 'ekkoloddet', 'en'],
  ['How do I move crew to another boat?', 'flytte-mannskap', 'en'],
  ['What happens with man overboard?', 'mann-over-bord', 'en'],
];
// the menus of the first ten minutes and the page each «?» opens (Magnus' «?», ui/07e-hjelpknapp.js, steg 244)
const FLATER = {lever:'levere-fisken', is:'is-og-kvalitet', fiske:'fiskeutstyr', last:'lasterommet-fullt', vaer:'vaeret-og-bolgene', guide:'fiskeguiden', kvote:'torskekvoten', regler:'reglene-og-minstemaal'};

export default async function (t){
  const K = t.K, O = K.OPPSLAG, S = K.newState(); K.set('S', S);
  t.ok(O && typeof O.hent === 'function', 'OPPSLAG er lastet oppå kjernen');
  if (!O) return;
  await O.hent();
  t.ok(O.klar(), 'sidene er hentet');
  const finn = (q, l) => { S.lang = l || 'no'; return O.sok ? O.sok(q).sider.map(r => r.d.id) : O.finn(q).map(s => s.id); };
  // (the start message asks for the page among the three first; with three pages so far that says little, so the check is that it is
  // the first, and that the other pages do not come along on one shared word)
  for (const [q, id, l] of SPM){ const r = finn(q, l); t.ok(r[0] === id, '«' + q + '» finner ' + id + ' først (fikk ' + JSON.stringify(r.slice(0, 3)) + ')'); }
  if (O.sok){ t.eq(SPM.filter(([q, id, l]) => { S.lang = l || 'no'; return O.sok(q).ubesvart; }).map(x => x[0]), [], 'et spørsmål som har sin side, regnes som besvart'); S.lang = 'no'; }
  // (OV6: the plan's own soak, staatid-paa-planen, shares «lenge» and «stå» with it, two words, and answers it in part)
  t.eq(finn('Hvor lenge skal en line stå ute?'), ['line-staatid', 'staatid-paa-planen'], 'en side som bare deler ett ord med spørsmålet, er ikke et treff');
  S.lang = 'no';
  if (!O.sok) return;
  // the words: small words gone, inflections and compounds match, unlike words do not
  t.eq(O.ordAv('Hva gjør jeg når torskekvota er fisket opp?'), ['gjør', 'torskekvota', 'fisket'], 'småordene tas bort');
  // (the kontroll 14.12.2026: «is» was an English small word in a Norwegian search too, so «hvor får jeg is» found nothing. Seen red: [])
  t.eq([O.ordAv('Hvor får jeg is?', 0), O.ordAv('Where is the ice?', 1), O.ordAv('mye is og and', 0)], [['is'], ['ice'], ['is', 'and']], 'småordene er hvert språks egne');
  // a search no page answers well (no page has more than half its words) is told apart, so it is counted and «Send spørsmålet» is offered
  // (the kontroll 14.12.2026: one word in common with a page made a question «answered». Seen red: undefined)
  t.eq([O.sok('Hvordan maler jeg båten?').ubesvart, O.sok('Hvor lenge skal en line stå ute?').ubesvart, O.sok('xqzv').ubesvart], [true, false, true], 'et søk ingen side svarer godt på, skilles ut');
  t.eq([O.likt('kvota', 'kvoten'), O.likt('line', 'lina'), O.likt('båt', 'båtene'), O.likt('spilltimer', 'timer'), O.likt('kvote', 'kvotefaktor')].map(v => v > 0), [true, true, true, true, true], 'bøyninger og sammensetninger treffer');
  t.eq([O.likt('lin', 'lim'), O.likt('båt', 'bål'), O.likt('garn', 'gass'), O.likt('torsk', 'hyse')], [0, 0, 0, 0], 'ulike ord treffer ikke');
  // a search with nothing to find says so (the app offers «Send spørsmålet»)
  // (OV2b: «blørp» came close enough to «blødd» on the ice page, as a misspelling should; the nonsense is now further from every word)
  t.ok(O.sok('xqzv qjirk').tom, 'et søk uten treff er tomt');
  t.ok(!O.sok('').sider.length, 'et tomt søk gir ingen treff');
  // the page a place in the game belongs to, for the eight menus of the first ten minutes; a place that is not a page's gives null
  t.eq(Object.keys(FLATER).map(f => (O.forFlate(f) || {}).id || null), Object.values(FLATER), 'forFlate gir siden for hver av de åtte menyene');
  t.eq([O.forFlate('verksted'), O.forFlate('finnesikke')], [null, null], 'forFlate gir null for en flate uten side');
  // the common questions on the front page, in the order a new player meets them
  { const v = O.vanlige(), at = id => v.indexOf('data-id="' + id + '"');
    t.ok(['levere-fisken', 'is-og-kvalitet', 'lasterommet-fullt', 'torskekvoten', 'spilltid'].every((id, i, a) => at(id) >= 0 && (!i || at(a[i - 1]) < at(id))), 'Vanlige spørsmål: levering, is, lasterom, kvote, spilltid i den rekkefølgen'); }
  // (OV3) then the new questions, the quota full before changing boat; every page of type sporsmaal or veivalg has its place in the list
  // (seen red before VANLIGE had them: the new pages stood after the five by title, «Blir redskapet slitt?» before «Kvota er full»)
  { const v = O.vanlige(), at = id => v.indexOf('data-id="' + id + '"'), ny = ['kvota-er-full', 'inndratt', 'kaste-torsk', 'juksa-garn-eller-line', 'neste-baat', 'innbytte', 'kvoten-ved-baatbytte'];
    t.ok(ny.every((id, i, a) => at(id) > at('spilltid') && (!i || at(a[i - 1]) < at(id))), 'Vanlige spørsmål: kvota full, inndratt, kaste, redskapet, neste båt, innbytte, kvoten ved båtbytte i den rekkefølgen');
    const J = JSON.parse(PAKKE), alle = J.sider.filter(s => s.type === 'sporsmaal' || s.type === 'veivalg').map(s => s.id);
    t.eq(alle.filter(id => !O.VANLIGE.includes(id)), [], 'hver side av typen sporsmaal og veivalg står i VANLIGE'); }
  { const J = JSON.parse(PAKKE); J.sider.push({id:'vei-prove', emne:'kvote', type:'veivalg', tittel:['Kvota er full', 'The quota is full'], ord:[['full'], ['full']], blokker:[['Tre veier.', 'Three ways.'], {h:['Vent', 'Wait']}, ['Vent til nyttår.', 'Wait.'], {h:['Bytt', 'Change']}, {li:[['Bytt båt, se [[spilltid]].', 'Change.']]}]},
      {id:'spm-prove', emne:'spillet', type:'sporsmaal', tittel:['Spørsmål', 'Question'], ord:[['x'], ['x']], blokker:[{h:['Over', 'Head']}, ['Svaret er **ja**.', 'Yes.'], ['Mer.', 'More.']]});
    J.sider.push({id:'fet-prove', emne:'spillet', type:'fakta', tittel:['Fet', 'Bold'], ord:[['x'], ['x']], blokker:[['Se **a*b** her.', 'See.']]});
    J.sider.push({id:'vaer-prove', emne:'sikkerhet', type:'fakta', tittel:['Været', 'The weather'], ord:[['vær'], ['weather']], blokker:[['Tekst.', 'Text.']], flater:['verksted', 'maler']});
    const K2 = t.fresh({fetch:() => Promise.resolve({ok:true, json:() => Promise.resolve(J)})}); K2.set('S', K2.newState()); await K2.OPPSLAG.hent();
    t.eq([K2.OPPSLAG.forFlate('verksted'), K2.OPPSLAG.forFlate('maler'), K2.OPPSLAG.forFlate('trim')].map(s => s && s.id), ['vaer-prove', 'vaer-prove', null], 'forFlate gir siden som har flaten');
    // the four types as they are shown: veivalg with each way a card of its own, sporsmaal with the answer (its first paragraph) set
    // apart, sideomside with the table first, fakta as written; bold, and a link to a page by its title
    const H = id => K2.OPPSLAG.html(id), cnt = (s, x) => s.split(x).length - 1;
    const v = H('vei-prove'), q = H('spm-prove'), b = H('baatene-side-om-side'), f = H('line-staatid');
    t.eq([cnt(v, 'class="hb-vei"'), v.indexOf('Tre veier') < v.indexOf('class="hb-vei"'), cnt(v, 'data-pa="hbside" data-id="spilltid"')], [2, true, 1], 'veivalg: hver vei er et kort, teksten før dem står over, lenka er en knapp');
    t.eq([cnt(q, 'class="hb-svar"'), q.includes('<p class="hb-svar">Svaret er <b>ja</b>.</p>'), q.includes('<p>Mer.</p>')], [1, true, true], 'sporsmaal: bare det første avsnittet er svaret, uthevet, med fet skrift');
    t.ok(H('fet-prove').includes('<b>a*b</b>'), 'en fet med en stjerne inni vises fet');
    t.ok(b.indexOf('hb-tw') > 0 && b.indexOf('hb-tw') < b.indexOf('<p>'), 'sideomside: tabellen står først');
    t.ok(f.includes('<h5>') && !f.includes('class="hb-svar"') && !f.includes('class="hb-vei"'), 'fakta: som den er skrevet');
    t.ok([v, q, b, f].every(x => x.includes('data-pa="hbsvar"')), 'hver side spør «Fant du svaret?»'); }
  // the two marks: a link has no dot, a key has one
  t.eq(K.hbMerker('[[spilltid]] [[line-staatid]] [[tid.rate]]'), ['tid.rate'], 'en lenke til en side er ikke et tallmerke');
  t.eq(lenker('[[spilltid]] [[line-staatid]] [[tid.rate]]'), ['spilltid', 'line-staatid'], 'et tallmerke er ikke en lenke');
  t.eq(K.hbTekst('Se [[spilltid]], [[tid.rate]] ganger.', 'no'), 'Se [[spilltid]], ' + K.GAME_RATE + ' ganger.', 'lenka står urørt når tallene fylles inn');
  // the page shown: bold, a link to a page by its title, and a link to a page that is not there shows nothing (the build stops it first)
  const side = {id:'x', emne:'spillet', type:'sporsmaal', tittel:['T', 'T'], ord:[['a'], ['a']], blokker:[['Svaret er **ja**, se [[spilltid]] og [[finnes-ikke]].', 'Yes.'], ['Mer.', 'More.']]};
  t.eq(les('x.json', JSON.stringify(side)).feil, undefined, 'fet skrift og lenker er lov i en side');
  t.ok(les('x.json', JSON.stringify(Object.assign({}, side, {blokker:[['En **halv fet.', 'Half.']]}))).feil, 'en fet som ikke lukkes, stoppes');
  t.ok(les('x.json', JSON.stringify(Object.assign({}, side, {tittel:['En **fet** tittel', 'A title']}))).feil && les('x.json', JSON.stringify(Object.assign({}, side, {tittel:['Se [[spilltid]]', 'A title']}))).feil, 'en tittel med fet skrift eller en lenke stoppes');
  t.ok(les('x.json', JSON.stringify(Object.assign({}, side, {flater:['vaer', 'vaer']}))).feil && les('x.json', JSON.stringify(Object.assign({}, side, {flater:['Vær']}))).feil, 'flater med en meny to ganger eller et navn som ikke er en id, stoppes');
  t.eq(les('x.json', JSON.stringify(Object.assign({}, side, {flater:['vaer', 'lever']}))).s.flater, ['vaer', 'lever'], 'flater leses');
}
