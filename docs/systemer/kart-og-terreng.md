# Kartdataene: rammen, pakkene, rørledningen og kjernen

> Flyttet ordrett fra `docs/OVERLEVERING.md` 26.10.2026 (`docs/utviklingsplan.md`, fase A). Tallene i overskriftene er de gamle kapittelnumrene; `docs/systemer/gamle-numre.md` viser hvor hvert nummer havnet. Nytt skrives inn her, under det systemet det gjelder.

## 4.5 Rammen, projeksjonen og presisjonen (kystplanen, fase K2 og K4, 02.10.2026)

Forberedelser til hele kysten (planen står i `docs/kart/`). Fra K4 er spillets ramme den nasjonale UTM 33-rammen (4.7).

- **Projeksjonen** (`core/00-proj.js`, første fil i det felles skriptet, med `'use strict'`):
  - `utm33(lat, lon)` gir `{E, N, gamma, k}` og `utm33inv(E, N)` går tilbake. Krüger/Karney med sjette ordens rekker. Avviket mot PROJ (EPSG:25833) er 0,006 mm fra Utsira til Grense Jakobselv (`projtest.py`, referansen fra `tools/map/projref.py`).
  - `gamma` er meridiankonvergensen: sann kurs = rutenettskurs + γ.
  - `natP`/`natLL` er den nasjonale rammen i km: x = (E + 250 km)/1000, y = (8 050 km − N)/1000. Fra K4 er dette spillets ramme: `P`/`LL` i `01-world.js` er `natP`/`natLL`.
- **`gridKey(ix, iy)`** er nøkkelen for rutenettsceller, med `gridKeyX`/`gridKeyY` tilbake. Den tåler 2²⁰ celler hver vei og negative tall. Strøklengdebufferet, varmekartet, 3D-bitene og kamerakollisjonen bruker den.
- **Den gamle rammen** (`01-world.js`):
  - Senja-dataene og det håndplasserte innholdet er laget i den gamle rammen: flat ved 69,35° N, km fra 69,72° N 16,55° Ø.
  - `LG(x, y)`, `LGa([x, y])` og `LGm([x, z] i meter)` fører dem inn i spillets ramme med den eksakte projeksjonen, og `LGI(p)` fører tilbake.
  - `LGu(o, u)` dreier en retning, og `LGrot(x, y)` er vinkelen rammen dreies med (omtrent −γ).
  - I K2 var dette en ren forskyvning, `FR`, og torturtesten (`#frameshift`, `KYST_SHIFT=1`) flyttet rammen 1 000 km. Begge er borte i K4, fordi spillet nå ligger 810–892 km øst og 311–397 km sør for origo.
- **Oppstartsbarrieren** (`11-boot.js`): klokka og catch-up venter på `SIMREADY`, som settes når kartpakkene båtene trenger er lastet (4.6). `boottest.py` tester det.
- **Presisjon i 3D** (`view3d.js`):
  - Meshene i verden har hjørnene relativt til sitt eget origo `m.o` (`MB().mesh(o)`, `NB().mesh(o)`, `makeMesh`, `unitPatch`, bitene på 1 km og lysene deres). Modellmatrisen `relM(m)` er origo minus øye, regnet i doble tall.
  - Skyggerne regner verden fra gjengivelsesorigoet `RO`, et multiplum av 4 096 m nær øyet som flyttes først etter 40 km. Det gjelder:
    - bølgefasene og gruppefasene (`uGp`), regnet i doble tall per bølge
    - havets origo og sjøtilstandsrutene
    - kjølvannet
    - terrengets teksturkoordinater (`uPO`)
  - Bygg, fin kyst, veier, sjørokk og kjølvannets hekk lagres i Float64.
  - Uten dette blir Float32 6–12 cm grov 1 000 km fra origo, og bølgefasen går i stykker.
- **Bygget** (`build.mjs`) kompilerer hvert skript som helhet med `node:vm`, så et navn som er deklarert i to filer stopper bygget, ikke siden.

## 4.6 Kartdataene i pakker (kystplanen, fase K3, 02.10.2026)

- **Dyp til havs (07.10.2026, for blåkveita; fra H1b R2 GEBCO 2025 over hele rammen, 4.9c):** kjernelaget `deep` var havbunnen fra Terrarium (ETOPO1 til havs) på 1 km celler over hele rammen, i 10 m steg (u8, `dec:'x10'`, opp til 2550 m, 0 = land eller ingen data). `tools/map/deep.py` skriver det inn i kjernepakken i `src/data/map` (navnet og manifestet endres), og `tools/map/game.py` tar den nye kjernen for hele kysten. Kjør `deep.py` på nytt etter at `region.py` har skrevet en ny kjerne. `depthF` bruker laget utenfor kystflisene (`offDepth`), og inne i flisene der flisa har modellens fyllverdi i stedet for Kartverkets dyp og er dypere enn 150 m (`tileDepth`). Blokkbufferen har plass til 16 lag (`gridKey * 16 + id`).

Rasterkartene ligger ikke lenger i siden. Siden gikk fra 9,3 til 6,2 MB, og kartpakkene er 3,3 MB (2,8 MB i K3, før rammen ble 90 × 90 km i K4).

- **Bygget:** `node build.mjs` kaller `writeMap` i `tools/mappack.mjs`.
  - Den leser `src/data/geo-*.b64` og `hgt.b64` og pakker dem ut slik siden gjorde.
  - Fra K4 samples lagene om til den nasjonale rammen (4.7). Cellene telles fra rammens origo, så celle (ix, iy) med størrelse c dekker x i [ix·c, (ix+1)·c). Blokkene på 10 km og flisene på 50 km står dermed likt over hele kysten. For Senja går blokkene fra x 800 til 900 og y 310 til 400 km.
  - Avstanden til land regnes her fra den nye masken, ikke lenger i siden.
  - Pakkene lages bare på nytt når kildene endrer seg: dataene, `mappack.mjs` eller `00-proj.js` (`src` i manifestet). Første bygg tar rundt 4 s ekstra.
  - Hvert lag deles i blokker på 10 × 10 km, som pakkes hver for seg med deflate. 16-bitslagene (dybde og høyde) lagres som rest etter medianprediktoren, slik siden lagret dem før.
  - En pakke har blokkene av ett slag i én flis på 50 × 50 km:
    `'KMP1'`, u32 lengden på hodet, hodet som JSON (`{kind, tile, blocks:[[lag, bx, by, offset, lengde]]}`) og blokkene.
  - Filnavnet har de første 12 hex-tegnene av pakkens SHA-256 og endelsen `.wasm`, fordi artifacten avviser `.bin` (K1). `dist/map/manifest.json` lister lagene og pakkene.
- **Slagene:**

  | Slag | Lag | Lastes |
  |---|---|---|
  | `core` | `mask` (land, 25 m), `dc` (avstand til land, 100 m), `expo` (eksponering, 500 m) | alltid, før spillet starter |
  | `sim` | `depth` (dybde i halve meter, 50 m) | rundt båtene og redskapene før klokka går |
  | `view` | `hgt` (høyde, 25 m), `forest` (skog, 50 m), `cover` (arealdekket, 50 m, fra 28.10.2026: 4.11c i `3d-verden.md`) | til 3D, etter hvert som de kommer |

  - Det som ser langt, leser bare kjernen: strøklengdestrålene og den lokale flåtens drift og fiske. Derfor ligger 25 m-masken i kjernen. Den er 63 KB for Senja og anslått til rundt 10 MB for hele kysten. K6 kan gi de som ser langt en grovere maske.
  - Planen hadde masken i `sim`. `maptest` viste at strøklengdestrålene da leste pakker langt fra båten.
- **Lasteren** (`core/01b-mapdata.js`):
  - `mapStart` leser manifestet.
  - `mapLoad(pk)` henter en pakke én gang. Den lagres i IndexedDB (`kyst-map`) etter hashen, så en ny publisering bare henter det som er endret.
  - En blokk pakkes ut synkront med fflate (`src/js/lib/fflate.js`, MIT) første gang den leses. Den beholdes så lenge det er plass: `MAPD.budget` er 96 MB, og den som er brukt minst nylig, går først. Høydene er Float32, så 96 MB trengs til hele Senja i 3D. K8 gjør dem til Int16.
  - Lesing:
    - `rcell(L, ix, iy)` gir én celle. Den siste blokka per lag holdes ved hånden med sin første celle (`L.ox`, `L.oy`), så en celle i den leses uten divisjonene (Ø3a, 07.11.2026; samme celler og samme kast, `tests/unit/rcell.test.mjs`); `mapDrop` nullstiller `ox` og `oy` med `bx` og `by`.
    - `rbil(L, p)` interpolerer bilineært i km, med samme regning som `gridBilinear`.
    - `rbilM(L, x, z)` gjør det samme i meter.
    - `isLand`, `coastDist`, `depthF`, `exposure`, `swellFactor`, `approachPath`, ruta, sjøkartet, terrenget og skogen leser alle gjennom disse.
  - **Leser noe en blokk som ikke er lastet, er det en feil** (`MAPD.miss` telles). Spillet bruker aldri reserveverdier, så resultatet avhenger aldri av hva som tilfeldigvis er lastet.
- **Barrieren:**
  - `simAreaReady()` (`01b-mapdata.js`) krever at `sim`-pakkene er lastet innen `MAPD.simR` (4 km) fra hver båt du eier og 1,6 km (`FETCH.reach`) fra midten av hvert redskap i sjøen. Det dekker ekkoloddet, sonaren og plotteren.
  - Mangler noe, bes det om, og `playMinutes` i `08-actions.js` stopper. Minuttene som gjenstår, står i `CATCH_LEFT`. `tick` spiller dem når pakken er kommet, uten å vente i `step()`.
  - `bootMap` i `11-boot.js` laster kjernen og `sim`-pakkene rundt de lagrede båtene, rutene deres, redskapene, havnene og feltene før `bootGame` leser lagringen. 3D laster `view`-pakkene i `init`.
  - Visninger som leser lenger ut, spør først med `mapViewReady` og tegner uten dybde til pakken er kommet: sjøkartet beholder det forrige bildet, og 3D-strandteksturen og plotteren tegner dypt vann (skjermen på skiffens konsoll tar det grove landet fra kjernen, `isLandFar`, som det lille kartet). Varmekartet venter. `mapViewReady` spør også 130 m utenfor ruta, fordi dybden leses fra cellene ved siden av punktet (`depthWater`), og langs en flisekant ligger de i naboflisa (26.12.2026; `kartkant.test.mjs`).
  - Det 3D-bildet spør om selv i en ramme (dyrene, `wildSpawn`), spør først med `mapReadyAt`: `isLand` og `depthF` kaster for en blokk som ikke er lastet, og da mister spilleren hele rammen. Den åpne båten mistet to i sekundet mens kartet foran henne manglet, fordi konsollens skjerm males hvert halve sekund (26.12.2026; `teleport3d`, `KYST_TP=kartborte`).
- **Testene går over HTTP:**
  - `tests/_env.py` starter en egen server for hver test på en ledig port, fordi `file://` ikke kan hente filer. Hver test får dermed sin egen opprinnelse og sin egen `localStorage`.
  - `KYST_DIST=<mappe>` tester et annet bygg enn `dist/`, og bygget skriver dit med samme variabel.
  - `tools/serve.py` serverer `dist/` for manuell testing.
- **`maptest.py`** holder igjen én `sim`-pakke (sletter den i siden og i IndexedDB, og holder svaret med `page.route`). Den sjekker at:
  - klokka stopper før båten kommer innen rekkevidde, og står stille så lenge pakken mangler
  - resten spilles når pakken kommer
  - turen ender nøyaktig som en tur med alt lastet (tid, sted, fangst, penger og logg)
  - ingenting leser fra en pakke som ikke er lastet

  Simuleringen trekker da fra en egen tilfeldighetsgenerator, så det siden trekker selv i mellomtiden, ikke forskyver den.

## 4.7 Over til UTM 33 (kystplanen, fase K4, 02.10.2026)

Dette er den eneste tilsiktede endringen i oppførsel i kartfasen. Spillets ramme er nå UTM sone 33 i km (4.5), og Senja ligger der den ligger på hele kysten.

- **Dataene:**
  - Vektorene (kystpolygonene, den fine kysten, veier, molo og kaier, sjømerker, bruer, dybdekurver og bygg) går punkt for punkt gjennom `LG`/`LGm` når siden lastes. Den eksakte projeksjonen tar rundt 0,5 µs per punkt.
  - Byggene dreies med `LGrot`. Retningene til havneenhetene dreies med `LGu`.
  - Rastrene samples om når bygget kjøres (`tools/mappack.mjs`, 4.6):
    - dybde, høyde (i meter mellom kodene), eksponering: bilineært
    - skog: nærmeste celle
    - avstand til land: regnet på nytt
  - Den omvendte projeksjonen erstattes der av et polynom av femte grad, med avvik rundt 0,1 mm.
  - **Masken** rastreres på nytt fra de fine kystpolygonene (`geo-fine.b64`) i den nye rammen. Der den gamle masken og polygonene er uenige, gjelder den gamle masken (holmer og skjær som polygonene mangler, og noen kaiender, 8 785 celler). Utenfor det gamle kvadratet brukes den gamle maskens nærmeste kantcelle.
  - Mot den gamle masken avviker 0,14 % av cellene, alle langs kysten.
  - Alle havnepunktene ligger i vann.
- **Utstrekningen:**
  - `MAPB` er boksen rundt det gamle kvadratet: x 810,0–892,0 og y 311,4–397,1.
  - Kvadratet er dreid 1,4–3,3°. I de smale trekantene mellom kvadratet og boksen står kantdataene strukket ut.
  - Utenfor `MAPB` er det land (`isLand`).
- **γ** (`gridGamma(p)`, per km-rute):
  - Simuleringen og 3D regner i rutenettet: kurs, strøklengdestrålene, bølgene og dønningen i 3D, drift og skipsbevegelsene.
  - Det som kommer inn som sann retning, dreies med −γ: vinden og dønningen inn i strøklengden og 3D, solens og månens asimut, og lyktsektorene.
  - Det mannskapet leser, vises som sann retning med `trueDeg(r, p)`: COG, HDG, peiling til WPT, kurs i ruta, «Ny kurs» i loggen, navigasjonsloggen og kursen når redskap settes.
  - Vindretningen i teksten er sann, slik den alltid var.
