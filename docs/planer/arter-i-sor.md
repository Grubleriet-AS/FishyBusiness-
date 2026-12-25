# Arter som gir fiske i sør og vest: makrell, taskekrabbe og flere (30.11.2026)

Jonas 30.11.2026: «Ja, sørlandet må ha noe fisk, men vi må samtidig være realistiske. Jeg tenker at vi skal innføre flere arter i spillet som feks makrell og andre arter også som gjør det mulig å fiske andre steder enn i nord.»

**Status (02.12.2026):** S1 makrell (steg 178) og S2 taskekrabbe (steg 179) er bygd og sluppet 01.12.2026. Valgene 1–4 er besvart (A, A, A, A). S3 er ferdig (steg 189, 02.12.2026), og makrellen betales nå kystflåtens krokpris. S6 sjøkreps i teiner er bygd (steg 190, 02.12.2026; Jonas: «Valg når teina settes»). S4 hummer er bygd (steg 191, 03.12.2026), med fredningsområdene for hummer i reglene.

## Hvorfor

Målt 30.11.2026 (AR4, `docs/systemer/fiskerimodellen.md`): håndjuksa ved mottakshavnene gir 38 kg i timen i Rogaland og på Sørlandet mot 59–92 i resten av landet (Risør 16, Lindesnes 29, Kristiansand 31). Det følger sluttsedlene: hvitfisken er liten der. Det småbåtene i sør faktisk lever av, er ikke i spillet.

Sluttsedlene som alt ligger i spillet (`src/data/fiske.json`, kystflåten under 28 m, tonn i året, 2024–2025):

| Område | Makrell | Taskekrabbe | Sei | Torsk |
|---|---|---|---|---|
| Rogaland (08) | 4 605 (553 på snøre; 2 631 på båter under 11 m) | 772 (735 i teiner, nesten alt under 11 m) | 1 171 | 392 |
| Vestlandet (28) | 4 615 (201 på snøre) | 34 | 860 | 259 |
| Skagerrak (09) | 82 (50 på snøre) | 78 | 90 | 87 |

Makrellen landes mai–oktober med toppen i august–september. Taskekrabben landes hele året i Rogaland. Landingsstatistikken for hele landet (Fiskeridirektoratets statistikkbank, lest 30.11.2026): dorg, harp og snik tok 813–1 677 tonn makrell i året 2023–2025; taskekrabbe 3 781–3 989 tonn, mest i Trøndelag (1 506–1 952), Nordland (782–1 017) og Rogaland (627–644).

## Det som finnes i dag

- **Makrell og sild** står i `SPECIES` (`core/02-species-gear.js`) som `npc:true`: bare havflåten fisker dem (`core/05d-hav.js`), og de er med i `fiske.json`. De har dyp (`dep`), høyde i sjøen (`VERT`) og priser mangler.
- **Taskekrabbe** var med fra redskapsrunden 30.09.2026 og ble byttet med kongekrabbe 04.10.2026 (`docs/spesifikasjon.md`). `krabbe` i `SPECIES` er kongekrabbe; `krabbe` i `fiske.json` er taskekrabbe, `kongekrabbe` er egen nøkkel.
- **Teiner** (`POTS` i `core/10-gear.js`, `soakPot`, § 18-røkting, rømmingshull for snøkrabbe) og teineplassene på båtene finnes.
- **Juksa** har valg av oppsett (`S.target`, `jigChoose`, `jigSets`): markkroker, høyt i sjøen, kveitepilk.
- **Kvoter og grupper** (`core/03d-quota.js`, `licQ`, `landConf`) og mottakenes arter per havn (`pt.mk.sp`, `src/data/mottak.json`).
- **Hummer, leppefisk, sjøkreps, breiflabb og brisling** står i `src/data/fiske-arter.json` (S3, 02.12.2026). Fila er i siden fra S6 (steg 190) for sjøkrepsen, men utenfor innsatsen i `fkBuild`. Reker er ikke hentet (bare trål, som spilleren ikke har).

## Reglene (lest 30.11.2026 fra sidene selv)

**Makrell 2026** (J-191-2026, forskrift 2025-12-19-2821; deltakerforskriften 2025-12-19-2811; høstingsforskriften §§ 47–48):
- Åpen gruppe: merkeregistrert fartøy under 13 m, eier og høvedsmann i fiskermanntallet, garn eller snøre (eller not), eier selv om bord. **Inntil 10 tonn per fartøy**, innenfor en avsetning på 650 tonn.
- Lukket gruppe, garn og snøre: garantert fartøykvote 15,5 tonn (under 10 m) og 27,2 tonn (10–14,99 m). Maksimalkvote ut over det: ikke funnet.
- Ingen datofestet sesong; fisket kan stoppes når kvotene er tatt (§ 27). Ingen stoppmelding for åpen gruppe funnet for 2026.
- Minstemål 30 cm, men ikke for makrell tatt med garn og krok.

**Taskekrabbe** (høstingsforskriften §§ 18, 27, 29, 46, 47, 66; hi.no):
- Ingen kvote, ingen deltakerbegrensning, ingen fredningstid, ikke noe tak på teiner for yrkesfiskere.
- Minstemål 13 cm skallbredde; 11 cm fra Rogaland til svenskegrensa.
- Fluktåpninger 80 mm (70 mm for yrkesfiskere fra svenskegrensa til og med Rogaland; yrkesfiskere i Trøndelag og Nordland unntatt), rømmingshull med bomullstråd, røkting minst hver sjuende dag, vak merket med registreringsmerket. Fartøy over 21,5 m ikke med krabbeteiner innenfor 4 nm.
- HI: hard bunn og tareskog, 30–50 m om vinteren, opp i fjæra sommer og høst; hovedfisket august–oktober, de fleste fartøyene under 11 m.

**Hummer** (lest 02.12.2026 på Lovdata: forskrift om høsting av hummer, FOR-2021-12-23-3890, sist endret med J-140-2026 / FOR-2026-09-08-1745):
- § 1–2: forbudt å høste hummer uten å være påmeldt til Fiskeridirektoratet; påmeldingen gjelder én sesong og gir et deltakernummer.
- § 3: hver teine skal ha et vak merket med deltakernummeret og fartøyets registreringsmerke.
- § 4: hummer kan bare høstes med teiner, med minst én sirkelformet fluktåpning på hver side, «minst 60 mm», helt nede ved bunnen. (Krabbeteinene har 80 mm, 70 mm for yrkesfiskere fra svenskegrensa til og med Rogaland, «slik at hummeren lett kan ta seg ut», høstingsforskriften § 29.)
- § 5: rømmingshull etter vedlegget til høstingsforskriften. § 6: inntil 100 teiner for manntallsførte fiskere med merkeregistrert fartøy (10 for andre, 5 innenfor grunnlinjen fra Telemark til svenskegrensa). § 7: røktes minst en gang per uke.
- § 8: teiner til høsting av hummer bare fra 1. oktober kl. 08.00 til og med 30. november fra svenskegrensa til og med Vestland, og til og med 31. desember i resten av landet.
- § 9–10: ryggskjoldet måles fra bakre del av øyehulen til bakkanten av ryggskjoldet; forbudt med ryggskjold under 90 mm, og fra svenskegrensa til og med Agder med 115 mm eller mer.
- § 11–12: rognhummer er fredet; hummer tatt i strid med forskriften slippes straks ut. § 13: ikke oppbevare hummer i sjøen fra 1. januar til 1. oktober.
- HI: hummeren lever på hard bunn, 5–40 m.

**Fredningsområdene for hummer** (forskrift om fredningsområder for hummer, FOR-2006-07-06-883, med J-132-2026, lest 02.12.2026 på fiskeridir.no; Fiskeridirektoratets kartlag «Hummer - fredningsområder», Yggdrasil/Fiskerireguleringer lag 9, 78 områder, hentet 03.12.2026, med lenke til J-154-2025; de to områdene J-132-2026 la til, Tvedestrandsfjorden og Askerøya, er med): § 1 og § 3 forbyr alle redskaper unntatt håndsnøre, fiskestang, juksa, dorg og snurpenot (66 områder); § 2 forbyr teiner og ruser langs sjølinja ned til 50 m (9); § 4 forbyr hummerteiner ned til 50 m, og all hummer settes tilbake (3). Laget «Hummer - maksimalmål område» (lag 10) er ikke tatt inn: spillet trekker linja for maksmålet selv (øst for 6,45° Ø sør for 58,5° N, og øst for 8° Ø).

