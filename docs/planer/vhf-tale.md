# VHF-tale: push-to-talk mellom spillerne

Status: **valgene er tatt (08.12.2026), stegene 207–210 står i køen.** Ingenting er bygd.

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

- **Server:** egen prosess på CPX32-en vi har; ingen ny maskin i starten. Med push-to-talk går det ut rundt 16 kbit/s per lytter mens noen snakker: 1 000 samtidige med tale 10 % av tiden er rundt 0,5 TB i måneden, 5 000 med 30 % rundt 8 TB. Hetzner har trafikk inkludert (antatt 20 TB i EU-lokasjonene, ikke sjekket).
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

## Status

- 08.12.2026: planen skrevet (grenen `ccr-c3c0033e-jmrt9n`). Jonas: «Vi kjører på med fullverdig PTT voice chat over VHF», og valgene samme dag (over). Fasene står i køen som steg 207 (V1), 208 (V2), 209 (V3) og 210 (V4); V0 er Jonas'. Startmeldingen for 207: `docs/planer/start/207.md`.
