# OV2: Håndboka som oppslagsverk, appen (steg 241)

Planen: `docs/planer/handbok-oppslagsverk.md` (målet er godkjent av Jonas 14.12.2026, valgene V1–V3 er besvart). OV1 (steg 240) er bygd: les «Bygd i OV1» nederst i planen først.

## Ferdig når

1. Håndboka åpner på en forside med «Vanlige spørsmål» øverst og emnene under, i begge formater (800×1280 og 1280×800), og hver rad er minst 48 px høy.
2. Søket finner riktig side blant de tre øverste treffene for hvert Discord-spørsmål som har en side (lista nederst i planen), også når spørsmålet bruker andre ord enn tittelen. Prøven er skrevet inn i `tests/hbtest.py` eller en egen test, og er sett rød mot søket fra OV1 (som bare ser etter hele søketeksten).
3. Søket viser også treff i Fiskeguiden, Regler › Lær mer og varekortene, og et trykk åpner dem der de er.
4. Dryppene står som avdelingen «Tips underveis» og oppfører seg som før: `tests/hbtest.py` punkt 1–6 er grønne uten at sjekkene er svekket, og `S.hb` er uendret.
5. Appen sender `cloudEv` for sidevisning (`hbs`, finnes fra OV1), søk uten treff og «Fant du svaret?» (ja/nei), og meldingen til Jonas sier at visningen i admin kommer i OV7.

## Les

- `docs/planer/handbok-oppslagsverk.md`: målet, «Slik bygges det», «Bygd i OV1».
- `src/handbok/LES.md`: sideformatet.
- `docs/systemer/opning-og-veiledning.md`: «Håndboka og dryppene» og «Oppslagssidene (OV1)».
- `docs/systemer/ui-og-telefon.md`: «Tilbake og hjem i telefonen» (`data-up`), lesesidenes spaltebredde (linje 233), «Én aksent».
- Koden: `src/js/ui/07d-oppslag.js` (`OPPSLAG`: `hent`, `finn`, `html`, `liste`), `HBUI` i `src/js/ui/07c-handbook.js`, `src/js/core/18-fakta.js`, `src/js/ui/06f-fishguide.js` (hva Fiskeguiden har å søke i), `laerHtml` i telefonens regelapp, `ITEM_HB` i `src/js/ui/05a-itemcard.js`.

## Oppgaven

1. **Før-bilde** av dagens app i begge formater (til Gemini etterpå).
2. **Forsida:** «Vanlige spørsmål» (sidene av typen `sporsmaal` og `veivalg`, i en fast rekkefølge satt i koden til OV7 gir tall), så emnene med antall sider. Et emne åpner lista si.
3. **Søket:** del søketeksten i ord, se bort fra småord, treff på tittel teller mest, så `ord`, så teksten; bøyninger tas med ved å sammenligne ordstammer (begynnelsen av ordet). Ingen treff: si det, og vis «Send spørsmålet» som åpner Tilbakemelding med teksten fylt inn.
4. **De andre kildene:** Fiskeguidens arter og redskap, Lær mer-sidene og varekortene som søketreff med merkelapp for hvor de bor.
5. **Sidetypene:** `fakta`, `sideomside` (tabellen først), `veivalg` (hver vei som eget kort), `sporsmaal` (svaret i første avsnitt, uthevet).
6. **«Tips underveis»:** dagens kapitler og kort, uendret, som egen avdeling under emnene.
7. **Tellingen:** `cloudEv('hbq', {q, n})` for søk uten treff (teksten kuttes til 60 tegn, aldri noe om spilleren), `cloudEv('hbsvar', {id, ja})`.
8. **Etter-bilde** og ett `ask_gemini`-kall etter malen for mobil-UX (last `/gemini` først).

## Avtalt med Magnus 14.12.2026 (les «Samordnet med Magnus» i planen)

- **Sideformatet får feltet `flater`** i denne fasen: en liste med flatene siden hører til (telefonappens id, eller skuffesidens), sjekket av `tools/handbok/sider.mjs` mot en fast liste. `OPPSLAG` får `forFlate(id)`, som gir siden for en flate eller `null`. Magnus bygger «?» i tittellinja og skuffen oppå det (steg 244); ikke bygg «?» her.
- **Fet skrift og lenker til andre sider i teksten** (fra Magnus' plan): `**fet**` og `[[side-id]]` i et avsnitt, gjort om til trygg HTML ved visning, og bygget stopper på en lenke til en side som ikke finnes. Pass på at `[[side-id]]` og tallmerkene `[[nøkkel]]` ikke kan forveksles: en side-id har bindestrek og aldri punktum, en nøkkel har punktum; enhetstesten skal holde skillet.

## Regler som gjelder

- Én aksent (magenta) for merker; ingen nye farger.
- UI ses i begge formater før det meldes ferdig.
- Patchnotat som egen fil. Ikke noe om hvorfor det er laget slik.
- Jonas har ikke iPhone: si «ikke prøvd på iPhone», og les feillista fra spillerne der (`python3 tools/feedback/agent.py tech`).
