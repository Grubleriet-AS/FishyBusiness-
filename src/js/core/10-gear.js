// ===== passive gear: nets, line and pots that stand in the sea while the boat is away =====
// Rules: cod nets north of 62° N have at least 156 mm mesh (maskeviddeforskriften); inside the fjord line at most 80 cod nets and 5,000
// hooks, and no vessel of 15 m or more (høstingsforskriften kap. VI); nets and line for halibut and monkfish are tended at least every
// 4th day, and each vessel hauls only its own pots (kap. V); lost gear must be reported (Fiskeridirektoratet, "Meld tapt redskap"); king
// crab west of 26° E has no minimum size and all of it is landed (J-138-2026 § 5). A tub (stamp) holds about 300 hooks of bank line or 600 of haddock line (a tub holds 200–600, Fiskeridirektoratet's Redskapshefte); hand line stands
// 3–4 hours and other line overnight (Store norske leksikon, "line"). Catch rates, times, wear and prices are start values for play-testing.
// Gear aboard each vessel is S.pgear (a VKEY); gear in the sea is S.sets for the whole company, so the map and 3D can draw every buoy.
const GEAR = {
  garn:{no:'Garn', en:'Nets', u:['garn', 'garn', 'net', 'nets'], km:0.028, set:0.8, haul:4, hand:2.5, crewMin:2, haulers:['garnhaler'], q:0.07, cap:150, skrei:1.3,   /* (cap 80 → 150 kg a net and the skrei factor 05.11.2026: ERS 2024-2026, cod nets 15-21 m, March median 72 kg of cod a net, p75 107, p90 191; redskap.md, Kalibrering) */ skill:'garn'},
  line:{no:'Line', en:'Line', u:['stamp', 'stamper', 'tub', 'tubs'], kmHook:0.0015, set:5, haul:12.5 / 700, hand:2.0, crewMin:1, haulers:['linehaler'], q:0.09, skill:'line'},   // (q 0.045 → 0.09 and haul 25 / 700 → 12.5 / 700, 19.12.2026, issue #870, Jonas «100%»: at the best place within 20 km of five harbours the line gave 10-35 % of the jig's kroner an hour of work, the nets 60-120 %; the jig was doubled for play 04.10.2026 and the line had stayed at the landing notes' level; docs/planer/line-og-15-meteren.md V1 A. Before:) (q 0.032 → 0.045 05.11.2026, K2 in spilltest 3: ERS 2024–2026 gives a median of 185 kg haddock per 1000 hooks, 111 kg a 600-hook tub; redskap.md, Kalibrering)
  teine:{no:'Teiner', en:'Pots', u:['teine', 'teiner', 'pot', 'pots'], km:0.025, set:0.9, haul:1.2, hand:2.5, crewMin:1, haulers:['teinehaler'], q:0.12, skill:'teiner'}
};
const LINE_KINDS = {hyse:{no:'Hyseline', en:'Haddock line', hooks:600, price:2100, egn:500, baitKg:5}, bank:{no:'Bankline', en:'Bank line', hooks:300, price:1700, egn:300, baitKg:3},
  // the autoline (H2a of docs/planer/havsteget-h2-autoline.md, 05.11.2026): an ocean longliner's line on magazines below deck, baited by
  // the baiting machine as it runs out over the stern, so a lenke is always ready and the bait comes from the freezer at the setting.
  // A lenke here is 5,000 hooks (8 lenker give the vessel's autoHooks of 40,000 a day; ocean autoliners set 30-50,000 a day, HI report
  // 2024-11 and SNL); 1.3 m between the hooks (1.2-1.4 m, National Fisherman on the E-Line), so 6.5 km. Set at 8 knots, about 3 hooks a
  // second (Mustad's catalogue 2023: 3-4); hauled at about 2,500 hooks an hour (the hauler takes up to 60 m of line a minute, Mustad). Bait
  // about 17 g a hook (worked out from 4-6,000 t of squid and saury a year for some 30 autoliners, HI report 24-2013). The line comes
  // with the vessel (no price); the hooks wear as on the coast line. auto: no tubs, no baiting shed
  auto:{no:'Autoline', en:'Autoline', hooks:5000, price:0, egn:0, baitKg:85, auto:true, kmHook:0.0013, setH:1 / (3 * 3600), haulH:1 / 2500}};
// the autoline aboard (S.pgear.lines.auto), made from the vessel's autoHooks the first time it is asked for; null on a boat without one
function autoL(pg){
  pg = pg || S.pgear; if (!pg) return null; const hk = (BOAT && BOAT.autoHooks) || 0;
  if (!hk) return pg.lines.auto && pg.lines.auto.n ? pg.lines.auto : null;
  // the vessel comes with her line on the magazines and a marker set (pole buoys, anchors) for each lenke, heavy anchors for the deep edge
  if (!pg.lines.auto){ const n = Math.round(hk / LINE_KINDS.auto.hooks); pg.lines.auto = {n, baited:n, bt:{}, cond:1, max:1, bent:0, miss:0, sharp:0}; pg.kits.n += n; pg.kits.heavy += n; }
  const L = pg.lines.auto; L.baited = L.n; return L;
}
// what a lenke of autoline costs to replace (5,000 hooks with snoods and the mainline; an estimate, no price list read): for a lost lenke and
// the tackle shop's new ones
const AUTOLENKE_KR = 75000;
// the lenker the magazines hold (the vessel's autoHooks), and the room left for new ones after what is aboard and in the sea
const autoMax = () => Math.round(((BOAT && BOAT.autoHooks) || 0) / LINE_KINDS.auto.hooks);
function autoRoom(){ const L = autoL(); return L ? Math.max(0, autoMax() - L.n - mySets().filter(x => x.kind === 'line' && isAuto(x.lk)).reduce((a, x) => a + x.n, 0)) : 0; }
const isAuto = lk => !!(LINE_KINDS[lk] && LINE_KINDS[lk].auto);
const lineKm = (lk, hooks) => hooks * (LINE_KINDS[lk] && LINE_KINDS[lk].kmHook || GEAR.line.kmHook);
// king crab pots (a frame of steel and netting, 1.5-2 m across; the prices are estimates): cap is the crabs a pot holds
// one pot only (Jonas 08.10.2026): the big king crab pot, 1.55 x 1.45 x 1.07 m. The key stays 'big' so saves carry over; old small pots become big ones (potsFix)
// The conical snow crab pot (H3a of docs/planer/havsteget-h3-snokrabbe.md, 06.11.2026): steel frame and netting, the entrance on top and
// emptied through the bottom, about 135 mm mesh (HI 2023-51; 130-140 mm in most of the fleet, HI 2026-55); 130 cm across the bottom,
// 70 cm at the top and 60 cm high (Olsen et al. 2019, PLOS ONE e0219858, a search snippet), 14.5 kg (a maker's standard pot, a snippet).
// The escape opening of høstingsforskriften § 29 and vedlegg 3f (at least 20 cm across, laced with cotton twine of at most 5 mm, its lower
// edge 10-40 cm over the bottom frame: it opens when a lost pot stands, no vent for small crab) and the vessel's registration mark (§ 66)
// come with every pot (hole, mark). bait: kg of squid (akkar) a pot; set and haul: minutes a pot at the machine's pace, set at about 6 knots
// with 25 m between (8 s; not found), hauled through the portal at about 50 s (the most efficient vessels tend 9 000 pots in under 5 days,
// Fiskebåt 2023: 48 s round the clock; 1 000-2 000 a day elsewhere). The price is an assumption (no Norwegian price found; Asian makers
// list 20-50 US dollars a pot). Only a vessel with a snow crab permit may buy them (buyGate)
// The coastal fleet's king crab pot (big) is conical too since OB16 (Jonas 09.11.2026, with a picture: «Denne typen teiner er mer
// plass-vennelig på alle typer båter»; the square one of 1.4 m is out of the game): a pot for sale in his picture, «145x80x70 cm, 45 kg»
// (the bottom ring 1.45 m across, the top 0.80 m, 0.70 m high), nested in stacks on the models' places (tools/boats/potplaces.json)
const POTS = {big:{no:'Krabbeteiner', en:'Crab pots', one:['krabbeteine', 'crab pot'], price:2200, cap:40, f:1.4, big:true, cone:true, kg:45, dim:[1.45, 0.8, 0.7]},
  sno:{no:'Snøkrabbeteiner', en:'Snow crab pots', one:['snøkrabbeteine', 'snow crab pot'], price:1500, cap:150, f:1, sno:true, cone:true, mesh:135, kg:14.5, dim:[1.3, 0.7, 0.6], hole:true, mark:true, bait:0.5, set:8 / 60, haul:50 / 60},
  // (S5, steg 193, Jonas 03.12.2026: «Egen leppefiskteine») the small wrasse pot: the fishery is worked with 100-400 of them from small
  // boats (J-246-2025 § 16; sak 19/2025: 353 vessels in the closed group), hauled by hand. § 19: escape openings of at least 12 × 70 mm,
  // § 20: an entrance no 70 mm cylinder passes. (23.12.2026, Jonas with three pictures of a pot for sale) the pot on the pictures: about
  // 80 × 40 × 28 cm, 4.7 kg, 650 kr with VAT, 520 without (the game's prices are without). bait: kg of crushed crab or shrimp in the bait
  // bag, the game's (no amount found). The room for fish (cap, pieces a pot) and the minutes a pot to set and to haul by hand are the game's
  lep:{no:'Leppefiskteiner', en:'Wrasse pots', one:['leppefiskteine', 'wrasse pot'], price:520, cap:60, f:1, lep:true, kg:4.7, dim:[0.8, 0.4, 0.28], agn:0.1, set:0.25, haul:1.2, km:0.008}};
// (S5; 23.12.2026) a string of wrasse pots 8 m apart (km), 20 to a string, or 10. Vestlandet: 7-23 pots on a string, 5-10 m between them, on
// 1-7 m of water; the south coast: single pots or short strings from small open boats (Halvorsen et al. 2017, ICES J. Mar. Sci. 74:660;
// 820 pots on 43 strings in Guidos et al. 2025, ICES J. Mar. Sci., fsaf219; HI-rapport 2023-59). A string set before that date may have 50
const LEP_LENKE = 20;
// what the wrasse pots are baited with, the best first: crushed crab or shrimp (HI-rapporter 2020-3 and 2024-31). They also fish without
// bait, as a hiding place, but less (LEP_NB, the game's number)
const LEP_AGN = ['krabbe', 'reke'], LEP_NB = 0.6;
function lepBait(n, want, pg = S.pgear){ const B = baitOf(pg), kg = n * POTS.lep.agn, ok = k => LEP_AGN.includes(k) && (B[k] || 0) >= kg - 1e-9; return ok(want) ? want : LEP_AGN.find(ok) || null; }
// the strings of wrasse pots the boat can set now, for the «Sett ut» sheet: a whole string, and half of one when there are pots for it, with
// each bait she has enough of (the best first), or without when she has none
function lepChoices(pg = S.pgear){
  const nl = lepAboard(pg), out = []; if (!nl) return out;
  for (const n of [Math.min(nl, LEP_LENKE), ...(nl > LEP_LENKE / 2 ? [LEP_LENKE / 2] : [])]){ const B = LEP_AGN.filter(k => lepBait(n, k, pg) === k), pl = [n === 1 ? 'leppefiskteine' : 'leppefiskteiner', n === 1 ? 'wrasse pot' : 'wrasse pots'];
    for (const k of B.length ? B : [null]) out.push({kind:'teine', spec:{pot:'lep', n, bait:k}, n, bait:k, lep:true, lbl:[n + ' ' + pl[0] + ' · ' + (k ? BAITS[k].no.toLowerCase() : 'uten agn'), n + ' ' + pl[1] + ' · ' + (k ? BAITS[k].en.toLowerCase() : 'no bait')]}); }
  return out; }
// the bait goes with the pots that went over the side, so a set stopped halfway has used only theirs (finishSet)
function lepBaitUse(s){
  const k = s.bait, kg = s.n * POTS.lep.agn;
  if (k){ const B = baitOf(S.pgear), T = tripOf(S.boat); B[k] = Math.max(0, (B[k] || 0) - kg); T.baitKr = (T.baitKr || 0) + kg * BAITS[k].kr; }
  else if (s.nb) log('Leppefiskteinene gikk ut uten agn. De fisker mer med krabbe eller reke i agnposen, og agn kjøper du på fiskemottaket.', 'The wrasse pots went out without bait. They fish more with crab or shrimp in the bait bag, and you buy bait at the fish plant.');
}
// the share of the wrasse that comes up alive by the depth: they are taken on less than 10 m, and the swim bladder is hurt from deeper water
// (HI-rapport 2020-3: 4.5 m in the mean, under 1 % of the pots deeper than 10 m). The slope down to 0.3 at 20 m is the game's
const lepUp = d => d > 10 ? Math.max(0.3, 1 - 0.07 * (d - 10)) : 1;
// (a string set since 23.12.2026 has bait or nb, without; it takes LPQ.now of what one from before does)
const lepPart = s => s.bait || s.nb ? LPQ.now : 1;
// the pot a vessel uses (VESSELS pot: the snow crab vessel's conical one), its kind of pot, and the bait a pot takes
const potK = () => (BOAT && BOAT.pot) || 'big', potOf = () => POTS[potK()], potBaitKg = k => k === 'lep' ? 0 : (POTS[k] && POTS[k].bait) || GPRICE.potBait;   // (the wrasse pots have their own, lepBait)
const potsAboard = pg => ((pg || S.pgear).pots || {})[potK()] || 0;
// (S5) the wrasse pots beside the vessel's own pots: those aboard, those in the sea, and the room she has for them: ten a metre of her
// length, or ten in the place of each crab pot she has room for when that is more (a crab pot is 1.45 m and 45 kg, a wrasse pot 0.8 m and
// 4.7 kg; the game's), so a small boat works about the hundred pots a landing the calibration counts; never more than § 16's 400, and
// none on the vessels over 22 m. lepDeck: how many of them she has room for on deck at a time (23.12.2026): stacks four high under 8 m and
// five over, a stack for each 5 m² of her length by her beam (three on the smallest), as many as stand clear of the people's places on the boat models' decks
// (potSpots, vessel3d.js), and never more than the deck carries: 12 on the open boats, 30-50 on the sjarks, 100 on the 15 m and 150 on
// the 21 m boat. No source says how many are usual. It stops buying, never hauling
const isLepSet = s => s.kind === 'teine' && s.pot === 'lep';
const lepAboard = pg => ((pg || S.pgear || {}).pots || {}).lep || 0;
const lepInSea = (sets = mySets()) => sets.filter(isLepSet).reduce((a, s) => a + (s.n || 0), 0);
function lepCap(type = S.boat && S.boat.type){ const V = VESSELS[type]; if (!V || V.cls === 'hav' || V.len > 22) return 0; const t = (V.gearMax || {}).teine || 0;   // (not the ocean vessels nor the coastal seiner)
  return Math.min(LEP.n[1], Math.max(t * 10, V.len >= 5.5 ? Math.round(V.len * 10) : 0)); }
const lepStacks = V => V.len < 9 ? 3 : Math.round(V.len * V.beam * 0.2);
const lepHigh = V => V.len < 8 ? 4 : 5;
const lepDeck = (type = S.boat && S.boat.type) => { const V = VESSELS[type]; return V ? Math.min(lepCap(type), lepStacks(V) * lepHigh(V), Math.floor((V.deckCargo || 0) / POTS.lep.kg)) : 0; };
const lepRoom = () => Math.max(0, Math.min(lepCap() - lepInSea(), lepDeck()) - lepAboard());
// the species a pot is set for: the snow crab in the conical pot, the king crab in the others (the rules ask, rulesAt sp), and the
// Norway lobster in the crab pots set for it (kr: the set's own rig; without it the last one chosen, S.pgear.potRig, S6, and only where
// the lobster is, krepsHere at p or the boat: elsewhere the pots go out for crab, so the crab's rules hold there, the king crab's too)
// (S4, steg 191: and the lobster, rig 'hummer', only where it is and in its season, hummerHere and hummerOpen; s.hu)
const rigOk = (r, p) => { const q = p || (S.boat && S.boat.pos); return r === 'kreps' ? krepsHere(q) : r === 'hummer' ? hummerHere(q) && hummerOpen(q, S.t / 60) : false; };
const potRig = p => { const r = S.pgear && S.pgear.potRig; return (r === 'kreps' || r === 'hummer') && rigOk(r, p) ? r : null; };
const potRigKr = p => potRig(p) === 'kreps';
// a set's or a choice's rig where it goes out: 'kreps', 'hummer' or null (the crab pots); kr and hu as the set and the spec carry them
const specRig = (o, p) => o && o.hu && rigOk('hummer', p) ? 'hummer' : o && o.kr && rigOk('kreps', p) ? 'kreps' : null;
const potSp = (k, rig, p) => { if ((POTS[k || potK()] || {}).sno) return 'snokrabbe'; if (k === 'lep') return 'leppefisk'; const r = rig == null ? potRig(p) : rig === true ? 'kreps' : rig; return r === 'kreps' ? 'sjokreps' : r === 'hummer' ? 'hummer' : 'krabbe'; };
// «1 krabbeteine», «2 krabbeteiner» (spilltest 3, F6)
const potsN = n => { const P = potOf(); return n + ' ' + (n === 1 ? P.one[S.lang === 'no' ? 0 : 1] : P[S.lang].toLowerCase()); };
// three kinds of net (Jonas 08.10.2026; Fiskeridirektoratet's Redskapshefte 2.2): the bottom net for cod (the default), the floating net (flytegarn,
// fished higher in the water for saithe) and the Greenland halibut net (big mesh). A net string carries `ty` ('bunn' when missing).
// The 360 mm mesh and the selectivity are our estimates; the game's flytegarn takes the same mesh sizes as the cod net and ignores depth.
// (steg 192, 03.12.2026; Jonas: «Eget breiflabbgarn») the monkfish net: høstingsforskriften § 19 b, «Fiske etter breiflabb 360 mm»; it
// stands two to four days (§ 18: «minst hver fjerde dag», SOAK.brf) and may not be set north of 62° N from 20 December to 20 May (§ 39,
// brfClosed). The price is the game's
const NETTY = {bunn:{no:'Torskegarn', en:'Cod net', price:1500}, flyt:{no:'Flytegarn', en:'Floating net', price:1700}, kveite:{no:'Blåkveitegarn', en:'Greenland halibut net', price:2400}, breiflabb:{no:'Breiflabbgarn', en:'Monkfish net', price:2200}};
const NETOPT = [['bunn', 156], ['bunn', 180], ['bunn', 200], ['flyt', 156], ['flyt', 180], ['kveite', 360], ['breiflabb', 360]];
// § 39: «Det er forbudt å fiske breiflabb med garn nord for 62° N i tidsrommet fra og med 20. desember til og med 20. mai» (the day in
// Norwegian winter time, UTC+1; in May the line falls an hour before midnight in summer time)
function brfClosed(p, H){ if (!p || natLL(p).lat < 62) return false; const g = gDate(H + 1), m = g.getUTCMonth(), d = g.getUTCDate(); return m < 4 || (m === 4 && d <= 20) || (m === 11 && d >= 20); }
const netKey = (ty, mesh) => (ty && ty !== 'bunn' ? ty + ':' : '') + mesh;   // the shop's spec, and the key a string is joined by
const netTy = l => (l && l.ty) || 'bunn';
// one name for each kind of net everywhere: «torskegarn 180 mm» in the shop, the fan, the inventory and the log (spilltest 3, U9)
const netNo = l => NETTY[netTy(l)].no.toLowerCase() + ' ' + l.mesh + ' mm', netEn = l => NETTY[netTy(l)].en.replace(/^(?!Greenland)./, c => c.toLowerCase()) + ' ' + l.mesh + ' mm';
// with the count: «10 torskegarn 180 mm», «10 cod nets 180 mm»
const netN = (l, n) => [n + ' ' + netNo(l), n + ' ' + NETTY[netTy(l)].en.replace(/^(?!Greenland)./, c => c.toLowerCase()).replace(/net$/, n === 1 ? 'net' : 'nets') + ' ' + l.mesh + ' mm'];
const MESHES = [156, 180, 200];                                  // legal cod nets north of 62° N; bigger mesh, bigger fish
const GPRICE = {net:1500, kit:2500, heavy:1500, bait:18, potBait:0.6, bot:180, egnRate:560};   // kr, kg bait per pot, bøteri kr per net per 0.1, hooks baited per hour
// how well each gear takes each species, relative to the jig (1 for every fish); pots take crab and a little cod and tusk
// the autoline's take by species against the jig (H2a), between the bank line and the haddock line, and its catch per hook against the coast
// line's (AUTOQ), calibrated 05.11.2026 against the landing notes for line 28 m and over (fiske.json, 2024-2025: about 40,000 t a year on 21
// vessels, some 200 kg round weight per 1,000 hooks over the days at sea): one lenke of 5,000 hooks soaked 8 h on each of the NPC autoliners'
// 36 grounds (05d-hav.js) in each month, weighed by that ground's landings that month, takes 197 kg per 1,000 hooks, cod 36 %, haddock 20 %,
// tusk 20 %, ling 16 %, Greenland halibut 5 % (the notes: 36, 21, 21, 16, 5). Checked again by tests/autolinetest.py
// (AR1, steg 172, 30.11.2026: the species' own floors by depth moved the cod out of the deep and ling and tusk into it, and the mix on the
// same grounds went to cod 20, ling 27, tusk 25; the take was weighed again to the notes' mix: cod 1.22 -> 2.17, ling 1.15 -> 0.68,
// tusk 2.24 -> 1.90, haddock 1.39 -> 1.41, Greenland halibut 1.87 -> 1.73)
const AUTOSEL = {torsk:2.17, hyse:1.41, sei:0.03, lyr:0.05, lange:0.68, brosme:1.90, uer:0.18, kveite:0.36, blakveite:1.73}, AUTOQ = 9.6 * 0.032 / GEAR.line.q * 0.615;   // (against the coastal line's own q from 19.12.2026, issue #870: the coastal line doubled, and a lenke takes what it was calibrated to, 9.6 × 0.032 × 0.615 per 100 hooks; before, the 0.045 was written in here)   // (× 0.615 from 30.11.2026, Jonas «Kjør på»: held at the ocean plan's own six hours (DRP2.hav.soakDef), where the line's new curve gives 1.625 times as much (6.972 against 4.290), so a week on the plan lands what it did before ST1; at eight hours the lenke then gives 0.88 of before, about 178 kg per 1,000 hooks. First: (× 0.698 with ST1, 30.11.2026: the line's new curve gives 1.43 times as much at the autoline's eight hours, 2.352 × 3.19 against 5.236, and the lenke's catch stays as calibrated)
// (9.6 against the coastal line's q 0.032; the coastal line went to 0.045 the same day, K2 in spilltest 3, and the autoline's catch stays as calibrated)
// ---- how long the gear stands (the numbers were written into soakHour and haulUnit until FG1, 29.11.2026; named here so the
// Fiskeguide reads the same ones, ui/06f-fishguide.js: Jonas, «hvor lenge redskap må stå i sjøen») ----
// the take fades as the bait is eaten off the hooks and the net fills its meshes (tau, hours); from the first day the amphipods and the
// hagfish eat what hangs dead (eat a share an hour, coming in over eatH); a pot fishes up over its first hours (rise) and fades (tau),
// and after two days the crab starts to die in it (die: from that hour, that share an hour). fresh: how the fish comes up, a line's
// [top, points an hour of the fish's age, hours free, points an hour the line stood over a day], a net's [top, points an hour over a day]
// with (1 + warm × degrees over cold) points an hour of age, a pot's fish as it is
// (ST1, steg 175, 30.11.2026; Jonas: «Line og garn»): the line fishes out in a few hours and the nets in a night, where both took about a
// day. The line's tau 10 → 3: in a haddock trial off Vesterålen in 2025 (Fiskeridirektoratet's report) bait was left on 2-15 % of the
// hooks after 2.5-4.5 hours and the catch a hook was the same after 3-4 hours as after 11; the coastal line is set and hauled in the
// same trip (Fiskeridirektoratet's gear booklet). The nets' tau 30 → 14: «mange fartøy velger allerede kortere ståtid enn ett døgn»
// (the regulation meeting June 2025), at most 17 hours in the Lofoten commons (the Lofoten regulation 2026). k keeps what a day's soak
// gave: the most the gear holds now is what it held after 24 hours before (line 8.05 / 2.525, nets 15.77 / 10.74), so the calibrations
// against the landing notes stand (a tub and a net a day), and a shorter soak gives more than it did. One trial for the line: a
// direction, not a proof. What the amphipods and the hagfish eat (eat, eatH) has no source and is as it was
// (steg 192; Jonas: «Står i 2–4 døgn») brf, the monkfish net: it fishes on over days (tau 40 h) and less is eaten off it (0.01 an hour),
// so it holds the most after about two days; the anglerfish lives on in the meshes (HI: it lies still on the bottom), so its fish comes up
// slower: brf [top, points an hour the net stood over a day, the share of the cod net's points an hour of age]. The numbers are the
// game's (no trial was found); k only sets the scale, and SELQ['garn:breiflabb'] is calibrated on the landing notes (tests/garnkal.py)
const SOAK = {line:{tau:3, k:3.19, eat:0.07}, garn:{tau:14, k:1.467, eat:0.03}, brf:{tau:40, k:1, eat:0.01}, eatH:[20, 28], pot:{rise:6, tau:40, die:[[48, 0.02], [72, 0.05]]},
  fresh:{line:[100, 2.5, 5, 4], garn:[84, 3], brf:[90, 0.25, 0.12], warm:0.3, cold:3, pot:90, day:24, deep:300}};
