# Spill-FAQ: det spillerne spør om

Denne fila er det eneste den automatiske svarrutinen får svare spillere fra når de spør hvordan Det Store Blå virker. Den er skrevet fra systemdokumentene i `docs/systemer/` og fra koden slik den sto 11.12.2026, og hvert avsnitt har kilden sin på linja som begynner med `Kilde:`. Står ikke svaret her, svarer rutinen ikke.

Fila må oppdateres når mekanikken endres. Sperren `tools/ci/faqsjekk.py` holder kildene og fila sammen. Tallene i spillet er startverdier som justeres, så svarene sier «rundt» der et tall kan flytte seg.

## Svarreglene

- Svar kort og vennlig, på spillerens språk, og i spillets egne ord.
- Bruk svaret i avsnittet nesten ordrett. Legg ikke til noe som ikke står her.
- Lov aldri noe: ikke «kommer», «snart» eller «vi skal».
- Be aldri om personopplysninger.
- Svar ikke om ekte penger, kjøp eller konto. Det går til Jonas.
- Værfast etter et kjøp er ikke en feil og skal ikke svares.

## Dette svarer FAQ-en ikke på

- **Ekte penger, kjøp, refusjon og abonnement.** Går til Jonas.
- **Kontoen:** registrering, innlogging, flere enheter, valget mellom to lagringer ved oppstart, sletting av konto og personopplysninger. Går til Jonas.
- **Tapt lagring.** Går alltid til et menneske, også når avsnittene under «Lagring og tida som går» ser ut til å forklare det.
- **Feil i spillet** («virker ikke», «krasjer», «forsvant»). Går i feilkøen.
- **Ønsker om nye funksjoner.** Går i sakene.

## 1. Kvoter og regler

### Hvor mye torsk kan jeg fiske?

Kvote-appen viser torskekvoten din i år og hvor mye som er igjen. Uten kvoterett fisker du på felleskvoten for småbåter (åpen gruppe), der båten har et tak. Når du har brukt halvparten, viser statusboksen kvoten: det som er levert, det som er om bord, og hvor mye som er igjen.

Kilde: `docs/systemer/kvoter-og-regler.md` («5.5 Kvoter og regulering»); `src/js/ui/07c-handbook.js` (`HB`, `kvhalv`); `src/js/core/03d-quota.js` (`yearQuota`); `src/js/core/03-simulation.js` (`quotaState`)

### Hva skjer hvis jeg fisker mer torsk enn kvoten?

Fangst over kvoten inndras ved levering. Var den ikke tilsiktet, får du 20 % av verdien i vederlag for å føre den i land (ikke for makrell). Fisker du der arten er minst halvparten av fisken etter at kvoten er full, regnes fangsten som tilsiktet og inndras uten vederlag. Fisk heller hyse, sei eller noe annet resten av turen.

Kilde: `docs/systemer/kvoter-og-regler.md` («5.5 Kvoter og regulering»); `src/js/core/05-vessels.js` (`TI_RULE`); `src/js/core/03l-room.js` (`landConf`); `src/js/ui/07c-handbook.js` (`kvover`)

### Hvorfor ble torskefisket for småbåtene stoppet?

Småbåtene uten kvoterett fisker på en felleskvote. Når den nesten er fisket, stopper Fiskeridirektoratet i spillet fisket på taket (maksimalkvoten). Etter stoppen har du bare den garanterte kvoten. Kvote-appen viser datoen.

Kilde: `docs/systemer/kvoter-og-regler.md` («5.5 Kvoter og regulering»); `src/js/core/03-simulation.js` (`codOpen`, `codLimitNow`); `src/js/ui/07c-handbook.js` (`kvstopp`)

### Hvordan får jeg egen kvote?

Først må du bli yrkesfisker (blad B). Det blir du med rundt ti landingsdager med deg selv om bord og nok levert verdi; kortet under Papirer i Kvote-appen viser hvor langt du har kommet. Da kan du kjøpe en båt med kvoterett (hjemmel) på et verft, under Båthandel og «Med kvoterett». Egen kvote er mye større, den er din hele året, og båten kan fiske på den uten at du er om bord.

Kilde: `docs/systemer/kvoter-og-regler.md` («5.5 Kvoter og regulering»); `src/js/core/03-simulation.js` (`BLADB`, `bladB`); `src/js/ui/07c-handbook.js` (`egenkvote`, `lex_kvote`)

### Hvordan vet jeg om jeg får fiske der jeg er?

Åpne Regler-appen og se «Kan jeg fiske her?». Den svarer for stedet båten er: fjordlinjer, stengte felt og minstemål, med kilden til hver regel. Se der før du setter redskap.

