// ================= crew: people with skills, habits and moods =================
// Candidates follow the 2025 fisher register: age groups, 6 % women, 11 % with fishing as a side occupation. Troms has only
// 963 full-time fishers, so hands are scarce, scarcest in the skrei season when every boat wants crew.
const CREW_M = ['Ole Martin', 'Stian', 'Tor Arne', 'Mats', 'Eirik', 'Sondre', 'Håkon', 'Vegard', 'Kjell', 'Rune', 'Geir', 'Arild', 'Svein Erik', 'Jørgen', 'Andreas', 'Kristian', 'Tommy', 'Roger', 'Frode', 'Bjørnar', 'Ronny', 'Jan Erik', 'Terje', 'Odd Inge', 'Magnus', 'Henrik', 'Sindre', 'Espen', 'Trond', 'Leif'];
const CREW_F = ['Kari', 'Ingrid', 'Siri', 'Hanne', 'Marit', 'Tone', 'Line', 'Silje', 'Ida', 'Hege', 'Marte', 'Randi'];
const CREW_SN = ['Hansen', 'Johansen', 'Olsen', 'Pedersen', 'Karlsen', 'Nilsen', 'Jakobsen', 'Andreassen', 'Berg', 'Eriksen', 'Mikalsen', 'Pettersen', 'Nordvik', 'Hamnvik', 'Strand', 'Isaksen', 'Bakke', 'Mathisen'];
const CREW_HOME = [['Husøy', 'husoy'], ['Gryllefjord', 'gryllefjord'], ['Senjahopen', 'senjahopen'], ['Botnhamn', 'botnhamn'], ['Finnsnes', 'finnsnes'], ['Torsken', 'torsken'], ['Skaland', null], ['Mefjordvær', null], ['Silsand', null], ['Sørreisa', null], ['Tromsø', null], ['Harstad', null], ['Andenes', null]];
// where a new hand is from: the places round your home harbour, anywhere on the coast (Senja's list where the game began). Round it: the
// plants within CREW_HOME_KM, or the three nearest where they lie further apart (before 12.11.2026 the eight nearest, which off Bergen
// reached Bokn and Stad, 170 km off; found in steg 45b's stikkprøve)
const CREW_HOME_KM = 60;
function crewHome(){
  const hp = portById(S.home || HOME0), f = portById('finnsnes'), n8 = hp && typeof plantsNear === 'function' ? plantsNear(hp.p, 8) : [], nIn = n8.filter(q => q.d <= CREW_HOME_KM), near = nIn.length >= 3 ? nIn : n8.slice(0, 3);
  if (hp && f && dist(hp.p, f.p) > 60 && near.length){ const x = near[Math.floor(Math.random() * near.length)].pt; return [x.name, x.id]; }
  return CREW_HOME[Math.floor(Math.random() * CREW_HOME.length)];
}
const ATTR = [['erf', 'Erfaring', 'Experience'], ['styrke', 'Styrke', 'Strength'], ['uth', 'Utholdenhet', 'Stamina'], ['tek', 'Teknisk', 'Technical'], ['kokk', 'Kokk', 'Cook'], ['sjo', 'Sjømannskap', 'Seamanship']];
const GEARS = [['juksa', 'Juksa', 'Jig'], ['line', 'Line', 'Longline'], ['garn', 'Garn', 'Nets'], ['teiner', 'Teiner', 'Pots']];
const TRAITS = {
  arbeidsjern:{no:'Arbeidsjern', en:'Workhorse', w:1.2, d:{no:'Jobber hardt og lenge, men blir irritert på folk som tar det med ro.', en:'Works hard and long, but gets annoyed by those who take it easy.'}},
  kranglefant:{no:'Kranglefant', en:'Quarrelsome', w:0.9, d:{no:'Sterk og dyktig, men lager lett splid om bord.', en:'Strong and able, but easily causes friction aboard.'}},
  spokefugl:{no:'Spøkefugl', en:'Joker', w:1, d:{no:'Holder humøret oppe og demper krangler.', en:'Keeps spirits up and calms quarrels.'}},
  grinebiter:{no:'Grinebiter', en:'Grump', w:0.9, d:{no:'Pålitelig og slutter sjelden, men sur, og trekker stemningen ned.', en:'Reliable and rarely quits, but sour, and drags the mood down.'}},
  perfeksjonist:{no:'Perfeksjonist', en:'Perfectionist', w:0.8, d:{no:'Behandler fisken perfekt, men jobber litt saktere.', en:'Handles the fish perfectly, but works a little slower.'}},
  lokalkjent:{no:'Lokalkjent', en:'Local knowledge', w:1, d:{no:'Kjenner feltene rundt hjemstedet og får mer fisk der.', en:'Knows the grounds around home and catches more there.'}},
  sjosyk:{no:'Sjøsyk', en:'Seasick', w:0.7, d:{no:'Blir dårlig i grov sjø og gjør lite da.', en:'Gets sick in rough seas and does little then.'}},
  olglad:{no:'Ølglad', en:'Likes a pint', w:0.9, d:{no:'Trives på puben, men morgenen etter går det tregt.', en:'Loves the pub, but the morning after is slow.'}},
  laerevillig:{no:'Lærevillig', en:'Eager learner', w:1, d:{no:'Blir fort flinkere med fartstid.', en:'Improves quickly with time at sea.'}},
  rastlos:{no:'Rastløs', en:'Restless', w:0.8, d:{no:'Mister fort motet når det går dårlig, og slutter lettere.', en:'Loses heart quickly when things go badly, and quits more easily.'}},
  makelig:{no:'Makelig', en:'Easy-going', w:0.9, d:{no:'Rolig og grei, men tar det med ro på dekk.', en:'Calm and pleasant, but takes it easy on deck.'}},
  omsorgsfull:{no:'Omsorgsfull', en:'Caring', w:0.8, d:{no:'Passer på de andre og skaper god stemning.', en:'Looks after the others and builds a good atmosphere.'}},
  stolt:{no:'Stolt', en:'Proud', w:0.8, d:{no:'Dyktig, men tåler dårlig å bli overkjørt.', en:'Able, but does not take being overruled well.'}}
};
function pickW(pairs){ let r = Math.random() * pairs.reduce((a, q) => a + q[1], 0); for (const q of pairs){ r -= q[1]; if (r <= 0) return q[0]; } return pairs[0][0]; }
function crewAge(){ const b = pickW([[0, 4.3], [1, 19.4], [2, 19.5], [3, 16.7], [4, 20.1], [5, 16.1], [6, 3.9]]), lo = [16, 20, 30, 40, 50, 60, 70][b], hi = [19, 29, 39, 49, 59, 69, 74][b]; return lo + Math.floor(Math.random() * (hi - lo + 1)); }
const r15 = x => clamp(Math.round(x * 2) / 2, 1, 5);
function skreiSeason(H){ const m = gDate(H).getUTCMonth(); return m <= 3; }
// (an apprentice who came to learn from you, c.laer in 14-crewlife.js, stays one until the apprenticeship is over: the share of § 24.4;
// one who has become a hand by his experience goes over to a hand's whole share, since § 24.4 is the apprentice's only)
function crewDerive(c){ const lvl = c.laer && !c.laer.done ? 0 : c.attr.erf >= 4 ? 2 : c.attr.erf >= 2.5 ? 1 : 0; if (lvl > 0 && c.lv === 'lærling' && c.share != null && c.share < LOTT.hand) c.share = c.ask = LOTT.hand; c.lv = ['lærling', 'erfaren', 'dreven'][lvl]; c.lvEn = ['apprentice', 'experienced', 'seasoned'][lvl]; c.skill = clamp(0.6 + 0.1 * c.attr.erf + 0.04 * c.attr.sjo, 0.7, 1.3); return c; }
function genCrew(){
  const f = Math.random() < 0.06, age = crewAge(), yrs = Math.max(0, Math.round((age - 16) * (0.25 + Math.random() * 0.75))), home = crewHome();
  const ex = 1 + 4 * (1 - Math.exp(-yrs / 9)), peak = 1 - Math.abs(age - 34) / 45, rnd = () => Math.random() - 0.5;
  const attr = {erf:r15(ex + rnd()), styrke:r15(2 + 3 * peak + rnd() * 1.5), uth:r15(1.8 + 2.6 * peak + rnd() * 1.6), tek:r15(1 + Math.random() * 3.2 + (Math.random() < 0.15 ? 1.2 : 0)), kokk:r15(1 + Math.random() * 3 + (Math.random() < 0.12 ? 1.5 : 0)), sjo:r15(ex * 0.8 + Math.random())};
  const gear = {juksa:r15(1.5 + ex * 0.7 * Math.random() + 0.5), line:r15(1 + (yrs > 10 ? ex * 0.7 : ex * 0.3) * Math.random() + 0.3), garn:r15(1 + ex * 0.6 * Math.random()), teiner:r15(1 + ex * 0.5 * Math.random()), ...deckSkills(ex)};
  const tw = () => Object.entries(TRAITS).map(([k, T]) => [k, T.w * (k === 'laerevillig' && age < 30 ? 2 : k === 'grinebiter' && age > 50 ? 1.8 : 1)]);
  const traits = [pickW(tw())]; if (Math.random() < 0.55){ let t2 = traits[0]; for (let i = 0; i < 8 && t2 === traits[0]; i++) t2 = pickW(tw()); if (t2 !== traits[0]) traits.push(t2); }
  if (traits.includes('kranglefant')) attr.styrke = Math.min(5, attr.styrke + 1);
  const bi = Math.random() < 0.108, nm = (f ? CREW_F : CREW_M)[Math.floor(Math.random() * (f ? CREW_F : CREW_M).length)] + ' ' + CREW_SN[Math.floor(Math.random() * CREW_SN.length)];
  // what they ask, in shares (lott, Økonomi 2): an apprentice the agreement's 40, 60 or 75 % of a share by his years (§ 24.4), a hand a whole
  // share, a tenth more for a workhorse or when every boat wants hands in the skrei season
  const ask = attr.erf < 2.5 ? LOTT.appr[Math.min(LOTT.appr.length - 1, Math.floor(yrs))] : lotR(LOTT.hand + (traits.includes('arbeidsjern') ? 0.1 : 0) + (skreiSeason(S.t / 60) ? 0.1 : 0));
  return crewDerive({id:'k' + Math.random().toString(36).slice(2, 9), name:nm, sex:f ? 'f' : 'm', age, home:home[0], homePort:home[1], yrs, attr, gear, traits, known:[true, traits.length < 2], bi, biDays:bi ? [0, 0, 0, 0, 1, 1, 1] : null, ask, share:ask, morale:62, fatigue:10, seaH:0, grudge:{}, earn:[], hiredT:S.t});
}
// the deck skills: gutting, icing and crab sorting grow with the years on deck
function deckSkills(ex){ return {sloy:r15(1.2 + ex * 0.6 * Math.random() + 0.3), is:r15(1.3 + ex * 0.5 * Math.random()), sort:r15(1 + ex * 0.4 * Math.random())}; }
// crew from before this system get skills that match their level; crew from before the deck skills get those
// (the orders, Mannskapsstyring S2, core/13-work.js: a set job or an order not known is taken away, so the person is on Auto; none is added)
function crewUpgrade(c){ lotMigrate(c); if (c.post != null && !POST_ST.includes(c.post)) delete c.post; if (c.ord != null && !(c.ord && c.ord.k === 'hvil')) delete c.ord; if (c.attr){ if (c.gear && c.gear.sloy == null) Object.assign(c.gear, deckSkills(c.attr.erf)); return c; } const g = genCrew(), e = c.lv === 'dreven' ? 4.5 : c.lv === 'erfaren' ? 3 : 1.5; return crewDerive(Object.assign(g, {id:c.id, name:c.name, sex:c.sex || (CREW_F.includes(String(c.name).split(' ')[0]) ? 'f' : 'm'), age:c.age || g.age, share:c.share, ask:c.share, bi:false, biDays:null, known:[true, true], attr:Object.assign(g.attr, {erf:e, sjo:r15(e * 0.9)})})); }
// ---- the share system of the coastal fleet (Økonomi 2, Ø2, 27.10.2026; docs/planer/okonomi/02-design.md) ----
// After «Fiskerioverenskomst og oppgjørsavtaler mellom Mannskapsseksjonen og Båteierseksjonen i Norges Fiskarlag», in force from
// 1.1.2025 (the copy Jonas found, 27.10.2026). The gross catch less the expenses of § 8 B (the levies; fuel, ice, bait, harbour dues,
// baiting, the jig's gear; for nets, lines and pots the gear lost: the oppgjørsavtaler §§ 1, 3, 19) is the shared catch (delingsfangst);
// VAT stays outside (§ 8 E). The crew's percentage of it is in the oppgjørsavtaler, by the fishery, the vessel's length in feet and the
// men aboard (the jig's by the jigging machines in use, § 18); everyone aboard counts, you too, an apprentice as half a man (§ 24.3). The
// tables also weigh the hold in m³; here the length alone is used. A man whose number is not in the table takes the nearest row
// (the oppgjørsavtaler, introduction). The crew's part is split in shares: a hand 1, an apprentice 40 %, 60 % and 75 % of a share in his
// first, second and third year (§ 24.4); you aboard have one share, which stays in the cash box with the boat's part (no private economy,
// Jonas 27.10.2026). The skipper while you are ashore has an extra share paid by the company (§ 22 a: 1/6 of a share at 10-15 m,
// 1/3 at 15-24 m, 1/2 from 24 m; the game gives 1/6 under 10 m too), and a mate on a round-the-clock plan the mate's wage (§ 22 a:
// 408 kr a day under 24 m, 500 from 24 m, the company's). The day wage for everyone (hyre, E3 04.10.2026) is gone: the share is the rule.
// A table row is [from men, to men, first column, the percentages ...].
const OPPG = {
  // § 18 juksa og dorgefiske: by the jigging machines in use, the feet
  juksa:{ref:'§ 18', by:'mask', b:[30, 35, 40, 50, 60, 70, 80, 90, 100, Infinity], r:[
    [0, 0, 0, 74.5, 70.5, 68.5, 66.5, 65.5, 64.5, 63.5, 62.5, 61.5, 60.5], [1, 1, 0, 72.5, 68.5, 66.5, 64.5, 63.5, 62.5, 61.5, 60.5, 59.5, 58.5],
    [2, 2, 0, 70.5, 66.5, 64.5, 62.5, 61.5, 60.5, 59.5, 58.5, 57.5, 56.5], [3, 3, 0, 69.5, 65.5, 63.5, 61.5, 60.5, 59.5, 58.5, 57.5, 56.5, 55.5],
    [4, 4, 0, 68.5, 64.5, 62.5, 60.5, 59.5, 58.5, 57.5, 56.5, 55.5, 54.5], [5, 5, 0, 67.5, 63.5, 60.5, 59.5, 58.5, 57.5, 56.5, 55.5, 54.5, 53.5],
    [6, 6, 1, 62.5, 58.5, 57.5, 56.5, 55.5, 54.5, 53.5, 52.5, 51.5], [7, 7, 1, 61.5, 56.5, 55.5, 54.5, 53.5, 52.5, 51.5, 50.5, 49.5],
    [8, 8, 2, 54.5, 53.5, 52.5, 51.5, 50.5, 49.5, 48.5, 47.5], [9, 9, 2, 52.5, 51.5, 50.5, 49.5, 48.5, 47.5, 46.5, 45.5], [10, 10, 2, 50.5, 49.5, 48.5, 47.5, 46.5, 45.5, 44.5, 43.5]]},
  // § 1 garnfiske etter bunnfisk samt teinefiske etter krabbe (+3 % for the crab pots, § 1 c)
  garn:{ref:'§ 1', b:[30, 35, 40, 45, 50, 55, 60, 65, 75, 90, 110, 120, 135, 150, Infinity], r:[
    [2, 2, 0, 59.5, 55, 50, 47.5, 45.5, 43.5, 41.5, 40.5, 39.5], [3, 3, 0, 60.5, 56, 51, 48.5, 46.5, 44.5, 42.5, 41.5, 40.5, 37.5],
    [4, 4, 2, 52, 49.5, 47.5, 45.5, 43.5, 42.5, 41.5, 38.5, 37.5], [5, 5, 3, 51.5, 49.5, 46.5, 44.5, 43.5, 42.5, 39.5, 38.5, 37.5],
    [6, 6, 3, 52.5, 50.5, 48.5, 46.5, 45.5, 43.5, 40.5, 39.5, 38.5, 37.5, 36.5, 35.5], [7, 7, 5, 50.5, 48.5, 47.5, 45.5, 41.5, 40.5, 39.5, 38.5, 37.5, 36.5],
    [8, 8, 8, 47.5, 42.5, 41.5, 40.5, 39.5, 38.3, 37.5], [9, 9, 9, 43.5, 42.5, 41.5, 40.5, 39.5, 38.5], [10, 10, 10, 43.5, 42.5, 41.5, 40.5, 39.5],
    [11, 11, 10, 44.5, 43.5, 42.5, 41.5, 40.5], [12, 12, 10, 45.5, 44.5, 43.5, 42.5, 41.5], [13, 13, 10, 46.5, 45.5, 44.5, 43.5, 42.5],
    [14, 15, 10, 47.5, 46.5, 45.5, 44.5, 43.5], [16, 17, 10, 48.5, 47.5, 46.5, 45.5, 44.5], [18, 19, 10, 49.5, 48.5, 47.5, 46.5, 45.5], [20, 21, 10, 50.5, 49.5, 48.5, 47.5, 46.5]]},
  // § 3 linefiske med haling, egnet i land
  line:{ref:'§ 3', b:[35, 40, 45, 50, 55, 60, 65, 70, 75, 80, Infinity], r:[
    [2, 2, 0, 60, 58, 56.5, 53.5, 52.5, 50.5, 48.5, 46.5], [3, 3, 0, 61, 59, 57.5, 54.5, 53.5, 51.5, 49.5, 47.5, 46.5],
    [4, 4, 1, 60, 58.5, 55.5, 54.5, 52.5, 50.5, 48.5, 47.5, 45.5, 44.5], [5, 5, 2, 60.5, 57.5, 55.5, 53.5, 51.5, 49.5, 48.5, 46.5, 45.5],
    [6, 6, 2, 61.5, 58.5, 56.5, 54.5, 52.5, 50.5, 49.5, 47.5, 46.5], [7, 7, 4, 57.5, 55.5, 53.5, 51.5, 50.5, 48.5, 47.5], [8, 8, 8, 51.5, 49.5, 48.5]]},
  // § 6 konvensjonell havfiskeflåte over 28 meter, autoline, garn og snurrevad: by the length in metres
  hav:{ref:'§ 6', m:true, b:[28, 35, 39, 44, 49, 54, 59, 62, Infinity], r:[
    [4, 4, 0, 41.5], [5, 5, 0, 42.5, 41.5], [6, 6, 0, 43.5, 42.5, 41.5, 40.5, 39.5], [7, 7, 0, 44.5, 43.5, 42.5, 41.5, 40.5], [8, 8, 0, 45.5, 44.5, 43.5, 42.5, 41.5],
    [9, 9, 0, 46.5, 45.5, 44.5, 43.5, 42.5], [10, 10, 0, 47.5, 46.5, 45.5, 44.5, 43.5], [11, 11, 0, 48.5, 47.5, 46.5, 45.5, 44.5], [12, 12, 0, 49.5, 48.5, 47.5, 46.5, 45.5],
    [13, 13, 0, 50.5, 49.5, 48.5, 47.5, 46.5, 45, 44, 43, 42], [14, 15, 0, 51.5, 50.5, 49.5, 48.5, 47.5, 46, 45, 44, 43], [16, 17, 0, 52.5, 51.5, 50.5, 49.5, 48.5, 47, 46, 45, 44],
    [18, 19, 0, 53.5, 52.5, 51.5, 50.5, 49.5, 48, 47, 46, 45], [20, 21, 0, 54.5, 53.5, 52.5, 51.5, 50.5, 49, 48, 47, 46], [22, 99, 0, 55.5, 54.5, 53.5, 52.5, 51.5, 50, 49, 48, 47]]},
  // § 20 snøkrabbe: 35 %
  snokrabbe:{ref:'§ 20', flat:35}
};
const LOTT = {oldPct:0.25, appr:[0.4, 0.6, 0.75], hand:1, step:0.1, min:0.5, max:1.5, half:0.5, ft:3.2808, crabAdd:3, hav:28,
  skip:[[10, 1 / 6], [15, 1 / 6], [24, 1 / 3], [Infinity, 1 / 2]], mate:[[24, 408], [Infinity, 500]]};
