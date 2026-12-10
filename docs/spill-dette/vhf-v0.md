# VHF-tale V0: utkast til personvern, aldersgrense og DPIA (Jonas)

**10.12.2026: talen er slått på for alle** (Jonas). Økta skrev teksten i `src/legal/personvern.html` («VHF-tale», `#vhf`) og vilkårene § 5 (`#vhf`) fra forslaget under; les den i PR-en. Igjen av «Det du gjør»: punkt 2 (digitaltjenesteloven; aldersgrensen for sosiale medier var ikke vedtatt 10.12.2026), 3 og 4 (DPIA-en).

Skrevet av økta for steg 210 (V4), 08.12.2026. **Dette er et utkast; teksten i `src/legal/` er din.** Ingenting av talen slippes til spillerne før V0 er klar (`docs/planer/vhf-tale.md`). Når du har skrevet teksten og sagt ja til vernene under, kan talen slås på for alle: `vhfOn()` i `ui/10y-vhf.js` blir `true`, og betingelsene i håndboka (`ui/07c-handbook.js`) og patchnotes (`ui/phone/07-patch.js`) tas bort.

## Hva som faktisk behandles (slik det er bygd i V1–V4)

| Hva | Hvor | Hvor lenge | Grunnlag (forslag) |
|---|---|---|---|
| **Talen** (lyden mens PTT holdes) | Går fra spillerens telefon gjennom talereléet (`dsb-vhf`, Hetzner, Tyskland/Finland etter maskinen) til dem som lytter på samme kanal innen rekkevidde | **Lagres ikke** på serveren: ingen lyd, ingen logg over hvem som snakket med hvem (`tools/server/vhf/server.mjs`) | Avtalen (GDPR art. 6 nr. 1 b): tjenesten spilleren slår på selv |
| **Det som er hørt** de siste 60 sekundene fra hver av de fem siste som snakket | Bare i minnet på lytterens telefon | Høyst 30 minutter, borte når siden lukkes eller talen slås av | Ingen behandling hos oss før en rapport |
| **Lydklippet ved rapport** (de siste 60 s lytteren hørte fra den rapporterte) | Supabase (EU), tabellen `vhf_reports`, bare admin leser | **90 dager**, så slettes det av seg selv (`dsb-vhf` i pg_cron) | Berettiget interesse (art. 6 nr. 1 f): å holde talen trygg og avgjøre rapporter. Den rapporterte vet ikke hvem som rapporterte |
| **Rapporten** (hvem, hvem om, grunn, kanal, tid) | Samme tabell | 90 dager | Som over |
| **Automatisk demping** (tre ulike rapportører på et døgn gir 24 timer uten å sende) | `vhf_mutes` | Til en dag etter at den gikk ut | Som over. Det er en automatisert avgjørelse, men liten og tidsbegrenset, og admin ser på den; se «Automatiserte avgjørelser» under |
| **Fødselsåret til aldersgrensen** | `players.talk_birth_year` (eller samtykkets `birth_year`) | Så lenge kontoen finnes | Avtalen og aldersgrensen; spørres én gang, bare når det ikke er kjent; et år under 13 lagres ikke (bare på enheten) |
| **Demping og blokkering spilleren gjør selv** | Demping i lagringen (`S.vhfMute`), blokkering i `chat_blocks` (samme som puben) | Til spilleren opphever den eller sletter kontoen | Avtalen |
| **Tall fra reléet** (minutter tale, sendinger, aktive kanaler, flest tilkoblet per time) | `vhf_stats` | 400 dager | Ingen personopplysninger (ingen id, ingen posisjon) |

Posisjonen sendes til reléet én gang i sekundet mens talen er på, for å regne rekkevidden; den holdes bare i minnet på reléet og lagres ikke.

## Forslag til tekst i personvernerklæringen (`src/legal/personvern.html`)

> **VHF-tale.** Har du VHF på båten og slår på VHF-tale, sendes stemmen din mens du holder PTT-knappen, til spillerne som lytter på samme kanal innen rekkevidde (lagets kanal: medlemmene i fiskarlaget ditt). Vi lagrer ikke det som blir sagt. For å holde grensen på 13 år spør vi om fødselsåret ditt én gang, og bruker det bare til det.
>
> Telefonen din holder det du har hørt fra hver av de fem siste som snakket, de siste 60 sekundene, bare i minnet. Rapporterer du en spiller, sendes det lydklippet til oss sammen med rapporten. Klippet og rapporten lagres i 90 dager, og bare administratoren hører det. Den du rapporterer, får ikke vite hvem som rapporterte. Rapporterer tre ulike spillere samme spiller på ett døgn, kan den spilleren ikke snakke på VHF i 24 timer, til vi har sett på det.
>
> Du kan dempe en spiller (bare for deg) eller blokkere (også i puben og lagkanalen) når som helst, og angre i VHF-panelet.

Engelsk tekst trengs også (siden har begge språk).

## Aldersgrensen

- Valgt av deg 08.12.2026 (V1 C): **alle registrerte fra 13 år.** Fødselsåret spørres når talen brukes første gang (Eget fødselsår, steg 209). Gjester kan lytte, men ikke snakke.
- 13 år følger personopplysningsloven § 5 (samtykke til informasjonssamfunnstjenester). **Ikke sjekket:** om den varslede aldersgrensen for sosiale medier (regjeringens forslag om 15 år, høring 2025) kan omfatte tale i spill. Slå opp på regjeringen.no før slippet.

