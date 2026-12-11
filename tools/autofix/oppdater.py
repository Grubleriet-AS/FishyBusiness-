#!/usr/bin/env python3
"""A fix the gate said yes to, that GitHub would not merge, is brought up to date and tried again (steg 238, 11.12.2026).

Every fix that is noticed in the game has a patch note. Until steg 238 the note was a new entry at the top of PATCH
(src/js/ui/phone/07-patch.js), and two fixes with a note each collided in GitHub's merge (#549, 11.12.2026: the gate said yes at
14:53 UTC, #558 was merged the same second, and the pull request stood «dirty» and silent). New notes are files of their own now
(src/js/ui/phone/patch/<id>.json, tools/ci/patchfil.py) and cannot collide, but pull requests opened before that, and any fix whose
branch is behind in another way, still can. autofix.yml gives such a pull request the label `oppdater-gren` and a comment; Driften
runs this each hour (tools/drift/RUTINE.md), with no model:

    python3 tools/autofix/oppdater.py --alle [--dry]     every open fix with the label, or in conflict with the working branch
    python3 tools/autofix/oppdater.py --pr N [--dry]     one pull request
    python3 tools/autofix/oppdater.py --selftest         the rule, with real git in folders made here

What it does to one pull request: the working branch is merged into the fix's branch. A clean merge is pushed. A conflict is
resolved only when the patch notes' list is the one file in conflict and what the fix does to it is to add whole new entries that
are text and nothing else (patchplukk.added, patchfil.fra_js): the list is then kept exactly as the working branch has it, and
each of the fix's entries becomes a note file of its own, the new way. Anything else is left: the pull request gets
`venter-pa-jonas` and a comment that says why. Nothing is ever forced.

The push is a new commit on the pull request, so the gate tests it again from the start (and takes `kontroll-ok` off a middels
fix): what is merged in the end is still the commit that was tested. This script merges nothing into the working branch.
"""
import argparse, json, os, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0] = [os.path.join(ROOT, 'tools', 'ci'), os.path.join(ROOT, 'tools', 'release')]
import patchfil, patchplukk

WORK = 'ccr-5e1ba2f4-pusvyd'
REPO = os.environ.get('GITHUB_REPOSITORY') or 'Grubleriet-AS/FishyBusiness-'
OPPDATER, VENTER, STOPPET, AUTOFIX = 'oppdater-gren', 'venter-pa-jonas', 'autofix-stoppet', 'autofix'


def git(d, *a, check=True, raw=False):
    p = subprocess.run(['git', '-c', 'user.name=github-actions[bot]', '-c', 'user.email=41898282+github-actions[bot]@users.noreply.github.com', '-c', 'commit.gpgsign=false'] + list(a),
                       cwd=d, capture_output=True, text=not raw)
    if check and p.returncode: raise RuntimeError('git %s: %s' % (' '.join(a[:3]), (p.stderr if not raw else p.stderr.decode('utf-8', 'replace') or '').strip()[:300]))
    return p.stdout if check else p


def notater_av(lines):
    """The whole entries that these added lines of the list are, each as the five fields, or None when they are not whole entries
    of text (patchplukk.entries reads where each begins and ends; patchfil.fra_js reads one, token by token, and runs nothing)."""
    r = patchplukk.entries('\n'.join(lines))
    if r is None or r[1] or not r[0]: return None
    out = [patchfil.fra_js(l) for l in r[0].values()]
    return None if any(e is None for e in out) else out


