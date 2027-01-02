# Driftsplan 4: målingen av dagens driftsplan (D4-1a)

Status 31.12.2026: **ferdig.** Hører til `driftsplan-4.md`. Spillet er ikke endret. Skriptene ligger i `tests/driftsplan4/`, og hver tabell sier hvilken kjøring den kommer fra. Ett spilldøgn er fire timer på klokka, så 30 spilldøgn er fem ekte døgn.

## Hva målingen ikke har med

- Bestanden er urørt av andre spillere, så fangsten er høyere enn på et felt mange bruker.
- Hovedmålingen er i mars. Årsmålingen viser resten av året for jukse.
- Mannskapet er det samme i alle kjøringer: middels gode, uthvilte ved starten, ingen sykdom og ingen fridager.
- Slitasje på redskap og båt, bruktmarkedet og ekstra mannskap underveis er ikke regnet inn.
- **Tapt redskap er trukket fra i mars-tabellen for line og garn** (kjørt på nytt 31.12.2026, `--navn forb`: 234 kjøringer, samme oppsett og frø; det som blir funnet igjen, er regnet med). Snittet går fra 8 379 til 7 920 kr i døgnet, mest på de store garnbåtene: 21-metringen i nord fra 5 700 i første runde til −3 000. Teinene i mars-tabellen er uten fradraget. I sammenligningen av åpent og lukket er det ikke trukket fra i noen av dem, men risikoen for å miste redskap er lik per time i de to.

## Alle båter med alt redskap

`plandekning.py --navn mars2`: 816 kjøringer, sju spilldøgn i mars, tre frø, åpent og lukket. Regnskapet og fisken stemmer i alle, ingen gikk tom for drivstoff, og ingen sidefeil stoppet noe. Tusen kroner netto per spilldøgn, **nord / midt / sør**, etter lott og drift, før renter, avdrag, skatt og premier. Alle radene med timer, drivstoff og sene trekk: `driftsplan-4-maaling-tabell.md`.

| Båt | Juksa | Line | Garn | Teiner |
|---|---:|---:|---:|---:|
| skiff | 9,8 / 11,2 / 5,7 | 5,3 / 2,4 / 3,0 | 3,0 / 1,1 / 0,8 |  |
| trebat | 14,4 / 11,6 / 7,5 | 6,7 / 4,4 / 3,8 | 4,7 / 1,7 / 1,0 |  |
| snekke | 31,8 / 23,3 / 15,1 | 15,2 / 8,1 / 8,3 | 7,5 / 2,1 / 1,8 |  |
| teinekat | 43,6 / 28,0 / 19,5 | 10,8 / 5,2 / 6,3 | 11,0 / 3,0 / 2,1 | 15,3 / 0,1 / 0,0 |
| plastsjark | 26,2 / 15,2 / 11,1 | 8,7 / 5,3 / 4,0 | 9,4 / 5,2 / 3,2 |  |
| hurtigsjark | 27,7 / 15,1 / 11,0 | 0,0 / 1,6 / −0,4 | 10,6 / 7,4 / 4,6 | 5,1 / −0,5 / −0,6 |
| juksebat | 44,8 / 25,4 / 17,6 | 10,4 / 5,2 / 4,3 | 6,8 / 5,2 / 1,9 |  |
| sjark | 40,0 / 22,1 / 15,4 | 11,0 / 5,3 / 3,5 | 13,8 / 8,8 / 4,1 |  |
| sjarkny | 34,3 / 17,9 / 13,0 | 12,2 / 5,4 / 3,3 | 17,3 / 11,7 / 3,9 | 9,3 / −0,4 / −0,7 |
| garnsjark | 25,9 / 14,0 / 10,8 | 10,6 / 5,8 / 4,8 | 23,1 / 14,4 / 6,6 |  |
| breisjark | 20,6 / 11,6 / 8,5 | 17,1 / 8,7 / 8,1 | 29,7 / 18,8 / 7,7 | 5,0 / −0,7 / −0,5 |
| kyst15 | 48,6 / 29,5 / 17,6 | 23,2 / 11,7 / 9,2 | 21,8 / 17,0 / 10,0 |  |
| kyst21 | 55,9 / 47,0 / 29,0 | 18,2 / 10,9 / 8,0 | −3,0 / 18,6 / 4,0 | 12,6 / −0,1 / −0,5 |
| autoliner |  | måles for seg |  |  |
| snokrabbe |  |  |  | måles for seg |

Linebåten og snøkrabbebåten har turer på flere uker og er målt for seg (under).

**Det tallene sier:**

- **Pålitelighet, samlet:** 789 av 816 kjøringer (97 %) gikk hele uka uten å stoppe opp.
- **Pålitelighet, per båt og redskap** (Codex 31.12.2026; et samlet tall skjuler dette). Alle andre par gikk uten stopp. Bløggekaret og hvilen står for 21 av de 27 stoppene:

  | Båt og redskap | Stoppet | Grunnen |
  |---|---:|---|
  | hurtigsjark, line | **17 av 18** | fullt bløggekar. Kritisk: båten virker ikke med line |
  | trebat, garn | 4 av 18, alle i sør (4 av 6) | ligger ved en kai der du ikke får sove, og venter på at du skal bli uthvilt |
  | teinekat, garn | 3 av 18 | garnet tapt i været (2), «Finner veien …» (1) |
  | plastsjark, garn | 2 av 18 | «Finner veien …» |
  | skiff, line | 1 av 18 | lina tapt i været |

- **Vi finner ingen samlet ulempe ved å lukke spillet.** Med samme båt, sted og frø er forskjellen +0,7 % i kroner og −0,2 % i kilo over 408 par, innenfor tilfeldighetene (±113 kr i døgnet).
- **Ti av kombinasjonene skilte mer enn 10 %, alle med garn eller line** (Codex); ingen med juksa over 6,4 %. De tre største plussene med garn og line på båter uten kjent feil er kjørt på nytt med seks frø (`--navn likt1`–`likt3`): trebåten med garn i sør gikk fra +27 til −10 % (hun sto fast i fem av ni uker i begge måtene, bare i ulike frø), 15-metringen i nord fra +18 til −5 %, skiffen med line i nord fra +16 til +10 % (én ekstra tur i ett av seks frø). Utslagene er én tur mer eller mindre på ei kort uke, stopp som rammer tilfeldig, og redskap som går tapt. Faren for å miste redskapet er den samme time for time i begge måtene. Garn og line sammenlignes likevel på nytt etter rettingene.
- **Juksa er best i 36 av 39 tilfeller** (båt og sted der hun kan velge). Unntakene er breisjarken i nord og midt og garnsjarken i midt, alle med garn. Det gjelder mars, én uke, urørt felt og ledig kvote; juksa tømmer også kvoten først.
- **21-metringen taper på garn i nord:** −3 000 kr i døgnet, mindre enn skiffen på juksa. Hvert trekk er for sent, og fisken blir dårlig betalt. **Codex' mistanke om for mye garn stemte** («Færre garn i sjøen gir mer penger»): planen deler alt båten eier på feltene uten å spørre om mannskapet rekker det (`plan3Split`).
- **Garn og line trekkes mer enn tre timer for sent i hvert sjette trekk:** 278 av 1 563 med garn og 270 av 1 905 med line. **Bare 6 av de 548 skyldes været.** I tillegg sto 83 sett på overtid da uka var slutt, 12 garnlenker drev, og 16 var tapt for godt (15 garn, én line). Garnbåtene mister redskap for 519 kr i døgnet i snitt, linebåtene for 23.
- **Teiner taper i midt og sør i mars.** Der tar hun rundt 120–450 kg i uka til lav pris; i nord er krabben langt mer verdt. Juni, september og november måles for seg med teinekatamaranen.

