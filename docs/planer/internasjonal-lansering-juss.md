# Den internasjonale lanseringen: lover og regler (14.12.2026)

Jonas 14.12.2026: «Sjekk opp alt du eventuelt er usikker på, det er utrolig viktig at vi følger alle aktuelle lover, forskrifter og regelverk. Vi må vel også forholde oss til GDPR og den slags på en måte som sikrer oss mot eventuelle søksmål?»

Dette er en gjennomgang med kilder, ikke juridisk råd. Det som er merket **(ikke bekreftet)**, bygger på søkeutdrag eller kunnskap, ikke på lest kildetekst: eur-lex.europa.eu, legislation.gov.uk, ico.org.uk, ftc.gov og datatilsynet.no var stengt i øktas nettverk. Lovdata og Stripes egne sider er lest direkte. Før lanseringen bør en advokat med forbruker- og personvernrett se over de engelske vilkårene og personvernerklæringen.

## Gjort i PR-en 14.12.2026

- Kjøp fra thecoldbluegame.com (og www.) selges av Stripe som selger (Managed Payments), og spilleren kommer tilbake til den internasjonale siden. Detstorebla.no er som før. Systemdokumentet: «Den internasjonale siden selges av Stripe» i `docs/systemer/handel-og-steder.md`.
- Vilkårene § 7 lovet en avkrysning for angreretten som kassen ikke har. Jonas valgte å skrive om vilkårene (ikke legge inn avkrysningen); § 7 sier nå det kassen gjør.

## Merverdiavgift

- **Med Stripe som selger** tar Stripe mva, registreringer og oppgaver for salg til forbrukere i over 80 land, også EU-landene, Storbritannia, Norge, Sveits, USA, Canada og Australia (docs.stripe.com/payments/managed-payments/tax-compliance, lest 14.12.2026). Non-Union OSS og en britisk registrering trengs da ikke for salget på den internasjonale siden.
- **Land utenfor Stripes liste** (blant annet mange land i Latin-Amerika, Afrika og Asia): selgerens mva er fortsatt AS-ets ansvar (samme side). Stripe Tax kan følge tersklene der uten ekstra kostnad.
- **Salg til EU før 14.12.2026 og salg fra detstorebla.no til utlandet** står som før: kjøperlandets mva fra første krone for EU og Storbritannia (EU-kommisjonens forklaringer; GOV.UK Notice 741A). Det må ordnes med regnskapsføreren.
- **Regnskapet:** Stripe holder tilbake mvaen før utbetalingen. Rapportene har kolonnene `withheld_tax` og `fee_net_of_withheld_tax` (…/how-it-works). Kjøpene har `seller: 'stripe'` i `purchases.data`. Hvordan AS-et fører salget til Sold through Link, LLC (salg til et utenlandsk selskap, fritatt etter mval. § 6-22?), avgjør regnskapsføreren (ikke bekreftet).

## Forbrukerretten

1. **Angreretten.** Angrerettloven § 22 n krever uttrykkelig forhåndssamtykke, at forbrukeren erkjenner at angreretten går tapt, og en bekreftelse etter § 18 (lovdata.no/dokument/NL/lov/2014-06-20-27). Kassen har en passiv linje ved betalingsknappen, ikke en avkrysning. Jonas valgte 14.12.2026 å beholde den; risikoen er at samtykket ikke regnes som uttrykkelig, og at kjøpere kan angre i 14 dager også på det de har brukt (CRD art. 14(4), ikke bekreftet).
2. **Bekreftelsen etter kjøpet** skal nevne samtykket (§ 18: «opplysning om at forbrukeren har gitt slikt samtykke»). Verken takken i spillet eller Stripes kvittering gjør det i dag. Med Stripe som selger sender Link kvitteringene, og innstillingene våre gjelder ikke dem (…/how-it-works).
3. **Stripe som selger på den internasjonale siden:** Stripe tar ikke tekst ved betalingsknappen der, og bruker selv reglene for angrefrist der de gjelder (…/eligibility). Stripe kan refundere innen 60 dager uansett våre vilkår (stripe.com/legal/managed-payments § 3.3).
4. **Telefonnummer** mangler i opplysningene om selgeren (angrerettloven § 8 første ledd bokstav d: «foretaksnavn, geografisk adresse og telefonnummer, e-postadresse»).
5. **Lovvalg (vilkårene § 14):** forbrukere i andre land beholder vernet i loven der de bor (Roma I art. 6; Luganokonvensjonen art. 15–16 om verneting). Vilkårene bør si det (ikke bekreftet: EU-domstolen C-191/15).
6. **Endringer i spillet (§ 9) og i vilkårene (§ 13):** digitalytelsesloven §§ 41–42 krever grunnlag i avtalen, varsel på varig medium og rett til å heve når endringen er «ikke uvesentlig» negativ (lovdata.no/dokument/NL/lov/2022-06-17-56). § 9 bruker terskelen «vesentlig dårligere» og varsler bare i spillet.
7. **Markedsføring til barn:** «direkte oppfordringer til barn om å kjøpe» er forbudt (markedsføringsloven § 20 annet ledd). Bannerne i butikken og «Se pakken» i kvitteringen bør leses med det for øye.
8. **Gjelder ikke eller holder:** loot boxes (ingen), abonnement (ikke bygd), knappen «Betal» (holder), tilgjengelighetsdirektivet (mikroforetak er unntatt, men Grubleriet AS telles med; ikke bekreftet), ODR-plattformen (avviklet 20.07.2025; vilkårene lenker ikke til den).

