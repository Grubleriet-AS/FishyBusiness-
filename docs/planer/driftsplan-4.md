# Driftsplan 4: skipperen driver båten, du driver rederiet (plan 30.12.2026)

Status: **D4-1a (målingen) er ferdig 31.12.2026** og venter på at Jonas ser tallene (`driftsplan-4-maaling.md`; forslaget delt i tre står etter D4-1). Han sa ja til 1a 30.12.2026, med A på V1–V5. **D4-1b er ferdig 01.01.2027** og ligger på testadressen (`start/D4-1b.md`, «Status»): Jonas svarte selv «Ja, 1b og så 1c» 31.12.2026 (de sju rettingene og de mindre, én om gangen med før- og ettertall, til testadressen når testene og Codex' kontroll er grønne; det som endrer lagringene, ser han før det tas inn; balansen er ikke godkjent; ingenting til produksjon uten hans ja). **D4-1c, ventetiden, er ferdig 02.01.2027** og ligger på testadressen (`start/D4-1c.md`): omtrent halvert etter et døgn eller mer, en tredel kortere etter en natt, og målene er ikke nådd. D4-2 har startmelding (`start/D4-2.md`) og starter når Jonas sier ja. Åttende utgave, etter innspill fra Codex (videresendt av Jonas), prøvd mot koden og tallene.

## 1. Hva Jonas ba om

Jonas 30.12.2026, etter gjennomgangen av de mest ønskede endringene fra spillerne (driftsplanen lå øverst):

> «Ja, oss legge en skikkelig plan for hva vi ønsker at driftsplan skal bli for noe, og hva som er mulig. Kom gjerne med forslag»

> «Det vi må huske er at driftsplanen skal være idle-elementet av spillet og at et stort element av spillet er at spillere bygger rederier med flere båter, så at driftsplanen fungerer sømløst med alle båter, antall båter, alle redskap, alle arter og alt sånt er essensielt tenker jeg.»

Det er det samme som visjonen (`docs/systemer/visjon.md`): «Hver båt har skipper og driftsplan. Flåten fisker, leverer og fyller drivstoff og is mens spilleren er borte.»

## 2. Målet

**Skipperen driver båten, du driver rederiet.** Du sier hvor og med hva, og båten går til du sier noe annet. Du kan gi en ordre om det du bryr deg om, og resten gjør skipperen. Kommer du tilbake etter en natt, har alle båtene arbeidet, og du ser hva hver av dem gjorde og hva som trenger deg.

Spilleren skal kunne være **fisker** (kjøre båten selv), **skipper** (bestemme hvordan én båt drives) og **reder** (styre flåten), og gå mellom dem når som helst (Codex' inndeling).

Sju regler for alt som bygges her:

1. **To valg er nok.** Sted, redskap, Start. Ingenting nytt må besvares før start.
2. **En båt står aldri uten grunn.** Enten går hun, eller så står det hva som mangler, med en knapp som ordner det.
3. **Det som gjelder én båt, må tåle fem.** Med fem båter og åtte innstillinger er det førti ting å holde styr på. Rederiet viser derfor unntakene, og et oppsett kan kopieres.
4. **Den som kan fiske, tjener mer enn den som bare trykker Start** (designmålet i `docs/planer/balanse-redskap.md`). Ordrene er der kunnskapen gir uttelling.
5. **Skipperen følger ordren, han legger ikke strategien.** Han finner fisken i ringen, bedre jo mer erfaring og jo bedre ekkolodd (finnes: `DRP3.sok.sig`, `plan3Reader`). Han velger ikke ringen, arten eller mottaket som betaler best, og han foreslår aldri et bedre sted.
6. **Redskap i sjøen har alltid en plan.** Ingen endring, pause eller sletting får skipperen til å glemme det som står ute.
7. **Ingen våkner til nye ordre.** Planene som finnes, går videre som før. Det som er nytt og bruker penger eller overtar båten, er av til spilleren har svart, eller gjelder bare det som skjer etter oppdateringen.

## 3. Hvordan det er i dag

### Tallene

Bruksdata fra spillere med samtykke, 23.–30.12.2026 (`events`: `plan_day`, `plan_stop`, `plan_wait`), og `players`:

| Hva | Tall |
|---|---|
| Spillere med en driftsplan i gang | 435 av 691 |
| Hele plandager der planen selv hadde båten under en halv time på sjøen | 2 023 av 10 013 (20 %) |
| … mest fordi spilleren kjørte sin egen rute | 1 531 dager hos 208 spillere |
| **… da sto båten virkelig, av andre grunner** | **492 dager (5 %)** |
| … mest fordi hun ventet på været | 235 dager hos 143 spillere |
| … mest fordi planen ikke fant noe å gjøre | 115 dager hos 45 spillere |
| Pauser, og hvor mange som startet igjen innen to minutter | 8 529, og 5 024 (59 %) |
| Spillere med mer enn én båt (lagringene, alle spillere) | 105 av 1 407 |
| … med plandata, og som til vanlig har alle båtene på planen | 62, og 10 |
| … som eier minst én båt med plass til bare én (skiff, trebåt, snekke, teinekatamaran) | 59 av 105 (70 av 259 båter) |

Tre ting følger av dette:

- **Planen er mer pålitelig enn første utgave sa.** «Tatt over» er i alle 3 658 tilfellene at spilleren la sin egen rute, ingen tok roret for hånd. Hos spillere med én båt varte 425 av dem over ett spilldøgn, til sammen 45 703 spilltimer. I 82 (65 spillere, 8 967 timer, 20 %) hadde båten verken levert eller gått ut det siste døgnet eller mer. **Resten er for det meste folk som spiller selv.** Den glemte tida er omtrent like stor som ventingen på været.
- **Folk stopper planen for å endre den.** Ringen og redskapet er låst mens den går, og hver stopp avbryter turen der båten er.
- **Rederiene kjører ikke alle båtene på plan, og en del av grunnen er regelen om mannskap.** Uten deg om bord krever planen skipper og styrmann (`plan2CrewWhy`), så en båt med plass til én går bare når du er på den. Av rederiene uten en slik båt har 6 av 24 alle på plan, med én 4 av 32, med to eller flere 0 av 6. Tallene er små, og det forklarer ikke alt.

### Det spillerne ber om

Spillere som har skrevet det i spillet (39 ulike til sammen, 24 av dem siden 16.12.2026). I tillegg har seks skrevet om driftsplanen på Discord, mest om mottaket og vaktene:

| Ønske | Spillere | I motoren i dag |
|---|---|---|
| Fisk bedre i ringen, tegn eller gjør den større | 11 | Ringen er fast per redskap, båten søker med ekkoloddet |
| Velg fiskemottak (#784) | 11 | Finnes (`o.land.port`), men planen velger |
| Velg hvor lenge redskapet står | 7 | Finnes per felt (`q.soak`), fast 8 t line, 24 t garn, 48 t teiner |
| Flytt ringen eller velg neste felt uten å stoppe, flere ringer | 4 | Mangler. To ringer bare med juksa |
| Velg når den leverer | 4 | Finnes (hver tur, hvert N. døgn, full last), men planen velger |
| Velg avgang, dagdrift eller døgndrift | 4 | Finnes (`o.dep`, `o.rhythm`), men planen velger |
| Gå ut i mer sjø med de større båtene | 3 | Fast tak på 2,5 m (`P3_SEAMAX`), også for kystbåtene på 15 og 21 m |
| Fisk etter en bestemt art, sjøkreps eller leppefisk | 2 | Bare gjennom redskap, agn og utstyr |

**Det meste er altså mulig uten ny motor.** Driftsplan 2 hadde valgene, og Driftsplan 3 fyller dem ut selv.

### Hva planen dekker

| | Virker | Virker ikke, eller ikke sett |
|---|---|---|
| **Redskap** | Juksa, line, garn, teiner, autoline, snøkrabbeteiner | Leppefiskteiner (planen teller dem ikke, `ownedUnits`). Snurrevad kommer med S5 i `snurrevad.md`; trål og not er ikke til salgs |
| **Flere redskap** | Ett, og juksa ved siden av | Line og garn i samme plan (`rigBlock` krever tom sjø før omrigging) |
| **Arter** | Alt redskapet tar | Å velge målart. Sjøkreps og hummer er med i søket, men er ikke prøvd over flere døgn |
| **Båter** | Fra skiff til havbåtene | Båter med plass til én går bare med deg om bord |
| **Flere båter** | Hver båt har sin plan, og Rederi viser «Nå» og varslene | Ingen felles oversikt over planene, ingen kopiering. `fleet2test` går en uke med to båter; jeg fant ingen test der flere enn to går på plan sammen |
| **Båtbytte** | Planen advarer når båten mister fisket uten deg (`06g-plan2.js`, kontrollen) | «Ta roret» på Rederi bytter båt uten å si hva den du forlater, mister (`vboard` i `14-act.js`; `access()`, `openVesselId`, `S.tripOwner`) |
| **Penger** | Is og diesel kjøpes av seg selv | Kjøpene kan bruke kassakreditten (`spendable`), uten noen reserve |
| **Stell** | Diesel, is, agn, egning, bøting ved kai | **Motorservice:** må bestilles for hånd på verftet for hver båt |
| **Borte lenge** | Inntil 14 spilldøgn (56 ekte timer) spilles av | Er du borte lenger, hoppes resten over (`WORLD_SIM_MAX`). 176 av 716 spillere hadde minst ett opphold over 56 timer 19.–30.12. (målt på sidelastinger, så omtrentlig) |

## 4. Fasene

Hver fase er én økt om ikke annet står, og hver er nyttig alene. **Alle fasene prøves på flere båter, alt redskapet planen støtter, og i sør, midt og nord.**

### Grunnregelen for alle fasene (Codex 31.12.2026)

**En plan som går, står aldri fast uten at den selv kommer seg ut av det eller sier fra.** Hun er alltid i én av fire tilstander:

| Tilstand | Eksempel |
|---|---|
| Arbeider | trekker, fisker, sløyer, leverer |
| Venter med en grunn | vær, ståtid, hvile, åpningstid |
| Løser et problem | ny vei, avbrutt arbeid, hvile |
| Trenger deg | penger, folk, utstyr, et valg |

**Hun venter bare på noe som kan endre seg av seg selv** (Codex 31.12.2026): været, ståtida, et mannskap som blir uthvilt. Du får aldri mer energi ved en kai uten seng, så det er ikke en ventegrunn, men et problem å løse: båten går til nærmeste sted der du får sove, når sjøen tillater det. Finnes det ikke, sier skipperen hva som mangler.

«Arbeider» betyr at arbeidet går framover. I dag sier `plan2Tick` «sea» også når ingenting skjer, så vakten på stillstand (`P2LOG.stall`) ser det ikke. Målingen har derfor en egen sjekk: redskapsarbeid uten framgang i over tre timer er FEIL.

### D4-1: Båten går alltid (to til tre økter)

**D4-1a, målingen, ingen endring i spillet.** Resultatene står i `driftsplan-4-maaling.md`. Dagens versjon (`4c04f34`) er sammenligningen; den kan bygges på nytt når som helst (`KYST_DIST`), så før- og ettertallene kommer fra samme test og samme utgangspunkt. Per båt og redskap: netto per spilldøgn, timer på fiske, stillstand og grunnen, forsinkede trekk, drivstoff, åpent mot lukket, og tida det tar å spille av en natt med 1, 2, 5 og 10 båter. Hver kjøring gjentas til spennet er kjent (til punkt 2 i steg 267 er rettet, spriker like kjøringer med opptil 1,6 %). Jonas ser tabellen før rettingene.

**De vanskelige tilfellene,** ett rederi per tilfelle, ikke ganget med alle båtene: fem båter trenger diesel og det er penger til tre; to like båter med ulikt utstyr og ulik plan; motorstopp på én av ti; båtbytte mens en annen plan lages; kvoten blir full med garn i sjøen, også når fangsten er større enn fleksen (da inndras resten, som i dag); spillet lukkes midt i setting, trekking og lossing; årsskifte mens spilleren er borte.

**En feil på én båt stopper aldri de andre (eget krav).** Det holder ikke i dag: `eachVessel` (`03-simulation.js`) har ingen sperre, så kaster én båts minutt en feil, får båtene etter henne i lista ikke sitt, minutt etter minutt. Codex har gjenskapt det med fem båter, og et pengetrekk gjort rett før feilen ble stående. Bare å fange feilen og fortsette er derfor ikke nok: samme minutt ville blitt prøvd, og betalt, om igjen. Forslaget til D4-1b: kassa, fangsten og kvoten noteres før hver båts minutt. Feiler minuttet og ett av tallene er endret, legges båten i ro med en gang, uten nytt forsøk; er ingenting endret, får hun ett forsøk til. **Hun ligger i ro også etter at spillet er lagret, lukket og åpnet igjen** (Codex 31.12.2026), til spilleren selv starter henne; det krever et lagret felt, så den PR-en får Jonas' ja. I ro er planen på pause, feilen går én gang til feillista med båttype og hva hun gjorde (ikke hvert minutt), Rederi viser at hun trenger deg, og de andre går videre.

**Regnskapet skal stemme i hvert tilfelle,** også uten feil: kassa endres bare med summen av alle posteringene (testen følger `bookAll` gjennom hele kjøringen, det eneste stedet `S.cash` endres; kontoutskriften holder bare 250), fisken fanget er lik det som er om bord, levert, inndratt og kastet, det som er levert, er lik det som er ført på kvoten, på bifangsten og på ferskfiskordningen pluss det inndratte, etter spillets egne regler og med fleksen ved årsskiftet, og lagringen gir samme tall når den lastes på nytt.

**D4-1b, rettingene,** med de samme tallene etterpå. Ingen bevisste endringer i balansen; nettoen vises i prosent og kroner. Endres den med mer enn 10 % for en båt og et redskap, eller går hun fra underskudd til overskudd eller omvendt, vises det Jonas for seg.

- **Én retting om gangen,** hver med sin egen PR og før- og ettertall for båtene den gjelder, så det synes hvilken som endret fangst eller økonomi (Codex 31.12.2026).
- **Bemanningen vurderes på nytt når den endres** (Codex 31.12.2026): båtbytte, ansatt eller sluttet, syk eller fri, og flyttet mellom båtene. Holder ikke folkene til døgndrift lenger, trekker og leverer skipperen det hun har, går over til dagdrift og sier fra. Målt 31.12.2026: havsjarken tjener 10 000–157 000 kr mindre på 30 spilldøgn med dagturer enn når hun beholder døgndriften på tre mann, så rettingen koster spilleren inntekt, og Jonas ser tallene før den går ut. **Planen og vaktene teller de samme folkene** (Codex, bekreftet i koden): `plan3Rhythm` teller dem som er om bord (`crewAboard`), mens `plan2WatchTick` teller hele mannskapslista, også den som har fri, er i land eller bare er med noen dager, og setter ham på vakt. Én felles funksjon, brukt begge steder. **Advarselen ved båtbytte kommer i samme PR** (Codex; flyttet hit fra D4-2): se punktet «Båtbyttet sier hva det koster» der. Får hun folk nok, går hun ikke over til døgndrift av seg selv før ved neste havn.
- **Når skipperen eller styrmannen mangler** (Codex 31.12.2026): er det nok folk igjen, utnevner planen den best egnede til det som mangler, også begge, og sier fra (`plan3Roles` gjør det alt når planen lages). Har den ene fri, tar en annen over så lenge, og rollen går tilbake; i dag venter båten. Er det for få igjen, sier meldingen det, med knappen til Mannskapsbørsen; i dag ber den deg utnevne noen du ikke har. Et mannskap som ansetter selv, etter dine krav til erfaring og lønn, er en senere og frivillig ordre: den bruker pengene dine.
- **Rekkefølgen** (Codex og Claude 31.12.2026): (1) de to som låser båten for godt: fullt bløggekar med utslitt mannskap, og ventingen på en hvile du ikke kan få ved kaia (funnet 31.12.2026, begynnerbåtene), (2) redskap som aldri trekkes, og meldingene om det, (3) feil på én båt som stopper de andre eller betaler to ganger, (4) «Finner veien …», (5) båtbytte, bemanning og feil redskap (også at planen utnevner en ny styrmann når den gamle slutter og flere er igjen), (6) resten.
- **Juksa, teiner og de andre balanseres ikke her.** Når feilene er rettet, måles et lite utvalg båter på nytt i mars, juni, september og desember, også sjøkreps og juksa mellom trekkingene.

- **Først steg 267** (klart i køen, valgene tatt 16.12.2026): lik fangst åpent og lukket. I et konstruert forsøk der hvert veisøk svarte 25 sekunder for sent, mistet båten en hel tur (429 mot 1 535 kg, `docs/planer/fangst-lik.md`, `lukketvt`). Punkt 1 av 5 er ferdig.
- **Dekningstesten** (ny `tests/plandekning.py`): hver båt til salgs med hvert redskap hun kan ha, tre steder, sju spilldøgn, åpent og lukket. Én linje per kombinasjon: leveringer, timer stille og hvorfor. Tabellen er fasiten for «virker med alt». Den går om natta, ikke ved hver endring.
- **Rederier på 1, 2, 5 og 10 båter,** borte i 8, 24 og 56 timer: hvor lang tid det tar å spille av fraværet på en strupet prosessor. Tallet avgjør V6.
- **Veien fra én til to båter,** regnet med spillets egne regler (`deal`, `buylic`, regelen om åpen gruppe i `14-act.js`): hvem kan kjøpe, hvem stoppes av kvoterett, egenkapital eller gjeld, hvem har også råd til skipper, styrmann, redskap og drift, og hvor mange driver begge etter en uke. Foreløpig, av 1 149 spillere med én båt som er ferdige med veiledningen (154 til er midt i den):
  - **890 har ingen kvoterett** og får ikke kjøpe en ekstra båt under 11 m i det hele tatt («Et rederi kan bare ha én båt i åpen gruppe»). Veien deres er en båt med kvoterett: plastsjarken med rett koster rundt 4,5 mill., og med Kystfondet trengs rundt 231 000 kr selv. 80–198 har økonomien til det; blad B kreves i tillegg og er ikke telt.
  - **Da mister den gamle båten plassen i åpen gruppe,** og kan bare ta torsk, hyse og sei som bifangst (`openVesselId`).
  - **259 har kvoterett.** Plastsjarken uten egen rett krever 175 000 kr selv. 16–88 kan kjøpe den; 139 har egenkapitalen, men stoppes av gjelden.
  - **Lønner det seg?** Rederiets netto per 30 spilldøgn med én båt mot to, etter lott, renter, avdrag, drift og endret kvoteadgang, for de vanligste overgangene: trebåt til trebåt og plastsjark med kvoterett, sjark med kvoterett til sjark og plastsjark uten, og bytte til én større båt i stedet. Målt med spilleren om bord på den ene og på den andre, og med hvor lenge pengene er bundet før de er tjent inn.
  - **Kvoten avgjør tallene:** hver båts døgn vises for seg før den ordinære kvoten er tatt (landet og om bord, grensen V5 går etter), mens hun fisker på fleksen, og etterpå. Ingen tilbakebetalingstid regnes fra 30 døgn; utvalgte rederier spilles et helt år.
  - Spennet kommer av at lagringens sammendrag slår sammen sparekonto og skattekonto. Bruktmarkedet, driftskostnadene og redskapet er ikke med.
- **To rettinger som alt er laget, tas inn:** #1149 (planen langt til havs stoppet på «Velg hvor båten skal ligge hjemme», et valg siden ikke har; 141 ganger hos 8 spillere på en uke) og #1054 (båten går ut og snur for sjøen flere ganger på rad).
- **Meldingene om redskap som ikke trekkes og båter som ikke går ut** gjenskapes og rettes: #2021, #1998, #1957, #1728, #1726, #1674, #1473, #1370, #1333, #1237, #1146, og sak #1112.
- **Hvilen du ikke kan få** (funnet 31.12.2026): `p2MeRestH` svarer 0 timer både når du er uthvilt og når stedet ikke har noen hvile, så planen tror den bare må vente litt til. Gjelder enhver kai uten seng, også hjemhavna planen selv har valgt (`plan3Home` gir et slikt sted dårligere poeng, men utelukker det ikke), og en rorbu du ikke har råd til (Codex, bekreftet i koden). Prøves på tre steder langs kysten, og **på en lagring der båten alt ligger fast**: hun skal komme seg videre etter oppdateringen uten at spilleren gjør noe.
- **«Ingen garn om bord» dag etter dag:** planen sier det én gang, med knappen til det som ordner det. **«På drift» og «tapt» er to meldinger** (Codex 31.12.2026): på drift kan en båt med radar finne det i 48 spilltimer, og skipperen sier hvor lenge; tapt skal meldes til Kystvakten. **Finner en annen båt i rederiet garnet** (Codex), henter båten som mistet det, det av seg selv og går videre. Det virker alt i dag, også med spillet lukket (prøvd 31.12.2026 med teinekatamaranens eneste lenke: funnet 6 km fra feltet etter 20 timer, trukket der 13 timer senere og satt på nytt). Funnet var utløst av prøven; at en båt med radar ser bøyestengene, dekkes av `radartest.py`. I D4-1b blir hele kjeden med to båter en fast test, og skipperen sier «funnet, henter det». Meldingen sier hvem som fant det og hvem som eier det («Nordlys fant garnene til Havbris. Havbris henter dem når sjøen tillater det»), og at planen er slått av når den er det; i dag nevner den ingen båt (`gearFound`). **«Meld tapt redskap» mens det driver** (Codex, bekreftet i koden): knappen står der, og `reportLost` tar redskapet ut av sjøen med en gang, så ingen radar kan finne det. Har rederiet en radar, spør spillet først: hvor mange timer det fortsatt kan finnes, «Vent med å melde» eller «Meld tapt likevel» (ikke «fortsett letingen»: ingen båt leter, radaren ser det når hun kommer nær nok). Uten radar meldes det rett, som i dag (`12-utstyr-redskap.js`, `14-act.js`, `10-gear.js`).
- **Ferdig når, for påliteligheten** (Codex 31.12.2026): måles både samlet og per båt og redskap. En kombinasjon som låser seg gang på gang, er en kritisk feil uansett hvor bra snittet er; i dag hurtigsjarken med line.
- **Antall garn etter det mannskapet rekker** er en endring i oppførselen, ikke en feilretting. Den er målt i 1a (31.12.2026): alt garnet i sjøen er aldri best på 15- og 21-metringen, og den beste mengden gir 2 600–12 900 kr mer i døgnet. Regelen bør være «så mye mannskapet rekker å hente i tide», ikke en fast andel. Avgjøres for seg etter rettingene.
- **Fiskeriet stenger mens planen går** (funnet i målingen 31.12.2026): breiflabbgarn nord for 62° N fra 20. desember. I dag går hun ut hver dag, får nei og går hjem, og taper rundt 2 600 kr hver gang. **Samme regel for alle sesongfiskerier** (Codex), også når fiskeriåret kommer:

  | Sesongen | Skipperen |
  |---|---|
  | nærmer seg slutten | setter ikke noe som ikke kan trekkes før den stenger |
  | stenger | trekker det som står, innenfor reglene, og leverer |
  | er stengt | venter og sier hvorfor, og når det åpner |
  | åpner igjen | går videre av seg selv når ordren fortsatt gjelder |

  Planen leter i dag etter åpningen bare 31 dager fram (`plan2RulesOpenAt`) og stopper helt når den er lenger unna; breiflabben er stengt i fem måneder. Den skal lete et helt år fram. **Finnes det ingen åpning på et år, er det ikke en sesong,** og skipperen venter ikke (Codex: tre ulike meldinger):

  | Situasjonen | Skipperen sier | Planen |
  |---|---|---|
  | Fredet en tid | «Breiflabbfisket åpner 21. mai. Jeg starter igjen da.» | venter |
  | Forbudt på stedet hele året | «Kveitefiske er forbudt i dette området. Jeg trenger et nytt fiskefelt.» | stopper og ber om deg |
  | Rederiet mangler adgang | «Vi har ikke adgang til dette fiskeriet.» Og hva som skal til | stopper og ber om deg |
  **Ventingen skal synes** (Codex): meldingen sier når fisket åpner, også i virkelig tid, og hva ventingen koster i fast hyre, med «Endre driftsplan» og «Vis mannskap». Fem måneder i spillet er rundt 25 virkelige døgn, og styrmannen koster da rundt 62 000 kr med dagens kode.
- **Styrmannens hyre, egen retting med før- og ettertall.** Teksten i spillet og økonomiplanen fra 27.10.2026 (`okonomi/02-design.md`) sier døgndrift; koden betaler hver midnatt så lenge han har rollen. **Regelen** (Codex' tabell, samlet til én setning): hyra løper når båten går døgndrift, fra hun går fra kai til lossing og bunkring etter turen er ferdig.

  | Situasjon | Hyre |
  |---|---|
  | Døgndrift på sjøen, også når hun ligger bi i uvær | ja |
  | Lossing og bunkring mellom turene | ja |
  | Dagturer | nei |
  | Venter ved kai, på sesong, vær eller reparasjon | nei |
  | Planen er på pause ved kai, eller styrmannen har fri | nei |

  Den tjenes opp fortløpende og betales ved midnatt, så ingen sparer dagen ved å stoppe planen rett før. **Det opptjente følger personen** (Codex): bytter han rolle eller båt, eller slutter han før midnatt, gjøres det opp likevel, og det overlever lagring og innlasting. Testen dekker alle fire. Det krever et lite lagret tall per styrmann, så PR-en får Jonas' ja. `plan2WatchTick` duger ikke som svar på «er hun på døgndrift»: den sier ja også ved kai. Teksten i håndboka («for hver dag», `mannskapet.json` og `lott.json`) rettes i samme PR. Utslaget: 12 240 kr på 30 spilldøgn og 148 920 kr i året for hver båt på dagturer.
- **Kveite sør for 62° N** (Codex, sjekket mot Lovdata 31.12.2026): forbudt hele året etter høstingsforskriften § 39. `kveiteClosed` må se på stedet og ikke bare datoen, i fangsten, utstyret og planen. Egen PR med patchnotat, for den tar bort et fiske noen i sør kan drive i dag; hvor mange det gjelder, sjekkes først.
- Filer: `core/06d`, `06g`, `06h`, `06k`. Ferdig når alle kombinasjonene leverer eller sier hvorfor de ikke kan, og åpent og lukket gir samme landinger.

- **De åpne PR-ene i de samme filene først:** #1054 har konflikt bare i kodekartet, som lages på nytt av et skript; de 21 linjene i `06h-plan2-engine.js` og enhetstesten tas inn før steg 267 bygger der. #1176 (Start fordeler redskap kjøpt etter at planen ble laget) tas med.
- **Jonas ser resultatene før D4-2:** tabellen, tida med 10 båter, og hvorfor båter står uten plan.

#### Forslaget til Jonas etter målingen (31.12.2026), delt i tre

**1. Feilrettinger, som han kan si ja til samlet (D4-1b).** Ingen av dem er ment å endre balansen, og hver får sin egen PR med før- og ettertall:

| Nr. | Feilen | Hva den koster i dag |
|---:|---|---|
| 1 | Fullt bløggekar og utslitt mannskap | hurtigsjarken med line låser seg i 17 av 18 uker, og én av fem linebåter i ti-båts-rederiet |
| 2 | Hvilen du ikke kan få | trebåten med garn i sør i 4 av 6 uker; trolig to av fire trebåter i årsprøven. 1 235 av 2 045 lagringer har trebåten, så denne kan treffe flest |
| 3 | Redskap som aldri trekkes, og feil melding når det driver eller er tapt | 16 lenker tapt for godt og 12 på drift i 234 uker |
| 4 | Feil på én båt stopper båtene etter henne og kan trekke penger flere ganger | gjenskapt; sjelden hos spillerne |
| 5 | «Finner veien …» i dagevis | 16 døgn med over ti timer hos spillerne på en uke |
| 6 | Planen lages med feil båts redskap, og båten står når skipperen eller styrmannen slutter | gjenskapt på flere båter |
| 7 | Autolineren slutter å fiske etter første tur (kroker og drivstoff) | alle tre stedene, men bare 2 lagringer har båten |

Med følger steg 267, #1054, #1176, #1149 og meldingene om stengt sesong og båt uten kvoterett.

**2. Endringer som påvirker balansen, avgjøres hver for seg.** Ingen av dem er med i et ja til punkt 1:

| Endring | Virkning (målt) | Anbefaling |
|---|---|---|
| Planen setter ikke mer garn enn mannskapet rekker å hente i tide | 2 600–12 900 kr mer i døgnet på 15- og 21-metringen | ja, etter rettingene |
| Styrmannen får hyre bare på døgndrift, slik spillet selv sier | 408 kr mer i døgnet til rederiet per båt på dagturer (500 kr fra 24 m) | ja, den retter det spillerne har fått vite |
| Båten går over til dagturer når det er for få til døgndrift | havsjarken tjener 10 000–157 000 kr mindre på 30 spilldøgn | ja, men sammen med avløseren (V8) |
| Kveite blir forbudt sør for 62° N, som i loven | tar bort et fiske i sør; hvor mange det gjelder, er ikke sjekket | ja, i en egen PR med patchnotat |

**3. Det som bør vente:** lott, kvoter og båtpriser (til to båter på ulike felt og fiskerier er målt over et år etter 1b), fiskeriåret (D4-6 først), teinene midt og sør (til de er målt over et helt fiskeår, også etter at torskekvoten er tatt; de 14-døgnsprøvene i fire årstider sier ikke det), taket på 56 timer (til avspillingen er raskere, V6), avløseren (V8), alene som skipper (V7) og garnkvoten (V5, D4-3).

**Etter Codex' gjennomgang av målingen (31.12.2026; Jonas sa ja til 1b med dette og til 1c etterpå samme dag):**

- **De tre rettingene som lå klare, er ikke klare** (Codex, sjekket mot GitHub):
  - #1054 (snur for sjøen) har konflikt, som er i det som genereres (kodekartet) og flettes på nytt.
  - #1149 (starter langt til havs) ble lukket 30.12. etter 24 timer uten klikk, ikke fordi den er feil: Codex sa ja, og testen var rød uten og grønn med. Den andre kontrollen var usikker på én ting: `plan3Home` er felles for alle kystbåtene. Gjenåpnes med en prøve på flere båter og redskap.
  - #1176 (nykjøpt redskap) er rød i sin egen test tre ganger, og grunnen er ikke funnet. **Den må også ses mot garnmålingen:** den får Start til å fordele alt båten eier, og for garn på 15- og 21-metringen er alt i sjøen dårligere enn halvparten. Line og teiner kan gå først; garnet måles før og etter, og venter på garnmengden hvis det gir mindre.
- **`driftsplan2test` er rød på arbeidsgrenen** (sak #1112: 30 timer lukket gir ikke samme landinger som åpent). Det er steg 267, og testen må være grønn før den kan vokte resten av 1b.
- **Drivstoffet på havbåtene** (Codex, bekreftet i koden, ikke simulert): `tripHome` regner hjemveien fra det nærmeste mottaket i rett linje pluss en femdel, mens planen går til `o.M`. Gjelder også provianten, og snøkrabbebåten (`p2SnoEnd` bruker det samme tallet). Rettingen (nr. 7): tiden for å trekke alt som står ute, seilingen mellom settene, ruta til det valgte mottaket og en reserve.
- **D4-1c, ytelse, egen fase etter 1b og før D4-2.** Målene er ambisjoner; ingen vet ennå om de kan nås:

  | Båter | 56 timer borte i dag | Codex' mål | Så mye raskere |
  |---:|---:|---:|---:|
  | 1 | 26 s | under 5 s | 5 ganger |
  | 2 | 52 s | under 8 s | 6 ganger |
  | 5 | 183 s | under 15 s | 12 ganger |
  | 10 | 401 s | under 30 s | 13 ganger |

  Claudes tillegg: **ett mål til, én båt etter en natt (10 s i dag, mål under 3 s).** 1 921 av 2 033 lagringer i bruk siste 14 dager har én båt, 83 har to, 23 har tre til fire og 6 har fem eller flere. Med én båt øker ventingen bare fra 10 til 26 s når fraværet blir sju ganger så langt, så mye av den er trolig oppstarten av avspillingen og ikke døgnene. Først måles det på en ekte telefon og hvor tiden går; så rettes det største. Rettingene i 1b måles med tidsprøven, så ingen av dem gjør ventingen lengre uten at det synes.
- **Balansen:** Codex og Claude er enige om alle radene i tabell 2 og om det som bør vente. Ingen av dem er godkjent.

### D4-2: Roret, båtbyttet og redskapet i sjøen (valg V2)

- **Skipperen overtar når ruta di er ferdig** og båten har ligget stille i seks spilltimer (én ekte time). Mens du har båten, står det synlig: «Du styrer båten. Skipperen overtar én time etter at ruta er ferdig», med «Gi tilbake nå» og «Jeg beholder roret». En pause du har satt selv, røres aldri. Gjelder overtakelser etter oppdateringen.
- **«Ligger stille» er fem ulike ting,** og koden skiller dem alt (`05-vessels.js`):
  | Båten | Skipperen |
  |---|---|
  | er framme ved siste punkt eller i havn | overtar etter seks spilltimer |
  | ble stoppet av deg (`pl.halt`) eller ligger for anker (`b.anch`) | overtar ikke; ett varsel etter seks spilltimer |
  | ligger bi i uvær (`b.hove`) | overtar ikke; ruta di fortsetter når det løyer |
  | fikk ruta avbrutt (grunn, motor, slep) | overtar ikke; varselet sier hva som er galt |
  | fisker eller arbeider ved kai | nedtellingen har ikke begynt |
- **Båtbyttet sier hva det koster før du går** (sto til D4-1b, men ble ikke bygd der: der ble bare bemanningen rettet, så planen går over til dagdrift når folkene ikke holder. Dialogen hører til D4-2). Trykker du «Ta roret», og bytte koster noe, kommer én dialog med det som gjelder: «Når du går fra «Sjøbris», er det tre om bord. Døgndrift krever fire, så skipperen går over til dagturer.» og «Uten deg om bord kan «Sjøbris» bare levere torsk, hyse og sei som bifangst.» Det samme for båten du går til (breisjarken med fire leide har ikke køye til deg i døgndrift). Knappene er «Følg «Nordlys»» som hovedknapp og «Ta roret». Koster byttet ingenting, kommer ingen dialog.
  - «Følg» er alt hovedknappen på båtkortet når en av båtene er ute; «Ta roret» er det når begge ligger i havn (`11-rederi.js`, 06.11.2026). Det endres ikke, siden dialogen tar tilfellene der det betyr noe.
- **Tre ordre når redskap står ute:** «Trekk og flytt», «Trekk, lever og stopp» og «Pause nå». Å trekke og sette på nytt er det planen gjør til vanlig.
- Filer: `core/06h` (`plan2Resume`), `ui/05d-plan2.js`, `ui/phone/14-act.js` (`vboard`). Prøves på båter i åpen og lukket gruppe.

### D4-3: Ordre til skipperen (valg V1 og V5)

- Hver rad under «Planen valgte» får «Endre»: **mottak, ståtid, levering, avgang, rytme og sjøgrense**. En rad du ikke rører, velger planen som før. En rad du har endret, er merket «Din ordre» og kan gis tilbake.
- **Mottaket har to grader:** «Helst her» (skipperen tar et annet når dette ikke går, og sier fra) og «Bare her» (han venter og varsler). De andre ordrene har én grad, ellers blir det for mye å holde styr på.
- **Når kvoten er tatt:** fortsett som nå, lever og vent på ny ordre, eller bytt til et redskap eller sted du har valgt på forhånd (det siste etter D4-6). «Tatt» er **årets ordinære kvote**, landet og om bord. Skipperen slutter da å sette, trekker det som står og leverer. Det som kommer over, går på kvotefleksen (10 %, bare båter i lukket gruppe og havbåtene, `codFlexHas`), som altså er en buffer og ikke et mål. **Valget heter det det gjør** (Codex 31.12.2026), for «Bruk også neste års kvote: av» ville lovet noe garnene i sjøen ikke holder: «Når skal skipperen slutte å sette garn?» med «Når den ordinære kvoten er tatt», «Når kvotefleksen er brukt opp» (bare båter som har den) og «Fortsett å sette garn». Under står: «Skipperen trekker alltid det som står i sjøen. Fangst over årets kvote trekkes fra neste års kvote, og inndras når fleksen er brukt opp.» **Kvoten sjekkes før hver setting,** også når et garn settes rett etter trekking, med fangsten om bord regnet med; ikke bare når dagen legges. Prøven: 500 kg igjen, fire lenker i dagens plan, og den første gir 600 kg: de tre neste trekkes, og ingen settes. Målt med garn (`driftsplan-4-maaling.md`): nesten all inndragningen kommer av garn som settes etter at kvoten er tatt, så «sett ikke mer, trekk det som står» holder. Å sette færre garn når kvoten nærmer seg slutten, etter tidligere fangst per garn (Codex), er en mulig forbedring senere. Ordren gjelder målarten: en tatt torskekvote stopper ikke et kveitefiske.
- **Uten egen ordre fisker hun videre** og sier fra når den ordinære kvoten er tatt, og når driften går med tap over flere døgn. (Foreløpig; årsmålingen i D4-1a avgjør.)
- **Virker mens planen går.** Ståtid, levering, avgang og sjøgrense gjelder fra neste gang det betyr noe; nytt mottak når leia dit er funnet.
- **Sjøgrensen kan settes per båt,** høyst fem prosent under det Vær-appen viser rødt for båten. **Standarden på 2,5 m endres ikke her** (Codex' innvending): i uka 23.–30.12. ville 3,8 m på 21-metringen tatt bort 83 av 128 værventinger, og 3,3 m på 15-metringen 20 av 36. Virkningen på inntekt, skader og balanse måles for seg før noen standard flyttes.
- Ett nytt felt i planen (`o.valg`), tomt på alle planer som finnes. Det lagres, så PR-en får Jonas' ja. Døgndrift krever fortsatt fire om bord.

### D4-4: Rederiet på én side (valg V4)

- **Alle båtene i én liste:** hva hver gjør nå og neste gang noe skjer, i går (kilo, kroner, timer på sjøen) og om hun trenger deg. De som trenger deg, står øverst med knappen som ordner det.
- **Rederiet samlet står øverst** (Codex 31.12.2026): netto for hele rederiet over tid, med merke der en båt kom til. En ny båt kan tjene penger for seg mens rederiet tjener mindre (målt: 28 000 kr på båten, 42 000 kr mindre i alt), og det ser du ikke av tallene per båt.
- **Resultat per båt:** inntekt, utgifter med lott og fast bestmannshyre hver for seg (Codex; i dag samme konto) og netto før skatt, siste 7 og 30 spilldøgn og per døgn, med postene bak. Lån, regnskap og naust står som «Felles» og deles ikke ut på båtene. Siden viser tallene, ikke hva du bør gjøre. Kontoutskriften har båten på hver linje, men holder bare de siste 250 (`LEDGER_N`), så det trengs en liten døgnsum per båt i lagringen (Jonas' ja på PR-en).
- **Kvoten per båt, med skipperens ordre** (Codex' idé): ordinær kvote og fleks som to streker, hvor mange kilo som er tatt av neste år, redskapet i sjøen og når det trekkes, og hva skipperen kommer til å gjøre, med «Endre ordre».
- **Kopier oppsettet:** ny båt kan få planen fra en annen, med redskapet hun selv har. Er feltet et rederiet alt fisker på, og båtene tar av samme bestand (ikke en båt med teiner mot en som fisker torsk), sier spillet det (Codex): «To andre båter i rederiet fisker allerede i dette området. Flere båter på samme felt kan redusere fangsten.» Det samme når ringen settes for hånd. Bare om egne båter, og aldri at et sted er nedfisket (`CLAUDE.md`). At båtene deler fisken, er en del av spillet og endres ikke.
- **Start klare båter og pause alle.**
- **Skipperen steller motoren,** og **rederiet har en reserve:** ett beløp på kontoen som ingen plan handler under. Regelen står ett sted og spørres av alle planens kjøp: diesel (hvert minutt pumpa går, `07-harbours.js`), is, agn, egning, rorbu og service. Båtene går etter tur på samme konto, så fem som bunkrer samtidig, holder samme grense. Lott, skatt, lån og forsikring stoppes ikke av den. Stopper reserven et kjøp, sier båten fra og står øverst i lista. Rekkefølgen når flere trenger penger: diesel og agn før service.
- **For rederier som finnes:** reserven er 0, service er av, og kassakreditten brukes som i dag, til spilleren har svart.
- Filer: `ui/phone/11-rederi.js`, `ui/05d-plan2.js`, `core/06h`, `core/06-services.js` (`autoRestock`). Fem og ti båter i dekningstesten, skjermbilder i begge formater.

### D4-5: Alle redskapene og artene

- Leppefiskteiner i planen, med eget naust når kvoten er tatt (#1657, #2017, #2084).
- «Fisk etter»: velg en art, så søker båten etter den i ringen. Krever et ekkolodd som skiller artene (CHIRP eller sonar).
- Sjøkreps og hummer prøvd over en sesong, og det dekningstesten ellers viser.

### D4-6: Steder i rekkefølge (valg V3)

- **Flytt ringen mens planen går:** båten trekker det som står, flytter seg og setter der.
- **Neste sted:** en liste med inntil fire ringer, for alt redskap. Båten drar videre når fangsten faller, feltet stenger eller kvoten er tatt, eller når du trykker «Gå til neste nå». «Etter så mange døgn» kommer når det første er prøvd. Det er én regel for hele lista, ikke én per sted.
- **Når lista er slutt:** begynn på nytt (standard), bli på siste sted, eller trekk, lever og vent.
- Lista lagres som steg i rekkefølge med sted og redskap, så fiskeriåret kan legge på dato og art senere uten nytt format.
- **Ringen kan gjøres større eller mindre** innenfor det ekkoloddet rekker å søke, og kartet viser hvor båten satte redskapet.
- Siden sier aldri at et sted er nedfisket, bare at skipperen flytter. Tiden planen bruker på å lages med fire ringer, må måles på telefon.

### D4-7: Mens du var borte, per båt (valg V6)

- Skjermen etter fraværet får én linje per båt: levert, tjent, og hva hun tapte tid på («ventet 9 timer på været», «lå til service»).
- **Skipperen sier hva som skjedde, med en knapp når ordren kan endres:** «Garna sto 31 timer, og noe av fisken ble dårlig. Trekke etter 18?» Aldri et forslag om et bedre sted eller en bedre art.
- **Skipperen melder dårlig drift** (Codex 31.12.2026): «Vi har fisket i 31 timer på tre døgn, og nesten alt måtte slippes ut fordi vi mangler kvoterett. Inntekt 1 240 kr, utgifter 8 760 kr. Skal vi fortsette?» Han sier hva som er galt, ikke hvor eller hva du bør fiske. Krever at kilo sluppet ut telles per båt og døgn; i dag er det ett tall for hele spillet (`S.stats.relQ`), og meldingen kommer én gang i halvdøgnet per art.
- Ingen forventet fangst (Jonas 09.10.2026), og ingenting om at et felt er tomt.

### Spilleren skal forstå hva manglende kvoterett betyr (Codex 31.12.2026)

I en prøve på 14 døgn fisket en plastsjark uten rett i 137 timer, slapp ut 23 tonn og beholdt 19 kg. Tre steder skal si det:

| Når | I dag | Det som mangler |
|---|---|---|
| Båtkjøpet | Tabellen «Nå / Etter kjøpet» viser adgangen og båten som mister plassen i åpen gruppe (`10-fartoy.js`) | Prøves med en ny båt nummer to, også uten rett |
| Planen lages | Advarsel om bare bifangst (`plan2Check`), men først når plassene er funnet, og den sier at fisken inndras, ikke at den slippes ut på juksa og line | Vises så snart redskapet er valgt, med riktig tekst per redskap |
| Under drift | Ingenting om hvor mye som slippes ut | Skipperens melding over |

Spilleren kan fortsatt gjøre det. Første og andre rad kan tas i D4-1b om Jonas vil, den tredje hører til her.

**Foreslått designmål for resten av Driftsplan 4** (Codex 31.12.2026; Jonas avgjør i gjennomgangen av 1a): «Det skal lønne seg å bygge et godt drevet rederi. Spilleren skal belønnes for å velge riktige båter, mannskap, fiskefelt og fiskerier, og kunne stole på at skipperne gjennomfører strategien mens spilleren er borte.» Målt slik (Claude): en båt til, med egen rett og eget felt eller fiskeri, gir rederiet mer enn null over et fiskeår etter lott, renter og avdrag. En båt til som gjør det samme på samme sted, trenger ikke gjøre det. **Ingen balansering av lott, kvoter eller båtpriser før det er målt etter 1b.**

**Mål på sikt: en rolle til hver båt** (Codex 31.12.2026). Hver båtklasse skal ha minst én lønnsom rolle i et rederi med riktig utstyr, sted, sesong og rettigheter: én tar torsk, hyse og sei på kvoten, en annen breiflabb, kveite eller skalldyr. Målingen viser at det i dag lønner seg mer å bytte båt enn å legge til en. Det løses ikke med større kvoter eller lavere kostnader før det er målt hva båter uten kvoterett kan tjene på andre arter. Måles også etter 1b: fem like båter i samme ring, i ulike ringer i samme område og spredt langs kysten.

**Hva samme felt og samme mottak betyr hver for seg** (Codex 31.12.2026), måles etter 1b med to like båter: samme felt og samme mottak, ulike felt og samme mottak, samme felt og ulike mottak, ulike felt og ulike mottak. Kiloene viser feltet, prisfallet ved hver levering regnes ut i skriptet og viser mottaket (snittprisen følger også arten, størrelsen og kvaliteten), og seiletimene viser hva avstanden koster; et annet felt eller mottak er også en annen vei. I tillegg to båter på samme sted med ulikt fiske: én på torsk og én på breiflabb (deler bestand), og én på torsk og én med teiner (deler ikke). Bestands- og prismodellen endres ikke.

**Fiskeriåret bør høyere opp** (Codex og Claude 31.12.2026; Jonas avgjør rekkefølgen etter 1b): havsjarken i nord slapp ut 76 % av årsfangsten, og båten uten rett 98 %. Forslag: D4-6 (steder i rekkefølge) før D4-5, og så dato og art på den samme lista. Først måles hva båten tjener på å gå over til noe hun har lov til å lande; i mars tapte teinene penger midt og sør.

**Senere, egne planer:** et fiskeriår per båt (torsk om vinteren, så hyse, sei og andre etter sesong, utstyr og adgang; Codex' idé, bygger på lista i D4-6), skipperens erfaring gjort viktigere, flere redskap på samme båt til samme tid (krever ny regel for omrigging), snurrevad (S5 i `snurrevad.md`), hvem som går hvilken vakt (`mannskapsstyring.md`), og planen knyttet til en bestilling.

## 5. Valgene

**V1. Hvordan spilleren styrer mer**
- **A (anbefalt): «Endre» på hver rad under «Planen valgte».** Nye spillere ser det samme som i dag, og den som vil styre, finner valget der svaret alt står.
- B: En bryter mellom «Enkel» og «Avansert» med hver sin side. Tydeligere skille, men to sider å holde like og et valg nye spillere må forstå.
- C: Ingen flere valg, bare bedre automatikk. Enklest, men da får de fleste av de 39 nei på det de har bedt om.

A endrer det du valgte 16.11.2026 (planen velger hjem og mottak uten «Endre»). Hjemmet foreslås fortsatt som planens valg.

**V2. Når du har kjørt din egen rute med planen på**
- **A (anbefalt): skipperen overtar når ruta er ferdig** og båten har ligget stille i seks spilltimer. «Jeg beholder roret» er ett trykk.
- B: Spilleren velger mellom fire måter hver gang (Codex' forslag). Mest kontroll, men et spørsmål ved hver av rundt 3 600 overtakelser i uka.
- C: Som i dag: båten venter til du gir den tilbake.

Første utgave ville ta båten tilbake også midt i spillerens egen drift, på et tall som var feil. Det er tatt ut.

**V3. Flere steder**
- **A (anbefalt): en liste båten går gjennom,** med det som får henne videre: fangsten faller, feltet stenger, kvoten er tatt. Ett søk om gangen, så det virker for alt redskap.
- B: Båten søker i alle ringene hver gang, som juksa gjør med to i dag. For line og garn ble søket regnet til 30 km mot 7.

**V4. Motorservice i planen**
- **A (anbefalt): skipperen tar båten til verftet og betaler fra kassa, over reserven rederiet har satt.** Et rederi må kunne gå uten deg.
- B: Bare varsel, som i dag.

A er et nytt unntak fra «ingen kjøp fra planen» (i dag bare agn, is og diesel). Kjøpet skjer fortsatt på verftet, så `docs/handelssteder.md` holder. Beløpstak per service trengs ikke: prisen er fast per båt (`svcCostOf`).

**V5. Når kvoten er tatt**
- **A (anbefalt): en ordre du kan gi, og ellers som i dag.** Planen fisker videre og sier fra hver dag, slik Jonas bestemte 27.10.2026 (en tatt torskekvote stoppet en kveiteplan).
- B: Planen leverer og venter med en gang en målart er tatt. Ingen fisk inndratt, men båter står uten at spilleren har bedt om det.
- **For juksa holder A** (årsmålingen 31.12.2026): når kvoten og fleksen er tatt, fisker hun videre 320–342 døgn i nord og tjener fortsatt 5 000–17 700 kr i døgnet, og nesten ingenting blir inndratt, for fisken slippes levende. Med line er året ikke målt.
- **Nytt etter målingen (31.12.2026), avgjøres av Jonas sammen med D4-3: hva er standard for garn?** Anbefalt: A for juksa og line, men med garn slutter skipperen å sette når den ordinære kvoten for målarten er tatt, trekker det som står på fleksen, leverer, venter og sier fra. Ordlyden i valget står under D4-3. Ingenting ble inndratt i prøven, mot 2,7–4,2 tonn i dag. Hun tjener 12 000–20 000 kr mindre på seks døgn, men sparer 433–674 kg av neste års kvote, så det egentlige tapet er grovt 3 000–9 000 kr når kvoten fiskes opp også neste år. Båten ligger til hun får ny ordre. En tatt torskekvote stopper ikke et fiske etter andre arter, som Jonas bestemte 27.10.2026. Hva som er riktig for juksa og line, avgjøres når årstallene er klare.

**V6. Borte i mer enn 56 timer: avgjøres etter målingen i D4-1**
- Målet er at hele perioden spilles av på ekte. **Snitt av de siste døgnene er tatt ut** (Codex): det gir feil i kvote, sesong, vær og bestand, og gjør det lønnsomt å lukke spillet etter gode dager.
- En telefon brukte 14,5 s på 14 spilldøgn (01.12.2026, `tests/hengboot.py`; antall båter er ikke kjent), og det spilles alt i små biter. En uke er 42 spilldøgn, altså rundt 45 s i samme rederi. Med ti båter kan det bli minutter.
- **Målt 31.12.2026** (prosessoren strupet fire ganger, et anslag): 56 timer borte tar 26 s med én båt, 52 s med to, 3 min med fem og 6 min 41 s med ti. **Anbefalt: taket står til avspillingen er raskere.**
- Rekkefølgen: mål, gjør avspillingen raskere, hev så taket. Å hoppe mellom hendelser blir en motor nummer to som må gi samme svar som den første, og prøves bare hvis det ikke holder. Drift på serveren er en egen sak.
- Til da: skjermen etter fraværet sier at spillet bare har spilt av de siste 14 døgnene. I dag sier det ingenting (`catchUp`).

**V7. Skal en leid skipper kunne gå alene i en båt med plass til én? Avgjøres etter D4-1**
- Det gir gamle småbåter en ny verdi, men virkningen alene er mindre enn den ser ut til: uten egen kvoterett kan en båt med leid skipper bare ta torsk, hyse og sei som bifangst, og en rett under 7 m koster rundt 2,6 mill. «Ti billige trebåter» er derfor ikke billige. Teiner og andre arter uten kvoterett må regnes på.
- **Målt over et år 31.12.2026:** en leid plastsjark uten kvoterett går omtrent i null (−26 000 kr i nord, +281 000 i sør), og slipper ut 88–98 % av fisken. **Anbefalt: vent.** Uten rett eller et annet fiskeri lønner det seg ikke å sende en alene.
- Rammene (Codex): hvile som andre, ingen døgndrift alene, garn krever fortsatt to, ordinær lott, og båtens egne værgrenser. Regelverket sjekkes mot kildene først.

**V8. Skal båten kunne ha en mann til når du ikke er om bord? Avgjøres etter D4-1b** (Codex 31.12.2026, sjekket i `VESSELS` og `plan2WatchWhy`)

| Båt | Leide, høyst | Køyer | Døgndrift uten deg | Døgndrift med deg og fullt mannskap |
|---|---:|---:|---|---|
| Plastsjark, brukt hurtigsjark | 2 | 2 | nei | nei |
| Havsjark, juksebåt, garnsjark, ny hurtigsjark, snurrevadbåt 11 m | 3 | 4 | **nei** | ja |
| Breisjark | 4 | 4 | ja | **nei**, fem om bord og fire køyer |
| Kystbåt 15 m, snurrevadbåt 15 m | 5 | 6 | ja | ja |
| Kystbåt 21 m | 6 | 8 | ja | ja |

- 106 rederier var innom siste uka. De har 98 av 261 båter i rad to, og 19 av dem har minst to slike, så minst én går uten eieren. Hvor mange av dem som har døgndrift, er ikke målt.
- A: Begrensningen står. Større båter får en fordel, men mannskapslista «3/3» må si «dagturer uten deg».
- **B (anbefalt, etter D4-1b): en avløser i plassen din.** Han er om bord bare når du ikke er det, og går i land når du tar roret. Det løser også breisjarken. Han er et vanlig menneske i mannskapet, med navn, ferdigheter, erfaring, trivsel og lott (Codex), og står for seg: «Fast mannskap 3/3 · Avløser: …». Det krever et lagret felt, så PR-en får Jonas' ja.
- **Avløseren koster nesten ingenting i lott** (Codex for juksa, regnet etter for line og garn med spillets `OPPG` og `lottSplit`). Potten er den samme med tre og fire leide på en båt på 10,6 m, og skippertillegget blir mindre. Av 100 000 kr i delingsfangst sitter rederiet igjen med:

  | | Tre leide | Fire leide | Lott per mann, tre og fire |
  |---|---:|---:|---:|
  | Juksa, fem maskiner (pott 63,5 %) | 32 972 kr | 33 854 kr | 21 167 → 15 875 kr |
  | Line (61 %) | 35 611 kr | 36 458 kr | 20 333 → 15 250 kr |
  | Garn (56 %) | 40 889 kr | 41 667 kr | 18 667 → 14 000 kr |

  Trivselen merker ikke den lavere lotten: det mannen venter å tjene (`lotWeek`), deles på like mange. Med dagens regler er avløseren altså nesten gratis i lott. **Ingen egen avgift** (Codex 31.12.2026): han hentes på mannskapsbørsen som andre, kan være vanskelig å få tak i, har egne ferdigheter, sykdom, fridager og trivsel, og kan si opp. Lavere lott gjør også at de som sparer til egen båt, bruker lengre tid på det (`lifeEarn`). At en reder etter hvert har avløser på alle båtene, er progresjon. Virkningen måles før noe annet vurderes.
- **Hva han er verdt, er ikke målt.** Havsjarken tjente 10 000 kr (nord, juksa), 35 000 (sør, juksa), 106 000 (sør, line) og 149 000 (nord, line) mer på 30 spilldøgn med døgndrift, men det var med tre mann og uten hvilevakter som virket (feilen i D4-1b). Med fire går vaktene på ordentlig, så arbeid, hvile og oppgjør blir andre (Codex).
- Det er en balanseendring og måles for seg, etter D4-1b.

## 6. Hva spilleren får å gjøre

- **Nå:** gi en ordre og se dagen endre seg.
- **I dag:** åpne spillet, se hva båtene tjente, ordne den ene som trenger deg.
- **Denne uka:** prøve ståtid, mottak og steder mot hverandre, og sette båt nummer to i drift.

**Hvordan vi ser om det virker** (samme spørringer som i kapittel 3, en uke før og etter):

| Mål | I dag | Etter |
|---|---|---|
| Fastlåst: planen fant ikke veien eller sto uten kjent grunn | rundt 15 dager | så nær null som mulig |
| Mangler noe: redskap, agn, noe å gjøre eller folk | rundt 185 dager | halvert |
| Vær, hvile og venting på avgang | rundt 290 dager | ikke noe mål, men alltid forklart |
| Egne ruter der båten til slutt står over et døgn | 82 i uka | under 20 |
| Pauser per spiller i uka | 21 | under 10 |
| Rederier der ingen båt står uten plan eller en eier om bord | ikke målt (alle på plan: 10 av 62) | over halvparten |

Målene er mine startverdier. I tillegg leses av (Codex' liste): hvor mange som tar i bruk båt nummer to, inngrep per rederi og døgn, nettoinntekt per spilldøgn, og tiden det tar å spille av en natt.

## 7. Antatt eller usikkert

- Tallene gjelder bare spillere med samtykke og én uke i jula.
- `plan_day` teller bare det planen selv gjør. En dag på egen rute ser derfor stille ut, og det var feilen i første utgave. De 5 prosentene er dager der hovedgrunnen var noe annet enn egen rute.
- Når båten sist leverte eller gikk ut, er lest av hendelsene `sale` og `depart` hos spillere med én båt. En lang tur uten levering kan telle som stillstand, og drift som spilles av i ettertid, får for sent klokkeslett.
- Mannskapsregelen er én grunn til at båter står uten plan (kapittel 3). Hvor mye adgangen ved båtbytte, hjemmel og penger betyr, er ikke undersøkt.
- Hvor lang tid fem og ti båter bruker på å spille av en natt, er målt på en strupet prosessor (31 sekunder og 1 min 3 s for 8 timer), ikke på en ekte telefon.
- Magnus sa 11.12.2026 at han går gjennom koden til driftsplanen, og #782 og #784 er hans saker. På GitHub er hans siste endring i planens filer fra 16.12.2026, og ingen av de åpne PR-ene der er hans. Om han har noe på egen maskin, vet bare han.
- #1054 holder `core/06h-plan2-engine.js` til den er flettet.

- 1 302 av 1 407 spillere har én båt. D4-1 til D4-3 og D4-6 treffer alle; D4-4 treffer 105 i dag. Det som viser om planen lykkes, er hvor mange som kjøper og bruker båt nummer to. (Første utgave sa 63 av 1 455: `players.fleet` føres bare for dem som har gitt samtykke.)
- Sperren mot slipp av arbeidsgrenen er borte (31.12.2026: Jonas droppet målingen av byggene på telefonen, og slippet gikk). Det som flettes hit, går til spillerne med neste slipp.

## 8. Hva planen ikke gjør

- Ingen nye spørsmål før Start.
- Ingen ny motor, og ingen endring i hvor mye fisk det er eller hva den er verdt.
- Ingen ekte penger, og ikke noe av dette låses bak kjøp.
- Ingen forventet fangst, og ingenting som røper at et sted er nedfisket.

## Status

- 30.12.2026: planen skrevet (Jonas' økt, grenen `claude/beautiful-brahmagupta-o9lo5m`). Venter på valgene og klarsignal.
- 30.12.2026, andre utgave: Codex' innspill vurdert mot koden og tallene. Nytt: rollene, båtbyttet, ordre for redskapet i sjøen, reserven, kvoteordren (V5), langt fravær (V6), steg 267 først, og leppefisk og arter flyttet fram. Ikke tatt inn: tre grader på alle ordrer, og spørsmål ved hver overtakelse. Rettet: «glemt ror».
- 30.12.2026, tredje utgave: Codex' andre runde. Nytt: de fem måtene å ligge stille på, slutten på stedslista, reserven som én regel for alle kjøp, ordinær kvote som grense med fleksen som buffer, resultat per båt, målene delt etter årsak, regel 7 om planene som finnes, og #1054 og #1176 i D4-1. Tatt ut: snitt ved langt fravær, og nye standarder for sjøgrensen.
- 30.12.2026, fjerde utgave: Codex' tredje runde. Nytt: D4-1 delt i måling (a) og retting (b), de vanskelige tilfellene, kravet om at én båt aldri stopper de andre, veien til båt nummer to, og V7. Rettet: antall rederier (105, ikke 63).
- 30.12.2026, femte utgave: Codex' fjerde runde. Nytt: båten som feiler, legges i ro, regnskapssjekken i hvert tilfelle, netto i kroner og fortegn, og terskelen for båt nummer to regnet med spillets regler. Rettet: 850 000 kr på konto var feil mål.
- 30.12.2026, sjette utgave: Codex' femte runde. Nytt: båten legges i ro ved første feil når penger, fangst eller kvote er rørt, sjekken av regnskap og kvote etter spillets regler, og lønnsomheten ved å gå fra én til to båter.
- 31.12.2026, sjuende utgave: Codex' tre runder under målingen. Nytt: grunnregelen, skipperens melding om dårlig drift, de tre stedene som skal si fra om kvoterett, én retting om gangen, og kvoten delt i tre perioder. Måleskriptene rettet: samme mannskap og samme lagring i alle frø, sluppet fisk per båt, begge/én/ingen leverer, og trebåten som manglet ved kaia.
- 31.12.2026, åttende utgave: målingen ferdig. Nytt: forslaget delt i feilrettinger, balanse og det som bør vente; de to som låser båten for godt; roller når noen slutter; bekreftelse før drivende redskap meldes tapt; designmålet (foreslått); V6 og V7 med anbefaling etter tallene; fiskeriåret høyere opp. Rettet: raden for havsjark og plastsjark i nord (båten sto stille 261 døgn), og mars-tabellen med tapt redskap trukket fra.
- 01.01.2027: D4-1b ferdig. De sju rettingene og de mindre er på testadressen; tallene før og etter står i `start/D4-1b.md`. Startmeldingen for D4-1c er skrevet. Neste: Jonas ser tallene og svarer om 1c.
- 02.01.2027: D4-1c (ventetiden) ferdig etter Jonas' ja samme dag, på testadressen (#1246, #1247, #1253). Omtrent halvert etter et døgn eller mer, en tredel kortere etter en natt; målene er ikke nådd, og dokumentet sier hvorfor (`start/D4-1c.md`). V6: taket på 56 timer heves ikke for alle.
