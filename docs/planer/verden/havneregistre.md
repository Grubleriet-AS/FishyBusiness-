# Fiskehavner og landinger per land: åpne registre

Undersøkelse 29.12.2026 til planen `docs/planer/verden.md`: hvor ekte havner, mottak og fangsttall kan hentes i hvert land, og om vi har lov til å bruke dem. Laget av en forskningsagent. **Lisensen til en kilde leses én gang til, i originalen, før den tas inn i spillet.** Den britiske fila har jeg åpnet og regnet på selv (`skottland.md`).

**Kort svar**
- Ett datasett dekker det meste av Europa: EMODnets utgave av EUMOFAs førstehåndssalg. Det har sted, koordinater, art, måned, kilo og verdi, og lisensen er CC BY 4.0.
- Utenfor det er Storbritannia, Island, Argentina, Sør-Korea og Japan best.
- For Afrika, Sør- og Sørøst-Asia, Oseania og det meste av Latin-Amerika fant jeg ingen åpne registre med landinger per havn.

«Lest» betyr at jeg hentet siden, fila eller API-et selv. «Ikke lest» betyr søketreff eller at siden ikke lot seg åpne. Søkene er gjort 29.12.2026.

## Tabellen

### Hele EU og globalt

| Land | Register | Antall steder | Koordinater | Landinger per havn | Lisens | Kommersiell bruk | Lest og URL |
|---|---|---|---|---|---|---|---|
| EU, UK m.fl. (20 land i beskrivelsen) | EMODnet Human Activities: EUMOFA Monthly first sales (2009 til jan. 2025, zip og WFS) | Se tabellen under | Ja (WGS84) | Ja: art, måned, kg, verdi. Dette er **førstehåndssalg**, ikke alle landinger | CC BY 4.0 | Ja | Lest, data prøvd: https://emodnet.ec.europa.eu/geonetwork/srv/api/records/ff5f738f-94ee-4704-94c2-7c951c931973 |
| EU | EUMOFA selv | – | – | – | CC BY 4.0 for EU-eid innhold | Ja | Vilkårene lest: https://www.eumofa.eu/legal-notice |
| EU | EMODnet Main Ports | 946 havner | Ja | Nei (gods og passasjerer) | CC BY 4.0 | Ja | Lest: https://emodnet.ec.europa.eu/geonetwork/srv/api/records/379d0425-8924-4a41-a088-1a002d2ea748 |
| EU | Flåteregisteret | ? | ? | Nei | Ikke funnet | Uklart | Ikke lest (404) |
| Globalt | World Port Index (NGA) | 3 809. Bare **25** har bruk «Fishing», 3 472 er «Unknown» | Ja | Nei | Ikke funnet hos NGA, bare «public domain» i en andrehåndskatalog | Uklart | CSV-en lest: https://msi.nga.mil/Publications/WPI (portalen er nede for vedlikehold) |
| Globalt | Global Fishing Watch, ankerplasser | Over 100 000 (søketreff) | Ja | Nei | CC BY-NC 4.0 for nettsted og tjenester. Ingen egen lisens funnet for ankerplassfila | **Nei** | Vilkårene lest: https://globalfishingwatch.org/terms-of-use/ |
| Globalt | OpenStreetMap | `seamark:harbour:category=fishing` 1 167, `harbour:category=fishing` 75, `industrial=fish_processing` 61, `industrial=shipyard` 1 302, `shop=fishing` 7 716 | Ja | Nei | ODbL | Ja, men med **delingsplikt** for avledede databaser | Lest: https://www.openstreetmap.org/copyright og taginfo |
| Globalt | Wikidata | Ikke avklart (spørringen for fiskehavn tidsavbrøt) | Delvis | Nei | CC0 | Ja | Lisensen lest: https://www.wikidata.org/wiki/Wikidata:Licensing |
| Globalt | IFREMER, verdens sjøhavner 2021 | 13 709 i 187 land | Ikke sjekket | Nei | «License Not Specified» | Uklart | Lest: https://www.data.gouv.fr/datasets/liste-mondiale-des-ports-maritimes-version-2021 |

