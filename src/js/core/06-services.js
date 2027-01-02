// ---------- services behind the phone ----------
// the phone's bars by the distance to land: kilometres, so the national core's (it looks far, and never waits for a tile's pack). Far
// out at sea there are none (20 km or more from any land).
// Svalbard, Bjørnøya, Hopen and Jan Mayen (H1b R5): the masts stand only by the settlements, so the bars go by the distance to them
// and not to the shore (most of the archipelago's coast has no mobile net; an estimate after the settlements that have one, the
// operators' coverage maps not read, BACKLOG): Longyearbyen, Barentsburg, Ny-Ålesund and Svea, and the station on Jan Mayen
const COV_ARCTIC = [[78.223, 15.65, 1], [78.065, 14.21, 1], [78.925, 11.93, 1], [77.895, 16.72, 1], [70.94, -8.67, 0.4]];
let COV_AP = null;
function coverage(p){
  const l = LL(p);
  if (l.lat >= 73.8 && l.lon > -5 && l.lon < 40 || l.lat > 70.4 && l.lat < 71.5 && l.lon > -10 && l.lon < -7){
    COV_AP = COV_AP || COV_ARCTIC.map(([la, lo, k]) => ({p:P(la, lo), k}));
    let b = 0; for (const s of COV_AP){ const d = dist(p, s.p) / s.k; b = Math.max(b, d < 8 ? 4 : d < 16 ? 3 : d < 24 ? 2 : d < 32 ? 1 : 0); } return b; }
  const d = coastDistFar(p); return d < 3 ? 4 : d < 8 ? 3 : d < 14 ? 2 : d < 20 ? 1 : 0; }
// (x: more on the message; ask:id marks a question from the crew that waits for an answer, which the toast and the inbox give «Svar» for, ui/10-rod-acts.js)
// a question from the crew in a message (Mannskapsstyring S1): on the boat you follow it gets «Svar» and points to Om bord › Mannskap og
// drift; on another boat of the fleet, asked while the fleet loop binds S to her (onVessel, core/03-simulation.js), it keeps the old
// pointer to the Mannskap app, which has the boat chooser (the kontroll 09.12.2026). m.v ties the message to its boat.
function crewAsk(ask, q, old){ if (!VTAG || S.cur === VFOL) return {no:' Trykk Svar, eller se Om bord › Mannskap og drift.', en:' Tap Answer, or see Aboard › Crew and plan.', x:{ask, q, v:S.cur}};
  return {no:' ' + old[0], en:' ' + old[1], x:null}; }
