"""Ett appbygg per testprosess. Importer før _env som starter filserveren."""
import os
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
# Behold mappa til prosessen er ferdig, også mens nettleseren leser fra den.
_directory = TemporaryDirectory(prefix='dsb-pwa-')
DIST = os.environ['KYST_DIST'] = _directory.name


def build(check):
    result = subprocess.run(['node', 'build.mjs'], cwd=ROOT, env=dict(os.environ, KYST_PWA='1', KYST_DIST=DIST),
                            capture_output=True, text=True)
    missing = [name for name in ('index.html', 'sw.js') if not (Path(DIST) / name).is_file()]
    ok = result.returncode == 0 and not missing
    detail = (result.stderr or result.stdout)[-300:] if result.returncode else (
        'Mangler ' + ', '.join(missing) if missing else result.stdout.strip().splitlines()[-1:])
    check(ok, 'appen bygges med KYST_PWA=1', detail)
    if not ok:
        raise SystemExit(1)
