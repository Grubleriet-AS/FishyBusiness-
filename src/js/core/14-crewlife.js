// ================= life aboard: learning, meals, the rest rule and what the crew says =================

// ---- learning: an hour on a station trains that skill. The young, the eager and the content learn fastest, and it gets
// harder towards the top: gain = 0.012 × age × morale × eager (×2) × (1 − skill / 5.5) per full hour
const AGE_LEARN = [[18, 1.7], [30, 1.3], [40, 1.0], [50, 0.7], [60, 0.45], [75, 0.3]];
function ageLearn(a){
  if (a <= AGE_LEARN[0][0]) return AGE_LEARN[0][1];
  for (let i = 1; i < AGE_LEARN.length; i++){ const [x1, y1] = AGE_LEARN[i], [x0, y0] = AGE_LEARN[i - 1]; if (a <= x1) return y0 + (y1 - y0) * (a - x0) / (x1 - x0); }
  return AGE_LEARN[AGE_LEARN.length - 1][1];
}
const moraleLearn = m => m < 30 ? 0.2 : m < 50 ? 0.6 : m <= 75 ? 1 : 1.25;
// the skill a station trains: hauling trains the gear the boat is rigged for, the helm seamanship, the galley cooking
function stationSkill(st){
  if (st === 'fiske') return ['gear', 'juksa'];
  if (st === 'haling' && S.boat && S.boat.kast) return ['gear', 'snurrevad'];   // (10g-snurrevad.js)
  if (st === 'haling' && S.boat && S.boat.slep) return ['gear', 'line'];   // (the trawl: its crew are the ship's own teams, lagOf, whose deck hands have it under the line, 13-work.js stSkill)
  if (st === 'haling'){ const k = RIGS[rigOf()].kind; return k ? ['gear', GEAR[k].skill] : null; }
  if (st === 'sort' || st === 'sloy' || st === 'is') return ['gear', st];
  if (st === 'blogg') return ['gear', 'sloy'];   // (the knife at the throat is the gutter's hand)
  if (st === 'egn' || st === 'strip') return ['gear', 'line'];
  if (st === 'mend') return ['gear', 'garn'];
  if (st === 'kokk') return ['attr', 'kokk'];
  if (st === 'ror') return ['attr', 'sjo'];
  return null;
}
const SKILL_WHAT = {juksa:['jukse', 'at jigging'], line:['fiske med line', 'at longlining'], garn:['fiske med garn', 'at net fishing'], teiner:['fiske med teiner', 'at potting'], snurrevad:['fiske med snurrevad', 'at Danish seining'],
  sloy:['sløye', 'at gutting'], is:['ise fisken', 'at icing'], sort:['sortere krabbe', 'at sorting crab'], kokk:['lage mat', 'at cooking'], sjo:['føre båten', 'at handling the boat']};
// The galley is worked two hours a day at most (four meals of half an hour), so cooking is learnt three times as fast as the other
// skills (Ø8b M2, Jonas 06.11.2026: «noen av mannskapet må prøve å lage mat i allefall, og eventuelt at de blir bedre over tid»; the
// factor is a start value, assumed): from 2 to 2.5, the step to «fiskekaker», about 17 hours at the stove for one of 30, some five weeks
const LEARN_ST = {kokk:3};
function learnHour(c){
  const wk = c.wk || {}, f = 0.012 * ageLearn(c.age) * moraleLearn(c.morale) * (c.traits.includes('laerevillig') ? 2 : 1) * errandLearn(c);   // (a little faster the week after an errand, ERRAND)
  for (const st in wk){
    const sk = stationSkill(st), m = Math.min(60, wk[st]); if (!sk || m <= 0) continue;
    const o = c[sk[0]], v0 = o[sk[1]] || 1, v1 = Math.min(5, v0 + f * (LEARN_ST[st] || 1) * (1 - v0 / 5.5) * m / 60); o[sk[1]] = v1;
    if (Math.floor(v1) > Math.floor(v0)){ const w = SKILL_WHAT[sk[1]]; log(c.name + ' har blitt flinkere til å ' + w[0] + '.', c.name + ' has got better ' + w[1] + '.'); crewSay(c, 'lvl'); }
  }
  crewDerive(c);
}

// ---- meals (Ø8b M3, Jonas 06.11.2026: «Frokost 06:30, Lunsj 12:30, Middag 18:30, Nattmat 00:30», and «Mannskapet står ikke nødvendigvis
// opp midt på natten for å spise mat om de sover. Da vil eventuelt bare de som er våkne spise.»): at sea with crew aboard the meals come
// at fixed hours of the game's clock, and the cook starts 30 minutes before (BOAT.fx.cook when the galley is slower). The dish is as good
// as the cook: the best cook of those free (Ø8b M2: anyone of the crew, also under 3, 1 is dry bread and 2 hot dogs; never you, the
// skipper does not cook). Nobody free within an hour of the meal, and it is dry bread. A meal nobody is awake for is passed over and does
// not count: at night with the boat lying still and everyone resting (mealAwake). The food is one for the boat (assumed, as before: the
// last four meals make the food on board, foodScore 1–5, for everyone aboard; a food score per person is a larger change)
const MEAL = {cook:30, wait:60, ok:3, at:[30, 390, 750, 1110], night:[22 * 60, 6 * 60], every:360};   // (every: the ocean vessel's lagMeal, 04-crew.js; mealMinute sets the next fixed hour after it)
const MEAL_NAME = {30:['nattmat', 'night meal'], 390:['frokost', 'breakfast'], 750:['lunsj', 'lunch'], 1110:['middag', 'dinner']};
const DISH = [null, ['tørre brødskiver', 'dry slices of bread'], ['pølser i lompe', 'hot dogs in flatbread'], ['fiskekaker med løk', 'fish cakes with onions'],
  ['kokt torsk med poteter', 'boiled cod with potatoes'], ['mølje med lever og rogn', 'mølje: cod with liver and roe']];
function mealState(){ return S.meal || (S.meal = {due:null, cook:null, hist:[]}); }
function foodScore(){ const h = mealState().hist.slice(-4); return h.length ? h.reduce((a, q) => a + q, 0) / h.length : 3; }
// the minute of the day on the game's clock (gDate, as the clock on screen), and the first meal after minute t
const dayMin = t => { const d = gDate(t / 60); return d.getUTCHours() * 60 + d.getUTCMinutes(); };
function nextMealAt(t){ const m = dayMin(t), d0 = t - m; for (const a of MEAL.at) if (d0 + a > t) return d0 + a; return d0 + 1440 + MEAL.at[0]; }
const mealName = t => MEAL_NAME[dayMin(t)] || ['måltid', 'meal'];
const cookMin = () => (BOAT.fx && BOAT.fx.cook) || MEAL.cook;
// the galley has work from the cook's start until the meal is served (or passed over); never where nobody cooks: no galley aboard (the
// flask), or an ocean vessel's own cook in the galley
const ownGalley = () => ((BOAT.fac && BOAT.fac.galley) || 'bysse') !== 'none' && !(lagOf() && lagSpec().key.includes('kokk'));
function mealDue(){ const M = mealState(); return M.due != null && S.t >= M.due - cookMin() && S.boat.status !== 'port' && ownGalley(); }
// the night (22–06 on the clock) with the boat lying still: the crew sleep on a break (sleep, or rest at night when nothing is being worked)
const mealNight = t => { const m = dayMin(t); return m >= MEAL.night[0] || m < MEAL.night[1]; };
function crewAsleep(p, A){ if (!p || p.st !== 'pause') return false; if ((p.c && p.c.idle === 'sleep') || p.idle === 'sleep') return true;
  return mealNight(S.t) && !(A || []).some(q => q.st && q.st !== 'pause' && q.st !== 'kokk'); }
// someone of the crew awake to eat: the ocean vessel's watch, one of the crew at work, or one on a break and awake. You alone at the
// helm with the crew asleep in the bunks is no meal: the skipper does not cook, and eats as she goes
function mealAwake(A){
  if (lagOf()) return true;
  return (A || []).some(p => p.c && ((p.st && p.st !== 'pause') || (p.st === 'pause' && !crewAsleep(p, A))));   // (the cook is awake: cookPick takes nobody asleep)
}
// who cooks: the best cook among the crew free and awake on a break, else one who jigs or works on the gear (they stop for it)
function cookPick(P){
  const ok = p => p.c && !p.c.anon && !crewAsleep(p, P), by = (a, b) => b.c.attr.kokk - a.c.attr.kokk;
  return P.filter(p => p.st === 'pause' && ok(p)).sort(by)[0] || P.filter(p => ok(p) && (p.st === 'fiske' || p.jw)).sort(by)[0] || null;
}
// a minute in the galley, with the minute's work (core/13-work.js)
function mealMinute(A){
  const M = mealState();
  // in port they eat ashore, and alone you eat as you go
  if (S.boat.status === 'port' || (!crewAboard().length && !lagOf())){ M.due = null; M.cook = null; return; }
  // the first meal at sea is the next one the cook can make (they ate ashore); a game from before the fixed hours moves to them
  if (M.due == null || !MEAL_NAME[dayMin(M.due)]){ M.due = nextMealAt(S.t + cookMin() - 1); M.cook = null; return; }
  if (S.t < M.due - cookMin()) return;
  // the cook taken from the stove before the meal was ready (the helm, or gone from the crew): it is started over by whoever comes
  const ck = A.find(p => p.st === 'kokk'); if (!ck && M.cook) M.cook = null;
  // nobody awake when the cook would start: the meal is passed over and does not count
  if (!M.cook && S.t < M.due + MEAL.wait && !mealAwake(A)){ if (S.t >= M.due){ M.skip = (M.skip || 0) + 1; M.due = nextMealAt(S.t); } return; }
  // no galley aboard (schema v2 fac.galley): a packed lunch and coffee from the flask when the meal is due, nobody cooks; a hotplate caps the dish at 4
  const gal = (BOAT.fac && BOAT.fac.galley) || 'bysse';
  if (gal === 'none'){ if (S.t >= M.due) serveMeal(2, null, false, ['matpakke og kaffe fra termosen', 'a packed lunch and coffee from the flask']); return; }
  if (lagOf() && lagSpec().key.includes('kokk')){ if (S.t >= M.due){ const nm = mealName(M.due); lagMeal(); M.due = nextMealAt(S.t + cookMin()); if (M.last) M.last.nm = nm; } return; }   // an ocean vessel's own cook (04-crew.js, H2b)
  if (ck){ const id = ck.c ? ck.c.id : 'me'; if (!M.cook || M.cook.id !== id) M.cook = {id, m:0}; M.cook.m++;
    if (M.cook.m >= cookMin() && S.t >= M.due) serveMeal(Math.min(gal === 'plate' ? 4 : 5, ck.c ? clamp(Math.round(ck.c.attr.kokk), 1, 5) : 3), ck.c, !ck.c); return; }
  if (S.t >= M.due + MEAL.wait && !M.cook) serveMeal(1, null, false);
}
function serveMeal(q, cook, me, dish){
  const M = mealState(); M.hist.push(q); if (M.hist.length > 8) M.hist.shift(); const nm = mealName(M.due); M.due = nextMealAt(S.t + cookMin()); M.cook = null; M.last = {t:S.t, q, by:cook ? cook.id : me ? 'me' : null, nm};
  const d = dish || DISH[q];
  if (cook) log(cook.name.split(' ')[0] + ' laget ' + d[0] + ' til mannskapet.', cook.name.split(' ')[0] + ' made ' + d[1] + ' for the crew.');
  else if (me) log('Du laget ' + d[0] + ' til mannskapet.', 'You made ' + d[1] + ' for the crew.');
  else log('Ingen hadde tid til å lage mat. Det ble ' + d[0] + '.', 'Nobody had time to cook. It was ' + d[1] + '.');
  if (q >= 4 && meAboard() && typeof S.energy === 'number') S.energy = Math.min(100, S.energy + 4);   // a good meal gives you energy
  crewSay(null, q >= 4 ? 'foodGood' : q <= 2 ? 'foodBad' : null);
}

// (no rest rule for the crew: Jonas 11.10.2026, «Fjern alt om hviletid». The energy system stays: fatigue, and rest ashore.)

