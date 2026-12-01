# Advarsler og utestenging ved juks (steg 180, plan og status 01.12.2026)

## Hva Jonas ba om

01.12.2026, etter at kontoen «kvotebaronen» skrev 999 999 999 kr inn i lagringen 17 minutter etter at den var satt tilbake:

- «Burde vi innføre et ban-system som gir spilleren opp til 2 advarseler og deretter banlyser e-postadressen eller noe sånt?»
- «Sjekk opp det juridiske og start arbeidet.»

## Det juridiske (notat 01.12.2026)

Kildene er lest ordrett på Lovdata med mindre det står «sett via søk» (eur-lex, datatilsynet.no, forbrukertilsynet.no og edpb.europa.eu var stengt i nettverket den dagen). Forarbeidene (Prop. 66 LS (2021–2022)) og WP251 om art. 22 er ikke lest. Det notatet sier, er en vurdering og ikke juridisk rådgivning. Ordlyden i vilkårene og hva som skjer med betalte kjøp, bør en jurist se på.

- **Digitalytelsesloven** (lov 2022-06-17-56) gjelder, ikke forbrukerkjøpsloven (§§ 1–2), og kan ikke fravikes til skade for forbrukeren (§ 3). Leverandøren kan heve ved vesentlig kontraktsbrudd (§§ 34, 37) og for senere leveringer ved løpende levering (§ 54). To advarsler før stengning gjør det lettere å vise at bruddet er vesentlig. Men leverandøren «kan ikke heve etter at hele vederlaget er betalt» (§ 37), og etter heving skal vederlaget betales tilbake for det som ikke er levert (§ 45). **Derfor:** stengningen gjelder spillet framover (skyen, listene, markedene). Det som er kjøpt, tas aldri bort av tilbakestillingen. Ubrukt haill og det som er igjen av tidsbegrensede fordeler, refunderes ved stengning (valg U-E).
- **Angrerettloven § 22 bokstav n** handler bare om angreretten, og gir ingen rett til å stenge noen eller holde tilbake penger.
- **Avtaleloven §§ 36–37 og markedsføringsloven § 22** (urimelige vilkår; direktiv 93/13). Et vilkår om utestenging holder best når det: sier konkret hva som er brudd; trapper opp (tilbakestilling, advarsel, stengning); begrunner hvert skritt; lar spilleren klage til et menneske; og ikke beholder penger for det som ikke er levert. Det skal heller ikke stå «etter vårt skjønn».
- **GDPR.** En hash av e-postadressen som lages for å kjenne den igjen, er en personopplysning (fortalepunkt 26, art. 4 nr. 5). Den lages med hemmelig nøkkel (HMAC), ikke som en vanlig SHA-256, som kan knekkes med ordliste. Grunnlaget er berettiget interesse (art. 6 nr. 1 f, fortalepunkt 47: å forebygge bedrageri), med fast lagringstid (art. 5 nr. 1 e). Hvert av dette skal stå i personvernerklæringen: formålet, grunnlaget, interessen, lagringstiden og de automatiske avgjørelsene (art. 13). En protest mot behandlingen vurderes for seg (art. 21), og innsyn gis.
- **Art. 22 og barn.** Å stenge en konto har rettsvirkning: det skal ikke være en helautomatisk avgjørelse. Fortalepunkt 71 sier at slike tiltak ikke bør gjelde barn, og spillet har spillere fra 13 år. **Derfor:** en tilbakestilling med advarsel er automatisk (den har neppe rettsvirkning, og den rettes opp hvis merket var feil). Stengningen foreslås av serveren og settes av et menneske i /admin.
- **Hva vilkårene og personvernerklæringen må få** (fase U4, `src/legal/`, `hoy`):
  - **Vilkårene:** § 5 sier uttrykkelig at det er forbudt å endre lagringen utenfor spillet. § 10 beskriver trappen: tilbakestilling med advarsel 1, så advarsel 2, så stengning etter en menneskelig vurdering. Den sier også hva stengning betyr (skyen, listene, markedet), hva som skjer med kjøp, at advarslene foreldes etter 12 måneder, og hvordan spilleren klager.
  - **Personvernerklæringen:** en ny del «Juks og utestenging» om merkene, advarslene og sperrelista. Den sier hva som lagres (nøklet hash av e-posten og konto-id-en), formålet, grunnlaget (art. 6 nr. 1 f), lagringstiden, innsyn og innsigelse, og klagerett til Datatilsynet.
  - Vilkårene § 13 krever varsel 30 dager før en vesentlig endring.

## Trappen

