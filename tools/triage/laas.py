#!/usr/bin/env python3
"""One lock for everything that writes code: the branch auto/kjorer (live-drift fase 2, 18.11.2026).

Jonas 18.11.2026: «Bytt ut gamle låser med én felles lås (auto/kjorer) slik at ingenting skriver kode parallelt.» Before, the feedback
routine had fb/kjorer and the work routine plan/kjorer, so the two could work on the working branch at the same time.

The lock is a branch on GitHub that is never deleted: each take and give lays a commit on top of the last one (an empty tree change,
`git commit-tree`), and the newest message says «kjører <time UTC> <who> <what>» or «ledig <time UTC>». A push that is not a fast-forward
means someone else took it in the same moment. A lock that has not been renewed for STALE_H hours counts as left (the run stopped).

    python3 tools/triage/laas.py ta <hvem> <hva>      takes it: exits 0 when taken, 1 when another run holds it (prints who)
    python3 tools/triage/laas.py forny <hvem> <hva>   renews it (on each commit, and at least every other hour)
    python3 tools/triage/laas.py gi [utfall [mer…]]   gives it back (the last thing a run does, also when it fails). After an Opus agent
                                                      the outcome goes with it (G1, 11.12.2026): `pr`, `sak` (an issue trenger-jonas),
                                                      `rettet` (already fixed: klynge.py --rettet writes it), `onske` (not a fault:
                                                      klynge.py --ikke-feil), `laas <middels|hoy> <files…>` (the PR lock was shut for
                                                      the fix) or `ingen` (no agent was started). klynge.py reads them: the cap, the
                                                      quarantine and «prøvd»
    python3 tools/triage/laas.py status               prints who holds it, or «ledig»
    python3 tools/triage/laas.py teller [--timer 24]   how many Opus agents Driften started in the last hours: each take for a fix or a
                                                      queue step (not a renewal, not the release) that had an outcome or held the lock
                                                      MIN_RUN_S or more, the count the Opus cap reads (OPUS_TAK in klynge.py; 40 from
                                                      11.12.2026). A take given back within two minutes with no outcome started no agent
    python3 tools/triage/laas.py historikk [--timer 24]  each take in the last hours: when, for what, how long, the outcome
    python3 tools/triage/laas.py --selftest           the checks of this file, on a repository of its own in a temporary folder

`--remote` names another remote than origin (the self-test uses that).
"""
import argparse, datetime, os, shutil, subprocess, sys, tempfile, time

BRANCH = 'auto/kjorer'
WORK = 'ccr-5e1ba2f4-pusvyd'
STALE_H = 3
MIN_RUN_S = 120       # a take given back sooner than this with no outcome started no Opus agent (10.–11.12.2026: #989 was taken and
                      # given back after 13, 17 and 22 seconds, and each of them counted against the cap)
UTFALL = ('pr', 'sak', 'rettet', 'onske', 'laas', 'ingen')   # what a take ended in; 'ingen': no agent was started


def git(cwd, *a, check=False):
    p = subprocess.run(['git'] + list(a), cwd=cwd, capture_output=True, text=True)
    if check and p.returncode: raise RuntimeError('git %s: %s' % (' '.join(a[:3]), p.stderr.strip()[:300]))
    return p


def head(cwd, remote):
    """(sha, unix time, message) of the lock's newest commit, or None when the branch does not exist yet."""
    if git(cwd, 'fetch', '-q', remote, '+refs/heads/%s:refs/laas/%s' % (BRANCH, BRANCH)).returncode: return None
    out = git(cwd, 'log', '-1', '--format=%H %ct %s', 'refs/laas/' + BRANCH).stdout.strip()
    if not out: return None
    sha, t, msg = out.split(' ', 2)
    return sha, int(t), msg


def busy(h, now=None):
    """The holder's message when the lock is held and fresh, else ''."""
    if not h: return ''
    now = now or time.time()
    return h[2] if h[2].startswith('kjører') and now - h[1] < STALE_H * 3600 else ''


