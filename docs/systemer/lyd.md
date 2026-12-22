# Lyd

> Flyttet ordrett fra `docs/OVERLEVERING.md` 26.10.2026 (`docs/utviklingsplan.md`, fase A). Tallene i overskriftene er de gamle kapittelnumrene; `docs/systemer/gamle-numre.md` viser hvor hvert nummer havnet. Nytt skrives inn her, under det systemet det gjelder.

## 5.25 Lyd (03.10.2026)

- **Fil og oppstart:** `ui/10e-sound.js` (`SND`). Lyden lages i nettleseren med Web Audio uten opptak, og starter ved første trykk.
- **Lagene** følges hvert 100. ms:
  - Motoren følger turtallet fra farten. En påhengsmotor går høyt, en diesel lavt og dunkende. Den går på tomgang når båten ligger stille på sjøen, og er av i havn.
  - Skvulp og vasking langs skroget øker med fart og sjø, og det kommer smell i skroget.
  - Vind, regn og snø.
  - Måker, ofte når det sløyes.
  - I havna: kranens sus og truckens ryggepip mens fangsten landes, pumpa ved bunkring og isrenna.
  - Haleren i hydraulikk mens det hales, og snella ved jukse.
  - Brovaktsalarmen.
- **Hvor lyden kommer fra** (Jonas 03.10.2026): i 3D er øret kameraet (`G3.ear`, fra siste bilde som ble tegnet).
  - Det som har en plass, dempes med avstanden: `(ref / d)^0.9` fra `ref` meter (`SNDREF`).
    - Egen båt (`G3.sndSrc`): motor 12 m, skvulp 10 m, haler 5 m, snelle 4 m og smell 8 m. Måkene er 8–38 m rundt båten (12 m).
    - Mottaket der båten ligger: kran 18 m, truck 20 m og isrenne 15 m.
    - Pumpa: 6 m.
    - De tre nærmeste NPC-båtene innen 2,5 km (12 m, Kystpilen og ferja 30 m): en lav diesel hver, sterkere i fart.
  - Lyden blir mattere langt unna, fordi lavpasset går ned til 35 %.
  - Den panoreres mot venstre eller høyre etter vinkelen fra kameraet (`StereoPannerNode`).
  - Vind, regn og havet rundt deg dempes ikke. Brovaktsalarmen går aldri under halv styrke.
  - I 2D-kartet er øret om bord som før, og ingen NPC-motorer høres.
  - Med kameraet 21 m bak båten er motoren 62 % av full styrke, og 300 m unna 5,5 % (målt i 3D).