| Trinn | Når | Hva skjer | Hvem |
|---|---|---|---|
| Advarsel 1 | Første bevis (`bok`-merke: brudd i saldorekka eller økt drift) | Lagringen settes tilbake (steg 176). Spillet sier: «Advarsel 1 av 2: lagringen var endret utenfor spillet og er satt tilbake. Neste gang skjer det samme; tredje gang stenges kontoen.» | Automatisk (bryteren `bok_cfg`) |
| Advarsel 2 | Et nytt bevis, et annet brudd | Som over, «Advarsel 2 av 2: neste gang stenges kontoen.» | Automatisk |
| Stengning | Tredje bevis | Lagringen settes tilbake som før, og serveren *foreslår* stengning (rad i `bans`, `status = 'forslag'`). Admin ser bevisene og stenger eller avviser. Stengt: skyen tar ikke imot lagringer, kontoen er ute av lister og markeder, og spillet viser hvorfor og hvordan man klager. E-postens hash står på sperrelista. | Admin i /admin (en bryter `ban_cfg.auto` finnes, av; valg U-C) |

- Bare merker av typen `bok` teller: de er bevis, uansett beløp. Merkene `cash`, `land` og `lop` er anslag og teller ikke.
- Et merke admin fjerner som feil («Fjern merket»), trekker advarselen tilbake.
- Det samme bruddet lest på nytt (bryteren av, eller spillet skrev det tilbake) er ikke en ny advarsel (`save_audit.sig`, som i dag).
- En advarsel teller i 12 måneder.
- Klagen går gjennom «Tilbakemelding» i spillet, som er åpen også for en stengt konto, og admin kan oppheve stengningen.

## Fasene

| Fase | Hva | Filer | Risiko |
|---|---|---|---|
| **U1** Databasen | `strikes`, `bans`, `ban_cfg`. Advarselen skrives i `audit_done`, og spillet får nummeret i raden `tilbake` (`fixes.data`). Forslaget ved tredje bevis. Vernet: utløsere (BEFORE INSERT/UPDATE) på tabellene spilleren skriver til, som avviser en stengt konto (`banned`), uten å endre `save_put4` eller andre RPC-er. `ban_state()` for spillet. Admin: liste, stenge, avvise, oppheve. Merket `ban` i `cheat_flags` holder kontoen ute av listene. | `supabase/migrations/20261201170000_utestenging.sql`, `tests/sqltest.py` | `hoy` |
| **U2** E-posten | Edge Function `save-audit` slår opp e-posten i WorkOS for en ny stengning og lagrer HMAC-en (hemmeligheten `BAN_HMAC_KEY`, satt av Jonas). En ny konto med samme hash merkes og foreslås stengt (et menneske avgjør). | `supabase/functions/save-audit/` | `hoy` |
| **U3** Spillet | Advarselen med nummeret i `tilbake` (`ui/10w-fix.js`). Skjermen for en stengt konto ved oppstart og når lagringen avvises: hvorfor, når, og klageknappen (tilbakemeldingen). Spillet lagrer da bare lokalt. Patchnotat. | `ui/10w-fix.js`, `ui/10f-cloud.js`, `ui/phone/07-patch.js` | `hoy` |
| **U4** Vilkårene | Teksten over i `vilkar.html` og `personvern.html`, norsk og engelsk, med varsel 30 dager før. | `src/legal/` | `hoy` |
| **U5** Admin | Fanen Juks: advarslene per konto, forslagene, knappene. | `src/admin/index.html` | `hoy` |

Alt er `hoy` og går som PR til Jonas. U1 kan flettes alene: med `ban_cfg` av og uten en stengning satt i /admin endrer den ingenting for noen spiller, utover at advarselen telles.

## Ferdig når (U1)

1. Et nytt `bok`-merke gir én advarsel i `strikes`. Det samme bruddet lest igjen gir ingen ny. «Fjern merket» trekker den tilbake. En advarsel eldre enn 12 måneder teller ikke.
2. Raden `tilbake` som spillet leser, har `data.strike` og `data.max` (1 eller 2 av 2).
3. Det tredje beviset gir et forslag i `bans`. Det stenger ingenting før admin (aal2) setter det, med mindre `ban_cfg.auto` er på.
4. En stengt konto får `banned` fra `save_put4` og fra markedene og listene den skriver til. Tilbakemeldinger, feilmeldinger og sletting av kontoen virker fortsatt. Kontoen er ute av topplistene. `ban_state()` sier hvorfor og når.
5. `tests/sqltest.py` har sjekkene over, sett røde uten migreringen, og migsjekk gir «ok».

## Valgene (Jonas)

- **U-A, antallet.** A (anbefalt): to advarsler, stengning ved det tredje beviset, slik Jonas foreslo. B: én advarsel.
- **U-B, hva som teller.** A (anbefalt): bare `bok`-merkene (bevis). B: også `cash`-merkene (anslag; da kan en heldig spiller bli advart).
- **U-C, hvem stenger.** A (anbefalt): serveren foreslår, Jonas eller admin stenger i /admin (art. 22, og spillere fra 13 år). B: automatisk for voksne kontoer. Bryteren finnes uansett.
- **U-D, de som alt har jukset.** A (anbefalt): advarslene telles fra den dagen vilkårene er endret (U4). Det som skjedde før, er satt tilbake og teller ikke. B: tell alt fra 30.11.2026 (kvotebaronen ville da stå ved stengning).
- **U-E, betalte kjøp ved stengning.** A (anbefalt): ubrukt haill og det som er igjen av tidsbegrensede fordeler refunderes (digitalytelsesloven §§ 37 og 45). B: kontoen beholder kjøpene og kan spille lokalt uten sky. Begge krever at en jurist ser på ordlyden.
- **U-F, lagringstiden.** A (anbefalt): hashen står på sperrelista i 24 måneder fra stengningen, og advarslene teller i 12 måneder. B: 12 og 12.

