# Folkenes bevegelser: fra stilling til stilling

FB8, første del (25.12.2026). Jonas: «Se på hvordan animasjonene til mannskapet fungerer, og om det kan forbedres mye», og «Ja kjør» på de to første av fire deler. Figuren selv står i `folk-modellene.md`, arkitekturen og stegene i `docs/planer/folk-2.md`.

**Fire lag, i denne rekkefølgen:**
1. **Hva han gjør** (`workAssign`) og **hvor han står og går** (`crewSim` i `src/js/deckcrew.js`).
2. **Stillingen** (`drawWorker0` i `src/js/view3d/08-plants.js`): hvor hendene, ryggen og beina er i hver oppgave, regnet rett fra klokka. Dette laget husker ingenting, så det hopper når oppgaven skifter.
3. **Det levende laget** (`LIV` i `src/js/deckcrew.js`, nytt): gjør veien mellom stillingene hel, og legger på blikket, pusten og vekten.
4. **Leddene** (`armIk`, `ik2`, `figFromJoints` i `src/js/figpose.js`): regner ut albuer, knær og rygg.

**Tallene står bare i `LIV`.** Hver person har sin egen tilstand (`livState`, på `a.mv`), også folkene på de andre båtene.

## Overgangene (`livEase`)
- **Metoden er «inertialization»** (David Bollo, GDC 2018): på en jevn vei legges det til ingenting, så hånda er nøyaktig der arbeidet har den, uten etterslep. Der veien brytes, fortsetter hånda som den gikk, og det som er igjen, dør ut på rundt et tredels sekund. Lukket løsning, så den er lik ved 30 og 120 bilder i sekundet.
- **Et brudd** er når punktet er lenger fra «rett fram» enn `KNOCK`-tallene tillater på ett bilde.
- **Det som glir over:** hendene, hvordan håndflaten er vendt (`livTurn`), hvor i hånda grepet sitter, fingrene (`figGripMix`), albuen (`livElbow`: rundt linja fra skulder til håndledd, aldri gjennom armen), knærne, sitte og reise seg, retningen han står i, og plassen på dekket (`livPlace`).
- **Det han holder, går med hånda** (kleppen, kniven, fisken, bøtta).
- **Starter på nytt** når det har gått over 0,08 s siden han ble tegnet (altså også under 12 bilder i sekundet: farten mellom to bilder sier ingenting da), eller når han er flyttet over en halv meter (inn og ut av huset).
- **Kastes aldri forbi der han var** (`livTame`). Uten den grensa bar en treg enhet hånda 3 m av gårde og bøyde ryggen 94° (`tests/lemmer.py` fant det 25.12.2026; `folkliv` prøver 20 og 6 bilder i sekundet).

## Blikket, pusten og vekten
- **Blikket:** har oppgaven øyne (`HOLDT.eyes`), vendes hodet mot det han arbeider med (kleppspissen, snøret, garnet, ellers mellom hendene), og han ser opp en gang iblant (`livGlance`). Hodet er en fjær, så det henger litt etter.
- **Pusten** (`livBreath`) og **vekten** fra det ene beinet til det andre (`livWeight`, gjennom sjøbeina), hver i sin takt, og klokka hans går inntil 6 % fortere eller seinere enn de andres (`LIV.PACE`).
- **Skuldrene** følger hendene litt etter.
- **Ryggen er tung** (`livBack`, `LIV.BACK`): den går etter hendene i et menneskes fart, og den retter seg saktere enn den bøyes så lenge arbeidet varer. Før dukket han ned i stampen og opp igjen for hvert grep, i over 500° i sekundet.
- **Ryggen begynner samtidig med hånda.** Bøyningen ligger i stillingen (`workLow`), ikke bare i «ryggen tar resten når armen er strak»: egneren lener seg over stampen mens kroken går ned (`egnLean`, 3 s per krok, før 2,4), og bløggeren bruker 1,9 s på å hente en fisk på dørken (`DKDOWN` i `09-landing-deck.js`, før 1,0). En stilling som tar i noe langt nede, skal ha bøyningen sin der; ellers må alt skje på slutten, og hånda når ikke fram i tide. Det samme gjelder kleppen: han lener seg med den, så fremre hånd er på skaftet (før inntil 12 cm fra).
- **Hender nær brystet følger brystet** når han retter seg (`LIV.BACK.chest`). Før gikk hånda dit brystet skulle være, gjennom det, og sprang 12 cm til siden på ett bilde.
- **Nakken går med ryggen** (`LIV.HEAD.bent`, `.neck`): står han dypt bøyd, bøyes hodet videre ned mot hendene, og det holdes ikke lenger bakover enn en nakke går. Er hendene under brystet hans, bak ansiktet, ser han rett ned og inn under seg (før forbi dem, 65–80° feil). Med en fisk i hendene, kniven eller kleppen ute ser han aldri opp (før 11 % av tida).

## Hendene og juksa
**En flat hånd** på noe vannrett (rekka, bordet) peker framover og litt innover når underarmen ikke gjør det selv; før snudde hånda på rekka seg helt rundt når vekten skiftet. Rett framover gikk albuen 2 cm inn i siden (`lemmer`).

Snøret hales hånd over hånd (`HOLDT.jigup`), og han snur seg mot karet når han bløgger. Før byttet hendene plass på ett bilde, og fisken gikk gjennom kroppen hans.

**Fisken legges på sløyebordet** i en sving, med hodet i hånda og halen ut til siden (`st.gf.lay`). Før hang den på ett bilde og lå på det neste.

