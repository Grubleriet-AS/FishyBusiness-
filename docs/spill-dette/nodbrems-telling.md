# Nødbremsen teller en telefon i omstartssløyfe som én. Det du gjør (Jonas)

Skrevet 21.12.2026 av Jonas' økt (grenen `claude/nodbrems-telling`, PR #905). Hvordan tellingen virker, og tallene fra de to trekkene: toppen av `supabase/migrations/20261221120000_brems_tall3.sql`.

**Kort:** natt til 21.12 trakk nødbremsen (vakta som ruller et slipp tilbake når det krasjer mer enn før) et slipp for «11 av 21 økter med alvorlig feil». Alle elleve krasjene kom på fire minutter fra én telefon som startet spillet på nytt om og om igjen. Rettingen teller slike som én. Den har to deler: en ny tellefunksjon i databasen, som kommer inn av seg selv, og nødbremsens skript på serveren, som først bruker den når du har kjørt oppsettet der.

## Det du gjør, i rekkefølge

1. **Flett PR #905.** Tellefunksjonen legges da inn på testdatabasen av seg selv, og i spillernes database ved neste slipp. Slippet venter ikke på punkt 2.
2. **Kjør `setup.sh` på spillserveren** (`ubuntu-8gb-hel1-1`), som root, når det passer (før eller etter slippet):

   ```
   curl -fsSL https://raw.githubusercontent.com/Grubleriet-AS/FishyBusiness-/ccr-5e1ba2f4-pusvyd/tools/server/setup.sh -o /root/setup.sh && bash /root/setup.sh detstorebla.no
   ```

3. **Si «sjekk nødbremsen» til en økt.** Den ser at serveren viser det nye avtrykket (`https://detstorebla.no/oppsett.json`, skal være `23d4a91e611059f7cbc7eec27ba7c545` eller nyere).

## Mens dette venter

- Til punkt 2 er gjort, teller nødbremsen som før. En telefon i omstartssløyfe rett etter et slipp kan altså trekke det slippet igjen.
- Er punkt 2 gjort før slippet, spør skriptet den gamle tellingen til den nye funksjonen er i spillernes database. Ingenting stopper.
