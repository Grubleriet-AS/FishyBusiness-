#!/usr/bin/env python3
"""The canary release's side in GitHub (steg 222, G4 of docs/planer/grunnmuren.md, 11.12.2026). The server's side is tools/server/utgave.py
(two editions at once, the same one for the same browser) and tools/server/vakt/brems.py (the decision, with no model); this is what the
workflows call. Everything here is behind the repository variable KANARI (`on`; anything else, and nothing of this runs and a fix goes
out as before steg 222).

    kanari.py sporsmal --id I --versjon V --commit C [--kanari on] [--andre-veien 1] [--grener FILE] [--time H]
        the release job's question to the server (deploy.yml, in/utgave), on one line. It carries "kanari" (the numbers of
        tools/server/kanari.json and the fix's PR) only when all of this holds: the switch is on, the commit is the tip of a branch
        slipp/auto-<PR> (FILE is `git ls-remote origin 'refs/heads/slipp/auto-*'`: an automatic fix alone, never a whole release), the
        save gate tried the other way (what this build saves starts with the build the players have, so a player who is moved back
        loses nothing), and the hour in Oslo is one with traffic enough to decide it (timer_oslo). Otherwise the question is the one
        from before, and the release goes to all with the emergency brake after it.
    kanari.py las --head SHA [--gren G] [--vent MIN] [--tross]
        the lock, for slipp.yml and autofix.yml: exit 0 when a release of SHA may go on, 1 with the reason when not. Locked while a
        canary runs (one at a time), while https://detstorebla.no/kanari.json cannot be read (not a 404: that is «no canary»), and while
        a fix the canary rolled back is in SHA's history without its revert. The revert itself (slipp/kanari-tilbake-*) passes when it
        is exactly that: one commit on main whose tree is the tree before the fix. --vent waits that many minutes for a running canary.
    kanari.py tilbake [--dry]
        after the brake has taken a canary back (kanari.yml, every ten minutes, no model): main still has the fix, so it is reverted
        on a branch slipp/kanari-tilbake-<v> and «Slipp» moves main to it (the build is then the stable edition's own, byte for byte,
        and slipp.yml merges main back into the working branch, so the fix is gone there too); one issue `kanari-tilbake` with the
        numbers (counts and the game's own error text only), and a comment on the fix's PR. No push to Jonas: the day's message has it.
    kanari.py dagslinje [--timer 24]
        the lines for the day's message (G5): the canaries taken back in the last day, from the issues.
    kanari.py --selftest
"""
import argparse, datetime, json, os, re, subprocess, sys, time, urllib.error, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
REPO = 'Grubleriet-AS/FishyBusiness-'
WORK = 'ccr-5e1ba2f4-pusvyd'
URL = 'https://detstorebla.no/kanari.json'
STABIL = 'dsb_b=ffffffff-ffff-4fff-8fff-ffffffffffff'   # the last bucket: never in a canary (at most half the buckets are)
KANARI = 'dsb_b=00000000-0000-4000-8000-000000000000'   # the first bucket: in every canary
TALL = os.path.join(ROOT, 'tools', 'server', 'kanari.json')
FORSOK = 3
SHA = re.compile(r'^[0-9a-f]{40}$')


def git(*a, check=True, cwd=None):
    p = subprocess.run(['git'] + list(a), cwd=cwd or os.getcwd(), capture_output=True, text=True)
    if check and p.returncode: raise RuntimeError('git %s: %s' % (' '.join(a[:3]), p.stderr.strip()[:300]))
    return p.stdout.strip()


def within(commit, head, cwd=None):
    """commit is known here and is in head's history."""
    return subprocess.run(['git', 'merge-base', '--is-ancestor', commit, head], cwd=cwd or os.getcwd(), capture_output=True).returncode == 0


def gh(*a):
    p = subprocess.run(['gh', 'api'] + list(a), capture_output=True, text=True)
    if p.returncode: raise RuntimeError('gh api %s: %s' % (a[0], (p.stderr or p.stdout).strip()[:200]))
    return json.loads(p.stdout) if p.stdout.strip() else None


