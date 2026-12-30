# Byggingen av pilotbåten: slik ble kystnotbåten på 38,55 m laget (30.10.2026)

> **Modellen er bygget på nytt 24.12.2026** (`havflaaten-grunnlag.md`). Det som står her om formen og delene, er forrige utgave; kildene, valgene og arbeidsmåten gjelder fortsatt.

Dette dokumentet beskriver hele byggingen av pilotbåten `ringnot38` (`tools/boats/ringnot38.py`), fra første bilde til båten
lå i spillet, slik at neste båt kan bygges på samme måte og med de samme kontrollene. Det er skrevet for den som skal bygge en
ny Blender-modell av et fiskefartøy, og for den som skal lage dokumentet for den båten. Målene og avgjørelsene for akkurat
denne båten står i `docs/skipsmodeller/sulebas-pilot-grunnlag.md` (grunnlaget, kap. 4.0 med alle målene, kap. 7.1 med alle
rundene i kritikksløyfen). Kravlista for alle fiskefartøy står i `docs/skipsmodeller/planliste-fiskefartoy.md`, og
rørledningen for Blender-modeller i `docs/systemer/3d-baater-og-animasjon.md` og `/blender`.

Ærlig oppsummering først: båten er bygd etter 20 fotografier og en byggerapport, uten tegning. Formen og plasseringen av alt
som kunne måles på bildene, ligger på fotoene (overlegget i kap. 5 viser det). Resultatet kunne likevel vært bedre med en
høyere grad av nøyaktighet og oppløsning, se kap. 10: alt på tvers av båten er anslått fordi ingen bilder viser henne rett
forfra, rett akterfra eller rett fra styrbord; dekksutstyret er plassert etter skråbilder; og modellen har bare farger per
hjørne, ingen teksturer, så plater, sveis, rust og slitasje mangler (F2 i grafikkplanen). Med generalarrangementet (GA) og
materialer ville den samme arbeidsmåten gitt en modell som er vanskelig å skille fra fotoet.

## 1. Rammene

- **Grafikkplanen** (`docs/planer/grafikk-batmodeller.md`): F0 målte at geometrien ikke er flaskehalsen på nettbrettet
  (OnePlus Pad 3: 50 fps med 224 000 trekanter), så budsjettet er rundt 300 000 trekanter nær for egen båt, 40 000 middels og for
  NPC-båter (F1). F4 er pilotbåten. Materialer (F2) og skygger (F3) kommer etter.
- **Avgjørelsene før bygging** (grunnlaget kap. 3): B1 = C, båten bygges i riktig størrelse og plassen i spillet avgjøres etterpå
  (typen er låst i `VESSELS`); B2 = fargene som forbildet (blått skrog, hvit stripe, rødt bunnstoff; spilleren kan male om).
- **CLAUDE.md-reglene som gjelder:** ingen ekte navn, kallesignal eller logo i modellen (spillet skriver spillerens på
  navnestripene, `names`); bare utsiden; ingen kjøpbart redskap modellert inn; de lovpålagte lanternene på riktige plasser
  (`lights`, kap. 6 i grunnlaget, etter FOR-1975-12-01-5 lest på Lovdata).

## 2. Kildene og hva hver kilde gir

| Kilde | Gir | Gir ikke |
|---|---|---|
| Byggerapporten (fem skjermbilder) | LOA 38,55, Lpp 34,00, B 9,50, dybde 4,30/6,60, GT, tanker, maskin, propell, thrustere, kraner, vinsjer, elektronikk | dypgang, høyder over dekk, plassering av noe |
| Sidebilde rett fra babord under fart (42432bd5, 3392 × 2400) | **alle lengder og høyder** i fast skala (80,47 px/m): spring, stevn, stripe, dekk, styrehus, master, kraner, pipe, åpninger | alt på tvers, styrbord side |
| Slippbildene fra styrbord og babord (226293a9, 9d43d29b) | undervannsskroget: bulb, bunn, propell i brønn, ror, thrusterrist, merker, anoder; de store vinduene da båten var ny | skala (perspektiv) |
| Flybildet (82e91969) | dekket ovenfra: arbeidsdekket på styrbord, kassen på babord, kranene, vinsjene, flåtene, nottrakta | høyder |
| Skråbilder fra låringene og baugen (1000a4bd, 8cdb9214, 274df4a7, 4929aa51, 5e85f70b m.fl.) | det som er bak og under: hekken, pipa, gangbanene, trappene, hull i rekka | mål (bare forhold) |
| Nærbilder (95c900de, 47d6785c, 7b36cbe5, 3bd16b40, c6db804c, 5f57d449, a5d2b0af, e90097a6, 6adcfa72, da0277c0) | form på master, pipe, nottrakt, kraftblokk, plattform, styrehusets bakside, vinduene | |
| Pressebildet (0b9f58de, rendering) | styrbord baug ovenfra, bekrefter arbeidsdekket | |

Regelen som kom ut av dette: **ett bilde rett fra siden i kjent skala er verdt mer enn ti skråbilder.** Alt som ble målt på
sidebildet, stemte på første forsøk; alt som ble anslått fra skråbilder, måtte rettes to til tre ganger (arbeidsdekket, den
forreste kranen, nottrakta, tankene). Neste båt: be om sidebilde fra begge sider, rett forfra, rett akterfra og rett ovenfra
før byggingen begynner, og helst GA-tegningen, som låser alt på én gang.

## 3. Rammen og målingen

- **Modellens ramme:** x forover fra akterspeilets akterflate, y til babord, z opp fra basislinja (kjølens underside).
  Vannlinja z = 3,85 (lest av bildene; byggerapporten gir ikke dypgang). `to_game` snur til spillets ramme (x styrbord, y opp fra
  vannlinja, z akterover, midtskips i origo).
- **Skalaen i sidebildet:** stevntoppen og akterspeilet gir px/m; en kjent høyde (shelterdekket 6,60 m fra byggerapporten) gir
  v-origo. Da leses hvert punkt som (x, z) i meter direkte av bildet. Skriptet `scratchpad/r38/mcrop.py` beskjærer bildet med
  et rutenett i modellmeter; `gcrop.py` det samme i piksler for bilder uten skala.
- **Automatisk lesing der det går:** den blå toppen (shelterdekkets kant) og den hvite stripen ble lest hver 0,5 m etter fargen
  (`lines.txt`): det er slik springen ble funnet (dekkslinja 7,39 m ved hekken, 6,54 m midtskips, 8,13 m ved stevnen). Det eldre
  sidebildet viste den samme buen, så den er ikke linseforvrengning. Vinduene i sida ble funnet som mørke løp langs en linje.
- **Perspektivbilder:** et forsøk på å løse kameraet (`pnp.py`, `camfit.py`) ga 50–100 px feil fordi skjermbildene er
  beskåret og hovedpunktet ukjent. Det ble lagt bort; skråbilder brukes til form og rekkefølge, ikke til mål.

## 4. Byggingen, sone for sone

Rekkefølgen var skrog → undervann → dekk → overbygg → master → dekksutstyr → akterdekk → merker → beslag. Hver sone ble rendret
og sammenlignet før neste.

### 4.1 Skroget: én glatt flate

- Snittene akter for 28 m er superellipser mellom kjøllinja (`LOW`), vannlinjebredden (`HBW`) og dekksbredden (`HBD`) med en
  fyldighetseksponent (`NX`) som gir V akter og kasseform midtskips; over vannlinja en kurve opp til shelterdekket og videre opp
  skansekledningen. Akterspeilet (x < 2,6) har flat bunn og en knekk ut til sida (hekkbildet), ikke en rund.
- Forskipet er grunnsnittet ved 28 m trukket inn mot stevnen med en fyldighet per høyde (`PW`): fin forfot, full baug under utfallet.
- **Bulben er slått sammen med forskipet i én flate:** begge gir en signert halvbredde per høyde, og `smax` (en glatt maksimum med
  fillet `KF` = 0,70 m) gir overgangen. Da vokser bulben ut av forfoten med en myk rand hele veien, og halsen mellom bulb og stevn
  blir en hul kurve. Første versjon var en egen torpedo hengt under baugen; Jonas: «ALT for dårlig». Snittene deles i stykker
  (`pieces`) der flaten krysser senterlinja, så bulbens nese og baugen over blir egne nett som møtes i halsen (`neck`).
- Sida er **usymmetrisk**: `z_bw(x, sg)` gir sidas topp per side; styrbord har lav skansekledning (0,35 m) langs hele
  arbeidsdekket fra notbingen til bakken, babord den høye sida.
- Fargegrensene (bunnstoff, tynn hvit linje, den brede stripen med egen spring) er rader i nettet (`resample` med bånd), så
  kantene er skarpe uten teksturer. Strekene i stripens ender og høyt på baugen er flekker lagt på flaten (`hull_patch`).

### 4.2 Hullene: ekte åpninger, ikke svarte flekker

Jonas: «ikke bare bruk svarte teksturer». Hvert hull (`holes()`: side, x0, x1, z0, z1, hjørneradius, slag, dybde) skjæres ut av
skroget med et prisme langs sidas normal (boolsk DIFFERENCE, EXACT). Løseren legger et lokk over hullet som om skroget var
massivt; lokket bærer utskjærerens eget materiale og slettes etterpå (`apply_cut`). Så bygges lysningen: platekanten (3 cm) og
rommet bak etter slaget: `box` (mørkt rom med bakvegg), `louvre` (lameller), `glass` (karm og glass), `pocket` (ankeret i
lomma), `door` (hvitt dørblad i nisjen), `thru` (gjennom skansekledningen, dekket synes bak). Lensportene i bingeveggen og
klyssene er `thru`. Prismene gjennom skansekledningen skjærer også innsida (`decks`).

### 4.3 Dekkene

Shelterdekket (6,60 m midtskips) er lukket hele veien fram. Øvre dekk (`ZD`, nesten flatt, 8,66 til 8,72 m) ligger over kassen:
bak huset er kassen hele bredden, under og forut for huset bare til babord for `y_c(x)` (husets styrbord vegg, så kassens vegg
ved y −0,6), og arbeidsdekket på styrbord ligger på shelterdekket med blått rørrekkverk på skrogkanten. Bakken (`X_FC` = 26 m)
har akterskott med dør og vinduer. Dekkene har 12 cm bue (`camber`). Rekkene er rørrekker med stolper (`pipe_rail`, `rail`).

### 4.4 Overbygget

Huset på øvre dekk (11,73–20,35 m) med runde hjørner (`rrect`), vinduer og dører. Dekk B (11,05 m) er en plattform rundt hele
styrehuset med kantplate og rekkverk, skåret ut rundt nottrakta på styrbord, og ført akterover som gangbane på to stolper på
begge sider, med en lavere balkong på husets tak under. Styrehuset: glass fra 11,95 til 13,18 m som heller utover på alle sider
(`lean`), bred front i fasetter (`wh_plan`, superellipse), stolper mellom alle vinduer også på baksida, dør på babord, innervegg
med åpning ved vinduene (`lining`), taket med blå kantbånd som skrår 0,6 m opp innover til kompassdekket (`ZR` = 14,02) med
rekkverk, kallesignalskilt og sidelanterner med skjermer på takskråningen.

### 4.5 Master, kraner, utstyr

Formasta med skrå forkant, to plattformer med kantplater og rekkverk, trinn, lyskastere, horn, topplanterne. Radarmasta som to
platetårn (åttekantede, avfaset) med plattform, kuppel på søyle, stigemast med røde lys, kuppel nr. 2 på stang, radarer, pisker
og GPS. Akterkranen med avsmalnende kassefot, bom til knekken, jib foldet akterover, svingarm til kraftblokka over nottraktas
munning. Den forreste kranen med fot nær midtskips på bakkens akterkant og bom svingt ut til sida. Pipa som trapes med to
svanehalsrør. Nottrakta helt på styrbord side av styrehuset med munningen akterover i vindushøyde. Vakuumtankene som korte
tanker hengende under plattformen ved husfronten. Hopper, slangetrommel, varpevinsjer, trapper, ankervinsj på bakkhuset,
notvinsj på bakken, tausnelle, runde luke, livbøyer, redningsflåter, rød kiste, MOB-båt med davit, notbinge med skillevegg,
bøyer, ruller, A-ramme med akterlanterne og leider på hekken.

### 4.6 Undervann og merker

Skeg, boss, aksel, CPP-propell (`F.propeller`), profilror (NACA-tykkelse) med endeplate, anoder (ror, skeg, side, bunnkant),
slingrekjøler, to tunnelthrustere med rist lagt på den buede flaten (`tunnel_on_hull`), sjøkister, sonartrunker. Merkene fra
`fittings.py`: dypgangsskalaer på baug og hekk (`F.draft_scale`), thrusterringer, V-er, bulbmerke.

### 4.7 Felles beslag

Alt som finnes i `tools/boats/fittings.py`, brukes derfra: propell, anoder, merker, nottrakt (`net_funnel`), kraftblokk
(`power_block`), radomer, pisker, GPS, lyskastere, leider, slangetrommel. Første versjon hadde egne varianter av seks av dem;
det ga ujevn kvalitet mellom båtene og ble byttet ut til slutt. Regel for neste båt: slå opp i `fittings.py` før noe bygges.

## 5. Kritikksløyfen

Dette er den viktigste delen å ta med videre. Etter hver endring:

1. **Rendre fra fotovinklene** (nå `tools/boats/qa/shots.py` for K1–K7; for piloten `scratchpad/r38/shape.py`, ett navn per vinkel: `sq`, `pq`, `aer`, `slipq`, `sternv`, `sqz`,
   `whaft`, `chute`, `fcrane`, `fmast`, `rmast`, `sbowair`, `pmid`, `ustern`, `fcair`): himmellys 0,45, eksponering −1,0, så
   det hvite ikke brenner ut. Sammenlign med fotoet side om side; skriv ned hvert avvik.
