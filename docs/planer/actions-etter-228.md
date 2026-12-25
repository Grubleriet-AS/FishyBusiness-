# Hva testtrimmingen sparte: regresjonen og porten etter steg 228 (sak #702, 20.12.2026)

Til Jonas, Magnus og Marius. Denne økta har bare lest og målt. Ingen test, terskel eller avgjørelse i porten er endret.

[Actions-gjennomgangen](actions-gjennomgang.md) (steg 224 og 228, 11.12.2026) regnet ut hva trimmingen **ville** spart, på tallene fra før den kom. Her er det målt etterpå.

- **Tallene:** [actions-etter-228-tall.md](actions-etter-228-tall.md). Fila er laget av verktøyet og rettes ikke for hånd.
- **Kommandoen:** `python3 tools/ci/actionstid.py --for 2026-11-27..2026-12-11 --etter 2026-12-12..2026-12-19 --ut docs/planer/actions-etter-228-tall.md`. Den leser kjøringene, jobbene med stegene og resultatfilene fra GitHub med `gh`, og holder svarene i `tests/out/actionstid/`, så neste kjøring bare henter lista over kjøringer på nytt og det som er nytt i den (en kjøring som er kjørt om igjen, får et nytt forsøksnummer og leses på nytt). Hver kjøring den har regnet med, står nederst i tallfila.
- **Fagord:** en *jobb* er én maskin; *jobbminutter* er det GitHub fakturerer, rundet opp per jobb; *veggtid* er klokketiden fra kjøringen starter til siste jobb er ferdig; *køtid* er ventingen på en ledig maskin og faktureres ikke.

## Før tallene sammenlignes

- **Periodene er ikke like lange:** 15 døgn før og 8 døgn etter. Saken ba om 14 på hver side; det finnes ikke ennå. Kommandoen kan kjøres igjen 26.12.2026 med `--etter 2026-12-12..2026-12-25`.
- **Testomfanget har vokst.** En natt hadde i snitt 229 tester før og 265 etter (16 % flere). En ukesrunde hadde 320 og har 364.
- **Det ble rettet mer.** Porten hadde 6,1 kjøringer i døgnet som testet noe før, og 9,4 etter. Summer per døgn går derfor opp selv om hver kjøring er blitt billigere; se på tallene per kjøring.
- **Bare én ukesrunde** ligger i perioden etter (14.12). Tallene for den er én måling.

## Det som er målt

| | Før | Etter | Hva det sier |
|---|---|---|---|
| Nettene: røde tester én gang til, per døgn | 79 min | 25 min | Tiltak 1 (en test med åpen sak kjøres ikke på nytt) virker: 68 % ned. Gjennomgangen regnet med 84 % |
| Nettene: jobbminutter per kjøring | 362 | 311 | 14 % ned, med 16 % flere tester |
| Nettene: veggtid, median | 175 min | 135 min | |
| Ukesrunden: ble sakene skrevet? | 0 av 2 | 1 av 1 | Tiltak 3 virker: runden ble ferdig. Før ble begge avbrutt, og ingen saker ble skrevet selv om 99,4 % av testene hadde et resultat i filene |
| Ukesrunden: jobbminutter per kjøring | 3 080, avbrutt | 3 326, ferdig | Ikke billigere, som gjennomgangen sa. Den anslo rundt 3 560 første gang |
| Ukesrunden: køtid per jobb, median | 0 min | 27 min (p90 125) | Nytt: 40 maskiner og høyst 16 om gangen. Faktureres ikke, men runden tar fem timer |
| Porten: jobbminutter per kjøring som testet noe | 94 | 78 | 17 % ned |
| Porten, lav risiko: jobbminutter per kjøring | 105 | 52 | Halvert etter at 3D-testene gikk ut av porten for lav risiko (valg 4 A) |
| Porten, middels risiko: jobbminutter per kjøring | 102 | 117 | Ikke billigere. Middels 3D-testes fortsatt, og tester nå også rettingen alene mot `main` |
| Porten: veggtid, p90 | 117 min | 75 min | |

