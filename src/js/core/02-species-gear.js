// Placeholder prices (NOK/kg, grade A) – to be tuned
// Species data. av: monthly availability (1 = normal month, damped from 2025 landings); pm: market price, NOK per kg round weight,
// from 2025 fresh landings (Troms for cod/haddock/saithe, national for the rest; cod scaled to the 2026 price level);
// cls: size classes by round weight [from kg, minimum price NOK/kg round, label, hook premium] from Råfisklaget's minimum prices;
// uh: kg round weight per kg gutted without head (the official conversion factors, docs/planer/havsteget-h2-autoline.md 2b: the
// Norwegian-Russian table for 2023 for cod, haddock and Greenland halibut, the Norwegian one with J-128-2018 for the rest; H2b 05.11.2026); size: [median kg, log-spread]; minKg: minimum legal size (released below;
// set from MIN47 below where høstingsforskriften § 47 has one, and where the rule differs by place it is the number north of 62° N outside
// 4 nm, and minKgAt(sp, p) is the one for the place); lw: [a, b] of the length–weight curve W = a L^b g (lwKg; LW0 when not given).
// dep (AR1, steg 172): [the depth the species stands thickest at, the spread (ln), the floor shallower, the floor deeper]; no floors = 0.3.
// From Havforskningsinstituttet's species pages, read 29.11.2026 (docs/planer/arter-og-redskap-kilder-arter.md):
//   cod: the skrei spawns at 60-100 m, the coastal cod lives from the kelp to the shelf edge «ned mot 500 meters dyp»: the shallow side
//     as it was, little left in the deep (0.1)
//   pollack: «40-100 m» over stony ground near the coast: the middle of that (60 m) and narrower, little outside
//   ling: commonest at 300-400 m, found 60-1000 m, the young shallower: 300 m, next to none in the shallows (0.03)
//   tusk: 100-1000 m, the young «ganske grunt»; redfish: 100-500 m: next to none in the shallows (0.03)
//   haddock, saithe and halibut: no depth for the grown fish on the coast was found (saithe 0-300 m, halibut 0-1000 m): as they were
// The floors themselves are the game's (no source gives a share by depth)
// jig (AR4, steg 177, 30.11.2026; Jonas: «Ja, kjør justering»): what the jig takes of the species against the fish that stands there.
// The landing notes for the jig («jukse», boats under 28 m, 2024-2025, fiske.json) are cod and saithe north of Stad: haddock 0-1 %, ling
// and tusk none, while the game's jig took 5-16 % haddock and up to 15 % ling at the best places. The notes join the small cells (under
// 5 t an area and month) into «blandet», so a bycatch on the jig is under-counted there, and they have no jig rows south of Møre at all
// (the independent control, the same day): the direction is the notes', the size the game's own. Haddock 0.5 (0.25 was tried: a jig day
// off Husøy in July, where half the fish is haddock, fell 29 %), ling and tusk 0.4, and cod, saithe and pollack 1.12, so the jig's catch
// in the shallows holds (the regions are measured in docs/systemer/fiskerimodellen.md). 1 where none is given
const SPECIES = {
  // (#611) skreiSize 6.1 kg with 0.36 so the cod's weight over 9 kg matches the landing notes (tests/unit/storrelse611.test.mjs) and the
  // lag's record ceiling, five spreads over it (lagRecCap, 09r-lag.js), stays at the 37 kg the server holds (lag2_rec_put)
  torsk:{no:'Torsk', en:'Cod', jig:1.12, k:0.376, base:1.0, prod:0.6, dep:[70, 1.0, 0.3, 0.1], av:[1,1,1,1,1,1,1,1,1,1.1,1.1,1], skrei:[0.6,2.0,2.5,0.8,0,0,0,0,0,0,0,0.1],
    pmF:[54.3,54.5,53.8,53.5,52.4,52.8,52.9,55.3,58.9,64.1,66.5,60.4], pm:[52.6,55.0,54.5,52.9,43.7,42.4,39.9,42.0,43.3,51.5,51.7,50.9], sig:0.04, size:[2.0, 0.55], skreiSize:[6.1, 0.36], minKg:0.8, uh:1.5, liver:6.5, roe:10,
    cls:[[9, 45.33, 'Over 9 kg'], [6, 43.67, '6–9 kg'], [3.7, 42.00, '3,7–6 kg'], [1.5, 40.33, '1,5–3,7 kg'], [0, 38.67, 'Under 1,5 kg']], ref:2},
  hyse:{no:'Hyse', en:'Haddock', jig:0.5, k:0.297, base:0.55, prod:0.62, dep:[110, 0.9], av:[1.7,2.0,1.4,0.7,0.6,0.6,0.8,0.6,0.8,1.0,0.9,0.8],
    pmF:[43.5,41.9,40.5,39.2,36.9,37.8,37.6,38.0,42.0,47.8,45.7,44.6], pm:[26.4,26.8,25.4,26.8,27.4,26.6,22.9,23.7,28.9,30.1,32.3,32.6], sig:0.03, size:[1.3, 0.4], minKg:0.5, uh:1.4, liver:3.5, roe:7,
    cls:[[1.1, 20.95, 'Over 1,1 kg', 1.128], [0.8, 18.09, '0,8–1,1 kg'], [0, 3.51, 'Under 0,8 kg']], ref:0},
  sei:{no:'Sei', en:'Saithe', jig:1.12, k:0.9, base:0.8, prod:0.5, dep:[45, 1.2], av:[2.1,0.9,0.5,0.6,2.1,1.0,0.6,0.6,0.8,0.7,1.1,1.0],
    pmF:[21.8,22.8,22.2,21.5,22.5,23.2,24.2,23.9,24.9,25.2,23.1,22.5], pm:[21.2,22.4,21.9,20.7,17.6,18.0,17.0,19.1,22.7,24.4,26.2,26.9], sig:0.07, size:[2.0, 0.55], minKg:0.35, uh:1.35, liver:3.5, roe:7,
    cls:[[3.1, 20.51, 'Over 3,1 kg'], [1.6, 19.77, '1,6–3,1 kg'], [0.7, 18.22, '0,7–1,6 kg'], [0, 11.00, 'Under 0,7 kg']], ref:1},
  lyr:{no:'Lyr', en:'Pollack', jig:1.12, k:0.184, base:0.12, prod:0.35, dep:[60, 0.7, 0.15, 0.05], av:[1.4,1.2,1.6,2.0,1.1,0.6,0.5,0.6,0.9,0.7,0.7,0.7],
    pm:[21.4,21.4,20.7,21.4,23.6,24.3,25.0,25.0,25.0,27.9,27.9,27.1], sig:0.03, size:[2.2, 0.4], minKg:0, uh:1.4,
    cls:[[2.8, 21.43, 'Over 2,8 kg'], [1.4, 17.14, '1,4–2,8 kg'], [0, 7.14, 'Under 1,4 kg']], ref:1},
  lange:{no:'Lange', en:'Ling', jig:0.4, k:0.575, base:0.18, prod:0.65, dep:[300, 0.7, 0.03, 0.3], av:[1.0,1.0,1.3,1.6,2.0,1.0,0.5,0.6,0.9,0.7,0.8,0.6],
    pm:[12.9,12.9,13.6,13.6,15.0,14.3,13.6,12.9,13.6,14.3,15.7,15.7], sig:0.03, size:[4.0, 0.5], minKg:0, uh:1.4,
    cls:[[2.8, 13.57, 'Over 2,8 kg'], [1.0, 8.57, '1–2,8 kg'], [0, 4.30, 'Under 1 kg']], ref:0},
  brosme:{no:'Brosme', en:'Tusk', jig:0.4, k:0.400, base:0.2, prod:0.65, dep:[220, 0.7, 0.03, 0.3], av:[1.1,1.1,1.0,0.9,0.8,0.9,0.6,0.7,1.1,1.1,1.5,1.2],
    pm:[12,12,13,12,13,12,11,12,12,12,13,14], sig:0.03, size:[2.2, 0.4], minKg:0, uh:1.4,
    cls:[[1.4, 8.57, 'Over 1,4 kg'], [0, 2.86, 'Under 1,4 kg']], ref:0},
  uer:{no:'Uer', en:'Redfish', k:0.443, base:0.1, prod:0.7, dep:[200, 0.7, 0.03, 0.3], av:[0.8,0.7,1.0,0.8,0.9,1.1,0.7,1.1,1.4,1.6,1.1,0.7],
    pm:[15,14,16,18,19,15,14,17,16,17,18,17], sig:0.03, size:[1.0, 0.35], minKg:0.3, uh:1.7,
    cls:[[0.7, 13.25, 'Over 0,7 kg'], [0, 7.00, 'Under 0,7 kg']], ref:0},
  kveite:{no:'Kveite', en:'Halibut', k:0.56, base:0.05, prod:0.7, dep:[120, 0.9], av:[0.6,0.6,0.6,0.7,0.8,0.8,0.6,0.9,1.5,1.3,1.7,1.8],
    pm:[64.6,63.7,65.5,77.9,87.6,91.2,90.3,93.8,84.1,91.2,98.2,100.9], sig:0.03, size:[12, 0.8], minKg:7.2, maxKg:100, uh:1.35,
    cls:[[67.8, 50.4, 'Over 60 kg'], [45.2, 59.3, '40–60 kg'], [22.6, 68.1, '20–40 kg'], [0, 72.6, '5,3–20 kg']], ref:3},
  // Greenland halibut (blåkveite, Reinhardtius hippoglossoides; 07.10.2026, tilbakemelding #10; the research and the plan in
  // docs/blakveite.md and docs/plan-blakveite.md). A fish of the shelf edge at 500-1000 m (HI): area 'egga' gives where it is along
  // the coast and its depth window (eggaArea in 03-simulation.js), stk its own stock layer, so cod fishing on the banks does not thin
  // it. Size from the coastal catch of 2026 (Råfisklaget: 4 % under 1 kg, 46 % 1-2 kg, 50 % over 2 kg: median 2 kg, spread 0.4);
  // minKg is the minimum size of 45 cm (lw: W = 4.06e-3 L^3.245 g, an East Greenland curve; MIN47 below). cls: Råfisklaget's minimum prices for
  // fresh round A, week 27 2026 (46/47/48 kr under 1.2, 1.2-2.4 and over 2.4 kg); pm: 61 kr/kg was the season's mean in 2026, the
  // months around it an estimate. 98 % is landed round; uh 1.3 (round per gutted kg without head) is an estimate. late: its seeds come
  // after the crab's, so no other species' hotspots, day noise and prices move
  blakveite:{no:'Blåkveite', en:'Greenland halibut', late:true, area:'egga', stk:'bstk', jig:0.03, k:0.6, base:0.5, prod:0.6, dep:[700, 0.3],
    av:[0.8,0.8,0.8,0.9,1.1,1.25,1.25,1.15,1.0,0.9,0.85,0.8], pm:[58,58,58,58,60,61,61,62,62,60,58,58], sig:0.04, size:[2.0, 0.4], minKg:0.9, lw:[4.06e-3, 3.245], uh:1.32,
    cls:[[2.4, 48, 'Over 2,4 kg'], [1.2, 47, '1,2–2,4 kg'], [0, 46, 'Under 1,2 kg']], ref:1},
  // king crab (kongekrabbe, Paralithodes camtschaticus; the key stays 'krabbe' so saves carry over), the user 04.10.2026: «Det er
  // kongekrabbe som gjelder innen fiskerinæringen». Caught in pots and landed alive: Råfisklaget's minimum prices are for live crab
  // only, and dead crab is 0 kr (sell). West of the line at 26° E the fishing is free (J-138-2026: no quota, no minimum size, all king
  // crab caught must be landed, pots without escape vents); east of it is the quota area for Finnmark's own (J-136-2026, 03e-rules.js).
  // There is next to none in Troms (HI's surveys 2023–2026: 0–0.01 crab a pot), more from Sørøya, most west of Nordkapp (kingArea).
  // cls: Råfisklaget's minimum prices for live crab from 5.10.2026 (kr/kg: male A over 3.2 kg 296, 2.2–3.2 kg 291, 1.6–2.2 kg 246,
  // 0.8–1.6 kg 66 west of 26° E only, female 80, damaged male 100; under 0.8 kg is free pricing, 20 kr here is a guess).
  // pm: the first-hand price of male A crab by month, from Råfisklaget's statistics (2025: 436 kr/kg on average, from 151 kr in April to
  // 614 in January; 2026 so far January 608, April 218, June 461, September 398); the months between are interpolated, an estimate
  krabbe:{no:'Kongekrabbe', en:'King crab', shell:true, live:true, k:0.5, base:0.6, prod:0.3, dep:[80, 0.8], av:[1,1,1,1,1,1,1,1,1,1,1,1],
    pm:[610,560,380,190,300,460,450,420,400,420,470,560], sig:0.05, size:[1.5, 0.45], minKg:0, uh:1,
    cls:[[3.2, 296, 'Hann over 3,2 kg'], [2.2, 291, 'Hann 2,2–3,2 kg'], [1.6, 246, 'Hann 1,6–2,2 kg'], [0.8, 66, 'Hann 0,8–1,6 kg'], [0, 80, 'Hunnkrabbe'], [0, 100, 'Skadd hann'], [0, 20, 'Under 0,8 kg']], ref:1},
  // The ocean fleet's species (B2 of docs/planer/bestand-og-flaate.md, valg 4 = A, 01.11.2026): Norwegian spring-spawning herring,
  // mackerel and snow crab, for the fleet's pressure and AIS (B3, H1) only. npc: the player cannot fish, buy or sell them, and they are
  // not in the Fish guide, SP or SHELL until the ocean step; they come last in ALLSP, after the late ones, so no other species' seeds
  // move. Where and when they are is areaF and MIG in 03f-fiske.js (the landing notes and HI); av is flat for that reason. The prices
  // are the landing notes' means by month for 2025 from vessels of 28 m and over (Fiskeridirektoratet, fangstdata 2025, NLOD: Norwegian
  // spring-spawning herring and mackerel in RSW, snow crab frozen; H0 of docs/planer/havsteget.md, 03.11.2026), the months with no
  // landings filled between their neighbours; the class price is the lowest month's, the floor. size and dep are HI's typical figures.
  sild:{no:'Sild', en:'Herring', npc:true, k:1, base:1, prod:0.5, dep:[80, 1.4], av:[1,1,1,1,1,1,1,1,1,1,1,1],
    pm:[11.6,12.4,12.8,12.6,12.4,12.2,12.0,11.6,11.5,11.5,11.6,11.6], sig:0.05, size:[0.35, 0.2], minKg:0.1, uh:1, cls:[[0, 11.5, 'Sild']], ref:0},
  // (MK1, steg 178, 01.12.2026; Jonas 30.11.2026: «innføre flere arter i spillet som feks makrell … som gjør det mulig å fiske andre steder
  // enn i nord»; docs/planer/arter-i-sor.md S1) the mackerel is the player's too, on the jig with the mackerel harp (jigMakF, 03f-fiske.js).
  // ocean: it keeps its place among the ocean fleet's in ALLSP, so no species' seed moves; whole: landed round, not gutted; nostk: no
  // local stock of its own (a migrating stock, held by the quota: the open group's 10 t, J-191-2026 § 17, landConf in 03l-room.js).
  // k: the player's scale (no other part of the game reads the mackerel's density): the best quarter of the places within 20 km of
  // Egersund in August, one hand with the harp, about 195 kg an hour, so a day of eight hours is the landing notes' kilos per landing on
  // the jig for boats under 11 m there (Rogaland, fiske.json 2024-2025: 1 556 kg in August, 1 961 in September). jig: what the plain jig
  // takes of it (feathers and pilk for cod, some mackerel when it stands there; the game's own figure). pm (MK3, steg 189, 02.12.2026;
  // Jonas: «Kystprisen fra sedlene»): the coast fleet's price, the landing notes 2025 for boats under 28 m (Fangstverdi over Rundvekt), on
  // the jig and line in the months they landed 5 t or more (June-November), else all their gears; before, the ocean fleet's (28 m and
  // over: 14.5 kr in June-July, 37-48 in August-October), which paid about 35 % too much in the jig's season
  makrell:{no:'Makrell', en:'Mackerel', ocean:true, whole:true, nostk:true, jig:0.15, k:0.29, base:1, prod:0.5, dep:[40, 1.4], av:[1,1,1,1,1,1,1,1,1,1,1,1],
    pm:[19.7,24.1,20.0,42.8,26.7,27.1,23.4,26.2,30.7,38.0,38.2,43.5], sig:0.05, size:[0.45, 0.25], minKg:0, uh:1, cls:[[0, 14.4, 'Makrell']], ref:0},
  // (H3a of docs/planer/havsteget-h3-snokrabbe.md, 06.11.2026) the snow crab is fished by the player's snow crab vessel too: lic names
  // the permit that may take it (the pots' catch, 10d-snokrabbe.js, not the jig or the fish guide, so it stays npc and last in ALLSP);
  // stk its own stock layer (S.sstk, stkK its size against the fish's, cell1 one value per cell: stockAt). Each crab is drawn with sex, carapace width and weight (SNOC), so
  // size is not used. (H3b, 06.11.2026) It is no longer landed whole: the factory splits it in two clusters (the deck's «gutting»), cooks,
  // freezes and glazes them (the freezers, BOAT.freezeT), and uh is Fiskeridirektoratet's factor from clusters to round weight for the
  // year (snoUh in 10e-krabbefabrikk.js: 1.61 to 2025, 1.49 from 2026), so the hold fills by the clusters' weight and the quota and the
  // price go by the round weight; or it goes live into the tanks (VESSELS tank). cls: the clusters of a hard male and of a soft crab
  // (bløtkrabbe, J-237-2025 § 5), the dead crab (§ 51: landed too, round, for meal; sedlene 2025: 1 kr/kg), and the live crab by the
  // notes' size groups (Størrelsesgruppering) at Råfisklaget's minimum prices from 9.2.2026 (rundskriv 2/2026, a search snippet: 800 g
  // and over 60, 500-800 g 50, 350-500 g 30, under 350 g 5 kr/kg); the clusters' minimum price is 80 kr/kg of product (A, glazed; the
  // price report week 34/2026, a snippet), 54 kr/kg round weight with 1.49. pm and pmL: the price of the clusters and of the live crab by
  // month, kr/kg round weight, from the landing notes of several years (snoPrice in 10e-krabbefabrikk.js has the sources)
  snokrabbe:{no:'Snøkrabbe', en:'Snow crab', npc:true, lic:'krab', shell:true, stk:'sstk', stkK:6, cell1:true, k:1, base:1, prod:0.3, dep:[250, 0.6], av:[1,1,1,1,1,1,1,1,1,1,1,1],
    pm:[104.1,107.5,110.7,101.3,74.1,72.4,70.3,77.1,83.8,90.6,97.3,104.1], pmL:[74.5,75.8,78.7,72.5,69.7,71.1,61.5,64.1,66.7,69.3,71.9,74.5], sig:0.05, size:[0.6, 0.3], minKg:0,
    get uh(){ return typeof snoUh === 'function' ? snoUh() : 1.49; },
    cls:[[0, 54, 'Klør'], [0, 54, 'Klør, bløtkrabbe'], [0, 1, 'Død snøkrabbe'], [0.8, 60, 'Levende, 800 g og over'], [0.5, 50, 'Levende, 500–800 g'], [0.35, 30, 'Levende, 350–500 g'], [0, 5, 'Levende, under 350 g']], ref:0},
  // (MK2, steg 179, 01.12.2026; Jonas: «Ja, samme teine»; docs/planer/arter-i-sor.md S2) the brown crab (taskekrabbe, Cancer pagurus), in
  // the same crab pots as the king crab: the place decides which (the king crab in Finnmark, kingArea; the brown crab where the landing
  // notes have it, fiske.json 'krabbe', from Nordland south, taskeAv in 03f-fiske.js: none where the notes have none). No quota and no limit on pots for
  // the commercial fisher (hi.no, «Taskekrabbe»); the minimum size by the carapace width, 13 cm and 11 cm from Rogaland to Sweden
  // (høstingsforskriften § 47 nr. 28-29, minKgAt). tail: after the ocean fleet's in ALLSP, so no species' seed moves. Landed alive.
  // The catch is calibrated by TK in 10-gear.js against the notes' kilos per pot landing for boats under 11 m (MK2's table in
  // fiskerimodellen.md). pm: the live crab's kr/kg by month in 2025, the whole country, from Fiskeridirektoratet's open
  // landing notes (register.fiskeridir.no/uttrekk/fangstdata_2025.csv.zip, the sluttsedler with product state «Levende»; December, where
  // most lines have no value in the file, at the priced ones' 14.54); the floor (cls) is Råfisklaget's minimum price for 2025-26, 15 kr/kg for
  // male and female crab of at least 13 cm (rundskriv 8/2025). size and the weight at the minimum size (TASKE) are the game's: no
  // length-weight relation was found in HI's pages and reports (they cite Woll et al. 2006 without the figures)
  taskekrabbe:{no:'Taskekrabbe', en:'Brown crab', shell:true, live:true, whole:true, tail:true, k:1, base:0.6, prod:0.4, dep:[25, 0.9], av:[1,1,1,1,1,1,1,1,1,1,1,1],
    pm:[13.69,13.16,12.99,13.44,15.14,15.14,15.32,15.05,14.88,14.79,14.50,14.54], sig:0.05, size:[0.55, 0.3], minKg:0.3, uh:1, cls:[[0, 15, 'Taskekrabbe']], ref:0},
  // (S6, steg 190, 02.12.2026; Jonas: «Sjøkreps i teiner», «Valg når teina settes»; docs/planer/arter-i-sor.md S6) the Norway lobster
  // (sjøkreps, Nephrops norvegicus), in the crab pots set for it (s.kr, 10-gear.js: without the escape vents, which it would walk out
  // of). Where and when: the landing notes' pot fishery by main area and month (krepsAv in 03f-fiske.js, fiske-arter.json), and only
  // deeper than about 20 m (area kreps, 03-simulation.js; HI: «Arten lever på 20–800 meters dyp», on soft bottom of sandy mud or clay
  // where it digs burrows; hi.no, read 02.12.2026). dep: the game's, best around 100 m (Møre's fjords; no depth for the pot fishery in
  // HI's pages), none shallower, a third left deeper. No quota (HI: «Det fastsettes ingen kvoter»; not in the participation regulation
  // for 2026) and no limit on pots; the minimum size 13 cm from the tip of the rostrum to the back of the tail (høstingsforskriften
  // § 47 nr. 22, § 46). The weight at 13 cm, 35 g (minKg): 13 cm total length is about 38-39 mm carapace (30 mm at 101 mm in Irish
  // material) and W = 0.00020 CL^3.32 g for males, 0.00067 CL^2.96 for females (SW Ireland), 37 and 33 g; read in search results
  // 02.12.2026, not in the papers themselves. size (60 g median, the pots take mostly males) is the game's.
  // pm: kr/kg by month in 2025 for boats under 28 m from the landing notes (fiske-arter.json meta krm; 198 kr/kg over the year), the
  // floor (cls) the year's lowest month: no minimum price was read. tail: after the brown crab in ALLSP, so no species' seed moves.
  sjokreps:{no:'Sjøkreps', en:'Norway lobster', shell:true, whole:true, tail:true, k:1, base:0.6, prod:1, dep:[100, 1, 0, 0.3], area:'kreps', av:[1,1,1,1,1,1,1,1,1,1,1,1],
    pm:[223.21,195.68,200.99,203.53,200.46,202.68,198.65,168.81,184.64,188.88,203.5,239.29], sig:0.05, size:[0.06, 0.35], minKg:0.035, uh:1, cls:[[0, 168.8, 'Sjøkreps']], ref:0, nomod:true},
  // (S4, steg 191, 03.12.2026; Jonas: «S4 hummer», «Valg «for hummer»», «Automatisk» påmelding; docs/planer/arter-i-sor.md S4) the
  // European lobster (hummer, Homarus gammarus), in the crab pots set for it (s.hu, 10-gear.js: escape vents of 60 mm, hummerforskriften
  // § 4, where the crab pots' 70/80 mm let it out, § 29). Only in its season (hummerOpen) and where the notes have it in pots (hummerAv in
  // 03f-fiske.js, fiske-arter.json), on hard bottom 5-40 m (HI), none deeper than about 60 m (area hum). Landed alive (live: dead
  // lobster is not paid, as the crabs). The minimum size 90 mm carapace and the maximum under 115 mm from Sweden to Agder (§ 10); their
  // weights, 0.42 and 0.85 kg, are the mean of male and female by Bannister et al. (1983), W = 0.000447 CL^3.01 g (males) and
  // 0.001086 CL^2.896 (females), read in a UK assessment of the methods 03.12.2026, not in the paper. size: the notes' 0.65 kg a lobster
  // (344 kr/kg, 223 kr a lobster, 2025). pm: the notes' kr/kg in October-December 2025 for boats under 28 m (fiske-arter.json meta krm),
  // the year's 344 outside the season (no lawful landings then); the floor the season's lowest. tail: after the Norway lobster in ALLSP
  hummer:{no:'Hummer', en:'European lobster', shell:true, live:true, whole:true, tail:true, k:1, base:0.6, prod:0.4, dep:[20, 0.9, 0.3, 0.2], area:'hum', av:[1,1,1,1,1,1,1,1,1,1,1,1],
    pm:[344,344,344,344,344,344,344,344,344,348.03,334.32,326.62], sig:0.05, size:[0.65, 0.35], minKg:0.42, uh:1, cls:[[0, 326.6, 'Hummer']], ref:0, nomod:true},
  // (steg 192, 03.12.2026; Jonas: «Breiflabb i garna», «Eget breiflabbgarn», «Står i 2–4 døgn», «Garnet kan ikke settes»; docs/planer/
  // arter-i-sor.md «Breiflabb») the anglerfish (breiflabb, Lophius piscatorius), a fish of the bottom (HI: «typisk botnfisk», from the
  // shore down into the deep fjords), taken in the big-mesh monkfish net (NETTY.breiflabb, 360 mm, høstingsforskriften § 19), a little in
  // the cod nets and next to none on the jig and the lines. Where and when: the landing notes' net fishery by main area and month
  // (breiflabbAv in 03f-fiske.js, fiske-arter.json): Møre in June-October, Helgeland, Røstbanken and Vestfjorden in August-October, and
  // through the year in the south. It has its place in the common stock (no stk), so its catch is the shared world's as the cod's is
  // (cheat_sp.nocatch false). The minimum size 60 cm with nets (§ 47 nr. 2, MIN47): with FishBase's Bayesian length-weight for the
  // species (a 0.01585, b 2.92, cm total length; read in a search result 03.12.2026, not on FishBase itself) 2.47 kg. size (6 kg median)
  // and dep (best about 100 m, a third left on either side) are the game's: no weight in the landings and no depth for the net fishery in
  // HI's pages. Landed round (whole), paid by round weight. pm: kr/kg by month in 2025 for boats under 28 m (fiske-arter.json meta krm,
  // 35-39); the floor the year's lowest month: no minimum price was read. No 3D model of its own (nomod: the nets and the deck do not draw
  // it). tail: after the lobster in ALLSP, so no species' seed moves. k: the scale, calibrated with tests/garnkal.py (a string of 30
  // monkfish nets for 48 hours at the best place within 20 km against the notes' kilos per net landing for boats under 11 m; with k 1 the
  // game gave 2.1-2.6 times the notes in Møre, Helgeland and Vestfjorden in June-October, fiskerimodellen.md «Breiflabb»)
  breiflabb:{no:'Breiflabb', en:'Anglerfish', whole:true, tail:true, jig:0.03, k:0.24, base:0.6, prod:0.5, dep:[100, 1.0], av:[1,1,1,1,1,1,1,1,1,1,1,1],
    pm:[37.89,37.72,36.95,38.78,37.43,37.54,36.76,36.52,34.96,36.04,38.23,38.5], sig:0.04, size:[6, 0.5], minKg:2.47, lw:[0.01585, 2.92], uh:1, cls:[[0, 34.96, 'Breiflabb']], ref:0, nomod:true},
  // (S5, steg 193, 03.12.2026; Jonas: «Egen leppefiskteine», «Per stykk, levende», «Én art, tre slag», «Åpen gruppe, 10 000 stk»;
  // docs/planer/arter-i-sor.md S5) the wrasse (leppefisk), caught alive in the small wrasse pots (POTS.lep, 10-gear.js) in summer and sold
  // by the piece to the fish farms as cleaner fish. One species for the quota and the gear (J-246-2025 and J-201-2026: «leppefisk», the
  // quota does not tell the kinds apart), but each fish is drawn as one of three kinds (LEP.k: grønngylt, bergnebb, berggylt) with its own
  // size rule (§ 8) and price a piece; the kind is the lot's class (cls), and a lot weighs its pieces times the kind's mean weight (LEP.w),
  // so the price a kilo of the class pays the price a piece (clsPrice, 03-simulation.js) and every sum of the hold stays a sum of kilos.
  // shell: pot-only and landed alive as the crabs; stk: a stock layer of its own (S.lstk, the crabs' size and regrowth), so the wrasse,
  // the crabs and the lobster in one cell do not fish each other down (takeStock, cheat_sp.nocatch). Where and when: the notes' pot
  // landings by main area and month (lepAv in 03f-fiske.js, fiske-arter.json), shallow (HI's reports: the corkwing thickest at 0-10 m,
  // the goldsinny and the ballan down to about 30 m; the game's dep best about 8 m, area lep half at 32 m and none deeper than about
  // 40 m), only in the season (lepOpen). pm: the kr a kilo of
  // grønngylt, the notes' kr a kilo by month in 2025 for boats under 28 m (fiske-arter.json meta krm) times 1.0765 (16.8 kr a piece at 45 g,
  // against the year's 346.5 kr a kilo at 52 g), 373 outside the season; the floors the season's lowest month. tail: after the anglerfish
  leppefisk:{no:'Leppefisk', en:'Wrasse', shell:true, stk:'lstk', stkK:0.25, live:true, whole:true, tail:true, stkSale:true, k:1, base:0.6, prod:0.5, dep:[8, 0.9, 0.4, 0.15], area:'lep', av:[1,1,1,1,1,1,1,1,1,1,1,1],
    pm:[373,373,373,373,373,373,364.8,372.5,396.3,357.3,373,373], sig:0.05, size:[0.052, 0.3], minKg:0, uh:1, cls:[[0, 357.3, 'Grønngylt'], [0, 670.6, 'Bergnebb'], [0, 144.1, 'Berggylt']], ref:0, nomod:true},
  // (steg 32a, 23.12.2026; Jonas 11.11.2026, V4 A: a species of its own; docs/planer/havsteget-h4-tral.md) the beaked redfish (snabeluer,
  // Sebastes mentella) of the shelf edge at 350-600 m, the cod trawlers' only (lic, the permit's own quota HAVVES in 03d-quota.js; where
  // and when it may be fished: trlSna, 10f-trawl.js). npc: not the coast boat's, so not in SP, the Fish guide, the heat map, the
  // records or the orders; no density of its own (base 0): the trawl's table says how much of it stands where (TRW_T, 10f-trawl.js).
  // Its catch comes off the common stock as the cod's. pm: the notes' kr/kg round weight by month for 2025 from trawlers of 28 m and over
  // (Fiskeridirektoratet, fangstdata 2025, NLOD: Fangstverdi over Rundvekt; 46 000 t, all of it frozen); the floor the lowest month's. uh:
  // round weight over product weight there (1.51-1.54, Japanese cut). size: the game's (HI gives 30-45 cm; no weight in the notes)
  snabeluer:{no:'Snabeluer', en:'Beaked redfish', npc:true, lic:'tral', tail:true, k:1, base:0, prod:1, dep:[450, 0.5], av:[1,1,1,1,1,1,1,1,1,1,1,1],
    pm:[18.8,18.3,16.4,16.1,15.9,16.2,16.8,15.6,16.2,17.9,18.1,20.3], sig:0.03, size:[0.6, 0.3], minKg:0.26, uh:1.53, cls:[[0, 15.6, 'Snabeluer']], ref:0, nomod:true}
};
// pmF (cod, haddock, saithe): the price of fish frozen at sea, by month, from the landing notes for 2025 from vessels of 28 m and over
// (Fiskeridirektoratet, fangstdata 2025, NLOD; kroner a kilo round weight, the frozen lots only; November and December filled between
// their neighbours). A frozen lot sells at it instead of pm (clsPrice, 03-simulation.js). Jonas 03.11.2026: «Prisene skal reflektere
// virkeligheten» (until then frozen fish was paid as fresh, by Råfisklaget's minimum prices, which are the same for both).
// fish are caught by jig, line and net; shellfish only in pots. Everything that loops over fish uses SP; ALLSP adds the shellfish after
// the first fish, the late ones (added after the crab) and last the ocean fleet's (npc), so the per-species seeds (ALLSP.indexOf) keep
// their values. PLAYSP is ALLSP without the ocean fleet's: what the player can fish and the Fish guide and the records show.
// (an ocean species the player fishes too, the mackerel from MK1, keeps its place among the ocean fleet's: ocean)
const SP = Object.keys(SPECIES).filter(sp => !SPECIES[sp].shell && !SPECIES[sp].npc), SHELL = Object.keys(SPECIES).filter(sp => SPECIES[sp].shell && !SPECIES[sp].npc),
  ALLSP = SP.filter(sp => !SPECIES[sp].late && !SPECIES[sp].ocean && !SPECIES[sp].tail).concat(SHELL.filter(sp => !SPECIES[sp].tail), SP.filter(sp => SPECIES[sp].late && !SPECIES[sp].ocean && !SPECIES[sp].tail), Object.keys(SPECIES).filter(sp => (SPECIES[sp].npc || SPECIES[sp].ocean) && !SPECIES[sp].tail), Object.keys(SPECIES).filter(sp => SPECIES[sp].tail)),   // (tail: added after the ocean fleet's, the brown crab from MK2)
  PLAYSP = ALLSP.filter(sp => !SPECIES[sp].npc);
