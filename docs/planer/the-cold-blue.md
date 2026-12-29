# The Cold Blue: utenlandske spillere i den samme verden (plan 11.12.2026)

Jonas 11.12.2026: «Jeg kjøpte et domene i går som heter "thecoldbluegame.com" som skal være den utenlandske satsingen til Detstorebla.no. … Jeg tenker at utenlandske og norske spillere skal dele samme verden.»

**Kyster utenfor Norge (29.12.2026):** forslaget til å bygge ut verden, med Skottland som første kyst, står i `docs/planer/verden.md`. Det venter på Jonas.

## Første spillerprøve · 22. desember 2026

**Anbefaling til Jonas** — Inviter en liten gruppe engelskspråklige spillere gjennom folk som allerede spiller. Gjør det så snart lenkene er ute og vi har prøvd innlogging og gjenåpning på .com med en ekte konto. Ingen kjøpte innlegg eller annonser. Domenet er allerede åpent. Datoene under er forslag, ingen invitasjon er sendt.

### Invitasjon på engelsk

> Your father left you his old fishing boat on Norway’s coast. Can you bring home your first catch?
>
> We’re inviting a few players to try The Cold Blue in English. You’ll fish alongside players in Norway. Choose a home port, follow the guide out to the fishing grounds and see what your catch earns you at the dock.
>
> Play free in your browser at https://thecoldbluegame.com/
>
> Where did you first have to stop and think, “What do I do now?” Tell us in Feedback in the game, even if you didn’t make it back to port.