function msg(from, no, en, x){ S.msgs.push(Object.assign({t:S.t, from, no, en, read:false}, x)); if (S.msgs.length > 80) S.msgs.shift(); if (hooks.onMsg) hooks.onMsg(); }
// the coast radio on VHF is heard as it is sent: on the screen for 15 seconds and never kept among the messages (Jonas 21.10.2026: «De
// fyller innboksen totalt»); the deck log keeps the day's weather from it (S.radio, the last forty)
function radio(no, en){ (S.radio || (S.radio = [])).push({t:S.t, from:'Kystradio', no, en}); if (S.radio.length > 40) S.radio.shift(); if (hooks.onRadio) hooks.onRadio(no, en); }
function radioForecast(H){
  const p = S.boat.pos, w0 = windAt(H, p), d0 = windDir(H, p), hs = fcHsOpen(H, H, p), en = d => DIRS.en[Math.round(d / 45) % 8];
  let mx = 0, at = H; for (let k = 1; k <= 12; k++){ const w = fcWind(H + k, H, p); if (w > mx){ mx = w; at = H + k; } }
  const w12 = fcWind(H + 12, H, p), d12 = windDir(H + 12, p), r = Math.round, b0 = beaufort(w0), b1 = beaufort(mx);
  const wave = (Math.round(hs * 10) / 10).toFixed(1);
  let no = 'Værmelding kl. ' + p2(gDate(H).getUTCHours()) + ': ' + dirName(d0) + ' ' + r(w0) + ' m/s, ' + BFN.no[b0] + ', bølger ute ' + wave.replace('.', ',') + ' m. ';
  let eng = 'Forecast at ' + p2(gDate(H).getUTCHours()) + ':00: ' + en(d0) + ' ' + r(w0) + ' m/s, ' + BFN.en[b0] + ', waves outside ' + wave + ' m. ';
  if (mx >= w0 + 2.5){ no += 'Øker til ' + BFN.no[b1] + ', ' + r(mx) + ' m/s fra ' + dirName(windDir(at, p)) + ' rundt ' + hm(at) + '.'; eng += 'Rising to ' + BFN.en[b1] + ', ' + r(mx) + ' m/s from the ' + en(windDir(at, p)) + ' around ' + hm(at) + '.'; }
  else if (w12 <= w0 - 2.5){ no += 'Avtar til ' + r(w12) + ' m/s fra ' + dirName(d12) + ' de neste tolv timene.'; eng += 'Easing to ' + r(w12) + ' m/s from the ' + en(d12) + ' over the next twelve hours.'; }
  else { no += 'Omtrent det samme de neste tolv timene.'; eng += 'Much the same the next twelve hours.'; }
  if (mx >= 13.9){ no += ' Kulingvarsel.'; eng += ' Gale warning.'; S.lastGale = S.t; }
  radio(no, eng);
}
// the rescue service's membership is paid by the game year (Jonas 15.12.2026, steg 245: «Ta betalt hvert år»; before, one payment lasted
// for ever though the button said «per år»). S.memberY is the year paid for. At the year's first midnight it is renewed by itself when the
// money is there, with a message, and otherwise it lapses, with a message; nothing else is taken. A save from before has no year: it counts
// as paid for the year it is in, so no one pays twice for the same year
function memberTick(H){
  if (!S.member) return;
  const y = yearH(H);
  if (S.memberY == null){ S.memberY = y; return; }
  if (S.memberY >= y) return;
  const no = hbVis(PRICE.member, 'no') + ' kr', en = 'NOK ' + hbVis(PRICE.member, 'en');   // (each language its own: kr() follows the game's language now)
  if (spendable() >= PRICE.member){
    book('forsikring', -PRICE.member, 'Medlemskap i redningstjenesten ' + y, 'Rescue service membership ' + y); S.memberY = y;
    msg('Redningstjenesten', 'Medlemskapet ditt er fornyet for ' + y + ': ' + no + '. Slep og hjelp med båten er gratis året ut.', 'Your membership is renewed for ' + y + ': ' + en + '. Tows and help with the boat are free for the rest of the year.');
  } else {
    S.member = false; S.memberY = null;
    msg('Redningstjenesten', 'Medlemskapet ditt gikk ut ved nyttår: det var ikke penger til å fornye det (' + no + '). Du kan bli medlem igjen i Redning-appen.', 'Your membership ran out at the new year: there was not money to renew it (' + en + '). You can join again in the Rescue app.');
  }
}
function hourly(){
  const H = S.t / 60, hr = gDate(H).getUTCHours();
  if (typeof taxDayMark === 'function') taxDayMark(H);   // a day at sea counts for the fisherman's deduction, whenever in the day
  if (hr === 0){ checkTattoos(); payMates(); taxTick(H); bankDay(H); memberTick(H); }   // the fleet and the crew's years are checked once a day (the day wages are gone: Økonomi 2, Ø2)
  // the company hears it if any vessel does: in port, with mobile coverage, or on VHF
  const bars = Math.max(0, ...S.fleet.map(v => { const vb = vget(v, 'boat'); return vb.status === 'port' ? 4 : coverage(vb.pos); })), vhf = S.fleet.some(v => (vget(v, 'equip') || {}).vhf);
  // gale warning ahead (coast radio on VHF, or text message when there is coverage)
  const radioHr = vhf && [9, 12, 15, 18, 21].includes(hr);   // (then the forecast below carries the warning)
  if ((vhf || bars > 0) && !radioHr && (S.lastGale || -1e9) < S.t - 12 * 60){
    let mx = 0, at = 0; for (let k = 1; k <= 12; k++){ const w = fcWind(H + k, H); if (w > mx){ mx = w; at = H + k; } }
    if (mx >= 13.9){ S.lastGale = S.t; const bft = beaufort(mx), kind = mx >= 20.8 ? ['Storm', 'Storm'] : mx >= 17.2 ? ['Sterk kuling', 'Severe gale'] : ['Kuling', 'Gale'];
      (vhf ? radio : (no, en) => msg('Værvarsel', no, en))(kind[0] + ' ventet fra ' + dirName(windDir(at)) + ' rundt ' + hm(at) + ', ' + Math.round(mx) + ' m/s (styrke ' + bft + ').', kind[1] + ' expected from ' + DIRS.en[Math.round(windDir(at) / 45) % 8] + ' around ' + hm(at) + ', ' + Math.round(mx) + ' m/s (force ' + bft + ').'); }
  }
  // (the fish plants' morning price message is gone, Jonas 13.10.2026: the prices are in Salgslaget)
  // the coast radio's local forecast on VHF at 09, 12, 15, 18 and 21 (Jonas 13.10.2026), for the waters of the boat followed: the wind and
  // the sea now, and how the wind goes the next twelve hours (a gale in it counts as the gale warning too)
  if (radioHr) radioForecast(H);
  // monthly loan payment
  for (const k of ['loan', 'loanIN']){ const L = S[k]; if (!L || S.t < L.next) continue; const r = L.rate / 12, int = L.bal * r, pay = Math.min(L.bal + int, L.pay); L.bal = L.bal + int - pay; bookAll({renter:-int, avdrag:-(pay - int)}, 'Terminbeløp, ' + LOANS[k].who, 'Instalment, ' + LOANS[k].who); L.intPaid = (L.intPaid || 0) + int; L.next += 30 * 24 * 60;
    msg(LOANS[k].who, 'Terminbeløp ' + Math.round(pay) + ' kr trukket. Restgjeld ' + Math.round(L.bal) + ' kr.', 'Instalment of NOK ' + Math.round(pay) + ' paid. Remaining NOK ' + Math.round(L.bal) + '.'); if (L.bal < 1) S[k] = null; }
  // the hull insurance's premium, vessel by vessel (Fysikk 3, 16c-hull.js)
  if (typeof kaskoHour === 'function') eachVessel(kaskoHour);
  // yard: new vessel ready
  if (S.order && S.order.vid !== null && !S.order.told){ S.order.told = true; msg('Verftet', 'Den nye båten er klar. Byttet skjer så snart båten den skal erstatte, ligger i havn.', 'Your new vessel is ready. The swap is made as soon as the vessel it replaces lies in port.'); }
  // engine service due, vessel by vessel
  eachVessel(() => { const b = S.boat, vt = S.fleet.length > 1 ? '«' + S.boatName + '»: ' : ''; if (svcOverdue() > 0 && !S.svcTold){ S.svcTold = true; msg('Verkstedet', vt + 'Motoren har gått ' + Math.round(b.engH) + ' timer og er over tiden for service.', vt + 'The engine has run ' + Math.round(b.engH) + ' hours and is overdue for a service.'); } });
}
// other skippers for the leaderboard: deterministic weekly landings driven by season and weather
const SKIPPERS = [['Havørn', 'Husøy', 1.25], ['Mefjordingen', 'Senjahopen', 1.1], ['Grylle', 'Gryllefjord', 1.0], ['Botnværing', 'Botnhamn', 0.8], ['Nordstjerna', 'Husøy', 0.95], ['Kystbas', 'Senjahopen', 1.35], ['Kvitholmen', 'Gryllefjord', 0.7], ['Solbris', 'Finnsnes', 0.45], ['Tindvær', 'Husøy', 0.85], ['Laukvik', 'Gryllefjord', 0.6]];
// the other skippers fish from the plants round your home harbour (the names above where the game began, at Senja)
function skipPort(i){
  const hp = portById(S.home || HOME0), f = portById('finnsnes'); if (!hp || !f || dist(hp.p, f.p) < 60) return SKIPPERS[i][1];
  const near = plantsNear(hp.p, 6); return near.length ? near[i % near.length].pt.name : SKIPPERS[i][1];
}
function weekOf(H){ return Math.floor(H / (24 * 7)); }
function npcWeekKg(i, w){
  let good = 0; for (let d = 0; d < 7; d++){ const H = (w * 7 + d) * 24 + 2; if (windAt(H) < 12) good++; }
  const season = Math.min(1, (seasonal(SPECIES.torsk.av, w * 7 * 24 + 84) + seasonal(SPECIES.torsk.skrei, w * 7 * 24 + 84)) / 3.5) * 0.7 + 0.3;
  return Math.round(SKIPPERS[i][2] * good * 260 * season * (0.6 + 0.8 * h2(w, 900 + i)));
}
function myKg(H0, H1){ return S.sales.filter(x => x.t / 60 >= H0 && x.t / 60 < H1).reduce((a, x) => a + x.kg, 0); }
function toplist(w){
  const rows = SKIPPERS.map((s, i) => ({name:s[0], port:skipPort(i), kg:npcWeekKg(i, w)}));
  // you under your boat's name (Jonas 05.10.2026: «ikke … med rederi, men med båtnavn») and your home harbour
  const hp = portById(S.home || HOME0);
  rows.push({name:S.boatName || (S.lang === 'no' ? 'Deg' : 'You'), port:hp ? hp.name : 'Finnsnes', kg:Math.round(myKg(w * 168, (w + 1) * 168)), me:true});
  return rows.sort((a, b) => b.kg - a.kg);
}
// ---- the fishing grounds in the pub and the paper (Ø14 F3 of docs/planer/fangstfelt.md, 11.11.2026) ----
// The pub's rumour: among the named fishing grounds within 20 km of the harbour the boat lies in that have the species in the month (the
// months the fishermen gave Fiskeridirektoratet, g.sm), the ground and species with the most worth now: the sea's own density at a point
// inside the ground × the price at the harbour's plant (the nearest one where the harbour has none). Before this the rumour chose among
// Senja's six for every player, so one in Bergen heard of Husøy. A ground whose waters are not loaded is left out (rumourNeed fetches
// them when the pub is looked at). {f, n, sp, p}, or null when nobody has anything to tell.
const RUMOUR_R = 20, NEWS_FELT_R = 20, RUMOUR = {key:'', busy:false, t:0}, NEWS_THIN = new Map();
function rumourAt(pt, H){
  if (!pt) return null; const mo = gDate(H).getUTCMonth(), land = pt.mottak ? pt : (plantsNear(pt.p, 1)[0] || {}).pt; if (!land) return null;
  const near = feltNear(pt.p, RUMOUR_R);
  // (where no ground near has a species in the month, as by Båtsfjord in March with four grounds for the summer: the jig's species on
  // the grounds all the same, so a round that drew the rumour is not for nothing; the sea's own density knows the season)
  for (const all of [false, true]){ let best = null, bv = 0;
    for (const q of near) for (const sp of all ? FELTW.jig : Object.keys(q.g.sm)){ if ((!all && !((q.g.sm[sp] >> mo) & 1)) || !SPECIES[sp] || SPECIES[sp].npc || SPECIES[sp].ocean || !feltLawful(sp, q.p, H)) continue;
      let v = 0; try { v = density(sp, q.p, H) * price(land, sp, H); } catch (e){ continue; }   // (a block not loaded: leave the ground)
      if (v > bv){ bv = v; best = {f:q.f, n:q.n, sp, p:q.p}; } }
    if (best) return best; }
  return null;
}
// the waters of the grounds the rumour may name, fetched once per harbour (nothing waits for it); a fetch that failed, or one asked
// before the grounds were read, is tried again, no sooner than half a minute later
function rumourNeed(pt){
  if (!pt || RUMOUR.key === pt.id || RUMOUR.busy || typeof mapNeed !== 'function' || Date.now() - (RUMOUR.t || 0) < 30000) return;
  const near = feltNear(pt.p, RUMOUR_R); if (!near.length) return; RUMOUR.t = Date.now();
  let P = null; try { P = Promise.all(near.map(q => mapNeed(q.p, 0.5))); } catch (e){ return; }
  RUMOUR.busy = true; P.then(() => { RUMOUR.key = pt.id; RUMOUR.t = 0; }, () => {}).then(() => { RUMOUR.busy = false; });
}
// the grounds of a list (feltNear) that go into the season of a species in the month (the month's bit set and the month before's not), the
// nearest first, one line per ground (cod first, then the game's order); with H, only a species the rules let be fished there then
function feltSeasonIn(near, mo, H){
  const pm = (mo + 11) % 12, out = [];
  for (const q of near){ const sp = ['torsk'].concat(PLAYSP).find(k => q.g.sm[k] && ((q.g.sm[k] >> mo) & 1) && !((q.g.sm[k] >> pm) & 1) && (H == null || feltLawful(k, q.p, H))); if (sp) out.push({q, sp}); }
  return out;
}
// the ground near the home harbour with the thinnest stock under 0.62, for the paper's «Tynt fiske på …» (kept for the game hour: the
// paper is read many times a minute by the phone's badge)
function newsThin(hp, day, mo){
  const key = hp.id + ',' + day + ',' + Math.floor(S.t / 60) + ',' + FELTW.gen; if (NEWS_THIN.has(key)) return NEWS_THIN.get(key);
  let g = null, gv = 0.62;
  for (const q of feltNear(hp.p, NEWS_FELT_R)){ const sp = FELTW.jig.find(k => (q.g.sm[k] >> mo) & 1); if (!sp) continue; const v = stockAt(q.p, sp, day * 24 + 12); if (v < gv){ gv = v; g = q; } }
  if (NEWS_THIN.size > 24) NEWS_THIN.clear(); NEWS_THIN.set(key, g); return g;
}
// local news, generated from the same world everyone plays in
const newsHome = () => portById(S.home || HOME0) || PORTS[0];   // (the calm-day story named Gisundet for every home harbour until Ø14 F3)
const dayOf2 = t0 => Math.floor(t0 / 60 / 24);
function newsForDay(day){
  const H0 = day * 24, out = [], mo = gDate(H0).getUTCMonth(), dd = gDate(H0).getUTCDate(), L = (no, en) => ({no, en});
  let mx = 0; for (let k = 0; k < 24; k += 2) mx = Math.max(mx, windAt(H0 + k));
  const pick = (arr) => arr[Math.floor(h2(day, 31) * arr.length) % arr.length];
  if (mx >= 20.8) out.push(pick([[L('Storm på kysten', 'Storm on the coast'), L('Vinden nådde ' + Math.round(mx) + ' m/s, og hele sjarkflåten ble liggende i havn.', 'Winds reached ' + Math.round(mx) + ' m/s and the whole small-boat fleet stayed in port.')], [L('Uvær stengte fjordene', 'Storm closes the fjords'), L('Med ' + Math.round(mx) + ' m/s i kastene var det ingen som gikk ut. Fortøyningene ble sjekket to ganger.', 'With gusts of ' + Math.round(mx) + ' m/s nobody went out. Moorings were checked twice.')]]));
  else if (mx >= 13.9) out.push(pick([[L('Kuling stoppet fisket', 'Gale halts fishing'), L('Mange lot båten ligge etter varsel om kuling. Skippere minner om å sjekke prognosen før man går ut.', 'Many stayed in after a gale warning. Skippers urge everyone to check the forecast before heading out.')], [L('Kulingvarsel på kysten', 'Gale warning on the coast'), L('Meteorologene varslet opp mot ' + Math.round(mx) + ' m/s. Småbåter bør holde seg inne.', 'Forecasters warned of up to ' + Math.round(mx) + ' m/s. Small boats should stay in.')], [L('Tungt vær på bankene', 'Heavy weather on the banks'), L('De som var ute, snudde tidlig. Det er fisk å hente når det løyer.', 'Those who went out turned back early. The fish will still be there when it eases.')]]));
  else if (mx < 7 && h2(day, 33) < 0.6) out.push(pick([[L('Blikkstille og godt fiskevær', 'Flat calm and good fishing weather'), L('Små båter kunne gå helt ut på bankene.', 'Small boats could run all the way out to the banks.')], [L('Speilblank sjø ved ' + newsHome().name, 'Mirror-flat sea off ' + newsHome().name), L('Rolig vær ga travle kaier og mange landinger.', 'Calm weather meant busy quays and plenty of landings.')], [L('Fint vær, fulle mottak', 'Fine weather, busy plants'), L('Mottakene melder om god tilførsel etter flere rolige dager.', 'The fish plants report steady supply after several calm days.')]]));
  const nat0 = out.length;   // the quota and regulation news is the whole coast's (Kystposten's front page, 09h-press.js)
  { const y = yearH(H0), d0 = doyH(H0 + 12), Y = qyAt(H0 + 12), MN = ['januar','februar','mars','april','mai','juni','juli','august','september','oktober','november','desember'], MNe = ['January','February','March','April','May','June','July','August','September','October','November','December'];
    const jun29 = ffStart(y), jun1 = Math.floor((Date.UTC(y, 5, 1) - Date.UTC(y, 0, 1)) / 864e5), dsN = d => { const t = new Date(Date.UTC(y, 0, 1 + d)); return [t.getUTCDate() + '. ' + MN[t.getUTCMonth()], t.getUTCDate() + ' ' + MNe[t.getUTCMonth()]]; };
    // the open group's season as it unfolds (03d-quota.js): the stop a week ahead, the raises and free fishing
    for (const [d, k, v] of Y.log){ if (d !== d0) continue; const O = yearQuota(y).open;
      if (k === 'stop'){ const [dno, den] = dsN(v); out.push([L('Stopp i torskefisket for åpen gruppe om en uke', 'Open-group cod fishing stops in a week'), L('Fiskeridirektoratet regner med at gruppekvoten på ' + fmt(O.Q, 0) + ' tonn snart er fisket, og stopper fisket på maksimalkvotene i åpen gruppe ' + dno + '. Etter det kan hver båt bare fiske resten av den garanterte kvoten.', 'The Directorate expects the group quota of ' + fmt(O.Q, 0) + ' t to be taken soon and stops fishing on the maximum quotas in the open group on ' + den + '. After that each boat may only fish the rest of its guaranteed quota.')]); }
      if (k === 'raise') out.push([L('Maksimalkvotene i åpen gruppe økes', 'Open-group maximum quotas raised'), L('Det er mye igjen av gruppekvoten, og Fiskeridirektoratet øker maksimalkvotene for torsk med ' + fmt(v, 1) + ' tonn per båt.', 'Much of the group quota is left, and the Directorate raises the cod maximum quotas by ' + fmt(v, 1) + ' t a boat.')]);
      if (k === 'free') out.push([L('Fritt fiske i åpen gruppe', 'Free fishing in the open group'), L('Gruppekvoten blir ikke fisket opp i år. Resten av året kan båtene i åpen gruppe fiske torsk uten maksimalkvote.', 'The group quota will not be taken this year. For the rest of the year the open group may fish cod without a maximum quota.')]); }
    if (Y.stop != null && d0 === Y.stop) out.push([L('Maksimalkvotefisket er stoppet', 'Maximum-quota fishing stopped'), L('Fra i dag gjelder bare de garanterte torskekvotene i åpen gruppe.', 'From today only the guaranteed cod quotas apply in the open group.')]);
    // the fresh-fish scheme's changes after the start, and the next year's advice, total quota and regulation
    // (the paper is the whole coast's: a year when the two groups have their own shares, each change is said with its group)
    { const PL = ffPlan(y, 'lukket'), PO = ffPlan(y, 'open'), same = JSON.stringify(PL) === JSON.stringify(PO);
      for (const [acc, P, gn, ge] of same ? [[null, PO, '', '']] : [['lukket', PL, ' i lukket gruppe', ' in the closed group'], ['open', PO, ' i åpen gruppe', ' in the open group']])
        for (const [d, p] of P.slice(1)) if (d === d0) out.push(p ? [L('Ferskfisktillegget' + gn + ' blir ' + Math.round(p * 100) + ' %', 'Fresh-fish allowance' + ge + ' now ' + Math.round(p * 100) + ' %'), L('Fra i dag kan båtene' + gn + ' fiske torsk utenom kvoten tilsvarende ' + Math.round(p * 100) + ' % av det de lander fersk hver uke.', 'From today boats' + ge + ' may fish cod on top of the quota up to ' + Math.round(p * 100) + ' % of what they land fresh each week.')]
          : [L('Ferskfiskordningen' + gn + ' er stoppet', 'Fresh-fish scheme' + ge + ' stopped'), L('Avsetningen til ferskfiskordningen er tatt, og torsk utover kvoten blir inndratt resten av året.', 'The share set aside for the scheme is taken, and cod beyond the quota is confiscated for the rest of the year.')]); }
    const ny = y + 1, nT = stockYear('torsk', ny), oT = stockYear('torsk', y), pc = (a, b) => (a >= b ? '+' : '−') + Math.abs(Math.round((a / b - 1) * 100)) + ' %';
    if (d0 === doyOf(y, 6, 26)) out.push([L('Kvoteråd for ' + ny + ': ' + fmt(nT.adv, 0) + ' tonn skrei', 'Advice for ' + ny + ': ' + fmt(nT.adv, 0) + ' t of skrei'), L('Havforskerne anbefaler en totalkvote på ' + fmt(nT.adv, 0) + ' tonn nordøstarktisk torsk neste år (' + pc(nT.adv, oT.tac) + ' mot i år). Gytebestanden er anslått til ' + fmt(nT.ssb, 0) + ' tonn.', 'The scientists advise a total quota of ' + fmt(nT.adv, 0) + ' t of Northeast Arctic cod next year (' + pc(nT.adv, oT.tac) + ' on this year). The spawning stock is put at ' + fmt(nT.ssb, 0) + ' t.')]);
    if (d0 === doyOf(y, 10, 17)) out.push([L('Totalkvoten for torsk ' + ny + ' er satt', 'The cod total quota for ' + ny + ' is set'), L('Den norsk-russiske fiskerikommisjonen ble enige om ' + fmt(nT.tac, 0) + ' tonn torsk for ' + ny + ', mot ' + fmt(oT.tac, 0) + ' tonn i år.', 'The Norwegian-Russian fisheries commission agreed on ' + fmt(nT.tac, 0) + ' t of cod for ' + ny + ', against ' + fmt(oT.tac, 0) + ' t this year.')]);
    if (d0 === doyOf(y, 12, 19)){ const O = yearQuota(ny).open; out.push([L('Reguleringen for ' + ny + ' er klar', 'The regulation for ' + ny + ' is out'), L('Åpen gruppe får ' + fmt(O.Q, 0) + ' tonn torsk. Maksimalkvotene blir ' + O.max.map(v => fmt(v, 1)).join(' / ') + ' tonn og de garanterte ' + O.guar.map(v => fmt(v, 1)).join(' / ') + ' tonn (under 8 m / 8–9,99 m / 10 m og over).', 'The open group gets ' + fmt(O.Q, 0) + ' t of cod. The maximum quotas will be ' + O.max.map(v => fmt(v, 1)).join(' / ') + ' t and the guaranteed ' + O.guar.map(v => fmt(v, 1)).join(' / ') + ' t (under 8 m / 8–9.99 m / 10 m and over).')]); }
    if (d0 === jun29) out.push([L('Ferskfiskordningen er i gang', 'The fresh-fish scheme has started'), L('Fra i dag kan båtene fiske torsk utenom kvoten tilsvarende 20 % av det de lander fersk hver uke.', 'From today boats can fish cod on top of the quota, up to 20% of what they land fresh each week.')]);
    // the Greenland halibut's direct fishery (03d-quota.js bkSeason): the opening, the stop three days ahead and the stop day; the advice
    // and the total quota with the cod's (STOCK.blakveite)
    { const s = bkSeason(y), od = doyH(s.open), nd = doyH(s.notice), sd = doyH(s.stop), Q = bkGroup(y), mx = [10, 15, 25].map(l => fmt(bkMax(l, y) / 1000, 1)).join(' / ');
      if (d0 === od) out.push([L('Blåkveitefisket er i gang', 'The Greenland halibut fishery is open'), L('Direktefisket etter blåkveite for kystflåten under 28 meter åpnet i natt. Gruppekvoten er ' + fmt(Q, 0) + ' tonn, og maksimalkvotene er ' + mx + ' tonn (under 14 m / 14–19,99 m / 20–27,99 m). Fisket går med line og garn på eggakanten fra Lofoten og nordover, krever blad B og stoppes når gruppekvoten er tatt.', 'The direct fishery for Greenland halibut opened last night for the coastal fleet under 28 m. The group quota is ' + fmt(Q, 0) + ' t and the maximum quotas ' + mx + ' t (under 14 m / 14–19.99 m / 20–27.99 m). It is fished with line and nets on the shelf edge from Lofoten northwards, takes blad B and stops when the group quota is taken.')]);
      if (d0 === nd){ const [dno, den] = dsN(sd); out.push([L('Blåkveitefisket stopper ' + dno, 'The Greenland halibut fishery stops ' + den), L('Fiskeridirektoratet regner med at gruppekvoten på ' + fmt(Q, 0) + ' tonn snart er tatt, og stopper direktefisket etter blåkveite ' + dno + '. Redskapen skal være på land innen da. Etter det er blåkveite bare lov som bifangst.', 'The Directorate reckons the group quota of ' + fmt(Q, 0) + ' t will soon be taken and stops the direct fishery for Greenland halibut on ' + den + '. The gear must be ashore by then. After that it is bycatch only.')]); }
      if (d0 === sd) out.push([L('Blåkveitefisket er stoppet', 'The Greenland halibut fishery has stopped'), L('Gruppekvoten ble tatt på ' + s.days + ' dager. Fra i dag er blåkveite bare lov som bifangst, høyst 7 % av ukas landinger, og det trekkes fra maksimalkvoten.', 'The group quota was taken in ' + s.days + ' days. From today Greenland halibut is bycatch only, at most 7 % of a week’s landings, counted against the maximum quota.')]);
      const nB = stockYear('blakveite', ny), oB = stockYear('blakveite', y), P = STOCK.blakveite, low = nB.ssb < P.Bpa ? L(', under føre-var-nivået på ' + fmt(P.Bpa, 0) + ' tonn', ', below the precautionary level of ' + fmt(P.Bpa, 0) + ' t') : L('', '');
      if (d0 === doyOf(y, 6, 26)) out.push([L('Kvoteråd for ' + ny + ': ' + fmt(nB.adv, 0) + ' tonn blåkveite', 'Advice for ' + ny + ': ' + fmt(nB.adv, 0) + ' t of Greenland halibut'), L('Havforskerne anbefaler at fangsten av nordøstarktisk blåkveite ikke overstiger ' + fmt(nB.adv, 0) + ' tonn neste år (' + pc(nB.adv, oB.tac) + ' mot årets totalkvote). Gytebestanden av hunnfisk er anslått til ' + fmt(nB.ssb, 0) + ' tonn' + low.no + '.', 'The scientists advise that the catch of Northeast Arctic Greenland halibut should not exceed ' + fmt(nB.adv, 0) + ' t next year (' + pc(nB.adv, oB.tac) + ' against this year’s total quota). The female spawning stock is put at ' + fmt(nB.ssb, 0) + ' t' + low.en + '.')]);
      if (d0 === doyOf(y, 10, 17)) out.push([L('Totalkvoten for blåkveite ' + ny + ' er satt', 'The Greenland halibut total quota for ' + ny + ' is set'), L('Fiskerikommisjonen ble enige om ' + fmt(nB.tac, 0) + ' tonn blåkveite for ' + ny + ', mot ' + fmt(oB.tac, 0) + ' tonn i år. Kystflåten under 28 meter får rundt ' + fmt(bkGroup(ny), 0) + ' tonn i direktefisket.', 'The fisheries commission agreed on ' + fmt(nB.tac, 0) + ' t of Greenland halibut for ' + ny + ', against ' + fmt(oB.tac, 0) + ' t this year. The coastal fleet under 28 m gets about ' + fmt(bkGroup(ny), 0) + ' t in the direct fishery.')]); }
    const dec20 = Math.floor((Date.UTC(y, 11, 20) - Date.UTC(y, 0, 1)) / 864e5), apr21 = Math.floor((Date.UTC(y, 3, 21) - Date.UTC(y, 0, 1)) / 864e5);
    if (d0 === dec20) out.push([L('Kveita er fredet fra i dag', 'Halibut closed from today'), L('Fram til og med 20. april er det forbudt å fiske kveite nord for 62° N. Levende kveite skal slippes med én gang.', 'Until 20 April it is forbidden to fish halibut north of 62° N. Live halibut must be released at once.')]);
    if (d0 === apr21) out.push([L('Kveitefisket er åpent igjen', 'Halibut fishing open again'), L('Fredningen er over. Husk minstemålet på 84 cm og at kveite over 200 cm skal slippes.', 'The closed season is over. Remember the 84 cm minimum size and that halibut over 200 cm must be released.')]);
    if (d0 === jun1) out.push([L('Uerfisket åpner for juksa', 'Redfish opens for jigs'), L('Fra 1. juni til 31. august kan båter under 15 meter fiske uer med juksa. Resten av året er uer bare tillatt som bifangst.', 'From 1 June to 31 August boats under 15 m may fish redfish with jigs. The rest of the year redfish is only allowed as bycatch.')]); }
  const nat1 = out.length;
  if (supplyFactor(H0 + 7) >= 1.025) out.push([L('Uværet ga toppris på fisken', 'Bad weather sends fish prices up'), L('Få båter har kommet seg ut, og mottakene betaler godt for fisken som kommer inn.', 'Few boats have made it out, and the plants are paying well for what comes in.')]);
  const p1 = avgPrice('torsk', H0, 1), p0 = avgPrice('torsk', H0 - 72, 1), ch = (p1 / p0 - 1) * 100;
  if (Math.abs(ch) > 4) out.push([L('Torskeprisen ' + (ch > 0 ? 'stiger' : 'faller'), 'Cod price ' + (ch > 0 ? 'rises' : 'falls')), L('Snittprisen for torsk hos mottakene er ' + Math.round(p1) + ' kr/kg, ' + (ch > 0 ? 'opp' : 'ned') + ' ' + Math.abs(Math.round(ch)) + ' % på tre dager.', 'The average cod price at the plants is NOK ' + Math.round(p1) + '/kg, ' + (ch > 0 ? 'up' : 'down') + ' ' + Math.abs(Math.round(ch)) + '% in three days.')]);
  // the news is from where you fish: the home harbour and the plants nearest it
  const hp = portById(S.home || HOME0) || PORTS[0], hn = hp.name, np = plantsNear(hp.p, 2).map(x => x.pt.name), atSenja = dist(hp.p, (portById('finnsnes') || hp).p) < 80;
  // the fishing grounds near the home harbour (Ø14 F3, 11.11.2026: Fiskeridirektoratet's grounds along the whole coast, not Senja's four):
  // thin fishing on one of them every third day, and at most one story a week when a ground goes into its season. Never how much fish
  // stands there (V4), and no push.
  { if (day % 3 === 0 && S && S.stock){ const g = newsThin(hp, day, mo), pa = g && feltPa(g.n);
      if (g) out.push([L('Tynt fiske ' + pa.no, 'Poor fishing ' + pa.en), L('Mange båter har fisket hardt her, og fangstene faller. Flere prøver seg på nye plasser.', 'Many boats have fished hard here and catches are falling. Several are trying new spots.')]); }
    if (dd % 7 === 1 && dd < 29){ const e = feltSeasonIn(feltNear(hp.p, NEWS_FELT_R), mo, H0 + 12)[(dd - 1) / 7];
      if (e){ const sn = SPECIES[e.sp], pa = feltPa(e.q.n), skrei = e.sp === 'torsk' && mo < 4 && !feltDesc(e.q.n) && natLL(e.q.f).lat > 62;
        out.push(skrei ? [L('Skreia er kommet til ' + e.q.n, 'The skrei has come to ' + e.q.n), L('Fiskerne er tilbake ' + pa.no + '. Fra denne måneden pleier det å fiskes torsk der, etter Fiskeridirektoratets kart over fiskeplassene.', 'The fishermen are back ' + pa.en + '. From this month cod is usually fished there, by the Directorate of Fisheries’ chart of the fishing grounds.')]
          : [L('Sesongen for ' + sn.no.toLowerCase() + ' er i gang ' + pa.no, 'The ' + sn.en.toLowerCase() + ' season has begun ' + pa.en), L('Fra denne måneden pleier fiskerne å fiske ' + sn.no.toLowerCase() + ' ' + pa.no + ', etter Fiskeridirektoratets kart over fiskeplassene.', 'From this month the fishermen usually fish ' + sn.en.toLowerCase() + ' ' + pa.en + ', by the Directorate of Fisheries’ chart of the fishing grounds.')]); } } }
  const SEAS = [
    [L('Skreia er på vei inn', 'The skrei is coming in'), L('De første skreifangstene er landet. Sesongen tar seg opp utover måneden.', 'The first spawning cod has been landed. The season picks up through the month.')],
    [L('Skreia står på bankene', 'Spawning cod on the banks'), L('Skreisesongen er i gang, og det meldes om god fangst på juksa utenfor ' + hn + '.', 'The skrei season is on, with good catches on jigs off ' + hn + '.')],
    [L('Travle dager på mottakene', 'Busy days at the fish plants'), L('Mottakene i ' + (np.join(' og ') || hn) + ' kjører dobbeltskift i høysesongen for skrei.', 'The plants in ' + (np.join(' and ') || hn) + ' are running double shifts at the peak of the skrei season.')],
    [L('Skreia er på vei ut', 'The skrei is heading out'), L('Fisket avtar etter en god vintersesong. Hysa tar over på bankene.', 'Catches are tapering off after a good winter season. Haddock takes over on the banks.')],
    [L('Rognkjeksen er inne', 'Lumpfish close to shore'), L('Våren gir rognkjeks på grunna og lyse netter på feltet.', 'Spring brings lumpfish to the shallows and light nights on the grounds.')],
    [L('Midnattssol og sei', 'Midnight sun and saithe'), L('Seien står i strømmen ved nesene, og sommerfisket er i gang.', 'Saithe gather in the currents off the headlands and the summer fishery is under way.')],
    [L('Fellesferie på sjøen', 'Holiday season at sea'), L('Mange fritidsbåter i sundene. Hold god utkikk.', 'Lots of leisure boats in the sounds. Keep a good lookout.')],
    [L('Seien står tett i fjordene', 'Saithe packed in the fjords'), L('Sjarkene melder om fine kast med sei på vei inn fjorden.', 'Small boats report good saithe catches at the mouth of the fjord.')],
    [L('Hysa biter på bankene', 'Haddock biting on the banks'), L('Høsten gir hyse på litt dypere vann. Juksamaskinene går varme.', 'Autumn brings haddock in slightly deeper water. The jigging reels are working hard.')],
    [L('Silda er på vei inn', 'Herring moving in'), L('Fiskere melder om sild i fjordene. Hvalen følger ofte etter.', 'Fishermen report herring in the fjords. Whales usually follow.')],
    [L('Hvalen er tilbake', 'The whales are back'), L('Spekkhogger og knølhval er observert på sildefeltene. Hold god avstand og lav fart.', 'Orcas and humpbacks have been seen on the herring grounds. Keep your distance and slow down.')],
    [L('Mørketid og julefiske', 'Polar night and Christmas fishing'), L('Korte dager, men torsken biter. Husk lanterner og god kurs i mørket.', 'Short days, but the cod are biting. Mind your lights and your course in the dark.')]];
  if (day % 5 === 1 || (out.length === 0 && day % 10 === 6)) out.push(SEAS[mo]);
  if (mo === 4 && dd === 1 && atSenja) out.push([L('Fergesambandet er åpnet', 'Summer ferry open'), L('MF Senjasund går igjen mellom Botnhamn og Brensholmen hver halvannen time.', 'MF Senjasund is back on the Botnhamn - Brensholmen route every ninety minutes.')]);
  const w = weekOf(H0); if (gDate(H0).getUTCDay() === 1 && w > 0){ const top = toplist(w - 1)[0]; out.push([L('Ukas toppfisker: ' + top.name, 'Top boat of the week: ' + top.name), L(top.name + ' fra ' + top.port + ' landet ' + top.kg.toLocaleString('nb-NO') + ' kg forrige uke.', top.name + ' from ' + top.port + ' landed ' + top.kg.toLocaleString('en-GB') + ' kg last week.')]); }
  for (const ic of (S && S.incidents || []).filter(x => dayOf2(x.t) === day)) if (ic.k === 'aground') out.push([L('«' + ic.boat + '» gikk på grunn ' + ic.no, '«' + ic.boat + '» ran aground ' + ic.en), L('Skipperen måtte tilkalle redningsskøyta. Ingen kom til skade, men båten er slept til kai og må på verksted.', 'The skipper had to call the rescue boat. Nobody was hurt, but the boat has been towed in and needs repairs.')]);
  const mine = myKg(H0, H0 + 24); if (mine >= 150) out.push([L((S.company || 'Finnsnes-skipper') + ' med fin landing', (S.company || 'Finnsnes skipper') + ' lands a good catch'), L('Det ble levert ' + Math.round(mine) + ' kg i løpet av dagen.', Math.round(mine) + ' kg was landed during the day.')]);
  for (const x of seasonNews(day)) out.push(x);   // the seasons and the skrei festival (09c-seasons.js)
  for (const q of (S && S.turer && S.turer.press) || []) if (Math.floor(q.t / 1440) === day) out.push([L(q.h[0], q.h[1]), L(q.b[0], q.b[1]), q.id]);   // the player's lighthouse pictures (09g-turer.js)
  return out.map((a, i) => ({day, h:a[0], b:a[1], img:a[2] != null ? a[2] : null, nat:i >= nat0 && i < nat1}));
}

