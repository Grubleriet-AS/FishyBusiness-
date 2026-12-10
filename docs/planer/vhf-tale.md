# VHF-tale: push-to-talk mellom spillerne

Status: **valgene er tatt (08.12.2026), stegene 207–210 er bygd** (V1–V4, PR-er til Jonas). Det som står igjen før talen slippes, er V0 (Jonas: `docs/spill-dette/vhf-v0.md`) og å slå på `vhfOn()`.

## Hva Jonas ba om

Jonas 08.12.2026: «Jeg har litt lyst til å lage en VHF voicechat med forskjellige kanaler i spillet slik at spillerne kan prate sammen. Er dette mulig? Er det tungt for infrastrukturen vår å drifte? Hva blir kostnaden for servere, databaser og alt sånt?»

Samme dag, etter svaret (ferdige fraser først som trinn 1): «Jeg vil ikke ha VHF med ferdige fraser. Vi kjører på med fullverdig PTT voice chat over VHF, men det må være mulig å rapportere, eller trykke mute på andre spillere. VHF voice chat skal bli tilgjengelig om man kjøper en VHF til båten i utstyrsbutikken. Det skal være offentlige kanaler, men også kanaler som er kun for fiskarlaget.»

## Hva som finnes i dag

- **VHF-en er alt utstyr** (`EQUIP.vhf` i `core/02-species-gear.js`: 6 500 kr i spillpenger, «elektronikk» i `ui/05a-itemcard.js`). Den er **påbudt og følger med på alle båter med styrhus** (`std:['plotter','vhf', …]` i `VESSELS`, regelen i `core/02-species-gear.js` linje ~620), og butikken selger den bare der den er valgfri (åpne båter, også startbåten `trebat`). Flagget er `S.equip.vhf` per båt i flåten. Den gir i dag kystradioen (`radio()`, `core/06-services.js`), sesongmeldingene (`core/09c-seasons.js`), MAYDAY/PAN-PAN (`ui/10s-mob.js`), anropet etter sammenstøt (`sjvVhf`, `core/05e-sjovei.js`) og skjermen på dashbordet i 3D (`paintVhf`, `view3d/13-instruments.js`).
  - **Følgen:** «kjøpe en VHF» betyr i praksis: de med styrhusbåt har den alt; de med åpen båt kjøper den for 6 500 kr i utstyrsbutikken. Planen knytter talen til `S.equip.vhf` på båten spilleren følger, standard eller kjøpt, og lager ingen ny vare. Det følger loven (VHF er påbudt med styrhus) og `buyGate`/`equipFits` som før.
- **Sanntidsreléet** (`tools/server/rt/server.mjs`, `dsb-rt`, `wss://detstorebla.no/rt` bak Caddy): billett fra `rt_ticket()` (HMAC, 60 s, én gang, offentlig id, gjesteflagg), ruter på 10 km pluss de åtte rundt, tak per tilkobling på 12 meldinger i sekundet og 64 byte. Talen får sin egen tjeneste (se V2), fordi lyd bryter takene og en feil der ikke skal ta ned posisjonene.
- **Vernet i lagkanalen og puben** (`docs/systemer/skyen-og-felles-verden.md`, «Fiskarlag 2: lagets kanal»): `chat_reports` (180 dager, rom som `lag:<id>`), `chat_mutes` (admin demper), utestenging, `pub_block`/`chat_blocks` (spillerens egen blokkering), adminfanen med «Skjul» og demping. Talen bruker de samme listene, så en spiller som er dempet eller utestengt i puben, er det også på VHF-en.
- **Laget:** `lag2` og `lag2_members`. Billetten til talen tar med lagets id, så reléet slipper inn på lagkanalen uten å spørre databasen.
- **Alder:** fødselsåret lagres bare med samtykke (`tm_consent`, `players.birth_year`, personopplysningsloven § 5), så vi kjenner ikke alderen til alle.

## Fasene (én økt hver)

**V1. Lyden i nettleseren, målt.** Opptak fra mikrofonen bare mens PTT holdes, Opus-koding (12–16 kbit/s, 60 ms rammer), avspilling med jitterbuffer og VHF-lyden (båndpass 300–3000 Hz, skurring som øker med avstanden, squelch-hale) i WebAudio. Koderen (WebCodecs der den finnes, ellers en liten WASM-Opus) **lastes først når spilleren slår på VHF-tale**, aldri ved oppstart. Ny fil `ui/10y-vhf-audio.js` (inn i malen og `COVER`). Måles: størrelsen på koderen, CPU og batteri under tale, forsinkelse ende til ende, på en vanlig Android og iPhone i Safari (Jonas, `docs/spill-dette/vhf-v1.md`). Test: `vhfaudio.py` (koder og dekoder en kjent tone, sjekker at båndpasset virker).

