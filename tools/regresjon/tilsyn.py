#!/usr/bin/env python3
"""Read-only test inventory and cost estimate. Never starts or deselects tests.

python3 tools/regresjon/tilsyn.py [--json] [--plan src/js/ui/08-actions.js ...]
"""
import argparse
from collections import defaultdict
import json
from pathlib import Path
from statistics import median
import sys

import deler
from resultater import validate

ROOT = Path(deler.ROOT)
sys.path.insert(0, str(ROOT / 'tools/plan'))
import tester


def history(path):
    """As in run.flaky, de-duplicate by the first seven columns. Only clean heads prove mixed outcomes."""
    rows = defaultdict(list)
    seen = set()
    with path.open(encoding='utf-8') as f:
        for line in f:
            key = tuple(line.rstrip('\n').split('\t')[:7])
            if len(key) < 7 or key in seen:
                continue
            seen.add(key)
            _, _, sha, name, result, seconds, mode = key
            rows[name].append((sha, result, int(seconds), mode))
    return rows


def stats(rows):
    green = [s for _, r, s, _ in rows if r == 'OK' and s > 0]
    clean = defaultdict(set)
    for sha, status, _, _ in rows:
        if sha and not sha.endswith('+'):
            clean[sha].add(status)
    return dict(runs=len(rows), failures=sum(r == 'FEIL' for _, r, _, _ in rows),
                mixed=sorted(k for k, v in clean.items() if {'OK', 'FEIL'} <= v),
                total=sum(s for _, _, s, _ in rows), median_ok=median(green) if green else None)


def inventory():
    reg = deler.R
    scripts = {p.stem for p in (ROOT / 'tests').glob('*.py') if not p.name.startswith('_') and p.stem != 'run'}
    units = sorted(p.name for p in (ROOT / 'tests/unit').glob('*.test.mjs'))
    plans = {}
    for mode in ('prove', 'natt', 'uke'):
        plan = deler.matrix(mode, 4)
        validate(mode, plan)
        plans[mode] = sorted(test for part in plan for test in part['tester'].split())
    auto = set(plans['uke']) - {'unit'}
    hand = set(reg.HAND)
    sources = defaultdict(list)
    for file, names in reg.COVER.items():
        for name in set(names):
            if not file.startswith('tests/'):
                sources[name].append(file)
    past = history(ROOT / 'tests/historikk.tsv')
    tests = {}
    for name in sorted(scripts | hand | auto):
        group = ('solo' if name in reg.SOLO else '3d' if name in reg.D3 else
                 'lite' if name in reg.LITE else 'hand' if name in hand else 'utenfor')
        tests[name] = dict(group=group, uses_3d=name in reg.D3 or name in reg.DRAWS3D,
                           sources=sorted(sources[name]), **stats(past[name]))
    return dict(plans=plans, tests=tests, unit_files=units, unlisted=sorted(scripts - auto - hand),
                missing=sorted((auto | hand | set(sources)) - scripts - {'unit'}),
                no_source=sorted(n for n in auto if not sources[n]),
                fallback=sorted(str(p.relative_to(ROOT)) for p in (ROOT / 'src/js').rglob('*.js')
                                if str(p.relative_to(ROOT)) not in reg.COVER
                                and not str(p.relative_to(ROOT)).startswith(reg.UNIT_SRC)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--json', action='store_true')
    parser.add_argument('--plan', nargs='+', metavar='FILE')
    args = parser.parse_args()
    data = inventory()
    if args.plan:
        rows = {n: data['tests'].get(n, {}) for n in dict.fromkeys(tester.tests(args.plan))}
        if args.json:
            print(json.dumps(rows, ensure_ascii=False))
            return
        for name, row in rows.items():
            t = row.get('median_ok')
            print(f"{name:24} {'3D' if row.get('uses_3d') else '  '}  "
                  f"{str(round(t)) + ' s' if t else 'ukjent':>10}  "
                  f"{'begge utfall på samme commit' if row.get('mixed') else ''}".rstrip())
        print(f'{len(rows)} valgt. Median i sekunder for grønne kjøringer, ingen test startet.')
    elif args.json:
        print(json.dumps(data, ensure_ascii=False, indent=2))
    else:
        print(len(data['unit_files']), 'enhetstestfiler')
        for mode, names in data['plans'].items():
            print(mode, len(names), 'inkludert unit')
        for k in ('missing', 'unlisted', 'no_source', 'fallback'):
            print(k, len(data[k]), ' '.join(data[k]))
        auto = {n: data['tests'][n] for n in data['plans']['uke'] if n != 'unit'}
        print('Registrerte tester med begge utfall på samme rene commit:',
              ' '.join(sorted(n for n, r in auto.items() if r['mixed'])))
        print('Mest samlet tid i tests/historikk.tsv (sekunder, antall røde / alle):')
        for name in sorted(auto, key=lambda n: (-auto[n]['total'], n))[:10]:
            r = auto[name]
            print(f"{name:20} {r['total']:6} {r['failures']:4} / {r['runs']}")
    if data['missing']:
        sys.exit(1)


if __name__ == '__main__':
    main()
