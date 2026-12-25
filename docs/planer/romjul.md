# Romjula 2026: kalenderen, Startpakken og juleutgaven (plan 21.12.2026)

Status: **steg 270** (kalenderen, Startpakken og juleutgaven; PR #917) og **steg 271** (juleflagget; PR #929) er flettet inn i arbeidsgrenen 22.12.2026 med Jonas' ja og står på testadressen. De er ikke sluppet: `shop-checkout` er ute i produksjon (versjon 36, 22.12.2026), og slippet venter på «slipp nå» fra Jonas (kalenderen starter 24.12, og juleflagget må være ute senest 28.12.2026). Romjulskampen og Kystens julepost er samlet i steg 273 ([PR #934](https://github.com/Grubleriet-AS/FishyBusiness-/pull/934)). Slik det ble bygd: «Romjula 2026» i `docs/systemer/haill-pub-og-bonus.md`.

## Hva Jonas ba om

Jonas 21.12.2026: «Jeg ønsker å prøve å øke inntjeningen og salg i spillet gjennom julen med noen tilbudskampanjer», og «vi må bruke all tilgjengelig kunnskap om salg og psykologi for å trigge og stimulere til salg». Planen er lagt av Jonas, Claude Code og Codex sammen samme dag, over fem runder. Målet Jonas satte, er opp til 50 % mer per døgn; anslaget for tiltakene i spillet er 15–25 %, og resten må komme fra nye spillere.

## Tallene (produksjonen, lest 21.12.2026; bare summer)

| | |
|---|---|
| Salg 14.–20.12 | 52 548 kr etter refusjoner, 7 507 kr per døgn (uka før: 5 834 kr) |
| 50 % mer | 3 753 kr mer per døgn |
| Kjøpere siste 14 døgn | 236, rundt 60 per dag |
| Konsentrasjon | 27 kjøpere over 1 000 kr på 14 døgn står for halvparten; 82 over 300 kr for 83 % |
| Nye kjøpere | 87 uka 7.–13.12, 65 uka 14.–20.12; de som betalte første gang siste 14 døgn, står for 55 % av salget |
| Første kjøp | verftet «Ferdig nå» 63 og hoppet 42 av 152 (69 %) |
| Første betaling | av 236 som prøvde 7.–20.12: 80 betalte med en gang, 49 senere, 107 aldri |
| Målgruppa for Startpakken | rundt 440 aktive kontoer som aldri har betalt (299 har aldri prøvd, 137 har prøvd uten å fullføre) |
| Fiskarlagene | 86,8 % av salget 14.–20.12 kom fra spillere som var i laget sitt da de kjøpte; 27 % av aktive i lag kjøpte den uka, 4 % av aktive utenfor lag |
| Bølgen 2.–8.12 | 10 236 nye spillere, 304 sett siste sju døgn; rundt 130 nye om dagen nå |

**Lærdommen fra Black Week** (`svart-fredag.md`, avlest 21.12.2026): pakken til 499 kr solgte tre. Gaven (Turbotrim 2 timer) gikk til 446 kontoer, 324 brukte den, og 26 av de 369 som aldri hadde betalt, kjøpte noe innen sju døgn (7 %; ingen kontrollgruppe). Sist uke brukte bare seks spillere 899 kr eller mer på boostere, så en større pakke er ikke med.

## Det som bygges

### Romjulskalenderen (steg 270)

- **Tida:** torsdag 24.12.2026 til og med fredag 1.1.2027, norsk tid. Ni luker. En luke kan bare åpnes på sin egen dato; serveren avgjør datoen (`(now() at time zone 'Europe/Oslo')::date`).
- **Gavene** gis av serveren som leveringer uten kjøp (`grants` med `comp`, slik Black Week-gaven ble gitt), så kvitteringsvinduet sier «En gave fra Det Store Blå»:

  | Dato | Gave |
  |---|---|
  | 24.12, 28.12, 1.1 | Turbotrim 2 timer (`trim_2`) |
  | 25.12, 31.12 | 1 haill |
  | 26.12, 30.12 | Skippertak 2 timer (`skip_2`) |
  | 27.12 | «Ferdig nå» på verftet (`verft_na`) |
  | 29.12 | Flaggene i Malerverkstedet (`des_flagg`, som eie i `entitlements`) |

  Butikkverdien for den som åpner alle, er 261 kr. Bare én «Ferdig nå», fordi det er det vanligste første kjøpet (Codex 21.12.2026). Ingen spillkroner: serveren kontrollerer regnskapet i lagringene (`save-audit`), og en pengegave utenfra er en risiko. `des_flagg` er solgt én gang i alt, så gaven koster ingenting i salg.
- **Hvor:** et vindu én gang per dato når spillet åpnes (det venter på andre vinduer, slik `shopThanks` gjør), og et kort øverst i Kaiboden med alle ni lukene. Kaiboden-knappen har gullprikken til dagens luke er åpnet.
- **Dagens utfordring:** én linje tekst per luke, frivillig; gaven henger ikke på den. Tekstene peker bare på noe som finnes den dagen. Codex bytter tekstene for de siste lukene når Romjulskampen og juleposten er ute.
- **Gjester** ser kalenderen og må lage konto for å åpne en luke (som Black Week-gaven; haill til gjester kunne høstes med nye gjestekontoer).
- **Seks åpnede luker** gir juleflagget (steg 271). Steg 270 lagrer hvilke luker kontoen har åpnet, så steg 271 kan gi flagget til dem som alt har seks.
- **Etter 1.1** forsvinner kalenderen av seg selv, og serveren åpner ingen luker.

### Startpakken (steg 270)

- **Innholdet:** Turbotrim 8 timer, Skippertak 8 timer, 2 haill og én «Ferdig nå». **49 kr.** Delene koster 255 kr den billigste veien butikken selger dem (79 + 79 + 78 + 19), så kortet sier «Koster ellers: 255 kr» og «Spar 81 %», regnet med `packWorth` (som må ta med «Ferdig nå»).
- **Hvem:** en konto uten et gjennomført kjøp. Serveren nekter alle andre (`shop_quote`). Kortet sier «Tilbud på første kjøp, én gang per konto».
- **Varigheten** (valg 2 A): fast, uten sluttdato. Da er det ingen dato å holde, og varen slås av med `active = false`.
- **Hvor:** øverst i Kaiboden; på verftet ved siden av «Ferdig nå» til 19 kr (pakken gjør jobben ferdig med en gang, fordi ferdigstillingen er med); ved hoppet bare som en diskret linje under hoppknappen, med klar tekst om at pakken ikke inneholder hoppet. Samtykkelinja (`shopFine`) står under hver ny kjøpsknapp.
- **«Ferdig nå» til gode** finnes fra før (`shopYard`, `S.yardCredit`, `S.yardSrv`, punkt 5 i `srvApply`); leveringen gjennom en pakke må testes.

### Juleutgaven av Sjøværspakken (steg 270)

- **Egen vare** (`pakke_jul`), 249 kr: Turbotrim 24 timer, Skippertak 24 timer og 5 haill. Selges til og med fredag 1.1.2027 (`until` 2027-01-01T23:00:00Z, likt i spillet og i produktraden). Et kjøp startet før slutten og betalt etter leveres (`shop_paid` leser innholdet ved betalingen).
- **Kortet** er det vanlige kortet pluss bonusen (Codex og Claude Code 21.12.2026): standardinnholdet med «Spar 43 %» og «Koster ellers: 436 kr» regnet på fire haill som i dag, og en egen linje «+1 haill i julegave, til og med 1.1». Ikke «Spar 48 %»: den vanlige pakken pluss ett haill koster 288 kr.
- **Den vanlige Sjøværspakken** skjules i spillet mens juleutgaven selges, og er tilbake 2.1. Produktraden står urørt, så en side som sto åpen over slippet, kan fortsatt kjøpe den.
- **Eget julebilde** på kortet (ett `generate_game_asset`).

### Juleflagget (steg 271, egen PR)

- **Valg 1 A:** et juleflagg i vimpelform i Malerverkstedet, gratis for den som har åpnet seks luker, og synlig for andre. Vimplene på masta ble tatt bort 09.11.2026, så dette er et flagg (`FLAGS` i `vessel3d.js`), ikke en vimpel på masta.
- **Slik det ble bygd (22.12.2026):** utløseren `jul_flagg` på `jul_luker` gir raden i `entitlements` ved den sjette luka, og migreringen gir den til dem som alt har seks (`supabase/migrations/20261222100000_juleflagg.sql`); `pos_put` slipper `f:JUL` gjennom for den som eier `des_julflagg`. Flagget er vunnet, ikke solgt (`active = false`, `COSWON`), har bare sin egen form, og flaggpakken gir det ikke. **Utseendet ble byttet samme dag:** Jonas 22.12.2026: «Jeg hater den julevimpelen du har laget, den ser ikke noe jul ut. Hva med å heller lage et flagg som er formet som en nisse som henger med bare hendene i flaggstang og flagrer i vinden? … Flagget kan ikke være firkantig da, det må liksom være en utklipt nisse». Vimpelen er borte, og juleflagget er en utklipt nisse («Nissen i flaggstanga» i `docs/systemer/baater.md`). Valgene økta tok, som kan gjøres om: de som ikke har vunnet det, ser det merket «ikke vunnet» i Malerverkstedet bare mens kalenderen går; kalenderkortet sier ingenting om flagget til den som ikke lenger kan nå seks; beskjeden «Juleflagget er ditt» kommer når den sjette luka åpnes (den som alt eier flagget, ser det på kalenderkortet og i Malerverkstedet). Etter Codex' gjennomgang 22.12.2026 lagres ingenting om flagget hos spilleren: eierskapet er kontoens rad på serveren. Alt står i «Romjula 2026» i `docs/systemer/haill-pub-og-bonus.md` og «Det de andre ser» i `docs/systemer/baater.md`.
- **Egen PR** fordi serverfunksjonen som tar imot alle båtposisjoner (`pos_put`), må slippe flagget gjennom for den som eier det. Ingen kan ha seks luker før 29.12, så slippet 23.12 avhenger ikke av den. Den må være ute senest 28.12.

## Det som ikke er med

Push og e-post om tilbudene (ingen e-postutsending finnes, og push med tilbud krever samtykke vi ikke har samlet inn), klokke som teller ned (datoen står i ord), antall kjøpere, en større pakke, prisavslag på det som selges i dag, og en kontrollgruppe (for få kjøp til å lese noe av). Ingenting viser andre at en spiller har kjøpt boostere.

## Lov

- Sluttdatoene holder for alle, og ingenting heter «siste sjanse» (svartelisten nr. 7; `docs/salg-og-lov/README.md`).
- «Spar X %» regnes mot priser som gjelder i butikken samtidig, den billigste veien (markedsføringsloven § 7; `packWorth`).
- Vilkåret for Startpakken står på kortet før kjøpet.
- Samtykkelinja for angreretten står under hver kjøpsknapp (angrerettloven § 22 n; `shopFine`).
- Ingen direkte kjøpsoppfordring til barn (markedsføringsloven § 20): kalenderen er gratis og nevner ikke kjøp.

## Arbeidsdelingen

| Hvem | Hva |
|---|---|
| Claude Code | Steg 270 (kalenderen, Startpakken, juleutgaven) og steg 271 (juleflagget); kontroll av Codex' PR-er |
| Codex | Romjulskampen først: laguka 28.12 kl. 06 til 3.1 kl. 20 med et juletrinn på 200 poeng (71 av 110 lag nådde det sist uke). Så Kystens julepost i enkel utgave: julevarer og juletekst på fraktoppdragene som finnes. Kontroll av Claude Codes PR-er, og målingen |
| Jonas | Fletter PR-ene og sier «slipp nå» (23.12 og rundt 27.12), videoene med `?fra=`-lenker, og purringen til Stripe om Vipps |

Codex bygger ikke i `src/js/` før steg 270 er flettet. Romjulskampen går foran juleposten fordi den har fast start. Juleposten: bonusen på 20 % har et tak på tre oppdrag per døgn og sjekkes mot jukskontrollen av spillpenger før den slås på, ellers vanlig betaling; og julepostturer kan gi lagene noen julepoeng (tak per dag, bare mot julebelønningen) hvis tida holder.

## Måling

Leses i `purchases`, `grants` og hendelsene, bare summer, 27.12 og 4.1: åpnede luker per dag og hvor mange som åpner seks; kjøp av Startpakken og hvor mange av kjøperne som kjøper noe mer innen sju døgn; juleutgaven per døgn mot 7 Sjøværspakker per døgn uka 14.–20.12; salget per døgn mot 7 507 kr; nye kjøpere per døgn mot 9; og om salget faller uka etter 1.1.

## Usikkert

- Anslagene er regneeksempler. Det finnes ingen tidligere julekampanje å måle mot.
- En som kjøper Startpakken til 49 kr, kan bruke mindre videre enn dagens førstegangskjøper (rundt 200 kr første uke).
- ~~To åpne betalingsvinduer kan gi to Startpakker til samme konto.~~ Rettet 21.12.2026 (Jonas, etter Codex' funn): én Startpakke per konto er håndhevet på serveren, og to enheter får samme betalingsvindu («Startpakken» i `docs/systemer/haill-pub-og-bonus.md`). Det som står igjen som antakelse, er Stripes eget ord: et vindu som er fullført eller utløpt, tar ikke imot en betaling til (`docs.stripe.com/api/checkout/sessions/object`, lest 21.12.2026). Gjenbruket av vinduet er prøvd mot en liksom-Stripe, ikke mot Stripes testmodus.
- Stripe-tallene (betalingsmåtene, gebyrene) er lest av Codex, ikke av Claude Code. Vipps står som utilgjengelig i Stripe.
- Ikke prøvd på iPhone.


## Steg 273 – 22.12.2026

Jonas ga klarsignal med «Kjør på». [PR #934](https://github.com/Grubleriet-AS/FishyBusiness-/pull/934) samler to visninger og frivillige forslag i lukene 28.12, 30.12 og 1.1. Gaver og kjøp er uendret.

- **Kystens julepost** følger kalenderen 24.12–1.1. Ett vanlig fraktoppdrag får julelast når tavla har en egnet tur. Spilleren kan seile hele veien. Aktiv frakt beholder avtalt betaling og frist etter stenging. Ingen 20 % bonus eller ekstra lagpoeng i denne utgaven.
- **Romjulskampen** følger laguka 28.12 kl. 06–3.1 kl. 20 norsk tid. Ved 200 poeng får «Lagets uke» et midlertidig julemotiv. Vanlige trinn står fast.
- **Måling** følger julemerkede tavler, turer tatt, levert og avbrutt. Sammenlign hoppinntekter per aktiv spiller og per frakttur med ordinær frakt av samme lengde. Et kjøp underveis kan også ha andre årsaker. Skill tiden før og etter faktisk slipp.
- **Slipp** kan tas etter kontroll og fletting. Ingen ny migrering eller serverfunksjon for steg 273. Tidene er faste og følger norsk vintertid. Ved slipp etter 24.12 vises julepost først fra slippet.
