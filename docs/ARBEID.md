# Hva gjenstår i Det Store Blå?

Gjennomgang 31. desember 2026. Bruk denne siden for å velge arbeid. Åpne kilden på raden for detaljer, filer, tidligere valg og vilkår. Nye hendelser etter gjennomgangen finnes i kildene. Den automatiske køen er fortsatt satt på pause.

## Start her

1. Sjekk [tap av fremdrift ved bytte av enhet](https://github.com/Grubleriet-AS/FishyBusiness-/issues/604), [kjøp på verftet](https://github.com/Grubleriet-AS/FishyBusiness-/issues/583) og risikoen for gjentatte trekk i D4-1b. Se etter nye treff etter siste slipp før gamle feil tas opp igjen.
2. Gå gjennom [krasj og heng](https://github.com/Grubleriet-AS/FishyBusiness-/issues?q=is%3Aissue+is%3Aopen+%28krasj+OR+heng%29), første ti minutter og målinger på mobil. Behold ulike plattformer og feilspor under samme tema.
3. Før ny prøve av [tråleren](spill-dette/32a.md) må testdataene kontrolleres. Det står 36 tillatelser i test og 35 i produksjon. Prisgrensen for snabeluer mangler i test. Selve turen og iPhone står fortsatt åpne.

## Arbeid som ligger utenfor køtabellen

| Plan | Arbeid | Status | Hva står igjen? |
|---|---|---|---|
| [D4-1b](planer/start/D4-1b.md) | Hindre at én båt stopper flåten eller gir dobbelt trekk | Avhengig | Punkt 4 venter på at [#1188](https://github.com/Grubleriet-AS/FishyBusiness-/pull/1188) frigir 05-vessels.js. Gjenskap feilen med fem båter, sjekk at de andre går videre, og kontroller saldoen ved nytt forsøk. Sammenlign netto per båt og redskap, vis avvik over 10 % og kontroller S9 i steg 267. |
| [D4-1c](planer/driftsplan-4.md) | Måle ventetid når spilleren kommer tilbake | Avhengig | Etter 1b. Mål på telefon etter én natt og 56 timer. Målene er under 3 sekunder etter natta og under 5, 8, 15 og 30 sekunder med 1, 2, 5 og 10 båter etter 56 timer. |
| [344](https://github.com/Grubleriet-AS/FishyBusiness-/pull/1199) | Fiskeguiden og Håndboka | Pågår | Følg [#1199](https://github.com/Grubleriet-AS/FishyBusiness-/pull/1199) og kontroller arter, sesonger og redskap mot reglene i spillet. |
| [345](https://github.com/Grubleriet-AS/FishyBusiness-/pull/1209) | Lagring per kyst | Pågår | Kontroller eldre lagringer og flere kyster i #1209. Jonas må godkjenne før fletting. Bekreft også at dybdejobben for Skottland har publisert hele datasettet før bruk. |

D4-1b punkt 1–3 og 5–7 er dokumentert rettet. D4-2 til D4-7 er senere forslag. Steg 343 er flettet i tre deler ([#1191](https://github.com/Grubleriet-AS/FishyBusiness-/pull/1191), [#1192](https://github.com/Grubleriet-AS/FishyBusiness-/pull/1192) og [#1200](https://github.com/Grubleriet-AS/FishyBusiness-/pull/1200)). Fletting til arbeidsgrenen sier ingenting om dato for slipp.

## Arbeidskøen etter gjennomgangen

49 av 60 kandidater trenger fortsatt oppfølging. «Neste» betyr at den kjente sperren er borte, eller at forberedelser kan begynne. Sjekk alltid filene og andre økter først. «Avklar» omfatter eldre oppføringer som kan ha mistet sin betydning etter lanseringen. [Køen med historikk og filfordeling](planer/koen.md) har 267 rader ved opptellingen.

### Neste arbeid (6)

| Steg | Oppgave | Neste handling |
|---|---|---|
| [160](https://github.com/Grubleriet-AS/FishyBusiness-/blob/76894c07b6ed9eaf8d3e0646f0dd5c197f68f844/docs/planer/koen.md#L90) | Melde fangst per art | 159 er levert. Kontroller avvik per art, også krabbe, snøkrabbe og blåkveite. |
| [188](https://github.com/Grubleriet-AS/FishyBusiness-/blob/76894c07b6ed9eaf8d3e0646f0dd5c197f68f844/docs/planer/koen.md#L113) | Finjustere utseendet på detaljkartet | Undersøk overganger snø, berg og høstfarger på nettbrettet. |
| [32d](https://github.com/Grubleriet-AS/FishyBusiness-/blob/76894c07b6ed9eaf8d3e0646f0dd5c197f68f844/docs/planer/koen.md#L184) | Modeller av tråleren og utstyret | 32a er bygd. Modellene kan lages parallelt når båtfilene er ledige. |
| [267](https://github.com/Grubleriet-AS/FishyBusiness-/blob/76894c07b6ed9eaf8d3e0646f0dd5c197f68f844/docs/planer/koen.md#L274) | Lik fangst på tvers av enheter | Været er rettet i [#1205](https://github.com/Grubleriet-AS/FishyBusiness-/pull/1205). Følg [#1112](https://github.com/Grubleriet-AS/FishyBusiness-/issues/1112) og D4-1b. Gjenta S9 i 30 timer med åpent og lukket spill. Sammenlign fangst, vei og lineretning. |
| [264](https://github.com/Grubleriet-AS/FishyBusiness-/blob/76894c07b6ed9eaf8d3e0646f0dd5c197f68f844/docs/planer/koen.md#L278) | Driftsstatus øverst i admin | 258 er ferdig. Skriv startmelding for lagring, kjøp, krasj og oppstart. |
| [280](https://github.com/Grubleriet-AS/FishyBusiness-/blob/76894c07b6ed9eaf8d3e0646f0dd5c197f68f844/docs/planer/koen.md#L294) | Kjøp og visning av snurrevad | 143 er levert. Kontroller de to båtene, kast og innhiving i admin. Hold funksjonen skjult. |

### Sjekk pågående endringsforslag (2)

| Steg | Oppgave | Neste handling |
|---|---|---|
| [145](https://github.com/Grubleriet-AS/FishyBusiness-/blob/76894c07b6ed9eaf8d3e0646f0dd5c197f68f844/docs/planer/koen.md#L77) | Autonav 2.0 og trafikken | Følg [#1188](https://github.com/Grubleriet-AS/FishyBusiness-/pull/1188). Kontroller hindringer, vikeplikt, redning og ny klokke for Hopp. |
| [263](https://github.com/Grubleriet-AS/FishyBusiness-/blob/76894c07b6ed9eaf8d3e0646f0dd5c197f68f844/docs/planer/koen.md#L277) | Varsler om automatiseringen i dagsmeldingen | Se utkast [#779](https://github.com/Grubleriet-AS/FishyBusiness-/pull/779) før videre arbeid. Kontroller tilbakerulling ved null økter. |

### Mål før neste valg (3)

| Steg | Oppgave | Neste handling |
|---|---|---|
| [157](https://github.com/Grubleriet-AS/FishyBusiness-/blob/76894c07b6ed9eaf8d3e0646f0dd5c197f68f844/docs/planer/koen.md#L65) | Måle salget under Black Week | 156 er levert. Sammenlign 27.–30.11 med dagene før, også nye betalende, gavene etter sju døgn og utløpte kjøp. |
| [163](https://github.com/Grubleriet-AS/FishyBusiness-/blob/76894c07b6ed9eaf8d3e0646f0dd5c197f68f844/docs/planer/koen.md#L93) | Måle vederlag og inndragning | 162 er levert. Vis ukebeløp og andel inndragninger uten vederlag i admin. |
| [255](https://github.com/Grubleriet-AS/FishyBusiness-/blob/76894c07b6ed9eaf8d3e0646f0dd5c197f68f844/docs/planer/koen.md#L266) | Første uke og sløying etter første tur | Bekreft at 254 er ute og les minst 3–4 døgn med tall fra Brevet før endringen. |

### Jonas må se, velge eller godkjenne (15)

| Steg | Oppgave | Neste handling |
|---|---|---|
| [141b](https://github.com/Grubleriet-AS/FishyBusiness-/blob/76894c07b6ed9eaf8d3e0646f0dd5c197f68f844/docs/planer/koen.md#L69) | Seilingshøyde under bruer | Se tabellen over båt og bru før ekte høyder slås på. |
| [290](https://github.com/Grubleriet-AS/FishyBusiness-/blob/76894c07b6ed9eaf8d3e0646f0dd5c197f68f844/docs/planer/koen.md#L75) | Utvide dybdedata langs kysten etter måling på mobil | Mål 287–289 på mobil eller nettbrett før området utvides. Se ark 288. |
| [174](https://github.com/Grubleriet-AS/FishyBusiness-/blob/76894c07b6ed9eaf8d3e0646f0dd5c197f68f844/docs/planer/koen.md#L99) | Beregne bunntype fra dybde og kart | Avklar anslaget der kart mangler og nettverkstilgang til NGU. |
| [232](https://github.com/Grubleriet-AS/FishyBusiness-/blob/76894c07b6ed9eaf8d3e0646f0dd5c197f68f844/docs/planer/koen.md#L163) | Varemerke, domene og betalingsoppsett for The Cold Blue | Sjekk varemerke, domene, WorkOS, Managed Payments og regnskap. Se også [#637](https://github.com/Grubleriet-AS/FishyBusiness-/pull/637). |
| [33c](https://github.com/Grubleriet-AS/FishyBusiness-/blob/76894c07b6ed9eaf8d3e0646f0dd5c197f68f844/docs/planer/koen.md#L179) | Detaljkart langs hele kysten | Mål ved Finnsnes mot 71 bilder/s. Én kartjobb om gangen. Se ark 33b. |
| [32b](https://github.com/Grubleriet-AS/FishyBusiness-/blob/76894c07b6ed9eaf8d3e0646f0dd5c197f68f844/docs/planer/koen.md#L182) | Driften om bord på tråleren | Kontroller testdata i 32a. Fabrikk, priser, lott, lossing og to mottak gjenstår. Jonas godkjenner åpning. |
| [37](https://github.com/Grubleriet-AS/FishyBusiness-/blob/76894c07b6ed9eaf8d3e0646f0dd5c197f68f844/docs/planer/koen.md#L189) | Skipsfart fra AIS-data | Avklar tilgang til Kystverket og henting av AIS før arbeidet med skipsfarten. |
| [43](https://github.com/Grubleriet-AS/FishyBusiness-/blob/76894c07b6ed9eaf8d3e0646f0dd5c197f68f844/docs/planer/koen.md#L192) | Måle og vurdere sjø og brottsjø | Se sjø, glitter og brottsjø i ark 43. Følg opp B5. |
| [47](https://github.com/Grubleriet-AS/FishyBusiness-/blob/76894c07b6ed9eaf8d3e0646f0dd5c197f68f844/docs/planer/koen.md#L196) | Belastningstest med 500 spillere | Lokalt relé er målt med 500 og 2 000. Avklar egen nattmåling av Supabase og admin. |
| [72](https://github.com/Grubleriet-AS/FishyBusiness-/blob/76894c07b6ed9eaf8d3e0646f0dd5c197f68f844/docs/planer/koen.md#L211) | Kontroll av betaling og avgifter | Avstem Stripe-kontoen, MVA og non-Union OSS med faktisk drift. |
| [125b](https://github.com/Grubleriet-AS/FishyBusiness-/blob/76894c07b6ed9eaf8d3e0646f0dd5c197f68f844/docs/planer/koen.md#L239) | Arbeidsplasser og bevegelser på dekk | Se kassene og halerens bevegelse til siden i ark 125 punkt 14. |
| [135](https://github.com/Grubleriet-AS/FishyBusiness-/blob/76894c07b6ed9eaf8d3e0646f0dd5c197f68f844/docs/planer/koen.md#L244) | Måle ytelsen når mannskapet tegnes | Avvent klarsignal. Sammenlign tiden med og uten folk. |
| [128](https://github.com/Grubleriet-AS/FishyBusiness-/blob/76894c07b6ed9eaf8d3e0646f0dd5c197f68f844/docs/planer/koen.md#L246) | Betaling inne i spillet | Avstem mot 127 og dagens kasse. Ekte penger krever egen gjennomgang. |
| [297](https://github.com/Grubleriet-AS/FishyBusiness-/blob/76894c07b6ed9eaf8d3e0646f0dd5c197f68f844/docs/planer/koen.md#L302) | Varsel ved grunn, kai og andre båter | Prøv styringen i 294 før varsel og reaksjon på hele skroget endres. |
| [299](https://github.com/Grubleriet-AS/FishyBusiness-/blob/76894c07b6ed9eaf8d3e0646f0dd5c197f68f844/docs/planer/koen.md#L304) | Prøve førsteperson på havsjarken | Prøven er bygd i [#1070](https://github.com/Grubleriet-AS/FishyBusiness-/pull/1070). Prøv havsjarken på nettbrettet i admin. |

### Sjekk mot dagens spill (9)

| Steg | Oppgave | Neste handling |
|---|---|---|
| [73](https://github.com/Grubleriet-AS/FishyBusiness-/blob/76894c07b6ed9eaf8d3e0646f0dd5c197f68f844/docs/planer/koen.md#L212) | Sluttkontroll før lansering | Lanseringsgrensen er opphevet. Behold bare kontroller som fortsatt er relevante i drift. |
| [110](https://github.com/Grubleriet-AS/FishyBusiness-/blob/76894c07b6ed9eaf8d3e0646f0dd5c197f68f844/docs/planer/koen.md#L222) | Nye malingsdesign og plassering av logo | Sjekk hvilke design og logovalg som fortsatt mangler. Bekreft pris og butikkvalg. |
| [111](https://github.com/Grubleriet-AS/FishyBusiness-/blob/76894c07b6ed9eaf8d3e0646f0dd5c197f68f844/docs/planer/koen.md#L223) | Skipsfløyta | Avklar restarbeid og pris. Skriv startmelding fra planen. |
| [112](https://github.com/Grubleriet-AS/FishyBusiness-/blob/76894c07b6ed9eaf8d3e0646f0dd5c197f68f844/docs/planer/koen.md#L224) | Fendere og bunnstoff for spillkroner | Kontroller hva som allerede finnes for spillkroner. |
| [113](https://github.com/Grubleriet-AS/FishyBusiness-/blob/76894c07b6ed9eaf8d3e0646f0dd5c197f68f844/docs/planer/koen.md#L225) | Før- og etterbilde fra Malerverkstedet | Sjekk deling fra verkstedet før ny startmelding. |
| [114](https://github.com/Grubleriet-AS/FishyBusiness-/blob/76894c07b6ed9eaf8d3e0646f0dd5c197f68f844/docs/planer/koen.md#L226) | Design og fløyte som kan opptjenes | Sjekk hva spilleren allerede kan tjene opp. |
| [115](https://github.com/Grubleriet-AS/FishyBusiness-/blob/76894c07b6ed9eaf8d3e0646f0dd5c197f68f844/docs/planer/koen.md#L227) | Kystfiskerpakken | Sjekk innhold og pris mot butikken før noe bestilles. |
| [119](https://github.com/Grubleriet-AS/FishyBusiness-/blob/76894c07b6ed9eaf8d3e0646f0dd5c197f68f844/docs/planer/koen.md#L232) | Ukepremier i kappløpet | Kontroller synlighet og premier mot det som er i drift. |
| [121](https://github.com/Grubleriet-AS/FishyBusiness-/blob/76894c07b6ed9eaf8d3e0646f0dd5c197f68f844/docs/planer/koen.md#L234) | Mannskapets gange på dekk | Kontroller gammel økt og det som er bygd. Fordel mannskapet på dørene og prøv tolv på snøkrabbebåten. |

### Venter på andre steg (14)

| Steg | Oppgave | Neste handling |
|---|---|---|
| [146](https://github.com/Grubleriet-AS/FishyBusiness-/blob/76894c07b6ed9eaf8d3e0646f0dd5c197f68f844/docs/planer/koen.md#L78) | Bytte til ny Autonav og slippe den til spillerne | Etter 145 og fem krav i valg 13. Test, få godkjenning og åpne trinnvis med 10, 50 og 100 %. |
| [147](https://github.com/Grubleriet-AS/FishyBusiness-/blob/76894c07b6ed9eaf8d3e0646f0dd5c197f68f844/docs/planer/koen.md#L79) | Fjerne gammel Autonav | To uker uten treff etter 146 før den gamle rutingen tas ut. |
| [32c](https://github.com/Grubleriet-AS/FishyBusiness-/blob/76894c07b6ed9eaf8d3e0646f0dd5c197f68f844/docs/planer/koen.md#L183) | Trål i driftsplanen | Etter 32b. Ta med stengte felt, småfisk og kvotebudsjett. |
| [32e](https://github.com/Grubleriet-AS/FishyBusiness-/blob/76894c07b6ed9eaf8d3e0646f0dd5c197f68f844/docs/planer/koen.md#L185) | Animasjoner av trålfisket | Etter 32d og 32b. Knytt skyting, slep, hal og lossing til båten. |
| [32f](https://github.com/Grubleriet-AS/FishyBusiness-/blob/76894c07b6ed9eaf8d3e0646f0dd5c197f68f844/docs/planer/koen.md#L186) | Kystvaktkontroll og test av hele trålturen | Etter 32c og 32e. Prøv havkontrollen og hele turen. |
| [38](https://github.com/Grubleriet-AS/FishyBusiness-/blob/76894c07b6ed9eaf8d3e0646f0dd5c197f68f844/docs/planer/koen.md#L190) | Fritidsbåter om sommeren | Etter 37. Kontroller at sesong og sjøtrafikk passer sammen. |
| [52](https://github.com/Grubleriet-AS/FishyBusiness-/blob/76894c07b6ed9eaf8d3e0646f0dd5c197f68f844/docs/planer/koen.md#L199) | Videre arbeid med havfiske og spilltest | Etter 32a–f. Følg også opp H5 om auksjon og H8 om veien til havbåtene. |
| [256](https://github.com/Grubleriet-AS/FishyBusiness-/blob/76894c07b6ed9eaf8d3e0646f0dd5c197f68f844/docs/planer/koen.md#L267) | Fars garnlenke og spørsmål om varsler | Etter 255 og 3–4 døgn med målinger. |
| [257](https://github.com/Grubleriet-AS/FishyBusiness-/blob/76894c07b6ed9eaf8d3e0646f0dd5c197f68f844/docs/planer/koen.md#L268) | Brevet etter første tur | Etter 256 og nye 3–4 døgn med målinger. |
| [262](https://github.com/Grubleriet-AS/FishyBusiness-/blob/76894c07b6ed9eaf8d3e0646f0dd5c197f68f844/docs/planer/koen.md#L276) | Lukke løste saker og samle duplikater | Etter 263. Automatisk lukking må bygge på faktisk bruk etter retting. |
| [281](https://github.com/Grubleriet-AS/FishyBusiness-/blob/76894c07b6ed9eaf8d3e0646f0dd5c197f68f844/docs/planer/koen.md#L295) | Snurrevaden i 3D | Etter 280 og 121. Prøv tromler og kast på begge båtene. |
| [282](https://github.com/Grubleriet-AS/FishyBusiness-/blob/76894c07b6ed9eaf8d3e0646f0dd5c197f68f844/docs/planer/koen.md#L296) | Snurrevad i driftsplanen | Etter 280. Integrer i Driftsplan 3. |
| [283](https://github.com/Grubleriet-AS/FishyBusiness-/blob/76894c07b6ed9eaf8d3e0646f0dd5c197f68f844/docs/planer/koen.md#L297) | Balanse, kontroll og åpning av snurrevad | Etter 281, 282 og bestand B4. Kontroller balanse, regler, guide og salg. |
| [284](https://github.com/Grubleriet-AS/FishyBusiness-/blob/76894c07b6ed9eaf8d3e0646f0dd5c197f68f844/docs/planer/koen.md#L298) | Rødspette og flyndrefiske | Etter 283. Migreringen må legges frem for Jonas. |

## Andre lister og hvordan de henger sammen

| Kilde | Bruk |
|---|---|
| [Backlogg](BACKLOG.md) | 292 hovedpunkter står igjen, 128 øverst. Hvile ute ble flyttet til arkivet i [#1203](https://github.com/Grubleriet-AS/FishyBusiness-/pull/1203). Eldre anslag, målebehov og restkontroller må skilles fra bestilt arbeid. |
| [Testark](spill-dette/README.md) · [Sett](spill-dette/sett.md) | 206 enkeltark. Les også nummererte punkter. Et levert steg kan fortsatt trenge en prøve. |
| [Åpne saker](https://github.com/Grubleriet-AS/FishyBusiness-/issues?q=is%3Aissue+is%3Aopen) · [Endringsforslag](https://github.com/Grubleriet-AS/FishyBusiness-/pulls) | Se etter samme tråd, testnavn og feilmelding før ny sak opprettes. Utkast og stansede forslag må følges opp. |
| [Spillermeldinger](https://detstorebla.no/admin/#tilbake) · [Discord](https://detstorebla.no/admin/#discord) | Les alle meldingene i samlesaken før avgjørelse. Spilleropplysninger og behandling blir i admin. |
| [Til avgjørelse](https://detstorebla.no/admin/#avgjor) · [Chat](https://detstorebla.no/admin/#pubprat) · [VHF](https://detstorebla.no/admin/#vhf) | Modereringsavgjørelser tas enkeltvis. |
| [Forslag](forslag.md) | Ideer krever eget valg før de blir oppgaver. |

Unngå dobbelttelling. Trinn 43 inkluderer oppfølging av sjø og skum, 47 omfatter flere belastningsmålinger, og 267 dekker sammenligningen i [#1112](https://github.com/Grubleriet-AS/FishyBusiness-/issues/1112). Prøveark, feilrapporter og endringsforslag kan gjelde samme arbeid.

### Delvis levert i GitHub

- [#156](https://github.com/Grubleriet-AS/FishyBusiness-/issues/156) · Tidsavbruddet er håndtert i [#127](https://github.com/Grubleriet-AS/FishyBusiness-/pull/127). Avklar bare om eldre versjoner skal filtreres fra varslingen.
- [#583](https://github.com/Grubleriet-AS/FishyBusiness-/issues/583) · Etter [#1109](https://github.com/Grubleriet-AS/FishyBusiness-/pull/1109) må det konkrete kjøpet på verftet fortsatt kontrolleres for eventuell refusjon.
- [#1006](https://github.com/Grubleriet-AS/FishyBusiness-/issues/1006) · Avklar om siste aktivitet kan telles samlet uten samtykke. Se [#1013](https://github.com/Grubleriet-AS/FishyBusiness-/pull/1013) og [#1036](https://github.com/Grubleriet-AS/FishyBusiness-/pull/1036) før nye endringer.
- [#870](https://github.com/Grubleriet-AS/FishyBusiness-/issues/870) · Etter [#871](https://github.com/Grubleriet-AS/FishyBusiness-/pull/871) gjenstår blant annet 45 stamper på dekk og sammenligning per spilt dag med garn.
- [#502](https://github.com/Grubleriet-AS/FishyBusiness-/issues/502) · Behold tidsmåling og regresjonsgrense for første lasting. Størrelsesmålingen alene dekker ikke kravet.
- [#519](https://github.com/Grubleriet-AS/FishyBusiness-/issues/519) · Prøv lasteskjermen på en kald telefon og kontroller fremdriften visuelt etter O3.

## Hva er tatt ut av arbeidsoversikten?

11 køsteg har dokumentert levering. De står i historikken med eventuelle egne testark.

| Steg | Arbeid | Grunnlag |
|---|---|---|
| [156](https://github.com/Grubleriet-AS/FishyBusiness-/blob/76894c07b6ed9eaf8d3e0646f0dd5c197f68f844/docs/planer/koen.md#L64) | Black Week-pakken | [#237](https://github.com/Grubleriet-AS/FishyBusiness-/pull/237) |
| [192p](https://github.com/Grubleriet-AS/FishyBusiness-/blob/76894c07b6ed9eaf8d3e0646f0dd5c197f68f844/docs/planer/koen.md#L120) | Vise andre spillere i puben | [#321](https://github.com/Grubleriet-AS/FishyBusiness-/pull/321) |
| [197](https://github.com/Grubleriet-AS/FishyBusiness-/blob/76894c07b6ed9eaf8d3e0646f0dd5c197f68f844/docs/planer/koen.md#L125) | Varsle når lagring mellom enheter feiler | [#385](https://github.com/Grubleriet-AS/FishyBusiness-/pull/385) |
| [250](https://github.com/Grubleriet-AS/FishyBusiness-/blob/76894c07b6ed9eaf8d3e0646f0dd5c197f68f844/docs/planer/koen.md#L168) | Filtrere båt- og rederinavn | [83d63485d](https://github.com/Grubleriet-AS/FishyBusiness-/commit/83d63485d) |
| [261](https://github.com/Grubleriet-AS/FishyBusiness-/blob/76894c07b6ed9eaf8d3e0646f0dd5c197f68f844/docs/planer/koen.md#L272) | Automatisk sortering av testfeil | [#763](https://github.com/Grubleriet-AS/FishyBusiness-/pull/763) |
| [268](https://github.com/Grubleriet-AS/FishyBusiness-/blob/76894c07b6ed9eaf8d3e0646f0dd5c197f68f844/docs/planer/koen.md#L275) | Kystsjekken ved Gamvik | [#798](https://github.com/Grubleriet-AS/FishyBusiness-/pull/798) |
| [269](https://github.com/Grubleriet-AS/FishyBusiness-/blob/76894c07b6ed9eaf8d3e0646f0dd5c197f68f844/docs/planer/koen.md#L280) | Fri led forbi flytebrygger | [#799](https://github.com/Grubleriet-AS/FishyBusiness-/pull/799) |
| [271](https://github.com/Grubleriet-AS/FishyBusiness-/blob/76894c07b6ed9eaf8d3e0646f0dd5c197f68f844/docs/planer/koen.md#L282) | Juleflagget | [#929](https://github.com/Grubleriet-AS/FishyBusiness-/pull/929) |
| [248](https://github.com/Grubleriet-AS/FishyBusiness-/blob/76894c07b6ed9eaf8d3e0646f0dd5c197f68f844/docs/planer/koen.md#L287) | Engelsk spillnavn | [#560](https://github.com/Grubleriet-AS/FishyBusiness-/pull/560), [#955](https://github.com/Grubleriet-AS/FishyBusiness-/pull/955) og det engelske manifestet |
| [341](https://github.com/Grubleriet-AS/FishyBusiness-/blob/76894c07b6ed9eaf8d3e0646f0dd5c197f68f844/docs/planer/koen.md#L329) | Kystpakka i egne filer | [#1178](https://github.com/Grubleriet-AS/FishyBusiness-/pull/1178) og [#1190](https://github.com/Grubleriet-AS/FishyBusiness-/pull/1190) |
| [342](https://github.com/Grubleriet-AS/FishyBusiness-/blob/76894c07b6ed9eaf8d3e0646f0dd5c197f68f844/docs/planer/koen.md#L330) | Britiske dybdemålinger | [#1142](https://github.com/Grubleriet-AS/FishyBusiness-/pull/1142), [#1180](https://github.com/Grubleriet-AS/FishyBusiness-/pull/1180) og [#1181](https://github.com/Grubleriet-AS/FishyBusiness-/pull/1181) |

Åtte GitHub-saker ble lukket som ferdige.

- [#366](https://github.com/Grubleriet-AS/FishyBusiness-/issues/366) · [#884](https://github.com/Grubleriet-AS/FishyBusiness-/pull/884)
- [#629](https://github.com/Grubleriet-AS/FishyBusiness-/issues/629) · [#636](https://github.com/Grubleriet-AS/FishyBusiness-/pull/636) og [#709](https://github.com/Grubleriet-AS/FishyBusiness-/pull/709)
- [#836](https://github.com/Grubleriet-AS/FishyBusiness-/issues/836) · [#838](https://github.com/Grubleriet-AS/FishyBusiness-/pull/838)
- [#1010](https://github.com/Grubleriet-AS/FishyBusiness-/issues/1010) · [#1037](https://github.com/Grubleriet-AS/FishyBusiness-/pull/1037) og [#1039](https://github.com/Grubleriet-AS/FishyBusiness-/pull/1039)
- [#284](https://github.com/Grubleriet-AS/FishyBusiness-/issues/284) · [#945](https://github.com/Grubleriet-AS/FishyBusiness-/pull/945)
- [#314](https://github.com/Grubleriet-AS/FishyBusiness-/issues/314) · [#1073](https://github.com/Grubleriet-AS/FishyBusiness-/pull/1073)
- [#393](https://github.com/Grubleriet-AS/FishyBusiness-/issues/393) · [#416](https://github.com/Grubleriet-AS/FishyBusiness-/pull/416)
- [#278](https://github.com/Grubleriet-AS/FishyBusiness-/issues/278) · Levering av rund fangst er prøvd. Slå av «Sløy om bord».

17 duplikater er lukket. Åpne hovedsaker beholder oppfølgingen.

| Tidligere sak | Hovedsak |
|---|---|
| [#124](https://github.com/Grubleriet-AS/FishyBusiness-/issues/124) | [#820](https://github.com/Grubleriet-AS/FishyBusiness-/issues/820) |
| [#157](https://github.com/Grubleriet-AS/FishyBusiness-/issues/157) | [#252](https://github.com/Grubleriet-AS/FishyBusiness-/issues/252) |
| [#181](https://github.com/Grubleriet-AS/FishyBusiness-/issues/181) | [#1067](https://github.com/Grubleriet-AS/FishyBusiness-/issues/1067) |
| [#205](https://github.com/Grubleriet-AS/FishyBusiness-/issues/205) | [#994](https://github.com/Grubleriet-AS/FishyBusiness-/issues/994) |
| [#207](https://github.com/Grubleriet-AS/FishyBusiness-/issues/207) | [#1093](https://github.com/Grubleriet-AS/FishyBusiness-/issues/1093) |
| [#211](https://github.com/Grubleriet-AS/FishyBusiness-/issues/211) | [#995](https://github.com/Grubleriet-AS/FishyBusiness-/issues/995) |
| [#227](https://github.com/Grubleriet-AS/FishyBusiness-/issues/227) | [#996](https://github.com/Grubleriet-AS/FishyBusiness-/issues/996) |
| [#233](https://github.com/Grubleriet-AS/FishyBusiness-/issues/233) | [#305](https://github.com/Grubleriet-AS/FishyBusiness-/issues/305) |
| [#253](https://github.com/Grubleriet-AS/FishyBusiness-/issues/253) | [#1093](https://github.com/Grubleriet-AS/FishyBusiness-/issues/1093) |
| [#352](https://github.com/Grubleriet-AS/FishyBusiness-/issues/352) | [#1028](https://github.com/Grubleriet-AS/FishyBusiness-/issues/1028) |
| [#493](https://github.com/Grubleriet-AS/FishyBusiness-/issues/493) | [#1094](https://github.com/Grubleriet-AS/FishyBusiness-/issues/1094) |
| [#734](https://github.com/Grubleriet-AS/FishyBusiness-/issues/734) | [#733](https://github.com/Grubleriet-AS/FishyBusiness-/issues/733) |
| [#746](https://github.com/Grubleriet-AS/FishyBusiness-/issues/746) | [#745](https://github.com/Grubleriet-AS/FishyBusiness-/issues/745) |
| [#747](https://github.com/Grubleriet-AS/FishyBusiness-/issues/747) | [#745](https://github.com/Grubleriet-AS/FishyBusiness-/issues/745) |
| [#990](https://github.com/Grubleriet-AS/FishyBusiness-/issues/990) | [#989](https://github.com/Grubleriet-AS/FishyBusiness-/issues/989) |
| [#1146](https://github.com/Grubleriet-AS/FishyBusiness-/issues/1146) | [#989](https://github.com/Grubleriet-AS/FishyBusiness-/issues/989) |
| [#1147](https://github.com/Grubleriet-AS/FishyBusiness-/issues/1147) | [#989](https://github.com/Grubleriet-AS/FishyBusiness-/issues/989) |

[Arkivet for backloggen](BACKLOG-arkiv.md#opprydding-31122026) viser 76 flyttede hovedpunkter, ti underpunkter og seks tidligere beskrivelser. B-numrene er linjer før ryddingen. B46 finnes under B48, B104 under B113, B216 under B217 og B327 under B344. Eldre testlogger har egen historikk. En flytting til arkivet betyr ikke at alle gamle tester er grønne.