def oppdater(d, fix, work):
    """The working branch (work) merged into the fix's commit (fix) in the checkout d, on the branch that is checked out there.
    Returns (what, why): ('ren', '') a merge without a conflict, committed; ('notat', which notes) the one conflict was the patch
    notes' list, and the fix's entries are files of their own now; ('oppdatert', '') nothing to merge; ('nei', why) left as it
    was, nothing committed."""
    if git(d, 'merge-base', '--is-ancestor', work, fix, check=False).returncode == 0: return 'oppdatert', ''
    # (no link and no submodule anywhere in the fix's tree: the gate stops a fix that has one, but this may run before the gate has
    # answered, and it writes files into the tree; the independent check of the step had a note written outside it through a link)
    if any(l[:6] in ('120000', '160000') for l in git(d, 'ls-tree', '-r', fix).split('\n')): return 'nei', 'rettingens tre har en symlenke eller en undermodul'
    m = git(d, 'merge', '--no-ff', '--no-edit', '-m', 'Flett arbeidsgrenen inn i rettingen', work, check=False)
    if m.returncode == 0: return 'ren', ''
    def nei(why): git(d, 'merge', '--abort', check=False); return 'nei', why
    un = [f for f in git(d, 'diff', '--name-only', '--diff-filter=U').split('\n') if f]
    if un != [patchfil.LISTE]: return nei('konflikten er ikke bare i patchnotatene: %s' % ', '.join(un)[:200])
    mb = git(d, 'merge-base', fix, work).strip()
    lines = patchplukk.added(git(d, 'diff', '-U0', mb, fix, '--', patchfil.LISTE))
    es = notater_av(lines) if lines else None
    if not es: return nei('det rettingen gjør med patchnotatene, er ikke bare å legge til hele nye oppføringer med tekst')
    theirs = git(d, 'show', work + ':' + patchfil.LISTE, raw=True)
    har = theirs.decode('utf-8')
    for e in es:
        f = patchfil.DIR + e[0] + '.json'
        if "['%s'," % e[0] in har or os.path.lexists(os.path.join(d, f)) or git(d, 'cat-file', '-e', work + ':' + f, check=False).returncode == 0:
            return nei('notatet %s står alt på arbeidsgrenen' % e[0])
    inne = os.path.realpath(d) + os.sep
    if os.path.islink(os.path.join(d, patchfil.LISTE)) or not (os.path.realpath(os.path.join(d, patchfil.DIR)) + os.sep).startswith(inne): return nei('patchnotatene eller mappa for dem er en lenke')
    with open(os.path.join(d, patchfil.LISTE), 'wb') as f: f.write(theirs)
    os.makedirs(os.path.join(d, patchfil.DIR), exist_ok=True)
    for e in es:
        with open(os.path.join(d, patchfil.DIR, e[0] + '.json'), 'w', encoding='utf-8', newline='') as f: f.write(patchfil.som_fil(e))
    git(d, 'add', '--', patchfil.LISTE, *[patchfil.DIR + e[0] + '.json' for e in es])
    git(d, '-c', 'core.editor=true', 'commit', '-q', '--no-edit', '-m', 'Flett arbeidsgrenen inn i rettingen: patchnotatet som en egen fil (%s)' % ', '.join(e[0] for e in es))
    # (cannot be otherwise by the way it is made; were it, the merge is taken back)
    same = git(d, 'diff', '--quiet', work, 'HEAD', '--', patchfil.LISTE, check=False).returncode == 0
    lest = all(patchfil.les(e[0] + '.json', open(os.path.join(d, patchfil.DIR, e[0] + '.json'), encoding='utf-8').read())[0] == e for e in es)
    if not same or not lest: git(d, 'reset', '-q', '--keep', 'HEAD^1'); return 'nei', 'resultatet er ikke arbeidsgrenens liste pluss rettingens notater som filer'
    return 'notat', ', '.join(e[0] for e in es)


def gh(*a, data=None):
    p = subprocess.run(['gh', 'api'] + list(a), capture_output=True, text=True, input=data)
    if p.returncode: raise RuntimeError('gh api %s: %s' % (' '.join(a[:2]), (p.stderr or p.stdout).strip()[:200]))
    return json.loads(p.stdout) if p.stdout.strip() else None


def kandidat(pr):
    """Whether Driften brings this pull request up to date ('' when yes, else why not): an open automatic fix from this repository
    into the working branch, that carries the label or is in conflict, and that the gate has not stopped for a fault."""
    labels = {l.get('name') for l in pr.get('labels') or []}
    if pr.get('state') != 'open' or pr.get('merged'): return 'ikke åpen'
    if AUTOFIX not in labels: return 'ikke en automatisk retting'
    if (pr.get('base') or {}).get('ref') != WORK: return 'går ikke inn i arbeidsgrenen'
    if ((pr.get('head') or {}).get('repo') or {}).get('full_name') != REPO: return 'kommer fra et annet repo'
    if STOPPET in labels: return 'porten har stoppet den for en feil'
    if OPPDATER in labels: return ''
    if pr.get('mergeable') is not False: return 'har verken merkelappen %s eller konflikt' % OPPDATER
    # (in conflict without the label: once. One that already waits for Jonas has been tried, or is his: no comment every hour)
    if VENTER in labels: return 'venter alt på Jonas'
    return ''


