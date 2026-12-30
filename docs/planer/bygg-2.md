# Bygg 2: byggene spilleren bruker, på nytt (plan 29.12.2026)

Status: **Jonas har svart på valgene 29.12.2026 (nederst), og alt er bygd samme dag, unntatt steg 332, som ble bygd 30.12.2026 etter at #1124 var flettet (`start/332.md`).** Flettet i `c2eb8daa` (#1131) og på testadressen 30.12.2026 som versjon `847899e9ce9b`; slippet til spillerne venter på Jonas' måling (sperren øverst i `koen.md`). Hva som ble gjort og målt, står i `docs/planer/start/320.md`–`333.md`.

## Hva Jonas ba om

Jonas 29.12.2026:

> Jeg ønsker en kraftig økning i modell-kvaliteten til alle bygg som spilleren har noen med å gjøre i spillet, som da gjelder: Naustet innvendig og utvendig, fiskemottakene, Verftene, Utstyrsbutikkene, Rorbuene. Puben innvendig. Kom gjerne med flere forslag til hva som kan gjøres for å løfte den grafiske kvaliteten på spillet betraktelig

> Legg en plan før du starter å bygge

> Alt som skal bygges må være av en høy grad av realisme og gjennkjennbarhet for spilleren slik at for dem virker det som det ekte livet. Bruk gjerne bilder og vurder hele tiden ditt eget arbeid og avgjørelser underveis. Vær kritisk. Jeg tenker også at vi sikkert trenger flere modeller for de samme tingene slik at vi får litt variasjon.

> Husk også hvilke typer båter som skal bunne benytte kaiene ved de forskjellige stedene. Det er urealistisk om en 70m stor havbåt fornøyer seg til et naust eller en rorbue liksom.

## Slik er det i dag

Bildene er tatt i spillet 29.12.2026: `bygg-2/i-dag-ute.jpg`, `bygg-2/i-dag-naustet-inne.jpg`, `bygg-2/i-dag-puben.jpg` (trær, marina og skjær var slått av da bildene ute ble tatt).

| Bygg | Modeller i dag | Steder | Trekanter nær |
|---|---|---|---|
| Naustet ute | 1 | 1 per spiller | 21 914 |
| Naustet inne | 1 rom, 12 tilstander (tak, ovn, benk, vegg) | – | 9 615 |
| Rorbu | 1, i 3 farger | 527 | 11 036 |
| Fiskemottak | 3 (`a`, `b`, `c`) | 174 havner | 12 000–13 000 |
| Utstyrsbutikk | 1, og en egen på Finnsnes | 65 | 11 020 / 15 590 |
| Verft | 1 | 129 | 14 505 og løfteplattformene |
| Puben inne | 1 rom | – | 52 549 |
| Til sammenligning: kystnotbåten | | | 149 924 |

**Hvorfor det ser ut som plast:**

1. **Ingen overflater.** Hver flate har bare farge i hjørnene (`COLOR_0`): ingen treverk, bølgeblikk, rust eller betong. Det ble planlagt (F2 i `grafikk-batmodeller.md`), men aldri bygget.
2. **Ingen skygger.** Hus, kaier, båter og folk kaster ikke skygge (F3 samme sted, aldri bygget). Bare fjell og skyer gjør det (`sunV` i `view3d/01-shaders.js`).
3. **Lyset inne er bakt i hjørnene** (`ui/09b-pub.js`, `ui/09c-naust3d.js`), så skygger og gjenskinn blir utflytende flekker.
4. **For lite innhold.** Verftet er et stort, tomt dekk med en tom hall. Lyktene på naustet og rorbua lyser ikke.

### Målt mot ekte bilder

Sett mot Riksantikvarens bilder fra Henningsvær (side 4, 6, 32, 37, 58, 73 og 94–97 i forvaltningsplanen) og sjøhusveilederen fra Rogaland og Vestland (side 4 og 10):

| I virkeligheten | Hos oss i dag |
|---|---|
| Et fiskebruk er flere bygg som har vokst sammen: ulike takvinkler, tilbygg i annet materiale, lavt sløyeskur foran | Én boks |
| Kaia står på en tett rad peler med ujevn avstand, mørke og begrodde opp til flomålet | Glatt, mørk vegg med noen få stolper (mottakene). Naustet og rorbua er nærmere |
| Flasset maling, bølgeblikk og eternitt med synlig profil, rust under spiker og beslag | Én jevn farge per vegg |
| Gavl mot sjøen med lasteluke og heisebom på de gamle bryggene | Mangler |
| Vinduer fra ulike tiår om hverandre, lite fargeforskjell på tak og vegg | Like vinduer med sterke hvite rammer på mørk vegg |
| Røde blåser, trosser, nøter, kar og snø måkt i hauger på vått tredekke | Ryddig og nesten tomt |
| Husene står tett, skulder ved skulder langs kaia | Ett bygg alene på en flat plate |
| Rorbua står rett på berget, med pælet kai ut i sjøen | Riktig grep, men berget rundt er en flat stripe |