def put(cwd, remote, parent, msg, when=None):
    """when: the commit's unix time (the self-tests lay a history with times of their own; a real run never gives it)."""
    if parent is None:
        if git(cwd, 'fetch', '-q', remote, '+refs/heads/%s:refs/laas/base' % WORK).returncode: raise RuntimeError('fant ikke %s på %s' % (WORK, remote))
        parent = git(cwd, 'rev-parse', 'refs/laas/base', check=True).stdout.strip()
    tree = git(cwd, 'rev-parse', parent + '^{tree}', check=True).stdout.strip()
    a = ['git', '-c', 'user.name=auto-laas', '-c', 'user.email=auto-laas@detstorebla.no', 'commit-tree', tree, '-p', parent, '-m', msg]
    env = dict(os.environ, GIT_AUTHOR_DATE='%d +0000' % when, GIT_COMMITTER_DATE='%d +0000' % when) if when else None
    c = subprocess.run(a, cwd=cwd, capture_output=True, text=True, env=env)
    if c.returncode: raise RuntimeError('git commit-tree: %s' % c.stderr.strip()[:300])
    sha = c.stdout.strip()
    return git(cwd, 'push', '-q', remote, '%s:refs/heads/%s' % (sha, BRANCH)).returncode == 0   # never forced: a race fails here


def stamp(when=None):
    return (datetime.datetime.fromtimestamp(when, datetime.timezone.utc) if when else datetime.datetime.now(datetime.timezone.utc)).strftime('%Y-%m-%dT%H:%M:%SZ')


def take(cwd, remote, who, what, renew=False, when=None):
    h = head(cwd, remote)
    b = busy(h, when)
    if b and not (renew and who in b.split()):
        return False, b
    took_over = bool(h and h[2].startswith('kjører') and not b)
    ok = put(cwd, remote, h[0] if h else None, 'kjører %s %s %s' % (stamp(when), who, what), when)
    if not ok: return False, 'en annen tok låsen samtidig'
    return True, ('tok over etter en kjøring som stoppet: ' + h[2]) if took_over else ''


def give(cwd, remote, outcome='', when=None):
    """outcome: «<one of UTFALL> [more]», what the take ended in (after an Opus agent); '' for a plain release."""
    for _ in range(3):
        h = head(cwd, remote)
        if put(cwd, remote, h[0] if h else None, 'ledig %s%s' % (stamp(when), (' utfall ' + ' '.join(outcome.split())) if outcome else ''), when): return True
        time.sleep(2)
    return False


def parse(rows, now):
    """The takes in the lock's messages, oldest first: [{t, hvem, hva, slutt, sek, utfall, rest}]. rows: [(unix time, message)], oldest
    first. A «kjører» by the same holder for the same thing right after is a renewal of the same take. The take ends at the next «ledig»
    or the next take; an outcome («ledig <time> utfall <code> …») belongs to the newest take, also when a plain «ledig» came between."""
    out = []; cur = None                                               # cur: the take that still holds the lock
    for t, msg in rows:
        p = msg.split()
        if len(p) >= 4 and p[0] == 'kjører':
            if cur and (cur['hvem'], cur['hva']) == (p[2], ' '.join(p[3:])): continue
            if cur: cur['slutt'] = t
            cur = {'t': t, 'hvem': p[2], 'hva': ' '.join(p[3:]), 'slutt': None, 'utfall': '', 'rest': []}; out.append(cur)
        elif p and p[0] == 'ledig':
            if cur: cur['slutt'] = t
            cur = None
            if len(p) >= 4 and p[2] == 'utfall' and p[3] in UTFALL and out and not out[-1]['utfall']: out[-1]['utfall'] = p[3]; out[-1]['rest'] = p[4:]
    for r in out: r['sek'] = (r['slutt'] if r['slutt'] is not None else now) - r['t']
    return out


