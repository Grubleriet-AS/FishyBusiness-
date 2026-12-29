# Kartdataene: hvordan de lastes i dag, og hva verden krever

Skrevet 29.12.2026 til planen `docs/planer/verden.md`. Systemdokumentet for kartet er `docs/systemer/kart-og-terreng.md`.

## Slik lastes kartet i dag

- **Rammen** er ett flatt kart (UTM sone 33) på 3 600 × 2 970 km. Den når fra Grønland til Novaja Semlja og sør til 57,5° N. Island, Færøyene, Shetland og Nord-Skottland ligger altså alt i rammen, men bare som grovt land: ingen havner, ingen bygg, ingen dybde nær land.
- **Kjernen** (`core`, rundt 4,7 MB) lastes alltid: land på 200 m, avstand til land, hvor åpent det er, og havbunnen på 1 km.
- **Detaljen** ligger i fliser på 50 × 50 km og hentes rundt båten. `sim` (land på 25 m, dybde på 50 m) må være inne før klokka går. `view`, `fin`, `dtm`, `vec` og `sjo` hentes når 3D-bildet eller sjøkartet trenger dem.
- **Hver pakke hentes én gang** og blir liggende i nettleseren (IndexedDB) under navnet sitt, som er et fingeravtrykk av innholdet. En ny utgave av spillet henter bare det som er endret.
- **Pakkene bygges i GitHub Actions** og lagres som releaser. Spillet peker på én bestemt release i `tools/map/kart-release.json`. Alt ligger på den ene serveren i Helsinki.
- **Størrelsen:** hele Norskekysten er 385–500 MB kartpakker, og 1,38 GB til for detaljkartet fra terrengmodellen. Spilleren henter bare bitene rundt båten.
- **Det norske som ligger i selve siden:** 22 datafiler på til sammen 2 MB (mottak, butikker, verft, rorbuer, regler, felt, landinger, ferjer, tidevann, klima). De lastes av alle, uansett hvor de fisker. Med flere land må de ut av siden og inn i en pakke per kyst.

**Dommen:** måten kartet lastes på, tåler verden. Flisene hentes rundt båten uansett hvor mange de er. Det som ikke tåler verden, er rammen (ett flatt kart strekker seg for mye langt fra Norge), kjernen (lastes hel), de norske filene i siden, og at én server i Helsinki skal levere til Japan.

## Hvor mye kart verden er

Målt med `tools/verden/ramme.py` på Natural Earths kystlinje:

| | Kystfliser på 50 × 50 km |
|---|---:|
| Hele verden | 13 876 |
| Uten Antarktis og nord for 72° N | 10 889 |
| Norge med Svalbard | 256 |
| Utlandet i dagens ramme (til 57,5° N) | 764, av dem Russland 324 og Grønland 166 |
| Utlandet i rammen om den vokser sør til 46,5° N | 1 027 |

- Verden er altså rundt **43 ganger Norge**. Med 2–3 MB per flis blir grunnkartet 22–33 GB, og detaljkartet på toppen ville blitt rundt 90 GB til. Det er anslag fra dagens fliser.
- **Rammen kan vokse sør til Bretagne** uten at noe i Norge flyttes. Strekket er høyst 4,2 %, mot 3,6 % på Island i dag, og spillet regner det alt med. Da er hele Storbritannia, Irland, Danmark, Sverige, Finland, Baltikum, Tyskland, Nederland, Belgia og Nord-Frankrike inne.
- **Lenger bort trengs en ny ramme.** Ved Newfoundland er strekket 28 %, ved Gloucester 47 %. 18 rammer til på samme størrelse dekker 93 % av resten, 24 dekker 98 %.

## Hvor god dybden er

Dybden avgjør om fisket blir ekte. Målt med `tools/verden/dybde.py` ni steder i Norge, der vi har fasiten (Kartverkets 50 m-modell), i sjøen innen 1 km fra land:

