#!/usr/bin/env python3
"""The cross check (steg 258, FS1; Jonas' V1 A 15.12.2026, «Ja til alle tre»): the one who did not build, checks. Codex checks Claude
Code's pull requests (`@codex review`, tools/autofix/kontroll-codex.md); this file is the other way: Claude Code's check of Codex' pull
requests, so Jonas does not carry messages between them (Codex 15.12.2026: «Jonas skal ikke bære beskjeder mellom modellene i hver sak»).

No model runs here. Driften (tools/drift/RUTINE.md, punkt 6b) asks `--liste` which of Codex' PRs have no verdict for their head commit,
starts one fresh agent with /kontroll on each, and writes the answer back with `--merk`: a comment with a machine line for that exact
commit, and the label kontroll-claude-ok or kontroll-claude-nei. Codex' three demands (15.12.2026):

- the verdict is for the exact commit: the machine line carries the whole commit id, and a verdict for another commit is no verdict;
- new code after the check is checked again: a new commit has no verdict, so it is listed again, and the old label is taken off;
- a no can never be overruled by the reserve check (Codex reviewing its own PR), only by Jonas: two no's on a PR give venter-pa-jonas.

A Codex PR: open, against the working branch, not a draft (a draft is a registration, tools/triage/prlaas.py), from a branch codex/…
or with the line `bygget-av: codex` in its description. The verdict is for Jonas' eye and the coordinator's; no gate lets anything out
on it (Codex' PRs are merged by Jonas). Anyone who can write here can write a comment, so the label is a pointer, not proof.

    python3 tools/triage/kryss.py --liste [--rydd]                 Codex' PRs without a verdict for their head commit (KRYSS lines,
                                                                   JSON last); --rydd takes stale labels off
    python3 tools/triage/kryss.py --merk N --sha S --dom ja|nei --fil svar.md
                                                                   write the verdict on PR N for commit S (refused if S is not its head)
    python3 tools/triage/kryss.py --selftest
"""
import argparse, json, re, subprocess, sys

REPO = 'Grubleriet-AS/FishyBusiness-'
WORK = 'ccr-5e1ba2f4-pusvyd'
OK_LABEL, NEI_LABEL, WAIT_LABEL = 'kontroll-claude-ok', 'kontroll-claude-nei', 'venter-pa-jonas'
BYGGER = re.compile(r'^\s*bygget-av:\s*codex\b', re.I | re.M)
MARK = re.compile(r'<!--\s*kontroll-claude\s+sha=([0-9a-f]{40})\s+dom=(ja|nei)\s*-->')


def codex_pr(p):
    head = p.get('head') or {}; base = p.get('base') or {}
    return (p.get('state') == 'open' and not p.get('draft') and base.get('ref') == WORK and
            (str(head.get('ref') or '').startswith('codex/') or bool(BYGGER.search(p.get('body') or ''))))


def dom(comments, sha):
    """'ja' or 'nei' from the last machine line for exactly this commit, else None."""
    out = None
    for c in comments or []:
        for s, d in MARK.findall(c.get('body') or ''):
            if s == sha: out = d
    return out


def neiene(comments):
    """How many commits of the PR got a no (a second no waits for Jonas)."""
    return len({s for c in comments or [] for s, d in MARK.findall(c.get('body') or '') if d == 'nei'})


def trenger(prs, comments_of):
    """Codex' PRs with no verdict for their head commit, oldest number first. comments_of(n) gives PR n's comments."""
    return [p for p in sorted(prs, key=lambda p: p['number']) if codex_pr(p) and dom(comments_of(p['number']), p['head'].get('sha')) is None]


def gh(*a):
    p = subprocess.run(['gh', 'api'] + list(a), capture_output=True, text=True)
    if p.returncode: raise RuntimeError('gh api %s: %s' % (' '.join(a[:2]), (p.stderr or p.stdout).strip()[:200]))
    return json.loads(p.stdout) if p.stdout.strip() else None


def comments(n):
    out = []
    for page in range(1, 11):
        got = gh('repos/%s/issues/%d/comments?per_page=100&page=%d' % (REPO, n, page)) or []
        out += got
        if len(got) < 100: break
    return out


def label(n, add=(), remove=()):
    for l in remove:
        subprocess.run(['gh', 'api', '-X', 'DELETE', 'repos/%s/issues/%d/labels/%s' % (REPO, n, l)], capture_output=True)
    if add: gh('-X', 'POST', 'repos/%s/issues/%d/labels' % (REPO, n), *sum((['-f', 'labels[]=' + l] for l in add), []))