**EMODnet: steder og arter/varegrupper med salg i juni 2024** (min telling fra WFS; samleposter «hele landet» er regnet med)

| Land | Steder | Arter | Merknad |
|---|---|---|---|
| Storbritannia | 231 | 48 | 363 steder i juni 2023 |
| Spania | 197 | 80 | |
| Estland | 115 | 13 | Noen «steder» er firmanavn, som må bort etter navneregelen vår |
| Tyskland | 112 | 29 | 60 i juni 2023; små mengder |
| Italia | 107 | 53 | |
| Frankrike | 96 | 84 | Lanildut er «størst» bare på tang og tare (10 320 t). Må filtreres |
| Polen | 34 | 12 | |
| Irland | 28 | 32 | 883 av 3 102 t mangler sted |
| Portugal | 23 | 67 | 1 500 t står på flyplassen på Corvo, altså feil stedskode |
| Bulgaria / Kypros / Latvia | 16 / 15 / 11 | 4 / 29 / 11 | |
| Nederland | 9 | 39 | |
| Finland / Litauen / Belgia | 5 / 4 / 3 | 3 / 12 / 47 | |
| Sverige | 3 | 44 | 16 115 av ca. 16 330 t mangler sted |
| Danmark, Island, Norge | 1 hver | – | Bare landstotal |
| Hellas | 1 (juni 2023), ingen i juni 2024 | 18 | |
| Kroatia | Ikke med | – | |

### Europa, nasjonalt

| Land | Register | Antall steder | Koordinater | Landinger per havn | Lisens | Kommersiell bruk | Lest og URL |
|---|---|---|---|---|---|---|---|
| Storbritannia | MMO, datasettet til UK Sea Fisheries 2025 (ODS, 1,15 mill. rader, 2021–25) | 657 landingshavner, 556 i UK | Nei (kobles mot EMODnet) | **Ja: art (233), måned, redskap, båtlengde, tonn, verdi** | OGL v3.0 | Ja | Lest og talt: https://www.gov.uk/government/statistics/uk-sea-fisheries-annual-statistics-report-2025 |
| Island | Hagstofa, SJA01101 (PxWeb-API) | 65 islandske havner | Nei | **Ja: 39 arter/grupper, måned, 2010 til nov. 2026** | CC BY 4.0 | Ja | Lest: https://px.hagstofa.is/pxis/pxweb/is/Atvinnuvegir/Atvinnuvegir__sjavarutvegur__aflatolur__afli_manudir og https://statice.is/publications/open-data-access/ |
| Island | Fiskistofa, webtjenester | – | – | Ja, per landing | Videreformidling til tredjepart **forbudt** uten samtykke | **Nei** | Lest: https://island.is/s/fiskistofa/vefthjonustur-fiskistofu |
| Grønland | Statbank, FIX012 | 16 distrikter | Nei | Per distrikt, ikke havn: 24 arter, måned, 2012–2026 | Ikke funnet | Uklart | Data lest: https://bank.stat.gl/api/v1/en/Greenland/FI/FI10/FIX012.px |
| Færøyene | Hagstova | – | – | Søket viser art, område og redskap, ikke havn | Ikke funnet | Uklart | Ikke lest (403): https://statbank.hagstova.fo |
| Danmark | Danmarks Statistik, FISK2 | ? | Nei | Havn × art, trolig årlig | CC BY 4.0 ifølge søketreff | Trolig ja | Ikke lest (tjeneren avviste oss): https://m.statbank.dk/TableInfo/FISK2?lang=1 |
| Sverige | HaV, månedsrapport (PDF) | 3 kyststrekninger | Nei | Nei, bare vest, sør, øst og utland | Ikke funnet | Uklart | Mars 2026 lest, via https://www.havochvatten.se/data-kartor-och-rapporter/data-och-statistik.html |
| Irland | Fishing Port (havplanen, GeoJSON/CSV) | 43 | Ja | Nei, bare type fisk | CC BY 4.0 | Ja | Lest: https://data.gov.ie/dataset/fishing-port1 |
| Irland | Fishery Harbour Centre (DAFM) | Ikke talt | Trolig (shapefil/KML) | Nei | CC BY 4.0 | Ja | Metadata lest: https://data.gov.ie/dataset/fishery-harbour-centre |
| Frankrike | FranceAgriMer, månedsserie per halle à marée | 34 (søketreff) | Nei | Per halle. Art per halle er ikke bekreftet | Licence Ouverte 2.0 | Ja (selve lisensteksten ikke lest) | Metadata lest, tallene ikke åpnet: https://www.data.gouv.fr/datasets/serie-mensuelle-halle-a-maree |
| Spania, Galicia | Pesca de Galicia | 65 lonxas (søketreff) | Nei | Ja, førstehåndssalg og priser per lonxa | Egen: gjenbruk tillatt «para usos comerciais e non comerciais» med kilde, uten å forvrenge innholdet | Ja | Lest: https://www.pescadegalicia.gal/gl/aviso-legal (eksport ikke prøvd) |
| Spania, Baskerland | Puertos pesqueros de Euskadi (GeoJSON) | Ikke talt | Ja | Nei | Ikke lest ut | Uklart | Delvis lest: https://opendata.euskadi.eus/catalogo/-/puertos-pesqueros-de-euskadi/ |
| Portugal | DGRM/INE, nominell fangst per landingshavn og art | Ikke talt | Nei | Ja, årlig | CC BY 4.0 | Ja | Metadata lest (INE-API-et ga 403): https://dados.gov.pt/en/datasets/capturas-nominais-de-pescado-t-1/ |
| Kroatia | Offisielle landingssteder, NN 115/2025 | **118** | **Ja** | Nei | «Otvorena dozvola» | Uklart (lisensteksten ikke lest) | Lest og talt: https://narodne-novine.nn.hr/clanci/sluzbeni/2025_08_115_1670.html |
| Tyrkia | Landingssteder for båter på 12 m og over (PDF, 2025) | ? | Ikke sett | Nei | Ikke funnet | Uklart | Ikke lest (PDF-en lot seg ikke hente) |