// ---- the minimum sizes (steg 59, 10.11.2026; Jonas 07.11.2026, valg 3 A: «etter § 47 med sonene»). Høstingsforskriften § 47 as read
// on Lovdata 10.11.2026 (FOR-2021-12-23-3910, last amended FOR-2026-10-02-1999; «Det er forbudt å fiske fisk mindre enn:»), in cm: n north
// of 62° N, s south of it, n4 north of 62° N within 4 nm of the baselines (cod, nr. 31 a ii: 55 cm; outside 44, nr. 31 a i), i12 within
// 12 nm of the baselines anywhere (redfish, nr. 32: 32 cm within, 30 outside), kg a weight the rule names itself (halibut, nr. 9: «84 cm
// og 7,2 kg»; 84 cm is about 6-7 kg, so the weight is the one that binds). Pollack, ling and tusk are not in the list, so they have
// none. Saithe with purse seine (nr. 20 c) is not the player's gear. King crab (13 cm in the quota area east of 26° E) is fished in the
// game only west of it (03e-rules.js kc2), where there is none; the snow crab has SNOC.minCW (10d-snokrabbe.js); the ocean fleet's
// herring and mackerel (npc) keep their minKg. Inside the baselines is within 4 nm (blNm is 0 there).
const MIN47 = {torsk:{n:44, s:40, n4:55}, hyse:{n:40, s:32}, sei:{n:45, s:40}, uer:{n:30, s:30, i12:32}, snabeluer:{n:30, s:30, i12:32}, kveite:{n:84, s:84, kg:7.2}, blakveite:{n:45, s:45}, breiflabb:{n:60, s:60}};   // (breiflabb, steg 192: § 47 nr. 2, 60 cm with nets)
// length to weight, W in kg for L in cm: W = a L^b g with the species' lw, or LW0, the model's curve for the rest (0.0068 L^3.1 g, Fulton's
// condition about 0.9-1.0 at 40-55 cm). netLen in 10-gear.js is LW0's inverse, so for every species without an lw of its own the length
// the nets select by and the length the rule measures are the same (the Greenland halibut's nets still go by LW0, as before). The species' own curves from HI or FishBase were not reachable from the session that set this (backloggen)
const LW0 = [0.0068, 3.1];
function lwKg(sp, cm){ const c = (SPECIES[sp] && SPECIES[sp].lw) || LW0; return c[0] * Math.pow(cm, c[1]) / 1000; }
// the place's zone for § 47, kept for the last position asked (the jig asks for every fish, at the same spot for a minute)
let MZ = null;
// (the distance to the baseline, a walk along the whole of it, only for the species whose rule asks for it: cod and redfish)
function minZone(p){ if (!(MZ && MZ.x === p.x && MZ.y === p.y)) MZ = {x:p.x, y:p.y, n62:LL(p).lat >= 62, nm:null}; return MZ; }
const minNm = z => z.nm != null ? z.nm : (z.nm = blNm(z));
// the minimum size in cm for a species at a place (without one: north of 62° N outside 4 and 12 nm), 0 for none
function min47Cm(sp, p){ return RB.minCm(sp, p); }   // (the coast's own, 01f-land.js; Norway's below)
function minCmNo(sp, p){ const M = MIN47[sp]; if (!M) return 0; if (!p) return M.n; const z = minZone(p);
  if (M.i12 != null && minNm(z) < 12) return M.i12; if (M.n4 != null && z.n62 && minNm(z) < 4) return M.n4; return z.n62 ? M.n : M.s; }
