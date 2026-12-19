# Steg 276 · Hva ble faktisk seilt?

Ved prøving av én kai kunne en skrivefeil gi null steder og grønne påstander om hele kysten. Sto en riktig id sammen med en feil, prøvde den bare den riktige uten å si fra. Kjøreren skal si hvilken id den ikke kjenner. Bare steder som blir valgt bort, eller bare steder som avviser alle båter, gir heller ingen seilprøve. Ugyldig utvalg gir kode 2. En gjennomført prøve med feil gir kode 1 og skriver fortsatt FEIL, som tests/run.py leser.

## Ferdig når

- Tomt eller uegnet utvalg gir FEIL. En ukjent id avvises også sammen med en gyldig id.
- En gyldig avgang er prøvd med kartpakker i den opprinnelige økta. Kontroll av planlagte rutestreker dekker begge retninger.
- Bud, de elleve parene og plotterdiagnosen beskriver hva prøvene målte. De opprinnelige tallene og forbeholdene er sporbare.
- Siste oppfølging dokumenterer målingene, systemene og leserne i #812. Testkoden er uendret siden `05968215ee32`.

## Planlagte rutestreker og seilt bane

Utseilingen og innseilingen er to simuleringer. Innseilingen starter på sjøen utenfor stedet som testes. `ALS.go` og `ALS.back` bygger `S.plan.wps` fra `draftWay` og setter siste veipunkt til målet. `ALS.sail` teller strekene der `legClear` gir avslag **før** `depart()`. Før beholdt prøven bare `overLand` fra utseilingen. Nå følger feltet også med i `inn`, og for turer med sluttstatus kreves `overLand == 0` i begge retninger. Null betyr at de planlagte strekene besto denne sjekken. Seilt spor, skrog og eventuelle senere baneendringer krever egne målinger. Rent rutesøk hopper over `ALS.sail` og gir ingen slik måling. [allesteder.py, plan og avgang](../../tests/allesteder.py#L73-L101) · [Innseiling og felt i JSON](../../tests/allesteder.py#L137-L181) · [Oppsummeringen](../../tests/allesteder.py#L298-L316)

## Slik gjentas prøven

Bruk et bygg med kartpakkene for hele kysten og `KYST_LITE=1`. Sett `KYST_DIST` til bygget om det ligger utenfor `dist-vec`. Kommandoene nedenfor kjører skriptet direkte og skriver ingen testhistorikk. Ved kjøring gjennom `tests/run.py` beskytter `KYST_NOHIST=1` historikken. Kopier `tests/out/allesteder.json` etter hver seilprøve før neste kjøring erstatter fila.

- `KYST_ALLE=ports KYST_ALLE_ID=finnsnes,ukjent python3 tests/allesteder.py` må avvise ukjent.
- `KYST_ALLE=ports KYST_ALLE_ID=finnsnes,mN411 python3 tests/allesteder.py` prøver Finnsnes og Stamsund. Kontroller både antall steder og antall ruter. Med standardvalgene skal to steder med vellykket inn- og utseiling gi fire ruter der strekene mellom veipunktene kontrolleres før avgang.
- `KYST_ALLE=ports KYST_ALLE_ID=finnsnes KYST_ALLE_ROUTE=1 python3 tests/allesteder.py` prøver å finne ruter. Den skal ikke si at båten seilte dem.

I tillegg ble det satt inn et svar med bare et utelatt sted og en kunstig planlagt rutestrek over land kun ved retur, i egne lokale prøver. Ingen spillfiler, kart eller lagringer ble endret. De lokale avgangene er stikkprøver. Registrer starttiden `h` og se etter skade i begge retninger selv når sluttstatus er `port`.

## Stamsund på arbeidsgrenen 18. desember 2026

Den opprinnelige stikkprøven i #812 oppga fire ankomster ved Finnsnes og Stamsund. Det er ikke bevart et entydig byggmerke for akkurat denne kjøringen. `4a2aad6989f0` gjelder den separate kystprøven nedenfor. En ankomst alene sier ingenting om skroget er helt.

Ny prøve med spill fra `efc20c0e4ee3`, bygg `2ac6805edc6f` (`KYST_VEC=1`, 3 087 kartpakker), Playwright 1.63.0 og Chromium. Bruk `KYST_LITE=1 KYST_SEED=1 KYST_ALLE=ports KYST_ALLE_TYPE=kyst21 KYST_ALLE_TIDE=cd KYST_ALLE_VIS=1` og velg `KYST_ALLE_ID` i tabellen. Ingen Autonav 2-bryter. `h` er spilltimer fra prøvens start. Klokka går videre mellom stedene.

| Testversjon | Utvalg | Stamsund h | Treff på utseilingen | Sluttkode |
|---|---|---:|---|---:|
| Arbeidsgrenen `efc20c0e4ee3` | `finnsnes,mN411` | 1,85 | Kai, 5,3 knop | 0 med FEIL |
| #812 `bfb0c0029c1c` | `finnsnes,mN411` | 1,93 | Kai, 5,3 knop | 1 med FEIL |
| #812 `bfb0c0029c1c` | `mN411` | 0 | Kai, 5,3 knop | 1 med FEIL |

Med `finnsnes,ukjent` på samme bygg prøvde arbeidsgrenens test bare Finnsnes og ga OK med kode 0. #812 avviste `ukjent` med FEIL og kode 2 før seilas.

Alle tre Stamsund-forsøkene registrerte skrogskade ved 68,12273° N, 13,84886° Ø på turen fra Stamsund mot Leknes verft. Sluttstatus var `port`. I #812 fikk alle fire etapper i prøveparet null utslag på rutestrekene før avgang. Skaden under seilas gir likevel rødt. `tests/run.py` fanger også den gamle prøvens FEIL-linje. Behold Stamsund som referanse for [#141](https://github.com/Grubleriet-AS/FishyBusiness-/issues/141) og arbeidet med Autonav 2.0. Disse forsøkene avgjør ikke hvordan #800 styrer.

## Ankomst og kontakt med hindringer

`KYST_ALLE=ports KYST_ALLE_ID=mM212 KYST_ALLE_H=21.17 python3 tests/allesteder.py` prøver Bud med kyst21. Den opprinnelige kjøringen med kartpakkene, frø 1 og sjøkartnull rapporterte to ankomster og null utslag fra `legClear` før avgang. Innseilingen med gammel styring hadde samtidig et treff i 2,2 knop i `inn.hits` i JSON-fila. Treffet manglet i den vanlige utskriften.

Nå viser linjene som starter med `kontakt:` sted, retning, stedets starttid i timer fra prøvens utgangspunkt (samme felt også på innseilingen), treff med fart i knop, antall registrerte fartøykollisjoner og utdrag av loggen. I Bud var utdraget først tomt. `S.log` kan miste gamle oppføringer foran. `ALS.sail` bruker nå siste kjente oppføring i stedet for den gamle lengden som startpunkt for utdraget. I den opprinnelige prøven viste utdraget «Smell i sjømerket, 2,2 knop. Skrammer i malingen.» Koden `merke` alene kan også bety en brupilar eller vindturbin. Treff ved kai omfatter også berøringer som fenderne tar. Et treff betyr ikke nødvendigvis skade.

Tallet gjelder etapper med minst én registrert kontakt. Historikken per etappe er begrenset, og tomme lister betyr null registreringer fra kildene prøven leser. Se dekningen ved banestyring nedenfor. Det gamle kravet om ankomst uten grunnstøting eller alvorlig skade står uendret. Delkjøringer skriver hver sin fil, og må vurderes sammen. Sammenlign med stedene i det aktuelle bygget før det sies at hele utvalget er dekket.

## Prøv den nye styringen uttrykkelig

Legg til `KYST_MERKE=autonav2` i Bud-prøven med et bygg som har styringen. I en akselerert prøve kunne tretti spillminutter gå før søket etter bane rakk å svare. Da tok den gamle styringen over. Mens søket pågår gir testen 250 millisekunder til hvert modellsteg på 0,25 sekund. Modellen ganger selv med spillfarten. Ved Narvik verft ga 40 millisekunder for lite tid, og prøven viste bare aktivitet på innseilingen. Spillets tidsgrense og klokka går fortsatt.

For hver tur med sluttstatus krever `KYST_MERKE=autonav2` en positiv `styrTicks`. Testen teller steg der `styrOn(S.plan)` finner en bane for gjeldende del av planen og `dynLive()` sier at båtmodellen er aktiv **før** `dynTick(0.25)`. Oppsummeringen teller turene som oppfylte dette aktivitetskravet. En stopp langs banen kan telle, og telleren viser verken hvor langt eller hvor lenge banen styrte. Rent rutesøk gir ingen styringsmåling. De opprinnelige kontrollene ved Bud ga rødt ved 0/2 og 1/2 og grønt ved 2/2. Ved Narvik verft ble 1/2 med 40 ms til 2/2 med 250 ms. Ved en framtidig kontroll av vakta kan en lokal testkopi sette `inn.styrTicks` til 0. Det skal gi rødt også når utseilingen har aktivitet. [Ventetid og teller i allesteder.py](../../tests/allesteder.py#L88-L115) · [Kravet i oppsummeringen](../../tests/allesteder.py#L298-L307)

Ved Bud tok innseilingen i den registrerte sluttprøven 8 spillminutter med Autonav 2 valgt og 11 uten. Med Autonav 2 fikk begge turene positiv `styrTicks` og ingen oppføringer i `hits` eller `clash`. Kontaktsjekken som fyller disse feltene dekker ikke banestegene. Treffet på 2,2 knop uten valget står som en faktisk registrering i den gamle styringen.

## Hva styringskoden måler

`dynTick` går videre til `dynAuto` bare hvis `styrTick` gir falsk. Når `styrTick` fører båten med `baneTick`, setter `baneTick` posisjon, kurs og fart fra kurven. Da faller den ordinære kontaktsjekken `dynContact` og `sjvTouch` i `dynAuto` bort, sammen med denne styringens grunnsjekk under bevegelse. Minuttsteget hopper også over `obsSail` og `landSail` når `styrOn` er sann. `ALS.sail` leser `b.hits` og nye sammenstøt via `SJV.nClash` og `S.clashes`. De feltene gir ingen kontaktmåling for selve banestegene. [16b-dyn.js, styringsvalg og minuttsteg](https://github.com/Grubleriet-AS/FishyBusiness-/blob/0b74349087d99ebfb0d68f7dba4345ae543f4f54/src/js/core/16b-dyn.js#L607-L627) · [Kontaktsjekk og grunnsjekk ved vanlig styring](https://github.com/Grubleriet-AS/FishyBusiness-/blob/0b74349087d99ebfb0d68f7dba4345ae543f4f54/src/js/core/16b-dyn.js#L1164-L1185) · [17b-bane.js, posisjon langs banen](https://github.com/Grubleriet-AS/FishyBusiness-/blob/0b74349087d99ebfb0d68f7dba4345ae543f4f54/src/js/core/17b-bane.js#L144-L157)

Banen har egne kontroller. `planBane` undersøker klaringen før banen tas i bruk, plotteren kan kontrollere banen på nytt før start, og `styrWatch` ser etter trafikk og blant annet is underveis. Spillets separate skrogobservatør `anvTick` kan sende `anv_hit` også ved banestyring. Verken `allesteder` eller den registrerte plotterdiagnosen viser en måleserie fra den observatøren langs seilt bane. [17d-styr.js, styring](https://github.com/Grubleriet-AS/FishyBusiness-/blob/0b74349087d99ebfb0d68f7dba4345ae543f4f54/src/js/core/17d-styr.js#L10-L25) · [Klaringskontroll før avgang](https://github.com/Grubleriet-AS/FishyBusiness-/blob/0b74349087d99ebfb0d68f7dba4345ae543f4f54/src/js/core/17d-styr.js#L101-L129) · [Vakta underveis](https://github.com/Grubleriet-AS/FishyBusiness-/blob/0b74349087d99ebfb0d68f7dba4345ae543f4f54/src/js/core/17d-styr.js#L244-L267) · [16e-anvtreff.js, separat observatør](https://github.com/Grubleriet-AS/FishyBusiness-/blob/0b74349087d99ebfb0d68f7dba4345ae543f4f54/src/js/core/16e-anvtreff.js#L19-L48)

## Elleve steder der første kjøring registrerte kontakt

Opprinnelig registrert i prøvebygg `29df7d2cdbbe` fra #800, Playwright 1.63.0 med systemets Chromium. Samme bygg, frø, dybdegrunnlag ved sjøkartnull, startinnstilling, vind og båt (kyst21) med og uten `KYST_MERKE=autonav2`. Én separat kjøring per sted og innstilling. Bruk `KYST_ALLE=ports` og sett `KYST_ALLE_ID` og `KYST_ALLE_H` etter kolonnene Id og Timer.

Alle turene i begge varianter ble rapportert framme. Med Autonav 2 valgt hadde 22/22 turer positiv `styrTicks`. Før ble kontaktresultatet oppsummert som 9 mot 0 steder. Med gammel styring var 9 av 11 steder registrert med kontakt i minst én retning. Ved Skjeberg og Træna ble det registrert null i den gjentakelsen. Med Autonav 2 valgt hadde 0 av 11 steder oppføringer i `hits` eller `clash`. Kontakten langs banen mangler måledekning, så tallene kan ikke sammenlignes som en endring i antall steder med treff.

| Sted | Id | Timer | Mål | Gammel ut/inn, min | Registrert med gammel, knop | Autonav 2 valgt ut/inn, min | Kontakt langs banen | Turer med positiv `styrTicks` |
|---|---|---|---|---|---|---|---|---|
| Havøysund | mTF70 | 5.65 | Måsøy utstyrsbutikk | 104/9 | kai 1.5 | 93/10 | Ikke målt | 2/2 |
| Ramberg | mN2350 | 20.47 | Fredvang | 24/13 | kai 0.6, kai 0 | 19/10 | Ikke målt | 2/2 |
| Bud | mM212 | 21.17 | Molde verft | 124/11 | merke 2.2 | 105/8 | Ikke målt | 2/2 |
| Narvik verft | sv848971_456929 | 188.4 | Harstad verft | 397/8 | kai 0 | 411/9 | Ikke målt | 2/2 |
| Vannvåg | mT1094 | 10.77 | Vannvåg verft | 49/7 | merke 1.8 | 50/9 | Ikke målt | 2/2 |
| Skjervøy | mT82 | 31.97 | Skjervøy verft | 32/13 | kai 2.9, kai 2.9 | 27/13 | Ikke målt | 2/2 |
| Fredvang | mN439 | 32.72 | Ramberg | 23/8 | kai 2.5, kai 0.3 | 19/10 | Ikke målt | 2/2 |
| Bøvågen | mH85 | 56.42 | Manger verft | 45/15 | merke 1.9 | 50/9 | Ikke målt | 2/2 |
| Kvitsøy | mR960 | 106.92 | Skudeneshavn | 63/12 | merke 1.8 | 64/14 | Ikke målt | 2/2 |
| Skjeberg verft | sv532088_1482291 | 179.08 | Sponvika verft | 45/8 | Ingen registrert | 45/9 | Ikke målt | 2/2 |
| Træna utstyrsbutikk | sb623865_666688 | 184.5 | Træna verft | 30/10 | Ingen registrert | 18/8 | Ikke målt | 2/2 |

Ut er turen til målet. Inn er en egen innseiling til startstedet fra sjøen, med startpunkt hentet fra utseilingen når det går. Det kan være ulikt mellom de to styringene. Samlet tok prøvene 1 050 mot 1 010 spillminutter. Fire av elleve par tok lengre tid med ny styring. Farten som står ved en kontakt er avrundet til én desimal, også når den vises som null.

Stedene ble valgt etter registrert kontakt på arbeidsgrenen i en sammenhengende kystprøve. Dette er en målrettet gjentakelse med fersk tilstand ved hvert sted. Tallene kan ikke brukes som treffrate for kysten, og ett forsøk er for lite til å bedømme fart eller regularitet generelt. Prøven går via `draftWay` og `depart`, uten spillerens trykk i plotteren. Den måler heller ikke ventetid på spillerens enhet, manuelle ruter, Hopp eller terrenget i 3D.

## Hele stedslista og plotterdiagnosen

Den røde kystprøven i [#812](https://github.com/Grubleriet-AS/FishyBusiness-/pull/812) brukte spillbygg `4a2aad6989f0` og testen fra `2dc069d01`. De 53 utslagene gjaldt planlagte returruter til naust før avgang. Det var grunnlaget for å velge de 53 sjøpunktene til den separate plotterdiagnosen. De to delresultatene fra kystprøven er historiske. Saken om kystprøven står åpen. [#141](https://github.com/Grubleriet-AS/FishyBusiness-/issues/141)

I plotterdiagnosen ble `leiaTo` og `panelRoute` brukt med kyst15 ved sjøkartnull, fra de samme sjøpunktene i hver variant. Uten Autonav 2 sperret plotteren 53 av 53 ved siste rutestrek, både på arbeidsgrenens bygg og på prøvebygget fra #800. Med Autonav 2 kunne 49 av 53 startes. Registreringen sier at `doAct` startet disse 49, at `S.plan.b2` var satt, og at modellen viste styringsaktivitet og ankomst til riktig sted og naust. Fire ruter ble avvist for kyst15. PR-en bevarer årsakene fra `planBane`, sjarkutfallene og alle 53 sjøpunktene.

Den opprinnelige registreringen oppga ingen registrerte treff, fartøykollisjoner, landkryssinger eller hjelp for de 49. Dette er fravær av rapporterte utslag. Ingen separat måling i registreringen viser kontakt, land eller grunn langs den seilte banen. Hjelpetelleren i den vanlige modellen måler dens egne inngrep, og måler ikke vakta i Autonav 2. Plotterdiagnosen brukte funksjonskall i Chromium uten 3D og undersøkte start og ankomst i dette utvalget. [03b-route.js, plan og ny sjekk ved start](https://github.com/Grubleriet-AS/FishyBusiness-/blob/0b74349087d99ebfb0d68f7dba4345ae543f4f54/src/js/ui/03b-route.js#L270-L308) · [07-guide.js, startknappen](https://github.com/Grubleriet-AS/FishyBusiness-/blob/0b74349087d99ebfb0d68f7dba4345ae543f4f54/src/js/ui/07-guide.js#L88-L116) · [08-actions.js, planen ved avgang](https://github.com/Grubleriet-AS/FishyBusiness-/blob/0b74349087d99ebfb0d68f7dba4345ae543f4f54/src/js/ui/08-actions.js#L79-L91)

## Kilder og kontroll av rettingen

Testkoden er kontrollert på `05968215ee32`, før dokumentrettingen. Styringsveien er kontrollert i koden fra [#800](https://github.com/Grubleriet-AS/FishyBusiness-/pull/800) ved `0b74349087d9` og i et lokalt bygg fra den koden med tilgjengelige kartpakker (`d58ba9761da5`). `29df7d2cdbbe` er versjonsmerket til det opprinnelige prøvebygget. Det eksakte bygget og råloggene for Bud, de elleve parene, kystprøven og plotterdiagnosen var ikke tilgjengelige i denne økta. Tallene er bevart fra den opprinnelige registreringen. Tabellens 11 rader summerer til 1 050 og 1 010 spillminutter, fire par tok lengre tid med valget på, og 22/22 teller turer med utslag på `styrTicks`. Kodekontrollen underbygger tolkningen av målene. Det ble ikke kjørt nye seilprøver ved den første dokumentrettingen (`bfb0c0029c1c`). Den senere stikkprøven i Stamsund er beskrevet ovenfor. [Byggmerket i build.mjs](../../build.mjs#L175-L179) · [Krysskontrollen av 05968215ee32](https://github.com/Grubleriet-AS/FishyBusiness-/pull/812#issuecomment-7834117885)

## Berørte systemer

- `tests/run.py` leser `FEIL`, sluttkode og sidefeil. `report_contacts` er en utskrift med oppsummering fra de samme JSON-radene. Ingen test er endret i dokumentrettingen. [Testkjøreren](../../tests/run.py#L609-L628)
- `tools/rorbu/siteout.py`, `tools/rorbu/rorbuvei.py` og `tools/steder/lukkflytt.py` leser `kind`, `id` og `why` i `allesteder.json`. `tests/kaiut.py` og `tools/autonav/benk.py` henter oppsettet før `main`. Benken bruker også `ALS.sail`, inkludert ventingen mens `b2w` pågår. [siteout.py](../../tools/rorbu/siteout.py#L69-L73) · [rorbuvei.py](../../tools/rorbu/rorbuvei.py#L103-L107) · [lukkflytt.py](../../tools/steder/lukkflytt.py#L142-L146) · [kaiut.py](../../tests/kaiut.py#L15-L18) · [benk.py](../../tools/autonav/benk.py#L65-L73) · [benk.js](../../tools/autonav/benk.js#L228)
- `tools/autonav/jakt.py` henter `SETUP`, `ONE`, `HAVNS`, `ONE_HAVN` og `NAUST` og legger observasjon rundt `ALS.sail`. Argumentene er uendret. Den samme ventingen ved `b2w` gjelder også her.
- `tools/autonav/farsjekk.py`, `tools/autonav/grenser.py`, `tools/autonav/hvorfor.py` og `tools/autonav/renner.py` henter `SETUP` fra koden før `main`. De leser ikke sluttkoden fra en kjøring av `allesteder.py`. Kildesøk og lesing bekreftet at inngangene finnes med samme navn og argumenter.
- Se [testing](../systemer/testing.md) for sluttkodene og [Autonav](../systemer/autonav.md) for klokka i testen.