### Havbåtene over 42 spilldøgn

`plandekning.py --navn hav42`: autolineren tre steder og snøkrabbebåten i nord, spillet lukket, to frø, fra 6. mars.

| Båt | Sted | Turer levert | Levert | Om bord ved slutten | Trekk over 3 timer for sent |
|---|---|---:|---:|---:|---:|
| Snøkrabbebåten | Nord | 1 | 47 tonn | 49 tonn | 0 |
| Autolineren | Nord | 0 | 0 | 95 tonn | 111 av 111 |
| Autolineren | Sør | 1 | 22 tonn | 41 tonn | 119 av 119 |
| Autolineren | Midt | avbrutt av skriptets tidsgrense, målt over 120 døgn | | | |

- **Begge går hele tiden** (17–19 timer fiske i døgnet), og regnskapet, fisken og drivstoffet stemmer. Snøkrabbebåten tjente 25 900 kr i døgnet med 49 tonn uleverte om bord.
- **Autolineren over 120 døgn (`auto120`, ett frø) leverer én tur og blir så borte, alle tre stedene:**
  - **Nord og midt:** reservekrokene tar slutt etter 15 døgn. Spillet sier fra 64–75 ganger, men planen avslutter ikke turen. Lina slites fra 96 til 16 %, alle åtte lenkene ryker (døgn 41–52), båten ligger på feltet uten redskap til drivstoffet tvinger henne inn (døgn 63–64), leverer 115 og 168 tonn og ligger ved kai resten av tiden. Meldingen er «ingen lenker igjen på magasinene». Målingen ga henne 30 000 kroker i reserve; en standardtur på 42 døgn trenger rundt 84 000. Spilleren må kjøpe dem selv, og planen sier ikke hvor mange.
  - **Sør:** hun går tom for drivstoff på døgn 64 og driver i 55 døgn uten at planen sier noe. Turen avsluttes når det er ett døgns drivstoff igjen utover veien hjem, men da står fire liner ute, og de tar lengre tid enn det å hente.
  - Økonomien kan derfor ikke leses av disse tallene (−10 800 til −14 700 kr i døgnet).
- **Nesten hvert linetrekk på autolineren er for sent,** 22 timer i snitt, og været står for 5 % av timene. Planen regner med 6 timers ståtid, men en runde med alle åtte lenkene tar 28–37 timer.
- **«Planen har stått i ro i 3 timer: lossingen blir ikke ferdig»** kom på snøkrabbebåten mens hun losset 47 tonn. Lossingen ble ferdig; varselet tar ikke hensyn til hvor mye som skal i land.

## Hvor lenge du må vente når du kommer tilbake

`planflaate.py tid`: havsjarker rundt Hammerfest, annenhver med line og garn, prosessoren strupet fire ganger. Det er et anslag for en middels telefon, ikke en måling på en ekte telefon.

| Båter | 8 timer borte | 24 timer | 56 timer (taket) |
|---:|---:|---:|---:|
| 1 | 10 s | 19 s | 26 s |
| 2 | 15 s | 26 s | 52 s |
| 5 | 31 s | 1 min 13 s | 3 min 3 s |
| 10 | 1 min 3 s | 2 min 41 s | **6 min 41 s** |

- **Etter rettingene i 1b er ventetiden den samme** (01.01.2027, begge byggene på samme maskin: `start/D4-1b.md`, «Ventetiden etter fravær»).
- **Regnetiden følger antall båter nesten rett opp:** 2,0–2,2 sekunder per båt og spilldøgn med fem og ti båter. Rundt 80 % av ventingen er ren regning.
- **Etter en natt borte er det greit til og med to båter.** Med fem er det et halvt minutt, med ti over ett. Etter en helg er det minutter fra fem båter og oppover.
- **V6 (anbefaling):** taket på 56 timer heves ikke før avspillingen er raskere. Regningen per båt må ned først. Å heve taket nå gjør ventingen lengre for dem med flest båter. Hvor mange som rammes, er ikke slått opp her.
- **Én av de fem linebåtene leverte ingenting på 14 spilldøgn.** Det er feilen med fullt bløggekar: fra time 24 er alle tre om bord 100 % slitne, lasta står på 2 125 kg, og lina blir stående halvveis inne. I et rederi er det altså nok med én slik båt for at spilleren kommer tilbake til en låst båt.
- Én båt i 8 timer er kjørt på nytt alene (`tid2`); første gang gikk andre prøver samtidig og ga 14 sekunder.

### Hvor tiden går (D4-1c, målt 02.01.2027 før noe ble rettet)

**Den ekte oppstarten er tregere enn tabellen over.** `planflaate.py tid` måler bare avspillingen, og 24- og 56-timersprøvene der går på en side som alt er varm. Her er siden lastet på nytt med et rederi som ligger etter verdensklokka, strupet fire ganger, kartet og ikke 3D. Spillet er klart til å spille av etter 6–7 s i alle radene.

| Båter | Borte | Avspillingen | Av det regning | Resten |
|---:|---:|---:|---:|---:|
| 1 | 8 t | 10,4 s | 5,7 s | 4,7 s |
| 1 | 24 t | 19,8 s | 12,2 s | 7,6 s |
| 1 | 56 t | 39,8 s | 23,1 s | 16,7 s |
| 2 | 8 t | 14,6 s | 8,7 s | 5,9 s |
| 2 | 24 t | 41,0 s | 24,2 s | 16,8 s |
| 2 | 56 t | 77,8 s | 50,2 s | 27,6 s |
| 5 | 8 t | 34,9 s | 22,0 s | 12,9 s |
| 5 | 24 t | 91,1 s | 61,7 s | 29,4 s |
| 5 | 56 t | 191,9 s | 137,4 s | 54,5 s |
| 10 | 8 t | 70,4 s | 43,2 s | 27,2 s |
| 10 | 24 t | 152,1 s | 108,8 s | 43,3 s |
| 10 | 56 t | 344,1 s | 255,0 s | 89,1 s |