| Sted | GEBCO, vanlig feil (m) | EMODnet, vanlig feil (m) | Grunnere enn 10 m, men GEBCO sier over 20 m (%) | Det samme for EMODnet (%) |
|---|---:|---:|---:|---:|
| Bergen | 13,1 | 7,5 | 59 | 12 |
| Helgeland | 8,7 | 5,0 | 22 | 6 |
| Frøya | 6,8 | 3,4 | 43 | 19 |
| Stavanger | 6,1 | 2,9 | 23 | 3 |
| Senja | 4,9 | 2,4 | 13 | 1 |
| Kragerø | 4,1 | 3,6 | 32 | 12 |
| Varanger | 2,5 | 1,3 | 14 | 4 |
| Ålesund | 2,4 | 1,0 | 6 | 1 |
| Lofoten | 1,8 | 1,1 | 4 | 1 |

- **GEBCO** (450 m ruter) er det eneste som dekker hele verden. Den er for grov til å fiske og navigere etter nær land. Ved Bergen ligger over halvparten av grunnene feil.
- **EMODnet** (115 m ruter) dekker Europa og er rundt dobbelt så god.
- **Forbehold:** begge har trolig norske målinger i seg, så land med lite målinger kan være dårligere enn tabellen viser.
- Spillet bruker GEBCO 2025. GEBCO 2026 er ute.

## Hvor godt havnene er tegnet

Havnene i 3D bygges av åpne kartdata: kaier, bygg og veier. Målt med `tools/verden/havner.py` i 2 × 2 km rundt 31 havner:

![Seks havner i åpne kartdata](havner.jpg)

| Land | Havn | Kaier og brygger | Moloer | Bygg | Bygg med høyde, % | Veier |
|---|---|---:|---:|---:|---:|---:|
| NO | Husøy | 15 | 3 | 157 | 1 | 90 |
| NO | Myre | 19 | 3 | 1016 | 8 | 347 |
| NO | Egersund | 6 | 0 | 2952 | 6 | 976 |
| IS | Húsavík | 7 | 0 | 1224 | 75 | 961 |
| FO | Klaksvík | 8 | 0 | 1988 | 0 | 585 |
| UK | Peterhead | 7 | 3 | 1692 | 39 | 511 |
| UK | Newlyn | 46 | 0 | 1192 | 93 | 421 |
| IE | Killybegs | 32 | 0 | 897 | 0 | 531 |
| DK | Hanstholm | 4 | 2 | 275 | 1 | 253 |
| SE | Smögen | 17 | 0 | 1531 | 0 | 369 |
| FR | Le Guilvinec | 16 | 3 | 4754 | 20 | 1055 |
| ES | Burela | 4 | 1 | 1888 | 79 | 824 |
| PT | Peniche | 16 | 9 | 2344 | 66 | 1061 |
| IT | Mazara | 14 | 0 | 811 | 30 | 912 |
| CA | Lunenburg | 31 | 0 | 997 | 52 | 344 |
| US | Gloucester | 365 | 36 | 2884 | 90 | 1020 |
| US | Homer | 25 | 4 | 93 | 2 | 143 |
| PE | Paita | 5 | 0 | 4409 | 0 | 809 |
| CL | San Antonio | 6 | 2 | 6031 | 0 | 809 |
| MA | Essaouira | 4 | 3 | 219 | 17 | 467 |
| SN | Kayar | 0 | 0 | 4319 | 0 | 662 |
| GH | Tema | 3 | 3 | 5520 | 0 | 334 |
| ZA | Kalk Bay | 0 | 0 | 688 | 1 | 261 |
| OM | Muttrah | 5 | 1 | 1637 | 0 | 506 |
| LK | Negombo | 0 | 0 | 7058 | 0 | 446 |
| PH | General Santos | 0 | 0 | 2321 | 0 | 290 |
| VN | Vung Tau | 0 | 0 | 7407 | 0 | 1178 |
| JP | Kesennuma | 2 | 0 | 2462 | 1 | 834 |
| KR | Jumunjin | 1 | 0 | 1918 | 0 | 353 |
| NZ | Lyttelton | 113 | 8 | 2010 | 0 | 783 |
| AU | Port Lincoln | 17 | 1 | 2096 | 46 | 451 |

