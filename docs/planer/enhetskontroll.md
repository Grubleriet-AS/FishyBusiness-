# Steg 273 · Hva betyr en grønn enhetstest?

Kjør `node tests/unit/run.mjs planly planlaas` for turen i ly og låsen, eller `node tests/unit/run.mjs` for hele kjernen. Hver angitt del av et filnavn må gi treff. Kjøreren skal stoppe med kode 2 ved feil i utvalget, også når andre navn finnes.

Før endringen ga en tom test og en som kalte console.error før en vellykket sjekk, til sammen 1 OK, 0 FEIL og kode 0. Nå må hver fil gjøre minst én sjekk. En konsollfeil gir rødt selv når spillet fanger feilen og klarer å fortsette. FEIL-linja med filnavn går til standardutskriften der tests/run.py leser den. Varsler forblir synlige i loggen.

## Kontroller selve kjøreren

Kjør fra roten med Bash. Prøvene ligger i en egen midlertidig mappe slik at en bevisst feil aldri havner i den ordinære testlista.

```bash
set -eu
d=$(mktemp -d)
mkdir -p "$d/tests/unit"
ln -s "$PWD/src" "$PWD/tools" "$d/"
cp tests/unit/run.mjs "$d/tests/unit/"
echo "export default t => t.ok(true, 'grønn')" > "$d/tests/unit/gronn.test.mjs"
echo "export default t => {}" > "$d/tests/unit/tom.test.mjs"
echo "export default t => { console.error('prøve'); t.ok(true, 'kjørt'); }" > "$d/tests/unit/logg.test.mjs"
run="$d/tests/unit/run.mjs"
node "$run" gronn
rc=0
node "$run" gronn ukjentnavn || rc=$?
test "$rc" = 2
rc=0
node "$run" > "$d/resultat" || rc=$?
test "$rc" = 1
grep '^FEIL tom:' "$d/resultat"
grep '^FEIL logg:' "$d/resultat"
grep '2 OK, 2 FEIL i 3 filer' "$d/resultat"
```

## Driftsplanen i uvær

Den gamle prøven ga sju OK selv om ti oppslag mot manglende kart kastet TypeError. Begge turene endte på reserveveien. Med den strengere kjøreren ga den uendrede prøven ti FEIL.

Prøven av hvem som eier turen, gir nå rutesøket to bestemte svar. Ved manglende lei skal båten beholde driftsplanen på reserveveien. Ved funnet lei skal den beholde planen og følge mellompunktet til nærmeste kai. Prøven sjekker også hvem som eier returen når planen er slått av, satt på vent eller mangler. Selve sjøkartet, leia og båtfysikken må fortsatt prøves med kartpakker i nettleseren.
