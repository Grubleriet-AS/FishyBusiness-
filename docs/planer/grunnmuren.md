# Grunnmuren: Driften uten Jonas (plan, 11.12.2026)

**Status:** klarsignal 11.12.2026 (Jonas: «1a, 2a, 3b. Kjør på»). G1 (steg 219) og G2 (steg 220) startet i hver sin økt samme dag; G3–G5 er steg 221–223 i køen.

## Hva Jonas ba om

Jonas 10.–11.12.2026, i økta «Driftsrutine status»:

- «Jeg har et mål om å kunne kjøre ut 50 rettinger i døgnet på sikt på full hel-automatikk. Hele support-driften av dette spillet skal automatiseres uten at det trenger meg, det er målet mitt.»
- «Jeg har ikke lyst til å måtte flette PRer hele dagen, jeg vil at systemet automatiseres i så stor grad som mulig, men som man fortsatt kan være trygg på at ikke slipper destruktive ting til spillet.»
- «Jeg har et Ultra-abonnement … og jeg bryr meg ikke om kostnaden. For min del er tidsbruk også penger. Jeg har allerede neste prosjekt klart på bordet, og vil gjerne lansere det, men føler ikke jeg kan før "grunnmuren er trygg".»

Planen er drøftet med Gemini i tre runder (Jonas limte inn svarene). Det Gemini la til og som står her: sperren mot sløyfer i skriptet og ikke i instruksen, korte felt i skjemaet til kodeagenten, en fil med spillets regler for svarene, og plikten til å holde den oppdatert når mekanikken endres. Det som ble lagt bort: vektorsøk for ønskene (Opus leser alle på én gang), 10 % kanari i 30 minutter (for få økter hos oss), og å skille ut motoren som mal nå (først når den har holdt en uke).

## Ferdig når (hele planen): sju dager på rad uten Jonas

Grunnmuren er trygg når Driften har gått **sju dager på rad** uten at Jonas har flettet, merket eller rettet noe, og i hele perioden:

1. Ingen sak eller klynge er tatt av en Opus-agent mer enn én gang uten at det ble en PR eller en lukket sak (låsens historikk, `laas.py`).
2. Rettinger med lav og middels risiko har gått ut til spillerne uten klikk, i snitt minst 5 i døgnet (målet for dette trinnet; 50 er neste plan).
3. Ingen tilbakerulling har rammet en lagring, og ingen lagring er tapt (lagringsporten, `save-audit`).
4. Ingen ny melding fra en spiller har stått uten notat og uten sendt svar i over 24 timer.
5. Jonas har fått én melding om dagen (dagsmeldingen) og ikke trengt å gjøre noe ut fra den, utover det som er hans etter «Det Jonas beholder».

## Det som finnes i dag (målt 10.–11.12.2026)