**Ved spørsmål etter turen** — [Finn fisken](https://thecoldbluegame.com/handbook/hvor-er-fisken), [lever fangsten](https://thecoldbluegame.com/handbook/levere-fisken) og [ta med is](https://thecoldbluegame.com/handbook/is-og-kvalitet). Bruk [delingsbildet](https://thecoldbluegame.com/og-image-en.jpg) sammen med lenken om forhåndsvisningen mangler. En eksisterende gjest bør sikre fremdriften med en konto på den opprinnelige adressen før et domenebytte.

### Hva vi vet før invitasjonen

Kontroll 22. desember. [Begge adressene](https://thecoldbluegame.com/version.json) svarte med `16438a24a2d1`. www videresendte til .com uten www. Håndboka, vilkårene, personvern, kilder, kontakt, delingsbildet og nettstedskartet svarte. Den publiserte engelske håndboka hadde fortsatt norske lenkemål i bunnteksten. [Endringsforslag #955](https://github.com/Grubleriet-AS/FishyBusiness-/pull/955) retter disse, språket på lasteskjermen og teksten som vises ved deling. Se [teknisk kontroll](../systemer/the-cold-blue.md) og [prøven på nettbrettet](../spill-dette/236.md).

Vi telte spillere med første registrerte spilløkt fra 15. desember kl. 16.27 til 22. desember kl. 15.52 norsk tid, etter samme definisjoner som i Trakt. Statistikken omfatter bare spillere som deler den. Vi fant ingen registrerte startmeldinger med `site=com` i perioden. Vi kan derfor ikke måle frafall på .com ennå.

| Adresse og språk | Start | Fangst | Første levering | Tredje levering | Konto | Tilbake etter minst ett døgn |
|---|---:|---:|---:|---:|---:|---:|
| .no på norsk | 196 | 159 | 136 (69 %) | 88 | 132 | 83 av 162 |
| .com på engelsk | 0 | – | – | – | – | – | – |

Ingen i dette tidsrommet hadde hatt sju hele døgn til å komme tilbake. Fem spillere brukte engelsk på .no i perioden, også spillere som startet før målingen. De er ikke .com-starter. Det kom ingen engelske tilbakemeldinger i perioden.

**Kassen** — Alle de 50 siste fullførte Stripe-betalingene i stikkprøven var betalt, med Managed Payments, Stripe som avgiftsansvarlig og bekreftelsen om angrerett i betalingsdataene. Ett kort var utstedt utenfor Norge og én kasse brukte engelsk. Alle hadde retur til .no. Engelsk kasse med retur til .com er prøvd i enhetstest. Selve teksten i e-postkvitteringen fra Link er fortsatt ubekreftet. Kontroller den på et eksisterende kjøp, se [235](../spill-dette/235.md). Ingen ny betaling er nødvendig for den kontrollen.

### Forslag om første invitasjon 23. desember

1. **Før deling** — Bruk [prøven på nettbrettet](../spill-dette/236.md). Vent med invitasjonen ved feil i innlogging, gjenåpning, første levering eller kjøp. Hvis testen må flyttes, flyttes målingene tilsvarende.
2. **Samme kveld** — Se etter engelske tilbakemeldinger og krasj eller heng i den aktuelle versjonen. Sammenlign .com på engelsk og .no på norsk for samme startperiode i Admin → Trakt. Hvis en prøve med samtykke mangler i tallene, sjekk målingen før vi trekker slutninger om oppstarten.
3. **24. og 30. desember** — Etter henholdsvis ett og sju hele døgn, mål hvor mange som kom tilbake blant dem som har hatt muligheten. Sammenlign også fangst, første og tredje levering og konto. Ved få spillere, oppgi antall og les hva spillerne stoppet ved. Rett det første gjentatte hinderet og prøv igjen før bredere deling. Jonas avgjør når den engelske utgaven fungerer godt nok til betalt markedsføring.

## Valgene (tatt 11.12.2026 i Jonas' økt)

- **V1 Navnet: A, «The Cold Blue (Anbefalt)».** Spillet heter The Cold Blue for utenlandske spillere og Det Store Blå i Norge. Regelen står i `CLAUDE.md`, og bakgrunnen står i `docs/regler-bakgrunn.md`. Navnet søkes opp i varemerkeregistrene før det trykkes på noe (steg 232). Det finnes en dokumentarfilm med samme tittel.
- **V2 Domenet: A, «Egen adresse (Anbefalt)».** thecoldbluegame.com serverer det samme bygget fra den samme serveren som detstorebla.no, med engelsk som standard. Ingen videresending.
- **V3 Betalingen: A, «Stripe Managed Payments (Anbefalt)».** Stripe står som selger og ordner MVA (merverdiavgift) i landet kjøperen bor i. Jonas sa 05.10.2026: «Vi kan eventuelt aktivere dette når vi går internasjonalt».

Valg økta tok selv (kan snus):

- **Navnet følger språket.** Domenet velger bare standardspråket: .com gir engelsk og .no gir norsk. En spiller som velger engelsk på detstorebla.no, ser også The Cold Blue. *Snus* ved å la navnet følge domenet i stedet (én funksjon, `gameName()` i CB1).
- **Én verden, én klokke, norsk tid og norsk dagslys for alle.** Verden *er* norskekysten, så en spiller i New York fisker i mørketid når det er mørketid i Norge. *Snus* ikke: alternativet ville vært to verdener.

## Det som allerede er på plass

- Den engelske utgaven (`S.lang`, `src/js/ui/01-i18n.js`, `L(no, en)` overalt). Domenet velger standardspråket. Spillerens eget valg går foran.
- Én database (Supabase `xcqbqzrsgycpeoyclakm`), én innlogging (WorkOS), én felles klokke (`WCLOCK`) og ett relé for posisjoner og VHF på Hetzner. Når .com bruker de samme, deler spillerne verden fra første dag.

## Historikk over bindingene til detstorebla.no (målt 11.12.2026)

| Hvor | Hva | Risiko |
|---|---|---|
| `tools/server/Caddyfile`, `setup.sh` | Én `@DOMAIN@` og `www`. .com trenger egne blokker med samme rot (`/srv/detstorebla/current`), `/rt`, `/vhf` og kanarien | `hoy` (sperrene og serveren) |
| `tools/server/rt/server.mjs` | `RT_ORIGINS` slipper bare inn detstorebla.no | `hoy` |
| `tools/server/vhf/server.mjs` | `VHF_ORIGINS` likeså | `hoy` |
| `supabase/functions/shop-checkout/index.ts` | `SITES` (hvor Stripe sender spilleren tilbake), `currency: 'nok'` | `hoy` (ekte penger) |
| `src/data/cloud.json` | `hosts` sier hvor skyen er på | `hoy` (kontoer) |
| `ui/10f-cloud.js` | `lagLinkUrl`, `refUrl` og kontokortet lenker til detstorebla.no | `hoy` (kontoer) |
| `src/index.html` | `<title>`, `og:*` og beskrivelsen er norske og har bare .no | `lav` |
| `supabase/functions/push-send` | `VAPID_SUBJECT` (bare et kontaktfelt, kan stå) | – |
| WorkOS-dashbordet | Returadressen etter innlogging må ha .com | utenfor repoet (Jonas) |
| `src/legal/` | Vilkårene og personvernerklæringen finnes bare på norsk | `hoy` (juss) |

**Lagringene og domenet:** lokale lagringer (`kystfiske_v2` i `localStorage`) og PWA-installasjonen hører til én adresse. En gjest som har spilt på detstorebla.no, finner ikke lagringen sin på .com. En spiller med konto får den fra skyen. Derfor sier .com «registrer deg» like tidlig som .no, og en gjest flyttes aldri mellom adressene.

## Steg 233 bygd (11.12.2026)

Logoen kom fra Jonas samme dag (sporet til vektor). Domenet ble pekt av Jonas. Bygd: den engelske døra (`index-en.html`), språket og navnet etter adressen (`core/00b-game-site.js`), lenkene, Caddy og `setup.sh`, reléenes origins, `SITES` i `shop-checkout`, `cloud.json`, oppetiden, de engelske tekstene som sa «Det Store Blå», og Folk 2-figurene på .com (de var bare på for detstorebla.no). Det Jonas må gjøre: `docs/spill-dette/233.md`. Systemet: «The Cold Blue» i `docs/systemer/skyen-og-felles-verden.md`.

## Steg 234 bygd (14.12.2026)

De første ti minuttene på engelsk er gått gjennom med en test (`tests/engelsk10.py`) og en engelsk morsmålsleser (Gemini). Steg 233 hadde fått bort de norske ordene; det som sto igjen, var avsenderne på meldingene, appene ved norsk navn i engelsk tekst og ordrette oversettelser. Testen fant også at første tur sto stille i 1280 × 800 på begge språk (mottaket lå under statusboksen). Alt står i det siste kapitlet i `docs/systemer/opning-og-veiledning.md`; ordene i K4 i `docs/planer/regler-i-klartekst.md`.

## Steg 236 bygd (14.12.2026)

Ordfilteret på engelsk, flagget på topplista og trakten per adresse og språk. PR #693 ble flettet 15.12.2026. Løsningen ligger i produksjon. Det som er bygd og grensene for det, står i «Felles verden for to språk» i `docs/systemer/skyen-og-felles-verden.md`.

Jonas' valg 14.12.2026:

- **V5 Landet for flagget: A, «Spilleren velger (Anbefalt)».** Spilleren velger landet fra en liste under Innstillinger › Spill. Flagget er av til et land er valgt. Det hentes aldri fra IP-adressen eller nettleserens språk, og en gjest kan ikke vise flagg.
- **V6 Den myke lanseringen: A, «Etter steg 235 (Anbefalt)».** thecoldbluegame.com åpnes stille for alle først når vilkårene og personvernerklæringen finnes på engelsk og betalingen virker for utenlandske kort (steg 235). Ingen utenlandske spillere skal komme inn under norske vilkår de ikke kan lese.
- **V7 Før markedsføring kjøpes:** Jonas: «Nå snart alt fungerer slik som den norske versjonen, er vi klare.» Det finnes ingen fast terskel i tall. Det avgjørende er at den engelske utgaven *virker* som den norske, og det avgjør Jonas.

### Den myke lanseringen (etter steg 235)

1. **Åpne:** når PR-en fra 235 er flettet og sluppet, er thecoldbluegame.com åpen. Domenet og serveren er klare fra steg 233. Ingenting betales for: ingen annonser, ingen pressemelding og ingen kjøpte innlegg. Folk finner spillet gjennom spillerne og de engelske sidene i håndboka på nettet (steg 243).
2. **Se på hver uke** i admin, fanen Trakt, med adressen thecoldbluegame.com og språket engelsk, mot detstorebla.no og norsk (kortet «Per adresse og språk»):
   - første fangst, første levering, tredje levering og registrering;
   - tilbake etter 1 og 7 dager;
   - i Tilbakemeldinger: de engelske meldingene (`meta.lang` en) og hva de klager på;
   - i Teknikk: krasj og heng i den nye versjonen.
3. **Klar for kjøp** («slik som den norske versjonen») betyr at disse fire holder:
   - betalingen, vilkårene og personvernet virker på engelsk (235);
   - de første ti minuttene har ingen norske ord (`engelsk10`, steg 234);
   - håndboka og hjelpen finnes på engelsk;
   - trakten viser ikke et frafall for den engelske som den norske ikke har.
   Er det et slikt frafall, rettes stedet det skjer, før noe kjøpes. Jonas sier når.

## Stegene

| Steg | Hva | Eier |
|---|---|---|
| **232 CB0** | Det som skjer utenfor koden: varemerkesøk på «The Cold Blue» (EUIPO, USPTO, Patentstyret; spill er klasse 9 og 41), DNS for `thecoldbluegame.com` og `www` (A-post til serverens IP-adresse, ingen videresending), returadressen i WorkOS, Managed Payments i Stripe og en samtale med regnskapsføreren om MVA og inntekt i utlandet | Jonas |
| **233 CB1** | Domenet i koden: Caddy-blokkene, origins i reléene, `SITES` i betalingen, `cloud.json`, lenkene, språket og navnet etter domenet (`gameName()`, tittelen, manifestet, delingsbildet). Prøves på testadressen med `?site=com` før .com slås på. Delene som er `hoy`, går som PR til Jonas | økt med Jonas |
| **234 CB2** | Engelsken i de første ti minuttene: brevet, «Første tur», veiledningen, mottaket, butikken og ordboka (K4 i `regler-i-klartekst.md`). En test som feiler når en engelsk tekst har æ, ø eller å utenom stedsnavn. Engelsk morsmålsleser (Gemini, ett kall) på skjermbildene | rutinen kan ta den (`lav`/`middels`) |
| **235 CB3** | Juss og betaling: vilkårene og personvernerklæringen på engelsk (aldersgrensen: 13 år står i Norge og USA, men EU-landene har 13–16 år for samtykke; må avklares), Managed Payments i `shop-checkout`, prisene i kundens valuta (V4 under) | PR til Jonas (`hoy`) |
| **236 CB4** | Felles verden for flere språk: filteret i VHF og lagskanalene på engelsk også, landet som flagg på topplista (bare om spilleren vil), trakten i admin-dashbordet delt etter domene. Så en myk lansering uten markedsføring, og målingen før noe kjøpes | økt med Jonas; **bygd 14.12.2026** (over), PR #693 til Jonas |
| **250 CB5** | Båtnavnene (og rederinavnene, Jonas 15.12.2026) gjennom ordfilteret: avvist ved dåpen, og et navn som alt står, vises som «Ukjent båt» for de andre (Jonas 14.12.2026: A, «Ja, i et eget steg»). Bygd 15.12.2026, PR til Jonas (`hoy`) som bygger på #693; se «Båtnavnene gjennom ordfilteret» i `docs/systemer/skyen-og-felles-verden.md` | økt med Jonas |

## Steg 235 (sluppet, se kontrollen 22.12.2026 øverst)

Jonas' valg 15.12.2026:

- **V4 Prisene ute: A, «Alle kjøp, kroner i spillet (Anbefalt)».** Managed Payments for alle kjøp, også norske. Spillet viser 💎 kroner som før, og Stripes kasse viser beløpet i kundens valuta der Stripe støtter det (Adaptive Pricing; «enabled by default» i docs.stripe.com, «How Managed Payments works», og «always enabled for Managed Payments» i «Update a Stripe Checkout integration to use Managed Payments»). I EØS behandles betalingene av Stripe Technology Europe, Limited (samme kilde, «How Managed Payments works»). Link (Stripe) står som selger. *Snus* ved å la `STRIPE_MANAGED` være av, eller sette den bare for engelsk i `checkoutParams`.
- **Aldersgrensen i EU: utkastet «Bostedsland, landets grense (Anbefalt)»** besvares med kildene (Jonas 15.12.2026: ingen jurist): spillet spør hvor spilleren bor sammen med fødselsåret, bruker landets grense etter GDPR art. 8 (13–16 år), og 16 år når landet ikke er kjent. Løsningen er bygd, se svar A nedenfor.
- **Steg 232:** Managed Payments er slått på i Stripe-dashbordet. Jonas 15.12.2026: ingen regnskapsfører og ingen jurist; spørsmålene besvares med kildene.

Bygd (PR til Jonas, `hoy`): de engelske sidene (`terms`, `privacy`, `sources`, `contact`), lenkene etter språk (`legalHref`), Link som selger i vilkårene på begge språk, og kassen uten `custom_text` når Managed Payments er på (Stripe avviser den der: med `STRIPE_MANAGED=1` ville alle kjøp ha feilet; `automatic_tax` ble alt holdt utenfor). Systemet: «Vilkår og personvern på engelsk» i `docs/systemer/skyen-og-felles-verden.md` og «Brytere» i `docs/systemer/handel-og-steder.md`.

PR #708 bygger på PR #494 (angreretten i kassen, 10.12.2026; Jonas 15.12.2026: «#494 først, #708 bygger på»): #494 hadde konflikter med arbeidsgrenen fra før, så #708 har hele #494 i seg med konfliktene løst og flettes alene; #708 tar kassen fra #494 og gjør den trygg for Managed Payments (`checkoutParams` legger `withdrawalParams` under og tar bort teksten ved betalingsknappen når `STRIPE_MANAGED=1`). De engelske vilkårene § 7 har samme tekst som de norske fra #494, med EUs standardskjema for angrerett.

Jonas 15.12.2026: «Vi blir ikke å snakke med noe jurist eller regnskapsfører. Vi får mye bedre svar av AI-verktøy.» Spørsmålene A–F i `docs/spill-dette/235.md` besvares derfor av en økt med kildene (Lovdata, GDPR-teksten, Stripe), og svaret skrives her.

Managed Payments er i drift. Status for e-postkvitteringen står øverst.

### Svarene på A–F (15.12.2026, slått opp i kildene; Jonas: ingen jurist)

- **A. Aldersgrensen (GDPR art. 8).** Art. 8 gjelder bare behandling med samtykke som grunnlag (art. 6 nr. 1 a) i tjenester som tilbys direkte til barn. Grensen er 16 år, og hvert EØS-land kan sette den ned til 13 (art. 8 nr. 1; i norsk lov gjennom personopplysningsloven § 1, og 13 år i § 5; Lovdata, lov 2018-06-15-38). Bygd: spillet spør om fødselsåret og landet spilleren bor i, og under landets grense regnes et ja som et nei (`consentAge`/`consentOk` i `core/00b-game-site.js`, `cloudAsk` i `ui/10f-cloud.js`). Landet sendes ikke til serveren. Et ja krever fødselsåret (art. 8 nr. 2: rimelige tiltak for å kontrollere alderen). Bryteren i Innstillinger ga før samtykke uten å spørre om alder; den spør nå som ved starten.
  - Tabellen er de enkelte landenes egne lover. Bekreftet i søk 15.12.2026: Belgia 13, Tyskland 16, Frankrike 15, Italia 14, Hellas 15, Litauen 14, Kypros 14, Bulgaria 14, Latvia 13 og Nederland 16. De øvrige er satt etter loven i hvert land, men ikke hentet i økta: Sverige, Danmark, Finland, Island, Estland og Portugal 13; Østerrike og Spania 14; Tsjekkia og Slovenia 15; Irland, Luxembourg, Ungarn, Kroatia, Polen, Romania, Slovakia og Liechtenstein 16. **Malta** står på 16 fordi kildene spriker (13 eller 16), og det strengeste velges. Et land utenfor EU og EØS gir 13, Norges grense: GDPR gjelder for behandlingen fordi Industrispill AS er etablert i Norge (art. 3 nr. 1). Er landet ikke valgt, gjelder 16.
  - **Varslene (push):** Jonas 15.12.2026, «Varsler som en del av spillet (Anbefalt)»: varslene er en del av spillet som spilleren selv ber om, og grunnlaget er avtalen (art. 6 nr. 1 b), ikke samtykke. Da gjelder ikke art. 8 for dem, og de spør ikke om alder. Personvernerklæringen er endret på begge språk. Telefonen spør fortsatt selv før noe sendes. Varsler med tilbud trenger samtykke etter markedsføringsloven § 15, og det er et eget spørsmål.
  - **USA (COPPA):** reglene gjelder et nettsted rettet mot barn, eller et som vet at det samler opplysninger fra barn under 13. Spillet er ikke rettet mot barn. Et fødselsår under 13 lagres bare på enheten og sendes aldri til oss, så vi får ikke slik kunnskap. Ingen endring.
- **B. Angreretten med Link som selger.** Angrerettloven § 22 bokstav n krever et uttrykkelig forhåndssamtykke, en erkjennelse og en bekreftelse (Lovdata, lov 2014-06-20-27). Samtykket og erkjennelsen er trykket under linja ved kjøpsknappen (#494, Jonas 10.12.2026), og det lagres på kjøpet. Bekreftelsen er linja i kvitteringen (`payment_intent_data.description`). **Ikke kontrollert:** om Links kvittering tar med den linja. Det sjekkes i det første kjøpet med Managed Payments (Stripe-punkt 4 i `docs/spill-dette/235.md`). Mangler linja, er Managed Payments av til spillet sender bekreftelsen selv. «Betal»-knappen (`submit_type: 'pay'`) står uten vår tekst, og det dekker § 16 (knappen sier at bestillingen gjelder betaling).
- **C. Varsel om endringen.** Hvert kjøp er en avtale for seg, inngått på vilkårene som gjelder den dagen. At Link selger, endrer ikke det spilleren alt har kjøpt, så det er ikke en endring som krever 30 dagers varsel (§ 13). Personvernerklæringen lover å si fra i spillet om endringer, så spillet sier fra én gang per konto fra slippet (`NOTES`, `dsb_terms_link_2026`, `ui/10f-cloud.js`): Link, valutaen, aldersgrensen per land og de engelske sidene.
- **D. De engelske sidene for kjøpere i andre land.** En forbruker i et annet land beholder de ufravikelige forbrukerreglene der (Roma I-forordningen art. 6 nr. 2) og kan saksøke i hjemlandet (Luganokonvensjonen art. 16, siden Norge ikke er i EU). Begge står i `terms.html` § 14. Klagerett til tilsynsmyndigheten der man bor (GDPR art. 77) står i personvernet på begge språk. EUs nettside for tvisteløsning (ODR) ble lagt ned i 2025 og nevnes ikke.
- **E. Hvilken språkutgave gjelder.** Står nå i § 1 på begge språk: sier utgavene ulike ting, gjelder den som er best for forbrukeren. Det følger også regelen om at uklare vilkår tolkes til forbrukerens fordel (direktiv 93/13/EØF art. 5).
- **F. Én adresse i Stripes kasse.** Stripe og Googles innlogging tar én adresse for vilkårene. De norske sidene lenker til de engelske øverst og nederst, og det holder: kassen med Managed Payments viser også Links egne betalingsvilkår.

## Status 22. desember 2026

.com er åpen. [#955](https://github.com/Grubleriet-AS/FishyBusiness-/pull/955) er forslaget til rettinger før deling. Se «Første spillerprøve» øverst. Ingen invitasjoner er sendt.