**V2. Talereléet og billetten.** Ny tjeneste `tools/server/vhf/server.mjs` (`dsb-vhf`, `wss://detstorebla.no/vhf` i `Caddyfile`, oppsett i `setup.sh`, opplasting i `deploy.yml`), samme mønster som `rt`. Ny migrering med `vhf_ticket()` (nytt navn ved siden av `rt_ticket`, endrer ingenting som finnes): offentlig id, lag-id, om spilleren får sende (ikke gjest, alder etter V1-valget, ikke dempet eller utestengt), og utløp. Reléet:
- holder kanalene: de offentlige **16, 06, 72 og 77** og **én kanal per fiskarlag** (`L`), som bare medlemmer hører og sender på;
- gir «bærebølgen» til én om gangen per kanal i et område (den neste får «opptatt»), med et tak på 30 s per sending, som en ekte VHF;
- sender lyden videre etter rekkevidden i V3-valget, regnet fra posisjonen klienten melder én gang i sekundet på samme forbindelse;
- lagrer ingenting: ingen lyd, ingen logg over hvem som snakket med hvem; bare tall i `/stats`.
Test: `vhftest.py` mot reléet lokalt (billett, kanal, lag, opptatt, taket, gjest og dempet kan ikke sende), `sqltest` for billetten, og `tests/lasttest_vhf.mjs` (2 000 lyttere, 50 samtidige sendinger). `hoy` (supabase/), venter på Jonas før slipp.

**V3. Radioen i spillet.** VHF-panelet (`ui/10y-vhf.js`): av som standard, «Slå på VHF-tale» med mikrofontillatelsen på første trykk; kanalvelger; stor PTT-knapp i tommelsonen (minst 64 px) i begge formater; hvem som snakker (spillernavn og båtnavn, aldri haill); lyden følger båten spilleren følger og krever `S.equip.vhf` der; uten VHF står det hvor den kjøpes. Dashbordets VHF i 3D viser kanalen og «TX/RX» (`paintVhf`). Håndboka og patchnotes. Siden som ikke har spillet, eller som er skjult, sender og hører ingenting. Test: `vhfui.py` med falskt relé, skjermbilder 800×1280 og 1280×800, trykkflater målt.

**V4. Demping, blokkering og rapport.** På hver spiller i panelet (og på AIS-kortet): **Demp** (bare for meg, med en gang, i lagringen), **Blokker** (`pub_block`, som i puben og lagkanalen) og **Rapporter** (fire grunner). Ved rapport etter V2-valget. Terskelen: tre ulike spillere som rapporterer samme spiller på et døgn, gir 24 timer uten å sende, til admin har sett på det. Adminfanen «VHF»: rapportene (med lydklippet om valget gir det), «Demp» og «Utesteng» (`chat_mutes`), og tallene: minutter tale per døgn, aktive kanaler, rapporter per 1 000 minutter. `hoy`.

**V0, ved siden av, Jonas (juss):** personvernerklæringen (tale, eventuelt lydklipp ved rapport, hvor lenge), aldersgrensen, en kort vurdering av personvernkonsekvenser (DPIA), og status for den norske loven om digitale tjenester. Økta skriver utkastet i `docs/spill-dette/vhf-v0.md`; teksten i `src/legal/` er Jonas'. **Ingenting slippes til spillerne før V0 er klar.** Med 13+ (V1) blir V0 viktigere: barn som snakker med fremmede er det tyngste punktet i en vurdering av personvernkonsekvensene, og økta legger fram vern som ikke endrer valget (for eksempel at de under 18 har fremmede dempet til de slår dem på selv), som Jonas kan si ja eller nei til.

Rekkefølgen: V1 → V2 → V3 → V4, slipp samlet når V4 og V0 er ferdige (talen kommer ikke ut uten rapport og demping).

## Valgene

**Jonas' svar 08.12.2026:** V1: «Alle 13+». V2: «Siste 60 s lyd». V3: «De offentlige kanalene har VHF-rekkevidde på 20-30 nautiske mil, lag-kanalen når hele kysten så et spredt lag hører hverandre.» Det betyr i planen: alle registrerte med samtykke fra 13 år (fødselsåret spørres når talen slås på, for å holde grensen); rapporten har de siste 60 sekundene mottatt lyd og terskelen; de offentlige kanalene er klare inntil 20 nm (37 km), skurrer mellom 20 og 30 nm og er borte etter 30 nm (56 km), startverdier som justeres; lagkanalen når hele kysten. Talereléet regner avstanden selv (rutene på 10 km i `rt` er for små); ruter på 30 km pluss de åtte rundt gir nok, og avstanden avgjør.

**V1. Hvem kan bruke talen?**
- **A (anbefalt): 18 år og eldre.** Fødselsåret spørres når talen slås på (med samtykke). Grunn: en grense kan senkes senere, skade på barn kan ikke gjøres om, og vi kan ikke se hvem som snakker med hvem.
- B: 18+ på de offentlige kanalene, 13–17 bare på lagkanalen.
- C: alle registrerte med samtykke (13+).

**V2. Hva følger med en rapport?**
- **A (anbefalt): de siste 60 sekundene spilleren selv har hørt fra den spilleren**, holdt i minnet på telefonen og sendt bare ved rapport, lagret 90 dager for admin. Pluss terskelen i V4. Grunn: uten lyd kan ingen se hva som skjedde, og falske rapporter kan ikke skilles fra ekte.
- B: ingen lyd, bare telling og terskelen. Enklere juss, men admin dømmer i blinde og grupper kan få noen dempet.

