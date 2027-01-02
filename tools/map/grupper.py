# Island groups drawn as one filled area, put right in the map in use (step 347, 02.01.2027, docs/planer/start/347.md). Overture has island
# groups as shapes of their own beside the islands and the coastline, and a few are drawn with the sounds between the islands filled in.
# The map took them for land. Measured over the whole of Norway («land» below): Sjernarøyane (42 km2 of sea) and Fisterøyene (22 km2) in
# Ryfylke, and nothing in the 119 other groups. What else went wrong there: no depth in the sounds, 899 houses left out (over 2 km from
# what the map took for the sea), no quays found between the islands, and the openness of the fjord round them.
# ov.py leaves the groups out from now on, so a new kart- release is right. The release in use is put right here, without a new one:
#   python3 tools/map/grupper.py bygg [med|uten tx,ty]   the two tiles built twice as the release was, with the groups and without, each in
#                                                        a copy of this folder (out/grupper/med and uten; needs the depth, s2 and trees
#                                                        releases' tiles in out/, and the network)
#   python3 tools/map/grupper.py lag                     what the groups did is what differs between the two. Every layer is first held to
#                                                        the release: a raster block that the groups do not touch the same way in the
#                                                        release as in «med» stops it. Then rett-ryfylke.kmp is written (the blocks that
#                                                        change, for rett.py and game.py), and the overview in src/data/map: the land at
#                                                        200 m, the distance to it, the openness, the far heights and the coast at 300 m
#   python3 tools/map/grupper.py land [k n]              the whole of Norway's land in out/game/ against the source without the groups, at
#                                                        25 m (part k of n; n = 4 is about a minute in all). Ends with 1 when a group's sea is land
#   python3 tools/map/grupper.py tell <game a> <game b>  the blocks that differ between two joined maps, kind by kind
#   python3 tools/map/grupper.py prove                   the checks of this file, without network
import os, sys, json, glob, zlib, shutil, hashlib, subprocess, time
import numpy as np
HER = os.path.dirname(os.path.abspath(__file__)); EKTE = os.environ.get('KYST_EKTE') or HER; ROOT = os.path.dirname(os.path.dirname(EKTE)); sys.path.insert(0, HER)   # (EKTE: in a copy of this folder, the folder itself)
SRC = os.path.join(ROOT, 'src', 'data', 'map'); UT = os.path.join(HER, 'out', 'grupper'); FIL = os.path.join(HER, 'rett-ryfylke.kmp')
NAVN = ('Sjernarøyane', 'Fisterøyene'); FLISER = ((4, 28), (4, 29)); UTGAVE = '2026-12-16.0'
V = ('med', 'uten'); HOLD = 0.3   # km2: less sea than this inside a group is a seam between two editions, not a filled group
import game, rett

def deler(p):   # a pack's blocks as [(layer, bx, by, bytes, *count)]
    h, r = game.read(os.path.dirname(p), {'file': os.path.basename(p)}); return h, [(b[0], b[1], b[2], r[b[3]:b[3] + b[4]], *b[5:]) for b in h['blocks']]
def raa(z): return zlib.decompress(z, -15)
def skriv(d, kind, navn, h, B):   # the pack written again with these blocks; (file, hash, bytes)
    return game.write(d, kind, navn, [(dict(h, blocks=[[b[0], b[1], b[2], o, len(b[3]), *b[4:]] for b, o in zip(B, np.cumsum([0] + [len(b[3]) for b in B]))]), b''.join(b[3] for b in B))])
def utgitt(): import release; return os.path.join(EKTE, 'out', 'release', release.pinned(), 'game')
def pakker(rel): return {(p['kind'], *p['tile']): p for p in json.load(open(os.path.join(rel, 'manifest.json')))['packs']}

# ---- the two builds: this folder's scripts copied, so each keeps its own out/, with the sources and the downloads shared
def mappe(v): return os.path.join(UT, v, 'tools', 'map')
def kopi(v):
    d = mappe(v); os.makedirs(os.path.join(d, 'out', 'national'), exist_ok=True)
    for p in glob.glob(os.path.join(HER, '*.py')) + glob.glob(os.path.join(HER, '*.json')): shutil.copyfile(p, os.path.join(d, os.path.basename(p)))
    for a, b in (('cache', 'cache'), *((os.path.join('out', q),) * 2 for q in ('depth', 's2', 'trees'))):
        if not os.path.exists(os.path.join(d, b)): os.symlink(os.path.join(HER, a), os.path.join(d, b))