### Feil i dag som også handler om troverdighet

- **Utseendet på mottakene er tilfeldig** (`'abc'[hv % 3]` i `core/06b-coastports.js`). Myre, det største i spillet (17 900 tonn i året), vises som det lille gamle bruket. Tolv steder under 100 tonn har den store fabrikken.
- **Alle mottak har samme 55 m kai.** 17 mottak tar imot båter på 50 m eller mer. Den største båten (75 m) stikker 15 m ut forbi enden av kaia i Senjahopen, Båtsfjord og Selje; frysetråleren (60 m) stikker 8 m ut på Melbu.
- **Alle 129 verft er samme 120 m storverft** med løft for 75 m. Etter kaiene som er der på ekte, hadde 17 av dem hatt plass til en så stor båt.

## Hvilke båter ligger hvor

Regelen for naust og rorbu finnes alt: **båter over 15 m slipper ikke til** (`SITE_MAXLEN` i `core/07-harbours.js`, Jonas 13.11.2026). Den beholdes. Det nye er at bygget og kaia skal se ut som det båtene der tilsier.

| Sted | Hvem i dag | Hva spilleren ser i dag | Planen |
|---|---|---|---|
| Naustet, rorbua | Opp til 15 m | Trekai på 14–16 m | Samme regel. Bygges for sjark og kystbåt, og ser liten ut |
| Fiskemottak, lite (under 1 000 t) | Alle kystbåter, til 21 m | 55 m kai, tilfeldig bygg | Gammelt eller lite bruk, pælet trekai |
| Fiskemottak, middels | Kystbåtene, og de havbåtene den ekte kaia tar (lengde og dybde) | 55 m kai, tilfeldig bygg | Kystnotbåten (39 m) og autolineren (45 m) får plass på 55 m |
| Fiskemottak, stort (17 steder) | Også 50, 60 og 75 m etter den ekte kaia | 55 m kai, skipet stikker ut | Fabrikk med lang, dyp kai som rommer hele skipet |
| Utstyrsbutikk | Kystbåtene. Havbåtene slipper ikke til (liggeplassen er 24 m) | 55 m betongkai | Samme regel, mindre og mer butikklik kai |
| Småbåtverft | – (finnes ikke) | 120 m storverft overalt | Båter **opp til 21 m** (Jonas 29.12.2026). To utseender: gammelt båtbyggeri med slipp, og nytt verksted med båtheis |
| Storbåtverft | Alle, der det er plass til å snu | 120 m storverft | Alle båter, også havbåtene. Stort verft med skipsløft |

## Slik sikrer jeg at det blir ekte

Dette gjelder hver modell, og økta kan ikke hoppe over det:

1. **Bilder først.** Minst seks ekte bilder av bygningstypen, fra ulike deler av kysten, i ulikt vær. Ut av dem lages en liste på 8–10 **kjennetegn** med mål (for eksempel «peler 25–30 cm tykke, begrodd opp til flomålet»). Bildene legges ikke i repoet, bare lista, målene og kildene. Ingen ekte firmanavn eller logoer, og ingen kopi av ett bestemt bygg.
2. **Ekte overflater.** Treverk, bølgeblikk, eternitt, betong og asfalt hentes fra fotograferte teksturer som er frigitt til all bruk (Poly Haven, lisensen CC0; sjekket 29.12.2026).
3. **Målestokk.** En mann på 1,8 m, en dør på 2,1 m og båten som hører til, står alltid i kontrollbildet.
4. **Blindprøve.** En fersk agent som ikke har bygget modellen, får skjermbildet uten forklaring og svarer på hva bygget er, hvor i Norge, hvor gammelt og hva som avslører at det er et spill. Svarer den feil på hva det er, er modellen ikke ferdig.
5. **Karakter mot bildene,** 1–5 på form, materialer, slitasje, målestokk, rot og bruk, lys. Under 4 på ett punkt: gjøres om. Etter to forsøk på samme punkt endres framgangsmåten, ikke tallene.
6. **Sett der spilleren ser det:** fra båten på 15 og 60 m og fra kaia, stående og liggende, på laveste og høy grafikk, dag, kveld og snø.
7. **Jonas sist,** på nettbrettet.

