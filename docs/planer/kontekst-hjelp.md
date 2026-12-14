# Hjelp der du står: «?» på hver flate, med ekte artikler (plan 14.12.2026)

Sak #629. Fase 1 av to; fase 2 (håndboka som offentlige sider utenfor spillet) får sin egen plan når artiklene finnes.

## Hva som ble bedt om

Magnus 14.12.2026: «perhaps each menu surface and interface surface should have a "?" or similar button that can take the players to a more proper wiki, where they can read up on game mechanics in more details». Og: «We can also do a phase 2 of this, where we put that manual outside of the logged in game, so players can have it open in a second tab». «Yes lets file the issue, then begin working on phase 1.»

Hvorfor nå: friksjon de første ti minuttene er nivå 3 i «Live-drift», og mange spillere slutter før tredje levering (#495).

## Hva som finnes i dag

- **Håndboka** (`ui/07c-handbook.js`): 76 korte tips (`HB`) i kapitler (`HB_CH`), som drypp første gang noe skjer og samlet i appen (`HBUI`) med søk. Prinsippet fra `docs/onboarding.md` 1.2: «Lange forklaringer ligger i Håndboka». I dag er tipsene to–tre setninger; de lange forklaringene finnes ikke.
- **Én lenke inn finnes:** kortene for ting har «Mer om …» (`ICMORE` i `ui/05a-itemcard.js`), som åpner ett tips (`HBUI.only`) med «Hele Håndboka» (`data-up`) tilbake.
- **To felles overskrifter dekker nesten alt:** telefonens tittellinje (`.ph-top` i `shell`, `ui/phone/06-render.js`) for de 27 appene, og skuffens (`#drawerTitle` i `src/index.html`, sidene i `PHONE.DRAWER`, `ui/phone/11-rederi.js`) for rundt 21 sider (levering, is, agn, fiske, last, verksted …).
- **Andre oppslag:** Fiskeguiden (`ui/06f-fishguide.js`, arter og redskap) og ordboka i Regler (`rmTerm`). De lenkes til, ikke kopieres.
- **Én fil per oppføring** er alt prøvd for patchnotater (`tools/ci/patchfil.mjs`): bygget leser mappa, sjekker hver fil strengt og stopper ved feil.
- **Trakten:** `cloudEv(kind, data)` (`ui/10f-cloud.js`) tar enhver `kind` uten endring i databasen. Visningen i /admin krever en ny lesefunksjon (`admin_hb` er forbildet, `supabase/migrations/20261010120000_hb.sql`).

## Fasene (én økt hver)

| Fase | Bygger | Filer | Tester |
|---|---|---|---|
| **H1** Rammen og de første artiklene | artikkelfilene og leseren, bygget legger dem inn som `HJELP`; Håndboka får delen «Oppslag» og en artikkelside (‹ tilbake til flaten); «?» i telefonens tittellinje og i skuffens overskrift, bare der flaten har en artikkel; hvert trykk sender `hjelp {s: flate, a: artikkel}`; 8 artikler for de første ti minuttene (skuffen: levering, is, fiske, last; appene: Vær, Fiskeguide, Kvote, Regler); patchnotat | ny `tools/hjelp/les.mjs`, nye `src/hjelp/`, `build.mjs`, `ui/07c-handbook.js`, `ui/phone/06-render.js`, `ui/10c-dock.js`, `src/styles.css`, `tests/run.py` | enhetstest av leseren (sett rød med en ødelagt fil); ny LITE-test: «?» åpner riktig artikkel, ‹ går tilbake, ingen «?» uten artikkel, trykkflata minst 48 px i 800×1280, 1280×800 og 390×844; `telefontilbake.py` |
| **H2** Resten av flatene | artikler for de andre appene og skuffesidene, lenker fra artikler til Fiskeguiden og ordboka | `src/hjelp/` | LITE-testen fra H1 teller flater uten artikkel |
| **H3** Trykkene i /admin | `admin_hjelp(weeks)` som `admin_hb`, og en tabell i admin: trykk per flate og artikkel | ny migrering, `src/admin/` | `hoy` (databasen): PR som venter på Jonas |
| **H4** Flatene uten overskrift | etter valg V3: stripa, kartplotteren, dekksdagboka, rommene i 3D | etter valget | etter valget |

## Valgene

**V1. Hvor artiklene står.**
- **A (anbefalt): i Håndboka**, som en egen del «Oppslag» over tipsene, med samme søk. Spillerne kjenner appen, «Mer om» peker alt dit, og onboardingplanen sa at de lange forklaringene skulle stå der.
- B: en ny app «Manual» ved siden av Håndboka. Renere skille, men to steder å lete.

**V2. Formatet på en artikkel.**
- **A (anbefalt): Markdown, én fil per språk** (`src/hjelp/no/<id>.md` og `src/hjelp/en/<id>.md`), med et lite hode (tittel, flatene den hører til) og bare et smalt utvalg: overskrifter, avsnitt, lister, fet skrift og lenker til andre artikler (`[[id]]`). Bygget gjør det om til trygg HTML og stopper når et språk mangler. Lett å skrive lange tekster i, og fase 2 trenger nettopp dette.
- B: JSON som patchnotatene, begge språk i én fil. Gjenbruker et prøvd mønster, men lange tekster i JSON er tunge å skrive og lese.

**V3. Hvilke flater får «?» i fase 1.**
- **A (anbefalt): telefonappene og skuffesidene** (H1–H2). To felles overskrifter dekker rundt 48 flater; stripa og kartplotteren har trange tommelsoner og ingen overskrift, så de tas i H4 med egne bilder.
- B: alt fra start, også stripa, kartplotteren og dekksdagboka. Mer dekning, men H1 blir for stor for én økt.
- C: bare telefonappene. Minst, men de første ti minuttene går mest i skuffen (levering, is, fiske).

## Det som er antatt eller usikkert

- **Tallene i artiklene:** en artikkel som nevner en pris eller en grense, skal ikke skrive tallet fast. Antatt løsning: plassholdere (`{{navn}}`) fra en fast liste i spillet (`HJELP_TALL`, en funksjon per tall), aldri vilkårlig kode i en tekstfil. Om fase 2 kan regne de samme tallene i Node når bygget kjører, er ikke prøvd.
- **Innholdet:** artiklene skrives fra koden og, for regelverket, fra kildene (Lovdata, Fiskeridirektoratet), med kilden oppgitt. Jonas eller Magnus leser dem; tonen følger Håndboka.
- **Drypp og artikler:** tipsene står som før og drypper som før. «Mer om» på kortene kan senere peke på en artikkel i stedet for et tips; det er ikke med i H1.
- **«?» der det ikke finnes en artikkel:** vises ikke, så det blir ingen døde knapper. H2 lukker hullene.
- **Innholdsgrensene:** som patchnotatene: ingen taktisk design, psykologi, ekte penger, 💎 eller priser i butikken. Det blir viktig når artiklene blir offentlige i fase 2.

## Hva planen ikke gjør

- Håndboka utenfor spillet (fase 2 av #629).
- Endrer ikke dryppene, veiledningen i første tur eller Fiskeguiden.
- Ingen endring i lagringene: hvilke artikler som er lest, lagres ikke i H1.

## Status

- 14.12.2026: planen skrevet (Magnus' økt, grenen `kontekst-hjelp-629`). **Magnus svarte V1 A, V2 A, V3 A** og ba om at fase 1 begynner. Stegene står i køen som 240 (H1), 241 (H2), 242 (H3) og 243 (H4); startmeldingen for H1 er `start/240.md`.
