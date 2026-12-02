# Åpningen for alle nye, fra lagringene (01.12.2026)

Endringen rører kontoer og lagret spillerdata (`ui/10f-cloud.js`) og databasen (`supabase/`), så den er `hoy` i `tools/ci/risiko.py`. Jonas sa 02.12.2026 «Flett selv»: økta flettet koden og linja i personvernerklæringen inn i arbeidsgrenen selv.

Det bare Jonas kan gjøre:

1. **Testprosjektet:** migreringen `supabase/migrations/20261201230000_apning.sql` er «ok» i `migsjekk`, så `.github/workflows/migreringer.yml` kjører den på testprosjektet nå som den er flettet. Se at kjøringen «migreringer» er grønn.
2. **Prøv den på testutgaven:** åpne `https://test.detstorebla.no/?fra=prove` i et privat vindu (nytt spill), les brevet og ta over båten. Vent et minutt (lagringen), og åpne admin på testutgaven → Trakt → «Åpningen for alle nye». Der skal én ny konto med «Ta over» stå, og lenka «prove» i tabellen per lenke.
3. **I produksjon:** migreringen kjøres av slippet rett før `main` flyttes, og slippet krever `jonas-har-sett`. Trakten viser bare spill begynt etter slippet.