**Leppefisk** (J-246-2025): sesong 13. juli (sør for 62° N) eller 27. juli til 20. oktober; lukket gruppe 50 000 stykk, åpen gruppe 10 000 stykk for fartøy under 11 m med leveringsavtale; 100 teiner til og med Agder, 400 fra Rogaland og nordover; røkting daglig; minstemål per art. Den selges levende til oppdrett som rensefisk.

**Sjøkreps** (lest 02.12.2026 fra Lovdata, FOR-2021-12-23-3910, høstingsforskriften; hi.no «Sjøkreps», oppdatert 01.12.2025; fiskeridir.no J-140-2026 om hummer):
- Ingen kvote og ingen deltakerbegrensning for sjøkreps langs kysten (HI: «Det norske sjøkrepsfisket reguleres av konsesjons- og utøvelsesforskriftene. Det fastsettes ingen kvoter. Minstemål er 13 cm.»; sjøkreps står ikke i deltakerforskriften for 2026, FOR-2025-12-19-2811). EU har kvote i den norske sonen i Nordsjøen, ikke for spilleren.
- Minstemål 13 cm (§ 47 nr. 22), målt «fra spissen av pannehornet til bakre kant av midterste svømmelapp» (§ 46). Sør for 62° N kan inntil 15 % av sjøkrepsen i en fangst være under minstemålet, i antall (§ 49).
- Teiner satt ut til fangst av sjøkreps skal ha rømmingshull etter vedlegg 3 (§ 29 tredje ledd). Vedlegg 3c (yrkesfiske, lest 02.12.2026): «Alle teiner som benyttes til fangst av sjøkreps skal ha rømmingshull som holdes lukket av bomullstråd», ubehandlet og høyst 4 mm, så stort at en sylinder på minst 10 cm går gjennom når tråden ryker. Fluktåpningene i § 29 første ledd gjelder teiner «satt ut til fangst av krabbe».
- Røkting minst hver sjuende dag (§ 18 første ledd; ikke noe eget krav for sjøkreps).
- Ingen grense for antall teiner for sjøkreps funnet (§ 28 har grensene for kongekrabbe, snøkrabbe og reker; hummerforskriftens 100 teiner gjelder hummer). Ingen fredningstid funnet.
- § 27 (fartøy over 21,5 m innenfor 4 nm) gjelder «kongekrabbe eller annen krabbe», ikke sjøkreps. Trål etter sjøkreps er forbudt innenfor 4 nm utenom Skagerrak (§ 16); spilleren har ikke trål.
- HI: «Arten lever på 20–800 meters dyp», på «bløtbunn av sandblandet mudder eller leire hvor den graver huler 20–30 cm ned i sedimentet»; gjemmer seg på dagtid, nattaktiv på grunt vann; fangstene er mest hanner. Bestandene ved Norskerenna og i Skagerrak–Kattegat; utbredelse til Troms.
- Ikke funnet: noen regel om teineutforming for sjøkreps ut over rømmingshullet, og en minstepris. Fiskeridirektoratets egen side om sjøkreps (fritidsfiske) gir 404.

**Breiflabb** (lest 03.12.2026 på Lovdata: høstingsforskriften, FOR-2021-12-23-3910, sist endret med FOR-2026-10-02-1999; hi.no «Breiflabb», oppdatert 14.08.2025):
- § 19: «Det er forbudt å bruke garn dersom maskestørrelsen er mindre enn fastsatt nedenfor: … b. Fiske etter breiflabb 360 mm» (torsk nord for 62° N 156 mm, kveite 470 mm, bunnsatte garn sør for 62° N 126 mm). Maskestørrelsen er to ganger stolpelengden.
- § 18: «Garn og liner som brukes til fiske etter breiflabb og kveite skal røktes minst hver fjerde dag» (garn for torsk, hyse og sei daglig; blåkveite, hvitlange og brosme minst hver andre dag; ellers minst hver sjuende dag).
- § 22: nord for 62° N høyst 150 garn til sammen ved fiske etter breiflabb og kveite (4 125 m); ved direktefiske etter breiflabb (over 50 % breiflabb i hver fangst og ved landing) inntil 500 garn (13 750 m), også sør for 62° N; utenfor 12 nm sør for 62° N inntil 800 garn (22 000 m).
- § 39: «Det er forbudt å fiske breiflabb med garn nord for 62° N i tidsrommet fra og med 20. desember til og med 20. mai.» § 44: ved fiske med garn er inntil 5 % breiflabb i vekt tillatt uten hinder av § 39.
- § 47 nr. 2: minstemål 60 cm ved fiske med garn, målt fra snutespissen til enden av halefinnen (§ 46). § 49: inntil 5 % breiflabb under minstemål i antall i garnfangsten.
- § 15: forbudt å fiske breiflabb med trål og snurrevad (bifangst §§ 41–43); § 25: garn for breiflabb rapporteres med meter garn i hver lenke; § 51: død breiflabb skal i land.
- Ingen kvote og ingen deltakerregulering for breiflabb funnet: ingen J-melding om breiflabb blant Fiskeridirektoratets gjeldende og utgåtte J-meldinger for bunnfisk (lest side 1–5 av de gjeldende, 03.12.2026), Lovdatas søk svarer ikke på automatiske kall, og fiskeridir.no-søket krever JavaScript. HI gir kvoteråd nord for Stad for 2026 (2 402 t), men det er et råd, ikke en kvote i spillet. Nærings- og fiskeridepartementet fulgte i mai 2025 opp høringen om kveite og breiflabb (regjeringen.no, «Følger opp høring om reguleringer i fisket etter kveite og breiflabb», lest i et søkeresultat 03.12.2026): fredningstidene for breiflabb og kveite harmoniseres mellom 62 og 64° N, garnfiske etter breiflabb i kveitas gytetid sør for 62° N vurderes i arbeidet med turistfisket, og for garnfisket nord for 62° N «iverksettes ikke tiltak nå». Fiskeridirektoratet tar breiflabb med som prioritert bestand i 2026 (økosystembasert forvaltning, reguleringsmøtet juni 2025). Spillet har ingen kvote eller deltakerregel for breiflabb.
- HI: «typisk botnfisk», «i strandsona og vidare nedover i djupe fjordar»; ligger i ro på bunnen og lokker byttet med den fremste finnestrålen; gyter på kontinentalskråningen, men også i norske fjorder og på dypere deler av sokkelen; kan bli 2 m og over 25 år. «Det norske fisket blir for det meste drive frå sjarkar med stormaska garn nær kysten både nord og sør for Stad.»

Ikke lest: salgslagenes egne regler og priser for makrell og skalldyr (sildelaget.no, fiskehav.no og vestnorskfiskesalslag.no er sperret i nettverket). HI oppgir ikke fangstdyp eller kystsesong for makrell.

## Fasene

Hver fase er én økt, med «Ferdig når» skrevet i startmeldingen før bygging.

| Fase | Hva | Filer | Måles og testes |
|---|---|---|---|
| **S1 Makrell på snøre** | Makrellen blir en art spilleren fisker: sesongen og stedene fra sedlene (mai–oktober, Rogaland og Vestlandet mest, Skagerrak og nordover til Trøndelag mindre), et makrelloppsett på juksa (harp/dorg) valgt der kveitepilken velges, pris og mottak, åpen gruppes 10 tonn og lukket gruppes fartøykvote. Fiskeguiden får arten og siden. | `core/02-species-gear.js`, `core/03f-fiske.js` (stedets nivå fra `fiske.json`), `core/03d-quota.js`, `core/10b-gearcare.js`, `ui/06f-fishguide.js`, `src/data/mottak.json` (hvilke mottak tar makrell) | Kilo per landing på snøre under 11 m per område mot sedlene; håndjuksa ved de 15 havnene i Rogaland og på Sørlandet i juli–september før og etter; `simday`-lik dag ved Egersund; enhetstest for kvoten |
| **S2 Taskekrabbe i teiner** | Taskekrabben tilbake som egen art ved siden av kongekrabben: der sedlene har den (Trøndelag, Nordland, Rogaland mest), hele året, i de samme krabbeteinene med 80/70 mm fluktåpning, minstemål 13/11 cm, ingen kvote. Mottakene som tar krabbe. | `core/02-species-gear.js` (ny art), `core/10-gear.js` (`POTS`, `SELQ.teine`), `core/03e-rules.js`, mottaksdataene | Kilo per teine og døgn mot sedlene der de har landinger per fartøy; en teinebåt i Rogaland en uke; reglene i `rulestest` |
| **S3 Dataene for resten** | `tools/npc/fiske.py` og `tools/mottak/mottak.py` henter hummer, leppefisk, sjøkreps, breiflabb og brisling fra sedlene, så vi ser hva som er stort nok og hvor. Ingen spillendring. | `tools/npc/fiske.py`, `src/data/fiske.json` | Tabellen per område og redskap; `tests/unit/fiske.test.mjs` |
| **S4 Hummer** (om S3 viser at den bærer) | Høstfisket 1. oktober–30. november med påmelding, 100 teiner, minste- og maksmål, rognhummer ut igjen. Få kilo, høy pris. | som S2 | som S2 |
| **S6 Sjøkreps i teiner** (Jonas 02.12.2026) | Sjøkrepsen som art i teiner: der og når sedlene har den (`fiske-arter.json`: Møre, Skagerrak, Vestlandet, Rogaland; hele året), dypet og bunnen fra HI, egen teine eller krabbeteina etter regelverket, minstemål og fluktåpning fra Lovdata og Fiskeridirektoratet, prisen fra sedlene (198 kr/kg, 169–239 gjennom året). | som S2, og `fiske-arter.json` inn i siden eller arten inn i `fiske.json` `sp` | Kilo per teinelanding mot sedlene i 07 og 09; `tests/sormaal.py` før og etter; reglene i `rulestest` |
| **S5 Leppefisk** (om Jonas vil) | Sommerfisket i teiner, kvote i stykk, levende levering. Krever at «stykk» og levende fisk til oppdrett finnes som salg. | større: salg i stykk, levende last | egen plan |