const lotR = v => clamp(Math.round(v * 20) / 20, LOTT.min, LOTT.max);
const lotS = v => fmt(v, Math.round(v * 100) % 10 ? 2 : Math.round(v * 10) % 10 ? 1 : 0) + (S.lang === 'no' ? ' lott' : (Math.abs(v - 1) < 1e-9 ? ' share' : ' shares'));
// an apprentice (by his experience) is paid by his years at sea (§ 24.4); everyone else by his share
const isAppr = c => c.lv === 'lærling';
const apprLot = c => LOTT.appr[Math.min(LOTT.appr.length - 1, Math.max(0, Math.floor(c.yrs || 0)))];
const lotOf = c => isAppr(c) ? apprLot(c) : c.share;
// a crew member from before the shares: a percentage of the catch (0.07-0.20) becomes the nearest quarter share (15 % was a hand's whole
// share), and one on a day wage goes over to a share. (Under LOTT.oldPct only: before 12.11.2026 the line was 0.45, which took an
// apprentice's 0.4 of a share for a percentage and made it 1.5 shares every hour, crewUpgrade; found in steg 45b)
function lotMigrate(c){
  if (!c) return c;
  const q4 = v => lotR(Math.round(v / 0.15 * 4) / 4);
  if (c.share != null && c.share < LOTT.oldPct) c.share = q4(c.share);
  if (c.ask != null && c.ask < LOTT.oldPct) c.ask = q4(c.ask);
  if (c.share == null) c.share = c.ask != null ? c.ask : LOTT.hand;
  if (c.pay === 'hyre'){ delete c.pay; delete c.hyre; if (typeof log === 'function') log(c.name + ' går over fra hyre til lott: ' + lotS(c.share) + '.', c.name + ' moves from a wage to a share: ' + lotS(c.share) + '.'); }
  return c;
}
// the table's percentage for n men (a half for an apprentice: the mean of the rows on either side, § 24.3) at length len (m)
function oppgPct(T, n, len){
  if (T.flat != null) return T.flat;
  const x = T.m ? len : len * LOTT.ft; let col = T.b.findIndex(b => x < b); if (col < 0) col = T.b.length - 1;
  const at = (row, c0) => row[2] <= c0 && c0 < row[2] + row.length - 3 ? row[3 + c0 - row[2]] : null;
  const one = k => { // the row for k men, else the nearest row this column has (and the nearest column when the length has none)
    for (let d = 0; d < T.b.length; d++) for (const c0 of [col - d, col + d]){ if (c0 < 0 || c0 >= T.b.length) continue;
      const R = T.r.map(r => ({r, v:at(r, c0), dn:k < r[0] ? r[0] - k : k > r[1] ? k - r[1] : 0})).filter(q => q.v != null).sort((a, b) => a.dn - b.dn);
      if (R.length) return R[0].v; }
    return 50; };
  const lo = Math.floor(n), hi = Math.ceil(n); return lo === hi ? one(lo) : (one(lo) + one(hi)) / 2;
}
// the fishery the trip is settled by: the gear used last on it (§ 8 A: «det siste fisket det har deltatt i»), else the jig.
// (the Danish seine: from 28 m § 6 has her with the lines and the nets; under it her own table is not found, and the nets' is used, assumed)
// (the trawl: with them till her own settlement is built, steg 32b)
function lottFishery(b = S.boat){ const G = b.tripGear || {}, ks = Object.keys(G).sort((x, y) => (G[y] || 0) - (G[x] || 0)), g = ks[0] === 'snurrevad' || ks[0] === 'tral' ? 'garn' : ks[0] || 'juksa', len = BOAT.len || 0;
  if (g === 'teine') return len >= LOTT.hav ? 'snokrabbe' : 'teine'; if ((g === 'line' || g === 'garn') && len >= LOTT.hav) return 'hav'; return OPPG[g] ? g : 'juksa'; }
// the crew's percentage of the shared catch: the fishery's table, by the men aboard (or the jigging machines), the length
function lottM(n, len, fishery = 'juksa'){
  if (n <= 0) return 0;
  if (fishery === 'juksa') return oppgPct(OPPG.juksa, Math.min(10, (S.equip && S.equip.jukse) || 0), len) / 100;
  if (fishery === 'teine') return (oppgPct(OPPG.garn, Math.max(2, n), len) + LOTT.crabAdd) / 100;
  return oppgPct(OPPG[fishery] || OPPG.garn, Math.max(2, n), len) / 100;
}
const skipExtra = len => LOTT.skip.find(x => len < x[0])[1];
const mateWage = len => LOTT.mate.find(x => len < x[0])[1];
// the trip's common costs (§ 8 B), counted where they come: the litres burnt (fuelUse), the ice on the fish (deckMinute), the bait set
// (startSet), the baiting at the shed (egnOrder), the harbour dues (havnMinute), the jig's gear bought (careBuy, shopBuy) and the gear lost
// (gearHour); priced at the tank's average price, the plant's ice price and what was paid. A new trip starts at each landing.
function tripOf(b = S.boat){ return b.trip || (b.trip = {t0:S.t, fuelL:0, iceKg:0, baitKr:0}); }
function tripAdd(b, k, kr0){ if (!b || !(kr0 > 0)) return; const T = tripOf(b); T[k] = (T[k] || 0) + kr0; }
function tripCost(b = S.boat){ const T = tripOf(b), fuelKr = Math.round(T.fuelL * (b.fuelKrL || fuelPrice())), iceKr = Math.round(T.iceKg * PRICE.ice), baitKr = Math.round((T.baitKr || 0) + (T.egnKr || 0)),
  havnKr = Math.round(T.havnKr || 0), gearKr = Math.round((T.jigKr || 0) + (T.lostKr || 0));
  return {fuelL:T.fuelL, fuelKr, iceKg:T.iceKg, iceKr, baitKr, havnKr, gearKr, sum:fuelKr + iceKr + baitKr + havnKr + gearKr}; }
