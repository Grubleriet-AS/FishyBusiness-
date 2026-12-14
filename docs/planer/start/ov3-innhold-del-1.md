# OV3: Innholdet, del 1, kvote, redskap og båtene (steg 242)

Planen: `docs/planer/handbok-oppslagsverk.md` (målet godkjent av Jonas 14.12.2026). OV1, OV2 og OV2b er bygd: les «Bygd i OV1», «Bygd i OV2» og «Bygd i OV2b» i planen, og «Appen bygd om (OV2)» og «Sidene for de første ti minuttene (OV2b)» i `docs/systemer/opning-og-veiledning.md` først. Elleve sider finnes: `line-staatid`, `baatene-side-om-side`, `spilltid`, `levere-fisken`, `is-og-kvalitet`, `lasterommet-fullt`, `fiskeutstyr`, `torskekvoten`, `vaeret-og-bolgene`, `fiskeguiden`, `reglene-og-minstemaal`. Nye sider lenker til dem med `[[side-id]]` i stedet for å si det samme på nytt.

## Ferdig når

1. Rundt 20 nye sider i `src/handbok/` for emne 1–3 (kvote, hjemmel og båtbytte; redskap; båtene), med de tre veivalgene `kvota-er-full`, `neste-baat` og `juksa-garn-eller-line` (type `veivalg`). Hver Discord-spørsmål 1–30 i planens «Spørsmålene fra Discord» som ikke alt har en side, har en side som svarer på det, og søkeprøven i `tests/unit/hbsok.test.mjs` har dem alle med riktig side **først** (sett rød før sidene kom). `node tests/unit/run.mjs handbok hbsok` grønn.
2. Hver påstand har et opphav (planens «Kontrollesingen»): et spilltall er et merke (`[[nøkkel]]`; en ny nøkkel i `core/18-fakta.js` har en sjekk i `tests/unit/handbok.test.mjs`, sett rød først), en påstand om hvordan noe virker er lest i koden (funksjonen er funnet), og ekte regelverk har kilden i `kilde`. Et tall som følger året eller klokka (kvoter, `havPrice`, satser) leser for spillets år nå og er sjekket i to ulike år.
3. En fersk agent har kryssjekket hver ny side mot koden, setning for setning på begge språk, og mot navnene spillet faktisk viser på knapper, faner og menyer (norsk og engelsk); det som ikke kunne bekreftes, er strøket. Meldingen til Jonas sier hvor mange sider som ble sjekket, hva som ble rettet og hva som ble strøket.
4. De nye sidene av typen `sporsmaal` og `veivalg` står i `VANLIGE` (`ui/07d-oppslag.js`) etter de fem som står der (levering, is, lasterom, kvote, spilltid), i den rekkefølgen en spiller møter spørsmålene (kvota full før båtbytte).
5. Sidene er sett i appen i begge formater (800×1280 og 1280×800), norsk og engelsk, med tallene fylt inn (`tests/hbtest.py` grønn: den sjekker alle sidene på begge språk for merker som står igjen).

## Les

- `docs/planer/handbok-oppslagsverk.md`: «Kontrollesingen (V2)», «Tall som skifter med året», «Avgjort av økta 14.12.2026», «Bygd i OV2b» (særlig kryssjekkens funn: de var nesten alle feil navn på knapper og faner, og påstander som bare gjelder noen ganger), og «Spørsmålene fra Discord» nederst (spørsmål 1–30).
- `src/handbok/LES.md`: sideformatet (`flater`, `**fet**`, `[[side-id]]` uten punktum, et tallmerke alltid med punktum; `veivalg` har hver vei som en overskrift med tekst under).
- `src/js/core/18-fakta.js`: nøklene som finnes står øverst i fila; nye legges der.
- Systemdokumentene: `docs/systemer/kvoter-og-regler.md` (5.5 kvotene, hjemmel, gruppe, brukt kvote på en brukt båt, innbytte; kapittel 6 kildene, raden for kvotene peker på J-209-2026), `baater.md` (båtene, innbytte, oppgraderinger, halerne), `redskap.md` og `fiskerimodellen.md` (line, garn, juksa, kveitepilk, slitasje, agn og egning), `havner-og-mottak.md` og `priser-og-salg.md` (inndragning).
- Koden for verftet (`ui/phone/10-fartoy.js`: `havPrice`, tilbudene med hjemmel, innbytte) og kvotemarkedet (Marked i Kvote-appen) før sidene om båtbytte skrives.

## Avgjort