Kilde: `docs/systemer/kvoter-og-regler.md` («5.29 Regler-appen, statuslinja og regellaget»); `src/js/core/03e-rules.js` (`rulesAt`); `src/js/ui/phone/03-regler.js` (`Kan jeg fiske her?`); `src/js/ui/07c-handbook.js` (`regler`)

### Når er kveita fredet?

Nord for 62° N er kveita fredet fra 20. desember til 20. april. Sør for 62° N er det forbudt å fiske kveite hele året. Regler-appen viser det for stedet du er.

Kilde: `docs/systemer/kvoter-og-regler.md` («5.28 Regelmotoren langs hele kysten»); `src/js/core/03e-rules.js` (`kv39`, `Høstingsforskriften § 39`)

### Hva gjør Kystvakta, og får jeg bot?

Kystvakta kan komme langs siden for kontroll, ved kai eller på feltet, høyst én gang i spilluka og ikke i kuling. Den ser på redskapen i sjøen, fangsten om bord og reglene der du er. Båten stoppes ikke, og du får ingen bot: er noe galt, leses regelen opp med kilden, og fangst over regelen inndras ved levering som ellers. Kortet «Kystvakta» under Papirer i Kvote-appen viser kontrollene.

Kilde: `docs/systemer/kvoter-og-regler.md` («5.30 Kystvakta om bord»); `src/js/core/09j-kystvakt.js` (`KV`, `kvCheck`, `kvReady`); `src/js/ui/07c-handbook.js` (`kystvakt`)

### Hva bygger reglene i spillet på?

Reglene i spillet følger det norske regelverket for fisket: forskriftene og meldingene fra Fiskeridirektoratet, høstingsforskriften og lovene på Lovdata. Regler-appen oppgir kilden for hver regel den viser. Spillet forenkler noe, så det er spillets regler som gjelder i spillet.

Kilde: `docs/systemer/kvoter-og-regler.md` («6. Regelverk og kilder»); `src/js/core/03e-rules.js` (`rulesAt`)

## 2. Redskap

### Hvilke redskap kan jeg fiske med?

Kystbåtene fisker med juksa, line, garn og teiner. Båten er rigget for én type fiske om gangen. Når haleren er om bord, rigger du om under Om bord › Redskap, men først må alt eget redskap i sjøen være trukket.

Kilde: `docs/systemer/redskap.md` («Redskap i sjøen: garn, line og teiner»); `src/js/core/10-gear.js` (`RIGS`, `rigSet`, `rigBlock`); `src/js/ui/07c-handbook.js` (`lex_halere`)

### Hvorfor får jeg ikke kjøpt line, garn eller teiner?

Line, garn og vanlige teiner trenger hver sin haler, så haleren må kjøpes først (unntatt garn på båter under 7,5 m, som trekkes for hånd). Kroker, blåsesett, dregger og agn kan du først kjøpe når du eier redskapet de hører til. Det som ikke passer båten, kan du ikke kjøpe; butikken sier hvorfor.

Kilde: `docs/handelssteder.md` («Kjøpsrekkefølgen»); `src/js/core/10-gear.js` (`buyGate`, `hasHauler`); `src/js/core/02-species-gear.js` (`equipFits`); `src/js/ui/07c-handbook.js` (`butikk`)

### Hvilken haler passer båten min?

Linehaleren passer alle båter. Teinehaleren passer båtene som har plass til teiner. Garnhaleren passer båter fra 7,5 m; under 7,5 m trekkes garna for hånd over ripa, og det tar rundt 2,5 ganger så lang tid. Line og vanlige teiner kan ikke trekkes uten haler.

Kilde: `src/js/ui/07c-handbook.js` (`lex_halere`); `src/js/core/10-gear.js` (`hasHauler`, `handGear`, `haulerNoFit`); `src/js/core/02-species-gear.js` (`equipFits`)

### Hvordan setter jeg garn, line eller teiner?

Båten må ligge stille på feltet, der det er dypt nok, og du trenger ett blåsesett for hver lenke du setter. Line må være egnet før den settes, og garn krever minst to om bord. «Sett ut» tegner du i kartet. Feil rigg eller for få om bord sier spillet fra om når du prøver.

Kilde: `docs/systemer/redskap.md` («Redskap i sjøen: garn, line og teiner»); `src/js/core/10-gear.js` (`gearRules`, `startSet`); `src/js/ui/07c-handbook.js` (`lex_blaser`, `lex_garn`)

### Hvor lenge bør redskapet stå før jeg trekker?

Lina fisker ferdig på noen timer, og garna på en natt. Teinene trenger lengst, og krabben dør om de blir stående for lenge. Står redskapet for lenge, blir fisken dårligere. Fiskeguiden viser ståtida under Redskap.

