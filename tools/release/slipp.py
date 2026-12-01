#!/usr/bin/env python3
"""The release to production (L1b, 10.11.2026, docs/planer/lansering-plan.md; Jonas' V1 A and V2 A the same day).

`main` is the production: detstorebla.no changes only when `main` moves. A release is the pull request «Slipp <dato>» from the
working branch to `main`, and this writes it: the commits since the last release, the patch notes that come with it (new ids in
PATCH in src/js/ui/phone/07-patch.js), the migrations that must be run in production BEFORE the release (new or changed files in
supabase/migrations/), the Edge Functions that must be deployed there, and a red line on top when the release touches real money
(the shop, the buy moment, shop_* in the database, the shop-* and stripe-* functions) or src/legal/. Such a release always waits
for Jonas (CLAUDE.md).

    python3 tools/release/slipp.py --dry             the description only, nothing is made (--out FILE writes it to a file too)
    python3 tools/release/slipp.py                   makes or updates the pull request with gh; without gh it writes the description
                                                     to --out (default slipp.md) for the GitHub tool create_pull_request
    python3 tools/release/slipp.py --dry --last 10   the last ten commits of the working branch, as if they were the release
    python3 tools/release/slipp.py --auto            the gate for a release nobody asked for (V2 A): exits 1 unless it is 03-05
                                                     Norwegian time, the test edition has stood six hours and nothing waits for Jonas.
                                                     Real money, accounts, saves and src/legal/ wait for Jonas unless the open release PR
                                                     has the label jonas-har-sett, set after the last change of that kind reached the
                                                     working branch; a new Edge Function waits unless it already answers in production
                                                     (Jonas 01.12.2026: «Ja jeg vil at nattens port skal slippe selv»)
    --base REF / --head REF                          other ends than origin/main and origin/ccr-5e1ba2f4-pusvyd
    --since REF                                      the commit the production stands on, when main does not say it (the first
                                                     release: main is empty, and the production has the last roll-out before L1a)
    --json                                           what it found as JSON on the last line (money, legal, migrations, ...)

It never merges and never pushes: who moves `main` stands in tools/plan/RUTINE.md («Slippet») and docs/systemer/publisering.md.
"""
import argparse, datetime, json, os, re, subprocess, sys, urllib.error, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
REPO = 'Grubleriet-AS/FishyBusiness-'
WORK, PROD = 'ccr-5e1ba2f4-pusvyd', 'main'
PATCH_FILE = 'src/js/ui/phone/07-patch.js'
# real money, the legal pages, and (from 18.11.2026) accounts and saved player data: never released before Jonas has seen the PR
# (CLAUDE.md). The lists are tools/ci/risiko.py's, so they are the same as the gate's (before, this knew two of the five money files)
sys.path.insert(0, os.path.join(ROOT, 'tools', 'ci'))
import risiko, migsjekk   # the migration check (live-drift fase 3): ok ones run from the gate's server in the release
MONEY, LEGAL, SAVES = risiko.MONEY, risiko.LEGAL, risiko.SAVES
SHOP_SQL = risiko.MONEY_TEXT                         # shop_* or Stripe named on a changed line, in supabase/ or in the game's code (not «striper»)
SAVE_TEXT = risiko.SAVES_TEXT                        # kystfiske_v2, save_put* and the save keys named on a changed line
SCAN = list(risiko.SCAN)                             # where changed lines are read for them
# what a push must touch to reach the test edition (the paths of deploy.yml)
DEPLOYS = ['src', 'build.mjs', 'tools/map/kart.json', 'tools/map/kart-release.json', 'tools/map/game.py', 'tools/server', '.github/workflows/deploy.yml']
PATCH_ID = re.compile(r"^\s*\['([A-Za-z0-9_.-]+)', '([^']*)', '((?:[^'\\]|\\.)*)', ")
EMPTY_TREE = '4b825dc642cb6eb9a060e54bf8d69288fbee4904'
MAX_COMMITS, MAX_NOTES = 120, 40                     # a pull request's text holds 65 536 characters; the first release has thousands of commits
TEST_URL, PROD_URL = 'https://test.detstorebla.no/version.json', 'https://detstorebla.no/version.json'
HOURS_ON_TEST = 6                                    # V2 A: the test edition must have stood this long
NIGHT = (3, 5)                                       # V2 A: 03-05 Norwegian time


