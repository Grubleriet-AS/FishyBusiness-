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
| 1 | Teinekatamaran, 9,2 m | `teinekat` | taskekrabbe, sjøkreps, hummer, leppefisk | to skrog og stort flatt dekk: dobbelt så mange teiner som hurtigsjarken, én mann |
| 2 | Juksebåt, 9,6 m | `juksebat` | makrell, sei | 29 knop og stort bløggekar: rekker feltene langt ute og hjem igjen samme dag |
| 3 | Garnsjark fra 1986, 10,7 m | `garnsjark` | breiflabb, blåkveite | garnhaler, hekk og binge til 80 garn: dobbelt så mange garn som havsjarken |

Ikke nå: reketråler (#1455, 1031, 872, 848) og snurrevadbåt (#1565, 1553, 895, 831). Redskapene finnes ikke i spillet, og en båt uten redskapet sitt er bare et skrog.

Valgene er tatt av økta, siden Jonas overlot dem til den, og kan gjøres om: en båt tas ut av salg ved å fjerne raden i `VESSELS` før den er sluppet. Etter slippet må raden stå, fordi lagringene peker på den.