**V3. Hvor langt når kanalene?**
- **A (anbefalt): de offentlige kanalene har VHF-rekkevidde** (rundt 20–30 km, med skurring mot kanten), **lagkanalen når hele kysten**. Grunn: VHF-følelsen der folk møtes, mens et lag spredt langs kysten ellers sjelden hører hverandre.
- B: alt med VHF-rekkevidde, også laget.
- C: alt når hele kysten.

Bestemt i planen uten å spørre (kan snus): kanalene 16, 06, 72, 77 og én per lag; talen krever konto og VHF på båten; av som standard; 30 s per sending; ingen opptak på serveren.

## Kostnad og drift

- **Server:** egen prosess på maskinen vi har; ingen ny maskin i starten. Målt lokalt i V2: 2 000 lyttere og 50 sendinger samtidig tar 37 % av én kjerne og 30,5 Mbit/s ut (se «Bygd i V2»). Med push-to-talk går det ut rundt 16 kbit/s per lytter mens noen snakker: 1 000 samtidige med tale 10 % av tiden er rundt 0,5 TB i måneden, 5 000 med 30 % rundt 8 TB. Hetzner har trafikk inkludert (antatt 20 TB i EU-lokasjonene, ikke sjekket).
- **Database:** bare billetten og rapportene; lyd lagres bare ved rapport (V2 A).
- **Den egentlige kostnaden** er admin-tid på rapportene og juss (V0).

## Antatt og usikkert

- **iPhone:** Opus-koding i Safari (WebCodecs for lyd eller WASM) og mikrofonen etter skjermlås er ikke prøvd. Måles i V1.
- **Hetzner-prisene og trafikkvoten** er fra minnet.
- **Loven om digitale tjenester** (DSA i norsk rett, «digitaltjenesteloven»): forslaget var på høring til 1. oktober 2025 (regjeringen.no, EØS-notatbasen); om den er vedtatt og hva den krever av en liten tjeneste med tale, er ikke sjekket. Også den varslede aldersgrensen for sosiale medier og om den kan gjelde tale i spill. Jonas, V0.
- **DPIA:** sårbare grupper (barn) er et av kriteriene i EDPBs liste; Datatilsynets egen liste er ikke lest. V0.
- **Ekko** når lyden går på høyttaler: push-to-talk sender bare mens knappen holdes, og avspillingen dempes da; ikke målt.
- **Moderering:** hvor mange rapporter det blir, vet vi ikke før tallene i admin.

## Hva planen ikke gjør

- Ingen åpen mikrofon og ingen fulldupleks (bare PTT).
- Ingen tale i puben, ingen private samtaler mellom to spillere, ingen tale for gjester.
- Ingen automatisk tekstavskrift eller analyse av lyd (lyd sendes ikke til Gemini eller andre).
- Ingen ny vare og ingen ekte penger; VHF-en koster det den koster i dag.

## Bygd i V1 (steg 207, 08.12.2026)

- **Fila:** `src/js/ui/10y-vhf-audio.js` (`VHFA`), i malen etter `ui/10x-lag.js`. `SND` har fått `SND.ac`, så talen spiller fra spillets egen lydkontekst (én kontekst på telefonen); har spillets lyd ikke startet, lager talen sin egen.
- **Ingenting før talen brukes:** ingen mikrofon, ingen lydnoder, ingen koder og ingen fil hentes ved oppstart (`vhfaudio` sjekker det). Mikrofonen spørres på første trykk og slippes 20 s etter siste slipp (`MIC_KEEP_MS`), så en samtale ikke spør igjen og mikrofonlyset ikke står på lenge. Bare det som sies mens knappen holdes, kodes og sendes. En sending er høyst 30 s.
- **Ikke lastet etterpå, som planen sa:** sidens innholdspolicy (CSP i `build.mjs`: bare skriptene i siden, med hash; arbeidere fra `blob:`) slipper ikke inn et skript som hentes senere, og mikrofonen og lyden må gå i siden, ikke i en arbeider. Uten et WASM-bibliotek er det heller ingenting tungt å laste. Bygget vokser 22 KB rått og 8,5 KB med gzip (0,18 % av siden; målt mot bygget før, 08.12.2026, etter rettingene fra kontrollen), ikke høyst 5 KB som «Ferdig når» sa.
- **Kodeken:** Opus på 8 kHz, 12 kbit/s med fast bitrate (`bitrateMode:'constant'`, så tale ikke gir topper over 160 byte), 60 ms per ramme, gjennom WebCodecs (`AudioEncoder`/`AudioDecoder`: Chrome og Firefox; Safari 26 har WebCodecs for lyd ifølge Apples utgivelsesnotater, men om Opus er med der, er ikke sjekket). Brukes bare når nettleseren har Opus begge veier. Ellers IMA ADPCM på 8 kHz i ren JS (32 kbit/s), som alle nettlesere kan spille av, så alle hører alle. Hvilken en sender bruker når lytterne er ulike, avgjøres i V2 (anbefaling der: reléet vet hvem som kan Opus, og ber en Opus-sender også sende ADPCM når noen på kanalen ikke kan).
- **Mikrofonen:** `getUserMedia` med ekkodemping, støydemping og automatisk nivå; høypass 300 Hz og to lavpass 3,2 kHz; en `ScriptProcessor` (en `AudioWorklet` trenger en modul policyen ikke slipper inn) samler, resampler lineært til 8 kHz og deler i rammer på 480 samples.
- **Det som høres:** båndpass 300–3000 Hz, myk klipping (tanh), sus i båndet som vokser med avstanden (0,015 + 0,32·d²), stemmen litt svakere (1 − 0,45·d²) og med fading over d = 0,6, tapte rammer over d = 0,85, og squelch-halen (et kort sus) når sendingen slutter, eller 400 ms etter siste ramme når sluttrammen aldri kom. Rammene spilles 120 ms bak (`LEAD`), i rekkefølge per sender. Opus-dekoderen i Chromium gir 48 kHz; avspillingen leser raten fra hver ramme (`vhfaudio` fant at den først ble spilt som 8 kHz).