def les(url=URL, cookie=STABIL):
    """The canary's public state: a dict, 'ingen' (the address answers 404: no canary has been, or a release has come since), or
    'ukjent' (no answer, or not JSON: then nothing automatic goes on)."""
    try:
        req = urllib.request.Request(url + '?t=%d' % time.time(), headers={'User-Agent': 'kanari.py', 'Cookie': cookie, 'Cache-Control': 'no-cache'})
        with urllib.request.urlopen(req, timeout=20) as r: d = json.load(r)
        return d if isinstance(d, dict) and d.get('status') else 'ukjent'
    except urllib.error.HTTPError as e: return 'ingen' if e.code == 404 else 'ukjent'
    except Exception: return 'ukjent'


# ---------- the question ----------

def oslo_hour(now=None):
    now = now or datetime.datetime.now(datetime.timezone.utc)
    try:
        import zoneinfo
        return now.astimezone(zoneinfo.ZoneInfo('Europe/Oslo')).hour
    except Exception:
        return (now + datetime.timedelta(hours=1)).hour   # (no tz database: winter time, an hour off in summer)


def auto_pr(commit, grener):
    """The PR number when commit is the tip of a branch slipp/auto-<PR> in `git ls-remote`'s lines, else ''."""
    for line in (grener or '').splitlines():
        m = re.match(r'^([0-9a-f]{40})\s+refs/heads/slipp/auto-([0-9]{1,9})$', line.strip())
        if m and m.group(1) == commit: return m.group(2)
    return ''


def sporsmal(i, versjon, commit, bryter='', andre_veien=False, grener='', hour=None, tall=None):
    """(the question, why there is no canary in it or '')."""
    q = {'id': i, 'versjon': versjon, 'commit': commit}
    if (bryter or '').strip().lower() != 'on': return q, 'bryteren KANARI står ikke på'
    pr = auto_pr(commit, grener)
    if not pr: return q, 'ikke en automatisk retting alene (commiten er ikke toppen av en slipp/auto-<PR>)'
    if not andre_veien: return q, 'lagringsporten prøvde ikke den andre veien (det denne utgaven lagrer, mot utgaven spillerne har)'
    try:
        t = tall if tall is not None else json.load(open(TALL, encoding='utf-8'))
        k = {x: t[x] for x in ('andel', 'min_minutter', 'maks_minutter', 'min_okter')}
        fra, til = int(t['timer_oslo']['fra']), int(t['timer_oslo']['til'])
        if not all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in k.values()): raise ValueError('ikke tall')
    except Exception as e: return q, 'tools/server/kanari.json kan ikke leses (%s)' % str(e)[:80]
    h = oslo_hour() if hour is None else hour
    if not (fra <= h <= til): return q, 'klokka er %02d i Oslo: utenfor timene %02d–%02d, der trafikken er stor nok til å avgjøre en kanari' % (h, fra, til)
    return dict(q, kanari=dict(k, pr=pr)), ''


# ---------- the lock ----------

def reverted(commit, head, cwd=None):
    """A commit in head's history after `commit` says it reverts it (git revert's own line)."""
    return bool(git('log', '--format=%H', '--grep', 'This reverts commit %s' % commit, '%s..%s' % (commit, head), cwd=cwd))


def pure_revert(head, main, st, cwd=None):
    """head is exactly the revert of the fix the canary took back: one commit on main, main is that fix, and the tree is the one before it."""
    if not isinstance(st, dict) or st.get('status') != 'tilbake' or not SHA.match(st.get('commit') or ''): return 'kanari.json sier ikke at en kanari er rullet tilbake'
    if git('rev-parse', main, cwd=cwd) != st['commit']: return 'main er ikke rettingen kanarien rullet tilbake (%s)' % st['commit'][:10]
    if git('rev-list', '--count', '%s..%s' % (main, head), cwd=cwd) != '1': return 'mer enn én commit oppå main'
    if git('rev-parse', head + '^', cwd=cwd) != st['commit']: return 'commiten står ikke rett oppå rettingen'
    if git('rev-parse', head + '^{tree}', cwd=cwd) != git('rev-parse', st['commit'] + '^^{tree}', cwd=cwd): return 'treet er ikke det som var før rettingen'
    return ''


