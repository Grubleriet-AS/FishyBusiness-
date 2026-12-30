# Plastsnekka: byggegrunnlaget for revisjonen (F5)

> Grunnlaget for revisjonen av `snekke` («Plastsnekke 26 fot, 30 hk diesel»), skriptet `tools/boats/snekke26.py`, etter malen i
> `sulebas-pilot-grunnlag.md` og arbeidsmåten i `sulebas-bygging.md` (kap. 7, 11 og 12). Bestilt av Jonas 01.11.2026: «Løft den til samme
> nivå og arbeidsmåte som pilotbåten ringnot38 og de reviderte båtene trebat og skiff», og: «Jeg har dessverre ikke noen bilder for hånden
> så du får gjøre jobben etter beste evne.»
>
> Kildekoder: **R** skriftlig kilde (spillets data), **P** lest av Jonas' bilder 13.10.2026 av det første skriptet (bildene ligger ikke i
> repoet, bare tabellene), **J** Jonas' ord, **A** antatt (vanlig for typen, vårt valg), **M** målt på modellen.

## 1. Fakta om båten

| Hva | Verdi | Kilde | Følger for modellen |
|---|---|---|---|
| Type | Plastsnekke med støpt klinkmønster, ruff forut, vindskjerm med hardtopp over styreplassen, åpen cockpit akter | R (`VESSELS.snekke.desc`), P | Låst |
| Forbilde | En norsk familiesnekke på 26 fot fra slutten av 70- og 80-tallet (navnet står bare i skriptets kommentar, ikke i spillet), 7,86 × 2,70 m | P | Tabellene for ripa, stevnen og halvbreddene ved ripa |
| Lengde o.a. | 7,90 m | R | `vessel3d`: −6 % til +3 % i båndet −0,3–1,5 m over vannlinja |
| Bredde | 2,70 m | R | ±5 % |
| Dypgang | 1,20 m med kjølen | R | Kjølens underkant 1,20 m under vannlinja |
| Deplasement | 3,0 t | R | `check()`: volumet under vannlinja |
| Maskin | 30 hk innenbords diesel, 7 kn marsj, 8 kn maks | R | Aksel gjennom kjølens akterkant, tre-blads propell i brønn foran roret, våt eksos i speilet |
| Byggeår | 1994 | R | Gelcoat litt gulnet i flekker, slitt der folk står (B16) |
| Standard om bord | Kartplotter og VHF (`std`) | R | Del av båten: plotteren i dashbordet, VHF-en under hardtoppen |
| Farger | Hvitt skrog, marineblått bånd under ripa, rødt bunnstoff, mørk vannlinjestripe | P | Sone 1 skrog, sone 2 båndet (nytt), sone 3 overbygg, sone 4 dekk |

## 2. Reglene som gjelder modellen

- Ingen ekte navn, merke eller logo (CLAUDE.md); heller ikke i GLB-ens `name` (det sier «Plastsnekke 26 fot»).
- Bare utsiden; det som synes gjennom vinduene i ruffen er mørkt (ingen innredning), cockpiten og styreplassen er utside.
- Ingen kjøpbart utstyr modellert inn: haleren, karene, stampene, garnet, livbøyene, flåten og radaren settes av spillet på plassene
  (`hauler`, `work`, `kit`). Plotteren og VHF-en er standard på båten og er en del av den.
- Lanternene på lovlige plasser (kap. 6).
- Det spillet er avhengig av beholdes: typenavnet `snekke`, sone 1, 3 og 4 (`maletest`), og alle ankrene (`bower`, `eye`, `skipperAt`, `hp`,
  `fov`, `crewSpots`, `lights`, `doors`, `names`, `deck`, `gw`, `stern`, `bow`, `side`, `beam`, `pl`, `rl`, `open`, `hand`, `pole`, `hauler`,
  `filler`, `kit` med `raft`, `buoys`, `radar`, `tubs`, `garn`, `stamps`, `cargo`). Nytt: `work` (båtens eget sløyebord).

## 3. Avgjørelser

