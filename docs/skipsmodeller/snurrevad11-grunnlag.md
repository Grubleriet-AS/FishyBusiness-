# Snurrevadbåten på 10,99 m: byggegrunnlaget (steg 285b)

> Grunnlaget for `snurrevad11` («Snurrevadbåt 10,99 m»), skriptet `tools/boats/snurrevad11.py`, etter malen i `snurrevad15-grunnlag.md`.
> Bestillingen: `snurrevadbaatene-bestilling.md` (Jonas 23.12.2026). Planen for redskapet: `docs/planer/snurrevad.md`.
> Jonas 23.12.2026: «Se om du finner bilder av snurrevad-båter selv som du kan bruke som inspirasjon. Husk å stille høye krav til modellene»,
> og om denne: «Ja, start steg 285b nå».
>
> Kildekoder: **F** foto på en åpen nettside (bare sett på; ingen bilder ligger i repoet), **T** plantegning i en salgsannonse, **R** skriftlig
> kilde, **B** bestillingen (fartøyregisteret og sluttsedlene), **J** Jonas' ord, **A** antatt (vanlig for typen, vårt valg), **M** målt på modellen.

## 1. Fakta om typen

| Hva | Verdi | Kilde | Følger for modellen |
|---|---|---|---|
| Hoveddimensjoner | 10,99 × 4,15 / 4,45 / 4,5 m på tre nybygg; 10,65 × 3,84 m på et fra 2010 | R ([10,99 × 4,5 m, 2018](https://batomtaler.skipsrevyen.no/ms-froyvaering/m/s-froyvaering/1098408), [10,65 × 3,84 m, 2010, rigget med snurrevadtromler](https://batomtaler.skipsrevyen.no/ms-froyvaering/1111096)) | 10,99 × 4,35 m med skansen, hekkrullen og fenderlista medregnet. Slik måles største lengde ([forskrift 30.06.2015 nr. 823 § 2](https://lovdata.no/dokument/SF/forskrift/2015-06-30-823)); skroget alene er 10,93 m |
| Dypgang midtskips uten kjøl | 1,29 m på en 35-foter | F (fartøyinstruksen i [annonsen](https://www.finn.no/mobility/item/414281637)) | 1,9 m til kjølens underkant (A: 1,1 m skrog og kjølen under) |
| Fribord til dekk midtskips | 0,34 m, lastet, på samme båt | F (samme) | 0,50 m på tom båt |
| Lasterom | 12 m³ (2010), 17–20 m³ på nyere | R, F ([10,99 m fra 2023, 400 hk](https://www.finn.no/mobility/item/443709718)) | 18 m³ (B: under 20 er absolutt) |
| Last på dekk ved snurrevadfiske | 0,3 t redskap, 0,5 t fangst | F (fartøyinstruksen, 35-foteren) | Bingen tar 0,8 m³, og sekken tømmes i flere hiv |
| Motor | 350 hk (2018), 400 hk (2023) | R, F | 400 hk (B: medianen for nybygg) |
| Tau | «2 tromlar à 6 kveilar 24 mm» | F (annonsen for 35-foteren) | Tromler som tar over 880 m 25 mm tau hver |
| Folk | 2 om bord på sluttsedlene; to lugarer med to køyer hver | B, R (10,99 × 4,5 m) | `berths` 4, `crewMax` 3 |

### Det bildene viser, og hvor det er i modellen

Sett på 23.12.2026: tre små snurrevadbåter med dekket synlig ([39 fot fra 2002 med plantegning](https://www.finn.no/mobility/item/445219704), [35 fot fra 1986](https://www.finn.no/mobility/item/414281637), [32 fot](https://www.finn.no/mobility/item/228218483)) og de tre 10,65–10,99-meterne i tabellen over.

| # | På de ekte båtene | I modellen |
|---|---|---|
| 1 | **Begge tautromlene akter midt på dekk, side om side på én aksel**, i en lav aluminiumsramme (39 og 35 fot; plantegningen: 1,8–2,9 m fra hekken) | `rope_station()`, ankeret `ropes` |
| 2 | Spolegir på **forkanten** av tromlene: to blanke stenger på tvers og en rullevogn per trommel; tauet går over trommelen, fram til vogna og inn på trommelen | `rope_station()` |
| 3 | **Nettrommelen høyt på galgebjelken** over hekken, over hodehøyde (32 fot) | `net_drum()`, `gallows()`, ankeret `drum` |
| 4 | Utstyrstårn i hekken på styrbord side (35 og 32 fot har det på én side): hvitt skap med rist og dør, som bærer galgebjelken og aktermasta | `tower()` |
| 5 | To små blokker under galgen, en for hvert tau | `gallows()` |
| 6 | Notbinge tvers over hekken, med en lav plate foran | `net_pound()` |
| 7 | **Forhøyet ripe i aluminium** fra midtskips og rundt hekken, med rør på toppen og knær innvendig (39 og 32 fot) | `coaming()` |
| 8 | Hvit side over en svart fenderlist som går nesten rett, farget skrog under, lensporter som smale slisser under lista | `zkn`, `rub_strakes()`, `cutters()` |
| 9 | Styrhus forut med fasettert front som heller bakover, enkeltvinduer med runde hjørner, tak i skrogfargen som går et stykke akterover | `house()` |
| 10 | Lav, rund kappe foran huset med luke, ankerspill og rulle i baugen, rørrekkverk rundt fordekket | `trunk()`, `deck_fittings()` |
| 11 | To master med en line mellom toppene: hovedmasta med skråbein på styrhustaket, aktermasta på tårnet med stag ned til ripa | `mast()`, `tower()` |
| 12 | Lang løftebom fra hovedmasta akterover, som tar sekken inn over bingen | `mast()` |
| 13 | Fangstkasse i aluminium på styrbord side foran tromlene, med grønn duk innvendig (35 fot) | `bin_()` |
| 14 | Luke midt på dekk foran bingen, styrhusdør i akterveggen, stige i akterspeilet, røde hydraulikkmotorer | `deck_fittings()`, `boarding()` |
| 15 | Styrested ute på dekket, på skansen bak styrhuset: hvit kasse med to spaker med røde håndtak, liten styrespak og lite ratt mot aktersida (32 fot; der på styrbord side) | `helm_box()`, på babord side, for styrbord side har sløyebordet og fangstkassa |

Ikke tatt med: kraftblokka på bommen (39-foteren har den i stedet for nettrommel), duktelt over dekket (39 fot; breisjarken i spillet er båten med ly), krana (35 fot; bommen gjør jobben), bulben (bare 39-foteren).

## 2. Reglene som gjelder modellen

- Ingen ekte navn, kallesignal, merke eller logo. Bare utsiden (konsollen, rattet og stolene synes gjennom vinduene).
- **Nettrommelen, tautromlene, galgen, bommen og hekkrullen er en fast del av båten** (J 23.12.2026: «Ja, fast på båten»). Nota og tauene er redskap og modelleres ikke.
- Ellers er ingen kjøpbart utstyr modellert inn: juksamaskinene, bløggekaret, flåten, livbøyene og radaren settes av spillet.
- **Absolutt: under 11 m lang, under 4,5 m bred, lasterom under 20 m³** (høstingsforskriften § 32 d). Ellers får hun ikke kaste i fjordene.

## 3. Avgjørelser

| # | Spørsmål | Valg | Grunn |
|---|---|---|---|
| B1 | Tautromlene på fordekket, som på 14,99-meteren? | Nei, akter midt på dekk på én aksel | Begge de små båtene der tromlene synes, har dem der. Det er ikke plass foran styrhuset på 11 m |
| B2 | Hvor store? | Flens Ø 1,15 m, 0,66 m brede, 0,66 m³ hver | 941 m 25 mm tau pakket 70 prosent; spillet kaster med 880 m |
| B3 | Nettrommelen | Aksel 2,80 m over dekk, flens Ø 1,10 m, 1,7 m bred, 1,5 m³ | Man går under bjelken (1,99 m), og nota går ut mellom taublokkene og over hekkrullen |
| B4 | Hvilken side? | Fisken og tårnet på styrbord side, fri gang på babord side fra huset til hekken | Dekksreglene (`dekkplan.test.mjs`) vil ha bingen, karet, bordet og luka på rad; babord har juksaplassene |
| B5 | Hvordan kommer sekken om bord? | Over styrbord ripe midtskips, løftet med bommen, ned i bingen | Slik 39-foteren og 35-foteren har det |
| B6 | Sløyebordet | Over ripa, så sloet går rett på sjøen | Plassen: 1,3 m fra luka til rekka |
| B7 | Farger | Klart blått skrog, hvit side, blå brem, lysegrått dekk, røde hydraulikkmotorer | Ingen annen båt i spillet har den fargen på skroget; breisjarken er marineblå, og 14,99-meteren er nesten svartblå |
| B8 | Følger nettrommelen og tautromlene systemet fra 285a? | Ja: `drum`, `ropep` og `ropes` er egne deler rundt egen aksel | `glbModel` setter dem på plass uten ny kode, og steg 281 kan la dem gå rundt |
| B9 | Hvor langt akter står bingen? | 45 cm akter for luka | Man går rundt luka på begge sider, og når hun losser, får mottakets kar plass på babord side uten å stenge veien (`lossing.test.mjs`) |

## 4. Målene

Tabellene står øverst i skriptet (`zkn`, `ykn`, `YW`, `KB`, `ZB`). `check()` regner ut vekten, lengden, bredden, dypgangen, fribordet, hodehøydene, taulinja, tromlene, lanternene **og grensene i § 32 d**, og stopper når noe ikke stemmer.

Dekket, i meter fra hekken: notbingen 0,1–0,9, galgen og tårnet 1,1–1,6, tautromlene 1,5–2,9, fangstbingen 2,9–3,8, bløggekaret 4,1–4,9, sløyebordet 5,1–5,9, luka 4,25–5,4 midt på (0,9 m bred, så det er god plass forbi på begge sider), styrhuset 6,1–8,6, kappa 8,6–9,5, ankerspillet 10,0. Stigen i akterspeilet står på babord side av åpningen og flaggstanga på styrbord.

## 5. Lanternene

Båter under 12 m kan ha én hvit rundtlysende i stedet for topplanterne og akterlanterne (regel 23 d). Som breisjarken har hun den på hovedmasta, sidelanternene på husveggen under taket, en akterlanterne på galgen, og fiskelysene rødt over hvitt på hovedmasta (regel 26 c).

## 6. Kritikksløyfen (23.12.2026)

| Runde | Funnet | Gjort |
|---|---|---|
| 1 | Klasjsjekken, 12 steder: dekket steg opp gjennom styrhusgulvet, setet sto inn i skipperen, hornet i flåten, livbøyene i lufterør og spant, stagene til tårnet i lagerplata | Dekket flatt under huset, setet, hornet, bøyene og stagene flyttet. Klasjsjekken: 0 |
| 2 | Bildene: de svarte gummimattene tok over hele dekket, og platen rundt hekken var kantete | Malte, sandede felt i gangene og matter bare der folk arbeider; aluminiumen følger skrogets omriss |
| 3 | En svart strek i hjørnene av fangstbingen: to plater lå i samme plan | Veggene støter mot hverandre. Den store båten hadde samme feil og er rettet |
| 4 | Taublokkene pekte rett akterover, så tauet fra trommelen gikk inn i skiva fra siden | Blokkene er dreid mot hver sin trommel |
| 5 | Dekksreglene i spillet: bløggeren hadde karet i ryggen, og mottakets kar fikk ikke plass når hun losset | Bingen 20 cm akterover, karet litt mindre, og bløggeren står ved luka i bingen med fisken på den ene siden og karet på den andre (B9) |
| 6 | **Lengden:** hekkrullen og fenderlista regnes med i største lengde (forskrift 30.06.2015 nr. 823 § 2). Hun var 11,06 m, og ville ikke fått kaste i fjordene på ekte. Den store var 15,07 m | Baugen er 6 cm kortere og hekkrullen lenger inn, på begge båtene. Klasjsjekken måler lengden på selve modellen og er rød når hun er for lang |
| 7 | `crewclip` i spillet: den som gikk forbi trommelen, streifet brettene i notbingen, og den som koster, hadde ikke plass ved sløyebordet mens en annen spylte | Brettene 8 cm akterover, og luka 0,9 m bred i stedet for 1,2 (lengden 1,17 m). Ingen treff på 20 000 steg i gangen, og begge får arbeidsplass |
| 8 | Bildene i spillet: skygge i trekanter rundt klysset på innsida av skansen, sett fra rattet, og skroget så mørkere ut enn på bildene | Plata delt fint også på innsida og ved hjørnene av luka (`ease_plates`), og skroget ett hakk lysere |
| 9 | Bildene i spillet: skarpe, mørke kiler i skivene på tromlene (også sett av Gemini) | Skivene delt i ringer, på begge båtene |
| 10 | Gemini savnet et styrested ute på dekket. Det står på bildene av en av de ekte småbåtene, og var oversett da lista i kap. 1 ble skrevet | Bygd på babord skanse, bak juksaplassene: hvit kasse med skjerm, to spaker med røde håndtak, styrespak for baugpropellen og lite ratt mot aktersida (`helm_box()`). Klasjsjekken: 0, og dekkstestene holder |
| 11 | Bildet av dekket i spillet: livbøya på babord skanse hang 4 cm fra det nye rattet, og flyttet akterover fikk en som satte seg, ryggen inn i den. Treffsjekken ser det ikke, for den kjenner ikke løst utstyr | Mannskapet målt mot 21 mulige plasser i 12 000 tikk. Livbøyene henger nå på hver sin side av styrhuset (`BUOY`), der ingen går eller sitter inntil dem |
| 12 | Målt med folkene i gange: de gikk over pullerten akter og sto på tauet ved siden av den (17 av 7 021 steg for nær noe) | Pullertene flyttet 12 cm ut mot skansen (`BIT`), tauet lagt fem ganger rundt den på babord side med enden langs skansen (`moored()`). Nå 0 av 7 224 |

**Gemini** (ett svar, åtte bilder). Riktig: styrestedet ute på dekket (runde 10), kilene i trommelskivene (runde 9) og den urolige flata rundt klysset, som er delt i jevne rader. Målt og
avvist: at et bein går inn i bløggekaret (`CREW3D.clipNow()` er tom; karet står foran beinet i bildet), og at en wire mangler feste (strekkfisken
sitter i ripa). Etter bildene av de ekte båtene: spolegiret står på **forkanten** av tromlene (kap. 1, rad 2). Med vilje eller likt på alle båtene:
innmaten som kastes i sjøen, den svarte luka, folk som har pause, og lanternene (rød på babord side av huset, hvitt rundtlys i toppen, som er lov under 12 m).

## 7. Selvvurderingen

| Del | Vekt | Poeng | Hvorfor ikke mer |
|---|---|---|---|
| Skrogets form mot bildene | 25 | 20 | Bilder av flere båter, ingen linjetegning; bunnen er antatt |
| Styrhus og mast | 20 | 17 | Innsida er enkel, og skjermene er tomme |
| Dekk og arbeidsplass | 20 | 18 | Tårnet med hydraulikken og plassene følger spillets dekksregler, ikke én bestemt båt |
| Beslag, slitasje, farger | 15 | 12 | Slitasjen er lik på begge sider, og hun ser ny ut |
| Lanterner, regler, mål | 10 | 9 | Vekta er regnet, ikke hentet fra et stabilitetshefte |
| I spillet | 10 | 8 | Ikke sett på en telefon |
| **Sum** | **100** | **84** | Grensen er 75 |

## 8. I spillet (23.12.2026)

Sett i 1280×800 og 800×1280 (`tests/artsbatshot.py snurrevad11`, også med `NIGHT=1`): i fart forfra og aktenfra, fra rattet, på dekket under fiske og om natta. Ingen GL-feil og ingen sidefeil. Bildene: `docs/okter/2026-12-23-285b/`.

- To sløyer ved bordet, med bløggekaret og bingen innen rekkevidde, og resten har pause eller står ved juksamaskinene. Ingen går inn i noe (`CREW3D.clipNow()` tom).
- Fra rattet ser skipperen rett fram gjennom midtruta, over ankerspillet.
- Hun er låst (`lock`) og er ingen av de andre båtene på sjøen (`npc:false`), så modellen (5,7 MB) hentes bare når noen ber om henne. Trekanter: 92 900 nær (103 800 med tromlene), 40 000 på middels hold med tromlene medregnet, 3 942 langt unna.
- Føttene i gange: ingen av 7 224 steg havner for nær noe (12 000 tikk), mot 4 av 2 656 på breisjarken. `crewclip` FB3 (steg 121) er rød på andre båter fra før, men ikke på henne.
