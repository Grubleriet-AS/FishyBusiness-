// ===== Turoppdrag: missions from where the boat is (07.10.2026; docs/engasjement.md point 4) =====
// A board of missions made from where the boat is now: two short (up to half an hour's sailing in real time), one of middle length
// and one long (one and a half to three hours), and in season a week's move to where the fish are. Each is checked against the boat
// before it is offered (her range on a tank, how exposed an open boat may go, the forecast, the hold and the hands aboard), so what
// stands on the board can be done. Paid for the job, not by the player's own hour (Jonas 19.10.2026, tilbakemelding #73): the reward is
// what the boat type earns in an hour of ordinary fishing without haill (the boat's curve, turCap), times 1.0, 1.1 and 1.25 for short,
// middle and long, for the time the job takes without trim, set when the mission is made and never changed after: the price shown is
// the price paid. Fishing stays the main income by how many missions there are, not by their price: about one new every three real
// hours, at most four waiting and two taken, more slowly once the week's missions have brought more than 30 % of the week's income.
// The jobs that lie on the boat's way (the route she sails, or the plant she lands at) come first, with the detour they cost. The
// deadline is at least two and a half times the time and never moves (Friction for Flow: the distance is real, and trim only shortens
// it); an order the player fishes for also gets the hours the kilos take with the gear she has (turFishH; alternative A, Jonas
// 26.10.2026, tilbakemeldingene #92 and #93). Kinds:
//   best    an order from a plant farther off (an order of 03-simulation.js at its premium, with the trip's pay as the bonus)
//   frakt   freight along the coast: goods in the hold from one harbour to another (S.cargo, per vessel: it takes its room from
//           capHold and its weight in boatTons, and is no part of a landing)
//   garn    lost gear to find and haul: a string of nets or a line with fish in it; the fish is yours and the owner pays a finder's fee
//   slep    a smaller boat with engine trouble drifting toward land: go to her and lie still, take her in tow and bring her to the
//           harbour nearest her (she is one of the boats the 3D view and the chart draw, turNpcs; on the line she follows astern).
//           Salvage (sjøloven ch. 16, Jonas 07.10.2026): no agreement beforehand, so the pay is a salvage reward set by the value saved,
//           the danger and the time and costs, never above the boat's value (§ 446), and nothing if she drifts ashore first (no cure,
//           no pay). The owner's insurer pays
//   sesong  the season's move: land so many kilos of a species at the plants near a place before the week is out, in three stages
//           (turStages, 30.10.2026): each stage is a third of the kilos and pays a third of the reward as it is landed, so a week's
//           work is never lost whole when the week runs out (7 of 11 moves failed 5.–29.10.2026); what is paid is kept
//   prove   survey fishing for Havforskningsinstituttet, after its coastal reference fleet (Kystreferanseflåten, since 2005: 20-25
//           coastal boats along the whole coast, paid by the institute to log their catches and to take samples; the whole catch is
//           measured for length, hi.no): fish a while at a station and measure ten fish on the board (a small game in the Oppdrag
//           app), or run an echo sounder line through three points at no more than 8 knots. The institute pays for the time; the
//           catch is the player's
//   lete    a search (docs/planer/oppdrag-2.md L1, Jonas 30.10.2026: «lærer spillerne om arter, habitat, bestander og vandringsmønstre»):
//           the plant's manager (her species) or Havforskningsinstituttet wants to know where a species stands now in an area 5 nm
//           round a point. The player fishes at three places of her own choosing inside it (an hour each, the chart's heat map as
//           always) and answers the questions the fish model can tell apart there (turLeteQs: which side of the centre it stands
//           thickest, shallower or deeper than the species' usual depth, out on the open coast or in the lee; a question is asked only
//           when the model's own densities differ on it, so nothing is promised the model does not know). The answers are checked
//           against the model's density, the catch is the player's, the time is paid (keepF × 1.5 as the station) and up to 20 % more
//           for right answers; what was found stays as a line of the player's own in S.lete (the fish guide shows it, L2)
//   foto    a picture of a lighthouse for Kystposten (src/data/fyr.json, tools/map/fyr.py), now and then in a light it asks for:
//           low sun, the light lit, the northern lights or heavy weather, offered only when that light comes within the deadline.
//           Within 3 km, the lighthouse in the 3D view's picture and nothing in front of it (G3.seen), the shutter takes it (G3.snap)
//           and the paper prints it (T.press, newsForDay)
// The crew talks about the trip as it starts (turDepart): the time it takes, and now and then the engine (the trim app's words).
// The first mission (turFirst, 30.10.2026; 4 of 14 players had taken one, the playtest: «turte ikke»): a player who has landed once and
// never taken a mission gets a short freight of mail laid ready on the board, from the harbour she is at to one a few miles on, on her
// way where she has one, with a week's deadline and nothing lost if it runs out. It takes no place on the board, is told once by the
// harbour, and is made again from the new place if the board is remade before it is taken.
// The people behind the missions (30.10.2026, gap-analysen 3.1: the missions had no sender and no memory): an order comes from the
// plant's manager (09d-folk.js, the same woman who counts the landings), who says a word when it is taken and remembers how many
// orders the boat has landed there (T.rep, per place, counted for freight and the season too); from the third she sends an order
// of her own now and then (turAsk: laid on the board for this boat, 20 % over the price and a roomier deadline, at most one a game
// week per plant, taking no place). The quay says the same of freight. No numbers for it on the screen, just the words.
// Something happens under way (turEvent, 30.10.2026, gap-analysen 3.2: the missions were checked before they were offered and then
// nothing happened until the boat was there). A middle or long mission gets one event, rolled when it is taken, that fires part way
// into the trip and is always true to the simulation, never made up: the plant calls and will pay 30 % more for 100 kg on top (an
// order), a skipper on the VHF says where the species stands thickest near the plant (the fish model's own density), or the forecast
// has worsened since the mission was offered (the sea at the place, read again now), in which case the boat's time in port under a
// gale no longer counts against the deadline (turStuck). An event the simulation does not bear out is dropped without a word.
// Measured (cloudEv): tur_show when a new board is seen, tur_take, and tur_done or tur_fail with how it ended and the share of the
// deadline used, all with the mission's id (30.10.2026, so taken, dropped, timed out and done can be told apart in admin).
const TUR = {
  til:new WeakMap(),   // (a route (S.plan) «Kjør dit» made to a boat adrift -> the mission's id, turMinute; in the page's memory only, never in the save)
  cls:{kort:{h:[0.4, 3], f:1.0}, mid:{h:[3, 7.5], f:1.1}, lang:{h:[7.5, 18], f:1.25}},   // travel in game hours (6 a real hour) and the pay factor of the boat's curve
  // the missions' economy (Jonas 19.10.2026, tilbakemelding #73, after #72): a mission where the catch is the player's (an order, the
  // season, lost gear, a survey station) pays keepF of the curve for its time on top of the fish. The supply: boardMax waiting, maxAct
  // taken at once, a new one every refillH game hours, slowF times as slowly once the week's missions are over share of the week's
  // fishing and missions together (turSlow); a mission waits life game hours on the board
  keepF:0.5, share:0.3, fraktF:0.2, towF:0.75, maxAct:2, boardMax:4, refillH:18, slowF:3, life:48, detour:1.25, rate0:9000, move:37, sesongR:30, tipGap:20 * 3600e3, mechGap:72 * 3600e3,
  stasjonR:1, ekkoV:7, ekkoMax:8, fotoR:3, fotoNo3d:1.5,
  // the hours an order's kilos take (turFishH): the fishery model's own usual catch (HEATG.fair: 20 kg an hour for one hand with a
  // jig, 70 kg a tub of line and 30 kg a net at the soak it is fished with, docs/systemer/redskap.md), the soak (hours) and the minutes
  // a unit takes to set and haul (GEAR.set + GEAR.haul, a 600-hook tub), a margin on the fishing for the weather and the rest, and the
  // most the fishing may add (a game week)
  fish:{jig:20, line:{kg:70, soak:12, min:25}, garn:{kg:30, soak:20, min:5}, marg:1.5, max:168, slack:30}
};
const TUR_GOODS = [
  {kg:[20, 60], no:'medisiner til legekontoret', en:'medicine for the surgery'}, {kg:[30, 120], no:'post og pakker', en:'mail and parcels'},
  {kg:[40, 200], no:'reservedeler til et fiskebruk', en:'spare parts for a fish plant'}, {kg:[60, 300], no:'agn til linefiskerne', en:'bait for the line fishers'},
  {kg:[80, 400], no:'tomme fiskekasser', en:'empty fish boxes'}, {kg:[100, 600], no:'tauverk og blåser', en:'rope and buoys'},
  {kg:[150, 1500], no:'proviant til en butikk', en:'provisions for a shop'}, {kg:[300, 3000], no:'nye garn til et fiskarlag', en:'new nets for a fishermen\'s club'},
  // (steg 155, 27.11.2026: cargo for the vessels of 11 m and over, which are paid by what they carry. big: offered to them only, so the
  // boats under 11 m get what they got, also with the yard's bigger hold; the race's cargo is drawn among the eight before these)
  {kg:[8000, 20000], big:true, no:'fiskekar til et mottak', en:'fish tubs for a landing station'}, {kg:[10000, 24000], big:true, no:'fôr til et oppdrettsanlegg', en:'feed for a fish farm'}
];
const TUR_BOATS = ['Måsen', 'Terna', 'Lille Viking', 'Havbris', 'Skarven', 'Fiskeørn', 'Polarstjerna', 'Sølvblank', 'Kvitøy', 'Brisen'];
const TUR_OWNERS = ['Kåre Nilsen', 'Hallvard Olsen', 'Ragnhild Johansen', 'Per Arne Hansen', 'Sigrid Pedersen', 'Odd Karlsen', 'Bjørn Isaksen', 'Torill Mikkelsen'];
const turL = (no, en) => S.lang === 'en' ? en : no;
function turState(){ const T = S.turer || (S.turer = {board:[], act:[], done:[], seq:0, at:null, tip:{t:0, n:0, k:0, said:0}, mech:0, v:3, slots:TUR.boardMax}); T.tip = T.tip || {t:0, n:0, k:0, said:0};
  // (v3, 19.10.2026: paid for the job; a new board, full; what was promised before is kept as it was)
  if (!T.v || T.v < 3){ const was = T.v || 1; T.v = 3; T.board = []; T.at = null; T.slots = TUR.boardMax; T.slotT = S.t; if (was < 2) try { turRebase(T); } catch (e){ console.warn('turRebase', e); } }
  // (v4, steg 155, 27.11.2026: the freight and the tows waiting on the board are paid by what is carried and towed, where that is less;
  // what is taken already is paid as promised)
  if (T.v < 4){ T.v = 4; try { turReprice(T); } catch (e){ console.warn('turReprice', e); } }
  return T; }
function turReprice(T){
  // (the board is the company's and does not say which boat an offer was made for: with more than one boat it is made anew, as in v3)
  if ((S.fleet || []).length > 1){ T.board = []; T.at = null; T.slots = TUR.boardMax; T.slotT = S.t; return; }
  for (const m of T.board || []){ const c = TUR.cls[m.cls]; if (!c) continue;
    if (m.k === 'frakt' && m.kg){ const nb = turFraktPay(m.h, c.f, m.kg); if (nb < (m.base || 0)){ m.base = nb; m.pay = Math.min(m.pay || nb, turFinal(m)); } }
    else if (m.k === 'slep' && m.L && m.hold == null && m.value){ m.hold = turTowHold(m.L); const nb = turSalvage(m, turDanger(m.p));
      if (nb < (m.base || 0)){ m.base = nb; m.pay = Math.min(m.pay || nb, turFinal(m)); m.payLo = turSalvage(m, 0); m.payHi = turSalvage(m, 1); } } }
}
// missions taken before the economy of 17.10.2026: the pay to the new rules where that is lower, a season's kilos to at most two holds
// and 70 % of the quota left (they are not taken away, and what is promised never goes up)
function turRebase(T){
  const H = S.t / 60;
  for (const m of T.act){ const c = TUR.cls[m.cls] || TUR.cls.mid; let nb = null;
    if (m.k === 'frakt' && m.kg) nb = turFraktPay(m.h, c.f, m.kg);
    else if (m.k === 'frakt' || m.k === 'foto' || (m.k === 'prove' && m.kind === 'ekko')) nb = turPay(m.h, c.f);
    else if (m.k === 'best' || m.k === 'garn') nb = turPay(m.h, TUR.keepF);
    else if (m.k === 'prove') nb = turPay(m.h, TUR.keepF * 1.5);
    else if (m.k === 'sesong'){ const room = turRoom(m.sp, H); m.kg = Math.max(m.got || 0, Math.round(Math.min(m.kg, BOAT.holdCap * 2, isFinite(room) ? (m.got || 0) + room * 0.7 : Infinity) / 100) * 100); nb = turPay(2 * m.h + Math.min(m.hTot || 168, m.kg / Math.max(1, BOAT.holdCap / 20)), TUR.keepF); }
    else if (m.k === 'slep'){ const was = m.pay || m.payHi || 1; m.pf = 1; const now = turSalvage(m, m.danger != null ? m.danger : turDanger(m.p)); m.pf = Math.min(1, now / was) * Math.min(1, TUR.cls[m.cls].f / 1.3); m.payLo = turSalvage(m, 0); m.payHi = turSalvage(m, 1); m.pay = Math.min(m.pay || now, turSalvage(m, m.danger || 0.5)); m.base = m.pay; continue; }
    if (nb != null){ m.base = Math.round(nb / 100) * 100; m.pay = Math.min(m.pay || m.base, Math.max(500, m.base));
      if (m.k === 'best'){ const o = ordState().active.find(x => x.tur === m.id); if (o) o.bonus = m.pay; } } }
}
const cargoKg = () => (S.cargo || []).reduce((a, c) => a + c.kg, 0);
// the boat's own speed without trim, its range on a full tank (nm), and the sea miles between two places (straight with the detours a
// route takes along a coast)
function turV(){ const T = trimOn(S.boat); return Math.max(2, (BOAT.vcruise || 6) / (T ? T.x : 1)); }
function turRange(){ const v = turV(); return (BOAT.fuelCap || 60) * v / Math.max(0.2, fuelLph(v, 6)); }
const turNm = (a, b) => kmTrue(a, b) * TUR.detour / NM;
const turHere = () => S.boat.status === 'port' && portById(S.boat.port) ? portById(S.boat.port).p : S.boat.pos;
// what the boat earns in an hour of fishing, in real time: from her hold, as the first players earned (9 000 kr an hour in the
// 23-foot boat, about one landing an hour; a bigger boat earns more, but not in step with her hold)
const turCapOf = hold => TUR.rate0 * Math.pow(Math.max(100, hold) / 350, 0.6);
function turCap(){ return turCapOf(BOAT.holdCap); }
// the player's own: what this boat's landings brought per real hour at sea over the last 14 game days (the sea hours are counted each game
// hour, turHour). Until 30 hours are logged it leans on 60 % of the boat's curve; it stays between 30 % and 100 % of the curve. Only the
// season's kilos read it now (the kilos an hour and a week); the pay is the curve's (turRate)
function turOwn(){
  const T = turState(), d = Math.floor(S.t / 1440), cap = turCap();
  const seaH = Object.entries(T.sea || {}).filter(([k]) => +k >= d - 14).reduce((a, [, v]) => a + v, 0);
  const sales = (S.sales || []).filter(x => x.v === S.cur && x.t > S.t - 14 * 1440), kr0 = sales.reduce((a, x) => a + (x.total || 0), 0), kg = sales.reduce((a, x) => a + (x.kg || 0), 0);
  const w = clamp(seaH / 30, 0, 1), own = seaH > 0 ? kr0 / seaH * GAME_RATE : 0;
  const rate = clamp(cap * 0.6 * (1 - w) + Math.min(own, cap) * w, cap * 0.3, cap);
  const wk = (S.sales || []).filter(x => x.v === S.cur && x.t > S.t - 7 * 1440).reduce((a, x) => a + (x.kg || 0), 0);
  return {rate, seaH, kgPerH:seaH > 0 ? kg / seaH : 0, wk};
}
// the hourly rate the missions pay by: the boat type's ordinary fishing without haill, the same in the test as after launch, whatever
// the player's own luck has brought (Jonas 19.10.2026: the testers fish with much thanks-luck)
function turRate(){ return turCap(); }
// the week's missions (paid and promised) against the week's landings; over share of the two together, new missions come more slowly
function turWeek(){ const w0 = S.t - 7 * 1440, T = turState();
  const mis = (T.done || []).filter(x => x.ok && x.t > w0).reduce((a, x) => a + (x.pay || 0), 0) + T.act.reduce((a, m) => a + (m.pay || 0), 0);
  const fish = (S.sales || []).filter(x => x.t > w0).reduce((a, x) => a + (x.total || 0), 0);
  return {mis, fish}; }
function turSlow(){ const W = turWeek(); return W.mis > Math.max(turCap() * 2, W.fish * TUR.share / (1 - TUR.share)); }
// what a mission pays: its base, set when it is made (the price shown is the price paid)
function turFinal(m){ return Math.max(500, Math.round((m.base || 500) / 100) * 100); }
// the species the player can fish: the jig takes every fish but the Greenland halibut (nets for it or a line), the crab wants pots
function turSpOk(sp){ const pg = S.pgear; if (sp === 'krabbe') return !!(pg && pg.pots && pg.pots.big > 0);
  if (sp === 'blakveite') return !!(pg && ((pg.nets || []).some(l => netTy(l) === 'kveite') || (pg.lines && ((pg.lines.bank && pg.lines.bank.n > 0) || (pg.lines.hyse && pg.lines.hyse.n > 0)))));
  return true; }
