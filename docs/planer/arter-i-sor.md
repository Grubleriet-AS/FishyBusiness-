# Arter som gir fiske i sør og vest: makrell, taskekrabbe og flere (30.11.2026)

Jonas 30.11.2026: «Ja, sørlandet må ha noe fisk, men vi må samtidig være realistiske. Jeg tenker at vi skal innføre flere arter i spillet som feks makrell og andre arter også som gjør det mulig å fiske andre steder enn i nord.»

**Status: plan, ikke bygd. Venter på Jonas' valg.**

## Hvorfor

Målt 30.11.2026 (AR4, `docs/systemer/fiskerimodellen.md`): håndjuksa ved mottakshavnene gir 38 kg i timen i Rogaland og på Sørlandet mot 59–92 i resten av landet (Risør 16, Lindesnes 29, Kristiansand 31). Det følger sluttsedlene: hvitfisken er liten der. Det småbåtene i sør faktisk lever av, er ikke i spillet.

Sluttsedlene som alt ligger i spillet (`src/data/fiske.json`, kystflåten under 28 m, tonn i året, 2024–2025):

| Område | Makrell | Taskekrabbe | Sei | Torsk |
|---|---|---|---|---|
| Rogaland (08) | 4 605 (553 på snøre; 2 631 på båter under 11 m) | 772 (735 i teiner, nesten alt under 11 m) | 1 171 | 392 |
| Vestlandet (28) | 4 615 (201 på snøre) | 34 | 860 | 259 |
| Skagerrak (09) | 82 (50 på snøre) | 78 | 90 | 87 |

Makrellen landes mai–oktober med toppen i august–september. Taskekrabben landes hele året i Rogaland. Landingsstatistikken for hele landet (Fiskeridirektoratets statistikkbank, lest 30.11.2026): dorg, harp og snik tok 813–1 677 tonn makrell i året 2023–2025; taskekrabbe 3 781–3 989 tonn, mest i Trøndelag (1 506–1 952), Nordland (782–1 017) og Rogaland (627–644).

## Det som finnes i dag

- **Makrell og sild** står i `SPECIES` (`core/02-species-gear.js`) som `npc:true`: bare havflåten fisker dem (`core/05d-hav.js`), og de er med i `fiske.json`. De har dyp (`dep`), høyde i sjøen (`VERT`) og priser mangler.
- **Taskekrabbe** var med fra redskapsrunden 30.09.2026 og ble byttet med kongekrabbe 04.10.2026 (`docs/spesifikasjon.md`). `krabbe` i `SPECIES` er kongekrabbe; `krabbe` i `fiske.json` er taskekrabbe, `kongekrabbe` er egen nøkkel.
- **Teiner** (`POTS` i `core/10-gear.js`, `soakPot`, § 18-røkting, rømmingshull for snøkrabbe) og teineplassene på båtene finnes.
- **Juksa** har valg av oppsett (`S.target`, `jigChoose`, `jigSets`): markkroker, høyt i sjøen, kveitepilk.
- **Kvoter og grupper** (`core/03d-quota.js`, `licQ`, `landConf`) og mottakenes arter per havn (`pt.mk.sp`, `src/data/mottak.json`).
- **Ikke i dataene:** hummer, leppefisk, sjøkreps, reker, breiflabb, brisling. De må hentes fra sedlene på nytt (`tools/npc/fiske.py`, `tools/mottak/mottak.py`).

## Reglene (lest 30.11.2026 fra sidene selv)

