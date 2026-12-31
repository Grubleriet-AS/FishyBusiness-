// ===== The handbook's facts (OV1, 14.12.2026, docs/planer/handbok-oppslagsverk.md) =====
// A page of the handbook (src/handbok/<id>.json) never has a number of the game written by hand: its text has marks, [[key]], and
// a table is named by its key. Both are looked up here, in the game's own data, so a page cannot say something else than the game
// does after a number is tuned. The same functions answer in the game (ui/07d-oppslag.js) and in Node (tests/unit/handbok.test.mjs,
// and the web pages' build later), since the core runs in both. A key the code does not know gives undefined, and the unit test
// is red for a page that has one.
//
// Only what the player steers by is given a key (Jonas 14.12.2026: «tall spilleren styrer etter»): what a boat holds and carries,
// how long the gear should stand, the clock. Never the catch model's own factors.
//   baat.<id>.<felt>      a boat of VESSELS: navn, lengde (m), last (kg), is (kg), marsjfart, toppfart (knots), juksa (reels at most),
//                         garn, stamper (at most aboard), mannskap (crew at most, besides the player), koyer
//   staa.<slag>.best      the hour the gear holds the most (soakBest: line, garn, brf the monkfish net, teine)
//   staa.<slag>.pst.<t>   the share (%) of that most it holds after t hours (soakCurve)
//   staa.spis             the hour from which what hangs dead is eaten off (SOAK.eatH)
//   staa.teine.dor        the hour from which the catch starts to die in a pot (SOAK.pot.die)
//   sno.<key>            pots and bait per string, pot limit, tending days, shell width, bank depths and soft crab limit (SNOC)
//   leppe.lenke          wrasse pots per string (LEP_LENKE)
//   tid.rate              game time against real time (GAME_RATE)
//   tid.spilltime         real minutes in a game hour; tid.spilldogn: real hours in a game day
// (OV2b, 14.12.2026: the pages for the menus of the first ten minutes)
//   baat.<id>.bolgegul    the wave height (m) the Weather app's forecast turns yellow for the boat from (riskLevel, risk[0]); bolgerod
//                         red (risk[1]); vindgul and vindrod the same for the wind (m/s, risk[2] and risk[3])
//   is.perkg              kg of ice per kg of fish in the hold, the hold as built (ICE_PER_KG; a better insulated hold needs less, fx.ice)
//   sloy.<art>.pst        a gutted fish's weight as a share (%) of its round weight (1 / SPECIES uh), torsk, hyse, sei
//   kval.<e|a|b|x>.pst    what a grade is paid against grade A (%, GM)
//   kval.<e|a|b|x>.dogn   the days in ice a fish that came aboard fresh keeps the grade (KEEP; iced and bled: a day a day)
//   kvote.aar             the game's year now (a text, so it gets no thousands space); the quota keys below are for that year
//   kvote.<g>.maks        the open group's maximum quota (t) the year started with (a raise, openMaxAdd, is not in it), by vessel length g: u8, u10, o10 (yearQuota,
//                         lenGroup); kvote.<g>.garantert the guaranteed quota; kvote.<g>.lengde the band as a text
//   kvote.kyst, kvote.alder  the open group's coastal-fishing and age additions (t) for the year (yearQuota open.kyst, open.alder)
//   kvote.vederlag        the share (%) of a confiscation's value paid back (CONF_PAY)
//   kvote.bifangst.pst    without access, cod, haddock and saithe at most this share (%) of a landing (BYCATCH.share); .kg the cod a year
//   min.<art>.<n|s>       the minimum size (cm) north and south of 62° N (MIN47); min.torsk.n4 within 4 nm north of 62° N, min.uer.i12
//                         within 12 nm, min.kveite.kg the halibut's weight; min.<art>.navn the species' name
// (OV3, 14.12.2026: quota, licence and changing boat; gear; the boats)
//   baat.<id>.teiner      pots at most aboard (gearMax.teine); baat.<id>.kroker the autoline's hooks (autoHooks)
//   hjemmel.<k>.navn      an offer with a licence at the yard (LIC_OFFERS, k its k or id); .torsk its cod quota (t) for the game's year now
//                         (licQ, as the yard's sheet shows it before the seller's catch is taken off); .pris the yard's price (kr) now:
//                         the hull and the licence's value (VESSELS price + licValue, as ui/phone/10-fartoy.js shows it). Undefined
//                         without a game clock, as the quota keys
//   handel.innbytte.pst   a hull's trade-in value as a share (%) of its list price (vesselValue on a bare hull); handel.hjemmel.pst the
//                         share of a licence's value counted with it (vesselValue); both read through vesselValue, so without a game
//                         clock they are undefined
//   handel.hurtigsalg.pst the quick sale to the broker or to the register, a share (%) of the value (MB.quick, mbQuick, kmQuick);
//                         handel.provisjon.pst the broker's commission on a sale between players (MB.comm)
//   handel.egenkapital.pst  the equity (%) the bank asks of a boat's price without a trade-in (deal); handel.egenkapital.fond with
//                         Kystfondet's top-up on the first boat with a licence; handel.fond.pst that top-up (INN). Undefined without S
//   redskap.garn.folk     the people aboard nets need at least (GEAR.garn.crewMin)
//   line.<hyse|bank|auto>.kroker  hooks a tub (a lenke of the autoline); .agn kg of bait it takes (LINE_KINDS)
//   egn.kroktime          hooks one person baits in an hour (GPRICE.egnRate)
//   kvote.vilje.pst       the share (%) of the fish a species must be, after its quota is full, for its catch to count as taken on purpose
//                         (TI.share); kvote.ledig.aar the game years a free right is kept without a boat (KM.freeY)
//   bladb.dager, bladb.kr the landing days and the kroner landed in all that put a player on blad B (BLADB)
// (OV5, steg 244, 14.12.2026: the page about the share, lott)
//   lott.laerling.<1|2|3>  an apprentice's share (%) of a hand's share in his first, second and third year at sea (LOTT.appr, § 24.4)
// (OV6, steg 245, 15.12.2026: the operations plan, the crew and rest, the harbours, the money, safety, and the old entries of kap. 8)
//   plan.staa.<line|garn|teine>  the hours the plan lets the gear stand (DRP2.soakDef: fixed, not the gear's best hour); plan.dag.timer
//                         the longest day of a day trip (DRP2.dayMax); plan.felt the fields a plan sets at most (DRP3.fieldsMax);
//                         plan.juksplasser the jig places it adds (DRP3.jigPlaces); plan.sjo.pst the share (%) of the boat's red wave
//                         height the plan goes out in (SEA_SAFE), plan.sjo.maks the sea (m) it never goes out in more than (P3_SEAMAX)
//   energi.sjo            your energy spent an hour at sea (%, ENERGY.sea); energi.koye gained an hour in a bunk at the quay (ENERGY.quay);
//                         energi.lav the energy (%) under which you work slower (ENERGY.warn), energi.treg.pst how much slower (1 - slow);
//                         energi.sovn.timer the hours you sleep when it runs out (ENERGY.sleep), energi.vaakne the energy you wake with
//   rorbu.kr              a night in a rorbu (RORBU.kr); rorbu.timer the hours from empty to full there (RORBU.rate)
//   flytt.bil.km          crew moved to another boat go by car up to this far (CMOVE.car), flytt.bil.krkm a km; flytt.fly.kr by air
//   bestmann.<lav|hoy>    the mate's day wage (kr) under and from bestmann.lengde m (LOTT.mate)
//   redskap.garn.hand     how many times as long nets take hauled by hand (GEAR.garn.hand); haler.garn.lengde the boats (m) a net
//                         hauler fits from (EQUIP.garnhaler.fit.minLen); juksa.maskin how many times a hand jig a reel fishes
//                         (JIG.machine / JIG.hand); juksa.passer.<1|2|3> the reels one person tends with each tier (jukseLv tend)
//   kniv.<1|2>.sloy|feil  a tier's faster gutting and fewer badly gutted fish (%, EQUIP.kniv); hott.<1|2>.ripe|line fewer fish over
//                         the rail and a tub of line faster (%, EQUIP.hott); propell.<1|2|3>.plan|dep|diesel|fart (%, PROPUP)
//   verft.timer           the game hours a job at the yard or the shop takes (YARD_H), verft.min the same in real minutes
//   service.tid.pst       the shop's time for a repair against the crew's (%, CARE.shopTime); service.tilbake.pst what it buys gear back
//                         at, of the new price times the condition (CARE.sellF)
//   redning.<slep|mayday|medlem>  the Redning app's tow, its rescue after a MAYDAY, and the year's membership (kr, PRICE)
//   trekk.<lag|pens|prod|forsk|ress|ktrl>  the levies of a landing note (%, TREKK)
//   mva.pst, mva.grense   the VAT on a landing (%) and the twelve months' sales that register it (MVA)
//   skatt.fisker.pst|maks|dager  the fisherman's deduction (TAX.fisk); skatt.as.pst the company tax (TAX.as.rate)
//   garn.<i>.navn|maske  the nets the shop sells, in the order of NETOPT: the kind's name (NETTY) and the mesh (mm)
//   plan.dogn.folk        the people aboard, you counted, round the clock needs (DRP2.watchN); mat.maaltider the meals a day at sea (MEAL.at)
//   bank.auto.pst         the most of what comes in that is put aside in the tax account (BANK.autoMax); bank.leveringer the landing notes
//                         the bank wants before a boat loan (BANK.notes)
//   struktur.kutt.pst     what a structured right is cut by (%, STRUCT.cut); struktur.aar the years it lasts (STRUCT.years)
//   havn.<slag>.<felt>    the places along the coast (PORTS, RORBUER): slag mottak, butikk, verft (all of them), smaaverft and storverft (steg 326;
//                         havn.smaaverft.maks the longest boat, m), rorbu, naust; felt antall, or what
//                         they have (lever, isagn, diesel, utstyr, baater, hvile: {no:'Ja', en:'Yes'} or 0)
const HBF_BAAT = {navn:v => v.name, lengde:v => v.len, last:v => v.holdCap, is:v => v.iceCap, marsjfart:v => v.vcruise, toppfart:v => v.vmax,
  juksa:v => v.jukseMax, garn:v => (v.gearMax || {}).garn, stamper:v => (v.gearMax || {}).stamp, mannskap:v => v.crewMax, koyer:v => v.berths,
  bolgegul:v => (v.risk || [])[0], bolgerod:v => (v.risk || [])[1], vindgul:v => (v.risk || [])[2], vindrod:v => (v.risk || [])[3],
  teiner:v => (v.gearMax || {}).teine, kroker:v => v.autoHooks};
