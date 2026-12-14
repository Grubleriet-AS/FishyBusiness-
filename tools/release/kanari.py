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
    kanari.py las --head SHA [--gren G] [--tross]
        the lock, for slipp.yml: exit 0 when a release of SHA may go on, 1 with the reason when not. Locked while a
        canary runs (one at a time), while https://detstorebla.no/kanari.json cannot be read (not a 404: that is «no canary»), and while
        a fix the canary rolled back is in SHA's history without its revert. The revert itself (slipp/kanari-tilbake-*) passes when it
        is exactly that: one commit on main whose tree is the tree before the fix. It asks once and never waits (steg 226).
    kanari.py inn --pr N --modus forst|ko|siste|siste-ko [--main SHA]
        the queue's door, for autofix.yml (steg 226, 11.12.2026; Jonas: the waiting out of the job, one fix at a time, no batching).
        Exit 0: the fix may be released alone now. Exit 3: it stands in the queue (the label `kanari-ko` on its merged pull request,
        with a comment saying why), and the job ends at once. Exit 1 with the reason: neither (the queue cannot be read or written):
        the fix comes with the next release, as before. forst: a fix straight from the gate goes on only when the lock is free and
        nobody is queued before it. ko: a job the queue started goes on only for the oldest queued, with the lock free. siste: asked
        again right before main is moved (the trial takes twenty minutes): the lock must still be free and main where it was (--main);
        siste-ko, for a job from the queue, also that the fix still stands in the queue. In every mode a release under way that the
        lock does not show yet (an unfinished run of «Slipp», or of «Appen på Hetzner» on main) counts as locked.
    kanari.py ut --pr N
        takes the fix out of the queue (the label off). autofix.yml calls it with every final word on a fix.
    kanari.py ko [--dry]
        empties the queue (kanari.yml, every ten minutes, no model, no waiting job): a queued fix a release has taken out meanwhile
        leaves the queue; one started ko.maks_forsok times or queued for ko.maks_timer hours leaves it with one issue `kanari-ko-tak`
        and comes with the next release; and when the lock is free and no release is under way (no unfinished run of «Slipp», of
        «Appen på Hetzner» on main, or of a job from the queue), the oldest one is started: autofix.yml with `ko=<PR>`, which lays it
        on main as it is then, tries the build on /auto/ and starts «Slipp». One at a time, oldest merged first. At night the queue
        goes on as by day (ko.natt `alle`: to all with the emergency brake, as a fix ready at night always went); `vent` holds it to
        the canary's hours. Whatever cannot be read (the queue, the runs, kanari.json), and nothing is started.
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
KO = 'kanari-ko'                                        # the queue: this label on a merged pull request of an automatic fix
KO_TAK = 'kanari-ko-tak'                                # the issue when a fix is taken out of the queue at its cap
KO_STD = {'maks_forsok': 3, 'maks_timer': 24, 'natt': 'alle'}
BOT = 'github-actions[bot]'
FOT = '\n\n---\n_Kanarislippet (tools/release/kanari.py)_'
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


# ---------- the queue (steg 226) ----------

def ko_tall(tall=None):
    """The queue's numbers from tools/server/kanari.json («ko»); what is missing or wrong is the standard's."""
    try: t = (tall if tall is not None else json.load(open(TALL, encoding='utf-8'))).get('ko') or {}
    except Exception: t = {}
    k = dict(KO_STD)
    for x in ('maks_forsok', 'maks_timer'):
        if isinstance(t.get(x), int) and not isinstance(t.get(x), bool) and t[x] > 0: k[x] = t[x]
    if t.get('natt') in ('alle', 'vent'): k['natt'] = t['natt']
    return k


def inn_plan(modus, pr, why, ko, main_da='', main_na=''):
    """('ga' | 'ko' | 'nei', why). why: the lock's answer ('' is free). ko: the queued PR numbers, oldest first, or None when the queue
    cannot be read. Never 'ga' on anything unknown."""
    if ko is None: return 'nei', 'køen (merkelappen %s) lar seg ikke lese' % KO
    if modus == 'forst':
        if why: return 'ko', why
        foran = [n for n in ko if n != pr]
        if foran: return 'ko', '%d retting%s står foran i køen (eldst: #%s): én om gangen, eldste først' % (len(foran), '' if len(foran) == 1 else 'er', foran[0])
        return 'ga', ''
    if modus == 'ko':
        if pr not in ko: return 'nei', 'PR #%s står ikke i køen' % pr
        if why: return 'ko', why
        if ko[0] != pr: return 'ko', '#%s er eldst i køen og går først' % ko[0]
        return 'ga', ''
    if modus in ('siste', 'siste-ko'):
        # (a job from the queue that the emptying took out at the cap meanwhile has had its last word: it does not release after it)
        if modus == 'siste-ko' and pr not in ko: return 'nei', 'PR #%s ble tatt ut av køen mens bygget ble prøvd' % pr
        if why: return 'ko', why
        if not SHA.match(main_da or '') or main_da != main_na: return 'ko', 'main flyttet seg mens bygget ble prøvd (noe annet kom ut), så rettingen må legges på main på nytt'
        return 'ga', ''
    return 'nei', 'ukjent modus %r' % modus