- **«Resten» er tegning bak lasteskjermen.** Kartet, instrumentene, det lille kartet og ekkoloddets bilde tegnes mellom hver bit for en båt som hopper flere timer om gangen. Ingen ser det. Det er 26–45 % av ventingen.
- **Med én båt er halve regningen en kald start.** Samme åtte timer spilt tre ganger på samme side tar 9,8, 4,2 og 3,6 s. Nettleseren må gjøre koden rask først, og kartet, fiskefeltene og havet rundt båten leses og regnes ut for første gang.
- **Med flere båter er det minuttene selv.** Fem båter i 56 timer, uten struping (32 s regning):

| Hva | Andel |
|---|---:|
| Brottsjøer: det åpne havet måles i 7 retninger rundt hver båt, også når sjøen er for lav til at det kan komme noen | 24 % |
| Tidevannet: alle målepunktene sorteres på nytt når to steder spørres annenhver gang | 14 % |
| Arbeidsfordelingen og dekksarbeidet | 10 % |
| Å bytte mellom båtene | 6 % |
| Vind, klima og kalender, regnet ut 25 ganger per minutt og båt for samme sted | 6 % |
| Fare for folk over bord, grunnstøting, planens eget minutt | 5 % hver |

Lesing av dybdekartet er rundt 20 %, mest i brottsjøene, så den står ikke i tillegg.

### Etter rettingene (D4-1c, målt 02.01.2027)

