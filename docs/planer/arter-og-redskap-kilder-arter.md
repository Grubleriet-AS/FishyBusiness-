# Kilder: dyp, habitat og bunnkart for artene

Alt er lest 29.11.2026. «HI» = Havforskningsinstituttet (hi.no). Sitatene er hentet med `curl` fra sidene selv, ikke fra søkesammendrag, der ikke annet står.

## 0. Hva som kunne leses, og hva som var sperret

Nettverket går gjennom en proxy med tillatelsesliste. Sperrede verter svarte `CONNECT tunnel failed, response 403`.

| Svarte (200) | Sperret (403 fra proxyen) |
|---|---|
| www.hi.no | snl.no, lille.snl.no |
| kartkatalog.geonorge.no (metadata-API) | www.ngu.no, geo.ngu.no, nedlasting.ngu.no |
| nedlasting.geonorge.no (nedlasting, Atom) | www.mareano.no |
| www.fiskeridir.no, lovdata.no | artsdatabanken.no |
| www.ices.dk | kart.hi.no, maps.imr.no, www.imr.no |
| | wms.geonorge.no, openwms.statkart.no, register.geonorge.no, www.geonorge.no, www.kartverket.no |
| | miljodirektoratet.no, kart.fiskeridir.no, portal.fiskeridir.no, barentswatch.no, EMODnet, fishbase, wikipedia, web.archive.org |

Følger av dette:
- **SNL og Artsdatabanken er ikke lest.** Alle artsfakta under er fra HI. Der HI ikke sier noe, står det «ikke funnet».
- **NGU-tjenestene (WMS, OGC API, nedlasting) kunne ikke kalles.** Det som står om NGU-datasettene, er fra de offisielle metadataene i Geonorge-katalogen, ikke fra dataene selv.
- For å hente NGU-data må `geo.ngu.no` og `nedlasting.ngu.no` åpnes i miljøets nettverksinnstillinger (og `snl.no`, `artsdatabanken.no` for å fylle hullene i del 1).

---

## 1.–3. Artene

### Samletabell (bare tall med kilde)

| Art | Vanligst (m) | Kan forekomme (m) | Bunn / habitat | Bunn eller pelagisk | Kilde |
|---|---|---|---|---|---|
| Skrei | Gyting typisk 60–100; sjelden grunnere enn 50 | ikke funnet (øvre/nedre grense) | Gyter i varmt atlantisk vann under kystvannet; bunntype ikke funnet | Bunntilknyttet, men gyter «både nær bunn og så mye som 100 meter over bunn» | K1, K2 |
| Kysttorsk | Gyting i fjorder typisk 20–60; yngel 0–20 | Fra tarebeltet til Eggakanten «ned mot 500 meters dyp» | Tarebeltet, fjorder, kystnært; gyter innerst i fjordarmer, poller, våger | «I hovedsak en bunnfisk», pelagisk i perioder under beiting og gyting | K3, K4, K5 |
| Hyse | ikke funnet for voksen fisk på kysten | Oppvekst langs eggakanten ca. 200 (Nordsjøen); gyter «spredt på dypt vann» | Bunntype ikke oppgitt direkte; føden er bunndyr (børstemark, muslinger, slangestjerner), som peker mot bløtbunn (min slutning) | «Typisk bunnfisk», men «finnes også høyere opp i vannsøylen», særlig ung hyse | K6, K7 |
| Sei | ikke funnet («vanligst») | 0–300 (nordøstarktisk), 0–600 (Nordsjøen); gyting 150–300 | Strømutsatte steder: «står pelagisk der straumen konsentrerer byttedyra»; yngel i fjæra/strandsona; ungsei i de øverste lagene, eldre dypere | Begge: «både pelagisk og som botnfisk» | K8, K9 |
| Lyr | 40–100 | ikke funnet | «Kystnære habitater … med steinete havbunn» | Bentopelagisk | K10 |
| Lange | 300–400; gyting 100–300 | 60–1000 | «Hard bunn eller sandbunn med store steiner», sokkel, banker og fjorder; ungfisk grunnere og kystnært | Bunnfisk | K11 |
| Brosme | ikke funnet («vanligst») | 100–1000; gyting 100–400 | «Foretrekker steinbunn» på sokkel og skråning, også fjorder; ungfisk «ganske grunt» | Bunnlevende | K12 |
| Vanlig uer | 100–500 | ikke funnet | Sokkelen, langs kysten og «visse stader inne i fjordane»; bunntype ikke funnet | ikke oppgitt for vanlig uer | K13 |
| Snabeluer (ikke kystart) | 400–600 på skråningen; pelagisk 300–450 | Grunnere nord for Andøya | Kontinentalskråningen | Begge (næringsvandring pelagisk) | K13 |
| Kveite | Små: grunnere enn 50. Gyting 300–700 | Over 60–70 cm: «hele dybdeintervallet fra 0 til 1000 meter» | Gyter «i dype groper på fiskebankene eller i fjordene»; unge på kysten på grunt vann; bunntype ikke funnet | Bunnfisk som også tar pelagisk bytte (sild, lodde); stedbunden | K14, K15 |
| Blåkveite | 500–800 (høyeste konsentrasjoner og gyting); ungfisk 100–300 | ikke funnet | Eggakanten og dype renner; «dypere kanalene mellom bankene» | Bunnslår etter pelagisk larvefase; «migrasjoner både vertikalt og horisontalt» | K16, K17 |
| Kongekrabbe | Fisket: grunnere enn 100 i des–apr, dypere enn 100 resten av året | ca. 5–400, «avhengig av årstid» | Voksne: «vanligvis på sand- og leirebunn»; små: grunt «blant steiner, tang og tare» | Bunndyr | K18, K19 |

