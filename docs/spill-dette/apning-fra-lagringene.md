# Åpningen for alle nye, fra lagringene (01.12.2026)

Endringen rører kontoer og lagret spillerdata (`ui/10f-cloud.js`) og databasen (`supabase/`), så den er `hoy` i `tools/ci/risiko.py` og rulles ikke ut før du har flettet PR-en. Økta kunne ikke åpne PR-er (ingen GitHub-tilgang til Grubleriet-AS fra økta), så det gjør du.

Det bare Jonas kan gjøre:

1. **Åpne og flett PR-en for koden:** https://github.com/Grubleriet-AS/FishyBusiness-/compare/ccr-5e1ba2f4-pusvyd...ccr-2ec8dc79-padlft?expand=1 (grenen `ccr-2ec8dc79-padlft` inn i arbeidsgrenen). Den viser bare trakten: `core/05-vessels.js`, `ui/07b-first-trip.js`, `ui/08-actions.js`, `ui/08b-letter.js`, `ui/10f-cloud.js`, `admin/index.html`, migreringen, testene og dokumentene. Trailerarbeidet ligger alt på arbeidsgrenen.
2. **Testprosjektet:** migreringen `supabase/migrations/20261201230000_apning.sql` er «ok» i `migsjekk`, så `.github/workflows/migreringer.yml` kjører den på testprosjektet når PR-en er flettet. Se at kjøringen «migreringer» er grønn.
3. **Prøv den på testutgaven:** åpne `https://test.detstorebla.no/?fra=prove` i et privat vindu (nytt spill), les brevet og ta over båten. Vent et minutt (lagringen), og åpne admin på testutgaven → Trakt → «Åpningen for alle nye». Der skal én ny konto med «Ta over» stå, og lenka «prove» i tabellen per lenke.
4. **Åpne og flett PR-en med linja i personvernerklæringen:** https://github.com/Grubleriet-AS/FishyBusiness-/pull/new/ccr-2ec8dc79-personvern-telling (bare `src/legal/personvern.html`, kortet «Hvor langt nye spillere kommer i starten»).
5. **I produksjon:** migreringen kjøres av slippet rett før `main` flyttes, og slippet krever `jonas-har-sett`. Trakten viser bare spill begynt etter slippet.