def git(*a, ok=True):
    r = subprocess.run(['git'] + list(a), cwd=ROOT, capture_output=True, text=True)
    if ok and r.returncode: sys.exit('git %s: %s' % (' '.join(a), r.stderr.strip()))
    return r.stdout


def has(ref):
    return subprocess.run(['git', 'rev-parse', '--verify', '-q', ref + '^{commit}'], cwd=ROOT, capture_output=True).returncode == 0


def patch_ids(ref):
    """The patch notes at ref, newest first: [(id, date, Norwegian title)]. [] when the file is not there (an empty main)."""
    r = subprocess.run(['git', 'show', ref + ':' + PATCH_FILE], cwd=ROOT, capture_output=True, text=True)
    if r.returncode: return []
    return [(m.group(1), m.group(2), m.group(3).replace("\\'", "'")) for m in map(PATCH_ID.match, r.stdout.splitlines()) if m]


def commits(rng, last=0):
    """The commits of the range that are not merges, newest first, each with its files and whether its own diff names shop_* or Stripe."""
    args = ['log', '--no-merges', '--format=\x01%h\x02%s', '--name-only'] + (['-%d' % last] if last else []) + [rng]
    out = []
    for blk in git(*args).split('\x01')[1:]:
        head, _, rest = blk.partition('\n')
        h, s = head.split('\x02', 1)
        out.append({'h': h, 's': s.strip(), 'files': [f for f in rest.splitlines() if f.strip()], 'shop_sql': False})
    # one pass over the same commits' diffs in supabase/ for shop_* (added or removed lines)
    by = {c['h']: c for c in out}
    # (no -N here: with a path it would count the commits that touched the path; the range is bounded by the oldest of ours instead)
    rng2 = (out[-1]['h'] + '~1..' + rng) if last and out and has(out[-1]['h'] + '~1') else rng
    for blk in git('log', '--no-merges', '--format=\x01%h', '-p', '--unified=0', rng2, '--', *SCAN).split('\x01')[1:]:
        h, _, diff = blk.partition('\n')
        if h in by and any(l[:1] in '+-' and not l.startswith(('+++', '---')) and SHOP_SQL.search(l) for l in diff.splitlines()):
            by[h]['shop_sql'] = True
    return out


def save_commits(rng, cs):
    """Marks the commits whose own diff names the saves (SAVE_TEXT) with 'save_txt'."""
    by = {c['h']: c for c in cs}
    for c in cs: c['save_txt'] = False
    for blk in git('log', '--no-merges', '--format=\x01%h', '-p', '--unified=0', rng, '--', *SCAN, ok=False).split('\x01')[1:]:
        h, _, diff = blk.partition('\n')
        if h in by and any(l[:1] in '+-' and not l.startswith(('+++', '---')) and SAVE_TEXT.search(l) for l in diff.splitlines()):
            by[h]['save_txt'] = True


def why(c):
    """'' or why this commit waits for Jonas."""
    w = []
    if any(MONEY.match(f) for f in c['files']) or c['shop_sql']: w.append('ekte penger')
    if any(LEGAL.match(f) for f in c['files']): w.append('src/legal/')
    if any(SAVES.match(f) for f in c['files']) or c.get('save_txt'): w.append('kontoer eller lagringer')
    return ' og '.join(w)


def version(url):
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'slipp.py'}), timeout=15) as r:
            return json.loads(r.read().decode('utf-8'))
    except Exception as e:
        return {'err': str(e)[:120]}


LABEL = 'jonas-har-sett'
PROD_FN = 'https://xcqbqzrsgycpeoyclakm.supabase.co/functions/v1/'   # (src/data/cloud.json supabaseUrl)


def gh_api(path, method='GET', fields=None):
    """gh api over REST (porcelain such as gh pr goes over GraphQL, which the sessions cannot reach); None when it fails."""
    cmd = ['gh', 'api', '-X', method, path] + [x for k, v in (fields or {}).items() for x in ('-f', '%s=%s' % (k, v))]
    try:
        r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, timeout=60)
        return json.loads(r.stdout) if r.returncode == 0 and r.stdout.strip() else None
    except Exception:
        return None