### Sesong og vandring (det kildene faktisk sier)

- **Skrei:** gyter mars–april, hovedfelt Lofoten/Vesterålen (K1). Dypet styres av tykkelsen på kystvannslaget: «Skrei gyter kun unntaksvis i kaldt kystvann og foretrekker varmere atlantisk vann … gyter sjeldent grunnere enn 50 meter. Skrei vil typisk gyte fra 60 til 100 meters dyp» (K2). På det toktet sto skreien «i all hovedsak 10 meter eller mindre over bunn» (K2). I Barentshavet står torsken i deler av året «mye i de frie vannmassene» (K1).
- **Kysttorsk:** ingen sesongtall for dyp funnet. Gyter «langt inne i de fleste fjordene» (K3), typisk 20–60 m (K5).
- **Hyse:** nordøstarktisk gyter om våren på vestsiden av Tromsøflaket (K6). **Sommer/vinter-dyp: ikke funnet.** I nordnorske fjorder (Kvænangen, Porsanger, Tana) var hyse den hyppigste arten i bunntrål, mest yngel og ungfisk: fjordene er oppvekstområde (K20).
- **Sei:** «Ungsei står ofte i stim i dei øvste vasslaga, medan eldre fisk går djupare» (K9). Gyter januar–mars på 150–300 m (Nordsjøen, K9). «Sei står mer pelagisk, og toktdataene indikerer at det finnes lite sei på bunnen» i fjordene i nord (K20). **Sommer i overflata som eget tall: ikke funnet.**
- **Lange:** «trolig en alders- eller størrelsesavhengig utvandring til dypere områder» (K11). Sesong: ikke funnet.
- **Kveite:** «betydelige vertikalvandringer mellom dype gyteområder om vinteren og grunnere fødeområder om sommeren» (K14). Tall for sommerdyp: ikke funnet.
- **Blåkveite:** voksen fisk blir på Eggakanten hele året (K16). Den er egentlig ikke en kystnær art; langs kysten er den aktuell bare der dypet går til flere hundre meter.
- **Kongekrabbe:** parring på grunt vann om våren, så ned på dypt vann igjen (K18). Store hanner går grunnere allerede i desember–januar (K19).
- **Døgnvandring:** ingen av kildene oppgir døgnvandring med tall for noen av artene. **Ikke funnet.**

### Påstander jeg ikke fikk bekreftet (bruk dem ikke uten ny kilde)

Disse kom fra søkesammendrag og lot seg ikke finne igjen i sidene:
- Kveite «på mudderholdig bunn, 50–500 m»: **feil tilskrevet.** Setningen står i HI-rapporten om Andfjorden, men gjelder dypvannsreke.
- Kveite gyter på bløtbunn (leire/mudder) ved 5–7 °C, og går til 600–1000 m i gytetida: ikke funnet i kildene jeg leste.
- Kongekrabbe overvintrer på 300–500 m: ikke funnet.
- Blåkveitefisket med garn og line på 600–800 m: ikke funnet (K17 sier 500–800 m om konsentrasjonene, ikke om fisket).
- Hyse på 40–300 m på flat sand-, leire- eller grusbunn: eneste treff var en kommersiell side, ikke brukt.

