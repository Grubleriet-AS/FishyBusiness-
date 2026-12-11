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
"""
import re, subprocess, sys

FILE = 'src/js/ui/phone/07-patch.js'
HEAD = re.compile(r"^\s*\['([a-z0-9][a-z0-9-]*)', '\d\d\.\d\d\.\d{4}', .*, \[\s*$")
LINE = re.compile(r"^\s*\[.*\](,|\]\],)\s*$")


def added(diff):
    """The lines a unified diff (-U0) of the one file adds, or None when it is not «lines added in one place, none taken away»."""
    hunks = 0; out = []
    for l in diff.splitlines():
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
    p = subprocess.run(['git'] + list(a), capture_output=True, text=True)
    if check and p.returncode != 0: raise RuntimeError('git %s: %s' % (' '.join(a[:3]), (p.stderr or p.stdout).strip()[:300]))
    return p.stdout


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
    print('patchplukk --selftest: %s' % ('%d FEIL' % len(bad) if bad else 'OK'))
    return 1 if bad else 0


if __name__ == '__main__':
    if '--selftest' in sys.argv: sys.exit(selftest())
    if len(sys.argv) != 2: print(__doc__); sys.exit(2)
    try: sys.exit(run(sys.argv[1]))
    except Exception as e: print('patchplukk: %s' % str(e)[:400]); sys.exit(1)
