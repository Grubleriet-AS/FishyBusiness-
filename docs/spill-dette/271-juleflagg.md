# Steg 271, juleflagget: det bare Jonas kan se og gjøre

PR #929 venter på deg. Den er bygd oppå PR #917 (steg 270) og viser bare juleflagget. Alt er bygd og testet, men ingenting er rullet ut.

1. **Flett #917 først, så #929.** #929 peker på grenen til #917; når #917 er flettet, peker jeg den om til arbeidsgrenen (eller si fra, så gjør jeg det i en økt). Flettes #929 inn i #917 i stedet, går begge ut sammen.
2. **Se bildene** i `docs/okter/2026-12-22-271/` (også sendt i økta og lenket i PR-en): kalenderkortet med linja om flagget (fem luker mangler, og vunnet), Malerverkstedet med juleflagget først i velgeren, i begge formater, og flagget på båten i 3D (din egen og tre andre spilleres).
3. **Ingen Edge Function** er endret i dette steget. Migreringen (`20261222100000_juleflagg.sql`) er «ok» (bare tillegg): den kjøres av seg selv på testprosjektet når PR-en er flettet, og i produksjon i slippet. Den må kjøres etter migreringen fra steg 270 (den trenger `jul_luker`); filnavnet sørger for rekkefølgen.
4. **På testadressen**, innlogget, før 24.12: flagget vises ikke i Malerverkstedet (kalenderen går ikke ennå). Fra 24.12 står det først blant flaggene, merket som ikke vunnet, og kalenderkortet i Kaiboden sier «Du mangler N luker».
5. **Må være sluppet senest 28.12.2026.** Ingen kan ha seks luker før 29.12. Slippes det senere, får de som alt har seks luker, flagget når migreringen kjøres (den gir det til dem), så ingen mister det; de får ingen egen melding, men kalenderkortet sier «Juleflagget er ditt», og flagget står først i Malerverkstedet.
6. **29.12:** en konto som åpner sin sjette luke, skal få meldingen «Juleflagget er ditt» der og da, finne flagget i Malerverkstedet uten å ha kjøpt flaggpakken, og en annen spiller i nærheten skal se vimpelen på båten.
7. **Ikke prøvd på iPhone.** Feillista fra spillerne der leses etter slippet (`python3 tools/feedback/agent.py tech`).
8. **Valg økta tok, som du kan snu med én setning:** (a) de som ikke har vunnet flagget, ser det merket «ikke vunnet» i Malerverkstedet bare mens kalenderen går, og etter 1.1 er det borte for dem; (b) kalenderkortet sier ingenting om flagget til den som ikke lenger kan nå seks luker; (c) flagget finnes bare som vimpel; (d) flaggpakken gir ikke juleflagget.
