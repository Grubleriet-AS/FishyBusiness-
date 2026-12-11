#!/usr/bin/env python3
"""Whether a run of «Appen på Hetzner» (.github/workflows/deploy.yml) rolls out, and whether it runs the unit tests first
(steg 228, 11.12.2026; docs/planer/actions-gjennomgang.md valg 6 A and part of valg 5 A, Jonas with the question tool 11.12.2026).

Before, every push to the working branch that changed the game rolled out to test.detstorebla.no: 151 roll-outs in 14 days, each
with the unit tests of the core (over four minutes of its six and a half). Now:

- The test edition is rolled out when someone asks (workflow_dispatch: a session, or the gate of the automatic fixes for what it
  has merged), and else once an hour, and then only when something that rolls out has changed since the roll-out before. An hour
  with nothing new builds nothing, so «at» in version.json stands (the night's release needs the test edition to have stood six
  hours, tools/release/slipp.py).
- The unit tests run only when src/js/core/, tests/unit/ or something the unit tests read has changed since the roll-out before of
  the same branch. When that roll-out is not known, they run. On main (the production) they always run: nothing here records the
  production's roll-outs, and nothing is added to what the players are served.

The roll-out before is the commit in <test edition>/utrullet.json, which deploy.yml writes beside the build it uploads (the test
edition only): commit is what was built, topp the branch tip then. The file missing, not a mark, or naming a commit that cannot
be fetched: everything as before (roll out, run the unit tests). Only when the server cannot be reached at all does the hour wait
for the next hour: building the same again would move «at».

    python3 tools/release/utrulling.py plan --event E --gren G [--url URL]
        prints kjor=ja|nei, enhet=ja|nei and hvorfor=... (lines for GITHUB_OUTPUT). Run in a checkout of the commit to roll out.
    python3 tools/release/utrulling.py merke
        prints the content of utrullet.json for the commit checked out
    python3 tools/release/utrulling.py --selftest
"""
import argparse, json, os, re, subprocess, sys, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import slipp   # DEPLOYS: what rolls out, the one list (the release reads the same)

TEST_URL = 'https://test.detstorebla.no/utrullet.json'
MERKE = 'utrullet.json'
SHA = re.compile(r'^[0-9a-f]{40}$')
ALLTID = ['src/js/core/', 'tests/unit/', 'src/index.html']   # the unit tests always read these (tests/unit/run.mjs)
LIT = re.compile(r'''['"`]([A-Za-z0-9_./-]{1,120})['"`]''')


def under(f, paths):
    """Whether file f is one of paths or lies under one (a path ending in / or naming a folder is a folder)."""
    return any(f == p.rstrip('/') or f.startswith(p.rstrip('/') + '/') for p in paths)


def leser(root=None):
    """The files and folders the unit tests read, as far as their text says: ALLTID, and every path written in tests/unit/*.mjs
    that exists in the repository (a string alone, or the strings of one line joined, as join(ROOT, 'src', 'data', f) writes it),
    seen from the root, src/, tests/unit/ and tests/. A folder counts for everything under it. A path a test builds in a way this
    does not see is not in the list; that is why the production always runs the tests, and why the gate, the sessions and the
    night's regression run them whatever this says."""
    root = root or ROOT
    out = set(ALLTID); d = os.path.join(root, 'tests', 'unit')
    try: files = [f for f in sorted(os.listdir(d)) if f.endswith('.mjs')]
    except OSError: return sorted(out)
    bases = ['', 'src', 'tests/unit', 'tests']
    def hit(p):
        if p in ('.', 'src', 'tests', 'tools', 'docs', 'supabase', 'src/js') or p.startswith('..'): return
        full = os.path.join(root, p)
        if os.path.isdir(full): out.add(p + '/')
        elif os.path.isfile(full): out.add(p)
    for f in files:
        try: text = open(os.path.join(d, f), encoding='utf-8', errors='replace').read()
        except OSError: continue
        for line in text.splitlines():
            lits = [x for x in LIT.findall(line) if x not in ('utf8', 'utf-8')]
            segs = [x.strip('/') for x in lits if x.strip('./') and '..' not in x.split('/')] + [x.replace('../', '').strip('/') for x in lits if '../' in x]
            # a string alone when it looks like a path, and from each string the longest run of the line's strings that exists
            cands = [x for x in segs if '/' in x or '.' in x]
            for b in bases:
                for i in range(len(segs)):
                    best = None
                    for j in range(i + 1, len(segs) + 1):
                        q = os.path.normpath(os.path.join(b, *segs[i:j])).replace(os.sep, '/')
                        if os.path.exists(os.path.join(root, q)): best = q
                        else: break
                    if best and (j - i > 1 or best in [os.path.normpath(os.path.join(b, c)).replace(os.sep, '/') for c in cands]): hit(best)
                for c in cands: hit(os.path.normpath(os.path.join(b, c)).replace(os.sep, '/'))
    return sorted(out)


