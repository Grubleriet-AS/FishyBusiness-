# Håndboka som oppslagsverk (14.12.2026)

Status: **OV1–OV5 bygd 14.12.2026, OV6 bygd 15.12.2026** (Jonas: «Kjør på.»). Fasene står i køen som steg 240–249. Neste på sporet: OV7 (steg 246), `docs/planer/start/ov7-maalingen.md`; OV8 (steg 249) venter på 244, som er ferdig.

## Hva Jonas ba om

Jonas 14.12.2026: «jeg får hele tiden enormt mye spørsmål fra spillere på discord og forskjellige andre steder. Jeg tenker derfor at informasjonen de trenger ikke er tilgjengelig nok innad i spillet, og i den anledning tenker jeg at vi må lage en slags wiki for spiller, og jeg tror måten vi skal gjøre det på er en re-build av Håndbok-appen på telefonen i spillet. Spillet starter å bli så komplekst at vi trenger et skikkelig oppslagsverk som faktisk gir spillerne svarene de trenger.»

## Målet (godkjent av Jonas 14.12.2026)

> En spiller som lurer på noe, finner svaret i Håndboka på under et halvt minutt, uten å forlate spillet og uten å spørre på Discord. Jonas svarer på et spørsmål med en lenke, og den som søker på nett, finner siden og spillet.

Det holder når:

1. **Emner, ikke opplæringsrekkefølge**, med «Vanlige spørsmål» på forsida. Dryppene fortsetter som opplæring ved siden av.
2. **Søk på egne ord:** søket finner siden også når spilleren bruker et annet ord enn spillet.
3. **Ett sted å lete:** søket finner også innholdet i Fiskeguiden, Regler › Lær mer og varekortene. De appene står der de er og lenker inn.
4. **Tallene spilleren styrer etter, rett fra spillets data** (også havnene og hva de har). Årsaker forklares i ord; formlene bak fangst og fiskelykke vises ikke.
5. **Åpen og søkbar:** hver side er også en vanlig nettside, norsk og engelsk, bygd fra samme innhold, lesbar uten innlogging og synlig for Google.
6. **Ett trykk fra der spørsmålet oppstår:** hvert nei og hvert trekk lenker til forklaringen, og de vanskelige begrepene har et «?».
7. **Vi ser hullene:** søk uten treff og «fant du svaret?» telles i admin-dashbordet, og forsida følger det.

Avgjort i samme økt:

- **Adressene:** norsk på `detstorebla.no/handbok/…`. Engelsk på `detstorebla.no/en/handbook/…` nå, og flyttet til `thecoldbluegame.com/handbook/…` med varig videresending (301) når det domenet er oppe (Jonas: den engelske utgaven skal hete The Cold Blue og dele verden med den norske; ikke satt opp ennå).
- **Koblingene mellom språkene** (hreflang og kanonisk adresse) lages av byggeskriptet fra dag én. Hver side er kanonisk for seg selv, parene går begge veier, `x-default` er den engelske.
- **Senere fase:** kalkulatorer (bare de som ikke røper formlene), Discord-bot, guider skrevet av spillere.
- **Utenfor:** å flytte eller fjerne Fiskeguiden, og et eget wiki-verktøy ved siden av spillet.

## Hva som finnes i dag

- **Håndboka** (`src/js/ui/07c-handbook.js`, 70 KB): `HB` er rundt 70 tips i kapitlene 2–7 (`HB_CH`), hvert med `when()` (når det drypper) og `show()` (hvor det peker), og 13 leksikonoppføringer i kapittel 8 (`lex:true`, nesten bare redskap). Appen er `HBUI.page()` med søkefeltet `#hbQ`, som bare ser etter søketeksten i tipsets navn og tekst (`includes`). Tilstanden er `S.hb`. Hvert drypp sender `cloudEv('hb', {id, how})`, og admin viser det (`admin_hb`, `hbView` i `src/admin/visning/trakt.js`). Testen er `tests/hbtest.py`.
- **Fiskeguiden** (`src/js/ui/06f-fishguide.js`): artene per måned og år, redskapet mot arten (`GEARS`, `take`), lest fra modellen.
- **Regler › Lær mer** (`laerHtml` i telefonens regelapp) og **varekortene** (`src/js/ui/05a-itemcard.js`, med `ITEM_HB` som peker inn i Håndboka).
- **Egne nettsider ved siden av spillet** finnes alt: `build.mjs` (linje 242) setter `src/legal/*.html` sammen med stil og logo til `dist/`, og serveren (`tools/server/Caddyfile`, `try_files {path} {path}.html`) viser dem uten `.html`. Undermapper virker på samme måte, så `dist/handbok/kvote.html` blir `/handbok/kvote` uten endring på serveren.
- **Kjernen kan kjøres i Node:** `tests/unit/run.mjs` setter `src/js/core/*` sammen i malens rekkefølge og kjører den i `node:vm`. Samme grep kan lese tallene (`VESSELS`, redskap, arter, steder) ut til nettsidene i bygget.
- **Testadressen er alt skjult for Google** (`noindex` når `CHANNEL` er satt, `build.mjs` linje 128).
- **Spørsmålene fra Discord:** rundt 45 fra `#triks-og-tips` 25.11–13.12.2026, sortert under.

## Det Discord-spørsmålene viser

| # | Emne | Antall | Typisk |
|---|---|---|---|
| 1 | Kvote, hjemmel og båtbytte | ca. 10 | «Hva gjør jeg når torskekvota er fisket opp?», «Mister jeg kvota hvis jeg bytter inn?», «Halve kvota på båten er brukt, finnes det en med full?» |
| 2 | Hvilket redskap, og hvor lenge | ca. 9 | «Hvor lenge skal en line stå?», «Tjener man mer på line enn garn?», «Betyr x/t ekte timer eller spilltimer?» |
| 3 | Hvilken båt nå | ca. 7 | «Plastsnekke eller vente til plastsjark?», «Må jeg kjøpe nye halere når jeg bytter båt?» |
| 4 | Driftsplanen | ca. 7 | «Kan jeg fiske med line og garn på driftsplan og være borte?», «Planen er klar, men båten går ikke» |
| 5 | Hvor er fisken | ca. 6 | «Hvor er det blåkveite?», «Noen triks for å finne gode områder?» |
| 6 | Mannskap og hvile | ca. 5 | «Kan jeg ordne mat til mannskapet?», «Hvordan flytter jeg mannskap mellom båter?» |

- **Svarene finnes ofte, men blir ikke funnet.** Patchnotatet 01.12.2026 sier at lina har tatt det meste etter seks til åtte timer; 13.12 spør en spiller hvor lenge lina skal stå, og får «10–15 t» av en annen.
- **Over halvparten er «hva lønner seg», ikke «hva er».** Derfor to sidetyper utover faktasiden: **side om side** (båtene eller redskapene i én tabell) og **veivalg** («Kvota er full, hva nå?» med veiene og hva hver koster, i ord).
- **«Hvor er fisken» besvares ikke med steder** (felles verden, et område tømmes), men med hvordan man finner den: utbredelsen per art, dybdene, sesongen, ekkoloddet.

