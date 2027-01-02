// The same questions as in Discord, with the pages packaged as on the web.
import {fileURLToPath} from 'node:url';
import {lesAlle, pakke} from '../../tools/handbok/sider.mjs';

const pages = pakke(lesAlle(fileURLToPath(new URL('../../src/', import.meta.url))));
export const scripts = ['js/ui/06f-fishguide.js', 'js/ui/07d-oppslag.js'];
export const stubs = {fetch: async () => ({ok:true, json:async () => JSON.parse(pages)})};

export default async function(t){
  const K = t.K, G = K.GUIDE, O = K.OPPSLAG, s = K.newState();
  K.set('S', s);
  await O.hent();
  t.eq(Array.from({length:12}, (_, m) => G.status('snokrabbe', m) === 'open'),
    Array.from({length:12}, (_, m) => K.p2SnoSeason(K.p2SnoUTC(2027, m, 1), 1).open), 'snow crab months follow the plan, including July and December');
  t.eq(['lenke','agn','maks','dogn','min','grunn','dyp','blot'].map(k => K.hbFakta('sno.' + k)),
    [K.SNOC.lenke, K.POTS.sno.bait * K.SNOC.lenke, K.SNOC.max, K.SNOC.tendH / 24, K.SNOC.minCW / 10, K.SNOC.d[1], K.SNOC.d[2], K.SNOC.softMax * 100], 'snow crab figures from the pots and the fishery');
  t.eq(K.hbFakta('leppe.lenke'), K.get('LEP_LENKE'), 'wrasse string uses the hand-hauled pot limit');
  t.eq(G.gearSp('teine:sno').map(r => r[0]), ['snokrabbe'], 'snow pots catch snow crab only');
  t.eq(G.gearRows('snokrabbe').map(r => r[0][0]), ['teine:sno'], 'ordinary pots cannot be used for snow crab');
  s.t = K.p2SnoUTC(2026, 0, 1) * 60;
  for (const [place, lat, lon, north] of [['Kristiansand',58.146,8,false], ['Trondheim',63.436,10.4,true], ['Hammerfest',70.664,23.68,true]]){
    s.boat.pos = K.P(lat, lon);
    t.eq([G.status('kveite', 6), G.status('hummer', 11), G.status('breiflabb', 0)],
      north ? ['open', 'open', 'bycatch'] : ['closed', 'closed', 'open'], place + ': halibut, lobster and monkfish');
    t.eq([5,6,7,9,10].map(m => G.status('leppefisk', m)), ['closed','part','open','part','closed'], place + ': wrasse openings and closures');
    t.eq([9,10,11].map(m => G.status('snokrabbe', m)), ['closed','closed','open'], place + ': the offshore season is independent of the boat’s location');
  }
  K.fkBuild();
  s.lang = 'no';
  s.boat.pos = K.P(64.9, 11.2);
  s.t = K.p2SnoUTC(2028, 2, 15) * 60;
  G.act('gdSp', {sp:'taskekrabbe'});
  G.act('gdMon', {m:7});
  const summer = G.page();
  t.ok(summer.includes('Toppsesong') && !summer.includes('Lite der du er'), 'the August card uses August abundance even when opened in March');
  G.act('gdMon', {m:2});
  t.ok(G.page().includes('Lite der du er'), 'in March the same grounds are poor');
  s.t = K.p2SnoUTC(2026, 0, 1) * 60;
  // Render the cards too: a correct status can still be dropped from the best-month list.
  s.fm = {...s.fm, b:true};
  s.boat.type = 'sjark';
  K.applyVessel();
  K.set('depthF', () => 700);
  const card = (sp, m) => { G.act('gdSp', {sp}); G.act('gdMon', {m}); return G.page(); };
  for (const [lat, lon] of [[69.5, 14.5], [70.72, 15.5], [71.3, 14.5]]){
    s.boat.pos = K.P(lat, lon);
    const text = card('blakveite', 6);
    t.ok(text.includes('mai–aug') && text.includes('Sjekk kvoten') && !text.includes('Stoppdato'), 'best months before quota closure is announced at ' + lat + ' N: ' + G.monthsTxt('blakveite', 0.75));
  }
  for (const lang of ['no', 'en']){
    s.lang = lang;
    const no = lang === 'no';
    s.t = K.p2SnoUTC(2026, 7, 18) * 60;
    const known = card('snokrabbe', 2);
    t.ok(known.includes('2027') && known.includes('389 t') && known.includes('111 t'), lang + ' published snow crab allocation');
    s.t = K.p2SnoUTC(2028, 7, 18) * 60;
    const future = card('snokrabbe', 2);
    t.ok(future.includes('2029') && future.includes(no ? 'anslag' : 'estimate') && future.includes(K.snoYear(2029).vq + ' t') && future.includes(K.snoYear(2029).tq + ' t'), lang + ' distinguishes the next year’s simulated quota from a published allocation');
    s.boat.pos = K.P(60, 5);
    const south = card('uer', 0);
    t.ok(G.status('uer', 0) === 'open' && south.includes(no ? 'Sør for 62°' : 'South of 62°') && !/bare bifangst|by-?catch only/i.test(south), lang + ' no northern redfish restriction in the south');
    s.boat.pos = K.P(69.5, 14.5);
    t.eq([G.status('uer', 0),G.status('uer', 6)], ['bycatch','open'], lang + ' redfish in the north');
  }
  s.lang = 'no';
  s.t = K.p2SnoUTC(2026, 0, 1) * 60;
  const bk = K.bkSeason(2026), end = K.gDate(bk.stop).getUTCMonth();
  t.eq(G.status('blakveite', end), 'quota', 'before the Directorate’s notice, the closure is not public');
  s.t = bk.notice * 60;
  t.eq(G.status('blakveite', end), K.gDate(bk.stop).getUTCDate() === 1 ? 'bycatch' : 'part', 'a notified closure is reflected in the calendar');
  for (const [lang, questions] of Object.entries({
    no:['snøkrabbe', 'hvor kjøper jeg snøkrabbeteiner', 'når åpner snøkrabbefisket', 'snokrabbe', 'snø krabbe'],
    en:['snow crab', 'where can I buy snow crab pots', 'when does snow crab season close']
  })){
    s.lang = lang;
    for (const q of questions) t.ok(O.sok(q).sider.slice(0, 3).some(x => x.d.id === 'snokrabbe'), q);
    const i = lang === 'no' ? 0 : 1;
    for (const kind of ['art', 'redskap']){
      const names = G.sok().filter(entry => entry.k === kind);
      const lost = names.filter(entry => !O.sok(entry.t[i]).andre.some(x => x.d.id === entry.id));
      t.eq(lost.map(entry => entry.id), [], lang + ' handbook finds every ' + kind + ' card by name');
    }
    const hits = O.sok(questions[0]).andre.map(x => x.d.id);
    t.ok(hits.includes('snokrabbe') && hits.includes('teine:sno'), lang + ' search opens both cards');
    t.ok(O.sok('autoline').andre.some(x => x.d.id === 'line:auto'), lang + ' autoline');
  }
}
