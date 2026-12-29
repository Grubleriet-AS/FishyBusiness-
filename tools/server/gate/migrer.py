#!/usr/bin/env python3
"""The production migrations, run from the gate's server in the release (live-drift fase 3, 18.11.2026; Jonas: «Kjør
produksjonsmigreringene fra Hetzner-serveren i selve slippet»).

The release job (.github/workflows/slipp.yml, «migreringer: hetzner») uploads a question to /srv/dsb-gate/in/migrer: {"id", "commit"}.
That starts dsb-migrer.service (tools/server/gate/setup.sh), which runs this as the gate's user with the database URL from
/etc/dsb-migrer.env (root only; never at GitHub). It takes nothing but the commit from the question:

1. The commit must be on the working branch (GitHub's compare: the branch is at it or past it), so only what has passed a merge can run.
2. The migrations are the files under supabase/migrations/ that the commit adds or changes compared with main (what the release brings),
   fetched from GitHub at that commit, in name order. Never SQL from the upload. The folder is read whole on both sides and compared
   here: GitHub's own comparison gives at most 300 files, and for the release of 29.12.2026 (777 files, seven migrations) it had none of
   them, so this would have said «ingen migreringer» and go (it was seen first, and they were run by hand). The release job holds it to
   the same: every migration of the release must be in the answer.
3. Each must be `ok` by the static check installed here from the repository (/opt/dsb-gate/migsjekk.py, tools/ci/migsjekk.py): only
   expansion, safe to run twice. One that is `jonas` or `stopp` stops it all before anything runs: Jonas runs that one by hand.
4. Each runs in its own transaction (psql --single-transaction, ON_ERROR_STOP), and is written to supabase_migrations.schema_migrations
   with its file name, as apply_migration does. The first that fails stops the rest; those before it stay (expansion only).

The answer goes to /srv/dsb-gate/out/migrer.json ({"id", "ok", "kjort", "hvorfor"}) and the log to out/migrer-log.txt: file names and
psql's errors, never data. Exits 0 always (the answer is in the file); 2 on a fault of its own.

    python3 migrer.py run          what the service runs
    python3 migrer.py --dry COMMIT  which files a release of COMMIT would run, and the check's answer, without the database
    python3 migrer.py --selftest    the checks of the plan and of the release's own step, without network or database
    python3 migrer.py --lokal FILE…  the same check and run for files in a checkout, with SUPABASE_DB_URL from the environment: what
                                    .github/workflows/migreringer.yml does on the test project (exits 1 when it stops)
"""
import json, os, re, subprocess, sys, tempfile, time, urllib.error, urllib.request

REPO = 'Grubleriet-AS/FishyBusiness-'
WORK, PROD = 'ccr-5e1ba2f4-pusvyd', 'main'
SITE = os.environ.get('DSB_GATE_SITE', '/srv/dsb-gate')
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', '..', 'ci'))
import migsjekk   # /opt/dsb-gate/migsjekk.py on the server, tools/ci/migsjekk.py in a checkout

MAPPE = 'supabase/migrations'
LOG = []


def log(s):
    LOG.append(s); print(s, flush=True)


def get(url, raw=False):
    req = urllib.request.Request(url, headers={'User-Agent': 'dsb-migrer', 'Accept': 'application/vnd.github+json'})
    with urllib.request.urlopen(req, timeout=60) as r:
        b = r.read()
    return b.decode('utf-8') if raw else json.loads(b)


def folder(ref):
    """{path: blob} of every file under supabase/migrations/ at ref. A list GitHub has cut short is a fault, never fewer files."""
    t = get('https://api.github.com/repos/%s/git/trees/%s:%s?recursive=1' % (REPO, ref, MAPPE))
    if t.get('truncated') is not False or not isinstance(t.get('tree'), list): raise ValueError('GitHub ga ikke hele lista over %s ved %s' % (MAPPE, ref[:12]))
    return {MAPPE + '/' + e['path']: e['sha'] for e in t['tree'] if e['type'] == 'blob'}


