#!/usr/bin/env python3
"""The PR lock of the fix routine (live-drift fase 2, 18.11.2026; tools/feilretting/RUTINE.md).

Jonas 18.11.2026: «PR-låsen skal kun blokkere nye middels/høyrisiko-PR-er hvis en tidligere middels/høyrisiko-PR har ventet mindre enn
24 timer på meg – lavrisiko-rettinger skal passere fritt uten å bli blokkert.»

The routine's PRs are the open ones against the working branch from its branches (fiks/…, and fb/… from before 18.11.2026). One waits
for Jonas when the gate gave it the label `venter-pa-jonas`, or when its description says `risiko: middels` or `risiko: hoy` (the routine
writes that line, so a PR still in the gate counts too). Then:

- a lav fix may always get a new PR;
- a hoy fix may get a new PR only when no hoy PR has waited less than FRIST_T hours (one at a time: payments, the cloud, the save
  format, the database);
- a middels fix may get a new PR while fewer than MIDDELS_MAX middels PRs have waited less than FRIST_T hours, and only when it touches
  none of the files those waiting PRs touch (18.11.2026, a review Jonas passed on: «åpne for at «Driften» kan ha opptil tre
  ferdigtestede middels-risiko-PR-er liggende klare samtidig, så lenge risikoskriptet bekrefter at de ikke rører de samme filene»;
  before, one middels or hoy PR held back all the others). A waiting PR with no risk line counts as hoy. The patch notes are the
  one exception to «the same file»: a fix that only adds its own whole new entry at their top is let through (patch_fri, steg 229);
- a PR that has waited FRIST_T hours or more stops blocking, and with --lukk it is closed with a comment (the branch is kept: Jonas can
  reopen it, and the gate runs again), so it stands in the report's list, not in his way. That is the plan's valg B with 24 hours.

    python3 tools/triage/prlaas.py [--lukk] [--json]     the decision for the open PRs now (gh api), and closing the old ones
    python3 tools/triage/prlaas.py --filer F…            may a middels or hoy fix that touches these files get a PR now? Exits 1 if not.
                                                         Run in the fix's checkout: the patch notes' change is read from git
    python3 tools/triage/prlaas.py --reservasjoner       the registrations now: every open PR against the working branch with a
                                                         `filer:` line (steg 258), one line each, and the ones that clash
    python3 tools/triage/prlaas.py --reserver N          may PR N keep the files on its `filer:` line? Exits 1 when an older open
                                                         registration holds one of them (then close N and take another step)
    python3 tools/triage/prlaas.py --selftest            the checks of this file

A registration (steg 258, FS1, 15.12.2026): whoever starts a step and cannot push the line under «Øktene som kjører» (Codex, whose
push guard protects the working branch) opens a draft PR against the working branch with `steg: N` and `filer: a, b` in its
description before building; its first commit is its line under «Øktene som kjører» (GitHub opens no PR without a commit:
«No commits between», tried 15.12.2026). Its files join the locked ones above from that moment, before anything is committed (a lav fix still
passes, as Jonas said for the lock), and `--reserver` gives the later of two PRs that want the same file a no.

Prints `PR-LÅS {json}` last: {"lav": true, "middels": bool, "hoy": bool, "filer": […], "blokkert_av": [n…], "lukk": [n…]}. Exits 0.
"""
import argparse, datetime, json, re, subprocess, sys

REPO = 'Grubleriet-AS/FishyBusiness-'
WORK = 'ccr-5e1ba2f4-pusvyd'
PREFIX = ('fiks/', 'fb/')
FRIST_T = 24
MIDDELS_MAX = 3
WAIT_LABEL = 'venter-pa-jonas'
RISK_LINE = re.compile(r'^\s*risiko:\s*(lav|middels|hoy)\b', re.I | re.M)


def _ts(v):
    try: return datetime.datetime.fromisoformat(str(v).replace('Z', '+00:00'))
    except Exception: return None


def klasse(p):
    """'hoy' or 'middels' when the PR waits for Jonas' click (the risk line in its description; the label alone counts as hoy), 'lav'
    when it may go by itself, None when it says nothing."""
    labels = {(l.get('name') if isinstance(l, dict) else l) for l in p.get('labels') or []}
    m = RISK_LINE.search(p.get('body') or '')
    k = m.group(1).lower() if m else None
    if k in ('middels', 'hoy'): return k
    if WAIT_LABEL in labels: return 'hoy'
    return k


