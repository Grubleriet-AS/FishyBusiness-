# Fiskarlag 2, FL7: «Be laget» (steg 205)

Status: **valgene er tatt (Jonas 08.12.2026, spørsmålsverktøyet): H1 «Det dobbelte» (200 kg is, 20 kg agn, bøting verdt 600 kr, tak 4 000 kr per døgn), H2 «Bare eget lager», H3 «Bare ukas trinn». PR-en venter på Jonas («Vent på meg»). Bygges i steg 205.** Hovedplanen: `fiskarlag-2.md` (FL7). Startmeldingen: `start/205.md`.

## Hva Jonas ba om

Jonas 08.12.2026: «Start steg 205 i en ny økt». Fra hovedplanen (07.12.2026): et medlem ber laget om én ting (is, agn eller bøting av garn), inntil tre medlemmer gir hver sin del, med dagstak; «aldri spillkroner, aldri utstyr, aldri noe kjøpt».

## Hva som finnes i dag

- Is: `b.ice` per båt, kjøpt i isrenna (`buyIce`, `core/07-harbours.js`), `PRICE.ice` 1,5 kr/kg.
- Agn: `S.pgear.bait` per slag (`baitOf`, `BAITS` i `core/10-gear.js`), 10–34 kr/kg.
- Bøting: mannskapet selv (`mendSelf`) eller bøteriet (`botOrder`, `GPRICE.bot` 180 kr per garn per tidel tilstand). Bøting har ikke noe lager.
- Lagringene ligger hos spilleren: serveren kjenner ikke lageret til noen. Mønsteret for verdier som hentes inn én gang, er `lag2_coop_ledger` med `lag2_coop_claim` og `lag2_coop_done` (to steg, så et tapt svar verken mister eller dobler noe).
- Kanalen (`lag2_chat`, `lag2_chat_send`) har takten og vernet. Ukepoengene regnes i `lag2_uke_sum` (bare landet fisk).
- Delte fangstmerker (`mark_share`, `20261009200000_shared_marks.sql`) går til det gamle laget (`lag_members`). Slepropet (`ui/10o-ptow.js`) kjenner ikke laget.
- Merket «Hjelpsom» finnes ikke (`core/09f-merker.js`).

## Målt i produksjonen (08.12.2026, bare antall)

15 215 leveringer fra 1 191 spillere de siste 30 døgnene (en levering: alt en spiller landet i samme minutt). Medianen er 16 600 kr og 500 kg; nedre kvartil 8 500 kr, øvre 34 200 kr.

## Bygget (én økt, én PR)

1. **Migreringen `20261208070000_lag2_help.sql`** (bare tillegg): `lag2_help` (spørsmålene) og `lag2_help_ledger` (én rad per gave).
   - `lag2_help_ask(kind)`: is, agn eller bøting. Nektes for gjest, stengt, merket konto (`cheat_out_world`), uten lag, det fjerde samme døgn, og mens et eget spørsmål om det samme står åpent (ett åpent per slag).
   - `lag2_help_give(id)`: et annet medlem av samme lag gir én del. Nektes for det fjerde svaret på samme spørsmål, det ellevte fra samme giver samme døgn, to gaver fra samme giver til samme spørsmål, og når mottakerens verdi det døgnet er over taket. Mengden og verdien er serverens faste tall, aldri noe appen sender.
   - `lag2_help_claim` og `lag2_help_done`: mottakeren henter gavene i to steg, som kvotesamarbeidet. Giveren trekkes i sin egen lagring når serveren har svart «ok».
   - `lag2_help_thank(id)`: «Takk», én gang per gave.
   - `lag2_help_get()`: lagets åpne spørsmål, mine gaver å hente, gitt og fått per medlem.
   - `lag2_mark_share`: delte merker til det nye laget. Slepropet får `lag` i svaret når den som roper, er i mitt lag.
   - Gavepoengene (2 per gave, høyst 20 i uka) legges til der ukas trinn regnes.
   - Ingen RPC tar et beløp, et utstyr eller en båt, og `saves_cheat_check` røres ikke: is, agn og tilstand er ikke kroner.
2. **Spillet:** kort «Be laget» i lag-appen (`ui/10x-lag.js`) med spørsmålene, «Gi», «Takk», og gitt og fått i medlemslista. De rene tallene i `core/09r-lag.js` (`LAG_HELP`), merket «Hjelpsom» i `core/09f-merker.js`. «Fra laget» på slepropet (`ui/10o-ptow.js`) og merkedelingen (`ui/10l-share.js`).
3. **Tester:** `lag.test.mjs` (tallene mot SQL-fila), `sqltest` (takene, to kontoer, merket konto, ingen kroner), `lag2test` (spør, gi, hent, omstart), `merketest`. Nye sjekker ses røde først.
4. **Måles:** `lag2_be`, `lag2_gi`, og andelen spørsmål med svar innen en time (admin).

## Valgene

- **H1, mengdene og taket.** A (anbefalt): 100 kg is, 10 kg agn, bøting verdt 300 kr; mottakeren får høyst 2 000 kr i verdi per døgn (12 % av medianleveringen). B: det dobbelte (24 %). C: det halve (6 %).
- **H2, hva giveren gir fra.** A (anbefalt): is og agn bare fra eget lager; bøting er arbeid og koster giveren ingenting. B: giveren kan også betale butikkprisen selv når lageret er tomt (kronene går ut av spillet, ikke til mottakeren). C: bare is og agn nå, bøting venter.
- **H3, gavepoengene.** A (anbefalt): teller i ukas trinn, ikke i ligaen (gaver kan avtales innad i et lag; ligaen måler lag mot lag). B: teller begge steder.

## Antatt eller usikkert

- Serveren kan ikke se om giveren faktisk hadde isen: lageret ligger i giverens lagring. To kontoer hos samme person kan derfor lage verdi opp til taket (2 000 kr i døgnet med A). Taket er vernet, ikke lagersjekken.
- Bøtingens verdi i kroner regnes om til tilstand etter bøteriets pris og lenkas lengde hos mottakeren; tallet er en startverdi.
- Agn gis av det slaget giveren har mest av; verdien regnes flatt (20 kr/kg) på serveren.

## Hva planen ikke gjør

Ingen kroner, utstyr, båter eller kjøpte ting mellom spillere. Ingen endring i kontrollen av kronene. Fadder og verving er FL8 (steg 206).
