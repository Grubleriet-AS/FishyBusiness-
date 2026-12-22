#!/usr/bin/env python3
"""The regression in parts (tools/regresjon/RUTINE.md, 09.11.2026). `run.py full` runs every test in one command, and the tool that
runs it stops a command after two hours: on 09.11.2026 both the full run and the follow-up stopped there, and about 50 of the 58 3D
tests never ran. This prints the parts, one command line each, so each part is its own background command under the limit:

    python3 tools/regresjon/deler.py lite      the unit tests and the tests that do not look at 3D (LITE), in two halves
    python3 tools/regresjon/deler.py 3d        the 3D tests (D3), eight to a line
    python3 tools/regresjon/deler.py solo      the tests that measure time, alone, one to a line
    python3 tools/regresjon/deler.py alle      all three, in that order
    python3 tools/regresjon/deler.py --json natt|uke|prove [--lite N] [--apne JSON]
                                               the parts as GitHub Actions' matrix (.github/workflows/regresjon.yml, live-drift fase 5):
                                               natt the tests without 3D (and the unit tests), uke all of it, prove two light tests (a PR
                                               that changes the workflow); --lite N splits the tests without 3D in N parts (GitHub's
                                               machines run each part side by side); --apne is the line from `saker.py apne`
                                               (the tests with an open issue, which are not run a second time)
    python3 tools/regresjon/deler.py --selftest
                                               the checks of the split of the week's 3D tests (pakk), and that its numbers are
                                               the workflow's

The week's 3D tests and the timed ones are split by each test's own time limit, not eight to a machine (steg 228, 11.12.2026): on
30.11 and 07.12.2026 five and four of the twelve 3D parts were stopped at the job's 340 minutes, and the week's run never finished.
Measured from the jobs' logs: vessel3d took 8 663 s and sea3d 7 029 s on GitHub's machine, so eight tests one after the other can
take far more than the job has. Now a machine gets no more tests than it finishes in the worst case: every test out on its time
limit (LONG in tests/run.py, twice as long on GitHub's machines), and every red one run once more unless it has an open issue.

Each line is the arguments to `python3 tests/run.py smoke`. Nothing is left out: the union of the lines is D3 + LITE + SOLO, as
`run.py full` runs them.
"""
import os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'tests'))
import run as R   # tests/run.py: D3, LITE, SOLO (its main() runs only as a script)


def parts(kind, nlite=2):
    solo = list(dict.fromkeys(R.SOLO))
    lite = [n for n in dict.fromkeys(R.LITE) if n not in solo]
    d3 = [n for n in dict.fromkeys(R.D3) if n not in solo and n not in lite]
    if kind == 'lite':
        h = (len(lite) + nlite - 1) // nlite   # two halves by default: on 09.11.2026 all of LITE took most of the two hours
        out = [lite[i:i + h] for i in range(0, len(lite), h)]
        out[0] = ['unit'] + out[0]
        return out
    if kind == '3d':
        return [d3[i:i + 8] for i in range(0, len(d3), 8)]   # (the sessions' parts, by hand; the workflow's are pakk's)
    if kind == 'solo':
        return [[n] for n in solo]
    if kind == 'alle':
        return parts('lite', nlite) + parts('3d') + parts('solo')
    sys.exit(__doc__)


TIDSFAKTOR = 2      # KYST_TIDSFAKTOR of the job «del» in regresjon.yml: every time limit twice as long on GitHub's machines
GRENSE_MIN = 340    # timeout-minutes of the job «del»
BUDSJETT_MIN = 300  # the worst case a machine is given: 40 minutes are left for the setup, the builds and what run.py does between the tests


def verst(n, saker=()):
    """The most minutes test n can take in a part on GitHub's machine: its time limit (LONG in tests/run.py, else 900 s) times
    TIDSFAKTOR, and once more alone when it is red, unless it has an open issue (saker.py igjen does not run that one again)."""
    return R.LONG.get(n, 900) * TIDSFAKTOR / 60.0 * (1 if n in saker else 2)


def pakk(names, saker=(), budsjett=BUDSJETT_MIN):
    """names over machines so that no machine's worst case (the sum of verst) is over the budget: the heaviest first, each to the
    first machine it fits on. A test whose own worst case is over the budget is alone on a machine (nothing more can be done by
    splitting). Each machine's tests are in the order of the lists. Nothing is left out."""
    names = list(dict.fromkeys(names))
    order = sorted(names, key=lambda n: (-verst(n, saker), names.index(n)))
    bins, load = [], []
    for n in order:
        w = verst(n, saker)
        for i in range(len(bins)):
            if load[i] + w <= budsjett: bins[i].append(n); load[i] += w; break
        else: bins.append([n]); load.append(w)
    return [sorted(b, key=names.index) for b in bins]