def en(n, dry):
    pr = gh('repos/%s/pulls/%s' % (REPO, n)); why = kandidat(pr)
    if why: print('#%s: røres ikke (%s)' % (n, why)); return 0
    ref, sha = pr['head']['ref'], pr['head']['sha']
    d = tempfile.mkdtemp(prefix='oppdater-')
    try:
        git(ROOT, 'fetch', '-q', 'origin', WORK, ref)
        git(ROOT, 'worktree', 'add', '-q', '--detach', d, 'origin/' + ref)
        if git(d, 'rev-parse', 'HEAD').strip() != sha: print('#%s: grenen har flyttet seg; neste time' % n); return 0
        what, w = oppdater(d, sha, 'origin/' + WORK)
        print('#%s: %s %s' % (n, what, w))
        if dry: return 0
        merk = lambda navn, pa: gh(*(['-X', 'POST', 'repos/%s/issues/%s/labels' % (REPO, n), '-f', 'labels[]=' + navn] if pa else ['-X', 'DELETE', 'repos/%s/issues/%s/labels/%s' % (REPO, n, navn)]))
        si = lambda t: gh('-X', 'POST', 'repos/%s/issues/%s/comments' % (REPO, n), '-f', 'body=%s\n\n---\n_Oppdatering av rettingens gren (tools/autofix/oppdater.py)_' % t)
        if what in ('ren', 'notat'):
            git(d, 'push', '-q', 'origin', 'HEAD:refs/heads/' + ref)   # (never forced: a branch that moved is left for the next hour)
            si('Grenen er oppdatert med arbeidsgrenen%s. Porten prøver den nye commiten fra start, og fletter den når den holder.' %
               ('; patchnotatet (%s) ligger nå i en egen fil, så det ikke kolliderer med andre rettingers' % w if what == 'notat' else ''))
        elif what == 'nei':
            try: merk(VENTER, True)
            except RuntimeError: pass
            si('**Venter på deg:** rettingen lar seg ikke flette inn i arbeidsgrenen, og grenen kunne ikke oppdateres av seg selv: %s. Løs konflikten på PR-en, så prøver porten den nye commiten.' % w)
        elif what == 'oppdatert' and OPPDATER in {l.get('name') for l in pr.get('labels') or []}:
            # (the gate said yes and GitHub would not merge, but the branch has everything the working branch has: nothing to
            # bring up to date, and no new commit for the gate to try. Said, never silent)
            try: merk(VENTER, True)
            except RuntimeError: pass
            si('**Venter på deg:** porten sa ja, GitHub flettet ikke, og grenen har alt arbeidsgrenen har, så det er ingenting å oppdatere. Se på PR-en: noe annet enn en konflikt står i veien for flettingen.')
        if OPPDATER in {l.get('name') for l in pr.get('labels') or []}:
            try: merk(OPPDATER, False)
            except RuntimeError: pass
        return 0
    finally:
        git(ROOT, 'worktree', 'remove', '--force', d, check=False)