Hele spørsmålslista står nederst; den er prøven på punkt 1 og 2 i målet.

## Slik bygges det

- **Én kilde:** hver side er en egen fil `src/handbok/<id>.json` (som patchnotatene, så to økter aldri kolliderer): emne, type (`fakta`, `sideomside`, `veivalg`, `sporsmaal`), tittel og tekst på norsk og engelsk, **andre ord** spilleren kan søke på, lenker til nabosider, og hvor «Vis meg» peker.
- **Tall settes inn med merker** i teksten (for eksempel båtens juksaplasser), aldri skrevet for hånd. I spillet slås merket opp når siden vises. For nettsidene slår bygget dem opp ved å kjøre kjernen i Node.
- **Rask start vernes:** innholdet ligger ikke i spillsiden, men som én hashet datafil som hentes når Håndboka åpnes første gang (som modellene). Søkeindeksen lages i bygget.
- **Dryppene røres ikke i oppførsel.** De blir en egen avdeling («Tips underveis») i den nye appen, og `S.hb` er uendret (ingen endring i lagret spillerdata).

## Fasene

Hver fase er én økt. «Ferdig når» skrives fullt i startmeldingen for fasen; her står kortformen.

| Fase | Bygger | Filer | Tester og måling |
|---|---|---|---|
| **OV1 Grunnmuren** | Sideformatet, faktamerkene, oppslaget av tall i spillet og i Node, datafila og lasteren, sjekken som er rød når et merke ikke finnes eller en side mangler ett av språkene. Tre prøvesider. | `src/handbok/`, ny `tools/handbok/`, `build.mjs`, ny `src/js/ui/07d-oppslag.js` (inn i malen), `tests/run.py` (`COVER`) | Ny enhetstest for merkene (sett rød først). Mål: spillsidens størrelse uendret, datafila hentes først når appen åpnes. |
| **OV2 Appen** | Ny Håndbok-app: forside med «Vanlige spørsmål» og emnene, sidevisning for de fire typene, søk med andre ord og rangering, treff også i Fiskeguiden, Lær mer og varekortene, «Tips underveis» for dryppene. Sender `cloudEv` for sidevisning, søk uten treff og «fant du svaret?». | `ui/07c-handbook.js`, `ui/07d-oppslag.js`, `styles.css`, telefonens `06-render.js` og `14-act.js`, patchnotat | `hbtest.py` utvidet; ny søkeprøve med Discord-spørsmålene (rød på dagens søk). Begge formater (800×1280, 1280×800). Ett `ask_gemini`-kall etter malen for mobil-UX. |
| **OV3 Innholdet, del 1** | Emne 1–3: kvote, hjemmel og båtbytte; redskap og ståtid; båtene side om side; veivalgene «Kvota er full», «Neste båt», «Juksa, garn eller line». Rundt 20 sider, begge språk. | `src/handbok/*.json` | Søkeprøven grønn for emne 1–3. Regelverket sjekket mot Fiskeridirektoratet, Lovdata og Råfisklaget, med kilden på siden. Tallene sjekket mot koden av merkene. |
| **OV4 Nettsidene** | `dist/handbok/<side>.html` og `dist/en/handbook/<side>.html` fra samme filer: forside per språk, kanonisk adresse, hreflang begge veier, `x-default`, `sitemap.xml`, `robots.txt`, «Åpne i spillet» (lenke som åpner appen på siden) og «Del lenke» i appen. Bryter for den engelske adressen (ett sted). | `build.mjs` eller `tools/handbok/nett.mjs`, ny `src/handbok/side.html` og `side.css`, `ui/07d-oppslag.js`, `ui/11-boot.js` (lenka inn) | Ny lett test: hver side har maken sin, lenkene svarer, ingen side uten kanonisk adresse; testkanalen har `noindex`. Sidevekt målt (mål: under 50 KB per side, ingen skript nødvendig for å lese). |
| **OV5 Lenkene i spillet** | «Hvorfor?» ved avslagene og trekkene (Autonav sier nei, driftsplanen avviser, kvota full, inndragning, levering avvist, bølgegrensa), og «?» ved begrepene (åpen gruppe, hjemmel, lott, sløyd og rund vekt). | UI-filene som viser meldingene (kartlegges i startmeldingen), `ui/07d-oppslag.js` | Én sjekk per lenke: riktig side åpnes. Begge formater. |
| **OV6 Innholdet, del 2** | Emne 4–6 og resten: driftsplanen, hvor er fisken (utbredelse per art), mannskap og hvile, havnene med hva de har, økonomien (lott, skatt, sluttseddel), sikkerhet og vær. De gamle leksikonoppføringene flyttes inn. | `src/handbok/*.json` | Søkeprøven grønn for hele lista. Stikkprøver langs kysten for havnetabellen (sør, midt, nord). |
| **OV7 Målingen i admin** | Visningen i trakt-fanen: mest leste sider, søk uten treff, andel «fant svaret», og hvilke «Hvorfor?»-lenker som brukes. | `src/admin/visning/trakt.js`, ny migrering (`admin_oppslag`, bare tillegg) | `src/admin/` og `supabase/` er `hoy` i `tools/ci/risiko.py`: fasen blir en ferdig testet PR som venter på Jonas. |

Rekkefølgen er valgt slik at Jonas kan svare med lenke så tidlig som mulig (etter OV4), med det største emnet på plass.

## Valgene (besvart av Jonas 14.12.2026)

- **V1 Rekkefølgen: A.** Innhold del 1, så nettsidene, så resten (rekkefølgen i tabellen over).
- **V2 Hvem leser tekstene:** Jonas valgte ingen av forslagene, men skrev: «Du kontroll-leser alt og krysssjekker.» Ingen side venter på Jonas. **Hver side kontrolleses og kryssjekkes av økta før den går ut** (se under).
- **V3 Engelsk: A.** Skrives i samme økt som den norske; sjekken i OV1 er rød når et språk mangler.

### Kontrollesingen (V2)

Gjelder hver side i OV3 og OV6, og hver side som skrives senere:

1. **Hver påstand har et opphav.** Et tall er et merke som slås opp i spillets data. En påstand om hvordan noe virker, peker på funksjonen i koden den er lest fra. En påstand om ekte regelverk har kilden (Fiskeridirektoratet, Lovdata, Råfisklaget) på siden.
2. **En fersk agent kryssjekker.** Den får sidene og koden, ikke øktas egen oppsummering, og leter etter påstander som ikke stemmer med koden, som mangler opphav, eller som sier noe annet på engelsk enn på norsk.
3. **Det som ikke lar seg bekrefte, går ikke ut.** Påstanden strykes eller skrives om til det koden faktisk gjør. Den blir aldri stående som «trolig».
4. **Meldingen til Jonas sier** hvor mange sider som ble sjekket, hva som ble rettet, og hva som ble strøket.

## Antatt eller usikkert