2. **Overlegg mot sidebildet** (`overlay3.py x0 x1 z0 z1 px/m`): ortografisk rendring fra babord i den målte skalaen, lagt over
   fotoet som blanding og som røde omriss (`ov_blend.png`, `ov_edge.png`). Kjøres etter hver runde, i hel lengde og i utsnitt
   (baugen, kranen, styrehuset). Ligger omrisset på fotoet, er målet riktig; ligger det ved siden av, er noe flyttet.
3. **Klasjsjekk** (`clipcheck.py`): hvert punkt i dekksutstyret, mastene og akterdekket prøves mot styrehusets plan, dekk B's
   kantplate og huset under; rekkverkene mot traktas rør. Skal være 0. Første kjøring fant 147 (nottrakta gjennom styrehuset,
   Jonas så det før meg).
4. **Punkttelling og eksport** (`count.py`, `ringnot38.py fast dry export`): nær, middels (`lodm`), fjern, og at eksporten går.
5. **Rendring i rått lys for å finne svarte flater:** en vegg som rendret svart, var to flater i samme plan (husets kassevegg
   oppå dekkets). Metoden som fant den (`dbg9.py`, `dbg12.py`): skjul objekt for objekt, slett flata, rendre igjen. Regel:
   aldri to flater i samme plan; den ene veggen slutter 11 cm under den andre.

Sløyfen gikk 22 runder på denne båten; hver runde står i grunnlaget kap. 7.1 med bildet den gikk mot og hva som ble funnet. De
største feilene som sløyfen fant: bulben som egen kropp, nesten rett dekkslinje (ekte spring), arbeidsdekket bare mellom huset og
bakken (det går hele sida), den forreste kranen på feil side, nottrakta på feil plass to ganger, tankene som rør fra dekket,
tårnene runde i stedet for platetårn, flåtene oppe på gangbanen i stedet for på balkongen.

## 6. Eksport og spillet

- `python3 tools/boats/ringnot38.py fast export` bygger nærmodellen (`BOAT0`, `GLASS0`), baker skygge i hjørnene, lager
  `lodm` med Decimate til 40 000 trekanter (første båt som har den) og fjernmodellen (`build(False)`: grovere snitt, uten
  rekkverk, lameller, stolper), skriver GLB-en med anker-data (`anchors()`: `eye`, `skipperAt`, `crewSpots`, `lights` typet,
  `doors`, `names`, `deck`, `hauler`, `filler`, `bower`), base64 til `src/data/boat-ringnot38.b64` og sidebildet til
  `-side.b64`.
- Malen (`src/index.html`) får `glb-ringnot38` og `pic-ringnot38`; `VESSELS.ringnot38` (låst) i `core/02-species-gear.js`;
  `SPEC3D.ringnot38` (parametrisk reserve) og `HELM_KIT` i `vessel3d.js`; patchnotes; `COVER` i `tests/run.py`.
- Tall: nær 119 302 trekanter (357 906 punkter i spillet), middels 40 000, fjern rundt 13 600 punkter. `vessel3d` måler skroget
  36,67 m i vannlinjebåndet mot 38,55 over alt fordi stevnen heller over bulben; testen tillater nå 6 %.
- Tester: `vessel3d ringnot38`, `brotest ringnot38` (hode under taket, utsyn), `lanterntest`, `vesseltest`, enhetstestene;
  `tests/r38shot.py` tar skjermbilder i spillet i begge formater.

## 7. Det som gikk galt, og regelen det ga

**Godkjenningsgrensen (Jonas 01.11.2026): ingenting under 75/100 er godkjent.** Hver revisjon slutter med en ærlig selvvurdering i grunnlaget; under 75 er båten ikke ferdig, og økta tar neste runde i kritikksløyfen på det som trekker ned. Ingen av de vurderte båtene har nådd grensen (plastsjarken 66, havsjarken 64, hurtigsjarken 62; trebåten, skiffen og snekka fikk ingen karakter).

| Feil | Regel |
|---|---|
| Bulb som egen kropp med skarp skjøt | Skroget er én flate; alt som vokser ut av det, slås sammen med `smax` |
| Målte fra skråbilder; måtte rette tre ganger | Mål bare på bilder rett fra siden i kjent skala; skråbilder gir form og rekkefølge |
| Svarte flekker for åpninger | Alle åpninger er ekte hull med lysning og rom |
| Trakta gjennom styrehuset | Klasjsjekk etter hver runde |
| Svart vegg | Aldri to flater i samme plan |
| Egne varianter av beslag som fantes | Slå opp i `fittings.py` først |
| Lokket den boolske løseren la over hullet | Utskjæreren får eget materiale; flatene med det slettes |
| Fjernversjonen vokste over gamle grenser for hver runde | Fjernversjonen bygges med egne tall (`_F`, `nb`/`nu`, uten rekkverk); grensene står i `vessel3d.py` og grafikkplanen, ikke i hodet |
| Tolket det Jonas ba fjernet feil (tankene) | Spør hva fotoet viser før noe fjernes helt; bygg det slik det faktisk er |

## 8. Hva neste båt trenger før byggingen begynner

1. Sidebilde rett fra **begge** sider i høy oppløsning, rett forfra, rett akterfra, rett ovenfra (drone), og slippbilde. Helst
   GA-tegningen (legges ikke i repoet, bare målene).
2. Byggerapport eller registerdata: LOA, Lpp, B, dybde, dypgang, GT, maskin, propell, thrustere, vinsjer, kraner.
3. Grunnlagsdokumentet etter malen i `sulebas-pilot-grunnlag.md`: fakta, regler, avgjørelser B1–B5, sonene, kravlista med
   ✓/½/✗, lanternene, godkjenning, mangler.
4. Skriptet etter `ringnot38.py`: linjene som tabeller i meter med kilden i kommentaren, `holes()` for alle åpninger, felles
   beslag, `build(fine)` med fjernversjon, `anchors()`, `export`.
5. Kritikksløyfen fra første rendring, ikke til slutt.

## 9. Tidsbruk

Hele byggingen tok én lang økt (30.10.2026): grunnlag og måling om formiddagen, skroget og overbygget midt på dagen, 22 runder
i kritikksløyfen om ettermiddagen og kvelden, ferdigstilling og spill-integrasjon til slutt. Omtrent en tredjedel av tida gikk til
å rette det som var anslått fra skråbilder; den tida spares med riktige bilder fra start.

## 10. Det resultatet mangler, og hva som ville gjort det bedre

Resultatet kunne vært bedre med en høyere grad av nøyaktighet og oppløsning i kildene og i modellen:

- **Nøyaktighet på tvers.** Bredden på husene, plattformen, kassen, plasseringen av lufteåpningene akter på styrbord, trinnene
  og åpningen i baksida er anslått fra skråbilder. Et bilde rett forfra, rett akterfra og GA-tegningen ville låst dem.
- **Dekksutstyret.** Plassene på arbeidsdekket, bakken og kompassdekket er lest av flybildet og skråbilder uten skala. Et bilde
  rett ovenfra i kjent skala ville gitt dem på centimeteren.
- **Oppløsning i modellen.** Rekkverk, stolper, lameller og beslag er bygd med få segmenter for å holde budsjettet; med
  budsjettet på 300 000 trekanter kunne skroget hatt tettere snitt ved bulben og hekken, og beslagene rundere.
- **Materialer.** Modellen har bare farger og glans per hjørne. Plateskjøter, sveis, rust, slitasje, matte og blanke felt,
  skitt under utløpene, gulnet hvitmaling: alt dette er det som gjør et foto til et foto, og ingenting av det finnes før F2
  (materialer med UV-er og normalkart) og F3 (skygger) er inne. Da må skroget få UV-er mens det bygges.
- **Det som ikke ble bygd:** vindusviskere og klarsiktsruter, lufterør og kabelbaner, brannutstyr, gassflasker, landgang, flagg,
  vant og barduner, livliner, avvanner og renner, bløggeplass; ringnotens tilleggslys (vedlegg II) er ikke lest på Lovdata.

Med de kildene og de materialene ville den samme arbeidsmåten gitt en modell som er vanskelig å skille fra fotografiet.

## 11. Lært av revisjonen av trebåten (31.10.2026)

Revisjonen av `trebat` (`snekke23.py`, `trebat-grunnlag.md`, `trebat-bygging.md`) var den første båten etter piloten, og den første
uten et eneste bilde. Dette gjelder alle båter som revideres eller bygges etter den.

**Uten bilder: kontroller mot dataene.**
- Skriv en `check()` i skriptet som regner modellen mot `VESSELS` og tabellene: lengde over alt, største bredde, dybde, og **volumet
  under vannlinja mot deplasementet** (snittenes areal, Simpson langs lengden, ganget med 1,025). Den fant at det gamle skroget ga
  3,26 t mot 1,9 t i dataene, en feil ingen hadde sett fordi ingen hadde regnet. Rett formen (kjølens dybde, reising, kimming), ikke
  dataene, med mindre en kilde sier noe annet.
- Overlegget mot en linjetegning tegnet fra tabellene sjekker at modellen følger sine egne mål. Si i grunnlaget at det ikke er et foto.

**Klasjsjekken må måle riktig.**
- Mål avstanden fra punktet til bordenes innside **langs normalen i snittet** (nærmeste punkt på snittkurven), ikke vannrett ved samme
  høyde: den vannrette målingen ga tusenvis av falske treff der bunnen er nesten flat.
- Unnta bare det som skal ligge utenpå (lister, nagler), etter materialet.
- Det som var galt, hadde nesten alltid samme årsak: **en del målt midt på seg selv der skroget smalner** (akterskipet, baugen) eller
  der sida har utfall. Mål bredden i den smale enden og i den laveste høyden delen når, og sett spant inn etter hvor fort sida smalner.

**Klinkbygd skrog som én flate** (oppskriften står i `snekke23.py`, `hull`): ett rutenett per side med rader etter bordgangene, to
rader i hvert land (bordkanten mellom dem), bordet skrått fra landet til neste land, innsida trukket inn bordtykkelsen langs normalen.
Hvert bords hette lander på sponningen i sin egen høyde (`eaten`, `land_g`), og landet høvles bort de siste 0,45 m (gangene).
`remove_doubles` og `dissolve_degenerate` rydder bordene som har sluttet; skjær vannlinja med `bisect_plane` så tjæra får skarp kant
i stedet for trapper av flater.

**Spillet stiller krav til modellen som ikke står i planlisten.** Slå dem opp før lanterner, stenger og soner plasseres:
- **Rorkulten svinger 41° hver vei** (`13-instruments.js`: `wheelA × 0,3`, høyst 2,4 rad). Ingenting på akterdekket innenfor
  rorkultens lengde fra rorhodet.
- **Vimpelregelen** (`mastTop`): en hvit lykt som står høyere enn flaggstanga og mer enn 1 m fra den, regnes som en mast, og båten får
  vimpel (`penshot`). Åpne båter skal ha stanga høyest.
- **Registreringsmerket** (`regmarktest`): flater utenfor sone 1 som vender ut der merket skal stå, teller som noe som stikker ut.
  Nagler, bordkanter og annet malingen går over, skal være i skrogets sone.
- **Middelsmodellen** (`vessel3d`): delene (rorkult, propell) tegnes oppå `lodm`, og summen må holde 120 000 punkter. Sett
  `bpyutil.LODM_TRIS` lavere i skriptet når båten har deler.
- **Skroget** måles i båndet −0,3 til 1,5 m over vannlinja: −6 % til +3 % av lengden og ±5 % av bredden.

**Lanternene på små båter:** under 12 m skal den hvite rundtlysende stå minst 1 m over sidelanternene når den føres sammen med dem
(COLREG vedlegg I 2(d)). Den gamle trebåten hadde 0,84 m. Legg en sjekk i `check()`. Unntaket «under 7 m» gjelder ikke en båt på
nøyaktig 7,00 m.

**Miljøet og testene.**
- `bpy 4.5.4` krever Python 3.11: `uv venv -p /usr/bin/python3.11 /opt/bpyenv && VIRTUAL_ENV=/opt/bpyenv uv pip install bpy==4.5.4 pillow`.
- **Kjør aldri Blender-rendring og en SwiftShader-test, eller to SwiftShader-sider, samtidig.** Skjermbildene går ut på tid (120 s)
  og testen blir rød uten at noe er galt. Kjør testene etter hverandre i bakgrunnen med logg per test.
- Tidsbruken for én båttype: `vessel3d` 4 min, `brotest` 3, `lanterntest` 1, `vesseltest` 2, `regmarktest` 1, `penshot` 10–12,
  `jigshot` 13, `potshot` 10, `anchor3d` 7–12, `deckshot` over 50 (alle båter, går ut på tid; kjør den bare når dekksplassene er endret).
- **Skill det som var rødt fra før:** legg en `git worktree` av utgangspunktet, bygg den, og kjør de røde testene mot den med
  `KYST_DIST=<worktree>/dist`. Da vet du hva du har gjort, og hva som var der.
- Ta før-skjermbildene fra spillet **før** eksporten (bygget har fortsatt den gamle modellen). `tests/t23shot.py` (`TAG=for`/`etter`)
  er malen for begge formater, utenfra og fra skipperens plass.
- Sjekk at arbeidsgrenen har spillet: grenen kan stå på første commit, og da må den bygges på den nyeste grenen.

**Størrelsen.** Startbåten gikk fra 0,85 til 5,3 MB. For båter alle laster ved start (trebåten, skiffen), se på stasjonstallet
midtskips der skroget er nesten rett, før detaljene ellers tas ned.

## 12. Lært av revisjonen av skiffen (31.10.2026)

Revisjonen av `skiff` (`skiff59.py`, `skiff-grunnlag.md`, `skiff-bygging.md`) var den andre uten bilder, og den første der modellen
viste seg ikke å være i bruk i spillet. Dette gjelder alle båter etter den.