// ---- what the crew says: lines driven by the situation and by each person's ways. [no, en, trait the line suits]
// The Norwegian lines are in North Norwegian speech (words from the user's list: agalaus, au hirre, hustri, sjyen, kokning, …)
const SAY = {
  // the gear (10b-gearcare.js gearTalk; Jonas 09.10.2026)
  hooksOut:[['Skipper, vi e tom førr kroka. Lina fesker dårlig med alle de tomme plassan.', 'Skipper, we are out of hooks. The line fishes badly with all those empty places.'], ['Ikkje en krok igjen i kassa. Vi må innom butikken.', 'Not one hook left in the box. We have to call at the shop.'],
    ['Halve lina e uten krok. Det e som å fiske med hull i garnet.', 'Half the line has no hooks. It is like fishing with a hole in the net.', 'grinebiter']],
  hooksLow:[['Det e lite kroka igjen. Det rekk ikkje te å skifte alle.', 'There are few hooks left. Not enough to change them all.'], ['Vi bør kjøpe en pakke kroka neste gang vi e i land.', 'We should buy a pack of hooks next time we are ashore.']],
  baitOut:[['Agnet e tomt. Vi kan ikkje egne mer før vi har kjøpt.', 'The bait is gone. We cannot bait any more until we have bought some.'], ['Ingen agn igjen. Skal æ egne med kaffegrut?', 'No bait left. Shall I bait with coffee grounds?', 'spokefugl']],
  baitLow:[['Agnet begynne å bli lite. Det rekk te et par stampa te.', 'The bait is running low. Enough for a couple more tubs.'], ['Husk agn når vi kjem inn. Det e snart tomt.', 'Remember bait when we come in. It is nearly gone.']],
  gearWorn:[['Redskapen e sliten. Den treng en skikkelig omgang snart.', 'The gear is worn. It needs a proper going-over soon.'], ['Garnan e fulle av hol. Vi fesker halvparten av ka vi kunne.', 'The nets are full of holes. We fish half of what we could.'],
    ['Det her har sett bedre dager. Akkurat som mæ.', 'This has seen better days. Just like me.', 'spokefugl']],
  jigWorn:[['Pilken e slitt blank. Fesken ser den ikkje lenger.', 'The pilk is worn dull. The fish do not see it any more.'], ['Markkrokan e sløve. Vi treng et nytt sett.', 'The fly hooks are blunt. We need a new set.']],
  // the boat and the skipper (vitalsTalk; Jonas 10.10.2026)
  fuelLow:[['Skipper, vi har bare en fjerdedel igjen på tanken. Tenk på hjemveien.', 'Skipper, we have only a quarter left in the tank. Think of the way home.'],
    ['Dieselen begynne å bli lite. Vi bør ha en plan førr å fylle.', 'The diesel is getting low. We should have a plan to fill up.'],
    ['Tanken e under en fjerdedel. Æ liker det ikkje så langt ute.', 'The tank is under a quarter. I do not like it this far out.']],
  fuelCrit:[['Nu e det snart tomt! Vi må inn nu, skipper!', 'It is nearly empty! We have to head in now, skipper!'],
    ['Dieselen e nesten borte. Æ vil ikkje ligge og drive her.', 'The diesel is almost gone. I do not want to lie drifting here.'],
    ['Under ti prosent, skipper. Det e ikkje mye å gå på.', 'Under ten per cent, skipper. There is not much to go on.']],
  meTired:[['Skipper, du ser sliten ut. Bør du ikkje hvile litt?', 'Skipper, you look worn out. Should you not rest a bit?'],
    ['Du e grå i fjeset, skipper. Gå og legg deg, vi klare oss.', 'You are grey in the face, skipper. Go and lie down, we will manage.'],
    ['Æ har sett lik ut som deg etter ei uke uten søvn. Ta en pause.', 'I have seen people looking like you after a week without sleep. Take a break.']],
  workDone:[['Sånn, da e det gjort. Klart te neste sett.', 'There, that is done. Ready for the next set.'], ['Ferdig med det. Godt å ha noe å gjøre på overfarten.', 'Done with that. Good to have something to do on the crossing.'],
    ['Stampan står egna og klare.', 'The tubs stand baited and ready.']],
  goodCatch:[['Nu bit dem! Det her e nesten førr lett.', 'They are biting now! This is almost too easy.'], ['Ka med fesk! Fortsett det sånn, må vi kjøpe større båt.', 'So much fish! If it keeps up like this, we need a bigger boat.'],
    ['Torsken står i kø førr å komme om bord.', 'The cod are queueing to come aboard.'], ['Søkkanes bra dag. Sånne dager skulle man hatt flere nævva.', 'A seriously good day. Days like this you wish you had more hands.'],
    ['Æ trur fesken har hørt om lotten min og vil hjelpe te.', 'I think the fish have heard about my share and want to help.', 'spokefugl'], ['Ja ja, det går vel an. Men det vare ikkje.', 'Yes, well, it will do. But it will not last.', 'grinebiter'],
    ['Kløppar-fiske, det her. Bare så det e sagt.', 'Expert fishing, this. Just so it is said.', 'stolt']],
  badCatch:[['Hvis torsken bit like dårlig som kaffen smake, blir det en lang dag.', 'If the cod bite as badly as the coffee tastes, it will be a long day.'], ['Det blir i det minste kokning i dag. Kanskje.', 'At least there will be enough for dinner today. Maybe.'],
    ['Det e så stille her at æ høre måsan tenke.', 'It is so quiet here I can hear the gulls think.'], ['Sa æ ikkje at vi skulle gått lenger ut?', 'Did I not say we should have gone further out?', 'grinebiter'],
    ['Fesken har fri i dag. Fagforeninga, vet du.', 'The fish have the day off. The union, you know.', 'spokefugl'], ['Korsn vet man egentlig kor fesken står?', 'How do you actually know where the fish are?', 'laerevillig'],
    ['Æ e så agalaus. Ska vi ikkje prøve et nytt sted?', 'I am so restless. Should we not try a new spot?', 'rastlos'], ['Æ sei vi lægg inn åran og prøve igjen i mårrå.', 'I say we give up and try again tomorrow.', 'makelig']],
  tubFull:[['Bløggekaret renn snart over!', 'The bleeding tub is about to overflow!'], ['Vi treng flere nævva på dekk her.', 'We need more hands on deck here.'],
    ['Fesken ligg førr lenge i karet. Det koste kvalitet.', 'The fish lie too long in the tub. That costs quality.', 'perfeksjonist'], ['Gi mæ en kniv, så e det unnagjort.', 'Give me a knife and it is done.', 'arbeidsjern']],
  noGalley:[['Ti tima på sjyen og bare tørre brødskiver. Hadde vi hatt ei kokeplate …', 'Ten hours at sea and only dry bread. If we had a hotplate …'], ['Termosen e tom, skipper. Ei bysse hadde vorre nå.', 'The flask is empty, skipper. A galley would be something.'],
    ['Æ drømme om varm mat. Det her e en lang dag førr en matpakke.', 'I dream of hot food. This is a long day for a packed lunch.', 'grinebiter']],
  noWc:[['Tolv tima uten do. Æ sei ikkje meir.', 'Twelve hours without a toilet. I say no more.'], ['Neste båt har toalett, skipper. Det e alt æ ber om.', 'The next boat has a toilet, skipper. That is all I ask.'],
    ['Det e grensa førr ka en kar held ut uten do.', 'There is a limit to what a man puts up with without a toilet.', 'grinebiter']],
  // mistakes on deck (crewSlip; Jonas 23.10.2026: «Ja, det kan de godt gjøre. Det skaper realisme»)
  slip:[['Der gikk den. Torsken ville heller svømme.', 'There it went. The cod would rather swim.'], ['Han glapp ut av nævan, rett over ripa.', 'It slipped out of my hand, straight over the rail.'],
    ['Ikkje sei det te nån.', 'Do not tell anyone.', 'stolt'], ['Typisk. Den største, sjølsagt.', 'Typical. The biggest one, of course.', 'grinebiter']],
  cut:[['Au! Æ skar mæ i tommeln.', 'Ow! I cut my thumb.'], ['Søren, kniven glapp. Det e bare et lite kutt.', 'Blast, the knife slipped. It is only a small cut.'],
    ['Det blør litt, men det går. Plaster og hansken på igjen.', 'It bleeds a bit, but it is fine. A plaster and the glove back on.', 'arbeidsjern']],
  botch:[['Den der ble ikkje pen. Æ tar neste bedre.', 'That one was not pretty. I will do the next one better.'], ['Æ har sløyd bedre fesk i søvne.', 'I have gutted better fish in my sleep.', 'grinebiter'],
    ['Æ må finne teknikken igjen. Hode, buk, rens.', 'I have to find the knack again. Head, belly, clean.', 'laerevillig']],
  // advice from those who know (sayHour): never a question to answer, only a word to go by (Jonas 23.10.2026: «de skal fungere mer som guidelines»)
  adviceWx:[['Det kjem te å friske på rundt {t}, skipper. Med den her båten bør vi vær i ly før det.', 'It is going to freshen around {t}, skipper. In this boat we should be in shelter before then.'],
    ['Æ liker ikkje himmelen i vest. Varselet sei mer vind rundt {t}.', 'I do not like the sky to the west. The forecast says more wind around {t}.'],
    ['Æ har sett sånne dager før. Det blir stygt utpå, rundt {t}.', 'I have seen days like this before. It turns nasty out here, around {t}.', 'lokalkjent']],
  adviceGround:[['Æ har fått bra med {sp} {place} før. Kanskje verdt et forsøk?', 'I have done well for {sp} {place} before. Might be worth a go?'],
    ['På sånne dager pleide vi å prøve {place}. Der står {sp} gjerne nu.', 'On days like this we used to try {place}. There is often {sp} there now.'],
    ['Æ kjenne de her farvannan. {Place} ligg {sp} i denne tida.', 'I know these waters. {Place} is where the {sp} lie at this time.', 'lokalkjent']],
  // a meal that is late, and how the crew pull together (04-crew.js crewDrive, crewTeam; Jonas 23.10.2026: «De kan gjerne mumle, klage og sånt»)
  hungry:[['Æ e så sulten at æ kunne ete en sjøstøvel.', 'I am so hungry I could eat a sea boot.'], ['Kæm har byssa i dag? Magen min knurre høgere enn motoren.', 'Who has the galley today? My stomach is growling louder than the engine.'],
    ['Ka blir det te middag? Eller blir det ingenting i dag heller?', 'What is for dinner? Or is it nothing today as well?', 'grinebiter'], ['Æ tar gjerne kokkevakta, bare æ får ete først.', 'I will gladly take the galley, as long as I get to eat first.', 'spokefugl']],
  teamGood:[['Det e godt å jobbe med folk som vet ka dem gjør.', 'It is good to work with people who know what they are doing.'], ['Vi e et godt lag, vi. Det merkes på dekk.', 'We are a good team, us. You can tell on deck.'],
    ['Med det her mannskapet kunne vi tatt Lofotfisket aleine.', 'With this crew we could take the Lofoten fishery on our own.', 'stolt'], ['Ingen ka det e lenger, vi bare gjør det.', 'Nobody needs telling any more, we just do it.', 'arbeidsjern']],
  teamBad:[['Det e ikkje akkurat god stemning om bord i dag.', 'It is not exactly a good mood aboard today.'], ['Æ sei ingenting. Æ bare jobbe her.', 'I say nothing. I just work here.', 'grinebiter'],
    ['Kanskje vi alle treng en dag i land.', 'Maybe we all need a day ashore.', 'omsorgsfull'], ['Det e stille på dekk. For stille.', 'It is quiet on deck. Too quiet.']],
  cold:[['Æ har låppen på nævan. Kjenn ikkje fingran lenger.', 'My hands have gone numb with cold. I cannot feel my fingers.'], ['Hustri e det. Kæm va det som snakka om sommer i Nord-Norge?', 'It is bitterly cold. Who said anything about summer up north?'],
    ['Naggelbett på alle ti. Takk førr det.', 'Frostbitten nails on all ten. Thanks for that.'], ['Snørret mitt har frosse te istapp. Ny rekord.', 'My snot has frozen into an icicle. New record.', 'spokefugl'],
    ['Neste gang kjøpe vi ordentlige klær. Eller ny skipper.', 'Next time we buy proper clothes. Or a new skipper.', 'grinebiter']],
  seasick:[['Ikkje snakk te mæ. Ikkje se på mæ. Bare … ikkje.', 'Do not talk to me. Do not look at me. Just … do not.'], ['Det va ikkje lurt å spise lapskaus te frokost.', 'Stew for breakfast was not a good idea.'],
    ['Si fra når sjyen blir flat igjen.', 'Tell me when the sea goes flat again.']],
  tired:[['Æ kunne sovna ståanes.', 'I could sleep standing up.'], ['Katti e det vi går inn?', 'When are we heading in?'], ['Æ kjenn\'kje æ vinnj mer i dag.', 'I do not feel I can manage any more today.'],
    ['Æ ska bare haille mæ litt på tauverket her.', 'I will just have a little nap on the rope here.', 'makelig'], ['Sliten? Æ? Aldri. Kanskje litt.', 'Tired? Me? Never. Maybe a little.', 'arbeidsjern']],
  foodGood:[['Nu snakke vi! Det her e mat førr folk som jobbe.', 'Now we are talking! This is food for working people.'], ['Den som laga det her, ska ha medalje.', 'Whoever made this deserves a medal.'],
    ['Etter sånn mat kan æ trekke garn te i mårrå.', 'After food like that I could haul nets till tomorrow.'], ['Æ må gaffle i mæ. Det her e førr godt te å vente på.', 'I have to shovel it in. This is too good to wait for.'],
    ['Æ måillkose mæ. Sånn ska det være.', 'I am thoroughly enjoying this. That is how it should be.'], ['Hm. Ikkje verst. Ikkje si te nån at æ sa det.', 'Hm. Not bad. Do not tell anyone I said so.', 'grinebiter'],
    ['Takk førr maten! Nu e alle blide igjen.', 'Thanks for the food! Now everyone is happy again.', 'omsorgsfull']],
  foodBad:[['E det her mat eller agn?', 'Is this food or bait?'], ['Stomp igjen? Æ blir te ei brødskive snart.', 'Bread again? I am turning into a slice of bread.'],
    ['Neste tur tar æ med niste fra mor.', 'Next trip I am bringing a packed lunch from mum.'], ['Æ e så svang at æ et det uansett.', 'I am so hungry I will eat it anyway.'],
    ['Gir vi det her te måsan, slutte dem å følge oss.', 'If we feed this to the gulls, they will stop following us.', 'spokefugl'], ['Bikkja mi et bedre enn det her.', 'My dog eats better than this.', 'grinebiter'],
    ['Det her hadde ikkje bestått i nån bysse æ kjenne.', 'This would not pass in any galley I know.', 'perfeksjonist']],
  rest:[['Vi har jobba i ett sett. Katti ska vi sove?', 'We have worked without a break. When do we sleep?'], ['Det fins regla førr hviletid, vet du.', 'There are rules about rest, you know.'],
    ['Æ e ikkje en maskin, skipper.', 'I am not a machine, skipper.', 'stolt'], ['Sovne æ med kniven i handa, e det ikkje mi skyld.', 'If I fall asleep with the knife in my hand, it is not my fault.', 'kranglefant']],
  storm:[['Han e ikkje nådig i dag.', 'The weather shows no mercy today.'], ['Han står stiv i dag. Hold dokker fast, folkens!', 'It is blowing hard today. Hold on tight, everyone!'],
    ['Fåkk og kav, og vi her ute. Au hirre!', 'Snow squalls, and us out here. Oh my!'], ['Vi står han av.', 'We will weather it.'],
    ['Gratis karusell! Kæm treng tivoli?', 'A free ride! Who needs a funfair?', 'spokefugl'], ['Æ sa det. Æ sa det i går: no kjæm han me han.', 'I said so. I said so yesterday: here comes the storm.', 'grinebiter']],
  calm:[['Blikkstille. Sjyen ser ut som et speil.', 'Dead calm. The sea looks like a mirror.'], ['Sånne dager glømme man at man frys.', 'Days like this you forget you are cold.'],
    ['Bare ei lita nordvestpeising. Nu mea vi godt.', 'Just a light breeze from the northwest. We are making good way.'], ['Ta dokker en kopp kaffe nu mens det e rolig.', 'Have a cup of coffee while it is calm, everyone.', 'omsorgsfull']],
  longTrip:[['Æ har glømt korsn land ser ut.', 'I have forgotten what land looks like.'], ['Kjæresten min lure nok på om æ fins.', 'My partner is probably wondering if I exist.'],
    ['Æ vil bare ta på skubben og dra heim.', 'I just want to pack up and go home.'], ['Puben rope på mæ. Æ høre han helt hit.', 'The pub is calling me. I can hear it from here.', 'olglad']],
  payday:[['Det va en god lott! Nu blir det biff i kveld.', 'That was a good share! Steak tonight.'], ['Lotten e i boks. Da va det verdt det.', 'The share is in. Then it was worth it.'],
    ['Første runde på puben e min!', 'The first round at the pub is on me!', 'olglad'], ['Lotten va grei. Men skatten …', 'The share was fine. But the tax …', 'grinebiter'],
    ['Nu blir det sjampagne te hele mannskapet. Bare tulla!', 'Champagne for the whole crew now. Only joking!', 'spokefugl']],
  lvl:[['Nu begynne æ å få taket på det her.', 'I am starting to get the hang of this.'], ['Såg du det? Det gikk nesten av sæ sjøl!', 'Did you see that? It almost did itself!'],
    ['Æ e jo blitt rene kløpparen.', 'I have become quite the expert.'], ['Lær mæ nokka mer, skipper!', 'Teach me something more, skipper!', 'laerevillig'], ['Det va på tide at nån la merke te det.', 'About time somebody noticed.', 'stolt']],
  morning:[['God mårrå! Kaffen e klar, skipper.', 'Good morning! The coffee is ready, skipper.'], ['Morgenstund har gull i munn. Og fesk på krok, håpe æ.', 'The early bird gets the worm. And the fish, I hope.'],
    ['Bekkmørtna ennu. Men kaffen e varm.', 'Still pitch dark. But the coffee is hot.'], ['Koffør e det så lyst? Og koffør snakke alle så høgt?', 'Why is it so bright? And why is everyone talking so loudly?', 'olglad']],
  haulGood:[['Se på det her! Det kjæm fesk på hver meter.', 'Look at this! Fish on every metre.'], ['Au hirre, ka med fesk!', 'Wow, look at all the fish!'], ['Det va verdt å vente på.', 'That was worth the wait.'],
    ['Nu får haleren kjørt sæ.', 'The hauler is earning its keep now.', 'arbeidsjern']],
  haulBad:[['Mest tare og sjøstjerne. Kanskje vi kan selge dem?', 'Mostly kelp and starfish. Maybe we can sell them?'], ['Marfloen har ett bedre enn oss i natt.', 'The amphipods ate better than us last night.'],
    ['Det her va ikkje mye å skrompe av.', 'Nothing much to brag about here.'], ['Vi skulle satt lenger inn. Bare sei det.', 'We should have set closer in. Just saying.', 'grinebiter']],
  chat:[['Det e nokka eget med å se lande fra sjyen.', 'There is something special about seeing the land from the sea.'], ['Hørte dokker værmeldinga? Æ stole ikkje på ho.', 'Did you hear the forecast? I do not trust it.'],
    ['Bestefar jårra om ei kveite på 200 kilo. Æ trur det va mest bjor og bjug.', 'Grandad told tales of a 200-kilo halibut. I think it was mostly nonsense.'],
    ['Vet dokker koffør måsan skrike? Dem har sett lotten vår.', 'Know why the gulls scream? They have seen our share.', 'spokefugl'], ['En torsk går inn på en bar. Bartenderen sei: «Koffør så lang i maska?»', 'A cod walks into a bar. The barman says: «Why the long face?»', 'spokefugl'],
    ['Æ åt det opp. Ka va det vi skulle?', 'I forgot. What were we going to do?', 'spokefugl'], ['Før i tida va både fesken og folket større.', 'In the old days both the fish and the people were bigger.', 'grinebiter'],
    ['Kan du vise mæ korsn du lese ekkoloddet?', 'Can you show me how you read the sounder?', 'laerevillig'], ['Den blåsa der står skeiv. Det plage mæ.', 'That buoy is crooked. It bothers me.', 'perfeksjonist'],
    ['Etter turen tar vi en pils. Det har æ bestemt.', 'After the trip we are having a beer. I have decided.', 'olglad'], ['Har alle fått i sæ nok vatn i dag?', 'Has everyone had enough water today?', 'omsorgsfull'],
    ['Står vi her og prate, eller ska vi jobbe?', 'Are we standing here talking, or are we working?', 'arbeidsjern'], ['Fesken kjæm når han kjæm. Ikkje nå stress.', 'The fish come when they come. No stress.', 'makelig'],
    ['Her fiska bestefar hver vinter. Han kalte det Gullgrunnen.', 'Grandad fished here every winter. He called it the Gold Ground.', 'lokalkjent'], ['Det va æ som fant den stimen, bare så det e sagt.', 'It was me who found that school, just so you know.', 'stolt'],
    ['Kæm har flytta kniven min? Igjen!', 'Who moved my knife? Again!', 'kranglefant']]
};
const pick1 = a => a[Math.floor(Math.random() * a.length)];
// A hand says the lines in the dialect of where he is from (Jonas 08.10.2026, tilbakemelding #44: «Mannskap burde skrive på dialekt med ord
// og uttrykk basert på hvor det kommer fra»). The lines are written in the Northern Norwegian of Troms; north of 65° N they stand as they
// are, and further south the words are changed by region: Trøndelag, Møre, the west and the south coast.
const DIALECTS = {
  tro:[['ikkje', 'itj'], ['kæm', 'kem'], ['kjæm', 'kjem'], ['fesken', 'fisken'], ['fesk', 'fisk'], ['sjyen', 'sjøen'], ['koffør', 'korfor'], ['dokker', 'dikkan']],
  mor:[['æ', 'eg'], ['mæ', 'meg'], ['sæ', 'seg'], ['dæ', 'deg'], ['dokker', 'dykk'], ['kæm', 'kven'], ['ka', 'kva'], ['korsn', 'korleis'], ['koffør', 'kvifor'], ['e', 'er'], ['ska', 'skal'], ['kjæm', 'kjem'], ['fesken', 'fisken'], ['fesk', 'fisk'], ['sjyen', 'sjøen'], ['nå', 'no']],
  vest:[['æ', 'eg'], ['mæ', 'meg'], ['sæ', 'seg'], ['dæ', 'deg'], ['dokker', 'dykk'], ['kæm', 'kven'], ['ka', 'kva'], ['korsn', 'korleis'], ['koffør', 'kvifor'], ['e', 'er'], ['ska', 'skal'], ['kjæm', 'kjem'], ['fesken', 'fisken'], ['fesk', 'fisk'], ['sjyen', 'sjøen'], ['nå', 'no']],
  sor:[['æ', 'jeg'], ['mæ', 'meg'], ['sæ', 'seg'], ['dæ', 'deg'], ['dokker', 'dere'], ['kæm', 'hvem'], ['ka', 'hva'], ['korsn', 'hvordan'], ['koffør', 'hvorfor'], ['e', 'er'], ['ska', 'skal'], ['kjæm', 'kommer'], ['ikkje', 'ikke'], ['fesken', 'fisken'], ['fesk', 'fisk'], ['sjyen', 'sjøen'], ['vatn', 'vann']]
};
// whole words, one by one (the letters æ, ø and å are no word characters to \b)
const capLike = (from, to) => from[0] !== from[0].toLowerCase() ? to[0].toUpperCase() + to.slice(1) : to;
// the dialect of a place: null north of 65° N (the lines stand as they are), else tro, mor, vest or sor
function dialectAt(p){ const la = natLL(p).lat; return la >= 65 ? null : la >= 63.3 ? 'tro' : la >= 62 ? 'mor' : la >= 59.2 ? 'vest' : 'sor'; }
function dialectOf(c){
  const pt = c && c.homePort && portById(c.homePort), q = pt || portById(S.home || HOME0); if (!q) return null;
  return dialectAt(q.p);
}
function dialectText(key, text){
  const d = DIALECTS[key]; if (!d) return text;
  return text.replace(/\p{L}+/gu, w => { for (const [from, to] of d) if (w.toLowerCase() === from) return capLike(w, to); return w; });
}
function crewDialect(c, text){ return dialectText(dialectOf(c), text); }
// the named folk's own lines (04-crew.js NAMED_CREW): Tony, the joker from Husøy who kept a shop and tended salmon before the nets
const NAMED_SAY = {tony:{
  chat:[['Æ sto bak disken i butikken i mange år. Nu står æ bak rekka. Færre kunda, meir fesk.', 'I stood behind the shop counter for years. Now I stand at the rail. Fewer customers, more fish.'],
    ['Æ passa laks i merd før. Dem svømte i ring heile dagen. Litt som oss, skipper.', 'I tended salmon in the pens before. They swam in circles all day. A bit like us, skipper.'],
    ['Vet du ka forskjellen på en røkter og en fesker e? Røkteren vet kor fesken e.', 'Know the difference between a farm hand and a fisher? The farm hand knows where the fish are.'],
    ['Æ har vært kjøpmann, røkter og fesker. Neste gang blir æ kanskje fesk, så får æ sett det fra den sia òg.', 'I have been a shopkeeper, a farm hand and a fisher. Next time maybe a fish, to see it from that side too.'],
    ['Husøy e verdens navle. Det e bare resten av verden som ikkje har skjønt det ennu.', 'Husøy is the hub of the world. The rest of the world just has not noticed yet.']],
  morning:[['God mårrå! Æ har sovna i verre køya enn den her, men ikkje mange.', 'Good morning! I have slept in worse bunks than this one, but not many.'],
    ['Kaffen e klar. Æ har lært å koke han av en røkter, så han e sterk nok te å vekke laks.', 'The coffee is ready. I learned to make it from a farm hand, so it is strong enough to wake salmon.']],
  goodCatch:[['Det her e som Black Friday i butikken, bare at kundan bit.', 'This is like Black Friday at the shop, only the customers bite.'],
    ['Nu slår vi kassa i butikken på Husøy, og den gikk bra, den.', 'Now we are beating the till at the Husøy shop, and that one did well.']],
  badCatch:[['Æ har sett meir fesk i frysedisken.', 'I have seen more fish in the freezer counter.'],
    ['Vi sku ha tatt med oss laksen fra merda. Han bet i alle fall.', 'We should have brought the salmon from the pens. At least they bit.']],
  tubFull:[['Karet e fullt, skipper! Det e kø ved kassa.', 'The tub is full, skipper! There is a queue at the till.']],
  cold:[['Det e så kaldt at æ sakne kjøledisken. Den va varmar.', 'It is so cold I miss the chiller cabinet. That was warmer.']],
  storm:[['Han blås så det e like før butikkskiltet på Husøy tar av.', 'It blows so hard the shop sign on Husøy is about to take off.']],
  calm:[['Så stilt at æ hør laksen tenke. Nei vent, det e magen min.', 'So still I can hear the salmon think. No wait, that is my stomach.']],
  hungry:[['Æ hadde en heil butikk full av mat før. Nu har æ ei tørr brødskive. Karriere, kalle dem det.', 'I had a whole shop full of food once. Now I have a dry slice of bread. A career, they call it.']],
  payday:[['Lott! Nu går æ i butikken æ sjøl sto i og kjøpe nokka dyrt. Full sirkel.', 'A share! Now I will go to the shop I used to keep and buy something dear. Full circle.']],
  haulGood:[['Garnet e fullt! Det e som å telle opp kassa lille julaften.', 'The net is full! It is like counting the till on the 23rd of December.']],
  haulBad:[['Mest tang. Tang selg dårlig. Æ har prøvd.', 'Mostly kelp. Kelp sells badly. I have tried.']],
  foodBad:[['Æ solgte bedre mat på tilbud, tre førr to.', 'I sold better food on offer, three for two.']],
  slip:[['Den der va på vei te butikken sjøl. La han gå.', 'That one was on its way to the shop by itself. Let it go.']],
  cut:[['Au. Det der hadde ikkje skjedd bak disken.', 'Ow. That would not have happened behind the counter.']],
  tired:[['Æ e så trøtt at æ sa «velkommen innom» te en måse.', 'I am so tired I said «welcome in» to a gull.']],
  longTrip:[['Æ begynne å savne laksan. Dem sa i alle fall ikkje nokka.', 'I am starting to miss the salmon. At least they said nothing.']],
  teamGood:[['Godt lag det her. Nesten like bra som kveldsskiftet i butikken, og dem va gode.', 'A good crew, this. Almost as good as the evening shift at the shop, and they were good.']]}};
