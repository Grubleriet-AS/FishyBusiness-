# Den andre kontrollen av en automatisk retting: Codex, en modell av en annen familie (K1, 15.12.2026)

Jonas 15.12.2026: «Jeg sitter egentlig bare å endrer merkelapper til jonas-har-sett og eller sier til claude helt ukritisk "flett, du har lov" fordi arbeidsmengden er så stor.» Og om veien: «nå har jeg et chatgpt abonnement med tilgang til codex og dermed må vi klare å bruke dette.» Planen: `docs/planer/grunnmuren-2.md` (K1). Jonas valgte samme dag: vetorett på middels, i tillegg til den første kontrollen, og ingen skyggeperiode.

Den første kontrollen (`tools/autofix/kontroll.md`, merkelappen `kontroll-ok`) er Claude som kontrollerer Claude. Denne er Codex: en annen modellfamilie, med andre blindsoner. Med bryteren på må begge si ja før en middels retting går ut uten Jonas.

## Slik går den

Codex går gjennom PR-en selv, som OpenAIs egen GitHub-app (`chatgpt-codex-connector[bot]`), på ChatGPT-abonnementet. Ingen API-nøkkel, og ingen jobb hos oss kjører en modell. Repoet er koblet til i Codex-innstillingene (chatgpt.com/codex), med kodegjennomgang slått på.