**Bløggingen** (`HOLDT.bleed`): fisken på dørken løftes når hånda er nede ved den (`take`), holdes nær nok brystet til at kniven når over, og kastes i karet fra hånda (`swing`). Før hoppet den opp i hånda, og der karet står 3,6 m unna, ble den sluppet 80 cm utenfor hånda.

**Kosten** (`sweep`): kosthodet svinges fra side til side, og hendene er nesten i ro foran ham. Før gikk hele kosten en halv meter sidelengs, og nederste hånd var inntil 9 cm fra skaftet (øverste 15); nå er begge innen 5.

**Mister han en fisk** (`slip`, 3,4 s): han griper etter den, retter seg opp, tørker seg i panna og tar hånda ned igjen i en bue foran ansiktet.

**Hvor fisken legges** (`fishSpot` i `deckcrew.js`): på det faste stedet (`places().drop`) når det er plass til å bøye seg der, ellers der det er mest plass, 0,6 m foran den som bløgger. Før sto den som greier garnet, oppå stedet, og bløggerens hode gikk 20 cm inn i beina hans.

## Når det er av
- **`#liv0`** i adressen slår alt av.
- **Lenger unna enn 40 m** (`LIV.FAR`).
- **Når en test holder klokka** (`SJOBEIN.test.T` eller `.t`): stillingen som den er, bare med blikket på arbeidet. Derfor måler `folk2maal`, `lemmer` og `sjobein` stillingene selv, uten overgangene. (Stillingene for egning, agnrensing og bløgging er endret, se «Ryggen begynner samtidig med hånda».)

## Målt (sjark, stille sjø, 120 steg i sekundet, `tests/folkliv.py`)
| | Før | Nå |
|---|---|---|
| Største hopp på ett bilde, hånd | 57 cm | 5 cm |
| Største hopp på ett bilde, hode | 50 cm | 3 cm |
| Største hopp på ett bilde, albue | 51 cm | 6 cm |
| Antall hopp over 8 cm i de seks scenene (rundt 5 personminutter) | 480–560 | 0 |
| Fra ansiktets retning til nærmeste hånd, i snitt over oppgavene | 68° | 30–32° |
| Den som lener seg: halve sekunder der hodet er helt stille | 94 % | 9 % |
| Ryggens største fart, egning | 515–635° i sekundet | 85° |
| Ryggens største fart, bløgging av en fisk på dørken | 309° i sekundet | 122° |
| Hakk ned og opp innen 0,3 s, alle oppgavene | 33 | 0 |
| To i pause, samvariasjon (1 er helt likt) | 1,00 | høyst 0,78 |
| Regnetid per figur (`#liv0` mot på, samme side) | 0,12–0,17 ms | 0,14–0,19 ms |

**Hånda bruker tid på veien:** den er på vei til neste grep (over 3 cm fra stillingens punkt) rundt 17 % av tida. Er den framme, er den mer enn 3 cm for kort 10 % av tida ved bløgging (på vei ned til dørken) og 7 % ved boting, ellers 2 % eller mindre.

## Når to møtes på dekket (`giveWay`, `crowd`, `queue` og `clearWay` i `src/js/deckcrew.js`)

Tallene står i `WAY`.

- **Ruta** (`crowd`): `deckPath` får en kostnad på cellene nær dem som står, mer jo nærmere. Finnes det en annen vei, tar han den; ellers går han på den siden med mest plass.
- **Forbi en som står, eller som kommer mot ham** (`giveWay`): han ser ham en drøy meter foran seg (to meter når begge går), går til siden med inntil en halv meter mellom dem, og tilbake på sin egen vei. De to blir enige om hver sin side. Er det trangt, snur han siden til og går saktere til det er plass.
- **Siden til** går han 40 % saktere (`WAY.side`; ikke den som bærer), og steget sidelengs er 35 % kortere enn framover (`FOT.SIDE`). Ellers rakk ikke beina, og foten som sto, skled 2 cm.
- **Samme vei** (`queue`): han holder 60 cm til den foran. Gjennom døra går de én om gangen (`doorFree`).
- **Der det ikke er plass til to** (`clearWay`): han som skal til å gå, regner ut hvor de møtes. Han tar en annen vei når den er høyst 4 m lengre, ellers venter han til den andre er forbi (høyst 4,5 s, så ingen blir stående).
- **Den som bærer en stamp, går først** (`lugs`): utenom dem som står, men uten å vente eller gå saktere; de andre viker. Uten det kom stampen for sent fram på Sjark NY og hoppet på plass (`stamperinne`). Nærmere enn 20 cm mens hen bærer: 9 av 617 (før 514 av 710).

Før dyttet spillet dem 3 cm fra hverandre **per bilde**: 4,8 m/s et øyeblikk på en rask skjerm, og tvers gjennom hverandre likevel.

| `tests/crewwalk.py` | Før | Nå |
|---|---|---|
| Forbi en som står: største fart, minste avstand | 4,8 m/s, 10 cm | 1,4 m/s, 38 cm |
| Alle bytter plass samtidig, fire båter: nærmere enn 20 cm | 106 av 280 | rundt 50 av 300 |
| Regnetid per steg i snitt, samme prøve (utenfor testen) | 0,08–0,39 ms | 0,12–0,46 ms |

De som står igjen, møtes i den smale gangen langs huset på de minste båtene (0,6 m) og smyger seg forbi hverandre.

**Resten av gangen er ikke rørt** (del 3): steglengden og armene er som før.

**Testene:** `tests/unit/folkliv.test.mjs` (regnestykkene) og `tests/folkliv.py` (leddene slik de tegnes; `KYST_LIV=0` er «før», og er rød).
