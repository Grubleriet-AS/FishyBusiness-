# Havflåten bygget på nytt: grunnlaget (24.12.2026)

Jonas 24.12.2026: «Jeg vil ha nye og forbedrede modeller av alle båtene i havflåten. Den eneste båten jeg er ganske fornøyd med er
kystnotbåten 38, men selv denne vil jeg forbedre. Du må huske å ha en høy grad av realisme og at båtene bygges og modelleres for den
typen fiske de er laget for, og at mannskapet kan løse arbeidsoppgavene ombord på en realistisk måte.»

Grenen er `claude/focused-cori-wcbkgi`. Dette dokumentet erstatter det som står om formen til de fem båtene i eldre dokumenter
(`snokrabbe-grunnlag.md`, `snokrabbe-bygging.md`, avsnittene om modellene i `docs/systemer/3d-baater-og-animasjon.md`). Målene i `VESSELS`
er uendret, så fart, last, kaiplass og pris er som før.

## 1. Nivået

- **Detaljnivået er bestemt av Jonas:** «alle modellene du lager av havflaten burde ha minst 119588 trekanter», og om tråleren på
  137 466: «Det er bra. Jeg tenker det nivået er der vi må ligge». `havkit.run` stopper en modell under 119 588; målet er rundt 137 000
  eller mer, brukt på ekte utstyr og ikke på finere oppdeling av flater.
- Midtnivået er høyst 40 000 trekanter, fjernnivået rundt 4 000.

| Type | Skript | Nær | Midt | Fjern | Før (nær) |
|---|---|---|---|---|---|
| `snokrabbe` | `krabbe50.py` | 148 710 | 27 261 | 2 761 | 124 273 |
| `autoliner` | `al45.py` | 151 412 | 28 556 | 2 629 | 25 129 |
| `bunntral` | `tral60.py` | 178 499 | 33 212 | 3 437 | 23 694 |
| `pelagisk` | `not75.py` | 223 086 | 39 954 | 4 289 | 38 648 |
| `ringnot38` | `ringnot38.py` | 151 068 | 29 357 | 3 449 | 119 588 |

Tallene er lest i de eksporterte filene, med glasset regnet med i nærmodellen. Modellfilene er 1,9–2,9 MB hver pakket (før 0,3–1,9).
De hentes først når en av båtene trengs: egen båt, en i nærheten eller verftet (`npc:false` i `SPEC3D`, `askOnly` i `ui/11-boot.js`).
Før hentet alle spillere alle fem i bakgrunnen etter oppstart. En test som setter spillerens båt til en
av dem, ber om modellen først: `await models(pg, 'bunntral')` fra `tests/_env.py`.

## 2. Felles deler: `tools/boats/havkit.py`

Alle fem bygges på de samme delene: skroget som én flate (`Hull`: spanter, sprang, baug, bulb, kjøl, malingsbånd delt nøyaktig med
`bands`), ekte åpninger med karm (`holes()`), innsiden av skansekledningen med spanter, dekk med hull, vegger med vinduer, dører og det som
henger på dem (`Wall`), styrhuset med glass rundt og brem (`wheelhouse`, `brim_name`), tromler, vinsjer, ankerspill, knekkbomkraner,
master, lanterner, rekker, trapper, lys, pullerter, brannposter, ventiler og slanger.

- **`check()`** regner deplasementet, vannlinjenes jevnhet, høyeste punkt mot `air` i `VESSELS`, og lanternene etter Sjøveisreglene
  vedlegg I (`lantern_rules`), og det som er særegent for båten (fritt over tråldekket, vaierne klar av huset).
- **`tests/unit/havflaaten.test.mjs`** måler de eksporterte filene: trekantene, de mørke feltene, at navnet og logoen ikke er skjult, at
  sløyebenken og blødekaret står fritt, og at trålvaierne går klar av galgen.
- **Kollisjonssjekken** (`clash`): ingenting av modellen der mannskapsbåten, flåtene, bøyene, dørene, arbeidsplassene eller trappene er.
- **Skyggen på store flater** (`calm_shade`): skyggen bakes per hjørne, og en sveisekant eller en stripe som sto én centimeter ut, gjorde
  platehjørnet ved siden av svart. Trekantene dro det mørke opptil en meter utover siden. Etter bakingen måles skyggen på nytt fra 10 cm
  utenfor platen og brukes der den er lysere; det som ligger i ekte le, er like mørkt. Bare havflåten bruker det (`shade_fix` i
  `bpyutil.export_boat`).
