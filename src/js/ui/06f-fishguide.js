// ===== the phone's Fiskeguide app (08.10.2026; Jonas: «en intuitiv app til telefonen der spillere kan gå inn å lese kjapt om hvor de burde
// lete etter alle fiskeartene på ulike tider av året») =====
// Everything is read from the game's own fish model, so the guide cannot say anything the sea does not do: SPECIES (av: the months,
// skrei: the spawning cod, dep and prod: the depth and how much the species wants the open coast, minKg, pm: the price), SELQ (what the
// gear keeps), BAITS, the rules' dates (halibut closed 20 Dec-20 Apr, redfish open June-August: kveiteClosed and uerOpen in
// 03-simulation.js) and the two species the sea tells by place: the Greenland halibut (eggaArea) and the king crab (kingArea).
// Two views: the month (what to go after, best first, any month) and the year (all species and months in one grid). A tap on a species
// opens its card: when, where, how, bait, price and the rules. The month chosen is kept between the views.
const GUIDE = (() => {
  const L = (no, en) => S.lang === 'no' ? no : en;
  const MON = [['januar', 'februar', 'mars', 'april', 'mai', 'juni', 'juli', 'august', 'september', 'oktober', 'november', 'desember'],
    ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']];
  const mname = m => MON[S.lang === 'no' ? 0 : 1][m], mshort = m => mname(m).slice(0, 3).toLowerCase();
  const nowM = () => gDate(S.t / 60).getUTCMonth();
  const st = {tab:'mnd', m:null, sp:null, g:null, via:null};   // what is shown (not saved): the view, the month (null: this one), the species card
  const month = () => st.m == null ? nowM() : st.m;
  // The snow crab has a separate fishery. PLAYSP feeds the coastal simulation and must stay coastal.
  const species = [...PLAYSP, 'snokrabbe'];
  const COL = {snokrabbe:'#33798b', torsk:'#c98a3a', hyse:'#6b7bb8', sei:'#4a6a7a', lyr:'#6b8f4a', lange:'#8a5a7a', brosme:'#7a6a4a', uer:'#d0503a', kveite:'#2a8a8a', blakveite:'#1f4e79', krabbe:'#c0392b', makrell:'#2e8b57', taskekrabbe:'#d35400', sjokreps:'#e07b6a', hummer:'#1f3a93', breiflabb:'#5d4037', leppefisk:'#7cb342', snabeluer:'#a63a4a'};
  // the species, and a short word for where each stands (the card has the rest)
  const SHORT = {snokrabbe:['Barentshavet · snøkrabbeteiner', 'Barents Sea · snow crab pots'], torsk:['bankene (skrei) og kysten', 'the banks (skrei) and the coast'], hyse:['banker og kanter', 'banks and edges'], sei:['grunt, nær land', 'shallow, near land'],
    lyr:['grunt, ytre felt', 'shallow, outer grounds'], lange:['dypt, bankekanter', 'deep, bank edges'], brosme:['dypt, bratt bunn', 'deep, steep ground'], uer:['dypt vann', 'deep water'],
    kveite:['eksponerte felt', 'exposed grounds'], blakveite:['Egga, fra Møre og nordover', 'the shelf edge, from Møre northwards'], krabbe:['Finnmark', 'Finnmark'],
    makrell:['høyt i sjøen, Møre og sørover', 'high in the water, Møre and south'], taskekrabbe:['Nordland og sørover', 'Nordland and south'], sjokreps:['bløtbunn i fjordene, Møre og sørover', 'soft bottom in the fjords, Møre and south'], hummer:['hard bunn, oktober–desember, sør og vest', 'hard bottom, October–December, south and west'], breiflabb:['bunnen, Møre til Lofoten om sommeren og høsten', 'the bottom, Møre to Lofoten in summer and autumn'], leppefisk:['tareskog, juli–oktober, Agder til Møre', 'kelp, July–October, Agder to Møre']};
  const WHERE = {
    snokrabbe:['Se etter bankene i Barentshavet, som Storbanken og Sentralbanken. Sett på norsk kontinentalsokkel utenfor 12 nautiske mil fra grunnlinja. Sjekk isen før du setter. Drivis kan flytte lenka eller kutte iletauene.',
      'Look for banks in the Barents Sea such as Storbanken and Sentralbanken. Set on the Norwegian continental shelf beyond 12 nautical miles from the baseline. Check the ice first. Drifting ice can move a string or cut its buoy lines.'],
    torsk:['Skreien (gytetorsken) står på åpne banker 40–250 m utenfor fjordene, helst på kanten mot dypet. Ellers lever torsken nær land hele året, også inne i fjordene (se fjordlinjene i Regler).',
      'The skrei (spawning cod) stands on open banks 40–250 m outside the fjords, most of all on the edge towards the deep. Otherwise the cod lives near land all year, in the fjords too (see the fjord lines in Rules).'],
    hyse:['Åpne banker og kanter, litt dypere enn torsken.', 'Open banks and edges, a little deeper than the cod.'],
    sei:['Grunnere enn torsken, mest rundt 45 m.', 'Shallower than the cod, mostly around 45 m.'],
    lyr:['Grunt, og nesten bare på de ytre, åpne feltene.', 'Shallow, and almost only on the outer, open grounds.'],
    lange:['Dypt, på kantene av bankene. Best på bankline.', 'Deep, on the edges of the banks. Best on the bank line.'],
    brosme:['Dypt, på bratt bunn. Best på bankline.', 'Deep, on steep ground. Best on the bank line.'],
    uer:['Se etter uer på dypt vann. Nord for 62° N gjelder egne regler for juksa.', 'Look for redfish in deep water. Special jigging rules apply north of 62° N.'],
    kveite:['Eksponerte felt og kanter. Kveitepilk eller bankline.', 'Exposed grounds and edges. Halibut pilk or bank line.'],
    blakveite:['Egga: kanten ut mot det dype, 300–1100 m. Nesten ingenting sør for 62° N, litt fra Storegga til Helgeland og Træna. Hovedfeltene går fra Lofoten og Vesterålen (Bleiksdjupet) til Malangsdjupet, Fugløybanken og Tromsøflaket. Mindre i Finnmark, mest i øst (Berlevåg, Vardø). Om vinteren samler gytefisken seg nord for 70° N, så sør tynnes ut og nord fylles.',
      'The shelf edge towards the deep, 300–1100 m. Next to none south of 62° N, a little from Storegga to Helgeland and Træna. The main grounds run from Lofoten and Vesterålen (Bleiksdjupet) to Malangsdjupet, Fugløybanken and Tromsøflaket. Less in Finnmark, most in the east (Berlevåg, Vardø). In winter the spawning fish gather north of 70° N, so the south thins and the north fills.'],
    krabbe:['Teiner på 40–175 m. Ingen i Troms, litt fra Sørøya, mest fra Nordkapp og østover. Fritt fiske vest for 26° Ø, kvoteområde for Finnmarks egne øst for linja.', 'Pots at 40–175 m. None in Troms, a little from Sørøya, most from the North Cape eastwards. Free fishing west of 26° E, a quota area for Finnmark\'s own east of it.'],
    makrell:['Pelagisk, høyt i sjøen der strømmen samler åte. Under land fra juni til oktober, mest fra Møre og sørover og tettest i Rogaland og på Vestlandet; i august når den Helgeland og Lofoten. Ingen langs kysten fra desember til april. Fiskes med makrellharp.', 'Pelagic, high in the water where the current gathers its food. Near the coast from June to October, most from Møre and south and thickest in Rogaland and Western Norway; in August it reaches Helgeland and Lofoten. None along the coast from December to April. Fished with the mackerel harp.'],
    taskekrabbe:['I krabbeteinene på hard bunn og i tareskogen, 5–50 m; om sommeren og høsten grunt, om vinteren dypere. Mest i Trøndelag og på Helgeland fra juni til november, og i Rogaland hele året; litt i Skagerrak og på Vestlandet, ingen i Troms og Finnmark. Der kongekrabben er, tar teinene den i stedet.', 'In the crab pots on hard ground and in the kelp, 5–50 m; shallow in summer and autumn, deeper in winter. Most in Trøndelag and Helgeland from June to November, and in Rogaland all year; a little in the Skagerrak and Western Norway, none in Troms and Finnmark. Where the king crab is, the pots take it instead.'],
    sjokreps:['På bløtbunn av mudder og leire, der den graver seg huler, fra rundt 20 m og dypere; mest i fjordbassengene. Mest i Møre hele året, mindre i Rogaland, på Vestlandet og i Skagerrak, nesten ingen fra Helgeland og nordover. Den tas bare i teiner satt for sjøkreps: velg «for sjøkreps» under Sett ut, så stenges fluktåpningene.', 'On soft bottom of mud and clay, where it digs burrows, from about 20 m and deeper; most in the fjord basins. Most in Møre all year, less in Rogaland, Western Norway and the Skagerrak, next to none from Helgeland north. It is only taken in pots set for Norway lobster: choose «for Norway lobster» under Set, and the escape vents are closed.'],
    hummer:['På hard bunn og i steinrøys, 5–40 m, mest der sedlene har den: Rogaland, Skagerrak, Møre og Vestlandet. Den tas bare i sesongen, fra 1. oktober kl. 08 til 30. november fra svenskegrensa til og med Vestland og til 31. desember lenger nord, og bare i teiner satt for hummer: velg «for hummer» under Sett ut, så får teinene fluktåpninger på 60 mm. Båten meldes på hummerfisket første gang. Rognhummer slippes ut, og i fredningsområdene for hummer er teiner forbudt.', 'On hard bottom and among stones, 5–40 m, most where the landing notes have it: Rogaland, the Skagerrak, Møre and Western Norway. It is only taken in its season, from 1 October 08:00 to 30 November from the Swedish border to and with Vestland and to 31 December further north, and only in pots set for lobster: choose «for lobster» under Set, and the pots get escape vents of 60 mm. The boat is signed up for the lobster fishery the first time. Lobsters with roe are let go, and pots are banned in the lobster reserves.'],
    breiflabb:['På bunnen, der den ligger stille og lokker byttet til seg, fra fjæra og ned i de dype fjordene; mest rundt 100 m. Garnfisket er størst i Møre og på Helgeland fra juni til oktober, og på Røstbanken og i Vestfjorden i september og oktober; i sør, fra Vestlandet til Skagerrak, gjennom hele året, men mindre. Den tas i breiflabbgarn med 360 mm maske, litt i torskegarna, og nesten aldri på krok. Nord for 62° N er garnfiske etter breiflabb forbudt fra 20. desember til og med 20. mai.', 'On the bottom, where it lies still and lures its prey, from the shore down into the deep fjords; mostly around 100 m. The net fishery is largest in Møre and Helgeland from June to October, and on Røstbanken and in Vestfjorden in September and October; in the south, from Western Norway to the Skagerrak, through the year, but less. It is taken in monkfish nets of 360 mm mesh, a little in the cod nets, and hardly ever on hooks. North of 62° N net fishing for anglerfish is forbidden from 20 December to 20 May.'],
    leppefisk:['I tareskogen og på steinbunn nær land, og den fiskes på mindre enn 10 m. Fisket er størst i Rogaland og på Vestlandet, mindre i Møre og Skagerrak, og bare om sommeren: fra midten av juli til 20. oktober. Den tas i egne leppefiskteiner og selges levende per stykk til oppdrett, der den spiser lus av laksen. Tre slag: grønngylt (det meste på Vestlandet), bergnebb (det meste i sør og nord for 62° N) og berggylt (få, men best betalt).', 'In the kelp and on rocky ground near land, and it is fished in less than 10 m. The fishery is largest in Rogaland and Western Norway, smaller in Møre and the Skagerrak, and only in summer: from mid July to 20 October. It is taken in wrasse pots of its own and sold alive by the piece to the fish farms, where it eats the lice off the salmon. Three kinds: corkwing (most in Western Norway), goldsinny (most in the south and north of 62° N) and ballan (few, but best paid).']};
  // (MK1) the mackerel's table av is flat (its season is the migration's, MIG.makrell in 03f-fiske.js); the guide reads the months from
  // that curve on the coast of Western Norway (60° N), where the season is longest
  const MAK_AV = [0, 0, 0, 0, 0.05, 0.45, 0.95, 1, 0.9, 0.45, 0.05, 0];
  let TK_AV = null, KR_AV = null, HU_AV = null, BF_AV = null, LP_AV = null;   // (MK2 and S6: the brown crab's and the Norway lobster's months, the coast's shape from the notes, taskeAv and krepsAv in 03f-fiske.js)
  const avM = (sp, m) => { const s = SPECIES[sp]; return sp === 'makrell' ? MAK_AV[m] : sp === 'taskekrabbe' ? (TK_AV || (TK_AV = taskeAv('nat')))[m] : sp === 'sjokreps' ? (KR_AV || (KR_AV = krepsAv('nat')))[m] : sp === 'hummer' ? (HU_AV || (HU_AV = hummerAv('nat')))[m] : sp === 'breiflabb' ? (BF_AV || (BF_AV = breiflabbAv('nat')))[m] : sp === 'leppefisk' ? (LP_AV || (LP_AV = lepAv('nat')))[m] : s.av[m] + (sp === 'torsk' ? s.skrei[m] : 0); };
  // (#358) the cod's best without the skrei: the skrei is a few places' peak, and against it the cod everywhere else read «little»
  const bestAv = sp => Math.max(...MI.map(m => sp === 'torsk' ? SPECIES.torsk.av[m] : avM(sp, m)));
  const MI = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11];
  // (#358) the season where the boat is: what the sea itself has there (denAv, core/03-simulation.js; the landing notes' season and level by
  // location since B2), the 15th of each month, the months already gone this year for the season ahead. The area, not the spot: the skrei
  // at the location's mean spot (skreiSpot about 0.6, as fkAvail reckons it), the king crab by kingArea, the Greenland halibut by the shelf
  // edge's area where there is water over 300 m within 20 km. Kept per position and game day; the coast's table only where the place cannot be read
  const HERE = {k:'', S:null, v:null, nm:null, dk:'', deep:false};
  function deepNear(p){
    const k = Math.round(p.x / 2) + ',' + Math.round(p.y / 2); if (HERE.dk === k) return HERE.deep; let deep = false;
    for (const r of [3, 6, 10, 15, 20]) for (let i = 0; i < 16 && !deep; i++){ try { deep = depthF({x:p.x + r * Math.cos(i * Math.PI / 8), y:p.y + r * Math.sin(i * Math.PI / 8)}) >= 300; } catch (e){} }
    HERE.dk = k; HERE.deep = deep; return deep;
  }
  function hereAv(){
    const p = S.boat && S.boat.pos; if (!p) return null;
    const k = p.x.toFixed(2) + ',' + p.y.toFixed(2) + '|' + Math.floor(S.t / 1440);
    if (HERE.k === k && HERE.S === S) return HERE.v;
    HERE.k = k; HERE.S = S; HERE.v = null; HERE.nm = null;
    let q = null; try { q = denPlace(p); } catch (e){ q = null; }
    if (!q) return null;
    const a = Object.assign({}, q, {skr:0.6}), king = kingArea(p), deep = deepNear(p), v = {};
    for (let m = 0; m < 12; m++){ const H = midMonthH(m), T = denTime(H);
      for (const sp of PLAYSP){ let x = denAv(sp, a, H, T); if (sp === 'krabbe') x *= king; else if (sp === 'blakveite') x *= deep ? eggaArea(p, 700, H, q.E) : 0; (v[sp] = v[sp] || [])[m] = x; } }
    try { HERE.nm = nearestPlace(p); } catch (e){ HERE.nm = null; }
    HERE.v = v; return v;
  }
  const avAt = (sp, m) => { const v = hereAv(); return v ? v[sp][m] : avM(sp, m); };
  // against the species' best month on the coast, so a place with little of it reads low instead of «its own best month»; without a place,
  // the coast's table against its own best, as before
  const bestNat = sp => Math.max(...MI.map(m => avM(sp, m)));
  const rel = (sp, m) => { if (sp === 'snokrabbe') return SNOC.open.includes(m) ? 1 : 0; const v = hereAv(); return v ? Math.min(1, v[sp][m] / bestAv(sp)) : avM(sp, m) / bestNat(sp); };
  const pot = (sp, m) => { const s = SPECIES[sp]; return s.k * s.base * avAt(sp, m); };   // what the month gives next to the other species (calibration x base)
  // under a fifth of the coast's best the sounder next to never shows it (05.12.2026: 2 of 304 area-months over nine areas Egersund-Varanger)
  const LOW_HERE = 0.2;
  const hereName = () => hereAv() && HERE.nm ? L(HERE.nm.no, HERE.nm.en) : '';
  const monthH = m => (Date.UTC(yearH(S.t / 60) + (m < nowM() ? 1 : 0), m, 1) - EPOCH) / 36e5;
  const midMonthH = m => monthH(m) + 14 * 24 + 12;   // the local bars and low-abundance labels use the same date
  const wrasseStart = m => lepWhen(S.boat.pos, monthH(m))[S.lang === 'no' ? 0 : 1];
  // A month may include an opening or closure. Never use the amount of fish as permission to fish.
  const southRedfish = p => kvNorsk() && p && !minZone(p).n62;
  function status(sp, m){
    const p = S.boat && S.boat.pos;
    if (sp === 'snokrabbe') return SNOC.open.includes(m) ? 'open' : 'closed';
    // These closures have at most one change in a month. Ask the coast's rulebook at both ends,
    // including the location: the halibut can be closed all year and the monkfish net open all year.
    if (sp === 'kveite' || sp === 'breiflabb'){
      const H = monthH(m), end = (Date.UTC(yearH(H), m + 1, 0, 12) - EPOCH) / 36e5;
      const open = RB.sesong(sp, p, H);
      if (open !== RB.sesong(sp, p, end)) return 'part';
      return open ? 'open' : sp === 'kveite' ? 'closed' : 'bycatch';
    }
    if (sp === 'blakveite'){
      const H = monthH(m);
      if (havVes(S.lic, sp, H) != null) return 'open';
      const season = bkSeason(yearH(H)), end = (Date.UTC(yearH(H), m + 1, 1) - EPOCH) / 36e5;
      // As in Quota, never give away the stop drawn for this year before the Directorate announces it.
      const announced = S.t / 60 >= season.notice;
      if (season.open >= end || H >= (announced ? season.stop : season.open + BKQ.days[1] * 24)) return 'bycatch';
      if (season.open > H) return 'part';
      if (!announced && end > season.open + BKQ.days[0] * 24) return 'quota';
      if (announced && season.stop < end) return 'part';
    }
    if (sp === 'uer' && !southRedfish(p) && (!uerOpen(monthH(m), p) || BOAT.len >= 15 || !vesselJigs())) return 'bycatch';
    if (sp === 'sei' && havSeiBy(S.lic)) return 'bycatch';
    if (sp === 'lange' && BOAT.len >= 28) return 'bycatch';
    if (sp === 'brosme' && BOAT.len >= 28){
      const H = monthH(m), stop = lbStop(yearH(H));
      if (S.t / 60 >= stop - LBQ.notice * 24){
        if (H >= stop) return 'bycatch';
        if (m === gDate(stop).getUTCMonth()) return 'part';
      } else if (m + 1 >= LBQ.stop[0][0]) return m + 1 > LBQ.stop[1][0] ? 'bycatch' : 'quota';
    }
    if (sp === 'hummer'){
      if (m === 9) return 'part';
      if (!hummerOpen(p, monthH(m) + 24)) return 'closed';
    }
    if (sp === 'leppefisk'){
      if (m === 6 || m === 9) return 'part';
      if (!lepOpen(p, monthH(m))) return 'closed';
    }
    return 'open';
  }
  const skreiM = (sp, m) => sp === 'torsk' && SPECIES.torsk.skrei[m] >= 0.5;
  // the sea tells the Greenland halibut and the king crab by place: little where the boat is now (kingArea, eggaArea's 62° N)
  function lowHere(sp, m){
    const p = S.boat && S.boat.pos; if (!p) return false;
    if (hereAv() && rel(sp, m) < LOW_HERE) return true;
    if (sp === 'krabbe') return kingArea(p) < 0.1;
    if (sp === 'blakveite') return natLL(p).lat < 62;
    if (sp === 'taskekrabbe'){ const c = lokOfCell(p), v = taskeAv(c, midMonthH(m)); return v < 0.1; }   // (MK2: none in Troms and Finnmark)
    if (sp === 'sjokreps') return krepsAv(lokOfCell(p), midMonthH(m)) < 0.05;   // (S6: none from Nordland north)
    if (sp === 'hummer') return !hummerHere(p);   // (S4: where the notes have no lobster)
    if (sp === 'breiflabb') return !teineHere(BREIF_AV, p);   // (steg 192: where the notes have it in no nets)
    if (sp === 'leppefisk') return !lepHere(p);   // (S5: where the notes have no wrasse in pots)
    return false;
  }
  function dateText(H){
    const d = gDate(H);
    return d.getUTCDate() + L('. ', ' ') + mname(d.getUTCMonth());
  }
  function chip(sp, m){
    const s = status(sp, m);
    if (sp === 'snokrabbe') return s === 'closed' ? ['closed', L('Stengt', 'Closed')] : ['', L('Sesong', 'In season')];
    if (s === 'closed') return ['closed', L('Fredet', 'Closed')];
    if (s === 'quota') return ['w', L('Sjekk kvoten', 'Check quota')];
    if (s === 'part' && sp === 'brosme') return ['w', L('Stenger ', 'Closes ') + dateText(lbStop(yearH(monthH(m))))];
    if (sp === 'blakveite' && s === 'part'){
      const H = monthH(m), d = bkSeason(yearH(H)), opens = d.open >= H;
      return ['w', (opens ? L('Åpner ', 'Opens ') : L('Stenger ', 'Closes ')) + dateText(opens ? d.open : d.stop)];
    }
    if (s === 'part' && sp === 'breiflabb') return ['w', m === 4 ? L('Garn fra 21. mai', 'Nets from 21 May') : L('Garn til 19. des', 'Nets until 19 Dec')];
    if (s === 'part' && sp === 'leppefisk') return ['w', m === 6 ? L('Åpner ', 'Opens ') + wrasseStart(m).split(' ').slice(0, 2).join(' ') : L('Stenger 20. okt', 'Closes 20 Oct')];
    if (s === 'part' && sp === 'hummer') return ['w', L('Åpner 1. okt', 'Opens 1 Oct')];
    if (s === 'part') return ['w', m === 3 ? L('Åpner 21. april', 'Opens 21 April') : L('Fredet fra 20. des', 'Closed from 20 Dec')];
    if (s === 'bycatch') return ['w', L('Bare bifangst', 'By-catch only')];
    if (skreiM(sp, m)) return ['', L('Skrei', 'Skrei')];
    return null;
  }
  const nice = x => x < 30 ? Math.round(x / 5) * 5 : x < 100 ? Math.round(x / 10) * 10 : Math.round(x / 25) * 25;
  function depthOf(sp){ if (sp === 'snokrabbe') return SNOC.d.slice(1, 3); const s = SPECIES[sp]; if (s.area === 'egga') return [300, 1100]; return [nice(s.dep[0] * Math.exp(-s.dep[1])), nice(s.dep[0] * Math.exp(s.dep[1]))]; }
  const depthTxt = sp => { const d = depthOf(sp); return d[0] + '–' + d[1] + ' m'; };
  // months at or over a share of the species' best, as «jan–mar, okt»
  function monthsTxt(sp, thr){
    const b = MI.map(m => ['open', 'part', 'quota'].includes(status(sp, m)) && rel(sp, m) >= thr), n = b.filter(x => x).length; if (!n) return '';
    if (n === 12) return L('hele året', 'all year');
    let s0 = b.indexOf(false); const out = [];
    for (let k = 1; k <= 12; k++){ const m = (s0 + k) % 12; if (b[m]){ let e = m; while (b[(e + 1) % 12]) e = (e + 1) % 12; out.push(e === m ? mshort(m) : mshort(m) + '–' + mshort(e)); k += (e - m + 12) % 12; } }
    return out.join(', ');
  }
  const verdict = r => r >= 0.75 ? L('Toppsesong', 'Peak season') : r >= 0.5 ? L('God tid', 'A good time') : r >= 0.3 ? L('Middels', 'Middling') : L('Svak tid', 'A weak time');
  // ----- the gear (20.10.2026: read from the model, as it fishes): how much each takes of the species against the plain jig (1). The jig
  // by the species' jig factor (jigTake: the Greenland halibut next to none), the halibut pilk with its pull over a day of tides at the boat
  // (targetF); nets and lines by what they keep (SELQ), the lines with the best bait for the species (baitF). Dots against the species'
  // best gear (3: it or near it, 2: good, 1: some), and «–» where the gear takes next to none of it (under a tenth of the plain jig), so a
  // gear that does not work says so instead of being left out. Shellfish are for the pots alone
  const GEARS = [['jig', 'Juksa', 'Jig', 'markkroker og pilk', 'fly hooks and pilk'], ['jig:hoyt', 'Juksa høyt i sjøen', 'Jig high in the water', 'samme markkroker', 'the same fly hooks'], ['jig:makrell', 'Makrellharp', 'Mackerel harp', 'juni–oktober', 'June–October'], ['jig:kveite', 'Kveitepilk', 'Halibut pilk', 'krever kveiteutstyr', 'needs the halibut gear'], ['garn', 'Garn', 'Nets'], ['garn:flyt', 'Flytegarn', 'Floating net'], ['garn:kveite', 'Blåkveitegarn', 'Greenland halibut net'], ['garn:breiflabb', 'Breiflabbgarn', 'Monkfish net', '360 mm, står 2–4 døgn', '360 mm, stands 2–4 days'], ['line:hyse', 'Hyseline', 'Haddock line'], ['line:bank', 'Bankline', 'Bank line'], ['teine:kreps', 'Teiner for sjøkreps', 'Pots for Norway lobster', 'uten fluktåpninger', 'without escape vents'], ['teine:hummer', 'Teiner for hummer', 'Pots for lobster', '60 mm fluktåpninger, i sesongen', '60 mm escape vents, in season'], ['teine:lepp', 'Leppefiskteiner', 'Wrasse pots', 'krabbe eller reke, også uten agn', 'crab or shrimp, or no bait'], ['teine', 'Krabbeteiner', 'Crab pots']];
  const bestBait = sp => Object.keys(BAITS).map(k => [k, baitF(k, sp)]).sort((a, b) => b[1] - a[1])[0];
  function take(sp, g){
    const s = SPECIES[sp], H = S.t / 60;
    // (S6) the crab pots let the Norway lobster out through the vents; set for it they keep it, and take less crab (KR in 10-gear.js)
    if (g === 'teine:sno' || sp === 'snokrabbe') return g === 'teine:sno' && sp === 'snokrabbe' ? 1 : 0;
    if (g === 'teine:lepp') return sp === 'leppefisk' ? 1 : 0;   // (S5: the wrasse pots keep nothing else, § 9; the crab pots let the wrasse out)
    if (g === 'teine') return s.shell && sp !== 'sjokreps' && sp !== 'hummer' && sp !== 'leppefisk' ? 1 : 0;
    if (g === 'teine:kreps') return sp === 'sjokreps' ? 1 : s.shell && sp !== 'hummer' && sp !== 'leppefisk' ? KR.crab : 0;
    if (g === 'teine:hummer') return sp === 'hummer' ? 1 : s.shell && sp !== 'sjokreps' && sp !== 'leppefisk' ? HU.crab : 0;   // (S4: the 60 mm vents keep the lobster; the crab as the crab pots)
    if (s.shell) return 0;
    if (g === 'jig') return jigTake(sp, H, 'mark');
    if (g === 'jig:hoyt') return jigTake(sp, H, 'hoyt');   // (AR2: the mean of day and night)
    if (g === 'jig:makrell') return jigTake(sp, H, 'makrell');   // (MK1)
    // the halibut pilk as it fishes in its season (in the closed season: from the day it opens), over a day of tides
    if (g === 'jig:kveite'){ let H0 = H, v = 0; for (let d = 0; d < 140 && kveiteClosed(H0); d++) H0 += 24; for (let k = 0; k < 24; k++) v += jigTake(sp, H0 + k + 0.5, 'kveite'); return v / 24; }
    const q = (SELQ[g] || {})[sp] || 0; return g.startsWith('line:') ? q * bestBait(sp)[1] : q;
  }
  function gearRows(sp){
    if (sp === 'snokrabbe') return [[['teine:sno', GD['teine:sno'].no, GD['teine:sno'].en], 1, 3]];
    const s = SPECIES[sp], gs = GEARS.filter(g => !!s.shell === g[0].startsWith('teine')), v = gs.map(g => [g, take(sp, g[0])]), best = Math.max(...v.map(x => x[1]), 1e-9);
    return v.map(([g, x]) => [g, x, x < 0.1 ? 0 : x / best >= 0.75 ? 3 : x / best >= 0.35 ? 2 : 1]).sort((a, b) => b[2] - a[2] || b[1] - a[1] || Number(b[0][0] === 'teine') - Number(a[0][0] === 'teine'));
  }
  const dots = n => n ? '<b class="gd-dots">' + '●'.repeat(n) + '<span>' + '●'.repeat(3 - n) + '</span></b>' : '<b class="gd-dots none" aria-label="' + L('virker ikke', 'does not work') + '">–</b>';
  const gearLink = (g, label, score = '') => '<button class="ph-kv gd-g" data-pa="gdFromSp" data-g="' + g + '"><span>' + label + '</span><span>' + score + ' ›</span></button>';
  const handbook = (id, no, en) => '<button class="ph-btn alt" data-pa="open" data-a="handbok" data-hbid="' + id + '">' + L(no, en) + ' ›</button>';
  function gearTxt(sp){
    return gearRows(sp).map(([g, , n]) => { const bb = g[0].startsWith('line:') && n ? bestBait(sp) : null, sm = g[3] ? L(g[3], g[4]) : bb && bb[1] > 1 ? L('med ', 'with ') + L(BAITS[bb[0]].no, BAITS[bb[0]].en).toLowerCase() : '';
      const label = L(g[1], g[2]) + (sm ? ' <small>' + sm + '</small>' : '');
      return n ? gearLink(g[0], label, dots(n)) : '<div class="ph-kv gd-g no" data-g="' + g[0] + '"><span>' + label + '</span><span>' + dots(0) + '</span></div>';
    }).join('') + (take(sp, 'line:auto') >= 0.1 ? gearLink('line:auto', L('Autoline på havbåt', 'Autoline on an ocean vessel')) : '');
  }
  const baitTxt = sp => Object.keys(BAITS).map(k => [k, baitF(k, sp)]).filter(x => x[1] >= 1.1).sort((a, b) => b[1] - a[1]).map(x => L(BAITS[x[0]].no, BAITS[x[0]].en)).join(', ');
  // ----- the month view
  function row(sp, m){
    const snow = sp === 'snokrabbe', r = rel(sp, m), c = chip(sp, m), s = status(sp, m), low = !snow && lowHere(sp, m);
    return '<button class="gd-row' + (s === 'closed' ? ' dim' : '') + '" data-pa="gdSp" data-sp="' + sp + '"><span class="gd-dot" style="background:' + COL[sp] + '"></span>' +
      '<span class="gd-nm"><b>' + L(SPECIES[sp].no, SPECIES[sp].en) + '</b><small>' + depthTxt(sp) + ' · ' + L(SHORT[sp][0], SHORT[sp][1]) + '</small></span>' +
      '<span class="gd-st">' + (snow ? '' : '<i class="gd-bar"><u style="width:' + Math.round(r * 100) + '%"></u></i>') + (c ? '<em class="gd-chip ' + c[0] + '">' + c[1] + '</em>' : '') +
      (low ? '<em class="gd-chip w">' + L('Lite der du er', 'Little where you are') + '</em>' : '') + '</span></button>';
  }
  // (#611) where the boat is fished down by the boats here, yours and the others' (fishedDown, core/03-simulation.js), when it is back, and
  // the nearest ground that is not. Only for the developers (adminOk): a player is never told that a place is fished down, only the
  // sounder shows it (Jonas 14.12.2026), and only with the Admin app's switch on (S.adm.fdown, off by default, as the chart's patches)
  function fdTxt(){
    if (!(S.adm && S.adm.fdown) || typeof adminOk !== 'function' || !adminOk()) return '';
    const b = S.boat, f = b && b.pos && !b.port ? fishedDown(b.pos, S.t / 60) : null; if (!f) return '';
    const pc = Math.round(f.dev * 100), d = Math.round(f.hours / 24), when = f.hours >= 24 * 60 ? L('mange døgn', 'many days') : f.hours >= 36 ? L('rundt ' + d + ' døgn', 'about ' + d + ' days') : L('rundt ' + Math.max(1, Math.round(f.hours)) + ' timer', 'about ' + Math.max(1, Math.round(f.hours)) + ' hours');
    const alt = f.alt ? L(' Nærmeste felt som ikke er fisket ned: ' + f.alt.n + ', ' + fmt(f.alt.d / NM, 1) + ' nm unna.', ' The nearest ground not fished down: ' + f.alt.n + ', ' + fmt(f.alt.d / NM, 1) + ' nm away.') : '';
    return '<p class="gd-fd"><em class="gd-chip w">' + L('Nedfisket her (admin)', 'Fished down here (admin)') + '</em> ' + L('Rundt ' + pc + ' % av det vanlige, fisket av deg og andre båter. Fisken er tilbake om ' + when + ' hvis ingen fisker her.', 'About ' + pc + ' % of the usual, fished by you and other boats. The fish are back in ' + when + ' if nobody fishes here.') + alt + '</p>';
  }
  const monthBar = m => '<div class="gd-mon">' + MI.map(i => '<button class="' + (i === m ? 'on' : '') + (i === nowM() ? ' now' : '') + '" data-pa="gdMon" data-m="' + i + '">' + mshort(i) + '</button>').join('') + '</div>';
  function recommended(sp, m){
    const s = status(sp, m);
    if (s === 'closed' || s === 'bycatch') return false;
    if (sp === 'blakveite' && havVes(S.lic, sp, monthH(m)) == null && (!bladB() || BOAT.len >= 28)) return false;
    if (sp === 'makrell' && BOAT.len >= MAKQ.len) return false;
    if (s === 'quota') return m === nowM();
    if (m !== nowM() || s !== 'part') return true;
    const H = S.t / 60, p = S.boat.pos;
    return sp === 'kveite' ? !kveiteClosed(H, p) : sp === 'breiflabb' ? !brfClosed(p, H) :
      sp === 'hummer' ? hummerOpen(p, H) : sp === 'leppefisk' ? lepOpen(p, H) : sp === 'brosme' ? lbShare('brosme', H) === 1 : bkOpen(H);
  }
  function monthView(){
    const m = month(), order = PLAYSP.slice().sort((a, b) => (status(a, m) === 'closed') - (status(b, m) === 'closed') || pot(b, m) - pot(a, m));
    const top = order.filter(sp => recommended(sp, m) && !lowHere(sp, m)).slice(0, 3);
    const firstClosed = order.findIndex(sp => status(sp, m) === 'closed');
    const rows = order.slice();
    rows.splice(snoVessel() ? 0 : firstClosed < 0 || status('snokrabbe', m) === 'closed' ? rows.length : firstClosed, 0, 'snokrabbe');
    return monthBar(m) + '<div class="ph-card gd-now"><small>' + (m === nowM() ? L('Nå', 'Now') + ' · ' : '') + mname(m) + (hereName() ? ' · ' + hereName() : '') + '</small><h4>' + L('Mest å hente', 'Most to be had') + '</h4>' +
      '<p>' + (snoVessel() ? L('Se Snøkrabbe for sesong og felt i Barentshavet.', 'See Snow crab for the season and grounds in the Barents Sea.') :
        top.map(sp => '<b style="color:' + COL[sp] + '">' + L(SPECIES[sp].no, SPECIES[sp].en) + '</b>').join(' · ') ||
        L('Lite her denne måneden. Velg en art for å finne andre felt.', 'Little here this month. Choose a species to find other grounds.')) + '</p>' + (m === nowM() ? fdTxt() : '') + '</div>' +
      rows.map(sp => row(sp, m)).join('') +
      '<p class="ph-note">' + L('Linja viser hvor mye fisk det er der du er denne måneden, mot artens beste måned langs kysten. Rekkefølgen viser hva som gir mest å hente akkurat da. Trykk på en art for hvor, hvordan og hva den betaler.', 'The line shows how much fish there is where you are this month, against the species\' best month on the coast. The order shows what gives the most just then. Tap a species for where, how and what it pays.') + '</p>';
  }
  // ----- the year view
  function yearView(){
    const m = month();
    return '<div class="ph-card gd-yr"><div class="gd-yrow gd-yh"><span></span>' + MI.map(i => '<button class="' + (i === m ? 'on' : '') + (i === nowM() ? ' now' : '') + '" data-pa="gdMonY" aria-label="' + mname(i) + '" title="' + mname(i) + '" data-m="' + i + '">' + mshort(i).slice(0, 1).toUpperCase() + '</button>').join('') + '</div>' +
      species.map(sp => '<button class="gd-yrow" data-pa="gdSp" data-sp="' + sp + '"><span class="gd-sp"><span class="gd-dot" style="background:' + COL[sp] + '"></span>' + L(SPECIES[sp].no, SPECIES[sp].en) + '</span>' +
        MI.map(i => '<i class="' + (i === m ? 'on' : '') + (status(sp, i) === 'closed' ? ' cl' : status(sp, i) === 'bycatch' ? ' by' : '') + '" style="background:' + (status(sp, i) === 'closed' ? '' : 'rgba(30,140,110,' + (0.08 + 0.92 * rel(sp, i)).toFixed(2) + ')') + '"></i>').join('') + '</button>').join('') + '</div>' +
      '<p class="ph-note">' + L('Der du er' + (hereName() ? ' (' + hereName() + ')' : '') + '. Jo sterkere grønnfarge, desto mer fisk sammenlignet med artens beste måned langs kysten. Striper betyr stengt. Tynn ramme betyr bare bifangst. For snøkrabbe viser grønt sesongen i Barentshavet. Se artskortet for nøyaktige datoer. Trykk på en bokstav for å se en annen måned, eller på en art for å lese om den.', 'Where you are' + (hereName() ? ' (' + hereName() + ')' : '') + '. Stronger green means more fish compared with the species\' best month along the coast. Stripes mean closed. A thin border means bycatch only. Green for snow crab shows the Barents Sea season. See the species card for exact dates. Tap a letter to see another month, or a species to read about it.') + '</p>';
  }
  // ----- the species card
  // the minimum size (høstingsforskriften § 47, MIN47 in core/02-species-gear.js, steg 59): where the boat is, in cm and kg, and the rule's zones
  function minTxt(sp, s){ const M = MIN47[sp], p = S.boat && S.boat.pos, note = L('Mindre fisk slippes ut igjen (høstingsforskriften § 47).', 'Smaller fish are let go (høstingsforskriften § 47).');
    // (MK1) the mackerel's 30 cm (§ 47 nr. 13) does not hold for mackerel taken with nets or hooks (§ 48 b), which is all the player fishes
    if (sp === 'makrell') return '<div class="ph-kv"><span>' + L('Minstemål', 'Minimum size') + '</span><span>' + L('ikke på krok (§ 48)', 'none on hooks (§ 48)') + '</span></div>';
    // (MK2) the brown crab by the carapace, 13 cm and 11 cm from Rogaland to Sweden (§ 47 nr. 28-29)
    if (sp === 'taskekrabbe') return '<div class="ph-kv"><span>' + L('Minstemål', 'Minimum size') + '</span><span>' + L('13 cm (11 cm fra Rogaland)', '13 cm (11 cm from Rogaland)') + '</span></div>';
    // (S6) the Norway lobster from the tip of the rostrum to the back of the tail (§ 47 nr. 22, § 46)
    if (sp === 'sjokreps') return '<div class="ph-kv"><span>' + L('Minstemål', 'Minimum size') + '</span><span>' + L('13 cm, pannehornet til halen', '13 cm, rostrum to tail') + '</span></div>';
    // (S4) the lobster by the carapace, and a maximum from Sweden to Agder (hummerforskriften § 10)
    // (S5) the wrasse by kind (J-201-2026 § 8)
    if (sp === 'leppefisk') return '<div class="ph-kv"><span>' + L('Minstemål', 'Minimum size') + '</span><span>' + L('11 cm, grønngylt 12 cm', '11 cm, corkwing 12 cm') + '</span></div><div class="ph-kv"><span>' + L('Berggylt', 'Ballan wrasse') + '</span><span>22–28 cm</span></div>';
    if (sp === 'hummer') return '<div class="ph-kv"><span>' + L('Minstemål', 'Minimum size') + '</span><span>' + L('90 mm ryggskjold', '90 mm carapace') + '</span></div><div class="ph-kv"><span>' + L('Maksmål', 'Maximum size') + '</span><span>' + L('under 115 mm, svenskegrensa til og med Agder', 'under 115 mm, Swedish border to and with Agder') + '</span></div>';
    if (!M) return s.minKg ? '<div class="ph-kv"><span>' + L('Minstemål', 'Minimum size') + '</span><span>' + fmt(s.minKg, 1) + ' kg</span></div>' : '';
    const cm = p ? min47Cm(sp, p) : M.n, kg = p ? minKgAt(sp, p) : s.minKg, z = [];
    if (M.n4 != null) z.push(L(M.n + ' cm nord for 62° N (' + M.n4 + ' cm innenfor 4 nm av grunnlinjene)', M.n + ' cm north of 62° N (' + M.n4 + ' cm within 4 nm of the baselines)'));
    else if (M.i12 != null) z.push(L(M.i12 + ' cm innenfor 12 nm av grunnlinjene, ' + M.n + ' cm utenfor', M.i12 + ' cm within 12 nm of the baselines, ' + M.n + ' cm outside'));
    else if (M.n !== M.s) z.push(L(M.n + ' cm nord for 62° N', M.n + ' cm north of 62° N'));
    if (M.n !== M.s) z.push(L(M.s + ' cm sør for 62° N', M.s + ' cm south of 62° N'));
    if (M.kg != null) z.push(L(M.n + ' cm og ' + fmt(M.kg, 1) + ' kg', M.n + ' cm and ' + fmt(M.kg, 1) + ' kg'));
    return '<div class="ph-kv"><span>' + (p ? L('Minstemål her', 'Minimum size here') : L('Minstemål', 'Minimum size')) + '</span><span>' + cm + ' cm · ' + fmt(kg, 1) + ' kg</span></div>' +
      '<p class="ph-note">' + (z.length ? z.join('; ') + '. ' : '') + note + '</p>'; }
  function tuskNote(y){
    const stop = lbStop(y);
    return S.t / 60 >= stop - LBQ.notice * 24 ?
      L('Fra ' + dateText(stop) + ' er brosme bare bifangst for fartøy fra 28 m.', 'From ' + dateText(stop) + ' tusk is bycatch only for vessels of 28 m or more.') :
      L('For fartøy fra 28 m blir brosme bifangst når gruppekvoten er tatt. Følg med på meldinger.', 'On vessels of 28 m or more, tusk becomes bycatch when the group quota is filled. Watch your messages.');
  }
  function seasonNote(sp, m){
    const p = S.boat.pos, H = monthH(m), y = yearH(H);
    if (sp === 'lange' && BOAT.len >= 28) return L('Fra 28 m er lange bare tillatt som bifangst hele året.', 'On vessels of 28 m or more, ling is bycatch only all year.');
    if (sp === 'sei' && havSeiBy(S.lic)) return L('Havtillatelsen din dekker sei som bifangst. Sjekk andelen i Kvote.', 'Your ocean permit covers saithe as bycatch. Check Quota for the limit.');
    if (sp === 'brosme' && BOAT.len >= 28) return tuskNote(y);
    if (sp === 'leppefisk') return L('Her åpner leppefisket ' + wrasseStart(m) + ' og stenger 20. oktober kl. 20. I nord åpner det senere enn i sør.',
      'The local wrasse season opens on ' + wrasseStart(m) + ' and closes on 20 October at 20:00. The north opens later than the south.');
    if (sp === 'blakveite'){
      if (havVes(S.lic, sp, H) != null) return L('Med havtillatelsen din gjelder fartøykvoten hele året nord for 62° N.', 'Your ocean permit has a year-round vessel quota north of 62° N.');
      const d = bkSeason(y);
      const stop = S.t / 60 >= d.notice ? L('Stoppdato ' + dateText(d.stop) + '.', 'Closing date ' + dateText(d.stop) + '.') :
        L('De beste månedene viser når det er mest fisk. Fisket kan stenge tidligere hvis gruppekvoten blir tatt. Du får varsel i Meldinger.', 'The best months show when fish are most abundant. The fishery can close earlier if the group quota is filled. Watch Messages for the notice.');
      return L('Kystfisket i ' + y + ' åpner ' + dateText(d.open) + '. Direktefiske krever blad B og båt under 28 m. Ellers gjelder bifangstreglene. ',
        'In ' + y + ' the coastal fishery opens on ' + dateText(d.open) + '. Targeting it requires blad B and a boat under 28 m. Otherwise bycatch rules apply. ') + stop;
    }
    if (sp === 'kveite' && kvNorsk()) return kveiteClosed(monthH(6), p) ? L('Sør for 62° N er kveita fredet hele året.', 'Closed all year south of 62° N.') : L('Åpent fra 21. april til og med 19. desember. Sjekk fredningsområdene i Regler.', 'Open from 21 April through 19 December. Check protected areas in Rules.');
    if (sp === 'hummer') return L('Her kan du sette hummerteiner fra 1. oktober kl. 08 til og med ', 'Here the lobster season runs from 1 October at 08:00 through ') + (hummerSouth(p) ? L('30. november.', '30 November.') : L('31. desember.', '31 December.'));
    if (sp === 'uer' && southRedfish(p)) return L('Sør for 62° N gjelder ikke den nordlige begrensningen på uerfiske. Sjekk Regler før du setter.',
      'South of 62° N the northern redfish restriction does not apply. Check Rules before setting gear.');
    if (sp === 'uer') return L('Nord for 62° N kan du fiske etter uer med juksa fra båt under 15 m fra 1. juni til og med 31. august. Ellers bare bifangst.', 'North of 62° N, target redfish by jig from a boat under 15 m from 1 June through 31 August. Otherwise bycatch only.');
    if (sp === 'breiflabb' && kvNorsk() && brfClosed(p, monthH(0))) return L('Her kan du sette breiflabbgarn fra 21. mai til og med 19. desember.', 'Here you may set monkfish nets from 21 May through 19 December.');
    if (sp === 'makrell') return L('Makrellen kommer inn under land fra juni til oktober. I åpen gruppe må båten være under ' + MAKQ.len + ' m og eieren om bord. Sjekk Kvote før du drar.',
      'Mackerel come inshore from June to October. In the open group the vessel must be under ' + MAKQ.len + ' m with the owner aboard. Check Quota before you leave.');
    return '';
  }
  const spBack = () => '<button class="gd-back" data-pa="gdBack" data-up>‹ ' + (st.tab === 'red' && st.g ? L('Tilbake til redskapet', 'Back to the gear') : L('Alle arter', 'All species')) + '</button>';
  const section = (title, ...parts) => '<div class="ph-card"><h4>' + title + '</h4>' +
    parts.map(text => text.startsWith('<') ? text : '<p>' + text + '</p>').join('') + '</div>';
  // The purchase buttons at the plant sell whole tonnes to both offshore fleets. The amount used per string is smaller.
  const oceanBait = () => L('Under Mottak › Agn kjøper du 1 000 eller 5 000 kg om gangen.', 'At Plant › Bait you can buy 1,000 or 5,000 kg at a time.');
  function snowCard(gear){
    const D = GD['teine:sno'], m = month(), s = SPECIES.snokrabbe, season = status('snokrabbe', m) === 'open';
    const year = yearH(monthH(m)), quota = snoYear(year);
    const t = str => hbTekst(str, S.lang);
    const title = gear ? D[S.lang] : s[S.lang];
    return (gear ? gearBack() : spBack()) +
      '<div class="ph-card gd-h"><h4>' + title + '</h4><p><b>' + mname(m) + ' · ' + (season ? L('Sesong i Barentshavet', 'In season in the Barents Sea') : L('Stengt', 'Closed')) + '</b></p><p>' +
      L('Åpner 1. desember. Siste fiskedag er 30. juni. Fra 1. juli til og med 30. november skal teinene være på land.', 'Opens 1 December. The last fishing day is 30 June. From 1 July through 30 November all pots must be ashore.') + '</p>' + monthBar(m) + '</div>' +
      section(L('Hvor kjøper jeg teinene?', 'Where do I buy the pots?'), L(...D.buy),
        L('Du trenger blad B og et snøkrabbefartøy med snøkrabbetillatelse. Kjøp båten med tillatelse under Verft › Båthandel når registeret har en ledig. Haleren er innebygd.',
          'You need blad B and a snow crab vessel with a snow crab permit. Buy both under Yard › Boat market when the register has a permit available. The hauler is built in.') +
        (gear ? '' : gearLink('teine:sno', D[S.lang]))) +
      section(L('Lenker og agn', 'Strings and bait'), t(L('En full lenke har [[sno.lenke]] teiner med blåser og dregger. Kjøp teinene før du kjøper agn. Hver full lenke bruker [[sno.agn]] kg av ett slag agn, for eksempel blekksprut. Du kan ha inntil [[sno.maks]] teiner i sjøen.',
        'A full string includes [[sno.lenke]] pots, buoys and anchors. Buy the pots before buying bait. Each full string uses [[sno.agn]] kg of a single bait such as squid. You can have up to [[sno.maks]] pots in the sea.')), oceanBait()) +
      (gear ? section(L('Utstyret i en lenke', 'Gear per string'),
        kv(L('Lengde', 'Length'), fmt(SNOC.lenke * GEAR.teine.km, 1) + ' km') +
        kv(L('Mellom teinene', 'Between pots'), fmt(GEAR.teine.km * 1000, 0) + ' m') +
        kv(L('Maskevidde', 'Mesh'), POTS.sno.mesh + ' mm'),
        L('Du får en tung dregg og en blåse i hver ende. Ved blåsa kan du også velge Trekk og sett igjen når du har agn til en ny setting.', 'Each end has a heavy anchor and a buoy. At the buoy you can also choose Haul and set again if you have enough bait.')) :
        section(L('Hvor', 'Where') + ' · ' + depthTxt('snokrabbe'), L(...WHERE.snokrabbe))) +
      section(L('Sette og trekke', 'Setting and hauling'), L(...D.how), t(L('Røkt hver lenke minst hver tredje uke ([[sno.dogn]] spilldøgn). Minstemålet er [[sno.min]] cm over skallet. Skift felt ved varsel om mer enn [[sno.blot]] % bløtkrabbe.',
        'Tend each string at least every three weeks ([[sno.dogn]] game days). Minimum shell width is [[sno.min]] cm. Move grounds if warned of more than [[sno.blot]]% soft crab.'))) +
      (gear ? '<button class="ph-btn" data-pa="gdSp" data-sp="snokrabbe">' + L('Snøkrabbe · felt, kvote og levering', 'Snow crab · grounds, quota and landing') + ' ›</button>' :
        section(L('Levering og kvote', 'Landing and quota') + ' · ' + year,
        L('Velg Fryste klør eller Levende krabbe under Om bord › Båten › Turen. Finn et mottak med kai for fartøyet. Levende krabbe går først på tilleggskvoten. Resten teller sammen med fryste klør og død krabbe i rund vekt.',
          'Choose Frozen clusters or Live crab under Aboard › The boat › The trip. Find a plant with a suitable quay. Live crab uses the extra quota first. The rest counts with frozen clusters and dead crab in round weight.'),
        (quota.known ? '' : '<p><b>' + L('Kvotene for ' + year + ' er anslag i spillet. Sjekk Kvote før du drar.',
          'The ' + year + ' quotas are in-game estimates. Check Quota before departure.') + '</b></p>') +
        kv(L('Fartøykvote før fleks', 'Vessel quota before flex'), fmt(quota.vq, 0) + ' t') + kv(L('Tillegg for levende', 'Extra for live crab'), fmt(quota.tq, 0) + ' t') +
        kv(L('Fryste klør', 'Frozen clusters') + ' · ' + mname(m), fmt(s.pm[m], 0) + ' kr/kg') + kv(L('Levende', 'Live') + ' · ' + mname(m), fmt(s.pmL[m], 0) + ' kr/kg') +
        '<p class="ph-note">' + L('Veiledende priser per kg rund vekt. Se sluttseddelen for oppgjøret.', 'Indicative prices per kg round weight. See the landing note for your payment.') + '</p>')) +
      handbook('snokrabbe', 'Snøkrabbe i Håndboka', 'Snow crab in the handbook');
  }
  function card(sp){
    if (sp === 'snokrabbe') return snowCard(false);
    const s = SPECIES[sp], m = month(), r = rel(sp, m), c = chip(sp, m), pm = s.pm;
    // the bars where the boat is, against its own best month or the coast's, whichever is higher; the cod's skrei is what stands over the
    // place's summer level in the skrei months, as fkAvail shares it
    const loc = i => avAt(sp, i), top = Math.max(bestAv(sp), ...MI.map(loc)), base = sp === 'torsk' ? Math.min(...[5, 6, 7, 8].map(loc)) : Infinity;
    const bars = MI.map(i => { const t = loc(i), k = sp === 'torsk' && s.skrei[i] > 0 ? Math.max(0, t - base) / top : 0, a = t / top - k, cl = status(sp, i) === 'closed';
      return '<button class="gd-col' + (cl ? ' cl' : '') + (i === m ? ' on' : '') + '" data-pa="gdMon" data-m="' + i + '"><u style="height:' + Math.round(a * 100) + '%"></u>' + (k ? '<u class="sk" style="height:' + Math.round(k * 100) + '%"></u>' : '') + '</button>'; }).join('');
    const best = monthsTxt(sp, 0.75), good = monthsTxt(sp, 0.5), pb = pm.indexOf(Math.max(...pm)), pw = pm.indexOf(Math.min(...pm));
    const exp = depthOf(sp)[0] >= 100 || s.area || s.ocean || s.shell ? '' : s.prod <= 0.4 ? L('Helst på ytre, åpne felt. Lite i skjermede fjorder.', 'Mostly on the outer, open grounds. Little in sheltered fjords.') :
      s.prod <= 0.62 ? L('Best ute på åpen kyst og på bankene, men finnes også lenger inne.', 'Best out on the open coast and the banks, but also found further in.') : L('Finnes også i de mer skjermede farvannene.', 'Also found in the more sheltered waters.');
    const bt = sp === 'leppefisk' ? LEP_AGN.map(k => BAITS[k][S.lang]).join(', ') : baitTxt(s.shell ? 'krabbe' : sp), low = lowHere(sp, m);
    const note = seasonNote(sp, m), state = status(sp, m);
    return spBack() +
      '<div class="ph-card gd-h" style="border-left:4px solid ' + COL[sp] + '"><h4>' + L(s.no, s.en) + '</h4><p>' + mname(m) + ': <b>' + (state === 'closed' ? L('Stengt', 'Closed') : state !== 'open' ? c[1] : verdict(r)) + '</b>' + (c && state === 'open' ? ' <em class="gd-chip ' + c[0] + '">' + c[1] + '</em>' : '') +
        (low ? ' <em class="gd-chip w">' + L('Lite der du er', 'Little where you are') + '</em>' : '') + '</p>' + (note ? '<p>' + note + '</p>' : '') + '</div>' +
      '<div class="ph-card"><h4>' + L('Når', 'When') + '</h4><div class="gd-bars">' + bars + '</div><div class="gd-bl">' + MI.map(i => '<span class="' + (i === m ? 'on' : '') + '">' + mshort(i).slice(0, 1).toUpperCase() + '</span>').join('') + '</div>' +
        '<div class="ph-kv"><span>' + L('Best', 'Best') + '</span><span>' + (best || '–') + '</span></div>' + (good && good !== best ? '<div class="ph-kv"><span>' + L('Bra', 'Good') + '</span><span>' + good + '</span></div>' : '') +
        '<p class="ph-note">' + L('Søylene gjelder der du er', 'The bars are for where you are') + (hereName() ? ' (' + hereName() + ')' : '') + '. ' + L('Trykk på en søyle for å se måneden. Sjekk lokale begrensninger i Regler før du setter.', 'Tap a bar to see that month. Check local restrictions in Rules before you set.') + (sp === 'torsk' ? ' ' + L('Blå del: skreien.', 'Blue part: the skrei.') : '') + '</p></div>' +
      '<div class="ph-card"><h4>' + L('Hvor', 'Where') + '</h4><div class="ph-kv"><span>' + L('Dyp', 'Depth') + '</span><span>' + depthTxt(sp) + (s.area ? '' : ', ' + L('mest rundt', 'mostly around') + ' ' + nice(s.dep[0]) + ' m') + '</span></div>' +
        '<p>' + L(WHERE[sp][0], WHERE[sp][1]) + '</p>' + (exp ? '<p>' + exp + '</p>' : '') +
        (s.shell || s.ocean ? '' : '<p>' + L('Der bunnen faller bratt (kantene) er det mer fisk enn på flat bunn.', 'Where the bottom falls steeply (the edges) there is more fish than on flat ground.') + '</p>') +
        // what the player found out herself on the search missions (core/09g-turer.js turLeteAnswer, S.lete; docs/planer/oppdrag-2.md L2): her own lines, newest first
        (((S.lete || {})[sp] || []).length ? '<div class="gd-found"><b>' + L('Det du har funnet ut', 'What you have found out') + '</b>' + (S.lete[sp] || []).slice(0, 6).map(x => '<p class="ph-note">' + turEsc(L(x.no, x.en)) + ' <small>' + dayStr(x.t / 60).replace(/^\S+ /, '') + '</small></p>').join('') + '</div>' : '') +
        '<p class="ph-note">' + L('Fisken flytter seg i løpet av døgnet og uka. Ekkoloddet og varmekartet viser hvor den står akkurat nå.', 'The fish move over the day and the week. The echo sounder and the heat map show where it stands right now.') + '</p></div>' +
      '<div class="ph-card"><h4>' + L('Hvordan', 'How') + '</h4>' + '<p class="ph-note">' + L('Trykk på et redskap for å se hvor du får det og hvordan du bruker det.', 'Tap gear to see where to get it and how to use it.') + '</p>' + gearTxt(sp) + (bt ? '<div class="ph-kv"><span>' + L('Agn', 'Bait') + '</span><span>' + bt + '</span></div>' : '') + '</div>' +
      (s.stkSale ? '<div class="ph-card"><h4>' + L('Pris', 'Price') + '</h4>' + LEP.k.map((_, k) => '<div class="ph-kv"><span>' + L(LEP.no[k], LEP.en[k]) + '</span><span>' + fmt(pm[m] * s.cls[k][1] / s.cls[0][1] * LEP.w[k], 0) + L(' kr stykket', ' kr a piece') + '</span></div>').join('') + '<p class="ph-note">' + L('Selges levende per stykk til oppdrett, ' + mname(m).toLowerCase() + 's pris. Død leppefisk betales ikke.', 'Sold alive by the piece to the fish farms, ' + mname(m) + '\'s price. Dead wrasse is not paid.') + '</p></div>' :
      '<div class="ph-card"><h4>' + L('Pris', 'Price') + '</h4><div class="ph-kv"><span>' + mname(m) + '</span><span>' + fmt(pm[m], 0) + ' kr/kg</span></div>' +
        '<div class="ph-kv"><span>' + L('Best betalt', 'Best paid') + '</span><span>' + mname(pb) + ' · ' + fmt(pm[pb], 0) + ' kr/kg</span></div><div class="ph-kv"><span>' + L('Lavest', 'Lowest') + '</span><span>' + mname(pw) + ' · ' + fmt(pm[pw], 0) + ' kr/kg</span></div>' +
        '<p class="ph-note">' + L('Pris for rund fisk, første ledd. Størrelsen og kvaliteten avgjør hva du får.', 'Price for round fish, first hand. The size and the quality decide what you get.') + '</p></div>') +
      '<div class="ph-card"><h4>' + L('Regler', 'Rules') + '</h4>' + minTxt(sp, s) +
        (s.maxKg ? '<div class="ph-kv"><span>' + L('Største lovlige', 'Largest allowed') + '</span><span>' + s.maxKg + ' kg</span></div>' : '') +
        (sp === 'kveite' ? '<p>' + L('Sør for 62° N er kveita fredet hele året. I nord er den fredet fra 20. desember til og med 20. april. Sett levende kveite ut i fredningstida.', 'Closed all year south of 62° N and from 20 December through 20 April in the north. Release live halibut during the closure.') + '</p>' : '') +
        (sp === 'hummer' ? '<p>' + L('Sesong 1. oktober kl. 08–30. november fra svenskegrensa til og med Vestland, til 31. desember lenger nord. Påmelding hver sesong (spillet gjør det første gang). Rognhummer slippes ut. Fredningsområdene for hummer står i Regler og på kartet.', 'Season 1 October 08:00–30 November from the Swedish border to and with Vestland, to 31 December further north. Sign-up every season (the game does it the first time). Lobsters with roe are let go. The lobster reserves are in Rules and on the chart.') + '</p>' : '') +
        (sp === 'leppefisk' ? '<p>' + L('I åpen gruppe kan du levere inntil ' + fmtC(LEP.q) + ' stk. i året. Du kan ha ' + LEP.n[0] + ' teiner i sjøen til og med Agder og ' + LEP.n[1] + ' fra Rogaland og nordover. Spillet sender leveringsavtalen første gang du setter. Annen fangst slippes ut.',
          'In the open group you may land up to ' + fmtC(LEP.q) + ' fish a year. You may set ' + LEP.n[0] + ' pots up to and including Agder and ' + LEP.n[1] + ' from Rogaland northwards. The game sends the delivery agreement on your first set. Other catches are released.') + '</p>' : '') +
        (sp === 'breiflabb' ? '<p>' + L('Ingen kvote. Garn for breiflabb skal ha minst 360 mm maske og røktes minst hver fjerde dag. Nord for 62° N er garnfiske etter breiflabb forbudt fra 20. desember til og med 20. mai; i andre garn kan inntil 5 % av fangsten være breiflabb da.', 'No quota. Nets for anglerfish must have a mesh of at least 360 mm and be tended at least every fourth day. North of 62° N net fishing for anglerfish is forbidden from 20 December to 20 May; in other nets up to 5 % of the catch may be anglerfish then.') + '</p>' : '') +
        (sp === 'krabbe' ? '<p>' + L('Vest for 26° Ø skal all kongekrabbe i land. Sjekk stengte felt i Regler. I kvoteområdet må båten være registrert i Finnmark og eieren ha bodd der i minst to år.', 'West of 26° E, land all king crab. Check Rules for closed grounds. The quota area requires a boat registered in Finnmark and an owner who has lived there for at least two years.') + '</p>' : '') +
        '<button class="ph-btn" data-pa="open" data-a="regler">' + L('Åpne Regler', 'Open Rules') + '</button></div>';
  }
  // ----- the gear (FG1, 29.11.2026; Jonas: «fiskeguiden mye mer detaljert slik at den faktisk forteller hvordan utstyr brukes og til
  // hvilke arter»; the players asked what each gear is for, how long it should stand, and what to fish when the cod quota is full).
  // A page for each gear, read from what the sea does with it: the species by what it keeps (take, above), the standing time from the
  // gear's own curves (SOAK and soakCurve in core/10-gear.js), the freshness in the water the boat lies in, the bait, the time a unit
  // takes, what this boat holds, and the rules that stop a set. Only what the words say (where it is chosen, what it needs) is written here
  const fish = () => PLAYSP.filter(sp => !SPECIES[sp].shell);
  const GD = {
    'teine:sno':{k:'teine', no:'Snøkrabbeteiner', en:'Snow crab pots',
      lead:['Egne koniske teiner for snøkrabbe i Barentshavet. Haleren er bygd inn i fartøyet.', 'Conical pots for snow crab in the Barents Sea. The vessel has a built-in hauler.'],
      buy:['Velg snøkrabbefartøyet og legg til ved utstyrsbutikken. Åpne Butikk › Fiskeutstyr › Snøkrabbeteiner. Nettet viser bare vanlige krabbeteiner.',
        'Take your snow crab vessel to the tackle shop quay. Open Shop › Tackle › Snow crab pots. The Net only lists ordinary crab pots.'],
      how:['Stopp på feltet. Velg Redskap › Sett ut og lenka med ønsket agn. Gå tilbake til blåsa og velg Redskap › Ta opp. Sett av tid til å få alle lenkene på land før stengingen.',
        'Stop on the grounds. Choose Gear › Set and the string with your preferred bait. Return to the buoy and tap Haul. Allow time to get all the strings ashore before the closure.']},
    'line:auto':{k:'line', lk:'auto', no:'Autoline', en:'Autoline',
      lead:['På autolineren ligger lina klar på magasiner. Egnemaskinen setter agn på krokene mens lina går ut.', 'The autoliner carries its line on magazines. The baiting machine baits each hook as the line goes out.'],
      buy:['Du trenger blad B. Kjøp autolineren med havtillatelse under Verft › Båthandel. Line, haler, blåsesett og tunge dregger følger med. Trenger du en ny lenke, åpne Redskap om bord ved utstyrsbutikken.',
        'You need blad B. Buy the autoliner with its ocean permit under Yard › Boat market. Line, hauler, buoy sets and heavy anchors are included. To replace a lost string, open Gear aboard at the tackle shop quay.'],
      how:['Velg agn og lenker under Redskap › Sett ut. Du trenger nok av ett slag agn til hele settingen. Stopp ved blåsa og velg Redskap › Ta opp.',
        'Choose bait and strings under Gear › Set. You need enough of one kind of bait for the whole set. Stop at the buoy and choose Haul.']},
    'jig':{k:null, no:'Juksa og juksamaskin', en:'The jig and the jigging reel', lead:['Pilk med markkroker på et snøre, for hånd eller på maskin. Du fisker mens båten ligger stille, og får det som står der du er.', 'A pilk with fly hooks on a line, by hand or on a reel. You fish while the boat lies still, and take what stands where you are.'],
      how:['Stopp på plassen og trykk Jukse. Med juksamaskiner passer mannskapet maskinene, og de som er ledige, sløyer.', 'Stop on the grounds and tap Jig. With reels the crew tend them, and those free gut.'], buy:['Kjøp håndjuksa under Butikk › Fiskeutstyr. Juksamaskiner finner du under Elektronikk og haler.', 'Buy the hand jig under Shop › Tackle and jigging reels under Electronics and haulers.']},
    'jig:hoyt':{k:null, no:'Juksa høyt i sjøen', en:'The jig high in the water', lead:['De samme markkrokene, holdt oppe i sjøen i stedet for ved bunnen. Seien står høyt: om dagen tar den rundt to tredeler så ofte som ellers, om natta mer enn ellers. Torsken tar rundt en åttedel så ofte om dagen og vel halvparten om natta, hysa enda sjeldnere, og lange og brosme nesten aldri.', 'The same fly hooks, held up in the water instead of at the bottom. The saithe stands high: by day it bites about two thirds as often as otherwise, by night more than otherwise. The cod bites about an eighth as often by day and a good half by night, the haddock more seldom still, and ling and tusk hardly ever.'],
      how:['Velg «Høyt i sjøen» på Juksa-kortet under Om bord eller i knapperaden før du fisker. Det blir mindre fisk i alt, men lite torsk. Bytt tilbake til markkroker og pilk når du vil ha bunnfisken.', 'Choose «High in the water» on the jig card under Aboard or in the dock before you fish. There is less fish in all, but little cod. Go back to fly hooks and pilk when you want the bottom fish.'], buy:['Ingenting å kjøpe: det er samme sett som juksa ellers.', 'Nothing to buy: it is the same set as the jig otherwise.']},
    'jig:makrell':{k:null, no:'Makrellharp', en:'The mackerel harp', lead:['En rekke fjærkroker fisket høyt i sjøen, for makrell. Makrellen kommer inn under land i juni og står der til oktober, mest fra Møre og sørover, og tettest i Rogaland og på Vestlandet. Om høsten er den fetere og bedre betalt. Harpa tar også litt sei og lyr, nesten ikke torsk.', 'A row of feathered hooks fished high in the water, for mackerel. The mackerel comes in near the coast in June and stays until October, most from Møre and south, thickest in Rogaland and Western Norway. In autumn it is fatter and better paid. The harp also takes some saithe and pollack, hardly any cod.'],
      how:['Velg «Makrellharp» på Juksa-kortet under Om bord eller i knapperaden før du fisker, og let etter makrellen med ekkoloddet: velg makrell på CHIRP eller sonar. Båter under 13 meter kan lande 10 tonn makrell i året når eieren er om bord; det over blir inndratt. Makrellen sløyes ikke.', 'Choose «Mackerel harp» on the jig card under Aboard or in the dock before you fish, and look for the mackerel with the echo sounder: pick mackerel on CHIRP or sonar. Boats under 13 metres may land 10 tonnes of mackerel a year with the owner aboard; the rest is confiscated. Mackerel is not gutted.'], buy:['Ingenting å kjøpe: harpa fiskes på det samme juksasettet.', 'Nothing to buy: the harp is fished on the same jig set.']},
    'jig:kveite':{k:null, no:'Kveitepilk', en:'The halibut pilk', lead:['Tung pilk på grovt utstyr, bare for kveite. Den tar svært lite annet.', 'A heavy pilk on stout gear, for halibut alone. It takes very little else.'],
      how:['Velg kveitepilken på Juksa-kortet eller i knapperaden. Den fisker best når strømmen står stille.', 'Choose the halibut pilk on the jig card or in the dock. It fishes best when the tide stands still.'], buy:['Kjøp kveiteutstyr under Butikk › Fiskeutstyr.', 'Buy halibut gear under Shop › Tackle.']},
    'garn':{k:'garn', no:'Torskegarn', en:'Cod nets', lead:['Garn som står på bunnen. De fisker for alle arter som svømmer i dem, og mest torsk.', 'Nets standing on the bottom. They fish every species that swims into them, and cod most of all.'],
      how:['Rigg båten for garn, legg deg der lenka skal begynne og velg lenka under Sett ut. Kom tilbake og trekk den.', 'Rig the boat for nets, lie where the string is to start and choose it under Set. Come back and haul it.'], buy:['Garn kjøpes i utstyrsbutikken, med maskevidden valgt der.', 'Nets are bought at the tackle shop, the mesh chosen there.']},
    'garn:flyt':{k:'garn', no:'Flytegarn', en:'Floating nets', lead:['Garn som står oppe i sjøen, ikke på bunnen. De tar sei, og lite torsk.', 'Nets that stand up in the water, not on the bottom. They take saithe, and little cod.'],
      how:['Settes og trekkes som torskegarn. Dybden på stedet betyr lite, men det må stå sei der.', 'Set and hauled as cod nets. The depth of the place matters little, but the saithe must be there.'], buy:['Flytegarn kjøpes i utstyrsbutikken.', 'Floating nets are bought at the tackle shop.']},
    'garn:kveite':{k:'garn', no:'Blåkveitegarn', en:'Greenland halibut nets', lead:['Grove garn for blåkveite og kveite på dypt vann.', 'Coarse nets for Greenland halibut and halibut in deep water.'],
      how:['Settes og trekkes som andre garn, på kanten mot dypet.', 'Set and hauled as other nets, on the edge towards the deep.'], buy:['Blåkveitegarn kjøpes i utstyrsbutikken.', 'Greenland halibut nets are bought at the tackle shop.']},
    // (steg 192; Jonas: «Eget breiflabbgarn», «Står i 2–4 døgn») sk: the soak curve, the monkfish net's own (SOAK.brf in core/10-gear.js)
    'garn:breiflabb':{k:'garn', sk:'brf', no:'Breiflabbgarn', en:'Monkfish nets', lead:['Grove garn med 360 mm maske som står på bunnen i flere døgn, for breiflabb. Breiflabben ligger stille på bunnen og går i garna over tid, så de fisker jevnt i to til fire døgn, og fisken lever lenge i dem. De tar også kveite og stor lange, og lite torsk.', 'Coarse nets of 360 mm mesh standing on the bottom for days, for anglerfish. The anglerfish lies still on the bottom and comes into the nets over time, so they fish evenly for two to four days, and the fish lives long in them. They also take halibut and big ling, and little cod.'],
      how:['Settes og trekkes som andre garn, mest rundt 100 m der sedlene har breiflabb: Møre og Helgeland fra juni, Røstbanken og Vestfjorden om høsten. Nord for 62° N kan de ikke settes fra 20. desember til og med 20. mai.', 'Set and hauled as other nets, mostly around 100 m where the landing notes have anglerfish: Møre and Helgeland from June, Røstbanken and Vestfjorden in autumn. North of 62° N they may not be set from 20 December to 20 May.'], buy:['Breiflabbgarn kjøpes i utstyrsbutikken.', 'Monkfish nets are bought at the tackle shop.']},
    'line:hyse':{k:'line', lk:'hyse', no:'Hyseline', en:'Haddock line', lead:['Line med mange små kroker. Den tar hyse, og mindre torsk enn garn og juksa.', 'A line with many small hooks. It takes haddock, and less cod than nets and the jig.'],
      how:['Stampene må egnes før de settes: i egnebua eller selv om bord. Agnet velger du da. Legg deg der lina skal begynne, og velg stampene under Sett ut.', 'The tubs must be baited before they are set: at the baiting shed or yourselves aboard. You choose the bait then. Lie where the line is to start and choose the tubs under Set.'], buy:['Stamper kjøpes i utstyrsbutikken, agnet på fiskemottaket.', 'Tubs are bought at the tackle shop, the bait at the fish plant.']},
    'line:bank':{k:'line', lk:'bank', no:'Bankline', en:'Bank line', lead:['Line med færre og større kroker, for dypt vann. Den tar lange, brosme og kveite.', 'A line with fewer and bigger hooks, for deep water. It takes ling, tusk and halibut.'],
      how:['Egnes og settes som hyseline, men på dypere vann og bratt bunn.', 'Baited and set as the haddock line, but in deeper water and on steep ground.'], buy:['Stamper kjøpes i utstyrsbutikken, agnet på fiskemottaket.', 'Tubs are bought at the tackle shop, the bait at the fish plant.']},
    'teine':{k:'teine', no:'Krabbeteiner', en:'Crab pots', lead:['Teiner med agn for krabbe: kongekrabbe i Finnmark, taskekrabbe fra Nordland og sørover. Fisk går nesten ikke i dem, og sjøkrepsen og hummeren går ut gjennom fluktåpningene.', 'Baited pots for crab: king crab in Finnmark, brown crab from Nordland south. Hardly any fish go into them, and the Norway lobster and the lobster walk out through the escape vents.'],
      how:['Teinene trenger agn om bord. Velg agnet under Sett ut. Krabben må være levende når den leveres.', 'The pots need bait aboard. Choose the bait under Set. The crab must be alive when it is landed.'], buy:['Teiner kjøpes i utstyrsbutikken, agnet på fiskemottaket.', 'Pots are bought at the tackle shop, the bait at the fish plant.']},
    'teine:kreps':{k:'teine', no:'Teiner for sjøkreps', en:'Pots for Norway lobster', lead:['De samme krabbeteinene, satt med fluktåpningene stengt og smale innganger, så sjøkrepsen blir i teina. De tar mindre krabbe. Sjøkrepsen står på bløtbunn fra rundt 20 m og dypere, mest i fjordene i Møre, og ellers fra Vestlandet til Skagerrak.', 'The same crab pots, set with the escape vents closed and narrow funnels, so the Norway lobster stays in the pot. They take less crab. The lobster stands on soft bottom from about 20 m and deeper, most in the fjords of Møre, and otherwise from Western Norway to the Skagerrak.'],
      how:['Der det er sjøkreps, har Sett ut et valg til for teinene: «for sjøkreps». Driftsplanen bruker det du valgte sist. Teinene skal ha rømmingshull og røktes minst hver sjuende dag. Ingen kvote; kreps under 13 cm slippes ut.', 'Where there is Norway lobster, Set has another choice for the pots: «for Norway lobster». The standing plan uses the one you chose last. The pots must have a release opening and be tended at least every seventh day. No quota; lobsters under 13 cm are let go.'], buy:['Ingenting nytt å kjøpe: det er krabbeteinene. Agnet kjøpes på fiskemottaket.', 'Nothing new to buy: they are the crab pots. The bait is bought at the fish plant.']},
    'teine:hummer':{k:'teine', no:'Teiner for hummer', en:'Pots for lobster', lead:['De samme krabbeteinene, satt med fluktåpninger på 60 mm, som forskriften krever for hummerteiner. Hummeren over minstemålet blir i teina, og krabben tas som i krabbeteinene. Bare i sesongen: fra 1. oktober kl. 08 til 30. november fra svenskegrensa til og med Vestland, til 31. desember lenger nord.', 'The same crab pots, set with escape vents of 60 mm, as the regulation asks of lobster pots. The lobster over the minimum size stays in the pot, and the crab is taken as in the crab pots. Only in the season: from 1 October 08:00 to 30 November from the Swedish border to and with Vestland, to 31 December further north.'],
      how:['I sesongen og der det er hummer, har Sett ut et valg til for teinene: «for hummer». Første gang blir båten meldt på hummerfisket og får et deltakernummer, som står på vakene. Hummer under 90 mm ryggskjold, rognhummer og, fra svenskegrensa til og med Agder, hummer på 115 mm eller mer slippes ut. Teinene røktes minst en gang i uka. I fredningsområdene for hummer er teiner forbudt.', 'In the season and where there is lobster, Set has another choice for the pots: «for lobster». The first time, the boat is signed up for the lobster fishery and gets a participant number, which goes on the buoys. Lobsters under 90 mm carapace, with roe, and from the Swedish border to and with Agder of 115 mm or more are let go. The pots are tended at least once a week. Pots are banned in the lobster reserves.'], buy:['Ingenting nytt å kjøpe: det er krabbeteinene. Agnet kjøpes på fiskemottaket.', 'Nothing new to buy: they are the crab pots. The bait is bought at the fish plant.']},
    // (S5, Jonas 03.12.2026: «Egen leppefiskteine») the small wrasse pots (POTS.lep in core/10-gear.js)
    'teine:lepp':{k:'teine', no:'Leppefiskteiner', en:'Wrasse pots', lead:['Firkantede nettingteiner på 80 × 40 × 28 cm for leppefisk, under 5 kg stykket. To runde innganger på 6 cm fører inn til agnet, og en smal kalv videre til fangstrommet. Fluktåpninger på 12 × 70 mm slipper ut de minste. De settes i lenker på grunt vann i tareskogen fra midten av juli til 20. oktober. Alt annet slippes ut, og leppefisken selges levende per stykk til oppdrett.', 'Square netting pots of 80 × 40 × 28 cm for wrasse, under 5 kg each. Two round entrances of 6 cm lead in to the bait, and a narrow funnel on to the catch room. Escape openings of 12 × 70 mm let the smallest out. They are set in strings in shallow water in the kelp from mid July to 20 October. Everything else is let go, and the wrasse is sold alive by the piece to the fish farms.'],
      how:['Sett ut har et valg for leppefiskteinene, uansett hva båten er rigget for: en lenke på høyst ' + LEP_LENKE + ' teiner med 8 m mellom, på 2 til 10 m dyp. Fra dypere vann tåler ikke svømmeblæra turen opp, og færre kommer levende opp. De trekkes for hånd, også fra åpne båter, og fisken holdes levende i et kar med sjøvann om bord. Første gang i året sendes leveringsavtalen til Fiskeridirektoratet. Fisken sorteres når den kommer opp: grønngylt under 12 cm, annen leppefisk under 11 cm og berggylt utenfor 22–28 cm settes ut.', 'Set has a choice for the wrasse pots, whatever the boat is rigged for: a string of at most ' + LEP_LENKE + ' pots 8 m apart, in 2 to 10 m of water. From deeper water the swim bladder does not stand the way up, and fewer come up alive. They are hauled by hand, from open boats too, and the fish are kept alive in a tub of sea water aboard. The first time in a year the delivery agreement is sent to the Directorate of Fisheries. The fish are sorted as they come up: corkwing under 12 cm, other wrasse under 11 cm and ballan outside 22–28 cm go back.'],
      buy:['Leppefiskteiner kjøpes i utstyrsbutikken, og krabbe eller reke til agn på fiskemottaket. De fisker også uten agn, men mindre.', 'Wrasse pots are bought at the tackle shop, and crab or shrimp for bait at the fish plant. They also fish without bait, but less.']}};
  const GDK = Object.keys(GD), grade = v => v >= 85 ? 'E' : v >= 65 ? 'A' : v >= 40 ? 'B' : v >= 15 ? 'X' : 'V';
  // the species a gear takes, most first: [sp, what it keeps, dots against the gear's best], and how the cod stands among them
  // (against the everyday species: the Greenland halibut and the halibut are kept well by many gears but stand in few places, and with
  // them as the yardstick the cod nets read as a gear for Greenland halibut with «little cod»; the halibut's own gears are read as they are)
  const RARE = {blakveite:1, kveite:1}, own = g => g === 'jig:kveite' || g === 'garn:kveite';
  function gearSp(g){
    if (g === 'teine:sno') return [['snokrabbe', 1, 3]];
    const sps = g.startsWith('teine') ? PLAYSP.filter(sp => SPECIES[sp].shell) : fish(), v = sps.map(sp => [sp, take(sp, g)]), best = Math.max(...v.filter(x => own(g) || !RARE[x[0]]).map(x => x[1]), 1e-9);
    return v.map(([sp, x]) => [sp, x, x < 0.1 ? 0 : x / best >= 0.75 ? 3 : x / best >= 0.35 ? 2 : 1]).sort((a, b) => (own(g) ? 0 : (RARE[a[0]] || 0) - (RARE[b[0]] || 0)) || b[1] - a[1]); }
  const codOf = g => { const r = gearSp(g).find(x => x[0] === 'torsk'); return r ? r[2] : 0; };
  const hrs = n => n + L(' timer', ' hours'), sstHere = () => { try { const t = seaTemp(S.t / 60, S.boat.pos); return depthF(S.boat.pos) > SOAK.fresh.deep ? Math.min(t, SOAK.fresh.cold) : t; } catch (e){ return 5; } };   // (deeper than 300 m the cold bottom water, as the haul reckons it: soakWater in 10-gear.js)
  // the hours the catch pays within a tenth of its most: the kilos times what the quality is paid (GM), the pots by the live crab
  function payBest(k){ const sst = sstHere(), pay = h => soakCurve(k, h).kg * (k === 'teine' ? 1 : GM[grade(soakFresh(k, h, sst))]), HS = [...Array(96).keys()].map(i => i + 1), top = Math.max(...HS.map(pay)), ok = HS.filter(h => pay(h) >= 0.9 * top); return [ok[0], ok[ok.length - 1]]; }
  function soakCard(k){
    // best by what it pays: the kilos times what the quality is paid (GM), so a net that holds most at a day and a half but comes up X
    // is not called best then (the independent check 29.11.2026); the pots by the live crab
    const b = soakBest(k), sst = sstHere(), [lo, hi] = payBest(k);
    const rows = (k === 'teine' || k === 'brf' ? [12, 24, 48, 72, 96] : [6, 12, 24, 36, 48]).map(h => { const c = soakCurve(k, h), fr = k === 'teine' ? null : soakFresh(k, h, sst);
      return '<tr><td>' + hrs(h) + '</td><td class="n">' + Math.round(100 * c.kg / b.kg) + ' %</td><td class="n">' + (k === 'teine' ? Math.round(100 * c.dead / Math.max(1e-9, c.kg + c.dead)) + ' %' : grade(fr)) + '</td></tr>'; }).join('');
    const why = k === 'line' ? L('Agnet er spist av krokene etter noen få timer, så lina fisker lite etter det. Trekk samme dag: fisken som henger lenge, blir dårligere betalt, og etter rundt et døgn tar marflo og slimål den. Line som har stått halvannet døgn, gir fisk som ikke er verdt noe.', 'The bait is eaten off the hooks within a few hours, so the line fishes little after that. Haul the same day: fish that hangs long is paid less, and after about a day the amphipods and the hagfish take it. A line left a day and a half gives fish worth nothing.')
      : k === 'brf' ? L('Breiflabbgarna fisker jevnt i flere døgn, og breiflabben lever lenge i dem, så de kan stå to til fire døgn. Etter det spiser marflo og slimål av fangsten, og forskriften sier at de skal røktes minst hver fjerde dag.', 'The monkfish nets fish evenly for days, and the anglerfish lives long in them, so they can stand two to four days. After that the amphipods and the hagfish eat of the catch, and the regulation says they must be tended at least every fourth day.')
      : k === 'garn' ? L('Garna fisker mest den første natta, og fisken dør i dem. Garnfisk blir aldri beste kvalitet, og i varmt vann om sommeren blir den fort dårlig: trekk oftere da.', 'The nets fish most in the first night, and the fish die in them. Net fish is never the top quality, and in warm water in summer it turns bad quickly: haul more often then.')
      : L('Teinene fisker opp de to første døgnene. Etter det begynner krabben å dø i dem, og død krabbe er ikke verdt noe.', 'The pots fish up over the first two days. After that the crab starts to die in them, and dead crab is worth nothing.');
    return '<div class="ph-card" id="gdSoak"><h4>' + L('Hvor lenge skal det stå', 'How long it should stand') + '</h4><div class="ph-kv"><span>' + L('Best', 'Best') + '</span><span><b>' + lo + '–' + hrs(hi) + '</b></span></div>' +
      '<table class="ph-tbl"><tr><th>' + L('Står', 'Stands') + '</th><th class="n">' + L('Fangst mot det beste', 'Catch against the best') + '</th><th class="n">' + (k === 'teine' ? L('Død krabbe', 'Dead crab') : L('Kvalitet', 'Quality')) + '</th></tr>' + rows + '</table>' +
      '<p class="ph-note">' + why + (k === 'garn' || k === 'brf' ? ' ' + L('Kvaliteten i tabellen gjelder sjøen der du er nå, ' + fmt(sst, 0) + ' grader.', 'The quality in the table is for the sea where you are now, ' + fmt(sst, 0) + ' degrees.') : '') + ' ' + L('Tallene gjelder når det står nok å ta og det er plass i redskapet.', 'The figures hold when there is enough to take and room in the gear.') + (k === 'teine' ? '' : ' ' + L('«Best» er der fangsten betaler mest: E er best betalt, så A, B og X; V betales ikke.', '«Best» is where the catch pays most: E is paid best, then A, B and X; V is not paid.')) + '</p></div>';
  }
  // Gear links in both directions keep the entry tab. An explicit tab change or a search starts a fresh path.
  const gearBack = () => '<button class="gd-back" data-pa="gdGBack" data-up>‹ ' + (st.via ? (st.via.sp ? SPECIES[st.via.sp] : GD[st.via.g])[S.lang] : L('Alle redskap', 'All gear')) + '</button>';
  function gearStart(g){
    const D = GD[g], k = D.k, auto = g === 'line:auto', lp = g === 'teine:lepp';
    const info = k && !auto ? [] : [L(...D.buy)];
    if (auto){
      const K = LINE_KINDS.auto;
      info.push(oceanBait());
      info.push(L('En lenke har ' + fmt(K.hooks, 0) + ' kroker og tar ' + K.baitKg + ' kg agn.', 'Each string has ' + fmt(K.hooks, 0) + ' hooks and needs ' + K.baitKg + ' kg of bait.'));
    } else if (k){
      const hauler = k === 'garn' ? L('garnhaler', 'net hauler') : k === 'line' ? L('linehaler', 'line hauler') : L('teinehaler', 'pot hauler');
      const need = !lp && (k !== 'garn' || !handGear(k));
      if (need && canUse(g) && hasHauler(k)) info.push(L('Du har ' + hauler + ' om bord.', 'Your boat has a ' + hauler + '.'));
      else if (need) info.push(L('Monter ' + hauler + ' under Butikk › Elektronikk og haler først.', 'First fit a ' + hauler + ' under Shop › Electronics and haulers.'));
      info.push(L('Kjøp redskapet og et blåsesett per lenke under Butikk › Fiskeutstyr.' + (k === 'garn' ? '' : ' Agn finner du under Mottak › Agn.'),
        'Buy the gear and one buoy set per string under Shop › Tackle.' + (k === 'garn' ? '' : ' Find bait under Plant › Bait.')));
      if (lp) info.push(L('Trekk for hånd uten å rigge om. Bruk krabbe eller reke. Uten agn får du mindre fangst.', 'Haul by hand without changing rig. Use crab or shrimp. Unbaited pots catch less.'));
      if (g === 'teine:kreps' || g === 'teine:hummer') info.push(L('Bruk vanlige krabbeteiner.', 'Use ordinary crab pots.'));
      if (!lp) info.push(L('Velg rigg under Om bord › Redskap når alt er oppe. Stopp på feltet og velg Redskap › Sett ut. Gå tilbake til blåsa og velg Redskap › Ta opp.',
        'Choose a rig under Aboard › Gear once all your gear is in. Stop on the grounds and choose Gear › Set. Return to the buoy and choose Gear › Haul.'));
    }
    if (!canUse(g)) info.unshift(L('Dette redskapet passer ikke båten du bruker nå.', 'This gear does not fit your current vessel.'));
    const target = {'teine:lepp':'leppefisk','teine:hummer':'hummer','garn:breiflabb':'breiflabb','garn:kveite':'blakveite','jig:kveite':'kveite'}[g];
    const note = target && seasonNote(target, month());
    return section(L('Før du drar', 'Before you leave'), ...info.concat(L(...D.how), note).filter(Boolean));
  }
  function gearCard(g){
    if (g === 'teine:sno') return snowCard(true);
    const D = GD[g], k = D.k, V = VESSELS[S.boat.type] || {}, G = k ? GEAR[k] : null, rows = gearSp(g), none = rows.filter(r => !r[2]);
    const nm = sp => L(SPECIES[sp].no, SPECIES[sp].en), spRow = ([sp, , n]) => '<button class="ph-kv gd-g" data-pa="gdSp" data-sp="' + sp + '"><span><span class="gd-dot" style="background:' + COL[sp] + '"></span> ' + nm(sp) + (RARE[sp] && !own(g) ? ' <small>' + L('der den står', 'where it stands') + '</small>' : '') + '</span><span>' + dots(n) + ' ›</span></button>';
    const h = [gearBack(), '<div class="ph-card gd-h"><h4>' + L(D.no, D.en) + '</h4><p>' + L(D.lead[0], D.lead[1]) + '</p></div>'];
    const sno = k === 'teine' && g !== 'teine:lepp' && snoVessel();
    h.push(gearStart(g));
    h.push('<div class="ph-card" id="gdTakes"><h4>' + L('Hva det tar', 'What it takes') + '</h4>' + rows.filter(r => r[2]).map(spRow).join('') +
      (none.length ? '<p class="ph-note">' + L('Tar nesten ikke: ', 'Takes next to none: ') + none.map(r => nm(r[0]).toLowerCase()).join(', ') + '.</p>' : '') +
      '<p class="ph-note">' + L('Prikkene viser hva redskapet beholder av hver art når det står like mye av dem. Det som faktisk kommer opp, følger også hvor mye som står på stedet: se månedene og dypet på artens kort.', 'The dots show what the gear keeps of each species when as much of each stands there. What comes up also follows how much stands on the spot: see the months and the depth on the species\' card.') + '</p></div>');
    if (g === 'line:auto'){
      const year = yearH(monthH(month()));
      h.push(soakCard('line'), section(L('Felt og bifangst', 'Grounds and bycatch'),
        L('Hold minst 4 nautiske mil fra grunnlinja. Utenfor Nordland, Troms og Finnmark må du i perioder lenger ut. Sjekk Regler på feltet. Lange og sei er bifangst på autolineren.',
          'Stay at least 4 nautical miles off the baseline. At times you must stay farther out off Nordland, Troms and Finnmark. Check Rules on the grounds. Ling and saithe are bycatch on the autoliner.'), tuskNote(year)),
        handbook('autoline', 'Autoline i Håndboka', 'Autoline in the handbook'));
      return h.join('');
    }
    // (a vessel whose pots are the snow crab's, VESSELS.pot: they stand for weeks and are tended every third week, 10d-snokrabbe.js; the
    // king crab's hours are not theirs)
    if (sno){
      h.push(section(L('På båten din', 'On your vessel'), L('Snøkrabbeteiner skal røktes minst hver tredje uke. Se eget kort for felt, agn og sesong.', 'Tend snow crab pots at least every three weeks. See their own card for grounds, bait and season.')),
        '<button class="ph-btn" data-pa="gdFromGear" data-g="teine:sno">' + L('Snøkrabbeteiner', 'Snow crab pots') + ' ›</button>',
        handbook('teiner-og-krabbe', 'Kystteiner i Håndboka', 'Coastal pots in the handbook'));
      return h.join('');
    }
    // (S5) the wrasse pots are tended every day (§ 18): they fish most the first day, and after two the fish start to die in them
    if (g === 'teine:lepp') h.push('<div class="ph-card" id="gdSoak"><h4>' + L('Hvor lenge skal det stå', 'How long it should stand') + '</h4><div class="ph-kv"><span>' + L('Best', 'Best') + '</span><span><b>' + L('ett døgn', 'one day') + '</b></span></div><p class="ph-note">' + L('Leppefiskteinene skal røktes hver dag, unntatt søndager og helligdager (§ 18). De fisker mest det første døgnet, og etter to døgn begynner fisken å dø i dem. Død leppefisk betales ikke.', 'The wrasse pots must be tended every day but Sundays and holidays (§ 18). They fish most in the first day, and after two days the fish start to die in them. Dead wrasse is not paid.') + '</p></div>');
    else if (k) h.push(soakCard(D.sk || k));
    if (g === 'jig'){ const lv = EQUIP.jukseLv.tiers;
      h.push('<div class="ph-card"><h4>' + L('Hånd og maskin', 'Hand and reel') + '</h4>' + kv(L('En håndjuksa', 'A hand jig'), L('teller ', 'counts ') + JIG.hand) + kv(L('En juksamaskin', 'A jigging reel'), L('teller ', 'counts ') + JIG.machine) +
        lv.map(t => kv(L(t.no, t.en), L('én mann passer ', 'one hand tends ') + t.tend)).join('') + kv(L('Maskiner på båten din', 'Reels on your boat'), L('plass til ', 'room for ') + (V.jukseMax || 0)) +
        '<p class="ph-note">' + L('Én maskin fisker som to håndjukser. De som ikke passer maskiner, jukser for hånd eller sløyer. Fisken biter litt bedre i skumringen.', 'One reel fishes as two hand jigs. Those who tend no reel jig by hand or gut. The fish bite a little better at dusk.') + '</p></div>'); }
    if (k === 'garn' && g !== 'garn:kveite' && g !== 'garn:breiflabb'){ const kgOf = mm => { const Lcm = 0.40 * mm * (GK.torsk || 1); return LW0[0] * Math.pow(Lcm, LW0[1]) / 1000; };
      h.push('<div class="ph-card" id="gdMesh"><h4>' + L('Maskevidden', 'The mesh') + '</h4>' + MESHES.filter(mm => g !== 'garn:flyt' || mm <= 180).map(mm => kv(mm + ' mm', (g === 'garn:flyt' ? L('sei rundt ', 'saithe about ') : L('torsk rundt ', 'cod about ')) + fmt(kgOf(mm), 1) + ' kg')).join('') +
        '<p class="ph-note">' + L('Maskevidden velger størrelsen på fisken, ikke hvor mange kilo du får. Større maske gir større fisk, som er bedre betalt per kilo, og slipper småfisken gjennom.', 'The mesh picks the size of the fish, not how many kilos you get. A bigger mesh gives bigger fish, better paid a kilo, and lets the small ones through.') + '</p></div>'); }
    if (k === 'line'){ const K = LINE_KINDS[D.lk], bs = Object.keys(BAITS).filter(b => rows.slice(0, 4).some(r => baitF(b, r[0]) >= 1.1));
      h.push('<div class="ph-card" id="gdBait"><h4>' + L('Kroker og agn', 'Hooks and bait') + '</h4>' + kv(L('Kroker per stamp', 'Hooks a tub'), fmt(K.hooks, 0)) + kv(L('Agn per stamp', 'Bait a tub'), K.baitKg + ' kg') +
        bs.map(b => kv(L(BAITS[b].no, BAITS[b].en), rows.filter(r => baitF(b, r[0]) >= 1.1).map(r => nm(r[0]).toLowerCase() + ' +' + Math.round((baitF(b, r[0]) - 1) * 100) + ' %').join(', '))).join('') +
        '<p class="ph-note">' + L('Kroken velger familien, agnet arten. Feil agn gir mindre fisk av alt. Stampene kommer opp uegnet og må egnes på nytt før de settes igjen.', 'The hook picks the family, the bait the species. The wrong bait gives less of everything. The tubs come up unbaited and must be baited again before they are set.') + '</p></div>'); }
    if (g === 'teine:lepp') h.push('<div class="ph-card" id="gdBait"><h4>' + L('Agn', 'Bait') + '</h4>' + LEP_AGN.map(b => kv(L(BAITS[b].no, BAITS[b].en), L('vanlig', 'plain'))).join('') + kv(L('Uten agn', 'Without bait'), '−' + Math.round((1 - LEP_NB) * 100) + ' %') + '<p class="ph-note">' + L('Knust krabbe eller reke i agnposen, ' + fmt(POTS.lep.agn * LEP_LENKE, 0) + ' kg til en lenke på ' + LEP_LENKE + '. Agn kjøpes på fiskemottaket.', 'Crushed crab or shrimp in the bait bag, ' + fmt(POTS.lep.agn * LEP_LENKE, 0) + ' kg to a string of ' + LEP_LENKE + '. Bait is bought at the fish plant.') + '</p></div>');
    if (k === 'teine' && g !== 'teine:lepp'){ const bs = Object.keys(BAITS).map(b => [b, baitF(b, 'krabbe')]).sort((a, b) => b[1] - a[1]).slice(0, 3);
      h.push('<div class="ph-card" id="gdBait"><h4>' + L('Agn', 'Bait') + '</h4>' + bs.map(([b, f]) => kv(L(BAITS[b].no, BAITS[b].en), f > 1 ? '+' + Math.round((f - 1) * 100) + ' %' : f < 1 ? '−' + Math.round((1 - f) * 100) + ' %' : L('vanlig', 'plain'))).join('') + '</div>'); }
    if (G){ const lp = g === 'teine:lepp', mx = lp ? lepCap() : canUse(g) ? (V.gearMax || {})[k === 'line' ? 'stamp' : k] || 0 : 0, unit = k === 'line' ? LINE_KINDS[D.lk].hooks : 1, setM = lp ? POTS.lep.set : k === 'line' ? G.set * unit / 700 : G.set, haulM = lp ? POTS.lep.haul : G.haul * unit, km = lp ? POTS.lep.km : k === 'line' ? G.kmHook * unit : G.km;   // (S5: the wrasse pots by hand, their own room)
      h.push('<div class="ph-card" id="gdWork"><h4>' + L('Arbeidet', 'The work') + '</h4>' + kv(L('Lengde per ', 'Length a ') + L(G.u[0], G.u[2]), fmt(km * 1000, 0) + ' m') + kv(L('Sette', 'Set'), L('ca. ', 'about ') + fmt(setM, 1) + ' min') + kv(L('Trekke', 'Haul'), L('ca. ', 'about ') + fmt(haulM, 1) + ' min') +
        kv(L('Folk om bord', 'Hands aboard'), L('minst ', 'at least ') + G.crewMin) + kv(L('På båten din', 'On your boat'), mx ? L('plass til ', 'room for ') + mx + ' ' + L(G.u[1], G.u[3]) : L('ikke plass', 'no room')) +
        '<p class="ph-note">' + (lp ? L('Tidene er per teine for én mann, for hånd. Flere hender går fortere. Hver lenke trenger et blåsesett. Leppefiskteinene trekkes uten haler, også fra åpne båter.', 'The times are a pot for one hand, by hand. More hands go faster. Each string needs a buoy set. The wrasse pots are hauled without a hauler, from open boats too.') : L('Tidene er per ' + G.u[0] + ' for én mann med haler. Flere hender og bedre haler går fortere, og dypt vann tar lenger. Hver lenke trenger et blåsesett.', 'The times are a ' + G.u[2] + ' for one hand with a hauler. More hands and a better hauler go faster, and deep water takes longer. Each string needs a buoy set.') + (k === 'line' || k === 'teine' ? ' ' + L('Line og store krabbeteiner krever haler om bord.', 'Lines and large crab pots need a hauler aboard.') : ' ' + L('Små båter uten garnhaler trekker for hånd, og det tar mer enn dobbelt så lang tid.', 'Small boats with no net hauler haul by hand, which takes more than twice as long.'))) + '</p></div>');
      h.push('<div class="ph-card" id="gdRules"><h4>' + L('Regler og vær', 'Rules and weather') + '</h4>' +
        (k === 'garn' && g !== 'garn:breiflabb' ? kv(L('Innenfor fjordlinja', 'Inside the fjord line'), L('høyst 80 garn i sjøen', 'at most 80 nets in the sea')) : k === 'line' ? kv(L('Innenfor fjordlinja', 'Inside the fjord line'), L('høyst 5 000 kroker per døgn de fleste steder', 'at most 5,000 hooks a day in most places')) : '') +
        // (høstingsforskriften § 18, read on Lovdata 29.11.2026: nets for cod, haddock and saithe daily, bottom lines for them every other day,
        // nets and lines for Greenland halibut and tusk every other day, for halibut every fourth, else every seventh; the game reminds, it does not stop)
        kv(L('Røkting etter forskriften (§ 18)', 'Tending by the regulation (§ 18)'), g === 'garn:kveite' ? L('minst hver andre dag', 'at least every other day') : g === 'garn:breiflabb' ? L('minst hver fjerde dag', 'at least every fourth day') : g === 'teine:lepp' ? L('hver dag, unntatt søndager og helligdager', 'every day but Sundays and holidays') : k === 'garn' ? L('hver dag', 'every day') : g === 'line:bank' ? L('minst hver andre dag (kveite: hver fjerde)', 'at least every other day (halibut: every fourth)') : k === 'line' ? L('minst hver andre dag', 'at least every other day') : L('minst hver sjuende dag', 'at least every seventh day')) +
        '<p class="ph-note">' + L('Spillet minner deg om røktingen, men stopper deg ikke. ', 'The game reminds you of the tending, but does not stop you. ') + L('I grov sjø kan redskapet bli skadet eller borte, mest på grunt vann. En tung dregg holder det bedre. Tapt redskap meldes til Kystvakten. Regler-appen sier hva som gjelder der du ligger.', 'In a rough sea the gear may be damaged or lost, most in shallow water. A heavy anchor holds it better. Lost gear is reported to the Coast Guard. The Rules app says what holds where you lie.') + '</p>' +
        '<button class="ph-btn" data-pa="open" data-a="regler">' + L('Åpne Regler', 'Open Rules') + '</button></div>'); }
    const help = {garn:'garn', line:'agn-og-egning', teine:'teiner-og-krabbe'};
    h.push(handbook(help[k] || (g === 'jig:kveite' ? 'kveitepilk' : 'juksa'), 'Mer i Håndboka', 'More in the handbook'));
    return h.join('');
  }
  const kv = (a, b) => '<div class="ph-kv"><span>' + a + '</span><span>' + b + '</span></div>';
  // what the boat she is can use: the jig where she jigs at all (vesselJigs: not the ocean vessels), the rest in her rigs and with room aboard
  function canUse(g){
    const V = VESSELS[S.boat.type] || {}, k = GD[g].k;
    if (g === 'teine:sno') return snoVessel();
    if (g === 'teine:lepp') return lepCap() > 0;
    if (g === 'line:auto') return V.autoHooks > 0;
    if (k === 'teine' && snoVessel()) return false;
    if (!k) return typeof vesselJigs === 'function' ? !!vesselJigs() : true;
    return !!(V.rigs && V.rigs.includes(k === 'teine' ? 'teiner' : k) && ((V.gearMax || {})[k === 'line' ? 'stamp' : k] || 0) > 0); }
  function gearView(){
    const ocean = g => g === 'teine:sno' || g === 'line:auto';
    const item = g => { const D = GD[g], rows = gearSp(g).filter(r => r[2] >= 2 && (own(g) || !RARE[r[0]])).slice(0, 3), c = codOf(g), b = D.k && g !== 'teine:sno' && g !== 'teine:lepp' ? payBest(D.sk || D.k) : null;
      return '<button class="gd-row gd-gr' + (canUse(g) ? '' : ' dim') + '" data-pa="gdG" data-g="' + g + '"><span class="gd-rn" style="display:flex;flex-direction:column;align-items:flex-start;gap:2px;text-align:left"><b>' + L(D.no, D.en) + '</b><small>' + rows.map(r => L(SPECIES[r[0]].no, SPECIES[r[0]].en).toLowerCase()).join(', ') + (b ? ' · ' + L('best etter ', 'best after ') + b[0] + '–' + hrs(b[1]) : '') + (canUse(g) ? '' : ' · ' + L('ikke på båten din', 'not on your boat')) + '</small></span>' +
        (g.startsWith('teine') ? '' : '<em class="gd-chip ' + (c >= 3 ? 'w' : c === 2 ? '' : 'ok') + '">' + L(c >= 3 ? 'mye torsk' : c === 2 ? 'noe torsk' : 'lite torsk', c >= 3 ? 'much cod' : c === 2 ? 'some cod' : 'little cod') + '</em>') + '</button>'; };
    // the cod quota full: the gears that keep least of the cod, with what they take instead and the depth it stands at
    const ev = g => fish().filter(sp => !RARE[sp] && sp !== 'torsk').map(sp => [sp, take(sp, g)]).sort((a, b) => b[1] - a[1]);
    const away = GDK.filter(g => !ocean(g) && !g.startsWith('teine') && g !== 'jig:kveite' && g !== 'garn:kveite' && codOf(g) <= 2).sort((a, b) => take('torsk', a) / Math.max(1e-9, ev(a)[0][1]) - take('torsk', b) / Math.max(1e-9, ev(b)[0][1]))
      .map(g => { const r = ev(g).filter(x => x[1] >= 0.6 * ev(g)[0][1]).slice(0, 2); return kv('<b>' + L(GD[g].no, GD[g].en) + '</b>', r.map(x => L(SPECIES[x[0]].no, SPECIES[x[0]].en).toLowerCase() + ' ' + depthTxt(x[0])).join(', ')); }).join('');
    return '<div class="ph-card" id="gdAway"><h4>' + L('Vil du unngå torsk?', 'Want to keep clear of the cod?') + '</h4>' + away +
      '<p class="ph-note">' + L('Juksa og torskegarn tar mest torsk. Når kvoten er full, er det redskapet og dypet som avgjør: flytegarn der seien står, hyseline der hysa står, bankline på dypt vann. I skreisesongen står torsken tett nesten overalt, så noe torsk får du likevel, og den blir inndratt. Utover våren og sommeren tynnes den ut.', 'The jig and the cod nets take most cod. When the quota is full, the gear and the depth decide: floating nets where the saithe stands, the haddock line where the haddock stands, the bank line in deep water. In the skrei season the cod stands thick almost everywhere, so some cod comes all the same, and it is confiscated. Through the spring and the summer it thins out.') + '</p></div>' +
      GDK.slice().sort((a, b) => Number(canUse(b)) - Number(canUse(a))).map(item).join('') +
      '<div class="ph-card" id="gdEcho"><h4>' + L('Ekkoloddet og fiskekartet', 'The echo sounder and the fish map') + '</h4><p class="ph-note">' + L('Fargene rundt båten viser det samme havet som redskapet fisker i. Velger du én art på CHIRP eller sonar, vises den mot sitt eget nivå: grønt for lange betyr bra til lange å være, ikke like mange kilo som grønt for torsk. Kartet viser fisken som står der, i kilo for én mann med håndjuksa. Juksa tar under halvparten av hysa, langa og brosmen kartet viser, og makrellen tar du med makrellharpa; garn og line tar artene i det forholdet sidene her viser.', 'The colours round the boat show the same sea the gear fishes in. When you pick one species on the CHIRP or the sonar, it is shown against its own level: green for ling means good for ling, not as many kilos as green for cod. The map shows the fish that stands there, in kilos for one hand with a hand jig. The jig takes under half of the haddock, ling and tusk the map shows, and the mackerel you take with the mackerel harp; nets and lines take the species in the proportions these pages show.') + '</p></div>';
  }
  function page(){
    return '<div class="ph-c gd">' + (st.sp && SPECIES[st.sp] ? card(st.sp) : st.tab === 'red' && st.g && GD[st.g] ? gearCard(st.g) :
      '<div class="ph-sub gd-tabs">' + [['mnd', 'Måned', 'Month'], ['ar', 'Hele året', 'The year'], ['red', 'Redskap', 'Gear']].map(([k, no, en]) => '<button class="' + (st.tab === k ? 'on' : '') + '" data-pa="gdTab" data-t="' + k + '">' + L(no, en) + '</button>').join('') + '</div>' +
      (st.tab === 'ar' ? yearView() : st.tab === 'red' ? gearView() : monthView())) + '</div>';
  }
  function act(a, d){
    if (a === 'gdTab'){ st.tab = d.t === 'ar' ? 'ar' : d.t === 'red' ? 'red' : 'mnd'; st.g = st.sp = st.via = null; }
    else if (a === 'gdG' || a === 'gdFromSp' || a === 'gdFromGear'){
      if (!GD[d.g]) return false;
      if (a === 'gdFromSp' && st.sp && st.g === d.g){ st.sp = null; return true; }
      st.via = a !== 'gdG' && (st.sp || st.g) ? {tab:st.tab, sp:st.sp, g:st.g, via:st.via} : null;
      st.tab = 'red'; st.sp = null; st.g = d.g;
    }
    else if (a === 'gdGBack'){ st.g = null; if (st.via) Object.assign(st, st.via); }
    else if (a === 'gdMon' || a === 'gdMonY'){ const m = +d.m; if (!(m >= 0 && m < 12)) return false; st.m = m === nowM() ? null : m; if (a === 'gdMonY') st.tab = 'mnd'; }
    else if (a === 'gdSp'){ if (!species.includes(d.sp)) return false; st.sp = d.sp; }
    else if (a === 'gdBack') st.sp = null;
    else return false;
    return true;
  }
  // what the handbook's search reads here (OV2, ui/07d-oppslag.js): every species with where it stands, and every gear with what it is
  // and how it is used; a press on a hit opens it here (ui/phone/14-act.js, «open» with data-hbg)
  const sok = () => species.map(sp => ({k:'art', id:sp, t:[SPECIES[sp].no, SPECIES[sp].en], ord:[[sp], [sp]], tekst:[(SHORT[sp] || ['', ''])[0] + '. ' + (WHERE[sp] || ['', ''])[0], (SHORT[sp] || ['', ''])[1] + '. ' + (WHERE[sp] || ['', ''])[1]]}))
    .concat(GDK.map(g => { const D = GD[g], x = i => [D.lead, D.how, D.buy].map(p => p ? p[i] : '').join(' '); return {k:'redskap', id:g, t:[D.no, D.en], tekst:[x(0), x(1)]}; }));
  return {page, act, st, rel, status, monthsTxt, depthOf, COL, gearRows, gearSp, sok};
})();
