// The handbook's pages and their facts (OV1, 14.12.2026; core/18-fakta.js hbFakta, hbVis, hbTekst, hbTabell; tools/handbok/sider.mjs):
// a number of the game is a mark in a page's text, looked up in the game's own data, and every mark and table of every page in
// src/handbok/ must be one the code knows, in both languages alike. The reader of the page files takes nothing that is not a page.
// Seen red before the change: core/18-fakta.js was not in the template, so hbFakta did not exist.
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { readFileSync } from 'node:fs';
import { les, lesAlle, tekster, pakke, menyer } from '../../tools/handbok/sider.mjs';

const SRC = join(dirname(fileURLToPath(import.meta.url)), '..', '..', 'src');

export default function (t){
  const K = t.K, V = K.VESSELS;
  t.ok(typeof K.hbFakta === 'function', 'kjernen har hbFakta');
  if (typeof K.hbFakta !== 'function') return;
  // the facts are the game's own numbers
  t.eq([K.hbFakta('baat.sjark.juksa'), K.hbFakta('baat.sjark.last'), K.hbFakta('baat.sjark.garn'), K.hbFakta('baat.sjark.stamper'), K.hbFakta('baat.sjark.mannskap')],
    [V.sjark.jukseMax, V.sjark.holdCap, V.sjark.gearMax.garn, V.sjark.gearMax.stamp, V.sjark.crewMax], 'en båts tall er VESSELS sine');
  t.eq(K.hbFakta('baat.sjark.navn'), V.sjark.name, 'en båts navn er paret {no, en}');
  t.eq([K.hbFakta('tid.rate'), K.hbFakta('tid.spilltime'), K.hbFakta('tid.spilldogn')], [K.GAME_RATE, 60 / K.GAME_RATE, 24 / K.GAME_RATE], 'klokka: farten, ekte minutter i en spilltime, ekte timer i et spilldøgn');
  for (const k of ['line', 'garn', 'brf', 'teine']){
    const b = K.soakBest(k);
    t.eq(K.hbFakta('staa.' + k + '.best'), b.h, k + ': timen redskapet holder mest, er soakBest');
    t.eq(K.hbFakta('staa.' + k + '.pst.' + b.h), 100, k + ': 100 % i den timen');
    t.eq(K.hbFakta('staa.' + k + '.pst.24'), Math.round(100 * K.soakCurve(k, 24).kg / b.kg), k + ': andelen etter et døgn er soakCurve mot det meste');
  }
  t.eq(K.hbFakta('staa.spis'), K.SOAK.eatH[0], 'timen det døde begynner å spises av');
  t.eq(K.hbFakta('staa.teine.dor'), K.SOAK.pot.die[0][0], 'timen fangsten begynner å dø i teina');
  // (the independent check of OV1: VESSELS.price is not what the yard asks for an ocean vessel or an offer with a licence, so it has no key)
  t.eq(K.hbFakta('baat.sjark.pris'), undefined, 'prisen har ingen nøkkel: verftets pris er ikke VESSELS.price alene');
  // what the code does not know, is undefined (never a guess, and never something of Object.prototype)
  t.eq(['baat.finnesikke.last', 'baat.sjark.finnesikke', 'baat.__proto__.navn', 'baat.sjark.constructor', 'baat.sjark', 'staa.trål.best', 'staa.line.pst.0', 'staa.line.pst.x', 'staa.garn.dor', 'tid.ukjent', 'ukjent', ''].map(k => K.hbFakta(k)),
    Array(12).fill(undefined), 'en nøkkel koden ikke kjenner, gir undefined');
  // (OV2b, 14.12.2026) the keys of the pages for the menus of the first ten minutes. Seen red before core/18-fakta.js had them: every
  // one undefined
  t.eq(['bolgegul', 'bolgerod', 'vindgul', 'vindrod'].map(f => K.hbFakta('baat.sjark.' + f)), V.sjark.risk.slice(0, 4), 'fargene i Vær-varselet er båtens risk (riskLevel)');
  t.eq([K.hbFakta('is.perkg'), K.hbFakta('sloy.torsk.pst'), K.hbFakta('sloy.sei.pst'), K.hbFakta('sloy.kveite.pst')], [K.ICE_PER_KG, Math.round(100 / K.SPECIES.torsk.uh), Math.round(100 / K.SPECIES.sei.uh), undefined],
    'isen per kg fisk, og sløyd vekt som andel av rund (SPECIES uh) for torsk, hyse og sei');
  t.eq(['e', 'a', 'b', 'x'].map(g => [K.hbFakta('kval.' + g + '.pst'), K.hbFakta('kval.' + g + '.dogn')]), [[Math.round(100 * K.GM.E), K.KEEP.d[1]], [100, K.KEEP.d[2]], [Math.round(100 * K.GM.B), K.KEEP.d[3]], [Math.round(100 * K.GM.X), K.KEEP.d[4]]],
    'kvalitetene: betalt mot A (GM), og døgnene i is de holder (KEEP)');
  t.eq([K.hbFakta('kval.v.pst'), K.hbFakta('kval.e.x')], [undefined, undefined], 'vrak og en ukjent del har ingen nøkkel');
  t.eq([K.hbFakta('min.torsk.n'), K.hbFakta('min.torsk.s'), K.hbFakta('min.torsk.n4'), K.hbFakta('min.uer.i12'), K.hbFakta('min.kveite.kg'), K.hbFakta('min.hyse.n4'), K.hbFakta('min.lyr.n'), K.hbFakta('min.torsk.navn').en],
    [K.MIN47.torsk.n, K.MIN47.torsk.s, K.MIN47.torsk.n4, K.MIN47.uer.i12, K.MIN47.kveite.kg, undefined, undefined, K.SPECIES.torsk.en], 'minstemålene er MIN47 (§ 47)');
  t.eq([K.hbFakta('kvote.vederlag'), K.hbFakta('kvote.bifangst.pst'), K.hbFakta('kvote.bifangst.kg')], [Math.round(100 * K.CONF_PAY), Math.round(100 * K.BYCATCH.share), K.BYCATCH.cod], 'vederlaget og bifangsten uten adgang');
  t.eq([K.hbFakta('kvote.aar'), K.hbFakta('kvote.u8.maks')], [undefined, undefined], 'uten spillklokke (S) har kvotene for året ingen verdi');
  { // the quota for the game's year now, read in two years (docs/planer/handbok-oppslagsverk.md «Tall som skifter med året»)
    const S0 = K.newState(); K.set('S', S0); const Hd = y => K.hOfDoy(y, 60), r = {};   // (1 March, at noon or so)
    for (const y of [2026, 2028]){ S0.t = Hd(y) * 60; const O = K.yearQuota(y).open;
      r[y] = [K.hbFakta('kvote.aar').no, K.hbFakta('kvote.u8.maks'), K.hbFakta('kvote.u10.garantert'), K.hbFakta('kvote.o10.maks'), K.hbFakta('kvote.kyst'), K.hbFakta('kvote.alder')];
      t.eq(r[y], [String(y), O.max[0], O.guar[1], O.max[2], O.kyst, O.alder], y + ': kvotene er yearQuota for spillets år');
      t.eq(K.hbTabell('kvote', 'no').rader.map(x => x[0]), ['Under 8 m', '8–9,99 m', '10–10,99 m'], y + ': kvotetabellen har de tre lengdene i åpen gruppe'); }
    t.ok(JSON.stringify(r[2026]) !== JSON.stringify(r[2028]), 'kvotene følger året (2026 og 2028 er ulike)');
    S0.t = Hd(2026) * 60; }
  // (OV3, 14.12.2026) quota, licence and changing boat; gear; the boats. Seen red before core/18-fakta.js had them: every one undefined
  t.eq([K.hbFakta('baat.kyst21.teiner'), K.hbFakta('baat.autoliner.kroker'), K.hbFakta('baat.sjark.kroker')], [V.kyst21.gearMax.teine, V.autoliner.autoHooks, undefined], 'teinene og autolinas kroker er VESSELS sine');
  t.eq([K.hbFakta('redskap.garn.folk'), K.hbFakta('line.hyse.kroker'), K.hbFakta('line.bank.agn'), K.hbFakta('line.auto.kroker'), K.hbFakta('line.auto.agn'), K.hbFakta('egn.kroktime'), K.hbFakta('line.teine.kroker')],
    [K.GEAR.garn.crewMin, K.LINE_KINDS.hyse.hooks, K.LINE_KINDS.bank.baitKg, K.LINE_KINDS.auto.hooks, K.LINE_KINDS.auto.baitKg, K.GPRICE.egnRate, undefined], 'garnas folk, stampenes kroker og agn, og egningen er spillets egne');
  t.eq([K.hbFakta('kvote.vilje.pst'), K.hbFakta('kvote.ledig.aar'), K.hbFakta('kvote.vilje.x')], [Math.round(100 * K.TI.share), K.KM.freeY, undefined], 'fangst med vilje (TI) og den ledige hjemmelens spillår (KM)');
  t.eq([K.hbFakta('bladb.dager'), K.hbFakta('bladb.kr'), K.hbFakta('bladb.x')], [K.BLADB.days, K.BLADB.kr, undefined], 'blad B: landingsdagene og kronene (BLADB)');
  t.eq([K.hbFakta('lott.laerling.1'), K.hbFakta('lott.laerling.2'), K.hbFakta('lott.laerling.3'), K.hbFakta('lott.laerling.4'), K.hbFakta('lott.hand.1')], [40, 60, 75, undefined, undefined], 'lærlingens lott første, andre og tredje år (LOTT.appr, § 24.4; OV5)');
  t.eq([K.hbFakta('handel.hurtigsalg.pst'), K.hbFakta('handel.provisjon.pst'), K.hbFakta('handel.fond.pst')], [Math.round(100 * K.MB.quick), Math.round(100 * K.MB.comm), Math.round(100 * K.INN)], 'hurtigsalget, provisjonen og Kystfondet');
  K.set('S', null); t.eq([K.hbFakta('handel.innbytte.pst'), K.hbFakta('hjemmel.h9.torsk'), K.hbFakta('handel.egenkapital.pst')], [undefined, undefined, undefined], 'uten spillklokke (S) har innbyttet, hjemlene og egenkapitalen ingen verdi');
  { const S0 = K.newState(); K.set('S', S0); K.ensureFleet(); const Hd = y => K.hOfDoy(y, 60), r = {};
    // the trade-in: a bare hull is worth this share of its list price, and a licence this share of its value (vesselValue)
    const hull = (t, l) => ({id:'x', boat:{type:t}, equip:{}, lic:l || null});
    for (const y of [2026, 2028]){ S0.t = Hd(y) * 60; const O = K.LIC_OFFERS.find(o => o.id === 'h20'), l = {id:'h9'};
      r[y] = [K.hbFakta('hjemmel.h20.torsk'), K.hbFakta('hjemmel.h20.pris'), K.hbFakta('hjemmel.h10b.navn').no];
      t.eq(r[y], [Math.round(K.licQ(O).torsk / 100) / 10, K.VESSELS.kyst21.price + K.licValue(O), K.LIC_OFFERS.find(o => o.k === 'h10b').no], y + ': hjemmelen på verftet er licQ og prisen VESSELS + licValue for spillets år');
      t.eq([K.hbFakta('handel.innbytte.pst'), K.hbFakta('handel.hjemmel.pst')], [Math.round(100 * K.vesselValue(hull('plastsjark')) / K.VESSELS.plastsjark.price), Math.round(100 * (K.vesselValue(hull('snekke', l)) - K.vesselValue(hull('snekke'))) / K.licValue(l))], y + ': innbytteverdien er vesselValue sin');
      t.eq(K.hbTabell('hjemler', 'no').rader.length, K.LIC_OFFERS.length, y + ': hjemmeltabellen har en rad per tilbud med hjemmel'); }
    t.ok(JSON.stringify(r[2026]) !== JSON.stringify(r[2028]), 'hjemlenes kvote følger året (2026 og 2028 er ulike)');
    // the bank: the equity without a trade-in, and with Kystfondet's top-up (deal), on an empty company
    t.eq([K.hbFakta('handel.egenkapital.pst'), K.hbFakta('handel.egenkapital.fond')], [Math.round(100 * K.deal(2e6, 0, false).eqNeed / 2e6), Math.round(100 * K.deal(2e6, 0, true).eqNeed / 2e6)], 'egenkapitalen er bankens (deal)');
    t.ok(K.hbFakta('handel.egenkapital.pst') > K.hbFakta('handel.egenkapital.fond'), 'Kystfondet gjør egenkapitalen mindre');
    t.eq([K.hbFakta('hjemmel.finnesikke.torsk'), K.hbFakta('hjemmel.h9.ukjent'), K.hbFakta('handel.innbytte.x'), K.hbFakta('handel.ukjent.pst')], [undefined, undefined, undefined, undefined], 'en hjemmel eller en andel koden ikke kjenner, gir undefined');
    S0.t = Hd(2026) * 60; }
  // (OV6, steg 245) the operations plan, rest, the crew, the gear of kap. 8, the money, safety and the harbours. Seen red before
  // core/18-fakta.js had them: every one undefined
  t.eq(['line', 'garn', 'teine'].map(k => K.hbFakta('plan.staa.' + k)), [K.DRP2.soakDef.line, K.DRP2.soakDef.garn, K.DRP2.soakDef.teine], 'driftsplanens ståtid er DRP2.soakDef');
  t.eq([K.hbFakta('plan.dag.timer'), K.hbFakta('plan.felt'), K.hbFakta('plan.juksplasser'), K.hbFakta('plan.sjo.pst'), K.hbFakta('plan.sjo.maks')], [K.DRP2.dayMax, K.DRP3.fieldsMax, K.DRP3.jigPlaces, Math.round(100 * K.SEA_SAFE), K.P3_SEAMAX],
    'driftsplanens dag, felt, juksplasser og sjøen den går i');
  t.eq([K.hbFakta('energi.sjo'), K.hbFakta('energi.koye'), K.hbFakta('energi.lav'), K.hbFakta('energi.treg.pst'), K.hbFakta('energi.sovn.timer'), K.hbFakta('energi.vaakne')],
    [Math.round(600 * K.ENERGY.sea) / 10, Math.round(600 * K.ENERGY.quay) / 10, K.ENERGY.warn, Math.round(100 * (1 - K.ENERGY.slow)), K.ENERGY.sleep / 60, K.ENERGY.wake], 'energien: brukt på sjøen og fått i køya i timen, grensa, søvnen');
  t.eq([K.hbFakta('rorbu.kr'), K.hbFakta('rorbu.timer'), K.hbFakta('flytt.bil.km'), K.hbFakta('flytt.bil.krkm'), K.hbFakta('flytt.fly.kr'), K.hbFakta('bestmann.lav'), K.hbFakta('bestmann.hoy'), K.hbFakta('bestmann.lengde')],
    [K.RORBU.kr, Math.round(100 / (K.RORBU.rate * 60)), K.CMOVE.car, K.CMOVE.kmKr, K.CMOVE.airKr, K.LOTT.mate[0][1], K.LOTT.mate[1][1], K.LOTT.mate[0][0]], 'rorbua, flyttingen av mannskap og bestmannshyren');
  t.eq([K.hbFakta('redskap.garn.hand'), K.hbFakta('haler.garn.lengde'), K.hbFakta('juksa.maskin'), [1, 2, 3].map(i => K.hbFakta('juksa.passer.' + i)), K.hbFakta('juksa.passer.4')],
    [K.GEAR.garn.hand, K.EQUIP.garnhaler.fit.minLen, K.JIG.machine / K.JIG.hand, K.EQUIP.jukseLv.tiers.map(x => x.tend), undefined], 'garn for hånd, garnhaleren, juksamaskinen og hvor mange én passer');
  t.eq([K.hbFakta('kniv.1.sloy'), K.hbFakta('kniv.2.feil'), K.hbFakta('hott.1.ripe'), K.hbFakta('hott.2.line'), K.hbFakta('propell.1.plan'), K.hbFakta('propell.3.diesel'), K.hbFakta('propell.4.plan'), K.hbFakta('kniv.0.sloy')],
    [Math.round(100 * K.EQUIP.kniv.tiers[1].gut), Math.round(100 * K.EQUIP.kniv.tiers[2].slip), Math.round(100 * K.EQUIP.hott.tiers[1].rail), Math.round(100 * K.EQUIP.hott.tiers[2].haul), Math.round(100 * K.PROPUP[0].pl), Math.round(100 * K.PROPUP[2].fuel), undefined, undefined],
    'kniv, høtt og propell: trinnenes prosent');
  t.eq([K.hbFakta('verft.timer'), K.hbFakta('verft.min'), K.hbFakta('service.tid.pst'), K.hbFakta('service.tilbake.pst')], [K.YARD_H, Math.round(K.YARD_H * 60 / K.GAME_RATE), Math.round(100 * K.CARE.shopTime), Math.round(100 * K.CARE.sellF)],
    'verftets og butikkens jobb, og servicen');
  t.eq([K.hbFakta('redning.slep'), K.hbFakta('redning.mayday'), K.hbFakta('redning.medlem'), K.hbFakta('trekk.lag'), K.hbFakta('trekk.prod'), K.hbFakta('trekk.finnesikke'), K.hbFakta('mva.pst'), K.hbFakta('mva.grense')],
    [K.PRICE.tow, K.PRICE.rescue, K.PRICE.member, Math.round(10000 * K.TREKK.lag) / 100, Math.round(10000 * K.TREKK.prod) / 100, undefined, Math.round(10000 * K.MVA.rate) / 100, K.MVA.limit], 'Redning, trekkene og MVA');
  t.eq([K.hbFakta('plan.dogn.folk'), K.hbFakta('mat.maaltider'), K.hbFakta('bank.auto.pst'), K.hbFakta('bank.leveringer')], [K.DRP2.watchN, K.MEAL.at.length, Math.round(100 * K.BANK.autoMax), K.BANK.notes],
    'døgndriftens folk, måltidene og banken (sett røde uten nøklene og konstantene, kontrollen 15.12.2026)');
  t.eq([K.hbFakta('struktur.kutt.pst'), K.hbFakta('struktur.aar')], [Math.round(100 * K.STRUCT.cut), K.STRUCT.years], 'strukturkvoten: avkortingen og årene (STRUCT)');
  t.eq([K.hbFakta('skatt.fisker.pst'), K.hbFakta('skatt.fisker.maks'), K.hbFakta('skatt.fisker.dager'), K.hbFakta('skatt.as.pst')], [Math.round(100 * K.TAX.fisk.share), K.TAX.fisk.max, K.TAX.fisk.days, Math.round(100 * K.TAX.as.rate)], 'skatten: fiskerfradraget og AS');
  { const mot = K.PORTS.filter(p => p.mottak && !p.havOnly), H = K.hbTabell('havner', 'no');
    t.eq([K.hbFakta('havn.mottak.antall'), K.hbFakta('havn.rorbu.antall'), K.hbFakta('havn.naust.antall')], [mot.length, K.RORBUER.length, 1], 'havnene: mottakene en kystbåt leverer på, rorbuene og naustet');
    t.ok(K.hbFakta('havn.mottak.antall') > 100 && K.hbFakta('havn.verft.antall') > 50 && K.hbFakta('havn.butikk.antall') > 30, 'hele kysten er med, ikke bare Senja');
    t.eq(H.rader.map(r => r.slice(2)), [['Ja', 'Ja', 'Ja', '–', '–', '–'], ['–', '–', '–', 'Ja', '–', '–'], ['–', '–', 'Ja', '–', 'Ja', '–'], ['–', '–', 'Ja', '–', 'Ja', '–'], ['–', '–', '–', '–', '–', 'Ja'], ['–', '–', '–', '–', '–', 'Ja']],
      'mottaket: fisk, is, agn og drivstoff; butikken: utstyr; småbåtverftet og storbåtverftet: drivstoff og båter; rorbua og naustet: hvile');
    t.eq(K.hbTabell('garn', 'en').rader, K.NETOPT.map(([ty, m]) => [K.NETTY[ty].en, String(m)]), 'garntabellen er butikkens garn, NETOPT, med maskevidden');
    t.eq([K.hbFakta('garn.9.navn'), K.hbFakta('garn.0.ukjent')], [undefined, undefined], 'et garn som ikke finnes, er undefined');
    // (the stikkprøve along the coast: a plant, a shop and a yard in the south, the middle and the north have what the table says)
    const ll = x => K.natLL(x.p), stk = [['Egersund', 58, 59], ['Bud', 62.5, 63.2], ['Båtsfjord', 70.3, 70.8]].map(([n, a, b]) => {
      const nr = (k, f) => K.PORTS.filter(f).filter(x => ll(x).lat >= a - 0.6 && ll(x).lat <= b + 0.6).map(x => ({x, sv:K.portServices(x)}));
      const m = nr(0, x => x.mottak && !x.havOnly).find(r => r.x.name.startsWith(n)) || null;
      return {n, mottak:!!m && m.sv.mottak && !!m.x.ice && m.sv.bunker, butikk:nr(0, x => /butikk/.test(x.sted || '') && !/verft/.test(x.sted || '')).every(r => r.sv.butikk && !r.sv.bunker),
        verft:nr(0, x => /verft/.test(x.sted || '')).every(r => r.sv.verft && r.sv.bunker)}; });
    t.eq(stk, [{n:'Egersund', mottak:true, butikk:true, verft:true}, {n:'Bud', mottak:true, butikk:true, verft:true}, {n:'Båtsfjord', mottak:true, butikk:true, verft:true}],
      'stikkprøven sør, midt og nord: mottaket har is, agn og drivstoff, butikkene ikke drivstoff, verftene drivstoff');
    t.eq([K.hbFakta('havn.ukjent.antall'), K.hbFakta('havn.mottak.ukjent'), K.hbFakta('havn.__proto__.antall')], [undefined, undefined, undefined], 'et sted eller felt koden ikke kjenner, er undefined'); }
  t.eq(K.hbTabell('minstemaal', 'en').rader.map(x => x[0]), Object.keys(K.MIN47).map(sp => K.SPECIES[sp].en), 'minstemåltabellen har en rad per art i MIN47');
  t.eq(K.hbTabell('bolger', 'no').rader.length, Object.keys(V).filter(id => !V[id].lock).length, 'bølgetabellen har en rad per båt som kan kjøpes');
  // the numbers as a page shows them
  t.eq([K.hbVis(1150000, 'no'), K.hbVis(1150000, 'en'), K.hbVis(8.5, 'no'), K.hbVis(8.5, 'en'), K.hbVis(10, 'no'), K.hbVis(0.125, 'en'), K.hbVis({no:'a', en:'b'}, 'en'), K.hbVis(undefined, 'no')],
    ['1\u00a0150\u00a0000', '1,150,000', '8,5', '8.5', '10', '0.13', 'b', ''], 'tall med tusenskille og høyst to desimaler, norsk og engelsk; en tekst i sitt språk');
  t.eq(K.hbTekst('Rommet tar [[baat.sjark.last]] kg, [[tid.rate]] ganger.', 'no'), 'Rommet tar ' + K.hbVis(V.sjark.holdCap, 'no') + ' kg, ' + K.GAME_RATE + ' ganger.', 'merkene i en tekst fylles inn');
  t.eq(K.hbMerker('a [[tid.rate]] b [[baat.sjark.last]] c [[ikke et merke] [[A.B]]'), ['tid.rate', 'baat.sjark.last'], 'merkene en tekst ber om');
  // the table of the boats: one row a boat, the same columns in both languages
  const no = K.hbTabell('baater', 'no'), en = K.hbTabell('baater', 'en');
  const kjop = Object.keys(V).filter(id => !V[id].lock);
  t.ok(kjop.length < Object.keys(V).length && kjop.length > 5, 'noen båter er ikke til salgs ennå (lock), og de fleste er');
  t.eq([no.rader.length, en.rader.length, no.hode.length, en.hode.length], [kjop.length, kjop.length, no.rader[0].length, en.rader[0].length], 'båttabellen har én rad per båt som kan kjøpes, og like mange kolonner som overskrifter');
  t.ok(!no.hode.some(h => /pris/i.test(h)) && !en.hode.some(h => /price/i.test(h)), 'båttabellen har ingen pris');
  t.ok(no.rader.every(r => r.every(c => typeof c === 'string' && c.length > 0)), 'ingen tom rute i båttabellen (– der båten ikke har det)');
  t.eq(no.rader[kjop.indexOf('sjark')][0], V.sjark.name.no, 'radene står i VESSELS sin rekkefølge, med båtens navn først');
  t.eq([K.hbTabell('finnesikke', 'no'), K.hbTabell('constructor', 'no')], [null, null], 'en tabell koden ikke kjenner, er null');

  // every page of src/handbok/: read by the same reader as the build, every mark and table known, the two languages asking for the same
  const sider = lesAlle(SRC);   // (with the game clock from above: the quota keys need one, as in the game)
  t.ok(sider.length >= 3, 'det er sider i src/handbok/ (' + sider.length + ')');
  for (const s of sider){
    const m = [0, 1].map(l => tekster(s, l).flatMap(x => K.hbMerker(x)));
    t.eq(m[0].concat(m[1]).filter(k => K.hbFakta(k) === undefined), [], s.id + ': hvert merke finnes i spillets data');
    t.eq(m[0].slice().sort(), m[1].slice().sort(), s.id + ': norsk og engelsk ber om de samme tallene');
    t.eq(s.blokker.filter(b => b.tabell && !K.hbTabell(b.tabell, 'no')).map(b => b.tabell), [], s.id + ': hver tabell finnes');
    // (a link to another page, [[side-id]] with no dot, stays on purpose and is made a button when shown, OV2)
    t.ok([0, 1].every(l => tekster(s, l).every(x => !/\[\[|\]\]/.test(K.hbTekst(x, l ? 'en' : 'no').replace(/\[\[[a-z0-9][a-z0-9-]*\]\]/g, '')))), s.id + ': ingen merker står igjen etter utfyllingen');
  }
  t.eq(JSON.parse(pakke(sider)).sider.map(s => s.id), sider.map(s => s.id).sort(), 'pakka har sidene sortert etter id');
  // (OV6, steg 245) the player is never told that a place is fished down (CLAUDE.md; Jonas 14.12.2026: «Spillere skal jo aldri få beskjed
  // om at det er nedfisket noe sted»), not in a page's text and not in its search words. Seen red with kveitepilk as OV3 wrote it
  const NED = /nedfisk|fisket ned|overfisk|fished[- ]down|overfish|depleted/i;
  t.eq(sider.filter(s => [0, 1].some(l => tekster(s, l).concat((s.ord || [])[l] || []).some(x => NED.test(x)))).map(s => s.id), [], 'ingen side sier at et sted er fisket ned');
  // (22.12.2026) the sources the player reads, in the pages and under «Loven bak» at a purchase (RM_WHY): the participation regulations for
  // 2026 are J-66-2026 (§ 6 and § 13, read at fiskeridir.no 22.12.2026), and J-30-2026 was the quota regulation, which expired 4 March; its
  // rules stand in J-209-2026. Seen red before the change: six pages and the two reasons 'open' and 'mb.open' named J-30-2026.
  // VENTER: a page another session owns now (neste-baat: PR #932, steg 272); that session corrects its two lines and empties the list
  { const VENTER = [];
    const kilder = sider.filter(s => !VENTER.includes(s.id)).flatMap(s => [0, 1].flatMap(l => tekster(s, l).map(x => [s.id, x]))).concat(Object.entries(K.RM_WHY).filter(([, w]) => w.law).map(([k, w]) => ['RM_WHY ' + k, w.law]));
    const uniq = a => [...new Set(a)], DELT = /(?:deltakerforskriften|participation regulations)[^()]*\((J-\d+-\d{4})/i;
    t.eq(uniq(kilder.filter(([, x]) => /J-30-2026/.test(x)).map(([k]) => k)), [], 'ingen kilde viser til den utgåtte kvoteforskriften J-30-2026');
    const delt = kilder.map(([k, x]) => [k, (DELT.exec(x) || [])[1]]).filter(([, j]) => j);
    t.ok(delt.length >= 10 && delt.every(([, j]) => j === 'J-66-2026'), 'deltakerforskriften er J-66-2026 der den er kilden (' + delt.length + ' steder)', uniq(delt.filter(([, j]) => j !== 'J-66-2026').map(([k]) => k))); }
  // (the kontroll 14.12.2026: the check above was red for any page with a link, which stays in the text on purpose. Seen red with the
  // link in a copy of spilltid before the check took links out)
  { const s = {tittel:['T', 'T'], blokker:[['Se [[line-staatid]], [[tid.rate]] ganger.', 'See [[line-staatid]], [[tid.rate]] times.']]};
    t.ok([0, 1].every(l => tekster(s, l).every(x => !/\[\[|\]\]/.test(K.hbTekst(x, l ? 'en' : 'no').replace(/\[\[[a-z0-9][a-z0-9-]*\]\]/g, '')))), 'en lenke til en side er ikke et merke som står igjen'); }

  // (OV4, steg 243) the web pages' addresses: the one switch (HB_WEB, core/00b-game-site.js), read by the build and by «Del lenke».
  // Seen red before the function was there (hbWebUrl is not a function)
  t.ok(typeof K.hbWebUrl === 'function', 'kjernen har hbWebUrl');
  if (typeof K.hbWebUrl === 'function')
    t.eq([K.hbWebUrl('torskekvoten', 'no'), K.hbWebUrl('torskekvoten', 'en'), K.hbWebUrl('', 'no'), K.hbWebUrl(null, 'en'), K.hbWebUrl('is', 'en', 'test.detstorebla.no'), K.hbWebUrl('is', 'xx')],
      ['https://' + K.HB_WEB.no.host + '/' + K.HB_WEB.no.dir + '/torskekvoten', 'https://' + K.HB_WEB.en.host + '/' + K.HB_WEB.en.dir + '/torskekvoten', 'https://' + K.HB_WEB.no.host + '/' + K.HB_WEB.no.dir + '/',
        'https://' + K.HB_WEB.en.host + '/' + K.HB_WEB.en.dir + '/', 'https://test.detstorebla.no/' + K.HB_WEB.en.dir + '/is', 'https://' + K.HB_WEB.no.host + '/' + K.HB_WEB.no.dir + '/is'],
      'nettsidenes adresse: siden på språket, forsida uten id, testutgavens vert for begge, norsk for et ukjent språk');
  t.eq([K.HB_WEB.no.host, K.HB_WEB.en.host], [K.GAME_SITES.no.host, K.GAME_SITES.en.host], 'norsk på detstorebla.no og engelsk på thecoldbluegame.com (Jonas 14.12.2026)');

  // the reader takes a page and nothing else
  const god = {id:'x', emne:'redskap', type:'fakta', tittel:['Norsk', 'English'], ord:[['a'], ['b']], blokker:[['Avsnitt.', 'Paragraph.'], {h:['Over', 'Head']}, {li:[['En', 'One']]}, {tabell:'baater'}], se:['y'], kilde:[['Kilde', 'Source']]};
  const med = (o, navn = 'x.json') => les(navn, JSON.stringify({...god, ...o}));
  t.ok(!!med({}).s, 'en side med alle slags blokker leses');
  t.eq(med({}).s, god, 'og kommer ut som den gikk inn');
  const feil = {
    'feil navn':med({}, 'y.json'), 'navn med store bokstaver':les('X.json', JSON.stringify({...god, id:'X'})), 'ikke JSON':les('x.json', '{'), 'en liste':les('x.json', '[]'),
    'ukjent felt':med({skript:'x'}), 'ukjent emne':med({emne:'annet'}), 'ukjent type':med({type:'annet'}), 'tittel på ett språk':med({tittel:['Norsk']}), 'tom engelsk tittel':med({tittel:['Norsk', ' ']}),
    'markup i teksten':med({blokker:[['Et <b>avsnitt</b>', 'A paragraph']]}), 'avsnitt på ett språk':med({blokker:[['Bare norsk']]}), 'ingen blokker':med({blokker:[]}),
    'blokk med to slag':med({blokker:[{h:['a', 'b'], tabell:'baater'}]}), 'tabell med rart navn':med({blokker:[{tabell:'<x>'}]}), 'liste uten punkter':med({blokker:[{li:[]}]}),
    'ord som én liste':med({ord:['a', 'b']}), 'ingen ord på engelsk':med({ord:[['a'], []]}), 'se på seg selv':med({se:['x']}), 'kilde på ett språk':med({kilde:[['Bare norsk']]}), 'byggets merke i teksten':med({blokker:[['@include(js/x.js)', 'x']]}),
    'usynlig tegn':med({blokker:[['a\u200bb', 'ab']]})};
  t.eq(Object.keys(feil).filter(k => !feil[k].feil || feil[k].s), [], 'det som ikke er en side, leses ikke');

  // (OV2, with Magnus' menyer from PR #636) the menus a page may name in «flater» are read from the game's own lists: the phone's apps
  // (APPS) and the drawer's pages (DRAWER). Seen red with the APPS pattern misspelt (null). And how many menus have no page yet (the
  // plan: every menu shall have one; the handbook and the admin get no «?», ui/07e-hjelpknapp.js)
  const M = menyer(SRC);
  t.ok(M && M.size > 40 && ['vaer', 'kvote', 'regler', 'guide', 'lever', 'is', 'fiske', 'last'].every(f => M.has(f)) && !M.has('finnesikke'), 'menyene leses fra appene og skuffen (' + (M && M.size) + ')');
  const med2 = new Set(sider.flatMap(s => s.flater || [])), alle = M ? [...M].filter(f => f !== 'handbok' && f !== 'admin') : [];
  t.note('menyene uten side: ' + alle.filter(f => !med2.has(f)).length + ' av ' + alle.length);
}
