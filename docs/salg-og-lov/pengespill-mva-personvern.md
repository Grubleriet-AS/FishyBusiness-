# Vedtatt lov som begrenser salg i spillet: pengespill, mva, personvern, ekom, geoblokkering, DSA/KI

Hentet fra lovdata.no 09.–10.12.2026 (curl, tagger strippet). Bare vedtatt lov og forskrift er brukt: ingen forarbeider, rapporter, veiledere eller uttalelser (heller ikke Lotteritilsynets loot box-rapport). Sitater er ordrette fra Lovdatas konsoliderte tekst. «Min lesing» betyr tolkning av lovteksten. Den er ikke en kilde. **UVERIFISERT** betyr at jeg ikke har lest teksten selv.

Virksomheten: Industrispill AS (Norge, for profitt) selger digitale gjenstander i en nettleser-PWA (13+) til forbrukere, mest i Norge og noe i EU, via Stripe.

Lovdatas søk (`/sok?q=`) var sperret («405 Request stopped by Varnish IPS»). Dokumentene ble funnet gjennom `/register/lover?year=`, `/referanse/hjemmel?dokID=` (lovens forskrifter) og EØS-registeret.

---

## 1. Pengespill

**Kilder**
- Pengespilloven, LOV-2022-03-18-12, https://lovdata.no/dokument/NL/lov/2022-03-18-12. I kraft 01.01.2023 (res. 18.03.2022 nr. 414). **Sist endret LOV-2024-12-06-74 fra 01.01.2025** (§ 12); § 32 a ble tilføyd og § 33 endret ved LOV-2024-05-14-22 (i kraft 01.01.2025). Teksten har ingen «Endres ved»-merknader, så det finnes ingen vedtatte endringer som ikke er i kraft.
- Pengespillforskriften, FOR-2022-11-17-1978, https://lovdata.no/dokument/SF/forskrift/2022-11-17-1978. **Sist endret FOR-2026-09-08-1749** (§ 36 endret, § 99a tilføyd om DNS-blokkering).
- Lovens øvrige forskrifter (https://lovdata.no/referanse/hjemmel?dokID=NL/lov/2022-03-18-12) gjelder overskuddsfordeling, grasrotandel og lignende og er ikke relevante.

**Definisjonen (§ 2):** «Loven gjelder pengespill der deltakere mot en **innsats** kan vinne en **premie av økonomisk verdi**, og resultatet er **helt eller delvis tilfeldig**.» Det er tre vilkår, og alle må være oppfylt. Verken loven eller forskriften definerer «innsats», «premie» eller «økonomisk verdi». Lovteksten bruker ikke ordene «lotteri» og «gevinst» (lotteriloven 1995 er opphevet, § 38).

Ting i teksten som sier noe om ordene:
- Innsatsen kan være noe annet enn penger. Forskriften § 13 andre ledd: «Pengespill som krever tillatelse, som har lav risiko for spilleproblemer og som har **noe annet enn penger som innsats**, …».
- Premien kan være en vare. Forskriften § 36 første ledd bokstav c: «… mot en innsats kan vinne en **varepremie** … etter en helt eller delvis tilfeldig trekning …».
- Det holder at utfallet er «delvis tilfeldig» (§ 2). Et ferdighetsspill med et tilfeldig element omfattes altså også.

**Virkeområde:** § 3 tredje ledd: «Loven gjelder for handlinger som er rettet mot det norske markedet.»

**Forbud og sanksjoner**
- § 4: «Uten tillatelse etter denne loven er det forbudt å tilby eller medvirke til å tilby pengespill som er rettet mot det norske markedet.»
- Et aksjeselskap med profitt som formål kan ikke få tillatelse. Eneretten ligger hos Norsk Tipping og hestespill (§§ 10, 14). Ellers kan bare ikke-fortjenestebaserte organisasjoner (§ 18) og lokalradio eller lokal-tv (§ 20) få tillatelse. Spill uten tillatelse etter § 22 krever at overskuddet går til ikke-fortjenestebaserte formål, og de «kan ikke gjennomføres på digitale plattformer». § 17: spill fra andre enn enerettstilbyderne skal ha «lav omsetning, begrenset størrelse på premiene». **Min lesing:** alt i Det Store Blå som faller inn under § 2, er i praksis ulovlig for Industrispill AS.
- § 5: det er forbudt å formidle betalinger til eller fra pengespill uten tillatelse. Forskriften § 96 pålegger betalingsforetak å stanse slike transaksjoner, og § 97 lar Lotteritilsynet pålegge avvisning. Det er en reell risiko for at Stripe-betalingene stanses.
- § 6 andre ledd: det er forbudt «a. å markedsføre eller medvirke til å markedsføre pengespill som ikke er tillatt etter denne loven, b. å markedsføre pengespill mot mindreårige …».
- § 7: «Pengespill skal ha 18-årsgrense.» (Unntaket i forskriften § 13 gjelder bare spill uten tillatelse etter § 22 og spill med tillatelse. Ingen av dem er tilgjengelige for et AS.)
- § 36 gir overtredelsesgebyr for brudd på § 4, § 5, § 6 andre ledd og § 7. Etter forskriften § 100 kan gebyret være «inntil ti prosent av foretakets omsetning i Norge». § 32 a gir DNS-blokkering.
- § 37 gir straff: bøter eller fengsel inntil ett år, og ved grove brudd inntil tre år. Grovheten vurderes blant annet etter om handlingen «er rettet mot barn».
- Forskriften § 11 forbyr «bonus- eller gratisspill» for å fremme pengespill. Den gjelder bare for pengespill og har ingen betydning for spill som faller utenfor § 2.

**Loot boxes:** det finnes **ingen bestemmelse om loot boxes** i gjeldende lov eller forskrift. Jeg søkte etter «dataspill», «loot», «virtuell», «spillobjekt» og «e-sport» uten treff. Spørsmålet avgjøres derfor bare av § 2.

**Konkurranser og gaver:** pengespilloven har ingen egne regler. Skillet går etter § 2: uten innsats er det ikke pengespill, og uten tilfeldighet er det heller ikke pengespill. Markedsføringsloven (LOV-2009-01-09-2, sist endret LOV-2026-05-07-17 fra 01.07.2026, https://lovdata.no/dokument/NL/lov/2009-01-09-2) § 18 krever at vilkårene for «deltakelse i konkurranser eller spill» er «klare og lett tilgjengelige». Svartelisten i forskrift om urimelig handelspraksis (FOR-2009-06-01-565, sist endret FOR-2023-06-20-980, https://lovdata.no/dokument/SF/forskrift/2009-06-01-565) forbyr blant annet:
- nr. 19: å hevde at det holdes en konkurranse med premier uten å dele dem ut,
- nr. 20: å kalle noe «gratis» når forbrukeren må betale mer enn uunngåelige utgifter,
- nr. 28: direkte kjøpsoppfordringer til barn i reklame,
- nr. 31: å gi falskt inntrykk av gevinst, eller kreve betaling for å hente en gevinst.

**Hvordan § 2 slår ut** (min lesing; lovteksten avgjør ikke spørsmålet):
- **Betalt tilfeldig belønning med bare ting i spillet** som ikke kan veksles inn eller byttes: innsats og tilfeldighet er klart oppfylt. Alt står da på om tingen er en «premie av økonomisk verdi». Lovteksten sier ikke om en ikke-omsettelig digital ting som operatøren ellers selger for kroner, har «økonomisk verdi». Det er uavklart i teksten. Det taler for økonomisk verdi hvis samme ting selges for kroner i butikken, eller hvis den gir en spillfordel som ellers koster penger.
- **Ting som kan byttes mellom spillere, eller selges for spillvaluta** som igjen kjøpes for kroner: tingene får da en verdi som kan veksles gjennom spillernes handel. Etter min lesing er det klart nærmere «premie av økonomisk verdi». Høy risiko for at det er pengespill.

**Liste: pengespill**
- Betalte loot boxes med bare ting i spillet: **TILLATT MED VILKÅR, rettslig uavklart (høy risiko).** Vilkårene som må holde for å stå utenfor § 2: tingen kan ikke veksles inn i penger, ikke selges eller byttes mellom spillere, ikke konverteres til spillvaluta eller andre ting som selges for kroner, og har ikke samme innhold som noe som selges for kroner. Hvis tingen likevel regnes som «premie av økonomisk verdi», er tilbudet **FORBUDT** (§ 4, 18-årsgrensen i § 7, betalingsforbudet i § 5, straff etter § 37). Den sikre løsningen er at kjøpet alltid gir kjent innhold, eller at det tilfeldige bare skjer uten betaling.
- Loot boxes med ting som kan byttes mellom spillere: **FORBUDT** etter min lesing av § 2 sammen med § 4. Tillatelse finnes ikke for et AS.
- Gratis daglig tilfeldig belønning: **TILLATT** (ingen innsats). Vilkårene: ingen betaling, intet kjøp og ingen annen ytelse kreves for å få den (forskriften § 13 viser at innsats også kan være «noe annet enn penger»), og den må ikke kunne kjøpes som ekstra trekk. Vilkårene skal være klare (mfl. § 18), og det må ikke kalles «gratis» i strid med svartelisten nr. 20.
- Betalte premiekonkurranser: **FORBUDT** når utfallet er «helt eller delvis tilfeldig». I et fiskespill med tilfeldig fangst og vær vil det normalt være minst delvis tilfeldig. **TILLATT MED VILKÅR** bare når utfallet avgjøres helt uten tilfeldighet (ren ferdighet eller målt prestasjon). Da gjelder mfl. § 18 og svartelisten nr. 19.
- Gratis gaver eller trekninger uten innsats: **TILLATT MED VILKÅR**. Deltakelse skal ikke kreve kjøp («innsats»). Vilkårene skal være klare (mfl. § 18). Premiene skal faktisk deles ut (svartelisten nr. 19). Det skal ikke gis falskt gevinstinntrykk eller kreves betaling for å hente gevinsten (nr. 31). Det skal ikke være direkte kjøpsoppfordring til barn (mfl. § 20 andre ledd, nr. 28). Personopplysninger fra deltakerne krever behandlingsgrunnlag (del 3).
- Personlige priser per spiller, personlige tilbud til under 18, NOK- og EUR-priser per land, salg til EU uten OSS: **ikke regulert av pengespilloven** (se del 2, 3 og 5). Unntak: det er **FORBUDT** å markedsføre noe som er pengespill mot mindreårige (§ 6 andre ledd bokstav b).

---

## 2. Merverdiavgift

**Kilder**
- Merverdiavgiftsloven, LOV-2009-06-19-58, https://lovdata.no/dokument/NL/lov/2009-06-19-58. **Sist endret LOV-2025-12-22-121 fra 01.07.2026** (blant annet § 3-30).
- Merverdiavgiftsforskriften, FOR-2009-12-15-1540, https://lovdata.no/dokument/SF/forskrift/2009-12-15-1540. **Sist endret FOR-2026-06-26-1398 fra 01.07.2026.**
- Stortingsvedtak om merverdiavgift for 2026, FOR-2025-12-18-2752, https://lovdata.no/dokument/STV/forskrift/2025-12-18-2752.

**Sats:** stortingsvedtaket § 2: «Merverdiavgift beregnes med **25 pst.** av avgiftspliktig omsetning … når ikke redusert sats skal anvendes». Digitale tjenester eller spill har ingen redusert sats (§§ 3–5 gjelder næringsmidler, transport, kino, kringkasting og lignende). Loven § 5-1 viser til Stortingets vedtak. **Vedtaket for 2027 var ikke publisert på Lovdata 10.12.2026.** Satsen fra 01.01.2027 er altså ikke lest.

**Elektroniske tjenester:** § 1-3 første ledd bokstav j: «fjernleverbare tjenester som leveres over internett … og som ikke kan anskaffes uten informasjonsteknologi, hvor leveringen av tjenestene hovedsakelig er automatisert». Bokstav i definerer fjernleverbare tjenester.

**Leveringssted:**
- Til forbruker i Norge: dette er vanlig innenlandsk omsetning. § 3-1 første ledd: «Det skal beregnes merverdiavgift ved omsetning av varer og tjenester.» § 3-30 gjelder kjøp *fra utlandet* og angår ikke en norsk selger.
- Til forbruker i EU: § 6-22 andre ledd: «Omsetning av fjernleverbare tjenester er **fritatt** for merverdiavgift når mottakeren er hjemmehørende utenfor merverdiavgiftsområdet.» Forskriften § 6-22-1 andre ledd: fritaket «skal dokumenteres med salgsdokument der det framgår at mottakerens adresse er utenfor merverdiavgiftsområdet.» Det blir altså ingen norsk mva på EU-salg, men adressen må dokumenteres.

**Registrering:** § 2-1 første ledd: registreringsplikt «når omsetning og uttak som er omfattet av loven til sammen har oversteget **50.000 kroner i en periode på tolv måneder**». Fritatt omsetning, som EU-salget etter § 6-22, er «omfattet av loven» (§ 1-3 bokstav h) og teller derfor med.

**Priser med mva:**
- Prisopplysningsforskriften, FOR-2012-11-14-1066 (sist endret FOR-2025-11-05-2212 fra 01.01.2026), https://lovdata.no/dokument/SF/forskrift/2012-11-14-1066. § 3: «Alle priser det opplyses om skal inkludere merverdiavgift og offentlige avgifter.» § 10: fullstendige priser for tjenester.
- Angrerettloven (LOV-2014-06-20-27) § 8 første ledd bokstav e: «den samlede prisen … medregnet avgifter».

**Gavekort, forhåndsbetalt saldo og spillvaluta:** verken loven eller forskriften har regler om verdikort. Søk etter «verdikort», «gavekort» og «tilgodelapp» ga null treff. EUs skille mellom enkeltformåls- og flerformålsverdikort er **ikke vedtatt i norsk mva-lov eller -forskrift**. De generelle reglene gjelder: § 1-3 bokstav a, «omsetning: levering av varer og tjenester mot vederlag», og § 4-1, der beregningsgrunnlaget er vederlaget. Jeg har ikke lest reglene om *når* mva skal beregnes ved forskuddsbetaling (bokføringsregelverket). **UVERIFISERT.**

**EU-forbrukere:** at mva i kundens EU-land gjelder fra første krone, og at en selger utenfor EU kan bruke den ikke-unionale OSS-ordningen, følger av EU-rett (mva-direktivet). Jeg har ikke kunnet lese det på eur-lex. **UVERIFISERT.**

**Vedtatt, ikke i kraft:** endringer i §§ 6-7 og 9-6 ved LOV-2026-06-19-41 og -48 (i kraft 01.01.2027). De gjelder kjøretøy og er ikke relevante.

**Liste: mva**
- Alle salg til forbrukere i Norge (loot boxes, tilbud og annet): **TILLATT MED VILKÅR**. 25 % mva i 2026. Registrering når omsetningen overstiger 50 000 kr på tolv måneder. Viste priser skal inkludere mva (prisopplysningsforskriften § 3).
- Spillvaluta eller forhåndsbetalt saldo: **TILLATT**. Ingen særregel finnes; tidspunktet for mva er **UVERIFISERT**.
- Ulike NOK- og EUR-priser: mva-loven sier ingenting om prisnivå (se del 5). Norsk mva er 0 for EU-kunder med dokumentert adresse utenfor Norge (§ 6-22 andre ledd og forskriften § 6-22-1).
- Salg til EU-forbrukere uten OSS-registrering: etter norsk lov **TILLATT** (fritatt etter § 6-22). Etter EU-rett er det etter alt å dømme **FORBUDT** å la være å oppkreve og innbetale EU-mva (via ikke-unionalt OSS eller registrering i hvert land). **UVERIFISERT.**

---

## 3. Personvern

**Kilde:** personopplysningsloven, LOV-2018-06-15-38, med GDPR inkorporert (§ 1), https://lovdata.no/dokument/NL/lov/2018-06-15-38/*. **Sist endret LOV-2021-06-18-124 fra 01.01.2022.** Ingen vedtatte endringer står og venter.

**Bestemmelsene**
- § 1: GDPR «gjelder som lov».
- § 5: «Aldersgrensen er **13 år** for samtykke etter personvernforordningen artikkel 6 nr. 1 bokstav a i forbindelse med formål som nevnt i personvernforordningen artikkel 8 nr. 1.»
- Art. 8 nr. 1: grensen er 16 år, men statene «kan ved lov fastsette en lavere aldersgrense, forutsatt at den ikke er lavere enn 13 år». Under grensen kreves samtykke fra den med foreldreansvar. Art. 8 nr. 2 krever «rimelige tiltak for å kontrollere» det. Hvilke aldersgrenser EU-landene har satt, og hvilket lands grense som gjelder for en EU-spiller, er **UVERIFISERT**.
- Art. 6 nr. 1: behandlingsgrunnlagene er a (samtykke), b (nødvendig for å oppfylle avtalen) og f (berettiget interesse, «med mindre den registrertes interesser … går foran …, **særlig dersom den registrerte er et barn**»).
- Art. 7 nr. 3: samtykke skal være like enkelt å trekke tilbake som å gi. Art. 7 nr. 4: samtykke er ikke frivillig når en tjeneste gjøres betinget av unødvendig behandling.
- Art. 4 nr. 4 definerer «profilering» som blant annet å «analysere eller forutsi … økonomiske situasjon, … personlige preferanser, interesser, … atferd».
- Art. 22 nr. 1: retten til ikke å være gjenstand for en avgjørelse «som utelukkende er basert på automatisert behandling, herunder profilering, som har rettsvirkning for eller på tilsvarende måte i betydelig grad påvirker vedkommende». Unntakene i nr. 2 er avtale, lov eller uttrykkelig samtykke. Nr. 3 krever da minst «retten til menneskelig inngripen …, til å uttrykke sine synspunkter og til å bestride avgjørelsen».
- Art. 13 nr. 2 bokstav f krever informasjon om automatiserte avgjørelser og profilering og om «den underliggende logikken». Art. 12 nr. 1 krever klart språk, «især når det gjelder informasjon som spesifikt er rettet mot et barn».
- Art. 21 nr. 2–3: ubetinget rett til å protestere mot behandling for direkte markedsføring, «herunder profilering». Etter protest skal opplysningene ikke lenger brukes til det. Nr. 4: retten skal opplyses om senest ved første kontakt.
- Art. 25 krever innebygd personvern og dataminimering som standard. Art. 35 nr. 3 bokstav a krever DPIA ved systematisk profilering som danner grunnlag for avgjørelser med rettsvirkning eller tilsvarende betydelig virkning.
- Fortalene står i den teksten Lovdata publiserer, men er ikke bindende som artikler:
  - Fortale 38: barns opplysninger fortjener særlig vern, «især … for markedsføringsformål eller for å opprette personlighets- eller brukerprofiler».
  - Fortale 71 om automatiserte avgjørelser: «Nevnte tiltak bør ikke gjelde barn.»

**Markedsføring på e-post og push:** mfl. § 15 første ledd forbyr markedsføring til fysiske personer «ved elektroniske kommunikasjonsmetoder som tillater individuell kommunikasjon, som for eksempel elektronisk post» uten forutgående samtykke. Unntaket i tredje ledd gjelder eksisterende kundeforhold: egne, tilsvarende ytelser, og enkel, gebyrfri reservasjon ved innsamlingen og ved hver henvendelse. Om en push-varsling i nettleseren er «elektronisk post» etter § 15 fjerde ledd («henvendelse i form av tekst … som sendes via et elektronisk kommunikasjonsnett, og som kan lagres … inntil mottakeren henter den»), avgjør ikke teksten. Min lesing er at varslingen sannsynligvis omfattes.

**Hva personlige tilbud og priser krever:**
- et behandlingsgrunnlag etter art. 6 (samtykke, eller berettiget interesse med interesseavveining som er strengere for barn),
- informasjon etter art. 13, også om profilering,
- protestrett ved direkte markedsføring (art. 21 nr. 2),
- ved helautomatiske avgjørelser med «betydelig» virkning: art. 22 med uttrykkelig samtykke eller avtale, menneskelig inngripen, og sannsynligvis DPIA (art. 35).

Om en personlig pris eller et personlig tilbud i spillet påvirker «i betydelig grad», avgjør ikke teksten.

**Liste: personvern**
- Personlige priser per spiller: **TILLATT MED VILKÅR** (for voksne). Krever art. 6-grunnlag og art. 13-informasjon (logikken). Krever samtykke eller avtale samt menneskelig inngripen og innsigelsesrett hvis prisen helautomatisk avgjør noe med betydelig virkning (art. 22), og DPIA ved systematisk profilering (art. 35). Ingen særlige kategorier (art. 9, art. 22 nr. 4). Pliktene etter angrerettloven og diskrimineringsloven står i del 5.
- Personlige tilbud til under 18: **TILLATT MED VILKÅR, smalt**. Samtykke fra 13 år i Norge (§ 5); for EU-barn er aldersgrensen **UVERIFISERT**. Berettiget interesse veier mindre for barn (art. 6 nr. 1 f). Ingen helautomatiske avgjørelser med betydelig virkning (fortale 71: «bør ikke gjelde barn»). Informasjonen skal være barnevennlig (art. 12). Mfl. § 20 andre ledd forbyr «direkte oppfordringer til barn om å kjøpe» i reklame, og § 19 krever «særlig aktsomhet». Personlige *priser* for barn basert på profilering: min vurdering er at det i praksis bør regnes som **FORBUDT** (art. 22 og fortale 71, mfl. §§ 6 og 19–20).
- Push og e-post med tilbud: **TILLATT MED VILKÅR**. Forutgående samtykke (mfl. § 15) eller eksisterende kundeforhold med reservasjonsmulighet, og protestrett (art. 21).
- Loot boxes, gratis belønning, konkurranser og gaver: personvern forbyr ingen av dem. Opplysninger om deltakere og vinnere krever behandlingsgrunnlag.

---

## 4. Ekomloven: informasjonskapsler

**Kilde:** ekomloven, LOV-2024-12-13-76, https://lovdata.no/dokument/NL/lov/2024-12-13-76. I kraft 01.01.2025 (§ 18-1, res. 13.12.2024 nr. 3095). **Sist endret LOV-2025-12-22-128 fra 01.07.2026.** Ekomforskriften (FOR-2024-12-20-3410, sist endret FOR-2026-06-23-1357) har ingen regler om informasjonskapsler; søk etter «informasjonskaps» og «3-15» ga ingen treff.

**§ 3-15 første ledd:** «Det er ikke tillatt å lagre eller å skaffe seg tilgang til opplysninger i sluttbrukers eller brukers kommunikasjonsutstyr uten at … brukeren er informert om blant annet hvilke opplysninger som behandles, formålet … og hvem som behandler opplysningene, og uten at … brukeren har gitt **samtykke**. Samtykke skal oppfylle kravene til samtykke i personvernforordningen.»

**Andre ledd, unntak:** b gjelder teknisk lagring «som er **strengt nødvendig** for å levere en informasjonssamfunnstjeneste etter … brukerens uttrykkelige forespørsel».

Brudd på § 3-15 første ledd kan gi overtredelsesgebyr; paragrafen er nevnt i lovens sanksjonsliste.

**Min lesing:** lagringen i `localStorage` av spillets egen lagring og innlogging er «strengt nødvendig». Analyse, A/B-testing og profilering til personlige tilbud som leser eller skriver lokalt lagrede identifikatorer eller data, krever GDPR-gyldig samtykke på forhånd. Det gjelder også førsteparts analyse. Ordlyden har intet unntak for statistikk.

**Liste: ekom**
- Personlige priser og tilbud basert på data lagret i nettleseren: **TILLATT MED VILKÅR**. Samtykke etter § 3-15 i tillegg til GDPR, med like enkel tilbaketrekking (art. 7 nr. 3).
- Gratis belønning, loot boxes, konkurranser og gaver: ikke berørt, så lenge de bare bruker teknisk nødvendig lagring.

---

## 5. Prisforskjeller mellom land, geoblokkering og prisdiskriminering

**Kilder**
- Geoblokkeringsforordningen (EU) 2018/302 er tatt inn i EØS-avtalen, vedlegg X nr. 4, ved EØS-komiteens beslutning nr. 311/2019, **i kraft 01.08.2020** (https://lovdata.no/dokument/NLX2/avtale/avt-1992-05-02-1-v10). Tilpasning d: artikkel 4 nr. 4 skal for EFTA-statene leses som «særlige nasjonale regler for små bedrifter».
- Den er gjennomført ved forskrift om imøtegåelse av uberettiget geoblokkering mv., **FOR-2020-12-04-2594**, i kraft 01.01.2021, med hjemmel i tjenesteloven § 19 tredje ledd (https://lovdata.no/dokument/SF/forskrift/2020-12-04-2594):
  - § 1: forordningen «gjelder som forskrift».
  - § 2: «Næringsdrivende som har omsetning opptil 50 000 kroner i en periode på tolv måneder er unntatt forordning (EU) 2018/302 artikkel 4(1)(b)».
- Det finnes ingen egen «geoblokkeringslov». Tjenesteloven, LOV-2009-06-19-103 (sist endret LOV-2023-06-16-38 fra 01.10.2023), § 19 andre ledd: ingen krav overfor tjenestemottakere fra andre EØS-land «som forskjellsbehandler på grunnlag av statsborgerskap, bosted eller etableringsstat», heller ikke i alminnelige avtalevilkår, med mindre det er «begrunnet i objektive forhold». Forbrukertilsynet fører tilsyn og kan ilegge overtredelsesgebyr (fjerde ledd).
- Forordningsteksten er lest i EØS-tillegget nr. 30/2021, PDF via https://lovdata.no/eu/32018r0302 (→ https://lovdata.no/static/NLX3/32018r0302.pdf).

**Forordningen**
- Art. 3 nr. 1: ingen blokkering eller begrensning av tilgangen til grensesnittet av årsaker knyttet til nasjonalitet, bosted eller etableringssted. Art. 3 nr. 2: ingen omdirigering til en landversjon uten «uttrykkelig … samtykke», og originalversjonen skal være «lett tilgjengelig».
- Art. 4 nr. 1 bokstav b forbyr ulike alminnelige vilkår for å «motta elektronisk leverte tjenester …, **unntatt tjenester som har som hovedfunksjon å gi tilgang til og tillate bruk av opphavsrettsbeskyttede verker** …, herunder salg av opphavsrettsbeskyttede verker … i immateriell form». Om et nettspill og digitale ting i spillet faller inn under dette unntaket, sier ikke teksten. Min lesing er at det trolig gjør det, men det er usikkert.
- Art. 4 nr. 2: forbudet «skal ikke hindre næringsdrivende i å tilby alminnelige vilkår for tilgang, herunder netto salgspriser, som varierer fra medlemsstat til medlemsstat …, og som tilbys kunder på et bestemt territorium … på ikke-diskriminerende grunnlag».
- Art. 5 forbyr ulike betalingsvilkår ut fra kundens land, kontoens land eller hvor kortet er utstedt, innenfor de betalingsmidlene som godtas.
- Art. 1 nr. 2: forordningen gjelder ikke «rent interne situasjoner». Art. 1 nr. 4: den berører ikke skatte- og avgiftsregler.

**Andre regler om prisforskjeller**
- Likestillings- og diskrimineringsloven, LOV-2017-06-16-51 (sist endret LOV-2024-06-14-33). § 2: den gjelder «på alle samfunnsområder». § 6 forbyr diskriminering på grunn av blant annet kjønn, etnisitet («Med etnisitet menes blant annet **nasjonal opprinnelse**, avstamning, hudfarge og **språk**»), funksjonsnedsettelse og alder. § 9 tillater forskjellsbehandling med saklig formål når den er nødvendig og ikke uforholdsmessig, og: «Aldersgrenser som følger av lov eller forskrift, og **fordelaktige priser på grunn av alder**, er ikke i strid med forbudet».
- Angrerettloven, LOV-2014-06-20-27 (sist endret LOV-2023-06-16-38 og -39), § 8 første ledd bokstav q: før avtalen skal forbrukeren få vite, «der dette er relevant, at prisen er **personlig tilpasset basert på automatiserte beslutninger**». § 8 tredje ledd: opplysningene skal gis på norsk når markedsføringen rettes mot norske forbrukere.
- Prisopplysningsforskriften § 9a krever førpris ved prisnedsettelse: den laveste prisen de siste 30 dagene. Paragrafen gjelder *varer*. Om den gjelder digitale ting i spillet, sier ikke teksten.
- Mfl. § 6 (urimelig handelspraksis; sårbare grupper på grunn av «alder» bedømmes ut fra gruppens perspektiv), § 7 (villedende) og § 9 (aggressiv).
- Jeg fant **ingen norsk regel som forbyr personlige priser til forbrukere** som sådan, utover opplysningsplikten, diskrimineringsgrunnlagene og de generelle reglene.

**Liste: prisforskjeller**
- Personlige priser per spiller: **TILLATT MED VILKÅR**. Opplysning om personlig tilpasset pris før kjøpet (angrerettloven § 8 første ledd q). Ikke basert på kjønn, etnisitet, nasjonalitet, språk, funksjonsnedsettelse eller alder, bortsett fra lavere pris på grunn av alder (LDL §§ 6 og 9). Ikke villedende (mfl. § 7). Personvernvilkårene i del 3 og 4 gjelder også.
- Personlige tilbud til under 18: **TILLATT MED VILKÅR**. Se del 3. I tillegg må praksisen bedømmes ut fra barns perspektiv (mfl. § 6 tredje ledd og § 19).
- Ulike NOK- og EUR-priser per land: **TILLATT MED VILKÅR**. Ingen blokkering eller tvungen omdirigering (art. 3). Hvis spillet ikke faller inn under opphavsrettsunntaket i art. 4 nr. 1 b, må en EU-kunde kunne kjøpe på vilkårene i den landversjonen kunden selv velger (art. 4 nr. 1 og 2). Ingen forskjell i betalingsvilkår ut fra kortets land (art. 5). Prisen skal knyttes til territorium eller bosted på ikke-diskriminerende grunnlag, ikke til nasjonalitet eller språk (tjenesteloven § 19, LDL § 6). Unntak for omsetning opptil 50 000 kr (forskriften § 2). Prisene skal oppgis med mva (prisopplysningsforskriften § 3).
- Salg til EU-forbrukere: geoblokkeringsreglene tillater det, men mva-delen er avgjørende (del 2, **UVERIFISERT**).
- Loot boxes, gratis belønning, konkurranser og gaver: ikke berørt av disse reglene.

---

## 6. DSA og KI-forordningen i norsk rett

- EØS-vedlegg XI (elektronisk kommunikasjon og informasjonssamfunnstjenester) og vedlegg II hos Lovdata nevner **verken forordning (EU) 2022/2065 (DSA) eller (EU) 2024/1689 (KI-forordningen)**, heller ikke som «ikke i kraft». Jeg søkte etter «2022/2065», «digitale tjenester», «2024/1689» og «kunstig intelligens».
- Lovregistrene for 2018–2026 (https://lovdata.no/register/lover?year=…) har ingen lov om digitale tjenester eller kunstig intelligens. Ehandelsloven (LOV-2003-05-23-35) ble sist endret ved LOV-2023-06-16-38. Lovdatas søk var sperret, så **et søk i fulltekst er ikke gjort**.
- **Konklusjon: verken DSA eller KI-forordningen er vedtatt som norsk lov per 10.12.2026.** Om de gjelder direkte etter EU-rett for tjenester tilbudt i EU, og hva de krever (for eksempel DSA art. 28 om mindreårige, som bare gjelder nettplattformer), er **UVERIFISERT**. Det er usikkert om et spill uten brukerinnhold eller markedsplass i det hele tatt er en «formidlingstjeneste».
- Liste: ingen av de ni tilfellene begrenses av norsk DSA- eller KI-lov, fordi det ikke finnes noen. EU-delen er **UVERIFISERT**.

---

## Vedtatt, men ikke i kraft (relevant)

- **Ingen** i pengespilloven, pengespillforskriften, personopplysningsloven, ekomloven, prisopplysningsforskriften eller geoblokkeringsforskriften.
- Markedsføringsloven §§ 7 og 8 og angrerettloven § 8 «**Endres ved lov 19 juni 2026 nr. 34 (i kraft fra den tid Kongen bestemmer)**». Loven gjennomfører direktivet om styrket forbrukervern i det grønne skiftet. Ikrafttredelsesdato er ikke fastsatt, og innholdet er ikke lest. Trolig ikke relevant for spillsalg.
- Merverdiavgiftsloven §§ 6-7 og 9-6 endres ved LOV-2026-06-19-41 og -48 (i kraft 01.01.2027). Ikke relevant.

## Ikke lest selv / UVERIFISERT

- EU-mva for salg til EU-forbrukere og den ikke-unionale OSS-ordningen (eur-lex var sperret).
- EU-landenes aldersgrenser etter GDPR art. 8 og hvilken som gjelder for EU-spillere.
- Andre EU-lands lover om pengespill eller loot boxes (pengespilloven § 3 dekker bare det norske markedet).
- DSA og KI-forordningen som EU-rett.
- Stortingets mva-vedtak for 2027.
- Når mva skal beregnes ved forhåndsbetalt saldo eller spillvaluta.
- Om spillvaluta reiser spørsmål etter regelverket for e-penger og betalingstjenester (ikke undersøkt).
- Om prisopplysningsforskriften § 9a gjelder digitale ting.
- Tolkningen av «økonomisk verdi», «innsats» og «betydelig grad» (art. 22). Forarbeider og veiledere var utelukket, så dette er min lesing av ordlyden.

## Samlet tabell (min lesing av lovteksten)

| Tiltak | Vurdering | Avgjørende hjemmel |
|---|---|---|
| Betalte loot boxes, bare ting i spillet | TILLATT MED VILKÅR, uavklart og høy risiko: ingen innveksling, intet bytte, ingen omgjøring til noe som selges for kroner. Ellers FORBUDT | pengespilloven §§ 2, 4, 5, 7, 37 |
| Loot boxes med ting som kan byttes mellom spillere | FORBUDT | pengespilloven §§ 2, 4 |
| Gratis daglig tilfeldig belønning | TILLATT (ingen innsats; kan ikke kjøpes ekstra; klare vilkår) | pengespilloven § 2; mfl. § 18 |
| Betalte premiekonkurranser | FORBUDT ved tilfeldighet; TILLATT MED VILKÅR ved ren ferdighet | pengespilloven §§ 2, 4; mfl. § 18 |
| Gratis gaver | TILLATT MED VILKÅR (ikke kjøp som vilkår, klare vilkår, premien utdeles) | pengespilloven § 2; mfl. § 18; svartelisten nr. 19, 20, 31 |
| Personlige priser per spiller | TILLATT MED VILKÅR (opplyse før kjøp, GDPR-grunnlag og -informasjon, art. 22, ekom-samtykke, ingen diskrimineringsgrunnlag) | angrerettloven § 8 q; GDPR art. 6, 13, 22, 35; ekomloven § 3-15; LDL §§ 6, 9 |
| Personlige tilbud til under 18 | TILLATT MED VILKÅR, smalt (samtykke fra 13 år, ingen kjøpsoppfordring, ingen helautomatisk profilering med betydelig virkning); personlige *priser* for barn: i praksis FORBUDT | popplyl. § 5; GDPR art. 6 nr. 1 f, 8, 22, fortale 38 og 71; mfl. §§ 19–20 |
| NOK-priser ≠ EUR-priser per land | TILLATT MED VILKÅR (ingen blokkering eller tvangsomdirigering, ingen betalingsdiskriminering, etter territorium og ikke nasjonalitet) | forordning 2018/302 art. 3–5 via FOR-2020-12-04-2594; tjenesteloven § 19; LDL § 6 |
| Salg til EU-forbrukere uten OSS | Norsk lov: TILLATT (0 % etter mval. § 6-22 andre ledd, adressen dokumenteres). EU-rett: FORBUDT uten EU-mva (UVERIFISERT) | mval. § 6-22; mva-forskriften § 6-22-1 |