// someone says a line for the situation: c, or a person whose ways suit one of the lines, or anyone aboard
// (vars fill the line's {t}, {place}, {sp}: a value, or [no, en]; filled after the dialect, so a place keeps its name)
function crewSay(c, sit, vars){
  const on = crewAboard(), L0 = sit && SAY[sit]; if (!on.length || !L0) return false;
  // what happens is said at once, but not more than once every 15 minutes
  if (S.t - (S.sayT || -1e9) < 15) return false;
  let who = c, pool;
  if (who) pool = L0.filter(l => !l[2] || who.traits.includes(l[2]));
  else { const fit = L0.filter(l => l[2] && on.some(p => p.traits.includes(l[2])));
    if (fit.length && Math.random() < 0.6){ const l = pick1(fit); who = pick1(on.filter(p => p.traits.includes(l[2]))); pool = [l]; }
    else { pool = L0.filter(l => !l[2]); who = pick1(on); } }
  // a named person aboard with lines of their own for this: theirs, three times in four (and when nobody was picked for them, they
  // are picked half the time)
  if (!c){ const nm = on.filter(p => p.nid && NAMED_SAY[p.nid] && NAMED_SAY[p.nid][sit]); if (nm.length && Math.random() < 0.5) who = pick1(nm); }
  if (who && who.nid && NAMED_SAY[who.nid] && NAMED_SAY[who.nid][sit] && Math.random() < 0.75) pool = NAMED_SAY[who.nid][sit];
  if (!pool.length || !who) return false;
  const fill = (t, i) => vars ? t.replace(/\{(\w+)\}/g, (m, k) => vars[k] == null ? m : Array.isArray(vars[k]) ? vars[k][i] : vars[k]) : t;
  const l0 = pick1(pool), l = [fill(crewDialect(who, l0[0]), 0), fill(l0[1], 1)], nm = who.name.split(' ')[0], no = l[0]; S.sayT = S.t;
  log(nm + ': «' + no + '»', nm + ': «' + l[1] + '»');
  (who.said = who.said || []).push({t:S.t, no, en:l[1]}); if (who.said.length > 5) who.said.shift();
  if (hooks.onSay && meAboard()) hooks.onSay(who, no, l[1]);
  return true;
}
// the boat's state and the skipper's: once an hour at sea, each thing at most once a game day (S.gsay), and again after refuelling
function vitalsTalk(on){
  const b = S.boat; if (!on.length || b.status === 'port' || !BOAT.fuelCap) return;
  const said = S.gsay || (S.gsay = {}), fresh = k => S.t - (said[k] || -1e9) > 24 * 60, say = k => { if (fresh(k) && crewSay(null, k)){ said[k] = S.t; return true; } return false; };
  const f = b.fuel / BOAT.fuelCap;
  if (f > 0.4){ delete said.fuelLow; delete said.fuelCrit; }
  if (f < 0.1 && say('fuelCrit')) return;
  if (f < 0.25 && f >= 0.1 && say('fuelLow')) return;
  if (meAboard() && !asleep() && S.energy != null && S.energy < ENERGY.warn && !energyOff()) say('meTired');
}
// once an hour at sea: now and then (at most every 1.5 hours) someone remarks on how things are
function sayHour(H, on, hs){
  const b = S.boat; if (!on.length || b.status === 'port' || S.t - (S.sayT || -1e9) < 90 || Math.random() > 0.55) return;
  const W = windAt(H), hr = gDate(H).getUTCHours(), fs = S.fsess, sits = [];
  if (b.status === 'fishing' && fs && S.t - fs.t0 >= 60){ const kgh = fs.kg / ((S.t - fs.t0) / 60); if (kgh > 40) sits.push(['goodCatch']); else if (kgh < 8 && S.t - fs.t0 >= 120) sits.push(['badCatch']); }
  if (deckPending() > tubCap() * 0.8) sits.push(['tubFull']);
  if (coldPen(H, hs) > 0.1) sits.push(['cold']);
  { const M = S.meal, tv = typeof crewTeam === 'function' ? crewTeam().v : 50; if (M && M.due != null && S.t - M.due > 20) sits.push(['hungry']); if (tv >= 72 && Math.random() < 0.4) sits.push(['teamGood']); else if (tv < 35) sits.push(['teamBad']); }
  const sick = on.find(c => c.traits.includes('sjosyk')); if (sick && hs > 1.2) sits.push(['seasick', sick]);
  const tired = on.slice().sort((a, c) => c.fatigue - a.fatigue)[0]; if (tired.fatigue > 70) sits.push(['tired', tired]);
  if (hs > 2 || W > 14) sits.push(['storm']); else if (W < 2) sits.push(['calm']);
  if (S.workLog && S.workLog.length >= 12 && S.workLog.slice(-12).every(v => v)) sits.push(['longTrip']);
  // the boat's own facilities (schema v2): no galley on a long day, no toilet on a longer one
  { const F = BOAT.fac || {}; let n = 0; for (let i = (S.workLog || []).length - 1; i >= 0 && S.workLog[i]; i--) n++;
    if (F.galley === 'none' && n >= 10) sits.push(['noGalley']); if (!F.wc && n >= 12) sits.push(['noWc']); }
  if (hr >= 5 && hr <= 7) sits.push(['morning']);
  // advice first when someone aboard knows: the weather turning, a better ground (each at most every six hours)
  if (crewAdvice(H, on, W, fs)) return;
  const s = sits.length && Math.random() < 0.75 ? pick1(sits) : ['chat'];
  crewSay(s[1] || null, s[0]);
}
// ---- advice from those who know (Jonas 23.10.2026: «de kan gjerne ta initiativ og komme med kommentarer knyttet til driften om de vet
// hva de snakker om, men det skal ikke komme opp et ja/nei-spørsmål»): the most seasoned hand (seamanship 3 or more) speaks when the
// forecast brings more wind than the boat is built for within six hours; the most experienced (experience 3.5 or more, or local to these
// waters) speaks of a better ground near by after two poor hours. A word to go by, said once in six hours each; nothing to answer.
function crewAdvice(H, on, W, fs){
  const b = S.boat, said = S.gsay || (S.gsay = {}), fresh = k => S.t - (said[k] || -1e9) > 6 * 60;
  const sea = on.slice().sort((a, c) => c.attr.sjo - a.attr.sjo)[0];
  if (sea && sea.attr.sjo >= 3 && fresh('adviceWx') && BOAT.risk){ let at = null;
    try { for (let k = 1; k <= 6 && at == null; k++) if (fcWind(H + k, H, b.pos) >= BOAT.risk[2]) at = H + k; } catch (e) { /* no forecast here */ }
    if (at != null && W < BOAT.risk[2] - 1 && crewSay(sea, 'adviceWx', {t:hm(at)})){ said.adviceWx = S.t; return true; } }
  if (b.status === 'fishing' && fs && S.t - fs.t0 >= 120 && fs.kg / ((S.t - fs.t0) / 60) < 8 && fresh('adviceGround')){
    const near = c => c.traits.includes('lokalkjent') && c.homePort && portById(c.homePort) && dist(portById(c.homePort).p, b.pos) < 25;
    const who = on.filter(c => c.attr.erf >= 3.5 || near(c)).sort((a, c) => c.attr.erf - a.attr.erf)[0]; if (!who) return false;
    const g = adviceGround(H), cap = t => t.charAt(0).toUpperCase() + t.slice(1);
    if (g && crewSay(who, 'adviceGround', {place:g.place, Place:g.place.map(cap), sp:[SPECIES[g.sp].no.toLowerCase(), SPECIES[g.sp].en.toLowerCase()]})){ said.adviceGround = S.t; return true; } }
  return false;
}
// a better ground within six kilometres for cod, saithe or haddock: the best point by the fish model, worth it at half as much again
function adviceGround(H){
  const p0 = S.boat.pos; let best = null;
  for (const sp of ['torsk', 'sei', 'hyse']){ let here = 0; try { here = density(sp, p0, H); } catch (e) { continue; }
    for (let dy = -6; dy <= 6; dy += 0.8) for (let dx = -6; dx <= 6; dx += 0.8){ if (dx * dx + dy * dy > 36 || dx * dx + dy * dy < 2) continue; const p = {x:p0.x + dx, y:p0.y + dy};
      try { if (isLand(p)) continue; const d = depthF(p); if (d < 8 || d > 400) continue; const v = density(sp, p, H), r = v / Math.max(1e-9, here); if (r >= 1.5 && (!best || r > best.r)) best = {sp, p, r}; } catch (e) { /* a block not loaded */ } } }
  if (!best) return null;
  // said as a way from the nearest harbour within 15 km: «nord for Gryllefjord», or «ved Gryllefjord» close in
  let pt = null, pd = 15; for (const q of PORTS){ const d = dist(q.p, best.p); if (d < pd){ pd = d; pt = q; } } if (!pt) return null;
  if (pd < 1.5) return {sp:best.sp, p:best.p, place:['ved ' + pt.name, 'off ' + pt.name]};
  const deg = (Math.atan2(best.p.x - pt.p.x, pt.p.y - best.p.y) * 180 / Math.PI + gridGamma(pt.p) + 360) % 360, i = Math.round(deg / 45) % 8;
  const NO = ['nord', 'nordøst', 'øst', 'sørøst', 'sør', 'sørvest', 'vest', 'nordvest'], EN = ['north', 'north-east', 'east', 'south-east', 'south', 'south-west', 'west', 'north-west'];
  return {sp:best.sp, p:best.p, place:[NO[i] + ' for ' + pt.name, EN[i] + ' of ' + pt.name]};
}
// ---- mistakes on deck (Jonas 23.10.2026: «Ja, det kan de godt gjøre. Det skaper realisme»): now and then a fish slips over the side, the
// knife slips and someone cuts a hand, or a fish is gutted badly. Likelier tired, cold, in a heavy sea, with little skill or little heart in
// it; rare otherwise (about once in a long day at the table). A cut slows the one cut for four hours (04-crew.js crewDrive 'cut').
// (the dice for the mistakes: Math.random, or a seeded run for the tests, window.CREW_SEED, so a test sees the same slips each time)
function crewRand(){ if (typeof window === 'undefined' || window.CREW_SEED == null) return Math.random(); window.CREW_SEED = (window.CREW_SEED * 1664525 + 1013904223) >>> 0; return window.CREW_SEED / 4294967296; }
// The knives and the gaff (OPP1 of docs/planer/oppgraderinger.md): the three ways it goes are 45, 30 and 25 % of the base chance; the gaff
// takes its share off the first (a fish over the rail), the knife its share off the other two (badly gutted, a cut), never across.
// The chance of any of them is the base chance times what is left of the three; at tier 1 it is as before, the same dice included.
const SLIP_W = {rail:0.45, botch:0.30, cut:0.25};
function crewSlip(team){
  if (!team.length) return;
  const b = S.boat, H = S.t / 60, hs = hsWork(b.pos, H), cp = coldPen(H, hs);
  const wr = SLIP_W.rail * upgSum(-hookX('rail')), kn = upgSum(-equipTier('kniv').slip), wb = SLIP_W.botch * kn, wc = SLIP_W.cut * kn, W = wr + wb + wc;
  for (const c of team){
    const sk = (c.gear && c.gear.sloy) || 1, f = c.fatigue / 100, e = crewEffort(c, H, hs).f;
    const pr = 0.0012 * (1 + 2 * f * f + Math.max(0, hs - 1) + 2 * cp + (5 - sk) / 3 + 3 * Math.max(0, 1 - e));
    if (crewRand() >= pr * W) continue;
    const r = crewRand() * W, nm = c.name.split(' ')[0];
    if (r < wr){ const x = S.hold.filter(y => !y.iced && !liveLot(y) && y.kg > 0.5).sort((a, y) => y.kg - a.kg)[0]; if (!x) continue;
      const kg = Math.min(x.kg, 1.5 + crewRand() * 3); if (x.n) x.n = Math.max(0, x.n - 1); bycLost(kg / S.hold.reduce((a, y) => a + (y.sp === x.sp ? y.kg : 0), 0), x.sp); x.kg -= kg; if (x.kg < 0.01) S.hold.splice(S.hold.indexOf(x), 1); railLost(kg);
      log(nm + ' mistet en ' + SPECIES[x.sp].no.toLowerCase() + ' på ' + fmt(kg, 1) + ' kg over ripa.', nm + ' lost a ' + SPECIES[x.sp].en.toLowerCase() + ' of ' + fmt(kg, 1) + ' kg over the rail.'); crewSay(c, 'slip'); if (hooks.onCrewFx) hooks.onCrewFx(c, 'slip', {sp:x.sp, kg}); }
    else if (r < wr + wb){ const x = S.hold.find(y => y.gut && !y.iced && !liveLot(y)); if (!x) continue;
      x.fresh = Math.max(0, x.fresh - 6 * Math.min(1, 4 / x.kg)); log(nm + ' sløyde en fisk stygt. Den blir litt dårligere betalt.', nm + ' gutted a fish badly. It will fetch a little less.'); crewSay(c, 'botch'); }
    else { c.cut = S.t + 240; log(nm + ' skar seg i hånda på sløyekniven.', nm + ' cut a hand on the gutting knife.'); crewSay(c, 'cut'); if (hooks.onCrewFx) hooks.onCrewFx(c, 'cut'); }
  }
}

