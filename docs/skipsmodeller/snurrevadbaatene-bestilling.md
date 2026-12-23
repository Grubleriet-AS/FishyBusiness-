# De to snurrevadbåtene, 10,99 og 14,99 m: bestillingen (23.12.2026)

For modelløktene Jonas starter selv (steg 285a og 285b i køen). Arbeidsmåten står i `prompt-blender-ny-bat.md`; denne fila sier hva som er særskilt for snurrevad. Planen for redskapet: `docs/planer/snurrevad.md`.

**Den på 14,99 m er bygd 23.12.2026 (steg 285a):** `tools/boats/snurrevad15.py`, grunnlaget i `snurrevad15-grunnlag.md`. For den på 10,99 m (285b): bildene viser tautromlene på fordekket foran styrhuset på alle tre båtene der det synes (B1), ankerne `seine`, `drum` og `ropes` har formatet sitt i skriptet, og `rope_drum()`, `net_drum()`, `gallows()`, `davits()` og `bin_()` kan brukes om igjen. Det økta lærte: kap. 24 i `sulebas-bygging.md`.

**Den på 10,99 m er bygd 23.12.2026 (steg 285b):** `tools/boats/snurrevad11.py`, grunnlaget i `snurrevad11-grunnlag.md`, og det økta lærte i kap. 25 i `sulebas-bygging.md`. På de små båtene står tautromlene akter midt på dekk, ikke på fordekket.

## Hva Jonas har avgjort

- 23.12.2026: «ikke alle båter skal kunne holde på med snurrevad, for det må de jo nesten være bygget for», og «Jeg skal også lage egne båt-modeller som er laget for formålet».
- Ingen av båtene som finnes i spillet i dag, får snurrevad: «Ingen, bare dine nye».
- To størrelser: «10,99 og 14,99 m».
- Nettrommel, tautromler og galge er en fast del av modellen: «Ja, fast på båten». Spilleren kjøper bare tau og not. Det følger regelen i `CLAUDE.md` om at skipets egne vinsjer, kraner og galge er skrog og står. Selve nota og tauene er redskap og modelleres ikke inn.

## Målene

Ekte båter som lever av snurrevad (over halve fangstverdien 2023–2026, minst ti dager med redskap 61), koblet mot fartøyregisteret 23.12.2026. Bredden er 10 %-, 50 %- og 90 %-tallet.

| | 10,6–11 m | 14–15 m |
|---|---|---|
| Antall båter | 31 (9 bygd fra 2010) | 34 (17 bygd fra 2010) |
| Bredde, alle | 3,6 / 4,0 / 4,5 m | 5,2 / 6,3 / 7,0 m |
| Bredde, bygd fra 2010 | median 4,2 m (3,6–5,6) | median 6,55 m (6,0–9,4); 12 av 17 er 6,5–6,6 m |
| Hestekrefter, median | 225, bygd fra 2010: 400 | 500, bygd fra 2010: 610 |
| Folk om bord med snurrevad (sluttsedlene) | 2 | 3 |
| Fangst per leveringsdag, median (sluttsedlene) | 600 kg (alle under 11 m) | 3 470 kg (11–15 m) |

**Forslag til hovedmål** (Jonas og bildene avgjør):

| | Den lille | Den store |
|---|---|---|
| Lengde × bredde | 10,99 × 4,2–4,4 m | 14,99 × 6,55 m |
| Lasterom | under 20 m³, foreslått 17–19 | rundt 45 m³ (som 15-meteren i spillet, samme hoveddimensjoner) |
| Motor | 350–400 hk | 600–650 hk |
| Mannskap | 2 om bord er nok til å kaste (`crewMax` minst 2) | 3 om bord er nok til å kaste (`crewMax` 4–5) |

- **Grensene for den lille er absolutte:** kortere enn 11 m, smalere enn 4,5 m og lasterom under 20 m³ (høstingsforskriften § 32 d). Er ett av dem over, får hun ikke kaste i fjordene, og da er poenget med henne borte. 4,5 m er ikke under 4,5 m.
- **Den brede varianten av den store finnes, men er sjelden:** 2 av 17 bygd fra 2010 er 8 m eller bredere. To nybygg fra 2025 og en tegning fra 2023 er 14,99 × 8 m med 120 m³ kjølte sjøvannstanker, for not og snurrevad (fiskerforum.com, lest 23.12.2026). Velges den, blir hun mye større enn alt annet på 15 m i spillet, og prisen må følge.
- **Fangsten følger målene av seg selv** (`snvBoat` leser lengde, bredde og lasterom). Økta som legger inn båten, måler på nytt med `tools/kalibrering/snurrevad_fangst.mjs`, der båttypene står skrevet i skriptet og må byttes til de nye.

