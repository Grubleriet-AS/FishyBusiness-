# Bedre dybder nær land (22.12.2026)

**Status:** valgene er tatt (Jonas 22.12.2026, alle tre som anbefalt). Steg 287 (dataene) er ferdig: releasen `sjokart-1`, alle 370 stedene. Steg 288 (23.12.2026) lar 3D, ekkoloddet, grunnstøtingen og Autonav lese dem likt, bak prøvevalget `#dybde2` i testutgaven, se «Resultatet av steg 288». Steg 289 (26.12.2026) har flyttet kaiene dit det er dypt nok, for alle spillere, og satt grenser og tatt bort bassengene der de ekte dybdene er på, se «Resultatet av steg 289». Neste er Jonas' måling på en telefon (`docs/spill-dette/288.md`); den avgjør om dybdene kan slås på for spillerne, og om resten av kysten (steg 290) tas.

Jonas 22.12.2026, da han ble spurt om de gravde rennene i Autonav 2.0: «Jeg vil ikke at vi endrer verden med å drive med utgraving av renner og endring av ekte kartdata på den måten. Kanskje vi heller burde ha dybdedata med høyere oppløsning nært landmasser? har du noen gode forslag?» Rennene er tatt ut (valg 12 i `autonav-2-0.md`).

## Hva spillet har i dag

- **Kartverkets dybdemodell med 50 m mellom punktene** (`tools/map/dybde.py`, `depthF`). Finere rutenett av dybden innenfor territorialgrensen er gradert, så den blir ikke bedre.
- **En antatt fjæreskråning** ved land: 2 m over middelvann i kystlinja, 1:3 utover (`FARB.shore`, `COAST3` i 3D). Den er lik langs hele kysten og kommer ikke fra kartet.
- **Havnene er mudret** til 4,35 m innen 600 m fra kaia (`depthNav`, Jonas 18.11.2026 «Mudre havnene»), og 3D graver et basseng foran hver kai (`unitDredge`, `siteDredge`). Dette gjelder hos spillerne nå.

## Kilden vi ikke bruker