- **Byggene finnes overalt.** Kaiene finnes godt i USA, Storbritannia, Irland, Canada, New Zealand og deler av Frankrike, Portugal og Italia, omtrent som i Norge.
- **Kaiene mangler** i Japan, Korea, Vietnam, Filippinene, Sri Lanka og Vest-Afrika. Der må kaikanten leses ut av kystlinja, og det er en ny regel som må bygges og prøves.

## Feil og hull vi har i dag

1. **Norgeskartet kan ikke bygges på nytt fra kildene.** `tools/map/ov.py` er låst til Overture-utgaven `2026-09-23.1`, og Overture har slettet den. De tar bare vare på de to nyeste. De ferdige pakkene (`kart-31`) finnes fortsatt, så spillerne merker ingenting. Men en ny flis i Norge kan ikke lages før vi har byttet utgave, og da må kysten kontrolleres på nytt. Neste gang må vi ta vare på vårt eget uttrekk.
2. **Klimaet er hentet på et gratis-API som bare er for ikke-kommersiell bruk.** `klima.yml` bruker Open-Meteos gratis-API. Dataene er CC BY 4.0, men vilkårene for selve API-et sier at kommersielle produkter må ha betalt avtale. Vi må enten kjøpe tilgang når verden hentes, eller hente det samme (ERA5) direkte fra Copernicus. Tallene som alt ligger i spillet, er noen månedsmidler per punkt.

## Dybdekildene land for land

Dette avsnittet er en undersøkelse gjort av en forskningsagent samme dag. Jeg har ikke lest hver lisens på nytt. **Lisensen til en kilde leses én gang til, i originalen, før den tas inn i spillet.** Jeg prøvde selv å åpne Copernicus Marines lisens 29.12.2026 og fikk den ikke opp.

**Merking**
- **lest:** jeg åpnet siden eller dokumentet på adressen.
- **lest (utdrag):** hentet med et verktøy som siterer siden. Jeg så ikke hele teksten selv.
- **ikke lest:** søketreff eller hukommelse.
- At CC BY, CC0, OGL v3, Licence Ouverte 2.0 og KOGL type 1 tillater kommersiell bruk, er allment kjent. Selve lisenstekstene åpnet jeg ikke nå.
- «Ikke for navigasjon» er forkortet til **IFN**.

### Tabell

#### Verden og store regioner
| Land/region | Datasett | Oppløsning ved land (m) | Lisens | Kommersiell bruk | Nedlasting | Lest? + URL |
|---|---|---|---|---|---|---|
| Verden | GEBCO_2026 | 15 buesekunder, ca. 450 | «Public domain». Teksten sier «commercially exploit» er lov. Kilde må oppgis. IFN | **Ja** | netCDF, GeoTIFF, 8 fliser, OPeNDAP | lest: https://www.gebco.net/data-products/gridded-bathymetry/terms-of-use |
| Verden, stripe langs land | Copernicus Marine, satellittmålt kystdybde (Sentinel-2, sluppet nov. 2025) | 100. Laveste verdi i metadataene er ca. −35 m. IFN | Copernicus Marines egen lisens | **Trolig ja.** Et søketreff fra hjelpesenteret sier «for any purposes (commercial or not)». Lisenssiden lot seg ikke lese | NetCDF/Zarr, innlogging antatt, WMTS åpen | produktsiden lest: https://data.marine.copernicus.eu/product/BATHYMETRY_GLO_PHY_COASTAL_L4_MY_016_001/description. Lisensen **ikke lest**: https://marine.copernicus.eu/user-corner/service-commitments-and-licence |
| Verden, mest dypt vann | GMRT | ca. 100 der skip har målt (hukommelse) | CC BY 4.0, IFN | **Ja** | Karttjeneste, GridServer (hukommelse) | lisensen lest: https://www.gmrt.org/about/terms_of_use.php |
| Tropiske rev | Allen Coral Atlas | ca. 10 (hukommelse) | **Motstrid.** Ressurssiden: kart og dybde er CC BY 4.0. Vilkårene: «personal and non-commercial use only» | **Uklart**, be om skriftlig svar. Satellittmosaikken er CC BY-SA-NC: **ubrukelig** | Portal med konto | begge lest: https://allencoralatlas.org/resources/ og https://allencoralatlas.org/tou/ |
| Europa (36°V–43°Ø, 15–90°N) og del av Karibia (70–60°V, 11–19°N) | EMODnet DTM **2024** (nyeste på siden) | 1/16 bueminutt, ca. 115. Finere utsnitt 1/32–1/512 | CC BY 4.0, IFN. Vilkårene ber deg sjekke metadata for den enkelte dataeier | **Ja** | 59 fliser (søketreff): GeoTIFF, NetCDF, ASCII og flere. Webtjenester | lest: https://emodnet.ec.europa.eu/en/terms-use-emodnet-online-services-data-and-data-products, https://emodnet.ec.europa.eu/en/bathymetry, flisposten https://emodnet.ec.europa.eu/geonetwork/srv/api/records/27a6c086-3c26-412f-87c1-d00916c4dfee |
| Nord for 64°N | IBCAO V5.2 | 100 | Bare ansvarsfraskrivelse og IFN, ingen lisens nevnt | **Uklart** (GEBCO-vilkårene gjelder uttrykkelig bare GEBCO-rutenettet) | Fra GEBCOs side | lest: https://www.gebco.net/data-products/gridded-bathymetry-data/arctic-ocean |

