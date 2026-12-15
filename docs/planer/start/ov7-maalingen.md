# OV7: Målingen i admin: hva spillerne leser og ikke finner i Håndboka (steg 246)

Planen: `docs/planer/handbok-oppslagsverk.md` (målet godkjent av Jonas 14.12.2026), raden OV7 i «Fasene». OV1–OV6 er bygd: les «Bygd i OV5» og «Bygd i OV6» i planen, og «Oppslagssidene (OV1 …», «Appen bygd om (OV2 …» (avsnittet **Tellingen**), «Hvorfor? (OV5)» og «Innholdet, del 2 (OV6)» i `docs/systemer/opning-og-veiledning.md` først. Håndboka har 67 sider.

## Ferdig når

1. Trakt-fanen i admin (`src/admin/visning/trakt.js`) har et kort «Håndboka» som viser, for de siste ukene: de mest leste sidene (`hbs {id}`, med sidens tittel), søkene uten treff (`hbq {q, n}`, de vanligste først), andelen «Ja» på «Fant du svaret?» per side (`hbsvar {id, ja}`), og hvilke «?», «Hvorfor?», «Les mer» og «Mer» som brukes (`hjelp {s, a}`) og hvilke grå «?» spillerne trykker på (`hjelp_mangler {s}`). Ordet i `ord:<stamme>` vises som ordet (`ordNavn`, `ui/05k-ordbok.js`).
2. Tallene kommer fra en ny funksjon `admin_oppslag` i en ny migrering i `supabase/migrations/` som bare legger til (ny funksjon, ingen endret tabell, `tools/ci/migsjekk.py` sier «ok»), bare summer, bare fra spillere som deler bruksstatistikk (som `admin_hb` i `20261010120000_hb.sql`), og bare for `adminOk()`.
3. Demovisningen (`DEMO`) viser kortet med oppdiktede tall, og en test (ny eller utvidet `tests/admintest.py`) er rød før kortet finnes og grønn etter, i begge formater.
4. Ingenting fra databasen havner i en side eller en melding spillerne ser, og søketeksten vises bare i admin (den kan inneholde det en spiller har skrevet: vis den escaped, kuttet ved 60 tegn som `hbq` alt gjør).
5. Endringen er en ferdig testet PR med merkelappen `venter-pa-jonas` (`src/admin/` og `supabase/` er `hoy` i `tools/ci/risiko.py`): Jonas kjører migreringen på testprosjektet og fletter.

## Les

- `docs/planer/handbok-oppslagsverk.md`: raden OV7, «Samordnet med Magnus» (trykkene telles som `cloudEv('hjelp', {s: flate, a: side})`) og «Bygd i OV6» (de nye tellingene: `hjelp {s:'mer', a}` fra «Mer» på varekortene).
- `src/js/ui/07d-oppslag.js` (`hbq`, `hbsvar`), `src/js/ui/07c-handbook.js` (`hbs`), `src/js/ui/07e-hjelpknapp.js` (`hjelp`, `hjelp_mangler`), `src/js/ui/phone/14-act.js` (`hbdel`, `hjelp {s:'mer'}`), `src/js/ui/11-boot.js` (`hblink`): hva hver hendelse har i `d`.
- `supabase/migrations/20261010120000_hb.sql` (`admin_hb`, tabellen `events`) og `src/admin/visning/trakt.js` (`rpc`, `DEMO`, `card`).
- `CLAUDE.md`, «Live-drift» og «Publisering» (migreringene: bare tillegg, «expand-and-contract»).

## Avgjort

- Jonas 14.12.2026 (planen, OV7): målingen vises i trakt-fanen; ingen side venter på Jonas, men `hoy` krever hans klikk.
- Magnus 14.12.2026: de grå «?» telles for seg, så admin viser hvilke menyer spillerne vil ha forklart før sidene finnes.
- OV5: ordet i trakten er det norske mønsterets stamme (`ord:sløy`); OV7 slår det opp i `ORDBOK` for å vise ordet.

## Oppgaven

1. **Kartlegg** hendelsene og feltene deres i koden (listen over), og hva `events` lagrer (kolonnene, samtykket).
2. **Migreringen** `admin_oppslag(weeks int default 8)`: summer per side, per søketekst (de 30 vanligste), per «?»-flate og per lenke, med `security definer` og sjekken på admin som `admin_hb` har.
3. **Kortet** i `trakt.js`: tabeller som dras sidelengs på smal skjerm, titlene fra Håndboka (`handbok.json` hentes som spillet gjør, eller id-en når den ikke finnes).
4. **Testen:** demovisningen i begge formater, sett rød før.
5. **PR** til Jonas med `venter-pa-jonas`, migreringen nevnt øverst i beskrivelsen.

## Filene

Steget eier `src/admin/visning/trakt.js`, en ny migrering i `supabase/migrations/` og `tests/admintest.py` om sjekken må følge kortet. Ikke `src/js/` (spillet sender alt hendelsene), ikke `src/handbok/`, ikke `src/legal/`.

## Testene

- `node --check src/admin/visning/trakt.js`, `node build.mjs`, `python3 tools/ci/migsjekk.py` på den nye fila.
- `python3 tests/run.py smoke admintest` (sett rød før kortet).
- Migreringen prøves ikke mot produksjonen; Jonas kjører den på testprosjektet.

## Skjermbildene og stikkprøvene

- Kortet i demovisningen i 800×1280 og 1280×800, i `docs/okter/<dato>-246/`.
- Ingen stikkprøve langs kysten (ingenting her avhenger av stedet).
- Ingen patchnotat (spillerne ser ikke admin).
- Ett `ask_gemini`-kall etter malen for mobil-UX om kortet (admin brukes på telefon).

+ halen (`docs/planer/start/README.md`).
