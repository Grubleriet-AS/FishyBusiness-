# OV6: Innholdet, del 2: driftsplanen, hvor fisken er, mannskap og hvile, havnene, økonomien, sikkerhet (steg 245)

Planen: `docs/planer/handbok-oppslagsverk.md` (målet godkjent av Jonas 14.12.2026). OV1–OV5 er bygd: les «Bygd i OV3», «Bygd i OV4» og «Bygd i OV5» i planen, og «Innholdet, del 1 (OV3)», «Nettsidene (OV4)» og «Hvorfor? (OV5)» i `docs/systemer/opning-og-veiledning.md` først. Det finnes 34 sider i `src/handbok/`, blant dem tre fra OV5 som denne fasen bygger videre på: `driftsplanen-stopper` (hvorfor planen ikke starter eller stopper), `lott` (lotten) og `autonav-nei`. Nye sider lenker til dem med `[[side-id]]` i stedet for å si det samme på nytt.

## Ferdig når

1. Discord-spørsmålene 31–45 i planens «Spørsmålene fra Discord» (driftsplanen, hvor er fisken, mannskap og hvile) har hver en side som svarer på det, og søkeprøven i `tests/unit/hbsok.test.mjs` har dem alle med riktig side **først** (sett rød før sidene kom). `node tests/unit/run.mjs handbok hbsok hjelpknapp hvorfor` grønn.
2. Emnene som står igjen i planens rad OV6 har sider: driftsplanen (en side med `flater: ["drift"]`, så den grå «?» i skuffen «Driftsplan» blir aktiv), havnene med hva de har (en tabell fra spillets data, `{"tabell": …}` i `core/18-fakta.js`, stikkprøvd sør, midt og nord), økonomien (sluttseddelen og trekkene; skatt bare om spillet har det) og sikkerhet (MOB, Redning). Leksikonoppføringene (`lex:true` i `HB`, `ui/07c-handbook.js`, kapittel 8; 20 linjer med `lex:true` 14.12.2026, planen sa 13: tell dem først) er flyttet inn som sider eller dekket av en side, og fjernet fra `HB` uten at noe peker på dem.
3. Hver påstand har et opphav (planens «Kontrollesingen (V2)»): et spilltall er et merke (ny nøkkel i `core/18-fakta.js` med en sjekk i `tests/unit/handbok.test.mjs`, sett rød først), en påstand om hvordan noe virker er lest i koden, ekte regelverk har kilden i `kilde`. En fersk agent har kryssjekket hver ny side setning for setning på begge språk og mot navnene spillet viser på knapper og faner; det som ikke kunne bekreftes, er strøket. Meldingen til Jonas sier hvor mange påstander som ble sjekket, rettet og strøket.
4. Ordboka: ordene uten side som en ny side forklarer (teine, haler, ekkolodd, fangstfelt, leia, bløgg, kvotefaktor, strukturkvote, høvedsmann blant de 12 i «Hvorfor? (OV5)»), har sidens id i radens femte felt i `ORDBOK` (`ui/05k-ordbok.js`), så «Les mer» kommer. Tellingen i `tests/unit/hvorfor.test.mjs` går ned, og testen sier hvor mange som står igjen.
5. Sidene er sett i appen og på nettsidene i begge formater (800×1280, 1280×800), norsk og engelsk (`tests/hbtest.py` og `tests/handboknett.py` grønne), og de nye `sporsmaal`- og `veivalg`-sidene står i `VANLIGE` (`ui/07d-oppslag.js`) i den rekkefølgen en spiller møter spørsmålene.

## Les

- `docs/planer/handbok-oppslagsverk.md`: «Kontrollesingen (V2)», «Tall som skifter med året», «Avgjort av økta 14.12.2026» (punkt 2: tall som følger året står med årstallet på nettsidene), «Bygd i OV3» og «Bygd i OV5» (kryssjekkenes funn: feil navn på knapper og faner, påstander som bare gjelder noen ganger, og ting koden ikke gjør, som en rytme driftsplanen aldri velger). Spørsmålene 31–45 nederst. Fila er lang: `grep -n '^#'` og les med `offset` og `limit`.
- `src/handbok/LES.md`: sideformatet (`flater`, `**fet**`, `[[side-id]]` uten punktum, tallmerke alltid med punktum, `veivalg`).
- `src/js/core/18-fakta.js`: nøklene og tabellene (`HBF_TAB`) som finnes, øverst i fila.
- Systemdokumentene for det sidene handler om: driftsplanen (`docs/systemer/driftsplan.md`; `core/06g-plan2.js`, `06h-plan2-engine.js`, `06k-plan3.js`, `ui/05d-plan2.js`), mannskapet (`core/04-crew.js`, `14-crewlife.js`), havnene og mottakene (`havner-og-mottak.md`, `docs/handelssteder.md`), fisken (`fiskerimodellen.md`, Fiskeguiden i `ui/06f-fishguide.js`), økonomien (`priser-og-salg.md`, sluttseddelen `portSlip` i `ui/07-guide.js`), sikkerhet (`ui/10s-mob.js`, Redning-appen).
- Ved spørsmålene om hvor fisken er: **spilleren får aldri vite at et sted er nedfisket** (`CLAUDE.md`). En side forklarer arter, dyp, sesong og redskap, og at ekkoloddet og varmekartet viser fisken; aldri at et felt er tomt.

