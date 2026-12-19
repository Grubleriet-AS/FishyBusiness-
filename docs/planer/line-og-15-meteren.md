# Lina mot juksa, og 15-meteren (plan 19.12.2026)

Status: **V1 A, V2 A, V3 A og V4 A bygd 19.12.2026** (Jonas i sak #870: «100%. Vurderer å kjøre en skikkelig runde på balansering av alle arter og redskap»; Marius: «Da kjører vi ut en oppdatering med det anbefalte forslaget»). Se «Status» nederst.

## Hva det ble bedt om

Marius 19.12.2026: «vi har fått en del klager på linefiske. Flere spillere er frustrert», med denne tilbakemeldingen fra en spiller:

> «ditte linegreine e sørgelig dokke må ialefaaella øke me 100 prosent til ditte går ikkje,ingen som vil kjøpe 15 metring når fiskeriet apå garn/line er heilt ræva»

«Kan vi gå over balanseringen for dette?» Etter målingen: «Ikke bygg ennå», og 15-meteren skal med i samme runde «med forslag først».

## Hva som finnes i dag

- **Lina** (`GEAR.line`, `LINE_KINDS`, `SOAK.line`, `SELQ['line:hyse']` og `['line:bank']` i `src/js/core/10-gear.js`): `q` 0,045 per 100 krok, kalibrert 05.11.2026 mot fangstdagbøkene (ERS 2024–2026: median 111 kg per stamp hyseline på 600 krok). Lina fisker ferdig på noen timer (τ 3 t, ST1 30.11.2026).
- **Tiden** (`gopUnitMin`): en stamp hyseline tar 4,3 min å sette og 21,4 min å trekke. Flere folk hjelper bare opp til plassene ved haleren (`stations.hauler`, én på sjarkene, to på kystbåtene), og mann nummer to gir 30 %. Halerens trinn og høtten tar 10–30 % av tiden.
- **Kostnadene:** agn 5 kg per stamp (`BAITS`, 14–34 kr/kg) og egning 500 kr per stamp i egnebua (`LINE_KINDS.hyse.egn`), eller mannskapet egner 560 krok i timen (`GPRICE.egnRate`), rundt en time per stamp.
- **Juksa** (`fish()` i `core/05-vessels.js`, `JIG` og `effortOf` i `core/03-simulation.js`): 30 × innsats × tetthet kg i timen. En mann med håndjuksa er innsats 2, en maskin 4, og én mann passer tre maskiner. Håndjuksa og maskinene ble doblet 04.10.2026 etter en spilltest («350 kg på ni timer var en lang dag for lite penger»).
- **Garna** (`GEAR.garn`): `q` 0,07 per garn, tak 150 kg per garn, skreifaktor 1,3, τ 14 t. 0,8 min å sette og 4 min å trekke per garn.
- **Båtene** (`VESSELS` i `core/02-species-gear.js`):

  | | Havsjark | Breisjark | 15-meteren | 21-meteren |
  |---|---|---|---|---|
  | Pris | 1,15 mill. | 9 mill. | 18 mill. | 9 mill. |
  | Mannskap | 3 | 4 | 5 | 6 |
  | Juksamaskiner | 5 | 1 | 4 | 8 |
  | Juksainnsats, fullt mannskap | 22 | 10 | 22 | 38 |
  | Stamper | 24 | 33 | 33 | 33 |
  | Garn | 40 | 100 | 160 | 240 |
  | Lasterom | 6,5 t | | 28 t | 55 t |
  | Bløggekar | 300 kg | | 800 kg | 1 200 kg |
  | Plasser ved haleren | 1 | 1 | 2 | 2 |

  15-meteren har ly over dekket, er fra 2012 (21-meteren fra 1978, dyrere service og mer diesel) og kan fiske innenfor fjordlinja, som 21-meteren ikke kan. Kvoten følger hjemmelen og ikke båten (`HJ` i `core/03d-quota.js`), så den er ikke et fortrinn for 15-meteren.

## Målingen 19.12.2026

Regnet med spillets egne funksjoner i en nettleser (`soakHour`, `density`, `targetF`, `biteF`, `clsPrice`), uten flaks, vær og uttak av bestanden: den beste plassen innen 20 km fra havna på et rutenett på 2 km, den 15. i måneden. Juksa som snittet 08–20, hyseline med sild i fem timer, torskegarn 180 mm i 24 timer.

**Per enhet** (kroner, kilo i parentes):

| Havn, måned | Juksa per innsats per time | Hyseline per stamp | Bankline per stamp | Garn per garn |
|---|---|---|---|---|
| Husøy, mars | 5 156 (92) | 4 267 (79) | 1 541 (28) | 5 453 (96) |
| Husøy, juni | 986 (37) | 1 421 (48) | 828 (20) | 837 (38) |
| Husøy, oktober | 1 799 (61) | 2 411 (77) | 1 398 (49) | 1 673 (34) |
| Gryllefjord, juni | 976 (40) | 1 566 (59) | 911 (30) | 1 375 (27) |
| Torsken, juni | 999 (38) | 1 626 (59) | 781 (40) | 1 461 (28) |
| Henningsvær, mars | 1 030 (21) | 1 450 (34) | 394 (8) | 1 601 (32) |
| Henningsvær, juni | 662 (27) | 1 213 (47) | 564 (22) | 543 (22) |
| Båtsfjord, mars | 3 343 (66) | 5 849 (130) | 1 674 (33) | 3 482 (72) |
| Båtsfjord, juni | 1 350 (43) | 3 595 (132) | 614 (21) | 1 421 (44) |
| Båtsfjord, oktober | 1 566 (53) | 2 125 (63) | 564 (19) | 1 523 (46) |

**Per arbeidstime på sjøen for 15-meteren** (tusen kroner; lina med agnet trukket fra, uten kjøpt egning):

| Havn, måned | Juksa | Line, 33 stamper (10,9 t) | Garn, 160 garn (9,1 t) |
|---|---|---|---|
| Husøy, mars | 113 | 12,7 | 95 |
| Husøy, juni | 22 | 4,1 | 15 |
| Husøy, oktober | 40 | 7,1 | 29 |
| Gryllefjord, juni | 22 | 4,5 | 24 |
| Henningsvær, mars | 23 | 4,2 | 28 |
| Henningsvær, juni | 15 | 3,5 | 9,5 |
| Båtsfjord, mars | 74 | 17,5 | 61 |
| Båtsfjord, juni | 30 | 10,7 | 25 |
| Båtsfjord, oktober | 35 | 6,2 | 27 |

Funnene:

1. **Lina gir 10–35 % av juksa per arbeidstime**, i alle havnene og månedene og på alle fire båtene. Med kjøpt egning går enda 500 kr per stamp bort.
2. **Kiloene per stamp stemmer med kalibreringen** (34–132 kg mot medianen 111). Det er juksa som ligger over virkeligheten, og trekketiden som låser lina: 33 stamper er 11 timers arbeid for 30 000–190 000 kr.
3. **Garna gir 60–120 % av juksa per arbeidstime** og står og fisker mens båten jukser. De trenger ikke løftes.
4. **Bankline gir en tredjedel til halvparten av hyselina per stamp** (halvparten så mange kroker, og dyrere agn).
5. **15-meteren jukser som havsjarken** (innsats 22 begge), tar like mange stamper som breisjarken og 21-meteren, og 21-meteren til halve prisen har dobbelt så mange maskiner og 240 garn. Det hun har alene, er ly over dekket, fjordlinja og 28 tonn i rommet.

## Valgene

**V1 Hvor mye lina løftes.**
- **A (anbefalt): dobbel fangst per krok og halv trekketid.** `GEAR.line.q` 0,045 → 0,09 og `GEAR.line.haul` 25/700 → 12,5/700 min per krok. Lina havner på 45–140 % av juksa per time på 15-meteren (Husøy juni: 15 mot 22). Hvorfor: det er det minste som gjør lina til et reelt valg.
- B: bare dobbel fangst (det spilleren ber om). 20–70 % av juksa.
- C: bare raskere trekking. Kiloene per stamp står som kalibrert, men trekket må ned til en firedel for å nå det samme.

Både A og B bryter med kalibreringen mot fangstdagbøkene, slik juksa gjør fra 04.10.2026. Autolina (`AUTOQ`) er regnet mot kystlinas `q` 0,032 og følger ikke med.

**V2 Egningen.**
- **A (anbefalt): la den stå.** Med V1 A er 500 kr per stamp 4–25 % av stampens verdi. Hvorfor: en kostnad som merkes, men ikke avgjør.
- B: senke til 250 kr per stamp.

**V3 Bankline.**
- **A (anbefalt): mål på nytt etter V1** på dypet der lange, brosme og blåkveite står, før noe endres. Hvorfor: målingen valgte plass etter hyselina, ikke etter banklina.
- B: løft `SELQ['line:bank']` nå.

**V4 15-meteren.**
- **A (anbefalt): 45 stamper og flere folk ved haleren teller mer** (`gearMax.stamp` 33 → 45, og mann nummer to ved linehaleren gir 60 % i stedet for 30 % på båter med to plasser). Hvorfor: hun blir linebåten, og 21-meteren får samme fordel ved haleren uten å ta plassen hennes. Stampene må prøves mot dekket på modellen (i dag fire lag, 32 av 33).
- B: senke prisen fra 18 til 12 millioner og la tallene stå.
- C: seks juksamaskiner. Modellen har fire plasser (OB12, `jukseMax` 8 → 4), så det krever nye plasser på modellen.
- D: la henne stå til vi ser hva V1 gjør med salget.

## Fasene

- **L1 Lina** (én økt): V1 og V2 i `core/10-gear.js`. Tester: `node tests/unit/run.mjs` (en ny sjekk av kilo per stamp og minutter per stamp, sett rød først), `geartest.py`, `autolinetest.py` (autolina skal stå urørt), `driftsplan2test` og `driftsplan3test` (planens tidsanslag for stampene), Fiskeguiden leser `SOAK` og `GEAR` selv. Måling: denne planens tabell på nytt, pluss en spilt dag med `fiskeplay.py`. Patchnotat. Risiko `middels` (kjernen), over budsjettet for automatisk slipp når testene er med: PR.
- **L2 Bankline** (kort økt): måle på dypet, så V3.
- **L3 15-meteren** (én økt): V4. `VESSELS` i `core/02-species-gear.js`, `gopUnitMin`, `tests/vesseltest.py`, `tests/unit/` for stampene og haleren, stampene på dekket i 3D sett i begge formater.
- Etter hver fase: salget av båtene og andelen landinger med line leses av i admin-dashbordet før neste.

## Antatt og usikkert

- Målingen er regnet, ikke spilt: uten vær, flaks, nedfisking, fullt bløggekar og fullt rom. Juksa når neppe 113 000 kr i timen i mars i praksis, fordi karet (800 kg) og sløyinga stopper henne. Avstanden til lina er likevel for stor til at det snur bildet.
- Fullt mannskap og alle ved rekka er antatt for juksa, alle stampene på like god grunn for lina, og halerens trinn og høtten er ikke med.
- De andre klagene på lina er ikke lest: `FEEDBACK_AGENT_TOKEN` manglet i miljøet. Om spillerne mest klager på inntekten, eller på at lina er tungvint (egning, agn, antall stamper i driftsplanen, #1125, #881, #911), er ikke kjent.
- Hva dobbel linefangst gjør med bestanden og mottakenes metning, er ikke målt.
- Bygget i målingen hadde ikke hele kysten lagt ut lokalt; kartdataene for Lofoten og Finnmark ble likevel lastet, og tallene derfra er ikke prøvd mot et annet bygg.

## Hva planen ikke gjør

- Rører ikke juksa, garna, teinene eller autolina.
- Endrer ikke kvotene eller hjemlene.
- Gjør ikke lina enklere å bruke (driftsplanens stamper, egningen som arbeid): det står i backloggen under driftsplanen.

## Status

- 19.12.2026: målt og skrevet.
- 19.12.2026, bygd (grenen `claude/plan-line-balanse`, PR #871): `GEAR.line.q` 0,045 → 0,09, `GEAR.line.haul` 25/700 → 12,5/700, mann nummer to ved linehaleren 0,3 → 0,6 (`gopUnitMin`), `VESSELS.kyst15.gearMax.stamp` 33 → 45. `AUTOQ` regnes nå mot `GEAR.line.q`, så autolina står der den er kalibrert (uten det ville den blitt doblet: `soakHour` ganger `G.q` med `AUTOQ`). Egningen står (V2 A). Test: `tests/unit/linebalanse.test.mjs`.
- **Målt etter** (samme måling, det nye bygget), tusen kroner per arbeidstime, lina med agnet trukket fra:

  | Havn, måned | Juksa | Line, 15-meteren (45 stamper, 7,0 t) | Line, havsjarken (24 stamper, 6,0 t) | Garn, 15-meteren |
  |---|---|---|---|---|
  | Husøy, mars | 113 | 50 | 31 | 95 |
  | Husøy, juni | 22 | 17 | 10 | 15 |
  | Husøy, oktober | 40 | 27 | 17 | 29 |
  | Gryllefjord, juni | 22 | 18 | 11 | 24 |
  | Henningsvær, mars | 23 | 17 | 11 | 28 |
  | Henningsvær, juni | 15 | 14 | 9 | 9,5 |
  | Båtsfjord, mars | 74 | 64 | 40 | 61 |
  | Båtsfjord, juni | 30 | 37 | 23 | 25 |
  | Båtsfjord, oktober | 35 | 25 | 15 | 27 |

  Lina er 44–124 % av juksa per arbeidstime på 15-meteren og 27–77 % på havsjarken. En stamp hyseline gir 63–223 kg (før 34–132).
- **Etter Codex' kontroll av 7e1086207 (ett funn, rettet):** driftsplanen hadde sitt eget anslag på 20 min per stamp trukket (`DRP2.work.trekk.line` i `core/06g-plan2.js`), så planen satte av dobbelt så lang tid som trekket tar. Nå 10 min, og `linebalanse.test.mjs` holder anslaget innenfor en tidel av redskapets tid. `driftsplan2test` ble rød på to sjekker med den kortere dagen, begge i testen og ikke i spillet: S1 talte logglinjer om egning og ikke stamper (mannskapet egner nå alle fire i én jobb), og i S9 gikk testbåtens motortimer videre fra kjøring til kjøring, så den ene fikk «Motorstopp. Motoren trenger service» og den andre ikke. S1 teller nå stampene (12 egnet av 12 trukket), og S9 starter hver kjøring med nyservet motor. Banklina (300 kroker) bruker samme anslag per stamp i planen som hyselina, som før.
- **Etter Codex' kontroll av 5a5f3d054 (ett funn, rettet):** 60 %-faktoren slo også inn når lina settes; den gjelder nå bare trekket (`g.op === 'haul'`), og `linebalanse.test.mjs` sjekker setting med to (3,3 min per stamp, som før).
- **`driftsplan2test` S9, kiloene åpent mot lukket:** grønn alene (0,7 %), rød én gang ved siden av andre tester (2,6 % mot grensen 2 %), med like steg. Det er F1 og T1 i `docs/planer/fangst-lik.md` (lina settes i en annen retning åpent enn lukket; testen starter ikke likt), og lina veier mer i summen nå. Grensen er ikke rørt; FM2 (planen husker retningen på lina) lukker det.
- **`src/js/core/06g-plan2.js` er reservert av PR #851** (driftsplanen egner lina selv). Marius 19.12.2026: linja blir i #871, og #871 flettes etter #851.
- **V3, banklina:** påstanden over om at målingen valgte plass etter hyselina, var feil: hvert redskap fikk sin egen beste plass (banklina sto på 55–384 m). Per krok gir banklina 50–120 % av hyselina (300 mot 600 kroker per stamp, samme trekketid per krok), så den er ikke svakere enn hyselina der lange, brosme og blåkveite står, og er løftet like mye av V1. Ingenting endret.
- **Ikke gjort:** de 45 stampene er ikke sett på dekket i 3D (tegningen stopper på fire lag, `view3d/09-landing-deck.js`, som før), og en spilt dag med `fiskeplay.py` er ikke kjørt.
