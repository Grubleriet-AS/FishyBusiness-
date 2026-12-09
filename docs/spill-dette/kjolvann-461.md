# #461 Kjølvannet: det bare du kan se og måle

Kjølvannet er bygd, testet i SwiftShader og står som PR til deg (`venter-pa-jonas`, 3D-motoren går ikke ut automatisk). Tre ting kan bare du gjøre.

**1. Rammetida på en vanlig telefon** (`CLAUDE.md`: ny grafikk inn bare etter måling)

- Åpne testadressen med `#fps` i adressen, på telefonen eller nettbrettet du bruker.
- Sjarken for full fart rett fram i 20 s, så en hard sving i 20 s. Les medianen av ms per bilde.
- Det samme på slippet før (detstorebla.no, samme båt og vær). Er den nye mer enn rundt 1 ms verre, sier du fra: de nye skyggerdelene (kamgløden, flekkene, den turkise midten) kan slås av per grafikknivå.

**2. D3D11-lenkingen på Windows** (Firefox og Chrome på Windows bruker D3D11, som SwiftShader ikke prøver)

- Nettleseren på Windows *er* D3D11-prøven: ANGLE oversetter skyggerne til HLSL og kompilerer dem med Microsofts kompilator, som bare finnes på Windows (derfor ikke i devcontaineren).
- `python3 tools/serve.py` i devcontaineren, så `http://localhost:8000/#fps` i et privat Chrome-vindu på Windows, F12 → Console: ingen røde linjer med `shader`, `link` eller `WebGL`.
- `tools/d3d/shadere.json` er fanget på nytt fra denne grenen (`python3 tools/d3d/fang.py`), om en feil skal deles opp med `tools/d3d/kompiler.py` (bare på Windows).

**3. Se på kjølvannet i bevegelse** (stillbilder i SwiftShader viser ikke flyten)

- Trebåten og pelagisk rett fram og i hard sving: følger propellstrømmen svingen, og står det noe spøkelse ved baugen?
- Hurtigsjarken: lite skum i rundt 8 knop, og i plan en lys stripe midt bak med to hvite kanter og turkist vann mellom.
- Sprut er ikke med; den står parkert på grenen `feat/sprut-parkert` til et eget steg.

Vurderingen etter rubrikken (`tmp/kelvin/rubrikk.md`, fersk agent): 59–60/100, før 31. Målet i #461 var 92; du valgte å levere med én ekstra runde.