- **Innstillinger:** en glidebryter 0–100 % for all lyd (`S.settings.vol`; 0 er av, `S.settings.sound` false). I 2D er lyden 60 % av styrken.
- **Hver for seg** (Magnus 13.12.2026, egen tilbakemelding: «separate audio sliders for more of the game's sounds, 1-100 %»): under hovedvolumet har hver gruppe sin buss mellom lydene og `master` (`SNDMIX`), med andelen i `S.settings.mix` (0–1, 1 når den mangler), og en glidebryter i Innstillinger → Lyd (`innstLyd`, `mixSet` i `ui/phone/05-rigg-innst-admin.js`). Bussene settes hvert tick (`LV.mix_<gruppe>`, `SND.mixGain()` for testene).
  - `eng` Motoren: egen motor og semidieselens dunk.
  - `nat` Sjø og vær: sjøen, skvulp, smell, slaget, vind, regn, måkene, og naustets egen buss (`RB`, ovnen, taket, drypp og knirk).
  - `work` Arbeid og havn: haler, snelle, kran, truck, isrenne, pumpe, napp på jukselina, kassa og myntene.
  - `npc` Andre båter og fly: motorene, og fløytene og klokkene til de andre fartøyene (`sigTick`, `LV.sigGrp`), så alarmene ikke skrus ned med dem (kontrollen 13.12.2026).
  - `sig` Signaler og alarmer: egen fløyte og klokke, hornet, brovakts-, anker- og MOB-alarmen. Brovaktsalarmens «aldri under halv styrke» gjelder avstanden; står gruppa på 0, er den stille, fordi spilleren valgte det.
  - Utenfor gruppene: papirlyden til fars brev (`ui/08b-letter.js`, egen kontekst) følger bare hovedvolumet; den er en lyd i grensesnittet, ikke i verden.
- `soundtest.py` sjekker lagene, avstanden, panoreringen, alarmgulvet og NPC-motorene (med `SND.testEar`/`testSrc`), ikke hvordan det låter.
- **Semidieselen** (trebåten, 05.10.2026): se 5.13. Nivået `LV.eng` er styrken på dunkene, som blir litt kraftigere når gassen er oppe.
- **Musikken** (Jonas 05.10.2026: «rolig ambient instrumentaler som svak stemning i bakgrunnen. Må kunne skrus av i innstillinger»):
  - Den lages mens den spiller (`musTick` i `SND`): myke flater (tre oscillatorer per tone gjennom et lavpass) i langsomme akkorder i D, dorisk om dagen og eolisk om natta, over en lav grunntone. Hver akkord varer 19–25 s og glir over i den neste.
  - Nå og da kommer en kort frase på en myk klokke (en til tre toner fra akkorden, en eller to oktaver opp), gjennom et langt ekko og et rom (en konvolver med fire sekunder støy som dør ut).
  - Mørkere om natta (lavere lavpass) og i dårlig vær, og sjeldnere klokker i storm.
  - Den har egen vei ut (ikke `master`), så den spiller også når lydeffektene er av. Styrken er `S.settings.music` (0–1 fra en glidebryter 0–100 % siden 13.12.2026; 0,35 er standard; 100 % gir 0,2 ut, 1,67 ganger den gamle «Sterkere»; før knappene Av, Svak 0,2, Normal 0,35 og Sterkere 0,6), og ganget med 0,2 er den aldri høy.
  - Ingen filer eller lisenser. `soundtest.py` sjekker at den spiller med egen styrke og blir stille med Av.

## 5.25b Lydsignalene på sjøen (Ø11.2, 06.11.2026)

Sjøveisreglene regel 32–35 og vedlegg III, lest ordrett på Lovdata 06.11.2026. Reglene for når et signal gis, står i `docs/systemer/sjofart-og-lover.md` (4.4); her står hvordan det låter.

- **Køen:** `core/05e-sjovei.js` legger signalene i `SJV.sig` (mønsteret, hvor i rammen, fartøyets lengde, egen båt eller ikke), og `sigTick` i `SND.tick` spiller dem. Et signal som er eldre enn 8 sekunder (lyden startet sent, siden var skjult), spilles ikke. Med lyden av tømmes køen.
- **Mønstrene** (`SND.blasts(pat, {k, L, pan, lp})`, gir tiden i sekunder): `S` kort støt 1 s (32 b «om lag et sekunds varighet»), `L` langt 4,5 s (32 c «fra fire til seks sekunders varighet»), 1 s mellom støtene og 2 s mellom to lange (35 b «om lag 2 sekunders mellomrom»), og `bell`: klokka ringt hurtig i 5 s (35 g), et slag hvert femte sekund med tre deltoner fra en skipsklokke (620 Hz).
- **Fløyta** (`blast`): to sagtenner med en ters mellom gjennom et lavpass, med tonen etter lengden (`SND.hornHz`, vedlegg III 1 b): 420 Hz under 20 m, 300 Hz til 75 m, 190 Hz til 200 m, 110 Hz over. Hornet til tutingen (`SND.horn`, `ui/10n-hail.js`) er ett støt på 1,5 s med tonen til din egen båt; før var det 147 og 220 Hz for alle, som et stort skip.
- **Hvor det høres fra:** som de andre lydene, `(ref / d)^0,9` med lavpasset og panoreringen fra `at`. `ref` er 3,6 % av hørevidden i vedlegg III 1 c (0,5 mil under 20 m: 33 m; 1 mil: 67 m; 1,5 mil: 100 m), så fløyta er en hvisken ved grensa og under 0,03 ikke spilt. En båt på 10 m 400 m unna gir 0,11, kystruteskipet 2 km unna 0,07. I 3D er øret kameraet og egen båt `G3.sndSrc().boat`; i kartet er øret om bord og ser forover (en båt øst for deg når du går nordover høres til høyre). Egen båt spilles på 0,85, så tåkesignalet hennes hvert 110. spillsekund ikke tar over.
- **Et øre som ikke er et tall** (et kamera gått NaN) høres nå om bord, og `set` og `place` hopper over et tall som ikke er endelig (backloggen 10.1, rettet i Ø11.2).
- `soundtest.py` sjekker tonen etter lengden, lengden på mønstrene, egen båt for fullt, en båt på 10 m 400 m unna svakt og til høyre, ingen 2 km unna men kystruteskipet der, at et gammelt signal ikke spilles, hornvifta, og øret som er NaN; ikke hvordan det låter.

## VHF-tale, lyden (steg 207, VHF1, 08.12.2026)

Jonas 08.12.2026: «Vi kjører på med fullverdig PTT voice chat over VHF». Planen og alt om kodeken, rammeformatet og målingene: `docs/planer/vhf-tale.md` («Bygd i V1»).

- **Fil:** `ui/10y-vhf-audio.js` (`VHFA`). Spiller fra spillets kontekst (`SND.ac`), med egen vei ut (ikke `master`), så talen høres også når lydeffektene er av. Styrken styres av glidebryteren i radiopanelet (steg 211, 0–100, 70 er 0,9 som før, per enhet i `kystfiske_vhf`), og samme verdi har en glidebryter i Innstillinger → Lyd (`VHFR.vol`, 13.12.2026); begge steg 1 %.
- **V3 (steg 209):** `VHFA.adpcm` (satt av radioen, `ui/10y-vhf.js`, når reléet ber om det) får en Opus-sending til å sende én ADPCM-ramme i tillegg per 60 ms, med samme sendingsnummer. Ekkopanelet heter nå `#vhfekko`; `#vhf` er radioen i spillet.
- **Av til den brukes:** ingen mikrofon, ingen noder og ingen koder før knappen trykkes første gang. Mikrofonen slippes 20 s etter siste sending.
- **Lyden:** båndpass 300–3000 Hz, myk klipping, sus etter avstanden, fading og brudd mot kanten av rekkevidden, squelch-hale.
- **Test:** `vhfaudio.py` (LITE): ingenting laget etter oppstarten, ADPCM og Opus fram og tilbake, båndpasset og suset rendret uten høyttaler, mikrofonen (Chromiums falske mikrofon med en tone) gjennom hele kjeden og ekkoet, ingen sending etter slipp, slipp før mikrofonen er klar, mikrofonen sluppet etter 20 s, testpanelets knapp, og det kontrollen fant: slipp og nytt trykk med en gang, dobbelt trykk mens mikrofonen spørres, skjult side, nektet mikrofon. Ikke hvordan det låter.

## Jul på kysten (steg 277, 22.12.2026)

- `julaSounds` i `ui/10e-sound.js`: to kirkeklokker vekselvis (`KIRKE`) julaften kl. 17.00–17.05 når det ligger en kirke innen 4 km i 3D-verdenen, og bjellene på seletøyet (`BJELLE`) når sleden er innen 9 km. Begge høres fra stedet de er (`SNDREF.kirke`, `SNDREF.jul`), gjennom «nat»-kanalen.
- Stedene kommer fra 3D-bildet gjennom `JULA.snd` (`drawJula`), så lydene høres bare i 3D. 24.–26. desember er regnlyden av, for nedbøren ses som snø.