Rekkefølgen er etter hva som gir mest til flest i sør: makrellen (mest fisk, snøre på liten båt, sommer), så krabben (hele året, teiner), så det som trenger nye data.

## Valgene

1. **Hva bygges først?**
   - **A (anbefalt): S1 makrell, så S2 taskekrabbe.** Makrellen er størst i sedlene og fiskes med det nybegynneren alt har.
   - B: S2 først. Taskekrabben gir fiske hele året, makrellen bare mai–oktober.
   - C: bare S3 først, og velg etterpå.
2. **Makrellens kvote i spillet.**
   - **A (anbefalt): som forskriften**, 10 tonn i åpen gruppe og fartøykvote i lukket. Realistisk, og samme mønster som torsken.
   - B: uten kvote til vi ser hvordan den brukes.
3. **Taskekrabbe og kongekrabbe i samme teine?**
   - **A (anbefalt): samme krabbeteine**, og stedet avgjør arten (kongekrabben er i Finnmark, taskekrabben fra Nordland og sørover; de overlapper lite). Ingen ny vare.
   - B: egen taskekrabbeteine i butikken.
4. **Skal Sørlandet i tillegg få et lite løft i hvitfisken?**
   - **A (anbefalt): nei**, nye arter er det realistiske svaret; mål på nytt etter S1 og S2.
   - B: ja, et gulv på rundt to tredeler av resten av kysten for håndjuksa nær havn. Bryter med sedlene.

## S3: de nye artene i sedlene (steg 189, 02.12.2026)

`tools/npc/fiske.py` henter dem fra de samme sluttsedlene (fangstdata 2024–2025) til `src/data/fiske-arter.json` (`python3 tools/npc/fiske.py arter`). Fila er ikke i siden: `core/03f-fiske.js` teller landingene til hver art i `fiske.json` `sp` som innsatsen på en lokasjon, så de nye artene der ville flyttet spillets fisk. Den fasen som tar en art inn i spillet, tar med fila eller flytter arten inn i `sp`. Totalene stemmer med Fiskeridirektoratets tabell F.06.002 innenfor 1 % (`tests/unit/fiske.test.mjs`).

Kystflåten under 28 m, snitt i året 2024–2025. «Landinger» er én båt ved ett mottak én dag. Prisen er fangstverdien delt på rundvekten for båter under 28 m (2025).

| Art | Tonn i året (alle båter) | Område: tonn, landinger, kg per landing | Redskap | Måneder | Pris 2025 |
|---|---|---|---|---|---|
| **Hummer** | 53 (64) | Rogaland (08) 17 t, 435, 38 kg · Skagerrak (09) 15 t, 654, 22 kg · Møre (07) 14 t, 377, 36 kg · Vestlandet (28) 5 t, 123, 43 kg | teine 98 %, båter under 11 m 98 % | oktober 44 %, november 29 %, desember 26 % (Skagerrak 56/27/16) | 344 kr/kg, 223 kr per stykk |
| **Leppefisk** | 387 (390) | Rogaland (08) 266 t, 2 987, 89 kg · Vestlandet (28) 75 t, 753, 100 kg · Møre (07) 31 t, 576, 53 kg · Skagerrak (09) 14 t, 530, 26 kg | teine 100 %, under 11 m 99 % | juli 42 %, august 35 %, september 19 %, oktober 5 % | 346 kr/kg, 18 kr per stykk; 5,4 mill. stykk i 2025 (9,9 i 2024): grønngylt 75 %, bergnebb 20 %, berggylt 5 % av stykkene |
| **Sjøkreps** | 695 (768) | Møre (07) teine 394 t, 3 623, 109 kg · Skagerrak (09) trål 130 t, 4 326, 30 kg, og teine 35 t, 1 557, 22 kg · Vestlandet (28) teine 48 t, 860, 56 kg · Rogaland (08) trål 42 t og teine 35 t, 1 032, 34 kg | teine 74 %, trål 25 % | hele året, 5–12 % i måneden | 198 kr/kg (169–239 gjennom året) |
| **Breiflabb** | 4 989 (5 957) | Møre (07) garn 1 435 t, 5 035, 285 kg · Helgeland (06) garn 999 t, 4 413, 226 kg · Røstbanken–Malangsgrunnen (05) garn 748 t, 5 624, 133 kg · Vestfjorden (00) garn 481 t, 4 386, 110 kg · Vestlandet (28) 358 t · Rogaland (08) trål 246 t og garn 167 t · Skagerrak (09) 192 t | garn 91 %, trål 6 % | juni–oktober (september 22 %, oktober 17 %) | 37 kr/kg |
| **Brisling** (kystbrisling) | 1 650 (1 661) | Skagerrak (09) 624 t, 42 landinger, 15 t · Rogaland (08) 606 t, 26, 24 t · Vestlandet (28) 384 t, 18, 21 t | not 100 %, båter på 11–15 m 58 % og 21–28 m 34 % | september–januar | 12 kr/kg (37–44 i juni–august) |
| Havbrisling | 0 (5 335) | bare båter på 28 m og over (Nordsjøen) | | | |

Måneder per område (andel av områdets kilo): **sjøkreps** Møre 8–11 % i januar–mai, 5–8 % ellers; Skagerrak 7–12 % i februar–oktober, 4–5 % i desember–januar; Vestlandet 6–12 % hele året; Rogaland 16 % i september, 4–10 % ellers. **Breiflabb** Møre juni–oktober (september 21 %), Helgeland august–oktober (september 27 %), Røstbanken–Malangsgrunnen og Vestfjorden september–oktober (25–30 %). **Hummer** oktober–desember overalt (Skagerrak 56/27/16 %, Rogaland 39/30/29, Møre 40/31/28, Vestlandet 39/25/35). **Leppefisk** juli–september (Rogaland 46/33/17 %, Møre 9/58/30 i juli–september).

**Hvem som bærer en egen fase:**
- **Sjøkreps i teiner**: størst av dem målt i landinger fra små båter (rundt 7 100 teinelandinger i året), hele året, og det fisket Skagerrak-kysten har mest av etter trålen. Møre har de største landingene. En ny fase, **S6**, om Jonas vil.
- **Hummer** (S4): lite (53 t), men 1 600 landinger i året til 344 kr/kg, nesten bare båter under 11 m, i oktober–desember. Det er høstfisket på Sørlandet og Vestlandet.
- **Leppefisk** (S5): størst i Rogaland om sommeren (2 987 landinger, 89 kg til 18 kr stykket, rundt 30 000 kr per landing), men selges levende per stykk til oppdrett. Det krever salg i stykk og levende last.
- **Breiflabb**: størst i tonn, langs hele kysten fra Møre til Lofoten, med garn i juni–oktober. Bygd i steg 192 med et eget breiflabbgarn (se «Breiflabb i garna» under).
- **Brisling**: nei. Bare not, med 15–24 tonn per landing fra båter på 11–28 m.

## Sørlandet målt på nytt (steg 189, 02.12.2026)