### Rammeformatet (V2 bygger reléet mot dette)

Fra klienten: `[0] 0x56 ('V')`, `[1]` kodek (1 Opus, 2 ADPCM), `[2-3]` rammens nummer i sendingen (uint16 LE), `[4]` flagg (1 første ramme, 2 siste; den siste kan være uten lyd), `[5]` sendingens nummer (uint8). Så lyden: Opus-pakken (målt 86–130 byte), eller for ADPCM prediktor (int16 LE), stegindeks (uint8) og 240 byte. En Opus-ramme er høyst 136 byte med overskriften (målt), en ADPCM-ramme 249. Reléet legger avsenderens offentlige id (5 byte) og avstanden (1 byte, 0–255 for 0–1) foran når det sender videre; `VHFA.recv(ramme, fra, avstand)` tar dem.

### Målt (Chromium i skyøkta, falsk mikrofon med en tone på 1 kHz, lokalt ekko uten nett)

- Fra trykk til første ramme: 50–100 ms (målt over tre kjøringer; den første sendingen åpner også mikrofonen). Fra trykk til lyd i ekkoet: 170–240 ms, av det 120 ms jitterbuffer og utgangens egen forsinkelse der nettleseren oppgir den (`outputLatency`). Over nettet kommer reléets tur og retur i tillegg (anslått 20–60 ms; måles i V2).
- CPU på hovedtråden: 0,06 ms (Opus) og 0,11 ms (ADPCM, med kodingen) per blokk på 1 024 samples (21 ms lyd), altså under 1 % av én kjerne her. Opus-kodingen og -dekodingen går i nettleserens egen kodek utenfor dette tallet, og er ikke målt.
- Bitrate: 12,4 kbit/s med Opus (rammene høyst 96–136 byte med overskriften), 32 med ADPCM (249 byte; reserven holder ikke 160 byte, og den brukes bare der Opus mangler).
- Ikke målt her: en vanlig Android og en iPhone i Safari (`docs/spill-dette/207.md`).

### Den uavhengige kontrollen (08.12.2026)

Fant to feil, begge rettet og med egne sjekker i `vhfaudio` (sett røde mot koden før rettingen): et slipp og et nytt trykk mens Opus-koderen ennå tømte seg, ga den gamle sendingens rammer og sluttramme det nye nummeret (mottakeren lukket dekoderen midt i sendingen); og trykk, slipp og trykk mens mikrofonen ble spurt om, åpnet to mikrofonstrømmer der den ene aldri ble lukket. Nå har hver sending sin egen koder, sitt nummer og sin slutt, og mikrofonen spørres én gang om gangen. Også rettet etter kontrollen: en skjult side avslutter sendingen og slipper mikrofonen; 30-sekundersgrensen går på en tidtaker (ikke på lyden, som stopper når siden skjules); en stoppet lydkontekst startes igjen ved trykk, og en lukket tar kjeden og mikrofonen med seg; en sen ramme fra en tidligere sending, eller eldre enn den siste, kastes; en mottaker uten Opus kaster Opus-rammene uten feil; dekodet lyd holdes bare når testene ber om det; testpanelet sier fra når mikrofonen nektes.

### Testpanelet

Med `#vhf` i adressen (`https://test.detstorebla.no/#vhf`) står et lite panel nede til høyre: «Hold for å snakke» (72 px), avstand og kodek, og tallene. Det du sier, spilles tilbake gjennom VHF-lyden. Panelet er bare for prøving; spillerne får radioen i V3.

### Jonas' ønske til hele sporet

Jonas 08.12.2026, mens steget ble bygd: «Bare husk at vi ikke må plage brukerne med masse spørsmål og sånt. Det vi bygger må være intuitivt og rett og slett bare fungerer som det skal og er tiltenkt.» For V3 og V4 betyr det: ingen oppsett og ingen veiviser; talen virker straks spilleren har VHF og trykker; mikrofontillatelsen bare på første trykk; fødselsåret spørres bare når det ikke alt er kjent, én gang; demp og rapport med ett eller to trykk der navnet står.