// ---- the trip's line on the landing note and in the deck log (Ø8b S2, V2 A and V4 A in docs/planer/spillbarhet-fangst.md, Jonas
// 06.11.2026): how the trip went and why, from the sums fish() and finishHaul keep in the trip (T.j for the jig, T.g for the hauls).
// Only what the model reckons is said, and of the steps only those that took or gave at least TRIPL.min of the fish.
// min: the least share of the fish a step must take to be named, strong (strongCold for the cold, which takes at most half) for the
// stronger words; tight and thin: what the fish stood to against a fair hour for the rig (HEATG.fair.jig), past which the line says
// there was plenty of fish or little; good and poor: the hauls against usual ones. Starting values
const TRIPL = {min:0.1, minM:15, strong:0.4, strongCold:0.2, tight:3, thin:0.4, good:1.4, poor:0.6};
// the sums made into shares: the jig's kilos an hour, what the fish stood to an hour (p0, before the fishing down, the weather, the cold
// and the wear), a fair hour for the rig (HEATG.fair.jig per hand jig's effort), and each step's share of p0 (they add up to
// 1 − pJ/p0, the whole loss); the luck as what it gave on top of what was left. The hauls: kilos against fair hauls for the soak
function tripSum(T){
  if (!T || T.tut) return null;
  const J = T.j, G = T.g, W = {};
  if (J && J.m >= TRIPL.minM && J.p0 > 0){
    const h = J.m / 60, kg = Math.max(0, J.kg - (J.top || 0)), P = J.p0;
    W.j = {h, kg, kgph:kg / h, pot:P / h, fair:HEATG.fair.jig * J.fe / J.m, mk:J.mk || 0, kv:!!J.kv, hs:J.hs / J.m, w:J.w / J.m,
      sh:{stock:(P - J.pS) / P, sea:(J.pS - J.pW) / P, cold:(J.pW - J.pC) / P, pilk:(J.pC - J.pJ) / P}, pen:1 - J.pJ / P, luck:J.pJ > 0 ? J.pL / J.pJ - 1 : 0};
  }
  if (G && G.n > 0 && G.fair > 0) W.g = {n:G.n, kg:G.kg, fair:G.fair, stock:G.r0 > 0 ? Math.max(0, 1 - G.rL / G.r0) : 0, luck:G.rL > 0 ? G.r / G.rL - 1 : 0, kinds:Object.keys(G.k || {})};
  return W.j || W.g ? W : null;
}
// the line itself, [Norwegian, English], as a fisherman on the quay would put it (Jonas 09.11.2026: «aldri nevne hvor mye man potensielt
// sett kan få på plassen», «hvordan vær eller andre forhold påvirket fisket, men ikke med konkrete tall», «fiskere er som regel simple
// folk»): the kilos an hour are the only number; then at most two of the things that took the most, in plain words, stronger words for
// a bigger share, and whether the fish stood dense or thin. «Turen ga 36 kg i timen med håndjuksa. Det sto godt med fisk, men sjøen var
// for grov til å fiske skikkelig, og kulda gjorde fingrene stive.»
function tripWhy(W){
  if (!W) return null;
  const kgS = (v, no) => v >= 1 ? String(Math.round(v)) : (no ? 'under 1' : 'less than 1');
  const cap = s => s.charAt(0).toUpperCase() + s.slice(1);
  const no = [], en = [];
  // [share, Norwegian, English]: the words for each step, mild (from TRIPL.min) or strong (from TRIPL.strong)
  const SAY = {
    sea:(v, j) => { const wind = j.w > 8.5, hard = v >= TRIPL.strong;
      return hard ? (wind ? ['vinden og sjøen gjorde det for tungt å fiske skikkelig', 'the wind and the sea made it too hard to fish properly'] : ['sjøen var for grov til å fiske skikkelig', 'the sea was too rough to fish properly'])
        : (wind ? ['det blåste en del', 'it blew a fair bit'] : ['det var litt mye sjø', 'there was a bit too much sea']); },
    cold:v => v >= TRIPL.strongCold ? ['kulda gjorde fingrene stive', 'the cold made the fingers stiff'] : ['det var kaldt på fingrene', 'it was cold on the fingers'],
    stock:v => v >= TRIPL.strong ? ['feltet var hardt fisket den siste tida', 'the ground had been fished hard lately'] : ['feltet var litt nedfisket', 'the ground was a little fished down'],
    pilk:() => ['pilken og krokene var slitt', 'the pilk and hooks were worn']};
  let luck = false;
  if (W.j){ const j = W.j, rigNo = j.kv ? 'kveiteutstyr' : j.mk > 0 ? (j.mk > 1 ? 'juksamaskiner' : 'juksamaskin') : 'håndjuksa', rigEn = j.kv ? 'halibut gear' : j.mk > 0 ? (j.mk > 1 ? 'jigging machines' : 'a jigging machine') : 'a hand jig';
    no.push('Turen ga ' + kgS(j.kgph, true) + ' kg i timen med ' + rigNo + '.'); en.push('The trip gave ' + kgS(j.kgph, false) + ' kg an hour with ' + rigEn + '.');
    // plenty or little: what stood there after the fishing down; a line that says the ground was fished never says «plenty of fish» too
    const left = j.pot * (1 - (j.sh.stock || 0)), thin = j.fair > 0 && left <= TRIPL.thin * j.fair;
    const K = ['sea', 'cold', 'stock', 'pilk'].map(k => [j.sh[k], k]).filter(x => x[0] >= TRIPL.min).sort((a, b) => b[0] - a[0]).slice(0, thin ? 1 : 2);
    const tight = j.fair > 0 && left >= TRIPL.tight * j.fair && !K.some(x => x[1] === 'stock'), F = K.map(([v, k]) => SAY[k](v, j));
    const and = (L, i) => L.map(x => x[i]).join(i ? ', and ' : ', og ');
    if (tight && F.length){ no.push('Det sto godt med fisk, men ' + and(F, 0) + '.'); en.push('There was plenty of fish, but ' + and(F, 1) + '.'); }
    else if (thin && F.length){ no.push('Det var lite fisk å finne, og ' + F[0][0] + '.'); en.push('There was little fish to find, and ' + F[0][1] + '.'); }
    else if (tight){ no.push('Det sto godt med fisk.'); en.push('There was plenty of fish.'); }
    else if (thin){ no.push('Det var lite fisk å finne.'); en.push('There was little fish to find.'); }
    else if (F.length){ no.push(cap(and(F, 0)) + '.'); en.push(cap(and(F, 1)) + '.'); }
    else if (j.sh.sea < 0.05 && j.sh.cold < 0.05){ no.push('Fint vær og jevnt fiske.'); en.push('Fine weather and steady fishing.'); }
    else { no.push('Jevnt fiske.'); en.push('Steady fishing.'); }
    if (j.luck >= TRIPL.min) luck = true;
  }
  // the hauls against usual ones for the soak (HEATG.fair, as the catch mark's colour): better, about the same or poor, and why when the
  // ground was fished hard
  if (W.g){ const g = W.g, q = g.kg / g.fair, k = g.kinds.length === 1 ? g.kinds[0] : null;
    const who = {garn:['Garna', 'The nets'], line:['Lina', 'The line'], teine:['Teinene', 'The pots']}[k] || ['Redskapet', 'The gear'];
    if (q >= TRIPL.good){ no.push(who[0] + ' fisket bedre enn vanlig.'); en.push(who[1] + ' fished better than usual.'); }
    else if (q <= TRIPL.poor){ const hard = g.stock >= TRIPL.strong;
      no.push(who[0] + ' ga lite denne gangen' + (hard ? ': feltet var hardt fisket.' : '.')); en.push(who[1] + ' gave little this time' + (hard ? ': the ground had been fished hard.' : '.')); }
    else { no.push(who[0] + ' fisket omtrent som vanlig.'); en.push(who[1] + ' fished about as usual.'); }
    if (g.luck >= TRIPL.min) luck = true;
  }
  if (luck){ no.push('Haillen hjalp godt.'); en.push('The luck helped a good deal.'); }
  return [no.join(' '), en.join(' ')];
}

