# Steg 176, regnskapet i lagringene: det bare Jonas kan gjøre

1. **Flett PR-en.** Migreringen `20261130150000_bokrevisjon.sql` er «ok» (bare tillegg) og kjøres av seg selv.
2. **Legg ut Edge Function `save-audit`** i produksjon (uten JWT-sjekk, som `push-send`) før slippet. Uten den skjer ingenting: kortet i fanen Juks sier «aldri kjørt». Økta kan gjøre det med Supabase-verktøyet på ditt ord.
3. **La bryteren «Regnskapet i lagringene» stå av de første dagene.** Jobben leser da alle lagringene og merker bare. Se på merkene av typen «Regnskapet»: er de ekte (brudd i saldorekka), slå bryteren på. Er noen feil, si fra før den slås på.
4. **«kvotebaronen» kan ikke settes tilbake herfra.** Han får merket «Regnskapet» med «ingen bevart lagring fra før bruddet». Hva som skjer med kontoen, er et eget valg (nullstilling for hånd er ikke bygd).
5. **Se på fanen Juks** på nettbrettet, stående og liggende: kortet «Regnskapet i lagringene» med bryteren og tallene.
