#!/usr/bin/env python3
"""The release to production (L1b, 10.11.2026, docs/planer/lansering-plan.md; Jonas' V1 A and V2 A the same day).

`main` is the production: detstorebla.no changes only when `main` moves. A release is the pull request «Slipp <dato>» from the
working branch to `main`, and this writes it: the commits since the last release, the patch notes that come with it (new ids in
PATCH in src/js/ui/phone/07-patch.js), the migrations that must be run in production BEFORE the release (new or changed files in
supabase/migrations/), the Edge Functions that must be deployed there, the server setups that must be run, and a red line on top when the release touches real money
(the shop, the buy moment, shop_* in the database, the shop-* and stripe-* functions) or src/legal/. Such a release always waits
for Jonas (CLAUDE.md).

    python3 tools/release/slipp.py --dry             the description only, nothing is made (--out FILE writes it to a file too)
    python3 tools/release/slipp.py                   makes or updates the pull request with gh; without gh it writes the description
                                                     to --out (default slipp.md) for the GitHub tool create_pull_request
    python3 tools/release/slipp.py --dry --last 10   the last ten commits of the working branch, as if they were the release
    python3 tools/release/slipp.py --auto            the gate for a release nobody asked for (V2 A): exits 1 unless it is 03-05
                                                     Norwegian time, the newest roll-out to the test edition is green and built what is
                                                     released (no wait there, Jonas 11.12.2026; before: six hours) and nothing waits for Jonas.
                                                     Real money, accounts, saves and src/legal/ wait for Jonas unless the open release PR
                                                     has the label jonas-har-sett, set after the last change of that kind reached the
                                                     working branch; a new Edge Function waits unless it already answers in production
                                                     (Jonas 01.12.2026: «Ja jeg vil at nattens port skal slippe selv»), and a changed
                                                     one unless tools/release/funksjoner-ute.json holds it with the fingerprint it has
                                                     at the head (07.12.2026, tools/release/funksjoner.py). A changed server
                                                     setup (what tools/server/setup.sh or gate/setup.sh installs) waits unless the
                                                     server shows its fingerprint, or tools/release/oppsett-ute.json holds it when
                                                     the server does not answer, or the change says the setup may be run after
                                                     (steg 230, 11.12.2026, tools/release/oppsett.py). When it says no for
                                                     something Jonas must do, it still makes or updates the pull request, so he has one
                                                     to set the label on
    python3 tools/release/slipp.py --staar           whether what waits for the players has stood more than a day, and what holds it
                                                     (07.12.2026): two or three lines that begin SLIPPET STÅR, or SLIPPET STÅR IKKE.
                                                     Changes nothing. --bare-morgen: only in the hour 08 Norwegian time (Driften 7c)
    --base REF / --head REF                          other ends than origin/main and origin/ccr-5e1ba2f4-pusvyd
    --since REF                                      the commit the production stands on, when main does not say it (the first
                                                     release: main is empty, and the production has the last roll-out before L1a)
    --json                                           what it found as JSON on the last line (money, legal, migrations, ...)

It never merges and never pushes: who moves `main` stands in tools/plan/RUTINE.md («Slippet») and docs/systemer/publisering.md.
"""
import argparse, datetime, json, os, re, shutil, subprocess, sys, tempfile, urllib.error, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
REPO = 'Grubleriet-AS/FishyBusiness-'
WORK, PROD = 'ccr-5e1ba2f4-pusvyd', 'main'
PATCH_FILE = 'src/js/ui/phone/07-patch.js'
# real money, the legal pages, and (from 18.11.2026) accounts and saved player data: never released before Jonas has seen the PR
# (CLAUDE.md). The lists are tools/ci/risiko.py's, so they are the same as the gate's (before, this knew two of the five money files)
sys.path.insert(0, os.path.join(ROOT, 'tools', 'ci'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import patchfil            # a patch note in a file of its own (tools/ci/patchfil.py, steg 238)
import funksjoner          # the Edge Functions a release changes, and which are out (07.12.2026)
import oppsett             # the server setup a release changes, and whether it has been run on the server (steg 230, 11.12.2026)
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
HOURS_ON_TEST = 0                                    # how long the test edition must have stood: 0 = no wait (Jonas 11.12.2026; before, V2 A: 6)
NIGHT = (3, 5)                                       # V2 A: 03-05 Norwegian time


def git(*a, ok=True):
    r = subprocess.run(['git'] + list(a), cwd=ROOT, capture_output=True, text=True)
    if ok and r.returncode: sys.exit('git %s: %s' % (' '.join(a), r.stderr.strip()))
    return r.stdout


def has(ref):
    return subprocess.run(['git', 'rev-parse', '--verify', '-q', ref + '^{commit}'], cwd=ROOT, capture_output=True).returncode == 0


DEEPEN, DEEPEN_MAX = 200, 20                         # commits fetched at a time where the clone's history is cut, and how many times


def cuts(base, head):
    """The commits between the two where this clone's history is cut; [] in a whole clone. A cloud session's clone is shallow, and git
    shows a cut commit as if it added every file there is, and nothing of what lies behind it: 31.12.2026 the release's pull request said
    «ekte penger» of three harmless commits, and 36 of its 183 were missing."""
    if git('rev-parse', '--is-shallow-repository').strip() != 'true': return []
    return git('rev-list', '--max-parents=0', base + '...' + head).split()


def whole(base, head, fetch=True):
    """Fetches the history between the two until none of it is cut. '' when it is whole, else why not: then nothing is worked out."""
    for i in range(DEEPEN_MAX + 1):
        c = cuts(base, head)
        if not c: return ''
        if not fetch or i == DEEPEN_MAX or subprocess.run(['git', 'fetch', '-q', '--deepen=%d' % DEEPEN, 'origin', PROD, WORK], cwd=ROOT).returncode: break
    return ('Klonen har avkortet historikk inne i slippet (%s): endringer ville manglet, og ufarlige sett ut som ekte penger. Slippet regnes ikke ut. %s'
            % (', '.join(h[:8] for h in c[:3]), 'Resten lot seg ikke hente fra origin.' if fetch else 'Kjør uten --no-fetch, så hentes resten.'))


def patch_ids(ref):
    """The patch notes at ref, newest first: [(id, date, Norwegian title)]. [] when the file is not there (an empty main)."""
    r = subprocess.run(['git', 'show', ref + ':' + PATCH_FILE], cwd=ROOT, capture_output=True, text=True)
    liste = [] if r.returncode else [(m.group(1), m.group(2), m.group(3).replace("\\'", "'")) for m in map(PATCH_ID.match, r.stdout.splitlines()) if m]
    return note_files(ref) + liste


def note_files(ref, show=None, names=None):
    """The patch notes that lie in files of their own at ref (steg 238: src/js/ui/phone/patch/<id>.json, which the build lays in above
    the list), newest first as the build orders them: [(id, date, Norwegian title)]. A file that is not a note is left out (the gate
    and the build stop it). show(path) and names() are for the selftest."""
    if names is None:
        t = subprocess.run(['git', 'ls-tree', '-z', '--name-only', ref, patchfil.DIR], cwd=ROOT, capture_output=True, text=True)   # (-z: a name with other letters is not quoted)
        names = [f for f in t.stdout.split('\0') if patchfil.er_notat(f)] if not t.returncode else []
    show = show or (lambda f: subprocess.run(['git', 'show', ref + ':' + f], cwd=ROOT, capture_output=True, text=True).stdout)
    es = [e for e in (patchfil.les(os.path.basename(f), show(f))[0] for f in names) if e]
    return [(e[0], e[1][:10], e[2]) for e in patchfil.sorter(es)]   # (the date without the time the note may carry for the order)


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


def label_times(n):
    """When jonas-har-sett was set on pull request n (every page of its events, at most ten), or None when they could not all be read: a
    page that fails, or ten full pages with more to come, could hide the label set anew (Codex on PR #762)."""
    at = []
    for page in range(1, 11):
        ev = gh_api('repos/%s/issues/%s/events?per_page=100&page=%d' % (REPO, n, page))
        if not isinstance(ev, list): return None
        at += [e.get('created_at') for e in ev if e.get('event') == 'labeled' and (e.get('label') or {}).get('name') == LABEL]
        if len(ev) < 100: return at
    return None


def jonas_seen(base, head):
    """(True, why) when the release PR's label jonas-har-sett was set after every change that waits for Jonas reached the working branch."""
    pr = release_pr()
    if not pr: return False, 'ingen åpen slipp-PR å lese merkelappen fra'
    if LABEL not in [x.get('name') for x in pr.get('labels') or []]: return False, 'slipp-PR #%s mangler merkelappen %s' % (pr.get('number'), LABEL)
    at = label_times(pr['number']) or []
    if not at: return False, 'fant ikke når %s ble satt på slipp-PR #%s' % (LABEL, pr['number'])
    t = datetime.datetime.fromisoformat(max(at).replace('Z', '+00:00')).timestamp()
    late = [h[:8] for h, ct in red_times(base, head) if ct > t]
    if late: return False, '%s ble satt på slipp-PR #%s før %s kom til arbeidsgrenen' % (LABEL, pr['number'], ', '.join(late[:3]))
    return True, '%s på slipp-PR #%s er satt etter den siste endringen som venter på Jonas' % (LABEL, pr['number'])


def jonas_late(n, base, head):
    """For the workflow «Slipp» (16.12.2026, Jonas: «Ja, lag PR-en»): the changes that wait for Jonas and reached the working branch after
    jonas-har-sett was last set on pull request n, as (list, why). The list is None when the time cannot be read: the workflow's token did
    not see the label's events 11.11.2026, and then the label alone decides, as before; only a proven later change stops the release."""
    at = label_times(n)
    if not at: return None, 'fant ikke når %s ble satt på PR #%s: merkelappen alene avgjør' % (LABEL, n)
    t = datetime.datetime.fromisoformat(max(at).replace('Z', '+00:00')).timestamp()
    late = [h[:8] for h, ct in red_times(base, head) if ct > t]
    if late: return late, '%s ble satt på PR #%s før %s kom til arbeidsgrenen: Jonas må sette den på nytt' % (LABEL, n, ', '.join(late[:3]))
    return [], '%s på PR #%s er satt etter den siste endringen som venter på Jonas' % (LABEL, n)


def fn_live(name):
    """Does the Edge Function answer in production (deployed), asked with OPTIONS, which every one of ours answers without doing anything."""
    try:
        with urllib.request.urlopen(urllib.request.Request(PROD_FN + name, method='OPTIONS', headers={'User-Agent': 'slipp.py'}), timeout=15) as r:
            return r.status < 400
    except urllib.error.HTTPError as e:
        return e.code not in (404, 410) and e.code < 500
    except Exception:
        return False


def fn_files(files):
    """The functions named by a list of changed files, and whether _shared/ is among them (for --last N, which has no base tree)."""
    funcs = sorted({f.split('/')[2] for f in files if f.startswith('supabase/functions/') and f.count('/') >= 3 and f.split('/')[2] != '_shared'})
    return funcs, any(f.startswith('supabase/functions/_shared/') for f in files)


def fn_wait(base, head, files, offline):
    """The Edge Functions that must be deployed in production before the release (07.12.2026, tools/release/funksjoner.py): the ones the
    release changes (their own files, or a _shared file they import) that tools/release/funksjoner-ute.json, read from the head, does
    not hold with the head's fingerprint. One new in the release that already answers in production does not wait (01.12.2026). Until
    07.12.2026 every changed function and any change in _shared/ waited, with nothing that could say it was out: a release with one
    never went in the night. `files` is used only without a base."""
    if not base:                                      # (--last N: no base tree; by the files, as before)
        funcs, shared = fn_files(files)
        return funcs + (['_shared'] if shared else [])
    # (a function the release removes, and a file under supabase/functions/ that no function reaches by an import that can be followed,
    # wait whatever the file says: what the fingerprint cannot know stops the release, as every change there did before)
    r = funksjoner.release(base, head)
    return funksjoner.waits(r['changed'], funksjoner.record(head), None if offline else fn_live, r['deleted'], r['loose'])


def srv_wait(base, head, files, offline):
    """The server setups the release changes, each with whether the release waits for it (steg 230, 11.12.2026; the entries of
    oppsett.judge). A setup is the files one setup script installs on one server; the release waits for a changed one unless the server
    shows the fingerprint it has at the head (https://detstorebla.no/oppsett.json, written by setup.sh itself), or, when the server does
    not answer, tools/release/oppsett-ute.json read from the head holds it, or the change says itself that the setup may be run after
    the release (oppsett-etter.json). The relays the roll-out uploads and the files that are only read from the checkout need none.
    Until 11.12.2026 every file under tools/server/ but rt/ waited, with nothing that could say the setup was run: a release with one
    never went in the night. Without a base (--last N) a setup's file waits, as before."""
    if not base:
        server = [f for f in files if f.startswith(oppsett.SRV) and oppsett.kind(f) != '']
        return [{'navn': 'server', 'filer': server, 'avtrykk': None, 'venter': True, 'naar': 'før', 'hvorfor': 'uten main å regne fra',
                 'gjor': 'kjør setup-skriptet for filene på serveren som root'}] if server else []
    rel = oppsett.release(base, head); show = None if offline else oppsett.shown
    # (and, only said in the pull request: a setup this release does not change, that the server shows another fingerprint for)
    return oppsett.judge(rel, oppsett.record(head), show, oppsett.after(head)) + oppsett.behind(head, rel, show)


def srv_stop(items):
    """The gate's words for each setup that waits (srv_wait): which, which files, why, and exactly what Jonas does."""
    return ['serveroppsettet er endret og ikke kjørt (%s: %s%s; %s): %s: venter på Jonas' % (e['navn'], ', '.join(e['filer'][:4]), ' og %d til' % (len(e['filer']) - 4) if len(e['filer']) > 4 else '', e['hvorfor'], e['gjor'])
            for e in items if e['venter']]


def srv_lines(items):
    """The release PR's lines for the setups the release changes: before the release (the standard), after it (the change says so
    itself), or already run."""
    L = []
    for e in items:
        fl = ', '.join('`%s`' % f for f in e['filer'][:6]) + (' og %d til' % (len(e['filer']) - 6) if len(e['filer']) > 6 else '')
        if e['venter']: L.append('**Serveroppsettet «%s» må kjøres før `main` flyttes** (%s; %s): %s.' % (e['navn'], fl, e['hvorfor'], e['gjor']))
        elif e['naar'] == 'etter': L.append('**Serveroppsettet «%s» kan kjøres etter slippet** (%s), fordi endringen sier det selv: %s. Det er ikke kjørt ennå: %s.' % (e['navn'], fl, e['hvorfor'], e['gjor']))
        elif e['naar'] == 'gjenstår': L.append('Serveroppsettet «%s» er ikke endret i dette slippet, men **gjenstår fra før**: %s. Slippet venter ikke på det: %s.' % (e['navn'], e['hvorfor'], e['gjor']))
        else: L.append('Serveroppsettet «%s» er kjørt (%s): %s, avtrykk `%s`.' % (e['navn'], fl, e['hvorfor'], e['avtrykk']))
    return L


def pr_now(auto, dry, last, stop, kinds):
    """Whether the pull request is made or updated in this run. A night run that says no made none until 07.12.2026, so a release that
    waited for Jonas' label had no pull request for him to set it on until a session made one (02.12 to 05.12.2026). Now it is made
    also when the gate says no, when something it waits for is Jonas'; not for the clock or a young test edition alone."""
    if dry or last: return False
    return not auto or not stop or 'jonas' in kinds


def exit_code(auto, stop, pr_failed):
    """1 when a night run says no, also when the pull request it tried to make for Jonas could not be made; 3 when the gate holds or
    nobody asked it, and the pull request could not be made; else 0."""
    return 1 if auto and stop else 3 if pr_failed else 0


def stands(now, n, arrived, jonas, fresh, hold=()):
    """The lines for Jonas when a release has stood more than a day (07.12.2026: 285 commits stood six days, and nothing told him why
    in words he saw). `now` and `arrived` are unix times: `arrived` is when the oldest change that waits reached the working branch.
    `jonas` is what the gate waits for from him; `fresh` is whether the test edition was too young in the night's window. [] when there
    is nothing to say: nothing waits, it has stood under a day, or it goes by itself tonight. `hold` is what else stops the script's
    gate now, apart from the clock and the test edition's age (the roll-out to the test edition red, its version not answering)."""
    if not n or not arrived: return []
    days = (now - arrived) / 86400
    if days < 1: return []
    head = 'SLIPPET STÅR: %d %s venter på spillerne, den eldste i %s døgn.' % (n, 'endring' if n == 1 else 'endringer', ('%.1f' % days).replace('.', ','))
    if jonas: return [head, 'Venter på deg: ' + '; '.join(dict.fromkeys(jonas)) + '.', 'Eller si «slipp nå» i en økt.']
    if days < 2: return []
    if hold: return [head, 'Ingenting venter på deg, men porten holder ikke: ' + '; '.join(dict.fromkeys(hold)) + '.', 'Si fra i en økt, så ser den på det.']
    if fresh: return [head, 'Ingenting venter på deg: arbeidsgrenen fikk nye endringer sent på kvelden, så testutgaven var for fersk mellom 03 og 05 (kravet er %d timer).' % HOURS_ON_TEST,
                      'Si «slipp nå» i en økt, eller la arbeidsgrenen stå fra kl. 22.']
    return [head, 'Skriptets port holder nå: se Driftens melding fra i natt for hva som stoppet det (feillista, køen), eller si «slipp nå» i en økt.']


def too_young(hours, need=None):
    """'' when the test edition is old enough for a release nobody asked for, else the line that says why not. `need` hours
    (HOURS_ON_TEST when not given); 0 means no age is asked, only that the build is there (the roll-out's own check)."""
    need = HOURS_ON_TEST if need is None else need
    return 'testutgaven har stått %.1f timer, kravet er %d' % (hours, need) if need and hours < need else ''


def bygg_feil(runs, same):
    """'' when the newest roll-out to the test edition is done, green and built what the head rolls out, else the line that says why
    not (11.12.2026, with the wait on the test edition gone: the build's time alone let a head through while its own roll-out still
    ran, when two pushes came close together). `runs`: the runs of «Appen på Hetzner» on the working branch, newest first, as GitHub
    lists them (None when it did not answer); `same(sha)`: whether nothing that rolls out differs between that commit and the head."""
    runs = [r for r in runs if isinstance(r, dict) and r.get('conclusion') != 'skipped'] if isinstance(runs, list) else []
    if not runs: return 'finner ingen utrulling til testadressen å lese (GitHub svarte ikke)'
    r = runs[0]
    if r.get('status') != 'completed': return 'utrullingen til testadressen går ennå (kjøring %s)' % r.get('id')
    if r.get('conclusion') != 'success': return 'siste utrulling til testadressen er rød (kjøring %s: %s)' % (r.get('id'), r.get('conclusion'))
    if not r.get('head_sha') or not same(r['head_sha']):
        return 'det som slippes, er ikke det testadressen har bygget, eller commiten finnes ikke i klonen (siste grønne utrulling bygde %s)' % (str(r.get('head_sha') or 'ingen commit')[:8])
    return ''


def alt_i_natt(prs, now):
    """The line that says the night has had its release, or '' (one release a day: nothing else counts them once no wait on the test
    edition keeps a second one back). `prs`: the closed pull requests into main, as GitHub lists them; `now`: an aware datetime in
    Norwegian time. Only a release from the working branch merged since this night's window opened counts: one Jonas started in
    the day, and a fix released alone (from slipp/auto-*), do not. What it cannot see: a release that left its pull request open (main
    moved to an older commit than the PR's head, as 10.12.2026 with #518); a second release the same night is then possible, through
    the whole gate. No answer from GitHub stops."""
    if not isinstance(prs, list): return 'vet ikke om det alt er sluppet i natt (GitHub svarte ikke)'
    start = now.replace(hour=NIGHT[0], minute=0, second=0, microsecond=0).timestamp()
    for p in prs:
        if not isinstance(p, dict) or (p.get('head') or {}).get('ref') != WORK or not p.get('merged_at'): continue
        try: t = datetime.datetime.fromisoformat(p['merged_at'].replace('Z', '+00:00'))
        except Exception: continue
        if start <= t.timestamp() <= now.timestamp():
            return 'det er alt sluppet i natt (slipp-PR #%s kl. %s): ett slipp i døgnet' % (p.get('number'), t.astimezone(now.tzinfo).strftime('%H:%M'))
    return ''


def test_krav():
    """What the release PR says of the test edition in its line on the gate."""
    return ('testutgaven har stått minst %d timer uten en ny feil i feilvarselet' % HOURS_ON_TEST) if HOURS_ON_TEST else 'den siste utrullingen til testadressen er grønn og bygde det som slippes'


TILBAKE_NADE = 30   # minutes: «Slipp» moves main and merges it back in the same job; until then nothing is wrong


def odelagte(ref, show=None, names=None):
    """[(file, why)] of the files in the notes' folder at ref that are not notes (11.12.2026, the check of PR #571). The gate stops a
    fix that adds one, but a file that comes in another way (a session, a merge by hand) stops every build, the test edition's
    too, until it is repaired or taken away: the build never guesses at a note. show and names as note_files."""
    if names is None:
        t = subprocess.run(['git', 'ls-tree', '-z', '--name-only', ref, patchfil.DIR], cwd=ROOT, capture_output=True, text=True)   # (-z: a name with other letters is not quoted)
        names = [f for f in t.stdout.split('\0') if patchfil.er_notat(f)] if not t.returncode else []
    show = show or (lambda f: git('show', '%s:%s' % (ref, f), ok=False))
    out = []
    for f in names:
        try: e, why = patchfil.les(os.path.basename(f), show(f))
        except Exception: e, why = None, 'fila kan ikke leses som tekst'
        if not e: out.append((f, why))
    return out


def notat_linje(od):
    """The lines of --staar for the files of odelagte."""
    return ['BYGGET STOPPER: %s er ikke et patchnotat (%s). Rett fila etter LES.md i mappa, eller ta den bort; til da bygges ingenting, heller ikke til testadressen.' % x for x in od]


def tilbake_linje(inne, say, alder_min=None, sak=None):
    """The lines of --staar with the word that main is not merged back into the working branch (steg 237, 11.12.2026: after a fix
    has gone out alone «Slipp» merges main back; when it cannot, the next release's pull request stands in conflict, and until this
    step only a red job said so). inne: whether main is an ancestor of the working branch. alder_min: minutes since the oldest
    commit main has that the working branch has not was made (None: not known; a commit dated in the future is not known either);
    younger than TILBAKE_NADE, and «Slipp» may still be at it, so nothing is said. sak: whether
    the issue of a merge that failed is open (None: not asked). The line says what is known and no more: that main has commits the
    working branch has not, and the conflict only when the issue is there (a release Jonas starts from a slipp/… branch is not
    merged back by the workflow at all). Every line starts so the day's message reads it (tools/triage/dagsmelding.py)."""
    # (an open issue is always said: the merge failed, however fresh main is)
    if inne or (not sak and alder_min is not None and 0 <= alder_min < TILBAKE_NADE): return list(say)
    hvorfor = ('workflowen «Slipp» fikk konflikt da den flettet tilbake; saken med merkelappen tilbakefletting' if sak
               else 'et slipp som ikke ble flettet tilbake: en hastegren Jonas slapp selv, eller en tilbakefletting som ikke ble ferdig')
    return list(say) + ['SLIPPET STÅR: main har commits som arbeidsgrenen ikke har (%s). Flett main inn i arbeidsgrenen i en økt før neste slipp.' % hvorfor]


def eldste_alder(tider, now):
    """Minutes since the oldest of these commit times (unix, as text), or None when there are none or one of them is not a time."""
    t = [int(x) for x in tider if str(x).isdigit()]
    return (now - min(t)) / 60 if t and len(t) == len(list(tider)) else None


def jonas_todo(stop, kinds):
    """What the gate waits for from Jonas, as the morning's word says it: the stops that are his, without «venter på Jonas», and the
    label once for all it covers (money, the legal pages, accounts and saves each have their own stop in the gate)."""
    mine = [x.replace(': venter på Jonas', '') for x, k in zip(stop, kinds) if k == 'jonas']
    lab = [x for x in mine if x.startswith('rører ')]; rest = [x for x in mine if not x.startswith('rører ')]
    if not lab: return rest
    what = [x.split(' (')[0][len('rører '):] for x in lab]; tail = lab[0].split(' (', 1)[1].rstrip(')') if ' (' in lab[0] else ''
    return ['merkelappen %s på slipp-PR-en: slippet rører %s%s' % (LABEL, ' og '.join([', '.join(what[:-1]), what[-1]]) if len(what) > 1 else what[0], ' (%s)' % tail if tail else '')] + rest


def fresh_last_night(now, times, need=None):
    """Whether the test edition was too young in the last night's window: the last change that rolls out before 05 came after 22:45
    (`times`: unix times of the commits that roll out; `now`: an aware datetime in Norwegian time). The routine's last run in the window
    is at 04:58, and the build stands on the test edition some six minutes after the commit: one after 22:52 is under six hours old
    then; 22:45 leaves a little room. With no age asked (`need` 0) it is never too young."""
    need = HOURS_ON_TEST if need is None else need
    if not need: return False
    end = now.replace(hour=NIGHT[1], minute=0, second=0, microsecond=0)
    if now < end: end -= datetime.timedelta(days=1)
    before = [t for t in times if t <= end.timestamp()]
    return bool(before) and max(before) > end.timestamp() - need * 3600 - 15 * 60


def oslo_now():
    try:
        from zoneinfo import ZoneInfo
        return datetime.datetime.now(ZoneInfo('Europe/Oslo'))
    except Exception:                                 # (no tz database: summer time from the last Sunday of March to that of October, 01 UTC)
        u = datetime.datetime.now(datetime.timezone.utc)
        last_sun = lambda m: max(d for d in (datetime.datetime(u.year, m, x, 1, tzinfo=datetime.timezone.utc) for x in range(25, 32)) if d.weekday() == 6)
        return u.astimezone(datetime.timezone(datetime.timedelta(hours=2 if last_sun(3) <= u < last_sun(10) else 1)))


def main():
    ap = argparse.ArgumentParser(description='Slipp-PR-en fra arbeidsgrenen til main (L1b)')
    ap.add_argument('--dry', action='store_true'); ap.add_argument('--auto', action='store_true'); ap.add_argument('--json', action='store_true')
    ap.add_argument('--selftest', action='store_true', help='the checks of the gate: the label, the Edge Functions, the pull request in the night and the morning\'s word')
    ap.add_argument('--base', default='origin/' + PROD); ap.add_argument('--head', default='origin/' + WORK)
    ap.add_argument('--last', type=int, default=0); ap.add_argument('--out', default=''); ap.add_argument('--no-fetch', action='store_true')
    ap.add_argument('--offline', action='store_true', help='do not ask the two version.json'); ap.add_argument('--since', default='')
    ap.add_argument('--staar', action='store_true', help='say whether the release has stood more than a day, and what it waits for (07.12.2026); changes nothing')
    ap.add_argument('--bare-morgen', action='store_true', help='with --staar: only in the hour 08 Norwegian time (Driften runs every hour)')
    ap.add_argument('--sent-merket', type=int, default=0, metavar='PR', help='for the workflow «Slipp»: exit 3 when a change that waits for Jonas came to the working branch after jonas-har-sett was set on PR (--base, --head); changes nothing')
    a = ap.parse_args()
    if a.selftest: return selftest()
    if a.sent_merket:
        late, msg = jonas_late(a.sent_merket, a.base, a.head); print(msg)
        return 3 if late else 0   # (3, not 1: a crash exits with 1, and only a proven late change may stop the release)
    if a.staar:
        a.dry = True; a.auto = False
        if a.bare_morgen and oslo_now().hour != 8: print('IKKE MORGEN'); return 0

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
        # (steg 238: and the notes in files of their own that these commits touched)
        new_ids = note_files(a.head, names=sorted({f for c in cs for f in c['files'] if patchfil.er_notat(f) and subprocess.run(['git', 'cat-file', '-e', a.head + ':' + f], cwd=ROOT, capture_output=True).returncode == 0})) + new_ids
        mig_new = sorted({f for c in cs for f in c['files'] if f.startswith('supabase/migrations/')}); mig_chg = []
    else:
        if not has(a.base): sys.exit('Finner ikke %s (git fetch origin %s)' % (a.base, PROD))
        cut = whole(a.since if a.since and has(a.since) else a.base, head, not a.no_fetch)
        if cut: print(cut); return 1                  # (on stdout: dagsmelding.py reads only that, and says it as an error)
        if subprocess.run(['git', 'merge-base', '--is-ancestor', a.head, a.base], cwd=ROOT).returncode == 0:
            if a.staar: print('SLIPPET STÅR IKKE'); return 0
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
    # the Edge Functions the release changes (their own files or a _shared file they import), and which of them still wait
    funcs, shared = (sorted(funksjoner.changed(base, head)), False) if base else fn_files(files)
    fnw = fn_wait(base, head, files, a.offline)
    fn_other = [f for f in fnw if f not in funcs] if base else []   # (removed functions, and files no function reaches)
    # the server setups the release changes (tools/release/oppsett.py), and which of them still wait
    srv = srv_wait(base, head, files, a.offline)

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
    if funcs or shared or fn_other:
        L.append('%d. **Edge Functions må være ute i produksjon før `main` flyttes:** %s%s. En funksjon føres som ute med `python3 tools/release/funksjoner.py ute <navn>` når den er deployet og kilden i produksjon er lest tilbake.' % (
            n, ', '.join(['`%s` (%s)' % (f, '**ikke ute**' if f in fnw else 'ute') for f in funcs] + ['`%s` (**må ses på: kan ikke føres som ute**)' % f for f in fn_other]) or 'alle som bruker `_shared/`',
            ' (og `_shared/` er endret: alle som bruker den)' if shared and funcs else '')); n += 1
    for l in srv_lines(srv):
        L.append('%d. %s' % (n, l)); n += 1
    L.append('%d. Porten: «Appen på Hetzner» grønn på `%s`, %s, og ingenting i slippet venter på Jonas. Lagringsporten kjører i «Appen på Hetzner» på `main` etter flyttingen (hver spillers lagring startes med bygget før opplastingen; én som ikke starter, stopper slippet, og detstorebla.no står da som før).' % (n, head[:8], test_krav())); n += 1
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
    stop = []; kinds = []; seen = None
    def halt(kind, text): stop.append(text); kinds.append(kind)   # kind: jonas (his to do), klokke, test (its age), bygg (the roll-out to it)
    if (money or legal or saves) and base and not a.offline: seen = jonas_seen(base, head)
    if seen and seen[0]:
        if not a.staar: print('Jonas har sett: ' + seen[1] + '.')
    else:
        tail = (' (%s)' % seen[1]) if seen else ''
        if money: halt('jonas', 'rører ekte penger: venter på Jonas' + tail)
        if legal: halt('jonas', 'rører src/legal/: venter på Jonas' + tail)
        if saves: halt('jonas', 'rører kontoer eller lagret spillerdata: venter på Jonas' + tail)
    # the emergency brake's lock (live-drift fase 4, tools/server/vakt/brems.py): no automatic release while it answers
    nb = {} if a.offline else version(PROD_URL.rsplit('/', 1)[0] + '/nodbrems.json?t=%d' % int(datetime.datetime.now().timestamp()))
    if nb.get('aktiv'): halt('jonas', 'nødbremsen står (rullet %s tilbake til %s: %s): bare Jonas slipper nå' % (nb.get('fra'), nb.get('til'), str(nb.get('grunn', ''))[:80]))
    if not (NIGHT[0] <= now.hour < NIGHT[1]): halt('klokke', 'klokka er %s norsk tid, slippet går %02d–%02d' % (now.strftime('%H:%M'), NIGHT[0], NIGHT[1]))
    if hours is None: halt('bygg', 'testutgavens alder er ukjent (%s)' % (tv.get('err') or 'ikke spurt'))
    elif too_young(hours): halt('test', too_young(hours))
    # the migrations (live-drift fase 3, 18.11.2026): ok by migsjekk (only expansion, safe twice) run from the gate's server in the
    # release (slipp.yml «migreringer: hetzner»); one that is jonas or stopp waits for Jonas to run it by hand
    mig_check = {}
    for f in mig_new + mig_chg:
        mig_check[f] = migsjekk.check_text(git('show', '%s:%s' % (head, f), ok=False), f)['svar']
    not_ok = [os.path.basename(f) + ' (' + a + ')' for f, a in mig_check.items() if a != migsjekk.OK]
    if not_ok: halt('jonas', 'migrering(er) som ikke er «ok» i tools/ci/migsjekk.py, og som Jonas kjører for hånd: ' + ', '.join(not_ok))
    # the Edge Functions that are not out (fn_wait): a changed one written as out with the head's fingerprint, and a new one that
    # already answers in production, do not stop the release
    if fnw: halt('jonas', 'Edge Functions må deployes i produksjon først og føres som ute med tools/release/funksjoner.py (%s): venter på Jonas' % ', '.join(fnw))
    # the server setups that are not run (srv_wait): one the server shows with the head's fingerprint, one written down when the server
    # does not answer, and one whose change says «after» do not stop the release
    for x in srv_stop(srv): halt('jonas', x)
    # the build on the test edition must be younger than the last commit that rolls out: else the head has not stood there at all
    lastsrc = git('log', '-1', '--format=%ct', head, '--', *DEPLOYS, ok=False).strip()
    if tv.get('at') and lastsrc and hours is not None:
        built = datetime.datetime.fromisoformat(tv['at'].replace('Z', '+00:00')).timestamp()
        if int(lastsrc) > built: halt('bygg', 'siste endring som ruller ut, er nyere enn bygget på testadressen (kjøringen går ennå, eller den er rød)')
    if not a.offline and (a.auto or a.staar):
        # the roll-out itself, asked of GitHub: done, green, and of the tree the head rolls out (the build's time above cannot tell)
        runs = gh_api('repos/%s/actions/workflows/deploy.yml/runs?branch=%s&per_page=10' % (REPO, WORK))
        bf = bygg_feil(runs.get('workflow_runs') if isinstance(runs, dict) else None,
                       lambda sha: subprocess.run(['git', 'diff', '--quiet', sha, head, '--'] + DEPLOYS, cwd=ROOT, capture_output=True).returncode == 0)
        if bf and not [k for k in kinds if k == 'bygg']: halt('bygg', bf)
        if a.auto and NIGHT[0] <= now.hour < NIGHT[1]:
            an = alt_i_natt(gh_api('repos/%s/pulls?state=closed&base=%s&sort=updated&direction=desc&per_page=10' % (REPO, PROD)), now)
            if an: halt('klokke', an)

    if a.staar and not base: sys.exit('--staar trenger main å regne fra (ikke med --last).')
    if a.staar:                                       # (07.12.2026) the morning's word to Jonas, from what the gate waits for
        t1 = [int(x) for x in git('log', '--first-parent', '--format=%ct', base + '..' + head, ok=False).split()]
        t2 = [int(x) for x in git('log', '--first-parent', '--format=%ct', base + '..' + head, '--', *DEPLOYS, ok=False).split()]
        say = stands(datetime.datetime.now(datetime.timezone.utc).timestamp(), len(cs), min(t1) if t1 else None,
                     jonas_todo(stop, kinds), fresh_last_night(now, t2), [x for x, k in zip(stop, kinds) if k == 'bygg'])
        inne = subprocess.run(['git', 'merge-base', '--is-ancestor', base, head], cwd=ROOT).returncode == 0
        alder = sak = None
        if not inne:
            # (the oldest commit main has that the working branch has not, not main's tip: an old one with a fresh one on top has stood)
            alder = eldste_alder(git('log', '--format=%ct', head + '..' + base, ok=False).split(), datetime.datetime.now(datetime.timezone.utc).timestamp())
            if not a.offline:
                try: sak = bool([i for i in (gh_api('repos/%s/issues?state=open&labels=tilbakefletting&per_page=5' % REPO) or []) if 'pull_request' not in i])
                except Exception: sak = None
        say = tilbake_linje(inne, say, alder, sak)
        say += notat_linje(odelagte(head))
        print('\n'.join(say) if say else 'SLIPPET STÅR IKKE'); return 0
    print(title); print(); print(body)
    make = pr_now(a.auto, a.dry, a.last, stop, kinds)
    # (a night run that says no writes the description to a temporary file: the routine's checkout gets no slipp.md to commit by mistake)
    out = a.out or ('' if not make else os.path.join(tempfile.gettempdir(), 'slipp-%d.md' % os.getpid()) if a.auto and stop else 'slipp.md')
    if out:
        with open(out, 'w', encoding='utf-8') as f: f.write(body)
    if money or legal or saves: print('VENTER PÅ JONAS: slippet rører %s.' % ('ekte penger' if money else 'src/legal/' if legal else 'kontoer eller lagret spillerdata'))
    if a.auto or a.dry:
        print('Automatisk slipp (V2 A): ' + ('porten her holder; resten står i tools/plan/RUTINE.md («Slippet»).' if not stop else 'NEI: ' + '; '.join(stop) + '.'))
    code = exit_code(a.auto, stop, False)
    def tell():
        if a.json: print(json.dumps({'title': title, 'base': base, 'head': head, 'commits': len(cs), 'first': first, 'money': money, 'legal': legal, 'saves': saves,
                          'marked': [c['h'] for c, w in marked if w], 'migrations': [os.path.basename(f) for f in mig_new + mig_chg], 'mig_check': {os.path.basename(f): a for f, a in mig_check.items()},
                          'migreringer': ('hetzner' if mig_check else 'ingen') if not not_ok else 'jonas', 'functions': funcs,
                          'notes': [i for i, _, _ in new_ids], 'test': tv, 'prod': pv, 'hours_on_test': hours, 'jonas_seen': seen and seen[1], 'stop': stop, 'kinds': kinds, 'fn_wait': fnw, 'oppsett': srv}, ensure_ascii=False))
    if not make: tell(); return code

    # the pull request: made or updated with gh where it is there; else the description stands in the file for create_pull_request
    # (over REST: gh pr goes over GraphQL, which the sessions and the routine cannot reach since 30.11.2026)
    try:
        pr = release_pr(); body = open(out, encoding='utf-8').read()
        if pr: r = gh_api('repos/%s/pulls/%s' % (REPO, pr['number']), 'PATCH', {'title': title, 'body': body})
        else: r = gh_api('repos/%s/pulls' % REPO, 'POST', {'title': title, 'body': body, 'base': PROD, 'head': WORK})
        if not r or not r.get('number'): raise RuntimeError('gh api svarte ikke')
        print('PR-en: #%s %s' % (r['number'], r.get('html_url', '')))
    except Exception as e:
        print('gh laget ikke PR-en (%s). Beskrivelsen står i %s (en nattkjøring som sier nei, skriver den ikke til fil: kjør uten --auto): lag den med gh api (POST repos/%s/pulls, base %s, head %s, tittel «%s»), eller oppdater den åpne (PATCH).' % (e, out, REPO, PROD, WORK, title))
        tell(); return exit_code(a.auto, stop, True)
    finally:
        if out.startswith(tempfile.gettempdir()) and not a.out:
            try: os.unlink(out)
            except OSError: pass
    tell(); return code



def selftest():
    """The night gate and Jonas' label (01.12.2026), on the repository's own history and with the GitHub answers stood in for. OK or FEIL."""
    g = globals(); bad = 0
    def chk(c, what, got):
        nonlocal bad; bad += 0 if c else 1; print(('OK   ' if c else 'FEIL ') + what, got)
    # the merge of steg 176 brought ui/10f-cloud.js (saves): red; the crew fix after it (core/13-work.js, a patch note) is not
    ct = lambda h: int(git('log', '-1', '--format=%ct', h).strip())
    r176 = red_times('9b17b53^1', '9b17b53'); rcrew = red_times('4afff23^1', '4afff23') if has('4afff23') else None
    chk([h[:7] for h, _ in r176] == ['9b17b53'] and rcrew in ([], None), 'red_times: the merge with the saves is red, the crew fix is not', ([h[:7] for h, _ in r176], rcrew))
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
        # the workflow's check (jonas_late, 16.12.2026): a proven later change stops it; a time that cannot be read leaves it to the label
        def late(events):
            g['gh_api'] = lambda path, *a, **k: events if '/events' in path else None
            g['red_times'] = lambda b, h: [('9b17b53xxxxx', t176)]
            return jonas_late(714, 'base', 'head')[0]
        chk(late([lab(t176 - 60)]) == ['9b17b53x'], 'jonas_late: the label set before a red change came: that change', late([lab(t176 - 60)]))
        chk(late([lab(t176 - 60), lab(t176 + 60)]) == [], 'jonas_late: set again after it: nothing late', late([lab(t176 - 60), lab(t176 + 60)]))
        chk(late([]) is None and late(None) is None, 'jonas_late: no time to read: None, the label alone decides', (late([]), late(None)))
        many = [{'event': 'commented'}] * 100
        pages = lambda path, *a, **k: (many if path.endswith('&page=1') else [lab(t176 + 60)]) if '/events' in path else None
        g['gh_api'] = pages; g['red_times'] = lambda b, h: [('9b17b53xxxxx', t176)]
        chk(jonas_late(714, 'base', 'head')[0] == [], 'jonas_late: the label on the second page of events is found', jonas_late(714, 'base', 'head'))
        # (Codex on PR #762: an old label on the first page and a second page that cannot be read is no proven late change)
        old = [lab(t176 - 60)] + [{'event': 'commented'}] * 99
        g['gh_api'] = lambda path, *a, **k: (old if path.endswith('&page=1') else None) if '/events' in path else None
        chk(jonas_late(714, 'base', 'head')[0] is None, 'jonas_late: a page of events that cannot be read: None, not the old time', jonas_late(714, 'base', 'head'))
        g['gh_api'] = lambda path, *a, **k: [{'event': 'commented'}] * 100 if '/events' in path else None
        chk(label_times(714) is None, 'label_times: ten full pages, more may follow: None', '')
    finally:
        g.update(saved)
    # the Edge Functions (07.12.2026): a changed one written as out with the head's fingerprint does not stop the night's release, and a
    # change in _shared/ stops only for the functions that import the changed file
    if has('4c4576e4') and has('b2d4db2'):
        fl = git('diff', '--name-only', '4c4576e4', 'b2d4db2').split(); fp = funksjoner.fingerprints('b2d4db2'); old_rec = funksjoner.record
        try:
            funksjoner.record = lambda ref: {}
            chk(fn_wait('4c4576e4', 'b2d4db2', fl, True) == ['shop-checkout'], 'fn_wait: #390 changed shop-checkout (and the _shared file only it imports): it waits, and nothing else', fn_wait('4c4576e4', 'b2d4db2', fl, True))
            funksjoner.record = lambda ref: {'shop-checkout': {'hash': fp['shop-checkout']}}
            chk(fn_wait('4c4576e4', 'b2d4db2', fl, True) == [], 'fn_wait: written as out with the fingerprint at the head: the release does not wait for it', fn_wait('4c4576e4', 'b2d4db2', fl, True))
            funksjoner.record = lambda ref: {'shop-checkout': {'hash': funksjoner.fingerprints('4c4576e4')['shop-checkout']}}
            chk(fn_wait('4c4576e4', 'b2d4db2', fl, True) == ['shop-checkout'], 'fn_wait: written as out before the change: it waits', '')
        finally:
            funksjoner.record = old_rec
    else: print('--   fn_wait: the commits are not in this clone, not checked')
    # the server setup (steg 230, 11.12.2026): a release stops only when a setup it changes is neither shown by the server nor written
    # down; the relays and the canary's numbers need none; «after» only when the change says so itself
    if has('0d78a93') and has('259bcf1') and has('dd898ff'):
        fl = lambda h: git('diff', '--name-only', h + '^', h).split(); nm = lambda x: [(e['navn'], e['venter'], e['naar']) for e in x]
        old = (oppsett.record, oppsett.shown, oppsett.after)
        try:
            oppsett.record = lambda ref: {}; oppsett.shown = lambda n, get=None: None; oppsett.after = lambda ref: []
            chk(srv_wait('0d78a93^', '0d78a93', fl('0d78a93'), False) == [], 'srv_wait: steg 226 changed tools/server/kanari.json only: no setup to run, nothing waits', nm(srv_wait('0d78a93^', '0d78a93', fl('0d78a93'), False)))
            chk(srv_wait('dd898ff^', 'dd898ff', fl('dd898ff'), False) == [], 'srv_wait: a change in the VHF relay (the roll-out uploads it) needs no setup', nm(srv_wait('dd898ff^', 'dd898ff', fl('dd898ff'), False)))
            w0 = srv_wait('259bcf1^', '259bcf1', fl('259bcf1'), False)
            chk(nm(w0) == [('spill', True, 'før')] and w0[0]['filer'] == ['tools/server/Caddyfile'], 'srv_wait: 259bcf1 changed the Caddyfile, the server does not answer and nothing is written down: it waits', nm(w0))
            st = srv_stop(w0)
            chk(len(st) == 1 and st[0].startswith('serveroppsettet er endret og ikke kjørt (spill: tools/server/Caddyfile') and 'bash /root/setup.sh detstorebla.no' in st[0] and 'oppsett.py ute spill' in st[0] and st[0].endswith(': venter på Jonas'),
                'srv_stop: says which setup and files, and exactly what Jonas does', st)
            jt2 = jonas_todo(st, ['jonas'])
            chk(len(jt2) == 1 and 'venter på Jonas' not in jt2[0] and 'serveroppsettet' in jt2[0], 'jonas_todo: the setup is his to do, said once', jt2)
            fph = oppsett.fingerprints('259bcf1')['spill']; fpb = oppsett.fingerprints('259bcf1^')['spill']
            oppsett.shown = lambda n, get=None: fph if n == 'spill' else None
            w1 = srv_wait('259bcf1^', '259bcf1', fl('259bcf1'), False)
            chk(nm(w1) == [('spill', False, 'kjørt')] and srv_stop(w1) == [], 'srv_wait: the server shows the fingerprint of the commit being released: the night\'s release does not wait', nm(w1))
            chk(nm(srv_wait('259bcf1^', '259bcf1', fl('259bcf1'), True)) == [('spill', True, 'før')], 'srv_wait: offline the server is not asked: it waits', '')
            oppsett.shown = lambda n, get=None: fpb if n == 'spill' else None
            chk(nm(srv_wait('259bcf1^', '259bcf1', fl('259bcf1'), False)) == [('spill', True, 'før')], 'srv_wait: the server shows the fingerprint from before the change: it waits', '')
            oppsett.after = lambda ref: [{'navn': 'spill', 'fra': fpb, 'til': fph, 'grunn': 'bare levetiden på en kapsel'}]
            w2 = srv_wait('259bcf1^', '259bcf1', fl('259bcf1'), False)
            chk(nm(w2) == [('spill', False, 'etter')] and srv_stop(w2) == [] and any('etter slippet' in l and 'bare levetiden' in l for l in srv_lines(w2)), 'srv_wait: the change says «after», from what the server shows: does not wait, and the pull request says the setup is still to be run', nm(w2))
            oppsett.shown = lambda n, get=None: None
            chk(nm(srv_wait('259bcf1^', '259bcf1', fl('259bcf1'), False)) == [('spill', True, 'før')], 'srv_wait: «after», but the server does not answer and nothing is written down: «before» is the standard, it waits', '')
            oppsett.after = lambda ref: []; oppsett.record = lambda ref: {'spill': {'hash': fph, 'commit': '259bcf1', 'ute': '2026-12-11T20:00Z'}}
            w3 = srv_wait('259bcf1^', '259bcf1', fl('259bcf1'), False)
            chk(nm(w3) == [('spill', False, 'kjørt')] and any('ført som kjørt' in l for l in srv_lines(w3)), 'srv_wait: the server does not answer, the file holds the fingerprint: does not wait', nm(w3))
            oppsett.record = lambda ref: {'spill': {'hash': fpb}}
            chk(nm(srv_wait('259bcf1^', '259bcf1', fl('259bcf1'), False)) == [('spill', True, 'før')], 'srv_wait: written down before the change: it waits', '')
            oppsett.record = lambda ref: {}; oppsett.shown = lambda n, get=None: 'e' * 32 if n == 'spill' else None
            w4 = srv_wait('0d78a93^', '0d78a93', fl('0d78a93'), False)
            chk(nm(w4) == [('spill', False, 'gjenstår')] and srv_stop(w4) == [] and any('gjenstår fra før' in l for l in srv_lines(w4)) and srv_wait('0d78a93^', '0d78a93', fl('0d78a93'), True) == [],
                'srv_wait: a setup the release does not change, that the server shows another fingerprint for: said in the pull request, never a stop', nm(w4))
            chk(any('må kjøres' in l and 'før `main` flyttes' in l and 'Caddyfile' in l for l in srv_lines(w0)), 'srv_lines: a setup that waits is a step before main is moved, with the files', srv_lines(w0))
        finally:
            oppsett.record, oppsett.shown, oppsett.after = old
        chk([e['navn'] for e in srv_wait(None, 'HEAD', ['tools/server/setup.sh', 'tools/server/rt/server.mjs', 'tools/server/vhf/server.mjs', 'src/x.js'], True)] == ['server']
            and srv_wait(None, 'HEAD', ['tools/server/rt/server.mjs', 'tools/server/kanari.json'], True) == [], 'srv_wait: without a base (--last N) a setup\'s file waits, as before; the relays and the numbers do not', '')
        run = lambda b, h, *x: subprocess.run([sys.executable, os.path.abspath(__file__), '--offline', '--base', b, '--head', h, '--auto', '--dry', '--json'] + list(x), cwd=ROOT, capture_output=True, text=True)
        ja = json.loads(run('0d78a93^', '0d78a93').stdout.strip().splitlines()[-1])
        chk(ja.get('oppsett') == [] and not [x for x in ja['stop'] if 'setup.sh' in x or 'oppsett' in x], 'the whole script on steg 226 (kanari.json only): no stop for the server', [x[:60] for x in ja['stop']])
        jb = json.loads(run('259bcf1^', '259bcf1').stdout.strip().splitlines()[-1])
        chk([(e['navn'], e['venter']) for e in jb.get('oppsett') or []] == [('spill', True)] and [x for x in jb['stop'] if x.startswith('serveroppsettet er endret')] and 'jonas' in jb['kinds'],
            'the whole script on 259bcf1 (the Caddyfile), offline: stops for the setup, and it is Jonas\' to do', [x[:60] for x in jb['stop']])
    else: print('--   srv_wait: the commits are not in this clone, not checked')
    # the pull request in the night (07.12.2026): made also when the gate says no, when what it waits for is Jonas (else he has no pull
    # request to set the label on); not for the clock or a young test edition alone, and never in a dry run
    chk(pr_now(True, False, 0, ['x'], ['jonas', 'klokke']) is True, 'pr_now: --auto that stops on Jonas still makes the pull request', '')
    chk(pr_now(True, False, 0, ['x'], ['klokke', 'test']) is False, 'pr_now: --auto that stops on the clock or the test edition alone does not', '')
    chk(pr_now(True, True, 0, ['x'], ['jonas']) is False and pr_now(False, True, 0, [], []) is False, 'pr_now: a dry run never does', '')
    chk(pr_now(False, False, 0, [], []) is True and pr_now(True, False, 0, [], []) is True, 'pr_now: a plain run and an --auto that says yes do, as before', '')
    chk(exit_code(True, ['x'], True) == 1 and exit_code(True, ['x'], False) == 1 and exit_code(True, [], True) == 3 and exit_code(False, ['x'], True) == 3 and exit_code(False, [], False) == 0 and exit_code(True, [], False) == 0,
        'exit_code: a night run that says no is 1 also when the pull request could not be made; 3 only when the gate held or nobody asked it', '')
    # the morning's word (07.12.2026): only when something has stood more than a day, and what it says
    D = 86400; T = 1_800_000_000
    chk(stands(T, 0, T - 9 * D, ['x'], False) == [] and stands(T, 5, None, ['x'], False) == [] and stands(T, 5, T - 0.9 * D, ['x'], True) == [], 'stands: nothing to release, or under a day: nothing said', '')
    s1 = stands(T, 285, T - 5.6 * D, ['rører ekte penger: venter på Jonas (slipp-PR #324 mangler merkelappen jonas-har-sett)', 'Edge Functions (shop-checkout)', 'Edge Functions (shop-checkout)'], True)
    chk(len(s1) == 3 and s1[0] == 'SLIPPET STÅR: 285 endringer venter på spillerne, den eldste i 5,6 døgn.' and s1[1].count('shop-checkout') == 1 and 'jonas-har-sett' in s1[1] and '«slipp nå»' in s1[2],
        'stands: over a day and something is Jonas\' to do: how many, how long, each thing once, and the way out', s1)
    chk(stands(T, 9, T - 1.5 * D, [], True) == [] and stands(T, 9, T - 1.5 * D, [], False) == [], 'stands: one night missed with nothing for Jonas: it goes tonight, nothing said', '')
    s2 = stands(T, 9, T - 2.5 * D, [], True); s3 = stands(T, 9, T - 2.5 * D, [], False)
    chk(len(s2) == 3 and 'for fersk' in s2[1] and 'kl. 22' in s2[2], 'stands: two days and the test edition too young each night: says so, and what helps', s2)
    chk(len(s3) == 2 and 'Driftens melding' in s3[1], 'stands: two days and the script\'s gate holds: points to the routine\'s own word', s3)
    s4 = stands(T, 9, T - 2.8 * D, [], True, ['siste endring som ruller ut, er nyere enn bygget på testadressen'])
    chk(len(s4) == 3 and 'holder ikke' in s4[1] and 'nyere enn bygget' in s4[1] and 'for fersk' not in s4[1], 'stands: two days and the roll-out to the test edition is what holds: says that, not that the gate holds', s4)
    chk(stands(T, 1, T - 3 * D, ['x'], False)[0].startswith('SLIPPET STÅR: 1 endring venter'), 'stands: one change is «1 endring»', '')
    # steg 238: the notes in files of their own come with the release's description, above the list's, newest first
    nf = {'src/js/ui/phone/patch/kart-101226.json': '["kart-101226", "10.12.2026", "Kartet", "The chart", [["a", "b"]]]', 'src/js/ui/phone/patch/rutefane-111226.json': '["rutefane-111226", "11.12.2026", "Rutefanen", "The route tab", [["a", "b"]]]',
          'src/js/ui/phone/patch/odelagt-111226.json': 'alert(1)'}
    chk(note_files('x', show=nf.get, names=sorted(nf)) == [('rutefane-111226', '11.12.2026', 'Rutefanen'), ('kart-101226', '10.12.2026', 'Kartet')], 'note_files: the notes in files of their own, newest first, a file that is not a note left out', note_files('x', show=nf.get, names=sorted(nf)))
    # (the check of PR #571: a file there that is not a note stops every build until it is repaired; --staar names it)
    chk(odelagte('x', show=nf.get, names=sorted(nf)) == [('src/js/ui/phone/patch/odelagt-111226.json', 'ikke gyldig JSON')] and notat_linje(odelagte('x', show=nf.get, names=sorted(nf)))[0].startswith('BYGGET STOPPER: src/js/ui/phone/patch/odelagt-111226.json er ikke et patchnotat (ikke gyldig JSON)')
        and notat_linje([]) == [] and "say += notat_linje(odelagte(head))" in open(os.path.abspath(__file__), encoding='utf-8').read(), 'odelagte: --staar names a file in the notes\' folder that is not a note', odelagte('x', show=nf.get, names=sorted(nf)))
    chk('note_files(ref) + liste' in open(os.path.abspath(__file__), encoding='utf-8').read(), 'patch_ids has the note files above the list', '')
    # steg 237: main not merged back into the working branch is said, alone or after the other lines, and never when it is merged
    tl = tilbake_linje(False, [], 600, True)
    chk(tilbake_linje(True, []) == [] and tilbake_linje(True, ['SLIPPET STÅR: x']) == ['SLIPPET STÅR: x'], 'tilbake_linje: main is merged back: nothing added', '')
    chk(len(tl) == 1 and tl[0].startswith('SLIPPET STÅR: main har commits som arbeidsgrenen ikke har') and 'konflikt' in tl[0] and 'tilbakefletting' in tl[0], 'tilbake_linje: not merged back and the issue is open: the one line, with the conflict, read by the day\'s message', tl)
    chk(tilbake_linje(False, ['SLIPPET STÅR: x', 'y'], 600)[:2] == ['SLIPPET STÅR: x', 'y'] and len(tilbake_linje(False, ['SLIPPET STÅR: x', 'y'], 600)) == 3, 'tilbake_linje: after the other lines', '')
    # (the coordinator's check: the line says what is true. While «Slipp» may still be merging back: nothing; without the issue: no conflict is claimed)
    chk(tilbake_linje(False, [], 3) == [] and tilbake_linje(False, [], TILBAKE_NADE - 1) == [] and len(tilbake_linje(False, [], TILBAKE_NADE)) == 1, 'tilbake_linje: main moved minutes ago: «Slipp» may still be merging back, nothing said', '')
    t2 = tilbake_linje(False, [], 600, False)[0]; t3 = tilbake_linje(False, [], None, None)[0]
    chk('konflikt' not in t2 and 'merkelappen' not in t2 and 'hastegren' in t2 and t3 == t2, 'tilbake_linje: no issue open, or not asked: no conflict and no issue are claimed', (t2, t3))
    # (the coordinator's check of steg 237: the oldest commit the working branch lacks, not main's tip; and an open issue is always said)
    chk(eldste_alder(['1000', '4000'], 4600) == 60 and eldste_alder([], 4600) is None and eldste_alder(['x'], 4600) is None, 'eldste_alder: the oldest of the commits, None when not known', eldste_alder(['1000', '4000'], 4600))
    chk(len(tilbake_linje(False, [], 3, True)) == 1 and len(tilbake_linje(False, [], -500)) == 1 and 'eldste_alder(git(' in open(os.path.abspath(__file__), encoding='utf-8').read(),
        'tilbake_linje: an open issue is said however fresh main is, a commit dated in the future gives no grace, and --staar measures the oldest commit the working branch lacks', '')
    chk('tilbake_linje(inne, say, alder, sak)' in open(os.path.abspath(__file__), encoding='utf-8').read(), '--staar asks git whether main is merged back, how old main is, and GitHub for the issue', '')
    jt = jonas_todo(['rører ekte penger: venter på Jonas (slipp-PR #9 mangler merkelappen jonas-har-sett)', 'rører src/legal/: venter på Jonas (slipp-PR #9 mangler merkelappen jonas-har-sett)',
                     'klokka er 08:58 norsk tid, slippet går 03–05', 'Edge Functions må deployes i produksjon først (shop-checkout): venter på Jonas'], ['jonas', 'jonas', 'klokke', 'jonas'])
    chk(jt == ['merkelappen jonas-har-sett på slipp-PR-en: slippet rører ekte penger og src/legal/ (slipp-PR #9 mangler merkelappen jonas-har-sett)', 'Edge Functions må deployes i produksjon først (shop-checkout)'],
        'jonas_todo: the label once for all it covers, the clock left out, the function as it is', jt)
    chk(jonas_todo(['klokka'], ['klokke']) == [], 'jonas_todo: nothing of his: nothing', '')
    oslo = datetime.timezone(datetime.timedelta(hours=1)); n8 = datetime.datetime(2026, 12, 7, 8, 58, tzinfo=oslo); at = lambda d, h, m=0: datetime.datetime(2026, 12, d, h, m, tzinfo=oslo).timestamp()
    chk(fresh_last_night(n8, [at(6, 12), at(7, 1, 7)], 6) is True and fresh_last_night(n8, [at(6, 12), at(6, 22, 59)], 6) is True and fresh_last_night(n8, [at(6, 12), at(6, 22, 30)], 6) is False,
        'fresh_last_night: a change at 01:07 or 22:59 made the test edition too young for the last run at 04:58, one at 22:30 did not', '')
    chk(fresh_last_night(n8, [at(6, 12), at(7, 7, 33)], 6) is False and fresh_last_night(n8, [], 6) is False, 'fresh_last_night: a change after the window does not count, and no change at all is not young', '')
    chk(fresh_last_night(datetime.datetime(2026, 12, 7, 4, 0, tzinfo=oslo), [at(6, 1, 7)], 6) is True, 'fresh_last_night: asked before 05, the night before is the one', '')
    # (Jonas 11.12.2026: the wait on the test edition is taken away; the number can be set back)
    chk(too_young(0.6) == '' and too_young(0.0) == '' and too_young(-0.1) == '' and fresh_last_night(n8, [at(6, 12), at(7, 1, 7)]) is False,
        'too_young: no age is asked of the test edition now, so a build that has stood 0.6 hours does not stop the night\'s release, and no night was «too young»', (too_young(0.6), HOURS_ON_TEST))
    # (the independent check of PR #577: with no wait, the gate must itself know that the head is what the test edition built, and that
    # the night has had its release; the six hours hid both)
    ok_run = {'id': 7, 'status': 'completed', 'conclusion': 'success', 'head_sha': 'aaa'}
    chk(bygg_feil([ok_run], lambda sha: sha == 'aaa') == '' and bygg_feil([{'id': 9, 'status': 'completed', 'conclusion': 'skipped', 'head_sha': 'x'}, ok_run], lambda sha: sha == 'aaa') == '',
        'bygg_feil: the newest roll-out is done, green and built what the head rolls out: nothing stops', bygg_feil([ok_run], lambda sha: sha == 'aaa'))
    chk('går ennå' in bygg_feil([{'id': 8, 'status': 'in_progress', 'conclusion': None, 'head_sha': 'bbb'}, ok_run], lambda sha: True)
        and 'rød' in bygg_feil([{'id': 8, 'status': 'completed', 'conclusion': 'failure', 'head_sha': 'bbb'}, ok_run], lambda sha: True)
        and 'rød' in bygg_feil([{'id': 8, 'status': 'completed', 'conclusion': 'cancelled', 'head_sha': 'bbb'}, ok_run], lambda sha: True),
        'bygg_feil: a roll-out that still runs, or a red or cancelled one, stops although an older one is green (two pushes close together, 10.12.2026 08:44 and 08:45)', '')
    chk('ikke det testadressen har bygget' in bygg_feil([ok_run], lambda sha: False) and 'svarte ikke' in bygg_feil(None, lambda sha: True) and 'svarte ikke' in bygg_feil([], lambda sha: True)
        and bygg_feil([{'id': 1, 'status': 'completed', 'conclusion': 'success'}], lambda sha: True) != '',
        'bygg_feil: a green roll-out of another tree than the head\'s stops, and so does no answer from GitHub or a run with no commit', '')
    natt = lambda h, m=0: datetime.datetime(2026, 12, 12, h, m, tzinfo=oslo)
    pr = lambda n, t: {'number': n, 'merged_at': t, 'head': {'ref': WORK}}
    chk('#600' in alt_i_natt([pr(600, '2026-12-12T02:12:00Z')], natt(4, 5)) and alt_i_natt([pr(599, '2026-12-11T10:23:11Z')], natt(4, 5)) == ''
        and alt_i_natt([pr(598, '2026-12-11T02:30:00Z')], natt(3, 1)) == '' and alt_i_natt([{'number': 1, 'merged_at': None, 'head': {'ref': WORK}}], natt(4)) == '' and alt_i_natt([], natt(4)) == ''
        and alt_i_natt([{'number': 601, 'merged_at': '2026-12-12T02:12:00Z', 'head': {'ref': 'slipp/auto-9'}}], natt(4, 5)) == '',
        'alt_i_natt: a release merged at 03:12 this night stops the run at 04:05; one Jonas started the day before, the night before\'s, a closed one and a fix released alone do not', alt_i_natt([pr(600, '2026-12-12T02:12:00Z')], natt(4, 5)))
    chk('svarte ikke' in alt_i_natt(None, natt(4)) and 'svarte ikke' in alt_i_natt({'message': 'API rate limit exceeded'}, natt(4)),
        'alt_i_natt: no answer from GitHub, or an error in place of the list, stops (as bygg_feil does): the night is not counted as free', alt_i_natt(None, natt(4)))
    chk(fresh_last_night(datetime.datetime(2026, 12, 7, 8, 58, tzinfo=oslo), [at(6, 12), at(7, 4, 50)]) is False and fresh_last_night(n8, [at(6, 12), at(7, 4, 50)], 6) is True,
        'fresh_last_night: with no wait a change at 04:50 did not make the night too young (with six hours it did)', '')
    chk('0 timer' not in test_krav() and 'testadressen' in test_krav(), 'test_krav: the release PR does not say «at least 0 hours»', test_krav())
    chk('kravet er 6' in too_young(0.6, 6) and too_young(6.0, 6) == '' and too_young(7.2, 6) == '', 'too_young: with a number set back, a younger build stops and says the number', too_young(0.6, 6))
    # the reserve of oslo_now (no tz database): an aware time with Norway's offset, so its timestamp is the real one
    import builtins
    real_import = builtins.__import__
    def no_zone(name, *a2, **k2):
        if name == 'zoneinfo': raise ImportError('no tz')
        return real_import(name, *a2, **k2)
    builtins.__import__ = no_zone
    try: o = oslo_now()
    finally: builtins.__import__ = real_import
    chk(o.utcoffset() in (datetime.timedelta(hours=1), datetime.timedelta(hours=2)) and abs(o.timestamp() - datetime.datetime.now(datetime.timezone.utc).timestamp()) < 5,
        'oslo_now without the tz database: Norway\'s offset, and the same moment', (str(o.utcoffset()),))
    # the whole script, without asking the two sites (it may fetch: an old release can lie across the cut of this clone): --staar says only its own lines, and --auto that says no ends with 1 and the JSON last
    if has('4c4576e4') and has('a7ed626c'):
        run = lambda *x: subprocess.run([sys.executable, os.path.abspath(__file__), '--offline', '--base', '4c4576e4', '--head', 'a7ed626c'] + list(x), cwd=ROOT, capture_output=True, text=True)
        r1 = run('--staar'); l1 = r1.stdout.strip().splitlines()
        chk(r1.returncode == 0 and l1 and re.match(r'SLIPPET STÅR: \d+ endringer venter på spillerne, den eldste i ', l1[0]) and len(l1) == 3 and 'shop-checkout' in l1[1], '--staar on the release of 07.12.2026: three lines, the first SLIPPET STÅR (how many commits depends on how deep the clone is), the function named', l1[:1])
        r2 = run('--auto', '--dry', '--json'); j2 = json.loads(r2.stdout.strip().splitlines()[-1])
        chk(r2.returncode == 1 and j2['fn_wait'] == ['shop-checkout'] and 'jonas' in j2['kinds'] and j2['money'] and j2['migrations'], '--auto --dry on it: says no with 1, the JSON on the last line with what waits', (r2.returncode, j2['fn_wait']))
    else: print('--   the whole script: the commits are not in this clone, not checked')
    cut_selftest(chk)
    chk(fn_live('push-send') is True and fn_live('finnes-ikke-' + str(os.getpid())) is False, 'fn_live: a deployed function answers, one that is not there does not', '')
    print('%s slipp.py --selftest' % ('OK  ' if not bad else 'FEIL')); return 1 if bad else 0


def cut_selftest(chk):
    """A clone with cut history (31.12.2026), on a small repository of its own: the whole script run in it as a session runs it."""
    d = tempfile.mkdtemp(prefix='slipp-selftest-'); o = os.path.join(d, 'o')
    env = dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_SYSTEM=os.devnull)
    for k in ('AUTHOR', 'COMMITTER'): env['GIT_%s_NAME' % k] = 'selftest'; env['GIT_%s_EMAIL' % k] = 'selftest@example.invalid'
    def g(*a, cwd=o): return subprocess.run(['git'] + list(a), cwd=cwd, env=env, capture_output=True, text=True, check=True).stdout.strip()
    def put(f, text, msg=None):
        os.makedirs(os.path.dirname(os.path.join(o, f)), exist_ok=True)
        with open(os.path.join(o, f), 'w', encoding='utf-8') as x: x.write(text)
        if msg: g('add', '-A'); g('commit', '-q', '-m', msg); return g('rev-parse', 'HEAD')
    def clone(name, *a): g('clone', '-q', *a, 'file://' + o, os.path.join(d, name), cwd=d); return name
    def run(name, *a):
        r = subprocess.run([sys.executable, os.path.join(d, name, 'tools', 'release', 'slipp.py'), '--dry', '--json', '--offline'] + list(a), cwd=os.path.join(d, name), env=env, capture_output=True, text=True)
        try: j = json.loads(r.stdout.strip().splitlines()[-1])
        except Exception: j = {}
        return r, j, (j.get('commits'), j.get('money'), len(j.get('marked') or []))
    shop = 'src/js/ui/10i-shop.js'
    try:
        os.makedirs(o); g('init', '-q', '-b', WORK)
        for m in ('release', 'ci'): shutil.copytree(os.path.join(ROOT, 'tools', m), os.path.join(o, 'tools', m), ignore=shutil.ignore_patterns('__pycache__'))
        put(shop, 'let price = 1;\n'); put('src/js/core/a.js', '0\n', 'the game')
        # a release of twelve harmless commits: a branch that started before main and came in by a merge, and the working branch's own
        g('checkout', '-q', '-b', 'side'); g('checkout', '-q', WORK); g('branch', PROD, put('src/js/core/a.js', 'main\n', 'the last release'))
        g('checkout', '-q', 'side')
        for i in range(6): put('src/js/core/b.js', '%d\n' % i, 'side %d' % i)
        g('checkout', '-q', WORK); g('merge', '-q', '--no-ff', '-m', 'merge', 'side'); side = g('rev-parse', 'side'); g('branch', '-q', '-D', 'side')   # (gone, as after a merged pull request: a clone does not get its history by name)
        for i in range(6): put('src/js/core/a.js', '%d\n' % i, 'work %d' % i)
        hel = run(clone('hel'))[2]
        chk(hel == (12, False, 0), 'a whole clone: twelve commits, no real money', hel)
        n = clone('kort', '--depth', '8', '--no-single-branch'); r = run(n)
        chk(r[2] == hel, 'a clone cut inside the release: the same answer as the whole clone', (r[2], r[0].stderr[-200:]))
        n = clone('nett', '--depth', '8', '--no-single-branch'); r = run(n, '--no-fetch')
        chk(r[0].returncode != 0 and not r[1] and 'avkortet historikk' in r[0].stdout and len(r[0].stdout.strip().splitlines()) == 1, 'cut and not allowed to fetch: no answer, and one line says why', (r[0].returncode, r[2], r[0].stdout[-200:]))
        # real money changed and changed back behind the cut: the trees are alike, so only the whole history shows it
        g('checkout', '-q', '--detach', side); put(shop, 'let price = 2;\n', 'price up'); put(shop, 'let price = 1;\n', 'price back')
        for i in range(6): put('src/js/core/b.js', 'x%d\n' % i, 'side again %d' % i)
        side = g('rev-parse', 'HEAD'); g('checkout', '-q', WORK); g('merge', '-q', '--no-ff', '-m', 'merge again', side)
        n = clone('penger', '--depth', '3', '--no-single-branch'); r = run(n)
        chk(r[2] == (20, True, 2), 'real money changed and changed back behind the cut: found, and only those two are marked', (r[2], r[0].stderr[-200:]))
    finally: shutil.rmtree(d, ignore_errors=True)


if __name__ == '__main__':
    sys.exit(main())