// ---- the trip's limits on an ocean vessel (H2b of docs/planer/havsteget-h2-autoline.md, 05.11.2026). The fuel, the bait, the hooks for
// the hook change (10b-gearcare.js autoFixHour) and the room in the hold each last so many days at the trip's pace so far (until half a
// day at sea has gone, and for the hold until a tonne is in, the vessel's own: her generators and a day of gear work, 5.5 t of product a
// day); the fuel keeps what she needs to steam to the nearest plant that takes her (straight line and a fifth, at her cruising speed).
// 6-7 weeks is usual for an autoliner (HI report 2024-11). Each is said once every 12 hours when it lasts under TRIPX.warn days more.
const TRIPX = {warn:2, every:720, gearL:1300, prodDay:5500, way:1.2};
function tripHome(b = S.boat){
  let best = null, bd = Infinity;
  for (const q of PORTS){ if (!(q.mottak || q.havOnly) || portGoWhy(q, b.type)) continue; const d = kmTrue(q.p, b.pos); if (d < bd){ bd = d; best = q; } }
  return best ? {pt:best, km:bd * TRIPX.way, days:bd * TRIPX.way / NM / Math.max(4, BOAT.vcruise || 8) / 24} : null;
}
function tripLeft(b = S.boat){
  const T = tripOf(b), d = (T.seaM || 0) / 1440, pg = S.pgear, home = b.status === 'port' ? null : tripHome(b);
  // (the fuel kept for the way in at the speed she goes it: the plan steams at full speed since 06.11.2026 («Full fart som standard»), which
  // takes twice the cruise's litres an hour on the snow crab vessel, 851 against 400; reckoned at the cruise she ran dry on the way in, H3c)
  const vh = S.plan && S.plan.ops && S.plan.speed ? Math.max(4, Math.min(S.plan.speed, BOAT.vmax || S.plan.speed)) : Math.max(4, BOAT.vcruise || 8);
  const fuelDay = d < 0.5 ? (BOAT.plantLph || 0) * 24 + TRIPX.gearL : T.fuelL / d, homeL = home ? home.km / NM / vh * (typeof fuelLph === 'function' ? fuelLph(vh, 8) : (BOAT.lph || 0)) : 0;
  const prod = holdLoad(), prodDay = d < 0.5 || prod < 1000 ? TRIPX.prodDay : prod / d, L = BOAT.autoHooks && pg ? autoL(pg) : null, R = {d, home};
  R.fuel = Math.max(0, b.fuel - homeL) / Math.max(1, fuelDay);
  R.homeL = homeL; R.burn = Math.max(1, fuelDay); R.nmL = (typeof fuelLph === 'function' ? fuelLph(vh, 8) : (BOAT.lph || 0)) / vh;   // (for a plan's own reckoning of the way in, 06g-plan2.js p2HavShort)
  if (L){ const lenker = BOAT.autoHooks / LINE_KINDS.auto.hooks; R.bait = baitKg(pg) / (lenker * LINE_KINDS.auto.baitKg); R.hooks = (pg.hooks || 0) / (BOAT.autoHooks * AUTOFIX.day); }
  R.hold = Math.max(0, capHold() - prod) / prodDay; if (lagOf()) R.prov = provOf(b) / Math.max(1, provMen());
  if (snoVessel()) snoTrip(R, b, d);   // (H3b: the bait for the pots, the room in the tanks on a live trip, 10e-krabbefabrikk.js)
  const inf = v => v == null ? Infinity : v;
  R.min = Math.min(R.fuel, R.hold, inf(R.bait), inf(R.hooks), inf(R.prov), inf(R.tank));
  return R;
}
const TRIPW = {prov:['Provianten', 'The provisions'], fuel:['Drivstoffet', 'The fuel'], bait:['Agnet', 'The bait'], hooks:['Krokene til krokbyttet', 'The hooks for the hook change'], hold:['Plassen i lasterommet', 'The room in the hold'], tank:['Plassen i tankene', 'The room in the tanks']};
// once an hour at sea on an ocean vessel: the days at sea, and a word when the trip is running out of something
function tripHour(){
  const b = S.boat; if (BOAT.cls !== 'hav' || b.status === 'port') return;
  const T = tripOf(b); T.seaM = (T.seaM || 0) + 60;
  const R = tripLeft(b), W = b.tripWarn || (b.tripWarn = {}), home = R.home ? R.home.pt.name : '', hd = R.home ? fmtC(R.home.days, 1) : '';
  for (const k of ['prov', 'fuel', 'bait', 'hooks', 'hold', 'tank']){ const v = R[k]; if (v == null || v >= TRIPX.warn || S.t - (W[k] || -1e9) < TRIPX.every) continue; W[k] = S.t;
    const days = v < 0.5 ? ['under et halvt døgn', 'under half a day'] : ['om lag ' + fmtC(v, 1) + ' døgn', 'about ' + fmtC(v, 1) + ' days'];
    const no = TRIPW[k][0] + ' rekker ' + days[0] + ' til' + (k === 'fuel' && home ? ', og så trengs resten for å gå til ' + home + ' (' + hd + ' døgn)' : '') + '.',
      en = TRIPW[k][1] + ' lasts ' + days[1] + ' more' + (k === 'fuel' && home ? ', and the rest is needed to steam to ' + home + ' (' + hd + ' days)' : '') + '.';
    log(no, en); msg(gL('Turen', 'The trip'), no + (k === 'hold' || k === 'prov' || k === 'tank' ? ' Det er tid for å gå til mottaket.' : home ? ' Nærmeste mottak som tar båten, er ' + home + '.' : ''), en + (k === 'hold' || k === 'prov' || k === 'tank' ? ' It is time to head for the plant.' : home ? ' The nearest plant that takes her is ' + home + '.' : '')); }
}
// ===== the ocean vessel's crew as anonymous teams (H2b of docs/planer/havsteget-h2-autoline.md, V3 A; Jonas 05.11.2026: the teams
// «Følger båten») =====
// VESSELS crew: the key people (skipper, mate, engineers, cook, bosun), the deck team and the factory team, and rot crews that take turns
// a trip each (the profitability survey 2024, table G 14: 30.1 men a vessel and 15.5 man-years, so two crews of 15 with you). The teams
// come with the vessel, a number and a skill (3 of 5 at the start, a tenth more each trip, up to 4.5); nobody is hired from the exchange
// for them. At sea the deck and factory teams go six and six: two watches, the first 00-06 and 12-18, the second 06-12 and 18-24, half
// of each team on each; the bosun works the first watch with them; the skipper and the mate have the bridge one watch each and take the
// helm when she is under way and you are not at it; the engineers keep the engine room and the cook the galley (a meal every six hours,
// 4 of 5), so none of them is on deck. The crew aboard changes at each landing (lagLanded). They are not in S.crew: no names, moods,
// quarrels or exchange (named key people with lives come in H7); the work (core/13-work.js workAssign) has them as people at the stations.
const LAG = {skill0:3, step:0.1, max:4.5, watch:6, cook:4};
const fmtC = (v, d = 0) => typeof fmt === 'function' ? fmt(v, d) : v.toFixed(d);   // (the UI's number format; plain in the unit tests)
const lagSpec = () => (VESSELS[S.boat && S.boat.type] || {}).crew || null;
function lagOf(){
  const V = lagSpec(); if (!V) return null;
  if (!S.lag || S.lag.type !== S.boat.type) S.lag = {type:S.boat.type, on:0, since:S.t, sh:Array.from({length:V.rot || 1}, (_, i) => ({i, skill:LAG.skill0, trips:0}))};
  return S.lag;
}
const lagN = () => { const V = lagSpec(); return V ? V.key.length + V.teams.reduce((a, t) => a + t.n, 0) : 0; };
const lagShName = i => String.fromCharCode(65 + i);   // skift A, B
const lagWatch = H => Math.floor(gDate(H).getUTCHours() / LAG.watch) % 2;   // 0: 00-06 and 12-18, 1: 06-12 and 18-24
// the people of the crew aboard (made once per crew, skill and language; not saved: the save keeps the number and the skill)
let LAGC = {k:'', P:[]};
function lagPeople(){
  const G = lagOf(); if (!G) return [];
  const V = lagSpec(), s = G.sh[G.on].skill, k = G.type + ':' + G.on + ':' + s.toFixed(2) + ':' + S.lang; if (LAGC.k === k) return LAGC.P;
  const no = S.lang === 'no', sh = lagShName(G.on), P = [], hi = Math.min(5, s + 0.5), lo = Math.max(1, s - 0.5);
  const mk = (id, role, w, nm, gear, hab, x) => P.push(Object.assign({id:'lag-' + sh + '-' + id, anon:true, role, w, name:nm, sex:'m', age:24 + hashStr(sh + id) % 34, traits:[], fatigue:15, morale:65,
    attr:{erf:s, styrke:s, uth:s, tek:s, kokk:2, sjo:s}, gear:Object.assign({juksa:s, line:s, garn:s, teiner:s, sloy:s, is:s, sort:s}, gear), hab:Object.assign({}, hab), said:[], known:[true, true], grudge:{}, earn:[]}, x || {}));
  // the bridge: the skipper the first watch and the mate the second (at the helm under way, mate:true for workAssign)
  if (V.key.includes('skipper')) mk('sk', 'bro', 0, no ? 'Skipperen' : 'The skipper', {}, {ror:600}, {mate:true});
  if (V.key.includes('styrmann')) mk('st', 'bro', 1, no ? 'Styrmannen' : 'The mate', {}, {ror:600}, {mate:true});
  if (V.key.includes('bas')) mk('bas', 'dekk', 0, no ? 'Basen' : 'The bosun', {line:hi, sloy:s, is:s}, {haling:400, sloy:300});
  for (const t of V.teams){ const dk = t.role === 'dekk';
    for (let i = 0; i < t.n; i++) mk(t.role + (i + 1), t.role, i % 2, (dk ? (no ? 'Dekk ' : 'Deck ') : (no ? 'Fabrikk ' : 'Factory ')) + (i + 1),
      dk ? {line:hi, sloy:lo, is:lo} : {line:lo, sloy:hi, is:hi}, dk ? {haling:900, blogg:600} : {sloy:900, is:800}); }
  LAGC = {k, P}; return P;
}
// those of the crew at the deck's stations this minute: the watch on (half of each team, the bosun with the first) and, when she is
// under way, the bridge's man of the watch; nobody at all while the vessel lies at a plant with her catch being landed by the plant's gang
function lagOnDeck(H, under){
  if (!lagOf()) return []; const w = lagWatch(H == null ? S.t / 60 : H);
  return lagPeople().filter(c => c.w === w && (c.role !== 'bro' || under));
}
// a meal from the vessel's cook when it is due (core/14-crewlife.js mealMinute): no word in the log, the crew eat in the mess
function lagMeal(){ const M = mealState(), q = provOf() > 0 ? LAG.cook : 1; M.hist.push(q); if (M.hist.length > 8) M.hist.shift(); M.due = S.t + MEAL.every; M.cook = null; M.last = {t:S.t, q, by:'lag'}; }
// the crew aboard has landed: it signs off with its share, a tenth more skill for the trip, and the other crew signs on. Hands from the
// exchange aboard an ocean vessel (hired on one before H2b) go ashore here with this landing's share paid: the teams are her crew now
function lagLanded(kr){
  const G = lagOf(); if (!G) return;
  if ((S.crew || []).length){ const nm = S.crew.map(c => c.name.split(' ')[0]); for (const c of S.crew.slice()){ crewSettle(c); if (typeof flyOut === 'function') flyOut(c); } S.crew = [];
    log(nm.join(', ') + ' har gått i land. Havbåten har sine egne lag.', nm.join(', ') + ' went ashore. The ocean vessel has her own teams.'); }
  if (G.sh.length < 2) return; const a = G.sh[G.on]; a.trips++; a.skill = Math.min(LAG.max, Math.round((a.skill + LAG.step) * 100) / 100);
  // (H3b) a vessel whose crews go so many weeks on (VESSELS crew rotD: the snow crab vessel's five weeks on and five off) keeps the crew
  // aboard until its time is out; the autoliner's change at each landing (H2b). A save from before has no sign-on time: it changes now
  const rd = lagSpec().rotD, on = G.since != null ? (S.t - G.since) / 1440 : Infinity;
  if (rd && on < rd){ log('Skift ' + lagShName(a.i) + ' blir om bord' + (kr > 0 ? ' og får ' + fmtC(kr, 0) + ' kr i lott' : '') + '. Det har vært om bord i ' + fmtC(on, 0) + ' av ' + rd + ' døgn.',
    'Crew ' + lagShName(a.i) + ' stays aboard' + (kr > 0 ? ' and gets NOK ' + fmtC(kr, 0) + ' in shares' : '') + '. It has been aboard for ' + fmtC(on, 0) + ' of ' + rd + ' days.'); return; }
  G.on = (G.on + 1) % G.sh.length; G.since = S.t; const b = G.sh[G.on];
  log('Skift ' + lagShName(a.i) + ' går i land' + (kr > 0 ? ' med ' + fmtC(kr, 0) + ' kr i lott' : '') + ', og skift ' + lagShName(b.i) + ' mønstrer på (' + lagN() + ' mann, ferdighet ' + fmtC(b.skill, 1) + ').',
    'Crew ' + lagShName(a.i) + ' signs off' + (kr > 0 ? ' with NOK ' + fmtC(kr, 0) + ' in shares' : '') + ', and crew ' + lagShName(b.i) + ' signs on (' + lagN() + ' men, skill ' + fmtC(b.skill, 1) + ').');
}
// ---- the provisions of an ocean vessel (H2b; Jonas 05.11.2026: «Fylles ved avgang»): the ship's chandler fills the stores aboard when she
// casts off, for PROV.days days for all a crew aboard and you (15 on the autoliner), at PROV.kr a man-day (the profitability survey 2024,
// table G 14: 1.05 MNOK a year for provisions, about 250 kr a man a day at sea), booked as the company's own cost. At sea those aboard
// eat a day's share a day; the stores are a limit of the trip (tripLeft), and with them empty the meals are dry bread
const PROV = {days:60, kr:250};
const provMen = () => lagN() + (meAboard() ? 1 : 0) + crewAboard().length;
// (H3b) the days a vessel stores for (VESSELS provDays: the snow crab vessel's trips are shorter, 30 days), else the autoliner's 60
const provDays = () => (typeof BOAT !== 'undefined' && BOAT && BOAT.provDays) || PROV.days;
const provCap = () => provDays() * (lagN() + 1);
function provOf(b = S.boat){ if (b.prov == null) b.prov = provCap(); return b.prov; }
function provFill(){
  const b = S.boat; if (!lagOf()) return 0; const cap = provCap(), add = Math.max(0, cap - provOf(b)); if (add < 1) return 0;
  const kr0 = Math.round(add * PROV.kr); book('proviant', -kr0, 'Proviant for turen', 'Provisions for the trip'); b.prov = cap;
  log('Skipshandelen har levert proviant om bord for ' + provDays() + ' døgn til ' + (lagN() + 1) + ' mann: ' + fmtC(kr0, 0) + ' kr.', 'The ship\'s chandler has delivered provisions for ' + provDays() + ' days for ' + (lagN() + 1) + ' men: NOK ' + fmtC(kr0, 0) + '.');
  return kr0;
}
function provMinute(){ const b = S.boat; if (!lagOf() || b.status === 'port') return; b.prov = Math.max(0, provOf(b) - provMen() / 1440); }
// a vessel with teams takes no one from the exchange (the teams are her crew)
function crewHireWhy(){ return lagSpec() ? [gL('Havbåten har sine egne lag, to skift som følger båten. Mannskapsbørsen er for kystbåtene.', 'The ocean vessel has her own teams, two crews that come with her. The crew exchange is for the coastal boats.')] : null; }
// who shares: the crew aboard (those asleep in their bunks too) or aboard when fish now in the hold was caught (c.trip); with you ashore
// the one who skippers (the skipper you named, else the most seasoned)
function lottParty(forCatch = false){
  // A berth filled at the quay earns no share of fish caught earlier. Old saves
  // without any participation markers still use the crew aboard.
  // You, aboard when she cast off (S.tripOwner), keep your share of the catch though you went ashore or to another boat before the sale.
  const known = forCatch && S.hold.length && (S.boat.trip?.caught || S.boat.trip?.settled || (S.crew || []).some(c => c.trip));
  const onIds = new Set(crewAboard(null, true).map(c => c.id)), me = meAboard() || !!(forCatch && S.hold.length && S.tripOwner), C = (S.crew || []).filter(c => c.trip || (!known && onIds.has(c.id))).map(lotMigrate), len = BOAT.len || 0;
  const sk = me ? null : (crewSkipper() && C.includes(crewSkipper()) ? crewSkipper() : C.slice().sort((a, b) => (b.attr ? b.attr.erf + b.attr.sjo : 0) - (a.attr ? a.attr.erf + a.attr.sjo : 0))[0]);
  const P = C.map(c => ({c, lots:lotOf(c), sk:sk === c, appr:isAppr(c)})), own = me ? LOTT.hand : 0, f = lottFishery();
  // the ocean vessel's crew aboard shares as one, a share a man; with you ashore their skipper has the skipper's extra (H2b)
  const G = lagOf(); if (G){ const sh = G.sh[G.on], m = lagN(); P.push({c:{id:'lag-' + lagShName(G.on), name:gL('Skift ', 'Crew ') + lagShName(G.on) + ' (' + m + gL(' mann)', ' men)'), lag:true}, lots:m, sk:!me && !sk, appr:false, lag:m}); }
  const n = P.reduce((a, p) => a + (p.lag ? p.lag : p.appr ? LOTT.half : 1), 0) + (me ? 1 : 0);
  return {P, n, own, tot:P.reduce((a, p) => a + p.lots, 0) + own, M:lottM(n, len, f), f, ref:(OPPG[f === 'teine' ? 'garn' : f] || {}).ref, skX:P.some(p => p.sk) ? skipExtra(len) : 0};
}
// the shares of a shared catch D: {M, n, tot, f, per:[{c, lots, kr, sk, x (the skipper's extra share, paid by the company)}], crew}
function lottSplit(D){
  const Q = lottParty(true), prev = S.hold.length && S.boat.trip?.settled;
  // A settlement closes the shares on the fish aboard. If fishing resumes,
  // weight the old and new splits by round weight, rounding only at payment.
  const fresh = prev ? Math.min(1, (prev.added || 0) / Math.max(holdTotal(), 0.001)) : 1;
  const value = Math.max(0, D), per = [];
  for (const p of Q.P){
    const old = prev && prev.left.find(x => x.id === p.c.id);
    if (!fresh && !old) continue;
    const rate = Q.tot > 0 ? Q.M * (p.lots + (p.sk ? Q.skX : 0)) / Q.tot : 0;
    const share = fresh * rate + (1 - fresh) * (old ? old.rate : 0);
    const {lots, sk, appr} = fresh ? p : old, x = fresh ? (sk ? Q.skX : 0) : old.x;
    // Preserve the original order of arithmetic on ordinary trips.
    const kr = prev ? Math.round(value * share) : Math.round((Q.tot > 0 ? value * Q.M / Q.tot : 0) * (lots + x));
    per.push({c:p.c, lots, sk, appr, kr, x, rate:share});
  }
  const {M,n,tot,own,f,ref,skX} = !fresh ? prev : Q;
  return {M,n,tot,own,f,ref,skX,D:Math.round(value),pot:Math.round(value * M),per,crew:per.reduce((a,p) => a+p.kr,0)};
}
// the mate's wage on a round-the-clock plan (§ 22 a), the company's, paid at midnight
function payMates(){ eachVessel(() => { const len = BOAT.len || 0; for (const c of S.crew || []) if (c.mate && !c.off){ const w = mateWage(len); book('mannskap', -w, 'Bestmannshyre, ' + c.name, 'Mate\'s wage, ' + c.name); if (typeof lifeEarn === 'function') lifeEarn(c, w); c.earn = (c.earn || []).filter(e => e[0] > S.t - 7 * 1440).concat([[S.t, w]]); } }); }
// what a share of this boat's ordinary week brings (the morale's yardstick): the week's catch value at the vessel's length (WEEKKR, an
// estimate in the game's money, to be calibrated against progweek), less a fifth for the levies and the common costs, the crew's part,
// split in the shares aboard; more in the skrei season, less outside it
const WEEKKR = [[5, 25000], [7, 40000], [9, 60000], [11, 90000], [15, 220000], [21, 450000], [28, 800000], [40, 2000000], [70, 5000000]];
function weekKr(len){ const T = WEEKKR; if (len <= T[0][0]) return T[0][1]; for (let i = 1; i < T.length; i++) if (len <= T[i][0]){ const [a, va] = T[i - 1], [b, vb] = T[i]; return va + (vb - va) * (len - a) / (b - a); } return T[T.length - 1][1]; }
function lotWeek(c, H = S.t / 60){ const Q = lottParty(), tot = Math.max(Q.tot, lotOf(c));
  return weekKr(BOAT.len || 6) * 0.8 * (skreiSeason(H) ? 1.25 : 0.85) * Q.M * (isAppr(c) ? lotOf(c) : c.ask) / tot; }
// (all: those off watch asleep in their bunks too, 06h-plan2-engine.js plan2WatchTick; they are crew and share the catch, but are not on deck)
// (a hand in the old form, as the quay's candidates are hired, is made whole in place once: made again at every call he came out
// different each time, aboard in one call and ashore in the next, until the hour's crewTick kept one)
// (and those resting in a bunk at sea, c.bunk, Mannskapsstyring S3: off the deck as the watch below is; bunkTick below)
function crewAboard(H, all){ if (H == null) H = S.t / 60; const wd = (gDate(H).getUTCDay() + 6) % 7, C = S.crew || []; for (let i = 0; i < C.length; i++) if (!C[i].attr) C[i] = crewUpgrade(C[i]); return C.filter(c => !c.off && (all || !(c.sleepW || c.bunk)) && (!c.bi || c.biDays[wd])); }
// a part-timer's days as words («fredag–søndag»), from biDays (Monday first)
const WDN = [['mandag', 'Monday'], ['tirsdag', 'Tuesday'], ['onsdag', 'Wednesday'], ['torsdag', 'Thursday'], ['fredag', 'Friday'], ['lørdag', 'Saturday'], ['søndag', 'Sunday']];
function biDaysTxt(c){ const d = (c.biDays || []).map((v, i) => v ? i : -1).filter(i => i >= 0), en = S.lang === 'en' ? 1 : 0; if (!d.length) return '';
  const run = d.every((v, i) => !i || v === d[i - 1] + 1); return run && d.length > 2 ? WDN[d[0]][en] + '–' + WDN[d[d.length - 1]][en] : d.map(i => WDN[i][en]).join(en ? ' and ' : ' og '); }
// who of the crew is ashore today because the job at sea is their second one (spilltest 3, F7): a sentence, or ''
function crewBiOff(H){ if (H == null) H = S.t / 60; const wd = (gDate(H).getUTCDay() + 6) % 7, off = (S.crew || []).filter(c => !c.off && c.bi && c.biDays && !c.biDays[wd]); if (!off.length) return '';
  return off.map(c => S.lang === 'en' ? ' ' + c.name + ' only comes along ' + biDaysTxt(c) + ' (a second job) and is ashore today.' : ' ' + c.name + ' er bare med ' + biDaysTxt(c) + ' (biyrke) og er på land i dag.').join(''); }
