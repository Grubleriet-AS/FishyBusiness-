# Arkitektur: én fil, tilstand, tid og konvensjoner

> Flyttet ordrett fra `docs/OVERLEVERING.md` 26.10.2026 (`docs/utviklingsplan.md`, fase A). Tallene i overskriftene er de gamle kapittelnumrene; `docs/systemer/gamle-numre.md` viser hvor hvert nummer havnet. Nytt skrives inn her, under det systemet det gjelder.

## 4. Teknisk arkitektur

## 4.1 Én fil, flere lag

1. **Kjerne:** simulering, tilstand `S`, arter, priser, kvoter og regler.
2. **UI:** HUD, knappelinja `#dock` med skuffen `#drawer` (`ui/10c-dock.js`), panel, telefonen `PHONE` med apper, overlays (`PUBW`, `ROD`), rute-editoren (`ui/03b-route.js`) og veiledningen «Første tur» (`ui/07b-first-trip.js`). Autoruta ligger i kjernen (`core/11-route.js`).
3. **3D:** `G3`, en egen WebGL-renderer for sjø, terreng, båter og effekter. Kartplotteren er Canvas2D og SVG.
4. **Data:**
   - Rasterkartene (land, dybde, avstand til land, eksponering, høyde og skog) ligger i kartpakker i `dist/map/`, som spillet henter (4.6).
   - Resten er base64-blobber: Senja-veiene og -kysten i strenger i `core/01-world.js`, og båtmodellene, bildene og Senja-byggene i `<script type="application/octet-stream">`-elementer, som bygget fra 29.10.2026 legger ved siden av siden som `data/<id>-<hash>.bin` og `bootData` (`ui/11-boot.js`) henter inn igjen ved oppstart (se `publisering.md`).

**Filene (E1, 26.10.2026):** `view3d.js` (6 035 linjer) er delt i `src/js/view3d/00-head.js` til `25-controls.js`, og telefonen `05-phone.js` (2 120 linjer) i `src/js/ui/phone/00-shell.js` til `14-act.js`, én fil per seksjon eller app. Delene er rent flytt etter kommentaroverskriftene, og malen setter dem sammen i samme `<script>` i nummerrekkefølge, så bygget ble byte-identisk (`cmp` på `dist/index.html` for hver commit). Hver del er et stykke av én funksjon (`const G3 = (() => { … })()` og `const PHONE = (() => { … })()`), så en del kan ikke kjøres eller `node --check`-es alene: syntaksen sjekkes med `node build.mjs` og `node --check dist/index.html`-lignende kjøring av testene. Der dokumentene sier «`view3d.js`» eller «`05-phone.js`», menes nå mappene; `docs/systemer/kodekart.md` viser hvilken del en funksjon ligger i. `COVER` i `tests/run.py` har hver del med testene som dekker innholdet.

## 4.2 Tilstand og tid

- `S` er hele spilltilstanden. Lagres i `localStorage` under `KEY`, med `v:1`.
- Kart i km-rutenett: x østover, y sørover. Grenser lat 68,98–69,72 og lon 16,55–18,55. `KX = 111,32·cos(69,35°)`, `KY = 111,32`.
- `EPOCH` = mandag 1. mars 2027 kl. 06:00 UTC. `S.t` er spillminutter siden EPOCH, og `H = S.t/60`.
- `GAME_RATE = 6` spillminutter per ekte minutt. Ett spillår er rundt to ekte måneder, og en fisketur rundt én kveld. `S.mult` er en testmultiplikator.
- `step()` kjøres én gang per spillminutt. `catchUp(realMs)` spiller av fravær, opp til `CATCHUP_CAP`.
- **Tid i ekte tid** (`02-format-state.js`): `realDur(spillminutter)` og `inReal()` gir «om 12 min» ut fra `GAME_RATE × S.mult`, og `whenTxt(T)` gir «14:20 · om 12 min». Brukes i ruteanslaget, fisketida, verkstedet, bunkringen, lossingen, ståtida og planlagt avgang. HUD-brikka «Neste» (`nextEvent()` i `04-panels-instruments.js`) viser den nærmeste hendelsen for båten du ser på, for eksempel «⏱ Fremme på feltet om 7 min (14:20)».

## 4.4 Konvensjoner og fallgruver i koden

