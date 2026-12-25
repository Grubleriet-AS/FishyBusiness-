#!/usr/bin/env python3
"""FS8. Run this coordinator from the trusted working branch, never from the PR.
--liste is read-only: RETT is ours to take, VENT waits for Jonas, STÅR says why a
handed-over PR with a no is not taken. --ta claims one repair. --push publishes a tested child of
the reviewed commit. Always --gi with the winning token, including on failure.
"""
import argparse
import datetime
from pathlib import Path
import re
import secrets
import sys

import kryss
from kryss import REPO, WORK, gh
import laas
import prlaas
from klynge import OPUS_TAK

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools' / 'autofix'))
import codexdom

API = 'repos/' + REPO
HANDOFF = re.compile(r'^retting: driften ([0-9a-f]{40})[ \t]*$', re.M)


# Wide on purpose (a list item, bold, a quote): what refused() cannot use then gets a reason instead of silence.
HANDED = re.compile(r'^[ \t>*+`_-]*retting:.*\bdriften\b', re.M | re.I)
LOCK_LOG = ('kjører ', 'ledig ')


def now():
    return datetime.datetime.now(datetime.timezone.utc)


def files(p):
    """The files on the `filer:` line. A word such as «(ny)» or «og» is not a file, and two PRs that both write it do not collide."""
    return [f for f in prlaas.planlagt(p.get('body')) if '/' in f or '.' in f.strip('.')]


def handed(p):
    """A PR from this repository that somebody handed over to Driften, whether or not the handoff can be used."""
    return (p.get('state') == 'open' and (p.get('base') or {}).get('ref') == WORK
            and ((p.get('head') or {}).get('repo') or {}).get('full_name') == REPO
            and bool(HANDED.search(p.get('body') or ''))
            and not kryss.codex_pr(dict(p, draft=False))
            and not {l['name'] for l in p['labels']} & {'autofix', kryss.WAIT_LABEL})


def refused(p):
    """Why the handoff on p cannot be used (fixed text, nothing from the PR), or '' when it can."""
    head = p['head']
    body = (p.get('body') or '').replace('\r\n', '\n')
    if p.get('draft') is not False:
        return 'PR-en er et utkast'
    if p.get('author_association') not in ('OWNER', 'MEMBER', 'COLLABORATOR'):
        return 'forfatteren er ikke medlem av repoet'
    if not (head.get('ref') or '').startswith('claude/'):
        return 'grenen heter ikke claude/…'
    # Reject ambiguous or empty lines before the shared reservation parser
    # can consume the next line as a file name.
    for key in ('bygget-av', 'retting', 'filer'):
        values = re.findall(r'^[ \t]*' + key + r':(.*)$', body, re.M | re.I)
        if len(values) != 1 or not values[0].strip():
            return f'linja «{key}:» i beskrivelsen mangler, er tom eller står flere ganger'
    if 'bygget-av: claude' not in body.splitlines():
        return 'linja «bygget-av: claude» i beskrivelsen er skrevet på en annen måte'
    if not files(p):
        return 'linja «filer:» i beskrivelsen har ingen filnavn'
    if len(HANDOFF.findall(body)) != 1 or not re.fullmatch('[0-9a-f]{40}', head.get('sha') or ''):
        return 'linja «retting: driften …» i beskrivelsen har ikke hele commit-id-en'
    return ''


def eligible(p):
    return handed(p) and not refused(p)


def decision(p, comments, reviews, used=False, held=''):
    """RETT, VENT or «STÅR <why>» for a handed-over PR with a no for its newest commit, else None.
    held: why another open PR stops it (blocker())."""
    if not handed(p):
        return None
    sha = p['head'].get('sha') or ''
    if codexdom.dom(comments, reviews, sha)[0] != codexdom.NEI:
        return None
    why = refused(p)
    if why:
        return 'STÅR ' + why
    if used or codexdom.runde_av(reviews, sha) >= 2:
        return 'VENT'
    if HANDOFF.findall(p['body'].replace('\r\n', '\n')) != [sha]:
        return 'STÅR overleveringen gjelder en eldre commit enn den siste'
    return 'STÅR ' + held if held else 'RETT'