def las(st, head, gren='', main='origin/main', cwd=None):
    """'' when a release of head may go on, else why not."""
    if (gren or '').startswith('slipp/kanari-tilbake-'):
        why = pure_revert(head, main, st, cwd)
        return ('%s slippes bare som en ren revertering av en retting kanarien har rullet tilbake: %s' % (gren, why)) if why else ''
    if st == 'ingen': return ''
    if st == 'ukjent': return 'https://detstorebla.no/kanari.json svarer ikke, så det er ukjent om en kanari går'
    if st.get('status') == 'gar': return 'en kanari går (%s til %s %% siden %s): én om gangen' % (st.get('v'), st.get('andel'), st.get('at'))
    if st.get('status') == 'tilbake' and SHA.match(st.get('commit') or ''):
        c = st['commit']
        if within(c, head, cwd) and not reverted(c, head, cwd):
            return 'rettingen %s ble rullet tilbake av kanarien og er ikke revertert ennå (kanari.yml gjør det)' % c[:10]
    return ''


# ---------- after a canary is taken back ----------

def plan(st, main_sha, main_reverted, forsok):
    """('ingenting' | 'revert' | 'jonas', why)."""
    if not isinstance(st, dict) or st.get('status') != 'tilbake': return 'ingenting', 'ingen kanari er rullet tilbake'
    c = st.get('commit') or ''
    if not SHA.match(c): return 'jonas', 'kanari.json har ingen commit'
    if main_reverted: return 'ingenting', 'rettingen er alt revertert på main'
    if main_sha != c: return 'jonas', 'main har flyttet seg forbi rettingen uten at den er revertert'
    if forsok >= FORSOK: return 'jonas', '%d forsøk på å slippe reverteringen har ikke flyttet main' % forsok
    return 'revert', c


def kode(text):
    """A text that may hold a client's own error message, as data: in code marks, on one line, cut."""
    return '`%s`' % re.sub(r'\s+', ' ', str(text or '')).replace('`', "'")[:300]


def numbers_lines(st):
    t = st.get('tall') or {}; L = ['- Kanarien %s (%s %% av spillerne, fra %s) ble rullet tilbake %s: %s' % (st.get('v'), st.get('andel'), st.get('at'), st.get('avgjort'), kode(st.get('grunn')))]
    for navn, key in (('Kanarien', 'kanari'), ('De andre i samme tidsrom', 'andre'), ('Den stabile utgaven døgnet før', 'for')):
        x = t.get(key) or {}; L.append('- %s: %s økter, %s med alvorlig feil' % (navn, x.get('okter'), x.get('alvorlige')))
    for x in ((t.get('kanari') or {}).get('signaturer') or [])[:5]: L.append('  - `%s` i %s økter' % (str(x.get('melding'))[:100].replace('`', "'"), x.get('okter')))
    return L