To rettinger: ingenting tegnes bak lasteskjermen mens tida spilles av (#1246), og vær, klima, tidevann og brottsjøer huskes i stedet for å regnes ut på nytt. Samme skript, samme maskin og samme rederier som i tabellen over. Radene med to tall er målt to ganger, i vekslende rekkefølge med utgaven før.

| Båter | Borte | Før | Uten tegning | Begge | Målet | Nådd |
|---:|---:|---:|---:|---:|---:|---|
| 1 | 8 t | 10,3 / 8,9 s | 7,8 / 7,7 s | **6,5 / 6,6 s** | under 3 s | nei |
| 1 | 24 t | 19,8 s | | **11,3 s** | – | |
| 1 | 56 t | 40,5 / 38,0 s | 29,9 / 30,1 s | **18,5 / 20,6 s** | under 5 s | nei |
| 2 | 8 t | 14,6 s | | **10,0 s** | – | |
| 2 | 24 t | 41,0 s | | **18,4 s** | – | |
| 2 | 56 t | 77,8 s | | **39,7 s** | under 8 s | nei |
| 5 | 8 t | 33,7 / 35,5 s | 24,9 / 26,1 s | **19,6 / 18,7 s** | – | |
| 5 | 24 t | 91,1 s | | **50,3 s** | – | |
| 5 | 56 t | 191,9 s | | **91,5 s** | under 15 s | nei |
| 10 | 8 t | 70,4 s | | **34,7 s** | – | |
| 10 | 24 t | 152,1 s | | **79,5 s** | – | |
| 10 | 56 t | 344,1 s | | **175,6 s** | under 30 s | nei |

- **Ventingen er omtrent halvert etter et døgn eller mer, og rundt en tredel kortere etter en natt med én eller to båter.** Ingen av målene er nådd.
- **Spillet regner ut det samme.** `plansamme.py`: sju rederier i sju døgn (sør, midt, nord og Stad, sommer og vinter, med og uten spilleren om bord), hvert minutt likt i fangst, penger, diesel, plass, mannskap og planer. `tests/unit/regnfort.test.mjs`: været, tidevannet og brottsjøene er like til siste desimal fra Lindesnes til Vardø et helt år.

**Hvorfor målene ikke nås uten å endre det spillet regner ut:**

- **Én båt etter en natt:** av de 6,5 sekundene er rundt fire en kald start. Samme natt spilt tre ganger på samme side tar 6,9, 3,2 og 2,3 s. Nettleseren må gjøre koden rask først, og kartet, fiskefeltene og bølgene rundt båten regnes ut for første gang. Å legge koden i egne filer, så nettleseren kan huske den ferdig gjort, er prøvd og ga ingenting (6,1 mot 5,8 s, tre ganger hver).
- **Flere båter:** det er ikke lenger noe stort igjen å rette. Det største enkeltområdet med ti båter er å bytte mellom båtene (15 %), så bølgene (13 %), arbeidsfordelingen (13 %) og lasterommet (12 %). Å la være å bytte tilbake mellom hver båt kunne gitt rundt 5 % for de få med mange båter, og er ikke gjort: det rører det alle båter går gjennom hvert minutt.
- **Målene ba om fem til ti ganger raskere.** Det krever at spillet gjør noe annet: lengre steg mens du er borte (endrer fangsten), eller at du slippes inn mens de andre båtene spilles av. Begge er valg for Jonas, ikke en retting.

**V6, taket på 56 timer:** med én båt er ventingen på taket nå rundt 20 sekunder, med fem halvannet minutt og med ti tre minutter. Anbefalingen står: taket heves ikke for alle. De med én båt kunne tålt det.

### Hvor lenge ekte spillere venter

`tools/oppstart/borte.sql`, sju døgn fram til 02.01.2027, 21 500 oppstarter av et lagret spill. «Venter» er tida fra 3D-bildet er bygd til lasteskjermen er borte. Det som spilles av før 3D er klart, er ikke med; «Hele oppstarten» viser det også.

| Plattform | Borte | Oppstarter | Venter, midten | Venter, tregeste tidel over | Hele oppstarten, midten | Tregeste tidel over |
|---|---|---:|---:|---:|---:|---:|
| Android | 0–2 t | 5 893 | 0,0 s | 1,0 s | 7,8 s | 15,7 s |
| Android | 6–12 t | 491 | **5,7 s** | **22,3 s** | 14,6 s | 37,3 s |
| Android | 12–30 t | 146 | 11,6 s | 41,1 s | 26,7 s | 61,4 s |
| Android | over 30 t | 35 | 22,0 s | 69,6 s | 37,4 s | 97,6 s |
| iPhone og iPad | 0–2 t | 8 149 | 0,0 s | 0,0 s | 5,0 s | 8,5 s |
| iPhone og iPad | 6–12 t | 862 | 0,0 s | 6,4 s | 7,6 s | 15,1 s |
| iPhone og iPad | 12–30 t | 447 | 1,9 s | 8,9 s | 9,7 s | 17,3 s |
| iPhone og iPad | over 30 t | 120 | 8,0 s | 22,5 s | 16,5 s | 35,3 s |
| PC og Mac | 6–12 t | 160 | 0,0 s | 10,1 s | 12,7 s | 31,5 s |
| PC og Mac | over 30 t | 47 | 11,2 s | 42,6 s | 24,3 s | 68,9 s |

- **Android etter en natt er der det merkes.** Midt på treet er 5,7 s ekstra, og hver tiende venter over 22 s.
- Antall båter er ikke med i meldingen, så radene er alle rederier samlet; nesten alle har én båt.

## Færre garn i sjøen gir mer penger

`plandekning.py --navn garn21-*`: 15- og 21-metringen med garn, sju spilldøgn i mars, spillet lukket, tre frø. Kroner i døgnet etter lott og drift, med tapt redskap trukket fra. Fet er best.

| Båt | Sted | En fjerdedel | Halvparten | Tre fjerdedeler | Alt (dagens plan) | Trekk for sent med alt |
|---|---|---:|---:|---:|---:|---:|
| 15-metringen (160 garn) | Nord | 18 200 | 26 600 | **31 400** | 18 400 | 19 av 26 |
| | Midt | 9 000 | 17 600 | **22 500** | 15 600 | 15 av 56 |
| | Sør | 4 800 | **7 900** | 6 100 | 5 200 | 17 av 59 |
| 21-metringen (240 garn) | Nord | **5 500** | 3 200 | 1 800 | −900 | 27 av 27 |
| | Midt | 17 600 | **24 700** | 19 200 | 14 800 | 21 av 47 |
| | Sør | 6 800 | 11 100 | **13 100** | 3 800 | 30 av 39 |

- **Alt garnet i sjøen er aldri best.** Både halvparten og tre fjerdedeler slår dagens plan på alle seks. Den beste mengden gir 2 600–12 900 kr mer i døgnet.
- **Grunnen er kvaliteten og tapene:** fisken blir stående for lenge (21-metringen i sør får 9 kr kiloen med alt og 17 med tre fjerdedeler), og mer redskap går tapt i uvær.
- **21-metringen i nord henter for sent også med en fjerdedel** (25 av 31). Der er det ikke mengden: hun ventet på været en tredjedel av tiden og seilte 26 timer mot 15 i midten. Tallene i nord spriker mest (−13 900 til 5 700 med alt).
- **Tre frø og én uke i mars.** Retningen er lik på alle seks, men den beste andelen er ikke én fast prosent. Regelen bør derfor være «så mye mannskapet rekker å hente i tide», ikke «tre fjerdedeler».

## Teinekatamaranen gjennom året

`plandekning.py --navn teinekat-*`: 14 spilldøgn i juni, september og november, to frø, spillet lukket (mars står i tabellen over alle båtene). Kroner i døgnet, med tapt redskap trukket fra.

| Redskap | Nord (jun / sep / nov) | Midt | Sør |
|---|---:|---:|---:|
| Juksa | 22 800 / 23 700 / 24 200 | 21 000 / 17 400 / 15 400 | 20 100 / 20 000 / 18 500 |
| Teiner | 11 000 / 7 900 / 16 100 | 100 / 700 / 500 | 400 / −400 / 400 |
| Garn | 2 300 / 3 300 / 3 100 | 900 / 400 / 800 | 1 200 / 700 / 1 200 |

- **Båten som er laget for teiner, tjener mest på juksa** på alle tre stedene og i alle tre sesongene. Teinene lønner seg i nord og går omtrent i null ellers.
- Planen står riktig: ingen stopp, nesten ingen sene trekk. Dette er balanse, ikke en feil i driftsplanen.
- **Det er viktig for fiskeriåret:** å gå over til teiner når kvoten er tatt, hjelper bare i nord med dagens tall.

## Lønner båt nummer to seg?

`planreder.py --navn reder2`: 80 kjøringer, 30 spilldøgn i mars, to frø, samme mannskap i begge. Netto etter lott, drift og renter, før skatt, avdrag og premier (Skreifestivalen i mars ga 3 000–15 000 kr i noen av kjøringene i nord; den er flaks og er tatt ut 31.12.2026). Alle båtene går med samme redskap. (Breiflabbraden er fra første runde, `--navn reder`.)

| Fra én båt til | Nord, juksa | Nord, line | Sør, juksa | Sør, line |
|---|---:|---:|---:|---:|
| **Trebåten alene** | 378 000 | 81 000 | 187 000 | 44 000 |
| + plastsjark med rett (leid mannskap) | −179 000 | +36 000 | +35 000 | −55 000 |
| + plastsjark med rett (du på henne, trebåten ved kai) | +35 000 | +199 000 | +335 000 | +47 000 |
| Trebåten byttet i plastsjark med rett | +35 000 | +188 000 | +323 000 | +58 000 |
| **Havsjarken med rett alene** | 635 000 | 483 000 | 633 000 | 246 000 |
| + plastsjark uten rett (leid mannskap) | −17 000 | −237 000 | −42 000 | −121 000 |
| + plastsjark uten rett, breiflabbgarn | – | – | −13 000 | −34 000 |
| + plastsjark uten rett (du på henne, planen laget etterpå: dagturer) | −275 000 | −497 000 | −212 000 | −265 000 |
| + plastsjark uten rett (du på henne, planen laget før: døgndrift sitter igjen) | −265 000 | −336 000 | −185 000 | −158 000 |
| + plastsjark med egen rett | +179 000 | +90 000 | +3 000 | −16 000 |
| Havsjarken byttet i garnsjark, retten med | −63 000 | −25 000 | −205 000 | −28 000 |

**Breiflabbraden er usikker:** det ene av de to forsøkene sto 556 av 720 timer på «Finner veien …». Det andre gikk omtrent i null (−2 700 og −1 400 kr på båten).

Avdrag kommer i tillegg. Avdrag og renter til sammen er 44 700 kr i måneden for plastsjarken med rett som første båt med kvoterett (247 000 kr selv, Kystfondet), 35 400 kr med rett som båt nummer to (990 000 kr selv) og 7 900 kr uten rett (170 000 kr selv).

**Etter avdrag** er endringen med plastsjark med egen rett +167 000, +77 000, −10 000 og −28 000 kr. Med rett ved siden av trebåten: −195 000, +19 000, +18 000 og −72 000. Byttet: +18 000, +172 000, +307 000 og +41 000.

**Det tallene sier:**

- **En båt til uten egen kvoterett taper i alle fire når hun fisker som en torskebåt.** Hun kan bare ha bifangst. Med juksa slippes nesten alt ut, med line inndras en del. Hva hun kan tjene på arter hun har lov til å lande, måles for seg (`plandekning.py --uten`: breiflabb, kveite, krabbe og sjøkreps, fire årstider).
- **For trebåten er det bedre å bytte enn å legge til en båt med leid mannskap.** Kjøpes en båt med rett ved siden av, mister trebåten plassen i åpen gruppe og går med tap i tre av fire. Ligger hun ved kai mens du kjører den nye, er resultatet det samme som å bytte: forskjellen er 3 000–12 000 kr og går begge veier. (I første runde var det litt bedre å beholde henne i alle fire.)
- **Havsjark og plastsjark med hver sin rett lønner seg i nord.** I sør er forskjellen mindre enn spennet mellom to frø.
- **Å gå over på båt nummer to koster mest på båten du forlater.** Havsjarken med tre leide og dagturer tjener 188 000–379 000 kr mindre enn med deg om bord. Beholder hun døgndriften, tjener hun 10 000–149 000 kr mer enn med dagturer. **Rettet:** feilen med døgndrift er altså ikke grunnen til at raden er dårlig, slik det sto her før.
- **Kvoten setter taket.** Med juksa i nord er hele torskekvoten med fleksen tatt etter 6–12 spilldøgn, også for båt nummer to. Havsjarken går da fra 66 000 til 5 000 kr i døgnet. En måned sier derfor lite om et år; årsmålingen svarer på det.
- Plastsjarken med leid mannskap i «sør, line» fisker 14–17 timer i døgnet og leverer bare 300–350 kg. Det ligner feilen med fullt bløggekar, så den kolonnen har trolig en feil i seg.

### Et helt fiskeår med juksa

`planreder.py --navn aar`: 360 spilldøgn fra 2. januar (60 ekte døgn), ett frø, bare juksa, begge båtene ved samme mottak. Tusen kroner på året, etter lott, drift, renter og avdrag, før skatt.

| | Nord | Mot én båt | Sør | Mot én båt | Egne penger inn |
|---|---:|---:|---:|---:|---:|
| **Trebåten alene** | 2 040 | | 2 433 | | |
| + plastsjark med rett (leid mannskap) | 2 113 | +72 | 3 305 | +872 | 395 |
| + plastsjark med rett (du på henne, trebåten ved kai) | 4 167 | +2 126 | 7 077 | +4 644 | 395 |
| Trebåten byttet i plastsjark med rett | 4 193 | +2 153 | 6 840 | +4 407 | 364 |
| **Havsjarken med rett alene** | 6 786 | | 9 341 | | |
| + plastsjark uten rett (leid mannskap) | 6 545 | −241 | 8 372 | −969 | 306 |
| + plastsjark med egen rett (leid mannskap) ¹ | 7 273 | +799 | 8 572 | −769 | 1 173 |
| Havsjarken byttet i garnsjark, retten med | 4 879 | −1 907 | 6 334 | −3 007 | 68 |

Egne penger er kjøpet med redskapet. ¹ Nord er snittet av to nye år med hvert sitt frø (`aar-s4`, `aar-s0`): +139 og +1 458, mot 6 786 og 6 163 for havsjarken alene. I det første året manglet plastsjarken styrmann fra døgn 99 og sto resten av tiden («Feilene målingen har funnet»), så det er byttet ut. Trebåten alene i nord sto de siste 26 døgnene, og trebåten ved siden av plastsjarken i sør de siste 49. Det er trolig hvilefeilen: den siste turen ble avbrutt halvveis, og båten lå deretter i havn og ventet på neste avgang uten stopp eller beskjed. **To av fire trebåter med deg om bord endte året slik.** De to radene er derfor noe for lave. Turene lot seg ikke gjenskape på minuttet, så sammenhengen er lest av mønsteret, ikke sett.

**Det året sier:**

- **Å bytte opp fra trebåten lønner seg klart.** En større båt med kvoterett som du kjører selv, dobler til tredobler inntekten.
- **Å legge til en båt lønner seg i nord og ikke i sør når begge fisker på samme sted.** Ved siden av havsjarken ga plastsjarken med egen rett i snitt 799 000 kr mer i nord, for 1 173 000 kr i egne penger, og 769 000 mindre i sør. De to årene i nord spriker mye (+139 000 og +1 458 000). Ved siden av trebåten er det 72 000 i nord og 872 000 i sør. Plastsjarken tjente 2 071 000 og 2 222 000 kr for seg i nord, men havsjarken tjente 1 768 000 og 601 000 mindre enn alene, fordi de deler bestanden. (Overslaget på 1,5 millioner som sto her, regnet ikke med det og var for høyt.)
- **Hvorfor trebåt og plastsjark med leid mannskap gir så mye mindre enn å kjøre plastsjarken selv** (Codex' spørsmål; 2 054 000 kr i nord, 3 772 000 i sør): i nord fanger plastsjarken like mye uten deg (316 mot 325 tonn). Forskjellen er lotten: mannskapet får 5 938 000 av 8 735 000 kr når du er borte, 4 032 000 av 9 144 000 når du er med og har din egen part. Mot å bare ha trebåten er det et tap til: hun går fra 2 040 000 til −107 000 kr, fordi hun mister plassen i åpen gruppe når rederiet får en kvoterett. I sør kommer det i tillegg at plastsjarken leverer mindre (415 mot 581 tonn), med to båter på samme bestand.
- **I sør taper den første båten mer enn den andre tjener,** med ett frø. Plastsjarken med egen rett tjener 1 648 000 kr før renter, men havsjarken går fra 9 341 000 til 7 087 000 på samme sted. De fisker på den samme bestanden. **Om båt nummer to lønner seg på et annet felt, er ikke målt over et år,** og det er det viktigste åpne spørsmålet om rederiet.
- **I nord er torskekvoten med fleksen tatt etter 19–41 spilldøgn** (3–7 ekte døgn), for båt nummer to etter 27–33. Båtene ligger ikke stille etterpå; de fisker videre 320–342 døgn, men inntekten faller til en tredjedel eller halvparten.
- **Etter det går det meste av fisken ut igjen.** Havsjarken i nord leverer 499 tonn og slipper 1 557 tonn (torsk og sei over kvoten). Planen går ikke over til noe den har lov til å lande, og sier det ikke.
- **I sør tar juksa aldri torskekvoten;** der leveres det jevnt hele året.
- **Båten uten rett** leverer 10 tonn i nord og 58 i sør, og slipper 627 og 433. Det er 98 og 88 % av fangsten; for havsjarken i nord er det 76 %, for trebåten alene 83 %.
- **Alle starter med tre millioner på konto** (`fresh` i `_planlab.py`; påpekt av Codex), så målingen viser om det lønner seg, ikke om spilleren klarer seg. Lagt sammen døgn for døgn, med termin hver 30. dag, er ingen av de tolv kjøpene under null etter det første døgnet, og etter 30 døgn er de 339 000–1 092 000 kr i pluss. Men det er regnet etter hele døgn, før skatt, uten redskapet (68 000–136 000 kr), og fra 2. januar, som er den beste tiden i nord. En spiller med akkurat nok til kjøpet, i en dårlig sesong, er ikke prøvd.

## Hva en båt uten kvoterett kan tjene

`plandekning.py --uten`: 192 kjøringer på 14 spilldøgn, leid mannskap, to frø, fire årstider. Netto regnet om til 30 spilldøgn, etter lott og drift, før renter, avdrag og skatt. Plastsjark / havsjark, i kroner. **Hun er alene om ringen.**

| Fiske | Mars | Juni | September | November |
|---|---:|---:|---:|---:|
| Juksa etter det hun får lov til, nord | −16 000 / −17 000 | 6 000 / 12 000 | 13 000 / 30 000 | 33 000 / 70 000 |
| Juksa etter det hun får lov til, midt | 18 000 / 34 000 | 101 000 / 166 000 | 65 000 / 115 000 | 85 000 / 120 000 |
| Juksa etter det hun får lov til, sør | 89 000 / 123 000 | 101 000 / 143 000 | 82 000 / 130 000 | 63 000 / 93 000 |
| Kveite med juksa, nord | stengt | 8 000 / 21 000 | 11 000 / 49 000 | 50 000 / 104 000 |
| Kveite med juksa, midt | stengt | 67 000 / 139 000 | 51 000 / 95 000 | 64 000 / 131 000 |
| Kveite med juksa, sør | forbudt | forbudt | forbudt | forbudt |
| Breiflabbgarn, nord | stengt | 15 000 / 28 000 | 53 000 / 77 000 | 40 000 / 64 000 |
| Breiflabbgarn, midt | stengt | 19 000 / 40 000 | 31 000 / 39 000 | 48 000 / 59 000 |
| Breiflabbgarn, sør | 5 000 / 15 000 | 17 000 / 34 000 | 12 000 / 27 000 | 16 000 / 23 000 |
| Vanlige garn, nord | 15 000 / 32 000 | 7 000 / 10 000 | 2 000 / 4 000 | 11 000 / 13 000 |
| Vanlige garn, midt | 18 000 / 28 000 | 4 000 / 7 000 | −6 000 / −6 000 | 2 000 / 3 000 |
| Vanlige garn, sør | 12 000 / 41 000 | 13 000 / 21 000 | −6 000 / −4 000 | 6 000 / 12 000 |

- **Det finnes nesten alltid noe som lønner seg,** men ikke det samme overalt: juksa i sør hele året og i midt fra juni, kveite og breiflabb i nord om høsten. Avdrag og renter på en plastsjark uten rett er 7 900 kr i måneden.
- **I nord om våren er det ingenting for juksa,** og kveite og breiflabb er stengt.
- **Kveite sør for 62° N er forbudt hele året** (høstingsforskriften § 39, lest i Lovdata 31.12.2026; funnet av Codex). Spillet lar deg likevel fiske den (se feilene under). De målte tallene, 8 000–55 000 kr, er tatt ut av tabellen.
- **To båter på samme sted deler fisken.** Målt rent på nytt etter en innvending fra Codex (`plandekning.py --uten --baat plastsjark --redskap juksa --sted sor --dager 31 --mann 105`): samme mannskap, samme sted, samme startdato, 30 spilldøgn, to frø, juksa i sør i mars.

  | Plastsjark uten rett | Netto på 30 spilldøgn |
  |---|---:|
  | Alene | 82 000 (75 000–89 000) |
  | Med havsjarken på samme sted | 28 000 (26 000–31 000) |

  Første døgn er forskjellen en femtedel; fra andre døgn er den over halvparten, fordi feltet er fisket ned. Havsjarken taper også: 566 000 mot 633 000 kr (rentene på 3 900 kr for den nye båten er tatt ut; de føres uten båt og havnet på den du følger, funnet av Codex). Rederiet gikk derfor 42 000 kr ned med båt nummer to. Fisket hun et annet sted, ville det grovt vært 78 000 kr opp før avdrag. Det er regnet, ikke målt; spredt drift måles etter D4-1b.
- **Det er feltet som gjør det, ikke mottaket.** Codex pekte på at båtene også deler pris: et mottak som har fått mye av en art, betaler inntil 10 % mindre for den, men aldri under minsteprisen (`clsPrice`; full virkning ved 4 tonn, og halvparten er borte etter et døgn). De samme kjøringene skiller de to:

  | Juksa i sør, 30 spilldøgn | Levert i alt | Pris per kg |
  |---|---:|---:|
  | Havsjarken alene | 52 700 kg | 24,90 kr |
  | Havsjarken og plastsjarken på samme sted | 53 600 kg | 24,60 kr |
  | Plastsjarken alene | 14 000 kg | 24,50 kr |

  To båter tok nesten ikke mer fisk enn én, 1,7 %. Prisen falt med rundt 1 %, i kroner 16 000 på hele fangsten (Codex). Snittprisen følger også arten, størrelsen og kvaliteten, så dette er et grovt tall; prøvene etter 1b regner prisfallet direkte ved hver levering.

  **Hvor de 42 000 kronene ble av:** fisken var verdt 9 000 kr mer, men lotten steg med 40 000, drivstoffet med 6 000 og rentene med 4 000 kr. Av de 40 000 er 12 240 kr fast bestmannshyre på plastsjarken, 408 kr i døgnet (Codex; målt, `hyre` i `_planlab.py`), resten lott. Den samme fisken ble flyttet fra en båt der mannskapet får 49 % (du er med selv), til en der de får 74 % (leid skipper). Båt nummer to tjente penger for seg, mens rederiet tjente mindre. Mottaket kan bety mer med større båter og i det ekte spillet, der andre spilleres leveranser teller med; de er ikke med i målingen.
- **Artene deler felt.** Torsk, hyse, sei, lyr, lange, brosme, uer, kveite og breiflabb trekkes fra den samme lokale bestanden (`S.stock`). Blåkveite, snøkrabbe og leppefisk har hver sin, og kongekrabbe, taskekrabbe, sjøkreps og hummer har en felles (`takeStock`). Makrell trekkes ikke ned. En breiflabbåt tar altså av den samme fisken som torskebåten. Teinene får også litt torsk og brosme (Codex; `SELQ.teine`): målt 5 kg på en uke med 12 teiner ved Hammerfest, mot 10 500 kg med juksa på samme båt og sted. Det betyr ingenting for de andre båtene.
- **Tapene i «Lønner båt nummer to seg?» gjelder altså to båter som gjør det samme på samme sted.**
- Krabbe og sjøkreps med teiner måles for seg (teinekatamaranen).
- **Kontrollene:** regnskapet, fisken, drivstoffet og framgangen holder i alle 192. Kontrollen «samme lagring ved starten» slo ut i 48 av 96 par, men bare på telleren for antall lagringer og på hvilke merker spilleren alt hadde fått (båten, mannskapet og utstyret). Ingen av dem rører fangst eller penger, og skriptet ser bort fra dem fra neste kjøring.

## Feilene målingen har funnet

Alle hører til D4-1b. Ingen er rettet.

**Hvem de treffer** (lagringer oppdatert siste 14 dager, 2 045 med båtliste, lest 31.12.2026): trebåten 1 235, havsjarken 350, plastsjarken 114, 21-metringen 106, snekka 105, hurtigsjarken 68, teinekatamaranen 67, 15-metringen 28, snøkrabbebåten 5 og autolineren 2. Hvilefeilen sitter altså på båten flest har, og garnmengden på en av de vanligste store båtene.

| Feil | Hva som skjer | Hvor | Sett hos spillere |
|---|---|---|---|
| Fullt bløggekar og utslitt mannskap | Uten deg om bord går ingen til bordet når alle er over 85 % slitne (`workAssign`). Karet blir aldri tømt, trekket aldri ferdig, og mannskapet får aldri hvile. Gjenskapt på seks båter, med line og med garn (Codex) | `13-work.js`, `05-vessels.js` (`fish`), `04-crew.js` | 3 av 540 spillere hadde tre eller flere døgn på rad på sjøen uten fangst siste 30 dager. Ikke sikkert at alle har denne årsaken |
| Døgndrift uten vaktfolk | Planen velger døgndrift når den lages, og da trengs fire om bord. Går du over på en annen båt, sitter døgndriften igjen, men hvilevaktene slutter (`plan2WatchTick` krever fire). Lages planen etter byttet, blir det dagdrift. Det samme gjelder når noen slutter, er syke eller har fri. Funnet av Codex, bekreftet i koden | `06k-plan3.js` (`plan3Rhythm`), `06h-plan2-engine.js` (`plan2WatchTick`, `plan2Key`) | Ukjent |
| En feil på én båt stopper båtene etter henne | De får ikke minuttet sitt, og det som er betalt før feilen, betales på nytt hvert minutt | `03-simulation.js` (`eachVessel`) | Sjelden: 8 av 64 363 innsendte feil siste 30 dager kom inne i en båts minutt, hos minst 2 spillere. Om noen betalte to ganger, er ikke kjent. Prøvd med en feil lagt inn med vilje |
| Planen lages med feil båts redskap | Bytter du båt mens planen lages, brukes den andre båtens redskap, og hun kan bli rigget om | `06h-plan2-engine.js` (`plan2Make`), `06k-plan3.js` (`plan3Make`) | Ukjent |
| «Finner veien …» i dagevis | Båten ligger der kartet har dybde 0 ved land, og veien ut finnes ikke. Den prøves på nytt hvert tiende minutt, og du får ikke vite det | `06d-plan-felles.js` (`drFetch`) | 16 døgn med over ti timer siste uke |
| Fiskeriet stenger mens planen går | Breiflabb med garn er forbudt nord for 62° N fra 20. desember til 20. mai. Planen vet det ikke: båten går ut hver dag, prøver å sette, får nei og går hjem. Laget 12. desember og spilt 14 døgn: 21 forsøk, og rundt 2 600 kr tapt hver dag hun er ute. Regelen er merket som et varsel og ikke som stengt, så `plan2RulesWhy` slipper henne ut. Steder og arter som er merket stengt, stopper planen som de skal | `03e-rules.js` (`bf39`), `06h-plan2-engine.js` (`plan2RulesWhy`) | Ukjent |
| Kveite kan fiskes i sør | § 39 forbyr det hele året sør for 62° N, og Regler-appen sier det samme. Men fangsten, jukseutstyret og planen spør `kveiteClosed(H)`, som bare ser på datoen. En båt uten kvoterett med leid skipper og kveiteutstyr settes til og med på kveite av planen selv. Regelen i Regler-appen mangler merket som stopper planen (Codex). Lå i backloggen fra steg 59, da ikke sjekket mot Lovdata | `03-simulation.js` (`kveiteClosed`), `03e-rules.js` (`kv39`), `06h-plan2-engine.js` (:669) | Ukjent |
| Styrmannen får hyre også uten døgndrift | Mannskap-appen og patchnotatet sier «en styrmann på døgndrift», og `priser-og-salg.md` det samme. Koden betaler ham hver midnatt så lenge han har rollen, også på dagturer, ved kai og mens planen venter. Planen gir ham rollen av seg selv når du ikke er om bord, uten å si at det koster 408 kr i døgnet (500 kr fra 24 m). Håndboka sier «hver dag». Funnet i kontrollen av Codex' punkt om hyra | `04-crew.js` (`payMates`), `06k-plan3.js` (`plan3Roles`) | Alle med leid skipper og to eller flere om bord |
| Båten venter for alltid på at du skal bli uthvilt | Du er om bord på en båt uten køyer. Hun snur for sjøen og legger seg ved nærmeste lille kai, der du ikke har noe sted å sove. Mannskapet blir uthvilt, men energien din står stille, og avgangen flyttes en halvtime fram hver halvtime. Teksten sier «Mannskapet hviler». Regelen som skal sende henne hjem for at du skal få sove, gjelder ikke når hun ligger ved kai. Prøvd over 14 døgn: ett av fire frø sto de siste ti døgnene med fisk om bord og garna 178 timer på overtid. Samme venting oppstår i ei hjemhavn uten hvile for deg og ved en rorbu du ikke har råd til (lest i koden, ikke sett i mars-kjøringene). #1054 gjør det sjeldnere (hun går ikke ut og snur gang på gang), men retter ikke dette | `06h-plan2-engine.js` (`plan2WxHome`, `plan2Boundary`, `plan2MeRest`) | Ikke undersøkt |
| Skipperen eller styrmannen slutter, og båten står til du kommer | Også når flere er igjen om bord. Prøvd: havsjarken med to igjen og 15-metringen med fire igjen stoppet begge ved kai etter 26 timer med «må både en skipper og en styrmann være utnevnt». Planen utnevner dem selv når den lages, men ikke når en slutter. I årsmålingen lå plastsjarken i nord 261 spilldøgn (43 ekte døgn) slik; hun hadde bare én igjen, så **der hadde en ny styrmann fra planen ikke hjulpet:** du må ansette, og meldingen sier i stedet at du skal utnevne noen du ikke har. Fri og skader er slått av i målingen, så i spillet skjer det trolig oftere | `06h-plan2-engine.js:629` (`plan2CrewWhy`), `06k-plan3.js` (`plan3Roles`) |Ikke sjekket |
| Feil forklaring når redskapet er på drift eller tapt | Dreggene slipper i uvær, og redskapet driver i 48 spilltimer (åtte timer på klokka) før det er tapt for godt. En av rederiets båter med radar kan finne det så lenge. Planen sier «ingen garn om bord» hele uka i stedet: den leter bare innen 0,5 km fra feltets midte, og de tapte lenkene i målingen sto 0,65 og 2,07 km unna. Teksten den har for tapt, sier dessuten «meld det» også mens det fortsatt kan finnes | `06g-plan2.js` (`planDay`), `10-gear.js` (`gearAdrift`, `GDRIFT`) | «Ingen garn om bord» dag etter dag |
| Autolineren slutter å fiske etter første tur | Planen avslutter ikke turen når krokene er brukt opp, og regner ikke med tiden det tar å hente redskapet når drivstoffet er lavt | `06g-plan2.js` (`p2AutoEnd`), `04-crew.js` (`tripLeft` vet alt om krokene) | Ikke sjekket; 2 lagringer har båten |
| Båt uten rett fisker for ingenting | Prøven på 14 døgn: 137 timer fiske, 23 tonn sluppet ut, 19 kg beholdt. Advarselen kommer når planen lages, ikke under drift | `06g-plan2.js` (`plan2Check`) | Ukjent |

**Dette holdt:** årsskiftet, spillet lukket midt i setting, trekking og lossing, motorstopp på én av ti (båten går videre etterpå, og de andre merker det ikke), og to like båter med ulikt redskap. Kjørt på nytt med de rettede skriptene. I motorprøven sto en annen båt fast i 72 timer: det er linebåten med fullt bløggekar, og hun gjør det uansett motorstoppet.

## Færre folk om bord

`plandekning.py --navn folk`: sju båter, 10 spilldøgn i mars, uten deg om bord. «Står fast» betyr redskapsarbeid uten framgang i over et døgn i strekk.

| Leid mannskap | Line | Garn |
|---|---:|---:|
| 1 | planen lar seg ikke lage (trenger skipper og styrmann) | det samme |
| 2 | 25 av 42 står fast | 15 av 42 står fast |
| 3 | 2 av 30 står fast | 9 av 30 står fast |

Med to leide og full last line står hurtigsjarkene og 15-metringen fast i alle forsøkene, og havsjarken i fire av seks. Med tre leide er lina nesten kvitt feilen. For garn gjelder det de tre største båtene. To er det minste planen godtar uten deg om bord, så dette er oppsettet en spiller får når han går over på båt nummer to.

## Når kvoten blir full med garn i sjøen

`planflaate.py vanskelig slutt` (forslagene er Codex'): havsjark med leid mannskap, fire garnlenker i sjøen, seks spilldøgn videre fra samme utgangspunkt, snitt av to frø.

| Utgangspunkt | Skipperen | Landet | Av neste års kvote | Inndratt | Netto på seks døgn |
|---|---|---:|---:|---:|---:|
| 1 500 kg igjen av ordinær kvote | setter på nytt, som i dag | 6 431 kg | 1 907 kg | 2 669 kg | 67 800 kr |
|  | setter til fleksen er tatt | 5 526 kg | 1 907 kg | 1 785 kg | 63 900 kr |
|  | **setter til ordinær kvote er tatt** | 3 174 kg | 1 474 kg | 0 kg | 51 700 kr |
|  | setter ikke mer | 1 298 kg | 0 kg | 0 kg | 19 000 kr |
|  | henter med en gang | 1 254 kg | 0 kg | 0 kg | 21 900 kr |
| Ordinær kvote nettopp tatt, hele fleksen igjen | setter på nytt, som i dag | 6 449 kg | 1 907 kg | 4 182 kg | 38 900 kr |
|  | setter til fleksen er tatt | 3 174 kg | 1 907 kg | 1 064 kg | 34 000 kr |
|  | **setter ikke mer** | 1 298 kg | 1 233 kg | 0 kg | 19 000 kr |
|  | henter med en gang | 1 254 kg | 1 192 kg | 0 kg | 21 900 kr |
| 200 kg igjen av fleksen | setter på nytt, som i dag | 6 182 kg | 200 kg | 5 630 kg | 6 900 kr |
|  | setter til fleksen er tatt | 2 294 kg | 200 kg | 1 962 kg | 5 300 kr |
|  | **setter ikke mer** | 1 298 kg | 200 kg | 1 033 kg | 4 800 kr |
|  | henter med en gang | 1 254 kg | 200 kg | 992 kg | 5 900 kr |

- **Nesten all inndragningen kommer av garn som settes etter at kvoten er tatt.**
- **Slutter skipperen å sette når den ordinære kvoten er tatt, blir ingenting inndratt.** De fire lenkene som sto ute da kvoten var tatt, tok alene 1 233 kg av fleksen på 1 907 kg. Fleksen er altså den bufferen planen kaller den.
- **Setter han til fleksen er tatt, er det for sent:** 1 100–2 000 kg inndras likevel, fordi garn fortsatt står ute.
- **Når fleksen er tatt, er det nesten ingenting igjen å tjene:** 900–2 100 kr på seks døgn, mot 3 700–4 600 kg mer inndratt.
- **Prøven stopper litt for sent (funnet av Codex, bekreftet i koden).** Den ser på kvoten når dagen legges (`planDay`), ikke før hver setting, så lenker som alt ligger i dagen, settes selv om kvoten blir full underveis. De 1 474 kiloene i raden «setter til ordinær kvote er tatt» er derfor et høyt anslag, og «setter til fleksen er tatt» kan også ha blitt dårligere enn den måtte. Radene «setter ikke mer» og «henter» er ikke rammet.
- **Det koster mindre å stoppe enn nettoen viser.** Stoppet gir 12 000–20 000 kr mindre på seks døgn, men sparer 433–674 kg av neste års kvote. Mot «setter til fleksen er tatt» i første utgangspunkt er det 12 200 kr for 433 kg, altså 28 kr per kilo (Codex). De samme garnene tjente rundt 17 kr netto per landet kilo i prøven. Fisker båten opp kvoten sin også neste år, er det som står igjen, grovt 3 000–9 000 kr.
- Dette er garn på én båt i mars. Årsmålingen er med juksa og svarer ikke på dette.

## Sett hos spillerne og forklart

253 døgn på en uke så ut som hele døgn på sjøen uten fangst. Av 271 slike døgn med et døgn etter seg i planen kom fangsten dagen etter i 218: `plan_day` teller fangsten den dagen båten kommer inn. Det var altså turer over flere døgn, ikke en feil.
