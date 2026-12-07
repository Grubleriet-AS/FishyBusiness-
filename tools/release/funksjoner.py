#!/usr/bin/env python3
"""The Edge Functions a release changes, and which of them are already out in production (07.12.2026).

Jonas 07.12.2026, after a release had stood six days: «rett porten». Until then tools/release/slipp.py stopped the night's release on
every changed Edge Function and on any change in supabase/functions/_shared/, with no way to tell it that the function was out: «en
endret funksjon eller _shared/ kan ikke skilles fra den gamle der, og venter som før». shop-checkout was deployed on 07.12 at 01:25, and
the gate still said «venter på Jonas», and would have said so every night until a release was started by hand.

Two things here:

- **What a release changes.** A function is its own folder and the files of _shared/ it imports (followed through their own imports).
  Its fingerprint is a hash over those files' paths and contents at a commit. A function is changed by a release when its fingerprint
  at the head is not the one at the base; a change in _shared/ changes only the functions that import the changed file.
- **What is out.** tools/release/funksjoner-ute.json holds, for each function, the fingerprint of the source that was deployed to
  production. The gate reads the file **from the commit being released**. A changed function whose fingerprint at the head is the one
  in the file does not stop the release; any later change to it or to what it imports gives another fingerprint, and it waits again.

The file is written by `ute` below, by Jonas or a session with him, **after the deploy, and after the source in production has been
read back** (the Supabase tool get_edge_function, or the dashboard) and seen to be the one in the repository. A routine never writes
it and never deploys: tools/release/ is `hoy` in tools/ci/risiko.py, so a change to the file from an automatic fix is a pull request for
Jonas. The file says what was done; it does not deploy anything.

    python3 tools/release/funksjoner.py                         the functions at HEAD: fingerprint, and whether the file has it
    python3 tools/release/funksjoner.py ute <navn> [--versjon N] [--commit REF] [--tid UTC]
                                                                write <navn> into the file as out, with the fingerprint at REF (HEAD)
    python3 tools/release/funksjoner.py --selftest              the checks of this file
"""
import argparse, datetime, hashlib, json, os, posixpath, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FN = 'supabase/functions/'
SHARED = '_shared'
RECORD = 'tools/release/funksjoner-ute.json'
# a relative import or export in a function's source: from './x', from '../_shared/x', import('./x'), import './x'
IMPORT = re.compile(r'''(?:\bfrom\s*|\bimport\s*\(\s*|\bimport\s+)['"](\.{1,2}/[^'"]+)['"]''')