def selftest():
    import shutil
    bad = []
    def eq(what, got, want):
        if got != want: bad.append(what); print('FEIL %s: %r != %r' % (what, got, want))
    E = lambda i, t="Linje.": "    ['%s', '11.12.2026', 'Tittel', 'Title', [\n       [%s, 'Line.']]],\n" % (i, t if t.startswith('L(') else "'%s'" % t)
    liste = lambda *es: "  const PATCH = [\n    .../*@patch(js/ui/phone/patch)*/[],\n" + ''.join(es) + "  ];\n"
    def prove(fix_liste, work_liste, annen=False, work_fil=None, lenke=False):
        d = tempfile.mkdtemp(prefix='oppdater-test-'); utenfor = tempfile.mkdtemp(prefix='oppdater-utenfor-') + '/mappe'
        try:
            def skriv(f, t): os.makedirs(os.path.dirname(os.path.join(d, f)), exist_ok=True); open(os.path.join(d, f), 'w', encoding='utf-8').write(t)
            git(d, 'init', '-q', '-b', 'arbeid'); skriv(patchfil.LISTE, liste(E('gammel-011226'))); skriv('kode.js', 'a\n'); skriv('annen.txt', 'a\n'); git(d, 'add', '-A'); git(d, 'commit', '-q', '-m', 'utgangspunktet')
            git(d, 'checkout', '-q', '-b', 'fiks'); skriv(patchfil.LISTE, fix_liste); skriv('kode.js', 'b\n')
            if annen: skriv('annen.txt', 'rettingen\n')
            if lenke: os.makedirs(utenfor); os.makedirs(os.path.dirname(os.path.join(d, patchfil.DIR.rstrip('/')))  , exist_ok=True); os.symlink(utenfor, os.path.join(d, patchfil.DIR.rstrip('/')))
            git(d, 'add', '-A'); git(d, 'commit', '-q', '-m', 'rettingen'); fix = git(d, 'rev-parse', 'HEAD').strip()
            git(d, 'checkout', '-q', 'arbeid'); skriv(patchfil.LISTE, work_liste); skriv('uslippet.js', 'x\n')
            if annen: skriv('annen.txt', 'arbeidsgrenen\n')
            if work_fil: skriv(patchfil.DIR + work_fil + '.json', patchfil.som_fil([work_fil, '11.12.2026', 'A', 'A', [['a', 'b']]]))
            git(d, 'add', '-A'); git(d, 'commit', '-q', '-m', 'en annen retting'); git(d, 'checkout', '-q', 'fiks')
            what, w = oppdater(d, fix, 'arbeid')
            filer = sorted(os.listdir(os.path.join(d, patchfil.DIR))) if os.path.isdir(os.path.join(d, patchfil.DIR)) else []
            return {'utenfor': os.listdir(utenfor) if os.path.isdir(utenfor) else [], 'what': what, 'w': w, 'liste_som_arbeid': git(d, 'diff', '--quiet', 'arbeid', 'HEAD', '--', patchfil.LISTE, check=False).returncode == 0,
                    'filer': filer, 'flyttet': git(d, 'rev-parse', 'HEAD').strip() != fix, 'rent_tre': git(d, 'status', '--porcelain').strip() == '',
                    'notat': patchfil.les('kart-111226.json', open(os.path.join(d, patchfil.DIR, 'kart-111226.json'), encoding='utf-8').read())[0] if 'kart-111226.json' in filer else None,
                    'arbeid_inne': git(d, 'merge-base', '--is-ancestor', 'arbeid', 'HEAD', check=False).returncode == 0}
        finally: shutil.rmtree(d, ignore_errors=True); shutil.rmtree(os.path.dirname(utenfor), ignore_errors=True)
    g, k, r = E('gammel-011226'), E('kart-111226', "Dra og knips i kartet, båtens «egen» fart."), E('rutefane-111226')
    # the collision of #549 and #558: each fix a new entry at the top of the list
    t = prove(liste(k, g), liste(r, g))
    eq('to toppoppføringer (#549 og #558): grenen oppdateres, lista er arbeidsgrenens, og rettingens notat er en egen fil',
       (t['what'], t['liste_som_arbeid'], t['filer'], t['flyttet'], t['arbeid_inne'], t['rent_tre']), ('notat', True, ['kart-111226.json'], True, True, True))
    eq('notatet i fila er det rettingen skrev', t['notat'], ['kart-111226', '11.12.2026', 'Tittel', 'Title', [['Dra og knips i kartet, båtens «egen» fart.', 'Line.']]])
    t = prove(liste(g), liste(r, g))
    eq('en retting uten patchnotat: en ren fletting', (t['what'], t['flyttet'], t['arbeid_inne']), ('ren', True, True))
    for what, kw in (('en annen fil i konflikt i tillegg', dict(fix_liste=liste(k, g), work_liste=liste(r, g), annen=True)),
                     ('oppføringen har kode, ikke bare tekst', dict(fix_liste=liste(E('kart-111226', "L('a')"), g), work_liste=liste(r, g))),
                     ('rettingen endrer en oppføring som sto der', dict(fix_liste=liste(k, g.replace('Linje.', 'Endret.')), work_liste=liste(r, g))),
                     ('notatet står alt på arbeidsgrenen som fil', dict(fix_liste=liste(k, g), work_liste=liste(r, g), work_fil='kart-111226'))):
        t = prove(**kw)
        eq('røres ikke: ' + what, (t['what'], t['flyttet'], t['rent_tre']), ('nei', False, True))
    t = prove(liste(k, g), liste(r, g), lenke=True)
    eq('rettingen har gjort mappa for notater til en lenke ut av treet: røres ikke, og ingenting skrives utenfor', (t['what'], t['flyttet'], t['utenfor']), ('nei', False, []))
    eq('notater_av: hele oppføringer med tekst, ellers ingenting', (len(notater_av((k + r).rstrip('\n').split('\n')) or []), notater_av(k.split('\n')[:1]), notater_av(["       ['en linje til', 'b'],"])), (2, None, None))
    kode0 = open(os.path.abspath(__file__), encoding='utf-8').read().split('def selftest')[0]
    P = lambda **k: dict({'state': 'open', 'labels': [{'name': AUTOFIX}, {'name': OPPDATER}], 'base': {'ref': WORK}, 'head': {'repo': {'full_name': REPO}}, 'mergeable': None}, **k)
    eq('hvilke PR-er Driften oppdaterer', [kandidat(p) == '' for p in (P(), P(labels=[{'name': AUTOFIX}], mergeable=False), P(labels=[{'name': AUTOFIX}], mergeable=True), P(labels=[{'name': OPPDATER}]),
        P(state='closed'), P(base={'ref': 'main'}), P(head={'repo': {'full_name': 'annen/klone'}}), P(labels=[{'name': AUTOFIX}, {'name': OPPDATER}, {'name': STOPPET}]),
        P(labels=[{'name': AUTOFIX}, {'name': VENTER}], mergeable=False), P(labels=[{'name': AUTOFIX}, {'name': VENTER}, {'name': OPPDATER}], mergeable=False))], [True, True, False, False, False, False, False, False, False, True])
    eq('en PR som alt er oppdatert, men som GitHub ikke flettet, blir sagt og ikke stille', "what == 'oppdatert' and OPPDATER in" in kode0, True)
    src = open(os.path.abspath(__file__), encoding='utf-8').read()
    kode = src.split('def selftest')[0]; push = [l.strip() for l in kode.split('\n') if "'push'" in l]
    eq('én push, til rettingens egen gren, aldri med tvang; ingenting flettes inn i arbeidsgrenen herfra',
       (len(push), [l for l in push if '--force' in l or "'-f'" in l or '+refs' in l or "'HEAD:refs/heads/' + ref" not in l], '/merge' in kode), (1, [], False))
    print('OK oppdater selftest' if not bad else 'FEIL oppdater selftest: %d' % len(bad))
    return 1 if bad else 0


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--pr'); ap.add_argument('--alle', action='store_true'); ap.add_argument('--dry', action='store_true'); ap.add_argument('--selftest', action='store_true')
    a = ap.parse_args()
    if a.selftest: return selftest()
    if a.pr: return en(a.pr, a.dry)
    if a.alle:
        prs = gh('repos/%s/pulls?state=open&base=%s&per_page=100' % (REPO, WORK)) or []
        for p in prs:
            if AUTOFIX not in {l.get('name') for l in p.get('labels') or []}: continue
            try: en(p['number'], a.dry)
            except Exception as e: print('FEIL #%s: lot seg ikke oppdatere (%s). Står i Driftens rapport; prøves igjen neste time.' % (p['number'], str(e)[:200]))
        return 0
    print(__doc__); return 2


if __name__ == '__main__':
    sys.exit(main())
