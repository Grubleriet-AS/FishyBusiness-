# Steg 270, romjula: det bare Jonas kan se og gjøre

PR #917 venter på deg. Alt er bygd og testet, men ingenting er rullet ut.

1. **Se bildene** i PR-en: kalendervinduet, kalenderkortet, Startpakken, juleutgaven, linja på verftet og ved hoppet, i begge formater. De to nye produktbildene (Startpakken og juleutgaven) er laget med Gemini; si fra om de skal tegnes på nytt.
2. **Flett PR-en** når du er fornøyd. Da går spillet til `test.detstorebla.no`, og migreringen kjøres på testprosjektet av seg selv (den er «ok»: bare tillegg).
3. **På testadressen**, innlogget: Kaiboden skal vise Startpakken bare for en konto som aldri har betalt, og juleutgaven i stedet for Sjøværspakken. Kalenderen vises først 24.12 (før det er det ingen luke å åpne).
4. **Si «slipp nå»** senest 23.12. Slippet rører butikken og `supabase/`, så det trenger `jonas-har-sett`. Migreringen kjøres i slippet, før `main` flyttes. `shop-checkout` er ikke endret, så ingen serverfunksjon må legges ut først.
5. **24.12 om morgenen:** åpne spillet og se at vinduet for luke 1 kommer, og at gaven (Turbotrim 2 timer) kvitteres som «En gave fra Det Store Blå».
6. **Ikke prøvd på iPhone.** Feillista fra spillerne der leses etter slippet (`python3 tools/feedback/agent.py tech`).
7. **Målingen** 27.12 og 4.1 står i `docs/planer/romjul.md` («Måling»).
