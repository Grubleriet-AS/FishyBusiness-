# Garnsjarken fra 1986: byggegrunnlaget (steg 272)

> Grunnlaget for `garnsjark` («Garnsjark 10,8 m fra 1986, 180 hk»), skriptet `tools/boats/garnsjark.py`, etter malen i `teinekat-grunnlag.md`.
> Bestilt av Jonas 22.12.2026. Denne er laget for breiflabb og blåkveite på stormaskede garn (planen: `docs/planer/nye-bater.md`).
>
> Kildekoder: **F** foto på en åpen nettside (bare sett på; ingen bilder ligger i repoet), **R** skriftlig kilde, **S** søkeutdrag,
> **J** Jonas' ord, **A** antatt (vanlig for typen, vårt valg), **M** målt på modellen.

## 1. Fakta om båten

| Hva | Verdi | Kilde | Følger for modellen |
|---|---|---|---|
| Type | Tradisjonell sjark i glassfiber: rundbunnet på hel kjøl, steil stevn, hus forut for midten, lav side der garna hales | F ([Store norske leksikon, «sjark»](https://snl.no/sjark), det første bildet) | Skrog med kjølen i snittet, propell i brønn, ror på hæl |
| Garnbingen | Høy hvit skanse rundt hekken med nesten loddrett forkant, bred rulle | F (samme bilde), S (35-foting fra 1976: binge til 75 garn) | `RAISE` 0,60 m over ripa, 3,9 m³ opp til rullen, `gearMax.garn` 80 |
| Lengde og bredde | 10,8 × 3,8 m | S (35-fotinger fra 1976–1984: 10,64 × 3,50 m; «bred type» 4,21 m) | `check()`: 10,79 m og 3,79 m med fenderlista |
| Dypgang | 1,7 m | A | Kjølens underkant |
| Deplasement | 14 t | A | `check()`: 14,0 t |
| Motor | 180 hk | S (152 hk i 35-fotingen fra 1976) | Tørr eksos opp gjennom taket |
| Farger | Oransje skrog under en svart fenderlist, hvit side over, oransje brem | F (snl.no, det andre bildet: en 36-foting) | Ingen annen kjøpbar båt er oransje |

### Hva bildene viser som den første utgaven ikke hadde

| # | På de ekte båtene | Første utgave (22.12.2026) | Nå |
|---|---|---|---|
| 1 | Hvitt sidebånd over fenderlista, farget skrog under | Én farge opp til ripa | Snittet har en egen knekklinje (`zkn`) med list, og hvit side over |
| 2 | Høy, avrundet skanse rundt garnbingen | Rett speil med lav heving | Hekken rundes de siste 0,9 m, skansen har egen forkant |
| 3 | Lav ruff med rundt vindu foran huset, rekke rundt fordekket | Ingen ruff | `trunk()` med to koøyer på hver side, rekke fra huset til baugen |
| 4 | Kraftig hvit mast ved husets akterkant med radarhylle og bom | Tynt rør | `mast()` med hylle, bom med talje over luka, vanter med strekkfisker |
| 5 | Enkeltvinduer med runde hjørner i gummi | Vindusbelte | `hullkit.windows` |
| 6 | Åpen, lav side midtskips med lave bøyler | Jevn rekke | Bøyler på ripa, slitestål der garna kommer inn |

Ikke tatt med: styttseglet på aktermasta (havsjarken har det), gummibåten.

## 2. Reglene som gjelder modellen

- Ingen ekte navn, merke eller logo; bare utsiden (konsollen, rattet og stolen synes gjennom vinduene).
- Ingen kjøpbart utstyr modellert inn: haleren, juksamaskinene, garna, stampene, karet, flåten, livbøyene og radaren settes av spillet.
  Rullen i hekken, galgen over bingen og bommen er båtens egne og står. Plotteren og VHF-en er standard (`std`).

## 3. Avgjørelser

| # | Spørsmål | Valg |
|---|---|---|
| B1 | Baugens høyde | 1,74 m over vannet. Første forslag var 2,10 m; **J** spurte 22.12.2026 om baugen ikke var ganske høy, og på bildet er forholdet mellom baug og midtskip lavere |
| B2 | Haleren | Styrbord, rett akter for huset (x 4,90), med spakene på husets aktervegg |
| B3 | Arbeidsflyten | Haler → bløggekar → sløyebord → luka, alt på styrbord side (reglene fra steg 125c) |
| B4 | Juksaplassene | To på babord side (x 3,02 og 4,30): styrbord side er garnas |
| B5 | Bingen | Garna babord, linestampene styrbord, på eget dekk 0,30 m over arbeidsdekket |
| B6 | Mannhullsleider | Sammenlagt leider på speilet babord; spillet legger et trinn under vannet (`LADDERS`) |

## 4. Målene

Tabellene står øverst i skriptet (`BASE`, `zkn`, `ykn`, `YW`, `KB`, `ZB`). Trekanter (eksporten 22.12.2026): 74 527 nær, 40 000 på middels hold, 3 878 langt unna; fila er 5,0 MB.

## 5. Lanternene

| Lanterne | Plass | Regel |
|---|---|---|
| Hvit rundtlysende | På mastetoppen | 2,70 m over sidelanternene (vedlegg I 2 (d): minst 1 m) |
| Rød og grønn | På husveggen under bremmen med mørk skjerm bak | 1,39 m over skroget, høyst tre firedeler av den hvites 4,22 m (3,16 m) |
| Akterlanternen | På flaggstangen, babord akter | Åpen akterover; masta står 5,6 m unna |

## 6. Kritikksløyfen (22.12.2026)

| Runde | Funnet i rendringene | Gjort |
|---|---|---|
| 1 | Speilet flatt og kantet, baugen for høy, luka så ut som et bord i teak | Hekken rundet, baugen ned 22 cm, hvit luke med sklisikre felt |
| 2 | En svart brettet flate der dekket stiger ved huset; en hylle i forfoten; stolen sto ut gjennom døra | Skansens innside holdt innenfor kappen, kimmingen ført inn i stevnen, stolen 18 cm fram |
| 3 | Forskipet hadde en bølge under vann; baugen fortsatt brattere enn på bildet | Kimmingen stiger jevnt fram til stevnen, baugen ned til 1,74 m |

Klasjsjekken (`qa/clip_jukse.py garnsjark`): 51 729 punkter; det som står gjennom noe, er spygattrosettene, ruffens og trinnenes fot,
ankerspillets fot og fenderlistas innside, alle med vilje.

## 7. Selvvurderingen

| Del | Vekt | Poeng | Hvorfor ikke mer |
|---|---|---|---|
| Skrogets form mot bildene | 25 | 20 | To bilder, ingen tegning; bunnen er antatt |
| Styrhus, ruff og mast | 20 | 16 | Konsollen er enkel; ett stort sidevindu på bildet er to her |
| Dekk og arbeidsplass | 20 | 17 | Galgen over bingen er vårt valg, ikke på bildet |
| Beslag, slitasje, farger | 15 | 12 | Slitasjen er lik på begge sider |
| Lanterner, regler, mål | 10 | 9 | |
| I spillet | 10 | 8 | Se kap. 8; ikke sett på en telefon |
| **Sum** | **100** | **82** | Grensen er 75 |

## 8. I spillet (22.12.2026)

Sett i 1280×800 og 800×1280 (`tests/artsbatshot.py garnsjark`): i fart forfra og aktenfra, fra rattet og på dekket under fiske. 74 527 trekanter nær, ingen GL-feil og ingen sidefeil.

- Garna ligger i bingen under galgen, haleren og sløyebordet står ved åpningen i styrbord ripe, og trappa ned fra styrhusdøra er fri.
- Den aktre livbøya hang utenpå skroget; den ble flyttet inn på innsida av bingen.
- Skipperen ser rett forover over ruffen.
- Toppfarten er 9,5 knop på en tur ut fra Finnsnes (`tests/artsbater.py`).