| # | Spørsmål | Valg |
|---|---|---|
| B1 | Ombygging eller nytt skript? | **Nytt skript etter `ringnot38.py`/`skiff59.py`.** Skroget i dag er to løse rutenett og et speil, kjølen en egen kropp hengt under det, og formen gir 10,5 t (uten kjølen) mot 3,0 t. Det kan ikke rettes uten å skrives om. Tabellene for ripa, stevnen og bredden ved ripa (lest av Jonas' bilder) beholdes. |
| B2 | Skala uten bilder | Tabellene i meter er målestokken. `check()` regner modellen mot `VESSELS` og lanternereglene; overlegget mot linjene fra tabellene (`lines.png`) sjekker at modellen følger sine egne mål. Det er ikke et foto. |
| B3 | Vannlinjebredden | Den gamle tabellen hadde 2,52 m i vannlinja mot 2,70 m største bredde; det gir en knekk i kimmingen ved 3,0 t. Vannlinjebredden kan ikke leses av et sidebilde (den var antatt). Ny: 2,32 m (86 %, vanlig for en rundbunnet snekke med utfall). |
| B4 | Styreplassen | Skipperen står på cockpitdørken under hardtoppen (1,98 m takhøyde), ikke på et opphøyd gulv i ripehøyde med hodet i taket; konsollen på styrbord mot skottet, sete bak ham, døra til ruffen babord for midten. |
| B5 | Arbeidsflyten | Båten får eget sløyebord over babord ripe (`work.own`); spillets bord sto klemt akter mellom karene (før-bildet `sn26_for_dekk`). |
| B6 | Malingssone 2 | Det mørke båndet blir sone 2, så Malerverkstedet kan tilby stripefargen (`designFits('stripe')`), som skiffens vannlinjestripe. |

## 4. Gjennomgang før endring: avvikslista (01.11.2026)

Dagens modell rendret fra K1–K7 og nærbilder (`scratchpad/sn/shots.py`, `for_*.png`): 10 332 trekanter nær, 1 589 fjern, 412 KB.
Spillet viser Blender-modellen (`glbHas('snekke')` sann, `buildVesselModel(..).glb`, 10 332 trekanter), ikke reserven. Før-bildene fra
spillet i begge formater: `tests/out/sn26_for_*.png` (`tests/sn26shot.py`: utenfra K1 og K2, broa, dekket under fiske, natt). Kravlista
B1–B22 (`docs/batplan.md` del 10), planlisten og M-punktene (`kartlegging-spillet.md` kap. 6) er gått gjennom.

| # | Avvik | Hvor | Alvor | Tiltak |
|---|---|---|---|---|
| A1 | **Formen gir 10,5 t under vannlinja (uten kjølen) mot 3,0 t i dataene**: snittene er fulle og runde helt ned til 0,94 m under vannlinja på midten | `curve`, `KEEL` | H | Ny kropp: grunnere (0,41 m under vannlinja på midten), hul kjølrot (vinglass), rund kimming under vannlinja, kjølen ned til 1,20 m (`check()`) |
| A2 | **Skroget er ikke én flate**: to rutenett per side som ikke deler punkter i kjøllinja, et eget speil, og kjølen en egen kropp hengt under skroget (fra −0,2 m) med åpne ender | `build_hull`, `fittings` | H | Ett nett: kjølen, sidene, speilet, ripa, cockpiten, skottet, sidedekkene, ruffen og fordekket deler punkter |
| A3 | **Propellen og roret henger løst** bak kjølen; ingen propellbrønn, ingen sko, ingen rorstamme; roret er en tykk plate | `fittings` | H | Kjølens akterkant som skarp kant med aksel og lager, propellen (`F.propeller`) i brønnen mellom kjølen og roret, bronsesko til rorets hæl, profilror (`F.foil_rudder`) med stamme og lager |
| A4 | **Åpninger er ikke hull**: vinduene i ruffen er svarte flater lagt utenpå, døra er en planke foran veggen, lukene er bokser oppå | `decks` | H | Ekte hull med lysning, glass, ramme og mørkt bak: vinduene, nedgangen, forluka, motorluka i dørken, lensportene, eksosen, lensepumpens utløp |
| A5 | **Styreplassen**: skipperen står på et gulv i ripehøyde med hodet inntil taket; øyet ser over vindskjermen og ikke noe ratt; plotteren er en stor svart plate i synsfeltet (før-bildet `sn26_for_bro`) | `helm`, ankrene | H | Styreplassen på dørken, konsoll med dashbord, ratt (`F.helm_wheel`), enspak, plotter og motorpanel som vender mot skipperen, kompass, VHF over hodet, styrestol |
| A6 | Vindskjermen svever: vingene ender i lufta og sidepanelet er en skjev femkant | `helm` | M | Vingene ned til ruffens hjørne og ut til sida, dørhusets sider på ripa, U-skinne, stolper, hardtopp på stolper med fotplater |
| A7 | Sidelanternene er bokser uten skjerm (LYS-02); akterlanterna er en hvit sylinder uten sektor | `lantern_geo` | M | `F.side_lantern` med skjerm på en plate på ruffsida, `F.stern_lantern` (135°) på flaggstanga, `F.allround_lantern` på masta |
| A8 | Baugrulla og ankeret er en grå kloss (M13) | `fittings` | L | `F.bow_roller` med kinn, rulle og sikringsbolt; ankeret er spillets |
| A9 | Pullertene er bokser | `fittings` | L | `F.cleat` |
| A10 | Arbeidsflyten: spillets sløyebord og blødekar står akter, sløyebordet midt i gangen bak karet | spillets standardplasser | M | Båtens eget sløyebord over babord ripe ved haleren, blødekaret ved fiskeren, fangstkaret akter (B5) |
| A11 | Vannlinjestripa og bunnstoffet går vannrett (planlisten kap. 29) | `levels` | M | Skjæres i flaten på skrå plan som stiger 12 mm/m forover |
| A12 | Ingen slitasje (B16) | – | M | Hjørnefarge: gulnet gelcoat i flekker, skitt over vannlinjestripa, slim og grønske ved vannlinja, sot under eksosen, rennestripe under lensepumpa, slitt dørk |
| A13 | Malingssone 2 mangler (båndet er sone 0, B14) | `colours` | L | Båndet i sone 2 (B6) |
| A14 | Ingen anoder, ingen ekkoloddgiver, ingen sjøvannsinntak (SKR-19, M15) | – | L | Anoder på kjølen og speilet, akselanode, giver og rist |
| A15 | Trekanter: 10 332 nær, langt under det båter under 12 m får (80 000) | – | – | Mål: 80 000–150 000 |

**Det som er bra og beholdes:** proporsjonene (lengde, bredde, ripa med spring, utfallet i baugen), klinkmønsteret, fargene, ruffen med
tre vinduer og rundet front, hardtoppen med mast, rekkene, badeleideren, flaggstanga og plassene for utstyret.

### 4.1 Kravlista B1–B22 (før → mål)

| Punkt | Før | Mål | Merknad |
|---|---|---|---|
| B1 målte linjer | ½ | ½ | Ingen tegning; tabellene fra bildene, `check()` mot dataene, overlegg mot linjene fra tabellene |
| B2 skrog, kjøl, propellåpning, ror, propell | ½ | ✓ | A1–A3 |
| B3 fendere, ripkapp, skandekk, spygatt | ½ | ✓ | Båndet, teakkapp på ripa, fotlist, lensporter |
| B4 overbygg, dører | ½ | ✓ | Nedgangen som ekte dør i skottet (`doors`) |
| B5 styrhusinteriør | ½ | ✓ | A5 |
| B6 arbeidsdekket | ½ | ✓ | Motorluka, sløyebordet; karene er spillets |
| B7 mast, antenner | ½ | ✓ | Mast i tabernakel, VHF-pisk, GPS, horn |
| B8 lanterner | ½ | ✓ | A7 |
| B9 anker, pullerter | ½ | ✓ | A8, A9 |
| B10 redningsutstyr | IR | IR | Flåte og livbøyer er spillets (`kit`) |
| B11 eksos, tanker | ✗ | ✓ | Våt eksos, påfylling og lufting av tanken, lensepumpeutløp |
| B12 navnefelt | ✓ | ✓ | Baugene og speilet, mellom lensportene og toppen |
| B13 flaggstang | ✓ | ✓ | |
| B14 malingssoner | ½ (1, 3, 4) | ✓ | A13 |
| B15 ankrene | ✓ | ✓ | Alle beholdes, `work` nytt |
| B16 slitasje | ✗ | ✓ | A12 |
| B17 LOD | ½ | ✓ | `lodm` når `lod0` > 40 000 |
| B18–B22 | ✓ | ✓ | |

### 4.2 Planlisten (punktene som gjelder en plastsnekke; de andre er IR)

SKR-01, -02, -03, -05, -06 ✓ før og etter. SKR-07 kjøl ½ → ✓. SKR-08 propellåpning ✗ → ✓. SKR-09 (GRP: støpte klinkbord) ✓. SKR-11
spygatt ✗ → ✓. SKR-12 utløp ✗ → ✓. SKR-16 slitelister ½ → ✓. SKR-19 anoder ✗ → ✓. DKS-02 dekksbelegg ½ → ✓. DKS-03 luker ½ → ✓.
DKS-07 dør ½ → ✓. OVB-03 vinduer ½ → ✓. OVB-04 visker ✗ → ✓. OVB-12 konsoll ½ → ✓. MST-05, -06, -08 ✗ → ✓. FOR-04 ½ → ✓. FOR-07 ½ (M13) → ✓.
FRM-01, -03, -04 ½/✗ → ✓. FRM-06 eksos ✗ → ✓. FRM-07 ½ → ✓. LYS-02, -03 ½ → ✓. LYS-07 arbeidslys ✗ → ✓. SJK-05 eksos ✗ → ✓. SJK-06 mast ½ →
✓. SJK-10 arbeidsdekk ½ → ✓. MAT-02 fargegrenser med spring ✗ → ✓. SLT-02, -04, -05 ✗ → ✓. MAN-01, -05, -07 ✓.

### 4.3 M-punktene som gjelder snekka

M6 (registreringsmerket skjevt på skrå stevn): spillets `markStrips`, ikke modellen; sjekkes i `regmarktest`. M13 (baugrulla): A8.
M17 (flåtebeholderen virker stor på hardtoppen): den er spillets (`kit.raft`), ikke modellens; plassen er flyttet så den står klar av masta.

## 5. Målene (tabellene i skriptet)

Rammen: x forover fra speilets fot (speilets topp ved x = 0, foten 0,10 m forut: speilet heller akterover), y til babord, z opp fra kjølens
underkant; vannlinja z = 1,20; spillets origo x = 3,95.

| Mål | Verdi | Kilde |
|---|---|---|
| Ripa (`SHEER`) | 2,20 akter, 2,16 laveste ved 2,5 m, 2,56 ved stevnen (fribord 1,00 / 0,96 / 1,36) | P |
| Halvbredde ved ripa (`BS`) | 1,35 største (2,70 m), avrundet akter til 62 % ved speilet | P, R |
| Halvbredde i vannlinja (`BW`) | 1,16 største (2,32 m) | A (B3) |
| Stevnen (`KB` forut) | i vannlinja ved 7,36 m, raket og rundet opp til 7,90 m | P |
| Kjølen (`KB` akter) | underkant 1,20 m under vannlinja ved 1,4–3,0 m, litt drag forover, akterkant ved 1,05 m | R (dypgangen), A |
| Kjølroten (`ZROOT`) | 0,44 m under vannlinja på midten, opp til speilets fot 0,08 m under vannlinja | A (`check()`) |
| Klinkbord | 7, hvert 22 mm ut i underkanten | P (det første skriptet) |
| Cockpitdørken | 0,38 m over vannlinja, fra speilet til skottet ved 3,75 m | A |
| Ruffen | 3,75–6,75 m, topp 2,76 (1,56 over vannlinja) | P |
| Hardtoppen | 2,20–3,62 m, underkant 3,56 (1,98 over dørken) | P (høyden), A |
| Propellen | Ø 0,42 m, tre blad, sentrum 0,64 m under vannlinja ved 0,80 m | A (30 hk ved 2:1) |

## 6. Lanternene

Sjøveisreglene (FOR-1975-12-01-5) slik de står i `docs/batplan.md` del 11. Båten er 7,9 m, under 12 m: regel 23 (d)(i), én hvit
rundtlysende og sidelanterner (spillet tenner også akterlanterna, `lanterns()`). Vedlegg I 2(d): den rundtlysende minst 1 m over
sidelanternene (her 2,18 m). Vedlegg I 2(g): sidelanternene høyst tre firedeler så høyt over skroget som den hvite (0,37 mot 1,97 m).
Sidelanternene sitter på ruffsidene mellom første og andre vindu, med skjerm innenbords (LYS-02), og ruffen skjermer dem mot den andre
sida. Den hvite står på masta på hardtoppen, 3,0 m fra flaggstanga og over den, så spillet gir vimpel (båten har mast, `mastTop`).
Typer i ankrene: `allround`, `port`, `stbd`, `stern`, `work` (arbeidslyset under hardtoppen, ikke en lanterne).

## 6.1 Kritikksløyfen (01.11.2026)

Verktøyene ligger i `tools/boats/qa/`: `shots.py` (K1–K7 og nærbilder), `lines_snekke26.py` (spantriss og profil fra tabellene,
volumet), `clip_snekke26.py` (klasjsjekken), `snekke26.py check` og eksporten.

| Runde | Hva | Funnet | Rettet |
|---|---|---|---|
| 0 | Volumet av det gamle skroget | 10,5 t uten kjølen mot 3,0 t | Ny kropp (A1) |
| 1 | `lines.py` på de nye tabellene | 5,0 t; for dyp og full kropp | Kjølroten høyere, hulere spant: 3,4 t, men en knekk i kimmingen i vannlinja |
| 2 | Spantrisset | Knekken kommer av vannlinjebredden 2,52 m nær største bredde | Vannlinjebredden 2,32 m (B3), rund kimming under vannlinja, smalere kjøl: 3,58 t |
| 3 | Første rendring | Hovedformen, kjølen, brønnen, roret på skoen, hullene, dørhuset, rattet riktig; dashbordet like mørkt som skjermene | Dashbordet lyst, skjermene i mørke rammer |
| 4 | Klasjsjekken | 503 punkter: fotlista sank 1,7 cm ned i skrogkanten (366), kompasshuset gjennom skottet inn i ruffen (6), tanklufterens rør gjennom sida (12); resten var hullenes egne foringer | Fotlista på dekket, kompasset på dashbordet, lufteren som hette utenpå: 0 |

| 5 | Eksport og spillet (`sn26shot.py`, `vessel3d`, `brotest`, `lanterntest`, `regmarktest`, `vesseltest`, `maletest`, `walktest`) | 51 267 trekanter; alle grønne. Broa: dashbordet med kompass, målere og plotter synes, utsynet gjennom vindskjermen; dekket: sløyebordet over babord ripe med fisken på, blødekaret ved fiskeren; `walktest` finner alle plassene | – |
| 6 | Tettere skrog (stasjon hver 3,5 cm, 18 rader i bunnen) og nattbildet K6 | Klinkbordene og stevnen jevnere; K6 fra styrbord baug viser bare den grønne og den hvite (den røde og akterlanterna skjermet bort, som de skal), om babord den røde på ruffsida; klasjsjekken 0 | 68 057 trekanter, GLB 4,3 MB |

## 6.2 Arbeidet om bord (plassene)

Fiskeren står ved styrbord ripe ved haleren (2,05 m fra speilet, under hardtoppens akterkant), med skipperen ved rattet like forut for seg.
Blødekaret (`work.tub`, 75 %) står på dørken rett akter for ham, så fisken går fra ripa rett i karet. Sløyebordet er båtens eget, over
babord ripe tvers av haleren (`work.table`, `own`, `top` 0,86 m over dørken), med ytterkanten 3 cm utenfor ripa så avfallet går i sjøen;
den som sløyer står på dørken innenfor det. Den sløyde fisken går i fangstkaret med is akter på senterlinja (`kit.tubs`, 300 l). Garnkaret,
stampene og lasten står forut i cockpiten til babord, klar av stolen og blødekaret. Motorluka i dørken er flush, så karene kan stå på den.

## 6.3 Testene (01.11.2026)

Grønne på den endelige modellen: `vessel3d snekke` (punkter nær og middels innenfor taket, skroget 8,04 × 2,73 m), `brotest snekke`
(1,98 m over plassen, øyet 1,65, utsyn), `lanterntest`, `regmarktest` for snekka (merket på jevn maling, 0,75 m fra ankeret), `vesseltest`,
`maletest` (sone 3 og 4 som før, nå også sone 2), `walktest` (alle plassene), `penshot` (snekka har mast og får vimpel, de åpne båtene ikke), `jigshot`, `docktest`, og `vessel3d` for alle 15 typer (rundt 60 minutter). `regmarktest` er rød for `ringnot38`, også på utgangspunktet (kjørt mot en `git worktree` av `ccr-bbe9c816-r2609u`).

## 7. Det som ikke kan måles

- **Deplasementet:** skroget gir 3,58 t under vannlinja mot 3,0 t i `VESSELS` (19 % over; 3,0 t gir vannlinja 4 cm lavere). Grunnere blir
  bunnen flat. Dataene er ikke endret: ingen kilde sier noe annet.
- **Alt under vann og alt på tvers:** kjølen, roret, propellen, vannlinjebredden og alt inni (konsollen, dørken, lukene) er antatt for typen;
  bare ripa, stevnen og bredden ved ripa er lest av bilder (av det første skriptet, bildene er ikke her).

## 8. Bilder som ville gjort resultatet bedre

Et bilde rett fra siden av en 26 fots plastsnekke av typen med kjent lengde (annonse eller brosjyre), helst på land så kjølen, roret og
propellen synes; et rett akterfra (speilet, roret, eksosen); et rett forfra (utfallet og stevnen); et inn i cockpiten og styreplassen
(konsollen, døra, lukene); og helst produsentens tegning (linjer og generalarrangement).

## 9. OB6: arbeidet om bord og karakteren etter Jonas' skala (09.11.2026)

Steg 84 i `docs/planer/koen.md`, Jonas' økt på grenen `ccr-9258fc31-wklbu7`. Jonas 09.11.2026: «at arbeidet ombord utføres på en så ekte måte som mulig, at mannskapet oppfører seg som ekte mennesker, at utstyr står plassert på rasjonelle og logiske plasser, at utstyr opereres på en realistisk måte, at ingenting clipper inn i andre ting». Før- og etter-bildene er tatt med `tests/ombord.py snekke`, bare bilder (Jonas: «Ikke ta videoopptak»); arkene ligger i `docs/okter/2026-11-09-ob6/`.

### 9.1 Dekket målt

Dekkskartet (`tools/boats/qa/deckgrid.py snekke`) gir en dørk på 1,8 m mellom foringene og 3,0 m fra skottet til speilet. På den står styreplassen med konsollen og styrestolen (styrbord forut, stolen 0,74 m høy ved z 1,2–1,8 i spillets ramme), haleren (styrbord, z 1,9), blødekaret midt på (z 2,2), sløyebordet over babord ripe med iskassa under (z 1,8–2,55), de to fangstkarene på 460 l akter (1,0 × 1,2 m hver, babord langs sida og styrbord på tvers) og garnet, stampene eller frakten forut til babord under hardtoppen. Det er fullt: hver ny plass er målt mot alt dette.

### 9.2 Det som er endret

- **Juksaplassene** (4.3 i `om-bord.md`, alvor A, F15, F21): spillet lette dem opp i skroget (`jigRail`), og plass 2 havnet i hjørnet ved dashbordet med hardtopstolpen gjennom den som sto der (`me:jig:2` i klippesjekken), den tredje ute på sidedekket ved lugaren, og alle tre på styrbord. Modellen gir nå plassene selv (`anchors.jigZ`, i den rekkefølgen maskinene skrus på): **styrbord akter for haleren** (modellens x 1,60, forut for hekkrekkas første stolpe), der fiskeren står fritt ved ripa mellom haleren og fangstkaret, og **babord i åpningen mellom hardtopstolpene** (x 2,55), forut for sløyebordet. Én maskin står på styrbord, to står én på hver side.
- **Bare to plasser.** En tredje plass ved ripa finnes ikke på denne dørken uten at fiskeren står i styrestolen (styrbord forut for haleren), i iskassa eller fangstkaret (babord akter for bordet) eller i fangstkaret (styrbord akter); Jonas satte samme dag høyst to maskiner (under). Den som er over antallet plasser, står ved (`jigSpot` gir ingen plass til den som er over; før sto nummer tre inni nummer én på alle båtene som hadde færre plasser enn folk).
- **Livbøyene** henger på hekkrekkas akterste løp ved fangstkarene (x 0,25–0,75), der ingen arbeider ved ripa; før hang de på løpet der den akterste maskinen sto, og maskinen sto i livbøya. (Plassen står i modellen, men bøyene tegnes ikke lenger etter Jonas' regel under.)
- **Vekta** (valg 18 A, `disp` er den tomme båten): tegningens vannlinje 1,20 m ga 3,57 t, en lastet vannlinje (0,6 t om bord). **Formen er ikke endret**: den tomme båten flyter 4 cm lavere, på 1,16 m (3,00 t), og `check()` feiler nå over 10 %. Dypgangen er 1,16 m tom og 1,20 m lastet. Bunnstoffet og vannlinjestripa står der tegningen har dem, så de synes over vannet når hun er tom. Fordi skroget ikke er formet om, er valg 22 B (bildene før skroget endres) ikke utløst, som på skiffen; `commons.wikimedia.org` og `digitaltmuseum.no` er fortsatt stengt i øktas nettverk.
- **Stabiliteten** (`STAB_AT.snekke` i `core/03c-stability.js`): dekket 0,42 m over vannlinja (var 0,38); plassene ellers som før. Fysikken i sjøen regnes av kjernen fra `VESSELS` (3,0 t) og ikke fra modellens vannlinje, så `hull3d` er ikke kjørt.
- **Klippesjekken** (`tests/crewclip.py`, F15): den gir nå juksaplassene slik visningen gjør (`CREW3D.setJig(jigRail)`) og alle maskinene i bruk. Sett rød på bygget fra før (`snekke jig:2[0.5]`), grønn etter.

- **Jonas 09.11.2026 (etter de første endringene):** «Jeg tenker denne båten maks skal kunne ha 2 juksamaskiner og 2 mann ombord, den har tross alt ikke mye mer plass enn trebåten. Fjern livbøyen, og redningsflåten, bare båter med kapasitet for 4 mann eller mer skal ha slikt utstyr.» Snekka har nå deg og én til (`crewMax` 1, som trebåten og skiffen, så driftsplanen går bare når du er om bord) og høyst to juksamaskiner (`jukseMax` 2), som passer de to juksaplassene. En lagring med flere om bord eller flere maskiner får dem mønstret av og tatt i land og betalt tilbake ved oppstart (`ui/11-boot.js`). Redningsflåten og livbøyene tegnes ikke (`lsaOf`, `LSA_MIN` 4); plassene står i modellen (`kit.raft`, `kit.buoys`) om regelen endres.

- **Ingen teiner** (valg 24 A, Jonas 09.11.2026: «Om båten ikke har plass til teiner på en realistisk måte, skal den ikke drive med teiner»): teina på 1,4 × 1,4 m fikk ikke plass flatt på dørken uten å stå i et fangstkar, styrestolen, iskassa eller folkene. `VESSELS.snekke.rigs` har ikke teiner, så teinehaleren, krabbekaret og teinene passer ikke (`equipFits` `fit.rig`, `buyGate`), og en lagring med teiner på snekka får dem tatt i land og betalt tilbake (`potsUnfit`), som trebåten og skiffen (OB1). Den koniske teina (Jonas' bilde samme dag, steg 94) har bunnring på 1,30 m og trenger samme flate, så den endrer ikke dette for snekka.

### 9.3 Det som står igjen

- **Settingen** (F4): stampene og garnet står forut til babord, og lina og garnet settes over hekken; ingen står akter ved stampene. Å flytte redskapet akter dit det settes fra krever at et fangstkar flyttes forut (dit redskapet står nå), og da står karet i den nye juksaplassen på babord; det er OB3s (`core/13-work.js` eies av R nå).
- **Sløyingen med tre** (F19): i klippet sløyer én ved bordet, én iser ved karet, og den tredje står ledig; ingen står i hverandre.

### 9.4 Karakteren (forslag; Jonas setter den)

Etter Jonas' skala (valg 17, `om-bord.md` kap. 2). Forslaget i OB0 var 67 etter en annen skala, 68 etter OB2.

| Punkt | Vekt | Forslag | Begrunnelse |
|---|---|---|---|
| Skrogutforming | 20 | 15 | Skroget er én flate etter tabellene (kap. 5) med kjølen, brønnen, roret og propellen, og vekta stemmer nå (3,00 t tom mot 3,0). Trekk: ingen tegning eller bilde av typen er sett; vannlinjebredden og alt under vann er antatt (kap. 7) |
| Detaljer | 20 | 15 | Ekte hull med lysning og glass, beslag fra `fittings.py`, slitasje, 68 000 trekanter. Trekk: materialene er ikke PBR (F2) |
| Lanterner | 5 | 4 | Lovlige plasser etter `check()`, K6 sett 01.11.2026; ikke sett om natta i denne økta |
| Styrhus | 10 | 8 | Konsollen med levende plotter, ratt, enspak og kompass; `brotest` grønn 01.11.2026 (ankrene er flyttet likt med vannlinja, så høydene mot taket og vindskjermen er de samme) |
| Arbeidsflyt | 25 | 20 | Juksa på to frie plasser, én på hver side, ingen gjennom noe (`crewclip`), to om bord og to maskiner, som plassen gir; sløyingen og garntrekket som før (riktige i OB0); fortøyningen med folk (OB2). Ingen teiner, fordi de ikke får plass (valg 24 A). Trekk: ingen akter ved settingen (F4) |
| Utforming av dekk | 20 | 15 | Maskinene på logiske plasser, ingen livbøye eller flåte i veien. Trekk: stampene og garnet står forut mens redskapet settes akter, døra til lugaren er trang når garnkaret står der |
| **Sum** | **100** | **77** | Over grensen, uten funn med alvor A igjen som er snekkas egne. Det som løfter mer: settingen akter fra stampene (F4, OB3) og bilder av typen |

Jonas setter karakteren.

## 10. Tredje utgave: rund hekk, støpt dekk og detaljene fra ekte båter (28.12.2026, steg 301)

Jonas 28.12.2026 vil ha reviderte versjoner av alle båtene uten ny modell den siste tiden, med minst 50 % mer realisme, lette å male og tilpasset arbeidet om bord. «Husk, du får ganske frie tøyler designmessig så lenge realismen er ivaretatt.»

### 10.1 Kildene

Bildene ligger ikke i repoet. Lest 28.12.2026:

- 14 bilder av en norskbygd plastsnekke på 26 fot med rund hekk og støpte klinkbord, sett fra alle sider og innvendig i cockpiten: https://www.beekhuisyachtbrokers.com/en/sold-yachts/windy-26-sn-spitsgatter/
- 22 bilder av en eldre plastsnekke på 26 fot på land, med kjøl, propell, ror og hælsko, dører og styreplass: https://www.finn.no/mobility/item/468330273
- Mål for typen i annonser: 7,75 × 2,93 m, 0,72 m dypgang, 2 450 kg. Spillets 7,9 × 2,7 m og 3,0 t er beholdt.

### 10.2 Det den gamle modellen mangler

| # | På ekte båter | Den gamle modellen | Tiltak |
|---|---|---|---|
| 1 | Hekken er rund, og klinkbordene går hele veien rundt | Nesten flatt speil med rundede hjørner | Rund hekk; bordene møtes akter |
| 2 | Svart, tvunnet gummilist i skjøten mellom skrog og dekk, med hylse over skjøten akter | Malt mørkt bånd | Egen list, rillet, med hylse |
| 3 | Dekket er støpt og ruller over skjøten i en rund, hvit kant | Teakkapp på en skarp kant | Støpt kant, sklisikre felt, teak bare der det trås |
| 4 | Ruffen har to skrå frontvinduer og tre sidevinduer; det forreste følger skråningen | Rundet front uten vinduer, tre like ovale | Nye vinduer med gummi- og aluminiumsramme og avrundede hjørner |
| 5 | Vindskjerm i aluminiumsprofil: to frontruter med midtstolpe, hjørneruter, sidevinger | Tykke svarte stolper | Tynne blanke profiler, to viskere |
| 6 | Baugrekka er to halvdeler, åpen i midten, med teaktrinn over stevnen | Sammenhengende rekke | To bøyler og trinnet |
| 7 | Håndlister i stål langs ruffens tak | Trelister på klosser | Rør på små fester |
| 8 | Skott i mahogny med dør, rundt koøye og rist | Hvitt skott med mørk åpning | Trevirke, dør på gløtt eller lukket, koøye |
| 9 | Dørken i teak med svarte fuger, luker med fuge og løftering | Ensfarget dørk | Fugene som geometri eller hjørnefarge, luka i den |
| 10 | Sort instrumentpanel med to rader ur og brytere, kompass på toppen | Lyst dashbord med to skjermer | Panelet rundt spillets skjermer |
| 11 | Runde rister i cockpitsidene, skjellformede luftehatter i låringen | Ingen | Begge |
| 12 | Sidelanternene på en støpt, hevet plate på ruffsida | På ruffen uten plate | Platen |
| 13 | Fire–fem små utløp i sida med brune renner | Lensepumpa alene | Utløpene, med renner fra `skitt.py` |
| 14 | Klyss og pullerter i stål på støpte forhøyninger, rust og grønt rundt dem | Pullerter rett på dekk | Forhøyningene, skitten |
| 15 | Kalesje med stålbøyler, eller hardtopp med rullet duk | Hardtopp uten duk | Hardtoppen beholdes (navnet og teksten i spillet); rullet duk i akterkanten |
| 16 | Stolen er hvit skinn- eller plastkledd på en trekasse | Enkel stol | Ny stol, kassen beholdes klar av folkene |
| 17 | Badeplattform i teakspiler og leider akter | Leider | Leideren står. **Plattformen bygges ikke:** lina og garnet settes over hekken og ville hengt i den; den som fisker, tar den av |

### 10.3 Det som ikke endres

Linjene i ripa, halvbreddene, kjølen, dypgangen og vannlinja for den tomme båten (kap. 5 og 9), plassene for haleren, juksamaskinene, sløyebrettet, karene, stampene, garnet, flåten og radaren, og skipperens plass. Spillet leser dem, og folkene er stilt etter dem.

### 10.4 Det som er bygd

| # (10.2) | Bygd |
|---|---|
| 1 | Rund hekk etter en superellipse (`XR`, `PS`), seks støpte bord mellom vannlinjestripa og den glatte rekka under gummilista. Bordene går rundt hekken i ett |
| 2 | Tvunnet svart gummilist (`rope_fender`) i skjøten, med hylsa akter |
| 3 | Støpt dekkskant som ruller over skjøten (`EDGE`), sklisikre felt med avrundede hjørner på baugdekk, sidedekk og rufftak |
| 4 | Ruffen med to skrå frontvinduer og tre sidevinduer; det forreste følger skråningen. Gummi rundt, glass 14 mm inn, mørk lugar bak |
| 5 | Vindskjermen i aluminiumsprofil med midtstolpe, hjørneruter, sidevinger og to viskere |
| 6 | Baugrekka i to halvdeler med teaktrinn over baugrulla |
| 7 | Håndlister i rør langs rufftaket |
| 8 | Skott i mahogny med eikekarm, dør med buet speil, koøye og rist, trinn, brannslokker og lufterist. Over nedgangen ligger en kort, hengslet teakluke aktenfor vindskjermen: den første utgaven hadde en skyveluke som gikk gjennom ruta (Jonas så det 28.12.2026) |
| 9 | Teakdørk med svarte fuger, kantplank som følger foringen, luker med løfteringer |
| 10 | Svart panel med turteller, oljetrykk, temperatur og volt, bryterrad, nøkkel med snor, kompass på kanten. **Kartplotteren og VHF-en er levende** når spilleren står ved rattet (10.6) |
| 11 | Rister i cockpitsidene og to skjellformede luftehatter i hver låring |
| 12 | Lanternene på hevet plate på ruffsida |
| 13 | Fire små utløp i sidene, cockpitens to avløp i hekkens hjørner og eksosen, alle ekte hull |
| 14 | Pullert, klyss og luftehatter på forhøyninger |
| 15 | Hardtoppen, 2,22 m bred over hele cockpiten, med rullet duk i akterkanten |
| 16 | Stolen med hvit pute og rygg på mahognikasse |
| 17 | Leideren til babord. Ingen badeplattform (10.2) |

Rekka er åpen over hekken fra leideren til flaggstanga: linesetteren, garnrenna og den som setter, går ut der.

### 10.5 Malingen og skriften

Sone 1 skroget, 2 den glatte rekka under gummilista, 3 dekkskanten, ruffen, karmene og hardtoppen, 4 de sklisikre feltene. Gummien, stålet, teaken og mahognien males ikke.

Registreringsmerket står i baugen rett under rekka, 15 cm bokstaver (`MARKS`), kallesignalet bak det (`CALLS`). **Feltet må være fire ganger så langt som det er høyt:** spillet tegner merket på et bilde med den formen, og det første feltet (sju til én) ga flate bokstaver. `vessel3d.test.mjs` måler det nå på alle typene, og fant samtidig at merket på 15-meteren (`kyst15`) og den nye hurtigsjarken (`sjarkny`) var dratt opp på overbygget i bakkant. `sideStrip` lar ikke skrift gå over et sprang i ripa lenger; på de to flyttet merket seg litt.

Navnet og hjemmehavnen står midt på hekken (spillets `transom`). Leideren sto foran begge og er flyttet 21 cm til babord; avløpene er flyttet ut i hjørnene.

### 10.6 De levende skjermene

Bare skiffen hadde levende skjermer; på alle båter med styrhus var de svarte. Modellen gir nå hjørnene i ankeret `scr` (`plot` og `vhf`), og `drawScreens` i `view3d/13-instruments.js` tegner skiffens kartplotter og VHF der, bare mens spilleren står ved rattet. De neste båtene får det med samme anker når de bygges.

### 10.7 Tallene

| | Før | Nå |
|---|---|---|
| Nær (`lod0`), trekanter / punkter | 68 057 / 97 380 | 100 736 / 103 310 |
| Mellom (`lodm`) | 40 000 / 61 885 | 10 592 / 10 897 (bygd av skriptet) |
| Fjern (`lod1`) | 3 071 / 4 353 | 2 806 / 3 337 |
| Fila (GLB) | 4,36 MB | 3,66 MB |
| Deplasement ved vannlinja for den tomme båten | 3,00 mot 3,0 t | 3,03 mot 3,0 t |

### 10.8 Klippsjekken

`tools/boats/qa/clip_snekke26.py` er skrevet på nytt: den går gjennom båten del for del og ser etter det som stikker ut gjennom sida, ned gjennom dørken eller inn i ruffen, løse biter og flater i samme plan. Med seks feil lagt inn med vilje (`prov`) finner den alle seks. Den fant hjørnene i veggene rundt vinduene på mellommodellen, som sto åpne (rettet i `hullkit.windows`), og fuger og beslag i samme plan.

**Flater som vendte feil vei** (funnet på nærbildet av hekken i spillet, som lyse prikker midt i navnet): under et bord midt på den runde hekken, nederst på hekken og langs stevnen var 72 kanter der naboflatene vendte hver sin vei. Spillet tegner begge sider, men lyset og den bakte skyggen regnes fra den siden flata vender, så de sto som prikker i feil tone. `Mesh.agree()` i `hullkit.py` går nå gjennom hele skrogflata og snur dem som ikke er enige med naboene, og `tools/boats/qa/snudd.py` teller dem i en ferdig GLB uten Blender (0 i skrog, stripe, hus og dekk nå).

**Navnet på hekken** ble skåret over av hver bordkant: feltet lå 12 mm utenfor de to høydene det ble målt i, og bordkanten mellom dem stikker 17 mm ut. `clearStrip` i `vessel3d.js` flytter feltet ut til det går klar av alt mellom radene (`vessel3d.test.mjs`, sett rød mot koden før).

`dekkplan.test.mjs` var rød på den første utgaven: karene sto for nær haleren og sløyebrettet, og bløggekaret hadde ikke noe å stå inntil fordi stolkassen var for kort. Begge er rettet i modellen.

**Ting gjennom ruta:** `tools/boats/qa/glass.py` leser en ferdig GLB og sier hvor en kant går gjennom et glass. Laget etter at Jonas så luka gå gjennom vindskjermen; den fant også et gripehåndtak på snekka og et hjørne av skjermen på aluminiumsbåten (begge rettet). 0 på de fire nye båtene.

**Folkene på taket** (`crewclip`, 29.12.2026): dekkskartet (`deckMap` i `vessel3d.js`) regnet den skrå vindskjermen som gulv, og koblet dekket til rufftaket og hardtoppen. Den som skulle ta isen og to som skulle spise, fant ikke plassene sine. Glass sperrer fortsatt, men er aldri gulv, på noen båt. Av de tjue typene fikk to et annet kart: snekka og sjarken. `vessel3d.test.mjs` vokter det (rød på seks båter mot koden før).

**Plassene langs rekka** (29.12.2026): etter rettingen over sto de som tok pause, fortsatt alle på styrbord ved karene, og bare to av fire fikk spist. Tre ting, alle rettet:

- `deckPoints` i `vessel3d.js` tok hver n-te av en liste der babord og styrbord sto annenhver gang, så alle ti plassene kunne havne på samme side (alle ti til babord på teinekatamaranen). Nå deles rekka i ti like strekk rundt båten, og i hvert strekk velges plassen med mest rom for kroppen når hun ruller; aldri ved karene, isboksen eller der redskapet går ut over hekken. `vessel3d.test.mjs` vokter det (rød på åtte båter mot koden før).
- Hardtoppen var 13 cm smalere enn på den gamle båten, så stolpene helte inn der folk står. Den er 2,22 m bred igjen, og cockpitkanten svinger ut mot rekka forut som på bildene.
- Dieselfyllingen sto rett ut for nedgangen, så den som fyller, sto nede i trappa. Den er flyttet 8 cm akterover på sidedekket.

**Flater en bare ser bakfra** (`turn_out` i `bpyutil.py`, `qa/bakside.mjs`): eksporten tegner båten fra 97 retninger før skyggen bakes og snur de flatene som bare vises bakfra (306 her). Propellen i `fittings.py` hadde i tillegg den ene siden av hvert blad feil vei på alle båtene; den er rettet for de fire nye og følger med når de andre eksporteres.

### 10.9 Arbeidet om bord, før og etter

Sett med `tests/ombord.py` på den gamle og den nye modellen, samme værdata og mannskap: roret, juksa på begge plassene, linehaling, garnhaling, sløying, setting over hekken, fortøyning og lossing er på de samme plassene. Pauseplassene er nye (10.8): to på hver side i stedet for alle på den ene. Setteren har hekken fri mellom leideren og flaggstanga.

### 10.10 Gemini som andre øyne

Ett kall, med før- og etterbilder fra spillet. **Fant:** ingenting svever, ingen hull, hekken leses som rund, rennene kommer fra riktig sted, merket og navnet er lesbare; stolpene i vindskjermen var for tykke og den midterste sto i sikten (tynnet). **Avvist:** at viskere, lanterner, mast og leider manglet (de er der). **Overså:** luka gjennom vindskjermen, som Jonas så.

### 10.11 Selvvurdering (samme skala som 9.4; Jonas setter karakteren)

| Punkt | Vekt | 9.4 | Nå | Begrunnelse |
|---|---|---|---|---|
| Skrogutforming | 20 | 15 | 17 | Hekken, bordene, lista og kjølen etter foto fra alle sider og på land. Trekk: ingen linjetegning; spantene under vann er antatt mellom bildene |
| Detaljer | 20 | 15 | 18 | De sytten punktene i 10.2 er bygd eller begrunnet. Trekk: tre og stål er farge og skygge, ikke tekstur |
| Lanterner | 5 | 4 | 4 | Lovlige etter `check()`; sett tent om natta 29.12.2026, rødt til babord, grønt til styrbord og hvitt akter |
| Styrhus | 10 | 8 | 9 | Panel med ur og brytere, levende plotter og VHF, vindskjerm med viskere |
| Arbeidsflyt | 25 | 20 | 20 | Samme arbeidsplasser som før, pausene på begge sider (10.9) |
| Utforming av dekk | 20 | 15 | 17 | Teak med luker og avløp, hekken fri for den som setter |
| **Sum** | **100** | **77** | **85** | |


## Endringslogg

- 01.11.2026: første versjon, gjennomgangen før endring og de første rundene.
- 09.11.2026: OB6 (kap. 9): juksaplassene fra modellen, livbøyene akter, vannlinja for den tomme båten; Jonas: deg og én til, to maskiner, ingen flåte eller livbøye; ingen teiner (valg 24 A); settingen står (F4).
- 28.12.2026: tredje utgave (kap. 10, steg 301): rund hekk med bordene hele veien rundt, tvunnet gummilist, støpt dekkskant, skrå frontvinduer, mahogniskott, teakdørk, levende skjermer ved rattet, navn og merke på faste plasser, skitt fra `skitt.py`.
- 29.12.2026: luka aktenfor vindskjermen, glass er aldri gulv i dekkskartet, flatene snudd før skyggen bakes, tallene og selvvurderingen (10.4, 10.7–10.11).