Kilde: `docs/systemer/redskap.md` («Redskap i sjøen: garn, line og teiner»); `src/js/core/10-gear.js` (`SOAK`, `soakCurve`, `soakBest`, `soakHour`); `src/js/ui/06f-fishguide.js` (`soakBest`)

### Hvordan trekker jeg redskapet, og hvorfor går det sakte?

Trekkingen går med haleren, og fangsten kommer om bord litt etter litt. Fisken bløgges når den kommer over ripa og ligger i bløggekaret til noen sløyer den. Når karet er over halvfullt, går trekket saktere, og ved fullt kar stopper det til fisken er tatt unna. Med flere om bord går det fortere.

Kilde: `docs/systemer/redskap.md` («Redskap i sjøen: garn, line og teiner»); `src/js/core/10-gear.js` (`startHaul`, `haulSlow`, `gearOpMinute`)

### Hva er forskjellen på håndjuksa og juksamaskin?

Håndjuksa er snøre, søkke, pilk og markkroker på en rull ved ripa, og med den fisker du torsk, sei og hyse. En juksamaskin fisker omtrent dobbelt så mye, og én person kan passe flere. Med maskiner om bord passer du dem og jukser ikke selv. Hvor mange båten har plass til, står i databladet.

Kilde: `src/js/ui/07c-handbook.js` (`lex_juksa`); `src/js/core/10-gear.js` (`equipCount`, `jukseMax`)

### Hvor får jeg agn, og hvordan egner jeg lina?

Agn selges på fiskemottaket. Agnet velger du når stampene egnes, selv eller i egnebua, og når teinene settes. Hvert agn tar best på sine arter, og Fiskeguiden viser hvilket agn som tar hva, under Redskap.

Kilde: `src/js/ui/07c-handbook.js` (`lex_agn`, `lex_line`); `src/js/core/10-gear.js` (`buyGate`, `BAITS`)

## 3. Mottak og priser

### Hvordan settes prisen på fisken?

Prisen følger arten, størrelsen og kvaliteten, og den går aldri under minsteprisen. Markedsprisen svinger med årstida og fra uke til uke, og hvert mottak har sitt eget nivå. Er det levert mye av en art til samme mottak, også av andre spillere, går prisen der litt ned. Kvote-appen viser prisene i dag.

Kilde: `docs/systemer/priser-og-salg.md` («5.4 Priser, kvalitet og salg»); `src/js/core/03-simulation.js` (`clsPrice`, `marketPrice`, `supplyFactor`); `src/js/ui/07c-handbook.js` (`topp`)

### Hva betyr kvaliteten E, A, B, X og V?

Fisken får klasse etter hvor fersk den er når du leverer. E er best og gir litt mer enn A, B gir mindre, X gir mye mindre, og V er vrak som nesten ikke er verdt noe. Is og rask levering holder klassen oppe.

Kilde: `docs/systemer/priser-og-salg.md` («5.4 Priser, kvalitet og salg»); `src/js/core/03-simulation.js` (`GM`, `grade`)

### Hvorfor trenger jeg is?

Is holder fisken fersk og gir bedre pris. Uten is faller kvaliteten fort, og mottaket betaler mindre. Du bruker rundt 0,3 kg is per kilo fisk. Is selges fra isrenna på fiskemottakene: Mottak, så Is.

Kilde: `src/js/ui/07c-handbook.js` (`lex_is`, `is`); `docs/systemer/priser-og-salg.md` («5.4 Priser, kvalitet og salg»); `src/js/core/03-simulation.js` (`KEEP`, `keepHours`)

### Hvor lenge holder fangsten seg om bord?

Iset fisk holder den beste klassen i rundt to døgn og blir så gradvis dårligere. Uiset fisk holder mye kortere, og kortest når det er varmt. Fangsten blir også eldre mens spillet er lukket, fordi klokka går for alle, så en uiset last som blir liggende lenge, kan være vrak når du kommer tilbake.

Kilde: `docs/systemer/priser-og-salg.md` («5.4 Priser, kvalitet og salg»); `src/js/core/03-simulation.js` (`KEEP`, `keepHours`, `grade`)

### Skal jeg levere fisken rund eller sløyd?

På kystbåtene velger du per båt med bryteren «Sløy om bord» under Om bord › Last. Sløyd om bord får du betalt for lever og rogn, og hyse og sei slipper sløyetrekket. Leverer du rund, sløyer mottaket fisken. Første tur leveres alltid rund.

Kilde: `docs/systemer/priser-og-salg.md` («5.4 Priser, kvalitet og salg»); `src/js/core/13-work.js` (`catchGut`); `src/js/ui/07c-handbook.js` (`sloy`)

### Hvordan leverer jeg fangsten?

