# OV4: Nettsidene (steg 243)

Planen: `docs/planer/handbok-oppslagsverk.md` (målet godkjent av Jonas 14.12.2026, punkt 5: «Åpen og søkbar: hver side er også en vanlig nettside, norsk og engelsk, bygd fra samme innhold, lesbar uten innlogging og synlig for Google»). OV1, OV2, OV2b og OV3 er bygd: les «Bygd i OV1» til «Bygd i OV3» i planen, og «Appen bygd om (OV2)», «Sidene for de første ti minuttene (OV2b)» og «Innholdet, del 1 (OV3)» i `docs/systemer/opning-og-veiledning.md`. Det finnes 31 sider i `src/handbok/`.

## Ferdig når

1. `node build.mjs` skriver én HTML-side per side i `src/handbok/` på hvert språk: `dist/handbok/<id>.html` (norsk) og `dist/en/handbook/<id>.html` (engelsk), pluss en forside per språk med «Vanlige spørsmål» og emnene. Tallene er fylt inn (ingen `[[` og ingen «?» for et ukjent merke på noen side; en ny lett test er rød når et merke står igjen, sett rød med et ukjent merke i en kopi).
2. Hver side har kanonisk adresse til seg selv, `hreflang` for norsk og engelsk begge veier og `x-default` til den engelske; `dist/sitemap.xml` og `dist/robots.txt` har alle sidene; testkanalen (`CHANNEL` satt) har `noindex` på hver side og ingen `sitemap.xml` i `robots.txt`. Testen sjekker parene, adressene og `noindex` på testkanalen.
3. Sidene kan leses uten skript (lenkene mellom sidene, «Se også», tabellene og kildene er vanlig HTML), og hver side er under 50 KB (målt i testen). Tall som følger året (kvotene, hjemlene), står med årstallet ved siden av («Kvote 2027»), regnet fra den felles klokka når siden bygges (avgjort 14.12.2026, punkt 2 i planens «Avgjort av økta»).
4. «Åpne i spillet» på hver nettside åpner spillet med Håndboka på den siden, og «Del lenke» i appen gir nettsidens adresse på spillerens språk. Den engelske adressen styres av én bryter (i dag `detstorebla.no/en/handbook/…`, senere `thecoldbluegame.com/handbook/…`).
5. Skjermbilder av en side av hver type (`fakta`, `sideomside`, `veivalg`, `sporsmaal`) og forsida, norsk og engelsk, i 390×844, 800×1280 og 1280×800, sett på og med i meldingen.

## Les

- `docs/planer/handbok-oppslagsverk.md`: «Målet», «Avgjort i samme økt» (adressene, hreflang), «Fasene» (raden OV4), «Antatt eller usikkert» (tjenestearbeideren og serveren), «Tall som skifter med året» og «Avgjort av økta 14.12.2026» (punkt 2 og 3). Fila er lang: bruk `grep -n '^#'` og les kapitlene med `offset` og `limit`.
- `tools/handbok/sider.mjs` (`les`, `lesAlle`, `pakke`, `menyer`) og `build.mjs` (der `handbok.json` skrives, og der `src/legal/*.html` settes sammen med stil og logo; `noindex` når `CHANNEL` er satt).
- `src/js/core/18-fakta.js`: `hbTekst`, `hbTabell`, `hbVis`. Kvotenøklene (`kvote.*`), hjemlene (`hjemmel.*`) og bankens og verftets andeler (`handel.*`) er `undefined` uten en spillklokke (`S` med `t`), og egenkapitalen trenger også `S.fleet`. Nettbygget må gi kjernen en tilstand med tiden fra den felles klokka (`worldT`, `core/01-world.js`) og en fersk flåte (`newState` og `ensureFleet`, som i `tests/unit/handbok.test.mjs`), ellers står det «?» på sidene.
- `src/js/ui/07d-oppslag.js`: `html` (hvordan sidetypene vises i appen; nettsidene skal vise det samme uten skript).
- `tools/server/Caddyfile` (`try_files {path} {path}.html`) og `src/pwa/sw.js`.

## Avgjort

