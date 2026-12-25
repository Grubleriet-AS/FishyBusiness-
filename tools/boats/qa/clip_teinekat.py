"""The clip check for teinekat.py (sulebas-bygging.md kap. 5, 11-13; after clip_kyst15.py): every point of the fittings, the helm and the
motors against the outer sides, the two hulls and the tunnel, the working deck and the foredeck, and the wheelhouse's walls; the hull's own
decks against its sides. What may stand through is listed by place, with the reason.
    python3.11 tools/boats/qa/clip_teinekat.py"""
import os, sys, importlib.util, collections
BOATS = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, BOATS)
spec = importlib.util.spec_from_file_location('B', os.path.join(BOATS, 'teinekat.py')); B = importlib.util.module_from_spec(spec); sys.argv = ['x', 'fast', 'dry']; spec.loader.exec_module(B)
import bpy, bmesh
from bpyutil import *
reset(); B.colours(); solids, glass = B.build(True)
hits = collections.Counter(); ex = {}; n = 0
def report(o, why, m, p): k = (o.name, why, m); hits[k] += 1; ex.setdefault(k, tuple(round(v, 3) for v in p))
def station(x, z):
    """the station p whose outline, carried by the stem's curve, passes x at the height z"""
    p = x
    for _ in range(12): p = x - B.STEM(z) * B.bw(p)
    return min(p, B.XF)
for o in solids:
    me = o.data; mats = [m.name for m in me.materials]; seen = set()
    for f in me.polygons:
        mn = mats[f.material_index] if mats else '?'
        for vi in f.vertices:
            if (vi, mn) in seen: continue
            seen.add((vi, mn)); n += 1; x, y, z = o.matrix_world @ me.vertices[vi].co; a = abs(y)
            if not (B.XR1 + 0.02 < x < B.XF - 0.03): continue
            p = station(x, z); s = B.zs(p); port = any(x0 - 0.05 < x < x0 + l + 0.05 for x0, l in B.FREE) and abs(z - B.ZFR) < 0.12; out = any(abs(x - q) < 0.05 and abs(z - w) < 0.05 for q, _, w, _ in B.OUTL)
            if o.name == 'hull':
                if mn in ('deck', 'inner') and B.zc(p) + 0.05 < z < s - 0.002 and a > B.side_y(p, z) + 0.002 and not port: report(o, 'the deck outside the side', mn, (x, y, z))
                continue
            if port or out or (mn == 'inner' and x > B.XD1 - 0.02) or (mn == 'rubber' and x > 8.7): continue    # (the steps' backs go 1 cm into the foredeck's bulkhead; the corner pieces grip round the fender)
            fend = s - B.BAND - B.FEN - 0.06 < z < s - B.BAND + 0.06 and mn == 'rubber'        # (the corner pieces on the fender)
            if B.zc(p) + 0.05 < z < s - 0.004 and not fend:
                d = a - B.side_y(p, z); plate = 4.10 < x < 5.18 and y < 0 and mn == 'steel'      # (the wear plate and its bolts lie on the bulwark)
                if d > 0.002 and not plate: report(o, 'outside the side', mn, (x, y, z))
                foot = B.ZD if x < B.XD1 else B.ZFD
                if z > foot + 0.06 and d < 0.0 and x < B.XFD - 0.02:
                    yi = B.ysh(p) - B.CAP; b = B.foot_y(p, foot); t = (s - 0.052 - z) / max(0.02, s - 0.052 - foot - 0.05); yw = yi + 0.022 + (b - yi - 0.022) * max(0, min(1, t))
                    if a > yw + 0.012 and z < s - 0.06 and not plate: report(o, 'in the bulwark', mn, (x, y, z))
            dk = B.deck_z(x, y)
            if B.zt(p) + 0.03 < z < dk - 0.035 and x < B.XFD and not (B.WX0 - 0.02 < x < B.WX1 + 0.02 and a < B.WY + 0.02 and z > B.ZD - 0.03): report(o, 'under the deck', mn, (x, y, z))
            if z < B.zt(p) and o.name != 'under' and mn not in ('anode',): report(o, 'under the tunnel roof', mn, (x, y, z))
            # the wheelhouse: a point of the deck gear inside it, a point of the inside standing out through its walls
            zz = min(max(z, B.H.zf), B.H.zr)
            if B.Z0 + 0.03 < z < B.H.zr - 0.05:
                dmin = min((V((x, y, z)) - B.H.P(i, 0, zz)).dot(-B.H.nrm(i)) for i in range(6))         # (how far inside the nearest wall's outside)
                if -0.001 > dmin > -0.03 and mn in ('lin', 'cush', 'bezel', 'plot', 'switch') and not (x < B.WX0 or mn == 'lin'): report(o, 'the inside out through the wall', mn, (x, y, z))
                if dmin > 0.10 and mn in ('rope', 'rope2', 'crate', 'orange', 'hose', 'alu', 'mat', 'tread'): report(o, 'deck gear in the house', mn, (x, y, z))
print(n, 'punkter;', sum(hits.values()), 'treff')
for k, c in hits.most_common(30): print(c, k, ex[k])