def velg(event, gren, forrige, endret, les, siden_topp=None, uleselig=False):
    """(kjor, enhet, hvorfor): whether this run rolls out, and whether it runs the unit tests. event: the workflow's event;
    gren: the branch (main is the production); forrige: the commit the roll-out before was built from, None when not known;
    endret: the files changed from that commit to this one (None when it could not be worked out); les: leser(); siden_topp: the
    files changed since the branch tip of the roll-out before, when that was another commit than the one built (a commit asked
    for: the hour does not roll the tip out over it until the tip itself has moved); uleselig: the mark could not be fetched at
    all (the server did not answer): the hour then waits for the next hour instead of building the same again, which would move
    «at» in version.json with nothing changed."""
    prod = gren == 'main'
    kjent = bool(forrige) and endret is not None
    ruller = [f for f in (endret if siden_topp is None else siden_topp) or [] if under(f, slipp.DEPLOYS)]
    if event != 'schedule': kjor, why = True, 'bedt om (%s)' % event
    elif prod: kjor, why = False, 'timesplanen ruller aldri ut til produksjonen'
    elif uleselig: kjor, why = False, 'testadressen svarte ikke på hva som står der: venter til neste time'
    elif not kjent: kjor, why = True, 'forrige utrulling er ikke kjent'
    elif ruller: kjor, why = True, '%d filer som ruller ut, er endret siden forrige utrulling (%s)' % (len(ruller), ', '.join(ruller[:3]))
    else: kjor, why = False, 'ingenting som ruller ut, er endret siden forrige utrulling'
    if prod: enhet, why2 = True, 'produksjonen: alltid'
    elif not kjent: enhet, why2 = True, 'forrige utrulling er ikke kjent'
    else:
        hit = [f for f in endret if under(f, les)]
        enhet, why2 = bool(hit), ('endret: ' + ', '.join(hit[:3])) if hit else 'verken kjernen, testene eller det de leser, er endret siden forrige utrulling'
    return kjor, enhet, '%s; enhetstestene: %s' % (why, why2)


def forrige_merke(url, tries=3, pause=10):
    """(the mark, how it went) from the test edition's utrullet.json: ({commit, topp}, 'ok'); (None, 'mangler') when the server
    answers that there is none or what it has is not a mark (a build from before steg 228); (None, 'feil') when the server could
    not be reached in three tries. commit is what was built, topp the branch tip then (another only at a commit asked for)."""
    import time, urllib.error
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'utrulling.py', 'Cache-Control': 'no-cache'}), timeout=15) as r:
                d = json.loads(r.read().decode('utf-8'))
            c = d.get('commit') if isinstance(d, dict) else None
            if not (isinstance(c, str) and SHA.match(c)): return None, 'mangler'
            t = d.get('topp')
            return {'commit': c, 'topp': t if isinstance(t, str) and SHA.match(t) else c}, 'ok'
        except urllib.error.HTTPError as e:
            if e.code in (404, 410): return None, 'mangler'
        except ValueError: return None, 'mangler'
        except Exception: pass
        if i < tries - 1: time.sleep(pause)
    return None, 'feil'


def endret_siden(commit):
    """The files changed from commit to HEAD, None when it cannot be worked out (the commit cannot be fetched, git fails)."""
    def git(*a): return subprocess.run(['git'] + list(a), cwd=ROOT, capture_output=True, text=True)
    if git('cat-file', '-e', commit + '^{commit}').returncode:
        if git('fetch', '-q', '--depth=1', 'origin', commit).returncode: return None
    p = git('-c', 'core.quotePath=false', 'diff', '--name-only', '--no-renames', commit, 'HEAD')
    return None if p.returncode else [f for f in p.stdout.split('\n') if f]