## Bygd i V2 (steg 208, 08.12.2026)

- **Billetten:** `vhf_ticket()` i `supabase/migrations/20261208090000_vhf_ticket.sql` (egen hemmelighet `vhf_secret`; `rt_ticket` urørt). Svaret er `{t, send, why, until, lag}`: billetten «V1.id.send.lag.utløp.nonce.hmac», om spilleren får sende, og grunnen når hun ikke får (`guest`, `banned`, `muted` med `until`, `age`, `name`). **Valgt av økta (kan snus):** et spillernavn kreves for å sende, som i puben og lagkanalen, så de andre ser hvem som snakker.
- **Reléet:** `tools/server/vhf/server.mjs` (`dsb-vhf`, 127.0.0.1:8788, `/vhf` i Caddy). Protokollen står i hodet på fila. Opp: `V` (VHFA-rammen uendret), `P` (posisjonen én gang i sekundet, 10 byte), `C` (kanalen: 0 av, 16, 6, 72, 77, 255 lagets), `T` (ny billett). Ned: lyden binært (id 5 byte, avstand 1 byte, rammen), alt annet som korte JSON-tekster (`hi`, `ch`, `busy`, `nopos`, `nosend`, `cut`, `adpcm`, `renew`).
- **Én om gangen** innenfor 30 nm (lagkanalen hele laget), «opptatt» til den neste; en lytter mellom to lovlige sendere hører den første til den er ferdig. 30 s per sending; 1,5 s uten rammer avslutter.
- **Opus/ADPCM:** `o=1` på tilkoblingen. Reléet ber en Opus-sender om ADPCM i tillegg mens en lytter i rekkevidde ikke kan Opus, og sier fra når det ikke trengs lenger. **V3 må bygge** at `VHFA` da koder begge (samme sendingsnummer, en ramme av hver per 60 ms); en sender som bare sender ADPCM, høres av alle.
- **Avstanden** som VHFA får: 0–0,4 opp til 20 nm, 0,4–1 fra 20 til 30 nm; lagkanalen 0–0,4 uansett hvor langt. **V3 må bygge:** posisjonen (`P`) fra båten spilleren følger, én gang i sekundet, og bare fra siden som har spillet.
- **Testutgaven** snakker gjennom samme tjeneste med sin egen hemmelighet og egne kanaler; reléet lastes opp bare fra `main`. V3 kan prøves på testadressen når 208 er sluppet og `setup.sh` kjørt (`docs/spill-dette/208.md`).
- **Ny billett hvert femte minutt** på den åpne forbindelsen, lukket etter sju uten. V3 må svare på `renew` med `vhf_ticket()` og sende `T`. En billett uten sendetillatelse stopper en pågående sending straks (`nosend`).
- **Etter kontrollen:** kodekvalget følger det senderen faktisk sender (ADPCM kan bes om midt i en sending; en Opus-lytter får ADPCM bare etter 0,25 s uten Opus), samme sender må vente 3 s etter et kutt og 0,4 s etter at hun slipper, og lytterne får slutten når en sending ender uten sin egen. **V3 må vise** `busy` også for den som trykker rett etter sin egen sending. Fødselsåret er i dag koblet til samtykket til målingen; **Jonas 08.12.2026: «Eget fødselsår»** (valg A i `docs/spill-dette/208.md`): V3 lagrer fødselsåret med en egen funksjon, uten samtykke til målingen, og personvernerklæringen (V0) sier at det brukes til aldersgrensen.
- **Mikrofonen var sperret av serveren:** Caddyfile sendte `Permissions-Policy: microphone=()`. Nå `microphone=(self)`; virker når `setup.sh` er kjørt på nytt.
- **Lasten** (`tests/lasttest_vhf.mjs`, lokalt): 2 000 lyttere, 50 sendinger samtidig uten pause, 10 % uten Opus: 37 % av én kjerne (p95 43 %), 131 MB, 30,5 Mbit/s ut, p99 18 ms, ingenting tapt. Det er det verste tilfellet (alle 50 snakker hele tiden); med tale 10 % av tiden blir det rundt 1 TB ut i måneden for 2 000 samtidige.

## Bygd i V3 (steg 209, 08.12.2026)