def matrix(modus, nlite, saker=()):
    """[{navn, tester}] for GitHub Actions: natt the tests without 3D, uke all, prove two light tests."""
    if modus == 'prove': ps = [('prove-1', ['unit', 'boottest', 'errtest', 'gltest'])]
    else:
        # (the tests without 3D that draw 3D all the same, tut and markettest, on a machine of their own: tut alone took the hour it has
        # on GitHub's machine, twice, 19.11.2026, and held its part back)
        d3l = [n for n in R.DRAWS3D if n in R.LITE]
        ps = [('lite-%d' % (i + 1), [n for n in p if n not in d3l]) for i, p in enumerate(parts('lite', nlite))]
        # run.py runs unit first, then two light tests at a time. Start long tests early so
        # short ones can finish alongside them. Stable ties keep the registry's order.
        for _, queue in ps:
            queue.sort(key=lambda n: (n != 'unit', -R.LONG.get(n, 900)))
        if d3l: ps.append(('tegner-3d', sorted(d3l)))
        if modus == 'uke':
            # (steg 228: by the time limits, pakk; before, eight 3D tests to a machine and all the timed ones on one)
            ps += [('3d-%d' % (i + 1), p) for i, p in enumerate(pakk([n for p in parts('3d') for n in p], saker))]
            ps += [('solo-%d' % (i + 1), p) for i, p in enumerate(pakk([n for p in parts('solo') for n in p], saker))]   # (the timed ones one after the other: alone)
    return [{'navn': n, 'tester': ' '.join(p)} for n, p in ps]


def tider(path=None):
    """The median seconds of each test's green runs in tests/historikk.tsv (measured in the sessions; GitHub's machines are slower,
    but the order between the tests is what the split needs)."""
    import statistics
    t = {}
    try:
        for l in open(path or os.path.join(ROOT, 'tests', 'historikk.tsv')):
            r = l.rstrip('\n').split('\t')
            if len(r) >= 6 and r[4] in ('OK', 'LES') and r[5].isdigit(): t.setdefault(r[3], []).append(int(r[5]))
    except OSError: pass
    return {n: statistics.median(v) for n, v in t.items()}


def tid(n, t):
    """The expected seconds of test n: its median, else 300 for one that draws 3D or is unknown to the lists (a new test), 60 else."""
    if n in t: return t[n]
    return 60 if n in R.LITE and n not in R.DRAWS3D else 300


def fordel(names, maks=3, t=None):
    """names over at most `maks` machines (the gate for an automatic fix, tools/autofix/gate.py, 20.11.2026): the longest first, each to
    the machine with the least so far, and no more machines than it takes to come within a fifth of the longest test, which sets the
    floor however many there are. Under a quarter of an hour in all is one machine. Each machine runs its tests one after the other
    (tests/run.py smoke), so never two 3D tests at once on one."""
    t = tider() if t is None else t
    names = list(dict.fromkeys(names))
    if not names: return []
    w = {n: tid(n, t) for n in names}
    order = sorted(names, key=lambda n: -w[n])
    best = None
    for k in range(1, max(1, maks) + 1):
        bins = [[] for _ in range(k)]; load = [0.0] * k
        for n in order:
            i = load.index(min(load)); bins[i].append(n); load[i] += w[n]
        best = [b for b in bins if b]
        if sum(w.values()) <= 900 or max(load) <= 1.2 * w[order[0]]: break
    return best