Kartverkets **Sjøkart – Dybdedata** er åpne (CC BY 4.0), oppdateres hver uke og dekker hele kysten: dybdekurver, lodd, grunner, tørrfall, skjær og de ekte kaiene. Kurvene går på 2, 5, 10, 15, 20 og 30 m, og i noen havner på hver meter. Hele landet kan lastes ned per fylke. Kilde: [Geonorge](https://kartkatalog.geonorge.no/metadata/2751aacf-5472-4850-a208-3532a51c529a).

Laserdata med full oppløsning finnes også, men bare i pilotområder i [Marine grunnkart i kystsonen](https://www.kartverket.no/en/geodataarbeid/marine-grunnkart-i-kystsonen/om-marine-grunnkart-i-kystsonen), blant annet ved [Stavanger](https://www.kartverket.no/en/geodataarbeid/marine-grunnkart-i-kystsonen/nye-dybdedata-i-kystsonen-i-stavanger). De passer ikke som grunnlag for hele kysten.

## Målt på elleve havner

`tools/autonav/sjoekart.py`, 22.12.2026: 1,8 × 1,8 km rundt elleve kaier fra Lindesnes til Kamøyvær. Et rutenett på 5 m er tegnet av sjøkartets kurver, lodd og tørrfall. Hvert tredje lodd ble holdt utenfor og brukt som fasit.

| Avstand fra land | Lodd | Spillet i dag, vanlig avvik | Fra sjøkartet, vanlig avvik | Mer enn 2 m for dypt i dag | Mer enn 2 m for dypt fra sjøkartet |
|---|---|---|---|---|---|
| 0–50 m | 531 | 4,3 m | 0,3 m | 26 % | 1 % |
| 50–150 m | 373 | 2,6 m | 0,5 m | 36 % | 9 % |
| 150–300 m | 128 | 3,0 m | 0,6 m | 41 % | 11 % |

Vanlig avvik er medianen. Grunneste sted på beste vei fra åpent vann til 25 m fra kaia, med 5 m fritt til hver side, ved sjøkartnull:

| Havn | Båt (dypgang) | I spillet | Fra sjøkartet | Det kartet vet ved kaia |
|---|---|---|---|---|
| Lindesnes | kystbåt 21 m (3,4 m) | 1,2 m | 3,0 m | 22 lodd innen 100 m |
| Ålesund verft | sjark (1,6 m) | 7,3 m | 6,2 m | 11 lodd, og tørrfall ved kaiplassen |
| Valderøya | sjark | 6,5 m | 5,2 m | 7 lodd, og mye tørrfall ved kaiplassen |
| Sykkylven verft | kystbåt 21 m | 1,1 m | tørt | tørrfall rundt kaiplassen, ingen lodd |
| Linesøya utstyrsbutikk | sjark | 4,5 m | 3,5 m (usikkert) | bare «0,5–10 m», ingen lodd |
| Mausund | kystbåt 21 m | tørt | 0,5 m (usikkert) | bare «0,5–10 m», lodd på 6 og 4 m 60–80 m unna |
| Norddyrøy | kystbåt 21 m | 0,5 m | 0,5 m (usikkert) | «0,5–10 m» og litt tørrfall, lodd på 3–6 m 30–50 m unna |
| Flatanger | kystbåt 21 m | tørt | 2,0 m | 26 lodd |
| Træna | kystbåt 21 m | 0,2 m | 2,8 m | 10 lodd |
| Samuelsberg | kystbåt 21 m | tørt | tørt | tørrfall rundt kaiplassen; nærmeste tegnede kai er 780 m unna |
| Kamøyvær | kystbåt 21 m | 4,3 m | 6,4 m | 29 lodd |

Fire ting følger av dette:

1. **Mye av «for grunt» er vår egen antatte fjære.** Lindesnes, Træna, Flatanger og Kamøyvær er dypere på ekte enn i spillet. Kystbåten på 21 m må likevel ofte vente på flo ved de tre første.
2. **Noen kaier står feil.** Ved Sykkylven verft og Samuelsberg ligger kaiplassen på tørrfall i kartet. Ved Sykkylven er det en ekte kai 3 m unna, mot dypere vann på den andre siden.
3. **Ekte dybder stenger mer for de store båtene, og det er prisen.** Ved Træna og Lindesnes ser havna i spillet i dag åpen og blå ut, fordi den er mudret til 4,35 m. I sjøkartet er mesteparten av havnebassenget grunnere enn 3,4 m ved fjære sjø, så kystbåten på 21 m må vente på flo eller bruke en annen kai. Sjarken og skiffen merker lite.
4. **Kartet er tynt noen steder.** Ved Mausund, Linesøya og Norddyrøy sier det bare «0,5–10 m» ved kaia. Der er det nye rutenettet ikke bedre enn dagens: avviket er 3–5 m i begge.

## Resultatet av steg 287 (22.12.2026)

Kjørt på alle 370 havner og handelssteder med `tools/map/sjokart.py`. Kartet er hentet per fylke fra Geonorge, og hvert tredje lodd er holdt utenfor ruta og brukt til å måle avviket. De elleve havnene over gir samme tall fra fylkesfilene som fra tjenesten (`sjokart.py prove`). Tallene sted for sted står i `dybde-naer-land-havner.md`.

| Avstand fra land | Lodd | Spillet i dag, vanlig avvik | Fra sjøkartet, vanlig avvik | Mer enn 2 m for dypt i dag | Mer enn 2 m for dypt fra sjøkartet |
|---|---|---|---|---|---|
| 0–50 m | 18 240 | 3,9 m | 0,4 m | 30 % | 3 % |
| 50–150 m | 17 511 | 2,6 m | 0,5 m | 30 % | 7 % |
| 150–300 m | 10 918 | 2,2 m | 0,6 m | 29 % | 8 % |
| over 300 m | 5 588 | 1,9 m | 0,6 m | 27 % | 10 % |

De tetteste kartene teller mest i tabellen. Regnet med ett tall per havn (363 havner med minst tre lodd) er avviket i den midterste havna 3,5 m i dag og 0,8 m fra sjøkartet. Mer enn 2 m er det i 312 havner i dag og i 38 fra sjøkartet. Ni havner blir ikke bedre: Sørburøy, Lebesby, Norheimsund verft, Helligvær, Russenes, Linesøya utstyrsbutikk, Tustna, Sørvær verft og Måsøy utstyrsbutikk. Alle har få lodd (3–22).

**Hvor sikker.** Hver rute er merket. «Usikker» betyr at kartet bare gir et vidt intervall der, og at nærmeste kurve eller lodd er mer enn 10 m unna.

| Ruta sier | Lodd | Fra sjøkartet | For dypt | 50 m-modellen, holdt i kartets intervall | For dypt |
|---|---|---|---|---|---|
| sikker | 48 226 | 0,4 m | 6 % | 1,0 m | 18 % |
| usikker | 853 | 2,5 m | 21 % | 3,5 m | 47 % |

Kartets egne tall er altså best også der de er usikre. Forslaget om å bruke 50 m-modellen i de usikre rutene er derfor forkastet.

**Tynt kart: 68 steder.** Ved 66 av dem sier kartet bare et vidt intervall ved kaia, oftest «0,5–10 m», eller er ikke kartlagt der. Sju har for få lodd til å måle avviket (fem av dem er også blant de 66).

**Kaiene.** 362 av stedene har en båtplass i spillet. Etter sjøkartet, ved sjøkartnull (omtrent den laveste fjæra):

| Båt | Steder som tar den | For grunt ved fjære | For grunt også ved middelvann | Av de grunne ved fjære: ekte kai som er dyp og lang nok innen 900 m |
|---|---|---|---|---|
| skiff | 357 | 192 | 114 | 142 |
| sjark | 357 | 223 | 147 | 165 |
| kystbåt 15 m | 357 | 269 | 228 | 191 |
| kystbåt 21 m | 357 | 285 | 243 | 196 |
| autoliner | 117 | 88 | 79 | 59 |
| pelagisk tråler | 56 | 50 | 49 | 18 |

- Ved 318 steder er det for grunt for minst én båt ved fjære, ved 182 for alle. Ved middelvann er 96 stengt for alle.
- **Ved litt over halvparten er bare kaiplassen feil, ikke havna.** Veien inn er dyp nok ved 121 av de 192 grunne stedene for skiffen, 132 av 223 for sjarken og 148 av 285 for kystbåten på 21 m, men 22 av 50 for den pelagiske tråleren. Der er plassen båten ligger på, for grunn, tørr eller land i kartet, for spillets plasser ble satt etter spillets kystlinje. Ved resten er også veien inn for grunn ved fjære.
- **Den ekte kaia er ofte like ved.** Der det finnes en som er dyp nok, er den i midten 35 m unna, og en fjerdedel er nærmere enn 6 m.
- Dette er større enn planen ventet, og det må løses i steg 289 før mudringen tas bort. Tas den bort uten at kaiene er flyttet, blir de fleste båtene stengt ute de fleste stedene.

**Bare ekte data** (Jonas 22.12.2026: «Vi må forholde oss til ekte dybdedata»). Ingen dybde er satt for hånd eller etter hva noen husker. Vi prøvde om en annen høyde på strandkanten enn høyvannsmerket ga en riktigere rute (0, 0,5 og 2 m under sjøkartnull, 2 121 lodd ved 40 steder). Avviket ble det samme, så metoden er som i målingen av de elleve. Kartets grunneste arealer begynner på 0,5 m, og tørrfallet går opp til kystlinja. Ruta setter kanten av tørrfallet til 0 m og kan derfor være inntil 0,5 m for grunn akkurat der; også det er prøvd uten utslag på avviket.

**Mausund er et eksempel på et tynt kart.** Kartet har tre tall i sundet: 6 m i innløpet, 4 m ved kaia, og ellers «0,5–10 m». Ruta sier 0,5–2 m mellom dem og er merket usikker. Det er trolig for grunt, men kartet har ikke noe som viser hvor dypt det er. Å la loddene råde alene i de usikre rutene, helt eller delvis, er prøvd på 533 lodd og ble ikke bedre (2,3 m i vanlig avvik for alle fire variantene). Grensen er kartet, ikke måten ruta tegnes på.

**Vekt:** 25 kB per sted i midten (9–64 kB), 9,8 MB samlet. 34 par av vinduer dekker det samme vannet, og der er 0,04 % av rutene ulike.

Bilder av sjøkartet ved siden av ruta: `docs/okter/2026-12-22-287/` (Lindesnes, Mausund, Kamøyvær).

## Resultatet av steg 288 (23.12.2026)

**Alle leser det samme.** `depthF`, `depthNav`, `farbDepth`, bakgrunnstråden til Autonav og bunnen i 3D er sammenlignet i 1 749 punkter ved Egersund, Lindesnes, Ålesund, Mausund, Træna, Kamøyvær og Båtsfjord (`tests/dybde2test.py`). De tre første er like, 3D er like, og tråden er høyst 0,05 m unna (den lagrer dybden i trinn på 0,05 m). Dybden går over i den gamle de siste 25 m av et vindu, uten trinn. Uten prøvevalget er alle tallene de samme som i bygget før, og ingen ny fil hentes. Hvordan det er laget: «4.6h» i `docs/systemer/kart-og-terreng.md`.

**Kostnaden**, målt med prosessoren strupet fire ganger, i 480 × 300 uten skjermkort, to ganger av og to ganger på:

| | Ålesund av | Ålesund på | Træna av | Træna på |
|---|---|---|---|---|
| Et bilde i 3D | 1 099 og 1 180 ms | 1 113 og 1 227 ms | 748 og 781 ms | 709 og 838 ms |
| Minne i bruk (JavaScript) | 583 og 598 MB | 602 og 571 MB | 499 og 410 MB | 506 og 506 MB |
| Kartet rundt båten er klart | 6,2 og 6,5 s | 6,5 og 7,1 s | 5,9 og 6,0 s | 7,2 og 6,4 s |
| Én dybde til båten | 2,5–3,3 µs | 3,4–5,2 µs | 3,2–4,0 µs | 4,1–4,9 µs |
| Vinduer hentet | 0 | 14, 375 kB | 0 | 13, 338 kB |

Bildetiden er den samme innenfor støyen. Vinduene tar 3–4 MB pakket ut (det er bare det de selv tar; resten av forskjellen i minnet er støy). Kartet er klart inntil et sekund senere med strupet prosessor. Tallene er til å sammenligne av og på, ikke til å si hva en telefon viser: det må Jonas måle. Manifestet er 13 kB større for alle spillere (46 mot 33 kB pakket), også med prøvevalget av.

**Hva som ses:** den antatte fjæra er borte der kartet har vann. Sundet i Mausund er bredere og viken sør for mottaket er åpen, og fargen i vannet følger kartets dybder. Strandteksturen er målt mot landet i 27 900 punkter ved hvert av Mausund, Ålesund og Træna: vann ligger aldri mer enn én teksturrute (3 m) inn over land, og bunn stikker opp der spillet har vann i 0,3–0,6 % av punktene, de fleste i kanten av bassengene foran kaia. Rett ovenfra er strandkanten litt buklete der kartets land går utenfor spillets kystlinje, for kartets ruter er 5 m. Bildene, uten og med: `docs/okter/2026-12-23-288/`.

### Kaiene som fortsatt trenger bassenget

Spillets egne båtplasser, dybden ved sjøkartnull uten bassenget foran kaia (`unitDredge`, `siteDredge`):

| Båt | Steder som tar den | For grunt uten bassenget |
|---|---|---|
| skiff | 357 | 165 |
| sjark | 357 | 220 |
| kystbåt 21 m | 357 | 268 |
| den største stedet tar | 362 | 286 |

- **Ved 295 av 362 steder** trenger minst én båt bassenget. Det er ikke de samme tallene som i 287, for der ble dybden målt langs hele båten.
- **Ni steder er for grunne også med det:** Vangshamn (tørrlegges, −2,4 m, for alle båter), Husøy, Kjøllefjord, Skarsvåg, Nordfold, Ombo og Havnnes for snøkrabbebåten, Melbu for tråleren og Tromsdalen for den pelagiske tråleren.

### To vinduer over samme vann

34 par av vinduene overlapper. Leseren tar ruta fra vinduet med nærmeste midte, av dem som har den kartlagt. Kontrollen (Codex, PR #978) fant at leseren først kunne ta dekningen fra det ene vinduet og en kartløs rute fra det andre, så vann ble til tørr grunn på −2,5 m. I dataene som ligger inne nå, skjer det i 0 ruter, men en ny nedlasting kan gi andre vinduer. Rettet samme dag, med en sjekk i `tests/unit/dybdefin.test.mjs` som var rød før.

Rutene for samme sted er ikke alltid like i to vinduer: i 29 av parene er rundt 0,3 % av rutene ulike, som regel noen desimeter, på det meste 1,4 m på en fjære. Strandteksturen i 3D tegnet vinduene over hverandre, så det siste vant, og den kunne vise vann der dybden sa tørr grunn (Codex' andre funn). Den har nå samme rute som leseren (`sjoCells`): i Båtsfjord 48 ruter feil før, 0 etter, målt i 124 000 ruter ved hver av sju havner i `tests/dybde2test.py`. Står en rute like langt fra to vinduer, tas alltid det samme, også i bakgrunnstråden. Det koster 12–20 ms når teksturen lages på nytt der to vinduer overlapper (prosessoren strupet 4×), ellers ingenting.

### Det som tørrfaller, er vann, ikke land

Med laget på kan en dybde være under null: vann som tørker ved laveste lavvann. Før var alt vann minst 0,8 m, så flere steder brukte «under null» som merke for land. Codex' tredje funn var ett av dem, og etter det er alle som leser dybden, gått gjennom for det samme (23.12.2026):

- **Autonavs felt der flisa bygges fra et rutenett** i stedet for dybdelagets celler: en fjære på −1,4 m ble 0,8 m vann. Feltet leser nå vinduet i hver rute også der. Målt ved sju havner, med rutenettet tvunget: opptil 9,4 m feil før, høyst 0,05 m etter (feltets eget trinn). Med kartet som er inne nå, går ingen flis den veien: 0 av 1 529 fliser i 74 av de 370 vinduene. Tabellen under er derfor den samme. Codex' fjerde funn gjaldt samme sted: rutenettet hadde først dybden *etter* mudringen, som i overgangen ved kanten av et vindu ble blandet inn og så mudret en gang til (8,8 m der det er 8). Rutenettet har nå bunnen før noe er mudret (`depthBed`), og rekkefølgen er som i `depthF`: bland først, mudre etterpå. 3D-bunnen (`terrRaw`) hadde rekkefølgen riktig fra før.
- **Dønningen ved land i 3D** (`shoalCell`, `14-sea.js`): fjæra ble regnet som strandlinje, så bølgene stoppet i ytterkanten av den. Nå er den vann på 0 m.
- **Dybden i ekkoloddpanelet** (`echoSvg`) kunne bli negativ. Den viser 0.
- Resten sammenligner med en minstedybde og tåler det. To steder gjenstår, begge bare tallet som vises: `s.depth` på satt redskap (`finishSet` og flyttingen i `10-gear.js`) og dybdene i settelinja (`03d-setmode.js`) avrundes uten bunn på 0. Filene eies av PR #959 (og #986), så de er skrevet inn i startmeldingen for steg 289.

### Autonav 2.0 med de ekte dybdene

Lista i `tools/autonav/strekninger.json`, med søket kortet ned likt i begge (høyst 1,5 millioner steg og fire forsøk; derfor er tallene bare til å sammenligne av og på, og det er flere uten vei enn i `autonav-2-0.md`). Bare veien er regnet, ingen båt har seilt den:

| Båt | Strekninger | Uten vei før | Uten vei med de ekte dybdene | Nye uten vei | Fikk vei |
|---|---|---|---|---|---|
| skiff | 124 | 20 | 34 | 23 | 9 |
| sjark | 124 | 27 | 42 | 23 | 8 |
| kystbåt 21 m | 112 | 27 | 49 | 24 | 2 |
| den største stedene tar | 120 | 39 | 69 | 30 | 0 |
| i alt | 480 | 113 | 194 | 100 | 19 |

- 78 av de 100 nye er «for grunt for båten», 17 «for trangt», og 5 stoppet på det korte søket. Det er oftest kaia: bassenget foran den er dypt nok, og vannet utenfor er det ikke. Eksempler er Værøy, Bokn, Urangsvåg–Bremnes, Vallersund og Øksfjord, for alle båtene.
- Der begge har vei, er den like lang (median 1,00, ni av ti under 1,03). To ble mye lengre: under Tromsøbrua går den pelagiske tråleren nå rundt Tromsøya (13,1 mot 0,5 nm), og ved Reksund går kystbåten på 21 m 3,4 mot 1,5 nm.
- **Stikkprøvene:** Kamøyvær har vei for alle båtene, med samme lengde (sjarken fikk vei ut som den ikke hadde). Lindesnes har vei for skiffen og nå også for sjarken, ikke for de større, verken før eller nå. Træna har vei for skiffen, og sjarken mistet sin. Mausund har ingen vei for noen båt, verken før eller nå.
- Dette er grunnen til at prøvevalget ikke kan slås på for spillerne før kaiene er flyttet (steg 289).

## Resultatet av steg 289 (26.12.2026)

**Kaiene er flyttet i dataene og gjelder for alle.** Grensene for båtene og bunnen uten graving gjelder bare med `#dybde2`.

**Flyttingen** (`tools/steder/kaiflytt.py`, bakgrunnen og reglene i `docs/handelssteder.md`, «Kaier på for grunt vann»):

| | Steder |
|---|---|
| Målt mot sjøkartet | 360 av 370 (de ti andre er Finnsnes, Vangshamn og åtte bare for havfiske) |
| Flyttet til en ekte kai fra sjøkartet | 156 |
| Flyttet til en ekte kai fra OpenStreetMap | 44 |
| Stedets egen front satt 4–30 m lenger ut, fordi ingen ledig, ekte kai er dyp nok | 53 |
| Står der de sto | 107, av dem 32 fordi kartet er for usikkert til å si at det er grunt |

Halvparten er flyttet 61 m eller mindre, 98 mer enn 100 m og 19 mer enn 500 m. Lengst er Indre Billefjord (897 m). Av de 253 tar 187 alle kystbåtene sine etterpå. Kystbåtene avgjør hvilken kai det blir. En havfiskebåt til teller som 100 m, så et mottak ikke flyttes ut av havna for hennes skyld (Husøy: 1 m i stedet for 174 m). Åtte kaier er sperret for hånd i skriptet (`NOWAY`), og der er neste kai valgt: fire uten vei inn i Autonav 2.0 (Vannvåg verft, Florø verft, Trondheim verft og Kjøllefjord utstyrsbutikk), tre der dagens Autonav ikke fant vei for kystbåten på 21 m (Mandal utstyrsbutikk, Farsund verft og Melandsjø verft, som står der det sto), og Seløy, som ligger 4 m lenger langs samme kai.

**Ferjer og sjømerker.** Den første flyttingen satte fire steder på en ekte ferjekai (Vega, Kvitsøy, Stuvland og Strønstad) og to med et sjømerke i båtplassen (Lierstranda og Trondheim verft); Nordnesøya og Namsos verft sto på en ferjekai fra før. Benken fant det: «for trangt» der ferja lå. Skriptet leser nå ferjenes plasser (`src/data/ferje.json`) og sjømerkene i kartpakkene, og ingen båt på 15 m ligger nærmere enn 4 m fra en ferje ved kaia (`tests/unit/kaiflytt.test.mjs`).

**Vangshamn** kunne ikke bli der den sto: bukta tørker 300 m ut. Havna og fars naust er flyttet 1,8 km langs bygdeveien, til Vangsstranda, der alle båtene opp til 15 m flyter. Alternativene var Skarsvågklubben, 1,1 km sør (mer i ly, men det er Skarsvåg), og å la den stå uten at noen båt flyter der.

**Grensene** (`dybde` i `src/data/innseiling.json`), målt i spillet med hver båttype på alle 370 stedene: 253 steder er åpne for alle kystbåtene, 72 for noen og 32 for ingen (13 tar bare havfiske). Grunnen er nesten alltid kaia (1 040 av 1 096 stengte par av sted og båt), ellers grunt (36) eller trangt (19) på veien inn, eller en bru (1). Hver båt har sin egen rute ut og inn (9 699 ruter), og fartøyer som tilfeldigvis ligger stille i veien den timen det måles, teller ikke.

- **Stengt for alle kystbåtene:** utstyrsbutikkene på Ingøy, Kongsfjord, Tunstad, Stamsund, Engavågen, Dyrvik, Averøy, Tussøy og Stuvland (ved Stuvland er den eneste dype kaia ferjas); verftene på Tufjord, Børselv, Børselv nord, Sørvær, Vadsø, Risøyhamn, Værøy, Røsvik, Steinsdalen, Titran, Ålesund øst, Sandshamn, Vesterøy og Nevlunghavn; mottakene på Veidnes, Krokelvdalen, Nordfold, Brandsfjord, Sørburøy, Mausund, Vallersund, Smøla sør og Tustna.
- **Ingen skiff eller sjark mister det siste mottaket, verftet eller den siste butikken innen rekkevidde.** Bare kystbåten på 21 m får langt til neste: mottaket for Hidrasund (40 km, Egersund) og butikken for Bud (62 km), Givær (77), Reine (92), Tana (79), Lebesby (117), Kongsfjord (74), Skjånes (107) og Kjøllefjord (132).

**Havfiskebåtene.** Kairegelen spør kaias lengde og dybde, og de er nå de ekte. Innseilingen for dem (`steder` i `innseiling.json`, for alle spillere) er målt på nytt med alle fem båtene ved alle stedene som tar dem (562 par av sted og båt, ut og inn): 54 steder har en grense (37 før). I alt har de vei inn til 452 av parene, mot 384 før: 139 nye, og 71 som falt bort. De fleste av dem falt bort fordi kaia er grunnere, kortere eller trangere enn spillet trodde. Ni av dem mangler vei fordi målingen før tok det for gitt at en mindre båt slipper til der den største gjør det. Det holdt ikke: ved Lurøy verft kommer tråleren på 60 m inn, men ikke ut igjen, og slik var det også før kaiene ble flyttet. Fem grenser som ikke lenger gjaldt, er borte.

| Mottak som tar båten (sør, midt, nord) | Før | Nå | Med `#dybde2` |
|---|---|---|---|
| Ringnot 39 m | 45 (12, 2, 31) | 61 (18, 5, 38) | 49 |
| Autoliner 45 m | 37 (10, 1, 26) | 45 (13, 4, 28) | 33 |
| Snøkrabbe 50 m | 16 (5, 1, 10) | 13 (5, 1, 7) | 10 |
| Bunntrål 60 m | 10 (4, 1, 5) | 11 (7, 1, 3) | 8 |
| Pelagisk 75 m | 3 (1, 0, 2) | 2 (1, 0, 1) | 0 (1 fra 02.01.2027) |

- **Den største båten (75 m, 7,5 m dypgang) mistet Tromsdalen:** det er 6,5 m ved kaia i sjøkartet, og ingen kai med 8 m innen 900 m. Hun leverer fortsatt i Båtsfjord og Selje. **Med de ekte dybdene på har hun ikke noe mottak igjen.** ~~Det må løses før de slås på for spillerne.~~ **Løst 02.01.2027 (steg 146):** det er vann nok ved kaia i Båtsfjord (8,2 m); det som manglet, var at Autonav lette lenge nok etter måten å snu henne på. Hun leverer i Båtsfjord, også med de ekte dybdene på. `kaigrense.test.mjs` er rød om en båt igjen skulle stå uten mottak, verft eller drivstoff.
- Dybden ved en flyttet kai er det havfiskebåtene har der de ligger, ikke det skiffen har inne ved veggen. Den første lista brukte skiffens, og nektet dem åtte steder de kom inn til (`tests/unit/havplass.test.mjs`).

**Uten graving:** der sjøkartets dybder er med, er bassenget foran kaia, lomma ved nausta og havnevannet på 4,35 m borte, i navigasjonen og i 3D. Alle 174 mottakene som kan være hjemsted, har et naust med vei ut. 509 av 517 rorbuer ligger utenfor vinduene og er som før.

**Steder som fortsatt trenger bassenget: 2**, utstyrsbutikken og verftet i Longyearbyen. Sjøkartet er blankt der, så spillet bruker sine egne dybder og bassenget som før. Ved de andre 368 er bunnen sjøkartets. Utenfor vinduene er alt som før, også lomma ved 9 naust og 509 rorbuer.

**Autonav 2.0 med de ekte dybdene** (stengt for spillerne til den er ferdig): alle 370 stedene ut og inn med skiff, sjark, kystbåt på 21 m og den største båten stedet tar, 2 136 ruter: 0 uten vei. Seilt ut og inn ved 87 steder med skiff, sjark, kystbåt på 21 m og største båt: 643 turer, 0 treff og ingen uten vei. Før steget manglet 194 av 480 strekning × båt vei på den korte lista. Den siste feilen var i planleggeren: på Husøy ga den opp med «brua er for lav» før det mykere søket (`17c-plan.js`).

**Dagens Autonav, som spillerne bruker,** er seilt ut og inn ved de 253 flyttede stedene og Vangshamn med skiff, sjark, kystbåt på 21 m og den største båten stedet tar, uten prøvevalget:

| | Før flyttingen | Etter |
|---|---|---|
| Turer som var innom strand, land, en kai, en båt eller lignende | 239 av 1 508 | 116 av 1 510 |
| Turer uten vei eller som ikke kom fram | 6 | 3 |
| Den største båten stedet tar: innom strand, land, en kai, en båt eller lignende | 75 av 502 | 41 av 506 |
| Den største båten: uten vei eller ikke fram | 7 | 3 |

De tre er de samme i begge radene: kystbåten på 21 m ut fra Seløy (stopper ved stranda en halv kilometer ute) og ut og inn av Træna utstyrsbutikk (ingen vei, som før; hun har en grense der med de ekte dybdene). Fosnavåg ble regnet som stengt etter flyttingen: innløpet er en renne på 30–40 m som søket på 25 m-ruter ikke så. Søket prøver nå ruter på 8 m før en havn regnes som stengt (`approachPath`, `docs/systemer/autonav.md`).

**Mellom stedene** (dagens Autonav med skiffen, hvert sted til de fire nærmeste og det nærmeste av hver sort, begge veier): flyttingen åpnet noen turer og stengte andre. Dyfjord–Skjånes fant ingen vei etter at kaia i Skjånes flyttet 318 m, og fra Namsos verft til Ottersøy stoppet båten ved Rørvik. Begge er rettet samme dag, med feilene som var der fra før: 0 av 2 229 turer feiler nå (før steget 8 av 2 122). Hva som ble endret, står i «Alle handelsstedene» i `docs/systemer/autonav.md`.

**Gamle lagringer:** en båt som lå ved en flyttet kai, ligger ved den nye, og en som var underveis dit, kommer fram. Går den gamle ruta over land ved den nye kaia, settes båten i nærmeste havn med en melding, som ellers når kartet er endret (Kjøllefjord). Prøvd ved tolv steder.

**Funnet underveis:** foran en kai som sto rett på kanten av en 23 m-rute, tegnet 3D-sjøen hvitt skum i stille vær, for ruta under kaiveggen ble lest som en grunne (Træna; det samme ble rettet ved Ålesund verft i steg 142). Ruta har nå dybden like utenfor veggen. Det gjelder alle spillere.

**Vinduene** er hentet på nytt rundt de nye plassene (`sjokart-19`). `dybde-naer-land-havner.md` er skrevet på nytt fra dem: 0 steder er for grunne uten en grense.

## Forslaget

**Et fint dybdelag nær land, laget av sjøkartets egne tall, som 3D, ekkoloddet og Autonav leser likt.**

| Fase | Hva | Ferdig når |
|---|---|---|
| D1 (steg 287) | Last ned per fylke i GitHub Actions, som `dybde.yml`. Lag 5 m-ruter rundt alle havner og handelssteder (rundt 370). Legg dem i en egen release. | Avviket er målt per havn, og havner med tynt kart er listet. |
| D2 (steg 288) | La 3D, ekkoloddet, grunnstøtingen og Autonav lese laget, bak et prøvevalg. Den antatte fjæra gjelder bare der laget mangler. | Alle fire gir samme dybde på samme sted. Minne og bildetakt er målt på en telefon. |
| D3 (steg 289) | Gå gjennom kaiene som ligger for grunt: flytt til ekte kai, ellers grense for båten. Ta bort «Mudre havnene» der laget er på plass. | Alle steder har trygg vei inn for båtene de tar. |
| D4 (steg 290) | Resten av kysten i et belte langs land. | Bare hvis D1–D3 er bra på mobil. |

**Vekt:** 370 steder blir 9,8 MB på serveren (målt i 287), og en spiller henter bare dem han er i nærheten av. Resten av kysten (D4) er ikke målt.

## Valgene

**Jonas 22.12.2026 valgte A på alle tre:** «Havnene først», «Flytt til ekte kai» og «Ta bort havn for havn».

**1. Hvor først?**
- **A (anbefalt): havnene først, så resten av kysten.** Båtene møter land der, og feilen er størst innen 50 m fra land.
- B: hele kysten med en gang. Mer data og lengre ventetid før noe kan prøves.
- C: ingen nye dybder, bare grenser for båtene. Billigst, men store båter mister steder de kommer inn til på ekte.

**2. Hva gjør vi med en kai der det er for grunt på ekte?**
- **A (anbefalt): flytt kaia til nærmeste ekte kai i kartet. Finnes ingen, får båten en grense** med forklaring i kartplotteren, som i dag.
- B: bare grense. Ingen kaier flyttes.

**3. «Mudre havnene» fra 18.11?**
- **A (anbefalt): behold den til det nye laget er på plass, og ta den bort havn for havn.** Tas den bort nå, blir båter liggende fast i havner der dagens dybder er feil.
- B: behold den for alltid.

## Usikkert

- Loddene i et sjøkart er valgt for å vise grunnene, mens 50 m-modellen viser mer av gjennomsnittet. Noe av forskjellen i tabellen kommer av det.
- 439 av 1 032 lodd i tabellen er fra Ålesund, som har det tetteste kartet.
- Der kartet bare gir «0,5–10 m», er dybden usikker, og ruta sier det. Forslaget om å bruke 50 m-modellen der er forkastet etter måling («Hvor sikker» over).
- Kostnaden på mobil er ikke målt på en ekte telefon, bare med strupet prosessor («Resultatet av steg 288»).
- Kartet er ikke til navigasjon, og spillet skal si det som i dag.

## Hva planen ikke gjør

Den graver ingenting, endrer ikke kystlinja, og søker ikke om graderte data.
