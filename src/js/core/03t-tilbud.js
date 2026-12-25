// Romjula 2026 (Jonas 21.12.2026, docs/planer/romjul.md; steg 270): the starter pack, the Christmas edition of Sjøværspakken and the
// calendar of nine hatches. The data and the pure functions; the windows, the cards and the server's answers are in ui/10z-romjul.js.
// What is charged and given is the database's (supabase/migrations/20261221150000_romjul.sql), and the two must agree
// (tests/unit/butikk.test.mjs).
//
// The starter pack: Turbotrim and Skippertak for 8 hours, 2 haill and one «Ferdig nå» (yard), 49 kr, for an account that has never
// paid (first: the server refuses all others, shop_quote). No end.
PACKS.start = {nok:49, haill:2, trim:'t8', skip:'s8', yard:1, first:true, no:'Startpakken', en:'The starter pack'};
// The Christmas edition: Sjøværspakken with one haill more (bonus), the same price, sold through Friday 1.1.2027 Norwegian time
// (until, ms; products.data.until the same moment). day is the last day as the card says it: a date in words, no clock that counts
PACKS.jul = {nok:249, haill:5, bonus:1, trim:'t24', skip:'s24', no:'Sjøværspakken, juleutgaven', en:'The fishing trip pack, Christmas edition',
  until:Date.UTC(2027, 0, 1, 23), day:['fredag 1.1', 'Friday 1 Jan']};
// what the content of an offer costs otherwise, the cheapest way the shop sells it (as packWorth, core/03-simulation.js, with the yard
// done now), and without the bonus: «Spar X %» is said of the content the pack always has, and the bonus is a line of its own (the
// usual pack and one haill more cost 288 kr, so the card never says more is saved than against that)
const tilbudWorth = P => haillCheapest(P.haill - (P.bonus || 0)) + BOOSTS[P.trim].nok + SKIP[P.skip].nok + (P.yard || 0) * YARD_NOW_NOK;
const tilbudSave = P => Math.round((1 - P.nok / tilbudWorth(P)) * 100);
// The calendar: Thursday 24.12.2026 through Friday 1.1.2027, Norwegian time. A hatch is opened on its own date and no other; the
// server decides the date (jul_luke) and gives the gift (jul_gave: the same dates and gifts as here). gi is what the game gives itself
// where there is no cloud (the tests): the product and the grant's data. do is the day's line, something to do that is there that day;
// the gift does not hang on it
const JUL = {from:Date.UTC(2026, 11, 23, 23), until:Date.UTC(2027, 0, 1, 23), off:false, flagg:6, luker:[
  {d:'2026-12-24', p:'trim_2', gi:{give:'trim', k:'t2'}, no:'Turbotrim i 2 timer', en:'Turbo tune for 2 hours', doNo:'God jul! Ta en tur ut og land en fangst i dag.', doEn:'Merry Christmas! Take a trip out and land a catch today.'},
  {d:'2026-12-25', p:'haill', gi:{give:'haill', type:'haill'}, no:'1 haill', en:'1 luck', doNo:'Første juledag: prøv et felt du ikke har fisket på før.', doEn:'Christmas Day: try a ground you have not fished before.'},
  {d:'2026-12-26', p:'skip_2', gi:{give:'skip', k:'s2'}, no:'Skippertak i 2 timer', en:'Skippertak for 2 hours', doNo:'Andre juledag: mannskapet er uthvilt. Ta en lengre tur enn dere pleier.', doEn:'Boxing Day: the crew is rested. Take a longer trip than you usually do.'},
  {d:'2026-12-27', p:'verft_na', gi:{give:'yard'}, no:'«Ferdig nå» på verftet', en:'«Done now» at the yard', doNo:'Har båten noe på verftet? «Ferdig nå» gjør jobben ferdig med én gang, eller ligger klar til neste jobb.', doEn:'Is the boat at the yard? «Done now» finishes the job at once, or waits for the next one.'},
  {d:'2026-12-28', p:'trim_2', gi:{give:'trim', k:'t2'}, no:'Turbotrim i 2 timer', en:'Turbo tune for 2 hours', doNo:'Fra kl. 06 kan fiskarlaget samle 200 poeng i Romjulskampen. Seiler du alene, prøv en kort tur.', doEn:'From 06:00 Norwegian time, earn 200 points together in the Holiday challenge. Sailing solo? Try a short trip.'},
  {d:'2026-12-29', p:'des_flagg', gi:{give:'cos', k:'flagg'}, no:'Flaggene i Malerverkstedet', en:'The flags in the paint shop', doNo:'Heis et nytt flagg på båten i Malerverkstedet.', doEn:'Hoist a new flag on the boat in the paint shop.'},
  {d:'2026-12-30', p:'skip_2', gi:{give:'skip', k:'s2'}, no:'Skippertak i 2 timer', en:'Skippertak for 2 hours', doNo:'Se etter Kystens julepost på oppdragstavla. Kanskje skal pakkene samme vei som deg?', doEn:'Look for Coastal Christmas mail on the mission board. Any parcels going your way?'},
  {d:'2026-12-31', p:'haill', gi:{give:'haill', type:'haill'}, no:'1 haill', en:'1 luck', doNo:'Nyttårsaften: slå på haillen og se hva havet gir.', doEn:'New Year\'s Eve: switch on the luck and see what the sea gives.'},
  {d:'2027-01-01', p:'trim_2', gi:{give:'trim', k:'t2'}, no:'Turbotrim i 2 timer', en:'Turbo tune for 2 hours', doNo:'Godt nytt år! Ta årets første tur. Romjulskampen varer til 3. januar kl. 20 norsk tid.', doEn:'Happy New Year! Take your first trip of the year. The Holiday challenge ends on 3 January at 20:00 Norwegian time.'}]};
