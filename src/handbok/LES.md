# Håndbokas sider, én fil per side

Hver side i Håndboka er en egen fil her (OV1, 14.12.2026; planen: `docs/planer/handbok-oppslagsverk.md`). To økter som skriver hver sin side, kolliderer aldri. Bygget leser filene (`tools/handbok/sider.mjs`) og legger dem ut som `dist/handbok.json`, som spillet henter første gang Håndboka åpnes. Nettsidene bygges fra de samme filene (OV4).

Fila heter `<id>.json` (små bokstaver, tall og bindestrek) og er et JSON-objekt:

```json
{"id": "spilltid", "emne": "spillet", "type": "sporsmaal",
 "tittel": ["Norsk tittel", "English title"],
 "ord": [["andre", "ord", "på norsk"], ["other", "words"]],
 "blokker": [
  ["Et avsnitt.", "A paragraph."],
  {"h": ["En overskrift", "A heading"]},
  {"li": [["Et punkt.", "An item."]]},
  {"tabell": "baater"}],
 "se": ["line-staatid"],
 "kilde": [["Fiskeridirektoratet: …", "The Directorate of Fisheries: …"]],
 "flater": ["vaer"]}
```

Reglene (bygget stopper alt annet):

- **Begge språk alltid.** Hver tittel, hvert avsnitt og hvert punkt er et par: norsk først, engelsk etterpå.
- **Aldri et tall fra spillet skrevet for hånd.** Skriv et merke, `[[nøkkel]]`, som slås opp i spillets data (`src/js/core/18-fakta.js`; nøklene står øverst i fila). `node tests/unit/run.mjs handbok` er rød når en nøkkel ikke finnes, eller når norsk og engelsk ber om ulike tall. Mangler tallet du trenger, legg til en nøkkel der, med en sjekk i `tests/unit/handbok.test.mjs`.
- **Bare tall spilleren styrer etter** (Jonas 14.12.2026): hva båten tar, hvor lenge redskapet står, satser og grenser. Aldri formlene bak fangst og fiskelykke, og aldri priser i butikken for ekte penger eller 💎.
- **Hver påstand har et opphav.** Et tall er et merke. En påstand om hvordan noe virker, er lest ut av koden. Ekte regelverk har kilden i `kilde` (Fiskeridirektoratet, Lovdata, Råfisklaget). Det som ikke lar seg bekrefte, skrives ikke.
- **`ord`** er de andre ordene en spiller kan søke på (dialekt, forkortelser, det de skriver på Discord). Søket leser dem sammen med tittelen og teksten.
- **`emne`** er ett av `kvote`, `redskap`, `baater`, `drift`, `fisk`, `mannskap`, `steder`, `okonomi`, `sikkerhet`, `spillet`. **`type`** er `fakta`, `sideomside`, `veivalg` eller `sporsmaal`.
- **`se`** peker på andre siders id, og de må finnes.
- **`flater`** (valgfritt, OV2) er stedene i spillet siden hører til: en telefonapps id (`vaer`, `kvote`, `regler`, `guide` …) eller en skuffeside (`lever`, `is`, `fiske`, `last` …), eller en flate uten overskrift (`stripa`, `kartplotter`, `dekksdagbok`, `naust`, `pub`: `FLATER` i `ui/07e-hjelpknapp.js`, OV8). Bygget leser menyene fra spillets egne lister (`menyer` i `tools/handbok/sider.mjs`: `APPS` og `DRAWER`) og stopper en meny som ikke finnes. Én meny har høyst én side, og «?» der åpner den (Magnus, `ui/07e-hjelpknapp.js`; `OPPSLAG.forFlate`).
- **Fet skrift og lenker i teksten:** `**slik**` blir fet, og `[[side-id]]` blir en lenke til den siden med sidens tittel. En lenke har aldri punktum; et tallmerke har alltid punktum (`[[tid.rate]]`). Bygget stopper en lenke til en side som ikke finnes, og en `**` som ikke lukkes.
- **Sidetypene vises ulikt:** `sporsmaal` har svaret i første avsnitt (det uthevers), `veivalg` har hver vei som en overskrift med tekst under (hver blir et kort), `sideomside` får tabellen øverst, `fakta` står som den er skrevet.
- Bare tekst: ingen `<` eller `>`, ingen kontrolltegn eller usynlige tegn, og ingen av byggets egne merker.
