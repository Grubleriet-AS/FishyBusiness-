# Steg 270, romjula: det bare Jonas kan se og gjøre

PR #917 venter på deg. Alt er bygd og testet, men ingenting er rullet ut.

1. **Se bildene** i PR-en: kalendervinduet, kalenderkortet, Startpakken, juleutgaven, linja på verftet og ved hoppet, i begge formater. De to nye produktbildene (Startpakken og juleutgaven) er laget med Gemini; si fra om de skal tegnes på nytt.
2. **Flett PR-en** når du er fornøyd. Da går spillet til `test.detstorebla.no`, og migreringen kjøres på testprosjektet av seg selv (den er «ok»: bare tillegg).
3. **På testadressen**, innlogget: Kaiboden skal vise Startpakken bare for en konto som aldri har betalt, og juleutgaven i stedet for Sjøværspakken. Kalenderen vises først 24.12 (før det er det ingen luke å åpne).
4. **Legg ut `shop-checkout` først** (endret 21. og 22.12.2026 for «én Startpakke per konto»; `stripe-webhook` er ikke endret; funksjonen importerer den nye fila `supabase/functions/_shared/forstekjop.mjs`, som må med når den legges ut): på testprosjektet før du prøver på testadressen, og i produksjon før slippet. Før den så som ute: `python3 tools/release/funksjoner.py ute shop-checkout`. Rekkefølgen er trygg begge veier (funksjonen gjør ingenting nytt før produktet finnes, og databasen nekter et vindu nummer to også med den gamle funksjonen), men med den gamle funksjonen får en spiller som avbryter, ikke prøve igjen før vinduet er utløpt.
5. **Prøv dobbeltkjøpet i Stripes testmodus** (testadressen, en konto som aldri har betalt): trykk «Kjøp» på Startpakken på to enheter, eller i to faner. Begge skal få det samme betalingsvinduet (samme adresse). Betal i det ene; det andre skal si at det alt er betalt eller ikke lenger er åpent, og kontoen skal ha én pakke. Avbryt et vindu og trykk «Kjøp» igjen: samme vindu kommer tilbake. Dette er prøvd mot en ekte PostgreSQL og en liksom-Stripe, ikke mot Stripe selv.
6. **Si «slipp nå»** senest 23.12. Slippet rører butikken og `supabase/`, så det trenger `jonas-har-sett`. Migreringen kjøres i slippet, før `main` flyttes.
7. **24.12 om morgenen:** åpne spillet og se at vinduet for luke 1 kommer, og at gaven (Turbotrim 2 timer) kvitteres som «En gave fra Det Store Blå».
8. **Ikke prøvd på iPhone.** Feillista fra spillerne der leses etter slippet (`python3 tools/feedback/agent.py tech`).
9. **Målingen** 27.12 og 4.1 står i `docs/planer/romjul.md` («Måling»).