// the fish lost over the rail (S.stats.lostRail): kg and number for the whole company, in all and this week (w, wkg, wn), and this
// week's per boat (v, by the vessel's id: the gaff is the boat's), so the gaff's card can show what a better one would save (OPP1)
function railLost(kg){
  const st = S.stats || (S.stats = {}), w = weekOfH(S.t / 60), R = st.lostRail || (st.lostRail = {kg:0, n:0, w, wkg:0, wn:0});
  if (R.w !== w){ R.w = w; R.wkg = 0; R.wn = 0; }
  R.kg += kg; R.n++; R.wkg += kg; R.wn++;
  const V = R.v || (R.v = {}), id = S.cur == null ? '_' : S.cur; for (const q in V) if (V[q].w !== w) delete V[q];
  const x = V[id] || (V[id] = {w, kg:0, n:0}); x.kg += kg; x.n++;
}
// this week's loss over the rail on one boat (the one bound now): {kg, n}
function railWeek(id = S.cur){ const R = (S.stats || {}).lostRail, x = R && R.v && R.v[id == null ? '_' : id]; return x && x.w === weekOfH(S.t / 60) ? x : {kg:0, n:0}; }

// ===== Del 2 of «mannskap med liv» (docs/mannskap-plan.md; Jonas 17.10.2026): each person's life beside the work =====
// c.life = {fam, goal, saved, target, best, story[], notice, day, bday}: a family at home, a dream (a boat of their own, skipper of a
// second boat, or a quiet life), savings that grow with what they earn aboard, a story of at most twelve lines, and the week's notice
// when the dream is within reach. Everything runs on the game's hours (crewTick), so it goes on while the game is closed (catchUp).
const LIFE_BOATS = ['Havella', 'Solglimt', 'Nordlys', 'Fjordgutt', 'Straumen', 'Vårsol', 'Kvitnes', 'Leik', 'Trygg', 'Brødrene', 'Måken', 'Sjøblomst'];
const LIFE_GOAL = {egenbat:['Egen båt', 'A boat of their own'], skipper:['Føre båt nummer to', 'Skipper of a second boat'], ro:['Et rolig liv', 'A quiet life']};
function crewLife(c){
  if (c.life) return c.life;
  const r = Math.random, a = c.age || 30;
  const fam = a < 26 ? (r() < 0.75 ? 'single' : 'partner') : a <= 40 ? (r() < 0.3 ? 'single' : r() < 0.5 ? 'partner' : 'kids') : (r() < 0.1 ? 'single' : r() < 0.28 ? 'partner' : 'kids');
  const g = r(), goal = a < 35 ? (g < 0.55 ? 'egenbat' : g < 0.8 ? 'skipper' : 'ro') : a <= 50 ? (g < 0.3 ? 'egenbat' : g < 0.6 ? 'skipper' : 'ro') : (g < 0.1 ? 'egenbat' : g < 0.25 ? 'skipper' : 'ro');
  const target = Math.round((600000 + r() * 300000) / 10000) * 10000;   // a used sjark with gear
  const saved = Math.min(Math.round(target * 0.7), Math.round((c.yrs || 0) * 25000 * (0.3 + r() * 0.7) / 1000) * 1000);   // never from nought (docs/engasjement.md: endowed progress)
  c.life = {fam, goal, saved, target, best:0, story:[], notice:null, day:-1, bday:Math.floor(r() * 365)};
  lifeStory(c, 'Mønstret på «' + (S.boatName || 'båten') + '».', 'Signed on the «' + (S.boatName || 'boat') + '».');
  return c.life;
}
function lifeStory(c, no, en){ const L = crewLife(c); L.story.push([S.t, no, en]); while (L.story.length > 12) L.story.shift(); }
// what was earned aboard goes to the savings: 40 % of it, 25 % with children at home
function lifeEarn(c, sum){ if (!(sum > 0) || !c) return; const L = crewLife(c); L.saved += Math.round(sum * (L.fam === 'kids' ? 0.25 : 0.4));
  if (sum > L.best){ L.best = sum; if (sum >= 15000) lifeStory(c, 'Beste oppgjøret så langt: ' + kr(sum) + '.', 'Best settlement so far: ' + kr(sum) + '.'); } }