// the water the net's fish hangs in: the sea's surface temperature, but deeper than SOAK.fresh.deep (the Greenland halibut's slope, 300 m
// and down) at most SOAK.fresh.cold, the cold bottom water there (the Greenland halibut in the Northeast Atlantic stands most where the
// bottom water is 0–4 °C, Bowering and Nedreaas' comparison of the populations; 3 °C is the warm end of it, so the change is cautious).
// Before, the surface's 4.6 °C in December and 11 °C in August aged the deep fish as fast as in a shallow net (Discord 12.12.2026:
// the first of 20 Greenland halibut nets was B before the last was up)
const soakWater = (s, H) => { if (s.kind !== 'garn') return 0; const t = seaTemp(H, setMid(s)); return s.depth > SOAK.fresh.deep ? Math.min(t, SOAK.fresh.cold) : t; };
// the soak curve a set follows: the monkfish net its own, else its kind's
const soakKind = s => s.kind === 'garn' && s.ty === 'breiflabb' ? 'brf' : s.kind;
const soakEat = (kind, a) => (kind === 'line' ? SOAK.line.eat : kind === 'brf' ? SOAK.brf.eat : SOAK.garn.eat) * sstep(SOAK.eatH[0], SOAK.eatH[1], a);
const soakPot = a => Math.min(1, a / SOAK.pot.rise) * Math.exp(-a / SOAK.pot.tau);
const soakDie = a => { let f = 0; for (const [h, v] of SOAK.pot.die) if (a > h) f = v; return f; };
// the freshness of fish that hung `age` hours in gear that stood `soak` hours, in water of `sst` degrees (the nets)
function soakFreshOf(kind, age, soak, sst){ const F = SOAK.fresh, over = Math.max(0, soak - F.day);
  return clamp(kind === 'line' ? F.line[0] - F.line[1] * Math.max(0, age - F.line[2]) - F.line[3] * over : kind === 'brf' ? F.brf[0] - F.brf[2] * (1 + F.warm * Math.max(0, sst - F.cold)) * age - F.brf[1] * over : kind === 'garn' ? F.garn[0] - (1 + F.warm * Math.max(0, sst - F.cold)) * age - F.garn[1] * over : F.pot, 5, 100); }
// what stands in the gear after `hours`, with a full sea and room in the gear (1 = an hour's take when it was set): {kg, age (the mean
// hours it has hung), dead (the crab dead in the pots)}; soakBest: the hour it holds the most, up to four days
function soakCurve(kind, hours){ let kg = 0, ts = 0, dead = 0;
  for (let a = 1; a <= hours; a++){ const r = kind === 'teine' ? soakPot(a) : SOAK[kind].k * Math.exp(-a / SOAK[kind].tau); kg += r; ts += r * a;
    if (kind === 'teine'){ const d = soakDie(a); dead += kg * d; kg *= 1 - d; ts *= 1 - d; } else { const e = soakEat(kind, a); kg *= 1 - e; ts *= 1 - e; } }
  return {kg, age:kg > 0 ? hours - ts / kg : 0, dead}; }
function soakBest(kind){ let b = {h:1, kg:0}; for (let h = 1; h <= 96; h++){ const v = soakCurve(kind, h).kg; if (v > b.kg) b = {h, kg:v}; } return b; }
const soakFresh = (kind, hours, sst) => soakFreshOf(kind, soakCurve(kind, hours).age, hours, sst);
const SELQ = {
  // (steg 192) breiflabb: the cod net takes a little of it (§ 44: 5 % of a net catch may be anglerfish in its closed season): 0.15
  // gives 30 cod nets for a day 2-30 kg of it off Ålesund and Bodø, about 1-2 % of their catch (the notes' winter in the north: 12-20 kg a
  // net landing; tests/garnkal.py --torsk), the Greenland halibut net, of the same mesh as the monkfish net, as much as that
  garn:{torsk:1.0, hyse:0.45, sei:0.7, lyr:0.6, lange:0.35, brosme:0.25, uer:0.3, kveite:0.35, blakveite:3.2, breiflabb:0.15},
  'garn:flyt':{sei:2.4, torsk:0.5, hyse:0.12, lyr:0.1, lange:0, brosme:0, uer:0.1, kveite:0, blakveite:0},
  'garn:kveite':{blakveite:5.5, kveite:3.5, lange:0.7, brosme:0.4, torsk:0.2, hyse:0.02, sei:0.1, lyr:0, uer:0.2, breiflabb:1},
  // the monkfish net (360 mm, steg 192): the anglerfish at 1 (its density's k is calibrated on the landing notes' kilos per net landing
  // for boats under 11 m, tests/garnkal.py), the halibut and the big ling and tusk the big mesh holds, little else (the game's)
  'garn:breiflabb':{breiflabb:1, kveite:2, lange:0.4, brosme:0.2, torsk:0.15, hyse:0, sei:0.05, lyr:0.05, uer:0.05, blakveite:1.5},
  'line:hyse':{torsk:0.7, hyse:2.6, sei:0.15, lyr:0.2, lange:0.8, brosme:1.0, uer:0.3, kveite:0.6, blakveite:2.5},
  // (AR4, 30.11.2026: ling 2.4 -> 2.0 and tusk 2.8 -> 3.8: the notes' line south of Lofoten is ling 30-44 % and tusk 18-38 %, the game's
  // bank line gave ling 57-74 % and tusk 9-16 %; after: ling 48-65 %, tusk 14-24 %)
  'line:bank':{torsk:0.8, hyse:0.8, sei:0.1, lyr:0.15, lange:2.0, brosme:3.8, uer:0.4, kveite:1.8, blakveite:5.0, breiflabb:0.05},   // (breiflabb, steg 192: now and then on a baited hook; the game's)   // the Greenland halibut: line 49 %, nets 40 % of the coastal catch in 2026 (Råfisklaget); about 125 kg per
  // 1000 hooks over 20 h on the edge off Andøya, so 30 tubs a day give a boat under 14 m about 7 t in its first week (docs/plan-blakveite.md B7)
  teine:{torsk:0.012, brosme:0.008},
  // the autoline (H2a): the catch of the ocean longliners, line 28 m and over in the landing notes 2024-2025 (fiske.json: cod 36 %,
  // haddock 21 %, tusk 21 %, ling 16 %, Greenland halibut 5 %), on the ocean grounds; calibrated in tests/unit/autoline.test.mjs
  'line:auto':AUTOSEL
};
// (#611) cod and saithe 1.25: the net then holds best at half the mesh in cm, so that what lands matches the landing notes 2024-2025
// (area 05, under 15 m): 38 % of the cod's weight from nets over 9 kg in Q1 and 61 % of the saithe's over 3.1 kg, against 4-7 % and 31 %
// before (tests/unit/storrelse611.test.mjs)
const GK = {torsk:1.25, hyse:1.05, sei:1.25, lyr:1, lange:0.8, brosme:0.95, uer:1.15, kveite:0.7, blakveite:0.8, breiflabb:0.55};   // (breiflabb, steg 192: the broad head; 360 mm holds best about 6 kg, the median, the game's)   // body shape in the mesh: optimal length per mm mesh
// king crab as it comes up in pots without escape vents (west of 26° E they are not allowed): the share of females and of damaged males,
// the weights (kg) [median, log-spread] of males and females, the mean weight, how many more crabs than the old brown crab came, and the
// freshness under which a crab is dead (an estimate from HI's catches in Porsanger 2020 and Varanger 2021: many small crabs and females)
// the brown crab in the pots (MK2): q against the king crab's KC.q, calibrated in MK2 (fiskerimodellen.md)
// q and room: one day of 12 pots (the middle boats' gearMax) at the best place within 20 km, against the notes' kilos per pot landing for
// boats under 11 m (MK2's table in fiskerimodellen.md): Rørvik August 599 kg (notes 773), Egersund January 503 (479) and August 470 (334),
// Arendal August 175 (185), Svolvær September 387 (661, few landings). room: a brown crab takes the room of a quarter of a king crab, so a
// pot holds about 88 kg of it (3 and 0.37, tried first, gave Rørvik 495: the pot was full; the independent control)
const TK = {q:4.5, room:0.25};
// The crab pots set for the Norway lobster (S6, steg 190, 02.12.2026; Jonas: «Valg når teina settes»): the same pots, rigged when they
// are set with the escape vents closed and the narrow lobster funnels in (the rig, s.kr). Høstingsforskriften § 29 asks the vents only of
// pots set for crab, and of pots set for Norway lobster the release opening of vedlegg 3c; § 18: tended at least every seventh day.
// Without the rig the lobster walks out through the vents and none is kept. With it the crabs come at crab of what they would (the
// narrow funnels; the game's figure), and the lobster at q against the king crab's KC.q, calibrated on the notes' kilos per pot landing
// for boats under 11 m in Møre (07: 97 kg) and the Skagerrak (09: 23 kg), 12 pots a day at the best place (fiskerimodellen.md S6).
// room: a lobster of 60 g takes the room of 0.04 king crab
const KR = {q:1.3, room:0.04, crab:0.3};
// The crab pots set for the lobster (S4, steg 191, 03.12.2026; Jonas: «Valg «for hummer»»): the same pots with escape vents of 60 mm
// (hummerforskriften § 4: at least one on each side; the crab pots' 70/80 mm let the lobster out, § 29), only in the season and where it is
// (rigOk). They take the crab as the crab pots do (crab 1: a crab over the minimum size does not pass 60 mm), and the lobster at q against
// the king crab's KC.q, calibrated on the notes' kilos per pot landing for boats under 11 m in October-November (fiskerimodellen.md S4).
// room: a lobster of 0.65 kg takes the room of 0.45 king crab. The first set for the lobster in a season signs the boat up (§ 2: hummerReg)
const HU = {q:0.085, room:0.45, crab:1};
// § 2: no one may take lobster without first being signed up with Fiskeridirektoratet for the season, and gets a participant number
// (deltakernummer), which § 3 puts on the buoys. The game signs the boat up the first time its pots go out for the lobster in a season
// (Jonas: «Automatisk»), says so in the deck log, and keeps the number (S.humReg); the Rules show it
function hummerReg(){
  const y = gDate(S.t / 60).getUTCFullYear(), R = S.humReg; if (R && R.y === y) return R;
  let h = 7; for (const ch of String(S.boatName || 'båt') + y) h = (h * 31 + ch.charCodeAt(0)) % 90000;
  const nr = 'H-' + (10000 + h); S.humReg = {y, nr};
  log('Påmeldt hummerfisket ' + y + ' hos Fiskeridirektoratet: deltakernummer ' + nr + '. Det står på vakene.', 'Signed up for the lobster fishery ' + y + ' with the Directorate of Fisheries: participant number ' + nr + '. It is on the buoys.');
  return S.humReg;
}
// (S5, steg 193) the wrasse in its own pots (POTS.lep): q against the king crab's KC.q, calibrated with tests/leppekal.py on the notes'
// kilos per pot landing for boats under 11 m in July-September (Rogaland 89 kg, Vestlandet 100), with 100 wrasse pots a day at the best
// place within 20 km (fiskerimodellen.md S5). § 9: no bycatch may be kept from pots set for wrasse, so they take nothing else
// (23.12.2026, Jonas: «Halver, rundt 9 per teine»: the hundred pots a landing were too few, up to 400 are allowed from Rogaland north, and
// HI took about 4 wrasse a pot in its trials (982 in 240 hauls, rapport 2021-54), an older source 5-10. A string set since then takes the
// share `now` of it; one already in the sea, with neither bait nor nb on it, fishes as it did)
const LPQ = {q:0.26, fair:1, now:0.5};   // (tests/leppekal.py 03.12.2026, 100 pots a day, July-September, median of the harbours: Rogaland 100 kg against 89, Vestlandet 126 against 100, the Skagerrak 27 against 26, Møre 41 against 53 with July closed north of 62° N, 59-65 in August-September)
// The open group (J-246-2025 § 3, deltakerforskriften § 42; Jonas: «Åpen gruppe, 10 000 stk»): a vessel in the open group must send a
// delivery agreement with a buyer to the Directorate before it fishes (sak 19/2025, 2.2.2). The game makes it the first time the wrasse
// pots go out in a year, says so in the deck log and keeps it (S.lepReg, as the lobster's hummerReg); the Rules show it. The year's
// quota is counted in pieces as they are kept aboard (quotaState().lep)
function lepAgree(){
  const y = gDate(S.t / 60).getUTCFullYear(), R = S.lepReg; if (R && R.y === y) return R;
  S.lepReg = {y};
  log('Leveringsavtale for leppefisk ' + y + ' sendt Fiskeridirektoratet: åpen gruppe, høyst ' + fmtC(LEP.q) + ' leppefisk i året, levert levende til oppdrett.', 'Delivery agreement for wrasse ' + y + ' sent to the Directorate of Fisheries: the open group, at most ' + fmtC(LEP.q) + ' wrasse a year, delivered alive to the fish farms.');
  return S.lepReg;
}
const lepLeft = () => Math.max(0, LEP.q - (quotaState().lep || 0));
const KC = {fem:0.4, hurt:0.05, wm:[1.5, 0.55], wf:[1.1, 0.35], mean:1.5, q:3, dead:40};
const gearKey = s => s.kind === 'line' ? 'line:' + s.lk : s.kind === 'garn' && s.ty && s.ty !== 'bunn' ? 'garn:' + s.ty : s.kind;
const setMid = s => ({x:(s.a.x + s.b.x) / 2, y:(s.a.y + s.b.y) / 2});
const tideRate = H => Math.abs(tideH(H + 0.5) - tideH(H - 0.5));
// where the king crab is (HI): hardly any in Troms (0-0.01 crab a pot in its surveys 2023-2026; small stocks in Balsfjorden and at
// Håkøya), more from Loppa and Sørøya, most west of Nordkapp and in the quota area east of 26° E, where only Finnmark's own may fish
// The density west of 26° E is set on purpose (Jonas 08.10.2026): HI's pot surveys 2020-22 found under 1 % of the quota area's catch there, but the
// crab is known to be spreading west along the coast, so the game keeps the higher figures. Do not lower them to match that table.
function kingArea(p){
  const ll = natLL(p), lon = ll.lon, lat = ll.lat;
  let a = lon < 19.6 ? 0.004 : lon < 22 ? 0.004 + 0.15 * sstep(19.6, 22, lon) : lon < 24 ? 0.15 + 0.55 * sstep(22, 24, lon) : 0.7 + 0.5 * sstep(24, 26, lon);
  if (lon > 18.6 && lon < 19.4 && lat > 69.25 && lat < 69.8) a = Math.max(a, 0.03);
  return lat > 72 ? a * 0.3 : a;
}
function newPGear(){ return {nets:[], lines:{hyse:{n:0, baited:0, bt:{}, cond:1, max:1, bent:0, miss:0, sharp:0}, bank:{n:0, baited:0, bt:{}, cond:1, max:1, bent:0, miss:0, sharp:0}}, pots:{big:0}, bait:{}, baitPref:'makrell', kits:{n:0, heavy:0}, shore:[], hooks:0, potc:{cond:1, max:1}, jig:{mark:{n:0, c:1}, kveite:{n:0, c:1}}}; }
// ---- bait (the user's list 04.10.2026): five kinds, each good for its own. Krabbe is the cheapest and fair on everything; reke is for
// cod and skrei, partly saithe and haddock; krill for redfish; makrell for saithe and fair on haddock, cod and crab; sei for halibut and
// crab. A tub remembers what it was baited with (bt: kind -> tubs), the pots take the kind chosen on the bait page (baitPref). Own saithe
// can be bait, taken from the hold in port before landing; it counts on the quota (our reading of the landing rules:
// what is kept for own use goes on the landing note; not confirmed). The prices are the game's (makrell keeps the old 18 kr/kg)
const BAITS = {
  makrell:{no:'Makrell', en:'Mackerel', kr:18, f:{sei:1.4, hyse:1.0, torsk:1.0, krabbe:1.0, blakveite:1.3}, d:0.8},
  krabbe:{no:'Krabbe', en:'Crab', kr:10, f:{snokrabbe:0.6}, d:1.0},
  reke:{no:'Reke', en:'Shrimp', kr:28, f:{torsk:1.4, hyse:1.1, sei:1.1}, d:0.8},
  sei:{no:'Sei', en:'Saithe', kr:12, f:{kveite:1.6, krabbe:1.2, blakveite:1.1}, d:0.7},
  krill:{no:'Krill', en:'Krill', kr:22, f:{uer:1.8}, d:0.6},
  // 08.10.2026: the bait matters more now that there are two kinds of line (hook size picks the family, the bait the species): herring and
  // capelin for haddock, squid for ling and tusk (our estimates; no source found for bait by species)
  sild:{no:'Sild og lodde', en:'Herring and capelin', kr:14, f:{hyse:1.6, torsk:1.2, sei:0.9}, d:0.7},
  // (H3a) squid is the snow crab's bait (akkar, HI 2023-51): 1 for it, the others at their d (no source compares baits for snow crab)
  blekksprut:{no:'Blekksprut', en:'Squid', kr:34, f:{lange:1.8, brosme:1.8, uer:1.2, kveite:1.2, snokrabbe:1}, d:0.6},
  // the autoline fleet baits with a 50/50 mix of squid (akkar) and Pacific saury, both imported frozen, some with herring for ling
  // (Løkkeborg, HI report 24-2013: «I dag bruker autolineflåten vanligvis en 50/50-blanding av akkar og saury»; saury «effektivt for både
  // torsk og hyse»). The price is an estimate (squid was 14.5-17 kr/kg in 2012; no price list for 2026 read)
  saury:{no:'Saury', en:'Pacific saury', kr:24, f:{torsk:1.3, hyse:1.3, sei:1.0}, d:0.8}};
// (mackerel and herring from 14.12.2026, Jonas: «Makrell og sild»: they are the baits of the same name; king crab is far too dear for bait, and
// the bait crab is shore crab, bought. The kinds that have a quota meter count on it when they become bait: BAIT_Q)
const BAIT_OWN = ['sei', 'makrell', 'sild'], BAIT_Q = {sei:1, makrell:1};
// how much of a kind from the hold may still become bait: what its quota has room for, as the landing counts it (03l-room.js landConf), and
// none without access to it; no limit where the game has no cap (Jonas 14.12.2026: «Sperr agn fra sei og makrell over kvoten»)
function baitOwnRoom(sp){ if (!BAIT_Q[sp]) return Infinity; const acc = access(), q = quotaState();
  if (sp === 'makrell') return Math.max(0, makLimit(acc) - (q.makrell || 0));
  if (acc === 'none') return 0;
  if (acc === 'lukket'){ const L = licQ(S.lic, S.t / 60).sei; if (L && isFinite(L[0])) return sorSei() + Math.max(0, L[0] - (q.sei || 0)); return S.lic.hav ? 0 : Infinity; }
  return sorSei() + Math.max(0, openSeiMax() - (q.sei || 0)); }   // (the open group's 30 t from 2027; steg 298)
const baitF = (k, sp) => { const B = BAITS[k]; return !B ? 1 : B.f[sp] != null ? B.f[sp] : B.d; };
// what the jig takes of a species against the plain jig (1), as fish() counts it (core/05-vessels.js): the species' own jig factor (SPECIES.jig:
// the Greenland halibut next to none) times the halibut pilk's pull (targetF: halibut much more, the rest a fifth, nothing in the closed
// season) when that tackle is on. tackle: 'mark' (fly hooks and pilk) or 'kveite' (the halibut pilk) for that tackle, else the one in use now
function jigTake(sp, H, tackle){
  const s = SPECIES[sp]; if (!s || s.shell) return 0;
  // (AR2: 'hoyt' is the jig fished high in the water, jigHighF in 03f-fiske.js; the mean of day and night when the tackle is asked for by name)
  const hi = tackle ? tackle === 'hoyt' : jigHigh(), mk = tackle ? tackle === 'makrell' : jigMak(), p = tackle ? null : S.boat.pos;   // (MK1: 'makrell' the mackerel harp)
  return (s.jig != null ? s.jig : 1) * targetF(sp, H, tackle ? tackle === 'kveite' : undefined) * (hi ? jigHighF(sp, p, H) : 1) * (mk ? jigMakF(sp, p, H) : 1);
}
// a bait mix (kind -> tubs, as a set's baitW or a line's bt) as one factor for a species, weighed by the tubs
function baitMixF(w, sp){ let v = 0, n = 0; for (const k in w || {}){ if (!(w[k] > 0)) continue; v += w[k] * baitF(k, sp); n += w[k]; } return n ? v / n : 1; }
// the pool by kind (an old save's single pool was herring and mackerel: makrell), and a line's baited tubs by kind
function baitOf(pg){ if (!pg.bait || typeof pg.bait !== 'object') pg.bait = {makrell:+pg.bait || 0}; return pg.bait; }
const baitKg = pg => Object.values(baitOf(pg)).reduce((a, v) => a + v, 0);
function btOf(L0){ if (!L0.bt) L0.bt = {}; let sum = 0; for (const k in L0.bt) sum += L0.bt[k]; if (sum !== L0.baited) L0.bt.makrell = Math.max(0, (L0.bt.makrell || 0) + L0.baited - sum); return L0.bt; }
// the kind to use: the one chosen if there is enough of it, else the one there is most of
function baitPick(pg, kg){ const B = baitOf(pg), pref = pg.baitPref || 'makrell'; if ((B[pref] || 0) >= kg - 1e-9) return pref; let best = null; for (const k in B) if (B[k] >= kg - 1e-9 && (!best || B[k] > B[best])) best = k; return best; }
// own saithe, mackerel or herring from the hold as bait, in port before the landing or at sea (Jonas 14.12.2026: «Også til sjøs», after Simon on Discord with 78 kg
// of saithe aboard and no bait; before, only at a fish plant). It counts on the quota wherever it is taken: the game's own careful choice, as the
// landing regulation (FOR-2014-05-06-607) has no word on bait or own use, and fish that is not landed is no landing there (§ 3; read 14.12.2026)
function baitFromHold(sp, kg){
  const b = S.boat, pg = S.pgear; if (!BAIT_OWN.includes(sp) || b.land) return 0;
  kg = Math.min(kg, baitOwnRoom(sp)); if (!(kg > 0)) return 0;   // (over the quota it cannot become bait)
  const so = sp === 'sei' ? sorSei() : 0;   // (from south of 62° N: used first, and on no quota here)
  let left = kg; for (let i = S.hold.length - 1; i >= 0 && left > 0.01; i--){ const x = S.hold[i]; if (x.sp !== sp) continue; const t = Math.min(x.kg, left), fr = t / x.kg; x.kg -= t; x.n = Math.max(0, Math.round(x.n * (1 - fr))); left -= t; if (x.kg < 0.01) S.hold.splice(i, 1); }
  const got = kg - left; if (got <= 0) return 0; baitOf(pg)[sp] = (baitOf(pg)[sp] || 0) + got; const fri = Math.min(got, so), onQ = BAIT_Q[sp] ? got - fri : 0; sorSeiOff(fri); if (onQ > 0){ const q = quotaState(); q[sp] = (q[sp] || 0) + onQ; }
  log('Tok ' + fmt(got, 0) + ' kg ' + SPECIES[sp].no.toLowerCase() + ' fra lasten til agn' + (onQ > 0 ? ' (teller på kvoten).' : '.'), 'Took ' + fmt(got, 0) + ' kg of ' + SPECIES[sp].en.toLowerCase() + ' from the hold for bait' + (onQ > 0 ? ' (counted on the quota).' : '.'));
  return got;
}
const gid = p => p + (S.gseq = (S.gseq || 0) + 1);
const gL = (no, en) => S.lang === 'no' ? no : en;
// lk: the line's kind, so the autoline is counted in lenker (a lenke in both languages, as the word is used aboard)
const unitName = (kind, n, lk) => { if (kind === 'line' && isAuto(lk)) return n === 1 ? 'lenke' : 'lenker'; const u = GEAR[kind].u; return S.lang === 'no' ? (n === 1 ? u[0] : u[1]) : (n === 1 ? u[2] : u[3]); };
// the vessel that owns a set, and a log line in that vessel's deck log
const setVessel = s => (S.fleet || []).find(v => v.id === s.vid);
function setLog(s, no, en, k){ const v = setVessel(s); if (v) onVessel(v, () => log(no, en, k)); else log(no, en, k); }
function mySets(vid){ return (S.sets || []).filter(s => s.vid === (vid || S.cur) && !s.lost); }
// an autoliner's own autoline system (its hauler, hook cleaner and baiting machine, VESSELS autoHooks) hauls her line
// (H3a) and the snow crab vessel's portal with its pot hauler (VESSELS pot 'sno') hauls her pots
function hasHauler(kind){ return (kind === 'line' && BOAT && BOAT.autoHooks > 0) || (kind === 'teine' && BOAT && POTS[BOAT.pot] && POTS[BOAT.pot].sno) || GEAR[kind].haulers.some(k => S.equip && S.equip[k]); }
// the share off the time to haul a unit from the hauler's tier (OPP2: 0, 10 and 20 %, EQUIP linehalerLv …; the best of the boat's haulers
// for the gear that are aboard), and the share off the time to set one from the line setter and its tier or the net chute (EQUIP
// linesetter + linesetterLv, garnrenne); 0 without them, and 0 without the hauler they hang on (needs: one bought while the hauler waited
// for its fitting, and that job cancelled)
function haulerX(kind, eq = S.equip, type){ let x = 0; for (const h of GEAR[kind].haulers) if (eq && eq[h] && EQUIP[h].lvk) x = Math.max(x, equipTier(EQUIP[h].lvk, eq, type).haul || 0); return x; }
function setterX(kind, eq = S.equip, type){
  const k = kind === 'line' ? 'linesetter' : kind === 'garn' ? 'garnrenne' : null, E = k && EQUIP[k]; if (!E || !(eq && eq[k] && eq[E.needs])) return 0;
  return upgSum(E.set, E.lvk ? equipTier(E.lvk, eq, type).set : 0) - 1;
}

