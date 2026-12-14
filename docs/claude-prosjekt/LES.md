# Claude-prosjektet for spillerstøtte: oppsettet

Et prosjekt på claude.ai der Jonas limer inn skjermbilder fra Discord, spør hva spillerne har meldt i spillet, og får hver sak sortert med et forslag. Det som skal rettes, blir et ferdig **oppdrag** som limes inn i en Claude Code-økt på repoet. Der skjer rettingen, med testene og sperrene i repoet. Skrevet 14.12.2026.

Hvorfor delt i to: prosjektet på claude.ai er godt på bilder og samtale, men har ikke repoet, testene eller nøkkelen til feilrettingsrutinen. Claude Code har alt det. Prosjektet blir mottaket; Claude Code blir verkstedet.

## Filene

| Fil | Hva den er |
|---|---|
| `instruksjoner.md` | Teksten som limes inn som prosjektets instrukser. |
| `kunnskap-spillet.md` | Spillet, rammene for ønsker, ordene og hvilket systemdokument et tema hører til. Lastes opp som kunnskap. |
| `docs/spill-faq.md` | Det eneste prosjektet svarer spillere fra. Lastes opp som kunnskap. |
| `docs/engasjement.md` | Valgfri: grunnlaget for inntekt og engasjement, når ønsker skal vurderes grundig. |

Backloggen (`docs/BACKLOG.md`, rundt 450 kB) og kodekartet er for store til prosjektkunnskapen; Claude Code-økta leser dem.

## Oppsettet, steg for steg

1. **Lag prosjektet.** claude.ai → Projects → Create project. Navn: «Det Store Blå – spillerstøtte».
2. **Instruksene.** Åpne prosjektets instrukser og lim inn alt under streken i `instruksjoner.md`.
3. **Kunnskapen, helst fra GitHub,** så den følger repoet: «+» ved prosjektkunnskapen → GitHub → repoet `Grubleriet-AS/FishyBusiness-`, grenen `ccr-5e1ba2f4-pusvyd` (til den er flettet dit: `claude/epic-gates-gfdmg1`) → velg `docs/claude-prosjekt/kunnskap-spillet.md`, `docs/spill-faq.md` og eventuelt `docs/engasjement.md`. Trykk synk-knappen av og til (FAQ-en endres når spillet endres). Går ikke GitHub, last dem opp som filer.
4. **Supabase-koblingen** (for «hva har spillerne meldt?»): slå på Supabase i verktøymenyen i en chat i prosjektet. Prøv med «Hva har spillerne meldt de siste dagene?». Spør den om lov for hvert kall, si ja til `execute_sql` med `select public.agent_…`, og **nei** til `apply_migration`, `deploy_edge_function` og alt som endrer noe. Virker ikke koblingen i prosjektchatten, bruk `/tilbakemeldinger` i Claude Code til det i stedet.

## Slik brukes det

- **Skjermbilde fra Discord:** lim inn ett eller flere bilder, gjerne med en linje om hva du lurer på. Du får sakene sortert, med alvor og forslag.
- **«Hva har spillerne meldt?»** henter fra spillet (siste noterte og de nye), feillista og grunnstøtingene.
- **Noe skal rettes:** kopier oppdraget (kodeblokka), start en ny økt på claude.ai/code med repoet, lim inn, og legg ved skjermbildet på nytt. Økta starter med `/feilsok` eller `/okt` og følger reglene i `CLAUDE.md`.
- **Svar til en spiller:** be om et utkast; du poster det selv i Discord.

## Det prosjektet aldri gjør

- Endrer noe i databasen, svarer spillere, setter status eller gir haill. Det gjør Jonas i /admin.
- Leser spillere, lagringer eller kjøp. Bare agentfunksjonene, som fjerner e-post, telefonnummer og spiller-ID.
- Skriver brukernavn eller annet som kan kjenne igjen en spiller inn i et oppdrag (repoet er offentlig).
- Lover noe om når noe kommer, eller svarer om ekte penger og kontoer.

## Et alternativ å prøve senere

claude.ai/code har en egen prosjektfunksjon (beta) som samler Claude Code-økter med felles instrukser og repo. Der kunne mottaket og verkstedet vært ett sted, med `/tilbakemeldinger` og nøkkelen til feilrettingsrutinen. Det er ikke prøvd her, og om skjermbilder kan legges ved der, er ikke dokumentert. Instruksene i `instruksjoner.md` kan brukes der også; da kan delen om oppdraget byttes med «rett det i denne økta med `/feilsok`».