- **Fisken:** støyfeltene (patcher, stimer, døgnvariasjon) og dybdemodellen regnes i nasjonale km. Feltene har de samme statistiske egenskapene, men ligger andre steder:
  - hyse i februar: snittet over havet 0,169 mot 0,178 (−5 %), og den beste prosenten 0,495 mot 0,557
  - snittet tar også med de smale trekantene i hjørnene av boksen, så det er 9 % flere sjøceller
  - `geartest` måler nå linefisket på de åtte beste hysestedene i stedet for det ene beste, fordi ett sted alene svinger fra 50 til 110 kg per balje
- **Krabbeområdet** var et belte fra 35 til 75 km sør for 69,72° N. Fra 04.10.2026 er det kongekrabbens utbredelse (`kingArea`, se «Kongekrabbe» under redskapene). **Fiskerifeltene** (`fieldCode`) og offshore-strøklengden utenfor kartet (`offMapFetch`) regner fortsatt i gamle km gjennom `LGI`.
- **Bestanden** er glissen: `S.stock` og `S.cstk` holder bare 2 km-rutene under 1, med `gridKey` i den nasjonale rammen (`stkGet`, `stkSet`, `stockFill`). `stockHour` går over disse rutene og naboene deres.
- **Lagringen v2:**
  - Nøkkelen er `kystfiske_v2`. Et spill i `kystfiske_proto_v1` (v1) leses én gang og flyttes over med `migrateV2`, og v1-lagringen blir stående.
  - `migrateV2` sender alle punkter `{x, y}` i lagringen gjennom `LG`. Det gjelder båt, plan, kladd, spor, merker, navigasjonslogg, redskap i sjøen, driftsplan og veiledningen.
  - Kursen til båtene dreies med rammen.
  - Bestandsrutenettene på 40 × 42 i den gamle rammen blir glisne nasjonale ruter. Der to gamle ruter havner i samme nye, brukes den laveste verdien.
  - Lagringen får `v:2` og `frame:'utm33'`. Oppstarten sjekker deretter, som før, at ingenting ligger på land.
  - `mig2test.py` lager et v1-spill av et v2-spill med `LGI` og leser det inn igjen. Alle posisjonene (23, i sju slags felt) havner innenfor 1 m, kursen og bestanden følger med, og v1-lagringen er urørt.
- **Testene:** `routes.json` er regnet om til den nasjonale rammen. Testene sender fortsatt gamle km gjennom `LG()` i siden. `KYST_SHIFT` er borte.

## 4.8 Kartrørledningen (kystplanen, fase K5, 02.10.2026)

Kartdataene lages i `tools/map/` (i git, uten dataene). Mellomlageret ligger i `tools/map/cache/` og resultatene i `tools/map/out/`, og ingen av dem er i git.

- **Kildene:**

  | Kilde | Hva | Status |
  |---|---|---|
  | Overture 2026-09-23.1 | land (OSM-kysten), arealdekke (skog), bygg, veier, kaier, landegrenser | åpen |
  | Terrarium | z13 (Kartverkets 10 m-terreng i Norge), z11 grovere | åpen |
  | Geonorge | dybde 50 m (`bathymetry50m`) og DTM10 | stengt fra miljøet |
  | Overpass | sjømerker med lyktsektorer, skjær | stengt |
  | Tidevannet (`api.sehavniva.no`) | | stengt |

  - Terrariums sjøbunn duger ikke som dybde. Ved z13 er sjøen 0, og de grove nivåene (z8–z9) har bare 0,3 i korrelasjon med Kartverkets dybde rundt Senja.
- **Filene:**
  - `ov.py`: filliste, indeks over radgruppene som berører Norge (`python3 tools/map/ov.py index`), og `features(type, boks, kolonner)` med HTTP-delhenting og mellomlager per radgruppe.
    - **Kartutgaven per kyst (VK1, 29.12.2026):** `kyster.json` sier hvilken Overture-utgave hver kyst bygges av, og `KYST_KYST=<kyst>` velger den (uten er det Norge). Overture sletter utgavene etter rundt to måneder, så en ny kyst har sitt eget uttrekk hos oss: `ovarkiv.py`, laget av `.github/workflows/overture.yml` når `overture.json` endres, som releasen `overture-<kjøring>`; bygget henter den selv og leser aldri Overture da. En boks utenfor uttrekket eller en utgave som er slettet, stopper bygget (før: et kart med bare sjø, uten feil). `KYST_OV=<utgave>` leser rett fra Overture. Prøven: `tools/verden/prov_arkiv.py` (like byte for byte), i workflowen.
    - **Norges utgave (2026-09-23.1) er slettet hos Overture.** `kart-31` er den som gjelder. Skal Norge bygges på nytt, må utgaven i `kyster.json` byttes; tre biter med 2026-12-16.0 flyttet kystlinja 0,00–0,03 m i snitt (`tools/verden/sammenlign.py`).
  - `frame.py`: den nasjonale rammen (pyproj EPSG:25833), den gamle Senja-rammen og regioner i hele 10 km-blokker.
  - `terrain.py`: Terrarium, samplet bilineært i lat/lon.
  - `legacy.py`: de gamle Senja-rastrene (dybde, eksponering), dekodet av `readSenja` i `tools/mappack.mjs`.
  - `pack.py`: kartpakkene (formatet i 4.6), `write` for en region, `write_tiles` for kystflisene, og `read_layer` for sjekker.
- **Senja** (`python3 tools/map/region.py senja`) skriver `src/data/map/`, som er i git (3,9 MB). `node build.mjs` kopierer den til `dist/map/`.
  - **Maske 25 m** fra Overture-land. Inne i det gamle kvadratet avviker den fra K4-masken i 0,43 % av cellene, og 97 % av dem ligger i kystlinja. Utenfor kvadratet ligger nå ekte data i stedet for strukket kant.
  - **Avstand til land** (100 m) er euklidsk.
  - **Terreng 25 m** fra Terrarium z13 (før z11). Det er over 0 på land og under 0 på sjøen etter masken.
  - **Skog 50 m** fra Overture (ESA WorldCover): 25 % av ruta mot 0,2 % før. Det gir rundt 20 % flere trær i 3D.
  - **Dybde og eksponering** kommer som før fra de gamle Senja-rastrene.
  - Bygget tar 30 s med varmt mellomlager.
- **Fyllingen av polygonene** (`fill` i `region.py`):
  - En celle er land når sentrum ligger inne. Fyllingen er partall/oddetall per polygon, så hull blir hull, og den er sjekket mot punkt-i-polygon.
  - PILs fylling tok med hver celle en kant rørte, så landet vokste opptil én celle. På 200 m-masken var det opptil 200 m, og i Gisundet stengte det testruta.
- **Terrenget i sjøen** er sjøbunnen fra dybdelaget. Terrarium har sjøen på 0 ved z13. Det ga −0,5 m overalt, som 3D tok for grunner og tegnet skum på (66 % mot 12 % i `sea3d`).
- **Den nye kysten i Gisundet:** OSM fra 2026 har et 40 m smalt landstykke ved 69,3075° N 17,984° Ø, der den gamle kysten hadde vann. Testrute 4 (`tests/routes.json`) har fått vendepunktet sitt flyttet 150 m vest.
- **Vannet foran kaiene** (`inHarbourPocket` i `01-world.js`):
  - Havneenhetens basseng og 50 m ut fra designerens kaifront (`QUAYS`, bare Finnsnes har ingen enhet) er vann, både i `isLand` og i terrenget i 3D.
  - **Finnsnes:** OSM-kysten fra 2026 ligger 30–45 m ute foran kaifronten designeren tegnet etter flyfoto 29.09.2026. Det kan være en ny utfylling eller en kai som ikke er på bildene. **Bør sjekkes på stedet eller mot nyere bilder.** Inntil videre gjelder designerens kai, og vannet foran den.
- **Hele kysten** (`national.py`, `coast.py`) går i trinn, som hver lagrer resultatet sitt:
  1. `national.py mask200`: land over hele rammen (1 450 × 1 720 km) på 200 m, også Sverige, Finland, Russland og Danmark, slik at strålene ser ut mot havet.
  2. `national.py tiles`: 50 km-flisene med norsk sjø innen 20 km fra land eller norsk land innen 3 km fra sjøen. Norges land og sjø kommer fra Overtures landegrenser.
  3. `national.py expo`: eksponeringen på 500 m. 48 stråler på 200 m-masken, og eksponeringen = 0,585 × middelet av åpen andel innen 10 km + 1,009 × andelen stråler som er åpne ut til 150 km. Modellen er tilpasset de gamle Senja-rastrene: korrelasjon 0,95 (testet på halvparten), og feilen er 0,125 på en skala fra 0 til 1.
  4. `coast.py`: lett utgave per flis med maske 25 m, avstand 100 m, terreng 25 m (z13 i blokkene innen 3 km fra sjøen, z11 ellers), skog, eksponering og dybde.
     - Dybden er Kartverkets inne i det gamle Senja-kvadratet. Ellers er den spillets egen dybdemodell, med støyen overført bit for bit, til Geonorge er åpen.
     - Pakkene havner i `out/national/lite/`, med kjerne per flis.
     - Spillet tar dem i bruk i K6–K8: lasteren må kunne laste kjernen per flis, og ha faste verdier for blokker uten pakke (innland og åpent hav).

## 4.8b Kartdataene for hele kysten i GitHub Actions og releaser (02.10.2026)

Jonas valgte 02.10.2026 å la GitHub bygge og lagre de nasjonale kartdataene. Git har bare koden og Senja-pakkene.

- **`.github/workflows/kart.yml`** kjører rørledningen på GitHubs maskiner, der nettet er åpent. Repoet er offentlig, så det er gratis.
  - **`national`:** Overtures indeks og de nasjonale trinnene (land på 200 m, kystflisene, eksponeringen, fjernhøydene).
  - **`tiles`:** flisene fordelt på `parts` deler (12) side om side, med `coast.py cache k n`.
  - **`pack`:** pakkene for alle flisene (`coast.py lite`) og releasen `kart-<kjøringsnummer>` med `kart-lite.tar.gz` og `manifest.json`.
- **Start:** en push som endrer `tools/map/kart.json`, på en hvilken som helst gren (endre `run` for å bygge på nytt), eller for hånd fra Actions-fanen når fila ligger på `main`.
- **`python3 tools/map/release.py [tag]`** henter den nyeste (eller den nevnte) releasen og pakker den ut i `tools/map/out/release/<tag>/lite`. Nedlastingen fra GitHub virker fra skymiljøet.
- **Første kjøring** (02.10.2026, 21 minutter): releasen `kart-1` med 168 fliser og 672 pakker, 217,7 MB. Det er flere filer enn én artifactversjon kan ha (511), så pakkene må slås sammen før den lette utgaven publiseres (K11).
- **Ikke ennå:** Bygget tar ikke pakkene fra releasen ennå. Det kommer med den lette artifacten og PWA-en i K11. Geonorge (dybde 50 m, DTM10) og Overpass kan nå kjøres i workflowen, men rørledningen bruker dem ikke ennå.

- **Ekte havbunn (03.10.2026):** `.github/workflows/dybde.yml` henter dybdemodellen «Dybdedata – terrengmodeller 50 meters grid» (Kartverket, CC BY 4.0) fra Geonorges WCS. Den brukes for hver kystflis (`tools/map/dybde.py`, `dybde.json`).
  - **Tjenesten:** `https://wms.geonorge.no/skwms1/wms.dtm2`, coverage `bathymetry50m`, EPSG:25833. Den skaleres til spillets 1 000 × 1 000 celler.
  - **Lagringen:** desimeter. 0 betyr at det ikke finnes data.
  - **Releasen:** `dybde-2`, alle 168 flisene, 86 MB.
  - **I rørledningen:** `coast.py` bruker dybden (`kartverket()`), og dybdemodellen der Kartverket ikke har data, blandet over 250 m i kanten. Inne i Senja-ruta står de gamle dataene, som er fra samme kilde (korrelasjon 1,0, medianavvik 0,1 m).
  - **Kartdataene:** `kart.yml` henter releasen som `kart.json` peker på (`depth`). `kart-3` ble 250 MB, over grensen for en artifact. Derfor rundes dybden i `kart-4` av grovere på dypt vann (`qdepth`: ½ m til 20 m, 1 m til 60 m, 2 m til 150 m og 5 m dypere).
  - **Høydereferansen** er ikke sjekket. Den er antatt å være den samme som i Senja-dataene, siden tallene stemmer.

## 4.9 Kjernen for hele kysten (kystplanen, fase K6, 02.10.2026)

- **Den nasjonale kjernen** ligger i `core`-pakken og lastes alltid. Den er 2,9 MB og lages av `national.py core_layers()`, som `region.py` legger ved:

  | Lag | Innhold |
  |---|---|
  | `land200` | land på 200 m over hele rammen (Norge med naboland, til 1 750 km sør), fra Overture |
  | `dc200` | avstanden til land på 200 m, i 100 m-steg til 25,5 km (u8) |
  | `expo` | eksponeringen på 500 m (4.8). Utenfor kystflisene er åpen sjø 255. Den erstatter de gamle Senja-rastrene, også på Senja: feltene utenfor ble litt mindre åpne (0,93/0,82/0,91 mot 0,95/0,90/1,00) og fjordfeltene litt mer (0,31–0,40 mot 0,23–0,28). |

  Lagene står i blokker på 50 km (`n` per lag i manifestet).