Gå til et fiskemottak og velg Mottak, så Lever. Lossingen tar litt tid på spillets klokke, fordi kranen løfter karene i land ett og ett, og etter innveiingen kommer sluttseddelen. En avgang du setter under lossingen, venter til den er ferdig.

Kilde: `docs/systemer/havner-og-mottak.md` («Havner, mottak og fortøyning»); `src/js/core/07-harbours.js` (`LANDING`, `startLanding`, `finishLanding`); `src/js/ui/08-actions.js` (`sell`)

### Er det kø ved mottakene?

Nei. Hver båt losser med en gang, uansett hvor mange spillere som leverer på samme mottak.

Kilde: `docs/systemer/havner-og-mottak.md` («Køen ved mottakene»); `src/js/core/07-harbours.js` (`LANDQ`)

### Hva er trekkene på sluttseddelen?

Sluttseddelen viser fangstverdien og så salgslagets trekk, rundt 4 %: lagsavgift, pensjon, produktavgift, forskning og ressursavgift. Fra det som er igjen, går mannskapets lott. Resten går til kassa.

Kilde: `docs/systemer/priser-og-salg.md` («5.4 Priser, kvalitet og salg»); `src/js/core/03-simulation.js` (`TREKK`, `trekkOf`); `src/js/ui/07c-handbook.js` (`okseddel`)

## 4. Økonomi

### Hvor handler jeg i spillet?

Du handler tre steder: fiskemottaket (levere fisk, is, agn og diesel), utstyrsbutikken (redskap, halere, juksamaskin, elektronikk og klær) og verftet (båter, motor og lasterom, vedlikehold, maling og diesel). Fars naust og rorbuene selger ingenting. Er du ikke på riktig sted, viser siden det nærmeste, med Autonav dit.

Kilde: `docs/handelssteder.md` («Reglene»); `docs/systemer/handel-og-steder.md` («5.32 De tre handelsstedene»); `src/js/core/06c-steder.js` (`portServices`, `placesNear`)

### Hvor fyller jeg diesel, og hva skjer når tanken er tom?

Diesel fylles på bunkerskaia ved mottak og verft, med knappen Bunkring i menyen, og du betaler etter hvert som det renner inn. Med tom tank driver båten. Da ber du om slep i Redning-appen.

Kilde: `docs/systemer/havner-og-mottak.md` («Havner, mottak og fortøyning»); `src/js/core/07-harbours.js` (`PUMP`); `src/js/core/03-simulation.js` (`fuelUse`); `src/js/ui/07c-handbook.js` (`diesel`)

### Hva koster mannskap?

Mannskapet får lott, en del av fangsten, så det koster ingenting før du leverer. Fra turens netto trekkes felleskostnadene, som drivstoff, is og agn, og det som er igjen, deles mellom båten og mannskapet. En lærling har mindre lott enn en full mann. Du ansetter under Bygd, så Ansett.

Kilde: `docs/systemer/priser-og-salg.md` («5.4 Priser, kvalitet og salg»); `src/js/core/04-crew.js` (`OPPG`, `payMates`); `src/js/ui/07c-handbook.js` (`mannskap`, `oklott`)

### Hvordan kjøper jeg en større båt?

Båthandelen på verftet viser hva du har råd til, og hva som følger med av lasterom, køyer og mannskap. Banken låner deg en stor del av prisen når du har levert noen ganger, og resten må du ha selv som egenkapital. Gir du den gamle båten i innbytte, betales lånene på den først. «Neste mål» på telefonen viser det neste steget.

Kilde: `docs/systemer/baater.md` («5.1 Båter og utstyr»); `src/js/core/03-simulation.js` (`deal`, `takeLoan`, `LOANS`); `src/js/ui/07c-handbook.js` (`neste`)

### Hva er forskjellen på kontoene i banken?

Brukskontoen er pengene du handler for. Skattekontoen setter av til skatten etter hver levering, så den ikke kommer som en overraskelse. Sparekontoen gir rente, og pengene der regnes som egenkapital når du kjøper neste båt. Regnskapet i banken viser årets inntekter og kostnader.

Kilde: `docs/systemer/priser-og-salg.md` («5.4 Priser, kvalitet og salg»); `src/js/core/03-simulation.js` (`BANK`, `bankAfterIncome`, `eqCash`); `src/js/ui/07c-handbook.js` (`okskattekonto`, `okspare`, `okregnskap`)

### Kan kontoen gå i minus?

Bare med kassekreditt. Den får du når du har nok års fartstid, eller når rederiet er et AS. Da kan kontoen gå i minus inntil rammen, men det koster rente. Over rammen, eller i minus uten kassekreditt, kan du ikke kjøpe noe.