function lifeOff(c, days, no, en, sno, sen){ c.off = true; c.offUntil = S.t + days * 1440; msg(c.name, crewDialect(c, no), en); lifeStory(c, sno, sen); }
// once a day for each person: a birthday, the notice and the day it is up, and the small and large things of a life ashore
function lifeDay(c, H){
  const L = crewLife(c), day = Math.floor(H / 24); if (L.day === day) return; const fresh = L.day === -1; L.day = day; if (fresh) return;
  const d = gDate(H), doy = Math.floor((Date.UTC(d.getUTCFullYear(), d.getUTCMonth(), d.getUTCDate()) - Date.UTC(d.getUTCFullYear(), 0, 1)) / 864e5);
  if (doy === L.bday){ c.age = (c.age || 30) + 1; msg(c.name, crewDialect(c, 'Jeg fyller ' + c.age + ' i dag. Kaka står i byssa.'), 'I turn ' + c.age + ' today. The cake is in the galley.'); lifeStory(c, 'Fylte ' + c.age + ' år om bord.', 'Turned ' + c.age + ' aboard.'); for (const o of S.crew) if (o !== c) o.morale = Math.min(100, o.morale + 2); }
  if (L.notice && !c.opp){ if (S.t >= L.notice && S.boat.status === 'port') lifeDepart(c); return; }   // (a week's notice from a save before Ø11.9)
  if (c.off && c.offUntil) return;
  // the dream within reach: notice by the law (Ø11.9, crewNotice in 04-crew.js), ashore at the first harbour after it (crewOppTick)
  // (an apprentice goes at the end of his time instead, laerHour)
  if (L.goal === 'egenbat' && L.saved >= L.target && !c.opp && !(c.laer && !c.laer.done)){ const o = crewNotice(c, 'egenbat'); if (o) L.notice = o.end; return; }
  if (L.goal === 'skipper' && !L.saidSkip && c.attr.erf >= 4.5 && c.attr.sjo >= 4){ L.saidSkip = true; msg(c.name, crewDialect(c, 'Jeg er klar til å føre en båt for deg den dagen du får en til.'), 'I am ready to skipper a boat for you the day you get another.'); }
  const r = Math.random();
  if (L.fam === 'partner' && c.age < 50 && r < 0.0012){ lifeOff(c, 3, 'Jeg gifter meg på lørdag! Jeg tar tre dager fri.', 'I am getting married on Saturday! I take three days off.', 'Giftet seg.', 'Got married.'); for (const o of S.crew) o.morale = Math.min(100, o.morale + 3); }
  else if ((L.fam === 'partner' || L.fam === 'kids') && c.age < 46 && r < 0.0020){ L.fam = 'kids'; lifeOff(c, 2, 'Vi har fått en liten en! Jeg er hjemme et par dager.', 'We have had a little one! I am at home a couple of days.', 'Ble forelder.', 'Became a parent.'); }
  else if (r < 0.0035) lifeOff(c, 1 + Math.floor(Math.random() * 3), 'Jeg ligger med feber. Jeg er tilbake om noen dager.', 'I am down with a fever. Back in a few days.', 'Lå syk noen dager.', 'Was ill a few days.');
}
// a fall on deck in a heavy sea (per hour fishing, hs the significant wave height): two to three weeks ashore
function lifeInjury(c, hs){ if (c.offUntil || !(hs > 2.2) || Math.random() >= 0.0006 * (hs - 2.2)) return;
  lifeOff(c, 14 + Math.floor(Math.random() * 8), 'Jeg gikk over ende på dekk og slo foten stygt. Legen sier noen uker i land.', 'I went over on deck and hurt my leg badly. The doctor says some weeks ashore.', 'Skadet seg på dekk i grov sjø.', 'Was hurt on deck in a heavy sea.'); c.morale = Math.max(0, c.morale - 10); }