def runs(cwd, remote, hours=24, now=None, *, snapshot=None):
    """parse() of the lock's history in the last hours ([] when the branch does not exist yet)."""
    # FS8 counts on the exact lock parent it will push on. A second fetch failure must not look like zero agents.
    if snapshot is None:
        if not head(cwd, remote): return []
        snapshot = 'refs/laas/' + BRANCH
    now = now or time.time()
    out = git(cwd, 'log', '--format=%ct\x01%s', '--since=%d' % int(now - hours * 3600), snapshot, check=True).stdout.strip().split('\n')
    return parse([(int(l.split('\x01', 1)[0]), l.split('\x01', 1)[1]) for l in reversed(out) if '\x01' in l], now)


def started(r):
    """True when the take started an Opus agent: it has an outcome (other than 'ingen'), it still holds the lock, or it held it for
    MIN_RUN_S or more. A take given back sooner with no outcome is the coordinator stepping past it."""
    if r.get('utfall'): return r['utfall'] != 'ingen'
    # FS8 claims once at launch, including a short, interrupted repair.
    if r.get('hva', '').startswith('fs8 '): return True
    return r.get('slutt') is None or r.get('sek', 0) >= MIN_RUN_S


def takes(cwd, remote, hours=24, now=None, who=('driften', 'feilretting'), kind=None, *, snapshot=None):
    """The Opus agents started in the last hours: a take (not a renewal) by one of `who`, for something else than the release («slipp»)
    or the emergency brake, that started an agent (started()). kind 'steg' counts only the queue steps («steg <N>»), 'retting' only the
    rest (the fixes); None both. Before 11.12.2026 every take counted, also one given back after 13 seconds."""
    n = 0
    for r in runs(cwd, remote, hours, now, snapshot=snapshot):
        k = r['hva'].split()[0] if r['hva'] else ''
        if r['hvem'] not in who or k in ('slipp', 'nodbrems'): continue   # (no Opus in those)
        if kind == 'steg' and k != 'steg' or kind == 'retting' and k == 'steg': continue
        n += started(r)
    return n


def last_what(cwd, remote, hours=72, now=None, who=('driften', 'feilretting')):
    """What the newest take for an Opus fix was for («klynge:<id>» or «#N»), in the last hours; '' when none. Not the release, the
    emergency brake or a queue step. tools/triage/klynge.py reads it to give the players' reports every other run (28.11.2026)."""
    if not head(cwd, remote): return ''
    now = now or time.time()
    out = git(cwd, 'log', '--format=%s', '--since=%d' % int(now - hours * 3600), 'refs/laas/' + BRANCH).stdout.strip().split('\n')
    for msg in out:                                                     # newest first
        p = msg.split()
        if len(p) < 4 or p[0] != 'kjører' or p[2] not in who or p[3] in ('slipp', 'nodbrems', 'steg', 'notat'): continue
        return ' '.join(p[3:])
    return ''