// (no price: what a boat costs at the yard is not VESSELS.price alone. An ocean vessel's is havPrice, with its permit and by the time, and
// an offer with a licence adds the licence's value, ui/phone/10-fartoy.js. The independent check of OV1 found the table 30 to 350 million
// short for the ocean vessels. A price gets a key when it is the yard's own number, OV3)
const HBF_STAA = ['line', 'garn', 'brf', 'teine'];
const HBF_KL = ['e', 'a', 'b', 'x'];   // (the grades a fish is paid for; V, the wreck, is not)
const HBF_KG = {u8:[0, 'Under 8 m', 'Under 8 m'], u10:[1, '8–9,99 m', '8–9.99 m'], o10:[2, '10–10,99 m', '10–10.99 m']};   // (lenGroup; the open group is under 11 m)
// the quota keys, for the game's year now (docs/planer/handbok-oppslagsverk.md «Tall som skifter med året»): without a game clock (S),
// as in a build in Node, they are undefined
function hbKvote(p){
  // (what does not follow the year first: the compensation and the bycatch without access are rules, not quotas)
  if (p.length === 2 && p[1] === 'vederlag') return Math.round(100 * CONF_PAY);
  if (p.length === 3 && p[1] === 'vilje' && p[2] === 'pst') return Math.round(100 * TI.share);
  if (p.length === 3 && p[1] === 'ledig' && p[2] === 'aar') return KM.freeY;
  if (p.length === 3 && p[1] === 'bifangst') return p[2] === 'pst' ? Math.round(100 * BYCATCH.share) : p[2] === 'kg' ? BYCATCH.cod : undefined;
  if (typeof S === 'undefined' || !S || !isFinite(S.t)) return undefined;
  const y = yearH(S.t / 60), O = yearQuota(y).open;
  if (p.length === 2) return p[1] === 'aar' ? {no:String(y), en:String(y)} : p[1] === 'kyst' ? O.kyst : p[1] === 'alder' ? O.alder : undefined;
  if (p.length === 3 && Object.prototype.hasOwnProperty.call(HBF_KG, p[1])){ const g = HBF_KG[p[1]];
    return p[2] === 'maks' ? O.max[g[0]] : p[2] === 'garantert' ? O.guar[g[0]] : p[2] === 'lengde' ? {no:g[1], en:g[2]} : undefined; }
  return undefined;
}
// (OV3) what needs the game's state (S): the offers with a licence by the game's year now, and the yard's and the bank's shares as their
// own functions reckon them (a bare hull, a price without a trade-in), so a share tuned there is the page's too. Undefined without S
const hbS = () => typeof S !== 'undefined' && S && isFinite(S.t);
function hbHjemmel(p){
  if (p.length !== 3 || !hbS()) return undefined;
  const O = LIC_OFFERS.find(o => (o.k || o.id) === p[1]); if (!O) return undefined;
  if (p[2] === 'navn') return {no:O.no, en:O.en};
  if (p[2] === 'torsk') return Math.round(licQ(O).torsk / 100) / 10;
  if (p[2] === 'pris') return VESSELS[O.ves].price + licValue(O);
  return undefined;
}
function hbHandel(p){
  if (p.length !== 3 || p[2] !== 'pst' && !(p[1] === 'egenkapital' && p[2] === 'fond')) return undefined;
  if (p[1] === 'hurtigsalg') return Math.round(100 * MB.quick);
  if (p[1] === 'provisjon') return Math.round(100 * MB.comm);
  if (p[1] === 'fond') return Math.round(100 * INN);
  if (!hbS()) return undefined;
  const hull = lic => ({id:'\u0000hb', boat:{type:'sjark'}, equip:{}, lic:lic || null});
  if (p[1] === 'innbytte') return Math.round(100 * vesselValue(hull()) / VESSELS.sjark.price);
  if (p[1] === 'hjemmel'){ const l = {id:'h9'}, v = licValue(l); return v > 0 ? Math.round(100 * (vesselValue(hull(l)) - vesselValue(hull())) / v) : undefined; }
  if (p[1] === 'egenkapital' && Array.isArray(S.fleet)){ const pr = 1e6, x = deal(pr, 0, p[2] === 'fond'); return Math.round(100 * x.eqNeed / pr); }
  return undefined;
}
// (OV6) the places of a kind along the coast: the fish plants a coastal boat lands at (an ocean fleet's own, havOnly, are not), the tackle
// shops, the yards (Finnsnes is both), the rorbuer, and the father's naust. What a kind has is what every place of it has (portServices)
const HBF_HAVN = {
  mottak:() => PORTS.filter(p => p.mottak && !p.havOnly), butikk:() => PORTS.filter(p => /butikk/.test(p.sted || '')),
  verft:() => PORTS.filter(p => /verft/.test(p.sted || '')), smaaverft:() => PORTS.filter(p => p.stor === false), storverft:() => PORTS.filter(p => /verft/.test(p.sted || '') && p.stor !== false), rorbu:() => RORBUER, naust:() => PORTS.filter(p => p.id === HOME0)};