- **Detaljflisene** (`sim`) har nå `mask` (25 m), `dc` (100 m) og `depth` (50 m). `mapSimAt(p)` sier om flisen til p har detalj, og `mapViewAt(p)` det samme for terreng og skog.
- **Leserne:**
  - `isLand`, `coastDist` og `depthF` bruker detaljen der flisene har den, og pakken må da være lastet (barrieren). Ellers bruker de kjernen: land på 200 m og dybdemodellen (`depthModel`, med eksponering og `coastDistFar`).
  - `isLandFar` og `coastDistFar` leser bare kjernen. Det gjør det som ser langt:
    - strøklengdestrålene og -rutene (`fetchRay`, `fetchAt`, `fetchCell`)
    - den lokale flåtens drift
    - fisket på de kjente feltene
    - dybdemodellen
  - `isLandUI` er for skjermene: et trykk i kartet og ruteredigeringen. Den bruker detaljen hvis pakken er lastet. Ellers bruker den kjernen og ber om pakken.
- **Strøklengden:** strålene går på kjernen, stopper på 200 m-land, og får havets 600 km der de går ut av rammen. `offMapFetch` (Andøya, Kvaløya) er borte. Fra feltet nord for Husøy er strøklengden mot vest nå 530 km (før 257), fordi strålene ser havet utenfor Andøya.
- **Rammen:**
  - `MAPB` er hele rammen (0–1 450 × 0–1 720 km), og du kan seile overalt.
  - `HOME` er Senja-boksen. Den brukes til startutsnittet, målet for zoom i 2D (`MAP_W`, `MAP_H`) og de vide meshene i 3D (det fjerne terrenget og sjøtilstanden), til K8.
- **Utenfor detaljflisene:**
  - Sjøkartet tegner land fra kjernen og dybden fra modellen, med kysten fra `coast0` over (4.10).
  - 3D bruker fjernhøydene på 200 m fra K8 (4.11), og en flat stedfortreder fra kjernen til de er lastet.
- **Rettet etter regresjonen** (02.10.2026):
  - **Moloene** er land i 25 m-masken. De ligger i Overtures `base/infrastructure` (klasse `breakwater`, OSMs `man_made=breakwater`) og ikke i kystlinja. Fyllingen etter cellesentrum mistet dem som var smalere enn en celle, og ruta gikk rett gjennom moloen på Husøy. De fylles nå med en halv celle ekstra bredde (93 moloer i Senja-flisene).
  - **Strøklengden nær land:** 200 m-kjernen ser ikke moloene eller de smale sundene, og Husøy havn ligger i en 200 m-landcelle. Feltet tok da havet utenfor for havna (1,6 m sjø inne i havna i NNV 11 m/s). Innen `FETCH.near` (1 km) fra kjernens land går strålenes første `FETCH.fine` (1,5 km) på 25 m-masken (`fetchFine`, `fetchHere`), og kjernens stråler går videre derfra. Strålene går inn i kartruta ved siden av, så de brukes først når alt innen `FETCH.reach` (1,6 km) er lastet; til da står feltet inne (30.12.2026: bare stedets egen rute ble sjekket, og en båt satt ned ved rutekanten ga «dc block … is not loaded» i statusfeltet; `tests/unit/sjorute.test.mjs`).
    - Det gjelder bare der flisens detalj er lastet. Den er alltid lastet rundt båtene og redskapen (barrieren), som er der simuleringen spør etter sjøen, så simuleringen blir lik uansett hva annet som er lastet.
  - **Dybden utenfor det gamle Senja-kvadratet:** Senja-flisene går utenfor kvadratet, og der ble Kartverket-rasteret lest med kanten dratt bortover (lyseblå striper i kartet vest for Senja). Der brukes nå dybdemodellen, slik `coast.py` gjør for kystflisene.
  - `seatest` forventer den nye eksponeringssummen (19 452,4477, 2,0 % over den gamle). Endringen kom med den nasjonale eksponeringen i K6 og er tilsiktet.
- **Ikke ennå:**
  - Autoruta («Følg leia», nå Autonav) leste 100 m-avstanden over hele `dc`-laget. Det er løst med vinduet i K9 (4.12).
  - Detaljflisene for hele kysten (`out/national/lite`) er ikke i git, og bygget bruker dem ikke ennå.

## 4.9b Rammen for havflåten (H1b R1 i havsteget, 03.11.2026)

Jonas valgte V1 B 03.11.2026 (`docs/planer/havsteget-h1b-rammen.md`): rammen skal ta med alt havet havflåten fisker i.

- **`MAPB`** (`core/01-world.js`) er x −1 100 til 2 500 og y −1 250 til 1 720 km. Den tar med:
  - Øst-Grønland og Danmarkstredet
  - Island, Færøyane og Jan Mayen
  - hele Svalbard med Kvitøya
  - russisk sone til Novaja Semlja

  Origo er der det var, så lagringene og serverens posisjoner er uendret.
- **Lagene for det som ser langt** (`farL(kind, p)`):
  - **Inne i den gamle rammen** (0–1 450 × 0–1 750) gjelder kjernens `land200`, `dc200` og `expo`.
  - **Utenfor** gjelder de grove lagene over hele rammen: `land1k` (land på 1 km), `dc1k` (avstand til land på 1 km, u8 i steg på 0,5 km, høyst 127,5 km) og `expo2k` (eksponering på 2 km). De lages i R2 og ligger i kjernen, så de er alltid lastet.
  - Hvilket lag som leses, følger av p alene, så simuleringen er lik uansett hva som er lastet (4.6).
  - Leserne: `isLandFar`, `coastDistFar`, `expoFar` (`exposure`, `swellFactor`, ankringen, 3D-terrengets eksponering), `landFracM` (3D-bakken utenfor flisene) og `dcCellFar` (ruteplanleggerens grove celler).
- **Uten data** (før R2, eller i et hjørne ingen lag dekker):
  - land for båtene (`isLandFar`)
  - åpent hav for strøklengdestrålene (`fetchRay` legger til `FETCH.open`)
  - sjø i 3D
  - «utenfor kartet» på skjermene (`inFrame`: sjøkartet, miniplotteren og den lille plotteren)

  Det er slik utenfor rammen var før, så spillet er likt til de grove lagene kommer.
- **Skalafaktoren** (`gridScale(p)`, k per km-rute, med siste rute ved hånden fordi manøvreringsmodellen spør hvert steg):
  - **Hvorfor:** spillet regner i rutenett-km. På kysten er k 0,9996–1,0042, men ved Island 1,036 og i Petsjorahavet 1,023, så avstand og fart må regnes om.
  - **Det som beveger seg,** går sann fart × k i rutenettet:
    - seilasen (`sail`)
    - rorstyringen (`helmPose`)
    - manøvreringsmodellen (`dynMove`, der modellens meter er sanne)
    - havflåten (`havV`: snittet av k hjemme og på feltet, ett tall per tur fordi turen er en funksjon av klokka)
    - driften uten motor
  - **Det som vises,** er sann avstand, `kmTrue(a, b)` = rutenettets avstand / k i midten:
    - nm i plotteren, ruta og navigasjonen
    - AIS-farten
    - nm-telleren i tatoveringene
    - tidene i driftsplanen (`roughH`, `plan2LegH`, `legMin`) og turoppdragene (`turNm`)
  - **På kysten** endres tidene med 0,03 % på Senja og høyst 0,4 % ved Grense Jakobselv.
  - **Ikke regnet om:**
    - Små radier på under 2 nm (fangstmerkene og turoppdragenes ringer) står i rutenett-km. Der er feilen høyst 4 % av en radius, ved Island. Ekkoloddets og sonarens rekkevidde (`12-heat.js`) er regnet om.
    - NPC-kystflåten, ferjene og hurtigbåtene, som bare går der k er 0,9996–1,0042.
- **Projeksjonen** er sjekket mot PROJ ut til 43° fra midtmeridianen: 17 punkter i havfeltene i `tests/proj_ref.json` (`tools/map/projref.py`), innen 0,006 mm, γ innen 1e-9° og k innen 1e-10. `kmTrue` er innen 0,05 % av Vincenty på ellipsoiden i Danmarkstredet, Petsjorahavet og på Senja (`tests/unit/rammen.test.mjs`).
- **Ikke ennå:**
  - R2: de grove lagene, `deep` og `coast0` over hele rammen
  - R3: Svalbard og Jan Mayen i detalj
  - R4: sonene
  - R5: hav og is
  - R6: havflåten på de nye feltene
  - R7: Longyearbyen
  - R8: stikkprøvene

## 4.9c Kjernen for den nye rammen (H1b R2 i havsteget, 03.–04.11.2026)

Jonas: «kjør på» for hele H1b (03.11.2026). R2 gir rammen fra R1 data, slik at havet utenfor kysten er sjø og landet er land.

- **Rammene står ett sted:** `tools/map/frame.py` har tre:
  - `FRAME` er spillets ramme (`MAPB`), x −1 100 til 2 500 og y −1 250 til 1 720 km.
  - `OLD` er kystens ramme (0–1 450 × 0–1 720, lagene til 1 750), som kjernens fine lag og kystflisene beholder. Cellenumrene til 100 m-laget er bakt inn i rutedataene (`DC`), så den flyttes ikke.
  - `WIDE` er `FRAME` rundet ut til hele 100 km-blokker (y −1 300 til 1 800), som de grove lagene dekker.
  - `national.py`, `pack.py`, `chart.py`, `deep.py` og `k1/national.py` leser dem. `tools/rules/regler.py` og `tools/npc/havflaate.py` følger i R4 og R6.
- **Kjernen** (`src/data/map`, lastes alltid, 4,70 MB):

  | Lag | Celle | Blokk | Innhold |
  |---|---|---|---|
  | `land200`, `dc200`, `expo` | 200 m, 200 m, 500 m | 50 km | som før, over den gamle rammen. Verdiene er de samme, men `dc200` og `expo` er kodet `u8p` (under). |
  | `land1k` | 1 km | 100 km | land når de fleste av de 25 cellene på 200 m er land |
  | `dc1k` | 1 km | 100 km | avstanden til `land1k` i steg på 0,5 km, høyst 127,5 km (`u8p`) |
  | `expo2k` | 2 km | 100 km | åpenheten: de 48 strålene til `expo()` på 1 km-landet, til 150 km (`u8p`) |
  | `deep` | 1 km | 100 km | havbunnen fra GEBCO 2025 og Kartverkets 50 m, i 10 m-steg til 2 550 m (`u8p`, `x10`) |
  | `names0` | | | som før |

  - Utenfor den gamle rammen står det ingen reservetrær i 3D (`addTrees`), unntatt i taigaen i Russland sør for 67,5° N. Den gamle regelen satte trær på Bjørnøya.
  - De grove lagene har ingen blokker som ligger 100 km eller mer inne i den gamle rammen, fordi `farL` leser de fine lagene der. `deep` dekker alt.
  - **`u8p`** (`pack.py med8`, `01b-mapdata.js med8`) er u8 gjennom den samme medianprediktoren som i16-lagene, med resten modulo 256 i én byte. Det er tapsfritt. `ramme.py inject` tar SHA-256 av de gamle bytene, og `tests/unit/kjernen.test.mjs` dekoder med spillets egen `med8` og sammenligner.
  - **`coast0`** (sjøkartets kyst for hele rammen, 0,58 MB, før 0,30) ligger i en egen pakke `chart0`. Den lastes fire sekunder etter starten, eller når sjøkartet trenger den. Før den er inne, tegner kartet kjernens land og flisene, og så tegnes det på nytt (`chartPath0`).
- **Utenfor den gamle rammen,** i `far`-pakkene (lastes etter behov for 3D og skjermene, aldri for simuleringen), for de 724 flisene med land nær sjøen:
  - `far`: fjernhøydene (Terrarium z9 tilpasset landet, opptil 3 700 m for Grønlandsisen)
  - `land200x`: landet på 200 m

  `landFracM` (3D-bakken) leser `land200x` der blokkene til alle fire cellene er inne, ellers `land1k`. Det gjelder Svalbard, Jan Mayen, Island, Færøyane, Shetland og Nord-Skottland, Øst-Grønland, Kola, Kanin og Novaja Semlja.
- **Vindsjøens strekning (`fetchRay`, `core/03b-sea.js`) går nå over hele rammen** på de grove lagene (`land1k`, `dc1k`) til taket `FETCH.open` (600 km) eller til land. Før la den 600 km åpent hav til der strålen gikk ut av den gamle rammen, så strekningen mot nord og vest kunne bli opptil rundt 1 200 km. Ved Husøy fra nord er den nå 454 km mot 668 km før (to av de sju strålene stopper på øyene mot nordøst, som før; de fem andre stopper ved taket i stedet for å få 600 km lagt til ved kanten). Fra sør er den uendret (7,2 km). I kuling er bølgehøyden uansett begrenset av taket (`WV.cap`). `sea3d` venter nå på at bølgekartet er regnet ut for den nye vindretningen før le-bildet tas, i stedet for å vente fast 5 sekunder (04.11.2026).
- **Rørledningen** (`kart.yml`, jobben `ramme` side om side med flisene):
  1. `ov.py wide`: en egen Overture-indeks for den vide rammen, så kystens indeks og det den henter, er som før.
  2. `national.py wide`: landet på 200 m over `WIDE`. Inne i den gamle rammen er det `land200` slik den er.
  3. `national.py coarse`, `national.py farx`.
  4. `ramme.py build`: `out/national/ramme/` med `core.npz`, `coast0.bin`, far-pakkene og et manifest.

  Releasen får `kart-ramme.tar.gz` ved siden av `kart-game.tar.gz`.
  - **Lokalt:** `python3 tools/map/ramme.py inject [tag|mappe]` skriver kjernen og `chart0` i `src/data/map`. `game.py` tar far-pakkene fra releasens `ramme/`, og far-lagene dekker da hele `WIDE`.
  - **Determinismen:** `land200` laget på nytt lokalt er lik den i kjernen i alle 62 millioner celler.
- **GEBCO 2025** (15″, GEBCO Compilation Group, fri bruk med kilden oppgitt, doi:10.5285/37c52e96-24ea-67ce-e063-7086abc05f29) er stengt fra skymiljøet. Derfor:
  - `.github/workflows/gebco.yml` (`tools/map/gebco.json`) henter den og lager releasen `gebco-N` med 1 km-cellene, et middel over 3 × 3 punkter i hver celle. `kart.json`s `gebco` peker på den (`gebco-3`).
  - `deep.py` finner lenkene selv fra GEBCOs sider og Source Cooperatives katalog. `gebco-3` kom fra den skyoptimaliserte kopien på Source Cooperative (`data.source.coop/cboettig/high-seas/gebco-2025-cog.tif`), lest vindu for vindu. GEBCOs egne nedlastinger ligger nå hos CEDA (`data.ceda.ac.uk/bodc/gebco/global/gebco_2025/`).
  - Kartverkets 50 m-modell (`dybde-2`) gjelder i 1 km-cellene der den dekker minst halvparten.
  - Uten `gebco`-releasen tar `deep.py` Terrarium z8 og sier fra.