Målingen fra AR4 (`docs/systemer/fiskerimodellen.md`) gjort på nytt med makrellen og taskekrabben, nå i `tests/sormaal.py`, som kjøres for hånd med hele kysten i bygget. Ved hver av de 161 mottakshavnene (14 i Rogaland og på Sørlandet, ikke 15 som startmeldingen sa) er snittet av den beste firedelen av sjøpunktene innen 8 km, på 8–120 m, målt hver måned. Mål: håndjuksa (én mann), makrellharpa, og 12 krabbeteiner i et døgn. Tallene er fangsten modellen venter uten terning, flaks og vær, og kroner til spillets pris, med makrellen til kystflåtens krokpris (målt på nytt etter at prisen ble byttet, se under). Under står medianen av havnene. Årstidene er sedlenes kvartaler.

| | Vinter | Vår | Sommer | Høst | Året |
|---|---|---|---|---|---|
| Håndjuksa, kg i timen, uten makrell (AR4s mål): Sørlandet / resten | 37 / 77 | 31 / 61 | 32 / 60 | 35 / 71 | 33 / 68 |
| Håndjuksa med makrellen (vanlig juksa tar 0,15 av den) | 37 / 77 | 33 / 61 | 43 / 65 | 37 / 71 | 37 / 69 |
| Beste snøre, kr i timen (juksa eller harpa): Sørlandet / resten | 1 151 / 2 691 | 1 053 / 1 798 | **2 987** / 1 812 | 1 655 / 2 219 | 1 672 / 2 265 |
| – Rogaland (7 havner vest for 7° Ø) | 1 468 | 1 575 | 4 539 | 2 524 | 2 559 |
| – Agder (7 havner øst for 7° Ø) | 1 000 | 826 | 1 164 | 1 238 | 1 085 |
| Krabbeteiner, kr per teine og døgn: Sørlandet / resten uten Finnmark | **515** / 194 | 467 / 346 | 449 / 541 | 422 / 530 | 466 / 485 |
| – Rogaland / Agder | 624 / 413 | 570 / 301 | 528 / 304 | 605 / 249 | 595 / 323 |

Uten makrellen er Sørlandet på 0,49 av resten (33 mot 68 kg i timen). AR4 målte 0,55 (38,5 mot rundt 70) med et skript som ikke ble tatt vare på, så nivåene er ikke helt like. Retningen og forholdet er det samme.

**Svaret på valg 4:** «la stå» står. **Rogaland** er nå over medianen for resten av kysten (2 559 mot 2 265 kr i timen i året med beste snøre; Møre 2 899 og Vestlandet 3 052 ligger over, de andre regionene 1 963–2 419 under, Vest-Finnmark 3 313): makrellen gir sommeren og høsten (4 539 kr i timen om sommeren mot 1 812), og taskekrabben gir hele året, mest om vinteren, da resten av kysten nesten ikke har krabbe. **Agder** ligger fortsatt på rundt halvparten hele året. Det gjør sedlene også: Skagerrak har lite hvitfisk og lite makrell på krok (50 t i året). Det Agder-kysten faktisk fisker med små båter, er hummer om høsten (654 landinger i året) og sjøkreps (1 557 teinelandinger, pluss trål). Et løft i hvitfisken ville brutt med sedlene. Svaret er neste fase, ikke en ny runde om valg 4.

