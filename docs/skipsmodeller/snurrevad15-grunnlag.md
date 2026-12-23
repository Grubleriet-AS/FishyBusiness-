# Snurrevadbåten på 14,99 m: byggegrunnlaget (steg 285a)

> Grunnlaget for `snurrevad15` («Snurrevadbåt 14,99 m»), skriptet `tools/boats/snurrevad15.py`, etter malen i `garnsjark-grunnlag.md`.
> Bestillingen: `snurrevadbaatene-bestilling.md` (Jonas 23.12.2026). Planen for redskapet: `docs/planer/snurrevad.md`.
> Jonas 23.12.2026: «Se om du finner bilder av snurrevad-båter selv som du kan bruke som inspirasjon. Husk å stille høye krav til modellene».
>
> Kildekoder: **F** foto på en åpen nettside (bare sett på; ingen bilder ligger i repoet), **R** skriftlig kilde, **B** bestillingen (fartøyregisteret og
> sluttsedlene), **J** Jonas' ord, **A** antatt (vanlig for typen, vårt valg), **M** målt på modellen.

## 1. Fakta om typen

| Hva | Verdi | Kilde | Følger for modellen |
|---|---|---|---|
| Hoveddimensjoner | 14,99 × 6,5–6,6 m (12 av 17 nybygg) | B, R ([Skipsrevyens båtomtale, 14,99 × 6,50 m, 2018](https://batomtaler.skipsrevyen.no/ms-vareid/m/s-vareid/1103041)) | 14,99 × 6,55 m |
| Lengde mellom perpendikulærene | 13,45–13,60 m | R (samme omtale; [verftets side om en 14,99-meter](https://www.de-naval.hr/en/projects/monohull)) | Steil stevn: vannlinja 13,6 m |
| Dybde til hoveddekk | 3,50–3,75 m | R (de to samme) | 3,85 m fra kjølens underkant (A: 0,85 m fribord på tom båt) |
| Dypgang | 3,45 og 3,86 m, lastet | R (de to samme) | 3,0 m på tom båt (A) |
| Motor | 525, 700 og 830 hk på tre av dem | R ([glassfiber, 14,99 × 6,9 m](https://batomtaler.skipsrevyen.no/barstein-bredgaard-boats/ms-barstein/1502099), [14,99 × 8,0 m](https://batomtaler.skipsrevyen.no/ms-ta-senior/m/s-ta-senior/1098697)) | 610 hk (B: medianen for nybygg) |
| Propell | Ø 1,5 m | R (Skipsrevyen, 14,99 × 6,50 m) | Ø 1,5 m |
| Folk | 6 køyer | R (samme) | `berths` 6, `crewMax` 5 |
| Fart | 10 knop | R (verftets side) | `vmax` rundt 10,5 |

### Det bildene viser, og hvor det er i modellen

Sett på 23.12.2026: de fire båtene over, en [14,99 m snurrevad- og notbåt fra 2018 i Fiskeribladet](https://www.fiskeribladet.no/nyheter/-snarsetvaring-flytter-til-lofoten/2-1-929808), [14,9 × 6,5 m i stål](https://batomtaler.skipsrevyen.no/ms-hellodden/m/s-hellodden/1098400) bakfra, og to mindre brukte båter med trommel og galge ([32 fot](https://www.finn.no/mobility/item/228218483), [35 fot fra 1986](https://www.finn.no/mobility/item/414281637)).

| # | På de ekte båtene | I modellen |
|---|---|---|
| 1 | To store tautromler på fordekket, **foran** styrhuset, én per side, i rustfritt stål med motoren innerst | `rope_drum()`, ankeret `ropes` |
| 2 | En hvit davitarm på ripa ved hver trommel, med blokka tauet går gjennom | `davits()` |
| 3 | Hvit formast midt mellom tromlene med trinn, plattform, lyskaster og flomlys | `foremast()` |
| 4 | Nettrommelen høyt over dekk på en tverrbjelke mellom to stolper, rød hydraulikkmotor i enden | `net_drum()`, `gallows()`, ankeret `drum` |
| 5 | Taublokkene henger under galgen, én per side; rulle midt i for nota | `gallows()` |
| 6 | Høyt hvitt sidebånd over en fenderlist, farget skrog under, hvite lister lavt på siden | `zkn`, `rub_strakes()` |
| 7 | Styrhus med sju fasetter, enkeltvinduer med runde hjørner som lener framover, høy skråbrem i skrogfargen | `house()` |
| 8 | Lavt arbeidsdekk akter med rørbøyler på ripa, høyt fordekk med ly for den som står akter for det | `hull_shell()`, `shelter()` |
| 9 | Eksostårn med svart topp og bøyde, blanke rør | `funnel()` |
| 10 | Hvit mast på styrhustaket med to plattformer, radom og antenner; takrekke, flåter | `mast()` |
| 11 | Trapp fra arbeidsdekket opp langs siden til fordekket | `stairway()` |
| 12 | Knekkbomkran ved arbeidsdekket | `kit.crane` (spillet tegner den) |
| 13 | Fangstbinge i stål eller aluminium med avrundet kant, vei fram til bløggekaret | `bin_()` |
| 14 | Dypgangsmerker, thrustersymboler, koøyer, klyss, lenseåpninger med stolper | `marks()`, `cutters()` |

Ikke tatt med: notkanonen (hører til not), bulben (to av båtene har den, to ikke), den brede varianten på 8 m.

## 2. Reglene som gjelder modellen

- Ingen ekte navn, kallesignal, merke eller logo. Bare utsiden (konsollen, rattet og stolene synes gjennom vinduene).
- **Nettrommelen, tautromlene, galgen og hekkrullen er en fast del av båten** (J 23.12.2026: «Ja, fast på båten»). Nota og tauene er redskap og modelleres ikke.
- Ellers er ingen kjøpbart utstyr modellert inn: juksamaskinene, bløggekaret, flåtene, livbøyene, radaren og kranen settes av spillet.

## 3. Avgjørelser

| # | Spørsmål | Valg | Grunn |
|---|---|---|---|
| B1 | Tautromlene: foran nettrommelen eller ved styrhuset? | Foran styrhuset | Alle tre båtene på 14,99 m der fordekket synes på bildene, har dem der. Dekket akter blir fritt |
| B2 | Hvor store? | Flens Ø 1,28 m, 1,00 m brede, 1,2 m³ hver | Bildene går foran regnestykket (B): flensene er rundt 1,25 m på bildet. 1 980 m tau får plass på 25 mm, ikke på 30 mm |
| B3 | Hvordan går tauet forbi styrhuset? | Rett fra galgens blokk til blokka på davitarmen, utenfor husveggen, over hodehøyde hele veien | `check()` regner ut at linja er fri for alt som står fast, og at ingen kan stå i den |
| B4 | Nettrommelen | Aksel 2,95 m over dekk, flens Ø 1,44 m, 2,3 m bred | Man går under den; nota går ut over rullen i galgen og hekkrullen |
| B5 | Lyet | Fordekket går 0,9 m bakover over arbeidsdekket | På bildene står de som sløyer, i le av overbygningen |
| B6 | Arbeidsflyten | Sekken inn på styrbord side → bingen → bløggekaret → sløyebordet → luka, alt på styrbord side. Karet står inntil rekka, bløggeren mellom bingen og karet, og sløyeren har bordet foran seg og karet ved siden av. 5,1 m fra binge til luke | Dekksreglene fra steg 125c og 125d (`docs/planer/dekk/forslag.json`, `dekkplan.test.mjs`). Fisken ises i rommet, så pakkeren står ikke på dekk (`nopack`). Babord side er fri gang med fire juksaplasser |
| B6b | Hvem står der haleren står på de andre båtene? | Han som passer sekken, på innsiden av bingen | Hun har ingen haler på rekka. Ankeret `hauler` er kanten av bingen, så folkene i spillet får en plass uten ny kode |
| B7 | Farger | Mørk marineblått skrog, hvitt sidebånd, blå brem, rustrødt dekk | Ingen annen båt i spillet har et så mørkt skrog; det røde dekket er fra stålbåten i lista over |
| B8 | Hvordan synes tromlene før steg 281? | Egne deler i GLB-en, satt på plass av `glbModel` | De er med i dekkskartet, og steg 281 kan la dem gå rundt uten en ny modell |

## 4. Målene

Tabellene står øverst i skriptet (`zkn`, `ykn`, `YW`, `KB`, `ZB`). `check()` regner ut vekten, lengden, bredden, dypgangen, fribordet, hodehøydene, taulinja og lanternene, og stopper når noe ikke stemmer.

Trekanter (eksporten 23.12.2026): 122 513 nær (133 041 med tromlene), 40 000 på middels hold (tromlene medregnet), 4 083 langt unna. Fila er 6,9 MB og hentes bare når noen ber om båten (`npc:false`).

## 5. Lanternene

| Lanterne | Plass | Regel |
|---|---|---|
| Topplanterna (hvit) | På masta over styrhuset | 5,56 m over ripa (vedlegg I 2 (a): minst 2,5 m) |
| Rød og grønn | På husveggen, med mørk skjerm bak | 1,87 m over skroget, høyst tre firedeler av topplanternas 5,56 m |
| Akterlanternen | På galgen, midt akter | Fri akterover |
| Fiskelysene, rødt over hvitt | På masta under topplanterna | 1,07 m mellom dem (minst 1); det hvite 4,15 m over ripa (minst 2) og 2,24 m over sidelanternene (minst 2,14) |

## 6. Kritikksløyfen (23.12.2026)

| Runde | Funnet i bildene | Gjort |
|---|---|---|
| 1 | Krana sto for langt ute på styrbord side, juksaplassene og galgens stag var i veien for hverandre, knapp høyde under fordekket | Krana inn fra 1,62 til 0,75 m fra midten, plassene og stagene flyttet, 1 cm mer høyde |
| 2 | Stevnjernet fulgte ikke baugen hele veien og fargene på den | Én linje fra forfoten til ripa, hver strekning i fargen den ligger på |
| 3 | Klasjsjekken: eksostårnet, renna fra bingen mot karet, stolene og konsollen, rekkverket på fordekket; navnefeltet lå over knekken i skroget | Tårnet 6 cm fram, renna hevet over karet, stoler, konsoll og rekkverk justert, feltet lagt over knekken. Klasjsjekken: 0 |
| 4 | Nattbildet og trekanttallet: fjernmodellen manglet lanterner, og rekkverket og mattene tok for mange trekanter | Lanterner på fjernmodellen, færre sider på rørene, enklere matter |
| 5 | Dekksreglene (`dekkplan.test.mjs`): fisken måtte bæres på tvers av dekket | Bingen, karet, bordet og luka på rad på styrbord side (B6) |
| 6 | I spillet: den åpne luka så stengt ut, for hullet spillet tegner, lå under lokket i modellen | Ankeret `hatch` hevet. Breisjarken hadde samme feil og er rettet; `dekkplan.test.mjs` sjekker det for alle båtene |
| 7 | `crewclip` og `sjobeinrom` i 15° krenging: en som hvilte ved ripa, fikk skuldra inn i ventilblokka på babord galgestolpe | Blokka på innsida av stolpen, der slangene kommer ned |
| 8 | I spillet (først sett av Gemini): mørke flekker på den hvite sida rundt koøyene og baugklysset | Skroget delt fint rundt dem (`ease_plates`), så den bakte skyggen blir ved ringen. Kysten på 15 m hadde samme flekk ved koøyene og er rettet |
| 9 | **Lengden** (funnet i steg 285b): hekkrullen, skansen og fenderlista regnes med i største lengde ([forskrift 30.06.2015 nr. 823 § 2](https://lovdata.no/dokument/SF/forskrift/2015-06-30-823)). Hun var 15,07 m, altså over 15-metersgrensa hun er bygd for å ligge under | Baugen 6 cm kortere og hekkrullen lenger inn: 14,99 m, målt på modellen. `qa/clip_snurrevad15.py` er rød når hun er for lang |
| 10 | Skarpe, mørke kiler i skivene på tromlene (funnet i steg 285b) | Skivene delt i ringer |

**Gemini** (ett svar, ni bilder; det første forsøket gikk ut på tid uten svar). Riktig: flekkene i runde 8. Målt og avvist: at tauet eller nota
gnisser mot noe (stråler langs taulinjene og fra tom og full trommel til hekkrullen treffer bare tauets egen blokk). Med vilje: tomme tromler (tauet
og nota kjøpes i steg 280 og synes i steg 281), lensportene (alle båtene på bildene har dem) og innmaten i sjøen. Feil sett: flåtene mangler ikke, de
står på taket. Gjelder alle båtene: når tre sløyer samtidig, strekker de to på sidene armene mot midten av det samme bordet (`08-plants.js`, steg 121).

**Kjent rest:** sett nøyaktig tvers fra siden (én vinkel, borte to grader til hver side) har skrogsida to tynne, stiplede streker, én
skjermpiksel brede, ved skottet under fordekket. Skallet er tett der (ingen åpne kanter), og de er sett i nettleserens programvaretegning, ikke på en telefon.

## 7. Selvvurderingen

| Del | Vekt | Poeng | Hvorfor ikke mer |
|---|---|---|---|
| Skrogets form mot bildene | 25 | 21 | Bilder av flere båter, ingen linjetegning; bunnen er antatt |
| Styrhus og mast | 20 | 17 | Innsida er enkel; fra rattet står formasten midt i ruta, som på de ekte |
| Dekk og arbeidsplass | 20 | 18 | Plassene til binge og kar følger spillets dekksregler, ikke én bestemt båt |
| Beslag, slitasje, farger | 15 | 12 | Slitasjen er lik på begge sider, og hun ser ny ut |
| Lanterner, regler, mål | 10 | 9 | Vekta er regnet, ikke hentet fra et stabilitetshefte |
| I spillet | 10 | 8 | Se kap. 8; ikke sett på en telefon |
| **Sum** | **100** | **85** | Grensen er 75 |

## 8. I spillet (23.12.2026)

Sett i 1280×800 og 800×1280 (`tests/artsbatshot.py snurrevad15`, også med `NIGHT=1`): i fart forfra og aktenfra, fra rattet, på dekket under fiske og om natta. Ingen GL-feil og ingen sidefeil. Bildene: `docs/okter/2026-12-23-285a/`.

- Folkene står ved sløyebordet, juksamaskinene og spyleslangen uten å gå inn i noe (`CREW3D.clipNow()` tom).
- Rød lanterne til babord, grønn til styrbord, hvitt i toppen og akter.
- Hun er låst (`lock`), er ingen av de andre båtene på sjøen (`npc:false`) og hentes bare når noen ber om henne.