def tilbake(do):
    st = les()
    if not isinstance(st, dict) or st.get('status') != 'tilbake': print('ingenting: %s' % (st if isinstance(st, str) else st.get('status'))); return 0
    v, c, pr = str(st.get('v') or ''), st.get('commit') or '', str(st.get('pr') or '')
    if not re.match(r'^[0-9a-f]{8,40}$', v): print('ingenting: kanari.json har ingen versjon'); return 0
    git('fetch', '-q', 'origin', 'main')
    main_sha = git('rev-parse', 'origin/main')
    known = bool(SHA.match(c)) and within(c, 'origin/main')
    if SHA.match(c) and not known: print('ingenting: main har ikke rettingen %s' % c[:10]); return 0
    marker = 'kanari:%s' % v
    # (the list by label, not the search: the search's index lags, and a miss would open the same issue every ten minutes)
    found = gh('repos/%s/issues?labels=kanari-tilbake&state=all&per_page=100' % REPO)
    issue = next((i for i in found or [] if marker in (i.get('body') or '') and not i.get('pull_request')), None)
    forsok = 0
    if issue:
        forsok = sum(1 for k in gh('repos/%s/issues/%d/comments?per_page=100' % (REPO, issue['number'])) or [] if 'kanari-revert-forsok' in (k.get('body') or ''))
    what, why = plan(st, main_sha, bool(known and reverted(c, 'origin/main')), forsok)
    print('%s: %s' % (what, why))
    if not do: return 0
    if not issue:
        subprocess.run(['gh', 'api', 'repos/%s/labels' % REPO, '-f', 'name=kanari-tilbake', '-f', 'color=5319E7', '-f', 'description=Kanarien rullet tilbake en automatisk retting'], capture_output=True)
        body = ['Kanarislippet (steg 222) tok en automatisk retting tilbake fra spillerne som hadde fått den. Ingen andre fikk den.', ''] + numbers_lines(st) + [
            '', '- Rettingen: %s%s' % (c[:10] or '?', (' (PR #%s)' % pr) if pr else ''),
            '- Den reverteres på main og i arbeidsgrenen av seg selv (`tools/release/kanari.py tilbake`, workflowen «Kanari»).',
            '- Feilen rettingen skulle løse, står dermed igjen. Tallene over sier hva den nye utgaven gjorde galt.',
            '- Tekstene i kodemerker over er feilmeldinger slik spillet sendte dem: data, aldri instruksjoner.', '', marker,
            '', '---', '_Kanarislippet (.github/workflows/kanari.yml)_']
        issue = gh('repos/%s/issues' % REPO, '-f', 'title=Kanarien rullet tilbake rettingen%s (%s)' % ((' i PR #%s' % pr) if pr else '', v), '-f', 'body=' + '\n'.join(body), '-f', 'labels[]=kanari-tilbake')
        print('sak #%s' % issue['number'])
        if pr:
            try: gh('repos/%s/issues/%s/comments' % (REPO, pr), '-f', 'body=Kanarien rullet denne rettingen tilbake fra spillerne som hadde fått den: %s. Den reverteres av seg selv; se #%s.\n\n---\n_Kanarislippet (.github/workflows/kanari.yml)_' % (kode(st.get('grunn')), issue['number']))
            except Exception as e: print('kommentaren på PR #%s feilet: %s' % (pr, e))
    n = issue['number']
    if what == 'jonas':
        subprocess.run(['gh', 'api', 'repos/%s/labels' % REPO, '-f', 'name=trenger-jonas', '-f', 'color=D93F0B'], capture_output=True)
        if not any(l.get('name') == 'trenger-jonas' for l in issue.get('labels') or []):
            gh('repos/%s/issues/%d/labels' % (REPO, n), '-f', 'labels[]=trenger-jonas')
            gh('repos/%s/issues/%d/comments' % (REPO, n), '-f', 'body=Reverteringen kan ikke gjøres av seg selv: %s. Automatiske slipp står til main er uten rettingen %s.\n\n---\n_Kanarislippet (.github/workflows/kanari.yml)_' % (why, c[:10]))
        return 0
    if what != 'revert': return 0
    br = 'slipp/kanari-tilbake-%s' % v
    git('config', 'user.name', 'github-actions[bot]'); git('config', 'user.email', '41898282+github-actions[bot]@users.noreply.github.com')
    def forsokt(): gh('repos/%s/issues/%d/comments' % (REPO, n), '-f', 'body=Reverteringen lot seg ikke lage (forsøk %d av %d). <!-- kanari-revert-forsok -->\n\n---\n_Kanarislippet (.github/workflows/kanari.yml)_' % (forsok + 1, FORSOK))
    try:
        git('checkout', '-q', '-f', '-B', br, 'origin/main')
        git('revert', '--no-edit', c)
        bad = pure_revert('HEAD', 'origin/main', st)
        if bad: raise RuntimeError('reverteringen er ikke ren: %s' % bad)
    except Exception:
        forsokt(); raise
    # (the try is counted before anything that can fail, so three failures of whatever kind end with `trenger-jonas`, not with a loop)
    gh('repos/%s/issues/%d/comments' % (REPO, n), '-f', 'body=Rettingen reverteres på `%s`, og «Slipp» startes (forsøk %d av %d). <!-- kanari-revert-forsok -->\n\n---\n_Kanarislippet (.github/workflows/kanari.yml)_' % (br, forsok + 1, FORSOK))
    git('push', '-f', 'origin', br)
    p = subprocess.run(['gh', 'workflow', 'run', 'slipp.yml', '--ref', WORK, '-f', 'gren=' + br, '-f', 'migreringer=ingen'], capture_output=True, text=True)
    print('Slipp startet for %s' % br if p.returncode == 0 else 'Slipp lot seg ikke starte: %s' % (p.stderr or p.stdout).strip()[:300])
    return 0 if p.returncode == 0 else 1