Finland, Tyskland, Nederland, Belgia, Italia og Hellas: ingen bedre nasjonal, åpen kilde funnet enn EMODnet. Jeg søkte lite på Nederland og Belgia.

### Amerika

| Land | Register | Antall steder | Koordinater | Landinger per havn | Lisens | Kommersiell bruk | Lest og URL |
|---|---|---|---|---|---|---|---|
| Argentina | Desembarques de capturas marítimas (CSV) | 20 (2019) | **Ja, i samme fil** (mangler for noen) | **Ja: art (79 i 2019), måned, flåtetype.** Fra 1989, men stopper i nov. 2019 | CC BY 4.0 | Ja | Lest og talt: https://datos.magyp.gob.ar/dataset?q=desembarques |
| Argentina, Buenos Aires | Capturas marítimas 2020–2026 | Ikke talt | Nei | Per havn og per art i hver sin fil | CC BY 4.0 | Ja | Lest: https://catalogo.datos.gba.gob.ar/dataset/capturas-maritimas-especies |
| Canada | DFO Small Craft Harbours | **658 «core» og 185 andre fiskehavner** | Ja (kartlag) | Nei. DFOs landingsfil er bare per provins | Open Government Licence – Canada | Ja (lisensteksten ikke lest) | Lest: https://open.canada.ca/data/en/dataset/262451e7-6416-47b5-8453-f31d212ea657 |
| USA | NOAA, Fisheries of the United States 2023 | Topp 20 havner | Nei | Bare totalvekt og verdi, ikke art. Tall fra færre enn 3 rapportører holdes tilbake | «Public information … may be distributed or copied», med forbehold for merket innhold | Trolig ja | Lest: https://www.fisheries.noaa.gov/national/about-us/website-policies-and-disclaimers (FOSS ga 403) |
| Chile | SERNAPESCA, Desembarques Históricos 2000–2023 | ? | ? | **Ikke bekreftet** | Creative Commons Attribution | Ja | Metadata lest, fila sperret av en robotsjekk: https://datos.gob.cl/dataset/desembarques-historicos |
| Chile | Caletas Pesqueras Decretadas (Geoportal) | 467 (søketreff) | Trolig | Nei | CC Attribution for katalogsiden | Uklart for selve laget | Katalogen lest, laget ikke funnet |
| Mexico | CONAPESCA via datos.gob.mx | – | Nei | Månedsproduksjon per «oficina» 2006–2024 finnes ifølge et forskerprosjekt. Fant den ikke i portalen | Portalens datasett: CC BY 4.0 | Uklart | Lest: https://mex-fisheries.github.io/mex_landings |
| Mexico | Landingssteder i Baja California, Baja California Sur og Sonora | Ikke oppgitt | Ja | Nei | Ikke funnet | Uklart | Lest: https://mex-fisheries.github.io/mex_landing_sites/ |
| Peru | IMARPE, månedsrapport for kystfisket i Lima-regionen | 6 steder | Nei | Tonn per sted og tonn per art, hver for seg (PDF) | Ikke funnet | Uklart | Okt. 2026 lest (sinia.minam.gob.pe) |
| Brasil | ProPesq, São Paulo | Kystkommunene | Nei | Databanken har «Acesso Restrito» | Ikke funnet | Uklart | Lest: http://www.propesq.pesca.sp.gov.br/ |
| Uruguay | catalogodatos.gub.uy | – | – | Ingen landingsdata funnet | – | – | Katalogsøket lest |