- **Fila:** `src/js/ui/10y-vhf.js` (`VHFR`), i malen etter `ui/10y-vhf-audio.js`. Stilene står sist i `src/styles.css` («steg 209 (VHF3)»).
- **Bak et flagg til V4 og V0:** radioen, tipset i håndboka og patchnotatet finnes bare med `#vhf` i adressen (`vhfOn()`; `https://test.detstorebla.no/#vhf`). Ekkopanelet fra V1 har flyttet til `#vhfekko`. Når talen slippes for alle, blir `vhfOn()` `true` og betingelsene i håndboka og patchnotes tas bort.
- **Det som ses:** en VHF-knapp (56 px, gul radio) over telefonknappen nede til høyre. Den åpner panelet: «VHF-tale» av eller på, kanalene 16, 06, 72, 77 og «Laget» (bare i et lag), hva som skjer nå, og hvorfor man ikke kan snakke når man ikke kan (gjest, dempet til, utestengt, mangler spillernavn, fødselsåret). Uten VHF på båten spilleren følger, står det at den kjøpes i utstyrsbutikken og følger med på alle båter med styrhus. Med talen på står PTT-knappen (76 px, rund, rød, grønn mens den sender) der knappen var, og knappen blir en brikke med kanalen ved siden av; over dem en linje med «Sender på 16», navnet og båten til den som snakker (fra `PEERS`, `pos_world`; aldri haill), eller en kort melding. Når båten styres for hånd, flytter de seg opp over gasshendelen. Telefonen og kinomodus skjuler dem.
- **Av som standard, per enhet:** `localStorage['kystfiske_vhf']` holder av/på og kanalen (ingenting i lagringen). **Valgt av økta (kan snus):** per enhet, ikke i lagringen, fordi mikrofonen er enhetens.
- **Forbindelsen:** bare når talen er på, spilleren er logget inn, siden har spillet og er synlig (som `rtWant`), og båten hun følger har VHF. Da `vhf_ticket()`, `/vhf?t=…&o=1|0` (Opus begge veier etter `VHFA.caps()`), kanalen (`C`) og posisjonen (`P`, `livePose` som `rtSend`) én gang i sekundet. `renew` gir ny billett (`T`); 4001 (en annen side tok over) prøves igjen etter et minutt, 4002 straks, 1012 etter 1–10 s; uten `vhf_ticket` (404) ikke mer dette besøket, uten hemmeligheten (`vhf off`) igjen om ti minutter.
- **Svarene fra reléet** vises i linja over PTT: `busy` «Opptatt: noen snakker på kanalen. Vent til de slipper.», `cut` «30 sekunder er det lengste. Slipp og trykk igjen.», `nopos` «Finner posisjonen …», `nosend` grunnen fra den nye billetten. Et kort trykk (under 0,35 s) sier «Hold knappen inne mens du snakker.». Nektes mikrofonen, står det hvordan den slås på.
- **ADPCM i tillegg:** `VHFA.adpcm` settes av `{"t":"adpcm"}`; en Opus-sending sender da én ADPCM-ramme for hver Opus-ramme, med samme sendingsnummer og numrene fra samme teller (hver kodek i rekkefølge), og den første av hver kodek merket som første.
- **Fødselsåret** (Jonas 08.12.2026, «Eget fødselsår»): `supabase/migrations/20261208160000_vhf_alder.sql` legger til `players.talk_birth_year`, `vhf_birth_year(y)` og en ny `vhf_ticket()` med samme argumenter som leser `coalesce(birth_year, talk_birth_year)`. `tm_consent` er urørt og rører ikke den nye kolonnen: et nei til målingen sletter ikke talens år. Panelet spør bare når billetten sier `age` og ingen svar under 13 er husket på enheten, med ett felt og «Lagre». **Valgt av økta (kan snus):** året lagres bare fra 13 år og bare første gang (et år som er kjent, endres bare av admin i SQL Editor, så et barn ikke kan prøve igjen med et annet år); svar under 13 lagres ikke i databasen, bare på enheten (`kystfiske_vhf.ung`, knyttet til kontoen), og sendes av seg selv det året spilleren fyller 13.
- **Dashbordets VHF i 3D** (`paintVhf`, nå `paintVhfOn(lerret)` i `view3d/13-instruments.js`): talens kanal («L» for lagets) og en rød TX eller grønn RX over klokka mens talen er på; ellers 16 som før. `G3._debug.vhfPaint(lerret)` tegner den uten 3D for testene.
- **Testene:** `vhfui` (37 sjekker: uten flagget ingenting; med det bare knappen og ingen billett, forbindelse eller mikrofon; uten VHF stedet den kjøpes; av som standard; billetten, URL-en, kanalen og posisjonen; fødselsåret og ny billett; kanalene og lagets tapt; PTT, kort trykk og sluttrammen; ADPCM i tillegg; de fire svarene; `renew`; hvem som snakker og dashbordet med TX og RX; trykkflatene, tommelsonen og overlapp i begge formater og ved rattet; lukket ved skjult side, annen side, uten VHF og av; 4001; mot reléet lokalt med en Opus- og en ADPCM-lytter og en sender i Python), `vhfaudio` (én ny sjekk for ADPCM i tillegg, sett rød mot V1-koden) og `sqltest` «VHF-fødselsåret» (tre sjekker, sett røde uten migreringen med `SQL_VALDER=0`).
- **Den uavhengige kontrollen** (08.12.2026) fant alle fem punktene holdt, og fem svakheter, alle rettet: på en telefon på tvers (under 560 px høy) havnet PTT og panelet utenfor skjermen ved rattet (nå står PTT ved siden av gassen og panelet henger fra toppen; `vhfui` måler 844×390, sett rødt mot stilene før); et år under 13 som var skrevet feil, kunne ikke rettes (nå «Skrev du feil år?»; veien testet); svarene fra reléet ble ikke vist mens panelet var åpent (nå øverst i panelet); `vhfOn()` leste adressen hver gang, så radioen kunne fryse halvt på når innloggingen tok bort `#vhf` (nå lest én gang); død kode tatt bort.
- **Ikke prøvd her:** en ekte telefon (mikrofonen, Safari, lyden over høyttaleren), testadressen (reléet er ikke på serveren før 208 er sluppet og `setup.sh` kjørt): `docs/spill-dette/209.md`.