def plan(commit):
    """(files [(path, sql)], why) for a release of commit: the migrations it adds or changes against main."""
    if not re.fullmatch(r'[0-9a-f]{40}', commit or ''): return None, 'ikke en hel commit: %r' % commit
    try: on = get('https://api.github.com/repos/%s/compare/%s...%s' % (REPO, WORK, commit))
    except urllib.error.HTTPError as e: return None, 'GitHub kjenner ikke commiten (%d)' % e.code
    if on.get('status') not in ('identical', 'behind'): return None, 'commiten ligger ikke på %s (%s)' % (WORK, on.get('status'))
    was, now = folder(PROD), folder(commit)
    paths = sorted(p for p, sha in now.items() if p.endswith('.sql') and was.get(p) != sha)
    files = [(p, get('https://raw.githubusercontent.com/%s/%s/%s' % (REPO, commit, p), raw=True)) for p in paths]
    return files, ''


def run(commit, db):
    files, why = plan(commit)
    if files is None: return False, [], why
    if not files: return True, [], 'ingen migreringer i slippet'
    return apply(files, db)


def apply(files, db):
    """Check every file, then run them in order: (ok, run, why)."""
    bad = []
    for p, sql in files:
        r = migsjekk.check_text(sql, p)
        log('%-5s %s' % (r['svar'].upper(), p))
        for a, w, _s in r['funn']: log('      %s: %s' % (a, w))
        if r['svar'] != migsjekk.OK: bad.append('%s er «%s»' % (os.path.basename(p), r['svar']))
    if bad: return False, [], 'den statiske sjekken: ' + '; '.join(bad) + '. Jonas kjører den for hånd og starter slippet med «kjørt».'
    if not db: return False, [], 'SUPABASE_DB_URL mangler (på serveren: /etc/dsb-migrer.env; i Actions: hemmeligheten SUPABASE_TEST_DB_URL)'
    done = []
    for p, sql in files:
        name = os.path.basename(p)[:-4]
        with tempfile.NamedTemporaryFile('w', suffix='.sql', delete=False, encoding='utf-8') as t: t.write(sql); tmp = t.name
        try:
            r = subprocess.run(['psql', db, '-X', '-q', '-v', 'ON_ERROR_STOP=1', '--single-transaction', '-f', tmp], capture_output=True, text=True, timeout=600)
        finally: os.unlink(tmp)
        if r.returncode:
            log('FEIL  %s: %s' % (name, (r.stderr or r.stdout).strip()[-800:]))
            return False, done, 'migreringen %s feilet (se loggen); de før den er kjørt' % name
        stamp = time.strftime('%Y%m%d%H%M%S', time.gmtime())
        rec = subprocess.run(['psql', db, '-X', '-q', '-v', 'ON_ERROR_STOP=1', '-c',
                              "insert into supabase_migrations.schema_migrations (version, name) select '%s', '%s' "
                              "where not exists (select 1 from supabase_migrations.schema_migrations where name = '%s')" % (stamp, name, name)],
                             capture_output=True, text=True, timeout=60)
        log('KJØRT %s%s' % (name, '' if rec.returncode == 0 else ' (ikke ført i schema_migrations: %s)' % rec.stderr.strip()[-200:]))
        done.append(name); time.sleep(1.1)   # one second apart: the version is the time
    return True, done, ''


