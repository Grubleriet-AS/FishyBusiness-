# Bedre dybder nær land (22.12.2026)

**Status:** valgene er tatt (Jonas 22.12.2026, alle tre som anbefalt). Ingenting er bygd. Første fase er steg 287 i køen (`start/287.md`).

Jonas 22.12.2026, da han ble spurt om de gravde rennene i Autonav 2.0: «Jeg vil ikke at vi endrer verden med å drive med utgraving av renner og endring av ekte kartdata på den måten. Kanskje vi heller burde ha dybdedata med høyere oppløsning nært landmasser? har du noen gode forslag?» Rennene er tatt ut (valg 12 i `autonav-2-0.md`).

## Hva spillet har i dag

- **Kartverkets dybdemodell med 50 m mellom punktene** (`tools/map/dybde.py`, `depthF`). Finere rutenett av dybden innenfor territorialgrensen er gradert, så den blir ikke bedre.
- **En antatt fjæreskråning** ved land: 2 m over middelvann i kystlinja, 1:3 utover (`FARB.shore`, `COAST3` i 3D). Den er lik langs hele kysten og kommer ikke fra kartet.
- **Havnene er mudret** til 4,35 m innen 600 m fra kaia (`depthNav`, Jonas 18.11.2026 «Mudre havnene»), og 3D graver et basseng foran hver kai (`unitDredge`, `siteDredge`). Dette gjelder hos spillerne nå.

## Kilden vi ikke bruker

