#!/usr/bin/env python3
"""The regression's results as GitHub issues, with no model (live-drift fase 5, 19.11.2026; .github/workflows/regresjon.yml).

Jonas 19.11.2026: «flytt nattlig og ukentlig regresjon over til GitHub Actions (regresjon.yml) slik at testkjøringene går uten
Claude-tokens og eventuelle nye røde tester plukkes opp automatisk av triagen i «Driften»», and on where the red goes: «Saker»: one
issue per red test, labelled `regresjon`, which tools/triage/klynge.py reads as a technical cluster.

    python3 tools/regresjon/saker.py apne
        Once, before the parts (the workflow's «plan»): the tests that have an open issue `regresjon` now, as one line of JSON
        {test: issue number}. GitHub not answering, or anything that cannot be read, is {}: then every red test is run again, as
        before steg 228.
    python3 tools/regresjon/saker.py igjen --fra N --out FILE [--del NAVN] [--logg DEL.LOG] [--apne JSON]
        In each part of the workflow, after `tests/run.py smoke <part>`: the lines tests/historikk.tsv got after line N are this
        part's results. Each red test is run once more, alone (run.py runs the tests without 3D two at a time), and FILE gets
        [{test, status, sjekk, igjen, lite, del}]: igjen is the second run's status (None when the first was not red). The unit
        tests write no history line: their result is read from the part's own output (--logg).
        A red test that already has an open issue (--apne, the line from `apne`) is not run again (steg 228, 11.12.2026; Jonas:
        «la oss trimme testingen», valg 3 A of docs/planer/actions-gjennomgang.md): the answer is known, the issue stands and its
        nights are counted as before. Its row gets sak: the issue's number. From 27.11 to 11.12.2026, 2 012 of the 2 408 minutes
        of this step went to such tests (measured from the jobs' steps and logs).
        Exits 2 before writing FILE if a retry lacks a single result matching its exit code, or if a final OK or LES lacks its
        expected log evidence. A normal OK needs an OK line; trip2 and tut need their required final markers, dbg23o must be
        silent, and a registered LES needs nonempty output. SKIP alone is no evidence for OK.
    python3 tools/regresjon/saker.py saker --dir DIR --modus natt|uke [--kjoring URL] [--dry]
        Once, after the parts: every resultat*.json under DIR. The workflow's Verify step checks these files against the plan
        and requires all parts to succeed before either issue step runs. A test red twice (with the same seed, so not a bad roll) opens or
        updates its issue `regresjon` (the check, the nights in a row, the files the test covers and the commits that touched them
        since it was green, the run); three nights in a row adds `kronisk`; a test green tonight closes its issue; red then green
        alone is «ustabil» (named in the summary, no issue). A test red once and not run again because its issue was open (sak)
        updates that issue the same way; if the issue is gone in the meantime, nothing is opened on one red run. Tests not run tonight (3D and the timed ones on the nights between
        Mondays) are left as they are. Prints the summary in Markdown (the job's summary) and as the last line `REGRESJON {json}`.
    python3 tools/regresjon/saker.py balanse --dir DIR [--kjoring URL] [--dry]
        The balance check (simday, progweek, fiskeplay): DIR/balanse-*.txt are tonight's outputs. They are kept in the one issue
        `balanse`, and each line is compared with last night's there (the same words with the numbers taken out are the same line):
        a number that moved more than 15 % is put on top. Never fixed by a routine; it is Jonas' (klynge.py does not read it).
    python3 tools/regresjon/saker.py --selftest
        The checks of this file, on made-up data, with nothing fetched.

GitHub is reached with `gh api` and the workflow's GH_TOKEN (issues: write). --dry prints what it would do and writes nothing.
"""
from collections import defaultdict
from pathlib import Path
from statistics import median
import argparse, datetime, hashlib, json, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
REPO = 'Grubleriet-AS/FishyBusiness-'
LABEL, KRONISK, BALANSE = 'regresjon', 'kronisk', 'balanse'
KRONISK_N = 3          # nights in a row on the same test (CLAUDE.md, «Kronisk røde tester», 15.11.2026)
BAL_LIMIT = 0.15       # a balance number that moves more than this from last night goes on top (tools/regresjon/RUTINE.md before fase 5)
MARK = re.compile(r'<!-- regresjon (\{.*?\}) -->')
BAL_MARK = '<!-- balanse -->'
HIST = os.path.join(ROOT, 'tests', 'historikk.tsv')
LOGS = Path(ROOT, 'tests', 'out', 'logs')
MILJOMERKER = ('avhengighet', 'testmiljo', 'treg')
SORTERINGSMERKER = (*MILJOMERKER, 'fantes-for')
LABELS = {LABEL: ('d93f0b', 'En test som er rød i regresjonen (regresjon.yml); klynge.py leser den som en teknisk klynge'),
          KRONISK: ('b60205', 'Rød tre netter på rad på samme test'),
          'avhengighet': ('c5def5', 'Testen mangler en pakke'),
          'testmiljo': ('c5def5', 'Nettleseren startet ikke i testen'),
          'treg': ('c5def5', 'Testen gikk ut på tid sammenlignet med vanlig kjøretid'),
          'fantes-for': ('ededed', 'Samme sjekk feilet også på commiten før'),
          BALANSE: ('fbca04', 'Balansesjekken fra regresjonen: tallene natt for natt, rettes aldri av en rutine')}


def cluster_id(test):
    """The id of a test's cluster, the same each night (klynge.py and the PRs name it `klynge:<id>`)."""
    return hashlib.sha1(('regresjon:' + test).encode()).hexdigest()[:8]


def covered(test):
    """The files tests/run.py's COVER says the test covers: what a fix may touch, and how risky it is."""
    sys.path.insert(0, os.path.join(ROOT, 'tests'))
    import run as R
    return sorted(f for f, ts in R.COVER.items() if test in ts and not f.startswith('tests/'))


# ---------- apne: the tests with an open issue (steg 228) ----------
NAVN = re.compile(r'^[A-Za-z0-9_]{1,60}$')
EGNE = ('OWNER', 'MEMBER', 'COLLABORATOR')   # who, besides the workflow's own bot, may have written an issue that is trusted