def kjor(v, *a): return subprocess.Popen([sys.executable, os.path.join(mappe(v), 'grupper.py'), *a], env=dict(os.environ, KYST_OV=UTGAVE, KYST_GRUPPER='1' if v == 'med' else '0', KYST_EKTE=EKTE), cwd=mappe(v))
def bygg(bare=None):
    for v in V: kopi(v)
    for trinn in (lambda v: [kjor(v, '_land')], lambda v: [kjor(v, '_flis', f'{x},{y}') for x, y in FLISER]):
        for p in [q for v in V for q in trinn(v)]:
            if p.wait(): raise SystemExit('a build failed')
# the land at 200 m (the core's, with the 100 km square of the groups as this build has it), the openness round them, the far heights
def _land():
    import national, frame, ov, terrain
    from region import polys_of, fill, hgtEnc
    from scipy import ndimage
    M = kjernen(SRC, ('land200',))['land200'][:national.NY].copy(); R = frame.Region('c', 20, 140, 30, 150); ix, iy, nx, ny = R.grid(.2)
    M[iy:iy + ny, ix:ix + nx] = fill(polys_of(ov.features('base/land', R.lonlat_box(1), ['geometry', 'subtype']), lambda s: s == 'land'), .2, ix, iy, nx, ny)
    np.save(os.path.join(national.OUT, 'land200.npy'), M)
    T = sorted([k[1:] for k in pakker(utgitt()) if k[0] == 'sim' and min(k[1:]) >= 0], key=lambda t: (t[1], t[0])); f = os.path.join(national.OUT, 'tiles.json')
    json.dump([t for t in T if 1 <= t[0] <= 8 and 25 <= t[1] <= 33], open(f, 'w')); national.expo(); json.dump(T, open(f, 'w')); ut = {}
    for tx, ty in FLISER:   # (national.far200, for these tiles)
        X, Y = np.meshgrid((tx * 250 + np.arange(250) + .5) * .2, (ty * 250 + np.arange(250) + .5) * .2); lon, lat = frame.to_ll(X.ravel(), Y.ravel())
        h = terrain.sample(lon, lat, 9).reshape(250, 250); md = ndimage.median_filter(h, 3); h = np.minimum(np.where(h > md + 400, md, h), 2470)
        ut[f'{tx}_{ty}'] = hgtEnc(np.where(M[ty * 250:(ty + 1) * 250, tx * 250:(tx + 1) * 250] > 0, np.maximum(h, 1), np.minimum(h, -2))).astype(np.int16)
    np.savez(os.path.join(national.OUT, 'far.npz'), **ut); national.norway200()