## Utstyret som skal stå på dekk

Rekkefølgen akterfra er den spillets NPC-båt har (`tools/ships/snurrevad.py`), og punktene er SNV-01 til SNV-07 i `planliste-fiskefartoy.md`.

| Del | Hva | Egen del i GLB-en |
|---|---|---|
| Nettrommel | På ramme akter, under galgen, tom | Ja: den går rundt, og spillet legger nota på |
| Galge | Over hekken, med blokker der tauene og nota går ut | Nei, fast |
| Hekkrull | Bred valse i hekken, lav eller åpen hekk under den | Nei, fast |
| To tautromler | Én per side, foran nettrommelen eller ved styrhuset | Ja, begge: de går rundt, og spillet legger tauet på |
| Vinsj | Drar tauene; kan være ett med tromlene | Nei, fast |
| Kran eller løftebom | Tar sekken inn | Som på de andre båtene |
| Fangstbinge | Der sekken tømmes, foran nettrommelen, med vei til bløggekaret | Nei, fast |

**Hvor store tromlene må være** (regnet, ikke målt på en ekte båt): den lille skal ha plass til 880 m tau per side og den store til 1 980 m, som er det spillet kaster med. Med 25 mm tau tar 880 m rundt 0,55 m³, altså en trommel på 1,0 m bredde og 1,0 m i diameter. Med 30 mm tau tar 1 980 m rundt 1,8 m³, altså 1,2 m bredde og 1,5 m i diameter. Taudiameteren er antatt. Bildene går foran regnestykket.

**Ankere i tillegg til de vanlige:** `seine` med `stern`, `side`, `block`, `bin` og `purse` slik `tools/boats/not75.py` skriver dem og `drawSeine` leser dem (`view3d/20-trawl-seine.js`), pluss `drum` (nettrommelens aksel) og `ropes` (tautromlenes aksler, babord og styrbord). De to siste er nye, og leses først i steg 281.

## Arbeidsflyten modellen må gi plass til

1. Den første bøya og det første tauet går ut over hekken, så nota fra trommelen, så det andre tauet.
2. Tauene hives inn gjennom blokkene i galgen til tautromlene. Ingen står i linja mellom dem.
3. Nota spoles på trommelen til sekken ligger ved hekken eller langs siden, og kranen eller bommen tar den inn over bingen.
4. Fisken bløgges ved karet mens neste kast går. Det trengs plass til to som bløgger på den lille og tre på den store, uten at de står i veien for trommelen.

**Forslag:** ingen garnhaler, linestamper eller teinestabel, bare snurrevad og juksa (`rigs`). Dekket blir da fritt for snurrevaden. På sedlene tar de små litt garn og teiner ved siden av (rundt 10 % av verdien hver på 10–11 m), så det er en forenkling Jonas kan snu.

## I spillet

- To nye rader i `VESSELS` (`core/02-species-gear.js`) med alle feltene i `docs/batplan.md` kap. 4, `lock:true` til steg 283 åpner salget, og feltet `seine:true`. Det er feltet butikken og `snvStart` spør om, aldri typenavnet. Ingen annen båt får feltet.
- Navnet er stedsnøytralt og sier hva hun er («Snurrevadbåt 10,99 m»), uten ekte navn eller verft.
- Prisen settes foreløpig mot nabobåtene, og endelig i steg 283.
- Lasterommet og bredden på den lille sjekkes i `vesseltest`, så en senere endring ikke tar fra henne fjordene uten at noen ser det.

## Bilder som trengs fra Jonas

For hver båt: rett fra siden (gir målene), skrått forfra og bakfra (formen), og minst ett av arbeidsdekket akter med nettrommelen og tautromlene. Bilder av hvordan tauene går fra galgen til tromlene er det som er vanskeligst å finne og betyr mest. Bildene legges ikke i repoet, bare målene.

## Antatt

- Taudiameteren, og dermed størrelsen på tautromlene.
- At rekkefølgen på dekk er som på NPC-båten. Den er tegnet etter typen, ikke etter en tegning.
- At en båt under 11 m klarer seg med 880 m tau per side også utenfor fjordene. Det er slik spillet har det (`SNV.small`).
