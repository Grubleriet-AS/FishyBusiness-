# Fiskarlag 2, FL4b del B: kvotesamarbeid mellom to medlemmer (steg 202 B)

Plan skrevet 07.12.2026 før noe er bygd. Oppgaven: `docs/planer/start/202.md` («Ferdig når» 4–6) og FL4b i `docs/planer/fiskarlag-2.md`. Jonas 07.12.2026 om «begge eierne om bord»: «Gjør det som gir minst friksjon og er best for spillerne.»

## Kilden, lest 07.12.2026

J-209-2026 (fiskeridir.no/yrkesfiske/j-meldinger/j-209-2026), gjeldende fra 27.11.2026 til 31.12.2026, erstatter J-187-2026. **§ 31 er uendret** fra J-187-2026, og §§ 19–24 og 26–30 også. Planens forutsetning holder: to fartøy med ulike eiere i lukket gruppe, begge under 11 m hjemmelslengde; skriftlig melding før fisket; samme adgang; aktivitetskrav (adgang i 2024 eller 2025 og et minstekvantum torsk: 4 t under 7 m, 5 t 7–7,9 m, 6 t 8–8,9 m, 7 t 9–9,9 m, 8 t 10–10,9 m); begge eierne om bord og på seddelen; det passive fartøyet fisker og lander ikke i samarbeidsperioden; ett samarbeid per fartøy per kvoteår; det passive fartøyets overregulering reduseres når den er høyere enn det aktives. § 30 forbyr ellers å overføre fangst eller kvantum.

### Avvik mellom J-209-2026 og spillet (meldt til Jonas, ikke rettet her)

1. **§ 18, hyse i lukket gruppe:** maksimalkvoten er «Ubegrenset» for alle hjemmelslengder. Spillet har J-187-tallene for 11 m og over (`HJ` i `core/03d-quota.js`, f.eks. `h14` 308,849 / 164,720 t); under 11 m er alt ubegrenset (`null`).
2. **§§ 7, 9 og 13, hyse i havflåten:** torsketrål 382 t maksimalkvote (332 garantert), seitrål 217 (189), konvensjonelle havfiskefartøy 128 (107) per kvotefaktor. Spillet har 332 og 107 som fartøykvote (`HAVLIC.q26`).
3. **§§ 17 og 25, ferskfiskordningen:** lukket gruppe 30 % fra 26.10 og ned til 20 % fra 30.11; åpen gruppe 20 % og ned til 10 % fra 30.11. Spillet trekker høstens satser per år fra historikken (`ffPlan`), så 2026 følger ikke nødvendigvis disse datoene.
4. Alle henvisningene i spillet sier «J-187-2026» (`RU_J187`, reglene i telefonen, `km.coop`).

## Det som finnes

- `COOP`, `coopOffer`, `coopOK` i `core/03d-quota.js`; `licQ` legger partnerens kvotefaktor til (torsk, og hyse og sei i samme forhold); `sell` i `ui/08-actions.js` trekker halve verdien av torsken som går ut over egen kvote (`coopKr`, bokført som `kvote`); årsskiftet setter NPC-eieren i land.
- `lag2_pay` og hentingen i to steg (`lag2_avtale_claim`, `lag2_avtale_done`), og kronesjekken (`saves_cheat_check`) som kjenner `land` (verdien av landingene) og `lgb`.
- `saves.summary` har ikke kvotene. Serveren har `landings` (art, kg, kr, tid).

## Hullet, og hvordan det lukkes

Kronesjekken godtar i dag hele verdien av torsken som inntekt hos den som fisker. Får eieren halvparten i tillegg, blir det halve verdien for mye om klienten ikke trekker. **Løsning: serveren fører begge sidene i én hovedbok (`lag2_coop_ledger`), i samme transaksjon:** eierens del (pluss, hentes i to steg) og trekket hos den som fisker (minus). Kronesjekken trekker det samme beløpet fra det den som fisker kan ha tjent (`land − trekk`). Klienten trekker som i dag (`coopKr`); en klient som lar være, står med kroner sjekken ikke kan forklare. Summen av det de to kan ha fått, er da aldri mer enn verdien av torsken, uansett hva klientene gjør.

- **Hvilke kilo:** serveren regner fra `landings`: torsk landet av den som fisker etter starten, i kvoteåret, ut over det hun hadde igjen av egen kvote ved starten, opp til eierens kvote. Eierens kvote kommer fra en tabell på serveren per hjemmelslengde (§ 16, som `HJ`), minus torsken eieren selv har landet i år (`landings`), ikke fra et tall klienten sender. Den som fiskers «igjen ved starten» sendes av klienten og begrenses av tabellen; et for lavt tall flytter bare hennes egne kroner til partneren.
- **Hjemmelen i sammendraget:** `saveSum` får hjemmelens id og `lent` (tillegg, ingen endring i `save_put4`), så serveren ser at begge har en rett under 11 m.