def selftest():
    bad = []
    def eq(what, got, want):
        if got != want: bad.append('%s: %r, ventet %r' % (what, got, want))
    A, B = 'a' * 40, 'b' * 40
    pr = lambda n, ref='codex/fs2-feilkoder', body='', draft=False, base=WORK, state='open', sha=A: {
        'number': n, 'state': state, 'draft': draft, 'body': body, 'head': {'ref': ref, 'sha': sha}, 'base': {'ref': base}, 'title': 'x'}
    c = lambda sha, d, extra='': {'body': 'Kontrollen fant ...\n\n<!-- kontroll-claude sha=%s dom=%s -->%s' % (sha, d, extra)}
    eq('en åpen PR fra codex/ mot arbeidsgrenen er Codex sin', codex_pr(pr(1)), True)
    eq('linja bygget-av: codex holder også', codex_pr(pr(2, ref='feature/x', body='steg: 259\nbygget-av: codex\n')), True)
    eq('et utkast (registreringen), en lukket, en mot main og en fra Claude Code er ikke med',
       [codex_pr(p) for p in (pr(3, draft=True), pr(4, state='closed'), pr(5, base='main'), pr(6, ref='claude/fs1-samarbeid-258'))], [False] * 4)
    eq('dommen gjelder den nøyaktige commiten', (dom([c(A, 'ja')], A), dom([c(A, 'ja')], B)), ('ja', None))
    eq('siste dom for commiten teller', dom([c(A, 'nei'), c(A, 'ja')], A), 'ja')
    eq('et forkortet commit-nummer er ingen dom', dom([{'body': '<!-- kontroll-claude sha=aaaaaaa dom=ja -->'}], A), None)
    eq('to nei på PR-en (to commits) telles', neiene([c(A, 'nei'), c(B, 'nei'), c(B, 'ja')]), 2)
    prs = [pr(10, sha=A), pr(11, sha=B), pr(12, draft=True), pr(13, ref='claude/x')]
    com = {10: [c(A, 'ja')], 11: [c(A, 'ja')]}
    eq('en ny commit etter kontrollen kontrolleres på nytt; en med dom for hodet står ikke', [p['number'] for p in trenger(prs, lambda n: com.get(n, []))], [11])
    for b in bad: print('FEIL ' + b)
    print('OK kryss selftest' if not bad else 'FEIL kryss selftest: %d' % len(bad))
    return 1 if bad else 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--selftest', action='store_true'); ap.add_argument('--liste', action='store_true'); ap.add_argument('--rydd', action='store_true')
    ap.add_argument('--merk', type=int); ap.add_argument('--sha'); ap.add_argument('--dom', choices=('ja', 'nei')); ap.add_argument('--fil')
    a = ap.parse_args()
    if a.selftest: return selftest()
    if a.merk:
        if not (a.sha and a.dom and a.fil): print('--merk trenger --sha, --dom og --fil'); return 2
        p = gh('repos/%s/pulls/%d' % (REPO, a.merk))
        if not codex_pr(p): print('NEKTET: #%d er ikke en åpen PR fra Codex mot %s' % (a.merk, WORK)); return 1
        if p['head']['sha'] != a.sha:
            print('NEKTET: #%d har fått en ny commit (%s) etter den som ble kontrollert (%s): kontroller den på nytt' % (a.merk, p['head']['sha'][:12], a.sha[:12])); return 1
        tekst = open(a.fil, encoding='utf-8').read().strip()
        body = ('**Claude Codes kontroll** av commit `%s`: %s\n\n%s\n\n<!-- kontroll-claude sha=%s dom=%s -->\n\n---\n_Generated by [Claude Code](https://claude.ai/code)_'
                % (a.sha[:12], 'ingen funn' if a.dom == 'ja' else 'funn, se under', tekst, a.sha, a.dom))
        gh('repos/%s/issues/%d/comments' % (REPO, a.merk), '-f', 'body=' + body)
        n_nei = neiene(comments(a.merk))
        add = [OK_LABEL] if a.dom == 'ja' else [NEI_LABEL] + ([WAIT_LABEL] if n_nei >= 2 else [])
        label(a.merk, add=add, remove=[NEI_LABEL if a.dom == 'ja' else OK_LABEL])
        if gh('repos/%s/pulls/%d' % (REPO, a.merk))['head']['sha'] != a.sha:   # a commit pushed while this wrote: the verdict is not for it
            label(a.merk, remove=[OK_LABEL, NEI_LABEL]); print('Ny commit mens dommen ble skrevet: merkelappen tatt av igjen.'); return 0
        print('MERKET #%d %s %s%s' % (a.merk, a.sha[:12], a.dom, ' (andre nei: venter på Jonas)' if WAIT_LABEL in add else '')); return 0
    if a.liste:
        prs = gh('repos/%s/pulls?state=open&base=%s&per_page=100' % (REPO, WORK)) or []
        cache = {}
        of = lambda n: cache.setdefault(n, comments(n))
        need = trenger(prs, of)
        for p in need:
            names = {l.get('name') for l in p.get('labels') or []}
            if a.rydd and names & {OK_LABEL, NEI_LABEL}: label(p['number'], remove=[OK_LABEL, NEI_LABEL])
            print('KRYSS #%d %s %s (%s)' % (p['number'], p['head']['sha'], (p.get('title') or '')[:80], p['head']['ref']))
        if not need: print('INGEN: ingen PR fra Codex venter på Claude Codes kontroll')
        print('KRYSS-JSON ' + json.dumps([{'pr': p['number'], 'sha': p['head']['sha'], 'nei_for': neiene(of(p['number']))} for p in need]))
        return 0
    ap.print_help(); return 2


if __name__ == '__main__':
    sys.exit(main())