function crewEff(c, H, hs, g = 'juksa'){
  const A = c.attr, T = c.traits; let e = 0.55 + 0.08 * A.erf + 0.07 * (c.gear[g] || c.gear.juksa || 1) + 0.04 * A.styrke;
  if (T.includes('arbeidsjern')) e *= 1.12; if (T.includes('makelig')) e *= 0.9; if (T.includes('perfeksjonist')) e *= 0.95;
  if (T.includes('lokalkjent') && c.homePort && dist(portById(c.homePort).p, S.boat.pos) < 15) e *= 1.12;
  for (const f of crewDrive(c, H, hs)) e *= f[1];
  return e;
}
// ---- what lifts or drags a person's effort just now, besides what they can and who they are (Jonas 23.10.2026: «dette skal være dynamisk
// og vil variere alt etter energi, humør, miljø, sult, og andre faktorer»): [reason, factor about 1]. Fatigue and mood as before (the
// mood now in a smooth step, the same 0.85 at the bottom and a little over 1 at the top), a meal that is late, poor or good food, a heavy
// sea (the seaman minds it less), the seasick, the dark, how the crew pull together (crewTeam), a quarrel and the morning after the pub.
// The cold is not here: it already takes its share of the fishing and the hauling (coldPen), and crewEffort shows it beside these.
let DRIVE_SUN = {t:-1, dark:false};
function crewDrive(c, H, hs){
  const T = c.traits, b = S.boat, sea = b.status !== 'port', F = [];
  F.push(['tired', 1 - 0.5 * sstep(50, 100, c.fatigue)]);
  F.push([c.morale >= 62 ? 'glad' : 'sour', 0.85 + 0.2 * sstep(20, 85, c.morale)]);
  if (sea){
    const M = S.meal; if (M && M.due != null && S.t > M.due) F.push(['hungry', 1 - 0.08 * clamp((S.t - M.due) / 60, 0, 1)]);
    if (typeof foodScore === 'function'){ const q = foodScore(); if (Math.abs(q - 3) > 0.4) F.push([q > 3 ? 'food' : 'poorfood', 1 + (q - 3) * 0.02]); }
    const hw = hs * ((BOAT.fx && BOAT.fx.sea) || 1); if (hw > 1.5) F.push(['sea', 1 - Math.min(0.12, 0.05 * (hw - 1.5) * (1.2 - 0.12 * c.attr.sjo))]);
    if (T.includes('sjosyk') && hs > 1.2) F.push(['seasick', 0.75]);
    if (DRIVE_SUN.t !== S.t){ DRIVE_SUN.t = S.t; DRIVE_SUN.dark = sunAt(H, b.pos).el < -6; } if (DRIVE_SUN.dark) F.push(['dark', 0.98]);
  }
  const tv = crewTeam().v; if (Math.abs(tv - 50) > 5) F.push([tv > 50 ? 'team' : 'noteam', 0.96 + 0.08 * tv / 100]);
  if (c.cpen) F.push(['quarrel', 0.9]); if (c.cut && S.t < c.cut) F.push(['cut', 0.88]);
  if (T.includes('olglad') && S.pubE === pubEvening(H - 12) && gDate(H).getUTCHours() < 12) F.push(['hangover', 0.8]);
  return F;
}
// how a person is working, in words for the Mannskap page: a level and the strongest reason when it matters
const DRIVE_WHY = {tired:['sliten', 'tired'], glad:['i godt humør', 'in good spirits'], sour:['misfornøyd', 'unhappy'], hungry:['sulten', 'hungry'], food:['god mat i magen', 'good food inside'],
  poorfood:['dårlig mat', 'poor food'], sea:['grov sjø', 'a heavy sea'], seasick:['sjøsyk', 'seasick'], dark:['mørkt på dekk', 'dark on deck'], team:['godt lag om bord', 'a good team aboard'],
  noteam:['dårlig stemning om bord', 'a sour atmosphere aboard'], quarrel:['uvenner med noen', 'at odds with someone'], hangover:['tung i hodet etter puben', 'heavy-headed after the pub'], cut:['har skåret seg i hånda', 'has cut a hand'], cold:['kald på fingrene', 'cold fingers']};
// what helps against each thing that pulls the effort down (#801, Mannskapsstyring S3): said on the person's card under how they work
const DRIVE_TIP = {tired:['Sliten: hvile i køya, eller i land', 'Tired: rest in a bunk, or ashore'], tiredOpen:['Sliten: uthvilt først i land, for det er ingen køyer om bord', 'Tired: rested only ashore, with no bunks aboard'],
  sour:['Misfornøyd: lotten, fritid og god mat hjelper', 'Unhappy: the share, time off and good food help'], hungry:['Sulten: kokken trenger tid til maten', 'Hungry: the cook needs time for the meal'],
  poorfood:['Dårlig mat: en flinkere kokk gir bedre mat', 'Poor food: a better cook makes better food'], sea:['Grov sjø: det går lettere i le', 'Heavy sea: it goes easier in the lee'],
  seasick:['Sjøsyk: det går over i le eller i land', 'Seasick: it passes in the lee or ashore'], dark:['Mørkt på dekk: det går lettere når det lysner', 'Dark on deck: it goes easier when it gets light'],
  noteam:['Dårlig stemning: tid sammen på sjøen og god mat bygger laget', 'A sour atmosphere: time at sea together and good food build the team'], quarrel:['Uvenner: løs krangelen på Om bord', 'At odds: settle the quarrel under Aboard'],
  cut:['Skåret seg: det gror på noen timer', 'Cut a hand: it heals in a few hours'], hangover:['Tung i hodet: det går over utpå dagen', 'Heavy-headed: it passes later in the day'],
  cold:['Kald: varmedress hos utstyrsbutikken', 'Cold: a thermal suit from the gear shop'], coldDressed:['Kald: alle har klærne, så det er været; det går lettere i le og når det blir mildere', 'Cold: all have the clothes, so it is the weather; it goes easier in the lee and when it gets milder']};
// the two things that pull a person's effort down most (crewEffort's factors under 1, the strongest first), each with its advice
function crewDrag(c, H, hs){
  if (H == null) H = S.t / 60; if (hs == null) hs = hsWork(S.boat.pos, H);
  const F = crewDrive(c, H, hs); if (S.boat.status !== 'port'){ const cp = coldPen(H, hs); if (cp > 0.03) F.push(['cold', 1 - cp]); }
  const no = S.lang !== 'en';
  // (the cold with a thermal suit for everyone aboard, S.clothes as coldPen shares them out: the advice is not to buy one; the kontroll 09.12.2026)
  const dressed = () => { const n = Math.max(1, (meAboard() ? 1 : 0) + crewAboard(H).length), cl = S.clothes || {}; return (cl.varme || 0) >= n; };
  return F.filter(x => x[1] < 0.97 && DRIVE_TIP[x[0]]).sort((a, b) => a[1] - b[1]).slice(0, 2).map(([k, v]) => { const t = DRIVE_TIP[k === 'tired' && !bunks(S.boat) ? 'tiredOpen' : k === 'cold' && dressed() ? 'coldDressed' : k]; return {k, v, tip:t[no ? 0 : 1]}; });
}
const DRIVE_LVL = [[1.03, 'Står på', 'Going hard'], [0.95, 'Jevn innsats', 'Steady'], [0.85, 'Går litt tregt', 'A bit slow'], [0, 'Har lite å gi', 'Little left to give']];
function crewEffort(c, H, hs){
  if (H == null) H = S.t / 60; if (hs == null) hs = hsWork(S.boat.pos, H);
  const F = crewDrive(c, H, hs); if (S.boat.status !== 'port'){ const cp = coldPen(H, hs); if (cp > 0.03) F.push(['cold', 1 - cp]); }
  const f = F.reduce((a, x) => a * x[1], 1), L = DRIVE_LVL.find(x => f >= x[0]), no = S.lang === 'no';
  let why = null, wv = 0.03; for (const [k, v] of F){ const d = f >= 1 ? v - 1 : 1 - v; if (d > wv){ wv = d; why = k; } }
  return {f, lvl:DRIVE_LVL.indexOf(L), word:no ? L[1] : L[2], why, text:(no ? L[1] : L[2]) + (why ? ': ' + DRIVE_WHY[why][no ? 0 : 1] : '')};
}
// ---- samhold: how the crew aboard pull together (Jonas 23.10.2026: «Samhold ja, men det må gjøres intuitivt»), 0-100 per vessel (S.team,
// VKEYS), 50 among strangers. Once an hour it moves towards what the hour gives it: time at sea together (hard weather counts half again),
// people who get on (compat), the food, their spirits, and against it a quarrel, grudges and new faces (a newcomer takes it some of the way
// back to 50 and the shared time down by four tenths). It lifts their effort (crewDrive, ±4 %), their mood (crewTick), how ready they are
// to pitch in rather than rest (13-work.js restScore), and makes quarrels rarer. It stands still while nobody is aboard.
function crewTeam(){ return S.team || (S.team = {v:50, h:0, ids:'', nw:null, c:{}, why:null}); }
const TEAM_WHY = {pair:[['de kommer godt overens', 'they get on well'], ['{a} og {b} går hverandre på nervene', '{a} and {b} get on each other\'s nerves']],
  time:[['de har stått i det sammen en stund', 'they have been through it together for a while'], null], food:[['maten er god', 'the food is good'], ['maten er dårlig', 'the food is poor']],
  mood:[['humøret er godt', 'spirits are high'], ['flere er misfornøyde', 'several are unhappy']], quarrel:[null, ['krangelen henger i', 'the quarrel hangs over them']],
  grudge:[null, ['noen bærer nag', 'someone bears a grudge']], fresh:[null, ['det er nye folk om bord', 'there are new faces aboard']]};
function teamHour(H, on, hs, food){
  const T = crewTeam(); if (!on.length) return;
  const ids = on.map(c => c.id).sort().join(',');
  if (T.ids && ids !== T.ids){ const was = new Set(T.ids.split(',')), fresh = on.filter(c => !was.has(c.id)).length;
    if (fresh){ T.h *= 0.6; T.v += (50 - T.v) * Math.min(0.5, 0.25 * fresh); T.nw = S.t; } }
  T.ids = ids;
  const sea = S.boat.status !== 'port'; if (sea) T.h += hs > 1.5 ? 1.5 : 1;
  let pk = 0, n = 0, worst = null, wk = 1e9; for (let i = 0; i < on.length; i++) for (let j = i + 1; j < on.length; j++){ const k = compat(on[i], on[j]); pk += k; n++; if (k < wk){ wk = k; worst = [on[i], on[j]]; } }
  const mood = on.reduce((a, c) => a + c.morale, 0) / on.length, grudge = on.reduce((a, c) => a + Object.values(c.grudge || {}).reduce((x, v) => x + v, 0), 0);
  const ev = S.cevt && on.some(c => c.id === S.cevt.a || c.id === S.cevt.b);
  const C = {pair:n ? clamp(6 * pk / n, -12, 12) : 0, time:Math.min(14, T.h / 15), food:(food - 3) * 4, mood:clamp((mood - 60) * 0.25, -15, 10), quarrel:ev ? -14 : 0,
    grudge:-Math.min(12, grudge * 3), fresh:T.nw != null && S.t - T.nw < 3 * 1440 ? -5 : 0};
  const tg = clamp(50 + Object.values(C).reduce((a, v) => a + v, 0), 0, 100);
  T.v = clamp(T.v + (tg - T.v) * (sea ? 0.04 : 0.015), 0, 100); T.c = C; T.pair = worst && wk < 0 ? [worst[0].id, worst[1].id] : null;
  // the reason said with it: the strongest pull the way it is going (falling: what drags it down, even while it is still good), or, while
  // it holds, the way it stands
  const up = Math.abs(tg - T.v) >= 3 ? tg > T.v : T.v >= 50; let why = null, wv = 1; for (const k in C){ const v = up ? C[k] : -C[k]; if (v > wv && TEAM_WHY[k][up ? 0 : 1]){ wv = v; why = k; } } T.why = why; T.up = up;
}
// samhold in one line for the Mannskap page: how it stands and why
function teamLine(){
  const T = crewTeam(), no = S.lang === 'no', v = T.v, i = no ? 0 : 1;
  const w = v >= 70 ? ['Godt samhold', 'Pulling together well'] : v >= 55 ? ['Greit samhold', 'Getting along'] : v >= 40 ? ['Samholdet er så som så', 'So-so as a crew'] : ['Dårlig samhold', 'Not pulling together'];
  let r = T.why && TEAM_WHY[T.why][(T.up != null ? T.up : v >= 50) ? 0 : 1]; r = r ? r[i] : '';
  if (r && T.pair){ const a = crewById(T.pair[0]), b = crewById(T.pair[1]); r = a && b ? r.replace('{a}', a.name.split(' ')[0]).replace('{b}', b.name.split(' ')[0]) : ''; }
  if (r.includes('{a}')) r = '';
  return {v, text:w[i] + (r ? ': ' + r : ''), lvl:v >= 70 ? 0 : v >= 55 ? 1 : v >= 40 ? 2 : 3};
}
function teamEff(team, me = true, g = 'juksa'){ const H = S.t / 60, hs = hsWork(S.boat.pos, H), n = (me ? 1 : 0) + team.length; return n ? ((me ? fsSkF(g) : 0) + team.reduce((a, c) => a + crewEff(c, H, hs, g), 0)) / n : 1; }
// how two people get along: habits, home village, age, and old grudges
function compat(a, b){
  const A = a.traits, B = b.traits, both = t => A.includes(t) && B.includes(t), either = t => A.includes(t) || B.includes(t); let k = 0;
  if (a.home === b.home) k += 1; if (either('spokefugl')) k += 1; if (either('omsorgsfull')) k += 1; if (both('olglad')) k += 1;
  if (either('kranglefant')) k -= both('kranglefant') ? 3 : 2; if ((A.includes('arbeidsjern') && B.includes('makelig')) || (B.includes('arbeidsjern') && A.includes('makelig'))) k -= 2;
  if (either('stolt') && either('kranglefant')) k -= 1; if ((A.includes('grinebiter') && B.includes('spokefugl')) || (B.includes('grinebiter') && A.includes('spokefugl'))) k -= 1;
  if (Math.abs(a.age - b.age) > 30) k -= 1; k -= Math.round(((a.grudge || {})[b.id] || 0) + ((b.grudge || {})[a.id] || 0));
  return k;
}
const PAIR_TOPICS = {jobb:{no:'{a} mener {b} ikke tar sin del av jobben på dekk.', en:'{a} thinks {b} is not pulling their weight on deck.'}, sloying:{no:'{a} og {b} er uenige om hvem som skal sløye.', en:'{a} and {b} disagree about who should gut the fish.'},
  musikk:{no:'{a} og {b} krangler om musikken i styrehuset.', en:'{a} and {b} are arguing about the music in the wheelhouse.'}, kaffe:{no:'{a} er sur fordi {b} tok den siste kaffen igjen.', en:'{a} is sulking because {b} took the last coffee again.'},
  respekt:{no:'{a} føler at {b} snakker ned til seg.', en:'{a} feels {b} talks down to them.'}, vaer:{no:'{a} og {b} er uenige om det var lurt å gå ut i dette været.', en:'{a} and {b} disagree about going out in this weather.'}};
const BOSS_TOPICS = {lott:{no:'{a} mener lotten er for lav for jobben som gjøres.', en:'{a} thinks the share is too low for the work done.'},
  vaer:{no:'{a} liker ikke at dere går ut i så mye vær.', en:'{a} does not like you going out in this much weather.'}, kulde:{no:'{a} fryser og vil ha bedre klær om bord.', en:'{a} is freezing and wants better clothes aboard.'}, generelt:{no:'{a} er misfornøyd og sier klart fra om det.', en:'{a} is unhappy and says so plainly.'}};