// how the player has been doing: the last ten missions, more done is a little harder, more failed a little easier
function turForm(){ const D = (turState().done || []).slice(0, 10); if (D.length < 3) return 1; const r = D.filter(x => x.ok).length / D.length; return r > 0.8 ? 1.1 : r < 0.4 ? 0.8 : 1; }
// hold: the hold the job is worth (freight and tows, below); the boat's own curve when it is not given, never more than her own, and
// always her own for a boat under 11 m (nothing changes for them, whatever hold the yard has built her)
const turPay = (hGame, f, hold) => Math.max(500, Math.round((hold == null || !((BOAT.len || 0) >= 11) ? turRate() : turCapOf(Math.min(BOAT.holdCap, hold))) * hGame / GAME_RATE * f / 100) * 100);
// Freight is paid by what is carried (steg 155, 27.11.2026; Jonas: «Frakt betaler etter lasten»): a 21 m vessel got 787 800 kr for 400 kg
// of empty fish boxes, because the pay followed her hold whatever was aboard. For a vessel of 11 m and over the curve is read at the hold
// the cargo fills a fifth of (TUR.fraktF: the least the board gives a boat with room for more), never under the largest hold a boat under
// 11 m can have (with the yard's last rebuild: a job a sjark could have taken pays as for the largest sjark) and never over her own
let TUR_SMALL = 0;
// the largest hold a type can have: as applyVessel sets it with the yard's last rebuild (the tubs for a boat that carries her catch in them)
const turMaxHold = k => { const V = VESSELS[k]; return V.kar ? karN(k, HOLDUP.length) * TUB_KG : Math.round(V.holdCap * HOLDUP[HOLDUP.length - 1].x); };
const turSmallHold = () => TUR_SMALL || (TUR_SMALL = Math.max(...Object.keys(VESSELS).filter(k => VESSELS[k].len < 11).map(turMaxHold)));
const turFraktHold = kg => Math.max(turSmallHold(), (kg || 0) / TUR.fraktF);
const turFraktPay = (hGame, f, kg) => turPay(hGame, f, turFraktHold(kg));
// a tow: the board gives a boat a casualty of 75 to 95 % of her own length, at most 12 m (to the nearest 0.1 m), so the largest boat
// offered a tow of length L is L / TUR.towF long; the time is paid at most as for the largest hold among the boats up to that (a 12 m
// boat: a 15 m vessel's), and never under the floor of the freight (a PAN-PAN answered is of any length, 14b-sikkerhet.js)
function turTowHold(L){ return Math.max(turSmallHold(), ...Object.keys(VESSELS).filter(k => VESSELS[k].len <= L / TUR.towF + 0.07).map(turMaxHold)); }
function turClass(hGame){ for (const k in TUR.cls){ const c = TUR.cls[k].h; if (hGame >= c[0] && hGame < c[1]) return k; } return null; }
const turMinR = hGame => Math.round(hGame * 60 / GAME_RATE);
// the game hours the kilos of a species take with the quickest gear the player has (the fishery model's usual catch, TUR.fish): the
// jig by the hands and reels aboard (effortOf; not for the Greenland halibut), a line or nets by the sets it takes, each a soak and the
// setting and hauling of every unit (gear in the sea counts as hers). Without a hauler or hands for it, the gear is not counted
function turFishH(kg, sp){
  const F = TUR.fish, pg = S.pgear || {}, sets = typeof mySets === 'function' ? mySets() : [], hands = Math.max(1, typeof handsAboard === 'function' ? handsAboard() : 1);
  const inSea = kind => sets.filter(s => s.kind === kind).reduce((a, s) => a + (s.n || 0), 0);
  const cyc = (kg1, g, n) => n > 0 ? Math.ceil(kg / (n * kg1)) * (g.soak + n * g.min / 60) : Infinity;
  let h = Infinity;
  if (sp !== 'blakveite'){ const eff = typeof effortOf === 'function' ? effortOf(hands, Math.min(S.equip ? S.equip.jukse || 0 : 0, hands * JIG.perPerson), JIG.hand) : JIG.hand; h = kg / (F.jig * Math.max(0.5, eff / JIG.hand)); }
  if (typeof hasHauler === 'function' && hasHauler('line')){ const L = pg.lines || {}, n = ((L.bank || {}).n || 0) + ((L.hyse || {}).n || 0) + inSea('line'); h = Math.min(h, cyc(F.line.kg, F.line, n)); }
  if (typeof hasHauler === 'function' && (hasHauler('garn') || handGear('garn')) && hands >= GEAR.garn.crewMin){ const n = (pg.nets || []).reduce((a, l) => a + (l.n || 0), 0) + inSea('garn'), byHand = !hasHauler('garn'); h = Math.min(h, cyc(F.garn.kg, byHand ? Object.assign({}, F.garn, {min:F.garn.min * GEAR.garn.hand}) : F.garn, n)); }   // (by hand the haul takes GEAR.garn.hand the time, as gopUnitMin)
  if (!isFinite(h)) h = kg / F.jig;   // (nothing counted: one hand with a jig)
  return Math.min(F.max, h * F.marg);
}
// the deadline of an order the player fishes for: the sailing, the slack every order has, and the hours the kilos take
const turBestH = (h, kg, sp) => h * 2.5 + TUR.fish.slack + turFishH(kg, sp);
// whether the boat can make the trip: on her tank (out and home for gear at sea; the plants sell diesel), along a line an open boat may
// take (sheltered water), and with a forecast that stays below where her own sea limit warns for the hours of the trip (fc false: the
// week's move, where the days to go are the player's own)
function turCan(a, b, hGame, back, fc = true){
  const nm = turNm(a, b); if ((back ? 2 : 1) * nm > 0.75 * turRange()) return false;
  const V = VESSELS[S.boat.type] || {}, open = V.cls === 'open', H = S.t / 60, warn = (BOAT.risk || [1.5])[0] * (open ? 0.8 : 1);
  try {
    for (let i = 1; i <= 8; i++){ const f = i / 8, p = {x:a.x + (b.x - a.x) * f, y:a.y + (b.y - a.y) * f};
      if (open && !isLandFar(p) && exposure(p) > 0.7) return false;
      if (fc && i % 4 === 0) for (let k = 0; k <= Math.ceil(hGame / 3); k++) if (hsAtFc(p, H + k * 3, H) > warn) return false; }
  } catch (e){ return false; }
  return true;
}
// ---- the quotas: what is left to land of a species (kg; Infinity where nothing limits it) ----
// Without access (J-30-2026 § 35) cod, haddock and saithe are bycatch only, so no mission asks for them. Cod: what is left under the
// maximum quota while the open group's fishing is open and the guaranteed after the stop, or the vessel quota in the closed group
// (codRoom; the fresh-fish allowance on top is not counted). The closed group's haddock and saithe: their maximum quotas (licQ). King crab
// has a quota and gear of its own and is no mission.
const TUR_THS = ['torsk', 'hyse', 'sei'];
function turRoom(sp, H){
  if (sp === 'krabbe') return 0;
  if (sp === 'blakveite') return Math.max(0, bkMine(H) - bkUsed(H));   // the maximum quota (03d-quota.js)
  const acc = access(); if (!TUR_THS.includes(sp)) return Infinity; if (acc === 'none') return 0;
  if (sp === 'torsk') return codRoom(H);
  if (acc === 'open' && sp === 'sei') return Math.max(0, openSeiMax(H) - (quotaState().sei || 0));   // (30 t from 2027, steg 298)
  if (acc === 'lukket'){ const LQ = licQ(S.lic, H); return Math.max(0, ((LQ[sp] || [0])[0] || 0) - (quotaState()[sp] || 0)); }
  return Infinity;
}
// ---- the offers ----
function turPlants(){ return PORTS.filter(q => q.mottak && q.pier !== false); }
// the player's own record (the save holds what the cloud does; Jonas 07.10.2026: the missions are weighed by it): the sea time in years,
// the species and the size of a usual landing in this boat, and the plants landed at before. A newcomer gets short and middle trips
// (until the first trip is done), then the long, from the second day the season's move; from ten years the long go all the way to three
// hours, the orders may ask for Extra quality at a higher premium, and the places are more often new ones
function turMe(){
  const y = fsOf((S.fs && S.fs.p) || 0).y, own = (S.sales || []).filter(s => s.v === S.cur).slice(-8), sp = {};
  for (const s of own) for (const [k, kg] of s.sp || []) sp[k] = (sp[k] || 0) + kg;
  return {y, sp, kg:own.length ? own.reduce((a, s) => a + s.kg, 0) / own.length : 0, seen:new Set((S.sales || []).map(s => s.port))};
}
// the order the candidates are tried in: at random, but the newcomer's known places first and the old hand's new places first
function turOrder(cand, me){ const r = cand.map(x => [x, Math.random() + (x.q && (me.seen.has(x.q.id) === (me.y >= 5)) ? -0.6 : 0)]); return r.sort((a, b) => a[1] - b[1]).map(x => x[0]); }
const turHi = (cls, me) => cls === 'lang' && me.y < 10 ? 12 : TUR.cls[cls].h[1];
function turBest(o, cls, used, me = turMe()){
  const H = S.t / 60, mon = gDate(H).getUTCMonth(), c = TUR.cls[cls], v = turV(), hi = turHi(cls, me);
  const cand = turPlants().filter(q => !used.has(q.id) && q.id !== S.boat.port).map(q => ({q, h:turNm(o, q.p) / v})).filter(x => x.h >= c.h[0] && x.h < hi);
  for (const {q, h} of turOrder(cand, me)){ const m = turBestAt(o, q, h, cls, me); if (m) return m; }
  return null;
}
// an order from one plant, when it has something the player lands and the boat can get there
function turBestAt(o, q, h, cls, me){
  const H = S.t / 60, mon = gDate(H).getUTCMonth();
  { const cust = CUSTOMERS.find(z => z.port === q.id && z.big); if (!cust) return null;
    const sps = q.mk && q.mk.sp ? Object.entries(q.mk.sp).filter(([sp, r]) => SPECIES[sp] && (r.months & (1 << mon)) && spCatchable(sp, H) && turSpOk(sp) && turRoom(sp, H) >= 200).sort((a, b) => b[1].kg - a[1].kg).map(r => r[0])
      : custSp(cust).filter(sp => spCatchable(sp, H) && turSpOk(sp) && turRoom(sp, H) >= 200);
    if (!sps.length || !turCan(o, q.p, h, false)) return null;
    // a species the player lands, if the plant takes it; about a usual landing, or part of the hold for one who has not landed yet
    const sp = sps.slice().sort((a, b) => (me.sp[b] || 0) - (me.sp[a] || 0))[0], base = me.kg > 30 ? me.kg * (0.8 + Math.random() * 0.5) : BOAT.holdCap * (0.4 + Math.random() * 0.4);
    const kg = Math.max(50, Math.round(Math.min(BOAT.holdCap, base * turForm(), turRoom(sp, H) * 0.7) / 10) * 10), xq = me.y >= 10 && Math.random() < 0.4;
    // the plant pays a known skipper a little more (its reputation, 03-simulation.js repOf: 0.8 to 1.2)
    return {k:'best', cls, to:q.id, p:q.p, nm:Math.round(turNm(o, q.p)), h, sp, kg, q:xq ? 'E' : 'A', prem:xq ? 0.2 : 0.1, cust:cust.id, base:Math.round(turPay(h, TUR.keepF) * (0.8 + repOf(cust.id) / 250) / 100) * 100, hTot:turBestH(h, kg, sp)};
  }
  return null;
}
// fix: fixed harbours (the race's tasks, 09o-kapplop.js, KL1b): {from, to: port ids, kg, rnd: the draw for the goods}; the freight is
// what the deck and the hold take of kg (at least 10 kg: with less room it waits on the quay until there is), and loading and landing are the crew's own work (cargoJob)
function turFrakt(o, cls, used, me = turMe(), fromId = null, fix = null){
  if (fix){ const f = portById(fix.from), t = portById(fix.to); if (!f || !t) return null;
    const rnd = fix.rnd || Math.random, G0 = TUR_GOODS.filter(x => !x.big), g = G0[Math.floor(rnd() * G0.length)], kg = Math.max(10, Math.round(Math.min(fix.kg, cargoRoom() * 0.6) / 10) * 10);
    return {k:'frakt', cls:'lop', from:f.id, to:t.id, p:t.p, nm:Math.round(turNm(f.p, t.p)), h:turNm(f.p, t.p) / turV(), kg, what:[g.no, g.en], base:0}; }
  const c = TUR.cls[cls], v = turV(), hi = turHi(cls, me), from = fromId ? portById(fromId) : S.boat.status === 'port' ? portById(S.boat.port) : nearestPort(S.boat.pos); if (!from) return null;
  const way = turWay(), onWay = x => way && turNm(x.q.p, way) < 15 ? 1 : 0;   // (a harbour near where she is going comes first)
  const pick = !fromId && S.boat.status === 'port' ? 0 : turNm(o, from.p) / v;
  const cand = PORTS.filter(q => q.id !== from.id && !used.has(q.id) && q.pier).map(q => ({q, h:pick + turNm(from.p, q.p) / v})).filter(x => x.h >= c.h[0] && x.h < hi);
  for (const {q, h} of turOrder(cand, me).sort((a, b) => onWay(b) - onWay(a))){
    if (!turCan(from.p, q.p, h - pick, false) || (pick && !turCan(o, from.p, pick, false))) continue;
    const room = cargoRoom(), bigOk = (BOAT.len || 0) >= 11, fit = TUR_GOODS.filter(g => g.kg[0] <= room * 0.6 && (bigOk || !g.big)); if (!fit.length) return null;   // (the deck first, schema v2)
    const g = fit[Math.floor(Math.random() * fit.length)], kg = Math.round(Math.min(g.kg[1], room * 0.6, Math.max(g.kg[0], BOAT.holdCap * (0.2 + Math.random() * 0.3))) / 10) * 10;
    return {k:'frakt', cls, from:from.id, to:q.id, p:q.p, nm:Math.round((pick ? turNm(o, from.p) : 0) + turNm(from.p, q.p)), h, kg, what:[g.no, g.en], base:turFraktPay(h, c.f, kg), hTot:h * 2.5 + 12};
  }
  return null;
}
// ---- something happens under way ----
const TUR_EV = {at:[0.3, 0.7], mid:0.5, more:{kg:[60, 150], prem:0.3}, tipNm:12};   // when in the trip it fires (a share of the sailing time), the chance on a middle mission, the extra kilos and their premium, how far from the plant the tip looks
const TUR_SKIPPERS = ['Karl på «Skarven»', 'Jorunn på «Terna»', 'Olav på «Havbris»', 'Astrid på «Måsen»', 'Henrik på «Fiskeørn»'];
function turEventRoll(m){
  if (!['mid', 'lang', 'sesong'].includes(m.cls) || m.first || (m.cls === 'mid' && Math.random() >= TUR_EV.mid)) return;
  const kinds = m.k === 'best' ? ['more', 'tip', 'wx'] : m.k === 'sesong' ? ['tip', 'wx'] : ['wx'];
  m.ev = {k:kinds[Math.floor(Math.random() * kinds.length)], at:Math.round((m.h || 1) * 60 * (TUR_EV.at[0] + Math.random() * (TUR_EV.at[1] - TUR_EV.at[0]))), done:false};
}
// where the species stands thickest within reach of the plant, by the fish model (12-heat.js), as a skipper would say it on the VHF
function turTipAt(m){
  const H = S.t / 60, i = typeof HEATI !== 'undefined' ? HEATI[m.sp] : undefined; if (i === undefined) return null;
  let best = null; const R = TUR_EV.tipNm * NM;
  for (let a = 0; a < 12; a++) for (let r = 0.3; r <= 1; r += 0.35){ const p = {x:m.p.x + Math.cos(a * Math.PI / 6) * R * r, y:m.p.y + Math.sin(a * Math.PI / 6) * R * r};
    try { if (isLandFar(p)) continue; const v = heatSample(p, H)[i] || 0; if (!best || v > best.v) best = {v, p}; } catch (e){} }
  return best && best.v >= 1 ? best : null;
}
function turEventFire(m, b){
  const ev = m.ev; ev.done = true; const H = S.t / 60, q = m.to && portById(m.to);
  if (ev.k === 'more' && q){ let kg = Math.round(clamp(m.kg * 0.4, TUR_EV.more.kg[0], TUR_EV.more.kg[1]) / 10) * 10;
    // only what the quota has room for on top of the order (Jonas 31.10.2026: never ask for cod a boat has no quota left for), and the hold
    const room = turRoom(m.sp, H); if (isFinite(room)) kg = Math.min(kg, Math.floor(Math.max(0, room * 0.8 - m.kg) / 10) * 10);
    if (kg < TUR_EV.more.kg[0] || cargoRoom() < kg) return;
    m.extra = {kg, prem:TUR_EV.more.prem, got:0}; const spn = [SPECIES[m.sp].no.toLowerCase(), SPECIES[m.sp].en.toLowerCase()];
    msg(turManager(m.to), 'Jeg ringer fra mottaket: får du med ' + fmt(kg, 0) + ' kg ' + spn[0] + ' til, over de ' + fmt(m.kg, 0) + ', betaler jeg ' + Math.round(TUR_EV.more.prem * 100) + ' % ekstra for dem. Om ikke, er det greit.',
      'Calling from the plant: if you bring ' + fmt(kg, 0) + ' kg of ' + spn[1] + ' on top of the ' + fmt(m.kg, 0) + ', I pay ' + Math.round(TUR_EV.more.prem * 100) + ' % extra for them. If not, that is fine.'); }
  else if (ev.k === 'tip'){ const t = turTipAt(m); if (!t) return; const who = TUR_SKIPPERS[Math.floor(Math.random() * TUR_SKIPPERS.length)], spn = [SPECIES[m.sp].no.toLowerCase(), SPECIES[m.sp].en.toLowerCase()], np = nearestPort(t.p), nmP = np ? dist(t.p, np.p) / NM : 99;
    m.tip = {p:t.p, t:S.t}; const where = np ? (nmP < 1.5 ? [' ved ' + np.name, ' off ' + np.name] : [' ' + fmt(nmP, 1) + ' nm fra ' + np.name, ' ' + fmt(nmP, 1) + ' nm from ' + np.name]) : ['', ''];
    msg(who + ' (VHF)', 'Hørte du skal til ' + (q ? q.name : 'mottaket') + ' med ' + spn[0] + '. Den står godt nå' + where[0] + ', ' + coordStr(t.p) + '. Lykke til.', 'Heard you are bound for ' + (q ? q.name : 'the plant') + ' with ' + spn[1] + '. It stands well now' + where[1] + ', ' + coordStr(t.p) + '. Good luck.'); }
  else if (ev.k === 'wx'){ const V = VESSELS[S.boat.type] || {}, warn = (BOAT.risk || [1.5])[0] * (V.cls === 'open' ? 0.8 : 1), p = m.p || b.pos; let worst = 0, at = 0;
    for (let k = 1; k <= Math.ceil(Math.max(1, (m.due - S.t) / 60) / 3) && k <= 16; k++){ let hs = 0; try { hs = hsAtFc(p, H + k * 3, H); } catch (e){} if (hs > worst){ worst = hs; at = k * 3; } }
    if (worst <= warn) return; m.wx = {hs:Math.round(worst * 10) / 10, at:H + at};
    msg('Kystradio', 'Varselet er skjerpet siden du tok oppdraget: ' + fmt(worst, 1) + ' m sjø ved ' + (q ? q.name : 'målet') + ' om ' + at + ' timer, over det båten din tåler. Fristen står, men tida du ligger i havn i kuling, teller ikke mot den.',
      'The forecast has worsened since you took the mission: ' + fmt(worst, 1) + ' m sea at ' + (q ? q.name : 'the place') + ' in ' + at + ' hours, more than your boat takes. The deadline stands, but time in harbour under a gale does not count against it.'); }
  if (typeof cloudEv === 'function') cloudEv('tur_event', {id:m.id, k:ev.k, min:Math.round((S.t - m.t0) / GAME_RATE)});
}
// ---- the search: where does the species stand ----
const TUR_LETE = {R:5, far:[10, 20], spots:3, need:60, apart:0.8, nQ:3, bonus:0.2};   // nm round the centre, nm away, places to fish, game minutes each, km between them, questions at most, bonus for right answers
// the model's densities at points round the centre: [{p, v, d (m), E}] in open water
function turLeteSamples(c, sp, H){
  const out = [], i = HEATI[sp]; if (i === undefined) return out; const R = TUR_LETE.R * NM;
  for (let a = 0; a < 12; a++) for (const r of [0.35, 0.7, 1]){ const p = {x:c.x + Math.sin(a * Math.PI / 6) * R * r, y:c.y - Math.cos(a * Math.PI / 6) * R * r};
    try { if (isLandFar(p) || coastDistFar(p) < 0.4) continue; const q = denPlace(p); if (!q) continue; out.push({p, v:heatSample(p, H)[i] || 0, d:q.d, E:q.E}); } catch (e){} }
  return out;
}
// the questions the samples can answer, with the right answer by the model: side (where it stands thickest), depth (shallower or
// deeper than the species' usual depth), lee (out on the open coast or in the lee). Pure, so tests/unit/turer.test.mjs locks it
function turLeteQs(c, sp, samples){
  const S0 = samples.filter(x => x.v > 0); if (S0.length < 6) return [];
  const best = S0.slice().sort((a, b) => b.v - a.v), top = best.slice(0, Math.max(3, Math.floor(best.length / 4))), lo = best.slice(-Math.max(3, Math.floor(best.length / 4)));
  if (best[0].v < 1 || best[0].v < 2 * best[best.length - 1].v) return [];   // (nothing to find: it stands the same everywhere)
  const mean = a => a.reduce((s, x) => s + x, 0) / a.length, qs = [];
  // the side: the heaviest quarter's mean bearing from the centre, in four
  const bx = mean(top.map(x => (x.p.x - c.x) * x.v)), by = mean(top.map(x => (x.p.y - c.y) * x.v)), ang = (Math.atan2(bx, -by) * 180 / Math.PI + 360) % 360;
  const side = ang < 45 || ang >= 315 ? 'N' : ang < 135 ? 'E' : ang < 225 ? 'S' : 'W';
  if (Math.hypot(bx, by) > 0.15 * TUR_LETE.R * NM * mean(top.map(x => x.v))) qs.push({k:'side', ans:side, opts:['N', 'E', 'S', 'W']});
  // the depth: the heaviest quarter against the lightest, when they differ by a fifth of the species' usual depth
  const dTop = mean(top.map(x => x.d)), dLo = mean(lo.map(x => x.d)), mid = SPECIES[sp].dep[0];
  if (Math.abs(dTop - dLo) >= 0.2 * mid && Math.abs(dTop - mid) >= 0.1 * mid) qs.push({k:'dyp', ans:dTop > mid ? 'dyp' : 'grunt', opts:['grunt', 'dyp'], m:Math.round(mid / 10) * 10});
  // the lee: open coast or sheltered, when the exposure differs by 0.25
  const eTop = mean(top.map(x => x.E)), eLo = mean(lo.map(x => x.E));
  if (Math.abs(eTop - eLo) >= 0.25) qs.push({k:'ly', ans:eTop > eLo ? 'ut' : 'ly', opts:['ut', 'ly']});
  return qs.slice(0, TUR_LETE.nQ);
}
function turLete(o, cls, me = turMe(), near = null, onlySp = null){
  const H = S.t / 60, c = TUR.cls[cls], v = turV(), room = sp => turRoom(sp, H);
  // a species in season the boat can fish and land (the capacity rule: gear, quota, the heat map knows it), the player's own first
  const sps = Object.keys(SPECIES).filter(sp => (!onlySp || sp === onlySp) && HEATI[sp] !== undefined && !SPECIES[sp].shell && spCatchable(sp, H) && turSpOk(sp) && room(sp) >= 200).sort((a, b) => (me.sp[b] || 0) - (me.sp[a] || 0));
  if (!sps.length) return null;
  for (let tries = 0; tries < 30; tries++){
    const sp = sps[Math.min(sps.length - 1, Math.floor(Math.random() * Math.min(3, sps.length)))], a = Math.random() * Math.PI * 2, nm = near ? 3 + Math.random() * 7 : TUR_LETE.far[0] + Math.random() * (TUR_LETE.far[1] - TUR_LETE.far[0]), d = nm * NM / TUR.detour, c0 = near || o;
    const p = {x:c0.x + Math.sin(a) * d, y:c0.y - Math.cos(a) * d};
    try { if (isLandFar(p)) continue; const cd = coastDistFar(p); if (cd < 1 || cd > 15) continue; } catch (e){ continue; }
    const qs = turLeteQs(p, sp, turLeteSamples(p, sp, H)); if (!qs.length) continue;
    const h = turNm(o, p) / v + TUR_LETE.spots * TUR_LETE.need / 60 + 0.5;
    if (h < c.h[0] || h >= c.h[1] || !turCan(o, p, h, true)) continue;
    try { if (typeof ruBlockMsg === 'function' && ruBlockMsg({p, len:BOAT.len, gear:null, sp, hand:false})) continue; } catch (e){}
    // who asks (L-A B): the nearest plant that takes the species, within 30 nm; else the institute
    const q = turPlants().filter(x => x.mk && x.mk.sp && x.mk.sp[sp] && turNm(p, x.p) <= 30).sort((x, y) => turNm(p, x.p) - turNm(p, y.p))[0];
    const base = turPay(h, TUR.keepF * 1.5);
    return {k:'lete', cls, p, r:TUR_LETE.R, sp, qs, from:q ? q.id : null, seen:[], spot:null, min:0, stage:'fish', nm:Math.round(turNm(o, p)), h, base, bonusMax:Math.round(base * TUR_LETE.bonus / 100) * 100, hTot:h * 2.5 + 12};
  }
  return null;
}
// each minute fishing inside the area counts for the place she is at (a new place when 0.8 km from the ones done); an hour makes a
// place; three places and the questions are hers to answer. Jigging she drifts, so the place is where she began (b.driftHome, lieDrift in
// 16b-dyn.js) as long as that counts: the hour neither starts over nor stands still for the wind (tilbakemelding #1724)
function turLeteMinute(m, b){
  if (m.stage !== 'fish' || b.status !== 'fishing') return;
  const ok = p => dist(p, m.p) <= m.r * NM && !m.seen.some(s => dist(s, p) < TUR_LETE.apart), home = b.driftHome;
  const at = home && home.st === 'fishing' && ok(home) ? home : b.pos; if (!ok(at)) return;
  if (!m.spot || dist(m.spot, at) > TUR_LETE.apart){ m.spot = {x:at.x, y:at.y}; m.min = 0; }
  m.min++; if (m.min < TUR_LETE.need) return;
  m.seen.push(m.spot); m.spot = null; m.min = 0;
  if (m.seen.length >= TUR_LETE.spots){ m.stage = 'answer'; m.ans = {};
    msg(turLeteWho(m), 'Tre plasser fisket. Hva så du? Svar på kortet i Oppdrag-appen.', 'Three places fished. What did you see? Answer on the card in the Orders app.'); }
  else log('Plass ' + m.seen.length + ' av ' + TUR_LETE.spots + ' fisket for leteoppdraget.', 'Place ' + m.seen.length + ' of ' + TUR_LETE.spots + ' fished for the search.');
}
const turLeteWho = m => m.from ? turManager(m.from) : 'Havinstituttet';
// the place as the fishers name it: the fishing ground the point lies on (Ø14 F3, feltNameAt in 01-world.js), else by the nearest plant
// or harbour (not a shop or a yard), «ved» within 1.5 nm
function turLetePlace(p){
  const np = PORTS.filter(q => q.mottak || !q.sted).sort((a, b) => dist(a.p, p) - dist(b.p, p))[0], fg = feltNameAt(p);
  if (fg && fg.on && !(np && dist(np.p, p) < 0.5 * NM)) return feltPa(fg.n);   // (as placeAt: a plant within half a mile names it)
  if (!np) return nearestPlace(p);
  const nmP = kmTrue(np.p, p) / NM; return nmP < 1.5 ? {no:'ved ' + np.name, en:'off ' + np.name} : {no:fmt(nmP, 1) + ' nm fra ' + np.name, en:fmt(nmP, 1) + ' nm from ' + np.name};
}
// an answer to one question; all answered, the model checks them, the time is paid and the bonus for the right ones, and what was
// found stays as the player's own line for the species in that area
function turLeteAnswer(id, qi, opt){
  const T = turState(), m = T.act.find(x => x.id === id); if (!m || m.k !== 'lete' || m.stage !== 'answer') return;
  const q = m.qs[qi]; if (!q || !q.opts.includes(opt)) return; m.ans[qi] = opt;
  if (Object.keys(m.ans).length < m.qs.length) return;
  const right = m.qs.filter((q2, i) => m.ans[i] === q2.ans).length, bonus = Math.round(m.bonusMax * right / m.qs.length / 100) * 100;
  m.right = right; m.pay = (m.pay || m.base) + bonus;
  const spn = [SPECIES[m.sp].no.toLowerCase(), SPECIES[m.sp].en.toLowerCase()], mon = gDate(S.t / 60).getUTCMonth();
  const MN = [['januar', 'februar', 'mars', 'april', 'mai', 'juni', 'juli', 'august', 'september', 'oktober', 'november', 'desember'][mon], ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'][mon]];
  const pl = turLetePlace(m.p);
  const SIDE = {N:['nord', 'north'], E:['øst', 'east'], S:['sør', 'south'], W:['vest', 'west']};
  const parts = m.qs.map(q2 => q2.k === 'side' ? ['tettest ' + SIDE[q2.ans][0] + ' i området', 'thickest to the ' + SIDE[q2.ans][1]] : q2.k === 'dyp' ? [(q2.ans === 'dyp' ? 'dypere' : 'grunnere') + ' enn ' + q2.m + ' m', (q2.ans === 'dyp' ? 'deeper' : 'shallower') + ' than ' + q2.m + ' m'] : [q2.ans === 'ut' ? 'ut mot åpent hav' : 'inne i ly', q2.ans === 'ut' ? 'out toward the open sea' : 'in the lee']);
  const line = [SPECIES[m.sp].no + ' ' + pl.no + ' i ' + MN[0] + ': ' + parts.map(x => x[0]).join(', ') + '.', SPECIES[m.sp].en + ' ' + pl.en + ' in ' + MN[1] + ': ' + parts.map(x => x[1]).join(', ') + '.'];
  const L = S.lete || (S.lete = {}); (L[m.sp] || (L[m.sp] = [])).unshift({t:S.t, p:{x:Math.round(m.p.x * 10) / 10, y:Math.round(m.p.y * 10) / 10}, mon, no:line[0], en:line[1]}); L[m.sp] = L[m.sp].slice(0, 12);
  if (typeof achAdd === 'function') achAdd('lete');   // the badge «Letefisker» (core/09f-merker.js ACHL)
  if (typeof cloudEv === 'function') cloudEv('tur_lete', {id:m.id, sp:m.sp, n:m.qs.length, right});
  turPayOut(m, turLeteWho(m), (right === m.qs.length ? 'Alt stemte med det vi ser. ' : right ? right + ' av ' + m.qs.length + ' stemte. ' : 'Det stemte ikke med det vi ser, men turen er betalt. ') + 'Slik står ' + spn[0] + 'en der nå: ' + line[0], (right === m.qs.length ? 'All of it matches what we see. ' : right ? right + ' of ' + m.qs.length + ' matched. ' : 'It did not match what we see, but the trip is paid. ') + 'This is how the ' + spn[1] + ' stands there now: ' + line[1]);
}
// ---- the people: who sends a mission, and what they remember ----
const turRep = (T = turState()) => T.rep || (T.rep = {});
const turRepN = id => { const r = turRep()[id]; return r ? r.n || 0 : 0; };
const turManager = id => (typeof folkPlantName === 'function' ? folkPlantName(id) : 'Bestyreren') + (portById(id) ? ' på mottaket i ' + portById(id).name : '');
// the manager's word when an order is landed: by how many the boat has landed there before this one
function turManagerSays(m, n){
  const spn = [SPECIES[m.sp].no.toLowerCase(), SPECIES[m.sp].en.toLowerCase()], kg = fmt(m.kg, 0);
  const L = n === 0 ? ['Takk for bestillinga, ' + kg + ' kg ' + spn[0] + '. Første gang du leverer på bestilling hos oss. Det blir det flere av.', 'Thank you for the order, ' + kg + ' kg of ' + spn[1] + '. The first time you land on an order with us. There will be more.']
    : n === 1 ? ['Andre gangen du leverer på bestilling her. Jeg begynner å kjenne båten din.', 'The second time you land on an order here. I am getting to know your boat.']
    : n === 2 ? ['Tredje gangen. Nå er du en jeg ringer til først. Når jeg har noe godt, legger jeg ei bestilling til deg på tavla.', 'The third time. Now you are one I call first. When I have something good, I lay an order for you on the board.']
    : [['Som sist: nøyaktig det jeg ba om. Takk.', 'As last time: exactly what I asked for. Thank you.'], ['Du kommer når du sier du kommer. Det er verdt mye her.', 'You come when you say you will. That is worth a lot here.'], ['Folk på kaia spør etter båten din nå.', 'People on the quay ask after your boat now.']][n % 3];
  msg(turManager(m.to), L[0], L[1]);
}
// an order laid for this boat by a manager who knows it (from the third order landed there): 20 % over the price, a roomier deadline
const TUR_ASK = {n:3, gapD:7, prem:0.2, slackF:1.25};
function turAsk(T = turState(), o = turHere()){
  if (T.board.some(m => m.ask) || T.act.some(m => m.ask)) return null;
  const R = turRep(T), d = S.t / 1440, me = turMe(), v = turV();
  const ids = Object.keys(R).filter(id => R[id].n >= TUR_ASK.n && (R[id].asked == null || d - R[id].asked >= TUR_ASK.gapD) && portById(id) && portById(id).mottak && id !== S.boat.port).sort((a, b) => R[b].n - R[a].n);
  for (const id of ids){ const q = portById(id), h = turNm(o, q.p) / v; if (h < TUR.cls.kort.h[0] || h >= TUR.cls.lang.h[1]) continue;
    const cls = h < TUR.cls.kort.h[1] ? 'kort' : h < TUR.cls.mid.h[1] ? 'mid' : 'lang', m = turBestAt(o, q, h, cls, me); if (!m) continue;
    m.ask = true; m.prem = TUR_ASK.prem; m.q = 'A'; m.base = Math.round(m.base * 1.2 / 100) * 100; m.hTot = Math.round(m.hTot * TUR_ASK.slackF); m.id = ++T.seq; m.until = S.t + TUR.life * 60; m.pay = turFinal(m); T.board.unshift(m);
    R[id].asked = d;
    msg(turManager(id), 'Jeg sa jeg skulle legge ei bestilling til deg: ' + fmt(m.kg, 0) + ' kg ' + SPECIES[m.sp].no.toLowerCase() + ', ' + Math.round(TUR_ASK.prem * 100) + ' % over markedsprisen og ' + kr(m.pay) + ' for turen, med god tid. Den ligger på tavla.',
      'I said I would lay an order for you: ' + fmt(m.kg, 0) + ' kg of ' + SPECIES[m.sp].en.toLowerCase() + ', ' + Math.round(TUR_ASK.prem * 100) + ' % over the market price and ' + kr(m.pay) + ' for the trip, with good time. It lies on the board.');
    if (typeof cloudEv === 'function') cloudEv('tur_ask', {id:m.id, to:id, n:R[id].n, kg:m.kg, pay:m.pay});
    return m; }
  return null;
}
// ---- the chain: three links for a manager who knows the boat (docs/planer/oppdrag-2.md K1, Jonas 30.10.2026 «Ja») ----
// Her own order (turAsk) is the first link. Landed, a second comes from the same place within the hour, always of another kind (a search
// for her species near the plant, freight from her quay, or a picture of the lighthouse by it), and the third is an order of hers again
// with a follow-on on the quay (what came of what the boat landed), told by her and written in Kystposten. Each link is paid as its
// kind and takes no place on the board; there is no chain bonus in kroner, the badge «Fast leverandør» is the reward. A link given
// up or run out ends the chain; what was paid stands.
const TUR_CHAIN = {n:3, life:48};
const TUR_CHAIN_END = [['Med det du har levert, fikk mottaket kontrakten med kjøperen i sør. Kaia skal bygges ut til våren.', 'With what you landed, the plant got the contract with the buyer in the south. The quay is to be extended in the spring.'],
  ['Takket være deg holdt mottaket åpent hele uka. Folk her vet hvem du er nå.', 'Thanks to you the plant kept open all week. People here know who you are now.'],
  ['Bestyreren fikk ros fra salgslaget for leveransene dine. Hun sier det videre.', 'The manager got praise from the sales organisation for your landings. She passes it on.']];
function turChainNext(prev){
  const T = turState(), o = turHere(), me = turMe(), plant = prev.chain ? prev.chain.to : prev.to, q = plant && portById(plant); if (!q) return null;
  const n = (prev.chain ? prev.chain.n : 1) + 1, id = prev.chain ? prev.chain.id : prev.id, sp = prev.chain ? prev.chain.sp : prev.sp;
  if (n > TUR_CHAIN.n || T.board.some(m => m.chain && m.chain.id === id) || T.act.some(m => m.chain && m.chain.id === id)) return null;
  let m = null;
  if (n < TUR_CHAIN.n){ const used = new Set(T.act.concat(T.board).map(x => x.to).filter(Boolean)), tries = [];
    if (prev.k !== 'lete') tries.push(() => turLete(o, 'mid', me, q.p, sp) || turLete(o, 'kort', me, q.p, sp));
    if (prev.k !== 'frakt') tries.push(() => turFrakt(o, 'kort', used, me, q.id) || turFrakt(o, 'mid', used, me, q.id));
    if (prev.k !== 'foto') tries.push(() => turFoto(o, 'kort', q.p) || turFoto(o, 'mid', q.p));
    for (const f of tries){ try { m = f(); } catch (e){ m = null; } if (m) break; } }
  else { const h = turNm(o, q.p) / turV(); if (h >= TUR.cls.kort.h[0] && h < TUR.cls.lang.h[1]){ const cls = h < TUR.cls.kort.h[1] ? 'kort' : h < TUR.cls.mid.h[1] ? 'mid' : 'lang'; m = turBestAt(o, q, h, cls, me);
      if (m){ m.prem = TUR_ASK.prem; m.q = 'A'; m.base = Math.round(m.base * 1.2 / 100) * 100; m.hTot = Math.round(m.hTot * TUR_ASK.slackF); } } }
  if (!m) return null;
  m.chain = {id, n, to:q.id, sp}; m.id = ++T.seq; m.until = S.t + TUR_CHAIN.life * 60; if (m.base == null) m.base = m.pay || 500; m.pay = turFinal(m); T.board.unshift(m);
  const w = turWhat(m);
  msg(turManager(q.id), n < TUR_CHAIN.n ? 'Takk for leveransen. Nå som du er her: ' + w[0] + '. Det er ledd to av tre, og det ligger på tavla.' : 'Siste leddet: ' + w[0] + ', ' + Math.round(TUR_ASK.prem * 100) + ' % over markedsprisen. Tre på rad, så er du fast leverandør hos oss.',
    n < TUR_CHAIN.n ? 'Thank you for the landing. Now that you are here: ' + w[1] + '. That is link two of three, and it lies on the board.' : 'The last link: ' + w[1] + ', ' + Math.round(TUR_ASK.prem * 100) + ' % over the market price. Three in a row, and you are a regular supplier of ours.');
  if (typeof cloudEv === 'function') cloudEv('tur_chain', {id:m.id, chain:id, n, to:q.id});
  return m;
}
// the chain ends: done, with the follow-on on the quay, the badge and the paper; broken, with a word and what was paid standing
function turChainEnd(m, ok){
  const q = portById(m.chain.to); if (!q) return;
  if (!ok){ msg(turManager(q.id), 'Det ble ikke noe av resten denne gangen. Det du leverte, er betalt. Neste gang, kanskje.', 'The rest came to nothing this time. What you landed is paid. Next time, perhaps.'); return; }
  const e = TUR_CHAIN_END[Math.abs([...String(m.chain.id)].reduce((a, c) => a * 31 + c.charCodeAt(0), 7)) % TUR_CHAIN_END.length];
  if (typeof achAdd === 'function') achAdd('kjede');
  pressPut('tur', {k:'kjede', to:q.id, sp:m.sp || undefined, kg:Math.round(m.kg || 0), nm:m.nm || 0});   // Kystposten (09h-press.js)
  msg(turManager(q.id), 'Tre på rad. ' + e[0] + ' Du er fast leverandør hos oss.', 'Three in a row. ' + e[1] + ' You are a regular supplier of ours.');
  if (typeof cloudEv === 'function') cloudEv('tur_chain', {id:m.id, chain:m.chain.id, n:m.chain.n, to:q.id, done:1});
}
// ---- the first mission ----
const TUR_FIRST = {nm:[1.5, 12], nmFar:35, kg:[20, 40], hTot:168};   // a few miles (the nearest harbour with a quay within 35 nm when none is near: the plants are up to 20 nm apart), a little mail, a game week
const turFirstDue = () => { const T = S.turer; return !!(S.landN >= 1 && !(typeof tutOn === 'function' && tutOn()) && !(T && (T.done.length || T.act.some(m => m.first) || T.board.some(m => m.first)))); };
function turFirst(o){
  const v = turV(), from = S.boat.status === 'port' ? portById(S.boat.port) : nearestPort(S.boat.pos); if (!from) return null;
  const way = turWay(), pick = S.boat.status === 'port' ? 0 : turNm(o, from.p) / v, room = cargoRoom();
  const kg = Math.round(clamp(Math.min(room * 0.6, BOAT.holdCap * 0.1), TUR_FIRST.kg[0], TUR_FIRST.kg[1]) / 10) * 10; if (room < kg) return null;
  for (const far of [TUR_FIRST.nm[1], TUR_FIRST.nmFar]){
    // the nearest first; a harbour on her way (within 15 nm of it) goes before it when it is at most half as far again
    const cand = PORTS.filter(q => q.id !== from.id && q.pier).map(q => ({q, nm:turNm(from.p, q.p)})).filter(x => x.nm >= TUR_FIRST.nm[0] && x.nm <= far).sort((a, b) => a.nm - b.nm);
    const onw = cand.length && way ? cand.find(x => turNm(x.q.p, way) < 15 && x.nm <= cand[0].nm * 1.5) : null; if (onw && onw !== cand[0]) cand.splice(0, 0, ...cand.splice(cand.indexOf(onw), 1));
    for (const {q, nm} of cand){ const h = pick + nm / v;
      if (!turCan(from.p, q.p, nm / v, false) || (pick && !turCan(o, from.p, pick, false))) continue;
      return {k:'frakt', cls:'kort', first:true, from:from.id, to:q.id, p:q.p, nm:Math.round((pick ? turNm(o, from.p) : 0) + nm), h, kg, what:[TUR_GOODS[1].no, TUR_GOODS[1].en], base:turFraktPay(h, TUR.cls.kort.f, kg), hTot:TUR_FIRST.hTot}; }
  }
  return null;
}
// laid on the board when it is due (from the app and every game hour), told once by the harbour it goes from
function turFirstEnsure(T = turState(), o = turHere()){
  if (!turFirstDue()) return null;
  const m = turFirst(o); if (!m) return null;
  m.id = ++T.seq; m.until = S.t + TUR_FIRST.hTot * 60; m.pay = turFinal(m); T.board.unshift(m);
  if (!T.firstTold){ T.firstTold = S.t; const f = portById(m.from), t = portById(m.to);
    msg(f.name, 'Har du plass til ' + fmt(m.kg, 0) + ' kg post og pakker til ' + t.name + '? Det er ' + Math.round(turNm(f.p, t.p)) + ' nautiske mil, og det haster ikke: ei uke har du. Oppdraget ligger klart på tavla i Oppdrag-appen, og det betaler ' + kr(m.pay) + '.',
      'Have you room for ' + fmt(m.kg, 0) + ' kg of mail and parcels for ' + t.name + '? It is ' + Math.round(turNm(f.p, t.p)) + ' nautical miles, and there is no hurry: you have a week. The mission lies ready on the board in the Orders app, and it pays ' + kr(m.pay) + '.');
    if (typeof cloudEv === 'function') cloudEv('tur_first', {id:m.id, nm:m.nm, kg:m.kg, pay:m.pay}); }
  return m;
}
// lost gear near the coast within a short trip: a string of nets if two can haul it, else a bank line one can
function turGarn(o){
  const c = TUR.cls.kort, v = turV(), nets = gearHands() >= GEAR.garn.crewMin && !!(S.pgear && S.pgear.nets && S.pgear.nets.length);
  for (let tries = 0; tries < 24; tries++){
    const a = Math.random() * Math.PI * 2, nm = 1.5 + Math.random() * Math.max(0.5, Math.min(c.h[1] * v * 0.45, 10) - 1.5), d = nm * NM / TUR.detour;
    const p = {x:o.x + Math.sin(a) * d, y:o.y - Math.cos(a) * d};
    try { if (isLandFar(p)) continue; const cd = coastDistFar(p); if (cd < 0.9 || cd > 6) continue; } catch (e){ continue; }   // off the shore, so the whole string lies in open water
    const h = 2 * turNm(o, p) / v + 1.5; if (h >= c.h[1] * 1.6 || !turCan(o, p, h, true)) continue;
    const owner = TUR_OWNERS[Math.floor(Math.random() * TUR_OWNERS.length)], kind = nets ? 'garn' : 'line', n = nets ? 4 + Math.floor(Math.random() * 5) : 1 + Math.floor(Math.random() * 2);
    const kg = Math.round(Math.min(BOAT.holdCap * 0.5, (nets ? n * 18 : n * 70) * (0.6 + Math.random() * 0.8)));
    return {k:'garn', cls:'kort', p, nm:Math.round(turNm(o, p)), h, kind, n, kgFish:kg, owner, base:turPay(h, TUR.keepF), hTot:h * 2.5 + 24};
  }
  return null;
}
// a boat with engine trouble: lying off the coast within a short or middle trip, smaller than yours, to the harbour nearest her. On the
// tow line she makes at most 5.5 knots (speedCap) and the engine burns half again as much (fuelLph)
const TUR_TOWV = 5.5;
// the value of a used boat of a length (the boat dealer's new prices for the small boats, about 60 % of them for one in use)
const TUR_VAL = [[5.5, 80000], [5.9, 95000], [7.9, 245000], [8.9, 750000], [10.6, 1150000], [12, 1500000]];
function turValue(L){ let i = 1; while (i < TUR_VAL.length - 1 && L > TUR_VAL[i][0]) i++; const [a, b] = [TUR_VAL[i - 1], TUR_VAL[i]], f = clamp((L - a[0]) / (b[0] - a[0]), 0, 1); return Math.round((a[1] + (b[1] - a[1]) * f) * 0.6 / 1000) * 1000; }
// the salvage reward: the time and costs (as the board pays for time) and a share of the value by the danger (0 out in open water,
// 1 within a few hundred metres of land), never more than the value
// (m.hold, steg 155: set when the tow is made, turTowHold; a tow taken before it has none and is paid what was promised)
const turSalvage = (m, danger) => Math.min(m.value, Math.round((turPay(m.h, TUR.cls[m.cls].f, m.hold) + m.value * (0.03 + 0.12 * clamp(danger, 0, 1))) * (m.pf || 1) / 100) * 100);
const turDanger = p => { try { return clamp(1 - (coastDistFar(p) - 0.2) / 2, 0, 1); } catch (e){ return 0.5; } };
// fix: a fixed place (the race's tasks, 09o-kapplop.js, KL1b): {p, rnd: the draw for the boat}. She is towed to the harbour with a quay
// nearest her (the pier the board's tows need too), and she lies 0.5 to 8 km off the shore (null if not)
function turSlep(o, cls, fix = null){
  const c = TUR.cls[cls] || TUR.cls.kort, v = turV(), tv = Math.min(TUR_TOWV, v * 0.75), rnd = fix && fix.rnd || Math.random;
  for (let tries = 0; tries < (fix ? 1 : 24); tries++){
    const a = rnd() * Math.PI * 2, nm = 1.5 + rnd() * Math.max(0.5, Math.min(c.h[1] * v * 0.5, 14) - 1.5), d = nm * NM / TUR.detour;
    const p = fix ? {x:fix.p.x, y:fix.p.y} : {x:o.x + Math.sin(a) * d, y:o.y - Math.cos(a) * d};
    try { if (isLandFar(p)) continue; const cd = coastDistFar(p); if (cd < 0.5 || cd > 8) continue; } catch (e){ continue; }
    let port = fix ? null : nearestPort(p); if (fix){ let bd = 1e9; for (const q of PORTS) if (q.pier && !q.naust){ const dd = dist(q.p, p); if (dd < bd){ bd = dd; port = q; } } }
    if (!port || !port.pier) continue;
    const h = turNm(o, p) / v + turNm(p, port.p) / tv + 0.5; if (!fix && (h < c.h[0] || h >= c.h[1] || !turCan(o, p, h, false) || !turCan(p, port.p, h, false))) continue;
    const L = Math.round(clamp((BOAT.len || 7) * (0.75 + rnd() * 0.2), 5.5, 12) * 10) / 10;
    const m = {k:'slep', cls:fix ? 'lop' : cls, to:port.id, p, nm:Math.round(turNm(o, p) + turNm(p, port.p)), h, reach:turNm(o, p) / v, boat:TUR_BOATS[Math.floor(rnd() * TUR_BOATS.length)],
      owner:TUR_OWNERS[Math.floor(rnd() * TUR_OWNERS.length)], L, B:Math.round(L * 0.34 * 10) / 10, T:Math.round(L * 0.13 * 10) / 10, hd:rnd() * Math.PI * 2, liv:Math.floor(rnd() * 4),
      value:turValue(L), hold:turTowHold(L), hTot:h * 2.5 + 12};
    if (fix){ m.base = 0; return m; }
    m.payLo = turSalvage(m, 0); m.payHi = turSalvage(m, 1); m.base = turSalvage(m, turDanger(p));
    return m;
  }
  return null;
}
// a boat that called PAN-PAN on channel 16 with engine failure (core/14b-sikkerhet.js sosAnswer, Ø11.7 L8, sjøloven § 135): the answer
// takes her as a tow at once, outside the board and its limit of two (the call is not an offer), with the salvage of turSlep for the
// ship (her value, the danger and the time), the harbour nearest her with a quay, and honour when she lies there (turDock)
function turSos(Q){
  const T = turState(), o = S.boat.pos, p = {x:Q.x, y:Q.y}, v = turV(), tv = Math.min(TUR_TOWV, v * 0.75);
  let port = null, bd = 1e9; for (const q of PORTS) if (q.pier){ const d = dist(q.p, p); if (d < bd){ bd = d; port = q; } }
  if (!port) port = nearestPort(p); if (!port) return null;
  const h = turNm(o, p) / v + turNm(p, port.p) / tv + 0.5, cls = h < TUR.cls.kort.h[1] ? 'kort' : h < TUR.cls.mid.h[1] ? 'mid' : 'lang', L = Q.L || 8;
  const m = {k:'slep', cls, to:port.id, p, nm:Math.round(turNm(o, p) + turNm(p, port.p)), h, reach:turNm(o, p) / v, boat:Q.boat, owner:TUR_OWNERS[Math.floor(mobRnd('sosw') * TUR_OWNERS.length) % TUR_OWNERS.length],
    L, B:Math.round(L * 0.34 * 10) / 10, T:Math.round(L * 0.13 * 10) / 10, hd:Q.hd || 0, liv:Q.liv || 0, value:turValue(L), hold:turTowHold(L), hTot:h * 2.5 + 12, sos:Q.id};
  m.base = turSalvage(m, turDanger(p));
  m.id = ++T.seq; m.t0 = S.t; m.due = S.t + Math.round(m.hTot * 60); m.vid = S.cur; m.pay = turFinal(m); m.pf = m.pay / Math.max(1, m.base); m.payLo = turSalvage(m, 0); m.payHi = turSalvage(m, 1); m.stage = 'reach';
  T.act.push(m);
  msg(m.owner, 'Takk for at dere svarte! «' + m.boat + '» har motorstopp og driver mot land ved ' + mobLL(m.p) + '. Vi har slepetauet klart.', 'Thank you for answering! The «' + m.boat + '» has engine failure and is drifting towards land at ' + mobLLen(m.p) + '. We have the tow line ready.');
  log('Tok oppdraget: ' + turWhat(m)[0] + ', etter PAN-PAN på kanal 16.', 'Took the mission: ' + turWhat(m)[1] + ', after a PAN-PAN on channel 16.');
  if (typeof cloudEv === 'function') cloudEv('tur_take', {id:m.id, k:m.k, cls:m.cls, nm:m.nm, min:turMinR(m.h), allow:turMinR(m.hTot), sos:1});
  return m;
}
// the missions taken and the race's tasks under way (09o-kapplop.js lopTasks, KL1b): the tasks lie in S.lop.run, not on the board and not
// among the missions taken (no place, no pay, outside the brake on the board), but the tow, the station, the echo line and the picture
// are done by the same minute, quay and camera as the missions'
const turActs = () => { const T = S.turer, a = T && T.act || [], l = typeof lopTasks === 'function' ? lopTasks() : []; return l.length ? a.concat(l) : a; };
// (turTowing feeds speedCap and fuelLph every tick: no arrays made here)
const turTowM = () => { const T = S.turer, f = m => m.k === 'slep' && m.stage === 'tow' && m.vid === S.cur, a = T && T.act.find(f); if (a) return a;
  const r = S.lop && S.lop.run; return r && r.st === 'run' && r.vid === S.cur && r.tasks ? r.tasks.find(m => m.st === 'go' && f(m)) || null : null; };
const turTowing = () => !!turTowM();
// the boats in missions for npcStates (05-vessels.js): lying still where she broke down, then on the line astern of the boat towing her
function turNpcs(){
  const Q = typeof sosNpc === 'function' ? sosNpc() : null;   // (the boat that called on channel 16 while the call stands, 14b-sikkerhet.js)
  const A = turActs(); if (!A.length) return Q ? [Q] : [];
  const out = Q ? [Q] : [];
  for (const m of A){ if (m.k !== 'slep') continue;
    let p = m.p, hd = m.hd || 0, v = 0, st = 'idle';
    if (m.stage === 'tow'){ const bt = m.vid === S.cur ? S.boat : ((S.fleet || []).find(x => x.id === m.vid) || {}).boat;
      if (bt && bt.pos){ hd = bt.heading || 0; const back = 0.035 + (m.L || 8) / 2000 + (BOAT.len || 7) / 2000; p = {x:bt.pos.x - Math.sin(hd) * back, y:bt.pos.y + Math.cos(hd) * back}; v = bt.status === 'sailing' ? bt.v || 0 : 0; st = 'tow'; m.p = p; m.hd = hd; } }
    out.push({id:'t' + m.id, name:m.boat, type:'sjark', p, hd, cog:hd, v:Math.round(v * 10) / 10, st, coast:true, tur:true, L:m.L, B:m.B, T:m.T, liv:m.liv});
  }
  return out;
}
// every minute while a tow is to be made: lying still within 150 m of her, the line goes over, and the way to the harbour is found
function turMinute(){
  const T = S.turer, A = turActs(); if (!A.length) return;
  const b = S.boat;
  if (T && T.act.length) turStuck(T, b);
  for (const m of A.slice()){ if (m.k === 'prove' && m.vid === S.cur) turProveMinute(m, b); if (m.k === 'lete' && m.vid === S.cur) try { turLeteMinute(m, b); } catch (e){ console.warn('turLete', e); }
    if (m.ev && !m.ev.done && m.vid === S.cur && ['sailing', 'fishing'].includes(b.status) && S.t - m.t0 >= m.ev.at) try { turEventFire(m, b); } catch (e){ m.ev.done = true; console.warn('turEvent', e); }
    if (m.k !== 'slep') continue;
    // she drifts with the wind, about 3 % of it, toward the side it blows to; never so fast that she reaches land before three times
    // the time it takes to get to her (so it is always done without trim), and on land she is lost and there is no salvage
    if (m.stage === 'reach'){ const H = S.t / 60, W = windAt(H), from = windDir(H) + 180 - gridGamma(m.p), a = from * Math.PI / 180;
      if (m.cap == null){ let cd = 1; try { cd = coastDistFar(m.p); } catch (e){} m.cap = 0.8 * cd / Math.max(0.5, 3 * (m.reach || 1)) / 60; }
      const d = Math.min(W * 0.03 * 60 / 1000, m.cap); m.p = {x:m.p.x + Math.sin(a) * d, y:m.p.y - Math.cos(a) * d};
      let ashore = false; try { ashore = isLandFar(m.p) || coastDistFar(m.p) < 0.03; } catch (e){}
      if (ashore){ msg(m.owner, '«' + m.boat + '» drev på land før hjelpen kom fram. Kystredningen tar henne av.', 'The «' + m.boat + '» drifted ashore before help came. The rescue service takes her off.');
        turEnd(m, false, turL('«' + m.boat + '» drev på land. Ingen bergelønn.', 'The «' + m.boat + '» drifted ashore. No salvage reward.'), 'ashore'); continue; }
      // «Kjør dit» leads to where she lay when it was tapped (turSail keeps the route and her id in TUR.til): as your boat comes near it, the route
      // goes on to where she lies now. Before, your boat stopped up to a kilometre from her and no line went over (discord:90)
      // the boat under way to her is the one that takes her in tow, also when another of yours took the mission (not in the race, which has
      // its own boat): from the minute she casts off, since depart() can say no, and a departure that waits for the freight can be cancelled
      const pl = ['unmooring', 'sailing'].includes(b.status) ? S.plan : null, w = pl && pl.wps[pl.wps.length - 1], to = !!w && TUR.til.get(pl) === m.id;
      if (to && m.cls !== 'lop') m.vid = S.cur;
      if (to && m.vid === S.cur && dist(w, m.p) > 0.1 && dist(b.pos, w) < 0.3 + (b.v || 0) * NM / 30){
        const q = {x:m.p.x + Math.sin(a) * d * 2 + 0.06, y:m.p.y - Math.cos(a) * d * 2, port:null, fish:0}; let clear = false; try { clear = !groundCheck(w, q); } catch (e){}
        if (clear) pl.wps.push(q); } }
    if (m.vid !== S.cur) continue;
    // (not while nets, a line or pots are set or hauled: the haul took no end and no gear could be hauled after it, tilbakemelding #1707; the tow is made fast after)
    if (m.stage === 'reach' && !b.gop && ['idle', 'fishing'].includes(b.status) && (b.v || 0) < 1.5 && dist(b.pos, m.p) < 0.15){
      m.stage = 'tow'; m.danger = turDanger(m.p); b.status = 'idle'; b.v = 0; S.plan = null;
      log('Slepet er festet til «' + m.boat + '». Vi tar henne inn til ' + portById(m.to).name + '.', 'The tow line is fast to the «' + m.boat + '». We take her in to ' + portById(m.to).name + '.');
      if (typeof toast === 'function') toast(turL('Slepet er festet. Går mot ' + portById(m.to).name + '.', 'The tow is fast. Heading for ' + portById(m.to).name + '.'));
      if (typeof turGo === 'function') setTimeout(() => turGo(m.id), 0);
    }
    // the boat itself in tow (the rescue service, 05-vessels.js rescue): the line is let go and the other boat waits for help
    if (m.stage === 'tow' && b.status === 'tow'){ msg(m.owner, 'Vi får vente på Kystredningen. Takk for forsøket.', 'We will wait for the rescue service. Thank you for trying.'); turEnd(m, false, null, 'rescue'); }
  }
}
// The time you are stuck does not count against a deadline: aground, under tow, and in port with the hull on the slip after it (the
// deadline is the trip's, not the grounding's; tilbakemelding #48, 08.10.2026). Once, for the missions active when this came in, the
// time lost to the last grounding before it is given back (up to two days).
function turStuck(T, b){
  if (!T.credit){ T.credit = 1; const inc = (S.incidents || []).filter(i => i.k === 'aground');
    for (const m of T.act){ const i = inc.filter(x => x.t > (m.t0 || 0)).pop(); if (i && m.due) m.due += Math.min(48 * 60, Math.max(0, S.t - i.t)); } }
  const stuck = b.status === 'aground' || b.status === 'tow' || (b.status === 'port' && (S.jobs || []).some(j => j.kind === 'repair'));
  let gale = false; if (!stuck && b.status === 'port' && T.act.some(m => m.wx)) try { gale = windAt(S.t / 60, b.pos) >= 13.9; } catch (e){}
  for (const m of T.act) if (m.due && (stuck || (gale && m.wx))) m.due += 1;
}
// the survey's minute: fishing at the station counts its time (and what came up from then); the echo line counts its points, passed in
// order at no more than 8 knots (she slows to 7 as she comes to the line). Jigging she drifts: fishing begun at the station counts all
// its time there, as at a search mission's place (b.driftHome, turLeteMinute; tilbakemelding #1868), but not while
// you sleep alone aboard: nobody fishes then (sleepAlone), and only what she lies within the station's kilometre counts, as before
function turProveMinute(m, b){
  const home = b.driftHome, from = home && home.st === 'fishing' && !sleepAlone() && dist(home, m.p) < TUR.stasjonR ? home : b.pos;
  if (m.kind === 'stasjon' && m.stage === 'fish' && b.status === 'fishing' && dist(from, m.p) < TUR.stasjonR){
    const now = turHoldSp(); if (!m.h0) m.h0 = now; m.min = (m.min || 0) + 1;
    if (m.min < m.need) return;
    m.got = {}; for (const sp in now){ const d = now[sp] - (m.h0[sp] || 0); if (d > 0.5) m.got[sp] = Math.round(d); }
    if (!Object.keys(m.got).length){ m.bonusMax = 0; turPayOut(m, 'Havinstituttet', 'Stasjonen ga ingen fisk denne gangen. En tom stasjon er også en prøve.', 'The station gave no fish this time. An empty station is a sample too.'); return; }
    m.stage = 'measure';
    msg('Havinstituttet', 'Fint. Mål ti fisk på målebrettet og send oss lengdene. Målebrettet ligger på oppdraget i Oppdrag-appen.', 'Good. Measure ten fish on the board and send us the lengths. The board is on the mission in the Orders app.');
    if (typeof toast === 'function') toast(turL('Stasjonen er fisket. Mål ti fisk i Oppdrag-appen.', 'The station is fished. Measure ten fish in the Orders app.'));
  }
  if (m.kind === 'ekko' && m.stage === 'line'){ const q = m.pts[m.at]; if (!q) return; const d = dist(b.pos, q);
    if (d < 1 && S.plan && (S.plan.speed || 0) > TUR.ekkoV && b.status === 'sailing'){ S.plan.speed = TUR.ekkoV; S.plan.full = false; log('Slakker av til ' + TUR.ekkoV + ' knop for ekkoloddlinja.', 'Slowing to ' + TUR.ekkoV + ' knots for the echo line.'); }
    if (d >= 0.2) return;
    if ((b.v || 0) > TUR.ekkoMax + 0.5){ if (m.fast !== m.at){ m.fast = m.at; if (typeof toast === 'function') toast(turL('For fort for et godt ekkoloddbilde. Hold høyst 8 knop.', 'Too fast for a good echo picture. Keep to 8 knots at most.')); } return; }
    m.at++;
    if (m.at < m.pts.length){ log('Punkt ' + m.at + ' av 3 på ekkoloddlinja.', 'Point ' + m.at + ' of 3 on the echo line.'); return; }
    const saw = turEkkoSaw(m);
    turPayOut(m, 'Havinstituttet', 'Ekkoloddlinja er kommet inn. ' + saw[0], 'The echo line has come in. ' + saw[1]);
  }
}
// the season's move: where a species is landed most this month, 40 to 250 nm off, in season, catchable with the player's gear and with
// quota left. The kilos follow what the player has landed in a week, for the days left after the sailing there and back, by the sea time
// and the form (turForm), between half a hold and two, and never more than 70 % of what is left on the quota (Jonas 17.10.2026, #72:
// «oppnåelige, men ikke nødvendigvis enkle», and no cod to fish when there is no cod left on the quota)
function turSesong(o){
  const H = S.t / 60, mon = gDate(H).getUTCMonth(), v = turV(), cand = [];
  for (const q of turPlants()){ if (!q.mk || !q.mk.sp) continue; const nm = turNm(o, q.p); if (nm < 40 || nm > 250) continue;
    for (const sp in q.mk.sp){ const r = q.mk.sp[sp]; if (!SPECIES[sp] || !(r.months & (1 << mon)) || !spCatchable(sp, H) || !turSpOk(sp) || turRoom(sp, H) < 700) continue;
      cand.push({q, sp, nm, w:r.kg}); } }
  const best = cand.sort((a, b) => b.w - a.w).slice(0, 12).find(c => turCan(o, c.q.p, 0, false, false));
  if (!best) return null;
  const h = best.nm / v;
  // to the end of the week (Sunday night), or the next if this one is too short for the trip and the fishing
  const d = gDate(H), left = ((7 - d.getUTCDay()) % 7) * 24 + 24 - d.getUTCHours();
  const hTot = left >= h * 2.5 + 48 ? left : left + 168;
  const me = turMe(), own = turOwn(), hold = BOAT.holdCap, fishD = Math.max(1, (hTot - 2 * h) / 24);
  const perDay = own.wk > 0 ? own.wk / 7 : hold * 0.7 / 7, skill = clamp(1.1 + 0.04 * me.y, 1.1, 1.5) * turForm();
  let kg = clamp(perDay * fishD * skill, hold * 0.5, hold * 2); kg = Math.min(kg, turRoom(best.sp, H) * 0.7);
  kg = Math.round(kg / 100) * 100; if (kg < 300) return null;
  // the pay: a premium for the sailing there and back and for the hours of fishing the kilos take at the player's own pace
  const fishH = Math.min(hTot, kg / Math.max(own.kgPerH, hold / 20));
  return {k:'sesong', cls:'sesong', to:best.q.id, p:best.q.p, nm:Math.round(best.nm), h, sp:best.sp, kg, got:0, stage:0, paid:0, base:turPay(2 * h + fishH, TUR.keepF), hTot};
}
// the season's three stages (30.10.2026): the kilos each stage ends at (thirds, in hundreds, the last takes the rest) and the pay of each
// (thirds of the reward, the last takes the rest). Missions from before get them from their kilos as they are met
function turStages(m){
  const n = 3, kg = Math.max(100, m.kg || 100), step = Math.max(100, Math.round(kg / n / 100) * 100), pay = m.pay || 0, pStep = Math.round(pay / n / 100) * 100;
  const at = [], part = []; for (let i = 1; i <= n; i++){ at.push(i < n ? Math.min(kg, step * i) : kg); part.push(i < n ? pStep : pay - pStep * (n - 1)); }
  if (m.stage == null) m.stage = 0; if (m.paid == null) m.paid = 0;
  return {n, at, part};
}
// a landing near the season's place: the stages met are paid one by one, and the last one ends the mission
function turSesongStage(m){
  const st = turStages(m), name = portById(m.to).name, spn = [SPECIES[m.sp].no.toLowerCase(), SPECIES[m.sp].en.toLowerCase()];
  while (m.stage < st.n && (m.got || 0) >= st.at[m.stage]){
    const i = m.stage, part = st.part[i]; m.stage = i + 1;
    if (typeof cloudEv === 'function') cloudEv('tur_stage', {id:m.id, k:m.k, stage:m.stage, got:Math.round(m.got || 0), kg:m.kg, pay:part});
    if (m.stage < st.n){ m.paid = (m.paid || 0) + part; book('oppdrag', part, 'Sesongflytting, etappe ' + m.stage, 'Season\'s move, stage ' + m.stage); bankAfterIncome(part);
      msg('Kystposten', 'Etappe ' + m.stage + ' av ' + st.n + ' i ' + name + ': ' + fmt(m.got, 0) + ' kg ' + spn[0] + ' levert. Du får ' + kr(part) + ' nå, resten når sesongen er fisket (' + fmt(m.kg, 0) + ' kg).',
        'Stage ' + m.stage + ' of ' + st.n + ' at ' + name + ': ' + fmt(m.got, 0) + ' kg of ' + spn[1] + ' landed. You get ' + kr(part) + ' now, the rest when the season is fished (' + fmt(m.kg, 0) + ' kg).');
      log('Sesongflytting, etappe ' + m.stage + ' av ' + st.n + ' ferdig: ' + kr(part) + '.', 'Season\'s move, stage ' + m.stage + ' of ' + st.n + ' done: ' + kr(part) + '.'); }
    else { m.paid = (m.paid || 0) + part;
      turPayOut(m, 'Kystposten', 'Sesongen i ' + name + ' er fisket: ' + fmt(m.got, 0) + ' kg ' + spn[0] + ' levert.', 'The season at ' + name + ' is fished: ' + fmt(m.got, 0) + ' kg of ' + spn[1] + ' landed.', part); }
  }
}
// ---- survey fishing for Havforskningsinstituttet ----
// the lengths the board sees (cm, total length) of each species, a catch's usual span
const TUR_LEN = {torsk:[45, 95], hyse:[38, 62], sei:[45, 85], lange:[60, 120], brosme:[40, 70], kveite:[70, 140], steinbit:[45, 85], uer:[28, 45], breiflabb:[50, 100], lysing:[40, 80], makrell:[30, 40], sild:[25, 35], blakveite:[50, 90], rognkjeks:[30, 45], flyndre:[25, 40]};
const turGearOk = () => !!(S.boat.gear || (S.equip && S.equip.jukse > 0));
const turHoldSp = () => (S.hold || []).reduce((a, x) => (a[x.sp] = (a[x.sp] || 0) + x.kg, a), {});
// fix: a fixed place (the race's tasks, 09o-kapplop.js, KL1b): {p, kind:'stasjon' or 'ekko', rnd: the draw for the line's points}. The
// station is one game hour of fishing (kapplop.md), and the place must be open water 0.6 to 15 km off the shore (null if not)
function turProve(o, cls, fix = null){
  const c = TUR.cls[cls] || TUR.cls.kort, v = turV(), rnd = fix && fix.rnd || Math.random, ekko = fix ? fix.kind === 'ekko' : !turGearOk() || Math.random() < 0.4;
  for (let tries = 0; tries < (fix ? 12 : 40); tries++){
    const a = rnd() * Math.PI * 2, nm = 1 + rnd() * Math.max(0.5, Math.min(c.h[1] * v * 0.6, 40) - 1), d = nm * NM / TUR.detour;
    const p = fix ? {x:fix.p.x, y:fix.p.y} : {x:o.x + Math.sin(a) * d, y:o.y - Math.cos(a) * d};
    try { if (isLandFar(p)) { if (fix) return null; continue; } const cd = coastDistFar(p); if (cd < 0.6 || cd > 15){ if (fix) return null; continue; } } catch (e){ if (fix) return null; continue; }
    if (ekko){
      // three points on, each 0.8-1.6 km from the last, in open water all the way
      const pts = [p]; let ok = true, ang = rnd() * Math.PI * 2;
      for (let k = 1; k < 3 && ok; k++){ ang += (rnd() - 0.5) * 1.2; const L = 0.8 + rnd() * 0.8, q0 = pts[k - 1], q = {x:q0.x + Math.sin(ang) * L, y:q0.y - Math.cos(ang) * L};
        try { ok = !isLandFar(q) && !isLandFar({x:(q.x + q0.x) / 2, y:(q.y + q0.y) / 2}) && coastDistFar(q) >= 0.4; } catch (e){ ok = false; } pts.push(q); }
      if (!ok) continue;
      const len = (dist(pts[0], pts[1]) + dist(pts[1], pts[2])) / NM, h = turNm(o, p) / v + len / Math.min(v, TUR.ekkoV);
      if (fix) return {k:'prove', kind:'ekko', cls:'lop', p, pts, at:0, nm:Math.round(turNm(o, p) + len), h, base:0};
      // out, along the line and home again on her tank (it ends at sea, as the lost gear does)
      if (h < c.h[0] || h >= c.h[1] || 2 * (turNm(o, p) + len) > 0.75 * turRange() || !turCan(o, p, h, true)) continue;
      return {k:'prove', kind:'ekko', cls, p, pts, at:0, nm:Math.round(turNm(o, p) + len), h, base:turPay(h, c.f), hTot:h * 2.5 + 12};
    }
    // a station: fish there an hour (two on a middle trip), where fishing with the jig is allowed
    const need = fix || cls === 'kort' ? 60 : 120, h = turNm(o, p) / v + need / 60;
    if (fix){ try { if (typeof ruBlockMsg === 'function' && ruBlockMsg({p, len:BOAT.len, gear:'juksa', sp:null, hand:!(S.equip && S.equip.jukse > 0)})) return null; } catch (e){}
      return {k:'prove', kind:'stasjon', cls:'lop', p, need, min:0, nm:Math.round(turNm(o, p)), h, base:0, bonusMax:0}; }
    if (h < c.h[0] || h >= c.h[1] || !turCan(o, p, h, true)) continue;
    try { if (typeof ruBlockMsg === 'function' && ruBlockMsg({p, len:BOAT.len, gear:'juksa', sp:null, hand:!(S.equip && S.equip.jukse > 0)})) continue; } catch (e){}
    const base = turPay(h, TUR.keepF * 1.5);   // the catch at the station is the player's; the measuring is the work
    return {k:'prove', kind:'stasjon', cls, p, need, min:0, nm:Math.round(turNm(o, p)), h, base, bonusMax:Math.round(base * 0.2 / 100) * 100, hTot:h * 2.5 + 12};
  }
  return null;
}
// the ten fish on the board: of the species caught at the station, by weight, at lengths of their span (the same each time it is opened)
function turProveFish(m){
  if (m.fish) return m.fish;
  const got = Object.entries(m.got || {}).filter(([sp]) => SPECIES[sp]), tot = got.reduce((a, x) => a + x[1], 0) || 1, out = [];
  // (the board's ids are numbers; a race task's is text, 'lnk-1:2f', which made every draw h2(NaN) and ten fish of one length)
  const id = typeof m.id === 'number' ? m.id : hashStr(String(m.id)) & 0xffffff;
  for (let i = 0; i < 10; i++){
    let r = h2(id * 31 + i, 517) * tot, sp = got.length ? got[0][0] : 'torsk'; for (const [k, kg] of got){ if (r < kg){ sp = k; break; } r -= kg; }
    const R = TUR_LEN[sp] || [30, 70], cm = Math.round((R[0] + (R[1] - R[0]) * Math.pow(h2(id * 31 + i, 733), 0.8)) * 10) / 10;
    out.push({sp, cm, c0:Math.floor(cm - 24 * (0.3 + 0.45 * h2(id * 31 + i, 911)))});
  }
  m.meas = m.meas || []; return m.fish = out;
}
// the measurements sent: the institute pays the time, and up to a fifth more the closer the board was read (within half a centimetre all)
function turProveDone(m){
  if (!m.fish || (m.meas || []).length < m.fish.length) return;
  const err = m.fish.reduce((a, f, i) => a + Math.abs(m.meas[i] - f.cm), 0) / m.fish.length, bonus = Math.round((m.bonusMax || 0) * clamp(1 - (err - 0.5) / 2.5, 0, 1) / 100) * 100;
  m.err = Math.round(err * 10) / 10; m.pay += bonus;
  turPayOut(m, 'Havinstituttet', 'Takk for prøvene fra stasjonen ved ' + coordStr(m.p) + '. Ti fisk målt, i snitt ' + fmt(err, 1) + ' cm fra riktig lengde.', 'Thank you for the samples from the station at ' + coordStr(m.p) + '. Ten fish measured, on average ' + fmt(err, 1) + ' cm from the right length.');
}
// what the echo sounder saw along the line: where the fish stood thickest, by the fish model's own density (12-heat.js heatSample)
function turEkkoSaw(m){
  try { let best = null; const H = S.t / 60, nm = ['torsk', 'hyse', 'sei'];
    for (let k = 0; k < 2; k++) for (let i = 0; i <= 6; i++){ const f = i / 6, a = m.pts[k], b = m.pts[k + 1], v = heatSample({x:a.x + (b.x - a.x) * f, y:a.y + (b.y - a.y) * f}, H);
      for (let j = 0; j < 3; j++) if (!best || v[j] > best.v) best = {v:v[j], sp:nm[j], leg:k}; }
    if (!best || best.v < 0.5) return ['Linja viste lite fisk i dag, og det er også et svar.', 'The line showed little fish today, and that is an answer too.'];
    return ['Ekkoloddet viste mest ' + SPECIES[best.sp].no.toLowerCase() + ' mellom punkt ' + (best.leg + 1) + ' og ' + (best.leg + 2) + '.', 'The echo sounder showed most ' + SPECIES[best.sp].en.toLowerCase() + ' between points ' + (best.leg + 1) + ' and ' + (best.leg + 2) + '.'];
  } catch (e){ return ['', '']; }
}
// ---- a picture of a lighthouse for Kystposten ----
const FYR = /*@include(data/fyr.json)*/null;
const TUR_LYS = {
  sol:{no:'i lav sol', en:'in low sun', ok:(H, p) => { const e = sunAt(H, p).el; return e > -1 && e < 6; }},
  natt:{no:'mens fyret lyser', en:'with the light lit', ok:(H, p) => sunAt(H, p).el < -4},
  nordlys:{no:'under nordlyset', en:'under the northern lights', ok:(H, p) => auroraAt(H, p) >= 0.3},
  uvaer:{no:'i uvær', en:'in heavy weather', ok:H => windAt(H) >= 10.8}
};
const turFyrName = m => /fyr/i.test(m.fyr.name) ? m.fyr.name : m.fyr.name + ' fyr';
// the next time the light it asks for comes, within the deadline (game hours), or null
function turLysNext(m, from){ if (!m.lys) return from; const end = (m.due || S.t + m.hTot * 60) / 60; for (let t = from; t <= end; t += 0.25) if (TUR_LYS[m.lys].ok(t, m.fyr)) return t; return null; }
// fix: a fixed place instead of the draw (the race's tasks, 09o-kapplop.js, KL1b): {fyr: the light's name in fyr.json, lys: the light it
// asks for or null, rnd: the draw for the place to take it from}. No class, no range and no pay: the board never asks with fix
function turFoto(o, cls, near = null, fix = null){
  if (!FYR || !FYR.length) return null;
  const c = TUR.cls[cls] || TUR.cls.kort, v = turV(), H = S.t / 60, open = (VESSELS[S.boat.type] || {}).cls === 'open', warn = (BOAT.risk || [1.5])[0], rnd = fix && fix.rnd || Math.random;
  const cand = fix ? FYR.filter(f => f[3] === fix.fyr).map(f => ({f, h:turNm(o, {x:f[0], y:f[1]}) / v + 0.3}))
    : FYR.map(f => ({f, h:turNm(o, {x:f[0], y:f[1]}) / v + 0.3})).filter(x => x.h >= c.h[0] && x.h < c.h[1] && (!near || turNm(near, {x:x.f[0], y:x.f[1]}) <= 15));
  for (let n = 0; n < 12 && cand.length; n++){
    const {f, h} = cand.splice(Math.floor(rnd() * cand.length), 1)[0], L = {x:f[0], y:f[1]};
    // where to take it from: open water half a kilometre to a kilometre and a bit off the light
    let ap = null;
    for (let k = 0; k < 12 && !ap; k++){ const a = k * Math.PI / 6 + rnd() * 0.4, r = 0.5 + rnd() * 0.7, q = {x:L.x + Math.sin(a) * r, y:L.y - Math.cos(a) * r};
      try { if (!isLandFar(q) && coastDistFar(q) >= 0.15) ap = q; } catch (e){} }
    if (fix){ if (!ap) return null; return {k:'foto', cls:'lop', p:ap, fyr:{x:L.x, y:L.y, h:f[2], name:f[3]}, lys:fix.lys || null, nm:Math.round(turNm(o, ap)), h, base:0}; }
    if (!ap || !turCan(o, ap, h, true)) continue;   // out and home again
    // a light it asks for only when it comes (an hour of it at least) between arriving and the deadline; heavy weather not for an open
    // boat, nor more sea than she is rated for
    const hTot = h * 2.5 + 12, can = k => { if (k === 'uvaer' && open) return false; let n2 = 0;
      for (let t = H + h; t <= H + hTot - 0.5; t += 0.5) if (TUR_LYS[k].ok(t, L) && (k !== 'uvaer' || hsAtFc(ap, t, H) <= warn)) n2++; return n2 >= 2; };
    const want = Math.random() < 0.55 ? ['nordlys', 'sol', 'natt', 'uvaer'].filter(can) : [], lys = want.length ? want[Math.floor(Math.random() * want.length)] : null;
    return {k:'foto', cls, p:ap, fyr:{x:L.x, y:L.y, h:f[2], name:f[3]}, lys, nm:Math.round(turNm(o, ap)), h, base:Math.round(turPay(h, c.f) * (lys ? 1.25 : 1) / 100) * 100, hTot};
  }
  return null;
}
// the lighthouse mission the boat is near enough to take its picture
function turFotoAt(){ return turActs().find(m => m.k === 'foto' && m.vid === S.cur && dist(S.boat.pos, m.fyr) <= TUR.fotoR) || null; }
// the picture: seen is the 3D view's word on it (G3.seen: in front and nothing in the way), null without the 3D view (then 1.5 km is
// near enough); img the picture itself (kept on this device only, for the paper). A reason it is not taken, or null when it is
function turFotoTake(m, seen, img){
  const H = S.t / 60, d = dist(S.boat.pos, m.fyr);
  if (d > TUR.fotoR) return turL('Gå nærmere fyret, innen 3 km.', 'Go closer to the lighthouse, within 3 km.');
  if (seen){ if (!seen.front) return turL('Fyret er ikke i bildet. Snu kameraet mot det.', 'The lighthouse is not in the picture. Turn the camera toward it.');
    if (!seen.clear) return turL('Noe står i veien for fyret. Finn et sted der du ser det.', 'Something stands in front of the lighthouse. Find a place where you see it.'); }
  else if (d > TUR.fotoNo3d) return turL('Gå nærmere fyret, innen 1,5 km.', 'Go closer to the lighthouse, within 1.5 km.');
  if (m.lys && !TUR_LYS[m.lys].ok(H, m.fyr)){ const t = turLysNext(m, H);
    return turL('Kystposten vil ha bildet ' + TUR_LYS[m.lys].no + '.' + (t != null ? ' Det kommer ca. kl. ' + hm(t) + (Math.floor(t / 24) !== Math.floor(H / 24) ? ' ' + dayStr(t) : '') + '.' : ''), 'The paper wants the picture ' + TUR_LYS[m.lys].en + '.' + (t != null ? ' It comes at about ' + hm(t) + (Math.floor(t / 24) !== Math.floor(H / 24) ? ' ' + dayStr(t) : '') + '.' : '')); }
  const name = turFyrName(m), how = m.lys ? [' ' + TUR_LYS[m.lys].no, ' ' + TUR_LYS[m.lys].en] : ['', ''];
  if (img && typeof turFotoKeep === 'function') turFotoKeep(m.id, img);
  // in the paper (09h-press.js): the others read of it, the picture is only in one's own
  const fi = FYR.findIndex(f => f[3] === m.fyr.name && Math.abs(f[0] - m.fyr.x) < 0.01 && Math.abs(f[1] - m.fyr.y) < 0.01);
  pressPut('foto', m.lys ? {fyr:fi, lys:m.lys} : {fyr:fi}, img ? {img:m.id} : null);
  if (typeof kkFyr === 'function') kkFyr(fi);   // Kystkartet (09m-kystkart.js)
  turPayOut(m, 'Kystposten', 'Takk for bildet av ' + name + how[0] + '. Det står i avisa i dag.', 'Thank you for the picture of ' + name + how[1] + '. It is in the paper today.');
  return null;
}
// the candidates for the board, made from where the boat is: a short order or freight, help at sea, another short, a middle and a long
// one (a newcomer another short), and from the third year the season's move. Never two of the kinds there is one of (survey, picture,
// tow, lost gear, season) on the board and among those taken
function turMake(){
  const T = turState(), o = turHere(), used = new Set(T.act.concat(T.board).map(m => m.to).filter(Boolean)), B = [], me = turMe();
  const add = m => { if (m){ B.push(m); if (m.to) used.add(m.to); } };
  const has = k => T.act.some(m => m.k === k) || T.board.some(m => m.k === k) || B.some(m => m.k === k);
  // the first of a weighted draw that the boat can do (a weight's key Math.random() ** (1 / w): the heavier, the likelier first)
  const draw = list => { for (const [, f] of list.filter(x => x[0] > 0).map(x => [Math.pow(Math.random(), 1 / x[0]), x[1]]).sort((a, b) => b[0] - a[0])){ const m = f(); if (m) return m; } return null; };
  const prove = cls => () => has('prove') ? null : turProve(o, cls), foto = cls => () => has('foto') ? null : turFoto(o, cls), lete = cls => () => has('lete') ? null : turLete(o, cls, me);
  try {
    const garn = !has('garn');
    add(draw([[1, () => turBest(o, 'kort', used)], [1, () => turFrakt(o, 'kort', used)], [0.6, prove('kort')], [0.5, foto('kort')]]));
    // help at sea: lost gear or a boat with engine trouble, one of each at most
    const slep = !has('slep'), help = () => (Math.random() < 0.5 ? (garn && turGarn(o)) || (slep && turSlep(o, 'kort')) : (slep && turSlep(o, 'kort')) || (garn && turGarn(o))) || null;
    add(help() || turFrakt(o, 'kort', used) || turBest(o, 'kort', used));
    if (B.filter(m => m.cls === 'kort').length < 2) add(draw([[1, () => turFrakt(o, 'kort', used)], [0.6, prove('kort')], [0.6, foto('kort')], [0.5, () => !has('slep') ? turSlep(o, 'kort') : null]]));
    add(draw([[1, () => turBest(o, 'mid', used)], [1, () => turFrakt(o, 'mid', used)], [0.4, () => !has('slep') ? turSlep(o, 'mid') : null], [0.6, prove('mid')], [0.6, foto('mid')], [0.8, lete('mid')]]));
    // the newcomer, until the first trip is done: one more short instead of the long; the season's move from the third year
    if (me.y < 1) add(turFrakt(o, 'kort', used) || turBest(o, 'kort', used));
    else add(draw([[1, () => turBest(o, 'lang', used)], [1, () => turFrakt(o, 'lang', used)], [0.8, foto('lang')]]));
    if (me.y >= 3 && !has('sesong')) add(turSesong(o));
  } catch (e){ console.warn('turMake', e); }
  return B;
}
// the board as the supply allows: one more place on it every refillH game hours (slowF times as slowly once the week's missions are
// over their share), at most boardMax; a mission taken uses its place, one that runs out on the board leaves its place for a new one.
// When the boat has moved far (once a game day at most, so the board is not rolled for the best offers) the missions there are made
// again from here, as many as there were. force: a full board (the tests)
function turEnsure(force){
  const T = turState(), o = turHere(), H = S.t / 60, day = Math.floor((H - 6) / 24);
  T.board = T.board.filter(m => m.until > S.t);
  if (T.slots == null) T.slots = TUR.boardMax;
  const dH = Math.max(0, S.t - (T.slotT == null ? S.t : T.slotT)) / 60; T.slotT = S.t;
  T.slots = Math.min(TUR.boardMax, T.slots + dH / (TUR.refillH * (turSlow() ? TUR.slowF : 1)));
  const moved = T.at && dist(o, T.at) > TUR.move && T.mvDay !== day;
  if (moved) T.mvDay = day;
  const want = force ? TUR.boardMax : Math.min(TUR.boardMax, Math.floor(T.slots + 1e-6));
  if (force || moved || !T.at){ T.board = []; T.at = {t:S.t, x:o.x, y:o.y}; T.mkT = null; }
  // (made again at most once a game hour while it cannot be filled: far out there may be little to offer, and the app asks often)
  if (T.board.length < want && (force || moved || T.mkT == null || S.t - T.mkT >= 60 || S.t < T.mkT)){ T.mkT = S.t;
    // the kinds and classes not on the board yet first, so it stays a mix
    const C = turMake(), on = new Set(T.board.map(m => m.k + m.cls)), pick = C.filter(m => !on.has(m.k + m.cls)).concat(C.filter(m => on.has(m.k + m.cls)));
    for (const m of pick){ if (T.board.length >= want) break; m.id = ++T.seq; m.until = S.t + TUR.life * 60; if (m.base == null) m.base = m.pay || 500; m.pay = turFinal(m); T.board.push(m); }
  }
  turFirstEnsure(T, o);   // (the newcomer's first mission, on top, taking no place)
  try { turAsk(T, o); } catch (e){ console.warn('turAsk', e); }   // (the manager's own order, the same)
  return T;
}
// where the boat is going: the end of the route she sails, else the plant she has landed at most of late (her last eight landings)
function turWay(){
  const pl = S.plan; if (pl && pl.wps && pl.wps.length && !pl.halt){ const w = pl.wps[pl.wps.length - 1]; return {x:w.x, y:w.y}; }
  const n = {}; for (const s of (S.sales || []).filter(x => x.v === S.cur).slice(-8)) if (s.port) n[s.port] = (n[s.port] || 0) + 1;
  const pid = Object.keys(n).sort((a, c) => n[c] - n[a])[0], q = pid && portById(pid); return q ? {x:q.p.x, y:q.p.y} : null;
}
// what a mission adds to that way, in real minutes (null without a way, or for the season's week): the job's own legs and work, then on
// to where she was going, against going there straight
function turDetour(m, way = turWay(), o = turHere()){
  if (!way || m.k === 'sesong') return null;
  const v = turV(), P = id => portById(id) ? portById(id).p : null; let via = null;
  try {
    if (m.k === 'frakt'){ const f = P(m.from), t = P(m.to); if (f && t) via = (turNm(o, f) + turNm(f, t) + turNm(t, way)) / v; }
    else if (m.k === 'best'){ const t = P(m.to); if (t) via = (turNm(o, t) + turNm(t, way)) / v; }
    else if (m.k === 'slep'){ const t = P(m.to); if (t) via = turNm(o, m.p) / v + turNm(m.p, t) / Math.min(TUR_TOWV, v * 0.75) + 0.5 + turNm(t, way) / v; }
    else if (m.k === 'prove' && m.kind === 'ekko'){ const len = (dist(m.pts[0], m.pts[1]) + dist(m.pts[1], m.pts[2])) / NM; via = turNm(o, m.pts[0]) / v + len / Math.min(v, TUR.ekkoV) + turNm(m.pts[2], way) / v; }
    else { const work = m.k === 'prove' ? m.need / 60 : m.k === 'lete' ? TUR_LETE.spots * TUR_LETE.need / 60 : m.k === 'garn' ? 1.5 : 0.3; via = (turNm(o, m.p) + turNm(m.p, way)) / v + work; }
  } catch (e){ return null; }
  return via == null ? null : turMinR(Math.max(0, via - turNm(o, way) / v));
}
// A preview for one ordinary freight slot, in the board's stable order. No new draw, rerouting or change
// to the offer. The cargo name sticks only when taken, and then stays aboard after the calendar closes.
const TUR_POST = [['julepost', 'Christmas mail'], ['julegaver', 'Christmas presents'], ['julemat', 'Christmas provisions']];
function turJulepost(board, ms = worldNow()){
  if (!julOn(ms)) return null;
  const m = board.find(x => x.k === 'frakt' && !x.first && !x.chain && !x.ask && !x.lop && ['kort', 'mid', 'lang'].includes(x.cls) && Number.isInteger(x.id) && x.id > 0);
  if (!m) return null;
  const what = ms >= Date.UTC(2026, 11, 30, 23) ? ['nyttårspakker', 'New Year parcels'] : TUR_POST[m.id % TUR_POST.length];
  return {...m, what, jul:1};
}
// ---- taking, doing and finishing ----
function turTake(id){
  const T = turState(), m = T.board.find(x => x.id === id); if (!m) return turL('Oppdraget er ikke lenger på tavla.', 'The mission is no longer on the board.');
  if (T.act.length >= TUR.maxAct) return turL('Du har allerede to oppdrag. Fullfør eller gi fra deg ett først.', 'You already have two missions. Finish or give one up first.');
  if (m.k === 'frakt' && cargoRoom() < m.kg) return turL('Det er ikke plass på dekk eller i lasterommet. Lever fangsten først.', 'There is no room on deck or in the hold. Land the catch first.');
  const post = turJulepost(T.board);
  if (post && post.id === id){ m.what = post.what; m.jul = 1; }
  T.board.splice(T.board.indexOf(m), 1); if (!m.first && !m.ask && !m.chain) T.slots = Math.max(0, (T.slots == null ? TUR.boardMax : T.slots) - 1);   // (its place on the board is used; the first mission, the manager's own order and a chain's links have none)
  m.t0 = S.t; m.due = S.t + Math.round(m.hTot * 60); m.vid = S.cur;
  if (m.base == null) m.base = m.pay || 500; m.pay = turFinal(m);
  if (m.k === 'slep'){ m.pf = m.pay / Math.max(1, m.base); m.payLo = turSalvage(m, 0); m.payHi = turSalvage(m, 1); }
  if (m.k === 'prove' && m.bonusMax) m.bonusMax = Math.round(m.pay * 0.2 / 100) * 100;
  if (m.k === 'best'){ const O = ordState(); O.active.push({id:++O.seq, cust:m.cust, port:m.to, sp:m.sp, kg:m.kg, left:m.kg, q:m.q, prem:m.prem || 0.1, bonus:m.pay, offerUntil:S.t, days:Math.ceil(m.hTot / 24), due:m.due, tur:m.id}); m.ord = O.seq; }
  if (m.k === 'best'){ const n = turRepN(m.to), dd0 = gDate(m.due / 60), when = (typeof DAYS !== 'undefined' ? DAYS.no[dd0.getUTCDay()] + ' ' + dd0.getUTCDate() + '. ' + MONS.no[dd0.getUTCMonth()] : '') , whenEn = (typeof DAYS !== 'undefined' ? DAYS.en[dd0.getUTCDay()] + ' ' + dd0.getUTCDate() + ' ' + MONS.en[dd0.getUTCMonth()] : '');
    msg(turManager(m.to), (m.ask ? 'Fint at du tar den. ' : n >= 3 ? 'Deg kjenner jeg. ' : n >= 1 ? 'Du har levert hos oss før. ' : '') + 'Vi venter på ' + fmt(m.kg, 0) + ' kg ' + SPECIES[m.sp].no.toLowerCase() + ' innen ' + when + '. Kaia er klar når du kommer.',
      (m.ask ? 'Good that you take it. ' : n >= 3 ? 'You I know. ' : n >= 1 ? 'You have landed with us before. ' : '') + 'We expect ' + fmt(m.kg, 0) + ' kg of ' + SPECIES[m.sp].en.toLowerCase() + ' by ' + whenEn + '. The quay is ready when you come.'); }
  if (m.k === 'frakt'){ m.stage = 'pick'; if (S.boat.status === 'port' && S.boat.port === m.from) turLoad(m); }
  if (m.k === 'garn') turSpawn(m);
  if (m.k === 'prove'){ m.stage = m.kind === 'ekko' ? 'line' : 'fish';
    msg('Havinstituttet', m.kind === 'ekko' ? 'Takk! Kjør linja gjennom de tre punktene i rekkefølge, høyst 8 knop, så ekkoloddet får et godt bilde.' : 'Takk! Fisk ved stasjonen ' + coordStr(m.p) + ' i ' + turMinR(m.need / 60) + ' minutter, og mål ti fisk etterpå.',
      m.kind === 'ekko' ? 'Thank you! Run the line through the three points in order, at 8 knots at most, so the echo sounder gets a good picture.' : 'Thank you! Fish at the station ' + coordStr(m.p) + ' for ' + turMinR(m.need / 60) + ' minutes, and measure ten fish after.'); }
  if (m.k === 'foto') msg('Kystposten', 'Fint at du tar den. Vi vil ha et bilde av ' + turFyrName(m) + (m.lys ? ' ' + TUR_LYS[m.lys].no : '') + '. Snu kameraet mot fyret og trykk på utløseren når du er innen 3 km.', 'Good that you take it. We want a picture of ' + turFyrName(m) + (m.lys ? ' ' + TUR_LYS[m.lys].en : '') + '. Turn the camera to the lighthouse and press the shutter when you are within 3 km.');
  if (m.k === 'slep'){ m.stage = 'reach'; msg(m.owner, 'Takk for at du kommer! «' + m.boat + '» har motorstopp og ligger og driver ved ' + coordStr(m.p) + '.', 'Thank you for coming! The «' + m.boat + '» has engine trouble and is drifting at ' + coordStr(m.p) + '.'); }
  turEventRoll(m);
  T.act.push(m);
  if (typeof cloudEv === 'function') cloudEv('tur_take', Object.assign({id:m.id, k:m.k, cls:m.cls, nm:m.nm, min:turMinR(m.h), allow:turMinR(m.hTot)}, m.jul ? {jul:1} : {}, m.first ? {first:1} : {}, m.ask ? {ask:1} : {}, m.chain ? {chain:m.chain.n} : {}));
  // (the deck log says the deadline as it is set, in both tongues: the day, the hour and the real time it leaves)
  const dd = gDate(m.due / 60), p2 = n => String(n).padStart(2, '0'), at = p2(dd.getUTCHours()) + ':' + p2(dd.getUTCMinutes()), dn = typeof DAYS !== 'undefined' ? [DAYS.no[dd.getUTCDay()] + ' ' + dd.getUTCDate() + '. ' + MONS.no[dd.getUTCMonth()], DAYS.en[dd.getUTCDay()] + ' ' + dd.getUTCDate() + ' ' + MONS.en[dd.getUTCMonth()]] : ['', ''];
  log('Tok oppdraget: ' + turWhat(m)[0] + '. Frist ' + dn[0] + ' kl. ' + at + ', om ca. ' + turDur(m.hTot, 'no') + '.', 'Took the mission: ' + turWhat(m)[1] + '. Deadline ' + dn[1] + ' at ' + at + ', in about ' + turDur(m.hTot, 'en') + '.');
  return null;
}
function turDrop(id){
  const T = turState(), m = T.act.find(x => x.id === id); if (!m) return;
  turEnd(m, false, turL('Gav fra deg oppdraget.', 'Gave up the mission.'), 'drop');
}
// the crew's job of getting the freight aboard or ashore (cargoMin, 03-simulation.js): the boat stays at the quay until it is done
function cargoJob(kg, no, en, out, tur){ if (typeof queueJob !== 'function' || S.boat.status !== 'port') return; queueJob({kind:'last', crew:true, h:cargoMin(kg) / 60, no, en, ...(out ? {out:1} : {}), ...(tur != null ? {tur} : {})}); }   // (out: landing, for the status line)
function turLoad(m){
  if (cargoRoom() < m.kg){ log('Lasta til ' + portById(m.to).name + ' venter på kaia. Det er ikke plass på dekk eller i lasterommet.', 'The freight for ' + portById(m.to).name + ' waits on the quay. There is no room on deck or in the hold.'); return false; }
  const onDeck = cargoKg() + m.kg <= (BOAT.deckCargo || 0);
  S.cargo = (S.cargo || []).concat([{tur:m.id, kg:m.kg, no:m.what[0], en:m.what[1]}]); m.stage = 'go'; m.vid = S.cur;
  log('Lastet ' + fmt(m.kg, 0) + ' kg ' + m.what[0] + ' for ' + portById(m.to).name + (onDeck ? ' på dekk.' : '.'), 'Loaded ' + fmt(m.kg, 0) + ' kg of ' + m.what[1] + ' for ' + portById(m.to).name + (onDeck ? ' on deck.' : '.'));
  cargoJob(m.kg, 'Lasting av ' + m.what[0], 'Loading the ' + m.what[1], false, m.id);
  return true;
}
// the lost gear goes into the sea as a set of the boat's own, marked as found: hauled, the fish is yours and the gear goes to its owner
function turSpawn(m){
  const H = S.t / 60, ang = Math.random() * Math.PI, half = m.kind === 'garn' ? m.n * GEAR.garn.km / 2 : m.n * LINE_KINDS.bank.hooks * GEAR.line.kmHook / 2;
  let a = {x:m.p.x - Math.sin(ang) * half, y:m.p.y + Math.cos(ang) * half}, b = {x:m.p.x + Math.sin(ang) * half, y:m.p.y - Math.cos(ang) * half};
  // both ends in open water, well off the shore (turned a quarter round if not, and shortened to the middle at worst)
  const wet = q => { try { return !isLandFar(q) && coastDistFar(q) >= 0.4; } catch (e){ return false; } };
  if (!wet(a) || !wet(b)){ const c = Math.cos(ang), s0 = Math.sin(ang); a = {x:m.p.x - c * half, y:m.p.y - s0 * half}; b = {x:m.p.x + c * half, y:m.p.y + s0 * half};
    if (!wet(a) || !wet(b)){ a = {x:m.p.x - 0.05, y:m.p.y}; b = {x:m.p.x + 0.05, y:m.p.y}; } }
  // what is in it: the usual catch of the gear, of the species the player may land (without access or quota, ling and tusk)
  const mix = (m.kind === 'garn' ? [['torsk', 0.6], ['sei', 0.25], ['hyse', 0.15]] : [['hyse', 0.5], ['torsk', 0.35], ['lange', 0.15]]).filter(([s, w]) => SPECIES[s] && turRoom(s, H) >= m.kgFish * w * 1.5);
  const use = mix.length ? mix : [['lange', 0.6], ['brosme', 0.4]].filter(([s]) => SPECIES[s]), wt = use.reduce((a, x) => a + x[1], 0), acc = {};
  for (const [s, w] of use){ const kg = m.kgFish * w / wt; acc[s] = {kg, n:Math.max(1, Math.round(kg / 3)), ts:kg * (H - 30)}; }
  let depth = 40; try { depth = Math.round(depthF(m.p)); } catch (e){}
  const s = m.kind === 'garn' ? {kind:'garn', mesh:180, lid:null, cond:0.55, n:m.n, heavy:false} : {kind:'line', lk:'bank', hooks:m.n * LINE_KINDS.bank.hooks, baitW:{makrell:m.n}, n:m.n, heavy:false};
  Object.assign(s, {id:gid('s'), vid:S.cur, a, b, tSet:S.t - 36 * 60, depth, acc, dead:0, lost:null, rep:false, warn:0, tur:m.id, owner:m.owner});
  S.sets = S.sets || []; S.sets.push(s); m.sid = s.id; m.vid = S.cur;
}
// how: why a mission ended without pay (the measurement, 30.10.2026): 'drop' given up, 'due' the deadline passed (an order's too),
// 'ashore' the drifting boat reached land, 'rescue' the rescue service took the tow over. The event carries the mission's id (joins its
// tur_take) and frac, the share of the time allowed that was used, so the deadlines can be read against how long the jobs took
function turEnd(m, ok, why, how){
  if (m.lop){ if (why) log(why, why); lopTaskEnd(m, ok, how); return; }   // (a task in the race: no record, no count, no event of the board's)
  const T = turState(); T.act = T.act.filter(x => x !== m);
  if (ok && m.to && ['best', 'frakt', 'sesong'].includes(m.k)){ const R = turRep(T), r = R[m.to] || (R[m.to] = {n:0}); r.n = (r.n || 0) + 1; r.last = S.t; }   // (the place remembers the boat)
  // the chain (turChainNext): her own order done starts it, a link done brings the next, the third done ends it; a link lost ends it
  if (ok && m.chain && m.chain.n >= TUR_CHAIN.n) try { turChainEnd(m, true); } catch (e){ console.warn('turChain', e); }
  else if (ok && (m.ask || m.chain)) try { turChainNext(m); } catch (e){ console.warn('turChain', e); }
  else if (!ok && m.chain && how !== 'drop') try { turChainEnd(m, false); } catch (e){ console.warn('turChain', e); }
  if (!ok){
    // (the freight gone, off the boat that carries it, not the one bound now: tilbakemelding #1540; its loading job and the departure
    // «Kjør dit» booked for it go too, on the boat that has them; a departure the player planned on his own and the crew's other work stay, issue #829)
    if (m.k === 'frakt') (m.vid != null && typeof withVesselId === 'function' ? fn => withVesselId(m.vid, fn) : fn => fn())(() => {
      S.cargo = (S.cargo || []).filter(c => c.tur !== m.id);
      S.jobs = (S.jobs || []).filter(j => !(j.kind === 'last' && j.tur === m.id && !j.out));
      if (S.plan && S.plan.depTur === m.id && S.boat.status === 'port'){ S.plan = null; log('Avgangen er avlyst: oppdraget er gitt fra seg.', 'Departure cancelled: the mission was given up.'); }
    });
    if (m.k === 'garn') S.sets = (S.sets || []).filter(s => s.tur !== m.id);
    if (m.k === 'best'){ const O = ordState(); O.active = O.active.filter(o => o.tur !== m.id); }
  }
  const paid = !ok && m.k === 'sesong' && how !== 'drop' ? m.paid || 0 : 0;   // (a season's stages already paid are kept, and the mission stands as partly done; given up, nothing more is said)
  T.done.unshift({id:m.id, k:m.k, cls:m.cls, to:m.to || null, ok, pay:ok ? m.pay : paid, part:paid > 0, t:S.t, what:turWhat(m)}); T.done = T.done.slice(0, 20);
  if (why) log(why, why);
  const frac = m.due > m.t0 ? Math.round((S.t - m.t0) / (m.due - m.t0) * 100) / 100 : null;
  if (typeof cloudEv === 'function') cloudEv(ok ? 'tur_done' : 'tur_fail', Object.assign({id:m.id, k:m.k, cls:m.cls, nm:m.nm, trim:!!trimOn(S.boat), min:Math.round((S.t - m.t0) / GAME_RATE), frac, pay:ok ? Math.round(m.pay || 0) : Math.round(m.paid || 0)}, m.jul ? {jul:1} : {}, m.first ? {first:1} : {}, m.ask ? {ask:1} : {}, ok ? {} : {how:how || 'other', stage:m.k === 'sesong' ? m.stage || 0 : undefined}));
}
function turPayOut(m, from, no, en, part){
  if (m.lop){ msg(from, no, en); lopTaskEnd(m, true); return; }   // (a task in the race is not paid: 09o-kapplop.js, KL1b)
  const amt = part != null ? part : m.pay;
  if (m.k !== 'best'){ book('oppdrag', amt, 'Oppdrag fullført', 'Mission completed'); bankAfterIncome(amt); }
  if ((m.cls === 'lang' || m.k === 'sesong') && ['sesong', 'best', 'frakt'].includes(m.k)) pressPut('tur', {k:m.k, to:m.to || '', from:m.from || undefined, sp:m.sp || undefined, kg:Math.round(m.k === 'sesong' ? m.got || m.kg : m.kg || 0), nm:m.nm || 0});   // Kystposten (09h-press.js)
  msg(from, no + ' ' + turL('Du får ', 'You get ') + kr(amt) + (part != null && amt < m.pay ? turL(', i alt ', ', in all ') + kr(m.pay) : '') + '.', en + ' You get ' + kr(amt) + (part != null && amt < m.pay ? ', in all ' + kr(m.pay) : '') + '.');
  turEnd(m, true, turL('Oppdrag fullført: ', 'Mission done: ') + turWhat(m)[S.lang === 'en' ? 1 : 0] + ', ' + kr(m.pay) + '.');
}
// at the quay: freight picked up or delivered
function turDock(pid){
  const T = S.turer; if (T && T.act.length)
  for (const m of T.act.slice()){ if (m.k !== 'frakt' || m.vid !== S.cur) continue;
    if (m.stage === 'pick' && pid === m.from) turLoad(m);
    else if (m.stage === 'go' && pid === m.to){ S.cargo = (S.cargo || []).filter(c => c.tur !== m.id); cargoJob(m.kg, 'Lossing av ' + m.what[0], 'Landing the ' + m.what[1], true);
      const n = turRepN(m.to), mem = n === 2 ? [' Tredje lasta du kommer med hit. Folk på kaia vet hvem du er nå.', ' The third load you bring here. People on the quay know who you are now.'] : n >= 5 ? [' Som vanlig, trygt levert.', ' As usual, safely landed.'] : ['', ''];
      turPayOut(m, portById(pid).name, 'Takk for at du kom med ' + m.what[0] + '.' + mem[0], 'Thank you for bringing the ' + m.what[1] + '.' + mem[1]); } }
  // (the race's tow too, 09o-kapplop.js: no salvage reward and nothing in the paper, it is a task in the race)
  for (const m of turActs().slice()) if (m.k === 'slep' && m.vid === S.cur && m.stage === 'tow' && pid === m.to){
    if (m.lop){ msg(m.owner, '«' + m.boat + '» ligger trygt ved kai i ' + portById(pid).name + '. Tusen takk for hjelpen.', 'The «' + m.boat + '» lies safe at the quay in ' + portById(pid).name + '. Thank you so much for the help.'); lopTaskEnd(m, true); continue; }
    m.pay = turSalvage(m, m.danger || 0);
    pressPut('salv', Object.assign({towed:TUR_BOATS.indexOf(m.boat), port:pid, pay:m.pay, val:m.value}, m.sos ? {sos:1} : {}));   // Kystposten (09h-press.js)
    if (m.sos){ if (typeof achAdd === 'function') achAdd('sos'); if (typeof mobRec === 'function') mobRec({k:'sos', sk:'eng', boat:m.boat, out:'own'}); }   // honour after a PAN-PAN (Ø11.7, § 135)
    msg(m.owner, '«' + m.boat + '» ligger trygt ved kai i ' + portById(pid).name + '. Tusen takk for hjelpen.', 'The «' + m.boat + '» lies safe at the quay in ' + portById(pid).name + '. Thank you so much for the help.');
    turPayOut(m, 'Forsikringsselskapet', 'Bergelønn for «' + m.boat + '» etter sjøloven, avtalt med eierens forsikring: båtens verdi ' + kr(m.value) + ', faren og tiden du brukte.', 'Salvage reward for the «' + m.boat + '» under the Maritime Code, agreed with the owner\'s insurer: the boat\'s value ' + kr(m.value) + ', the danger and the time you spent.'); }
}
// a landing: an order's fill is the orders' own (sell pays its bonus), and the season counts what is landed near its place
function turSale(pid, bySp){
  const T = S.turer; if (!T || !T.act.length) return;
  const q = portById(pid), O = ordState();
  for (const m of T.act.slice()){
    if (m.k === 'best' && m.extra && pid === m.to && bySp[m.sp] > 0) m.extra.got = (m.extra.got || 0) + bySp[m.sp];
    if (m.k === 'best' && !O.active.some(o => o.tur === m.id)){ const d = O.done.find(o => o.tur === m.id);
      if (d && d.ok){ if (m.extra && m.extra.got >= m.kg + m.extra.kg){ const bonus = Math.round(m.extra.kg * marketPrice(m.sp, S.t / 60) * m.extra.prem / 100) * 100; book('oppdrag', bonus, 'Ekstra kilo på bestilling', 'Extra kilos on an order'); bankAfterIncome(bonus); m.extraPaid = bonus;
          msg(turManager(m.to), 'Og du fikk med de ' + fmt(m.extra.kg, 0) + ' kiloene til. ' + kr(bonus) + ' ekstra, som avtalt.', 'And you brought the ' + fmt(m.extra.kg, 0) + ' kilos on top. ' + kr(bonus) + ' extra, as agreed.'); }
        turManagerSays(m, turRepN(m.to)); turEnd(m, true, turL('Oppdrag fullført: ', 'Mission done: ') + turWhat(m)[S.lang === 'en' ? 1 : 0] + '.'); } }
    if (m.k === 'sesong' && q && dist(q.p, m.p) <= TUR.sesongR){ m.got = (m.got || 0) + (bySp[m.sp] || 0); turSesongStage(m); }
  }
}
// the found gear is hauled: the fish is aboard, the gear goes back to its owner, who pays the finder's fee
function turHauled(s){
  const T = S.turer, m = T && T.act.find(x => x.id === s.tur); if (!m) return;
  turPayOut(m, m.owner, (m.kind === 'garn' ? 'Takk for at du fant garnlenka mi. Fisken er din.' : 'Takk for at du fant lina mi. Fisken er din.'), (m.kind === 'garn' ? 'Thank you for finding my string of nets. The fish is yours.' : 'Thank you for finding my line. The fish is yours.'));
}
function turHour(){
  const T = turState(), d = Math.floor(S.t / 1440), L = T.sea || (T.sea = {});
  T.board = T.board.filter(m => m.until > S.t); if (turFirstDue()) try { turFirstEnsure(T); } catch (e){ console.warn('turFirst', e); }
  if (Object.keys(T.rep || {}).length) try { turAsk(T); } catch (e){ console.warn('turAsk', e); }
  if (S.boat.status === 'sailing' || S.boat.status === 'fishing') L[d] = (L[d] || 0) + 1;   // the sea hours for the player's own rate (turOwn)
  for (const k in L) if (+k < d - 15) delete L[k];
  // the freight of a board mission that has ended (a save from before 20.12.2026: one ended while another boat was bound kept it, #1540).
  // The board numbers its missions (++T.seq), so a numbered one not among those under way has ended, also once T.done (the last 20) has
  // let it go; the race's tasks ('L…:n') and freight with no number (the 3D tests put some aboard) stay
  const keep = c => typeof c.tur !== 'number' || T.act.some(m => m.id === c.tur);
  for (const v of S.fleet && S.fleet.length ? S.fleet : [{id:S.cur}]){ const C = vget(v, 'cargo'); if (C && !C.every(keep)){ if (v.id === S.cur) S.cargo = C.filter(keep); else v.cargo = C.filter(keep); } }
  for (const m of T.act.slice()) if (m.due && S.t > m.due){
    // an order out of time is the orders' own to end and tell (ordersTick); once it has, the mission goes with it
    if (m.k === 'best'){ if (!ordState().active.some(o => o.tur === m.id)) turEnd(m, false, null, 'due'); continue; }
    if (m.k === 'garn' && (S.sets || []).some(s => s.tur === m.id && s.hauling)) continue;   // the haul under way finishes
    if (m.k === 'slep' && m.stage === 'tow') continue;   // and the tow under way
    if (m.k === 'prove' && m.stage === 'measure') continue;   // the fish are caught; the board waits
    if (m.k === 'sesong' && (m.paid || 0) > 0) msg('Kystposten', 'Uka er ute i ' + portById(m.to).name + ': ' + fmt(m.got || 0, 0) + ' av ' + fmt(m.kg, 0) + ' kg ' + SPECIES[m.sp].no.toLowerCase() + ' levert, ' + (m.stage || 0) + ' av 3 etapper. Du beholder ' + kr(m.paid) + '.', 'The week is out at ' + portById(m.to).name + ': ' + fmt(m.got || 0, 0) + ' of ' + fmt(m.kg, 0) + ' kg of ' + SPECIES[m.sp].en.toLowerCase() + ' landed, ' + (m.stage || 0) + ' of 3 stages. You keep ' + kr(m.paid) + '.');
    else if (m.first) msg(portById(m.from).name, 'Uka gikk, og posten til ' + portById(m.to).name + ' tok en annen båt. Det gjør ingenting. Tavla har nye oppdrag når du vil.', 'The week went by, and the mail for ' + portById(m.to).name + ' went with another boat. No harm done. The board has new missions when you want them.');
    else msg(m.k === 'garn' ? m.owner : 'Oppdrag', 'Fristen gikk ut: ' + turWhat(m)[0] + '. Ta et nytt fra tavla når det passer.', 'The deadline passed: ' + turWhat(m)[1] + '. Take a new one from the board when it suits you.');
    turEnd(m, false, null, 'due');
  }
}
// the mission in a few words, and the time it takes in real time
function turWhat(m){
  const to = m.to && portById(m.to) ? portById(m.to).name : '';
  if (m.k === 'best') return [fmt(m.kg, 0) + ' kg ' + SPECIES[m.sp].no.toLowerCase() + ' til ' + to, fmt(m.kg, 0) + ' kg of ' + SPECIES[m.sp].en.toLowerCase() + ' to ' + to];
  if (m.k === 'frakt') return [fmt(m.kg, 0) + ' kg ' + m.what[0] + ' til ' + to, fmt(m.kg, 0) + ' kg of ' + m.what[1] + ' to ' + to];
  if (m.k === 'garn') return [(m.kind === 'garn' ? 'Tapt garnlenke' : 'Tapt line') + ' for ' + m.owner, (m.kind === 'garn' ? 'Lost string of nets' : 'Lost line') + ' for ' + m.owner];
  if (m.k === 'slep') return ['Slep «' + m.boat + '» til ' + to, 'Tow the «' + m.boat + '» to ' + to];
  if (m.k === 'prove') return m.kind === 'ekko' ? ['Ekkoloddlinje for Havinstituttet', 'Echo line for the Ocean Institute'] : ['Prøvefiske for Havinstituttet', 'Survey fishing for the Ocean Institute'];
  if (m.k === 'foto') return ['Bilde av ' + turFyrName(m) + ' for Kystposten', 'A picture of ' + turFyrName(m) + ' for Kystposten'];
  if (m.k === 'lete'){ const pl = turLetePlace(m.p); return ['Finn ut hvor ' + SPECIES[m.sp].no.toLowerCase() + 'en står ' + pl.no, 'Find out where the ' + SPECIES[m.sp].en.toLowerCase() + ' stands ' + pl.en]; }
  return ['Sesong: ' + fmt(m.kg, 0) + ' kg ' + SPECIES[m.sp].no.toLowerCase() + ' ved ' + to, 'Season: ' + fmt(m.kg, 0) + ' kg of ' + SPECIES[m.sp].en.toLowerCase() + ' at ' + to];
}
const turDur = (hGame, lang = S.lang) => { const m = turMinR(hGame); return m < 60 ? m + ' min' : Math.floor(m / 60) + (lang === 'en' ? ' h ' : ' t ') + String(m % 60).padStart(2, '0') + ' min'; };
// ---- the trip as it starts: when it will be there, and a word from the crew (or the memory of Father, alone aboard) ----
// Jonas 07.10.2026: many set a long route and put the phone away, so it is said as the trip starts. Mostly it is just talk about the
// trip; now and then, on a long trip with a diesel that can be tuned and is not, someone mentions the engine in the trim app's own
// words. Never to a guest, never in «Første tur», never after the engine was mentioned within 20 real hours, and not every long trip.
const TUR_TALK = [['Lang tur. Jeg setter på kaffe.', 'A long trip. I\'ll put the coffee on.'], ['Fyll termosen, det blir noen timer.', 'Fill the flask, this is a few hours.'],
  ['Vi får se om vi ser hval på veien.', 'Maybe we\'ll see whales on the way.'], ['Godt å komme seg ut. Det er litt av en tur dette.', 'Good to get out. This is quite a trip.']];
const TUR_TUNE = {
  pump:{crew:['Pumpa på henne er satt forsiktig fra fabrikken. De som går langt, får den justert.', 'Her injection pump is set cautiously from the factory. Those who go far have it tuned.'],
    far:['Du husker hva far sa: pumpa var satt for forsiktig fra fabrikken. «Juster pumpa før du går langt.»', 'You remember what Father said: the pump was set too cautiously from the factory. «Tune the pump before you go far.»']},
  ic:{crew:['Kjenn hvor varm lufta er i innsuget. Kald luft er tettere luft. Med ladeluftkjøling drar hun bedre på lange strekk.', 'Feel how warm the air is at the intake. Cold air is denser air. With charge air cooling she pulls better on long runs.'],
    far:['Far snakket om ladeluftkjøling på de lange turene. «Kald luft i innsuget, så drar hun,» sa han.', 'Father talked about charge air cooling on the long trips. «Cold air at the intake, and she pulls,» he said.']},
  turbo:{crew:['Turboen er skrudd ned for å spare motoren. På et langt strekk som dette tåler hun mer trykk.', 'The turbo is turned down to spare the engine. On a long run like this she can take more boost.'],
    far:['Far skrudde opp turbotrykket før de lange turene. «Hun tåler mer enn folk tror,» sa han.', 'Father turned up the boost before the long trips. «She can take more than people think,» he said.']}
};
function turSay(who, no, en, k){
  log(who + ': «' + no + '»', who + ': «' + en + '»');
  if (typeof toast === 'function') toast(who + ': «' + turL(no, en) + '»');
  if (typeof cloudEv === 'function') cloudEv('crew_tip', {k});
}
function turDepart(){
  const b = S.boat, pl = S.plan; if (!pl || !pl.wps || !pl.wps.length || !meAboard()) return;
  let nm = 0, p = b.pos; for (let i = pl.idx || 0; i < pl.wps.length; i++){ nm += kmTrue(p, pl.wps[i]) / NM; p = pl.wps[i]; }
  const T0 = trimOn(b), v = Math.max(2, Math.min(pl.speed || BOAT.vcruise || 6, turTowing() ? TUR_TOWV : 99)), hGame = nm / v, min = turMinR(hGame);
  if (min < 20) return;
  log('Beregnet framme kl. ' + hm(S.t / 60 + hGame) + ', om ca. ' + turDur(hGame, 'no') + '.', 'Expected there at ' + hm(S.t / 60 + hGame) + ', in about ' + turDur(hGame, 'en') + '.');
  if (min < 60 || (typeof tutOn === 'function' && tutOn())) return;
  const T = turState(), on = crewAboard(), V = VESSELS[b.type] || {}, guest = typeof isGuest === 'function' && isGuest();
  const crew = on.length ? on[Math.floor(Math.random() * on.length)].name.split(' ')[0] : null, hard = windAt(S.t / 60) >= 12 || (b.fuel || 0) < (BOAT.fuelCap || 60) * 0.3;
  if (T0){ if (crew && Math.random() < 0.5 && Date.now() - (T.tip.said || 0) > TUR.tipGap){ T.tip.said = Date.now(); turSay(crew, 'Hør hvor fint hun går nå.', 'Listen to how nicely she runs now.', 'praise'); } return; }
  T.tip.n = (T.tip.n || 0) + 1;
  const tune = canBoost(V) && !guest && !hard && T.tip.n >= 2 && Date.now() - (T.tip.t || 0) > TUR.tipGap;
  if (tune){
    const ks = V.semi ? ['pump'] : ['pump', 'ic', 'turbo'], k = ks[(T.tip.k || 0) % ks.length], L0 = TUR_TUNE[k];
    T.tip.t = Date.now(); T.tip.k = (T.tip.k || 0) + 1; T.tip.n = 0;
    if (crew) turSay(crew, L0.crew[0], L0.crew[1], k);
    else { log(L0.far[0], L0.far[1]); if (typeof toast === 'function') toast(turL(L0.far[0], L0.far[1])); if (typeof cloudEv === 'function') cloudEv('crew_tip', {k, far:1}); }
  } else if (crew && Math.random() < 0.5){ const l = TUR_TALK[Math.floor(Math.random() * TUR_TALK.length)]; turSay(crew, l[0], l[1], 'talk'); }
}
// the yard's mechanic after an engine service: the pump is as it came from the factory (at most every three real days)
function turMechanic(){
  const T = turState(), V = VESSELS[S.boat.type] || {};
  if (!canBoost(V) || trimOn(S.boat) || (typeof isGuest === 'function' && isGuest()) || Date.now() - (T.mech || 0) < TUR.mechGap || Math.random() > 0.5) return;
  T.mech = Date.now();
  msg('Verkstedet', 'Servicen er gjort. Pumpa er fortsatt satt slik den kom fra fabrikken. Mange som går langt, får den justert.', 'The service is done. The pump is still set as it came from the factory. Many who go far have it tuned.');
}
