# Fiskarlag 2, FL8: fadder og verving (steg 206)

Plan 08.12.2026, Jonas' økt. **Status: bygd 08.12.2026 (steg 206), PR mot arbeidsgrenen; systemet står i «Fiskarlag 2: fadder og verving» i `docs/systemer/skyen-og-felles-verden.md`.** Hovedplanen: `fiskarlag-2.md` (FL8). Startmeldingen: `start/206.md`. Bygger på FL7 («Be laget», `fiskarlag-2-be-laget.md`): hovedboka `lag2_help_ledger` og hentingen i to steg.

## Jonas' valg (08.12.2026, spørsmålsverktøyet)

1. **Dryppet: «Heder og ukepoeng».** Ingen kroner og ingen haill. Den som verver og fadderen får merke og poeng i trinnet for lagets uke.
2. **Lenka: «Alle deler, modus styrer».** Alle medlemmer kan dele lenka. Åpent lag: rett inn. Lag med søknad: lenka blir en søknad, men rett inn når den som delte, er formann eller i styret. Lukket lag: bare lenker fra formannen eller styret slipper inn.
3. **Innsynet: «Bare haker, med beskjed».** Fadderen ser hvilke milepæler i «Første uke på sjøen» lærlingen har tatt (ingen tall, kroner eller posisjon). Lærlingen får beskjed når hun får fadder, ingenting sendes før beskjeden er vist, og hun kan slå det av.

## Det som bygges

- **Lenka** `?lag=<kode>`: én kode per medlem og lag (`lag2_lenke`). Koden holdes på enheten (`dsb_lag`) gjennom første tur og registreringen, og leveres med `lag2_lenke_claim` når spilleren er registrert og ikke i første tur. Svaret er det `lag2_join` gir, pluss `unknown`, `self` og `gone` (den som delte, er ikke lenger i laget).
- **Vervegaven:** 5 poeng i trinnet for lagets uke når den nye er i laget og har en levering på kontoen (serveren leser `landings`), bare for kontoer yngre enn 14 døgn, én gang per konto. Høyst fem i uka per spiller; den sjette merkes `over` og gir ingenting. Merket «Verver» (bare heder).
- **Fadder:** et medlem med ti års fartstid (serveren leser `players.fs`) slår på «Jeg tar imot lærlinger». En ny konto (under 14 døgn) som er i laget, får en fadder: den som vervet henne om hun tar imot lærlinger, ellers fadderen med færrest lærlinger (høyst tre om gangen).
- **Milepælene:** lærlingens spill sender hvilke milepæler som er tatt (`lag2_laer_put`). Når alle sju i et kapittel er med, og serveren selv ser en levering for kapittel 1, skrives én hendelse per lærling og kapittel: fadderen får merket «Læremester i laget» (bare heder) og 5 poeng i ukas trinn, høyst tre slike i uka.
- **Første is og agn:** fadderen gir 200 kg is og 20 kg agn fra eget lager, én gang per lærling, skrevet i hovedboka til «Be laget» og hentet i to steg. Takene i «Be laget» gjelder (ti gaver i døgnet fra én, 4 000 kr i døgnet til én).
- **Taket for laget:** verving og fadder gir til sammen høyst 100 poeng i uka per lag.

## Det som er antatt eller svakt

- Poengene i ukas trinn gir medlemmer med 100 egne poeng timer av båtens inntjening. To kontoer hos samme person kan lage poeng, innenfor takene: 25 i uka per verver, 15 per fadder, 100 per lag (trinn 1 er 300 poeng).
- Merket het «Læremester» i planen, men det navnet er alt brukt for lærlinger fra eget dekk (`laer`). Det nye heter «Læremester i laget».
- Personvernteksten nevner ikke at fadderen ser hakene: `docs/spill-dette/206.md`.

## Planen gjør ikke

Ingen kroner, haill eller noe kjøpt flyttes. Den gamle vervelenka (`?verv=`, takk-haill) er urørt.