def _slippsteg(yml, chk):
    """The release's own step «Migreringene» (slipp.yml), run in bash with the server stood in for: a go counts only when the server says
    it ran every migration the release has."""
    sys.path.insert(0, os.path.join(HERE, '..', '..', 'release'))
    import kanari
    script = kanari.steg(yml, 'Migreringene')
    with tempfile.TemporaryDirectory() as d:
        stub = os.path.join(d, 'bin'); os.mkdir(stub)
        # (rsync: the answer file is what the server would have written; the log and the question are only named)
        for k, v in {'rsync': 'case "$*" in *migrer.json*) printf "%s" "$SVAR" > "$RUNNER_TEMP/migrer.json";; *migrer-log.txt*) exit 1;; esac', 'ssh-keygen': '', 'sleep': '', 'install': 'mkdir -p "$HOME/.ssh"'}.items():
            f = os.path.join(stub, k); open(f, 'w').write('#!/bin/bash\n' + v + '\n'); os.chmod(f, 0o755)

        def go(kjort, ok=True, migs='1_a.sql 2_b.sql', mig='hetzner', raw=None):
            svar = raw if raw is not None else json.dumps({'id': 'q', 'ok': ok, 'kjort': kjort, 'hvorfor': ''})
            env = dict(os.environ, PATH=stub + ':' + os.environ['PATH'], HOME=d, RUNNER_TEMP=d, GITHUB_STEP_SUMMARY=os.path.join(d, 'sum'), SVAR=svar, ASK_ID='q', SHA='a' * 40,
                       MIG=mig, NMIG=str(len(migs.split())), MIGS=migs, GATE_HOST='h', GATE_KEY='k', GATE_KNOWN_HOSTS='n')
            r = subprocess.run(['bash', '-e', '-o', 'pipefail', '-c', script], env=env, capture_output=True, text=True, timeout=60)
            return r.returncode, r.stdout + r.stderr
        rc, t = go(['1_a', '2_b']); chk(rc == 0 and 'er kjørt i produksjon' in t, 'slipp.yml: the server ran both: the release goes on', (rc, t[-300:]))
        rc, t = go([]); chk(rc == 1 and '1_a.sql' in t and '2_b.sql' in t and 'main flyttes ikke' in t, 'slipp.yml: the server says go but ran none (29.12.2026): stops, and names them', (rc, t[-300:]))
        rc, t = go(['1_a']); chk(rc == 1 and 'kjørte ikke: 2_b.sql' in t, 'slipp.yml: the server ran only one of two: stops, and names the other', (rc, t[-300:]))
        rc, t = go(None, raw='{"id": "q", "ok": true}'); chk(rc == 1, 'slipp.yml: a go that does not say what it ran stops', (rc, t[-300:]))
        rc, t = go(['1_a'], ok=False); chk(rc == 1 and 'stoppet migreringene' in t, 'slipp.yml: a stop from the server is a stop', (rc, t[-300:]))
        rc, t = go([], migs=''); chk(rc == 0 and 'Ingen migreringer' in t, 'slipp.yml: a release with no migrations goes on without asking', (rc, t[-300:]))
        rc, t = go([], mig='kjørt'); chk(rc == 0 and 'kjørt for hånd' in t, 'slipp.yml: «kjørt» goes on as before', (rc, t[-300:]))


def selftest():
    """plan() and run() against made answers from GitHub: no network, no database."""
    global get, apply
    real, bad, n = (get, apply), [], 0
    M = MAPPE + '/'; SHA = 'a' * 40
    main_ = {'1_a.sql': 'a1', '2_b.sql': 'b1', '3_bort.sql': 'x1'}
    head = {'1_a.sql': 'a1', '2_b.sql': 'b2', '4_ny.sql': 'n1', '5_ny.sql': 'n2', 'LES.md': 'm1'}   # 2 changed, 3 gone, 4 and 5 new

    def world(status='identical', cut=None, files=(), main=main_):
        def g(url, raw=False):
            if raw: return '-- ' + url.rsplit('/', 1)[1]
            if '/compare/' in url: return {'status': status, 'files': list(files)}
            m = re.search(r'/git/trees/([^:]+):' + re.escape(MAPPE) + r'\?recursive=1$', url)
            if not m: raise AssertionError('uventet adresse: ' + url)
            t = head if m.group(1) == SHA else main if m.group(1) == PROD else None
            if t is None: raise AssertionError('uventet ref: ' + url)
            return {'truncated': cut == ('head' if m.group(1) == SHA else 'main'), 'tree': [{'path': k, 'type': 'blob', 'sha': v} for k, v in t.items()] + [{'path': 'mappe', 'type': 'tree', 'sha': 't'}]}
        return g

    def chk(ok, what, got=None):
        nonlocal n
        n += 1; print(('OK   ' if ok else 'FEIL ') + what + ('' if ok else '  %r' % (got,)))
        if not ok: bad.append(what)

    def names(commit=SHA):
        try: f, why = plan(commit)
        except Exception as e: return 'feil: %s' % e
        return ('nei: ' + why) if f is None else [p for p, _ in f]
    try:
        # the release of 29.12.2026: 777 files changed, GitHub's comparison gave the first 300 by name, and none of the migrations
        cap = [{'filename': 'src/js/core/%03d.js' % i, 'status': 'modified'} for i in range(300)]
        get = world(files=cap); r = names()
        chk(r == [M + '2_b.sql', M + '4_ny.sql', M + '5_ny.sql'], 'plan: over 300 changed files: every new and changed migration is found, in name order; not the untouched, the removed or another kind of file', r)
        chk(plan(SHA)[0][1:2] == [(M + '4_ny.sql', '-- 4_ny.sql')], 'plan: each file with its SQL at the commit', plan(SHA)[0])
        for side in ('head', 'main'):
            get = world(cut=side); r = names()
            chk(str(r).startswith('feil: ') and 'hele' in str(r), 'plan: a folder GitHub has cut short (%s) stops it, never fewer files' % side, r)
        get = world(main=head); chk(names() == [], 'plan: the same folder on both sides: no migrations', names())
        get = world(status='ahead'); chk(str(names()).startswith('nei: commiten ligger ikke'), 'plan: a commit that is not on the working branch is refused', names())
        chk(str(names('81bd9801')).startswith('nei: ikke en hel commit'), 'plan: a short commit is refused', names('81bd9801'))
        ran = []
        def apply(files, db): ran.extend(p for p, _ in files); return True, [os.path.basename(p)[:-4] for p, _ in files], ''   # noqa: E306
        get = world(files=cap); r = run(SHA, 'db')
        chk(r == (True, ['2_b', '4_ny', '5_ny'], '') and len(ran) == 3, 'run: the answer names every migration that was run', r)
    finally: get, apply = real
    wf = os.path.join(HERE, '..', '..', '..', '.github', 'workflows', 'slipp.yml')
    if os.path.exists(wf): _slippsteg(open(wf, encoding='utf-8').read(), chk)   # (in a checkout; the server has only this file)
    print('%d sjekker, %d feil' % (n, len(bad))); return 1 if bad else 0


