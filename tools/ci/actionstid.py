#!/usr/bin/env python3
"""What the regression and the gate cost on GitHub's machines, period against period (#702, 20.12.2026).

  python3 tools/ci/actionstid.py --for 2026-11-27..2026-12-11 --etter 2026-12-12..2026-12-19
  python3 tools/ci/actionstid.py --for … --etter … --ut docs/planer/actions-etter-228.md
  python3 tools/ci/actionstid.py --selftest

It reads the runs, the jobs with their steps and the small result artifacts with `gh` (logged in as whoever runs it), keeps every
answer in --cache (tests/out/actionstid/, outside git; a finished attempt of a run never changes, so a second run asks GitHub only for
the lists of runs), and
writes one markdown report. It changes nothing: no test, no threshold, no decision of the gate.

The numbers, and where each comes from:
  runs            the workflow's runs created in the period (dates in UTC, both ends included)
  wall time       per run, from the first job created to the last job finished
  job minutes     per job, started to finished, rounded up to whole minutes as GitHub counts them; every attempt counts.
                  Machine time, not money: the repo is public, and there GitHub's standard machines cost nothing
  queue           per job, created to started (waiting for a machine; not in the job minutes)
  setup           the steps before the test step in a job that runs tests (checkout, Node, Python, Playwright, the builds)
  tests           the test step itself; again: the step or the job that runs red tests once more
  planned/result  the regression only: the tests a part was given against the tests it left a result for. A part that finished has
                  by its own check (tools/regresjon/resultater.py) a result for every test; for a part that did not, the plan is
                  read from the job's log (TESTER) and the results from what it uploaded. A test without a result is never green.
"""
import argparse, datetime, json, math, os, re, subprocess, sys

REPO = 'Grubleriet-AS/FishyBusiness-'
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
WF = {'regresjon': 'regresjon.yml', 'porten': 'autofix.yml'}


# ---- pure functions (the selftest covers these)