def selftest():
    bad = []
    def eq(what, got, want):
        if got != want: bad.append('%s: %r, ventet %r' % (what, got, want))
    les = ALLTID + ['src/data/', 'src/js/vessel3d.js']
    v = lambda *a: velg(*a, les)[:2]
    c = 'a' * 40
    # the hour: only when something that rolls out has changed, and never to the production
    eq('timen, ingenting endret: ingen utrulling', v('schedule', 'ccr', c, []), (False, False))
    eq('timen, bare dokumenter endret: ingen utrulling', v('schedule', 'ccr', c, ['docs/x.md', 'tests/trip2.py']), (False, False))
    eq('timen, UI endret: utrulling uten enhetstestene', v('schedule', 'ccr', c, ['src/js/ui/05-phone.js']), (True, False))
    eq('timen, kjernen endret: utrulling med enhetstestene', v('schedule', 'ccr', c, ['src/js/core/05-vessels.js']), (True, True))
    eq('timen, forrige utrulling ukjent: som før', v('schedule', 'ccr', None, None), (True, True))
    eq('timen, endringene kan ikke regnes ut: som før', v('schedule', 'ccr', c, None), (True, True))
    eq('timen, testadressen svarer ikke: venter, bygger ikke det samme på nytt', velg('schedule', 'ccr', None, None, les, uleselig=True)[:2], (False, True))
    eq('bedt om, testadressen svarer ikke: ruller ut med enhetstestene', velg('workflow_dispatch', 'ccr', None, None, les, uleselig=True)[:2], (True, True))
    # a commit asked for stands until the tip itself moves; the unit tests are judged against what was really built
    eq('timen etter en commit det er bedt om, toppen urørt: står', velg('schedule', 'ccr', c, ['src/js/core/x.js'], les, siden_topp=[])[:2], (False, True))
    eq('timen etter en commit det er bedt om, toppen flyttet: ruller ut', velg('schedule', 'ccr', c, ['src/js/core/x.js', 'src/styles.css'], les, siden_topp=['src/styles.css'])[:2], (True, True))
    eq('timen på main: aldri', v('schedule', 'main', c, ['src/js/core/x.js'])[0], False)
    # asked for (a session, the gate, a push to main): always rolls out
    eq('bedt om, ingenting endret: ruller ut', v('workflow_dispatch', 'ccr', c, []), (True, False))
    eq('bedt om, en enhetstest endret: med enhetstestene', v('workflow_dispatch', 'ccr', c, ['tests/unit/x.test.mjs']), (True, True))
    eq('bedt om, noe testene leser endret: med enhetstestene', v('workflow_dispatch', 'ccr', c, ['src/data/felt.json']), (True, True))
    eq('bedt om, malen endret: med enhetstestene', v('workflow_dispatch', 'ccr', c, ['src/index.html']), (True, True))
    eq('bedt om, en fil som ligner: uten', v('workflow_dispatch', 'ccr', c, ['src/js/core2/x.js', 'src/datax.json']), (True, False))
    eq('produksjonen: alltid ut og alltid enhetstestene', v('push', 'main', c, []), (True, True))
    eq('produksjonen for hånd: alltid enhetstestene', v('workflow_dispatch', 'main', None, None), (True, True))
    eq('under: fil og mappe', (under('src/a.js', ['src']), under('srcx/a.js', ['src']), under('build.mjs', ['build.mjs']), under('build.mjsx', ['build.mjs'])), (True, False, True, False))
    # what the unit tests read, from their own text
    L = leser()
    for p in ('src/js/core/', 'tests/unit/', 'src/index.html', 'src/data/', 'src/js/vessel3d.js', 'tools/autonav/benkobs.js', 'src/js/ui/10i-shop.js'):
        eq('enhetstestene leser ' + p, under(p.rstrip('/') + ('/x' if p.endswith('/') else ''), L), True)
    eq('hele src/ er ikke med', 'src/' in L or 'src' in L, False)
    eq('stilarket leses ikke', under('src/styles.css', L), False)
    # the workflow: the paths of the push are the release's list, and the hour is there
    wf = open(os.path.join(ROOT, '.github', 'workflows', 'deploy.yml'), encoding='utf-8').read()
    m = re.search(r"\n    paths: \[(.*?)\]\n", wf)
    paths = sorted(x.strip().strip("'").replace('/**', '') for x in m.group(1).split(',')) if m else []
    eq('workflowens stier er slippets liste', paths, sorted(slipp.DEPLOYS))
    eq('bare main ruller ut ved push', re.findall(r"\n  push:\n    branches: \[(.*?)\]", wf), ['main'])
    eq('timesplanen står i workflowen', bool(re.search(r"\n  schedule:\n    - cron: '\d+ \* \* \* \*'", wf)), True)
    for b in bad: print('FEIL ' + b)
    print('OK selvtest utrulling.py (%d stier enhetstestene leser)' % len(L) if not bad else '%d FEIL' % len(bad))
    return 1 if bad else 0


def main():
    if '--selftest' in sys.argv: sys.exit(selftest())
    ap = argparse.ArgumentParser(); sub = ap.add_subparsers(dest='cmd', required=True)
    p = sub.add_parser('plan'); p.add_argument('--event', required=True); p.add_argument('--gren', required=True); p.add_argument('--url', default=TEST_URL)
    sub.add_parser('merke')
    a = ap.parse_args()
    if a.cmd == 'merke':
        h = subprocess.run(['git', 'rev-parse', 'HEAD'], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()
        print(json.dumps({'commit': h, 'topp': os.environ.get('GITHUB_SHA') or h})); return
    mk, how = (None, 'mangler') if a.gren == 'main' else forrige_merke(a.url)
    forrige = mk['commit'] if mk else None
    endret = endret_siden(forrige) if forrige else None
    topp = endret_siden(mk['topp']) if mk and mk['topp'] != forrige else None
    kjor, enhet, why = velg(a.event, a.gren, forrige, endret, leser(), siden_topp=topp, uleselig=(how == 'feil'))
    print('kjor=%s' % ('ja' if kjor else 'nei')); print('enhet=%s' % ('ja' if enhet else 'nei')); print('hvorfor=%s' % why.replace('\n', ' ')[:400])


if __name__ == '__main__':
    main()