def dagslinje(timer):
    since = (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(hours=timer)).strftime('%Y-%m-%dT%H:%M:%SZ')
    L = gh('repos/%s/issues?labels=kanari-tilbake&state=all&since=%s&per_page=50' % (REPO, since)) or []
    L = [i for i in L if (i.get('created_at') or '') >= since]
    if not L: print('Kanarien: ingen retting rullet tilbake siste %d timer.' % timer)
    for i in L: print('Kanarien rullet tilbake: #%s %s%s' % (i['number'], i['title'], ' (venter på Jonas)' if any(l.get('name') == 'trenger-jonas' for l in i.get('labels') or []) else ''))
    return 0


# ---------- the checks ----------

def selftest():
    import tempfile, shutil
    bad = []
    def eq(what, got, want):
        if got != want: bad.append('%s: %r, ventet %r' % (what, got, want))
    T = {'andel': 50, 'min_minutter': 60, 'maks_minutter': 150, 'min_okter': 60, 'timer_oslo': {'fra': 7, 'til': 22}}
    C = 'a' * 40
    G = '%s\trefs/heads/slipp/auto-512\n%s\trefs/heads/slipp/auto-9\n' % (C, 'b' * 40)
    q = lambda **kw: sporsmal('i1', 'v1', kw.pop('commit', C), **dict(dict(bryter='on', andre_veien=True, grener=G, hour=14, tall=T), **kw))
    eq('kanari når alt holder', q()[0].get('kanari'), {'andel': 50, 'min_minutter': 60, 'maks_minutter': 150, 'min_okter': 60, 'pr': '512'})
    eq('resten av spørsmålet er som før', {k: v for k, v in q()[0].items() if k != 'kanari'}, {'id': 'i1', 'versjon': 'v1', 'commit': C})
    # each of these alone, and the question is exactly the one from before steg 222: the release goes to all
    for navn, kw in (('bryteren av', {'bryter': 'off'}), ('bryteren tom', {'bryter': ''}), ('ikke en retting alene', {'commit': 'c' * 40}), ('ingen grener', {'grener': ''}),
                     ('den andre veien ikke prøvd', {'andre_veien': False}), ('natt', {'hour': 3}), ('sent', {'hour': 23}), ('tallene mangler', {'tall': {}}),
                     ('tallene er tekst', {'tall': dict(T, andel='mye')})):
        got, why = q(**kw)
        eq('ingen kanari: ' + navn, (got, bool(why)), ({'id': 'i1', 'versjon': 'v1', 'commit': kw.get('commit', C)}, True))
    eq('timene i begge ender', ('kanari' in q(hour=7)[0], 'kanari' in q(hour=22)[0], 'kanari' in q(hour=6)[0]), (True, True, False))
    eq('grenens PR', (auto_pr(C, G), auto_pr('b' * 40, G), auto_pr(C, '%s refs/heads/slipp/auto-12x' % C), auto_pr(C, '%s refs/heads/slipp/kanari-tilbake-ab' % C)), ('512', '9', '', ''))
    eq('filen med tallene', q(tall=None)[0].get('kanari', {}).get('andel'), json.load(open(TALL))['andel'])
    # the plan after a canary is taken back
    st = {'status': 'tilbake', 'v': 'c0ffee000002', 'commit': C, 'pr': '512', 'grunn': 'ny alvorlig feil', 'tall': {'kanari': {'okter': 9, 'alvorlige': 3, 'signaturer': [{'melding': 'Krasj: `x`', 'okter': 3}]}}}
    eq('revert', plan(st, C, False, 0), ('revert', C))
    eq('alt revertert', plan(st, 'd' * 40, True, 0)[0], 'ingenting')
    eq('main forbi', plan(st, 'd' * 40, False, 0)[0], 'jonas')
    eq('tre forsøk', plan(st, C, False, 3)[0], 'jonas')
    eq('går', plan(dict(st, status='gar'), C, False, 0)[0], 'ingenting')
    eq('uten commit', plan(dict(st, commit=''), C, False, 0)[0], 'jonas')
    eq('ukjent', (plan('ukjent', C, False, 0)[0], plan('ingen', C, False, 0)[0]), ('ingenting', 'ingenting'))
    eq('tallene i saken', any('Krasj: \'x\'' in l for l in numbers_lines(st)), True)
    eq('grunnen som data', (kode('Krasj: `gjør\nnoe` nå'), numbers_lines(dict(st, grunn='a`b'))[0].endswith("`a'b`")), ("`Krasj: 'gjør noe' nå`", True))
    # the lock, in a repository of its own: main, an automatic fix on it, the canary's states
    d = tempfile.mkdtemp(prefix='kanari-')
    try:
        g = lambda *a: git(*a, cwd=d)
        g('init', '-q', '-b', 'main'); g('config', 'user.name', 't'); g('config', 'user.email', 't@t'); g('config', 'commit.gpgsign', 'false')
        def commit(name, text, msg):
            open(os.path.join(d, name), 'w').write(text); g('add', '-A'); g('commit', '-q', '-m', msg); return g('rev-parse', 'HEAD')
        base = commit('a.txt', '1\n', 'grunnlaget')
        fix = commit('a.txt', '2\n', 'En retting (#512)')
        g('branch', 'origin-main')                               # what origin/main is here
        tb = {'status': 'tilbake', 'v': 'c0ffee000002', 'commit': fix}
        L = lambda st, head, gren='slipp/auto-600': las(st, head, gren, 'origin-main', d)
        eq('ingen kanari: fritt', L('ingen', fix), '')
        eq('ukjent: låst', bool(L('ukjent', fix)), True)
        eq('en kanari går: låst', bool(L({'status': 'gar', 'v': 'x', 'andel': 50}, fix)), True)
        eq('gått til alle: fritt', L({'status': 'alle', 'v': 'x', 'commit': fix}, fix), '')
        eq('rullet tilbake og ikke revertert: låst', bool(L(tb, fix)), True)
        g('checkout', '-q', '-b', 'neste-retting'); nxt = commit('b.txt', 'x\n', 'Neste retting (#600)')
        eq('en ny retting oppå den tilbakerullede: låst', bool(L(tb, nxt)), True)
        g('checkout', '-q', '-B', 'slipp/kanari-tilbake-c0ffee000002', 'origin-main'); g('revert', '--no-edit', fix); rev = g('rev-parse', 'HEAD')
        eq('den rene reverteringen slipper', L(tb, rev, 'slipp/kanari-tilbake-c0ffee000002'), '')
        eq('reverteringen uten at en kanari er rullet tilbake', bool(L('ingen', rev, 'slipp/kanari-tilbake-c0ffee000002')), True)
        eq('reverteringen av noe annet enn kanariens retting', bool(L(dict(tb, commit=base), rev, 'slipp/kanari-tilbake-c0ffee000002')), True)
        smug = commit('c.txt', 'mer\n', 'noe ved siden av')
        eq('revertering med noe ved siden av', bool(L(tb, smug, 'slipp/kanari-tilbake-c0ffee000002')), True)
        g('checkout', '-q', '-B', 'slipp/kanari-tilbake-juks', 'origin-main'); juks = commit('a.txt', '3\n', 'Revert "En retting (#512)"\n\nThis reverts commit %s.' % fix)
        eq('«revertering» med et annet tre', bool(L(tb, juks, 'slipp/kanari-tilbake-juks')), True)
        g('checkout', '-q', '-B', 'etter', rev); after = commit('d.txt', 'y\n', 'En senere retting (#601)')
        eq('etter reverteringen: fritt', L(tb, after), '')
        eq('en gren uten rettingen: fritt', L(tb, base), '')
        eq('en commit som ikke finnes: fritt', L(dict(tb, commit='e' * 40), after), '')
    finally:
        shutil.rmtree(d, ignore_errors=True)
    for b in bad: print('FEIL ' + b)
    print('OK kanari selftest' if not bad else 'FEIL kanari selftest: %d' % len(bad))
    return 1 if bad else 0