Kilde: `docs/systemer/priser-og-salg.md` («Kassekreditten kommer med fartstid»); `src/js/core/03-simulation.js` (`kkOpen`, `kkLimit`, `spendable`); `src/js/ui/07c-handbook.js` (`okkk`)

### Hva koster det å bli slept inn?

Det første slepet er gratis, og fangsten får du beholde. Etter det koster et slep spillkroner, og et nødanrop i farlig sjø koster mer og fangsten går tapt. Medlemmer av redningstjenesten i spillet betaler ikke for slep. Alt står i Redning-appen.

Kilde: `src/js/core/05-vessels.js` (`rescue`, `rescueBase`); `src/js/core/02-species-gear.js` (`PRICE`); `src/js/ui/phone/09-vaer-post-salg-redning.js` (`Ring etter slep`); `src/js/ui/07c-handbook.js` (`redning`)

### Hvorfor er jeg trøtt, og hvor hviler jeg?

Skipperen har energi og må hvile. Har båten køyer, sover du der til ankers eller ved kai, eller til sjøs når noen av mannskapet har vakta. Uten køyer sover du i land: i naustet i hjemhavna eller på en rorbu. Langt hjemmefra kan du leie rorbu for natta.

Kilde: `docs/systemer/folk-om-bord.md`; `src/js/core/15-energy.js` (`energyMinute`, `rorbuTip`); `src/js/core/07d-rorbu.js` (`RORBU`); `src/js/ui/07c-handbook.js` (`energi`, `rorbu`)

### Hva er Driftsplanen?

Driftsplanen lar båten fiske, levere og hvile på egen hånd, også når spillet er lukket. Du velger et sted, en ring du setter i kartplotteren, og et redskap fra det som er om bord, og trykker Start. Uten deg om bord trenger den en skipper og en styrmann. Den står under Om bord › Mannskap og drift og i Driftsplan-appen på telefonen.

Kilde: `docs/systemer/driftsplan.md`; `src/js/ui/07c-handbook.js` (`drift`)

## 5. Fiskarlaget

### Hva er et fiskarlag, og hvordan blir jeg med?

Et fiskarlag er et lag spillerne stifter selv, med et navn og en farge, for hele kysten. I appen «Fiskarlag» på telefonen kan du stifte et lag (gratis, og du blir formann) eller finne et lag og trykke «Bli med» eller «Søk om plass». Gjester må registrere seg først.

Kilde: `docs/systemer/skyen-og-felles-verden.md` («Fiskarlag 2: lagene spillerne stifter selv»); `src/js/ui/10x-lag.js` (`LAG2`, `Stift et lag`, `Finn et lag`)

### Hvor mange kan være med i et fiskarlag?

Et lag har plass til 30 medlemmer som har vært i spillet de siste 30 døgnene. En som har vært borte lenger, står «på land», beholder plassen og teller ikke mot de 30. Ingen kastes ut fordi de er borte.

Kilde: `docs/systemer/skyen-og-felles-verden.md` («Fiskarlag 2: lagene spillerne stifter selv»); `supabase/migrations/20261207200000_lag2.sql` (`lag2_n`)

### Hvilke verv finnes i laget?

Laget har én formann, et styre på inntil tre, og medlemmer. Formannen setter styret, gir vervet videre og bytter navn; styret tar inn dem som søker, og inviterer. Har formannen vært borte i 14 døgn, går vervet til en annen som er aktiv, og den gamle formannen går inn i styret om det er plass.

Kilde: `docs/systemer/skyen-og-felles-verden.md` («Fiskarlag 2: lagene spillerne stifter selv»); `supabase/migrations/20261207200000_lag2.sql` (`lag2_fix`, `lag2_heir`); `src/js/ui/10x-lag.js` (`Formann`, `Styret`)

### Kan laget snakke sammen?

Ja. Laget har sin egen kanal med fritekst på inntil 420 tegn per melding, bare for medlemmene. Med VHF-tale kan laget også snakke sammen på lagets kanal langs hele kysten. Gjester kan ikke skrive.

Kilde: `docs/systemer/skyen-og-felles-verden.md` («Fiskarlag 2: lagets kanal og laget i kartet»); `supabase/migrations/20261208000000_lag2_kanal.sql` (`lag2_chat`); `src/js/ui/07c-handbook.js` (`vhftale`)

### Hva er lagets avtaler med mottakene?

Formannen og styret kan tegne avtaler: én art til ett mottak innen uka er omme, i tre størrelser (en fjerde for lag med høyt nivå hos mottaket). Fyller laget avtalen, får de som leverte på den, et tillegg på verdien som øker med størrelsen, og halvparten om laget kom til 60 %. Minst tre medlemmer må hver ha levert sin del. Uka går fra mandag 06:00 til søndag 20:00 norsk tid.

