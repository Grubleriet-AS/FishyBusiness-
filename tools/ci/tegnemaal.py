#!/usr/bin/env python3
"""One 3D test, several ways, on one machine: the renderers against each other (#405), or an older copy of the test against a newer (#704).

  python3 tools/ci/tegnemaal.py maal gfxtest --runder 3 --ut maal                          SwiftShader and Mesa in turn, three rounds
  python3 tools/ci/tegnemaal.py maal sea3d --varianter gammel=swiftshader@c634f764c,ny=swiftshader --ut maal
  python3 tools/ci/tegnemaal.py rapport maal [...]                                          the tables, from one or more --ut directories
  python3 tools/ci/tegnemaal.py --selftest

GitHub hands out machines of different speed (sea3d took 4 229 to 7 200 s in four weeks), so only runs on the SAME machine are held
against each other: every round runs each variant once, and the order turns from round to round. A variant is <name>=<renderer>, with
@<commit> to take tests/<test>.py from that commit. The test runs through tests/run.py as in the regression, so its answer and its time
limit are the same; KYST_GL makes tests/_env.py write the renderer the browser really got, and that line is kept with the result.

Pictures: a test's own PNG files are kept per run. The scene moves with the clock, so two runs with the SAME renderer differ too. The
table therefore has both: the first variant against itself in another round (the noise), and against the others. The number is the share
of pixels where some channel is off by more than 24 of 255, and the mean difference. It changes nothing in the regression or the gate.
"""
import argparse, glob, json, os, re, shutil, statistics, subprocess, sys, time

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, 'tests', 'out')
STD = 'swiftshader=swiftshader,mesa=mesa'
OFF = 24


def varianter(s):
    """[(name, renderer, commit or '')] from «gammel=swiftshader@abc,ny=mesa»."""
    r = []
    for d in s.split(','):
        m = re.match(r'^([a-z0-9-]+)=(swiftshader|mesa)(?:@([0-9a-f]{7,40}))?$', d.strip())
        if not m: raise SystemExit('ukjent variant: ' + d)
        r.append((m.group(1), m.group(2), m.group(3) or ''))
    if len({v[0] for v in r}) != len(r): raise SystemExit('samme navn to ganger: ' + s)
    return r


def rekkefolge(v, runde):
    """The variants of round 0, 1, 2 …: turned one place each round, so none is always first on the machine."""
    k = runde % len(v)
    return v[k:] + v[:k]


def tolk(logg):
    """What one log says: the renderer, and each check line without its numbers (those differ from run to run)."""
    gl = re.search(r'^(?:   |FEIL )gl: (.*)$', logg, re.M)
    linjer = [l for l in logg.splitlines() if re.match(r'^(OK|FEIL)\b', l)]
    return {'gl': gl.group(1).strip() if gl else '', 'ok': sum(l.startswith('OK') for l in linjer), 'feil': [l[:300] for l in linjer if l.startswith('FEIL')],
            'faser': [[float(a), b.strip()] for a, b in re.findall(r'^·\s+(\d+) s\s+(.*)$', logg, re.M)]}


def cpu():
    try: return next(l.split(':', 1)[1].strip() for l in open('/proc/cpuinfo') if l.startswith('model name'))
    except (OSError, StopIteration): return 'ukjent'


def maal(test, vs, runder, ut):
    os.makedirs(ut, exist_ok=True); fil = os.path.join(ROOT, 'tests', test + '.py'); na = open(fil).read(); res = []
    navn = os.path.join(ut, 'maal-%s.json' % test)
    try:
        for runde in range(runder):
            for v, gl, ref in rekkefolge(vs, runde):
                open(fil, 'w').write(subprocess.run(['git', 'show', '%s:tests/%s.py' % (ref, test)], cwd=ROOT, check=True, capture_output=True, text=True).stdout if ref else na)
                for p in glob.glob(os.path.join(OUT, '*.png')): os.remove(p)
                t0 = time.time()
                p = subprocess.run([sys.executable, 'tests/run.py', 'smoke', test], cwd=ROOT, env=dict(os.environ, KYST_GL=gl, KYST_NOHIST='1'), capture_output=True, text=True)
                dt = time.time() - t0
                m = re.search(r'^(OK|FEIL|LES)\s+%s\s+(\d+) s' % re.escape(test), p.stdout, re.M)
                logg = os.path.join(OUT, 'logs', test + '.txt'); tekst = open(logg, errors='replace').read() if os.path.exists(logg) else ''
                d = os.path.join(ut, '%s-%s-%d' % (test, v, runde + 1)); os.makedirs(d, exist_ok=True)
                open(os.path.join(d, 'logg.txt'), 'w').write(tekst); open(os.path.join(d, 'run.txt'), 'w').write(p.stdout + p.stderr)
                for b in glob.glob(os.path.join(OUT, '*.png')): shutil.copy(b, d)
                r = {'test': test, 'variant': v, 'tegner': gl, 'ref': ref, 'runde': runde + 1, 'sekunder': round(dt, 1), 'status': m.group(1) if m else 'INGEN', 'cpu': cpu(), 'traader': os.cpu_count(), 'mappe': os.path.basename(d), **tolk(tekst)}
                r['hvorfor'] = [l.strip()[:200] for l in p.stdout.splitlines() if l.startswith('       ')]
                res.append(r); json.dump(res, open(navn, 'w'), ensure_ascii=False, indent=1)
                print('%-5s %-10s %-12s runde %d  %6.0f s  %d OK, %d FEIL  %s' % (r['status'], test, v, runde + 1, dt, r['ok'], len(r['feil']), r['gl'][:80]), flush=True)
    finally: open(fil, 'w').write(na)


