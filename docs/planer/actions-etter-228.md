# Hva testtrimmingen sparte: regresjonen og porten etter steg 228 (sak #702, 28.12.2026)

Til Jonas, Magnus og Marius. Denne økta har bare lest og målt. Ingen test, terskel eller avgjørelse i porten er endret.

[Actions-gjennomgangen](actions-gjennomgang.md) (steg 224 og 228, 11.12.2026) regnet ut hva trimmingen **ville** spart. Her er det målt etterpå, med 14 døgn på hver side. Dette erstatter målingen fra 20.12.2026, som hadde 15 døgn før og 8 etter; to av konklusjonene derfra holdt ikke (under «Det som ble annerledes»).

- **Tallene:** [actions-etter-228-tall.md](actions-etter-228-tall.md). Fila er laget av verktøyet og rettes ikke for hånd. Hver kjøring som er regnet med, står nederst i den.
- **Kommandoen:** `python3 tools/ci/actionstid.py --for 2026-11-28..2026-12-11 --etter 2026-12-12..2026-12-25 --ut docs/planer/actions-etter-228-tall.md`. Svarene fra GitHub holdes i `tests/out/actionstid/`, så en ny kjøring går raskt.
- **Fagord:** en *jobb* er én maskin; *jobbminutter* er maskintid, rundet opp per jobb; *veggtid* er klokketiden fra kjøringen starter til siste jobb er ferdig; *køtid* er ventingen på en ledig maskin.
- **Jobbminutter er ikke penger.** Repoet er åpent, og da koster GitHubs vanlige maskiner ingenting. Tallene viser hvor lenge maskinene er opptatt og hvor lenge vi venter, ikke en regning som er blitt mindre.

## Konklusjonen

**Trimmingen virket der den var rettet: på omkjøringene, på nettenes veggtid og på porten for lav risiko.** Den samlede maskintiden er ikke gått ned. Nettene kjører flere tester, og porten kjører nesten dobbelt så ofte og tyngre for middels og høy risiko.

## Testomfanget

| | Før | Etter |
|---|---|---|
| Kjøringer: netter / ukesrunder | 11 / 2 | 12 / 2 |
| Planlagte tester per natt | 230 | 270 (17 % flere) |
| Planlagte tester per ukesrunde | 321 | 374 (17 % flere) |
| Nettene: planlagte tester som fikk et resultat | 2 529 av 2 529 | 3 240 av 3 240 |
| Ukesrundene: planlagte tester som fikk et resultat | 637 av 641 | 748 av 748 |
| Mangler resultat (delen ble avbrutt); telles aldri som grønne | 4 tester i 2 deler | 0 |
| Røde i nettene / i ukesrundene | 197 / 100 | 242 / 110 |
| Portens kjøringer som testet noe, per døgn | 6,4 | 11,9 |

Et resultat er ikke det samme som grønt: de røde står for seg, og flere av dem i ukesrunden er tester som gikk ut på tid.

## Nettene (uten 3D)

| | Før | Etter | |
|---|---|---|---|
| Veggtid, median | 175 min | 135 min | 23 % ned |
| Veggtid, p90 | 226 min | 209 min | 8 % ned |
| Køtid per jobb, median / p90 | 0,0 / 0,0 min | 0,1 / 0,1 min | ingen kø |
| Oppsett per døgn | 7,9 min | 7,8 min | uendret |
| Testtid per døgn | 198 min | 250 min | opp |
| Testtid per planlagt test | 1,10 min | 1,08 min | uendret |
| Omkjøring av røde tester per døgn | 78,2 min | 21,7 min | 72 % ned |
| Jobbminutter per kjøring | 367 | 332 | 10 % ned |

Hele gevinsten kommer fra omkjøringene (en rød test med åpen sak kjøres ikke på nytt). Testene selv er ikke blitt raskere, og nye tester har spist resten: jobbminuttene per døgn er 285 mot 288.

## Ukesrunden (med 3D)