def release_pr():
    """The open pull request from the working branch to main, or None."""
    L = gh_api('repos/%s/pulls?state=open&base=%s&head=%s:%s&per_page=5' % (REPO, PROD, REPO.split('/')[0], WORK))
    return L[0] if isinstance(L, list) and L else None


def red_times(base, head):
    """When each change that waits for Jonas (real money, accounts and saves, src/legal/) reached the working branch: the commits of its
    first-parent line from base to head (a merged pull request is one, at the time it was merged), each with its own diff read."""
    out = []
    for l in git('log', '--first-parent', '--format=%H %ct', base + '..' + head, ok=False).splitlines():
        h, t = l.split()
        par = git('rev-parse', '-q', '--verify', h + '^1', ok=False).strip()
        rng = (par, h) if par else (EMPTY_TREE, h)
        files = [f for f in git('diff', '--name-only', '--no-renames', *rng, ok=False).splitlines() if f]
        txt = git('diff', '--unified=0', '--no-renames', *rng, '--', *SCAN, ok=False).splitlines() if files else []
        lines = [x for x in txt if x[:1] in '+-' and not x.startswith(('+++', '---'))]
        if (any(MONEY.match(f) or LEGAL.match(f) or SAVES.match(f) for f in files) or any(SHOP_SQL.search(x) or SAVE_TEXT.search(x) for x in lines)):
            out.append((h, int(t)))
    return out


def jonas_seen(base, head):
    """(True, why) when the release PR's label jonas-har-sett was set after every change that waits for Jonas reached the working branch."""
    pr = release_pr()
    if not pr: return False, 'ingen åpen slipp-PR å lese merkelappen fra'
    if LABEL not in [x.get('name') for x in pr.get('labels') or []]: return False, 'slipp-PR #%s mangler merkelappen %s' % (pr.get('number'), LABEL)
    ev = gh_api('repos/%s/issues/%s/events?per_page=100' % (REPO, pr['number'])) or []
    at = [e.get('created_at') for e in ev if e.get('event') == 'labeled' and (e.get('label') or {}).get('name') == LABEL]
    if not at: return False, 'fant ikke når %s ble satt på slipp-PR #%s' % (LABEL, pr['number'])
    t = datetime.datetime.fromisoformat(max(at).replace('Z', '+00:00')).timestamp()
    late = [h[:8] for h, ct in red_times(base, head) if ct > t]
    if late: return False, '%s ble satt på slipp-PR #%s før %s kom til arbeidsgrenen' % (LABEL, pr['number'], ', '.join(late[:3]))
    return True, '%s på slipp-PR #%s er satt etter den siste endringen som venter på Jonas' % (LABEL, pr['number'])


def fn_live(name):
    """Does the Edge Function answer in production (deployed), asked with OPTIONS, which every one of ours answers without doing anything."""
    try:
        with urllib.request.urlopen(urllib.request.Request(PROD_FN + name, method='OPTIONS', headers={'User-Agent': 'slipp.py'}), timeout=15) as r:
            return r.status < 400
    except urllib.error.HTTPError as e:
        return e.code not in (404, 410) and e.code < 500
    except Exception:
        return False


def oslo_now():
    try:
        from zoneinfo import ZoneInfo
        return datetime.datetime.now(ZoneInfo('Europe/Oslo'))
    except Exception:                                 # (no tz database: summer time from the last Sunday of March to that of October, 01 UTC)
        u = datetime.datetime.now(datetime.timezone.utc)
        last_sun = lambda m: max(d for d in (datetime.datetime(u.year, m, x, 1, tzinfo=datetime.timezone.utc) for x in range(25, 32)) if d.weekday() == 6)
        return u + datetime.timedelta(hours=2 if last_sun(3) <= u < last_sun(10) else 1)