**Jonas' svar 01.12.2026** (spørsmålsverktøyet; han valgte anbefalingen på alle fire som ble spurt):

- **U-C:** «Serveren foreslår». Bryteren `ban_cfg.auto` står av.
- **U-D:** «Tell fra vilkårsendringen». `ban_cfg.from_at` står på `infinity`, så ingen advarsel telles og ingen stengning foreslås før admin setter datoen vilkårene gjelder fra (`admin_ban_cfg(null, null, '<dato>')`). Til da settes lagringene tilbake som før, uten nummer.
- **U-E:** «Refunder det ubrukte». Ubrukt haill og det som er igjen av tidsbegrensede fordeler refunderes ved stengning. Det er ekte penger og bygges i U5 med Stripe, med en jurist på ordlyden.
- **U-F:** «24 og 12 måneder» (`keep_days` 730, `strike_days` 365).
- U-A og U-B ble ikke spurt: to advarsler og bare `bok`-merkene, slik Jonas foreslo og slik det er bygd.

## Status

- 01.12.2026: U1 (databasen) og U3 (spillet) er bygd og testet på grenen `ccr-26223d0c-ban`.
  - Testene: `sqltest` har 291 OK. De fem sjekkene for steg 180 er røde uten migreringen og mot den første versjonen av den. `korrtest` har 15 OK og er rød mot grunnlaget. `run.py changed` ga 22 OK.
  - Den uavhengige kontrollen fant seks ting, og alle er rettet:
    - et nytt brudd på et åpent merke ga ingen ny advarsel;
    - en stengt konto kunne ikke slette seg selv;
    - annonser og bud kunne flytte verdier til en annen konto;
    - gjester fikk aldri skjermen;
    - den avviste lagringen ble logget som feil;
    - teksten hadde «to advarsler» skrevet fast.
  - Advarselen vises som en boks spilleren lukker selv, ikke som en toast på 2,6 sekunder. Skjermbildene er sett i 800×1280 og 1280×800.
  - Ikke gjort:
    - Patchnotat: endringen merkes bare av den som jukser, og patchnotatene skal ikke si hvorfor noe er laget slik.
    - Gemini: dialogene bruker den vanlige boksen uten ny stil.
  - Står igjen: valgene U-A–U-F (Jonas) og fasene U2, U4 og U5.
- 01.12.2026, kveld: U5 og U2 er bygd på grenen `ccr-26223d0c-ban2` (PR til arbeidsgrenen). U4 bygges på en egen gren.
  - Testene: `sqltest` har 296 OK. Sjekkene for U5 og U2 er sett røde uten hver sin migrering. Enhetstesten `epost` har 7 OK.
  - Du må gjøre fire ting:
    - flette PR-en;
    - legge inn hemmeligheten `BAN_HMAC_KEY` (lang, tilfeldig tekst) i Supabase under Edge Functions → Secrets;
    - legge ut `save-audit` og `account-delete` i produksjonen etter slippet;
    - refundere i Stripe når en konto stenges.
- 01.12.2026, kveld: U4 er bygd: agenten skrev tekstene, og økta flettet dem med rettingene etter kontrollen, på grenen `ccr-26223d0c-fiks`.
  - Ikrafttredelsen er flyttet til 15. januar 2027, så varselet står minst 30 dager selv om slippet går noen dager senere.
  - Samme gren retter en feil fra U3: `cloudtest` og `lagrefeiltest` var røde, fordi `banCheck` forstyrret oppstarten og loggingen av en avvist lagring.
  - Testene: `sqltest` har 297 OK, og de 21 testene for skyfila er grønne, også `sportest`. `admintest`, `korrtest`, `cloudtest` og `lagrefeiltest` er grønne etter de siste rettingene.
  - En jurist bør se på fire ting: refusjonen opp mot § 37, at hashen beholdes ved sletting (også for barn), om § 10 er forholdsmessig, og om en melding i spillet holder som varsel (det sendes ingen e-post).
- 01.12.2026, 23:09: sluppet til detstorebla.no (versjon 91354934c358).
  - Det første slippet stoppet: migreringen gikk i vranglås med en skriving fra spillet til `presence` og ble rullet tilbake. PR #298 gjør løkka tålig, og det andre slippet gikk.
  - Kvotebaronen er stengt (bans id 1), og e-posten hans står på sperrelista.
  - Til 15. januar 2027 telles ingen advarsler. Da setter Jonas datoen i fanen Juks.