- Jonas 14.12.2026: norsk på `detstorebla.no/handbok/…`, engelsk på `detstorebla.no/en/handbook/…` nå, og flyttet til `thecoldbluegame.com/handbook/…` med varig videresending (301) når det domenet er oppe. Koblingene mellom språkene (hreflang og kanonisk adresse) lages av byggeskriptet fra dag én; hver side er kanonisk for seg selv, parene går begge veier, `x-default` er den engelske.
- Økta 14.12.2026 (Jonas: «Ta de avgjørselsene du mener blir mest riktig»), punkt 2: tall som skifter med året, bygges med året den felles klokka står i, med årstallet ved siden av. Snus ved å la slike tall bare stå i spillet («se Kvote-appen»).
- Punkt 3: sidene uten nett tas ikke nå. Viser OV4 at en installert utgave ikke får opp `/handbok/…`, lages en PR til Jonas for tjenestearbeideren (`src/pwa/sw.js` er `hoy`).
- Bare tall spilleren styrer etter; aldri formlene bak fangst, og aldri priser for ekte penger eller 💎 (Jonas 14.12.2026).
- Navnet The Cold Blue (steg 248) er et eget steg; sjekk i køen om det er gjort. `dist/index-en.html` («The Cold Blue's door») finnes alt i bygget.

## Oppgaven

1. **Nettbygget** (`tools/handbok/nett.mjs`, kalt fra `build.mjs`): kjør kjernen i Node som enhetstestene gjør, med tiden fra den felles klokka, og skriv sidene, forsidene, `sitemap.xml` og `robots.txt`. Ny `src/handbok/side.html` og `side.css` (stilen fra de juridiske sidene, logo, lys og mørk).
2. **Lenkene:** `[[side-id]]` blir en lenke til nettsiden på samme språk, `**fet**` blir `<b>`, tabellene blir `<table>` (første kolonne står stille i smale vinduer, som i appen).
3. **Bryteren** for den engelske adressen ett sted, lest av både bygget og «Del lenke».
4. **«Åpne i spillet»** (lenke som åpner spillet med Håndboka på siden: en parameter i adressen som `ui/11-boot.js` leser) og **«Del lenke»** i appen (`ui/07d-oppslag.js`; `navigator.share` der den finnes, ellers kopier).
5. **Serveren:** prøv at `try_files` gir `/handbok/<id>` og `/en/handbook/<id>` uten `.html`. Trengs en endring i serveroppsettet (hurtigbufring, `sitemap.xml`), stopper den nattens slipp til den er kjørt (`tools/release/oppsett.py`), og det sies til Jonas.

## Filene

Steget eier `build.mjs` (det som skriver nettsidene), ny `tools/handbok/nett.mjs`, ny `src/handbok/side.html` og `side.css`, «Del lenke» i `src/js/ui/07d-oppslag.js`, lenka inn i `src/js/ui/11-boot.js`, og en ny lett test (inn i `LITE` i `tests/run.py`, og den nye fila i `COVER`). Ikke sidene i `src/handbok/*.json` utover det nettsidene krever, og ikke `src/pwa/sw.js` (`hoy`: blir en PR til Jonas om den må endres). `build.mjs` er `middels` i `tools/ci/risiko.py`.

## Testene

- `node --check` på de endrede filene, `node build.mjs`.
- Den nye testen: hver side har maken sin på det andre språket, lenkene svarer, ingen side uten kanonisk adresse, `noindex` på testkanalen, ingen merker igjen, sidevekt under 50 KB. Sett rød først.
- `node tests/unit/run.mjs handbok hbsok hjelpknapp`; `python3 tests/run.py changed` (gir `hbtest` og `hjelpknapptest`; `pip install playwright==1.63.0` først i en ny maskin).
- Sjekk nye filer for usynlige tegn før bygget (skriveverktøyet kan gjøre `\uXXXX` om til selve tegnet).

## Skjermbildene og stikkprøvene

- Nettsidene i 390×844, 800×1280 og 1280×800, norsk og engelsk; «Del lenke» og «Åpne i spillet» i appen i begge formater. Bildene i `tmp/`.
- Ett `ask_gemini`-kall etter malen for mobil-UX (`/gemini`) på nettsidene.
- Jonas har ikke iPhone: si «ikke prøvd på iPhone».
- Å melde `sitemap.xml` inn i Google Search Console kan bare Jonas gjøre (`docs/spill-dette/243.md`).
- Spør Jonas med spørsmålsverktøyet før push til arbeidsgrenen, siden nattens slipp tar det videre til spillerne.

+ halen (`docs/planer/start/README.md`).