def apne_tester(issues):
    """{test: issue number} of the open issues `regresjon` in GitHub's list: only an issue that has the label, the marker this file
    writes with a plain test name in it, is not a pull request, and was written by the workflow (github-actions[bot]) or by someone
    of the repository. Anyone can open an issue in a public repository and paste the marker; only these count. The lowest number
    wins when a test has two."""
    out = {}
    for i in sorted((i for i in issues or [] if isinstance(i, dict) and isinstance(i.get('number'), int)), key=lambda i: i['number']):
        if i.get('state', 'open') != 'open' or 'pull_request' in i: continue
        if LABEL not in [l['name'] if isinstance(l, dict) else l for l in i.get('labels') or []]: continue
        u = i.get('user') or {}
        if u.get('login') != 'github-actions[bot]' and i.get('author_association') not in EGNE: continue
        d = parse_issue(i)
        t = d and d.get('test')
        if isinstance(t, str) and NAVN.match(t) and t not in out: out[t] = i['number']
    return out


def hent_apne(repo=None):
    """apne_tester from GitHub (gh api, GH_TOKEN with issues: read), every page. Any fault is {}: then nothing is known, and every
    test is run as before."""
    repo = repo or os.environ.get('GITHUB_REPOSITORY') or REPO
    issues = []
    try:
        for page in range(1, 11):
            p = subprocess.run(['gh', 'api', 'repos/%s/issues?state=open&labels=%s&per_page=100&page=%d' % (repo, LABEL, page)], capture_output=True, text=True, timeout=120)
            if p.returncode: return {}
            got = json.loads(p.stdout)
            if not isinstance(got, list): return {}
            issues += got
            if len(got) < 100: break
    except Exception: return {}
    return apne_tester(issues)


def les_apne(text):
    """The line from `apne` back as {test: number}; anything else is {} (every red test is then run again)."""
    try: d = json.loads(text) if text and text.strip() else {}
    except ValueError: return {}
    if not isinstance(d, dict): return {}
    return {t: n for t, n in d.items() if isinstance(t, str) and NAVN.match(t) and isinstance(n, int) and not isinstance(n, bool)}


def apne(a):
    print(json.dumps(hent_apne(), ensure_ascii=False, sort_keys=True))
    return 0


def skal_igjen(r, saker):
    """Whether a part's result is run once more, alone: a red test, unless it already has an open issue (steg 228)."""
    return r.get('status') == 'FEIL' and r.get('test') not in (saker or {})


# ---------- FS4: test failure evidence, with no model ----------
SJEKKFEIL = re.compile(r'^\s*(?:FEIL|FAIL)(?:\s|:|$)', re.M)
PAKKEFEIL = re.compile(r'^\s*(?:ModuleNotFoundError:|ImportError:\s+(?:No module named|Missing optional dependency)\b)', re.M)
STARTFEIL = re.compile(r'^\s*(?:[\w.]*Error):\s+BrowserType\.launch(?:_persistent_context)?:', re.M)


def sidefeil(name, text):
    """The page errors in a test's log, by the test runner's own rule (tests/run.py sidefeil: one rule for both, 16.12.2026, Codex
    on PR #769). None when the runner cannot be read: then nothing is taken out of the ordinary triage."""
    try:
        import importlib.util
        spec = importlib.util.spec_from_file_location('kyst_testrun', os.path.join(ROOT, 'tests', 'run.py'))
        m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
        return m.sidefeil(name or '', (text or '').splitlines())
    except Exception:
        return None


def signal(logg, sjekk, test=None):
    """Read the runner's timeout and the test's startup errors. A failing check or a page error takes precedence: when it is unsure
    whether the fault is the game's or the test machine's, the case stays in the ordinary triage."""
    text = (sjekk or '') + '\n' + (logg or '')
    if SJEKKFEIL.search(text): return None
    pf = sidefeil(test, logg)
    if pf is None or pf: return None   # (a fault in the game is never the test machine's, and a runner that cannot be read decides nothing)
    if PAKKEFEIL.search(text): return 'avhengighet'
    if STARTFEIL.search(text): return 'testmiljo'
    if sjekk == 'gikk ut på tid': return 'timeout'
    return None


def antall_sekunder(s):
    try: return max(0, int(s))
    except (TypeError, ValueError): return 0


def sorteringshistorikk():
    """Rows from run.py's TSV and the old regression copies, using the same deduplication key as run.py historikk."""
    by = defaultdict(list)
    sett = set()
    for path in [*sorted(Path(ROOT, 'docs', 'regresjon').glob('*/historikk.tsv')), Path(HIST)]:
        try: lines = path.read_text(encoding='utf-8').splitlines()
        except OSError: continue
        for line in lines:
            r = line.split('\t')
            k = tuple(r[:7])
            if len(r) < 7 or k in sett: continue
            sett.add(k)
            try: dag = datetime.date.fromisoformat(r[0][:10])
            except ValueError: continue
            by[r[3]].append((dag, r[2], r[4], antall_sekunder(r[5]), r[6], r[8] if len(r) > 8 else ''))
    return by


def vanlig_tid(rows, day, mode):
    """Median of up to five recent days' medians, with two days needed for a comparison."""
    per_dag = defaultdict(list)
    for dato, _, status, sek, form, _ in rows:
        if status == 'OK' and form == mode and sek > 0 and 1 <= (day - dato).days <= 14:
            per_dag[dato].append(sek)
    return median([median(per_dag[d]) for d in sorted(per_dag, reverse=True)[:5]]) if len(per_dag) >= 2 else None


def sortering(r, rows, day, previous):
    """One label, or none. Only matching evidence from each red attempt can take a test out of triage."""
    check = r.get('sjekk') or ''
    attempts = r.get('fs4') or [(signal(r.get('logg'), check, r.get('test')), r.get('sekunder', 0))]
    names = {name for name, _ in attempts}
    if len(names) == 1:
        name = next(iter(names))
        if name in ('avhengighet', 'testmiljo'): return name
        if name == 'timeout':
            typical = vanlig_tid(rows, day, 'lite' if r.get('lite') else '3d')
            if typical and all(duration >= max(2 * typical, typical + 60) for _, duration in attempts):
                return 'treg'
    if previous and SJEKKFEIL.match(check):
        mode = 'lite' if r.get('lite') else '3d'
        base = [(status, earlier) for _, commit, status, _, form, earlier in rows
                if form == mode and re.fullmatch(r'[0-9a-f]{7,40}', commit) and previous.startswith(commit)]
        if base and all(status == 'FEIL' and earlier == check for status, earlier in base):
            return 'fantes-for'
    return None


def test_signal(r):
    if not NAVN.fullmatch(r['test']): return None, 0
    try: log = (LOGS / (r['test'] + '.txt')).read_text(encoding='utf-8', errors='replace')
    except OSError: log = ''
    return signal(log, r.get('sjekk'), r['test']), r.get('sekunder', 0)


def forrige_commit():
    p = subprocess.run(['git', 'rev-parse', '--verify', 'HEAD^1'], cwd=ROOT, capture_output=True, text=True)
    return p.stdout.strip() if p.returncode == 0 else None


