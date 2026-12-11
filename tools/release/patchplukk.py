#!/usr/bin/env python3
"""A fix picked onto main alone, when only the patch notes stand in its way (steg 225, 11.12.2026).

.github/workflows/autofix.yml picks an automatic fix onto main (slipp/auto-<PR>) so it can go to the players alone. Every fix adds
its own entry near the top of PATCH (src/js/ui/phone/07-patch.js), and so does nearly everything else in the working branch: the
lines round the new entry are notes of things not released yet, main does not have them, and git cannot place the entry. Six fixes
were stopped by that and nothing else from 28.11 to 09.12.2026 (#243, #257, #330, #338, #462, #464: each with one conflict, in this
file, and none in the code), «den bygger på noe som ikke er sluppet ennå», and waited for the next release.

Run in the repository while that cherry-pick stands in conflict:

    python3 tools/release/patchplukk.py <the fix's commit>     exit 0: the entry is placed and the pick is finished; 1: left as it was
    python3 tools/release/patchplukk.py --selftest

It finishes the pick only when all of this holds, and otherwise touches nothing (the workflow then stops the fix as before):
- the patch notes are the only file in conflict;
- what the fix does to that file is to add lines in one place and take none away;
- the lines are whole entries of PATCH: the first a header (['id', 'dd.mm.yyyy', …, [), the last closing its entry (]]],), every header
  among them with an id main's notes do not have.
Main's own file is then kept as it is, with the fix's lines put in above its first entry (the newest first). Nothing of the working
branch's other notes comes along. The gate against main, the build, the trial on /auto/ and the tests come after this in the workflow,
on the result.

From steg 238 (11.12.2026) a new note is a file of its own (src/js/ui/phone/patch/<id>.json, tools/ci/patchfil.py), which git places
without help: a fix written that way never comes here, and neither does its way back. What follows is for the notes still written
into the list (pull requests opened before the step, and the steps' own).

The other way, main back into the working branch after a fix has gone out alone (steg 237, 11.12.2026; «main tilbake i
arbeidsgrenen» in .github/workflows/slipp.yml). The fix lies on the working branch already (it was merged there first), so the only
thing main can have that the working branch has not, is where the fix's own entry stands. When another fix has laid its entry at the
top of the working branch's notes meanwhile, git cannot merge the two (#558 and #538, 11.12.2026: the first fix that went out
without a click, and the last step of «Slipp» was red). Run in the repository while that merge stands in conflict:

    python3 tools/release/patchplukk.py --tilbake <main's commit> [-m <the merge's message>]     exit 0: merged; 1: left as it was

It finishes the merge only when the patch notes are the only file in conflict, every entry of main's PATCH stands unchanged in the
working branch's, and the two files are the same but for their entries. The working branch's file is then kept byte for byte (its
order of the entries; main's order would be a file nobody has tested). Nothing that is not on the working branch already comes of
it. Anything else: the merge is left in conflict for the workflow to abort, and a person merges by hand, as before.
"""
import os, re, subprocess, sys

FILE = 'src/js/ui/phone/07-patch.js'
HEAD = re.compile(r"^\s*\['([a-z0-9][a-z0-9-]*)', '\d\d\.\d\d\.\d{4}', .*, \[\s*$")
LINE = re.compile(r"^\s*\[.*\](,|\]\],)\s*$")


def added(diff):
    """The lines a unified diff (-U0) of the one file adds, or None when it is not «lines added in one place, none taken away»."""
    hunks = 0; out = []
    for l in diff.split('\n'):   # (only on \n: splitlines also splits on CR, U+2028 and more, and the rest of such a line was dropped)
        if l.startswith('@@'): hunks += 1
        elif l.startswith('+++') or l.startswith('---') or not hunks: continue
        elif l.startswith('-'): return None
        elif l.startswith('+'): out.append(l[1:])
    return out if hunks == 1 and out else None


def place(ours, lines):
    """Main's patch notes with the fix's whole entries above its first entry, or None when the lines are not whole new entries."""
    if not lines or not HEAD.match(lines[0]) or not lines[-1].rstrip().endswith(']]],'): return None
    ids = []; open_ = False
    for l in lines:
        m = HEAD.match(l)
        if m:
            if open_: return None
            ids.append(m.group(1)); open_ = True
        elif not open_ or not LINE.match(l): return None
        if l.rstrip().endswith(']]],'): open_ = False
    if open_ or any("['%s'," % i in ours for i in ids): return None
    L = ours.split('\n')
    at = next((k for k, l in enumerate(L) if HEAD.match(l)), None)
    if at is None or not any(re.match(r'^\s*const PATCH = \[\s*$', l) for l in L[:at]): return None
    return '\n'.join(L[:at] + lines + L[at:])


