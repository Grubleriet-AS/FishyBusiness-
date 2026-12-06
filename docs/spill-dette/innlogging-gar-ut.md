# Innloggingen går ut midt i spillet (PR #312, 02.12.2026)

1. Flett PR #312 når du har sett på den. Migreringen `20261202160000_safeupdate_where.sql` er «ok» og går ut med slippet.
2. På en ekte iPhone på test.detstorebla.no: logg inn, spill litt og la telefonen sove over natta (gjerne som app på hjemskjermen). Åpne den igjen.
   Kommer «Innloggingen har gått ut», trykker du «Logg inn». Du skal komme tilbake der du var, og Innstillinger › Konto skal si «Logget inn som …».
   Kommer den ikke, og spillet lagres som før, har fornyelsen virket. Det er også bra.
3. Etter slippet: i Supabase-loggene skal `ban_mail_check` ikke lenger feile med «UPDATE requires a WHERE clause», og feillista i /admin skal få «Innloggingen gikk ut midt i spillet (…)» med detaljene. Det er dataene som skal vise hvorfor WorkOS avviser fornyelsen.
