# Tre nye båter (steg 272, 22.12.2026)

Jonas 22.12.2026: «Du skal få i oppgave å lage flere båter til spillet det store blå. Jeg vil at du bruker ønsker fra tilbakemeldinger og discord til å velge hva slags båt du ønsker å lage. … vi kan sannsynligvis lage båter som er mer spisset inn mot spesifike arter. Jeg tenker at vi trenger 3 nye båter til å starte med.» Samme dag: «Husk at balanseringen i spillet er viktig, og at progresjonen ikke må gå for fort opp til havflåten.»

## Valget

Ønskene er lest i feedback-tabellen (numrene er id-ene der) og på Discord 22.12.2026. Det som gikk igjen:

- Flere båter i det hele tatt, og flere mellom havsjarken (1,15 mill.) og hurtigsjarken (4,9 mill.): #1684, 1665, 1601, 1485, 1348, 1289, 1161, 1075, 928, 805, 778, 348, 223.
- Båter til skalldyr og leppefisk: #1609, 868, 822, 228, 1114, 1657, 1652, 1647, 1632, 1624, 1622, 1620, 1603, 1581. Katamaran: #1161.
- En rask sjark: #1120. Makrell og sei: #1645, 1575, 1441, 1184. På Discord 20.12.: bløggekaret er fullt hele tida på hurtigsjarken.
- En sjark fra rundt 1986: #1533.

| | Båt | Type i koden | Arter | Hva som gjør den spesiell |
|---|---|---|---|---|
| 1 | Teinekatamaran, 9,2 m | `teinekat` | taskekrabbe, sjøkreps, hummer, leppefisk | to skrog og stort flatt dekk: 12 teiner om bord, dobbelt så mange som hurtigsjarken (6), én mann |
| 2 | Juksebåt, 9,6 m | `juksebat` | makrell, sei | 26 knop, seks juksamaskiner og stort bløggekar: rekker feltene langt ute og hjem igjen samme dag |
| 3 | Garnsjark fra 1986, 10,8 m | `garnsjark` | breiflabb, blåkveite | garnhaler, hekk og binge til 80 garn: dobbelt så mange garn som havsjarken |