def git(*a, check=True):
    p = subprocess.run(['git'] + list(a), capture_output=True)   # (bytes, decoded as they are: no line break is translated)
    ut, err = (x.decode('utf-8', 'surrogateescape') for x in (p.stdout, p.stderr))
    if check and p.returncode != 0: raise RuntimeError('git %s: %s' % (' '.join(a[:3]), (err or ut).strip()[:300]))
    return ut


def run(sha):
    un = [f for f in git('diff', '--name-only', '--diff-filter=U').split('\n') if f]
    if un != [FILE]: print('patchplukk: the conflict is not in the patch notes alone: %s' % ', '.join(un)[:300]); return 1
    lines = added(git('diff', '-U0', sha + '^', sha, '--', FILE))
    if lines is None: print('patchplukk: the fix does more to the patch notes than add lines in one place'); return 1
    new = place(git('show', 'HEAD:' + FILE), lines)
    if new is None: print('patchplukk: the fix\'s lines are not whole new entries of PATCH'); return 1
    with open(FILE, 'w', encoding='utf-8', newline='') as f: f.write(new)
    git('add', '--', FILE)
    git('-c', 'core.editor=true', 'cherry-pick', '--continue')
    got = added(git('diff', '-U0', 'HEAD^', 'HEAD', '--', FILE))
    if got != lines:   # (cannot happen by the way it is made; were it to, the pick is taken back and the fix stopped as before)
        git('reset', '-q', '--keep', 'HEAD^'); print('patchplukk: the result is not main\'s notes plus the fix\'s lines'); return 1
    print('patchplukk: the fix\'s %d lines of patch notes placed at the top of main\'s (the only conflict)' % len(lines)); return 0


def entries(text):
    """(entries, frame, place) of a patch notes file: {id: the entry's lines, from its header to the line that closes it}, the
    file's other lines in order, and {id: how many of those other lines stand before the entry}. Only a whole entry in the form
    new notes have is an entry: a header, lines that are each a pair, and the last of them closing it (]]],). Everything else is
    frame, line for line: the frame of the file, and the older entries, which close on a line of their own (from pub-poker2-051226
    down in the real file; the first form of this reader gave up on them, 206 places, so the rule never held on the real
    repository: the coordinator's check of steg 237). Frame lines are compared exactly and in order, so nothing is lost by it.
    None only when an id stands twice among the entries."""
    out, frame, place, L, k = {}, [], {}, text.split('\n'), 0
    while k < len(L):
        m = HEAD.match(L[k]); n = k + 1
        if m:
            while n < len(L) and not HEAD.match(L[n]) and LINE.match(L[n]) and not L[n - 1].rstrip().endswith(']]],'): n += 1
            if n > k + 1 and L[n - 1].rstrip().endswith(']]],'):
                if m.group(1) in out: return None
                out[m.group(1)] = L[k:n]; place[m.group(1)] = len(frame); k = n; continue
        frame.append(L[k]); k += 1
    return out, frame, place


def tilbake_ok(main, ours, base):
    """'' when the working branch's patch notes (ours) can stand as they are after main is merged back, else why not. base is the
    file where the two branches parted. What main has done since then must be to add whole entries and nothing else: every entry
    of the base stands unchanged and in its place on main, and the rest of main's file is the base's, line for line. A main that
    has taken an entry away or changed one is a fix taken back (the canary's revert), and keeping the working branch's notes then
    would leave the note of a fix whose code is gone. And every entry main has added stands in the working branch's file, line for
    line and in the same place among the file's other lines. What the working branch itself has done to its notes meanwhile (a
    line added to an entry not released yet, as planly-111226 on the day of #558) is its own, and stays."""
    M, O, B = entries(main), entries(ours), entries(base)
    if M is None or O is None or B is None: return 'the patch notes have the same id twice'
    if not M[0]: return 'main\'s patch notes have no entries'
    for i, lines in B[0].items():
        if M[0].get(i) != lines or M[2][i] != B[2][i]: return 'main has taken away, changed or moved the entry %s since the branches parted' % i
    if M[1] != B[1]: return 'main has changed the patch notes outside whole new entries since the branches parted'
    # (and the order: the base's entries stand in the base's order on main, and the ones main has added in the same order on the
    # working branch. Two neighbours with no other line between them have the same place, so the place alone does not see a swap)
    if [i for i in M[0] if i in B[0]] != list(B[0]): return 'main has changed the order of the entries since the branches parted'
    nye = [i for i in M[0] if i not in B[0]]
    if [i for i in O[0] if i in nye] != [i for i in nye if i in O[0]]: return 'the entries main has added do not stand in the same order on the working branch'
    for i, lines in M[0].items():
        if i in B[0]: continue
        if i not in O[0]: return 'the entry %s on main is not in the working branch\'s notes' % i
        if O[0][i] != lines: return 'the entry %s is not the same on main and on the working branch' % i
        if O[2][i] != M[2][i]: return 'the entry %s does not stand in the same place on main and on the working branch' % i
    return ''


