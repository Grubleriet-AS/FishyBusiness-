# Teinekatamaranen: byggegrunnlaget (steg 272)

> Grunnlaget for `teinekat` («Teinekatamaran 9,2 m, 2 × 115 hk»), skriptet `tools/boats/teinekat.py`, etter malen i
> `plastsjark-grunnlag.md`. Bestilt av Jonas 22.12.2026: tre nye båter, «mer spisset inn mot spesifike arter». Denne er laget for
> taskekrabbe, sjøkreps og hummer (planen: `docs/planer/nye-bater.md`).
>
> Kildekoder: **F** foto på en åpen nettside (bare sett på; ingen bilder ligger i repoet), **R** skriftlig kilde, **S** søkeutdrag (selve
> siden var stengt for økta), **J** Jonas' ord, **A** antatt (vanlig for typen, vårt valg), **M** målt på modellen.

## 1. Fakta om båten

| Hva | Verdi | Kilde | Følger for modellen |
|---|---|---|---|
| Type | Teinekatamaran i glassfiber: to skrog, bredt lavt arbeidsdekk akter, styrhus forut, to påhengsmotorer | F, S | Eget skript; ingen annen båt i spillet har to skrog |
| Forbilder | [10 m × 4,50 m teinekatamaran til Hirtshals](https://fiskerforum.com/cougar-cat-for-hirtshals/), 23 kn, marsj 14–18; [6,99 × 2,99 m norsk leppefiskbåt](https://fiskerforum.com/compact-wrasse-catcher/) | F, R | Formen, skansen, vinduene, masta og styreplassen ute er tegnet etter det de viser. Navnene står bare her |
| Lengde | 9,2 m | S (britiske 9,2 × 3,6–3,7 m potting-katamaraner) | 9,41 m med motorene (`check()`: høyst +3 %) |
| Bredde | 3,6 m | S | 3,58 m med fenderlista |
| Dypgang | 0,5 m, motorene nede | S (0,4 m for skroget) | Vannlinja 0,50 m over kjølene |
| Deplasement | 4,2 t tom | A | `check()`: volumet under vannlinja innen 5 % |
| Maskin | 2 × 115 hk påhengs, 21 kn | F (23 kn på 10 m) | `F.outboard(…, 115)` på hver sin halvdel av plattformen |
| Farger | Skifergrått skrog, svart fenderlist, dyp hvit skanse, hvitt hus, skifergrå brem, oransje stripe over vannlinja | F (skansen og lista), A (fargen) | Sone 1 skroget, 2 stripa og bremmen, 3 skansen og huset, 4 dekket. Ingen annen kjøpbar båt er skifergrå |

### Hva bildene viser som den første utgaven ikke hadde

| # | På den ekte båten | Første utgave (22.12.2026) | Nå |
|---|---|---|---|
| 1 | Fordekket går i full bredde helt fram til én rett front; stevnene henger under hjørnene | To frie baugspisser med et hakk mellom | `nose()`: én front, bandet og lista rundt |
| 2 | Stevnen er hul med en forfot | Rett, skrå kant | `STEM` og `xof()` |
| 3 | Dyp hvit skanse over en svart gummilist, ren side under | Hele sida oransje | Sone 3, 0,29 m, lista 7 cm |
| 4 | Mange enkeltvinduer med runde hjørner i svart gummi | Et svart belte rundt huset | `hullkit.windows` |
| 5 | Kraftig støpt mast på en bue, med hyller | Tynt rør | `arch()` |
| 6 | Styreplass ute ved haleren | Ingen | Kassa ved døra med to spaker, skjerm og nødstopp |
| 7 | Rustfri slitasjeplate der teinene tas inn | Ingen | Over styrbord ripe ved haleren |

## 2. Reglene som gjelder modellen

- Ingen ekte navn, merke eller logo; bare utsiden (konsollen, rattet og stolen synes gjennom vinduene).
- Ingen kjøpbart utstyr modellert inn: teinehaleren, teinene, karene, flåten, livbøyene og radaren settes av spillet på plassene.
  Plotteren og VHF-en er standard (`std`) og del av båten.
- Lanternene på lovlige plasser (kap. 5). Ankrene spillet leser: `anchors()` i skriptet.

## 3. Avgjørelser

| # | Spørsmål | Valg |
|---|---|---|
| B1 | Glassfiber eller aluminium? | **Glassfiber**, som forbildet (`hullMat: 'glassfiber'`). Formene er støpte: runde hjørner, brem med bue, mast i ett |
| B2 | Skroget | Én flate gjennom begge skrogene, tunneltaket, plattformen, skansen og dekkene (`hullkit.shell` og `nose()`), 0,06–0,08 m mellom stasjonene |
| B3 | Porten i akterskansen | Midt mellom motorene, 0,92 m bred, med løst bord: der settes teinene |
| B4 | Styreplassen inne | Til babord, midt bak babord frontrute; døra akter til styrbord, rett ved haleren |
| B5 | Arbeidsflyten | Teina tas inn over slitasjeplata ved haleren (x 4,62), tømmes på sorteringsbordet rett akter (x 2,98–3,62), stables på gummimattene og settes gjennom porten |
| B6 | Lufteventiler på taket | Tatt ut: flåten står der |

## 4. Målene

Tabellene står øverst i skriptet (`SHEER`, `ysh`, `zc`, `zk`, `zt`, `STEM`). Trekanter: rundt 93 000 nær (plastsjarken 76 600), mellom- og
fjernmodellen etter grensene i `sulebas-bygging.md` kap. 15.

## 5. Lanternene

| Lanterne | Plass | Regel |
|---|---|---|
| Hvit rundtlysende | På masta | 1,90 m over sidelanternene (vedlegg I 2 (d): minst 1 m) |
| Rød og grønn | På husets sider under bremmen, mørk skjerm bak | Høyst tre firedeler av den hvites høyde over skroget |
| Akterlanternen | På flaggstangen, babord akterskanse | Åpen akterover |

## 6. Kritikksløyfen (22.12.2026)

| Runde | Funnet i rendringene | Gjort |
|---|---|---|
| 1 | Bygd på nytt; formen lest mot bildene (kap. 1). Døra var en flat plate, veggen ved siden av tom | `hullkit.door`: gummi, ramme, hengsler, sparkeplate, rute med runde hjørner; styreplass ute, rister, landstrøm |
| 2 | Sklimatta på fordekket stakk ut gjennom skroget ved hjørnet; stevnen kantete; skjøt i lista ved hjørnet | Matta følger skansens fot; tolv rader under slaget; gummistykke rundt hjørnet |
| 3 | Hjørnestykket klemt sammen | Bygd som rund overgang (`F.loft` med egen retning per snitt) |