### Kildeliste, arter

- K1 HI, temaside skrei (oppdatert 15.08.2025): https://www.hi.no/hi/temasider/arter/torsk-nordaustarktisk-skrei
- K2 HI, toktrapport «Skreitokt nord» (publisert 23.01.2024): https://www.hi.no/hi/nettrapporter/toktrapport-2024-1
- K3 HI, kysttorsk nord for 62°N: https://www.hi.no/hi/temasider/arter/kysttorsk-nord-for-62n
- K4 HI, kysttorsk sør for 62°N: https://www.hi.no/hi/temasider/arter/kysttorsk-sor-for-62n
- K5 HI, «Marinbiologisk mangfold i Andfjorden marine verneområde» (28.09.2020): https://www.hi.no/hi/nettrapporter/rapport-fra-havforskningen-2020-30
- K6 HI, nordøstarktisk hyse: https://www.hi.no/hi/temasider/arter/hyse/nordostarktisk-hyse
- K7 HI, hyse i Nordsjøen: https://www.hi.no/hi/temasider/arter/hyse/hyse-i-nordsjoen-skagerrak-og-vest-av-skottland
- K8 HI, nordaustarktisk sei: https://www.hi.no/hi/temasider/arter/nordaustarktisk-sei
- K9 HI, sei i Nordsjøen: https://www.hi.no/hi/temasider/arter/sei-i-nordsjoen
- K10 HI, lyr: https://www.hi.no/hi/temasider/arter/lyr
- K11 HI, lange: https://www.hi.no/hi/temasider/arter/lange
- K12 HI, brosme: https://www.hi.no/hi/temasider/arter/brosme
- K13 HI, uer: https://www.hi.no/hi/temasider/arter/uer , https://www.hi.no/hi/temasider/arter/uer/vanleg-uer , https://www.hi.no/hi/temasider/arter/uer/snabeluer
- K14 HI, kveite: https://www.hi.no/hi/temasider/arter/atlantisk-kveite
- K15 HI, bestandsvurdering av kveite 2024 (27.09.2024): https://www.hi.no/hi/nettrapporter/rapport-fra-havforskningen-2024-39
- K16 HI, blåkveite: https://www.hi.no/hi/temasider/arter/nordostarktisk-blakveite
- K17 HI, Fisken og havet særnr. 1b–2009 (PDF): https://www.hi.no/resources/publikasjoner/fisken-og-havet/2009/sernr_1b.pdf
- K18 HI, kongekrabbe: https://www.hi.no/hi/temasider/arter/kongekrabbe
- K19 HI, «Kongekrabbe i norsk sone» (02.11.2026): https://www.hi.no/hi/nettrapporter/rapport-fra-havforskningen-2026-61
- K20 HI, «Kartlegging av fjordøkosystemene i Tana- og Porsangerfjorden» (27.10.2020): https://www.hi.no/hi/nettrapporter/rapport-fra-havforskningen-2020-39

---

## 4. Åpne data for bunntype og sediment

Alt under er fra metadataene i Geonorge (`https://kartkatalog.geonorge.no/api/getdata/<uuid>`), som svarte. «Dekning %» er metadatafeltet «Prosentvis dekning i forhold til datasettets utstrekning», altså andel av datasettets egen ramme (som går langt til havs), ikke andel av kystlinja.

### NGU: Bunnsedimenter (kornstørrelse), tre målestokker. Lisens NLOD 1.0.