Det som **ikke** kan leses av tallene: hvor mye av endringen i porten som skyldes trimmingen, og hvor mye som skyldes at rettingene var andre. Periodene har ulike rettinger.

## De tre største gjenværende kostnadene

Fra perioden etter, i jobbminutter per døgn (tabellen «De største gjenværende kostnadene» i tallfila):

1. **Porten, testene på rettingens bygg og arbeidsgrenen (`tester`): 422 per døgn**, rundt 12 650 på 30 døgn. Middels risiko står for det meste (495 jobbminutter per døgn for hele kjøringene, mot 149 for lav).
2. **Ukesrundens tester: 2 378 per runde**, rundt 10 000 på 30 døgn med én runde i uka, pluss 859 per runde til røde tester én gang til. De tolv tregeste testene tegner alle 3D og er 41 % av testtiden: `npcshot_fisk` 150 min, `vessel3d` 135, `oppshot` 120.
3. **Nettenes tester: 234 per døgn**, rundt 7 000 på 30 døgn. Tre tester er 43 % av en natt: `allesteder` 74 min, `engelsk10` 55 og `tut` 40.

Etter dem kommer røde tester én gang til i porten (`igjen`, 112 per døgn) og jobben `siste` i porten (85 per døgn), som kjører enhetstestene.

## Anbefalt neste tiltak: mål 3D-testene på Mesa (sak #405)

Det målte grunnlaget: de to største radene er begge 3D-tester på maskiner uten grafikkort. Lav risiko ble halvert per kjøring da 3D-testene gikk ut av porten, og de tolv tregeste testene i ukesrunden er alle 3D. Ingen andre tiltak treffer både rad 1 og rad 2.

#405 foreslår å samle oppstarten av nettleseren ett sted (284 testfiler har i dag sine egne flagg) og så måle fem 3D-tester med begge tegnemåter. Det er ikke målt her om Mesa er raskere i dette spillet; tallene i saken er fra et annet spill med mindre scene. Tiltaket er derfor å måle, ikke å bytte.

## Det tallene sier om de andre sakene

- **#377 (ikke bevis på nytt at røde tester er røde, i porten):** forslaget er det samme som tiltak 1 i porten, som ble bygd og tatt ut 11.12.2026 fordi to kontroller fant hver sin vei det ga falsk grønn (se «Tiltak 1» i gjennomgangen). `igjen` koster fortsatt 112 jobbminutter per døgn. Saken bør enten lukkes med den begrunnelsen eller skrives om til en kilde som ikke kan gi falsk grønn. Det er Jonas' avgjørelse.
- **#365 (del `allesteder`):** den er 19 % av en natt. Å dele den gir kortere veggtid, ikke færre jobbminutter.
- **#366 (enhetstestene parallelt, PR #884):** treffer jobben `siste` i porten (85 per døgn) og utrullingen. Lokalt målt fra 242 til 113 s med fire arbeidere.
- **#362 (del etter tid, ikke antall):** 3D-delene pakkes nå etter tid. De lette delene deles fortsatt etter antall; nettene har en veggtid på 135 min i median og 229 på det verste.

## Ikke målt

- En kjøring «testet noe» når et teststeg faktisk gikk på en maskin, også når det bare var enhetstestene i jobben `siste`. En kjøring som ble avbrutt før teststeget, står under «testet ikke noe».

- Tid per test i porten. Resultatfilene der er ikke lest; tallene per jobb er alt.
- Om en kjøring ble avbrutt av en ny commit eller av en merkelapp. 12 av de 75 kjøringene som testet noe, ble avbrutt i perioden etter (6 av 92 før); de som ble avbrutt før porten skrev svaret, står som «risikoklassen ikke kjent» (56 jobbminutter per døgn). I tillegg ble 16 kjøringer i hver periode avbrutt før de kom til en test; de kostet nesten ingenting.
- Utrullingen til testadressen (`deploy.yml`) og migreringene er ikke med; saken gjaldt regresjonen og porten.
- For en del som ble ferdig, er planen satt lik testene den leverte resultat for. Regresjonen sjekker selv at planen og resultatene stemmer (`tools/regresjon/resultater.py`), men bare for kjøringer etter at den sjekken kom.
