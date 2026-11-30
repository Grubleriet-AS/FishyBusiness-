# Artene i havet og redskapet: skarpere steder, og en fiskeguide som sier hvordan (29.11.2026)

Jonas 29.11.2026, etter spørsmål fra spillerne («Hva gjør man kvotemessig? … fiskeguiden og det å finne annen fisk enn torsk er mer eller mindre umulig») og gjennomgangen samme dag: «Kjør på med alle. Fiskeguiden må også oppdateres. … vi må gjøre fiskeguiden mye mer detaljert slik at den faktisk forteller hvordan utstyr brukes og til hvilke arter».

## Det som ble målt (det ekte spillet, 965 punkter i 80 × 80 km rundt Senja)

- **Lukket gruppe:** 22 av 71 spillere har fylt fartøykvota, i snitt 3,8 ekte dager etter første levering; inntekten per leveringsdag faller fra rundt 292 000 til 135 000 kr, og 75 % av det de lander etterpå, er fortsatt torsk, som inndras (produksjonen, 29.11.2026).
- **Torskens andel av fisken:** slutten av mars 48–74 % på alle dyp (ett av 965 punkter under 15 %), midten av juni 10–17 %, midten av september 7–10 %.
- **Fjord mot hav i mars:** fjord og sund 24 kg/t på håndjuksa med 56 % torsk (8 % av torsken er skrei), åpent hav 31 kg/t med 70 % torsk (43 % skrei). Skreien holder seg ute, men kysttorsken er over halvparten av fisken inne.
- **Redskapene velger art allerede** (`SELQ`, `BAITS`): 25. mars er torsken i snitt 68 % på juksa, 80 % på torskegarn, 49 % på flytegarn, 58 % på hyseline og 66 % på bankline. Beste sted for annen fisk: flytegarn på 36 m, 10 % torsk og 89 % sei; hyseline på 119 m, 14 % torsk og 75 % hyse. 10. mai: flytegarn 19 % i snitt.
- **Det som er for flatt:** ingen art faller under 30 % av sitt beste på feil dyp (`depthFactor`), så lange og brosme blir aldri mer enn 13 % selv på 300 m; bunntype finnes ikke; uer er 0 % rundt Senja; juksa har ingen måte å velge art på (bare kveitepilken).

## Kildene

Samlet i `arter-og-redskap-kilder-arter.md` og `arter-og-redskap-kilder-redskap.md` (lest 29.11.2026; bare hi.no, fiskeridir.no, lovdata.no og Geonorges katalog lot seg lese fra økta, snl.no, artsdatabanken.no, ngu.no, mareano.no, nofima.no og rafisklaget.no var sperret i nettverket). Hovedpunktene:

- **Dyp (Havforskningsinstituttet):** skrei gyter på 60–100 m; kysttorsk fra tarebeltet til 500 m; lyr 40–100 m over steinbunn; lange vanligst 300–400 m på hard bunn; brosme 100–1000 m på steinbunn; uer 100–500 m; sei 0–300 m, pelagisk og ved bunnen. Ikke funnet: hysas dyp for voksen fisk, bunntype for uer og kveite, døgnvandring.
- **Røkting (høstingsforskriften § 18):** garn etter torsk, hyse og sei daglig; bunnline hver andre dag; blåkveite og brosme hver andre dag; kveite hver fjerde; ellers hver sjuende.
- **Bunnkart:** NGUs kornstørrelseskart dekker havområdene og et titalls fjord- og kystområder (5 og 10 % dekning i metadataene); loddepunktene («Bunntyper fra sjømåling», 62 000) stopper ved 23,5° Ø; detaljert bunnhardhet i kystsonen er gradert. Dekningen holder ikke for hele kysten.
- **Ikke funnet i kildene:** ståtid i praksis for garn, kystline og krabbeteiner; at fløytline eller flytegarn tar lite torsk; krokstørrelser for hyseline og bankline.

## Stegene