## Vurdering av personvernkonsekvenser (DPIA), kort

GDPR art. 35 krever en DPIA når behandlingen trolig gir høy risiko. EDPB-kriteriene (WP248) som treffer her: **sårbare registrerte (barn fra 13)**, **ny teknologi/ny bruk** (sanntidstale mellom fremmede) og delvis **automatisert avgjørelse** (terskelen). To eller flere kriterier betyr som regel at en DPIA skal gjøres. **Datatilsynets egen liste (art. 35 nr. 4) er ikke lest i denne økta** (søket fant den ikke); den står under «Vurdering av personvernkonsekvenser» på datatilsynet.no.

Risikoene og hva som demper dem:

| Risiko | Sannsynlighet / alvor | Tiltak bygd | Tiltak foreslått (under) |
|---|---|---|---|
| Barn (13–17) møter voksne fremmede og blir plaget, lokket eller trakassert | Middels / høy | Bare PTT (ingen åpen mikrofon), ingen private samtaler, demp og blokker med ett trykk, rapport med lyd, terskelen, admin | Ingen egne vern (Jonas: C, se under) |
| Falske rapporter fra en gruppe for å få noen dempet | Middels / lav | Tre ulike kontoer eldre enn ett døgn, ikke gjester, og bare rapporter med lydklipp teller (den som rapporterer, må ha hørt spilleren); 24 timer, ikke mer; admin kan oppheve. Restrisiko: tre kontoer som har hørt noen, kan dempe vedkommende i 24 timer igjen og igjen; admin ser det i fanen | – |
| Lydklippet havner hos feil person | Lav / middels | Tabellen er stengt for spillerne (RLS, ingen rettigheter); bare admin med to-faktor (aal2) | – |
| Lyd lagres lenger enn sagt | Lav / middels | Slettes etter 90 dager av pg_cron; reléet lagrer ingenting | – |
| Personopplysninger i tallene | Lav / lav | Bare tall per time, ingen id eller posisjon | – |

## Automatiserte avgjørelser (art. 22)

Terskelen (tre rapporter → 24 timer uten å sende) er en avgjørelse uten menneske. Den har ikke rettsvirkning og rammer ikke «i betydelig grad» (spilleren kan fortsatt lytte, spille og skrive), så art. 22 gjelder trolig ikke, men erklæringen bør si at den finnes og at man kan be om at den ses på (via tilbakemeldingen i spillet). **Vurderingen er din.**

## Digitaltjenesteloven (DSA i norsk rett)

- EUs forordning om digitale tjenester (DSA, 2022/2065) gjelder i EU fra 17.02.2024. I Norge skal den gjennomføres med en egen lov; forslaget var på høring til 1. oktober 2025 (regjeringen.no). **Om loven er vedtatt og når den trer i kraft, fant ikke økta en sikker kilde på** (søket 08.12.2026 ga ikke svar). Sjekk stortinget.no («digitaltjenesteloven») og regjeringen.no.
- Gjelder den, er spillet trolig en «nettplattform» for den delen som formidler det spillerne sier (puben, lagkanalen, VHF). For små foretak (under 50 ansatte og 10 mill. euro i omsetning) er mange plikter unntatt, men disse gjelder uansett: **kontaktpunkt**, **varsel og handling** (art. 16: en måte å melde ulovlig innhold på, og svar til den som meldte), **begrunnelse** til den som rammes (art. 17: dempingen sier hvorfor og til når; den automatiske bør si at den kom fra rapporter), og at vilkårene sier hvordan innhold modereres (art. 14). Det som er bygd, dekker det meste av art. 16 og 17 for talen; **svar til den som rapporterte** (at saken er sett) finnes ikke ennå.

## Vern for de under 18 (forslag, ditt valg)

**Jonas 08.12.2026 (spurt i økta for steg 210): «C: Ingen egne vern».** De under 18 har det samme som alle: demp, blokker, rapport med lydklipp og terskelen. Alternativene som ble lagt fram, står her for DPIA-en (det må stå at de er vurdert, og hvorfor de ikke er valgt):

- **A (anbefalt): Fremmede er dempet til spilleren slår dem på.** For den som er under 18 etter fødselsåret, er de offentlige kanalene stille til hun selv trykker «Hør alle» i panelet (én gang, kan slås av igjen); lagkanalen høres som før. Billetten sier allerede alderen indirekte; den må få et flagg `u18`. Liten kode (billetten, panelet, `recv`), ingen nye spørsmål for de over 18.
- **B: Under 18 bare på lagkanalen.** Enkelt og trygt, men de unge får ikke VHF-følelsen der folk møtes.
- **C: Ingen egne vern** utover det som er bygd (demp, blokker, rapport, terskelen).

## Det du gjør

1. Skriv teksten i `src/legal/personvern.html` (norsk og engelsk) ut fra forslaget over, og en linje i vilkårene om moderering og terskelen.
2. Sjekk digitaltjenesteloven og aldersgrensen for sosiale medier (lenkene over).
3. Skriv i DPIA-en hvorfor ingen egne vern for de under 18 er valgt (C, 08.12.2026).
4. Lagre en kort DPIA (tabellen over er et utgangspunkt) der du lagrer slike dokumenter.