- **Tall som regnes i UI-filene** (Fiskeguidens `take`, varekortenes tall) kan ikke leses i Node slik kjernen kan. OV1 må enten flytte de rene funksjonene til kjernen (`middels` risiko) eller la nettsidene bruke bare kjernens tall. Avklares i OV1 med tre prøvesider.
- **Tjenestearbeideren** (`src/pwa/sw.js`, `hoy`) faller tilbake på spillsiden når en navigasjon feiler uten nett. Om den også fanger `/handbok/…` for en som har spillet installert, er ikke prøvd. Må den endres, blir det en PR til Jonas.
- **Serveren:** jeg har lest at `try_files` dekker undermapper, men ikke prøvd det. Trengs en egen regel for hurtigbufring eller `sitemap.xml`, er det et endret serveroppsett, som stopper nattens slipp til det er kjørt.
- **Om Google faktisk tar inn sidene,** ser vi først uker etter OV4. Å melde `sitemap.xml` inn i Google Search Console kan bare Jonas gjøre (utenfor repoet).
- **Antall sider** (rundt 50) er et anslag fra spørsmålene, ikke en opptelling av alt spillet har.
- **Emne 1 er vanskelig å skrive riktig:** hvordan hjemmel, gruppe, brukt kvote på en brukt båt og innbytte henger sammen, må leses ut av `docs/systemer/kvoter-og-regler.md` og koden før teksten skrives.
- **Ikke prøvd på iPhone** (Jonas har ikke iPhone): feillista fra spillerne der leses etter OV2 og OV4.

## Hva planen ikke gjør

- Endrer ikke spillets navn til The Cold Blue i den engelske utgaven, og retter ikke linja i `CLAUDE.md` om navnet. Det er en egen jobb.
- Viser ikke priser i butikken for ekte penger, 💎 eller noe fra databasen på de åpne sidene.
- Bygger ikke kalkulatorer, Discord-bot eller innsending av guider.
- Retter ikke feilene og ønskene som sto mellom spørsmålene (ingen folk på dekk under juksing, lang rute i driftsplanen, detaljer i rorhuset), og undersøker ikke påstanden om at mannskap som sendes hjem før lossing, ikke får lott.

## Bygd i OV1 (steg 240, 14.12.2026)

