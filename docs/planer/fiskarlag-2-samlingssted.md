# Fiskarlag 2, FL9: lagets bord i puben (steg 210)

Plan 08.12.2026, Jonas' økt. **Status: valgene er tatt (Jonas 08.12.2026, spørsmålsverktøyet): V1 A «Stambordet», V2 A (det gamle ukemålet tas bort), V3 A (B1 og B2 bygges nå), V4 A (runden koster 120 kr per medlem ved bordet). Bygges i steg 210.** Hovedplanen: `fiskarlag-2.md`. Puben: `puben-2.md` (P5 punkt 4, «Fiskarlagets bord lever», ble aldri bygd).

## Hva Jonas ba om

08.12.2026, om det gamle havnelaget i puben: «Havnelaget i puben skal navngis noe som går overens med fiskarlag-konseptet og være et samlingsted og sosial arena for fiskarlaget som er gøy og skaper engasjement».

## Hva som finnes i dag

- **Langbordet i puben** (`PANELS.lag` i `ui/09b-pub.js`, `lagHtml` i `ui/09c-pubsoc.js`): det gamle havnelaget, ett per havn. Et ukemål på 1 500 kg per medlem som har levert, 3 000 kr til hver når det nås (`lag_get`, `lag_join`), og en tavle med ti faste lapper (`lag_board`, `lag_post`). Øverst står en lenke til Fiskarlag-appen.
- **De nye lagene** (Fiskarlag 2) har ingen plass i puben. Alt skjer i appen: kanalen, uka, avtalene, ligaen, «Be laget».
- **Puben har alt** hvem som er her i kveld, hilsener, runden, kveldens skrøne, ukesquizen og live-quizen fredag kveld, fri prat, og poker.
- Sluppet kode kaller `lag_get`, `lag_join`, `lag_post` og `lag_board`. De kan ikke fjernes; de kan slutte å bli vist.

## Forslaget

Langbordet blir **lagets bord**: plassen i hver pub der medlemmene i fiskarlaget ditt møtes. Laget har ingen hjemhavn (Jonas 07.12.2026), så bordet står i alle puber, og du ser laget ditt der du er.

Fasene, hver én økt:

- **B1, bordet:** navnet og innholdet byttes. Hvem av laget som sitter i denne puben og ligger i denne havna nå, lagets uke som stolpe, ukas avtaler og ligaplassen, og lagets kanal rett på bordet (samme kanal som i appen). En spiller uten lag ser lagene som leverer i havna, med «Bli med». Det gamle havnelaget vises ikke lenger; ukene som er talt, står.
- **B2, det som skjer ved bordet:** en runde på laget (som runden i puben, bare til medlemmene som sitter her), skål når laget når et trinn eller fyller en avtale (en fast gest, sagt i kanalen), og lagets rekorder på veggen ved bordet.
- **B3, lagkveld:** live-quizen fredag kveld teller per lag: de tre beste svarene fra hvert lag ved bordene langs kysten gir lagets sum, og vinnerlaget står på tavla i alle puber uka etter. Bare heder.
- **B4, lagbord i poker** (senere, om du vil): et bord der bare medlemmer av laget sitter.

Filer: `ui/09c-pubsoc.js`, `ui/09b-pub.js`, `ui/10x-lag.js`; B2 og B3 trenger hver sin migrering (`hoy`). Tester: `pubtest`-familien, `lag2test`, `sqltest`. Måles: hvor mange medlemmer som åpner bordet per uke, linjer i kanalen skrevet fra puben, og lag med tre eller flere på live-quizen.

## Valgene

**V1. Hva skal bordet hete?**
- **A (anbefalt): «Stambordet».** *Lagets faste bord; det sier seg selv i en pub.*
- B: «Lagsbordet».
- C: «Langbordet» (som i dag).

**V2. Det gamle ukemålet i havna (3 000 kr når havnelaget når målet)?**
- **A (anbefalt): tas bort.** *Lagets uke i Fiskarlag 2 gjør det samme, bedre, og to ukemål forvirrer.* Merket «Fiskarlagets ukemål» beholder det spilleren har og teller videre når det nye laget når et trinn.
- B: beholdes som «havnas dugnad» for alle som leverer i havna, ved siden av.

**V3. Hvor mye bygges nå?**
- **A (anbefalt): B1 og B2.** *Bordet må ha noe som skjer, ellers er det bare appen en gang til.*
- B: bare B1.
- C: B1, B2 og B3.

**V4. Runden på laget: koster den spillkroner?**
- **A (anbefalt): ja, 120 kr per medlem ved bordet**, som runden i puben. *Samme regel ett sted.*
- B: gratis, én gang per kveld.

## Antatt eller usikkert

- Få medlemmer sitter i samme pub samtidig (94 lag, de fleste små). B1 viser derfor også medlemmene som ligger i havna, og kanalen gjør bordet levende uten at noen andre er der.
- Kroner mellom spillere flyttes ikke: runden betales til spillet, ikke til medlemmene.

## Planen gjør ikke

Ingen hjemhavn, vimpel eller logo for laget. Ingenting for ekte penger. Det gamle havnelagets serverfunksjoner fjernes ikke.