// … and in kg: what weighs less is under the minimum size and goes back (the ones § 47 does not list keep SPECIES.minKg: 0, or the npc's)
// the brown crab (MK2): 13 cm across the carapace, and 11 cm from Rogaland to the Swedish border (§ 47 nr. 28-29; hi.no: «Minstemålet nord
// for Rogaland er på 13 cm skallbredde, fra Rogaland til svenskegrensen er det 11 cm»; the line at 59.5° N, the border of Rogaland and
// Vestland on the coast, is the game's). The weight at those widths, 0.3 and 0.2 kg, is the game's estimate: no source was found
const TASKE = {cm:[13, 11], lat:59.5, kg:[0.3, 0.2]};
const taskeSouth = p => !!p && natLL(p).lat < TASKE.lat;
// (S4) the lobster (hummerforskriften §§ 8, 10, 11, read on Lovdata 02.12.2026, FOR-2021-12-23-3890 with J-140-2026): the season from
// 1 October 08:00 to 30 November from Sweden to and with Vestland, to 31 December north of it. Vestland's border with Møre og Romsdal (the
// game's line): north of 62.2° N is Møre, and between 62.0° and 62.2° N east of 5.45° E (Vanylven, Volda, Ørsta, Hjørundfjorden and
// Geirangerfjorden are Møre; Stad is Vestland). The minimum 90 mm carapace (0.42 kg) everywhere and the maximum under 115 mm (0.85 kg)
// from Sweden to and with Agder (the game's line: east of 6.45° E south of 58.5° N, Agder's coast from Åna-Sira, and east of 8° E up to the
// Oslo fjord; inner Ryfylke, Lysefjorden to Sandsfjorden, is Rogaland's); rogn: the share of the catch that carries roe (§ 11: let go), the game's estimate
const HUM = {kg:[0.42, 0.85], rogn:0.1};
const hummerAgder = p => { if (!p) return false; const ll = natLL(p); return ll.lat < 59.95 && (ll.lon > 8 || (ll.lon > 6.45 && ll.lat < 58.5)); };
const hummerSouth = p => { if (!p) return false; const ll = natLL(p); return !(ll.lat >= 62.2 || (ll.lat >= 62 && ll.lon >= 5.45)); };
function hummerOpen(p, H){ return RB.sesong('hummer', p, H); }   // (this, lepOpen and lepWhen: the coast's own, 01f-land.js; Norway's below)
function lepOpen(p, H){ return RB.sesong('leppefisk', p, H); }
function lepWhen(p, H){ return RB.sesongNar('leppefisk', p, H); }
function hummerOpenNo(p, H){ const g = gDate(H), m = g.getUTCMonth(), d = g.getUTCDate(), h = g.getUTCHours();
  if (m < 9 || (m === 9 && d === 1 && h < 6)) return false;   // (08:00 Norwegian summer time on 1 October is 06:00 UTC)
  const L = gDate(H + 1); if (L.getUTCFullYear() !== g.getUTCFullYear()) return false;   // (the end in Norwegian time, UTC+1 in November and December)
  return L.getUTCMonth() < 11 || !hummerSouth(p); }
// (S5) the wrasse (J-246-2025 for 2026 and J-201-2026 for 2027, read on fiskeridir.no 03.12.2026). § 4: closed south of 62° N until
// 13 July 08:00 (2027: 12 July) and north of it until 27 July 08:00 (2027: 26 July), and everywhere from 20 October 20:00 (Norwegian
// summer time, UTC+2); later years keep 2027's dates (the game's). § 8: no wrasse under 11 cm, grønngylt under 12 cm, berggylt under 22
// or over 28 cm. § 3: the open group's maximum quota 10 000 a vessel (q; the player has no closed-group right, Jonas: «Åpen gruppe»).
// § 16: at most 100 pots from Sweden to and with Agder, 400 from Rogaland north (n; Agder's line the lobster's, hummerAgder).
// The kinds k (grønngylt, bergnebb, berggylt): w the mean weight of a piece landed in 2025 (fiske-arter.json meta art: 183 t and 4.06
// million, 26 t and 1.07 million, 72 t and 0.27 million), cm the length drawn for each fish (mean and spread, the game's), min and max
// § 8. The shares of the kept pieces by region (sh: south of Lista, Lista to 62° N, north of 62° N) are sak 19/2025's table 2.3 for
// 2025 (Fiskeridirektoratet): 11/229/18, 4 043/534/217 and 0/302/35 thousand; the pots take them before the size rule, so each is
// divided by its kind's share kept (lepDraw)
const LEP = {q:10000, n:[100, 400], k:['grønngylt', 'bergnebb', 'berggylt'], no:['Grønngylt', 'Bergnebb', 'Berggylt'], en:['Corkwing wrasse', 'Goldsinny wrasse', 'Ballan wrasse'],
  w:[0.045, 0.024, 0.266], cm:[[14, 2], [13, 1.6], [25, 5]], min:[12, 11, 22], max:[0, 0, 28], sh:[[11, 229, 18], [4043, 534, 217], [0, 302, 35]],
  open:{2026:[[6, 13], [6, 27]], 2027:[[6, 12], [6, 26]]}, lista:6.65};
// the region of the quota for the kinds: 0 south of Varnes fyr on Lista (east of 6.65° E south of 59° N), 1 Lista to 62° N, 2 north of it
const lepReg = p => { if (!p) return 1; const ll = natLL(p); return ll.lat >= 62 ? 2 : ll.lat < 59 && ll.lon > LEP.lista ? 0 : 1; };
function lepOpenNo(p, H){ const g = gDate(H), y = g.getUTCFullYear(), O = LEP.open[y] || LEP.open[2027], o = O[p && natLL(p).lat >= 62 ? 1 : 0];
  const a = Date.UTC(y, o[0], o[1], 6), b = Date.UTC(y, 9, 20, 18); return +g >= a && +g < b; }
// the next opening as words, from the season's year (this year's until it closes, else next year's) [no, en], and its J-melding
function lepWhenNo(p, H){ const g = gDate(H), y0 = g.getUTCFullYear(), y = +g >= Date.UTC(y0, 9, 20, 18) ? y0 + 1 : y0, o = (LEP.open[y] || LEP.open[2027])[p && natLL(p).lat >= 62 ? 1 : 0];
  return [o[1] + '. juli ' + y + ' kl. 08', o[1] + ' July ' + y + ' at 08:00', y >= 2027 ? 'J-201-2026' : 'J-246-2025']; }
// the share of a kind that passes § 8 (the normal spread of LEP.cm between min and max)
const lepKeep = k => { const [m, sd] = LEP.cm[k], F = x => 0.5 * (1 + Math.tanh(0.7978845 * (x + 0.044715 * x * x * x))); return (LEP.max[k] ? F((LEP.max[k] - m) / sd) : 1) - F((LEP.min[k] - m) / sd); };
// the region's mix in the pots: p the share of each kind caught (before § 8), w the mean weight of a fish caught (the pots fill by it,
// soakHour), kn the share kept and kw the kilos kept, per fish caught (the calibration, tests/leppekal.py)
function lepMix(p){ const r = lepReg(p), M = LEP.mix || (LEP.mix = []); if (M[r]) return M[r]; const v = LEP.sh[r].map((x, k) => x / lepKeep(k)), tot = v.reduce((a, x) => a + x, 0), q = v.map(x => x / tot);
  return M[r] = {p:q, w:q.reduce((a, x, k) => a + x * LEP.w[k], 0), kn:q.reduce((a, x, k) => a + x * lepKeep(k), 0), kw:q.reduce((a, x, k) => a + x * lepKeep(k) * LEP.w[k], 0)}; }
// one wrasse as it comes up: its kind (the region's shares before the size rule) and length; ok whether § 8 lets it be kept
function lepDraw(p){ const q = lepMix(p).p; let r = Math.random(), k = 0;
  while (k < 2 && r >= q[k]){ r -= q[k]; k++; } const R = lepRegl(p), cm = Math.round((LEP.cm[k][0] + LEP.cm[k][1] * gauss(Math.random(), Math.random())) * 10) / 10;
  return {k, cm, w:LEP.w[k], ok:cm >= R.min[k] && !(R.max[k] && cm > R.max[k])}; }
function minKgAt(sp, p){ return RB.minKg(sp, p); }   // (01f-land.js)
function minKgNo(sp, p){ if (sp === 'taskekrabbe') return TASKE.kg[taskeSouth(p) ? 1 : 0]; const M = MIN47[sp]; if (!M) return SPECIES[sp].minKg || 0; return M.kg != null ? M.kg : lwKg(sp, min47Cm(sp, p)); }
// (SPECIES.minKg, the weight without a place, is set when the coast's rulebook comes in force: rbVelg, 01f-land.js)
// a fish that goes over the side as it comes up: under the minimum size where it was caught, a halibut over maxKg (100 kg, about 200 cm)
// or in its closed season (§ 39, kveiteClosed in 03-simulation.js). The jig, the jig game, the gear in the sea and the first trip ask this
function letGo(sp, w, p, H){ return RB.slipp(sp, w, p, H); }   // (01f-land.js)
function letGoNo(sp, w, p, H){ const s = SPECIES[sp]; return w < minKgAt(sp, p) || !!(s.maxKg && w > s.maxKg) || (sp === 'kveite' && kveiteClosed(H)) ||
  (sp === 'hummer' && ((hummerAgder(p) && w >= HUM.kg[1]) || Math.random() < HUM.rogn || (H != null && !hummerOpen(p, H)))) || (sp === 'leppefisk' && H != null && !lepOpen(p, H)); }   // (S5: the wrasse's closed season, § 4; its sizes are the kind's, lepDraw in landFish)   // (S4: the maximum in the south, the roe, the season; § 12: let go at once)
// live fish over the quota goes back (#341; høstingsforskriften FOR-2021-12-23-3910 § 51 a, read on Lovdata 05.12.2026: «Levedyktig fangst
// høstet i strid med bestemmelser gitt i eller med hjemmel i havressursloven. Slik fangst skal straks slippes på sjøen»): a fish that would
// mostly be confiscated if it went in the hold now (confMore in 03l-room.js, landConf's own rules), and that is alive as it comes up. The
// share alive by gear (how, addCatch's opt.how): the jig and the jig game always, the line a share (the rest is dead and landed: § 51 c
// leaves the listed species no exception), nets and the rest never. Start values. The line's 0.8 is under the 96 % that lived when longline
// Greenland halibut were tagged with care (Simonsen & Treble 2003, J. Northw. Atl. Fish. Sci. 31: 373-385), for rougher handling. Shellfish are not let go here
// (the snow crab over its minimum size is always landed)
const RELEASE = {juksa:1, line:0.8};
// the same rule told to the player: the status box while relNow holds (short), the Kvote app's full-quota cards and Regler › Lær mer
// (long). The gears as RELEASE has them: nets, pots and the rest are landed
const REL_RULE = {
  short:['Over kvoten eller bifangstgrensen: levende fisk på juksa og line slippes ut, resten tas inn og inndras.', 'Over the quota or the bycatch limit: live fish on the jig and line is released, the rest is kept and confiscated.'],
  long:['Fisk som ville blitt inndratt ved levering (over kvoten eller bifangstgrensen), slippes straks ut igjen når den kommer levende opp på juksa eller line: all fisk på juksa og det meste på line. Fisk fra garn og teiner, og død fisk fra line, tas om bord og inndras ved levering.',
    'Fish that would be confiscated at the landing (over the quota or the bycatch limit) goes straight back to the sea when it comes up alive on the jig or the line: all fish on the jig and most on the line. Fish from nets and pots, and dead fish from the line, comes aboard and is confiscated at the landing.']};