| Steg | Hva | Ferdig når |
|---|---|---|
| 170 **FG1** | Fiskeguiden, fanen Redskap: en side per redskap lest fra modellen (arter, ståtid og kvalitet, maskevidde, kroker og agn, tid og folk, plass på båten, regler og vær), «Vil du unngå torsk?», og en linje om ekkoloddets artsvisning. | (1) Hver side sier det koden gjør: tallene leses fra `SELQ`, `SOAK`, `BAITS`, `GEAR`, `LINE_KINDS`, `MESHES`, `VESSELS`; enhetstesten for ståtida er sett rød. (2) Ståtidstallene har fått navn uten å endres (redskapstestene som før). (3) «Vil du unngå torsk?» nevner flytegarn, hyseline og bankline med art og dyp. (4) Sett i 800×1280 og 1280×800. (5) Patchnotat, systemdokumentet, køen. |
| 171 **KV2** | Kortet «Torskekvoten er full» også for lukket gruppe, med sesongen og knapp til Fiskeguidens Redskap. | (1) Kortet vises når fartøykvota er full. (2) Det sier når ferskfiskordningen starter og når ny kvote kommer, og peker til redskapene som tar lite torsk. (3) Begge formater. |
| 172 **AR1** | Skarpere dybdevalg per art i `depthFactor`, med kildenes dyp; kalibreringene mot sedlene holder. | (1) Hver art har et gulv og en bredde fra kildene, skrevet med kilde. (2) `simday` og kalibreringstestene innen ±10 %, eller `k` justert og målt. (3) Målt før og etter rundt Senja og tre andre steder (sør, midt, nord): flere steder med under 30 % torsk i mars, og lange og brosme dominerer dypt. (4) Fiskeguidens dyp følger. |
| 173 **AR2** | Juksa etter sei: et oppsett som fisker høyere i sjøen, som kveitepilken er et valg i dag. | (1) Valget finnes der kveitepilken velges. (2) Tallene har kilde, eller er merket som anslag og vist Jonas. (3) Fiskeguiden har siden. |
| 174 **AR3** | Bunntype. **Venter på valg:** kartene dekker ikke hele kysten, så bunntypen må utledes av dybdedataene (helning og ruhet) og kalibreres mot kartene der de finnes. Det er en antakelse, ikke en kilde, og krever at `geo.ngu.no` og `nedlasting.ngu.no` åpnes i nettverket. | Skrives når valget er tatt. |

| 175 **ST1** | Ståtida for line og garn etter kildene: lina fisker ferdig på noen timer (`SOAK.line.tau` 10 → 3), garna på en natt (30 → 14), og det redskapet holder på det meste, er det det holdt etter 24 timer før (`k`), så kalibreringene mot sluttsedlene står. Autolinas `AUTOQ` × 0,698 holder lenka som kalibrert. | (1) Line: over 80 % av det meste etter seks timer; garn: over 70 % etter tolv. (2) Toppen er den gamle 24-timersfangsten innen 2 %; autolinetesten grønn. (3) Driftsplanens garn står en natt som standard (16 t); fangstmerkene leser `SOAK`. (4) Fiskeguiden viser de nye tidene uten endring i guiden. (5) Redskaps- og driftsplantestene grønne; systemdokumentet og patchnotatet. |

**ST1, grunnlaget (30.11.2026):** Jonas la inn en KI-oversikt over ståtider og åpnet flere kilder i nettverket; kildene står i `arter-og-redskap-kilder-staatid.md`. Støttet i retning: kystline noen få timer, torskegarn under et døgn, kongekrabbe 1–3 døgn. Motsagt: snøkrabbe 3–7 døgn (kildene viser 3–25) og tre av røktingsfristene. Tallet for lina hviler på ett forsøk som sammenlignet agn, ikke ståtid: en retning, ikke et bevis. Nofimas rapporter lot seg ikke lese (nettstedet nekter automatiske oppslag, rapportarkivet svarte 502). Jonas' valg: «Line og garn».

Rekkefølgen er etter hva spillerne merker først: guiden og kortet (de finner fisken som alt er der), så modellen.
