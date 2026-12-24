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
| `snokrabbe` | `krabbe50.py` | 148 710 | 27 081 | 2 761 | 124 273 |
| `autoliner` | `al45.py` | 152 685 | 28 376 | 2 629 | 25 129 |
| `bunntral` | `tral60.py` | 178 475 | 32 726 | 3 353 | 23 694 |
| `pelagisk` | `not75.py` | 227 454 | 39 750 | 4 289 | 38 648 |
| `ringnot38` | `ringnot38.py` | 151 824 | 29 253 | 3 449 | 119 588 |

Tallene er lest i de eksporterte filene, med glasset regnet med i nærmodellen. Modellfilene er 1,9–2,9 MB hver pakket (før 0,3–1,9). De hentes bare når båten trengs, ikke ved oppstart.

## 2. Felles deler: `tools/boats/havkit.py`

Alle fem bygges på de samme delene: skroget som én flate (`Hull`: spanter, sprang, baug, bulb, kjøl, malingsbånd delt nøyaktig med
`bands`), ekte åpninger med karm (`holes()`), innsiden av skansekledningen med spanter, dekk med hull, vegger med vinduer, dører og det som
henger på dem (`Wall`), styrhuset med glass rundt og brem (`wheelhouse`, `brim_name`), tromler, vinsjer, ankerspill, knekkbomkraner,
master, lanterner, rekker, trapper, lys, pullerter, brannposter, ventiler og slanger.

- **`check()`** regner deplasementet, vannlinjenes jevnhet, høyeste punkt mot `air` i `VESSELS`, og lanternene etter Sjøveisreglene
  vedlegg I (`lantern_rules`), og det som er særegent for båten (fritt over tråldekket, vaierne klar av huset).
- **Kollisjonssjekken** (`clash`): ingenting av modellen der mannskapsbåten, flåtene, bøyene, dørene, arbeidsplassene eller trappene er.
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
vinsjene under skjermdekket til blokkene i galgen. De som hekter av dørene, står på taket av husene på hver side av slippen.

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

## 6. Det som er antatt

- Mål på tvers, høydene inne i husene og plasseringen av smått utstyr er lest av bilder på øyemål, ikke av tegninger.
- Skroget i vannlinja er 3–5 % kortere enn lengden over alt i `VESSELS`, som på ekte båter med utfall forut.
- Deplasementet ligger 4–12 % over `disp`; spillets fart og krenging regnes av `VESSELS`, ikke av modellen.
