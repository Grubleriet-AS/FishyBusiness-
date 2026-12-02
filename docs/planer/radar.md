# Radaren med en ekte funksjon (plan 01.12.2026)

Jonas 01.12.2026: «Jeg tenker vi må gi radaren en reell funksjon fortsett fra det visuelle slik at den faktisk har en oppgraderingsverdi.» Etter forslagene samme dag: «Kjør på. Det må være mulig å skru av og på radarbildet i kartplotteren da.»

Før: radaren (`radar` kuppel 35 000 kr, `radarA` åpen antenne 95 000 kr i `EQUIP`, `core/02-species-gear.js`) var bare modellen som går rundt på båten. Ingenting leste `S.equip.radar`.

## Kildene

Forskrift om forebygging av sammenstøt på sjøen (sjøveisreglene), FOR-1975-12-01-5, Lovdata, sist endret FOR-2025-06-26-1372, lest 01.12.2026:

- Regel 6 b, «Dessuten av fartøy som bruker radar:» i. «Radarutstyrets karakteristikk, effektivitet og begrensning.» iv. «Muligheten av at små fartøy, is og andre flytende gjenstander ikke kan oppdages ved radar på tilstrekkelig avstand.» vi. «Den mer nøyaktige bestemmelse av sikten som kan være mulig når radar brukes for å bestemme avstanden til fartøy eller andre gjenstander i nærheten.»
- Regel 7 b (sammendrag): radar som finnes og er i bruk, skal brukes riktig, med langdistanse-avsøking for tidlig varsel om fare for sammenstøt og radarplotting eller tilsvarende systematisk observasjon. 7 c: ingen slutninger på knappe opplysninger, særlig knappe radaropplysninger.
- Regel 19 e begynner: «Unntatt når man er kommet til at det ikke er fare for sammenstøt, skal ethvert fartøy som tilsynelatende …» (resten: forenom tvers hører tåkesignal, eller ikke kan unngå nærsituasjon, ned til minste styrefart).
- Regel 19 d: et fartøy som oppdager et annet bare ved radar, avgjør om en nærsituasjon utvikler seg og tar forholdsregler i god tid.

## Fasene

| Fase | Steg | Hva |
|---|---|---|
| R1 | 181 | Radarbildet i kartplotteren (sveip, landekko med skygge, båtekko, ettergløding, ARPA-merking), bryteren «Radar På/Av», og Autonav i tåke etter 6 b, 7 b og 19 e |
| R2 | 182 | Fugleradar: sjøfuglflokker over stimer nær overflaten (makrell, sei, sild) fra `density()`, sett 3–6 nm unna, utenfor sonarens 1,5 nm; best med åpen antenne; de samme flokkene i 3D |
| R3 | 183 | Egne bøyer med radarreflektor i radarbildet; redskap som har drevet, kan finnes |
| R4 | 184 | Byger og nedbør som ekko (`precipAt`), så en front ses komme |

## Valgene (tatt i R1, kan snus)

- **Bryteren skjuler bildet, ikke radaren.** Autonav bruker radaren også når bildet er av. Snus ved å la `radarOn()` lese `S.settings.radar`.
- **Radaren i tåke, besvart av Jonas 01.12.2026: «A: Som nå».** Målingen i R1 viste at radaren gir lite i tåke, fordi Autonav også uten radar kjenner båtene i tåka (viker tidlig, kjenner CPA). Valgt: uten radar er alt som før; radaren gir bildet, ARPA-varselet og det lille i tåke (19 e bare ved reell fare, viker på 2,4 km). Ikke valgt: B (uten radar blind i tåke, alle båter) og C (B bare der radar passer).
- **Uten radar er alt som før.** Ingen ny straff for båter uten radar (trebåten og de åpne båtene kan ikke ha kuppel). Radaren gir bare fordel.