function crewById(id){ return (S.crew || []).find(c => c.id === id); }
// What the hold is worth to the crew now: priced at this plant (or the nearest one) as sell() would, less the sales organisation's
// deductions (TREKK), on which the share is reckoned
function holdNet(){
  if (!S.hold.length) return 0; const H = S.t / 60, here = portById(S.boat.port), pt = here && here.mottak ? here : (plantsNear(S.boat.pos, 1)[0] || {}).pt; if (!pt) return 0;
  let v = 0; for (const x of S.hold){ const c = x.cls != null ? x.cls : SPECIES[x.sp].ref, g = grade(x.fresh);
    v += x.kg * ((SPECIES[x.sp] || {}).shell && (SPECIES[x.sp] || {}).live ? ((x.fresh || 0) < KC.dead ? 0 : clsPrice(pt, x.sp, c, H, false)) : g === 'V' ? 1 : clsPrice(pt, x.sp, c, H, x.hook) * GM[g]); }
  return v - trekkOf(v, BOAT.len || 0).sum;
}
// The settlement when someone leaves the boat (let go, or signing off): a crew member on a share who was aboard when fish now in the
// hold was caught gets the share of it at once, and one on a wage gets the day's wage for the part of the day worked (Adrian 13.10.2026:
// crew let go just before the landing were paid nothing for the trip)
function crewSettle(c){
  lotMigrate(c); let lott = 0;
  // the shared catch of the hold as it would be landed now: its value less the levies and the trip's common costs so far
  if (c.trip && S.hold.length){
    const L = lottSplit(holdNet() - tripCost().sum), p = L.per.find(x => x.c === c);
    if (p){
      lott = p.kr;
      // Boat-local, discarded with the trip on sale. Do not keep references to crew.
      const {M,n,tot,own,f,ref,skX} = L;
      const left = L.per.filter(x => x !== p).map(({c,lots,sk,appr,x,rate}) => ({id:c.id,lots,sk,appr,x,rate}));
      tripOf().settled = {M,n,tot,own,f,ref,skX,left,added:0};
    }
  }
  const sum = lott; delete c.trip; if (sum <= 0) return 0;
  book('mannskap', -sum, 'Oppgjør med ' + c.name, 'Settled with ' + c.name); c.earn = (c.earn || []).filter(e => e[0] > S.t - 7 * 1440).concat([[S.t, sum]]); if (typeof lifeEarn === 'function') lifeEarn(c, sum);
  log(c.name + ' fikk ' + kr(sum) + ' i lott for fangsten om bord.', c.name + ' was paid ' + kr(sum) + ' as the share of the catch aboard.');
  return sum;
}
function crewQuit(c, why, whyEn){ const i = S.crew.indexOf(c); if (i < 0) return; if (c.err && typeof errEv === 'function'){ errEv('lapse', c.err); delete c.err; }   // an errand left open (14-crewlife.js) ends with them
  crewSettle(c); flyOut(c); S.crew.splice(i, 1); for (const o of S.crew){ if (o.grudge) delete o.grudge[c.id]; }
  msg(c.name, why || 'Jeg mønstrer av her. Det er ikke noe for meg lenger.', whyEn || 'I am signing off here. It is not for me any more.'); log(c.name + ' har mønstret av.', c.name + ' has signed off.'); if (S.cevt && (S.cevt.a === c.id || S.cevt.b === c.id)) S.cevt = null; }
// ===== Ø11.9 the employment agreement (L7; docs/systemer/sjofart-og-lover.md 2.4 and kap. 10): skipsarbeidsloven, LOV-2013-06-21-102 =====
// § 3-1: a written agreement no later than when the work aboard starts; § 3-2: «Prøvetid på inntil seks måneder kan avtales skriftlig»;
// § 5-2: «Den gjensidige oppsigelsesfristen er én måned», «regnes fra dato til dato», three months for the skipper (skipsfører), at least
// two after five years and three after ten in the same employment, 14 days for one hired in writing on probation; § 5-5: notice on
// probation for «tilpasning til arbeidet, faglige dyktighet eller pålitelighet», given before the probation ends; § 5-6: never without
// «saklig begrunnet». Jonas 12.11.2026 (valg 40 A): the law's notice in real time on the shared clock. One who gives notice works it out
// aboard on the share as before and goes ashore at the first harbour after it; you may let someone go ashore at once in harbour, with
// the settlement for the catch aboard as before. No fines (V1 A), and a notice that runs out with the game closed costs nothing more than
// that settlement, which was owed anyway (prinsipp 4), and, in a harbour on Svalbard, the ticket home (flyOut), as for anyone who leaves there.
const AVT = {proveM:6, monthM:1, skipperM:3, y5M:2, y10M:3, proveD:14, stay:45};
// t (game minutes) plus n calendar months, date to date: the 31st into a month of 30 days is its last day
function avtAddMonths(t, n){ const d = gDate(t / 60), y = d.getUTCFullYear(), m = d.getUTCMonth() + n, last = new Date(Date.UTC(y, m + 1, 0)).getUTCDate();
  return (Date.UTC(y, m, Math.min(d.getUTCDate(), last), d.getUTCHours(), d.getUTCMinutes()) - EPOCH) / 60000; }
const avtDay = t => { const d = gDate(t / 60); return d.getUTCDate() + '.' + (d.getUTCMonth() + 1) + '.' + d.getUTCFullYear(); };
// the agreement, written when the person signs on (an old save's crew get one from the day they were hired): the day, the boat, the
// share agreed and the end of the probation. One who comes back to the company after a boat of their own has no new probation (a game
// choice in the spirit of § 3-2 (3), which bars a new probation for one who goes on in the same position; in their favour)
function crewAvt(c){
  if (!c) return null; if (c.avt) return c.avt;
  const t0 = c.hiredT != null ? c.hiredT : S.t;
  c.avt = {t0, boat:S.boatName || '', share:c.share, prove:c.noProve ? t0 : avtAddMonths(t0, AVT.proveM)}; delete c.noProve;
  return c.avt;
}
// the position in the agreement, from what the person does aboard: skipper (skipsfører, c.sk), mate (c.mate), apprentice, or deckhand
function crewPos(c){ return c.sk ? ['Skipper', 'Skipper'] : c.mate ? ['Styrmann', 'Mate'] : isAppr(c) ? ['Lærling', 'Apprentice'] : ['Fisker', 'Deckhand']; }
const crewOnProve = (c, t = S.t) => t < crewAvt(c).prove;
// the notice that applies to a notice given at t (§ 5-2): [the end, the length as words]
function crewFrist(c, t = S.t){
  const A = crewAvt(c); if (crewOnProve(c, t)) return [t + AVT.proveD * 1440, ['14 dager', '14 days']];
  const yrs = (t - A.t0) / (365.25 * 1440), m = Math.max(c.sk ? AVT.skipperM : AVT.monthM, yrs >= 10 ? AVT.y10M : yrs >= 5 ? AVT.y5M : 0);
  return [avtAddMonths(t, m), m === 1 ? ['én måned', 'one month'] : [m + ' måneder', m + ' months']];
}
// the person gives notice (gr: 'egenbat' a boat of their own, 'trivsel' unhappy too long, 'krangel' a quarrel nobody sorted out):
// c.opp = {t, end, gr}; they stay aboard on the share until the end, then go ashore at the first harbour (crewOppTick)
const OPP_SAY = {
  egenbat:['Jeg har spart nok til egen båt nå. Jeg sier opp, og går i land {d}. Takk for tiden om bord.', 'I have saved enough for a boat of my own now. I give notice, and go ashore {d}. Thank you for the time aboard.'],
  trivsel:['Jeg har ikke trivdes på lenge. Jeg sier opp, og går i land {d}.', 'I have not been happy for a long time. I give notice, and go ashore {d}.'],
  krangel:['Når ingen tar tak i dette, sier jeg opp. Jeg går i land {d}.', 'When nobody deals with this, I give notice. I go ashore {d}.'],
  // the apprentice whose time is up (14-crewlife.js laerHour): a used boat of his own, bought with a loan from the bank
  laer:['Læretida er over, og banken har sagt ja til lån på en brukt sjark. Jeg sier opp og går i land {d}. Takk for alt du har lært meg.', 'The apprenticeship is over, and the bank has said yes to a loan for a used sjark. I give notice and go ashore {d}. Thank you for all you have taught me.']};
function crewNotice(c, gr){
  if (!c || c.opp) return null; const [end, len] = crewFrist(c), s = OPP_SAY[gr] || OPP_SAY.trivsel, d = avtDay(end);
  c.opp = {t:S.t, end, gr};
  msg(c.name, (typeof crewDialect === 'function' ? crewDialect(c, s[0].replace('{d}', d)) : s[0].replace('{d}', d)) + ' (Oppsigelsesfristen er ' + len[0] + '.)', s[1].replace('{d}', d) + ' (The notice is ' + len[1] + '.)');
  if (typeof lifeStory === 'function') lifeStory(c, (gr === 'egenbat' || gr === 'laer' ? 'Sa opp for å kjøpe egen båt, med ' : 'Sa opp med ') + len[0] + 's frist.', (gr === 'egenbat' || gr === 'laer' ? 'Gave notice to buy a boat of their own, ' : 'Gave notice, ') + len[1] + '.');
  return c.opp;
}
// the notice is up and the boat lies in a harbour: ashore, with the settlement for the catch aboard (crewSettle) and nothing else; at sea
// they wait for the next harbour, also with the game closed. True when the person left
function crewOppTick(c){
  const o = c.opp; if (!o || S.t < o.end || !S.boat || S.boat.status !== 'port') return false;
  if (crewOwnBoat(c) && typeof lifeDepart === 'function') lifeDepart(c);
  else crewQuit(c, 'Fristen er ute, og jeg går i land her. Takk for nå.', 'The notice is up, and I go ashore here. Thank you for now.');
  return !S.crew.includes(c);
}
// ask one who gave notice to stay: by agreement (§ 5-2 (6)) when their mood has come back (AVT.stay); one who is off to a boat of their
// own does not turn back. Null when they stay, else why not
function crewStay(c){
  const o = c && c.opp; if (!o) return 'none'; if (o.gr === 'egenbat' || o.gr === 'laer') return 'egenbat'; if (c.morale < AVT.stay) return 'mood';
  delete c.opp; c.low = 0; if (typeof lifeStory === 'function') lifeStory(c, 'Trakk oppsigelsen og ble om bord.', 'Took back the notice and stayed aboard.');
  msg(c.name, typeof crewDialect === 'function' ? crewDialect(c, 'Greit, jeg blir. Det har gått bedre i det siste.') : 'Greit, jeg blir. Det har gått bedre i det siste.', 'All right, I will stay. It has gone better lately.');
  return null;
}
// saved enough for the boat of their own they dream of (14-crewlife.js)
const crewDream = c => !!(c.life && c.life.goal === 'egenbat' && c.life.saved >= c.life.target);
// off to a boat of their own when they go ashore: the dream within reach, or notice given for it (or at the end of the apprenticeship)
const crewOwnBoat = c => crewDream(c) || !!(c.opp && (c.opp.gr === 'egenbat' || c.opp.gr === 'laer'));
// the ground when you let someone go (§ 5-6, and § 5-5 on probation): agreed when they had given notice themselves; on probation their
// fit for the work; a quarrel aboard they are in; otherwise the business (fewer hands needed)
function crewGrunn(c){
  if (c.opp) return ['etter avtale, før fristen i den egne oppsigelsen', 'by agreement, before the end of the notice they gave'];
  if (crewOnProve(c)) return ['i prøvetida: tilpasningen til arbeidet', 'on probation: their fit for the work'];
  if (S.cevt && (S.cevt.a === c.id || S.cevt.b === c.id)) return ['samarbeidet om bord', 'the cooperation aboard'];
  return ['driften trenger færre folk', 'the business needs fewer hands'];
}
// you let someone go, in harbour (crewAshore): the ground and the notice in the log, freed from work for the notice and ashore now with
// the settlement for the catch aboard (Jonas 12.11.2026, valg 40 A); the others' mood by how they got on with them. The ground's words
function crewLetGo(c){
  const i = S.crew.indexOf(c); if (i < 0) return null; const g = crewGrunn(c), own = !!c.opp, [end, len] = crewFrist(c);
  if (c.err && typeof errEv === 'function'){ errEv('lapse', c.err); delete c.err; }   // an errand left open (14-crewlife.js) ends with them
  delete c.post; delete c.ord;   // (the orders were for this boat: Mannskapsstyring S2)
  // one who had given notice and has the boat of their own within reach goes to it (the alumni, the AIS, back in a year or two)
  if (own && crewOwnBoat(c) && typeof lifeDepart === 'function') lifeDepart(c); else { crewSettle(c); flyOut(c); S.crew.splice(i, 1); }
  for (const o of S.crew){ o.morale = clamp(o.morale + (compat(o, c) < 0 ? 4 : -4), 0, 100); if (o.grudge) delete o.grudge[c.id]; }
  if (S.cevt && (S.cevt.a === c.id || S.cevt.b === c.id)) S.cevt = null;
  if (own) log(c.name + ' har gått i land før fristen, etter avtale.', c.name + ' has gone ashore before the end of the notice, by agreement.');
  else log(c.name + ' er sagt opp (' + g[0] + '). Fristen er ' + len[0] + ', til ' + avtDay(end) + '; ' + c.name.split(' ')[0] + ' er fritatt for arbeid og har gått i land med oppgjøret for fangsten om bord.',
    c.name + ' has been let go (' + g[1] + '). The notice is ' + len[1] + ', to ' + avtDay(end) + '; ' + c.name.split(' ')[0] + ' is freed from work and has gone ashore with the settlement for the catch aboard.');
  return g;
}
// a hand moved to another boat of the company (Jonas 09.12.2026, «Flytt mannskap», after Agnstaursund on Discord 08.–09.12.2026, asked three
// times: «Kan man flytte mannskap fra en båt til en annen, f.eks. når man kjøper ny båt?»; and the same day: «skal ikke båtene trenge å ligge i
// samme havn. Mannskap kan gå i land i en havn å reise med bil, fly eller andre fremkomstmiddler slik de ville gjort på ekte»). They go
// ashore where this boat lies at a quay and travel to the other (CMOVE: by car within CMOVE.car km, else by air, and to Svalbard on the
// plane from Tromsø), and come aboard the first time she lies at a quay after they are there (flyTick, as the crew flying in to Svalbard).
// In the same harbour they walk over at once. The company pays the trip. Room aboard the other (VESSELS crewMax, those on the way
// counted), this boat on no running plan (S.ops), not one already travelling or a team of an ocean vessel. The agreement goes with them
// (the share, the day they were hired, the notice). null when moved, else [no, en] why not
const CMOVE = {car:250, kmh:70, carMin:20, kmKr:2.5, airMin:240, airKr:1800};   // (start values: a car or a bus at 70 km/h with 20 min to get going and
// 2.50 kr a km; a domestic flight 4 h door to door for 1 800 kr; assumed, as a guide to the order of things)
function crewMoveTrip(from, to){
  // (to or from Svalbard always by air, with the plane between Tromsø and Longyearbyen when one end is on the mainland; the kontroll 09.12.2026)
  const km = kmTrue(from, to), a = natLL(from).lat >= FLY.lat, z = natLL(to).lat >= FLY.lat, sv = a !== z;
  if (km < 1) return {how:'walk', min:0, kr:0, km};
  if (km <= CMOVE.car && !a && !z) return {how:'car', min:Math.round(CMOVE.carMin + km / CMOVE.kmh * 60), kr:Math.round(km * CMOVE.kmKr), km};
  return {how:'air', min:CMOVE.airMin + (sv ? FLY.min : 0), kr:CMOVE.airKr + (sv ? flyKr() : 0), km};
}
function crewMove(c, vid){
  const v = vesselById(vid), b = S.boat; if (!v || vid === S.cur || !c || !S.crew.includes(c)) return ['Finner ikke båten.', 'Cannot find the boat.'];
  const vb = vget(v, 'boat'), name = vget(v, 'boatName'), max = (VESSELS[vb.type] || {}).crewMax || 0, there = vget(v, 'crew') || [];
  if (b.status !== 'port') return ['Folk kan bare gå i land når båten ligger til kai.', 'People can only go ashore with the boat at a quay.'];
  if (c.anon || c.fly) return [c.fly ? c.name.split(' ')[0] + ' er på reise.' : 'Lagene på havbåten flyttes ikke.', c.fly ? c.name.split(' ')[0] + ' is travelling.' : 'The ocean vessel\'s teams are not moved.'];
  if (S.ops && S.ops.on) return ['Stopp driftsplanen først.', 'Stop the operations plan first.'];
  if (withVessel(v, () => typeof lagSpec === 'function' && !!lagSpec())) return ['«' + name + '» har sine egne lag og tar ikke folk fra Mannskapsbørsen eller flåten.', 'The «' + name + '» has her own teams and takes no people from the crew exchange or the fleet.'];
  if (there.length >= max) return ['«' + name + '» har ikke plass til flere (' + max + ').', 'The «' + name + '» has no room for more (' + max + ').'];
  const tr = crewMoveTrip(b.pos, vb.pos), atQuay = vb.status === 'port';
  // (as when someone goes ashore for good, crewLetGo: the share of the catch aboard settled here, an errand left open ends, and the skipper's
  // or the mate's place stays with this boat; the kontroll 09.12.2026)
  crewSettle(c);
  if (c.err && typeof errEv === 'function'){ errEv('lapse', c.err); delete c.err; }
  delete c.sk; delete c.mate; delete c.post; delete c.ord;   // (and the orders: the set job was for this boat's deck, Mannskapsstyring S2)
  S.crew.splice(S.crew.indexOf(c), 1);
  if (S.cevt && (S.cevt.a === c.id || S.cevt.b === c.id)) S.cevt = null;
  if (tr.kr > 0) book('mannskap', -tr.kr, 'Reise for ' + c.name + ' til «' + name + '»', 'Travel for ' + c.name + ' to the «' + name + '»');
  if (tr.how !== 'walk' || !atQuay){ c.off = true; c.fly = {arr:S.t + tr.min, kr:tr.kr, how:tr.how}; }
  withVessel(v, () => { S.crew.push(c); });
  const krS = n => typeof kr === 'function' ? kr(n) : n + ' kr', hm = m => (m >= 60 ? Math.floor(m / 60) + ' t ' : '') + m % 60 + ' min', hmE = m => (m >= 60 ? Math.floor(m / 60) + ' h ' : '') + m % 60 + ' min';
  const by = {walk:['går over', 'walks over'], car:['reiser med bil', 'goes by car'], air:['tar fly', 'flies']}[tr.how];
  const when = tr.how === 'walk' && atQuay ? ['', ''] : [', er framme om ' + hm(tr.min) + (atQuay ? '' : ' og går om bord neste gang hun ligger til kai'), ', is there in ' + hmE(tr.min) + (atQuay ? '' : ' and goes aboard the next time she lies at a quay')];
  log(c.name + ' går i land og ' + by[0] + ' til «' + name + '»' + when[0] + (tr.kr ? '. Reisen kostet ' + krS(tr.kr) : '') + '.', c.name + ' goes ashore and ' + by[1] + ' to the «' + name + '»' + when[1] + (tr.kr ? '. The trip cost ' + krS(tr.kr) : '') + '.');
  return null;
}
// ===== Named folk on the coast (Jonas 06.11.2026): real people who have asked to be in the game, as crew to hire at their home quay =====
// Tony Hjelmseth (Jonas 06.11.2026, after his visit: «Legg inn en NPC-fisker på Husøya som heter Tony Hjelmseth … spøkefugl født 10. mai
// 1998 … jobbet på en garnbåt med fast havn på Husøy noen år … tidligere kjøpmann på butikk før han startet som røkter på
// oppdrettsanlegg, men nå er han fisker på fulltid»; then «Tony er ikke en båt, men en man skal kunne ansette som mannskap»). He stands
// on the quay in Husøy whenever the boat lies there and he is not aboard one of the company's boats, in the crew exchange like the
// others, with his own story on the card and his own lines at sea (14-crewlife.js NAMED_SAY). His age follows the game's clock.
const NAMED_CREW = [{nid:'tony', name:'Tony Hjelmseth', sex:'m', born:[1998, 5, 10], home:['Husøy', 'husoy'], yrs:4, traits:['spokefugl', 'lokalkjent'],
  attr:{erf:3, styrke:3.5, uth:3.5, tek:3, kokk:2.5, sjo:3}, gear:{juksa:2.5, line:2.5, garn:4, teiner:2.5, sloy:3, is:3, sort:2.5},
  story:['Født 10. mai 1998 på Husøy. Sto bak disken i butikken i flere år, var røkter på et oppdrettsanlegg, og har de siste årene gått på en garnbåt med fast havn på Husøy. Fisker på fulltid nå, og har en kommentar til det meste.',
    'Born 10 May 1998 on Husøy. Kept the shop counter for years, tended fish at a salmon farm, and has gone on a gillnetter out of Husøy these last years. A full-time fisher now, with a remark about most things.']}];
