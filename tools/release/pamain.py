#!/usr/bin/env python3
"""A fix laid alone on main, the same way in every job that needs the tree (steg 239, 11.12.2026).

.github/workflows/autofix.yml tries a merged fix on what the players have before it goes out alone: main's commit with the fix's
merge commit picked onto it (the branch slipp/auto-<PR>). From steg 239 that trial runs on several machines, as the tests on the
pull request do, and each of them, and the job that releases, lays the fix on main itself. This is that one step, so the jobs
cannot differ in it:

    python3 tools/release/pamain.py <the fix's commit> <main's commit> --pr N [--dir <the checkout>] [--origin <where to fetch from>]

In the checkout (default: here): no link and no submodule anywhere in the fix's commit (the repository has none, and nothing is
checked out or written through one), the branch slipp/auto-<PR> at main's commit, the fix picked onto it, and when only the patch
notes stand in the way, tools/release/patchplukk.py (the copy beside this file). Prints the tree of the result on the last line
(TRE <sha>) and exits 0; 3 when the fix does not apply to main (the pick is taken back), 4 for a link or a submodule, 2 for
anything else. Only git: nothing of the fix is run.
"""
import argparse, os, re, subprocess, sys

HER = os.path.dirname(os.path.abspath(__file__))
SHA = re.compile(r'^[0-9a-f]{40}$')


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('fix'); ap.add_argument('main'); ap.add_argument('--pr', required=True); ap.add_argument('--dir', default='.'); ap.add_argument('--origin', default='origin')
    a = ap.parse_args()
    if not (SHA.fullmatch(a.fix) and SHA.fullmatch(a.main) and re.fullmatch(r'[0-9]{1,9}', a.pr)): print('pamain: the commits and the pull request must be whole commit ids and a number'); return 2
    d = os.path.abspath(a.dir)
    def git(*x, check=True):
        p = subprocess.run(['git', '-c', 'user.name=github-actions[bot]', '-c', 'user.email=41898282+github-actions[bot]@users.noreply.github.com', '-c', 'commit.gpgsign=false'] + list(x), cwd=d, capture_output=True, text=True)
        if check and p.returncode: raise RuntimeError('git %s: %s' % (' '.join(x[:3]), (p.stderr or p.stdout).strip()[:300]))
        return p
    try:
        for c in (a.fix, a.main):
            if git('cat-file', '-e', c + '^{commit}', check=False).returncode: git('fetch', '-q', a.origin, c)
        if any(l[:6] in ('120000', '160000') for l in git('ls-tree', '-r', a.fix).stdout.split('\n')): print('pamain: the fix\'s tree has a link or a submodule'); return 4
        git('checkout', '-q', '-f', '-B', 'slipp/auto-' + a.pr, a.main)
        p = git('cherry-pick', '-x', a.fix, check=False); print((p.stdout + p.stderr).strip()[-400:])
        if p.returncode:
            pp = subprocess.run([sys.executable, os.path.join(HER, 'patchplukk.py'), a.fix], cwd=d, capture_output=True, text=True)
            print((pp.stdout + pp.stderr).strip()[-400:])
            if pp.returncode:
                git('cherry-pick', '--abort', check=False); print('pamain: the fix does not apply to main'); return 3
        if git('rev-parse', 'HEAD^').stdout.strip() != a.main: print('pamain: the result is not one commit on main'); return 2
        print('TRE ' + git('rev-parse', 'HEAD^{tree}').stdout.strip()); return 0
    except RuntimeError as e:
        print('pamain: %s' % e); return 2


if __name__ == '__main__':
    sys.exit(main())