def pages(path):
    for page in range(1, 101):
        sep = '&' if '?' in path else '?'
        rows = gh(f'{API}/{path}{sep}per_page=100&page={page}')
        yield from rows
        if len(rows) < 100:
            return
    raise RuntimeError('Ufullstendig svar fra GitHub')


def blocker(p, prs):
    """Why another open PR stops the repair of p, or ''. The oldest registration keeps a file (prlaas.konflikter), so a younger one
    or a draft that wants the same file does not stop an older PR."""
    others = [q for q in prs if q['number'] != p['number']]
    mine = set(files(p))
    for q in others:
        if q['head']['ref'] == p['head']['ref']:
            return 'PR #%d bruker samme gren' % q['number']
    # Driften's own fixes that wait for Jonas hold the files they really touch.
    for q in prlaas.decide(others, now())['blokkert_av']:
        common = mine.intersection(q.get('files') or [])
        if common:
            return 'PR #%d venter på Jonas med samme fil (%s)' % (q['number'], min(common))
    named = [dict(q, body='filer: ' + ', '.join(files(q))) for q in others + [p] if files(q)]
    for hit in prlaas.konflikter(named):
        if hit['pr'] == p['number']:
            return 'PR #%d er eldre og har samme fil (%s)' % (hit['mot'], hit['filer'][0])
    return ''


def reservations():
    prs = list(pages(f'pulls?state=open&base={WORK}'))
    for q in prs:
        if prlaas.ours(q) and prlaas.klasse(q) in ('middels', 'hoy'):
            q['files'] = [r['filename'] for r in pages('pulls/%d/files' % q['number'])]
    return prs


def check(p, prs, parent=None):
    if not handed(p):
        return None
    n = p['number']
    # The app may overwrite its earlier summary. The lock still records our
    # one attempt. While publishing, the caller already owns that attempt.
    used = parent is not None and attempted(ROOT, parent, n)
    held = '' if refused(p) else blocker(p, prs)
    return decision(p, list(pages(f'issues/{n}/comments')), list(pages(f'pulls/{n}/reviews')), used, held)


def lock_head(cwd):
    """laas.head() with the lock's own log whole, down to the commit it was started from. How shallow the clone is elsewhere does not
    matter: a cloud session is cloned shallow, and klynge.py fetches main with --depth=200 before this runs. A log that is cut would
    hide an attempt already spent, so it is fetched deeper, and RuntimeError when it stays cut."""
    h = laas.head(cwd, 'origin')
    if not h:
        return None
    for _ in range(20):
        oldest = laas.git(cwd, 'log', '--first-parent', '--format=%s', h[0], check=True).stdout.strip().split('\n')[-1]
        if not oldest.startswith(LOCK_LOG):
            return h
        if laas.git(cwd, 'fetch', '-q', '--deepen=1000', 'origin', 'refs/heads/' + laas.BRANCH).returncode:
            break
    raise RuntimeError('Mangler full historikk for låsen')


def attempted(cwd, parent, n):
    # The shared lock is an append-only log. A crash must not buy another round.
    return bool(laas.git(cwd, 'log', '-1', '--first-parent', '--format=%H',
                         '--grep=^kjører [^ ]* driften fs8 %d ' % n, parent, check=True).stdout)


def claim(cwd, n, sha):
    # Use the same parent for the history check and the fast-forward push.
    # Different nonces prevent identical commits by simultaneous clones.
    h = lock_head(cwd)
    if not h or laas.busy(h) or attempted(cwd, h[0], n):
        return None
    if laas.takes(cwd, 'origin', snapshot=h[0]) >= OPUS_TAK:
        return None
    token = secrets.token_hex(16)
    msg = f'kjører {laas.stamp()} driften fs8 {n} {sha} {token}'
    if laas.put(cwd, 'origin', h[0], msg):
        return token
    return None


def owned(cwd, n, sha, token):
    h = laas.head(cwd, 'origin')
    if h and token and laas.busy(h).split()[2:] == ['driften', 'fs8', str(n), sha, token]:
        return h[0]
    return None


def release(cwd, n, sha, token, sent=False):
    parent = owned(cwd, n, sha, token)
    outcome = f' utfall pr fs8 {n}' if sent else ''
    return bool(parent and laas.put(cwd, 'origin', parent, f'ledig {laas.stamp()}{outcome}'))