// ---- the rig: a boat is rigged for one kind of fishing at a time. Jigging needs a hand jig or reels; line and pots
// need a hauler that takes them, nets a net hauler. Fitting a hauler the first time is a yard job; once it is aboard, the rig is
// changed aboard (Beholdning → Rigg, Jonas 07.10.2026), anywhere, free and at once, when none of the boat's nets, lines or pots are in the sea
const RIGS = {juksa:{no:'Bare juksa', en:'Jigging only', kind:null}, line:{no:'Line', en:'Longline', kind:'line'}, garn:{no:'Garn', en:'Nets', kind:'garn'}, teiner:{no:'Teiner', en:'Pots', kind:'teine'}};
const rigOfKind = kind => Object.keys(RIGS).find(r => RIGS[r].kind === kind) || 'juksa';
// an old save has no rig: the kind of gear in the sea or in the standing plan, otherwise jigging
function rigGuess(){
  const s = mySets()[0]; if (s) return rigOfKind(s.kind);
  const o = S.ops; if (o && RIGS[o.rig] && !(RIGS[o.rig].kind && rigNoRoom(RIGS[o.rig].kind))) return o.rig;   // (not a rig her datasheet has no room for, OB1)
  return 'juksa';
}
// (H2a) a rig the vessel cannot have (an ocean vessel has only her own: the autoliner line, the snow crab vessel pots) gives way to her first
function rigOf(){ const b = S.boat, R = (VESSELS[b.type] || {}).rigs; if (!RIGS[b.rig] || (R && R.length && !R.includes(b.rig) && !mySets().length)) b.rig = R && R.length && !R.includes('juksa') ? R[0] : rigGuess(); return b.rig; }
const rigKindOk = kind => RIGS[rigOf()].kind === kind;
const rigJig = () => rigOf() === 'juksa';
// whether a boat can fish with the jig at all (Jonas 03.11.2026: «En havfiskebåt skal ikke kunne fiske med juksa»): only a boat whose
// VESSELS rigs has juksa; the ocean vessels (trawl, seine, autoline, snow crab) have none. The dock, the start and the minute ask it.
const vesselJigs = t => ((VESSELS[t || (S.boat && S.boat.type)] || {}).rigs || []).includes('juksa');
// gear the boat draws by hand (valg 21 B in docs/planer/om-bord.md, Jonas 09.11.2026): nets on a boat whose rigs has them but that no net
// hauler fits (the wooden boat and the skiff, under 7.5 m), drawn over the rail and picked by hand at GEAR.garn.hand the time (gopUnitMin).
// Line and pots always need their hauler (a pot cannot be lifted by hand from 30 m; F16 in om-bord.md)
function handGear(kind, type = S.boat && S.boat.type){ const V = VESSELS[type];
  return kind === 'garn' && !!V && (V.rigs || []).includes('garn') && !GEAR.garn.haulers.some(h => equipFits(h, type)); }
// the boat's datasheet has no room for this kind of gear (rigs, OB1: no pots on the wooden boat and the skiff)
function rigNoRoom(kind, type = S.boat && S.boat.type){ const R = (VESSELS[type] || {}).rigs; return !!(R && R.length && !R.includes(rigOfKind(kind))); }
function rigHas(r){ const k = RIGS[r].kind; return !k || (!rigNoRoom(k) && (hasHauler(k) || handGear(k))); }   // (a hauler left from an old save does not make room, OB1)
const rigName = r => gL(RIGS[r].no, RIGS[r].en);
const lc1 = x => x[0].toLowerCase() + x.slice(1);
function rigWrong(kind){ return [gL('Båten er rigget for ' + rigName(rigOf()).toLowerCase() + '. Rigg om til ' + rigName(rigOfKind(kind)).toLowerCase() + ' under Om bord.', 'The boat is rigged for ' + rigName(rigOf()).toLowerCase() + '. Re-rig for ' + rigName(rigOfKind(kind)).toLowerCase() + ' under Aboard.')]; }
// no hauler for this kind of gear fits the boat: the reason, said the same in the Rig tab and the shop (spilltest 3, F3), or null
function haulerNoFit(kind){
  const b = S.boat || {}, hs = GEAR[kind].haulers;
  // (OB1) no room for it in her datasheet, whatever is aboard from an old save (potsUnfit takes that off)
  if (rigNoRoom(kind, b.type)) return [gL('Denne båten kan ikke rigges for ' + rigName(rigOfKind(kind)).toLowerCase() + ': det er ikke plass til ' + GEAR[kind].no.toLowerCase() + ' om bord.', 'This boat cannot be rigged for ' + rigName(rigOfKind(kind)).toLowerCase() + ': there is no room for ' + GEAR[kind].en.toLowerCase() + ' aboard.')];
  if (handGear(kind, b.type)) return null; if (hasHauler(kind) || hs.some(h => equipFits(h, b.type || 'skiff'))) return null;   // (a hauler already aboard, as in an old save, is never refused)
  const r = rigOfKind(kind), fl = hs.map(h => (EQUIP[h].fit || {}).minLen).filter(Boolean), mn = fl.length ? Math.min(...fl) : 0;
  return [gL('Denne båten kan ikke rigges for ' + rigName(r).toLowerCase() + ': ' + hs.map(h => lc1(EQUIP[h].name.no)).join(' eller ') + ' passer ikke om bord' + (mn > (BOAT.len || 0) ? ' (krever minst ' + fmt1(mn) + ' m)' : '') + '.',
    'This boat cannot be rigged for ' + rigName(r).toLowerCase() + ': ' + hs.map(h => lc1(EQUIP[h].name.en)).join(' or ') + ' does not fit aboard' + (mn > (BOAT.len || 0) ? ' (needs at least ' + fmt1(mn) + ' m)' : '') + '.')];
}
// why the rig cannot be changed to r now, or null
function rigBlock(r){
  const b = S.boat;
  if (r === rigOf()) return [gL('Båten er allerede rigget for dette.', 'The boat is already rigged for this.')];
  if (b.status === 'tow') return [gL('Båten er under slep.', 'The boat is under tow.')];
  if (mySets().length) return [gL('Trekk alt redskap i sjøen først.', 'Haul all the gear in the sea first.')];
  if (b.gop || b.kast || b.slep) return [gL('Redskapsarbeidet er i gang.', 'Gear work is going on.')];
  if (RIGS[r].kind && rigNoRoom(RIGS[r].kind)) return haulerNoFit(RIGS[r].kind);   // (OB1) a hauler left from an old save does not make room
  if (!rigHas(r)){ const k = RIGS[r].kind, hs = GEAR[k].haulers.filter(h => equipFits(h, b.type || 'skiff'));
    if (!hs.length) return haulerNoFit(k);
    return [gL('Båten mangler ' + hs.map(h => lc1(EQUIP[h].name.no)).join(' eller ') + '. Den kjøpes og monteres i Butikk › Elektronikk og haler.', 'The boat has no ' + hs.map(h => lc1(EQUIP[h].name.en)).join(' or ') + '. Buy and fit one at Shop › Electronics and haulers.')]; }
  return null;
}
function rigSet(r){ const why = rigBlock(r); if (why) return why; S.boat.rig = r; log('Båten er rigget for ' + rigName(r).toLowerCase() + '.', 'The boat is rigged for ' + rigName(r).toLowerCase() + '.'); return null; }

// ---- what the vessel owns: aboard, ashore (baiting, mending) and in the sea
function ownedUnits(kind){
  const pg = S.pgear || newPGear(), sea = mySets().filter(s => s.kind === kind && !isLepSet(s)).reduce((a, s) => a + s.n, 0);   // (the wrasse pots have their own room, lepRoom, S5)
  const shore = (pg.shore || []).reduce((a, j) => a + (kind === 'garn' && (j.kind === 'bot' || j.kind === 'mendself') ? j.lenke.n : kind === 'line' && (j.kind === 'egn' || j.kind === 'egnself' || j.kind === 'stripself') ? j.n : 0), 0);
  if (kind === 'garn') return pg.nets.reduce((a, l) => a + l.n, 0) + sea + shore;
  if (kind === 'line') return pg.lines.hyse.n + pg.lines.bank.n + ((autoL(pg) || {}).n || 0) + sea + shore;
  return potsAboard(pg) + sea;
}
function gearRoom(kind){ if (haulerNoFit(kind)) return 0; const m = (BOAT.gearMax || {})[kind === 'line' ? 'stamp' : kind] || 0; return Math.max(0, m - ownedUnits(kind)); }

// ---- buying (in port)
// one rule for everything sold for gear (Jonas 08.10.2026): nothing for line, nets or pots is bought before the boat has the hauler for it,
// and what goes with them (hooks, buoy sets, anchors, bait) only once the boat owns some of that gear. Every shop button and buyGear ask this.
// how many of a kind she has, with those being fitted (the reels)
function equipCount(k){ return Math.max(0, Math.round(+(S.equip && S.equip[k]) || 0)) + (S.jobs || []).filter(j => j.kind === 'fit' && j.k === k).length; }
function buyGate(what, spec, lv){
  // the knives and the gaff in tiers (OPP1): only at the tackle shop's quay, on a boat they fit, and tier by tier (spec the EQUIP key, lv
  // the tier asked for, the next one when left out)
  if (what === 'tier') return tierGate(spec, lv);
  // (OPP2) an item that hangs on another (the line setter on the line hauler, the net chute on the net hauler) only with that aboard or
  // being fitted
  if (what === 'equip'){ const E = EQUIP[spec], nd = E && E.needs; if (nd && !(S.equip && S.equip[nd]) && !(S.jobs || []).some(j => j.kind === 'fit' && j.k === nd))
    return [gL(E.name.no + ' krever ' + lc1(EQUIP[nd].name.no) + ' om bord. Kjøp ' + lc1(EQUIP[nd].name.no) + ' først.', 'The ' + lc1(E.name.en) + ' needs a ' + lc1(EQUIP[nd].name.en) + ' aboard. Buy a ' + lc1(EQUIP[nd].name.en) + ' first.')];
    // a kind she takes several of (the jigging reels): those aboard and those being fitted count against her places (tilbakemelding
    // 377, 23.11.2026: «Kjøp» tapped three times for reel five of five gave 7 of 5; the phone's own check counted the fitted ones only)
    if (E && E.multi){ const mx = (VESSELS[S.boat.type] || {}).jukseMax || 0, n = equipCount(spec);
      if (n >= mx) return [gL('«' + S.boatName + '» har plass til ' + mx + ' ' + lc1(E.name.no) + (mx === 1 ? '' : 'er') + ', og ' + (n === 1 ? 'den' : 'alle') + ' er om bord eller under montering.', 'The «' + S.boatName + '» has room for ' + mx + ' ' + lc1(E.name.en) + (mx === 1 ? '' : 's') + ', and ' + (n === 1 ? 'it is' : 'all are') + ' aboard or being fitted.')]; }
    return null; }
  // (S5) the wrasse pots need no hauler and no rig, only room on deck (lepCap)
  if (what === 'pot' && spec === 'lep') return lepCap() ? null : [gL('Det er ikke plass til leppefiskteiner på denne båten.', 'There is no room for wrasse pots on this vessel.')];
  const own = k => ownedUnits(k) > 0 || (k === 'teine' && lepAboard() + lepInSea() > 0), anyGear = own('line') || own('garn') || own('teine');
  { const k = {stamp:'line', net:'garn', pot:'teine'}[what], nf = k && haulerNoFit(k); if (nf) return nf; }   // no hauler fits: the same words as the Rig tab (F3)
  if (what === 'stamp' && !hasHauler('line')) return [gL('Du trenger en linehaler før du kan kjøpe line.', 'You need a line hauler before you can buy line.')];
  if (what === 'net' && !hasHauler('garn') && !handGear('garn')) return [gL('Du trenger en garnhaler før du kan kjøpe garn.', 'You need a net hauler before you can buy nets.')];
  if (what === 'pot' && !hasHauler('teine')) return [gL('Du trenger en teinehaler før du kan kjøpe teiner.', 'You need a pot hauler before you can buy pots.')];
  // (H3a) the conical snow crab pot only for a vessel with a snow crab permit, and the king crab pot not on her
  if (what === 'pot' && spec && spec !== potK()) return [gL(POTS[spec] ? POTS[spec].no + ' passer ikke denne båten.' : 'Ukjent teine.', POTS[spec] ? POTS[spec].en + ' do not fit this boat.' : 'Unknown pot.')];
  if (what === 'pot' && POTS[potK()].sno && !(S.lic && S.lic.hav && S.lic.id === SPECIES.snokrabbe.lic)) return [gL('Snøkrabbeteiner kjøpes bare til et fartøy med snøkrabbetillatelse.', 'Snow crab pots are only sold to a vessel with a snow crab permit.')];
  if (what === 'hooks' && !own('line')) return [gL('Kroker trenger du først når du har line.', 'You only need hooks once you own line.')];
  if ((what === 'kit' || what === 'heavy') && !anyGear) return [gL('Blåsesett og dregger hører til line, garn eller teiner du eier.', 'Buoy sets and anchors go with line, nets or pots you own.')];
  if (what === 'bait' && !(own('line') || own('teine'))) return [gL('Agn trenger du først når du har line eller teiner.', 'You only need bait once you own line or pots.')];
  // the halibut pilk is fished on the halibut gear's heavy line and reel (Jonas 20.10.2026): a spare set only once that is aboard
  if (what === 'jig' && spec === 'kveite' && !(S.boat && S.boat.kgear)) return [gL('Kveitepilk trenger du først når du har kveiteutstyr om bord.', 'You only need halibut pilk once you have halibut gear aboard.')];
  return null;
}
function tierGate(k, lv){
  const E = EQUIP[k], b = S.boat, V = VESSELS[b.type] || {}; if (!E || !E.tiers) return [gL('Ukjent utstyr.', 'Unknown equipment.')];
  // (OPP2) the tiers of an item that is bought (the haulers, the line setter, the reels: of) only with it aboard or being fitted
  if (E.of && !(S.equip && S.equip[E.of]) && !(S.jobs || []).some(j => j.kind === 'fit' && j.k === E.of)){ const O = EQUIP[E.of];
    return [gL('Båten har ingen ' + lc1(O.name.no) + '. Den kjøpes og monteres under Elektronikk og haler.', 'The boat has no ' + lc1(O.name.en) + '. It is bought and fitted under Electronics and haulers.')]; }
  if (!equipFits(k, b.type)){ const f = E.fit || {};
    if (f.jig && V.cls !== 'hav') return [gL('«' + S.boatName + '» har plass til ' + (V.jukseMax || 0) + ' juksamaskiner, og én person passer ' + E.tiers[0].tend + '. Trinnene gir noe fra fire maskiner.', 'The «' + S.boatName + '» has room for ' + (V.jukseMax || 0) + ' reels, and one person tends ' + E.tiers[0].tend + '. The tiers give something from four reels.')];
    return [gL(E.name.no + ' i trinn hører til kystbåtene. Havbåtene har sitt eget utstyr.', 'The ' + E.name.en.toLowerCase() + ' in tiers are for the coastal boats. The ocean vessels have their own.')]; }
  if (k === 'juksesett' && !(tierKr(k, 2) > 0)) return [gL('Båten har ingen juksa og ingen juksasett om bord.', 'The boat has no jig and no jig sets aboard.')];
  const cur = equipLv(k), top = E.tiers.length, want = lv == null ? cur + 1 : lv;
  if (cur >= top) return [gL('Båten har det beste: ' + lc1(E.tiers[top - 1].no) + '.', 'The boat has the best: ' + lc1(E.tiers[top - 1].en) + '.')];
  if (want <= cur) return [gL('Båten har alt trinn ' + cur + '.', 'The boat already has tier ' + cur + '.')];
  if (want > cur + 1) return [gL('Trinn ' + want + ' kjøpes etter trinn ' + (want - 1) + '.', 'Tier ' + want + ' comes after tier ' + (want - 1) + '.')];
  // a tier of the reels that gives the boat nothing: one person tends all she can carry already (plastsjarken with four, tier 3)
  if (k === 'jukseLv' && E.tiers[want - 2].tend >= (V.jukseMax || 0)) return [gL('«' + S.boatName + '» har plass til ' + (V.jukseMax || 0) + ' juksamaskiner, og én person passer alle med ' + lc1(E.tiers[want - 2].no.replace(/^Juksamaskiner med /, '')) + '. ' + E.tiers[want - 1].no + ' gir ingenting mer her.', 'The «' + S.boatName + '» has room for ' + (V.jukseMax || 0) + ' reels, and one person tends them all with ' + E.tiers[want - 2].en.replace(/^Reels with /, '') + '. ' + E.tiers[want - 1].en + ' give nothing more here.')];
  if (b.status !== 'port' || !portServices(portById(b.port), berthKind(b)).butikk) return [gL(E.name.no + ' kjøper du ved utstyrsbutikkens kai.', 'You buy the ' + E.name.en.toLowerCase() + ' at the tackle shop\'s quay.')];
  return null;
}
// what the tiers of a boat's reels are worth back when her datasheet takes fewer reels than a save has aboard (OB12, the kyst15 from
// eight to four; ui/11-boot.js): a tier that gives nothing at the new count (one person tends all she carries with the tier under it,
// as tierGate says) for every reel it was bought for, and the tiers she keeps for the reels that go ashore. {lv, kr}
function jigTierBack(type, n0, lv){
  const T = EQUIP.jukseLv.tiers, max = (VESSELS[type] || {}).jukseMax || 0, over = Math.max(0, n0 - max); let kr = 0;
  while (lv > 1 && T[lv - 2].tend >= max){ kr += T[lv - 1].kr * n0; lv--; }
  for (let i = 1; i < lv; i++) kr += T[i].kr * over;
  return {lv, kr};
}
// what a boat's reels give back when her datasheet takes fewer than are aboard (ui/11-boot.js): the tiers by jigTierBack (the useless
// ones for every reel, the rest for the reels that go ashore) and the reels over at their plain price. Before 02.12.2026 the reels went at
// equipKr, which has the tiers in it (lvKr), so their tiers were paid twice (Julian 27.11.2026: 108 000 kr too much for three reels).
// {lv, tierKr, over, reelKr}
function jigAshore(type, n0, lv){
  const B = n0 > 0 && lv > 1 ? jigTierBack(type, n0, lv) : {lv, kr:0}, over = Math.max(0, n0 - ((VESSELS[type] || {}).jukseMax || 0));
  return {lv:B.lv, tierKr:B.kr, over, reelKr:EQUIP.jukse.price * over};
}
// the next tier, paid and aboard at once (no fitting: the crew takes them in hand)
function tierBuy(k, lv){
  const gate = tierGate(k, lv); if (gate) return gate;
  const E = EQUIP[k], nx = lv == null ? equipLv(k) + 1 : lv, T = E.tiers[nx - 1], cost = tierKr(k, nx);
  if (cost > spendable()) return [gL('Ikke nok penger.', 'Not enough money.')];
  book('redskap', -cost, T.no, T.en); S.equip[k] = nx;
  // (OPP2) a reel still waiting to be fitted was paid for at this tier too (tierUnits): the job keeps it, so a pay-back gives it all back
  if (T.per === 'jukse') for (const j of S.jobs || []) if (j.kind === 'fit' && j.k === 'jukse') j.kr = (j.kr || EQUIP.jukse.price) + T.kr;
  log('Kjøpt ' + lc1(T.no) + ' (trinn ' + nx + ') til «' + S.boatName + '».', 'Bought ' + lc1(T.en) + ' (tier ' + nx + ') for the «' + S.boatName + '».');
  return null;
}
function buyGear(what, spec, n){
  if (what === 'tier') return tierBuy(spec, n);
  const pg = S.pgear, b = S.boat; n = Math.max(1, Math.round(n || 1));
  if (b.status !== 'port') return [gL('Redskap kjøpes i havn.', 'Gear is bought in port.')];
  // gear in the tackle shop, bait at the plant (Jonas 07.10.2026; core/06c-steder.js portServices)
  const sv = portServices(portById(b.port), berthKind(b));
  if (what === 'bait' ? !sv.mottak : !sv.butikk) return what === 'bait' ? [gL('Agn kjøper du på fiskemottaket.', 'You buy bait at the fish plant.')] : [gL('Redskap kjøper du i utstyrsbutikken.', 'You buy gear in the tackle shop.')];
  const gate = buyGate(what, spec); if (gate) return gate;
  if (what === 'hooks' || what === 'jig') return careBuy(what, spec, n);   // hooks in packs and jig sets (10b-gearcare.js)
  careInit(pg);
  let cost = 0, kind = null;
  if (what === 'net'){ kind = 'garn'; const o = NETOPT.find(x => netKey(x[0], x[1]) === String(spec)); if (!o) return [gL('Torskegarn nord for 62° N skal ha minst 156 mm maskevidde.', 'Cod nets north of 62° N must have at least 156 mm mesh.')]; cost = n * NETTY[o[0]].price; }
  else if (what === 'stamp' && isAuto(spec)){ const L0 = autoL(pg); if (!L0) return [gL('Autoline passer bare på en båt med autolinesystem.', 'Autoline only fits a vessel with an autoline system.')];
    if (autoRoom() < n) return [gL('Magasinene er fulle: ' + autoMax() + ' lenker.', 'The magazines are full: ' + autoMax() + ' lenker.')]; cost = n * AUTOLENKE_KR; }
  else if (what === 'stamp'){ kind = 'line'; cost = n * LINE_KINDS[spec].price; }
  else if (what === 'pot'){ kind = spec === 'lep' ? null : 'teine'; spec = POTS[spec] ? spec : potK(); cost = n * POTS[spec].price;
    if (spec === 'lep' && lepRoom() < n) return [lepAboard(pg) + n > lepDeck() && lepDeck() < lepCap() ? gL('Det er plass til ' + lepDeck() + ' leppefiskteiner på dekk om gangen. Sett ut dem du har, og hent flere etterpå.', 'There is room for ' + lepDeck() + ' wrasse pots on deck at a time. Set those you have, and fetch more afterwards.') : gL('Det er plass til ' + lepCap() + ' leppefiskteiner på denne båten.', 'There is room for ' + lepCap() + ' wrasse pots on this vessel.')]; }
  else if (what === 'kit') cost = n * GPRICE.kit;
  else if (what === 'heavy') cost = n * GPRICE.heavy;
  else if (what === 'bait') cost = n * (BAITS[spec] || BAITS[pg.baitPref] || BAITS.makrell).kr;
  if (kind && gearRoom(kind) < n) return [gL('Det er ikke plass til mer ' + GEAR[kind].no.toLowerCase() + ' på denne båten.', 'There is no room for more ' + GEAR[kind].en.toLowerCase() + ' on this vessel.')];
  if (what === 'kit' && n > kitRoomNow()) return [gL('Du har ikke redskap til flere blåsesett. Kjøp mer line, garn eller teiner først.', 'You have no gear for more buoy sets. Buy more line, nets or pots first.')];
  if (what === 'heavy' && pg.kits.heavy + n > pg.kits.n) return [gL('Tunge dregger kjøpes til blåsesett du har.', 'Heavy anchors go with buoy sets you own.')];
  if (cost > spendable()) return [gL('Ikke nok penger.', 'Not enough money.')];
  book(what === 'bait' ? 'agn' : 'redskap', -cost, what === 'bait' ? 'Agn' : 'Redskap', what === 'bait' ? 'Bait' : 'Gear');
  if (what === 'net'){ const o = NETOPT.find(x => netKey(x[0], x[1]) === String(spec)); pg.nets.push({id:gid('n'), mesh:o[1], ty:o[0], n, cond:1, max:0.95}); }
  else if (what === 'stamp' && isAuto(spec)){ const L = autoL(pg), tot = L.n + n; L.cond = careRound((L.cond * L.n + n) / tot); L.miss = careRound(L.miss * L.n / tot); L.bent = careRound(L.bent * L.n / tot); L.n = tot; L.baited = tot; }
  else if (what === 'stamp'){ const L = pg.lines[spec], tot = L.n + n; egnTrimBare(L, spec); L.cond = careRound((L.cond * L.n + n) / tot); L.miss = careRound(L.miss * L.n / tot); L.bent = careRound(L.bent * L.n / tot); L.max = careRound((L.max * L.n + n) / tot); L.n = tot; }   // new line comes complete with its hooks
  // (one condition for all the pots aboard, the wrasse pots too: weighed by all of them, S5)
  else if (what === 'pot'){ const c = pg.potc, h = Object.values(pg.pots).reduce((a, v) => a + (v || 0), 0), tot = h + n; c.cond = careRound((c.cond * h + n) / tot); c.max = careRound((c.max * h + n) / tot); pg.pots[spec] = (pg.pots[spec] || 0) + n;
    if (POTS[spec].sno){ const k = Math.ceil(n / SNOC.lenke); pg.kits.n += k; pg.kits.heavy += k; } }   // (a snow crab string comes with its anchor and buoy at each end)
  else if (what === 'kit') pg.kits.n += n;
  else if (what === 'heavy') pg.kits.heavy += n;
  else if (what === 'bait'){ const k = BAITS[spec] ? spec : BAITS[pg.baitPref] ? pg.baitPref : 'makrell'; baitOf(pg)[k] = (baitOf(pg)[k] || 0) + n; }
  return null;
}
// join two lenker of the same mesh, or split one
function joinNets(id1, id2){ const pg = S.pgear, a = pg.nets.find(l => l.id === id1), c = pg.nets.find(l => l.id === id2); if (!a || !c || a === c || a.mesh !== c.mesh || netTy(a) !== netTy(c)) return false; a.cond = (a.cond * a.n + c.cond * c.n) / (a.n + c.n); a.n += c.n; pg.nets.splice(pg.nets.indexOf(c), 1); return true; }
function splitNets(id, n){ const pg = S.pgear, a = pg.nets.find(l => l.id === id); if (!a || n < 1 || n >= a.n) return false; a.n -= n; pg.nets.push({id:gid('n'), mesh:a.mesh, ty:a.ty, n, cond:a.cond}); return true; }