## Avgjort

- Jonas 14.12.2026: «Du kontroll-leser alt og krysssjekker.» Ingen side venter på Jonas.
- Jonas 14.12.2026 (V3 A): engelsk skrives i samme økt som norsk.
- Jonas 14.12.2026: bare tall spilleren styrer etter; aldri formlene bak fangst og fiskelykke, og aldri priser for ekte penger eller 💎.
- OV3: regelverkets egne grenser og datoer kan stå som tekst når kilden står i `kilde`; spillets egne tall er alltid merker.
- OV5 (14.12.2026): kilden for oppgjørsavtalene skrives uten organisasjonsnavn («Fiskerioverenskomsten og oppgjørsavtalene for kystflåten»), etter regelen om ekte navn i `CLAUDE.md`.
- OV5: en side som hører til en meny, får `flater` (én side per meny; bygget stopper en meny med to sider). `driftsplanen-stopper` har ingen `flater`, så driftsplanens side kan ta `drift`.

## Oppgaven

1. **Kartlegg** spørsmålene 31–45 mot sidene som finnes (32 og 35 er delvis svart av `driftsplanen-stopper`, 44 av `lott`, 29 og 35 av `vaeret-og-bolgene`). Les koden for hvert spørsmål før teksten skrives (hvor lenge mannskapet lar garna stå på planen, hvorfor planen lager en lang rute, hvordan mannskap flyttes mellom båter, maten om bord, energien under seiling).
2. **Driftsplanens side** med `flater: ["drift"]`: hva planen gjør selv (sted og redskap velges, resten finner den), rytmene den faktisk velger (dagdrift og døgndrift; `plan3Rhythm`), været den går i, og lenke til `driftsplanen-stopper`.
3. **Havnene med hva de har:** en tabell fra spillets egne lister (mottak, is, agn, butikk, verft) med ny nøkkel i `HBF_TAB`, stikkprøvd mot spillet sør, midt og nord.
4. **Leksikonet:** flytt oppføringene i kapittel 8 inn (ny side eller en eksisterende som dekker det), og fjern dem fra `HB` når ingenting peker på dem (`grep` etter id-ene, også i `ICMORE` i `ui/05a-itemcard.js`).
5. **Ordboka:** radens femte felt for ordene de nye sidene forklarer.
6. **Kryssjekken:** én fersk agent får sidene og koden (ikke øktas oppsummering).

## Filene

Steget eier nye filer i `src/handbok/`, nye nøkler og tabeller i `src/js/core/18-fakta.js`, `VANLIGE` i `src/js/ui/07d-oppslag.js`, radenes femte felt i `ORDBOK` (`ui/05k-ordbok.js`), `HB`s kapittel 8 i `ui/07c-handbook.js`, `tests/unit/hbsok.test.mjs`, `tests/unit/handbok.test.mjs`, `tests/unit/hvorfor.test.mjs` og `tests/hbtest.py` om sjekkene der må følge sidene. Ikke `ui/07e-hjelpknapp.js` utover tabellen `HVORFOR` (en «Hvorfor?» som får en bedre side, byttes der), ikke `src/pwa/sw.js`, `tools/server/` eller `src/legal/` (`hoy`), og ikke `tools/handbok/nett.mjs` (nettsidene bygges av seg selv).

## Testene

- `node --check` på de endrede JS-filene, `node build.mjs` (bygget stopper et ukjent merke, en lenke til en side som ikke finnes, og en «Les mer» eller «Hvorfor?» som peker på en side som ikke finnes).
- `node tests/unit/run.mjs handbok hbsok hjelpknapp hvorfor` under arbeidet; hele `node tests/unit/run.mjs` før levering, siden `core/` endres.
- Velg Playwright-testene etter hva endringen kan felle: `hbtest`, `handboknett`, `hjelpknapptest`, `hvorfortest` (med `pip install playwright==1.63.0` først i en ny maskin). `python3 tests/run.py changed` lister flere, men starter dem alle; kjør dem du har grunn til.
- Sjekk nye filer for usynlige tegn før bygget (skriveverktøyet kan gjøre `\uXXXX` om til selve tegnet).

## Skjermbildene og stikkprøvene

- Hver ny side i appen i 800×1280 og 1280×800, norsk og engelsk; bildene i `docs/okter/<dato>-245/`.
- Stikkprøve langs kysten (sør, midt, nord: `/stikkprove`) for havnetabellen og for hver side som sier noe som avhenger av stedet (hvor fisken er). Bygget i en ny maskin har bare Senja: hele kysten krever `python3 tools/map/release.py` og `python3 tools/map/game.py` først.
- Patchnotat i en egen fil (`src/js/ui/phone/patch/<id>.json`) når sidene merkes i spillet.
- Ett `ask_gemini`-kall bare om noe i appen endres (ikke for rene sider).
- Jonas har ikke iPhone: si «ikke prøvd på iPhone».
- Spør Jonas med spørsmålsverktøyet før push til arbeidsgrenen, siden nattens slipp tar det videre til spillerne.

+ halen (`docs/planer/start/README.md`).