- **Sideformatet:** `src/handbok/<id>.json`, reglene i `src/handbok/LES.md`, leseren i `tools/handbok/sider.mjs` (`les`, `lesAlle`, `tekster`, `pakke`). Bygget stopper på en fil som ikke er en side, og på en `se` som peker på en side som ikke finnes.
- **Tallene:** `src/js/core/18-fakta.js`. `hbFakta(nøkkel)` gir tallet fra spillets data (`baat.<id>.<felt>`, `staa.<slag>.best`, `staa.<slag>.pst.<t>`, `staa.spis`, `tid.*`), `hbTekst` fyller merkene `[[nøkkel]]` i en tekst, `hbTabell('baater')` gir båtene side om side. En ukjent nøkkel gir `undefined`.
- **Sjekken:** `tests/unit/handbok.test.mjs` leser hver side med byggets egen leser og er rød når et merke eller en tabell ikke finnes, eller når norsk og engelsk ber om ulike tall.
- **Levert til spillet:** `build.mjs` skriver `dist/handbok.json` (5,8 KB for tre sider) og tar den med i versjonen. `OPPSLAG` (`src/js/ui/07d-oppslag.js`) henter den første gang Håndboka åpnes, med versjonen i adressen. Spillsiden har ingenting av innholdet.
- **Vist:** gruppen «Oppslag» øverst i dagens app (`HBUI.list`), én rad per side, og siden med avsnitt, overskrifter, lister, tabell og «Se også». Søket ser etter hele søketeksten i tittelen, `ord` og teksten, og står som det var når spilleren går tilbake fra en side.
- **Tre sider:** `line-staatid`, `baatene-side-om-side`, `spilltid`.
- **Store tabeller** (Jonas 14.12.2026, da han så båttabellen): første kolonne står stille mens resten dras sidelengs, annenhver rad har egen tone, og en skygge i kanten viser at det er mer. Regelen gjelder alle tabeller som kommer.
  - **To feil rettet 23.12.2026 (PR #972, steg 272):** første kolonne la seg over «Håndboka» øverst når tabellen ble rullet opp (samme lag som overskriften; tabellboksen har nå sitt eget, `isolation` på `.hb-tw`), og en lenke langt nede på en side åpnet neste side like langt nede. Hver side er nå et eget sted for telefonens rulling (`hbPage` og `hbTop` i `ui/phone/06-render.js`): en lenke åpner øverst, og «Tilbake» går dit du sto. Voktes av `tests/artsbater.py`, som var rød før rettingen.
- **Fasene heter OV1–OV7** (oppslagsverk). De het HO1–HO7 i første utkast, men HO1–HO3 er alt «Hopp over ruta» (steg 104–106) i køen.
- **Den uavhengige kontrollen (14.12.2026)** sjekket de fem punktene og fant sju ting, alle rettet samme dag:
  - Prisen i båttabellen var `VESSELS.price`, som er 30 til 350 millioner for lite for havbåtene (verftet viser `havPrice`, med tillatelsen) og mangler hjemmelens verdi for tilbudene med kvote. **Prisen er tatt ut** og har ingen nøkkel før den er verftets eget tall (OV3).
  - Tre båter verftet har som «kommer» (`lock`), sto i tabellen. Den viser nå bare båtene som kan kjøpes.
  - «Etter to døgn» for teinene var et tall skrevet for hånd: nå merket `staa.teine.dor`.
  - Prosentene er kurven for redskap som ikke er fullt (`soakCurve`); et sett på mye fisk fylles før. Siden sier det nå.
  - `PHONE.app` ble kalt som funksjon (sidefeil i `itemcardtest` og `telefonflate`), og `hbtest` skrev feillista uten merkelappen `tests/run.py` leser, så den slapp gjennom der. Begge rettet.
  - Søket ble tømt på vei tilbake fra en side, og hentingen ble bedt om på nytt for hver opptegning. Rettet.
  - En tom ordliste for ett språk ble godtatt av leseren. Nå stoppes den.
- **Kjent og ikke rettet i OV1:** uten nett finnes sidene først etter at Håndboka er åpnet én gang med nett (tjenestearbeideren forhåndslagrer ikke `handbok.json`, og den er `hoy`: tas i OV4 som PR til Jonas om det trengs). En åpen fane fra forrige bygg kan hente nyere sider og vise «?» for et tall den ikke kjenner, til den lastes på nytt.
- **Avklart av det som var usikkert:** tall som regnes i skjermkoden, ble ikke nødvendig i OV1: alt de tre sidene trenger, står i kjernen. Spørsmålet står fortsatt for Fiskeguidens `take` (OV3 og OV6).
- **Ikke gjort:** tjenestearbeideren og serveren er ikke rørt og ikke prøvd for `/handbok/…` (OV4). Bølgegrensa per båt er ikke i tabellen: koden har flere grenser (`risk[0]`, `risk[1]`, `seaLim`, driftsplanens 95 %), og hvilken spilleren skal styre etter, må leses ut før den får en nøkkel (OV3).

## Bygd i OV2 (steg 241, 14.12.2026)

Det hele står i «Appen bygd om (OV2)» i `docs/systemer/opning-og-veiledning.md`. Kort:

- **Forsida** med «Vanlige spørsmål», emnene og «Tips underveis» (dryppene, som før). **Søket** over sidene, Fiskeguiden, Lær mer, varekortene i Nettet og tipsene, med bøyninger og sammensetninger; ingen treff gir «Send spørsmålet». **Sidetypene** vises hver for seg. **`flater`** og `OPPSLAG.forFlate` står klare for Magnus (steg 244). `**fet**` og `[[side-id]]` i teksten; et tallmerke krever nå punktum.
- **Tellingen:** `hbs`, `hbq` (søk uten treff) og `hbsvar`. Visningen i admin er OV7.
- **Søkeprøven** (`tests/unit/hbsok.test.mjs`) har bare de tolv spørsmålene som har en side ennå; OV2b, OV3 og OV6 legger til sine. Prøven krever riktig side **først**, strengere enn «blant de tre første», siden tre sider ellers gjør prøven tom.
- **Gemini (ett kall, før og etter i begge formater)** fant at radene ikke viste at de åpner noe, og at «Tips underveis» ikke sa hva det er: pil på radene og en linje under er lagt til. Ja/Nei er målt til minst 48 px med 14 px mellom. Gemini mente også at de grå merkelappene og den mørke paletten er svake i sollys; det er telefonens felles palett (D5), ikke Håndbokas, og er ikke endret her.

## Bygd i OV2b (steg 247, 14.12.2026)

Det hele står i «Sidene for de første ti minuttene (OV2b)» i `docs/systemer/opning-og-veiledning.md`. Kort:

- **Åtte sider** for menyene en ny spiller møter, hver med `flater`, så «?» der åpner dem: Lever, Is, Fiskeutstyr, Last, Vær, Fiskeguide, Kvote og Regler. Menyene uten side gikk fra 43 til 35 av 45.
- **Bølgegrensa:** Vær-varselet farger etter `riskLevel` (gul fra `risk[0]`, rød fra `risk[1]`, vind etter `risk[2]` og `risk[3]`), og det er det spilleren ser og styrer etter. Det er de som har nøkler (`baat.<id>.bolgegul` …) og tabellen `bolger`. `seaLim` (der båten søker ly) og driftsplanens 95 % står ikke i appen og har ingen nøkkel.
- **Kvotene** følger spillets år (`kvote.*`, sjekket i 2026 og 2028). Uten spillklokke er de `undefined`; OV4 gir nettsidene året, som avgjort i punkt 2 over.
- **Kryssjekken (fersk agent, alle åtte sidene, setning for setning på begge språk):** alle merkene ga riktig tall. Rettet: feil navn på knapper og faner (Mottak › Lever, «Lever fangst»; kvalitetene heter Ekstra, A, B, Skadd og Vrak; på engelsk «Catch», «Waves offshore», «The year», «Learn», «Want to keep clear of the cod?»), sluttseddelens vekter (sløyd fisk står med sløyd vekt, rundvekta i en egen rad), felleskostnadene (alt betalt, trukket før delingen), at størrelsen også gir prisen, at mettingen på mottaket stopper ved minsteprisen, at første fylling is er gratis også under veiledningen, at bare isen på fisken tar plass, at «Sløy om bord» ikke finnes på alle båter, at utstyr også kan bestilles i Nettet, at halerne kjøpes under Elektronikk og haler, alderstillegget (alle i åpen gruppe får det i spillet), ferskfiskordningen og ingen vederlag for fangst tatt med vilje, og kildene (J-209-2026, FOR-2010-03-12-390 § 3, høstingsforskriften § 51 a). Strøket: «ublødd fisk blir dårlig dobbelt så fort» (all fangst er blødd i spillet, `addCatch`), is i sekker (alle mottak har isrenne: `ice` og `mottak` settes likt i `01-world.js` og `06b-coastports.js`), og tallene «48 timer» og «hver tredje time», som ikke har noen nøkkel.
- **Den uavhengige kontrollen (`/kontroll`, 14.12.2026)** fant at kvotetabellen viser taket slik året startet, mens Kvote-appen viser det med en økning (`openMaxAdd`): kolonnen heter nå «Taket ved årets start», og siden sier det. Siden sa ikke at kvotene gjelder nord for 62° N: nå gjør den. Søkeordet «blødekar» var feilstavet (spillet sier «bløggekar»), «Hva er minstemålet for torsk?» og «My fish went bad» fant ikke riktig side først (rettet, og lagt i søkeprøven), breiflabbens minstemål gjelder i forskriften garnfisket (siden sier at spillet bruker det for all), og skjermbildene og nettlesertestene var fra før kryssjekkens rettinger (tatt og kjørt på nytt). `hbtest.py` sjekker nå alle sidene på begge språk for merker som står igjen (sett rød med et ukjent merke i en kopi av is-siden).
- **Tall som står som tekst med vilje:** «62° N», «4» og «12 nautiske mil», «under 11 meter» og «1. januar» er regelverkets grenser og datoer, med kilden i `kilde`. Regelen om merker gjelder spillets egne tall (det som justeres i spilltesting); disse justeres ikke.
- **Ikke rettet, og hvorfor:** Kvote-appen sier at alderstillegget gjelder «fiskere på 30 år eller yngre», men spillet sjekker ingen alder. Det er regelen slik den står i virkeligheten, og spillet forenkler; siden sier hva spillet gjør. Kildetabellen i kapittel 6 i `docs/systemer/kvoter-og-regler.md` nevnte J-161-2026 for kvotene; raden er rettet til J-209-2026, som koden er lest mot (paragrafene i de andre radene er ikke lest på nytt).

## Bygd i OV3 (steg 242, 14.12.2026)

Det hele står i «Innholdet, del 1 (OV3)» i `docs/systemer/opning-og-veiledning.md`. Kort:

- **20 sider** for spørsmålene 1–30 som ikke hadde side: åtte om kvote, hjemmel og båtbytte, sju om redskap, fem om båtene, med de tre veivalgene `kvota-er-full`, `neste-baat` og `juksa-garn-eller-line`. To nye menyer har side: Agn (`agn-og-egning`) og Oppgraderinger (`oppgraderinger`). Søkeprøven har alle 30 med riktig side først.
- **Kartleggingen før teksten:** tre lesere gikk gjennom koden for kvote og båtbytte, redskapet og båtene, og regelverket ble lest mot kildene koden oppgir (kveitas fredningstid også mot Lovdata: høstingsforskriften § 39, 20. desember til og med 20. april nord for 62° N).
- **Kryssjekken (fersk agent, alle 20 sidene, rundt 350 setninger og overskrifter på begge språk):** alle merkene ga riktig tall. Rettet: «licence» på engelsk (spillet sier «quota right»/«right»; også på `torskekvoten`), knappene «Kjøp til flåten»/«Bestill til flåten» og «Kjøp og bytt inn …», «Fit a new set», «Mannskapet vedlikeholder selv i havn», autolinerens og kystbåtens navn (nå merker), «Kvota er full»-kortet bare i åpen og lukket gruppe, blad B bare med deg om bord (kilden er spillets forenkling av deltakerloven § 6, ikke J-30), Marked som egen fane først fra blad B, «taksten» ved salg til registeret, egenkapitalen regner bare det som er igjen av innbyttet etter lånene, en båt under 11 m blir rederiets båt i åpen gruppe når hjemmelen selges og rederiet ikke har noen annen, påhengsmotoren på 90 hk og antigro-belegget er utstyr som følger med og teller i verdien, teinene kjøpes tilbake mens båten ligger i havn, setting som avbrytes legger resten om bord (bare et avbrutt trekk lar resten stå), havfiskefartøyene jukser ikke, juksa er også en rigg, mannskapet egner bare på sjøen, breiflabbgarna gir toppkvalitet, banklina tar også blåkveite, lange og brosme fra 28 m har egne grenser, bare makrellen av det som inndras gir ikke vederlag (krabba i lista er kongekrabbe, som ikke inndras), og kilden J-30-2026 § 35 for bifangsten. Tall som var skrevet for hånd, er nøkler: `kvote.vilje.pst` (halvparten) og `kvote.ledig.aar` (to spillår); «to går dobbelt så fort» og «minst to om bord» er skrevet om uten tall. Strøket: «pilken tar nesten bare kveite» og «et rødt felt gir nesten ingenting» (pilken tar også en del annen fisk; siden sier det i ord), «Båtene står i den rekkefølgen de fleste møter dem», «en lengre båt gir større rom» (hurtigsjarken har mindre rom enn havsjarken), og § 44 som kilde for kveite (koden og Lovdata har § 39).
- **Ikke rettet, og hvorfor:** kryssjekken mente at garnas slitasjevarsel bare kommer fra mannskapet; det gjør det ikke (loggen sier «Garna er slitt (N %)» etter trekket, `core/10-gear.js` ved `wearNets`), så setningen står.
- **Den uavhengige kontrollen (`/kontroll`, 14.12.2026)** sjekket de fem punktene og 11 påstander mot koden (alle stemte) og fant: tabellhodet «Boat with a licence» i `core/18-fakta.js` (kryssjekken så bare sidefilene; nå «Boat with a quota right»), at spørsmål 29 («Hvor mye sjø tåler båten?») ikke sto i søkeprøven og nå fant `selge-eller-bytte-inn` først (lagt inn, sett rød, rettet med søkeordene «tåler» og «mye sjø» på `vaeret-og-bolgene`), at patchnotatet manglet (`patch/handbok-kvote-redskap-141226.json`), og at grensene `inndratt` nevner, manglet kilde (nå FOR-2025-12-19-2805, J-241-2025, J-191-2026 § 23, J-237-2025 og J-128-2026, slik koden oppgir dem). Også: `kveitepilk` sier at fredningen i spillet gjelder langs hele kysten (`kveiteClosed` har ingen posisjon; forskriften freder nord for 62° N i perioden og forbyr kveitefiske sør for 62° N hele året), og `neste-baat` lenker til tabellen i stedet for «se tabellen» og har ikke lenger lengdegruppene midt i setningen. Bildene i `tmp/ov3/` er klippet til telefonens høyde; tre sider (tabellen, et veivalg, et spørsmål) er i tillegg tatt rullet gjennom i begge formater og på begge språk.
- **Stikkprøvene langs kysten (14.12.2026, i spillet, `rulesAt` for 21 m med torsk og hyse på ti steder):** sperra innenfor grunnlinja (J-209-2026 § 32) slo inn i Lofoten (Henningsvær), Lyngen, Malangen, Porsangerfjorden og Varangerfjorden, men ikke i Hardangerfjorden (sør for 62° N), ved Ålesund, i Trondheimsfjorden, utenfor Frøya eller på Helgeland; fjordlinjene fantes der fra Lofoten og nordover. Prøven var tatt 1. mars, og koden (`rulesAt`, `core/03e-rules.js`, J-209-2026 § 32) gir unntak etter fiskeområdet og årstida: i områdene 00, 06 og 07 hyse og sei innenfor grunnlinja, og torsk utenfor fjordlinjene 1.1–1.5 (00) og 1.1–10.4 (06 og 07); i 03, 04 og 05 ingen unntak for 21–27,99 m (prøvd: Troms og Vesterålen er 04 og 05, Porsanger og Varanger 03, Henningsvær og indre Vestfjorden 00, Helgeland 06, Trondheimsfjorden 07). `kystbaaten` sa «de fleste steder nord for 62° N»; nå sier den regelen med unntakene i ord, at sperra gjelder hele året i Troms og Finnmark, og Henningsværboksen (stengt for fartøy over 11 m 1.1–30.6) er tatt med. `autoline` sier «mange steder» om 28 m-grensa.
- **Funnet utenfor steget og rettet:** verftets båtkort sa «Døgndrift (2+2-vakt): ja» for plastsjarken og den brukte hurtigsjarken, som driftsplanen avviser (plass og køye til fire); kortet spør nå driftsplanens egen sjekk (`plan2WatchWhy`). Søketreff i Fiskeguiden var merket «Fiskeguiden › Arter», en fane som ikke finnes; nå «Måned», der trykket åpner. Kommentaren og tabellen i `baater.md` om breisjarkens juksamaskiner sa to; Jonas bestemte én (steg 125d, 15.11.2026), som koden har.

## Bygd i OV4 (steg 243, 14.12.2026)

Det hele står i «Nettsidene (OV4)» i `docs/systemer/opning-og-veiledning.md`. Kort:

- **Den engelske adressen er thecoldbluegame.com/handbook/… fra første dag.** Økta fant at domenet var oppe (steg 233 sluppet, samme bygg som detstorebla.no), og spurte Jonas: «thecoldbluegame.com (Anbefalt)». Det var vilkåret i hans egen avgjørelse over («når det domenet er oppe»), så ingen flytting og ingen videresending trengs. Bryteren er `HB_WEB` i `core/00b-game-site.js`.
- **31 sider på hvert språk og en forside per språk**, `sitemap.xml` og `robots.txt`, bygd av `tools/handbok/nett.mjs` fra de samme filene. Den tyngste siden er 25 KB.
- **Tall som følger året** (kvotene, hjemlene) står med spillåret den felles klokka står i når siden bygges (punkt 2 i «Avgjort av økta»), funnet av bygget selv: et tall som er ulikt et år eller to fram.
- **Serveren og tjenestearbeideren er ikke endret** (ingen stopp i nattens slipp). `try_files` og mappenes `index.html` er prøvd med en tjener som gjør det samme som Caddy, ikke med Caddy selv (å kjøre et nedlastet Caddy-program ble avvist i økta). Tjenestearbeideren henter sidene fra nettet først; uten nett får en installert utgave spillsiden (punkt 3).
- **Nettsidene er en del av versjonen** (funnet av den uavhengige kontrollen): produksjonen lager en ny utgave bare for en ny versjon, så uten det ville en endring bare i nettsidene, eller et nytt spillår, aldri nådd detstorebla.no.
- **Rettet underveis:** emnet «Quotas and licences» i appen og på nettet heter nå «Quotas and quota rights» (OV3s kryssjekk byttet ut «licence» i sidene, men ikke i `EMNE`).
- **Steg 248 (NAVN1)** sa at navnet måtte være gjort før de engelske sidene flyttes til .com. Sidene bruker alt spillets navn på språket (`gameName`, The Cold Blue på engelsk), og Jonas valgte .com med det. Det som står igjen i 248, er resten av spillet (de juridiske sidene, PWA-en), ikke Håndboka.

## Bygd i OV5 (steg 244, resten, 14.12.2026)

Det hele står i «Hvorfor? (OV5)» i `docs/systemer/opning-og-veiledning.md`. Kort:

- **«Hvorfor?» på de seks stedene,** med én hjelper og én tabell (`HVORFOR` i `ui/07e-hjelpknapp.js`): Autonavs nei og mottakets nei i meldingen (toast), driftsplanens feilliste og stopp i skuffen, «Torskekvoten er full» og «Inndratt i år» i Kvote, varselet ved levering og sluttseddelen, og Vær-varselet når det er gult eller rødt. Fra kartet, en melding eller skuffen lukker ‹ telefonen igjen; fra en app går ‹ tilbake til appen.
- **«Les mer» i Ordboka** for 19 av 31 ord, siden i radens femte felt. Nytt ord: rund vekt. Bygget stopper et sted eller et ord som peker på en side som ikke finnes (`henvisninger` i `tools/handbok/sider.mjs`).
- **Tre nye sider:** `autonav-nei`, `driftsplanen-stopper` og `lott`. Kryssjekket av en fersk agent (60 påstander): 42 stemte, 18 er rettet eller strøket. Strøket fordi koden ikke gjør det: at planen viser veien til kvoten (kvoten stopper ikke planen), at turer over flere døgn krever køyer (planen velger aldri den rytmen), og at rorbuer og naustet sier fra om lengden (en for lang båt får dem ikke tilbudt). Lagt til fordi koden gjør det: drivisen, bestmannshyren, juksautstyr og tapt redskap som felleskostnad, juksamaskinene i lottens prosent.
- **Den uavhengige kontrollen** fant at «Hvorfor?» ved mottakets nei åpnet en side som ikke svarte (`levere-fisken` fikk avsnittet «Når mottaket ikke tar imot båten»), at «Les mer» på et ord inne i Håndboka tok spilleren ut av den på ‹ (rettet), at en rute tegnet for hånd fikk de samme avslagene uten «Hvorfor?» (rettet), og at bildene var tatt før siste CSS-retting (tatt på nytt). Ordet i trakten er det norske mønsterets stamme (`ord:sløy`, `ord:juks`, `ord:sluttsedd`); OV7 slår stammen opp i `ORDBOK` (`ordNavn`) for å vise ordet.
- **Kilden for lotten** står uten organisasjonsnavn («Fiskerioverenskomsten og oppgjørsavtalene for kystflåten»), etter regelen om ekte navn i `CLAUDE.md`; kryssjekken var i tvil om navnet kunne stå.
- **Rettet underveis:** driftsplanens knapp for en manglende haler gikk til verftet, men halerne selges i utstyrsbutikken (`docs/handelssteder.md`, og planens egen tekst sa det); den går nå til butikken (`06g-plan2.js`). Grenen `quota` for planens feil (`go`/`fix` `quota` i `06g-plan2.js` og `05d-plan2.js`) nås ikke, siden ingen regel gir den; den er latt stå.

## Bygd i OV6 (steg 245, 15.12.2026)

Det hele står i «Innholdet, del 2 (OV6)» i `docs/systemer/opning-og-veiledning.md`. Kort:

- **33 nye sider**, så Håndboka har 67: driftsplanen og spørsmålene 31–37, fisken og 38–41, mannskapet og 42–45 (44 er `lott` fra OV5), havnene med tabellen fra spillets lister, sluttseddelen og trekkene, banken og skatten, mann over bord og Redning, og de 20 oppføringene i kapittel 8 som egne sider eller tatt inn i en side. Kapittel 8 er ute av `HB`, og «Mer» på varekortene åpner sidene.
- **Kartleggingen før teksten:** fire lesere gikk gjennom driftsplanen, fisken og ekkoloddet, mannskapet, og havnene, pengene og sikkerheten i koden. Det som ble funnet og ikke står i planen: planen velger bare dagdrift og døgndrift, og rytmen velges når planen lages, ikke ved pause og start; ståtida på planen er fast (`DRP2.soakDef`: line 8, garn 24, teiner 48 timer), ikke redskapets beste time; vinden holder aldri en kystbåt inne, bare sjøen (95 % av den røde bølgegrensen, høyst 2,5 m); planen stopper aldri for været; redskap i sjøen blir stående når ringen flyttes, og planen sier det selv («Redskapet i sjøen står der det står»); det er ingen proviant å kjøpe for kystbåtene, og verftets «Messe og bysse» gjør ikke maten bedre; energien går like fort ned når du seiler som når du fisker.
- **Kryssjekken** (to ferske agenter, rundt 410 påstander på begge språk): 30 rettet, ingen strøket helt. Det største: skattekontoen settes av av seg selv (ikke «velger du det»), båtlånet søkes i Båthandel og krever tre leveringer, fiskerfradraget regnes av overskuddet; ett blåsesett per lenke, ikke ett i hver ende; tung dregg hjelper i grov sjø, ikke i strøm; svarer du på motorstopp, blir slepet et betalt oppdrag; teinene tar også sjøkreps og hummer, og leppefiskteinene settes for hånd; en båt under innbytte eller en hjemmel i kvotesamarbeid kan ikke flyttes; livbøya kastes bare når en annen står på dekk; trinnene på halerne blir igjen på den gamle båten, og juksamaskiner uten plass betales tilbake; dagen på planen kan bli lenger enn 14 timer når ståtida og veien hjem krever det; planen hviler i den nærmeste havna der folkene får hvilt, ikke helst hjemme; blåkveita finnes ikke i det hele tatt sør for 62° N i spillet; brovaktsalarmen vekker deg bare når båten har en; mannskapets køye styres av jobben **Auto**, det er ingen køyeinnstilling. Navn som var feil: «the broker» heter Kystmegleren også på engelsk.
- **Funnet og rettet utenfor sidene:** `kveitepilk` fra OV3 fortalte spilleren om nedfiskede felt (regelen fra 14.12.2026; sperra står nå i `handbok.test.mjs`), AIS-senderens tekst, halerkortenes «for hånd: 2× tid», tipset «Kulda» og sluttseddelens engelske «(Bygd › Bank)». Lasteren sorterte sidene etter filnavn, ikke id.
- **Den uavhengige kontrollen** fant fire tall skrevet som ord (nå merker, med `DRP2.watchN` og `BANK.notes` som navngitte konstanter i kjernen), «fangstfelt» uten side (nå på sluttseddel-siden), propellkortets side utenfor byggets sjekk, og at Redning-medlemskapet er en engangsbetaling i koden mens knappen sier «per år». Jonas 15.12.2026: «Ta betalt hvert år» (PR #705, venter på ham).
- **Stikkprøvene:** havnetabellen er sjekket mot spillets egne lister for hele kysten i Node, med et mottak, butikkene og verftene ved Egersund, Bud og Båtsfjord. Det som sidene sier om hvor fisken er (blåkveita, skreien), er lest i funksjonene som regner det for hele kysten (`eggaArea`, `skreiFront`); spillet med kartet langs hele kysten er ikke prøvd (bygget i økta har bare Senja).

## Bygd i OV7 (steg 246, 15.12.2026)

Det hele står i «Målingen i admin (OV7)» i `docs/systemer/opning-og-veiledning.md`. Kort: fire kort i trakt-fanen (mest leste sider med «Fant svaret», søk uten treff, lenkene som brukes, de grå «?») fra den nye funksjonen `admin_oppslag` (`supabase/migrations/20261215120000_oppslag.sql`). Levert som PR #709 med `venter-pa-jonas`; når den flettes, kjører workflowen «migreringer» funksjonen på testprosjektet av seg selv. Sidetitlene og Ordbokas ord settes inn av bygget, fordi admin-siden ikke får hente `handbok.json`.

## Bygd i OV8 (steg 249, 15.12.2026)

Det hele står i «Flatene uten overskrift (OV8)» under ««?» i hver meny» i `docs/systemer/ui-og-telefon.md`. Kort:

- **Fem flater, ikke fire:** «rommene i 3D» er Fars naust og puben (rorbua og butikkene har ingen rom i 3D). `FLATER` i `ui/07e-hjelpknapp.js`: `stripa`, `kartplotter`, `dekksdagbok`, `naust`, `pub`. Bygget kjenner dem (`menyer`), og hver har sin side: **fem nye sider**, så Håndboka har 72.
- **«?» står ved flatens egen lukkeknapp:** i kortet stripa åpner (ved ✕) og øverst i hele boksen på nettbrettet, foran Innstillinger i kartplotteren (Innstillinger står som ⚙ opp til 980 px, ellers klemte «?» ekkoloddets skala), foran ✕ i dekksdagboka, foran «Gå ut» i rommene. **Stripa selv** på telefonen (183 px bred, og hele stripa er alt én knapp) har ingen; bildene i `docs/okter/2026-12-15-249/` viser hvorfor.
- **Kryssjekken** (en fersk agent, 164 påstander): 9 rettet på sidene. Den fant også tre ting i spillet, rettet i økta: ‹ i telefonen gikk til hjemskjermen i stedet for å lukke telefonen når en side var åpnet utenfra (fra OV5: merket `data-up` var ødelagt i `ui/07c-handbook.js`, så det gjaldt også «Hvorfor?» fra kartet og meldingene); ▶ ved kartet startet en rute over land eller uten nok diesel, der «Kast loss» er grå (`routePlay`, ny `tests/spillsperre.py`); og forklaringen på ETA i topplinja sa «neste veipunkt», men ETA er ruteslutt med fisketiden (`ui/05k-ordbok.js`). To tips i den gamle håndboka var utdaterte (dekksdagbokas faner, statusboksens «–» og «+»).
- **Den uavhengige kontrollen** fant to feil i knappen, rettet: kortet lukket seg ved første berøring i telefonen som «?» åpnet over det, og boksens første trykk (som henter sidene) forsvant når boksen tegnet seg på nytt mens de kom. Boksens «?» henter ikke lenger Håndboka (230 KB) ved oppstart; det gjorde den først, fordi boksen tegnes fra start på nettbrett. Testen trykker nå med ekte berøring og lar sidene komme sakte.
- **På telefonen** blir ekkoloddfeltet i plotteren smalere og pubens stedsnavn kuttes tidligere; ingenting dekkes. **Pubhjulet:** siden om puben fant at hjulet gir luksushaill; Jonas valgte 15.12.2026 å beholde det og gi regelen i `CLAUDE.md` et unntak (egen PR).
- **Sporet er ferdig med OV8.** Menyene som fortsatt har grå «?» (de uten side), viser OV7 i admin; sider for dem skrives når trakten viser at spillerne trykker der.

## Samordnet med Magnus (14.12.2026)

Magnus hadde samme dag skrevet planen «Hjelp der du står» (PR #630, sak #629, grenen `kontekst-hjelp-629`): en «?» på hver flate som åpner en artikkel i Håndboka, med Markdown-artikler i `src/hjelp/` og stegene 240–243. Ingen kode var bygd. De to planene ville lagt hver sin del «Oppslag» i Håndboka, med hvert sitt format og de samme stegnumrene.

**Avtalt på Discord 14.12.2026.** Magnus: «Okei æi stoppe mitt arbeid på wiki innhold, men tar med dette med at man kan finne riktig artikkel i håndboka fra hver overflate i spillet. Grei plan?» og «Så må vi bare sørge for at hver meny osv har en entry i håndboka». Jonas ga tommel opp.

- **Innholdet, formatet, appen og nettsidene** følger denne planen (`src/handbok/`, `core/18-fakta.js`). `src/hjelp/` og Markdown-formatet bygges ikke.
- **Magnus tar veien inn fra hver flate:** «?» i telefonens tittellinje (`shell` i `ui/phone/06-render.js`) og skuffens overskrift (`#drawerTitle`), bare der flaten har en side, og trykkene i trakten. Det er OV5 her (steg 244), og han eier det.
- **Hver flate skal ha en side.** Sideformatet får et felt for hvilke flater siden hører til (bygges i OV2, så Magnus har noe å peke på), og en sjekk teller flatene uten side. De første sidene for flatene er de Magnus pekte ut for de første ti minuttene (levering, is, fiske, last, Vær, Fiskeguiden, Kvote, Regler), som skrives i OV3.
- **PR #630 er lukket uten å flettes** (14.12.2026; Jonas: «Magnus lar meg overta styringen av PR 630, dermed kan vi gjøre hva vi vil med den»). Stegene 240–243 der hadde samme numre som stegene her. Sak #629 står åpen og følger arbeidet. Det som var nytt i planen hans, er tatt inn her:
  - **To felles overskrifter dekker nesten alt:** telefonens tittellinje (`.ph-top` i `shell`, `ui/phone/06-render.js`) for de 27 appene, og skuffens (`#drawerTitle` i `src/index.html`, sidene i `PHONE.DRAWER`, `ui/phone/11-rederi.js`) for rundt 21 sider. «?» står på alle flatene, grå der siden mangler, og de grå trykkene telles for seg (Magnus 14.12.2026, steg 244; se «Bygd i steg 244» under).
  - **Trykket telles** som `cloudEv('hjelp', {s: flate, a: side})`, og vises i admin sammen med resten (steg 246).
  - **«Mer om …» på varekortene** (`ICMORE` i `ui/05a-itemcard.js`) peker i dag på et tips; den kan peke på en side når siden finnes.
  - **Ordboka i Regler** (`rmTerm`) og Fiskeguiden lenkes til, ikke kopieres.
  - **Trykkflata** prøves også i 390×844 (en telefon), ikke bare de to nettbrettformatene.
  - **Flatene uten overskrift** (stripa, kartplotteren, dekksdagboka, rommene i 3D) har trange tommelsoner og tas til slutt, med egne bilder: steg 249 (OV8).

**Bygd i steg 244 (14.12.2026, Magnus' økt, grenen `hjelpknapp-244`), og det som ble annerledes enn over:**

- **Feltet `flater` kom med steg 244, ikke OV2**, fordi knappen trengte noe å peke på: valgfritt, en liste med menyer (`APPS` og `DRAWER`), én side per meny, sjekket i bygget (`tools/handbok/sider.mjs`). OV2 kan bygge videre på det.
- **«?» står på alle menyene, grå der siden mangler** (Magnus 14.12.2026), ikke «bare der flaten har en side». Grå trykk telles for seg (`hjelp_mangler {s}`), så OV7 kan vise hvilke menyer spillerne vil ha forklart før sidene finnes.
- **To av de tre sidene peker på en meny:** `line-staatid` på «Redskap» (fanen i Om bord) og `baatene-side-om-side` på «Båthandel» (`fartoy`). `spilltid` hører ikke til én meny.
- Alt om knappen: ««?» i hver meny» i `docs/systemer/ui-og-telefon.md`.

**Tall som skifter med året (tips fra Magnus' økt, bekreftet i koden 14.12.2026).** Kvotetallene skal leses fra `yearQuota(år)` (`core/03d-quota.js`), ikke som faste 2026-verdier: fra 2027 viser Kvote-appen andre tall, og testutgaven er alt i 2027. `core/18-fakta.js` har ingen kvotetall i OV1, og de tre sidene nevner ingen, så ingenting er feil nå. Regelen gjelder fra OV3:

- En nøkkel for et tall som følger året eller klokka (kvoter, satser, sesonger, `havPrice`), leser for spillets år nå (`yearQuota(yearH(S.t / 60))`), aldri en fast verdi, og enhetstesten sjekker den i to ulike år.
- **Nettsidene har ingen spillklokke.** En side bygd i Node vet ikke hvilket år spilleren er i, og produksjonen og testutgaven kan stå i hvert sitt år. OV4 må derfor velge: regne året fra den felles klokka når siden bygges (og bygge på nytt ved årsskiftet), vise tallet per år i en tabell, eller la slike tall bare stå i spillet med «se Kvote-appen» på nettsiden. Ikke avgjort.

## Avgjort av økta 14.12.2026 (Jonas: «Ta de avgjørselsene du mener blir mest riktig for prosjektet, du har lov»)

Alle fire kan gjøres om; hvert punkt sier hvordan.

1. **De første ti minuttene går foran Discord-innholdet.** Etter appen (OV2, steg 241) skrives de åtte sidene for flatene en ny spiller møter (steg 247, OV2b), og Magnus bygger «?» inn til dem (steg 244) i samme tidsrom. Så kommer kvote, redskap og båter (steg 242). Grunnen: prioriteringen i «Live-drift» setter friksjon de første ti minuttene (nivå 3) foran det som holder erfarne spillere fornøyde (nivå 5), og frafallet før tredje levering er målt (#495). **Snus ved** å bytte «venter på» mellom 242 og 247 i køen.
2. **Tall som skifter med året, på nettsidene:** siden bygges med året den felles klokka står i når bygget lages, og tallet står med årstallet ved siden av («Kvote 2027»). Slippet går om natta, så siden er aldri mer enn et døgn bak et årsskifte i spillet. Testutgaven er skjult for Google, så at den står i et annet år, synes ikke utenfor. I spillet leses tallet alltid for spillets år nå. **Snus ved** å la slike tall bare stå i spillet (OV4 velger da «se Kvote-appen» på nettsiden).
3. **Sidene uten nett** tas ikke nå. Blir det meldt av spillere, eller viser OV4 at en installert utgave ikke får opp `/handbok/…`, lages en PR til Jonas for tjenestearbeideren (`hoy`).
4. **Navnet The Cold Blue** er et eget steg i køen (248), med plan først. Det hører ikke til Håndboka, men må være gjort før de engelske sidene flyttes.

**Sjekket samme dag, ikke en feil:** en spiller skrev på Discord 11.12 at mannskap som sendes hjem før lossing, ikke får lott. Koden gir lott til den som var om bord da fisken ble tatt (`c.trip`, satt i `core/05-vessels.js`, lest av `lottParty` og gjort opp i `crewSettle`, `core/04-crew.js`), også når han er sendt i land før leveringen. Lest i koden, ikke spilt av. Siden om lotten (steg 245) bør si det rett ut.

## Spørsmålene fra Discord (prøven på søket)

Skrevet om til søkeord og spørsmål, uten navn. Hvert skal gi riktig side blant de tre øverste treffene.

**Kvote, hjemmel og båtbytte**
1. Hva gjør jeg når torskekvota er fisket opp?
2. Vente eller kjøpe ny båt når kvota er full?
3. Kan jeg la være å fiske torsk, eller kaste den når kvota er nådd?
4. Hva er forskjellen på en båt med og uten hjemmel?
5. Mister jeg kvota når jeg bytter inn båten?
6. Kan jeg kjøpe en båt til med kvote, eller bare bytte inn?
7. Kvota på den brukte båten er halvt brukt, finnes det en med full kvote?
8. Bør jeg selge eller bytte inn båten uten hjemmel?
9. Selger jeg kvota, blir neste båt dyrere, eller trenger jeg mer egenkapital?
10. Hvorfor ble fangsten inndratt ved levering?

**Redskap**
11. Hvor lenge skal en line stå ute?
12. Hvor lenge skal krabbeteiner stå?
13. Tjener man mer på line enn garn?
14. Juksa, garn eller line: hva lønner seg?
15. Kan jeg sette line og fiske med juksa imens?
16. Hvorfor får jeg ikke satt lina (agn, egning)?
17. Hvorfor viser garnet fisk, men ingenting kommer i båten?
18. Hvorfor får jeg nesten ingenting på kveitepilk i rødt område?
19. Blir juksa slitt og fisker dårligere?
20. Betyr kg/t ekte timer eller spilltimer?
21. Hvor mange garn og stamper kan båten ha?

**Båtene**
22. Plastsnekke eller vente til plastsjark?
23. Havsjark eller hurtigsjark?
24. Hva er neste båt etter havsjarken?
25. Hvor mange juksamaskiner har hver båt?
26. Må jeg kjøpe nye halere når jeg bytter båt?
27. Teller oppgraderingene i innbytteprisen?
28. Må autolineren mye lenger ut for å få fangst?
29. Hvor mye sjø tåler båten?
30. Hvor kan den eldre kystbåten fiske?

**Driftsplanen**
31. Kan jeg fiske med line eller garn på driftsplan mens jeg er borte?
32. Hvor mange mann trengs for døgndrift, og hvordan startes den?
33. Kan jeg flytte settet i driftsplanen?
34. Hvor lenge lar mannskapet garna stå?
35. Planen er klar, men båten går ikke (for mye sjø)
36. Hvorfor lager driftsplanen en lang rute?
37. Hvor lenge bør en driftsplan gå?

**Hvor er fisken**
38. Hvor er det blåkveite, og hvor langt nord må jeg?
39. Hvor er det torsk på Møre?
40. Hvordan finner jeg gode fiskeplasser?
41. Hvordan leser jeg ekkoloddet?

**Mannskap og hvile**
42. Hvordan får mannskapet bedre mat?
43. Hvordan flytter jeg mannskap mellom båter?
44. Hva koster mannskapet (lott)?
45. Hvor mye energi bruker jeg per time under seiling?