def selftest():
    bad = []
    def eq(what, got, want):
        if got != want: bad.append('%s: %r, ventet %r' % (what, got, want))
    tmp = tempfile.mkdtemp(prefix='laas-')
    try:
        bare, a, b = os.path.join(tmp, 'origin.git'), os.path.join(tmp, 'a'), os.path.join(tmp, 'b')
        git(tmp, 'init', '-q', '--bare', bare, check=True)
        for d in (a, b):
            git(tmp, 'init', '-q', d, check=True); git(d, 'remote', 'add', 'o', bare, check=True)
        open(os.path.join(a, 'f'), 'w').write('x')
        git(a, 'add', 'f'); git(a, '-c', 'user.name=t', '-c', 'user.email=t@t', 'commit', '-qm', 'base', check=True)
        git(a, 'push', '-q', 'o', 'HEAD:refs/heads/' + WORK, check=True)
        eq('ledig før første', busy(head(a, 'o')), '')
        ok, why = take(a, 'o', 'feilretting', 'klynge:abcd1234'); eq('a tar', ok, True)
        ok, why = take(b, 'o', 'arbeidsrutinen', 'steg 12'); eq('b nektes', (ok, why.startswith('kjører') and 'feilretting' in why), (False, True))
        ok, _ = take(a, 'o', 'feilretting', 'klynge:abcd1234', renew=True); eq('a fornyer', ok, True)
        ok, _ = take(b, 'o', 'arbeidsrutinen', 'steg 12', renew=True); eq('b kan ikke fornye andres', ok, False)
        eq('a gir', give(a, 'o'), True)
        ok, _ = take(b, 'o', 'arbeidsrutinen', 'steg 12'); eq('b tar etter at a ga', ok, True)
        h = head(a, 'o')
        eq('gammel lås er forlatt', busy(h, now=h[1] + STALE_H * 3600 + 1), '')
        eq('fersk lås holder', bool(busy(h, now=h[1] + 60)), True)
        # a race: a pushes on top of an old head, which is not a fast-forward
        old = h[0]; give(b, 'o')
        eq('kappløp avvises', put(a, 'o', old, 'kjører x'), False)
        eq('grenen slettes aldri', bool(git(a, 'ls-remote', 'o', 'refs/heads/' + BRANCH).stdout.strip()), True)
        head(a, 'o')
        n = int(git(a, 'rev-list', '--count', 'refs/laas/' + BRANCH).stdout.strip() or 0)
        eq('fem låscommits oppå arbeidsgrenen', n, 6)
        eq('ingen fil endret', git(a, 'diff', '--name-only', 'refs/laas/' + BRANCH, 'refs/laas/base').stdout.strip(), '')
        # the Opus count: two takes by Driften (one renewed twice), one release, one by another holder
        # (each agent here holds the lock for ten minutes: the times are given, as a real run's are the clock's)
        T = int(time.time()) - 6 * 3600; D = ('driften',)
        take(a, 'o', 'driften', 'klynge:aaaa1111', when=T); take(a, 'o', 'driften', 'klynge:aaaa1111', renew=True, when=T + 300); take(a, 'o', 'driften', 'klynge:aaaa1111', renew=True, when=T + 500); give(a, 'o', when=T + 600)
        take(a, 'o', 'driften', 'slipp', when=T + 700); give(a, 'o', when=T + 1300)
        take(a, 'o', 'jonas-okt', 'steg 9', when=T + 1400); give(a, 'o', when=T + 2000)
        take(a, 'o', 'driften', 'steg 12', when=T + 2100); give(a, 'o', when=T + 2700)
        eq('teller tak, ikke fornyelser eller slipp', takes(a, 'o', who=D), 2)
        eq('teller bare steg', takes(a, 'o', who=D, kind='steg'), 1)
        eq('teller bare rettinger', takes(a, 'o', who=D, kind='retting'), 1)
        eq('teller ingenting eldre enn vinduet', takes(a, 'o', now=time.time() + 25 * 3600, who=D), 0)
        # what the last fix was for: the newest take for a fix, past the release, a queue step and another holder (klynge.py's order)
        eq('forrige retting: klyngen, forbi slippet og steget', last_what(a, 'o', who=('driften',)), 'klynge:aaaa1111')
        # the cap counts the agents that were started (G1, 11.12.2026): #989 was taken and given back after 13 to 22 seconds three times
        # 10.–11.12.2026 and each counted. A take with an outcome counts whatever it lasted; 'ingen' never does
        take(a, 'o', 'driften', '#989', when=T + 3000); give(a, 'o', when=T + 3013)
        eq('et tak gitt tilbake etter 13 s uten utfall startet ingen agent', takes(a, 'o', who=D), 2)
        take(a, 'o', 'driften', '#990', when=T + 3100); give(a, 'o', 'rettet', when=T + 3160)
        eq('et kort tak med utfall teller', takes(a, 'o', who=D), 3)
        take(a, 'o', 'driften', '#991', when=T + 3200); give(a, 'o', 'ingen', when=T + 3900)
        eq('utfallet «ingen» teller aldri', takes(a, 'o', who=D), 3)
        take(a, 'o', 'driften', '#992', when=T + 4000); give(a, 'o', when=T + 4200); give(a, 'o', 'laas hoy src/js/ui/10f-cloud.js', when=T + 4210)
        take(a, 'o', 'driften', '#993', when=T + 4300)
        h = runs(a, 'o', now=T + 4330)
        eq('historikken: hvert tak med varighet og utfall', [(r['hva'], r['sek'], r['utfall']) for r in h if r['hva'].startswith('#')],
           [('#989', 13, ''), ('#990', 60, 'rettet'), ('#991', 700, 'ingen'), ('#992', 200, 'laas'), ('#993', 30, '')])
        eq('utfallet etter en vanlig «ledig» hører til taket før, med resten', [r['rest'] for r in h if r['hva'] == '#992'], [['hoy', 'src/js/ui/10f-cloud.js']])
        eq('et tak som fortsatt holder låsen, teller (agenten jobber)', (started(h[-1]), takes(a, 'o', who=D, now=T + 4330)), (True, 5))
        give(a, 'o', 'pr', when=T + 5000)
        eq('utfallet åpner låsen', busy(head(a, 'o')), '')
        take(a, 'o', 'driften', '#447', when=T + 5100); give(a, 'o', when=T + 5700)
        eq('forrige retting: en tilbakemelding', last_what(a, 'o', who=('driften',)), '#447')
        eq('forrige retting: ingen i vinduet', last_what(a, 'o', now=time.time() + 80 * 3600, who=('driften',)), '')
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    for x in bad: print('FEIL ' + x)
    print('OK laas selftest' if not bad else 'FEIL laas selftest: %d' % len(bad))
    return 1 if bad else 0


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('cmd', nargs='?', choices=['ta', 'forny', 'gi', 'status', 'teller', 'historikk']); ap.add_argument('rest', nargs='*')
    ap.add_argument('--timer', type=float, default=24)
    ap.add_argument('--remote', default='origin'); ap.add_argument('--selftest', action='store_true')
    a = ap.parse_args()
    if a.selftest: return selftest()
    cwd = os.getcwd()
    if a.cmd in ('ta', 'forny'):
        if len(a.rest) < 2: ap.error('%s <hvem> <hva>' % a.cmd)
        ok, why = take(cwd, a.remote, a.rest[0], ' '.join(a.rest[1:]), renew=a.cmd == 'forny')
        print(('LÅST' + (' (' + why + ')' if why else '')) if ok else 'OPPTATT: ' + why)
        return 0 if ok else 1
    if a.cmd == 'teller':
        print(takes(cwd, a.remote, a.timer)); return 0
    if a.cmd == 'historikk':
        for r in runs(cwd, a.remote, a.timer):
            print('%s  %-8s %-18s %5d s  %s%s' % (stamp(r['t']), r['hvem'], r['hva'], r['sek'], r['utfall'] or ('(holder låsen)' if r['slutt'] is None else '-'), '' if started(r) else '  (ingen agent startet)'))
        return 0
    if a.cmd == 'gi':
        if a.rest and a.rest[0] not in UTFALL: ap.error('gi [%s] [mer…]' % '|'.join(UTFALL))
        ok = give(cwd, a.remote, ' '.join(a.rest)); print(('LEDIG' + (' (utfall: %s)' % ' '.join(a.rest) if a.rest else '')) if ok else 'FEIL: kunne ikke gi fra seg låsen'); return 0 if ok else 1
    h = head(cwd, a.remote); b = busy(h)
    print(('OPPTATT: ' + b) if b else 'LEDIG' + (' (siste: %s)' % h[2] if h else ' (grenen finnes ikke ennå)'))
    return 0


if __name__ == '__main__':
    sys.exit(main())
