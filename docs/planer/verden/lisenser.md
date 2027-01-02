# Lisensene til dataene (VK1, 29.12.2026)

Til planen `docs/planer/verden.md`. «Lest» betyr at vilkårene er åpnet i originalen 29.12.2026 og at sitatet er hentet derfra. «Ikke lest» betyr at siden ikke lot seg åpne herfra; kilden skal ikke brukes før det er gjort.

## Det spillet alt bruker, og det Skottland trenger

| Kilde | Brukes til | Vilkårene, sitert | Kan vi bruke det i et spill som selger noe? | Det vi må vise | Status |
|---|---|---|---|---|---|
| OpenStreetMap gjennom Overture: land, vei, vann, bygg (tema `base`, `transportation`, `buildings`) | Kysten, kaiene, husene, veiene | ODbL 1.0, punkt 4.3: «if you Publicly Use a Produced Work, You must include a notice associated with the Produced Work» ([teksten](https://opendatacommons.org/licenses/odbl/1-0/)) | Ja. Den avledede databasen må ligge åpent under samme lisens; det gjør `kart-N` og `overture-N` | © OpenStreetMap contributors, ODbL | lest |
| Overture `places` | Steder å lete etter mottak, butikk og verft | CDLA Permissive 2.0: «A Data Recipient may use, modify, and share the Data» ([teksten](https://cdla.dev/permissive-2-0/)), noe Apache 2.0 og CC0 ([liste](https://docs.overturemaps.org/attribution/)) | Ja. Navnene er ekte firmaer og brukes ikke i spillet | Lisensteksten følger dataene når de deles | lest |
| ERA5 (Copernicus) | Klimaet: luft, nedbør, vind, skyer | «any purpose in so far as it is lawful» ([rev. 12](https://cds.climate.copernicus.eu/licences/licence-to-use-copernicus-products)) | Ja | «Contains modified Copernicus Climate Change Service information [år]», og at EU-kommisjonen og ECMWF ikke er ansvarlige | lest |
| Open-Meteos åpne kopi av ERA5 på AWS | Der `tools/climate/fetch.py` leser ERA5 | CC BY 4.0 ([registeret](https://registry.opendata.aws/open-meteo/)) | Ja | Open-Meteo | lest |
| **Open-Meteos gratistjeneste (API-et)** | Der klimaet ble hentet før VK1 | «You may only use the free API services for non-commercial purposes» ([vilkår](https://open-meteo.com/en/terms)) | **Nei.** Brukes ikke lenger | – | lest |
| NOAA OISST | Sjøtemperaturen | «open to the public and can be used as desired» ([registeret](https://registry.opendata.aws/noaa-cdr-oceanic/)) | Ja | NOAA | lest |
| GEBCO | Havbunnen i de åpne havene og rundt Svalbard | «placed in the public domain», «Commercially exploit The GEBCO Grid» ([vilkår](https://www.gebco.net/data-products/gridded-bathymetry/terms-of-use)) | Ja, ikke til navigasjon | «GEBCO Compilation Group (2025) GEBCO 2025 Grid (doi:…)» | lest |
| EMODnet Bathymetry, havbunnsmodellen | Dybden der Skottland ikke har sjømålinger | «Creative Commons Attribution 4.0 International», «DO NOT USE FOR NAVIGATION» (metadataposten `cf51df64` hos sextant.ifremer.fr) | Ja | EMODnet Bathymetry Consortium med doi | lest |
| **Britiske sjømålinger (UKHO)** | Den gode dybden langs Skottland | Bathymetry Data Licence v1.0: «exploit the Information commercially for example, by combining it with other Information, or by including it in your own product or application» ([PDF](https://seabed.admiralty.co.uk/assets/TERMS%20OF%20USE%20Seabed%20Mapping%20Data.pdf)) | Ja, med tre ting å merke seg, se under | «Contains United Kingdom Hydrographic Office data © Crown copyright and database right.» og lenke til lisensen | lest |
| Britiske landinger (MMO) | Artene, havnene og prisene | OGL v3.0: «exploit the Information commercially and non-commercially» ([teksten](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/)) | Ja | «Contains public sector information licensed under the Open Government Licence v3.0.» | lest |
| Copernicus DEM GLO-30 | Høydene på Svalbard og Jan Mayen | Fri lisens for allmennheten; fast kreditering | Ja | «produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved» | lest |
| Terrarium (Mapzen/AWS) | Høydene ellers | Kreditering per land ([lista](https://github.com/tilezen/joerd/blob/master/docs/attribution.md)). Storbritannia: «© Environment Agency copyright and/or database right 2015. All rights reserved», utgitt under OGL v3 | Ja | Linja for hvert land vi bruker | lest |
| **Skotske laserhøyder** (Scottish Remote Sensing Portal): fase 1, 4, 5 og 6, Ytre Hebridene 2019, Orknøyene 2023, det nasjonale programmet og kysten 2025–26 | Høydene på land innen 3 km fra sjøen i Skottland | OGL v3.0, lest for hvert datasett i [portalens katalog](https://remotesensingdata.gov.scot/data) 02.01.2027 | Ja | «Crown copyright Scottish Government, SEPA and Scottish Water (2012)», «© SEPA (2019)», «Crown copyright Orkney Islands Council», «Crown copyright Scottish Government © Crown copyright and database right (2025)» | lest |
| Skotske laserhøyder, **fase 2 og 3** | Brukes ikke | OGL v3.0, men også «Fugro retain the commercial copyright» | **Uklart.** De to sier imot hverandre, og spillet selger noe | – | lest |
| Skotske laserhøyder fra Historic Environment Scotland | Brukes ikke | Flere av dem «for non-commercial purposes only» | **Nei** (2010, 2016–17 delprosjekt 4, Luing) | – | lest |
| TICON-4 | Tidevannet utenfor Norge | CC BY 4.0 ([seanoe.org](https://www.seanoe.org/data/00980/109129/)) | Ja | Kilden med doi | lisensmerket lest |
| EUMETSAT OSI SAF | Isen | CC BY 4.0: «You must include attribution to EUMETSAT OSI SAF» ([produktsiden](https://osi-saf.eumetsat.int/products/osi-450-a)) | Ja | EUMETSAT OSI SAF med doi | lest |
| Entur | Ferjene | NLOD, også «for commercial purposes» ([vilkår](https://developer.entur.org/pages-intro-setup-and-access)) | Ja | «Data made available by Entur». De ber også om logoen; den er ikke satt inn | lest |

## Tre ting i den britiske dybdelisensen

1. **Den kan sies opp.** «This licence is valid for a fixed term of twelve months from the date the Information is initially downloaded and continuing thereafter until You or the Licensor terminate the licence by giving the other six months' notice.» Lenger oppe kalles den «perpetual», så teksten er ikke helt i takt med seg selv. Skjer det, må vi bytte til EMODnet-dybden, som er grovere.
2. **Vi tar på oss å dekke tap** de får av vår bruk («You shall indemnify the Licensor …»). Det er en avtale Industrispill AS inngår, så det er Jonas som sier ja.
3. **Ingen i spillet må tro at det er et sjøkart.** Det må ikke brukes «to substitute for official navigational products». Spillets kildeside sier det alt.

Jonas godtok lisensen for Industrispill AS 29.12.2026 («Industrispill godtar den britiske dybdelisensen, så fremst det ikke kreves masse ekstra arbeid av oss»). Punkt 1 og 2 ble nevnt for ham samme dag, før han ba om jobben som henter dybdene.

Nedlastingen krever en gratis konto. Den har Jonas laget. `.github/workflows/ukdybde.yml` logger inn med den og legger målingene ut som `ukdybde-N`, med kildelinja, lenke til lisensen og «Not to be used for navigation» i teksten. Vilkårene for nettstedet deres sier ingenting om skript. Den andre lisensen deres, «Data Exploration Licence», gjelder kartdata på prøve og tillater ikke ferdige produkter; den brukes ikke.

## Ikke lest

| Kilde | Hvorfor ikke | Hva det betyr nå |
|---|---|---|
| Copernicus Marine (kystdybde fra satellitt) | Siden åpner seg ikke uten en vanlig nettleser | Brukes ikke |
| Danmarks dybdemodell | 404 | Leses før Danmark |
| Tysklands (BSH) og Irlands (INFOMAR) dybdemodeller, metadataene for selve modellen | Ikke åpnet nå | Leses før de kystene |
| Kanadas dybder (CHS NONNA) | Lest av en agent, ikke på nytt: dataene kan ikke gis videre, og lisensen kan sies opp med 15 dagers sletting | Trenger et skriftlig ja før Canada |
| Grønlands dybder (BedMachine) | Ingen lisens funnet | Uklart før Grønland |
| FishBase | 404 | Brukes ikke som kilde før det er lest |

## Funnet på veien: fire kilder manglet på kildesiden

GEBCO, Copernicus DEM, EUMETSAT OSI SAF og Entur er i bruk i spillet, og vilkårene krever at de nevnes. De sto ikke på `src/legal/kilder.html` og `sources.html`. Rettet i en egen commit på grenen (29.12.2026); den krever Jonas, som alt i `src/legal/`.