- Jonas 14.12.2026: «Du kontroll-leser alt og krysssjekker.» Ingen side venter på Jonas.
- Jonas 14.12.2026 (V3 A): engelsk skrives i samme økt som norsk.
- Jonas 14.12.2026: bare tall spilleren styrer etter; aldri formlene bak fangst og fiskelykke, og aldri priser for ekte penger eller 💎.
- OV2b (14.12.2026): regelverkets egne grenser og datoer («62° N», «4 nautiske mil», «under 11 meter», «1. januar») kan stå som tekst når kilden står i `kilde`; spillets egne tall er alltid merker.
- OV2b: kvotenøklene (`kvote.*`) er `undefined` uten spillklokke (S). I spillet og i enhetstesten finnes klokka; nettsidene (OV4) gir dem året.

## Oppgaven

1. **Kartlegg** spørsmålene 1–30 mot sidene som finnes: 1 og 10 er delvis svart av `torskekvoten` og `levere-fisken`, 11, 12 og 20 av `line-staatid` og `spilltid`, 21–25 av `baatene-side-om-side`, 29 av `vaeret-og-bolgene`. Skriv sidene for resten. Les koden for hvert spørsmål før teksten skrives (for eksempel: hva som skjer med kvoten ved innbytte og salg, om oppgraderinger teller i innbytteprisen, om halerne følger med ved båtbytte, hvorfor garnet viser fisk som ikke kommer om bord, om juksa slites, hva den eldre kystbåten kan fiske).
2. **De tre veivalgene:** «Kvota er full» (vente, fiske andre arter, kjøpe hjemmel eller båt med kvote; lenk til `torskekvoten` og `fiskeguiden`), «Neste båt» (lenk til `baatene-side-om-side`), «Juksa, garn eller line» (lenk til `line-staatid` og `fiskeutstyr`). Ingen formler for fangst.
3. **Nøklene** som trengs, i `core/18-fakta.js` med en sjekk. En båts pris får en nøkkel bare når den er verftets eget tall (`havPrice` med tillatelsen, tilbudene med hjemmelens verdi; OV1 tok prisen ut av båttabellen fordi `VESSELS.price` var feil for havbåtene).
4. **Søkeprøven:** Discord-spørsmålene 1–30 i `hbsok.test.mjs` med riktig side først. Spørsmål som ikke finner sin side, rettes med ord i `ord`, aldri ved å gjøre spørsmålet om til sidens tittel.
5. **Kryssjekken:** én fersk agent får sidene og koden (ikke øktas oppsummering), med beskjed om å sammenligne knapper, faner og menyer med tekstene i `ui/01-i18n.js`, `ui/10c-dock.js` og appenes egne filer på begge språk.

## Filene

Steget eier nye filer i `src/handbok/`, nye nøkler og tabeller i `src/js/core/18-fakta.js`, `VANLIGE` i `src/js/ui/07d-oppslag.js`, `tests/unit/hbsok.test.mjs`, `tests/unit/handbok.test.mjs`, og `tests/hbtest.py` om sjekkene der må følge sidene. Ingen endring i appen eller i Magnus' «?» (`ui/07e-hjelpknapp.js`). En side som hører til en meny som ikke har side ennå (Marked, Verksted, Mannskap), kan få `flater`; sjekk at menyen ikke alt har en side (én side per meny).

## Testene

- `node --check` på `18-fakta.js` og `07d-oppslag.js`, `node build.mjs`.
- `node tests/unit/run.mjs handbok hbsok hjelpknapp` under arbeidet; hele `node tests/unit/run.mjs` før levering, siden `core/` er endret.
- `python3 tests/run.py changed` (gir `hbtest` og `hjelpknapptest`; med `pip install playwright==1.63.0` først i en ny maskin).
- Sjekk nye filer for usynlige tegn før bygget (skriveverktøyet kan gjøre `\uXXXX` om til selve tegnet).

## Skjermbildene og stikkprøvene

- Hver ny side i Håndboka i 800×1280 og 1280×800, norsk og engelsk, med `KYST_LITE=1`; se på dem før de meldes. Bildene i `tmp/`.
- Stikkprøver langs kysten bare om en side sier noe som avhenger av stedet (for eksempel hva den eldre kystbåten kan fiske hvor): prøv sør, midt og nord.
- Patchnotat bare om sidene merkes i spillet (en egen fil i `src/js/ui/phone/patch/`).
- Jonas har ikke iPhone: si «ikke prøvd på iPhone».
- Spør Jonas med spørsmålsverktøyet før push til arbeidsgrenen, siden nattens slipp tar det videre til spillerne.

+ halen (`docs/planer/start/README.md`).