- **Releasen og utrullingen:**
  - `release.py` tar den releasen `tools/map/kart-release.json` peker på, ellers den nyeste. Den står ikke i `kart.json`, fordi hver endring der starter `kart.yml`. `deploy.yml` og `pwa.yml` følger fila.
  - `kart-game.tar.gz` har samme format og samme lag som før (flislagene har den gamle utstrekningen), så en gren som ikke kjenner `ramme/`, tar releasen som før.
- **Målt:**
  - Kjernen er 4,70 MB mot 3,62 MB før R2. Målet var 3,5 MB (planen sa 2,9 i dag, men `deep` og `coast0` var kommet til). Det er ikke nådd.

    | Lag | Størrelse |
    |---|---|
    | `deep` | 1,52 MB |
    | `dc200` | 1,62 MB (2,11 før `u8p`) |
    | `dc1k` | 0,43 MB |
    | `land200` | 0,36 MB |
    | `expo` | 0,38 MB |
    | `expo2k` | 0,14 MB |
    | `land1k` | 0,07 MB |
    | hodet | 0,13 MB |

  - **Det som ble prøvd:**
    - prediktor og blokkstørrelse: −0,5 MB
    - grovere dybdetrinn under 600–1 000 m: bare 5–10 %, fordi det meste ligger på bankene
    - `coast0` ut av kjernen: −0,3 MB
  - **Det som gjenstår,** står i backloggen.
  - **Første oppstart** (frisk profil, 20 Mbit/s og 40 ms, CPU strupet 4×, tida til `SIMREADY`, fire kjøringer hver), med bygget før R2 (a135b4f og `kart-28`) mot R2 (`kart-29`):

    | | Tid | Kartet | Alt |
    |---|---|---|---|
    | Før R2 | 37,2–38,1 s, snitt 37,7 | 5,74 MB | 79,1 MB |
    | Med R2 | 37,6–38,7 s, snitt 38,2 | 6,88 MB | 80,3 MB |

    Det er 0,5 s og 1,5 % mer. Modellene (65 MB) tar det meste av oppstarten, og `chart0` kommer etter. Ikke målt på selve nettbrettet.
  - **Actions** (`kart-29`, 04.11.2026): 32 minutter i alt. Jobben `ramme` tok 11,8 minutter (682 s for trinnene), men gikk side om side med flisene (opptil 14 minutter), så kjøringen ble ikke lengre. `gebco.yml` tok rundt 10 minutter.
  - **`kart-29` mot `kart-28`:** lagene i manifestet er like, og 664 av 672 pakker er byte-like. I 8 sim- og view-pakker avviker 2–9 celler i dybden og høyden, høyst 4 m (den ubestemtheten er i flisrørledningen fra før, `coast.py` er ikke endret). Utrullingsgrenens egen `game.py`, bygg og `boottest` går med `kart-29` (4 OK).
  - Far-pakkene er 13 MB for 724 fliser. Hele kysten i bygget er 337,6 MB (321,8 før).
- **Ikke ennå:**
  - Svalbard og Jan Mayen i detalj (R3, 4.9d)
  - sonene (R4)
  - isen og været (R5)
  - havflåten på de nye feltene og navigasjonen over åpent hav (R6)
  - Longyearbyen (R7)

## 4.9d Svalbard og Jan Mayen i detalj (H1b R3 i havsteget, 04.11.2026)

Jonas valgte V2 B 03.11.2026: hele Svalbard i detalj, sammen med Jan Mayen, Bjørnøya og Hopen. Rullet ut 04.11.2026 (Jonas: «Rull ut nå», d75e7b4). Øyene har nå de samme flisene som kysten (`sim`, `view`, `chart`, `vec`), laget av den samme `coast.py`.

- **Flisene** (`national.py xtiles`, `tools/map/xtiles.json`): 98 fliser, 92 for Svalbard med Bjørnøya og Hopen og 6 for Jan Mayen (anslaget var 60–70). Regelen er den samme som for kysten: øyas land innen 3 km fra sjøen, eller sjø innen 20 km fra øyas land. Øyas land er landet innenfor en lengde- og breddeboks per øygruppe (`XAREAS`), så Kvitøya er med og den russiske Victoriaøya ikke.
  - **Landet på 200 m** for øyene ligger i et vindu per øygruppe, flisene pluss 170 km (`xland200.npz`), så strålene for eksponeringen (150 km) og avstandens polstring (20 km) ser alt de trenger. Eksponeringen på 500 m regnes på samme måte som for kysten (`xexpo`).
  - **Overture:** kystens indeks stopper ved 71,5° N. Øyene har sin egen indeks (`ov.py polar`, `POLAR`) med alle typene. `features()` tar den selv når boksens midtpunkt ligger utenfor den gamle rammen (x eller y under 0), så kystens fliser og de nasjonale trinnene leser det samme som før.
  - **Arealdekket** (`cover`) gjelder hele øyas land (Svalbard er norsk), ikke bare `norway200`.
- **Bakken** kommer fra Copernicus DEM GLO-30 (`terrain.sample_cop`, 30 m fra TanDEM-X, åpen på AWS i `s3://copernicus-dem-30m`, fri bruk, også kommersiell, med kilden oppgitt: «© DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA»). Terrarium har ingen fin kilde nord for fastlandet: z11 og z13 ga det samme ved Longyearbyen, og sjørutene langs fjæra var 7,6 m høye i medianen (90-persentilen 27 m). Fjæra sto derfor som en vegg i 3D. Med GLO-30 er sjøen 0 m. Fjernhøydene (`far`) for øyene tar også GLO-30, et middel av 4 × 4 punkter per 200 m-rute (`national.far_cop`), ellers lå det grove fjernterrenget som en vegg over de nye høydene. GLO-30 er en overflatemodell, så takene og breenes overflate er med.
- **Dybden:** Kartverkets 50 m-modell dekker Svalbard og Jan Mayen også. `dybde.yml` hentet øyenes fliser (`dybde.json` `only: islands`) til releasen `dybde-7`, og 77 av 98 fliser har data. Der den mangler, tar flisa GEBCO 2025 (`gebco_blend`): modellen innen rundt en kilometer fra land, der 1 km-middelet har landet i seg, og GEBCO lenger ut. `kart.json` lister nå flere releaser for `depth` og `s2` (kystens og øyenes).
- **Satellittfargen:** Sentinel-2 finnes så langt nord. `s2.yml` tok øyenes fliser (`s2.json` `tiles: islands`) til `s2-12`: i snitt 88 % av hver flis er sett uten snø (minst 28 %), og 9,8 % får fargen fra snøen. En rute som ingen scene ser uten snø, men tre eller flere ser som snø (SCL 11), tar snøens median (`SNOWN`), så breene blir hvite og ikke uten farge. På Svalbard har en MGRS-rute hundrevis av scener hver sommer fra de overlappende banene, så oppslagene går nå side om side (270 s per flis mot over en time), og øyenes fliser fordeles i sammenhengende rekker, så naboene deler rutene.
- **Trærne:** ingen. Uten fil fra `trees.yml` er `trees`-laget 0, og arealdekket har ingen skog, så det står ingen trær og ingen reservekjegler. `trees.yml` er ikke kjørt for øyene.
- **I 3D** (`view3d/04-vec-packs.js recolor`): nord for 71,5° N kommer breene ned mot sjøen og det bare berget begynner lavere (`fA`: breene fra 2–12 m ved 74,5° N mot 120–220 m på fastlandet, berget fra 100–200 m mot 280–420 m). Fastlandet er som før.
- **Bygg, kaier og sjømerker:** `vec`-pakkene får byggene, veiene og kaiene fra Overture som langs kysten (Longyearbyen-flisa: 1 249 bygg, 523 veier, 143 kaifronter). Geofabriks Norge-uttrekk har Svalbard og Jan Mayen med, så sjømerkene kom alt i `sjomerker-6` (175 lykter og 513 merker innen 30 km av Longyearbyen). `sjomerker.py` henter øyene fra Overpass hvis uttrekket en gang mangler dem, og `sjomerker.yml` ga `sjomerker-7` med det. `fyr.py` tar fortsatt ikke med fyrene nord for rammen (turoppdragene); det er ikke endret.
- **Flislagene** (`pack.write_tiles`) går nå fra flisene lengst nord og vest: `mask` fra celle (−4 000, −30 000). Den gamle rammens celler har de samme numrene, fordi de telles fra origo. `dcCell`, som tallene i rutedataene var regnet for, brukes ikke lenger.
- **Lengdegraden vest for Greenwich** (Jan Mayen, Island) ble vist som Ø/E. Nå V/W i GPS-en, posisjonen, dagboka og 3D-instrumentet.
- **Vakten mot gjentatte releaser** (BACKLOG 10.7): `tools/ci/seen.py` legger hashen av filene som starter en workflow inn i releasens notater som `[src …]`. En push med en fil det alt er laget en release fra (en sammenslåing i arbeidsgrenen), stopper ved første jobb. Gjelder `kart.yml`, `gebco.yml`, `s2.yml`, `dybde.yml` og `sjomerker.yml`. En kjøring for hånd går alltid.
- **Releasen `kart-31`** (04.11.2026, `kart.json` run 17), pinnet i `kart-release.json`:
  - `kart-game.tar.gz` er 500 MB mot 386 MB i `kart-29` (+30 %, som anslått), med 1 064 pakker mot 672 (98 fliser × 4). `kart-ramme.tar.gz` er 16,7 MB.
  - Bygget med hele kysten: 266 fliser, `dist/map` 455 MB og hele `dist` 507 MB; med vec-pakkene (appen) 535 MB kart og 583 MB i alt. Pages tar 1 GB.
  - Kjernen er 4,70 MB som før (`deep` +0,9 kB fra Kartverkets 50 m ved Svalbard).
  - **Actions:** 45 minutter i alt mot 32 for `kart-29`. `national` 8,5 minutter, flisjobbene rundt 16 minutter, `ramme` 13,4 minutter side om side, og `pack` 19,4 minutter. Satellittfargen for øyene (`s2.yml`) tok rundt 20 minutter og dybden (`dybde.yml`) noen få.
- **Lavteppet** (`aCov`, det lyse teppet fastlandets vidde får på høy kvalitet) dempes nord for 71,5° N der satellittfargen finnes, ellers så flatene ved Longyearbyen rimfrosne ut. Mindre av skyggerens grå berg ble prøvd og gjorde fjellene hvitere, så det står som før. Satellittens farge for grusen der er lys (rundt 11 % refleksjon, dobbelt så lyst som skogen på fastlandet), så bakken er lysere enn langs kysten.
- **Testen** er `tests/svalbardtest.py` (3D, trenger hele kysten og `dist-vec`): ved Longyearbyen, Bjørnøya og Jan Mayen kommer flisas pakker, land er land og sjø er sjø, dybden er fra dataene, Longyearbyen har byggene og kaiene i 3D, bakken er ikke grønn, og bildene tas i begge formater. `teleport3d` har fått Longyearbyen og Jan Mayen.

## 4.9e En annen kyst enn Norge: Skottland (VK5 del a, steg 346, 31.12.2026)

Kartverktøyene velger kyst med `KYST_KYST` (en nøkkel i `tools/map/kyster.json`; uten den er alt Norge, som før). Planen er `docs/planer/verden.md`. Spillet leser ingen av bitene ennå.

- **Bitene** står i `fliser` for kysten i `kyster.json`. Skottland har 96, alle med negativ x, altså utenfor den gamle rammen. De går derfor samme vei som Svalbard og Jan Mayen (`xarea`, `xland`, `xexpo` i `national.py`), og en bit som ikke står i lista, stopper byggingen. Alt en kyst bygger, ligger i egne mapper: `out/national-<kyst>/` og `out/depth-<kyst>/`.
- **Landet** er kystens eget, og arealdekket (`cover_tile`) gjelder hele landet der. Bakken er Copernicus GLO-30, med laserhøyder der de finnes (steg 348, under).
- **En øygruppe er ikke land** (`uten_grupper` i `ov.py`). Overture har øygrupper som egne flater ved siden av øyene og kystlinja, og noen av dem er tegnet med sundene fylt. Shetland dekket 185 km² sjø med Yell Sound, Ytre Hebridene 157. Uten gruppene stemmer landet med kystlinja på alle 96 bitene (1,6 km² skiller, og det er holmer kystlinja ikke har). Navnet på gruppen er med som før.
  - **Det samme var feil i Norge** på to steder, Sjernarøyane og Fisterøyene i Ryfylke, og er rettet i steg 347 (4.9f). Målingen fra 31.12.2026 sa fem steder; Kong Karls Land, Sjuøyane og Bispøyan var en målefeil.
- **Navnene** (`pname` i `chart.py`) tar språkene i `navn` for kysten først, så stedets eget navn. Skottland har engelsk først. På Shetland endrer det bare tre navn; på Ytre Hebridene har 183 av 240 steder en engelsk form, og det er den landingslista og sjøkartene bruker (steg 348).
- **Den norske flåten** (`npc.py`) er ikke med på en annen kyst (`npc_tile` gir en tom liste).

### Dybden der britene har målt, og der de ikke har (`tools/map/ukflis.py`)

Bitene har samme form som Kartverkets (`dybde.py`), så `coast.py` leser dem uendret. Sjømålingene og EMODnet teller begge fra laveste tidevann, så ingenting er flyttet.