Kilde: `docs/systemer/skyen-og-felles-verden.md` («Fiskarlag 2: avtalene med mottakene»); `src/js/core/09r-lag.js` (`LAG_AVT`, `lagAvtPct`, `lagAvtF`)

### Hvordan tjener laget poeng i lagets uke?

Hvert medlem gir laget 1 poeng for hver prosent av fem fulle lasterom hun leverer i uka, høyst 100 poeng, hvor som helst på kysten. Den som ikke leverer, gir 0 og trekker ingen ned. Laget når trinn ved 300, 800 og 1 500 poeng, og når uka er omme, får hvert medlem med minst 20 poeng en premie for trinnet laget nådde.

Kilde: `docs/systemer/skyen-og-felles-verden.md` («Fiskarlag 2: lagets uke og topplista for lag»); `src/js/core/09r-lag.js` (`LAG_UKE`, `lagPoeng`, `lagTrinn`, `lagUkeKr`)

### Hva viser topplistene?

Toppliste-appen viser de beste langs hele kysten: kilo og kroner denne uka, totalt siden start, og fartstid. Lagene har sin egen toppliste for uka. Gjester er ikke med på topplistene; de ser bare sine egne tall.

Kilde: `docs/systemer/skyen-og-felles-verden.md` («Gjestene og den felles verdenen»); `src/js/ui/10h-world.js` (`worldTop`); `src/js/ui/07c-handbook.js` (`topp`)

## 6. Veiledningen

### Må jeg gjennom veiledningen «Første tur»?

Ja. «Første tur» gjelder alle nye spill og kan ikke hoppes over. Lukker du spillet underveis, fortsetter den der du slapp.

Kilde: `docs/systemer/opning-og-veiledning.md` («5.16 Veiledningen «Første tur»»); `src/js/ui/07b-first-trip.js` (`TSTEPS`, `tutStep`)

### Hva lærer jeg på første tur?

Du starter i fars naust, åpner kartplotteren og legger en rute til ringen på feltet. Så kaster du loss, juksa fisker til fiskekaret er fullt eller du trykker Stopp (du kan jukse selv), du legger ruta til mottaket med Autonav, leverer og får sluttseddelen. Til slutt får du tilbud om å registrere deg, og målet før tur 2 er å fylle iskassa.

Kilde: `docs/systemer/opning-og-veiledning.md` («O4: hjem og mottaket»); `src/js/ui/07b-first-trip.js` (`TSTEPS`, `route1`, `cast1`, `route2`, `slip`, `goal`)

### Jeg står fast i veiledningen. Hva gjør jeg?

Se etter ringen og boksen med tipset: de peker på det neste du skal trykke på. Er «Kast loss» grå, står det over knappen hva den venter på, for eksempel at du må legge et punkt i ringen først. Er telefonen åpen, må du lukke den først. Laster du siden på nytt, fortsetter veiledningen på samme steg.

Kilde: `docs/systemer/opning-og-veiledning.md` («O2: fram til første napp»); `src/js/ui/07b-first-trip.js` (`tutStartWhy`, `tutStep`, `Lukk telefonen først`)

### Hvorfor mangler det knapper og apper på første tur?

Under første tur er bare det du trenger, åpent. «Kast loss», nye rutepunkter og levering virker bare på sine steg. Butikk, Bygd (med puben), Verft og Om bord er skjult til veiledningen er ferdig, og du leverer bare på mottaket for første tur.

Kilde: `docs/systemer/opning-og-veiledning.md` («5.16 Veiledningen «Første tur»»); `src/js/ui/07b-first-trip.js` (`tutAllow`)

### Er den første isen gratis?

Ja. Den første fyllingen av iskassa etter første levering tar mottaket. Fyll under Mottak, så Is, før du går ut på tur 2.

Kilde: `docs/systemer/opning-og-veiledning.md` («O4: hjem og mottaket»); `src/js/ui/07b-first-trip.js` (`tutFinish`, `iceFree`); `src/js/ui/07c-handbook.js` (`is`)

### Hva skjer etter første tur?

Etter første tur kommer tipsene ett og ett, første gang noe nytt skjer, med knappene «Skjønner» og «Jeg kan dette». Alle tipsene ligger også i appen Håndboka på telefonen, med søk, og «Vis meg» peker på knappen det gjelder. Tur 2 legger du selv: trykk i kartet der du vil fiske, eller la Autonav finne leia.

Kilde: `docs/systemer/opning-og-veiledning.md` («5.16 Veiledningen «Første tur»»); `src/js/ui/07c-handbook.js` (`HB`, `HBUI`, `hbDone`, `hbSkip`, `rute`)

### Hva er fartstid og nivå?