def ours(p):
    head = p.get('head') or {}; base = p.get('base') or {}
    ref = head.get('ref') if isinstance(head, dict) else head
    bref = base.get('ref') if isinstance(base, dict) else base
    return p.get('state') == 'open' and bref == WORK and str(ref or '').startswith(PREFIX)


FILER_LINE = re.compile(r'^\s*filer:\s*(.+)$', re.I | re.M)


def planlagt(body):
    """The files a PR reserves: the line `filer: a, b c` in its description (steg 258, FS1). Commas, spaces and backticks separate."""
    m = FILER_LINE.search(body or '')
    return [f for f in re.split(r'[,\s`]+', m.group(1)) if f] if m else []


def registrert(p):
    """An open PR against the working branch from any branch (Codex' codex/…, a session's own, the routine's) with a `filer:` line."""
    base = p.get('base') or {}
    bref = base.get('ref') if isinstance(base, dict) else base
    return p.get('state') == 'open' and bref == WORK and bool(planlagt(p.get('body')))


def konflikter(prs):
    """The registrations that want a file an older open registration holds: [{'pr', 'mot', 'filer'}]. The oldest keeps it (created_at,
    then the number); the later one gets no and must not build on those files."""
    holds, out = {}, []
    for p in sorted((p for p in prs if registrert(p)), key=lambda p: (str(p.get('created_at') or ''), p.get('number') or 0)):
        mine = planlagt(p.get('body'))
        clash = sorted({holds[f] for f in mine if f in holds})
        if clash:
            out.append({'pr': p['number'], 'mot': clash[0], 'filer': sorted(f for f in mine if f in holds and holds[f] == clash[0])})
            continue
        for f in mine: holds[f] = p['number']
    return out


def reserver_svar(prs, n, now, frist_t=FRIST_T):
    """(ok, why) for PR n's registration: no when an older registration holds one of its files (konflikter), or when a waiting
    middels or hoy fix opened before it touches one (the lock in decide; such a PR need not have a `filer:` line, and its 'files'
    must be fetched first, as main() does). Codex' review of PR #726, 15.12.2026."""
    mine = next((p for p in prs if p.get('number') == n), None)
    if not mine or not registrert(mine): return False, '#%d er ikke en åpen PR mot %s med en linje `filer:`' % (n, WORK)
    k = next((k for k in konflikter(prs) if k['pr'] == n), None)
    if k: return False, '#%d har reservert %s' % (k['mot'], ', '.join(k['filer']))
    want, t0 = set(planlagt(mine.get('body'))), _ts(mine.get('created_at')) or now
    for p in decide([p for p in prs if p.get('number') != n], now, frist_t)['blokkert_av']:
        hit = sorted(want & set(p.get('files') or ()))
        if hit and (_ts(p.get('created_at')) or now) <= t0:
            return False, 'den ventende rettingen #%d (%s) rører %s' % (p['number'], klasse(p), ', '.join(hit))
    return True, ''


def decide(prs, now, frist_t=FRIST_T):
    """The lock from the open PRs. A PR may carry 'files' (the paths it touches; main() fetches them for the waiting ones)."""
    waiting = [p for p in prs if ours(p) and klasse(p) in ('middels', 'hoy')]
    age = lambda p: (now - (_ts(p.get('created_at')) or now)).total_seconds() / 3600
    young = [p for p in waiting if age(p) < frist_t]
    old = [p for p in waiting if age(p) >= frist_t]
    hoy = [p for p in young if klasse(p) == 'hoy']; mid = [p for p in young if klasse(p) == 'middels']
    files = sorted({f for p in young for f in p.get('files') or []} | {f for p in prs if registrert(p) for f in planlagt(p.get('body'))})
    return {'lav': True, 'hoy': not hoy, 'middels': len(mid) < MIDDELS_MAX, 'middels_ledig': max(0, MIDDELS_MAX - len(mid)),
            'middels_hoy': not hoy and len(mid) < MIDDELS_MAX, 'filer': files, 'blokkert_av': young, 'lukk': old}