- **Redningsutstyret på andres skip** (`lifesaving`): en del for seg (`lsa`) på plassene i `kit`, som `npcModel` legger på mellommodellen. Den står aldri i `lodm`: den er også gangkartet for mannskapet (`deckMap`).
- **`qa/poke.py`**: ingenting stikker ut gjennom skutesiden.
- **`python3.11 tools/boats/<skript>.py check | fast | dry | export`**; `fast export` eksporterer uten de store bildene (30–50 s).

## 3. Kildene

Bilder og omtaler av ekte fartøy, bare til å se på: ingen bilder ligger i repoet, og ingen navn, merker eller logoer er i modellene.

| Type | Forbildene | Det som ble hentet |
|---|---|---|
| Ringnot og pelagisk trål | [Knester](https://www.worldfishing.net/new-vessels/karstensen-delivers-new-knester-to-long-established-pelagic-operator/1506048.article) (75,2 × 15,6 m), [Havfisk](https://www.worldfishing.net/news/new-vessels/new-pelagic-catcher-for-alesund-operator/), [Finnur Fríði](https://www.worldfishing.net/news/new-vessels/newbuild-faroese-pelagic-flagship/), [Sille Marie](https://www.worldfishing.net/new-vessels/sille-marie-joins-norwegian-enterprise/1489910.article), Herøyhav og Magne Arvesen (bairdmaritime.com) | To nettromler til babord på linje med hekkporten, notbingen nedsenket til styrbord, notkran med transportrulle akter, pumpekran forut |
| Frysetråler | [Volstad](https://www.worldfishing.net/news/new-vessels/tersan-shipyard-delivers-volstad/), Havstrand, Havbryn, Sunderøy | Innredningen forut under lukket hvalrygg, delte trålvinsjer i le, langt åpent tråldekk med luker, slipp mellom to hus, dørene i galgen |
| Autoliner | Frøyanes, [Geir](https://www.worldfishing.net/news/vessels-shipyards/skipsteknisk-designed-longliner-geir/), Leinebris, Argos Helena, Østerfjord | Helt lukket skrog med to rader koøyer, haleport til styrbord med skyvedør, port og slisk i hekken, åpen brønn med luke og kran forut |
| Snøkrabbe | Polarbris, Vaigach, Zenith, Gandvik-1 (bairdmaritime.com) | Huset helt forut, langt teinedekk mellom høye sider med galleri, halestasjonen der siden er lav, skrå gnagelister under den |
| Kystnot | Pilotbåtens byggerapport og sidebilde (`sulebas-pilot-grunnlag.md`) | Linjene, sprangen, fargene og siluetten er de samme som før |

Hovedmålene kommer fortsatt fra tegningene Jonas viste 06.10.2026.

## 4. Båt for båt: slik går arbeidet

**Snøkrabbefartøyet (`snokrabbe`).** Lina kommer over blokka på portalen, rundt haleren og ned på dekk; teina hektes, svinges inn under
taket og tømmes på sorteringsbordet. Hannene går ned til fabrikken, de små ut gjennom siden. Teina går akterover på båndet i le under
galleriet til stabelen, eller videre ned renna og ut over hekken når lenka settes. Knekkbomkranen til babord løfter stablene og lasten.

**Autolineren (`autoliner`).** Hun fisker innenfra: lina hales gjennom porten i styrbord side på hoveddekket, over rullen i karmen, og
fisken tas med gaff og sklir inn i fiskerenna. Mannskapet kommer ut til haleplassen gjennom døra i bakveggen. Lina settes gjennom porten i
hekken og ned slisken. Losseluka og kranen står i brønnen forut, foran styrhuset.

**Frysetråleren (`bunntral`).** Vinsjer, nettrommel, fiskeluker, slipp og dører ligger på linje akterover. Vaierne går klar over dekket fra
vinsjene under skjermdekket til blokkene i galgen. Taket på husene på hver side av slippen
er plassen der dørene hektes av på en ekte tråler; i spillet går ingen dit.

**Ringnotsnurperen (`pelagisk`).** To fiskerier side om side. Til babord pelagisk trål: to nettromler i trapp, trålvinsjene i le under
skjermdekket, hekkporten med rulle og dørene i galgene. Til styrbord ringnot: snurpevinsjene ved galgen ved rekka, notkranen med kraftblokk,
notbingen bak veggene sine og sin egen halvdel av hekkporten. Fiskepumpa og vannskilleren står på fordekket.

**Kystnotbåten (`ringnot38`).** Snurpevaierne går fra vinsjen over de to blokkene i galgen ved styrbord rekke. Notvinsjen med tre valser
tar nota inn over rekka og sender den akterover i notkanalen; kraftblokka drar den opp og legger den i bingen, der to mann stabler den.
Nota går ut igjen over valsene på hekken. Fiskepumpa går over siden i kranen forut, og silekassa skiller fisk og vann over tankene.

## 5. Avvik funnet og lukket

| # | Avviket | Rettingen |
|---|---|---|
| 1 | De gamle havbåtene hadde mannskapsbåten bakt inn i skroget; spillet skar den ut på egen båt (`MOBCUT`) og ga plassene i kode (`KITADD`) | Plassene står i modellen (`kit`), koden er borte |
| 2 | Tråleren og snurperen: deler av utstyret gikk gjennom skutesiden | `qa/poke.py`, delene flyttet inn |
| 3 | Kystnotbåten: 947 t mot 800, og den hvite linja over bunnstoffet manglet midtskips | Rundere slag og finere innløp (893 t); platene deles nøyaktig ved malingsgrensen (`bands`) |
| 4 | Kystnotbåten: rederilogoen havnet oppå den hvite stripa | Logosøket i `vessel3d.js` lar et jevnt malingsbånd gå foran en plass over en stripe |
| 5 | Mannskapsdøra i spillet lå på feil dekk på fire av båtene, og dekk uten vei opp sto på gangkartet | Den første døra i `doors` er arbeidsdøra; `deckMap` og `deckPoints` rettet (`dekklenke.test.mjs`) |
| 6 | Navnet manglet på styrhuset på snøkrabbefartøyet, tråleren og snurperen (bremmen er for bred for søket) | `nameHouse` i modellen (`brim_name`) |
| 7 | Kystnotbåten: mannen ved notkranen sto på en plattform han ikke kunne nå | To mann stabler nota i bingen |
| 8 | Lanternene syntes nesten ikke om natta, på gamle og nye havbåter: lyset lå inne i linsa | Lyset tegnes foran glasset (`lampOut`, `docs/systemer/sjofart-og-lover.md`) |
| 9 | Tråleren hadde ingen lamper der de to røde lysene uten styring tennes, og snurperen ingen grønn lampe over den hvite til tråling; lysene hang i lufta | Egne lamper på formastene (`NUC` i `tral60.py`; grønn på `not75.py`), og `sikker.test.mjs` sjekker at hver lanterne sitter i en lampe |

| 10 | Mørke felt rundt vinduer, luker, striper og under rekka på alle fem (Jonas 24.12.2026: «den mørke "bleedingen"»): 8–17 % av skutesiden | `calm_shade`; nå 0,5–1,5 %, som er ekte le under lister og karmer |
| 11 | Kystnotbåten: et lite mørkt trekant stakk ut foran stevnen (innsiden av skansekledningen gikk 0,4 m forbi den) | `Hull.inside` stopper ved stevnen |
| 12 | Alle spillere hentet de fem modellene i bakgrunnen, og de er 2,5 ganger så store som før (41 MB i minnet) | Hentes først når en av dem trengs (`npc:false`) |
| 13 | Blåser og bøyestenger på autolineren, reservekuler og gummiruller på tråleren, blåser og snurperinger på snurperen og kystnotbåten var modellert inn; de hører til redskapet spilleren kjøper | Tatt bort; bare brakettene og ringstanga står |
| 14 | Rederilogoen på snøkrabbefartøyet lå bak gnagelistene | Egen plass mellom listene (`logos` i modellen, lest av `logoStrips`) |
| 15 | Sløyebenken og blødekaret sto inne i vinsjer og pullerter på tråleren, snurperen og kystnotbåten | Egne plasser (`work` i modellen) |
| 16 | Kystnotbåten: navnet på styrhuset lå inne i takbremmen (også på den gamle modellen) | `nameHouse` |
| 17 | Ringnotsnurperen: trålvaierne gikk gjennom bjelken og beina i hekkgalgen | Beina 0,85 m lenger ut, dørene henger 0,35 m lavere |
| 18 | Andres havbåter hadde tomme krybber på nært hold, og det samme hadde alle båter i «Se båten i 3D» | Enkle flåter, bøyer og mannskapsbåt på andres skip nær ved (delen `lsa`, `lifesaving` i `havkit.py`; de ekte er 39 000–87 000 trekanter, mer enn skipet selv på den avstanden), og de ekte i visningen (`drawSafety` i `24-cinema.js`) |
| 19 | Folk snublet: tråleren hadde 30 cm høye bærere til dekksplankene, 16 cm høye skinner under nettrommelen og en 14 cm høy føring; på kystnotbåten sto en puller en halv meter fra notrenna i gangen langs rekka | Festene i flukt med dekket, skinnene og føringen 7–8 cm (foten går ned høyst 8,5 cm i et steg, `FOT.DROP`), pulleren flyttet til x 9,6 (`crewclip`: treffene borte på begge) |
| 20 | Første utgave av rad 18 la det enkle utstyret i `lodm`, og kontrollen fant at det flyttet baugtauet og en fender på tråleren opp på brodekket og ga et gulv på taket av mannskapsbåten på snøkrabbebåten | Utstyret er en egen del som bare andres skip får; `havflaaten.test.mjs` ser at dekket er uten det, at ingen vei går mer enn én dekkshøyde rett opp, og at ingen går på taket av flåtene |
| 21 | På den nye tråleren kom ikke folk fra tråldekket til båtdekket og bakken (bare en leider), så baugtauet og fenderen forut sto midtskips | En trapp fra vinsjerommet opp gjennom skjermdekket ved skottet (`CW` i `tral60.py`), med karm og rekke rundt luka, og som vei i gangkartet: baugtauet går fra x −28,7 forut. Kartet følger bare en trapp når foten står på gulvet den nevner (`deckMap` i `vessel3d.js`; før gikk trappa til brodekket fem meter rett opp fra tråldekket) |
| 22 | Fenderne på de store skipene hang en halv meter under rekka, 7–10 m over sjøen og langt over kaia | De senkes i linene til kaikanten og ligger mot skutesida der (`fendLow` i `15-env-mooring.js`), og et langt tau legger seg langs sida i stedet for å gå gjennom skroget (`sideX`). Bare der rekka er 3,5 m eller mer over vannet |
| 23 | I havner lenger enn 40 km fra der 3D-en startet, lå båten uten fortøyningstau, og under bunkringen manglet slangen, tallene på pumpa og den som holder pistolen, til siden ble lastet på nytt (alle båter, fra før; pullertene og pumpa selv ligger i havneenhetens modell og sto der) | Kaia og pumpa i havna hun ligger i, slås opp når hun er der (`bollardsAt` i `05-quays-breakwaters.js`, `bunkerHere` i `11-bunker.js`); `moortest` prøver Farsund, Ålesund og Øst-Finnmark |
| 24 | Kontrollen fant at to av fenderne på kystnotbåten hang inne på dekket ved lavvann: målingen av skutesida gikk inn gjennom en lenseport i skansekledningen | Sida måles i tre høyder og den bredeste gjelder (`sideX`); `moortest` prøver laveste vannstand i døgnet i Øst-Finnmark |

Logoen på tråleren og ringnotsnurperen krysser fortsatt en malt stripe: et jevnt felt der er for lavt til å gi en logo som er stor nok.

**Gemini som andre øyne** (24.12.2026, bilder av alle fem fra spillet): det den mente var feil, ble målt og avvist. Notbingen og davitene
den savnet, er der (utsnittet skjulte dem). Haleporten på autolineren står midtskips som på tegningene fra 06.10.2026. Styrhuset på
tråleren ser slippen fra akterposisjonen på hver side av tårnet (regnet ut). Kraftblokka på kystnotbåten står over notkanalen, som på
pilotbåten.

## 6. Det som er antatt

- Mål på tvers, høydene inne i husene og plasseringen av smått utstyr er lest av bilder på øyemål, ikke av tegninger.
- Skroget i vannlinja er 3–5 % kortere enn lengden over alt i `VESSELS`, som på ekte båter med utfall forut.
- Deplasementet ligger 4–12 % over `disp`; spillets fart og krenging regnes av `VESSELS`, ikke av modellen.