#### Europa
| Land/region | Datasett | Oppløsning ved land (m) | Lisens | Kommersiell bruk | Nedlasting | Lest? + URL |
|---|---|---|---|---|---|---|
| Danmark | Danmarks Dybdemodel (DDM) 50 m | 50 | Egne vilkår: «commercial and non-commercial purposes». Synlig kreditering med dato, og vilkårene må følge med. IFN | **Ja** | Dataforsyningen, GeoTIFF | lest: https://eng.gst.dk/danish-hydrographic-office/denmark-depth-model og PDF-en med vilkår derfra |
| Sverige | Sjöfartsverkets djupdata | 2–300 | Gradert. Forsvaret vurderer all bruk, og avtale må signeres | **Nei** som åpne data. Bruk EMODnet | Bestilling | lest (utdrag): https://www.sjofartsverket.se/en/services/hydrographic-information/digital-data/hydrographic-survey-data/ |
| Finland | Traficom dybdedata | 1 (raster) | «may not be used for navigation purposes **or commercial use**» | **Nei, ubrukelig.** Eldre sider i søket sier CC BY 4.0; den nye siden går foran. Bruk EMODnet | Portal, søknad | lest: https://www.traficom.fi/en/hydrography/hydrographic-data-services/bathymetric-data |
| Østersjøen | BSBD | 500 | CC BY 3.0 «additional restrictions apply» | **Uklart**, og grovere enn EMODnet | – | posten lest: https://sextant.ifremer.fr/record/SDN_CPRD_3471_BSBD/. Vilkårssiden ga 403 |
| Island | Hafrannsóknastofnun multistråle (Jökulbanki) | 30, men banker til havs | Kilde må oppgis. Ingen lisens nevnt. IFN | **Uklart** | GeoTIFF, tekstfil | lest (utdrag): https://www.hafogvatn.is/en/research/seabed-mapping/jokulbanki |
| Færøyene | EMODnet finutsnitt (Skopunarfjørður) | ca. 5 (søketreff), ett sund | CC BY 4.0, IFN | **Ja** | zip | lest: https://emodnet.ec.europa.eu/geonetwork/srv/api/records/SDN_CPRD_3289_FO_ESTSFA_2015 |
| Grønland | BedMachine v6 (2025) | 150 (lest på v5-siden) | Krever sitering. Fant ingen lisens | **Uklart** | NSIDC | lest: https://nsidc.org/data/idbmg4/versions/6 |
| Storbritannia | UKHO sjømålinger, Marine Data Portal | Fin, per måling, med hull | OGL v3 med to tillegg: IFN og fast kreditering | **Ja** | Portal | lest i et dokument fra 2022: https://www.coretrustseal.org/wp-content/uploads/2022/07/20220706-uk-hydrographic-office_final.pdf. Portalens egen lisens ikke lest. «Data Exploration Licence» er noe annet og passer ikke |
| Irland | INFOMAR | 10 (også 25 og 100), ikke alt er målt | CC BY 4.0 | **Ja** | Portal, WMS | lest: https://data.gov.ie/en_GB/dataset/infomar-seabed-survey-bathymetry-multi-beam-and-lidar |
| Nederland | Rijkswaterstaat kust- en vaklodingen | 20 (kystsonen grunnere enn 20 m, søketreff) | CC0 1.0 | **Ja** | WMS lest, WCS/WFS søketreff | lest: https://data.overheid.nl/en/dataset/61446-bathymetrie-nederland---kust-en-vaklodingen-20-mtr |
| Belgia | Kontinentalsokkelen | 20 | Uavklart | **Uklart** | – | ikke lest |
| Tyskland | BSH dybdemodell | 50 | GeoNutzV: «without restrictions if a source note is added» | **Ja.** Modellens egne metadata er ikke lest | GeoSeaPortal | lest: https://www.bsh.de/EN/TOPICS/Geoinformation_and_Open_Data/geoinformation_and_open_data_node.html og https://www.bsh.de/EN/TOPICS/Surveying_and_cartography/Hydrographic_surveys/Results/results_node.html |
| Frankrike, Atlanterhavet og Kanalen | SHOM MNT HOMONIM | ca. 111 | Licence Ouverte 2.0. IFN (søketreff) | **Ja** | data.gouv.fr, SHOM | lest: https://www.data.gouv.fr/datasets/mnt-bathymetrique-de-facade-atlantique-projet-homonim-1. En merknad om ikke-kommersiell GEBCO inni modellen er bare et søketreff |
| Frankrike med øyer | Litto3D (Bretagne, Normandie, Nouvelle-Aquitaine, PACA, Languedoc, Korsika, Réunion, Martinique, Guadeloupe, Mayotte, St-Pierre-et-Miquelon m.fl.) | 1–5 (hukommelse), bare nær land | Licence Ouverte 2.0 | **Ja** | data.gouv.fr | lisensfeltet lest: f.eks. https://www.data.gouv.fr/datasets/litto3d-bretagne-2018-2021 |
| Spania | IHM MBAR24 | – | «únicamente para fines no comerciales» | **Nei, ubrukelig.** Bruk EMODnet | CNIG | ikke lest (PDF ga 404) |
| Portugal | IH gridmar | – | **CC BY-NC** | **Nei, ubrukelig.** Bruk EMODnet | Portal | ikke lest (verten er stengt herfra) |
| Italia, Hellas, Tyrkia | Fant ingen åpen nasjonal modell | – | – | Bruk EMODnet | – | søkte ikke egne portaler |

