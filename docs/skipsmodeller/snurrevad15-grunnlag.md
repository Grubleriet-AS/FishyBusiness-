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

Trekanter (eksporten 23.12.2026): 119 320 nær, 40 000 på middels hold (tromlene medregnet), 4 083 langt unna. Fila er 6,8 MB og hentes bare når noen ber om båten (`npc:false`).

## 5. Lanternene

| Lanterne | Plass | Regel |
|---|---|---|
| Topplanterna (hvit) | På masta over styrhuset | 5,56 m over ripa (vedlegg I 2 (a): minst 2,5 m) |
| Rød og grønn | På husveggen, med mørk skjerm bak | 1,87 m over skroget, høyst tre firedeler av topplanternas 5,56 m |
| Akterlanternen | På galgen, midt akter | Fri akterover |
| Fiskelysene, rødt over hvitt | På masta under topplanterna | 1,07 m mellom dem (minst 1); det hvite 4,15 m over ripa (minst 2) og 2,24 m over sidelanternene (minst 2,14) |