// time off that has a date on it runs out by itself
function lifeOffTick(c){ if (c.offUntil && S.t >= c.offUntil){ c.off = false; delete c.offUntil; msg(c.name, crewDialect(c, 'Jeg er tilbake om bord.'), 'I am back aboard.'); } }
// off to a boat of their own: the name of the boat, a look to remember them by, and a place among the alumni (at most ten) who fish
// out of their home port and come back to the exchange after a year or two
function lifeDepart(c){
  const L = crewLife(c), hp = c.homePort && portById(c.homePort), used = new Set((S.alumni || []).map(a => a.boat)), boat = LIFE_BOATS.find(b => !used.has(b)) || LIFE_BOATS[Math.floor(Math.random() * LIFE_BOATS.length)];
  // the apprentice at the end of his time (laerHour's notice); one who leaves before it (unhappy, with the savings) goes as any other and
  // is no apprentice any more (no badge, and back in the exchange in a year or two like the rest)
  const laer = !!(c.laer && !c.laer.done && c.opp && c.opp.gr === 'laer'); if (laer) c.laer.done = S.t; else delete c.laer;
  lifeStory(c, 'Kjøpte egen båt, «' + boat + '».', 'Bought a boat of their own, the «' + boat + '».');
  let lk = null; try { lk = typeof lookOf === 'function' && typeof lookKey === 'function' ? lookKey(lookOf(c)) : null; } catch (e){}
  const snap = JSON.parse(JSON.stringify(Object.assign({}, c, {wk:undefined, grudge:{}, earn:[], off:false, offUntil:undefined, trip:undefined, sleepW:undefined, bunk:undefined, low:0})));
  // (an apprentice keeps his boat: laer marks him in the list, and he never comes back to the exchange, alumniReturn; the ten kept are
  // the apprentices first, then the latest of the others)
  const A0 = (S.alumni || []).filter(a => a.id !== c.id).concat([Object.assign({id:c.id, name:c.name, boat, home:c.home, homePort:c.homePort, lk, t0:S.t, back:S.t + Math.round((365 + Math.random() * 365) * 1440), c:snap}, laer ? {laer:1} : {})]);
  while (A0.length > 10){ const i = A0.findIndex(a => !a.laer); A0.splice(i < 0 ? 0 : i, 1); } S.alumni = A0;
  crewQuit(c, crewDialect(c, laer ? 'Takk for alt du har lært meg. Nå går jeg om bord i min egen. Du ser meg på feltet.' : 'Takk for tiden om bord. Nå går jeg om bord i min egen. Du ser meg nok på feltet.'), laer ? 'Thank you for all you have taught me. Now I go aboard my own. You will see me on the grounds.' : 'Thank you for the time aboard. Now I go aboard my own. You will see me on the grounds.');
  log(c.name + ' har kjøpt egen båt, «' + boat + '», og fisker fra ' + (hp ? hp.name : c.home) + '.', c.name + ' has bought a boat of their own, the «' + boat + '», and fishes out of ' + (hp ? hp.name : c.home) + '.');
  if (laer) laerDone(c, boat, hp);
}
// the alumni's boats on the AIS (core/05-vessels.js npcStates): on the nearest named fishing ground within 40 km of the home port
// (Ø14 F3, 11.11.2026: Fiskeridirektoratet's grounds along the whole coast, feltNear in 01-world.js, not Senja's six), 07–15 every day
// but Sunday; no ground that near, and the boat stays out of sight. a.gv: the place was found after F3 (one from before is found anew)
function alumniGround(a){ if (a.g !== undefined && a.gv === 1) return a.g; const hp = (a.homePort && portById(a.homePort)) || portById(S.home || HOME0) || portById('finnsnes');
  if (!hp){ a.gv = 1; return a.g = null; }   // a home with no port in the game: out of the skipper's home port
  const q = feltNear(hp.p, 40).find(k => k.d > 1.5 && feltSd(k.g, k.p.x, k.p.y) > 0), g = q ? {x:Math.round(q.p.x * 1000) / 1000, y:Math.round(q.p.y * 1000) / 1000} : null;
  // (kept only once the grounds' shapes are in, or known not to come: before that every ground is a circle round its label point)
  if (typeof FELTW !== 'undefined' && FELTW.key >= 1){ a.g = g; a.gv = 1; } return g; }
function alumniStates(H){
  const out = []; if (!S.alumni || !S.alumni.length) return out; const d = gDate(H), hod = d.getUTCHours() + d.getUTCMinutes() / 60; if (d.getUTCDay() === 0) return out;
  S.alumni.forEach((a, i) => { const G = alumniGround(a); if (!G) return; const j = (lookHash(String(a.id)) % 100) / 100; if (hod < 7 + j || hod >= 15 + j * 1.5) return;
    out.push({id:'al' + a.id, name:a.boat, type:'sjark', p:{x:G.x + Math.sin(i * 2.1 + j) * 0.5, y:G.y + Math.cos(i * 2.1 + j) * 0.5}, hd:0.3 + i + j, cog:0.3 + i + j, v:0, st:'fishing', alum:true, L:10.99, B:3.9, liv:(i % 3) + 1, lk:a.lk || '', ck:'', first:a.name.split(' ')[0]}); });
  return out;
}
// passing an old hand on the grounds: a horn from her boat, once a day (until the VHF talk is built)
function lifeHail(H){
  if (!S.alumni || !S.alumni.length || S.boat.status === 'port') return; const day = Math.floor(H / 24);
  for (const n of alumniStates(H)){ const a = S.alumni.find(x => 'al' + x.id === n.id); if (!a || a.hailDay === day || dist(n.p, S.boat.pos) > 1.5) continue; a.hailDay = day;
    if (a.laer) msg('Sjøen', n.first + ', lærlingen din, tuter til deg fra «' + a.boat + '».', n.first + ', your apprentice, sounds the horn at you from the «' + a.boat + '».');
    else msg('Sjøen', n.first + ' tuter til deg fra «' + a.boat + '».', n.first + ' sounds the horn at you from the «' + a.boat + '».');
    if (typeof SND !== 'undefined' && SND.horn) SND.horn(0.6); if (typeof G3 !== 'undefined' && G3.sayBoat) G3.sayBoat(n.id, S.lang === 'en' ? (a.laer ? 'Thanks for everything!' : 'Good to see you!') : crewDialect(a.c || null, a.laer ? 'Takk for alt!' : 'Godt å se deg!')); }
}
// ===== the small errands (Oppdrag 2, punkt 2; steg 45a, 12.11.2026; docs/planer/oppdrag-2.md, 5.6 in docs/systemer/folk-om-bord.md) =====
// One aboard asks for something that belongs to their life while the boat is out: in by their home harbour, a short call at a harbour
// on the way, or a day off. Jonas 30.10.2026: «de må være kontekstualiserte slik at han ikke spør om å dra hjem til feks botnhamn hvis
// båten ligger i kirkenes»: home only when it is within ERRAND.nm of the boat, a call only where the boat is (ERRAND.min at her cruising speed),
// and a day off says home only when home is that near. Never money, never a wait, never a deadline with a cost (CLAUDE.md, «Engasjement og
// inntekt»): «Ikke nå» does nothing but keep them from asking again for a week; «Ja» and the errand done gives a line in their story and
// a week of learning a little faster (learnHour). At most one open errand aboard (c.err on the one who asked), one ask per person per week, not in their
// first week aboard, not on the first trip, not in a gale. All the numbers are start values for the play test.
const ERRAND = {nm:40, min:20, week:7 * 1440, life:1440, learn:1.05, p:0.006, h0:8, h1:20, gale:13.9};
// the reasons, each with whom and where it fits (c the person, w {port:true in a harbour}); none fits, and the first is used
const ERRAND_WHY = {
  home:[['Søstera mi har en pakke til meg.', 'My sister has a parcel for me.'], ['Mor fyller år, og jeg vil stikke innom med blomster.', 'Mum has her birthday, and I would like to drop in with flowers.', c => (c.age || 30) < 60], ['Jeg har glemt medisinen min hjemme.', 'I left my medicine at home.']],
  stop:[['Jeg må på apoteket og hente medisin.', 'I need the chemist for my medicine.'], ['Jeg har en pakke som venter på posten der.', 'I have a parcel waiting at the post office there.'], ['Telefonen min er knust, og de har en butikk der.', 'My phone is broken, and there is a shop there.']],
  offHome:[['Jeg vil hjem en dag, det er dåp i familien.', 'I would like a day at home, there is a christening in the family.'], ['Ungen min har avslutning på skolen.', 'My youngest has the end-of-term show at school.', c => crewLife(c).fam === 'kids'], ['Jeg vil hjem og hjelpe far med båtnaustet.', 'I would like to go home and help Dad with the boathouse.', c => (c.age || 30) < 55]],
  off:[['Jeg trenger en dag på land for å ringe hjem og sove ut.', 'I need a day ashore to call home and sleep in.'], ['Jeg vil gå en tur i fjellet mens vi ligger her.', 'I would like a walk in the hills while we lie here.', (c, w) => w.port], ['Ryggen trenger en dag uten løft.', 'My back needs a day without lifting.']]};
const errWhy = (k, c, w, r) => { const a = ERRAND_WHY[k].filter(x => !x[2] || x[2](c, w)), q = a.length ? a : ERRAND_WHY[k].slice(0, 1); const x = q[Math.floor(r() * q.length) % q.length]; return [x[0], x[1]]; };
// what they tell about themselves when it is done (lifeStory): by their family and their dream
function errandLine(c){
  const L = crewLife(c), first = c.name.split(' ')[0];
  const fam = L.fam === 'kids' ? ['Fortalte om ungene hjemme og viste bilder av dem.', 'Told about the children at home and showed pictures of them.']
    : L.fam === 'partner' ? ['Fortalte om den som venter hjemme.', 'Told about the one who waits at home.'] : ['Fortalte om oppveksten sin.', 'Told about growing up.'];
  const goal = L.goal === 'egenbat' ? ['Fortalte om båten ' + first + ' sparer til.', 'Told about the boat ' + first + ' is saving for.'] : L.goal === 'skipper' ? ['Fortalte at ' + first + ' vil føre båt en dag.', 'Told that ' + first + ' wants to skipper a boat one day.'] : ['Fortalte om det rolige livet ' + first + ' vil ha.', 'Told about the quiet life ' + first + ' wants.'];
  return crewRand() < 0.5 ? fam : goal;
}
// the boat's cruising speed in km a minute, for the call on the way (ERRAND.min)
const errKmMin = () => Math.max(4, BOAT.vcruise || 6) * NM / 60;
// may this person ask now (not who is picked, nor where): aboard, settled in, not on notice or off, a week since the last ask
function errandMay(c){
  if (!c || !c.attr || c.off || c.opp || c.fly || c.mobOff) return false; const L = crewLife(c);
  return S.t - (c.hiredT || 0) >= ERRAND.week && S.t - (L.errT == null ? -1e12 : L.errT) >= ERRAND.week;
}
// what this person could ask for where the boat is now, or null: {k:'home'|'stop'|'off', port, why:[no, en]}. Home only within ERRAND.nm of
// the boat; a call at a harbour within ERRAND.min at her cruising speed; a day off only in a harbour or on the way in
function errandPick(c, r = crewRand){
  const b = S.boat; if (!b || !b.pos) return null;
  // on the way in: back to a harbour, not the run for shelter (Driftsplan 2's «ly», 06h-plan2-engine.js, is returning too)
  const sea = b.status === 'sailing' || b.status === 'fishing' || b.status === 'idle', inPort = b.status === 'port', goingIn = sea && !!(S.plan && S.plan.returning && S.plan.opsK !== 'ly');
  // never the harbour she just left (b.errFrom, the last one she lay in): asking to call in there an hour out makes no sense
  const hp = c.homePort ? portById(c.homePort) : null, near = hp && hp.p && dist(hp.p, b.pos) <= ERRAND.nm * NM && portFits(hp, b.type) ? hp : null;
  const pick = a => a[Math.floor(r() * a.length) % a.length], opts = [], w = {port:inPort};
  if (sea && near && near.id !== b.errFrom) opts.push({k:'home', port:near.id, why:errWhy('home', c, w, r)});
  // a call at a harbour or a plant, not at a shop or a yard of 06c-steder.js («Ålesund utstyrsbutikk»; the filter of placeAt in 01-world.js)
  if (sea && !opts.length){ const R = errKmMin() * ERRAND.min, q = PORTS.filter(pt => pt.p && !pt.rorbu && !(pt.sted && pt.coastal && !pt.mottak) && pt.id !== (hp && hp.id) && pt.id !== b.errFrom && dist(pt.p, b.pos) <= R && portFits(pt, b.type)).sort((x, y) => dist(x.p, b.pos) - dist(y.p, b.pos))[0];
    if (q) opts.push({k:'stop', port:q.id, why:errWhy('stop', c, w, r)}); }
  if (inPort || goingIn) opts.push({k:'off', port:null, why:errWhy(near ? 'offHome' : 'off', c, w, r)});
  return opts.length ? pick(opts) : null;
}
// the question, in their own words and dialect
function errandAskText(c, E){
  const pt = E.port && portById(E.port), nm = pt ? pt.name : '';
  const q = E.k === 'home' ? ['Kan vi gå innom ' + nm + '? ', 'Could we call in at ' + nm + '? '] : E.k === 'stop' ? ['Kan vi legge til i ' + nm + ' en liten stund? ', 'Could we put in at ' + nm + ' for a little while? '] : ['Kan jeg få en fridag? ', 'Could I have a day off? '];
  return [q[0] + E.why[0], q[1] + E.why[1]];
}
const errEv = (k, E) => { if (typeof cloudEv === 'function') cloudEv('crew_errand', {k, e:E.k}); };
// the open errand aboard, on the one who asked (c.err; a crew member's own field, so it goes with the vessel when the fleet ticks, eachVessel)
const errOpen = () => (S.crew || []).find(c => c.err) || null;
// an errand that comes to nothing: the event, and a word when it had been said yes to, so a promise is not just gone
function errLapse(c, E){ errEv('lapse', E); delete c.err;
  if (E.ok && S.crew.includes(c)) msg(c.name, crewDialect(c, E.k === 'off' ? 'Det ble ingen fridag denne gangen. Det går fint.' : 'Det ble ikke noe av å gå innom denne gangen. Det går fint.'), E.k === 'off' ? 'No day off this time. That is all right.' : 'We did not call in this time. That is all right.'); }