#### Amerika
| Land/region | Datasett | Oppløsning ved land (m) | Lisens | Kommersiell bruk | Nedlasting | Lest? + URL |
|---|---|---|---|---|---|---|
| USA, også Hawaii, Guam, Puerto Rico m.fl. | NOAA CUDEM | 1/9" (ca. 3), 1/3" (ca. 10), 3" (ca. 90) utover | «Not subject to copyright protection within the United States». IFN | **Ja** | HTTPS/S3 (bare 1/9"-settet er 176 GB) | lest: https://www.ncei.noaa.gov/metadata/geoportal/rest/metadata/item/gov.noaa.ngdc.mgg.dem:199919/html |
| USA | Coastal Relief Model | 1" (ca. 30), eldre deler 3" (ca. 90) | Ikke sett på siden | **Trolig ja** (NOAA) | NCEI | lest, uten lisens: https://www.ncei.noaa.gov/products/coastal-relief-model |
| USA | BlueTopo | Varierer | NOAAs egne data er CC0. Data fra andre har lisens per celle. IFN | **Ja**, men les lisensfeltet | S3 | lest: https://nauticalcharts.noaa.gov/data/data-licensing.html og https://www.nauticalcharts.noaa.gov/data/bluetopo_specs.html |
| Canada | CHS NONNA-10 og -100 | 10 / 100 | CHS NONNA Licence. Avledede produkter er lov med fast merknad. Men dataene «shall not be sold, licensed, leased, assigned or given to a third party», lisensen kan sies opp, og da må alt slettes innen 15 dager. IFN | **Uklart, risikabelt** | Portal med godkjenning | lest: https://api-proxy.edh-cde.dfo-mpo.gc.ca/catalogue/records/d3881c4c-650d-4070-bf9b-1e00aabf0a1d/attachments/CHS_NONNA_LICENCE-LICENCE_NONNA_DU_SHC.pdf |
| Mexico | INEGI | Fant bare 1:1 000 000 | INEGIs vilkår tillater kommersiell bruk | Ja, men ikke finere enn GEBCO | – | vilkårene lest: https://www.inegi.org.mx/inegi/terminos.html |
| Brasil | DHN (BNDO/IDEM) | Enkeltmålinger | Ingen lisens funnet | **Uklart** | Portal, e-post | ikke lest (403) |
| Chile | SHOA: ingen åpen modell funnet. Fjordkart hos MGDS | – | MGDS: **CC BY-NC-SA** | **Nei** (MGDS) | – | ikke lest |
| Peru, Argentina | Ingen åpen modell funnet | – | – | – | – | ett søk |