Fartstida er nivået ditt: hvert år fartstid er et nivå. Du tjener den til sjøs og ved hver levering. Du har egne ferdigheter i juksa, line, garn, teiner, sløying og ising, og de vokser med jobben du gjør om bord, opp til et tak som stiger med årene. Se Milepæler › Merker.

Kilde: `docs/systemer/skyen-og-felles-verden.md` («4.24 Fartstid og «Mens du var borte»»); `src/js/core/09e-fartstid.js` (`FS`, `fsOf`, `fsMinute`, `fsLand`); `src/js/ui/07c-handbook.js` (`niva`)

## 7. Lagring og tida som går

### Lagres spillet av seg selv?

Ja. Spillet lagres av seg selv mens du spiller og når du lukker det. Er du registrert, lagres det også i skyen. Som gjest ligger spillet bare i denne nettleseren til du registrerer deg.

Kilde: `docs/systemer/skyen-og-felles-verden.md` («4.20 Skyen: innlogging, skylagring, måling og admin-dashbordet»); `src/js/ui/02-format-state.js` (`save`); `src/js/ui/10f-cloud.js` (`cloudSync`, `guestStart`)

### Går tida når spillet er lukket?

Ja. Det Store Blå har én felles verden og én felles klokke for alle, og den går seks ganger så fort som ekte tid, også når skjermen er av og spillet er lukket. Været, tidevannet og årstidene følger den samme klokka.

Kilde: `docs/systemer/skyen-og-felles-verden.md` («4.21 Felles verden V1–V3: én klokke, én sjø og spillerne på kartet»); `src/js/core/01-world.js` (`WCLOCK`, `GAME_RATE`, `worldT`)

### Hva skjer med båten mens jeg er borte?

Når du åpner spillet igjen, spilles tida du var borte, høyst de siste to ukene på spillets klokke (litt over to ekte døgn). Har båten en driftsplan, har hun fisket, levert og hvilt på egen hånd imens. Rapporten «Mens du var borte» viser hva som ble levert, og de siste hendelsene. Fangst som ble liggende om bord, er blitt eldre.

Kilde: `docs/systemer/skyen-og-felles-verden.md` («4.24 Fartstid og «Mens du var borte»»); `src/js/ui/08-actions.js` (`catchUp`, `WORLD_SIM_MAX`, `awayStart`, `showAway`); `src/js/ui/07c-handbook.js` (`drift`)

### Tjener jeg fartstid mens jeg er borte?

Ja, men mindre: tida borte og leveringer mannskapet gjør uten deg, teller en firedel. Til gjengjeld blir du uthvilt: hver ekte time borte gir to spilltimer med dobbel fartstid til sjøs, opp til et tak. Hvilen brukes bare opp til sjøs og forsvinner ikke.

Kilde: `docs/systemer/skyen-og-felles-verden.md` («4.24 Fartstid og «Mens du var borte»»); `src/js/core/09e-fartstid.js` (`FS`, `fsRested`)

## 8. Autonav, grunnstøting og vær

### Hva er Autonav?

Autonav legger ruta for deg. Trykk «Autonav» i kartplotteren og så på stedet eller havna du vil til, og ruta legges langs leia med avstand til land og grunner. Båten går først når du trykker «Kast loss». Du kan også tegne ruta selv ved å trykke i kartet.

Kilde: `docs/systemer/autonav.md` («5.15 Ruteplanleggeren og Autonav»); `src/js/core/11-route.js` (`leiaFind`); `src/js/ui/03b-route.js` (`rAuto`)

### Kan båten gå på grunn?

Ja. Går båten på land, på et skjær eller på for grunt vann, står hun på grunn. Skaden følger farten og bunnen: på sand blir det oftest skrammer, på fjell kan skroget bli skadet eller slått inn så det lekker. Dekksdagboka sier hvor det skjedde og hva som ble skadet.

Kilde: `docs/systemer/fysikk-og-styring.md`; `src/js/core/01-world.js` (`runAground`); `src/js/core/16c-hull.js` (`hullGround`)

### Båten står på grunn eller sitter fast. Hva gjør jeg?

Åpne Redning-appen. «Sitter båten fast?» flytter båten ut på trygt vann like utenfor, gratis, og kan brukes igjen etter noen minutter. Viser appen kortet «Flytt båten av grunnen», flytter det båten ut med skroget som før grunnstøtingen, også gratis. Du kan også be om slep til nærmeste verft.

Kilde: `src/js/ui/phone/09-vaer-post-salg-redning.js` (`Sitter båten fast?`, `Flytt båten av grunnen`); `src/js/core/05-vessels.js` (`unstuck`, `agFree`, `rescue`)

### Hvor ser jeg værmeldingen?

