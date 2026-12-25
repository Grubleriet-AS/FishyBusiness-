---
name: kontroll
description: Krysskontroll før levering: modellen som ikke bygde, kontrollerer. Codex går gjennom Claude Codes PR (@codex review); svarer den ikke, er en fersk Claude-agent med endringen og «Ferdig når»-punktene reserven. Brukes i /lever når et steg har endret src/.
---

# /kontroll

En økt som vurderer sitt eget arbeid, finner sjelden hullene selv (Jonas 12.11.2026, `docs/utviklingsplan.md` D10). Fra 15.12.2026 (V1 A i `docs/planer/feilsporing-og-samarbeid.md`, Jonas: «Ja til alle tre») kontrollerer modellen som ikke bygde: Codex kontrollerer Claude Code, og Claude Code kontrollerer Codex (Driften, `tools/triage/kryss.py`). En annen modellfamilie deler ikke blindsonene til den som skrev koden. Kontrollen tas etter lukkerunden i `/lever`, når steget har endret `src/`. Ikke for rene dokumentendringer.

**Codex' tre krav, alltid:** kontrollen gjelder den nøyaktige commiten som flettes; kode endret etter kontrollen kontrolleres på nytt; et nei fra Codex overstyres aldri av reserven, bare av Jonas.

## Hovedveien: Codex

1. **PR-en.** Push øktas gren og åpne en PR mot arbeidsgrenen (`gh api repos/Grubleriet-AS/FishyBusiness-/pulls -f base=ccr-5e1ba2f4-pusvyd -f head=<grenen> …`). Beskrivelsen av en vanlig Claude-PR har en egen linje `bygget-av: claude`, stegnummeret, «Ferdig når»-punktene ordrett, `filer: …`, `risiko: <klassen fra tools/ci/risiko.py>` og avsnittet «Berørte systemer» (`CLAUDE.md`, «Følg informasjonen hele veien»): hver del som leser det steget endret, og hvordan den er sjekket. Når du er ferdig med endringene på en vanlig `claude/`-gren fra dette repoet, overleverer du første retting til Driften med en egen linje `retting: driften <hele commit-id-en>` i beskrivelsen. Skriv ett nøyaktig filnavn per oppføring på `filer:`. Utkast og `autofix` har ingen slik overlevering. Fra overleveringen er du leser og følger opp dommen. Du starter aldri egen retting, heller ikke om Driften venter på kapasitet. Skriv så kommentaren `@codex review` på PR-en, og abonner på PR-en (`subscribe_pr_activity`), så svaret kommer som en hendelse.
2. **Dommen** for den commiten som skal flettes: hent PR-ens siste `head.sha` fra GitHub som `S` og hent kommentarene og gjennomgangene til to filer i scratchpad (`issues/<N>/comments` og `pulls/<N>/reviews`, alle sidene) og kjør `python3 tools/autofix/codexdom.py --dom kom.json --reviews rev.json --sha "$S"`. Bare `CODEX: JA <hele commiten>` er et ja.
3. **JA:** hent siste commit fra GitHub på nytt og sjekk at dommen gjelder den, også etter at Driften har pushet. En bestilt ekstra gjennomgang meldes på PR-en med `ekstra kontroll pågår` og kvitteres ut der når ferdig. Vent så lenge en kontroll pågår. Deretter videre i `/lever`. Steget flettes inn i arbeidsgrenen som PR-en (lav og middels av økta; `hoy` venter på Jonas' klikk eller hans ja i økta). Commiten som flettes, må være den som fikk ja: kommer det en commit til, er det et nytt `@codex review` og en ny dom.
4. **NEI:** Ved overlevering retter bare Driften (punkt 6c). Følg PR-en til ny dom. Hent endringen og sjekk testene før levering av den nye commiten. Ved jobb som har stoppet, gi Jonas beskjed. Behold overleveringslinjen uendret når Driften har pushet rettingen. Pusher du selv en commit før Driften har tatt PR-en (for eksempel arbeidsgrenen flettet inn), bytter du commit-id-en i linja til den nye, ellers står PR-en. Har PR-en stått en time etter et nei, viser `python3 tools/triage/kryss_claude.py --liste` grunnen (`STÅR N S <grunn>`, bare lesing): si den til Jonas. Ved avbrudd eller andre nei går saken til Jonas. Før eventuell manuell overtakelse etter hans ja, fjern overleveringslinjen og bekreft at ingen retting holder låsen. Uten overlevering og ved første nei gjelder lukkerunden: rett dem, kjør testene for det som ble rettet, push, og be om `@codex review` på nytt. Er du uenig i et funn, svar på det i PR-en med fil og linje, og si det til Jonas; et funn forsvinner ikke stille. **Nei for andre gang** (`RUNDE 2` eller mer, eller to nei på samme punkt): spør Jonas med spørsmålsverktøyet, med funnet og ditt syn. Reserven kan ikke snu et nei.

## Reserven: når Codex ikke svarer

Svarer ikke Codex på 30 minutter etter `@codex review` (kvoten i abonnementet er brukt opp, appen er nede, `CODEX: INGEN` med en grunn som ikke går over), tas kontrollen av en fersk Claude-agent:

1. **Skriv endringen til en fil** i scratchpad: `git diff $(git merge-base origin/ccr-5e1ba2f4-pusvyd HEAD)` (pluss det som ikke er committet), og lista over filene.
2. **Start én fersk agent** (`Agent`, vanlig type, ikke `fork`: den skal ikke arve det økta mener). Briefen inneholder bare:
   - «Ferdig når»-punktene fra `docs/planer/start/<steg>.md` (eller fra øktas første melding når steget ikke har en startmelding), ordrett, og stien til planens kapittel og systemdokumentet;
   - stien til diff-fila og fillista;
   - oppgaven: «For hvert punkt: vis med fil og linje at det holder, eller si hva som mangler. Følg så det endringen endrer som andre deler leser (et format, et felt, en melding, en feilkode, en merkelapp), med `grep` i hele repoet, også `tools/` og `.github/workflows/`, til hver leser, og si om hver tåler endringen. Let så etter feil i endringen: grensetilfeller, hele kysten og ikke bare Senja, en lagring uten de nye feltene, tiden som går mens spillet er lukket, begge formater, og om en regel i `CLAUDE.md` er brutt. Svar med en liste: punkt, holder eller holder ikke, bevis. Ikke gjengi diffen. Ikke foreslå nytt arbeid utenfor steget.»
   - **Aldri** øktas egen oppsummering, hva den mener er svakt, eller hva den tror svaret er.
3. **Funn fra reserven** går til Jonas ved overlevering. Driften krever et faktisk nei fra Codex. Uten overlevering tas lukkerunden som under NEI over.
4. **Kommer Codex' dom senere**, gjelder den: et nei etter at steget er flettet, rettes i en ny commit med ny `@codex review`, eller går til Jonas. Skriv i PR-en at reserven ble brukt og hvorfor.

## Meldingen til Jonas

Én linje: hvem som kontrollerte (Codex, eller reserven og hvorfor), hvilken commit, hva som ble funnet, og hva som ble rettet.

Én kontroll per steg, ikke én per commit; men en commit etter kontrollen trenger ny dom. Båtmodellene bruker sensoren sin (`/blender`) i stedet. `/code-review` i rutinens port leter etter kodefeil; kontrollen spør om steget er *ferdig*. Rutinens automatiske rettinger har sin egen gang (`tools/autofix/kontroll.md` og `kontroll-codex.md`).
