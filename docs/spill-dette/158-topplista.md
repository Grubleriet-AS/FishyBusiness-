# Steg 158: topplista tåler en redigert lagring (det bare Jonas kan gjøre)

Gjort i produksjon 29.11.2026, etter ditt «Fjern og slå på»: de 13 gamle merkene er fjernet, og bryteren «Ute av topplistene» er på.

1. **Flett PR-en fra `ccr-a5594d95-86ut9u`.** `supabase/` er `hoy`, så ingenting av koden er rullet ut. Migreringen `20261129220000_cheat_top.sql` er «ok» i `migsjekk` (bare tillegg og funksjonskropper) og kjøres av seg selv: på testprosjektet når den når arbeidsgrenen, i produksjon i slippet. Slippet trenger `jonas-har-sett`.
2. **Etter slippet: se at varselet kommer.** Spillets adminkonto må ha varsler slått på (den samme som får «Feil i spillet»). Første kjøring setter bare pekeren; neste nye merke gir en push med tittelen «Nytt juksemerke» innen ti minutter.
3. **Se på fanen Juks en gang om dagen den første uka.** Et merke holder nå kontoen ute av listene. Er et merke feil, trykk «Fjern merket»; kommer det flere feil, slå av bryteren øverst i fanen og si fra i en økt.
4. **Vit om havbåtene:** en rad over 60 tonn av én art teller nå kronene for 60 tonn, som kiloene alltid har gjort. Ingen har en slik båt ennå; vil du at havbåtene skal telle hele lasten, er det taket per rad (`land_cap`) som må endres, for både kilo og kroner.
5. **Svaret til spilleren på Discord** står i økta 29.11.2026. Grensene i sjekken og hvordan nummer 2 har fått kiloene sine, er holdt utenfor med vilje.