// ---- standing operations plan: a hired skipper runs a saved route on set days, lands the catch and restocks ----
const OPS_DAYS_NO = ['Ma', 'Ti', 'On', 'To', 'Fr', 'Lø', 'Sø'], OPS_DAYS_EN = ['Mo', 'Tu', 'We', 'Th', 'Fr', 'Sa', 'Su'];
function autoRestock(){
  // only what the harbour sells: ice down the plant's chute (where she lies at the plant's quay), then fuel at the bunker quay,
  // which takes her over there and runs the pump
  const b = S.boat, pt = portById(b.port) || {};
  if (pt.ice && catchIce() && berthKind(b) === 'main'){ const kg = Math.max(0, BOAT.iceCap - b.ice), c = kg * PRICE.ice; if (kg > 0 && c <= spendable()){ b.ice += kg; book('is', -c, 'Is fra isrenna', 'Ice from the chute'); iceChute(kg); } }
  if (pt.fuel && BOAT.fuelCap - b.fuel > 0.5 && spendable() > 0) startFueling(true);
  if (!b.gear && PRICE.gear <= spendable()){ b.gear = true; book('redskap', -PRICE.gear, 'Håndjuksa', 'Hand jig'); tripAdd(b, 'jigKr', PRICE.gear); }
}
function depart(){
  vesselWake();   // (at rest after a fault, 03-simulation.js vesselTry: the engine never comes here with her, so it is the player)
  const b = S.boat;
  // put out for sale at Kystmegleren (B1, core/09k-market.js): she lies at the yard until the sale is over
  // (KM3: with her right or a structure quota out in the quota market she lies in port the same way, b.sale.km)
  if (b.sale && b.sale.km){ if (S.plan) S.plan = null; log('«' + S.boatName + '» har ' + (b.sale.km === 'struct' ? 'en strukturkvote' : 'hjemmelen') + ' til salgs i Kvotemarkedet og kan ikke gå ut før salget er over.', 'The «' + S.boatName + '» has ' + (b.sale.km === 'struct' ? 'a structure quota' : 'her right') + ' for sale in the quota market and cannot go out until the sale is over.'); return false; }
  if (b.sale){ if (S.plan) S.plan = null; log('«' + S.boatName + '» ligger til salgs hos Kystmegleren og kan ikke gå ut før salget er over.', 'The «' + S.boatName + '» is for sale at Kystmegleren and cannot go out until the sale is over.'); return false; }
  // the passive boat of a quota cooperation neither fishes nor lands while it lasts (§ 31; core/03d-quota.js lentOn): she lies in port
  if (lentOn(S.lic, yearH(S.t / 60))){ if (S.plan) S.plan = null; log('«' + S.boatName + '» har kvoten sin i kvotesamarbeid og kan ikke gå ut så lenge det varer (' + COOP.law + '). Avslutt samarbeidet i Fiskarlag-appen for å fiske selv.', 'The «' + S.boatName + '» has her quota in a quota cooperation and cannot go out while it lasts (' + COOP.law + '). End it in the Fiskarlag app to fish yourself.'); return false; }
  // A plotted route booked for later must still fit before casting off, buying provisions or starting a race.
  if (S.plan && S.plan.b2 && S.plan.b2.plot && S.plan.depAt != null && !(S.t - STYR.found.get(S.plan.b2) <= 3) && !styrDue(S.plan, b)) return false;
  b.windArm = false; if (b.anch) weighAnchor(true);
  if (b.landQ && !(S.plan && S.plan.depAt)) landQueueEnd();   // she leaves the queue at the plant (K2); a plan waits for her turn instead (portBusy)   // armed again once the wind is under the turn-back limit (05-vessels.js)
  // the lines stay on until the catch is landed; the plan leaves when it is done
  if (b.status === 'port' && portBusy(b)){ if (S.plan){ S.plan.depAt = portBusy(b) + 1; log('Går når arbeidet på kaia er ferdig, kl. ' + hm(S.plan.depAt / 60) + '.', 'Leaving when the work at the quay is done, at ' + hm(S.plan.depAt / 60) + '.'); } return false; }
  // without you aboard, the vessel needs crew of its own
  if (!meAboard() && !crewAboard().length && !lagOf()){ S.plan = null; log('Båten har ikke mannskap og kan ikke gå ut uten deg om bord.', 'The boat has no crew and cannot go out without you aboard.'); return false; }
  // (Autonav 2.0 behind #autonav2: her way is found and checked before anything of the departure is booked, and till it is she lies at the quay; 17d-styr.js styrFirst)
  if (b.status === 'port' && S.plan && !styrFirst(S.plan, b)) return false;
  // in the open group the owner must be the master aboard: with you aboard the trip is yours, also when it follows the standing plan,
  // and the hired skipper is ordinary crew on it
  S.tripOwner = meAboard();
  if (b.status === 'port' && S.rest) restEnd();   // down from the naust or the rorbu and aboard (15-energy.js)
  // those given time off sit this trip out: the landing after it brings them back (ui/08-actions.js sell)
  if (b.status === 'port') for (const c of S.crew) if (c.off) c.offTrip = true;
  if (b.status === 'port') provFill();   // an ocean vessel's stores filled by the chandler as she casts off (04-crew.js, H2b)
  if (b.status === 'port') lopDepart();   // from the start of the race the clock begins (09o-kapplop.js)
  if (b.status === 'port'){ S.stats.trips++; log('Kastet loss fra ' + portById(b.port).name + '.', 'Cast off from ' + portById(b.port).name + '.'); if (S.tripOwner) loreDepart(); tatTripStart(); }
  if (access() === 'none' && !(S.plan && S.plan.ops && !S.tripOwner) && !(S.target === 'kveite' && b.kgear)) log('Båten har ikke adgang til å fiske torsk, hyse og sei. De kan bare være bifangst, høyst 10 % av landingen.', 'The boat has no access to fish cod, haddock and saithe. They can only be bycatch, at most 10% of the landing.');
  S.tripBuff = null; S.prep = {};
  if (S.plan) S.plan.depAt = null;
  if (S.plan && vSeen() && typeof DSB_ERRTRAP !== 'undefined') DSB_ERRTRAP.spor('autonav-start');   // (steg 260 FS3: the trace, errtrap.js)
  // from the quay the lines come in first; the boat moves when they are aboard
  if (b.status === 'port'){ b.status = 'unmooring'; b.castUntil = S.t + CAST_MIN; } else { b.status = 'sailing'; b.port = null; }
  turDepart();   // when she will be there, and a word about the trip (09g-turer.js)
  return true;
}
// jobs: yard service, fitting equipment (the old «Klargjøring til neste tur» jobs, 'prep', were taken out 08.10.2026: the gear's own wear and service replace them)
// a yard job on the hull (the engine, the hold, a rebuild, the propeller) that is no longer for this boat: she was traded in while it waited
// (j.ty, the type it was ordered for; the yard's work is the hull's, OPP3, Jonas 12.11.2026: «A»), or its step is no longer the next.
// The yard pays back what was paid (j.kr; a job from before has none, and an old one without j.ty is fitted as before)
function yardStale(j, b){
  if (j.ty && j.ty !== b.type) return true;
  if (j.kind === 'eng') return VESSELS[b.type].outboard || (b.engLv || 0) !== j.lv - 1;
  if (j.kind === 'hold') return (b.holdLv || 0) !== j.lv - 1;
  if (j.kind === 'upg') return !UPGS[j.u] || upgLv(b, j.u) !== j.lv - 1 || !UPGS[j.u].fit(VESSELS[b.type]);
  if (j.kind === 'prop') return !propFits(VESSELS[b.type]) || propLvOf(b) !== j.lv - 1;
  return false;
}
function finishJob(j){
  const b = S.boat;
  if (['eng', 'hold', 'upg', 'prop'].includes(j.kind) && (j.ty || j.kind === 'prop') && yardStale(j, b)){ const back = j.kr || 0; if (back > 0) book('verft', back, 'Tilbakebetalt: ' + (j.no || ''), 'Paid back: ' + (j.en || ''));
    log((j.no || 'Jobben') + ' passer ikke denne båten lenger. Verftet betalte tilbake ' + kr(back) + '.', (j.en || 'The job') + ' no longer suits this vessel. The yard paid back ' + kr(back) + '.'); return; }
  if (j.kind === 'svc'){ b.svcAt = b.engH || 0; S.svcTold = false; log('Service på motoren er ferdig.', 'The engine service is done.'); turMechanic(); }
  else if (j.kind === 'fit'){ const E = EQUIP[j.k];
    // the boat may have been traded for one the equipment does not suit while it waited: the yard pays back
    // (j.kr: what was paid for it, OPP2: a reel bought at a tier costs more than EQUIP's price; an older job has only the price)
    if (!equipFits(j.k, b.type)){ const back = j.kr || E.price; book('redskap', back, 'Tilbakebetalt: ' + E.name.no, 'Paid back: ' + E.name.en); log(E.name.no + ' passer ikke denne båten. Verkstedet betalte tilbake ' + kr(back) + '.', E.name.en + ' does not suit this vessel. The yard paid back ' + kr(back) + '.'); }
    // (a reel more than she has places for, bought before buyGate counted the ones being fitted, tilbakemelding 377: paid back)
    else if (E.multi && (S.equip[j.k] || 0) >= ((VESSELS[b.type] || {}).jukseMax || 0)){ const back = j.kr || E.price; book('redskap', back, 'Tilbakebetalt: ' + E.name.no, 'Paid back: ' + E.name.en); log('Båten har ikke plass til flere. ' + E.name.no + ' er betalt tilbake med ' + Math.round(back) + ' kr.', 'The boat has no room for more. The ' + E.name.en + ' was paid back, NOK ' + Math.round(back) + '.'); }
    else { if (E.multi) S.equip[j.k] = (S.equip[j.k] || 0) + 1; else S.equip[j.k] = true; applyVessel(); log('Montert: ' + E.name.no + '.', 'Fitted: ' + E.name.en + '.'); if (hooks.onEquip) hooks.onEquip(); } }
  else if (j.kind === 'repair'){ if (typeof hullMended === 'function') hullMended(j); else b.damage = 0; log('Skroget er reparert.', 'The hull is repaired.'); }
  else if (j.kind === 'eng'){ b.engLv = j.lv; applyVessel(); log('Ny motor montert: ' + BOAT.hp + ' hk, ' + fmt(BOAT.vmax, 1) + ' knop.', 'New engine fitted: ' + BOAT.hp + ' hp, ' + fmt(BOAT.vmax, 1) + ' knots.'); }
  // the propeller (OPP3); a job for another boat or a step no longer the next was paid back above (yardStale)
  else if (j.kind === 'prop'){ b.propLv = j.lv; applyVessel(); const st = PROPUP[j.lv - 1]; log('Ny propell montert, trinn ' + j.lv + ': ' + st.no.toLowerCase() + '. Toppfart ' + fmt(BOAT.vmax, 1) + ' knop.', 'New propeller fitted, step ' + j.lv + ': ' + st.en.toLowerCase() + '. Top speed ' + fmt(BOAT.vmax, 1) + ' knots.'); }
  else if (j.kind === 'hull'){ b.foul = 0; log('Skroget er renset på slipp.', 'The hull is cleaned on the slip.'); }
  else if (j.kind === 'upg'){ b.upg = Object.assign({}, b.upg, {[j.u]:j.lv}); applyVessel(); const st = UPGS[j.u].steps[j.lv - 1]; log('Ombygd: ' + st.no + '.', 'Rebuilt: ' + st.en + '.'); }
  else if (j.kind === 'hold'){ b.holdLv = j.lv; applyVessel(); if (BOAT.karN) log('Plass til ett fiskekar til: ' + BOAT.karN + ' kar, ' + fmt(BOAT.holdCap, 0) + ' kg.', 'Room for one more fish tub: ' + BOAT.karN + ' tubs, ' + fmt(BOAT.holdCap, 0) + ' kg.'); else log('Lasterommet er bygd om: ' + fmt(BOAT.holdCap, 0) + ' kg.', 'The hold is rebuilt: ' + fmt(BOAT.holdCap, 0) + ' kg.'); }
  else if (gearJob(j)){}
  else if (j.kind === 'prep') return;   // a job from an old save: nothing to do
  // the crew works aboard, in port or at sea (tilbakemelding #59)
  msg(crewJob(j) ? (S.lang === 'no' ? 'Om bord' : 'Aboard') : 'Verkstedet', (j.no || '') + ' er ferdig.', (j.en || '') + ' is done.');
}
// The yard's jobs (fitting, service, the slip, the hold, the engine, repairs) take 30 real minutes each, whatever they are, and run all at
// once (Jonas 05.10.2026: «Montering av utstyr og vedlikehold skal ta 30 ekte minutter, og man kan gjøre flere oppgaver samtidig»): 30
// minutes at GAME_RATE game minutes a minute. Servicing the engine yourself (self) is cheaper and takes twice as long. The work on the
// quay (rigging, baiting, mending) keeps its own hours, also side by side.
const YARD_H = 30 * GAME_RATE / 60, YARD_KINDS = ['fit', 'svc', 'hull', 'hold', 'eng', 'prop', 'upg', 'repair'];
const YARD_NOW_NOK = 19;
// «Ferdig nå» is offered only while a yard job has this many game minutes left (5 real minutes): with a minute left it was offered, the job
// finished during the payment and the purchase finished nothing (the review 07.11.2026); one that still comes to nothing is kept as a
// credit (S.yardCredit) that finishes the next yard job at once (05-vessels.js vesselStep)
const YARD_NOW_MIN = 30;   // the yard's work done at once, for real money (Jonas 05.10.2026; ui/05-phone.js «Ferdig nå»)
function fitHours(k){ return YARD_H; }
// a job with no length would never finish and would keep the boat in port for good; a yard job from before (when they took 2 to 16
// hours) takes the yard's time now, also one already running
function jobOk(j){
  if (YARD_KINDS.includes(j.kind)){ j.h = j.self ? 2 * YARD_H : YARD_H; if (j.until != null && j.until > S.t + j.h * 60) j.until = S.t + j.h * 60; }
  if (!(j.h > 0)) j.h = 2; if (j.until != null && !Number.isFinite(j.until)) j.until = null; return j; }