def en_base(ut):
    """The one merge base in the output of `git merge-base --all`, or '' when there are none or more than one. With a crossing
    history git names several, and which one a plain merge-base gives hangs on the commits' dates: read against the wrong one, a
    main that has taken a fix back could look like a main that has only added (the coordinator's check of steg 237). The usual
    flow has one: main only moves forward, and the fixes are picked onto it."""
    b = [l.strip() for l in (ut or '').split('\n') if l.strip()]
    return b[0] if len(b) == 1 else ''


def run_tilbake(sha, msg):
    un = [f for f in git('diff', '--name-only', '--diff-filter=U').split('\n') if f]
    if un != [FILE]: print('patchplukk: the conflict is not in the patch notes alone: %s' % ', '.join(un)[:300]); return 1
    if git('rev-parse', 'MERGE_HEAD').strip() != git('rev-parse', sha + '^{commit}').strip(): print('patchplukk: the merge that stands is not of %s' % sha); return 1
    ours = subprocess.run(['git', 'show', 'HEAD:' + FILE], capture_output=True, check=True).stdout
    main = subprocess.run(['git', 'show', sha + ':' + FILE], capture_output=True, check=True).stdout
    mb = en_base(git('merge-base', '--all', 'HEAD', sha))
    if not mb: print('patchplukk: main and the working branch have no one commit where they parted (a crossing history): not merged by itself'); return 1
    base = subprocess.run(['git', 'show', mb + ':' + FILE], capture_output=True, check=True).stdout
    why = tilbake_ok(main.decode('utf-8'), ours.decode('utf-8'), base.decode('utf-8'))
    if why: print('patchplukk: ' + why); return 1
    if os.path.islink(FILE): print('patchplukk: the patch notes are a link'); return 1
    with open(FILE, 'wb') as f: f.write(ours)
    git('add', '--', FILE)
    git('-c', 'core.editor=true', 'commit', '-q', '--no-edit', *(['-m', msg] if msg else []))
    # (cannot be otherwise by the way it is made; were it, the merge is taken back and the workflow stops as before)
    if subprocess.run(['git', 'diff', '--quiet', 'HEAD^1', 'HEAD', '--', FILE]).returncode != 0 or git('rev-parse', 'HEAD^2').strip() != git('rev-parse', sha + '^{commit}').strip():
        git('reset', '-q', '--keep', 'HEAD^1'); print('patchplukk: the result is not the working branch\'s own notes'); return 1
    print('patchplukk: main merged back with the working branch\'s own patch notes, byte for byte (%d entries of main\'s, all of them there already; the only conflict)' % len(entries(main.decode('utf-8'))[0])); return 0


def wf_steg(wf, navn):
    """The script of the step `navn` in a workflow's text (its run: | block), with the workflow's own expressions made plain text."""
    L = wf.split('\n'); i = next(n for n, l in enumerate(L) if l.strip() == '- name: ' + navn)
    j = next(n for n in range(i, len(L)) if L[n].strip() == 'run: |'); ind = len(L[j]) - len(L[j].lstrip()) + 2
    out = []
    for l in L[j + 1:]:
        if l.strip() and len(l) - len(l.lstrip()) < ind: break
        out.append(l[ind:])
    return re.sub(r'\$\{\{[^}]*\}\}', 'x/y', '\n'.join(out)) + '\n'


WORK = 'ccr-5e1ba2f4-pusvyd'