// ---- rules for setting at a place
// distance from a point to the string between the buoys
function segDist(p, a, b){ const dx = b.x - a.x, dy = b.y - a.y, L2 = dx * dx + dy * dy, t = L2 ? clamp(((p.x - a.x) * dx + (p.y - a.y) * dy) / L2, 0, 1) : 0; return Math.hypot(p.x - a.x - t * dx, p.y - a.y - t * dy); }
function nearSet(p, km){ let best = null, bd = km || 0.3; for (const s of mySets()){ const d = Math.min(dist(p, s.a), dist(p, s.b)); if (d < bd){ bd = d; best = s; } } return best; }
// The chart, the plan and the inspection use the middle of a coastal string.
// Keep a boat-local daily total: hauling or landing does not reset the day.
const hookDay = H => Math.floor(gDate(H).getTime() / 86400000);
function fjordUse(sets, H){
  let nets = 0, hooks = 0;
  for (const s of sets){
    if (s.kind !== 'line' && s.kind !== 'garn') continue;
    const m = s.a && s.b ? setMid(s) : s, lim = fjordLimits(m,H);
    if (lim?.nets && s.kind === 'garn' && s.ty !== 'breiflabb') nets += s.n;
    if (lim?.hooks && s.kind === 'line') hooks += s.hooks ?? s.n * (LINE_KINDS[s.lk || 'hyse']?.hooks || 0);
  }
  const day = S.pgear?.fjordDay, today = day?.day === hookDay(H) ? day.hooks : 0;
  return {nets, hooks:Math.max(hooks, today)};
}
function gearRules(kind, spec, p, hdg, dir){
  const b = S.boat, pg = S.pgear;
  const lep = kind === 'teine' && spec && spec.pot === 'lep';   // (S5: the wrasse pots go out whatever the rig, by hand, on 2 m of water or more)
  if (!rigKindOk(kind) && !lep) return rigWrong(kind);
  if (b.gop || b.kast || b.slep) return [gL('Redskapsarbeidet er allerede i gang.', 'Gear work is already going on.')];
  if (b.status !== 'idle' && b.status !== 'fishing') return [gL('Båten må ligge stille på feltet.', 'The boat must lie still on the grounds.')];
  if (gearHands() < GEAR[kind].crewMin) return [gL('Garn krever minst to om bord: deg og én til, eller to fra mannskapet.', 'Nets need at least two aboard: you and one more, or two of the crew.') + crewBiOff()];
  if (depthF(p) < (lep ? 2 : 5)) return [gL('For grunt til å sette her.', 'Too shallow to set here.')];
  if (lep){ const H = S.t / 60, mx = LEP.n[hummerAgder(p) ? 0 : 1];
    if (!lepOpen(p, H)){ const w = lepWhen(p, H); return [gL('Leppefisket er stengt. Det åpner ' + w[0] + ' og stenger 20. oktober kl. 20 (' + w[2] + ' § 4).', 'The wrasse fishery is closed. It opens on ' + w[1] + ' and closes on 20 October at 20:00 (' + w[2] + ' § 4).')]; }
    if (lepLeft() < 1) return [gL('Leppefiskkvoten for i år er tatt: ' + fmtC(LEP.q) + ' stk. i åpen gruppe (§ 3).', 'This year\'s wrasse quota is taken: ' + fmtC(LEP.q) + ' in the open group (§ 3).')];
    if (lepInSea() + (spec.n || 0) > mx) return [gL('Et fartøy kan ha høyst ' + mx + ' teiner for leppefisk i sjøen ' + (mx === LEP.n[0] ? 'fra svenskegrensa til og med Agder' : 'fra Rogaland og nordover') + ' (§ 16). ' + lepInSea() + ' står i sjøen.', 'A vessel may have at most ' + mx + ' wrasse pots in the sea ' + (mx === LEP.n[0] ? 'from Sweden to and with Agder' : 'from Rogaland north') + ' (§ 16). ' + lepInSea() + ' are in the sea.')]; }
  if (pg.kits.n < 1) return [gL('Du trenger et blåsesett: staur med flagg, blåse, kulerekke og dregg til hver ende.', 'You need a buoy set: a pole with a flag, a buoy, floats and an anchor for each end.')];
  let nets = 0, hooks = 0;
  if (kind === 'garn'){ const l = pg.nets.find(x => x.id === spec.nid); if (!l) return [gL('Velg ei garnlenke.', 'Choose a string of nets.')]; nets = netTy(l) === 'breiflabb' ? 0 : l.n;   // (the fjord line's 80 nets are cod nets, § 33a: not the monkfish nets, steg 192)
    if (netTy(l) === 'breiflabb' && brfClosed(p, S.t / 60)) return [gL('Det er forbudt å fiske breiflabb med garn nord for 62° N fra 20. desember til og med 20. mai (høstingsforskriften § 39).', 'Fishing anglerfish with nets north of 62° N is forbidden from 20 December to 20 May (høstingsforskriften § 39).')]; }
  else if (kind === 'line' && isAuto(spec.lk)){ const L0 = autoL(pg), kg = spec.n * LINE_KINDS.auto.baitKg;
    if (!L0 || spec.n < 1 || L0.n < spec.n) return [gL('Du har ikke så mange lenker autoline på magasinene.', 'You do not have that many lenker of autoline on the magazines.')];
    if (spec.bait && BAITS[spec.bait] ? (baitOf(pg)[spec.bait] || 0) < kg - 1e-9 : !baitPick(pg, kg)) return [gL('Egnemaskinen trenger ' + fmt(kg, 0) + ' kg agn' + (spec.bait && BAITS[spec.bait] ? ' ' + BAITS[spec.bait].no.toLowerCase() : '') + ' i frysen. Agn kjøper du på fiskemottaket.', 'The baiting machine needs ' + fmt(kg, 0) + ' kg of bait' + (spec.bait && BAITS[spec.bait] ? ' (' + BAITS[spec.bait].en.toLowerCase() + ')' : '') + ' in the freezer. You buy bait at the fish plant.')];
    hooks = spec.n * LINE_KINDS.auto.hooks; }
  else if (kind === 'line'){ const L0 = pg.lines[spec.lk]; if (!L0 || spec.n < 1 || L0.baited < spec.n) return [gL('Du har ikke så mange egnede stamper om bord.', 'You do not have that many baited tubs aboard.')];
    // a choice names the bait group (setChoices): that many tubs with that bait
    if (spec.bait && BAITS[spec.bait] && (btOf(L0)[spec.bait] || 0) < spec.n) return [gL('Du har ikke så mange stamper egnet med ' + BAITS[spec.bait].no.toLowerCase() + ' om bord.', 'You do not have that many tubs baited with ' + BAITS[spec.bait].en.toLowerCase() + ' aboard.')];
    hooks = spec.n * LINE_KINDS[spec.lk].hooks; }
  else { if (!(pg.pots[spec.pot] >= spec.n) || spec.n < 1) return [gL('Du har ikke så mange teiner om bord.', 'You do not have that many pots aboard.')]; const kg = spec.n * potBaitKg(spec.pot);
    // høstingsforskriften § 28 tredje ledd: «Hvert fartøy kan fangste med maksimalt 8 000 teiner» (snow crab)
    if (POTS[spec.pot] && POTS[spec.pot].sno && snoInSea() + spec.n > SNOC.max) return [gL('Et fartøy kan fangste snøkrabbe med høyst ' + fmtC(SNOC.max) + ' teiner (høstingsforskriften § 28). ' + fmtC(snoInSea()) + ' står i sjøen.', 'A vessel may fish snow crab with at most ' + fmtC(SNOC.max) + ' pots (høstingsforskriften § 28). ' + fmtC(snoInSea()) + ' are in the sea.')];
    if (kg > 0 && (spec.bait && BAITS[spec.bait] ? (baitOf(pg)[spec.bait] || 0) < kg - 1e-9 : !baitPick(pg, kg))) return [gL('Teinene trenger agn: ' + fmt(kg, 0) + ' kg' + (spec.bait && BAITS[spec.bait] ? ' ' + BAITS[spec.bait].no.toLowerCase() : '') + '.', 'The pots need bait: ' + fmt(kg, 0) + ' kg' + (spec.bait && BAITS[spec.bait] ? ' of ' + BAITS[spec.bait].en.toLowerCase() : '') + '.')]; }
  // the rules where the gear goes (03e-rules.js): the fjord lines by length, the baseline zones, closed areas; then the limits on gear
  // in the sea inside the fjord lines (§ 33 hooks, in six Finnmark fjords inside their own lines in winter; § 33a cod nets)
  const rb = ruBlockMsg({p, len:BOAT.len, gear:kind === 'teine' ? 'teiner' : kind, sp:kind === 'teine' ? potSp(spec.pot, specRig(spec, p) || false, p) : null, egn:kind === 'line' && isAuto(spec.lk), mesh:kind === 'garn' ? ((pg.nets.find(x => x.id === spec.nid) || {}).mesh || undefined) : undefined}); if (rb) return [rb];   // (mesh: the nursery areas south of 62° N take nets of 160 mm and more only, Ø10c)
  if (nets || hooks){
    const km = nets ? nets * GEAR.garn.km : lineKm(spec.lk, hooks);
    const geo = hdg != null ? setGeomExact(p, hdg, km) : setGeom(p, dir != null ? dir : b.heading || 0, km);
    const lim = fjordLimits(geo ? setMid(geo) : p);
    if (lim){
      const used = fjordUse(mySets(), S.t / 60);
      if (nets && lim.nets && used.nets + nets > lim.nets) return [gL('Innenfor fjordlinja kan du ha høyst 80 torskegarn i sjøen.', 'Inside the fjord line you may have at most 80 cod nets in the sea.')];
      if (hooks && lim.hooks && used.hooks + hooks > lim.hooks) return [gL('Innenfor fjordlinja kan du sette høyst 5 000 kroker per døgn. Du har plass til ' + Math.max(0, lim.hooks - used.hooks) + ' til.', 'Inside the fjord line you may set at most 5,000 hooks per day. Room for ' + Math.max(0, lim.hooks - used.hooks) + ' more.')];
    }
  }
  return null;
}
// where the string goes: along the course, or turned until both ends are at sea on at least 5 m of water (dMin: 2 m for the wrasse pots)
function setGeom(p, hdg, km, dMin = 5){
  for (const d of [0, 0.5, -0.5, 1, -1, 1.57, -1.57, 2.3, -2.3, 3.14]){ const h = hdg + d, e = {x:p.x + Math.sin(h) * km, y:p.y - Math.cos(h) * km};
    if (!isLand(e) && depthF(e) >= dMin && legClear(p, e)) return {a:{x:p.x, y:p.y}, b:e, h}; }
  return null;
}

// exactly where it is drawn on the chart (ui/03d-setmode.js), or null when that does not work
function setGeomExact(p, hdg, km, dMin = 5){ const e = {x:p.x + Math.sin(hdg) * km, y:p.y - Math.cos(hdg) * km}; return !isLand(e) && depthF(e) >= dMin && legClear(p, e) ? {a:{x:p.x, y:p.y}, b:e, h:hdg} : null; }

