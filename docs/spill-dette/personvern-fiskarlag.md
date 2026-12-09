# Personvernteksten om fiskarlag, lagets kanal og venner (PR #441)

PR-en endrer bare `src/legal/personvern.html`. Teksten er juss og din: les den og skriv om det du vil før du fletter.

1. **Tre nye avsnitt:** «Fiskarlaget ditt», «Det du skriver i lagets kanal» og «Vennene dine», og et kort øverst som sier at de er nye.
2. **Venner manglet fra før:** vennefunksjonen (09.10.2026) viser hvor båten sist lå når spillet er lukket, og erklæringen nevnte den ikke. Avsnittet er nytt og bør leses like nøye.
3. **Teksten dekker bare det som er i slipp-PR #434** (Magnus 08.12.2026, kontrollen før slippet): delte fangstmerker til laget, slep, navnet på den som gir hjelp, hvem som vervet deg, og at det lagrede blir liggende til kontoen slettes, er lagt til; at medlemmene ser hvor båten sist lå (#444) og at kvotene vises til laget (#447), er tatt ut. De to PR-ene må legge inn sin egen tekst her før de slippes.
4. **Grunnlaget:** avtalen (art. 6 nr. 1 b) for laget, kanalen og venner; berettiget interesse for filteret og meldingene. Si fra om du vil ha en jurist til å se på det.
5. **Varsel i spillet** (Magnus 08.12.2026: «Yes we need to warn users that the policy changed»): `termsNote` i `ui/10f-cloud.js` har nå en liste over endringer (`NOTES`). Fiskarlag-endringen vises én gang per konto på enheten, for innloggede kontoer laget før 8. desember, til 8. februar 2027, med knapp til kortet øverst i erklæringen. Har kontoen ikke sett varselet om vilkårene fra 15. januar, kommer det først og dette ved neste start. Se det på telefonen etter slippet.