def ts(s):
    return datetime.datetime.strptime(s, '%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=datetime.timezone.utc) if s else None


def secs(a, b):
    a, b = ts(a), ts(b)
    return max(0.0, (b - a).total_seconds()) if a and b else 0.0


def billed(job):
    """Whole minutes as GitHub bills a job: started to finished, rounded up. A job that never got a machine costs nothing."""
    if job.get('conclusion') == 'skipped' or not job.get('started_at') or not job.get('completed_at'): return 0
    s = secs(job['started_at'], job['completed_at'])
    return int(math.ceil(s / 60.0)) if s > 0 else 0


def pct(values, p):
    """The p-th percentile (nearest rank), None for no values."""
    v = sorted(values)
    if not v: return None
    return v[min(len(v) - 1, max(0, int(math.ceil(p / 100.0 * len(v))) - 1))]


TEST_STEP = re.compile(r'^(The tests \(|Again \(|Mot main: testene|Mot main: igjen|The unit tests, and what|Rettingen alene på main|simday, progweek)')
AGAIN_STEP = re.compile(r'^(The red ones once more|Again \(|Mot main: igjen)')


def split_steps(job):
    """(setup, tests, again, after) in seconds for one job. Setup is everything before the first test step; a job with no test
    step is all «after» (it only plans, decides or files issues)."""
    out = {'oppsett': 0.0, 'test': 0.0, 'igjen': 0.0, 'annet': 0.0}
    steps = [s for s in job.get('steps') or [] if s.get('started_at') and s.get('completed_at') and s.get('conclusion') != 'skipped']
    seen = False
    has = any(TEST_STEP.match(s['name']) or AGAIN_STEP.match(s['name']) for s in steps)
    for s in steps:
        d = secs(s['started_at'], s['completed_at'])
        if AGAIN_STEP.match(s['name']): out['igjen'] += d; seen = True
        elif TEST_STEP.match(s['name']): out['test'] += d; seen = True
        elif has and not seen: out['oppsett'] += d
        else: out['annet'] += d
    return out


def job_group(name):
    """«tester (pr-1, a b c)» → tester; «del (3d-4, …)» → del."""
    return name.split(' (')[0].strip()


def part_name(name):
    m = re.match(r'^[a-z-]+ \(([A-Za-z0-9_-]+)', name)
    return m.group(1) if m else ''


def name_plan(name):
    """The tests in a part's own name, «del (3d-3, a b c)» → [a, b, c]; None when GitHub has cut the name («…») or it has no
    list: then the plan is not known from the name, and must not be guessed."""
    m = re.match(r'^[a-z-]+ \(([A-Za-z0-9_-]+), ([^)]*)\)$', name)
    if not m or '...' in name or '…' in name: return None
    return m.group(2).split() or None


def ran_tests(jobs):
    """True when a run ran a test step on a machine, in whatever job: the matrix («tester»), a red test again («igjen»), or the
    unit tests alone in «siste» when the plan had no browser tests. A run that only planned, decided or was cut before is False."""
    for j in jobs:
        if j.get('conclusion') == 'skipped' or not j.get('started_at'): continue
        for st in j.get('steps') or []:
            if (TEST_STEP.match(st['name']) or AGAIN_STEP.match(st['name'])) and st.get('started_at') and st.get('conclusion') != 'skipped': return True
    return False


def modus(run, jobs):
    """natt, uke or prove for a run of the regression: a trial on a pull request, the week when a part draws 3D or measures time."""
    if run.get('event') == 'pull_request': return 'prove'
    parts = [part_name(j['name']) for j in jobs if job_group(j['name']) == 'del']
    return 'uke' if any(p.startswith(('3d-', 'solo-')) for p in parts) else 'natt'


def parse_results(dirpath):
    """{test: status} from what one part uploaded: resultat-*.json when it is there, else run.py's own lines in del.log."""
    res = {}
    if not os.path.isdir(dirpath): return res
    for f in sorted(os.listdir(dirpath)):
        p = os.path.join(dirpath, f)
        if f.startswith('resultat') and f.endswith('.json'):
            try:
                for r in json.load(open(p)): res[r['test']] = r['status']
            except (ValueError, KeyError, TypeError): pass
    if not res and os.path.isfile(os.path.join(dirpath, 'del.log')):
        for l in open(os.path.join(dirpath, 'del.log'), errors='replace'):
            m = re.match(r'^(OK|FEIL|LES)\s+(\S+)\s+\d+ s\b', l)
            if m: res.setdefault(m.group(2), m.group(1))
    return res


def parse_secs(dirpath):
    """{test: seconds of its first run} from what one part uploaded (the result file, else run.py's lines)."""
    out = {}
    if not os.path.isdir(dirpath): return out
    for f in sorted(os.listdir(dirpath)):
        if f.startswith('resultat') and f.endswith('.json'):
            try:
                for r in json.load(open(os.path.join(dirpath, f))):
                    if isinstance(r.get('sekunder'), (int, float)): out[r['test']] = float(r['sekunder'])
            except (ValueError, KeyError, TypeError, AttributeError): pass
    if not out and os.path.isfile(os.path.join(dirpath, 'del.log')):
        for l in open(os.path.join(dirpath, 'del.log'), errors='replace'):
            m = re.match(r'^(?:OK|FEIL|LES)\s+(\S+)\s+(\d+) s\b', l)
            if m: out.setdefault(m.group(1), float(m.group(2)))
    return out


def test_step_ok(job):
    """True when the part's test step itself finished well: only then has the part a result for every test it was given (the
    step is red when run.py stopped before the end; a red test does not make it red)."""
    return job.get('conclusion') == 'success' and any(TEST_STEP.match(s['name']) and not AGAIN_STEP.match(s['name']) and s.get('conclusion') == 'success' for s in job.get('steps') or [])


def count_part(plan, res):
    """(planned, with a result, red, to read) for one part. Red is FEIL only: LES is numbers to read, never a failure
    (tools/regresjon/saker.py verdict). A planned test without a result is in neither."""
    got = [t for t in plan if t in res]
    return len(plan), len(got), sum(1 for t in got if res[t] == 'FEIL'), sum(1 for t in got if res[t] == 'LES')


def in_period(run, a, b):
    d = run['created_at'][:10]
    return a <= d <= b


def days(a, b):
    return (datetime.date.fromisoformat(b) - datetime.date.fromisoformat(a)).days + 1


def run_key(run):
    """What a run's kept answers are filed under: its id and its attempt. A run that is run again keeps the id, so the id alone
    would hand back the first attempt's jobs and results for ever."""
    return '%d-%d' % (run['id'], run.get('run_attempt') or 1)


# ---- GitHub, with everything kept on disk

class Hub:
    def __init__(self, cache, offline=False):
        self.cache, self.offline, self.calls = cache, offline, 0
        os.makedirs(cache, exist_ok=True)

    def gh(self, args, binary=False):
        if self.offline: raise RuntimeError('ikke i mellomlageret, og --offline er satt: gh ' + ' '.join(args))
        self.calls += 1
        r = subprocess.run(['gh'] + args, capture_output=True, cwd=ROOT)
        if r.returncode: raise RuntimeError('gh ' + ' '.join(args) + ': ' + r.stderr.decode(errors='replace')[-300:])
        return r.stdout if binary else r.stdout.decode(errors='replace')

    def kept(self, name, make):
        p = os.path.join(self.cache, name)
        if os.path.isfile(p): return json.load(open(p))
        v = make()
        if v is not None:
            os.makedirs(os.path.dirname(p), exist_ok=True); json.dump(v, open(p, 'w'))
        return v

    def runs(self, wf, a, b):
        """Every run created a..b, asked for anew each time: a run that is run again keeps its id and gets a new attempt, and
        only a fresh list shows it. The last answer is kept for --offline."""
        p = os.path.join(self.cache, 'runs-%s-%s-%s.json' % (wf, a, b))
        if self.offline:
            if not os.path.isfile(p): raise RuntimeError('lista over kjøringer er ikke i mellomlageret, og --offline er satt: ' + p)
            return json.load(open(p))
        out, page = [], 1
        while True:
            d = json.loads(self.gh(['api', 'repos/%s/actions/workflows/%s/runs?created=%s..%s&per_page=100&page=%d' % (REPO, wf, a, b, page)]))
            out += [{k: r.get(k) for k in ('id', 'event', 'status', 'conclusion', 'created_at', 'updated_at', 'run_started_at', 'head_branch', 'head_sha', 'run_attempt')} for r in d['workflow_runs']]
            if len(d['workflow_runs']) < 100: break
            page += 1
        json.dump(out, open(p, 'w'))
        return out

    def jobs(self, run):
        def make():
            out, page = [], 1
            while True:
                d = json.loads(self.gh(['api', 'repos/%s/actions/runs/%d/jobs?per_page=100&filter=all&page=%d' % (REPO, run['id'], page)]))
                out += [{'id': j['id'], 'name': j['name'], 'conclusion': j.get('conclusion'), 'created_at': j.get('created_at'), 'started_at': j.get('started_at'),
                         'completed_at': j.get('completed_at'), 'run_attempt': j.get('run_attempt'),
                         'steps': [{k: s.get(k) for k in ('name', 'conclusion', 'started_at', 'completed_at')} for s in j.get('steps') or []]} for j in d['jobs']]
                if len(d['jobs']) < 100: break
                page += 1
            if run['status'] != 'completed': self.fresh = out; return None
            return out
        self.fresh = None
        v = self.kept('jobs/%s.json' % run_key(run), make)
        return v if v is not None else self.fresh

    def artifacts(self, run, pattern):
        """The folder with the run's artifacts whose names match the pattern (downloaded once; an empty folder when there are none)."""
        d = os.path.join(self.cache, 'art', run_key(run))
        mark = os.path.join(d, '.hentet-' + re.sub(r'[^a-z0-9]', '_', pattern))
        if not os.path.isfile(mark):
            os.makedirs(d, exist_ok=True)
            if self.offline: raise RuntimeError('artefaktene til %d er ikke i mellomlageret' % run['id'])
            self.calls += 1
            r = subprocess.run(['gh', 'run', 'download', str(run['id']), '-R', REPO, '-p', pattern, '-D', d], capture_output=True, cwd=ROOT)
            # (no artifact with that name is an answer too: an expired one, or a run that never got that far)
            if r.returncode and b'no artifact matches' not in r.stderr and b'no valid artifacts' not in r.stderr:
                raise RuntimeError('gh run download %d: %s' % (run['id'], r.stderr.decode(errors='replace')[-300:]))
            if run['status'] == 'completed': open(mark, 'w').write('')
        return d

    def planned(self, job):
        """The tests a part was given, from its log (TESTER: …). Asked for only when the part did not finish."""
        def make():
            try: log = self.gh(['run', 'view', '-R', REPO, '--job', str(job['id']), '--log'])
            except RuntimeError: return {'tester': None}
            m = re.search(r'TESTER: ([^\n\r]+)', log)
            return {'tester': m.group(1).split() if m else None}
        return self.kept('plan/%d.json' % job['id'], make)['tester']


# ---- the two workflows

def empty():
    return {'runs': 0, 'ids': [], 'wall': [], 'jobmin': 0, 'jobs': 0, 'queue': [], 'steps': {'oppsett': 0.0, 'test': 0.0, 'igjen': 0.0, 'annet': 0.0},
            'groups': {}, 'concl': {}, 'saker': 0, 'les': 0, 'res_unknown': 0, 'tid': {}, 'planned': 0, 'result': 0, 'red': 0, 'norun_cut': 0, 'norun_other': 0, 'cut_parts': 0, 'parts': 0, 'plan_unknown': 0}


def add_run(acc, run, jobs):
    real = [j for j in jobs if j.get('conclusion') != 'skipped' and j.get('started_at')]
    acc['runs'] += 1; acc['ids'].append(run['id'])
    acc['concl'][run.get('conclusion') or 'pågår'] = acc['concl'].get(run.get('conclusion') or 'pågår', 0) + 1
    if real:
        a = min(j['created_at'] or j['started_at'] for j in real); b = max((j['completed_at'] or j['started_at']) for j in real)
        acc['wall'].append(secs(a, b) / 60.0)
    for j in real:
        m = billed(j); acc['jobmin'] += m; acc['jobs'] += 1
        g = job_group(j['name']); acc['groups'][g] = acc['groups'].get(g, 0) + m
        if j.get('created_at'): acc['queue'].append(secs(j['created_at'], j['started_at']) / 60.0)
        for k, v in split_steps(j).items(): acc['steps'][k] += v / 60.0


def tally(acc, j, res, logplan, has_art=True):
    """One part of the regression into the account: its plan against the results it left. The plan is the results only when the
    part's test step itself finished well; else the tests in the part's name, else its log (logplan(job), only for a part that
    ran: one cancelled while it waited for a machine has no log). A part that ran and whose result files are not to be had
    (expired at GitHub, or never uploaded) is unknown, not «not run». Returns why the part could not be counted, or ''."""
    if j.get('started_at') and billed(j) and not has_art:
        acc['res_unknown'] += 1
        return 'resultatfilene mangler (utløpt hos GitHub, eller aldri lastet opp); delen er ikke med i andelen'
    if test_step_ok(j) and res: plan = list(res)
    else:
        plan = name_plan(j['name'])
        if plan is None and j.get('started_at') and billed(j): plan = logplan(j)
        if plan is None:
            acc['plan_unknown'] += 1
            return 'planen kunne ikke leses (navnet er kuttet, og delen har ingen logg); delen er ikke med i andelen'
    np_, ng, nr, nl = count_part(plan, res)
    acc['planned'] += np_; acc['result'] += ng; acc['red'] += nr; acc['les'] += nl
    if ng < np_:
        if j.get('conclusion') in ('cancelled', 'timed_out'): acc['norun_cut'] += np_ - ng; acc['cut_parts'] += 1
        else: acc['norun_other'] += np_ - ng
    return ''


def regresjon(hub, a, b, note):
    out = {'natt': empty(), 'uke': empty(), 'prove': empty()}
    for run in hub.runs(WF['regresjon'], a, b):
        if not in_period(run, a, b) or run.get('conclusion') in ('action_required', 'skipped'): continue
        jobs = hub.jobs(run)
        if not any(j.get('started_at') and j.get('conclusion') != 'skipped' for j in jobs): continue
        m = modus(run, jobs); acc = out[m]; add_run(acc, run, jobs)
        if any(job_group(j['name']) == 'saker' and j.get('conclusion') == 'success' for j in jobs): acc['saker'] += 1
        if m == 'prove': continue
        art = hub.artifacts(run, 'logg-*')
        latest = {}
        for j in jobs:   # (the last attempt of each part is the one whose results stand)
            # (a part cancelled while it waited for a machine never started, and is still a part of the plan: its tests did not run)
            if job_group(j['name']) == 'del' and j.get('conclusion') != 'skipped':
                p = part_name(j['name']) or 'uten-navn-%d' % j['id']
                if p not in latest or (j.get('run_attempt') or 1) >= (latest[p].get('run_attempt') or 1): latest[p] = j
        for p, j in sorted(latest.items()):
            res = parse_results(os.path.join(art, 'logg-' + p)); acc['parts'] += 1
            for t, sek in parse_secs(os.path.join(art, 'logg-' + p)).items(): acc['tid'].setdefault(t, []).append(sek)
            why = tally(acc, j, res, hub.planned, os.path.isdir(os.path.join(art, 'logg-' + p)))
            if why: note.append('%s %d, del %s: %s' % (m, run['id'], p, why))
    return out


def porten(hub, a, b, note):
    out = {'lav': empty(), 'middels': empty(), 'hoy': empty(), 'ukjent': empty(), 'utentest': empty()}
    for run in hub.runs(WF['porten'], a, b):
        if not in_period(run, a, b) or run.get('conclusion') in ('action_required', 'skipped'): continue
        jobs = hub.jobs(run)
        if not any(j.get('started_at') and j.get('conclusion') != 'skipped' for j in jobs): continue
        tested = ran_tests(jobs)
        k = 'utentest'
        if tested:
            k = 'ukjent'
            if any(job_group(j['name']) == 'gate' and j.get('conclusion') == 'success' for j in jobs):
                f = os.path.join(hub.artifacts(run, 'porten'), 'porten', 'gate.txt')
                if os.path.isfile(f):
                    m = re.search(r'^risiko: (lav|middels|hoy)\b', open(f, errors='replace').read(), re.M)
                    if m: k = m.group(1)
        add_run(out[k], run, jobs)
    return out


# ---- the report

def f0(v): return '–' if v is None else ('%.0f' % v).replace('-0', '0')
def f1(v): return '–' if v is None else ('%.1f' % v).replace('.', ',')
def n(v): return ('%d' % round(v)).replace(',', ' ') if abs(v) < 1000 else ('{:,}'.format(int(round(v)))).replace(',', ' ')


def total(accs):
    t = empty()
    for acc in accs:
        for k in ('runs', 'jobmin', 'jobs', 'saker', 'les', 'res_unknown', 'planned', 'result', 'red', 'norun_cut', 'norun_other', 'cut_parts', 'parts', 'plan_unknown'): t[k] += acc[k]
        for k in ('ids', 'wall', 'queue'): t[k] += acc[k]
        for k, v in acc['steps'].items(): t['steps'][k] += v
        for k, v in acc['groups'].items(): t['groups'][k] = t['groups'].get(k, 0) + v
        for k, v in acc['concl'].items(): t['concl'][k] = t['concl'].get(k, 0) + v
    return t


def row(label, f, e, df, de, fn, per_day=False):
    x, y = fn(f), fn(e)
    cells = [label, x if isinstance(x, str) else n(x), y if isinstance(y, str) else n(y)]
    if per_day: cells += [f1(x / df) if not isinstance(x, str) else '', f1(y / de) if not isinstance(y, str) else '']
    return '| ' + ' | '.join(cells) + ' |'


def block(title, f, e, df, de, results=False):
    L = ['### ' + title, '', '| | Før | Etter | Før per døgn | Etter per døgn |', '|---|---|---|---|---|']
    L.append(row('Kjøringer', f, e, df, de, lambda a: a['runs'], True))
    L.append(row('Utfall', f, e, df, de, lambda a: ', '.join('%s %d' % kv for kv in sorted(a['concl'].items())) or '–') + ' | |')
    L.append(row('Veggtid per kjøring, median (min)', f, e, df, de, lambda a: f0(pct(a['wall'], 50))) + ' | |')
    L.append(row('Veggtid per kjøring, p90 (min)', f, e, df, de, lambda a: f0(pct(a['wall'], 90))) + ' | |')
    L.append(row('Jobber som fikk en maskin', f, e, df, de, lambda a: a['jobs'], True))
    L.append(row('**Jobbminutter** (maskintid, rundet opp per jobb)', f, e, df, de, lambda a: a['jobmin'], True))
    L.append(row('Jobbminutter per kjøring', f, e, df, de, lambda a: f0(a['jobmin'] / a['runs']) if a['runs'] else '–') + ' | |')
    L.append(row('av dette: oppsett (min, målt per steg)', f, e, df, de, lambda a: a['steps']['oppsett'], True))
    L.append(row('av dette: testene', f, e, df, de, lambda a: a['steps']['test'], True))
    L.append(row('av dette: røde tester én gang til', f, e, df, de, lambda a: a['steps']['igjen'], True))
    L.append(row('av dette: resten (planen, avgjørelsen, opplasting)', f, e, df, de, lambda a: a['steps']['annet'], True))
    L.append(row('Køtid per jobb, median (min)', f, e, df, de, lambda a: f1(pct(a['queue'], 50))) + ' | |')
    L.append(row('Køtid per jobb, p90 (min)', f, e, df, de, lambda a: f1(pct(a['queue'], 90))) + ' | |')
    if results:
        L.append(row('Kjøringer der sakene ble skrevet (jobben `saker` fullførte)', f, e, df, de, lambda a: '%d av %d' % (a['saker'], a['runs'])) + ' | |')
        L.append(row('Deler (maskiner med tester)', f, e, df, de, lambda a: a['parts']) + ' | |')
        L.append(row('Planlagte tester', f, e, df, de, lambda a: a['planned']) + ' | |')
        L.append(row('**Fikk et resultat**', f, e, df, de, lambda a: '%d (%s %%)' % (a['result'], f1(100.0 * a['result'] / a['planned'])) if a['planned'] else '–') + ' | |')
        L.append(row('av dem røde (`FEIL`)', f, e, df, de, lambda a: a['red']) + ' | |')
        L.append(row('av dem tall til lesing (`LES`, aldri en feil)', f, e, df, de, lambda a: a['les']) + ' | |')
        L.append(row('Ikke kjørt: delen ble avbrutt eller gikk ut på tid', f, e, df, de, lambda a: '%d tester i %d deler' % (a['norun_cut'], a['cut_parts'])) + ' | |')
        L.append(row('Ikke kjørt: teststeget stoppet før alle var kjørt', f, e, df, de, lambda a: a['norun_other']) + ' | |')
        L.append(row('Deler der resultatfilene mangler (ikke med over)', f, e, df, de, lambda a: a['res_unknown']) + ' | |')
        L.append(row('Deler der planen ikke kunne leses (ikke med over)', f, e, df, de, lambda a: a['plan_unknown']) + ' | |')
    return L + ['']


def groups(title, f, e, df, de):
    names = sorted(set(f['groups']) | set(e['groups']), key=lambda g: -(e['groups'].get(g, 0) / de + f['groups'].get(g, 0) / df))
    L = ['### ' + title, '', '| Jobb | Før (min) | Etter (min) | Før per døgn | Etter per døgn |', '|---|---|---|---|---|']
    for g in names: L.append('| `%s` | %s | %s | %s | %s |' % (g, n(f['groups'].get(g, 0)), n(e['groups'].get(g, 0)), f1(f['groups'].get(g, 0) / df), f1(e['groups'].get(g, 0) / de)))
    return L + ['']


def slowest(title, acc, top=12):
    """The tests that take the most time of the first run, per run of the regression (mean seconds where a test ran more than once)."""
    rows = sorted(((t, sum(v) / len(v), len(v)) for t, v in acc['tid'].items()), key=lambda x: -x[1])
    alle = sum(r[1] for r in rows)
    L = ['### ' + title, '', '| Test | Minutter per kjøring (snitt) | Andel av testtiden | Målinger |', '|---|---|---|---|']
    for t, sek, k in rows[:top]: L.append('| `%s` | %s | %s %% | %d |' % (t, f1(sek / 60), f1(100 * sek / alle) if alle else '–', k))
    if rows: L.append('| *de %d tregeste av %d* | %s | %s %% | |' % (min(top, len(rows)), len(rows), f1(sum(r[1] for r in rows[:top]) / 60), f1(100 * sum(r[1] for r in rows[:top]) / alle) if alle else '–'))
    return L + ['']


def costs(reg, por, de):
    """The remaining costs in the period after, per day, largest first: what the three largest are is read from here."""
    c = []
    for m, lab in (('natt', 'Regresjonen, nettene'), ('uke', 'Regresjonen, ukesrunden')):
        s = reg[m]['steps']
        c += [(lab + ': testene', s['test']), (lab + ': røde tester én gang til', s['igjen']), (lab + ': oppsett', s['oppsett'])]
    p = total([por[k] for k in ('lav', 'middels', 'hoy', 'ukjent')])
    g = p['groups']
    c += [('Porten: testene på rettingens bygg og arbeidsgrenen (`tester`)', g.get('tester', 0)), ('Porten: røde tester én gang til (`igjen`)', g.get('igjen', 0)),
          ('Porten: enhetstestene og det avgjørelsen mangler (`siste`)', g.get('siste', 0)),
          ('Porten: rettingen alene mot `main` (`mm-tester`, `mm-igjen`, `mot-main`, `slipp`)', sum(g.get(k, 0) for k in ('mm-tester', 'mm-igjen', 'mot-main', 'slipp', 'mm-plan', 'mm-rode'))),
          ('Porten: kjøringer som ikke testet noe (merkelapper, avbrutt før testene)', por['utentest']['jobmin'])]
    return sorted(((lab, v / de) for lab, v in c), key=lambda x: -x[1])


def report(a1, b1, a2, b2, reg1, reg2, por1, por2, note, calls):
    d1, d2 = days(a1, b1), days(a2, b2)
    L = ['# Regresjonen og porten på GitHubs maskiner: før og etter trimmingen', '',
         'Laget av `python3 tools/ci/actionstid.py --for %s..%s --etter %s..%s` (sak #702). Samme kommando gir de samme tallene igjen; kjøringene er listet nederst.' % (a1, b1, a2, b2), '',
         '**Før:** %s til %s (%d døgn). **Etter:** %s til %s (%d døgn). Datoene er UTC, etter når kjøringen ble opprettet. %s' % (a1, b1, d1, a2, b2, d2, 'Periodene er like lange.' if d1 == d2 else 'Periodene er ikke like lange, så kolonnene «per døgn» er de som kan sammenlignes.'), '',
         'Alt er lest fra GitHubs API: kjøringene, jobbene med stegene sine, og resultatfilene hver del av regresjonen laster opp. Jobbminutter er maskintid, rundet opp per jobb slik GitHub teller. De er **ikke penger**: repoet er åpent, og da koster GitHubs vanlige maskiner ingenting. Oppsett, tester og omkjøring er stegenes egne tider og summerer derfor til litt mindre enn jobbminuttene. Køtid er ventingen på en maskin og er ikke med i jobbminuttene.', '']
    L += ['## Regresjonen', '']
    L += block('Nettene (uten 3D)', reg1['natt'], reg2['natt'], d1, d2, True)
    L += block('Ukesrunden (med 3D og tidsmålingene)', reg1['uke'], reg2['uke'], d1, d2, True)
    L += block('Prøvekjøringene på pull requests (tre tester; ikke med i tallene over)', reg1['prove'], reg2['prove'], d1, d2)
    L += ['## Porten (Automatisk retting)', '']
    t1, t2 = total([por1[k] for k in ('lav', 'middels', 'hoy', 'ukjent')]), total([por2[k] for k in ('lav', 'middels', 'hoy', 'ukjent')])
    L += block('Kjøringene som testet noe, alle risikoklasser', t1, t2, d1, d2)
    L += groups('Jobbminutter per jobb i porten (kjøringene som testet noe)', t1, t2, d1, d2)
    for k, lab in (('lav', 'Lav risiko'), ('middels', 'Middels risiko'), ('hoy', 'Høy risiko'), ('ukjent', 'Risikoklassen ikke kjent (avbrutt før porten skrev svaret, eller svaret er utløpt)')):
        L += block(lab, por1[k], por2[k], d1, d2)
    L += block('Kjøringer som ikke testet noe (en merkelapp, eller avbrutt før testene)', por1['utentest'], por2['utentest'], d1, d2)
    L += ['## De største gjenværende kostnadene (perioden etter, jobbminutter per døgn)', '', '| | Min per døgn | Min per 30 døgn |', '|---|---|---|']
    for lab, v in costs(reg2, por2, d2): L.append('| %s | %s | %s |' % (lab, f1(v), n(v * 30)))
    L += ['', 'Regresjonens rader er stegenes tider; portens er jobbminutter per jobb, med oppsettet i seg.', '']
    L += ['## De tregeste testene i regresjonen (perioden etter, første kjøring av hver test)', '']
    L += slowest('Nettene', reg2['natt']) + slowest('Ukesrunden', reg2['uke'])
    if note: L += ['## Forbehold fra kjøringen', ''] + ['- ' + x for x in note] + ['']
    L += ['## Kjøringene', '', 'Hver kjøring kan åpnes på `https://github.com/%s/actions/runs/<id>`.' % REPO, '']
    for lab, x in (('Regresjonen, nettene, før', reg1['natt']), ('Regresjonen, nettene, etter', reg2['natt']), ('Regresjonen, ukesrunden, før', reg1['uke']), ('Regresjonen, ukesrunden, etter', reg2['uke']),
                   ('Porten, testet noe, før', t1), ('Porten, testet noe, etter', t2)):
        L.append('- **%s** (%d): %s' % (lab, len(x['ids']), ', '.join(str(i) for i in sorted(x['ids'])) or '–'))
    L += ['']   # (how many calls this run made is said on the screen, not in the file: the same command must write the same file)
    return '\n'.join(L)


def selftest():
    bad = []
    def ok(c, msg): print(('OK ' if c else 'FEIL ') + msg); bad.append(msg) if not c else None
    j = lambda name, a, b, concl='success', steps=(): {'name': name, 'conclusion': concl, 'created_at': '2026-12-01T00:00:00Z', 'started_at': a, 'completed_at': b, 'run_attempt': 1,
                                                    'steps': [{'name': s[0], 'conclusion': s[3] if len(s) > 3 else 'success', 'started_at': s[1], 'completed_at': s[2]} for s in steps]}
    ok(billed(j('x', '2026-12-01T00:00:10Z', '2026-12-01T00:01:11Z')) == 2, 'billed: 61 s is two minutes')
    ok(billed(j('x', '2026-12-01T00:00:10Z', '2026-12-01T00:01:10Z')) == 1, 'billed: 60 s is one minute')
    ok(billed(j('x', '2026-12-01T00:00:10Z', '2026-12-01T00:00:10Z')) == 0 and billed(j('x', None, None)) == 0, 'billed: no machine, no minute')
    ok(billed(j('x', '2026-12-01T00:00:10Z', '2026-12-01T00:09:10Z', 'skipped')) == 0, 'billed: a skipped job costs nothing')
    ok(pct([1, 2, 3, 4, 5, 6, 7, 8, 9, 10], 90) == 9 and pct([5], 90) == 5 and pct([], 50) is None and pct([1, 2, 3, 4], 50) == 2, 'pct: nearest rank')
    s = split_steps(j('del (lite-1, a b)', '2026-12-01T00:00:00Z', '2026-12-01T01:00:00Z', steps=[
        ('Set up job', '2026-12-01T00:00:00Z', '2026-12-01T00:01:00Z'), ('Playwright, the whole coast and the builds', '2026-12-01T00:01:00Z', '2026-12-01T00:05:00Z'),
        ('The tests (lite-1)', '2026-12-01T00:05:00Z', '2026-12-01T00:35:00Z'), ('The red ones once more, alone', '2026-12-01T00:35:00Z', '2026-12-01T00:55:00Z'),
        ('Run actions/upload-artifact@v4', '2026-12-01T00:55:00Z', '2026-12-01T00:56:00Z'), ('Post Run', '2026-12-01T00:56:00Z', '2026-12-01T00:56:30Z', 'skipped')]))
    ok(s == {'oppsett': 300.0, 'test': 1800.0, 'igjen': 1200.0, 'annet': 60.0}, 'split_steps: setup before the tests, the rerun apart, a skipped step not counted  ' + json.dumps(s))
    s = split_steps(j('plan', '2026-12-01T00:00:00Z', '2026-12-01T00:01:00Z', steps=[('Set up job', '2026-12-01T00:00:00Z', '2026-12-01T00:01:00Z')]))
    ok(s == {'oppsett': 0.0, 'test': 0.0, 'igjen': 0.0, 'annet': 60.0}, 'split_steps: a job without tests has no setup')
    s = split_steps(j('igjen (x)', '2026-12-01T00:00:00Z', '2026-12-01T00:10:00Z', steps=[('Playwright', '2026-12-01T00:00:00Z', '2026-12-01T00:02:00Z'), ('Again (x)', '2026-12-01T00:02:00Z', '2026-12-01T00:10:00Z')]))
    ok(s['igjen'] == 480.0 and s['oppsett'] == 120.0 and s['test'] == 0.0, 'split_steps: the gate\'s «igjen» is a rerun')
    ok(job_group('tester (pr-1, a b c)') == 'tester' and job_group('gate') == 'gate' and part_name('del (3d-12, a b...') == '3d-12' and part_name('plan') == '', 'job_group and part_name')
    ok(modus({'event': 'pull_request'}, []) == 'prove' and modus({'event': 'schedule'}, [{'name': 'del (lite-1, a)'}, {'name': 'del (tegner-3d, b)'}]) == 'natt'
       and modus({'event': 'workflow_dispatch'}, [{'name': 'del (lite-1, a)'}, {'name': 'del (3d-1, b)'}]) == 'uke' and modus({'event': 'schedule'}, [{'name': 'del (solo-1, b)'}]) == 'uke', 'modus: the week has 3D or timed parts')
    ok(in_period({'created_at': '2026-12-11T23:59:59Z'}, '2026-11-27', '2026-12-11') and not in_period({'created_at': '2026-12-12T00:00:00Z'}, '2026-11-27', '2026-12-11'), 'in_period: both ends included')
    ok(days('2026-11-27', '2026-12-11') == 15 and days('2026-12-12', '2026-12-12') == 1, 'days')
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        open(os.path.join(d, 'del.log'), 'w').write('OK   dekk125d      2121 s  med 3D  · 22 OK\nFEIL kapplopshot   6000 s  med 3D  · 49 OK\n       FEIL noe annet\nOK unit: en linje fra en test\n')
        ok(parse_results(d) == {'dekk125d': 'OK', 'kapplopshot': 'FEIL'}, 'parse_results: run.py\'s lines, not the tests\' own')
        json.dump([{'test': 'a', 'status': 'OK'}, {'test': 'b', 'status': 'FEIL'}], open(os.path.join(d, 'resultat-x.json'), 'w'))
        ok(parse_results(d) == {'a': 'OK', 'b': 'FEIL'}, 'parse_results: the result file goes before the log')
    ok(parse_results('/finnes/ikke') == {}, 'parse_results: no folder, no results')
    with tempfile.TemporaryDirectory() as d:
        open(os.path.join(d, 'del.log'), 'w').write('OK   dekk125d      2121 s  med 3D  · 22 OK\nFEIL kapplopshot   6000 s  med 3D  · 49 OK\n')
        ok(parse_secs(d) == {'dekk125d': 2121.0, 'kapplopshot': 6000.0}, 'parse_secs: seconds from run.py\'s lines')
        json.dump([{'test': 'a', 'status': 'OK', 'sekunder': 27}, {'test': 'b', 'status': 'FEIL'}], open(os.path.join(d, 'resultat-x.json'), 'w'))
        ok(parse_secs(d) == {'a': 27.0}, 'parse_secs: the result file goes before the log, a test without seconds is left out')
    ok(count_part(['first', 'second'], {'first': 'OK'}) == (2, 1, 0, 0), 'count_part: a planned test without a result is counted as planned, not as run')
    ok(count_part(['a', 'b', 'c'], {'a': 'LES', 'b': 'FEIL', 'c': 'OK', 'x': 'FEIL'}) == (3, 3, 1, 1), 'count_part: only FEIL is red, LES is numbers to read, a result outside the plan is not counted')
    st = lambda jc, sc: j('del (lite-1, a b)', '2026-12-01T00:00:00Z', '2026-12-01T01:00:00Z', jc, steps=[('The tests (lite-1)', '2026-12-01T00:05:00Z', '2026-12-01T00:35:00Z', sc), ('The red ones once more, alone', '2026-12-01T00:35:00Z', '2026-12-01T00:55:00Z', 'success')])
    ok(test_step_ok(st('success', 'success')) and not test_step_ok(st('failure', 'failure')) and not test_step_ok(st('cancelled', 'cancelled')) and not test_step_ok(st('failure', 'success')),
       'test_step_ok: a failed or cancelled test step, or a failed part, never stands for a full plan')
    with tempfile.TemporaryDirectory() as d:
        open(os.path.join(d, 'del.log'), 'w').write('LES  simday        300 s  uten 3D  · tall\nOK   first          10 s  uten 3D  · 1 OK\n')
        ok(parse_results(d) == {'simday': 'LES', 'first': 'OK'} and parse_secs(d) == {'simday': 300.0, 'first': 10.0}, 'parse_results: LES is read from the log as its own status')
    ok(name_plan('del (3d-3, sp44shot trytest gfxtest)') == ['sp44shot', 'trytest', 'gfxtest'] and name_plan('del (lite-3, regnrtest r4test tutdrift ma...') is None and name_plan('del') is None and name_plan('plan') is None,
       'name_plan: the tests from a whole name, never from one GitHub has cut')
    acc3 = empty(); nolog = lambda job: None
    tally(acc3, st('success', 'success'), {'first': 'OK'}, nolog)
    tally(acc3, {'name': 'del (3d-2, second)', 'conclusion': 'cancelled', 'started_at': None, 'completed_at': '2026-12-01T00:10:00Z', 'steps': []}, {}, nolog)
    ok([acc3['planned'], acc3['result'], acc3['norun_cut'], acc3['cut_parts']] == [2, 1, 1, 1], 'tally: a part cancelled before it got a machine is half the plan not run  ' + json.dumps([acc3['planned'], acc3['result'], acc3['norun_cut']]))
    why = tally(acc3, {'name': 'del (lite-3, a b c...', 'conclusion': 'cancelled', 'started_at': None, 'completed_at': None, 'steps': []}, {}, nolog)
    ok(why and acc3['plan_unknown'] == 1 and acc3['planned'] == 2, 'tally: a part whose plan cannot be read is said to be unknown, never left out in silence')
    acc4 = empty(); tally(acc4, st('failure', 'failure'), {'a': 'OK'}, lambda job: ['a', 'b'])
    ok([acc4['planned'], acc4['result'], acc4['norun_other']] == [2, 1, 1], 'tally: a failed test step takes its plan from the name or the log, never from the results it left')
    acc5 = empty(); why = tally(acc5, {**st('success', 'success'), 'name': 'del (lite-1, first second)'}, {}, nolog, has_art=False)
    ok(why and [acc5['planned'], acc5['result'], acc5['norun_other'], acc5['res_unknown']] == [0, 0, 0, 1], 'tally: a green part whose result files are gone is unknown, not two tests that did not run')
    acc6 = empty(); tally(acc6, {'name': 'del (3d-2, second)', 'conclusion': 'cancelled', 'started_at': None, 'completed_at': None, 'steps': []}, {}, nolog, has_art=False)
    ok([acc6['planned'], acc6['norun_cut'], acc6['res_unknown']] == [1, 1, 0], 'tally: a part that never got a machine has no files to miss: its test did not run')
    unit_only = [j('plan', '2026-12-01T00:00:30Z', '2026-12-01T00:01:00Z'), j('tester (pr-1, a)', None, None, 'skipped'),
                 j('siste', '2026-12-01T00:02:00Z', '2026-12-01T00:10:00Z', steps=[('Playwright', '2026-12-01T00:02:00Z', '2026-12-01T00:03:00Z'), ('The unit tests, and what the decision still lacks', '2026-12-01T00:03:00Z', '2026-12-01T00:10:00Z')])]
    ok(ran_tests(unit_only), 'ran_tests: the unit tests alone in «siste» is a run that tested')
    ok(not ran_tests([j('plan', '2026-12-01T00:00:30Z', '2026-12-01T00:01:00Z'), j('gate', '2026-12-01T00:01:00Z', '2026-12-01T00:02:00Z', steps=[('Porten', '2026-12-01T00:01:00Z', '2026-12-01T00:02:00Z')])])
       and not ran_tests([j('tester (pr-1, a)', '2026-12-01T00:00:00Z', '2026-12-01T00:01:00Z', 'cancelled', steps=[('Playwright', '2026-12-01T00:00:00Z', '2026-12-01T00:01:00Z', 'cancelled'), ('The tests (pr-1)', None, None, 'skipped')])]),
       'ran_tests: a run that only decided, or was cut before its test step, tested nothing')
    ok(run_key({'id': 7, 'run_attempt': 1}) == '7-1' and run_key({'id': 7, 'run_attempt': 2}) == '7-2' and run_key({'id': 7}) == '7-1', 'run_key: a run run again is filed anew')
    acc2 = empty(); acc2['tid'] = {'a': [60.0, 180.0], 'b': [60.0]}
    ok(slowest('x', acc2)[4:6] == ['| `a` | 2,0 | 66,7 % | 2 |', '| `b` | 1,0 | 33,3 % | 1 |'], 'slowest: the mean per run, largest first, with its share')
    acc = empty()
    add_run(acc, {'id': 1, 'conclusion': 'success'}, [j('plan', '2026-12-01T00:00:30Z', '2026-12-01T00:01:00Z'), j('gate', None, None, 'skipped'),
                                                      j('del (lite-1, a)', '2026-12-01T00:02:00Z', '2026-12-01T00:12:30Z', steps=[('The tests (lite-1)', '2026-12-01T00:03:00Z', '2026-12-01T00:12:00Z')])])
    ok(acc['runs'] == 1 and acc['jobs'] == 2 and acc['jobmin'] == 12 and acc['groups'] == {'plan': 1, 'del': 11} and acc['wall'] == [12.5] and acc['queue'] == [0.5, 2.0] and acc['steps']['test'] == 9.0,
       'add_run: minutes per job rounded up, wall from first created to last finished, queue per job  ' + json.dumps([acc['jobmin'], acc['wall'], acc['queue']]))
    print('%d OK, %d FEIL' % (30 - len(bad), len(bad)))
    return 1 if bad else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--for', dest='for_', help='perioden før, ÅÅÅÅ-MM-DD..ÅÅÅÅ-MM-DD (UTC, begge med)')
    ap.add_argument('--etter', help='perioden etter')
    ap.add_argument('--cache', default=os.path.join(ROOT, 'tests', 'out', 'actionstid'))
    ap.add_argument('--ut', help='skriv rapporten hit (ellers til skjermen)')
    ap.add_argument('--offline', action='store_true', help='bare mellomlageret, ingen kall til GitHub')
    ap.add_argument('--selftest', action='store_true')
    a = ap.parse_args()
    if a.selftest: sys.exit(selftest())
    if not a.for_ or not a.etter: ap.error('--for og --etter trengs')
    (a1, b1), (a2, b2) = a.for_.split('..'), a.etter.split('..')
    for d in (a1, b1, a2, b2): datetime.date.fromisoformat(d)
    hub, note = Hub(a.cache, a.offline), []
    reg1, por1 = regresjon(hub, a1, b1, note), porten(hub, a1, b1, note)
    reg2, por2 = regresjon(hub, a2, b2, note), porten(hub, a2, b2, note)
    txt = report(a1, b1, a2, b2, reg1, reg2, por1, por2, note, hub.calls)
    if a.ut: open(a.ut, 'w').write(txt); print('skrevet: ' + a.ut + ' (%d kall til GitHub)' % hub.calls)
    else: print(txt)


if __name__ == '__main__':
    main()
