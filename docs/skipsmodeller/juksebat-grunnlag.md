# Den raske juksebåten: byggegrunnlaget (steg 272)

> Grunnlaget for `juksebat` («Rask juksebåt 9,6 m, 420 hk»), skriptet `tools/boats/juksebat.py`, etter malen i `teinekat-grunnlag.md`.
> Bestilt av Jonas 22.12.2026. Denne er laget for makrell og sei som flytter seg (planen: `docs/planer/nye-bater.md`).
>
> Kildekoder: **F** foto på en åpen nettside (bare sett på; ingen bilder ligger i repoet), **R** skriftlig kilde, **S** søkeutdrag,
> **J** Jonas' ord, **A** antatt (vanlig for typen, vårt valg), **M** målt på modellen.

## 1. Fakta om båten

| Hva | Verdi | Kilde | Følger for modellen |
|---|---|---|---|
| Type | Planende juksebåt i glassfiber: butt høy baug, lavt styrhus langt forut, tak over haleren, langt åpent dekk akter | F | Skiller seg fra sjarkene i silhuetten: løftet baug med svai i ripa, bue og mast på taket |
| Forbilde | [Makrellbåt på 10,65 m levert til Bergen i 2021](https://www.bairdmaritime.com/fishing-boat-world/other-fishing-methods/new-mackerel-boat-delivered-to-bergen-fisherman): 11 BT, 387 kW, sidepropeller for og akter, femten kar på 380 l | F, R | Formen er lest av bildet (tabellen under). Navnene står bare her |
| Lengde og bredde | 9,6 × 3,0 m | S (31-fots juksebåt: 9,60 × 3,0 m, 420 hk, tolv kar på 380 l, tre juksamaskiner) | `check()`: lengde innen 1 %, bredde 2,99 m med fenderlista |
| Dypgang | 1,1 m til propellen | A | Aksel og propell under en kort kjølfinne |
| Køyer | Fire | A (en annen 31-foting er bygd med lugar til tre: søkeutdrag fra fiskerforum.com om en garnbåt levert til Tromsø, S; siden selv kunne ikke åpnes). Den fjerde er sofaen i styrhuset, og er spillets krav til døgndrift | Synes ikke utenfra |
| Deplasement | 6,5 t tom | A (11 BT på 10,65 m, skalert) | `check()`: innen 5 % |
| Farger | Sjøgrønt skrog, limegrønt bånd under ripa og på bremmen, hvitt hus | A | Ingen annen kjøpbar båt er grønn. Den første utgaven var grafitt; på mørkt skrog forsvant formen i baugen |

### Hva bildet viser som den første utgaven ikke hadde

| # | På den ekte båten | Første utgave (22.12.2026) | Nå |
|---|---|---|---|
| 1 | Baugen er butt og skulderbred i ripa, nesten loddrett i forstevnen, med dypt hulslag under | Spiss baug med jevn skrå | `ykn` (bredden i knekken holder seg fram til nesen) og `side_y` med hulslag; forfoten 0,55 m bak nesen i vannlinja |
| 2 | En svart fenderlist rundt skulderen fra huset og rundt nesen | Tynn list langs hele sida | `K.dfender` på knekken, med egen list langs arbeidsdekket |
| 3 | Høyt dekk forut, svai ned til lavt arbeidsdekk akter | Jevn ripe | `SHEER` med svaien ved huset |
| 4 | Lavt hus med enkeltvinduer med runde hjørner, skrå front, farget brem | Mørkt vindusbelte, ruff foran huset | `hullkit.windows`, brem i sone 2, ingen ruff |
| 5 | Taket går akterover haleren og står på en ramme | Ingen | `canopy()`: ramme på ripa, rute på babord side, åpent mot haleren |
| 6 | Støpt bue med sidelanterner og radarhylle, tynn høy mast med stag | To rør | `arch()` |
| 7 | Rekke rundt fordekket, høy og utoverhellende | Lav rekke | `K.rail`, 0,60 m, to bommer |

Ikke tatt med: overbygget akter på bildet (dekket er åpent, så de seks juksaplassene ligger fritt).

## 2. Reglene som gjelder modellen

- Ingen ekte navn, merke eller logo; bare utsiden (konsollen, rattet og stolen synes gjennom vinduene).
- Ingen kjøpbart utstyr modellert inn. Juksamaskinene har bare festeplatene på ripa; haleren, karet, flåten, livbøyene og radaren settes av
  spillet. Plotteren og VHF-en er standard (`std`) og del av båten.

## 3. Avgjørelser

| # | Spørsmål | Valg |
|---|---|---|
| B1 | Husets dørk | Senket til 7 cm over arbeidsdekket, så huset er lavt og døra uten trapp |
| B2 | Haleren | Styrbord under taket (x 4,14), med spaker, skjerm og nødstopp på husveggen |
| B3 | Arbeidsflyten | Haler → stort bløggekar 1,23 m → sløyebord 0,73 m → luka 0,56 m, i alt 2,5 m (`dekkplan`, reglene fra steg 125c). Bordet på halerens side |
| B4 | Juksaplassene | Tre på hver side (x 3,56, 2,05 og 0,60 styrbord; 3,50, 2,10 og 0,85 babord). Fire i første utgave; målingen 22.12.2026 ga for lite på makrell (`docs/planer/nye-bater.md`) |
| B5 | Lasteluka | 1,20 × 1,10 m midt på dekket, smalere enn i første utgave så sløyeren får plass mellom den og bordet |
| B6 | Mannhullsleider | Sammenlagt leider på speilet babord; spillet legger et trinn under vannet (`LADDERS`) |

## 4. Målene

Tabellene står øverst i skriptet (`SHEER`, `zkn`, `ykn`, `YC`, `ZC_`, `zk`). Trekanter: 67 367 nær, 40 000 i mellommodellen, 3 455 i
fjernmodellen. Fila er 4,7 MB. V-bunnen er 17° midtskips.

## 5. Lanternene

| Lanterne | Plass | Regel |
|---|---|---|
| Hvit rundtlysende | På mastetoppen | 1,74 m over sidelanternene (vedlegg I 2 (d): minst 1 m) |
| Rød og grønn | På buens ytterside med mørk skjerm bak | 1,55 m over skroget, høyst tre firedeler av den hvites 3,71 m |
| Akterlanternen | På flaggstangen, babord akter | Åpen akterover; masta står 4,4 m unna |

## 6. Kritikksløyfen (22.12.2026)

| Runde | Funnet i rendringene | Gjort |
|---|---|---|
| 1 | Forstevnen falt for mye (forfoten 1,25 m bak nesen mot rundt en halv meter på bildet); mørkt skrog skjulte formen; bremmen for tykk | Ny `zk`, sjøgrønt skrog, brem 12 cm |
| 2 | Ruta i taket over haleren sto skjevt fordi den fulgte svaien; slangen hang ned i kassene; to flater i samme plan i trinnene | Rett underkant, slangen opp, øverste trinn litt smalere |
| 3 | Speilet tomt | Leider, løfteører, eksos |
| 4 | Dekkplanen: bordet sto på feil side av haleren, og linestampene på luka | Bordet til styrbord, luka 10 cm smalere, stampene akter for luka |

Klasjsjekken (`qa/clip_jukse.py juksebat`): 47 582 punkter; det som står gjennom noe, er rammene rundt rutene i skroget, gjennomføringene,
lukekarmen og innsiden av konsollen under fordekket, alle med vilje.

## 7. Selvvurderingen

| Del | Vekt | Poeng | Hvorfor ikke mer |
|---|---|---|---|
| Skrogets form mot bildet | 25 | 21 | Ett bilde, tatt skrått i fart; bunnen er antatt |
| Styrhus, bue og mast | 20 | 17 | Konsollen er enkel |
| Dekk og arbeidsplass | 20 | 16 | Overbygget akter er ikke tatt med |
| Beslag, slitasje, farger | 15 | 12 | Slitasjen er lik på begge sider |
| Lanterner, regler, mål | 10 | 9 | |
| I spillet | 10 | 8 | Se kap. 8; ikke sett på en telefon |
| **Sum** | **100** | **83** | Grensen er 75 |

## 8. I spillet (22.12.2026)

Sett i 1280×800 og 800×1280 (`tests/artsbatshot.py juksebat`): i fart forfra og aktenfra, fra rattet og på dekket under fiske. 67 367 trekanter nær, ingen GL-feil og ingen sidefeil.

- Juksamaskinene står på plassene i ripa (seks plasser, `jigZ`), og taket går ut over den forreste delen av dekket.
- Skipperen ser ut av ruta rett foran seg; stolpen står til babord for den.
- Redskapet over hekken (linesetteren) hviler på ripa: plassen ble flyttet 2,5 cm akter etter at `oppmodell` fant at ripa manglet under den.
- Navnefeltet på sida lå 35 cm inn på plassen for rederilogoen (`vessel3d` i enhetstestene). Det ble flyttet 45 cm forut, mellom merket og logoen.
- Toppfarten er 26 knop på en tur ut fra Finnsnes (`tests/artsbater.py`). «Synkronrulling» i 0,7 m sjø når hun ligger og jukser, er på nivå med plastsjarken (23° mot 25°).