Ikke nå: reketråler (#1455, 1031, 872, 848) og snurrevadbåt (#1565, 1553, 895, 831). Redskapene finnes ikke i spillet, og en båt uten redskapet sitt er bare et skrog.

Valgene er tatt av økta, siden Jonas overlot dem til den, og kan gjøres om: en båt tas ut av salg ved å fjerne raden i `VESSELS` før den er sluppet. Etter slippet må raden stå, fordi lagringene peker på den.

## Balansen, målt 22.12.2026

Hver båt er kjørt en uke per rute i det ferdige bygget uten 3D, med spillets egen dagsplan (samme mannskap og redskap som båten tar, to frø der det ikke står noe annet). Tallene er kroner per døgn etter diesel, is, agn, hyre og avgifter.

| Art og sted | Den nye båten | Båtene rundt i pris |
|---|---|---|
| Taskekrabbe i august og september: Rørvik, Kvitsøy, Egersund (tre frø) | teinekatamaranen 1 088, 105, 187 | hurtigsjarken 278, −223, −256 |
| Sjøkreps i september, snitt av Ålesund, Fosnavåg, Averøy, Smøla og Kvitsøy (to frø) | teinekatamaranen 639 | hurtigsjarken −271 |
| Hummer, Egersund i november (tre frø) | teinekatamaranen 820 | hurtigsjarken −20 |
| Kongekrabbe, Honningsvåg i oktober (tre frø) | teinekatamaranen 21 800 | hurtigsjarken 11 488, den nye hurtigsjarken til 10,5 mill. 19 809 (to frø) |
| Makrell, Egersund i august (tre frø) | juksebåten 29 083 | havsjarken 25 919, plastsjarken 22 350, hurtigsjarken 22 105 |
| Juksa etter torsk og sei, snitt av seks ruter (ett frø) | juksebåten 40 169 | havsjarken 35 204, plastsjarken 33 041 |
| Breiflabb, Bodø i september | garnsjarken 3 757 | havsjarken 2 670, hurtigsjarken 1 974 |
| Breiflabb, Rørvik | garnsjarken 3 213 | havsjarken 2 050, hurtigsjarken 554 |
| Blåkveite, Andenes | garnsjarken 20 462 | havsjarken 17 710, hurtigsjarken 26 893 |

**Veien til havflåten er ikke kortere.** Den raskeste stigen fra start (kjøpene i beste rekkefølge, 70 % av prisen tilbake ved salg, 20 % egenkapital per kjøp, og hver båt regnet med det beste som er målt for den: havsjarken 45 300 om dagen, juksebåten 44 614, garnsjarken 30 500, teinekatamaranen 28 338) er snekke, havsjark og så spare: 85 døgn til 3 mill. (egenkapital til kystbåten med kvote) og 284 døgn til 12 mill. (egenkapital til snøkrabbebåten). Med hver av de tre båtene og med alle er tallene de samme, +0,0 %: ingen av dem er bedre å spare med enn havsjarken til 1,15 mill. Det holder også om juksebåten tjener 48 000 om dagen.

Skalldyrradene er målt på nytt 22.12.2026 kl. 14 med den ferdige båten (femti uker, `sum` av inntekt minus utgifter delt på sju døgn). Den første utgaven av tabellen hadde bare det beste stedet for taskekrabben (Rørvik).

**Skalldyr utenom kongekrabbe gir lite for alle båtene i spillet, også for denne:** noen hundrelapper til tusen kroner døgnet med tolv teiner, og enkelte uker i minus. Katamaranen er den båten som taper minst eller tjener noe på det; pengene ligger i kongekrabben i nord, og i juksa, line og garn ved siden av. På kongekrabbe tjener hun så godt som båten til 10,5 mill., men bare der. Stigen til havflåten over er regnet med 28 338 om dagen for henne, altså mer enn hun tjener, og er like lang.

Hun fikk én køye til slutt (regelen i `vesseltest`: en båt med styrhus har køye). Målt med og uten på fire ruter ga den ikke mer inntekt; døgndrift krever to køyer.

**På telefonen:** de nye modellene har 91 799, 67 367 og 74 527 trekanter nær (dagens småbåter 55 035 til 81 616, kyst21 152 556), 40 000 på mellomavstand og under 4 000 langt unna, som de andre, og bruker de samme nivåene per enhet (`QUAL.blod`). De hentes når noen ber om dem, ikke av alle. Målt i samme scene i programvaretegning («Se båten i 3D», 412×860, 15 s hver; sier noe om forholdet mellom båtene, ikke om en telefon): havsjark (to ganger), plastsjark og hurtigsjark 747–862 ms per bilde, juksebåt 837, garnsjark 860, katamaran 944. Modellene i minnet etter start er 56,1 MB; med de tre ville det vært 71,7. Bildetakten på en ekte telefon er ikke målt, og det kreves ikke før salget (Jonas 22.12.2026, «Status» under).

**Det som ble endret underveis:**

- Juksebåten hadde fire maskiner, to køyer og 4 000 kg i første utgave, og var dårligere enn havsjarken på makrell (21 780 mot 25 209): rommet ble fullt på de gode dagene, og hun gikk én tur om dagen fordi døgndrift krever fire om bord (`plan2WatchWhy`). Nå har hun seks maskiner, fire køyer og 5 000 kg. En ekte 31-foting har femten kar på 380 l (5,7 m³) i rommet; kilden for køyene i en annen 31-foting sier tre, så den fjerde er en tilpasning til spillets vaktordning.
- Toppfarten hennes er satt til 26 knop, ikke 29: med alle motoroppgraderingene ble 29 til 40,5 knop, mot hurtigsjarkens 30,7. Nå 36,3.
- Garnsjarken gikk fra 2,9 til 1,65 mill.: til 2,9 var hun et dårligere kjøp enn havsjarken til alt.
- Teinekatamaranen blir stående på 12 teiner. Med 18 tjente hun 28 338 om dagen på kongekrabbe, 43 % mer enn båten til 10,5 mill.

## Mannskapet om bord (Jonas 22.12.2026: «Har du … tatt høyde for plassering av utstyr og hvordan mannskapet skal kunne bevege seg»)

Dekket lest av de ferdige modellene (`tests/walktest.py`): gangbart 18,5 m² på katamaranen, 10,5 på juksebåten og 19,2 på garnsjarken, og en vei til fots mellom hvert par av arbeidsplasser og rekkeplasser på samme dekk. Testen leste før reservemodellen for båtene som hentes etter oppstart (juksebåten: 15,2 m²); den venter nå på modellene. Den krevde også en plass for ising på dekk, som båtene der fisken ises i rommet ikke skal ha (`work.nopack`, steg 125d).

Mannskapet fulgt gjennom arbeidet, bilder fra start til slutt (`tests/ombord.py`, tre mann om bord):

- **Katamaranen, teiner:** skipperen kommer ut av styrhuset til haleren, teinene står stablet akterut og går over ripa. I halet står haleren ved haleren og en ved sorteringsbordet, med karene bak seg og fri vei akterut.
- **Juksebåten, juksa:** én ved hver maskin i bruk, tre om bord. Etterpå sløyer én ved bordet, bløggekaret står ved ripa ved siden av, og fisken ises i rommet gjennom luka.
- **Garnsjarken, garn:** garna står i karet i bingen akterut, den ene står ved karet, den andre ved renna, og garnet går ut over den i hekken. I halet står haleren ved haleren, plukkeren og bløggeren ved bordet og kassa i åpningen i styrbord ripe, og karet i bingen tar garnet igjen.

Ingen står i utstyret, utenfor dekket eller med en lem gjennom båten i noen av bildene. `tests/crewclip.py` prøver dem på alle arbeids- og pauseplasser: ingen lem går gjennom vegg, rekke eller utstyr på de tre.

Bildene viste to feil som er rettet. En bildepause over 0,1 s ga en sky av baugsprut mens båten lå stille (`hullMove` i `16-motion.js`; på testmaskinen i hvert bilde, og etter regnestykket også hos en spiller når spillet har hengt). Og ble båten spurt om før modellen var hentet, sto redskapen på reserveskrogets plasser (`docs/systemer/baater.md`, «En ny båttype går ut i to slipp»). Baugspruten voktes av `tests/heng3d.py` (kjørt gjennom `updateBoat`: ett bilde i sekundet, 30 bilder i sekundet og 6 m motsjø).

## Status (24.12.2026)

- **Del 1** (PR #932, 285da19a) ble sluppet til spillerne 23.12.2026 kl. 03.12: båtene ses på verftet og i 3D, og kan ikke kjøpes.
- **Codex' kontroll:** lagringen ved tilbakerulling (rettet med to slipp), en test for baugspruten (`tests/heng3d.py`), og måling på en vanlig telefon før levering. Det siste sto igjen som et nei. Jonas overstyrte det: «Drit i målingen, det går sikkert fint». Båtene er altså **ikke målt på en ekte telefon**.
- **Del 2, salget,** er bygget 23.12.2026 og flettet 24.12.2026 (PR #972), da del 1 hadde ligget ute i over et døgn. Serveren i produksjon har de tre i `broker_types` og `cheat_vt` med riktig pris (lest 24.12.2026).
- **Prøvd med en lagring:** hver av de tre kjøpt på Grimstad, Namsos og Berlevåg verft, og lagringen åpnet på nytt. Den åpnes i den nye utgaven og i del 1, dit en tilbakerulling går. I produksjonen slik den var 23.12.2026 kl. 01 (uten del 1) sa alle tre «Spillet startet ikke»: derfor to slipp.
