# The Cold Blue · første invitasjon, 22. desember 2026

Jonas 22.12.2026 «Jobb videre med den utenlanske lanseringen av the cold blue. Jeg tenker vi må lansere ganske snart.» [Planen](../planer/the-cold-blue.md) har invitasjonen, tall fra før deling og foreslått tidspunkt. Ingen ny beslutning om dato eller markedsføring. Se også [skyen og felles verden](skyen-og-felles-verden.md) om samme konto på to adresser.

## Fra deling til første tur

- Ved deling leser tjenesten Open Graph-feltene i HTML før spillet kjører. Søk leser hovedadresse og språklenker. `build.mjs` gir forsiden på hvert domene sin egen hovedadresse, og begge viser til hverandre. Engelsk er standard for andre språk, som i håndboka. Testkanalen og enkeltfilen får ingen slike lenker. Engelsk beskrivelse kommer fra appmanifestet. Den og delingstittelen inngår i versjonen.
- På en treg forbindelse kan fremdriftslinja og første tips komme før spilltilstanden er lest. `ldEn` i `11-boot.js` bruker `cloudLang` fra innloggingen. Fram til spillerens eget valg er lastet, avgjør adressen. `tests/spillnavn.py` holder igjen kartet på begge adresser, leser status og tips, slipper gjennom kartet og prøver også spillerens språkbytte.
- `tools/handbok/nett.mjs` bygger sidene under /handbook og /handbok. `tests/handboknett.py` leser bunnteksten på hver side. Engelsk peker til /privacy, /terms og /contact. «Open in the game» åpner emnet for en spiller som er i gang. En ny spiller begynner med brevet fra far.

## Hva prøven dekker

På publisert utgave var bunnlenkene norske. Under første tur i en lokal kopi av .com kom det også et norsk tips mens kartet ble lastet. De nye sjekkene fant begge feil før retting. Turen i kartvisning bruker samme veiledning og språksøk som `tests/engelsk10.py` med `no3d` lagt til i nettadressen lokalt. 3D-prøven med programvaregrafikk ble avbrutt etter at båten var kommet til fiskefeltet. Ikke prøvd på iPhone. Se etter rapporter fra iOS i feillista etter deling.

En lokal prøve med testdoblene fra `tests/cloudtest.py` sjekket engelsk innlogging, vilkår og personvern, ingen statistikk før samtykke og én start med `site=com` og `lang=en` etter samtykke. `node tests/unit/run.mjs kasse` dekker engelsk kasse og retur til .com. Verken dette eller de målte kjøpene på .no bekrefter et virkelig kjøp på .com eller ordlyden i e-posten fra Link. Bruk [prøven på nettbrettet](../spill-dette/236.md) for å sjekke ekte innlogging, lagring og en eksisterende kvittering.