## Løsningen

**Utvendig**
- Hver flate får et materiale. Fargen kommer fortsatt fra modellen, så rød, hvit og okergul rorbu og snø på taket virker som før; teksturen legger på årer, profil, slitasje og glans. Ett oppslag per bildepunkt, så det også går på laveste nivå.
- Tre utgaver av hver modell: fin nær (rundt 60 000–100 000 trekanter), dagens nivå i mellom, enkel langt unna. Den fine lastes først etter at 3D-bildet er oppe, så oppstarten ikke blir tregere.
- Eget skyggeprogram med reserve: vil ikke enheten ha det, vises dagens utseende (noen Adreno- og Windows-maskiner nekter nye skyggeprogrammer).

**Innvendig**
- Spilleren står på ett fast punkt i både naustet og puben (ett ekstra ved pokerbordet). Da kan hele rommets lys regnes ut på forhånd i filmkvalitet, sett akkurat derfra: ekte skygger, gjenskinn i glass og messing, lys fra peisen. Telefonen viser bare resultatet, omtrent like lett som i dag.
- Folk, lykkehjul, skilt og pynt er fortsatt egne ting oppå. Flakkingen fra peisen beholdes.
- Lyset lagres for seg og treverket som tekstur, ellers blir bildet uskarpt på nettbrettet.

**Variasjon uten å tegne alt om igjen**
- Et byggesett (`tools/harbour/byggkit.py`, ny): vegger, vinduer, dører, tak, peler, lasteluker, tilbygg. Modellene settes sammen av delene.
- Hvilket bygg et sted får, bestemmes av stedet: mengden fisk, kaia og landsdelen. Oppå det farge, speilvending, slitasje og rot på kaia. To nabosteder får aldri samme utgave.

| Bygg | I dag | Etter |
|---|---|---|
| Fiskemottak | 3 | 6: gammelt lite bruk, nytt lite, gammelt middels, nytt middels, filetfabrikk, stort anlegg med lang kai |
| Verft | 1 | 3: småbåtverft med slipp, småbåtverft med båtheis, storbåtverft med skipsløft |
| Utstyrsbutikk | 1 (+ Finnsnes) | 3: gammel handelsbrygge, moderne hall, butikk i sjøhus (+ Finnsnes) |
| Rorbu | 1 i 3 farger | 4: enkel rorbu, dobbel rorbu, gammel med torvtak, sjøhus i to etasjer, i 3–5 farger |
| Naustet | 1 | 1 svært god, med tre utvendige utgaver etter landsdel til slutt |
| Puben | 1 | 1 svært god |

## Fasene

Hver fase er ett steg i køen. Jonas valgte alt uten stopp (valg 1 C), så kontrollene i «Slik sikrer jeg at det blir ekte» er det som stopper en modell som ikke er god nok, ikke Jonas.

**B0. Grunnlaget.** Overflatene, skyggeprogrammet for bygg med reserve, byggesettet, og måling av dagens bildetid.
- Filer: `tools/harbour/byggkit.py` og `src/js/view3d/07b-byggflater.js` (nye), malen, `COVER` i `tests/run.py`. Tester: `gfxtest`, `sitetest`, ny `byggflatetest`.
- Ferdig når: en prøvevegg i tre, blikk og betong er godkjent mot foto (minst 4 av 5); laveste nivå er ikke mer enn 5 % tregere på A52s; reserven er sett virke.

**B1. Piloten: naustet ute og inne.** Det første hver nye spiller ser.
- Filer: `naust.py`, `naustinne.py`, `09c-naust3d.js`, `view3d/03-berths-naust.js`. Tester: `sitetest`, `naust3dtest`, `tutnaust`, `oppstart`-budsjettet.
- Ferdig når: alle kjennetegnene er på plass; blindprøven sier «naust, Norge»; alle 12 utgavene av rommet virker; ventetiden før rommet vises er ikke lengre enn i dag.

**B2. Riktig mottak på riktig sted.** Liten: dagens tre bygg fordeles etter mengde fisk og kai i stedet for tilfeldig.
- Filer: `core/06b-coastports.js`. Leses også av `07-harbour-unit.js`, skiltene (samarbeidsskilt henger på utseendet), `looktest`, `kaiflytt.py`.
- Ferdig når: Myre har det største bygget, ingen steder under 100 tonn har fabrikken, og Lofoten, Vestlandet og Finnmark er sett i bilder.

**B3. Små og middels mottak:** fire modeller. Kran, liggeplass og bunkring står der de står. Tester: `coast3d`, `unittest`, `sitetest`.