Vær-appen på telefonen har varselet for de neste 48 timene på spillets klokke, farget etter hva båten din tåler. Rutelista i kartplotteren viser også sjøen langs hver etappe. Se på varselet før du går ut.

Kilde: `docs/systemer/autonav.md` («5.15 Ruteplanleggeren og Autonav»); `src/js/ui/phone/09-vaer-post-salg-redning.js` (`48 timer`); `src/js/core/03-simulation.js` (`riskLevel`, `fcWind`); `src/js/ui/07c-handbook.js` (`vaer`)

### Hvorfor går ikke båten ut, eller hvorfor snudde hun?

Hver båt har en grense for hvor høy sjø hun tåler. Er sjøen over grensen ved kaia, utsettes avgangen en time om gangen, høyst tolv timer. Kommer sjøen opp mot grensen der båten er, snur hun av seg selv og søker ly (ikke når du styrer selv). Det er været i den felles verdenen, likt for alle, og Vær-appen viser når det gir seg.

Kilde: `docs/systemer/vaer-og-hav.md` («5.20 Vær og hav»); `src/js/core/05-vessels.js` (`seaLim`, `SEA_SAFE`, `Avgangen er utsatt en time`); `src/js/ui/07c-handbook.js` (`vaer`)

### Hva skjer når uværet kommer langt til havs?

En havbåt, og en båt som har langt til nærmeste kai, legger seg bi der hun er, med baugen mot sjøen, i stedet for å gå mot land. Hun holder plassen og fortsetter ruta når det har løyet en stund.

Kilde: `docs/systemer/autonav.md` («4.12j Ligge bi i uvær»); `src/js/core/05-vessels.js` (`lieTo`, `lieToStep`, `RIDE`)

## Sjekket mot koden

En retting som endrer en fil FAQ-en bygger på (`python3 tools/ci/faqsjekk.py --liste`) uten at noe svar blir galt, fører én linje her: datoen, fila, `klynge:<id>` eller `tilbakemelding #N`, og at avsnittene som siterer fila, er lest og holder. Blir et svar galt, rettes avsnittet i stedet.

- 11.12.2026: fila skrevet fra systemdokumentene og koden (steg 221, G3 i `docs/planer/grunnmuren.md`).
- 14.12.2026: `src/js/ui/10f-cloud.js` (`cloudSync`, redningen etter to låste oppstarter tar ikke en kontokopi mer enn ti minutter bak spillet her), tilbakemelding #989: avsnittet «Lagres spillet av seg selv?» er lest og holder.
- 19.12.2026 – `src/js/core/10-gear.js`, tilbakemelding #1419. De åtte avsnittene som viser til fila er lest og holder. Avbrutt egning endrer ikke hvor agn selges eller hvilke agn spilleren kan velge.
- 25.12.2026: `src/js/ui/10f-cloud.js` (`acctCheck` spør når kontoen er en annen enn den spillet på enheten hører til), tilbakemelding #1607: avsnittet «Lagres spillet av seg selv?» er lest og holder.
- 25.12.2026: `src/js/ui/10f-cloud.js` (`guestAskOld`, kortet «Logg inn på kontoen din» for et spill som hører til en konto), tilbakemelding #1804: avsnittet «Lagres spillet av seg selv?» er lest og holder.
- 24.12.2026: `src/js/ui/08-actions.js` (`tick`, båten seiler med også når spillet var i bakgrunnen et minutt eller to), tilbakemelding #1246: avsnittene «Hvordan leverer jeg fangsten?» og «Hva skjer med båten mens jeg er borte?» er lest og holder.
- 26.12.2026: `src/js/core/05-vessels.js` (`towRoutes`, slepet går til verftet med kortest vei langs sjøen, og lengden vises) og `src/js/ui/phone/09-vaer-post-salg-redning.js`, tilbakemelding #1582: avsnittene som viser til filene, er lest og holder; slepet går fortsatt til nærmeste verft, nå målt langs sjøveien.
- 26.12.2026: `src/js/core/05-vessels.js` (`vesselStep`, et trekk eller en setting båten har forlatt, stoppes, og resten står i sjøen), tilbakemelding #1707: avsnittene som viser til fila, er lest og holder.
- 28.12.2026: `src/js/ui/10f-cloud.js` (`cloudConflict` og `cloudSync`, et eldre vindu på samme enhet legger ikke en gammel lagring over den nye på kontoen), tilbakemelding #1976: avsnittet «Lagres spillet av seg selv?» er lest og holder.
- 29.12.2026: `src/js/ui/10f-cloud.js` (`cloudRpc`, en fornying av innloggingen som WorkOS ikke kan svare på nå, regnes som serverfeil og ikke som utløpt innlogging), `klynge:8cf4a6d5`: avsnittet «Lagres spillet av seg selv?» er lest og holder.