// the date in Norway at the moment ms, 'YYYY-MM-DD' (the calendar is all in winter time, UTC+1, so no time zone table is needed)
const julDag = ms => new Date(ms + 3600e3).toISOString().slice(0, 10);
const julOn = ms => !JUL.off && ms >= JUL.from && ms < JUL.until;
// The club week outlasts the calendar. Only the server's open week 51 (not ISO week 51) admits the design.
// Times in lag2_avtale_get are epoch seconds. Age the answer while the app stays open.
function julKamp(A, elapsedMs){
  if (JUL.off || !A || !A.lag || !A.open || !A.uke || A.uke.done || A.w !== 51 || !Number.isFinite(A.now)) return false;
  const now = A.now * 1000 + elapsedMs;
  return A.from * 1000 === Date.UTC(2026, 11, 28, 5) && A.to * 1000 === Date.UTC(2027, 0, 3, 19) &&
    A.now >= A.from && elapsedMs >= 0 && now < A.to * 1000;
}
// the Christmas flag (steg 271): the account's when it has opened JUL.flagg of the hatches (the server counts and gives it,
// supabase/migrations/20261222100000_juleflagg.sql). From the dates opened (ap) and the date today (d): how many are opened, how many
// are missing, and whether the days left (today's too, when it is not opened) can still give them. Dates outside the calendar count for nothing
const julFlagg = (ap, d) => { const n = JUL.luker.filter(l => ap.includes(l.d)).length, left = JUL.luker.filter(l => l.d >= d && !ap.includes(l.d)).length, mangler = Math.max(0, JUL.flagg - n);
  return {n, mangler, kan:mangler <= left}; };
// the hatch of the date d (the server's date when it has said it, else the clock's), or null outside the calendar
const julLuke = d => JUL.off ? null : JUL.luker.find(l => l.d === d) || null;
// («bw0» in the address, the tests' games, tests/_env.py, as Black Week: an offer that is there or not by the day the test runs is off,
// so a test says the same before and after its end; tests/romjultest.py puts them on round its own «now»)
if (typeof location !== 'undefined' && /(^|[#,])bw0(?![\w=])/.test(location.hash || '')){ PACKS.jul.until = 0; JUL.off = true; }
