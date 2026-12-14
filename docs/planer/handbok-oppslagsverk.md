# Håndboka som oppslagsverk (14.12.2026)

Status: **plan, valgene besvart 14.12.2026, venter på «kjør på» fra Jonas.** Ingenting er bygd.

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
| **HO1 Grunnmuren** | Sideformatet, faktamerkene, oppslaget av tall i spillet og i Node, datafila og lasteren, sjekken som er rød når et merke ikke finnes eller en side mangler ett av språkene. Tre prøvesider. | `src/handbok/`, ny `tools/handbok/`, `build.mjs`, ny `src/js/ui/07d-oppslag.js` (inn i malen), `tests/run.py` (`COVER`) | Ny enhetstest for merkene (sett rød først). Mål: spillsidens størrelse uendret, datafila hentes først når appen åpnes. |
| **HO2 Appen** | Ny Håndbok-app: forside med «Vanlige spørsmål» og emnene, sidevisning for de fire typene, søk med andre ord og rangering, treff også i Fiskeguiden, Lær mer og varekortene, «Tips underveis» for dryppene. Sender `cloudEv` for sidevisning, søk uten treff og «fant du svaret?». | `ui/07c-handbook.js`, `ui/07d-oppslag.js`, `styles.css`, telefonens `06-render.js` og `14-act.js`, patchnotat | `hbtest.py` utvidet; ny søkeprøve med Discord-spørsmålene (rød på dagens søk). Begge formater (800×1280, 1280×800). Ett `ask_gemini`-kall etter malen for mobil-UX. |
| **HO3 Innholdet, del 1** | Emne 1–3: kvote, hjemmel og båtbytte; redskap og ståtid; båtene side om side; veivalgene «Kvota er full», «Neste båt», «Juksa, garn eller line». Rundt 20 sider, begge språk. | `src/handbok/*.json` | Søkeprøven grønn for emne 1–3. Regelverket sjekket mot Fiskeridirektoratet, Lovdata og Råfisklaget, med kilden på siden. Tallene sjekket mot koden av merkene. |
| **HO4 Nettsidene** | `dist/handbok/<side>.html` og `dist/en/handbook/<side>.html` fra samme filer: forside per språk, kanonisk adresse, hreflang begge veier, `x-default`, `sitemap.xml`, `robots.txt`, «Åpne i spillet» (lenke som åpner appen på siden) og «Del lenke» i appen. Bryter for den engelske adressen (ett sted). | `build.mjs` eller `tools/handbok/nett.mjs`, ny `src/handbok/side.html` og `side.css`, `ui/07d-oppslag.js`, `ui/11-boot.js` (lenka inn) | Ny lett test: hver side har maken sin, lenkene svarer, ingen side uten kanonisk adresse; testkanalen har `noindex`. Sidevekt målt (mål: under 50 KB per side, ingen skript nødvendig for å lese). |
| **HO5 Lenkene i spillet** | «Hvorfor?» ved avslagene og trekkene (Autonav sier nei, driftsplanen avviser, kvota full, inndragning, levering avvist, bølgegrensa), og «?» ved begrepene (åpen gruppe, hjemmel, lott, sløyd og rund vekt). | UI-filene som viser meldingene (kartlegges i startmeldingen), `ui/07d-oppslag.js` | Én sjekk per lenke: riktig side åpnes. Begge formater. |
| **HO6 Innholdet, del 2** | Emne 4–6 og resten: driftsplanen, hvor er fisken (utbredelse per art), mannskap og hvile, havnene med hva de har, økonomien (lott, skatt, sluttseddel), sikkerhet og vær. De gamle leksikonoppføringene flyttes inn. | `src/handbok/*.json` | Søkeprøven grønn for hele lista. Stikkprøver langs kysten for havnetabellen (sør, midt, nord). |
| **HO7 Målingen i admin** | Visningen i trakt-fanen: mest leste sider, søk uten treff, andel «fant svaret», og hvilke «Hvorfor?»-lenker som brukes. | `src/admin/visning/trakt.js`, ny migrering (`admin_oppslag`, bare tillegg) | `src/admin/` og `supabase/` er `hoy` i `tools/ci/risiko.py`: fasen blir en ferdig testet PR som venter på Jonas. |