def patch_fri(diff, base):
    """(the patch notes' path,) when what the fix does to them is to add whole new entries in one place and nothing else, else ().
    diff: the fix's unified diff (-U0) of that one file; base: the file before the fix. The rule is tools/release/patchplukk.py's own
    (added, place), the one that puts such an entry on main alone: the notes are additions at the top and do not collide in what they
    say, so a waiting PR that has the file does not hold a new entry back (steg 229; PR #536 lost its note to #530 11.12.2026)."""
    import os
    _rel = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'release')
    if _rel not in sys.path: sys.path.insert(0, _rel)
    import patchplukk
    if not diff or not base: return ()
    lines = patchplukk.added(diff)
    if not lines or patchplukk.place(base, lines) is None: return ()
    # (the independent check) and at the top: right above the file's first entry, never inside another's entry, between older ones or
    # after the list. patchplukk moves the lines there itself on main; here they must stand there already
    at = re.search(r'^@@ -(\d+)(?:,0)? \+', diff, re.M); L = base.split('\n')
    first = next((k for k, l in enumerate(L) if patchplukk.HEAD.match(l)), None)
    return (patchplukk.FILE,) if at and first is not None and int(at.group(1)) == first else ()


def allows(lock, k, files=(), fri=()):
    """May a fix of class k that touches these files get a PR now? fri: the files whose change may stand beside a waiting PR's
    (patch_fri: a pure new entry in the patch notes); they open no slot, they only do not count as «the same file»."""
    if k == 'lav': return True
    if (set(files or ()) - set(fri or ())) & set(lock.get('filer') or ()): return False
    if k == 'middels': return bool(lock.get('middels', lock.get('middels_hoy')))
    return bool(lock.get('hoy', lock.get('middels_hoy')))


def gh(*a, data=None):
    p = subprocess.run(['gh', 'api'] + list(a), capture_output=True, text=True, input=data)
    if p.returncode: raise RuntimeError('gh api %s: %s' % (' '.join(a[:2]), (p.stderr or p.stdout).strip()[:200]))
    return json.loads(p.stdout) if p.stdout.strip() else None


def close(p):
    body = ('Lukket av feilrettingen etter %d timer uten klikk, så den ikke stenger for nye rettinger (`tools/triage/prlaas.py`). Grenen står: '
            'gjenåpne PR-en for å flette den, så kjører porten på nytt. Den står i rapporten i /admin.\n\n---\n_Feilrettingen_') % FRIST_T
    gh('repos/%s/issues/%d/comments' % (REPO, p['number']), '-f', 'body=' + body)
    gh('-X', 'PATCH', 'repos/%s/pulls/%d' % (REPO, p['number']), '-f', 'state=closed')


def patch_now(files, waiting):
    """patch_fri for the fix in this checkout, asked only when the patch notes are among its files and a waiting PR has them: the
    change since the fix left the working branch (committed or not), read with git. () when git cannot say."""
    import os
    _rel = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'release')
    if _rel not in sys.path: sys.path.insert(0, _rel)
    import patchplukk
    F = patchplukk.FILE
    if F not in files or F not in waiting: return ()
    git = lambda *a: subprocess.run(['git'] + list(a), capture_output=True, text=True)
    mb = git('merge-base', 'origin/' + WORK, 'HEAD')
    if mb.returncode or not mb.stdout.strip(): return ()
    diff, base = git('diff', '-U0', mb.stdout.strip(), '--', F), git('show', '%s:%s' % (mb.stdout.strip(), F))
    return patch_fri(diff.stdout, base.stdout) if not diff.returncode and not base.returncode else ()