Kartverkets **Sjøkart – Dybdedata** er åpne (CC BY 4.0), oppdateres hver uke og dekker hele kysten: dybdekurver, lodd, grunner, tørrfall, skjær og de ekte kaiene. Kurvene går på 2, 5, 10, 15, 20 og 30 m, og i noen havner på hver meter. Hele landet kan lastes ned per fylke. Kilde: [Geonorge](https://kartkatalog.geonorge.no/metadata/2751aacf-5472-4850-a208-3532a51c529a).

Laserdata med full oppløsning finnes også, men bare i pilotområder i [Marine grunnkart i kystsonen](https://www.kartverket.no/en/geodataarbeid/marine-grunnkart-i-kystsonen/om-marine-grunnkart-i-kystsonen), blant annet ved [Stavanger](https://www.kartverket.no/en/geodataarbeid/marine-grunnkart-i-kystsonen/nye-dybdedata-i-kystsonen-i-stavanger). De passer ikke som grunnlag for hele kysten.

## Målt på elleve havner

`tools/autonav/sjoekart.py`, 22.12.2026: 1,8 × 1,8 km rundt elleve kaier fra Lindesnes til Kamøyvær. Et rutenett på 5 m er tegnet av sjøkartets kurver, lodd og tørrfall. Hvert tredje lodd ble holdt utenfor og brukt som fasit.

| Avstand fra land | Lodd | Spillet i dag, vanlig avvik | Fra sjøkartet, vanlig avvik | Mer enn 2 m for dypt i dag | Mer enn 2 m for dypt fra sjøkartet |
|---|---|---|---|---|---|
| 0–50 m | 531 | 4,3 m | 0,3 m | 26 % | 1 % |
| 50–150 m | 373 | 2,6 m | 0,5 m | 36 % | 9 % |
| 150–300 m | 128 | 3,0 m | 0,6 m | 41 % | 11 % |

Vanlig avvik er medianen. Grunneste sted på beste vei fra åpent vann til 25 m fra kaia, med 5 m fritt til hver side, ved sjøkartnull:

| Havn | Båt (dypgang) | I spillet | Fra sjøkartet | Det kartet vet ved kaia |
|---|---|---|---|---|
| Lindesnes | kystbåt 21 m (3,4 m) | 1,2 m | 3,0 m | 22 lodd innen 100 m |
| Ålesund verft | sjark (1,6 m) | 7,3 m | 6,2 m | 11 lodd, og tørrfall ved kaiplassen |
| Valderøya | sjark | 6,5 m | 5,2 m | 7 lodd, og mye tørrfall ved kaiplassen |
| Sykkylven verft | kystbåt 21 m | 1,1 m | tørt | tørrfall rundt kaiplassen, ingen lodd |
| Linesøya utstyrsbutikk | sjark | 4,5 m | 3,5 m (usikkert) | bare «0,5–10 m», ingen lodd |
| Mausund | kystbåt 21 m | tørt | 0,5 m (usikkert) | bare «0,5–10 m», lodd på 6 og 4 m 60–80 m unna |
| Norddyrøy | kystbåt 21 m | 0,5 m | 0,5 m (usikkert) | «0,5–10 m» og litt tørrfall, lodd på 3–6 m 30–50 m unna |
| Flatanger | kystbåt 21 m | tørt | 2,0 m | 26 lodd |
| Træna | kystbåt 21 m | 0,2 m | 2,8 m | 10 lodd |
| Samuelsberg | kystbåt 21 m | tørt | tørt | tørrfall rundt kaiplassen; nærmeste tegnede kai er 780 m unna |
| Kamøyvær | kystbåt 21 m | 4,3 m | 6,4 m | 29 lodd |

Fire ting følger av dette:

1. **Mye av «for grunt» er vår egen antatte fjære.** Lindesnes, Træna, Flatanger og Kamøyvær er dypere på ekte enn i spillet. Kystbåten på 21 m må likevel ofte vente på flo ved de tre første.
2. **Noen kaier står feil.** Ved Sykkylven verft og Samuelsberg ligger kaiplassen på tørrfall i kartet. Ved Sykkylven er det en ekte kai 3 m unna, mot dypere vann på den andre siden.
3. **Ekte dybder stenger mer for de store båtene, og det er prisen.** Ved Træna og Lindesnes ser havna i spillet i dag åpen og blå ut, fordi den er mudret til 4,35 m. I sjøkartet er mesteparten av havnebassenget grunnere enn 3,4 m ved fjære sjø, så kystbåten på 21 m må vente på flo eller bruke en annen kai. Sjarken og skiffen merker lite.
4. **Kartet er tynt noen steder.** Ved Mausund, Linesøya og Norddyrøy sier det bare «0,5–10 m» ved kaia. Der er det nye rutenettet ikke bedre enn dagens: avviket er 3–5 m i begge.

## Forslaget

**Et fint dybdelag nær land, laget av sjøkartets egne tall, som 3D, ekkoloddet og Autonav leser likt.**

| Fase | Hva | Ferdig når |
|---|---|---|
| D1 (steg 287) | Last ned per fylke i GitHub Actions, som `dybde.yml`. Lag 5 m-ruter rundt alle havner og handelssteder (rundt 370). Legg dem i en egen release. | Avviket er målt per havn, og havner med tynt kart er listet. |
| D2 (steg 288) | La 3D, ekkoloddet, grunnstøtingen og Autonav lese laget, bak et prøvevalg. Den antatte fjæra gjelder bare der laget mangler. | Alle fire gir samme dybde på samme sted. Minne og bildetakt er målt på en telefon. |
| D3 (steg 289) | Gå gjennom kaiene som ligger for grunt: flytt til ekte kai, ellers grense for båten. Ta bort «Mudre havnene» der laget er på plass. | Alle steder har trygg vei inn for båtene de tar. |
| D4 (steg 290) | Resten av kysten i et belte langs land. | Bare hvis D1–D3 er bra på mobil. |

**Vekt:** de elleve prøvene tok 15–36 kB hver ferdig pakket. Rundt 370 steder blir omtrent 9 MB på serveren, og en spiller henter bare dem han er i nærheten av. Resten av kysten (D4) er ikke målt.

## Valgene

**Jonas 22.12.2026 valgte A på alle tre:** «Havnene først», «Flytt til ekte kai» og «Ta bort havn for havn».

**1. Hvor først?**
- **A (anbefalt): havnene først, så resten av kysten.** Båtene møter land der, og feilen er størst innen 50 m fra land.
- B: hele kysten med en gang. Mer data og lengre ventetid før noe kan prøves.
- C: ingen nye dybder, bare grenser for båtene. Billigst, men store båter mister steder de kommer inn til på ekte.

**2. Hva gjør vi med en kai der det er for grunt på ekte?**
- **A (anbefalt): flytt kaia til nærmeste ekte kai i kartet. Finnes ingen, får båten en grense** med forklaring i kartplotteren, som i dag.
- B: bare grense. Ingen kaier flyttes.

**3. «Mudre havnene» fra 18.11?**
- **A (anbefalt): behold den til det nye laget er på plass, og ta den bort havn for havn.** Tas den bort nå, blir båter liggende fast i havner der dagens dybder er feil.
- B: behold den for alltid.

## Usikkert

- Loddene i et sjøkart er valgt for å vise grunnene, mens 50 m-modellen viser mer av gjennomsnittet. Noe av forskjellen i tabellen kommer av det.
- 439 av 1 032 lodd i tabellen er fra Ålesund, som har det tetteste kartet.
- Der kartet bare gir «0,5–10 m», må vi velge en dybde selv. Forslaget er å si det i dataene og bruke 50 m-modellen innenfor det kartet tillater.
- Kostnaden på mobil er ikke målt. 3D må tegne mer bunn nær kaia.
- Kartet er ikke til navigasjon, og spillet skal si det som i dag.

## Hva planen ikke gjør

Den graver ingenting, endrer ikke kystlinja, og søker ikke om graderte data.