// ---- the work at sea: status stays 'fishing' with b.gop, so deck work, rest rules, auto-return and the tub pause work as before
function gopUnitMin(g, H, hs){
  // the people at the Haling station; with someone at Krabbesortering the haulers do not stop to sort
  const G = GEAR[g.kind], T = workTeam('haling', G.skill), w = T.n; if (!w) return Infinity;
  // only those at the haulers pull, as many as the boat has (BOAT.stations.hauler; Jonas 20.10.2026, tilbakemelding #75: one man hauls
  // while the others bleed, gut and ice): on a net haul the one picking the fish out does not pull, and on pots the one emptying,
  // baiting and stacking them keeps the hauler going
  const hp = haulPlaces(), pull = g.kind === 'garn' && g.op === 'haul' ? Math.min(hp, Math.max(1, w - 1)) : Math.min(w, hp + (g.kind === 'teine' ? 1 : 0)), crewF = T.eff * (1 + (g.kind === 'garn' ? 0.4 : g.kind === 'line' && g.op === 'haul' ? 0.6 : 0.3) * (pull - 1));   // (the second man at the line hauler 0.3 → 0.6, only as the line is hauled: the setting is as it was, 19.12.2026, issue #870, V4 A of docs/planer/line-og-15-meteren.md: the boats with two places at the hauler are the line boats)
  let base = g.op === 'set' ? G.set : G.haul;
  if (g.kind === 'line') base = g.op === 'set' ? G.set * g.hooksPer / 700 : G.haul * g.hooksPer;
  // the autoline runs at the machine's pace (LINE_KINDS.auto): the crew at the hauling port gaff the fish and mind the hook cleaner, more of
  // them do not pull it faster, but a tired or cold crew slows it
  if (g.auto) return g.hooksPer * 60 * (g.op === 'set' ? LINE_KINDS.auto.setH : LINE_KINDS.auto.haulH) * (1 + coldPen(H, hs)) / Math.min(1, T.eff);
  // the snow crab pots go through the portal's hauler and out over the stern chute at the machine's pace (POTS.sno set and haul), the crew
  // at the sorting table; a tired or cold crew slows it (H3a)
  if (g.sno){ const P = POTS.sno; return (g.op === 'set' ? P.set : P.haul) * (1 + coldPen(H, hs)) / Math.min(1, T.eff); }
  // (S5) the wrasse pots by hand: a pot's minutes, shared by the hands at the hauling station
  if (g.lep){ const P = POTS.lep; return (g.op === 'set' ? P.set : P.haul) * (1 + coldPen(H, hs)) / crewF; }
  const hand = g.op === 'haul' && !hasHauler(g.kind) ? G.hand : 1;
  const sort = g.op === 'haul' && g.kind === 'teine' && !workTeam('sort', 'sort').n ? 1.3 : 1;   // the haulers sort the crab by class themselves
  // the upgrades that take time off a unit, as shares of the base that add up (prinsipp 1 of docs/planer/oppgraderinger.md, upgSum): the
  // gaff's on a tub of line hauled (OPP1: the fish is easier to get aboard; not the nets, which are picked at the net table, nor the pots),
  // the hauler's tier on every unit hauled with it (OPP2), and the line setter's or the net chute's on every unit set (OPP2):
  // base × (1 − hauler − gaff), never (1 − hauler) × (1 − gaff)
  const up = g.op === 'haul' ? upgSum(g.kind === 'line' ? -hookX('haul') : 0, hand === 1 ? -haulerX(g.kind) : 0) : upgSum(-setterX(g.kind));
  return base * up * hand * sort * (1 + coldPen(H, hs)) / crewF;
}
// hdg: the course drawn on the chart; the gear goes out exactly there or not at all. Without it the string follows the course: the boat's own
// as she comes, or the one the plan laid (dir, plan2SetDir), which is the same with the game open and shut
function startSet(kind, spec, fishAfter, hdg, dir){
  const b = S.boat, pg = S.pgear, why = gearRules(kind, spec, b.pos, hdg, dir); if (why) return why;
  let n, km, s = {kind};
  if (kind === 'garn'){ const l = pg.nets.find(x => x.id === spec.nid); n = l.n; km = n * GEAR.garn.km; Object.assign(s, {mesh:l.mesh, ty:l.ty, lid:l.id, cond:l.cond, max:l.max}); }
  else if (kind === 'line'){ n = spec.n; km = lineKm(spec.lk, n * LINE_KINDS[spec.lk].hooks); { const L1 = isAuto(spec.lk) ? autoL() : careG().lines[spec.lk]; Object.assign(s, {lk:spec.lk, hooks:n * LINE_KINDS[spec.lk].hooks, cond:L1.cond, miss:L1.miss, bent:L1.bent, sharp:L1.sharp > 0}); } }
  else { n = spec.n; km = n * ((POTS[spec.pot] || {}).km || GEAR.teine.km); Object.assign(s, {pot:spec.pot, cond:careG().potc.cond}); const rg = !(POTS[spec.pot] || {}).sno && specRig(spec, b.pos); if (rg === 'kreps') s.kr = 1; else if (rg === 'hummer') s.hu = 1; }
  const dMin = isLepSet(s) ? 2 : 5, geo = hdg != null ? setGeomExact(b.pos, hdg, km, dMin) : setGeom(b.pos, dir != null ? dir : b.heading || 0, km, dMin); if (!geo) return [gL('Det er ikke plass til redskapet her. Prøv lenger ut.', 'There is no room for the gear here. Try further out.')];
  if (kind !== 'teine'){ const sn = snvBoatNear(geo.a, geo.b, S.t / 60); if (sn) return [sn]; }   // (10g-snurrevad.js)
  if (s.hu) hummerReg();   // (S4: signed up once the pots can go out, not before a set that is stopped; the independent check)
  if (isLepSet(s)) lepAgree();   // (S5: the open group's delivery agreement, the same way)
  // the gear leaves the deck as it goes over the side; it is reserved now
  if (kind === 'garn') pg.nets.splice(pg.nets.findIndex(x => x.id === spec.nid), 1);
  else if (kind === 'line' && isAuto(spec.lk)){ const L0 = autoL(pg), kg = n * LINE_KINDS.auto.baitKg, k = spec.bait && BAITS[spec.bait] && (baitOf(pg)[spec.bait] || 0) >= kg - 1e-9 ? spec.bait : baitPick(pg, kg);
    L0.n -= n; L0.baited = L0.n; baitOf(pg)[k] -= kg; s.bait = k; s.baitW = {[k]:n}; tripOf(b).baitKr += kg * (BAITS[k] || BAITS.makrell).kr; }
  else if (kind === 'line'){ const L0 = pg.lines[spec.lk], bt = btOf(L0), w = {}; let left = n;   // the tubs with the bait chosen first (the choice's bait group, else the remembered one), then the most common
    for (const k of [spec.bait, pg.baitPref].concat(Object.keys(bt).sort((x, y) => bt[y] - bt[x]))){ if (!k || !bt[k] || left <= 0) continue; const t = Math.min(bt[k], left); bt[k] -= t; w[k] = (w[k] || 0) + t; left -= t; }
    L0.n -= n; L0.baited -= n; s.baitW = w; for (const k in w) tripOf(b).baitKr += w[k] * LINE_KINDS[spec.lk].baitKg * (BAITS[k] || BAITS.makrell).kr; }
  else if (spec.pot === 'lep'){ pg.pots.lep -= n; const k = lepBait(n, spec.bait); if (k) s.bait = k; else s.nb = 1; }   // (S5: the crab pots' rig is not touched; the bait is taken as they are out, lepBaitUse. nb: without)
  else { const kg = n * potBaitKg(spec.pot), k = spec.bait && BAITS[spec.bait] && (baitOf(pg)[spec.bait] || 0) >= kg - 1e-9 ? spec.bait : baitPick(pg, kg); pg.pots[spec.pot] -= n; baitOf(pg)[k] -= kg; s.bait = k; if (!(POTS[spec.pot] || {}).sno) pg.potRig = s.kr ? 'kreps' : s.hu ? 'hummer' : 'krabbe'; tripOf(b).baitKr += kg * (BAITS[k] || BAITS.makrell).kr; tripOf(b).potBait = (tripOf(b).potBait || 0) + kg; }
  const heavy = pg.kits.heavy > 0; pg.kits.n--; if (heavy) pg.kits.heavy--;
  Object.assign(s, {n, heavy}); if (spec.fid) s.fid = spec.fid;
  if (hdg != null) b.heading = hdg;
  b.status = 'fishing'; b.fishUntil = null; b.deckStop = false; b.deckEnd = null;
  b.gop = {op:'set', kind, s, n, done:0, prog:0, a:geo.a, b:geo.b, fishAfter:fishAfter || 0, hooksPer:kind === 'line' ? LINE_KINDS[spec.lk].hooks : 0, auto:kind === 'line' && isAuto(spec.lk), sno:kind === 'teine' && !!(POTS[spec.pot] || {}).sno, lep:kind === 'teine' && spec.pot === 'lep', lead:endLines('set', kind, depthF(geo.a))};
  log('Setter ' + n + ' ' + unitName(kind, n, spec.lk) + '.', 'Setting ' + n + ' ' + unitName(kind, n, spec.lk) + '.');
  return null;
}
function startHaul(sid, reset, fishAfter){
  const b = S.boat, s = (S.sets || []).find(x => x.id === sid);
  if (!s || s.lost) return [gL('Finner ikke redskapet.', 'Cannot find the gear.')];
  if (s.vid !== S.cur) return [gL('Hvert fartøy trekker bare sitt eget redskap.', 'Each vessel hauls only its own gear.')];
  if (b.gop || b.kast || b.slep) return [gL('Redskapsarbeidet er allerede i gang.', 'Gear work is already going on.')];
  if (typeof mobWater === 'function' && mobWater()) return [gL('Mann over bord: få ' + S.mob.name + ' om bord først.', 'Man overboard: get ' + S.mob.name + ' aboard first.')];   // (14b-sikkerhet.js; Discord 08.12.2026)
  if (b.status !== 'idle' && b.status !== 'fishing') return [gL('Båten må ligge stille ved blåsa.', 'The boat must lie still at the buoy.')];
  const da = dist(b.pos, s.a), db = dist(b.pos, s.b); if (Math.min(da, db) > 0.3) return [gL('Gå helt inn til blåsa først.', 'Go right up to the buoy first.')];
  if (gearHands() < GEAR[s.kind].crewMin) return [gL('Garn krever minst to om bord: deg og én til, eller to fra mannskapet.', 'Nets need at least two aboard: you and one more, or two of the crew.') + crewBiOff()];
  if (s.kind === 'teine' && !isLepSet(s) && !hasHauler('teine')) return [gL('Teiner kan ikke trekkes for hånd. Du trenger en teinehaler.', 'Pots cannot be hauled by hand. You need a pot hauler.')];
  s.hauling = true; if (typeof DSB_ERRTRAP !== 'undefined') DSB_ERRTRAP.spor('hal-start');   // (steg 260 FS3: the trace, errtrap.js)
  const from = da <= db ? s.a : s.b, to = da <= db ? s.b : s.a;
  b.status = 'fishing'; b.fishUntil = null; b.deckStop = false; b.deckEnd = null;
  b.gop = {op:'haul', kind:s.kind, sid, n:s.n, done:0, prog:0, auto:s.kind === 'line' && isAuto(s.lk), sno:s.kind === 'teine' && !!(POTS[s.pot] || {}).sno, lep:isLepSet(s), a:{...from}, b:{...to}, reset:!!reset, fishAfter:fishAfter || 0, kg:0, rel:0, dead:0, hooksPer:s.kind === 'line' ? s.hooks / s.n : 0, soak:(S.t - s.tSet) / 60, sub:0, sl:HAUL_SLICES(s.kind, s.kind === 'line' ? s.hooks / s.n : 0), lead:endLines('haul', s.kind, s.depth || depthF(from)), thief:thiefOf(s)};
  log('Trekker ' + GEAR[s.kind].no.toLowerCase() + ': ' + s.n + ' ' + unitName(s.kind, s.n, s.lk) + ', sto ' + fmt(b.gop.soak, 0) + ' t.', 'Hauling ' + GEAR[s.kind].en.toLowerCase() + ': ' + s.n + ' ' + unitName(s.kind, s.n, s.lk) + ', soaked ' + fmt(b.gop.soak, 0) + ' h.');
  return null;
}
// the end lines on deep water (07.10.2026, for the Greenland halibut on 500-1000 m): before the first unit the dregg and the buoy line go
// down (about 60 m a minute) or come up (40 m a minute with a hauler, 25 by hand), both ends; nothing to speak of in shallow water
function endLines(op, kind, d){ if (kind === 'teine' || !(d > 150)) return 0; return Math.round(2 * d / (op === 'set' ? 60 : hasHauler(kind) ? 40 : 25)); }
// what takes fish off a line on the way up: sperm whales off Andøya follow the boats and strip the hooks (HI, rapport 2024-10), and the
// Greenland shark takes fish on the deep lines (a share of the catch, fixed for the haul)
function thiefOf(s){
  if (s.kind !== 'line' || !(s.depth > 300)) return null;
  const ll = natLL(setMid(s)), whale = ll.lat > 68.9 && ll.lat < 70 && ll.lon > 14.6 && ll.lon < 17.2;
  if (whale && Math.random() < 0.25) return {k:'hval', f:0.2 + Math.random() * 0.3};
  if (Math.random() < 0.08) return {k:'hakj', f:0.05 + Math.random() * 0.1};
  return null;
}
// the haul slows as the bleeding tub fills (tilbakemelding #30: «man får heller trekke saktere siden bløggekaret fylles opp»): the fish is
// bled as it comes over the rail and waits in the tub for the gutters, so from half a tub the string comes in slower, to a fifth of
// the pace at a full tub (where the haul stops, as before, until it is gutted and iced)
function haulSlow(g){
  if (!g || g.op !== 'haul') return 1;
  const f = deckPending() / Math.max(1, tubCap());
  return f <= 0.5 ? 1 : Math.max(0.2, 1 - (f - 0.5) * 1.6);
}
function gearOpMinute(H, W, hs){
  const b = S.boat, g = b.gop;
  if (gearHands() < GEAR[g.kind].crewMin){ gopAbort('crew'); return; }
  if (g.op === 'haul' && (holdLoad() >= capHold() - 0.01 || (holdLoad() >= capHold() - 0.06 && haulWaits(g) > 1))){ log('Lasten er full. Resten av redskapet står igjen.', 'The hold is full. The rest of the gear stays in the sea.'); if (typeof toast === 'function' && vSeen()) toast(gL('Lasten er full. Lever fangsten, og trekk resten av redskapet etterpå.', 'The hold is full. Land the catch, then haul the rest of the gear.')); gopAbort('full'); return; }
  // the catch of one unit comes aboard in slices as the string comes over the rail, not all at the end (tilbakemelding #30: «fisken
  // kommer om bord etter hvert, så man kan sløye underveis»): per 100 hooks on a line, in thirds on a net, a pot at once
  if (g.lead > 0){ g.lead--; b.v = 0.3; g.mv = null; return; }   // the end lines first
  if (g.op === 'haul' && typeof mobStop === 'function' && mobStop(g, W, hs)){ b.v = 0.3; g.mv = null; return; }   // a hand caught at the hauler: the crew stop it with its emergency stop (Ø11.7 SK4, 14b-sikkerhet.js)
  const step = haulSlow(g) / gopUnitMin(g, H, hs); g.prog += step;
  const SL = g.op === 'haul' ? g.sl || 1 : 1; g.sub = g.sub || 0;
  while (g.done < g.n && g.prog >= (g.sub + 1) / SL){
    // a hold that filled in this minute takes no more slices off the string: they stay in the sea with their fish (the next minute stops the haul)
    if (g.op === 'haul' && holdLoad() >= capHold() - 0.01){ g.prog = Math.min(g.prog, (g.sub + 1) / SL); break; }
    if (g.op === 'haul') haulUnit(g, H, SL);
    // the slice that filled the hold, with fish or crab still waiting for room, is not hauled yet: it stays in the sea with what waits
    // (also the last slice of the last unit, which else ended the haul and lost it)
    if (g.op === 'haul' && holdLoad() >= capHold() - 0.06 && haulWaits(g) > 1){ g.prog = Math.min(g.prog, (g.sub + 1) / SL); break; }
    g.sub++; if (g.sub >= SL){ g.sub = 0; g.prog -= 1; g.done++; }
  }
  const f = Math.min(1, (g.done + g.prog) / g.n); b.pos = {x:g.a.x + (g.b.x - g.a.x) * f, y:g.a.y + (g.b.y - g.a.y) * f};
  // the next minute's move along the string at this pace, so the chart and the 3D view run her slowly along it through the minute
  // instead of standing and then jumping a minute's way at once (tilbakemelding #99)
  const df = Math.min(1, f + (step > 0 && isFinite(step) ? step / g.n : 0)) - f; g.mv = {x:(g.b.x - g.a.x) * df, y:(g.b.y - g.a.y) * df, t:S.t};
  if (Math.hypot(g.b.x - g.a.x, g.b.y - g.a.y) > 1e-6) b.heading = Math.atan2(g.b.x - g.a.x, -(g.b.y - g.a.y));
  b.v = 2.5;
  // an ocean vessel's main engine along the string at the gear's pace (the autoline set at about 8 knots, hauled at under 2), on top of
  // her generators (05-vessels.js plantFuel; H2b 05.11.2026). The coast boats' gear work burns nothing, as before
  if (BOAT.plantLph) fuelUse(b, fuelLph(Math.hypot(g.mv.x, g.mv.y) / gridScale(b.pos) * 60 / NM, W) / 60);
  if (g.done >= g.n) (g.op === 'set' ? finishSet : finishHaul)(g, H);
}
function finishSet(g, H){
  const b = S.boat, s = Object.assign(g.s, {id:gid('s'), vid:S.cur, a:g.a, b:g.b, tSet:S.t, depth:Math.max(0, Math.round(depthF(setMid({a:g.a, b:g.b})))), acc:{}, dead:0, lost:null, rep:false, warn:0});
  // the species taken on purpose over the quota where she set (steg 161, V-B: read when the gear is set, 05-vessels.js setIntent)
  try { const ti = setIntent(setMid(s), H, s.kind); if (ti.length) s.ti = ti; } catch (e){}
  if (s.kind === 'line' && s.hooks && fjordLimits(setMid(s), H)?.hooks){
    const day = hookDay(H), pg = S.pgear;
    pg.fjordDay = {day, hooks:(pg.fjordDay?.day === day ? pg.fjordDay.hooks : 0) + s.hooks};
  }
  S.sets = S.sets || []; S.sets.push(s);
  if (isLepSet(s)) lepBaitUse(s);
  // the deck log's gear tab keeps every set, also after it is hauled (ui/06b-book-tabs.js)
  S.gearLog = S.gearLog || []; S.gearLog.push(gearLogEntry(s)); if (S.gearLog.length > 60) S.gearLog.shift();
  const auto = s.kind === 'line' && isAuto(s.lk), what = s.kind === 'garn' ? netN(s, s.n)[0] : auto ? s.n + ' ' + unitName('line', s.n, 'auto') + ' autoline (' + fmt(s.hooks, 0) + ' krok)' : s.kind === 'line' ? s.n + ' ' + (s.n === 1 ? 'stamp' : 'stamper') + ' ' + LINE_KINDS[s.lk].no.toLowerCase() : s.n + ' ' + POTS[s.pot].no.toLowerCase();
  const whatEn = s.kind === 'garn' ? netN(s, s.n)[1] : auto ? s.n + ' ' + unitName('line', s.n, 'auto') + ' of autoline (' + fmt(s.hooks, 0) + ' hooks)' : s.kind === 'line' ? s.n + ' ' + (s.n === 1 ? 'tub' : 'tubs') + ' of ' + LINE_KINDS[s.lk].en.toLowerCase() : s.n + ' ' + POTS[s.pot].en.toLowerCase();
  log('Satte ' + what + ' på ' + s.depth + ' m, ' + coordStr(setMid(s)) + '.', 'Set ' + whatEn + ' at ' + s.depth + ' m, ' + coordStr(setMid(s)) + '.', 'nav');
  // (steg 162: what is set where the quota is full and the species is most of the fish says so as it is set, V-B; a plan in its word, V-C)
  if (s.ti){ const w = tiWarn(s.ti), k = s.kind === 'garn' ? ['Garna', 'The nets'] : s.kind === 'line' ? ['Lina', 'The line'] : ['Teinene', 'The pots'];
    const no = w[0] + ' ' + k[0] + ' fisker etter det som gjaldt da ' + (s.kind === 'line' ? 'den' : 'de') + ' ble satt.', en = w[1] + ' ' + k[1] + ' fish' + (s.kind === 'line' ? 'es' : '') + ' by what held when ' + (s.kind === 'line' ? 'it was' : 'they were') + ' set.';
    log(no, en); if (typeof toast === 'function' && vSeen()) toast(S.lang === 'no' ? no : en, 8000); plan2TiSay(s.ti); }
  gopEnd(g);
}
// (the minute after the gear work stays: fish() ends it, or a plan turns it into jigging while it waits for the next haul, plan2Sea.
// Ending it at once sent the plan on too early, driftsplan2test S1. The screen does not call that minute jigging: gopAfter)
function gopEnd(g){ const b = S.boat; b.gop = null; b.v = 0; b.gopQuiet = true; b.fishUntil = S.t + (g.fishAfter || 0) * 60; }
// the minute after setting or hauling, before fish() ends it or a plan makes it jigging: not «Fisker»/«Jukser» (spilltest 3, F4)
function gopAfter(b = S.boat){ return b.status === 'fishing' && !!b.gopQuiet && !b.gop && b.fishUntil != null && b.fishUntil - S.t <= 1; }
// stop halfway: what is set stays in the sea as a shorter string, what is hauled is aboard
// units of a set that never went over the side, back aboard with their bait: tubs baited as they were, the autoline's bait to the freezer,
// the pots' bait to the store, nets as their own string
function gearUnset(s, n){
  const pg = S.pgear, fr = n / Math.max(1, s.n);
  if (s.kind === 'garn'){ pg.nets.push({id:n === s.n && s.lid ? s.lid : gid('n'), mesh:s.mesh, ty:s.ty, n, cond:s.cond == null ? 1 : s.cond, max:s.max == null ? 0.95 : s.max}); return; }
  const trip = tripOf();
  // startSet reserved the entire string. Only bait that went over the side is a shared expense.
  const undo = (k, kg) => { trip.baitKr = Math.max(0, (trip.baitKr || 0) - kg * (BAITS[k] || BAITS.makrell).kr); };
  careBack(s, n);
  if (s.kind === 'line' && !isAuto(s.lk)){
    const L0 = pg.lines[s.lk], bt = btOf(L0), w = s.baitW || {makrell:s.n}; L0.baited += n;
    // Cumulative rounding keeps the total exact even with several single tubs of different bait.
    let total = 0, returned = 0;
    for (const k of Object.keys(w)){
      total += w[k]; const t = Math.round(total * fr) - returned;
      if (t > 0){ bt[k] = (bt[k] || 0) + t; w[k] -= t; returned += t; undo(k, t * LINE_KINDS[s.lk].baitKg); }
    }
  } else {
    const k = s.bait || 'makrell', kg = n * (s.kind === 'line' ? LINE_KINDS.auto.baitKg : potBaitKg(s.pot));
    if (kg > 0){ baitOf(pg)[k] = (baitOf(pg)[k] || 0) + kg; undo(k, kg); }
    if (s.kind === 'line') autoL(pg);
    else if (kg > 0) trip.potBait = Math.max(0, (trip.potBait || 0) - kg);
  }
}
// how far the gear work has come, 0 to 1: the whole units done and the share of the one going out or coming in (the status strip's
// progress bar, ui/04-panels-instruments.js hudBar; Discord 14.12.2026: on a phone the player saw no progress and stopped the setting)
const gopFrac = g => { if (!g || !(g.n > 0)) return 0; const f = ((g.done || 0) + (g.prog || 0)) / g.n; return Number.isFinite(f) ? Math.max(0, Math.min(1, f)) : 0; };
function gopAbort(why){
  const b = S.boat, g = b.gop; if (!g) return;
  // where the work has come to on the string (gearOpMinute's own point), not where the boat is: a set or haul paused by an engine stop
  // and towed in to a quay was cut at the quay, and the rest of the string lay from the grounds over land (tilbakemelding #391)
  const point = f => ({x:g.a.x + (g.b.x - g.a.x) * f, y:g.a.y + (g.b.y - g.a.y) * f});
  let at = point(Math.min(1, (g.done + (g.prog || 0)) / Math.max(1, g.n)));
  if (g.op === 'set'){
    // Stopping a legal string across the fjord line may put its new middle
    // inside. Recover the excess through the ordinary gear and bait return.
    const line = g.s.kind === 'line';
    if (g.done && (line || (g.s.kind === 'garn' && netTy(g.s) !== 'breiflabb'))){
      const k = line ? 'hooks' : 'nets', per = line ? g.hooksPer : 1, H = S.t / 60;
      const cap = fjordLimits(setMid({a:g.a,b:at}), H)?.[k];
      if (cap && per > 0){
        const room = Math.max(0, Math.floor((cap - fjordUse(mySets(),H)[k])/per));
        if (g.done > room){
          g.done = room; at = point(room/g.n);
          log('Den avbrutte lenka havnet innenfor fjordlinja. Overskytende redskap er tatt om bord.', 'The shortened string fell inside the fjord line. Excess gear was brought back aboard.');
        }
      }
    }
    // what is set stays as a shorter string; what was not set yet comes back aboard with its bait (05.11.2026: it was lost before)
    if (g.done >= 1){ const s = g.s, rest = s.n - g.done; if (rest > 0) gearUnset(s, rest); g.n = g.done; s.n = g.done; if (s.kind === 'line') s.hooks = g.done * g.hooksPer; g.b = at; finishSet(g, S.t / 60); }
    // nothing went over the side: the gear, the buoy set, the bait on the hooks and in the pots all come back
    else { const pg = S.pgear, s = g.s; gearUnset(s, s.n); pg.kits.n++; if (s.heavy) pg.kits.heavy++;
      log('Setting avbrutt. Redskapet er tatt om bord igjen.', 'Setting stopped. The gear is back aboard.'); b.gop = null; }
  } else {
    const s = S.sets.find(x => x.id === g.sid);
    if (s && g.kg > 0) haulRecord(g, s, false);
    if (s) haulRest(g, s);   // what was off the string and not aboard goes back on it
    if (s && (g.done > 0 || g.sub > 0)) kvHaulKeep(g, s);   // what came aboard is a catch of its own (the coast guard's sample)
    if (s && g.done > 0 && g.done < s.n){ gearBack(s, g.done, wearNets(s, g), wearOf(s, g)); s.n -= g.done; if (s.kind === 'line') s.hooks = s.n * g.hooksPer; s.a = at; s.b = {...g.b}; }
    if (s) s.hauling = false;
    log('Trekkingen stoppet. ' + (s ? s.n + ' ' + unitName(s.kind, s.n, s.lk) + ' står igjen i sjøen.' : ''), 'Hauling stopped. ' + (s ? s.n + ' ' + unitName(s.kind, s.n, s.lk) + ' remain in the sea.' : ''));
    b.gop = null;
  }
  b.v = 0;
  if (why !== 'return' && why !== 'dock' && b.status === 'fishing'){ b.gopQuiet = true; b.fishUntil = S.t; }
}
// gear back on deck after hauling; nets with their condition
function gearBack(s, n, cond, W){
  const pg = S.pgear; careInit(pg);
  // Old saves may still count tubs baited by hand. Never carry that excess into a new haul.
  if (n > 0 && s.kind === 'line' && !isAuto(s.lk)) egnTrimBare(pg.lines[s.lk], s.lk);
  if (s.kind === 'garn'){ if (n > 0) pg.nets.push({id:s.lid && !pg.nets.some(l => l.id === s.lid) ? s.lid : gid('n'), mesh:s.mesh, ty:s.ty, n, cond:cond != null ? cond : s.cond, max:s.max == null ? 0.95 : s.max}); }
  else careBack(s, n, W);   // line and pots: condition averaged with what is aboard (10b-gearcare.js)
  if (n > 0 && (s.kind === 'garn' || s.kind === 'line')) achAdd('haul');   // «Garn eller line satt og trukket» (09f-merker.js)
}
// wear on a string of nets from one haul: more with a heavy catch, crab in the net, rough sea and long soaks; a worn net can go to pieces
function wearNets(s, g){
  if (s.kind !== 'garn') return null;
  const kgpn = (g.kg || 0) / Math.max(1, g.done), hs = hsAt(setMid(s), S.t / 60), crab = density('krabbe', setMid(s), S.t / 60) > 0.05 ? 1.3 : 1;
  const w = 0.05 * (1 + kgpn / 60) * (hs > 2 ? 1.4 : 1) * ((g.soak || 0) > 48 ? 1.5 : 1) * crab;
  return Math.max(0, Math.round((s.cond - w) * 100) / 100);
}
// the slices one unit is hauled in: a tub per 100 hooks (3 for a bank-line tub, 7 for haddock line), a net in thirds, a pot whole
const HAUL_SLICES = (kind, hooks) => kind === 'line' ? Math.max(1, Math.round(hooks / 100)) : kind === 'garn' ? 3 : 1;
// one slice of a unit (net, tub, pot) over the rail: its share of what the string has caught
function haulUnit(g, H, SL){
  const b = S.boat, s = S.sets.find(x => x.id === g.sid); if (!s) return;
  SL = SL || 1; const left = (s.n - g.done) * SL - (g.sub || 0), f = 1 / left, mid = setMid(s), hook = s.kind === 'line';
  (b.tripGear = b.tripGear || {})[s.kind] = S.t;
  for (const sp in s.acc){
    const A = s.acc[sp], kg = A.kg * f, n = A.n * f, ts = A.ts * f; A.kg -= kg; A.n -= n; A.ts -= ts; if (kg <= 0) continue;
    if (sp === 'krabbe'){ landCrabs(g, n, kg); continue; }
    if (sp === 'snokrabbe'){ landSno(g, n); continue; }   // the sorting on deck (10d-snokrabbe.js)
    // (steg 192) a monkfish net that stood into the anglerfish's closed season north of 62° N (§ 39) lets it go when it is hauled; the
    // cod nets keep theirs as bycatch (§ 44)
    if (sp === 'breiflabb' && soakKind(s) === 'brf' && brfClosed(mid, H)){ if (!g.brf39){ g.brf39 = 1; log('Breiflabben slippes ut: garnfiske etter breiflabb er forbudt nord for 62° N fra 20. desember til og med 20. mai (høstingsforskriften § 39).', 'The anglerfish is let go: net fishing for anglerfish is forbidden north of 62° N from 20 December to 20 May (høstingsforskriften § 39).'); } continue; }
    const age = kg > 0 ? S.t / 60 - ts / kg : 0;
    const fresh = soakFreshOf(soakKind(s), age, g.soak, soakWater(s, H)); (g.fq || (g.fq = {}))[sp] = fresh;
    if (g.thief){ const t = kg * g.thief.f; g.stolen = (g.stolen || 0) + t; if (!g.told){ g.told = true; log(g.thief.k === 'hval' ? 'Spermhvalen følger båten og tar fisk av lina.' : 'Håkjerring har tatt fisk av lina.', g.thief.k === 'hval' ? 'A sperm whale is following the boat and taking fish off the line.' : 'Greenland sharks have taken fish off the line.'); } g.kg += landFish(sp, kg - t, gearKey(s), s.mesh, mid, H, hook, fresh, g); continue; }
    g.kg += landFish(sp, kg, gearKey(s), s.mesh, mid, H, hook, fresh, g);
  }
  if (s.dead > 0){ const d = s.dead * f; s.dead -= d; g.dead += d; }
}
// What a haul has taken off the string and not yet got aboard lies on the haul itself (g.fa: kg a species, and the crabs counted in
// crabN and snoN; g.fn: the next fish's weight), the vessel's own, so two vessels hauling at once do not share it. When the haul stops
// (a full hold, the way home, the crew), haulRest puts it back on the gear: nothing is lost, and it comes up with the rest after the landing
function haulRest(g, s){
  const F = g.fa; if (!F || !s || !s.acc) return; g.fa = null; g.fn = null;
  const put = (sp, kg, n) => { const A = s.acc[sp] || (s.acc[sp] = {kg:0, n:0, ts:0}), tsk = A.kg > 0.01 ? A.ts / A.kg : S.t / 60; A.kg += kg; A.n += n; A.ts += kg * tsk; };
  for (const sp in F){ const kg = F[sp], P = SPECIES[sp]; if (!P || sp === 'krabbe' || sp === 'snokrabbe' || !(kg > 0.001)) continue; /* (the brown crab goes back as kilos, as the fish: MK2) */ const A = s.acc[sp]; put(sp, kg, A && A.kg > 0.01 ? kg * A.n / A.kg : 0); }
  for (const [k, sp] of [['crabN', 'krabbe'], ['snoN', 'snokrabbe']]){ const n = F[k]; if (!(n > 0.001)) continue; const A = s.acc[sp]; put(sp, n * (A && A.n > 0.01 && A.kg > 0 ? A.kg / A.n : 1), n); }   // (a kilo a crab when the string has none left to tell: haulUnit lands by the count)
}
// what waits on the haul for room: kg of fish, and the crabs still to be sorted
function haulWaits(g){ const F = g.fa; if (!F) return 0; let v = 0; for (const k in F) v += F[k] || 0; return v; }
// kg of one species from the gear becomes single fish of the sizes this gear takes; undersized and closed-season fish go back
function landFish(sp, kg, key, mesh, p, H, hook, fresh, g){
  if (sp === 'leppefisk') return landLep(kg, p, H, g);
  const G = g || S, acc = G.fa || (G.fa = {}), nx = G.fn || (G.fn = {}), rpk = roomPerKg(sp) || 1; let got = 0, room = capHold() - holdLoad();
  acc[sp] = (acc[sp] || 0) + kg;
  while (room > 0.01){
    if (!nx[sp]) nx[sp] = sampleSel(sp, key, mesh, p, H);
    if (acc[sp] < nx[sp]) break;
    const w = nx[sp]; acc[sp] -= w; nx[sp] = 0;
    if (g && KV47[sp]) kvSampleFish(g, sp, w, p);   // the coast guard's sample of the catch as it comes up: every fish, kept or let go (09j-kystvakt.js)
    if (letGo(sp, w, p, H)){ S.stats.released = (S.stats.released || 0) + 1; if (g) g.rel++; continue; }   // § 47 where the gear stood (02-species-gear.js)
    if (relLive(sp, w, String(key).split(':')[0], H)){ relNote(sp, w); if (g) g.rel++; continue; }   // (#341: alive over the quota)
    const k = Math.min(w, room / rpk); room -= k * rpk; addCatch(sp, k, clsOf(sp, w), hook, {fresh, how:String(key).split(':')[0]}); got += k;
    if (k < w) acc[sp] += w - k;   // the part of the last fish the hold had no room for is not aboard: it goes back with the rest (gopAbort)
    if (g){ const q = g.spKg || (g.spKg = {}); q[sp] = (q[sp] || 0) + k; }   // the haul's catch by species (the bycatch share in each catch, 09j-kystvakt.js)
    if (typeof window !== 'undefined' && vSeen()){ const cq = window.CATCHQ || (window.CATCHQ = []); if (cq.length < 30) cq.push({sp, kg:k, t:performance.now()}); }
  }
  return got;
}
// (S5) the wrasse one by one as the pots are emptied: its kind and length (lepDraw), § 8's sizes back into the sea (what the pots took
// before 20 October 20:00 is kept when they are hauled after it: soakHour takes none out of the season), and once the year's quota is
// aboard the rest too (§ 3); a kept one comes aboard alive at its kind's mean weight as the lot's class, so the
// price a kilo of the class pays its price a piece (SPECIES.leppefisk). g.lepN counts the haul's kinds kept, put back and over the quota
function landLep(kg, p, H, g){
  const G = g || S, acc = G.fa || (G.fa = {}); let got = 0, room = capHold() - holdLoad(); acc.leppefisk = (acc.leppefisk || 0) + kg;
  const L = g ? (g.lepN || (g.lepN = {k:[0, 0, 0], rel:0, over:0})) : null, q = quotaState();
  while (room > 0.01){
    const f = G.lf || (G.lf = lepDraw(p)); if (acc.leppefisk < f.w) break;
    if (f.ok && (q.lep || 0) < LEP.q && room < f.w) break;   // (a whole fish or none: a piece is a piece, and the rest waits on the haul)
    acc.leppefisk -= f.w; G.lf = null;
    if (!f.ok){ S.stats.released = (S.stats.released || 0) + 1; if (g){ g.rel++; L.rel++; } continue; }
    if ((q.lep || 0) >= LEP.q){ if (L) L.over++; continue; }
    const k = f.w; room -= k; addCatch('leppefisk', k, f.k, false, {fresh:100, how:'teine'}); got += k; q.lep = (q.lep || 0) + 1;
    if (L) L.k[f.k]++;
    if (g){ const sq = g.spKg || (g.spKg = {}); sq.leppefisk = (sq.leppefisk || 0) + k; }
    // (not into window.CATCHQ: the wrasse is drawn out of its pot by the pots' own work, view3d/10-gear.js lepWork)
  }
  return got;
}
// size selection: nets keep fish near the optimal length for the mesh (and big fish that tangle); hooks let the smallest go
function netLen(w){ return Math.pow(1000 * w / LW0[0], 1 / LW0[1]); }   // (the inverse of lwKg, 02-species-gear.js)
function retain(sp, key, mesh, w){
  if (key === 'garn' || key.startsWith('garn:')){ const L = netLen(w), Lo = 0.40 * mesh * (GK[sp] || 1), r = Math.exp(-0.5 * ((L - Lo) / (0.18 * Lo)) ** 2); return L > Lo ? Math.max(r, 0.35 * Math.exp(-(L - Lo) / (0.5 * Lo))) : r; }
  if (key === 'line:hyse') return sstep(0.35, 0.9, w);
  if (key === 'line:bank') return sstep(0.8, 2.2, w);
  if (key === 'line:auto') return sstep(0.5, 1.6, w);   // the autoline's hooks (size 12-13 EZ) between the haddock line's and the bank line's
  return 1;
}
function sampleSel(sp, key, mesh, p, H){ let w = 0; for (let i = 0; i < 24; i++){ w = sampleFish(sp, p, H); if (Math.random() < retain(sp, key, mesh, w)) return w; } return w; }
// king crab: sex, weight and damage are drawn as each comes up, and all of it is kept (west of 26° E it is forbidden to put king crab
// back, J-138-2026 § 5), in Råfisklaget's classes (SPECIES.krabbe.cls)
function landCrabs(g, n, kg){
  const F = g.fa || (g.fa = {}); F.crabN = (F.crabN || 0) + n; let room = capHold() - holdLoad();
  while (F.crabN >= 1 && room > 0.05){
    F.crabN -= 1;
    const fem = Math.random() < KC.fem, W = fem ? KC.wf : KC.wm, w = Math.max(0.3, Math.round(W[0] * Math.exp(W[1] * gauss(Math.random(), Math.random())) * 100) / 100);
    const hurt = !fem && Math.random() < KC.hurt, cls = fem ? 4 : hurt ? 5 : w >= 3.2 ? 0 : w >= 2.2 ? 1 : w >= 1.6 ? 2 : w >= 0.8 ? 3 : 6;
    const k = Math.min(w, room); room -= k; addCatch('krabbe', k, cls, false, {fresh:100, how:'teine'}); g.kg += k;
    if (typeof window !== 'undefined' && vSeen()){ const cq = window.CATCHQ || (window.CATCHQ = []); if (cq.length < 30) cq.push({sp:'krabbe', kg:k, t:performance.now()}); }
  }
  void kg;
}
// (#611) what is left on the haul below the next fish's weight when the last slice is aboard comes up as that fish by chance, the
// leftover over its weight, so a haul lands on average what the gear held. Before, it was dropped: a tub of bankline holds 4-12 kg of
// halibut and the fish are about 12 kg, so most single tubs came up empty
function haulLast(g, s, H){
  const F = g.fa, N = g.fn; if (!F || !N) return;
  for (const sp in F){ const kg = F[sp], w = N[sp]; if (!SPECIES[sp] || !(kg > 0.001) || !(w > kg) || Math.random() >= kg / w) continue;
    g.kg += landFish(sp, w - kg, gearKey(s), s.mesh, setMid(s), H, s.kind === 'line', (g.fq || {})[sp], g); }
}
// what a fair haul gives per unit for the gear and the soak: the crew's remark and the trip's line go by the same
function haulFair(s, g){ return (isLepSet(s) ? LPQ.fair * lepPart(s) : HEATG.fair[s.kind] || 1) * heatSoakShare(soakKind(s), g.soak || HEATG.T); }
// Only the final haul closes the entry. Keep fractional kilos until then, also across a save.
function haulRecord(g, s, final){
  const e = (S.gearLog || []).find(x => x.id === s.id);
  if (e){
    const kg = (e.partialKg || 0) + (g.kg || 0);
    if (final){ e.tHaul = S.t; e.kg = Math.round(kg); delete e.partialKg; }
    else e.partialKg = kg;
  }
  if (g.sno) return;
  const T = tripOf(), G = T.g || (T.g = {n:0, kg:0, fair:0, r:0, rL:0, r0:0, k:{}});
  const fair = haulFair(s, g);
  G.n++; G.kg += g.kg || 0; G.fair += fair * (final ? Math.max(1, g.n) : g.done || 0); G.k[s.kind] = 1;
  if (final && s.fx){ G.r += s.fx[0]; G.rL += s.fx[1]; G.r0 += s.fx[2]; }
}
function finishHaul(g, H){
  const b = S.boat, s = S.sets.find(x => x.id === g.sid); if (!s){ gopEnd(g); return; }
  haulLast(g, s, H);
  const W = wearOf(s, g), cond = W.cond;
  S.sets.splice(S.sets.indexOf(s), 1);
  haulRecord(g, s, true);
  kvHaulKeep(g, s);
  if (g.sno) snoHaulDone(g, s);
  let tore = W.tore || 0;
  if (s.kind === 'garn' && cond < 0.25){ const p = Math.min(1, 3 * (0.25 - cond) + (cond <= 0 ? 1 : 0)); for (let i = 0; i < s.n; i++) if (Math.random() < p) tore++; }
  const back = s.n - tore;
  if (s.tur) turHauled(s);   // found gear goes back to its owner (09g-turer.js)
  else { gearBack(s, back, cond, W); S.pgear.kits.n++; if (s.heavy) S.pgear.kits.heavy++; }
  const what = GEAR[s.kind].no.toLowerCase(), whatEn = GEAR[s.kind].en.toLowerCase();
  log('Trakk ' + what + ': ' + fmt(g.kg, 0) + ' kg, sto ' + fmt(g.soak, 0) + ' t' + (g.rel ? ', ' + g.rel + (s.kind === 'teine' ? (isLepSet(s) ? ' leppefisk satt ut igjen' : s.kr ? ' kreps og krabber satt ut igjen' : s.hu ? ' hummer og krabber satt ut igjen' : ' krabber satt ut igjen') : ' fisk sluppet') : '') + (g.dead >= 1 ? ', ' + Math.round(g.dead) + (isLepSet(s) ? ' døde leppefisk kastet' : ' døde krabber kastet') : '') + '.',
    'Hauled ' + whatEn + ': ' + fmt(g.kg, 0) + ' kg, soaked ' + fmt(g.soak, 0) + ' h' + (g.rel ? ', ' + g.rel + (s.kind === 'teine' ? (isLepSet(s) ? ' wrasse put back' : s.kr || s.hu ? ' lobsters and crabs put back' : ' crabs put back') : ' fish released') : '') + (g.dead >= 1 ? ', ' + Math.round(g.dead) + (isLepSet(s) ? ' dead wrasse thrown' : ' dead crabs thrown') : '') + '.');
  if (g.lepN){ const L = g.lepN, n = L.k[0] + L.k[1] + L.k[2], part = l => L.k.map((x, k) => x ? fmtC(x) + ' ' + (l ? LEP.en[k] : LEP.no[k].toLowerCase()) : '').filter(Boolean).join(', ');
    log('Leppefisk: ' + fmtC(n) + ' stk. beholdt' + (n ? ' (' + part(0) + ')' : '') + (L.rel ? ', ' + fmtC(L.rel) + ' satt ut (minstemål og maksmål, § 8)' : '') + (L.over ? ', ' + fmtC(L.over) + ' satt ut fordi kvoten er tatt' : '') + '. Kvoten: ' + fmtC(lepLeft()) + ' av ' + fmtC(LEP.q) + ' stk. igjen.',
      'Wrasse: ' + fmtC(n) + ' kept' + (n ? ' (' + part(1) + ')' : '') + (L.rel ? ', ' + fmtC(L.rel) + ' put back (the size limits, § 8)' : '') + (L.over ? ', ' + fmtC(L.over) + ' put back as the quota is taken' : '') + '. Quota: ' + fmtC(lepLeft()) + ' of ' + fmtC(LEP.q) + ' left.'); }
  // the crew remarks on a good or a poor haul (kg per unit against a fair haul for the gear)
  // (a wrasse pot's fair day is about a kilo, S5: LPQ.fair; half of it since 23.12.2026, lepPart)
  { const per = g.kg / Math.max(1, g.n); crewSay(null, per > haulFair(s, g) * 1.4 ? 'haulGood' : per < haulFair(s, g) * 0.35 ? 'haulBad' : null); }
  if (tore) log(tore + ' ' + unitName(s.kind, tore, s.lk) + (s.kind === 'garn' ? ' gikk i filler' : s.kind === 'line' ? ' gikk av' : ' gikk tapt') + '. ' + (tore === 1 ? 'Den' : 'De') + ' var for slitt.', tore + ' ' + unitName(s.kind, tore, s.lk) + (s.kind === 'garn' ? ' went to pieces' : s.kind === 'line' ? ' parted' : ' were lost') + '. ' + (tore === 1 ? 'It' : 'They') + ' was too worn.');
  else if (s.kind === 'garn' && cond < 0.35) log('Garna er slitt (' + Math.round(cond * 100) + ' %). Bøt dem før de går i filler.', 'The nets are worn (' + Math.round(cond * 100) + ' %). Mend them before they go to pieces.');
  // the catch mark: kilos per line, per net and per pot (tilbakemelding #33). Nets joined into a string fish as one net, and a line of
  // several tubs as one line, so those count the string; each pot is its own. Its colour is the haul per unit against a fair one
  // (08.10.2026: per unit for all three, a tub, a net and a pot, with the soak; the colour is the haul against a usual one for that soak, HEATG)
  { const kgu = g.kg / Math.max(1, s.n), soak = Math.round(g.soak || 0), fair = (HEATG.fair[s.kind] || 1) * heatSoakShare(soakKind(s), soak || HEATG.T);
    S.marks.push({x:setMid(s).x, y:setMid(s).y, t:S.t, kgph:0, g:s.kind, kgu:Math.round(kgu * 10) / 10, soak, q:Math.round(kgu / fair * 100) / 100, lf:luck()}); if (S.marks.length > 80) S.marks.shift(); }
  // set the same gear again where it stood (line has to be baited in port first)
  if (g.reset && back > 0 && (s.kind !== 'line' || isAuto(s.lk))){
    const spec = s.kind === 'garn' ? {nid:S.pgear.nets[S.pgear.nets.length - 1].id} : s.kind === 'line' ? {lk:s.lk, n:back, bait:s.bait} : {pot:s.pot, n:back, kr:!!s.kr, hu:!!s.hu}; if (s.fid) spec.fid = s.fid;   // (the pots go out again as they were set, for the Norway lobster or the crab, S6)
    // back to where the string started, and out again along the same line
    b.gop = null; b.pos = {...s.a}; b.heading = Math.atan2(s.b.x - s.a.x, -(s.b.y - s.a.y));
    const why = startSet(s.kind, spec, g.fishAfter);
    if (why){ log(why[0], why[0]); gopEnd(g); }
    return;
  }
  gopEnd(g);
}