def main():
    ap = argparse.ArgumentParser(description='Slipp-PR-en fra arbeidsgrenen til main (L1b)')
    ap.add_argument('--dry', action='store_true'); ap.add_argument('--auto', action='store_true'); ap.add_argument('--json', action='store_true')
    ap.add_argument('--selftest', action='store_true', help='the checks of the gate for the label and the Edge Functions (01.12.2026)')
    ap.add_argument('--base', default='origin/' + PROD); ap.add_argument('--head', default='origin/' + WORK)
    ap.add_argument('--last', type=int, default=0); ap.add_argument('--out', default=''); ap.add_argument('--no-fetch', action='store_true')
    ap.add_argument('--offline', action='store_true', help='do not ask the two version.json'); ap.add_argument('--since', default='')
    a = ap.parse_args()
    if a.selftest: return selftest()

    if not a.no_fetch and not a.last:
        for ref, br in ((a.base, PROD), (a.head, WORK)):
            if ref == 'origin/' + br and subprocess.run(['git', 'fetch', '-q', 'origin', br], cwd=ROOT).returncode:
                sys.exit('git fetch origin %s feilet: slippet regnes ikke ut fra gamle grener (--no-fetch for å bruke dem likevel).' % br)
    if not has(a.head): sys.exit('Finner ikke %s (git fetch origin %s)' % (a.head, WORK))
    head = git('rev-parse', a.head).strip()

    if a.last:                                        # the last N commits as if they were the release: no base tree, the commits' own files
        cs = commits(a.head, a.last); base = None; base_desc = 'de siste %d commitene på %s' % (a.last, a.head)
        files = sorted({f for c in cs for f in c['files']})
        status = {f: 'M' for f in files}
        old_ids = set()
        new_ids = []                                  # (a patch note is new when one of the commits added its line)
        added = git('log', '--no-merges', '--format=', '-p', '--unified=0', (cs[-1]['h'] + '~1..' + a.head) if cs and has(cs[-1]['h'] + '~1') else a.head, '--', PATCH_FILE)
        for l in added.splitlines():
            m = PATCH_ID.match(l[1:]) if l.startswith('+') and not l.startswith('+++') else None
            if m: new_ids.append((m.group(1), m.group(2), m.group(3).replace("\\'", "'")))
        mig_new = sorted({f for c in cs for f in c['files'] if f.startswith('supabase/migrations/')}); mig_chg = []
    else:
        if not has(a.base): sys.exit('Finner ikke %s (git fetch origin %s)' % (a.base, PROD))
        if subprocess.run(['git', 'merge-base', '--is-ancestor', a.head, a.base], cwd=ROOT).returncode == 0:
            print('Ingenting å slippe: %s har alt som står på %s.' % (a.base, a.head))
            if a.json: print(json.dumps({'nothing': True, 'stop': ['ingenting å slippe']}, ensure_ascii=False))
            return 1 if a.auto else 0
        mb = git('merge-base', a.base, a.head, ok=False).strip()
        if not mb: sys.exit('%s og %s har ingen felles historie: et slipp må kunne flyttes framover.' % (a.base, a.head))
        base = git('rev-parse', a.base).strip(); main_empty = not git('ls-tree', '-r', '--name-only', base, '--', 'src/').strip()
        if a.since:                                   # what the players have is this commit, not main's tree
            if not has(a.since): sys.exit('Finner ikke %s' % a.since)
            base = git('rev-parse', a.since + '^{commit}').strip()
            if subprocess.run(['git', 'merge-base', '--is-ancestor', base, head], cwd=ROOT).returncode: sys.exit('%s ligger ikke på %s' % (a.since, a.head))
        # the tree of main against the tree of the head: this is what the players get that they do not have
        status = {}
        for l in git('diff', '--name-status', '--no-renames', base, head).splitlines():
            st, f = l.split('\t', 1); status[f] = st[0]
        files = sorted(status)
        cs = commits(base + '..' + head)
        old_ids = {i for i, _, _ in patch_ids(base)}
        new_ids = [p for p in patch_ids(head) if p[0] not in old_ids]
        mig_new = [f for f in files if f.startswith('supabase/migrations/') and status[f] == 'A']
        mig_chg = [f for f in files if f.startswith('supabase/migrations/') and status[f] == 'M']
        base_desc = ('`%s` (%s), commiten produksjonen står på' % (base[:8], git('log', '-1', '--format=%s', base).strip()[:70])) if a.since else '`%s` (%s)' % (PROD, base[:8])

    first = not a.last and main_empty                 # main has no game yet: the first release
    money_files = [f for f in files if MONEY.match(f)]
    legal_files = [f for f in files if LEGAL.match(f)]
    # shop_* in the database: over the whole range (the tree diff), so a merge that brought it is seen too
    shop_sql = []
    if base:
        cur = None
        for l in git('diff', '--unified=0', '--no-renames', base, head, '--', *SCAN, ok=False).splitlines():
            if l.startswith('diff --git '): cur = l.split(' b/', 1)[-1]
            elif cur and l[:1] in '+-' and not l.startswith(('+++', '---')) and SHOP_SQL.search(l) and not MONEY.match(cur) and cur not in shop_sql: shop_sql.append(cur)
    else:
        shop_sql = sorted({f for c in cs if c['shop_sql'] for f in c['files'] if f.startswith(tuple(SCAN)) and not MONEY.match(f)})
    saves_files = [f for f in files if SAVES.match(f)]
    if base:
        cur = None
        for l in git('diff', '--unified=0', '--no-renames', base, head, '--', *SCAN, ok=False).splitlines():
            if l.startswith('diff --git '): cur = l.split(' b/', 1)[-1]
            elif cur and l[:1] in '+-' and not l.startswith(('+++', '---')) and SAVE_TEXT.search(l) and not SAVES.match(cur) and cur not in saves_files: saves_files.append(cur)
    if cs: save_commits((cs[-1]['h'] + '~1..' + head) if has(cs[-1]['h'] + '~1') else (base + '..' + head if base else head), cs)
    marked = [(c, why(c)) for c in cs]
    saves = bool(saves_files or any('lagringer' in w for _, w in marked))
    money = bool(money_files or shop_sql or any('ekte penger' in w for _, w in marked))
    legal = bool(legal_files)
    funcs = sorted({f.split('/')[2] for f in files if f.startswith('supabase/functions/') and f.count('/') >= 3 and f.split('/')[2] != '_shared'})
    shared = any(f.startswith('supabase/functions/_shared/') for f in files)
    server = [f for f in files if f.startswith('tools/server/') and not f.startswith('tools/server/rt/')]

    tv, pv = ({}, {}) if a.offline else (version(TEST_URL), version(PROD_URL))
    now = oslo_now(); hours = None
    if tv.get('at'):
        try: hours = (datetime.datetime.now(datetime.timezone.utc) - datetime.datetime.fromisoformat(tv['at'].replace('Z', '+00:00'))).total_seconds() / 3600
        except Exception: hours = None

    date = now.strftime('%d.%m.%Y')
    title = 'Slipp %s' % date
    L = []
    if money or legal or saves:
        what = ', '.join(x for x in ('ekte penger' if money else '', 'kontoer eller lagret spillerdata' if saves else '', '`src/legal/`' if legal else '') if x)
        L += ['> 🔴 **VENTER PÅ JONAS: slippet rører %s.** Det flettes ikke av en økt eller en rutine før Jonas har sett PR-en (`CLAUDE.md`).' % what]
        hotf = list(dict.fromkeys(money_files + shop_sql + saves_files + legal_files))
        for f in hotf[:20]: L.append('> - `%s`' % f)
        if len(hotf) > 20: L.append('> - … og %d filer til' % (len(hotf) - 20))
        L.append('')
    L += ['Slippet til produksjonen (`tools/release/slipp.py`, L1b): `%s` flyttes fram til `%s` på arbeidsgrenen `%s`, og detstorebla.no får det som står der.' % (PROD, head[:8], WORK), '',
          '- Fra: %s%s' % (base_desc, ('. `%s` er tom: **dette er det første slippet**' % PROD if a.since else ', som er tom: **dette er det første slippet**') if first else ''),
          '- Til: `%s` (%s)' % (head[:8], git('log', '-1', '--format=%s', head).strip()[:100]),
          '- Commits: %d, filer endret: %d' % (len(cs), len(files))]
    if tv or pv:
        L.append('- Testutgaven: versjon `%s`%s. Produksjonen nå: versjon `%s`.' % (tv.get('v', tv.get('err', '?')), ', bygd for %.1f timer siden' % hours if hours is not None else '', pv.get('v', pv.get('err', '?'))))
    L += ['', '## Før slippet (i denne rekkefølgen)', '']
    n = 1
    if mig_new or mig_chg:
        L.append('%d. **Migreringene kjøres i produksjon (`xcqbqzrsgycpeoyclakm`) før `main` flyttes, aldri etter**, i denne rekkefølgen. De som er «ok» i `tools/ci/migsjekk.py`, kjøres fra serveren når «Slipp» startes med «migreringer: hetzner»; en som er «jonas» eller «stopp», kjører Jonas for hånd (så «kjørt»):' % n); n += 1
        if first and not a.since: L.append('   - `main` er tom, så lista er alle migreringene i repoet. Bare de som ikke alt er kjørt i produksjon, kjøres (`--since <commiten produksjonen står på>` gir lista over de nye).')
        show = mig_new if len(mig_new) <= 30 else mig_new[-30:]
        if len(mig_new) > 30: L.append('   - … %d eldre (fra `%s`), og de 30 nyeste:' % (len(mig_new) - 30, os.path.basename(mig_new[0])))
        for f in show: L.append('   - `%s` (%s)' % (os.path.basename(f), migsjekk.check_text(git('show', '%s:%s' % (head, f), ok=False), f)['svar']))
        for f in mig_chg: L.append('   - `%s` (**endret** etter at den ble skrevet: les diffen før den kjøres på nytt)' % os.path.basename(f))
    else:
        L.append('%d. Ingen nye migreringer.' % n); n += 1
    if funcs or shared:
        L.append('%d. **Edge Functions deployes i produksjon:** %s%s.' % (n, ', '.join('`%s`' % f for f in funcs) or 'alle som bruker `_shared/`', ' (og `_shared/` er endret: alle som bruker den)' if shared and funcs else '')); n += 1
    if server:
        L.append('%d. **`setup.sh` kjøres på serveren som root** (utrullingen tar ikke Caddyfilen og tjenestene): %s.' % (n, ', '.join('`%s`' % f for f in server[:6]))); n += 1
    L.append('%d. Porten: «Appen på Hetzner» grønn på `%s`, testutgaven har stått minst %d timer uten en ny feil i feilvarselet, og ingenting i slippet venter på Jonas. Lagringsporten kjører i «Appen på Hetzner» på `main` etter flyttingen (hver spillers lagring startes med bygget før opplastingen; én som ikke starter, stopper slippet, og detstorebla.no står da som før).' % (n, head[:8], HOURS_ON_TEST)); n += 1
    L.append('%d. `main` flyttes fram til `%s` (ikke squash, ikke rebase: commitene skal være de samme som på arbeidsgrenen).' % (n, head[:8])); n += 1
    L.append('%d. Etterpå: «Appen på Hetzner» på `main` grønn, og `https://detstorebla.no/version.json` har ny versjon uten `ch`.' % n)
    L += ['', '## Patchnotatene som kommer med (%d)' % len(new_ids), '']
    for i, d, t in new_ids[:MAX_NOTES]: L.append('- %s: %s (`%s`)' % (d, t, i))
    if len(new_ids) > MAX_NOTES: L.append('- … og %d eldre' % (len(new_ids) - MAX_NOTES))
    if not new_ids: L.append('Ingen.')
    L += ['', '## Commitene siden forrige slipp (%d, uten flettingene)' % len(cs), '']
    hot = [(c, w) for c, w in marked if w]
    if hot:
        L.append('Merket 🔴 rører ekte penger, kontoer, lagringer eller `src/legal/` (%d):' % len(hot)); L.append('')
        for c, w in hot[:40]: L.append('- 🔴 `%s` %s (**%s**)' % (c['h'], c['s'][:140], w))
        if len(hot) > 40: L.append('- … og %d til' % (len(hot) - 40))
        L.append('')
    for c, w in marked[:MAX_COMMITS]: L.append('- %s`%s` %s' % ('🔴 ' if w else '', c['h'], c['s'][:140]))
    if len(cs) > MAX_COMMITS: L.append('- … og %d eldre (`git log --no-merges %s`)' % (len(cs) - MAX_COMMITS, (base[:8] + '..' + head[:8]) if base else a.head))
    L += ['', '## Tilbake', '', 'Et slipp som viser seg å være galt: «Appen på Hetzner» startes for hånd på forrige slipps commit%s (`docs/systemer/publisering.md`, «Slippet»).' % (' (`%s`)' % base[:8] if base and (a.since or not first) else ''), '',
          '🤖 Generated with [Claude Code](https://claude.com/claude-code)']
    body = '\n'.join(L) + '\n'

    # the gate for a release nobody asked for (V2 A)
    stop = []; seen = None
    if (money or legal or saves) and base and not a.offline: seen = jonas_seen(base, head)
    if seen and seen[0]: print('Jonas har sett: ' + seen[1] + '.')
    else:
        tail = (' (%s)' % seen[1]) if seen else ''
        if money: stop.append('rører ekte penger: venter på Jonas' + tail)
        if legal: stop.append('rører src/legal/: venter på Jonas' + tail)
        if saves: stop.append('rører kontoer eller lagret spillerdata: venter på Jonas' + tail)
    # the emergency brake's lock (live-drift fase 4, tools/server/vakt/brems.py): no automatic release while it answers
    nb = {} if a.offline else version(PROD_URL.rsplit('/', 1)[0] + '/nodbrems.json?t=%d' % int(datetime.datetime.now().timestamp()))
    if nb.get('aktiv'): stop.append('nødbremsen står (rullet %s tilbake til %s: %s): bare Jonas slipper nå' % (nb.get('fra'), nb.get('til'), str(nb.get('grunn', ''))[:80]))
    if not (NIGHT[0] <= now.hour < NIGHT[1]): stop.append('klokka er %s norsk tid, slippet går %02d–%02d' % (now.strftime('%H:%M'), NIGHT[0], NIGHT[1]))
    if hours is None: stop.append('testutgavens alder er ukjent (%s)' % (tv.get('err') or 'ikke spurt'))
    elif hours < HOURS_ON_TEST: stop.append('testutgaven har stått %.1f timer, kravet er %d' % (hours, HOURS_ON_TEST))
    # the migrations (live-drift fase 3, 18.11.2026): ok by migsjekk (only expansion, safe twice) run from the gate's server in the
    # release (slipp.yml «migreringer: hetzner»); one that is jonas or stopp waits for Jonas to run it by hand
    mig_check = {}
    for f in mig_new + mig_chg:
        mig_check[f] = migsjekk.check_text(git('show', '%s:%s' % (head, f), ok=False), f)['svar']
    not_ok = [os.path.basename(f) + ' (' + a + ')' for f, a in mig_check.items() if a != migsjekk.OK]
    if not_ok: stop.append('migrering(er) som ikke er «ok» i tools/ci/migsjekk.py, og som Jonas kjører for hånd: ' + ', '.join(not_ok))
    # an Edge Function new in this release that already answers in production was deployed before it (by Jonas, or a session on his
    # word); a changed one or _shared/ cannot be told from the old one there, and waits as before
    new_fn = {f for f in funcs if base and not git('ls-tree', '-d', '--name-only', base, 'supabase/functions/' + f, ok=False).strip()}
    fn_wait = [f for f in funcs if f not in new_fn or a.offline or not fn_live(f)] + (['_shared'] if shared else [])
    if fn_wait: stop.append('Edge Functions må deployes i produksjon først (%s): venter på Jonas' % ', '.join(fn_wait))
    if server: stop.append('setup.sh må kjøres på serveren først (%s): venter på Jonas' % ', '.join(server[:3]))
    # the build on the test edition must be younger than the last commit that rolls out: else the head has not stood there at all
    lastsrc = git('log', '-1', '--format=%ct', head, '--', *DEPLOYS, ok=False).strip()
    if tv.get('at') and lastsrc and hours is not None:
        built = datetime.datetime.fromisoformat(tv['at'].replace('Z', '+00:00')).timestamp()
        if int(lastsrc) > built: stop.append('siste endring som ruller ut, er nyere enn bygget på testadressen (kjøringen går ennå, eller den er rød)')

    print(title); print(); print(body)
    out = a.out or ('' if a.dry or a.last or (a.auto and stop) else 'slipp.md')
    if out:
        with open(out, 'w', encoding='utf-8') as f: f.write(body)
    if money or legal or saves: print('VENTER PÅ JONAS: slippet rører %s.' % ('ekte penger' if money else 'src/legal/' if legal else 'kontoer eller lagret spillerdata'))
    if a.auto or a.dry:
        print('Automatisk slipp (V2 A): ' + ('porten her holder; resten står i tools/plan/RUTINE.md («Slippet»).' if not stop else 'NEI: ' + '; '.join(stop) + '.'))
    code = 1 if a.auto and stop else 0
    def tell():
        if a.json: print(json.dumps({'title': title, 'base': base, 'head': head, 'commits': len(cs), 'first': first, 'money': money, 'legal': legal, 'saves': saves,
                          'marked': [c['h'] for c, w in marked if w], 'migrations': [os.path.basename(f) for f in mig_new + mig_chg], 'mig_check': {os.path.basename(f): a for f, a in mig_check.items()},
                          'migreringer': ('hetzner' if mig_check else 'ingen') if not not_ok else 'jonas', 'functions': funcs,
                          'notes': [i for i, _, _ in new_ids], 'test': tv, 'prod': pv, 'hours_on_test': hours, 'jonas_seen': seen and seen[1], 'stop': stop}, ensure_ascii=False))
    if a.dry or a.last or (a.auto and stop): tell(); return code

    # the pull request: made or updated with gh where it is there; else the description stands in the file for create_pull_request
    # (over REST: gh pr goes over GraphQL, which the sessions and the routine cannot reach since 30.11.2026)
    try:
        pr = release_pr(); body = open(out, encoding='utf-8').read()
        if pr: r = gh_api('repos/%s/pulls/%s' % (REPO, pr['number']), 'PATCH', {'title': title, 'body': body})
        else: r = gh_api('repos/%s/pulls' % REPO, 'POST', {'title': title, 'body': body, 'base': PROD, 'head': WORK})
        if not r or not r.get('number'): raise RuntimeError('gh api svarte ikke')
        print('PR-en: #%s %s' % (r['number'], r.get('html_url', '')))
    except Exception as e:
        print('gh laget ikke PR-en (%s). Beskrivelsen står i %s: lag den med gh api (POST repos/%s/pulls, base %s, head %s, tittel «%s»), eller oppdater den åpne (PATCH).' % (e, out, REPO, PROD, WORK, title))
        tell(); return 3
    tell(); return code