- **Telefonknapper bruker `data-pa="handling"`.** `data-a` er en *parameter*, for eksempel appnavn for `data-pa="open"`. Dette ga en feil der driftsplanknappene aldri virket.
- **Nye apper** krever tre ting: en linje i `APPS`, et ikon i `IC` (SVG), og funksjonsnavnet i sidekartet `PAGES()`. En side som skal åpnes i skuffen i stedet for telefonen, legges også i `DRAWER` og får tittel i `TITLE` i `ui/10c-dock.js` (se 5.17).
- `BOAT` er et `const`-objekt som oppdateres med `Object.assign(BOAT, VESSELS[type])` i `applyVessel()`.
- **Nye lagrede nøkler** må legges til i standardlista i lastekoden, `for (const k of ['equip', 'crew', …])`. Nøkler per båt legges i `VKEYS`.
- **Telefonoverskrifter:** `L(no, en)` i telefonen, `t(key)` i panelet (ordbok), og `LS(...)` for korte og lange knappetekster.
- **3D-kamera mot styrbord side,** der skipperen står: `cam.yaw = -0.85`.
- Hendelser i 3D fra simuleringen går via `window.CATCHQ`, som er fangstkøen for fiskeanimasjonene.
- **Lagene i kartplotteren:** dybdekartet `#chartcv` (lerret), varmekartet `#heatcv` (lerret) og så SVG-kartet `svg#map` øverst. Land, kystlinje, kurver og navn ligger i SVG, så det som tegnes på `#heatcv`, havner aldri over land. Legg aldri noe som skal ligge under land, i `gBase` eller etter den.
- **TDZ mellom filene:** Funksjoner heises i det felles skriptet, men `let` og `const` finnes først når fila deres har kjørt. `03-map.js` kaller derfor `heatPaint()` bare når `window.heatReady` er satt (av `03c-heat.js`), og ingen fil kaller noe fra en senere fil mens den lastes.
- **Innstillinger må tåle `undefined`:** `S.settings` får ikke standardverdier nøkkel for nøkkel ved lasting. Nye nøkler leses som «ikke satt», for eksempel `S.settings.echo !== false` for «på».
- **`chartMode()`** (`07-guide.js`) gir `'fish'` bare når båten du følger har kartplotter. `S.settings.chart` er ønsket ditt og beholdes når du følger en båt uten plotter.

## 4.5 Når nettleseren ikke bruker skjermkortet (25.12.2026)

- **Hva som skjer:** etter en feil i grafikken kan Chrome, Edge og Opera på Windows tegne på prosessoren («Microsoft Basic Render Driver») til de startes på nytt. 14 oppsett på 21 dager, alle Windows: median 3 bilder/s på Ultra og 8 på Lav (`perf`). Tilbakemelding #1804: Ultra var valgt for hånd, og da kan ikke Auto gå ned. Siden kan ikke hente skjermkortet tilbake selv.
- **Hva spillet gjør** (`softApply` i `ui/11b-watchdog.js`, spurt én gang når spillet er bygget, bare på Windows eller når merket finnes): grafikken settes til Lav og oppløsningen til 50 % (`SOFTG.res`). Spillerens nivå ligger i lagringen så lenge (`S.settings.q3dWas`), så det også kommer tilbake når spillet åpnes på en annen enhet. Oppløsningen ligger på enheten (`dsb_soft`). Første start med skjermkortet setter begge tilbake. Auto settes også til Lav, ellers ville forsøkene derfra blitt husket i en uke (`dsb_qauto`).
- **Hvorfor bare oppløsningen:** målt i SwiftShader på 1920 × 1080 (25.12.2026): Ultra 4,9 s per bilde, Lav 2,8 s, Lav med 50 % 0,7 s. Lav uten trær, dyreliv, skum, bølgedetaljer, strand og solglitter var 2,1 s, så de står på.
- **Hva spilleren ser:** én beskjed, høyst én gang i døgnet og tre ganger i alt til skjermkortet er tilbake, med knapp til Innstillinger → Grafikk, der stegene står øverst (`softCard`). Et nivå spilleren velger der, gjelder til siden lastes på nytt, og er det som kommer tilbake med skjermkortet.
- **Målingen:** hendelsen `soft_gfx` med `on` (1 borte, 0 tilbake) og `was` (nivået før).
- **Ikke gjort:** 3D-motoren vet ikke om dette selv; filene i `view3d/` er ikke endret. Kartet uten 3D er ikke lettet.
- Testene holder nivået sitt (`#qfix`); `#soft1` slår spørsmålet på. Testen er `tests/pikseltest.py`.