### Asia, Afrika og Oseania

| Land | Register | Antall steder | Koordinater | Landinger per havn | Lisens | Kommersiell bruk | Lest og URL |
|---|---|---|---|---|---|---|---|
| Sør-Korea | Fiskeridepartementet, daglig auksjonssalg (CSV, oppdatert des. 2026) | Ikke talt | Nei | **Ja: auksjonshall, art, dag, vekt, pris** | «이용허락범위 제한 없음» (ingen bruksbegrensning) | Ja | Lest: https://www.data.go.kr/data/15102791/fileData.do |
| Sør-Korea | Havneområder (CSV) | Ikke talt | Ja, men bare havne-ID og ikke navn | Nei | Ingen bruksbegrensning | Ja | Lest: https://www.data.go.kr/data/15147526/fileData.do |
| Sør-Korea | Havneområder på land (15161726) | – | Ja | Nei | KOGL type 4 | **Nei** | Ikke lest (søketreff) |
| Japan | MLIT C09, fiskehavner (2006) | Ikke talt | Ja | Nei | **非商用 (ikke-kommersiell)** | **Nei** | Lest: https://nlftp.mlit.go.jp/ksj/gml/datalist/KsjTmplt-C09.html |
| Japan | 水産物流通調査 (e-Stat, 566 filer, oppdatert juli 2026) | Hovedhavnene. Eldre utgave (2015): 210 havner | Nei | **Ja: månedlig landet mengde og pris per hovedhavn.** 2015-tabellen har havn × art | e-Stats vilkår, forenlig med CC BY 4.0 | Ja, uttrykkelig | Oversikt og vilkår lest, filene ikke åpnet: https://www.e-stat.go.jp/stat-search/files?toukei=00502005 og https://www.e-stat.go.jp/en/terms-of-use |
| Taiwan | 漁港區域電子圖資 (KML/SHP) | **221** | Ja (områder) | Nei | Open Government Data License 1.0 | Ja («any purpose … products or services») | Lest: https://data.gov.tw/dataset/174140 |
| Taiwan | Fiskemarkedene, daglig per art | 25 (søketreff) | Nei | Per marked, også forbrukermarkeder i byene, altså ikke landing | Trolig samme | Trolig ja | API lest, lisensen for settet ikke lest |
| India | CMFRI, GIS-liste over landingssteder | 1 278 (søketreff) | Ja | Nei | Arkivets standard: CC BY-NC-ND 4.0 | **Nei** | Vilkårene lest: https://eprints.cmfri.org.in/policies.html |
| Indonesia | BPS, Statistics of Fishing Port | 524 (søketreff) | Ikke funnet | Ikke bekreftet | Ikke funnet | Uklart | Ikke lest (403) |
| Malaysia | DOSM, fish landings | – | Nei | Bare per delstat | Ikke lest | Uklart | Ikke lest (403) |
| Filippinene | PFDA/PSA | – | Nei | Tall per havn i pressen | Ikke funnet | Uklart | Ikke lest |
| Marokko | data.gov.ma, «Production halieutique» | – | Nei | Nasjonal serie 2015–2022. ONP rapporterer per havn, men bare sett i pressen | ODbL | Ja, med delingsplikt | Metadata lest |
| Sør-Afrika | De 12 fiskehavnene i Western Cape | 12 | Nei | Nei | – | – | Lest: https://www.gov.za/news/media-statements/forestry-fisheries-and-environment-releases-september-2025-update |