def main():
    if sys.argv[1:] == ['--selftest']: return selftest()
    if len(sys.argv) > 1 and sys.argv[1] == '--lokal':
        files = [(f, open(f, encoding='utf-8').read()) for f in sorted(sys.argv[2:])]
        if not files: print('ingen migreringer'); return 0
        ok, done, why = apply(files, os.environ.get('SUPABASE_DB_URL', ''))
        print(('GÅ' if ok else 'STOPP') + (': ' + why if why else '') + (' (kjørt: %s)' % ', '.join(done) if done else ''))
        return 0 if ok else 1
    if len(sys.argv) > 2 and sys.argv[1] == '--dry':
        files, why = plan(sys.argv[2])
        if files is None: print('NEI: ' + why); return 0
        for p, sql in files: print('%-5s %s' % (migsjekk.check_text(sql, p)['svar'].upper(), p))
        if not files: print('ingen migreringer')
        return 0
    if sys.argv[1:] != ['run']: print(__doc__); return 2
    ask = os.path.join(SITE, 'in', 'migrer'); out = os.path.join(SITE, 'out')
    q = {}
    try: q = json.load(open(ask))
    except Exception as e: log('spørsmålet kunne ikke leses: %s' % e)
    try: ok, done, why = run(q.get('commit', ''), os.environ.get('SUPABASE_DB_URL', ''))
    except Exception as e: ok, done, why = False, [], 'feil i migrer.py: %s' % str(e)[:300]
    log(('GÅ' if ok else 'STOPP') + (': ' + why if why else '') + (' (kjørt: %s)' % ', '.join(done) if done else ''))
    res = {'id': q.get('id', ''), 'ok': ok, 'kjort': done, 'hvorfor': why, 'commit': q.get('commit', '')}
    for name, body in (('migrer-log.txt', '\n'.join(LOG) + '\n'), ('migrer.json', json.dumps(res, ensure_ascii=False) + '\n')):   # the answer last
        tmp = os.path.join(out, '.' + name); open(tmp, 'w', encoding='utf-8').write(body); os.chmod(tmp, 0o644); os.replace(tmp, os.path.join(out, name))
    return 0


if __name__ == '__main__':
    try: sys.exit(main())
    except Exception as e: print('FEIL i migrer.py:', e); sys.exit(2)