def tilbakeprove(rot, tilfelle, gren='slipp/auto-1', apen_sak=False):
    """The step «main tilbake i arbeidsgrenen» of rot's slipp.yml run as bash runs it, with real git, in folders made here (steg
    237): a repository with main and the working branch, a fix that lies on both, and what `tilfelle` adds. Returns {rc, moved:
    whether the working branch on the remote moved, tree_same: its tree is the one it had, main_in: main is merged in, gh: the
    calls to GitHub, out}. Cases: 'to' (another fix laid its entry at the top of the working branch's notes: the collision of
    #558), 'mangler' (main has an entry the working branch has not), 'endret' (a line inside the fix's entry differs),
    'annen' (another file is in conflict as well), 'ren' (no conflict at all), 'revert' (main is a fix taken back: its entry and its code
    are gone from main, and the working branch has laid a newer entry above it). gren: the branch that was released. apen_sak:
    GitHub answers that an issue of an earlier stop is open."""
    import shutil, tempfile
    d = tempfile.mkdtemp(prefix='tilbake-'); o, w, b = os.path.join(d, 'origin.git'), os.path.join(d, 'w'), os.path.join(d, 'bin')
    try:
        g = lambda *a, cwd=w: subprocess.run(['git', '-c', 'user.name=t', '-c', 'user.email=t@t', '-c', 'commit.gpgsign=false', '-c', 'init.defaultBranch=main'] + list(a), cwd=cwd, capture_output=True, text=True, check=True).stdout.strip()
        os.makedirs(w); os.makedirs(b); g('init', '-q', '--bare', o, cwd=d); g('init', '-q'); g('remote', 'add', 'origin', o)
        E = lambda i, t='a': "    ['%s', '11.12.2026', 'A', 'A', [\n       ['%s', 'b']]]," % (i, t)
        fil = lambda *es: '  const PATCH = [\n' + '\n'.join(es) + '\n  ];\n'
        def skriv(f, t): os.makedirs(os.path.dirname(os.path.join(w, f)), exist_ok=True); open(os.path.join(w, f), 'w', encoding='utf-8').write(t)
        skriv(FILE, fil(E('gammel-011226'))); skriv('kode.js', 'a\n'); skriv('annen.txt', 'a\n')
        skriv('tools/release/patchplukk.py', open(os.path.join(rot, 'tools', 'release', 'patchplukk.py'), encoding='utf-8').read())
        if tilfelle == 'revert': skriv(FILE, fil(E('rutefane-111226'), E('gammel-011226'))); skriv('kode.js', 'b\n')   # (the fix is out, and merged back)
        g('add', '-A'); g('commit', '-q', '-m', 'main'); g('branch', '-M', 'main'); g('checkout', '-q', '-b', WORK)
        if tilfelle != 'ren': skriv(FILE, fil(E('lagerfullt-111226'), E('gammel-011226')))
        if tilfelle == 'annen': skriv('annen.txt', 'arbeidsgrenen\n')
        skriv('uslippet.js', 'x\n'); g('add', '-A'); g('commit', '-q', '-m', 'noe som ikke er sluppet')
        ny = [E('rutefane-111226')] + ([E('lagerfullt-111226')] if tilfelle != 'ren' else []) + [E('gammel-011226')]
        if tilfelle == 'revert': ny = [E('lagerfullt-111226'), E('rutefane-111226'), E('gammel-011226')]
        skriv(FILE, fil(*ny)); skriv('kode.js', 'b\n'); g('add', '-A'); g('commit', '-q', '--allow-empty', '-m', 'rettingen')
        g('checkout', '-q', 'main')   # (the fix alone on main, as autofix.yml lays it there: its entry at the top of main's notes)
        skriv(FILE, fil(E('rutefane-111226', 'annet' if tilfelle == 'endret' else 'a'), *([E('bare-main-111226')] if tilfelle == 'mangler' else []), E('gammel-011226'))); skriv('kode.js', 'b\n')
        if tilfelle == 'revert': skriv(FILE, fil(E('gammel-011226'))); skriv('kode.js', 'a\n')   # (the canary took the fix back)
        if tilfelle == 'annen': skriv('annen.txt', 'main\n')
        g('add', '-A'); g('commit', '-q', '-m', 'rettingen alene'); sha = g('rev-parse', 'HEAD')
        g('push', '-q', 'origin', 'main', WORK); g('branch', '-q', gren, 'main'); g('checkout', '-q', gren); for0 = g('rev-parse', 'origin/' + WORK)
        logg = os.path.join(d, 'gh.txt')
        # (gh played: every call written down; asked for the open issues it answers 7 when one is said to be open, as --jq would)
        for navn, body in (('gh', 'echo "gh $*" >> "%s"\ncase "$*" in *"issues?state=open"*) %s;; esac' % (logg, 'echo 7' if apen_sak else ':')), ('sleep', 'exit 0')):
            open(os.path.join(b, navn), 'w').write('#!/bin/sh\n%s\n' % body); os.chmod(os.path.join(b, navn), 0o755)
        open(os.path.join(d, 's.sh'), 'w').write(wf_steg(open(os.path.join(rot, '.github', 'workflows', 'slipp.yml'), encoding='utf-8').read(), 'main tilbake i arbeidsgrenen'))
        e = dict(os.environ, PATH=b + os.pathsep + os.environ.get('PATH', ''), SHA=sha, GREN=gren, GH_TOKEN='x', GITHUB_REPOSITORY='x/y', GITHUB_STEP_SUMMARY=os.path.join(d, 'summary'),
                 RUNNER_TEMP=d, GITHUB_SERVER_URL='https://x', GITHUB_RUN_ID='1', GIT_AUTHOR_NAME='t', GIT_AUTHOR_EMAIL='t@t', GIT_COMMITTER_NAME='t', GIT_COMMITTER_EMAIL='t@t')
        p = subprocess.run([shutil.which('bash') or 'bash', '-e', os.path.join(d, 's.sh')], cwd=w, env=e, capture_output=True, text=True)
        na = g('rev-parse', WORK, cwd=o)
        return {'rc': p.returncode, 'moved': na != for0, 'tree_same': g('rev-parse', na + '^{tree}', cwd=o) == g('rev-parse', for0 + '^{tree}', cwd=o),
                'main_in': subprocess.run(['git', 'merge-base', '--is-ancestor', sha, na], cwd=o).returncode == 0,
                'gh': open(logg).read().splitlines() if os.path.exists(logg) else [], 'out': (p.stdout + p.stderr)[-400:]}
    finally: shutil.rmtree(d, ignore_errors=True)