// ---- a station on a route or the standing plan: haul what stands here and set it again, or set new gear if nothing stands here.
// (Before 17.11.2026 a gale in the forecast, over 17 m/s within 36 hours, brought the gear home instead of setting it again on the coast;
// Jonas: «Ingen vindgrense på fiskeredskaper». An ocean vessel keeps her lying-to limit, which is the ship's, not the gear's.)
// n: how many units the standing plan's field wants (06g-plan2.js); a string of nets longer than that is split, a shorter one goes as it is
// the string of nets a visit takes: of the kind it names when there is one aboard, of the size asked for, else the smallest that is
// larger (it is split), else the largest (planFjord asks too, 06g-plan2.js: the plan and the setting must mean the same string)
function cycleNet(nets, want, n){ const ok = x => !want || (x.mesh === want.mesh && netTy(x) === netTy(want)), L = nets.filter(ok).length ? nets.filter(ok) : nets;
  return n ? L.find(x => x.n === n) || L.filter(x => x.n > n).sort((a, c) => a.n - c.n)[0] || L.slice().sort((a, c) => c.n - a.n)[0] : L[0]; }
function cycleSpec(kind, want, n, q){   // (q: the plan's field, for the monkfish's closed season, 06g-plan2.js p2BrfNets)
  const pg = S.pgear;
  if (kind === 'garn'){ let l = cycleNet(q && !want ? p2BrfNets(pg.nets, q, S.t / 60) : pg.nets, want, n);
    if (l && n && l.n > n && splitNets(l.id, n)) l = pg.nets[pg.nets.length - 1];
    return l ? {nid:l.id} : null; }
  // all the baited tubs of the kind go out, those with the bait the station named first (startSet)
  if (kind === 'line' && autoL(pg)){ const L0 = autoL(pg), m = Math.min(n || L0.n, L0.n); if (m < 1) return null; const sp = {lk:'auto', n:m}; if (want && want.bait && BAITS[want.bait]) sp.bait = want.bait; return sp; }
  if (kind === 'line'){ const lk = want && want.lk && pg.lines[want.lk] && pg.lines[want.lk].baited ? want.lk : pg.lines.hyse.baited ? 'hyse' : 'bank'; if (!pg.lines[lk].baited) return null;
    const sp = {lk, n:n ? Math.min(n, pg.lines[lk].baited) : pg.lines[lk].baited}; if (want && want.bait && (btOf(pg.lines[lk])[want.bait] || 0) > 0) sp.bait = want.bait; return sp; }
  // (S5) the wrasse pots again as they were, while the season and the quota let them (gearRules says why not)
  if (want && want.pot === 'lep'){ const m = Math.min(n || LEP_LENKE, lepAboard(pg), LEP_LENKE); return m > 0 ? {pot:'lep', n:m} : null; }
  const pot = potK(), pb = potBaitKg(pot), B = baitOf(pg), bk = want && want.bait && (B[want.bait] || 0) >= pb ? want.bait : null, k = Math.min(pg.pots[pot] || 0, Math.floor((bk ? B[bk] : Math.max(...Object.values(B), 0)) / pb + 1e-9));
  const m = Math.min(n ? Math.min(n, k) : k, POTS[pot].sno ? SNOC.lenke : Infinity);   // (a snow crab string is 200 pots)
  // (S6, S4: the rig the choice named, else the last one chosen, where it can go out; never on the snow crab vessel's pots)
  const rg = POTS[pot].sno ? null : want && (want.kr != null || want.hu != null) ? specRig(want) : potRig();
  return m > 0 ? Object.assign({pot, n:m}, bk ? {bait:bk} : {}, rg === 'kreps' ? {kr:true} : rg === 'hummer' ? {hu:true} : {}) : null;
}
function gearCycle(w, fishAfter){
  const a = w.act, b = S.boat, H = S.t / 60;
  // (an ocean vessel's autoline stands hours, not days, and she works it in a gale: only a storm over her lying-to limit in the coming
  // twelve hours where she is keeps her from setting again, 05-vessels.js windLim; H2c)
  let gale = false; if (BOAT.cls === 'hav'){ for (let k = 0; k <= 12; k += 3) if (windAt(H + k, w) > windLim()) gale = true; }
  // the standing plan names its field (a.fid) and what the visit is for (a.only: 'haul' or 'set'); a visit with nothing to do says so and goes on
  // (a string on no place of the plan is named by itself, a.old, 'set:' and its id, plan2OldAt)
  const s = a.old ? mySets().find(x => 'set:' + x.id === a.old) : (a.fid && (mySets().find(x => x.fid === a.fid && !x.found) || (a.only !== 'set' && mySets().find(x => x.fid === a.fid)))) || mySets().find(x => x.kind === a.kind && segDist(w, x.a, x.b) < 0.5 && (!a.fid || !x.fid));
  if (s && a.only === 'set') return [gL('Redskapet står allerede på plassen.', 'The gear already stands at the place.')];
  if (!s && a.only === 'haul') return [gL('Fant ikke redskapet på plassen.', 'Found no gear at the place.')];
  if (s){ b.pos = dist(b.pos, s.a) <= dist(b.pos, s.b) ? {...s.a} : {...s.b}; const why = startHaul(s.id, (a.kind !== 'line' || isAuto(s.lk)) && !gale && !a.final, fishAfter); if (!why && gale) log('Kuling i varselet. Tar redskapet med hjem.', 'A gale in the forecast. Taking the gear home.'); return why; }
  if (!s && !rigKindOk(a.kind)) return rigWrong(a.kind);
  if (gale) return [gL('Kuling i varselet. Setter ikke ut redskap nå.', 'A gale in the forecast. Not setting gear now.')];
  const spec = cycleSpec(a.kind, a.spec && (a.kind === 'garn' ? {mesh:(S.pgear.nets.find(l => l.id === a.spec.nid) || {}).mesh, ty:(S.pgear.nets.find(l => l.id === a.spec.nid) || {}).ty} : a.spec), a.n, a.fid && S.ops ? (S.ops.places || []).find(x => x.id === a.fid) : null);
  if (!spec) return [gL('Ikke noe ' + GEAR[a.kind].no.toLowerCase() + ' klart om bord.', 'No ' + GEAR[a.kind].en.toLowerCase() + ' ready aboard.')];
  if (a.fid) spec.fid = a.fid;
  return startSet(a.kind, spec, fishAfter, a.hdg != null ? a.hdg : undefined, a.dir != null ? a.dir : undefined);   // (Driftsplan 2: the string's heading from the chart's card, 03g-planmap.js)
}
// what the standing plan needs before it leaves: two aboard for nets, bait for the pots (bought at the plant), line baited
function opsGearNeeds(o){
  const acts = (o.wps || []).filter(w => w.act).map(w => w.act.kind), pg = S.pgear, p = portById(S.boat.port), miss = [];
  if (!acts.length || !pg) return null;
  if (acts.includes('garn') && gearHands() < 2) miss.push(gL('garn krever to om bord', 'nets need two aboard'));
  { const n = (o.wps || []).filter(w => w.act && w.act.only === 'set').length; if (n > pg.kits.n) miss.push(gL('for få blåsesett om bord (' + pg.kits.n + ' av ' + n + ')', 'too few buoy sets aboard (' + pg.kits.n + ' of ' + n + ')')); }
  if (acts.includes('teine')){ const k = BAITS[pg.baitPref] ? pg.baitPref : 'makrell', need = potsAboard(pg) * potBaitKg(potK()) - (baitOf(pg)[k] || 0); if (need > 0 && p && p.mottak){ const kg = Math.ceil(need), c = kg * BAITS[k].kr; if (c <= spendable()){ book('agn', -c, 'Agn til teinene', 'Bait for the pots'); baitOf(pg)[k] = (baitOf(pg)[k] || 0) + kg; } } }
  if (acts.includes('line') && !pg.lines.hyse.baited && !pg.lines.bank.baited && !autoL(pg) && !mySets().some(s => s.kind === 'line')) miss.push(gL('lina er ikke egnet', 'the line is not baited'));
  return miss.length ? miss : null;
}
// after a standing-plan landing: the hauled line goes to the baiting shed so it is ready for the next trip
function opsGearAfter(){
  const pg = S.pgear, p = portById(S.boat.port); if (!pg) return;
  for (const lk of ['hyse', 'bank']){ const un = pg.lines[lk].n - pg.lines[lk].baited; if (un <= 0) continue;
    if (egnPort(p)) egnOrder(lk, un); else egnSelf(lk, un); }   // with the remembered bait (baitPref)
}

// the points a string of nets or line fishes at (#611): its length in pieces of at most 0.9 km, at most eight (a stock cell is 2 km)
function setPts(s){ const dx = s.b.x - s.a.x, dy = s.b.y - s.a.y, n = Math.max(1, Math.min(8, Math.ceil(Math.hypot(dx, dy) / 0.9)));
  return Array.from({length:n}, (_, i) => ({x:s.a.x + dx * (i + 0.5) / n, y:s.a.y + dy * (i + 0.5) / n})); }