## Vurdering

**Gode nok til å ligne Norge (14 land, fordelt på hvor mye som mangler)**
1. **Klare nå, med koordinater, art og måned:** Storbritannia, Spania, Italia, Frankrike, Portugal, Nederland, Belgia, Polen, Estland, Tyskland og Argentina. Argentina har bare tall til 2019, som holder til arter og sesong.
2. **Tallene er gode, men koordinatene må legges til:** Island (65 havner, lett jobb), Sør-Korea og Japan. For Japan har jeg ikke sett inni de nye filene.
- **Danmark** er trolig nummer 15, men er ikke lest.
- **Latvia, Bulgaria og Kypros** er brukbare, men små.

**Begrensninger mot Norge**
- EMODnet er salg, ikke landing. Fisk som går utenom auksjon eller førstehåndssalg, kan mangle.
- Jeg fant ikke noe åpent mottaks- eller kjøperregister som ligner Fiskeridirektoratets i andre land.

**Bare steder:** Canada (best), Taiwan, Kroatia og Irland. Mexico (tre delstater) og Baskerland har uklar lisens.

**Tall, men ikke per havn og art:** USA (topp 20), Grønland (distrikter), Sverige og Finland (nesten uten steder). Chile kan flyttes opp hvis fila har havn.

**Ingen åpen kilde funnet:** Færøyene per havn, Hellas, Tyrkia, Peru, Brasil, Uruguay, Marokko per havn, Mauritania, Senegal, Ghana, Namibia, Sør-Afrika, Mosambik, Madagaskar, Kenya, Tanzania, Oman, Iran, Pakistan, India, Sri Lanka, Bangladesh, Thailand, Vietnam, Malaysia, Indonesia, Filippinene, Kina, Australia og New Zealand. For mange av disse er grunnlaget bare ett søk, ofte felles for flere land. Les det som «ikke funnet», ikke «finnes ikke».

**Anbefaling**
- Start med EMODnet-fila og MMO-fila. De gir flest land for minst arbeid.
- Bruk Overture, som vi alt har, til steder der register mangler.
- Vask EMODnet først: fjern samlepostene, tang og tare, firmanavn og feilkodede steder.

## Det jeg ikke fikk avklart
- **Chile:** om desembarque-fila har havn eller caleta. Den må lastes ned i en vanlig nettleser.
- **Danmark:** FISK2 og lisensen må åpnes fra et annet nett.
- **Japan:** om de nye månedsfilene er per art, og hvor koordinatene skal hentes når C09 er forbudt. Fiskeridirektoratet der har en havneliste som PDF per prefektur, men jeg åpnet ikke PDF-ene.
- **Sør-Korea:** hvilken havne-ID som hører til hvilket navn.
- **OpenStreetMap:** om delingsplikten i ODbL er akseptabel for spillet. Det er et juridisk valg.
- **Lisenstekster ikke lest:** Kroatias «Otvorena dozvola», Open Government Licence – Canada, Licence Ouverte 2.0, World Port Index og Grønlands statistikkbank.
- **UK-kvalitet:** MMO har publisert at statistikken har mistet merket «Accredited Official Statistics». Jeg leste ikke begrunnelsen.
- **Ikke undersøkt:** Nigeria ble ikke søkt på. Stillehavsøyene (pacificdata.org ga 403) og Russland ble så vidt berørt.