def selftest():
    bad = []
    def eq(what, got, want):
        if got != want: bad.append('%s: %r, ventet %r' % (what, got, want))
    now = datetime.datetime(2026, 11, 18, 18, 0, tzinfo=datetime.timezone.utc)
    pr = lambda n, h, labels=(), body='', ref='fiks/2026-11-18-x', base=WORK, state='open': {
        'number': n, 'state': state, 'created_at': (now - datetime.timedelta(hours=h)).isoformat(), 'labels': [{'name': l} for l in labels],
        'body': body, 'head': {'ref': ref}, 'base': {'ref': base}}
    d = decide([], now)
    eq('ingen PR-er', (d['lav'], d['middels_hoy'], d['blokkert_av'], d['lukk']), (True, True, [], []))
    d = decide([pr(1, 3, ['autofix', WAIT_LABEL])], now)
    eq('merkelapp uten linje regnes som høy: stenger høy, ikke lav', (d['lav'], d['hoy'], d['middels'], [p['number'] for p in d['blokkert_av']]), (True, False, True, [1]))
    # (18.11.2026) up to three middels at once, one hoy, and never two on the same file
    m = lambda n, h, files: dict(pr(n, h, [WAIT_LABEL], 'risiko: middels'), files=files)
    d = decide([m(20, 1, ['src/js/core/03-simulation.js']), m(21, 2, ['src/js/view3d/18-setup.js'])], now)
    eq('to middels venter: én plass til', (d['middels'], d['middels_ledig'], d['hoy']), (True, 1, True))
    eq('ny middels på en annen fil går', allows(d, 'middels', ['src/js/core/10-gear.js']), True)
    eq('ny middels på samme fil stenges', allows(d, 'middels', ['src/js/core/03-simulation.js']), False)
    eq('høy går når ingen høy venter', allows(d, 'hoy', ['src/js/ui/10f-cloud.js']), True)
    d = decide([m(20, 1, ['a.js']), m(21, 2, ['b.js']), m(22, 3, ['c.js'])], now)
    eq('tre middels venter: full', (d['middels'], allows(d, 'middels', ['d.js']), allows(d, 'lav', ['a.js'])), (False, False, True))
    d = decide([dict(pr(30, 2, [WAIT_LABEL], 'risiko: hoy'), files=['src/js/ui/10f-cloud.js'])], now)
    eq('én høy venter: ny høy stenges, middels går', (allows(d, 'hoy', ['supabase/x.sql']), allows(d, 'middels', ['src/js/core/x.js'])), (False, True))
    d = decide([pr(2, 25, ['autofix', WAIT_LABEL])], now)
    eq('venter 25 t: stenger ikke, lukkes', (d['hoy'], [p['number'] for p in d['lukk']]), (True, [2]))
    d = decide([pr(3, 23.9, [], 'Retter klynge:abcd1234\nrisiko: hoy\n')], now)
    eq('høy i porten (linja i beskrivelsen) stenger høy', d['hoy'], False)
    d = decide([pr(4, 1, ['autofix'], 'risiko: lav')], now)
    eq('lav i flyten stenger ikke', (d['middels_hoy'], d['blokkert_av']), (True, []))
    d = decide([pr(5, 2, [WAIT_LABEL], ref='ccr-abc')], now)
    eq('Jonas sin egen PR teller ikke', d['hoy'], True)
    d = decide([pr(6, 2, [WAIT_LABEL], base='main')], now)
    eq('PR mot main teller ikke', d['hoy'], True)
    d = decide([pr(7, 2, [WAIT_LABEL], state='closed')], now)
    eq('lukket teller ikke', d['hoy'], True)
    d = decide([pr(8, 2, [WAIT_LABEL], ref='fb/auto-2026-11-17-x')], now)
    eq('gammel gren fb/ teller', d['hoy'], False)
    d = decide([pr(9, 30, [WAIT_LABEL]), pr(10, 5, [], 'risiko: middels')], now)
    eq('én gammel og én ung', (d['middels'], d['middels_ledig'], [p['number'] for p in d['blokkert_av']], [p['number'] for p in d['lukk']]), (True, 2, [10], [9]))
    eq('akkurat 24 t er gammel', decide([pr(11, 24, [WAIT_LABEL])], now)['hoy'], True)
    eq('etiketter som strenger', klasse({'labels': [WAIT_LABEL]}), 'hoy')
    # (steg 229) the patch notes: a waiting PR has the file, and a new fix that only adds its own whole entry to it is let through.
    # PR #536 went without a patch note 11.12.2026 because #530 waited with src/js/ui/phone/07-patch.js
    P = 'src/js/ui/phone/07-patch.js'
    # steg 238: a new note is a file of its own (src/js/ui/phone/patch/<id>.json, tools/ci/patchfil.py), so two fixes with a note each
    # touch no file in common and the lock has nothing to ask; the exception below is for a note still written into the list
    N = 'src/js/ui/phone/patch/%s.json'
    eq('to rettinger med hver sin notatfil rører ingen felles fil', (allows({'middels': True, 'hoy': True, 'filer': [N % 'kart-111226', 'src/js/ui/05-map.js']}, 'middels', [N % 'rutefane-111226', 'src/js/core/10-gear.js']),
                                                               allows({'middels': True, 'hoy': True, 'filer': [N % 'kart-111226']}, 'middels', [N % 'kart-111226'])), (True, False))
    base = "  const PATCH = [\n    ['sjo-081226', '08.12.2026', 'Sjø', 'Sea', [\n       ['a', 'b']]],\n  ];\n"
    ny = "+    ['kai-111226', '11.12.2026', 'Kaia', 'The quay', [\n+       ['Båten legger til.', 'The boat berths.']]],\n"
    hode = 'diff --git a/%s b/%s\n--- a/%s\n+++ b/%s\n' % (P, P, P, P)
    d = decide([m(40, 1, [P, 'src/js/core/03-simulation.js'])], now)
    eq('patchfila i en ventende PR stenger en ny middels som bare vet filnavnet', allows(d, 'middels', [P, 'src/js/core/10-gear.js']), False)
    fri = patch_fri(hode + '@@ -1,0 +2,2 @@\n' + ny, base)
    eq('en ren ny oppføring i patchfila slipper gjennom', (fri, allows(d, 'middels', [P, 'src/js/core/10-gear.js'], fri)), ((P,), True))
    eq('den slipper ikke gjennom en annen fil som venter', allows(d, 'middels', [P, 'src/js/core/03-simulation.js'], fri), False)
    eq('den åpner ikke en full plass', allows(decide([m(41, 1, [P]), m(42, 1, ['b.js']), m(43, 1, ['c.js'])], now), 'middels', [P], fri), False)
    eq('en linje lagt til i en annens oppføring er ikke en ny oppføring', patch_fri(hode + "@@ -3,0 +4 @@\n+       ['en linje til', 'one more'],\n", base), ())
    eq('en oppføring som også tar bort en linje, slipper ikke', patch_fri(hode + '@@ -1,0 +2,2 @@\n' + ny + "@@ -3 +4,0 @@\n-       ['a', 'b']]],\n", base), ())
    eq('en oppføring med en id som alt finnes, slipper ikke', patch_fri(hode + '@@ -1,0 +2,2 @@\n' + ny.replace('kai-111226', 'sjo-081226'), base), ())
    base2 = base.replace("       ['a', 'b']]],", "       ['a', 'b'],\n       ['c', 'd']]],\n    ['eldre-011226', '01.12.2026', 'E', 'E', [\n       ['e', 'f']]],")
    eq('kontrollen: en hel oppføring midt i en annens, mellom to eldre eller etter lista er ikke øverst og slipper ikke',
       [patch_fri(hode + '@@ -%d,0 +%d,2 @@\n' % (k, k + 1) + ny, base2) for k in (1, 3, 4, 6, 7)], [(P,), (), (), (), ()])
    eq('ingen endring i patchfila, eller ukjent, gir ingenting fritt', (patch_fri('', base), patch_fri(None, base), patch_fri(hode + '@@ -1,0 +2,2 @@\n' + ny, None)), ((), (), ()))
    # (steg 258, FS1) a registration: an open PR against the working branch (a draft, from any branch: Codex' codex/…, a session's own)
    # with the line `filer: …` in its description holds those files before anything is committed, and a second PR that wants one of
    # them gets no (Codex 15.12.2026: «ellers kan to økter starte på samme fil før noen av dem har committet»)
    reg = lambda n, h, body, ref='codex/fs2-feilkoder', draft=True: dict(pr(n, h, [], body, ref=ref), draft=draft, files=[])
    eq('linja filer: leses, med komma, mellomrom og backticks', planlagt('Steg 259 FS2\nfiler: `src/js/ui/10f-cloud.js`, tools/triage/klynge.py  tests/errtest.py\n'),
       ['src/js/ui/10f-cloud.js', 'tools/triage/klynge.py', 'tests/errtest.py'])
    eq('ingen linje gir ingen filer', (planlagt('Retter klynge:abcd\nrisiko: lav'), planlagt(None)), ([], []))
    d = decide([reg(50, 1, 'steg: 259\nfiler: src/js/ui/10f-cloud.js, tools/triage/klynge.py')], now)
    eq('en utkast-PR uten commits stenger filene den reserverer', (sorted(d['filer']), allows(d, 'middels', ['tools/triage/klynge.py']), allows(d, 'hoy', ['src/js/ui/10f-cloud.js'])),
       (['src/js/ui/10f-cloud.js', 'tools/triage/klynge.py'], False, False))
    eq('en reservasjon stenger ikke en annen fil, og tar ingen plass', (allows(d, 'middels', ['src/js/core/10-gear.js']), d['middels_ledig'], d['hoy']), (True, MIDDELS_MAX, True))
    to = [reg(51, 3, 'filer: tools/triage/klynge.py, docs/systemer/testing.md'), reg(52, 1, 'filer: tools/regresjon/saker.py tools/triage/klynge.py', ref='claude/fs4-x')]
    eq('to PR-er kan ikke reservere samme fil: den andre får nei', [(k['pr'], k['mot'], k['filer']) for k in konflikter(to)], [(52, 51, ['tools/triage/klynge.py'])])
    eq('den eldste beholder reservasjonen, også når lista kommer i en annen rekkefølge', [(k['pr'], k['mot']) for k in konflikter(list(reversed(to)))], [(52, 51)])
    eq('ulike filer gir ingen konflikt', konflikter([reg(53, 2, 'filer: a.js'), reg(54, 1, 'filer: b.js')]), [])
    eq('en lukket PR eller en PR mot main reserverer ingenting', (decide([dict(reg(55, 1, 'filer: a.js'), state='closed')], now)['filer'], decide([dict(reg(56, 1, 'filer: a.js'), base={'ref': 'main'})], now)['filer'],
       konflikter([dict(reg(57, 2, 'filer: a.js'), state='closed'), reg(58, 1, 'filer: a.js')])), ([], [], []))
    # (Codex' review of PR #726, 15.12.2026) a registration is also checked against the files a waiting fix already holds: a fiks/ PR
    # with `risiko: hoy` and no `filer:` line (the routine's normal description) locks its changed files, and a newer registration of
    # one of them gets no
    vent = dict(pr(60, 2, [WAIT_LABEL], 'Retter klynge:abcd\nrisiko: hoy'), files=['src/js/ui/10f-cloud.js'])
    ny = dict(reg(61, 1, 'steg: 259\nfiler: src/js/ui/10f-cloud.js, tools/triage/klynge.py'))
    eq('en registrering av en fil en ventende retting rører, får nei', reserver_svar([vent, ny], 61, now)[0], False)
    eq('en registrering av andre filer går', reserver_svar([vent, reg(62, 1, 'filer: tools/triage/klynge.py')], 62, now)[0], True)
    eq('en lav retting og en retting som har ventet over fristen stenger ikke',
       (reserver_svar([dict(pr(63, 2, [], 'risiko: lav'), files=['a.js']), reg(64, 1, 'filer: a.js')], 64, now)[0],
        reserver_svar([dict(pr(65, 30, [WAIT_LABEL], 'risiko: hoy'), files=['a.js']), reg(66, 1, 'filer: a.js')], 66, now)[0]), (True, True))
    eq('en retting åpnet etter registreringen tar den ikke fra den', reserver_svar([dict(pr(67, 1, [WAIT_LABEL], 'risiko: hoy'), files=['a.js']), reg(68, 2, 'filer: a.js')], 68, now)[0], True)
    eq('den eldste av to registreringer går, den nyeste får nei', (reserver_svar(to, 51, now)[0], reserver_svar(to, 52, now)[0]), (True, False))
    for b in bad: print('FEIL ' + b)
    print('OK prlaas selftest' if not bad else 'FEIL prlaas selftest: %d' % len(bad))
    return 1 if bad else 0


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--lukk', action='store_true'); ap.add_argument('--json', action='store_true'); ap.add_argument('--selftest', action='store_true')
    ap.add_argument('--filer', nargs='+'); ap.add_argument('--klasse', default=None)
    ap.add_argument('--reserver', type=int); ap.add_argument('--reservasjoner', action='store_true')
    a = ap.parse_args()
    if a.selftest: return selftest()
    now = datetime.datetime.now(datetime.timezone.utc)
    prs = gh('repos/%s/pulls?state=open&base=%s&per_page=100' % (REPO, WORK)) or []
    if a.reservasjoner or a.reserver:
        kl = konflikter(prs)
        if a.reserver:   # the waiting fixes' changed files too (they need no `filer:` line)
            for p in prs:
                if ours(p) and klasse(p) in ('middels', 'hoy'):
                    p['files'] = [f['filename'] for f in gh('repos/%s/pulls/%d/files?per_page=100' % (REPO, p['number'])) or []]
        if a.reservasjoner:
            for p in sorted((p for p in prs if registrert(p)), key=lambda p: p['number']):
                print('#%d%s %s (%s): %s' % (p['number'], ' utkast' if p.get('draft') else '', (p.get('title') or '')[:70], (p.get('head') or {}).get('ref', ''),
                                            ', '.join(planlagt(p.get('body')))))
            for k in kl: print('KONFLIKT: #%d vil ha %s, som #%d har reservert' % (k['pr'], ', '.join(k['filer']), k['mot']))
            return 0
        mine = next((p for p in prs if p.get('number') == a.reserver), None)
        ok, why = reserver_svar(prs, a.reserver, now)
        if not ok:
            print('RESERVASJON NEI: %s.%s' % (why, ' Lukk #%d og ta et annet steg, eller vent til den andre er ferdig.' % a.reserver if mine else '')); return 1
        print('RESERVASJON OK: #%d har %s' % (a.reserver, ', '.join(planlagt(mine.get('body'))))); return 0
    for p in prs:
        if ours(p) and klasse(p) in ('middels', 'hoy'):
            p['files'] = [f['filename'] for f in gh('repos/%s/pulls/%d/files?per_page=100' % (REPO, p['number'])) or []]
    d = decide(prs, now)
    if a.filer:
        sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..', 'ci'))
        import risiko
        k = a.klasse or risiko.classify(a.filer)['klasse']
        fri = patch_now(a.filer, d['filer'])
        ok = allows(d, k, a.filer, fri)
        overlap = sorted((set(a.filer) - set(fri)) & set(d['filer']))
        print(('PR TILLATT' if ok else 'PR STENGT') + ' (risiko %s%s%s)' % (k, ('; rører filer som venter i en åpen PR: ' + ', '.join(overlap)) if overlap else '',
              ('; %s venter i en åpen PR, men rettingen legger bare til en hel ny oppføring der, og den slipper gjennom' % fri[0]) if fri else ''))
        return 0 if ok else 1
    closed = []
    if a.lukk:
        for p in d['lukk']:
            try: close(p); closed.append(p['number'])
            except Exception as e: print('FEIL: kunne ikke lukke #%d: %s' % (p['number'], e))
    for p in d['blokkert_av']: print('venter på Jonas (under %d t, %s): #%d %s' % (FRIST_T, klasse(p), p['number'], p.get('title', '')))
    for p in d['lukk']: print('%s etter %d t: #%d %s' % ('lukket' if p['number'] in closed else 'skal lukkes', FRIST_T, p['number'], p.get('title', '')))
    print('lav: fri. høy: %s. middels: %s (%d ledige av %d).' % ('fri' if d['hoy'] else 'stengt', 'fri' if d['middels'] else 'full', d['middels_ledig'], MIDDELS_MAX))
    print('PR-LÅS ' + json.dumps({'lav': True, 'hoy': d['hoy'], 'middels': d['middels'], 'middels_ledig': d['middels_ledig'], 'filer': d['filer'],
                                  'blokkert_av': [p['number'] for p in d['blokkert_av']], 'lukk': [p['number'] for p in d['lukk']], 'lukket': closed}))
    return 0


if __name__ == '__main__':
    sys.exit(main())