**B4. De 17 store mottakene:** filetfabrikken og anlegget med lang kai.
- Rører kjernen (kaias mål i `core/01-world.js`), så innseilingen for havbåtene måles på nytt på alle 17. Kan ikke stedet ha lengre kai, blir den kort og havbåten sendes til neste.
- Ferdig når: ingen båt stikker ut forbi kaia den ligger ved, sjekket av en test over alle mottak og båter; Autonav kommer inn og ut.

**B5. Verftene:** småbåtverft og storbåtverft, slippen med vogn og skinner, båtheis, verksted man ser inn i, stillas, propeller, paller.
- **Regelen:** småbåtverftet tar båter opp til 21 m, storbåtverftet tar alle. Den ekte kaia avgjør hva stedet er: 41 av 129 verft har kai nok til autolineren (45 m) i dag. Er det for langt mellom storbåtverftene for en havbåt, blir det nærmeste stort nok gjort til storbåtverft. En båt over 21 m som ligger ved et sted som blir småbåtverft, flyttes til nærmeste verft som tar henne, som ved 15 m-grensen for rorbuene; det rører lagringen, så den delen venter på Jonas' klikk.
- **Spilleren skal skjønne forskjellen uten å lese en regel** (Jonas: «Da må det gjøres mer intuitivt hva som er småbåtverft og hva som er storbåterft for spillerne»): 1) navnet: «Kopervik småbåtverft», «Harstad storbåtverft», på kartet, i ruta, i appene og på skiltet på bygget; 2) to ulike kartikoner, en liten båt på slipp og et skip i løft; 3) linja «Tar båter opp til 21 m» eller «Tar alle båter» der stedet åpnes; 4) er din egen båt for stor, er stedet tonet ned på kartet, grunnen står der, og ett trykk setter kurs mot nærmeste storbåtverft; 5) selve bygget: slipp og sjarker mot skipsløft og skip.
- Tester: `yardtest`, `stedertest`, `shoptest`, ny enhetstest for hvem som slipper til hvor.

**B6. Utstyrsbutikkene.** Tester: `shoptest`, `looktest`, `unittest`.

**B7. Rorbuene.** Tester: `rorbutest`, `sitetest`.

**B8. Puben.** Tester: `pubtest`, `pubfolk2`, pokertestene.

**L1. Skygger** fra hus, kaier, båter og folk (forslag 1). Bygges rett etter naustet, siden det løfter alt som kommer etter.

**L2. Husene i bygda og bakken rundt havna** (forslag 3).

**L3. Liv i havna** (forslag 5).

**L4. Overflatene på båtene** (forslag 6). Startmeldingen: `start/332.md`.

**L5. Kai og båt speilet i sjøen** på høy grafikk (forslag 7).

Hver fase får før- og etterbilder, bildetid på Pad 3 og A52s, prøve på minst tre steder (sør, midt, nord) og patchnotat.

## Flere forslag til å løfte grafikken

Ordnet etter hvor mye jeg tror spillerne merker det:

1. **Skygger fra hus, kaier, båter og folk.** Det som får ting til å stå på bakken i stedet for å sveve. Ekte skygger på høy grafikk, en enkel, billig skygge på laveste.
2. **Lettere sjø på iPad og iPhone.** Rundt 59 % av målingene fra spillerne siste uke er på laveste nivå, og iPhone og iPad er 37 % av alle og ligger nesten alltid der. Sjøen er det dyreste i bildet. Blir den billigere, får de et bedre nivå uten å bytte telefon.
3. **Husene i bygda og bakken rundt havna.** De samme overflatene på husene bak kaia, og grus, asfalt, gress og fjære i stedet for en flat stripe.
4. **Kveld og natt:** lykter som lyser, varme vinduer, gjenskinn i vått dekke.
5. **Liv i havna:** røyk fra piper, tau og flagg som rører seg, måker på mønet, tørrfisk på hjell om våren.
6. **De samme overflatene på båtene,** når båtarbeidet i PR #1124 er ferdig.
7. **Kai og båt speilet i sjøen** på høy grafikk. Vakrest i stille vær, men mest risiko på enkelte Android-brett.

## Valgene (besvart av Jonas 29.12.2026)

1. **Hva bygges først?** C: alt uten stopp. (Anbefalt var A, stopp etter naustet.)
2. **Hvor mye variasjon?** A: 6 mottak, 3 verft, 3 butikker og 4 rorbuer.
3. **Skal størrelsen på verftet bestemme hvem som kan bruke det?** A, med Jonas' ord: «A, alle opp til 21m. Da må det gjøres mer intuitivt hva som er småbåtverft og hva som er storbåterft for spillerne også slik at dette blir forståelig.»
4. **Hvilke andre forslag skal med?** 1, 3, 5, 6 og 7. Forslag 2 (lettere sjø på iPad og iPhone) og 4 (kveld og natt) er ikke med.