**Makrell 2026** (J-191-2026, forskrift 2025-12-19-2821; deltakerforskriften 2025-12-19-2811; høstingsforskriften §§ 47–48):
- Åpen gruppe: merkeregistrert fartøy under 13 m, eier og høvedsmann i fiskermanntallet, garn eller snøre (eller not), eier selv om bord. **Inntil 10 tonn per fartøy**, innenfor en avsetning på 650 tonn.
- Lukket gruppe, garn og snøre: garantert fartøykvote 15,5 tonn (under 10 m) og 27,2 tonn (10–14,99 m). Maksimalkvote ut over det: ikke funnet.
- Ingen datofestet sesong; fisket kan stoppes når kvotene er tatt (§ 27). Ingen stoppmelding for åpen gruppe funnet for 2026.
- Minstemål 30 cm, men ikke for makrell tatt med garn og krok.

**Taskekrabbe** (høstingsforskriften §§ 18, 27, 29, 46, 47, 66; hi.no):
- Ingen kvote, ingen deltakerbegrensning, ingen fredningstid, ikke noe tak på teiner for yrkesfiskere.
- Minstemål 13 cm skallbredde; 11 cm fra Rogaland til svenskegrensa.
- Fluktåpninger 80 mm (70 mm for yrkesfiskere fra svenskegrensa til og med Rogaland; yrkesfiskere i Trøndelag og Nordland unntatt), rømmingshull med bomullstråd, røkting minst hver sjuende dag, vak merket med registreringsmerket. Fartøy over 21,5 m ikke med krabbeteiner innenfor 4 nm.
- HI: hard bunn og tareskog, 30–50 m om vinteren, opp i fjæra sommer og høst; hovedfisket august–oktober, de fleste fartøyene under 11 m.

**Hummer** (J-140-2026): sesong 1. oktober–30. november fra svenskegrensa til og med Vestland, til 31. desember ellers; påmelding hver sesong; 100 teiner for yrkesfiskere; ryggskjold minst 90 mm, og under 115 mm fra svenskegrensa til og med Agder; rognhummer fredet; fredningsområder (J-132-2026). HI: 5–40 m, hardbunn.

**Leppefisk** (J-246-2025): sesong 13. juli (sør for 62° N) eller 27. juli til 20. oktober; lukket gruppe 50 000 stykk, åpen gruppe 10 000 stykk for fartøy under 11 m med leveringsavtale; 100 teiner til og med Agder, 400 fra Rogaland og nordover; røkting daglig; minstemål per art. Den selges levende til oppdrett som rensefisk.

Ikke lest: salgslagenes egne regler og priser for makrell og skalldyr (sildelaget.no, fiskehav.no og vestnorskfiskesalslag.no er sperret i nettverket). HI oppgir ikke fangstdyp eller kystsesong for makrell.

## Fasene

Hver fase er én økt, med «Ferdig når» skrevet i startmeldingen før bygging.

| Fase | Hva | Filer | Måles og testes |
|---|---|---|---|
| **S1 Makrell på snøre** | Makrellen blir en art spilleren fisker: sesongen og stedene fra sedlene (mai–oktober, Rogaland og Vestlandet mest, Skagerrak og nordover til Trøndelag mindre), et makrelloppsett på juksa (harp/dorg) valgt der kveitepilken velges, pris og mottak, åpen gruppes 10 tonn og lukket gruppes fartøykvote. Fiskeguiden får arten og siden. | `core/02-species-gear.js`, `core/03f-fiske.js` (stedets nivå fra `fiske.json`), `core/03d-quota.js`, `core/10b-gearcare.js`, `ui/06f-fishguide.js`, `src/data/mottak.json` (hvilke mottak tar makrell) | Kilo per landing på snøre under 11 m per område mot sedlene; håndjuksa ved de 15 havnene i Rogaland og på Sørlandet i juli–september før og etter; `simday`-lik dag ved Egersund; enhetstest for kvoten |
| **S2 Taskekrabbe i teiner** | Taskekrabben tilbake som egen art ved siden av kongekrabben: der sedlene har den (Trøndelag, Nordland, Rogaland mest), hele året, i de samme krabbeteinene med 80/70 mm fluktåpning, minstemål 13/11 cm, ingen kvote. Mottakene som tar krabbe. | `core/02-species-gear.js` (ny art), `core/10-gear.js` (`POTS`, `SELQ.teine`), `core/03e-rules.js`, mottaksdataene | Kilo per teine og døgn mot sedlene der de har landinger per fartøy; en teinebåt i Rogaland en uke; reglene i `rulestest` |
| **S3 Dataene for resten** | `tools/npc/fiske.py` og `tools/mottak/mottak.py` henter hummer, leppefisk, sjøkreps, breiflabb og brisling fra sedlene, så vi ser hva som er stort nok og hvor. Ingen spillendring. | `tools/npc/fiske.py`, `src/data/fiske.json` | Tabellen per område og redskap; `tests/unit/fiske.test.mjs` |
| **S4 Hummer** (om S3 viser at den bærer) | Høstfisket 1. oktober–30. november med påmelding, 100 teiner, minste- og maksmål, rognhummer ut igjen. Få kilo, høy pris. | som S2 | som S2 |
| **S5 Leppefisk** (om Jonas vil) | Sommerfisket i teiner, kvote i stykk, levende levering. Krever at «stykk» og levende fisk til oppdrett finnes som salg. | større: salg i stykk, levende last | egen plan |

