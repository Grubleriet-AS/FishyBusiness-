# Autonav 2.0: ny ruteplanlegger og ny styring fra bunnen av

Status: **F0 til F4 er ferdige. F5 (steg 145) er ferdig: trafikken og alle kallene (PR #1188), ferjene på kartet (#1224) og «Hopp» (#1225, flettet 02.01.2027 etter Jonas' ja). F6 (steg 146, bytte og slipp) pågår** (02.01.2027, PR #1245): bryteren i /admin, merket i fangsten og målingene er på plass, og andelen er 0 til Jonas har prøvd den og sier ja; se «Bytte og slipp» sist i fila. F2 (steg 142) er avsluttet med ventetiden (PR #1158, 31.12.2026): ruta vises med en gang, og en kortere hentes bak («Ventetiden» sist i fila). Den nye Autonav er bak `#autonav2` til hele planen er ferdig (Jonas' valg 13). Valgene er tatt (Jonas 23.11.2026, alle sju som anbefalt), fasene står i køen som steg 140–147, og grunnlinja for dagens Autonav står i «Grunnlinja» og «Det benken fant» under.

## Hva Jonas ba om

Jonas 23.11.2026: «Vi skal bygge «Autonav 2.0» fra scratch for å erstatte dagens autonav, som grunnstøter og kolliderer med kaier, moloer, havner, landmasse, sjømerker og bruer, i tillegg til å lage ulogiske ruter med lange omveier. Målet er null kollisjoner og grunnstøtinger, rene og naturlige ruter uten omveier, og at systemet fungerer like presist for den minste båten som for det største fartøyet. Løsningen må kjøre lett nok til at den aldri gir hakking i nettleseren på mobil, og den må være konsistent mellom sanntid og bakgrunns-/fraværssimulering.»

Arbeidsmåten han satte: diagnose og plan før kode; problemet delt i global ruteplanlegging og lokal styring/antikollisjon, parametrisert etter bredde, dybde, høyde, svingradius og bremselengde; dagens båtfysikk beholdes med mindre en konkret begrensning pekes ut; en automatisert benk som kjører gammel og ny Autonav gjennom krevende strekninger for minste og største båt; ingen slipp før 2.0 beviselig har null kollisjoner, kortere og mer naturlige ruter og akseptabel CPU-tid.

## Tallene i dag

**Hos spillerne** (`python3 tools/autonav/treff.py --days 7`, lest 23.11.2026; fangsten fra `core/16e-anvtreff.js`, bare spillere med samtykke, bare med båtmodellen i gang):

| | turer | berøringer | per 1000 turer | turer med berøring |
|---|---|---|---|---|
| Alle ruter | 10 131 | 378 | 37 | 232 (2,3 %) |
| Autonav | 2 829 | 200 | 71 | 115 (4,1 %) |
| Tegnet for hånd | 6 340 | 150 | 24 | 98 (1,5 %) |
| Retur | 510 | 9 | 18 | |
| Driftsplan | 452 | 19 | 42 | |

- Hva: land 214 (57 %), fartøy som ligger stille 77 (20 %), brudekke 47 (12 %, tre bruer), grunn 18, brygge, kai, flytebrygge og molo 21, merke 1.
- Når: ut fra kai 221 (58 %), seiling 87, «hendene» 45, inn mot kai 25. 56 % under 100 m fra rutas start eller mål.
- 17 grunnstøtinger (status `aground`), alle på ruter tegnet for hånd (`how: 'route'`); ingen på Autonavs egne ruter.
- Turene er korte: medianen for alle ruter er 0,9 nm; for Autonav 3,6 nm, 22 % over 10 nm. Alle båtene er 6–11 m (trebåt, snekke, sjark, plastsjark, skiff).

**I jakten** (`tools/autonav/jakt.py`, 13 skrogpunkter mot alt 3D tegner; `docs/planer/autonav-null-treff.md`): 558 hendelser per 1000 turer i grunnlinja 18.11.2026 (29 % av turene), 188 (11,3 %) på det som ble sluppet samme dag. Der er også de store båtene med.

**Testene:** `allpairs` er rød i Actions siden 17.11 (3 av 301 par, første bein ut fra Gamvik), `allesteder` går ut på tid hver natt (17 steder med skrogskade 19.11, sak #141 «kronisk»), `dyntest` er rød for `ringnot38`. Fem steder har ingen rute inn (backloggen «Autonav finner ikke veien inn til fem steder»).

## Diagnosen: hvorfor dagens Autonav feiler

Sju årsaker, de fire første er de som gir treffene.

1. **Det finnes ingen felles sannhet om hva som er farbart.** Planleggeren ser `obsIndex` og landmasken, veien gjennom havna og båtmodellens kontakt ser `fixIndex` og havneenhetene, og 3D tegner i tillegg fjæra (vannlinja ligger rundt 6 m utenfor kystlinja ved middelvann, `view3d/02-mesh-terrain.js:61-97`), kaimodulene, marinaene og moloer som er 16 m brede der kollisjonen har 9 eller 12 m. Kystens anlegg (`vec`-pakkene) er ikke del av sperra som holder klokka til kartet er inne (`mapSimPacks`, `core/01b-mapdata.js:117`); ruta venter høyst 4 s på dem (`obsLoad`, `core/11b-obstacles.js:530`). Planleggeren godkjenner derfor ruter gjennom ting den ikke hadde lastet eller ikke kjenner.
2. **Alt kontrolleres som en strek uten bredde.** Land hver 2.–5. m, dybde hver 20. m og skjær innen 12 m, alt langs midtlinja (`leiaLegOk`, `leiaLegFail` i `core/11-route.js:331-385`; `groundCheck` i `core/01-world.js:310-348`). Marginene er faste tall som ikke kommer fra båten: 100 m fra land utenfor havn, 20 m inne i havn, 0 ved endene, `B/2 + 1 m` gjennom havna, `B/2` ut fra kaiplassen. Skrogets sveipte areal er aldri kontrollert noe sted.
3. **Planen vet ikke hvordan båten beveger seg.** Ruta er veipunkter med skarpe knekk. Autopiloten kutter hjørnene med vilje (`lead0`, `core/16b-dyn.js:1095`) med `R·(1/cos(θ/2) − 1)`: ved 90° kutter sjarken 10 m (hindermargen `obsClr` er 8,1 m), kyst21 20 m (14,1 m) og den pelagiske tråleren 73 m (45 m). Hjørner ses bare 600 m fram (`:1041`), mens de store trenger 750–2 050 m for å komme ned i fart. Jo større båt, jo verre: det er derfor det ikke er «like presist for minste og største».
4. **Havna er det svakeste leddet, og der er spillerne.** 58 % av berøringene er «ut fra kai». Havnas vei inn (`approachPath`, `core/07-harbours.js:298-350`) går på 25 m-celler uten dybde og uten faste anlegg; veien til kaiplassen (`berthPath`) har `B/2` uten tillegg og faller tilbake på en rett strek når den ikke finner vei (`:458`); innen 600 m av et havnepunkt spør verken ruta eller grunnsjekken om dybde eller skjær. Stedene og kaiplassene er satt automatisk: 120 av 161 mottakshavner har en kaifront kortere enn havneenheten som står på den, og «hendene» må ta over ved rundt 11 % av stedene.
5. **Lapp på lapp.** Globalt: A* på 100, 200 og 50 m celler i vindu, korridor, leinett, lane på 25 m, lomme, deling, baklengs søk, innseilingslinje, mending, utretting, stramming og omveier rundt hindringer, hvert ledd med egne regler og unntak (`leiaRoute`, `:502-556`). Lokalt: siktelinjestyring, `dynAvoid`, `dynLineNudge`, seks slags «hender» og `sailReplan`. Hver retting har flyttet treffene et annet sted. Omveiene kommer herfra: 100 m-celler som stenger trange sund, leinettets knutepunkter, sikksakk-omveier og reserveløsninger som gir en annen vei A→B enn B→A.
6. **To motorer.** Med spillet åpent seiler båtmodellen (`dynAuto`); i bakgrunnen, ved fravær, for flåtens andre fartøy og i «Hopp» flyttes båten ett minutt av gangen rett mot neste veipunkt (`sail`, `core/05-vessels.js:835`), fra havnepunktet i stedet for kaiplassen, uten kontakt, uten veien gjennom havna og uten viking. Tid, diesel og vei blir ulike, og skjærsjekken slår terning (`Math.random() < 0.5`, `01-world.js:346`). Bakgrunnsturene er aldri blitt kontrollert for treff, verken i jakten eller hos spillerne.
7. **Regningen går på hovedtråden.** Rutesøket går i skiver på 8 ms mellom bildene (målt 90–130 ms i utrettingen nær land), `dynLineBuild` blokkerer 60–330 ms ved avgang, lange ruter tar 1–8 s. Tallene er fra en PC uten skjerm; en telefon er flere ganger tregere.

## Det i kartgrunnlaget og fysikken som hindrer god navigasjon

**Kartgrunnlaget** (må rettes som del av 2.0, ellers kan ingen planlegger garantere null):

- **Dybden nær land er grov:** 50 m-celler i halve meter, hentet fra cellene lenger ut inntil land, syntetisk der Kartverket mangler data. Spillet kan ikke vite den ekte dybden ved en kai. 2.0 trenger én regel som 3D, kollisjonen og ruta er enige om (se «Farbarhetskartet»).
- **Skjær er punkter uten størrelse** (98 056 langs kysten), med 12 m fast avstand og terning.
- **Bruene har oppdiktet seilingshøyde** (3,6 % av lengden, 6–42 m; en bru under 60 m er en vegg for alle) og oppdiktede pilarer, og **båtene har ingen høyde**: `obsAir` er 0,35 × lengden (`11b-obstacles.js:20`).
- **Samme ting har flere geometrier,** og noe tegnes uten å finnes i kollisjonen (fjæra, kaimodulene, marinaenes småbåter).
- **Stedene:** kaiplasser satt automatisk på for korte kaifronter, og havner der dybden ikke er sjekket.
- **Fartøy som ligger stille** (ferja ved kaia, NPC-båter) kommer i veien etter at ruta er lagt: 20 % av berøringene.
- **Leinettet** er baket 08.10.2026 for en 7 m båt mot datidens kart.

**Båtfysikken beholdes.** Skrogdynamikken hindrer ikke trygg navigasjon. Tre ting må likevel sies:

- `VESSELS` mangler høyde over vannet. Feltet må inn (data, ikke fysikk).
- `ringnot38` er underdrevet mot massen (stopp 18 båtlengder, 692 m fra marsjfart; kjent rød i `dyntest`, havsteget H5 eier kalibreringen). 2.0 leser stopplengden fra `dynCal` og blir trygg uansett, men ringnota må begynne å bremse over en kilometer før havna til den er kalibrert.
- Roret skifter fortegn når hun bremser akterover med fart forover; den nye styringen må vite det.

## Arkitekturen

Tre grunnregler, så de to delene Jonas ba om.

**A. Én sannhet: farbarhetskartet.** Én modul svarer på «hvor langt er det herfra til nærmeste ting denne båten ikke kan gå over eller under», for båtens dypgang og høyde. Den bygges fra den samme geometrien 3D tegner: kystlinja med fjæra som dybde, dybden med tidevann, skjær med en størrelse, alle faste anlegg i sin egen form, brupilarer og brudekk, merker, turbiner, havneenhetene og det som regnes ut ved kjøring (naust, rorbukai, NPC-havnenes brygger). Planleggeren, styringen, vakta, bakgrunnsturen og kontakten spør bare den. Søket går på et rutenett over avstandsfeltet; den endelige kontrollen går på den ekte geometrien. Kartpakkene den trenger, lastes før en rute godkjennes: ingen tidsfrist som godkjenner det ukjente.

**B. Ruta er en bane, ikke en strek.** Planleggeren leverer rette strekk og buer båten faktisk kan seile (radien fra hennes egen svingeevne ved den farten), en fartsprofil (avslakking før svinger og havner etter hennes egen bremseevne fra `dynCal`, fartsgrensene) og en kontrollert fri korridor rundt: halv bredde + sporfeilen hun har i den farten + margin. Det er skrogets sveipte areal som kontrolleres, og marginene regnes fra båten, så samme kode gir 2 m for trebåten og 40 m for tråleren.

**C. Samme bane i sanntid og bakgrunn.** Båtmodellen følger banen innenfor toleransebåndet som alt er med i korridoren. Bakgrunnen, fraværet, flåtens andre fartøy og «Hopp» leser den samme banen etter klokka. Samme vei, samme ankomsttid, samme diesel, ingen terning.

### Global ruteplanlegging (hovedleden)

| Nivå | Gjelder | Slik |
|---|---|---|
| **G1 Nærområdet** | turer opp til rundt 25 km, og tilkoblingen til hovedleden i begge ender. Over 90 % av turene | Fritt-vinkel-søk (Theta*-typen) på farbarhetskartet: rette, naturlige strekk direkte, uten trappetrinn som må rettes ut etterpå. Kostnaden er tid, med et lite tillegg nær land der det er plass (sjømannsavstand uten omvei). Minsteklaringen er hard og kommer fra båten |
| **G2 Havna** | de første og siste 300–500 m, og kaimanøveren | Søk med kurs (posisjon + retning, skroget som rektangel): rygge ut, snu, gå. Samme algoritme for mottak, verft, butikk, rorbu og naust. Egen kaifront er eneste unntak fra klaringen, og bare under 1 knop |
| **G0 Hovedleden** | lange ruter | Leinettet baket på nytt med den nye kontrollen, med smaleste bredde, grunneste dybde og laveste bru lagret per etappe. Ett nett for alle båter: hver båt bruker etappene som er brede, dype og høye nok for henne. Søket i nettet tar millisekunder |

Ruta blir den samme A→B som B→A (bortsett fra kaimanøveren). Finnes ingen rute, sier Autonav hvorfor og hvor: «for grunt (2,1 m) i sundet ved …», «brua er for lav», «kaia er for kort for båten».

### Lokal styring og antikollisjon

- **Banefølgeren** styrer etter banens buer (svingen begynner der buen begynner, ikke etter en tommelfingerregel), holder fartsprofilen og retter opp vind og strøm.
- **Vakta** går hvert tikk: (1) hun er alltid innenfor båndet, ellers slakker hun, og går hun ut, stopper hun kontrollert og får ny bane derfra; (2) farten er aldri høyere enn at stopplengden hennes får plass i den kontrollerte frie veien forut. Det er dette som gjør null til en regel og ikke et håp: hun er aldri i en tilstand hun ikke kan stoppe fra.
- **Andre fartøy:** et fartøy som ligger stille i banen, er et hinder banen legges utenom. For fartøy i fart: farten først, og sideavvik bare innenfor korridoren som alt er kontrollert fri. Vikemanøveren kan da ikke føre henne på land, slik den kan i dag (`sjvRoomOwn` sjekker to streker uten bredde).
- **Parametrene** leses fra båten: bredde, lengde, dypgang (+ squat), høyde (nytt felt), svingradius per fart, stopplengde og avslakking (`dynCal`), tverrpropeller.

### CPU

Planleggeren og avstandsfeltene går i en Web Worker (spillet har alt fire, blant annet for kystindeksen og `vec`). Hovedtråden samler bare geometrien og tar imot banen. Banefølgeren og vakta er noen titalls oppslag per tikk.

## Benken (kravet til verifisering)

`tools/autonav/benk.py`, bygget på jakten:

- **Strekningene** (`tools/autonav/strekninger.json`, navngitt og fast): trange havneinnløp, moloer, brupasseringer, trange sund, leder med merker på begge sider, kaiplasser bak brygger; fra spillernes verste steder (Sandshamn, Urangsvåg, Engenes, Ålesund, Værøy, de tre bruene), jaktens verste, de fem stedene uten rute i dag, og et utvalg av de 388 sundene i `strom.json` og bruene i `vec`. Sør, midt og nord.
- **Båtene:** minste (`skiff`, 5,9 m), den vanligste (`sjark`), `kyst21` og den største stedet tar (opp til `pelagisk`, 75 m × 15,5 m × 7,5 m).
- **Begge motorer:** hver strekning seiles med båtmodellen og som bakgrunnstur.
- **Uavhengig observatør:** hele skrogomrisset, sveipt mellom stegene, mot den rå geometrien 3D tegner (ikke mot farbarhetskartet, så en feil der blir sett), med skjær og brudekk.
- **Det som måles, gammel mot ny:** treff; rutelengde mot dagens og mot en fasit (fint søk med samme minstemål); knekk per nm og korte legger; planleggingstid og lengste blokkering av hovedtråden med CPU-en strupet fire ganger; sanntid mot bakgrunn (tid, diesel, vei); steder uten rute.
- **Porten for slipp** (startverdier): 0 treff på hele benken og på en full jakt (minst 2 000 turer), i begge motorer; ingen rute lengre enn dagens uten at dagens gikk gjennom noe; medianen høyst 5 % over fasiten; hovedtråden aldri blokkert over 4 ms; sanntid og bakgrunn innen 2 % på tid og diesel; ingen steder mister ruta.

## Grunnlinja: dagens Autonav på benken (F0, steg 140, 23.11.2026)

`python3 tools/autonav/benk.py` på bygget `8d7a30f732df` (grenen `ccr-399c74e8-91vrad`, `src/` som arbeidsgrenen), kartet `kart-31`. 97 faste strekninger (`tools/autonav/strekninger.json`: 38 fra spillernes fangst, 14 fra jakten og `allesteder`, 10 fra backloggen, 15 bruer, 14 trange sund, 6 andre; 31 sør, 25 midt, 41 nord), hver med `skiff`, `sjark`, `kyst21` og den største båten stedene tar. Full fart (spillernes standard), sjøkartnull hele turen, vind 3 m/s fra sørvest. Hele rapporten med tabellen per strekning: `docs/planer/autonav-benk/grunnlinje-2026-11-23.md`; rådataene til senere sammenligning (`--sammenlign`): `docs/planer/autonav-benk/grunnlinje/turer.jsonl`; bilder av åtte strekninger (ruta, fasiten og treffene): `docs/planer/autonav-benk/bilder/`.

333 kombinasjoner av strekning og båt (13 til der stedet ikke tar båten). **41 fikk ingen rute.** De 292 andre ble seilt i begge motorer.

| Motor | turer | kom fram | turer med treff | treff | per 1000 turer |
|---|---|---|---|---|---|
| Båtmodellen (spillet åpent) | 292 | 291 | 77 (26 %) | 140 | 479 |
| Bakgrunnstur (minuttsteget) | 292 | 292 | 95 (33 %) | 149 | 510 |

Et treff er skroget (hele omrisset, sveipt mellom stegene) inntil noe 3D tegner i sjøen; samme slags berøring under 60 m fra den forrige er én hendelse. Båtens egen kaiplass (under 1 knop innen halvannen båtlengde fra endene, og det hun lå inntil da hun kastet loss) telles ikke. 61 av 97 strekninger har treff for minst én båt i minst én motor; 29 av de 38 fra spillernes fangst.

| Båt | turer | med treff, båtmodellen | med treff, bakgrunn |
|---|---|---|---|
| `skiff` (5,9 m) | 95 | 14 (15 %) | 30 (32 %) |
| `sjark` (10,6 m) | 87 | 14 (16 %) | 27 (31 %) |
| `kyst21` (21 m) | 75 | 27 (36 %) | 20 (27 %) |
| den største stedene tar (15–75 m) | 35 | 22 (63 %) | 18 (51 %) |

| Hva | båtmodellen | bakgrunn |
|---|---|---|
| land | 56 | 52 |
| grunn | 21 | 10 |
| brudekke lavere enn båten | 20 | 20 |
| brygge | 12 | 9 |
| fartøy som ligger stille | 10 | 24 |
| kai | 6 | 17 |
| flytebrygge | 6 | 6 |
| merke | 5 | 7 |
| skjær | 3 | 0 |
| molo | 1 | 2 |
| brupilar | 0 | 2 |

Med båtmodellen kom 58 av treffene under seiling, 44 ut fra kai, 19 mens sikkerhetsnettet lette etter vei, 14 under «hendene» og 5 inn mot kai. «Hendene» tok båten på 92 av 292 turer (gjennom havna 43, skarpt hjørne ved et merke 25, sto fast 20, støt 13, forbi grunt vann 8, naustet 4). I tillegg lå skroget over fjæra slik 3D tegner den på 144 av turene med båtmodellen og 102 av bakgrunnsturene; det telles for seg, se «Det benken ikke ser».

**Rutene mot fasiten** (korteste vei med bare minstemålene: halv bredde + 2 m til siden, 0,5 m under kjølen; 279 ruter):

- Medianen er 1,14 ganger fasiten, 90-prosentilen 1,86, den lengste 14,05. 128 ruter er mer enn 15 % lengre enn fasiten, 41 mer enn 50 %.
- Knekk over 30° per nautisk mil: median 1,8, 90-prosentilen 4,3. 20 av 292 ruter har legger kortere enn to båtlengder utenfor havn.
- 5 ruter er kortere enn fasiten fordi de går gjennom noe: brua på Marøyvegen (0,2 ganger fasiten for `skiff`, `sjark` og `kyst21`), Henningsværbrua med den pelagiske tråleren (0,29) og Knarrlagsund med `kyst21` (0,52).

| De lengste omveiene | båt | rute nm | fasit nm | forhold |
|---|---|---|---|---|
| Under Steinvågbrua i Ålesund | `skiff`, `sjark` | 6,86 | 0,49 | 14,05 |
| Sundet nord for Sørarnøy | `kyst21` | 4,93 | 0,66 | 7,43 |
| Under Sørsundbrua i Kristiansund | `kyst21` | 2,35 | 0,49 | 4,78 |
| Ålesund verft–Ålesund | `skiff`, `sjark` | 6,01 | 1,57 | 3,82 |
| Smøla vest, ut gjennom sundet | `kyst21` | 1,86 | 0,57 | 3,27 |
| Bøvågen–rorbua Marøy | `skiff`, `sjark`, `kyst15` | 4,19 | 1,28 | 3,26 |
| Sundet nord for Sørarnøy | `sjark` | 1,80 | 0,66 | 2,71 |
| Brua på Reksundveien ved Averøy | `kyst21` | 4,02 | 1,49 | 2,70 |

**Uten rute (41):** «Fant ingen rute dit» 28, «For grunt der for båten» 7, «Fant ingen trygg rute dit» 6; den pelagiske tråleren 15, `sjark` 10, `kyst21` 9, `kyst15` 5, `skiff` 2. Elleve av dem er veien inn fra åpent vann til de fem stedene i backloggen (Vallersund og naustet der, Urangsvåg utstyrsbutikk, rorbuene Valen og Evja): alle båtene fra `sjark` og opp får nei, og heller ikke fasiten finner vei ved sjøkartnull. For 12 av de 41 har fasiten en vei: Saltstraumbrua (`kyst21`, pelagisk), Tromsøbrua (pelagisk), sundene ved Stamsund og Melandsjø (`kyst21`), ved Seløy, Sørarnøy, Bølandet og i Hvaler (pelagisk), rundt Hønebrua fra begge sider (pelagisk) og Smøla nord (`skiff`).

**CPU** (CPU-en strupet fire ganger, kjørt alene; en PC, ikke en telefon):

- **Rutesøket:** median 248 ms, 90-prosentilen 5,0 s, lengst 54 s (Engenes–rorbua Straumen, som ender uten rute). Ruter under 2 nm (193 av dem): median 139 ms, 90-prosentilen 0,8 s.
- **Lengste blokkering av hovedtråden under søket:** median 113 ms, 90-prosentilen 382 ms, lengst 10,7 s (Bodø–Helligvær, 16 nm). Over 4 ms i 327 av 333 søk, over 50 ms i 236. Søket deler seg i skiver på 8 ms (`LEIA.slice`) og måler sin egen lengste skive til 14 ms i median; den målte blokkeringen er over det dobbelte i 168 av 292 søk, altså i deler søket ikke deler opp.
- **Båtmodellen de første 120 tikkene fra kai** (trafikken rundt båten slått opp på forhånd): tyngste tikk 47 ms i median, 251 ms i 90-prosentilen, 486 ms på det meste; over 4 ms på 291 av 292 turer og over 50 ms på 133. Det tyngste kommer ved første minuttskifte. Et vanlig tikk tar 2,5 ms i median, og 33 av de 120 tikkene er over 4 ms.
- **Trafikken** slås opp første gang på et nytt sted på 99 ms i median og 10,4 s på det meste. Det er ikke Autonavs kostnad (spillet betaler den når kartet eller 3D tegner de andre fartøyene), men uten et bilde åpent havner den på første tikk, og den er holdt utenfor tallene over.

**Sanntid mot bakgrunn** (291 turer der begge kom fram, samme rute):

- Tiden avviker 11 % i median, 65 % i 90-prosentilen og 150 % på det meste. 229 av 291 avviker mer enn 2 %.
- Dieselen avviker 10 % i median og 33 % i 90-prosentilen.
- Bakgrunnsturen har flere treff ved endene (ut fra kai 54, inn mot kai 14) enn båtmodellen (44 og 5): den starter i havnepunktet og går rett mot neste punkt, uten veien fra kaiplassen.

**I 14 m/s vind** (`--vind 14`, fra sørvest; samme ruter, uten fasit og CPU; `docs/planer/autonav-benk/vind14/turer.jsonl`):

- Båtmodellen: treff på 96 av 292 turer (33 %, mot 26 % i 3 m/s), 175 treff (mot 140). Land 75 (mot 56), kai 15 (mot 6), brygge 17 (mot 12). «Hendene» tok båten på 114 turer (mot 92).
- `skiff` har treff på 32 % av turene (mot 15 %); `sjark` 18 %, `kyst21` 36 % og de største 66 % er som i 3 m/s. Vinden tar de små.
- 27 turer kom ikke fram, 23 av dem med `skiff`: de fleste ligger stille eller har snudd etter spillets egen vindregel, to endte med skrogskade etter støt mot kai, og to med motorstopp.
- Bakgrunnsturen er som i 3 m/s (92 turer med treff, 145 treff): minuttsteget kjenner ikke vinden. 24 kom ikke fram, av samme vindregel.

**Gir benken samme svar to ganger?** 12 strekninger (45 kombinasjoner) kjørt to ganger etter hverandre: samme ruter, samme antall turer med treff (25 og 30) og samme antall treff (54 og 46). 5 av 45 skilte seg, alle med båtmodellen: turens lengde med 1–13 minutter, og på to turer som alt hadde treff, hvilke ting hun kom borti. Mot den fulle kjøringen (tre deler side om side, annen rekkefølge) skilte 7 av 45 seg, to av dem med ett treff. Rutene gjentar seg, bakgrunnsturene på minuttet nær; båtmodellen leser veggklokka og gjentar seg ikke helt.

### Grunnlinja kjørt på nytt med moloens form (23.11.2026, steg 141)

Observatøren fikk moloen slik 3D bygger den (8 m ut fra linja i vannskorpa, skråning 1:1,4), så hele benken ble kjørt på nytt (uten CPU-passet, som ikke berøres): `docs/planer/autonav-benk/grunnlinje2/turer.jsonl`. Dette er grunnlinja Autonav 2.0 måles mot fra F2. Ellers er alt som i tabellene over (ruter, lengde mot fasiten median 1,14, knekk).

| Motor | turer | turer med treff | treff | per 1000 turer | molo |
|---|---|---|---|---|---|
| båtmodellen, før | 292 | 77 (26 %) | 140 | 479 | 1 på de ni molostrekningene |
| båtmodellen, nå | 292 | 81 (28 %) | 137 | 469 | 5 |
| bakgrunn, før | 292 | 95 (33 %) | 149 | 510 | 2 på de ni molostrekningene |
| bakgrunn, nå | 292 | 97 (33 %) | 153 | 524 | 6 |

På de ni molostrekningene gikk treffene fra 14 til 18 for begge motorer: sjarken og kyst21 kommer borti moloens skråning ved Øksfjord og Værøy. Resten av forskjellen er at båtmodellen ikke er helt lik fra kjøring til kjøring (i F0 skilte 5 av 45 turer seg på minutter eller på hvilke ting som ble berørt, med samme sum).

## Det benken fant

1. **Bruene: Autonav legger ruta gjennom bruer spillet selv regner som stengt.** 42 av spillernes 47 berøringer med brudekk ligger ved tre bruer: Marøyvegen ved Bøvågen (54 m; 21 berøringer), Hønebrua ved Sandshamn verft (80 m; 11) og brua ved Straumen innenfor Engenes (53 m; 10). Tre til ligger ved Reksundveien ved Averøy (24 m). Spillet gir alle bruer under 60 m underkant 0 («en vegg», `obsBridge` i `core/11b-obstacles.js:34`), og dekket ellers en høyde etter lengden. Benken gjenskaper alle tre:
   - **Marøyvegen:** ruta går rett gjennom brua for `skiff`, `sjark` og `kyst21`, 0,52 nm der veien rundt er 2,64 nm, og begge motorene seiler gjennom dekket. Det samme på ruta Bøvågen–rorbua Marøy.
   - **Straumen:** `skiff` får en rute gjennom brua begge veier; `sjark` og `kyst15` får «Fant ingen rute dit». Rorbua Straumen kan altså bare nås av de minste båtene, og da gjennom en vegg. Hos spillerne var det snekka.
   - **Hønebrua:** fra Sandshamn verft og vestover går `sjark` (4,7 m høy) og plastsjarken (4,3 m; prøvd for seg) under et stykke av dekket med 4,2 m underkant, i 4,7 knop: samme fart som i alle 11 berøringene hos spillerne, som alle var plastsjarker. Fasiten går under midten, der dekket er 5,9 m.
   - **Frovåg på Senja, Reksundveien og veien inn til Vallersund:** samme sak (alle båtene ved Frovåg, den pelagiske tråleren ved Reksund, `skiff` ved Vallersund). Henningsværbrua og Storvalen bru med den pelagiske tråleren, og en bru på veien Knarrlagsund–Ansnes med `kyst21`: dekk lavere enn båten.
   - **Årsaken** er tre ting sammen: (a) brumodellen er oppdiktet (ekte båter går under disse bruene); (b) når ruta treffer en hindring og `obsDetour` ikke finner en vei rundt, beholdes etappen som den er (`obsRoute0`, `core/11b-obstacles.js:510`: punktet legges i ruta uansett), så en «vegg» stenger ikke; (c) brudekket finnes ikke i båtmodellens kontakt, så hun seiler gjennom det uten støt, mens 3D tegner brua.
   - Ruta ble den samme med og uten kystens anlegg pakket ut på forhånd i alle kombinasjonene, også med CPU-en strupet. Fristen på 4 s (`obsLoad`) slo altså ikke til her, og er ikke forklaringen på disse treffene.
   - Samtidig går ruta 14 ganger for langt rundt Steinvågbrua, som `skiff` og `sjark` går under etter spillets egne tall. Bruene er både for åpne og for stengte.
   - **Jonas 23.11.2026, spurt om bruene skulle hasterettes i dagens Autonav eller stenges til 141: «Med steg 141».** Bruene rettes i steg 141 sammen med de ekte høydene (valg 6), i 3D og kollisjon samtidig. Ikke valgt: en hasteretting nå med en gjettet høyde for de korte bruene; å nekte ruter gjennom bruer som er vegger til 141.
2. **Jo større båt, jo flere treff:** 15 % av turene for `skiff`, 16 % for `sjark`, 36 % for `kyst21` og 63 % for de største. Det er diagnosens punkt 2 og 3 (strek uten bredde, hjørnekutt større enn marginene) målt.
3. **Bakgrunnsturene treffer oftere enn båtmodellen** (33 % mot 26 %) og har aldri vært målt før: 24 fartøy som ligger stille, 17 kaier, 54 treff ut fra kai.
4. **Omveiene finnes og er store:** 41 av 279 ruter er mer enn 50 % lengre enn korteste vei, og medianruta har 1,8 knekk over 30° per nautisk mil.
5. **Autonav sier nei der det er vei:** 12 av 41 uten rute har en vei som holder minstemålene. For de fem stedene i backloggen er det motsatt: der finnes ingen vei inn som holder minstemålene ved sjøkartnull for båtene fra `sjark` og opp, så de må tilpasses i dataene (valg 5).
6. **De to motorene er uenige om tiden** (11 % i median) på samme rute.
7. **«Hendene»** tar båten på en tredel av turene (92 av 292).
8. **Regningen holder hovedtråden:** 113 ms i median og opptil 10,7 s under rutesøket, og 47 ms i median ved avgang, med CPU-en strupet fire ganger. Porten er 4 ms.

## Det benken ikke ser

- **Kaimodulene som 3D bygger ut til kaiplassene, og småbåtene i marinaene:** de finnes bare i 3D-visningen. F1 avgjør dem.
- **Fjæra** (bakken 3D tegner fra kystlinja og 13,5 m ut) telles i egen kolonne, ikke som treff: 3D graver ut ved kaiplassene og har loddrette kaifronter ved havneenhetene, og benken kjenner bare rampen. Tallet (144 av 292 turer) er derfor et øvre anslag. F1 gjør fjæra til dybde i farbarhetskartet, og da telles den.
- **Fartøy i fart** rapporteres for seg (0 treff i grunnlinja), fordi de er spøkelser for Autonav i dag (`SJV.ghost`).
- **Fasiten** er en nedre grense, ikke en rute: ingen svingradius og ingen fart, 5 m-celler (2,5 m når et sund er trangt). For 42 kombinasjoner finner fasiten ingen vei. 29 av dem har heller ingen rute. De 13 andre har en rute som da går gjennom en bru som er en vegg (Straumen, Frovåg og veien inn til Vallersund) eller over vann grunnere enn minstemålet for et havfartøy (den pelagiske tråleren, 7,5 m dypgang, i havner mudret til 4,35 m: Senjahopen, Reksund, Storvalen; snøkrabbefartøyet ved Napp).
- **Bare sjøkartnull,** og vinden bare i 3 og 14 m/s fra sørvest. 9 m/s, andre retninger og tidevannet som det går, kommer med F3 (`--vind`, `--retning`).
- **En PC, ikke en telefon.** CPU-en er strupet fire ganger i nettleseren; hakking på en ekte enhet ser bare Jonas.
- **Båtmodellen gjentar seg ikke helt** (over): et treff fra eller til på en tur som alt har treff, er innenfor støyen. Porten «0 treff» har ingen slik støy å gjemme seg i.

## Farbarhetskartet (F1, steg 141, 23.11.2026)

Jonas 23.11.2026: «Kjør på med steg 141». `src/js/core/17-farbar.js` er den ene sannheten om hva en båt kan seile over og under. Ingenting i spillet kaller den ennå; gammel Autonav er urørt og seiler som før.

**Det den svarer på,** for en båt med bredde, dypgang og høyde (`farbBoat`):

- `farbNearest`, `farbClear`: hvor langt det er fra et punkt til nærmeste ting hun ikke kan passere (land, kystlinja, alt fast i sjøen, et brudekke som er lavere enn henne, og fartøy som ligger stille når det spørres med `boats`).
- `farbPose`: om skroget i en stilling er fritt. Vannlinjas omriss (det samme som benkens observatør har) prøves mot kystens egne kanter og hver tings egen form, med en margin til siden når det bes om det, og vannet under hele skroget mot dypgangen (med squat og en margin under kjølen når det bes om det).
- `farbSweep`: skroget sveipt fra én stilling til en annen, med en stilling hver 0,3 m og en halv steglengde i margin. Over åpent vann hopper den fram, men spør om dybden på veien.
- `farbNeed`: gjør alt innenfor en boks kjent (pakkene lastet, kysten indeksert, fliser pakket ut og sortert, skjærene formet), i skiver mellom bildene.
- Det kartet ikke kjenner, er «ukjent» (`NaN`, `'ukjent'`), aldri fritt.

**Én geometri:** kystlinja og havneenhetenes grunn; fjæra som dybde slik 3D tegner den (2 m over middelvann ved kystlinja, 1:3 utover, 1:1,5 ved molo; `FARB.shore` har 3D-ens tall); kartets dybde med tidevann, og mudrede renner (`farbDig`, valg 5: data kartet leser, ingen er lagt inn ennå); skjærene med 3D-ens form (hele foten); Senjas og kystens brygger, kaidekk og bryggeflater slik 3D bygger dem (reglene i `vecGone` og `vecDrawn`), moloer, flytebrygger, naust- og rorbukaia, havneenhetenes blokk og fylling, brupilarer, brudekk etter høyde, merker (ikke de som henger på en bru) og turbiner som står i sjøen.

**Havnelommene:** et mudret basseng og de 50 m foran en tegnet kaifront er vann uansett hva kysten sier (`inHarbourPocket`). Kystlinja inne i en lomme er derfor ikke land, linja utenfor er, og lommas egen side er en vegg der den skjærer gjennom land. Avstanden regnes til de to, så den stemmer også når midten av skroget ligger i bassenget.

### Sjekken mot benken (`tools/autonav/farsjekk.py`)

Observatøren (`benkobs.js`, `benk.js`) leser rådataene selv; kartet holdes mot den stilling for stilling, for samme båt og samme time, med fartøyene som ligger stille. Stillingene tas langs grunnlinjas ruter og fasitens veier, i en stripe på 150 m til hver side med vilkårlig kurs, og i kanten av det observatøren berører (funnet ved halvering til en centimeter, og så 2 til 40 cm til hver side).

| | |
|---|---|
| Strekninger og båter | 304 (96 av de 97 strekningene, 8 båttyper; `urangsvag-inn` har verken rute eller fasit i grunnlinja) |
| Skrogstillinger | 32 144 (langs linjene 8 208, i stripa 11 232, i kanten av en berøring 7 920, rett på en ting 4 784: merke 1 140, brygge 1 019, skjær 954, brupilar 467, brudekke 414, molo 297, kai 224, flytebrygge 177, rorbukai 48, naustkai 44; ingen turbin står ved strekningene) |
| Sveip mellom to stillinger | 3 648 |
| **Observatøren ser en berøring, kartet sier fritt** | **0 stillinger, 0 sveip** |
| **Skroget på en ting, og kartets avstand fra midten større enn skroget rekker** | **0** |
| Begge fri / begge berøring | 18 774 / 12 406 |
| Bare kartet (forsiktig) | 960 stillinger (3,0 %): grunn 931, båt 18, brudekke 17, land 6, skjær 3; 15 sveip |
| Ukjent for kartet | 4 |
| Kartets oppdelte kopier av `portZones`, `vecGone` og `vecDrawn` | like spillets i alle 176 flisene som ble pakket ut |
| Tid per stilling | kartet 0,08 ms, observatøren 2,0 ms |

«Bare kartet» er kartet som er strengere enn observatøren: vannet spørres i et rutenett på 4 m under hele skroget og med 3 cm sikkerhet (observatøren spør fem punkter), et liggende fartøy er en boks rundt skroget, et skjær er hele foten, og et brudekke regnes fra høyeste flo.

**Det sjekken fant underveis** (hvert av dem var rødt før rettingen):

1. Et 75 m skrog sto på en grunne mellom hjørnene av omrisset: første utgave spurte dybden bare i hjørnene, og 52 m av hver side var uspurt. Nå et rutenett på 4 m under hele vannlinja, og omrisset hver 2. meter der fjæra kan nå inn under henne.
2. Fem stillinger hadde skroget på land og 26 til 35 m klaring: midten lå i et havnebasseng, der kysten ikke ble regnet med. Rettet med lommenes vegger.
3. Kystavstanden så bare punktets egen flis og rutene rundt (`coastDistQ`): en kant like over en flisgrense ble ikke sett. Kartet spør alle flisene avstanden når.
4. To stillinger av 27 360, hver 2 cm forbi kanten av fjæra: spillets tidevann innen en kvadratkilometer er det til punktet det sist ble spurt om, så to som spør, kan være noen millimeter fra hverandre. Kartet har 3 cm sikkerhet på vannet (`FARB.eps`).
5. Karmsund bru ligger i flisa vest for sundet og rekker 50 m inn i neste. Et skrog under brua spurte bare sin egen flis og så ingen bru. Funnet av feltets sjekk mot geometrien (5 ruter med dekke i feltet og ingen i geometrien). Nå skrives hver flis' ting som ligger i en annen flis, opp (`FARB.ovr`).
6. Listen over fartøy som ligger stille (`fixBoats`), holdes for spillminuttet; benken setter klokka tilbake ved hver start, så lista fra forrige sted ble brukt. Rettet i sjekken, ikke i spillet. I spillet gjelder lista det som er innen AIS-rekkevidde av båten: et sted langt unna kjenner hun ikke fartøyene på (F5).

**Det den uavhengige kontrollen fant** (`/kontroll`, en fersk agent med endringen og «Ferdig når»-punktene; alt under er rettet, og hver retting ble sett rød først):

7. **Sveipet gikk over fjæra like utenfor et havnebasseng.** Hoppet over åpent vann spurte etter kysten med lommene tatt ut og dybden uten fjæra, men fjæra tegnes fra kystlinja slik den er, også linja inne i bassenget. Kontrollens prøve langs yttersida av bassenget ved alle 369 havneenhetene: 1 336 sveip gikk fritt der observatøren så fjæra (ved 20 enheter, 58° til 71° N). Etter rettingen: 0 (samme prøve, 1 107 fronter og båter, 1 812 sveip gir nå berøring).
8. **Sveipet spurte ikke dybden mellom hoppene:** en båt på 7,9 m hoppet 12,5 m og gikk fri over ei grunne på 4 m. Et hopp er nå aldri lengre enn vannlinja rekker langs veien der hun står (lengden forover, bredden sidelengs, den minste i en sving). Enhetstest forover og sidelengs.
9. **Brudekket ble regnet uten flo.** Dekket tegnes fra middelvann, og vannet står høyere ved flo; en bru med 5,9 m slapp en båt på 4,9 m under med 1 m klaring uansett. Rommet under et dekke regnes nå fra høyeste astronomiske tidevann på stedet (summen av tidevannets ledd), slik en seilingshøyde måles. Benkens observatør har fortsatt den gamle regelen (derfor 17 «bare kartet» på brudekke).
10. Mindre: et sveip som er for langt til å sveipes i ett, er «ukjent», ikke fritt; kystavstanden beholder naboflisas fine kanter der punktets egen flis mangler sjøkartpakke; lagene over en flisgrense hentes fra flisa slik den er nå, ikke fra den som var der da de ble skrevet opp; og kartets kopi av handelsstedenes soner holdes for seg (`FARB.pz`), så ingenting gammel Autonav leser (`PORTZ`), skrives av kartet.

Kontrollen pekte også på at enhetstestene prøver hver form, ikke byggerne (naust- og rorbukaia, flytebryggene, skjærenes form, flislagene, merker på bru, den ekte kystavstanden med lommer): de prøves i nettleseren av farsjekken, som derfor fikk stillingene «rett på en ting». Turbinene er ikke prøvd mot observatøren (ingen står ved strekningene).

### Avstandsfeltet (bygges i en worker)

Et søk spør millioner av punkter, så det geometrien svarer nøyaktig på, legges ut på et rutenett, en flis om gangen: 250 × 250 ruter på 2 m (en flis på 500 m; 4 og 8 m for sund og åpen kyst), hver med avstanden til nærmeste ting ingen kan passere (i trinn på 0,25 m, rundet ned, høyst 60 m), det grunneste vannet blant ruta og naborutene (dm ved sjøkartnull) og den laveste underkanten av et brudekke innen 8 m (regnet fra høyeste flo). `farbFieldJob` samler det en flis trenger som rene tall på hovedtråden, i skiver; `farbFieldBuild` regner flisa ut i en worker; `farbFieldNeed` ber om flisene over en boks, og `farbFieldAt` leser en rute. Søket (F2) går på feltet; veien det finner, kontrolleres på geometrien (`farbSweep`) før båten sendes.

**Dybden regnes i workeren** (andre økt 23.11.2026): hovedtråden sender dybdelagets egne celler over flisa og det som mudrer (havneenhetene, naustets og rorbuenes kaiplasser, havnenes sirkler), og workeren regner vannet slik spillet selv gjør (`depthWater`, `unitDredge`, `siteDredge`, `depthNav`). Der det ikke går (ingen fin kyst, en blokk uten pakke, lagets kant), spørres dybden på et rutenett på hovedtråden som før. Rasterblokkene pakkes ut i fflates egen worker først (`mapBlockWarm` i `01b-mapdata.js`).

**Målt** (`python3 tools/autonav/farsjekk.py --felt`, feltet rundt starten av hver strekning, 800 × 800 m, ruter på 2 m, CPU-en strupet fire ganger; siste kjøring 23.11.2026, ingenting annet på maskinen):

| | Første økt (dybden på hovedtråden) | Nå (dybden i workeren) |
|---|---|---|
| Steder og fliser | 96 steder, 667 fliser | de samme |
| Workeren per flis | 8 ms (median), lengste 22 ms | 10 ms, lengste 30 ms |
| Samlingen på hovedtråden per flis | 95 ms i skiver | **3 ms** |
| Minnet per flis | 187 500 byte; 96 fliser holdes (18 MB) | det samme |
| Feltet mot geometrien, 259 200 ruter | lenger unna: 0; brudekket likt | lenger unna: 0; brudekket likt |
| Vannet | forsiktig: 13 382 av 61 700 grunne ruter over 0,5 m grunnere enn geometrien | **geometriens eget:** 1 rute 0,5 m dypere, 4 911 over 0,5 m grunnere (det grunneste blant naborutene) |
| Skiver på hovedtråden | 75 017, 124 over 4 ms (0,17 %), lengst 242 ms | **28 268, 82 over 4 ms (0,29 %),** lengst 229 ms |
| Av dem i feltets fliser | | 10 av 3 177 |
| Av dem i lagene (én gang per flis på 50 km) | | 72 av 25 091 |
| Kontrollen som bare teller | 55 av 83 792 over 4 ms, lengst 50 ms | 19 av 26 984, lengst 12 ms |
| Kontrollen som bare lager søppel | | **264 av 24 304 over 4 ms (1,09 %),** lengst 23 ms |

**Kravet «hovedtråden aldri holdt over 4 ms» holder ikke bokstavelig, og målingen viser hvorfor.** Jonas 23.11.2026 (spørsmålsverktøyet; A «Fortsett å jage», B «Godta som målt», C «Start F2 nå»): **«Fortsett å jage».** Kravet står, og det endres først om målingen viser at resten er motorens egne pauser. Det som er funnet siden:

- **Dybdeoppslaget er ikke tregt i seg selv:** ved Tufjord, der ett oppslag tok 242 ms, tok 3 av 230 000 oppslag over 0,4 ms da stedet ble målt alene. Det som holdt, var mengden: 1 700 til 6 600 oppslag per flis, hvert med søppel motoren må rydde. Nå gjør workeren dem.
- **En jobb som bare lager søppel, har flere skiver over 4 ms enn kartet** (1,09 % mot 0,29 %), og opptil 23 ms. Skiver på 4 til 23 ms er altså på nivå med JavaScript-motorens egne pauser for rydding med denne strupingen.
- **Ni av kartets 28 268 skiver er lengre enn søppelkontrollens lengste.** De fire lengste (129 til 229 ms, i sorteringen av en flis på 50 km: skjærene, bryggene) gjentok seg ikke da de samme stedene ble målt alene på en fersk side (lengst 36 ms). De kom på en testside som hadde lastet kart for 32 steder langs hele kysten.
- **De lange oppholdene i hendelsesløkka** (9,5 s ved Smøla i første måling) gjentok seg heller ikke alene (1,4 s for hele bygget der, lengste opphold 9,5 ms).

**Jonas 23.11.2026, andre gang** (spørsmålsverktøyet, med tallene over; A «Skriv om kravet», B «Jag de ni videre», C «La det stå, start F2»): **«Skriv om kravet».** Det nye kravet: ingen skive av kartets arbeid er lengre enn den lengste i en jobb som bare lager søppel, med CPU-en strupet fire ganger og hvert sted målt på en fersk side. `farsjekk.py --felt` måler slik (en ny side per sted; `--samme-side` gir den gamle målingen), og steg 141 er ferdig når den er grønn. Grensa er ett sted i `farsjekk.py` og kan snus. Antallet skiver over 4 ms skrives fortsatt ut.

**Målt etter det nye kravet** (23.11.2026, 96 steder, 571 fliser, en fersk side per sted, CPU-en strupet fire ganger):

| | Kartets arbeid | Jobben som bare lager søppel | Jobben som bare teller |
|---|---|---|---|
| Skiver | 46 677 | 37 013 | 41 541 |
| Over 4 ms | 340 (0,73 %) | 238 (0,64 %) | 21 (0,05 %) |
| Lengste | **75 ms** (Bergen, lommene; så 52 og 42 ms i skjærene) | **118 ms** | 16 ms |

Kravet holder i denne målingen (75 ms mot 118 ms): `OK farsjekken, hovedtråden`. To ting må sies: (1) på en fersk side er det flere lange skiver enn på en side som har gått en stund (0,73 % mot 0,29 %), fordi motoren oversetter koden første gang den kjøres; (2) sammenligningen er mellom to lengste verdier og kan snu på et lite utvalg: en kjøring med bare sju steder ga 13,8 ms for kartet og 11,5 ms for søppeljobben, altså rød. Kartets skiver og søppeljobbens er av samme størrelse; ingen av dem er jevnt lengst. Feltets egne fliser sto for 118 av de 340, lagene (én gang per flis på 50 km) for 222.


### Båtenes høyde (`VESSELS.air`, valg 6)

Høyeste punkt i 3D-modellen over modellens vannlinja (`lod0` i `src/data/boat-*.b64`, lest med spillets egen dekoder og holdt mot konstanten i Blender-skriptet). Før: 0,35 × lengden, høyst 16 m (`obsAir`), som bare aluminiumsbåten og trebåten holdt seg under.

| Type | `air` (med pisker) | Hva som er øverst | Uten pisker | Før | Kilde i skriptet |
|---|---|---|---|---|---|
| skiff | 2,07 | lanterne på stake akter | 2,07 | 2,07 | `skiff59.py:685` |
| trebat | 2,09 | lanterne på stake ved ripa | 2,09 | 2,45 | `snekke23.py:800` |
| snekke | 3,90 | VHF-pisk på hardtoppen | 3,69 | 2,77 | `snekke26.py:766` |
| plastsjark | 5,70 | VHF-pisk på salingen | 5,06 | 3,31 | `plast31.py:707` |
| sjark | 8,61 | lanterne på formastens topp | 8,61 | 3,70 | `havsjark35.py:871` |
| hurtigsjark | 9,35 | to VHF-pisker på salingen | 8,76 | 3,85 | `hurtig11.py:815` |
| sjarkny | 7,27 | lanterne på mastetoppen | 7,27 | 3,85 | `hs11.py:1032` |
| breisjark | 8,43 | to pisker på formastens saling | 7,95 | 3,85 | `malo36.py:1148` |
| kyst15 | 9,41 | to pisker på salingen | 9,32 | 5,25 | `kyst15.py:974` |
| kyst21 | 10,56 | topplanterna på formasten | 10,56 | 7,35 | `kyst21.py:980` |
| ringnot38 | 20,85 | MF/HF-pisk fra kompassdekket | 18,52 | 13,49 | `ringnot38.py:1062` |
| autoliner | 23,00 | to pisker på råa på aktre mast | 22,70 | 15,89 | `al45.py:435` |
| snokrabbe | 22,25 | aktre topplanterne | 22,25 | 16,00 | `krabbe50.py:828` |
| bunntral | 24,30 | toppen av mastestanga | 24,30 | 16,00 | `tral60.py:470` |
| pelagisk | 22,15 | toppen av mastetårnet | 22,15 | 16,00 | `not75.py:394` |

Valgt: **med pisker,** det 3D tegner (ingenting tegnet skal gå gjennom et brudekke), pluss 1 m klaring (`FARB.airOver`). Kan snus ved å bytte tallene. En tom båt tegnes 0,06 m høyere enn modellens vannlinje, og en planende båt løftes inntil 0,16 m; klaringen dekker det. Med last ligger hun lavere. Kartet leser `air`; gammel Autonav (`obsAir`) er urørt til 141b, så i spillet er ingenting endret ennå. Masta på snekka og plastsjarken står i tabernakel i modellen; spillet legger den ikke ned.

### Bruene: kilden (valg 6)

Sjekket 23.11.2026 (dekning og lisens). Økta har begrenset nett: OSM-tallene, Geonorges katalog, NVDB Vegnett Pluss, Kystverkets WFS og kalibreringen er lest direkte; de «ekte» høydene fra leksikon og Den norske los er fra søkeutdrag og må leses i kilden når de føres inn.

| Kilde | Har | Dekning | Lisens | Avgjort |
|---|---|---|---|---|
| OpenStreetMap, `seamark:bridge:clearance_height` | seilingshøyde (og `_closed` for bevegelige) | 154 bruer, 147 ved kysten; tynt nord for 66° (17) | ODbL, kreditering som for sjømerkene; ligger alt i releasen `sjomerker-kilde` | **Valgt** for bruene som har den |
| NVDB Vegnett Pluss (Statens vegvesen, Geonorge) | vegdekkets høyde på hver brulenke (NN2000), ikke seilingshøyde | alle kjørbare veger | CC BY 4.0 | **Valgt** som regel for bruene uten verdi: dekkhøyde minus fratrekk |
| Håndført liste med kilde per rad | kjente bruer som mangler i OSM (Tromsøbrua, Sandnessundbrua, Sortlandsbrua, Hadselbrua, Sørsundbrua med flere) | noen titalls | per kilde | **Valgt,** hver rad leses i kilden |
| Kartverket, «Sjøkart – Maritim infrastruktur» | bruer med friseilingshøyde | best, nær full | nedlasting bare for Norge digitalt; WMS-en er åpen (CC BY 4.0), men å hente høyden bru for bru gjenskaper et begrenset datasett | **Forkastet** til Kartverket har sagt ja |
| ENC (S-57) | alt i sjøkartet | full | Primar, avtale | Forkastet |
| NVDB Bru (objekttype 60) | navn, type, lengde; felt for seilingshøyde ikke bekreftet | | NLOD | Forkastet (API-et var stengt herfra) |
| Wikidata P2793 | 9 av 18 kontrollbruer | noen titalls | CC0 | Bare til kontroll (avviker 1 til 4 m fra kartet) |
| Den norske los (OGC API) | høyder i fritekst, også småbruer (Straumen på Andørja 2,5 m) | ukjent | åpne data | Bare til håndlista |
| Kartverkets høydemodell | ingen verdier på brua over vann | | | Forkastet |

**Regelen for bruene uten verdi:** høyeste punkt på brulenkene minus et fratrekk for overbygning og høyeste astronomiske tidevann. Kalibrert mot 99 bruer med kjent seilingshøyde: fratrekk 2,7 m (dekk under 8 m), 3,0 m (8–16 m), 4,1 m (16–30 m), 4,2 m (over 30 m); middelfeil 2,2 m (median 1,3) mot 6,7 m (median 4,0) for dagens 3,6 % av lengden. Forbehold: fratrekkene er tilpasset de samme bruene de måles på, og fasiten er OSM-verdier av ujevn kvalitet. **«Under 60 m er en vegg» faller:** av 24 OSM-bruer under 60 m har 18 minst 3 m og 10 minst 5 m. Dekkhøydene gir rundt 5 m ved Marøyvegen (Bøvågen) og under 2 m ved Reksundveien; Hønebrua har 7,2 m dekk og 6 m oppgitt (Efs 1/2014, søkeutdrag).

**Vakt mot feil i kildene:** en oppgitt seilingshøyde over dekkhøyden minus 1 m er feil i en av dem (OSM har 45 m for Gisundbrua; dekket er 46,5 m og riktig høyde 41 m).

**Bygges i 141b** (`docs/planer/start/141b.md`): rørledningen, `obsBridge` og `obsAir` som leser dataene, 3D i samme høyde, krediteringen, og benken før og etter med tabellen over hvilke ruter og steder som stenges og åpnes for hvilken båt. Med ekte høyder er en sjark 8,6 m: den tabellen må Jonas se før det slås på.

### Det 3D tegner annerledes (oppgave 5 i steg 141)

| Ting | Status |
|---|---|
| Fjæra | I kartet som dybde, med 3D-ens tall. Holdt mot observatøren (6 103 berøringer). |
| Skjærene | 3D-ens form, hele foten (observatøren har omrisset i kjølens dybde; kartet er strengere). |
| Brygger, kaidekk, bryggeflater, flytebrygger | Slik 3D bygger dem; reglene er like spillets i 172 fliser. |
| **Moloer** | **Rettet (andre økt 23.11.2026).** 3D bygger steinen i vannskorpa 8 m ut fra linja (på omrisset av en molo kartlagt som flate) med skråning 1:1,4 ned til 6 m dyp (`MOLO`, `view3d/05-quays-breakwaters.js:317`); kartet og observatøren hadde 9 m og det nakne omrisset. Nå følger det dypgangen og vannstanden (`farbMoloR`): en båt som stikker 0,6 m, må 8,9 m ut ved middelvann, en som stikker 3,4 m, 12,8 m, og ingen lenger enn 16,4 m. I feltet er den tørre delen stengt for alle og skråningen dybde. Observatøren (`benk.js`) har samme form. |
| Kraftspenn over sjøen | Avgjort: ingen hindring. Laveste punkt er 30 m over sjøen (`VD_CLEAR`, `view3d/17d-vind.js:10`); høyeste båt er 24,3 m pluss 1 m. |
| **Marinaenes småbåter** (`view3d/17g-marina.js`) | **Rettet (andre økt), i kartet og i 3D.** 460 marinaer: 177 med flytebrygger (1 689 stykker, 67 km) og 283 med bøyer. Hvilke plasser som er tatt, skifter med årstiden, så kartet tar alle (`farbMarina`): ingen innen 9,6 m fra siden av ei flytebrygge i en marina (baugen inn, båter opptil 9 m), og en sirkel på 7 m rundt hver bøyeplass (10 m mellom, 14 m mellom rekkene) der det er vann og ikke en vei inn til et handelssted. Lista over marinaene er flyttet til kjernen (`MARINA` i `01c-vec.js`), så 3D og kartet leser den samme. **3D fulgte ikke reglene kartet må ha, og er rettet:** småbåter lå ved flytebrygger som ikke tegnes (tatt bort ved et handelssted), på bøyer i veien inn til en kai (Ålesund utstyrsbutikk ligger inne i en bøyemarina) og inne under trebryggene. Nå hopper `marinaBuild` over dem, og bøyene er for marinaer uten bryggestykker som kan ta båter. Bilder før og etter i begge formater, og ett `ask_gemini`-kall: før lå det småbåter rett foran butikkaia, etter er vannet der fritt og resten av havna som før; den pekte på båtene under trebrygga, som så ble rettet. Observatøren har ikke småbåtene. |
| **Kaimodulene** (`view3d/22-docks-air.js` `quayMod`) | **Gjennomgått (andre økt).** 3D bygger en kai fra land ut til båten der hun ligger: ved kaiplassene rederiet holder, der spillerens båt ligger nå, og ved havnenes egne båter. Der en båt ligger, står kaia mellom henne og land, og hun er i kartet som fartøy som ligger stille. Kaia ved en kaiplass rederiet holder, står også mens båten er ute: den er nå en ting i kartet (leses fra `S.havn` uten å skrive i lagringen). |
| Båtens egen kaiplass | En båt som ligger inntil sin egen kai, berører kaias vegg i kartet. Planleggeren og styringen (F2, F3) må ha regelen benken har: det hun lå inntil da hun kastet loss, er ikke et treff. |

## Planleggeren (F2, steg 142, pågår 26.11.2026)

Jonas: «Kjør på med steg 142». Koden: `src/js/core/17b-bane.js` (banen) og `17c-plan.js` (søket og kontrollen); systemdokumentet `docs/systemer/autonav.md` 4.12y sier hva hver del gjør. Ingenting i spillet kaller dette ennå: bare benken (`tools/autonav/benk.py --autonav ny --motor bakgrunn`). Gammel Autonav er urørt.

### Det som er bygget

- **Banen:** rette stykker og buer hun kan svinge, fart etter stopplengden (også ut fra kai), fartsgrense per strekk, skroget sveipt langs hvert stykke med `farbSweep`, og minuttsteget som følger banen etter klokka (`baneSail`, ett kall i `sail()`). Planen lagrer bare punktene og en kort oppskrift (`b2`); banen bygges ved behov.
- **Søket:** A* på feltets fliser i en worker, med to rutestørrelser på ett gitter (2 m ved endene og der det er trangt, 4 m ellers), styrt av avstanden over sjøkartets 50 m-ruter. Kostnaden er tiden: lengden, mer nær land der det er plass, mer der hun må gå sakte over grunt vann.
- **Kontrollen:** veien blir bane og sveipes på geometrien ved laveste vann, med marginene fra valg 4. Buer strammes, farten senkes over grunt vann, og det som fortsatt tar borti, stenges før et nytt søk. Uten bane sier svaret hvorfor og hvor.
- **Benken:** `--autonav ny` planlegger med `planBane` og seiler bakgrunnsturen langs banen.

### Det benken viser (runde 6, 24.11.2026, `docs/planer/autonav-benk/ny-steg142/turer.jsonl`)

332 av rundt 372 linjer (kjøringen ble stoppet der; 93 strekninger, alle unntatt kategorien `rute`), bakgrunnsturen, uten CPU-strupingen. Mot grunnlinja (`grunnlinje2`, bakgrunn: 97 turer med treff, 153 treff):

| | Ny (delvis) | Kravet |
|---|---|---|
| Turer seilt | 224 | |
| Turer med treff | 11 (16 treff: 9 fartøy som ligger stille, 3 flytebrygge, 3 fjære, 1 land) | 0 |
| Uten bane der fasiten har vei | 46 (20 «søket ble for stort», 12 «for grunt», 8 «brua er for lav», 5 «for trangt», 1 «land») | 0 |
| Lengde mot fasiten, median | 1,5 % over | høyst 5 % |
| Baner over 15 % lenger enn fasiten | 8 (sund-bolandet, sund-urangsvag, stamsund, smola-vest-ut) | ingen |
| Planleggingstid, ustrupet, maskinen opptatt | median 0,6 s, p90 2,8 s, lengst 9,7 s | under 1 s strupet fire ganger (ikke målt) |
| Seilt tid mot banens tid | median 1,8 ganger | innen 2 % |

Tallene er fra en maskin som kjørte tre benkdeler samtidig, så tidene er ikke målinger etter kravet. Treffene og banene er ikke påvirket av det.

### Det som står igjen i steget

1. **«Søket ble for stort» (20): funnet og rettet til 4** (24.11.2026, Jonas: «Kjør på med punkt 1»). Tre grunner, alle ved bruer:
   - *Båtens høyde.* Kartet ga båtens ekte høyde med antenner (sjarken 8,6 m), mens bruene har høydene fra den gamle regelen. Planleggeren bruker nå høyden spillet seiler etter i dag (0,35 av lengden), `planBoat` i `17c-plan.js`.
   - *Tidevannet.* Kartet måler brudekket fra høyeste astronomiske tidevann; spillets regel gjør ikke det. Høyeste tidevann trekkes fra båtens høyde til 141b er inne. **Begge deler snus med `PLAN.realAir` når bruene har ekte høyder (steg 141b)**: da gjelder ekte høyde og høyeste tidevann.
   - *Sjøkartets ruter ser ikke en lav bru eller en smal fylling.* Avstanden til målet pekte rett gjennom, og søket fylte vannet på denne siden til taket. Etter et søk uten vei får sjøkartets ruter nå vite hvor søket har vært og er ferdig (`learn`), avstanden regnes på nytt, og et større utsnitt hentes når veien rundt ligger utenfor det første. Hønebrua med kyst21: 3,99 nm mot fasitens 3,98.
   - Benken på de 39 strekningene som hadde feil (`ny-steg142/turer-39-etter-punkt1.jsonl`): turer 79 → 90, uten bane der fasiten har vei 46 → 32, «for stort» 20 → 4. De fire som står igjen: bru-storvalen og reine med kyst21 (brua er noen centimeter for lav etter avrunding i feltet, og det finnes ingen vei rundt), sund-akkarfjord og sund-rosvik med skiff (ikke sett på). Et søk som gir opp, bruker fortsatt 3–18 s.
2. **«For grunt», «brua er for lav» og «for trangt» (27 steder, og ett «land»): 12 rettet i kartet og planleggeren, 5 gravd, 1 var benkens egen feil, og i andre økt 4 til rettet i planleggeren; 6 står igjen, se «Resten av punkt 2»** (26.11.2026, Jonas: «Kjør på med neste steg»). Årsaken per klasse står i «Stedene uten bane» under.
3. **Treffene: tatt 26.11.2026 (tredje økt), se «Punkt 3» under.** Opprinnelig (14 turer, 26.11.2026): fartøy som ligger stille like utenfor regelen for egen kaiplass (11 treff), flytebrygge (4), land og fjære ved sund-urangsvag. To er nye etter punkt 2 og ikke sett på: myre-sto med ringnoteren (brygge 73 m fra kaia på Stø; havna er nå åpen for henne, så veien er en annen) og sund-hvaler med sjarken (over tegnet fjære 115 m fra enden; banen selv er fri for fjære i observatørens øyne når den spørres stilling for stilling, så det er sveipet mellom minuttene som bør ses på).
4. **Omveiene (8 baner):** der det trange løpet ikke er på veien det første søket (bare det faste stenger) finner. **Påbegynt 26.11.2026:** to av tre var fasitens feil (den gikk gjennom fjæra; rettet, se «Punkt 3»). Stamsund med skiffen står igjen: 1,25 ganger fasiten fordi feltet (det grunneste vannet innen 3 m) stenger vann like utenfor fjæra som geometrien har nok av, og det andre søket går bare når det første ikke finner vei.
5. **Ankomsttiden:** `sailV` har 5 knop i havn, fartsgrenser og akselerasjon per minutt som banens profil ikke kjenner. Banen må ta dem inn, eller `sail()` følge banens fart.
6. **Planleggingstiden** målt etter kravet (strupet fire ganger, stille maskin, `farsjekk.py --felt`-måten for skivene). Trolig trengs 8 m-ruter på åpne strekk.
7. **Ikke begynt:** havnesøket med kurs (G2: rygge ut, snu), flagget `#autonav2` i spillet (`planOn()` finnes, ingenting kaller den), tegnede ruter rettet ved «Kast loss» med logglinje, rennene, strekningen forbi havvind ved Karmøy.
8. **Fra den uavhengige kontrollen, ikke rettet:** laveste vann regnes fra nå, ikke fra når en senere etappe seiles; `planInto` flytter ikke `pl.unsafe`; en vending over 172° gir en bue som ikke tangerer neste strekk; buer strammes ned til halve bredden (en manøver, ikke en sving: F3 må behandle dem slik); minuttsteget langs banen viker ikke for andre fartøy og brenner diesel etter minuttets fart.

### Stedene uten bane (punkt 2, 26.11.2026)

27 steder hadde ingen bane der fasiten har vei, med årsaken «for grunt», «brua er for lav» eller «for trangt» (og lindesnes med skiffen: «land»). Årsaken er funnet med `tools/autonav/hvorfor.py`: fasitens vei gått 2 m om gangen mot feltet og geometrien, og et bilde av feltet rundt stedet planleggeren peker på. Tre klasser:

**A. Feil i kartet og planleggeren (12 steder, alle rettet, alle har bane nå).** På åtte av dem feilet kontrollen på samme sted sju ganger på rad.

| Feil | Steder | Rettet |
|---|---|---|
| En lommeveggs berøring ble meldt i veggens ende (35 og 59 m fra båten), så regelen for egen kaiplass tok den ikke, og stengingen rundt den endret ingenting | senjahopen-ut sjark, sandshamn-verft autoliner, finnsnes-botnhamn sjark | `farbWallTouch`: berøringen er der hun er |
| Regelen for egen plass gjaldt ikke en grunnberøring i et sveip over åpent vann | sund-bolandet, sund-hvaler og bru-honebrua pelagisk, sund-stamsund kyst21 | `farbSweep` tar `opt.skip` også der |
| Vannet var rundet til dm i feltet, og planleggeren la kartets 3 cm og squat oppå dypgang + 0,5 m. Havnene er mudret til nøyaktig største dypgang + 0,5 m (4,35 m): feltet hadde 4,3 og kravet var 4,4 | tufjord-ut autoliner (og alle havner for de dypeste båtene) | Feltet i trinn på 5 cm; `planNeeds`, `planKeel`, `planSquat` |
| Kartet hadde fjære tvers over gropa 3D graver foran naustet | tufjord-naust og oksvoll-vallersund-naust skiff | `farbSitePit` i geometrien, feltet og observatøren |
| Et knekk på 6 m over 8 m forbi et brukar: et skip på 75 m snudde 45° på stedet og feide baugen 26 m til siden. Stengingen ble lagt rundt berøringen, 30 m fra veien | bru-karmsund og bru-maroyvegen pelagisk | `gentle` (hjørnene trekkes fra hverandre), `planBlockOf` (samme berøring igjen: der hun sto) |

I tillegg sa svaret «brua er for lav» ved Træna, Lindesnes og Øksfjord, der det ikke er bru: vann under siden hennes som stengte ei rute, ble tatt for et dekke. Rettet (`sideOk` i `cause`).

**Avgjort i denne klassen, kan snus:** i 3 knop og saktere regnes squat som ingenting (under 7 cm for alle båtene), og kartets 3 cm legges ikke oppå de 0,5 m. Ellers er havnene stengt for båtene de er mudret for. Valg 4 sier «dypgang + squat + 0,5 m»; alternativet er å mudre havnene 10 cm dypere (`HARB_DRAFT` i `07-harbours.js`, som er kjernemekanikk og endrer spillet i dag). Snus i `planSquat` (én linje).

**B. Ekte grunt slik 3D tegner det (13 steder): renne etter valg 5.** Fjæra går 13,5 m ut fra kystlinja og er for grunn for alle båtene ved laveste lavvann i nord (bunnen ligger 2,5 m under middelvann ytterst, sjøkartnull 1,4 m under). Et løp smalere enn rundt 27 m pluss båten er derfor stengt for alle, og fasiten ser ikke fjæra.

| Sted | Båter | Hva | Status |
|---|---|---|---|
| Træna (mottaket) | skiff, sjark, kyst21 | Løpet ut av havna er smalere enn fjæra på de to sidene | **Gravd:** 258 m, 19,2 m bred, 4,2 m dyp (for kyst21). Alle tre har bane |
| Ålesund verft | skiff, sjark | Fjæra over munningen av verftsbassenget | **Gravd:** 89 m, 16,2 m bred, 2,4 m dyp (for sjark). Begge har bane |
| Ålesund verft | kyst21 | Munningen er for trang for henne (rundt 14 m); fasiten går en annen vei ut (5,1 nm) | Ikke gravd: ikke sett på hvor hennes vei går |
| Øksfjord | skiff, sjark | Innløpet mellom moloens hode og land: moloens steinfot (8,9 m ut for skiffen) og fjæra lar under 8 m vann stå igjen | Ikke gravd: gravingen ser moloens fot som vann i søket og som stein i kontrollen, og finner ingen vei. Verktøyet må holde foten stengt i søket |
| Lindesnes | skiff, sjark, kyst21 | Ei rekke bryggestykker på tvers av bassengets munning med et gap på rundt 19 m; fjære langs dem | Ikke gravd: «land i veien» også når vannet ses bort fra. Ikke funnet hva som stenger gapet |
| Sandshamn verft | pelagisk (øst og vest) | Bassenget ligger i vann grunnere enn 8 m; fasiten har vei fordi den ikke spør vannet innen 1,5 båtlengder (112 m) av endene | Ikke gravd: gravingen gir «for grunt» ved starten. Ikke funnet hvorfor |

Rennene lages av `tools/autonav/renner.py` (stedene i `renner-steder.json`) og ligger i `src/data/renner.json`. Hvor det graves, er planleggerens eget svar: søket går der minst må graves (`planDig`). **3D graver dem ikke ennå** (`docs/spill-dette/142.md`), og observatøren ser som 3D: de fem turene gjennom rennene står med «over tegnet fjære» på benken til 3D har gravd.

**C. Benkens egne (3 steder).** sund-seloy med pelagisk: startpunktet ligger på 3 m vann, og fasiten «hadde vei» fordi den ikke spurte vannet nær enden. Rettet: en ende som er et punkt på sjøen, har ingen kaiplass, så vannet og klaringen gjelder der også. urangsvag-bremnes (sjark, kyst21): fasiten har vei bare på 20 m-ruter (vinduet blir stort når ruta mangler), der et løp på under 20 m slipper gjennom; på 5 m-ruter har den ingen. Ikke rettet: fasiten bør ikke stoles på over 5 m-ruter, og de to står fortsatt som «uten bane der fasiten har vei».

### Benken etter punkt 2 (26.11.2026, `docs/planer/autonav-benk/ny-steg142-punkt2/turer.jsonl`)

Hele lista: 93 strekninger (alle unntatt kategorien `rute`), 321 linjer og 11 der stedet ikke tar båten, bakgrunnsturen, uten CPU-strupingen, tre deler samtidig.

| | Runde 6 (delvis) | Etter punkt 1 (39 strekninger) | Nå (hele lista) | Kravet |
|---|---|---|---|---|
| Turer seilt | 224 | | 262 | |
| Turer med treff | 11 | | 14 (18 treff: 11 fartøy som ligger stille, 4 flytebrygge, 2 land, 1 brygge) | 0 |
| Turer over tegnet fjære | (3 treff) | | 8 (5 i rennene 3D ikke har gravd, 2 sund-urangsvag, 1 sund-hvaler) | 0 |
| Uten bane der fasiten har vei | 46 | 32 | 14 (8 «for grunt», 2 «for trangt», 4 «søket ble for stort») | 0 |
| Lengde mot fasiten, median | 1,5 % over | | 1,4 % over | høyst 5 % |
| Baner over 15 % lenger enn fasiten | 8 | | 13 (smola-vest-ut, sund-urangsvag, bru-maroyvegen, bru-reksund, stamsund, sund-bolandet) | ingen |
| Planleggingstid, ustrupet, maskinen opptatt | median 0,6 s, p90 2,8 s | | median 0,7 s, p90 3,7 s, lengst 29,8 s | under 1 s strupet (ikke målt) |
| Seilt tid mot banens tid | median 1,8 ganger | | median 1,9 ganger | innen 2 % |

Farsjekken etter endringene i kartet (26.11.2026, langs denne kjøringens ruter): 0 stillinger og 0 sveip der observatøren ser en berøring og kartet sier fritt (25 000 stillinger), bassengene 0 av 22 944, feltet aldri lenger unna enn geometrien. Skivemålingen (`--felt`) er rød og grønn om hverandre på øktas maskin, også for koden fra før økta (12,3 mot 10,9 ms rød, 7,9 mot 10,2 grønn; den nye 10,1 mot 9,4 og én gang 31 ms i lagene under): den sier ingenting sikkert her og må tas på en stille maskin (punkt 6).

De 14 uten bane: «for stort» reine og bru-storvalen kyst21 (punkt 1), sund-akkarfjord og sund-rosvik skiff (ikke sett på); «for grunt» og «for trangt» er klasse B og C over (Sandshamn verft pelagisk to, Øksfjord to, Lindesnes tre, Ålesund verft kyst21; urangsvag-bremnes to). Omveiene er flere fordi flere steder har bane (bru-maroyvegen, sund-bolandet): punkt 4. De to nye treffene står i punkt 3.

### Resten av punkt 2 (26.11.2026, andre økt samme dag; Jonas: «fortsett»)

De åtte stedene i klasse B som sto uten renne, og de to i C, sett på en gang til. Tre av dem var ikke grunt vann:

- **Feltet stengte vann geometrien har nok av** (Øksfjord med skiffen, Sandshamn verft med pelagisk, sund-akkarfjord og sund-rosvik med skiffen). Gravingen fant en vei der ingenting måtte graves: feltets vann er det grunneste innen halvannen rute, og et bredt skrog spør rutene til siden også, så et løp med nok vann for henne kan være stengt i feltet. Rettet: sier søket «for grunt» eller «for trangt», går det én gang til der vannet koster i stedet for å stenge og avstanden er uten halve ruta, og kontrollen på geometrien avgjør (`opt.soft` i `planBane`). Alle fire har bane nå.
- **Moloens fot er stein, ikke fjære.** Feltet har fått et eget lag for den (`m`), og gravingen går aldri gjennom den. Øksfjord med sjarken har derfor ingen vei: mellom moloens fot i hennes kjøldybde og land er det for trangt, også med fjæra gravd bort.
- **Lindesnes er stengt av ei hårtynn landstripe i kystdataene** (under 2 m bred, 60 m lang, tvers over bassengets munning ved 58,0411° N 7,152° Ø). Fasiten på 5 m-ruter slipper gjennom den; kartet, observatøren og spillets `isLand` har den som land. Det er ikke noe å grave: stripa må rettes i kartdataene, eller havna har ingen vei ut.
- **Ålesund verft med kyst21:** munningen er for trang for henne med marginene (halve bredden + 2 m til hver side), også uten feltets avrunding.

**Benken, de 26 strekningene som manglet bane kjørt på nytt og slått sammen med resten** (`docs/planer/autonav-benk/ny-steg142-punkt2b/turer.jsonl`): 264 turer seilt, 12 turer med treff (14 treff), **uten bane der fasiten har vei 14 → 8**: Lindesnes tre (landstripa), Øksfjord sjark (moloens fot), Ålesund verft kyst21 (for trangt), Sandshamn verft vest med pelagisk (ikke sett på: østsiden har bane nå), og reine og bru-storvalen med kyst21 («for stort», punkt 1). To turer mistet banen: skiffen til og fra Urangsvåg utstyrsbutikk (urangsvag-inn, urangsvag-bremnes). Banen de hadde, gikk borti et fartøy som ligger stille og ei flytebrygge; nå stenges fartøyet, og søket etterpå blir for stort. Hører til punkt 3. Et søk som gir opp, tar lengre tid enn før (median 5,5 s, lengst 40 s), fordi det går to ganger: punkt 6.

**Valg 8 (Jonas 26.11.2026, i spørsmålsverktøyet): «Rett kartet per sted».** Der stein eller land står i veien og renne ikke hjelper, rettes kartet, så stedene tar båtene de tar i dag: landstripa ved Lindesnes tas ut av kystdataene, og ved Øksfjord og Ålesund verft flyttes moloen eller munningen utvides i havnedataene. Forkastet: «Stedet tar ikke båten» (Øksfjord bare skiff, Ålesund verft opp til sjark) og «Mindre margin i havn» (1 m til siden de siste 100 m; ville endret valg 4 for alle havner). Ikke bygget ennå: det er neste i steget, før punkt 3. Kystdataene lages av kartrørledningen (`tools/map/`, releasen `kart-N`), havnedataene av `tools/harbour/`; 3D, observatøren og kartet leser de samme dataene, så rettingen gjelder alle tre.

### Valg 8 bygd (26.11.2026, tredje økt; Jonas: «Kjør på med neste steg»)

- **Lindesnes: ikke ei landstripe i dataene, men en feil i spillets kystoppslag.** `coastQuery` (`01d-coast.js`, og kopien i feltets worker) telte veien ned langs rutas venstre side halvåpen, mens veien på tvers teller radens egne punkter som passert. Et punkt på nøyaktig samme meter-rad som en vannrett kystkant ble da land helt bort til neste kant: en linje uten tykkelse, 60 m tvers over munningen. Feltets ruter på 2 m har midten på hele meter og traff den; fasiten (5 m) og observatøren gjorde det sjelden. Rettet i kjernen med enhetstest (`kystlinje.test.mjs`, sett rød). Stikkprøve på 1 km² hele meter: Kristiansand hadde 74 slike punkter, Bodø, Tromsø og Hammerfest 0. Etterpå sto bare fjæra i munningen igjen for sjark og kyst21: gravd (`renner.json`, 85 m, 19,2 m bred, 4,2 m dyp). Alle tre båtene har bane (2,6 nm).
- **Øksfjord: moloen 22 m kortere** (`tools/map/rett.json`, `rett.py`: kuttet i `coast2` og i vec-pakkenes molo-linje; `game.py` tar det med når kysten settes sammen, også i utrullingen, `chart.py` i neste release). Med 12 m sto moloens fot og fjæra på landsiden fortsatt for nær hverandre (`planDig` fant ingen vei). Med 22 m har skiff, sjark og kyst21 bane (0,41 nm) uten renne.
- **Ålesund verft med kyst21: ikke løst, stedet satt tilbake slik det var.** To forsøk: (1) verftet 25 m inn langs sin egen kai (`tools/steder/rett.py`): kyst21 fikk bane (5,23 nm), men 3D tegnet en blek flate (11 × 26 m) ute i bassenget rett ut for hovedplassen, der kystdataene har land som havnelomma gjør til vann (Gemini: «ser ut som en feil»); årsaken i 3D er ikke funnet. (2) Land tatt bort på sørsiden av munningen (`rett.py` `land`, 30 × 90 m): munningen ble bred nok, men søket for kyst21 sto fortsatt fast («for trangt» ved den nye strandkanten), også med fjæra gravd. Siden den nye planleggeren ikke brukes i spillet og gammel Autonav tar kyst21 fra verftet i dag, ble ingen av dem stående. Neste forsøk: finne hva 3D tegner der (flyttingen er den som virket for planleggeren), eller hvorfor søket står fast etter kuttet.
- **Gammel Autonav** (`tests/allesteder.py`, de tre stedene, kyst21, laveste lavvann): likt før og etter, alt OK.
- **`hvorfor.py`** regnet feltets vann i dm etter at feltet gikk over til trinn på 5 cm: «grunt» og det brune i bildene var feil. Rettet.

### Punkt 3: treffene (26.11.2026, tredje økt)

Hver tur med treff er kjørt på nytt med en sonde som lister fartøyene som ligger stille nær banen i det planleggingen skjer, seiler bakgrunnsturen, og måler hvor langt hvert treff ligger fra banen. Fire klasser:

| Klasse | Turer | Hva | Gjort |
|---|---|---|---|
| Planleggerens feil: et fartøy som ligger stille, stengt som en sirkel | urangsvag-bremnes, urangsvag-inn, bremnes-urangsvag (skiff) | Sirkelen rundt midten med radius lik halve diagonalen stengte 15 m til siden og skiffens eneste vei forbi en båt langs flytebrygga | Stengt som hennes egen boks med marginene (`planBlockOf`, enhetstest sett rød). Fasiten har heller ingen vei der når båten ligger der: planleggeren sier nå «et fartøy som ligger stille, stenger veien» i stedet for «brua er for lav» |
| Planleggerens feil: egen kaiplass regnet etter fartøyets nærmeste punkt | sandshamn-inn (autoliner), samme klasse som Senjahopen | Djupvær (75 m) med midten 97 m fra kaia ble tatt for egen kaiplass; observatøren regner etter midten | `planSkip`: et fartøy etter midten (enhetstest sett rød) |
| Fartøyet var ikke der da planen ble lagt | bremnes-urangsvag skiff (Havbris utenfor AIS-rekkevidden fra Bremnes, 6 km), gutvik-ut (ferja har flyttet seg) | Planleggeren kjenner bare fartøy som ligger stille innen AIS-rekkevidde når den planlegger | Hører til vakta i F3 og ny planlegging ved ankomst (som planen sier) |
| Bakgrunnsturen forlater banen ved endene | myre-sto (ringnoteren, 38 m fra banen), urangsvag-bremnes ut (39–43 m), sund-hvaler (sjarken driver i 0 knop etter enden) | Banen ender i havnas punkt; `arrive()` setter båten ved kaiplassen og observatøren sveiper det hoppet over brygga. Ved et endepunkt på sjøen ligger båten etterpå og driver | Havnesøket med kurs (G2, punkt 7): banen skal ende og begynne ved kaiplassen. Senjahopen og Breivikbotn hadde ingen treff i sonden |

**Fasiten ser fjæra** (benk.js `fasit`): den spurte bare sjøkartet og gikk gjennom fjæra der observatøren teller treff; nå tar den vannet over fjæra som observatøren (`shoreGround`). smola-vest-ut med skiffen 1,57 → 1,00 ganger fasiten, sund-bolandet 1,21 → 1,01. Kjøringen under gikk med den gamle fasiten (den startet før rettingen).

### Benken etter valg 8 og punkt 3 (26.11.2026, `docs/planer/autonav-benk/ny-steg142-punkt3/turer.jsonl`)

Hele lista (93 strekninger, 321 linjer, 11 der stedet ikke tar båten), bakgrunnsturen, uten CPU-strupingen, tre deler samtidig. Bygget hadde boksen for fartøy og ordene for dem, men ikke `planSkip` og ikke fasiten som ser fjæra (de kom mens den gikk). Strekningene med treff og omveier er kjørt på nytt med dagens bygg (`ny-steg142-punkt3-treff/turer.jsonl`, 41 linjer).

| | Etter punkt 2 (`punkt2b`) | Nå (hele lista) | Kravet |
|---|---|---|---|
| Turer seilt | 264 | 271 | |
| Turer med treff | 12 (14 treff) | 14 (18 treff: 11 fartøy som ligger stille, 4 flytebrygge, 2 land, 1 brygge) | 0 |
| Turer over tegnet fjære | 8 | 10 (8 i rennene 3D ikke har gravd: Træna, Ålesund verft, Lindesnes; 2 sund-urangsvag; sund-hvaler) | 0 |
| Uten bane der fasiten har vei | 8 | 4 (Ålesund verft kyst21, reine og bru-storvalen kyst21 «for stort», Sandshamn verft vest pelagisk) | 0 |
| Lengde mot fasiten, median | 1,4 % over | 1 % over (p90 5 %) | høyst 5 % |
| Baner over 15 % lenger enn fasiten | 13 | 13 med den gamle fasiten; Smøla og Bolandet er 1,00–1,02 med den nye, Stamsund 1,25 | ingen |
| Planleggingstid, ustrupet, maskinen opptatt | median 0,97 s, p90 6,7 s | median 1,2 s, p90 8,3 s, lengst 65 s | under 1 s strupet (ikke målt) |

**Treffene med dagens bygg** (`punkt3-treff`): Sandshamn-inn med autolineren har ingen (`planSkip`). Det som står igjen: **Senjahopen ut** med skiff, sjark og kyst21, på banen i 5 knop, 262 m fra kaia, mot Nordglimt I (75 m) og Havtrost (60 m) ved kai, er ikke forklart (sonden på en annen klokke fant ingen treff, og planleggeren stengte fartøyet der); ellers bare klassene i «Punkt 3» som hører til havnesøket (G2: myre-sto, urangsvag-inn og breivikbotn i 0 knop ved enden) og vakta (F3: gutvik-ut, ferja har flyttet seg), og sund-hvaler (driver etter enden).

**Farsjekken** langs kjøringens ruter (tre deler): 0 stillinger og 0 sveip der observatøren ser en berøring og kartet sier fritt, av 29 070 stillinger og 3 300 sveip; 7 lå i rennene 3D ikke har gravd (telles nå for seg, `renne`). Bassengene (`--basseng`): 0 av 22 944. Gammel Autonav (`tests/allesteder.py`, de tre stedene i valg 8): likt før og etter.

### Fjerde økt (27.11.2026; Jonas: «Start neste økt»)

**Punkt 4, omveiene: bygd.** Det andre søket (`opt.soft`) prøves nå også når banen er en tydelig omvei, og den korteste banen som består kontrollen, tas.

- *Målet for «omvei» uten fasit:* det første søket begynner med et forsøk der bare det faste stenger (land, en for lav bru). Lengden av den veien, trukket rett, er `h0`, og `planOmvei` slår til når banen er over 1,1 ganger `h0` og 80 m til. Sjøkartets grove avstand (100 m-ruter) ble prøvd først og forkastet: den slo til på de fleste turene (banen 1,2–5 ganger den), og hver av dem ble søkt to ganger.
- *Taket:* det andre søket ser på høyst 30 000 ruter pluss tre ganger det første søket og stenger og søker på nytt høyst tre ganger. Smøla nord (der den første veien er den korteste og målet slår til fordi fjæra ikke er «fast») gikk fra 31–35 s til 13–19 s med taket.
- *To feil i det andre søket, funnet på Stamsund med kyst21* (1,23 ganger fasiten også etter det over): (1) de grove rutene langs sundet ble aldri gjort fine, fordi forfiningen bare så etter ruter som var stengt, og i det andre søket koster grunt vann i stedet for å stenge; sundet kostet 24 ganger lengden sin og omveien vant. (2) Vannet til siden ble ikke spurt i det hele tatt, så et skrog på 7,2 m ble sendt med siden over fjæra; kontrollen stengte stedet, og søket kom tilbake med det samme noen meter bortenfor. Nå gjøres rutene fine også der vannet bare koster, og ringen til siden er én rute nærmere enn i det første søket.
- *Fasiten var for snill mot brede båter:* den spurte fjæra bare under kjøllinja. For kyst21 ved Stamsund gikk den med siden over fjæra observatøren teller treff på. Nå spør den åtte punkter en halv bredde og marginen ut. Med 5 m-ruter er den da noen steder strengere enn planleggerens kontroll på geometrien (Stamsund med sjarken: banen 0,82 ganger fasiten), så fasiten er ikke lenger en sikker nedre grense for de brede.
- *Strekningene som var over 15 %:* Stamsund skiff og sjark 1,25 → 1,00 og 0,82; kyst21 1,23 → 1,00 (fasiten ble lengre: sundet er for trangt for henne med marginen); Urangsvåg-sundet kyst21 og pelagisk 1,23 og 1,43 → 0,97 og 1,04; Marøyvegen pelagisk 1,38 → 1,01; Smøla vest, Bolandet og Reksund var fasitens feil fra før (1,00–1,02). Alle under 1,10.

**Punkt: Senjahopen ut, forklart og rettet.** Fem fartøy ligger i samme punkt 262 m fra kaia (Nordglimt I 75 m, Havtrost 60 m og tre småbåter). `fixBoats` holder lista over fartøy som ligger stille, for spillminuttet, og lista er dem innen AIS-rekkevidde av der hun var da den ble laget. Benken stiller klokka tilbake til samme minutt for hver tur, så planen ved Senjahopen fikk fartøyene rundt strekningen før. Sett med en sonde: Stamsund planlagt først i samme side ga 0 stengt, banen 7 m fra midten av Nordglimt I og de to treffene fra benken; alene ga den ett stengt og ingen treff. `planFresh()` kaster lista når en plan lages. Klassen «fartøyet var ikke der da planen ble lagt» i punkt 3 var trolig delvis denne feilen (Bremnes–Urangsvåg).

**Det den ferske lista viste:**
- *Værøy verft:* ti småbåter ligger fortøyd rundt verftet, og én på bøye midt i bassengets munning (30 m bred). Svingsirkelen hennes (lengden og 3 m) stengte verftet for alle båtene. Kartet regner nå en bøyebåt som skroget der hun ligger (`farbBoats`), som observatøren; `FARB.swing` snur det. Alle tre har bane, 0 treff. **Valgt uten Jonas, kan snus:** at hun svinger når vinden snur, er vaktas sak i F3.
- *Urangsvåg utstyrsbutikk:* ingen av båtene har bane inn eller ut (urangsvag-inn, urangsvag-bremnes, bremnes-urangsvag) når fartøyene ved flytebrygga er med; fasiten, som ikke ser fartøy, har heller ingen på 5 m-ruter. Banene de hadde før, gikk forbi fartøy planleggeren ikke hadde i lista.

**Ålesund verft med kyst21: løst med forsøk (a), verftet 25 m inn langs kaia.** Den bleke flata i bassenget var ikke terreng og ikke en ting: bare sjøshaderen malte den (flata forsvant når sjøens tegnekall ble hoppet over, og det lå ingenting blekt under), strandteksturen og terrenget var dypt vann der. Årsaken var sjøens grunne-tekstur (`groundStep` i `view3d/17-draw.js`), som bygges av 25 m-landmasken uten å kjenne havnelommene: der masken har land inne i bassenget, var dybden 0 og sjøen tegnet brenning. En rute i en havnelomme er nå vann der også. Pikselen midt i flata gikk fra (91, 114, 134) til (10, 45, 75), som vannet rundt. Bilder før og etter i begge formater: `docs/okter/2026-11-27-142/`. Gemini (ett kall som svarte; det første fikk tidsavbrudd): flata er borte i alle etterbildene, ingen ny sprekk mellom blokka og land; den pekte på en liten grå bit i vannkanten ved blokkas venstre ende som ikke er i førbildene (ikke sett på, står i `docs/spill-dette/142.md`) og at landfestet er smalere. Benken: kyst21 5,23 nm, 0 treff.

**Havnesøket med kurs (G2): prøvd det enkle, ikke bygd.** `planEnd` gir kaiplassen fra `berthPose`, og benken kan planlegge mellom kaiplassene (`BK.berthEnds`). Uten søket med kurs kommer banen inn mot kaia fra den veien den kom, skroget sveiper kaia, og det ble «kai»-treff i begge ender ved Sandshamn, Ålesund verft, Husøy, Træna og Breivikbotn, der det ikke var noen. Slått av; treffene i 0 knop ved endene (myre-sto med ringnoteren, sund-urangsvag) står til G2 er bygd.

**Benken på hele lista** (`docs/planer/autonav-benk/ny-steg142-punkt4/turer.jsonl`; 93 strekninger, 332 linjer, 11 der stedet ikke tar båten, bakgrunnsturen, uten CPU-strupingen, tre deler samtidig; Sandshamn verft, Øksfjord og Gamvik kjørt på nytt etter den siste rettingen og slått inn):

| | Etter punkt 3 | Nå | Kravet |
|---|---|---|---|
| Turer seilt | 271 | 266 | |
| Turer med treff | 14 (18 treff) | 4 (4 treff: 3 land i 0 knop 17–39 m fra enden ved sund-urangsvag, 1 brygge 73 m fra kaia på Stø med ringnoteren; alle hører til havnesøket med kurs) | 0 |
| Turer over tegnet fjære | 10 | 10 (6 i rennene 3D ikke har gravd: Træna, Lindesnes, Ålesund verft med sjarken; 3 sund-urangsvag i 0 knop ved enden; sund-hvaler, som driver etter enden) | 0 |
| Uten bane der fasiten har vei | 4 | 6 (Gamvik sjark, kyst21 og autoliner: et fartøy ligger i havnas munning; Sandshamn verft vest pelagisk; reine og bru-storvalen kyst21 «for stort») | 0 |
| Uten bane, fasiten heller ikke | | 48 linjer på 21 strekninger (de tre til og fra Urangsvåg utstyrsbutikk er nye der) | |
| Lengde mot fasiten, median | 1 % over (p90 5 %) | 0,2 % over (p90 2,3 %) | høyst 5 % |
| Baner over 15 % lenger enn fasiten | 13 med den gamle fasiten | 0 (lengst: Værøy kyst21 1,10, Smøla nord skiff og Gutvik 1,07) | ingen |
| Det andre søket prøvd ved omvei | | 20 turer, tatt i 4 | |
| Planleggingstid, ustrupet, maskinen opptatt | median 1,2 s, p90 8,3 s, lengst 65 s | med bane: median 1,1 s, p90 5,4 s, lengst 44 s; uten bane: median 5,4 s, lengst 51 s | under 1 s strupet (ikke målt) |

Færre turer seilt enn sist fordi Urangsvåg utstyrsbutikk (9 linjer) ikke lenger har bane når fartøyene der er med. **Gamvik** er ny: en båt ligger fortøyd midt i munningen (rundt 20 m vann mellom fjærene), skiffen kommer forbi, sjarken og større ikke. Banene de hadde før, gikk forbi en båt planleggeren ikke hadde i lista. Det er samme slag som bøya i munningen ved Værøy verft: hvor kystens båter legges (`moorHarbour` i `05-vessels.js`), ikke planleggeren. **Sandshamn verft øst med pelagisk** mistet banen med ringen til siden i det andre søket og fikk den tilbake: der det andre søket med ring ikke finner vei, går det én gang til uten (`opt.bare`).

**Farsjekken** langs kjøringens ruter (tre deler): 0 stillinger og 0 sveip der observatøren ser en berøring og kartet sier fritt, av 28 853 stillinger; 5 lå i rennene 3D ikke har gravd (telles for seg). Bassengene (`--basseng`): 0 av 22 940. Gammel Autonav ved Ålesund verft etter flyttingen (`KYST_ALLE=ports KYST_ALLE_ID=sv292732_1091800 python3 tests/allesteder.py`): alt OK, ingen feil.

### Femte økt (27.11.2026; Jonas: «Kjør på»)

- **Havnesøket med kurs: to forsøk på det enkle, begge dårligere, tatt ut igjen.** Banen ble lagt til et punkt halvannen båtlengde akterut for kaiplassen og litt ut fra kaia, og derfra langs kaia inn (`planLead`). Første forsøk: «ingen bane» nesten overalt (kontrollen fant kaia 5 m fra kaiplassen sju ganger på rad, fordi regelen for egen kai for ting bare rekker 0,9 båtlengder). Andre forsøk (regelen utvidet langs leddet, punktet med marginen): fortsatt «for trangt» for skiffen de fleste stedene, og ekte «kai»-treff 17–19 m fra kaia i 3 knop (Stamsund, Øksfjord, Træna, Sandshamn). Grunnen er banen selv: skroget står alltid langs veien, så når banen svinger ut fra kaia, slår hekken inn. **Det som trengs** er en bane som kan rygge og snu (stykker med kursen motsatt av farten og full stopp imellom, i `17b-bane.js`: `baneBuild`, `baneAt`, fartsprofilen og `baneSail`), og et søk over posisjon og kurs de første og siste 300–500 m som spør geometrien direkte (`farbPose`). Det er ikke flere tall å stille på i den enkle varianten. Koden for forsøket ligger ikke i repoet; `planEnd` (kaiplassen med kurs og kaias normal) står.
- **Valg 9 (Jonas 27.11.2026, i spørsmålsverktøyet): «Fri led forbi».** En bøye legges ikke nærmere land enn båtlengden, fortøyningen, fjæra (13,5 m) og 16 m fri led (`moorBuoyRoom` i `05-vessels.js`; før: båtlengden og 8 m). Forkastet: «La bøyene ligge» og «Planleggeren ser bort fra dem». Bredden på vannet tvers gjennom bøya ble prøvd som regel først og virket ikke (bøya ved Gamvik ble liggende, og ved Værøy flyttet bøyene seg til nye steder som stengte). Med avstandsregelen har Gamvik og Værøy verft bane for alle båtene, 0 treff. En båt uten slik plass vises ikke i havn, som før. Endrer det spillerne ser langs hele kysten: færre båter på bøye i trange havner.
- **Svingsirklene er tilbake i planleggeren** (`FARB.swing = true`): med fri led rundt hver bøye stenger sirkelen ikke lenger et løp, og den er det forsiktige når vinden snur. Valget fra fjerde økt («bøyebåt som skrog») er dermed snudd.
- **Urangsvåg utstyrsbutikk** står: fartøyene som stenger der, ligger ved flytebrygga og kaia, ikke på bøye, og fasiten har heller ingen vei.
- **Benken på hele lista etter valg 9** (`docs/planer/autonav-benk/ny-steg142-femte/turer.jsonl`, 332 linjer): 270 turer seilt; 4 med treff (de samme fire ved endene: tre ved sund-urangsvag i 0 knop, én brygge på Stø med ringnoteren); 10 over tegnet fjære (som før); **uten bane der fasiten har vei 6 → 3** (Sandshamn verft vest pelagisk, reine og bru-storvalen kyst21); median 0,2 % over fasiten, p90 2,3 %, lengst 1,10 (Værøy kyst21). Planleggingstid med bane: median 1,0 s, p90 5,4 s, lengst 42 s; uten bane median 8,3 s, lengst 68 s. Farsjekken langs rutene: 0 stillinger og 0 sveip der observatøren ser berøring og kartet sier fritt (28 858 stillinger); bassengene 0 av 22 940.
- **`dbg23o`** var rød på klikket i oppstarten fra 23.11.2026 (ventet 900 ms, ga klikket 30 s). Bruker nå `boot()`; grønn.

### Sjette økt (27.11.2026; Jonas: «Fortsett arbeidet»): havnesøket med kurs (G2) bygd

- **Banen kan rygge og gå sidelengs** (`17b-bane.js`). Et punkts sjette tall sier hvordan hun ligger på leddet som ender der: forover, akterover (kursen motsatt av farten, høyst 1,0 m/s) eller sidelengs (høyst 0,3 m/s). Der hun skifter, og i begge ender av et sidelengs ledd, er det ingen bue: hun stopper (`B.cusp`). Et hjørne søket har laget leddene for, beholder radien sin (ellers halverte «halve det korteste leddet» den).
- **Søket over posisjon og kurs** (`planHavnG` i `17c-plan.js`): fra kaiplassen til et sted og en kurs på veien det vanlige søket fant (2,5 båtlengder, minst 30 m, langs den), over et gitter av steder og 16 kurser. Fra hver stilling: forover eller akterover, rett fram eller en sekstendedels vending på 0,8 båtlengders radius, og innen én båtlengde fra kaiplassen sidelengs (slik en båt tas ut fra kaia på spring: det er den ene måten et skrog som ligger langs en vegg, kommer fra den uten et hjørne gjennom veggen). Kostnaden er lengden, tre ganger akterover, fire ganger sidelengs, og en halv båtlengde for hvert skifte. Skroget spørres på geometrien (`farbPose`) med planleggerens marginer og regelen for egen kai. Veien inn er veien ut seilt baklengs (`planHavnRev`), søkt fra kaiplassen med forover og akterover byttet.
- **Flettet inn i `planBane`** (`opt.from`, `opt.to` fra `planEnd`): manøveren foran, veien fra det vanlige søket i midten, manøveren inn bak. Hele banen sveipes som før. Finner sveipet en berøring i en manøver, eller finnes ingen manøver, går den enden til havnas punkt som før manøvrene (en bane som kom «som den kom» helt inn til kaiplassen, slo hekken inn i kaia og stengte kaiplassen for seg selv: Ålesund verft med kyst21, «ingen bane»). En manøver som er funnet, holdes gjennom planen (`PLAN.hvMemo`): å søke den på nytt i hvert forsøk tok en plan fra 6 s til 57 s.
- **Samme bane kontrollert og seilt.** Planen lagrer banens punkter i cm, og minuttsteget bygger banen fra dem. Med manøverens hjørner ble banen fra de avrundede tallene en annen enn den kontrollerte, `baneOf` ga ingen, og turen ble seilt fra punkt til punkt som før banen (Averøy–Tustna med skiffen over land i 15 knop på benken). Punktene rundes nå før kontrollen, og benken melder `bane: false` der en plan har bane og minuttsteget ikke følger den.
- **Observatøren følger banen** (`benk.js` `watchBane`): gjennom hvert minutt sveiper den skroget langs banen selv, hver andre meter, med kursen og farten banen har der. Før fulgte den planens punkter med kursen lik fartsretningen og minuttets snittfart: en manøver på 30 m ved kaia ble en rett strek over kaihjørnet i «3 knop». Regelen for egen kai (under én knop innen halvannen båtlengde) regnes fra banens ender. Det gjør observatøren riktigere, ikke snillere: den ser fortsatt hver stilling, tettere enn før.

**Benken på hele lista** (`docs/planer/autonav-benk/ny-steg142-g2/turer.jsonl`; 93 strekninger, 332 linjer, bakgrunnsturen, uten CPU-strupingen, tre deler samtidig):

| | Femte økt | Nå | Kravet |
|---|---|---|---|
| Turer seilt | 270 | 270 | |
| Turer med treff | 4 | **0** | 0 |
| Turer over tegnet fjære | 10 | 6 (alle i rennene 3D ikke har gravd: Træna tre, Lindesnes tre) | 0 |
| Uten bane der fasiten har vei | 3 | 3 (Sandshamn verft vest pelagisk, reine og bru-storvalen kyst21) | 0 |
| Lengde mot fasiten, median | 0,2 % over | 0,7 % over (p90 3,4 %; manøvrene er med i lengden) | høyst 5 % |
| Lengste bane mot fasiten | 1,10 | 1,10 (Værøy kyst21) | høyst 1,15 |
| Manøver ut fra kai / inn til kai | | 131 / 65 av 270 turer (resten ender i et punkt på sjøen, ved et naust, eller gikk til havnas punkt) | |
| Planleggingstid, ustrupet, maskinen opptatt | median 1,0 s, p90 5,4 s, lengst 42 s | median 2,4 s, p90 12,5 s, lengst 106 s | under 1 s strupet (ikke målt) |

Planleggingstiden har økt: manøversøket spør geometrien for hver stilling på hovedtråden (opptil 2 000 steder per ende), og en ende uten manøver planlegges én gang til mot havnas punkt. Det er punkt 6 og er ikke løst. Farsjekken er ikke kjørt på nytt (kartet er ikke endret siden femte økt, der den var 0). Hele enhetssettet: 5 773 OK.

**Det som står igjen av G2:** manøveren finnes ikke ved alle kaiplasser (inn til kai: 65 turer); der går enden til havnas punkt, og `arrive()` setter henne ved kaiplassen som før. Naustene og rorbuene har ikke manøver (benken gir dem ikke `planEnd`). Sidelengs gange er en planleggingsforenkling: F3 (kaimanøveren med fysikk og avgrenset hjelp, valg 3) må avgjøre hvordan båten faktisk tas ut fra kaia.


### Sjuende økt (27.–28.11.2026; Jonas: «Vi må bare fikse denne autonav-funksjonen slik at den fungerer for alle hver gang. Den må funke 100% feilfritt»)

Tre ting skilte planleggeren fra «for alle hver gang»: dekningen (hvert sted langs kysten, ikke bare benkens liste), sanntiden (det spilleren ser, er banen som ble kontrollert), og bryteren (planleggeren inn i spillet). Jonas valgte «Ført langs banen» (valg 10). Økta bygde F3 (steg 143, `docs/planer/start/143.md`, `docs/systemer/autonav.md` 4.12z) og kjørte dekningen.

**Dekningen (`benk.py --alle`):** hvert sted i `PORTS` som ikke er stengt, ut til åpent vann (0,5–3 km unna, dypere enn 15 m) og inn igjen, med skiff, kyst21 og den største båten stedet tar. Første kjøring (585 turer på bygget fra sjette økt) fant mønstrene; siste kjøring (`docs/planer/autonav-benk/ny-steg143-alle/turer.jsonl`, annethvert sted, 185 steder, 787 turer seilt som bakgrunnstur, uten fasit) er på bygget etter rettingene, men før omsøket på taket:

| | skiff | kyst21 | største båten |
|---|---|---|---|
| Turer med bane | 340 av 354 | 342 av 354 | 105 av 140 |
| Av dem med manøver ved kaia | 335 | 313 | 61 |

- **Turer med treff: 2 av 787,** begge Lindesnes med kyst21 (fjære i renna 3D ikke har gravd).
- **Steder uten bane for skiff eller kyst21: 8 av 185** (Vallersund, Sykkylven verft, Linesøya utstyrsbutikk, Skjeberg verft, Valderøya, Ålesund utstyrsbutikk, Mausund, Flatanger). `hvorfor.py` på Mausund, Vallersund, Valderøya og Flatanger: heller ikke fasiten har vei med minstemålene, så havna er for grunn eller trang i kartet og må graves (valg 5). Norddyrøy (første kjøring) er 25 cm for trang i munningen. De er lagt i `strekninger.json` (kategori «dekning»).
- **Bare den største båten uten bane: 17 steder til,** nesten alle verft med båter på 50–75 m («for trangt», «for grunt»). Om stedet skal ta båten, er valg 5 mot valg 8 per sted.
- **Manøver som mangler (78 turer):** 58 stoppet på havnesøkets tak (de fleste med de største båtene), 7 der stedet på veien var stengt, 5 der et fartøy lå i manøveren. Omsøket på taket (vekt 1,5, dobbelt tak) kom etter denne kjøringen; i utvalget som ble prøvd, fikk 12 av 13 manøver.
- **Planleggingstiden** (tre kjøringer side om side, så maskinen var opptatt): median 2,0 s, p90 13 s, verst 66 s. Ikke målt mot kravet.

**Det som ble rettet underveis:**

| Funn | Årsak | Retting |
|---|---|---|
| Skiffen hadde manøver inn til kai på 23 av 77 turer | Regelen for egen kai: alt sluppet forbi innen 0,9 båtlengder, full margin (2 m) fra der. Kontrollen fant manøveren «i kaia» en meter utenfor linja, og banen gikk til havnas punkt | Kravet øker jevnt ut fra kaiplassen (`planSkip` med `zn`); berøringene sier hvor langt unna de er (`d`). Av 171 turer uten manøver fikk 164 den |
| mF201 med kyst21: land 4 cm unna 30 cm ut fra kaia | Gammel kystlinje under hekken i et basseng: vann der den krysser skroget, land målt til hele linjestykket ellers | Avstanden måles bare til den delen som er utenfor bassenget (`farbPose`) |
| Ut fra Smøla nord og Varangerbotn: bane; inn: «søket ble for stort» etter 30 s | Søket fra åpent vann oversvømmer sjøen rundt munningen | Søket går fra den innestengte enden, og veien snus. Der det ikke er vei, kommer årsaken på 1–3 s i stedet for 14–70 |
| Vangshamn inn talt som treff på kaia | Benken regnet egen kai etter kaias midtpunkt (36 m fra skiffen) | Etter hvor skroget er (`benk.js`) |
| Bakgrunnsturen tok 2–3 ganger banens tid (punkt 5) | Minuttets egen fartsrampe (`sailV`) i tillegg til banens | Én fartsregel for tikken og minuttsteget (`baneCap`) |

**F3 bygd (steg 143):** tikken fører henne langs banen (`baneTick`, `styrTick`), «Kast loss» med `#autonav2` legger planen på baner (`styrPlan`), hun venter ved kaia mens de søkes, en vei søkes igjen der hun har drevet eller et fartøy ligger i banen (`styrLeg`), og vakta slakker for fartøy hun viker for (`styrWatch`). Benken med begge motorene på tre strekninger (Husøy ut, Ålesund verft, Stamsund; skiff og kyst21): 0 treff, modellen og bakgrunnsturen framme innen ett minutt fra hverandre (5/6, 7/8, 11/12, 36/37, 12/13, 20/21 min).

**Det som står igjen før «100 %»:**
1. **Stedene uten bane** (8 av 185 for de små båtene i annethvert sted, altså rundt 16 langs kysten, og verftene for de største): grav med `renner.py` eller rett stedet, sted for sted, og la 3D grave rennene i `renner.json` (Træna, Lindesnes og Ålesund verft venter på det samme).
2. **Benken med begge motorene på hele lista** (punkt 2 i `start/143.md`), og dekningen kjørt på nytt med omsøket på taket og med manøver fra naust og rorbuer.
3. **Vakta mot et fartøy som ligger stille i banen** har ingen test, og fartøy i fart behandles som i dag (utkikkens dom); benken med trafikk er F5.
4. **Kartplotteren** (valg 2): varslene i rutepanelet og «Kast loss»-knappen følger ikke den rettede banen, og banen vises først etter «Kast loss».
5. **Turer som starter mens spillet er lukket** (driftsplanen, retur) får ikke bane; de seiler som før.
6. **Planleggingstiden** (punkt 6 fra steg 142) er ikke målt mot kravet. Funn: havnesøket med vekt 1,5 ser på 3–12 ganger færre plasser for 5 % lengre vei; ikke tatt i bruk som standard.

### Åttende økt (28.11.2026; Jonas: «Når en spiller bruker en båt fra havflåten kan disse stedene skjules fra kartplotteren», så «Kjør på»)

Jonas' forslag for stedene der bare de største båtene mangler bane: de skal ikke graves, de skal ikke være mål for båten. Økta målte hele kysten og bygde regelen (`docs/systemer/havner-og-mottak.md`, «Innseilingen som grense»).

**Målingen** (`docs/planer/autonav-benk/ny-steg142-grenser/`: `turer.jsonl`, `tar.json`, `tabell.md`; bare planlegging, bygget `44db1150f8c2`): alle 370 steder ut til åpent vann og inn igjen med skiff og kyst21, den største havbåten kairegelen tar ved de 133 stedene som tar en, og hver mindre havbåt ved de 40 stedene der den største ikke kom inn.

- **37 av 133 steder** har ikke vei inn for alle havbåtene kaia tar: 32 verft og fem mottak (Andenes, Napp, Senjahopen, Straumsjøen vest, Skudeneshavn). 47 båt-og-sted-par er for grunne, 39 for trange, 2 har for lav bru. Tre steder er ikke målt (ingen åpent vann innen 3 km, eller ikke planlagt): `mR40`, `mAA74`, `sv218372_1335482`; de har ingen grense.
- **Per båttype, ikke per lengde:** snøkrabbebåten (50 m, 6 m dypgang) stenges ute fra steder bunntråleren (60 m, 5,1 m) kommer inn til.
- **Det som er igjen per landsdel** (etter kairegelen i dag → med vei inn):

| Del | Slag | ringnot38 | autoliner | snøkrabbe | bunntrål | pelagisk |
|---|---|---|---|---|---|---|
| sør | mottak | 12 → 11 | 10 → 9 | 5 → 5 | 4 → 3 | 2 → 1 |
| sør | verft | 49 → 44 | 43 → 38 | 38 → 25 | 36 → 25 | 29 → 17 |
| midt | mottak | 1 → 1 | 0 | 0 | 0 | 0 |
| midt | verft | 14 → 14 | 13 → 13 | 12 → 3 | 10 → 4 | 8 → 1 |
| nord | mottak | 31 → 31 | 26 → 26 | 14 → 10 | 5 → 5 | 3 → 2 |
| nord | verft | 23 → 22 | 21 → 20 | 18 → 11 | 14 → 11 | 12 → 9 |

  Midt-Norge (63–67° N) har etter dette Rørvik verft for 75 m-båten, Rørvik, Namsos og Lurøy for snøkrabbebåten, og de tre og Sistranda for bunntråleren. Mottak for de store båtene har landsdelen ikke fra før (kairegelen).
- **Valg 11 (Jonas 28.11.2026, i spørsmålsverktøyet): «Grenser nå, grav to».** Grensene er lagt inn for alle 37. **Trondheim verft og Sistranda verft graves** (valg 5, `renner.py`, og 3D graver rennene), så de store båtene har verft også sør i Midt-Norge; til de er gravd, er de nedtonet som de andre. *Ikke valgt:* bare grenser; vente med grensene i Midt-Norge.
- **Steder uten bane for skiff eller kyst21, hele kysten: 13** (Skjeberg verft, Moss verft, Florø verft, Sykkylven verft, Ålesund utstyrsbutikk, Valderøya, Norddyrøy, Vallersund, Mausund, Linesøya utstyrsbutikk, Flatanger, Samuelsberg, Varangerbotn). Florø er et fartøy som lå stille i veien ved benkens klokkeslett; resten er grunt eller trangt i kartet og må graves eller rettes. Kystbåtene har ingen grense: der seiler de som før.
- **Planleggingstiden for havbåtene er lang:** median 12 s, p90 86 s, verst 162 s for turer som fikk bane (tre løp side om side). For skiffen median 1,5 s og p90 3,2 s; kyst21 2,1 s og 9,0 s.

**Bygd:** `innWhy` og `src/data/innseiling.json` (per sted og båttype, laget av `tools/autonav/grenser.py --data`), nedtonede steder i kartplotteren for havbåter (også dem kairegelen nektet fra før), og et punkt satt for hånd på et sted som ikke tar båten, nektes med årsaken (før spurte bare Autonav-trykket). `portWhy` er urørt, så en båt som alt ligger ved et sted med grense, lander og går ut som før. Tester: `havplass.test.mjs` (stikkprøver Halden, Trondheim, Tufjord), `tests/havkart.py`. Bilder: `docs/okter/2026-11-28-142/`.

### Kontrollen av steg 143 (28.11.2026)

En fersk agent fikk «Ferdig når» fra `start/143.md` og endringen. Dommen: punkt 1 og 4 holder; punkt 2 (benken med begge motorene bare på tre strekninger) og 5 (stedene uten bane) holder ikke; punkt 3 holder for vikingen, fartøyet som ligger stille har ingen test. Uten flagget er spillet urørt. Ti feil bak flagget:

| Funn | Hva som er gjort |
|---|---|
| 1. To søk samtidig delte arbeiderens ene jobb og kunne få hverandres vei | Rettet: ett søk om gangen (`styrFind`), og en bane tas bare der den starter og ender der den ble bedt om. Enhetstest |
| 2. Etter drift kunne veien søkes om og om igjen, og hun bli liggende | Rettet: høyst to forsøk, så seiles veiens punkter som før. Ventingen er 30 spillminutter (5 ekte minutter), ikke 6. Enhetstest |
| 3. `planInto` flyttet ikke `pl.unsafe` | Rettet. Enhetstest |
| 4. Banen ble kjent igjen bare på antall punkter | Rettet: også på punktet den ender i. Enhetstest |
| 5. Veien rundt et fartøy hun ventet på, kunne gå gjennom det | Rettet: et søk fra der hun ligger i sjøen, regner ingen fartøy ved starten som egen kaiplass (`opt.seaA`). Ingen test (trenger trafikken) |
| 6. Laveste vann regnes ved «Kast loss», ikke når en senere vei seiles | **Ikke rettet.** Samme funn som 24.11 (punkt 8 i «Det som står igjen i steget»); veier etter et stopp må søkes når de seiles |
| 7. Is stoppet henne bare i minuttsteget | Rettet: vakta ser etter is foran (`groundCheck`) og stopper som minuttsteget. Ingen test |
| 8. Minuttsteget satte henne tilbake på veiens start etter drift | Rettet: veien tas ut av banene og seiles som før fra der hun er. Enhetstest |
| 9. `depart()` startet søk ingen kunne vente på | Rettet: bare for båten spilleren er om bord i, og ikke mens tid borte spilles |
| 10. `styrOn` spurte ikke om banen kunne bygges igjen | Rettet |

Mindre funn som står: sporet har ett punkt per 250 m langs en bane (retur samme vei bygger på det); hvert banepunkt tegnes som veipunkt med navn i kartet; to baner som møtes i et tegnet punkt, har ingen overgang (90° kurssprang i kontrollens prøve); dieselen bokføres litt ulikt i sanntid og minuttsteg; «Hopp» (`06j-hopp.js`, `hoy`, urørt) regner tiden med gammel fartsregel. `pl.b2` og banens punkter ligger i lagringen som nye, valgfrie felt i planen (en lagring uten dem er en plan uten bane); setningen «Lagringen endres ikke» under «Fasene» gjaldt F2 og er rettet der.

### Det kontrollen fant (24.11.2026)

En fersk agent fikk diffen og «Ferdig når». Den fant at punkt 1 og 2 holder delvis og 3–5 ikke, og ti feil i koden. Rettet samme økt: flisene bes om der søket kommer til dem; et første søk viser hvor de fine rutene trengs (et løp på 13 m ble ellers 43 % omvei); fartsgrensen til korte stykker; minnet over frie stykker kjenner farten; egen kaiplass regnes etter der hun selv er for ting; stenging legges der hun sto; `baneSail` går videre fra planens sted, stopper for sjøis og fyller ikke sporet; workeren kaster flisene når kartet endres. Ett funn var feil lest: benken lar det observatøren ser av vannet følge samme regel som kaia (bare spillets egen grunnstøting teller alltid), og fars naust har tørt opptrekk.

## Fasene

Hver fase er én økt (F2 og F3 kan trenge to). Gammel Autonav står urørt og er standard til F6.

| Fase | Bygger | Filer | Ferdig når |
|---|---|---|---|
| **F0 (steg 140) Benken og grunnlinja, ferdig 23.11.2026** | Strekningslista, observatøren, målene, kjørt på dagens Autonav. Forklarer brudekk-treffene hos spillerne | `tools/autonav/`, `tests/` | Benken gir tall for dagens Autonav på alle strekninger og begge motorer; den er rød der spillerne og jakten har treff |
| **F1 (steg 141) Farbarhetskartet, ferdig 23.11.2026** | Én geometri, avstandsfelt i worker, dybderegelen, skjær med størrelse, `VESSELS.air`, bruhøyder | ny `core/17-farbar.js`, `02-species-gear.js` (felt), `tools/map/` ved behov | Enhetstester mot rå geometri; observatøren og kartet er enige på benkens strekninger; lista over det 3D tegner annerledes er tom eller avgjort |
| **F2 (steg 142) Planleggeren nær og i havn** | G1, G2, banen, bakgrunnsturen | ny `core/17b-bane.js`, `17c-plan.js` (worker) | 0 treff på benkens korte strekninger som bakgrunnstur, alle båter; lengde og CPU innen porten |
| **F3 (steg 143) Styringen** | Banefølgeren, vakta, kaimanøveren, sanntid = bakgrunn | ny `core/17d-styr.js`, ett kall i `16b-dyn.js` | 0 treff i sanntid for alle båter i vind 3, 9 og 14 m/s; sporfeilen målt per båt og lagt inn i korridoren |
| **F4 (steg 144) Hovedleden** | G0, et eget nett av farleder for alle båttypene (`hovedled.b64`; `leinett.json` er urørt), lange ruter | `tools/leia/led.py`, `src/data/hovedled.b64`, `17e-hovedled.js`, `17c-plan.js` | Alle mottakspar og alle steder har rute; Oslo–Kirkenes under 1 s strupet |
| **F5 (steg 145) Trafikken og resten** | Fartøy som ligger stille, vikeplikt i korridoren, søvn, retur, driftsplan, redningsskøyta, «Hopp» | `05e-sjovei.js`, `05-vessels.js`, `06-*` (kall), `06j-hopp.js` er `hoy`: PR til Jonas | Benken med trafikk: 0 treff; alle 17 kall til `leiaRoute` går på den nye |
| **F6 (steg 146) Bytte og slipp** | Full jakt, regresjon, testutgaven, gradvis slipp, fangsten merker motoren | `16e-anvtreff.js` (ett felt), flagget | Porten holder; Jonas har sett den på nettbrettet |
| **F7 (steg 147) Rydding** | Gammel kode ut (`11-route.js` med flere) | | Etter to uker uten treff hos spillerne |

Lagringens format endres ikke: `S.plan.wps` er som før. Fra F3 har en plan med bane to valgfrie felt til (`b2`: oppskriften banen bygges igjen fra, og `b2w` mens den søkes); en lagring uten dem er en plan uten bane.

## Valgene (besvart av Jonas 23.11.2026, i spørsmålsverktøyet)

Alle sju ble som anbefalt. Det som ikke ble valgt, står med for sammenhengen.

1. **Andre fartøy i «null»: «Liggende er hindre».** Fartøy som ligger stille, er hindre ruta legges utenom. NPC-er legger aldri til i spillerens kaiplass eller vei inn. For fartøy i fart slakker og viker Autonav, men bare innenfor korridoren som er kontrollert fri. *Ikke valgt:* bare det faste teller (fartøy som spøkelser); alt teller og Autonav venter.
2. **Ruter tegnet for hånd: «Rett til trygg bane».** Ved «Kast loss» rettes den tegnede ruta til nærmeste trygge bane, vist i kartet. Båten grunnstøter aldri på en rute; grunnstøting finnes bare når spilleren styrer selv ved roret. Det erstatter dagens regel om at en rute tegnet gjennom grunna (`pl.unsafe`) grunnstøter. *Ikke valgt:* stopp foran faren uten retting; som i dag.
3. **Kaimanøveren: «Fysikk med hjelp».** Båten seiler en planlagt manøver med fysikken (rygge, snu, propeller). En avgrenset hjelp fører henne langs banen bare når hun under 3 knop er i ferd med å forlate den kontrollerte korridoren, og benken teller hvor ofte. *Ikke valgt:* alltid ført; ren fysikk.
4. **Marginene: «Tilpasset».** Harde minstemål fra båten: halv bredde + målt sporfeil + 2 m til siden, dypgang + squat + 0,5 m under kjølen ved laveste vann på turen, båtens høyde + 1 m under bruer. I tillegg sjømannsavstand (rundt en båtlengde, minst 30 m fra land) bare der det er plass og det koster under et par prosent ekstra vei. *Ikke valgt:* romslig (alltid 50–100 m); stramt (bare minstemålene).
5. **Steder som ikke passer en båt: «Tilpass havna».** Havna tilpasses båtene stedet tar i dag: en mudret renne og småbrygger bort langs den kontrollerte veien inn, som «Mudre havnene» 18.11.2026. Et sted stenges for en båtstørrelse bare som siste utvei, med forklaring i kartplotteren. *Ikke valgt:* steng stedet for størrelsen og rett dataene sted for sted.
6. **Bruene: «Ekte høyder».** Båtene får en ekte høyde som eget felt. Bruene får seilingshøyde fra offentlig kilde der den finnes (kilde og lisens sjekkes først, og oppgis), ellers dagens anslag, og 3D tegner brua med samme høyde. *Ikke valgt:* dagens anslag beholdt.
7. **Slippet: «Gradvis».** 10 % av spillerne først, så 50 % og 100 %, hvert trinn etter noen døgn der fangsten viser færre berøringer per 1000 turer enn gammel Autonav. Nødbremsen står på, og gammel Autonav ligger klar å falle tilbake på. *Ikke valgt:* alle samtidig.
8. **Stein eller land i veien der renne ikke hjelper (26.11.2026, steg 142): «Rett kartet per sted».** Landstripa i kystdataene ved Lindesnes tas ut, og moloen ved Øksfjord og munningen ved Ålesund verft rettes i havnedataene, så stedene tar båtene de tar i dag. *Ikke valgt:* «Stedet tar ikke båten» (Øksfjord bare skiff, Ålesund verft opp til sjark), «Mindre margin i havn» (1 m til siden de siste 100 m inn mot kai). Står i «Resten av punkt 2».
9. **Bøyer i løp (27.11.2026, steg 142): «Fri led forbi».** Se «Femte økt».
10. **Sanntid (27.11.2026, i spørsmålsverktøyet; Jonas: «Vi må bare fikse denne autonav-funksjonen slik at den fungerer for alle hver gang. Den må funke 100% feilfritt»): «Ført langs banen».** Når spilleren ser på båten under Autonav, følger hun banen nøyaktig i sted, kurs og fart, likt i sanntid og når spillet er lukket. Det som er kontrollert fritt, er det som seiles. Vind og sjø beveger henne i bølgene, men flytter henne ikke av banen; full fysikk gjelder når spilleren styrer selv. **Erstatter valg 3** («Fysikk med hjelp»). *Ikke valgt:* «Fysikk med hjelp» (0 treff kan ikke loves, sporfeil må måles, bredere korridorer), «Ført i havn og trange løp, fysikk ellers» (kan komme som et steg etterpå). F3 (steg 143) blir dermed: banefølgeren som fører henne, og vakta for det som ikke var der da planen ble lagt; sporfeilen i valg 4 faller bort.

11. **Havbåter og steder uten vei inn (28.11.2026): «Grenser nå, grav to».** Se «Åttende økt».

**Det valgene betyr for byggingen:**

- Valg 2 gjør at vakta og banebyggeren (F2 og F3) også tar ruter spilleren tegner: rutepanelets varsler («Etappe WP2→WP3 krysser land», `legHazard`, `pl.unsafe`) og den grå «Kast loss»-knappen må følge den rettede banen. Det er en synlig endring i kartplotteren (`ui/03b-route.js`, `ui/07-guide.js`) og skal ses i begge formater.
- Valg 5 trenger mudringen og fjerningen som data i farbarhetskartet (F1), slik `depthNav` og `vecGone` gjør det i dag, så 3D, kollisjonen og ruta er enige.
- Valg 6 legger en kildesjekk og et datasteg inn i F1 (`tools/map/`), og et felt i `VESSELS`.
- Valg 7 trenger et flagg som ikke ligger i lagringen (egen nøkkel, ikke `kystfiske_v2`) og et felt for motoren i fangstens hendelser (F6).

**Valg 12 (Jonas 22.12.2026): ingen utgraving.** «Jeg vil ikke at vi endrer verden med å drive med utgraving av renner og endring av ekte kartdata på den måten. Kanskje vi heller burde ha dybdedata med høyere oppløsning nært landmasser?» Valg 12 erstatter valg 5 («Tilpass havna») og «grav to» i valg 11. Alle elleve rennene, `renner.json`, `renner.py`, `planDig` og `farbDig` er tatt ut, og 3D graver ingenting. Trondheim verft og Sistranda verft beholder grensene i `innseiling.json`. Avsnittene under som handler om renner, er historie. Forslaget til bedre dybder står i `docs/planer/dybde-naer-land.md`.

**Valg 13 (Jonas 22.12.2026): stengt for spillerne til den er ferdig.** «Ja flett, men vi må passe på at det ikke slippes ut til spillerne før autonav 2.0 er helt ferdig og trygt i 100% av alle tilfeller.» Koden kan ligge på arbeidsgrenen og bli med i et slipp, men ingen spiller kan slå den på.

- **Låsen** er `planOn()` i `core/17c-plan.js`: `#autonav2` virker bare i testutgaven (merket `dsb-channel` = `test`, som `build.mjs` skriver) og på utviklernes egen maskin (`127.0.0.1`, `localhost`). Alle andre sider er stengt, også når utgaven er ukjent og når spillernes bygg prøves på `test.detstorebla.no/auto/`. Før 22.12 virket flagget også på detstorebla.no for den som skrev det i adressen.
- **Vakta på låsen:** `tests/unit/autonavlaas.test.mjs`. Den kjøres før hver utrulling (`deploy.yml`), så en utrulling med åpen lås stopper. Testen endres bare med Jonas' ja.
- **Holdt tilbake fra #800**, fordi det gjaldt alle spillere også uten flagget: den nye kaia på Skjeberg verft (commit `2f1e17139`; tas i 289) og søket etter ly per båt (en feilretting som ikke trenger Autonav 2.0; gikk ut for seg selv etter Jonas' ja 22.12.2026).
- **Åpnes først når alt dette holder**, i steg 146 og med Jonas' ja: (1) hvert sted har vei ut og inn for båtene stedet tar (punkt 5 i 143), (2) 0 treff på hele kysten og på lista i begge motorene, (3) spillernes egne ruter er prøvd i full jakt, (4) regresjonen er grønn, og (5) Jonas har prøvd den på nettbrettet.
- «100 % av alle tilfeller» kan ikke bevises for alt som kan skje; det som kan vises, er at alt som er målt, holder. Derfor åpnes det gradvis (valg 7), med gammel Autonav som vei tilbake.

## Antatt eller usikkert

- ~~Hvorfor spillernes båter kommer under brudekk på Autonavs egne ruter (29 berøringer, tre bruer), er ikke forklart.~~ Forklart og gjenskapt i F0 (23.11.2026): «Det benken fant», punkt 1.
- ~~Om bruenes seilingshøyde finnes i en åpen kilde med god dekning, er ikke sjekket.~~ Sjekket i F1 (23.11.2026): ingen åpen kilde har ekte seilingshøyde for mer enn rundt 150 bruer (OSM); resten får vegdekkets høyde fra NVDB Vegnett Pluss minus et fratrekk. Se «Bruene: kilden».
- Sporfeilen per båt og fart er ikke målt. Korridorens bredde settes fra målingen i F3, ikke fra et anslag.
- Tidene er fra PC. Kravet (4 ms, strupet fire ganger) er et anslag på en vanlig telefon; bare Jonas kan måle på en enhet. F1 holder det ikke ennå: 99,83 % av skivene er under, 124 av 75 017 over (lengst 242 ms); se «Avstandsfeltet».
- ~~Om avstandsfeltene får plass i minnet på en telefon ved siden av 3D, måles i F1.~~ Målt i F1: 187,5 kB per flis på 500 m, 96 fliser holdes (18 MB).
- Fasenes størrelse: F2 og F3 er de tyngste og kan bli to økter hver.
- Benkens port (5 % over fasiten, 2 % mellom motorene) er startverdier.

## Hva planen ikke gjør

- Endrer ikke skrogdynamikken eller kalibreringen av båtene (`dynCal`; ringnota er havsteget H5 sin).
- Endrer ikke styringen for hånd ved roret.
- Endrer ikke lagringsformatet, betalingen eller databasen. «Hopp» (`06j-hopp.js`, `hoy`) får bare en ny tidskilde, som PR til Jonas.
- Lager ikke nye steder eller flytter handelssteder; bare kaiplassen og veien inn der kontrollen krever det.
- Lar ikke merkenes side (lateral, kardinal) styre ruta (Jonas 12.11.2026: hvilken som helst side er lov når ruta er trygg).
- Fjerner ikke gammel Autonav før 2.0 har gått hos spillerne uten treff.

## Etter steg 146: Autonav utenfor spillet (mål, Jonas 02.01.2027)

Jonas: «det er ønsket mitt at autonav-funksjonen i spillet blir så bra at den kan selges til ekte kartplotter-produsenter.» Dette er et mål, ikke et steg i køen: ingenting bygges for det før 146 er ferdig, og spillet går foran.

**Vurderingen 02.01.2027.** Hele Autonav solgt til en av de store er lite trolig; de har egne løsninger. Mest realistisk er havnedelen (ut fra kai, snu, legge til) eller benken, til en mindre aktør. Det som skiller spillet fra virkeligheten:

- **Kartet.** «0 treff» gjelder spillets kart. Dybden er Kartverkets 50 m-modell, og den ekte dybden ved en kai er ukjent (`dybde-naer-land.md`). Moloen ved Øksfjord er 22 m kortere enn den er (`tools/map/rett.json`). De åpne dybdedataene (CC BY 4.0) erstatter ikke det offisielle sjøkartet.
- **Posisjonen og de andre.** Spillet vet nøyaktig hvor båten og alle andre er. En ekte båt har unøyaktig GPS, og fartøy uten AIS synes bare på radar eller kamera.
- **Ansvar og godkjenning.** Kravene er ikke slått opp. De leses i kilden før noen får tilbud om noe.

**To prøver, i denne rekkefølgen, når 146 er ferdig:**

1. **Rutene mot ekte spor.** Autonavs rute holdes mot sporene etter ekte fartøy mellom de samme havnene: avstanden til land, hvor de svinger, farten inn mot kai. Kilden er Kystverkets historiske AIS (NLOD). Etter `npc-flaaten.md` er fiskebåter under 15 m og fritidsbåter under 45 m ikke med, så prøven gjelder de større båtene. Tjenesten svarte ikke fra øktene 13.11.2026. Sporene brukes uten navn og kallesignal.
2. **Ruta om bord.** Ruta vises på et nettbrett i en ekte båt. Skipperen styrer selv etter det offisielle sjøkartet og sier hva som er galt med ruta. Autonav styrer ingenting. Spillet kan ikke vise båtens ekte posisjon i dag; det må bygges for prøven.

Går begge bra, er det noe å vise fram, og Jonas avgjør om og til hvem.

## Status

- 23.11.2026: diagnosen og planen skrevet. Jonas svarte på de sju valgene samme dag, alle som anbefalt. Fasene lagt i køen som steg 140–147, startmeldingen for F0 skrevet (`docs/planer/start/140.md`).
- 23.11.2026, F0 (steg 140) ferdig (Jonas: «Kjør på»; samme økt). Benken er bygget (`tools/autonav/benk.py`, `benk.js`, `benkobs.js`, `strekninger.json` med 97 strekninger, `tests/unit/benkobs.test.mjs`), kjørt på dagens Autonav, og grunnlinja står over. «Ferdig når» fra `start/140.md`: (1) 97 strekninger, med spillernes verste steder, de tre bruene og de fem stedene uten rute inn; (2) fire båter, begge motorer, treff, lengde mot fasit, knekk, planleggingstid, lengste blokkering strupet fire ganger, tid og diesel i de to motorene; (3) observatøren ser hele skroget sveipt, også bakgrunnsturene, og enhetstesten (26 sjekker; 9 røde med sveipet slått av) viser hva jaktens observatør hopper over; (4) grunnlinja står i planfila, og benken er rød på 29 av de 38 strekningene fra spillernes fangst; (5) brudekk-berøringene er gjenskapt ved alle tre bruene og forklart. Ingen endring i `src/`, ingen utrulling. Neste: F1 (steg 141), `docs/planer/start/141.md`.
- 23.11.2026, F1 (steg 141) pågår (Jonas: «Kjør på med steg 141»; samme økt). Bygget: `core/17-farbar.js` med geometrien, spørsmålene og feltet i worker, `mapBlockWarm` i loaderen, `VESSELS.air` for alle 15 typene, `tests/unit/farbar.test.mjs` (117 sjekker), `tools/autonav/farsjekk.py`. Sjekket: 32 144 skrogstillinger og 3 648 sveip mot benkens observatør uten én stilling der kartet sier fritt og observatøren ser en berøring; feltet mot geometrien i 259 200 ruter. Den uavhengige kontrollen fant tre feil i sveipet og brudekket (punkt 7 til 9 i «Farbarhetskartet»), som er rettet, og at «aldri over 4 ms» ikke holder (124 av 75 017 skiver). Avgjort: båtenes høyde med pisker, bru-kilden (OSM og NVDB Vegnett Pluss; Kartverkets maritime infrastruktur forkastet til de har sagt ja), kraftspenn er ingen hindring. Lagt: steg 141b (bruene og `air` i bruk). Igjen i 141 («Hvor langt» i `start/141.md`): moloenes form, marinaenes småbåter, kaimodulene, de siste lange skivene.
- 23.11.2026, F1 (steg 141) ferdig (Jonas: «Kjør på med resten av steg 141»; andre økt). Lagt til: dybden i workeren, moloens form i kartet, feltet og observatøren, marinaenes småbåter og kaiplassenes kaier i kartet, 3D rettet så småbåter ikke ligger i veien inn til en kai eller under bryggene, bassengpasset i farsjekken, grunnlinja kjørt på nytt (`grunnlinje2`). Jonas' to svar om hovedtråden: «Fortsett å jage», så «Skriv om kravet»; det nye kravet holder i målingen av alle 96 stedene. «Ferdig når» fra `start/141.md`: (1) holder; (2) 144 enhetssjekker; (3) 32 144 stillinger, 3 648 sveip og 23 173 bassengsveip uten én der kartet sier fritt og observatøren ser en berøring; (4) holder etter det nye kravet, 187,5 kB per flis; (5) holder, 141b lagt. Startmeldingen for F2 er skrevet (`start/142.md`). Ikke gjort: turbinene er ikke prøvd mot observatøren, og ingen renne er mudret; begge står i oppgaven til 142.
- 24.11.2026, F2 (steg 142) pågår (Jonas: «Kjør på med steg 142»). Bygget: banen, søket på to rutestørrelser i worker, kontrollen, bakgrunnsturen langs banen, benken med `--autonav ny`. Benken (delvis, 332 linjer): 11 av 224 turer med treff (grunnlinja: 97), 46 uten bane der fasiten har vei, median lengde 1,5 % over fasiten. «Ferdig når» 1 og 2 holder delvis, 3–5 ikke; se «Planleggeren (F2, steg 142)» for hva som står igjen. Samme steg fortsetter.
- 27.11.2026, F2 (steg 142) fjerde økt (Jonas: «Start neste økt»): punkt 4 bygd (ingen bane over 1,10 ganger fasiten, median 0,2 % over), Senjahopen ut forklart og rettet (fartøylista var fra forrige strekning), bøyebåter som skrog, Ålesund verft med kyst21 løst (flyttet 25 m; brenningen i bassenget kom fra sjøens grunne-tekstur). Benken: 4 turer med treff av 266 (alle ved endene), 6 uten bane der fasiten har vei. Havnesøket med kurs er ikke bygd. Se «Fjerde økt».
- 27.11.2026, F2 (steg 142) femte og sjette økt: bøyene fikk fri led (valg 9), og havnesøket med kurs er bygd (banen kan rygge og gå sidelengs, søk over posisjon og kurs ved kaiplassene, observatøren følger banen). Se «Femte økt» og «Sjette økt».
- 26.11.2026, F2 (steg 142), punkt 2 (Jonas: «Kjør på med neste steg i en ny økt»). Årsaken funnet for de 27 stedene uten bane: 12 var feil i kartet og planleggeren (rettet, med enhetstester), 13 er ekte grunt slik 3D tegner fjæra (5 gravd med renne: Træna og Ålesund verft; 8 står igjen), 3 var benkens egne (1 rettet). Benken på hele lista: 262 turer, 14 uten bane der fasiten har vei (før 32), 14 turer med treff. Samme steg fortsetter.
- 26.11.2026, andre økt (Jonas: «fortsett»): resten av punkt 2. Der søket sier «for grunt» eller «for trangt», går det en gang til med geometrien som dommer (fire steder til har bane); moloens fot graves aldri (eget lag i feltet); Lindesnes er stengt av ei landstripe i kystdataene. Benken: uten bane der fasiten har vei 14 → 8. Samme steg fortsetter.
- 24.11.2026, F2 punkt 1 (Jonas: «Kjør på med punkt 1»): «søket ble for stort» 20 → 4. Planleggeren regner båtens høyde og tidevannet under bruer som spillet gjør i dag (til 141b), og søket lærer sjøkartets ruter det det har sett. Uten bane der fasiten har vei: 46 → 32 (resten er grunt, kaidekker og trangt: punkt 2).
- 26.11.2026, F2 (steg 142) pågår, tredje økt (Jonas: «Kjør på med neste steg i en ny økt»). Valg 8 bygd: Lindesnes var en feil i kjernens kystoppslag (rettet, stikkprøve sør, midt og nord), moloen ved Øksfjord 22 m kortere (`tools/map/rett.json`), Ålesund verft med kyst21 ikke løst og stedet satt tilbake. Punkt 3: fartøy som ligger stille stenges som boks og regnes etter midten for egen kaiplass, og svaret sier når et fartøy stenger; fasiten ser fjæra. Benken på hele lista: uten bane der fasiten har vei 8 → 4, farsjekken 0 (7 i rennene). Neste: punkt 4 (Stamsund), Ålesund verft, Senjahopen ut (startmeldingen).
- 27.–28.11.2026, sjuende økt (Jonas: «Den må funke 100% feilfritt»; valg 10 «Ført langs banen»): F3 (steg 143) bygd bak `#autonav2` (tikken langs banen, samme klokke som bakgrunnsturen, «Kast loss» på baner, vakta), dekningen kjørt langs kysten (`benk.py --alle`: 787 turer, 2 med treff, 8 av 185 steder uten bane for de små båtene), og regelen for egen kai, basseng-linja og søkeretningen rettet. Ikke 100 % ennå: se «Sjuende økt», «Det som står igjen».
- 28.11.2026, åttende økt (Jonas: steder havbåtene ikke kommer inn til, skjules; «Kjør på»; valg 11 «Grenser nå, grav to»): hele kysten målt for alle båtstørrelsene (370 steder), 37 steder fikk grense per båttype (`innseiling.json`), nedtonet i kartplotteren med årsak. Står igjen: grave Trondheim verft og Sistranda verft, de 13 stedene uten bane for de små båtene, og planleggingstiden for havbåtene. Se «Åttende økt».

## 17.12.2026 – styring og havner, PR #800 (steg 143 pågår)

Jonas ga klarsignal til å overta arbeidet. De ti commitene til og med `6acbfdb65` fra 10.12 er med, deriblant renner i 3D, flyttingen av Skjeberg verft 224 m til en annen kai, egne forsøk for båter som ligger stille i veien og testen av venting og nytt søk. Prøveflagget `#autonav2` styrer fortsatt valg av styring. Endringene i havner og dybder gjelder også uten flagget. Ingen endring av båtmodell, svingradius eller vikeplikt.

### Det målingene endret

- På turen fra Gamvik ble 0,52 nautiske mil registrert som 1,04 i bakgrunnen. `BK.watchBane` følger nå framdriften som `baneSail` setter før `arrive` kan ta bort planen. Venting og avbrudd teller ikke hele banen. Målt til 0,52 i begge motorer etterpå.
- Benken utelot kurs og kaimanøver ved naust i begge ender. Den bruker nå `planEnd` som `styrPlan`. Fra Oksvoll til naustet i Vallersund fikk både sjarken og skiffen treff i strand og naustkai i modellen før rettingen. Begge gikk klar med kaimanøver etterpå. Inn fra et annet sjøpunkt utenfor Vallersund gir fortsatt «søket ble for stort» for begge. I alt 12 seilaser ved naust i Sandshamn, Tufjord og Vallersund uten treff etter rettingen.
- I rennene ga `depthNav` og `farbDepth` dybde til tørr grunn. De beholder nå null og ukjent dybde. På et metersrutenett innenfor hvert segment i alle 11 renner (overlapp teller flere ganger) gikk feilene fra 99 til 0 ved Ålesund verft (2), Flatanger (57), Mausund (3) og Samuelsberg (37). Ingen av 49 527 målinger i sjøen var grunnere enn renna. Sjøbunnen i 3D er sjekket ved midten av alle 99 segmenter, 97 i sjø og 2 i havnebasseng på Norddyrøy og ved Sykkylven verft.
- `planSkip` godtok et grunt mål i sjøen som om det var båtens egen kai. Nå gjelder unntaket bare ved en ende med kaiplass. Det ordinære søket må kontrollere sjøpunkter. Dybdeundersøkelsen for graving har egne regler som før. Ved Sørarnøy var kartdybden midt i punktet 6,81 m, men planleggerens dybde som også tar med fjæra var −0,08 m ved sjøkartnull. Det er mulig å ha dyp sjø under midten og for lite plass til skroget.

### Grunnlag og begrensninger

Bruk `python3 tools/autonav/benk.py --ut DIR --bat sjark,skiff,kyst21 --autonav ny --motor modell,bakgrunn --uten-cpu --uten-fasit` med hele kysten i `dist-vec`. Frø 1 og vind 3. `benk.count` holder fjære under vann og fartøy i fart utenfor, og egen kai behandles separat. Se også på `hits`, `rute.st.havn` og tidsforskjellen.

- Bygg `40a35210ce56`, før landvernet og rettingene ved naust og sjøpunkt. 125 faste strekninger × 3 båter ga 375 kombinasjoner. 13 falt utenfor størrelsesgrensene og 32 fikk ingen bane. Alle 660 seilaser som startet kom fram. Sju hadde tellende treff, alle i sanntid. To var ved Vallersund, tre ved Sørarnøy, én øst for Urangsvåg og én ved rorbua i Havøysund. I tillegg logget benken 11 berøringer av fjære og én med et fartøy i bevegelse ved Stavanger. Flere berøringer kan gjelde samme seilas. 321 av 330 par ankom med høyst ett minutts mellomrom, ni med 2–7 minutters forskjell.

- Bygg `8ef7ce3524ba` etter landvernet. 33 kombinasjoner i Gamvik, Ålesund, Træna, Mausund, Flatanger, Samuelsberg og Skjeberg med tre båttyper. Alle 66 seilaser kom fram, ingen treff eller fjære og 0–1 minutts forskjell.
- Med #798 (`7a11fcfcc`) og #799 (`bea0fe4d2`) i separat prøvebygg `22ed0f574f6c`, før endringen i `planSkip`, fikk alle tre båtene rute mellom Urangsvåg og Bremnes begge veier og inn til Urangsvåg fra sjøen. De ni kombinasjonene ble avvist uten disse endringene. Straumen–Engenes begge veier og Reine med kyst21 ble fortsatt avvist. Denne prøven viser virkningen av endringene samlet.
- Bygg `42a8512281c2` med det nye kaiunntaket. 10 strekninger × 3 båter. Tre båter falt utenfor størrelsesgrensen for naust og rorbu. Fem kombinasjoner ble avvist som for grunne ved Sørarnøy og øst for Urangsvåg. Fire hadde tellende treff før. Den femte, sjarken øst for Urangsvåg, hadde bare en berøring av fjære. Den strengere sjekken koster altså også en rute som før ble regnet som godkjent. Alle 44 seilaser som startet, kom fram innen ett minutts forskjell. Skiffen traff strand ved rorbua i Havøysund. At en bane avvises i søket garanterer ikke at båten stopper i spillet. En plan uten bane har fremdeles den gamle styringen.
- I et eget forsøk ble sjøpunktene flyttet 20 m tilbake langs sjarkens tidligere rute. Alle 12 seilaser gikk klar. Prøvepunktene var 67.16502543, 13.77307975 ved Sørarnøy og 59.81170996, 5.27814215 øst for Urangsvåg. Verken spillerens mål eller den faste lista er flyttet.
- Samme sjark brukte 30 mot 28 minutter ved Vardø og 33 mot 27 ved Lindesnes. I en måling av `styrWatch` var farten redusert med aktiv vikeordre i henholdsvis 270 og 792 spillsekunder. Ved Lindesnes gjaldt også lavere fartsgrense i sanntid i 120 sekunder. Dette er tid med redusert fart, ikke direkte forsinkelse. `sjvLive` krever at modellen er på. `fartCapMs` ser også framover, mens `baneCap` bruker stedet båten er. Tidskravet står.
- Ålesund verft–Ålesund, sjark 1,69 nautiske mil og kyst21 5,04. Sandshamn verft ved Hønebrua, 0,50 og 4,28. I begge og nord på Smøla traff kystbåtens skrog brudekket da sjarkens rute ble prøvd med `planBoat` og `farbPose` hver andre meter. Det forklarer at man må seile annerledes. Korteste trygge vei er fortsatt uavklart.

- Siste bygg ble også prøvd med terrenget lastet i Chromium ved Ålesund verft, Flatanger og Samuelsberg. Båten ble satt stille i renna for å se på overflaten og kontrollere dybdene. Dette er stikkprøver av terrenget, ingen test av selve innseilingen.

### Videre arbeid

Følg innseilingen i Havøysund til siste meter. Å stramme inn grunnunntaket rundt alle kaier fjernet strandtreffet der, men havnemanøveren forsvant og banen sluttet om lag 14 m fra kaiplassen. Den strengeste varianten ga dessuten fire treff i bakgrunnen i Sandshamn. Ingen av forsøkene er tatt inn. Kontroller både faktisk sluttpunkt og manøver før «ankommet» godtas. Deretter gjenstår blant annet ruter uten bane, ankomsttid, laveste vann for senere seilaser, den faste lista på samlet bygg og `--alle` inn og ut for alle godkjente båtstørrelser. Ingen åpning for alle nå.

### 17.12.2026 – Havøysund og avviste sjøpunkt, fortsatt #800

**Havøysund.** Forrige måling gjenga det benken kalte strand. Vi har nå kontrollert treffene med 3D-terrenget lastet. I bygg `42a8512281c2` lå de 65 prøvene som utløste strand eller fjære for skiffen mellom 1,56 og 8,30 m foran kaifronten. På disse koordinatene var bunnen i 3D (`G3._debug.terrRaw`) 5,15 m under middelvann. Ved vannstanden i prøven, 1,65 m under middelvann, var det 3,50 m dypt. Skiffen stikker 0,60 m. Den forrige konklusjonen om strandtreff på denne turen var feil. Terrenget ble lest med trebåten på stedet, og posisjonene ble målt langs skiffens bane.

`rorbuIn` finner rorbuene etter det opprinnelige kartpunktet. I Havøysund er det 179,4 m mellom dette punktet og midten av kaifronten. `rorbuSite` leter etter en egnet strand inntil 600 m unna. Både `farbSitePit` og benkens uavhengige observatør lette bare 100 m ut, så begge gikk glipp av det mudrede bassenget. To nye sjekker i `benktur.test.mjs` var røde. I bygg `b5ca844a5fa1` bruker navigasjonskartet, begge dybdegrunnlagene til rutesøket og `siteDredge` samme oppslag med 700 m søkemargin. Benken har eget oppslag. Grensene for selve bassenget er uendret. Punkter bak kaia, nærmere fronten enn én meter og utenfor bassenget dekkes av motprøver. Ingen kai flyttet i denne rettingen.

- Benken med `--autonav ny --bat skiff,sjark --motor modell,bakgrunn --uten-cpu --uten-fasit` på alle ni strekningene med rorbu og `sandshamn-naust,tufjord-naust,oksvoll-vallersund-naust`. Av 24 par ble 5 avvist (Straumen–Engenes begge veier med begge båtene og inn fra sjøen ved Evja med sjarken). Alle 38 seilaser som startet kom fram, ingen treff eller fjære. Av 19 par skilte 17 høyst ett minutt. Sjarken ved Vardø og fra Sørarnøy til Evja skilte to minutter.
- `styrPlan` fra Havøysund til rorbua og tilbake med skiff, sjark og kyst15 ga seks baner med både avgangs- og ankomstmanøver. Første og siste banepunkt avvek under 5 mm fra `planEnd`. Dette er avstand i planleggingsdata. Benken seilte inn med skiff og sjark, mens turene ut og begge med kyst15 var rutesøk.
- Inn fra sjøen til Valen fikk sjarken 27,723 nautiske mil mot skiffens 1,799. Sjarkens skrog langs skiffens bane, hver meter fram til 40 m fra kaia med banens vannstand, ga 317 prøver med for lite vann og ned til −0,10 m under kjølen. Ved Evja ga samme forsøk 292 prøver og ned til 0,40 m. Kravet er 0,50 m pluss beregningsmargin. Forsøk med mindre konservativt søk (`soft` og `bare`, full skrogkontroll) og lokalt referansesøk med 3 m ruter fant ingen kort vei ved disse to stedene. Korteste sikre vei er ikke bestemt.
- Straumen–Engenes ga ingen vei for skiffen i `hvorfor.py` begge veier. `obsBridge` gir den 53 m lange brua en underkant på −0,10 m. Med akkurat dette dekket satt til 12 m i et isolert forsøk fikk skiffen bane begge veier (2,141 og 2,025 nautiske mil). Sjarken fikk fortsatt ingen bane. 12 m er en forsøksverdi. Ingen endring av brua. Finn virkelig seilingshøyde før eventuell tilpasning av både høyden i spillet og brua i 3D.

**Veipunkt uten bane.** Prøvd med sjarken, ett tegnet mål, `depart()` med prøveflagget og begge motorer i `42a8512281c2`. I sundet nord for Sørarnøy stoppet hun etter to spillminutter i bakgrunnen, 93 m fra start og 908 m før målet. Øst for Urangsvåg kom hun helt fram i bakgrunnen etter ni minutter. I sanntid sto hun som seilende etter 35 spillminutter begge steder, henholdsvis 76 og 96 m fra start. Ingen grunnstøting registrert i disse fire prøvene. `styrFind` forkaster årsaken ved avvisning og `styrPlan` beholder veipunktene, som bestemt i punkt 4. Den gamle styringen tar over.

### 17.12.2026, grunt ved et sjøpunkt i prøveversjonen

Jonas skrev «Jeg tror spillet i dag allerede har en slags funksjon som gir spillerne en beskjed om de prøver å lage manuelle ruter som er utrygge» og «Fortsett gjerne arbeidet i din anbefalte rekkefølge». Tolket som klarsignal til å prøve A i utkast #800. Punkt 4 får ett unntak bak `#autonav2`. Når hele skroget er sjekket og det er for grunt ved et avvist sjøpunkt på innkommende kurs, stopper Autonav og gir ruta tilbake til redigering. Spilleren velger selv nytt punkt.

- Før avgang ser `draftHazards` og `doAct` etter grunne etapper og skjær. «Ruta går over grunt vann» gjelder tegnet rute. Dialogen tilbyr å bruke Autonav og utelater derfor Autonav-etapper. «Kast loss likevel» godtar advarselen om etappen. Den nye kontrollen kan fortsatt stoppe Autonav ved selve målet.
- Når søket gir opp etter et skrogtreff med grunn, sjekker `planShallowEnd` i `17c-plan.js` den forespurte posisjonen med banens siste kurs, søkets lave vannstand, vanlig kjølkrav og null fart. Enden skal ligge innenfor én centimeter av punktet fordi banen avrundes. Dette sier hva som skjer på den innseilingen. Andre kurser eller vannstander kan gi andre svar. En generell avvisning, en hindring underveis, ukjent kart og en utløpt ventetid gir ikke denne beskjeden.
- `styrFind` fører `shallowEnd` videre til `styrPlan` og `styrLeg` i `17d-styr.js`. Svaret sjekkes mot båten, søket og punktet. `styrShallowStop` bruker `sailStop` til logg, melding og rutekopi. Punktnummeret gjelder ruta spilleren får tilbake uten banens hjelpepunkter. Ved avgang legges ingen delbaner inn før siste søk er ferdig. Med fortøyningene på blir båten i havna. Etter avgang blir hun liggende i sjøen som ved vanlig stopp. Driftsplan, retur, havnemål og stopp som allerede er i gang er unntatt. Ingen ny lagret tilstand.
- Før endringen feilet seks sjekker i `styr.test.mjs`. En sjuende viste deretter at en driftsplan kunne miste en annen bane. Prøvd også med flere punkt, flyttet mål under søk, fornyet søk, ukjent kart, manglende kaiplass og tidsavbrudd.
- I bygg `e1a206aabd57` med kartpakkene. Bruk `allesteder.py` sitt oppsett med lavvann, `benk.PREP` med vind 3 m/s fra 225°, `sund-sorarnoy` og `sund-urangsvag` fra `strekninger.json`, ett sjøpunkt og avgang som i `autonav2.py`. Etter tre minuttsteg under søket stoppet sjarken 0 m fra start begge steder i begge motorer. Opprinnelig sjøpunkt kunne redigeres i alle fire forsøk. Skiffen kom fram ved Urangsvåg begge ganger. Midt i punktet ved Urangsvåg målte `farbDepth` 16,38 m. Skrogkontrollen der ga grunn for sjarken og kyst21, fritt for skiffen.
- Egen prøve i Chromium med `doAct`, knappen i dialogen, melding på norsk og engelsk, dagbok, sletting og ny avgang. Uten flagget gikk sjarken videre etter «Kast loss likevel». Med flagget fikk spilleren WP1 tilbake. Prøvde å flytte punktet langs linja mot start, først 10 m og deretter det dobbelte til sjarken fikk bane. Første vellykkede forsøk var 10 m ved Sørarnøy og 80 m ved Urangsvåg. Fire egne seilaser til de flyttede punktene kom fram uten registrerte hendelser. Bakgrunn og sanntid brukte henholdsvis 6 og 5 spillminutter ved Sørarnøy, 5 og 4 ved Urangsvåg etter søket. Avstandene er eksempler, ingen regel for automatisk flytting.

Ved samling med #798 må avsnittet om `styrPlan` i `docs/systemer/autonav.md` få med unntaket. #798 har reservert den fila. Generer kodekartet på nytt når #794 har frigitt det.

**Neste delprøve før utrulling, avgang fra kai.** Fra Husøy med simulert avvisning og fra Sørarnøy (`mN2285`) til målet for `sund-sorarnoy` med ekte søk. Før første minuttsteg ble sjarken på Sørarnøy liggende i havn med ruta til redigering, men `S.stats.trips` økte med én. Etter to minuttsteg var kaiplassen gitt opp og båten ble liggende i sjøen med ruta til redigering. På Husøy ga avvisningen samme skille. Fra utstyrsbutikken i Urangsvåg til `sund-urangsvag` ga to forsøk «båt» og «trangt». Ingen bekreftelse på grunt ved punktet på disse innseilingene. Planen ble beholdt. Det ble ikke målt om båten kom fram fra disse kaiene.

I `06-services.js` bokfører `depart` avgangen før søket er ferdig. Telleren brukes av «Turer fullført» i `09f-merker.js`. Les også `provFill`, `lopDepart`, `loreDepart`, `tatTripStart` og `turDepart`. Proviant og kappløp er mulige følger ut fra koden, ikke målt i prøvene. Test en løsning som avklarer ruta før avgangen bokføres. Kontroller at godkjent avgang skjer én gang, også ved utsatt avgang, og at avbrudd, ny plan og lagring mens søket går er trygge. Behold dagens behandling av driftsplan og sjøtur. Samordne med #799 før endring i `05-vessels.js`.

Sluttprøve i denne runden med `python3 tests/run.py changed`, standardbygg `ec74f95fa714` og kartbygg `e1a206aabd57`. 8 207 enhetssjekker og alle fem spilltester grønne uten 3D (`boottest`, `trip2`, `autonav2`, `docktest`, `vhfui`). Ingen ny kjøring på hele kysten.

### 17.12.2026 · Kartplotteren før avgang

Jonas om rekkefølgen for spilleren 17.12: «spillet beregner ruten og viser den ferdige ruten i kartet» før «kast loss». Klarsignal «Flott. Kjør på videre.» Dette presiserer valg 2 og erstatter den tidligere beskrivelsen av punkt 4 i steg 143. Det gjelder kartplotteren med `#autonav2`. Spilleren kan fremdeles tegne selv og velge å gå på en varslet etappe. Velger spilleren Autonav i varselet, går kontrollen gjennom stoppene før avgang.

- `leiaTo` og `draftToLeia` i `03b-route.js` ber `styrPlot` i `17d-styr.js` beregne alle etappene. Kartet får punktene fra `planInto` først når skroget er kontrollert langs hele banen. Mislykkes ett søk, beholdes utkastet. Ingen overgang til gammel styring ved et mislykket søk her. WP0 hentes fra kaimanøveren. Tid, distanse og diesel i rutelista anslås langs kurvene med fartsgrenser. Trafikk og venting kan endre tiden.
- Ved «Kast loss» sjekker `styrClearG` start, båt, punkter, skjøter, mål, vannstand og skrog langs den viste banen. Bare den godkjente banen overføres til `S.plan.b2` i `08-actions.js`. Ved endret utkast eller ny åpning uten forhåndsvisningen i minnet må spilleren se over den nye beregningen og bekrefte på nytt. Et gammelt svar får ikke overskrive en endring gjort under søket.
- To valgfrie felt på den aktive planen følger den vanlige lagringen. `b2.plot` har avgangshavn og type kaiplass. `manual` hindrer et nytt banesøk i `depart` for en manuelt tegnet rute. Ved utsatt avgang kontrollerer `styrDue` banen igjen i minuttsteget før `depart` i `06-services.js` bokfører avgang. En sperret rute går tilbake til kartet. Prøvd med en kopi gjennom JSON, uten full skyprøve.
- Andre avgangsveier som går rett til `depart`, blant annet eksisterende motortester, har fortsatt egen planlegging. Avvik underveis og vikeplikt håndteres fortsatt av styringen. Denne runden gjelder hva som kan oppdages før avgang.

**Prøver i Chromium uten 3D.** Før rettingen feilet tre sjekker mot `eeafde252`. Kartplotteren viste to punkt ved Husøy og søkte på nytt ved avgang. I et mellombygg lå WP0 12,39 m fra starten, og anslag fra banen manglet. I kartbygg `45d12f29701e` viste `tests/autonav2.py` 25 identiske punkt, 0 m avvik ved start, ingen ny leting og én tur ved dobbelttrykk. Testen dekker også avvist søk, hindring før avgang, fiskestopp og endring av ruta.

- Ekstra seilas med samme Husøy-oppsett og minuttsteg. Trebåten gikk ut til sjøpunktet på 7 spillminutter (5,65 i anslått seilingstid), så inn til Husøy på 6 med alle 60 viste punkt i planen. Ingen registrerte hendelser. Ved utsatt avgang med simulert sperring ble alle 25 punkt igjen i kartet og 0 turer registrert. Uten sperring gikk hun én gang.
- Sjark med lavvann og vind som i forrige prøve. Kall `leiaTo` med målene i `strekninger.json` etter `benk.PREP`. `sund-sorarnoy` fra kai og sjø ble avvist som grunt. `sund-urangsvag` ble avvist som trangt fra kai og grunt fra sjø. Fire avvisninger, 0 turer. På `sorarnoy-ut` startet sjarken med de samme 85 punktene, én gang. Her målte vi starten, ikke ankomsten.
- Følg opp søket fra Urangsvåg til Bremnes. I ett forsøk på mellombygg tok en avvisning 36,6 sekunder. Mål hvor tiden går og om en farbar rute finnes. Mål også kostnaden ved synkron kontroll av en lang rute i minuttsteget. Gjenstår å sammenligne ankomsttid og dekning på hele kysten. Oppdater `docs/systemer/autonav.md` og kodekartet ved samling med #798 og #794.

**Sluttprøve av kartplotteren.** Standardbygg `4118f20bc6ae`, kartbygg `45d12f29701e`, Playwright 1.63.0 og systemets Chromium. 8 216 OK i 263 enhetsfiler. 10 av 11 utvalgte spilltester grønne uten 3D, med `boottest` grønn alene (først 520 av 720 spillminutter, så 720). Valgt rute, avgang, oppstart og seilas, utelatt blant annet handel og VHF som treffer samme store filer uten å bruke endringen.

`routetest` feilet på manuell avgang både før (`ec74f95fa714`) og etter, 47 av 48 OK alene. Første runde manglet også ett trykk i liggende visning. Kjent [sak #193](https://github.com/Grubleriet-AS/FishyBusiness-/issues/193). Etter tre trykk på felt 4 ved Finnsnes venter spillet med rette på svar om WP1–WP2 (2,9 m, skjær, grense 3 m). Testen svarer ikke. Verken testen eller varselet er svekket. Ekstra prøve med `#autonav2` og «La Autonav legge ruta» viste 42 punkter og 0 turer. Et simulert trykk straks søket var ferdig ga ingen avgang i én prøve. Ved nytt forsøk med 600 ms til visning og trykk på «Kast loss» startet båten én gang med samme mål (under 1 cm forskjell). «Kast loss likevel» startet med alle de tre tegnede punktene, og bare WP1–WP2 var merket utrygg.

### 17.12.2026 · Lange søk ved Urangsvåg

**Hva som tok tid.** Sjark, lavvann, 3 m/s fra 225°, samme oppsett som «Kartplotteren før avgang». `planBane` velger søk fra enden nærmest kysten. Her ble det Bremnes i begge retninger. Når innløpet ved Urangsvåg var stengt, lette første forsøk i over 5,5 millioner celler på utsiden. Første mildere søk prøvde over 6,6 millioner til. Med søk fra Urangsvåg gjennom en midlertidig endring i nettleseren tok de to avvisningene 4,6 og 1,9 s. Behovet er å kjenne igjen et stengt basseng i begge ender.

**Endring i `17c-plan.js`.** Før det grove søket sjekker `closedBasin` hvor langt båten kan komme fra hver ende. Det bruker det samme feltet for vann, bredde og høyde som det ordinære søket. Fire naboer er nok fordi et diagonalt steg krever begge sidene åpne. Et basseng teller bare hvis hele den sammenhengende flaten er undersøkt innenfor én fin kartflis med margin, uten å nå den andre enden. Ved fliskanten, etter 2 048 celler eller hvis årsaken er usikker, går vanlig søk videre. Det gjør også de vanlige forsøkene med mindre strenge krav til kartcellene ved grunn eller trangt løp. Alle foreslåtte baner må fortsatt gjennom skrogkontrollen. Ingen særregel for havna. Ingen endring i dybder, båter eller hindringer.

| Forsøk gjennom kartplotteren | Urangsvåg–Bremnes | Bremnes–Urangsvåg |
| --- | ---: | ---: |
| Før, `45d12f29701e` | 38,835 s | 37,031 s |
| Prøve etter grovsøket, `5d834c050188` | 9,960 s | 8,994 s |
| Før grovsøket, `77d05f753ffe` | 3,085 s | 0,585 s |

Én måling per retning per bygg i Chromium uten 3D. Returen i samme fane har varme kartdata. Andre jobber kan påvirke tidene. Begge retninger ble avvist med 0 turer. Siste bygg undersøkte 369, 972 og 972 celler i bassenget i de tre forsøkene. Tallene gjelder søket, uten arbeidet med kartdata og diagnose. Kontroll ved Sørarnøy ga 85 av 85 punkt ved avgang.

**Åpent innløp.** Med bare `05-vessels.js` fra #799 (`bea0fe4d2`) i egne bygg ble begge retninger seilbare. Både før (`fb46aec2588e`) og etter (`2a01fc82ff29`) måtte sjarken rundt et fortøyd fartøy. Lengdene forble 7 369 og 7 380 m. Ved avgang fulgte 253 av 253 og 273 av 273 viste punkt med. Det er #799 som åpner innløpet i forsøket. Endringen er ikke tatt inn i #800.

**Kontroll.** Samme prøve i `tests/unit/plan.test.mjs` med grunt vann rundt målet ga 57 171 undersøkte celler før (`d91565848`), 3 583 i mellomforsøket og 144 etter. Tilleggsprøve i Node med samme `planMake` før og etter på 360 konstruerte felt med varierende åpning, dybde, bruhøyde og bredde. Alle 330 funne stier var identiske og alle 30 avvisninger forble avvist. I tre sammensatte hindringer ble diagnosen «trangt» på innsiden i stedet for «bru» én gang og «grunt» to ganger på utsiden. `cause` beskriver funnstedet. Den beviser ikke at det bare finnes én årsak til avvisningen.

**Utsatt avgang.** Ekstra prøve på `2a01fc82ff29`. Sjarken med full fart fra butikken i Urangsvåg til Bremnes, lavvann og avgang tre spillminutter fram. Samme 253 viste punkt etter «Kast loss». Lagret plan kopiert gjennom JSON. Minuttsteget ved avgang tok 1 332 ms i én måling med andre jobber i gang. Det omfatter også arbeid utenom `styrDue`. Anslag på seilingstid var 31,1 minutter. Sjarken la til i Bremnes etter 33 spillminutter fra avgangen, uten en registrert hendelse. Mål hva selve kontrollen koster og hvor lenge skjermen står stille før en endring. Ikke ta bort skrogkontrollen.

### 17.12.2026 · Valen ved to avgangstider

`valen-inn` har den største forskjellen mellom funnet bane og det første søket uten dybdekrav i målingen med 375 kombinasjoner. Prøvd med samme sjark, startpunkt i sjøen, mål `rb207`, full fart og vind 3 m/s fra 225° i bygg `77d05f753ffe`. Bruk `allesteder.py` sitt oppsett uten å tvinge lavvann, lagre spillets egen `tideH` før `benk.PREP`, gjeninnsett den etterpå, sett `ALS_LOW=false` og bruk minuttsteget. Tidene er fra `gDate`. 7. juli 2027 kl. 08.48 er det laveste av tidevannsminimaene ved målet de første 30 døgnene fra 15. juni kl. 11.00 i prøven.

| Avgang | Vannstand ved målet over sjøkartnull | Vist rute | Resultat fra samme startpunkt |
| --- | ---: | ---: | --- |
| 08.48 | 0,33 m | 27,70 nm | I havn etter 169 min, kl. 11.37 |
| 10.00 | 0,53 m | 27,62 nm | Bare beregnet |
| 11.00 | 0,94 m | 1,80 nm | I havn etter 13 min, kl. 11.13 |

**Ventetiden prøvd i spillet.** Med utsatt avgang til kl. 11.00, JSON-kopi av planen og 132 minuttsteg drev sjarken 508 m. `styrAtOrigin` avviste den gamle banen ved avgang. Alle 145 punkt kom tilbake i kartet. Ny beregning fra faktisk sted ga 1,56 nm og 135 punkt. Første trykk viste ruta, andre startet turen. Med umiddelbar bekreftelse la hun til kl. 11.11, 26 spillminutter før direkte avgang. Ingen registrerte hendelser på de tre gjennomførte turene. Ingen bevegelse av spillerens mål.

**Tolkning.** Dette viser en betydelig forskjell ved ulike vannstander. Det sier ikke at 27,70 nm er den korteste trygge veien ved fjære. Tiden til ny bekreftelse er ikke medregnet. Undersøk først om slike omveier kan unngås med en annen avgang fra fast kaiplass. Et senere alternativ må velges av spilleren. Ikke lov automatisk avgang etter lang venting i sjøen. Avdrift kan gjøre den viste banen ugyldig. Dette er en observasjon, ingen ny funksjon i spillet.

**Seilas med flytebryggene fra #799 i eget prøvebygg** `2a01fc82ff29`. `benk.py --autonav ny --uten-cpu --strek urangsvag-bremnes,bremnes-urangsvag,urangsvag-inn --bat skiff,sjark,kyst21 --motor modell,bakgrunn`. Alle 18 turer fram og ingen registrerte treff eller sidefeil. Høyst ett spillminutt skilte motorene. Fra åpent hav inn til Urangsvåg tok søket med kyst21 73,071 s (11 653 772 celler), 13,01 nm og 78 spillminutter i begge motorer. Referansesøket fant ingen vei. Korteste trygge vei er fortsatt uavklart. Se nærmere på dette søket før utrulling.

**Tester i #800 uten #799.** 8 221 OK i 263 enhetsfiler. `autonav2` 20 OK, `trip2` grønn. `boottest` nådde 710 av 720 spillminutter under belastning og 720 av 720 alene, 4 OK. Playwright 1.63.0 med systemets Chromium uten 3D, standardbygg `bb822d82a2be`, kartbygg `77d05f753ffe`. Hele kysten er ikke prøvd på nytt. Ingen ny prøve på nettbrett eller iPhone.

### 17.12.2026 · Søket fra havet til Urangsvåg og tidsanslaget for Hopp

**Hva som tar tid.** I et separat prøvebygg med `05-vessels.js` fra #799 (`bea0fe4d2`) fikk kystbåten på 21 m en vei på 13,009 nautiske mil inn fra havet. Avstanden i luftlinje er 1,221. I en ny måling ba første søk om en mildere vurdering av grunnen etter 242 celler. Neste søk måtte ha mer kart og brukte 6,47 millioner celler før første forslag. Skrogkontrollen fant fem grunner og en båt som lå i veien. Omtrent 0,83–0,90 millioner celler til per nytt forslag. Til sammen 11 654 129 celler i det siste søket med alle forsøkene. Det er fortsatt for mye. Ikke spar tid ved å ta bort skrogkontrollen.

**Endringen i `planMake`.** Når alle naboene ligger inne på samme kartflis med samme oppløsning, leses tidligere svar rett fra flisa. Ved kantene og midtlinjene på en grov flis kan neste celle være finere. Der brukes de gamle oppslagene. Ingen ny grense for søket, ny kostnad for en sving eller endring av sikkerhetsmarginene. Nye grunner og fartøy som sperrer veien gir fortsatt nytt søk med nullstilt mellomlager.

**Prøve mot `8cfcb1d54`.** Testen av en lav bru i `plan.test.mjs` var rød med 490 536 oppslag og grønn med 171 380 for de samme 25 522 cellene. Den teller oppslag i tabellene i minnet, ikke nettverkskall. 360 konstruerte kart ga samme 330 veier og samme 30 avvisninger, også samme årsaker. Med #799 i begge bygg (`2a01fc82ff29` og `2425ac1074b2`) sammenlignet vi hele banen (`bane.Q`) før og etter, også fartsgrensene. Alle fire var like. Én kjøring av hvert bygg i Chromium med samme rekkefølge, med `benk.PREP`, `benk.ROUTE(true)` og `benk.SAIL('bakgrunn')`. Vind 3 m/s fra 225°. Alle fire kom til kai uten registrerte treff også etter endringen.

| Strekning | Båt | Før i sekunder | Etter i sekunder | Spillminutter til kai |
|---|---|---:|---:|---:|
| `urangsvag-inn` | kyst21 | 45,575 | 38,817 | 78 |
| `urangsvag-inn` | sjark | 14,110 | 13,191 | 62 |
| `urangsvag-inn` | skiff | 3,523 | 3,611 | 15 |
| `bremnes-urangsvag` | sjark | 6,091 | 5,343 | 33 |

Tidene varierer med last og hvilke kart som er inne. De 73 sekundene fra forrige runde er fra en annen kjøring. De kan ikke brukes som førmåling for disse tallene.

**Samme kartgrunnlag.** En lokal prøve tok vare på alle 130 meldingene til arbeidstråden under søket med kyst21 og kjørte dem om igjen i nye tråder. Svarene var identiske, også alle forespørsler om kartfliser. Tid inne i tråden i kjørerekkefølge før 31,216 s, etter 22,330 s, etter 23,504 s, før 28,253 s. Rundt 23 % mindre i snitt i disse to parene. Henting av kart, kontrollen på skroget og kaimanøveren kommer i tillegg.

**Hvorfor ikke følge småbåten rett inn?** Med `farbPose` hver andre meter på de to kortere banene, unntatt 150 m ved hver ende, og kystbåtens mål ved lavvann, uten fartsavhengig nedsynking eller andre båter, bryter begge banene kravene til vann under kjølen og fri høyde under ei bru. På småbåtens bane ligger brua ved `dekk#198945,1376124`, på sjarkens ved `dekk#197116,1371531`. Dette viser at disse banene ikke kan gjenbrukes direkte. Det beviser verken at kartets høyder er riktige eller at den lange veien er den korteste trygge.

**Et åpent punkt fra samme måling.** Sjarkens egen bane ga to prøver under 0,50 m kjølklaring ved `3889,27472`, den første på 0,484 m. Det er fortsatt vann under båten. Se på avstanden mellom prøvene i `farbSweep` og sammenlign med `farbPose` på akkurat dette strekket. Ikke bruk 0 registrerte treff som bevis på at sikkerhetsmarginen holder overalt.

### 17.12.2026 · Hopp målt mot faktisk ankomst (grunnlag for steg 145)

Jonas opplyser at Hopp er det mest solgte produktet. Ingen salgsdata lest. Behold skillet mellom tiden kartplotteren bruker på å lete og tiden en seilas tar. Bare den siste kan spares ved å hoppe. Ikke bruk en omvei som grunnlag for høyere pris hvis det finnes en kortere trygg vei.

**Gjenta prøven.** I et lokalt kartbygg med hele kysten, bruk en ny mappe per kjøring. Første kommando prøver #800 alene. Den andre trenger også flytebryggerettingen fra #799 i bygget.

```sh
python3 tools/autonav/benk.py --autonav ny --uten-cpu --uten-fasit --motor bakgrunn --hopptid --strek finnsnes-botnhamn --bat sjark --ut ../hopp-nord
python3 tools/autonav/benk.py --autonav ny --uten-cpu --uten-fasit --motor bakgrunn --hopptid --strek urangsvag-inn --bat kyst21 --ut ../hopp-sor
```

`--hopptid` er valgfri. Den kan være tung på lange turer. Den spør `hopRun(false)` med båten holdt som ved åpning av kortet for hvert spillminutt under seilas. Legger tilbake fart og hold med en gang. Ingen butikk, kjøp, tildeling eller Stripe. I `turer.jsonl` har `bakgrunn.hopptid` ett svar per måling med tid siden start (`at`), anslått resttid i spillminutter (`min`), avrundede virkelige minutter (`realMin`) og kronebeløp (`kr`). Etter ankomst kommer `minSailed`, `realSailed` og `krSailed` fra faktisk resttid med den samme prisfunksjonen. Sjekk også at turen kom fram uten feil. Ingen prissammenligning ved avbrudd eller hvis neste stopp ligger før målet.

**Hva som skiller.** `06j-hopp.js` bruker `sailV` fra punkt til punkt. Autonav 2.0 bruker `baneV` og `baneCap` langs kurven, også i bakgrunnen. Små tidsforskjeller kan gi ett helt minutts forskjell ved avrunding og dermed en krone. Første prøve hvert 15. minutt fanget ingen prisforskjell ved Urangsvåg. Ved å spørre hvert minutt fant vi disse fire tilfellene på fem turer i alt.

| Bygg og tur | Spillminutt etter start | Anslag / faktisk i spillminutter | Kr fra anslag / faktisk |
|---|---:|---:|---:|
| #800 `0c793e72b45d`, Finnsnes til Botnhamn, sjark | 2 | 128 / 129 | 16 / 17 |
| Med #799 `2425ac1074b2`, inn til Urangsvåg, kyst21 | 22 | 57 / 56 | 8 / 7 |
| Samme | 28 | 51 / 50 | 7 / 6 |
| Samme | 34 | 45 / 44 | 6 / 5 |

130 målepunkter i nord og 187 i sør. I sør også sjark og skiff fra havet og sjark fra Bremnes, som alle hadde samme pris uansett tidskilde. 23 av 317 anslag avvek på avrundede virkelige minutter. Målepunktene på hver tur henger sammen. De viser ingen andel av kjøp i det levende spillet. Dette er en prøve med den nye Autonav, ikke en påvist feil i betalinger hos spillerne.

**Lokal prøve av en felles klokke.** En separat måling utenfor repoet tok startposisjonen fra `BK.banePre`, gikk i steg på ett sekund som `baneSail` med `baneV`, og brukte en lokal kopi av `baneCap` med klokkeslettet for hvert framtidig spillminutt og eget mellomlager. Ingen endring av spillets klokke. I de samme 317 målepunktene traff den gjenværende antall spillminutter nøyaktig hver gang. Prøven gjelder enkeltturer i svak, fast vind ved lavvann. Den håndterer ikke utløp av trim, sammensatte turer, viking, tidsbruk på telefon eller faktisk betaling. Den er ikke en ny prisberegning i spillet.

**Før steg 146.** Behold endringen av tidskilden i steg 145 i egen PR med Jonas' godkjenning. La spillet og Hopp bruke samme beregning uten å endre satser eller betalingsflyt. Kontroller også hold og gjenopptakelse, neste stopp, midlertidig trim, ruter uten ny bane, vekslende vær, fiskens kvalitet og leveringen av et kjøpt hopp. Kortet skal ikke kunne endre båten, ruta, annen flåte eller lagringen under tidsanslaget. Ikke sett Autonav 2.0 som standard mens dette er uavklart.

**Verktøy.** Den nye målingen i benken var rød først i `benktur.test.mjs`. De to kommandoene over gjenskapte alle fire prisforskjellene. På Finnsnes–Botnhamn var ruta og hele resultatet i bakgrunnen uendret med og uten målingen etter at det valgfrie feltet var tatt ut. `--hopp` er fortsatt forskyvningen for `--hver` i havnelista.

**Kontroller før endring av dybdemålingen.** 8 223 OK i 263 enhetsfiler. Etterpå 21 OK i `benktur.test.mjs` med fem nye sjekker for Hopp-målingen. Playwright 1.63.0 med systemets Chromium uten 3D, `boottest` 4 OK, `autonav2` 20 OK, `trip2` til kai, `hopptest` 24 OK. Standardbygg `7ba598417931`, kartbygg `0c793e72b45d`. Det gjenstår full kyst, trafikk, telefon og krysskontroll.

### 17.12.2026 · Kjølklaringen mellom kontrollpunktene

**Slik ble funnet over prøvd.** I samme prøvebygg med #799 (`2425ac1074b2`) så vi på sjarkens egen bane fra havet inn til Urangsvåg. Med `farbPose` for hver 5 cm fra 9 654 til 9 694 m langs banen var 151 av 801 målinger under kravet på 0,50 m. Minste målte klaring var 0,401 m ved 9 680,6 m. Her gikk hun langsomt (1,5 m/s), og målingen krevde ingen ekstra dybde for farten. Hun var fortsatt klar av bunnen. Kontrollen under planleggingen gikk rett fra 9 678,44 til 9 685,24 m.

**Hva som endret seg i `17-farbar.js`.** På åpent vann kan `farbSweep` gå et stykke av gangen når den har god avstand til kysten og faste hindre. Selv når skrogets lengde dekker stykket, treffer ikke alle målepunktene under skroget det grunneste stedet. Nå suppleres dybdeprøvene med høyst 30 cm mellomrom på et langt steg hvis én av endene har mindre enn én meter til overs utover kravet, eller steget ender ved den tette kystkontrollen. Én meter styrer hvor vi tar ekstra prøver. Den er ikke et nytt krav til kjølklaring. Vi beholder de gamle kontrollpunktene og bruker fortsatt samme dypgang, tidevann, nedsynking og regel for egen kaiplass. Ukjent dybde stenger fortsatt. En smal grunne mellom to dype målinger kan fortsatt kreve annen dekning.

**Berørte systemer.** `baneFriG` bruker sveipet på rette strekk og buer. Det går videre til `planBane`, alternativene, sjekken av vist rute før avgang og søk ved ny hindring. Ingen nye data i plan, lagring eller meldinger. Samme måling gjelder også når verktøy ser etter en renne. I `farbar.test.mjs` er begge endepunkter gode. Kjølklaringen mellom dem er for liten. Begge retninger var røde før rettingen, grønne etterpå, og samme grunne med tilstrekkelig vann er fortsatt åpen. Resultatene for Hopp over gjelder banene før denne endringen.

**Kontroll mot den samme grunna.** I det nye prøvebygget `5a8a3ea0c30e` med flytebryggene fra #799 ga begge de gamle forsøkene på å passere grunna nytt søk. Den ferdige banen for sjarken ble 17 436,15 m mot 17 406,84 m før. Det er 29,31 m lengre. Ny prøve ved det samme antallet meter langs ruta ga 0 av 801 målinger under kravet. Nærmeste punkt på ny bane var 80,26 m fra båtens tidligere posisjon ved 9 674 m. For hver 5 cm langs 100 m rundt dette nye punktet fant vi ingen brudd i 2 001 prøver. Laveste målte klaring der var 2,38 m. En ekstra sjekk med `farbPose` for hver 25 cm på resten av banen uten de første og siste 150 m fant ingen treff, med nedsynking fra banens fart. Det er stikkprøver i spillkartet.

**Siste prøve med tettere måling.** Benken med `--motor bakgrunn,modell --hopptid --uten-fasit --uten-cpu` i prøvebygget med #799 (`5a8a3ea0c30e`) ga alle seks til kai, ingen registrerte treff og ingen sidefeil. Inn fra havet ved Urangsvåg tok sjarken 62 spillminutter i bakgrunnen og 61 i båtmodellen, kyst21 brukte 78 i begge og småbåten 15 i begge. #800 alene på Finnsnes–Botnhamn (`0e862e4e4273`) og disse tre turene i sør viste igjen de fire prisavvikene. Den lokale prototypen for Hopp er bare prøvd før denne siste endringen.

**Regresjon.** 8 232 enhetssjekker i 263 filer uten feil, kjørt i tre grupper med overlappende navnefiltre og talt én gang per fil. Playwright 1.63.0 og systemets Chromium uten 3D. Standardbygg `614c2c2bd794` og kartbygg `0e862e4e4273`. `autonav2` 20 OK, `hopptest` 24 OK og `boottest` 4 OK. `trip2` fikk tidsavbrudd på «Ta over båten» i parallellkjøringen, før ruta ble lagt. Kjørt alene endte den ved kai på Finnsnes uten sidefeil. Uendret tidsgrense. Hele kysten og fysiske telefoner er ikke prøvd i denne runden.

**Ventetid i siste prøvebygg med #799.** Beregningen for kyst21 inn til Urangsvåg tok 33,872 s uten andre tester og 70,146 s under last. Ventetiden må fortsatt ned.

### 17.12.2026 · Tidligere kartutvidelse og arbeid ved kai

**Før endringen.** Kyst21 inn til Urangsvåg med flytebryggene fra #799. I en lokal måling av arbeidertråden hadde søket undersøkt 5 637 205 celler før det ba om et større oversiktskart. Etter at det første forslaget var klart, forkastet skrogkontrollen fem forslag på grunn av dybden og ett på grunn av en båt. Hvert nytt søk undersøkte mellom 832 161 og 896 632 celler til. En prøve med mindre søk ga feilaktig «ingen vei» og ble lagt bort.

**Når lønner det seg å be om mer kart?** Dersom det første ordinære søket når grensen og oversiktskartet nå viser en omvei, sammenligner `planMake` det nye avstandsanslaget med korteste tenkelige vei via kartkanten. Speil målet om hver av de fire kantene og ta den korteste avstanden fra start til et speilbilde. En kortere vei utenfor kartet er da verdt å undersøke hvis anslaget er større. Dette styrer når `needCo` sendes. Det er ingen garanti for korteste vei. Samme grenser for antall kartutvidelser og søk som før. Hvis det større kartet mangler, søker båten videre med det hun har.

**Prøve med lav bru.** I en konstruert skjærgård så planleggeren bare nordenden av øya på det lille kartet. Før gikk hun 1 064 m nordom også når større kart var tilgjengelig. Etter går hun 738 m sørom, fortsatt 1 064 m nordom uten det store kartet. Fast test i `tests/unit/plan.test.mjs`. I 144 lokale varianter av én konstruert øy med ulike ender, kartgrenser og søkegrenser ble 61 ruter kortere. Ingen ble lengre eller gikk tapt. Dette er ikke et utvalg av spillernes ruter.

**Manøvrering ved kai.** `planHavnG` sjekker rekkevidde og kostnad før den prøver skroget i kartet. Samme kø og samme regel for sted og kurs som før. En bevegelse må fortsatt bestå de samme prøvene før den kan bli den beste veien til stedet. I en lokal sammenligning med 180 konstruerte kaimanøvre var svarene identiske, 27 baner og 153 uten bane innenfor prøvens grense. Antall kall til `free` gikk fra 1 826 366 til 993 284. Den faste testen sjekker at søket fortsatt prøver midtpunktet på vei fram, og at det ikke prøver en dyrere vei tilbake til start.

**Måling i spillet.** Samme tur fra havet med kyst21, separat prøvebygg med `05-vessels.js` fra #799. I en enkeltkjøring per versjon uten andre tester gikk beregningen fra 33,872 s (`5a8a3ea0c30e`) til 21,866 s (`2f9baad57ba4`). Søket ba om større kart etter 2 536 778 celler. Totalt 7 061 573 mot 11 654 129 celler, 120 mot 119 fliser. Samme seks hindringer, samme 13,009 nautiske mil og identisk SHA-256 av `bane.Q` før og etter. 78 spillminutter til kai. Dette er en krevende enkeltreise i Chromium på testmaskinen. 22 sekunder er fortsatt for lenge.

**Etterprøving.** I prøvebygget med #799 ble alle seks turer til Urangsvåg fullført uten treff eller sidefeil. Sjarken brukte 61 spillminutter i modellen og 62 i bakgrunnen. Kyst21 brukte 78 og småbåten 15 i begge. Hele `bakgrunn.hopptid` var lik før og etter på alle 155 målepunkter. De tre kjente avvikene på én krone for kyst21 står igjen til steg 145. Beregningen for kyst21 tok 66,378 s under belastning. Kjør med `tools/autonav/benk.py --autonav ny --strek urangsvag-inn --bat sjark,kyst21,skiff --motor bakgrunn,modell --hopptid --uten-cpu --uten-fasit --ut <mappe>`.

I #800 alene (`b20f74328eb8`, med vektorkart) ga `--bare-rute` for `reine,bru-storvalen,bru-saltstraumen,straumen-engenes,engenes-straumen,bru-straumen` med de samme tre båtene samme fordeling som tidligere i steg 143. Sju ruter med uendret lengde til tre desimaler i nautiske mil, ni avvisninger og to kombinasjoner der stedet ikke tar kyst21. Ingen seilaser i denne prøven. Søkegrensen er fortsatt nådd for kyst21 ved Reine og Storvalen og for sjark og småbåt fra Engenes til Straumen. Dette er uavklart farbarhet.

**Tester.** To nye sjekker feilet på `1fb6fabdd` og gikk grønt etter endringen. 8 235 enhetssjekker i 263 filer gikk grønt (tre grupper, talt én gang per fil). Playwright 1.63.0 med systemets Chromium uten 3D. `autonav2` 20 OK, `trip2` OK i standardbygget `6abcb07fc602`. I kartbygget fikk `boottest` 127 av 720 spillminutter og manglet «Mens du var borte» under belastning. Alene på samme bygg med uendret tidsgrense fikk den 720 minutter, viste meldingen og ga 4 OK. Ikke prøvd på fysisk telefon eller langs hele kysten i denne runden.

### 17.12.2026 · Storvalen og Reine med kystbåten

**Hvorfor en farbar vei ble borte.** På `7921c17cd` brukte søket under Storvalen 3 004 340 celler og ga opp begge veier med `kyst21`. Mellom Reine og Reine utstyrsbutikk ga det «søket ble for stort» og «for trangt» på returen. På den korte turen var kravet i spillets høydemodell ca. 6,78 m med én meter klaring etter tidevannsjustering. Søket rundet det opp til 7 m og dekket ned til hele kvartmeter. Det høyeste stykket var for smalt når de lavere nabostykkene også telte innenfor 8 m. En prøve med bare mer presis sammenligning ga alle fire rutene.

**Endring.** Søkefeltet tar nå vare på brøkdelen av kvartmeteren i `du` der det er brudekke (62 500 ekstra byte per kartflis på 250 × 250 celler). Det laveste dekket vinner uansett rekkefølge, rundet ned til 1/64 m. Høydekravet sammenlignes uten avrunding. Samme sikkerhetsmargin, skrogsjekk og modell for båt, bru og vannstand som før. Dette er spillhøyder. Virkelige seilingshøyder og `PLAN.realAir` hører til 141b.

**Kontroller.** To av 175 sjekker i `farbar` feilet på gammel kode, blant annet passasjen med 6,87 m over et krav på 6,78 m. Alle gikk grønt etterpå. 6,77 m er fortsatt stengt. Ved Storvalen sammenlignet `FARSJ.field` feltet med geometrien ved 12 000 cellemidtpunkter per oppløsning (670647, 512391, halvside 70 m, frø 7). Med gammel `farbFieldBuild` i samme bygg avvek 217 dekkhøyder ved 2 m og 64 ved 4 m fra den nye presisjonen. Nå avviker ingen. Ved 2 m måtte kartet hentes på nytt både før og etter. Bare fullførte målinger er talt.

**Dekning.** I bygg `b6ab672f56de` med vektorkart ga samme seks strekninger og tre båter som i forrige avsnitt ni ruter, sju avvisninger og to kombinasjoner over stedets lengdegrense. De sju tidligere rutene beholdt lengden til tre desimaler. Bare kystbåten ved Storvalen og Reine fikk ny vei. De sju avvisningene er ved Straumen. Underkanten der står fortsatt på −0,10 m. Ikke åpne sundet på grunnlag av et forsøk med oppdiktet høyde.

**Seilas.** `benk.py --autonav ny --motor modell,bakgrunn --bat kyst21 --uten-fasit --uten-cpu --hopptid` på `bru-storvalen` og `reine`, også med fra og til byttet i minnet. Begge motorene nådde målet på alle fire strekningene, uten treff eller inngrep. Under Storvalen 0,486 nautiske mil begge veier, 4 og 5 spillminutter i henholdsvis modell og bakgrunn. Ut til butikken 3,120 nautiske mil på 26 minutter med begge. Tilbake 3,085 på 25 og 26. For Hopp ga alle 60 sammenligninger 5 kr både med beregnet og med faktisk gjenværende tid i bakgrunnen. Tidene avvek med opptil tre spillminutter. Prøven dekker bare minsteprisen. Ingen kjøp.

**Kartplotteren.** I en separat prøve med vanlig tidevann valgte vi målet med `leiaTo` og startet med handlingen for «Kast loss». Begge veier lå kystbåten i havn uten aktiv plan til avgangen ble bekreftet. Alle 145 og 99 viste rutepunkter ble med uendret i planen. Begge turene tok 26 spillminutter til rett kai, uten hendelser.

**Begrensning ved brua.** Dagens `obsAir` bruker lengde × 0,35 for denne båten, altså 7,35 m pluss 1 m. I søket justeres også for tidevann. I en egen negativ kontroll slo vi på `PLAN.realAir` bare i nettleseren. Da ble kravet 10,56 m fra `VESSELS` pluss 1 m og søket avviste Storvalen i begge retninger. Verken brudata eller hvilken av de to modellene spillet bruker er endret. Verifiser bru og båt sammen før modellbytte.

**Tidsbruk.** Ved en ny kjøring uten de andre testene tok det 10,94 s fra målvalg til rute ut og 5,34 s tilbake i samme fane. Handlingen for «Kast loss» tok henholdsvis 1,78 og 0,80 s. Én måling i hver retning på testmaskinen, uten 3D.

Ved en separat måling rundt `farbRunA` tok de fire kallene til `planHavnG` til sammen 5,11 av 9,98 s ut mot tre kall og 0,77 av 5,22 s hjem. Ved «Kast loss» tok `styrClearG` 1,73 av 1,80 s ut og 0,58 av 0,62 s hjem. Tidene inkluderer venting mellom arbeidsøktene i nettleseren. Undersøk først hvorfor manøveren ved kai prøves så mange ganger, og behold kontrollen av den viste ruta.

**Tester.** 8 242 enhetssjekker i 263 filer (tre grupper, talt én gang per fil). Playwright 1.63.0 med systemets Chromium uten 3D. `autonav2` 20 OK, ingen sidefeil. `boottest` og `trip2` grønne i standardbygget `b662cc66c355`.

### 17.12.2026 · Lokale oppslag ved kai

**Hva tok tid ved Reine?** På `2c0187528` kom havnesøket fram til to forskjellige tilkoblingspunkt ved hver kai på vei ut. Dermed trengtes fire manøvrer i søket. Søkene prøvde skroget 16 589 ganger. Etter å ha fjernet like posisjoner med lik kurs innenfor hvert søk sto vi igjen med 16 462. I en egen profil i Chromium lå 1 892 av 4 614 målepunkter i `planHavnG` direkte i `onUnitGround`. I en ny profil etter endringen var det 47 av 1 662. For hvert punkt på eller nær et anlegg kunne spillet lese alle 368 anlegg i landet.

**Endring.** `harbourNear` legger allerede hvert anlegg i egen 200 m-rute og de åtte rundt. `onUnitGround` leser nå bare anleggene i ruta til prøvepunktet. Et verft kan telle inntil 200 m unna langs hver akse, andre anlegg inntil 120 m. Derfor er også et anlegg på den andre siden av en rutegrense med. Samme kontroll av kaia og fyllingen for hvert aktuelt anlegg. Selve rutesøket, skrogprøvene, antall manøvrer og siste kontroll ved avgang er uendret. Oppslaget brukes også uten `#autonav2`.

**Prøve mot gammel kode.** Med ferdig bygd indeks leste prøven i `tests/unit/farbar.test.mjs` fremdeles et fjernt anlegg på gammel kode. Etter endringen ble det null slike lesinger, og alle 179 sjekkene gikk grønt. Den faste prøven sammenligner også svarene med full gjennomgang ved alle anlegg, inkludert verft og land i nabocella. En separat sammenligning i Node brukte et 10 m rutenett fra −200 til +200 m om hvert anlegg og 30 ekstra oppslag på og 1 mm til begge sider av nærmeste rutegrenser. 629 648 oppslag ved 368 anlegg, derav 129 verft. Begge utgaver svarte land 10 057 ganger og var enige ved hvert oppslag.

**Kartplotteren.** Bygg med vektorkart `b6ab672f56de` og `e741d5e07a38`, Playwright 1.63.0 med systemets Chromium uten 3D. Ved Reine brukte kystbåten de samme 145 og 99 punktene og de samme kurvene i begge bygg. Fra mål til synlig rute tok det 12,17 mot 6,54 s ut og 5,69 mot 4,76 s tilbake. Havnesøkene alene tok 6,19 mot 1,61 s ut og 0,87 mot 0,32 s tilbake. Begge ganger lå båten i havn til «Kast loss» og nådde riktig kai på 26 spillminutter hver vei. Én måling per retning og bygg med telling av skrogprøvene. Andre oppgaver på testmaskinen påvirker tiden.

**Sjøprøve.** Samme fire strekninger som ved bruprøven, begge motorer og `--hopptid`. Alle åtte nådde målet uten inngrep eller treff. Samme rutepunkter, ruteform, seilt lengde, forbruk og ankomstminutt som sist på hver motor. Samme 60 Hopp-målinger, bare minsteprisen.

**Flere kaier.** I en ny nettleserprøve sammenlignet vi selve punktene og kurvene (hele `wps` og `b2.legs`) med gammel `onUnitGround` hentet fra `2c0187528` i samme bygg. Begge veier ved Reine (kyst21), Engenes–Engenes verft (sjark) og Ålesund verft–Ålesund (skiff) var de identiske. Alle seks planene ventet på «Kast loss», beholdt punktene ved avgang og kom til riktig kai uten hendelser. Dette ble prøvd to ganger med motsatt rekkefølge, til sammen 24 seilaser. 11 av de 12 sammenligningene ga kortere tid til synlig rute. Tid i sekunder fra målvalg til visning i kartet (gammel → ny).

| Strekning | Ny først | Gammel først |
|---|---|---|
| Reine til butikken | 31,40 → 16,30 | 20,99 → 11,58 |
| Tilbake til Reine | 13,60 → 13,05 | 8,85 → 7,08 |
| Engenes til verftet | 6,93 → 4,24 | 4,61 → 1,96 |
| Tilbake til Engenes | 4,86 → 1,74 | 4,36 → 2,21 |
| Ålesund verft til Ålesund | 9,62 → 10,08 | 9,01 → 8,82 |
| Tilbake til verftet | 7,17 → 6,56 | 5,77 → 2,55 |

Andre tester kjørte samtidig i begge runder. Tidene varierer med maskinbelastningen. Forskjellen ut fra Ålesund verft skiftet fortegn. Mål på nettbrettet før vi sier noe om ventetiden der.

**Kalender, se #803.** `kalendertest` feilet i standardbygget `6a8dca5952f5`, også ved omkjøring alene. Samme avvik i resultatkontrollen i én av to kjøringer på uendret `2c0187528` (bygg `b662cc66c355`). 2025-resultatet var 298 400 kr i begge bygg. I den røde målingen trakk testen ut 59 669 kr i kostnader fra 2026, men samlet kostnad som den hadde lest tidligere var fortsatt 300 000 kr fra 2025. Testen setter nettleserens `Date.now` til 17.11.2026, mens `worldSync` henter datoen fra testserverens HEAD-svar. Spillet var allerede i juni 2026 da testen skulle spille til 3. januar. I en separat prøve med samme dato på HEAD-svaret til `?clock=` som i nettleseren stoppet spillet 3. januar kl. 06 og alle fem sjekkene gikk grønt. Ordinær test er fortsatt rød. Ingen endring av testen eller kalenderen.

**Tester.** 8 246 enhetssjekker grønne i 263 filer (tre grupper, talt én gang per fil). Kjørte nettleserutvalget fra `changed_tests()` med `smoke`, pluss `autonav2` og `havnland`. Ni grønne av ti, inkludert 44 sjekker av avgang i `utfrakai` og sju i `unittest` med 3D i åtte havner. Bare `kalendertest` rød, se over.

### 17.12.2026 · Båt og bru må prøves sammen før steg 141b

**Behold dagens regler til vi har sjekket passasjene.** Med modellhøydene alene mistet vi seks av 60 ruter. Alle seks går under Storvalen, fire av dem mellom Reine og utstyrsbutikken. Med 12 m ved Storvalen fant vi alle seks igjen. Til verftet i Ålesund ble kystbåtens rute 66 % kortere med anslaget for Steinvågbrua. Forsøket endret bare nettleserminnet. Det dekker tre båter og et utvalg steder. Det avgjør ikke om alle hjemmehavner og kaiplasser forblir tilgjengelige.

**Fire forsøk på samme bygg.** `e741d5e07a38` med vektorkart, `tools/autonav/benk.py --autonav ny --bat skiff,sjark,kyst21 --bare-rute --uten-fasit --uten-cpu`, vind 3 fra 225°, benkens faste vannstand. Alle 15 `bru-*`, begge retninger mellom Straumen og Engenes og begge veier på `reine`, `alesund-verft` og `sandshamn-verft` (bytt fra og til i minnet for retur). Av 69 kombinasjoner per forsøk stoppet stedets 15 m-grense kystbåten to ganger før søk. Alle kjøringene uten sidefeil.

| Forsøk | Båthøyde og tidevann i planBoat | Bruer | Rute av 67 |
|---|---|---|---:|
| A | Dagens lengderegel med fratrekk for høyvann ved start | Dagens | 60 |
| B | VESSELS.air med samme fratrekk og gulv på 0,5 m | Dagens | 54 |
| C | PLAN.realAir på, uten fratrekk på båten | Dagens | 54 |
| D | Som C | Prøvehøyder på 17 dekker | 60 |

I alle fire trekker `farbUnder` fra høyeste astronomiske tidevann lokalt ved brua. Med 1 m reserve trenger skiff, sjark og kyst21 henholdsvis 3,07, 9,61 og 11,56 m i C og D. Benkens felt `air` fra `obsAir()` viser fremdeles den gamle regelen. B og C ga de samme seks bortfallene. Det holder altså å endre båthøyden for å utløse dem.

**Alle endringer i funnet rute eller lengde** i nautiske mil, avrundet til 0,001. × betyr at søket ikke fant rute. På de øvrige 49 søkene var resultat og avrundet lengde like. Sju av disse manglet rute i alle forsøk, alle ved Straumen (tre i sundet og to hver vei til og fra Engenes).

| Strekning | Båt | A | B | C | D |
|---|---|---:|---:|---:|---:|
| alesund-verft | sjark | 1,687 | 5,013 | 5,013 | 1,687 |
| alesund-verft | kyst21 | 5,035 | 5,035 | 5,035 | 1,729 |
| alesund-verft-retur | sjark | 1,709 | 4,972 | 4,972 | 1,709 |
| alesund-verft-retur | kyst21 | 5,013 | 5,013 | 5,013 | 1,706 |
| reine | sjark | 3,077 | × | × | 3,077 |
| reine | kyst21 | 3,12 | × | × | 3,116 |
| reine-retur | skiff | 3,059 | 3,059 | 3,062 | 3,059 |
| reine-retur | sjark | 3,069 | × | × | 3,07 |
| reine-retur | kyst21 | 3,085 | × | × | 3,101 |
| bru-honebrua | sjark | 0,486 | 3,936 | 3,936 | 3,936 |
| bru-steinvag | sjark | 0,491 | 6,286 | 6,286 | 0,491 |
| bru-steinvag | kyst21 | 6,326 | 6,326 | 6,326 | 0,492 |
| bru-reksund | sjark | 1,497 | 2,375 | 2,375 | 2,375 |
| bru-reksund | kyst21 | 1,534 | 3,43 | 3,43 | 3,43 |
| bru-henningsvar | sjark | 0,492 | 1,948 | 1,948 | 0,492 |
| bru-henningsvar | kyst21 | 0,493 | 1,956 | 1,956 | 0,493 |
| bru-storvalen | sjark | 0,486 | × | × | 0,488 |
| bru-storvalen | kyst21 | 0,486 | × | × | 0,486 |

**Kildene og forsøket.** Fra kystens vektorkart tok vi dekkene som krysser linja mellom hvert par prøvepunkter. Ved to parallelle dekker må båten under begge. I D beholdt vi pilarene, bredden, endehøyden og formen i `obsBridge`. Vi justerte buen slik at den største av de frie høydene på stykker på inntil 8 m, etter `farbHat`, ble lik prøvehøyden. Vi kontrollerte verdien for alle 17 i nettleseren. Dette er en følsomhetsprøve. Verken plassering av høyeste spenn, bredde på åpningen eller høydenes referansenivå er bekreftet i virkeligheten.

| Bru | Dagens største frihøyde ved høyvann i spillet (m) | Vegbane NN2000 (m) | Prøve (m) | Kilde til prøven |
|---|---:|---:|---:|---|
| Karmsund | 24,37 | 48,09 | 45 | OSM w26943673 |
| Puddefjord, to dekker | 12,66 / 12,66 | 30,00 / 29,90 | 26 / 26 | OSM a11798071 |
| Marøyvegen | stengt | 7,75 | 5,05 | anslag |
| Hønebrua | 4,75 | 7,19 | 4,49 | anslag |
| Steinvågbrua | 4,71 | 20,16 | 16,06 | anslag |
| Stavanger bybru | 37,32 | 28,12 | 24,02 | anslag |
| Sørsund | 13,48 | 41,05 | 36,85 | anslag |
| Reksundveien | stengt | 4,52 | 1,82 | anslag |
| Nærøysund | 23,46 | 46,69 | 41 | OSM w26263137 |
| Saltstraumen | 25,84 | 47,13 | 42,93 | anslag |
| Henningsvær | 7,81 | 21,78 | 18 | OSM w71849877 |
| Storvalen | 7,01 | 15,69 | 12 | OSM w75118329 |
| Straumen, Andørjaveien og nabodekket | 4,59 / stengt | 6,52 / 4,52 | 3,82 / 1,82 | anslag |
| Sortland | 31,93 | 35,20 | 31,00 | anslag |
| Tromsø | 34,89 | 40,19 | 35,99 | anslag |

© OpenStreetMap-bidragsytere ([ODbL](https://www.openstreetmap.org/copyright)), `seamark:bridge:clearance_height` i releasen `sjomerker-kilde`. Vegbane fra Statens vegvesen, [NVDB Vegnett Pluss](https://kartkatalog.geonorge.no/metadata/97e6a869-8dd4-4379-bf39-f7d7dbf94863) ([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)), kommuneuttrekk i SOSI 5973 hentet 17.12.2026. Høyeste punkt på tilhørende veglenker med MEDIUM L. Anslagene bruker fratrekkene i «Bruene: kilden». Alle OSM-tallene er minst 1 m under vegbanen. Medianfeilen i den tidligere kalibreringen av anslagene var 1,3 m. Å åpne et nytt løp på anslag alene kan derfor spise opp hele sikkerhetsmarginen.

**Tre kontroller før valg av regel**

- Storvalen har bare 0,44 m til overs for kystbåten etter reserven, selv ved beste del av dekket. Ved 11,50 m i stedet for 12 m fant sjarken fortsatt rute på kortprøven. Kystbåten fikk «søket ble for stort». Kontroller fri høyde og seilbart spenn. Et avbrutt søk beviser ikke at havna er stengt.
- Reksund viser hvorfor hele leia må med. Dagens omvei krysser Tjønnøybrua. Med den brua uendret i D gikk sjarken og kystbåten enda lenger rundt. I en ny prøve med også Tjønnøybrua endret fra 8,47 til anslått 16,32 m (veglenke 249321_38, 20,42 m) ble rutene 1,517 / 1,497 / 1,520 nautiske mil. Den korte brua på Reksundveien var fortsatt stengt for alle tre.
- Sjarken måtte rundt Hønebrua på kortprøven. Ingen av de seks rutene mellom Sandshamn og verftet krysset denne brua. Ved Marøyvegen tok også skiffen omveien med 5,05 m. Undersøk bredde, pilarer og dybde før en konklusjon om årsaken.

**Seilas i D.** Kystbåten seilte til verftet i Ålesund og til utstyrsbutikken ved Reine, begge veier med modell og bakgrunn. Benkens observatør sjekket dekket mot modellhøyde pluss 1 m med lokalt høyvannsfratrekk på dekket. Alle åtte turene endte i havn uten treff, inngrep eller sidefeil. Spillet brukte 19/20 og 17/18 spillminutter i Ålesund og 26/26 og 25/25 ved Reine (modell/bakgrunn). Alle 85 sammenligninger med `--hopptid` ga 5 kr både med beregnet og faktisk gjenværende tid, inntil tre spillminutters avvik. Bare minsteprisen ble prøvd. Ingen kjøp, ingen endring i 3D, spillregler eller Hopp.

### 17.12.2026 · Det spilleren ser under brua

Jonas vil at land, dybder, høyder og bredder i 3D skal stemme med de beste dataene vi har. Han er skeptisk til å grave for å få en båt gjennom. **Hold igjen rennene i #800 til de er vurdert hver for seg.** En faktisk mudret lei kan ha en målt dybde. At en båt trenger en bestemt dybde, sier ingenting om hva som finnes på stedet.

Kjør `KYST_DIST=dist-vec python3 tools/autonav/brusnitt.py` mot et lokalt, ukomprimert bygg med kartpakkene. Bruk `--strek bru-straumen,bru-maroyvegen` for de to sundene. I bygg `e741d5e07a38` ga 15 strekninger 17 brudekker, 37 snitt og 9 368 posisjoner i vann. Vi prøvde skiff, sjark og kyst21 vinkelrett på brua, begge veier, med og uten høydekrav. Pilarene står i begge prøvene. En fri posisjon er ingen garanti for sammenhengende lei.

**3D og hindringer.** Verktøyet henter geometrien fra `bridgeInto` i en separat kopi av 3D-koden med vanlig terreng, uten finlaget. Det måler laveste underside per del over vann, trekker fra samme lokale høyvann som `obsBridge` og sammenligner de høyeste resultatene. De var ulike ved alle 17 dekk. Dette er modellmål, ingen fasit for virkelig fri høyde. Ingen skjermbilder eller måling på enhet.

| Bru | 3D (m) | Hindring (m) |
| --- | ---: | ---: |
| Karmsund | 44,41 | 24,37 |
| Steinvåg | 14,77 | 4,71 |
| Storvalen | 9,59 | 7,01 |
| Nærøysund | 53,59 | 23,46 |

3D bruker terrenget ved landfestene, minst 1 m. Hindringen starter på 1 m i begge ender. Begge legger til en bue ut fra lengden. Tre pilarer i vann stenger uten å bli tegnet, én ved Hønebrua og én under hvert dekke ved Straumen. 3D utelater korte pilarer. Hindringen har også 40 cm tillegg på hver side av veibanen. Hold sikkerhetstillegg adskilt fra selve målet. Ved 141b må bru, lys (`lightBridgeY`), pilarer, rutesøk og kollisjon bruke samme profil. Fri høyde trenger egen kilde og referansenivå. Veibanens høyde alene er utilstrekkelig.

**Bunnen.** Største forskjell i snittet mellom `terrH` omregnet til sjøkartnull og `farbDepth` ved samme delmidtpunkter var 6,30 m ved Marøyvegen og 0,91 m ved Straumen. Det sier at modellene er ulike. For å avgjøre hvilken som treffer best må vi sammenholde med dybdedata og oppløsning. Ved akkurat disse tre dekkene manglet alle fire nærmeste celler i 50 m-rutenettet en positiv dybde ved midten. `depthWater` bruker da naboene lenger ute. De ga 2 m ved begge bruene i Straumen og 13,33 m ved Marøyvegen (9, 21 og 10 m). Ingen av tallene bekrefter en farbar renne.

**Forsøk bare i nettleserminnet**, med modellhøyde og én meter reserve som i D i forrige avsnitt.

- Straumen. Selv med 20 m høyde under begge bruene fikk sjarken og kyst21 avslag for dybde på kortprøven. Med hypotetisk 3,82 m på begge buene fikk skiffen avslag med dagens søk. Da grovsøket sjekket dekket i en radius på 3,25 m for skiffen i stedet for 8 m, med full skrogkontroll beholdt, fant den vei. Åtte seilaser på kortprøven og Straumen–Engenes, begge retninger og begge motorer, uten treff eller inngrep. Avstand til Engenes 2,141 nautiske mil, retur 2,025. Dette forutsetter en høyde vi ikke har bekreftet. Med dagens bruer og høydevalg ga endringen av søket ingen nye ruter på 23 prøver.
- Marøyvegen. Selv med 20 m høyde tok skiffen 2,690 nautiske mil. Uten høydekravet var 8 av 65 posisjoner frie under brua. På den ene siden var 0 av 55 frie ti meter unna og 0 av 71 tjue meter unna. Skroget traff land eller grunn. En hypotetisk renne på 46 m med 1,4 m dybde i forsøket med 5,05 m og mindre søkeradius ga 0,527 nautiske mil på kortprøven. Bøvågen–Marøy ble uendret. Dette isolerer dybde som en begrensning. Det gir ikke grunnlag for å grave. Ingen forsøksverdier er lagt inn i spillet.
- `17c-plan.js cause` prøver lokalt å lette ett krav om gangen. Ved flere samtidige hindringer kan svaret bli «land i veien» selv om også dybden stenger. Motsatt vei kan søket treffe grensen for antall undersøkte ruter først. Skill mellom avbrutt søk og bekreftet hindring før avgang.

### 17.12.2026 · Renner og havnedybde før fletting

`src/data/renner.json` i `main` (`3c145b1ac`) og arbeidsgrenen har tre renner, samlet lengde ca. 432 m. Utkastet til #800 har åtte til fra `94317f0ac`, i alt ca. 1 203 m langs senterlinjene. Dybdene på 2,4 og 4,2 m er valgt for båt. Utkastet kobler rennene til både 3D og `depthNav` også uten prøvevalget. Ikke overfør resultatene til produksjon uten å sjekke hvilken kode som leser dataene der.

I et lokalt forsøk brukte vi `benk.PREP` og `benk.ROUTE` med `BK.ny=true`, 3 m/s fra 225°, strekning og båt fra hver oppføring. Første side hadde alle 99 delene. På ny side tok vi bort alle med `farbDig('renne:' + k, null)` før første søk. Øvrige regler sto som før. Alle elleve ga rute med rennene.

| Sted | Renne i main | Uten rennene i samme bygg |
| --- | --- | --- |
| Ålesund verft | Ja | Sjark 1,688 nautiske mil mot 1,687 |
| Lindesnes, Træna | Ja | For grunt |
| Kamøyvær | Nei | Kyst21 1,780 nautiske mil mot 1,761 |
| Flatanger, Linesøya butikk, Mausund, Norddyrøy, Samuelsberg, Valderøya | Nei | For grunt |
| Sykkylven verft | Nei | For trangt |

**Andre inngrep blir stående i begge prøver.** `depthF` har egne regler for havneanlegg og kaiplasser. I `depthNav` gir `inHarbour` minst 4,35 m ved positiv dybde innen 600 m fra havnepunktet eller 350 m fra innseilingspunktet der det finnes. Rutesøket tar i tillegg hensyn til strandens skråning. Ekkoloddet bruker `depthNav`, dybdetall på kartet bruker `depthF`.

Langs senterlinjene målte vi 645 punkt (starten av hver del og videre med høyst to meter mellomrom). Uten rennene ga havneregelen større dybde enn `depthF` i 255 punkt. Rennene økte deretter `depthNav` i 50 punkt, alle ved Flatanger. I rutesøket økte de `farbDepth` i 144 punkt, hvorav 94 allerede hadde nok dybde i `depthNav` før strandens skråning ble regnet inn. Senterlinjene dekker verken hele bredden eller alle mulige ruter.

**Åtte turer uten rennene.** I en separat prøve fjernet vi også oppføringene i `RENNER.renner` i minnet før `benk.js` leste dem. Begge motorene nådde målet begge veier ved Ålesund verft og Kamøyvær uten inngrep. Ved Ålesund verft var det ingen registrerte treff. Uten renne ved Kamøyvær registrerte begge motorene på vei ut et treff mot fjæra 22–23 m fra start (71,04245° N, 25,89343° Ø). Vi gjentok avgangen og tok med råtreff før filteret i `BK.hit` og resultatlista. Treffet ble merket `own` og falt ut av den vanlige tellingen nær egen kai. Med renne var det borte. Ingen grunnstøting i spillet. Undersøk avstanden fra hele skroget til fjæra før ruten regnes som trygg.

**Videre.** Finn hva som kommer fra kart, antatt strandprofil, plassert kai og kunstig dybde hvert sted. Kontroller også sidene av rennene. Ved for grovt grunnlag må trygg gjennomfart stå uavklart. Prøv annen seilingslinje og sjekk plasseringen av spillbygde kaier før en innseiling begrenses. Sjekk begge veier, også for båter i gamle lagringer. En spiller må ikke bli liggende fast som følge av oppryddingen. Hopp og manuell seilas må vurderes mot samme geometri.

### 17.12.2026 · Kartverket og skroget i de elleve rennene

**Vent med fletting av #800.** Båten kom fram i alle elleve prøvene med rennene. Likevel dekket skroget deler av Kartverkets tørrfall på fem turer. Tørrfall er sjøbunn som kan tørrlegges ved lavvann. På andre turer dekker skroget blant annet en registrert grunne på 2,08 m med en båt som stikker 3,4 m. Det er avvik som må undersøkes. Overlapp på kartet alene fastslår verken grunnstøting, dybden under kjølen ved passering eller hvilken modell som er riktig.

[Se de tolv kartutsnittene](autonav-benk/sjokart143.svg). Blått viser arealet innenfor den foreslåtte renna som skroget dekket i én simulert tur. Lilla stiplet linje er rennegrensen, oransje er tørrfall. En renne består noen steder av adskilte deler. Utsnittet kan vise bare én av dem. Tabellen bygger på hele renna.

| Sted | Hva skroget dekket innenfor renna i prøven | Det som må avklares |
| --- | --- | --- |
| Kamøyvær | Grunne 2,08 m og kailinje | Skille havnebassengets dybde fra dybden på grunna. Se nedenfor. |
| Norddyrøy | Ca. 536 m² tørrfall, kystlinje og kailinje | To adskilte deler. Sjekk begge og overgangen mellom dem. |
| Samuelsberg | Ca. 463 m² tørrfall | Kaipunktet i `mottak.json` ligger på tørrfall, ca. 54 m fra nærmeste dybdeflate i uttrekket. Sjekk plassering og kailengde. |
| Sykkylven verft | Ca. 58 m² tørrfall, molo og kailinje | Kontroller hele anlegget og seilingsåpningen. |
| Valderøya | Ca. 19 m² tørrfall og molo | Sjekk hvilken side av moloen båten ligger på. |
| Træna | Ca. 2 m² tørrfall | Liten overlapp, følsom for plassering. Mål hver av de fire delene. |
| Mausund | Kystlinje | Sammenlign landpolygon og plassering av kaia. |
| Flatanger | Dybdepunkt 3,37 m | Sjekk havneregelen. Tre adskilte deler. |
| Lindesnes | Dybdepunkt 3,50 m | Båten har 3,4 m dypgang og trenger reserve i tillegg. |
| Linesøya butikk | Dybdeintervallet 0,5–10 m | For grovt til å avgjøre dybden på ruta. |
| Ålesund verft | Ingen av treffene over | Prøv å fjerne renna først her i isolert bygg. Begge veier, alle tillatte båter, flere vannstander og gamle lagringer må prøves. |

**To forskjellige steder i Kamøyvær.** Ved det filtrerte fjæretreffet uten renner (71,04245° N, 25,89343° Ø) ligger vannstanden i prøven ved sjøkartnull. Cellen i `dybde-2` er 3,1 m. `depthWater` interpolerer til 3,88 m. Etter justering for anlegget er `depthNav` 4,86 m. Den antatte strandprofilen gir 0,79 m i `farbDepth`. Ved dette punktet ligger spillkysten 13,38 m unna. Terrenget starter 2 m over middelvann og faller 1 m per 3 m. Fra −2,5 m faller denne begrensningen bort. Beregnet stranddybde er derfor svært følsom for hvilken side av 13,5 m man er på. Kartverket oppgir et intervall på 0,5–5 m ved treffet.

9,3 m fra dette punktet ligger grunna på 2,08 m. Skroget gikk over dette kartpunktet på turen **med** renne. Ved grunna er `depthWater` 3,51 m og `unitDredge` gir 4,93 m. Både `depthNav` og `farbDepth` gir der 4,93 m med og uten renner. Ved Flatanger går 2,67 m fra `depthWater` til 4,35 m etter havneregelen ved kartpunktet på 3,37 m. Lindesnes har 6,80 m allerede fra `depthWater` ved punktet på 3,50 m. Å ta bort `renner.json` alene retter ingen av disse tre punktavvikene.

**Kildene og hvor de slutter**

- [Kartverkets landsdekkende 50 m-modell](https://kartkatalog.geonorge.no/metadata/bbd687d0-d34f-4d95-9e60-27e330e0f76e) er interpolert, med varierende kvalitet. Den er for oversikt og grov modellering. Høydereferansen ble ikke bekreftet i metadataene vi fikk lest. Vi sammenlignet også de 645 punktene fra forrige forsøk med cellene de ligger i fra [dybde-2](https://github.com/Grubleriet-AS/FishyBusiness-/releases/tag/dybde-2). I 149 punkt var det en verdi etter regelen i `coast.py kartverket` (utelat 0 og −32768). Ved Flatanger, Lindesnes, Linesøya butikk, Mausund, Norddyrøy, Samuelsberg og Sykkylven verft var det ingen slike punkt. Flere punkt i samme celle teller flere ganger. Dette er ikke en dekningsprosent for havnene.
- `tools/map/coast.py` blander nærmeste gyldige verdi og en beregnet dybde over opptil fem celler, runder av og nuller dybden der landmasken slår til. Senja har et eget eldre lag. I spillet kan `depthWater` bruke fjernere naboer eller 2 m når ingen gir verdi. Lagre kilde, målestokk og referansenivå sammen med beregnet dybde ved neste vurdering av kartbyggingen.
- [Sjøkart – Dybdedata](https://kartkatalog.geonorge.no/metadata/2751aacf-5472-4850-a208-3532a51c529a) og [WFS](https://kartkatalog.geonorge.no/metadata/9e01fc8e-e1d3-4d11-8b9d-22e1d132ddfe), © Kartverket, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Kartet her er klippet, forenklet og sammenstilt med spillets geometri. Dybdene er referert til sjøkartnull (EPSG 9672), kystkontur og skjær til middel høyvann. Objekter kan være av ulik alder og nøyaktighet. Ingen av de elleve områdene ga treff i `MudretOmråde`, også ved separat forespørsel. Det beviser ikke at det aldri er mudret. Kun til spillutvikling. Skal ikke brukes til navigasjon.
- Marøyvegen og Straumen ble sjekket separat med samme WFS. Midten av brua ved Marøyvegen ligger på tørrfall. Nærmeste dybdepunkt er 1,5 m omtrent 14 m unna. Spillets 13,33 m fra naboceller er uegnet som bevis for farbarhet. Ved Straumen ligger begge midtpunktene i 0,5–5 m. Et punkt på 2 m ligger ca. 10 m fra den ene brumidten og 29 m fra den andre. Ingen av de tre midtpunktene har egen gyldig celle i `dybde-2`.

**Gjenta kontrollen.** Bruk et lokalt bygg med kartpakker. Med requests, Shapely 2 og Playwright installert, kjør `KYST_DIST=dist-vec python3 tools/autonav/sjoekart.py /tmp/sjokart143 --fetch --sail`. Utelat `--fetch` for å lese de samme GML-filene, bruk en ny mappe for ferskt uttrekk. Uten `--sail` måles bare senterlinje og rennebredde. Uttrekk fra 17.12, bygg `e741d5e07a38`. WFS i EPSG 25833 med 100 m rundt strekningenes yttergrenser. Rennebredden følger segmentets radius med runde ender før avgrensning mot land. Skroget følger benkens vannlinje (`BKO.hull`) på modellmotoren med interpolering mellom tikk, høyst 0,5 m bevegelse per del. Arealet er unionen av de målte skrogene klippet til renna. Det dekker bare deler av turen. Én retning og vind 3 m/s fra 225° for båttypen i hver oppføring. Ingen manuell seilas eller Hopp i denne prøven. Benken registrerte ingen ordinære treff og ett filtrert treff ved hver av Lindesnes og Træna. Slike treff bør alltid oppgis for seg.

### Inn og ut uten renner i fire havner (143, 17.12)

**Beslutning for utkastet.** Ingen av kaiene flyttes på grunnlag av denne prøven. Ta Ålesund verft først når vi prøver å fjerne en renne. Før det må vi sjekke eksisterende lagringer, manuell seilas, vanlig autonav, Hopp og det spilleren faktisk ser i 3D. Krav til en havn som får en ny rute inn er at samme båt også kan komme ut. Samuelsberg viser hvorfor.

**Forsøk.** Isolerte kopier av bygg `e741d5e07a38`, prøvevalget for ny styring, 3 m/s fra 225°, begge retninger, både modell og bakgrunn der en rute ble funnet. Alle renner fjernet før oppstart. Først lot vi resten av havneregler og terreng stå. Deretter slo vi lokalt av dybdeøkning fra `unitDredge`, `siteDredge` og havneminimumet i `depthNav`. Til slutt prøvde vi også med `pocketHit` alltid usann. Denne siste prøven påvirker land, planlegging og observasjon samtidig. Et treff der viser hva unntaket dekker, og er ikke bevis på et sammenstøt i dagens spill. Vi talte også treff ved egen kai som benken normalt filtrerer bort.

| Havn uten renne | Det vi målte ved sjøkartnull |
|---|---|
| Ålesund verft ↔ Ålesund | Alle ti tillatte båttyper begge veier på begge motorer. Gjentatt ved +1,5 m. **80 av 80** fram uten treff eller inngrep. Høyst ett minutts forskjell mellom motorene. Fem større båttyper avvist av kairegelen før seilas. |
| Kamøyvær | Kystbåt 21 m, dypgang 3,4 m. Alle fire seilasene gikk over kartpunktet på 2,08 m. Skroget overlappet 8,5–30,9 m² tørrfall. Ett filtrert fjæretreff ut på hver motor. |
| Norddyrøy | Ingen rute i noen retning med skiff, sjark eller 21 m. To andre plasseringer langs kartlagt kai (45 og 36 m) ga «for trangt» i begge retninger for 21 m. Med bare fortøyningen flyttet til en tredje kant var det fortsatt for grunt. |
| Samuelsberg | Skiff inn og ut. Sjark bare inn. 21 m ingen vei. Ingen treff i spillets seilaser, men skroget til skiffen overlappet 154–166 m² tørrfall. Sjarken overlappet ca. 336 m² og krysset kartlagt molo. Ingen `KaiBrygge` funnet innen 620 m i uttrekket. Må finne dokumentasjon på faktisk kai før flytting. |

**Ålesund.** Også uten de tre dybdeøkningene kom sjark og 21 m fram på alle åtte turer uten treff. Med `pocketHit` av kom de fram, men vi fikk 53 filtrerte treff og tre ordinære fjæretreff, to ved Ålesund og ett ved verftet. Undersøk begge kaier. Kartkontrollen dekket renna med 80 m rundt. 64 av de 80 opprinnelige turene berørte dette området, alle innenfor kartlagte dybdeflater og uten overlapp med tørrfall i utsnittet. Kystbåtene på 15 og 21 m gikk rundt og var utenfor utsnittet.

**Kamøyvær.** Vi beholdt sjøpunktet fast (1145110, 132391 i spillets meter). To alternative midtpunkter og normalvinkler i radianer ble prøvd lokalt fra `KaiBrygge`. Rektangelet til standardanlegget er 54,8 × 24,4 m. Av dette ligger ca. 597 m² over kartlagte dybdeflater med dagens plassering. Tallet sier ikke noe om peler eller utfylling.

- **67 m kant** (1143142,9, 132346,1, −2,667). Bare 6 m² av rektangelet over dybdeflater. Fire turer med 21 m uten registrerte treff. På hjemturen i bakgrunnen kom beregnet skrog under én centimeter fra et punkt på 2,29 m. Det er innenfor usikkerheten i både skrogprøven og kartet.
- **29 m kant** (1143098,8, 132366, −2,690). Med hele anlegget flyttet og dybdeøkningene av kom skiff, sjark og 21 m fram på alle tolv turer uten treff. Men 961 m² av anlegget havnet over dybdeflater, og standardkaia er for lang. Flytting av bare fortøyningen ga blant annet kai- og grunntreff for 21 m. Anlegget på 67 m-kanten med fortøyning på 29 m-kanten ga strand- og fjæretreff for sjark og 21 m, ett av dem ordinært.
- Med hele anlegget på 29 m-kanten og i tillegg `pocketHit` av registrerte benken strand og fjære ved egen kai på alle åtte forsøk med sjark og 21 m. Tabellen viser de to første treffpunktene for 21 m ut på modellmotoren. Begge ligger i dybdeintervallet 5–10 m i Kartverkets uttrekk. Negativ dybde betyr terreng over vann. Neste kontroll er å følge strandprofilen fra kartlagt kailinje til terrengnettet i 3D og sjekke om terrenget skal ha en loddrett kaifront her.

| Spillmeter (X, Z) | Til kartlagt kai | depthWater / depthNav | farbDepth med strandprofil |
|---|---:|---:|---:|
| 1143092,37 / 132369,00 | 4,46 m | 4,03 m | −1,80 m |
| 1143088,55 / 132360,63 | 11,56 m | 5,17 m | 0,62 m |

**Gjenta grunnprøven.** Bruk samme bygg og GML som over. Kjør `KYST_DIST=dist-vec python3 tools/autonav/sjoekart.py /tmp/sjokart143 --sail --channel kamoyvaer --without-channels`. Legg til `--reverse` for motsatt vei, `--engine bakgrunn`, `--boat sjark` eller `--tide 1.5` for å variere prøven. Verktøyet tømmer alle renner på testsiden. Det beholder havnereglene og kaiene. `ownDetails` gir filtrerte treff, `hullNearbyM2` dekker opptil 80 m rundt renna innenfor kartutsnittet. Tomt utsnitt er ingen bekreftelse på trygg seilas. De utvidede lokale forsøkene med flytting og endrede havneregler er ikke del av kommandoen. I de tre nordlige havnene brukte vi egne WFS-utsnitt med 620 m i hver retning fra opprinnelig kai og klippet skrogmålingen til 590 m radius. Samme kilde, lisens og begrensninger som over. Ingen av forsøkene viser ferdig 3D eller verifiserer hele sjøbunnen.

### Hva 3D faktisk tegner ved kaia (143, 17.12)

[Se skroget ved Ålesund verft og fire dybdemålinger](autonav-benk/kaiprofil143.svg)

**Stopp før havneendring.** Den forrige prøven viste at båtene kom fram i spillet. Nå har vi målt ved selve kaiene også. Rundt Ålesund verft overlapper det beregnede skrogsporet med kartlagt tørrfall på **80 av 80** turer uten renner. Ved mottaket i andre enden er tallet **0 av 80**. En endring som bare fjerner renna kan fortsatt la spilleren seile over tørrfall. En endring som bare gjeninnfører tørrfall, kan sperre en båt inne.

**Hvor på turen.** Klipp de samme skrogsporene fra forrige prøve til 90 m rundt hvert anlegg. Verftet ligger ved (292565, 1091737) i spillets meter. Tallene i id-en `sv292732_1091800` er ikke dagens plassering. Fra midten av kaikanten er det ca. 210 m til nærmeste del av renna. Det forrige kartutsnittet på 80 m rundt renna dekket ikke verftet. Skrogets overlapp med tørrfall er 24–111 m² per tur. Båtens første registrerte midtpunkt ut eller siste inn lå på tørrfall i 38 av 40 turer ved hver vannstand. De to øvrige ved hver vannstand ville vært oversett om vi bare målte midtpunktet. Overlapp i kartplanet sier ikke hvor mye vann det er over tørrfallet ved høyvann.

**Punkter ved sjøkartnull, uten renner.** Målt i meter fra midten av kaikanten langs normalen ut fra anlegget, eller i de angitte spillkoordinatene. Ekkolodd er dybden som instrumentet regner ut før avrunding ved denne vannstanden. Autonav er dybdeoppslaget i den nye planleggeren, før sikkerhetsmarginer og andre hindringer.

| Sted | Kartverket | Ekkolodd | Autonav | 3D-nett |
|---|---|---:|---:|---:|
| Ålesund verft, 5 m ut | Tørrfall | 11,74 | 11,74 | 11,74 |
| Ålesund mottak, 10 m ut | 6–7 | 14,62 | 14,62 | 5,34 |
| Kamøyvær, første punkt fra forrige prøve | 5–10 | 4,93 | 4,93 | 4,93 |
| Kamøyvær, andre punkt fra forrige prøve | 5–10 | 5,17 | 0,62 | 1,62 |
| Kamøyvær, grunna (1143097,636 / 132387,757) | 2,08 | 4,93 | 4,93 | 4,93 |

**Tre mekanismer vi målte hver for seg**

- `UNIT_Y` og `UNIT` i `01-world.js` angir 13 og 6,6 m under middelvann. Ved verftet blir 13 − 1,26 ≈ 11,74 m ved sjøkartnull. `unitDredge` i `07-harbours.js` løfter dybdetallet i seilasen til minst denne verdien i bassenget. `unitTerr` i `03-berths-naust.js` senker terrenget uavhengig av denne beregningen. Ved mottaket i Ålesund starter seilasen allerede på 14,62 m. 3D-bunnen ender på 5,34 m. På grunna i Kamøyvær gir begge motorene for dybde samme feil mot sjøkartet. Alle fire skrogsporene med 21 m i forrige prøve dekket grunna.
- `pocketHit` gir unntak fra strandprofilen i kaibassenget. Tallene −1,80 og 0,62 m i forrige prøve gjaldt en **flyttet** kai med unntakene slått av. I samme lokale variant målte vi nå 4,93 m i 3D ved begge punktene. `unitTerr` var fremdeles aktiv. Med opprinnelig kai er første punkt inne i bassenget og andre utenfor. En verdi fra strandprofilen alene sier ikke hva spilleren ser.
- Ved andre punkt i Kamøyvær er det 1,39 m til utsiden av renna. `renneH` i `02-mesh-terrain.js` skråner opp utenfor renna. `farbRenneD` i `17-farbar.js` stopper ved radiusen. Med renna blir terrengfunksjonens dybde **3,74** og den tegnede trekantens **3,58**. Uten blir de **0,62** og **1,62**. Ekkolodd og autonav står på henholdsvis 5,17 og 0,62 i begge prøver. Forskjellen mellom terrengfunksjon og trekant kommer av at `unitPatch` bruker `nearSurf` og interpolerer mellom punkter i terrengnettet.

**Gjenta med lokalt bygg og Playwright.** I bygg `e741d5e07a38` målte vi både i separate byggkopier og med verktøyet. Ingen endring av lagrede spill eller spillerdata.

```sh
KYST_DIST=dist-vec python3 tools/autonav/kaiprofil.py sv292732_1091800 mM317 --without-channels
KYST_DIST=dist-vec python3 tools/autonav/kaiprofil.py mTF9 --point 1143092.37323 132369.00039 --point 1143088.54580 132360.62983 --point 1143097.636 132387.757 --without-channels
```

Utelat `--without-channels` for å måle med rennene. `renne0` alene slår bare av rennene i 3D. Verktøyet observerer indeksene til den tegnede `UPATCH` i WebGL og interpolerer høyden i trekanten ved hvert punkt. Høyden over middelvann regnes om med `-h - tideZC(p)`. `mesh: null` betyr ingen trekant, blant annet under kaiblokka. Det er ikke en dybde på null. Ingen måling av kaidekke, peler, bølger, steiner, hele 3D-bildet eller spillerens skjerm. Kartverket WFS som over. Verftets eget utsnitt var [42100, 6957800, 43000, 6958700] i EPSG 25833. Tørrfall og dybdeintervaller er ikke loddskudd.

**Neste forsøk, isolert.** Finn først faktisk anlegg ved Ålesund verft. Nærmeste `KaiBrygge` i uttrekket ligger 117 m fra spillets kaimidte. Ikke anta at den tilhører verftet. Sammenlign med ortofoto, anleggets navn og kystlinjens alder. Skill mellom kartlagt kaifront, brygge på peler, molo og naturstrand. WFS skiller objektene, men sier ikke alene om en kant er loddrett eller om en naturlig strand er sand eller bratt fjell. Kontroller landhøyder mot terrengdata og sjø mot dybdepunkter, grunner og tørrfall. Hold usikre områder synlige i målingen. Prøv én dokumentert plassering mot 3D, instrument, planlegger, manuell seilas og inn- og utseiling fra gamle lagringer før det endres noe felles. Ingen nye inngrep i terrenget på dette grunnlaget.

### Kilden til verftet i Ålesund

**Behold plasseringen uendret mens vi undersøker den.** Autonav kan nå fram til et mål som er dårlig plassert i kartet. Den grunnleggende feilen her oppstår allerede når spillet velger ut en kai. En finere rute eller mindre svingradius alene løser den ikke.

![Verftet, brygga og den delen av kaiblokka som ville ha ligget i sjøen](autonav-benk/kaikilde143.svg)

**Hvordan kysten ble en kai.** I `tools/map/vectors.py` kan en rett kyststrekning på minst 25 m nær en brygge, kai eller stor industribygning bli en kandidat av type 3. Det fanger opp kaier som bare er tegnet som kystlinje. Det kan også fange opp fjell. Dybden kommer fra første positive verdi i et 50 m rutenett 25, 50 eller 75 m utover. `tools/steder/lukkflytt.py` kan godta slike kandidater når den leter etter en annen plassering.

- I Ålesund er verftets kant i pakken 44 m lang med dybdefelt 11,5 m. Den matcher bare type 3. Dybdefeltet er ikke en måling ved skroget. Nærmeste dybdepunkt i Kartverkets uttrekk er 3,09 m, 11,4 m fra midten. Nærmeste `KaiBrygge` er 117 m unna.
- `steder.json` beholder ID-en `sv292732_1091800` gjennom `was`. Også det opprinnelige punktet ved den ID-en matcher type 3. Verftet ble flyttet til dagens punkt i `3faf2357d`. ID-en sier altså lite om hvor båten ligger.
- OpenStreetMap viser [kystlinje](https://www.openstreetmap.org/way/412801308) og [bart fjell](https://www.openstreetmap.org/way/941914815) ved dagens punkt. Kystlinjen oppgir Kartverket N50 fra 29.04.2009. Kildene kan ha felles opphav. [Brygga vi prøvde](https://www.openstreetmap.org/way/941914810) har en rett ytterside ved den gamle plasseringen. Ingen sikker kobling til en bestemt bedrift. Forsøket på å hente [ortofoto](https://kartkatalog.geonorge.no/metadata/d6611216-1c4a-4fed-9953-cbdee8832ee0) ga HTTP 403. Eier, bruk, bæreevne og dagens utforming er uavklart.

**Omfang i bygg `e741d5e07a38`.** Kjør `KYST_DIST=dist-vec python3 tools/autonav/kaikilde.py > /tmp/kaier.json` med kartpakkene og testmiljøet. Verktøyet leser aktive kystanlegg fra `PORTS`, følger gamle ID-er og sammenligner midtpunkt, vinkel, lengde og dybde med `quay_faces`. Mottak har i tillegg en lagret kildetype. Verft og butikker mangler den. Ved flere mulige typer lar vi svaret stå åpent.

| Anlegg | Kai eller brygge | Bare kystlinje | Flere mulige typer | I alt |
|---|---:|---:|---:|---:|
| Verft | 82 | 14 | 33 | 129 |
| Utstyrsbutikker | 42 | 14 | 9 | 65 |
| Mottak | 126 | 40 | 0 | 166 |
| I alt | 250 | 68 | 42 | 360 |

Av de 42 har 35 både kai og kystlinje som mulig kilde, sju har brygge og kystlinje. De 68 er steder å kontrollere. Antallet sier ingenting om hvor mange som faktisk er feilplassert.

**Prøver i lokale kopier, 17.12.** Ålesund verft til Ålesund og tilbake. Sjark og 21 m kystbåt, modell og bakgrunn, vind 3 m/s fra 225°, sjøkartnull. Playwright 1.63 med systemets Chromium, uten 3D, `BK.ny` på og alle navngitte renner av. Ved det opprinnelige punktet (292732, 1091800, normal 2,585 rad) avviste planleggeren begge retninger før avgang. Den meldte for grunt for sjarken og for trangt for kystbåten.

| Prøve ved yttersiden av brygga | Fram | Turer med råtreff | Etter filter for egen kai | Skrog over brygge i OSM | Skrog over dybdeflate med nedre grense under dypgangen |
|---|---:|---:|---:|---:|---:|
| Hele verftet flyttet | 8 | 0 | 0 | 0 | 4 |
| Bare fortøyningen, avrundet kant fra pakken | 8 | 7 | 1 | 6 | 4 |
| Bare fortøyningen, kant fra OSM før avrunding | 8 | 4 | 0 | 4 | 4 |
| Samme kant, fortøyning 1,5 m lenger ut | 8 | 6 | 0 | 0 | 4 |

- Første rad bruker pakkens (292733, 1091795, 5,726 rad, 31,5 m) i `STEDER_D` med vanlige havneregler. Av kaiblokka på 120 × 34 m ligger 2 601 m² over kartlagte dybdeflater mot 29 m² i dag. Alle fire turer med 21 m båt berører også flaten på 0,5–3 m. Dette er en dårlig løsning.
- De tre andre radene lar bygget stå. Bare hovedfortøyningen i `quayFace` fikk den nye kanten, uten `unit`, med `depth=0`. Dybdeøkning i havn, enhetens basseng og `siteDredge` ble slått av i disse prøvene. Første rad endrer dermed mer enn bare plasseringen sammenlignet med de tre siste. De to siste bruker (292733,339 m, 1091794,977 m), normal −0,556758 rad og lengde 31,575 m. Siste rad endrer `out` fra 0 til 1,5 m som et forsøk. Ingen dokumentasjon på fendere eller utstyr som gir denne avstanden.
- Råtreff er observasjoner fra benken før den tar bort `own`. I siste rad gjelder de strand og fjære. Ingen av de 32 rekonstruerte skrogsporene overlapper Kartverkets tørrfall i utsnittet. Målt innen 90 m av bryggas ytterside med skrog fra `benkobs.js` og høyst 0,5 m mellom interpolerte prøver. Dybdeflatene er fra samme WFS-uttrekk som i 3D-prøven. I siste rad er minste beregnede avstand til OSM-brygga omtrent 0,65 m. For 21 m båt dekker sporene 30–92 m² av dybdeintervallet 3–5 m. Med dypgang 3,4 m er klaringen uavklart, selv før sikkerhetsmargin. Verken råtreff eller en intervallgrense alene beviser grunnstøting.
- **Lagring.** Lagde to syntetiske lokale flåtelagringer ved dagens verft med `storeVessel` og `saveJson`. `load()` i siste prøve beholdt ID, status `port` og posisjon for begge. For 21 m båten var det 22,5 m fra `quayPos` til `berthPose` før endringen og 184,8 m etter. `quayPos` bruker lagret posisjon ved vanlig kai. `planEnd` leser både båtplassen og havnepunktet. Benken setter båten på nytt ved start. Ankomsttallene beviser derfor ikke at en gammel lagring kan kaste loss uten sprang. Ingen spillerdata brukt.

**Videre.** Følg samme lagrede båt fra åpning via kartplotteren til første bevegelse og tilbake til kai. Sammenlign lagret posisjon, 3D, planlagt bane, manuell styring og Hopp. Spor hvilke kartobjekter som gir strand- og fjæretreff før noen endrer et filter. Undersøk både rå landhøyder og sjøbunn. Avklar dagens kaitype og dybde med bedre kilder før plasseringen brukes. Hold terrenget uendret.

### Rorbuer ved Vardø og Mandal, 17.12.2026

**Ingen flytting anbefalt.** En båt kan komme fram i begge motorene selv om den fortøyde båten overlapper tørrfall, eller bygget havner inne i fjellet. Vurder hele plassen fra bakveggen til fritt farvann. Jonas ønsker naturlig strandlinje og samsvar mellom kart, 3D og seilas.

![Kystbåtens skrog på tre ulike plasser ved hver rorbu](autonav-benk/rorbu143.svg)

**Utvalg.** I en lokal gjennomgang uten eget naust fikk 509 av 517 aktive rorbuer en plass da kartet var klart. De åtte uten plass var rb122, rb189, rb199, rb272, rb320, rb341, rb383 og rb484. Undersøk utseilingen der. Behold kravet i `naustWay`. Ved å kontrollere strandpunktet med `naustClash` uten bygningssjekk fikk vi utslag ved rb28, rb110, rb499, rb512, rb515 og rb526. Ingen slike utslag ved 153 naust prøvd ved kystmottak. Dette er en siling. Den sier ikke om byggene står godt i terrenget. Ved rb28 (Vardø, en annen enn rb29) og rb526 (Mandal) overlapper skroget ved kai også brygger i spillets kollisjonskart.

**Prøve.** Bygg `e741d5e07a38`, Playwright 1.63 med systemets Chromium. Autonav 2 med dagens renner, sjøkartnull, vind 3 m/s fra 225°. Sjark og kyst15, begge retninger mellom rorbua og henholdsvis mF104 og mVA90. Hver godkjente plan seilt i modell og bakgrunn uten 3D. Råtreff teller turer med minst ett treff før benken filtrerer bort egen kai. Tørrfall er overlapp med Kartverkets flate innen 90 m fra båtplassen. Stasjonært skrog og seilt spor er målt hver for seg.

| Forsøk | Planer funnet | Ankomster | Råtreff | Spor over tørrfall | Fortøyd kyst15 over tørrfall, Vardø / Mandal |
| --- | ---: | ---: | ---: | ---: | ---: |
| Dagens plass | 4/8 | 8/8 | 2/8 | 2/8 | 41,04 / 61,85 m² |
| Nytt strandpunkt med ekstra kontroll mot brygger | 8/8 | 16/16 | 12/16 | 12/16 | 63,56 / 90,91 m² |
| Annet strandpunkt og fortøyning 14 m lenger ut | 8/8 | 16/16 | 0/16 | 0/16 | 0 / 0 m² |

- I første rad ble alle fire planene i Mandal avvist. Tre var for trange, ett søk ble for stort. En ankomst i benken garanterer ikke at siste del av sporet dekker den fortøyde posisjonen.
- I andre rad ga `shoreSpot` med ekstra `naustClash` plass i forhold til de andre bryggene. Hele det fortøyde skroget på 90,91 m² ligger likevel over tørrfall i Mandal. Alle tolv råtreff forsvant i filteret for egen kai. I to syntetiske lagringer beholdt `load` posisjonen, men da `rorbuSite` fant den nye plassen flyttet den fortøyde båten seg 48,4 og 40,3 m. Begge kom deretter fram i bakgrunnen. Ingen spillerdata brukt.
- I tredje rad fikk hver rorbu et annet sted og 14 m utlegg. Vi tok bort den aktuelle rorbuas dybdeøkning og lokale unntak for fjære. Det er en prøve av fortøyningspunktet. Kollisjonsformen for hele den nye brygga og gamle lagringer er ikke prøvd her. Ved Vardø ligger det fortøyde skroget i intervallet 5–10 m, ved Mandal i 0,5–5 m. Siste intervall gir ingen sikker klaring for 3 m dypgang.

**Gjenta.** Bruk samme `dist-vec` som for `tools/autonav/benk.py` med kartpakkene, requests og Shapely 2. Kjør `python3 tools/autonav/rorbuplass.py /tmp/rorbu --fetch --sail`. Gjenta uten `--fetch` med `--variant clear` og `--variant pier`. Verktøyet skriver én JSON-linje per sted og båttype. GML lagres lokalt for samme utsnitt i alle tre forsøkene. Kartgrunnlag bearbeidet fra [Kartverket, Sjøkart – Dybdedata](https://kartkatalog.geonorge.no/metadata/2751aacf-5472-4850-a208-3532a51c529a), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Bare for sammenligning i spillet.

**Det Jonas så ved den lange brygga i Vardø.** To lokale 3D-kopier fra samme bygg, samme prøveplass og kamera. I begge ble `siteTerr` utelatt innen 100 m i hver akse fra strandpunktet, slik at rorbuas egen senking av bunnen var av. Andre terrengregler beholdt. I andre bilde hoppet vi i tillegg over rorbuenes vannfelt i `buildLandMask` i `view3d/17-draw.js`. Det tegner normalt en trapesform med høyde −4 m. Shaderen bruker masken til å skjule deler av bakken og plassere bølgekanten. Innhakket forsvant da dette feltet ble tatt bort. Bygget sto fortsatt i fjellet.

| Med vannfelt | Uten vannfelt |
| --- | --- |
| ![Skarpt innhakk ved brygga](autonav-benk/bilder/rorbu143-med.png) | ![Strandlinja fortsetter under brygga](autonav-benk/bilder/rorbu143-uten.png) |

- `siteLift` i `view3d/03-berths-naust.js` kan heve huset høyst 2,5 m. Prøvde `G3._debug.terrH` hver halve meter under huset i `SFOOT.rorbu`, fra −3,25 til 3,25 m langs kaia og 5,2 til 13,2 m innover, i stedets egne akser. I Vardø lå terrenget på 5,40–13,82 m over middelvann. Selv med fullt løft lå undersiden av gulvbjelkene på 5,12 m og gulvet på 5,70 m. Alle 238 punkter lå over bjelkenes underside. I Mandal lå alle under (2,00 m mot 2,62 m).
- Midt i `berthPose` ved sjøkartnull ga `depthNav` og `farbDepth` begge 6,66 m i Vardø og 4,82 m i Mandal. På samme punkt ga `-terrH(x,z) - tideZC(p)` 2,60 og 2,02 m. Dette gjelder høydefunksjonen som ligger til grunn for terrenget, uten rorbuas egen senking. Det er ikke en måling av de ferdige trekantene i bildet eller en bekreftet grunnstøting. Begge verdier er mindre enn båtens dypgang på 3 m.
- **Neste prøve.** Forkast steder der terrenget går gjennom bygget. Se etter naturlig plass til bygget, gangadkomst og fortøyning hver for seg. Kontroller også at kaidekket møter gangveien i høyde. Se på terrengtrekantene, landmasken og dybden under hele skroget før seilas. Unngå å flytte fjellet, endre bunnen eller fjerne eksisterende unntak på en bebodd plass før lagrede båter og alle inn- og utseilinger er prøvd.

### Rett brygge eller T-brygge, 17.12.2026

Jonas foreslo å legge båten langs en rett brygge. Begge former er prøvd lokalt på to nye strandpunkter, innenfor rorbuas vanlige søkeradius på 600 m. Det er ingen endring av spillverdenen. Bildene viser kyst15 ved sjøkartnull. Samme strandpunkt i hver rad, ulike kameravinkler.

| Sted | T-brygge | Rett brygge med båten på venstre side sett fra land |
| --- | --- | --- |
| Vardø | ![T, 36 m](autonav-benk/bilder/rorbu143-vardo-t.png) | ![Rett, 54 m](autonav-benk/bilder/rorbu143-vardo.png) |
| Mandal | ![T, 22 m](autonav-benk/bilder/rorbu143-mandal-t.png) | ![Rett, 36 m](autonav-benk/bilder/rorbu143-mandal.png) |

**Plassering.** I et lokalt søk med begge mønstrene i `shoreSpot`, `naustClash` med bygg og dagens utseilingssjekk var det 156 muligheter i Vardø og 81 i Mandal, medregnet ulike vinkler. Silte etter terrenget under rorbua, verandaen og kaia, deretter etter sjøbunn og Kartverkets dybdeflater under et rektangel på 15 × 6,6 m. Prøvde utlegg på 8–36 m med 2 m mellomrom. Ingen T-plass innenfor dagens 16 m grense besto samtidig med høyst 15 cm løft, minst 3,5 m i dybdeprøvene og hele rektangelet innenfor dybdeflater med nedre grense minst 3,5 m. Grensene er antakelser i forsøket. Utvalget er begrenset og omfatter ikke alle vinkler eller plasseringer.

**3D-kontroll av de to valgte stedene.** Ingen egen mudring eller vannfelt ved disse rorbuene i prøven. Målt mot trekantene i den lokale terrengmodellen `FINEM.pos` (256 × 256 punkter, ca. 4 m mellom punktene). Klippet trekantene mot det faktiske skrogomrisset fra `farbHull` og fant høyeste punkt. Beregnet vanndybden ved sjøkartnull med `tideZC` i båtsenter. Dette er terrengnettet ved fortøyning, før skyggelegging og eventuell skjuling i grafikken. Det er ingen oppmåling i sjøen. Begge hus har klaring under gulvbjelkene, minst 51 cm i Vardø og 75 cm i Mandal. Huset i Mandal er løftet 14 cm. Sammen med bryggas modellhøyde gir det et trinn på ca. 15 cm som fortsatt må løses.

| Sted og båtplass | Utlegg fra kaia | Minste dybde under kyst15 | Minste dybde under sjark | Ekkolodd midt under kyst15 |
| --- | ---: | ---: | ---: | ---: |
| Vardø, T | 36 m | 3,61 m | 3,73 m | 5,87 m |
| Vardø, rett venstre | 54 m | 4,11 m | 4,14 m | 6,18 m |
| Vardø, rett høyre | 54 m | 3,70 m | 3,95 m | 5,96 m |
| Mandal, T | 22 m | 4,03 m | 4,37 m | 8,25 m |
| Mandal, rett venstre | 36 m | 4,69 m | 4,84 m | 8,42 m |
| Mandal, rett høyre | 36 m | 3,71 m | 4,38 m | 8,38 m |

Dypgang 3,0 m og 1,6 m. Kolonnene med minste dybde gjelder hele skroget, ekkoloddet gjelder ett punkt. Alle de fortøyde skrogene ligger i Kartverkets intervall 5–10 m. Avvikene må forstås før en flytting. Den rette brygga er 4,2 m bred og bruker 6 m lange moduler. Flyttes 15-metersskroget innover til en rett brygge på 36 m i Vardø, blir minste dybde 3,03 m til venstre og 2,76 m til høyre. Ved 30 m i Mandal blir det 3,81 og 2,86 m. De korte lengdene er bare regnet på i samme terrengnett. Valgte lengder er forsøk, ingen fasit på hvor lang brygga må være.

**Seilas.** Samme båter, mottak, vær og motorer som i forrige forsøk. To steder × to båter × to retninger × to motorer per rad. Ekstra kontroll av skrogsporene innen 90 m mot tredekket, pælene og fenderstolpene i `tools/harbour/brygge.py` og plasseringen i `view3d/22-docks-air.js`. Avstand fra skrog til utsiden av en stolpe i plan, uten bølger. Minste avstand er et anslag fra prøver langs sporet. Små positive tall kan ikke garantere fri passasje mellom prøvene.

| Brygge i forsøket | Ankomster | Skrogspor over dekk | Minste avstand til fenderstolpe | Sum spillminutter |
| --- | ---: | ---: | ---: | ---: |
| T, bare opprinnelig kai i kollisjonskartet | 16/16 | 6 | Overlapp | 264 |
| T med hele dekket i kollisjonskartet | 16/16 | 0 | ca. 2 cm | 266 |
| Rett, venstre | 16/16 | 0 | ca. 8 cm | 266 |
| Rett, høyre | 16/16 | 0 | ca. 7 cm | 273 |

De seks overlappene var avganger i en lokal prøve med forlenget brygge. Benken registrerte ingen av dem på vanlig måte. Også den nye brygga må legges inn i `farbSiteM` og kontrolleres separat. Det er ikke påvist seks slike kollisjoner i dagens spill. Ingen av de 64 sporene overlappet kartlagt tørrfall i utsnittet. Begge båttypene kan ligge med baugen ut ved rett brygge, sjarken på venstre og kyst15 på høyre side med dagens `berthSide`. Ingen klar tidsgevinst.

**Gjenta.** Samme avhengigheter som i forrige forsøk. Bruk `python3 tools/autonav/rorbuplass.py /tmp/rorbu --fetch --variant unmapped --sail` og gjenta uten `--fetch` med `deck`, `left` og `right`. De fire variantene bruker et eget, større kartutsnitt. For 3D, uten `KYST_LITE`, kjør `python3 tools/autonav/rorbuterreng.py /tmp/rorbu/venstre --variant left` og tilsvarende med egen mappe for `right` og `deck`. Dette er separate lokale målinger. Oppsettet gjelder disse to stedene og forutsetter dagens format på det lokale bygget.

**Videre.** Velg side og form etter forholdene. T krever kortere utlegg her. Prøv også en gangvei på skrå ut til dypt vann. Før spillendring må fysisk brygge, kart, manuell styring, Hopp og autonav bruke samme geometri. Avklar dybdeavvik og stolper. Havnepunktet 15 m fra den gamle kaifronten havner inne i gangveien på begge prøveplassene. Kontroller særlig fallback uten havnemanøver og åpning av gamle lagringer. Ingen av disse nye plassene er godkjent for flytting.

### Korte etapper fra og til kai ved Husøy, 17.12.2026

**Feilen.** Trebåten på 7 m lå 12,38 m fra havnas kartpunkt. Ved tre sjøpunkt 35 m fra båten gikk planleggeren tilbake til kartpunktet. Den krevde over 42 m for å prøve én kaimanøver. Plotteren avviste disse rutene før visning, slik den skulle. Ved 50 og 80 m kunne båten gå ut i de tre retningene.

**Endringen.** Kartplotteren bak `#autonav2` og benken med ny Autonav krever kaimanøver ved hver oppgitt kaiplass. På korte strekninger kan manøveren møte ruta tidligere. To kaier får hver sin halvdel av strekningen. Hver manøver trenger minst to ganger lengden på tilkoblingen og én meter ekstra. Ligger sjøpunktet under to meter fra tilkoblingen, strekkes denne til punktet. Ellers kunne oppryddingen fjerne målet. Skrogkontrollen gjelder fortsatt hele banen. Plotteren avviser mer enn avrundingsavstand (2 cm) fra bestilte ender på hver etappe. Et kortere alternativ kan heller ikke vinne ved å droppe en kaimanøver.

**Målt lokalt.** Med hele kystkartet ved Husøy gikk kontrollen av begge etappene gjennom for 4 av 12 rundturer før og 12 av 12 etter. Sammenligningen brukte funksjonene fra `b54db124c` og den nye planleggeren på samme side. Sjøpunktene lå 30, 35, 40 og 45 m fra båten, rett ut til babord og 45 grader på hver side av den retningen. Med 35 m og vanlige veipunkter seilte vi også alle tre turene i begge motorer. Alle seks tok samme punkter som vist ved avgang, passerte sjøpunktet innen 1 cm og kom tilbake til Husøy uten registrerte hendelser. Målestokken er spillkartet. `tests/autonav2.py` gjentar kontrollen ved 35 m med fiskestopp og prøver også tvunget feil i havnesøket.

**Avgrensning.** Ingen endring av kaier, dybder, manuell seilas eller Hopp. Benkens eldre resultater der en havnemanøver manglet må skilles fra fullførte turer med den nye regelen. En avvisning teller fortsatt som manglende dekning.

**Kontroll ved rorbuene.** Ved de opprinnelige plassene i `rorbuplass.py --variant original --sail` prøvde vi to båter i begge retninger. I Vardø rapporterte den gamle benken fire ruter. Med krav om manøver ved begge kaier gikk bare sjarken inn til rorbua. Begge motorene kom fram der. I Mandal ble alle fire fremdeles avvist. Dette er tall for benken. Plotteren hadde allerede en egen kontroll som avviste forskjøvet kaiplass før visning. Bruk samme krav ved videre arbeid med disse rutene.

### Fartøy som kommer til etter avgang, 17.12.2026

I sanntid ser `styrWatch` etter stillestående fartøy langs banen. Et sjøpunkt fikk samme unntak som en kaiplass. Hvis vakta oppdaget en sperring lenger ute, kunne et mislykket søk etter en omvei ta hele den kontrollerte etappen ut av planen. Da sto de enkelte punktene igjen uten banen vakta fulgte.

Med en rute fra kartplotteren gjelder unntaket ved kai bare i den enden der båten faktisk har kaiplass. Et nytt søk underveis starter i sjøen. Når det ikke finner noen omvei, beholdes banen og hvor langt båten var kommet. Vakta kan da fortsatt holde båten i ro og slippe henne videre når hindringen er borte. En ny etappe får ny kontroll også om klokkeslettet og avstanden langs banen er lik.

Prøven bruker et simulert fartøy og et mislykket søk. Den gjelder vakta mens spillet er åpent. Bakgrunnsseilasen bruker minuttsteget. Hopp beregner tiden separat og flytter båten rett til neste stopp. Se prøven nedenfor. Se «Veien videre fra fiskefeltet» nedenfor om avdrift etter fiskestopp.

**Nettleserprøve.** I bygg `16ad382751e4` lot vi båten gå fra begynnelsen av banen ved Husøy med `styrTick` til 27,50 m langs kurven. Så ga `farbPose` et simulert fartøy ved sjøpunktet. Etter to spillminutter svarte søket én gang med «ingen vei». Båten lå stille på samme bane og fortsatte til 28,94 m etter at fartøyet ble fjernet. En første lokal prøve som satte bare avstanden uten å oppdatere indeksen, fikk båten tilbake til starten. Gjenta med faktisk seilas frem til hindringen, så indeksen følger avstanden.

### Sperret sjøpunkt i bakgrunnen og ved Hopp, 17.12.2026

**Autonav i bakgrunnen.** Ved Husøy lå det en simulert båt på sjøpunktet etter avgang. Før gikk båten gjennom sperringen i bakgrunnen selv om den ventet i sanntid. Seks sjekker i `styr.test.mjs` var røde. Etter første forsøk krøp båten framover mens den ventet. Nå runder vi ned til et helt måleintervall før stopp. To sjekker i `benktur.test.mjs` viste også at benken manglet opplysningen om at ruta var lagt i kartplotteren. Den er med for ny Autonav med kaimanøver der det trengs.

`styrWatch` og `styrMinute` går langs samme kurve med høyst to meter mellom målingene og tar med endepunktet. De sjekker skroget mot stillestående fartøy og svingområdet ved bøyefortøyning. I bakgrunnen kontrolleres hele minuttets seilas og to båtlengder pluss ti meter videre, begrenset til etappen. Båten venter med samme rute og prøver igjen neste spillminutt. I denne versjonen ble det bare søkt etter omvei i sanntid. Se «Veien videre fra fiskefeltet» om senere forsøk i bakgrunnen. Båter i fart må undersøkes videre.

Lokalt i bygg `d9c83b2ddcd7` la vi ut tre rundturer fra Husøy med trebåten, med sjøpunkt 35 m fra kaiplassen og retur til kai. Etter «Kast loss» la vi til en ankret båt ved punktet i `npcStates` til og med fjerde minutt. Alle tre holdt posisjonen, ga én beskjed, passerte innen én centimeter da det ble ledig og kom hjem uten registrerte hendelser. På fire gjentatte strekninger à 150 m ved Husøy tok 360 kall til vakta til sammen 0,86–1,05 s med spillets trafikk. Det er en lokal måling av vakta alene. Mål også innhenting etter lange fravær på telefon.

**Hopp, grunnlag for steg 145.** Den tidligere antakelsen om at Hopp bruker samme minuttsteg var feil. `hopRun` beregner tid og pris, `hopDo` setter posisjonen og kaller `arrive`. I en lokal prøve med simulert betaling var prisen fem kroner både med og uten hindring. Da en båt la seg på punktet mellom pristilbud og levering, havnet båtene oppå hverandre. `hopDeliver` registrerte hoppet som brukt mot en lokal erstatning for serveren. Ingen penger ble brukt.

Jonas ønsker å levere hoppet også når målet er opptatt og foreslo å legge båtene side om side. Vi prøvde plasseringen isolert ved de tre sjøpunktene og ett lenger ute ved Husøy. Med en 7 × 2,26 m trebåt og et simulert 8 × 4 m skrog gjennom målet, orientert nord–sør, ga `farbPose` med to meters margin og `planKeel()` plass til et parallelt skrog på begge sider seks meter fra målet i alle fire prøvene. Langs banen var nærmeste ledige målepunkt 8–10 m før målet. Vi prøvde hele meter. Tallene gjelder disse skrogene og denne orienteringen. Ingen levering til alternativ posisjon er bygd.

Forslag til steg 145. Kontroller før kjøp og rett før levering. Foretrekk nøyaktig mål. Vis spilleren en nær plass med trygg klaring hvis det er trangt, med grense for avvik avtalt før kjøpet. Bekreft at plass og kurs gir samme handling og en trygg fortsettelse. `startSet` bruker posisjon og kurs, `startHaul` bruker avstand til begge ender, `dropAnchor` sjekker bunn og svingrom. En kaiplass må fortsatt gi riktig fortøyning. Kontroller også sporet hjem og neste etappe fra faktisk posisjon så båten ikke flyttes tilbake til sperringen. Hvis ingen plass fungerer, må spilleren få et reelt valg før hoppet regnes som levert. Behold refusjon som siste utvei. Pris, kjøp og levering står uendret i 143.

### Veien videre fra fiskefeltet, 17.12.2026

**Feilen.** Ved Husøy flyttet vi båten 12 m mens den fisket. Før rettingen flyttet spillet den omtrent 12 m tilbake på et kvart spillsekund. Med 80 m avdrift mistet den kontrollerte banen i bakgrunnen. Grensen i `baneAdrift` var 25 m. Under grensen begynte båten på den gamle banen. Over grensen kunne den gå videre på enkeltpunktene etter et mislykket søk eller rett ved første minutt i bakgrunnen.

**Ruter fra plotteren.** Når neste etappe begynner i sjøen, kontrollerer `styrTick` og `baneSail` avstanden fra faktisk posisjon til starten. To centimeter dekker avrundingen i kartkoordinatene. Ved større avstand søker `styrLeg` fra der båten ligger til det samme målet. Den venter under søket. Svar fra gammel posisjon forkastes. Bare denne etappen erstattes. Etter to mislykkede forsøk stopper Autonav og legger gjenværende mål tilbake i plotteren uten hjelpepunktene. Avvisningen ved for liten dybde gjelder fortsatt. Eldre planer uten `b2.plot` beholder sin tidligere behandling av avdrift.

**Klokka.** `playMinutes` og bakgrunnsbenken gir søket tid til å svare. Innhentingen gir fra seg resten av minuttene til neste runde i opptil 20 sekunder per søk, som ved søk rundt grunt vann. Med den gamle løkka og det nye søket gikk alle 40 minuttene før svaret kom. Med endringen ble 39 av 40 minutter liggende igjen etter første steg, og båten kom hjem i løpet av dem. Dette prøves i `tests/autonav2.py`. To samtidige søk for ulike båter ga riktig startposisjon for begge. En kopi av planen lest tilbake fra JSON ventet ikke på den andre planens søk.

**Målt lokalt i Chromium med hele kystkartet, bygg `8cbef9af9a03`.** Båten gikk fra Husøy til et fiskestopp med retur til samme kai. Vi flyttet trebåten henholdsvis 12 og 80 m ved fiskeslutt. Alle fire prøver fikk ny start innen fire millimeter av posisjonen. Tiden fra svaret til kai var 6 og 5 spillminutter i sanntid, 6 og 6 i bakgrunnen. Deretter fikk spillets egen vind og strøm flytte båten under fisket. Tabellen gjelder disse turene. Utseilasen gikk i bakgrunnen. Avstand ved fiskeslutt er målt fra det valgte sjøpunktet.

| Havn | Båt | Planlagt fiske | Retur | Avstand ved fiskeslutt |
|---|---|---|---|---|
| Husøy | Trebåt | 1 og 2 t | Sanntid | 412 og 357 m |
| Husøy | Trebåt | 1 og 2 t | Bakgrunn | 317 og 413 m |
| Husøy | Sjark og kystbåt 15 m | 1 t | Bakgrunn | 349 og 296 m |
| Gamvik | Sjark og kystbåt 15 m | 1 t | Bakgrunn | 370 og 339 m |
| Lindesnes | Sjark og kystbåt 15 m | 1 t | Bakgrunn | 364 og 279 m |

Alle ti kom til riktig havn uten registrerte hendelser. Det var ulike vind- og strømforhold gjennom prøven. Bruk de fire flyttingene med kjent avstand til å sammenligne motorene.

**Stillestående fartøy.** Etter to spillminutter i ro prøver bakgrunnsseilasen én omvei per sammenhengende sperring. Hvis forsøket mislykkes, beholdes banen. Vakta sjekker hver gang båten skal videre. På en tur fra Husøy satte vi et simulert fartøy for anker 60 prosent ute på banen etter avgang. Båten kom til sjøpunktet i minutt 11. Minste målte klaring mellom skrogene på den nye banen var 5,09 m ved måling hver halve meter. Med sperringen på selve målet lå båten fortsatt 31 m fra målpunktet etter 40 minutter. Da vi fjernet sperringen, kom den fram i minutt 41. I begge tilfeller lå den innen en centimeter ved ankomst. Målingen er tatt i `arrive` siden båten kan drive etterpå.

Ved et varig opptatt mål venter båten til det blir ledig eller spilleren endrer planen. Prøvene gjelder vanlige fiskestopp og stillestående hindre. Redskapsarbeid, fartøy i bevegelse og Hopp krever egne prøver.

**Testkjøring på 4ce705584.** `autonav2` (25 sjekker), `styr` (117), `benktur` (25) og `trackfollow` (12) besto. Av de 37 nettlesertestene valgt av `changed` ble 31 markert grønne og to feilet på nytt alene. `omstart` traff tidsgrensen ved andre valg av startsted selv om Playwright meldte at velgeren var synlig. `innhenting` manglet to observasjoner av lasteskjermen ved oppstart etter 14 dager. Ved måling var klokken ajour mens «Laster båter og havner» fortsatt sto på skjermen. Begge feilene ble gjenskapt på forrige versjon (`52cd3fc99`).

Fire lokale prøver ble utelatt. `kapplopshot` ble avbrutt etter rundt 40 minutter i stående format. `flatehjelp`, `autoprovetest` og `kamerasnudd` ble ikke startet. Testene ble valgt på grunn av en endring i `08-actions.js`. De prøver kappløpet, hjelpeknapper, førstegangsoppstart og kameraretning. Ingen av dem prøver det endrede tilfellet der avspilling av fravær venter på et nytt Autonav-søk. Den situasjonen er prøvd i `autonav2`. Ingen varig endring i testutvalget.

**Falskt grønt i `trip2`.** Blant de 31 grønne er én som ikke viser det vi trenger. I en lokal kopi av testen målte vi båtens tilstand og posisjon hvert 30. millisekund. Rute 4 utløste «Ruta går over grunt vann» på WP1–WP2 og WP6–WP7 (2,9 m og skjær). Båten ble i Finnsnes med null målt bevegelse. En kontroll der avgangsklikket ble blokkert ga også grønt. `tests/run.py` krever bare sluttstatus i havn for denne turen. Bruk ikke dette resultatet som bevis på avgang, fiske eller retur. Ta vare på varselet om manuell rute og prøv selve turen på en trygg rute.

## Hovedleden (F4, steg 144, 27.12.2026)

Jonas 27.12.2026: «Start steg 144». Hvordan det virker, står i `docs/systemer/autonav.md` 4.12å. Her står målingene og det som ble avgjort.

### Målt først: planleggeren uten nett

Samme maskin, uten struping, havnedybdene på, `tools/autonav/par.py`.

| Hva | Resultat |
|---|---|
| Risør–Bugøynes med skiff, sjark og kystbåt på 21 m | siden går tom for minne og krasjer etter 66–69 s |
| Flekkerøy–Honningsvåg med skiff og sjark | det samme, etter 79 og 89 s |
| 239 av parene (de første i hver kvart): 57 hoppet over (grense ved kaia, eller samme båt som en annen i lista) | 179 har vei, **3 uten vei**: Sommarøy–Husøy med skiff, sjark og 21-metersbåten («søket ble for stort», 64–76 s) |
| Tiden for et par | median 9,5 s for skiffen, 6,8 s for sjarken, 7,6 s for 21-metersbåten, 11,3 s for den største; lengst 166 s |

De to radene øverst er de lange parene `tests/allpairs.py` har fra før, mellom fiskemottak. Etterpå måles også byenes egne kaier (`BYER` i `par.py`): Oslo verft, Kristiansand, Hammerfest, Bergen verft og Alta. Kirkenes har ingen kai i spillet; nærmest er Bugøynes, og Vadsø for de største.

### Tre valg i byggingen

1. **Egen fil og ikke et nytt felt i `leinett.json`.** Den fila hentes av alle ved oppstart og leses av dagens Autonav. Den nye hentes bare når den nye Autonav spør om en lang vei.
2. **Nettet får egne veier for de store båtene.** Med Kystverkets leder alene hang nettet sammen fra Oslofjorden til Kirkenes bare for skiff og sjark. For 21-metersbåten var det tre deler, for tråleren på 75 m fire: ledene går for nær land, over grunner eller under bruer hun ikke kan ta. Der søker planleggeren selv en vei rundt, én gang for alle, når nettet lages.
3. **Målt, ikke oppgitt.** Kystverket oppgir dybde på mange leder, men båten i spillet går på spillets kart. Bredden og dybden er derfor målt på det samme kartet planleggeren bruker.

### Nettet som ble laget

53 773 steder og 62 094 etapper, 55 469 km farled og egne veier. 583 av etappene går under en bru; den laveste er 3 m over høyeste flo, med høydene spillet har i dag (de ekte er steg 141b).

| Båt | Egne veier funnet der leden ikke gikk an | Etapper åpne for henne |
|---|---|---|
| Skiff | 195 av 195 | 62 094 |
| Sjark | 669 av 669 | 60 459 |
| Kystbåt 21 m | 2 222 av 2 228 | 53 912 |
| Ringnot 38 m | 1 423 av 1 442 | 52 817 |
| Autoliner | 708 av 735 | 51 428 |
| Snøkrabbebåt | 294 av 323 | 39 059 |
| Bunntråler | 941 av 983 | 37 660 |
| Pelagisk tråler, 75 m | 427 av 473 | 31 022 |

(6 og så 4 m fri til sidene; det samme strekket kan være spurt i begge rundene. Antallet åpne etapper sier ikke hvor mange havner hun når: de trange stykkene er delt fint, og det er de som er stengt for de store.)

Prøvd 28.12.2026: alle de 20 båttypene har vei over nettet mellom ytre Oslofjord og Kirkenes, begge veier. Skiffen går 1 366 nautiske mil og den pelagiske tråleren 1 410, og søket tar 23–168 ms uten struping.

### Omveiene i nettet og kaiene langt unna (28.12.2026)

Målingen av parene fant to hull som ikke syntes på de lange rutene:

- **Kaier langt fra leden.** Fra Dønna er det 19 km over vann til den nærmeste farleden, og Vega–Dønna med 21-metersbåten tok over ti minutter. 47 kaier hadde over 5 km til nettet. De har fått egne veier inn.
- **Omveier i selve nettet.** Farledene går langs kysten og inn til byene, ikke alltid fra et sted til det neste. Veien over nettet er nå sammenlignet med korteste sjøvei på et rutenett av kysten mellom 1 306 steder. På 455 strekk var den over 20 % og 2,5 km lengre, 11 km i snitt. Alle har fått egen vei, 6 974 km i alt.

| Strekk (skiff over nettet, km) | Før | Etter | Sjøveien |
|---|---|---|---|
| Utenfor Mandal | 15,9 | 12,4 | 12,5 |
| Titran–Mausund, vest for Frøya | 159,1 | 31,1 | 31,1 |
| Vega–Dønna, på vestsida | 70,5 | 58,4 | 54,8 |
| Utenfor Sørøya | 165,2 | 42,7 | 42,7 |

De fire står i `tests/unit/hovedled.test.mjs`, også for 21-metersbåten. Vega–Dønna med henne tar nå 38 s.

### Svingene de store ikke fikk (28.12.2026)

Første utgave av nettet lot en båt svinge bare der bredden på begge etappene holdt. Bredden er avstanden på den trangeste siden, og sier ikke hvilken side det er. For båter på 40–75 m stengte det tusenvis av svinger de klarer fint, og de gikk lange omveier uten at noe så feil ut. Tre ting ble gjort:

1. Regelen selv regner den største av inner- og yttersiden, ikke summen av dem.
2. Steder under 15 m fra hverandre er slått sammen til ett (3 139 steder), der ingen båt mister en etappe på det.
3. Hver sving bredden fortsatt stenger, er prøvd med hele skroget. Av 20 847 slike (svinger ganger båter) er 20 429 fri, og de står i fila. De 418 andre er stengt.

Hele nettet er så sveipt med skroget til ni båter. Det endelige nettet (med veiene mellom kaiene under): 378 546 svinger og etapper, åtte treff, alle stengt i fila, og så 378 525 uten treff. Av 30 200 svinger bredden stenger i det, er 29 580 fri.

Samme vei fra området ved Bodø til området nord for Senja, i nautiske mil (21-metersbåten går 152,4):

| Båt | Før | Etter |
|---|---|---|
| Autoliner | 170,0 | 152,4 |
| Snøkrabbebåt | 212,8 | 152,7 |
| Bunntråler | 206,0 | 152,4 |
| Pelagisk tråler, 75 m | 212,8 | 152,7 |

### Parene målt, og veiene de viste manglet (28.12.2026)

`tools/autonav/par.py` spør de 2 229 parene fra `tests/allpairs.py` med fire båter, 8 916 spørsmål, uten struping og med havnedybdene på. Første måling, med nettet slik det var da:

| Hva | Antall |
|---|---|
| Rute | 5 571 |
| Grense ved et av stedene (`innseiling.json`) | 1 989 |
| Den største båten er den samme som en annen i lista | 967 |
| Ingen båt i spillet passer begge stedene | 367 |
| **Uten vei** | **22** |

18 av de 22 er Halden verft (4.12å i systemdokumentet, og steg 290). De fire andre var kystbåten på 21 m Vega–Brønnøysund verft, begge veier (ikke ferdig på ti minutter), autolineren Kopervik verft–Bokn verft og ringnotbåten Lebesby verft–Tana. Målingen viste også 66 ruter som var over 4 % lengre enn en kjent vei mellom de samme stedene, den verste 9,8 nautiske mil. Årsaken var den samme for alle: nettet manglet en vei der. 82 par har nå fått sin egen (`kaipar`, 362 strekk, 1 434 km), og nettet er bygget og sveipt på nytt.

Etter det er hele målingen kjørt på nytt med nettet dagen etter (80 par hadde da egen vei), og så en stikkprøve på det ferdige nettet og den ferdige koden:

| Hva | Hele målingen, 28.12.2026 | Stikkprøven, 29.12.2026 |
|---|---|---|
| Spørsmål | 8 916 | 704 (176 par) |
| Rute | 5 575 | 537, av dem 424 over nettet |
| **Uten vei** | **2** | **0** |
| Tid ustrupet: median / 90 % / lengst | 5–8 s / 32–52 s / 364 s | 8 s / 41 s / 229 s |

Stikkprøven er alle parene som var uten vei eller for lange i den hele målingen (16), og 160 tilfeldige av de 655 som går over nettet. Hele målingen er ikke kjørt på nytt på den siste utgaven (den tar et halvt døgn på en maskin).

- **De to uten vei** er løst: autolineren Kopervik verft–Bokn verft (14,2 nautiske mil) og ringnotbåten Lebesby verft–Tana (108,2). Søket ga opp fra den ene enden; nå prøves det til sist fra målet og ut, og med en kaimanøver til. De tar lang tid: 123 s for Kopervik–Bokn alene på maskinen.
- **Ingen rute er mistet.** 63 av de 537 er klart kortere enn dagen før, den mest med 12,4 nautiske mil (60,2 til 47,8), og én er 0,3 lengre.
- **Det som fortsatt er lengre enn en kjent vei:** noen få par på korte, trange strekk ligger 5–20 % over en kortere vei en annen båt eller den andre retningen har. Den verste er ringnotbåten på 38 m på 22,3 mot 18,7 nautiske mil. Alle er trygge veier.
- **Ventetiden** er planleggerens egne søk i havnene, ikke nettet. Den er punkt 6 i steg 142.

### Vekten

| Fil | Før | Etter |
|---|---|---|
| `leinett.json` (dagens Autonav, i siden) | 102 105 byte | 102 105 byte |
| Siden (`index.html`, upakket) | 10,84 MB | 10,87 MB |
| `hovedled` (egen fil) | – | 1,51 MB, 0,68 MB pakket |

Den nye fila hentes ikke ved oppstart, bare når den nye Autonav spør om en lang vei. En spiller uten `#autonav2` laster den aldri.

### De fire lange veiene etterpå

`par.py --lange --strupet` 29.12.2026, det ferdige nettet: prosessoren bremset fire ganger, to sider om gangen. Tolv par (de fire fra `tests/allpairs.py` og byenes egne kaier), 39 ruter, **0 uten vei**. De ni andre er hoppet over: kaia er for grunn for båten (`innseiling.json`), eller den største båten er den samme som en annen i lista.

| Vei | Skiff | Sjark | 21 m | Den største begge stedene tar |
|---|---|---|---|---|
| Oslo verft–Kirkenes (Bugøynes; for den største Vadsø) | 1 421 nm, 11,0 s | 1 422 nm, 6,2 s | 1 427 nm, 11,6 s | autoliner 1 430 nm, 16,3 s |
| Kristiansand–Hammerfest (verft til verft for den største) | 1 052 nm, 17,6 s | 1 052 nm, 7,3 s | 1 059 nm, 5,5 s | autoliner 1 068 nm, 17,9 s |
| Bergen verft–Svolvær | 593 nm, 15,5 s | 594 nm, 5,2 s | 600 nm, 11,4 s | 21 m er den største |
| Bodø–Alta (verft til mottak for den største) | 313 nm, 14,1 s | 314 nm, 6,5 s | 314 nm, 7,3 s | autoliner 287 nm, 70,1 s |

Tiden er hele planleggingen med begge havnene. **Selve søket i nettet: 30–413 ms, median 194.** Resten er planleggerens egne søk ut av og inn til kaia, som en vanlig kort tur. Det ene på 70 s er manøveren ved den ene kaia, ikke den lange veien. Maskinen var tregere denne kvelden enn dagen før (samme bygg gikk 1,6 ganger så langsomt), så tidene her kan ikke holdes mot eldre tabeller.

Søket selv var først helt på grensen: 1,05–1,13 s fra Oslo til Kirkenes med skiffen. Kysten bøyer av, så luftlinja sier lite om hvor langt det er igjen, og søket så på nesten hele nettet. Nå vet hvert sted hvor langt det er til de to endene av kysten over nettet (`hledEndsG`, regnet én gang per økt), og søket går etter det. 168 veier langs hele kysten med tre båter er like på etappen før og etter; på 400–800 nautiske mil ses det på en sjuendedel av etappene, på 150–400 på en sekstendedel.

### De 41 lange turene seilt (28.12.2026)

`benk.py --lange --autonav ny` på det ferdige nettet, 9 817 nautiske mil med ni båttyper (skiff til den pelagiske tråleren på 75 m), fra 30 til 1 427 nautiske mil, hver tur med begge motorene (båten du styrer selv, og båten som går mens spillet er lukket):

| Motor | Turer | Kom fram | Treff på land, bunn, kai eller bru |
|---|---|---|---|
| Båtmodellen | 41 | 41 | 0 |
| Bakgrunnsturen | 41 | 41 | 0 |

Sju berøringer med båtmodellen var andre båter i fart. De telles for seg og er steg 145 (trafikken). Turene er seilt før søket i nettet ble raskere; de 39 lange rutene med de fire båtene er like på lengde og etapper med begge utgavene av søket.


## Ventetiden (F2 punkt 6, steg 142, niende økt 29.–30.12.2026)

Jonas 29.12.2026: «Start steg 142, ventetiden i Autonav 2.0». Samme dag målte han dagens Autonav på sitt eget nettbrett (OnePlus Pad 3): rundt 8 s fra Myre til innerst i Oslofjorden.

### Hvor tiden gikk

Nesten alt var det samme arbeidet hver gang: å finne veien fra kaia og ut til leden, med manøver, og inn igjen i den andre enden. Det er nå gjort på forhånd for alle stedene og båtene (`tools/leia/havn.py`) og ligger i nettfila. Det spillet gjør når spilleren trykker, er å sette sammen ferdige stykker, legge en kort vei over sjøkartets ruter der det er nærmere, og kontrollere det som kan ha endret seg. Hvordan det virker, står i `docs/systemer/autonav.md` 4.12æ.

Fire grep ga mest etter det:

1. **Ruta vises med en gang, og en kortere hentes bak.** Søket etter en kortere vei var det meste av ventetiden på korte turer, og oftest gir det lite: av 317 turer med en vei ble det lett etter en kortere på 134, og 68 fikk en som var mer enn 20 m kortere, 35 en som var mer enn 5 % kortere. Ruta som vises, er kontrollert og kan seiles. Kommer det en kortere, tar den plassen, men bare når spilleren ikke har rørt ruta eller kastet loss.
2. **Et nei kommer etter ett søk,** ikke etter tre som hver så på alt. Er kartet uten vei, sier det første søket det samme som de to andre gjorde.
3. **Den korte veien prøves tre ganger før ruta vises, ikke ti.** Av 257 korte veier kom 244 på første forsøk, 13 på andre eller tredje og ingen senere. Resten av forsøkene tas bak.
4. **På en tur over 10 km uten ferdig vei stopper søket tidlig,** og ledens vei vises. Hele søket gjøres bak den. Og samme innseiling regnes ut én gang: mellom Tvedestrand og Arendal med ringnotbåten ble de samme 25 kilometerne regnet ut fem ganger.

### Målingen var for snill

De strupede tallene i «Parene målt» og i kravet fra steg 141 er tatt med nettleserens egen bremsing. Den bremser bare hovedtråden. Planleggeren søker i egne tråder, og de gikk i full fart: samme regnestykke tok 0,69 s uten og 0,73 s med bremsen i en worker, og 0,71 og 2,52 s på hovedtråden. `tools/autonav/strup.py` stanser hele sideprosessen tre firedeler av tida og bremser alt likt (2,73 og 2,96 s). Tallene under er tatt slik. De kan ikke holdes mot de eldre.

Benken målte også seg selv: den spurte siden så tett om den levde, at søket fikk mindre tid. Det er rettet.

### Før og etter

`benk.py --autonav ny --bare-cpu`, den faste lista, skiff, sjark, 21 m og den største båten stedene tar, ett løp om gangen på en ellers stille maskin, med tidevann og fisk som benken ellers har og med de ekte dybdene (`#dybde2`). «Før» er bygget fra før steget (etter 144), målt natt til 30.12.2026 på samme måte; «nå» er målt samme dag, etter at de nye byggene (#1131) kom inn.

De samme 41 turene (tolv strekninger, valgt fordi de var trege), før og etter:

| Fra trykket til ruta vises | Før | Nå |
|---|---|---|
| Midterste tur | 5,2 s | 0,8 s |
| Ni av ti er under | 27,5 s | 2,3 s |
| Lengst | 199 s | 3,7 s |
| Over 10 s | 17 | 0 |
| Lengste stans på hovedtråden, midterste tur og verste | 0,27 s, 3,8 s | 0,11 s, 2,0 s |

I sum er rutene 0,998 av lengden før, og ingen er mistet.

Hele lista nå, 327 turer med en vei:

| | Inntil 25 km (309 turer) | Lengre (18 turer) |
|---|---|---|
| Midterste tur | 0,3 s | 2,2 s |
| Ni av ti er under | 1,5 s | 5,3 s |
| Lengst | 8,9 s | 6,7 s |
| Over 1 s | 55 | 14 |
| Over 10 s | 0 | 0 |

**Kravet «en tur på inntil 25 km tar under 1 s» holder for 254 av 309 turer (82 %), ikke for alle.** De tregeste er Reksund med 21-meteren (8,9 s), Tromsøbrua med tråleren på 75 m (8,1 s) og Urangsvåg med 21-meteren (5,2 s). Der er målet et punkt i sjøen i et trangt sund, ingen ferdig vei går dit, og hele sundet må letes gjennom. Av de 46 turene uten vei får 25 svaret på under 1 s, og den tregeste (Storvalen med tråleren) på 9,7 s.

Maskinen er ikke like rask fra gang til gang: samme liste ga kvelden før 0,5 s for midterste korte tur. Tallene er derfor bare å holde mot hverandre, og et nettbrett kan være tregere eller raskere.

De 23 tregeste havneparene fra fullmålingen 28.12.2026 og fra stikkprøvene, med de fire båtene (`par.py --bare … --strupet`): 71 ruter, midterste 2,5 s, ni av ti under 6,0 s. **Fire av dem er over taket på 10 s:**

| Tur | Båt | Tid |
|---|---|---|
| Rennesøy småbåtverft – Finnøy storbåtverft | skiff | 18,0 s (den første veien holdt ikke hele kontrollen, og da ventes det på det strenge søket) |
| Nordfold utstyrsbutikk – Bogøy, og hjem igjen | 21 m | 11,9 og 10,2 s (før de siste grepene 20 og 21 s) |
| Lierstranda storbåtverft – Søndeled utstyrsbutikk | 21 m | 11,6 s (ingen ferdig vei ut for henne i dag, så søket går 26 km ut fjorden) |

De kan kortes mer bare ved å vise ledens vei uten å prøve den korte først, og da får flere vanlige turer en omvei på skjermen de første sekundene. Det er ikke gjort. De to verste før det (Tvedestrand til Arendal og Søndeled til Tvedestrand med ringnotbåten, 122 og 30 s) finnes ikke lenger: verftene der tar bare båter opp til 21 m etter #1131.

**Jonas godtok begge avvikene 30.12.2026** (under 1 s for 82 % av de korte turene, og fire havneturer på 10–18 s), i spørsmålsverktøyet.

**Etter Codex' funn** (under «Feil funnet på veien») spør kontrollen om dybden på flere linjer. Målt side om side med koden før, annenhver gang på samme maskin og strupet: 3 % mer ventetid per tur på en tredel av lista (107 ruter), like mange over 1 s (19), og hver rute er like lang. De ti tregeste stedene på lista, for det meste bruer: 8–10 % mer. Havneparene over: de samme fire er over 10 s. Maskinen var tregere denne dagen (Rennesøy – Finnøy 24–25 s med koden før, 21–23 s med koden etter), så tabellene over er de fra natta.

**Etter den fjerde kontrollen** (buene i svingene og letingen etter grunner) koster kontrollen rundt 8 % mer per tur. Målt mot koden fra den tredje, begge veier (først den ene, så den andre, og omvendt), strupet: den midterste av 65 turer tar 351 ms mot 327, i sum 1 % mer, og 13 mot 12 er over 1 s. På en tredel av lista er alle 107 rutene like lange, og ingen korte tur er over 10 s. De 23 tregeste havneparene: hver av de 71 rutene er like lang, i sum 6 % mer tid, og fire er over 10 s mot tre før (Rennesøy – Finnøy verst, 17,7 mot 16,8 s). Samme kode spriker inntil 20 % fra gang til gang på denne maskinen. Rettingen etter den, om kilen av strandkanten (31.12.2026), koster ingen målbar tid: 31 turer begge veier, den midterste 444 ms mot 480, alle like lange.

**Etter den femte kontrollen** (sprangene i dybden, 31.12.2026) koster rettingen heller ingen målbar tid. Målt mot koden før den, annenhver gang på stille maskin og strupet: 157 ruter og avslag på den faste lista, hver rute like lang. De 104 inntil 25 km: den midterste 452 ms mot 422, i forhold tur for tur 1 % mer, i sum 2 % mer, 25 mot 21 over 1 s, og den tregeste 6,4 s mot 7,0. De 23 tregeste havneparene, 71 ruter: hver er like lang, i sum 9 % mindre tid, og tre er over 10 s mot fire (Rennesøy – Finnøy verst, 19,0 mot 17,6 s).

**Etter de tre hullene ved land** (31.12.2026), mot koden før, målt på samme måte: de 157 rutene og avslagene er like lange. De 104 inntil 25 km: den midterste 560 ms mot 589, 6 % mindre tur for tur, 28 mot 29 over 1 s, og den tregeste 9,2 s mot 7,9. Seks av de tregeste havneparene, fire ganger hver: 8 % mer tid i sum, og mellom 2 % mindre og 12 % mer for hver av dem. Maskinen var 1,3–1,8 ganger tregere denne morgenen enn natta før med nøyaktig samme kode, så sekundene kan ikke sammenlignes med tabellene over, bare de to mot hverandre.

**Alle rettingene samlet, mot koden Jonas godtok 30.12.2026.** Den ferdige koden (f0af8b3cf) og den godtatte, målt annenhver gang på samme stille maskin og strupet, 31.12.2026. Hver av de 107 rutene og de 50 avslagene er like. De 104 inntil 25 km: den midterste 512 ms mot 388, i sum 10 % mer, og 79 av 104 er under 1 s mot 83. Den tregeste er 6,8 s mot 7,0. Seks av de tregeste havneparene, to ganger hver: 16 % mer i sum, og 7–38 % for hver av dem. Lengste stans på hovedtråden er 1,2 s mot 3,5 s.

**Jonas godtok det 31.12.2026** i spørsmålsverktøyet («Ja, godta og flett»). Alternativene var å få den ned først, eller å vente. Én innsparing var prøvd da: å hoppe over letingen der bunnen er dyp nok i hele kartruta uansett. Målt på en tolvtedel av lista (25 turer, to ganger hver) ga den ingenting på den midterste turen og 6 % mindre i sum, og den er ikke tatt med. (I spørsmålet til Jonas sto det 12–17 % på de tregeste turene; det var for høyt, for én forstyrret måling dro opp summen.)

### Ingen rute er mistet

- **Den faste lista:** alle turene som hadde en vei før steget, har det nå, i sum 0,9994 av lengden. Etter #1131 er lengdene de samme (0,9997), og bare Sykkylven verft med bunntråleren er falt bort: det er et småbåtverft nå, og tar båter opp til 21 m. 20 er mer enn 2 % og 50 m lengre: de fleste 50–160 m, den verste i prosent 9 % (91 m, Finnøy med tråleren på 75 m), den verste i meter 588 m av 11,8 km (Steinvåg, samme båt). 10 er tilsvarende kortere.
- **Alle havner med under 7 km mellom seg,** begge veier, med skiff, sjark, 15 og 21 m: 894 turer, ingen mistet, i sum 0,997–1,001 av lengden før. 27 er mer enn 2 % lengre, den verste 9 % (85 og 286 m), og 47 er mer enn 2 % kortere.
- **Stikkprøver av de 2 229 parene langs hele kysten** (hvert niende og hvert trettende par, 1 059 ruter): ingen mistet, i sum 0,99 og 0,98 av lengden før. To var tydelig lengre og er rettet (under). Fire er fortsatt 4–8 % lengre, den verste 40,5 nautiske mil mot 37,7. Der den ene prøvde ruta ut fra Sandshamn med 21-meteren ble lengre (29,6 mot 27,7), lå et fartøy i den ferdige veien akkurat da, og hun går rundt det.
- **Kast loss:** hele kontrollen på hver rute som ble vist på lista, og på den som ble stående: 317 av 317 holder. På stikkprøvene holdt den første ikke hele kontrollen i rundt 1 % av turene. Den ble byttet av en streng rute 2–17 s senere, og «Kast loss» slipper henne aldri på en som ikke holder.
- **Seilt etter #1131 og med ferdig kode** (30.12.2026), alle med begge motorene: hele lista med 327 ruter, også naust og rorbuer, og de 41 lange turene (36 ruter, 8 484 nautiske mil; på fem av dem er kaia i den ene enden for grunn for båten med de ekte dybdene). **726 av 726 seilaser kom fram, 0 treff på land, bunn, kai eller bru.** 14 berøringer var fartøy i fart, 13 av dem med båten på skjermen (steg 145).
- **Vallersund, inn til naustet fra fjorden i sør:** fortsatt ingen vei, som før steget. Brua ved munningen av fjorden stenger på kartet. Fra Oksvoll er det vei.

### Feil funnet på veien

Alle er rettet i steget, og hver har en sjekk i enhetstestene som var rød før.

- **En rute kunne vises og så bli borte.** Den raske runden tror på ferdige stykker som er kontrollert på forhånd, og den hele kontrollen bak sa nei. Fire grunner: kartet langs åpent vann var ikke hentet; et stykke var klarert med under 2 cm å gå på; den fjerne enden av en lang rute ble prøvd uten det samme monnet; og for båter som planer (juksebåten, hurtigsjarken) husket kontrollen at en grunne var fri i full fart, og så ikke på den igjen da hun ble sakket ned og satt 40 cm dypere. Holder den viste ruta ikke nå, planlegges den strengt med en gang, og den nye tar plassen.
- **Farten i en del av en rute var ikke den samme som i hele ruta,** for fartene regnes for hver femte meter fra starten. Delene prøves nå også ett fartssteg til hver side.
- **Et sted der alle de ferdige veiene er stengt i dag,** av en båt eller et bruk som ligger der, ga en feil i stedet for et nytt søk. Og et slikt sted ble ført som «ingen vei», så søket sluttet for tidlig.
- **Den korte veien krevde dobbelt så mye vann som båten trenger.** Dybdene i kartrutene er meter og ble lest som halvmeter. Den var fra tidligere i samme økt og nådde aldri testadressen.
- **Et søk som ble avbrutt, ble husket som svaret.** Det gir nå ingenting og huskes ikke.
- **«Søket ble for stort» der brua er for lav** (Engenes til rorbua i Straumen): søket begynte i den åpne enden. Nå begynner det ved kaia som er stengt inne, og sier brua.

- **En båt tett på siden av ruta ble ikke sett** (30.12.2026). Snarveien i kontrollen av skroget regnet med en ramme uten bredde når den så etter fartøyer som ligger stille. Ruta ut fra Lindesnes med sjarken gikk tett på en båt ved kaia der, vakta ombord så den, og hun ble liggende. 196 av 3 000 prøvde båter ble oversett, nå 0.
- **En smal rygg under siden av båten ble ikke sett** (Codex' kontroll av PR #1158, 30.12.2026). Rett fram spurte snarveien om dybden på linjer med inntil 2 m mellom, og et punkt på kjølen lå mellom to av dem. Nå har hver sideavstand kjølen prøves ved, sin egen linje. På 12 000 tilfeldige rygger langs seilasen overså den 184 som den gamle kontrollen så, nå 0. Med rygger i alle retninger var det 10 igjen av 12 000; de er tatt i punktet om rygger på tvers under. Hele farledsnettet er sveipt på nytt med den rettede kontrollen: 378 525 svinger og etapper, 0 treff.
- **«Ingen vei» i et løp som er så vidt bredere enn båten** (Codex' andre kontroll, 30.12.2026). Er målet eller starten et punkt i sjøen der båten ikke flyter i noen retning, sier planen det med en gang, uten å lete. Den prøvde 64 retninger, og en båt på 21 m i et løp på 7,3–8 m kan ligge fri i en retning mellom to av dem. Nå står hver prøvde retning for alle fram til den neste (skroget som prøves, er så mye mindre at det ligger innenfor båtens eget i hver av dem), og er det tvil, deles de finere. 147 av over 300 slike løp ga feil nei, nå 0. Svaret er det samme på alle 76 turene på de 20 strekningene med et nei, og de 46 uten vei får det litt raskere (i sum 112 s mot 142 s, strupet).
- **En smal rygg på tvers av kursen ble ikke sett** (Codex' tredje kontroll, 30.12.2026). Snarveien spurte om dybden hver meter, og hver 25. cm der det var knapt, så en rygg på 16 cm kunne ligge mellom to prøver. Nå regner den med hvor bratt bunnen kan være akkurat der: kartets egne dybdepunkter står 5 m fra hverandre, og mellom fire av dem går bunnen jevnt. Kan en så bratt bunn rekke opp til kjølen mellom to prøver, spør den tettere, ned til 2 cm, og er det fortsatt tvil, prøves hun stilling for stilling som før. Der dybden går i et trinn (land i dybdekartet, kanten av en gravd havn), regnes det med 40 m per meter. Den bratteste bunnen under 9 m vann i alle 370 kartutsnittene er 11, og 99,96 % av 8 millioner ruter er under 2. Et hjørne av en landrute som veien klipper, regnes ut nøyaktig; ved utstyrsbutikken i Tromsø så heller ikke den gamle måten et slikt. Prøvd på det ekte kartet ved 120 steder langs hele kysten, 16 705 etapper med fire båter: rundt halvparten ble sagt fri, og en prøve hver 2. cm fant ingen feil. Med 12 000 tilfeldige rygger i alle retninger: ingen overses (10 før).
- **En smal topp der båten svinger, ble ikke sett** (Codex' fjerde kontroll, 30.12.2026). I en sving går hvert punkt på kjølen i en bue, og snarveien spurte langs den rette linja mellom endene: 7 cm fra buen ved baugen på en båt på 75 m. Nå spør den langs buen. Prøven ble gjort bredere samtidig, med koden fra før steget ved siden av: 24 000 tilfeldige farter over topper og korte rygger, rett fram, i sving og sidelengs, og der glapp noen fordi sveipets stillinger hver 0,3 m falt andre steder enn uten snarveien. Nå leter sveipet opp det første stedet det er for grunt der stripa ikke er fri (`ground` i `farbSweep`), så det ikke lenger henger på hvor stillingene faller. Av toppene ved noe hun går sakte forbi, og som ikke er brattere enn snarveien regner med, finnes alle de 15 458; koden før steget overså 7 550 av dem. På åpent vann, der sveipet går i steg på inntil 12,5 m, hang det på stegene både før og nå: 1 105 flere ses, 11 færre. På det ekte kartet (90 steder langs hele kysten, 10 620 etapper, fire båter) er svaret det samme på alle de 5 282 frie etappene unntatt én, der det nye sveipet ser en grunne som lå mellom to stillinger.
- **En smal kile av strandkanten ble ikke sett** (funnet i øktas egen gjennomgang etter den fjerde kontrollen, 31.12.2026). Der sjøkartets egne dybder ikke er med, tegner kartet en strandkant ut til 13,5 m fra land, men ikke i en havnelomme eller i gropa som er gravd foran et naust eller en rorbu. Gikk hun ut av gropa over en kile av strandkanten på 5–73 cm og ut på dypt vann, lå kilen mellom to prøver: 5 av 3 338 frie etapper ved 90 rorbuer, og koden før steget så 4 av dem. Nå spør snarveien tettere der strandkanten kan begynne eller slutte mellom to prøver. Ved de samme 90 rorbuene og på åpen kyst ved siden av dem er det 0 av 7 221, og ved alle de 517 rorbuene på kysten 0 av 8 955. På 40 000 tilfeldige farter ved en tegnet strandkant sier hele sveipet aldri fritt over en grunne; koden før steget gjorde det 22 ganger (målt ved de punktene på kjølen en stilling spør om). Ved 90 havner, der sjøkartets dybder er med, var det 0 av 3 668 også før. Hele farledsnettet er sveipt på nytt med den ferdige kontrollen: 378 525 svinger og etapper, 0 treff. Mot den uavhengige observatøren (`farsjekk.py`, 64 strekninger og båter): 0 av 7 680 stillinger og 0 av 3 840 sveip der kartet sier fritt og observatøren ser en berøring.
- **I en sving kunne kjølen gå innom en tørr rute mellom to prøver** (den femte kontrollen, 31.12.2026; tilfellet var 0,04 mm innenfor kanten). Prøven så bare på den rette linja mellom prøvene, ikke på buen. Økta gikk så gjennom alle stedene der dybden går i sprang, og laget en prøve som legger ruter helt inntil hver slik kant med spillets egne regler (`tests/unit/stripesprang.test.mjs`): landrutene, randen av havnesirklene, bassengene, gropene, kanten av sjøkartets vinduer og strandkanten rundt dem. Koden før sa fritt 45 ganger der det var for grunt, av 547 frie; nå 0. I et lengre søk, 180 000 farter, er det 0 av rundt 18 000 frie, og letingen etter den grunne plassen finner hver eneste. Der dybden kan gå i sprang, sier stripa nå aldri fritt.
- **Tre hull til ved land, funnet i øktas egen prøve på det ekte kartet etter den femte kontrollen** (31.12.2026). Ruter lagt helt inntil hver kant ved alle de 517 rorbuene viste at 1 av 193 frie hadde 42 cm for lite vann. Der sjøkartets egne dybder ikke er med, kommer dybden fra ruter på 50 m, og ut fra en landrute kan det gå en smal rygg som er brattere enn kontrollen regnet med. Et lengre søk fant to sjeldnere: skråningen ved en molo slutter i et trinn 6,75 m ut, og ved kanten av et av sjøkartets vinduer kan stranda bli grunnere enn regnet med. Koden før sa fritt 15 ganger for mye i testen, nå 0. I et søk på 980 000 farter er det 0 feil av rundt 25 000 frie. Letingen etter den grunne plassen går forbi 16 av rundt 330 000, alle under 2,1 mm brede. Den samme prøven på det ekte kartet med den ferdige koden: 16 074 farter ved alle de 517 rorbuene og 370 havnene, 0 feil av 244 som stripa sa var fri og 427 som sveipet sa var fri.
- **Nesten rett fram ble regnet som rett fram** (Codex' sjette kontroll, 31.12.2026). Rett fram spør snarveien om dybden langs én felles linje for alle punktene på kjølen med samme sideavstand. Det gjorde den også når hun gikk inntil en promille til siden, og ved baugen på en båt på 75 m lå linja da 7 cm ved siden av veien punktene går. Nå brukes den felles linja bare når ingen av dem går mer enn en tusendels millimeter til siden på hele båtlengden; ellers får hvert punkt sin egen. Samtidig slo den sammen punkter med inntil 1 mm mellom seg (35 av 3 000 båtstørrelser), og det er rettet. 96 av 6 000 tilfeldige topper ble oversett før, nå 0, også av 400 000. Et bredt søk med 18 000 laget steder og 892 000 farter: 0 feil av 20 757 frie, og letingen fant hver av de 341 000 grunne plassene. På det ekte kartet, alle 517 rorbuer og 370 havner, båter fra skiff til de to største: 13 303 farter, 0 feil av 114 stripefrie og 165 sveipfrie. **Hele farledsnettet er sveipt på nytt med den ferdige koden: 378 525 svinger og etapper, 0 treff.** Codex sa ja til den i den sjuende kontrollen.
- **`farsjekk.py` meldte «klaringen for stor»** på skjær som sjøkartets egne dybder allerede har som tørr grunn. Kartet stopper henne på dybden der, ikke på avstanden, så de telles nå for seg.
- **De ekte dybdene hører til den nye Autonav** (30.12.2026). Nettet og de ferdige veiene er lagt med sjøkartets egne dybder ved havnene, som er et eget prøvevalg (`#dybde2`). Med `#autonav2` alene leste spillet de gamle, og da lå fjæra ved Helligvær på ruta til sjarken. `#autonav2` slår dem nå på selv, bak samme lås.
- **To steder fikk en omvei** fordi ingen ferdig vei går gjennom sundet: inn til Egersund nordfra (28,2 nautiske mil mot 25,9) og ved Vega (27,5 mot 18,4). Nettet spørres nå fra begge ender i runden bak, og er omveien svært stor, letes det lenger. Ruta vises med en gang; den korte kommer etter 2–18 s.
- **Skiffen fra Grimstad ble liggende 74 m fra kaia i Lindesnes** (30.12.2026). Et fartøy på 39 m lå der, og båten ser det først når hun er nær. Vakta stoppet henne 1,6 m fra det, og ingen vei kan begynne nærmere enn 2 m. Vakta bruker nå planleggerens egen avstand, så hun stopper mens det er plass til å gå rundt.
- **To småbåtverft uten vei ut** (30.12.2026). De nye byggene (#1131) satte båtplassen midt på kaia. Ved Lysekloster og Gressvik lå den da i 0,6–1 m vann, og ved Lysekloster kom ingen båt ut. De er flyttet 18,5 og 4 m langs sin egen kai (`tools/steder/rett.json`). Ved Gressvik var 18,5 m først prøvd: båten kom ut, men bildet viste vann hele veien rundt verftet. Med 4 m henger det sammen med land, og de seks båtene som flyter der, er seilt ut og inn uten treff. De ferdige veiene for alle 82 stedene med ny kai er lagt på nytt, og de 738 etappene av leden nær dem er sveipt uten treff.
- **Målebenken hoppet over elleve strekninger** fra naust og rorbuer med de ekte dybdene, for stedet finnes først når dybdene er lastet. De er seilt nå.
- **Skriptet som lager nettet, ville skrevet en fil spillet ikke kunne lese** (`tools/leia/led.py`): det leste ikke de ferdige veiene bak i fila. Rettet og prøvd.

### Vekten

| Fil | Etter 144 | Nå |
|---|---|---|
| Siden (`index.html`, upakket), bare dette steget | 10,87 MB | 10,94 MB |
| `hovedled` (egen fil) | 1,51 MB, 0,69 MB pakket | 2,35 MB, 1,17 MB pakket |

Fila hentes fortsatt bare når den nye Autonav er på.

### Åpent etter dette

- **Berøringene med fartøy i fart** (14 på 726 seilaser) er trafikken, steg 145. Vakta ombord venter og går rundt, men ikke alltid i tide.

## Trafikken og resten av kallene (F5, steg 145, 31.12.2026)

Bak `#autonav2` som resten. Hvordan det virker, står i `docs/systemer/autonav.md` 4.12z.

### Kallene, ett for ett

Alle stedene i spillet som spurte den gamle Autonav (`leiaRoute`), hva svaret brukes til, og hva som skjer når det ikke er noen vei. **Fører** betyr at båten seiler svaret; det skal være en kontrollert bane. **Anslag** betyr at bare lengden eller formen brukes; der holder den raske runden, og hun får sin egen bane når hun kaster loss.

| Hvem spør | Hva svaret brukes til | Med flagget | Når det ikke er noen vei |
|---|---|---|---|
| Kartplotteren (`ui/03b-route.js`, `leiaTo`, `draftPlot`) | Fører | Banen legges på kartet før avgang (steg 142 og 143) | Grunnen vises, og ingen rute legges |
| «Kast loss» (`06-services.js` `depart`) | Fører | `styrFirst`: alle turer uten ferdig bane får den her, fortøyd | Spillerens egen tur går tilbake til kartplotteren. Driftsplanen prøver igjen om en halv time |
| Driftsplanens tur (`06h-plan2-engine.js`) | Fører | Søkes i `depart`, før turen er talt og noe er kjøpt | Som over, med grunnen i planens «Venter» |
| Hjem og i ly (`06-services.js` `startReturn`, `shelterReturn`) | Fører | `styrAsk`: hun ligger stille til banen er søkt, og går så | Hjem samme vei: over vannet hun kom over, som før, for hun kan ikke bli liggende i uværet. Hun spør igjen etter 20 minutter, høyst tre ganger |
| Ny vei når leden er stengt underveis (`05-vessels.js` `sailReplan`) | Fører | Banen er prøvd på forhånd, så dette skjer bare med en tegnet rute; svaret er en kontrollert bane | Den gamle Autonav (`last`), som før flagget |
| Turene (`ui/05f-turer.js` `turSail`) | Fører | `turStyr`: hele turen søkes, så går hun | Oppdraget står, og grunnen vises |
| Bøya og «Fortøy» (`ui/10c-dock.js` `buoyGo`, `moorGo`) | Fører | `styrTur` | Grunnen vises, og hun blir der hun er |
| Mann over bord (`ui/10s-mob.js` `auto`) | Fører | `styrTur` | Grunnen vises, og spilleren styrer selv |
| Redningsskøyta (`05-vessels.js` `towRoutes`) | Fører henne og båten på slep | Kontrollert bane for redningsskøytas eget skrog, 20 m | Den gamle Autonav (`last`): hjelpen skal alltid komme |
| Driftsplanens etapper (`06d-plan-felles.js` `drFetch`, `06h-plan2-engine.js` `plan2Make`) | Anslag: tid, vær og drivstoff for turen, og hvilket mottak som er nærmest | `autoVei`, med lengden av banen | Etappen er «ingen vei», og planen velger bort stedet |
| Værvinduet hjem (`06-services.js` `shelterReturn`) | Anslag: hvilken havn er nærmest i ly | `autoVei`, rask | Neste havn på lista |
| Sammenligningen i kartplotteren (`ui/03b-route.js` `leiaCompare`) | Anslag: hvor mye kortere Autonav er enn den tegnede | `autoVei`, rask | Linja vises ikke |
| Første hjemsted (`ui/08c-start.js` `chooseStart`) | Anslag: om feltet kan nås fra havna | `autoVei`, rask | Neste felt på lista |
| «Hopp» (`06j-hopp.js` `hopRun`) | Tid og pris, og plassen hun settes på | Langs banen (`hopBane`; PR #1225, ekte penger, flettet etter Jonas' ja) | Uten bane regnes som før |

`grep -rn "leiaRoute(" src/js` utenfor `core/11-route.js`: alle er enten bak `if (planOn()) return …` eller inne i `autoVei`, som spør den nye først. De tre som fortsatt kan ende i den gamle når den nye ikke finner noe (`last`), er de tre der alternativet er at båten blir liggende i sjøen: redningsskøyta (to veier) og en tegnet rute som er stengt underveis.

### «Hopp» langs banen (31.12.2026)

`hopRun` går nå langs banen med banens farter og klokka for hvert minutt (`hopBane`), som `baneSail` seiler den. Målt med `benk.py --autonav ny --motor bakgrunn --hopptid`: anslaget spurt hvert spillminutt underveis, mot det turen faktisk tok. 20 turer fra Lindesnes til Båtsfjord med skiff, sjark og kyst21.

| | Spørsmål | Minutter feil | Kroner feil |
|---|---:|---:|---:|
| Regnet mellom punktene, som før | 984 | 657, høyst 9 spillminutter | 58: 52 en krone for dyrt, 6 en krone for billig |
| Langs banen, 3 m/s | 984 | 0 | 0 |
| Langs banen, 14 m/s | 890 | 4, alle på én tur | 0 |

De fire i 14 m/s er skiffen ved Lindesnes: sjøen økte, og Autonav tok henne til nærmeste kai en annen vei. I samme vind snudde skiffen fra Bodø mot Helligvær og gikk til en annen havn, så den turen har ingen fasit. Det kan ikke et anslag vite, og det er likt uten bane.

**Snarveien i regnestykket.** Lik fart i begge ender av et spillminutt skjulte først en kort sone med 5 knop ved Lindesnes. Sjekken av fartssoner og havner fanget den, men kunne fortsatt overse høyere sjø mellom endene. Nå regner `hopBane` med bølgehøyde og sjøretning på de samme 15-meterspunktene og ved samme spillminutt som `baneSail`. Bare søket etter fartsgrenser og havner sløyfes når de ligger utenfor det båten kan nå på resten av minuttet, med bremselengden medregnet (`hopClear`). Ellers brukes `baneCap`. På Rørvik–Bodø (178,5 nm) og Kristiansand–Hammerfest (1 052,6 nm) i 3 m/s ga dette samme tid som alle oppslagene. Medianen av tre varme kjøringer var henholdsvis 0,74 og 3,72 s, mot 1,32 og 5,98 s med alle oppslag og 0,23 og 1,23 s med den gamle snarveien.

**Kontrollen av rettingen (02.01.2027).** Codex sa nei til første utgave og rettet den selv (`ee3919b6`, Jonas' valg). Målt på ekte kart etter flettingen: snarveien mot alle oppslagene på 54 turer (0,8 til 1 128 nm, 8, 11, 14 og 18 m/s), alle like på minuttet og krona. Anslaget hvert spillminutt mot seilt tid på 12 turer på høyst 21 nm i 14 og 18 m/s: 817 spurt, ingen feil. På to turer på 175 og 178 nm i 14 m/s ble anslaget opptil 2 og 9 minutter for kort, fordi hun vek for andre fartøy; uten dem høyst 1 minutt, og ingen kroner feil.

**Regnetida på telefon er ikke god nok for lange turer.** Regnestykket går i ett, og skjermen står stille imens (kortet viser «Regner ut turen …»). Med prosessoren satt ned fire ganger: 20 nm 0,4 s, 175 nm 3 til 4 s, 1 050 nm 8 til 17 s. Det er et krav i steg 146 før den nye Autonav åpnes for noen (Jonas 02.01.2027).

## Det benken fant om trafikken (31.12.2026)

Første runde hadde tre berøringer, alle av ferjer, og ingen av land, bunn, kai eller bru. Tre ting lå bak:

1. **Ferja som så ut til å ligge fortøyd (Bru–Sørsundet, pelagisk tråler).** Et av spillets fartøy som har veket, henter inn ruta etterpå. Mens hun gjør det, vises hun der rutetabellen hadde henne litt før, men farten og det hun gjorde, kom fra klokka nå. En hurtigbåt i 48 knop sto derfor som fortøyd med 0 knop, og Autonav stoppet i veien for henne. Nå følger farten, det hun gjør og kaia hun skal til, stedet hun vises på (`sjvThen` i `core/05e-sjovei.js`). Feilen var også hos spillerne og er rettet for alle, ikke bare bak flagget.
2. **Ferja ved siden av kaiplassen (Dønna, kystbåten).** Vakta lot et fartøy nær endene være i fred når det rakk inn i ringen rundt hennes egen plass, og la til hele rekkevidden til fartøyet. Ei ferje på 64 m som la til 40 m unna, ble dermed seilt gjennom. Nå gjelder planleggerens regel: bare et fartøy med midten i hennes egen plass.
3. **Benken selv.** Flagget var bare på mens ruta ble lagt, så kaiplassene og ferjene var som uten flagget under seilasen. Nå er det på hele turen (`benk.py`). Tallene for trafikken fra før 31.12.2026 er målt uten.

**De lange turene (41 stykker, den lengste 1 420 nautiske mil) fant det fjerde,** som strekningslista ikke hadde: 11 gjennomseilinger på de første 44 turene, alle med spillet åpent og alle av skip som kom rett imot på samme linje, eller av ei ferje bakfra. I ei trang lei har den andre ikke plass til å svinge og saktner bare, og ingen fart Autonav kan holde, åpner avstanden. Nå går hun til styrbord for banen der skroget er kontrollert fritt, og blir der til den andre er forbi (`styrVik`, «Møtt rett forfra» i 4.12z). Møtene er så prøvd ett for ett, hvert med sju ankomsttider (fire minutter før til fire etter): 77 møter i Tromsøysundet, Brønnøysund, Rørvik, Bodø, Lurøy, Meløy, Tjeldsundet og ved Skjervøy, 0 berøringer. Det tok fire runder, og hver fant noe: to skip etter hverandre (hun gikk tilbake på banen mellom dem), et skip som saktnet etter at hun var gått ut, og ei lang ferje som svingte midt i et minutt. Målingen etterpå fant den femte varianten ved Skjervøy: hun lå bak et tregere skip i samme lei til vikepliktens kvarter gikk ut, og seilte gjennom det. Nå går hun forbi når det er plass, og holder seg ellers bak.

**Tiden viste det siste.** Skiffen brukte 37 minutter fra Ålesund verft til Ålesund med spillet åpent og 17 med det lukket, uten å røre noe. Et skip lå i banen, og hun så så langt fram som hun trengte for å stoppe: når hun hadde stoppet, så hun det ikke lenger, gikk videre, så det og stoppet, 23 ganger. Omveien ble aldri søkt, for hun lå aldri stille i to minutter. Nå leter hun etter det hun har sett til det er borte, slakker jevnt og stopper én gang (`styrWatch`): 14 minutter. To av de lange turene hadde det samme, 28 minutter hver.

**Tilfeldige møter fant det kartet ikke hadde.** Møter trukket med frø i enhetstestens åpne vann (4–18 knop, 15–120 m, kurs inntil 10° av linja hennes, en sving på inntil 40° underveis), der de andre aldri viker selv.

| Møter | Spillet åpent | Spillet lukket |
|---|---|---|
| Ett skip | 1 berøring av 954 | 0 av 383 |
| To skip samtidig | 5 av 1 626 | 1 av 1 626 |

Uten vikeplikt rører 79 av de 383 henne, så prøven kan bli rød. Med to skip fant den tre hull som er tettet: farten så bare på ett skip om gangen (`styrMost`), hun gikk tilbake på banen uten å se på den neste (`W.look`), og et sidesteg kunne gå nærmere en tredje. Det som er igjen, er tre oppsett (ett av dem kom igjen i tre av trekningene). I alle tre kommer et raskere skip bakfra fra starten av og holder fart og kurs rett gjennom henne; det skal vike for henne (regel 13), og i spillet gjør det det når spillet er åpent.

Punkt 1 er en feil alle spillere har når spillet er åpent (AIS-kortet kan si at en ferje i fart er fortøyd). Den er rettet bak flagget her, fordi punkt 5 i steget sier at ingenting skal være annerledes for spillerne, og slippes til alle i en egen PR.