## Status per steg

| Steg | Hva | Status |
|---|---|---|
| 320 | B0 Overflatene og byggesettet | bygd 29.12.2026 |
| 321 | B1 Naustet ute og inne | bygd 29.12.2026 |
| 322 | L1 Skygger | bygd 29.12.2026 |
| 323 | B2 Riktig mottak på riktig sted | bygd 29.12.2026 |
| 324 | B3 Små og middels mottak | bygd 29.12.2026 (dokumentet er `start/323.md`) |
| 325 | B4 De store mottakene | bygd 29.12.2026 (13 steder, ikke 17: de som etter kairegelen tar imot tråleren eller ringnotbåten) |
| 326 | B5 Småbåtverft og storbåtverft | bygd 29.12.2026 |
| 327 | B6 Utstyrsbutikkene | bygd 29.12.2026 |
| 328 | B7 Rorbuene | bygd 29.12.2026, og 36 av 517 flyttet bort fra stup eller fjærer uten plass |
| 329 | B8 Puben | bygd 29.12.2026 |
| 330 | L2 Husene i bygda og bakken | bygd 29.12.2026 |
| 331 | L3 Liv i havna | bygd 29.12.2026 |
| 332 | L4 Overflatene på båtene | ferdig 30.12.2026: stål på de seks skipene som hadde glatte sider; småbåtene hadde det fra #1124 (`start/332.md`) |
| 333 | L5 Speil i sjøen | bygd 29.12.2026 |

**Leveringen (Jonas 30.12.2026, med spørsmålsverktøyet):** ny kontroll fra Codex etter to nei («Ja, kontroller på nytt»), inn på testadressen når Codex sier ja («Ja, til testadressen»), og byggene før #1130, som rører to av de samme filene («Byggene først»; et unntak denne ene gangen). Slippet til spillerne venter på et eget ja etter at han har målt på Android-telefonen (`docs/spill-dette/bygg-2.md`, punkt 5).

## Det som var usikkert, og hva svaret ble

- **Nedlastingen** ble mindre enn anslått: bildene av rommene er 2,6 MB for puben og 4,1 MB for naustet i alle tilstandene (en spiller henter bare sin egen), byggene 0,7–5,2 MB hver, og alt hentes først ved stedet. Det starten henter, er innenfor budsjettet (`start/320.md`).
- **Lyset inne** tok rundt to timer å regne ut for hvert rom. En liten rettelse tar et par minutter (`pubrom.py flekk`).
- **Kaia ved de store mottakene:** 13 steder har fått 76,8 m kai, og `benk.py` kjørte 108 turer ut og inn der uten berøring (`start/325.md`).
- **Bildetiden på en ekte telefon er ikke målt.** Skyggene og speilet prøver seg selv på enheten og slår seg av når de koster for mye.
- **Ikke prøvd på iPhone.** Svaret der kommer fra feillista fra spillerne (`tools/feedback/agent.py tech`).
- Med de ekte dybdene slått på har 75-meteren ingen mottak igjen (`dybde-naer-land.md`). Det løses ikke her.

## Det planen ikke gjør

- Ingen nye handelssteder, og ingen endring i priser eller hva man kan kjøpe.
- Ingen fri gange inne i naustet eller puben.
- Rører ikke filene PR #1124 (båtene) eller steg 121 (`deckcrew.js`, `08-plants.js`) eier.

## Kilder

- Riksantikvaren: [Forvaltningsplan for kulturmiljøfredning i Henningsvær, 2022](https://riksantikvaren.no/content/uploads/2022/12/Forvaltningsplan-for-Henningsvaer-2022.pdf) (byggeskikk, kai, farger, side 94–97)
- Rogaland og Vestland fylkeskommuner: [Veileder for sjøbruksbygninger, forhåndsvisning](https://www.rogfk.no/_f/p1/ia565e7d7-4e99-4810-a310-95dd707fedbb/forhandsvisning-veileder-for-sjobruksbygninger.pdf)
- [Poly Haven, lisensen for teksturene](https://polyhaven.com/license)
- Mengde fisk og kailengde: Fiskeridirektoratets register i `src/data/mottak.json`; verft og butikker i `src/data/steder.json`. Spillernes enheter: `tools/feedback/agent.py tech`, siste sju dager.