**Makrellprisen** (funnet i målingen, byttet etter Jonas' valg 2): spillet betalte havflåtens pris (`pm`, båter på 28 m og over). Sedlene for 2025 gir kystflåtens krokpris, båter under 28 m med juksa og snøre: juni 27,1, juli 23,4, august 26,2, september 30,7, oktober 38,0, november 38,2 kr/kg. Spillets pris var 14,7 / 14,4 / 37,4 / 42,1 / 48,2 / 41,4. Vektet med kystflåtens krokfangst (august–oktober) betalte spillet rundt 35 % for mye (42,7 mot 31,7 kr/kg). MK1 skrev «antatt lik»; det holdt ikke. Med havflåtens pris var Rogaland 2 763 kr i timen i året og 5 439 om sommeren; tabellen over er målt med kystprisen. Svaret på valg 4 er det samme.

## S6: sjøkreps i teiner (steg 190, 02.12.2026)

Jonas valgte at teinene settes for sjøkreps eller krabbe når de settes («Valg når teina settes»; A var samme teine som taskekrabben, C egen krepseteine i butikken). Reglene står under «Reglene» over. Bygd:

- `SPECIES.sjokreps` sist i `ALLSP`, pris per måned fra sedlene (169–239 kr/kg), minstemål 13 cm (35 g, regnet fra lengde–vekt for SV-Irland).
- `krepsAv` (`core/03f-fiske.js`) leser `fiske-arter.json`, som nå er i siden, men utenfor innsatsen i `fkBuild` (enhetstesten bygger tabellene med og uten fila). Hovedområde og måned som `taskeAv`, de lokasjonene sedlene har sjøkreps i får alt, naboene halvparten, resten 0,15; ikke grunnere enn rundt 20 m.
- Teinene satt «for sjøkreps» (`s.kr`): fluktåpningene stengt, sjøkreps i teina, krabbe 0,3 av det vanlige. Valget i «Sett ut» der det er sjøkreps; driftsplanen bruker det spilleren valgte sist.
- Reglene (`kr47`), juksesjekken (`cheat_sp`, migreringen «ok»), Fiskeguiden (arten og redskapssiden «Teiner for sjøkreps»), ekkoloddet (kanal 13), merket (trinn 13) og patchnotatet.

**Kilo per teinelanding** (12 teiner et døgn, det beste stedet innen 20 km, snittet av året) mot sedlenes for båter under 11 m: Møre 84–97 kg ved 24 havner (sedlene 97), Skagerrak 20–24 ved seks (23), Rogaland 29–40 ved 13 (35), Vestlandet 39–41 ved to (38). Alle innenfor en faktor 1,5.

**Målt på nytt med `tests/sormaal.py`** (kroner per teine og døgn, de beste 25 % av stedene innen 8 km; krabbeteinene på 8–120 m, teinene for sjøkreps på 20–300 m; medianen av havnene). Før S6 var det ingen sjøkreps (0 kg); krabbeteinene er de samme som i MK3.

| | Vinter | Vår | Sommer | Høst | Året |
|---|---|---|---|---|---|
| Agder: krabbeteiner / for sjøkreps | 413 / 343 | 301 / 293 | 304 / 272 | 249 / 243 | 323 / 294 |
| – sjøkreps, kg per teine og døgn | 1,1 | 1,1 | 1,0 | 0,9 | 1,0 |
| Rogaland: krabbeteiner / for sjøkreps | 624 / 508 | 570 / 415 | 528 / 371 | 605 / 426 | 595 / 426 |
| Møre: krabbeteiner / for sjøkreps | 200 / 1 107 | 623 / 1 043 | 890 / 793 | 613 / 904 | 589 / 980 |
| Trøndelag: krabbeteiner / for sjøkreps | 179 / 963 | 556 / 749 | 874 / 696 | 660 / 776 | 553 / 854 |
| Vestlandet: krabbeteiner / for sjøkreps | 578 / 531 | 530 / 485 | 517 / 383 | 568 / 423 | 558 / 438 |

**Svaret:** sjøkrepsen løfter ikke Agder. Skagerraks sjøkreps i teiner er liten i sedlene (23 kg per landing, 1 557 landinger i året), og krabbeteina gir litt mer der (323 mot 294 kr per teine og døgn). Det sjøkrepsen gir, er vinterfiske i Møre og Trøndelag, der krabben nesten er borte fra desember til mars (1 107 mot 200 kr). Det Agder-kysten har igjen i sedlene, er hummeren om høsten (S4: 654 landinger i året i Skagerrak, 344 kr/kg).

## S4: hummer i teiner (steg 191, 03.12.2026)

Jonas valgte 03.12.2026: teinene settes «for hummer» som et tredje valg i «Sett ut» (A; B var at krabbeteina tar hummer, C en egen hummerteine), påmeldingen skjer automatisk første gang i sesongen (A; B en egen knapp, C bare tekst), og fredningsområdene for hummer tas inn for alle redskap (A; B bare hummerteinene, C ikke nå). Reglene står under «Reglene» over. Bygd:

- `SPECIES.hummer` sist i `ALLSP`, levende, pris fra sedlene i oktober–desember (327–348 kr/kg), minstemål 90 mm (0,42 kg), maksmål under 115 mm (0,85 kg) fra svenskegrensa til og med Agder, rognhummer ut (en tidel).
- `hummerAv` (felles `teineAv` med sjøkrepsen) fra `fiske-arter.json`; hard bunn, ikke dypere enn rundt 60 m; sesongen `hummerOpen` (§ 8).
- Teinene satt «for hummer» (`s.hu`): 60 mm fluktåpninger, hummer i sesongen, krabben som før. Valget bare i sesongen og der det er hummer; driftsplanen og «Trekk og sett ut igjen» bruker det.
- Påmeldingen (`hummerReg`) med deltakernummer i dekksdagboka og Regler.
- Fredningsområdene (Fiskeridirektoratets lag 9, 78 områder) i `rules.json` med `regler.py --layer 9`, og i `rulesAt` for alle redskap.
- Reglene (`hu8`, `hu10`, `hf1`, `hf2`, `hf4`), juksesjekken (migreringen «ok»), Fiskeguiden (arten og siden «Teiner for hummer»), ekkoloddet (kanal 14), merket (trinn 14) og patchnotatet.

**Kilo per teinelanding** (12 teiner et døgn, det beste stedet innen 20 km, 5–60 m, snittet av oktober og november, medianen av havnene) mot sedlenes for båter under 11 m: Skagerrak 25 kg ved seks havner (22), Rogaland 31,5 ved 13 (38), Møre 36 ved 24 (36), Vestlandet 40,5 og 50 ved to (43). Alle innenfor en faktor 1,5, også hver havn for seg; enkeltmåneder går ned til 20 kg i Rogaland og opp til 59 kg i Møre.

**Målt på nytt med `tests/sormaal.py`** (kroner per teine og døgn, de beste 25 % av stedene innen 8 km, medianen av havnene; før S4 var det ingen hummer):

| | Oktober | November | Desember |
|---|---|---|---|
| Agder: for hummer / krabbeteiner (hummer, kg per teine og døgn) | 619 / 256 (1,1) | 452 / 219 (0,9) | stengt / 265 |
| Rogaland | 1 189 / 648 (1,7) | 1 018 / 548 (1,5) | stengt / 654 |
| Vestlandet | 994 / 536 (1,4) | 1 046 / 536 (1,6) | stengt / 602 |
| Møre | 1 266 / 804 (1,6) | 985 / 602 (1,6) | 903 / 402 (1,6) |
| Trøndelag | 1 215 / 859 (1,1) | 964 / 703 (1,2) | 802 / 366 (1,4) |

**Svaret:** hummeren løfter Agder om høsten, til rundt 2,4 ganger krabbeteinene i oktober og 2 ganger i november. Det er fortsatt bare to måneder; resten av året er Agder der sedlene har det.

## Breiflabb i garna (steg 192, 03.12.2026)

Jonas valgte 03.12.2026: et eget breiflabbgarn på 360 mm (A; B var breiflabben i torskegarna, som bryter § 19, C at blåkveitegarnet tok den), som står i 2–4 døgn (A; B samme kurve som torskegarna), og som ikke kan settes nord for 62° N i fredningstida (A; B bare i Regler). Reglene står under «Reglene» over. Bygd:

- `SPECIES.breiflabb` sist i `ALLSP`, en fisk i fellesbestanden (fangsten meldes til den felles verdenen), rund, pris per måned fra sedlene (35–39 kr/kg), minstemål 60 cm (2,47 kg), ingen 3D-modell.
- `breiflabbAv` (den felles `teineAv` med garnlandingene, `BREIF_AV.g` 0) fra `fiske-arter.json`: lokasjonene med breiflabb alt, naboene 0,6, resten 0,3.
- Breiflabbgarnet (`NETTY.breiflabb`, 360 mm) med egen ståtidskurve (`SOAK.brf`: best betalt etter 34–60 timer i 12 grader, 34–79 i 6 grader), nektet nord for 62° N 20.12.–20.5. (`brfClosed`); torskegarna tar litt (0,15), juksa og line nesten ikke.
- Reglene (`bf19`, `bf39`), juksesjekken (migreringen «ok»), Fiskeguiden (arten og siden «Breiflabbgarn»), ekkoloddet (kanal 15), merket (trinn 15) og patchnotatet.

**Kilo per garnlanding** (`tests/garnkal.py`: 30 breiflabbgarn i 48 timer, det beste stedet innen 20 km, juni–oktober) mot sedlenes for båter under 11 m: Møre 1,0 / 1,21 / 1,11 av sedlene (Ålesund, Averøy, Bud), Helgeland 0,96 / 1,09 / 0,98 (Rørvik, Træna, Lurøy), Vestfjorden 1,05 / 1,10 / 0,99 (Bodø, Reine, Svolvær). Én enkeltmåned over 1,5: Bud i oktober (336 mot 216 kg). Én landing er én lenke på 30 garn trukket etter to døgn; det er spillets antakelse, sedlene har verken antall garn eller ståtid.

**Målt med `tests/sormaal.py`** ved alle 161 mottakshavner (de beste 25 % av stedene innen 8 km på 20–300 m, medianen av havnene; før steg 192 var det ingen breiflabb): breiflabb i kilo og hele fangsten i kroner for 30 breiflabbgarn i 48 timer, mot kroner for 30 torskegarn (180 mm) i 24 timer.

| Region | Vinter | Vår | Sommer | Høst |
|---|---|---|---|---|
| Møre | stengt / 19 844 | 73 kg, 4 540 / 22 123 | 202 kg, 10 937 / 15 546 | 96 kg, 8 345 / 23 226 |
| Trøndelag | stengt / 21 329 | 62 kg, 3 544 / 22 527 | 194 kg, 10 051 / 12 632 | 104 kg, 8 555 / 13 147 |
| Helgeland | stengt / 25 744 | 37 kg, 4 491 / 22 102 | 141 kg, 12 939 / 15 768 | 89 kg, 12 784 / 16 190 |
| Lofoten og Vesterålen | stengt / 32 978 | 20 kg, 2 782 / 18 565 | 99 kg, 9 343 / 14 973 | 73 kg, 12 876 / 22 495 |
| Troms | stengt / 41 076 | 22 kg, 3 148 / 20 158 | 120 kg, 15 003 / 20 390 | 74 kg, 15 221 / 18 936 |
| Vestlandet | 70 kg, 4 994 / 18 341 | 72 kg, 5 718 / 17 097 | 120 kg, 7 195 / 14 227 | 85 kg, 7 378 / 20 181 |
| Rogaland og Agder | 64 kg, 4 504 / 12 283 | 69 kg, 4 702 / 11 619 | 111 kg, 5 766 / 11 591 | 50 kg, 4 732 / 13 610 |

(«Stengt»: nord for 62° N fra 20. desember til og med 20. mai, § 39; våren nord for 62° N er bare juni. Vest- og Øst-Finnmark: 106 og 3 kg om sommeren.)

**Svaret:** breiflabben gir garnbåtene noe å fiske uten kvote fra juni til oktober langs hele kysten fra Møre til Troms, og hele året i sør. Breiflabbgarnet gir rundt halvparten av torskegarnas kroner per døgn (det står to døgn), så det blir det spilleren går til når torskekvoten er tatt eller torsken står tynt om sommeren, ikke noe som slår torsken. En god del av kronene i breiflabbgarnet er kveite (`SELQ['garn:breiflabb'].kveite` 2, spillets tall).

## S5: leppefisk i teiner (steg 193, 03.12.2026; ferdig, versjon c5bb12ef271e på testadressen)

Jonas 03.12.2026: «S5 leppefisk». Fasen er merket «større: salg i stykk, levende last» (Fasene over), så planen og valgene kommer før noe bygges.

### Regelverket (lest 03.12.2026)

Fra J-246-2025, «Forskrift om regulering av fisket etter leppefisk i 2026» (fastsatt 22.12.2025, gjelder 2026; fiskeridir.no/yrkesfiske/j-meldinger/j-246-2025), og J-201-2026 for 2027 (fastsatt 11.11.2026, gjelder fra 1.1.2027; fiskeridir.no/yrkesfiske/j-meldinger/J-201-2026). Spillets klokke er i desember 2026, så sesongen spilleren møter først, er 2027-forskriftens:

- **Sesongen** (§ 4): stengt sør for 62° N til 13. juli kl. 08 og fra 20. oktober kl. 20 (2027: til 12. juli kl. 08); nord for 62° N til 27. juli kl. 08 (2027: 26. juli). Sluttdatoen er felles for hele landet.
- **Kvotene** (§§ 2–3): totalkvote 18 millioner leppefisk, 90 % til lukket gruppe og 10 % til åpen gruppe (som også dekker fritids- og ungdomsfisket); i 2026 fordelt med 4 mill. på Sørlandet (svenskegrensa til Varnes fyr på Lista), 10 mill. på Vestlandet (Lista til 62° N) og 4 mill. nord for 62° N, i 2027 uten fordeling. Lukket gruppe har fartøykvote på 50 000 stk., åpen gruppe maksimalkvote på 10 000 stk. Kvoten kan ikke overføres (§ 15). Vilkårene for gruppene står i deltakerforskriften (§ 42 for åpen gruppe); fartøy i åpen gruppe må sende inn en leveringsavtale (sak 19/2025, 2.2.2).
- **Teiner** (§ 16): høyst 100 teiner og ruser til sammen fra svenskegrensa til og med Agder, 400 fra Rogaland og nordover. Ruser er forbudt fra svenskegrensa til og med Møre og Romsdal (§ 17, med unntak for historikk som faller bort i 2028).
- **Røkting** (§ 18): teinene røktes daglig, unntatt søndager og helligdager.
- **Minstemål** (§ 8, fra snutespissen til enden av halefinnen): 11 cm for alle leppefisk unntatt grønngylt (12 cm) og berggylt (minst 22 og høyst 28 cm).
- **Fluktåpninger** (§ 19): minst 12 × 70 mm, tre i det innerste kammeret og to i hvert av de andre; **inngangen** (§ 20) skal ikke slippe gjennom en sylinder på 70 mm.
- **Høstingsforskriften** (FOR-2021-12-23-3910): § 29 fjerde ledd krever etter et sammendrag av Lovdata-siden at «teiner som fanger fisk» har rømmingshull etter vedlegg 3g; paragrafteksten og vedlegget ble ikke lest ordrett (Lovdata kutter siden før § 29 for automatiske kall, og vedleggene er PDF-er), og § 29 endres 1. juli 2027. Leppefiskens egne fluktåpninger og minstemål står i J-meldingen (§§ 8, 19, 20), ikke i § 47. Spillet modellerer ikke rømmingshullet (det er for tapte teiner).
- **Bifangst** (§ 9): ingen bifangst kan beholdes fra teiner satt for leppefisk, heller ikke krabbe. Fisk tatt i strid med reglene settes ut (§ 10).
- **Mellomlagring** (§§ 7, 12): merdene meldes til Kystvakten med posisjon, og alt skal være levert innen 23. oktober kl. 20 (lukket gruppe).
- **Seddelen** (§ 11): vekt og antall av hver art.
- **Posisjonen** (§ 13): AIS eller posisjonsrapportering hele sesongen.

Fra sak 19/2025 (Fiskeridirektoratet, reguleringsmøtet november 2025): 353 fartøy i lukket gruppe (259 på Vestlandet); 5,4 mill. fisk og 97 mill. kr i 2025 (9,9 mill. og 182 mill. i 2024); grønngylt nesten bare på Vestlandet (4,04 av 4,05 mill. i 2025), bergnebb også på Sørlandet og nord for 62° N, berggylt rundt 45 kr stykket i 2024 og de andre lavere; prisene lavest på Sørlandet. Utnyttelsen av kvoten i 2024: Vestlandet 87 %, nord for 62° N 22 %, Sørlandet 9 %.

Fra sedlene (`fiske-arter.json` `meta.art`, 2025): grønngylt 183 t og 4,06 mill. stk. (45 g stykket), bergnebb 26 t og 1,07 mill. (24 g), berggylt 72 t og 0,27 mill. (266 g), gressgylt nesten ingenting. Snittet er 346 kr/kg og 18 kr stykket, og prisen per kilo er derfor svært ulik mellom artene: rundt 370 kr/kg for grønngylt, 700 for bergnebb og 150 for berggylt, hvis berggylten går til 40 kr stykket.

HI om artene, dyp og bunn (lest i søkeresultater 03.12.2026, rapportene fra Havforskningsinstituttet om leppefisket i Skagerrak og kvoterådene på fiskeridir.no; hi.no selv ga ikke treff): grønngylt er tettest på 0–10 m, bergnebb og berggylt går ned mot 30 m, og bergnebb var tettere på 10 og 18 m enn på 5 m. Berggylten blir kjønnsmoden ved 20–22 cm og skifter kjønn når den blir stor. En rist med 12 mm spiler slipper ut undermåls bergnebb og grønngylt. Spillet setter leppefisken best rundt 8 m og borte fra rundt 40 m (`dep`, `AREAS.lep`).

### Det som finnes i dag

- `src/data/fiske-arter.json` har leppefisken per lokasjon og måned i teiner (`teineAv`-mønsteret i `core/03f-fiske.js`), og `meta.art`, `meta.stk` og `meta.krs` med stykk og pris per stykk.
- Teinene: `POTS.big` (krabbeteina, 1,45 m, 45 kg, 2 200 kr) og `POTS.sno` i `core/10-gear.js`; et valg i «Sett ut» setter dem for sjøkreps (`s.kr`) eller hummer (`s.hu`), og `hummerReg` melder båten på. En sjark har plass til 6–12 krabbeteiner (`gearMax.teine`), og de åpne båtene har ingen.
- Levende last: `live` på krabbene og hummeren; `fresh` synker i lasten (`05-vessels.js`), og en død krabbe betales ikke (`04-crew.js`, salget). Alt selges per kilo (`clsPrice`); ingenting selges per stykk i dag.
- Kvoter i stykk finnes ikke; kvotene er kilo (`03d-quota.js`).

### Det fasen bygger

1. `SPECIES.leppefisk` sist i `ALLSP` (`tail`), levende, sesong og minstemål etter § 4 og § 8, kvote i stykk (valg 4), pris per stykk (valg 2).
2. Teinene for leppefisk (valg 1) med § 16 (100/400) og § 9 (ingen bifangst) i `rulesAt` og i «Sett ut».
3. Salget per stykk på fiskemottaket (valg 2) og kvoten i stykk i dekksdagboka og Regler.
4. Kalibreringen: `tests/leppekal.py` (fra `teinekal.py`) mot sedlenes 89 kg per landing i Rogaland og 100 kg på Vestlandet i juli–september, innen en faktor 1,5, og `tests/sormaal.py` for sør og vest før og etter.
5. Det som følger en art (steg 192): Fiskeguiden, ekkoloddet (kanal 16), merket (trinn 16), juksesjekken (`cheat_sp`, migrering «ok»), patchnotatet, `guidetest.py` og rekkefølgetestene.

### Valgene (besvart 03.12.2026: A, A, A, A)

Jonas valgte «Egen leppefiskteine», «Per stykk, levende», «Én art, tre slag» og «Åpen gruppe, 10 000 stk».

1. **Teinene.** A (anbefalt): en egen leppefiskteine i utstyrsbutikken, liten og lett (spillets tall: rundt 3 kg og 450 kr), med egen plass som også de åpne båtene har (snekka, færingen), kalibrert med rundt 100 teiner per landing. Det er slik fisket drives: mange små teiner fra små båter. B: «For leppefisk» som fjerde valg i «Sett ut» på krabbeteinene, kalibrert med 12 teiner per landing; enkelt, men hver teine tar da rundt 140 fisk, og bare båter med teineplass kan fiske. C: som B, kalibrert per teine (under 1 kg teina og døgn); ærlig per teine, men 12 krabbeteiner gir et par hundrelapper om dagen.
2. **Salget og den levende lasten.** A (anbefalt): per stykk på fiskemottakene (pris per stykk fra sedlene), levende som krabbene (død fisk betales ikke), og leveringsavtalen inngås av seg selv første gang teinene settes, som hummerpåmeldingen. B: som A, men bare båter med tank eller kar med sjøvann kan ta den. C: per kilo som annen fisk (346 kr/kg), stykkene bare vist; enklest, men da betaler en berggylt 11 ganger en bergnebb, mens virkeligheten betaler under tre ganger.
3. **Artene.** A (anbefalt): én art «Leppefisk» i `ALLSP` (kvoten og redskapen skiller dem ikke), men hver fisk trekkes som grønngylt, bergnebb eller berggylt etter andelene per område i sak 19/2025, med eget minstemål (og berggyltens maksmål) og egen stykkpris; sorteringen og seddelen viser dem. B: én art med snittet (52 g, 18 kr), og minstemålene som en andel som settes ut. C: tre arter i `ALLSP`, hver med egen side i Fiskeguiden, kanal i ekkoloddet og trinn i merket.
4. **Kvotegruppen.** A (anbefalt): åpen gruppe, 10 000 stk. i året (spilleren har ikke deltakeradgang i lukket gruppe, som krever historikk); rundt 180 000 kr i sesongen. B: lukket gruppe, 50 000 stk., for alle. C: åpen gruppe nå, og en hjemmel for lukket gruppe i Kvotemarkedet senere (egen fase).

### Antatt og usikkert

- Teinas størrelse, vekt og pris, plassen om bord, og hvor mange teiner en landing er, er spillets tall; sedlene har verken antall teiner eller ståtid.
- Stykkprisen per art er regnet fra snittet og sak 19/2025 (berggylt rundt 40 kr); figuren med pris per art og region i saken er et bilde og ble ikke lest. Grønngylt og bergnebb har samme stykkpris i spillet.
- Lengdefordelingen per slag (grønngylt 14 ± 2 cm, bergnebb 13 ± 1,6, berggylt 25 ± 5) er spillets; andelen som settes ut følger av den.
- At leppefiskteina settes uten agn, var spillets forenkling til 23.12.2026; nå egnes den med krabbe eller reke («Egen teine og hvordan fisket drives» under).
- Mottakene: alle fiskemottak tar leppefisk i spillet; i virkeligheten kjøper oppdretterne og brønnbåtene den på kaia.
- Vestlandet (28) har bare to mottakshavner i spillet (Bøvågen og Kalvåg), så kalibreringen der hviler på to steder.

### Det fasen ikke gjør

- Ingen merd eller mellomlagring i sjøen (§ 7, § 12) og ingen brønnbåt.
- Ingen ruser.
- Ingen lukket gruppe å kjøpe (valg 4 C er en egen fase).

### Bygd (steg 193, 03.12.2026)

- `SPECIES.leppefisk` sist i `ALLSP` (`tail`, etter breiflabben): `shell` (bare i teiner, ingen fangst meldt til den felles verdenen), et eget bestandslag (`stk:'lstk'`, krabbenes størrelse og gjenvekst, så leppefisken, krabben og hummeren i samme rute ikke fisker hverandre ned; bestanden mister det som beholdes, det som settes ut, lever), `live`, `whole`, `nomod`, `stkSale`. Pris per kilo for grønngylt per måned fra sedlene (357–396 kr/kg i juli–oktober), og klassene er de tre slagene: bergnebb 1,88 og berggylt 0,40 ganger grønngyltens kilopris, så stykkprisen blir rundt 17, 17 og 40 kr.
- De tre slagene (`LEP`, `lepMix`, `lepDraw` i `core/02-species-gear.js`): andelene per område fra sak 19/2025 tabell 2.3, delt på andelen som holder § 8, lengden trukket per fisk (spillets fordeling) og testet mot minstemålet og berggyltens maksmål. Et parti veier stykk ganger slagets snittvekt fra sedlene (45, 24 og 266 g), så kiloprisen betaler stykkprisen og alt som summerer lasten, virker som før.
- `lepAv` (den felles `teineAv` med teinelandingene, `LEPPE_AV`, uten nabomåneder) og `AREAS.lep` (borte fra rundt 40 m); `lepOpen` (§ 4, 2026 og 2027, senere år som 2027) og `letGo` utenfor sesongen.
- Leppefiskteina (`POTS.lep`, 450 kr, 3 kg, plass til 60 fisk, uten agn, for hånd: 0,25 min å sette og 1,2 min å trekke per teine, 12 m mellom teinene, høyst 50 i en lenke). Plass: ti per meter båtlengde, eller ti per krabbeteineplass om det er mer, høyst 400, ingen på havbåtene og båter over 22 m (`lepCap`). Settes uansett rigg, på 2 m eller mer. `gearRules` nekter utenfor sesongen, når kvoten er tatt, og over 100 teiner i sjøen til og med Agder (400 ellers). Påminnelse etter 26 timer (§ 18).
- Åpen gruppe, 10 000 stk. i året (`LEP.q`, telles i `quotaState().lep` når fisken beholdes), leveringsavtalen første gang i året (`lepAgree`). Ingen bifangst beholdes (§ 9): leppefiskteina tar bare leppefisk.
- Salget: levende som krabbene (død fisk betales ikke), per stykk på sluttseddelen (stykk og pris per stykk), i alle mottak.
- Butikken (kortet «Leppefiskteiner»), Om bord (teinene, i sjøen, kvoten igjen), Sett ut, Regler (`lp3`, `lp4`), juksesjekken (`20261203220000_cheat_leppefisk.sql`, 800 kr/kg fordi bergnebben betales 744 kr/kg i september; `migsjekk`: ok), Fiskeguiden (arten med pris per stykk, siden «Leppefiskteiner»), ekkoloddet (kanal 16, `LEPSC` 3), merket (trinn 16), patchnotatet.

**Rettet etter kontrollen (03.12.2026):** to kommentarer hadde slukt kode på samme linje (mannskapets kommentar til hvert trekk, for alt redskap, og kjøpet av teiner); en båt med bare leppefiskteiner fikk ikke kjøpt blåsesett (`kitMax`); teinenes felles stand ble vektet med feil antall ved kjøp og når teinene kom tilbake (én ny leppefiskteine satte krabbeteinenes stand til 1); leppefisken delte bestandslag med krabbene og hummeren (nå `S.lstk`); en delvis fisk når lasten er full, telte som et helt stykk (nå hele fisker eller ingen); fisk fanget før 20. oktober kl. 20, men trukket etter, ble satt ut (nå beholdt); 3D tegnet leppefisken som en krabbe når den kom om bord (nå ikke tegnet).

**Kilo per teinelanding** (`tests/leppekal.py`: 100 leppefiskteiner et døgn, det beste stedet innen 20 km på 2–40 m, 15. juli, august og september, snittet, medianen av mottakshavnene) mot sedlenes for båter under 11 m:

| Område | Havner | Spillet | Sedlene | Forhold |
|---|---|---|---|---|
| Rogaland (08) | 13 | 100 kg, 1 896 stk. | 89 kg | 1,12 |
| Vestlandet (28) | 2 | 126 kg, 2 390 stk. | 100 kg | 1,26 |
| Skagerrak (09) | 6 | 27 kg, 646 stk. | 26 kg | 1,04 |
| Møre (07) | 24 | 41 kg (juli stengt nord for 62° N til 26. juli; august–september 59–65) | 53 kg | 0,77 |

Med `LPQ.q` 1 var det 2,1–3 ganger sedlene. Én landing er 100 teiner trukket etter ett døgn; det er spillets antakelse, sedlene har verken antall teiner eller ståtid.

**Målt med `tests/sormaal.py`** (regionene sør, vest og Møre, de beste 25 % av stedene innen 8 km på 2–40 m, medianen av havnene; før steg 193 ingen leppefisk): 100 leppefiskteiner et døgn, mot 12 krabbeteiner (den beste riggen) og 30 torskegarn.

| Region | Juli | August | September | Oktober | Krabbeteiner om sommeren | Torskegarn om sommeren |
|---|---|---|---|---|---|---|
| Sør (Rogaland og Agder) | 735 stk., 14 290 kr | 768 stk., 15 922 kr | 816 stk., 16 614 kr | 866 stk., 14 966 kr | 5 387 kr | 11 591 kr |
| Vest | 1 126 stk., 21 542 kr | 1 102 stk., 22 525 kr | 1 021 stk., 20 463 kr | 942 stk., 15 925 kr | 6 206 kr | 14 227 kr |
| Møre | stengt (fra 26. juli) | 596 stk., 13 121 kr | 670 stk., 14 456 kr | 586 stk., 10 579 kr | 11 500 kr | 15 546 kr |

**Svaret:** leppefisken blir sommerens beste fiske for de små båtene i sør og vest, 2–3 ganger krabbeteinene og mer enn torskegarna, men kvoten i åpen gruppe (10 000 stk.) er tatt etter 9–13 slike dager, rundt 190 000 kr i sesongen.

### Egen teine og hvordan fisket drives (23.12.2026, Jonas' økt, grenen `claude/amazing-galileo-dspgh5`)

Jonas: «Kan du legge leppefiskteiner inn i spillet? Tror de bruker modellen til krabbeteiner i dag. … Finn ut et du må om hvordan denne typen fiske fungerer slik at vi på en realistisk måte kan la spillerere fiske leppefisk.» Avsnittet går foran det som står over om teinas mål, agnet, lenkene, dypet og fangsten.

**Kildene:**

| Hva | Kilden | I spillet |
|---|---|---|
| Lenker | Vestlandet 7–23 teiner i lenka, 5–10 m mellom, 1–7 m dyp, 2–3 mann; Sørlandet enkeltteiner eller korte lenker, én mann i liten åpen båt (Halvorsen m.fl. 2017, ICES J. Mar. Sci. 74:660; Guidos m.fl. 2025, fsaf219: 820 teiner på 43 lenker; begge lest i søkeresultater, sidene var sperret). HI-rapport 2023-59: «agnede teiner på lenker», «mindre åpne fartøy på Sørlandet og færre teiner på lenke» | høyst 20 i en lenke, eller 10, med 8 m mellom |
| Dyp | HI-rapport 2020-3: 4,5 m i snitt, under 1 % av teinene dypere enn 10 m; svømmeblæra skades fra dypere vann. HI-rapport 2024-31: 0–8 m | settes på 2 m eller mer; under 10 m kommer færre levende opp (`lepUp`: 7 % mindre per meter, aldri under 30 %; fallet er spillets) |
| Agn | knust taskekrabbe og reke (HI-rapportene 2020-3 og 2024-31) | krabbe eller reke, 0,1 kg i teina (mengden er spillets); uten agn 0,6 av fangsten (spillets) |
| Røkting | hver dag unntatt søndager og helligdager (J-201-2026 § 18) | som før: påminnelse etter 26 timer |
| Antall i sjøen | § 16: 100 til og med Agder, 400 ellers | som før |
| Antall om bord | ingen kilde funnet | plassen på dekk (`lepDeck`): 12 på de åpne båtene, 30–50 på sjarkene, 100 på kyst15, 150 på kyst21; spillets tall, og taket gjelder bare kjøp |
| Teina | bildene Jonas sendte: 80 × 40 × 28 cm, 4,7 kg, 650 kr med mva (520 uten), to runde kalver på 60 mm, splittkalv til innerrommet, dør i sida, agnpose | målene, vekta, 520 kr (spillets priser er uten mva) og modellen |
| Fangst | HI-rapport 2021-54: 982 leppefisk på 240 teinetrekk og 622 på 150, rundt 4 per teine (utfiskingsforsøk, så snittet er lavt); en eldre kilde 5–10 | rundt 9 som beholdes, per teine i døgnet |

**Valget:** Jonas fikk tre valg om fangsten 23.12.2026 og svarte «Halver, rundt 9 per teine». Kalibreringen fra 03.12.2026 regnet 100 teiner per landing; med 400 lovlige fra Rogaland passer sluttsedlenes 89 kg også med langt færre fisk i hver teine. `LPQ.now` 0,5 gjelder lenker satt etter oppdateringen (`s.bait` eller `s.nb`); en lenke som sto ute fra før, har ingen av dem og fisker, veier og trekkes som før, også lenker på 50.

**Målt med `tests/leppekal.py`** (100 teiner med krabbe et døgn på 2–10 m, det beste stedet innen 20 km, 15. juli, august og september, medianen av havnene): Rogaland 926 stk. (49 kg), Vestlandet 1 257 (67 kg, to havner), Møre 451 (22 kg; juli stengt til den 26., august–september 592–708), Skagerrak 276 (12 kg).

**Målt med `tests/sormaal.py`** (100 leppefiskteiner med krabbe et døgn, de beste 25 % av stedene innen 8 km på 2–10 m, medianen av havnene), mot 12 krabbeteiner og 30 torskegarn i juli–september:

| Region | Juli | August | September | Oktober | Krabbeteiner | Torskegarn |
|---|---|---|---|---|---|---|
| Sør (14 havner) | 428 stk., 8 189 kr | 488 stk., 10 110 kr | 359 stk., 7 195 kr | 444 stk., 7 478 kr | 4 700–5 300 kr | 9 400–12 400 kr |
| Vest (8 havner) | 645 stk., 12 350 kr | 674 stk., 13 777 kr | 564 stk., 11 305 kr | 573 stk., 9 613 kr | 5 700–7 000 kr | 12 600–14 600 kr |

På det beste stedet innen 20 km i Rogaland (926 stk.) er dagen rundt 16 000 kr, og kvoten på 10 000 stk. tar rundt elleve slike dager.

**Bygd:** modellen `tools/gear/lepteine.py` → `src/data/gear-lepteine.b64`; arbeidet i 3D (`lepWork` i `view3d/10-gear.js`: tauet for hånd, teina på ripa, døra, fisken ned i karet, ny agnpose, stabelen; settingen baklengs), stablene om bord (`potSpots` og `potRail` i `vessel3d.js`, `drawLepStacks`) og levende leppefisk i karet (`drawLiveWell`). Mannskapets gangkart (`deckcrew.js`, eies av økt 121) kjenner ikke stablene, og på båter med dekk følger ikke mannskapets hender teina på ripa (heller ikke krabbeteina; `drawWorker`, samme økt). Kostnaden: en stabel er ett tegnekall og 752 trekanter per teine, så 9 000 trekanter på de åpne båtene, 34 000 på sjarken og 113 000 med fullt dekk på kyst21. I SwiftShader gikk bildetiden på kyst21 opp 3–7 % med 150 teiner (to målinger), og på sjarken var forskjellen med 45 innenfor måleusikkerheten; på telefon er den ikke målt. Testene: `tests/unit/leppefisk.test.mjs`, `tests/unit/leppestabel.test.mjs`, `tests/leppetest.py`, `tests/leppe3d.py`.

## Valgene for neste fase (besvart 02.12.2026: A, A, A)

1. **Neste fase.** A (anbefalt): S6 sjøkreps i teiner (hele året, Møre og Skagerrak mest); B: S4 hummer (oktober–desember, Rogaland, Skagerrak og Møre); C: S5 leppefisk (sommer i Rogaland, salg i stykk og levende last); D: breiflabb i garna langs hele kysten.
2. **Makrellprisen.** A (anbefalt): kystflåtens krokpris fra sedlene for 2025; B: la stå.
3. **De nye artene i egen fil.** A (anbefalt): `fiske-arter.json` utenfor siden til en fase tar dem inn; B: inn i `fiske.json` nå (420 kB, over testens grense på 400, og innsatsen i `03f-fiske.js` må holde dem ute).

## Antatt og usikkert

- **Prisene** er lest fra sluttsedlenes fangstverdi (S2 for taskekrabben, S3 for de nye artene og kystflåtens makrellpris). Salgslagenes egne prislister er fortsatt sperret i nettverket.
- **Makrellens dyp og døgn** har ikke kilde hos HI ut over «pelagisk» og «de øverste 200 meterne»; tallene blir spillets egne og merkes slik.
- **Kilo per snøredag** for makrell må regnes fra sedlene (kilo per landing, båter under 11 m), som for torsken. Sedlene slår små celler sammen til «blandet», så de minste fiskeriene er undertalt (kontrollen av AR4).
- **Makrellkvoten i lukket gruppe** krever en hjemmel i spillet; om den skal kunne kjøpes i Kvotemarkedet, er ikke vurdert.
- **Mottakene:** hvilke mottak som tar makrell og krabbe, leses fra sedlene; i sør kan det bety nye mottak eller at dagens tar flere arter.

- **Sjøkrepsens vekt ved 13 cm (35 g)** er regnet fra lengde–vekt-sammenhengen fra SV-Irland (W = 0,00020 CL^3,32 for hanner, 0,00067 CL^2,96 for hunner) og 30 mm ryggskjold ved 101 mm totallengde (irsk materiale), lest i søkeresultater 02.12.2026 og ikke i artiklene selv; størrelsene (median 60 g) er spillets. At krabbeteiner satt for sjøkreps tar 0,3 av krabben, er spillets tall.
- **Bunnen:** spillet har ikke bunntypen. Sjøkrepsens plass innen hovedområdet følger lokasjonene der sedlene har den, og dypet.

- **Hummerens vekt ved 90 og 115 mm** (0,42 og 0,85 kg) er regnet fra Bannister m.fl. (1983) slik en britisk metoderapport gjengir dem (hann W = 0,000447 CL^3,01, hunn 0,001086 CL^2,896), ikke fra artikkelen. Andelen rognhummer i fangsten (en tidel) er spillets anslag. Linjene for sesongen (grensa Vestland–Møre: nord for 62,2° N, og 62,0–62,2° N øst for 5,45° Ø) og maksmålet (øst for 6,45° Ø sør for 58,5° N, og øst for 8° Ø) er spillets.

- **Breiflabben** (steg 192): størrelsen (median 6 kg), dypet (best rundt 100 m), ståtidskurven og ferskheten i garnet, hva breiflabbgarnet tar av kveite, lange og torsk, og bifangsten i torskegarna er spillets tall. Lengde–vekt er FishBases bayesiske for arten (a 0,01585, b 2,92), lest i et søkeresultat (FishBase er sperret i nettet). Ingen J-melding om breiflabb ble funnet (Lovdatas søk og fiskeridir.no-søket svarer ikke på automatiske kall); § 22 (150 garn nord for 62° N, 500 ved direktefiske) holdes av båtenes garnplass (høyst 240), og er ikke egen kode.

## Det planen ikke gjør

- Ingen not, trål eller reketrål for spilleren.
- Ingen endring i hvitfisken i sør (valg 4).
- Ingen nye handelssteder uten at `docs/handelssteder.md` følges.
- Ikke hummer eller leppefisk før S3 har vist tallene.