def miljo_merke(labels):
    return next((l for l in MILJOMERKER if l in labels), None)


# ---------- igjen: in each part ----------
def hist_rows(start):
    try: lines = open(HIST, encoding='utf-8').read().splitlines()
    except OSError: return []
    rows = []
    for l in lines[start:]:
        r = l.split('\t')
        if len(r) >= 5: rows.append({'test': r[3], 'status': r[4], 'lite': len(r) > 6 and r[6] == 'lite', 'sjekk': r[8] if len(r) > 8 else '',
                                     'sekunder': antall_sekunder(r[5]) if len(r) > 5 else 0})
    return rows


UNIT_LINE = re.compile(r'^(OK|FEIL)\s+unit\s')


def unit_row(text):
    """The unit tests' result from run.py's output (they write no line in tests/historikk.tsv): status and the first red check."""
    lines = text.splitlines()
    for i, l in enumerate(lines):
        m = UNIT_LINE.match(l)
        if m:
            red = next((x.strip() for x in lines[i + 1:i + 40] if x.strip().startswith('FEIL')), '')
            return {'test': 'unit', 'status': m.group(1), 'lite': True, 'sjekk': red[:160]}
    return None


def evidence(name, status, text):
    """Don't close an issue just because an empty test exited 0. Keep run.py's special contracts."""
    if os.path.join(ROOT, 'tests') not in sys.path:
        sys.path.insert(0, os.path.join(ROOT, 'tests'))
    import run as R
    if status == 'LES':
        return name in R.READ and not R.stille(text)   # (the renderer's line alone is no measurement)
    if name == 'dbg23o':
        return R.stille(text)   # (the renderer's line from tests/_env.py is not the test's own output: run.py's rule)
    if name in R.MUST:
        return R.MUST[name][0] in text
    return any(line.startswith('OK') for line in text.splitlines())


def full_retry(test, code, rows):
    # A broken runner cannot confirm a game failure.
    if len(rows) != 1 or not rows[0] or rows[0]['test'] != test:
        return False
    return (code, rows[0]['status']) in ((0, 'OK'), (0, 'LES'), (1, 'FEIL'))


