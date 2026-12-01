# Den anonyme tellingen av første minutt (01.12.2026)

Det bare Jonas kan gjøre:

1. **Testprosjektet:** migreringen `supabase/migrations/20261201230000_steg.sql` er «ok» i `migsjekk`, så `.github/workflows/migreringer.yml` kjører den på testprosjektet når den når arbeidsgrenen. Se at kjøringen «migreringer» er grønn. Er den ikke det: kjør fila for hånd i SQL Editor på testprosjektet (`xlrjbqdhdymcdjkqkulx`). Uten den svarer `tm_step` 404, og ingenting telles (spillet merker ingenting).
2. **Prøv den på testutgaven, også på iPhone:** åpne `https://test.detstorebla.no/?fra=prove` i et privat vindu (nytt spill), gå gjennom brevet og ta over båten. Gjør det samme fra en lenke i TikTok (lenka i bio eller en kommentar) på iPhone og Android. Admin på testutgaven → Trakt → «Første minutt og første tur» skal vise `page`, `new`, `guest`, `envelope`, `opened` og `take` med lenka «prove», og «TikTok» i kolonnen for de som kom fra TikTok.
3. **Avgjør det juridiske og godkjenn PR-en med avsnittet i personvernerklæringen** (grenen `ccr-2ec8dc79-personvern-telling`) før tellingen slippes til detstorebla.no. Spørsmålet står i meldingen fra økta 01.12.2026: tellingen leser nettleserens user agent og spillets egne nøkler på enheten uten samtykke, og om ekomloven § 3-15 krever samtykke for det, er ikke avklart.
4. **I produksjon:** migreringen kjøres rett før slippet som tar med koden (som alltid). Slippet krever merkelappen `jonas-har-sett`, fordi `ui/10f-cloud.js` er endret.
