# OV5, resten: «Hvorfor?» ved avslagene og «Les mer» ved begrepene (steg 244)

Planen: `docs/planer/handbok-oppslagsverk.md` (målet godkjent av Jonas 14.12.2026, punkt 6: «Ett trykk fra der spørsmålet oppstår: hvert nei og hvert trekk lenker til forklaringen, og de vanskelige begrepene har et «?»»). «?» i tittellinja og skuffens overskrift er bygd av Magnus (steg 244, PR #636, ««?» i hver meny» i `docs/systemer/ui-og-telefon.md`). OV1–OV4 er bygd: les «Bygd i OV1» til «Bygd i OV4» i planen og «Appen bygd om (OV2)» til «Nettsidene (OV4)» i `docs/systemer/opning-og-veiledning.md`. Det finnes 31 sider i `src/handbok/`.

## Ferdig når

1. Hvert av de seks avslagene og trekkene i planens rad OV5 har en «Hvorfor?» som åpner riktig side i Håndboka med ett trykk: Autonav sier nei, driftsplanen avviser, kvota er full, fangst inndratt, levering avvist og bølgegrensa (Vær-varselet i gult eller rødt). Mangler en side for et av dem, er den skrevet i samme økt etter planens «Kontrollesingen (V2)» (kryssjekket av en fersk agent), eller «Hvorfor?» peker på den nærmeste siden som svarer, og meldingen sier hvilken.
2. Ordene i Ordboka (`ORDBOK`, `ui/05k-ordbok.js`: den stiplede linja under fagordene) som har en side i Håndboka, får «Les mer» i forklaringen som åpner siden: i hvert fall åpen gruppe, hjemmel, lott, sløyd og rund vekt (planens liste). En ny sjekk teller ordene i Ordboka uten side.
3. Én sjekk per lenke i en ny lett test (eller utvidet `tests/hjelpknapptest.py`): trykket åpner riktig side, og ‹ går tilbake dit spilleren var. Sett rød først (med lenka pekt på en side som ikke finnes).
4. Trykkflatene er minst 48 px og sett i begge formater (800×1280, 1280×800) og i 390×844, norsk og engelsk; ett `ask_gemini`-kall etter malen for mobil-UX.
5. Hvert trykk telles (`cloudEv('hjelp', {s, a})` som Magnus' «?», med `s` lik `hvorfor:<sted>` eller `ord:<ord>`), så OV7 kan vise hvilke forklaringer som brukes.

## Les

- `docs/planer/handbok-oppslagsverk.md`: «Målet», «Fasene» (rad OV5), «Samordnet med Magnus» og «Bygd i steg 244», «Kontrollesingen (V2)». Fila er lang: bruk `grep -n '^#'` og les kapitlene med `offset` og `limit`.
- `src/js/ui/07e-hjelpknapp.js` (`HJQ.apne`: den ene stedet som vet hvordan en side åpnes fra en meny, med ‹ tilbake), `src/js/ui/07d-oppslag.js` (`OPPSLAG.forFlate`, `side`, `hent`) og `src/js/ui/05k-ordbok.js` (`ORDBOK` og forklaringen som vises ved trykk).
- Kartlegg før bygging, med `grep`, hvor hvert av de seks vises (startpunkter, ikke fasit): Autonavs nei (`ui/10-gear-ui.js`, `ui/03f-search.js`, `ui/01-i18n.js`), driftsplanens avvisning (`ui/05d-plan2.js`, `plan2WatchWhy`), kvota full og inndratt (`ui/07-guide.js` sluttseddelen og `landWarn`, `ui/phone/04-kvote.js`), levering avvist (`ui/08-actions.js` `sell`), bølgegrensa (`ui/phone/09-vaer-post-salg-redning.js`, `riskLevel`). Skriv lista i systemdokumentet før koden endres.
- Merk: `ui/07-guide.js`, `ui/08-actions.js` og `ui/06b-book-tabs.js` er rørt av PR #368 (steg 161, venter på Jonas; se «Øktene som kjører» i køen). Sjekk om den er flettet; er den ikke det, røres bare linjene «Hvorfor?» trenger, og raden for 161 får en linje om det.

## Avgjort

- Jonas 14.12.2026 (planen, punkt 6): ett trykk fra der spørsmålet oppstår.
- Magnus 14.12.2026, med Jonas' tommel opp: Magnus eier «?» på flatene; innholdet, formatet og appen følger planen. Sjekk i køen og i sak #629 om Magnus har tatt «Hvorfor?» selv før du begynner.
- Jonas 14.12.2026: «Du kontroll-leser alt og krysssjekker.» En ny side venter ikke på Jonas, men kryssjekkes av en fersk agent.
- Bare tall spilleren styrer etter; aldri formlene bak fangst, og aldri priser for ekte penger eller 💎.
- Spilleren får aldri vite at et sted er nedfisket (`CLAUDE.md`): en «Hvorfor?» ved lite fangst forklarer redskapet, ståtida og sesongen, aldri at feltet er tomt.

## Oppgaven

1. Kartleggingen (over), skrevet i `docs/systemer/opning-og-veiledning.md` under en ny overskrift «Hvorfor? (OV5)».
2. En felles hjelper i `ui/07e-hjelpknapp.js` eller `ui/07d-oppslag.js` som lager «Hvorfor?»-knappen for en side-id (grå og telt som `hjelp_mangler` når siden ikke finnes, som Magnus' «?»), og bruken av den på de seks stedene.
3. «Les mer» i Ordbokas forklaring for ordene med side (en tabell ord → side-id, eller feltet `ord` på sidene; velg det som ikke gir to steder å holde).
4. Sidene som mangler (punkt 1 i «Ferdig når»), kryssjekket.
5. Patchnotat i en egen fil (`src/js/ui/phone/patch/<id>.json`).

## Filene

Steget eier `ui/07e-hjelpknapp.js` (i samråd med Magnus' arbeid; se køen), `ui/05k-ordbok.js`, «Hvorfor?» på de seks stedene (filene fra kartleggingen), nye sider i `src/handbok/`, testen og patchnotatet. Ikke `src/pwa/sw.js`, `tools/server/` eller `src/legal/` (`hoy`), og ikke `tools/handbok/nett.mjs` utover det en ny side krever (nettsidene bygges av seg selv).

## Testene

- `node --check` på de endrede filene, `node build.mjs` (bygget stopper på et ukjent merke også i nettsidene, `tools/handbok/nett.mjs`).
- Den nye sjekken per lenke, sett rød først. `node tests/unit/run.mjs handbok hbsok hjelpknapp`; `python3 tests/run.py changed` (gir `hbtest`, `hjelpknapptest` og `handboknett`, og testene for filene på de seks stedene: spør for hver om endringen kan få den til å feile).

## Skjermbildene og stikkprøvene

- Hver «Hvorfor?» og «Les mer» i 800×1280 og 1280×800, og i 390×844, norsk og engelsk; bildene i `docs/okter/<dato>-244/`.
- Stikkprøve langs kysten for bølgegrensa og Autonavs nei (sør, midt, nord: `/stikkprove`), siden de vises der båten er.
- Ett `ask_gemini`-kall etter malen for mobil-UX.
- Jonas har ikke iPhone: si «ikke prøvd på iPhone».
- Spør Jonas med spørsmålsverktøyet før push til arbeidsgrenen, siden nattens slipp tar det videre til spillerne.

+ halen (`docs/planer/start/README.md`).