// ---- in the sea, every hour: catch, losses, weather and deadlines (company level)
function soakHour(s, H){
  const a = (S.t - s.tSet) / 60, mid = setMid(s), acc = s.acc; let tot = 0;
  // fx: what the hour gave, without the luck, and without the luck and the fishing down where it stands, for the trip's line (Ø8b S2); in
  // the pots all of it, what is thinned out within their reach too (stockNear, #1137)
  const add = (sp, kg, n) => { const A = acc[sp] || (acc[sp] = {kg:0, n:0, ts:0}); A.kg += kg; A.n += n; A.ts += kg * H;
    const fx = s.fx || (s.fx = [0, 0, 0]), lk = luck(sp), sd = SPECIES[sp].shell ? stockDev(mid, sp) * stockNear(mid, sp) : SPECIES[sp].stk ? stockDev(mid, sp) : dv0 != null ? dv0 : (dv0 = stockDev(mid)); fx[0] += kg; fx[1] += kg / lk; fx[2] += kg / lk / sd; };
  let dv0 = null;   // (the common stock's share where it stands, once an hour)
  if (s.kind === 'teine' && POTS[s.pot] && POTS[s.pot].sno) return snoSoak(s, H);   // the snow crab (10d-snokrabbe.js)
  // (S5) the wrasse pots: the wrasse alone (§ 9: a crab that walks in goes back, and is not kept on the gear), only in the season where
  // they stand, filling the pot's room in pieces; after two days they start to die in the pots as the crab does
  if (isLepSet(s)){ const P = POTS.lep, nIn = (acc.leppefisk || {}).n || 0;
    const lam = lepOpen(mid, H) ? LPQ.q * lepPart(s) * KC.q * GEAR.teine.q * 30 * s.n * P.f * density('leppefisk', mid, H) * luck('leppefisk') * soakPot(a) * stockNear(mid, 'leppefisk') * Math.max(0, 1 - nIn / (P.cap * s.n * haillCap())) * potQ(s) : 0;
    // (bait or nb on a string set since 23.12.2026; one from before has neither, and fishes as it did)
    const M = lepMix(mid), mw = M.w, lb = lam * (s.nb ? LEP_NB : 1), up = s.bait || s.nb ? lepUp(s.depth) : 1; if (lb > 0){ add('leppefisk', lb * up * mw, lb * up); tot += lb * up * mw; s.dead += lb * (1 - up); if (!s.dry) takeStock(mid, lb * M.kw, 'leppefisk'); }   // (the kinds' mean weight where they stand: landLep takes them out by it; the stock loses what is kept, the rest goes back alive)
    if (soakDie(a) > 0 && acc.leppefisk && acc.leppefisk.n > 0){ const fr = soakDie(a), K = acc.leppefisk; s.dead += K.n * fr; K.n *= 1 - fr; K.kg *= 1 - fr; K.ts *= 1 - fr; }
    return tot; }
  if (s.kind === 'teine'){
    const P = POTS[s.pot], cap = P.cap * s.n * haillCap(), g = soakPot(a), nIn = ((acc.krabbe || {}).n || 0) + TK.room * ((acc.taskekrabbe || {}).n || 0) + KR.room * ((acc.sjokreps || {}).n || 0) + HU.room * ((acc.hummer || {}).n || 0), A = {n:nIn};   // (both crabs fill the pots, the brown crab by its smaller size, MK2; the Norway lobster by its, S6)
    // (stockNear, #1137: the pots thin out what is within their reach, more than the map shows round them)
    const cf = s.kr ? KR.crab : s.hu ? HU.crab : 1;   // (the pots rigged for the Norway lobster take less crab, S6; for the lobster as many, S4)
    const lam = cf * KC.q * GEAR.teine.q * 30 * s.n * P.f * density('krabbe', mid, H) * luck('krabbe') * baitF(s.bait || 'makrell', 'krabbe') * g * stockNear(mid, 'krabbe') * Math.max(0, 1 - A.n / cap) * potQ(s);
    const mw = KC.mean;
    if (lam > 0){ add('krabbe', lam * mw, lam); tot += lam * mw; takeStock(mid, lam * mw, 'krabbe'); }
    // the brown crab (MK2): the same pots and bait, its own place (fkAvail from the notes) and weight; sorted by size as it comes up (landFish)
    { const T = SPECIES.taskekrabbe, lt = cf * TK.q * GEAR.teine.q * 30 * s.n * P.f * density('taskekrabbe', mid, H) * luck('taskekrabbe') * baitF(s.bait || 'makrell', 'krabbe') * g * stockNear(mid, 'taskekrabbe') * Math.max(0, 1 - A.n / cap) * potQ(s);
      if (lt > 0){ add('taskekrabbe', lt * T.size[0], lt); tot += lt * T.size[0]; if (!s.dry) takeStock(mid, lt * T.size[0], 'taskekrabbe'); } }
    // the Norway lobster (S6): only in the pots rigged for it, where and as deep as it lives (density, krepsAv), with the same bait
    if (s.kr){ const T = SPECIES.sjokreps, lk = KR.q * GEAR.teine.q * 30 * s.n * P.f * density('sjokreps', mid, H) * luck('sjokreps') * baitF(s.bait || 'makrell', 'krabbe') * g * stockNear(mid, 'sjokreps') * Math.max(0, 1 - A.n / cap) * potQ(s);
      if (lk > 0){ add('sjokreps', lk * T.size[0], lk); tot += lk * T.size[0]; if (!s.dry) takeStock(mid, lk * T.size[0], 'sjokreps'); } }
    // the lobster (S4): only in the pots set for it and in its season where they stand (after it they take none, and what comes up then goes back, letGo, § 12)
    if (s.hu && hummerOpen(mid, H)){ const T = SPECIES.hummer, lh = HU.q * GEAR.teine.q * 30 * s.n * P.f * density('hummer', mid, H) * luck('hummer') * baitF(s.bait || 'makrell', 'krabbe') * g * stockNear(mid, 'hummer') * Math.max(0, 1 - A.n / cap) * potQ(s);
      if (lh > 0){ add('hummer', lh * T.size[0], lh); tot += lh * T.size[0]; if (!s.dry) takeStock(mid, lh * T.size[0], 'hummer'); } }
    // (the fish in the pots get the haill as the crab does: «+100 % fiskelykke på alle arter», 06.11.2026; it was left out here)
    // (and they are the sea's: taken from the stock as the nets' are, without the haill's extra, step 103; before, they were taken from nothing)
    let fsh = 0; for (const sp in SELQ.teine){ const r = 30 * GEAR.teine.q * s.n * SELQ.teine[sp] * density(sp, mid, H) * luck(sp) * g; if (r > 0){ add(sp, r, r / SPECIES[sp].size[0]); if (!SPECIES[sp].stk) fsh += r; else if (!s.dry) takeStock(mid, r, sp); } }
    if (fsh > 0 && !s.dry) takeStock(mid, fsh);
    // after two days the crab starts to die in the pots
    for (const ck of ['krabbe', 'taskekrabbe', 'sjokreps', 'hummer']) if (soakDie(a) > 0 && acc[ck] && acc[ck].n > 0){ const fr = soakDie(a), K = acc[ck]; s.dead += K.n * fr; K.n *= 1 - fr; K.kg *= 1 - fr; K.ts *= 1 - fr; }
    return tot;
  }
  const key = gearKey(s), sel = SELQ[key], G = GEAR[s.kind];
  const nNow = Object.values(acc).reduce((q, x) => q + x.n, 0), kgNow = Object.values(acc).reduce((q, x) => q + x.kg, 0);
  const hc = haillCap(), f = s.kind === 'line' ? SOAK.line.k * Math.exp(-a / SOAK.line.tau) * Math.max(0, 1 - nNow / (s.hooks * 0.35 * hc)) : SOAK[soakKind(s)].k * Math.exp(-a / SOAK[soakKind(s)].tau) * Math.max(0, 1 - kgNow / ((G.cap || 80) * s.n * hc));   // (the monkfish net its own curve, soakKind, steg 192)   // (the room grows with the haill, haillCap)
  const units = s.kind === 'line' ? s.hooks / 100 : s.n, cond = s.kind === 'garn' ? 0.5 + 0.5 * (s.cond || 1) : s.kind === 'line' ? lineQ(s) : 1;
  // a line's bait: the tubs' kinds weighed by how many (an old set without them: makrell, as the old bait)
  const bw = s.kind === 'line' ? (s.baitW || {makrell:s.n}) : null, bwN = bw ? Object.values(bw).reduce((a, v) => a + v, 0) || 1 : 1, lineB = sp => { if (!bw) return 1; let v = 0; for (const k in bw) v += bw[k] * baitF(k, sp); return v / bwN; };
  let gen = 0;   // a species with its own stock layer (the Greenland halibut, stk) is taken from that, the rest from the common one
  // the fish up and down in the water through the day (gearVertF, 03f-fiske.js): bottom gear takes more by day, the floating net by night
  const qA = key === 'line:auto' ? AUTOQ : 1;
  // the migrating skrei swims and meets a cod net far more often than the resident cod (ERS 2024-2026, cod nets 15-21 m: median 72 kg of cod
  // a net in March against 4 in October-January); only the cod in a bottom net, by the share of the cod here that is skrei (skreiShare)
  const skN = key === 'garn' && G.skrei ? 1 + G.skrei * skreiShare(mid, H) : 1;
  // (#611) the fish along the whole string, and the stock taken where it stands: a string of ten tubs is 4.5 km, and read at its middle
  // it fished 2.25 km from where the echo sounder was read, and took a whole set from one cell of the Greenland halibut's layer
  const pts = setPts(s), pq = pts.map(denPlace), T = denTime(H), den = sp => { let v = 0; for (const q of pq) if (q) v += denSp(sp, q, H, T); return v / pts.length; }, take = (kg, sp) => { for (const q of pts) takeStock(q, kg / pts.length, sp); };
  for (const sp in sel){ const r = 30 * G.q * qA * (sp === 'torsk' ? skN : 1) * units * sel[sp] * den(sp) * luck(sp) * lineB(sp) * f * cond * gearVertF(sp, key, mid, H); if (r > 0){ add(sp, r, r / SPECIES[sp].size[0]); tot += r; if (!SPECIES[sp].stk) gen += r; else if (!s.dry) take(r, sp); } }
  if (!s.dry && gen > 0) take(gen);
  // amphipods (marflo) and hagfish eat what hangs dead in the gear after the first day
  const loss = soakEat(soakKind(s), a);
  if (loss > 0) for (const sp in acc){ const A = acc[sp]; A.kg *= 1 - loss; A.n *= 1 - loss; A.ts *= 1 - loss; }
  return tot;
}
// (OB1, Jonas 09.11.2026: «Jeg tror ikke den trebåten skal kunne holde på med krabbeteiner. Det har den åpenbart ikke plass til») a boat
// whose datasheet has no pots (rigs: the wooden boat and the skiff since OB1) keeps nothing of them from a save made before, and the player
// loses nothing: once none of her pots are in the sea or being worked, the pots aboard go ashore in port and are paid back at their new
// price (a pot repair waiting is cancelled and paid back), and what belongs to the pots and no longer fits her (the pot hauler with its
// tiers, the crab tank: fit.rig) comes off at the next yard she lies at, paid back at what it cost (as finishJob pays back a fitting that does
// not suit the boat). Run for every vessel at boot (ui/11-boot.js) and every game hour (gearHour). Returns the kroner paid back.
// (OB16, valg 25 A: the same for the pots over what her deck holds, gearMax.teine, potsOver: those aboard over it go ashore in port,
// paid back; the hauler and the tank stay)
function potsOver(type = S.boat && S.boat.type, pg = S.pgear, sets = mySets()){ const V = VESSELS[type]; if (!V || !pg || !pg.pots) return 0;
  const k = (V.pot && POTS[V.pot]) ? V.pot : 'big', aboard = pg.pots[k] || 0, out = sets.filter(s => s.kind === 'teine' && !isLepSet(s)).reduce((a, s) => a + (s.n || 0), 0);
  return Math.max(0, Math.min(aboard, aboard + out - ((V.gearMax || {}).teine || 0))); }
// (S5) the wrasse pots aboard over what she has room for (lepCap), with those in the sea
function lepOver(type = S.boat && S.boat.type, pg = S.pgear, sets = mySets()){ const a = lepAboard(pg); return a ? Math.max(0, Math.min(a, a + lepInSea(sets) - lepCap(type))) : 0; }
function lepUnfit(){ const b = S.boat, pg = S.pgear; if (!b || b.status !== 'port' || (b.gop && b.gop.lep)) return 0; const n = lepOver(); if (!n) return 0;
  const sum = POTS.lep.price * n; pg.pots.lep -= n; book('redskap', sum, 'Leppefiskteiner tatt i land', 'Wrasse pots taken ashore');
  log('«' + S.boatName + '» har plass til ' + lepCap() + ' leppefiskteiner. ' + n + ' er tatt i land og kjøpt tilbake til full pris, ' + kr(sum) + '.', 'The «' + S.boatName + '» has room for ' + lepCap() + ' wrasse pots. ' + n + ' were taken ashore and bought back at the full price, ' + kr(sum) + '.');
  return sum; }
function potsUnfit(){
  const b = S.boat, V = b && VESSELS[b.type], pg = S.pgear; if (!V || b.status !== 'port') return 0;
  const lb = lepUnfit();   // (S5: the wrasse pots have their own room, also on the boats without crab pots)
  if (!rigNoRoom('teine')){ if (b.gop && b.gop.kind === 'teine') return 0; const n = potsOver(); if (!n) return 0;
    const k = (V.pot && POTS[V.pot]) ? V.pot : 'big', sum = POTS[k].price * n; pg.pots[k] -= n; book('redskap', sum, 'Teiner tatt i land', 'Pots taken ashore');
    log('«' + S.boatName + '» har plass til ' + V.gearMax.teine + ' teiner på dekk. ' + n + ' teiner er tatt i land og kjøpt tilbake til full pris, ' + kr(sum) + '.', 'The «' + S.boatName + '» has room for ' + V.gearMax.teine + ' pots on deck. ' + n + ' pots were taken ashore and bought back at the full price, ' + kr(sum) + '.');
    return sum + lb; }
  if (mySets().some(s => s.kind === 'teine' && !isLepSet(s)) || (b.gop && b.gop.kind === 'teine' && !b.gop.lep)) return lb;
  let back = lb;
  if (pg && pg.pots){ let sum = 0, n = 0; for (const k in pg.pots) if (k !== 'lep' && pg.pots[k] > 0){ n += pg.pots[k]; sum += (POTS[k] || POTS.big).price * pg.pots[k]; pg.pots[k] = 0; }
    for (const j of (S.jobs || []).filter(x => x.kind === 'pr')){ careJobCancel(j); S.jobs.splice(S.jobs.indexOf(j), 1); }
    if (n){ book('redskap', sum, 'Teiner tatt i land', 'Pots taken ashore'); back += sum;
      log('«' + S.boatName + '» har ikke plass til teiner. ' + n + ' teiner er tatt i land og kjøpt tilbake til full pris, ' + kr(sum) + '.', 'The «' + S.boatName + '» has no room for pots. ' + n + ' pots were taken ashore and bought back at the full price, ' + kr(sum) + '.'); } }
  if (!portServices(portById(b.port), berthKind(b)).verft) return back;
  const off = [];
  for (const k of Object.keys(S.equip || {})){ const E = EQUIP[k]; if (!S.equip[k] || !E || E.of || !(E.fit && E.fit.rig) || equipFits(k, b.type)) continue;
    let sum = (E.price || 0) * (E.multi ? +S.equip[k] || 0 : 1);
    if (E.lvk && EQUIP[E.lvk] && EQUIP[E.lvk].tiers){ for (let i = 1; i < equipLv(E.lvk, S.equip, null); i++) sum += EQUIP[E.lvk].tiers[i].kr; delete S.equip[E.lvk]; }
    S.equip[k] = E.multi ? 0 : false; off.push(E.name); back += sum; book('redskap', sum, 'Tilbakebetalt: ' + E.name.no, 'Paid back: ' + E.name.en); }
  if (off.length){ applyVessel(); const nm = l => off.map(x => lc1(x[l])).join(l === 'no' ? ' og ' : ' and ');
    log('Verftet tok av ' + nm('no') + ', som ikke passer «' + S.boatName + '», og betalte tilbake det det kostet.', 'The yard took off the ' + nm('en') + ', which does not suit the «' + S.boatName + '», and paid back what it cost.'); }
  return back;
}
function gearHour(H){
  // (only the vessels in port whose datasheet has no pots, or with more pots aboard than her deck holds, are bound, so the hour costs
  // nothing on the others, also in a long catchUp; potsUnfit counts those in the sea too)
  for (const v of S.fleet || []){ const bt = v.id === S.cur ? S.boat : v.boat, pg = vget(v, 'pgear');
    if (bt && bt.status === 'port' && (rigNoRoom('teine', bt.type) || (pg && pg.pots && (potsOver(bt.type, pg, mySets(v.id)) > 0 || lepOver(bt.type, pg, mySets(v.id)) > 0)))) onVessel(v, potsUnfit); }
  if (!S.sets || !S.sets.length) return;
  for (const s of S.sets.slice()){
    if (s.lost){ if (s.drift) gearDriftHour(s, H); continue; }
    if (s.hauling) continue;
    soakHour(s, H);
    const a = (S.t - s.tSet) / 60, mid = setMid(s), hs = hsAt(mid, H), shallow = depthF(mid) < 20 ? 1.3 : 0.8, kf = {garn:1, line:0.6, teine:0.8}[s.kind];
    // loss per hour: small in ordinary weather, real in a storm (about 15 % over a day at 5 m seas); heavy anchors hold better
    // (H3b, H3c) a snow crab string, 5 km on 250-350 m with a heavy anchor and a buoy at each end, is far less at the mercy of the sea at
    // the surface than the coast's gear (SNOC.lossF, an assumption); the drift ice is its great risk (HI 2023-51, snoIceHour below)
    const p = ((0.0002 + 0.008 * sstep(2.5, 5, hs) * shallow * kf) * (s.heavy ? 0.35 : 1) + (s.kind === 'garn' ? 0.001 * sstep(0.25, 0.45, tideRate(H)) : 0)) * ((POTS[s.pot] || {}).sno ? SNOC.lossF : 1);
    const r = Math.random(), what = GEAR[s.kind].no.toLowerCase(), whatEn = GEAR[s.kind].en.toLowerCase();
    if (r < p){
      const cf = 0.2 + 0.8 * (s.cond != null ? s.cond : 1), val = (s.kind === 'garn' ? (NETTY[netTy(s)] || NETTY.bunn).price : s.kind === 'line' ? (isAuto(s.lk) ? AUTOLENKE_KR : (LINE_KINDS[s.lk] || LINE_KINDS.hyse).price) : (POTS[s.pot] || POTS.big).price) * s.n * cf + GPRICE.kit + (s.heavy ? GPRICE.heavy : 0);
      gearAdrift(s, val);
      // (steg 183) the anchors let go and the set drifts with its pole buoys (gearDriftHour); a radar can find it (radarGearScan). With no
      // radar in the company the player hears what was said before; with one, that it can be looked for (høstingsforskriften § 69: whoever loses gear
      // has a duty to search for it, and reports it to the Coast Guard at once if it cannot be taken up)
      const rk = fleetRadar();   // (any of the company's boats with a radar can find it: radarGearScan runs for each)
      setLog(s, 'Mistet ' + what + ' (' + s.n + ' ' + unitName(s.kind, s.n, s.lk) + ') i været. Tapt redskap skal meldes til Kystvakten.', 'Lost ' + whatEn + ' (' + s.n + ' ' + unitName(s.kind, s.n, s.lk) + ') in the weather. Lost gear must be reported to the Coast Guard.');
      if (rk) msg(gL('Redskap', 'Gear'), 'Dreggene har sluppet, og ' + what + ' driver i været. Let etter bøyestengene med radaren; de holder seg oppe i rundt ' + GDRIFT.life / 24 + ' døgn. Finner du ikke redskapet, skal tapet meldes til Kystvakten under Om bord.', 'The anchors have let go, and the ' + whatEn + ' is drifting in the weather. Look for the pole buoys with the radar; they stay up for about ' + GDRIFT.life / 24 + ' days. If you cannot find the gear, the loss must be reported to the Coast Guard under Aboard.');
      else msg(gL('Redskap', 'Gear'), 'Blåsene er borte, og ' + what + ' er tapt. Meld tapt redskap til Kystvakten under Om bord.', 'The buoys are gone and the ' + whatEn + ' is lost. Report the lost gear to the Coast Guard under Aboard.');
      continue;
    }
    if (r < p * 2.5){
      if (s.kind === 'garn'){ s.cond = Math.max(0, Math.round((s.cond - 0.1 - Math.random() * 0.15) * 100) / 100); setLog(s, 'Været har gjort skade på garna.', 'The weather has damaged the nets.'); }
      else if (s.kind === 'teine' && s.n > 1){ const k = Math.max(1, Math.round(s.n * (0.1 + Math.random() * 0.2))); s.n -= k; setLog(s, 'Været har revet løs ' + k + ' teiner.', 'The weather has torn loose ' + k + ' pots.'); }
    }
    // deadlines
    if (s.kind === 'teine' && (POTS[s.pot] || {}).sno){ if (snoIceHour(s, H)) continue; snoTend(s, a, mid); continue; }   // the drift ice over it (H3c); the snow crab lives in the pot; §§ 18 and 25 instead
    // (S5) J-246-2025 § 18: wrasse pots are tended every day but Sundays and holidays (the game asks it after 26 hours, Sundays too)
    if (isLepSet(s) && a >= 26 && !(s.warn & 8)){ s.warn |= 8; setLog(s, 'Leppefiskteinene har stått i over et døgn. De skal røktes hver dag, unntatt søndager og helligdager (§ 18).', 'The wrasse pots have stood for over a day. They must be tended every day but Sundays and holidays (§ 18).'); }
    if (a >= (soakKind(s) === 'brf' ? 96 : 48) && !(s.warn & 1)){ s.warn |= 1; if (soakKind(s) === 'brf') setLog(s, 'Breiflabbgarna har stått i fire døgn. De skal røktes minst hver fjerde dag.', 'The monkfish nets have stood for four days. They must be tended at least every fourth day.'); else setLog(s, s.kind === 'teine' ? 'Teinene har stått i to døgn. Krabben begynner å dø.' : 'Redskapet har stått i to døgn. Fisken blir dårlig.', s.kind === 'teine' ? 'The pots have stood for two days. The crab is starting to die.' : 'The gear has stood for two days. The fish is spoiling.'); }
    // the Greenland halibut's gear on the edge is tended at least every other day (Høstingsforskriften § 18; Fiskeridirektoratet's
    // information on the fishery in 2026)
    if (a >= 48 && s.kind !== 'teine' && s.depth > 300 && !(s.warn & 4)){ s.warn |= 4; msg('Fiskeridirektoratet', 'Påminnelse: garn og line på blåkveitefeltene skal røktes minst annenhver dag. ' + GEAR[s.kind].no + ' ved ' + coordStr(mid) + ' har stått i to døgn.', 'Reminder: nets and line on the Greenland halibut grounds must be tended at least every other day. The ' + GEAR[s.kind].en.toLowerCase() + ' at ' + coordStr(mid) + ' has stood for two days.'); }
    if (a >= 96 && s.kind !== 'teine' && !(s.warn & 2)){ s.warn |= 2; msg('Fiskeridirektoratet', 'Påminnelse: garn og line for kveite og breiflabb skal røktes minst hver fjerde dag. ' + GEAR[s.kind].no + ' ved ' + coordStr(mid) + ' har stått i ' + fmt(a / 24, 0) + ' døgn.', 'Reminder: nets and line for halibut and monkfish must be tended at least every fourth day. ' + GEAR[s.kind].en + ' at ' + coordStr(mid) + ' has stood for ' + fmt(a / 24, 0) + ' days.'); }
  }
  // shore work that is ready: a message to the vessel
  for (const v of S.fleet || []) onVessel(v, () => { for (const j of (S.pgear && S.pgear.shore) || []) if (!j.told && S.t >= j.ready){ j.told = true; msg(j.kind === 'egn' ? gL('Egnebua', 'The baiting shed') : gL('Bøteriet', 'The net loft'), (j.kind === 'egn' ? j.n + ' stamper er egnet og klare i ' : 'Garna er bøtet og klare i ') + portById(j.port).name + '.', (j.kind === 'egn' ? j.n + ' tubs are baited and ready at ' : 'The nets are mended and ready at ') + portById(j.port).name + '.'); } });
}
// ---- gear that drifts (steg 183, R3 of docs/planer/radar.md) ----
// Before 02.12.2026 gear the weather took was lost where it stood. Now its anchors let go and it drifts with its pole buoys: the wind on
// the buoys and the gear (lee, a share of the wind's speed, the anchors dragging) and the current (cur, a share of curAt) for life game
// hours, until the buoys are pulled under and it is lost for good. A radar finds it (radarGearScan, core/12r-radar.js); without one it is
// lost as before. While it drifts it stays lost (s.lost, the report button, the map's mark where it stood: the last known position the
// report gives, § 69 e), its drifting ends in s.drift. The figures are estimates (CLAUDE.md: starting values): nets or a line dragging
// their anchors go with about 1 % of the wind (a free buoy about 3-4 %), the current carries the gear on the bottom about half its speed.
// The drift ice's cut (snoIceHour, 10d-snokrabbe.js) leaves the string on the bottom without its buoys: nothing for a radar to find.
const GDRIFT = {lee:0.01, cur:0.5, life:48, tangle:0.1};
// one step of the drift (pure): the ends a, b (grid km), W the wind (m/s) from wd degrees on the grid, c the current (m/s, grid x east and
// y south), h hours; gs the grid's scale. null where an end would come onto land (it stops there: aground or caught)
function gearDriftStep(a, b, W, wd, c, h, land, gs){
  gs = gs || 1; const to = (wd + 180) * Math.PI / 180, k = 3.6 * h * gs;
  const dx = (Math.sin(to) * GDRIFT.lee * W + GDRIFT.cur * ((c && c.x) || 0)) * k, dy = (-Math.cos(to) * GDRIFT.lee * W + GDRIFT.cur * ((c && c.y) || 0)) * k;
  const a2 = {x:a.x + dx, y:a.y + dy}, b2 = {x:b.x + dx, y:b.y + dy};
  let L = false; try { L = !!(land(a2) || land(b2)); } catch (e){ L = true; } return L ? null : {a:a2, b:b2, km:Math.hypot(dx, dy) / gs};
}
// the weather has taken the set: lost (as before: the gear log, the trip's common cost kr) and adrift from where it stood
function gearAdrift(s, kr){
  s.lost = S.t; { const e = (S.gearLog || []).find(x => x.id === s.id); if (e) e.lost = S.t; }
  const v = vesselById(s.vid); if (v) tripAdd(vget(v, 'boat'), 'lostKr', Math.round(kr));   // the gear lost is a common cost of nets, lines and pots (oppgjørsavtalene §§ 1, 3, 19)
  s.drift = {t0:S.t, a:{x:s.a.x, y:s.a.y}, b:{x:s.b.x, y:s.b.y}, km:0, kr:Math.round(kr)};
}
// how many hours more a radar can find it, at least one
const driftLeft = s => Math.max(1, Math.round(GDRIFT.life - (S.t - s.drift.t0) / 60));
// an hour of the drift (gearHour), or its end after GDRIFT.life hours; land: radarLandCore by default
function gearDriftHour(s, H, land){
  const D = s.drift; if (!D) return;
  if (S.t - D.t0 >= GDRIFT.life * 60){ delete s.drift;
    setLog(s, 'Bøyestengene fra ' + GEAR[s.kind].no.toLowerCase() + ' er ikke å se lenger. Redskapet er tapt.', 'The pole buoys of the ' + GEAR[s.kind].en.toLowerCase() + ' are no longer to be seen. The gear is lost.'); return; }
  const m = {x:(D.a.x + D.b.x) / 2, y:(D.a.y + D.b.y) / 2}; let W = 0, wd = 0, c = null;
  try { W = windAt(H, m); wd = windDir(H, m) - gridGamma(m); c = curAt(m, H); } catch (e){ return; }
  // (the land as the radar reads it: the coast with detail where its pack is in, else the national core's 200 m; isLand throws where a
  // pack with detail is not in, and the set may drift out of what is loaded round the boats)
  const st = gearDriftStep(D.a, D.b, W, wd, c, 1, land || radarLandCore, gridScale(m)); if (!st) return;
  D.a = st.a; D.b = st.b; D.km += st.km;
}
// a radar of kind k has found the set adrift: gear in the sea again where it drifted to, tangled a little (the nets), the loss taken off
// the trip it was put on if that trip is still going, and the player told where it lies
function gearFound(s, k){
  const D = s.drift; if (!D) return; const from = setMid(s);
  s.a = D.a; s.b = D.b; s.lost = null; s.found = S.t; delete s.drift;
  { const e = (S.gearLog || []).find(x => x.id === s.id); if (e) e.lost = null; }
  try { s.depth = Math.max(0, Math.round(depthF(setMid(s)))); } catch (e){ /* the depth stays */ }
  if (s.kind === 'garn' && s.cond != null) s.cond = Math.max(0, Math.round((s.cond - GDRIFT.tangle) * 100) / 100);
  const v = vesselById(s.vid), b = v && vget(v, 'boat'), T = b && b.trip; if (T && T.t0 <= D.t0 && T.lostKr) T.lostKr = Math.max(0, T.lostKr - (D.kr || 0));
  const to = setMid(s), km = Math.hypot(to.x - from.x, to.y - from.y) / gridScale(to), at = typeof coordStr === 'function' ? coordStr(to) : to.x.toFixed(2) + ', ' + to.y.toFixed(2), what = GEAR[s.kind].no.toLowerCase(), whatEn = GEAR[s.kind].en.toLowerCase();
  setLog(s, 'Radaren fant bøyestengene: ' + what + ' har drevet ' + fmtC(km, 1) + ' km og ligger ved ' + at + '.', 'The radar found the pole buoys: the ' + whatEn + ' has drifted ' + fmtC(km, 1) + ' km and lies at ' + at + '.');
  // (which boat found it, whose it is, and who fetches it: the owner's plan when it is on, plan2Old in 06g-plan2.js)
  const own = v ? vget(v, 'boatName') : '', me = S.boatName, same = s.vid === S.cur, O = v && vget(v, 'ops'), L1 = s.kind === 'line', on = !!(O && O.on && !O.held);
  msg(gL('Redskap', 'Gear'), 'Radaren har funnet bøyestengene' + (same ? '' : ' til «' + own + '». Det var «' + me + '» som så dem') + '. ' + GEAR[s.kind].no + ' har drevet ' + fmtC(km, 1) + ' km fra der ' + (L1 ? 'den' : 'de') + ' sto, og ligger ved ' + at + '. ' + (on ? '«' + own + '» henter ' + (L1 ? 'den' : 'dem') + ' på neste tur når sjøen tillater det.' : O ? 'Driftsplanen for «' + own + '» er av, så ingen henter ' + (L1 ? 'den' : 'dem') + '. Slå den på, eller trekk selv før været tar ' + (L1 ? 'den' : 'dem') + ' igjen.' : 'Trekk før været tar ' + (L1 ? 'den' : 'dem') + ' igjen.'),
    'The radar has found the pole buoys' + (same ? '' : ' of «' + own + '». It was «' + me + '» that saw them') + '. The ' + whatEn + ' drifted ' + fmtC(km, 1) + ' km from where ' + (L1 ? 'it' : 'they') + ' stood, and lie' + (L1 ? 's' : '') + ' at ' + at + '. ' + (on ? '«' + own + '» fetches ' + (L1 ? 'it' : 'them') + ' on the next trip when the sea allows it.' : O ? 'The plan of «' + own + '» is off, so nobody fetches ' + (L1 ? 'it' : 'them') + '. Switch it on, or haul before the weather takes ' + (L1 ? 'it' : 'them') + ' again.' : 'Haul before the weather takes ' + (L1 ? 'it' : 'them') + ' again.'));
}
function reportLost(sid){
  const s = (S.sets || []).find(x => x.id === sid); if (!s || !s.lost) return false;
  S.sets.splice(S.sets.indexOf(s), 1);
  msg('Kystvakten', 'Takk. Tapt redskap er registrert: ' + GEAR[s.kind].no.toLowerCase() + ', ' + s.n + ' ' + unitName(s.kind, s.n, s.lk) + ', sist ved ' + coordStr(setMid(s)) + '. Det tas med i Fiskeridirektoratets opprenskning.', 'Thank you. Lost gear registered: ' + GEAR[s.kind].en.toLowerCase() + ', ' + s.n + ' ' + unitName(s.kind, s.n, s.lk) + ', last at ' + coordStr(setMid(s)) + '. It goes into the Directorate of Fisheries’ clean-up.');
  return true;
}

