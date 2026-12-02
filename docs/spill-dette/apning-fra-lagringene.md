# Åpningen for alle nye, fra lagringene (01.12.2026)

Det bare Jonas kan gjøre:

1. **Testprosjektet:** migreringen `supabase/migrations/20261201230000_apning.sql` er «ok» i `migsjekk`, så `.github/workflows/migreringer.yml` kjører den på testprosjektet når den når arbeidsgrenen. Se at kjøringen «migreringer» er grønn. Er den ikke det: kjør fila for hånd i SQL Editor på testprosjektet (`xlrjbqdhdymcdjkqkulx`).
2. **Prøv den på testutgaven:** åpne `https://test.detstorebla.no/?fra=prove` i et privat vindu (nytt spill), les brevet og ta over båten. Vent et minutt (lagringen), og åpne admin på testutgaven → Trakt → «Åpningen for alle nye». Der skal én ny konto med «Ta over» stå, og lenka «prove» i tabellen per lenke.
3. **Godkjenn PR-en med linja i personvernerklæringen** (grenen `ccr-2ec8dc79-personvern-telling`; PR-en åpnes fra https://github.com/Grubleriet-AS/FishyBusiness-/pull/new/ccr-2ec8dc79-personvern-telling) før dette slippes til detstorebla.no.
4. **I produksjon:** migreringen kjøres rett før slippet som tar med koden (som alltid). Trakten viser bare spill begynt etter slippet.
