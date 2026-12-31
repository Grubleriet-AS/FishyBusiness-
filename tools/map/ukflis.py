# The depth of a British coast on the game's 50 m cells (VK5, step 346, docs/planer/verden.md): the UKHO surveys of the release
# ukdybde-<n> (tools/verden/ukdybde.py), and EMODnet's European model bent to them where nothing is surveyed. The tiles come out as
# Kartverket's do (dybde.py: decimetres, negative under the sea, -32768 where there is nothing), so coast.py reads them as they are.
#   python3 tools/map/ukflis.py malt <dir>                every survey on the 50 m cells, once each, into out/uk50/ (<dir> holds the
#                                                         release's files, or the tars unpacked: <id>.zip and <id>.npz)
#   python3 tools/map/ukflis.py flis <coast> [tx,ty ...]  the tiles, into out/depth-<coast>/
#   python3 tools/map/ukflis.py port <coast> [tx,ty ...]  how wrong they are where nothing is surveyed (the plan's gate, point 1)
# Both sources count from the lowest tide (chart datum; EMODnet's model from the lowest astronomical tide), so nothing is moved.
import os, sys, io, re, json, time, glob, tarfile, multiprocessing as mp
import numpy as np
HER = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HER, os.path.join(HER, '..', 'verden')]
import frame
OUT = os.path.join(HER, 'out'); MALT = os.path.join(OUT, 'uk50'); ND = -32768; C = 50.0; W = 1 << 20   # a cell is (iy + W/2) * W + ix + W/2

# ---- each survey on the 50 m cells
# the files of the release: {id: (path, offset, size, kind)}; a tar is read in place, not unpacked
def filer(d):
    F = {}
    for p in sorted(glob.glob(os.path.join(d, '**', '*'), recursive=True)):
        if p.endswith('.tar'):
            with tarfile.open(p) as t:
                for m in t:
                    if m.name.endswith(('.zip', '.npz')): F[os.path.basename(m.name)[:-4]] = (p, m.offset_data, m.size, m.name[-3:])
        elif p.endswith(('.zip', '.npz')): F.setdefault(os.path.basename(p)[:-4], (p, 0, os.path.getsize(p), p[-3:]))
    return F

# a 10 m grid (decimetres) -> its cells in the frame: key, sum of the depths, the shoalest, soundings, 10 m cells
def celler(S, M, N, q):
    from pyproj import Transformer
    T = Transformer.from_crs(q['crs'], 25833, always_xy=True); ut = []
    for a in range(0, S.shape[0], 1000):
        i, j = np.nonzero(S[a:a + 1000] != ND)
        if not len(i): continue
        e, n = T.transform(q['x0'] + (j + .5) * q['dx'], q['y0'] + (i + a + .5) * q['dy']); ok = np.isfinite(e) & np.isfinite(n); i, j, e, n = i[ok], j[ok], e[ok], n[ok]
        k = (np.floor((frame.N1 - n) / C).astype(np.int64) + W // 2) * W + np.floor((e - frame.E0) / C).astype(np.int64) + W // 2
        ut.append(slaa(k, S[a:a + 1000][i, j].astype(np.float64), M[a:a + 1000][i, j], N[a:a + 1000][i, j].astype(np.int64), np.ones(len(k), np.int64)))
    return slaa(*[np.concatenate(v) for v in zip(*ut)]) if ut else None
def slaa(k, s, m, n, c):
    o = np.argsort(k, kind='stable'); k = k[o]; i = np.flatnonzero(np.r_[True, k[1:] != k[:-1]])
    return k[i], np.add.reduceat(s[o], i), np.maximum.reduceat(m[o], i), np.add.reduceat(n[o], i), np.add.reduceat(c[o], i)

def en(a):
    import zipfile, tempfile, ukdybde as U
    i, (p, off, size, kind) = a; ut = os.path.join(MALT, i + '.npz')
    if os.path.exists(ut): return i, 0, ''
    try:
        with open(p, 'rb') as f: f.seek(off); b = io.BytesIO(f.read(size))
        R = []
        if kind == 'npz':
            z = np.load(b)
            for n, q in enumerate(json.loads(str(z['meta']))): R.append(celler(z[f'mean{n}'], z[f'shoal{n}'], z[f'n{n}'], q))
        else:
            z = zipfile.ZipFile(b); N = z.infolist(); B = [x for x in N if x.filename.lower().endswith('.bag')]
            with tempfile.TemporaryDirectory(dir=MALT) as d:
                for x in B: g = z.extract(x, d); R.append(celler(*U.rutenett(g, d))); os.remove(g)
                for x in [] if B else [x for x in N if x.filename.lower().endswith('.csv.zip')]:
                    with zipfile.ZipFile(z.open(x)) as y:
                        for j in y.infolist():
                            if j.filename.lower().endswith('.csv'): r = U.punkter(y.open(j), d); R += [celler(*r)] if r else []
        R = [r for r in R if r]
        if not R: return i, 0, 'no soundings'
        k, s, m, n, c = slaa(*[np.concatenate(v) for v in zip(*R)])
        np.savez_compressed(ut + '.del.npz', k=k, z=np.round(s / c).astype(np.int16), topp=m.astype(np.int16), n=np.minimum(n, 65535).astype(np.uint16), c=np.minimum(c, 255).astype(np.uint8)); os.replace(ut + '.del.npz', ut); return i, len(k), ''
    except Exception as e: return i, 0, f'{type(e).__name__} {e}'

def malt(d, bare=None):
    os.makedirs(MALT, exist_ok=True); F = filer(d); t0 = time.time(); feil = []; n = 0
    J = sorted(((i, v) for i, v in F.items() if not bare or i in bare), key=lambda x: -x[1][2])
    with mp.get_context('spawn').Pool(int(os.environ.get('KYST_ARB', 3)), maxtasksperchild=20) as P:
        for q, (i, k, f) in enumerate(P.imap_unordered(en, J)):
            n += k; feil += [(i, f)] if f else []
            if f: print('FAILED', i, f, flush=True)
            if q % 50 == 49: print(q + 1, 'of', len(J), 'surveys,', n, 'cells,', round(time.time() - t0), 's', flush=True)
    print(len(J), 'surveys,', n, 'cells,', len(feil), 'failed,', round(time.time() - t0), 's'); return feil

if __name__ == '__main__' and sys.argv[1] == 'malt': sys.exit(1 if malt(sys.argv[2], set(sys.argv[3:])) else 0)
