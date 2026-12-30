"""What goes through a pane of glass in a boat's GLB (no Blender needed): every edge of the boat's own parts that crosses a pane more than a
centimetre inside its outline (the snekke's sliding hatch stood through her windscreen, Jonas 28.12.2026: the clip check had it among 21
hits and called them harmless). The pane's own rubber and frame are left out: a piece within 3 cm of its edge that lies flat along it or goes all the way round it. One line per piece: the
pane, how far in from its edge, the paint zone, where in the game's frame (x to starboard, y over the water, z aft).

    python3 tools/boats/qa/glass.py src/data/boat-snekke26.b64 [...]
Leaves with 1 when something is found."""
import sys, os, struct, collections
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import glbdiff as G

def tris(d):
    b, A, _ = d['idx']; I = np.frombuffer(b, dtype={5123:'<u2', 5125:'<u4'}[A['componentType']], count=A['count']).reshape(-1, 3).astype(int); n = d['pos'][1]['count']
    P = np.frombuffer(d['pos'][0], dtype='<i2', count=n * 4).reshape(-1, 4)[:, :3] / 32767.0 * np.array(d['s']) + np.array(d['t']); pn = d['pnt'][0]; st = len(pn) // n
    return P, I, np.frombuffer(pn, dtype='u1').reshape(n, st)[:, 0]

def through(path, part='lod0', glass='glass', inset=0.010):
    J, R, B = G.load(path); D = G.parts(J, R, B)
    if glass not in D or part not in D: return None
    P, I, Z = tris(D[part]); GP, GI, _ = tris(D[glass]); key = {}; ids = [key.setdefault(tuple(np.round(p, 4)), len(key)) for p in GP]; up = list(range(len(key)))
    def root(a):
        while up[a] != a: up[a] = up[up[a]]; a = up[a]
        return a
    nm = [np.cross(GP[t[1]] - GP[t[0]], GP[t[2]] - GP[t[0]]) for t in GI]; nm = [n / max(1e-12, np.linalg.norm(n)) for n in nm]; ed = collections.defaultdict(list); tu = list(range(len(GI))); up = tu      # a pane: triangles side by side in one plane, or bent a little
    for i, t in enumerate(GI):
        for a in range(3): ed[tuple(sorted((ids[t[a]], ids[t[(a + 1) % 3]])))].append(i)
    for L in ed.values():
        for i in L[1:]:
            if nm[L[0]] @ nm[i] > 0.985: up[root(i)] = root(L[0])
    panes = collections.defaultdict(list)
    for i, t in enumerate(GI): panes[root(i)].append(t)
    kp = {}; pid = np.array([kp.setdefault(tuple(q), len(kp)) for q in np.round(P, 4)]); par = np.arange(len(kp))                       # the pieces of the boat: what hangs together
    def top(a):
        while par[a] != a: par[a] = par[par[a]]; a = par[a]
        return a
    for a, b, c in pid[I]: ra = top(a); par[top(b)] = ra; par[top(c)] = ra
    comp = np.array([top(a) for a in pid]); lo_, hi_ = {}, {}
    for c in np.unique(comp): q = P[comp == c]; lo_[c], hi_[c] = q.min(0), q.max(0)
    E = np.concatenate([I[:, [0, 1]], I[:, [1, 2]], I[:, [2, 0]]]); E = np.unique(np.sort(E, axis=1), axis=0); A0, A1 = P[E[:, 0]], P[E[:, 1]]; out = []
    for k, (r, T) in enumerate(sorted(panes.items(), key=lambda q: tuple(GP[q[1][0][0]]))):
        ec = collections.Counter(tuple(sorted((ids[t[a]], ids[t[(a + 1) % 3]]))) for t in T for a in range(3)); pt = {ids[i]: GP[i] for t in T for i in t}; rim = [(pt[a], pt[b]) for (a, b), n in ec.items() if n == 1]; gl, gh = np.min(list(pt.values()), 0), np.max(list(pt.values()), 0); w0 = gh - gl
        for t in T:
            a, b, c = GP[t]; n = np.cross(b - a, c - a); l = np.linalg.norm(n)
            if l < 1e-9: continue
            n /= l; lo, hi = np.minimum(np.minimum(a, b), c) - 1e-4, np.maximum(np.maximum(a, b), c) + 1e-4; q = np.all((np.maximum(A0, A1) >= lo) & (np.minimum(A0, A1) <= hi), axis=1); s, e = A0[q], A1[q]; zi = E[q, 0]
            if not len(s): continue
            ds, de = (s - a) @ n, (e - a) @ n; x = ds * de < -1e-10; s, e, ds, de, zi = s[x], e[x], ds[x], de[x], zi[x]
            if not len(s): continue
            H = s + (e - s) * (ds / (ds - de))[:, None]; m = np.stack([b - a, c - a], 1); uv = np.linalg.lstsq(m, (H - a).T, rcond=None)[0].T; inn = (uv[:, 0] >= -1e-6) & (uv[:, 1] >= -1e-6) & (uv.sum(1) <= 1 + 1e-6)
            for h, z in zip(H[inn], zi[inn]):
                dist = min(np.linalg.norm(h - (p + (w - p) * np.clip(np.dot(h - p, w - p) / max(1e-12, np.dot(w - p, w - p)), 0, 1))) for p, w in rim)
                c = comp[z]; own = dist < 0.030 and (np.ptp(P[comp == c] @ n) < 0.045 or np.all(lo_[c] <= gl + 0.05 * w0 + 0.004) and np.all(hi_[c] >= gh - 0.05 * w0 - 0.004) and np.all(hi_[c] - lo_[c] < w0 + 0.25))
                if dist > inset and not own: out.append(((k, int(c)), round(float(dist), 3), int(Z[z]), tuple(np.round(h, 3))))
    return out, len(panes)

if __name__ == '__main__':
    bad = 0
    for p in [a for a in sys.argv[1:] if a.endswith(('.b64', '.glb'))]:
        r = through(p)
        if r is None: print('%-32s ingen glassdel' % os.path.basename(p)); continue
        out, n = r; bad += len(out); print('%-32s %3d ruter, %4d kanter går gjennom glass' % (os.path.basename(p), n, len(out))); by = collections.defaultdict(list)
        for o in out: by[o[0]].append(o)
        for k, L in by.items():
            c = np.array([o[3] for o in L]); print('    rute %2d: %3d kanter, sone %s, inntil %.3f m inne, fra %s til %s' % (k[0], len(L), sorted({o[2] for o in L}), max(o[1] for o in L), np.round(c.min(0), 2), np.round(c.max(0), 2)))
    sys.exit(1 if bad else 0)
