# Oppstarten: raskere, og en ekte lasteskjerm (#502, #519)

Magnus' økt 14.12.2026, grenen `feat/oppstart`. Prioritet 2–3 i «Live-drift»: oppstart som tar for lang tid, og friksjonen de første minuttene.

## Hva som er kjent (14.12.2026)

- **Siden er 13,3 MB rå, 4,9 MB gzip**, og nesten alt er ett `<script>`: kjernen og UI-et, **8,9 MB JavaScript i 215 filer, uten minifisering**. En firedel er hele kommentarlinjer.
- **Alt er sekvensielt før brevet:** skriptet ligger inne i siden, så nettleseren kan ikke kompilere det før hele siden er lastet, og kompilerer det så i ett stykke på hovedtråden. Kode inne i en side får heller ingen kodebuffer (V8 cacher kompilert kode bare for eksterne skript). Hvert slipp endrer den ene fila, så en spiller som kommer tilbake, laster alle 4,9 MB på nytt.
- **Oppstartsstegene går etter hverandre** (`ui/11-boot.js`): kart og data, innlogging og skyen, kartet rundt lagringen, spillet bygges. `BOOTW.steps` tar tiden per steg, `first3d` sender `letter_s`, `wait_s`, `models_s`, `total_s` til `events`.
- **Linjene er bundet:** feilfellen gjør «index.html:41234» om til «ui/10f-cloud.js:248» med tabellen bygget lager (`srcMarks`, `DSB_SRCMAP`), og triagen (`klynge.py`) grupperer på fil og linje. Det som krymper skriptet, må beholde hvert linjeskift.
- **Malen er Jonas'** (`SKRIPT_I_MALEN` i `build.mjs`): oppdelingen gjøres i det bygget skriver ut, ikke i `src/index.html`.
- **Ingen nye CI-jobber** før Magnus' omlegging av CI: budsjettet går i bygget selv.

## Grunnlinja (14.12.2026, `tools/oppstart/maal.py` mot test.detstorebla.no, medianer)

Målt mot testserveren (brotli og zstd som spillerne får), med appens tjenestearbeider stengt (den henter forbi strupingen og
bytetellingen). Lokalt bygg uten `KYST_PWA=1` har ingen `.br`/`.gz` for modellene og overdriver dem tre ganger.

| | god 4G (20 Mbit/s, CPU ×2) | treg 4G (1,6 Mbit/s, CPU ×4) |
|---|---|---|
| Ny spiller, til brevet | 7,9 s (15 MB) | 76 s |
| Ny spiller, brevet → alle modellene inne (3D kan starte) | +10,8 s (26 MB) | +134 s |
| Kommer tilbake, samme utgave | 2,1 s | 4,3 s |