**Sjekk at spillet faktisk viser modellen du reviderer, før du begynner.**
- Før-bildene fra spillet viste den gamle håndlagde JS-skiffen, ikke Blender-modellen: `glbHas` husket «nei» fra før modellfilene var
  hentet (`bootData`), og `VGEO.skiff` ble bestemt da siden lastet. Feilen hadde stått i to dager uten at noen så den. Spør spillet
  (Playwright: `glbHas(t)`, `G3.SK.hullT`, `geoOf(t)`) og se på før-bildene med det i tankene: ligner de skriptets rendringer?
- En båt som tegnes av et håndsett (`hand`, `12-skiff.js`) henter skrog, ratt, glass, skjermer og plassene fra modellen bare når
  `buildSkiff`/`handKit` finner den. Øyet på broa kommer fra `GEO(type)`; sjekk at det står bak konsollen, og at skjermene synes over
  knappene (`hp`).

**Gå gjennom det arvede like kritisk som det nye.** Skjermene i det gamle skriptet hadde toppen mot skipperen og vendte ned (planet var
lent feil vei; `nrm` snudde bare flaten). Jonas så det, ikke sløyfen. Sjekk for hver plate hvilken vei den vender mot den som ser på den.

**Alt skal være festet slik det er på en ekte båt.** Vindskjermen svevde 6 cm over konsollen, og bøylens bein sto i lufta utenfor den.
For hvert beslag: hva holder det, og hvor går boltene? Et bilde rett mot festet (nærbilde i `shots.py`) avslører det.

**Spillets utstyr på modellens plasser må gi en arbeidsflyt som går an.** Sløyebordet (`work.table`) sto bak skipperen oppå setet, og
blødekaret ved setet. Se på skjermbildene fra spillet med fisket for øye: fiskeren ved ripa og haleren, blødekaret ved ham, sløyebordet
med plass å stå, fangstkaret med is ved bordet, avfallet over ripa. Gir spillets bord ingen god plass, får båten sitt eget (`work.own`,
`top`), som trebåten og skiffen.

**Klasjsjekken må også prøve skrogets egne flater.** En kolonne for en luke (±0,58 m) ble ikke klemt inn der båten smalner, og en
strimmel av kastedekket stakk ut gjennom sida forut. Sjekken prøvde bare utstyret. Alle faste kolonner og rader i et nett skal klemmes
inn til det som omgir dem, og sjekken skal ta med dekkene og foringen i skrogets nett.

**Flaten skal ikke bytte oppdeling brått.** Radene opp sida sto på faste høyder ved podene og klappet sammen der kimmingen steg over dem;
det ga en kile i skyggen på baugen. Gli over fra én oppdeling til en annen over en meter.

**Fargegrensene følger skrogets linjer** (planlisten kap. 29). Skjær dem med `bisect_plane` på skrå plan (skiffen: 15 mm/m forover), ikke
vannrett, og mal etter hvilken side av planet flaten ligger.

**Det som stikker ut over ripa, teller i `vessel3d`** (bredden ±5 %, målt i båndet −0,3 til 1,5 m over vannlinja). Sløyebordet stakk
16 cm ut og gjorde skroget 2,60 m bredt mot 2,45. Hold slikt innenfor rundt 6 cm forbi fenderlista.

**Felles beslag, også det spillet beveger.** Det som gjentar seg på flere båter, lages i `fittings.py` før det brukes: `helm_wheel`,
`outboard` (etter hestekrefter), `cleat`, `side_lantern`, `allround_lantern`, `bow_roller`, `hatch_lid`, `tread_plate`, `hole_lining`,
`loft`. En del spillet dreier eller flytter (rattet), eksporteres i spillets egen ramme for den (`wheel`: aksen langs +z mot skipperen),
så spillet kan bruke modellens i stedet for sitt eget.

**Kameraene i planlisten kap. 30.3, også K6 om natta.** Lanternene ses best tent; et nattbilde i Blender (himmelen nesten svart,
lanternene med sterk emisjon) viser om de står og vender riktig.

**Miljøet og testene.**
- Python-Playwright: `pip install playwright==1.63.0` (samme versjon som Chromium i `/opt/pw-browsers`); ikke `playwright install`.
- Kjør testene mot det endelige bygget: hver ny eksport krever nytt bygg og at testene som dekker båten kjøres på nytt.
- `pkill -f` med et mønster som står i ditt eget kommandoskall, dreper skallet. Stopp bakgrunnsjobber etter navn på skriptet alene.
- Middelsmodellen: sett `LODM_TRIS` til 40 000 minus delene spillet tegner oppå den (skiffen: motoren og propellen, 3 172).
- Sjekk GLB-ens `name` og andre felt i `extras` for ekte navn (B20): skiffens hadde produsentens.

## 13. Lært av revisjonen av plastsnekka (01.11.2026)

Revisjonen av `snekke` (`snekke26.py`, `snekke-grunnlag.md`, `snekke-bygging.md`) var den tredje uten bilder, og den første med kjøl,
innenbords propell i brønn og et dørhus med styreplass. Dette gjelder alle båter etter den.

**Regn ut det gamle skroget før du ser på det.** Det gamle skriptets snitt ga 10,5 t mot 3,0 t i dataene, og ingen hadde sett det fordi
bildene så riktige ut over vannet. Last skriptet med `bpy` byttet ut med en tom modul (`sys.modules['bpy'] = types.ModuleType('bpy')`) og
integrer snittene: det tar sekunder, uten Blender. Samme triks tegner spantrisset og profilen med PIL (`lines.py`), og formen kan da
rettes mot volumet i mange runder før noe rendres.

**Vannlinjebredden kan ikke leses av et sidebilde.** Står den nær største bredde (her 2,52 mot 2,70 m), må kroppen bli flat for å holde
deplasementet, og kimmingen får en knekk i vannlinja. En rundbunnet båt med utfall har vannlinjebredden rundt 85–88 % av største bredde.
Si i grunnlaget at den er antatt.

**Kjølen er en del av skroget.** Snittet starter på kjølens underkant på senterlinja og går opp kjølens side til roten før kroppen; der
kjølen ikke finnes, samles punktene i roten. To stasjoner 2 mm fra hverandre ved kjølens akterkant gir en skarp kant der akselen kommer ut,
og propellbrønnen er da rommet mellom kjølen, skoen og roret, uten boolsk utskjæring.

**Skipperen skal stå der en ekte skipper står.** Den gamle modellen hadde styreplassen på et gulv i ripehøyde med hodet inntil taket, og
plotteren var en stor svart plate i synsfeltet. Regn ut i `check()`: takhøyden over plassen (`brotest` krever 1,8 m for den som står),
øyet over vindskjermens fot og under taket, og vinkelen ned til dashbordet mot `hp` og `fov` (øyet ser ned til `hp − fov/2`).

**Et dørhus må henge sammen i alle hjørner.** Vindskjermens vinger, ruffens topp, skottet og sidene på ripa møtes ikke av seg selv når
hardtoppen er smalere enn båten: legg sidene i ett skrått plan fra ripa til hardtoppens kant, før skottet ut til det planet under vingene,
og la vingenes ytre kant ligge i det. En femkant av glass som ikke er plan, blir flekkete.

**Blender-rendringen fra øyet sier lite om broa** (glasset rendres ugjennomsiktig); se broa i spillet.

**Verktøyene ligger i repoet nå (`tools/boats/qa/`).** Tre revisjoner skrev sine egne rendrings- og sjekkskript i kladdemappa, og de
forsvant med økta hver gang. Nå: `shots.py` (K1–K7 med K6 om natta, forfra, akterfra, under, øyet og skriptets egne nærbilder `CLOSE`),
`sheet.py` (kontaktark å se på og sende), `stubcheck.py` (et skripts `check()` uten Blender, og `--volume` som veier et skrog fra
snittfunksjonen), `lines_snekke26.py` (spantriss og volum med PIL) og `clip_snekke26.py` (klasjsjekken, eksempler å kopiere for neste båt),
og `runtests.sh` (testene for en båt etter hverandre, én logg per test). Forbedre dem i stedet for å skrive nye.

**Vei de båtene som ikke er revidert, før du velger den neste.** `stubcheck.py --volume` på snittfunksjonene 01.11.2026 (grove anslag:
hvert skripts snittfunksjon må sjekkes for hva den returnerer): `plast31` rundt 22 t mot 6, `hs11` 45 mot 15, `kyst15` 121 mot 75, `kyst21` 249
mot 190, `malo36` 29 mot 20; `hurtig11` (13 mot 12) og `havsjark35` (11 mot 12) ser riktige ut. Står i `kartlegging-spillet.md` (D8).

**Én funksjon for hver malingslinje.** Planet `bisect_plane` skjærer langs, og funksjonen som maler flatene og slitasjen (`paint_line`),
må være den samme linja; første versjon hadde en rett linje i snittet og en knekk midtskips i malingen.

**Klasjsjekken må kjenne beslag som er skrudd på utsida.** En hette på en buet side ligger opptil 2 cm inn i flaten i sine egne hjørner;
unnta slike på plassen (som lensepumpens utløp), ikke på materialet, ellers forsvinner ekte feil i samme materiale.

**K6 fra begge sider.** Fra styrbord baug skal bare den grønne og den hvite synes (den røde og akterlanterna skjermet bort), fra babord den
røde. Nattbildet fra spillet (`sn26shot.py`) og fra Blender viser om skjermene og sektorene er riktige.

**Spillet dreier bare rattet på håndbåtene.** På en båt uten `hand` (snekka, sjarkene, kystbåtene) står rattet fast i modellen; bare
skiffens ratt er en egen del spillet dreier (`skiff.wheel`). Rattet er likevel `F.helm_wheel`, så det kan bli en del når spillet kan dreie det
på alle båter (backloggen).

**Små ting fra økta:** et navn i skriptet kan skygge for et annet (`ROOT` var både repo-stien og en tabell; eksporten ville skrevet feil
sted). En kommando i forgrunnen stopper etter 10 minutter; skjermbildene og testene kjøres i bakgrunnen med et lite skript som tar dem
etter hverandre og skriver én logg per test (`runtests.sh`). Vent på at bakgrunnsjobben selv melder seg ferdig; løkker som venter på
den i bakgrunnen, stoppes etter 30 minutter. Pakk aldri `run.py` inn i en kortere `timeout`: da drepes den mens en 3D-test går, testen
lever videre (stopp den på prosess-id, ikke `pkill -f` med et mønster fra ditt eget skall), og neste test kjører ved siden av den.

## 14. Lært av revisjonen av plastsjarken (01.11.2026)

Revisjonen av `plastsjark` (`plast31.py`, `plastsjark-grunnlag.md`, `plastsjark-bygging.md`) var den fjerde uten bilder, og den første der Jonas
ba om en pen båt («jeg gir deg ganske frie tøyler til å skape en pen båt»). Dette gjelder alle båter etter den.

**Sjekk hva snittfunksjonen returnerer før du stoler på vekta.** `curve` i det gamle skriptet ga hele snittet fra kjølens underkant til ripa,
så `stubcheck.py --volume curve` veide hele skroget (21,9 t mot 6); en superellipse fra kjølens underkant er en kasse ned til full dypgang.
`qa/lines.py` (ny, for alle skript: `--section`, `--keel`, `--root`, `--sheer`) tegner spantrisset og veier tre vannlinjer på et sekund, og formen
ble rettet mot volumet i tre runder før noe ble rendret.

**Kroppen under vannlinja som én kubisk kurve.** Kontrollpunkter i en catmull-kurve gir lett en knekk i vannlinja når utfallet over er stort.
En kubisk Bézier fra kjølroten (første håndtak bratt opp: hul kjølrot) til vannlinja med siste håndtak langs utfallets helning gir en rund
kimming som går over i sida uten knekk; to tall (`GB`) styrer fyldigheten. Kjølen smalner fra roten (1,9 × halv bredde) ned.

**Lette båter med full kjøl blir grunne.** 6 t på 9,45 × 3,30 m med 1,35 m dypgang gir en kropp bare 0,5 m under vannlinja og en dyp kjøl;
11 % over er prisen for en kropp som ser ut som en sjark. Si det i grunnlaget heller enn å presse bunnen flat.

**Speilets innside er ikke speilets utside.** Dekket og innsida av skansekledningen må begynne speilets tykkelse forut for utsida (`TT`), og
speilets topp få sin egen kapp; ellers ligger to flater i samme plan (en grå flekk på speilet i runde 3). Se på hekken i nærbilde.

**En nedsenket dørk gir et lavere hus.** `brotest` krever 1,8 m under taket; med dørken 0,30 m under dekket (et hull i dekket, foring ned til
dørken, et trinn inne ved døra) står huset 0,30 m lavere og båten blir straks penere. Døra blir 1,55 m over dekket; ankeret `doors` får
dekkets høyde og `h` etter det.

**Spillets dekkskart har egne krav.** `deckMap` (`vessel3d.js`) tar bare gulv med 1,85 m fri høyde over seg (`DM_HEAD`), og knytter en
flate inntil 1,6 m høyere og 0,6 m unna til dekket. Et tak som henger over dekket lavere enn 1,85 m (visiret over en nedsenket dørk), og et
lukelokk nær kanten av taket, gjorde styrhustaket til dekk, og spillet satte døra og mannskapet der. Se på dekket i spillet og spør
`deckPoints(type)` hvor plassene havnet (alle skal ha dekkets høyde): `tools/boats/qa/deckpoints.py <type>`.

**Fjernmodellens grense er punkter, ikke trekanter.** `vessel3d` krever middels (`npcModel(t, 0.3, 2)`) under 12 000 punkter for GLB-modeller,
det vil si rundt 4 000 trekanter. Hold beslag, karmer og ekstra rader ute av `build(False)`.

**Det som gjør en enkel båt pen** (uten bilder, etter planlisten og typen): spring som stiger mer forut enn akter, utfall i baugen, en
avrundet hekk i stedet for et bredt speil, en scueringslist og kapp i tre mot hvit gelcoat og en mørk stripe, et lavt hus med et sammenhengende
mørkt vindusbånd og en takkant i stripens farge, rustfritt og teak på dekk.