## Fasen (én økt)

- **Migrering** `lag2_coop` (bare tillegg): `lag2_coop` (tilbud, svar, år, eier, fisker, kvote, status), `lag2_coop_ledger`, `lag2_coop_offer/take/end/get/claim/done`, `lag2_coop_tick` (regner fra `landings`), og en ny utgave av kronesjekken med leddet. Ett samarbeid per konto per kvoteår (unik indeks på eier og år, og på fisker og år).
- **Kjernen:** `S.lic.coop` får `pid` (medlemmet) og `srv`; eierens `S.lic.lent = {y, srv}`: `licQ` gir null kvote, båten med hjemmelen fisker og lander ikke (grunnen `km.coop` med kilden), tåler båtbytte, `kmWhy` og årsskiftet i `catchUp`. Eieren står som påmønstret figur hos den som fisker (som NPC-eieren).
- **Appen:** Fiskarlag, «Kvoter»: tilby kvoten til laget, ta et tilbud, se samarbeidet; «Mens du var borte» for eierens del.
- **Tester:** `tests/unit/` (delingen, `lent`, ett per år, årsskiftet), `sqltest` (betales én gang, bare av landet torsk, tapt svar, kronesjekken rød uten trekket), ny `tests/lag2coop.py`, `quotatest`, `kvfulltest`, `lag2test`. Nye sjekker ses røde først.
- **Måles:** samarbeid per uke, tonn på andres kvote, kroner til eiere (i /admin sammen med avtalene).

## Valgene

- **V-B1, redusert overregulering (§ 31 f).** A (anbefalt): står som forenkling, skrevet i `kvoter-og-regler.md`. *Hyse er ubegrenset etter J-209, så den gjelder i praksis bare seiens maksimalkvote når båtene er ulikt lange.* B: bygges inn for sei.
- **V-B2, aktivitetskravet (§ 31 c).** A (anbefalt): spillets krav i dag står (hjemmelen eid siden året før, `since < y`). *Minst friksjon, og samme regel som NPC-samarbeidet.* B: begge må ha landet minstekvantumet torsk året før (serveren har `landings`). C: bare eieren.
- **V-B3, slutten.** A (anbefalt): hver av dem kan avslutte når som helst; ubrukt kvote går tilbake til eieren, og ingen av dem kan inngå et nytt i år (§ 31: ett per kvoteår). B: varer alltid ut kvoteåret.

## Antatt og usikkert

- Delingen 50/50 er spillets antakelse fra før; forskriften sier ingenting om oppgjøret.
- Meldingen til direktoratet og de fire unntakene fra «om bord» er ikke med (Jonas' svar: eieren regnes som påmønstret).
- Kronesjekken har slingringsmonn fra før (bøtta på én time av lasterommet); leddet arver det.
- J-meldingen er lest gjennom en agent som gjenga tall og struktur, ikke hele ordlyden; bokstavene i § 31 er som i startmeldingen.

## Planen gjør ikke

Kvotereglene endres ikke etter J-209. Lagets samlede kvoter per medlem vises bare for dem som har hjemmelen i sammendraget etter denne endringen. Del C (hjemler til laget først) er neste økt.

## Status

- 07.12.2026: Jonas svarte i spørsmålsverktøyet: «Kjør på, flett selv», V-B1 A (forenkling), V-B2 A (som i dag), V-B3 A (når som helst).
- 07.12.2026: bygd på grenen `ccr-202b-kvotesamarbeid`. Avvik fra planen: kortet står på lagets side («Laget»), ikke i en egen fane «Kvoter»; eieren står om bord som figur bare når båten har plass; eierens del hentes av seg selv i stedet for med en knapp. Lagets samlede kvoter per medlem er ikke bygd: sammendraget har nå hjemmelslengdene (`hj`), men ikke hva som er igjen.
- Om kronesjekken: den godtar opptil to ganger artens toppris for kiloene, så leddet gjør at de to kontoene til sammen ikke får forklart mer enn før, ikke at et manglende trekk alltid gir merke.
- 07.12.2026, etter kontrollen (`/kontroll`, tre punkter sjekket): rettet at serveren og spillet ikke telte de samme kiloene (nå sier spillet kiloene på partnerens kvote med landingen, `landings.kgq`), at en hjemmel kunne selges med båten etter et avsluttet samarbeid, at redskap i sjøen og driftsplanen ikke ble sjekket ved tilbud, kappløpet mellom tilbud og svar (lås per konto), og at året kom fra klienten (nå `lag2_coop_y`). Ikke endret: eierens rad forklarer kroner ved hver lagring til den er sagt bokført (som `lag2_pay`), «bokført» sies etter den lokale lagringen uten å vente på skylagringen (som lagets tillegg), og «Mens du var borte»-boksen har ikke eierens del som egen linje (den står i innboksen).