#### Afrika, Asia og Oseania
| Land/region | Datasett | Oppløsning ved land (m) | Lisens | Kommersiell bruk | Nedlasting | Lest? + URL |
|---|---|---|---|---|---|---|
| Marokko | EMODnet-boksen dekker | ca. 115 på papiret | CC BY 4.0 | **Ja**, men utenfor Europa kan cellene være GEBCO (min slutning) | som EMODnet | se EMODnet |
| Senegal | Boksen stopper på 15°N, like nord for Dakar | – | – | – | – | se EMODnet |
| Sør-Afrika | Ingen åpen modell funnet | – | – | – | – | ett søk |
| Japan | JODC J-EGG500 | 500 | «No reproduction or republication without written permission» | **Nei** uten tillatelse | Portal | lest: https://www.jodc.go.jp/jodcweb/JDOSS/infoJEGG.html |
| Sør-Korea | KHOA dybde for havmodeller | 150 | KOGL type 1 (kreditering), gratis | **Ja** | API med nøkkel, høyst 300 punkter per side | lest (utdrag): https://www.data.go.kr/data/15142498/openapi.do |
| Indonesia | BATNAS | 6" (ca. 185) | Ingen lisens funnet | **Uklart** | Ina-Geoportal | oppløsningen lest: https://big.go.id/en/content/produk/demnas |
| Taiwan, Filippinene, Vietnam, Thailand, India, Sri Lanka, Oman | Ingen åpen modell funnet. Filippinene ser ut til å kreve søknad (søketreff) | – | – | – | – | ett søk per land eller gruppe |
| Kina | Ikke søkt særskilt | – | – | – | – | – |
| Australia | AusBathyTopo 250 m **2026** | 250 | CC BY 4.0 | **Ja** | zip | lest: https://ecat.ga.gov.au/geonetwork/srv/api/records/7ff1f558-8ef4-427b-9696-007b76aab2c6 |
| Australia, Great Barrier Reef | AusBathyTopo 30 m | 30 | Trolig CC BY 4.0 | **Uklart** til posten er lest | zip | ikke lest (serverfeil) |
| New Zealand | LINZ Coastal Elevation (laser) | 1, ned til ca. 25 m dyp. Programmet skal dekke «up to 40%» av kysten | CC BY 4.0 | **Ja** | S3 uten konto | lest: https://registry.opendata.aws/nz-coastal/ og https://www.linz.govt.nz/products-services/data/3d-coastal-mapping/programme |
| New Zealand | NIWA 250 m | 250 | NIWA «NoNavigation-**NonCommercial**-ShareAlike» | **Nei, ubrukelig** | – | lest hos GNS: https://gis.gns.cri.nz/server/rest/services/geophysical/niwa_bathy_250m/ImageServer/info/iteminfo |
| Stillehavsøyene | Fant ingen felles modell utover satellittdybden og Allen | 100 | se over | se over | se over | se over |