// once an hour (crewTick, for each vessel in turn): an open errand is done or runs out; else, by day and in fair weather, one aboard may ask.
// Done only with you aboard and them aboard (the skipper made the call; a part-timer on his day ashore was not there)
function errandHour(H){
  const b = S.boat, c0 = errOpen(); if (b.status === 'port' && b.port) b.errFrom = b.port;
  if (c0){ const E = c0.err, at = b.status === 'port', here = meAboard() && crewAboard(H, true).includes(c0);
    if (c0.off || c0.opp || c0.fly || c0.mobOff) return errLapse(c0, E);   // ashore for other reasons, or on notice: no more of it
    if (E.k !== 'off' && at && b.port === E.port && here) return errandDone(c0);   // they called in where asked (also with no answer given: she did it)
    if (E.k === 'off' && E.ok && at) return errandDone(c0);                          // the day off, once in a harbour
    // a day gone (three for a day off said yes to, on the way in), or in a harbour elsewhere: no more, and no harm
    if (S.t - E.t0 >= ERRAND.life * (E.k === 'off' && E.ok ? 3 : 1) || (E.k !== 'off' && at && b.port !== E.port && S.t - E.t0 > 60)) errLapse(c0, E);
    return; }
  // no new question while the time away is played (catchUp, FS_AWAY in 09e-fartstid.js): nobody could answer it, and the funnel would count it
  if (S.tut || (typeof FS_AWAY !== 'undefined' && FS_AWAY) || (typeof lagOf === 'function' && lagOf()) || !meAboard()) return;
  const hr = gDate(H).getUTCHours(); if (hr < ERRAND.h0 || hr >= ERRAND.h1) return;
  if (windAt(H, b.pos) >= ERRAND.gale) return;   // never in a gale (Bft 7 and over)
  for (const c of crewAboard(H)){ if (!errandMay(c) || crewRand() >= ERRAND.p) continue;
    const P = errandPick(c); if (!P) continue;
    crewLife(c).errT = S.t; c.err = Object.assign({t0:S.t, ok:false}, P);
    const tx = errandAskText(c, c.err), k = crewAsk(c.id, 'err', ['Svar på kortet under Mannskap.', 'Answer on the card under Crew.']); msg(c.name, crewDialect(c, tx[0]) + k.no, tx[1] + k.en, k.x);
    errEv('ask', c.err); return; }
}
// the answer on the card: yes, or not now (which does nothing but keep the week before they ask again)
// a question from the crew that waits for an answer (Mannskapsstyring S1): an errand not yet said yes to, an apprentice's question, a
// quarrel or discontent (S.cevt). The dot on «Om bord» and the cards on top of Om bord › Mannskap og drift (ui/10c-dock.js, ui/05b-work.js)
function crewAskOpen(){ return !!S.cevt || (S.crew || []).some(c => (c.err && !c.err.ok) || (c.laer && c.laer.ask)); }
function errandAnswer(id, yes){
  const c = crewById(id), E = c && c.err; if (!E || E.ok) return false;
  if (!yes){ errEv('no', E); delete c.err; msg(c.name, crewDialect(c, 'Greit, det får bli en annen gang.'), 'All right, another time then.'); return true; }
  E.ok = true; errEv('yes', E);
  if (E.k === 'off' && S.boat.status === 'port'){ errandDone(c); return true; }
  const pt = E.port && portById(E.port);
  msg(c.name, crewDialect(c, E.k === 'off' ? 'Takk! Da tar jeg fri når vi ligger til kai.' : 'Takk! Det er ' + (pt ? pt.name : 'kaia') + ' jeg tenker på.'), E.k === 'off' ? 'Thanks! I will take the day when we are at the quay.' : 'Thanks! It is ' + (pt ? pt.name : 'the quay') + ' I have in mind.');
  return true;
}
// done: the line in their story, a week of learning a little faster, and the day off when that was the errand
function errandDone(c){
  const E = c && c.err; if (!E) return; delete c.err; const L = crewLife(c), ln = errandLine(c), pt = E.port && portById(E.port);
  if (E.k === 'off') lifeOff(c, 1, 'Takk for fridagen. Jeg er tilbake i morgen.', 'Thanks for the day off. I am back tomorrow.', 'Fikk en fridag. ' + ln[0], 'Had a day off. ' + ln[1]);
  else { lifeStory(c, (E.k === 'home' ? 'Var innom hjemme i ' : 'Fikk gå i land i ') + (pt ? pt.name : '') + '. ' + ln[0], (E.k === 'home' ? 'Called in at home in ' : 'Went ashore at ') + (pt ? pt.name : '') + '. ' + ln[1]);
    msg(c.name, crewDialect(c, 'Tusen takk for at vi gikk innom. Det betydde mye.'), 'Thank you so much for calling in. It meant a lot.'); }
  L.errUp = S.t + ERRAND.week; errEv('done', E);
}
// learning a little faster for a week after an errand done (learnHour)
const errandLearn = c => (c.life && c.life.errUp > S.t) ? ERRAND.learn : 1;
// back to the exchange after the years with a boat of their own: a smaller share asked, and the story goes on
function alumniReturn(B){
  // (an apprentice stays a skipper on his own boat: never back)
  for (const a of (S.alumni || []).slice()){ if (a.laer || a.back > S.t || !a.c || B.pool.length >= 6) continue; S.alumni.splice(S.alumni.indexOf(a), 1);
    const c = crewDerive(Object.assign(a.c, {ask:lotR(lotMigrate(a.c).ask - LOTT.step), morale:62, fatigue:0, known:[true, true], grudge:{}, earn:[], off:false, until:S.t + 5 * 1440})); c.share = c.ask; if (c.cpen) delete c.cpen;
    delete c.opp; delete c.avt; delete c.hiredT; c.noProve = true;   // a new agreement when signing on again, without probation (Ø11.9; a game choice in the spirit of § 3-2 (3))
    if (c.life){ c.life.notice = null; c.life.goal = 'ro'; c.life.saved = Math.round(c.life.target * 0.3); c.life.day = -1; lifeStory(c, 'Solgte «' + a.boat + '» og søker hyre igjen.', 'Sold the «' + a.boat + '» and looks for a berth again.'); }
    B.pool.push(c); }
}

// ===== the apprentice (Oppdrag 2, punkt 8; steg 45b, 12.11.2026; docs/planer/oppdrag-2.md, 5.6 in docs/systemer/folk-om-bord.md) =====
// Not a mentor for the beginner but an apprentice for the one who has climbed: from ten years at sea (fsOf, 09e-fartstid.js) a young one
// (18–22) may stand in the crew exchange wanting to learn from you, one at a time for the company. He works as a hand on the apprentice's
// share of the agreement (§ 24.4: 40 % his first year, apprLot; Jonas' plan of 30.10.2026 said «lott som en mann», the rules from the
// agreement came after and go first), and stays an apprentice while he learns (crewDerive). After something that happened aboard (fished
// in a running stream, set nets or lines, came in before a gale) he asks you why, at most once a day, with you aboard; the three answers
// on his card under Crew are his knowledge: the right one by the game's own rules lifts the skill that belongs to it by LAER.up[0], the
// others by LAER.up[1], never the catch. What he has got right he does not ask again. After the apprenticeship (LAER.days on the shared
// clock and LAER.minQ answers) he gives notice by the law (crewNotice 'laer', Ø11.9), goes ashore to a boat of his own (lifeDepart), a
// named skipper among S.alumni with the apprentice's mark who fishes near his home and hails you, and you get «Læremester» (ACHL 'laer').
// No line in Kystposten this round: no news kind fits without a migration (docs/planer/oppdrag-2.md). All numbers are start values.
//   fs: years at sea; p: the chance a day; stay: days in the exchange; days: the apprenticeship; maxDays: he goes then also with fewer
//   than minQ answers (the player seldom aboard, or nothing he could ask about); gap: minutes between questions; life: an
//   unanswered question runs out; cur: a stream of half a knot (curAt); tide: the tide rising or falling 0.25 m an hour, 70 % of the stream
//   biteF and targetF (03-simulation.js, 03f-fiske.js) take as full; gale: liten kuling, Bft 6 (10.8 m/s); fcH: the forecast's hours ahead
const LAER = {fs:10, p:0.25, stay:5, age:[18, 22], days:90, maxDays:180, minQ:2, gap:1440, life:1440, up:[0.3, 0.1], cur:0.5 * 1852 / 3600, tide:0.25, gale:10.8, fcH:12};
// the questions, each with the answer that is right by the game's own rules first (the card shows them in an order of their own):
//   strom: the cod bite best at slack water (biteF, after Reubens et al.), the halibut too (targetF); the stream carries food to the edges
//   garn, line: the fish on a net or a line that stands over a day loses its freshness, and the price with it (finishHaul in 10-gear.js:
//     3 points an hour after 24 h; Råfisklaget's quality grades follow freshness); a long soak wears the nets more (netWear, over 48 h)
//   kuling: in before the sea builds; the fish do not go deep in a blow (gearVertF: the cod, haddock and saithe stand higher in wind)
const LAER_Q = {
  strom:{q:['Strømmen drar godt nå. Hvorfor blir vi liggende her og fiske?', 'The stream is running hard now. Why do we stay and fish here?'], w:['hvorfor vi fisker i strømmen', 'why we fish in the stream'],
    a:[['Strømmen fører maten forbi, og fisken står og venter på den. Når strømmen stilner, biter torsken best, og da vil vi være her.', 'The stream carries the food past, and the fish wait for it. When the stream slackens the cod bite best, and we want to be here then.'],
      ['Strømmen holder agnet i bevegelse, så fisken ser det bedre.', 'The stream keeps the bait moving, so the fish see it better.'],
      ['Strømmen har ingenting å si. Fisken biter like godt hele døgnet.', 'The stream does not matter. The fish bite just as well all day.']]},
  garn:{q:['Hvorfor skal garnet ikke stå lenger enn et døgn?', 'Why should the nets not stand longer than a day?'], w:['hvorfor garnet ikke skal stå for lenge', 'why the nets should not stand too long'],
    a:[['Fisken dør i garnet og blir dårligere for hver time. Står det over et døgn, går kvaliteten og prisen ned.', 'The fish die in the net and get worse by the hour. Left over a day, the quality and the price go down.'],
      ['Garnet slites mer jo lenger det står.', 'The net wears more the longer it stands.'],
      ['Fisken går ut av garnet igjen om natta.', 'The fish get out of the net again at night.']]},
  line:{q:['Hvorfor trekker vi lina samme dag som vi setter den?', 'Why do we haul the line the same day we set it?'], w:['hvorfor lina skal trekkes i tide', 'why the line is hauled in time'],
    a:[['Agnet er spist av krokene etter noen timer, og fisken som henger, blir dårligere jo lenger lina står.', 'The bait is eaten off the hooks in a few hours, and the fish that hangs gets worse the longer the line stands.'],
      ['Lina synker ned i bunnen om natta.', 'The line sinks into the bottom at night.'],
      ['Fisken biter bare om morgenen.', 'The fish only bite in the morning.']]},
  kuling:{q:['Det er jo fint vær nå. Hvorfor gikk vi inn?', 'The weather is fine now. Why did we come in?'], w:['hvorfor vi går inn før kulingen', 'why we go in before the gale'],
    a:[['Varselet sier kuling. Sjøen bygger seg fort opp, og det er bedre å ligge trygt til kai enn å bli tatt av den ute.', 'The forecast says a gale. The sea builds up fast, and it is better to lie safe at the quay than be caught out in it.'],
      ['For å spare diesel til været blir bedre.', 'To save diesel until the weather gets better.'],
      ['Fisken går ned på dypet i dårlig vær, så det er ingen vits å være ute.', 'The fish go deep in bad weather, so there is no point being out.']]}};
