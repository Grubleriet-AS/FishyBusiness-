# Parallelle prøver av den installerbare appen (277)

Kjør `python3 tests/run.py smoke swinstall swcacheput pwatest`. Testene bruker Chromium på lokal HTTP, med hver sin opprinnelse. De to første kan kjøre samtidig. Kontroller at installasjonen, brutte svar, ny åpning uten nett og utførsel og innlesing av en lagringskode fortsatt prøves.

Alle tre setter sin egen `KYST_DIST` gjennom `_pwa` før `_env` starter filserveren. `build.mjs` erstatter mappene med data og kart. To samtidige bygg skal derfor aldri lese og skrive samme mappe. Hver prosess holder sitt bygg til nettleseren er ferdig. Beregn plass til to kopier ved parallell kjøring, også når hele kystkartet er installert. Et avbrutt bygg, manglende index.html eller manglende sw.js skal stoppe testen før nettleseren åpnes.

I installasjonsprøven kan arbeideren bli aktiv mens nettleseren leser lista over mellomlagrede filer. Les status før lista. Blir den aktiv underveis, leses begge på nytt i neste runde. En arbeider som allerede er aktiv og mangler nødvendige filer, skal fortsatt gi rødt.

## Slik etterprøves isolasjonen uten å bygge

Fra rotmappa, med samme Python-miljø som testene. Dette fanger byggkommandoen i hver prosess og sammenligner målet med filserverens mappe. Før endringen var alle tre stiene dist-pwa.

```bash
for script in swinstall swcacheput pwatest; do
  python3 - "$script" <<'PY'
import os, runpy, sys
from pathlib import Path
from unittest.mock import patch
root = Path.cwd()
sys.path.insert(0, str(root / 'tests'))
def capture(cmd, **kw):
    assert cmd == ['node', 'build.mjs']
    env = kw['env']
    path = Path(env.get('KYST_DIST', root / 'dist-pwa'))
    assert env['KYST_PWA'] == '1' and path == Path(os.environ['KYST_DIST'])
    print(path)
    raise SystemExit(0)
with patch('subprocess.run', side_effect=capture):
    runpy.run_path(str(root / 'tests' / (sys.argv[1] + '.py')), run_name='__main__')
PY
done | sort -u | awk '{print} END {exit NR != 3}'
```

## Prøv at en aktivering midt i avlesningen ikke gir et gammelt svar

Kjør med Node fra rotmappa. Første lesing begynner før aktivering. Neste lesing skal vise både aktiv arbeider og den ferdige fila. Med den gamle sjekken var arbeideren aktiv allerede i første svar, sammen med ei tom liste.

```bash
node <<'JS'
const state = eval(require('node:fs').readFileSync('tests/swinstall.py', 'utf8').split('STATE = """')[1].split('"""')[0])
const reg = {active: null, installing: {}}
Object.defineProperty(globalThis, 'navigator', {value: {serviceWorker: {getRegistration: async () => reg}}})
globalThis.caches = {keys: async () => ['kyst-page-1'], open: async () => ({keys: async () => {
  const copy = reg.active ? [{url: 'https://example.org/index.html'}] : []
  reg.active = {}
  reg.installing = null
  return copy
}})}
async function test() {
  const first = await state(), last = await state()
  console.log(first, last)
  if (first.active || !last.active || !last.keys.includes('/index.html')) process.exitCode = 1
}
test()
JS
```
