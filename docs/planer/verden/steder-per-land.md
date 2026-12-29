# Ekte steder langs hver kyst

Laget av `python3 tools/verden/steder.py`, 29.12.2026. Rettes ikke for hånd. Planen: `docs/planer/verden.md`.

Kilde: Overture Maps, utgave 2026-12-16.0, stedene innen 3 km fra sjøen. Bare kategori og punkt er lest, aldri navn, adresse eller telefon. Det er de samme kategoriene som verftene og butikkene i Norge er laget av (`tools/steder/steder.py`).

- I alt 13770 verft og båtverksteder, 10387 utstyrsbutikker, 14764 fiskehandlere og grossister, 15395 marinaer og brygger.
- 67 land og områder har ingen verft i dataene. Det betyr at **dataene mangler**, ikke at stedene ikke finnes: Kina har 8 verft i lista.
- En fiskehandler er ikke et fiskemottak. Tallet sier bare hvor det omsettes fisk. Ekte mottak må hentes fra landets eget register.
- **Dekning** er andelen av kysten som har et slikt sted innen 50 km i luftlinje. Norge er med til sammenligning, med Svalbard.
- **Fliser** er kystruter på 50 × 50 km, altså hvor mye kart landet krever.

| Land | Fliser | Verft | Butikker | Fiskehandel | Marina, brygge | Dekning verft, % | Dekning butikk, % | Dekning fisk, % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Akrotiri | 2 | 0 | 1 | 0 | 0 | 100 | 100 | 100 |
| Albania | 5 | 7 | 8 | 4 | 8 | 65 | 100 | 79 |
| Algeria | 31 | 5 | 11 | 23 | 5 | 44 | 51 | 72 |
| American Samoa | 5 | 1 | 0 | 1 | 0 | 52 | 0 | 52 |
| Angola | 38 | 0 | 4 | 1 | 1 | 4 | 19 | 11 |
| Anguilla | 1 | 0 | 0 | 0 | 0 | 93 | 93 | 93 |
| Antigua and Barb. | 2 | 7 | 3 | 0 | 5 | 52 | 58 | 6 |
| Argentina | 101 | 23 | 79 | 56 | 30 | 5 | 39 | 32 |
| Aruba | 1 | 0 | 3 | 0 | 6 | 0 | 100 | 0 |
| Ashmore and Cartier Is. | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Australia | 516 | 506 | 434 | 186 | 447 | 31 | 35 | 31 |
| Azerbaijan | 15 | 2 | 1 | 0 | 2 | 38 | 28 | 0 |
| Bahamas | 59 | 6 | 6 | 5 | 40 | 15 | 17 | 2 |
| Bahrain | 2 | 4 | 4 | 5 | 5 | 70 | 79 | 70 |
| Bangladesh | 22 | 32 | 36 | 57 | 2 | 35 | 53 | 53 |
| Barbados | 2 | 0 | 3 | 3 | 9 | 0 | 100 | 100 |
| Belgium | 3 | 15 | 2 | 60 | 19 | 100 | 100 | 100 |
| Belize | 9 | 8 | 9 | 5 | 7 | 96 | 97 | 66 |
| Benin | 4 | 0 | 0 | 1 | 1 | 7 | 0 | 80 |
| Bermuda | 2 | 5 | 3 | 1 | 12 | 100 | 100 | 100 |
| Br. Indian Ocean Ter. | 7 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Brazil | 230 | 229 | 310 | 694 | 436 | 35 | 48 | 57 |
| British Virgin Is. | 2 | 2 | 1 | 0 | 11 | 100 | 100 | 0 |
| Brunei | 3 | 0 | 3 | 0 | 3 | 62 | 100 | 54 |
| Bulgaria | 6 | 22 | 16 | 11 | 32 | 86 | 100 | 95 |
| Cabo Verde | 18 | 1 | 1 | 2 | 4 | 25 | 20 | 46 |
| Cambodia | 8 | 5 | 1 | 2 | 6 | 50 | 56 | 58 |
| Cameroon | 11 | 1 | 1 | 5 | 2 | 44 | 43 | 45 |
| Canada | 1737 | 304 | 264 | 338 | 403 | 8 | 8 | 9 |
| Cayman Is. | 6 | 3 | 3 | 1 | 3 | 60 | 60 | 60 |
| Chile | 223 | 3 | 42 | 78 | 58 | 2 | 11 | 12 |
| China | 203 | 8 | 6 | 9 | 41 | 12 | 15 | 13 |
| Clipperton I. | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Colombia | 58 | 16 | 9 | 17 | 30 | 20 | 14 | 20 |
| Comoros | 9 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Congo | 5 | 1 | 0 | 0 | 1 | 56 | 0 | 0 |
| Cook Is. | 13 | 0 | 0 | 0 | 1 | 0 | 0 | 0 |
| Coral Sea Is. | 8 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Costa Rica | 25 | 7 | 23 | 19 | 29 | 29 | 69 | 71 |
| Croatia | 22 | 62 | 39 | 50 | 137 | 99 | 97 | 100 |
| Cuba | 77 | 1 | 1 | 1 | 9 | 2 | 2 | 2 |
| Curaçao | 3 | 4 | 1 | 0 | 5 | 100 | 100 | 0 |
| Cyprus | 4 | 35 | 17 | 14 | 23 | 100 | 100 | 100 |
| Côte d'Ivoire | 12 | 3 | 1 | 8 | 2 | 31 | 30 | 38 |
| Dem. Rep. Congo | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Denmark | 32 | 212 | 128 | 184 | 335 | 100 | 100 | 100 |
| Djibouti | 6 | 1 | 0 | 1 | 0 | 52 | 0 | 52 |
| Dominica | 2 | 0 | 1 | 0 | 0 | 0 | 100 | 5 |
| Dominican Rep. | 25 | 5 | 5 | 13 | 21 | 22 | 46 | 63 |
| Ecuador | 44 | 5 | 11 | 14 | 18 | 19 | 32 | 37 |
| Egypt | 60 | 33 | 39 | 62 | 30 | 45 | 43 | 45 |
| El Salvador | 9 | 0 | 1 | 2 | 7 | 0 | 35 | 70 |
| Eq. Guinea | 8 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Eritrea | 26 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Estonia | 19 | 25 | 13 | 12 | 61 | 61 | 83 | 82 |
| Faeroe Is. | 7 | 5 | 5 | 4 | 2 | 91 | 92 | 85 |
| Falkland Is. | 17 | 0 | 1 | 0 | 0 | 0 | 15 | 0 |
| Fiji | 55 | 5 | 5 | 7 | 7 | 12 | 15 | 16 |
| Finland | 38 | 212 | 50 | 61 | 253 | 95 | 93 | 100 |
| Fr. Polynesia | 94 | 13 | 6 | 4 | 5 | 9 | 17 | 9 |
| Fr. S. Antarctic Lands | 21 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| France | 93 | 1165 | 257 | 929 | 530 | 92 | 92 | 87 |
| Gabon | 21 | 0 | 1 | 2 | 3 | 0 | 15 | 36 |
| Gambia | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Georgia | 7 | 2 | 5 | 2 | 8 | 81 | 40 | 30 |
| Germany | 27 | 215 | 90 | 171 | 218 | 99 | 99 | 100 |
| Ghana | 17 | 3 | 3 | 4 | 0 | 25 | 38 | 34 |
| Greece | 108 | 328 | 203 | 205 | 270 | 91 | 91 | 88 |
| Greenland | 503 | 6 | 2 | 0 | 0 | 1 | 2 | 0 |
| Grenada | 2 | 6 | 4 | 1 | 11 | 68 | 68 | 100 |
| Guam | 2 | 2 | 3 | 3 | 4 | 100 | 100 | 100 |
| Guatemala | 7 | 3 | 1 | 0 | 2 | 64 | 40 | 40 |
| Guernsey | 1 | 6 | 1 | 2 | 3 | 100 | 100 | 100 |
| Guinea | 10 | 0 | 0 | 1 | 1 | 0 | 0 | 27 |
| Guinea-Bissau | 13 | 0 | 0 | 1 | 0 | 0 | 0 | 36 |
| Guyana | 13 | 4 | 1 | 3 | 1 | 43 | 26 | 28 |
| Haiti | 22 | 0 | 0 | 1 | 1 | 0 | 0 | 14 |
| Heard I. and McDonald Is. | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Honduras | 21 | 3 | 3 | 4 | 11 | 16 | 32 | 29 |
| Hong Kong | 2 | 56 | 49 | 57 | 106 | 100 | 100 | 100 |
| Iceland | 61 | 6 | 16 | 35 | 7 | 24 | 23 | 62 |
| India | 171 | 85 | 120 | 137 | 38 | 38 | 40 | 35 |
| Indian Ocean Ter. | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Indonesia | 864 | 89 | 195 | 288 | 204 | 12 | 21 | 26 |
| Iran | 67 | 0 | 1 | 4 | 5 | 0 | 7 | 14 |
| Iraq | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Ireland | 36 | 22 | 21 | 37 | 83 | 57 | 73 | 99 |
| Israel | 5 | 15 | 14 | 46 | 17 | 93 | 100 | 100 |
| Italy | 122 | 1000 | 857 | 2055 | 1264 | 97 | 98 | 100 |
| Jamaica | 14 | 1 | 1 | 2 | 9 | 19 | 19 | 69 |
| Japan | 251 | 163 | 897 | 2434 | 630 | 63 | 88 | 96 |
| Kazakhstan | 36 | 0 | 0 | 1 | 3 | 0 | 0 | 5 |
| Kenya | 13 | 2 | 8 | 9 | 6 | 23 | 42 | 26 |
| Kiribati | 39 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Kuwait | 4 | 1 | 9 | 9 | 13 | 39 | 57 | 66 |
| Latvia | 12 | 4 | 5 | 15 | 7 | 48 | 46 | 87 |
| Lebanon | 5 | 11 | 4 | 8 | 13 | 95 | 100 | 100 |
| Liberia | 16 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Libya | 45 | 1 | 3 | 7 | 1 | 6 | 9 | 15 |
| Lithuania | 3 | 11 | 8 | 6 | 9 | 100 | 100 | 100 |
| Madagascar | 100 | 0 | 0 | 1 | 2 | 0 | 0 | 2 |
| Malaysia | 93 | 55 | 139 | 190 | 131 | 55 | 71 | 71 |
| Maldives | 35 | 13 | 23 | 10 | 20 | 21 | 33 | 18 |
| Malta | 2 | 43 | 26 | 24 | 21 | 100 | 100 | 100 |
| Marshall Is. | 21 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Mauritania | 14 | 0 | 0 | 2 | 0 | 0 | 0 | 22 |
| Mauritius | 6 | 15 | 18 | 1 | 2 | 73 | 90 | 73 |
| Mexico | 257 | 93 | 170 | 233 | 181 | 26 | 40 | 41 |
| Micronesia | 21 | 0 | 1 | 1 | 0 | 0 | 10 | 10 |
| Montenegro | 3 | 6 | 4 | 2 | 18 | 100 | 100 | 100 |
| Montserrat | 1 | 0 | 0 | 0 | 0 | 57 | 0 | 0 |
| Morocco | 64 | 8 | 14 | 27 | 20 | 25 | 33 | 44 |
| Mozambique | 67 | 1 | 2 | 6 | 3 | 5 | 7 | 7 |
| Myanmar | 75 | 11 | 2 | 5 | 3 | 17 | 11 | 15 |
| N. Cyprus | 7 | 1 | 7 | 5 | 13 | 69 | 98 | 81 |
| N. Mariana Is. | 13 | 0 | 0 | 3 | 0 | 0 | 0 | 33 |
| Namibia | 33 | 0 | 8 | 5 | 1 | 0 | 16 | 12 |
| Nauru | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Netherlands | 20 | 84 | 43 | 174 | 128 | 100 | 92 | 99 |
| New Caledonia | 29 | 10 | 9 | 7 | 8 | 18 | 18 | 17 |
| New Zealand | 151 | 112 | 144 | 36 | 85 | 43 | 50 | 32 |
| Nicaragua | 21 | 0 | 4 | 0 | 4 | 0 | 32 | 2 |
| Nigeria | 24 | 4 | 8 | 1 | 3 | 38 | 48 | 6 |
| Niue | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Norfolk Island | 2 | 0 | 1 | 0 | 0 | 0 | 100 | 0 |
| North Korea | 31 | 0 | 0 | 0 | 0 | 3 | 4 | 8 |
| Norway | 256 | 601 | 216 | 184 | 623 | 66 | 63 | 64 |
| Oman | 46 | 1 | 5 | 6 | 9 | 7 | 11 | 23 |
| Pakistan | 22 | 4 | 1 | 10 | 1 | 13 | 12 | 13 |
| Palau | 8 | 3 | 1 | 0 | 4 | 77 | 77 | 0 |
| Palestine | 1 | 0 | 0 | 2 | 0 | 0 | 57 | 100 |
| Panama | 53 | 6 | 10 | 3 | 31 | 20 | 30 | 8 |
| Papua New Guinea | 190 | 1 | 1 | 2 | 1 | 2 | 1 | 4 |
| Peru | 61 | 5 | 18 | 12 | 17 | 7 | 39 | 17 |
| Philippines | 252 | 73 | 129 | 156 | 203 | 30 | 49 | 53 |
| Pitcairn Is. | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Poland | 13 | 22 | 15 | 35 | 55 | 93 | 90 | 100 |
| Portugal | 37 | 74 | 88 | 174 | 106 | 68 | 90 | 89 |
| Puerto Rico | 10 | 44 | 24 | 17 | 37 | 95 | 95 | 95 |
| Qatar | 7 | 6 | 12 | 5 | 13 | 35 | 36 | 45 |
| Romania | 7 | 5 | 18 | 2 | 20 | 35 | 70 | 50 |
| Russia | 1431 | 9 | 17 | 27 | 110 | 1 | 2 | 2 |
| S. Geo. and the Is. | 25 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Saint Helena | 5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Saint Lucia | 1 | 3 | 5 | 1 | 6 | 100 | 100 | 100 |
| Samoa | 6 | 0 | 1 | 1 | 1 | 0 | 44 | 55 |
| Saudi Arabia | 62 | 9 | 17 | 24 | 15 | 18 | 19 | 34 |
| Senegal | 17 | 2 | 1 | 14 | 0 | 11 | 10 | 13 |
| Seychelles | 15 | 1 | 3 | 3 | 3 | 49 | 50 | 49 |
| Sierra Leone | 9 | 2 | 1 | 0 | 2 | 42 | 41 | 0 |
| Solomon Is. | 68 | 2 | 1 | 0 | 1 | 7 | 7 | 0 |
| Somalia | 58 | 0 | 1 | 0 | 0 | 0 | 3 | 0 |
| Somaliland | 18 | 0 | 0 | 0 | 0 | 6 | 4 | 6 |
| South Africa | 75 | 49 | 73 | 49 | 21 | 52 | 68 | 46 |
| South Korea | 47 | 57 | 48 | 197 | 113 | 91 | 96 | 96 |
| Spain | 92 | 925 | 463 | 1333 | 619 | 98 | 97 | 97 |
| Spratly Is. | 7 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Sri Lanka | 28 | 16 | 24 | 28 | 3 | 32 | 42 | 32 |
| St-Barthélemy | 2 | 0 | 0 | 0 | 3 | 100 | 100 | 100 |
| St-Martin | 1 | 1 | 0 | 0 | 1 | 100 | 100 | 100 |
| St. Kitts and Nevis | 1 | 3 | 1 | 1 | 2 | 100 | 100 | 100 |
| St. Pierre and Miquelon | 2 | 1 | 1 | 0 | 0 | 100 | 100 | 0 |
| St. Vin. and Gren. | 2 | 1 | 1 | 0 | 4 | 88 | 88 | 0 |
| Sudan | 12 | 0 | 1 | 1 | 1 | 0 | 13 | 13 |
| Suriname | 12 | 0 | 0 | 2 | 0 | 17 | 0 | 33 |
| Sweden | 81 | 460 | 154 | 132 | 463 | 92 | 91 | 95 |
| Syria | 4 | 2 | 2 | 2 | 1 | 100 | 100 | 47 |
| São Tomé and Principe | 3 | 0 | 1 | 0 | 0 | 0 | 67 | 0 |
| Taiwan | 25 | 34 | 161 | 139 | 197 | 81 | 98 | 96 |
| Tanzania | 29 | 2 | 5 | 8 | 2 | 10 | 27 | 23 |
| Thailand | 57 | 115 | 102 | 166 | 222 | 76 | 88 | 95 |
| Timor-Leste | 14 | 0 | 0 | 2 | 0 | 0 | 0 | 23 |
| Togo | 1 | 2 | 0 | 1 | 0 | 100 | 0 | 100 |
| Tonga | 13 | 0 | 1 | 2 | 3 | 0 | 18 | 42 |
| Trinidad and Tobago | 7 | 7 | 21 | 7 | 19 | 57 | 98 | 90 |
| Tunisia | 22 | 16 | 26 | 53 | 12 | 75 | 79 | 83 |
| Turkey | 96 | 384 | 496 | 244 | 735 | 87 | 99 | 94 |
| Turkmenistan | 29 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Turks and Caicos Is. | 7 | 0 | 0 | 3 | 6 | 0 | 0 | 60 |
| Tuvalu | 9 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| U.S. Minor Outlying Is. | 12 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| U.S. Virgin Is. | 4 | 9 | 6 | 2 | 19 | 100 | 100 | 76 |
| Ukraine | 29 | 2 | 7 | 11 | 25 | 6 | 34 | 41 |
| United Arab Emirates | 22 | 79 | 71 | 31 | 106 | 49 | 48 | 49 |
| United Kingdom | 132 | 625 | 669 | 556 | 532 | 88 | 87 | 97 |
| United States of America | 764 | 4441 | 2307 | 1645 | 4132 | 46 | 50 | 51 |
| Uruguay | 19 | 1 | 13 | 9 | 18 | 29 | 61 | 56 |
| Vanuatu | 38 | 4 | 1 | 1 | 6 | 9 | 9 | 9 |
| Venezuela | 75 | 6 | 1 | 12 | 26 | 17 | 6 | 28 |
| Vietnam | 68 | 43 | 62 | 145 | 70 | 67 | 78 | 89 |
| W. Sahara | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 91 |
| Wallis and Futuna Is. | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Yemen | 51 | 0 | 2 | 1 | 0 | 0 | 11 | 4 |
| Åland | 5 | 0 | 0 | 1 | 1 | 15 | 1 | 25 |
