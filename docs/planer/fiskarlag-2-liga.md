# Fiskarlag 2, FL5: lagligaen (steg 203)

Status: **bygd 07.12.2026 (steg 203). Valgene L1–L4: Jonas valgte A på alle (2, 1 og 0,5 time; nederste divisjon; rekordene nå; økta fletter selv).** Det som ble bygd, står i `docs/systemer/skyen-og-felles-verden.md` («Fiskarlag 2: lagligaen og lagets rekorder»).

## Hva Jonas ba om

- 07.12.2026, i planen for Fiskarlag 2: «det viktige er at å delta i et aktivt og bra fiskarlag kan være lønnsomt om alle drar i samme retning … og at suksessen blir synlig».
- 07.12.2026, etter steg 202 del C: «Start neste steg i en ny økt».

## Hva som finnes i dag

- Uka (`lag2_w`, mandag 06:00 til søndag 20:00 norsk tid) og ukepoengene: `lag2_uke`, `lag2_uke_sum`, `lag2_uke_count`, `lag2_uke_close` (`supabase/migrations/20261207235000_lag2_uke.sql`), `LAG_UKE` og `lagPoeng` i `core/09r-lag.js`.
- Avtalene med størrelse 1–3 og `hit_at` (`lag2_avtale`), og `lag2_pay` med to-stegs henting (`lag2_avtale_claim`, `lag2_avtale_done`). Kronesjekken summerer hele `lag2_pay` (`lgb` i `saves_cheat_check`), så en ny rad der er forklart uten ny utgave av sjekken.
- Appen: `ui/10x-lag.js` (fanene `lag`, `kan`, `avt`, `med`, `top`), AIS-kortet (`LAG2.chip`, `lag2_of`), mottakets tavle (`lag2_mottak_top`), Kystposten (`avt`, `lagu` i `core/09h-press.js`).
- Rekordene ligger bare i lagringen (`S.rec`, `recCatch` i `core/09b-records.js`).
- **Ingenting av Fiskarlag 2 er sluppet til `main` ennå** (sjekket 07.12.2026), så ingen klient i bruk kaller funksjonene. Migreringen holdes likevel til bare tillegg og samme signaturer.

## Slik bygges det

### Del A: ligapoengene og sesongen på serveren (én PR)

- **Sesongen** er fire uker: sesong `s = floor(w / 4)`, ukene `4s … 4s+3`. Uke 48 (mandag 07.12.2026) er første uke i sesong 12.
- **Ligapoeng en uke** (`lag2_uke.lp`, ny kolonne): summen av de ti medlemmene med flest ukepoeng (høyst 1 000), pluss 100, 200 eller 300 for hver fylt avtale etter størrelsen. Samme regel i `lagLigaPoeng` i `core/09r-lag.js`, holdt sammen av `lag.test.mjs`. Sesongens poeng er summen av de fire ukene.
- **Divisjonene** (`lag2_liga`: lag, sesong, divisjon, poeng, plass, opp/ned): en stige, 1. divisjon øverst, 20 lag i hver. Et lag kommer inn i ligaen første gang det har poeng (et lag som bare er stiftet, fyller ingen plass).
- **Oppgjøret** (`lag2_liga_close`): én gang per sesong, bak en lås og en `done_at` (som ukas). De tre beste i hver divisjon rykker opp, de tre siste ned; øverste har ingen over seg og nederste ingen under. Hull etter lag som er lagt ned, fylles nedenfra (bare oppover, aldri ekstra nedrykk). Lik poengsum: flest fylte avtaler, så eldste lag.
- **Uten klient:** en `pg_cron`-jobb hver time (`dsb-lag2-liga`, som kanalens `dsb-lag2-chat`) kaller oppgjøret av uka og sesongen. De som leser, gjør det også om jobben ikke har gått (som i dag).
- **Avtalene gjøres opp for alle lag** før uka låses (i dag bare når et medlem ser på dem), så `fyl` og ligapoengene stemmer også for lag ingen åpnet.
- **Premien:** til medlemmene i de tre beste lagene i hver divisjon, skrevet i `lag2_pay` (ny kolonne `liga`), hentet i to steg som lagets tillegg, uten frist, følger spilleren ut av laget. Størrelsen er valg L1.
- **Kystposten:** vinneren av hver divisjon (høyst de tre øverste divisjonene) blir en sak (`ligs`).
- **Tester:** `lag.test.mjs` (de ti beste: 12 mot 30 medlemmer gir likt; avtalepoengene; opprykk og nedrykk i en ren funksjon), `sqltest` (nye sjekker «fiskarlag 2 ligaen»: 12 mot 30, oppgjøret to ganger gir samme tabell, premien én gang og i to steg, kronesjekken, hull fylles oppover).

### Del B: fanen «Liga», divisjonen ved navnet (én PR)