def fresh(n, sha):
    prs = reservations()
    p = gh(f'{API}/pulls/{n}')
    if p['head']['sha'] != sha or check(p, prs) != 'RETT':
        raise RuntimeError('Endret PR, dom eller reservasjon')
    return p


def publish(cwd, n, sha, token, child):
    if not re.fullmatch('[0-9a-f]{40}', child):
        raise RuntimeError('Mangler full commit-id')
    parents = laas.git(cwd, 'show', '-s', '--format=%P', child, check=True).stdout.strip()
    if parents != sha:
        raise RuntimeError('Rettingen må være én commit direkte på kontrollert versjon')
    p = fresh(n, sha)
    paths = laas.git(cwd, 'diff', '--no-renames', '--name-only', '-z', sha, child, check=True).stdout
    if not paths or set(paths.rstrip('\0').split('\0')) - set(prlaas.planlagt(p['body'])):
        raise RuntimeError('Tom retting eller filer utenfor reservasjonen')
    if not owned(cwd, n, sha, token):
        raise RuntimeError('Mistet låsen')
    latest = gh(f'{API}/pulls/{n}')
    if not eligible(latest) or latest['head']['sha'] != sha or latest['head']['ref'] != p['head']['ref'] or latest['body'] != p['body']:
        raise RuntimeError('PR-en er endret før push')
    laas.git(cwd, 'push', 'origin', child + ':refs/heads/' + p['head']['ref'], check=True)
    if gh(f'{API}/pulls/{n}')['head']['sha'] != child:
        raise RuntimeError('Sjekk PR-en etter push')
    gh(f'{API}/issues/{n}/comments', '-f', 'body=@codex review')


def listing(mark):
    prs = reservations()
    if not any(map(handed, prs)):
        return
    h = lock_head(ROOT)
    if not h or laas.busy(h):
        print('STOPP: låsen er opptatt eller utilgjengelig')
        return
    for p in sorted(prs, key=lambda q: q['number']):
        action = check(p, prs, h[0])
        if not action:
            continue
        n, sha = p['number'], p['head']['sha']
        if action == 'VENT' and mark:
            current = gh(f'{API}/pulls/{n}')
            if current['head']['sha'] == sha and check(current, prs, h[0]) == 'VENT':
                kryss.label(n, add=[kryss.WAIT_LABEL])
        word, _, why = action.partition(' ')
        print(word, n, sha, *[why] * bool(why))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument('--liste', action='store_true')
    mode.add_argument('--selftest', action='store_true')
    for name in ('ta', 'push', 'gi'):
        mode.add_argument('--' + name, type=int)
    ap.add_argument('--merk', action='store_true')
    ap.add_argument('--sha')
    ap.add_argument('--token')
    ap.add_argument('--ny')
    ap.add_argument('--sendt', action='store_true')
    a = ap.parse_args()
    if a.selftest:
        import unittest
        suite = unittest.defaultTestLoader.loadTestsFromName('test_kryss_claude')
        return int(not unittest.TextTestRunner().run(suite).wasSuccessful())
    if a.liste:
        listing(a.merk)
        return 0
    if not re.fullmatch('[0-9a-f]{40}', a.sha or ''):
        ap.error('Oppgi --sha med hele commit-id-en')
    if a.ta:
        p = fresh(a.ta, a.sha)
        token = claim(ROOT, a.ta, a.sha)
        if not token:
            print('STOPP: låst, brukt rettingsrunde eller fullt tak')
            return 1
        # The builder may have withdrawn the handoff while the lock was
        # acquired. Recheck before letting the coordinator start an agent.
        try:
            current = fresh(a.ta, a.sha)
            if current['head']['ref'] != p['head']['ref'] or current['body'] != p['body']:
                raise RuntimeError('Overleveringen er endret')
        except Exception:
            release(ROOT, a.ta, a.sha, token)
            raise
        print('TATT', a.ta, a.sha, token, p['head']['ref'])
    elif a.push:
        publish(ROOT, a.push, a.sha, a.token, a.ny or '')
    elif not release(ROOT, a.gi, a.sha, a.token, a.sendt):
        raise RuntimeError('Låsen tilhører ikke denne rettingen')
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except RuntimeError as error:
        sys.exit('STOPP: ' + str(error))