- **Ventetida er bytes, ikke prosessor:** skriptene kjører 1,1 s (god) og 2,3 s (treg). Å kompilere i parallell gir lite.
- **Siden er en tredel av bytene før brevet** (5,3 av 15 MB). Caddy komprimerer den i farta (`zstd`); bygget lager `.br` bare for datafilene. Forhåndskomprimert brotli og krympingen tar den til 3,2 MB.
- **3D-bildet venter på alle modellene** (`modelsReady`, `MODELS.done`), 26 MB. Om det merkes, avgjør hvor lenge spillerne leser brevet (`read_s`).
- **Serveren cacher riktig:** siden svarer `304` mellom slippene (sjekket med en ekte Chrome). Etter et slipp lastes hele siden på nytt.
- **Ekte spillere** (`first3d` i produksjonen, 14 dager til 14.12.2026, median / p90; tabellen i #502): brevet kommer etter 3,0–3,4 s varmt og 3,4–5,4 s kaldt (p90 opptil 11,8 s). Spillerne leser brevet i 40–66 s, og modellene kommer imens: `models_s` er 0 unntatt halen på iOS kald (p90 4,6 s). **Den største ventetida er 3D-bildet som bygges** etter «Start her» (`wait_s`): 2,1–7,2 s i median, 4,3–17,5 s ved p90, uten modelltid. 95 % av startene er varme.
- **Mål** (14.12.2026, Magnus): «Start her» til 3D under 3 s i median og under 8 s ved p90 på alle plattformer.

## Stegene

**O0 3D-bildet venter bare på det det trenger.** Det første 3D-bildet venter på modellene som synes der (spillerens båter og det nærmeste), ikke på alle 26 MB. Resten kommer bak, og en modell som kommer sent, settes inn uten et synlig hopp (#519 nevner hoppet).
Ferdig når: ventetida fra brevet til 3D-bildet er målt før og etter, og en modell som kommer sent, ses i begge formater uten at noe hopper.
Bygd 14.12.2026 (grenen `feat/modeller-naer`): `dataLate`, `glbWaits` og `glbWant` i `ui/11-boot.js`; `nearTypes` legger til typene rundt startstedet når 3D-bildet bes om; flåten tegner en båt med modellen på vei som boksen (`view3d/20-trawl-seine.js`); en egen båt i en type på vei og utstillingen venter bak «Henter båten …», uten at en ramme tegnes (`view3d/24-cinema.js`), og en modell som ikke er kommet etter et minutt, regnes som feilet (det gamle settet). Kjent: på tregt nett ser spilleren kortet fra kjøpsøyeblikket over dekselet, ikke navnet som males på skroget. Målt fra «Start her», ikke fra brevet: tida før spilleren trykker, er hennes egen. Målt med `tools/oppstart/maal.py --tre-d` (lokalt, gzip, spilleren klikker rett gjennom brevet og startstedet), ventetida på modellene etter «Start her»:

| | før | etter |
|---|---|---|
| treg 4G (1,6 Mbit/s), kald | 70,5 s (41,4 MB etter brevet) | 0,4 s (21,6 MB) |
| god 4G (20 Mbit/s), kald | 0,0 s | 0,1 s |
| varm og etter et slipp | 0,1 s | 0,1 s |

På god 4G var modellene alt inne før spilleren kom til «Start her», så gevinsten er på tregt nett. 3D-ens egen oppstart i en programvare-GPU er ikke telefonens og er ikke med.

**O1 Måle.** `tools/oppstart/maal.py`: kald og varm start, strupet som en telefon («treg»: 1,6 Mbit/s, 150 ms, CPU ×4; «god»: 20 Mbit/s, 40 ms, CPU ×2), til brevet, med stegene, bytene, forespørslene og skripttiden. Ekte spillere: persentilene av `first3d` per plattform og kald/varm fra `events` (Magnus kjører spørringen).
Ferdig når: grunnlinja (lokalt og fra spillerne) står i #502 med et mål.

**O2a Krympe uten å flytte linjer.** Bygget tar bort kommentarene og mellomrommene på slutten av linja i sidens skript, men beholder hvert linjeskift, innrykket og mellomrommene inne i linja (målt med brotli: å ta dem også sparte 0,03 MB av 3,2 og ville flyttet hver kolonne i feillista), og skriver siden også som `index.html.br` og `.gz` (Caddy har `precompressed br gzip`), så tabellen og triagen peker der de pekte. Egen tokenisering uten avhengigheter; sjekket lokalt mot en uavhengig parser (samme syntakstre før og etter).
Ferdig når: syntakstreet er likt, enhetstestene og oppstartstestene er grønne på det krympede bygget, og målingen før og etter står i #502.

**O2b Dele opp** (Magnus 14.12.2026: valg A, `script-src 'self'` og hashene for skriptene i siden; venter bak O6, fordi tallene fra spillerne viser at 3D-bildet, ikke siden, er ventetida). Bygget skriver hovedskriptet som 5–10 eksterne filer med hash i navnet (`defer`, i samme rekkefølge, `'use strict'` først i hver), med én linjetabell per fil. Tjenestearbeideren cacher dem; sidens CSP tillater skript fra siden selv. Feilfellens oppslag (`ui/10f-cloud.js`, `hoy`) leser tabellen per fil, og venter derfor på Jonas' klikk.
Ferdig når: kald og varm start er målt før og etter, en endring i én fil gir én ny del, og en feil i en del peker på riktig kildefil og linje.
Parkert 14.12.2026 (Magnus, etter målingen): skriptet med `core/` og `ui/` er 2,6 av 3,0 MB med brotli i én del med felles skop. Å dele det kan knekke en funksjon som kalles mens siden lastes, fra en senere del, og trenger en egen sjekk; i tillegg rører det malen, tjenestearbeideren, oppslaget i `ui/10f-cloud.js` og serverens hoder (alt `hoy`). Gevinsten gjelder bare første start etter et slipp, og der kommer brevet på rundt 3 s i median. O6 går først.

**O3 Lasteskjermen.** Én linje fra 0 til 100 % over hele oppstarten, vektet etter de målte stegene, som bare går framover; statuslinja sier hva som lastes; et tips under. Samme skjerm dekker ventetida fra «Start her» til første 3D-bilde. Sett i begge formater.
Ferdig når: linja går jevnt i en strupet kald start (bilder i begge formater), og tipsene er på norsk og engelsk.
Bygd 14.12.2026 (grenen `feat/lasteskjerm`): `ldBar` i `ui/11-boot.js`, målt i bytes, vektet 12/45/95 etter grunnlinja; åtte tips i `LD_TIPS` med kilde; språket følger spillet. Del 3 i #519 (ingenting dukker opp etterpå) hører til O0.

**O4 Budsjettet.** Grensene står i én fil; bygget stopper når siden eller bytene før brevet vokser forbi dem. Å heve en grense er en egen, synlig endring.
Ferdig når: bygget stopper på et for stort bygg (sett rødt) og slipper dagens gjennom.
Bygd 14.12.2026 (grenen `feat/budsjett`): `tools/oppstart/budsjett.mjs` og `budsjett.json` (side 11,5, side_br 3,4, for_brevet 20,3, for_3d 43,6 MB; i dag 10,87, 3,20, 19,27, 41,47). Sett rødt: `for_3d_mb: 40` stoppet bygget (exit 1), dagens slapp gjennom.

**O5 Tida som spilles av, bak en skjerm** (Magnus 14.12.2026, oppfølging). Når en spiller kommer tilbake, spilles tida som har gått, i biter på 250 ms (`catchUp`, `CATCH_LEFT`, `ui/08-actions.js`), mens spillet synes og hopper. Samme skjerm som O3 dekker det, med hva som skjer («Spiller av de siste 6 timene … 40 %»), både ved oppstart og når en fane som sov, våkner.
Ferdig når: en spiller som kommer tilbake etter timer, ser skjermen med framdrift og ikke spillet som hopper, i begge formater.
Bygd 14.12.2026 (grenen `feat/innhenting`, oppå O0): `catchHold`, `catchShow` og `catchTick` i `ui/11-boot.js`. Ved oppstart venter `loaderGone` på at borte-tida er spilt (`hooks.onView` i `ui/10-rod-acts.js` og `hooks.on3dFail` i `ui/08-actions.js` spør `catchHold`); når en fane som sov, våkner og det står igjen etter første bit, kommer skjermen opp igjen (`catchUp` i `ui/08-actions.js`). Statuslinja sier «Spiller av de siste N timene du var borte … X %» (ekte tid borte, dager over 36 timer) eller «Laster kartet rundt båten …» mens farvannet mangler. Streken går 95→100 % ved oppstart og 0→100 % ved oppvåkning. Står borte-tida stille i 30 s (tid med siden ute av syne teller ikke), går skjermen likevel, og den kommer ikke igjen for den samme borte-tida. Ved oppvåkning kommer den bare når det står igjen mer enn neste bit spiller, og uten å tone inn over det første hoppet. NB: `first3d` (`wait_s`, `total_s`) regnes til `loaderGone` og tar nå med innhentingen ved oppstart, så tallene for spillere som kommer tilbake, er ikke like de før O5. I testen med 4× strupet CPU var to uker borte spilt før modellene var inne, så skjermen sto allerede over den; med 8× ble 3D-bildet klart først, og det er det O5 fanger. `tests/innhenting.py`.

**O6 3D-bildet som bygges** (Magnus 14.12.2026, etter tallene fra spillerne). Fra «Start her» til første bilde går 2–7 s i median og opptil 17,5 s ved p90 uten at noe lastes. Først måle hvor tida går (skyggeleggerne, terrenget, modellene som pakkes ut, det første bildet), lokalt og fra spillerne, så ta det største.
Ferdig når: delene av `wait_s` er målt lokalt og sendes med `first3d`, og det største stykket er tatt ned, målt før og etter.
Første del bygd 14.12.2026 (#669): `first3d` sender `t3d`, ms per del (`pre` for modellene, `gl`, byggestegene i `init`, `vis`, `f1` for de to første bildene; «Hvor `wait_s` går» i `docs/systemer/3d-verden.md`, `tests/maal3d.py`). Lokalt i SwiftShader, full scene: `f1` 1,0 s og `gl` 0,8 s er størst etter modellene, byggestegene 0,6 s til sammen. Neste: lese `t3d` per plattform etter slippet (`tools/oppstart/t3d.sql`, median og p90 per del, kald og varm, med og uten brevet), så ta det største.
Lokalt 14.12.2026: en CPU-profil av starten ser nesten ingenting i JavaScript; tida går i ventingen på GPU-prosessen (konteksten, skyggeleggerne, de første bildene). SwiftShader har ikke `KHR_parallel_shader_compile`, og konteksten alene tar 0,8 s der, så maskinen her kan ikke rangere telefonenes deler. Kandidaten om `gl` blir størst: forberedelsen (`G3.prep`, `view3d/18-setup.js`) går i dag bare mens brevet er oppe, så et lagret spill uten brevet kompilerer alle skyggeleggerne i ventetida; den kan startes når lagringen er lest (etter `cloudGate`, siden kvaliteten står i lagringen).

Om oppstartsstegene skal gå side om side (innloggingen mens kartet lastes), avgjøres av tallene fra O1.