def avvik(a, b):
    """(share of pixels off by more than OFF, mean difference 0-255) between two pictures; None when the sizes differ."""
    import numpy as np
    from PIL import Image
    A, B = (np.asarray(Image.open(f).convert('RGB')).astype(int) for f in (a, b))
    if A.shape != B.shape: return None
    D = abs(A - B)
    return float((D.max(axis=2) > OFF).mean() * 100), float(D.mean())


def rapport(mapper):
    rader = []
    for m in mapper:
        for f in sorted(glob.glob(os.path.join(m, '**', 'maal-*.json'), recursive=True)):
            rader += [dict(r, rot=os.path.dirname(f)) for r in json.load(open(f))]
    vs = sorted(dict.fromkeys(r['variant'] for r in rader), key=lambda v: v not in ('swiftshader', 'gammel'))   # (what the others are held against first, whichever ran first)
    tester = list(dict.fromkeys(r['test'] for r in rader)); ut = []
    ut += ['| Test | Maskin | ' + ' | '.join('%s: sekunder (svar)' % v for v in vs) + ' |', '|---|---|' + '---|' * len(vs)]
    for t in tester:
        for rot in dict.fromkeys(r['rot'] for r in rader if r['test'] == t):
            R = [r for r in rader if r['test'] == t and r['rot'] == rot]
            ut.append('| `%s` | %s | %s |' % (t, R[0]['cpu'], ' | '.join(', '.join('%.0f (%s %d/%d)' % (r['sekunder'], r['status'], r['ok'], r['ok'] + len(r['feil'])) for r in R if r['variant'] == v) or '–' for v in vs)))
    ut += ['', '| Test | ' + ' | '.join('%s: median' % v for v in vs) + ' | ' + ' | '.join('%s mot %s, samme maskin' % (v, vs[0]) for v in vs[1:]) + ' |', '|---|' + '---|' * (2 * len(vs) - 1)]
    for t in tester:
        S = {v: [r['sekunder'] for r in rader if r['test'] == t and r['variant'] == v] for v in vs}
        par = {v: [] for v in vs[1:]}   # (one machine and round at a time: the ratio, then its median)
        for r in rader:
            if r['test'] != t or r['variant'] == vs[0]: continue
            o = [q for q in rader if q['test'] == t and q['variant'] == vs[0] and q['rot'] == r['rot'] and q['runde'] == r['runde']]
            if o: par[r['variant']].append(r['sekunder'] / o[0]['sekunder'])
        ut.append('| `%s` | %s | %s |' % (t, ' | '.join('%.0f s (n=%d)' % (statistics.median(S[v]), len(S[v])) if S[v] else '–' for v in vs), ' | '.join('%+.0f %% (n=%d)' % (100 * statistics.median(par[v]) - 100, len(par[v])) if par[v] else '–' for v in vs[1:])))
    ut += ['', 'Tegnemåten nettleseren fikk:', ''] + ['- %s: %s' % (v, '; '.join(sorted({r['gl'] or 'INGEN LINJE' for r in rader if r['variant'] == v}))) for v in vs]
    rode = [r for r in rader if r['status'] != 'OK']
    ut += ['', 'Røde kjøringer: %d av %d' % (len(rode), len(rader)), ''] + ['- `%s` %s runde %d: %s' % (r['test'], r['variant'], r['runde'], ' / '.join(r['hvorfor'])[:500]) for r in rode]
    bilder = []
    for t in tester:
        R = [r for r in rader if r['test'] == t]
        fil = lambda r, n: os.path.join(r['rot'], r['mappe'], n)
        for n in sorted({os.path.basename(f) for r in R for f in glob.glob(fil(r, '*.png'))}):
            har = [r for r in R if os.path.exists(fil(r, n))]; G = {v: [] for v in vs}
            for i, a in enumerate(har):
                if a['variant'] != vs[0]: continue
                for j, b in enumerate(har):
                    if b['variant'] == vs[0] and j <= i: continue
                    d = avvik(fil(a, n), fil(b, n))
                    if d: G[b['variant']].append(d)
            celle = lambda L: '%.1f %% / %.1f (n=%d)' % (statistics.median(x[0] for x in L), statistics.median(x[1] for x in L), len(L)) if L else '–'
            bilder.append('| `%s` | %s | %s |' % (t, n, ' | '.join(celle(G[v]) for v in vs)))
    if bilder: ut += ['', 'Bildene, median andel piksler som er ulike / median forskjell (0–255). Første kolonne er støyen: %s mot seg selv.' % vs[0], '', '| Test | Bilde | ' + ' | '.join('%s mot %s' % (vs[0], v) for v in vs) + ' |', '|---|---|' + '---|' * len(vs)] + bilder
    return '\n'.join(ut)