| Datasett (uuid) | Målestokk | Dekker | Dekning % | Sist oppdatert |
|---|---|---|---|---|
| Detaljert (79f0f17d-9f62-456d-b1a9-2a8c754c51c4) | 1:10 000 (bruk 1:20 000–1:150 000) | «kun enkelte områder i norske fjorder og kystnært hav». Stedsnøkkelord: Hvaler, Oslofjorden, Nordfjord, Froan, Fosnes, Andfjorden, Vågsfjorden, Sørøysundet (og to fjorder på Svalbard) | 5 | 19.11.2026 |
| Regionalt (c6738716-1954-4f88-aa5f-1be7eef36b25) | 1:100 000 (bruk 1:100 000–1:500 000) | Nøkkelord Barentshavet, Norskehavet, Nordsjøen, Skagerrak: Mareano-områdene til havs | 10 | 13.10.2026 |
| Oversikt (39c357fc-8c56-49e0-a6ba-3e434d62a585) | 1:1 000 000 (bruk 1:2 000 000–1:10 000 000) | Havområdene, satt sammen av eldre prosjekter | 30 | 19.11.2026 |

- Innhold: kornstørrelse i de øverste 0–10 cm av bunnen, vektor (flater), tolket fra dybde, reflektivitet, seismikk, video og prøver.
- **Klassene:** tegnereglene ligger på `register.geonorge.no/tegneregler/bunnsedimenter-kornstørrelse`, som var sperret. **Ikke lest.** Fra hukommelsen (ikke verifisert) er det en Folk-lignende rekke fra leire/slam over sandholdig slam, sand, grusholdig sand, grus, stein og blokk til «tynt eller usammenhengende dekke over berggrunn» og bart fjell. Må bekreftes før klassene brukes i kode.
- Henting: WMS `https://geo.ngu.no/mapserver/MarinBunnsedimenterWMS?SERVICE=WMS&REQUEST=GetCapabilities`; OGC API Features `https://geo.ngu.no/api/features/bunnsedimentkornstorrelse` (GeoJSON); nedlasting FGDB/GML/SOSI via `https://nedlasting.ngu.no/api/capabilities/` og `https://geo.ngu.no/download/order?dataset=700` (detaljert), `701` (regionalt), `702` (oversikt).
- **Faktisk kall:** `curl` mot WMS GetCapabilities ga `CONNECT tunnel failed, response 403`. Tjenesten ble altså ikke nådd; om den svarer, vet jeg ikke.

### NGU: Marine grunnkart WMS (5f219fd8-abee-4947-9983-8a764ac89fab). NLOD.
Avledede tema der det er detaljkartlagt: helning, kornstørrelse, ankringsforhold, gravbarhet, bunnfellingsområder, naturtyper. Stedsnøkkelord: Oslofjorden, Hvaler, Søre Sunnmøre, Ålesund og Giske, Møre og Romsdal, Sogn og Fjordane, Fosnes, Astafjorden, Sør-Troms. Altså flekker, ikke kysten. `https://geo.ngu.no/mapserver/MarineGrunnkartWMS` (sperret, ikke prøvd med svar).

### NGU: Bunntyper fra sjømåling (f3e05c87-4f92-41ed-a1fe-dd551fd5325a). NLOD.
Over 62 000 **punkter** fra fjorder og kystnære områder, samlet av Kartverket med fettlodd under sjømålingen. Gir «indikasjon om hvilken bunntype man kan forvente». Metadataene advarer: stedfesting og geologisk innhold «kan være noe usikker», og dataene er gamle (fullført, oppdatert 2017). Rammen går bare til 23,5°Ø, så Øst-Finnmark ser ut til å mangle (ikke bekreftet mot dataene). Nedlasting FGDB/SOSI/Shape: `http://geo.ngu.no/download/order?dataset=709`. Dette er det eneste datasettet jeg fant som er spredt langs hele kysten, men det er punkter, ikke flater.

### NGU: Relativ bunnhardhet, åpne data (0c2af0d4-c954-4dce-a012-0365f539e6d4). NLOD.
Raster av reflektivitet (hard mot bløt bunn). Rammen starter ved 67°N. Viktig begrensning i metadataene: «I kystsonen er data med oppløsning bedre enn 50 m mellom hvert punkt klassifisert som konfidensielle» (sikkerhetsloven). Distribusjon: «Ingen online tilgang».

### NGU: Marine sedimentasjonsmiljø, regional (7ddb1b9d-08f5-41d0-9d73-48a98d961a2e), Marine landskap (9db56b4f-474a-4e79-bd87-a2f0e4e4728e). NLOD.
Mareano-produkter for havområdene. Marine landskap er landsdekkende (1:2 000 000, fra 50 m batymetri), men sier landskapsform, ikke bunntype.

