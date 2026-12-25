"""Check the regression plan against both the test registry and downloaded results."""
import argparse
from collections import Counter
import json
from pathlib import Path
import sys
import tempfile


def same_names(expected, actual, where):
    expected, actual = Counter(expected), Counter(actual)
    if not expected or expected != actual:
        missing = ', '.join((expected - actual).elements()) or '–'
        extra = ', '.join((actual - expected).elements()) or '–'
        raise ValueError(f'{where}: mangler {missing}, ekstra {extra}')


def validate(mode, plan, root=None):
    """A completed run may have red tests. Missing tests are a job failure."""
    import deler
    registry = deler.R
    if mode == 'prove':
        expected = {'unit', 'boottest', 'errtest'}
    elif mode == 'natt':
        expected = {'unit'} | (set(registry.LITE) - set(registry.SOLO))
    elif mode == 'uke':
        expected = {'unit', *registry.LITE, *registry.D3, *registry.SOLO}
    else:
        raise ValueError(f'Ukjent modus {mode}')
    parts = {}
    for part in plan:
        name, tests = part['navn'], part['tester'].split()
        if name in parts or not name or not tests:
            raise ValueError(f'Tom eller gjentatt del {name}')
        parts[name] = tests
    same_names(expected, (test for tests in parts.values() for test in tests), mode)
    if root is None:
        return

    # Use the same set of files as saker.load_results, including unexpected copies.
    paths = list(root.rglob('resultat*.json'))
    same_names((f'resultat-{part}.json' for part in parts), (p.name for p in paths), 'resultatfiler')
    for path in paths:
        part = path.stem.removeprefix('resultat-')
        rows = json.loads(path.read_text(encoding='utf-8'))
        if not isinstance(rows, list) or not all(isinstance(r, dict) for r in rows):
            raise ValueError(f'{path}: ventet ei liste med testresultater')
        same_names(parts[part], (r['test'] for r in rows), part)
        for row in rows:
            first, repeat = row['status'], row['igjen']
            issue = row.get('sak')
            if first == 'FEIL':
                valid = (repeat in ('OK', 'FEIL', 'LES') and issue is None) or (
                    repeat is None and type(issue) is int and issue > 0)
            else:
                valid = first in ('OK', 'LES') and repeat is None and issue is None
            if not valid or row['del'] != part or ('LES' in (first, repeat) and row['test'] not in registry.READ):
                raise ValueError(f"{part}: ugyldig resultat for {row['test']} ({first}, {repeat})")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('modus')
    parser.add_argument('plan')
    parser.add_argument('--dir', type=Path)
    args = parser.parse_args()
    try:
        plan = json.loads(args.plan)
        validate(args.modus, plan, args.dir)
    except (ValueError, TypeError, AttributeError, KeyError, OSError) as e:
        sys.exit(f'FEIL ufullstendig regresjon: {e}')
    print(f'OK {args.modus}: {len(plan)} deler, {sum(len(p["tester"].split()) for p in plan)} tester')


def selftest():
    # tests/unittest.py is a browser scenario. Import the standard library before deler adds tests to sys.path.
    import unittest
    import deler

    class TestResults(unittest.TestCase):
        def test_matrix(self):
            for mode in ('prove', 'natt', 'uke'):
                plan = deler.matrix(mode, 4)
                validate(mode, plan)
                with self.assertRaises(ValueError):
                    validate(mode, plan[1:])
                with self.assertRaises(ValueError):
                    validate(mode, plan + plan[:1])

        def test_artifacts(self):
            plan = deler.matrix('prove', 4)
            rows = [{'test': t, 'status': 'OK', 'del': plan[0]['navn'], 'igjen': None}
                    for t in plan[0]['tester'].split()]
            with tempfile.TemporaryDirectory() as d:
                root = Path(d)
                for mode in ('natt', 'uke'):
                    matrix = deler.matrix(mode, 4)
                    with tempfile.TemporaryDirectory() as temp:
                        for part in matrix:
                            records = [{'test': t, 'status': 'OK', 'del': part['navn'], 'igjen': None}
                                       for t in part['tester'].split()]
                            output = Path(temp) / ('resultat-' + part['navn'] + '.json')
                            output.write_text(json.dumps(records))
                        validate(mode, matrix, Path(temp))
                        output.unlink()
                        with self.assertRaises(ValueError):
                            validate(mode, matrix, Path(temp))
                path = root / 'resultat-prove-1.json'
                with self.assertRaises(ValueError):
                    validate('prove', plan, root)
                for bad in ['[]', '{', '{}', json.dumps(rows[:2]), json.dumps(rows + rows[:1])]:
                    path.write_text(bad)
                    with self.assertRaises(ValueError, msg=bad):
                        validate('prove', plan, root)
                for change in [{'del': 'uke'}, {'test': 'typo'}, {'status': '??'},
                               {'status': 'FEIL'}, {'igjen': 'OK'}]:
                    path.write_text(json.dumps(rows[:-1] + [dict(rows[-1], **change)]))
                    with self.assertRaises(ValueError, msg=change):
                        validate('prove', plan, root)
                for change in [{}, {'status': 'FEIL', 'sak': 123},
                               {'status': 'FEIL', 'igjen': 'OK'}, {'status': 'FEIL', 'igjen': 'FEIL'}]:
                    path.write_text(json.dumps(rows[:-1] + [dict(rows[-1], **change)]))
                    validate('prove', plan, root)
                (root / 'resultat-gammel.json').write_text('[]')
                with self.assertRaises(ValueError):
                    validate('prove', plan, root)


    result = unittest.TextTestRunner().run(unittest.defaultTestLoader.loadTestsFromTestCase(TestResults))
    return int(not result.wasSuccessful())


if __name__ == '__main__':
    if sys.argv[1:] == ['--selftest']:
        sys.exit(selftest())
    else:
        main()