1. Koordinatoren (Driften) skriver kommentaren `@codex review` på PR-en. Codex leser «Review guidelines» i `AGENTS.md` (arbeidsgrenens), diffen og koden rundt.
2. Codex svarer i løpet av noen minutter (fem på PR #707). **Fant den ingenting:** et sammendrag med en maskinlinje (`codex-review-state:v1`, med hele commit-nummeret, `status: completed` og `has_any_findings: false`), en kvittering («Didn't find any major issues», «Reviewed commit») og en 👍. **Fant den noe:** en gjennomgang på PR-en med kommentarene.
3. `.github/workflows/kontroll-codex.yml` starter når appen skriver, leser svaret med `tools/autofix/codexdom.py` og setter `codex-ok` eller `codex-nei`. Funn for andre gang (på en ny commit): `venter-pa-jonas`.
4. En ny commit tar begge merkelappene av. Koordinatoren ber om en ny gjennomgang med `@codex review`.

**Porten stoler ikke på merkelappene.** Med repovariabelen `CODEX_KONTROLL` på `on` leser `tools/autofix/gate.py` (`codex_dom`) selv det appen skrev, og sier ja bare når alt dette holder for akkurat den commiten som skal ut:

- appens tilstand sier ferdig og ingen funn for hele commit-nummeret;
- appens kvittering for commiten står urørt (ikke endret etter at den ble skrevet) og er nyere enn siste push;
- appen har ingen gjennomgang med funn på commiten.

Alt annet er «ingen dom», og rettingen venter på Jonas. Uten bryteren er alt som før.

## Hva denne kontrollen er, og hva den ikke er

- **Den kan bare stoppe.** Et ja slipper ingenting forbi klassene i `risiko.py`, budsjettet, testene, den første kontrollen eller prøven på `/auto/`. På `hoy` er svaret bare til opplysning for Jonas.
- **Kontrolløren har sin egen identitet.** Bare OpenAIs app kan skrive en kommentar eller en gjennomgang under sitt navn. Den som har skrivetilgang, kan endre teksten i en annens kommentar; derfor må kvitteringen være urørt. Sammendraget endrer appen selv, så det alene er aldri nok.
- **Vi styrer den bare gjennom retningslinjene i `AGENTS.md`.** Den svarer ikke på sju faste spørsmål, og den flagger bare de to øverste alvorlighetsgradene. Kravet om ordrett sitat ved regelbrudd står i retningslinjene, men ingen maskin håndhever det.
- **Den ser PR-beskrivelsen,** som kodeagenten har skrevet. Den første kontrollen får den ikke. Retningslinjene sier at slik tekst er data, og at diffen skal gjøre det beskrivelsen sier og ikke mer.
- **Ordlyden er OpenAIs.** Endrer de maskinlinja eller kvitteringen, leser `codexdom.py` «ingen dom», og rettingene venter på Jonas til leseren er rettet. Aldri et ja på noe den ikke kjenner igjen. Formatet er lest av PR #707, 15.12.2026, og svaret med funn av PR #659 samme dag (en gjennomgang `COMMENTED` med funnet som linjekommentar; workflowen satte `codex-nei`).
- **Kvoten er Jonas' abonnement.** Hver gjennomgang teller mot bruksgrensene der. Er kvoten brukt opp, kommer ingen dom, og rettingene venter på Jonas.
- **Codex går også gjennom andre PR-er** når de åpnes (innstillingen hos OpenAI). Det bruker kvote, men workflowen merker bare PR-er med `autofix`.
- **Ikke målt:** hvor ofte den tar feil, vet vi ikke før den har gått en stund (Jonas valgte bort skyggeperioden). Derfor kommer den i tillegg til det som finnes. Ukesrapporten teller rettinger med dom, med nei, flettet etter et nei, og sluppet etter et ja og siden reversert.
- **Det den ikke ser:** det samme som den første kontrollen ikke ser (se «Hva kontrollen er» i `kontroll.md`), og stille feil i økonomi og balanse.

## Krysskontrollen i øktene (steg 258, 15.12.2026)

Jonas valgte V1 A (`docs/planer/feilsporing-og-samarbeid.md`): den som ikke bygde, kontrollerer, også i økter og ikke bare i rutinens rettinger.

- **Claude Codes økter:** et steg som har endret `src/`, leveres som PR mot arbeidsgrenen med `@codex review` (`/kontroll`). Økta leser dommen selv med `codexdom.py` for den commiten den skal flette; workflowen setter merkelappene bare på `autofix`, og porten er ikke med (økta fletter, eller Jonas for `hoy`).
- **Codex' PR-er:** Claude Code kontrollerer dem gjennom Driften (`tools/drift/RUTINE.md` punkt 6b, `tools/triage/kryss.py`), med merkelappene `kontroll-claude-ok` og `kontroll-claude-nei` og en maskinlinje for hele commit-nummeret. Jonas bærer ingen beskjeder mellom dem.
- **Reserven:** svarer ikke den andre modellen (Codex på 30 minutter i en økt; Driften tar ikke Codex' PR fordi den står på pause eller Opus-taket er brukt), kontrollerer en fersk agent av samme modell som bygde. **Et nei fra den andre modellen overstyres aldri av reserven,** bare av Jonas, og en dom som kommer etter reserven, gjelder.
- **Den nøyaktige commiten:** begge veier leser dommen for hele commit-nummeret, og en ny commit trenger ny dom.

## Vanlige Claude-PR-er (FS8, steg 265)

`/kontroll` ber uttrykkelig om `@codex review`. På en vanlig PR setter vi aldri `autofix`. `kontroll-codex.yml` merker bare automatiske rettinger. Driften 6c leser derfor appens dom med `codexdom.dom` direkte for siste commit. Første nei kan gi én retting på PR-ens egen gren. Neste nei gir `venter-pa-jonas`. Ingen av disse handlingene gir adgang til fletting eller slipp.

- `bygget-av: claude` angir opphav. `retting: driften <40 tegn>` overleverer første retting av akkurat den commiten. Uten denne linjen beholder byggeren arbeidet. En PR fra et annet repo eller en PR som venter på Jonas, står i ro uten et ord. En overlevert PR med nei som ellers ikke kan tas (et utkast, en uklar linje i beskrivelsen, en eldre commit i overleveringen, en fil en annen PR har), kommer på lista som `STÅR N S <grunn>`, så Jonas får vite det. Ved samme fil beholder den eldste PR-en den, som i `prlaas.py --reservasjoner`; en yngre PR eller et utkast stopper ikke en eldre. Ord uten punktum eller skråstrek på `filer:` regnes ikke som filer.
- `python3 tools/triage/kryss_claude.py --liste` viser kandidatene uten å skrive til GitHub. `--liste --merk` merker dem som må vente på Jonas. Se `tools/drift/RUTINE.md` 6c for hele kjøringen.
- `auto/kjorer` får én post per forsøk (`driften fs8 N S T`). S er den kontrollerte commiten og T er en tilfeldig id som skiller to samtidige låseforsøk. Historikken hindrer ny start på samme PR etter avbrudd, så den må være hel: skriptet henter den dypere når klonen er grunn, og stopper når det ikke går. Ved mistet lås kan den gamle kjøringen verken publisere eller frigi den nye låsen.
- `python3 tools/triage/kryss_claude.py --selftest` bruker to lokale kloner, et midlertidig Git-repo og simulerte GitHub-svar. Ingen modell startes.