// every job starts when it is ordered (or when the boat comes into port), side by side
// (a crew job's work is fixed now, for the hands aboard: then it goes at the pace of those on it, core/13-work.js jobW, jobMinute)
function queueJob(j){ S.jobs = S.jobs || []; if (S.jobs.length >= 6) return false; S.jobs.forEach(jobOk); jobOk(j); S.jobs.push(j); if (S.boat.status === 'port' || (crewJob(j) && seaWork())) j.until = S.t + j.h * 60; if (crewJob(j)) jobW(j); return true; }
// true when everything queued is the crew's own work (baiting, mending, hooks) and not the yard's: the labels then say so
const jobsCrewOnly = () => !!(S.jobs && S.jobs.length) && S.jobs.every(crewJob);
const jobsFreight = () => !!(S.jobs && S.jobs.length) && (S.jobs.some(j => !jobHeld(j)) ? S.jobs.filter(j => !jobHeld(j)) : S.jobs).every(j => j.kind === 'last');   // (a crew job on pause beside the freight: the freight is what holds her, Mannskapsstyring S2; only freight going aboard or ashore, 09g-turer.js cargoJob)
// a crew job on pause (j.hold, Mannskapsstyring S2, #883): nobody takes it (core/13-work.js jobsOpen), its countdown stands, and it does
// not hold her at the quay (the recommendation in the plan's S2: you paused it yourself, so it waits for you, not the boat for it). Only the
// crew's own jobs on the gear; the yard's and the freight cannot be paused
const jobHeld = j => !!(j && j.hold) && crewJob(j) && j.kind !== 'last';
const jobsLive = () => (S.jobs || []).filter(j => !jobHeld(j));
function jobsDone(){ if (!S.jobs || !S.jobs.length) return null; let m = null; for (const j of S.jobs) if (j.until != null && !jobHeld(j)) m = Math.max(m || 0, j.until); return m; }