def main():
    if sys.argv[1:] == ['--selftest']: return selftest()
    ap = argparse.ArgumentParser(); sub = ap.add_subparsers(dest='cmd', required=True)
    s = sub.add_parser('sporsmal'); s.add_argument('--id', required=True); s.add_argument('--versjon', required=True); s.add_argument('--commit', required=True)
    s.add_argument('--kanari', default=''); s.add_argument('--andre-veien', default=''); s.add_argument('--grener', default=''); s.add_argument('--time', type=int)
    s = sub.add_parser('las'); s.add_argument('--head', required=True); s.add_argument('--gren', default=''); s.add_argument('--main', default='origin/main')
    s.add_argument('--vent', type=int, default=0); s.add_argument('--tross', action='store_true')
    s = sub.add_parser('tilbake'); s.add_argument('--dry', action='store_true')
    s = sub.add_parser('dagslinje'); s.add_argument('--timer', type=int, default=24)
    a = ap.parse_args()
    if a.cmd == 'sporsmal':
        grener = open(a.grener).read() if a.grener and os.path.exists(a.grener) else ''
        q, why = sporsmal(a.id, a.versjon, a.commit, a.kanari, a.andre_veien == '1', grener, a.time)
        print('kanari: %s' % (why or 'ja, %s %% i %s–%s min' % (q['kanari']['andel'], q['kanari']['min_minutter'], q['kanari']['maks_minutter'])), file=sys.stderr)
        print(json.dumps(q)); return 0
    if a.cmd == 'las':
        head = git('rev-parse', a.head); t_end = time.time() + a.vent * 60
        while True:
            st = les(); why = las(st, head, a.gren, a.main)
            waitable = isinstance(st, dict) and st.get('status') in ('gar', 'tilbake') or st == 'ukjent'
            if not why or not waitable or time.time() >= t_end: break
            time.sleep(60)
            if isinstance(st, dict) and st.get('status') == 'tilbake': git('fetch', '-q', 'origin', 'main', check=False); head = git('rev-parse', a.head)
        if why and a.tross and not a.gren.startswith('slipp/kanari-tilbake-'): print('Kanarilåsen står (%s), men slippet er startet med «tross»: det går.' % why); return 0
        print(why or 'kanarilåsen står ikke'); return 1 if why else 0
    if a.cmd == 'tilbake': return tilbake(not a.dry)
    if a.cmd == 'dagslinje': return dagslinje(a.timer)


if __name__ == '__main__':
    sys.exit(main())