## Bygd i V4 (steg 210, 08.12.2026)

- **Demp, Blokker og Rapporter** (`ui/10y-vhf.js`): på linja over PTT står navnet til den som snakker, og i åtte sekunder etter, med tre knapper på 48 px (ikoner med `aria-label`); «Rapporter» viser de fire grunnene (som puben: Plaging, Stygt språk, Seksuelt, Annet) på linja, så en rapport er to trykk. I panelet står «Hørt nylig» (de fem siste som snakket) med de samme tre som ord, og «Dempet og blokkert» med «opphev». Gjester får ikke Blokker (`pub_block` tar ikke gjester), men kan rapportere.
- **Demp i lagringen** (`S.vhfMute`, høyst 100: `{id, n, at}`), som planen sa: den følger spilleren til andre enheter. Gjelder med en gang: rammene fra en dempet eller blokkert spiller kastes i `VHFR.recv` før `VHFA.recv`, spilles ikke og holdes ikke. **Blokker** er `pub_block`/`pub_blocks` (samme liste som puben og lagkanalen), hentet når forbindelsen åpnes.
- **Minnet:** `R.heard` holder rammene slik de kom fra hver av de fem siste som snakket, de siste 60 s lyd (1 000 rammer), høyst 30 minutter; aldri det spilleren selv sier (egne rammer går aldri gjennom `recv`). Talen av glemmer alt. En rapport sender klippet («VC1», så per ramme ms siden første, lengden og VHFA-rammen) som base64 og tømmer det; spilleren dempes for seg selv samtidig.
- **Migreringen** `20261208200000_vhf_rapport.sql` (bare tillegg, `migsjekk` «ok»): `vhf_reports` (klippet som `bytea`, høyst 600 000 byte, 90 dager), `vhf_mutes` (talens egen demping), `vhf_stats` (reléets tall per time og prosess, 400 dager), `vhf_report()`, `vhf_ticket()` erstattet med samme argumenter (leser også `vhf_mutes`), `vhf_stats_put()` (anon, bare signert med `vhf_secret`), `admin_vhf_reports/clip/seen/stats`, pg_cron-jobben `dsb-vhf`.
- **Terskelen:** tre ulike rapportører på et døgn (kontoer eldre enn ett døgn, ikke gjester, rapporter med lydklipp, rapporter admin ikke har sett) gir 24 timer i `vhf_mutes`. **Valgt av økta (kan snus):** kravet om kontoer eldre enn ett døgn og ikke gjester, så tre nye kontoer ikke kan dempe noen; 24 timer uansett om admin har sett (admin kan oppheve eller forlenge). Svaret har da et signert ord (`M1.<id>.<utløp>.<nonce>.<hmac>`, 60 s), som rapportørens spill sender til reléet (`M`), og reléet stopper sendingen med en gang (lytterne får slutten, senderen «nosend» og henter ny billett som sier «muted» med tiden). Uten ordet holder dempingen fra neste billett (høyst fem minutter).
- **Reléet** (`tools/server/vhf/server.mjs`): `M`, og tallene per time (sekunder tale, sendinger, aktive kanaler: en offentlig kanal i en rute på 60 km eller et lags kanal, flest tilkoblet) til databasen hvert tiende minutt og når timen snur, signert med reléets hemmelighet. Ingen id, ingen posisjon. `setup.sh` skriver `VHF_DB_URL`/`VHF_DB_KEY` (og testprosjektets) fra `src/data/cloud.json` første gang; **reléet må få `setup.sh` kjørt på nytt** for å sende tallene.
- **Adminfanen «VHF»** (`src/admin/index.html`): rapportene per spiller med hvert klipp (▶ spiller det av i nettleseren, uten VHF-skurringen: ADPCM dekodes i siden, Opus med WebCodecs), grunnene, statusen (dempet på VHF / overalt, stengt), «Sett», «Sett og opphev», «Demp 7 d / 30 d» (`admin_chat_mute`, pubens liste: puben, lagkanalen og VHF), «Steng kontoen» (`admin_ban_new`), og tallene per dag (minutter tale, sendinger, aktive kanaler, flest tilkoblet, rapporter, rapporter per 1 000 minutter).
- **Testene:** `sqltest` (fire sjekker for rapporten, terskelen, admin og slettingen/tallene, sett røde med `SQL_VRAP=0`), `vhftest` (to nye: ordet `M` og tallene til databasen), `vhfui` (åtte nye i hvert format og én mot reléet lokalt), `admintest` (fanen og avspillingen av spillets klipp).
- **Den uavhengige kontrollen** (08.12.2026) fant alle fem punktene holdt, og sju svakheter, alle rettet: grunnene på linja forsvant 8 s etter sendingen (nå til en er valgt, høyst ett minutt); en rapport uten lyd talte mot terskelen, så tre kontoer kunne dempe hvem som helst ut fra den offentlige id-en (nå teller bare rapporter med lydklipp); gjester har tak på 5 rapporter i timen (kontoer 20); `data-id` escapet i «Dempet og blokkert»; rapporten sier kanalen lyden ble hørt på; tallene tar største antall kanaler og tilkoblinger per time, ikke summen over to prosesser etter en omstart; rammer eldre enn 30 minutter går ut også for en som snakker ofte. Gemini var ikke tilgjengelig (402, kontoen tom).
- **V0:** utkastet står i `docs/spill-dette/vhf-v0.md`. **Vern for de under 18, Jonas 08.12.2026: «C: Ingen egne vern»** (A: fremmede dempet til de slår dem på, B: bare lagkanalen, ble lagt fram); de har det samme som alle.