- **Driften** (`tools/drift/RUTINE.md`, planlagt oppgave `trig_01U6Q88HroVFLRYZJiYm9ko5`): hver time på Sonnet 5.5, én Opus-agent per kjøring, én felles lås (`auto/kjorer`, `tools/triage/laas.py`), `OPUS_TAK = 10` i døgnet (`tools/triage/klynge.py`).
- **Utbyttet siste døgn:** 10 Opus-kjøringer, én PR med en retting (#496). Fem endte med `trenger-jonas` etter 2–3 minutter: ikke en feil (#988, et designvalg), krever Blender (#389), retting i en høy-fil (`klynge:50dcc36e`), kan ikke gjenskapes (`klynge:901aae95`). Tilbakemelding #989 er tatt fire ganger og sluppet etter 13–180 sekunder uten PR og uten sak, så den står fortsatt øverst. Trolig årsak (ikke bekreftet): agenten fant den alt rettet (`tools/feilretting/RUTINE.md` punkt 5, «En tilbakemelding som alt er rettet»), og koordinatoren noterte den ikke på nytt.
- **Porten** (`tools/autofix/gate.py`, `tools/ci/risiko.py`): bare `lav` går ut av seg selv (høyst 150 linjer og 6 filer); rød test før og grønn etter kreves; bygget prøves på `test.detstorebla.no/auto/` (`tools/release/autoprove.py`). Av de 17 siste flettede automatiske rettingene gikk 4 ut av seg selv, 13 ventet på Jonas.
- **Feil i porten funnet 11.12.2026:** skjermbildene i en retting telles som 1998 linjer hver når grenen har skråstrek i navnet (`fiks/ÅÅÅÅ-MM-DD-…`), fordi `SHOT` i `gate.py` bare godtar `docs/pr/<ett ledd>/`. PR #523 ble meldt med «4032 linjer endret» for en endring på tre linjer. Hver retting med skjermbilder (det vil si nesten alle i UI-et) blir dermed for stor for `lav` og venter på Jonas.
- **Notatene:** den lette modellen noterer hver melding hver time etter fast skjema (`tools/feedback/notatskjema.py`: type, område, alvor, `kort` med egne ord, `svar`). 11.12 morgen var bare 2 meldinger ikke notert. **Svaret er et forslag som Jonas sender** (`supabase/functions/feedback-agent`, `op: note`); bare «rettet»-svaret med takk-haill sendes av seg selv (`klynge.py --belonn`, `agent_fixed`).
- **Sakene:** 6 åpne saker, rundt 280 ønsker og balansemeldinger løse (`agent.py cases`). Køen i `klynge.py` er full: «De 150 tyngste noterte fyller vinduet».
- **Kodeagenten får spillerens egen tekst** når meldingen er ny (`feedback.json`), ellers notatet.
- **Nødbremsen** (`tools/server/vakt/brems.py`) ser på alle spillere i to timer etter hvert slipp og ruller tilbake på 2 × krasj (minst 20 økter) eller en ny alvorlig feiltype i minst 3 økter (`NY_SIGN`). Utgavene ligger i egne mapper med en peker (`tools/server/utgave.py`).
- **Trafikken:** rundt 18 000 økter i uka (`agent.py uke`), det vil si rundt 100 i timen i snitt og langt færre om natta.

## Det Jonas beholder (forslag, se valg 1)

Ekte penger og Stripe, `src/legal/`, lagringsformatet (`ui/02-format-state.js`, `kystfiske_v2`, `save_put*`), destruktive endringer i databasen, kontosletting, og **sperrene selv** (porten, `risiko.py`, workflowene, rutinene): får systemet endre egne sperrer uten Jonas, kan det godkjenne seg selv. Byggingen av denne planen rører sperrene, så PR-ene fra fasene under flettes av Jonas, én gang.

## Fasene

G1 og G2 rører ulike filer og kan gå i hver sin økt samtidig. G3 deler rutinefilene med G1 og starter når G1 er flettet. G4 rører serveren og kommer sist. Opus i hele kjeden fra G1 (Jonas 11.12: kostnaden teller ikke; tiden gjør).

### G1: Sløyfesperren, skjemaet og forsjekken (økt A)

Filer: `tools/triage/klynge.py`, `tools/triage/laas.py`, `tools/feedback/notatskjema.py`, `tools/drift/RUTINE.md`, `tools/feilretting/RUTINE.md`; den planlagte oppgaven «Driften» (modellen).

- **Sperren i skriptet:** `klynge.py` leser låsens historikk og deler ikke ut en id som er tatt de siste 24 timene uten at en PR eller en `trenger-jonas`-sak nevner den. To tak uten resultat gir saken status «prøvd» med grunnen, uten Opus. Et notat som begynner med `rettet:` teller som behandlet (finnes for klynger; sjekkes for `#N`).
- **Utfallet «alt rettet» registreres av skriptet**, ikke av modellens hukommelse: agenten svarer med commit-en, og koordinatoren kaller ett verktøy som skriver notatet, statusen og karantenen i samme kall.
- **Forsjekken** før Opus: typen må være `teknisk`; ett notat sier hvilke filer det trolig gjelder; krever det Blender eller et designvalg, går det rett til saken «Jonas» eller ønskene uten Opus.
- **Skjemaet til kodeagenten:** agenten får bare feltene (type, område, alvor, `kort`, gjentakbar, versjon, plattform, klyngens normaliserte melding), hvert felt kappet (forslag: 200 tegn) og skrevet med egne ord (sjekken mot spillerens ord finnes alt i `notatskjema.py`). Aldri `feedback.json`.
- **Flere rettinger per kjøring:** koordinatoren tar de neste i køen etter hverandre så lenge kjøringen er under 50 minutter; `OPUS_TAK` heves (forslag: 40), og taket telles på startede agenter med et utfall, ikke på låsetak.
- **Opus som koordinator** (oppgavens modell byttes).
- Tester: `klynge.py --selftest`, `laas.py --selftest`, `notatskjema.py`s egne sjekker; en ny sjekk som er rød på dagens kode: samme id tatt to ganger innen 24 timer.
- Ferdig når: (1) en id kan ikke deles ut to ganger på 24 timer uten resultat (selvtest rød før, grønn etter); (2) «alt rettet» skrives av ett verktøykall; (3) kodeagentens oppgave inneholder ingen tekst fra `feedback.json` (sjekk i selvtesten); (4) første døgn etter flettingen: andelen Opus-kjøringer med PR eller lukket sak er over 70 %.

### G2: Porten slipper middels uten klikk (økt B)

Filer: `tools/autofix/gate.py`, `tools/ci/risiko.py`, `.github/workflows/autofix.yml`, en ny `tools/autofix/kontroll.md` (oppgaven til kontroll-agenten), `tools/feilretting/RUTINE.md` punkt 6 (bare kontrollen; G1 eier resten av fila: rekkefølgen avtales, eller G2 venter på G1 for denne linja), `CLAUDE.md` og `docs/regler-bakgrunn.md` (via `/ny-regel`).

- **Skjermbildefeilen:** `SHOT` godtar `docs/pr/<gren med skråstrek>/`. Rød test først: #523s filliste gir 4032 linjer i dag.
- **Diff-budsjett for middels:** høyst 40 kodelinjer og 3 filer i `src/` (tester og skjermbilder teller ikke), ingen nye navn på toppnivå i det delte skopet, ingen endrede lagrede felt (sjekket av en maskin mot lagringsformatet). Over grensen: PR til Jonas som før.
- **Den uavhengige kontrollen:** etter kodeagenten starter koordinatoren en fersk Opus-agent med bare diffen, testresultatene og skjemaet fra G1 (ikke spillerens tekst, ikke kodeagentens forklaring). Den svarer ja/nei på en fast liste: kan dette endre lagringer, penger, andre båttyper eller redskap; gjør det det oppgaven sier og ikke mer; er testen en ekte gjenskaping. Ett nei, eller usikker: PR til Jonas. Svaret står som en kommentar og merkelappen `kontroll-ok`, satt etter den siste commit-en; porten sjekker rekkefølgen.
- **Middels ut:** med alle fire (testene, budsjettet, `kontroll-ok`, prøven på `/auto/`) flettes en middels retting og slippes alene slik `lav` gjør i dag, med nødbremsen etter.
- Ferdig når: (1) #523s filliste gir under 40 linjer (rød før, grønn etter); (2) en middels retting over budsjettet, eller uten `kontroll-ok`, eller med merkelappen satt før siste commit, stoppes (tre sjekker i `gate.py`s selvtest); (3) en middels retting som holder, flettes og slippes uten klikk på testprosjektet; (4) regelen i `CLAUDE.md` er skrevet om med Jonas' ord og bakgrunnen.

### G3: Sakene, svarene og oppryddingen (økt C, etter G1)

Filer: `tools/feedback/agent.py`, `supabase/functions/feedback-agent/` og en migrering (svaret sendes av agenten; `hoy`, deploy av Jonas), ny `docs/spill-faq.md`, ny `tools/ci/faqsjekk.py`, `tools/feilretting/RUTINE.md` punkt 3–4.

- **Spillets regler for svar:** `docs/spill-faq.md`, skrevet fra systemdokumentene (kvoter, redskap, mottak, økonomi, Fiskarlaget, veiledningen), bare det som er sant i koden nå, med kilden per avsnitt.
- **Sperren mot at svarene lyver:** `faqsjekk.py` gjør en PR som endrer mekanikkfilene (lista står i skriptet) uten å røre `spill-faq.md` eller systemdokumentet, til en PR for Jonas i stedet for en automatisk retting. Den kobles inn i porten etter G2.
- **Svarene sendes av seg selv** (valg 2): ros, svar fra FAQ-en, ønsker («notert, i saken N») og grunnstøtinger; meldinger som lover noe, gjelder penger eller kontoen, går til Jonas. Status `besvart` holder spørsmål ute av feilstatistikken.
- **Sakene:** Opus leser alle løse ønsker og balansemeldinger på én gang og samler dem i saker med antall stemmer; deretter sorteres de nye mot sakene hver time.
- **Oppryddingen av de ~900:** i bolker på 100 per kjøring over to–tre døgn, så brukstaket ikke tømmes. Økta leser selv de 30 første svarene før resten sendes.
- **Vinduet på 150** i `klynge.py` heves eller fylles ikke lenger av grunnstøtinger og ros.
- Ferdig når: (1) `spill-faq.md` finnes og hvert avsnitt har en kilde i koden eller systemdokumentet; (2) `faqsjekk.py` stopper en mekanikkendring uten FAQ (rød før, grønn etter); (3) løse ønsker under 30, saker med stemmetall; (4) ingen melding eldre enn 24 timer uten notat og svar.

### G4: Kanarislipp per retting (økt D, etter G2)

Filer: `tools/server/utgave.py`, Caddy-oppsettet og `tools/server/setup.sh`, `tools/server/vakt/brems.py`, `.github/workflows/slipp.yml` og `autofix.yml`.

- En retting slippes først til en andel av spillerne (fast per spiller, så samme spiller ikke bytter versjon). Andelen dimensjoneres etter trafikken: med rundt 100 økter i timen trengs trolig 25–50 % i to timer for at krasjtallet skal si noe; **en ny feiltype som bare finnes i den nye versjonen, ruller tilbake alene** (som `NY_SIGN`, men bare blant kanarispillerne).
- Holder den, går den til alle; ellers tilbake og en sak, uten varsel til Jonas (står i dagsmeldingen).
- Jonas kjører `setup.sh` på serveren (`docs/spill-dette/222.md`).
- Ferdig når: (1) to versjoner serveres samtidig, fast per spiller (test mot testadressen); (2) en kunstig feil som bare finnes i kanariversjonen, ruller tilbake innen tiden; (3) en retting uten feil går til alle av seg selv.

#### G4: andelen og tida (målt 11.12.2026; tallene står i `tools/server/kanari.json`)

Lest fra produksjonen 11.12.2026 (bare antall: `agent.py uke` og `tech`, og tellinger per time av `sessions` og av feilene `brems_tall` regner som alvorlige), siste sju døgn:

- **18 617 økter i uka. Per time, norsk tid (snitt over sju døgn):** 00: 91, 01: 63, 02: 46, 03: 34, 04: 25, 05: 32, 06: 63, 07: 90, 08: 118, 09: 131, 10: 128, 11: 133, 12: 135, 13: 122, 14: 151, 15: 147, 16: 142, 17: 141, 18: 140, 19: 147, 20: 148, 21: 152, 22: 146, 23: 135. Dagtid (08–23) er altså 120–150 økter i timen, natta (02–05) 25–46.
- **10,7 % av øktene har en alvorlig feil** slik `brems_tall` teller dem (1 986 av 18 617; mest «Krasj: siden stoppet mens den var på skjermen»). Det er grunnlinja en kanari måles mot, og den er høy.
- **En ny utgave tas raskt i bruk:** over de 17 slippene siste 20 døgn var 83 % av øktene på den nye versjonen den første timen etter slippet (1 340 av 1 608), 86 % de to første timene. Siden hentes fra nettet først, så en spiller i kanarien har den nye utgaven ved neste åpning.

Det gir:

| | Verdi | Hvorfor |
|---|---|---|
| Andel | **50 %** | Antallet økter som rammes før en feil oppdages, er omtrent det samme uansett andel (en ny feiltype trekker etter 3 økter, krasjraten trenger et visst antall økter), mens tida til avgjørelsen er omvendt proporsjonal med andelen. 50 % gir også den beste sammenlikningen (like store grupper). 25 % ville gitt det dobbelte i tid og samme skade før oppdagelse. |
| Minst økter i kanarien før «til alle» | **60** | Med grunnlinja 10,7 % trekker regelen ved 16 alvorlige av 60 (27 %). Sjansen for falsk alarm på en frisk utgave er 0,04 %; en utgave med tre ganger så mange krasj fanges i 85 % av tilfellene, fem ganger i alle. **En dobling fanges bare i 20 %**: så mye sier 60 økter, og mer trafikk har vi ikke på en time. |
| Tidligst til alle | **60 min** | På dagtid gir 50 % × 83 % rundt 50–63 kanariøkter den første timen, så 60 økter nås etter 60–75 minutter (start kl. 07: rundt 87 minutter). |
| Senest avgjort | **150 min** | `brems_tall` leser høyst tre timer bakover; uten nok økter da rulles kanarien tilbake. |
| Timene en kanari startes | **07–22** | Starter den 02–05, tar 60 økter 3,5–5 timer selv med 50 %. Om natta går rettingen derfor til alle som i dag, med nødbremsen etter; da rammer en feil 25–60 økter i timen, omtrent det en kanari rammer om dagen. |

Avgjørelsen (`vurder_kanari` i `tools/server/vakt/brems.py`): tilbake straks når en alvorlig feilmelding som den stabile utgaven verken har nå eller hadde døgnet før, har rammet 3 kanariøkter; tilbake når andelen økter med alvorlig feil er over 2 × de andres, minst 5 økter, og så mange ville kommet tilfeldig sjeldnere enn én gang av tusen (binomisk hale); til alle etter 60 minutter med 60 økter; ellers venter den, og går tilbake når 150 minutter er gått. Tallene er startverdier.

**Sett underveis, ikke endret:** nødbremsens egen regel (minst 20 økter, minst 5 alvorlige, over 2 × utgaven før) har med grunnlinja 10,7 % rundt 5 % sjanse for falsk alarm ved 20 økter på en frisk utgave. Det er utenfor dette steget, og tersklene er Jonas' («Tallene er startverdier»).

### G5: Dagsmeldingen og prøveuka

- Én melding til Jonas om morgenen (push og `/admin`): hva som gikk ut, hva som ble rullet tilbake, hva som venter på ham, og de fem punktene i «Ferdig når» med dagens tall. Bygges på `ukesrapport.py`.
- Prøveuka telles fra dagen G1–G4 er ute. Brytes et punkt, rettes årsaken, og uka starter på nytt.

## Valgene

1. **Hva går ut uten Jonas etter G2?**
   - **A (anbefalt):** lav og middels; Jonas beholder listen i «Det Jonas beholder». Den dekker det som ikke kan rulles tilbake, og er sjelden nok til å ikke stå i veien.
   - B: som A, og også lagring og konto som ikke endrer formatet, bak lagringsporten. Senere, etter prøveuka.
   - C: som i dag (bare lav).
2. **Svarene til spillerne:**
   - **A (anbefalt):** sendes av seg selv, unntatt svar som lover noe eller gjelder penger eller konto. Uten det kan ikke punkt 4 i «Ferdig når» holde.
   - B: agenten foreslår, Jonas eller Magnus sender (som i dag).
3. **De gamle meldingene (de ~900):**
   - **A (anbefalt):** alle får et kort svar som passer (rettet, i en sak, eller FAQ), og lukkes. Det gir spillerne svar og tømmer køen.
   - B: bare de siste 30 dagene får svar; eldre lukkes uten svar.

## Jonas' valg (11.12.2026)

«1a, 2a, 3b. Kjør på».

- **Valg 1 A:** lav og middels går ut uten klikk når sperrene i G2 holder; Jonas beholder listen i «Det Jonas beholder». Middels slippes fri når G2 er flettet, med nødbremsen som nett til G4 er ute (anbefalingen han sa ja til).
- **Valg 2 A:** svarene sendes av seg selv, unntatt de som lover noe eller gjelder penger eller konto.
- **Valg 3 B**, med to presiseringer fra samme samtale: alle gamle meldinger **leses inn i sakene** før de lukkes (stemmetallet og ønskene tas vare på), og en gammel feilmelding som faktisk er rettet, får likevel «rettet»-svaret og takk-haillen (veien finnes: `klynge.py --belonn`). Meldinger eldre enn 30 dager får ellers ikke svar.

## Det som er antatt eller usikkert

- **Brukstaket på abonnementet** er ikke kjent i tall. Driften og Jonas' egne økter deler det; 15.11.2026 sto rutinen på pause for å spare tokens. Første uka med Opus i hele kjeden måles på forbruket i hver kjøring (`costUSD` i kjøringenes resultat) og Jonas ser på bruken i claude.ai.
- **Kontroll-agenten er ikke helt uavhengig:** den kjører med de samme tilgangene som kodeagenten. G1s skjema (ingen spillertekst) og at merkelappen må komme etter siste commit, gjør det vanskelig å lure, men det egentlige nettet er nødbremsen og G4.
- **Årsaken til #989-sløyfen** er bekreftet i G1 (11.12.2026, se «Status»): notatet ventet på PR-låsen for en `hoy`-retting, og køen så bare på middels-plassen. Sperren i G1 virker uansett årsak.
- **Kanariandelen** i G4 var et anslag; den er satt fra trafikken per time 11.12.2026 («G4: andelen og tida»). At en dobling av krasjraten bare fanges i 20 % av tilfellene med 60 økter, er en grense trafikken setter.
- **Skjemaet** demper lureforsøk, men fjerner dem ikke: den lette modellen skriver feltene.
- **5 rettinger i døgnet** er et anslag på hva køen har av rettbare feil; måles i prøveuka.

## Det planen ikke gjør

- 50 rettinger i døgnet: flere agenter samtidig i egne grener og lås per fil kommer i en egen plan etter prøveuka.
- Utskilling av motoren som mal for neste spill: først når prøveuka har holdt; det spillspesifikke samles likevel på ett sted der koden skrives nå.
- Vektorsøk, en egen tjeneste på serveren for svarene.
- Endringer i flytene for ekte penger, `src/legal/` eller lagringsformatet.

## Status

- 11.12.2026, G1 (steg 219): bygget på grenen `grunnmur/g1-sloyfesperre`, som én PR mot arbeidsgrenen med `venter-pa-jonas`. **Årsaken til #989-sløyfen er bekreftet og var en annen enn antatt:** ikke «alt rettet», men notatet «Venter på PR-låsen» på en retting i en `hoy`-fil, mens køen bare holdt slike notater ute når middels-plassen var stengt (høy-plassen var stengt av PR #496). Bygget: sløyfesperren fra låsens historikk (24 timers karantene, «prøvd» etter to startede agenter på tre døgn med sak åpnet av skriptet), utfallet i låsen (`laas.py gi <utfall>`), «alt rettet» og «ikke en feil» i ett kall, oppgaven til kodeagenten fra skjemaet (`klynge.py --oppgave`), forsjekken (`krever:blender`), `OPUS_TAK` 40 talt på startede agenter, og flere rettinger per kjøring under 50 minutter. Det står i «Sløyfesperren …» i `docs/systemer/tilbakemelding-og-admin.md`. Gjenstår for G1: Jonas fletter PR-en, økta «Driftsrutine status» bytter modellen på oppgaven, og «Ferdig når» punkt 4 i G1 (over 70 % av Opus-kjøringene med PR eller lukket sak) måles første døgn etter flettingen (`python3 tools/triage/laas.py historikk`).
- 11.12.2026: planen skrevet i økta «Driftsrutine status». Klarsignal samme dag. Startmeldingene: `docs/planer/start/219.md` (G1) og `220.md` (G2). Øktene rører ikke `koen.md`; økta «Driftsrutine status» fører radene.
- 11.12.2026, G2 (steg 220) bygd på grenen `grunnmur/g2-porten`, som én PR mot arbeidsgrenen med `venter-pa-jonas` (porten, `risiko.py` og workflowene er `hoy`). Punkt (1), (2) og (4) i «Ferdig når» for G2 holder i selvtestene (`gate.py --selftest`, `risiko.py --selftest`) og på den ekte PR #523 (36 linjer, innenfor budsjettet, stoppet uten `kontroll-ok`). Punkt (3), «en middels retting som holder, flettes og slippes uten klikk», kan først sees når PR-en er flettet: porten kjører fra arbeidsgrenens kopi. `slipp.yml` måtte også endres (den krevde `lav` for `slipp/auto-*`). Budsjettet prøvd på de ti siste flettede middels-rettingene: åtte innenfor, to stoppet (#409: nytt lagret felt og nye toppnivånavn; #463: skriving til `localStorage`).
- 11.12.2026, G4 (steg 222) bygd på grenen `grunnmur/g4-kanari`, som én PR mot arbeidsgrenen med `venter-pa-jonas` (serveren og workflowene er `hoy`). Bygd: to utgaver samtidig med fast utgave per nettleser (`utgave.py`, Caddy-linjene «kanari»), avgjørelsen uten modell (`brems.py`, `vurder_kanari`), tallene fra den målte trafikken («G4: andelen og tida» over, `tools/server/kanari.json`), koblingen bak bryteren `KANARI` (av som standard) i `deploy.yml`, `slipp.yml`, `autofix.yml` og den nye `kanari.yml` (reverteringen og saken etter en tilbakerulling), og lagringssjekken (kanarien startes bare når lagringsporten har prøvd «den andre veien»). Den uavhengige kontrollen fant at kanarien aldri ville startet (feil tekst i sjekken av Caddyfilen) og ti ting til; rettet, se systemdokumentet. **Ikke prøvd:** hele Caddyfilen i serverens Caddy (snutten er prøvd i Caddy 2.8.4 av kontroll-agenten), og hele kjeden i GitHub og på serveren; det Jonas gjør, står i `docs/spill-dette/222.md` (flette, `setup.sh`, prøven på testadressen, setningen om informasjonskapselen, bryteren). Det står i «Kanarislippet» i `docs/systemer/publisering.md`. G5 leser `python3 tools/release/kanari.py dagslinje` for dagsmeldingen.
- 11.12.2026, G3 (steg 221) bygd på grenen `grunnmur/g3-svarene`, som én PR mot arbeidsgrenen med `venter-pa-jonas` (`supabase/`, porten og rutinen er `hoy`). Bygd: `docs/spill-faq.md` (57 avsnitt med kilde, kontrollert mot koden), `tools/ci/faqsjekk.py` i porten, migreringen `20261211120000_fb_auto.sql` med svarene som går av seg selv og av-bryteren i /admin, `list2` med feltene og et vindu uten ros og grunnstøtinger, `agent.py auto`, `svar` og `cases --alle`, og rutinens punkt 3 og 5. Det står i «Svarene som går av seg selv, FAQ-en og oppryddingen» i `docs/systemer/tilbakemelding-og-admin.md`. **Ingenting er sendt eller lukket:** bryteren «Automatiske svar» står av fra migreringen, og veien slås på av Jonas når PR-en er flettet, migreringen kjørt, `feedback-agent` deployet og han har sett en prøvekjøring (`docs/spill-dette/221.md`). «Besvart» er to nye kolonner, ikke en ny status (spilleren ser «Lest» og svaret). Punktene (3) og (4) i «Ferdig når» for G3 (løse ønsker under 30, ingen melding over 24 timer uten notat og svar) kan først måles når rutinen har kjørt gjennomgangen og bolkene; `list2` gir tallet `uten_svar_24t` hver time.
- 11.12.2026, G5 (steg 223) bygd på grenen `grunnmur/g5-dagsmelding`, som én PR mot arbeidsgrenen med `venter-pa-jonas` (`tools/triage/` og `tools/drift/` er `hoy`). Bygd: `tools/triage/dagsmelding.py` (uten modell, `--selftest` sett rød mot seks bevisste feil), punkt 7c i `tools/drift/RUTINE.md` (timen 07; linjene `SLIPPET STÅR` står nå i dagsmeldingen og ikke for seg i timen 08), og tilstanden for prøveuka i grenen `auto/dagsmelding`. Det står i «Dagsmeldingen og prøveuka» i `docs/systemer/tilbakemelding-og-admin.md`. **Prøvekjøringen mot ekte tall 11.12.2026 (ingenting sendt):** punkt 1 ja (7 agenter startet, ingen id tatt på nytt uten resultat), punkt 2 nei (0 rettinger nådde detstorebla.no uten klikk; #522 gikk ut i et slipp startet for hånd), punkt 3 kan ikke måles, punkt 4 kan ikke måles (`list2` er ikke deployet), punkt 5 nei (en person flettet #523, middels). **Kan ikke måles ennå:** (a) punkt 4 og bryteren «Automatiske svar» til `feedback-agent` med `list2` er deployet (G3, `docs/spill-dette/221.md`); (b) bryteren `KANARI`: repo-variabelen kan ikke leses gjennom øktenes proxy, så skriptet ser etter en kanari på detstorebla.no (`kanari.json`) i stedet; (c) punkt 3: ingen teller for tapte lagringer finnes. **Valget som er Jonas' (lagret spillerdata):** enten godta det som måles i dag som punkt 3 (ingen tilbakerulling, ingen utrulling til detstorebla.no feilet, ingen ny feiltype med lagring i feillista), eller bygge en teller i databasen (en ny funksjon ved siden av de gamle, bare tillegg). Til det er valgt, sier punkt 3 «kan ikke måles», og prøveuka starter ikke.
- 11.12.2026, G5: PR #532 flettet til arbeidsgrenen (c2f4d49e). **Jonas valgte A for punkt 3:** det som måles i dag, godtas (ingen tilbakerulling, ingen feilet utrulling til detstorebla.no, ingen ny feiltype med lagringen i feillista); bygd i `punkt3` og `nye_feiltyper` i `dagsmelding.py`, sett rød først i `--selftest`. Prøvekjøringen samme dag: punkt 3 nei (én utrulling til detstorebla.no feilet 10.12 kl. 21:25Z, i steget som laster opp VHF-reléet, ikke i lagringsporten).