const HBF_JA = {no:'Ja', en:'Yes'};
function hbHavn(p){
  if (p.length !== 3 || !Object.prototype.hasOwnProperty.call(HBF_HAVN, p[1])) return undefined;
  const P = HBF_HAVN[p[1]](), alle = f => P.length > 0 && P.every(f) ? HBF_JA : 0;
  const sv = x => x.rorbu || x.id === HOME0 ? {} : {mottak:!!x.mottak && !x.havOnly, butikk:/butikk/.test(x.sted || ''), verft:/verft/.test(x.sted || '')};
  switch (p[2]){
    case 'navn': return {mottak:{no:'Fiskemottak', en:'Fish plant'}, butikk:{no:'Utstyrsbutikk', en:'Tackle shop'}, verft:{no:'Verft', en:'Yard'}, smaaverft:{no:'Småbåtverft', en:'Small yard'}, storverft:{no:'Storbåtverft', en:'Big yard'}, rorbu:{no:'Rorbu', en:'Rorbu (fishermen\'s cabin)'}, naust:{no:'Fars naust', en:'Father\'s boathouse'}}[p[1]];
    case 'antall': return P.length;
    case 'maks': return p[1] === 'smaaverft' ? YARD_SMALL : undefined;   // (steg 326: the longest boat a small yard takes, m)
    case 'lever': return alle(x => sv(x).mottak);
    case 'isagn': return alle(x => sv(x).mottak && !!x.ice);
    case 'diesel': return alle(x => { const v = sv(x); return !!x.fuel && (v.mottak || v.verft); });
    case 'utstyr': return alle(x => sv(x).butikk);
    case 'baater': return alle(x => sv(x).verft);
    case 'hvile': return alle(x => !!x.rorbu || x.id === HOME0);
  }
  return undefined;
}
const hbPst = v => Math.round(10000 * v) / 100;
function hbOV6(p){
  const k = p.join('.');
  if (p[0] === 'plan'){
    if (p.length === 3 && p[1] === 'staa' && ['line', 'garn', 'teine'].includes(p[2])) return DRP2.soakDef[p[2]];
    return {'plan.dag.timer':DRP2.dayMax, 'plan.felt':DRP3.fieldsMax, 'plan.juksplasser':DRP3.jigPlaces, 'plan.sjo.pst':Math.round(100 * SEA_SAFE), 'plan.sjo.maks':P3_SEAMAX, 'plan.dogn.folk':DRP2.watchN}[k];
  }
  if (p[0] === 'kniv' && p.length === 3 && /^[12]$/.test(p[1])){ const T = EQUIP.kniv.tiers[+p[1]]; return p[2] === 'sloy' ? Math.round(100 * T.gut) : p[2] === 'feil' ? Math.round(100 * T.slip) : undefined; }
  if (p[0] === 'hott' && p.length === 3 && /^[12]$/.test(p[1])){ const T = EQUIP.hott.tiers[+p[1]]; return p[2] === 'ripe' ? Math.round(100 * T.rail) : p[2] === 'line' ? Math.round(100 * T.haul) : undefined; }
  if (p[0] === 'propell' && p.length === 3 && /^[1-9]$/.test(p[1]) && PROPUP[+p[1] - 1]){ const P = PROPUP[+p[1] - 1], f = {plan:'pl', dep:'dp', diesel:'fuel', fart:'acc'}[p[2]]; return f ? Math.round(100 * P[f]) : undefined; }
  if (p[0] === 'juksa' && p.length === 3 && p[1] === 'passer' && /^[1-9]$/.test(p[2])){ const T = EQUIP.jukseLv.tiers[+p[2] - 1]; return T ? T.tend : undefined; }
  if (p[0] === 'trekk' && p.length === 2 && Object.prototype.hasOwnProperty.call(TREKK, p[1])) return hbPst(TREKK[p[1]]);
  if (p[0] === 'redning' && p.length === 2) return {slep:PRICE.tow, mayday:PRICE.rescue, medlem:PRICE.member}[p[1]];
  if (p[0] === 'havn') return hbHavn(p);
  if (p[0] === 'garn' && p.length === 3 && /^[0-9]$/.test(p[1]) && NETOPT[+p[1]]){ const [ty, m] = NETOPT[+p[1]]; return p[2] === 'navn' ? {no:NETTY[ty].no, en:NETTY[ty].en} : p[2] === 'maske' ? m : undefined; }
  return {'energi.sjo':Math.round(600 * ENERGY.sea) / 10, 'energi.koye':Math.round(600 * ENERGY.quay) / 10, 'energi.lav':ENERGY.warn, 'energi.treg.pst':Math.round(100 * (1 - ENERGY.slow)),
    'energi.sovn.timer':ENERGY.sleep / 60, 'energi.vaakne':ENERGY.wake, 'rorbu.kr':RORBU.kr, 'rorbu.timer':Math.round(100 / (RORBU.rate * 60)),
    'flytt.bil.km':CMOVE.car, 'flytt.bil.krkm':CMOVE.kmKr, 'flytt.fly.kr':CMOVE.airKr, 'bestmann.lav':LOTT.mate[0][1], 'bestmann.hoy':LOTT.mate[1][1], 'bestmann.lengde':LOTT.mate[0][0],
    'redskap.garn.hand':GEAR.garn.hand, 'haler.garn.lengde':EQUIP.garnhaler.fit.minLen, 'juksa.maskin':JIG.machine / JIG.hand,
    'verft.timer':YARD_H, 'verft.min':Math.round(YARD_H * 60 / GAME_RATE), 'service.tid.pst':Math.round(100 * CARE.shopTime), 'service.tilbake.pst':Math.round(100 * CARE.sellF),
    'mva.pst':hbPst(MVA.rate), 'mva.grense':MVA.limit, 'skatt.fisker.pst':Math.round(100 * TAX.fisk.share), 'skatt.fisker.maks':TAX.fisk.max,
    'mat.maaltider':MEAL.at.length, 'bank.auto.pst':Math.round(100 * BANK.autoMax), 'bank.leveringer':BANK.notes, 'struktur.kutt.pst':Math.round(100 * STRUCT.cut), 'struktur.aar':STRUCT.years, 'skatt.fisker.dager':TAX.fisk.days, 'skatt.as.pst':Math.round(100 * TAX.as.rate)}[k];
}
// the value of a key: a number, a {no, en} text, or undefined when there is no such thing
function hbFakta(key){
  const p = String(key).split('.');
  if (p[0] === 'baat' && p.length === 3){ const v = Object.prototype.hasOwnProperty.call(VESSELS, p[1]) ? VESSELS[p[1]] : null, f = Object.prototype.hasOwnProperty.call(HBF_BAAT, p[2]) ? HBF_BAAT[p[2]] : null; return v && f ? f(v) : undefined; }
  if (p[0] === 'sno' && p.length === 2){
    const f = {lenke:SNOC.lenke, agn:SNOC.lenke * potBaitKg('sno'), maks:SNOC.max, dogn:SNOC.tendH / 24,
      min:SNOC.minCW / 10, grunn:SNOC.d[1], dyp:SNOC.d[2], blot:Math.round(SNOC.softMax * 100)};
    return Object.prototype.hasOwnProperty.call(f, p[1]) ? f[p[1]] : undefined;
  }
  if (key === 'leppe.lenke') return LEP_LENKE;
  if (p[0] === 'staa'){
    if (p.length === 2 && p[1] === 'spis') return SOAK.eatH[0];
    if (!HBF_STAA.includes(p[1])) return undefined;
    if (p.length === 3 && p[2] === 'best') return soakBest(p[1]).h;
    if (p.length === 3 && p[1] === 'teine' && p[2] === 'dor') return SOAK.pot.die[0][0];
    if (p.length === 4 && p[2] === 'pst' && /^[1-9][0-9]?$/.test(p[3])) return Math.round(100 * soakCurve(p[1], +p[3]).kg / soakBest(p[1]).kg);
    return undefined;
  }
  if (p[0] === 'is' && p.length === 2 && p[1] === 'perkg') return ICE_PER_KG;
  if (p[0] === 'sloy' && p.length === 3 && p[2] === 'pst' && ['torsk', 'hyse', 'sei'].includes(p[1])) return Math.round(100 / SPECIES[p[1]].uh);
  if (p[0] === 'kval' && p.length === 3 && HBF_KL.includes(p[1])){ const i = HBF_KL.indexOf(p[1]);
    return p[2] === 'pst' ? Math.round(100 * GM[p[1].toUpperCase()]) : p[2] === 'dogn' ? KEEP.d[i + 1] : undefined; }
  if (p[0] === 'kvote') return hbKvote(p);
  if (p[0] === 'min' && p.length === 3 && Object.prototype.hasOwnProperty.call(MIN47, p[1])){ const M = MIN47[p[1]];
    if (p[2] === 'navn') return {no:SPECIES[p[1]].no, en:SPECIES[p[1]].en};
    return ['n', 's', 'n4', 'i12', 'kg'].includes(p[2]) && M[p[2]] != null ? M[p[2]] : undefined; }
  if (p[0] === 'hjemmel') return hbHjemmel(p);
  if (p[0] === 'handel') return hbHandel(p);
  if (p[0] === 'redskap' && p.length === 3 && p[1] === 'garn' && p[2] === 'folk') return GEAR.garn.crewMin;
  if (p[0] === 'line' && p.length === 3 && ['hyse', 'bank', 'auto'].includes(p[1])) return p[2] === 'kroker' ? LINE_KINDS[p[1]].hooks : p[2] === 'agn' ? LINE_KINDS[p[1]].baitKg : undefined;
  if (p[0] === 'egn' && p.length === 2 && p[1] === 'kroktime') return GPRICE.egnRate;
  if (p[0] === 'lott' && p.length === 3 && p[1] === 'laerling' && /^[1-3]$/.test(p[2])) return Math.round(100 * LOTT.appr[+p[2] - 1] / LOTT.hand);
  if (p[0] === 'bladb' && p.length === 2) return p[1] === 'dager' ? BLADB.days : p[1] === 'kr' ? BLADB.kr : undefined;
  if (['plan', 'kniv', 'hott', 'propell', 'juksa', 'trekk', 'redning', 'havn', 'garn', 'struktur', 'mat', 'bank', 'energi', 'rorbu', 'flytt', 'bestmann', 'haler', 'verft', 'service', 'mva', 'skatt'].includes(p[0]) || (p[0] === 'redskap' && p[2] === 'hand')) return hbOV6(p);
  if (p[0] === 'tid' && p.length === 2) return p[1] === 'rate' ? GAME_RATE : p[1] === 'spilltime' ? 60 / GAME_RATE : p[1] === 'spilldogn' ? 24 / GAME_RATE : undefined;
  return undefined;
}
// a value as the page shows it: thousands apart and at most two decimals, the Norwegian way or the English; a text in its language
function hbVis(v, lang){
  if (v && typeof v === 'object') return String(v[lang === 'en' ? 'en' : 'no']);
  if (typeof v !== 'number' || !isFinite(v)) return typeof v === 'string' ? v : '';
  const r = Math.round(v * 100) / 100, [h, d] = Math.abs(r).toFixed(2).replace(/\.?0+$/, '').split('.');
  const tus = h.replace(/\B(?=(\d{3})+$)/g, lang === 'en' ? ',' : '\u00a0');
  return (r < 0 ? '\u2212' : '') + tus + (d ? (lang === 'en' ? '.' : ',') + d : '');
}
// (a key always has a dot; [[some-page]] without one is a link to another page, ui/07d-oppslag.js and tools/handbok/sider.mjs LENKE, OV2)
const HBF_MERKE = /\[\[([a-z0-9]+(?:\.[a-z0-9]+)+)\]\]/g;
// the keys a text asks for
function hbMerker(s){ return [...String(s).matchAll(HBF_MERKE)].map(m => m[1]); }
// a text with its marks filled in (a key that is not known leaves «?», and the unit test has said so before it gets here)
function hbTekst(s, lang){ return String(s).replace(HBF_MERKE, (m, k) => { const v = hbFakta(k); return v === undefined ? '?' : hbVis(v, lang); }); }
// the tables: {hode:[…], rader:[[…], …]} in the language asked for, or null. «–» where a boat has no such thing
const HBF_TAB = {
  // the boats that can be bought side by side, in the order of VESSELS (the order they are met in the game); one the yard still
  // has as «kommer» (lock) is not in it
  baater:{kol:[['Båt', 'Boat', 'navn'], ['Lasterom, kg', 'Hold, kg', 'last'], ['Marsjfart, knop', 'Cruising, knots', 'marsjfart'], ['Juksamaskiner', 'Jigging reels', 'juksa'], ['Garn', 'Nets', 'garn'],
    ['Stamper line', 'Tubs of line', 'stamper'], ['Mannskap', 'Crew', 'mannskap']], rader:() => Object.keys(VESSELS).filter(id => !VESSELS[id].lock).map(id => 'baat.' + id)},
  // (OV2b) the colours of the Weather app's forecast for each boat that can be bought (riskLevel)
  bolger:{kol:[['Båt', 'Boat', 'navn'], ['Bølger gul, m', 'Waves yellow, m', 'bolgegul'], ['Bølger rød, m', 'Waves red, m', 'bolgerod'], ['Vind gul, m/s', 'Wind yellow, m/s', 'vindgul'], ['Vind rød, m/s', 'Wind red, m/s', 'vindrod']],
    rader:() => Object.keys(VESSELS).filter(id => !VESSELS[id].lock).map(id => 'baat.' + id)},
  // the open group's cod quota for the game's year, by vessel length
  kvote:{kol:[['Båtlengde', 'Vessel length', 'lengde'], ['Taket ved årets start, tonn', 'Maximum at the start of the year, tonnes', 'maks'], ['Garantert, tonn', 'Guaranteed, tonnes', 'garantert']], rader:() => Object.keys(HBF_KG).map(g => 'kvote.' + g)},
  // (OV3) the offers with a licence at the yard (the tab «Med kvoterett»): the cod quota for the game's year and the yard's price now
  hjemler:{kol:[['Båt med hjemmel', 'Boat with a quota right', 'navn'], ['Torsk i år, tonn', 'Cod this year, tonnes', 'torsk'], ['Pris på verftet, kr', 'Price at the yard, kr', 'pris']],
    rader:() => LIC_OFFERS.map(o => 'hjemmel.' + (o.k || o.id))},
  // (OV6) the places along the coast and what each kind of them has (PORTS, RORBUER; portServices)
  havner:{kol:[['Sted', 'Place', 'navn'], ['Langs kysten', 'Along the coast', 'antall'], ['Lever fisk', 'Land fish', 'lever'], ['Is og agn', 'Ice and bait', 'isagn'], ['Drivstoff', 'Fuel', 'diesel'],
    ['Redskap og utstyr', 'Gear and equipment', 'utstyr'], ['Båter og verksted', 'Boats and repairs', 'baater'], ['Hvile i land', 'Rest ashore', 'hvile']], rader:() => Object.keys(HBF_HAVN).filter(k => k !== 'verft').map(k => 'havn.' + k)},
  // (OV6) the nets the shop sells and their mesh (NETOPT)
  garn:{kol:[['Garn', 'Net', 'navn'], ['Maskevidde, mm', 'Mesh, mm', 'maske']], rader:() => NETOPT.map((x, i) => 'garn.' + i)},
  // the minimum sizes (§ 47) north and south of 62° N
  minstemaal:{kol:[['Art', 'Species', 'navn'], ['Nord for 62° N, cm', 'North of 62° N, cm', 'n'], ['Sør for 62° N, cm', 'South of 62° N, cm', 's']], rader:() => Object.keys(MIN47).map(sp => 'min.' + sp)}
};
function hbTabell(key, lang){
  const T = Object.prototype.hasOwnProperty.call(HBF_TAB, key) ? HBF_TAB[key] : null; if (!T) return null;
  return {hode:T.kol.map(c => c[lang === 'en' ? 1 : 0]), rader:T.rader().map(r => T.kol.map(c => { const v = hbFakta(r + '.' + c[2]); return v === undefined || v === null || v === 0 ? '–' : hbVis(v, lang); }))};
}
// ===== the coast goes in (01-world.js, at the top): last in the core, so every block in onCoast above is there, and before anything in src/js/ui/ =====
coastStart(COAST_PACK, FRAME_PACK);