1. **`malt`** legger hver sjømåling på rutene på 50 m. En rute får den nyeste målingen som har loddet den godt (minst fem lodd på fire ruter på 10 m); eldre og tynnere målinger fyller bare hull.
2. **`kilder`** henter landet, høydene, EMODnets modell og hva den er bygget på i hver rute: en måling, GEBCO, bare landhøyder eller ingenting.
3. **`prover`** holder en firedel av målingene utenfor om gangen og skriver ned det som er kjent rundt dem: avstanden til land og til nærmeste måling, bunnprofilen langs samme strand, bredden på vågen, høyden på landet, EMODnets tall, og dybden når man følger vannet rundt landtungene til nærmeste kjente bunn (`sjovei`).
4. **`flis`** lærer av det hva sjøen pleier å være på et slikt sted (`laer`, beslutningstrær), og fyller hullene innen 3 km fra land. Lenger ut brukes EMODnet. Målingene står urørt. Et skjær som er for lite til å bli land på rutene, blir en grunne på en halv meter der det ligger (`skjaer`).
5. **`port`** måler det spillerne får: hvor feil bitene er der ingen har målt. Tallet for hele sjøen er med, men det sier lite, fordi de målte rutene dominerer: med en grov feil lagt inn (`--feil`) gikk det nesten ikke opp, mens feilen i hullene ble nesten fem ganger så stor. Derfor avslutter `port` med kode 0 bare når både hullene og hele sjøen holder kravet; kravet er 3 m i hullene, og 3,1 m for de tolv bitene i Shetland, som måler 3,07, og de ti på Orknøyene, som måler 3,01 (`SHETLAND`, `ORKNOYENE` og `grense`; Jonas 02.01.2027: «godtar 3,1 m» og «Ja på alt»).

**Samme kode gir samme kart** (steg 348, 02.01.2027). Læringen gjør meter av en siste desimal, så alt den får, må være likt fra maskin til maskin: prøvene samles i bitenes rekkefølge og ikke etter hvem som ble ferdig først, EMODnets dybde rundes til 1/64 m der den slås opp, og hvert kjennetegn rundes til tolv biter (`grovt`). Logaritmer, eksponenter og omregning av koordinater får siste desimal fra prosessoren og C-biblioteket, så en ny utregning som skal inn i læringen, må gjennom den samme rundingen; `prove` regner kjennetegnene ut på flere måter og er rød når de skiller. Vist med kjøring 6 av jobben mot samme kode på en annen maskin: 0 av 108 millioner ruter ulike. `kilder`, `prover` og `flis` skriver et fingeravtrykk (`fingerprint`) i loggen, så to bygg kan sammenlignes uten å hentes. Bare dybden er gjort lik; satellittfargen kan skille ett hakk i en enkelt rute når kartet bygges på nytt. Høydefilene (`terrain.py`, `hent`) hentes av flere prosesser samtidig. Før skrev de til samme midlertidige fil, og i kjøring 6 så én av dem den tom og tok de grovere høydene for 46 596 ruter inne i landet, uten å si fra. Nå har hver sin fil, og bare «finnes ikke» (404) fra kilden betyr at det ikke er land der; alt annet stopper jobben. Alle 89 oversiktsbitene fra kjøring 7 er regnet ut på nytt og er like.

**Shetland, målt 31.12.2026** (sjøen innen 1 km fra land, 422 266 ruter; kravet i porten er 3 m og 5 %):

| Der ingen har målt (33 %) | Vanlig feil | 90 % innen | Grunner under 10 m vist dypere enn 20 m |
|---|---:|---:|---:|
| **Bitene** | **3,1 m** | 10,9 m | 3,6 % |
| Samme, med en læring som aldri har sett Shetland (`--fremmed`) | 3,1 m | 11,1 m | 3,6 % |
| EMODnet alene | 5,7 m | 21,2 m | 1,3 % |
| Med en feil lagt inn (gjetningen flyttet en km) | 14,3 m | 35,7 m | 24 % |

De to tredelene som er målt (67 %), skiller 0,2 m mellom to målinger av samme sted. Vannveien ga mest (3,2 til 3,1 m, og færre grove feil). Innstillingene i læringen er valgt på resten av Skottland, så Shetland er prøven og ikke fasiten. **3,1 m er litt over planens krav på 3 m, og Jonas godtok det for Shetland 02.01.2027.** De andre kystene har fortsatt 3 m, unntatt Orknøyene (under).

**Tellingen mot kilden** (lest med egne lesere): 22 665 av 22 977 bygninger, og de 312 som mangler, ligger over 2 km fra sjøen (samme regel som i Norge); 189 av 190 brygger (den siste er bare et punkt), alle 18 moloer, 4 fosser, 1 341 av 1 357 vann og 2 812 av 2 817 bekker (14 vann er under 400 m² når de er forenklet, 2 ligger mest på sjøen, og 5 bekker er under 20 m), alle 1 252 navn med riktig skrivemåte. Alle 239 navngitte sund og våger er sjø med dybde, og alle 250 steder er land.

### Resten av Skottland (steg 348, 02.01.2027)

**Porten for dybden, område for område** (`ukflis.py port`; der ingen har målt, innen 1 km fra land; grensen er 3 m og 5 %):

| Område | Målt | Vanlig feil | 90 % innen | Grunner under 10 m vist dypere enn 20 m | EMODnet alene | Holder |
|---|---:|---:|---:|---:|---:|---|
| Shetland (12 biter) | 67 % | 3,07 m | 10,9 m | 3,5 % | 5,7 m | 3,1 m godtatt av Jonas |
| Orknøyene (10) | 47 % | 3,01 m | 10,6 m | 0,6 % | 5,1 m | 3,1 m godtatt av Jonas |
| Østkysten (23) | 42 % | 1,67 m | 6,3 m | 0,1 % | 3,3 m | Ja |
| Nordvest (11) | 50 % | 5,27 m | 19,0 m | 2,3 % | 11,5 m | Nei |
| Skye og Mull (8) | 66 % | 6,04 m | 29,7 m | 8,5 % | 8,5 m | Nei |
| Sørvest (17) | 55 % | 2,17 m | 8,6 m | 0,6 % | 3,4 m | Ja |
| Ytre Hebridene (15) | 52 % | 2,76 m | 12,3 m | 1,1 % | 5,6 m | Ja |

Tallene er målt med samme dybde som kjøring 6 av jobben bygde. De har flyttet seg 1–6 cm når en rute eller to i læringen var ulik, så en centimeter over eller under grensen sier lite. Nordvest, Skye og Mull er dype fjorder, og der er feilen størst i meter. De to åpnes senere enn resten av Skottland (Jonas 02.01.2027: «Ja på alt»), når dybden der er god nok. Bitene: nordvest (-10,25) (-9,25) (-11,26) (-10,26) (-9,26) (-11,27) (-10,27) (-9,27) (-11,28) (-10,28) (-9,28), og Skye og Mull (-11,29) (-10,29) (-9,29) (-11,30) (-10,30) (-9,30) (-11,31) (-10,31).

**Høydene fra laser** (`tools/map/laser.py`). Den skotske staten har målt deler av kysten med laser fra fly, og de flatene legges over Copernicus GLO-30 innen 3 km fra sjøen; forskjellen jevnes ut over de siste 250 m. Klippene blir da 22–55 m på 25 m der GLO-30 har 16–22. Ellers er de to ca. 1 m fra hverandre. Dekningen er 79 % av landet nær sjøen på Orknøyene, 68 % på østkysten, 40 % i sørvest, rundt 30 % i nordvest og på Ytre Hebridene, 7 % på Skye og Mull og ingenting på Shetland. Mappene står i `laser` for kysten i `kyster.json`. Fase 2 og 3 er ikke brukt, fordi lisensteksten deres sier at firmaet som fløy, har den kommersielle retten (`docs/planer/verden/lisenser.md`).

- **Det britiske rutenettet må regnes om via lengde og bredde.** Rett fra EPSG:27700 til UTM 33 utelater PROJ skiftet mellom de to målesystemene, og alt havner 64–116 m feil. `laser.py prove` holder omregningen mot tre punkter kartverket der har publisert (innen 6 m). `ukflis.celler` nekter en sjømåling i et eldre målesystem som ikke kommer ut på riktig sted; av 1 382 målinger er én i det britiske rutenettet (Arinagour på Coll), med omregningen i fila, og den treffer på 3 m.

**Jobben** er `.github/workflows/kystkart.yml`, startet av `tools/map/kystkart.json`. Den maler sjømålingene, lærer dybden, lager satellittfargen, trærne og alle bitene side om side, og pakker dem. `kysttell.py` teller så hver bit mot kilden med egne lesere, fra de ferdige pakkene som skal ut (fra kjøring 7; før ble bitene telt før de var pakket, og sjømerkene i sin egen utgivelse, så et kart uten merker ville holdt: funnet av Codex 02.01.2027). Det som telles, er bygg, brygger, moloer, kaier, veier, broer, vann, elver, fosser, navn, sjømerker, dybde, farge, trær og laser, og hvert lag i pakken må være likt bitens. Mangler en bit noe, blir det ingen utgivelse. På en vanlig gren blir kartet et vedlegg til kjøringen; på arbeidsgrenen blir det utgivelsen `kart-<kyst>-<n>`.

- **Telt 02.01.2027:** alle 96 bitene holder mot kilden: 959 571 bygg, 3 000 brygger, 481 moloer, 139 kaier, 153 800 km vei, 34 177 vann (én færre enn kilden, på grensen av 400 m²), 126 764 elver og bekker, 807 fosser, 23 164 navn og 1 476 sjømerker. All sjø har dybde.
- **Broene** kan ikke telles i km: to kjørebaner side om side blir én bro, og en bro under 15 m er vanlig vei. Derfor prøves det at hver bro i kilden har en bro eller en vei innen 12 m. Ingen mangler.

**Oversikten** (`tools/map/kystramme.py`) er det spillet viser og seiler etter der ingen bit er lastet: land og avstand til land på 1 km, åpenheten, havdypet, kystlinja på 300 m og de fjerne høydene. Den norske ligger i `src/data/map`, som alle spillere henter, og er urørt. Skottlands ligger i kystens egen utgivelse, i `ramme/` ved siden av `game/`, og legges inn når kysten åpnes.

- `lag` tar de 34 rutene på 100 km som bitene ligger i. Tre av dem er sør for y 1 800, og det er slik rammen forlenges: et sted uten rute er utenfor kartet (`inFrame`). Først regnes dagens oversikt ut av dagens land og holdes mot spillets egne ruter; skiller de, stopper det.
- De to øygruppene er borte: 385 km² som var land, er sjø, og ingen sjø er blitt land. `maal` holder oversikten mot bitenes eget land på 25 m: 0 km² feil i de 96 bitene, mot 193 km² i dagens.
- `merker` legger sjømerkene (utgivelsen `sjomerker-<kyst>-<n>`) inn i bitenes egne kartpakker, der spillet leser dem, så de følger kartet. Jobben gjør det før den teller.
- `med` legger en kyst inn i en mappe med kartpakker (bitene med sjømerkene, og oversikten). Slik lages prøvebyggene, og slik skal den åpnes.
- **Igjen til åpningen:** `MAPB` i `core/01-world.js` slutter på y 1 720, så stedene sør for det (Campbeltown, Solway, Eyemouth) er utenfor kartet til den flyttes. Og `isLandFar` har bare 1 km utenfor den gamle rammen, mot 200 m i Norge, så «her kan du ikke fiske»-laget får grove, firkantede kanter i Skottland (`docs/planer/start/351.md`).

**Været** (`tools/climate/fetch.py --kyst skottland`, `tools/climate/kyst-skottland.json`): 18 punkter langs kysten fra ERA5 og OISST. Prøvd på ti steder mellom dem er den vanlige feilen 0,13 °C i lufta, 0,14 °C i sjøen, 2,5 % i vinden og 7,6 % i nedbøren (verst i Irskesjøen i desember, 25 %). Den sterkeste vinden er ganget med 0,945, midten av gammelt mot nytt i de 19 norske kystpunktene, for spillets vind er målt ut fra dem. Punktene ligger i en egen fil, for blant de norske ville de endret været i Nordsjøen.

**Åpnet i spillet** (prøvebygg med `KYST_VEC=1`, ellers mangler veiene): Peterhead, Kirkwall, Oban, Mallaig og Stornoway. Land, dybder, kaier, moloer, gater, navn og merker står der de skal. I de indre havnebassengene som ikke er målt, er dybden 1–5 m; den ekte havna er ofte mudret, og det rettes når havnene settes.

### Sjømerkene (`tools/map/kystmerker.py`)

`.github/workflows/kystmerker.yml` starter når `tools/map/kystmerker.json` endres. På en vanlig gren blir merkene bare et vedlegg til kjøringen; på arbeidsgrenen blir de utgivelsen `sjomerker-<kyst>-<n>`. Et fyr er ofte tegnet som bygningen sin og ikke som et punkt, og da falt det bort: 53 lykter langs Skottland, blant dem Bressay, Muckle Flugga, Out Skerries og Sumburgh Head. De er med nå. **Fem norske fyr mangler av samme grunn** i `sjomerker-8`: Andenes, Utsira, Ona, Munkholmen og Nedstrand (steg 347; `convert` i `sjomerker.py`).


## 4.9f Øygrupper tegnet som land: rettelsen i Ryfylke (steg 347, 02.01.2027)

**Feilen:** kilden (Overture) har øygrupper som egne flater ved siden av øyene. Sjernarøyane og Fisterøyene er tegnet for hånd som grove omriss med sundene fylt, og kartet tok dem for land: 41,7 og 22,1 km² sjø var land i `kart-31`. Med det falt også annet bort: dybden i sundene, 899 hus, kaiene mellom øyene, og åpenheten (hvor mye sjø og vind som slipper til) i fjorden rundt var for lav.

**Hele Norge er målt** (`python3 tools/map/grupper.py land [k n] [kart …]`, 25 m, alle 266 bitene mot kystlinja i `2026-12-16.0`): de to gruppene er de eneste av 121 med sjø som er land. Kommandoen avslutter med 1 når en gruppe har mer enn 0,3 km²; den er rød på kartet fra før og grønn på det rettede.

**Rettelsen ligger oppå `kart-31`** og trenger ingen ny utgivelse, for hele Norge kan ikke bygges likt igjen (utgaven er slettet hos kilden):