// in a wind over the turn-back limit the boat goes by Autonav to the nearest quay (S.settings.autoTo 'near', the default; Jonas
// 08.10.2026: «båten går til nærmeste kai om været blir for dårlig i stedet for å returnere»), or home the way she came ('home').
// She lies still while the way is found; the three nearest places are tried, and found none, she goes home the way she came.
// Each boat of the fleet has her own search (SHELTER.run, by her id: {tok, t}, t the real time it began): two that turned in the same
// minute shared one flag till 22.12.2026, and the first lay on in the sea. S.shelter says only that one runs (06d-plan-felles.js shelterBusy).
const SHELTER = {tries:5, n:0, run:new Map()};
function shelterReturn(W, hsOver){
  // (a plan boat lying at sea between its trips, at anchor or by her gear, has no route: the way is the plan's trip, else the engine
  // holds the plan as taken over, drTook, and with the game closed she lay at the quay out of the plan; tilbakemelding #1005)
  const b = S.boat, from = {x:b.pos.x, y:b.pos.y}, vid = S.cur, tok = ++SHELTER.n, speed = S.plan ? S.plan.speed : S.draftSpeed, ops = S.plan ? !!S.plan.ops : !!(typeof plan2Ops === 'function' && (o => o && o.on && !o.held)(plan2Ops()) && !plan2HandJig());
  const why = hsOver ? ['Sjøen økte til ' + hsOver.toFixed(1).replace('.', ',') + ' m', 'The sea rose to ' + hsOver.toFixed(1) + ' m'] : ['Vinden økte til ' + W.toFixed(1).replace('.', ',') + ' m/s', 'Wind rose to ' + W.toFixed(1) + ' m/s'];
  if (b.gop) gopAbort('return');
  S.plan = null; b.status = 'idle'; b.v = 0; b.fishUntil = null; S.shelter = {tok, W}; SHELTER.run.set(vid, {tok, t:Date.now()});
  const cand = PORTS.filter(q => !q.rorbu).map(q => [q, dist(q.p, from)]).sort((x, y) => x[1] - y[1]).slice(0, SHELTER.tries);
  const bound = fn => { const v = typeof vesselById === 'function' ? vesselById(vid) : null; if (v && v.id !== S.cur) onVessel(v, fn); else fn(); };
  // the answer is hers while she still lies idle and waits for this search; used or not, her search is over with it
  const mine = () => { const r = SHELTER.run.get(vid); return !!r && r.tok === tok; };
  const still = () => { if (!mine()) return false; SHELTER.run.delete(vid); if (!SHELTER.run.size) S.shelter = null; return !S.plan && S.boat.status === 'idle'; };
  (async () => {
    // the shortest way, not the first found (H1b R8, 05.11.2026: from Sentralbanken the nearest quay by the straight line was Longyearbyen,
    // 481 nm round Sørkapp, and Vardø about 340): the next candidates are tried while their straight line is shorter than the best way
    let best = null;
    for (const [q, d] of cand){
      if (best && d >= best.km) break;
      let res = null; try { res = await autoVei(from, {x:q.p.x, y:q.p.y}, null, q.id, {quick:true}); } catch (e){ console.error(e); }
      if (res && !res.why && res.wps && res.wps.length){ let km = 0, a = from; for (const w of res.wps){ km += dist(a, w); a = w; } if (!best || km < best.km) best = {q, res, km}; }
    }
    if (best){ const {q, res} = best;
      bound(() => { if (!still()) return;
        const wps = res.wps.map((w, i) => i === res.wps.length - 1 ? {x:q.p.x, y:q.p.y, port:q.id, fish:0} : {x:w.x, y:w.y, port:null, fish:0, leia:true});
        S.plan = {wps, idx:0, speed, returning:true, unsafe:wps.map(() => false), ops}; S.boat.status = 'sailing';
        log(why[0] + '. Autonav tar båten til nærmeste kai, ' + q.name + '.', why[1] + '. Autonav takes the boat to the nearest quay, ' + q.name + '.'); }); return;
    }
    bound(() => { if (!still()) return; startReturn(true, W, true, hsOver, ops); });
  })();
}
function startReturn(auto, W, home, hsOver, opsKeep){
  // the plan's trips always take the nearest quay (the plan has its own limits); the player's own trips follow the setting
  const ops = opsKeep != null ? opsKeep : S.plan ? !!S.plan.ops : !!(typeof plan2Ops === 'function' && (o => o && o.on && !o.held)(plan2Ops()) && !plan2HandJig());   // (the plan's boat lying at sea: shelterReturn)
  if (auto && !home && ops && S.plan && S.plan.p2 && plan2Shelter(W, hsOver)) return;   // Driftsplan 2: shelter on the kept legs, no search (06h-plan2-engine.js)
  if (auto && !home && (ops || S.settings.autoTo !== 'home')){ shelterReturn(W, hsOver); return; }
  const b = S.boat, tr = S.trail.slice().reverse(), wps = [];
  if (b.gop) gopAbort('return');
  if (!auto) loreTurnBack();
  for (const t of tr){
    if (!t.port && dist(t, b.pos) < 0.01) continue;
    wps.push({x:t.x, y:t.y, port:t.port || null, fish:0});
    if (t.port) break;
  }
  if (!wps.length || !wps[wps.length - 1].port){ const np = nearestPort(b.pos, b.type); wps.push({x:np.p.x, y:np.p.y, port:np.id, fish:0}); }
  S.plan = {wps, idx:0, speed:S.plan ? S.plan.speed : S.draftSpeed, full:S.plan ? S.plan.full : S.draftFull, returning:true, ops};
  b.fishUntil = null;
  if (b.status === 'engine') b.prev = 'sailing'; else b.status = 'sailing';
  // (Autonav 2.0 behind #autonav2 lays her a way of its own back to the harbour, 17d-styr.js styrAsk)
  const own = planOn();
  if (auto) log((hsOver ? 'Sjøen økte til ' + hsOver.toFixed(1).replace('.', ',') + ' m.' : 'Vinden økte til ' + W.toFixed(1).replace('.', ',') + ' m/s.') + (own ? ' Båten går hjem.' : ' Båten går hjem samme vei.'), (hsOver ? 'The sea rose to ' + hsOver.toFixed(1) + ' m.' : 'Wind rose to ' + W.toFixed(1) + ' m/s.') + (own ? ' Heading home.' : ' Heading home the same way.'));
  else log(own ? 'Går tilbake til havna.' : 'Returnerer samme vei.', own ? 'Returning to the harbour.' : 'Returning the same way.');
}
// ===== CORE END =====

