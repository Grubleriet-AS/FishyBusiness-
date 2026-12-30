# Skiffen: byggegrunnlaget for revisjonen (F5)

> Grunnlaget for revisjonen av `skiff` («Aluminiumsbåt 19 fot (5,9 m), 60 hk påhengs»), skriptet `tools/boats/skiff59.py`, etter
> malen i `sulebas-pilot-grunnlag.md` og arbeidsmåten i `sulebas-bygging.md` (kap. 7 og 11). Bestilt av Jonas 31.10.2026: «Løft den
> til samme nivå og arbeidsmåte som pilotbåten», «Mål: En mye mer detaljert modell enn vi har i dag», «Jeg har dessverre ikke
> tegninger eller noe sånt for hånd», og «lag gjerne modeller av utstyr som kan brukes felles på andre båter».
>
> Kildekoder: **R** skriftlig kilde, **G** målt av det gamle skriptet på generalarrangementet (tegningen ligger ikke i repoet),
> **J** Jonas' ord, **A** antatt (vanlig for typen, vårt valg), **M** målt på modellen.

## 1. Fakta om båten

| Hva | Verdi | Kilde | Følger for modellen |
|---|---|---|---|
| Type | Åpen platebåt i aluminium med midtkonsoll, kastedekk forut, benk akter med motorbrønn, påhengsmotor i et hakk i speilet, plattformer (pods) på hver side av motoren | R (`VESSELS.skiff.desc`), G | Låst |
| Lengde | 5,90 m (skroget 5,80 fra podenes akterkant til stevnen, 6,1 m o.a. med baugrulle) | R, G | `vessel3d`: −6 % til +3 % i båndet −0,3–1,5 m |
| Bredde | 2,45 m (skroget 2,42 m ved ripa, rundt 2,51 over fenderlista) | R, G | ±5 % |
| Dybde | 1,17 m (G); ripa 1,06–1,15 m over kjølen | G | Tabellene `SHEER`, `KEEL` |
| Dypgang | 0,30 m skroget (G); 0,6 m med motorbeinet (R, `VESSELS.draft`) | G, R | Vannlinja z = 0,30 |
| Deplasement | 1,0 t (`VESSELS`) | R | Se kap. 7: skroget gir 1,60 t ved tegningens vannlinje |
| Bunnreisning | 10,5° ved speilet, reversert kimming (sprutlist) | G | Snittene |
| Byggeår | 2008 | R | Lett slitt: aluminium, malt utenpå |
| Motor | 60 hk firetakts påhengsmotor, bensin, 25" stamme | R | Egen del `outboard` og `prop` (de svinger og går rundt i spillet) |
| Farger | Hvitt skrog, marineblå vannlinjestripe, grå bunn (Jonas' valg) | J | Sone 1 skrog, sone 2 stripe |

Tegningen det gamle skriptet ble målt etter (en GA av en australsk 5,9 m platebåt), ligger ikke i repoet; tabellene i skriptet er det
som er igjen av den. **Ingen mål er målt på et bilde i denne økta.**

## 2. Reglene som gjelder modellen

- Ingen ekte navn, merke eller logo (CLAUDE.md). Det gamle skriptet skrev produsentens navn i GLB-ens `name`; det tas bort.
- Bare utsiden; på en åpen båt er cockpiten utside.
- Ingen kjøpbart utstyr modellert inn: livbøya, karet, garna, stampene, lasten, haleren, juksamaskinene og ankeret settes av spillet
  på plassene i `kit`, `skiff` og `bower`. Skjermene i konsollen er en del av båten.
- Lanternene på lovlige plasser (kap. 6).
- Det spillet er avhengig av beholdes: typenavnet `skiff`, sone 1 og 2, delene `outboard`, `prop`, `cap`, `glass`, og alle ankrene
  (`eye`, `skipperAt`, `crewSpots`, `hauler`, `filler`, `pole`, `lights`, `deck`, `gw`, `stern`, `bow`, `side`, `beam`, `pl`, `rl`,
  `open`, `hand`, `skiff` med `wheel`, `wheelTilt`, `lever`, `motor`, `prop`, `tub`, `fisher`, `reel`, `haul`, `mach`, `stack`, `charm`,
  `skipper`, `seat`, `filler`, `names`, `work`, `kit`, `bower`).

## 3. Avgjørelser

| # | Spørsmål | Valg |
|---|---|---|
| B1 | Ombygging eller nytt skript? | **Nytt skript etter `ringnot38.py`/`snekke23.py`**, med rammen, tabellene, delene og ankrene fra det gamle. Skroget i dag er løse stykker (to sider, tre speilflater, to podkasser) som ikke kan bli én flate uten å skrives om. |
| B2 | Skala uten bilder | Tabellene (målt på GA-en av det gamle skriptet) er målestokken. Overlegget legges mot en linjetegning tegnet fra tabellene; `check()` sjekker mot `VESSELS` og lovens lanternekrav. Det er ikke et foto. |
| B3 | Dekket | Tårnplate (aluminium med mønster) på dørken, kastedekket og podene, slik platebåter ofte har; luker som ekte hull med renne og lokk. |
| B4 | Felles beslag | Nye beslag som andre båter kan bruke, legges i `fittings.py`: pullert, sidelanterne og rundtlys med skjerm, stangholder, luke, baugrulle, påhengsmotor. |
| B5 | Motorbrønnen | Brønnen får et eget gulv under hakket, så motorbrakettene og skruene synes som på en ekte båt. |

## 4. Gjennomgang før endring: avvikslista (31.10.2026)

Dagens modell rendret fra 15 vinkler (`scratchpad/sk/shots.py`): 11 190 trekanter nær, 990 fjern, ingen `lodm`. Spillet i begge
formater (`tests/skiffshot.py`, `TAG=for`). Kravlista B1–B22 (`docs/batplan.md` del 10), planlisten og M-punktene
(`kartlegging-spillet.md` kap. 6) gjennomgått.

| # | Avvik | Hvor | Alvor | Tiltak |
|---|---|---|---|---|
| A0 | **Spillet viser ikke Blender-modellen for egen skiff.** `glbHas('skiff')` spørres før modellfilene er lastet (`bootData`), og svaret «nei» huskes (`GLBHAS`), så `buildSkiff` bruker den gamle parametriske JS-modellen (baugrekke, rekker, levende skjermer). Blender-modellen synes bare i båtmarkedet og som NPC | `vessel3d.js` `glbHas`, `12-skiff.js` | H | Spørsmål til Jonas (kap. 8) |
| A1 | **Skroget er ikke én flate**: to sider som ikke deler punkter i kjølen, speilet i tre stykker, podene som egne kasser med egne sider; speilets nedre del går inn bak podene (skjulte flater) | `build_hull`, `transom`, `pod` | H | Ett nett: sidene, speilet, podene, ripa, foringen, benken, brønnen og dekkene deler punkter |
| A2 | **Flater i samme plan**: lukene og benkens sømmer er bokser oppå dekket (bunnen i dekkets plan), putene ligger på benken, speiltoppen (`ttop`) ligger i ripas plan, motorplata går gjennom speilet | `inside`, `transom` | H | Lukene som hull med renne og lokk, ingen bunnflater på det som står på dekk, alt som står på noe senkes 2–3 mm ned eller løftes |
| A3 | **Åpninger er ikke hull**: stangholderne er rør som står gjennom ripa, døra på konsollen er en plate som svever foran fronten, lukene er bokser | `fittings`, `console` | M | Stangholdere i ekte hull, lukene i ekte hull, døra med karm |
| A4 | **Den hvite rundtlysende står 0,86 m over sidelanternene**; vedlegg I 2(d) krever minst 1 m (båten går 24 kn, så regel 23 (d)(i) gjelder, ikke unntaket for under 7 m og 7 kn) | `fittings`, `anchors` | H | Lykta høyere (B8) |
| A5 | Sidelanternene er fargede terninger uten hus og uten skjerm (LYS-02) | `fittings` | M | Lyktehus med linse og skjerm |
| A6 | Skroget er helt glatt: ingen kjølskinne, ingen sveis, ingen løftelister, ingen stevnskinne (M3, M12) | – | M | Kjølskinne og stevnskinne, sveis i kimmingen, rundt speilet og podene, en løfteliste per side |
| A7 | Påhengsmotoren er kasser (prismer med harde kanter), propellen tre flate strimler, ingen trim/tilt, ingen anode, ingen vanninntak (M15) | `outboard` | M | Motoren bygd på nytt med runde former, propell fra `F.propeller`, brakettene, trimsylinderen, anode, inntak |
| A8 | Baugrulla er to plater og en sylinder; ingen baugøye (M13) | `fittings` | L | Baugrulle med kinn, rulle og sikringsbolt, baugøye på stevnen |
| A9 | Pullertene er bokser | `fittings` | L | Ekte hornpullert (felles beslag) |
| A10 | **Produsentens navn i GLB-en** (`name`: «Plate Alloy 5.9m Adventurer») (B20) | `main` | M | Nøytralt navn |
| A11 | Ingen slitasje (B16) | – | M | Hjørnefarge: skrubbemerker, grums ved vannlinja, slitt dørk, grått på bart metall |
| A12 | Foringen er en flat vegg fra dørk til ripe, uten sidelommer; dørken og kastedekket er flate | `inside` | M | Sidelommer som ekte åpninger, tårnplate, luke i dørken, dekselplate for tanken |
| A13 | Frontruta er én flat firkant; konsollen har ingen brytere, tenning eller karm | `console` | L | Buet rute med ramme, bryterpanel, tenningsbryter, dør med karm og hengsler |
| A14 | Ingen lensepumpeutløp, ingen lufting for tanken, ingen lenseplugg, ingen anoder på speilet, ingen løfteøyer (SKR-12, SKR-19) | – | L | Legges inn (ekte hull der det er hull) |
| A15 | Trekanter: 11 190 nær, langt under det båter under 12 m får (80 000) | – | – | Mål for revisjonen: 80 000–150 000 |

**Det som er bra og beholdes:** linjene (målt på tegningen), rammen og vannlinja, konsollens plass og ratt- og hendelplassen, setet,
plassene for folk og utstyr, navnestripene, motoren og propellen som egne deler.

### 4.1 Kravlista B1–B22 (før → mål)

| Punkt | Før | Mål | Merknad |
|---|---|---|---|
| B1 målte linjer, kontroll mot tegningen | ½ (målt på GA, overlegget krever tegningen) | ½ | Tegningen er ikke her; `check()` mot `VESSELS` og overlegg mot linjene fra tabellene |
| B2 plater, kjøl, propell | ½ | ✓ | A1, A6, A7 |
| B3 slingrekjøl, fendere, ripkapp, spygatt | ½ (fenderlist) | ✓ | Fenderlist, løftelister, ingen slingrekjøl (IR for en planende båt) |
| B4 overbygg, dører | IR | ½ | Konsollen med dør |
| B5 styreplass | ½ | ✓ | Ratt og hendel tegnes av spillet; konsollen, skjermene, kompasset, bryterne |
| B6 arbeidsdekket | ½ | ✓ | Luker, dørk, sidelommer; karet og haleren settes av spillet |
| B7 master, rigg | IR | IR | Bare lyktestanga |
| B8 lanterner | ½ | ✓ | A4, A5 |
| B9 anker, pullerter | ½ | ✓ | A8, A9; ankeret tegnes av spillet (`bower`) |
| B10 redningsutstyr | IR | IR | Livbøya settes av spillet (`kit.buoys`) |
| B11 eksos, tanker | ✗ | ✓ | Tanklufting, fyllestuss, lensepumpeutløp |
| B12 navnefelt | ✓ | ✓ | `names` følger den nye flaten |
| B13 flaggstang | ✓ | ✓ | Flagget på lyktestanga som før (`pole`) |
| B14 malingssoner | ✓ (1, 2) | ✓ | |
| B15 ankrene | ✓ | ✓ | Alle beholdes |
| B16 slitasje | ✗ | ✓ | A11 |
| B17 LOD | ½ (lod0, lod1) | ✓ | `lodm` lages når lod0 > 40 000 |
| B18–B22 | ✓ | ✓ | |

### 4.2 Planlisten (punktene som gjelder en åpen aluminiumsbåt; de andre er IR)

| ID | Før | Mål | Hvordan |
|---|---|---|---|
| SKR-01 proporsjoner | ✓ | ✓ | Tabellene fra GA-en |
| SKR-02 spring | ✓ | ✓ | `SHEER` |
| SKR-03 stevn | ½ | ✓ | Stevnskinne, baugøye |
| SKR-05 hekk | ½ (løse stykker) | ✓ | Speilet med hakket og podene i samme flate |
| SKR-06 spantform, kimming | ✓ | ✓ | Rett bunnplate, reversert kimming, rette sider |
| SKR-07 kjøl | ✗ | ✓ | Kjølskinne fra speilet til stevntoppen |
| SKR-09 plater og sveis | ✗ | ✓ | Sveis i kimmingen, rundt speilet og podene |
| SKR-12 overbordsutløp | ✗ | ✓ | Lensepumpeutløp og tanklufting i ekte hull |
| SKR-16 slitelister | ½ | ✓ | D-profil i gummi rundt ripa og speilhjørnene |
| SKR-18 aluminium | ½ | ✓ | Malt utenpå, bart metall i tårnplata og beslagene |
| SKR-19 anoder | ✗ | ✓ | To på speilet, trimfinnen og brakettene på motoren |
| DKS-02 dekksbelegg | ✗ | ✓ | Tårnplate på dørken, kastedekket, podene og lokkene |
| DKS-03 luker | ½ (bokser) | ✓ | Ekte hull med renne, lokk med hengsler og ring |
| DKS-08 leider | ✓ | ✓ | Badeleider på babord pod |
| FOR-04 pullerter | ½ | ✓ | Hornpullerter (felles `F.cleat`) |
| FOR-07 baugrulle | ½ (M13) | ✓ | `F.bow_roller` |
| FRM-01 propell | ½ (flate blad) | ✓ | `F.propeller`, tre blad, fast stigning |
| FRM-06 eksos | ✗ | ✓ | Gjennom navet; tomgangsutløp og kontrollstråle |
| FRM-07 bunnstoff, vannlinje | ½ | ✓ | Grensene skåret i flaten, med spring; slim ved vannlinja |
| LYS-02 sidelanterner med skjerm | ✗ | ✓ | `F.side_lantern` |
| SIK-03 livbøye | IR | IR | Spillets (`kit.buoys`) |
| SJK-01 aluminium | ½ | ✓ | |
| SJK-07 lister | ½ | ✓ | |
| SJK-08 dekksutstyr | ½ | ✓ | Puter, sete, lommer; kar og stamper er spillets |
| MAN-07 skala | ✓ | ✓ | `brotest` |
| SLT-02, -04 rennestriper, vekst | ✗ | ✓ | Under lensepumpeutløpet, slim ved vannlinja og på motorbeinet |

### 4.3 M-punktene som gjelder skiffen

M3 og M12 (glatte flater): A6. M13 (baugrulle som klump): A8. M15 (flate propellblad, ingen anoder): A7, A14. D6 (90 hk-motoren
har ingen egen modell): motoren blir et felles beslag med hestekrefter som parameter, så en 90 hk kan lages; å vise den i spillet
er en egen oppgave.

## 5. Målene (tabellene i skriptet)

Rammen: x forover fra podenes akterkant, y til babord, z opp fra kjølen ved speilet; vannlinja z = 0,30; spillets origo x = 3,0.
Speilet x = 0,60, stevnen x = 5,80. Tabellene `KEEL`, `SHEER`, `HBS` (halvbredde ved ripa), `HBC` (halvbredde i kimmingen) og `ZC`
(kimmingens høyde) er uendret fra det gamle skriptet (G). Dørken z = 0,45, kastedekket 0,82 (fra x 4,08), baugdekket ved ripa fra
x 5,35, ripas bredde 0,19, podene z 0,62, hakket z 0,70.

## 6. Lanternene

Sjøveisreglene (FOR-1975-12-01-5) slik de står i `docs/batplan.md` del 11. Båten er 5,9 m men går 24 kn, så regel 23 (d)(ii) for
under 7 m og høyst 7 kn gjelder ikke; regel 23 (d)(i): én hvit rundtlysende og sidelanterner. Vedlegg I 2(d): den rundtlysende
minst 1 m over sidelanternene. Typer i ankrene: `allround`, `port`, `stbd` (`lanterntest`). Den hvite skal stå på samme stang som
flagget (`pole`) og innenfor 1 m av den, så spillet ikke tar den for en mast (`mastTop`, vimpelregelen).

## 6.1 Kritikksløyfen (31.10.2026)

Verktøyene: `shots.py` (19 vinkler, se `skiff-bygging.md` kap. 4; K1, K2, K3, K4, K5 og K7 i planlisten kap. 30.3, K6 om natta med
`night.py`), `clip.py` (klasjsjekken langs normalen i snittet, også skrogets egne dekk), `skiff59.py check` og eksporten. Det finnes
ikke noe foto å legge over (kap. 7).

| Runde | Hva | Funnet | Rettet |
|---|---|---|---|
| 0 | `check()` | Deplasementet 1,60 t ved tegningens vannlinje mot 1,0 t; den hvite 0,86 m over sidelanternene | Lykta løftet til 1,05 m over; dataene ikke endret (kap. 7) |
| 1 | Første rendring (53 007 trekanter) | En kile i skyggen på baugsida; baugrullas kinn med feil omriss; for mye grønt på bunnen | Kinnene etter dekket til stevnen (`x_end`); slimet smalere |
| 2 | Klasjsjekk | 40 punkter: pullertenes føtter 3 mm ned i ripa (meningen) | Sjekken godtar inntil 6 mm i flaten: 0 |
| 3 | Vindskjermen (Jonas: «festet på en realistisk måte») | Ruta svevde 6 cm over konsolltoppen; bøylens bakre bein sto utenfor konsollen | U-skinne skrudd til toppen, gummilist, braketter boltet gjennom ruta, bøylen på sidefester med tre klemmer |
| 4 | Kilen igjen | Kastedekkets lukekolonner (±0,58) ble ikke klemt inn der båten smalner: en strimmel dekk stakk ut gjennom sida forut; klasjsjekken prøvde ikke skrogets egne dekk | Kolonnene klemt inn til foringen; sjekken prøver nå også skrogets dekk: 0 |
| 5 | Konsollen (Jonas: «Er skjermene på konsollen tiltet fremover?») | Skjermene lente toppen mot skipperen og vendte ned (arvet fra det gamle skriptet) | Toppen forover, de vender opp mot ham; ankrene for de levende skjermene med; rattet som felles beslag (`F.helm_wheel`) og egen del `wheel` |
| 6 | Planlisten kap. 29 | Vannlinjestripa gikk vannrett; ingen rennestripe under utløpet | Grensene på skrå plan med spring (15 mm/m); rennestripe under lensepumpeutløpet |
| 7 | Spillet, før og etter | Egen skiff ble tegnet med den gamle JS-modellen (A0); etter rettingen sto øyet på broa foran konsollen (`VGEO.skiff` fra før modellen var hentet) | `glbHas` og `VGEO.skiff` rettet; levende skjermer på modellens konsoll |
| 8 | Sløyebordet og karet (Jonas: «Det går jo ikke», «logisk og realistisk») | Spillets bord sto bak skipperen oppå setet og benken; blødekaret ved skipperens sete | Eget sløyebord over babord ripe ved konsollen (`work.own`), blødekaret på dørken forut for fiskeren på styrbord, fangstkaret babord forut for sløyebordet. Klasjsjekken fant brakettbeinet 5 cm ut fra sida: kortet til fenderlista. 0 |
| 9 | Broa i spillet | Skjermene helt i nedkanten under knappene | Blikket senket fra −0,30 til −0,40 rad (`hp`) |

| 10 | `vessel3d skiff` | Skroget målt 2,60 m bredt mot 2,45 (±5 %): sløyebordet stakk 16 cm forbi ripa | Bordet 6 cm forbi fenderlista (som trebåtens): 2,54 m, grønn |

## 6.1b Testene (31.10.2026)

Grønne: `vessel3d skiff` (174 621 punkter nær, 119 013 middels mot 120 000; 6,02 × 2,54 m), `brotest skiff`, `lanterntest`
(`['allround', 'side', 'side']`), `vesseltest`, `camtest`, `moortest`, `maletest`, og skiffens linje i `regmarktest`. Rød som var rød
før (trebat-grunnlaget kap. 6.3): `regmarktest` for `ringnot38`. Skjermbilder fra spillet i begge formater, før (`TAG=for`, med den gamle
JS-skiffen) og etter (`TAG=etter`): `tests/out/skiff_*`. Nattbildet K6 rendret i Blender (lanternene tent).

## 6.2 Arbeidet om bord (plassene)

Fiskeren står ved styrbord ripe forut for konsollen ved haleren (`skiff.fisher`, `haul`); blødekaret står på dørken rett forut for ham
(`work.tub`), så fisken går fra ripa rett i karet; sløyebordet er båtens eget, tvers over babord ripe ved konsollen (`work.table`,
`own`, `top`), og den som sløyer står på dørken mellom bordet og konsollen; den sløyde fisken går i fangstkaret med is babord forut
for bordet (`kit.tubs`). Avfallet går over ripa. Skipperen står ved rattet med setet bak seg; mannskapet sitter på benken akter.

## 7. Det som ikke kan måles

- **Deplasementet:** skroget gir 1,60 t under tegningens vannlinje (0,30 m) mot 1,0 t i `VESSELS`. Tegningens dypgang er trolig
  lastet (skrog rundt 0,6 t, motor, bensin, to mann, 350 kg fangst og 150 kg is gir rundt 1,5 t). Dataene endres ikke.
- **Alt på tvers og alt inni** (konsollen, benken, lukene, lommene, beslagene) er antatt for typen; bare linjene er målt.

## 8. Spørsmål til Jonas

Se A0: skal egen skiff i spillet vise Blender-modellen (rettingen i `glbHas`), eller skal den gamle JS-skiffen stå?
**Jonas 31.10.2026: «Blender + levende skjermer».** `glbHas` husker bare «ja», og modellen får ankre for skjermene i konsollen
(`skiff.scr`: kartplotteren, målerne og VHF-plassen), så spillet tegner de levende skjermene der (`12-skiff.js`).

## 9. Bilder som ville gjort resultatet bedre

Et bilde rett fra siden av en 5,9 m åpen aluminiumsbåt med midtkonsoll (helst en med kjent lengde, f.eks. en annonse), et rett
akterfra (speilet, hakket, podene og motoren), et ovenfra inn i båten (konsollen, benken, lukene) og nærbilder av konsollen og
motorbrønnen.

## 10. OB5: ekte arbeid om bord og karakteren etter Jonas' skala (09.11.2026)

Steg 83 i `docs/planer/koen.md`, Jonas' økt på grenen `ccr-b0ab5771-n45cmj`. Jonas 09.11.2026: «at arbeidet ombord utføres på en så ekte måte som mulig, at mannskapet oppfører seg som ekte mennesker, at utstyr står plassert på rasjonelle og logiske plasser, at utstyr opereres på en realistisk måte, at ingenting clipper inn i andre ting». Før- og etter-bildene er tatt med `tests/ombord.py skiff` i begge formater, bare bilder (Jonas: «Ikke ta videoopptak»); arkene ligger i `docs/okter/2026-11-09-ob5/`.

### 10.1 Det som er endret

- **Den som sto utenfor båten ved sløyingen** (4.2 i `om-bord.md`, alvor A) var nummer to, ikke den som sløyer: uten `work.mate` la spillet ham 0,62 m fra bløggekaret bort fra bordet, og på skiffen er det utenfor babord side. Han står nå på styrbord side av dørken ved fangstkaret og ser mot det (`work.mate` med retningen som fjerde tall), og iser der. Den som sløyer, står der han sto: på dørken mellom konsollen og sløyebordet, vendt utover.
- **Plassene for arbeidet** som på trebåten (OB1): linehaleren på stolpen sin (`haulFoot`) rett forut for fiskeren med skiva i brysthøyde; juksamaskinene på 2,62, 3,80 og 2,10 m, klar av haleren (den midterste sto der stolpen står); garnet for hånd over ripa ved fiskeren (`rail`, valg 21 B); setting over styrbord låring mellom stangholderne (`set`), der motoren ikke er i veien, med den andre sittende på styrbord benk (`setter`) og skipperen ved rattet; ved trekket står den andre forut for fiskeren og legger lina i stampen ved føttene (`coil`, `coilTub`); ved kaia tar skipperen tauene selv (`moor`).
- **Stampene og garnbinga** står på dørken akter, styrbord for skipperen og akter for konsollen, der redskapet går ut. Før sto stampene forut for fiskeren og binga på kastedekket, så settingen over hekken gikk gjennom konsollen og skipperen (F20, sett i før-bildet av garnsettingen). Det er plass til to stamper etter hverandre, ikke to i bredden (`kit.stamps.n` 2, resten stables oppå); binga er 0,62 av 460 l-karet. Frakten står fortsatt på kastedekket (paller får ikke plass på dørken).
- **Vekta** (valg 18 A, `disp` er den tomme båten): tegningens vannlinje 0,30 m ga 1,60 t, en lastet vannlinje. **Formen er ikke endret**: den tomme båten flyter på 0,23 m (0,96 t mot 1,0 t), og `check()` feiler nå over 10 %. Bunnstoffet og vannlinjestripa står der tegningen har dem, så de synes over vannet når hun er tom, som på en ekte båt. Fordi skroget ikke er formet om, er valg 22 B (bildene før skroget endres) ikke utløst; bildene under er funnet likevel.
- **90 hk-motoren** (D6): samme motor ved 90 hk som egne deler (`outboard90`, `prop90`), tegnet når spilleren har kjøpt den (`EQUIP.motor90`).
- **Vekta om bord** (`STAB_AT` i `core/03c-stability.js`): dekket 0,22 m over vannlinja, garnet og stampene akter, haleren på stolpen.

### 10.2 Bildene (valg 22 B)

Søkt etter offentlige bilder av en 19 fots aluminiumsbåt med midtkonsoll og påhengsmotor. Treffene på Wikimedia Commons er finske aluminiumsbåter med konsoll, ikke platebåter av typen, og ingen har oppgitte mål i treffet:

- «Buster Magnum aluminium boat with Yamaha F225 engine» (aluminiumsbåt med påhengsmotor): https://commons.wikimedia.org/wiki/File:Buster_Magnum_aluminium_boat_with_Yamaha_F225_engine.jpg
- «Buster Magnum E aluminium boat»: https://commons.wikimedia.org/wiki/File:Buster_Magnum_E_aluminium_boat.JPG
- Kategorien med flere av samme slag (der også en «S cc», midtkonsoll): https://commons.wikimedia.org/wiki/Category:Buster_boats
- «Aluminum Fishing Boat» (en liten åpen aluminiumsbåt): https://commons.wikimedia.org/wiki/File:Aluminum_Fishing_Boat.jpg

Sidene og bildene er **ikke sett**: `commons.wikimedia.org` og `digitaltmuseum.no` er stengt i øktas nettverk. Navnene står bare her som kilde, aldri i spillet. Vekta til typen er sjekket mot annonser i søket (en 19,4 fots konsollbåt i glassfiber oppgis til rundt 975 kg tørr, en 19,8 fots aluminiums fiskebåt til rundt 700 kg uten motor), som passer med 1,0 t for skiffen med motor og bensin.

### 10.3 Karakteren (forslag; Jonas setter den)

Etter Jonas' skala (valg 17, `om-bord.md` kap. 2). Forslaget i OB0 var 57 etter en annen skala.

| Punkt | Vekt | Forslag | Begrunnelse |
|---|---|---|---|
| Skrogutforming | 20 | 15 | Skroget er én flate etter tabellene fra tegningen (kap. 5), med kjølskinne, sveis og poder, og vekta stemmer nå (0,96 t mot 1,0). Trekk: ingen tegning eller bilde av typen er sett (10.2) |
| Detaljer | 20 | 15 | Tårnplate, luker som ekte hull, lister, lanterner med skjerm, konsollen med festet vindskjerm, motoren og nå 90 hk-motoren som egne deler. Trekk: materialene er ikke PBR (F2) |
| Lanterner | 5 | 4 | Lovlige plasser, den hvite 1,05 m over sidelanternene (`check()`); ikke sett om natta i denne økta |
| Styrhus | 10 | 8 | Midtkonsoll med levende skjermer, ratt og gass; `brotest` |
| Arbeidsflyt | 25 | 18 | Setting fra stampene og binga akter over låringen med én ved rattet og én som mater, trekket med én ved haleren og én ved stampen, garnet for hånd over ripa, sløyingen med begge inne i båten, ingen teiner, skipperen ved tauene. Trekk: håndbåtene har ingen klippesjekk (alt er sett, ikke målt); den andre sitter fortsatt ledig akter under juksa; garnet legges i binga akter mens den andre står forut ved trekket; tauene og fenderne selv er OB2s |
| Utforming av dekk | 20 | 15 | Redskapet står der det settes fra, haleren der fiskeren når den, maskinene klar av den, karene der de var. Trekk: stampene og binga sperrer gangen på styrbord side av konsollen når de er om bord, og knærne til den som mater, står over binga; frakten står forut på kastedekket (trimmer henne på nesa) |
| **Sum** | **100** | **75** | På grensen. Det som løfter mest: bilder av typen (10.2) og en klippesjekk for håndbåtene |

Jonas setter karakteren.

## 11. Tredje utgave: bar aluminium, sveiste plater og detaljene fra ekte båter (påbegynt 28.12.2026, steg 300)

Jonas 28.12.2026: «Husk, du får ganske frie tøyler designmessig så lenge realismen er ivaretatt.» De tre andre kravene hans for båtene på nytt (laget for å males, tilpasset arbeidet og redskapet, detaljer fra ekte fiskebåter) står i `docs/planer/start/300.md`.

### 11.1 Kildene (sett 28.12.2026; bildene ligger ikke i repoet)

Tre annonser for helsveiste aluminiumsbåter på 5,5 til 6,1 m til arbeidsbruk på norskekysten, med rundt 35 bilder av skrog, dørk, konsoll og motorbrønn:

- 5,5 m med midtkonsoll og baugport: https://www.finn.no/393794913
- 6 m arbeidsbåt: https://www.finn.no/mobility/item/445432108. Annonsen oppgir marint aluminium EN AW-5083, 6 mm plate, 8 mm kjøl, 10 mm forsterket akterspeil, tettplasserte spant og 16° bunnreisning akter (**R**).
- 6,1 m arbeidsbåt, både blank og malt: https://www.finn.no/mobility/item/457126233

Og en byggeblogg for en platebåt på 5,75 m over alt, med bilder av platene, kjølsveisen og forsterkningene: https://craigsboatbuild.blogspot.com/2014/01

Alle tre båtene i annonsene har baugport, og to har styrhus. Skiffen har midtkonsoll og spiss baug og skal fortsatt ha det; det er materialet, sveisingen, listene og utstyret som hentes fra bildene, ikke formen. Bilder av nettopp en 5,9 m åpen fiskebåt i aluminium med linehaler er ikke funnet.

### 11.2 Det modellen mangler mot bildene

| # | Ekte båter | Modellen i dag | Tiltak |
|---|---|---|---|
| 1 | Blankt aluminium: grå, matt og skyet, med valseretning, riper og mørke felt rundt sveisene | Hvitmalt og helt jevn, ser ut som plast | Umalt skal være bart aluminium. Hvitt skrog var Jonas' valg 31.10.2026 og finnes fortsatt i malerbutikken |
| 2 | Lyse, brede sveiser i alle hjørner og skjøter, også mellom platene i dørken | Tynne sveiser i samme farge som skroget | Sveiser med perler og lysere farge, plateskjøter i sidene og dørken |
| 3 | Tykk svart gummilist rundt ripa og skrå gummilister nedover sida, eller en langsgående slitelist | Bare en tynn list rundt ripa | Kraftig ripelist og skrålister, plassert der redskapet går over |
| 4 | Rør i aluminium: rekke på ripa, bøyler forut og rundt motoren, solide pullerter av rør | Ingen rekke, små hornpullerter | Lav rekke der den ikke er i veien for haleren, linene og bordet, motorbøyle og rørpullerter |
| 5 | Tårnplate som speiler lys, med rutemønster, avløp og sklisikre felt på podene | Tårnplate som en jevn grå flate | Tydeligere mønster og slitte gangfelt, svarte felt på podene |
| 6 | Konsollen er en kasse i blank plate med synlige sveiser, svart dashbord med skrudd front, vindskjerm med tykk svart ramme og visker | Hvit, avrundet kasse med tynn rute | Konsollen bygd om i plate, med samme plass for ratt, hendel og de levende skjermene |
| 7 | Slanger og kabler i svart strømpe fra motoren inn i båten, batteribryter, lensepumpe og håndtak | Motoren står uten kobling til båten | Kabelstrømpe, styrestag, bensinslange, bryter |
| 8 | Sideplater med spant og stivere innvendig, stropper og lommer | Glatt foring | Synlige spant og stivere der foringen er åpen |
| 9 | Utenbords ligger bolter, løfteøyer, spygatt og avløp | Delvis på plass | Spygatt og avløp der dørken drenerer |

### 11.3 Det som ikke endres

Ankrene, filnavnene, rattets og hendelens plass, de levende skjermene, motoren på 60 og 90 hk som egne deler, og vannlinja for den tomme båten (10.1). Alt redskapet spillet setter ut, prøves på nytt etter første eksport: `leppestabel`, `oppmodell` og `trim` først.

### 11.4 Det som er bygd (28.12.2026)

| # (11.2) | Bygd |
|---|---|
| 1 | Umalt er hun bar 5083-plate: grå og matt, med skyer av oksid i to størrelser, valseretning, riper og spant som skinner gjennom sida (platen trukket inn 3 mm mellom spantene). Hvit, og alt annet, males i Malerverkstedet |
| 2 | Sveiser som rader av perler (lyse på toppen, mørke der de møtes) i kimming, speil, poder, foring, dørk, konsoll og under dobbeltplata. Børstede felt langs sveisene om bord. To plateskjøter i dørken og én i kastedekket. **Ingen skjøt i sidene:** platene leveres i 6 m, så en side på 5,9 m er én plate |
| 3 | D-list i svart gummi, 68 × 34 mm i aluminiumsskinne, rundt ripa. En rørlist langs sida i høyde 0,62–0,71 m, og fem skrå gummilister per side fra ripelista, over kanten på dobbeltplata og ned til den |
| 4 | Rørrekke på begge sider av baugen (0,27 m) og en lav til babord akter (0,13 m), fire rørpullerter med tverrpinne. Ingen rekke til styrbord akter for baugen: redskapet går over der. **Motorbøylen er ikke bygd:** motoren svinger 30° med 0,87 m rekkevidde og vippes, leideren står på babord pode og linesetteren på speilet, så en bøyle ville stått i veien for alle tre |
| 5 | Tårnplata er lagt om til små blanke linser i kryss på matt plate, blankere der de går, med avløp i hjørnene. Svarte gripefelt på podene og på ripa der de klatrer over |
| 6 | Konsollen er en platekasse med brettede fronthjørner, sveiser i kantene og rundt foten, luke og lufterister foran, dør bak, svart skrudd dashbord, bryterpanel, dødmannssnor, og vindskjerm av tre plane ruter i svart ramme med visker. Rattet, hendelen, skjermene og bøylen står der de sto |
| 7 | Kabelstrømpe og bensinslange med pumpeball fra motorbrønnen, hovedbryter, luke og spyleslange på benkens front |
| 8 | Spantenes flatjern og en vinkel over lommene på innsida, fri av livbøyenes plasser |
| 9 | Spygatt med gummiklaff på begge sider, lensepumpens utløp og tanklufta som ekte hull. Før ble ikke ett av dem skåret ut: en stasjon sto midt i hver åpning. `build()` stopper nå hvis et hull mangler. Løfteøyer og fester på speilet |

Rollene i arbeidet: garnkaret er flyttet fram til (1,70, −0,655), så det ikke står under knærne på den som setter garn; stolen er grunnere og 7,5 cm lenger akter, og skipperen 3 cm fram, så leggene ikke går inn i puta. `STAB_AT.skiff` følger.

**Fargene:** sone 1 skroget, 2 vannlinjestripa og slitelista, 3 konsollen, benken og innsida, 4 dørken, baugdekket, podene og toppen av ripa. Gummien, rørene, sveisene under vannlinja og rustfritt har ingen sone. Malerverkstedet kaller sone 3 «Konsollen og innsida» og sone 4 «Dørken og ripa». Feltet for navnet (x 0,70–1,42) er holdt fri for lister, sveisespor og skitt.

**Merket og kallesignalet har faste plasser** (`MARKS` og `CALLS` i skriptet, `marks` og `calls` i ankrene), som på trebåten: merket under platekanten i baugen, 15 cm høyt, og kallesignalet rett under det, 9,6 cm, begge fri av slitelista og den fremste skrålista. `regmarktest` var rød uten dem: spillet leter selv etter en slett flate, og la merket over rennene fra gummien (46 trekanter foran plata, grensen er 0) og kallesignalet over skrålistene (114). Plata er vasket lysere under all skriften, så bokstavfargen ikke står og vipper mellom svart og hvit.

**Tofargelinja:** den falt med platen der sida trapper ned til podene, så det hang en kile av den ene fargen inn i den andre (også før). `topsides` i `vessel3d.js` fører nå ripa videre over podene på en åpen håndbåt; `tests/unit/tofarget.test.mjs` var rød før (18,6 cm hopp) og vokter at linja på alle andre båter ligger der den lå.

### 11.5 Skitten og rennene (Jonas 28.12.2026)

Jonas: «Kan du også se hvordan skitt og renninger og sånt lages i dag og om det eventuelt kan forbedres på en måte som er mer realistisk?» Svaret og verktøyet står i `docs/systemer/3d-baater-og-animasjon.md` («Skitten og rennene»). På skiffen: gummien blør svart under dobbeltplata og fra foten av hver skrålist, spygattene og lenseutløpet har brune renner med saltkant, blod og slim går ned fra sløyebordet (babord) og der bruket kommer inn (styrbord), gjørme og rust fra ankeret på begge sider av stevnen, rust fra løfteøyene, en brun og grønn rand i vannlinja som er høyest i baugen, og renner, blodflekker og gjørme om bord.

### 11.6 Tallene

| | Før | Nå |
|---|---|---|
| Nær (`lod0`), trekanter / punkter | 55 035 / 90 685 | 76 998 / 82 822 |
| Mellom (`lodm`) | 36 499 / 71 851 | 20 036 / 20 901 (bygd av skriptet, ikke klemt sammen) |
| Fjern (`lod1`) | 2 507 / 3 286 | 2 547 / 2 813 |
| Fila | 4,66 MB (GLB) | 3,42 MB |
| Deplasement ved 0,23 m mot `VESSELS` | 0,96 mot 1,0 t | 0,96 mot 1,0 t (grensen i `check()` er strammet fra 10 til 5 %) |

Rennene er en film for seg selv til skyggen er bakt: da var plata under dem i skyggen av dem, og hver renne fikk en mørk sky og en takkete kant. Nå tar hvert hjørne i filmen fargen, malingsskyggen og den bakte skyggen fra trekanten den ligger på (`skitt.lay`), blandet mot skitten etter hvor sterk den er der, så en kant med styrke null ikke kan skilles fra plata.

### 11.7 Arbeidet om bord, sett i spillet

`tests/ombord.py skiff` på den gamle og den nye modellen, liggende. Bildene viser det samme arbeidet på de samme plassene.

| Oppgave | Sett | Merknad |
|---|---|---|
| Ved kai: fortøye, kaste loss, losse, ise, hvile | ja | Folkene står på dørken og kastedekket, ingen i rekka |
| Til feltet | ja | Skipperen ved rattet, leggene klar av stolen (5 cm) |
| Juksa for hånd og med to maskiner | ja | Styrbord ripe, der det ikke er rekke |
| Sløying | ja | Bordet over babord ripe, blødekaret rett akter for det |
| Line: sette og trekke, med linesetter | ja | Stampene midtskips til styrbord, haleren forut for konsollen |
| Garn: sette og trekke | ja | Karet er flyttet fram, så den som setter, har plass til knærne |
| Leppefiskteiner | ja | Stablene får plass (`leppestabel`) |
| Garnrenne | nei | Kan ikke kjøpes til henne: den krever 7,5 m (`EQUIP.garnrenne.fit`) |

### 11.8 Klippsjekken og Gemini

`tools/boats/qa/clip_skiff59.py` er ny. Den fant 24 flater i samme plan (endene på gummilistene mot skinna, skjermene på sidelanternene mot kassa); de er rettet, også i `fittings.side_lantern` for de båtene som bygges på nytt etter denne. Igjen står fem par i samme farge, som ikke synes, og baugøyet, som skal gå gjennom stevnen.

Gemini fikk før- og etterbildene (28.12.2026; det første kallet ble brutt av verktøyets tidsgrense, det andre svarte). **Tatt med:** skroget var for mørkt og matt til å leses som blankt (lysnet fra 0,47 til 0,51, blankere), sota under gummien var for tung (ned en femdel), skrålistene så ut som merker fordi de stoppet under dobbeltplata (går nå opp til ripelista), navnet var svakt i hvitt på metallet (platen er lysere og rengjort under navnet, så spillet velger svart; de to sidene regnes nå sammen, for styrbord ble svart og babord hvit), rustfargen på stålbåtene i flåten var for oransje, trådene kunne flimre på avstand, og en modell med egne renner fikk flåtens oppå sine. **Ikke tatt med:** å fjerne skrålistene (de står på ekte båter, 11.1), plateskjøter i sidene (over), lanternene flyttet til konsollen (plassen er lovlig og valgt 31.10.2026), spygatt og leider «mangler» (begge finnes: hull i sida ved x 1,72 og leideren på babord pode), rattet «klipper» (det mørke nederst i førersynet er kompasset på konsollen, på samme plass som i den gamle modellen; rattet ligger under bildekanten).

### 11.9 Karakteren (forslag; Jonas setter den)

| Punkt | Vekt | 09.11 | Nå | Begrunnelse |
|---|---|---|---|---|
| Skrogutforming | 20 | 15 | 16 | Samme linjer etter tegningen; vekta innen 5 %. Trekk: ingen tegning av akkurat en 5,9 m fiskebåt |
| Detaljer | 20 | 15 | 18 | Lista i 11.2 er bygd, én for én, med det som er utelatt og hvorfor |
| Lanterner | 5 | 4 | 4 | Som før; sett tent om natta 29.12.2026, rødt til babord, grønt til styrbord og hvitt rundt |
| Styrhus | 10 | 8 | 9 | Konsollen etter bilder; skjermene, rattet og hendelen virker |
| Arbeidsflyt | 25 | 18 | 21 | Alt redskapet hun kan ha, er sett; garnkaret og stolen flyttet. Trekk: binga sperrer fortsatt styrbord side når garnet er om bord |
| Utforming av dekk | 20 | 15 | 17 | Dørken, benken, bryteren, slangen og avløpene som på ekte båter |
| **Sum** | **100** | **75** | **85** | |

### 11.10 Usikkert

- Ingen av kildene viser en 5,9 m åpen aluminiumsbåt med linehaler; utstyret er satt sammen av fire båter og en byggeblogg (11.1).
- Ikke prøvd på iPhone. Flimring av sveisene og rennene i bevegelse vises ikke i bildene; det ser Jonas på nettbrettet (`docs/spill-dette/skiff-281226.md`).

## Endringslogg

- 31.10.2026: første versjon, gjennomgangen før endring.
- 09.11.2026: OB5 (kap. 10): arbeidet om bord, vannlinja for den tomme båten, 90 hk-motoren.
- 28.12.2026: tredje utgave (kap. 11): kildene og lista over det som mangler, skrevet før skriptet; så modellen, rennene og tallene (11.4–11.6).