def _flis(t): import coast; L = coast.tile(*t); coast.chart_tile(*t); coast.vec(*t, L)
# the boat traffic of a tile from the given quays
def _npc(t, inn, ut): import coast, npc; b = open(inn, 'rb').read(); open(ut, 'wb').write(npc.entry(*t, coast.tile(*t), (b, len(b) // 9))[0])

# ---- the overview in src/data/map
def unmed(b, n, typ='u8p'):   # pack.encode undone, quick enough for a whole core
    import pack
    if typ not in ('u8p', 'i16'): return np.frombuffer(b, pack.DT[typ]).reshape(n, n).copy()
    r = np.frombuffer(b, np.uint8).astype(int)
    if typ == 'i16': r = r[:n * n] | r[n * n:] << 8; r = (r >> 1) ^ -(r & 1)
    q = []; up = [0] * n
    for ri in r.reshape(n, n).tolist():
        a = c = 0; rad = []
        for j in range(n):
            o = up[j]; lo, hi = (a, o) if a < o else (o, a); a = (lo if c >= hi else hi if c <= lo else a + o - c) + ri[j]; a = a & 255 if typ == 'u8p' else a; rad.append(a); c = o
        q.append(rad); up = rad
    return np.array(q, pack.DT[typ])
def kjernen(d, lag):
    m = json.load(open(os.path.join(d, 'manifest.json'))); p = [p for p in m['packs'] if p['kind'] == 'core'][0]; R = {}
    for l in lag: L = m['layers'][l]; R[l] = np.zeros((L['ny'], L['nx']), np.uint8)
    for l, bx, by, z, *_ in deler(os.path.join(d, p['file']))[1]:
        if l in R: n = m['layers'][l]['n']; R[l][by * n:(by + 1) * n, bx * n:(bx + 1) * n] = unmed(raa(z), n, m['layers'][l]['type'])
    return R

# ---- what the groups did, put right in the release's blocks
def tell_likt(hva, a, b):   # the release's own block must be what «med» makes: else the difference is not only the groups'
    if a != b: raise SystemExit(f'{hva}: the release is not as the build with the groups, so the difference is not known to be theirs')
def poster(b, felt):   # the records of bld (2 x u16, 4 bytes) and quay (3 x u16, 3 bytes)
    k = 2 if felt == 'bld' else 3; n = len(b) // (8 if felt == 'bld' else 9); u = np.frombuffer(b[:2 * k * n], np.uint16).reshape(k, n).astype(int); v = np.frombuffer(b[2 * k * n:], np.uint8).reshape(-1, n).astype(int)
    return [tuple(q) for q in np.vstack([u, v]).T.tolist()]
def pakk(P, felt): k = 2 if felt == 'bld' else 3; A = np.array(P).T; return A[:k].astype(np.uint16).tobytes() + A[k:].astype(np.uint8).tobytes()
# the list K with what «uten» has and «med» has not, and without what «med» has and «uten» has not; the same place keeps its place in the list
def bytt_ut(K, A, B, hva, samme=lambda q: q):
    from collections import Counter
    a, b, k = Counter(A), Counter(B), Counter(K); bort, nye = list((a - b).elements()), list((b - a).elements()); ut = list(K)
    for q in bort:
        if not k[q]: raise SystemExit(f'{hva}: {q} goes, and the release has it not')
        i = ut.index(q); r = next((r for r in nye if samme(r) == samme(q)), None)
        if r is None: ut.pop(i)
        else: ut[i] = r; nye.remove(r)
    return ut + nye, len(bort), len((b - a))
def strand(b):   # shore.py's entry: [(kind, points, triangles)], [cliff points], as bytes cut at each
    at = 0; ut = [[], []]
    def vi():
        nonlocal at; v = s = 0
        while True:
            q = b[at]; at += 1; v |= (q & 127) << s; s += 7
            if q < 128: return v
    for _ in range(vi()):
        a = at; vi(); vi(); n = vi(); [vi() for _ in range(2 * n)]; n = vi(); [vi() for _ in range(3 * n)]; ut[0].append(b[a:at])
    for _ in range(vi()): a = at; n = vi(); [vi() for _ in range(2 * n)]; ut[1].append(b[a:at])
    return ut
def strandb(S): from vectors import varint; o = bytearray(); [(varint(o, len(q)), [o.extend(x) for x in q]) for q in S]; return bytes(o)
# the coast's rings. The ring that is the group's outline goes: the one that covers it (an island may share a corner with the outline, and
# stays). The islands' own rings come from «uten»: those in the outline that do not lie on a ring that stays. Every other ring is the
# release's, point by point
def kyst(K, B, om, hva):
    from shapely import Polygon, union_all, box
    P = lambda R: Polygon(R).buffer(0); rute = box(-500, -500, 50500, 50500); om = [g for g in (o.intersection(rute) for o in om) if g.area > 1e4]
    vekk = [i for i, (c, R) in enumerate(K) if c == 0 and len(R) > 2 and any(P(R).intersection(o).area > .95 * o.area for o in om)]
    if len(vekk) != len(om): raise SystemExit(f'{hva}: {len(vekk)} rings cover {len(om)} outlines')
    igjen = [q for i, q in enumerate(K) if i not in vekk]; U = union_all(om).buffer(3); F = [P(R) for c, R in igjen if len(R) > 2]; nye = []
    for c, R in B:
        if len(R) < 3 or not U.intersects(Polygon(R)): continue
        g = P(R)
        if sum(f.intersection(g).area for f in F if f.intersects(g)) < .5 * g.area: nye.append((c, R))
    return igjen + nye, len(vekk), len(nye)
def flate(L):   # the land of a list of rings
    from shapely import Polygon, union_all
    p = [(c, Polygon(R).buffer(0)) for c, R in L if len(R) > 2]; return union_all([g for c, g in p if c in (0, 2)]).difference(union_all([g for c, g in p if c in (1, 3)]))

def omriss():   # the two groups' outlines (km), from the source
    os.environ['KYST_OV'] = UTGAVE; import ov, frame; from shapely import from_wkb; from chart import nat
    t = ov._features('base/land', frame.Region('c', 20, 140, 30, 150).lonlat_box(0), ['geometry', 'subtype', 'class', 'names']); ut = {}
    for g, c, n in zip(t.column('geometry').to_pylist(), t.column('class').to_pylist(), t.column('names').to_pylist()):
        if c == 'archipelago' and (n or {}).get('primary') in NAVN: ut[n['primary']] = nat(from_wkb(g))
    assert set(ut) == set(NAVN), ut.keys(); return ut

def fliser(om):   # {(kind, tile): (release pack, head, blocks)} with the blocks that change, and what changed
    import coast, pack
    from shapely import affinity, union_all; rel = utgitt(); PK = pakker(rel); L = json.load(open(os.path.join(rel, 'manifest.json')))['layers']; BY = {}; rap = {}
    for t in FLISER:
        N = {v: os.path.join(mappe(v), 'out', 'national') for v in V}; n2 = f'{t[0]}_{t[1]}'; A = {v: dict(np.load(os.path.join(N[v], 'tiles', n2 + '.npz'))) for v in V}; Q = {v: np.load(os.path.join(N[v], 'vec', n2 + '.npz')) for v in V}
        for q in (coast.S2D, coast.TREED):   # (without them coast.py gives empty layers, and two empty layers are alike)
            if not os.path.exists(os.path.join(q, n2 + '.npz')): raise SystemExit(f'{q} has not {n2}.npz')
        for v in V: coast.seafloor(A[v]); A[v].update(coast.sat_tile(*t, A[v])); A[v].update(coast.trees_tile(*t, A[v]))
        M = [affinity.affine_transform(o, [1000, 0, 0, 1000, -t[0] * 5e4, -t[1] * 5e4]) for o in om.values()]
        for kind in ('sim', 'view', 'chart', 'vec'):
            pk = PK[(kind, *t)]; h, B = deler(os.path.join(rel, pk['file'])); nye = []
            for l, bx, by, z, *n in B:
                hva = f'{t} {l} {bx},{by}'; ny = None
                if kind in ('sim', 'view'):
                    q = L[l]; w = q['n']; i, j = (by - t[1] * 5) * w, (bx - t[0] * 5) * w; a, b = [np.asarray(A[v][l]).astype(pack.DT[q['type']])[i:i + w, j:j + w] for v in V]; d = a != b
                    if d.any():   # (cell by cell: the colour and the trees were made over an older land cover, so a whole block need not be alike)
                        K = unmed(raa(z), w, q['type']); ulik = int((K[d] != a[d]).sum()); rap.setdefault(f'{t} {l}', [0, 0, 0]); rap[f'{t} {l}'] = [p + r for p, r in zip(rap[f'{t} {l}'], (1, int(d.sum()), ulik))]
                        if ulik and l not in ('sy', 'sco', 'scg', 'trees'): tell_likt(hva, 0, 1)
                        d &= K == a; K[d] = b[d]; ny = pack.encode(K, q['type'])
                elif l in ('coast1', 'coast2'):
                    import pickle; b = pickle.load(open(os.path.join(N['uten'], 'chart', f"{ {'coast2': 'coast2u'}.get(l, l)}-{t[0]}-{t[1]}.pkl"), 'rb'))[0]
                    K = rett.decode(raa(z)); R, bort, inn = kyst(K, rett.decode(b), M, hva) if l == 'coast2' else kyst(K, [], M, hva); ny = rett.encode(R); n = [len(R), *n[1:]]; rap[hva] = f'{bort} ring out, {inn} islands in'
                elif l in ('bld', 'quay'):
                    K, a, b = [poster(x, l) for x in (raa(z), Q['med'][l].tobytes(), Q['uten'][l].tobytes())]; R, bort, inn = bytt_ut(K, a, b, hva, lambda q: q[:3] + q[-1:])
                    if bort or inn: ny = pakk(R, l); n = [len(R), *n[1:]]; rap[hva] = f'{bort} out, {inn} in'
                    if l == 'quay': kai = ny or raa(z)
                elif l == 'pier':   # (a quay's line turned, so that its water is on its left)
                    K, a, b = [[(c, tuple(P)) for c, P in rett.decode(x)] for x in (raa(z), Q['med'][l].tobytes(), Q['uten'][l].tobytes())]; R, bort, inn = bytt_ut(K, a, b, hva, lambda q: (q[0], tuple(sorted(q[1]))))
                    if bort or inn: ny = rett.encode(R); n = [len(R), *n[1:]]; rap[hva] = f'{bort} turned'
                elif l == 'shore':
                    K, a, b = [strand(x) for x in (raa(z), Q['med'][l].tobytes(), Q['uten'][l].tobytes())]; R = [bytt_ut(*q, hva) for q in zip(K, a, b)]
                    if any(q[1] or q[2] for q in R): ny = strandb([q[0] for q in R]); n = [sum(len(q[0]) for q in R), *n[1:]]; rap[hva] = f'{sum(q[1] for q in R)} out, {sum(q[2] for q in R)} in'
                elif l in ('road', 'bridge', 'water', 'names'):
                    if l != 'names' and Q['med'][l].tobytes() != Q['uten'][l].tobytes(): raise SystemExit(hva + ' changes too')
                elif l == 'npc':   # the boats: with the release's quays and land, and with them put right; a harbour the two agree on stays as it is
                    ny, n2_, tekst = trafikk(t, raa(z), [raa(q[3]) for q in B if q[0] == 'quay'][0], kai, union_all(M).buffer(50)); n = [n2_, *n[1:]] if ny else n; rap[hva] = tekst
                else: raise SystemExit(f'{hva}: a layer this file does not know')
                if ny is not None and ny != raa(z): nye.append((l, bx, by, pack.raw_deflate(ny), *n))
            if nye: BY[(kind, *t)] = (pk['file'], nye)
    return BY, rap
def trafikk(t, K, kai0, kai1, om):
    from shapely import Point
    ut = {}; P = []
    for v, k in zip(V, (kai0, kai1)): f = os.path.join(UT, f'kai-{v}-{t[0]}-{t[1]}'); open(f, 'wb').write(k); P.append((v, f, kjor(v, '_npc', f'{t[0]},{t[1]}', f, f + '.json')))
    for v, f, p in P:
        if p.wait(): raise SystemExit('npc failed')
        ut[v] = json.load(open(f + '.json'))['h']
    k = json.loads(K)['h']; S = lambda H: {(h['x'], h['z']): h for h in H}; a, b, c = S(ut['med']), S(ut['uten']), S(k)
    if set(a) != set(c) or any(a[q]['b'] != c[q]['b'] or [g[:2] for g in a[q]['g']] != [g[:2] for g in c[q]['g']] for q in c): raise SystemExit(f'{t} npc: the release has other harbours, boats or grounds')
    # every boat of the release stays. In the groups come the harbours farthest from the others first, until the tile has the boats npc.py
    # gives one at most (CAP): with its own rule 15 of the release's harbours had given theirs up for the 15 between Sjernarøyane
    import npc; R = list(k); inn = [h for q, h in b.items() if q not in c and om.contains(Point(h['x'], h['z']))]; n = sum(len(h['b']) for h in R); n0 = len(inn)
    while inn:
        h = max(inn, key=lambda h: min(np.hypot(h['x'] - r['x'], h['z'] - r['z']) for r in R)); inn.remove(h)
        if n + len(h['b']) <= npc.CAP: R.append(h); n += len(h['b'])
    return (json.dumps({'h': R}, ensure_ascii=False, separators=(',', ':')).encode() if len(R) > len(k) else None), n, f'{len(R) - len(k)} of {n0} new harbours in, the {len(k)} there stay as they are'

# ---- the overview: the core (land200, dc200, expo), the far heights of the two tiles, the coast at 300 m
def oversikt(om, skriv_dem=True):
    import national, pack
    from scipy import ndimage
    mp = os.path.join(SRC, 'manifest.json'); man = json.load(open(mp)); Ly = man['layers']; K = kjernen(SRC, ('land200', 'dc200', 'expo')); N = {v: os.path.join(mappe(v), 'out', 'national') for v in V}; rap = {}
    M = {v: np.load(os.path.join(N[v], 'land200.npy')) for v in V}; E = {v: np.load(os.path.join(N[v], 'expo500.npy')) for v in V}; F = {v: np.load(os.path.join(N[v], 'far.npz')) for v in V}
    ny = national.NY; tell_likt('land200', K['land200'][:ny].tobytes(), M['med'].tobytes())
    DC = {v: np.minimum(np.round(ndimage.distance_transform_edt(M[v] == 0) * 2), 255).astype(np.uint8) for v in V}; tell_likt('dc200', K['dc200'][:ny].tobytes(), DC['med'].tobytes())
    e = E['med'] > 0; tell_likt('expo', K['expo'][:len(e)][e].tobytes(), E['med'][e].tobytes()); ut = {k: a.copy() for k, a in K.items()}
    ut['land200'][:ny] = M['uten']; ut['dc200'][:ny] = DC['uten']; d = E['med'] != E['uten']; ut['expo'][:len(d)][d] = E['uten'][d]
    pk = [p for p in man['packs'] if p['kind'] == 'core'][0]; h, B = deler(os.path.join(SRC, pk['file'])); R = []; chk = {k: hashlib.sha256() for k in K}
    for l, bx, by, z, *n in B:
        if l in K:
            q = Ly[l]['n']; s = (slice(by * q, (by + 1) * q), slice(bx * q, (bx + 1) * q)); chk[l].update(np.ascontiguousarray(ut[l][s]).tobytes())
            if (K[l][s] != ut[l][s]).any(): z = pack.raw_deflate(pack.encode(ut[l][s], Ly[l]['type'])); rap[l] = rap.get(l, []) + [(bx, by, int((K[l][s] != ut[l][s]).sum()))]
        R.append((l, bx, by, z, *n))
    if not skriv_dem: return rap
    def ny_pakke(pk, kind, navn, h, R):
        f, hh, n = skriv(SRC, kind, navn, h, R)
        if f != pk['file']: os.remove(os.path.join(SRC, pk['file']))
        pk.update(file=f, hash=hh, bytes=n)
    ny_pakke(pk, 'core', '0-0', h, R); man['check'] = {**man['check'], **{k: v.hexdigest()[:16] for k, v in chk.items()}}
    for t in FLISER:
        pk = [p for p in man['packs'] if p['kind'] == 'far' and tuple(p['tile']) == t][0]; h, B = deler(os.path.join(SRC, pk['file'])); k = f'{t[0]}_{t[1]}'; assert len(B) == 1 and B[0][0] == 'far'
        tell_likt(f'far {t}', raa(B[0][3]), pack.med16(F['med'][k])); rap[f'far {t}'] = int((F['med'][k] != F['uten'][k]).sum()); ny_pakke(pk, 'far', f'{t[0]}-{t[1]}', h, [(*B[0][:3], pack.raw_deflate(pack.med16(F['uten'][k])), *B[0][4:])])
    from shapely import Polygon
    pk = [p for p in man['packs'] if p['kind'] == 'chart0'][0]; h, B = deler(os.path.join(SRC, pk['file'])); R = []
    for l, bx, by, z, *n in B:
        if l == 'coast0':   # (units of 10 m; the islands have their own rings there already)
            A = rett.decode(raa(z)); bort = [i for i, (c, P) in enumerate(A) if c == 0 and len(P) > 2 and any(Polygon([(x / 100, y / 100) for x, y in P]).buffer(0).symmetric_difference(o).area < .1 * o.area for o in om.values())]
            if len(bort) != len(om): raise SystemExit(f'coast0: {len(bort)} rings for {len(om)} groups')
            A = [q for i, q in enumerate(A) if i not in bort]; z = pack.raw_deflate(rett.encode(A)); n = [len(A), *n[1:]] if n else n; rap['coast0'] = f'{len(bort)} rings out of {len(A) + len(bort)}'
        R.append((l, bx, by, z, *n))
    ny_pakke(pk, 'chart0', '0-0', h, R); json.dump(man, open(mp, 'w'), separators=(',', ':')); return rap

def lag():
    om = omriss(); BY, rap = fliser(om); blokker = []; body = []; off = 0
    for (kind, *t), (f, B) in sorted(BY.items()):
        for l, bx, by, z, *n in B: blokker.append([f, l, bx, by, off, len(z), *n]); body.append(z); off += len(z)
    h = {'kind': 'rett', 'hva': 'Sjernarøyane and Fisterøyene (Ryfylke): the sounds between the islands are sea (tools/map/grupper.py, step 347)', 'kilde': 'Overture ' + UTGAVE + ' (OpenStreetMap, ODbL), as the release for the rest',
         'omriss': {k: [[round(x * 1000), round(y * 1000)] for x, y in o.exterior.coords[:-1]] for k, o in om.items()}, 'blocks': blokker}
    hj = json.dumps(h, separators=(',', ':'), ensure_ascii=False).encode(); open(FIL, 'wb').write(b'KMP1' + len(hj).to_bytes(4, 'little') + hj + b''.join(body))
    print(json.dumps({'fil': os.path.basename(FIL), 'kb': os.path.getsize(FIL) // 1000, 'blokker': len(blokker), 'i pakkene': sorted({b[0] for b in blokker})}))
    for k, v in {**rap, **oversikt(om)}.items(): print(' ', k, v)

# ---- the whole of Norway's land against the source
def spill_maske(d):
    P = {}
    for p in json.load(open(os.path.join(d, 'manifest.json')))['packs']:
        if p['kind'] == 'sim': P.setdefault(tuple(p['tile']), []).append(p['file'])
    def les(t):
        M = np.zeros((2000, 2000), bool)
        for f in P[t]:
            for l, bx, by, z, *_ in deler(os.path.join(d, f))[1]:
                if l == 'mask': i, j = (by - t[1] * 5) * 400, (bx - t[0] * 5) * 400; M[i:i + 400, j:j + 400] = np.frombuffer(raa(z), np.uint8).reshape(400, 400) > 0
        return M
    return sorted(P), les
def land(k=0, n=1, *mapper):   # (several joined maps at once: the source is fetched once)
    os.environ.setdefault('KYST_OV', UTGAVE); import ov, frame; from shapely import from_wkb; from region import fill
    mapper = mapper or (os.path.join(HER, 'out', 'game'),); K = [spill_maske(d) for d in mapper]; T = K[0][0]; galt = [{} for _ in K]; sum_ = [[0., 0.] for _ in K]; sett = set(); t0 = time.time(); km2 = .000625
    for x, y in T[k::n]:
        t = ov._features('base/land', frame.Region('t', x * 5, y * 5, x * 5 + 5, y * 5 + 5).lonlat_box(.6), ['id', 'geometry', 'subtype', 'class', 'names'], workers=3); A = [[], []]
        for r in (t.to_pylist() if t is not None else ()):   # (None: no land in the source there)
            if r['subtype'] == 'land' and r['geometry'] is not None:
                g = from_wkb(r['geometry'])
                if g.geom_type in ('Polygon', 'MultiPolygon'): A[r['class'] == 'archipelago'].append((g, (r['names'] or {}).get('primary')))
        F = lambda g: fill(g, .025, x * 2000, y * 2000, 2000, 2000) > 0
        L = F([g for g, _ in A[0]]) if A[0] else np.zeros((2000, 2000), bool); G = [(nm, F([g])) for g, nm in A[1]]; sett |= {nm for nm, _ in G}
        for i, (_, les) in enumerate(K):
            M = les((x, y)); sum_[i][0] += float((M & ~L).sum()) * km2; sum_[i][1] += float((L & ~M).sum()) * km2
            for nm, g in G: galt[i][nm] = galt[i].get(nm, 0) + float((M & ~L & g).sum()) * km2
    for d, q, u in zip(mapper, galt, sum_):
        print(json.dumps({'kart': d[-60:], 'del': f'{k}/{n}', 'fliser': len(T[k::n]), 'grupper': len(sett), 'sjø som er land i en gruppe (km2)': {a: round(b, 2) for a, b in q.items() if b >= HOLD}, 'land for mye, for lite (km2)': [round(v, 1) for v in u], 's': round(time.time() - t0)}, ensure_ascii=False))
    return 1 if any(b >= HOLD for q in galt for b in q.values()) else 0

# ---- the blocks that differ between two joined maps
def tell(a, b):
    def alle(d):
        m = json.load(open(os.path.join(d, 'manifest.json'))); ut = {}
        for p in m['packs']:
            if p['kind'] in ('dtm', 'sjo'): ut[(p['kind'], *p.get('block', p.get('mid')))] = (p['hash'],); continue
            for l, bx, by, z, *n in deler(os.path.join(d, p['file']))[1]: ut[(p['kind'], l, bx, by)] = (hashlib.sha256(raa(z)).hexdigest(), *n)
        return ut, {k: v for k, v in m.items() if k not in ('packs', 'src')}
    (A, ma), (B, mb) = alle(a), alle(b); ulik = {}; n = {}
    for k in set(A) | set(B):
        n[k[0]] = n.get(k[0], 0) + 1
        if A.get(k) != B.get(k): ulik.setdefault(f'{k[0]} {k[1]}' if k[0] not in ('dtm', 'sjo') else k[0], []).append(list(k[2:]) if k[0] not in ('dtm', 'sjo') else list(k[1:]))
    print(json.dumps({'blokker': n, 'manifestets lag like': ma == mb, 'ulike': sum(map(len, ulik.values()))}, ensure_ascii=False))
    for k, v in sorted(ulik.items()): print(' ', k, len(v), sorted(v))
    return ulik

def prove():
    from shapely import Polygon, box
    n = 0
    def sjekk(ok, hva):
        nonlocal n; n += not ok; print('OK ' if ok else 'FEIL', hva)
    g, oy, ved, ute = [(1000, 1000), (5000, 1000), (5000, 5000), (1000, 5000)], [(2000, 2000), (3000, 2000), (3000, 3000), (2000, 3000)], [(5000, 5000), (6000, 5000), (6000, 6000), (5000, 6000)], [(8000, 8000), (9000, 8000), (9000, 9000)]
    R, b, i = kyst([(0, g), (0, ved), (0, ute)], [(0, oy), (0, ved), (0, ute)], [Polygon(g)], 'prove')
    sjekk(R == [(0, ved), (0, ute), (0, oy)] and (b, i) == (1, 1), 'the outline goes, the island comes, an island that shares a corner with the outline stays as it is')
    sjekk(round(flate(R).area) == 2500000, 'the land is the three islands')
    try: kyst([(0, ute)], [], [Polygon(g)], 'prove'); sjekk(False, 'no ring covers the outline: stopped')
    except SystemExit: sjekk(True, 'no ring covers the outline: stopped')
    R, b, i = bytt_ut([1, 2, 3, 2], [2, 3], [3, 4], 'prove'); sjekk(R == [1, 3, 2, 4] and (b, i) == (1, 1), 'what differs between the two builds is moved, and only that')
    try: bytt_ut([1], [2], [], 'prove'); sjekk(False, 'what goes is not in the release: stopped')
    except SystemExit: sjekk(True, 'what goes is not in the release: stopped')
    P = [(1, 2, 3, 4, 5, 6), (65535, 0, 7, 8, 9, 255)]; sjekk(poster(pakk(P, 'bld'), 'bld') == P, 'the houses packed and read again')
    P = [(1, 2, 3, 4, 5, 6), (65535, 0, 700, 8, 9, 3)]; sjekk(poster(pakk(P, 'quay'), 'quay') == P, 'the quays packed and read again')
    import pack; A = np.random.default_rng(1).integers(-9000, 9000, (40, 40)).astype(np.int16); sjekk(all((unmed(pack.encode(A.astype(pack.DT[q]), q), 40, q) == A.astype(pack.DT[q])).all() for q in pack.DT), 'the predictors undone')
    # rett.py: the blocks go in where they belong, and a release that has the fault itself is stopped
    def stopper(f, *a):
        try: f(*a); return False
        except (SystemExit, AssertionError): return True
    h = {'blocks': [['a', 0, 0, 0, 2], ['b', 0, 0, 2, 3, 7], ['a', 1, 0, 5, 1]]}; h2, r2 = rett.bytt(h, b'AABBBC', {('b', 0, 0): (b'xxxx', [9])})
    sjekk((h2['blocks'], r2) == ([['a', 0, 0, 0, 2], ['b', 0, 0, 2, 4, 9], ['a', 1, 0, 6, 1]], b'AAxxxxC'), 'a block is put in the place of its own, and the others stay')
    sjekk(stopper(rett.bytt, h, b'AABBBC', {('c', 0, 0): (b'', [])}), 'a block the pack has not: stopped')
    O, RB = rett.grupper(); fylt = {k: [(0, [(x - 4 * 50000, z - int(z // 50000) * 50000) for x, z in R])] for k, R in O.items()}; fl = {k: (4, int(R[0][1] // 50000)) for k, R in O.items()}
    sjekk(len(O) == 2 and len(RB) == 8 and all(rett.er_gruppe(fylt[k][0][1], *fl[k], O) for k in O), 'the outlines are known again in the fine coast')
    sjekk(not rett.er_gruppe([(x + 300, y) for x, y in fylt['Sjernarøyane'][0][1]], *fl['Sjernarøyane'], O), 'a coast that is not the outline is left alone')
    alle = set(RB); oy_ = {(4, 28): [(0, oy)]}; sjekk(not stopper(rett.ferdig, alle, RB, O, oy_) and not stopper(rett.ferdig, set(), RB, O, oy_), 'the release it was made for, and a later one without the fault, pass')
    sjekk(stopper(rett.ferdig, set(list(alle)[:3]), RB, O, oy_), 'only some of the packs: stopped'); sjekk(stopper(rett.ferdig, set(), RB, O, {fl['Sjernarøyane']: fylt['Sjernarøyane']}), 'a later release with the sounds still filled: stopped')
    # the lights that were missing: put in once, and not where a release has them
    import sjomerker; d = {'lights': [], 'marks': [], 'rocks': []}; n1 = rett.merker(d); n2 = rett.merker(d); sjekk(n1 == {'lights': 5, 'marks': 2} and n2 == {} and [L[7] for L in d['lights']] == ['Andenes', 'Utsira', 'Nedstrand', 'Munkholmen', 'Ona'], 'five lights and two marks in, once')
    t = {'seamark:type': 'light_minor', 'seamark:name': 'X', 'seamark:light:colour': 'white', 'seamark:light:character': 'Fl', 'seamark:light:period': '6', 'seamark:light:height': '20', 'seamark:light:range': '10'}
    e = lambda i, lon, **k: {'type': {'n': 'node', 'w': 'way', 'a': 'way'}[i[0]], 'id': i, 'lat': 69.3, 'lon': lon, 'tags': dict(t, **k)}
    c = lambda *E: (lambda d: (len(d['lights']), len(d['marks'])))(sjomerker.convert(sjomerker.samlet(E)))
    sjekk([c(e('w5', 16.1), e('a10', 16.1)), c(e('n1', 16.1), e('w5', 16.1001), e('a10', 16.1001)), c(e('w5', 16.1), e('n2', 16.2)), c(e('w5', 16.1, **{'seamark:name': 'Y'}), e('n1', 16.1008))] == [(1, 1), (1, 1), (2, 2), (1, 1)], 'a lighthouse drawn as its building is one light, and none where the point is there')
    return 1 if n else 0

if __name__ == '__main__':
    a = sys.argv[1:]; t = lambda s: tuple(map(int, s.split(',')))
    if a[:1] == ['_land']: _land()
    elif a[:1] == ['_flis']: _flis(t(a[1]))
    elif a[:1] == ['_npc']: _npc(t(a[1]), a[2], a[3])
    elif a[:1] == ['bygg']: bygg()
    elif a[:1] == ['lag']: lag()
    elif a[:1] == ['land']: sys.exit(land(*(map(int, a[1:3]) if len(a) > 2 else (0, 1)), *a[3:]))
    elif a[:1] == ['tell']: tell(a[1], a[2])
    elif a[:1] == ['prove']: sys.exit(prove())
    else: print(open(os.path.abspath(__file__), encoding='utf-8').read().split('import os, sys')[0])