def git(*a):
    r = subprocess.run(['git'] + list(a), cwd=ROOT, capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else ''


def tree(ref):
    """{path: blob id} of every file under supabase/functions/ at the commit."""
    out = {}
    for l in git('ls-tree', '-r', ref, '--', FN).splitlines():
        meta, _, path = l.partition('\t')
        p = meta.split()
        if len(p) == 3 and p[1] == 'blob': out[path] = p[2]
    return out


def names(t):
    """The functions of a tree (tree()): the folders under supabase/functions/, without _shared."""
    return sorted({p[len(FN):].split('/')[0] for p in t if p.count('/') >= 3} - {SHARED})


def closure(t, name, read):
    """The files a function is made of: its own folder, and every relative import followed from them (_shared/ and what that imports).
    `read(blob)` gives a file's text."""
    todo = [p for p in t if p.startswith(FN + name + '/')]; seen = set()
    while todo:
        p = todo.pop()
        if p in seen: continue
        seen.add(p)
        if not p.endswith(('.ts', '.tsx', '.mjs', '.js')): continue
        for rel in IMPORT.findall(read(t[p])):
            q = posixpath.normpath(posixpath.join(posixpath.dirname(p), rel))
            if q in t and q not in seen: todo.append(q)
    return sorted(seen)


def fingerprints(ref):
    """{function: fingerprint} at the commit: a hash over the paths and blob ids of the files the function is made of."""
    t = tree(ref); cache = {}
    def read(blob):
        if blob not in cache: cache[blob] = git('cat-file', '-p', blob)
        return cache[blob]
    out = {}
    for n in names(t):
        h = hashlib.sha256()
        for p in closure(t, n, read): h.update(('%s\0%s\n' % (p[len(FN):], t[p])).encode())
        out[n] = h.hexdigest()[:32]
    return out


def changed(base, head):
    """{function: (fingerprint at base or None, fingerprint at head)} for the functions at the head that the release changes or brings."""
    b, h = fingerprints(base) if base else {}, fingerprints(head)
    return {n: (b.get(n), h[n]) for n in h if b.get(n) != h[n]}


def record(ref):
    """The file of what is out, as it stands in the commit (the one being released); {} when it is not there or cannot be read."""
    try:
        d = json.loads(git('show', '%s:%s' % (ref, RECORD)) or '{}')
        return d if isinstance(d, dict) else {}
    except Exception:
        return {}


def waits(chg, rec, live=None):
    """The functions that must be deployed before the release: the changed ones (changed()) that the file (record()) does not hold with
    the head's fingerprint. A function new in the release that already answers in production (`live(name)`) does not wait either, as
    before (01.12.2026): there is no older one there to mistake it for."""
    out = []
    for n in sorted(chg):
        was, now = chg[n]
        r = rec.get(n)
        if isinstance(r, dict) and r.get('hash') == now: continue
        if was is None and live and live(n): continue
        out.append(n)
    return out


def write(name, ref='HEAD', versjon=None, path=None, tid=None):
    """Write the function into the file as out, with the fingerprint at the commit. Returns the entry."""
    fp = fingerprints(ref)
    if name not in fp: sys.exit('Finner ikke funksjonen %s i %s%s ved %s.' % (name, FN, name, ref))
    path = path or os.path.join(ROOT, RECORD)
    try: d = json.load(open(path, encoding='utf-8'))
    except Exception: d = {}
    e = {'hash': fp[name], 'commit': git('rev-parse', '--short=8', ref).strip(), 'ute': tid or datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%MZ')}
    if versjon is not None: e['versjon'] = versjon
    d[name] = e
    with open(path, 'w', encoding='utf-8') as f: f.write(json.dumps(d, indent=2, sort_keys=True, ensure_ascii=False) + '\n')
    return e


def selftest():
    bad = 0
    def chk(c, what, got=''):
        nonlocal bad; bad += 0 if c else 1; print(('OK   ' if c else 'FEIL ') + what, got)
    # the imports followed: a function is its folder and the _shared files it reaches, also through another _shared file
    t = {FN + 'a/index.ts': '1', FN + 'a/del/x.ts': '2', FN + 'b/index.ts': '3', FN + '_shared/r.ts': '4', FN + '_shared/k.mjs': '5', FN + '_shared/dyp.mjs': '6', FN + 'les.md': '7'}
    src = {'1': "import { s } from '../_shared/r.ts';\nimport './del/x.ts';", '2': "export const x = 1;", '3': "const m = await import('../_shared/k.mjs');",
           '4': "export { d } from './dyp.mjs';", '5': '', '6': ''}
    rd = lambda b: src.get(b, '')
    chk(names(t) == ['a', 'b'], 'names: the folders, without _shared and loose files', names(t))
    chk(closure(t, 'a', rd) == sorted([FN + 'a/index.ts', FN + 'a/del/x.ts', FN + '_shared/r.ts', FN + '_shared/dyp.mjs']), 'closure: own files, _shared, and what _shared imports', closure(t, 'a', rd))
    chk(closure(t, 'b', rd) == sorted([FN + 'b/index.ts', FN + '_shared/k.mjs']), 'closure: a dynamic import is followed, another function\'s _shared file is not', closure(t, 'b', rd))
    # what waits
    chg = {'shop': ('h0', 'h1'), 'ny': (None, 'n1')}
    chk(waits(chg, {}) == ['ny', 'shop'], 'waits: a changed and a new function wait when nothing says they are out', waits(chg, {}))
    chk(waits(chg, {'shop': {'hash': 'h1'}, 'ny': {'hash': 'n1'}}) == [], 'waits: both written as out with the head\'s fingerprint: none waits', '')
    chk(waits(chg, {'shop': {'hash': 'h0'}}) == ['ny', 'shop'], 'waits: written as out with an older fingerprint (changed after the deploy): it waits', '')
    chk(waits(chg, {}, live=lambda n: True) == ['shop'], 'waits: a new one that answers in production does not wait, a changed one does', waits(chg, {}, live=lambda n: True))
    chk(waits(chg, {'shop': 'h1'}) == ['ny', 'shop'], 'waits: an entry that is not an object counts for nothing', '')
    # the repository's own history (when the commits are in the clone): #390 changed shop-checkout and _shared/kjop.mjs, which only
    # shop-checkout imports
    has = lambda r: bool(git('rev-parse', '--verify', '-q', r + '^{commit}').strip())
    if has('4c4576e4') and has('b2d4db2'):
        c = changed('4c4576e4', 'b2d4db2')
        chk(sorted(c) == ['shop-checkout'], 'history: 4c4576e4..b2d4db2 changed shop-checkout only (kjop.mjs is imported by it alone)', sorted(c))
        f0, f1 = fingerprints('4c4576e4'), fingerprints('b2d4db2')
        chk(f0.get('push-send') and f0.get('push-send') == f1.get('push-send'), 'history: push-send has the same fingerprint at both', '')
        chk(waits(c, {'shop-checkout': {'hash': f1['shop-checkout']}}) == [] and waits(c, {'shop-checkout': {'hash': f0['shop-checkout']}}) == ['shop-checkout'],
            'history: shop-checkout written as out at b2d4db2 does not wait, written at 4c4576e4 it does', '')
    else: print('--   history: the commits are not in this clone, not checked')
    # the file is written and read back
    import tempfile
    fd, tmp = tempfile.mkstemp(suffix='.json'); os.close(fd); os.unlink(tmp)
    fp = fingerprints('HEAD')
    if fp:
        n = sorted(fp)[0]; e = write(n, 'HEAD', versjon=3, path=tmp); d = json.load(open(tmp, encoding='utf-8')); os.unlink(tmp)
        chk(d[n]['hash'] == fp[n] and d[n]['versjon'] == 3 and e['commit'], 'ute: the entry holds the fingerprint at the commit, the commit and the version', d[n])
    print('%s funksjoner.py --selftest' % ('OK  ' if not bad else 'FEIL')); return 1 if bad else 0


def main():
    ap = argparse.ArgumentParser(description='Edge Functions i et slipp, og hvilke som er ute i produksjon')
    ap.add_argument('cmd', nargs='?', default=''); ap.add_argument('navn', nargs='?', default='')
    ap.add_argument('--versjon', type=int, default=None, help='versjonsnummeret Supabase viser etter deployen')
    ap.add_argument('--commit', default='HEAD', help='commiten kilden som ble deployet, står i (HEAD)')
    ap.add_argument('--tid', default=None, help='når den ble deployet (UTC, f.eks. 2026-12-07T00:25Z); nå når den ikke er gitt')
    ap.add_argument('--selftest', action='store_true')
    a = ap.parse_args()
    if a.selftest: return selftest()
    if a.cmd == 'ute':
        if not a.navn: sys.exit('Bruk: funksjoner.py ute <navn> [--versjon N] [--commit REF]')
        e = write(a.navn, a.commit, a.versjon, tid=a.tid)
        print('Ført som ute: %s, avtrykk %s ved %s%s. Bare etter at kilden i produksjon er lest tilbake og er den i repoet.' % (a.navn, e['hash'], e['commit'], ', versjon %s' % e['versjon'] if 'versjon' in e else ''))
        print('Commit %s; fila leses fra commiten som slippes.' % RECORD)
        return 0
    if a.cmd: sys.exit('Ukjent kommando: %s' % a.cmd)
    fp, rec = fingerprints('HEAD'), record('HEAD')
    for n in sorted(fp):
        r = rec.get(n) if isinstance(rec.get(n), dict) else None
        st = 'ikke ført' if not r else 'ute (%s, %s)' % (r.get('commit', '?'), r.get('ute', '?')) if r.get('hash') == fp[n] else 'ENDRET etter at den ble ført som ute (%s)' % r.get('commit', '?')
        print('%-18s %s  %s' % (n, fp[n], st))
    return 0


if __name__ == '__main__':
    sys.exit(main())