## 15. Selvkritikk etter plastsjarken: det neste båt skal gjøre annerledes (01.11.2026)

Jonas spurte etter revisjonen om økta lærte noe, om dokumentene var lest godt nok, og hvilken karakter arbeidet fortjente (66 av 100,
`plastsjark-grunnlag.md` kap. 9). Det som ville løftet resultatet:

**1. Slå opp spillets krav før overbygget formes, og regn dem i `check()`.** Tre av rundene på plastsjarken gikk til krav som stod i
spillets kode og ble funnet av testene i stedet for i planen. Tabellen under samler det som er kjent; les den før ankre, tak, dører og
navnefelt legges, og legg det som kan regnes inn i `check()` (plast31.py gjør det for taket og navnefeltet):

| Krav | Hvor | Tall |
|---|---|---|
| Fri høyde over et dekk | `vessel3d.js` `deckMap` (`DM_HEAD`) | 1,85 m; et lavere tak over dekket gjør dekket under til ikke-dekk |
| Flater som knyttes til dekket | `deckMap` (lenkene) | inntil 1,6 m høyere og under 0,6 m unna (tre celler er for langt: 0,2 × 3 > 0,6 i flyttall) en del på minst 20 celler man kan gå på (et lokk, en kasse): et tak nær et lokk blir dekk |
| Tak over et rom | `deckMap` (`roofOver`, 01.11.2026) | en del der de fleste cellene ligger 1,85 m eller mer over en annen dørk (inntil to celler unna, ikke dekket selv, ikke under dekket), uten mannskapsplass, knyttes ikke: styrhustaket ved siden av bakken, visiret |
| Trapper | `deckMap` (`stairs: [{from, to}]`, 01.11.2026) | en lenke fra dekkets celle ved foten til delen ved toppen, der gangen er for trang for kartets egen lenke |
| Plassene på dekket | `deckPoints`, `walktest` | alle `crewSpots`, `work`, `hauler`, `filler`, `doors` på dekkets høyde (`qa/deckpoints.py`) |
| Takhøyde på broa | `brotest` | 1,8 m over `skipperAt` |
| Rorkultens sveip | `13-instruments.js` | 41° hver vei (kap. 11) |
| Vimpel | `mastTop` | en hvit lykt over flaggstanga og mer enn 1 m fra den er en mast |
| Registreringsmerket | `markStrips`, `regmarktest` | jevn sone 1, ingenting som stikker ut; på 9–15 m rundt 0,7–1,3 m over vannet forut |
| Navnet mot merket | `maletest` | navnefeltene og merket overlapper aldri mer enn 5 cm |
| Middelsmodellen | `vessel3d` | 120 000 punkter med delene oppå (`LODM_TRIS`) |
| Fjernmodellen | `vessel3d` (NPC) | 12 000 punkter, rundt 4 000 trekanter |
| Bredden og lengden | `vessel3d` | ±5 % og −6 %/+3 % i båndet −0,3–1,5 m over vannlinja, det som stikker ut over ripa medregnet |

**2. Overlegg også uten foto.** Legg den ortografiske rendringen fra siden over profilen fra `qa/lines.py` hver runde; den viser om stevnen,
ripa, kjølen og overbygget følger tabellene, og om noe har flyttet seg.

**3. Et avvik i en rendring undersøkes med en gang.** Strekene på plastsjarkens speil ble bortforklart i to runder før de viste seg å være to
flater i samme plan. Alt som ser rart ut, er en feil til nærbildet viser noe annet.

**4. Se på spillets utstyr på plassene etter hver høydeendring.** En senket dørk flytter livbøya på akterskottet og skipperens høyde; et
flyttet lokk flytter garnkaret. Ta skjermbildene fra spillet før dokumentasjonen skrives, ikke etter.

**5. Løs plassmangel i formen, ikke ved å flytte plassen.** Er gangen rundt huset for smal for dekkskartet, gjør huset smalere eller
gangen bredere; flytt ikke mannskapet bort fra der folk faktisk står.

**6. Formgi broa fra skipperens øye.** Velg øyets høyde, vindskjermens og dashbordets vinkel slik at instrumentene ligger midt i nedre del av
synsfeltet, og sett `hp` etter det; ikke juster `hp` til `check()` blir grønn.

**7. Les hele malen og spillets kode for modellen før første linje.** Pilotens skript (`ringnot38.py`), `fittings.py` og `bpyutil.py` er
lange; les dem i sin helhet eller si fra om at de bare er lest i utdrag. Les `vessel3d.js` (`deckMap`, `deckPoints`, `markStrips`,
`nameStrips`, `lanterns`) og testene som dekker båten (`vessel3d`, `brotest`, `walktest`, `maletest`, `regmarktest`) før skriptet skrives.

**8. Én SwiftShader-side om gangen, også for feilsøking.** Vent til testen er ferdig før et feilsøkingsskript startes.

**9. Når Jonas ber om en pen båt, avtal retningen tidlig.** Plastsjarkens estetiske løft kom først etter første bygg. En kort liste over
grepene (spring, hekk, lister, hus, farger) før skroget formes, sparer en runde.

## 16. Lært av revisjonen av havsjarken (01.11.2026)

**Mål jevnheten i snittet, ikke bare volumet.** En kimmingsbue som bygges av en hjørnevinkel og en radius per stasjon, hopper når
bunnreisningen stiger fort (mot stevnen): flatene vris, og baugen ser bulkete ut selv om hver stasjon er riktig. Jonas så det i nærbildet før
meg. Sjekk vannlinjenes andrederiverte langs x (`y_at(x, z)` for noen z, steg på 0,1 m): over 20–30 mm er en synlig bule. En kubisk kurve fra
kjølrota til ripa med kontrollpunktene trukket mot hjørnet (`FULL` per stasjon) endrer seg jevnt; volumet stilles med fyldigheten.

**Et snitt med en reserve er to snitt.** Havsjarkens kimming fra en hjørnevinkel hadde en rett linje som reserve når hjørnet havnet over
ripa eller linjene ble parallelle. Der reserven tok over (x 9,34 og 9,87), knakk flaten loddrett fra kjølen til lista, og det tok to runder å
finne det fordi jeg rettet det første hoppet og ikke målte hele flaten. Mål kantvinklene i nettet (vinkelen mellom flatene) i baugen, og
grens med et mykt minimum i stedet for en reserve.

**Det som henger foran et hull, er ikke et hull.** En gummiklaff utenpå en lensport er riktig om bord, men i spillets lys leser den som en
svart kloss. Vis hullet åpent.

**Dekkskartet bestemmer hvor folk går; sjekk det celle for celle når en del ikke blir dekk.** `qa/deckpoints.py` sier bare den høyeste
cellen. Havsjarkens bakke ble ikke dekk av tre grunner som bare synes i rutenettet (`M._floors`, `M._lab`, `M.h`): en vant som krysset gangen
i hodehøyde (masta står til babord, vanten til styrbord ripe gikk over gangen), trinn som dekket hele gangen, og tre celler mellom delene
(lenken krever under 0,6 m, og 0,2 × 3 er litt over 0,6 i flyttall). Løsningen: vanten til takkanten, smale trinn inntil huset, og et
`stairs`-anker som spillet nå leser. Prøv en endring i `deckMap` på alle typer mot bygget før (`KYST_DIST`): en retting av flyttallsgrensen
endret ringnotbåten fra 1 362 til 5 875 dekkceller, og ble ikke gjort.

**Et tak over et rom er ikke dekk.** Regelen `roofOver` fant at ringnotbåtens sløyebord og is sto på et tak 6,25 m oppe og at breisjarkens
styrhustak var dekk. En «dørk» kan være skrogets bunn inni (under bakken): rommets dørk må ligge over dekket (`yLow`).

**Verktøyene: `qa/fair.py` og `qa/deckgrid.py`.** Feilsøkingen av baugen og bakken gikk i skript i scratchpad; de er nå verktøy for alle
båter. `fair.py <skript>` summerer knekkene per stasjon og rad (lista og stevnen skal stå øverst; en stasjon midt i baugen skal ikke) og måler
vannlinjene. `deckgrid.py <type> [boks]` viser dekkskartets deler, lenker og ruter.

**Se på bildet selv før det meldes, og mål hele flaten når én feil er funnet.** Jonas så bulene i baugen, de svarte klaffene foran
spygattene og at baugen fortsatt var bulkete etter første retting. Alle tre synes i nærbildene som alt var tatt. Etter første retting meldte jeg
baugen som jevn uten å kjøre målingen på nytt over hele baugen; to overganger til (9,34 og 9,87) sto igjen.

**Kjør hele testlista, og kjør en rød test på bygget før endringen.** `vessel3d.py <type>` hopper over lokalflåten, så fjernmodellens
punkter ble ikke sjekket før Node-testen kom. `regmarktest` var rød for havsjarken og ble grønn med en retting i spillet; `penshot` var rød på
en GL-feil som fantes før, og det viste bygget i `dist-base` (`git stash`, `KYST_DIST`).

**`sed` på korte navn er farlig.** `s/X0/.../` byttet `WH_X0` og alle andre navn med `X0` i hele skriptet. Rediger tabeller med et skript som
finner akkurat den linja.

**Glasset er ugjennomsiktig i Cycles.** Bildene inn i styrhuset ble svarte; `shots.py` tar nå `helm` og `c_helm*` uten glasset.

## 17. Lært av revisjonen av hurtigsjarken (01.11.2026)

**Linjer lest av bilder skal leses glatt.** Tabellene fra bildene (kjølen, slaget, knekken, ripa) ble lest med rette stykker mellom punktene
(`interp`). Hvert snitt knakk der stigningen skiftet: `fair.py` målte 100° tvers over stasjonene ved x 10,0 og 10,5 på det gamle skroget. Les
dem med en monoton kubisk kurve gjennom de samme punktene (`hurtig11.py pchip`): punktene står der de ble lest, knekkene forsvinner.

**En linje som ikke møter stevnen, lager en finne.** Det gamle skriptet lot slaget og knekken ende forbi stevnen og klemte dem til kjøllinja
med `max`, så snittet fikk punkter på senterlinja i ulik høyde (to sider i samme plan). Sett hver linjes ende der den møter stevnen
(`X_CE`, `X_KE`), og la bredden gå til null der.

**En hardknekt planende båt har knekker med vilje.** Slaget, listene og sprutlistene skal stå skarpe; `fair.py` summerer dem også. Les tallene
per stasjon (en stasjon midt i baugen skal ikke stå øverst) og mål vannlinjene bare mellom slaget og knekken (`check()`), der sida skal være
glatt.

**Det som drenerer dekket, må synes fra dekket.** Første utkast lenset arbeidsdekket gjennom rør til små spygatt under lista, fordi dekket lå i
knekkens høyde og en lensport ville skåret i lista. Det er riktig på noen båter, men det leste ikke: Jonas spurte «Har båten ingen
spygatt?». Dekket ble løftet over lista, og lensportene ble skåret åpne gjennom skansekledningen ved dekket. Når et valg gjør noe som spilleren
venter å se, usynlig, velg formen som viser det.

**Se med skipperens øyne fra der han står.** Første utkast satte ham bak stolpen mellom frontrutene (y −0,75 mot hjørnet −0,95);
`helm`-bildet viste en svart stolpe midt i synet. Sett skipperen midt bak en rute, og park viskerne langs rutas underkant.

**Fjernmodellen teller punkter, ikke trekanter.** Spillets lokalflåte teller tre punkter per trekant: 4 461 trekanter ble 13 383 punkter mot
12 000. Lanterner og ankerspill i fjernversjonen må være enkle klosser.

**Bilder i fjernkjøring tar tid.** `hu11shot.py` (14 bilder i SwiftShader) brukte rundt 50 minutter. Start det først, og gjør
Blender-arbeidet etter, aldri ved siden av.

## 18. Lært av revisjonen av den nye hurtigsjarken (02.11.2026)

**Malen gjelder koden, ikke formen.** Første utkast av `sjarkny` brukte `hurtig11.py` som mal og ble en bredere kopi av den brukte
hurtigsjarken (skrå stevn, skjul med skjermer, A-mast). Jonas: «Den blir alt for lik den andre hurtigsjarken … det må være en markant
design-forskjell, spesielt siden den du holder på med nå er en nyere årsmodell.» To båter i samme klasse skal skille seg i silhuetten
(stevn, frontvinduer, husets bredde og plass, mast). Spør etter retningen før skroget formes når to typer ligner (kap. 15.9), og les det
gamle skriptets kilder først: her lå en generalarrangementstegning bak hele det første skriptet.

**En tegning med målestokk slår alt annet; legg den over hver runde.** Da Jonas viste tegningen igjen, ble skroget, overbygget og masta
lagt over sideriss (`qa/overlay_hs11.py`: K3s ortografisk, tegningens speil og grunnlinje som origo, 131,7 px/m). Overlegget fant det
nærbildene ikke viste: kjølen for dyp forut, masta 0,25 m for langt akter, og at det jeg leste som et høyt akterhus, var en flaggstang.

**Tegningens vekt kan være noe annet enn dataenes.** `VESSELS.disp` (15 t) er lettvekta; tegningens 42 t er største deplasement. Det
gamle skroget (44,6 t ved vannlinja 1,18) var riktig etter tegningen. Les tegningens hovedmål (Δmax, G) før en bunn tegnes om for å
treffe `disp`.

**En linje som ender høyt i stevnen, løfter lista.** Knekken endte der kjølen nådde 2,6 m, så den hvite lista bøyde 0,5 m opp i baugen.
Sett endepunktet (`X_KE`) der kjølen har listas høyde.

**`pkill -f` treffer eget skall.** En `pkill -f shots.py` drepte kommandoen den sto i og to venteløkker (`pgrep -f` i en løkke matcher
også seg selv). Vent på en bakgrunnsjobb med jobbens eget varsel, ikke med `pgrep -f` på et navn som står i kommandolinja.