- `grupper.py bygg` bygger de to bitene (4,28) og (4,29) to ganger, med og uten gruppene. `lag` holder «med» mot `kart-31` rute for rute og stopper hvis de er ulike der gruppene har betydd noe, og flytter så bare forskjellen mellom de to inn i `tools/map/rett-ryfylke.kmp` (1,5 MB, 48 blokker i åtte pakker).
- `game.py` legger blokkene inn når kartet settes sammen (`rett.grupper`, `bytt`), så utrullingen, testene og øktene får dem likt. Pakkene kjennes igjen på filnavnet, som har avtrykket i seg. Kommer det en ny utgivelse, brukes ikke rettelsen, og `rett.ferdig` stopper sammenstillingen hvis sundene fortsatt er fylt der.
- Oversikten i `src/data/map` (`land200`, `dc200`, `expo`, `far` og `coast0`) er rettet for de samme rutene av `lag`.
- `ov.py` tar ikke lenger øygrupper som land, heller ikke for Norge. `KYST_GRUPPER=1` gir dem tilbake, bare for `grupper.py`.
- **Talt blokk for blokk** (`grupper.py tell <kart a> <kart b>`, 78 551 blokker): bare 62 er ulike, alle i de to bitene, kjernen der, og sjømerkene på fem ruter.

**I oversikten for hele verdensrammen** (`land1k`, `coast0` utenfor Norge) står sju andre grupper fortsatt med sjø som land: Shetland (190 km²), Ytre Hebridene (164), Mickelsörarna, Rödgrynnorna, Valsörarna, Gunnarsstenarna og Saunamaat. De to skotske er rettet i Skottlands egen oversikt (steg 348, 4.9e) og kommer inn når kysten åpnes; de andre når Sverige og Finland bygges.

**Det som er laget av kartet, og måtte følge med:**

- **Ferjene** (`src/data/ferje.json`): seks kaier (Helgøy, Nord-Hidle, Nesheim, Sør-Bokn, Byre og Halsnøy) lå «på land», så nesten alle rutene i Ryfylke var falt bort. Ni samband er laget på nytt fra rutetabellen med `KYST_FERJE_BOKS` og `ferje.py flett` (tre av dem fantes ikke før), og alle de andre er like.
- **Farledene** (`src/data/leinett.json`): sju av Kystverkets farleder gikk gjennom gruppene og var kuttet. De er lagt sist med `leinett.py utsnitt` og `bake.py utsnitt`; nodene og veiene fra før har de samme numrene.
- **Tidevannsstrømmen** (`src/data/strom.json`, `strom.py --flett`): et sund som bare fantes fordi gruppa stengte fjorden, er ute, og det ekte ved Sør-Bokn er inne.
- **Rorbua Selvåg** (`rb492`) sto i strandkanten av omrisset og er flyttet 600 m, til Selvåg på Fogn. Nummeret er det samme, så lagringene følger med.

**Fem fyr manglet** (Andenes, Utsira, Ona, Munkholmen og Nedstrand): de er tegnet som bygningen sin i OpenStreetMap, og `sjomerker.py` slapp bare gjennom punkter. `samlet` og `convert` tar dem nå med, én gang hver, også når fyret er tegnet som punkt i tillegg (Svenner). Til en ny utgivelse av sjømerkene er pinnet, ligger de i `merker` i `tools/map/rett.json`, og `rett.merker` legger dem inn om de ikke alt er der. De 18 skjærene som er tegnet som flater og mangler av samme grunn, kommer med den utgivelsen. Andenes, Ona og Utsira står også i `src/data/fyr.json`, sist, for lagringene husker et fyr etter plassen i lista.

## 4.12c Sjømerker langs hele kysten (05.10.2026)

Jonas: «Sjømerker må ordnes langs hele kysten. Alt senja har, må resten av norge ha også. Dette er ikke en senja-simulator».

- **Kilden** er OpenStreetMaps seamark-tagger (OpenSeaMap; i Norge for det meste fra Kystverkets data), hentet med Overpass. Overpass er stengt for skyøkta, men åpen i Actions.
  - `tools/map/sjomerker.py fetch` henter i ni bånd langs kysten og gjør dem om til den nasjonale rammen (km), i formatet til `src/data/seamarks.json`:
    - **lykter** `[x, y, høyde m, rekkevidde nm, rytme (+ på, − av, sekunder), sektorer [[fra°, til°, farge]], 'M'|'m', navn]`. Sektorene er sanne peilinger fra sjøen mot lykta, som OpenSeaMap har dem. Rytmen kommer fra `sequence`, ellers fra karakter og periode (Fl, LFl, Oc, Iso, Q, VQ, F).
    - **merker** `[x, y, type, kategori(, viser)]`: M fyr, m lykt, P påle, D stake eller annet fast merke som ikke er et IALA-merke (jernstengene; kategorien `tower`, `lattice`, `ball` eller tom), L lateralstake, B lateralbøye (port/starb; `w` hvit eller tom uten side, tegnes hvit), C kardinalbøye, S kardinalstake (north/east/south/west), K varde, og fra `sjomerker-8` (Ø13 K3, 12.11.2026) I/i isolert fare (bøye/stake), A/a trygt farvann, Y/y spesialmerke (Y-kategorien: fargen `y`, `w` eller `r`, `s` kuleformet, `x` kryss på toppen). Femte felt er viseren på toppen: sann peiling mot seilbart farvann. Tallene og grunnene står i 9.3 i `sjofart-og-lover.md`.
    - Lys med `seamark:light:N:category=floodlight` (flomlyset på en stake) leses ikke som lys (K3).
    - **skjær** `[x, y]` (`seamark:type=rock`).
  - `.github/workflows/sjomerker.yml` startes av en endring i `tools/map/sjomerker.json` eller `sjomerker.py`, og legger `sjomerker.json.gz` i releasen `sjomerker-N` (fra K3: neste ledige nummer, ikke kjøringens; og kilden, `sjomerker-kilde.geojsonseq.gz`, alle objektene med alle taggene, så en økt kan kjøre konverteren selv: `sjomerker.py geojson <kilde> <ut>`, og telle med `sjomerker.py check <fil>`). Kjørt for hånd med `kilde: true` legger den bare kilden og Kystverkets svar over Bjørnøya og Jan Mayen i releasen `sjomerker-kilde`.
  - **Pinnen** (K3): `tools/map/kart-release.json` har `"sjomerker": "sjomerker-8"`; `release.py` (`marks_tag`) og `game.py` tar den, ellers den nyeste. Tilbake er én linje (`sjomerker-7`).
  - **Kilden i Actions** er Geofabriks `norway-latest.osm.pbf` (1,4 GB), filtrert med osmium (`sjomerker.py pbf`). Overpass ga 504 på det første båndet langs kysten, og beholdes som reserve (`fetch`).
  - **`sjomerker-2`** (05.10.2026) har 7 809 lykter, 23 878 merker og 98 056 skjær, 1,16 MB komprimert. Merkene fordeler seg slik:
    - 13 520 staker (D)
    - 3 267 lateralstaker (L)
    - 2 338 lykter (m)
    - 2 227 bøyer (B)
    - 2 046 påler (P)
    - 331 kardinalbøyer (C)
    - 82 varder (K)
    - 67 fyr (M)

    Sjøkartpakkene vokste fra 9,6 til 10,8 MB.
- **I kartpakkene:**
  - `tools/map/release.py` henter den pinnede `sjomerker-N` sammen med kartreleasen.
  - `tools/map/game.py` (`marks_by_tile`) legger hver flis' merker inn i flisas sjøkartpakke som oppføringen `marks` (JSON, raw deflate, ved flisas første blokk).
  - Sjøkartpakkene er med i artifacten, så sjømerkene er det også. En ny release endrer bare sjøkartpakkene.
- **I spillet** (`core/01e-marks.js`):
  - `marksAdd` leser en flis' merker når pakkens kyst bygges (`coastDone`). Det skjer rundt alle båter og sett (simuleringens sperre), over kartplotterens vindu, langs Autonav-veien og rundt 3D-visningen.
  - Inne i Senjas gamle rute gjelder de innebygde `SEAMARKS`. De er de samme OSM-objektene, og når en flis med merker der lastes, tar hvert innebygd merke typen, kategorien og viseren fra merket på samme sted (`marksSenja`, K3); 3D-visningen tegner dem i et eget nett som bygges på nytt da (`marksStatics`).
  - `marksNear(kind, x, y, R)` gir lyktene, merkene eller skjærene fra `SEAMARKS` og flisene innen R km.
  - `rocksIn` tar med flisenes skjær per 1 km-celle (`marksRocksIn`). Dermed teller de for grunnstøting og for Autonav (`leiaRocks` bruker nå `rocksIn` over rutenettets boks).
  - Kartplotteren tegner lykter og merker fra `marksNear`.
  - Hindringene for rutene (`11b-obstacles.js`) tar med merkene, og indeksen bygges på nytt når `MARKS.ver` endres.
  - **3D:** `markInto` bygger et merke etter IALA region A (K3): kardinalmerkenes bånd og to kjegler per kvadrant, sylinder og kjegle på lateralbøyene og hvite lateralstaker med båndet og firkanten eller trekanten (Kystverkets retningslinjer 2.2), isolert fare, trygt farvann og spesialmerker med toppmerke, jernstengene som tynne stenger med viseren. Kartplotteren tegner symbolet fra `markSvg` (`01e-marks.js`). Kystens merker får et nett per flis (`marksStatics`) når flisas terreng er lastet. Lyktene blinker etter `lightLP`: Senjas fase er som før etter rekkefølgen, og kystens etter posisjonen. De tegnes fra `marksNear` rundt øyet (sektorlys innen 50 km, lys som lyser opp innen 5 km og fyrstråler innen 26 km).
  - **Lysets høyde** (07.10.2026, `lightY`): høyden i dataene er lysets høyde over havet, så lyset tegnes der, men aldri lavere enn 4 m over terrenget. Før ble høyden lagt oppå bakken, og et fyr på en knaus hadde lyset langt over tårnet.
  - **Fyrene** (07.10.2026): de 137 fyrene i `src/data/fyr.json` (se 4.26) får et rundt tårn i 3D (`fyrInto`): hvitt med rødt bånd under gangen, mørk gang med rekkverk, lanterne og rødt tak. Lanternen står der lyset er, så tårnet er så høyt som det trengs over terrenget (høyst 40 m). Der et fyr fra registeret står, tegnes ikke kassetårnet til merket `M`.
- **Testene** er `tests/marktest.py` (Tromsø: flisas merker lest, sektorer og rytme, ingen inne i Senja-ruta, skjær i `rocksIn`, hindringene og kartplotteren) og `tests/coast3d.py` (lyktene utenfor Tromsø om natta).

## 4.13 Hele kysten i bygget (03.10.2026)

- **Releasen i spillets format** (`coast.py game`, `kart-2` og senere): per flis `sim` (maske 25 m med moloene, avstand 100 m, dybde 50 m), `view` (terreng 25 m, skog 50 m) og `chart` (kyst på 25 m og 3 m, stedsnavn), slik `region.py` lager Senja. `kart-1` var i K5-formatet (maske og avstand i en kjerne per flis, ingen sjøkart) og brukes ikke av bygget.
  - Moloene (`region.breakwaters`) er nå med for hele kysten.
  - Flisjobbene i workflowen lager kysten og navnene per flis (`chart_tile`, mellomlagret i `out/national/chart/`), og pakkejobben skriver `kart-game.tar.gz`.
- **`tools/map/game.py`** setter sammen pakkene til bygget i `tools/map/out/game/` (ikke i git):
  - kjernen og fjernhøydene fra `src/data/map` (`region.py`)
  - Senjas fliser derfra også, men blokk for blokk sammen med releasens: Senja-regionen begynner på y 310 km, flisene på 300, så raden 300–310 kommer fra releasen
  - alle andre fliser fra releasen
  - de små pakkene slått sammen, så artifacten holder seg under 511 filer per versjon: fjernhøydene 4 × 4 fliser per fil og sjøkartet 2 × 2. En sammenslått pakke har `tiles` i manifestet.
  - Lagene for flisene dekker hele rammen (releasens utstrekning).
- **`python3 tools/map/release.py`** henter den nyeste releasen (`game/`), og `python3 tools/map/game.py` setter sammen. `node build.mjs` tar `tools/map/out/game/` når den finnes, ellers `src/data/map` (bare Senja), eller det `KYST_MAP` peker på. Den skriver ut hvilken.
- **Lasteren** (`01b-mapdata.js`):
  - En sammenslått pakke føres under hver av flisene sine som en egen pakke (`of`) som lastes gjennom den.
  - `mapHasM` hopper over blokker i fliser uten pakke (innlandet, åpent hav), så 3D ikke venter på dem.
  - Sjøkartets mellomlager er per pakke og flis (`chartPath`, navnene).
- **Bygget for hele kysten** (`kart-2`): 168 fliser med detalj, 424 kartpakker og manifestet. Det er 195 MB kart pluss en side på 6,2 MB.

  | Slag | Pakker | MB |
  |---|---|---|
  | `sim` | 168 | 60,8 |
  | `view` | 168 | 113,6 |
  | `chart` | 62 | 12,1 |
  | `far` | 25 | 5,2 |
  | `core` | 1 | 3,3 |

  En spiller laster bare pakkene rundt båten (og kjernen), og de lagres i IndexedDB.
- **Rettet etter regresjonen med hele kysten:**
  - Telefonens dekning (`coverage`) leste den detaljerte avstanden til land, som krever at pakken er lastet. Den bruker nå kjernens (`coastDistFar`): det er kilometre, og en skjerm skal aldri vente på en pakke.
  - Testene som flytter båten rett til et sted (`teleport3d`, `tidetest`, endepunktene i `routetest`), laster nå detaljpakkene der først, slik barrieren gjør før en båt kommer dit. En båt som seiler, kommer aldri inn i en flis som ikke er lastet, fordi barrieren laster 4 km rundt den før klokka går.
  - Kartblokkene fyller nå hele budsjettet (96 MB) etter seks steder, og det eldste går ut. `teleport3d` sjekker at budsjettet holder.