| | Før | Etter | |
|---|---|---|---|
| Ble runden ferdig, og ble sakene skrevet? | 0 av 2 | 2 av 2 | det viktigste |
| Veggtid, median | 342 min (stoppet av grensen) | 303 min (ferdig) | |
| Køtid per jobb, median / p90 | 0 / 0 min | 27 / 101 min | flere deler enn de 16 maskinene som går samtidig |
| Oppsett per runde | 24 min | 60 min | 77 deler mot 35 på to runder |
| Testtid per runde | 2 430 min | 2 432 min | |
| Omkjøring per runde | 612 min | 546 min | 11 % ned |
| Jobbminutter per runde | 3 080 (avbrutt) | 3 062 (ferdig) | uendret, men nå er alle testene med |

Rundene før ble avbrutt, så testtiden og jobbminuttene deres gjelder færre ferdige tester. Med to runder på hver side er dette enkeltmålinger, ikke en fordeling.

## Porten, etter risikoklasse

| | Kjøringer | Veggtid, median | Veggtid, p90 | Jobbminutter per kjøring | Omkjøring per kjøring |
|---|---|---|---|---|---|
| Lav: før → etter | 24 → 42 | 52 → 32 min | 182 → 45 min | 105 → 54 | 17 → 4 min |
| Middels: før → etter | 52 → 65 | 37 → 39 min | 131 → **215** min | 103 → **152** | 15 → 31 min |
| Høy: før → etter | 13 → 25 | 23 → 39 min | 28 → 117 min | 34 → 99 | 3 → 18 min |
| Ikke kjent (avbrutt før svaret, eller svaret er utløpt) | 1 → 34 | – → 17 min | – → 32 min | – → 45 | – |
| **Alle** | 90 → 166 | 35 → 33 min | 117 → 117 min | 95 → 97 | 14 → 16 min |

- **Lav risiko er halvert** etter at 3D-testene gikk ut av den (valg 4 A).
- **Middels og høy er blitt tyngre.** De tester også rettingen alene mot `main` nå, og 3D-testene er med. Tallene kan ikke si hvor mye som skyldes portens regler, og hvor mye som skyldes at rettingene var andre.
- **Køtiden i porten er rundt null** i alle klassene. Ventetiden der er testtid.
- 35 av de 166 kjøringene ble avbrutt (6 av 90 før). 60 kjøringer til testet ikke noe (en merkelapp, eller avbrutt først); de kostet 56 jobbminutter til sammen.

## De tre største gjenværende tidskostnadene

I minutter per døgn i perioden etter:

1. **Portens tester på rettingens bygg og arbeidsgrenen (`tester`): 686.** Middels risiko er det meste. De 25 lengste testjobbene i porten (84–171 min) har alle 3D-tester i seg.
2. **Ukesrundens tester: 347** (2 432 per runde). Fire 3D-tester topper: `npcshot_fisk` 150 min, `oppshot` 120, `vessel3d` 116 og `sea3d` 104. De to første går ut på tid hver gang.
3. **Nettenes tester: 250.** `allesteder`, `engelsk10` og `tut` er 44 % av den summerte testtiden (de lette testene går to og to samtidig, så summen er større enn 250).

Etter dem kommer portens omkjøring av røde tester: 207 per døgn.

## Anbefalt neste tiltak: raskere tegning i 3D-testene (sak #405)

Nummer 1 og 2 har samme årsak: 3D-tester på maskiner uten grafikkort. Ingen andre tiltak treffer begge. Tidene for SwiftShader mot Mesa på samme GitHub-maskin måles i sak #405, og `sea3d` alene i #704.

## Det som ble annerledes enn i målingen 20.12.2026

- **«Porten er 17 % billigere per kjøring» holdt ikke.** Over 14 døgn er den uendret (95 mot 97).
- **«Middels er ikke billigere» er blitt sterkere:** 152 jobbminutter per kjøring mot 103, og p90 opp fra 131 til 215 minutter.
- Funnene om omkjøringene, nettenes veggtid, lav risiko og ukesrunden som blir ferdig, står.

## Ikke målt

- Tid per test i porten. Bare tid per jobb er lest; navnene på testene er hentet fra jobbnavnene.
- Hvorfor en kjøring i porten ble avbrutt (en ny commit eller en merkelapp).
- Utrullingen til testadressen (`deploy.yml`) og migreringene; saken gjaldt regresjonen og porten.
- For en del som ble ferdig, er planen satt lik testene den leverte resultat for. Regresjonen sjekker selv at planen og resultatene stemmer (`tools/regresjon/resultater.py`), men bare for kjøringer etter at den sjekken kom.