def igjen(a):
    first = hist_rows(a.fra)
    u = unit_row(open(a.logg, encoding='utf-8', errors='replace').read()) if a.logg and os.path.exists(a.logg) else None
    if u: first = [u] + first
    saker = les_apne(a.apne)
    out = []
    for r in first:
        r['del'] = a.del_ or ''; r['igjen'] = None
        if r['status'] == 'FEIL' and r['test'] != 'unit':
            r['fs4'] = [test_signal(r)]
        if r['status'] == 'FEIL' and not skal_igjen(r, saker):
            r['sak'] = saker[r['test']]   # (red with an open issue: not run again, the issue stands)
        elif r['status'] == 'FEIL':
            name = r['test']
            unit = name == 'unit'
            if not unit:
                n = len(open(HIST, encoding='utf-8').read().splitlines())
            p = subprocess.run([sys.executable, os.path.join(ROOT, 'tests', 'run.py'), 'smoke', name],
                               cwd=ROOT, stdout=subprocess.PIPE if unit else subprocess.DEVNULL, text=True)
            again = [unit_row(p.stdout)] if unit else hist_rows(n)
            if not full_retry(name, p.returncode, again):
                print(f'FEIL ny kjøring av {name} mangler entydig resultat (kode {p.returncode})', file=sys.stderr)
                return 2
            r['igjen'] = again[0]['status']
            if not unit and r['igjen'] == 'FEIL':
                r['fs4'].append(test_signal(again[0]))
                if again[0]['sjekk']: r['sjekk'] = again[0]['sjekk']
        final = r['igjen'] or r['status']
        if final in ('OK', 'LES'):
            log = LOGS / (r['test'] + '.txt')
            if not log.is_file() or not evidence(r['test'], final, log.read_text(encoding='utf-8', errors='replace')):
                print(f'FEIL mangler sjekk i {log}', file=sys.stderr)
                return 2
        out.append(r)
    json.dump(out, open(a.out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('%d tester, %d røde første gang, %d av dem med åpen sak (ikke kjørt på nytt), %d røde alene' % (
        len(out), sum(r['status'] == 'FEIL' for r in out), sum(bool(r.get('sak')) for r in out), sum(r['igjen'] == 'FEIL' for r in out)))
    return 0


# ---------- saker: once, after the parts ----------
def merge(results):
    """test -> the last result for it (a test is in one part only; the unit tests are «unit»)."""
    by = {}
    for r in results: by[r['test']] = r
    return by


def verdict(r):
    if r['status'] == 'FEIL' and r.get('igjen') == 'OK': return 'ustabil'
    if r['status'] == 'FEIL': return 'rod'
    if r['status'] == 'OK': return 'gronn'
    return 'les'   # LES: numbers to read, never an issue


def parse_issue(i):
    m = MARK.search(i.get('body') or '')
    if not m: return None
    try: d = json.loads(m.group(1))
    except ValueError: return None
    if not isinstance(d, dict): return None
    d['number'] = i['number']; d['labels'] = [l['name'] if isinstance(l, dict) else l for l in i.get('labels') or []]
    return d


def plan(by, issues, today, modus, history=None, previous=None):
    """What to do with the issues, without doing it: [(action, test, data)]. action: open, update, close."""
    open_ = {}
    for i in issues:
        d = parse_issue(i)
        if d and d.get('test'): open_[d['test']] = d
    acts = []
    history = history or {}
    day = datetime.date.fromisoformat(today)
    for t, r in sorted(by.items()):
        v = verdict(r); d = open_.get(t)
        if v == 'rod':
            if not d and r.get('sak') and r.get('igjen') is None:
                continue   # one red run opens nothing if the issue disappeared after planning
            label = sortering(r, history.get(t, ()), day, previous)
            if d:
                nights = int(d.get('netter') or 1) + (0 if d.get('sist') == today else 1)
                acts.append(('update', t, {'netter': nights, 'forst': d.get('forst') or today, 'sist': today, 'sjekk': r.get('sjekk') or d.get('sjekk', ''),
                                          'number': d['number'], 'kronisk': nights >= KRONISK_N, 'hadde_kronisk': KRONISK in d['labels'],
                                          'en_gang': bool(r.get('sak')) and r.get('igjen') is None, 'sortering': label,
                                          'gamle_sorteringer': [l for l in SORTERINGSMERKER if l in d['labels']]}))
            else:
                acts.append(('open', t, {'netter': 1, 'forst': today, 'sist': today, 'sjekk': r.get('sjekk', ''), 'kronisk': False, 'sortering': label}))
        elif v == 'gronn' and d:
            acts.append(('close', t, {'number': d['number']}))
    return acts


def body(t, d, files, commits, run_url, modus):
    cid = cluster_id(t)
    meta = {'test': t, 'id': cid, 'netter': d['netter'], 'forst': d['forst'], 'sist': d['sist'], 'sjekk': (d.get('sjekk') or '')[:300]}
    L = ['<!-- regresjon %s -->' % json.dumps(meta, ensure_ascii=False),
         '**`%s` er rød i regresjonen** (`klynge:%s`): %d %s på rad, først %s, sist %s (%s).' % (
             t, cid, d['netter'], 'natt' if d['netter'] == 1 else 'netter', d['forst'], d['sist'], 'natt til mandag, med 3D' if modus == 'uke' else 'natt'),
         '', ('Rød i den siste regresjonen, og ikke kjørt en gang til alene: saken var alt åpen (steg 228). Den ble åpnet etter to røde kjøringer med samme frø.'
              if d.get('en_gang') else 'Rød to ganger med samme frø (`seed=1`), andre gang alene: ikke et dårlig kast.'), '', 'Sjekken:', '', '```', (d.get('sjekk') or '(ingen sjekklinje: se loggen)')[:300], '```', '']
    if files: L += ['Filene testen dekker (`COVER` i `tests/run.py`): ' + ', '.join('`%s`' % f for f in files[:20]) + (' …' if len(files) > 20 else ''), '']
    if commits:
        L += ['Commitene fra regresjonen før den første røde natta som rører dem:', ''] + ['- %s' % c for c in commits[:12]] + ['']
    if run_url: L += ['Kjøringen og loggene (artefaktene `logg-…`): ' + run_url, '']
    label = d.get('sortering')
    if label: L += ['Sortert som `%s`.' % label, '']
    if label in MILJOMERKER:
        oppfolging = 'Saken står i dagsmeldingen til Jonas.'
    else:
        oppfolging = ('Driften leser saken som en teknisk klynge og prioriterer spillernes feil først. '
                       'En PR som retter feilen, nevner `klynge:%s`.' % cid)
    L += ['---', oppfolging + ' Å endre eller slå av en sjekk krever Jonas (`CLAUDE.md`). '
          'Saken lukkes av regresjonen når testen er grønn igjen.']
    return '\n'.join(L)


def gh(args, data=None):
    p = subprocess.run(['gh', 'api'] + args + (['--input', '-'] if data is not None else []), input=json.dumps(data) if data is not None else None,
                       capture_output=True, text=True, cwd=ROOT)
    if p.returncode: raise RuntimeError('gh api %s: %s' % (' '.join(args[:3]), (p.stderr or p.stdout).strip()[:300]))
    return json.loads(p.stdout) if p.stdout.strip() else None


def sider(path):
    sep = '&' if '?' in path else '?'
    for page in range(1, 11):
        rows = gh(['%s%sper_page=100&page=%d' % (path, sep, page)]) or []
        yield from rows
        if len(rows) < 100: return
    raise RuntimeError('GitHub-lista er lengre enn ti sider: ' + path)


def hent_regresjon():
    return [i for i in sider('repos/%s/issues?state=open&labels=%s' % (REPO, LABEL)) if 'pull_request' not in i]


def ensure_labels():
    have = {l['name'] for l in sider('repos/%s/labels' % REPO)}
    for n, (c, d) in LABELS.items():
        if n not in have: gh(['-X', 'POST', 'repos/%s/labels' % REPO], {'name': n, 'color': c, 'description': d})


def since_for(forst, modus):
    """From when the commits are looked at: the regression before the first red night (two days back at night, eight on Mondays)."""
    d = datetime.date.fromisoformat(forst) - datetime.timedelta(days=8 if modus == 'uke' else 2)
    return d.isoformat()


def commits_for(files, since):
    if not files: return []
    p = subprocess.run(['git', 'log', '--since=' + since, '--no-merges', '--format=%h %ad %s', '--date=short', 'origin/ccr-5e1ba2f4-pusvyd', '--'] + files,
                       capture_output=True, text=True, cwd=ROOT)
    return [l[:140] for l in p.stdout.splitlines() if l.strip()]


def summary_md(by, acts, modus, run_url):
    v = {t: verdict(r) for t, r in by.items()}
    red = sorted(t for t, x in v.items() if x == 'rod'); flaky = sorted(t for t, x in v.items() if x == 'ustabil')
    ok = sum(x == 'gronn' for x in v.values())
    L = ['# Regresjonen %s: %d OK, %d røde, %d ustabile' % ('natt til mandag (med 3D)' if modus == 'uke' else 'i natt', ok, len(red), len(flaky)), '']
    new = [t for a, t, d in acts if a == 'open']
    if new: L += ['**Nytt rødt:** ' + ', '.join('`%s`' % t for t in new), '']
    kr = [t for a, t, d in acts if a == 'update' and d['kronisk'] and not d['hadde_kronisk']]
    if kr: L += ['**Kronisk nå (tre netter på rad):** ' + ', '.join('`%s`' % t for t in kr), '']
    oppdatert = {t for a, t, d in acts if a == 'update'}   # (not one whose issue was gone when the night was summed up)
    once = sorted(t for t in red if by[t].get('sak') and by[t].get('igjen') is None and t in oppdatert)
    twice = [t for t in red if not (by[t].get('sak') and by[t].get('igjen') is None)]
    if twice: L += ['Røde (to ganger, andre gang alene): ' + ', '.join('`%s`' % t for t in twice), '']
    if once: L += ['Røde med åpen sak fra før (ikke kjørt på nytt): ' + ', '.join('`%s`' % t for t in once), '']
    borte = sorted(t for t in red if by[t].get('sak') and by[t].get('igjen') is None and t not in oppdatert)
    if borte: L += ['Røde én gang, og saken var borte da natta ble summert (ingen ny sak; kjøres to ganger neste natt): ' + ', '.join('`%s`' % t for t in borte), '']
    if flaky: L += ['Ustabile (røde, så grønne alene; ingen sak): ' + ', '.join('`%s`' % t for t in flaky), '']
    closed = [t for a, t, d in acts if a == 'close']
    if closed: L += ['Grønne igjen (saken lukket): ' + ', '.join('`%s`' % t for t in closed), '']
    if run_url: L += [run_url]
    return '\n'.join(L), {'ok': ok, 'rode': red, 'ustabile': flaky, 'nye': new, 'kronisk': kr, 'lukket': closed}


def load_results(d):
    out = []
    for root, _, files in os.walk(d):
        for f in sorted(files):
            if f.startswith('resultat') and f.endswith('.json'):
                try: out += json.load(open(os.path.join(root, f), encoding='utf-8'))
                except ValueError: print('::warning::%s kunne ikke leses' % f)
    return out


def saker(a):
    today = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%d')
    by = merge(load_results(a.dir))
    issues = [] if a.dry and os.environ.get('SAKER_UTEN_GH') else hent_regresjon()
    acts = plan(by, issues, today, a.modus, sorteringshistorikk(), forrige_commit())
    if not a.dry: ensure_labels()
    for act, t, d in acts:
        if act == 'close':
            print('lukker #%d (%s er grønn)' % (d['number'], t))
            if not a.dry:
                gh(['-X', 'POST', 'repos/%s/issues/%d/comments' % (REPO, d['number'])], {'body': 'Grønn i regresjonen %s%s. Lukket av `regresjon.yml`.' % (today, (': ' + a.kjoring) if a.kjoring else '')})
                gh(['-X', 'PATCH', 'repos/%s/issues/%d' % (REPO, d['number'])], {'state': 'closed', 'state_reason': 'completed'})
            continue
        files = covered(t)
        since = since_for(d['forst'], a.modus)
        b = body(t, d, files, commits_for(files, since), a.kjoring, a.modus)
        title = 'Regresjon: %s er rød%s' % (t, (' (%s)' % d['sjekk'][:70]) if d.get('sjekk') else '')
        label = d['sortering']
        labels = [LABEL] + ([KRONISK] if d['kronisk'] else []) + ([label] if label else [])
        sortert = ' [%s]' % label if label else ''
        if act == 'open':
            print('åpner sak: %s%s' % (title, sortert))
            if not a.dry: gh(['-X', 'POST', 'repos/%s/issues' % REPO], {'title': title, 'body': b, 'labels': labels})
        else:
            print('oppdaterer #%d: %s, %d netter%s%s' % (d['number'], t, d['netter'], ', kronisk' if d['kronisk'] else '', sortert))
            if not a.dry:
                path = 'repos/%s/issues/%d' % (REPO, d['number'])
                gamle = d['gamle_sorteringer']
                for old in gamle:
                    if old != label: gh(['-X', 'DELETE', path + '/labels/' + old])
                add = ([KRONISK] if d['kronisk'] and not d['hadde_kronisk'] else []) + ([label] if label and label not in gamle else [])
                if add: gh(['-X', 'POST', path + '/labels'], {'labels': add})
                gh(['-X', 'PATCH', path], {'title': title, 'body': b})
    md, s = summary_md(by, acts, a.modus, a.kjoring)
    print(md)
    if os.environ.get('GITHUB_STEP_SUMMARY'): open(os.environ['GITHUB_STEP_SUMMARY'], 'a', encoding='utf-8').write(md + '\n')
    print('REGRESJON ' + json.dumps(s, ensure_ascii=False))
    return 0


# ---------- balanse: the balance check ----------
NUMS = re.compile(r'-?\d+(?:[.,]\d+)?')


def bal_lines(text):
    """{key: [numbers]} for each line with a number; the key is the line with its numbers taken out (and the n-th such line)."""
    out, seen = {}, {}
    for l in text.splitlines():
        l = l.strip()
        nums = NUMS.findall(l)
        if not nums or len(l) > 400: continue
        k = NUMS.sub('#', l)
        seen[k] = seen.get(k, 0) + 1
        if seen[k] > 1: k = '%s [%d]' % (k, seen[k])
        out[k] = [float(n.replace(',', '.')) for n in nums]
    return out


def bal_compare(prev, now):
    """[(key, old, new, share)] for the numbers that moved more than BAL_LIMIT; a line missing on either side is left out."""
    out = []
    for k, ns in now.items():
        ps = prev.get(k)
        if not ps or len(ps) != len(ns): continue
        for o, n in zip(ps, ns):
            if o == n: continue
            share = abs(n - o) / abs(o) if o else 1.0
            if share > BAL_LIMIT and abs(n - o) >= 1: out.append((k, o, n, share))
    return out


def bal_body(outputs, moved, today, run_url):
    L = [BAL_MARK, '**Balansesjekken %s** (`simday`, `progweek`, `fiskeplay`, hele kysten, frø 1; `regresjon.yml`).' % today, '']
    if moved:
        L += ['**Over 15 % fra natta før:**', ''] + ['- `%s`: %g → %g (%+.0f %%)' % (k[:160], o, n, (n - o) / o * 100 if o else 100) for k, o, n, s in moved[:40]] + ['']
    else: L += ['Ingen tall flyttet seg mer enn 15 % fra natta før.', '']
    if run_url: L += ['Kjøringen: ' + run_url, '']
    L += ['Rettes aldri av en rutine (Driften leser ikke denne saken): det er Jonas som avgjør balansen. Utskriften fra i natt under er det neste natt sammenlignes med.', '']
    for name, text in sorted(outputs.items()):
        keep = '\n'.join(l for l in text.splitlines() if NUMS.search(l))[-12000:]
        L += ['<details><summary>%s</summary>' % name, '', '```text', keep, '```', '</details>', '']
    return '\n'.join(L)


def bal_prev(b):
    """The outputs kept in the issue's body: {name: text}."""
    out = {}
    for m in re.finditer(r'<details><summary>([^<]+)</summary>\s*```text\n(.*?)\n```', b or '', re.S): out[m.group(1)] = m.group(2)
    return out


def balanse(a):
    today = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%d')
    outputs = {}
    for f in sorted(os.listdir(a.dir)) if os.path.isdir(a.dir) else []:
        if f.startswith('balanse-') and f.endswith('.txt'): outputs[f[8:-4]] = open(os.path.join(a.dir, f), encoding='utf-8', errors='replace').read()
    if not outputs: print('Ingen utskrift fra balansesjekken'); return 1
    issues = [] if a.dry and os.environ.get('SAKER_UTEN_GH') else gh(['repos/%s/issues?state=open&labels=%s&per_page=10' % (REPO, BALANSE)]) or []
    issue = next((i for i in issues if BAL_MARK in (i.get('body') or '')), None)
    prev = bal_prev(issue.get('body') if issue else '')
    moved = []
    for name, text in outputs.items(): moved += [('%s: %s' % (name, k), o, n, s) for k, o, n, s in bal_compare(bal_lines(prev.get(name, '')), bal_lines(text))]
    b = bal_body(outputs, moved, today, a.kjoring)
    print('%d tall over 15 %% fra natta før' % len(moved))
    for k, o, n, s in moved[:20]: print('  %s: %g -> %g' % (k[:120], o, n))
    if not a.dry:
        ensure_labels()
        if issue: gh(['-X', 'PATCH', 'repos/%s/issues/%d' % (REPO, issue['number'])], {'body': b})
        else: gh(['-X', 'POST', 'repos/%s/issues' % REPO], {'title': 'Balansesjekken natt for natt', 'body': b, 'labels': [BALANSE]})
        if moved and issue: gh(['-X', 'POST', 'repos/%s/issues/%d/comments' % (REPO, issue['number'])], {'body': '%s: %d tall over 15 %% fra natta før (øverst i saken).' % (today, len(moved))})
    if os.environ.get('GITHUB_STEP_SUMMARY'):
        open(os.environ['GITHUB_STEP_SUMMARY'], 'a', encoding='utf-8').write('\n## Balansen\n\n%d tall over 15 %% fra natta før.\n' % len(moved))
    return 0


# ---------- the checks ----------
def selftest():
    bad = []
    def eq(what, got, want):
        if got != want: bad.append('%s: %r, ventet %r' % (what, got, want))
    for name, status, text, expected in [
            ('unit', 'OK', '0 OK, 0 FEIL', False), ('unit', 'OK', 'OK første', True),
            ('boottest', 'OK', 'startet', False), ('boottest', 'OK', '', False),
            ('boottest', 'OK', 'startet\nOK meny', True), ('dbg23o', 'OK', '', True),
            ('dbg23o', 'OK', '   gl: ANGLE (Mesa, llvmpipe (LLVM 22.1.2 256 bits), OpenGL ES 3.2)\n', True), ('dbg23o', 'OK', 'FEIL gl: ba om mesa, fikk SwiftShader\n', False),
            ('dbg23o', 'OK', '   gl: ANGLE (Mesa)\nnoe annet\n', False), ('dbg23o', 'OK', 'gl: uten innrykk\n', False),
            ('calib', 'LES', '', False), ('calib', 'LES', '12.4', True),
            ('calib', 'LES', '   gl: ANGLE (Mesa, llvmpipe)\n', False), ('calib', 'LES', '   gl: ANGLE (Mesa, llvmpipe)\n12.4\n', True),
            ('trip2', 'OK', 'OK start', False), ('trip2', 'OK', '{"st":"port"}', True)]:
        eq('spor av sjekk ' + name, evidence(name, status, text), expected)
    for test in ('unit', 'boottest'):
        row = {'test': test, 'status': 'FEIL'}
        eq('rød bekreftet alene', full_retry(test, 1, [row]), True)
        eq('grønn alene', full_retry(test, 0, [dict(row, status='OK')]), True)
        for code, rows in [(1, []), (1, [None]), (1, [row, row]), (2, [row]), (0, [row]), (1, [dict(row, test='annen')])]:
            eq('ukjent utfall ved ny kjøring', full_retry(test, code, rows), False)
    eq('id fast', cluster_id('errtest'), cluster_id('errtest')); eq('id 8 hex', bool(re.fullmatch(r'[0-9a-f]{8}', cluster_id('x'))), True)
    eq('rød', verdict({'status': 'FEIL', 'igjen': 'FEIL'}), 'rod'); eq('ustabil', verdict({'status': 'FEIL', 'igjen': 'OK'}), 'ustabil')
    eq('grønn', verdict({'status': 'OK'}), 'gronn'); eq('les', verdict({'status': 'LES'}), 'les')
    samples = [
        ('pakke', 'Traceback (most recent call last):\nModuleNotFoundError: No module named \'playwright\'\n', 'avhengighet'),
        ('nettleser', 'playwright._impl._errors.Error: BrowserType.launch: Executable doesn\'t exist at /tmp/chromium\n', 'testmiljo'),
        ('tid', 'OK båten er lastet\n', 'treg'),
        ('gammel', 'FEIL samme sjekk som før\n', 'fantes-for'),
        ('spill', 'FEIL båten kom aldri til kaia\n', None),
    ]
    red = {t: {'test': t, 'status': 'FEIL', 'igjen': 'FEIL', 'logg': log, 'lite': True,
               'sjekk': 'gikk ut på tid' if t == 'tid' else log.strip().splitlines()[-1], 'sekunder': 900}
           for t, log, _ in samples}
    day = datetime.date(2026, 12, 16)
    night1, night2 = day - datetime.timedelta(days=2), day - datetime.timedelta(days=1)
    previous = 'a' * 40
    history = {'tid': [(night1, 'b' * 7, 'OK', 120, 'lite', ''), (night2, 'c' * 7, 'OK', 180, 'lite', '')],
               'gammel': [(night2, previous[:7], 'FEIL', 100, 'lite', 'FEIL samme sjekk som før')]}
    sorted_acts = {t: d for _, t, d in plan(red, [], day.isoformat(), 'natt', history, previous)}
    for t, _, label in samples:
        eq('FS4: sorterer ' + t, sorted_acts[t].get('sortering'), label)
    eq('FS4: gammel ImportError for en pakke', signal('ImportError: No module named pillow', ''), 'avhengighet')
    eq('FS4: import av et internt symbol', signal('ImportError: cannot import name X from Y', ''), None)
    eq('FS4: vanlig sjekk trumfer miljøsignal', signal('FEIL båten lå fast\nModuleNotFoundError: No module named X', ''), None)
    # (16.12.2026, Codex om PR #763: en ekte feil på siden ved siden av en manglende pakke skal til vanlig triage, ikke forbi Opus)
    eq('FS4: feil på siden trumfer pakkefeil', signal("errors: ['TypeError: x is undefined']\nModuleNotFoundError: No module named 'pyproj'", ''), None)
    eq('FS4: sidefeil uten kolon trumfer pakkefeil', signal("sidefeil ['ReferenceError: y']\nModuleNotFoundError: No module named X", ''), None)
    eq('FS4: page errors trumfer nettleserstart', signal("page errors: ['Error: z']\nError: BrowserType.launch: x", ''), None)
    eq('FS4: page error i entall trumfer pakkefeil', signal("page error: ['TypeError']\nModuleNotFoundError: No module named X", ''), None)
    eq('FS4: trip2 skriver sidefeil som en naken liste', signal("['TypeError: a']\nModuleNotFoundError: No module named X", '', 'trip2'), None)
    eq('FS4: tut skriver sidefeil som en naken liste', signal("['TypeError: a']\nModuleNotFoundError: No module named X", '', 'tut'), None)
    eq('FS4: en naken liste fra en annen test er ikke sidefeil', signal("['a', 'b']\nModuleNotFoundError: No module named X", '', 'geartest'), 'avhengighet')
    eq('#771: sidefeil med enhet i parentes trumfer pakkefeil', signal("errors (phone): ['TypeError']\nModuleNotFoundError: No module named X", '', 'hudtest'), None)
    eq('#771: med et merke i parentesen', signal("errors (phone on its side ligg): ['TypeError']\nModuleNotFoundError: No module named X", '', 'hudtest'), None)
    eq('#771: en tom liste med enhet stopper ikke pakkefeilen', signal("errors (tablet): []\nModuleNotFoundError: No module named X", '', 'hudtest'), 'avhengighet')
    eq('FS4: tomme sidefeil stopper ikke pakkefeilen', signal("errors: []\nsidefeil: []\nModuleNotFoundError: No module named 'pyproj'", ''), 'avhengighet')
    eq('FS4: Playwright etter start er ikke nettleserstart', signal('TimeoutError: Page.click: Timeout 30000ms exceeded.', ''), None)
    eq('FS4: ingen vanlig tid fra bare én dag', sortering(red['tid'], history['tid'][:1], day, previous), None)
    eq('FS4: en annen tegnemodus kan ikke brukes', sortering(dict(red['tid'], lite=False), history['tid'], day, previous), None)
    eq('FS4: ingen merkelapp nær vanlig tid', sortering(dict(red['tid'], sekunder=200), history['tid'], day, previous), None)
    eq('FS4: begge forsøk må peke på samme årsak',
       sortering(dict(red['pakke'], fs4=[(None, 40), ('avhengighet', 1)]), (), day, previous), None)
    eq('FS4: timeout i begge forsøk blir treg',
       sortering(dict(red['tid'], fs4=[('timeout', 800), ('timeout', 900)]), history['tid'], day, previous), 'treg')
    eq('FS4: rødt på en annen commit teller ikke', sortering(red['gammel'], history['gammel'], day, 'd' * 40), None)
    eq('FS4: grønt og rødt på samme commit er ikke sikkert fra før',
       sortering(red['gammel'], history['gammel'] + [(night2, previous[:7], 'OK', 100, 'lite', '')], day, previous), None)
    eq('FS4: annen rød sjekk på commiten før teller ikke',
       sortering(dict(red['gammel'], sjekk='FEIL en annen sjekk'), history['gammel'], day, previous), None)
    eq('FS4: flakete tester får ingen sak', plan({'pakke': dict(red['pakke'], igjen='OK')}, [], day.isoformat(), 'natt'), [])
    mk = lambda n, t, netter, sist, labels=(): {'number': n, 'labels': [{'name': l} for l in labels], 'body': '<!-- regresjon %s -->\ntekst' % json.dumps(
        {'test': t, 'netter': netter, 'forst': '2026-11-17', 'sist': sist, 'sjekk': 'gammel'})}
    issues = [mk(5, 'aaa', 2, '2026-11-18'), mk(6, 'bbb', 1, '2026-11-18'), mk(7, 'ccc', 3, '2026-11-19', ['regresjon', 'kronisk']), mk(8, 'ddd', 1, '2026-11-18')]
    old = mk(9, 'pakke', 2, '2026-12-15', [LABEL, 'testmiljo', 'trenger-jonas'])
    a = plan({'pakke': red['pakke']}, [old], day.isoformat(), 'natt')[0][2]
    eq('FS4: ny årsak erstatter den gamle og natta kan fortsatt gi kronisk',
       (a['sortering'], a['gamle_sorteringer'], a['kronisk']), ('avhengighet', ['testmiljo'], True))
    eq('FS4: miljøsakens beskrivelse viser dagsmeldingen', 'Saken står i dagsmeldingen' in body('pakke', a, [], [], '', 'natt'), True)
    by = merge([{'test': 'aaa', 'status': 'FEIL', 'igjen': 'FEIL', 'sjekk': 'FEIL ny'}, {'test': 'bbb', 'status': 'OK', 'igjen': None},
                {'test': 'ccc', 'status': 'FEIL', 'igjen': 'FEIL', 'sjekk': ''}, {'test': 'eee', 'status': 'FEIL', 'igjen': 'FEIL', 'sjekk': 'FEIL x'},
                {'test': 'fff', 'status': 'FEIL', 'igjen': 'OK', 'sjekk': 'FEIL y'}, {'test': 'ggg', 'status': 'OK', 'igjen': None}])
    acts = {(a, t): d for a, t, d in plan(by, issues, '2026-11-19', 'natt')}
    eq('rød igjen: tre netter, kronisk', (acts.get(('update', 'aaa')) or {}).get('netter'), 3)
    eq('kronisk satt ved tre', (acts.get(('update', 'aaa')) or {}).get('kronisk'), True)
    eq('ny sjekk', (acts.get(('update', 'aaa')) or {}).get('sjekk'), 'FEIL ny')
    eq('grønn lukker', ('close', 'bbb') in acts, True)
    eq('samme natt to ganger teller ikke', (acts.get(('update', 'ccc')) or {}).get('netter'), 3)
    eq('tom sjekk beholder den gamle', (acts.get(('update', 'ccc')) or {}).get('sjekk'), 'gammel')
    eq('ny rød åpner', ('open', 'eee') in acts, True)
    eq('ustabil åpner ingen sak', any(t == 'fff' for _, t in acts), False)
    eq('grønn uten sak: ingenting', any(t == 'ggg' for _, t in acts), False)
    eq('ikke kjørt i natt: urørt', any(t == 'ddd' for _, t in acts), False)
    eq('commitene fra natta før', since_for('2026-11-19', 'natt'), '2026-11-17'); eq('commitene fra uka før', since_for('2026-11-23', 'uke'), '2026-11-15')
    b = body('aaa', acts[('update', 'aaa')], ['src/js/x.js'], ['abc1234 2026-11-18 noe'], 'https://run', 'natt')
    d = parse_issue({'number': 5, 'labels': [], 'body': b})
    eq('saken leses tilbake', (d or {}).get('netter'), 3); eq('klynge i saken', ('klynge:' + cluster_id('aaa')) in b, True)
    md, s = summary_md(by, plan(by, issues, '2026-11-19', 'natt'), 'natt', '')
    eq('oppsummering: nye', s['nye'], ['eee']); eq('oppsummering: ustabile', s['ustabile'], ['fff']); eq('oppsummering: kronisk nå', s['kronisk'], ['aaa'])
    # the balance: the same line with other numbers, a line that moved little, and a line that is new
    prev = 'Husøy 500 kg på 3,1 t\nprogweek: 302 kg per tur\nlinje uten tall\nkassen 1000 kr'
    now = 'Husøy 500 kg på 3,2 t\nprogweek: 142 kg per tur\nlinje uten tall\nkassen 1100 kr\nny linje 7'
    mv = bal_compare(bal_lines(prev), bal_lines(now))
    eq('balanse: bare det som flyttet over 15 %', [(k, o, n) for k, o, n, s_ in mv], [('progweek: # kg per tur', 302.0, 142.0)])
    eq('balanse: komma som desimal', bal_lines('3,5 t')['# t'], [3.5])
    eq('balanse: like linjer nummereres', sorted(bal_lines('a 1\na 2')), ['a #', 'a # [2]'])
    eq('enhetstestene fra loggen', unit_row('Bygg først\nFEIL unit          12 s  Node      5 FEIL\n       FEIL vind: 3\nOK   x'),
       {'test': 'unit', 'status': 'FEIL', 'lite': True, 'sjekk': 'FEIL vind: 3'})
    eq('enhetstestene grønne', (unit_row('OK   unit           9 s  Node      5140 OK') or {}).get('status'), 'OK'); eq('ingen enhetstester', unit_row('OK   x'), None)
    eq('balanse: utskriften leses tilbake', bal_prev(bal_body({'simday': 'x 1\ny 2'}, [], '2026-11-19', '')), {'simday': 'x 1\ny 2'})
    # steg 228: a red test with an open issue is not run again. Which issues count (apne_tester), the line between the jobs
    # (les_apne), the choice (skal_igjen), and what the one red run does to the issue (plan)
    bot = lambda n, t, **k: dict({'number': n, 'state': 'open', 'user': {'login': 'github-actions[bot]'}, 'author_association': 'NONE',
                                  'labels': [{'name': LABEL}], 'body': '<!-- regresjon %s -->' % json.dumps({'test': t, 'netter': 2, 'forst': '2026-11-17', 'sist': '2026-11-18'})}, **k)
    lst = [bot(11, 'aaa'), bot(12, 'utenfra', user={'login': 'noen'}), bot(13, 'medlem', user={'login': 'jonas'}, author_association='COLLABORATOR'),
           bot(14, 'somPR', pull_request={}), bot(15, 'utenmerke', labels=[{'name': 'annet'}]), bot(16, '../x'), bot(17, 'lukket', state='closed'), bot(18, 'aaa')]
    eq('åpne saker: bare workflowens egne og repoets folk, med merkelappen', apne_tester(lst), {'aaa': 11, 'medlem': 13})
    eq('åpne saker: søppel er ingen', apne_tester([None, {'number': 1}, 'x']), {})
    eq('linja mellom jobbene leses tilbake', les_apne(json.dumps(apne_tester(lst))), {'aaa': 11, 'medlem': 13})
    eq('linja: søppel er tom', [les_apne('ikke json'), les_apne('[1]'), les_apne(''), les_apne('{"a b": 1, "ok": true, "x": "1"}')], [{}, {}, {}, {}])
    sk = {'aaa': 11}
    eq('rød med åpen sak kjøres ikke på nytt', skal_igjen({'test': 'aaa', 'status': 'FEIL'}, sk), False)
    eq('rød uten sak kjøres på nytt', skal_igjen({'test': 'bbb', 'status': 'FEIL'}, sk), True)
    eq('grønn kjøres ikke på nytt', skal_igjen({'test': 'aaa', 'status': 'OK'}, sk), False)
    eq('saklista ukjent: rød kjøres på nytt som før', skal_igjen({'test': 'aaa', 'status': 'FEIL'}, les_apne('ikke json')), True)
    by2 = merge([{'test': 'aaa', 'status': 'FEIL', 'igjen': None, 'sak': 5, 'sjekk': 'FEIL ny'}, {'test': 'hhh', 'status': 'FEIL', 'igjen': None, 'sak': 99, 'sjekk': 'FEIL z'},
                 {'test': 'bbb', 'status': 'OK', 'igjen': None}])
    acts2 = {(a, t): d for a, t, d in plan(by2, issues, '2026-11-19', 'natt')}
    eq('rød én gang med åpen sak: natta telles', (acts2.get(('update', 'aaa')) or {}).get('netter'), 3)
    eq('rød én gang med åpen sak: kronisk som før', (acts2.get(('update', 'aaa')) or {}).get('kronisk'), True)
    eq('rød én gang, saken er borte: ingen ny sak på én rød kjøring', any(t == 'hhh' for _, t in acts2), False)
    eq('grønn første gang lukker saken som før', ('close', 'bbb') in acts2, True)
    eq('rød to ganger uten sak åpner fortsatt', ('open', 'eee') in acts, True)
    b2 = body('aaa', acts2[('update', 'aaa')], [], [], '', 'natt')
    eq('saken sier at testen ikke ble kjørt på nytt', 'ikke kjørt en gang til alene' in b2 and 'andre gang alene' not in b2, True)
    eq('saken etter to røde sier det som før', 'andre gang alene: ikke et dårlig kast' in b, True)
    md2, s2 = summary_md(by2, plan(by2, issues, '2026-11-19', 'natt'), 'natt', '')
    eq('oppsummeringen skiller dem', 'Røde med åpen sak fra før (ikke kjørt på nytt): `aaa`\n' in md2 + '\n', True)
    eq('den som mistet saken, står i sin egen linje', 'saken var borte da natta ble summert (ingen ny sak; kjøres to ganger neste natt): `hhh`' in md2, True)
    # covered() reads tests/run.py's COVER: errtest covers the error trap, never a test file
    cv = covered('errtest')
    eq('COVER: errtest dekker errtrap.js', 'src/js/errtrap.js' in cv, True); eq('COVER: ingen testfiler', any(f.startswith('tests/') for f in cv), False)
    for b_ in bad: print('FEIL ' + b_)
    print('OK selvtest saker.py' if not bad else '%d FEIL' % len(bad))
    return 1 if bad else 0


def main():
    if '--selftest' in sys.argv: sys.exit(selftest())
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    sub = ap.add_subparsers(dest='cmd', required=True)
    g = sub.add_parser('igjen'); g.add_argument('--fra', type=int, required=True); g.add_argument('--out', required=True); g.add_argument('--del', dest='del_', default=''); g.add_argument('--logg', default='')
    g.add_argument('--apne', default=''); sub.add_parser('apne')
    s = sub.add_parser('saker'); s.add_argument('--dir', required=True); s.add_argument('--modus', choices=['natt', 'uke'], required=True); s.add_argument('--kjoring', default=''); s.add_argument('--dry', action='store_true')
    b = sub.add_parser('balanse'); b.add_argument('--dir', required=True); b.add_argument('--kjoring', default=''); b.add_argument('--dry', action='store_true')
    a = ap.parse_args()
    sys.exit({'igjen': igjen, 'saker': saker, 'balanse': balanse, 'apne': apne}[a.cmd](a))


if __name__ == '__main__':
    main()