- **Kameraet ved kaia** (`view3d.js`): ved lavvann ligger en båt ved kaia rundt 3 m under kaikanten, og en løfting på 57° var ikke nok til å se over kanten (`camtest`, Botnhamn, med tidevannet fra K10). Kameraet kan nå løftes nesten rett ned over båten (1,45 rad).

## 4.6f Pakkeslaget `fin`: den fine bakken langs sjøen (Ø13 K1, 11.11.2026)

**På testutgaven fra 11.11.2026, bare Senja** (jeg så ingen forskjell på bildene; Jonas: «jeg synes forskjellen er merkbar», så laget bygges; hele kysten er K2). Planen og tallene: `docs/planer/kartrelease-o13.md` kapittel 5.

- **Pakken:** `fin-tx-ty-hash.wasm`, én per flis med stripe, KMP1 som de andre. Laget `fin` i manifestet: `c` 0,0125 (12,5 m), `n` 800 (en blokk på 10 km), `type` `i16`, `kind` `fin`, `dec` `half`. En celle er høyden i halve meter (minst 1), 0 for «ingen fin bakke her, les 25 m-laget», eller −1 for sjøen innen 25 m fra stripa (bare fortegnet). Stripa er landet innen 1 km fra sjøen etter vektorkysten på 3 m. En blokk uten stripe finnes ikke i pakken.
- **Lages av** `python3 tools/map/fin.py game` (etter `python3 tools/map/release.py`): Senjas fire pakker til `src/data/map`, og laget og pakkene inn i manifestet der, uten å røre noe annet. `game.py` tar Senjas lag og pakker som de er. Hele kysten er K2 (`fin-N`).
- **Leses bare gjennom `finH(x, z, h)`** i `core/01b-mapdata.js`, der `h` er 25 m-bakken på samme sted. Lasteren holder blokkene som Int16 (1,28 MB per blokk; `dec: 'half'` gir ellers Float32, 2,56 MB), `L.k` er 0,5 (`mapLayerK`). En flis uten pakke, en pakke som ikke er hentet og en blokk pakken ikke har, gir `h` og er ikke en feil: `finCell` spør aldri `mapBlock` om en blokk som ikke finnes, så `MAPD.miss` telles ikke. `MAPD.gen` teller opp når en pakke kommer eller glemmes, så «ikke her» ikke huskes for lenge.
- **Overgangen (øktas valg):** mellom de fire nærmeste cellesentrene teller en landcelle med sin høyde og en celle uten fin bakke med `h`. Da går den fine bakken over i 25 m-bakken over stripas ytterste celle (12,5 m), uten sprang og uten sprekk; de to skiller seg 0,8 m rms. Mot sjøen drar ikke sjøcellene landet ned: landcellenes høyder holder ut til grensa mellom cellene, og over den neste halve cella går bakken jevnt til `h`. Strandprofilen i `terrRaw` (`COAST3`) skjærer vannlinja ved kysten på 3 m som før.
- **Tester:** `tests/unit/fin.test.mjs` (lesingen, med en ekte pakke) og `tests/fintest.py` (hvem som henter pakken). `tests/finshot.py` tar bildene før og etter.
- **Minnet i spillernes bygg (12.11.2026, engangsrunden mot testutgaven, versjon `97b13cec726d`):** på Høy ved Finnsnes holder kartbufferen 15 blokker `fin` (19,2 MB; hele bufferen 41 av 96 MB) etter starten, ikke 4–9 som K1 regnet med. Alt i 3D leser bakken gjennom `finH`, så broene (`bridgeInto`), innsjøene (`waterTile`), lysene og dyrelivet opptil 25 km unna pakker ut blokkene sine. Det lokale Senja-bygget har ikke de dataene og holder 5, også etter fire minutter; med vec-pakkene stoppet er det fortsatt 15. Jonas 12.11.2026: «A: Behold, K2 avgjør» (om laget skal gjelde Høy eller bare Ultra, sammen med målingen hans på nettbrettet). `fintest` har grensa 9 i Senja-bygget og 16 med hele kysten.

## 4.6g Pakkeslaget `dtm`: detaljkartet fra terrengmodellen (DTM D2, steg 186, 02.12.2026)

Planen og målingene: `docs/planer/dtm-detaljkart.md` («D1 bygd», «D2 bygd»). Dataene er Kartverkets Nasjonal høydemodell, bakt av `tools/map/dtm.py`. Formatet står i hodet på fila («THE LAYER 'dtm'»).