### Hvor godt satellittdybden dekker (egen prøve)
Jeg hentet 32 kartfliser (ca. 150 km brede) fra Copernicus' åpne karttjeneste. Det viser hvor det finnes verdier, ikke om de er riktige.
- **Bredt belte:** sør for Dakar, Lagos, Mumbai, Sør-Vietnam, Recife, Mar del Plata, Fiji.
- **Smal stripe:** Agadir, Cape Town, Durban, Colombo, Lima, Valparaíso, Tokyo, Veracruz.
- **Nesten ingenting:** sørspissen av Taiwan, Busan, Kagoshima, Puerto Montt (fjordene i Chile), Phuket, Shanghai, Sørvest-Island.

Altså best på grunne, slake kyster og svakest ved bratte kyster og fjorder.

### Tre klasser
**A: 100 m eller finere ved land, og kommersielt brukbart**
- Hele eller det meste av kysten: Norge (dagens), Danmark, Tyskland, Nederland, USA med øyer.
- Med hull, der EMODnet fyller resten: Irland, Storbritannia, Frankrike.
- Bare der laseren har målt (opptil 40 %): New Zealand. Resten er C.
- Fin nok, men **ikke klarert**: Canada (NONNA), Great Barrier Reef (30 m), kyster nord for 64°N (IBCAO).

**B: ca. 100–250 m**
- EMODnet, ca. 115 m, altså nær A: Sverige, Finland, Island, Færøyene, Belgia, Polen, Baltikum, Spania, Portugal, Italia, Hellas, Tyrkia, resten av Middelhavet og Svartehavet, og Små-Antillene.
- På papiret, trolig mye GEBCO under: Marokko og resten av Nord-Afrika.
- Sør-Korea (150 m), Australia (250 m).
- Fin nok, men **ikke klarert**: Grønland (150 m), Indonesia (ca. 185 m).

**C: bare GEBCO (ca. 450 m), pluss 100 m satellittstripe der den finnes**
- Mexico, Brasil, Chile, Peru, Argentina, Senegal, Sør-Afrika, Japan, Kina, Taiwan, Filippinene, Vietnam, Thailand, India, Sri Lanka, Oman, Stillehavsøyene, og New Zealand utenfor laserområdene.
- Svakest: Chiles fjorder, Japan og Taiwan. De er bratte, og satellitten så nesten ingenting der jeg prøvde, bortsett fra en smal stripe ved Tokyo.

Klassene gjelder rutestørrelsen, ikke hvor tett det er målt. EMODnet, IBCAO og GEBCO fyller selv hull med grovere data. EMODnet har et kildelag og GEBCO en TID-fil som viser hvor.

### Ikke avklart
1. **Copernicus Marine-lisensen** er viktigst, fordi den avgjør hele klasse C. Siden må åpnes i en vanlig nettleser. Et søketreff sier også at gratis tilgang er lovet til 30.06.2028. Nøyaktighetsrapporten lot seg heller ikke lese.
2. **Canada:** spør chsinfo@dfo-mpo.gc.ca om et kommersielt spill kan levere omformet dybde til spillernes nettlesere, og hva 15-dagersregelen betyr for det.
3. **Allen Coral Atlas:** be Arizona State University bekrefte at CC BY 4.0 gjelder dybden kommersielt.
4. **IBCAO, BedMachine, BATNAS, Hafrannsóknastofnun:** ingen lisens funnet på sidene jeg leste.
5. **Ikke fått lest:** Spania (MBAR24), Portugal (gridmar), Great Barrier Reef 30 m, BSBD-vilkårene, UKHOs egen lisensside, metadata for den tyske 50 m-modellen.
6. **Landene uten funn** fikk ett søk hver eller i gruppe, Kina ingen. «Ingen funnet» betyr ikke at det ikke finnes noe. Taiwan bør få et nytt søk på kinesisk, og Japan et for katastrofemodellene (finere rutenett enn 500 m).
7. **Høydenull:** datasettene bruker ulike nullnivåer (EMODnet laveste astronomiske tidevann, Danmark og Copernicus middelvann, BlueTopo NAVD88). De må regnes om før de skjøtes.