function namedAge(n, H){ const d = gDate(H); let a = d.getUTCFullYear() - n.born[0]; if (d.getUTCMonth() + 1 < n.born[1] || (d.getUTCMonth() + 1 === n.born[1] && d.getUTCDate() < n.born[2])) a--; return a; }
function namedMake(n){
  return crewDerive({id:'n_' + n.nid, nid:n.nid, name:n.name, sex:n.sex, age:namedAge(n, S.t / 60), home:n.home[0], homePort:n.home[1], yrs:n.yrs, attr:Object.assign({}, n.attr), gear:Object.assign({}, n.gear), traits:n.traits.slice(),
    known:[true, true], bi:false, biDays:null, ask:LOTT.hand, share:LOTT.hand, morale:66, fatigue:10, seaH:0, grudge:{}, earn:[], hiredT:S.t, story:n.story.slice()});
}
// aboard one of the company's boats already (the one you are on, or another in the fleet)
function namedTaken(nid){ const id = 'n_' + nid; if ((S.crew || []).some(c => c.id === id)) return true; for (const v of S.fleet || []) if (v.id !== S.cur && (v.crew || []).some(c => c.id === id)) return true; return false; }
function namedTick(B){
  if (!S.boat || S.boat.status !== 'port') return;
  for (const n of NAMED_CREW){ const id = 'n_' + n.nid, inPool = B.pool.find(c => c.id === id);
    if (S.boat.port !== n.home[1] || namedTaken(n.nid)){ if (inPool) inPool.until = Math.min(inPool.until, S.t + 60); continue; }   // (gone from the list an hour after she left)
    if (inPool){ inPool.until = S.t + 1440; inPool.age = namedAge(n, S.t / 60); continue; }
    const c = namedMake(n); c.until = S.t + 1440; B.pool.push(c);
    log(n.name + ' (' + c.age + ') står på kaia i ' + n.home[0] + ' og vil mønstre på. Se Mannskapsbørsen.', n.name + ' (' + c.age + ') is on the quay in ' + n.home[0] + ' and wants to sign on. See the crew exchange.'); }
}
// the job exchange: new people look for a berth every morning; fewer in the skrei season, when every boat is hiring
function borsTick(H){
  const B = S.bors || (S.bors = {pool:[], day:-1}), day = Math.floor((H + 6) / 24);
  B.pool = B.pool.filter(c => c.until > S.t);
  namedTick(B);   // the named folk at their home quay, whatever the day
  const first = B.day === -1; if (B.day === day || (!first && gDate(H).getUTCHours() < 7)) return; B.day = day;
  if (typeof alumniReturn === 'function') alumniReturn(B);
  const n = skreiSeason(H) ? (Math.random() < 0.5 ? 1 : 0) : 1 + (Math.random() < 0.5 ? 1 : 0);
  for (let i = 0; i < n + (first ? 2 : 0) && B.pool.length < 6; i++){ const c = genCrew(); c.until = S.t + (2 + Math.floor(Math.random() * 4)) * 1440; B.pool.push(c); }
  if (typeof laerBors === 'function') laerBors(B);   // from ten years at sea a young one who wants to learn from you (14-crewlife.js, steg 45b)
}
function crewRumour(){ const B = S.bors; if (!B || Math.random() < 0.5) return null; const c = B.pool.find(x => !x.known[1] && x.traits.length > 1); if (!c) return null; c.known[1] = true; const T = TRAITS[c.traits[1]];
  return S.lang === 'no' ? 'Kjentfolk på puben sier at ' + c.name + ' fra Mannskapsbørsen er ' + T.no.toLowerCase() + '. ' + T.d.no : 'Locals at the pub say ' + c.name + ' from the crew exchange is ' + T.en.toLowerCase() + '. ' + T.d.en; }
// a crew member's fatigue for an hour at sea: fishing tires more than sailing, the share of the hour worked, their stamina, the night,
// and the boat's shelter (crewTick, and the hop over the rest of a route, 06j-hopp.js, which adds the hours she would have sailed)
// ---- the bunk at sea (Mannskapsstyring S3, V4 A, Jonas 09.12.2026; #849: two apprentices on the plastsjark came down from red only at the
// quay). One in a bunk at sea is off the deck (crewAboard, the 3D deck, the work) and rests as the watch below does (crewTick: 8 an hour,
// 12 at night), and only on a boat with bunks (bunks(): the open boats have none, and a break at sea is no rest, Jonas 05.10.2026).
//   c.bunk = 'ord': a rest on order (c.ord, 13-work.js ordRest) is taken in the bunk; 'auto': the most tired over BUNK.up goes when the
//   others hold the work (someone else on deck has a break now: under way, lying still, a slack hour), or at once when worn out
//   (BUNK.red: «Har lite å gi»); up again under BUNK.down, when the gear is worked, in port, or when nobody else is awake. (Measured
//   09.12.2026, mannskapsplay auto: sent from 70 while the reels ran, the plastsjark and the havsjark took 6-8 % less in twelve hours)
// Never more in the bunks than the boat has berths (the plan's watch below and you in yours count), and never so many that nobody is
// awake aboard when you are not up (the helm, the anchor watch: 06e-anchor.js anchorAwake). The operations plan's watch below
// (06h-plan2-engine.js plan2WatchTick) goes before: with it on, nobody goes to the bunk by Auto. Set once an hour, after the hour's
// fatigue (crewTick), and taken back in the minute (bunkMinute, from 13-work.js workMinute). No dice: the same with the game closed.
const BUNK = {up:70, down:25, red:90};
const bunkMeUp = () => meAboard() && !(typeof asleep === 'function' && asleep()) && !(typeof resting === 'function' && resting());
const bunkSea = () => S.boat.status !== 'port' && bunks(S.boat);
// those in a bunk now: aboard, and hands for the gear (05-vessels.js handsAboard: they get up the minute it is worked, bunkMinute;
// the kontroll 09.12.2026: before, one asleep in a bunk made the nets «two aboard» short, and the haul stopped)
const bunkN = () => (S.crew || []).filter(c => c.bunk && !c.off).length;
// the berths and those awake: never more in the bunks than she has (the watch below and you in yours count), and one awake aboard when
// you are not up (the one in the water after a fall overboard is not, 14b-sikkerhet.js)
function bunkCtx(H){ const b = S.boat, A = crewAboard(H, true).filter(c => !c.anon), mob = S.mob && S.mob.vid === S.cur ? S.mob.cid : null, meUp = bunkMeUp();
  const used = () => A.filter(c => c.sleepW || c.bunk).length + (meAboard() && !meUp ? 1 : 0), awake = () => A.filter(c => !c.sleepW && !c.bunk && c.id !== mob).length;
  return {A, room:() => used() < VESSELS[b.type].berths && awake() - 1 >= (meUp ? 0 : 1)}; }
// a rest on order to the bunk, the most tired first, as long as there is room (and not while the gear is worked: it goes before, V2)
function bunkOrd(X){ if (S.boat.gop || S.boat.kast || trwDeck(S.boat)) return; for (const c of X.A.filter(x => !x.bunk && !x.sleepW && ordRest(x)).sort((x, y) => y.fatigue - x.fatigue)){ if (!X.room()) break; c.bunk = 'ord'; } }
// nobody awake aboard and you not up (you fell asleep, went to your bunk, or are ashore): the one least in need of it gets up now
function bunkWake(){ const C = S.crew || []; if (!C.some(c => c.bunk) || bunkMeUp()) return; const mob = S.mob && S.mob.vid === S.cur ? S.mob.cid : null;
  if (crewAboard().some(c => !c.anon && c.id !== mob)) return;
  const q = C.filter(c => c.bunk).sort((x, y) => (x.bunk === 'auto' ? 0 : 1) - (y.bunk === 'auto' ? 0 : 1) || x.fatigue - y.fatigue)[0]; if (q) delete q.bunk; }
