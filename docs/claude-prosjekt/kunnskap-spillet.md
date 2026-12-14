# Det Store Blå: det prosjektet må vite

Kunnskapsfil for Claude-prosjektet «Det Store Blå – spillerstøtte» (`docs/claude-prosjekt/LES.md`). Kort utdrag av reglene i `CLAUDE.md` og systemdokumentene, skrevet 14.12.2026. Er noe her i strid med repoet, gjelder repoet.

## Spillet i korte trekk

- Kystfiske langs hele norskekysten, i mobil- og nettbrettnettleseren (Android og iPhone, stående og liggende), med berøring. Kan installeres som app (PWA).
- **Én felles verden og én felles klokke:** tida går også når spillet er lukket. At båten har drevet, at fisken er solgt eller at været har snudd mens spilleren var borte, er ofte riktig, ikke en feil.
- Spilleren fisker med egen båt, leverer på fiskemottaket, kjøper utstyr i utstyrsbutikken og båter på verftet. **Bare de tre stedene selger noe.** Fars naust i Vangshamn er hjemmet.
- Kvoter og regler følger det ekte regelverket (Lovdata, Fiskeridirektoratet, Råfisklaget).
- 2D-kart (kartplotter) og 3D-visning. Grafikken skrues ned automatisk på svake telefoner («Auto»).
- Lagringen ligger på enheten og i skyen. En ny spiller starter som gjest og lagres i skyen som alle andre; «Registrer meg» flytter alt over til en konto. Gjester kan ikke kjøpe.
- Spillerne kan sende tilbakemelding fra telefonen i spillet, med emne, tekst, karakter og bilde. Spillet legger ved versjon, enhet, båt, havn og posisjon.

## Hvem gjør hva med en tilbakemelding

- **Feilfella** i spillet sender krasj, heng og feil av seg selv (uten at spilleren gjør noe).
- **Driften** (en planlagt Claude-rutine, hver time) grupperer feilene og retter tekniske feil automatisk. Små og trygge rettinger slippes av seg selv om natta; det som rører penger, kontoer, lagringer eller det juridiske, blir en PR som venter på Jonas.
- **Tilbakemeldingsrutinen** (fire ganger i døgnet) leser og noterer hver tilbakemelding, samler ønsker i saker og svarer automatisk på ros, ønsker og FAQ-spørsmål når bryteren «Automatiske svar» er på.
- **Jonas** setter status og svar i /admin. Når han setter «Fikset», får spilleren bekreftelse og en takk-haill automatisk.
- **Dette prosjektet** er for det som kommer utenom (Discord) og for å se helheten; det retter ikke koden selv.

## Hvor en endring kan være

Si alltid nøyaktig hvor noe er:
- **Bare lokalt / i en økt:** ikke ute noe sted.
- **Testadressen** (test.detstorebla.no): en push til arbeidsgrenen havner der. Ikke hos spillerne.
- **En PR som venter på Jonas.**
- **Sluppet til detstorebla.no:** bare dette er «ute hos spillerne». Slipp skjer om natta (03–05) eller når Jonas sier «slipp nå».

## Rammene et ønske vurderes mot

- **Betaling korter ned ekte avstander, aldri oppdiktede.** Ingen ventetid, energi eller trøtthet lagt inn for å selge.
- **Alt kan nås uten å betale**, med tid og dyktighet.
- **Ingen tilfeldig utfall for ekte penger:** ingen loot boxes, gacha eller pakker med ukjent innhold. Variasjonen kommer fra sjøen.
- **Ingen straff for fravær.** Tidspress fra verden (sesonger, værvinduer, pristopper på mottak) er lov, likt for alle, aldri knyttet til penger.
- **Haill** (betalt fordel) synes aldri for andre; **kosmetikk** (farger, flagg) og abonnement synes.
- **Ingen ekte firma- eller organisasjonsnavn** uten skriftlig avtale; alt heter etter stedet.
- **Handel bare på utstyrsbutikken, fiskemottaket og verftet.** Nye handelssteder minst 1,5 km fra hverandre, i ly, på ekte plasser.
- **Det som kjøpes, må passe båten** og det spilleren eier.
- **Båtmodellene** viser bare utsiden; ingen innredning.
- **Spilleren får aldri vite at et felt er nedfisket**, bare se det på ekkoloddet og varmekartet.
- **Rask start og jevn bildetakt på mobil går foran tung grafikk.**
- **Alt som legges inn, gjelder hele kysten**, ikke bare ett sted.
- **Gjester kan ikke kjøpe.** Aldersgrensen er 13 år.

## Ord som går igjen

- **Haill:** spillets betalte fordel; kan også gis som gave.
- **💎:** markerer pris i ekte kroner i butikken.
- **Sluttseddel:** kvitteringen for en levering på mottaket.
- **Rorbu:** overnatting; selger ingenting.
- **Felleskvoten / åpen gruppe:** kvoten for båter uten egen kvoterett.
- **Kystposten / avisa:** nyheter og oppdrag i spillet.
- **Kartplotteren:** 2D-kartet; **3D** er sjøbildet.
- **PWA:** spillet installert på hjemskjermen som en app.
- **Krasj / heng:** siden stoppet / spillet sto stille i over 5 sekunder; meldes av seg selv.

## Områdene i koden (for oppdraget)

Grovt, så oppdraget kan peke riktig vei. Claude Code-økta slår selv opp i `docs/INDEKS.md` og `docs/systemer/`.

| Det spilleren nevner | Systemdokument i repoet |
|---|---|
| Kart, ruter, sjømerker | `kartplotter.md`, `kart-og-terreng.md` |
| Styring, fart, grunnstøting, kollisjon | `fysikk-og-styring.md`, `sjofart-og-lover.md` |
| Fisk, ekkolodd, fangst | `fiskerimodellen.md`, `redskap.md` |
| Kvoter, regler | `kvoter-og-regler.md` |
| Priser, salg, mottak | `priser-og-salg.md`, `havner-og-mottak.md` |
| Butikk, verft, kjøp i spillet | `handel-og-steder.md`, `baater.md` |
| Ekte penger, haill, abonnement | `monetisering-og-engasjement.md`, `haill-pub-og-bonus.md` |
| Lagring, konto, flere enheter, tida som går | `skyen-og-felles-verden.md` |
| Veiledningen, første tur | `opning-og-veiledning.md` |
| Telefonen i spillet, menyer, knapper | `ui-og-telefon.md` |
| 3D, grafikk, hakking | `3d-verden.md`, `3d-baater-og-animasjon.md` |
| Vær, bølger | `vaer-og-hav.md` |
| Mannskap, folk om bord | `folk-om-bord.md` |
| Oppdrag, avisa | `oppdrag-og-kystposten.md` |
| Lyd | `lyd.md` |
| Andre båter (NPC), ferjer | `npc-trafikk.md` |
