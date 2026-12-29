# Hva flytter seg når en norsk flis bygges med en nyere kartutgave fra Overture (VK1, 29.12.2026; docs/planer/verden.md)?
# Leser flisene fra tools/map/coast.py (out/national, bygd med KYST_OV=<utgaven>) mot de samme flisene i kart-31, som spillet bruker.
#   python3 tools/verden/sammenlign.py <mappa med kart-game pakket ut> 4,30 7,20 25,2
import sys, os, json, glob, zlib, numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree
HER = os.path.dirname(os.path.abspath(__file__)); NAT = os.path.join(HER, '..', 'map', 'out', 'national')

def pakke(d, kind, t):
    f = glob.glob(os.path.join(d, f'{kind}-{t[0]}-{t[1]}-*.wasm'))[0]; b = open(f, 'rb').read(); n = int.from_bytes(b[4:8], 'little'); h = json.loads(b[8:8 + n]); at = 8 + n
    return [(l, bx, by, zlib.decompress(b[at + o:at + o + ln], -15)) for l, bx, by, o, ln, *_ in h['blocks']]
def maske(d, t):
    M = np.zeros((2000, 2000), np.uint8)
    for l, bx, by, r in pakke(d, 'sim', t):
        if l == 'mask': j, i = (by - t[1] * 5) * 400, (bx - t[0] * 5) * 400; M[j:j + 400, i:i + 400] = np.frombuffer(r, np.uint8).reshape(400, 400)
    return M
def vei(b):   # vectors.py lines(): lengden per klasse
    p = 0; out = {}
    def vi():
        nonlocal p; v = s = 0
        while True:
            c = b[p]; p += 1; v |= (c & 127) << s; s += 7
            if c < 128: return v
    for _ in range(vi()):
        c, n = vi(), vi(); x = y = 0; L = 0.0
        for k in range(n):
            a, e = vi(), vi(); dx, dy = (a >> 1) ^ -(a & 1), (e >> 1) ^ -(e & 1); x += dx; y += dy; L += np.hypot(dx, dy) if k else 0
        out[c] = out.get(c, 0) + L
    return out
def pkt(b, n): return np.stack([np.frombuffer(b[:2 * n], np.uint16), np.frombuffer(b[2 * n:4 * n], np.uint16)], 1).astype(float)
def treff(A, B, r): return float((cKDTree(B).query(A, distance_upper_bound=r)[0] < np.inf).mean()) if len(A) and len(B) else float('nan')

def main(d, T):
    for t in T:
        a = maske(d, t) > 0; b = np.load(os.path.join(NAT, 'tiles', f'{t[0]}_{t[1]}.npz'))['mask'] > 0
        kyst = (a & ~ndimage.binary_erosion(a, border_value=1)).sum() * 0.025; ny, bort = (b & ~a), (a & ~b); far = lambda x, y: int((x & (ndimage.distance_transform_edt(~y) > 2.5)).sum())   # over to celler (50 m) fra kysten som var
        print(f'flis {t}: land {a.sum() * 625e-6:.1f} km2, kystlinje {kyst:.0f} km (25 m-celler). Nytt land {ny.sum() * 625e-6:.3f} km2, borte {bort.sum() * 625e-6:.3f} km2 = {100 * (ny.sum() + bort.sum()) / a.sum():.3f} % av landet, '
              f'{(ny.sum() + bort.sum()) * 625 / kyst / 1000:.2f} m i snitt langs kysten; mer enn 50 m unna den gamle kysten: {far(ny, a)} nye og {far(bort, ~a)} borte celler')
        V = {l: r for l, _, _, r in pakke(d, 'vec', t)}; z = np.load(os.path.join(NAT, 'vec', f'{t[0]}_{t[1]}.npz')); H = json.loads(open(glob.glob(os.path.join(d, f'vec-{t[0]}-{t[1]}-*.wasm'))[0], 'rb').read()[8:].split(b'}', 1)[0] + b'}')
        n = {x[0]: x[5] for x in H['blocks']}
        for k, r in (('bld', 5), ('quay', 10)):
            A, B = pkt(V[k], n[k]), pkt(z[k].tobytes(), int(z[k + '_n'])); print(f'   {k:5} {n[k]:6} -> {len(B):6}   av dagens står {100 * treff(A, B, r):.1f} % innenfor {r} m; av de nye fantes {100 * treff(B, A, r):.1f} %')
        for k in ('road', 'pier'):
            A, B = vei(V[k]), vei(z[k].tobytes()); print(f'   {k:5} {n[k]:6} -> {int(z[k + "_n"]):6} linjer, {sum(A.values()) / 1000:.1f} -> {sum(B.values()) / 1000:.1f} km' + (f' (kai {A.get(2, 0) / 1000:.2f} -> {B.get(2, 0) / 1000:.2f}, molo {A.get(1, 0) / 1000:.2f} -> {B.get(1, 0) / 1000:.2f})' if k == 'pier' else ''))
if __name__ == '__main__': main(sys.argv[1], [tuple(map(int, a.split(','))) for a in sys.argv[2:]])
