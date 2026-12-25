# Steg 271, juleflagget: det bare Jonas kan se og gjøre

PR #929 er flettet 22.12.2026 med ditt ja (`1415cbf53`), rett etter PR #917 (steg 270), og sluppet til detstorebla.no samme dag 10:34 UTC (versjon `16438a24a2d1`).

1. **Gjort 22.12.2026:** #917 er flettet først, så #929.
2. **Se bildene** i `docs/okter/2026-12-22-271/` (også sendt i økta og lenket i PR-en): kalenderkortet med linja om flagget (fem luker mangler, og vunnet), Malerverkstedet med juleflagget først i velgeren, i begge formater, og nissen i flaggstanga i 3D (din egen båt i fire vindstyrker, og tre andre spilleres). `nisse-klipp.mp4` samme sted viser hvordan han blafrer. **Det du skal kjenne etter:** ser han ut som en nisse som henger i stanga, også på nettbrettet og litt unna båten?
3. **Ingen Edge Function** er endret i dette steget. Migreringen (`20261222100000_juleflagg.sql`) er «ok» (bare tillegg): den er kjørt på testprosjektet og i produksjon (i slippet 22.12.2026).
4. **På testadressen**, innlogget, før 24.12: flagget vises ikke i Malerverkstedet (kalenderen går ikke ennå). Fra 24.12 står det først blant flaggene, merket som ikke vunnet, og kalenderkortet i Kaiboden sier «Du mangler N luker».
5. **Gjort 22.12.2026: sluppet** i god tid. Ingen kan ha seks luker før 29.12.
6. **29.12:** en konto som åpner sin sjette luke, skal få meldingen «Juleflagget er ditt» der og da, finne flagget i Malerverkstedet uten å ha kjøpt flaggpakken, og en annen spiller i nærheten skal se nissen i flaggstanga på båten.
7. **Ikke prøvd på iPhone.** Feillista fra spillerne der leses etter slippet (`python3 tools/feedback/agent.py tech`).
8. **Valg økta tok, som du kan snu med én setning:** (a) de som ikke har vunnet flagget, ser det merket «ikke vunnet» i Malerverkstedet bare mens kalenderen går, og etter 1.1 er det borte for dem; (b) kalenderkortet sier ingenting om flagget til den som ikke lenger kan nå seks luker; (c) nissen har grønne votter, gullspenne og ansikt mot begge sider av duken, og er dobbelt så lang som et vanlig flagg (1,26 m); (d) flaggpakken gir ikke juleflagget.