const laerEv = (k, q, ok) => { if (typeof cloudEv === 'function') cloudEv('crew_laer', Object.assign({k}, q ? {q} : {}, ok != null ? {ok:ok ? 1 : 0} : {})); };
// an apprentice in his time aboard (signed on, not yet gone)
const laerOn = c => !!(c && c.laer && c.laer.t0 != null && !c.laer.done);
// the company has one: in the exchange, or aboard any of its boats
function laerTaken(B){
  if (((B && B.pool) || []).some(c => c.laer)) return true; if ((S.crew || []).some(c => c.laer && !c.laer.done)) return true;
  for (const v of S.fleet || []) if (v.id !== S.cur && (v.crew || []).some(c => c.laer && !c.laer.done)) return true; return false;
}
// a young one from the places round your home harbour (crewHome): little experience, no years at sea, the apprentice's share
function laerMake(){
  const c = genCrew(), r = Math.random;
  c.age = LAER.age[0] + Math.floor(r() * (LAER.age[1] - LAER.age[0] + 1)); c.yrs = 0; c.bi = false; c.biDays = null;
  const peak = 1 - Math.abs(c.age - 34) / 45, rn = () => r() - 0.5;   // (strength and stamina for his own age, as genCrew draws them)
  Object.assign(c.attr, {erf:1, sjo:r15(1 + r() * 0.8), styrke:r15(2 + 3 * peak + rn() * 1.5), uth:r15(1.8 + 2.6 * peak + rn() * 1.6)}); Object.assign(c.gear, {juksa:r15(1.5 + r() * 0.8), line:1, garn:1, teiner:1, sloy:r15(1 + r() * 0.8), is:r15(1 + r() * 0.8), sort:1});
  c.traits = c.traits.filter(t => t !== 'grinebiter'); if (!c.traits.length) c.traits = ['laerevillig'];
  c.ask = c.share = LOTT.appr[0]; c.laer = {t0:null, q:[], n:0}; c.until = S.t + LAER.stay * 1440;
  return crewDerive(c);
}
// once a morning (borsTick): from ten years at sea, now and then, when the company has none
function laerBors(B){
  if (!B || S.tut || fsOf(fsState().p).y < LAER.fs || laerTaken(B) || Math.random() >= LAER.p) return null;
  const c = laerMake(); if (B.pool.length >= 6) B.pool.splice(B.pool.indexOf(B.pool.slice().sort((x, y) => x.until - y.until)[0]), 1);
  B.pool.push(c);
  msg('Mannskapsbørsen', c.name + ' (' + c.age + ') fra ' + c.home + ' vil gå i lære hos deg. Se Mannskapsbørsen.', c.name + ' (' + c.age + ') from ' + c.home + ' wants to learn from you. See the crew exchange.');
  return c;
}
// signed on (the hire on the card, 14-act.js): the apprenticeship starts, and his dream is a boat of his own
function laerSign(c){
  if (!c || !c.laer || c.laer.t0 != null) return; c.laer.t0 = S.t; const L = crewLife(c); L.goal = 'egenbat'; if (L.fam === 'kids') L.fam = 'single';
  lifeStory(c, 'Gikk i lære om bord i «' + (S.boatName || 'båten') + '».', 'Started an apprenticeship aboard the «' + (S.boatName || 'boat') + '».');
  laerEv('sign');
}
// the skill an answer lifts: the stream the gear she fishes with (the jig when no gear is rigged), nets and lines their own, the gale seamanship
function laerSkill(k){ if (k === 'kuling') return ['attr', 'sjo']; if (k === 'garn' || k === 'line') return ['gear', k]; return stationSkill('haling') || ['gear', 'juksa']; }
// a running stream where she lies: the tide turning fast (as biteF reads it), or the current of the sounds and the coast
function laerStream(p, H){
  try { if (Math.abs(tideH(H + 0.5, p) - tideH(H - 0.5, p)) >= LAER.tide) return true; } catch (e){}
  try { if (typeof curBoat === 'function' && curBoat(S.boat, H).m >= LAER.cur) return true; } catch (e){}   // (the boat's own, cached for the hour)
  return false;
}
// a gale (liten kuling or more) in the forecast for the next hours, and fair weather now
function laerGale(p, H){ if (windAt(H, p) >= LAER.gale) return false; for (let k = 1; k <= LAER.fcH; k++) if (fcWind(H + k, H, p) >= LAER.gale) return true; return false; }
// what happened aboard this hour that he could ask about, and does not know yet (prev: where the boat was the hour before)
function laerSaw(c, H, prev){
  const b = S.boat, E = c.laer, out = [];
  for (const s of typeof mySets === 'function' ? mySets() : []) if ((s.kind === 'garn' || s.kind === 'line') && s.tSet > S.t - 60) out.push(s.kind);
  if (b.status === 'fishing' && laerStream(b.pos, H)) out.push('strom');
  if (b.status === 'port' && prev && prev.indexOf('port') !== 0 && laerGale(b.pos, H)) out.push('kuling');
  return out.find(k => !E.q.some(x => x[0] === k && x[1])) || null;
}
function laerAsk(c, k){
  const E = c.laer, o = [0, 1, 2]; for (let i = 2; i > 0; i--){ const j = Math.floor(crewRand() * (i + 1)) % (i + 1); const x = o[i]; o[i] = o[j]; o[j] = x; }
  E.ask = {k, t0:S.t, o, sk:laerSkill(k)}; E.qT = S.t; const Q = LAER_Q[k];
  const kq = crewAsk(c.id, 'laer', ['Svar på kortet under Mannskap.', 'Answer on the card under Crew.']); msg(c.name, crewDialect(c, Q.q[0]) + kq.no, Q.q[1] + kq.en, kq.x);
  laerEv('ask', k);
}
// the answer on his card (i: the place on the card): true when right, false when not, null when there was no question
function laerAnswer(id, i){
  const c = crewById(id), E = c && c.laer, A = E && E.ask; if (!A || !(i >= 0 && i < 3)) return null;
  const right = A.o[i] === 0, o = c[A.sk[0]]; o[A.sk[1]] = Math.min(5, (o[A.sk[1]] || 1) + LAER.up[right ? 0 : 1]); crewDerive(c);
  E.q.push([A.k, right, S.t]); while (E.q.length > 20) E.q.shift(); E.n = (E.n || 0) + 1; delete E.ask;
  const w = LAER_Q[A.k].w;
  if (right){ msg(c.name, crewDialect(c, 'Det gir mening. Det skal jeg huske.'), 'That makes sense. I will remember that.'); lifeStory(c, 'Lærte ' + w[0] + '.', 'Learnt ' + w[1] + '.'); }
  else msg(c.name, crewDialect(c, 'Jaså. Det får jeg tenke litt på.'), 'I see. I will have to think about that.');
  laerEv('ans', A.k, right); return right;
}
// once an hour (crewTick, for each vessel): the end of his time, a question running out, or a new one after what happened
function laerHour(H){
  const b = S.boat; if (!b) return;
  for (const c of (S.crew || []).slice()){ if (!laerOn(c)) continue;
    const E = c.laer, prev = E.st; E.st = b.status === 'port' ? 'port:' + b.port : b.status;
    // the apprenticeship is over: notice by the law, ashore at the first harbour after it (crewOppTick, lifeDepart)
    if (!c.opp && S.t - E.t0 >= LAER.days * 1440 && ((E.n || 0) >= LAER.minQ || S.t - E.t0 >= LAER.maxDays * 1440)){ if (E.ask) delete E.ask; const o = crewNotice(c, 'laer'); if (o) crewLife(c).notice = o.end; continue; }
    if (E.ask){ if (S.t - E.ask.t0 >= LAER.life || c.off || c.opp || c.mobOff){ laerEv('lapse', E.ask.k); delete E.ask; } continue; }
    if (S.tut || (typeof FS_AWAY !== 'undefined' && FS_AWAY) || (typeof lagOf === 'function' && lagOf()) || !meAboard() || c.off || c.opp || c.fly || c.mobOff) continue;
    if (E.qT != null && S.t - E.qT < LAER.gap) continue;
    const k = laerSaw(c, H, prev); if (k) laerAsk(c, k);
  }
}
// gone to his own boat (lifeDepart): the badge, a word from the exchange, and the event
function laerDone(c, boat, hp){
  if (typeof achAdd === 'function'){ achAdd('laer'); if (typeof achCheck === 'function') achCheck(); }
  msg('Mannskap', c.name + ' gikk i lære hos deg og fører nå sin egen båt, «' + boat + '», fra ' + (hp ? hp.name : c.home) + '. Du er læremester.', c.name + ' learnt the trade with you and now skippers a boat of their own, the «' + boat + '», out of ' + (hp ? hp.name : c.home) + '. You are a master of the trade.');
  laerEv('done');
}
// ---- The breaking sea and the slamming (Ø9 F7; Jonas 13.11.2026: «Bare varsel og skrekk»): the most seasoned hand aboard calls it, at
// once (not held back by crewSay's quarter of an hour), and when it has hit, all aboard get a fright by how she took it: on the bow little,
// abeam the most, from astern nearly as much (their mood, c.morale, which comes back over the hours as crewTick eases it towards its
// target). Less for one with more seamanship, more for one who is seasick. Nothing is damaged and nothing lost. With nobody aboard but you,
// the warning is in the log. kind: 'warn' and 'hit' with the side (03b-sea.js brottSide), 'slam' (16c-hull.js slamMinute).
const BRT_SAY = {
  warn:{forut:[['Brottsjø forut! Hold baugen opp!', 'Breaking sea ahead! Keep her head up!']],
    babord:[['Brottsjø om babord! Snu baugen mot den!', 'Breaking sea on the port side! Turn her head into it!']],
    styrbord:[['Brottsjø om styrbord! Snu baugen mot den!', 'Breaking sea on the starboard side! Turn her head into it!']],
    akter:[['Brottsjø akterfra! Snu henne opp mot sjøen!', 'Breaking sea astern! Bring her head round to the sea!']]},
  hit:{forut:[['Den tok vi på baugen. Godt styrt.', 'We took that one on the bow. Well steered.']],
    babord:[['Den tok oss tvers! E alle hel?', 'That one took us abeam! Everyone all right?']],
    styrbord:[['Den tok oss tvers! E alle hel?', 'That one took us abeam! Everyone all right?']],
    akter:[['Den kom inn over hekken! Hold dokk fast!', 'That one came in over the stern! Hold on!']]},
  slam:[['Hun slår hardt i sjøen. Ta av litt fart, skipper.', 'She is slamming hard. Ease her off a bit, skipper.'], ['Det smell i baugen for hver bølge. Vi må ned i fart.', 'The bow bangs on every sea. We need to slow down.']]
};
const FRIGHT = {brott:12, side:{forut:0.3, babord:1, styrbord:1, akter:0.8}, slam:2.5, slamFloor:50};
function crewBrott(kind, side){
  const L = kind === 'slam' ? BRT_SAY.slam : (BRT_SAY[kind] || {})[side]; if (!L) return null;
  // (log puts the vessel's name first itself in a fleet, under VTAG; the kontroll 13.11.2026 found it twice. All aboard get the fright,
  // the watch below in the bunks too; one awake calls it, or one woken when all are asleep)
  const all = crewAboard(null, true), awake = crewAboard(), on = all, l = L[((S.t % L.length) + L.length) % L.length];
  if (all.length){
    const who = (awake.length ? awake : all).slice().sort((a, c) => ((c.attr || {}).sjo || 0) - ((a.attr || {}).sjo || 0))[0], nm = who.name.split(' ')[0], no = crewDialect(who, l[0]);
    log(nm + ': «' + no + '»', nm + ': «' + l[1] + '»', 'nav'); S.sayT = S.t;
    (who.said = who.said || []).push({t:S.t, no, en:l[1]}); if (who.said.length > 5) who.said.shift();
    if (hooks.onSay && meAboard()) hooks.onSay(who, no, l[1]);
  } else log(l[0], l[1], 'nav');
  const f = kind === 'hit' ? FRIGHT.brott * (FRIGHT.side[side] || 1) : kind === 'slam' ? FRIGHT.slam : 0;
  // (the slams' small fright never takes anyone under FRIGHT.slamFloor: a long run on the autopilot with nobody easing her off must not
  // end in notices; the breaking sea is rare enough to be felt in full)
  if (f > 0) for (const c of on){
    const df = f * (c.traits.includes('sjosyk') ? 1.3 : 1) * (1.2 - 0.12 * ((c.attr || {}).sjo || 0));
    c.morale = kind === 'slam' ? (c.morale > FRIGHT.slamFloor ? Math.max(FRIGHT.slamFloor, c.morale - df) : c.morale) : clamp(c.morale - df, 0, 100);
    if (kind === 'hit' && side !== 'forut') lifeStory(c, 'Tok en brottsjø ' + (side === 'akter' ? 'akterfra' : 'tvers') + ' om bord på «' + (S.boatName || 'Havbris') + '».', 'Took a breaking sea ' + (side === 'akter' ? 'from astern' : 'abeam') + ' aboard the «' + (S.boatName || 'Havbris') + '».');
  }
  return f;
}