def selftest():
    import re
    bad = []
    def eq(what, got, want):
        if got != want: bad.append('%s: %r, ventet %r' % (what, got, want))
    # the numbers are the workflow's own (the job «del»)
    wf = open(os.path.join(ROOT, '.github', 'workflows', 'regresjon.yml'), encoding='utf-8').read()
    job = wf[wf.index('\n  del:'):wf.index('\n  balanse:')]
    eq('tidsgrensen er jobbens', re.findall(r'timeout-minutes: (\d+)', job), [str(GRENSE_MIN)])
    eq('tidsfaktoren er jobbens', re.findall(r"KYST_TIDSFAKTOR: '(\d+)'", job), [str(TIDSFAKTOR)])
    eq('budsjettet er under grensen', BUDSJETT_MIN < GRENSE_MIN, True)
    d3 = [n for p in parts('3d') for n in p]; solo = [n for p in parts('solo') for n in p]
    eq('verst: grensen to ganger, og en gang til alene', verst('vessel3d'), R.LONG['vessel3d'] * 2 / 60.0 * 2)
    eq('verst: med åpen sak kjøres den ikke på nytt', verst('vessel3d', {'vessel3d'}), R.LONG['vessel3d'] * 2 / 60.0)
    eq('verst: uten egen grense er den 900 s', verst('finnes-ikke'), 60.0)
    for what, names, saker in (('3D', d3, ()), ('3D med sakene', d3, set(d3[::3])), ('de som måler tid', solo, ())):
        ps = pakk(names, saker)
        eq('%s: ingen test tatt ut, ingen to ganger' % what, sorted(n for p in ps for n in p), sorted(names))
        over = [p for p in ps if sum(verst(n, saker) for n in p) > BUDSJETT_MIN and len(p) > 1]
        eq('%s: ingen maskin over budsjettet i verste fall' % what, over, [])
        eq('%s: rekkefølgen på en maskin er listenes' % what, all(p == sorted(p, key=names.index) for p in ps), True)
    eq('åtte tunge etter hverandre får ikke plass på én maskin', len(pakk(['vessel3d', 'sea3d', 'teleport3d', 'stamper3d', 'merkeshot', 'hull3d', 'havshot', 'sp44shot'])) >= 6, True)
    eq('en test over budsjettet alene står alene', pakk(['a', 'b'], budsjett=50), [['a'], ['b']])
    eq('lette tester deles etter budsjettet', pakk(['a', 'b', 'c', 'd', 'e', 'f'], budsjett=300), [['a', 'b', 'c', 'd', 'e'], ['f']])
    # tests/run.py starts two light tests at a time. Only change their queue, never a machine's contents.
    for mode in ('natt', 'uke'):
        jobs = matrix(mode, 4)
        expected_parts = parts('lite', 4)
        for i, part in enumerate(expected_parts):
            before = [n for n in part if n not in R.DRAWS3D]
            after = jobs[i]['tester'].split()
            eq('samme maskin', jobs[i]['navn'], 'lite-%d' % (i + 1))
            eq('samme innhold', sorted(after), sorted(before))
            if 'unit' in before: eq('unit først', after[0], 'unit')
            queues = [n for n in after if n != 'unit']
            if queues:
                eq('lengste tidsgrense først i ' + jobs[i]['navn'], R.LONG.get(queues[0], 900),
                   max(R.LONG.get(n, 900) for n in queues))
            eq('stabil ved samme tidsgrense',
               [n for n in after if n not in R.LONG], [n for n in before if n not in R.LONG])
    eq('prøve som før', matrix('prove', 4), [{'navn': 'prove-1', 'tester': 'unit boottest errtest gltest'}])
    m = matrix('uke', 4)
    navn = [x['navn'] for x in m]
    eq('uka: hver del har sitt navn', len(navn), len(set(navn)))
    alle = [n for x in m for n in x['tester'].split()]
    want = ['unit'] + list(dict.fromkeys(R.LITE + R.D3 + R.SOLO))
    eq('uka: alt i D3, LITE og SOLO er med, én gang', sorted(alle), sorted(want))
    eq('natta er som før: ingen 3D-del', [x['navn'] for x in matrix('natt', 4) if x['navn'].startswith(('3d-', 'solo'))], [])
    for b in bad: print('FEIL ' + b)
    print('OK selvtest deler.py (%d 3D-maskiner og %d for de som måler tid, uten saker)' % (len(pakk(d3)), len(pakk(solo))) if not bad else '%d FEIL' % len(bad))
    return 1 if bad else 0


if __name__ == '__main__':
    a = sys.argv[1:]
    if '--selftest' in a: sys.exit(selftest())
    nlite = int(a[a.index('--lite') + 1]) if '--lite' in a else 2
    if '--json' in a:
        import json
        saker = ()
        if '--apne' in a:
            sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
            import saker as SAK
            saker = set(SAK.les_apne(a[a.index('--apne') + 1]))   # (not readable: none, and every test is counted twice)
        print(json.dumps(matrix(next((x for x in a if x in ('natt', 'uke', 'prove')), 'natt'), nlite, saker)))
    else:
        for p in parts(a[0] if a and not a[0].startswith('--') else 'alle', nlite):
            print(' '.join(p))
