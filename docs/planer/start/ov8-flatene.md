# OV8: «?» på flatene uten overskrift: stripa, kartplotteren, dekksdagboka og rommene i 3D (steg 249)

Planen: `docs/planer/handbok-oppslagsverk.md` (målet godkjent av Jonas 14.12.2026), «Samordnet med Magnus»: punktet «Flatene uten overskrift (stripa, kartplotteren, dekksdagboka, rommene i 3D) har trange tommelsoner og tas til slutt, med egne bilder: steg 249 (OV8)». Det er H4 i Magnus' plan fra PR #630, som ble lukket 14.12.2026 og tatt inn i planen. OV1–OV7 er bygd. Håndboka har 67 sider. Målingen i admin (OV7, PR #709) viser trykkene på «?» og de grå «?» per flate, så de nye flatene telles der uten mer arbeid.

## Ferdig når

1. Stripa, kartplotteren og dekksdagboka har hver en «?» som åpner sin side i Håndboka. Den er grå med «ingen side ennå» der siden mangler, som i menyene (`HJQ` i `ui/07e-hjelpknapp.js`), og trykket telles som `hjelp {s, a}` eller `hjelp_mangler {s}` med flatens eget navn. Rommene i 3D får det samme, eller økta viser med bilder at en knapp der ikke får plass uten å dekke noe, og sier det i meldingen og i planen.
2. Bygget kjenner de nye flatene (`menyer` i `tools/handbok/sider.mjs`) og stopper en side som peker på en flate som ikke finnes. Hver flate som får knappen, har en side som nevner den i `flater`: en ny side når ingen side svarer, skrevet etter `src/handbok/LES.md`, på begge språk, med tallene som merker.
3. Knappen dekker ingenting og er minst 44 px å trykke på i 800×1280, 1280×800 og 390×844 (en telefon). Bildene av tommelsonen per flate i alle tre formatene ligger i `docs/okter/<dato>-249/`.
4. En test (ny `tests/flatehjelp.py` i `LITE`, eller utvidet `tests/hjelpknapptest.py`) trykker på hver ny «?» og ser riktig side åpnet. Den er sett rød før knappene finnes og grønn etter, og `hvorfortest`, `hjelpknapptest` og `hbtest` er grønne.
5. Patchnotatet ligger som egen fil i `src/js/ui/phone/patch/`, på norsk og engelsk. Ett `ask_gemini`-kall etter malen for mobil-UX om bildene. Systemdokumentet («?» i hver meny» i `docs/systemer/ui-og-telefon.md`) og planen («Bygd i OV8») er ajour.

## Les

- `docs/planer/handbok-oppslagsverk.md`: «Samordnet med Magnus» og «Bygd i steg 244». Fila er lang: bruk `grep -n '^#'` og les med `offset` og `limit`.
- `docs/systemer/ui-og-telefon.md`: ««?» i hver meny» (linje rundt 315), «UI 2, U2-1: stripa og de faste sonene» og «5.18 Dekksdagboka».
- `src/js/ui/07e-hjelpknapp.js`: `HJQ.har`, `knapp`, `trykk`, `flate`, `UTEN` og `mangler`. Knappen finnes i dag bare der det er en overskrift: telefonens tittellinje (`shell` i `ui/phone/06-render.js`) og skuffens (`#drawerTitle`, `ui/10c-dock.js`).
- `tools/handbok/sider.mjs`: `menyer`, som leser `APPS` og `DRAWER`.
- `src/handbok/LES.md`: sideformatet og feltet `flater`.
- Flatene. Kartlegg dem først, med fil og funksjon:
  - stripa: `renderHud` i `ui/04-panels-instruments.js` og stripa i U2-1;
  - kartplotteren: `openPlotter` i `ui/08-actions.js` og kartet i `ui/07-guide.js`;
  - dekksdagboka: `ui/06-logbook.js`;
  - rommene i 3D: naustet, rorbua og butikkene der spilleren går inne. Finn hvor de tegnes og hva som står over 3D-bildet der.

## Avgjort

- **Magnus 14.12.2026** (Discord, Jonas ga tommel opp): «Så må vi bare sørge for at hver meny osv har en entry i håndboka». Han tar veien inn fra hver flate.
- **Magnus 14.12.2026:** «?» står på alle flatene, grå der siden mangler, og de grå trykkene telles for seg (`hjelp_mangler`).
- **Planen:** trykkflata prøves også i 390×844, ikke bare i de to nettbrettformatene. Flatene uten overskrift har trange tommelsoner og får egne bilder.
- **OV7 (steg 246, 15.12.2026):** admin viser `hjelp {s}` som «?» i menyen med flatens navn, og de grå per flate. Et nytt navn trenger ingen endring der.

## Oppgaven

1. **Kartlegg** flatene: hvor hver tegnes, hva som står der fra før i hvert format, og om det er plass til en «?». Ta bildene før endringen.
2. **Knappen:** bruk `HJQ` (en ny funksjon i den, ikke en kopi), med flatens navn i `data-hjs`. Kast ikke en ny side når `flate` ikke kjenner navnet.
3. **Sidene:** finn sidene som alt svarer for flatene, og legg flaten i `flater` (én side per flate). Skriv en ny side bare der ingen svarer, og kryssjekk påstandene mot koden.
4. **Bygget:** de nye flatene i `menyer` (`tools/handbok/sider.mjs`), så en feil i `flater` stopper bygget.
5. **Testen**, bildene i tre formater, patchnotatet og ett Gemini-kall.

## Filene

Steget eier:
- `src/js/ui/07e-hjelpknapp.js` og `tools/handbok/sider.mjs`;
- stedene som tegner de fire flatene, slik kartleggingen finner dem;
- sidene i `src/handbok/` som får `flater`, og nye sider;
- `src/styles.css` for knappen, testen og patchnotatet.

Sjekk «Øktene som kjører» før du rører en fil i `src/js/ui/`. Ikke `src/admin/` og ikke `supabase/` (det er `hoy`, og OV7 har dem). Ikke `src/legal/`.

## Testene

- `node --check` for hver JS-fil, og `node build.mjs`. Sett bygget stoppe en side med en flate som ikke finnes, rødt først.
- Den nye sjekken (`KYST_LITE=1 python3 tests/run.py smoke <navn>`), sett rød først.
- `hjelpknapptest`, `hvorfortest` og `hbtest`. `node tests/unit/run.mjs` når `src/js/core/` er rørt, og `handbok.test.mjs` og `hvorfor.test.mjs` når sidene endres.
- Et langt løp av `tut.py` bare hvis knappen flyttes inn der første tur peker: kjør da `KYST_TUT_ONE=liggende`.

## Skjermbildene og stikkprøvene

- Hver flate før og etter i 800×1280, 1280×800 og 390×844, i `docs/okter/<dato>-249/`. Det blir to bilder per flate og format.
- Ingen stikkprøve langs kysten, med mindre en ny side sier noe om steder.
- Ett `ask_gemini`-kall etter malen for mobil-UX om alle bildene.
- Ikke prøvd på iPhone: Jonas har ikke iPhone, så svaret derfra hentes fra feillista fra spillerne.

+ halen (`docs/planer/start/README.md`).