## 19. Lært av revisjonen av breisjarken (02.11.2026)

**Se hvor spillets utstyr står før en vegg eller et vindu legges.** Lyet hadde to vinduer om styrbord akkurat der haleren og
juksamaskinene står (`hauler`, `JIG_Z`); Jonas: «fjerne dette vinduet på styrbordsiden slik at mannskapet har plass til å arbeide der».
Legg plassene (`hauler`, `work`, `JIG_Z`/`jigRail`, `kit`) inn på K4 og K3 før overbygget formes, og la sida være åpen der folk arbeider
ved ripa. Plassene juksamaskinene får, er nå per side (`JIG_Z[t] = {1: [...], '-1': [...]}`).

**En ripe som hopper, skal ikke styre snittet.** Kurven i snittet gikk til ripa; der ripa steg 0,9 m ved bakken, endret hele snittet seg
ned til vannlinja (knekk ved x 6,42). Tegn kurven til en jevn linje over ripa (`z_ref`, med halvbredden ført opp langs utfallet fra en
glattet ripe, `h_ref`) og klipp ved den ekte ripa.

**Hjørnet i snittet kan forsvinne i baugen.** Når ripa står høyt over kjølen, møtes bunnlinja og sidelinja under kjølen og så ikke i det
hele tatt (bunnreisning + utfall over 90°); hjørnet hoppet fra positivt til negativt og ga 0,38 m sprang i vannlinja. En myk positiv del
(`softplus`) og et mykt minimum med ripas høyde gir en jevn overgang til V-en (`malo36.py vline`).

**Et skall med lokk og `solidify` senker taket.** `loft_rings(..., cap1=True)` og `solidify` innover la et lokk 6 cm under styrhustaket;
dørken fikk 1,81 m fri høyde og ble ikke dekk (rorplassen falt til døra). Når taket har sin egen underside, skal skallet være åpent oppe.
Regn den indre takhøyden, ikke `WH_TOP`.

**Uten tegning: legg den nye profilen over den gamle.** Den gamle modellens K3 ble lagt over tegningen da den ble målt; den er et
brukbart overlegg til tegningen kommer, så lenge tabellene er de samme.

**En stor flate med fire hjørner blir mørk i spillet.** Skyggen bakes per hjørne; lyets tak var én flate på 3,8 × 4,2 m med hjørnene inne
i skyggen fra listene rundt kanten, og hele taket ble mørkt i spillet (lyst i Cycles, som regner skyggen per piksel). Del store, flate
deler i et rutenett.

**`pgrep -f` i en venteløkke finner seg selv** (kap. 18) også når mønsteret er skriptnavnet: vent på en fil eller et ord i loggen jobben
skriver selv (`until grep -q FERDIG log`). Og `pkill -f "python3 skript.py"` i en kommando drepte kommandoen selv igjen: stopp på prosess-id.

## 20. Lært av revisjonen av kystbåten (02.11.2026)

Kystbåten (`kyst15.py`, `kyst15-grunnlag.md`) var den første shelterdekkeren etter piloten: arbeidsdekket under shelterdekket, en åpen
halestasjon om styrbord, styrhuset forut i full bredde.

**Se hva et vedlagt bilde viser før det brukes.** Bildet som fulgte bestillingen, var båthandelens sidebilde av den gamle modellen, ikke et
foto av forbildet. Det gir den gamle profilen (et brukbart overlegg, kap. 19), ikke mål. Si det til Jonas med en gang og be om de ekte bildene.

**Render den gamle modellen før skriptet skrives over.** Jeg skrev det nye skriptet over det gamle før K1–K7 av det gamle var tatt; det gamle
måtte hentes fra git (`git show HEAD:tools/boats/<skript>.py`). Ta de gamle rendringene først, eller legg det gamle skriptet ved siden av.

**En lett båt med fast dypgang blir en finnekjøl.** Med `disp` 75 t (den tomme båten i spillet, Jonas) og dypgangen 3,0 m med kjølen ga første
utkast en grunn kropp og en 1,4 m dyp kjøl under: det så ut som en seilbåt i K3. Tegn kroppen dypere og slankere (lavere fyldighet, mer
bunnreisning) og kjølen grunnere; vekta holdes med fyldigheten. Hold også hekkens bunn ved vannlinja, ellers blir åpningen over roret en
hule.

**Vinduer på en vegg som følger ripa.** Et styrhus i full bredde står på ripa, og sideveggen smalner 0,35 m forover. Sideglass i ett plan ble
liggende inne i veggen akter og utenfor den forut; Jonas: «Styrhuset og vinduene ser også ganske fucked ut». Legg hver rute i veggens eget
plan der den står (tangenten langs ripa), og gi huset et sammenhengende mørkt vindusbånd med tynne stolper i stedet for hvite vegger mellom
rutene: det leser ryddig og skjuler små ulikheter.

**Lanterner på taket må stå over takets bue.** Sidelanternene sto på brett 8,30–8,33 m mens taket buet til 8,44: de lå inne i taket, og K6 var
svart. Regn lanternens høyde mot takets øverste punkt der den står.

**En leider er en lenke bare når begge ender ligger i frie celler.** Leideren hadde foten klemt mot halestasjonens endevegg; foten lå i en sperret
celle, `stairs` ble ikke lenke, og shelterdekket, styrhuset og fordekket falt ut av dekkskartet (ingen rorplass). Snu leideren så foten står på
fritt dekk, og kjør `qa/deckpoints.py` rett etter første eksport: alle plassene skal ha dekkets høyde, også `ror`.

**Spillets antakelser om bordet og ripa.** `deckPoints` satte den som sløyer på innsida av bordet (mot senterlinja), og `jigRail` tok skrogets
egne punkter under 1,3 m over arbeidsdekket for en ripe langs hele den lukkede sida. Begge passer en åpen båt, ikke en shelterdekker. Nå:
`work.stand` (hvilken side av bordet man står) og `JIG_Z` for typen. Se etter slike antakelser i spillets kode når båten er av en ny slags.

**Før-bildene i fjernkjøring kan dø.** `ky15shot.py` sto i en time på broa etter at arbeidsprosessen ble startet på nytt, og jobben var borte.
Jonas tok før-bildene selv på nettbrettet på noen minutter. Spør om det når bildene i SwiftShader trekker ut.

## 21. Lært av snøkrabbefartøyet (07.11.2026)

Snøkrabbefartøyet (`krabbe50.py`, `snokrabbe-grunnlag.md`, `snokrabbe-bygging.md`) var den første havbåten bygd fra bunnen etter piloten:
50 m, to dekk i høyden akter (teinedekket under shelteret), en åpen midtdel, bakken med hus og styrhus, og en arbeidsflyt som H3d2 skal
animere. Det som var nytt:

**`beam()` med en loddrett stolpe forsvinner.** `beam(A, p0, p1, …)` bygger tverrsnittet fra `up=(0, 0, 1)`; for en stolpe langs z blir
kryssproduktet null og boksen klapper sammen uten feilmelding. Portalens to bein manglet i K1–K5 til nærbildet viste armen sveve.
Gi en stolpe `up=(1, 0, 0)` (eller bruk `abox`/`acyl`), og se etter svevende deler i nærbildene av alt som står på dekk.

**Vegger med boolske vinduer skal skygges flatt.** Husets vegger ble lofta med glatt skygge; vinduskuttene laget vifter av trekanter, og K5
viste flekkete, bulete vegger. Etter kuttet: alle flatene `use_smooth = False` (veggene er plane plater).

