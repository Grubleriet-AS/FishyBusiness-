"""The clip check for juksebat.py and garnsjark.py (sulebas-bygging.md kap. 5, 11-13; after clip_teinekat.py): every point of the fittings,
the helm and the gear against the hull's outer side, the bulwark's inside, the decks and the wheelhouse's walls; the hull's own decks
against its sides. A script may expose CLIP_OK(name, material, x, y, z) -> True for what stands through on purpose.
    python3.11 tools/boats/qa/clip_jukse.py juksebat|garnsjark"""
import os, sys, importlib.util, collections
BOATS = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, BOATS); NAME = sys.argv[1]
spec = importlib.util.spec_from_file_location('B', os.path.join(BOATS, NAME + '.py')); B = importlib.util.module_from_spec(spec); sys.argv = ['x', 'fast', 'dry']; spec.loader.exec_module(B)
import bpy, bmesh
from bpyutil import *
reset(); B.colours(); solids, glass = B.build(True); H = B.H; OKF = getattr(B, 'CLIP_OK', lambda *a: False)
hits = collections.Counter(); ex = {}; n = 0
def report(o, why, m, p):
    if OKF(why, m, *p): return
    k = (o.name, why, m); hits[k] += 1; ex.setdefault(k, tuple(round(v, 3) for v in p))
def inhouse(x, y): return min((V((x, y, H.zf)) - H.P(i, 0, H.zf)).dot(-H.nrm(i)) for i in range(len(H.poly))) if hasattr(H, 'poly') else min((V((x, y, H.zf)) - H.P(i, 0, H.zf)).dot(-H.nrm(i)) for i in range(6))
for o in solids:
    me = o.data; mats = [m.name for m in me.materials]; seen = set()
    for f in me.polygons:
        mn = mats[f.material_index] if mats else '?'
        for vi in f.vertices:
            if (vi, mn) in seen: continue
            seen.add((vi, mn)); n += 1; x, y, z = o.matrix_world @ me.vertices[vi].co; a = abs(y)
            if not (0.02 < x < B.XF - 0.12): continue
            s = B.zs(x); port = any(x0 - 0.05 < x < x0 + l + 0.05 for x0, l in B.FREE) and abs(z - B.ZFR) < 0.13; lo = B.chine(x) + 0.05 if hasattr(B, "chine") else B.ZWK + 0.02   # (a round bilge has no chine: from the waterline up)
            if o.name == 'hull':
                if mn in ('deck', 'inner', 'nonslip', 'lin') and lo < z < s - 0.002 and a > B.side_y(x, z) + 0.002 and not port: report(o, 'the deck outside the side', mn, (x, y, z))
                continue
            if port: continue
            if lo < z < s - 0.006:
                d = a - B.side_y(x, z)
                if d > 0.002 and mn != 'rubber': report(o, 'outside the side', mn, (x, y, z))
                zd = B.z_deck(x); zt = s - 0.004
                if zd + 0.05 < z < zt and d < 0.0 and x > B.XD0 + 0.02:
                    b = B.ybw(x); yi = B.ysh(x) - B.CAP; yw = yi + (b - yi) * max(0.0, min(1.0, (zt - z) / max(0.02, zt - zd - 0.045)))
                    if a > yw + 0.012: report(o, 'in the bulwark', mn, (x, y, z))
            dk = B.deck_z(x, y); ih = inhouse(x, y)
            if lo < z < dk - 0.035 and ih < -0.03 and a < B.side_y(x, max(z, lo)): report(o, 'under the deck', mn, (x, y, z))
            if B.Z0 + 0.03 < z < H.zr - 0.05:
                zz = min(max(z, H.zf), H.zr); dm = min((V((x, y, z)) - H.P(i, 0, zz)).dot(-H.nrm(i)) for i in range(len(B.PLAN)))
                if -0.001 > dm > -0.03 and mn in ('cush', 'bezel', 'plot') and x > B.WX0: report(o, 'the inside out through the wall', mn, (x, y, z))
                if dm > 0.10 and mn in ('rope', 'rope2', 'crate', 'orange', 'hose', 'mat', 'net', 'net2'): report(o, 'deck gear in the house', mn, (x, y, z))
print(n, 'punkter;', sum(hits.values()), 'treff')
for k, c in hits.most_common(30): print(c, k, ex[k])