def selftest():
    import tempfile
    from PIL import Image
    feil = []
    def eq(hva, a, b):
        print(('OK   ' if a == b else 'FEIL ') + hva + ('' if a == b else ': %r, ventet %r' % (a, b)))
        if a != b: feil.append(hva)
    v = varianter('gammel=swiftshader@c634f764c,ny=mesa')
    eq('variantene leses', v, [('gammel', 'swiftshader', 'c634f764c'), ('ny', 'mesa', '')])
    eq('rekkefølgen snur', [rekkefolge(v, i)[0][0] for i in range(3)], ['gammel', 'ny', 'gammel'])
    t = tolk('   gl: ANGLE (Mesa, llvmpipe)\nOK   a 1\nFEIL b 2\n·  12 s  the sea is up\n')
    eq('loggen leses', (t['gl'], t['ok'], t['feil'], t['faser']), ('ANGLE (Mesa, llvmpipe)', 1, ['FEIL b 2'], [[12.0, 'the sea is up']]))
    eq('feil tegnemåte er synlig og rød', (tolk('FEIL gl: ba om mesa, fikk SwiftShader')['gl'], len(tolk('FEIL gl: ba om mesa, fikk SwiftShader')['feil'])), ('ba om mesa, fikk SwiftShader', 1))
    with tempfile.TemporaryDirectory() as d:
        a, b = os.path.join(d, 'a.png'), os.path.join(d, 'b.png'); im = Image.new('RGB', (10, 10), (100, 100, 100)); im.save(a)
        for x in range(5): im.putpixel((x, 0), (200, 100, 100))
        im.save(b); eq('like bilder', avvik(a, a), (0.0, 0.0)); eq('fem av hundre piksler ulike', round(avvik(a, b)[0], 3), 5.0)
        def rad(var, runde, s, st='OK'): return {'test': 't', 'variant': var, 'runde': runde, 'sekunder': s, 'status': st, 'cpu': 'c', 'gl': var, 'ok': 1, 'feil': [], 'hvorfor': ['tid'], 'mappe': 'x'}
        for m, k in (('m1', 1), ('m2', 2)):   # (a machine twice as slow: the ratio is taken on each machine, so it is still a half)
            os.makedirs(os.path.join(d, m)); json.dump([rad('ss', 1, 100 * k), rad('mesa', 1, 50 * k, 'OK' if k == 1 else 'FEIL')], open(os.path.join(d, m, 'maal-t.json'), 'w'))
        r = rapport([d]); eq('forholdet tas på samme maskin', '-50 % (n=2)' in r, True); eq('røde telles', 'Røde kjøringer: 1 av 4' in r, True)
    sys.exit(1 if feil else 0)


if __name__ == '__main__':
    if '--selftest' in sys.argv: selftest()
    A = argparse.ArgumentParser(); S = A.add_subparsers(dest='hva', required=True)
    m = S.add_parser('maal'); m.add_argument('test'); m.add_argument('--varianter', default=STD); m.add_argument('--runder', type=int, default=3); m.add_argument('--ut', default='maal')
    r = S.add_parser('rapport'); r.add_argument('mapper', nargs='+')
    a = A.parse_args()
    if a.hva == 'maal': maal(a.test, varianter(a.varianter), a.runder, os.path.abspath(a.ut))
    else: print(rapport(a.mapper))