## Status

- 08.12.2026: planen skrevet (grenen `ccr-c3c0033e-jmrt9n`). Jonas: «Vi kjører på med fullverdig PTT voice chat over VHF», og valgene samme dag (over). Fasene står i køen som steg 207 (V1), 208 (V2), 209 (V3) og 210 (V4); V0 er Jonas'. Startmeldingen for 207: `docs/planer/start/207.md`.
- 08.12.2026: V1 (steg 207) bygd og testet (`vhfaudio`, 18 sjekker), se «Bygd i V1». Startmeldingen for 208: `docs/planer/start/208.md`.
- 08.12.2026: V2 (steg 208) bygd og testet (`vhftest` 12, `sqltest` «VHF-billetten» 2, `rt-roll-test.sh`, lasttesten), se «Bygd i V2»; PR til Jonas (`hoy`). Det bare Jonas gjør: `docs/spill-dette/208.md`. Startmeldingen for 209: `docs/planer/start/209.md`.
- 08.12.2026: V3 (steg 209) bygd og testet (`vhfui`, `vhfaudio`, `sqltest` «VHF-fødselsåret»), se «Bygd i V3»; PR til Jonas (`hoy`, ny migrering), sammen med 208 til PR #450 er flettet. Det bare Jonas gjør: `docs/spill-dette/209.md`. Startmeldingen for 210: `docs/planer/start/210.md`.
- 08.12.2026: V4 (steg 210) bygd og testet, se «Bygd i V4»; PR til Jonas (`hoy`), med 208 og 209 i seg til #450 og #453 er flettet. Det bare Jonas gjør: `docs/spill-dette/210.md` og V0 i `docs/spill-dette/vhf-v0.md`.
- 10.12.2026: **slått på for alle** (Jonas: «Slå på VHF-talen for alle nå»). `vhfOn()` er `true`; patchnotatet står øverst (`vhftale-101226`); håndbokas tips uten vilkår; panelet lenker til personvernerklæringen. V0: «VHF-tale» i `src/legal/personvern.html` (`#vhf`, med kortet øverst, «Kort fortalt», Hetzner og «Barn») og et avsnitt i vilkårene § 5 (`#vhf`), skrevet av økta fra utkastet; PR til Jonas (`hoy`). Ikke gjort: DPIA-en (Jonas), og sjekken av digitaltjenesteloven og Datatilsynets liste. Aldersgrensen for sosiale medier var ikke vedtatt 10.12.2026 (proposisjon varslet, tidligst i kraft 2027).
- 10.12.2026, etter kontrollen: **bare kontoer fra 13 år lytter eller snakker** (Jonas: «Bare 13+ med konto»); gjester og de under 13 får ingen forbindelse (sperren er i klienten, se `skyen-og-felles-verden.md`). Teksten i personvernerklæringen og vilkårene rettet etter koden (klippet, 30 minutter, IP-adressen, fødselsåret fra samtykket, sletting). `vhfaudio` grønn igjen (ekkopanelets `#vhfEkPtt`).
- 10.12.2026: **dual-watch og volumbryter** (steg 211; Jonas: «dual-watch der man lytter på feks lag-kanalen mens man også lytter på kanal 16», «Fritt valg», «16 går foran», «Vi trenger også volumbryter»), og radioen skjult i kartplotteren (sluppet samme dag). Detaljene: «VHF-tale: dual-watch og volumbryter» i `docs/systemer/skyen-og-felles-verden.md`. Reléet med `W` går ut først med et slipp; til da er dual-watch skjult i spillet.
- 10.12.2026 kl. 21: sluppet (`81fb2fb7`, appen `1e54385e82f8`): volumbryteren er ute hos spillerne. Det nye reléet ble lastet opp, men serveren byttet det ikke inn (ingen status for `49f3df0cb566bee5` på fire minutter, steget «Upload the VHF talk relay» rødt); talen går på det gamle reléet, og dual-watch er skjult til det nye svarer. Det Jonas gjør på serveren: `docs/spill-dette/211.md`.