## Personvern og barn

1. **Engelske juridiske sider** mangler (GDPR art. 12: klart og enkelt språk). Steg 248 i køen.
2. **Aldersgrense ved registrering:** det finnes ingen. Personvernerklæringen sier at barn under 13 spiller. Mot USA gir det faktisk kunnskap om barn under 13, og da gjelder COPPA med samtykke fra foreldre (FTC, «Complying with COPPA: FAQ», ikke lest ved kilden). Vilkårene § 4 bør si at kontoen krever 13 år, og spillet bør spørre om alder før kontoen lages.
3. **Alderen for samtykke** er 13 i Norge (personopplysningsloven § 5), men 14–16 i flere EU-land (GDPR art. 8). Det gjelder statistikken og varslene. Et tomt fødselsår godtas i dag som samtykke (`tm_consent`).
4. **Storbritannia:** en representant etter britisk GDPR art. 27 trengs trolig (unntaket gjelder bare behandling «occasional» og med lav risiko; ICO, ikke lest ved kilden). Children's Code (høyeste personvern som standard for under 18: profil og posisjon private, ingen dytting om natta) og Online Safety Act (vurdering av ulovlig innhold og av barns tilgang, fordi spillere kan prate og snakke med hverandre) gjelder trolig også (ikke bekreftet).
5. **EU:** representant etter GDPR art. 27 trengs ikke (AS-et er etablert i EØS). DSA (forordningen om digitale tjenester) er ikke tatt inn i EØS ennå, men gjelder for brukere i EU: kontaktpunkt, en rettslig representant i EU, moderering beskrevet i vilkårene, en meldeordning og begrunnelse når innhold fjernes (art. 11–17; mikroforetak er unntatt fra art. 19–28; ikke bekreftet).
6. **Vurdering av personvernkonsekvenser (DPIA)** trengs trolig: barn, offentlige profiler, tale og en KI som leser tilbakemeldinger (GDPR art. 35). **Protokoll over behandlingen** kreves (art. 30; unntaket for under 250 ansatte gjelder ikke behandling som skjer jevnlig).
7. **Lokal lagring:** ekomloven § 3-15 krever samtykke etter GDPR-standarden for det som ikke er strengt nødvendig (lovdata.no/dokument/NL/lov/2024-12-13-76). Koden fra en lenke (`dsb_ref`) er måling og bør kreve samtykke.
8. **Overføring ut av EØS:** personvernerklæringen bør nevne Supabase (et amerikansk selskap) og EU–USA-rammeverket (Data Privacy Framework) der det gjelder; Stripe er med der (stripe.com/legal/data-privacy-framework). Med Stripe som selger er Stripe/Link selvstendig behandlingsansvarlig for betalingsdataene, og kan slette dem på kjøperens forespørsel (…/how-it-works).
9. **Brudd på sikkerheten** meldes Datatilsynet innen 72 timer (GDPR art. 33), og ICO for britiske spillere. Trengs bare en rutine.

## Rekkefølgen som anbefales

1. Godkjenn Managed Payments i Stripe og prøv kassen i sandkassen (PR-en).
2. Aldersgrensen ved registrering og 13-årsgrensen i vilkårene (COPPA, før spillet markedsføres i USA).
3. Engelske vilkår og personvernerklæring med punktene over, sett over av en advokat (steg 248).
4. Storbritannia: representant, risikovurderingene etter Online Safety Act, standardinnstillingene for under 18. Alternativt: ikke markedsfør mot Storbritannia før det er gjort.
5. Bekreftelsen på e-post etter kjøpet med samtykket om angreretten.
