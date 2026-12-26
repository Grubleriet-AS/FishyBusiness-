# CI-minuttene og testtida (#343)

Utkast til Magnus, Marius og Jonas, oppdatert 26.12.2026. [#343](https://github.com/Grubleriet-AS/FishyBusiness-/issues/343) er åpen.

**Nettene bruker 72,5 % mindre tid på omkjøring per døgn.** En nattkjøring bruker i snitt 8 % færre jobbminutter, med flere tester. Begge ukesrundene fikk skrevet sakene. I Porten holder nedgangen for lav risiko, men snittet for alle rettinger er nå litt høyere enn før steg 228.

## Hva 14 døgn viser

[#885](https://github.com/Grubleriet-AS/FishyBusiness-/pull/885) ble flettet 25.12. [Rapporten](https://github.com/Grubleriet-AS/FishyBusiness-/blob/2d2611066170a29c27632cb5f5cf0bb682499a41/docs/planer/actions-etter-228.md) og [tallfila](https://github.com/Grubleriet-AS/FishyBusiness-/blob/2d2611066170a29c27632cb5f5cf0bb682499a41/docs/planer/actions-etter-228-tall.md) dekker åtte døgn etter steg 228. Siste kolonne er en ny beregning fra Actions med samme verktøy. Den inkluderer de første åtte døgnene. Periodene følger UTC i 2026 og inkluderer både første og siste dato.

| Målt i Actions | Før 27.11–11.12 (15 døgn) | #885 12.–19.12 (8 døgn) | Oppdatert 12.–25.12 (14 døgn) |
|---|---:|---:|---:|
| Nattkjøringer | 12 | 7 | 12 |
| Omkjøring om natta, minutter per døgn | 79,0 | 24,9 | 21,7 |
| Jobbminutter per nattkjøring | 362 | 311 | 332 |
| Veggtid om natta, median / p90 i minutter | 175 / 226 | 135 / 229 | 135 / 209 |
| Natt, tester med resultat / planlagt | 2 742 / 2 742 | 1 858 / 1 858 | 3 240 / 3 240 |
| Ukesrunder der `saker` fullførte | 0 av 2 | 1 av 1 | 2 av 2 |
| Jobbminutter per ukesrunde | 3 080 | 3 326 | 3 062,5 |
| Uke, tester med resultat / planlagt | 637 / 641 | 364 / 364 | 748 / 748 |
| Porten, kjøringer som testet noe | 92 | 75 | 166 |
| Porten, jobbminutter per slik kjøring | 94 | 78 | 97 |
| Lav / middels / høy risiko, jobbminutter per kjøring | 105 / 102 / 34 | 52 / 117 / 54 | 54 / 152 / 99 |
| Porten, veggtid p90 i minutter | 117 | 75 | 117 |
| Porten, jobbminutter per døgn for disse kjøringene | 579 | 735 | 1 155 |

- **Natt.** Regresjonen lar være å kjøre en rød test på nytt når den har en åpen sak (#364, lukket). Første forsøk står. Nedgangen på 68 % i #885 gjelder omkjøring i åttedøgnsvinduet. Over 14 døgn brukte omkjøringene 304 minutter og nettene totalt 3 986 jobbminutter. Antall planlagte tester per natt steg fra 229 til 270.
- **Uke.** Før ble begge rundene avbrutt. [14.12](https://github.com/Grubleriet-AS/FishyBusiness-/actions/runs/49324946758) og [21.12](https://github.com/Grubleriet-AS/FishyBusiness-/actions/runs/50749981048) kostet til sammen 6 125 jobbminutter mot 6 159 før. Gevinsten er at vi får svar og saker. To runder gir svakt grunnlag for å anslå innsparing. Median køtid var 27 minutter per jobb.
- **Testresultater.** Av de 3 240 nattresultatene var 242 `FEIL` og 72 `LES`. Av de 748 ukesresultatene var 110 `FEIL` og 12 `LES`. Verken manglende svar, avbrudd eller rene målinger teller som grønt. De 70 PR-prøvene for endringer i regresjonsoppsettet er holdt utenfor natt og uke.
- **Porten.** 16 176 jobbminutter på 166 kjøringer, hvorav 35 avbrutt etter teststart. 42 hadde lav risiko, 65 middels, 25 høy og 34 ukjent. 60 kjøringer uten test brukte ytterligere 56 jobbminutter. Volumet steg fra 6,1 til 11,9 kjøringer med tester per døgn. Rettelsene og risikofordelingen endret seg. Tallene isolerer derfor ikke effekten av ett tiltak.

## Enhetstestene etter #884

[#884](https://github.com/Grubleriet-AS/FishyBusiness-/pull/884) ble flettet 25.12. Kjøreren fordeler filer på inntil åtte prosesser. `KYST_UNIT_JOBS=1` gir seriell kjøring. Hele suiten skal fortsatt kjøres ved utrulling, og en feil skal stoppe den.

- **Kontrollert lokalt.** Samme commit, 268 filer og 8 237 sjekker på fire tråder tok 242 s med én prosess og 113 s med fire arbeidere (−53 %). Med testen av selve kjøreren ble det 8 255 sjekker i 269 filer på 126 s.
- **Observert på GitHub.** På arbeidsgrenen falt medianen for `Unit tests of the core` fra 399 s (7 kjøringer) til 271 s (15), en forskjell på 128 s (32 %). Utvalget er vellykkede utrullinger 25.–26.12 til og med [15.21 UTC](https://github.com/Grubleriet-AS/FishyBusiness-/actions/runs/51967419160), både push og manuell start. Ni avbrutte er utelatt. Vi sjekket versjonen av kjøreren på hver commit, blant annet [før](https://github.com/Grubleriet-AS/FishyBusiness-/actions/runs/51816356550) og [etter](https://github.com/Grubleriet-AS/FishyBusiness-/actions/runs/51835415615). Ulike bygg og maskiner gjør dette til en observasjon. Det gamle anslaget på 1 300 minutter spart per måned er fortsatt ubekreftet.

## Mesa er tilgjengelig i regresjonen

[I #405](https://github.com/Grubleriet-AS/FishyBusiness-/issues/405#issuecomment-7886924809) tok åtte 3D-tester lokalt 2 057 s med SwiftShader og 809 s med Mesa. [#889](https://github.com/Grubleriet-AS/FishyBusiness-/pull/889) målte `saytest` på nytt med bekreftet renderer på et nyere bygg. De korrigerte summene er **2 072 og 825 s** (60 % kortere tid). `gfxtest` var rød med SwiftShader og grønn med Mesa. Tre bildetester ga samme svar. Bildene ble ikke sammenlignet piksel for piksel. [#422](https://github.com/Grubleriet-AS/FishyBusiness-/issues/422) ble lukket etter grønn `gfxtest` 14.12. Den besto også 21.12, men det forklarer ikke forskjellen mellom rendererne lokalt.

#889 og [#948](https://github.com/Grubleriet-AS/FishyBusiness-/pull/948) ble flettet 22.12. `tests/_env.py` styrer `KYST_GL` selv om testfilene fortsatt har egne flagg. Regresjonen installerer nå `libegl1` og `libegl-mesa0`. I [GitHub-prøven](https://github.com/Grubleriet-AS/FishyBusiness-/actions/runs/51079140889) feilet 4 av 16 sjekker uten pakkene. Med pakkene besto alle 16. `gltest` besto også 16 av 16 hver natt 23.–26.12. **SwiftShader er fortsatt standard.** Ingen av disse kjøringene måler hvor mye CI sparer ved å bytte.

## De tre neste tiltakene, i rekkefølge

Tallene nedenfor viser tidsbruk i løpet av de 14 døgnene. Vi har ennå ingen målt besparelse i CI for disse forslagene.

1. **Mål Mesa på GitHub (#405).** Portens `tester` kostet 686 jobbminutter per døgn og ukesrundens første testforsøk 347 minutter per døgn. Hvor mye av Porten som går til 3D er ukjent. Kjør samme bygg og frø på samme maskin med begge renderere, minst tre par i vekslende rekkefølge. Ta med `npcshot_fisk`, `oppshot`, `vessel3d`, `gfxtest`, `pikseltest` og `*shot`. Logg faktisk renderer, median, p90, tidsavbrudd og svar per test. Behold SwiftShader til avviket i `gfxtest` er forklart og hele bildesuiten gir samme svar uten å endre toleranser.
2. **Stans overflødige starter fra bokføringsmerker (#378).** Av 162 automatiske kjøringer som testet noe, var 24 nye kjøringer på samme gren og SHA. De kostet 1 847 jobbminutter. Hvor mye som kan spares er ukjent. På [#832](https://github.com/Grubleriet-AS/FishyBusiness-/pull/832) kom en [ny kjøring på 31 minutter](https://github.com/Grubleriet-AS/FishyBusiness-/actions/runs/50538993204) to sekunder etter `venter-pa-jonas`. På [#921](https://github.com/Grubleriet-AS/FishyBusiness-/pull/921) kom en ny kjøring etter `kontroll-ok`, som faktisk kan endre avgjørelsen. Prøv et snevert filter på dokumenterte bokføringsmerker og verifiser at ny commit, `autofix`, kontrollmerker og slipp fortsatt virker. Behold alle tester og sammenligningen med arbeidsgrenen. En åpen sak som bevis på tidligere feil ga falskt grønt i Porten (#377).
3. **Fordel de lette testene om natta etter tid (#362 og #365).** Første forsøk om natta tok 250 minutter per døgn. `allesteder` alene tok i snitt 83 minutter. 3D-delene pakkes allerede etter tid. Prøv først ny fordeling på like mange maskiner, deretter `KYST_ALLE_PART` hvis én test fortsatt bestemmer sluttida. Sjekk at alle planlagte tester og steder dekkes nøyaktig én gang før omkjøring. Sammenlign p90 for veggtid og summen av jobbminutter hver for seg. Målet er kortere ventetid.

## Saksstatus og avgrensning 26.12

- [#702](https://github.com/Grubleriet-AS/FishyBusiness-/issues/702) og [#366](https://github.com/Grubleriet-AS/FishyBusiness-/issues/366) står åpne selv om #885 og #884 er flettet. #405 er delvis gjennomført og fortsatt åpen. #362, #365, #377 og #378 står også åpne.
- #401–#403 er åpne. [Marius målte](https://github.com/Grubleriet-AS/FishyBusiness-/issues/343#issuecomment-7479319811) 66,7 % linjedekning i kjernen på `a7ed626`. Mål på nytt når porten innføres og la grensen bare gå opp. #404 (egen runner), #703 (isolerte nettleserkontekster) og #704 (`sea3d`) er åpne.
- Ingen av forslagene fjerner enhetstester fra utrullingen, senker terskler eller kjører 3D sjeldnere. Endringer i sperrene må avklares med Jonas.

## Slik kan tallene kontrolleres

Kjør på arbeidsgrenen `ccr-5e1ba2f4-pusvyd` med tilgang til Actions. Rapporten skrives til skjermen.

```sh
python3 tools/ci/actionstid.py --for 2026-11-27..2026-12-11 --etter 2026-12-12..2026-12-25
```

Førkolonnen er hentet fra #885. For begge etterperiodene ble jobbene, stegene og resultatfilene lest fra Actions og behandlet med `actionstid.py` lokalt. Åttedøgnstallene stemte med #885. Jobbminutter er varighet rundet opp per jobb. Stegtid måler faktisk tid i steget. Veggtid inkluderer venting. Fakturaen er ikke lest. Utrulling og gjentatte starter er egne opptellinger. For gjentakelser er `pull_request_target` gruppert på gren og `head_sha`, sortert etter opprettelsestid og kjørings-ID. Alle etter den første i hver gruppe er telt.

[Natta 26.12](https://github.com/Grubleriet-AS/FishyBusiness-/actions/runs/51914517841) ligger utenfor vinduet. Den tok 387 jobbminutter, hvorav 16,9 minutter til omkjøring. Alle 287 planlagte tester fikk svar, med 21 `FEIL` og 6 `LES`.

## Historisk grunnlag fra 5.12

De fire største arbeidsflytene sto for 97 % av den registrerte veggtida. Dette utvalget omfatter også utrulling og migreringer og kan ikke sammenlignes direkte med jobbminuttene over.

Det første uttrekket omfattet 1 000 kjøringer 12.11–04.12.2026. Tabellen viser veggtid og eksempler på enkeltkjøringer.

| Workflow | Kjøringer | Minutter (veggtid) | Hva én kjøring koster |
|---|---|---|---|
| Automatisk retting | 370 (266 hoppet over, 38 startup_failure, ~66 ekte) | 3 836 | 13 jobber, 54 jobbminutter |
| Regresjonen | 24 | 3 277 | 8 jobber, 403 jobbminutter |
| Appen på Hetzner | 298 | 2 184 | ~7 min, 5 av dem enhetstestene |
| Migreringer | 122 | 676 | |
| Resten (kart, data, slipp, dependabot) | 186 | 367 | |

Det opprinnelige anslaget på rundt 9 000 jobbminutter for Regresjonen bygde på én eksempelkjøring.

I `tests/historikk.tsv` lå det 7 352 kjøringer av 303 tester.

| | Antall | Sum av medianene, én etter én |
|---|---|---|
| Uten 3D (`lite`) | 230 | 4,8 t |
| Med 3D | 73 | 15 t |

Medianen var 26 s. De 10 % tregeste tok over 700 s. Av 303 tester hadde 175 vært både røde og grønne.
