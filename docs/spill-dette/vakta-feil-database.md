# Serverens vakt spør feil database. Det du gjør (Jonas)

Skrevet 13.12.2026 av koordinatorøkta. Hvordan det virker og hva som ble målt: «Vakta, nødbremsen og kanarien spurte testdatabasen» i `docs/systemer/publisering.md`.

**Kort:** vakta, nødbremsen og kanarien på spillets server har spurt testdatabasen i stedet for spillernes. Derfor ble den første kanarien rullet tilbake med «0 økter», og nødbremsen har ikke kunnet se et dårlig slipp. Rettingen er i oppsettet serveren installerer, så den virker først når du har kjørt det der.

## Det du gjør, i rekkefølge

1. **Slå av kanarien nå:** GitHub → Settings → Secrets and variables → Actions → Variables → `KANARI` → sett verdien til `off`. Til serveren er rettet, ruller hver kanari tilbake og tar rettingen bort igjen.
2. **Flett PR-en** med denne fila.
3. **Kjør `setup.sh` på spillserveren** (`ubuntu-8gb-hel1-1`), som root:

   ```
   curl -fsSL https://raw.githubusercontent.com/Grubleriet-AS/FishyBusiness-/ccr-5e1ba2f4-pusvyd/tools/server/setup.sh -o /root/setup.sh && bash /root/setup.sh detstorebla.no
   ```

   Se etter denne linja i utskriften: `The database the watch, the emergency brake and the canary ask: https://xcqbqzrsgycpeoyclakm.supabase.co`. Står det en annen adresse, eller stopper skriptet med «Could not read the game's own supabaseUrl», si fra til en økt og gjør ikke mer.
4. **Si «sjekk vakta» til en økt.** Den ser at serveren viser det nye avtrykket (`https://detstorebla.no/oppsett.json`), og etter neste slipp at spillernes database får kall til `brems_tall` (i dag: ingen).
5. **Slå på kanarien igjen** (`KANARI` = `on`) når punkt 4 er bekreftet.

## Mens dette venter

- Nattens slipp står fra PR-en er flettet til serveren viser det nye avtrykket (det er slik et endret serveroppsett alltid virker). Kjør derfor punkt 3 samme dag som punkt 2.
- Rettingen i PR #591 («Kjør dit») er tatt ut av spillet av kanarien. Den er ikke lagt inn igjen: kanarien hadde flere krasj i kartet enn den stabile utgaven (17 mot 6 økter), som kan være tilfeldig. Saken står åpen (#601), og Driften kan ta feilen på nytt.

## Ikke prøvd av økta (den har ikke root på serveren)

- Selve `setup.sh` på serveren med de nye linjene. Linjene som leser adressen, er kjørt i bash mot repoets fil (`python3 tools/release/oppsett.py --selftest`).