**Skyggen ved et boolsk hull smøres langs vifta** (tilbakemelding #5 fra testutgaven, 13.11.2026). Kuttet gir en vifte av lange, tynne
trekanter fra hullkanten til platas ytterkanter, og `bake_ao` baker skyggen per hjørne: mørk ved hullet (rundt 100 av 255) og lys ute ved
kanten, så skyggen ble mørke striper 1–4 m tvers over hurtigsjarkens akterspeil. Etter kuttet: `bpyutil.ease_cut_fans(obj, rims)` deler
flatene rundt hvert hull og resten av plata i samme maling og plan (innen 2,5 m) med punkter 0,2 m fra hverandre, så skyggen blir ved
hullet og festene. Hurtigsjarken (`hurtig11.py cut_holes`) har det; lod0 gikk fra 64 252 til 73 260 trekanter. De andre båtene med
egne `cut_holes` (havsjark35, hs11, krabbe50, kyst15, kyst21, malo36, plast31, snekke26) har samme vifter og trenger samme kall og en ny
eksport.
Det gjelder også kutt med `cut()` (`plate_cutter`) i flate vegger: kyst21s hvite dekkshus hadde vifter fra koøyene opp til veggens topp,
der skyggen under båtdekkets kant er mørk (rundt 66 av 255), så den rant ned som striper mot koøyene (tilbakemelding #9 fra testutgaven,
14.11.2026). `kyst21.py deckhouse` kaller nå `ease_cut_fans(..., grid=True)` etter kuttet; lod0 147 952 → 152 556 trekanter. Uten
`grid` ble det verre på en vegg med mørk overkant: kantene som deles, knytter den mørke kanten til punkter i ulik dybde, så skyggen hang
ned i buer og flekker (Gemini så det i før- og etterbildene, og det synes i veggen brettet ut flatt). `grid=True` skjærer platas flater i
et jevnt rutenett med rader i vater fra overkanten og ned, `step` fra hverandre. Hurtigsjarken er eksportert uten det. Skrogets
`cut_holes` er ikke endret: flatene ved hullene der er høyst 0,30 m (målt i GLB-en). Styrhusets vinduer er ikke målt.
Flater på 0,30 m er nok til å gi en synlig flekk på en hvit skuteside: rundt koøyene på kysten (15 m) og snurrevadbåten sto det mørke
flekker rundt 0,3 m ut fra ringene (sett i spillet 23.12.2026). Begge har nå `ease_cut_fans` med `step` 0,045–0,05 og `reach` 0,36 ved
koøyene (kysten: 72 451 → 74 839 trekanter). Hullet trenger ikke være skåret: en ring satt utenpå plata gir samme flekk.

**Lanternenes «over skroget» er det øverste gjennomgående dekket.** På en båt med bakk og shelter som ikke går hele lengden, er det
teinedekket (vedlegg I). Regnet fra bakken ville topplanterna stått 1,4 m for lavt. Skriv i `check()` hvilket dekk som er «skroget».

**Plasser det spillet stabler, før bjelkene.** Stablene på tolv er 2,38 m; under shelteret var det 2,60 m til taket, men bjelkene (0,26 m) stod
over stablene. Bjelkene ble lagt midt mellom stableplassene (spantavstanden er stableavstanden, 1,38 m), og `check()` regner klaringen.

**Hjørnene i et avrundet speil er smalere enn bredden.** Teinerennas port var lagt til y −4,62, men speilet er bare 4,4 m ute i den høyden.
Regn `y_at(0, z)` for åpningens høyder før kuttet.

**Fjernmodellen har sitt eget budsjett.** Første eksport ga 7 956 trekanter for havflåten (grensen 4 000). Grovversjonen tar bare formens
stasjoner, ingen kutt (åpningene som mørke plater), ingen rekker, trapper, bjelker eller små beslag: 3 831.

**En buffer på `id()` gir feil svar når lista er midlertidig.** `pchip` bufret splinene på `id(tab)`. `keel_t` og `wk` sender en ny
liste ved hvert kall; når søppeltømmingen ga id-en videre til den andre lista, fikk en stasjon den andres spline, skjegget fikk negativ
bredde og snittet falt sammen til en korde fra kjølen til ripa. Hvilke stasjoner som ble rammet, kom an på rekkefølgen av kallene: etter
`check()` (som kjører før byggingen) foldet babord baug inn hver femte stasjon eller så, en kam av kiler i spillet fra rekka til vannlinja.
Den ble først lagt på Decimate i mellomversjonen, så på styrbord side; begge deler var feil. Det som fant den: GLB-en lest inn i Blender
igjen (`import_scene.gltf`) og sett fra begge sider, så en telling av sidene før og etter `check()`. Buffer på innholdet (`tuple(tab)`),
og `check()` sjekker at babord og styrbord er like i alle stasjonene. `kyst15.py` og `malo36.py` hadde samme feil (10,6 cm og 1,3 cm);
skriptene er rettet, GLB-ene ikke eksportert på nytt.

**Les GLB-en tilbake før du leter i spillet.** Skjer noe rart i spillet, les eksporten inn i Blender og se på den derfra. Da vet du om
feilen er i dataene eller i spillets tegning før du leter i shaderne.

**En brem er skrog for spillet om den har skrogets sone.** Bremmen rundt styrhustaket (Jonas: «Jeg hater at du lager helt flate
styrhustak») fikk først sone 1, og `markStrips` fant «ripa» på den. Pynt i skrogets farge over skroget går i sone 2. `houseFront`
fant heller ingen stripe for navnet der bremmens hjørner bøyer bort, og stripa krymper nå til den passer.

**Se at det spillet tegner, faktisk tegnes.** Stableplassene var i modellen og `check()` var grønn, men spillet leste `pots.big`, mens
fartøyet bærer `pots.sno`: teinedekket var tomt i spillet til `potsAboard()`. Et ankerpunkt er ikke ferdig før bildet fra spillet viser det.

**Kameraet i spillet følger din båt.** Bildet av havflåtens fartøy ble tatt fra inni ditt eget 50 m skrog. Sett deg i en liten båt når en annen
skal fotograferes.

**Blender og SwiftShader etter hverandre.** Før-bildene i spillet tok 50 minutter; Blender-rendringene ble lagt i kø bak dem med en
`until`-løkke i bakgrunnen, så de aldri gikk samtidig. Python 3.11 i økta fant ikke PIL (Debians pakke skygget): `pip install
--ignore-installed pillow`.

## 22. Lært av kystvaktskipene (10.11.2026)

Kystvaktskipene (`kv.py`, `kystvakt-grunnlag.md`) var de første modellene i middels detalj (Jonas: «trenger ikke å være like detaljert»),
de første som ikke er båttyper spilleren kan eie, og de første to skrogene fra ett skript. Det som var nytt:

**Merker på et krumt skrog må deles opp.** Stripene og bokstavene ble først lagt som én flat flate per bånd eller strek med hjørnene på
skroget; mellom hjørnene sank flaten inn i den konvekse baugen, og første rendring viste sagtenner i stripene og halve bokstaver.
`hull_quad` deler hvert merke i biter på 0,15–0,3 m med hvert hjørne på flaten. Det gjelder alt som males på et skrog som krummer
(registreringsmerket, stripene, logoer).

**Kildens dypgang kan være den største.** 93 m-skipets 6,0 m ga Cb 0,35 (en jager) mot volumet på 3 250 t; med skrogets egen dypgang
4,9 m og skegen ned til 6,0 ble det 3 393 t og Cb 0,46. La `check()` skrive Cb, Cm og Cp: et tall utenfor 0,4–0,7 for et skip betyr at
en kilde eller formen er feil.

**To skip fra ett skript.** `reset()` tømmer Blenders materialer, men `bpyutil.MATS` husker de gamle: tøm den (`MATS.clear()`) før
`colours()` for skip nummer to, ellers feiler byggingen på et fjernet materiale. Og en `check()` som går gjennom begge skipene, må sette
tilbake skipet den startet med: første eksport av «47 m» ble 93 m-skipet.

**Kontrollbildenes vannflate må dekke båten.** `qa/shots.py` la et vann på 160 × 160 m rundt origo; 93 m-skipets baug stakk ut av det, og
kameraene så under vannet (skipet så ut til å flyte 3 m for høyt). Flata er nå 2,5 båtlengder rundt midten. Rett verktøyet når et bilde
viser noe som ikke kan stemme, før modellen rettes.

**En modell som ikke kan kjøpes, er ingen type i `VESSELS`.** Da ser Båthandelen, flåten, verftet og alle testene som går gjennom
`VESSELS` den aldri. NPC-en peker på modellen selv (`vtype`), 3D-visningen leser den med `glbModel` og skalerer med GLB-ens `len` og
`beam`. Det som tegner NPC-er (navnene, livet på skroget, mannskapet) kan spørre `VESSELS[type]` og må holdes unna slike modeller.

**Ved kai er `b.pos` havnas punkt, ikke båtens plass.** Kystvakta lå 28 m om styrbord for havnas punkt, altså ofte på kaia (kaia er alltid
om styrbord, `berthPose`). Det som skal ligge ved båten i havn, må regnes fra `berthPose`.

## 23. Lært av de tre artsbåtene (steg 272, 22.12.2026)

Teinekatamaranen, juksebåten og garnsjarken ble bygd to ganger samme dag. De første utgavene var regnet fram fra mål og regler, holdt alle
kravene i `check()`, og Jonas sa: «jeg synes båtene du har laget ser ganske dårlige ut».

**Se på foto av ekte båter før skriptet skrives, ikke etter.** `check()` måler vekt, høyder og lanterner, ikke om båten ligner en båt.
Lag en liste over det bildet viser som modellen mangler (tabellen i kap. 1 i `juksebat-grunnlag.md`), og bygg etter lista. Det som gjorde
mest: baugens form i ripa, svaien, fenderlista på knekken, enkeltvinduer med runde hjørner i stedet for et mørkt belte, og farger ingen annen båt har.

**Baughøyden måles mot et bilde.** Garnsjarkens baug sto 2,10 m over vannet; på bildene er den rundt en sjettedel av lengden. Den er 1,74 m nå.

**Antallet i spillet følger modellen.** `gearMax.teine` må være det stablene rommer (`potplaces.json`), og `jukseMax` høyst antall festeplater
(`jigZ`). Endres tallet etter balansemålingen, endres modellen også.

**Balansen før skroget låses.** Døgndrift krever fire køyer og fire om bord (`plan2WatchWhy`); en båt med to køyer går én tur om dagen og taper
mot en langsommere båt som går hele døgnet. Mål en uke per rute i Node (metoden: `docs/planer/nye-bater.md`) før antall køyer og last låses.

**Nesten vannrette kanter og designlinjene.** `glbm.test.mjs` ble rød for katamaranen: en vannrett kant under nesen lå tilfeldigvis nøyaktig på
en designlinje, så skjæringen ble bestemt av siste siffer i en float32. Å minke mellommodellen eller slå sammen små trekanter hjalp ikke nok;
å heve kanten 1,5 cm gjorde det. Skriv ut linjenes høyde (`designLines`) der avviket er, før modellen endres.

## 24. Lært av snurrevadbåten på 14,99 m (steg 285a, 23.12.2026)

**Let etter bilder av dekket, ikke bare av siden.** Bestillingen lot det stå åpent om tautromlene sto foran nettrommelen eller ved styrhuset. Tre
fotografier avgjorde det: på fordekket, foran styrhuset, med en davitarm på ripa for hver. Båtomtaler hos fagbladene og annonser for brukte båter har dem;
verftenes egne sider har mest profilbilder. Kildene står i kap. 1 i `snurrevad15-grunnlag.md`. Bildene legges ikke i repoet.

**Dekksreglene regnes før dekket modelleres.** `tests/unit/dekkplan.test.mjs` og `arbeidssone.test.mjs` krever at haleren, slippet, bløggeren, karet,
sløyeren og luka ligger innen et par steg fra hverandre, og at karet og bordet står inntil rekka. Første dekk så riktig ut og brøt fire av reglene. Skriv
raden i `docs/planer/dekk/forslag.json` først, og bygg bingen og bordet etter den. En båt uten haler på rekka har likevel ankeret `hauler`: bruk stedet der
fisken kommer om bord (her kanten av bingen).

**Ankeret `hatch` er toppen av lokket, ikke karmen.** Spillet tegner det mørke hullet 2,5 cm over ankeret når luka er åpen. Ligger lokket i modellen
høyere, dekker det sitt eget hull. Slik var det på denne båten og på breisjarken; `dekkplan.test.mjs` måler det nå på alle båtene med rom.

**Deler som går rundt, bygges om origo og settes på plass av ankeret** (`drum`, `ropep`, `ropes`), så S4 kan dreie dem uten ny modell. Trekk trekantene
deres fra mellommodellens 40 000: spillet tegner dem på den også.

**En båt som ikke kan ha et redskap, må få nei av kjøpsregelen, ikke av et unntak i testen.** Halerne spurte bare om lengde og klasse, så en båt uten
line og garn fikk tilbud om begge. `fit.rig` på varen spør nå om båtens `rigs`.

## 25. Lært av snurrevadbåten på 10,99 m (steg 285b, 23.12.2026)

**En båt som skal være under en lengdegrense, måles med alt som regnes med.** Største lengde går fra forreste til akterste del av skroget, og skansen,
hekkrullen og en fast fenderlist er med ([forskrift 30.06.2015 nr. 823 § 2](https://lovdata.no/dokument/SF/forskrift/2015-06-30-823)). Skroget i skriptet var 10,98 m,
og med hekkrullen og listene var båten 11,06 m: over grensa for å kaste i fjordene. 14,99-meteren var 15,07 m av samme grunn. Stigen, flaggstanga og rullen
for ankeret står ikke på lista. `qa/clip_snurrevad11.py` og `qa/clip_snurrevad15.py` måler det på modellen og er røde når hun er for lang. De andre båtene med
en grense rett over seg er ikke målt slik.

**Det som ligner på den store båten, gjelder ikke av seg selv for den lille.** 14,99-meteren har tautromlene på fordekket; på båtene rundt 11 m står de
akter midt på dekk, for foran huset er det ikke plass. Se etter bilder i riktig størrelse før delene fra den store brukes om igjen.

**Kaien er også en arbeidsplass.** `lossing.test.mjs` setter mottakets kar (1,0 × 1,2 m) på dekket og krever at folk fortsatt kommer rundt. Et dekk med
bare én gang fra huset og akterover stryker. 45 cm mellom luka og bingen løste det, og ga bløggeren bedre plass samtidig.

**To plater i samme plan blir en svart strek** når skyggen bakes. La veggene i et hjørne støte mot hverandre, aldri overlappe.

**Gå gjennom hvert bilde av dekket når lista over det bildene viser, skrives.** Styrestedet ute på skansen sto på ett av 73 bilder og ble først savnet av Gemini.
Sier Gemini at noe mangler, slås det opp i bildene av de ekte båtene før det avvises.

**Det som står i gangen, blir gulv.** Rutenettet folk går i, regner toppen av en pullert eller en kasse på rundt 40 cm som noe man kan gå over. Sett pullerter og
tauverk inn mot skansen, minst 10 cm ut av rutene (de er 20 cm brede, med midten på 0,1, 0,3, 0,5 m fra midtlinja). `crewclip` godtar steg «ved plasser der han
står i noe fra før»; står båten i den lista, finn ut hva han står i.

**Løst utstyr (livbøyer) er ikke med i treffsjekken.** `CREW3D.clipNow()` kjenner bare modellen, så en som sitter med ryggen i en livbøye, er grønn. Mål hvor
mannskapet går og sitter (`CREW3D.visible()` i noen tusen tikk mot plassen til bøya) før den henges på en skanse.

**En stor, flat skive eller plate får skarpe, mørke kiler** når lyset regnes i hjørnene av lange, smale trekanter. Del den i ringer eller jevne ruter (`ease_plates`, tromlene).

## 26. Lært av trebåten, tredje gang (28.12.2026)

**Sett alt spillet legger om bord, inn i modellen før den er ferdig.** Garnbinga og de fire stampene sto inne i svinghjulet, spakene og leggene til de to på tofta siden 09.11.2026, og ingen test så det: `check()` kjente bare modellen, og klippsjekken bare båtens egne deler. Nå regner `check()` avstanden fra binga og stampene til hjulet, spakene, sida, pumpa og leggene. Hver båt trenger de samme linjene for sine egne redskaper.

**Kjør alle enhetstestene rett etter første eksport, ikke til slutt.** `leppestabel` og `oppmodell` leser modellen: de fant at leppefiskteinene ikke fikk plass, og at linesetteren hang i lufta, etter at bilder og klipp så riktige ut. Redskapene en båt kan ha, står ikke bare i `rigs`: leppefiskteinene følger lengden (`lepCap`), og linesetteren og garnrenna `equipFits`. Se på dem i spillet også, og på nytt etter hver flytting: testen sa tre stabler, bildet viste årene gjennom den ene, og da den var flyttet, knærne til skipperen. **Se registreringsmerket i sola på begge sider, umalt og malt:** `regmarktest` måler at bordet er jevnt, ikke at bokstavene er lesbare. Sett også et navn på båten og utstyr om bord før bildene tas: uten navn så ingen at navnet svevde 4 cm utenfor bordene, og at lensepumpas utløp sto midt i det.

**`STAB_AT` i `core/03c-stability.js` er en kopi av ankrene, og kopier glir fra hverandre.** Den hadde garnet framme ved fisken på en båt der det har stått akter siden OB1. `trim.test.mjs` holder nå trebåtens rad mot modellen; ta med neste båt der.

**En malt flate blir plast når malingen bare får én farge.** Attributtet `PSH` gir hvert hjørne sin egen skygge under malingen: plankens tone, åringen, skitten. Slites malingen av (der linene går), gis flaten sone 0 i stedet.

**Se på båten malt, fra alle kanter, før den er ferdig.** Roret er en egen del med egne materialer, og det sto igjen i bart treverk på en ellers blå båt. Umalt så det riktig ut.

**Mørke ting må lyses opp for å vurderes.** `shots.py` er lagt på hvite båter; `QA_EXP=0.3` gir en trebåt nok lys til at en ser hva som er feil.

**Åringen følger planken, ikke rommet.** Støy regnet i meter på tvers går skjevt over en planke som smalner. Regn den i radene over planken.

**Bokstaver må ligge på ett bord.** Et merke over et land blir kuttet i to. `STRIPS` i skriptet sier hvor det er plass, og `check()` måler at registreringsmerket, navnet og kallesignalet går inn.

## 27. Aluminiumsbåten på nytt (28.12.2026): bart metall, detaljer etter kostnad og skitt som begynner et sted

**Bart metall må males, det kommer ikke av seg selv.** Spillets skygger har ikke noe metalledd, bare farge, lys og en svak speiling av himmelen. Aluminium ble først til da platen fikk en middelgrå (0,51; 0,47 ble for matt) med skyer i to størrelser, og alt som er slipt eller sveist, fikk ligge lyst (0,58–0,70) mot den. Over 0,65 leste båten som hvitmalt.

**Tell trekanter per ting som ses.** Tårnplata brukte 21 000 trekanter på staver med seks flater hver. En linse på to trekanter leser likt i spillet. Det betalte for sveisene, rekkene og rennene, og fila ble mindre.

**Bygg mellomversjonen med skriptet** (`middle()`, `Q` 2, 1 og 0): halvparten så mange trekanter som den sammenklemte, og kantene og feltet under navnet er hele.

**Et hull som mangler, sier ingenting.** Tre utløp ble aldri skåret ut, fordi en stasjon lå midt i hver rute. `build()` teller hullene nå.

**Skitten har en kilde.** Bruk `tools/boats/skitt.py` på hver båt, og skriv lista over utløp, vinduer, rekkestøtter, fendere, stål og arbeidssteder før rennene legges. Støy alene ser ut som smuss på linsa; en renne som begynner under et spygatt, ser ut som en båt. Tørr skitt legges ikke over navnet eller merket.

**Det som ligger på en plate, bakes ikke sammen med den.** Et bånd en millimeter utenfor stenger lyset for platens egne hjørner, og de er 5–15 cm fra hverandre: en sky rundt hver renne. `Skitt.done()` merker båndene som film, og `bake_ao` legger dem på etterpå med platens egen farge og skygge.

**Middelgrått er grensen mellom hvit og svart skrift.** Spillet velger etter snittet under navnet. Hold feltet under navnet og merket klart over eller klart under (luminans 0,18, rundt 0,46 i fargetall), og se på begge sidene.

**Gi navnet, merket og kallesignalet faste plasser i ankrene.** Spillets egen leting forutsetter en slett side. På en båt med fendere, bart metall eller skitt legger den skriften over noe. `names`, `marks` og `calls` skrives av samme tall som holder skitten og slitelistene unna, og `check()` måler avstanden. `regmarktest` går ut med 0 også når en linje er rød: les loggen etter `FEIL`.

**Et malingsmønster spillet skjærer til, følger platens topp.** En pode, en platting eller et brudd i ripa flytter linja. Se båten i to farger fra låringen.

## 28. Snekka på nytt (28.12.2026): én båt i foto, skriftens form og det spillet selv legger der

**Velg én ekte båt og bygg den.** Den gamle snekka hadde et nesten flatt speil, teakkapp på en skarp kant og et lyst dashbord, og målene stemte likevel. To fotoserier av ekte 26-fotere (alle sider, cockpiten, dashbordet, kjølen på land) ga lista over det som manglet: sytten punkter før skriptet ble rørt.

**Rund hekk: la bordene gå rundt i ett.** Halvbredden akter følger en superellipse, og hvert bord er samme rad i nettet fra stevnen til den andre stevnen. Rekka, gummilista og dekkskanten går over de samme punktene, så ingenting må skjøtes i hjørnet.

**Skriften har en form.** Merket og kallesignalet tegnes på et bilde som er fire ganger så langt som det er høyt; feltet i `marks` og `calls` må ha samme form, ellers klemmes bokstavene. Høyden på bokstavene er 0,74 av feltets. `vessel3d.test.mjs` måler det på alle typene.

**Se hvor spillet setter navnet før leideren, flagget og avløpene plasseres.** Navnet og hjemmehavnen står midt på hekken innenfor ±0,56 m på en båt i denne størrelsen. Skriv ut `namePlaces(type)` og hold beslagene utenfor.

**Levende skjermer koster ett anker.** `scr: {plot, vhf}` med fire hjørner hver, slik skipperen leser dem (nede til babord, nede til styrbord, oppe til styrbord, oppe til babord), rundt 2 mm utenfor glasset. Hjørnene regnes av de samme tallene som bygger skjermen (`plot_face`).

**Kjør dekkskartet før bildene.** `dekkplan.test.mjs` tar sekunder og sa at karene sto for nær haleren og at bløggekaret ikke hadde noe å stå inntil. En stolkasse eller en luke som flyttes 10 cm, avgjør om folkene kommer til.

**Se hekken på nært hold i spillet, i navnehøyde.** Der fant vi tre feil som ingen kontroll og ingen rendring på avstand viste: flater som vendte feil vei (prikker i feil tone, for lyset og den bakte skyggen regnes fra den siden flata vender), bordkanter som skar navnet i to, og skyggen ved eksosen som rant en halv planke ut til siden. Skrogets `done(30, True)` retter det første (`Mesh.agree`), `qa/snudd.py <fil>` teller det i alle GLB-er på sekunder, og stasjoner tett på begge sider av et hull holder skyggen på plass.

**En flekk hører til en kilde og en retning.** En sotflekk lagt oppå eksosen dekket hullet, så røret så tettet ut. Sot fra en våt eksos er striper ned og ut fra ringen (`Skitt.run`), aldri en rund flekk (`patch`) over den. Skittstriper som går ned over vannlinja, må få bunnstoffets farge under den (`mk` med begge linjene).

**Vegger med åpninger i mellomversjonen:** hjørnene i en vegg rundt et vindu må ha like mange ledd som vinduets karm, ellers står hjørnene åpne (`hullkit.windows`).

## 29. Plastsjarken på nytt og den strengere selvsjekken (29.12.2026)

Jonas så på bildet av den nye snekka at treluka gikk gjennom vindskjermen. Ingen kontroll, ingen rendring og ikke Gemini hadde sett det. Etter det ble de fire nye båtene gått gjennom på nytt, og dette kapitlet er det som kom fram.

**Se nærmere enn fire meter.** Feilene som gjør en modell uekte, er synlige på en til to meters hold: en luke gjennom ruta, et håndtak som svever over hatten, en åpen rørende, en sprekk i midtlinja på hekken og i stevnen, en skittrand som renner over en lenseport. Ta nærbilder av hvert beslag, også det som ser riktig ut på avstand, før noe kalles ferdig.

**`tools/boats/qa/glass.py <fil>`** sier hvor en kant går gjennom et glass. 0 er kravet. Den fant også et gripehåndtak på snekka og et hjørne av skjermen på aluminiumsbåten. En luke, en rekke eller en skjerm nær en skrå rute regnes mot rutens flate i `check()`.

**`tools/boats/qa/bakside.mjs <fil>`** tegner GLB-en fra 49 retninger og sier hvor en ser baksiden av en flate. Spillet tegner begge sider, så det er ikke et hull, men lyset og den bakte skyggen regnes fra den siden flata vender. `turn_out` i `bpyutil.py` snur dem før skyggen bakes, i hver eksport. Det som er igjen etterpå, er innsiden av åpne ting, og en åpen rørende blant dem er en feil i modellen. `bpyutil.acyl` lukker bare enden `p1`: legg den synlige enden sist.

**Skyggen er glatt først når flatene som er glatte, deler den.** Med 128 prøver, `calm_shade` på store jevne flater og `even_shade` etterpå forsvinner kornet i skyggen, og punktene kan deles: fila til snekka gikk fra 4,31 til 3,65 MB med flere trekanter.

**Mellomversjonen må ha gulvet.** Spillet leser dekkskartet, plassene og treffene fra `lodm`, ikke fra nærmodellen. Plastsjarkens mellomversjon hadde ingen dørk i styrhuset, og skipperen sto 0,6 m for lavt. Dørk, konsoll, benk, sete, kasse og skott bygges også når `Q == 1`. `vessel3d.test.mjs` sjekker gulvet ved rattet på båtene som sier hvor skipperen står.

**Fra 29.12.2026 er skriptets mellomversjon gulvet, og ikke det andre ser.** Etter eksporten kjøres `node tools/boats/mellom.mjs <navn>` på de ti båtene i `WALK`: den beholder skriptets versjon som delen `walk` (dekkskartet leser den) og lager `lodm` av nærmodellen, med karmer, glass og rigg. Skriptets versjon skal derfor være ren og riktig å gå på, ikke pen: ingen små lister over luka, ingen hengsler. Et bilde av nær og mellom ved siden av hverandre på båtens egen avstand (to til tre lengder) hører med i kritikksløyfen; tallene fra `--maal` sier hvor langt de er fra hverandre.

**Glass er aldri gulv.** En skrå vindskjerm er flat nok (|ny| 0,58) til at dekkskartet tok den for dekk og koblet dekket til taket. Det er rettet i `deckMap` for alle båter.

**Mørk lugar bak skrå vinduer:** panelet som skjuler tomrommet, må være halve hellingen bredere enn ruta oppe og nede, ellers ser en himmelen forbi kanten.

**Skarpe hushjørner når folk.** Den som står ved rekka i sjøgang, lener seg, og et skarpt akterhjørne på styrhuset gikk gjennom skulderen (`sjobeinrom.test.mjs`). Avrundet 6 cm løste det, og er slik støpte hus er.

**Skroget bak en påsatt plate skjæres bort** (`under_plates` i `plast31.py`): merket på den svarte plata fikk halve skrogfargen, fordi spillet leser fargen under bokstavene fra begge flatene.

**Ingen plate uten noe på.** Kallesignal kreves først fra 10,67 m (`callNeeded`), så en mindre båt får bare plate til merket. Det sto en tom svart plate på skutesida helt til bildene fra spillet.

**Bokstaver på en plate** må ligge 12 mm utenfor plata og følge skroget med rundt 49 snitt (`letters(G, H, R, o, n)` i `sjarkkit.py`), ellers regner spillet (`stripProud`) plata som noe som stikker ut gjennom merket.

**Navnet på bremmen over frontrutene** (`anchors.nameHouse`, nederste og øverste rad fra styrbord) når husveggen under er full av viskermotorer og lanterner, slik Jonas valgte på breisjarken.

**Folk må få plass der de skal stå.** Dekkskartet har ruter på 0,2 m og tar en rute bare når naboene er gulv, så 7–10 cm avgjør. En smal hardtop gir stolper som heller inn over cockpiten, og en trang cockpitkant tar to ståplasser. Kjør `crewclip` på båten tidlig, og mål mot den gamle modellen: samme antall ved maten, samme mann ved isen.

**Skitten stopper over åpningene.** En renne eller vannlinjerand som går over en lenseport, et vindu eller en ventil, ser ut som en feil i flata. Start den ved kanten og la den gå rundt.

**Hva som gjør en arbeidsbåt ekte** er det arbeidet har satt der: spaken ute ved haleren, tauhanken på rekka, slangen på kroken, båtshaken på taket, en slitt sti i den røde sklilakken, sagtanna rust under pullerten. Ta det fra foto av båter i drift, ikke fra salgsbilder av nye.

## 30. Havsjarken på nytt: budsjettet, klippkontrollen og det bare spillet viser (29.12.2026)

**Detaljer koster punkter, ikke trekanter.** En detaljert havsjark ble først 5 MB. Fila holdt seg på størrelsen fra før med valg skriptet slår på selv (av når de ikke er bedt om):

| Valg | Hvor | Hva det gjør |
|---|---|---|
| `ROUND = True` | `hullkit.py` | Kassene skygges rundt over kantene: 24 punkter per kasse, ikke 96. En kasse under noen centimeter får åtte (`BEV`) |
| `FEW = [(radius, sider), …]` | `hullkit.py` | Høyeste antall sider på rør og runde ting etter tykkelsen. Rattet og målerne trenger sin egen, rausere liste, ellers blir de kantete |
| `Sheet.done(vinkel, small=WEE)` | `hullkit.py` | Småting deler skygge der de er glatte |
| `soft=True` | `fittings.tread_plate` | Hver knast i dørkplata er én avrundet kul på seks punkter |
| `nc=…` | `hullkit.windows` | Flere punkter i vindushjørnene der skipperen sitter tett bak ruta |
| `rows=(…)`, `div=…` | `hullkit.mould_roof` | Flere ringer og punkter i taket der ei mast står: skyggen blir ellers en stjerne |
| `step`, `rag`, `many` | `skitt.Skitt` | Avstanden mellom radene i en renne, hvor ujevn kanten av en flekk er, og hvor stor del av dryppene `fringe` gir |

Tell punktene per del før noe kuttes. Kuttet tas der ingen ser det (baksiden, det som er under 1 cm), aldri i silhuetten.

**Klippkontrollen må kunne ta feil av seg selv.** `qa/clip_havsjark35.py prov` legger inn seks kasser på gale steder og skal finne alle. Uten den visste ingen om en tom liste betød en god modell. Den fant et hjørne som stakk 5 cm ut gjennom huset, som ingen rendring hadde vist. En kasse inne i et hus med skrå hjørner bygges etter veggens egen form, ikke som en rett kasse.

**Hull skjæres med en stråle, ikke med et anslag.** Slissene i en overdel som lener seg, var skåret for grunt og ble mørke groper. Mål avstanden gjennom begge skallene og skjær så dypt.

**Noe ser en bare i spillet.** Tauhanken på veggen var fin i rendringen, men spillet henger livbøya der. Viskeren var på rett sted på veggen, men sto midt i ruta fra skipperens øye. Ta bildene fra spillet før testene, også fra rattet og med alt utstyret på plass.

**Se etter andre som bruker skriptet.** `tools/brand/logo.py` importerer havsjarken; da nullhøyden ble flyttet, ville hun stått 1,57 m over sjøen i logoen.

## Endringslogg

- 29.12.2026: kap. 29, det plastsjarken og den strengere selvsjekken lærte (nærbilder, `glass.py`, `bakside.mjs` og `turn_out`, jevn skygge, gulvet i mellomversjonen, glass er aldri gulv, avrundede hjørner, skitten rundt åpningene, plater og bokstaver, navnet på bremmen, plass til folkene).
- 28.12.2026: kap. 28, det tredje utgave av snekka lærte (én ekte båt i foto, den runde hekken, skriftens form 4:1, navnets plass på hekken, levende skjermer, dekkskartet først, hekken på nært hold, snudde flater).

- 28.12.2026: kap. 27, det tredje utgave av aluminiumsbåten lærte (bart metall, trekanter per ting, mellomversjonen av skriptet, hull som telles, skitt med en kilde, malingslinja over podene).

- 28.12.2026: kap. 26, det tredje utgave av trebåten lærte (spillets utstyr i `check()`, `STAB_AT` mot ankrene, `PSH` under malingen, bevegelige deler malt, lys på mørke båter, åringen, merket på ett bord).
- 23.12.2026: kap. 25, det snurrevadbåten på 10,99 m lærte (største lengde etter forskriften, tromlenes plass på små båter, mottakets kar ved kai, plater i samme plan, bildene gått gjennom ett for ett, pullerter i gangen, kiler i store skiver).
- 23.12.2026: kap. 24, det snurrevadbåten på 14,99 m lærte (bilder av dekket, dekksreglene før modelleringen, ankeret for luka, deler som går rundt, kjøpsregelen).


- 10.11.2026: kap. 22, det kystvaktskipene lærte (merker på et krumt skrog i biter, kildens dypgang og Cb, to skip fra ett skript, vannflata i kontrollbildene, en modell som ikke kan kjøpes, båtens plass ved kai).

- 07.11.2026: kap. 21, det snøkrabbefartøyet lærte (loddrette bjelker, flate vegger etter kutt, «over skroget» for lanternene, stablene før bjelkene, speilets hjørner, fjernmodellens budsjett, spline-bufferen på id() og GLB-en lest tilbake, bremmen i sone 2, se at spillet tegner ankrene, kameraet i spillet, Blender og SwiftShader etter hverandre).

- 02.11.2026: kap. 20, det revisjonen av kystbåten lærte (se hva et bilde viser, render det gamle først, finnekjølen, vinduer på en buet vegg, lanterner over takets bue, leideren som lenke, spillets antakelser om bordet og ripa, før-bildene).

- 02.11.2026: kap. 19, det revisjonen av breisjarken lærte (utstyrets plasser før vegger, ripa som hopper, hjørnet som forsvinner i baugen, skallet med lokk, overlegg mot den gamle profilen).
- 01.11.2026: kap. 7, godkjenningsgrensen 75/100 (Jonas).
- 01.11.2026: kap. 17, det revisjonen av hurtigsjarken lærte (glatte linjer fra bilder, linjer som møter stevnen, knekker med vilje, lensporter som synes, skipperens øye, fjernmodellens punkter).

- 01.11.2026: kap. 16, det revisjonen av havsjarken lærte (jevnheten i snittet, hull som synes åpne, dekkskartet celle for celle, tak over rom, trapper, `sed`, glasset i Cycles); tabellen i kap. 15 fikk taket over rommet og trappene.

- 01.11.2026: kap. 15, selvkritikken etter plastsjarken (spillets krav samlet i én tabell, overlegg uten foto, avvik undersøkes med en gang, utstyret på plassene, broa fra øyet, lesingen, én SwiftShader-side, estetikken avtalt tidlig).

- 01.11.2026: kap. 14, det revisjonen av plastsjarken lærte (snittfunksjonen, `qa/lines.py`, kroppen som kubisk kurve, lette båter med kjøl, speilets innside, nedsenket dørk, fjernmodellens grense, det som gjør en båt pen).

- 01.11.2026: kap. 13 utvidet: verktøyene i `tools/boats/qa/`, vektene av de ureviderte båtene, malingslinja, klasjsjekken av beslag på utsida, K6 fra begge sider, rattet på båtene uten `hand`, tidsgrensene.
- 01.11.2026: kap. 13, det revisjonen av plastsnekka lærte (regn ut det gamle skroget først, vannlinjebredden, kjølen i skrogets flate, styreplassen, dørhuset, broa i spillet).
- 30.10.2026: første versjon, skrevet etter at båten lå i spillet (Jonas: «Skriv et detaljert dokument over hele byggingen»).
- 31.10.2026: kap. 12, det revisjonen av skiffen lærte (sjekk at spillet viser modellen, det arvede, festene, arbeidsflyten, klasjsjekk av skrogets egne flater, fargegrenser med spring, bredden i vessel3d, felles beslag også for det spillet beveger, K6, miljøet).
- 31.10.2026: kap. 11, det revisjonen av trebåten lærte (kontroll mot dataene uten bilder, klasjsjekk langs normalen, spillets krav til modellen, testene og miljøet).

## 31. Hurtigsjarken på nytt: kamera løst fra foto, fjernmodellen og plassene på dekket (29.12.2026)

**Et foto uten målestokk blir en tegning når kameraet er løst.** Med tre kjente ting (lengden 10,99 m, vannlinja og fem-seks punkter som synes i to bilder) finner `scipy.optimize.least_squares` kameraets plass, retning og brennvidde. Da leses høyder og lengder rett av bildet med noen få centimeters feil. To bilder fra ulik side retter hverandre. Bredden er det dårligste målet; ta den fra annonsens tall.

**Vann følger formen.** En renne nedover en side med støpte trinn stopper på kanten av trinnet og begynner på nytt under den, forskjøvet. Går den tvers over, ser hele sida ut som et klistremerke. `floor` i `skitt.Skitt.run` og `fringe` er høyden der rennen skal stoppe; de nye under trinnet legges med en egen `fringe`.

**Se på alle tre utgavene fra alle kanter.** Fjernmodellen hadde mistet hjørnene i hekken, fordi stasjonene nær speilet var tynnet ut, og merkeplata lå inne i skroget på mellomavstand. Ingen av delene synes i nærbildene. Behold stasjonene der formen snur (`g if XR < x < 10.7`), og legg plater 1,5 cm ut i mellomutgaven.

**Plassene på dekket er en egen oppgave, ikke noe som følger med.** Bordet spillet setter ut, er 1,6 m langt på båter fra 10 m (`benkOf`), 1,15 på de mindre. Prøv plassene i `docs/planer/dekk/forslag.json` med `node tests/unit/run.mjs dekkplan` (tre sekunder) før eksporten (fire minutter), og les linja «ting som står i hverandre»: den sier fra om det reglene ikke feiler på.

**En test kan være grønn uten å prøve noe.** `trangtsteg` så aldri en linestamp. Den ble oppdaget fordi den nye båten hadde færre krakker, ikke fordi noe var galt med henne. Når en test blir rød av noe som ikke skal ha med saken å gjøre, les hva den faktisk måler.

## 32. Den nye hurtigsjarken på nytt: tegningen og fotoene hver for seg, og det spillet finner selv (29.12.2026)

**Tegningen bestemmer hvor, fotoene bestemmer hvordan.** Jonas' tegning ga linjene og plassene, og fotoene av klassen ga flatene: det svarte rutebåndet, den tykke bremmen, buen i sida, de doble spylespaltene. Skriv i grunnlaget der de to er uenige, og hvem som vinner (11.3).

**Hele enhetssuiten før de lange kjøringene.** Den tar fem minutter og fant tre feil som verken `check()`, klippkontrollen eller nærbildene viste: navnet på hekken manglet, linestampen ved haleren hadde ingen plass, og den som gir tegn, sto i en rute. Kjør den på den første eksporten, ikke på den siste.

**Spillet leter selv etter plasser, og svarer stille når det ikke finnes noen.** Linestampen ved haleren trenger en hel fot (0,2 m rundt) 0,95 m fra døra og 0,6 m fra hver som arbeider; stabelen med de tomme trenger en gang som ikke stenges av den. Finner den ingen, står de tomme oppå de fulle uten feilmelding. Se på `CREW3D.lineTubs().spots`: `haul` og `nest` skal ha hver sin plass. Bak en luke trengs fire ruter à 0,2 m fram til hekkveggen.

**Den som gir tegn, står på siden mot kaia, minst 1,5 m fra karet.** Med kista og dekkshuset på den siden er det ofte bare styrhuset igjen. Da må det være gulv ved et rett sidevindu, for armen går 0,4 m til siden og treffer en skrå hjørnerute. Møblene i styrhuset hører med i mellomutgaven (`lodm`), ellers står folk i sofaen.

**Skjermene må ligge utenpå glasset.** Spillet tegner kart og VHF i firkantene fra `anchors.scr`. Ligger de bak modellens eget glass, er skjermen svart, og bare førersynet i spillet viser det. Mål avstanden i `check()`.

**Et hjørne som er rundt utvendig, krysser seg selv innvendig.** Når veggen legges tykkelsen innenfor et hjørne med mindre radius enn tykkelsen, går linja i en sløyfe, og dekket innenfor blir dobbelt. Gjør innsida firkantet der (`inn` i `hs11.py`).

**Regn ut fra den verdien du lagrer under.** `H.rows` og `capline` lagret svaret under `round(x, 5)`, men regnet det ut fra `x`. `check()` spør om skroget en hårsbredd fra midten, svaret ble liggende som midtens eget, og innsida av hekken fikk et hull på en meter i alle tre utgavene. Nærbildene viste det ikke, for de bygger uten å kjøre `check()` først; bare bildene fra spillet gjorde det. Rund av `x` selv (`x = k = round(x, 5)`), la siste linje i `check()` måle det byggingen kommer til å finne, og se på den eksporterte fila, ikke bare på byggingen.

**Mal henne i to farger og se på hekken og stevnen.** Spillet regner linjene i malingen fra sone 1. Skrogfarge over fenderlista (buen, stripene) regnes med som skrog og løfter skillet; gi `anchors.fendY` når modellen har det. Bildet av den malte båten rett aktenfra er det eneste som viste feilen, og den gjaldt alle båtene.

## 33. Breisjarken på nytt: malingen avslører, og det skjulte teller med (29.12.2026)

**Mal henne rød og hvit før du er ferdig.** Skitten var stemt av på et mørkeblått skrog og så riktig ut. Under rødt ble de samme merkene svarte, fordi skyggen som skal stå igjen under malingen (`PSH`), er en faktor av fargen
under. Skriv den ut for hele skroget (0,8 og oppover er slitasje, under 0,5 er en flekk), og ta bildene av den malte båten samtidig med de umalte.

**Bremmer i skrogfargen er spillerens skrogfarge.** Kommer båten med blå bremmer til et blått skrog, ser en rødmalt båt med blå bremmer uferdig ut. Sett `anchors.brim` = `'hull'`, så følger de med til spilleren gir dem en egen.

**Det som ikke synes, koster likevel.** Veggene i styrhuset gikk 70 cm ned i skroget fordi grensen de ble kuttet ved, aldri traff radene. Ingen så det, men stripa for kallesignalet leser 20 cm innover og fant to farger. Kutt der
dekket er, og prøv regelen mot de radene som finnes.

**Et felt for en påskrift skal ha påskriftens form.** Kallesignalet tegnes fire ganger så bredt som høyt. Et felt på sju til én strekker bokstavene.

**Skruene avgjør filstørrelsen.** 1 100 skruer med tolv flater hver var en megabyte. En skrue på 6 mm trenger fem kanter og ingen egne hjørnepunkter. Mål tidlig, og tynn ut det som er mange, ikke det som er rundt og stort: en tynnet
fenderlist gjorde hekken kantet.

**Det mannen ser rett foran seg, skal ha den fine utgaven.** `hullkit.FEW` er budsjettet for hele båten; sett et eget for konsollen, og se på førersynet i spillet, ikke bare utenfra.

## 34. Kystbåten på 15 m på nytt: innsiden kan gå ut, og fila har et tak (29.12.2026)

**Bygg fritt, mål så, og kutt etter liste.** Første utgave var 0,8 MB over den gamle fila. Et skript som regnet hvor mange byte hver linje i byggeskriptet koster (17 per hjørnepunkt, 12 per trekant), viste at skruer, taukveiler, stoler og
bakrommet tok mer enn skroget. Listen ble kuttet ovenfra til fila var under, uten å røre det som ses mot himmelen eller fra rattet.

**Klippkontrollen må kjenne begge grensene.** En benk inne i styrhuset sto fritt inne i husets vegger og likevel ute gjennom skroget, fordi sida smalner nedover og forover under vinduene. Kontrollen målte bare mot husveggen og var grønn.
Spillbildet viste en brun kile på den hvite sida. Nå måles alt inne i huset også mot skroget (`qa/clip_kyst15.py`), og det er en kasse satt feil med vilje for det.

**Se ned i hvert hull.** Nedgangen til lugaren hadde trinn, sjakt og rekkverk, og et dekk tvers over 12 cm nede. Det ble funnet ved å se hva strålen fra øyet treffer først, ikke av en test.

**Rør og bjelker må vike for luker.** Slange, rør, kabler og en bjelke i taket gikk rett gjennom luka over leideren. Tegn lukene først, og la alt som går langs taket, svinge inn i veggen før den.

**En stor, jevn flate har ingen midte der merket står.** Merket ble skrevet hvitt på hvitt fordi spillet lette etter flater med midten sin i feltet. Se på merket i spillet på begge sider, også når flata er jevn.

**Visningsverktøyet lyver nær kameraet.** `proev.py` hopper over flater som går bak kameraet, så det bak dem synes. Spør hva strålen treffer (`pek`) før du retter noe som bare vises der.

## 35. Kystbåten på 21 m på nytt: båten på fotoet, ikke typen (29.12.2026)

**Se om modellen har noe den ekte ikke har.** Den gamle modellen hadde en bakk forut. Båten Jonas viste, har ingen: ripa går i ett sveip fra hekken til stevnen. Lista mot fotoene spør nå begge veier: hva mangler modellen, og hva har den som ikke finnes på noe foto.

**Et dekk med spring er ikke vannrett noe sted.** Fotplater, pullerter, knær og sokler som er tegnet vannrett, ligger halvt under dekket. Regn dekkets helling der foten står (`dz/dx`), og legg plata i den.

**En rund hekk er smalere enn målene sier.** Bingen og pullertene akter holdt bredden på dekket, men hjørnene gikk ut gjennom plata, fordi hekken smalner i høyden også. Mål hjørnene, ikke midten av siden.

**Det som ligger oppå plata, må vite om det som er skåret ut av den.** Nagler, skjøter, dobbeltplater og renner ble lagt etter tabeller som ikke kjente lensportene. Én funksjon (`doub_z`, `doub_u`, hullene) svarer på hva som er i et punkt på skroget, og alt som legges på, spør den.

**Se ut gjennom vinduene, ikke bare på dem.** Fra rattet lyste karmen hvitt mellom to trerammer. Utenfra syntes det ikke. Et bilde fra skipperens øye hører til i hver runde.

**Se på lanternene med loven i hånda.** Topplanterna så riktig ut på alle bildene og lyste likevel hele horisonten rundt.

**Et navnefelt som settes av spillet, må ses fra der spilleren ser det.** På fem båter fant spillets eget søk veggen under bremmen, og bremmen skjulte øvre halvdel av navnet. `nameplaces.py find` måler bremmens forside med stråler, og `navn.test.mjs` ser på navnet forfra og 30 grader ovenfra.

**Se på de hvite veggene i nærbilde.** Skyggen bakes i hjørnepunktene, så en stor trekant drar skyggen fra et hjørne langt bortover veggen og gir en skarp kant der neste trekant begynner. På en vegg med små koøyer: `tight=True` i `hullkit.windows`, et tettere rutenett (`step` 0,30), `inset=0.05` i `calm_shade` der en tynn plate møter veggen i hjørnet, og `place=True` i `even_shade`.
