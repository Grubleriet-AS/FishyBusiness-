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

Hver båt er kjørt en uke per rute i Node med spillets egen dagsplan (samme mannskap og redskap som båten tar, to frø der det ikke står noe annet). Tallene er kroner per døgn etter diesel, is, agn, hyre og avgifter.

| Art og sted | Den nye båten | Båtene rundt i pris |
|---|---|---|
| Hummer | teinekatamaranen 691 | hurtigsjarken 109 |
| Taskekrabbe, Rørvik | teinekatamaranen 1 025 | hurtigsjarken −12 |
| Sjøkreps, snitt av Ålesund, Fosnavåg, Averøy, Smøla og Kvitsøy i september (ett frø) | teinekatamaranen 345 | hurtigsjarken −174 |
| Kongekrabbe | teinekatamaranen 12 774 | hurtigsjarken 11 622 |
| Makrell, Egersund i august (tre frø) | juksebåten 29 083 | havsjarken 25 919, plastsjarken 22 350, hurtigsjarken 22 105 |
| Juksa etter torsk og sei, snitt av seks ruter (ett frø) | juksebåten 40 169 | havsjarken 35 204, plastsjarken 33 041 |
| Breiflabb, Bodø i september | garnsjarken 3 757 | havsjarken 2 670, hurtigsjarken 1 974 |
| Breiflabb, Rørvik | garnsjarken 3 213 | havsjarken 2 050, hurtigsjarken 554 |
| Blåkveite, Andenes | garnsjarken 20 462 | havsjarken 17 710, hurtigsjarken 26 893 |

**Veien til havflåten er ikke kortere.** Den raskeste stigen fra start (kjøpene i beste rekkefølge, 70 % av prisen tilbake ved salg, 20 % egenkapital per kjøp, og hver båt regnet med det beste som er målt for den: havsjarken 45 300 om dagen, juksebåten 44 614, garnsjarken 30 500, teinekatamaranen 28 338) er snekke, havsjark og så spare: 85 døgn til 3 mill. (egenkapital til kystbåten med kvote) og 284 døgn til 12 mill. (egenkapital til snøkrabbebåten). Med hver av de tre båtene og med alle er tallene de samme, +0,0 %: ingen av dem er bedre å spare med enn havsjarken til 1,15 mill. Det holder også om juksebåten tjener 48 000 om dagen.

Teinekatamaranen fikk én køye til slutt (regelen i `vesseltest`: en båt med styrhus har køye). Målt med og uten på seks ruter: kongekrabbe i Honningsvåg 18 623 mot 21 650, taskekrabbe 151 mot 138, hummer 495 mot 812, altså ikke mer inntekt med køya enn uten (to frø, forskjellen er mindre enn mellom frøene for krabben). Døgndrift krever to køyer.

Skalldyr unntatt kongekrabbe gir lite for alle båtene i spillet, også for denne: fra noen hundrelapper til tusen kroner døgnet med tolv teiner. Katamaranen lever av kongekrabben i nord og av juksa, line og garn ved siden av.

**Det som ble endret underveis:**

- Juksebåten hadde fire maskiner, to køyer og 4 000 kg i første utgave, og var dårligere enn havsjarken på makrell (21 780 mot 25 209): rommet ble fullt på de gode dagene, og hun gikk én tur om dagen fordi døgndrift krever fire om bord (`plan2WatchWhy`). Nå har hun seks maskiner, fire køyer og 5 000 kg. En ekte 31-foting har femten kar på 380 l (5,7 m³) i rommet; kilden for køyene i en annen 31-foting sier tre, så den fjerde er en tilpasning til spillets vaktordning.
- Toppfarten hennes er satt til 26 knop, ikke 29: med alle motoroppgraderingene ble 29 til 40,5 knop, mot hurtigsjarkens 30,7. Nå 36,3.
- Garnsjarken gikk fra 2,9 til 1,65 mill.: til 2,9 var hun et dårligere kjøp enn havsjarken til alt.
- Teinekatamaranen blir stående på 12 teiner. Med 18 tjente hun 28 338 om dagen på kongekrabbe, 43 % mer enn båten til 10,5 mill.