def ko_plan(ko, why, flyr, hour, tall, kt, now):
    """What the emptying does, with nothing done: a list of ('ut' | 'tak' | 'vent' | 'start', pr, why). ko: the queued, oldest first,
    each {'pr', 'ute' (a release has it on main), 'forsok' (times started from the queue), 'lagt' (epoch seconds when queued)}.
    why: the lock's answer; flyr: a release under way ('' when none). At most one start, and only of the oldest that stays.
    The cap on starts is not taken while a release is under way: that may be this fix's own last try, still running."""
    A, rest = [], []
    for e in ko:
        if e.get('ute'): A.append(('ut', e['pr'], 'den kom ut med et slipp mens den sto i kø'))
        elif e.get('forsok', 0) >= kt['maks_forsok'] and not flyr: A.append(('tak', e['pr'], 'den er startet fra køen %d ganger uten å komme ut' % e['forsok']))
        elif now - e.get('lagt', now) > kt['maks_timer'] * 3600: A.append(('tak', e['pr'], 'den har stått i køen i over %d timer' % kt['maks_timer']))
        else: rest.append(e)
    if not rest: return A
    e = rest[0]
    try: fra, til = int(tall['timer_oslo']['fra']), int(tall['timer_oslo']['til'])
    except Exception: fra, til = 0, 23
    if flyr: A.append(('vent', e['pr'], flyr))
    elif why: A.append(('vent', e['pr'], why))
    elif kt['natt'] == 'vent' and not (fra <= hour <= til): A.append(('vent', e['pr'], 'klokka er %02d i Oslo, og køen står til kanariens timer (%02d–%02d)' % (hour, fra, til)))
    else: A.append(('start', e['pr'], 'eldst i køen, forsøk %d av %d' % (e.get('forsok', 0) + 1, kt['maks_forsok'])))
    return A