- **Laget** `dtm`: `c` 0,01 (10 m), `n` 1 000 (en blokk på 10 km), `type` `u8x3p` (tre plan, hvert gjennom medianprediktoren som `u8p`), `kind` `dtm`. Laget gjelder land innen 5 km fra sjøen (Jonas' valg A1). En teksel har tre byte:
  - normalens x (øst) og z (sør), kodet som (v − 128) / 127;
  - himmellyset, 1–255, der 0 betyr «ingen data her, bruk nettets normal».
- **Pakkene:** én per blokk på 10 km, `dtm-bx-by-hash.wasm`, 2 055 langs kysten. Median 0,69 MB, størst 1,65 MB, 1,38 GB til sammen. Manifestet har `block` og `box` per pakke. Lasteren legger dem under blokka (`MAPD.byBlock`), ikke under flisa: per flis på 50 km var Bergen 61 MB (Jonas 02.12.2026, «Kjør på videre» til anbefalingen). `mapPackOf` og `mapPacksIn('dtm', …)` går per blokk.
- **Bygget:** `release.py fetch_dtm` henter releasen som `kart-release.json` pinner som `"dtm"` (nå `dtm-16`, uten noen «nyeste»), og pakker ut tar-fila. `game.py` kopierer pakkene og legger laget i manifestet i `tools/map/out/game/`, som `build.mjs` tar. `KYST_DTM=0` utelater dem. Uten pinne bygges alt som før. Manifestet for hele kysten vokser fra 150 kB til 416 kB (fra 33 kB til 85 kB komprimert). Utrullingen (`deploy.yml`) laster releasen ned ved hver kjøring. Til serveren går det bare første gang, siden pakkene har hashen i navnet.
- **Utpakkingen utenfor sidens tråd** (D3, steg 187, 03.12.2026): `mapBlockWarm` sender de tre planene til en egen worker (`mapDecodeOff`, kilden er `med8` selv og `DECW_MSG`), med bytene som overføring. Medianprediktoren over 3 MB tok 25 ms per blokk på en PC (målt i node), rundt fire ganger det på en telefon, og 60–110 ms i SwiftShader. Uten worker, eller om den feiler eller ikke svarer på 15 s, pakkes blokka ut som før. De andre lagene er urørt. `tests/unit/dtm.test.mjs` sjekker at det blir de samme bytene.
- **Lesingen:** bare gjennom `dtmBlock(bx, by)`, som gir de tre planene etter hverandre (3 MB) eller `null`, og `dtmAt(x, z)`, som gir `{nx, ny, nz, sky}` eller `null`. Ingen pakke for blokka (sjøen, mer enn 5 km fra den, Svalbard), en pakke som ikke er hentet, eller et bygg uten laget gir `null`. Ingen av dem er en feil, og ingen telles i `MAPD.miss`. En utpakket blokk ligger i kartbufferen som de andre (`MAPD.budget`).
- **Hentingen** (`dtmStream` i `view3d/04-vec-packs.js`): pakkene innen 6 km fra visningen, bare på Høy og Ultra (Jonas' valg B1), på samme vilkår som `fin`. Et trinn valgt for hånd gjelder straks; på `auto` må Høy ha holdt i 30 s. Vinduet i 3D (D3, `3d-verden.md` 4.11b3) pakker ut blokkene under seg. `#dtm0` i adressen henter ingenting.
  - Regnet for hele kysten: median 3,1 MB per sted, 95. persentil 6,3 MB, høyst 13,2 MB (9 blokker).
  - Per sted: Bergen 7,6 MB, Finnsnes 4,3, Hammerfest 3,3, Reine 3,1 og Ålesund 3,9.
- **Lagringen:** pakkene går ikke i IndexedDB (`kyst-map`), som aldri ryddes. Serveren merker dem `immutable`, så nettleserens egen cache holder dem.
  - Taket i appens service worker (`sw.js`, `DTM_KEEP`, de 200 nyeste, rundt 140 MB, den eldste går først) ligger i en PR til Jonas, fordi `src/pwa/` har høy risiko (`tools/ci/risiko.py`). Til den er flettet, beholder appen alle `dtm`-pakkene den har hentet, som de andre kartpakkene, til en ny release fjerner dem.
  - I minnet slipper `dtmStream` pakker lenger unna enn 15 km. De hentes igjen fra nettleserens cache når båten kommer tilbake.
- **Utrullingen:** `build.mjs` gir alle filer med hash i navnet (`map/*.wasm`, `data/*.bin`) en fast mtime (`HASHT`, 1. januar 2026). Opplastingen er `rsync -a`, som sammenligner størrelse og mtime. Før skrev hver bygging pakkene på nytt i `neste/`, så hver utgave på serveren fikk sin egen kopi i stedet for en hard lenke (`tools/server/utgave.py`). Med detaljkartet ville det vært 1,8 GB per utgave. Samme navn betyr samme bytes, så samme mtime sier ikke noe galt. `release.py fetch_dtm` lar bygget gå videre uten laget hvis nedlastingen feiler.
- **Målt** (`tests/dtmtest.py`, Finnsnes, hele kysten med laget):
  - Lav og Middels henter ingen `dtm`-pakke, og det gjør heller ikke Høy med `#dtm0`.
  - Høy henter 4 pakker (4,25 MB), akkurat de innen 6 km, og pakker ingen ut. De andre pakkene er de samme med og uten laget.
  - Pakkene ligger i minnet som egne bytes: 4,25 MB ved Finnsnes. Etter en tur til Gryllefjord er Finnsnes-pakkene sluppet, og Gryllefjords 2,33 MB ligger der. Kartbufferen er 28,3 MB med og uten laget.
  - Ingen `MAPD.miss` og ingen sidefeil.
- **Tester:** `tests/unit/dtm.test.mjs` leser en ekte pakke (`tests/unit/dtm-85-35.fasit.wasm`, blokk 85,35 ved Malangen) og får de samme planene som `dtm.py` (SHA-256), og `tests/dtmtest.py` sjekker hvem som henter. `tests/dtmbake.py` dekker bakingen.

## 4.6h Pakkeslaget `sjo`: sjøkartets egne dybder ved havnene (DY2, steg 288, 23.12.2026)

**Bare med prøvevalget `#dybde2`**, i testutgaven og på egen maskin (`sjoOpenHere`, samme lås som `#autonav2`). Hos spillerne er alt som før, og ingen fil hentes. Planen og tallene: `docs/planer/dybde-naer-land.md`.

- **Filene:** ett vindu på 1,8 × 1,8 km for hver havn og hvert handelssted (370), 360 × 360 ruter på 5 m, 9–65 kB hver. Laget av `tools/map/sjokart.py` (steg 287), pinnet i `tools/map/kart-release.json` (`sjokart`), hentet av `tools/map/release.py` og lagt i manifestet av `tools/map/game.py` (`KYST_SJO=0` lar dem være). En byte dybde under sjøkartnull (20 cm trinn, negativt er tørrfall) og en byte om hvor sikker ruta er: 1 sikker, 2 usikker, 3 tørrfall, 4 ikke kartlagt.
- **Lasteren** (`core/01b-mapdata.js`, `SJO`): vinduene innen 3 km fra båten er en del av `mapSimPacks`, så klokka og Autonav venter på dem. Kommer et vindu ikke, spiller spillet videre med dybden det hadde, og prøver igjen etter et minutt. Høyst 40 vinduer ligger pakket ut (260 kB hvert).
- **Én leser:** `depthFine(p)` (og `depthFineM(x, z)` i meter) gir `{a, b, c, k}` eller `null`, og `sjoMix(o, d)` legger det på dybden `d` spillet hadde: `a + b·d + c·max(46, d)`. `b` er andelen av den gamle dybden: 0 inne i vinduet, og opp mot 1 de siste 25 m mot kanten og mot ruter som ikke er kartlagt. `c` er andelen der kartet bare sier 46 m eller dypere, og der gjelder den gamle dybden, aldri grunnere enn 46 m. Ingen leser fila selv (`tests/unit/dybdefin.test.mjs` vokter det). Der to vinduer ligger over samme vann, tas ruta fra det med nærmeste midte, av dem som har den kartlagt; strandteksturen henter de samme rutene gjennom `sjoCells`.

| Hvem | Med laget |
|---|---|
| `depthF` | laget i stedet for 50 m-modellen, uten gulvet på 0,8 m. **Kan være negativ** (tørt ved laveste lavvann). Bassengene (`unitDredge`, `siteDredge`) gjelder fortsatt i lomma foran kaia |
| `depthNav` (ekkoloddet, båtmodellen, kjølen) | det samme: havna er ikke lenger regnet som mudret til `HARB_DRAFT` |
| `depthSound` (ekkoloddet) | dybden med tidevannet, aldri under 0 (uten laget: aldri under 0,8 m) |
| `harbDeep`, `depthShort` | «regnes havna som dyp nok her?»: `inHarbour`, men ikke der laget gjelder. Grunnstøtingen (`groundCheck`, `legHazard`), den gamle Autonav og driftsplanen spør den, så de ser grunnene i havna også |
| `farbDepth` og feltet i workeren (Autonav 2.0) | det samme, uten den antatte fjæra (`farbShoreG`). Workeren får utsnittet av vinduene i jobben (`sjoCut`) og bruker samme leser (`sjoRead`). `farbFieldVer` teller vinduene over flisa, så bare den flisa bygges om når et vindu kommer |
| 3D (`terrRaw`, `sjoBed`) | bunnen er laget, ikke rampen `COAST3`. Land og kystlinja er spillets som før. Fjæreteksturen (`lmSjo`) og kuttet i terrenget følger med, og nettene over vinduet bygges om når det kommer (`staleOver`) |

- **Plassene til rorbuene og naustet** (`naustWay`) regner fortsatt havnevannet som dypt nok. De tas i steg 289 sammen med kaiene.
- **Tester:** `tests/unit/dybdefin.test.mjs` (leseren over et lite vindu) og `tests/dybde2test.py` (1 749 punkter ved sju havner gjennom `depthF`, `depthNav`, `farbDepth`, workeren og 3D-bunnen, og strandteksturen rute for rute; `av` skriver tallene uten laget, til å holde mot et annet bygg).

## 4.19 Vektorkysten gjelder (04.10.2026)

Jonas: «Jeg vil ha bort det som er i magenta», og vannlinja skal være nøyaktig nok til at skjær og moloer stemmer. Fra nå er vektorkysten (`coast2`) fasiten for land og sjø i hele spillet, ikke 25 m-masken.

- **Dataene** (`tools/map/chart.py`, `coast2`):
  - Overtures landbiter slås sammen per flis (`unary_union`) før de forenkles til 3 m. Før ble hver bit forenklet for seg, og sømmene mellom dem ble glipper på opptil 3 m, som en landsjekk ville sett som vann.
  - Skjær ned til 4 m² beholdes (før 50 m²).
  - Moloene (`base/infrastructure`, klasse `breakwater`) utenfor landet kommer som egne ringer: klasse 2 (ytre) og 3 (hull). Flater brukes som de er tegnet, og linjer blir 12 m brede, som er et anslag. Mange moloer ligger allerede i OSM-kysten, for eksempel i Botnhamn, rundt 8 m brede. Masken gjorde dem 25 m brede.
  - Senjas kartpakker er bygget på nytt med `region.py senja`. Hele kysten bygges av `kart.yml` (`run` 8 i `kart.json`), og mellomlageret heter nå `coast2u-*`.
  - En flis med ny `coast2` har 504 ringer der den før hadde 1 060.
  - **Rettingslista per sted (26.11.2026, steg 142, Jonas' valg 8: «Rett kartet per sted»):** `tools/map/rett.json`, lest av `tools/map/rett.py`. En molo kuttes bak en linje (`klasse` `molo`: `box`, `at`, `ut`), i `coast2` og i vec-pakkenes molo-linjer (`pier`, klasse 1), så kartet, observatøren og 3D er enige; land tas bort i et konvekst område (`klasse` `land`, `rute`: landringen klippet til området og lagt inn som hull, så nonzero-regelen gir sjø der og ingenting utenfor endres; uten shapely). `game.py` tar lista når hele kysten settes sammen (også i utrullingen), `chart.py` når neste kart-release bygges; et kutt som er gjort, gjøres ikke igjen. Første retting: moloen ved Øksfjord (mTF4) 22 m kortere i sørøstenden (12 m var ikke nok), så sjark og kyst21 kommer ut. Forsøkt og tatt bort igjen: et kutt i land i munningen ved Ålesund verft (`docs/planer/autonav-2-0.md`, «Valg 8 bygd»).
- **Kystindeksen** (`core/01d-coast.js`, `COAST`):
  - Hver kartflis får en indeks når pakken kommer (`coastEnsure`), laget i en worker (`coastBuild`). Flisa deles i ruter på 100 m. Hver rute har vindingstallet i hjørnet, med land og moloer talt hver for seg etter nonzero-regelen, og kantene som berører den.
  - Svaret i en rute med kanter regnes eksakt ved å telle kantene en krysser på vei fra hjørnet, ned langs rutas venstre side og bort til punktet. Hjørnene ligger utenfor hele meter (`COX`, `COY`), der punktene i dataene ligger.
  - **Raden selv (26.11.2026, steg 142):** veien ned langs venstre side gikk til, men ikke med, punktets egen rad, mens veien på tvers teller radens punkter som passert. Et punkt på nøyaktig samme rad som en vannrett kant som krysser rutas side, ble da land helt bort til neste kant: en linje uten tykkelse. Dataenes punkter og farbarhetskartets rutemidter (2 m) ligger på hele meter, så kartet traff den: ved Lindesnes (mVA2) 60 m «land» tvers over bassengets munning. Veien ned går nå til og med raden, i `coastQuery` og i kopien i feltets worker (`17-farbar.js`). Stikkprøve, 1 km² på hele meter: Lindesnes 172 punkter og Kristiansand 74 var land som ikke er det; Bodø, Tromsø og Hammerfest 0; ingen av 200 000 punkter utenfor hele meter svarer ulikt. `tests/unit/kystlinje.test.mjs`.
  - `coastAt(p)` gir 1 (land), 2 (molo), 0 (sjø) eller −1 (ingen fin kyst). `coastDistM(p)` gir avstanden til kysten innen 100 m. `coastSegHit(a, b)` sier om en rett strekning krysser kysten.
  - **Målt for Senjas fire fliser:** 1,4 s i workeren til sammen, og 200 000 `isLand` på 73 ms (0,4 µs hver).
  - **Barrieren:** kartpakkene lastes rundt båtene, og indeksen er en del av `mapReadyAt`, `mapNeed`, oppstarten og autonav (`leiaFind1`). Simuleringen leser derfor aldri en flis uten indeks (`maptest`). Skjermene kan tegne ruter over fliser ingen har bedt om. Der gjelder masken til indeksen er klar (`COAST.soft` teller det).
- **Landsjekkene:**
  - `isLand` bruker indeksen der flisa har kartpakke, ellers masken. Havnelommene og mottakenes fyllinger gjelder som før.
  - Moloene er 8–12 m brede, og prøvene i `legClear` (hver 40. m), `groundCheck` (20 m), `clearLine` og `leiaLegOk` (8 m) og rorhjelpen (10 m) kunne gå rett over dem. Alle sjekker nå også strekningen med `coastSegHit`. Søkene i `approachPath` og `berthPath` gjør det mellom nabocellene, og en celle er land der `isLand` sier det om midten.
  - **Dybden** (`depthWater` i `03-simulation.js`): dybdelaget har 0 på maskens land. Nå regnes dybden bare av vanncellene, så vannet rett ved kysten har dybden til sine egne celler i stedet for å gå mot 0, ellers ville båter gått på grunn i vann kartet viser. Der alle fire cellene er land, brukes vanncellene to ruter ut. Der det ikke er noen, er dybden 2 m, som er et anslag for et sund masken tettet.
- **Kartplotteren:** masken tegnes ikke lenger som fjære (`chartRaster`). Landet er bare vektorkysten, med moloene. Bare mottakenes fyllinger males i rasteret, i samme farge som landet.
  - Piksler dypt inne i maskens land (cellen og de fire naboene), og der den indekserte kysten sier land (`coastAtIf`), males i landfargen uten at dybden regnes. Land fikk B-splinen for dybden og gjorde fjordnivået tregere.
  - **Tegnetiden i `charttest`** varierer mye i testmiljøet, også på nivået for hele landet, som ikke er endret: 0,49–0,74 s for første bilde med både gammel og ny kode, og fjordnivået 1,5–2,9 s, mot grensene 0,6 og 2,5 s. Bør måles på nettbrettet.
- **3D** (`view3d.js`):
  - `stream3d` laster kartpakkene innen 14 km og bygger indeksen. Når den kommer, bygges terrengnettene over flisa på nytt.
  - **Fjæra, én profil for alt (12.10.2026, tilbakemelding #61; avløser 1:1-rampa og den svart-hvite landmasken):** sjøkartets kystlinje (`coast2`, `coastSdIf` = signert avstand, + på land) bestemmer hvor bakken møter sjøen, for nettene, fysikken, kuttet i terrengskyggeren og skummet i havskyggeren. På linja og innover er bakken minst `COAST3.top` = 2,0 m (over høyeste astronomiske tidevann langs kysten, 1,75 m i Øst-Finnmark, med rom for teksturens byte og blandingen ved linja; linja er omtrent middel høyvann). Utover faller fjæra 1:3 (`COAST3.g`; moloenes steinfylling 1:1,5, `gMole`, der nærmeste kant er en molos, `COAST.mole` fra `coastDistQ`, i tekstur og nett likt) ned til `COAST3.deep` = −2,5 m, og så flisenes bunn, holdt under −2,5 m. Vannlinja er der tidevannet treffer rampa: på linja ved flo, (2,0 − tidevann) × 3 m utenfor ved fjære, med tang og rur (`recolor`, `TER_FS`) tørrlagt imellom. `terrRaw(x, z, dil)`: de grove nettene (12–47 m) er flate på 1,7 m fra linja og én celle ut før rampa, så en trekant over linja aldri dupper under vann innenfor den (sjøen bet seg inn i tagger på opptil en halv celle); det fine nettet (4 m) bærer rampa selv, og havnelappene (`unitPatch`) legges på det fine nettets profil der det dekker dem (ellers nærnettets) og bygges om når det flytter seg. `terrH` (båt og kamera) spør uten `dil` og får rampa rett fra linja. Fargene: sandbåndet i `TER_FS` ligger nå bare på fjæras øvre del (1,2–2,1 m, ikke 1–3,6 m) og strandblandingen i `recolor` over de nederste 3,5 m (ikke 6), så flatt land ved kaiene ikke blir blekt (symptom 4 i #61).
  - **Fjæreteksturen** (`buildLandMask`, `lmStep`; 2048 × 2048 over nærnettet, 4096 på ultra, 1,5–6 m per piksel; LUMINANCE, høyde = r × 8 − 4 m, ingen mipmap, LINEAR): fjæras egen høyde etter profilen, tegnet med canvas: sjøen svart (−4 m), kystringene strøket bredest først i trinn på en halv meter høyde (landringene 1:3, moloringene klasse 2/3 1:1,5; `chartPathsIn` i `03a-chart.js` henter bare ringene som berører vinduet, en hel flis hadde 184 000 punkter ved Frøya), alle i høydens rekkefølge så nærmeste strand vinner der to møtes, og landet fylt over dem på 2,0 m, så rampa ligger på sjøsiden alene (mottakenes fyllinger får sin egen rampe, 1:1,6 som `unitTerr`, under landfyllet). Så bassengene og lommene foran kaiene som dypt vann (−4) og kaiblokkene og fyllingene som land én piksel bredere enn de er, så kuttet aldri biter i et dekk. Størrelsen holdes under `MAX_TEXTURE_SIZE`. Tegnes noen strøk per bilde (`LMSLICE` = 9 ms, fra `updateNear`); teksturen i bruk (`LMTEX`, `LRECT`) står til den nye er ferdig. `G3._debug.maskMs` gir byggetiden, `G3._debug.landMask` lerretet.
  - **Kuttet og skummet:** terrengskyggeren (`TER_FS`) kaster bakke mellom 3,5 m under og 4 m over tidevannet der teksturen ligger under tidevannet minus oppskyllet (`uLand`, `uTideY` holdt under linja, `uSwash` = halve bølgehøyden, høyst `COAST3.swash` = 0,8 m, så bakken møter vannet også i bølgedalene; én vanlig `texture2D`, ingen mip-bias: likt på SwiftShader, Adreno, Mali og Apple). Havskyggeren (`SEA_FS`) leser dybden over fjæra fra samme tekstur (`uLandS` på enhet 6, `uLRect`, `uLSOn`): skumbeltet (`band`, bredde 0,3 m + 1,4 × bølgehøyde i dybde) ligger på vannlinja og flytter seg med tidevannet, og det grunne grønnskjæret med. Utenfor rampa (under −3,9 m) brukes høydekartet `HTEX` som før, bortsett fra der det viser det grove nettets flate celle ved linja (bunn over 1 m): den er ingen grunne og regnes 3 m dyp. Uten tekstur (fliser uten kartpakke) møter bakken sjøen der den er.
  - **Kjente begrensninger:** et naturlig sund smalere enn 2 × (1,7 − tidevann) × 3 m (19 m ved −1,5 m) tørrlegges i 3D selv om kartet viser vann der, og Autonav seiler det. Utenfor det fine nettet (500 m fra båten) står den flate cella på 2,0 m til kuttet, så ved fjære ender landet i en kant på opptil 3,5 m over vannet der, ikke i en rampe. Ved flisegrensene (indeksen søker bare i egen flis) kan nettets rampe mangle en stripe der teksturen har den. Rorbuenes og naustenes kaier (`SITES`) er ikke i teksturen. Agentgjennomgangen 12.10.2026 (sju motbevis, to alternativer, fullstendighetskritikk) ligger til grunn for 2,0 m, moloenes helning i nettet, havnelappene på det fine nettet, oppskyllet og fargene. Innsjøer som er hull i `coast2`, lavere enn tidevannet + 4 m, kuttes som sjø (som før).
  - **Det fine terrenget rundt båten** (`FINEM`, `fineWanted`): 1 024 m med rundt 4 m mellom punktene (768 m på lav kvalitet), der nærnettet har 12–47 m. Nærnettet har et hull under det. Ellers ble en 8 m bred molo, som ved Hamnskjæret i Botnhamn, flekkete eller borte.
  - **Moloene:** de som ligger i OSM-kysten, blir terreng. De som er tegnet som molo (Senjas `PIERS` type 1 og vec-pakkenes `molos`), bygges som før som steinfyllinger, som på Husøy.
  - **Kontrollbilder** (`probe/coast3d.py` i kladdemappa): Botnhamn, Husøy og Senjahopen før og etter.
  - **Historikk #61 (12.10.2026):** første retting ga nettene flat grunn én celle ut og kuttet mot en svart-hvit maske lest fra en mip. Lest fra en grovere mip på avstand kuttet den tynt land og åsene bak, og 1:1-rampa (3 m bred) sto igjen som en brun strek i vannet ved fjære (tang-båndet −0,6…1,5 m på bakke over vannet; sjøen er ugjennomsiktig og tegnes sist, så alt mørkt «i vannet» er bakke over vannflata), med skummet fra høydekartet ved siden av. Feilsøking: `tests/shore_edge.py` (nær, ovenfra, foam-debug og 1 km, ved fjære og flo, flere steder, før/etter med `TAG` og `KYST_DIST`), `tests/shore_tex.py` (teksturen målt mot `coastSdIf`: rampa, vannlinja, byggetid), `tests/shore_probe.py`, `shore_havoy.py`, `shore_mask.py`, `shore_cmp.py`, `shore_top.py`, `shore_foam.py`.
