"""What sticks out through the plating from inside: every part's points against the hull's surface (havkit boats). A part that stands wholly
outside (an anchor pocket's rim, a rubbing bar, the roller on the bulwark) is left out: only plates that lie on both sides are named.

    python3.11 tools/boats/qa/poke.py <script>"""
import sys, os, math, importlib
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
nm = sys.argv[1]; sys.argv = [nm]
m = importlib.import_module(nm); import havkit as K, bpy
from bpyutil import reset
reset(); m.colours(); K.LV[0] = 2; o, g = m.build(True); C = {}
SKIP = ('hull', 'inside', 'hulltrim', 'under')
for ob in o + g:
    if ob.name.split('.')[0] in SKIP: continue
    M = [q.name for q in ob.data.materials]; V = [v.co for v in ob.data.vertices]; D = []
    for v in V:
        try: D.append(abs(v.y) - m.H.y(v.x, v.z) if m.XA < v.x < m.XF and v.z < m.top(v.x) - 0.02 and v.z > m.WL else -9)
        except Exception: D.append(-9)
    for f in ob.data.polygons:
        d = [D[i] for i in f.vertices]
        if max(d) > 0.015 and min(d) > -9: c = f.center; k = (ob.name.split('.')[0], M[f.material_index], round(c.x * 2) / 2, 1 if c.y > 0 else -1); q = C.setdefault(k, [0, 0, c.z, c.z]); q[0] += 1; q[1] = max(q[1], max(d)); q[2] = min(q[2], c.z); q[3] = max(q[3], c.z)
for k, q in sorted(C.items(), key=lambda t: (t[0][2], t[0][3])): print('%-8s %-8s x %.1f side %+d: %d flater, %.2f m ut, z %.2f-%.2f' % (*k, *q))
print('%d steder' % len(C))