const nMax = l => l.max == null ? 0.95 : l.max;
function netMended(l){ l.cond = nMax(l); l.max = Math.max(CARE.ceilMin, careRound(nMax(l) - CARE.ceil.garn)); }   // mended to its ceiling, which drops a little each time
// ---- in port: baiting at the shed or by the crew, mending by the crew or at the net loft in Finnsnes
const egnPort = p => !!(p && p.mottak);          // assumed: a baiting shed at the fish plants (not checked)
const botPort = p => !!(p && p.id === 'finnsnes');
// bait: the kind the tubs get (Jonas 20.10.2026: the player picks it when baiting); without one the remembered kind (baitPref), as for the
// standing plan's baiting after a landing (opsGearAfter). A bait named is remembered for next time. The shed sells the bait it uses
const egnFee = (lk, n, bait) => n * LINE_KINDS[lk].egn + n * LINE_KINDS[lk].baitKg * (BAITS[bait] || BAITS.makrell).kr;
function egnOrder(lk, n, bait){
  const b = S.boat, pg = S.pgear, p = portById(b.port), L0 = pg.lines[lk], free = bait ? L0.n - L0.baited : egnFreeAuto(L0); if (!bait && free >= 1) n = Math.min(n, free);
  if (b.status !== 'port' || !egnPort(p)) return [gL('Det er ingen egnebu her.', 'There is no baiting shed here.')];
  if (n < 1 || free < n) return [gL('Du har ikke så mange uegnede stamper om bord.', 'You do not have that many unbaited tubs aboard.')];
  const bk = BAITS[bait] ? bait : BAITS[pg.baitPref] ? pg.baitPref : 'makrell', fee = egnFee(lk, n, bk); if (fee > spendable()) return [gL('Ikke nok penger.', 'Not enough money.')];
  book('agn', -fee, 'Egning i egnebua', 'Baiting at the shed'); tripAdd(b, 'egnKr', n * LINE_KINDS[lk].egn); egnTake(L0, lk, n); if (BAITS[bait]) pg.baitPref = bait;   // the bait is counted when the line is set
  const busy = pg.shore.filter(j => j.kind === 'egn' && j.port === b.port && j.ready > S.t).reduce((a, j) => Math.max(a, j.ready), S.t);
  const ready = Math.max(S.t, busy) + 180 + n * 20;
  pg.shore.push({kind:'egn', port:b.port, lk, n, ready, fee, bait:bk});
  log('Leverte ' + n + ' stamper til egnebua i ' + p.name + ', ' + kr(fee) + '. Klar ca. kl. ' + hm(ready / 60) + '.', 'Left ' + n + ' tubs at the baiting shed in ' + p.name + ', ' + kr(fee) + '. Ready at about ' + hm(ready / 60) + '.');
  return null;
}
// the hands that bait or strip, as baiting counts them: two aboard twice as fast as one, three two and a half times (Jonas 07.10.2026,
// tilbakemelding #28), each further hand half a tub more
function egnHands(){ const hands = handsAboard(); return {hands, eff:egnCoop(hands) * teamEff(crewAboard(), meAboard(), 'line')}; }
const egnCoop = k => k <= 2 ? k : 2 + 0.5 * (k - 2);
// the hours to tell the player: no more can work the tubs than there are tubs and places (13-work.js jobPlaces), so a job for all
// hands (h) takes longer when fewer can get at it; the job itself keeps h as its work and paces by those on it
const egnShown = (n, h) => { const all = handsAboard(), T = (BOAT.stations && BOAT.stations.table) || 1, k = Math.min(all, clamp(Math.round(n || 1), 1, T + 1)); return k > 0 && k < all ? Math.round(h * egnCoop(all) / egnCoop(k) * 10) / 10 : h; };
const egnHours = (lk, n, eff) => Math.round(n * LINE_KINDS[lk].hooks / (GPRICE.egnRate * eff) * 10) / 10;
const stripHours = (lk, n, eff) => Math.max(0.1, Math.round(n * LINE_KINDS[lk].hooks / (GPRICE.egnRate * eff) / 3 * 10) / 10);   // a third of the baiting
// L.bare: the unbaited tubs the player keeps bare, also those a pending crew job has taken off deck, as older code and saves count
// them: calling a job off then gives them back without touching L.bare, also after a rollback. How many a job took stands in one
// place only, on the job (j.returnBare), and a finished job takes its own count off L.bare whatever else is going on.
// egnOut: the tubs kept bare that are out with the jobs in the queue. It only reads. Jobs from older saves carry no count: together
// they hold the excess of L.bare over the unbaited tubs on deck (at most their own tubs), not shared out between them.
function egnOut(L, lk){
  const js = (S.jobs || []).filter(j => j.kind === 'egn' && j.lk === lk), known = js.reduce((a, j) => a + (j.returnBare || 0), 0);
  return known + Math.min(js.reduce((a, j) => a + (j.returnBare == null ? j.n : 0), 0), Math.max(0, (L.bare || 0) - Math.max(0, L.n - L.baited) - known));
}
// Before something that changes the tubs on deck (a haul, a purchase, new baiting, tubs back from the shed), which would hide what
// the older jobs hold: write it on them, newest first (as this code takes free tubs first and the bare ones last, and as a finished
// older job takes what the ones still queued leave), and drop an excess nothing accounts for. Only with the queue whole (as many
// baiting jobs as lots of tubs off deck): jobs done in the same minute are all off the queue before the first is finished (05-vessels.js).
function egnTrimBare(L, lk, skip){   // (skip: a job just queued, its tubs still on deck)
  const un = Math.max(0, L.n - L.baited), js = (S.jobs || []).filter(j => j.kind === 'egn' && j.lk === lk && j !== skip);
  if (js.length !== ((S.pgear && S.pgear.shore) || []).filter(x => x.kind === 'egnself' && x.lk === lk).length) return;
  let out = js.reduce((a, j) => a + (j.returnBare || 0), 0), left = Math.max(0, (L.bare || 0) - un - out);
  for (const j of js.slice().reverse()) if (j.returnBare == null){ j.returnBare = Math.min(j.n, left); left -= j.returnBare; out += j.returnBare; }
  if ((L.bare || 0) > un + out) L.bare = un + out;
}
// The shed's baiting, after payment: free tubs first, and the bare ones it takes are bare no more (it cannot be called off).
function egnTake(L, lk, n){
  egnTrimBare(L, lk);
  L.bare = Math.max(0, (L.bare || 0) - Math.max(0, n - egnFreeAuto(L)));
  L.n -= n;
}
// the tubs kept bare that are on deck now: L.bare less those out with a pending crew job (a copy, as the plan's, carries them already)
function egnDeckBare(L0){
  const pg = S && S.pgear, lk = pg && pg.lines && ['hyse', 'bank'].find(k => pg.lines[k] === L0), un = Math.max(0, L0.n - L0.baited);
  return clamp((L0.bare || 0) - (lk ? egnOut(L0, lk) : 0), 0, un);
}
// the unbaited tubs the crew may bait by itself (no bait named): not those the player stripped and asked to keep bare (stripSelf)
const egnFreeAuto = L0 => Math.max(0, L0.n - L0.baited - egnDeckBare(L0));
function egnSelf(lk, n, bait, own){
  const b = S.boat, pg = S.pgear, L0 = pg.lines[lk], auto = !bait;
  if (b.status !== 'port' && !seaWork()) return [gL('Lina egnes i havn, eller av mannskapet på sjøen.', 'The line is baited in port, or by the crew at sea.')];
  const free = auto ? egnFreeAuto(L0) : L0.n - L0.baited; if (auto && free >= 1) n = Math.min(n, free);
  if (n < 1 || free < n) return [gL('Du har ikke så mange uegnede stamper om bord.', 'You do not have that many unbaited tubs aboard.')];
  const kg = n * LINE_KINDS[lk].baitKg, B = baitOf(pg);
  if (bait && !BAITS[bait]) return [gL('Ukjent agn.', 'Unknown bait.')];
  const bk = bait ? ((B[bait] || 0) >= kg - 1e-9 ? bait : null) : baitPick(pg, kg);
  if (!bk) return bait ? [gL(n + (n === 1 ? ' stamp trenger ' : ' stamper trenger ') + fmt(kg, 0) + ' kg ' + BAITS[bait].no.toLowerCase() + ', og du har ' + fmt(B[bait] || 0, 0) + ' kg.', n + (n === 1 ? ' tub needs ' : ' tubs need ') + fmt(kg, 0) + ' kg of ' + BAITS[bait].en.toLowerCase() + ', and you have ' + fmt(B[bait] || 0, 0) + ' kg.')]
    : [gL('Du trenger ' + fmt(kg, 0) + ' kg agn av samme slag.', 'You need ' + fmt(kg, 0) + ' kg of bait of one kind.')];
  const {hands, eff} = egnHands(); if (!hands) return [gL('Ingen om bord kan egne.', 'Nobody aboard can bait.')];
  const h = egnHours(lk, n, eff);
  const job = {kind:'egn', lk, n, h, bait:bk, returnBare:0, no:'Egne ' + n + ' stamper med ' + BAITS[bk].no.toLowerCase(), en:'Bait ' + n + ' tubs with ' + BAITS[bk].en.toLowerCase()};
  if (!queueJob(job)) return [gL('Verkstedkøen er full.', 'The work queue is full.')];
  if (!own){ egnTrimBare(L0, lk, job); job.returnBare = Math.max(0, n - egnFreeAuto(L0)); }   // (the tubs just stripped are its own: none of them bare)
  B[bk] -= kg; L0.n -= n; pg.shore.push({kind:'egnself', lk, n, bait:bk}); if (bait) pg.baitPref = bait;
  log('Egner ' + n + ' stamper med ' + BAITS[bk].no.toLowerCase() + ', ca. ' + fmt(egnShown(n, h), 1) + ' t.', 'Baiting ' + n + ' tubs with ' + BAITS[bk].en.toLowerCase() + ', about ' + fmt(egnShown(n, h), 1) + ' h.');
  return null;
}
// taking the bait off baited tubs (Jonas 20.10.2026: «Det må nesten også være mulig å fjerne agn om man ønsker å bruke noe annet som agn om man
// ønsker å fiske en annen art»): the crew strips the hooks, in a third of the time baiting them takes, and the old bait is thrown away. As
// with baiting the tubs are off the deck while it is done (pg.shore 'stripself'), and they come back unbaited. then: a bait to bait them
// with as soon as they are clean (egnSelf), or nothing to keep them bare (the crew's own baiting then leaves them, egnFreeAuto)
function stripSelf(lk, bait, n, then){
  const b = S.boat, pg = S.pgear, L0 = pg && pg.lines[lk]; n = Math.round(n || 0);
  if (!L0) return [gL('Ukjent line.', 'Unknown line.')];
  if (b.status !== 'port' && !seaWork()) return [gL('Agnet tas av i havn, eller av mannskapet på sjøen.', 'The bait is taken off in port, or by the crew at sea.')];
  const bt = btOf(L0);
  if (!BAITS[bait] || n < 1 || (bt[bait] || 0) < n) return [gL('Du har ikke så mange stamper egnet med ' + (BAITS[bait] ? BAITS[bait].no.toLowerCase() : '?') + ' om bord.', 'You do not have that many tubs baited with ' + (BAITS[bait] ? BAITS[bait].en.toLowerCase() : '?') + ' aboard.')];
  const {hands, eff} = egnHands(); if (!hands) return [gL('Ingen om bord kan ta av agnet.', 'Nobody aboard can take the bait off.')];
  const h = stripHours(lk, n, eff), nx = then && BAITS[then] ? then : null;
  if (!queueJob({kind:'strip', lk, bait, n, h, then:nx, no:'Rense ' + n + ' stamper for ' + BAITS[bait].no.toLowerCase(), en:'Strip ' + n + ' tubs of ' + BAITS[bait].en.toLowerCase()})) return [gL('Verkstedkøen er full.', 'The work queue is full.')];
  bt[bait] -= n; L0.baited -= n; L0.n -= n; pg.shore.push({kind:'stripself', lk, n, bait});
  if (nx) pg.baitPref = nx;
  log('Tar agnet av ' + n + ' stamper (' + BAITS[bait].no.toLowerCase() + '), ca. ' + fmt(egnShown(n, h), 1) + ' t.', 'Taking the bait off ' + n + ' tubs (' + BAITS[bait].en.toLowerCase() + '), about ' + fmt(egnShown(n, h), 1) + ' h.');
  return null;
}
function mendSelf(nid){
  const b = S.boat, pg = S.pgear, l = pg.nets.find(x => x.id === nid);
  if (b.status !== 'port' && !seaWork()) return [gL('Garn bøtes i havn, eller av mannskapet på sjøen.', 'Nets are mended in port, or by the crew at sea.')];
  if (!l || l.cond >= nMax(l) - 0.05) return [gL('Garna trenger ikke bøting.', 'The nets do not need mending.')];
  const hands = handsAboard(), eff = hands * teamEff(crewAboard(), meAboard(), 'garn'); if (!hands) return [gL('Ingen om bord kan bøte.', 'Nobody aboard can mend.')];
  const h = Math.round(l.n * (nMax(l) - l.cond) / 0.25 * 0.5 / eff * 10) / 10;
  if (!queueJob({kind:'mend', nid, h, no:'Bøte ' + l.n + ' garn', en:'Mend ' + l.n + ' nets'})) return [gL('Verkstedkøen er full.', 'The work queue is full.')];
  pg.nets.splice(pg.nets.indexOf(l), 1); pg.shore.push({kind:'mendself', lenke:l});
  log('Bøter ' + l.n + ' garn selv, ca. ' + fmt(h, 1) + ' t.', 'Mending ' + l.n + ' nets ourselves, about ' + fmt(h, 1) + ' h.');
  return null;
}
function botOrder(nid){
  const b = S.boat, pg = S.pgear, p = portById(b.port), l = pg.nets.find(x => x.id === nid);
  if (b.status !== 'port' || !botPort(p)) return [gL('Bøteriet ligger i Finnsnes.', 'The net loft is in Finnsnes.')];
  if (!l || l.cond >= nMax(l) - 0.05) return [gL('Garna trenger ikke bøting.', 'The nets do not need mending.')];
  const fee = Math.round(GPRICE.bot * l.n * (nMax(l) - l.cond) / 0.1); if (fee > spendable()) return [gL('Ikke nok penger.', 'Not enough money.')];
  book('redskap', -fee, 'Bøting av garn', 'Net mending'); pg.nets.splice(pg.nets.indexOf(l), 1);
  const ready = S.t + 24 * 60; pg.shore.push({kind:'bot', port:b.port, lenke:l, n:l.n, ready, fee});
  log('Leverte ' + l.n + ' garn til bøteriet i ' + p.name + ', ' + kr(fee) + '. Klare om et døgn.', 'Left ' + l.n + ' nets at the net loft in ' + p.name + ', ' + kr(fee) + '. Ready in a day.');
  return null;
}
// jobs done by the crew in port, and gear to pick up from the shed or the loft when the boat is there
function gearJob(j){
  const pg = S.pgear;
  // (a job from an older save with no count: the older jobs still queued keep their claim, it takes what is left of the excess)
  if (j.kind === 'egn'){ const L0 = pg.lines[j.lk], bt = btOf(L0), q = (S.jobs || []).filter(x => x.kind === 'egn' && x.lk === j.lk);
    const rb = j.returnBare != null ? j.returnBare : Math.min(j.n, Math.max(0, (L0.bare || 0) - Math.max(0, L0.n - L0.baited) - q.reduce((a, x) => a + (x.returnBare != null ? x.returnBare : x.n), 0)));
    const i = pg.shore.findIndex(x => x.kind === 'egnself' && x.lk === j.lk && x.n === j.n); if (i >= 0) pg.shore.splice(i, 1); L0.n += j.n; L0.baited += j.n; L0.bare = Math.max(0, (L0.bare || 0) - rb); bt[j.bait || 'makrell'] = (bt[j.bait || 'makrell'] || 0) + j.n; log(j.n + ' stamper er egnet.', j.n + ' tubs are baited.'); return true; }
  // the stripped tubs come back unbaited (the old bait is gone), and are baited at once with the bait chosen, or kept bare
  if (j.kind === 'strip'){ const i = pg.shore.findIndex(x => x.kind === 'stripself' && x.lk === j.lk && x.n === j.n && x.bait === j.bait); if (i >= 0) pg.shore.splice(i, 1); const L0 = pg.lines[j.lk]; btOf(L0); L0.n += j.n;
    log(j.n + ' stamper er renset.', j.n + ' tubs are stripped.');
    if (j.then){ const why = egnSelf(j.lk, j.n, j.then, true); if (why) log('Stampene ble ikke egnet med ' + BAITS[j.then].no.toLowerCase() + ': ' + why[0], 'The tubs were not baited with ' + BAITS[j.then].en.toLowerCase() + ': ' + why[0]); }
    else L0.bare = (L0.bare || 0) + j.n;   // (no ceiling here: other jobs done this minute are off the queue; egnTrimBare drops an excess when it is whole)
    return true; }
  if (j.kind === 'mend'){ const i = pg.shore.findIndex(x => x.kind === 'mendself' && x.lenke.id === j.nid); if (i >= 0){ const l = pg.shore[i].lenke; pg.shore.splice(i, 1); netMended(l); pg.nets.push(l); log(l.n + ' garn er bøtet.', l.n + ' nets are mended.'); } return true; }
  return careJobDone(j);
}
function gearJobCancel(j){
  const pg = S.pgear; if (!pg) return; careJobCancel(j);
  // the tubs kept bare are still in L.bare (egnTrimBare): they are bare on deck again once the job is gone
  if (j.kind === 'egn'){ const i = pg.shore.findIndex(x => x.kind === 'egnself' && x.lk === j.lk && x.n === j.n); if (i >= 0) pg.shore.splice(i, 1); pg.lines[j.lk].n += j.n; const k = j.bait || 'makrell'; baitOf(pg)[k] = (baitOf(pg)[k] || 0) + j.n * LINE_KINDS[j.lk].baitKg; }
  // a strip called off: the tubs come back with their bait on
  if (j.kind === 'strip'){ const i = pg.shore.findIndex(x => x.kind === 'stripself' && x.lk === j.lk && x.n === j.n && x.bait === j.bait); if (i >= 0) pg.shore.splice(i, 1); const L0 = pg.lines[j.lk], bt = btOf(L0); L0.n += j.n; L0.baited += j.n; bt[j.bait] = (bt[j.bait] || 0) + j.n; }
  if (j.kind === 'mend'){ const i = pg.shore.findIndex(x => x.kind === 'mendself' && x.lenke.id === j.nid); if (i >= 0){ pg.nets.push(pg.shore[i].lenke); pg.shore.splice(i, 1); } }
}
function shoreTick(){
  const b = S.boat, pg = S.pgear; if (pg) careTick();   // the crew's upkeep in port (10b-gearcare.js)
  if (!pg || !pg.shore.length || b.status !== 'port') return;
  for (const j of pg.shore.slice()){
    if (j.port !== b.port || S.t < j.ready) continue;
    if (j.kind === 'egn'){ const L0 = pg.lines[j.lk], bt = btOf(L0); L0.n += j.n; L0.baited += j.n; egnTrimBare(L0, j.lk); bt[j.bait || 'makrell'] = (bt[j.bait || 'makrell'] || 0) + j.n; log('Hentet ' + j.n + ' egnede stamper fra egnebua.', 'Picked up ' + j.n + ' baited tubs from the baiting shed.'); }
    else if (j.kind === 'bot'){ netMended(j.lenke); pg.nets.push(j.lenke); log('Hentet ' + j.n + ' bøtede garn fra bøteriet.', 'Picked up ' + j.n + ' mended nets from the net loft.'); }
    else continue;
    pg.shore.splice(pg.shore.indexOf(j), 1);
  }
}