- Fanen «Liga» i appen (`lag2_liga_get`): divisjonens tabell med opprykks- og nedrykksstrek, uke for uke, eget lag merket, hva som mangler til plassen over, forrige sesongs resultat, og premien som kan hentes.
- Divisjonen og plassen ved lagets navn i AIS-kortet (`lag2_of`), på mottakets tavle (`lag2_mottak_top`) og i topplista (`lag2_top`).
- Sesonghendelsene (`core/09c-seasons.js`, Sesong-appen): en tavle for lag (lagene etter det medlemmene har levert i hendelsen).
- Patchnotat, admin-tall (lag per divisjon, andelen som leverer alle fire ukene).
- **Tester:** `lag2test`/`lag2uke` med falsk database, 48 px, skjermbilder i 800×1280 og 1280×800, mobil-UX-malen til Gemini (ett kall).

### Del C: lagets rekorder (én PR, se valg L3)

- `lag2_rec_put(sp, kg)`: spillerens største fisk per art til serveren, med et tak per art (`lag2_rec_cap`, skrevet fra `SPECIES` og holdt sammen av en enhetstest). Lagets rekord er den største blant dem som er medlemmer nå.
- Vises på «Laget» i appen: art, vekt og hvem.

## Valgene

- **L1 Premiens størrelse** (kroner i spillet, etter båtens kurve; ukepremien er i dag inntil 1 time av kurven, ca. 11 100 kr for en trebåt). Premien følger medlemmets egne poeng i sesongen (400 gir hele, under 20 ingenting), som ukepremien.
  - **A (anbefalt): 2, 1 og 0,5 time** av båtens kurve for 1., 2. og 3. plass (trebåt: ca. 22 000, 11 000 og 5 500 kr per sesong). Holder lagets samlede tillegg rundt balanseregelens 30 % av fisket.
  - B: 4, 2 og 1 time (dobbelt). Merkes mer, men det beste laget kommer over 30 %.
  - C: som A, men dobbelt i 1. divisjon. Gjør toppen verdt mest; mer å forklare.
- **L2 Hvor et nytt lag starter**
  - **A (anbefalt): nederste divisjon med ledig plass**, fra første uke det har poeng. Enkelt å forstå, og ingen kan hoppe over stigen.
  - B: plasseres etter første uke, etter poengene. Sterke nye lag slipper å bruke sesonger på å klatre, men divisjoner kan bli over 20 og regelen er vanskeligere å forklare.
  - C: som A, men den aller første sesongen fordeles lagene etter poengene uka før.
- **L3 Lagets rekorder nå eller senere.** Rekordene deler hvert medlems største fisk per art med laget. Lagets samlede kvoter svarte du «Vent» på til personvernteksten er avklart.
  - **A (anbefalt): bygg nå.** Største fisk er av samme slag som poengene medlemmene alt ser, og som Kystposten skriver om.
  - B: vent, som kvotene.
- **L4 Fletting av PR-ene mot arbeidsgrenen** (aldri `main`)
  - **A (anbefalt): økta fletter selv når testene og kontrollen er grønne**, som PR #428, så del B kan bygge på del A.
  - B: hver PR venter på deg.

## Antatt og usikkert

- Lag som er stille en hel sesong, blir stående i ligaen (ingen straff for fravær) og rykker ned bare om de er blant de tre siste. Mange døde lag kan gjøre en divisjon lett; det retter seg ved opprykk.
- Tellingen er ikke målt med tusen lag (som ukas). Oppgjøret går i en planlagt jobb, så det stopper ingen spiller.
- `pg_cron` finnes på testprosjektet og i produksjon (kanalens jobb bruker den); migreringen hopper over jobben der utvidelsen mangler.

## Planen gjør ikke

- Ingen straff, ingen tap av noe laget eier, ingenting for ekte penger. Lagets samlede kvoter (venter på Jonas). FL6–FL8.

## Status og avvik fra planen (07.12.2026)

- Delene A, B og C er bygd i én PR (grenen `ccr-5e1ba2f4-pusvyd-203`), ikke tre: serveren og appen måtte ut sammen for at en ligapremie ikke skulle vises som et avtaletillegg.
- Valg økta tok etter den uavhengige kontrollen (kan gjøres om i én funksjon hver): premieplassene følger divisjonens størrelse (én for hvert tredje lag, høyst tre: `lag2_liga_prizes`); sesongpremien regnes av ukepoengene slik de ble tatt vare på da uka ble lukket (`lag2_uke_p`), så den som går ut eller tas ut før sesongslutt, får sin; lasterommet er det fra uka hun ga flest poeng; vinnerne av de tre øverste divisjonene blir sak i Kystposten.
- Å gå ut av laget lukker ukene som før, men ikke sesongen: den lukkes av jobben hver time eller av den neste som åpner appen.