function bunkTick(H){
  const b = S.boat, C = S.crew || [];
  if (!bunkSea()){ for (const c of C) delete c.bunk; return; }
  const X = bunkCtx(H), watch = X.A.some(c => c.sleepW);
  for (const c of X.A){ if (c.bunk === 'ord' && !ordRest(c)) delete c.bunk; if (c.bunk === 'auto' && (c.fatigue < BUNK.down || watch)) delete c.bunk; }
  bunkOrd(X);
  if (watch || b.gop || b.kast || trwDeck(b)) return;
  const q = X.A.filter(x => !x.bunk && !x.sleepW && x.fatigue > BUNK.up).sort((x, y) => y.fatigue - x.fatigue)[0]; if (!q || !X.room()) return;
  if (q.fatigue >= BUNK.red || workAssign().some(p => p.c && p.c !== q && p.st === 'pause' && !pRest(p))) q.bunk = 'auto';
}
// in the minute: out of the bunk in port, when the gear is set or hauled (all hands, an order too: V2), when the order is over or nobody
// else is awake; and a rest on order goes to the bunk the minute it is given, not at the next hour
function bunkMinute(){
  const b = S.boat, C = S.crew || []; if (!C.some(c => c.bunk || c.ord)) return;
  if (!bunkSea()){ for (const c of C) delete c.bunk; return; }
  for (const c of C){ if (c.bunk === 'ord' && !ordRest(c)) delete c.bunk; if (c.bunk && (b.gop || b.kast || trwDeck(b))) delete c.bunk; }
  bunkWake();
  if (C.some(c => c.ord && !c.bunk)) bunkOrd(bunkCtx());
}
function crewSeaFat(c, fishing, workF, night){ const F = BOAT.fac || {}; return (fishing ? 6 : 3) * (0.4 + 0.6 * workF) * (1.4 - 0.16 * c.attr.uth) * (night ? 1.25 : 1) * ((BOAT.fx && BOAT.fx.fat) || 1) * (F.house === 'open' ? 1.1 : 1); }
function crewTick(H){
  if (typeof mobCrewHour === 'function') mobCrewHour();   // back aboard at a quay after the sick leave from a fall overboard; an event left behind ended, also on a vessel with only teams (Ø11.6, 14b-sikkerhet.js)
  const b = S.boat; if (!S.crew || !S.crew.length){ S.workLog = []; return; }
  S.crew = S.crew.map(crewUpgrade);
  flyTick();   // the crew flying in to Svalbard (H1b R7)
  plan2WatchTick(H);   // 2 + 2: who is on watch this hour (06h-plan2-engine.js)
  const hs = hsAt(b.pos, H), atSea = b.status === 'sailing' || b.status === 'fishing', fishing = b.status === 'fishing', hr = gDate(H).getUTCHours(), night = hr >= 22 || hr < 6;
  // the vessel's own log of hours at sea, for the crew page
  S.workLog = (S.workLog || []).concat([atSea ? 1 : 0]).slice(-24);
  const on = crewAboard(H), onIds = new Set(on.map(c => c.id)), has = t => on.filter(c => c.traits.includes(t)).length;
  // the drying room (UPGS.dry) takes the edge off the cold, as do the boat's own shelter deck and drying room; an open boat is colder (schema v2 fac, docs/batplan.md del 8)
  const F = BOAT.fac || {}, cold = coldPen(H, hs) * ((BOAT.fx && BOAT.fx.cold) || 1) * (F.shelter ? 0.75 : 1) * (F.dry ? 0.85 : 1) * (F.house === 'open' ? 1.15 : 1), food = foodScore();
  const tripH = (() => { let n = 0; for (let i = S.workLog.length - 1; i >= 0 && S.workLog[i]; i--) n++; return n; })();
  // resting ashore with the skipper (the naust or a rorbu, 15-energy.js) they come back as fast as he does: 0 to 100 in six hours in a
  // rorbu (Jonas 06.10.2026: «Så begge sover på en måte i rorbuen»)
  // and at a rorbu they sleep there too, with you or without you (tilbakemelding #11)
  const restC = meAboard() && restAshore() ? restRate(b) * 60 : b.status === 'port' && ((typeof isRorbu === 'function' && isRorbu(b.port)) || bunks(b)) ? RORBU.rate * 60 : b.anch && b.status !== 'port' && bunks(b) ? RORBU.rate * 60 * 0.85 : 0;   // (a boat with bunks rests the crew at the quay as fast as a rorbu does, Jonas 08.10.2026)
  for (const c of S.crew.slice()){
    const here = onIds.has(c.id) && atSea;
    crewAvt(c);   // the agreement (Ø11.9)
    if (typeof lifeDay === 'function'){ crewLife(c); lifeOffTick(c); lifeDay(c, H); if (!S.crew.includes(c)) continue; if (here && fishing) lifeInjury(c, hs); }   // del 2: their life beside the work (14-crewlife.js)
    // the share of the hour spent working: a break at sea tires less, but is not rest
    const wm = Object.values(c.wk || {}).reduce((a, m) => a + m, 0), workF = c.wk ? clamp(wm / 60, 0, 1) : 1;
    c.fatigue = skipOn() ? 0 : here ? clamp(c.fatigue + crewSeaFat(c, fishing, workF, night), 0, 100) : clamp(c.fatigue - Math.max(8 * (night ? 1.5 : 1), restC), 0, 100);
    if (onIds.has(c.id) && b.status !== 'port') learnHour(c);
    c.wk = {};
    if (here){ c.seaH = (c.seaH || 0) + 1; const k = c.traits.includes('laerevillig') ? 2 : 1;
      // the skills grow with the station they work (learnHour); experience grows with the hours at sea
      if (c.seaH % 40 === 0){ c.attr.erf = Math.min(5, c.attr.erf + 0.1 * k); c.attr.sjo = Math.min(5, c.attr.sjo + 0.05 * k); crewDerive(c); }
      if (!c.known[1] && c.seaH >= 12){ c.known = [true, true]; const T = TRAITS[c.traits[c.traits.length - 1]]; msg(c.name, 'Etter noen dager på sjøen vet du mer om ' + c.name + ': ' + T.no.toLowerCase() + '. ' + T.d.no, 'After some days at sea you know more about ' + c.name + ': ' + T.en.toLowerCase() + '. ' + T.d.en); } }
    // what their mood is heading towards
    let tg;
    // the share against the one asked for (a tenth of a share about 4), and the week's earnings against what a share of this boat brings in
    // an ordinary week (lotWeek)
    { tg = 60 + (isAppr(c) ? 0 : (c.share - c.ask) * 40);
      const earn = (c.earn || []).filter(e => e[0] > S.t - 7 * 1440).reduce((a, e) => a + e[1], 0), expect = Math.max(500, lotWeek(c, H));
      if (S.t - (c.hiredT || 0) > 3 * 1440) tg += clamp((earn - expect) / expect * 12, -12, 12); }
    if (here) tg += (food - 3) * 3 + ((BOAT.fx && BOAT.fx.mood) || 0) + (F.mess ? 3 : F.galley === 'bysse' ? 1 : 0) - (!F.wc && tripH >= 12 ? 3 : 0);   // the food on board (the last four meals), the mess and galley (built in, or UPGS.galley), no toilet on a long day
    tg -= Math.max(0, c.fatigue - 50) * 0.5; tg -= cold * 50 * (here ? 1 : 0.3);
    if (here && hs * ((BOAT.fx && BOAT.fx.sea) || 1) > 1.5) tg -= (hs * ((BOAT.fx && BOAT.fx.sea) || 1) - 1.5) * 10 * (1.2 - 0.12 * c.attr.sjo); if (here && hs > 1.2 && c.traits.includes('sjosyk')) tg -= 15;
    if (here) tg += (crewTeam().v - 50) * 0.1;   // samhold (teamHour)
    const me = t => c.traits.includes(t) ? 1 : 0; tg += 4 * (has('spokefugl') - me('spokefugl')) + 3 * (has('omsorgsfull') - me('omsorgsfull')) - 2 * (has('grinebiter') - me('grinebiter')); if (me('grinebiter')) tg -= 5;
    tg -= Object.values(c.grudge || {}).reduce((a, v) => a + v, 0) * 5; if (me('olglad') && S.pubE === pubEvening(H)) tg += 6; if (c.cpen) tg -= c.cpen;
    c.morale = clamp(c.morale + (tg - c.morale) * (me('rastlos') ? 0.07 : 0.04), 0, 100);
    for (const k in (c.grudge || {})){ c.grudge[k] = Math.max(0, c.grudge[k] - 0.01); if (c.grudge[k] <= 0) delete c.grudge[k]; }
    // someone who stays unhappy too long gives notice (Ø11.9: the notice of § 5-2, then ashore at the first harbour after it)
    const lim = me('rastlos') ? 30 : me('grinebiter') ? 15 : 22; c.low = c.morale < lim ? (c.low || 0) + 1 : 0;
    if (c.low > 36 && !c.opp){ crewNotice(c, 'trivsel'); c.low = 0; }   // (Ø11.9: notice by § 5-2, not ashore at the next harbour)
    if (crewOppTick(c)) continue;
  }
  teamHour(H, on, hs, food);
  bunkTick(H);   // (who rests in a bunk the coming hour: Mannskapsstyring S3)
  // quarrels between people, or with you as skipper; bad food makes them likelier, good food rarer, and so does a crew that pulls together
  const foodQ = (food < 2.5 ? 1.6 : food > 3.5 ? 0.7 : 1) * (1.5 - crewTeam().v / 100);
  if (!S.cevt && atSea){
    for (let i = 0; i < on.length && !S.cevt; i++) for (let j = i + 1; j < on.length && !S.cevt; j++){ const a = on[i], c2 = on[j], k = compat(a, c2); if (k > -1) continue;
      const pr = 0.004 * (-k) * (1 + (a.fatigue + c2.fatigue) / 200) * (1 + (100 - (a.morale + c2.morale) / 2) / 100) * foodQ;
      if (Math.random() < pr){ const tp = (a.traits.includes('arbeidsjern') && c2.traits.includes('makelig')) ? 'jobb' : (a.traits.includes('stolt') || c2.traits.includes('stolt')) ? 'respekt' : hs > 1.5 ? 'vaer' : ['sloying', 'musikk', 'kaffe'][Math.floor(Math.random() * 3)];
        S.cevt = {type:'pair', a:a.id, b:c2.id, topic:tp, t0:S.t}; const tx = PAIR_TOPICS[tp], k = crewAsk('cevt', null, ['Løs det under Mannskap.', 'Sort it out under Crew.']); msg('Om bord', tx.no.replace('{a}', a.name).replace('{b}', c2.name) + k.no, tx.en.replace('{a}', a.name).replace('{b}', c2.name) + k.en, k.x); } }
    for (const c of on){ if (S.cevt || c.morale >= 45) continue; const tf = c.traits.some(t => ['kranglefant', 'stolt', 'grinebiter', 'rastlos'].includes(t)) ? 1.5 : 0.6;
      if (Math.random() < 0.003 * (45 - c.morale) / 20 * tf * foodQ){ const tp = !isAppr(c) && c.share < c.ask - 0.001 ? 'lott' : hs > 1.5 ? 'vaer' : cold > 0.1 ? 'kulde' : 'generelt'; S.cevt = {type:'boss', a:c.id, topic:tp, t0:S.t};
        const tx = BOSS_TOPICS[tp], k = crewAsk('cevt', null, ['Svar under Mannskap.', 'Answer under Crew.']); msg(c.name, tx.no.replace('{a}', c.name) + k.no, tx.en.replace('{a}', c.name) + k.en, k.x); } }
  }
  vitalsTalk(on);
  sayHour(H, on, hs);
  if (typeof lifeHail === 'function') lifeHail(H);
  if (typeof errandHour === 'function') errandHour(H);   // the small errands (14-crewlife.js, steg 45a)
  if (typeof laerHour === 'function') laerHour(H);       // the apprentice's questions and the end of his time (14-crewlife.js, steg 45b)
  // a quarrel left alone gets worse
  if (S.cevt){ const age = S.t - S.cevt.t0, A = crewById(S.cevt.a), Bc = crewById(S.cevt.b);
    if (age > 720 && !S.cevt.esc){ S.cevt.esc = true; if (A) A.cpen = 10; if (Bc) Bc.cpen = 10; msg('Om bord', 'Krangelen om bord er ikke løst, og stemningen blir verre.', 'The quarrel aboard is not sorted out, and the mood is getting worse.'); }
    if (age > 2880){ const q = Bc || A; S.cevt = null; if (A) A.cpen = 0; if (Bc) Bc.cpen = 0; if (q && !q.opp) crewNotice(q, 'krangel'); } }
}
function codRoom(H){ const q = quotaState(); return Math.max(0, codLimitNow(H) - q.torsk); }

// ===== the crew fly to and from Svalbard (H1b R7, 05.11.2026; docs/planer/havsteget-h1b-rammen.md V4 B) =====
// Longyearbyen is a harbour with a yard and a tackle shop but no plant; there is no road to the mainland, so a hand who signs on there flies
// up from Tromsø and one who signs off there flies home to Tromsø. The flight: SAS flies Tromsø-Longyearbyen direct, 1 h 55 min by its
// own route page (sas.no «Fly fra Tromsø til Longyearbyen/Svalbard»; Skyscanner's mean 1 h 43 min); with an hour at the airport before
// and half an hour from Svalbard lufthavn to the quay (5 km) the journey is 3 h 25 min (FLY.min). The ticket, one way, is SAS's lowest
// fare of the month in its 2026 low-fare calendar where it was read (July 2 392 kr, November 950 kr, December 895 kr, read through a web
// search 05.11.2026: sas.no is closed to this environment); the months between are drawn straight between those three (an assumption,
// BACKLOG). The company pays the ticket both ways, booked as a crew cost (an assumption: the agreement's rule on travel is not read, BACKLOG).
const FLY = {min:205, from:'Tromsø', to:'Longyearbyen', lat:76,
  kr:[1150, 1400, 1650, 1900, 2150, 2392, 2392, 2100, 1700, 1300, 950, 895], ref:'SAS, lavpriskalender Tromsø-Longyearbyen 2026'};
// a harbour on Svalbard: the crew come and go by air there
const flyPort = pt => !!pt && !!pt.p && natLL(pt.p).lat >= FLY.lat;
const flyKr = (H = S.t / 60) => FLY.kr[gDate(H).getUTCMonth()];
// a hand signs on in a harbour on Svalbard: off the boat until the plane is in and they are at the quay; the ticket booked now
function flyIn(c){
  const pt = portById(S.boat && S.boat.port); if (!flyPort(pt) || !c) return false;
  const k = flyKr(); book('mannskap', -k, 'Flybillett ' + FLY.from + '–' + FLY.to + ', ' + c.name, 'Air ticket ' + FLY.from + '–' + FLY.to + ', ' + c.name);
  c.off = true; c.fly = {arr:S.t + FLY.min, kr:k};
  log(c.name + ' tar flyet fra ' + FLY.from + ' og er på kaia i ' + FLY.to + ' om ' + Math.floor(FLY.min / 60) + ' t ' + FLY.min % 60 + ' min. Billetten kostet ' + kr(k) + '.',
    c.name + ' takes the plane from ' + FLY.from + ' and is at the quay in ' + FLY.to + ' in ' + Math.floor(FLY.min / 60) + ' h ' + FLY.min % 60 + ' min. The ticket cost ' + kr(k) + '.');
  return true;
}
// a hand leaves the boat in a harbour on Svalbard: the ticket home to Tromsø
function flyOut(c){
  const pt = portById(S.boat && S.boat.port); if (!flyPort(pt) || !c || c.fly) return 0;
  const k = flyKr(); book('mannskap', -k, 'Flybillett ' + FLY.to + '–' + FLY.from + ', ' + c.name, 'Air ticket ' + FLY.to + '–' + FLY.from + ', ' + c.name);
  log(c.name + ' flyr hjem fra ' + FLY.to + ' til ' + FLY.from + '. Billetten kostet ' + kr(k) + '.', c.name + ' flies home from ' + FLY.to + ' to ' + FLY.from + '. The ticket cost ' + kr(k) + '.');
  return k;
}
// the plane is in: they come aboard (crewTick, each hour) the next time the boat lies at a quay; a boat that sailed before the plane was in
// picks them up at the next harbour (they travel on there at their own cost)
function flyTick(){
  const b = S.boat; if (!b || b.status !== 'port') return;
  for (const c of S.crew || []) if (c.fly && S.t >= c.fly.arr){
    { const car = c.fly.how === 'car' || c.fly.how === 'walk', no = car ? 'Jeg er på kaia og kommer om bord.' : 'Flyet landet. Jeg er på kaia og kommer om bord.';   // (crewMove: by car, 09.12.2026)
      msg(c.name, typeof crewDialect === 'function' ? crewDialect(c, no) : no, car ? 'I am at the quay and coming aboard.' : 'The plane is in. I am at the quay and coming aboard.'); delete c.fly; c.off = false; } }
}
