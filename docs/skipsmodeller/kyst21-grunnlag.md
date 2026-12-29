# Den eldre kystbåten 21 m (`kyst21`): byggegrunnlag

OB13, steg 91 i `docs/planer/koen.md` (Jonas' økt 11.11.2026, grenen `claude/charming-faraday-my9nnq`). Båten er bygd på nytt etter
pilotbåtens arbeidsmåte (`sulebas-bygging.md`), med `kyst15.py` og `malo36.py` som mal for koden. Byggefila er `tools/boats/kyst21.py`.
Funnene som skulle rettes, står i `docs/planer/om-bord.md` 4.10.

## 1. Fakta om båten

| | |
|---|---|
| Spillets data (`VESSELS.kyst21`) | 21 × 7,2 × 3,4 m, `disp` 190 t (den tomme båten, valg 18 A), stål, bygd 1978, 900 hk, `crewMax` 6, rom 90 m³, dekkslast 10 t, kran 2 t, `jukseMax` 8, garn 240, stamper 33, teiner 30 |
| Typen | Eldre norsk kystbåt i stål med bakk, rundgatt, galge om styrbord, åpent arbeidsdekk og hus akter |
| Kildene | Bildene Jonas viste 06.10.2026 («Hindholmen», «Erkna»); de ligger ikke i repoet. Ingen tegning. `docs/okter/2026-11-11-ob13/bilder-av-typen.md` sier hva økta fant og ikke fant på Commons (ingen bilder er sett) |
| Fargene | Jonas lot oss velge («Skroget trenger ikke være grønt»): oksblodrødt skrog, hvit ripestripe, svart bunn, lakkert teakstyrhus på hvitt dekkshus, kremgule master og bom |

Rammen i skriptet: x forover fra rorstammen, y mot babord, z opp fra kjølens underkant akter; vannlinja er z = 3,40. Skroget går fra
x −1,6 (rundgattens spiss) til 19,4 (stevnens topp). Spillets midtskips er x 8,9.

## 2. Reglene som gjelder modellen

- Bare utsiden (CLAUDE.md). Ingen redskap modellert inn: haleren, karene, flåtene, livbøyene, radaren og kranen er spillets og settes
  på ankrene. Skipets egne systemer står: galgen, masta med lastebommen, lastevinsjen på bakken, ankerspillet, halerullen på ripa og setterullen
  i hekken.
- Ingen ekte firmanavn. Forbildenes navn står bare her og i kommentarer.
- Valg 26 (Jonas 09.11.2026): brem på styrhustaket som skrår innover oppover, spygatt uten klaffer. Ingen pyntefendere (10.11.2026).
- Valg 18 A: `disp` er den tomme båten.
- Jonas 11.11.2026, underveis i økta: «jeg tenker modellen burde være sånn 140000 trekanter i nær. Dette burde bli en vakker båt rett og
  slett». Nærmodellen er 141 982 trekanter.

## 3. Avgjørelser

| # | Hva | Valgt | Hvorfor |
|---|---|---|---|
| B1 | Vekta (249 t mot 190) | **Bunnen tegnet på nytt**, ingen `WLE` | Avviket lå i formen: snittene var superellipser med nesten flat bunn. De nye snittene har 8° bunnreis midtskips og en stangkjøl; modellen veier 190,1 t ved tegningens vannlinje, så spillets vannlinje er tegningens |
| B2 | Hekken | Rundgatt som ett med skroget: profilen stiger fra akterstevnen til spissen, i plan rund | Den gamle hekken var en egen flate med en kloss til dødved under |
| B3 | Bakken | Dekket 1,97 m over hoveddekket ved fronten, dør 1,80 m over en terskel på 0,12 m, leider om styrbord | Den gamle lå 1,0 m over dekket med en dør på 0,86 m |
| B4 | Bakkens kledning | Skansen sveiper opp fra ripa til bakkens kledning over 0,9 m akter for fronten; kroppen tegnes alltid til spranget, og kledningen står rett videre opp | Første utkast lot snittet følge toppen, og fenderlista fikk en bølge under sveipet |
| B5 | Huset | Kortet inn og flyttet forover (x 2,40–8,00; før 1,0–7,4): **et akterdekk bak huset** | F20: garnet og lina gikk fra luka gjennom huset til hekken. Nå står garnkarene på akterdekket rett innenfor setterullen |
| B6 | Setteplassen | En rull mellom to kinn på hekkens skansekledning, 0,55 m om styrbord for flaggstanga (`kit.setter`) | Erstatter tabellen `SETTERS.kyst21` i `vessel3d.js` |
| B7 | Sløyebordet | 2,0 m langs styrbord skansekledning akter for blødekaret, med spylerør over | F19: tre som sløyer, sto i hverandre ved et bord på 0,9 m. Røret gjør også at bordplata ikke blir «dekk» i spillets gangkart |
| B8 | Den som iser | Ved lukas styrbord karm (`work.pack`) | «Isingen ved luka» (4.10) |
| B9 | Juksa | Åtte plasser i modellen (`anchors.jigZ`): fire om babord langs arbeidsdekket, fire om styrbord langs sidedekket ved huset, 1,05–1,2 m imellom | F21. Styrbord ripe på arbeidsdekket er opptatt av haleren, karet og bordet. `jukseMax` står på 8 |
| B10 | Kranen | Spillets, på bakkdekket om babord akterkant; hun legger babord til (`quay: -1`) | F22. Modellen kan ikke gjøre kranen eldre (M16): den er spillets felles kran. Hennes egen lastebom med vinsj står på masta |
| B11 | Lanternene | Topplanterna på mastetoppen, fiskelysene på armer under den, sidelanternene på skjermer ved båtdekkets forkant | Vedlegg I for 20 m og over, kap. 5 |
| B12 | Dekkshusets indre | En mørk flate en meter over dekket inne i huset | Spillets gangkart fant et rom med ståhøyde under båtdekket og satte rorplassen der |
| B13 | Garnbingen (runde 2) | Lave bord (0,17 m) på stolper rundt de fire karene spillet setter på akterdekket, ingen åpning: en går over | Under gangkartets 0,25 m og karenes prøve på 0,2 m, så `netTubs` får fire kar som før |
| B14 | Styrhusdørken (runde 2) | 0,30 m over båtdekket, terskel 0,15 og trinn utenfor døra; innvendig 1,97 m til taket | Øyet ser bakkens ripe 2,3° under vannrett (før 0,9°); silhuetten er 0,11 m høyere |
| B15 | Lastebommen (runde 2) | Toppet opp langs mastas akterkant og holdt med et bånd, slik den stues til sjøs | Lagt akterover sto den på skrå over skipperens ruter |
| B16 | Tømmestedet for teinene (runde 2) | `kit.pots.spot` på lukedekselet, x 11,05, y −0,35; stabelen som sto der, er borte, og de tre forut har ti hver | Spillet tipper teina 0,7 m innover fra ringen (`10-gear.js` `tipM`); langs styrbord er det ikke 2,2 m fritt dekk på tvers (bordet, karet, luka), så på dekket sto den tippede teina i karmen. Spillets eget sted sto oppå karet og bordet |

## 4. Gjennomgang før endring: avvikslista

Fra `om-bord.md` 4.10, den gamle byggefila og før-bildene (`tests/ombord.py kyst21`, begge formater, 11.11.2026).

| # | Avvik | Rettet |
|---|---|---|
| A1 | 249 t mot 190 (+31 %) | 190,1 t (B1) |
| A2 | Skroget var rader fra to spant med lapper i endene, kjøl og dødved som klosser | Én flate med kjølen i snittet (`Mesh`, 141 982 trekanter med alt) |
| A3 | Ingen spygatt, ingen klyss som hull, ingen koøyer i skroget | Åtte spygatt per side (åpne, med en stang), klyss, koøyer forut og akter, døra i bakkens front: ekte hull med foring |
| A4 | Bakken 1,0 m over dekket, dør 0,86 m | B3 |
| A5 | Garnet og lina gjennom huset (F20) | B5, B6 |
| A6 | Tre som sløyer i en klump (F19) | B7, B8 |
| A7 | Juksa: tre skulder ved skulder om styrbord, én mellom galgebeina (F21) | B9 |
| A8 | Rørrekkverk oppå skansekledningen rundt hekken (1,8 m til sammen) | Bare skansekledningen (0,95 m) |
| A9 | Fiskelys 1 m fra hverandre, sidelanternene på styrhustaket | Kap. 5 |
| A10 | Glatt stål uten skjøter (M12), ingen slitasje å snakke om | Plateskjøter og støt, skansestøtter, rust fra spygattene, slitt dekk der de står |
| A11 | Ingen slange i modellen (F12) | Spyleslange på kroken på husets front ved bordet, spylerør over bordet |
| A12 | Styrhustaket en plate | Brem (valg 26), buet tak, kompass, lyskaster, radarfot |
| A13 | Kranen moderne (M16) | Ikke rettet: spillets felles kran (B10) |

## 5. Lanternene (FOR-1975-12-01-5 vedlegg I, 20 m og over)

Hentet fra Lovdata 11.11.2026 (`lovdata.no/dokument/SF/forskrift/1975-12-01-5`; siden sier «Sist endret FOR-2025-06-26-1372»). Teksten i
vedlegg I kom til økta som et sammendrag av siden, ikke ordrett, så sitatene under er sammendragets ordlyd. Punktene er regnet i `check()`.

| Punkt | Kravet | Modellen |
|---|---|---|
| 2 (a)(i) | Topplanterna minst 6 m over skroget, og minst bredden når den er over 6 m (høyst 12 m) | 9,24 m over hoveddekket ved masta (bredden 7,2 m) |
| 2 (f)(i) | Topplanterna «klar av og over alle andre lys» | 0,70 m over det røde fiskelyset |
| 2 (g) | Sidelanternene høyst tre firedeler av topplanternas høyde over skroget | 2,59 m mot høyst 6,93 m |
| 2 (i)(i) | Lys over hverandre minst 2 m fra hverandre fra 20 m; det nederste minst 4 m over skroget | 2,08 m; 6,46 m |
| 2 (j) | Det nederste fiskelyset minst to ganger avstanden over sidelanternene | 4,18 m mot 4,16 m |
| 3 (b) | Sidelanternene ikke forut for topplanterna, ved eller nær siden | 6,9 m akter for den, på båtdekkets kant |
| 3 (d) | Én topplanterne skal stå forut for midtskips | 5,25 m forut for midten |

Masta er derfor 9,3 m over hoveddekket. Hekklanterna står ved rekka akter på flaggstangas fot. Ikke sett om natta i spillet ennå
(`lanterntest` er grønn: typene og avstandene).

## 6. Arbeidsflyten og plassene (lagt inn før veggene, kap. 19)

Modellens x fra rorstammen, y babord +. Alle er regnet i `check()` mot spillets egne bokser (`deckcrew.js` `kitBoxes`, 6 cm rundt hver).

| Plass | Hvor | Regnet mot |
|---|---|---|
| Arbeidsdekket | x 8,00–14,60, 6,8 m bredt innenfor skansekledningen (0,95 m høy) | – |
| Haleren (`anchors.hauler`) | styrbord ripe x 12,00, under galgens akterste bein; halerull på ripa | ripa 0,35–1,3 m over dekket |
| Halerens fot (`anchors.haulerFoot`) | 0,20 m innenfor skansekledningens innside | spillets egen plass ville stått i skansekledningen |
| Galgen | bein ved x 12,55 og 13,45, bjelken ut over ripa, blokk og ruller | den som haler, står ved x 11,8 og 12,55 |
| Blødekaret (`work.tub`) | ved skansekledningen x 10,40–11,60 | 0,14 m akter for halerens fot; den som bløgger, innenfor |
| Sløyebordet (`work.table`, hennes eget) | x 8,30–10,30 langs skansekledningen | tre med 0,7 m imellom; 1,16 m gang til luka |
| Den som iser (`work.pack`) | ved lukas styrbord karm x 10,2 | 0,49 m fra karmen |
| Luka | x 9,40–11,80, 2,2 m bred, karm 0,6 m | – |
| Stampene (`kit.stamps`) | blokken med åtte om babord for luka, x 9,53–11,67 | 0,92 m gang til luka, 0,55 m til skansekledningen |
| Tømmestedet (`kit.pots.spot`, runde 2) | på lukedekselet, x 11,05, y −0,35 | ringen og den tippede teina på dekselet (minst 0,03 m til kantene), 0,54 m fra stablene, 0,09 fra lasteplassen på luka |
| Garnbingen (runde 2) | x 0,05–1,47, y −2,24 til 2,20, 0,17 m høy | de fire karene spillet setter (`netTubs`), 0,91 m gang forut, setterullen 1,63 m akter |
| Teinestablene (`kit.pots`, `potplaces.json`) | tre på tvers forut for luka (x 13,0; y −0,75, 0,75 og 2,25), ti i hver: 30 (runde 1: 8 + 8 + 7 og 7 på luka) | fri av haleren, karet, bordet, stampene og hverandre |
| Lasteenhetene (`kit.cargo`) | fire mellom huset og luka, én på lukas akterkant | fri av bordet, stampene og stabelen på luka |
| Akterdekket | x −1,6 til 2,40 | – |
| Garnkaret (`kit.garn`) | x 0,75, y −0,55; de neste karene legger spillet ved siden av | 1,57 m dørk til den som setter, 0,99 m gang til huset |
| Setterullen (`kit.setter`) | hekkens skansekledning, y −0,55, 1,13 m over dekket | setterens magasin får plass mellom rullen og karet |
| Juksaplassene (`anchors.jigZ`) | babord x 9,0, 10,2, 11,4, 12,6; styrbord x 2,75, 3,8, 5,0, 6,2 | minst 1,05 m mellom to på samme side, klar av døra |
| Kranens fot (`kit.crane`) | bakkdekket x 15,35, y 2,0 | 5,2 m til lukas midte, 1,6 m til kaikanten |
| Leiderne (`anchors.stairs`) | til bakken om styrbord for masta; til båtdekket på husets aktervegg om babord | begge er over 1,6 m, som gangkartet ikke lenker selv |

Det som er eget valg og ikke hentet fra et bilde: akterdekket med garnkarene (B5), og at juksamaskinene om styrbord står langs
sidedekket ved huset.

## 7. Kritikksløyfen

| Runde | Sett | Rettet |
|---|---|---|
| 1 | `check()`: 129 t med første linjer | Bunnreis 14° → 8°, fyldigere slag, lavere bunn: 186 t, så 190,1 t |
| 2 | Hekken lente 52° utover: dekket var 0,86 m bredt der ripa var 2,08 | Mindre utfall og flatere bunnreis akter, brattere profil øverst |
| 3 | Rendringene: fenderlista bølget under bakkens sveip | B4 |
| 4 | Roret hang som en plate akter for hekken | Rorstammen flyttet inn under hekken, bladet følger skroget |
| 5 | Spillets gangkart: bakken ikke lenket (en pullert sto i leiderens topp), rom under båtdekket, bordplata som dekk, pullerter midt i sidedekket | Pullertene flyttet, B12, spylerøret |
| 6 | Jonas: 140 000 trekanter og en vakker båt | Finere skrog (354 spant), plateskjøter, skansestøtter, plankene i styrhuset og på båtdekket, kappeventiler, lastevinsj, mastetrinn, skipsklokke, brannbøtter, kompass, tregrating, lister, vantskruer |
| 7 | `potshot`: tre teinestabler sto ikke på fritt gulv. Lastevinsjen fra runde 6 sto ved mastefoten midt i dem, vantene gikk gjennom den ytterste, og lastebommen ligger over midten | Vinsjen flyttet opp på bakken bak mastebeina, vantfestene forover til masta, lastebommens feste løftet til 2,15 m over dekket (en bom lavere enn 1,85 m tar gulvet under seg ut av gangkartet), skansestøttene ved stabelen om babord tatt bort |

`qa/flatnorm.py`: tre små flater (0,04 m² hver, 21–22° skjevt) på ripestripa og under vann; ingen på hus og styrhus (`shade(shell, 5)`
etter kuttet).

## 8. Karakteren: 70/100, ikke ferdig

Satt 11.11.2026 som en egen evaluering av en uavhengig underagent som bare fikk rendringene (14 bilder), de seks før- og etter-arkene,
tretten etter-bilder fra spillet, `check()`-utskriften, funnene i 4.10 og Jonas' skala (Jonas 10.11.2026). Målet var 75. Anslaget før
var 48 på den gamle skalaen med åtte punkter, så tallene kan ikke trekkes fra hverandre.

| Punkt | Vekt | Poeng | Begrunnelse (sensorens, forkortet) |
|---|---|---|---|
| Skrogutforming | 20 | 16 | Sammenhengende skrog med jevnt spring, rundgatt, kjøl med hæl, ror, propell, slingrekjøl, plateskjøter og dypgangsmerker; målene stemmer. Formen er troverdig, men ikke bekreftet mot tegning eller bilde. Baugen er nokså butt og flat i platene |
| Detaljer | 20 | 14 | Koøyer, spygatt, pullerter, lufterør, ankerspill, klokke, leidere, brannbøtter og lukekiler synes. Dekket er en flekkete grå flate uten sveis; lastevinsjen er en sylinder med en rød kloss; døra i bakkens front er et svart hull; rust synes knapt |
| Lanterner | 5 | 3 | Høydene og avstandene er regnet mot reglene. I nattbildene fra spillet ved kai synes ingen lanterner, og nattrendringen er for mørk til å vise mer enn tre lys |
| Styrhus | 10 | 7 | Teakstyrhus på hvitt dekkshus med båtdekk, rekke og utstyr på taket ser riktig ut for typen. Fra roret er stolpene tjukke, og bakken, masta og bommen fyller midtfeltet |
| Arbeidsflyt | 25 | 15 | Folk ved haleren i garn- og linetrekket, juksa på begge sider, tre på rekke ved bordet, kranen mot kaia med en mann ved den. Åpent: klump ved galgen i teinetrekket, ingen på dekk ved setting av teiner, ryddingen på akterdekket. Holdt på 60 % fordi F19 ikke kan utelukkes i teinetrekket |
| Utforming av dekk | 20 | 15 | Logisk rekke om styrbord (galge og haler, kar, bord, luke) med tregrating og sidedekk på 1,04 m; garnkar og setterull akter, stamper om babord. Akterdekket er nakent i modellen; fire garnkar er lite mot 240 garn |
| **Sum** | 100 | **70** | |

## 9. Det sensoren så som galt, og hva som er vårt

| Det sensoren så | Hva det er |
|---|---|
| Tre–fire i en klump ved galgen i teinetrekket | Felles kode (`deckcrew.js`: de som sorterer, får plassene `pick` og `pot` ved haleren). Klippesjekken i opptaket var tom, men bildet er for lite til å avgjøre. Modellens del: plassen der teina tømmes (`kit.pots.spot`) er ikke satt, så spillet legger den ved haleren. **Runde 2:** et eget sted for tømmingen akter for karet |
| Ingen på dekk og ingen stabler ved setting av teiner | Felles (F4 for teiner, OB3 «står igjen»). Stablene tegnes når teinene er om bord; opptaket setter dem ut først |
| Lanternene synes ikke i nattbildene | Ved kai er lanternene slukket i spillet (`lanterns`: ingen i havn). Ikke sett under seilas om natta: **runde 2** tar et nattbilde til sjøs |
| Dekket flekkete grått uten sveis | Modellen. **Runde 2:** sveisesømmer i dekksplatene, sklisikre felt, slitasje der de går |
| Utsikten fra roret stengt av bakken, masta og bommen; tjukke stolper | Modellen: bakken er hevet til 1,97 m, og øyet ser 0,9° over rekka forut. **Runde 2:** smalere stolper, bommen lagt til side eller lavere, og vurder høyere styrhusdørk |
| Ryddingen på akterdekket, «ingen slange» | Felles (F12, OB14, steg 92). Slangen finnes på husets front ved bordet, men synes ikke i bildene |
| Lastevinsjen grov, døra i bakken et svart hull, bordet som et stativ | Modellen. **Runde 2** |
| Akterdekket nakent | Modellen: bare setterullen og pullertene. **Runde 2:** en garnbinge av bord, beslag for karene, lys |
| Den moderne røde kranen | Spillets felles kran (M16). Står i backloggen |
| Hvite flekker bak båten | Felles (`24-cinema.js`) |

## 10. Testene

- `python3.11 tools/boats/kyst21.py check`: 33 sjekker, alle grønne.
- `node tests/unit/run.mjs`: 3 306 grønne. Nye sjekker for kyst21 i `trim.test.mjs` (sett røde mot den gamle tabellen), `jig.test.mjs`
  (sett røde mot den gamle eksporten) og `teiner.test.mjs` (grønn også mot den gamle).
- `tests/ombord.py kyst21` før og etter, begge formater, alle operasjonene; redskapsreglene slått av i opptaket
  (`KYST_OMBORD_NORULE=1`), fordi alle feltene i Senja-pakka ligger innenfor grunnlinjen. Klippesjekken var tom i alle klippene.
- Testene i nettleseren står i commit-meldingen og i meldingen til Jonas.

## 11. Spørsmål og det som ville gjort resultatet bedre

- Et bilde av en stålbåt på 18–25 m fra 60- eller 70-tallet med bakk og rundgatt, sett ovenfra eller aktenfra (akterdekket er eget valg).
- Skal styrhuset løftes en halv etasje, slik at skipperen ser over bakken? Det endrer silhuetten.

## 12. Runde 2 (12.11.2026)

Steg 91, Jonas' økt, grenen `claude/ob13-kyst21-runde2`. Startmeldingen: `docs/planer/start/91.md`. Målet: fra 70 til minst 75 på Jonas'
skala, med det sensoren pekte på i kap. 9, i den rekkefølgen startmeldingen gir.

### 12.1 Det som er gjort

| # | Hva | Gjort | Regnet eller sett |
|---|---|---|---|
| 1 | Teinetrekket | Eget tømmested på luka (B16, `kit.pots.spot`, også i `potplaces.json`), tre stabler på ti | `check()`: ringen og den tippede teina på lukedekselet, fri av stablene og lasteplassen. I spillet står de tre som sorterer, på rad ved x 10,4–11,6, y −2,1 til −2,5, minst 0,72 m fra hverandre (før og etter), ved karmen innenfor dem. Første forsøk (akter for karet) ble forkastet etter kontrollen: den tippede teina sto i karmen. Spillets krabbekar (`tankAt`) står om babord |
| 2 | Utsikten fra roret | Bommen toppet opp (B15), stolpene 5,9 cm mellom frontrutene og 8,4 cm mot hjørnene med karmene (før 11 og 13), dørken 0,30 m høyere (B14) | `check()`: bommen ligger bak masta sett fra øyet (0,00 m ved siden av), baugens ripe 2,3° under vannrett. `helm`-bildet før og etter |
| 3 | Dekket | Sveisesømmer i platene (skjøter på tvers hver 1,8 m, to langsgående strøk på hver side), sklisikre felt med riflet mønster der de står (ved setteren, på begge sider av luka, utenfor husets dører) | Ingenting over 0,004 m |
| 4 | Akterdekket | Garnbingen (B13), seks øyebolter for karenes surringer, to klamper på skansekledningen, arbeidslys under båtdekkets akterkant (bare lampa: spillet retter alle `work`-lys mot bordet, så den er ikke et anker) | `check()`; `netTubs` gir fire kar som før (lest i spillet) |
| 5 | Lanternene om natta | Nattbilder fra spillet til sjøs (seilas: topplanterne, sidelanternene, hekklanterna; fiske: rødt over hvitt), egne nattrendringer `K6n` og `K6a` med hele masta i bildet, flomlysene tent og svakt måneskinn (`shots.py`: valgfrie `NIGHT_FLOODS` og `NIGHT_SUN` i skriptet) | Den felles `K6` klipper mastetoppen ut (100 mm linse), derfor de egne |
| 6 | Grove deler | Lastevinsjen (trommel med vaier, flenser, bremsetrommel med bånd og spak, clutchspak, varphoder, motorhus med slanger), lys skott bak bakkdøra (ingen innredning), sløyebordet som trau (lepper, skjørt, tre skjærebrett, avstivning, gitterhylle, avløp, dyser på spylerøret; ingen kniver, de er kjøpbart redskap) | Rendringene `c_fore`, `c_break`, `c_table` |

Nærmodellen er 147 722 trekanter (før 141 982). Døra til styrhuset er 2,05 m over terskelen. `qa/flatnorm.py`: de samme tre små flatene som i runde 1, ingen i styrhuset.

### 12.2 Det som ikke er modellens

- **Folkene i teinetrekket:** `deckcrew.js` setter dem som sorterer, på rad ved haleren med ansiktet mot ripa (`places().pot` og `beside`),
  uansett hvor teina tømmes. Teina svinges rett fra blokka til tømmestedet i skulderhøyde (`10-gear.js` `drawPots`, u 0,55–0,62), så
  den går forbi dem som står imellom. Begge filene var bare til lesing i denne økta; i backloggen.
- Kranen (M16), ryddingen (F12), ingen ved teinene under setting (F4) og de hvite flekkene bak båten står som før.

### 12.3 Rundene med sensoren

| Sensor | Sum | Skrog | Detaljer | Lanterner | Styrhus | Arbeidsflyt | Dekk | Rettet etter |
|---|---|---|---|---|---|---|---|---|
| 1 (fersk underagent, bare bildene, `check()` og skalaen) | **70** | 15 | 13 | 4 | 7 | 16 | 15 | Koøyene akter 0,6 m over vannet (før 0,3), slitasje og rust i dekket og fra lenseportene, topplanterna skjermet akterover (225°; den var rundtlysende), kompassets kuler svarte (de ble lest som sidelys), frontvinduene 0,20 m forover (før 0,10), garnbingen med et forbord på 0,55 m (flyttet til x 1,70: ved 1,47 stengte gangkartet cellene der spillet prøver karene, og `netTubs` ga ett kar, sett i spillet), navnet på bremmen (`anchors.nameHouse`: med den skrå fronten fant spillets søk ikke båndet over vinduene) |
| 2 (ny fersk underagent, samme bilder med de nye rendringene) | **76** | 16 | 15 | 4 | 8 | 17 | 16 | – |

Sensor 2 fikk i tillegg vite at setting akter og trekk forut med sidedekket imellom er typens valg (B5) og ikke noe modellen kan endre i denne runden; sensor 1 trakk for det. Tallene er derfor ikke helt sammenlignbare. Det sensor 2 trakk for: mannskapet arbeider ikke synlig i teinetrekket og teina henger tippet uten at noen tar i den (spillets felles kode), vinsjen og ventilene er grove primitiver og båten ser for ny ut (modellen), teinestablene på ti står frittstående uten reol eller surring og garnbingen er lav på sidene (modellen; bingens sider er lave fordi gangkartet ellers stenger karenes plass).

**Kyst21 er ferdig etter skalaen: 76/100** (Jonas 10.11.2026: «ferdig ved 75 eller mer»). Det som står igjen, er i backloggen under OB13.


## 13. Bygd på nytt etter foto av den ekte båten (steg 308, BN10, 29.12.2026)

Jonas 28.12.2026: «reviderte versjoner av alle båtene i spillet som vi ikke har laget nye modeller av den siste tiden», med «superdetaljerte og realistiske båter basert på ekte bilder og tegninger» og «ganske frie tøyler designmessig så lenge realismen er ivaretatt». Den ene av de to båtene Jonas viste 06.10.2026 («Erkna», kap. 1), er nå funnet fotografert fra alle kanter, på vannet, på slipp og inne i styrhuset. Modellen til nå ble tegnet uten bilder (kap. 8: «ikke bekreftet mot tegning eller bilde. Baugen er nokså butt»).

### 13.1 Kildene

Bildene er sett, ikke lagret i repoet; bare mål og observasjoner står her. Navn på båter, verft og eiere brukes ikke i spillet.

| Kilde | Hva den viser |
|---|---|
| https://www.finn.no/433309210 (58 bilder) | **Hovedkilden:** en av de to båtene Jonas viste. 78 fot, 5,0 m bred, klinket stål. Hele båten fra babord og styrbord, ovenfra, baugen forfra, hekken, på slipp med ror og propell, båtdekket, styrhuset inne og ute |
| https://lokalhistoriewiki.no/wiki/Erkna_(fiskefartøy_1907) | Historien og målene til den samme båten |
| https://www.finn.no/413338280 (46 bilder; stål, 1978, 31 m) | Samme byggeår som spillets båt: hva stål fra 1978 har av rekker, lukekarmer, kraner og maste |
| https://www.finn.no/416889994 (60 bilder; stål, 1986, 46 fot) | Et slitt ståldekk på nært hold: maling i lag, rust ved beslag, krana på sokkel, haleren, slanger og blokker |

### 13.2 Lista: den ekte båten mot modellen (skrevet før skriptet)

| # | På den ekte båten | Modellen til nå | Tiltak |
|---|---|---|---|
| 1 | **Ett langt, jevnt sveip i ripa:** lavest midt på, høyt opp til en nesten loddrett baug, litt opp akter. Skrogfargen går helt til ripa hele veien | Et høyt hvitt fordekk (bakk) satt oppå skroget forut | Skroget til ripa i ett sveip; fordekket ligger åpent bak skansen |
| 2 | Skarp baug med rett stevn og lett utfall | Butt og bred | Nye linjer, fint innløp |
| 3 | **Lang, elegant hekk** som løfter seg fra roret til en smal kant, rund ovenfra | Kort, butt rundgatt | Hekken som en skje, 2 m overheng |
| 4 | Klinket stål: platene ligger over hverandre i lange bord, med naglerader, skjøter, dobbeltplater og bulker | Glatt med noen streker | Bordganger med kant, naglerader og påsveiste plater |
| 5 | Hvit stripe under ripa, ripa selv i fargen, **hvit stjerne i baugen og en hvit strek på hver side av navnet** | Hvit stripe | Stripen, stjernen og strekene; der navnet står på fotoet, står merket |
| 6 | Oksidrød bunn, slitt i vannlinja, med en smal grå kant over, sinkanoder | Svart bunn | Rødt, grå kant, slitt |
| 7 | To stokkløse ankre som sitter i klyssene, med flikene ut | Ett anker | Klyss på begge sider, ankeret og reserven i dem |
| 8 | **Teakstyrhus med rund front** som står på konsoller ut over dekkshusets front; stående bord, lakk som er slitt, åtte trekarmede ruter, hvitt bånd over | Flat, skrå front av plank | Bygges |
| 9 | Bak styrhuset en hvit del med stående plank og to små ruter med trekarm, teakdør på siden | Mangler | Bygges |
| 10 | **Okergul skorstein** med rødt bånd øverst, ventil og rør på siden, eksosrør opp av den | Rød, hvit og svart | Okergul, båndet i skrogfargen |
| 11 | Mast med **to skråstilte bein forover** og tverrstag mellom, trinn opp, lyskaster og blokker, bom med talje, ankerlys, tverrtre på toppen | Tynn mast med bein | Bygges, tykk nedentil og smal øverst |
| 12 | Aktermast på båtdekket med tverrtre, vant og flagglinje, og en hvit davit ved siden av | Kort stolpe | Høy aktermast, daviten |
| 13 | Rund, hvit kappe over nedgangen forut, med livbøye på siden | Dør i bakkens front | Kappen; livbøyene er spillets |
| 14 | Grønnmalte dekk og hvit innside av skansen med spanter | Grå flekker | Grønt med lag på lag av maling, slitt til primer og stål der de står |
| 15 | Runde koøyer med messing- eller stålring i hvitt hus | Noen | Flere, med ring og bolter |
| 16 | Lampe i kurv under takskjegget, luftehetter (den ene okergul), livflåte i vogge, hvite kasser på båtdekket, grønt tau i kveil, rørrekke med to stag | Delvis | Bygges; flåtene er spillets |
| 17 | Inne: stort lakkert ratt med åtte eiker og messingring, treplate med lakkert kant, kompass i kardang mellom to grønne stolper, tre girspaker med rød og svarte kuler, runde messinginstrumenter, lanternetavle med skipsriss, autopilot, ekkolodd fra taket, hvite plater og teaklister | Pult og ratt | Bygges |
| 18 | Slitasje: rust i renner fra naglerader og klyss, avskalling ved vannlinja, grønske, maling i lag, slitt teak | Nesten ny | `skitt.py`, tung hånd (1978, 48 år) |

### 13.3 Der modellen går en annen vei enn den ekte, og hvorfor

- **Målene i spillet står:** 21,0 × 7,2 × 3,4 m, 190 t, bygd i 1978. Den ekte er 23,8 × 5,0 m. Skroget er derfor bredere enn på fotoene, som stålkuttere fra 70-tallet er; sveipet, baugen, hekken og overbygget er etter fotoene.
- **Bakken er borte.** Beslutningen B3 (dekket 1,97 m over hoveddekket forut) kom av at typen ble beskrevet «med bakk» uten bilde. Den ekte har åpent fordekk bak en høy skanse. Fordekket stiger med sveipet, og nedgangen forut er kappen.
- **Alle arbeidsplassene står der de sto** (kap. 6): haleren, galgen, karet, bordet, luka, stampene, teinestablene, garnkarene, setterullen, juksaplassene, flåtene. Spillets plasser, testene og `forslag.json` er de samme.
- **Krana står på en sokkel** på fordekket, i samme høyde som før, så rekkevidden til luka og kaia er den samme.
- **Sidedekk på hver side av dekkshuset** (0,9 m), der den ekte har huset helt ut i skutesida. Mannskapet går mellom arbeidsdekket og garnkarene akter, og fire juksamaskiner står der.
- **Bommen står toppet mot masta** (B15) og ikke lagt akterover som på noen av fotoene: spillet tipper teiner og løfter last over luka.
- **Navnet står på det hvite båndet over rutene og i hekken** (Jonas 11.11.2026, for alle de nye båtene), ikke i baugen og på teaken. Rombemerket på skorsteinen er utelatt: det er et rederimerke.
- **Skroget er grønt**, som på fotoet Jonas viste, og spilleren maler selv.
- **Rattet står til babord**, som på fotoene inne fra styrhuset, med radar og kart foran skipperen og girspakene midt i. Styreplassen er flyttet fra (0,8, 2,4) til (−0,62, 1,86) i spillets ramme (`STAB_AT.kyst21`).
- **Masta er kortere enn på fotoet:** 0,50 av båtens lengde mot rundt 0,60. Seilingshøyden i spillet (`VESSELS.kyst21.air`, 10,56 m) bestemmer hvilke bruer båten går under, og den er ikke endret.
- **Ingen vindusviskere:** de synes ikke på noe av fotoene, og klarsynsruta ville stått midt i sikten.
- **Blåseholderen, livbøyene, flåtene, ankrene, krana og radaren** settes av spillet på modellens plasser, og er derfor ikke tegnet i modellen.

### 13.4 Det som er bygd

Alle radene i 13.2 er bygd som tiltaket sier. Dette ble bestemt eller endret underveis:

| Rad | Det som er bygd |
|---|---|
| 1–3 | Skroget er én flate med ripa i ett sveip. Dekket følger den: 1,02 m over vannet midtskips og 1,99 m ved masta. Vannlinjene er jevnet ut til den største endringen i stigningen er 17 mm per 6 cm |
| 4 | Åtte bordganger med kant, naglerader, skjøter og dobbeltplater. Naglene og platene stopper ved lensportene |
| 5 | Stjernen, strekene, stripen og båndet over rutene er sone 2 (hvit fra verftet), så spilleren kan gi dem en egen farge. Merket står der navnet står på fotoet |
| 7 | Klyssene ligger på begge sider med ankerspillet mellom seg; spillet henger ankeret og reserven i dem |
| 8–9 | Styrhuset står på en konsoll ut over dekkshusets front, med stående teakbord under rutene, treramme rundt hver rute ute og inne, og den hvite delen med plank bak |
| 10 | Skorsteinen er okergul med båndet øverst i skrogets farge, rist, luftrør og eksosrøret opp av den |
| 11 | Masta går 8,2 m opp fra fordekket (10,2 m over vannet) med trinn, to bein, kraver, lyskastere og tverrtre. Bommen står toppet, med taljer, blokker og en hydraulisk blokk |
| 12 | Aktermast med tverrtre, vant og flagglinje, daviten på babord side av båtdekket |
| 13 | Kappen mellom masta og beina, med døra akter |
| 14 | Dekkene er grønne (sone 4) med slitasje der det gås, innsiden av skansen er hvit (sone 3) med spanter |
| 17 | Rattet med åtte eiker, kompass i kardang mellom to grønne stolper, girspak og gasspak med rød og svart kule, messingmålere, nettbrett med kartet, VHF, stol, lanternetavle på skottet, benk og bord bak |
| 18 | `skitt.py`: rust i renner fra naglerader, klyss, koøyer og lensporter, avskalling i vannlinja, sot på skorsteinen, blod og gjørme ved haleren |

**Arbeidet på dekk** går i den rekkefølgen fisken går: haleren med galgen over, bløggekaret, sløyebordet og den åpne delen av luka, alt på styrbord side. Teinestablene står på tvers foran luka, stampene om babord, garnet i bingen akter rett forut for setterullen, og kranen når luka og kaia fra sokkelen forut.

**Å gjøre den til sin egen:** skroget (med skansekledningen, kappen over ripa og båndet på skorsteinen), stripefargen, overbygget og dekkene males hver for seg. Teaken er teak uansett. Navnet står på båndet over rutene og rundt hekken, kallesignalet på siden av styrhuset.

### 13.5 Tallene

| | Før | Nå |
|---|---|---|
| Nær (`lod0`) | 152 556 trekanter, 184 008 punkter | 191 378 trekanter, 164 472 punkter |
| Middels (`lodm`) | 39 999 trekanter, 66 951 punkter | 13 757 trekanter, 12 088 punkter (bygd av skriptet) |
| Langt unna (`lod1`) | 3 269 trekanter, 4 596 punkter | 2 605 trekanter, 2 655 punkter |
| Fila | 7 467 396 byte | 6 006 024 byte |
| Vekt ved spillets vannlinje | 190,1 t | 190,6 t (krav 190 ± 5 %) |

`check()` er grønn på alle linjene: lengde 21,00, bredde 7,19, dypgang 3,38, dekkenes høyder, takhøydene, øyet ved rattet og bommen fri av sikten, lanternene, plassene mot bord, stamper og rekker, ti og ti teiner i tre stabler, åtte juksaplasser, krana, radarens arm, merket og bokstavene, og vannlinjenes jevnhet.

### 13.6 Det kontrollen underveis fant

Rettet før levering:

- **Garnbingen og pullertene akter stakk ut gjennom hekken.** Hekken er smal og rund, og hjørnene lå utenfor. Bingen er kuttet i hjørnene, og pullertene flyttet inn.
- **Kveilene på skansen hang rett ned gjennom plata** der baugen faller ut. De ligger langs plata nå.
- **Fordøra i dekkshuset lå under konsollen** til styrhuset, så karmen gikk inn i den. Døra er flyttet ut til babord, og konsollen er smalere.
- **Nagler og dobbeltplater lå tvers over lensportene.** De er flyttet eller tatt bort der.
- **Fotplatene til masta, beina, krana og pullertene var vannrette** på et dekk som skråner, så halve plata lå under. De følger dekket nå, med bolter og knær.
- **Undersiden av hekken hadde en knekk** (33 mm i ett steg); den er halvert.
- **Karmen rundt rutene lyste hvitt** mellom to trerammer sett fra rattet, også i de runde hjørnene. Den er kledd med tre.
- **Topplanterna lyste hele horisonten rundt.** En topplanterne lyser 225 grader forover (sjøveisreglene, regel 21). Den har fått en skjerm akterover.
- **Rennene ble borte under dobbeltplatene**, og under hver koøye var det tre like. De går over platene nå, og koøyene har én eller to, av ulik lengde og på ulikt sted.
- **Luka var 10 cm for smal i mellomversjonen** til at spillets dekkskart regnet hele den åpne delen som luke (`dekkplan.test.mjs` rød). Kanten følger presenningen nå.
- **VHF-en hang utenfor rekkevidde** fra rattet (1,46 m; grensen i `vessel3d.test.mjs` er 1,3). Den har byttet plass med skjermen ved siden av.
- **Navnet på båndet over rutene kom 1 cm inn under takkanten** sett 30 grader ovenfra. Feltet er senket.
- **Roret så ut som en rød planke bak hekken** når hun løftet akterenden: det var en rett plate som gikk helt opp i vannlinja. På tegningen av båten er bladet rundt akter, og toppen skrår ned fra stammen. Slik er det nå, og hele bladet ligger 34 cm under vannlinja.
- **Skyggen på dekkshusets vegger hadde harde kanter:** en mørk firkant ved hjørnene akter og en stripe langs veggen. Veggen rundt en koøye var delt i for store trekanter, så skyggen fra hjørnet ble dratt en meter bortover, og hjørnepunktene lå inne i den tynne plata på sida. Rutenettet er tettere rundt koøyene (`tight` i `hullkit.windows`), punktene tas lenger inn på flata (`inset` i `havkit.calm_shade`), og to punkter på samme sted får samme skygge (`place` i `bpyutil.even_shade`). Alle tre er valg i skriptet, så de andre båtene er uendret; de er sett over i nærbilder og har ikke feilen.
- **Livbøya på styrbord side dekket de første tegnene i kallesignalet** sett fra siden. Bøyene på båtdekket er flyttet 37 cm forover.

Feil i spillet som båten viste, rettet for alle båtene:

- **Dekket under styrhusets utbygg ble tatt for plassen ved rattet** (`deckPoints`), 2,2 m for lavt. Plassen må nå ligge i høyden modellen sier skipperen står på.
- **Tofargen løp opp over skansen akter**, tvers av skorsteinen: båndet på den er i skrogets farge, og `topsides` tok det for toppen av skutesiden. Feilen var der på den gamle modellen også. Det som rager klart over ripa både forut og akter, teller ikke lenger. De andre 19 båtene er uendret.

Klippkontrollen (`qa/clip_kyst21.py`) prøves med kasser satt feil med vilje (`prov`), og den finner alle åtte. Treffene som står igjen, er antennefoten i taket og kransokkelen i dekket (sveist ned), slepeøyet i stevnen og ett dypgangstall.

### 13.7 Gemini som andre øyne

Ett kall 29.12.2026, med før og etter for denne båten og de to forrige. **Svaret kom aldri:** kallet gikk ut på tid etter 60 sekunder. Regelen er ett betalt kall per steg, så det er ikke sendt på nytt. Økta gikk i stedet gjennom de samme spørsmålene selv, i full størrelse og mot fotoene (hva svever, hva går gjennom noe annet, hva dekker for sikten, hva ser feil ut), og fant blant annet tofargens skille, navnets overkant og roret i 13.6 slik.

### 13.8 Arbeidet om bord, før og etter

`tests/ombord.py kyst21` på den gamle og den nye modellen, liggende, samme mannskap: 22 klipp med bilder på hver, sett ved siden av hverandre. Setting av line og garn hoppes over i den vanlige kjøringen, fordi en båt på 21 m ikke får fiske torsk innenfor grunnlinja der klippene tas. Den nye modellen er kjørt en gang til med regelen av (`KYST_OMBORD_NORULE=1`), så de fire klippene er sett også.

Kontrollen i opptakene (`clipcheck`: gjennom båten, ut over ripa, av dekket, gjennom redskapet) er tom i alle, både før og etter.

| Oppgave | Sett | Merknad |
|---|---|---|
| Ved kai: kaste loss, losse, ise, hvile, holde varmen | ja | Krana når luka og kaia over skansen, og isslangen rekker til luka |
| Til feltet og hjem | ja | Skorsteinen, det runde styrhuset og den runde hekken gjør henne lett å kjenne igjen på avstand |
| Juksa for hånd og med maskin | ja | Plassene ligger på rad langs styrbord side, klar av vantet og haleren |
| Sløying | ja | Bordet står ved styrbord skanse, med karet innenfor |
| Line: sette og trekke, med linesetter | ja | Haleren står midtskips styrbord. Lina går ut over hekken, og setteren går klar av rekka |
| Garn: sette og trekke, med garnrenne | ja | Bingene står på rad foran benken akter, og mannen ved renna har plass ved siden av dem |
| Teiner: sette og trekke | ja | Teinene stables forut for luka, og krana går klar av masta |
| Spyle, koste | ja | Det er fritt å gå rundt luka og langs begge sider av dekkshuset |

### 13.9 Selvvurdering (samme skala som i kap. 8 og 12; Jonas setter karakteren)

| Punkt | Vekt | Kap. 8 | Nå | Begrunnelse |
|---|---|---|---|---|
| Skrogutforming | 20 | 16 | 18 | Spring, fallende baug og rund hekk er tatt fra bilder og tegning av samme slags båt, og vannlinjene er jevne. Trekk: bunnen mellom spantene er antatt |
| Detaljer | 20 | 14 | 18 | Det som står i lista over fotoene, er bygd eller begrunnet. Skitten følger sluk, koøyer og lensporter. Trekk: treverket er farge og striper, ikke bilde |
| Lanterner | 5 | 3 | 4 | Lovlige etter `check()`, og topplanterna er skjermet akterover nå; sett tent om natta 29.12.2026, rødt til babord, grønt til styrbord og hvitt akter |
| Styrhus | 10 | 7 | 9 | Rundt med teakpanel, ruter i trerammer, ratt på styremaskinen, kompass mellom to stolper, tre spaker, VHF innen rekkevidde og fri sikt fra rattet. Trekk: rommet er mørkt når sola står bak |
| Arbeidsflyt | 25 | 15 | 22 | Haler, bord, kar og luke på rad langs styrbord side, fritt arbeidsdekk forut og plass til binger og renne akter. Trekk: dekket akter er trangt med fire binger |
| Utforming av dekk | 20 | 15 | 18 | Dekket følger springen, luka har presenning og tremmer, og det er vei rundt hele huset. Trekk: det er trangt forut mellom kappa, krana og ankervinsjen |
| **Sum** | **100** | **70** | **89** | Kap. 12 (runde 2): 76 |