Rekkefølgen er etter hva som gir mest til flest i sør: makrellen (mest fisk, snøre på liten båt, sommer), så krabben (hele året, teiner), så det som trenger nye data.

## Valgene

1. **Hva bygges først?**
   - **A (anbefalt): S1 makrell, så S2 taskekrabbe.** Makrellen er størst i sedlene og fiskes med det nybegynneren alt har.
   - B: S2 først. Taskekrabben gir fiske hele året, makrellen bare mai–oktober.
   - C: bare S3 først, og velg etterpå.
2. **Makrellens kvote i spillet.**
   - **A (anbefalt): som forskriften**, 10 tonn i åpen gruppe og fartøykvote i lukket. Realistisk, og samme mønster som torsken.
   - B: uten kvote til vi ser hvordan den brukes.
3. **Taskekrabbe og kongekrabbe i samme teine?**
   - **A (anbefalt): samme krabbeteine**, og stedet avgjør arten (kongekrabben er i Finnmark, taskekrabben fra Nordland og sørover; de overlapper lite). Ingen ny vare.
   - B: egen taskekrabbeteine i butikken.
4. **Skal Sørlandet i tillegg få et lite løft i hvitfisken?**
   - **A (anbefalt): nei**, nye arter er det realistiske svaret; mål på nytt etter S1 og S2.
   - B: ja, et gulv på rundt to tredeler av resten av kysten for håndjuksa nær havn. Bryter med sedlene.

## Antatt og usikkert

- **Prisene** for makrell og taskekrabbe er ikke lest (salgslagene er sperret i nettverket). De må hentes fra Fiskeridirektoratets seddeldata (verdi per kilo) eller ved at vertene åpnes.
- **Makrellens dyp og døgn** har ikke kilde hos HI ut over «pelagisk» og «de øverste 200 meterne»; tallene blir spillets egne og merkes slik.
- **Kilo per snøredag** for makrell må regnes fra sedlene (kilo per landing, båter under 11 m), som for torsken. Sedlene slår små celler sammen til «blandet», så de minste fiskeriene er undertalt (kontrollen av AR4).
- **Makrellkvoten i lukket gruppe** krever en hjemmel i spillet; om den skal kunne kjøpes i Kvotemarkedet, er ikke vurdert.
- **Mottakene:** hvilke mottak som tar makrell og krabbe, leses fra sedlene; i sør kan det bety nye mottak eller at dagens tar flere arter.

## Det planen ikke gjør

- Ingen not, trål eller reketrål for spilleren.
- Ingen endring i hvitfisken i sør (valg 4).
- Ingen nye handelssteder uten at `docs/handelssteder.md` følges.
- Ikke hummer eller leppefisk før S3 har vist tallene.
