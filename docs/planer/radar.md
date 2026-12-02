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

## Kildene for fuglene (R2, 01.12.2026)

Hentet av en forskningsagent fra søkemotorens sammendrag; fulltekstene hos `cob.silverchair.com` og `www.mun.ca` var stengt i øktas nettverk, så tallene derfra er ikke lest i fulltekst.

- **Havsule:** 87–100 cm, vingespenn 170–180 cm, hvit med svarte vingespisser og gulbeige hode og nakke; unge gråbrune med hvite prikker til 4–5 år (en.wikipedia.org/wiki/Northern_gannet, allaboutbirds.org). Hekker på ni steder fra Runde nordover, egg i slutten av mars, ungene ut tidlig i september (snl.no/havsule, NINA oppdragsmelding 241); sprer seg vidt sørover om vinteren (Springer 10.1007/s10336-024-02192-x). Søkehøyde rundt 27 m under beiting (Cleasby et al. 2015), stup fra 11–60 m, snitt 37 m (Garthe et al. 2014, sammendraget), treff rundt 24 m/s fra 30 m (Ropert-Coudert 2004, sitert), stupet 6,3 s i snitt ved makrell (Garthe 2014), mest grunne V-stup; vingeslag rundt 3,9 i sekundet (Royal Society Interface 19:20220168, sammendraget); letter med et kort tilløp på vannet (populærkilde).
- **Krykkje:** 37–41 cm, vingespenn 91–105 cm, svarte vingespisser, gult nebb, svarte bein (marlin.ac.uk); hekker mai–juli mest i nord, overvintrer i Vest-Atlanteren (SEAPOP, munin.uit.no 10037/26904); dypper og stuper i overflata (USGS); 10,6 m/s, rundt 4 vingeslag i sekundet.
- **Terner:** makrellterne kommer i mai og drar juli–september, rødnebbterne siste halvdel av mai til august–september (snl.no); stuper fra 1–6 m og til høyst en halv meter (mass.gov, Frontiers 2021); 3 vingeslag i sekundet (Condor 50:148).
- **Måker:** gråmåke og svartbak langs hele kysten hele året (snl.no); den overvintrende silda i Troms trekker «mainly gulls» (PMC5493372); gråmåke rundt 2,5 vingeslag i sekundet (Condor 50:148); plukker i overflata og ligger på sjøen.
- **Flokkene:** flokker over tett byttedyr er små og kortvarige, 4–8 minutter i Barkley Sound (sora.unm.edu MO 39-2), over spredt byttedyr større og lengre (Hoffman et al. 1981, The Auk 98); 2–543 fugler, snitt 37, i én telling (ikke norsk). Alkefuglene driver fisken opp, krykkja følger (Camphuysen & Webb 1999).
- **Fuglemodus i radaren:** Furuno 4–6 nm i gode forhold (furuno.com); en DRS4D-NXT-radom rundt 2 nm, åpen antenne rundt 5 nm, «open arrays beat radomes» (Salt Water Sportsman); Simrad Halo20+ radom 1,5 nm på stupende havsuler; Raymarine: fugleekko kommer og går tilfeldig med korte spor (raymarine.com).
- **Ikke funnet, satt i spillet:** hvor lenge havsula ligger på sjøen etter et stup (4–12 s), tilløpets lengde (rundt 15 m), sirklingen før stupet, at en tredjedel av måkene ligger på sjøen, og norske flokkstørrelser.

## Målingen i R2 (01.–02.12.2026)

Overflatefisken (makrell, sei, sild) der en flokk står, mot tilfeldige sjøpunkter innen 9 km av Senjas seks første felt, kl. 9–14 (`tests/fugletest.py`), med flokkene bygd på det som er felles for alle (fiskemodellens felt av verdensklokka, sesongen og stedet fra sluttsedlene, kjernens land; 02.12.2026):

| Måned | Overflatefisk ved flokken mot tilfeldig | Det juksa tar | Flokker per titt innen 9 km |
|---|---|---|---|
| Juli | 35,8 mot 21,4 kg/t (1,67) | 30,9 mot 19,8 (1,56) | 0,46 |
| Januar | 312 mot 186 (1,67, silda) | 24,9 mot 28,7 (0,87: silda tar ikke juksa) | 0,60 |
| September | 48,4 mot 31,5 (1,54) | 43,1 mot 31,5 (1,37) | 0,52 |

Målet i startmeldingen, 1,5, holder. Før (01.12.2026): med `density` (som også leser spillerens egen bestand og kystpakkene som er lastet) ble det rundt 1,3, og med flokkene jevnt fordelt 1,05. Stikkprøve langs kysten 12. juli kl. 9–15: Bergen 2, Hitra 2 og Hammerfest 14 flokk-øyeblikk, alle fire artene; ingen havsule i Oslofjorden.

## R3 (steg 183, 02.12.2026)

Bøyestengene med radarreflektor i radarbildet (`radarBuoys`, `radarReflKm`: reflektoren rundt 2 m² mot båtens 10 m², rekkevidden som fjerderota, så kuppelen rundt 1,7 nm og den åpne antennen rundt 2,3 nm, mindre i grov sjø etter regel 6 b iii og iv), og redskap som slipper i været, driver i 48 spilltimer og kan finnes med radar (`gearAdrift`, `gearDriftHour`, `radarGearScan`, `gearFound`). Høstingsforskriften § 69: plikt til å sokne, melde straks om det ikke kan tas opp. Isens kutt er tapt som før (lenka på bunnen uten bøyer), besvart av Jonas 02.12.2026: «A: Tapt som før». Alt står i `docs/systemer/redskap.md`, «Redskap som driver», og `kartplotter.md`, «Radarbildet».


## Status (02.12.2026)

R1 (181), R2 (182) og R3 (183) er ferdige og på testutgaven (R3: 9ee411e, versjon adba45edcf35). Neste: R4 (184), startmeldingen i `docs/planer/start/184.md`.