def selftest():
    """The night gate and Jonas' label (01.12.2026), on the repository's own history and with the GitHub answers stood in for. OK or FEIL."""
    g = globals(); bad = 0
    def chk(c, what, got):
        nonlocal bad; bad += 0 if c else 1; print(('OK   ' if c else 'FEIL ') + what, got)
    # the merge of steg 176 brought ui/10f-cloud.js (saves): red; the crew fix after it (core/13-work.js, a patch note) is not
    ct = lambda h: int(git('log', '-1', '--format=%ct', h).strip())
    r176 = red_times('9b17b53^1', '9b17b53'); rcrew = red_times('4afff23^1', '4afff23') if has('4afff23') else None
    chk([h[:7] for h, _ in r176] == ['9b17b53'] and rcrew == [], 'red_times: the merge with the saves is red, the crew fix is not', ([h[:7] for h, _ in r176], rcrew))
    saved = {k: g[k] for k in ('release_pr', 'gh_api', 'red_times')}
    try:
        t176 = ct('9b17b53'); iso = lambda t: datetime.datetime.fromtimestamp(t, datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
        def case(labels, events):
            g['release_pr'] = lambda: {'number': 267, 'labels': [{'name': x} for x in labels]}
            g['gh_api'] = lambda path, *a, **k: events if '/events' in path else None
            g['red_times'] = lambda b, h: [('9b17b53xxxxx', t176)]
            return jonas_seen('base', 'head')
        lab = lambda t: {'event': 'labeled', 'created_at': iso(t), 'label': {'name': LABEL}}
        chk(case([LABEL], [lab(t176 + 60)])[0] is True, 'the label set after the last red change lets the night release', case([LABEL], [lab(t176 + 60)]))
        chk(case([LABEL], [lab(t176 - 60)])[0] is False, 'the label set before a red change came does not', case([LABEL], [lab(t176 - 60)]))
        chk(case([LABEL], [lab(t176 - 60), lab(t176 + 60)])[0] is True, 'the label set again after it does', '')
        chk(case([], [lab(t176 + 60)])[0] is False, 'the label taken off: no', case([], [lab(t176 + 60)]))
        chk(case([LABEL], [])[0] is False, 'no time for the label: no', case([LABEL], []))
        g['release_pr'] = lambda: None
        chk(jonas_seen('b', 'h')[0] is False, 'no open release PR: no', jonas_seen('b', 'h'))
    finally:
        g.update(saved)
    chk(fn_live('push-send') is True and fn_live('finnes-ikke-' + str(os.getpid())) is False, 'fn_live: a deployed function answers, one that is not there does not', '')
    print('%s slipp.py --selftest' % ('OK  ' if not bad else 'FEIL')); return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