def selftest():
    bad = []
    def eq(what, got, want):
        if got != want: bad.append(what); print('FEIL %s: %r != %r' % (what, got, want))
    ours = "  // notes\n  const PATCH = [\n    ...(x ? [['vhf-1', '10.12.2026', 'A', 'A', [\n       ['a', 'a']]]] : []),\n    ['sjo-081226', '08.12.2026', 'Sjø', 'Sea', [\n       ['a', 'b'],\n       ['c', 'd']]],\n  ];\n"
    ny = ["    ['nodkart-091226', '09.12.2026', 'Nød', 'Distress', [", "       ['Når en båt [kaller], står den.', 'When a boat calls.']]],"]
    got = place(ours, ny)
    eq('the entry goes in above main\'s first entry, and the rest is main\'s own', got, ours.replace("    ['sjo-081226'", '\n'.join(ny) + "\n    ['sjo-081226'"))
    eq('two whole entries go in together', place(ours, ny + [l.replace('nodkart', 'annet') for l in ny]) is not None, True)
    eq('an entry main already has is not put in twice', place(got, ny), None)
    eq('a line added to an entry of the working branch is not an entry', place(ours, ["       ['en linje til', 'one more line'],"]), None)
    eq('an entry that is not closed is left', place(ours, ny[:1] + ["       ['a', 'b'],"]), None)
    eq('lines after the entry is closed are left', place(ours, ny + ["       ['a', 'b'],"]), None)
    eq('a file that is not the patch notes is left', place("const X = [\n    ['a-1', '01.01.2026', 'A', 'A', [\n       ['a', 'b']]],\n];", ny), None)
    d = "diff --git a/f b/f\n--- a/f\n+++ b/f\n@@ -2,0 +3,2 @@\n+" + ny[0] + "\n+" + ny[1] + "\n"
    eq('the added lines of a diff', added(d), ny)
    eq('a diff that takes a line away is not «lines added»', added(d + "@@ -9 +10,0 @@\n-    gammel\n"), None)
    eq('nor one that adds in two places', added(d + "@@ -20,0 +23 @@\n+    ny\n"), None)
    eq('nor one that does nothing to the file', added(''), None)
    # ---------- steg 237: main back into the working branch ----------
    E = lambda i, t='a': ["    ['%s', '11.12.2026', 'A', 'A', [" % i, "       ['%s', 'b'],", "       ['c', 'd']]],"] if t is None else ["    ['%s', '11.12.2026', 'A', 'A', [" % i, "       ['%s', 'b']]]," % t]
    F = lambda *es: '\n'.join(['  // notes', '  const PATCH = ['] + [l for e in es for l in e] + ['  ];', ''])
    rf, lf, g0 = E('rutefane-111226'), E('lagerfullt-111226'), E('gammel-011226')
    eq('the entries and the frame of a file', (sorted(entries(F(rf, g0))[0]), entries(F(rf, g0))[1]), (['gammel-011226', 'rutefane-111226'], ['  // notes', '  const PATCH = [', '  ];', '']))
    eq('two fixes each with an entry at the top (#558): the working branch\'s notes stand', tilbake_ok(F(rf, g0), F(rf, lf, g0), F(g0)), '')
    eq('whatever the order on the working branch', tilbake_ok(F(rf, g0), F(lf, rf, g0), F(g0)), '')
    eq('an entry on main that the working branch has not', bool(tilbake_ok(F(rf, E('bare-main-111226'), g0), F(rf, lf, g0), F(g0))), True)
    eq('a line inside an entry that differs', bool(tilbake_ok(F(E('rutefane-111226', 'annet'), g0), F(rf, lf, g0), F(g0))), True)
    eq('main has changed the file outside whole new entries', bool(tilbake_ok(F(rf, g0).replace('// notes', '// other notes'), F(rf, lf, g0), F(g0))), True)
    eq('the working branch has added a line to one of its own entries meanwhile (planly-111226, the day of #558): its own, and it stays', tilbake_ok(F(rf, g0), F(rf, lf, E('gammel-011226', None)), F(g0)), '')
    eq('an id twice, no entries', (entries(F(rf, rf)), bool(tilbake_ok(F(), F(rf), F()))), (None, True))
    # the coordinator's check of steg 237: the real file has entries in an older form, closed on a line of their own. They are frame,
    # compared line for line, and the reader does not give up on them
    eldre = ["    ['pub-poker2-051226', '05.12.2026', 'A', 'A', [", "      ['a', 'b'],", "      ['c', 'd']", "    ]],"]
    eq('an entry in the older form is frame, and the new ones beside it are still entries', (sorted(entries(F(rf, eldre, g0))[0]), entries(F(rf, eldre, g0))[1][2:6]), (['gammel-011226', 'rutefane-111226'], eldre))
    eq('an entry that is not closed is frame too', (sorted(entries(F(rf[:1], g0))[0]), rf[0] in entries(F(rf[:1], g0))[1]), (['gammel-011226'], True))
    eq('two fixes at the top of a file with older entries below', tilbake_ok(F(rf, eldre, g0), F(rf, lf, eldre, g0), F(eldre, g0)), '')
    eq('an older entry changed on main: not merged by itself', bool(tilbake_ok(F(rf, [l.replace("'c'", "'x'") for l in eldre], g0), F(rf, lf, eldre, g0), F(eldre, g0))), True)
    eq('an older entry changed on the working branch only: its own', tilbake_ok(F(rf, eldre, g0), F(rf, lf, [l.replace("'c'", "'x'") for l in eldre], g0), F(eldre, g0)), '')
    eq('an entry main has moved past a frame line: not kept where it stood', (bool(tilbake_ok(F(g0, eldre, rf), F(lf, rf, g0, eldre), F(g0, eldre))), bool(tilbake_ok(F(eldre, g0), F(lf, g0, eldre), F(g0, eldre)))), (True, True))
    eq('one merge base, or none: a crossing history is not merged by itself', (en_base('a' * 40 + '\n'), en_base('a' * 40 + '\n' + 'b' * 40 + '\n'), en_base(''), "en_base(git('merge-base', '--all'," in open(os.path.abspath(__file__), encoding='utf-8').read()), ('a' * 40, '', '', True))
    eq('main alone has swapped two entries that stood there: not merged by itself', bool(tilbake_ok(F(rf, lf, g0), F(rf, g0, lf), F(g0, lf))), True)
    eq('two entries main has added stand the other way round on the working branch: not merged by itself', bool(tilbake_ok(F(rf, E('kart-111226'), g0), F(E('kart-111226'), rf, g0), F(g0))), True)
    egen = open(os.path.join(ROOT, FILE), encoding='utf-8').read(); ee = entries(egen)
    eq('the repository\'s own patch notes are read: entries at the top, and nothing of the file lost', (ee is not None and len(ee[0]) >= 100, ee is not None and sum(len(v) for v in ee[0].values()) + len(ee[1]) == len(egen.split('\n'))), (True, True))
    # the real three of #558 (the working branch, main and their merge base, 11.12.2026), when the clone has them: yes, and the hand
    # merge a4475f1e kept the working branch's file byte for byte, as the rule does
    vis = lambda r: subprocess.run(['git', 'show', r + ':' + FILE], cwd=ROOT, capture_output=True)
    tre = [vis(r) for r in ('4003559e', 'c2d4d7d2', 'aa0b397d', 'a4475f1e')]
    if all(p.returncode == 0 for p in tre):
        eq('the real files of #558: the rule says yes', tilbake_ok(*[p.stdout.decode('utf-8') for p in tre[:3]]), '')
        eq('and the hand merge of that day is the working branch\'s file byte for byte', tre[3].stdout == tre[1].stdout, True)
    else: print('--   the commits of #558 are not in this clone: the real three are not tried')
    eq('main has taken an entry away since the branches parted (a fix taken back): not merged by itself', (bool(tilbake_ok(F(g0), F(lf, rf, g0), F(rf, g0))), bool(tilbake_ok(F(E('rutefane-111226', 'annet'), g0), F(lf, rf, g0), F(rf, g0)))), (True, True))
    # the step of slipp.yml itself, run with real git
    r = tilbakeprove(ROOT, 'to')
    eq('the step: two clean entries at the top are merged by itself, and nothing new comes of it (%s)' % r['out'][-200:], (r['rc'], r['moved'], r['tree_same'], r['main_in']), (0, True, True, True))
    r = tilbakeprove(ROOT, 'to', apen_sak=True)
    eq('the step: the issue of an earlier stop is closed when the merge holds', (r['rc'], [c for c in r['gh'] if '-X PATCH' in c and 'issues/7' in c and 'state=closed' in c] != []), (0, True))
    r = tilbakeprove(ROOT, 'mangler', apen_sak=True)
    eq('the step: a stop while the issue is open is a comment on it, not a second issue', ([c for c in r['gh'] if 'issues/7/comments' in c] != [], [c for c in r['gh'] if '-f title=' in c]), (True, []))
    r = tilbakeprove(ROOT, 'revert', gren='slipp/kanari-tilbake-1')
    eq('the step: a fix the canary took back is never merged by itself with its note left standing (%s)' % r['out'][-160:], (r['rc'], r['moved']), (1, False))
    r = tilbakeprove(ROOT, 'revert')
    eq('the step: nor when the branch is named as a fix alone (main has taken an entry away)', (r['rc'], r['moved']), (1, False))
    r = tilbakeprove(ROOT, 'to', gren='slipp/kanari-tilbake-1')
    eq('the step: the rule is for a fix released alone only, not for the canary\'s revert', (r['rc'], r['moved']), (1, False))
    for t in ('mangler', 'endret', 'annen'):
        r = tilbakeprove(ROOT, t)
        eq('the step, %s: stops as before, the working branch untouched, and an issue says so' % t, (r['rc'], r['moved'], any('/issues' in c and ('-X POST' in c) for c in r['gh'])), (1, False, True))
    r = tilbakeprove(ROOT, 'ren')
    eq('the step: a merge without a conflict goes as before', (r['rc'], r['moved'], r['main_in']), (0, True, True))
    print('patchplukk --selftest: %s' % ('%d FEIL' % len(bad) if bad else 'OK'))
    return 1 if bad else 0


ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

if __name__ == '__main__':
    if '--selftest' in sys.argv: sys.exit(selftest())
    if len(sys.argv) in (3, 5) and sys.argv[1] == '--tilbake' and (len(sys.argv) == 3 or sys.argv[3] == '-m'):
        try: sys.exit(run_tilbake(sys.argv[2], sys.argv[4] if len(sys.argv) == 5 else ''))
        except Exception as e: print('patchplukk: %s' % str(e)[:400]); sys.exit(1)
    if len(sys.argv) != 2: print(__doc__); sys.exit(2)
    try: sys.exit(run(sys.argv[1]))
    except Exception as e: print('patchplukk: %s' % str(e)[:400]); sys.exit(1)