Rekkefølgen er valgt slik at Jonas kan svare med lenke så tidlig som mulig (etter HO4), med det største emnet på plass.

## Valgene (besvart av Jonas 14.12.2026)

- **V1 Rekkefølgen: A.** Innhold del 1, så nettsidene, så resten (rekkefølgen i tabellen over).
- **V2 Hvem leser tekstene:** Jonas valgte ingen av forslagene, men skrev: «Du kontroll-leser alt og krysssjekker.» Ingen side venter på Jonas. **Hver side kontrolleses og kryssjekkes av økta før den går ut** (se under).
- **V3 Engelsk: A.** Skrives i samme økt som den norske; sjekken i HO1 er rød når et språk mangler.

### Kontrollesingen (V2)

Gjelder hver side i HO3 og HO6, og hver side som skrives senere:

1. **Hver påstand har et opphav.** Et tall er et merke som slås opp i spillets data. En påstand om hvordan noe virker, peker på funksjonen i koden den er lest fra. En påstand om ekte regelverk har kilden (Fiskeridirektoratet, Lovdata, Råfisklaget) på siden.
2. **En fersk agent kryssjekker.** Den får sidene og koden, ikke øktas egen oppsummering, og leter etter påstander som ikke stemmer med koden, som mangler opphav, eller som sier noe annet på engelsk enn på norsk.
3. **Det som ikke lar seg bekrefte, går ikke ut.** Påstanden strykes eller skrives om til det koden faktisk gjør. Den blir aldri stående som «trolig».
4. **Meldingen til Jonas sier** hvor mange sider som ble sjekket, hva som ble rettet, og hva som ble strøket.

## Antatt eller usikkert

- **Tall som regnes i UI-filene** (Fiskeguidens `take`, varekortenes tall) kan ikke leses i Node slik kjernen kan. HO1 må enten flytte de rene funksjonene til kjernen (`middels` risiko) eller la nettsidene bruke bare kjernens tall. Avklares i HO1 med tre prøvesider.
- **Tjenestearbeideren** (`src/pwa/sw.js`, `hoy`) faller tilbake på spillsiden når en navigasjon feiler uten nett. Om den også fanger `/handbok/…` for en som har spillet installert, er ikke prøvd. Må den endres, blir det en PR til Jonas.
- **Serveren:** jeg har lest at `try_files` dekker undermapper, men ikke prøvd det. Trengs en egen regel for hurtigbufring eller `sitemap.xml`, er det et endret serveroppsett, som stopper nattens slipp til det er kjørt.
- **Om Google faktisk tar inn sidene,** ser vi først uker etter HO4. Å melde `sitemap.xml` inn i Google Search Console kan bare Jonas gjøre (utenfor repoet).
- **Antall sider** (rundt 50) er et anslag fra spørsmålene, ikke en opptelling av alt spillet har.
- **Emne 1 er vanskelig å skrive riktig:** hvordan hjemmel, gruppe, brukt kvote på en brukt båt og innbytte henger sammen, må leses ut av `docs/systemer/kvoter-og-regler.md` og koden før teksten skrives.
- **Ikke prøvd på iPhone** (Jonas har ikke iPhone): feillista fra spillerne der leses etter HO2 og HO4.

## Hva planen ikke gjør

- Endrer ikke spillets navn til The Cold Blue i den engelske utgaven, og retter ikke linja i `CLAUDE.md` om navnet. Det er en egen jobb.
- Viser ikke priser i butikken for ekte penger, 💎 eller noe fra databasen på de åpne sidene.
- Bygger ikke kalkulatorer, Discord-bot eller innsending av guider.
- Retter ikke feilene og ønskene som sto mellom spørsmålene (ingen folk på dekk under juksing, lang rute i driftsplanen, detaljer i rorhuset), og undersøker ikke påstanden om at mannskap som sendes hjem før lossing, ikke får lott.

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
