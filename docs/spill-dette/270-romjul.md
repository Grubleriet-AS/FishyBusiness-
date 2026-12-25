# Steg 270, romjula: det bare Jonas kan se og gjøre

PR #917 er flettet 22.12.2026 med ditt ja (`f6bf53f43`) og sluppet til detstorebla.no samme dag 10:34 UTC (versjon `16438a24a2d1`).

1. **Se bildene** i PR-en: kalendervinduet, kalenderkortet, Startpakken, juleutgaven, linja på verftet og ved hoppet, i begge formater. De to nye produktbildene (Startpakken og juleutgaven) er laget med Gemini; si fra om de skal tegnes på nytt.
2. **Gjort 22.12.2026:** PR-en er flettet, og migreringen er kjørt på testprosjektet.
3. **På testadressen**, innlogget: Kaiboden skal vise Startpakken bare for en konto som aldri har betalt, og juleutgaven i stedet for Sjøværspakken. Kalenderen vises først 24.12 (før det er det ingen luke å åpne).
4. **Gjort 22.12.2026: `shop-checkout` er ute i produksjon** (versjon 36, med Jonas' ja: «Legg ut uten testkjøp»). Kilden er lest tilbake og er lik pakken som ble prøvd mot en liksom-Stripe (15 OK). Den gjør ingenting nytt før Startpakken finnes i databasen, og de andre varene går som før. Er noe galt, legges versjon 35 (fra `2bae817d5`) tilbake. Den er ført som ute i `tools/release/funksjoner-ute.json`.
5. **Dobbeltkjøpet mot Stripe selv er ikke prøvd, og kan ikke prøves på testadressen ennå** (rettet 22.12.2026; det sto før at det bare var å gjøre): testprosjektet har verken `shop-checkout` eller `stripe-webhook` (begge svarer 404) eller nøklene til Stripes sandkasse (backloggen «L1a»), så kjøpsknappen der sier «Kjøp (test, ingen betaling)». Det er prøvd mot en ekte PostgreSQL og en liksom-Stripe. Jonas valgte 22.12.2026 å legge ut uten den prøven. Settes funksjonene og sandkassen opp der senere: trykk «Kjøp» på Startpakken i to faner med en konto som aldri har betalt. Begge skal få det samme betalingsvinduet. Betal i det ene; det andre skal si at det alt er betalt eller ikke lenger er åpent, og kontoen skal ha én pakke. Avbryt et vindu og trykk «Kjøp» igjen: samme vindu kommer tilbake.
6. **Gjort 22.12.2026: sluppet** med ditt ja («Slipp etter første kjøp»). Migreringen er kjørt i produksjon. Startpakken er til salgs nå, for en konto som aldri har betalt.
7. **24.12 om morgenen:** åpne spillet og se at vinduet for luke 1 kommer, og at gaven (Turbotrim 2 timer) kvitteres som «En gave fra Det Store Blå».
8. **Ikke prøvd på iPhone.** Feillista fra spillerne der leses etter slippet (`python3 tools/feedback/agent.py tech`).
9. **Målingen** 27.12 og 4.1 står i `docs/planer/romjul.md` («Måling»).
