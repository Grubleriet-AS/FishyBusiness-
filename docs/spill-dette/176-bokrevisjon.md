# Steg 176, regnskapet i lagringene: det bare Jonas kan gjøre

1. **Flett PR-en.** Migreringen `20261130150000_bokrevisjon.sql` er «ok» (bare tillegg) og kjøres av seg selv.
2. **Legg ut Edge Function `save-audit`** i produksjon (uten JWT-sjekk, som `push-send`) før slippet. Uten den skjer ingenting: kortet i fanen Juks sier «aldri kjørt». Økta kan gjøre det med Supabase-verktøyet på ditt ord.
3. **La bryteren «Regnskapet i lagringene» stå av de første dagene.** Jobben leser da alle lagringene og merker bare. Se på merkene av typen «Regnskapet»: er de ekte (brudd i saldorekka), slå bryteren på. Er noen feil, si fra før den slås på.
4. **«kvotebaronen» settes tilbake for hånd** (ditt valg 30.11.2026: «A»). Etter slippet: fanen Korrigering, finn kontoen med den offentlige ID-en `2b09a0abd0`, kortet «Sett rederiet tilbake etter juks»: type `sjark`, kassa `118200`, lån `912889`, skriv ID-en en gang til og trykk «Sett tilbake». Spillet hans gjør det neste gang det spør (innen ti minutter når det er åpent). Fjern så merkene hans i fanen Juks («Kronene», og «Regnskapet» når det kommer): bruddene i regnskapet hans står der fortsatt, og «Fjern merket» sier at de er sett.
5. **Se på fanen Juks** på nettbrettet, stående og liggende: kortet «Regnskapet i lagringene» med bryteren og tallene.
