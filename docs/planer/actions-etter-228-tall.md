# Regresjonen og porten på GitHubs maskiner: før og etter trimmingen

Laget av `python3 tools/ci/actionstid.py --for 2026-11-28..2026-12-11 --etter 2026-12-12..2026-12-25` (sak #702). Samme kommando gir de samme tallene igjen; kjøringene er listet nederst.

**Før:** 2026-11-28 til 2026-12-11 (14 døgn). **Etter:** 2026-12-12 til 2026-12-25 (14 døgn). Datoene er UTC, etter når kjøringen ble opprettet. Periodene er like lange.

Alt er lest fra GitHubs API: kjøringene, jobbene med stegene sine, og resultatfilene hver del av regresjonen laster opp. Jobbminutter er maskintid, rundet opp per jobb slik GitHub teller. De er **ikke penger**: repoet er åpent, og da koster GitHubs vanlige maskiner ingenting. Oppsett, tester og omkjøring er stegenes egne tider og summerer derfor til litt mindre enn jobbminuttene. Køtid er ventingen på en maskin og er ikke med i jobbminuttene.

## Regresjonen

### Nettene (uten 3D)

| | Før | Etter | Før per døgn | Etter per døgn |
|---|---|---|---|---|
| Kjøringer | 11 | 12 | 0,8 | 0,9 |
| Utfall | success 11 | success 12 | | |
| Veggtid per kjøring, median (min) | 175 | 135 | | |
| Veggtid per kjøring, p90 (min) | 226 | 209 | | |
| Jobber som fikk en maskin | 88 | 96 | 6,3 | 6,9 |
| **Jobbminutter** (maskintid, rundet opp per jobb) | 4 034 | 3 986 | 288,1 | 284,7 |
| Jobbminutter per kjøring | 367 | 332 | | |
| av dette: oppsett (min, målt per steg) | 110 | 109 | 7,9 | 7,8 |
| av dette: testene | 2 771 | 3 506 | 197,9 | 250,4 |
| av dette: røde tester én gang til | 1 094 | 304 | 78,2 | 21,7 |
| av dette: resten (planen, avgjørelsen, opplasting) | 12 | 15 | 0,9 | 1,1 |
| Køtid per jobb, median (min) | 0,0 | 0,1 | | |
| Køtid per jobb, p90 (min) | 0,0 | 0,1 | | |
| Kjøringer der sakene ble skrevet (jobben `saker` fullførte) | 11 av 11 | 12 av 12 | | |
| Deler (maskiner med tester) | 55 | 60 | | |
| Planlagte tester | 2 529 | 3 240 | | |
| **Fikk et resultat** | 2529 (100,0 %) | 3240 (100,0 %) | | |
| av dem røde (`FEIL`) | 197 | 242 | | |
| av dem tall til lesing (`LES`, aldri en feil) | 66 | 72 | | |
| Ikke kjørt: delen ble avbrutt eller gikk ut på tid | 0 tester i 0 deler | 0 tester i 0 deler | | |
| Ikke kjørt: teststeget stoppet før alle var kjørt | 0 | 0 | | |
| Deler der resultatfilene mangler (ikke med over) | 0 | 0 | | |
| Deler der planen ikke kunne leses (ikke med over) | 0 | 0 | | |

### Ukesrunden (med 3D og tidsmålingene)

| | Før | Etter | Før per døgn | Etter per døgn |
|---|---|---|---|---|
| Kjøringer | 2 | 2 | 0,1 | 0,1 |
| Utfall | cancelled 2 | success 2 | | |
| Veggtid per kjøring, median (min) | 342 | 303 | | |
| Veggtid per kjøring, p90 (min) | 342 | 304 | | |
| Jobber som fikk en maskin | 41 | 83 | 2,9 | 5,9 |
| **Jobbminutter** (maskintid, rundet opp per jobb) | 6 159 | 6 125 | 439,9 | 437,5 |
| Jobbminutter per kjøring | 3080 | 3062 | | |
| av dette: oppsett (min, målt per steg) | 47 | 120 | 3,4 | 8,5 |
| av dette: testene | 4 860 | 4 864 | 347,1 | 347,4 |
| av dette: røde tester én gang til | 1 223 | 1 091 | 87,4 | 77,9 |
| av dette: resten (planen, avgjørelsen, opplasting) | 4 | 6 | 0,3 | 0,4 |
| Køtid per jobb, median (min) | 0,0 | 27,4 | | |
| Køtid per jobb, p90 (min) | 0,0 | 100,6 | | |
| Kjøringer der sakene ble skrevet (jobben `saker` fullførte) | 0 av 2 | 2 av 2 | | |
| Deler (maskiner med tester) | 35 | 77 | | |
| Planlagte tester | 641 | 748 | | |
| **Fikk et resultat** | 637 (99,4 %) | 748 (100,0 %) | | |
| av dem røde (`FEIL`) | 100 | 110 | | |
| av dem tall til lesing (`LES`, aldri en feil) | 12 | 12 | | |
| Ikke kjørt: delen ble avbrutt eller gikk ut på tid | 4 tester i 2 deler | 0 tester i 0 deler | | |
| Ikke kjørt: teststeget stoppet før alle var kjørt | 0 | 0 | | |
| Deler der resultatfilene mangler (ikke med over) | 0 | 0 | | |
| Deler der planen ikke kunne leses (ikke med over) | 0 | 0 | | |

### Prøvekjøringene på pull requests (tre tester; ikke med i tallene over)

| | Før | Etter | Før per døgn | Etter per døgn |
|---|---|---|---|---|
| Kjøringer | 16 | 70 | 1,1 | 5,0 |
| Utfall | success 16 | failure 1, success 69 | | |
| Veggtid per kjøring, median (min) | 8 | 9 | | |
| Veggtid per kjøring, p90 (min) | 11 | 11 | | |
| Jobber som fikk en maskin | 48 | 208 | 3,4 | 14,9 |
| **Jobbminutter** (maskintid, rundet opp per jobb) | 153 | 756 | 10,9 | 54,0 |
| Jobbminutter per kjøring | 10 | 11 | | |
| av dette: oppsett (min, målt per steg) | 31 | 124 | 2,2 | 8,9 |
| av dette: testene | 83 | 444 | 5,9 | 31,7 |
| av dette: røde tester én gang til | 1 | 8 | 0,1 | 0,6 |
| av dette: resten (planen, avgjørelsen, opplasting) | 12 | 53 | 0,8 | 3,8 |
| Køtid per jobb, median (min) | 0,0 | 0,1 | | |
| Køtid per jobb, p90 (min) | 0,0 | 0,2 | | |

## Porten (Automatisk retting)

### Kjøringene som testet noe, alle risikoklasser

| | Før | Etter | Før per døgn | Etter per døgn |
|---|---|---|---|---|
| Kjøringer | 90 | 166 | 6,4 | 11,9 |
| Utfall | cancelled 6, failure 7, success 77 | cancelled 35, failure 21, success 110 | | |
| Veggtid per kjøring, median (min) | 35 | 33 | | |
| Veggtid per kjøring, p90 (min) | 117 | 117 | | |
| Jobber som fikk en maskin | 836 | 1 992 | 59,7 | 142,3 |
| **Jobbminutter** (maskintid, rundet opp per jobb) | 8 526 | 16 176 | 609,0 | 1155,4 |
| Jobbminutter per kjøring | 95 | 97 | | |
| av dette: oppsett (min, målt per steg) | 519 | 1 296 | 37,0 | 92,6 |
| av dette: testene | 4 581 | 10 748 | 327,2 | 767,7 |
| av dette: røde tester én gang til | 1 248 | 2 647 | 89,1 | 189,1 |
| av dette: resten (planen, avgjørelsen, opplasting) | 1 651 | 601 | 117,9 | 42,9 |
| Køtid per jobb, median (min) | 0,0 | 0,1 | | |
| Køtid per jobb, p90 (min) | 0,0 | 0,2 | | |

### Jobbminutter per jobb i porten (kjøringene som testet noe)

| Jobb | Før (min) | Etter (min) | Før per døgn | Etter per døgn |
|---|---|---|---|---|
| `tester` | 5 008 | 9 601 | 357,7 | 685,8 |
| `igjen` | 1 607 | 2 894 | 114,8 | 206,7 |
| `siste` | 28 | 1 265 | 2,0 | 90,4 |
| `gate` | 895 | 151 | 63,9 | 10,8 |
| `mm-tester` | 38 | 895 | 2,7 | 63,9 |
| `utfall` | 745 | 181 | 53,2 | 12,9 |
| `mot-main` | 9 | 394 | 0,6 | 28,1 |
| `plan` | 94 | 177 | 6,7 | 12,6 |
| `rode` | 90 | 161 | 6,4 | 11,5 |
| `mm-igjen` | 5 | 244 | 0,4 | 17,4 |
| `slipp` | 5 | 143 | 0,4 | 10,2 |
| `mm-plan` | 1 | 37 | 0,1 | 2,6 |
| `mm-rode` | 1 | 33 | 0,1 | 2,4 |

### Lav risiko

| | Før | Etter | Før per døgn | Etter per døgn |
|---|---|---|---|---|
| Kjøringer | 24 | 42 | 1,7 | 3,0 |
| Utfall | cancelled 2, failure 5, success 17 | failure 7, success 35 | | |
| Veggtid per kjøring, median (min) | 52 | 32 | | |
| Veggtid per kjøring, p90 (min) | 182 | 45 | | |
| Jobber som fikk en maskin | 219 | 508 | 15,6 | 36,3 |
| **Jobbminutter** (maskintid, rundet opp per jobb) | 2 529 | 2 281 | 180,6 | 162,9 |
| Jobbminutter per kjøring | 105 | 54 | | |
| av dette: oppsett (min, målt per steg) | 132 | 321 | 9,4 | 22,9 |
| av dette: testene | 1 088 | 1 287 | 77,7 | 92,0 |
| av dette: røde tester én gang til | 418 | 162 | 29,8 | 11,6 |
| av dette: resten (planen, avgjørelsen, opplasting) | 767 | 240 | 54,8 | 17,2 |
| Køtid per jobb, median (min) | 0,0 | 0,1 | | |
| Køtid per jobb, p90 (min) | 0,0 | 0,1 | | |

### Middels risiko

| | Før | Etter | Før per døgn | Etter per døgn |
|---|---|---|---|---|
| Kjøringer | 52 | 65 | 3,7 | 4,6 |
| Utfall | cancelled 3, failure 2, success 47 | cancelled 3, failure 8, success 54 | | |
| Veggtid per kjøring, median (min) | 37 | 39 | | |
| Veggtid per kjøring, p90 (min) | 131 | 215 | | |
| Jobber som fikk en maskin | 513 | 739 | 36,6 | 52,8 |
| **Jobbminutter** (maskintid, rundet opp per jobb) | 5 350 | 9 890 | 382,1 | 706,4 |
| Jobbminutter per kjøring | 103 | 152 | | |
| av dette: oppsett (min, målt per steg) | 334 | 617 | 23,9 | 44,1 |
| av dette: testene | 3 138 | 6 690 | 224,2 | 477,8 |
| av dette: røde tester én gang til | 791 | 1 991 | 56,5 | 142,2 |
| av dette: resten (planen, avgjørelsen, opplasting) | 798 | 212 | 57,0 | 15,2 |
| Køtid per jobb, median (min) | 0,0 | 0,1 | | |
| Køtid per jobb, p90 (min) | 0,0 | 0,2 | | |

### Høy risiko

| | Før | Etter | Før per døgn | Etter per døgn |
|---|---|---|---|---|
| Kjøringer | 13 | 25 | 0,9 | 1,8 |
| Utfall | success 13 | cancelled 2, failure 6, success 17 | | |
| Veggtid per kjøring, median (min) | 23 | 39 | | |
| Veggtid per kjøring, p90 (min) | 28 | 117 | | |
| Jobber som fikk en maskin | 97 | 243 | 6,9 | 17,4 |
| **Jobbminutter** (maskintid, rundet opp per jobb) | 439 | 2 474 | 31,4 | 176,7 |
| Jobbminutter per kjøring | 34 | 99 | | |
| av dette: oppsett (min, målt per steg) | 48 | 179 | 3,4 | 12,8 |
| av dette: testene | 217 | 1 647 | 15,5 | 117,7 |
| av dette: røde tester én gang til | 39 | 438 | 2,8 | 31,3 |
| av dette: resten (planen, avgjørelsen, opplasting) | 85 | 81 | 6,1 | 5,8 |
| Køtid per jobb, median (min) | 0,0 | 0,1 | | |
| Køtid per jobb, p90 (min) | 0,0 | 0,3 | | |

### Risikoklassen ikke kjent (avbrutt før porten skrev svaret, eller svaret er utløpt)

| | Før | Etter | Før per døgn | Etter per døgn |
|---|---|---|---|---|
| Kjøringer | 1 | 34 | 0,1 | 2,4 |
| Utfall | cancelled 1 | cancelled 30, success 4 | | |
| Veggtid per kjøring, median (min) | 117 | 17 | | |
| Veggtid per kjøring, p90 (min) | 117 | 32 | | |
| Jobber som fikk en maskin | 7 | 502 | 0,5 | 35,9 |
| **Jobbminutter** (maskintid, rundet opp per jobb) | 208 | 1 531 | 14,9 | 109,4 |
| Jobbminutter per kjøring | 208 | 45 | | |
| av dette: oppsett (min, målt per steg) | 5 | 179 | 0,3 | 12,8 |
| av dette: testene | 138 | 1 123 | 9,9 | 80,2 |
| av dette: røde tester én gang til | 0 | 56 | 0,0 | 4,0 |
| av dette: resten (planen, avgjørelsen, opplasting) | 1 | 67 | 0,1 | 4,8 |
| Køtid per jobb, median (min) | 0,0 | 0,0 | | |
| Køtid per jobb, p90 (min) | 0,0 | 0,1 | | |

### Kjøringer som ikke testet noe (en merkelapp, eller avbrutt før testene)

| | Før | Etter | Før per døgn | Etter per døgn |
|---|---|---|---|---|
| Kjøringer | 18 | 60 | 1,3 | 4,3 |
| Utfall | cancelled 16, failure 2 | cancelled 38, failure 6, success 16 | | |
| Veggtid per kjøring, median (min) | 0 | 0 | | |
| Veggtid per kjøring, p90 (min) | 2 | 0 | | |
| Jobber som fikk en maskin | 88 | 477 | 6,3 | 34,1 |
| **Jobbminutter** (maskintid, rundet opp per jobb) | 15 | 56 | 1,1 | 4,0 |
| Jobbminutter per kjøring | 1 | 1 | | |
| av dette: oppsett (min, målt per steg) | 0 | 0 | 0,0 | 0,0 |
| av dette: testene | 0 | 0 | 0,0 | 0,0 |
| av dette: røde tester én gang til | 0 | 0 | 0,0 | 0,0 |
| av dette: resten (planen, avgjørelsen, opplasting) | 5 | 13 | 0,4 | 1,0 |
| Køtid per jobb, median (min) | 0,0 | 0,0 | | |
| Køtid per jobb, p90 (min) | 0,0 | 0,0 | | |

## De største gjenværende kostnadene (perioden etter, jobbminutter per døgn)

| | Min per døgn | Min per 30 døgn |
|---|---|---|
| Porten: testene på rettingens bygg og arbeidsgrenen (`tester`) | 685,8 | 20 574 |
| Regresjonen, ukesrunden: testene | 347,4 | 10 423 |
| Regresjonen, nettene: testene | 250,4 | 7 512 |
| Porten: røde tester én gang til (`igjen`) | 206,7 | 6 201 |
| Porten: rettingen alene mot `main` (`mm-tester`, `mm-igjen`, `mot-main`, `slipp`) | 124,7 | 3 741 |
| Porten: enhetstestene og det avgjørelsen mangler (`siste`) | 90,4 | 2 711 |
| Regresjonen, ukesrunden: røde tester én gang til | 77,9 | 2 338 |
| Regresjonen, nettene: røde tester én gang til | 21,7 | 652 |
| Regresjonen, ukesrunden: oppsett | 8,5 | 256 |
| Regresjonen, nettene: oppsett | 7,8 | 234 |
| Porten: kjøringer som ikke testet noe (merkelapper, avbrutt før testene) | 4,0 | 120 |

Regresjonens rader er stegenes tider; portens er jobbminutter per jobb, med oppsettet i seg.

## De tregeste testene i regresjonen (perioden etter, første kjøring av hver test)

### Nettene

| Test | Minutter per kjøring (snitt) | Andel av testtiden | Målinger |
|---|---|---|---|
| `allesteder` | 82,6 | 19,4 % | 12 |
| `engelsk10` | 58,6 | 13,7 % | 10 |
| `tut` | 48,4 | 11,3 % | 12 |
| `havplantest` | 21,0 | 4,9 % | 12 |
| `markettest` | 13,0 | 3,0 % | 12 |
| `colregtest` | 12,2 | 2,9 % | 12 |
| `radartest` | 7,1 | 1,7 % | 12 |
| `autoqtest` | 6,6 | 1,5 % | 8 |
| `farttest` | 6,4 | 1,5 % | 12 |
| `stromtest` | 5,3 | 1,2 % | 12 |
| `sqltest` | 4,8 | 1,1 % | 12 |
| `synctest` | 4,8 | 1,1 % | 12 |
| *de 12 tregeste av 280* | 270,8 | 63,5 % | |

### Ukesrunden

| Test | Minutter per kjøring (snitt) | Andel av testtiden | Målinger |
|---|---|---|---|
| `npcshot_fisk` | 150,0 | 5,8 % | 2 |
| `oppshot` | 120,0 | 4,6 % | 2 |
| `vessel3d` | 116,2 | 4,5 % | 2 |
| `sea3d` | 103,5 | 4,0 % | 2 |
| `allesteder` | 83,6 | 3,2 % | 2 |
| `dtmshot` | 75,5 | 2,9 % | 2 |
| `deckshot` | 62,2 | 2,4 % | 2 |
| `engelsk10` | 59,2 | 2,3 % | 1 |
| `tut` | 52,6 | 2,0 % | 2 |
| `havshot` | 51,5 | 2,0 % | 2 |
| `kapplopshot` | 51,3 | 2,0 % | 2 |
| `sprelltest` | 47,3 | 1,8 % | 2 |
| *de 12 tregeste av 384* | 972,8 | 37,5 % | |

## Kjøringene

Hver kjøring kan åpnes på `https://github.com/Grubleriet-AS/FishyBusiness-/actions/runs/<id>`.

- **Regresjonen, nettene, før** (11): 46128077792, 46244403408, 46703269957, 46988252225, 47248174588, 47502619922, 47630294671, 48054036182, 48305611264, 48579963092, 48825095426
- **Regresjonen, nettene, etter** (12): 48992567877, 49121633694, 49638530771, 49796415760, 49999723891, 50241710678, 50453287965, 50590908610, 51001579565, 51274283860, 51535996350, 51749225473
- **Regresjonen, ukesrunden, før** (2): 46394901227, 47794438293
- **Regresjonen, ukesrunden, etter** (2): 49324946758, 50749981048
- **Porten, testet noe, før** (90): 46094744527, 46110545909, 46129274864, 46137360721, 46255920167, 46263611286, 46267458725, 46348476541, 46398349119, 46419673562, 46434898806, 46434931472, 46434980347, 46436394963, 46573639961, 46639043660, 46790015840, 46790058373, 46823405214, 46878475088, 46917988562, 46918176319, 46923099291, 46923280264, 47526328699, 47529373448, 47529424981, 47529429229, 47529433745, 47529439444, 47529446639, 47529451832, 47529457502, 47536752308, 47536789437, 47541611506, 47572185100, 47583474466, 47601773069, 47709032051, 47726491432, 47754556496, 47761879911, 47772999360, 47781167695, 47781233891, 47781347174, 47799468356, 47814930398, 47898628385, 47946031226, 48008783718, 48024774262, 48024834677, 48024884832, 48050969156, 48057942354, 48058736273, 48064029780, 48066452412, 48075385924, 48089913257, 48090553060, 48151663780, 48197105835, 48211190902, 48262848405, 48262980332, 48268877530, 48285578153, 48302630839, 48308824681, 48505949458, 48505991971, 48506078793, 48695517173, 48714570993, 48756924316, 48763191724, 48773281988, 48773673635, 48790914923, 48794139834, 48802150032, 48807202710, 48810873837, 48833308291, 48848993306, 48866096911, 48884579811
- **Porten, testet noe, etter** (166): 48937500770, 48983581152, 48988640097, 48990294635, 48992355788, 48995095003, 49002447445, 49017118683, 49030307813, 49130513320, 49131141532, 49133810148, 49133810160, 49136982815, 49151403261, 49163102406, 49169503384, 49265893372, 49270752979, 49306982529, 49311657567, 49348523073, 49356395746, 49380695704, 49410786875, 49515606425, 49550374945, 49552177608, 49552671174, 49613679035, 49643334345, 49648695247, 49669084599, 49690466941, 49690467187, 49701358094, 49707632733, 49730953035, 49795400024, 49883303336, 49886610331, 49890247143, 49930609320, 50222549255, 50233734292, 50250280649, 50264696733, 50269701764, 50276580485, 50314393480, 50452454459, 50454354604, 50465379497, 50466800076, 50474844763, 50480326497, 50508033988, 50517882856, 50517895859, 50518632996, 50519044921, 50526014516, 50527771039, 50529392240, 50530068340, 50532961955, 50535554458, 50535946895, 50538993204, 50539421039, 50543234901, 50546189070, 50549985090, 50551911805, 50553964597, 50557880171, 50558428743, 50563446722, 50570201870, 50595313356, 50596108128, 50596540901, 50606426614, 50607713030, 50608614069, 50610336974, 50613595859, 50613842015, 50614816293, 50616373131, 50621524231, 50621524287, 50624049718, 50629127082, 50650844563, 50652009400, 50656868168, 50657305229, 50659646218, 50666122454, 50667880639, 50675306046, 50677006539, 50678388456, 50681446669, 50681447377, 50691875218, 50700477153, 50701718382, 50703149147, 50788852839, 50793064141, 50821621044, 50825658237, 50838008857, 50839164076, 51035028027, 51040108461, 51069835692, 51073360675, 51079786226, 51086701950, 51090286272, 51113241984, 51148044150, 51181954278, 51195052960, 51199888196, 51244075392, 51244075983, 51261735986, 51292141545, 51323829411, 51479998170, 51505898864, 51532583372, 51539892137, 51544660909, 51557065300, 51584278814, 51608872332, 51610025022, 51611644332, 51613255425, 51659368194, 51683483902, 51699638869, 51706655847, 51811483364, 51814899522, 51814951657, 51815220235, 51819020982, 51834329515, 51840541976, 51840548768, 51840555153, 51840562008, 51841856704, 51842187632, 51845008427, 51845016170, 51848828746, 51848828948, 51850327667, 51866353713
