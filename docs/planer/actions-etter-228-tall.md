# Regresjonen og porten på GitHubs maskiner: før og etter trimmingen

Laget av `python3 tools/ci/actionstid.py --for 2026-11-27..2026-12-11 --etter 2026-12-12..2026-12-19` (sak #702). Samme kommando gir de samme tallene igjen; kjøringene er listet nederst.

**Før:** 2026-11-27 til 2026-12-11 (15 døgn). **Etter:** 2026-12-12 til 2026-12-19 (8 døgn). Datoene er UTC, etter når kjøringen ble opprettet. Periodene er ikke like lange, så kolonnene «per døgn» er de som kan sammenlignes.

Alt er lest fra GitHubs API: kjøringene, jobbene med stegene sine, og resultatfilene hver del av regresjonen laster opp. Jobbminutter er rundet opp per jobb, slik GitHub fakturerer. Oppsett, tester og omkjøring er stegenes egne tider og summerer derfor til litt mindre enn jobbminuttene. Køtid er ventingen på en maskin og faktureres ikke.

## Regresjonen

### Nettene (uten 3D)

| | Før | Etter | Før per døgn | Etter per døgn |
|---|---|---|---|---|
| Kjøringer | 12 | 7 | 0,8 | 0,9 |
| Utfall | success 12 | success 7 | | |
| Veggtid per kjøring, median (min) | 175 | 135 | | |
| Veggtid per kjøring, p90 (min) | 226 | 229 | | |
| Jobber som fikk en maskin | 96 | 56 | 6,4 | 7,0 |
| **Jobbminutter** (fakturert, rundet opp per jobb) | 4 348 | 2 179 | 289,9 | 272,4 |
| Jobbminutter per kjøring | 362 | 311 | | |
| av dette: oppsett (min, målt per steg) | 116 | 66 | 7,8 | 8,2 |
| av dette: testene | 2 982 | 1 873 | 198,8 | 234,1 |
| av dette: røde tester én gang til | 1 185 | 199 | 79,0 | 24,9 |
| av dette: resten (planen, avgjørelsen, opplasting) | 13 | 9 | 0,9 | 1,1 |
| Køtid per jobb, median (min; ikke fakturert) | 0,0 | 0,0 | | |
| Køtid per jobb, p90 (min) | 0,0 | 0,1 | | |
| Kjøringer der sakene ble skrevet (jobben `saker` fullførte) | 12 av 12 | 7 av 7 | | |
| Deler (maskiner med tester) | 60 | 35 | | |
| Planlagte tester | 2 742 | 1 858 | | |
| **Fikk et resultat** | 2742 (100,0 %) | 1858 (100,0 %) | | |
| av dem røde (`FEIL`) | 209 | 147 | | |
| av dem tall til lesing (`LES`, aldri en feil) | 72 | 42 | | |
| Ikke kjørt: delen ble avbrutt eller gikk ut på tid | 0 tester i 0 deler | 0 tester i 0 deler | | |
| Ikke kjørt: teststeget stoppet før alle var kjørt | 0 | 0 | | |
| Deler der resultatfilene mangler (ikke med over) | 0 | 0 | | |
| Deler der planen ikke kunne leses (ikke med over) | 0 | 0 | | |

### Ukesrunden (med 3D og tidsmålingene)

| | Før | Etter | Før per døgn | Etter per døgn |
|---|---|---|---|---|
| Kjøringer | 2 | 1 | 0,1 | 0,1 |
| Utfall | cancelled 2 | success 1 | | |
| Veggtid per kjøring, median (min) | 342 | 304 | | |
| Veggtid per kjøring, p90 (min) | 342 | 304 | | |
| Jobber som fikk en maskin | 41 | 43 | 2,7 | 5,4 |
| **Jobbminutter** (fakturert, rundet opp per jobb) | 6 159 | 3 326 | 410,6 | 415,8 |
| Jobbminutter per kjøring | 3080 | 3326 | | |
| av dette: oppsett (min, målt per steg) | 47 | 63 | 3,2 | 7,8 |
| av dette: testene | 4 860 | 2 378 | 324,0 | 297,2 |
| av dette: røde tester én gang til | 1 223 | 859 | 81,6 | 107,4 |
| av dette: resten (planen, avgjørelsen, opplasting) | 4 | 3 | 0,3 | 0,4 |
| Køtid per jobb, median (min; ikke fakturert) | 0,0 | 27,4 | | |
| Køtid per jobb, p90 (min) | 0,0 | 124,7 | | |
| Kjøringer der sakene ble skrevet (jobben `saker` fullførte) | 0 av 2 | 1 av 1 | | |
| Deler (maskiner med tester) | 35 | 40 | | |
| Planlagte tester | 641 | 364 | | |
| **Fikk et resultat** | 637 (99,4 %) | 364 (100,0 %) | | |
| av dem røde (`FEIL`) | 100 | 55 | | |
| av dem tall til lesing (`LES`, aldri en feil) | 12 | 6 | | |
| Ikke kjørt: delen ble avbrutt eller gikk ut på tid | 4 tester i 2 deler | 0 tester i 0 deler | | |
| Ikke kjørt: teststeget stoppet før alle var kjørt | 0 | 0 | | |
| Deler der resultatfilene mangler (ikke med over) | 0 | 0 | | |
| Deler der planen ikke kunne leses (ikke med over) | 0 | 0 | | |

### Prøvekjøringene på pull requests (tre tester; ikke med i tallene over)

| | Før | Etter | Før per døgn | Etter per døgn |
|---|---|---|---|---|
| Kjøringer | 18 | 35 | 1,2 | 4,4 |
| Utfall | success 18 | success 35 | | |
| Veggtid per kjøring, median (min) | 7 | 9 | | |
| Veggtid per kjøring, p90 (min) | 11 | 11 | | |
| Jobber som fikk en maskin | 54 | 105 | 3,6 | 13,1 |
| **Jobbminutter** (fakturert, rundet opp per jobb) | 169 | 377 | 11,3 | 47,1 |
| Jobbminutter per kjøring | 9 | 11 | | |
| av dette: oppsett (min, målt per steg) | 32 | 62 | 2,2 | 7,7 |
| av dette: testene | 91 | 223 | 6,1 | 27,8 |
| av dette: røde tester én gang til | 1 | 1 | 0,0 | 0,1 |
| av dette: resten (planen, avgjørelsen, opplasting) | 13 | 27 | 0,9 | 3,4 |
| Køtid per jobb, median (min; ikke fakturert) | 0,0 | 0,1 | | |
| Køtid per jobb, p90 (min) | 0,0 | 0,1 | | |

## Porten (Automatisk retting)

### Kjøringene som testet noe, alle risikoklasser

| | Før | Etter | Før per døgn | Etter per døgn |
|---|---|---|---|---|
| Kjøringer | 104 | 88 | 6,9 | 11,0 |
| Utfall | cancelled 18, failure 7, success 79 | cancelled 27, failure 6, success 55 | | |
| Veggtid per kjøring, median (min) | 31 | 28 | | |
| Veggtid per kjøring, p90 (min) | 101 | 60 | | |
| Jobber som fikk en maskin | 928 | 1 038 | 61,9 | 129,8 |
| **Jobbminutter** (fakturert, rundet opp per jobb) | 8 698 | 5 812 | 579,9 | 726,5 |
| Jobbminutter per kjøring | 84 | 66 | | |
| av dette: oppsett (min, målt per steg) | 530 | 518 | 35,3 | 64,8 |
| av dette: testene | 4 677 | 3 893 | 311,8 | 486,6 |
| av dette: røde tester én gang til | 1 284 | 759 | 85,6 | 94,8 |
| av dette: resten (planen, avgjørelsen, opplasting) | 1 663 | 260 | 110,9 | 32,5 |
| Køtid per jobb, median (min; ikke fakturert) | 0,0 | 0,0 | | |
| Køtid per jobb, p90 (min) | 0,0 | 0,1 | | |

### Jobbminutter per jobb i porten (kjøringene som testet noe)

| Jobb | Før (min) | Etter (min) | Før per døgn | Etter per døgn |
|---|---|---|---|---|
| `tester` | 5 114 | 3 374 | 340,9 | 421,8 |
| `igjen` | 1 649 | 892 | 109,9 | 111,5 |
| `siste` | 28 | 683 | 1,9 | 85,4 |
| `gate` | 905 | 68 | 60,3 | 8,5 |
| `utfall` | 747 | 80 | 49,8 | 10,0 |
| `mm-tester` | 38 | 250 | 2,5 | 31,2 |
| `mot-main` | 9 | 168 | 0,6 | 21,0 |
| `plan` | 104 | 86 | 6,9 | 10,8 |
| `rode` | 92 | 68 | 6,1 | 8,5 |
| `slipp` | 5 | 64 | 0,3 | 8,0 |
| `mm-igjen` | 5 | 47 | 0,3 | 5,9 |
| `mm-plan` | 1 | 17 | 0,1 | 2,1 |
| `mm-rode` | 1 | 15 | 0,1 | 1,9 |

### Lav risiko

| | Før | Etter | Før per døgn | Etter per døgn |
|---|---|---|---|---|
| Kjøringer | 24 | 23 | 1,6 | 2,9 |
| Utfall | cancelled 2, failure 5, success 17 | failure 2, success 21 | | |
| Veggtid per kjøring, median (min) | 52 | 32 | | |
| Veggtid per kjøring, p90 (min) | 182 | 45 | | |
| Jobber som fikk en maskin | 219 | 273 | 14,6 | 34,1 |
| **Jobbminutter** (fakturert, rundet opp per jobb) | 2 529 | 1 194 | 168,6 | 149,2 |
| Jobbminutter per kjøring | 105 | 52 | | |
| av dette: oppsett (min, målt per steg) | 132 | 164 | 8,8 | 20,5 |
| av dette: testene | 1 088 | 677 | 72,5 | 84,6 |
| av dette: røde tester én gang til | 418 | 75 | 27,9 | 9,3 |
| av dette: resten (planen, avgjørelsen, opplasting) | 767 | 133 | 51,1 | 16,7 |
| Køtid per jobb, median (min; ikke fakturert) | 0,0 | 0,0 | | |
| Køtid per jobb, p90 (min) | 0,0 | 0,1 | | |

### Middels risiko

| | Før | Etter | Før per døgn | Etter per døgn |
|---|---|---|---|---|
| Kjøringer | 54 | 34 | 3,6 | 4,2 |
| Utfall | cancelled 3, failure 2, success 49 | cancelled 1, failure 4, success 29 | | |
| Veggtid per kjøring, median (min) | 37 | 36 | | |
| Veggtid per kjøring, p90 (min) | 131 | 130 | | |
| Jobber som fikk en maskin | 534 | 356 | 35,6 | 44,5 |
| **Jobbminutter** (fakturert, rundet opp per jobb) | 5 514 | 3 963 | 367,6 | 495,4 |
| Jobbminutter per kjøring | 102 | 117 | | |
| av dette: oppsett (min, målt per steg) | 346 | 273 | 23,0 | 34,1 |
| av dette: testene | 3 234 | 2 800 | 215,6 | 349,9 |
| av dette: røde tester én gang til | 826 | 615 | 55,1 | 76,9 |
| av dette: resten (planen, avgjørelsen, opplasting) | 809 | 101 | 53,9 | 12,6 |
| Køtid per jobb, median (min; ikke fakturert) | 0,0 | 0,1 | | |
| Køtid per jobb, p90 (min) | 0,0 | 0,1 | | |

### Høy risiko

| | Før | Etter | Før per døgn | Etter per døgn |
|---|---|---|---|---|
| Kjøringer | 13 | 5 | 0,9 | 0,6 |
| Utfall | success 13 | success 5 | | |
| Veggtid per kjøring, median (min) | 23 | 31 | | |
| Veggtid per kjøring, p90 (min) | 28 | 41 | | |
| Jobber som fikk en maskin | 97 | 49 | 6,5 | 6,1 |
| **Jobbminutter** (fakturert, rundet opp per jobb) | 439 | 272 | 29,3 | 34,0 |
| Jobbminutter per kjøring | 34 | 54 | | |
| av dette: oppsett (min, målt per steg) | 48 | 32 | 3,2 | 4,0 |
| av dette: testene | 217 | 143 | 14,5 | 17,9 |
| av dette: røde tester én gang til | 39 | 59 | 2,6 | 7,3 |
| av dette: resten (planen, avgjørelsen, opplasting) | 85 | 12 | 5,7 | 1,5 |
| Køtid per jobb, median (min; ikke fakturert) | 0,0 | 0,1 | | |
| Køtid per jobb, p90 (min) | 0,0 | 0,1 | | |

### Risikoklassen ikke kjent (avbrutt før porten skrev svaret, eller svaret er utløpt)

| | Før | Etter | Før per døgn | Etter per døgn |
|---|---|---|---|---|
| Kjøringer | 13 | 26 | 0,9 | 3,2 |
| Utfall | cancelled 13 | cancelled 26 | | |
| Veggtid per kjøring, median (min) | 0 | 0 | | |
| Veggtid per kjøring, p90 (min) | 0 | 21 | | |
| Jobber som fikk en maskin | 78 | 360 | 5,2 | 45,0 |
| **Jobbminutter** (fakturert, rundet opp per jobb) | 216 | 383 | 14,4 | 47,9 |
| Jobbminutter per kjøring | 17 | 15 | | |
| av dette: oppsett (min, målt per steg) | 5 | 49 | 0,3 | 6,1 |
| av dette: testene | 138 | 273 | 9,2 | 34,1 |
| av dette: røde tester én gang til | 0 | 10 | 0,0 | 1,3 |
| av dette: resten (planen, avgjørelsen, opplasting) | 2 | 14 | 0,1 | 1,7 |
| Køtid per jobb, median (min; ikke fakturert) | 0,0 | 0,0 | | |
| Køtid per jobb, p90 (min) | 0,0 | 0,1 | | |

### Kjøringer som ikke testet noe (en merkelapp, eller avbrutt før testene)

| | Før | Etter | Før per døgn | Etter per døgn |
|---|---|---|---|---|
| Kjøringer | 6 | 12 | 0,4 | 1,5 |
| Utfall | cancelled 4, failure 2 | cancelled 1, failure 3, success 8 | | |
| Veggtid per kjøring, median (min) | 0 | 0 | | |
| Veggtid per kjøring, p90 (min) | 3 | 18 | | |
| Jobber som fikk en maskin | 17 | 39 | 1,1 | 4,9 |
| **Jobbminutter** (fakturert, rundet opp per jobb) | 7 | 90 | 0,5 | 11,2 |
| Jobbminutter per kjøring | 1 | 8 | | |
| av dette: oppsett (min, målt per steg) | 0 | 7 | 0,0 | 0,9 |
| av dette: testene | 0 | 37 | 0,0 | 4,6 |
| av dette: røde tester én gang til | 0 | 2 | 0,0 | 0,3 |
| av dette: resten (planen, avgjørelsen, opplasting) | 5 | 23 | 0,3 | 2,9 |
| Køtid per jobb, median (min; ikke fakturert) | 0,0 | 0,0 | | |
| Køtid per jobb, p90 (min) | 0,0 | 0,1 | | |

## De største gjenværende kostnadene (perioden etter, jobbminutter per døgn)

| | Min per døgn | Min per 30 døgn |
|---|---|---|
| Porten: testene på rettingens bygg og arbeidsgrenen (`tester`) | 421,8 | 12 652 |
| Regresjonen, ukesrunden: testene | 297,2 | 8 916 |
| Regresjonen, nettene: testene | 234,1 | 7 022 |
| Porten: røde tester én gang til (`igjen`) | 111,5 | 3 345 |
| Regresjonen, ukesrunden: røde tester én gang til | 107,4 | 3 221 |
| Porten: enhetstestene og det avgjørelsen mangler (`siste`) | 85,4 | 2 561 |
| Porten: rettingen alene mot `main` (`mm-tester`, `mm-igjen`, `mot-main`, `slipp`) | 70,1 | 2 104 |
| Regresjonen, nettene: røde tester én gang til | 24,9 | 748 |
| Porten: kjøringer som ikke testet noe (merkelapper, avbrutt før testene) | 11,2 | 338 |
| Regresjonen, nettene: oppsett | 8,2 | 246 |
| Regresjonen, ukesrunden: oppsett | 7,8 | 235 |

Regresjonens rader er stegenes tider; portens er jobbminutter per jobb, med oppsettet i seg.

## De tregeste testene i regresjonen (perioden etter, første kjøring av hver test)

### Nettene

| Test | Minutter per kjøring (snitt) | Andel av testtiden | Målinger |
|---|---|---|---|
| `allesteder` | 74,1 | 18,9 % | 7 |
| `engelsk10` | 54,8 | 13,9 % | 5 |
| `tut` | 40,2 | 10,2 % | 7 |
| `havplantest` | 17,8 | 4,5 % | 7 |
| `markettest` | 14,6 | 3,7 % | 7 |
| `colregtest` | 12,2 | 3,1 % | 7 |
| `autoqtest` | 7,4 | 1,9 % | 3 |
| `radartest` | 7,0 | 1,8 % | 7 |
| `farttest` | 6,4 | 1,6 % | 7 |
| `stromtest` | 5,5 | 1,4 % | 7 |
| `sqltest` | 4,3 | 1,1 % | 7 |
| `dyntest` | 4,3 | 1,1 % | 7 |
| *de 12 tregeste av 272* | 248,6 | 63,3 % | |

### Ukesrunden

| Test | Minutter per kjøring (snitt) | Andel av testtiden | Målinger |
|---|---|---|---|
| `npcshot_fisk` | 150,0 | 6,1 % | 1 |
| `vessel3d` | 134,5 | 5,4 % | 1 |
| `oppshot` | 120,0 | 4,9 % | 1 |
| `allesteder` | 102,3 | 4,1 % | 1 |
| `sea3d` | 86,7 | 3,5 % | 1 |
| `dtmshot` | 80,0 | 3,2 % | 1 |
| `deckshot` | 68,1 | 2,8 % | 1 |
| `kapplopshot` | 62,8 | 2,5 % | 1 |
| `teleport3d` | 59,0 | 2,4 % | 1 |
| `hull3d` | 58,4 | 2,4 % | 1 |
| `tut` | 50,6 | 2,0 % | 1 |
| `havshot` | 48,1 | 1,9 % | 1 |
| *de 12 tregeste av 364* | 1020,5 | 41,3 % | |

## Kjøringene

Hver kjøring kan åpnes på `https://github.com/Grubleriet-AS/FishyBusiness-/actions/runs/<id>`.

- **Regresjonen, nettene, før** (12): 45975872671, 46128077792, 46244403408, 46703269957, 46988252225, 47248174588, 47502619922, 47630294671, 48054036182, 48305611264, 48579963092, 48825095426
- **Regresjonen, nettene, etter** (7): 48992567877, 49121633694, 49638530771, 49796415760, 49999723891, 50241710678, 50453287965
- **Regresjonen, ukesrunden, før** (2): 46394901227, 47794438293
- **Regresjonen, ukesrunden, etter** (1): 49324946758
- **Porten, testet noe, før** (104): 45958514818, 45968132951, 46094744527, 46110545909, 46129274864, 46137360721, 46255920167, 46255920264, 46263611286, 46267458725, 46348476541, 46398349119, 46419673562, 46434898806, 46434931472, 46434980347, 46436394963, 46573639961, 46639043660, 46790015840, 46790058373, 46823405214, 46878475088, 46917988562, 46918176319, 46923099291, 46923280264, 47526328699, 47529373448, 47529424981, 47529429229, 47529433745, 47529439444, 47529446639, 47529451832, 47529457502, 47536752308, 47536789437, 47541611506, 47572185100, 47583473119, 47583474466, 47601773069, 47709032051, 47726491432, 47754555950, 47754556496, 47761879911, 47772999360, 47781167695, 47781233891, 47781347174, 47799468356, 47814929172, 47814930398, 47898628385, 47946031226, 48008783718, 48024774262, 48024834677, 48024884832, 48050969156, 48057942354, 48058736273, 48064029780, 48066452342, 48066452412, 48075385924, 48089913257, 48090553060, 48151661836, 48151663780, 48197105835, 48211189846, 48211190902, 48262848405, 48262980332, 48268877530, 48285578153, 48302630839, 48308824681, 48360952535, 48505898304, 48505949458, 48505991971, 48506078793, 48695517173, 48714570993, 48756923397, 48756924316, 48763191483, 48763191724, 48773281988, 48773673635, 48790914923, 48794139834, 48802150032, 48807199974, 48807202710, 48810873837, 48833308291, 48848993306, 48866096911, 48884579811
- **Porten, testet noe, etter** (88): 48937500770, 48983581152, 48988640097, 48990294131, 48990294635, 48992355788, 48995095003, 49002447445, 49017118683, 49030307813, 49130513320, 49131141532, 49133810148, 49133810160, 49136982815, 49151403261, 49163102406, 49265893372, 49265893376, 49270752979, 49306982529, 49311653239, 49311657567, 49348523073, 49356395746, 49370039010, 49380695704, 49410786875, 49515606107, 49515606425, 49550374945, 49552177608, 49552671174, 49613679035, 49643332930, 49643334345, 49648695247, 49648695340, 49690466941, 49690467187, 49701358094, 49707632733, 49730951344, 49730953035, 49795400024, 49883301008, 49883303336, 49886610331, 49890247143, 49930609320, 50222549255, 50233733254, 50233734292, 50250279479, 50250280649, 50264696187, 50264696733, 50269700809, 50269701764, 50276580485, 50314392639, 50314393480, 50452454459, 50454354604, 50465379497, 50466743159, 50466800076, 50474844763, 50480326497, 50508033988, 50517882856, 50517895859, 50518632996, 50519044921, 50526014516, 50527771039, 50529392240, 50530068340, 50532961955, 50535554458, 50535946895, 50538993204, 50539421039, 50543234901, 50546189070, 50549985090, 50551911805, 50553964597

0 kall til GitHub i denne kjøringen (resten fra mellomlageret).