def epoch(iso):
    try: return datetime.datetime.strptime(iso, '%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=datetime.timezone.utc).timestamp()
    except Exception: return None


def ko_les():
    """The queued pull requests, oldest merged first: [{'pr', 'merket'}]. Raises when GitHub does not answer."""
    L = gh('repos/%s/issues?labels=%s&state=closed&sort=updated&per_page=100' % (REPO, KO))
    if not isinstance(L, list): raise RuntimeError('lista over køen er ikke en liste')
    L = [i for i in L if (i.get('pull_request') or {}).get('merged_at')]
    L.sort(key=lambda i: (i['pull_request']['merged_at'], i['number']))
    return [{'pr': str(i['number']), 'merket': i['pull_request']['merged_at']} for i in L]


def bot_comments(pr):
    return [k for k in gh('repos/%s/issues/%s/comments?per_page=100' % (REPO, pr)) or [] if (k.get('user') or {}).get('login') == BOT]


LAGT = 'Rettingen ligger på testutgaven og står i kø'   # how the queue's own first comment starts (autofix.yml's plan looks for the same)
def lagt_kommentar(k): return (k.get('body') or '').startswith(LAGT) and '<!-- kanari-ko-lagt' in k['body']


def kommenter(nr, text):
    gh('repos/%s/issues/%s/comments' % (REPO, nr), '-f', 'body=' + text + FOT)


def inn(pr, modus, main_da=''):
    """0: go on; 3: queued; 1: neither (the reason on the last line)."""
    git('fetch', '-q', 'origin', 'main', check=False)
    main_na = git('rev-parse', 'origin/main')
    why = las(les(), main_na, 'slipp/auto-%s' % pr)
    # (a release under way that the lock does not show yet: «Slipp» has moved main, or is about to, and the server has not answered.
    # Not the jobs from the queue: this may be one, and while one runs its label keeps the queue non-empty for the others)
    if not why:
        try: why = flyr(fra_ko=False)
        except Exception as e: why = 'kjøringene i GitHub lar seg ikke lese (%s), så det er ukjent om et slipp er underveis' % str(e)[:120]
    try: koen = [e['pr'] for e in ko_les()]
    except Exception as e: print('køen: %s' % e); koen = None
    what, grunn = inn_plan(modus, pr, why, koen, main_da, main_na)
    if what == 'ga': print('kanarilåsen står ikke, og ingen står foran i køen'); return 0
    if what == 'nei': print(grunn); return 1
    try:
        if pr not in koen:
            subprocess.run(['gh', 'api', 'repos/%s/labels' % REPO, '-f', 'name=' + KO, '-f', 'color=1D76DB', '-f', 'description=Automatisk retting i kø bak kanarien (tools/release/kanari.py ko)'], capture_output=True)
            gh('repos/%s/issues/%s/labels' % (REPO, pr), '-f', 'labels[]=' + KO)
        first = not any(lagt_kommentar(k) for k in bot_comments(pr))
        # (the run that has the gate's answer as an artifact is the first one's: a job from the queue reads it from this comment)
        # (and the fingerprint of that answer, when the job has it: the job from the queue reads the answer only when it is that file)
        avtrykk = os.environ.get('SUM', '') if re.fullmatch(r'[0-9a-f]{64}', os.environ.get('SUM', '')) else ''
        merke = (' <!-- kanari-ko-lagt run=%s%s -->' % (re.sub(r'\D', '', os.environ.get('GITHUB_RUN_ID', '')), ' sum=' + avtrykk if avtrykk else '')) if first else ''
        kommenter(pr, (LAGT + ' for å slippes alene til detstorebla.no: %s. Køen tømmes av seg selv, hvert tiende minutt, eldste først og én om gangen (workflowen «Kanari»); '
                       'kommer et vanlig slipp først, går den med det.%s' if first else 'Rettingen står fortsatt i køen: %s.%s') % (grunn, merke))
    except Exception as e:
        print('rettingen lot seg ikke legge i køen (%s)' % str(e)[:200]); return 1
    print('i kø: %s' % grunn); return 3


def ut(pr):
    p = subprocess.run(['gh', 'api', '-X', 'DELETE', 'repos/%s/issues/%s/labels/%s' % (REPO, pr, KO)], capture_output=True, text=True)
    print('PR #%s er ute av køen' % pr if p.returncode == 0 else 'PR #%s sto ikke i køen' % pr)
    return 0


def flyr(fra_ko=True):
    """'' when no release is under way, else what is. Raises when GitHub does not answer."""
    for wf, q, navn in (('slipp.yml', '', '«Slipp»'), ('deploy.yml', '&branch=main', '«Appen på Hetzner» på main'), ('autofix.yml', '&event=workflow_dispatch', 'en retting startet fra køen'))[:3 if fra_ko else 2]:
        d = gh('repos/%s/actions/workflows/%s/runs?per_page=20%s' % (REPO, wf, q))
        for r in (d or {}).get('workflow_runs') or []:
            if r.get('status') != 'completed': return '%s går nå (kjøring %s)' % (navn, r.get('id'))
    return ''


def ko(do):
    try: L = ko_les()
    except Exception as e: print('ingenting: køen lar seg ikke lese (%s)' % str(e)[:200]); return 0
    if not L: print('køen er tom'); return 0
    kt = ko_tall(); now = time.time()
    try:
        try: tall = json.load(open(TALL, encoding='utf-8'))
        except Exception: tall = {}
        git('fetch', '-q', 'origin', 'main'); main = git('rev-parse', 'origin/main')
        for e in L:
            # (what cannot be read for one fix leaves it queued with the time of its merge, so the cap on hours still ends it)
            e.update(forsok=0, lagt=epoch(e['merket']) or now, ute=False)
            try:
                c = bot_comments(e['pr'])
                e['forsok'] = sum(1 for k in c if '<!-- kanari-ko-start -->' in (k.get('body') or ''))
                e['lagt'] = next((t for t in (epoch(k.get('created_at')) for k in c if lagt_kommentar(k)) if t), None) or e['lagt']
                sha = (gh('repos/%s/pulls/%s' % (REPO, e['pr'])) or {}).get('merge_commit_sha') or ''
                if SHA.match(sha) and subprocess.run(['git', 'cat-file', '-e', sha + '^{commit}'], capture_output=True).returncode: git('fetch', '-q', 'origin', sha, check=False)
                e['ute'] = bool(SHA.match(sha)) and within(sha, main)
            except Exception as x: print('PR #%s lar seg ikke lese helt (%s)' % (e['pr'], str(x)[:200]))
        why = las(les(), main, 'slipp/auto-%s' % L[0]['pr'])
        try: fl = flyr()
        except Exception as x: fl = 'kjøringene i GitHub lar seg ikke lese (%s), så det er ukjent om et slipp er underveis' % str(x)[:120]
        A = ko_plan(L, why, fl, oslo_hour(), tall, kt, now)
    except Exception as e: print('ingenting: %s' % str(e)[:300]); return 0
    for what, pr, grunn in A:
        print('%s #%s: %s' % (what, pr, grunn))
        if not do or what == 'vent': continue
        try:
            if what == 'ut':
                kommenter(pr, 'Rettingen er tatt ut av køen: %s.' % grunn); ut(pr)
            elif what == 'tak':
                subprocess.run(['gh', 'api', 'repos/%s/labels' % REPO, '-f', 'name=' + KO_TAK, '-f', 'color=D93F0B', '-f', 'description=En automatisk retting ble tatt ut av kanarikøen uten å komme ut'], capture_output=True)
                marker = 'kanari-ko-tak:%s' % pr
                if not any(marker in (i.get('body') or '') for i in gh('repos/%s/issues?labels=%s&state=open&per_page=100' % (REPO, KO_TAK)) or []):
                    gh('repos/%s/issues' % REPO, '-f', 'title=Rettingen i PR #%s ble tatt ut av kanarikøen uten å komme ut' % pr, '-f', 'labels[]=' + KO_TAK, '-f',
                       'body=Rettingen i #%s sto i kø for å slippes alene bak kanarien (steg 226), og ble tatt ut: %s. Den ligger på arbeidsgrenen og kommer til detstorebla.no med neste vanlige slipp.\n\n'
                       '- Skjer det ofte, er køen for lang for takten (tallene: `ko` i `tools/server/kanari.json`), eller noe stopper jobbene fra køen (kommentarene på PR-en).\n\n%s%s' % (pr, grunn, marker, FOT))
                kommenter(pr, 'Rettingen er tatt ut av køen: %s. Den kommer til detstorebla.no med neste slipp.' % grunn); ut(pr)
            elif what == 'start':
                # (the try is counted before the start, so a start that fails every time ends at the cap, not in a loop)
                kommenter(pr, 'Kanarien er avgjort, og rettingen er eldst i køen: den legges på main og prøves nå (%s). <!-- kanari-ko-start -->' % grunn)
                p = subprocess.run(['gh', 'workflow', 'run', 'autofix.yml', '--ref', WORK, '-f', 'ko=' + pr], capture_output=True, text=True)
                print('startet fra køen: #%s' % pr if p.returncode == 0 else 'lot seg ikke starte: %s' % (p.stderr or p.stdout).strip()[:300])
        except Exception as e: print('feilet for #%s: %s' % (pr, str(e)[:300]))
    return 0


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

def steg(yml, navn):
    """The script of the step `navn` in a workflow's text, as the runner gets it."""
    L = yml.split('\n'); i = next(n for n, l in enumerate(L) if l.strip() in ('- name: ' + navn, "- name: '%s'" % navn))   # (a name with a colon stands in quotes)
    j = next(n for n in range(i, len(L)) if L[n].strip() == 'run: |'); ind = len(L[j]) - len(L[j].lstrip()) + 2
    out = []
    for l in L[j + 1:]:
        if l.strip() and len(l) - len(l.lstrip()) < ind: break
        out.append(l[ind:])
    return '\n'.join(out) + '\n'


# (STUB_NAVN: the tests the release job's own decision names, read from gate-main.json; STUB_KJORT: the tests «mot-main» says it ran
# on the build, mm/names. Both «boottest» when not given)
STUBS = {  # what the release step calls, as commands that only write down that they were called
    'gh': 'if [ "$1 $2" = "pr view" ]; then echo %s; fi' % ('f' * 40),
    # (git -C <folder>: the release job keeps main and the fix in a folder of its own, steg 231)
    'git': 'if [ "$1" = -C ]; then shift 2; fi; case "$1" in rev-parse) echo %s;; cherry-pick) echo plukket;; esac' % ('e' * 40),
    'python3': 'case "$*" in *"kanari.py inn"*"--modus siste"*) echo grunnen; exit ${STUB_SISTE:-0};; *"kanari.py inn"*) echo grunnen; exit ${STUB_INN:-0};; "-c "*|"-I -c "*) echo ${STUB_NAVN:-boottest};; *"gate.py --bevis-pa-bygg"*) echo "${STUB_KJORT-boottest}" > "$RUNNER_TEMP/mm/names"; echo "2 OK, 0 FEIL";; *tests/run.py*) echo "2 OK, 0 FEIL";; *"gate.py --les gate-main.json"*) echo "KODE 0";; esac',
    # (node: the build; it leaves the app's version file, as build.mjs does, which the release job asks for before it uploads)
    'curl': 'echo 404',   # (no emergency brake: the file is not there)
     'pip': '', 'node': 'mkdir -p dist-pwa; echo "{}" > dist-pwa/version.json', 'rsync': '', 'install': '', 'ssh': ''}


SLIPPSTEG = ('Slipper rettingen til spillerne: køen', 'Rettingen alene på main: bygget og testene', 'Slipper rettingen til spillerne')


def kjor_steg(scripts, d, n, **env):
    """Runs the release of a fix alone in a directory of its own with the stubs first on the path: (exit code, the calls in order).
    scripts: the three steps it is made of since steg 231, each in a job of its own in autofix.yml (SLIPPSTEG: the queue's door in
    «utfall», the build and the tests in «mot-main», the release in «slipp»), run one after the other as the workflow does: the
    next ones only when the door wrote videre=true, with the door's outputs as their environment (SLIPP_SHA, MAIN), and with the
    files of the one before in place (the workflow carries them as artifacts)."""
    import shutil
    w = os.path.join(d, 'w%d' % n); bin_ = os.path.join(w, 'bin'); os.makedirs(bin_); os.makedirs(os.path.join(w, 'home', '.ssh')); os.makedirs(os.path.join(w, 'porten', 'tools', 'release'))
    for f in ('patchplukk.py', 'autosak.py') + (() if env.pop('UTEN_KANARI_PY', '') else ('kanari.py',)): open(os.path.join(w, 'porten', 'tools', 'release', f), 'w').close()
    for k, body in STUBS.items():
        f = os.path.join(bin_, k); open(f, 'w').write('#!/bin/sh\necho "%s $*" >> "$TRACE"\n%s\n' % (k, body)); os.chmod(f, 0o755)
    e = dict(os.environ, PATH=bin_ + os.pathsep + os.environ.get('PATH', ''), HOME=os.path.join(w, 'home'), TRACE=os.path.join(w, 'trace'), PR='600', BASE=WORK, GH_TOKEN='x',
             DEPLOY_HOST='h', DEPLOY_KEY='k', DEPLOY_KNOWN_HOSTS='k', GITHUB_SERVER_URL='https://x', GITHUB_REPOSITORY='x/y', GITHUB_RUN_ID='1', RUNNER_TEMP=w, PLAN_TRE='e' * 40, TRE='e' * 40, **dict({'KANARI': '', 'KO': ''}, **env))
    # (the gate's answer, in the folder the jobs unpack it into, and its fingerprint as the job «gate» gives it)
    import hashlib
    os.makedirs(os.path.join(w, 'svar')); os.makedirs(os.path.join(w, 'tre')); open(os.path.join(w, 'svar', 'gate.json'), 'w').write('{}'); e['SUM'] = hashlib.sha256(b'{}').hexdigest()
    e['GITHUB_OUTPUT'] = os.path.join(w, 'output'); rc = 0
    for i, script in enumerate(scripts):
        open(os.path.join(w, 's%d.sh' % i), 'w').write(script)
        rc = subprocess.run([shutil.which('bash') or 'bash', '-e', 's%d.sh' % i], cwd=w, env=e, capture_output=True, text=True).returncode
        ut = dict(l.split('=', 1) for l in open(e['GITHUB_OUTPUT']).read().splitlines() if '=' in l) if os.path.exists(e['GITHUB_OUTPUT']) else {}
        if rc or ut.get('videre') != 'true': break
        e.update({k.upper(): v for k, v in ut.items()})
    # (the directory and the clock taken out, so two runs can be compared line for line)
    t = [re.sub(r'\?t=\d+', '?t=N', l.replace(w, '.')) for l in open(e['TRACE']).read().splitlines()] if os.path.exists(e['TRACE']) else []
    return rc, t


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
    # ---- the queue (steg 226) ----
    eq('køens tall', (ko_tall({'ko': {'maks_forsok': 5, 'maks_timer': 12, 'natt': 'vent'}}), ko_tall({}), ko_tall({'ko': {'maks_forsok': 0, 'maks_timer': 'x', 'natt': 'slipp'}})),
       ({'maks_forsok': 5, 'maks_timer': 12, 'natt': 'vent'}, KO_STD, KO_STD))
    eq('køens tall i fila', ko_tall(), {'maks_forsok': 3, 'maks_timer': 24, 'natt': 'alle'})
    M1, M2 = 'a' * 40, 'b' * 40
    # the door: never on while anything is locked, queued before it or unknown
    eq('inn: fritt og tom kø', inn_plan('forst', '600', '', []), ('ga', ''))
    eq('inn: en kanari går -> kø', inn_plan('forst', '600', 'en kanari går', [])[0], 'ko')
    eq('inn: noen står foran -> kø', inn_plan('forst', '600', '', ['598'])[0], 'ko')
    eq('inn: bare den selv i køen', inn_plan('forst', '600', '', ['600'])[0], 'ga')
    eq('inn: køen kan ikke leses -> neste slipp, i alle modi', [inn_plan(m, '600', '', None, M1, M1)[0] for m in ('forst', 'ko', 'siste')], ['nei'] * 3)
    eq('fra køen: eldst og fritt', inn_plan('ko', '600', '', ['600', '601']), ('ga', ''))
    eq('fra køen: ikke eldst', inn_plan('ko', '601', '', ['600', '601'])[0], 'ko')
    eq('fra køen: låst', inn_plan('ko', '600', 'en kanari går', ['600'])[0], 'ko')
    eq('fra køen: står ikke i køen', inn_plan('ko', '600', '', ['601'])[0], 'nei')
    eq('til slutt: fritt og main der den var', inn_plan('siste', '600', '', [], M1, M1), ('ga', ''))
    eq('til slutt: en kanari startet imens', inn_plan('siste', '600', 'en kanari går', [], M1, M1)[0], 'ko')
    eq('til slutt: main flyttet seg', inn_plan('siste', '600', '', [], M1, M2)[0], 'ko')
    eq('til slutt: uten main fra før', inn_plan('siste', '600', '', [], '', M1)[0], 'ko')
    eq('til slutt fra køen: tatt ut ved taket imens', (inn_plan('siste-ko', '600', '', [], M1, M1)[0], inn_plan('siste-ko', '600', '', ['600'], M1, M1)[0], inn_plan('siste-ko', '600', '', ['600'], M1, M2)[0]), ('nei', 'ga', 'ko'))
    eq('ukjent modus', inn_plan('tull', '600', '', [])[0], 'nei')
    # the emptying: one at a time, oldest first; out when a release took it, at the cap; nothing while locked or under way
    KT = dict(KO_STD); NOW = 1000000.0
    E = lambda pr, **kw: dict({'pr': pr, 'ute': False, 'forsok': 0, 'lagt': NOW - 600}, **kw)
    kp = lambda ko, why='', fl='', hour=14, kt=KT: [(a, n) for a, n, _ in ko_plan(ko, why, fl, hour, T, kt, NOW)]
    eq('køen: eldste startes, bare én', kp([E('600'), E('601'), E('602')]), [('start', '600')])
    eq('køen: en kanari går -> venter', kp([E('600'), E('601')], why='en kanari går'), [('vent', '600')])
    eq('køen: et slipp er underveis -> venter', kp([E('600')], fl='«Slipp» går nå'), [('vent', '600')])
    eq('køen: et slipp tok den', kp([E('600', ute=True), E('601')]), [('ut', '600'), ('start', '601')])
    eq('køen: nattslippet tok alle', kp([E('600', ute=True), E('601', ute=True)]), [('ut', '600'), ('ut', '601')])
    eq('køen: taket på forsøk', kp([E('600', forsok=3), E('601')]), [('tak', '600'), ('start', '601')])
    eq('køen: to forsøk er under taket', kp([E('600', forsok=2)]), [('start', '600')])
    eq('køen: taket på tid', kp([E('600', lagt=NOW - 25 * 3600)]), [('tak', '600')])
    eq('køen: taket tas også mens kanarien går', kp([E('600', forsok=3), E('601')], why='en kanari går'), [('tak', '600'), ('vent', '601')])
    eq('køen: taket på forsøk tas ikke mens et slipp er underveis (det kan være rettingens eget)', kp([E('600', forsok=3), E('601')], fl='en retting startet fra køen går nå'), [('vent', '600')])
    eq('køen: taket på tid tas uansett', kp([E('600', lagt=NOW - 25 * 3600), E('601')], fl='«Slipp» går nå'), [('tak', '600'), ('vent', '601')])
    eq('køen: natta, «alle»', kp([E('600')], hour=2), [('start', '600')])
    eq('køen: natta, «vent»', (kp([E('600')], hour=2, kt=dict(KT, natt='vent')), kp([E('600')], hour=23, kt=dict(KT, natt='vent')), kp([E('600')], hour=7, kt=dict(KT, natt='vent'))),
       ([('vent', '600')], [('vent', '600')], [('start', '600')]))
    eq('køen: tom', kp([]), [])
    # the workflows: no job waits for a canary, and with the switch off the release step does what it did
    wf = lambda f: open(os.path.join(ROOT, '.github', 'workflows', f), encoding='utf-8').read()
    AF = wf('autofix.yml')
    eq('ingen workflow venter på en kanari (--vent)', [f for f in ('autofix.yml', 'slipp.yml', 'kanari.yml', 'deploy.yml') if '--vent' in wf(f)], [])
    eq('tidsgrensen på utfall', re.search(r'\n  utfall:\n(?:.*\n)*?    timeout-minutes: (\d+)', AF).group(1), '180')
    eq('«Kanari» tømmer køen', 'kanari.py ko ' in wf('kanari.yml'), True)
    # a job from the queue runs the release step only: every other step that reads the gate's answer says so (the gate is skipped then)
    U = AF[AF.index('\n  utfall:\n'):]
    eq('stegene i utfall som leser portens svar, nevner køen', [l.strip() for l in U.split('\n') if l.strip().startswith('if: ') and 'needs.gate.outputs.code' in l and 'needs.plan.outputs.ko' not in l], [])
    # the glue, with GitHub and the server played: the door holds the lock, a release under way and the queue; the emptying starts one
    real = {k: globals()[k] for k in ('les', 'ko_les', 'flyr', 'gh', 'git', 'kommenter', 'bot_comments', 'within', 'oslo_hour')}; run0 = subprocess.run
    class R: returncode = 0; stdout = ''; stderr = ''
    try:
        calls = []; W = {'st': 'ingen', 'ko': [], 'fl': '', 'kom': []}
        globals().update(les=lambda *a, **k: W['st'], ko_les=lambda: [dict(e) for e in W['ko']], kommenter=lambda n, t: calls.append('kommentar %s' % n), bot_comments=lambda pr: W['kom'],
                         git=lambda *a, **k: M1, within=lambda *a, **k: False, oslo_hour=lambda *a: 14, gh=lambda *a: calls.append('gh ' + ' '.join(a)) or {})
        def fl(fra_ko=True):
            if isinstance(W['fl'], Exception): raise W['fl']
            return W['fl']
        globals()['flyr'] = fl
        subprocess.run = lambda cmd, **k: calls.append(' '.join(cmd)) or R()
        import io, contextlib
        def stille(f, *x):
            with contextlib.redirect_stdout(io.StringIO()): return f(*x)
        def door(modus='forst', **w): W.update(dict({'st': 'ingen', 'ko': [], 'fl': ''}, **w)); del calls[:]; return stille(inn, '600', modus, M1), any('labels[]=' + KO in c for c in calls), any(c.startswith('kommentar') for c in calls)
        eq('døra: fritt', door(), (0, False, False))
        eq('døra: en kanari går -> merkelapp og kommentar', door(st={'status': 'gar', 'v': 'x', 'andel': 50}), (3, True, True))
        eq('døra: kanari.json svarer ikke -> kø', door(st='ukjent'), (3, True, True))
        eq('døra: «Slipp» er underveis -> kø', door(fl='«Slipp» går nå'), (3, True, True))
        eq('døra: kjøringene kan ikke leses -> kø', door(fl=RuntimeError('x')), (3, True, True))
        eq('døra: til slutt, «Slipp» er underveis -> kø', door('siste', fl='«Slipp» går nå')[0], 3)
        eq('døra: noen foran -> kø', door(ko=[{'pr': '598', 'merket': '2026-12-11T10:00:00Z'}]), (3, True, True))
        # (times from the clock, not written dates: the queue's 24 hours made this check red by itself from 12.12.2026 10:00 UTC)
        MRK = lambda m: (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(minutes=m)).strftime('%Y-%m-%dT%H:%M:%SZ')
        Q = [{'pr': '600', 'merket': MRK(65)}, {'pr': '601', 'merket': MRK(60)}]
        def tom(**w): W.update(dict({'st': 'ingen', 'ko': Q, 'fl': ''}, **w)); del calls[:]; stille(ko, True); return [c for c in calls if 'workflow run' in c]
        eq('tømmingen: fritt -> den eldste startes, bare den', tom(), ['gh workflow run autofix.yml --ref %s -f ko=600' % WORK])
        eq('tømmingen: en kanari går, ukjent, underveis, kjøringene kan ikke leses -> ingenting startes',
           (tom(st={'status': 'gar', 'v': 'x', 'andel': 50}), tom(st='ukjent'), tom(fl='«Slipp» går nå'), tom(fl=RuntimeError('x'))), ([], [], [], []))
    finally:
        globals().update(real); subprocess.run = run0
    script = [steg(AF, navn) for navn in SLIPPSTEG]
    d = tempfile.mkdtemp(prefix='kanari-steg-')
    try:
        n = [0]
        def run(**env): n[0] += 1; return kjor_steg(script, d, n[0], **env)
        kan = lambda t: [l for l in t if 'kanari.py' in l]
        has = lambda t, x: any(x in l for l in t)
        rc, av = run()
        eq('av: rettingen slippes', (rc, av[-3:-1]), (0, ['git -C tre push -f origin slipp/auto-600', 'gh workflow run slipp.yml --ref %s -f gren=slipp/auto-600 -f migreringer=ingen' % WORK]))
        eq('av: ingenting av kanarien kjøres', kan(av), [])
        eq('av, skrevet «off», og på uten kanari.py: samme vei', (run(KANARI='off')[1] == av, run(KANARI='on', UTEN_KANARI_PY='1')[1] == av), (True, True))
        rc, pa = run(KANARI=' On ')
        eq('på og fritt: spør to ganger og tar den ut av køen til slutt', [l.split('kanari.py ')[1] for l in kan(pa)], ['inn --pr 600 --modus forst', 'inn --pr 600 --modus siste --main ' + 'e' * 40, 'ut --pr 600'])
        rest = [l for l in pa if 'kanari.py' not in l]   # (main's commit is read by the door whatever the switch says, since steg 231)
        eq('på og fritt: ellers samme vei som av', (rc, rest), (0, av))
        rc, t = run(KANARI='on', STUB_INN='3')
        eq('på, en kanari går: i kø, og jobben slutter uten å plukke, bygge eller slippe', (rc, len(kan(t)), [x for x in ('pamain.py', 'node', 'rsync', 'git push', 'workflow run', 'pr comment') if has(t, x)]), (0, 1, []))
        rc, t = run(KANARI='on', STUB_INN='1')
        eq('på, køen kan ikke leses: «neste slipp» som før', (rc, has(t, 'gh pr comment'), has(t, 'kanari.py ut'), [x for x in ('pamain.py', 'git push', 'workflow run') if has(t, x)]), (0, True, True, []))
        rc, t = run(KANARI='on', STUB_SISTE='3')
        eq('på, en kanari startet mens bygget ble prøvd: i kø, main flyttes ikke', (rc, has(t, 'rsync'), [x for x in ('git push', 'workflow run', 'pr comment') if has(t, x)]), (0, True, []))
        rc, t = run(KANARI='on', KO='true')
        eq('fra køen: spør som den eldste i køen, og slipper', ([l.split('kanari.py ')[1] for l in kan(t) if ' inn ' in l], has(t, 'workflow run slipp.yml')), (['inn --pr 600 --modus ko', 'inn --pr 600 --modus siste-ko --main ' + 'e' * 40], True))
        # round 12 of the check: every test the release job's own decision names must be among those that ran on the build
        ute = lambda t: [x for x in ('rsync', 'git -C tre push', 'workflow run slipp.yml') if has(t, x)]
        NV = 'boottest ny3dprove'
        rc, t = run(STUB_NAVN=NV, STUB_KJORT=NV)
        eq('navnene: beviset avgjørelsen navngir, ble kjørt på bygget -> opplasting, push og «Slipp»', (rc, ute(t)), (0, ['rsync', 'git -C tre push', 'workflow run slipp.yml']))
        for hva, kj in (('bare oppstartstesten ble kjørt der', 'boottest'), ('andre navn som ligner (ny3dprove2, xny3dprove)', 'boottest ny3dprove2 xny3dprove'), ('ingen navn', '')):
            rc, t = run(STUB_NAVN=NV, STUB_KJORT=kj)
            eq('navnene: %s -> ingen opplasting, ingen push, ingen «Slipp», og en kommentar' % hva, (rc, ute(t), has(t, 'gh pr comment')), (0, [], True))
        # ... and seen red against a fault made on purpose: with the line of the check taken out of the step, the fix whose proof
        # never ran on the build goes all the way out
        linje = [l for l in script[2].split('\n') if 'for n in $names; do case "$kjort"' in l]
        uten = [script[0], script[1], script[2].replace(linje[0] + '\n', '') if len(linje) == 1 else script[2]]
        n[0] += 1; rc, t = kjor_steg(uten, d, n[0], STUB_NAVN=NV, STUB_KJORT='boottest')
        eq('navnesjekken er det som stopper: uten linja går rettingen ut', (len(linje), ute(t)), (1, ['rsync', 'git -C tre push', 'workflow run slipp.yml']))
        rc, t = run(KO='true')
        eq('fra køen med bryteren av: ingenting slippes', (rc, [x for x in ('pamain.py', 'git push', 'workflow run') if has(t, x)]), (0, []))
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
    s.add_argument('--tross', action='store_true')
    s = sub.add_parser('inn'); s.add_argument('--pr', required=True); s.add_argument('--modus', required=True, choices=('forst', 'ko', 'siste', 'siste-ko')); s.add_argument('--main', default='')
    s = sub.add_parser('ut'); s.add_argument('--pr', required=True)
    s = sub.add_parser('ko'); s.add_argument('--dry', action='store_true')
    s = sub.add_parser('tilbake'); s.add_argument('--dry', action='store_true')
    s = sub.add_parser('dagslinje'); s.add_argument('--timer', type=int, default=24)
    a = ap.parse_args()
    if a.cmd == 'sporsmal':
        grener = open(a.grener).read() if a.grener and os.path.exists(a.grener) else ''
        q, why = sporsmal(a.id, a.versjon, a.commit, a.kanari, a.andre_veien == '1', grener, a.time)
        print('kanari: %s' % (why or 'ja, %s %% i %s–%s min' % (q['kanari']['andel'], q['kanari']['min_minutter'], q['kanari']['maks_minutter'])), file=sys.stderr)
        print(json.dumps(q)); return 0
    if a.cmd == 'las':
        # (asked once: before steg 226 --vent waited here, inside a paid job that holds the deploy keys, for up to 170 minutes)
        why = las(les(), git('rev-parse', a.head), a.gren, a.main)
        if why and a.tross and not a.gren.startswith('slipp/kanari-tilbake-'): print('Kanarilåsen står (%s), men slippet er startet med «tross»: det går.' % why); return 0
        print(why or 'kanarilåsen står ikke'); return 1 if why else 0
    if a.cmd in ('inn', 'ut') and not re.match(r'^[0-9]{1,9}$', a.pr): print('--pr må være et tall'); return 1
    if a.cmd == 'inn': return inn(a.pr, a.modus, a.main)
    if a.cmd == 'ut': return ut(a.pr)
    if a.cmd == 'ko': return ko(not a.dry)
    if a.cmd == 'tilbake': return tilbake(not a.dry)
    if a.cmd == 'dagslinje': return dagslinje(a.timer)


if __name__ == '__main__':
    sys.exit(main())
