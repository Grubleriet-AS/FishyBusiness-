# Eierskiftet til Industrispill AS: det bare Jonas kan gjøre (07.12.2026)

Repoet er byttet fra enkeltpersonforetaket til Industrispill AS (org.nr. 938 952 353, datterselskap av Grubleriet AS 938 869 138, kontakt `jonas@grubleriet.no`): Kontakt, Vilkår, Personvern, Kilder, «Om spillet» og admin-lenkene. Det som står under, ligger utenfor repoet og kan ikke gjøres fra en økt.

**Rekkefølgen betyr noe:** vilkårene sier nå at Industrispill AS selger. Flett PR-en og slipp den samtidig med at Stripe-kontoen er selskapets (punkt 1), så selgeren i vilkårene og selgeren på kvitteringen er den samme.

## Ekte penger og juss

1. **Stripe.** Kontoen ble satt opp på enkeltpersonforetaket (Jonas 11.11.2026). Stripe krever som regel en ny konto for en ny juridisk enhet. Det som må over: Business details (Industrispill AS, 938 952 353, adressen), utbetalingskontoen, navnet og støtteadressen på kvitteringene og kassen (`jonas@grubleriet.no`), teksten på kontoutskriften, og nye nøkler i Supabase: `STRIPE_SECRET_KEY` og `STRIPE_WEBHOOK_SECRET` (produksjon og testprosjektet), med et nytt webhook-endepunkt. Produktene og prisene i den gamle kontoen følger ikke med.
2. **MVA.** Sjekk at Industrispill AS er registrert i Merverdiavgiftsregisteret før salget går på selskapet (fanen «Registre» i Enhetsregisteret; grensen er 50 000 kr på tolv måneder), og legg registreringen for Norge inn i Stripe Tax på den nye kontoen. `STRIPE_TAX` står alt i Supabase. Ta det med regnskapsføreren.
3. **Overdragelsen selv.** Avtalen mellom foretaket og selskapet bør si at selskapet overtar spillet, kontoene, kjøpene som er gjort (også angrerett og reklamasjoner på dem) og behandlingen av personopplysningene.
4. **Varsling av spillerne.** Du valgte «Bare bytt navnene». Vilkårene § 13 lover 30 dagers varsel i spillet for vesentlige endringer, og personvernerklæringen lover varsel før vesentlige endringer; en ny avtalepart og behandlingsansvarlig kan regnes som det. Vil du ha et kort øverst på sidene eller en melding i spillet likevel, er det en liten jobb: si fra.
5. **Databehandleravtalene** må stå på Industrispill AS: Supabase, WorkOS, Stripe, Hetzner, GitHub (organisasjonen Grubleriet-AS, ikke den personlige kontoen) og Anthropic.

## Kontoer og det spillerne kan se

6. **Innloggingen (WorkOS AuthKit og Google).** Navnet, logoen og støtteadressen i WorkOS, og «Developer contact information» og eieren av samtykkeskjermen i Google Cloud: en privat Gmail-adresse der vises for spillerne når de logger inn med Google.
7. **Domenet detstorebla.no (Norid).** Sjekk hvem som står som abonnent i Norids oppslag, og flytt abonnementet til Industrispill AS hos registraren.
8. **Supabase, Hetzner og Google Cloud (Gemini-nøkkelen):** eieren og fakturamottakeren. `VAPID_SUBJECT` i Supabase (push) bør være `https://detstorebla.no` eller `mailto:jonas@grubleriet.no`, ikke en privat adresse.
9. **Sosiale medier** (Discord, TikTok `@det.store.bla`, Instagram `detstorebla.no`): kontaktadressen og eventuelt «drevet av» i profilene.
10. **Den gamle e-postadressen** (`jonas@havbruksdrift.no`) står i eldre versjoner av sidene og kan stå hos spillere som har skrevet før: la den videresende til `jonas@grubleriet.no` en god stund.
11. **GitHub Pages.** Den gamle adressen `average01101010.github.io/FishyBusiness-/` serveres ikke lenger av dette repoet (det ligger under organisasjonen); flyttesiden «Spillet har flyttet» med «Kopier lagringen» virker derfor ikke lenger for dem som spilte der før 10.11.2026. Skal den virke, må den legges ut fra den private kontoen igjen.
12. **Repoet er offentlig.** Historikken i git har fortsatt foretaksnavnet, det gamle organisasjonsnummeret og commit-adresser (en privat Gmail-adresse på 48 commits). Det kan bare fjernes ved å skrive om historikken eller gjøre repoet privat; kartreleasene som kildesiden lenker til (ODbL), må da ligge åpent et annet sted. Si fra om det skal gjøres.
13. **Tekster i databasen: sjekket 07.12.2026, ingenting å gjøre.** Et søk i produksjonen etter det gamle foretaksnavnet, organisasjonsnummeret og den gamle GitHub-kontoen i alle tekstkolonner (uten lagringene og hendelsesloggene) ga 0 treff i det spillerne ser, også i de 149 svarene på tilbakemeldinger. De eneste treffene er PR-lenker til den gamle GitHub-kontoen i feilrettingsrapportene i /admin (`agent_runs`), som bare du ser og som GitHub videresender.
14. **`SITES` i `shop-checkout`** har fortsatt `https://average01101010.github.io` som tillatt adresse å sende kjøperen tilbake til. Spillerne ser den ikke. Den er ikke tatt ut nå, fordi det krever en ny utrulling av betalingsfunksjonen i produksjon og ville stoppet nattslippet til det var gjort; ta den ut neste gang funksjonen endres likevel.