### HI (Marine grunnkart i kystsonen). CC BY 4.0.
- NiN grunntyper av saltvannssjøbunn, predikert (e43e9a94-f1db-4629-8de5-908f0aaf7087): bare pilotområdene Stavanger, Giske og Ålesund. Nedlasting via Geonorge.
- Naturtyper etter NiN marine bunnsystemer 1:20 000 (7b068e5d-f146-49ef-a51b-504f18e2ac5a): bare Sunnhordland.
- Tarebiomasse, predikert (ca609468-924b-40e2-a279-10a551964df9): pilotområde, «Ingen online tilgang».
- **Faktisk kall som svarte:** `https://nedlasting.geonorge.no/api/capabilities/e43e9a94-f1db-4629-8de5-908f0aaf7087` ga 200 med JSON, og Atom-feeden `https://nedlasting.geonorge.no/geonorge/ATOM-feeds/SaltvannssjobunntyperPredikert_AtomFeedGML.xml` ga 200 med lenker til landsfiler (GML, EPSG:25833).

### Miljødirektoratet: Marine naturtyper (HB19) (e4f40b02-7a32-4163-87af-d4121de48e6d). NLOD 2.0.
Naturtypelokaliteter langs fastlandskysten (1:1 000–1:50 000), kartlagt sammen med Fiskeridirektoratet. Flater for utvalgte naturtyper, ikke et heldekkende bunnkart. Hvilke naturtyper (f.eks. tareskog) som ligger i datasettet, fikk jeg ikke lest: nedlastingen ligger på sperrede verter.

### Kartverket. CC BY 4.0.
- Sjøkart – Dybdedata (2751aacf-5472-4850-a208-3532a51c529a): hele kysten, dybdepunkter med 50 m avstand (graderingsregimet), koter 2, 5, 10, 15, 20, 30, 40, 50, 100 … Nedlasting via `https://nedlasting.geonorge.no/api/capabilities/2751aacf-5472-4850-a208-3532a51c529a` (**svarte 200**). Dette er dybde, ikke bunntype.
- Dybdedata – terrengmodeller 50 m innenfor territorialgrensa, 25 m og 5 m utenfor (39e022aa-c352-4351-b172-b980b03c578c m.fl.).
- Om de elektroniske sjøkartdataene (0d05dc08-6da5-4d84-b31f-db3114c475f6) har bunntypesymboler som kan hentes fritt: **ikke undersøkt**.

### Mareano
mareano.no var sperret. Mareanos sedimentkart er de samme NGU-datasettene som over (regionalt og oversikt). Programmet kartlegger havområdene, ikke fjorder og skjærgård, jf. Kartverkets beskrivelse: «havområdene utenfor Møre og Romsdal, Trøndelag, Nordland, Troms, Finnmark, Barentshavet øst».

---

## 5. Vurdering av dekningen

**Ikke god nok for hele kysten som flatekart.** Sedimentkart i flater finnes til havs (Mareano, fra Møre og nordover) og i et titalls detaljkartlagte fjord- og kystområder. For størstedelen av kystsonen fra Lindesnes til Varanger, der et kystfiskespill foregår, finnes det ikke åpent, heldekkende bunntypekart. Hvor stor andel av kystlinja som er dekket, klarte jeg ikke å fastslå i tall: dekningskartene ligger på sperrede verter, og metadataprosenten (5 % for detaljert) er regnet mot en ramme som går til Svalbard.

Tre veier videre, i den rekkefølgen jeg ville prøvd dem:
1. **Utled bunntype fra dybdedataene spillet alt har** (helning og ruhet fra Kartverkets 50 m-data: bratt og kupert = hard bunn, flate bassenger = bløtbunn). Dekker hele kysten likt. Dette er en modell, ikke en måling, og bør sies slik.
2. **Kalibrer modellen mot NGU-flatene** der de finnes (detaljert og Marine grunnkart), og mot «Bunntyper fra sjømåling»-punktene langs resten. Krever at NGU-vertene åpnes.
3. **Bruk NGU-flatene direkte** bare i de kartlagte områdene. Gir ulik behandling langs kysten og strider mot regelen om at alt gjelder hele landet.

Usikkert og verdt å sjekke når vertene er åpnet: de faktiske klassene i kornstørrelsesdataene, om «Bunntyper fra sjømåling» dekker Øst-Finnmark, og om NGU-tjenestene svarer.
