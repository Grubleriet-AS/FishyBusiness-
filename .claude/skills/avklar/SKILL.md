---
name: avklar
description: Rask avklaring før bygging når et ønske kan forstås på flere måter: gjenta oppgaven med én setning i spillets ord, svar selv på det koden kan svare på, og still høyst tre spørsmål ett om gangen med en anbefaling, så Jonas svarer med ett trykk. Brukes når Jonas skriver et ønske eller en idé («jeg vil at…», «kan vi…», «gjør X bedre», «noe sånt som…») og svaret avgjør hva som bygges. Ikke for «kjør på» på noe som er klart, og ikke i stedet for /planlegg.
---

# /avklar <ønsket>

Det dyreste som skjer i en økt, er å bygge det riktige svaret på feil spørsmål. Ett minutt avklaring sparer en økt. Men Jonas skal ikke måtte tenke som en programmerer for å få det han vil ha: spørsmålene stilles i spillets ord, og hvert har et forslag han kan ta.

## Når

- Ønsket kan forstås på to måter som gir **forskjellig spill**. Ellers: gjenta det med én setning og bygg.
- En større funksjon med flere valg og flere økter går til `/planlegg`; `/avklar` er for det som passer én økt.
- Etter «kjør på»: still spørsmålet og bygg videre på resten mens svaret kommer.
- I en rutine uten Jonas spørres ingen: velg anbefalingen når valget kan gjøres om, og si i rapporten hva som ble valgt og hvordan det snus; valg som ikke kan gjøres om (ekte penger, juss, lagringer og spillerdata), venter på Jonas (lukkerunden i `CLAUDE.md`).

## Slik

1. **Gjenta oppgaven med én setning** i spillets ord: hva spilleren merker etterpå, ikke hvilke filer som endres. «Du vil at mottaket skal betale mer for skrei i mars, slik at det lønner seg å dra lenger.»
2. **Svar selv på det koden og dokumentene kan svare på.** Spør aldri Jonas om noe som står i `docs/systemer/`, `docs/spesifikasjon.md` eller koden. Les først.
3. **Still høyst tre spørsmål, ett om gangen**, med spørsmålsverktøyet: to til fire valg, det anbefalte først og merket «(anbefalt)», og én setning om hva hvert valg betyr i spillet. Det vanskeligste spørsmålet først; et spørsmål som avhenger av et annet, venter til det er besvart.
4. **«Vet ikke» er et svar.** Ta anbefalingen, si at den kan snus, og gå videre.
5. **Oppsummer med én linje** hva som skal bygges, og bygg, med mindre Jonas har sagt «snakk uten å bygge». Valg som skal gjelde framover, skrives i systemdokumentet samme dag, som før.

## Hva spørsmålene handler om

Det som gir forskjellig spill: hva spilleren ser og gjør, hvem det gjelder (alle, nye spillere, båter av en viss størrelse), hvor mye (tall som startverdi, justeres i spilltesting), og hva som skjer i grensetilfellene (spillet lukket, ingen båt, gjest uten konto). Ikke tekniske valg Jonas ikke trenger å ta: dem tar økta selv, etter reglene i `CLAUDE.md`.