// the answer is kept while it cannot change, so a haul does not ask landConf for every fish (the control of #341: 10 µs a fish with 60 rows
// in the hold, 0.3 ms with 3 000). Under the quota, a probe of RELW kg that would lose nothing lets that many kg of the species in without
// asking again, while the boat, the group, the quota and the hour are the same and the hold has not shrunk (more of anything else only
// widens the shares). Over it, fish let go one after another leave the hold as it was, so the answer stands. A failing landConf lets
// nothing go: the fish is landed, as before #341
const RELW = 200;
let relRoom = null, relLast = null, relErr = false;
function relLive(sp, kg, how, H){
  const f = RELEASE[how]; if (!f || SPECIES[sp].shell) return false;
  if (f < 1 && Math.random() >= f) return false;   // dead as it comes up: landed, whatever the quota
  let tot = 0, mine = 0; for (const x of S.hold){ tot += x.kg; if (x.sp === sp) mine += x.kg; }
  const k = S.cur + '|' + sp + '|' + how + '|' + Math.floor(S.t / 60) + '|' + access() + '|' + JSON.stringify(quotaState()), R = relRoom;
  if (R && R.k === k && tot >= R.tot - 1e-9 && mine + kg - R.mine <= RELW){ R.tot = tot; return false; }
  const hk = k + '|' + S.t + '|' + S.hold.length + '|' + tot.toFixed(4); if (relLast && relLast.k === hk) return relLast.r;
  try {
    if (confMore(sp, RELW, H, how) <= 1e-6){ relRoom = {k, tot, mine}; return false; }
    relRoom = null; const r = confMore(sp, kg, H, how) > kg / 2; relLast = {k:hk, r}; return r;
  } catch (e){ if (!relErr){ relErr = true; console.error(e); } return false; }
}
// counted, and said once a half day for each species (the line hauled while the game was shut lets many go at once)
function relNote(sp, kg){
  const R = S.stats.relQ || (S.stats.relQ = {}); R[sp] = (R[sp] || 0) + kg;
  const T = S.relTold || (S.relTold = {}); if ((T[sp] || -1e9) > S.t - 720) return; T[sp] = S.t;
  const n = SPECIES[sp].no || sp, ne = SPECIES[sp].en || n;
  log(n + ' som ville blitt inndratt ved levering, slippes levende ut igjen, slik reglene krever' + lovR('slipp', 0) + '.', ne + ' that would be confiscated at the landing goes back alive, as the rules require' + lovR('slipp', 1) + '.');
}
// ---------- vessels, equipment, crew ----------
// The vessels, from the open starter boat to the ocean fleet. Every rule reads these fields, never the key:
//  len, beam, draft (m), disp (displacement loaded, tonnes; an estimate), holdCap, iceCap (kg), fuelCap (L), hp, vmax, vcruise (kn),
//  accel (kn a minute), turnR (m, 3D), planing, outboard, diesel, fuelK, risk [hs warn, hs danger, wind warn, wind danger], sea (speed
//  lost per m of wave), crewMax (besides you), berths (bunks where the crew can rest at sea; none means only the quay counts as rest),
//  tubCap (bleeding tub, kg), land ('tub'; 'box' was the open boats' boxes before 04.11.2026), kar (an open boat's fish tubs on deck, core/07f-kar.js: n her own, max the places), std (equipment it comes with), rigs (the kinds of fishing it can be rigged for),
//  mottak (an ocean vessel's gear groups a plant must take in, mottak.json gear: Trål, Not, Konvensjonelle; 06b-coastports.js portWhy),
//  jukseMax, gearMax, svcH (engine hours between services), svcCost, svcJobH (yard hours until 05.10.2026; every yard job takes YARD_H now, core/06-services.js), cls ('open', 'kyst' or 'hav': the market
//  tab), price, isNew (built to order), year, desc.
// Schema v2 (docs/batplan.md del 4, Jonas 17.10.2026; vesseltest.py refuses a boat without every field): hullMat (tre, alu, glassfiber,
// stål), hold {kind: dekk (boxes and tubs on deck, no insulation), rom (a hold with ice), frys (freezer), rsw (chilled tanks); m3},
// deckCargo (kg of freight on deck, not in the hold), iceMaker and gutMachine (kg a day and kg an hour, 0 without; only over 14.99 m),
// freezeT and plantLph (an ocean vessel's plate freezers, kg of product a day, and her generators' litres an hour at sea while not under
// way; optional, H2b 05.11.2026: 05-vessels.js deckMinute and plantFuel),
// air (m, Autonav 2.0 F1, steg 141, 23.11.2026; Jonas' choice 6: «Ekte høyder»): her highest point over the waterline, with the mast,
// the lanterns and the whip aerials, as her 3D model is drawn: the top of lod0 in src/data/boat-*.b64 over the model's waterline
// (y = 0, the empty boat's), read with the game's own decoder and held against the constant in her Blender script (tools/boats/*.py;
// the table with each top and its line: docs/planer/autonav-2-0.md «Båtenes høyde»). Before: 0.35 x the length, at most 16 m
// (11b-obstacles.js obsAir), which only the skiff and the wooden boat stayed under. What she can sail under asks this (17-farbar.js),
// lph (litres an hour at cruising speed, the truth the burn curve is scaled to: fuelK is derived), cabins, fac {house: open, hardtop or
// hus; shelter over the working deck; galley: none, plate or bysse; wc; dry (drying room); mess}, stations {table, hauler: how many work
// there at once}, crane (tonnes, 0 without), quay (-1: she lies with her port side to the quay, where her deck crane stands, F22 OB4
// 11.11.2026; left out: starboard, 07-harbours.js berthSide), plates (true: a steel ship whose model has smooth sides, so the 3D view
// draws the welds and the plates on them, view3d/12b-staal.js; left out where the model has its plates itself). vesselDerive adds fuelK, range (nm), watch (a 2+2 watch is possible), haulers and openOk.
const VESSELS = {
  skiff:{name:{no:'Aluminiumsbåt 19 fot (5,9 m), 60 hk påhengs', en:'19 ft aluminium boat (5.9 m), 60 hp outboard'}, len:5.9, beam:2.45, draft:0.6, air:2.07, disp:1.0, holdCap:500, iceCap:150, fuelCap:90, hp:60, engine:{no:'60 hk påhengsmotor, bensin', en:'60 hp petrol outboard'},
    vmax:24, vcruise:18, accel:10, turnR:35, planing:true, outboard:true, diesel:false, risk:[1.0, 1.8, 10.8, 13.9], sea:0.45, crewMax:1, berths:0, tubCap:60, land:'tub', std:[],
    rigs:['juksa', 'line', 'garn'], jukseMax:2, gearMax:{garn:6, stamp:4}, svcH:100, svcCost:3500, svcJobH:3, cls:'open', price:95000, year:2008,
    hullMat:'alu', kar:{n:1, max:1}, hold:{kind:'dekk', m3:0.8}, deckCargo:150, iceMaker:0, gutMachine:0, lph:11, cabins:0, fac:{house:'open', shelter:false, galley:'none', wc:false, dry:false, mess:false}, stations:{table:1, hauler:1}, crane:0,
    desc:{no:'Åpen aluminiumsbåt med midtkonsoll, sete og fordekk, og påhengsmotor. Rask og billig, men liten og våt i sjøgang. Garna trekkes for hånd over ripa, og det er ikke plass til teiner.', en:'Open aluminium boat with a centre console, a seat, a casting deck and an outboard. Fast and cheap, but small and wet in a sea. The nets are drawn by hand over the rail, and there is no room for pots.'}},
  // Father's old boat, the first one (Jonas 05.10.2026: «en 23fot trebåt med innenbords semidiesel ... topphastigheten skal være 7
  // knop», the rest made up from the skiff's): hold, ice, crew and gear as the skiff, a semi-diesel single that sips diesel (semi: the
  // engine's own sound and its black puffs, ui/10e-sound.js and view3d.js; rpm 340 idle as in Jonas's video, 850 at most, his word), heavier and kinder in a sea than the aluminium boat
  trebat:{name:{no:'Trebåt 23 fot (7,0 m), 8 hk semidiesel', en:'23 ft wooden boat (7.0 m), 8 hp semi-diesel'}, len:7.0, beam:2.26, draft:0.62, air:2.09, disp:1.9, holdCap:500, iceCap:150, fuelCap:60, hp:8, engine:{no:'8 hk semidiesel, én sylinder', en:'8 hp semi-diesel, single cylinder'},
    vmax:7, vcruise:6, accel:2, turnR:28, planing:false, outboard:false, diesel:true, semi:true, rpm:[340, 850], risk:[1.2, 2.0, 11, 14.5], sea:0.3, crewMax:1, berths:0, tubCap:60, land:'tub', std:[],
    rigs:['juksa', 'line', 'garn'], jukseMax:2, gearMax:{garn:6, stamp:4}, svcH:120, svcCost:2000, svcJobH:4, cls:'open', price:45000, year:1956,
    // no pots (OB1; Jonas 09.11.2026: «Jeg tror ikke den trebåten skal kunne holde på med krabbeteiner. Det har den åpenbart ikke plass
    // til. Det må i så fall oppdateres i databladet til båten og gjøres slik at spillere ikke kan kjøpe det til den båten heller»), and the
    // skiff the same (valg 23 A): rigs has no teiner, so the pot hauler, the crab tank and the pots do not fit (equipFits fit.rig, potsUnfit
    // in 10-gear.js for a save that had them). Nets she draws by hand over the rail (valg 21 B, handGear in 10-gear.js: no net hauler under 7.5 m)
    // bare: she carries only what she was built with (Jonas 09.11.2026: «Det finnes ikke en gammel trebåt i verden med badestige
    // hengende på siden»): no ladder aft and no lifebuoy (lsaOf), and no fishing lights, she jigs and draws her gear by hand (vessel3d.js lanterns)
    bare:true, hullMat:'tre', kar:{n:1, max:1}, hold:{kind:'dekk', m3:0.8}, deckCargo:200, iceMaker:0, gutMachine:0, lph:1.0, cabins:0, fac:{house:'open', shelter:false, galley:'none', wc:false, dry:false, mess:false}, stations:{table:1, hauler:1}, crane:0,
    desc:{no:'Gammel, klinkbygd og spissgattet trebåt med motorkasse midtskips og rorkult. Treverket er grått og slitt, men skroget er tett. Hun går i 7 knop og bruker nesten ikke diesel. Garna trekkes for hånd over ripa, og det er ikke plass til teiner.', en:'An old clinker-built double-ended wooden boat with the engine box amidships and a tiller. The wood is grey and worn, but the hull is tight. She makes 7 knots and hardly uses any diesel. The nets are drawn by hand over the rail, and there is no room for pots.'}},
  // no pots on the snekke either (Jonas 09.11.2026, OB6, valg 24 A: «Om båten ikke har plass til teiner på en realistisk måte, skal den ikke
  // drive med teiner»): the 1.4 m pot has no flat place on her 1.8 m sole that is not a catch tub, the helm seat, the ice box or a person;
  // as on the wooden boat, rigs without teiner keeps the pot hauler, the crab tank and the pots off her (equipFits fit.rig, potsUnfit)
  snekke:{name:{no:'Plastsnekke 26 fot, 30 hk diesel', en:'26 ft fibreglass snekke, 30 hp diesel'}, len:7.9, beam:2.7, draft:1.2, air:3.9, disp:3.0, holdCap:1000, iceCap:400, fuelCap:220, hp:30, engine:{no:'30 hk innenbords diesel', en:'30 hp inboard diesel'},
    vmax:8, vcruise:7, accel:3, turnR:45, planing:false, outboard:false, diesel:true, risk:[1.5, 2.5, 12.5, 16], sea:0.22, crewMax:1, berths:0, tubCap:150, land:'tub', std:['plotter', 'vhf'],
    rigs:['juksa', 'line', 'garn'], jukseMax:2, gearMax:{garn:15, stamp:10}, svcH:250, svcCost:6000, svcJobH:5, cls:'open', price:245000, year:1994,
    hullMat:'glassfiber', kar:{n:2, max:2}, hold:{kind:'dekk', m3:1.8}, deckCargo:300, iceMaker:0, gutMachine:0, lph:3.0, cabins:0, fac:{house:'hardtop', shelter:false, galley:'none', wc:false, dry:false, mess:false}, stations:{table:1, hauler:1}, crane:0,
    desc:{no:'Plastsnekke med klinkmønster i skroget, ruff forut, vindskjerm med hardtopp over styreplassen og åpen cockpit akter til redskapen. Sparsommelig og sjøsterk for størrelsen. Det er ikke plass til teiner i cockpiten.', en:'Fibreglass snekke with a clinker-look hull, a cabin forward, a windscreen with a hard top over the helm and an open cockpit aft for the gear. Economical and seaworthy for her size. There is no room for pots in the cockpit.'}},
  // the 31 ft fibreglass sjark that became the standard Norwegian sjark from the late 1970s (the Viksund 31 Sjark; the make is only named
  // here). Measures from the registers and used-boat listings read 17.10.2026: 9.26–9.45 x 3.05–3.30 m, draft 1.2–1.5 m by the load, 5–6 t
  // as a working boat, 68–120 hp, 8 knots (the sources are in tools/boats/plast31.py). A used one of 1992: step 3 of the ladder (docs/batplan.md del 9)
  plastsjark:{name:{no:'Plastsjark 31 fot (9,45 m), 100 hk', en:'31 ft fibreglass sjark (9.45 m), 100 hp'}, len:9.45, beam:3.3, draft:1.35, air:5.7, disp:6, holdCap:3500, iceCap:1200, fuelCap:600, hp:100, engine:{no:'100 hk diesel', en:'100 hp diesel'},
    vmax:8.5, vcruise:7.5, accel:3, turnR:60, planing:false, outboard:false, diesel:true, risk:[2.2, 3.5, 14, 18], sea:0.17, crewMax:2, berths:2, tubCap:250, land:'tub', std:['plotter', 'vhf'],
    rigs:['juksa', 'line', 'garn'], jukseMax:4, gearMax:{garn:30, stamp:18}, svcH:220, svcCost:9000, svcJobH:6, cls:'open', price:850000, year:1992,
    hullMat:'glassfiber', hold:{kind:'rom', m3:6}, deckCargo:800, iceMaker:0, gutMachine:0, lph:8, cabins:1, fac:{house:'hus', shelter:false, galley:'plate', wc:false, dry:false, mess:false}, stations:{table:1, hauler:1}, crane:0,
    desc:{no:'Den vanlige plastsjarken fra åttitallet: styrhus forut med to køyer i ruffen under baugen, og åpent arbeidsdekk akter med lasterom og skyvedør inn til styrhuset. Langsom, sparsommelig og lett å drive alene. Det er ikke plass til kongekrabbeteiner på dekk.', en:'The common fibreglass sjark of the eighties: the wheelhouse forward with two berths in the cabin under the bow, and an open working deck aft with the hold and a sliding door into the wheelhouse. Slow, frugal and easy to run alone. There is no room for king crab pots on her deck.'}},
  // the conical king crab pots (OB16, valg 25 A, Jonas 09.11.2026): a boat has room for as many pots as the stacks on her deck hold
  // (tools/boats/potplaces.json: the new speed sjark 24, kyst21 30, the used speed sjark and the breisjark one stack of 6), and the
  // havsjark and kyst15 none (no floor for a 1.45 m ring clear of the hauler, the crew and the tank), so rigs has no teiner there,
  // (and the plastsjark, OB7 09.11.2026: her deck aft takes a stack or the place where a pot is tipped and emptied, not both; Jonas:
  // «Ingen teiner»)
  // as on the snekke (valg 24 A); potsUnfit takes off what an old save has over that
  sjark:{name:{no:'Havsjark 35 fot (10,6 m) med bakk og styrhus', en:'35 ft havsjark (10.6 m) with forecastle and wheelhouse'}, len:10.57, beam:4.1, draft:1.6, air:8.61, disp:12, holdCap:6500, iceCap:2000, fuelCap:900, hp:180, engine:{no:'180 hk diesel', en:'180 hp diesel'},
    vmax:10, vcruise:8.5, accel:3, turnR:70, planing:false, outboard:false, diesel:true, risk:[2.5, 3.8, 15, 19], sea:0.14, crewMax:3, berths:4, tubCap:300, land:'tub', std:['plotter', 'vhf'],
    rigs:['juksa', 'line', 'garn'], jukseMax:5, gearMax:{garn:40, stamp:24}, svcH:250, svcCost:14000, svcJobH:8, cls:'open', price:1150000, year:1985,
    hullMat:'glassfiber', hold:{kind:'rom', m3:11}, deckCargo:1500, iceMaker:0, gutMachine:0, lph:12, cabins:1, fac:{house:'hus', shelter:false, galley:'plate', wc:true, dry:false, mess:false}, stations:{table:2, hauler:1}, crane:0,
    desc:{no:'Tung og sjøsterk havsjark med styrhus midtskips på en kort bakk, lasterom og redskapsrom akter og styttesegl på aktermasten. Rommet tar 6,5 tonn. Det er ikke plass til kongekrabbeteiner på dekk.', en:'A heavy, seaworthy havsjark with the wheelhouse amidships on a short forecastle, the hold and a gear room aft and a riding sail on the mizzen. The hold takes 6.5 tonnes. There is no room for king crab pots on deck.'}},
  hurtigsjark:{name:{no:'Brukt hurtigsjark 10,99 m, 500 hk', en:'Used 10.99 m speed sjark, 500 hp'}, len:10.99, beam:3.9, draft:1.6, air:9.35, disp:12, holdCap:5000, iceCap:1600, fuelCap:1500, hp:500, engine:{no:'500 hk diesel', en:'500 hp diesel'},
    vmax:22, vcruise:17, accel:9, turnR:75, planing:true, outboard:false, diesel:true, risk:[2.3, 3.6, 14.8, 18.5], sea:0.15, crewMax:2, berths:2, tubCap:350, land:'tub', std:['plotter', 'vhf'],
    rigs:['juksa', 'line', 'garn', 'teiner'], jukseMax:3, gearMax:{garn:50, stamp:26, teine:6}, svcH:300, svcCost:18000, svcJobH:9, cls:'open', price:4900000, year:2009,
    hullMat:'glassfiber', hold:{kind:'rom', m3:8}, deckCargo:1200, iceMaker:0, gutMachine:0, lph:55, cabins:1, fac:{house:'hus', shelter:false, galley:'plate', wc:true, dry:false, mess:false}, stations:{table:2, hauler:1}, crane:0.5,
    desc:{no:'Planende sjark i glassfiber med styrhus forut. Rask til feltet og hjem igjen, men tørst.', en:'Planing fibreglass sjark with the wheelhouse forward. Fast to the grounds and home again, but thirsty.'}},
  // ---- three boats made for certain species (steg 272, 22.12.2026, Jonas: «vi kan sannsynligvis lage båter som er mer spisset inn mot
  // spesifike arter»; docs/planer/nye-bater.md has the wishes, the measures and the measured income that set these numbers). They went out
  // with lock:true first and for sale in a later release: that one can be rolled back, and the one before must know the type, or a game that
  // owns one does not open (docs/systemer/baater.md «En ny båttype går ut i to slipp»). The pot catamaran for the shellfish:
  // two hulls, a flat deck for two stacks of pots, one man, the catch in three tubs on deck
  teinekat:{name:{no:'Teinekatamaran 9,2 m, 2 × 115 hk', en:'9.2 m pot catamaran, 2 × 115 hp'}, len:9.2, beam:3.6, draft:0.5, air:5.25, disp:4.2, holdCap:1500, iceCap:500, fuelCap:500, hp:230, engine:{no:'2 × 115 hk påhengsmotor, bensin', en:'2 × 115 hp petrol outboards'},
    vmax:25, vcruise:18, accel:8, turnR:45, planing:true, outboard:true, diesel:false, risk:[1.6, 2.6, 12.8, 16.4], sea:0.2, crewMax:1, berths:1, tubCap:150, land:'tub', std:['plotter', 'vhf'],
    rigs:['juksa', 'line', 'garn', 'teiner'], jukseMax:2, gearMax:{garn:12, stamp:8, teine:12}, svcH:200, svcCost:11000, svcJobH:5, cls:'open', price:590000, year:2016,
    hullMat:'glassfiber', kar:{n:3, max:3}, hold:{kind:'dekk', m3:2.4}, deckCargo:900, iceMaker:0, gutMachine:0, lph:38, cabins:1, fac:{house:'hus', shelter:false, galley:'none', wc:false, dry:false, mess:false}, stations:{table:1, hauler:1}, crane:0,
    desc:{no:'Arbeidsbåt i glassfiber med to skrog, bygd for krabbe, sjøkreps og hummer. Dekket er bredt og flatt med plass til to stabler teiner, og hun ligger støtt når teinene hales. Rask mellom lenkene, men med lite rom til fisk og mye vindfang.', en:'A fibreglass workboat with two hulls, built for crab, langoustine and lobster. The deck is wide and flat with room for two stacks of pots, and she lies steady while the pots are hauled. Fast between the strings, but with little room for fish and a lot of windage.'}},
  // the fast jigging boat for the mackerel and the saithe that move: speed, a big bleeding tub, six reels
  juksebat:{name:{no:'Rask juksebåt 9,6 m, 420 hk', en:'9.6 m fast jigging boat, 420 hp'}, len:9.6, beam:3.0, draft:1.1, air:5.55, disp:6.5, holdCap:5000, iceCap:1500, fuelCap:900, hp:420, engine:{no:'420 hk diesel', en:'420 hp diesel'},
    vmax:26, vcruise:21, accel:10, turnR:60, planing:true, outboard:false, diesel:true, risk:[2.0, 3.2, 14, 17.8], sea:0.18, crewMax:3, berths:4, tubCap:550, land:'tub', std:['plotter', 'vhf'],
    rigs:['juksa', 'line', 'garn'], jukseMax:6, gearMax:{garn:25, stamp:16}, svcH:280, svcCost:15000, svcJobH:8, cls:'open', price:2400000, year:2012,
    hullMat:'glassfiber', hold:{kind:'rom', m3:8}, deckCargo:700, iceMaker:0, gutMachine:0, lph:62, cabins:1, fac:{house:'hus', shelter:false, galley:'plate', wc:false, dry:false, mess:false}, stations:{table:1, hauler:1}, crane:0,
    desc:{no:'Skarp og rask juksebåt for makrell og sei som flytter seg. Stort bløggekar, seks juksaplasser langs ripa og fart nok til å følge stimen og rekke mottaket samme dag. Tørst, og liten til garn og line.', en:'A sharp, fast jigging boat for the mackerel and the saithe that move. A large bleeding tub, six jigging places along the rails, and the speed to follow the school and reach the landing the same day. Thirsty, and small for nets and line.'}},
  // the gillnetter of 1986 for the monkfish and the halibut: the net bin aft with its roller, slow and cheap to run
  garnsjark:{name:{no:'Garnsjark 10,8 m fra 1986, 180 hk', en:'10.8 m gillnetter from 1986, 180 hp'}, len:10.8, beam:3.8, draft:1.7, air:6.35, disp:14, holdCap:8000, iceCap:3000, fuelCap:1500, hp:180, engine:{no:'180 hk diesel', en:'180 hp diesel'},
    vmax:9.5, vcruise:8.2, accel:3, turnR:75, planing:false, outboard:false, diesel:true, risk:[2.6, 3.9, 15.2, 19.2], sea:0.13, crewMax:3, berths:4, tubCap:350, land:'tub', std:['plotter', 'vhf'],
    rigs:['juksa', 'line', 'garn'], jukseMax:2, gearMax:{garn:80, stamp:20}, svcH:250, svcCost:14000, svcJobH:9, cls:'open', price:1650000, year:1986,
    hullMat:'glassfiber', hold:{kind:'rom', m3:13}, deckCargo:1500, iceMaker:0, gutMachine:0, lph:13, cabins:1, fac:{house:'hus', shelter:false, galley:'plate', wc:true, dry:false, mess:false}, stations:{table:2, hauler:1}, crane:0.5,
    desc:{no:'Tung og sjøsterk garnbåt med hevet garnbinge og bred rulle i hekken, bygd for breiflabb og blåkveite på stormaskede garn. Tar mange garn og har god plass i rommet. Langsom og sparsommelig, og med lite plass til juksamaskiner.', en:'A heavy, seaworthy gillnetter with a raised net bin and a wide roller in the stern, built for monkfish and Greenland halibut on large-meshed nets. She carries many nets and has a roomy hold. Slow and frugal, with little room for jigging reels.'}},
  sjarkny:{name:{no:'Ny hurtigsjark 10,99 m, 650 hk', en:'New 10.99 m speed sjark, 650 hp'}, len:10.99, beam:4.68, draft:2.06, air:7.27, disp:15, holdCap:7000, iceCap:2400, fuelCap:2000, hp:650, engine:{no:'650 hk diesel', en:'650 hp diesel'},
    vmax:12, vcruise:10, accel:10, turnR:80, planing:false, outboard:false, diesel:true, risk:[2.4, 3.8, 15, 19], sea:0.14, crewMax:3, berths:4, tubCap:400, land:'tub', std:['plotter', 'vhf'],
    rigs:['juksa', 'line', 'garn', 'teiner'], jukseMax:3, gearMax:{garn:60, stamp:30, teine:12}, svcH:300, svcCost:22000, svcJobH:10, cls:'open', price:10500000, isNew:true, year:2027,
    hullMat:'glassfiber', hold:{kind:'rom', m3:12}, deckCargo:1800, iceMaker:0, gutMachine:0, lph:55, cabins:2, fac:{house:'hus', shelter:false, galley:'bysse', wc:true, dry:true, mess:false}, stations:{table:2, hauler:1}, crane:0.5, quay:-1,
    desc:{no:'Nybygd hurtigsjark fra verftet i Finnsnes, med styrhus forut og stort arbeidsdekk. Bredt og dypt skrog som bærer mye, med propellen i dyse: 12 knop.', en:'Newly built speed sjark from the yard in Finnsnes, wheelhouse forward and a big working deck. A broad, deep hull that carries a lot, her propeller in a nozzle: 12 knots.'}},   // (Jonas 05.11.2026: 12 kn as the drawing, a displacement hull; 10.11.2026: «Hun skal ligge riktig i sjøen i henhold til estimert ekte vekt, med farten deretter»; lph 55 at 10 kn is assumed)
  // drawn after the 36-foot Malo sjark (general arrangement and data sheet from Jemar Norpower): 10.99 x 4.20 m (4.40 over the
  // fenders), depth 2.34 m, hold 19 m3, fuel 3.4 m3, 300 hp, about 10 kn; the 3D model is the detailed GLB from tools/boats/malo36.py
  breisjark:{name:{no:'Sjark 36 fot med bakk og ly', en:'36 ft sjark with forecastle and shelter'}, len:10.99, beam:4.2, draft:2.0, air:8.43, disp:20, holdCap:10000, iceCap:2500, fuelCap:3400, hp:300, engine:{no:'300 hk diesel, seks sylindre', en:'300 hp six-cylinder diesel'},
    vmax:10.5, vcruise:9.5, accel:2.5, turnR:80, planing:false, outboard:false, diesel:true, risk:[2.6, 4.0, 15, 19], sea:0.13, crewMax:4, berths:4, tubCap:450, land:'tub', std:['plotter', 'vhf'],
    rigs:['juksa', 'line', 'garn', 'teiner'], jukseMax:1, gearMax:{garn:100, stamp:33, teine:6}, svcH:300, svcCost:22000, svcJobH:12, cls:'open', price:9000000, year:2015,   // (jukseMax: one since steg 125d, Jonas 15.11.2026 «Én juksaplass», tests/unit/jig.test.mjs; before, OB11 10.11.2026, valg 32, «den burde ha 2 maskiner»: two jigging places on her low starboard rail, one in the open side aft of the bleeding tub and one aft of the shelter's corner; her aft bulwark stands 1.5 m over the deck, tools/boats/malo36.py JIG, STEP_S)
    hullMat:'glassfiber', hold:{kind:'rom', m3:19}, deckCargo:2500, iceMaker:0, gutMachine:0, lph:20, cabins:2, fac:{house:'hus', shelter:true, galley:'bysse', wc:true, dry:true, mess:false}, stations:{table:2, hauler:1}, crane:0,
    desc:{no:'Den klassiske kystsjarken på 36 fot: høy baug med bakk, styrhus med panoramavinduer, ly over garnhaleren og lasterom på 19 kubikk. Sjødyktig og solid, med to lugarer.', en:'The classic 36-foot coastal sjark: a high bow with a forecastle, a wheelhouse with panoramic windows, a shelter over the net hauler and a 19 m3 hold. Seaworthy and solid, with two cabins.'}},
  // the small Danish seiner (steg 285b, 23.12.2026; tools/boats/snurrevad11.py): the same way of fishing on 10.99 m, and the one boat that may
  // shoot inside the fjord lines: under 11 m long, under 4.5 m wide and under 20 m3 of hold (høstingsforskriften § 32 d; tests/vesseltest.py and
  // tests/unit/snurrevad.test.mjs hold those three). Engine and hold: the new ones of her size (docs/skipsmodeller/snurrevad11-grunnlag.md)
  snurrevad11:{name:{no:'Snurrevadbåt 10,99 m, 400 hk', en:'10.99 m Danish seiner, 400 hp'}, len:10.99, beam:4.35, draft:1.9, air:7.10, thrusters:1, disp:22, holdCap:9500, iceCap:2500, fuelCap:2500, hp:400, engine:{no:'400 hk diesel', en:'400 hp diesel'},
    vmax:10, vcruise:9, accel:2.5, turnR:80, planing:false, outboard:false, diesel:true, risk:[2.6, 4.0, 15, 19], sea:0.13, crewMax:3, berths:4, tubCap:450, land:'tub', std:['plotter', 'vhf'],
    seine:true, rigs:['juksa'], jukseMax:2, gearMax:{}, svcH:300, svcCost:22000, svcJobH:12, cls:'open', price:11000000, year:2019, lock:true,
    hullMat:'glassfiber', hold:{kind:'rom', m3:18}, deckCargo:2000, iceMaker:0, gutMachine:0, lph:28, cabins:2, fac:{house:'hus', shelter:false, galley:'bysse', wc:true, dry:false, mess:false}, stations:{table:2, hauler:1}, crane:0.5,
    desc:{no:'Liten kystbåt bygd for snurrevad: nettrommel høyt i galgen over hekken, to tautromler midt på dekket og løftebom til sekken. Under 11 meter lang, under 4,5 meter bred og med lasterom på 18 kubikk, så hun får kaste med liten not i fjordene. Tar ikke garn, line eller teiner.', en:'A small coastal boat built for the Danish seine: a net drum high in the gallows over the stern, two rope drums amidships and a derrick for the bag. Under 11 metres long, under 4.5 metres wide and with an 18 m3 hold, so she may shoot a small net in the fjords. She takes no nets, line or pots.'}},
  kyst15:{name:{no:'Kystbåt 14,99 m med lugarer', en:'14.99 m coastal vessel with cabins'}, len:14.99, beam:6.6, draft:3.0, air:9.41, thrusters:2, disp:75, holdCap:28000, iceCap:8000, fuelCap:9000, hp:750, engine:{no:'750 hk diesel', en:'750 hp diesel'},
    vmax:11.5, vcruise:10, accel:2, turnR:110, planing:false, outboard:false, diesel:true, risk:[3.3, 4.8, 17, 21.5], sea:0.1, crewMax:5, berths:6, tubCap:800, land:'tub', std:['plotter', 'vhf', 'ais'],
    rigs:['juksa', 'line', 'garn'], jukseMax:4, gearMax:{garn:160, stamp:45}, svcH:400, svcCost:45000, svcJobH:16, cls:'kyst', price:18000000, year:2012,   // (stamp 33 → 45, 19.12.2026, issue #870, V4 A of docs/planer/line-og-15-meteren.md: she jigged as the havsjark and took the tubs of the boats at half her price)
    hullMat:'glassfiber', hold:{kind:'rom', m3:45}, deckCargo:6000, iceMaker:0, gutMachine:0, lph:60, cabins:3, fac:{house:'hus', shelter:true, galley:'bysse', wc:true, dry:true, mess:true}, stations:{table:3, hauler:2}, crane:1, quay:-1,
    desc:{no:'Kystbåt bygd til de magiske 15 meterne, med baksdekk, styrhus forut, haleport, setteport i hekken og lugarer til seks. Krever hjemmel i lukket gruppe. Det er ikke plass til kongekrabbeteiner under lyet.', en:'Coastal vessel built to the magic 15 metres, with a shelter deck, the wheelhouse forward, a hauling port, a setting port in the stern and cabins for six. Needs a closed-group licence. There is no room for king crab pots under the shelter.'}},
  // the Danish seiner of 14.99 m, built for it (steg 285a, 23.12.2026; tools/boats/snurrevad15.py): the net drum, the two rope drums and the
  // gallows are hers, not gear to buy. seine is the field the shop and the cast ask for (the rope and the net come with steg 280), never the
  // type's name; nothing but jigging besides (docs/skipsmodeller/snurrevadbaatene-bestilling.md: no hauler, no line tubs, no pots). Engine,
  // beam and hold: the medians of the new ones in the vessel register. price: against kyst15, set for good in steg 283, which also takes lock off
  snurrevad15:{name:{no:'Snurrevadbåt 14,99 m, 610 hk', en:'14.99 m Danish seiner, 610 hp'}, len:14.99, beam:6.55, draft:3.0, air:9.45, thrusters:2, disp:102, holdCap:28000, iceCap:8000, fuelCap:9000, hp:610, engine:{no:'610 hk diesel', en:'610 hp diesel'},
    vmax:10.5, vcruise:9.5, accel:2, turnR:110, planing:false, outboard:false, diesel:true, risk:[3.3, 4.8, 17, 21.5], sea:0.1, crewMax:5, berths:6, tubCap:800, land:'tub', std:['plotter', 'vhf', 'ais'],
    seine:true, rigs:['juksa'], jukseMax:4, gearMax:{}, svcH:400, svcCost:45000, svcJobH:16, cls:'kyst', price:20000000, year:2018, lock:true,
    hullMat:'stål', plates:true, hold:{kind:'rom', m3:45}, deckCargo:6000, iceMaker:0, gutMachine:0, lph:50, cabins:3, fac:{house:'hus', shelter:true, galley:'bysse', wc:true, dry:true, mess:true}, stations:{table:3, hauler:1}, crane:1,
    desc:{no:'Kystbåt i stål bygd for snurrevad: nettrommel under galgen akter, to tautromler på fordekket og rent arbeidsdekk med sløyebord i ly. Lasterom på 45 kubikk og køyer til seks. Tar ikke garn, line eller teiner. Krever hjemmel i lukket gruppe.', en:'A steel coastal vessel built for the Danish seine: a net drum under the gallows aft, two rope drums on the foredeck and a clear working deck with the gutting table under shelter. A 45 m3 hold and berths for six. She takes no nets, line or pots. Needs a closed-group licence.'}},
  kyst21:{name:{no:'Eldre kystbåt 21 m, garn og line', en:'Older 21 m coastal vessel, nets and line'}, len:21, beam:7.2, draft:3.4, air:10.56, thrusters:2, disp:190, holdCap:55000, iceCap:15000, fuelCap:25000, hp:900, engine:{no:'900 hk diesel', en:'900 hp diesel'},
    vmax:11, vcruise:10, accel:1.5, turnR:150, planing:false, outboard:false, diesel:true, risk:[3.8, 5.5, 18, 23], sea:0.08, crewMax:6, berths:8, tubCap:1200, land:'tub', std:['plotter', 'vhf', 'ais'],
    rigs:['juksa', 'line', 'garn', 'teiner'], jukseMax:8, gearMax:{garn:240, stamp:33, teine:30}, svcH:400, svcCost:70000, svcJobH:24, cls:'kyst', price:9000000, year:1978,
    hullMat:'stål', hold:{kind:'rom', m3:90}, deckCargo:10000, iceMaker:0, gutMachine:0, lph:80, cabins:4, fac:{house:'hus', shelter:false, galley:'bysse', wc:true, dry:true, mess:true}, stations:{table:3, hauler:2}, crane:2, quay:-1,
    desc:{no:'Stålbåt fra 70-tallet med bakk, rundgatt og galge, åpent arbeidsdekk og akterdekk med setterull i hekken. Fra 15 meter kan hun ikke fiske innenfor fjordlinja.', en:'Steel boat from the 70s with a forecastle, a cruiser stern and a gallows, an open working deck and an after deck with a setting roller in the stern. From 15 metres she may not fish inside the fjord line.'}},
  // the ocean fleet: shown in the market with the full spec, bought when the ocean grounds open (west of today's chart)
  snokrabbe:{name:{no:'Snøkrabbefartøy 50 m med fryseri', en:'50 m snow crab vessel with a freezing plant'}, len:50, beam:11, draft:6, air:22.25, thrusters:2, disp:1800, holdCap:500000, iceCap:0, fuelCap:350000, hp:3600, engine:{no:'3 600 hk diesel', en:'3,600 hp diesel'},
    vmax:13.5, vcruise:11, accel:1, turnR:300, planing:false, outboard:false, diesel:true, risk:[6, 9, 24, 30], sea:0.04, crewMax:22, berths:26, tubCap:2000, land:'tub', std:['plotter', 'vhf', 'ais', 'chirp', 'sonar'],
    // (H3a, 06.11.2026) pot: her conical snow crab pots (POTS.sno in 10-gear.js); gearMax.teine the cap of høstingsforskriften § 28
    // (8 000 a vessel): the fleet carries up to 12 000 pots a trip (Olsen et al. 2019, a search snippet), the conical pots stack, so the
    // deck is not what limits her. Bought with her snow crab permit (havOffer, 03d-quota.js), no longer locked
    rigs:['teiner'], pot:'sno', jukseMax:0, gearMax:{garn:0, stamp:0, teine:8000}, svcH:600, svcCost:400000, svcJobH:72, mottak:['Konvensjonelle'], cls:'hav', price:60000000, year:2001,
    // (H3c, 06.11.2026, V3 B) the ice class: she goes in drift ice up to the limit of her class (ICE_CLS, seaIceLim in 03h-is.js). DNV
    // ICE-1C is an assumption for a 50 m vessel from 2001: of the snow crab fleet Frøyanes (69.9 m, 2024) has Ice 1B, Polarbris (43.5 m)
    // ICE-C and Prestfjord Ice 1B (Baird Maritime and Kleven, search snippets); Polar Pioneer, Arctic Pioneer and Kvitungen have none given
    iceClass:'1C',
    // (H3b, 06.11.2026) the crew by the landing notes' «Besetning» (50-53 m freezing 21-29 aboard, median 22 in 2025 and 21-23 in
    // 2026): the six key people, a deck team of 8 and a factory team of 8, two crews (rot) that go five weeks on and five off (rotD
    // days; the hearing answer of Polar Pioneer AS et al., fiskeridir.no 22.9.2023, read: «to skift under sesongen, hvor mannskapet er
    // 5 uker på og 5 uker av»; Polar Pioneer 52 m has berths for 32, Arctic Pioneer 45 m and Kvitungen 47.5 m for 21), 26 berths
    crew:{key:['skipper', 'styrmann', 'maskinsjef', '2. maskinist', 'kokk', 'bas'], teams:[{role:'dekk', n:8}, {role:'fabrikk', n:8}], rot:2, rotD:35},
    // (H3b) the factory: the clusters cooked, frozen and glazed, 12 t of product a day (freezeT, 18 t round weight; no Norwegian figure
    // found: the Russian crab vessels Arktur, Zenith and Vaigach «30 tonnes of raw snow crab per 24 hours to generate 20 tonnes of
    // finished product», Frøyanes 20 t of legs a day with 35 aboard, the plant in Båtsfjord 8-10 t of clusters a day; all search snippets),
    // the generators for it, the tanks' pumps and the hotel (plantLph, 180 l an hour at sea; no litres found for group 014, an assumption
    // against its 4.9 MNOK of fuel in 2024), and the RSW tanks for live crab (tank: 400 m3, 40 t at 100 kg/m3; FHF 901919: «pumpes et
    // parti levende krabbe fra RSW-tank til lossekar», a 100 m3 tank; Nofima's trials at 100-200 kg/m3, snippets). provDays: provisions
    // for 30 days (the notes' frozen trips 15-28 days between landings, the live 7-15)
    hullMat:'stål', plates:true, hold:{kind:'frys', m3:900}, deckCargo:40000, iceMaker:0, gutMachine:0, freezeT:12000, plantLph:180, tank:{m3:400, kg:40000}, provDays:30, lph:400, cabins:13, fac:{house:'hus', shelter:true, galley:'bysse', wc:true, dry:true, mess:true}, stations:{table:4, hauler:2}, crane:5,
    desc:{no:'Teinefartøy for snøkrabbe i Barentshavet, med fabrikk for klør og tanker for levende krabbe. Krever snøkrabbetillatelse.', en:'Pot vessel for snow crab in the Barents Sea, with a factory for the clusters and tanks for live crab. Needs a snow crab licence.'}},
  autoliner:{name:{no:'Autoliner 45 m med frysing', en:'45 m autoliner with freezing'}, len:45.4, beam:10.45, draft:3.8, air:23, thrusters:2, disp:1050, holdCap:400000, iceCap:0, fuelCap:300000, hp:3000, engine:{no:'3 000 hk diesel', en:'3,000 hp diesel'},
    vmax:13, vcruise:11, accel:1, turnR:280, planing:false, outboard:false, diesel:true, risk:[6, 9, 24, 30], sea:0.04, crewMax:14, berths:16, tubCap:2000, land:'tub', std:['plotter', 'vhf', 'ais', 'chirp', 'sonar'],
    rigs:['line'], jukseMax:0, gearMax:{garn:0, stamp:0, teine:4}, autoHooks:40000, svcH:600, svcCost:350000, svcJobH:72, mottak:['Konvensjonelle'], cls:'hav', price:70000000, priceNew:300000000, year:1999,
    crew:{key:['skipper', 'styrmann', 'maskinsjef', '2. maskinist', 'kokk', 'bas'], teams:[{role:'dekk', n:4}, {role:'fabrikk', n:4}], rot:2},
    hullMat:'stål', plates:true, hold:{kind:'frys', m3:700}, deckCargo:30000, iceMaker:0, gutMachine:2500, freezeT:15000, plantLph:95, lph:350, cabins:8, fac:{house:'hus', shelter:true, galley:'bysse', wc:true, dry:true, mess:true}, stations:{table:4, hauler:1}, crane:3,
    desc:{no:'Linebåt med egnemaskin som setter og trekker 40 000 kroker i døgnet, og fryser fisken om bord. Krever konsesjon for konvensjonelle havfiskefartøy.', en:'Longliner with a baiting machine that sets and hauls 40,000 hooks a day and freezes the catch aboard. Needs a licence for conventional ocean vessels.'}},
  bunntral:{name:{no:'Frysetråler 60 m med akterslipp', en:'60 m freezer trawler with a stern ramp'}, len:60.3, beam:12.5, draft:5.1, air:24.3, thrusters:2, disp:2200, holdCap:800000, iceCap:0, fuelCap:700000, hp:8000, engine:{no:'8 000 hk diesel', en:'8,000 hp diesel'},
    vmax:15, vcruise:12, accel:0.8, turnR:400, planing:false, outboard:false, diesel:true, risk:[7, 10, 26, 33], sea:0.03, crewMax:25, berths:30, tubCap:3000, land:'tub', std:['plotter', 'vhf', 'ais', 'chirp', 'sonar'],
    bt:1650, tral:true, rigs:[], jukseMax:0, gearMax:{garn:0, stamp:0, teine:4}, svcH:800, svcCost:900000, svcJobH:120, mottak:['Trål'], cls:'hav', price:150000000, priceNew:500000000, year:2004, lock:true,
    crew:{key:['skipper', 'styrmann', '2. styrmann', 'maskinsjef', '2. maskinist', 'elektriker', 'kokk', 'stuert', 'fabrikksjef'], teams:[{role:'dekk', n:4}, {role:'fabrikk', n:6}, {role:'fabrikk', n:6}], rot:2},
    hullMat:'stål', plates:true, hold:{kind:'frys', m3:1400}, deckCargo:60000, iceMaker:0, gutMachine:4000, lph:900, cabins:15, fac:{house:'hus', shelter:true, galley:'bysse', wc:true, dry:true, mess:true}, stations:{table:6, hauler:2}, crane:5,
    desc:{no:'Bunntråler for torsk, hyse, sei og uer, med fabrikk og fryselager. Krever torsketrålkonsesjon.', en:'Bottom trawler for cod, haddock, saithe and redfish, with a factory and a freezer hold. Needs a cod trawl licence.'}},
  pelagisk:{name:{no:'Ringnot- og pelagisk tråler 75 m', en:'75 m purse seiner and pelagic trawler'}, len:75, beam:15.5, draft:7.5, air:22.15, thrusters:2, disp:5000, holdCap:2000000, iceCap:0, fuelCap:650000, hp:9000, engine:{no:'9 000 hk diesel', en:'9,000 hp diesel'},
    vmax:17, vcruise:14, accel:0.8, turnR:450, planing:false, outboard:false, diesel:true, risk:[7, 10, 26, 33], sea:0.03, crewMax:12, berths:16, tubCap:3000, land:'tub', std:['plotter', 'vhf', 'ais', 'chirp', 'sonar'],
    rigs:[], jukseMax:0, gearMax:{garn:0, stamp:0, teine:4}, svcH:800, svcCost:900000, svcJobH:120, mottak:['Not', 'Trål'], cls:'hav', price:250000000, priceNew:800000000, year:2010, lock:true,
    crew:{key:['skipper', 'styrmann', 'maskinsjef', '2. maskinist', 'kokk'], teams:[{role:'dekk', n:7}], rot:1},
    hullMat:'stål', plates:true, hold:{kind:'rsw', m3:2800}, deckCargo:80000, iceMaker:0, gutMachine:0, lph:1000, cabins:8, fac:{house:'hus', shelter:true, galley:'bysse', wc:true, dry:true, mess:true}, stations:{table:2, hauler:2}, crane:5,
    desc:{no:'Ringnotsnurper og pelagisk tråler for sild, makrell og kolmule, med kjølte sjøvannstanker (RSW). Krever ringnotkonsesjon.', en:'Purse seiner and pelagic trawler for herring, mackerel and blue whiting, with refrigerated sea water tanks (RSW). Needs a purse seine licence.'}},
  // the pilot boat of the graphics plan (docs/planer/grafikk-batmodeller.md F4, docs/skipsmodeller/sulebas-pilot-grunnlag.md): a 38.55 m
  // multi-purpose purse seiner and fly-shooter built in Blender after a real boat's build report and photographs (tools/boats/ringnot38.py);
  // her place in the ladder is not decided (B1 = C), so she is locked like the ocean fleet. Data from the build report: Lpp 34.00, B 9.50,
  // 499 GT, fuel 78.6 m3, RSW 419.5 m3, 749 kW (1,018 hp) main engine
  ringnot38:{name:{no:'Kystnotbåt 38,55 m, ringnot og snurrevad', en:'38.55 m coastal purse seiner and fly-shooter'}, len:38.55, beam:9.5, draft:3.85, air:20.85, thrusters:2, disp:800, holdCap:400000, iceCap:0, fuelCap:78600, hp:1018, engine:{no:'1 018 hk diesel', en:'1,018 hp diesel'},
    vmax:13, vcruise:11, accel:1.2, turnR:200, planing:false, outboard:false, diesel:true, risk:[5, 8, 22, 28], sea:0.05, crewMax:8, berths:10, tubCap:1200, land:'tub', std:['plotter', 'vhf', 'ais', 'chirp', 'sonar'],
    rigs:[], jukseMax:0, gearMax:{garn:0, stamp:0, teine:4}, svcH:600, svcCost:450000, svcJobH:80, mottak:['Not', 'Konvensjonelle'], cls:'hav', price:95000000, priceNew:180000000, year:2014, lock:true,
    crew:{key:['skipper', 'styrmann', 'maskinsjef', 'kokk'], teams:[{role:'dekk', n:4}], rot:1},
    hullMat:'stål', plates:true, hold:{kind:'rsw', m3:420}, deckCargo:30000, iceMaker:0, gutMachine:0, lph:220, cabins:6, fac:{house:'hus', shelter:true, galley:'bysse', wc:true, dry:true, mess:true}, stations:{table:2, hauler:2}, crane:3,
    desc:{no:'Kystnotbåt med ringnot og snurrevad, kjølte sjøvannstanker (RSW) og fiskepumpe. Åpent arbeidsdekk på styrbord side.', en:'Coastal purse seiner and fly-shooter with refrigerated sea water tanks (RSW) and a fish pump. An open working deck on the starboard side.'}}
};
const BOAT = Object.assign({}, VESSELS.skiff);
const PRICE = {fuel:23.9, diesel:14.5, ice:1.5, iceBag:2.0, gear:1900, kgear:2490, tow:4500, rescue:6000, member:1250};
// The fuel's price at a port this week (the user's list 04.10.2026): the base times a weekly swing (an AR(1) over the weeks like the
// fish prices', within ±12 %, the same at every port) and the port's own level (±4 %, by its name). The base was checked 04.10.2026:
// Preem's anleggsdiesel was 16,28 kr/l without VAT on 29.08.2026, and a fishing vessel pays neither the mineral oil tax nor the CO2
// tax on it (Skatteetaten), so 14,50 kr/l stands; the petrol at a marina, 23,90 kr/l, too
const FWD = {};
function fuelWeek(w){ if (FWD[w] != null) return FWD[w]; let v = 0; for (let k = w - 16; k <= w; k++) v = 0.7 * v + 0.05 * gauss(h2(k * 13 + 5911, 811), h2(k * 17 + 5911, 812)); return FWD[w] = clamp(v, -0.12, 0.12); }
const fuelPortF = pid => pid ? (hashStr(pid) % 1000 / 1000 - 0.5) * 0.08 : 0;
function fuelPrice(H = S.t / 60, pid = S.boat && S.boat.port, diesel = BOAT.diesel){ return Math.round((diesel ? PRICE.diesel : PRICE.fuel) * (1 + fuelWeek(weekOfH(H))) * (1 + fuelPortF(pid)) * 100) / 100; }
// ---- fuel on credit (Jonas 31.12.2026: yes to «Skal drivstoff også kunne tas på kreditt når både kassa og tanken er tomme?») ----
// With neither the money nor the tank for a trip, the pump gives what the trip takes and no more; the account goes below zero, and the next
// landing covers it, as with the night at a rorbu (rorbuTab, 15-energy.js). nm: a trip out and in for the button at the quay; the plan knows
// how far its own is (plan2FuelNm, 06h-plan2-engine.js). A tank that lasts gets none, so the debt grows only by fuel that has been burnt.
// Not the ocean vessels: their trips take tonnes
const FUELTAB = {nm:30, spare:1.25, more:5, low:0.1};   // (the button's trip; the plan's: a quarter more than the way, and five miles; low: what the tank must lack of it)
// the litres nm sea miles take at the full speed the plan goes in, at most a full tank
const fuelTripL = nm => { const v = Math.max(1, BOAT.vmax || 7); return Math.min(BOAT.fuelCap || 0, Math.max(0, nm) / v * fuelLph(v, 6)); };
// the litres the tank lacks for that trip, when the money does not last to them; else 0 (and 0 for a few litres: a heavier or fouler boat takes
// a little more for the same trip, and what she has is not to grow short while she lies there)
function fuelTabL(nm = FUELTAB.nm, low = FUELTAB.low){ if (BOAT.cls === 'hav' || !(nm > 0)) return 0; const L = fuelTripL(nm), lack = L - S.boat.fuel; return lack > (low ? Math.max(0.5, low * L) : 0.01) && lack > Math.max(0, spendable()) / fuelPrice() + 0.01 ? lack : 0; }
// the trip a filling is for: the plan's own (ops, plan2TabNm in 06h-plan2-engine.js), or the button's
const fuelTabNm = ops => ops ? plan2TabNm() : FUELTAB.nm;
// is the pump at it for more than the money lasts to? The pump asks each minute, and so do the texts: there is no mark for it in the save
const fuelOnTab = (f = S.boat.fueling) => !!f && f.done < f.liters && fuelTabL(fuelTabNm(f.ops), 0) > 0;
const EQUIP = {
  // a bridge navigational watch alarm for a small boat (start price): it goes off when you doze at the wheel (core/15-energy.js)
  antigro:{price:18000, name:{no:'Antigro-belegg', en:'Antifouling coat'}, desc:{no:'Bunnstoff som holder groe og rur unna skroget. Båten gror til tre ganger så sakte, og holder farten og forbruket lenger.', en:'Bottom paint that keeps weed and barnacles off the hull. The boat fouls three times as slowly and keeps her speed and fuel use longer.'}},
  brovakt:{price:7900, name:{no:'Brovaktsalarm (BNWAS)', en:'Bridge watch alarm (BNWAS)'}, desc:{no:'Døser du av ved roret på sjøen, piper den etter tre minutter til du kvitterer med ACK. Du våkner, men er trøtt og kan døse av igjen til du har hvilt ved kai.', en:'If you doze off at the wheel at sea, it beeps after three minutes until you acknowledge with ACK. You wake, but stay drowsy and may doze off again until you have rested at the quay.'}},
  vhf:{price:6500, name:{no:'VHF-radio', en:'VHF radio'}, desc:{no:'Kulingvarsel fra kystradioen og nødanrop uten mobildekning.', en:'Gale warnings from coast radio and distress calls without mobile coverage.'}},
  ais:{price:4900, name:{no:'AIS-sender (klasse B)', en:'AIS transponder (class B)'}, desc:{no:'Sender båtens posisjon, kurs og fart på AIS. Påbudt fra 15 m, og der følger den med båten.', en:'Sends the boat\'s position, course and speed on AIS. Required from 15 m, and there it comes with the boat.'}},
  plotter:{price:24900, name:{no:'Kartplotter 9" med dybdekart', en:'9" chart plotter with depth charts'}, desc:{no:'Plottervisning med dybdefarger, relieff og dybdekurver.', en:'Plotter view with depth colours, relief and contours.'}},
  // the radar (start prices, estimates: a 24" 4 kW radome is about 30 000 DKK at Raymarine's Danish shop, no Norwegian price was found;
  // a 4 ft open array is about three times that): a dome on the wheelhouse roof up to 12 m (not on an open boat), an open array on the mast from 10 m to 21 m (the sea-going ships have
  // their own radars in the model, as part of the ship)
  radar:{price:35000, fit:{maxLen:12, house:true}, name:{no:'Radar (kuppel)', en:'Radar (radome)'}, desc:{no:'Radarkuppel på styrhustaket, montert i verkstedet. Antennen går rundt når du er på sjøen.', en:'A radome on the wheelhouse roof, fitted at the yard. The antenna turns while you are at sea.'}},
  radarA:{price:95000, fit:{minLen:10, maxLen:21}, name:{no:'Radar (åpen antenne)', en:'Radar (open array)'}, desc:{no:'Åpen radarantenne på fire fot i masta, montert i verkstedet. Den går rundt når du er på sjøen.', en:'A four-foot open radar array on the mast, fitted at the yard. It turns while you are at sea.'}},
  chirp:{price:13900, name:{no:'CHIRP-ekkolodd', en:'CHIRP sounder'}, desc:{no:'Skarpere fiskeekko og bedre skille like over bunnen. Viser fisken 0,75 nm rundt båten i kartet, og du kan velge art.', en:'Sharper fish echoes and better separation near the bottom. Shows the fish 0.75 nm around the boat on the chart, and you can choose the species.'}},
  // a searchlight sonar on a hoist through the hull (start price: the parts of a Furuno CH-37BB are about 13 200 USD, before fitting)
  sonar:{price:150000, fit:{minLen:10}, name:{no:'Sonar (søkelys)', en:'Searchlight sonar'}, desc:{no:'Ser fisken 1,5 nm rundt båten, skiller torsk, hyse og sei og viser hvor stimene trekker. Monteres med senkerør gjennom skroget.', en:'Sees the fish 1.5 nm around the boat, tells cod, haddock and saithe apart and shows where the schools are heading. Fitted with a hoist through the hull.'}},
  // lvk: the reels' tier is an item of its own (jukseLv, OPP2), since S.equip.jukse counts the reels; lvKr: a reel bought later comes at
  // that tier (equipKr)
  jukse:{price:34000, multi:true, lvk:'jukseLv', lvKr:true, name:{no:'Juksamaskin', en:'Electric jigging reel'}, desc:{no:'Fisker omtrent dobbelt så mye som håndjuksa. Én person kan passe tre, flere med autostopp. Med maskiner om bord passer du dem og jukser ikke selv.', en:'Catches about twice as much as a hand jig. One person can tend three, more with auto-stop. With machines aboard you tend them and do not jig by hand.'}},
  motor90:{price:148000, fit:{outboard:true, maxLen:8}, boost:{vmax:30, lph:15}, name:{no:'Påhengsmotor 90 hk', en:'90 hp outboard'}, desc:{no:'Toppfart 30 knop, men tørstere.', en:'Top speed 30 knots, but thirstier.'}},
  // haulers for passive gear (start prices): without one, nets and line come up by hand, slowly, and pots cannot be hauled at all.
  // lvk: their tiers are items of their own (linehalerLv … below, OPP2), so the hauler is bought and fitted as before
  linehaler:{price:68000, lvk:'linehalerLv', fit:{forRig:'line'}, name:{no:'Linehaler', en:'Line hauler'}, desc:{no:'Trekker lina jevnt og raskt.', en:'Hauls the line steadily and fast.'}},
  garnhaler:{price:95000, lvk:'garnhalerLv', fit:{minLen:7.5, forRig:'garn'}, name:{no:'Garnhaler', en:'Net hauler'}, desc:{no:'Trekker garna. For hånd går det sakte.', en:'Hauls the nets. By hand it is slow.'}},
  // (fit.rig: only on a boat whose rigs has pots, OB1. forRig: the same for the line's and the nets' gear since the Danish seiner, which is
  // built for neither, steg 285a; one aboard from before is left where it stands, potsUnfit takes off only what has rig)
  teinehaler:{price:58000, lvk:'teinehalerLv', fit:{rig:'teiner'}, name:{no:'Teinehaler', en:'Pot hauler'}, desc:{no:'Hiver teinene opp. Teiner kan ikke trekkes for hånd.', en:'Lifts the pots. Pots cannot be hauled by hand.'}},
  // the line setter and the net chute (OPP2; Ships at Sea's «longline setter»): a chute over the stern the gear runs out through, so a tub of
  // line or a net goes out faster (set, a share of GEAR[kind].set: gopUnitMin). Each hangs on its hauler (needs: buyGate('equip')); the
  // line setter's second tier, a magazine for the tubs, is linesetterLv. No model yet (OPP5): the card and «aboard», as the plotter and
  // the sounder. Prices and shares are start values
  linesetter:{price:24000, needs:'linehaler', lvk:'linesetterLv', fit:{coast:true, forRig:'line'}, set:0.2, name:{no:'Linesetter', en:'Line setter'}, desc:{no:'Renne over hekken som lina går ut gjennom. Stampene settes fortere.', en:'A chute over the stern the line runs out through. The tubs are set faster.'}},
  garnrenne:{price:18000, needs:'garnhaler', fit:{minLen:7.5, coast:true, forRig:'garn'}, set:0.25, name:{no:'Garnrenne', en:'Net chute'}, desc:{no:'Renne over hekken som garna går ut gjennom. Garna settes fortere.', en:'A chute over the stern the nets run out through. The nets are set faster.'}},
  // a drift anchor (drogue): a cone of canvas on a line from the bow, out while she lies jigging (Jonas 17.11.2026, on the wooden boat
  // alone with the plan: «Drivanker?»). It holds her bow to the wind and takes most of the wind's drift off her (lieDrift, LIE.drogue),
  // so a drift over the ground lasts longer and she is run back up less often; the current takes her as before (the drogue goes with
  // the water). Start price for a small boat's drogue; bought and rigged at the tackle shop like the electronics
  // for a trawler (steg 32a, H4a): a spare trawl and spare doors, used up when the one in the sea is torn or a door is bent (TRW.bot in 10f-trawl.js: a
  // mending of eight hours is then an hour and a half). The prices are assumed: no Norwegian list price was found
  reservetral:{price:480000, fit:{trawl:true}, name:{no:'Reservetrål', en:'Spare trawl'}, desc:{no:'En hel bunntrål klar på trommelen. Revner trålen på bunnen, settes den på på halvannen time. Uten bruker mannskapet åtte timer på å bøte.', en:'A complete bottom trawl ready on the net drum. If the trawl is torn on the bottom, it is rigged in an hour and a half. Without it the crew spends eight hours mending.'}},
  reservedorer:{price:620000, fit:{trawl:true}, name:{no:'Reservedører', en:'Spare trawl doors'}, desc:{no:'Et par tråldører til, stuet på dekk. Bøyes en dør mot bunnen, byttes den på tre kvarter. Uten tar det fem timer å rette den.', en:'One more pair of trawl doors, stowed on deck. If a door is bent on the bottom, it is changed in three quarters of an hour. Without them it takes five hours to straighten it.'}},
  drivanker:{price:1890, fit:{coast:true}, name:{no:'Drivanker', en:'Drift anchor'}, desc:{no:'En seilduksskjerm på line fra baugen mens du jukser. Båten ligger med baugen mot vinden og driver mye saktere, så hver drift over feltet varer lenger.', en:'A canvas cone on a line from the bow while you jig. The boat lies bow to the wind and drifts much slower, so each drift over the ground lasts longer.'}},
  // a tank of running sea water for king crab (the price is an estimate): without it a crab lives about a day in the hold, and a dead
  // one is worth nothing (05-vessels.js, sell)
  krabbekar:{price:28000, fit:{minLen:6.5, rig:'teiner'}, name:{no:'Krabbekar med sjøvann', en:'Live crab tank'}, desc:{no:'Kar med sirkulerende sjøvann som holder kongekrabben levende i flere døgn. Uten kar lever den rundt et døgn i lasten, og død krabbe er verdiløs.', en:'A tank of running sea water that keeps king crab alive for days. Without it a crab lives about a day in the hold, and a dead crab is worthless.'}},
  // the knives and the gaff in three tiers, per boat, bought at the tackle shop (OPP1 of docs/planer/oppgraderinger.md; Jonas 07.11.2026:
  // «en oppgradering kutter ned på tiden brukt samt kvaliteten på sløyingen. Høtten minsker risikoen for tap av fisk generelt»). Tier 1 is
  // what every boat has aboard from the start, bought by no one, and a save without the field is tier 1; S.equip[k] holds the tier bought
  // (2 or 3). No upkeep: the crew hones the knives aboard as before, and the gaff needs nothing. Not on the ocean fleet (fit.coast). Each
  // tier's numbers are shares of the base level that add up with the others (prinsipp 1, upgSum): gut, the gutting pace over DECK.gut;
  // slip, the share off the badly gutted fish and the cuts in crewSlip; rail, the share off a fish lost over the rail; jig, the share off
  // the slip at a half hit in the jig game (JIG_SLIP); haul, the share off the time to haul a tub of line (gopUnitMin). kr is the tier's
  // price, for the knives per gutting place (VESSELS stations.table, per:'table'); tierKr. No price of its own (the shop's other lists,
  // the gifts and the web shop leave a tiered item alone)
  kniv:{tiers:[{no:'Knivene om bord', en:'The knives aboard', gut:0, slip:0, kr:0},
    {no:'Nye sløyekniver', en:'New gutting knives', gut:0.1, slip:0.3, kr:1500, per:'table'},
    {no:'Sløyekniver i ett stykke og stålhansker', en:'One-piece gutting knives and steel gloves', gut:0.2, slip:0.5, kr:4500, per:'table'}],
    fit:{coast:true}, name:{no:'Sløyekniver', en:'Gutting knives'}, desc:{no:'Skarpere kniver sløyer fortere, og færre fisk blir stygt sløyd. Mannskapet sliper dem om bord.', en:'Sharper knives gut faster, and fewer fish are gutted badly. The crew hones them aboard.'}},
  hott:{tiers:[{no:'Høtten om bord', en:'The gaff aboard', rail:0, jig:0, haul:0, kr:0},
    {no:'Stålhøtt', en:'Steel gaff', rail:0.3, jig:0.2, haul:0.04, kr:900},
    {no:'Lang høtt med krok av stål', en:'Long gaff with a steel hook', rail:0.6, jig:0.4, haul:0.08, kr:2900}],
    fit:{coast:true}, name:{no:'Høtt', en:'Gaff'}, desc:{no:'En bedre høtt tar fisken som henger løst ved ripa, så færre glipper. Lina kommer litt fortere om bord.', en:'A better gaff takes the fish that hangs loose at the rail, so fewer slip. The line comes aboard a little faster.'}},
  // the jigging reels in tiers (OPP2, V1 A, Jonas 07.11.2026: «A»): more reels a person, never more fish a reel (JIG.machine stands).
  // tend: the reels one person tends (JIG in 03-simulation.js, jigPer); kr a reel aboard (per:'jukse'), bought for all of them at once, and
  // a reel bought after comes at the boat's tier (equipKr). Only from four reels up (fit.jig: jukseMax), where one more a person is
  // something; a tier that adds nothing for the boat is refused (tierGate). S.equip.jukseLv is the tier, S.equip.jukse the reels
  jukseLv:{of:'jukse', tiers:[{no:'Juksamaskinene', en:'The jigging reels', tend:3, kr:0},
    {no:'Juksamaskiner med autostopp', en:'Reels with auto-stop', tend:4, kr:12000, per:'jukse'},
    {no:'Juksamaskiner med skjerm og telling', en:'Reels with a display and counting', tend:5, kr:24000, per:'jukse'}],
    fit:{coast:true, jig:4}, name:{no:'Juksamaskinene', en:'The jigging reels'}, desc:{no:'Med autostopp stopper maskinen selv når fisken er på, så én person passer fire. Med skjerm og telling passer han fem.', en:'With auto-stop the reel stops by itself when a fish is on, so one person tends four. With a display and counting, five.'}},
  // the haulers in three tiers (OPP2 of docs/planer/oppgraderinger.md, 07.11.2026, Jonas: «enig» to tiers on the deck gear there is): tier 1 is
  // the hauler as bought, tiers 2 and 3 take 10 and 20 % off the time to haul a unit (haul, a share of GEAR[kind].haul that adds up with the
  // gaff's, prinsipp 1: haulerX and gopUnitMin in 10-gear.js), for half the new price and then the whole of it once more (kr). Items of
  // their own like the knives (of: the hauler they are tiers of; the tier in S.equip[k], tier 1 without it), so the hauler itself is bought,
  // fitted, sold and traded in as before, and the tiers follow the boat as the knives' do. The names are ours (no maker's model)
  linehalerLv:{of:'linehaler', tiers:[{no:'Linehaleren', en:'The line hauler', haul:0, kr:0}, {no:'Linehaler med sterkere hydraulikk', en:'Line hauler with stronger hydraulics', haul:0.1, kr:34000},
      {no:'Linehaler med ny motor og større skive', en:'Line hauler with a new motor and a bigger sheave', haul:0.2, kr:68000}],
    fit:{coast:true}, name:{no:'Linehaleren', en:'The line hauler'}, desc:{no:'Sterkere hydraulikk og så ny motor trekker lina 10 og 20 % fortere.', en:'Stronger hydraulics and then a new motor haul the line 10 and 20% faster.'}},
  garnhalerLv:{of:'garnhaler', tiers:[{no:'Garnhaleren', en:'The net hauler', haul:0, kr:0}, {no:'Garnhaler med sterkere hydraulikk', en:'Net hauler with stronger hydraulics', haul:0.1, kr:47500},
      {no:'Garnhaler med ny motor og bredere skive', en:'Net hauler with a new motor and a wider sheave', haul:0.2, kr:95000}],
    fit:{coast:true, minLen:7.5}, name:{no:'Garnhaleren', en:'The net hauler'}, desc:{no:'Sterkere hydraulikk og så ny motor trekker garna 10 og 20 % fortere.', en:'Stronger hydraulics and then a new motor haul the nets 10 and 20% faster.'}},
  teinehalerLv:{of:'teinehaler', tiers:[{no:'Teinehaleren', en:'The pot hauler', haul:0, kr:0}, {no:'Teinehaler med sterkere hydraulikk', en:'Pot hauler with stronger hydraulics', haul:0.1, kr:29000},
      {no:'Teinehaler med ny motor og større skive', en:'Pot hauler with a new motor and a bigger sheave', haul:0.2, kr:58000}],
    fit:{coast:true}, name:{no:'Teinehaleren', en:'The pot hauler'}, desc:{no:'Sterkere hydraulikk og så ny motor hiver teinene 10 og 20 % fortere.', en:'Stronger hydraulics and then a new motor lift the pots 10 and 20% faster.'}},
  // the line setter's second tier (OPP2): a magazine for the tubs, 35 % off the setting in all (set: 15 % more of the base, added to the
  // setter's 20 %, prinsipp 1)
  linesetterLv:{of:'linesetter', tiers:[{no:'Linesetteren', en:'The line setter', set:0, kr:0}, {no:'Linesetter med stampemagasin', en:'Line setter with a tub magazine', set:0.15, kr:22000}],
    fit:{coast:true}, name:{no:'Linesetteren', en:'The line setter'}, desc:{no:'Med stampemagasin settes lina 35 % fortere enn uten setter.', en:'With a tub magazine the line is set 35% faster than without a setter.'}},
  // the jig sets in tiers (OPP2): tier 2, better hooks and pilk, wears half as fast (wear, a share off CARE.jig wear: jigWear in
  // 10b-gearcare.js) and every set costs half again (pc: jigKr); the tier costs that half for the sets aboard (per:'jig': tierKr)
  juksesett:{tiers:[{no:'Juksasettene', en:'The jig sets', wear:0, pc:0, kr:0}, {no:'Bedre kroker og pilk', en:'Better hooks and pilk', wear:0.5, pc:0.5, kr:0, per:'jig'}],
    fit:{coast:true}, name:{no:'Juksasett', en:'Jig sets'}, desc:{no:'Bedre kroker og pilk slites halvparten så fort. Hvert sett koster halvparten mer.', en:'Better hooks and pilk wear half as fast. Every set costs half again as much.'}}
};
// whether an item fits a vessel type: by length, and outboards only on boats with an outboard; the tiered knives and gaff not on the
// ocean fleet (coast: their factories and machines have their own numbers); the reels' tiers only where she takes four reels or more (jig);
// a tier where the item it is a tier of fits (of); what belongs to one kind of fishing only where the boat can be rigged for it (rig: the
// pot hauler and the crab tank where rigs has teiner, OB1; forRig: the line's and the nets' haulers and chutes, steg 285a; a vessel with an
// empty rigs, the trawlers and seiners, as before); the spares of a trawl only on a boat that can trawl (trawl: VESSELS.tral)
function equipFits(k, type){ const E = EQUIP[k], f = E && E.fit, V = VESSELS[type]; if (E && E.of && !equipFits(E.of, type)) return false; if (!f || !V) return !!V; return !(f.minLen && V.len < f.minLen) && !(f.maxLen && V.len > f.maxLen) && !(f.outboard && !V.outboard) && !(f.trawl && !V.tral) && !(f.house && V.fac.house === 'open') && !(f.coast && V.cls === 'hav') && !(f.jig && !((V.jukseMax || 0) >= f.jig)) && !((f.rig || f.forRig) && V.rigs && V.rigs.length && !V.rigs.includes(f.rig || f.forRig)); }
// ---- the upgrades in tiers (OPP1 of docs/planer/oppgraderinger.md, 07.11.2026)
// The rule (prinsipp 1; Jonas 07.11.2026: «jeg mener ikke vi skal ha en renters rente-effekt på oppgraderingene. Om det står 10% økning
// feks, så betyr det at økningen er 10% opp fra grunnnivået»): every tier's per cent is of the base level, and the shares add up, never
// compound: base × upgSum(a, b) = base × (1 + a + b), not base × (1 + a) × (1 + b). A share that takes time off is negative.
function upgSum(...p){ return 1 + p.reduce((a, x) => a + (+x || 0), 0); }
// the tier a boat has of a tiered item: 1 without the field (an old save, a new boat), the tier bought otherwise; 1 on a boat it does
// not fit (the ocean fleet), whatever the field says. eq: the boat's equipment (S.equip of the boat bound now), type: her type. Every tier
// is an item of its own with no price (OPP2: the haulers', the reels' and the line setter's are linehalerLv … with `of`, the item they
// are tiers of), so a tier is never the item itself
function equipLv(k, eq = S.equip, type = S.boat && S.boat.type){
  const E = EQUIP[k]; if (!E || !E.tiers) return 0; if (type && !equipFits(k, type)) return 1;
  const v = eq && eq[k]; return Math.max(1, Math.min(E.tiers.length, v === true ? 2 : Math.round(+v || 1)));
}
function equipTier(k, eq, type){ return EQUIP[k].tiers[equipLv(k, eq, type) - 1]; }
// what a tier costs a boat type: the knives per gutting place (tierUnits: stations.table), the reels' tier per reel aboard or on its way
// (per:'jukse', the fitting jobs too, so a reel bought before the tier does not get it free), the jig sets half their price for those
// aboard (per:'jig', jigSetsKr in 10b-gearcare.js), the rest once
function tierUnits(k, lv, type = S.boat && S.boat.type, eq = S.equip){
  const T = EQUIP[k].tiers[lv - 1], V = VESSELS[type]; if (!T) return 0;
  if (T.per === 'table') return (V && V.stations && V.stations.table) || 1;
  if (T.per === 'jukse') return Math.max(0, Math.round(+(eq && eq.jukse) || 0)) + (eq === S.equip ? (S.jobs || []).filter(j => j.kind === 'fit' && j.k === 'jukse').length : 0);
  return 1;
}
function tierKr(k, lv, type = S.boat && S.boat.type, eq = S.equip){
  const T = EQUIP[k].tiers[lv - 1]; if (!T) return 0;
  return T.per === 'jig' ? Math.round(T.pc * jigSetsKr()) : T.kr * tierUnits(k, lv, type, eq);
}
// what an item costs the boat now: its price, and for a reel the tiers the boat's reels have (lvKr: a reel comes at that tier)
function equipKr(k, eq = S.equip, type = S.boat && S.boat.type){
  const E = EQUIP[k]; if (!E) return 0; let p = E.price || 0;
  if (E.lvKr) for (let i = 1; i < equipLv(E.lvk, eq, type); i++) p += EQUIP[E.lvk].tiers[i].kr;
  return p;
}
// the knife's gutting pace over DECK.gut (deckMinute, deckEta, the work's left.sloy), and the gaff's shares (rail, jig, haul)
function knifeX(eq, type){ return upgSum(equipTier('kniv', eq, type).gut); }
function hookX(f, eq, type){ return equipTier('hott', eq, type)[f] || 0; }
// the slip at a half hit in the jig game (ui/10-rod-acts.js land): half the time at tier 1, less with a better gaff
const JIG_SLIP = 0.5;
function jigSlip(eq, type){ return JIG_SLIP * upgSum(-hookX('jig', eq, type)); }
// the burn curve's shape at speed v (knots): a planing hull has a hump before it planes, a displacement hull climbs past 90 % of top
// speed; fuelLph (03-simulation.js) scales it by fuelK, which vesselDerive sets so the boat burns V.lph at cruising speed
function fuelBase(v, vmax, planing){ return planing ? 1.0 + 0.03 * v * v + 3 * Math.exp(-(((v - vmax * 0.42) / 3) ** 2)) : 1 + 0.1 * v * v + (v > vmax * 0.9 ? (v - vmax * 0.9) * 6 : 0); }
function fuelKOf(V){ return V.lph / fuelBase(V.vcruise, V.vmax, V.planing); }
// what follows from the schema, worked out once here and never in the UI (docs/batplan.md del 4)
function vesselDerive(V){
  V.fuelK = fuelKOf(V); V.range = Math.round(V.fuelCap / V.lph * V.vcruise);
  V.watch = V.fac.house === 'hus' && V.berths >= 2; V.openOk = V.len < 11 && V.cls !== 'hav';
  V.haulers = Object.keys(EQUIP).filter(k => /haler$/.test(k) && equipFits(k, V.key));
  V.lsa = lsaOf(V);
  // the gear the rules ask for comes with the boat (V6 A, Jonas 28.10.2026): it is in std, and the shop sells it only where it is optional
  V.req = reqOf(V); V.std = [...new Set([...(V.std || []), ...V.req])];
  return V;
}
// the electronics the rules ask for, so they follow the boat and are never sold to her (Ø11.5, read on Lovdata 06.11.2026): a VHF with
// DSC on every decked boat and open boat with a wheelhouse (FOR-2013-11-22-1404 §§ 64 and 68; from 15 m FOR-2000-06-13-660 § 9-6); AIS
// from 15 m (§ 10-4a; under 15 m only an AIS-SART, which is kept inside); a bridge watch alarm from 10.67 m on a boat with an autopilot
// (every boat with a wheelhouse here has Autonav) and a vessel instruction beyond fjordfiske (§ 77; from 15 m § 10-7)
function reqOf(V){
  const house = V.fac.house !== 'open' || V.len >= 15, r = [];
  if (house) r.push('vhf'); if (V.len >= 15) r.push('ais'); if (house && V.len >= 10.67) r.push('brovakt');
  return r;
}
// a boat's equipment with what the rules ask for added, free (a boat bought, traded in or from an old save); the keys it added
function reqFill(eq, type){ const V = VESSELS[type]; if (!eq || !V) return []; const add = V.req.filter(k => !eq[k]); for (const k of add) eq[k] = true; return add; }
// the life-saving gear the rules ask for, so every boat carries it from the yard (forskrift om fiskefartøy under 15 meter,
// FOR-2013-11-22-1404, read on Lovdata 19.10.2026): a type-approved liferaft for everyone aboard on a decked boat over 6 m, hydrostatically
// released (§ 38; with three or fewer aboard a four-person ISO 9650-1 raft will do); a lifebuoy for every third person, at least one with
// 30 m of floating line under 10.67 m and two from there to 15 m, one with a line on each side, half of them with a light, all marked
// with the boat's name and home port (§ 43). From 15 m (forskrift om fiskefartøy fra 15 m, FOR-2000-06-13-660, read as a summary on
// Lovdata 05.11.2026, Ø11.5): rafts for 200 % of those aboard, one each side (§ 7-5); lifebuoys 3 under 24 m, 4 for 24-45 m, 6 for
// 45-75 m and 8 from 75 m, a light on half of them (under 24 m at least one), a smoke signal on at least two (under 24 m one), a 30 m
// line on one each side (§ 7-10); the smoke is the MOB light with smoke on its bracket (tools/deck/sikker.py mobroyk), which is the
// light as well, so smoke <= lights. A rescue boat (MOB boat, tools/deck/mob.py) from 45 m (§ 7-5; 24-45 m only from bankfiske II,
// which no boat here has). The raft's size is the smallest common one for the most aboard (skipper and crew).
const RAFT_CAP = [4, 6, 8, 10, 12, 16, 20, 25];
// A bare boat (V.bare: Father's old wooden boat, Jonas 09.11.2026) carries no lifebuoy and no ladder: the one in the water is hauled
// in over her low gunwale (ladder false: 14b-sikkerhet.js mobLiftOpts 'rail').
// Jonas 09.11.2026 (OB6): «Fjern livbøyen, og redningsflåten, bare båter med kapasitet for 4 mann eller mer skal ha slikt utstyr»: a boat
// for fewer than four (skipper and crew) carries no raft and no lifebuoy (nor the buoy's light and line). A game rule, stricter than the
// regulation above (§ 38 and § 43 ask a raft of a decked boat over 6 m and a buoy of every boat); it is Jonas' choice.
const LSA_MIN = 4;
function lsaOf(V){
  const n = 1 + V.crewMax, cap = RAFT_CAP.find(c => c >= n) || 25, L = V.len, big = L >= 15, few = n < LSA_MIN;
  const buoys = V.bare || few ? 0 : big ? (L < 24 ? 3 : L < 45 ? 4 : L < 75 ? 6 : 8) : Math.max(L >= 10.67 ? 2 : 1, Math.ceil(n / 3));
  return {persons:n, rafts:few ? 0 : big ? 2 : V.fac.house !== 'open' && L > 6 ? 1 : 0, cap, buoys, lines:!buoys ? 0 : big || L >= 10.67 ? 2 : 1, lights:Math.ceil(buoys / 2),
    smoke:!big ? 0 : L < 24 ? 1 : 2, mob:L >= 45 ? 1 : 0, ladder:L < 15 && !V.bare};
}
for (const k in VESSELS){ VESSELS[k].key = k; vesselDerive(VESSELS[k]); }
