"""What stands on a Norwegian fishing quay, made once for all the harbour buildings (steg 321, 29.12.2026, docs/planer/bygg-2.md): buoys, coils of
rope, heaps of net, fish boxes, tubs, barrels, cod pots, tyres, pallets, a drying pole's fish, seaweed on a pile; and the walls and the
weather they share (board on board, vaer). Every function lays its faces in an Acc (bpyutil.py) and takes its materials as arguments, so
each building keeps its own colours and zones. x along the quay, y inland, z up; metres.

The sizes are the real ones: a polyform buoy 30-50 cm, a fish box 80 x 48 x 18 cm for 40 kg, an insulated tub 120 x 100 x 76 cm for 660 l,
a herring barrel 72 cm high and 46 wide, a two-chamber cod pot 100 x 150 x 120 cm, folded 15 cm."""
import math, random
from mathutils import Vector as V
from bpyutil import acyl, abox, obox, atorus, beam, board, frame_of


def smooth(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)
def hash1(*k):
    h = 0x9E3779B9
    for q in k: h = ((h ^ (int(q) & 0xFFFFFFFF)) * 0x01000193) & 0xFFFFFFFF; h ^= h >> 13
    return (h & 0xFFFFFF) / 0xFFFFFF


def rings(A, R, mf, cap0=True, cap1=True, closed=True):
    """a skin over rings of points (each a list, all as long): mf(i, k) gives the material of ring i's face k"""
    vs = [[A.v(p) for p in r] for r in R]; n = len(R[0]); cen = [sum((V(p) for p in r), V()) / n for r in R]
    for i in range(len(vs) - 1):
        for k in range(n if closed else n - 1):
            j = (k + 1) % n; q = [vs[i][k], vs[i][j], vs[i + 1][j], vs[i + 1][k]]; c = sum((v.co for v in q), V()) / 4
            A.f(q, mf(i, k), c - (cen[i] + cen[i + 1]) / 2)
    if cap0: A.f(list(vs[0]), mf(0, 0), cen[0] - cen[1])
    if cap1: A.f(list(vs[-1]), mf(len(vs) - 2, 0), cen[-1] - cen[-2])


def tau(A, pts, r, m, seg=5):
    """a rope or a pipe through the points"""
    pts = [V(p) for p in pts]; R = []
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]); s, u, _ = frame_of(d if d.length > 1e-6 else V((0, 0, 1)))
        R.append([p + (s * math.cos(a) + u * math.sin(a)) * r for a in [2 * math.pi * k / seg for k in range(seg)]])
    rings(A, R, lambda i, k: m, False, False)


def heng(p, q, d, n=8):
    """points along a rope hanging d under the straight line from p to q"""
    p = V(p); q = V(q); return [p + (q - p) * (i / n) - V((0, 0, d * 4 * (i / n) * (1 - i / n))) for i in range(n + 1)]


def blaase(A, c, r, m, mt, up=(0, 0, 1), seg=12):
    """a net buoy: a pear of soft plastic with its thicker eye on top"""
    c = V(c); s, u, d = frame_of(V(up)); P = [(-1.0, 0.0), (-0.92, 0.38), (-0.7, 0.71), (-0.35, 0.94), (0.05, 1.0), (0.45, 0.9), (0.8, 0.64), (1.05, 0.32), (1.18, 0.17)]
    R = [[c + d * (h * r) + (s * math.cos(a) + u * math.sin(a)) * max(w, 0.02) * r for a in [2 * math.pi * k / seg for k in range(seg)]] for h, w in P]
    rings(A, R, lambda i, k: mt if i >= 6 else m, True, True)
    atorus(A, c + d * (1.3 * r), s, 0.13 * r, 0.05 * r, lambda a: mt, 8, 5)


def kveil(A, c, R, m, turns=5, r=0.022, rr=None, h=3):
    """a coil of rope thrown on the deck: turns that wander, h layers"""
    rr = rr or random.Random(3); c = V(c); P = []; n = 16 * turns
    for i in range(n + 1):
        a = 2 * math.pi * i / 16; lag = i / n * h; q = R * (1 - 0.12 * (lag % 1.0) + 0.05 * math.sin(a * 0.37 + 1.0)) * (1 + rr.uniform(-0.02, 0.02))
        P.append(c + V((math.cos(a) * q + 0.02 * math.sin(a * 0.21), math.sin(a) * q, r + int(lag) * r * 1.7 + rr.uniform(0, 0.006))))
    e = P[-1]; P += [e + V((0.12, 0.08, -h * r * 1.2)), e + V((0.3, 0.02, -h * r * 1.7 - 0.01)), e + V((0.5, -0.1, -h * r * 1.7 - 0.01))]
    tau(A, P, r, m, 5)


def garnhaug(A, c, sx, sy, h, rr, mnet, mline, mflo, n=14, lines=5, flo=0.034, lett=False):
    """a heap of nets: a soft mound with folds, the float lines lying over it in loops with their floats (lett: rough floats, for a heap seen from a boat)"""
    c = V(c); f = [rr.uniform(0, 6.28) for _ in range(6)]
    def H(x, y):   # x, y in -1..1
        q = math.hypot(x, y) * (1 + 0.12 * math.sin(3 * math.atan2(y, x) + f[0]) + 0.07 * math.sin(7 * math.atan2(y, x) + f[1]))
        return h * smooth(1.05 - q) * (0.74 + 0.20 * math.sin(4.1 * x + 2.2 * y + f[2]) + 0.17 * math.sin(9.0 * x - 5.0 * y + f[3]) + 0.13 * math.sin(15 * y + 6 * x + f[4]) + 0.10 * math.sin(21 * x - 13 * y + f[5]))
    g = [[A.v(c + V((sx * x, sy * y, max(0.0, H(x, y))))) for y in [(-1 + 2 * j / n) for j in range(n + 1)]] for x in [(-1 + 2 * i / n) for i in range(n + 1)]]
    for i in range(n):
        for j in range(n):
            q = [g[i][j], g[i + 1][j], g[i + 1][j + 1], g[i][j + 1]]
            if max(v.co.z for v in q) - c.z > 0.01: A.f(q, mnet, (0, 0, 1))
    for k in range(lines):
        a0, w, q0 = rr.uniform(0, 6.28), rr.uniform(0.25, 0.7), rr.uniform(-0.3, 0.3); P = []
        for i in range(15):
            t = i / 14; a = a0 + t * rr.uniform(3.2, 3.6); x, y = q0 + math.cos(a) * w * (1 - 0.3 * t), math.sin(a) * w; P.append(c + V((sx * x, sy * y, H(x, y) + 0.015)))
        tau(A, P, 0.011, mline, 4)
        for i in range(1, 14, 2 if lett else 1):
            d = (P[i + 1] - P[i - 1]).normalized(); s, u, _ = frame_of(d); o = P[i] + V((0, 0, flo * 0.7))
            rings(A, [[o + d * (q * flo) + (s * math.cos(a) + u * math.sin(a)) * (w * flo) for a in [2 * math.pi * k / (5 if lett else 8) for k in range(5 if lett else 8)]] for q, w in (((-1.6, 0.6), (0, 1.1), (1.6, 0.6)) if lett else ((-1.7, 0.45), (-1.2, 0.9), (0, 1.05), (1.2, 0.9), (1.7, 0.45)))], lambda i, k: mflo)


def kasse(A, c, a, m, h=0.18, L=0.8, B=0.48, fill=None):
    """a plastic fish box: the walls lean out, a rim, ribs under it and a hand hole in each end; fill a material for what is in it"""
    c = V(c); u = V((math.cos(a), math.sin(a), 0)); v = V((-math.sin(a), math.cos(a), 0)); P = lambda x, y, z: c + u * x + v * y + V((0, 0, z))
    def ring(l, b, z): return [P(-l / 2, -b / 2, z), P(l / 2, -b / 2, z), P(l / 2, b / 2, z), P(-l / 2, b / 2, z)]
    rings(A, [ring(L * 0.93, B * 0.91, 0.0), ring(L * 0.96, B * 0.95, h - 0.035), ring(L, B, h - 0.035), ring(L, B, h)], lambda i, k: m, True, False)
    q = [ring(L, B, h), ring(L - 0.05, B - 0.05, h), ring(L * 0.93 - 0.05, B * 0.91 - 0.05, 0.03 if fill is None else h - 0.05)]
    for i in range(2):
        for k in range(4):
            j = (k + 1) % 4; pts = [q[i][k], q[i][j], q[i + 1][j], q[i + 1][k]]; cc = sum(pts, V()) / 4; A.poly(pts, m, (0, 0, 1) if i == 0 else (c + V((0, 0, cc.z - c.z)) - cc))
    A.poly(q[2], fill or m, (0, 0, 1))
    for s in (-1, 1):   # the ribs along the long sides
        for k in range(4): x = -L * 0.33 + k * L * 0.22; obox(A, P(x, s * (B * 0.47), h * 0.42), u * 0.012, v * 0.012, V((0, 0, h * 0.4)), m, ('-z', '+z'))


def kar(A, c, a, m, mi=None, lokk=False, fill=None):
    """an insulated tub (660 l): feet for the fork, rounded corners, a thick wall; lokk a lid on it"""
    c = V(c); u = V((math.cos(a), math.sin(a), 0)); v = V((-math.sin(a), math.cos(a), 0)); L, B, Hh = 1.2, 1.0, 0.76; mi = mi or m
    def rr_(l, b, z, r=0.09):
        out = []
        for sx, sy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
            for k in range(3): t = math.radians(a0 + 45 * k); out.append(c + u * (sx * (l / 2 - r) + r * math.cos(t)) + v * (sy * (b / 2 - r) + r * math.sin(t)) + V((0, 0, z)))
        return out
    top = [rr_(L, B, Hh - 0.07), rr_(L, B, Hh)] if not lokk else [rr_(L, B, Hh - 0.07), rr_(L, B, Hh), rr_(L + 0.02, B + 0.02, Hh + 0.005), rr_(L + 0.02, B + 0.02, Hh + 0.05), rr_(L - 0.06, B - 0.06, Hh + 0.075)]
    rings(A, [rr_(L - 0.1, B - 0.1, 0.11), rr_(L - 0.05, B - 0.05, 0.13), rr_(L - 0.04, B - 0.04, Hh - 0.07)] + top, lambda i, k: m, True, lokk)
    if not lokk: rings_in(A, [rr_(L, B, Hh), rr_(L - 0.12, B - 0.12, Hh, 0.06), rr_(L - 0.16, B - 0.16, 0.2 if fill is None else Hh - 0.09, 0.06)], mi, fill or mi)
    for x in (-0.42, 0.0, 0.42): obox(A, c + u * x + V((0, 0, 0.055)), u * 0.07, v * (B / 2 - 0.06), V((0, 0, 0.055)), m, ('+z',))


def rings_in(A, R, m, mb):
    """the inside of a vessel: rings from the rim down, the bottom in mb"""
    vs = [[A.v(p) for p in r] for r in R]; n = len(R[0]); cen = sum((V(p) for p in R[0]), V()) / n
    for i in range(len(vs) - 1):
        for k in range(n):
            j = (k + 1) % n; q = [vs[i][k], vs[i][j], vs[i + 1][j], vs[i + 1][k]]; c = sum((v.co for v in q), V()) / 4
            A.f(q, m, (0, 0, 1) if i == 0 else V((cen.x - c.x, cen.y - c.y, 0.02)))
    A.f(list(vs[-1]), mb, (0, 0, 1))


def tonne(A, c, m, mb, h=0.72, r=0.23, seg=16, top=True, lying=None):
    """a stave barrel with its hoops, bulged; lying: the direction it lies in"""
    c = V(c); s, u, d = frame_of(V(lying) if lying else V((0, 0, 1))); T = [(0.0, 0.80), (0.14, 0.9), (0.32, 0.975), (0.5, 1.0), (0.68, 0.975), (0.86, 0.9), (1.0, 0.80)]
    P = lambda t, q: [c + d * (t * h) + (s * math.cos(a) + u * math.sin(a)) * (q * r) for a in [2 * math.pi * k / seg for k in range(seg)]]
    rings(A, [P(t, q) for t, q in T], lambda i, k: m, True, False); rings_in(A, [P(1.0, 0.80), P(1.0, 0.70), P(0.955, 0.70)], m, m) if not lying else rings(A, [P(1.0, 0.8), P(1.0, 0.79)], lambda i, k: m, False, True)
    for t, q in ((0.05, 0.85), (0.2, 0.945), (0.8, 0.945), (0.95, 0.85)): rings(A, [P(t - 0.024, q + 0.012), P(t + 0.024, q + 0.012 + (0.02 if t < 0.5 else -0.02))], lambda i, k: mb, False, False)


def dekkr(A, c, ax, m, R=0.3, r=0.1, seg=20):
    """an old tyre: flat tread, bulged sides, open in the middle"""
    c = V(c); s, u, d = frame_of(V(ax)); prof = [(-0.5, -0.55), (-0.95, -0.2), (-0.95, 0.35), (-0.72, 0.62), (-0.7, 1.0), (0.7, 1.0), (0.72, 0.62), (0.95, 0.35), (0.95, -0.2), (0.5, -0.55)]
    R_ = [[c + (s * math.cos(a) + u * math.sin(a)) * (R + q * r) + d * (w * r) for w, q in prof] for a in [2 * math.pi * k / seg for k in range(seg)]]
    vs = [[A.v(p) for p in q] for q in R_]
    for i in range(seg):
        a = 2 * math.pi * (i + 0.5) / seg; cc = c + (s * math.cos(a) + u * math.sin(a)) * R
        for k in range(len(prof)):
            j = (k + 1) % len(prof); q = [vs[i][k], vs[i][j], vs[(i + 1) % seg][j], vs[(i + 1) % seg][k]]
            if k == len(prof) - 1: continue        # (open to the inside of the tyre)
            A.f(q, m, sum((v.co for v in q), V()) / 4 - cc)


def teine(A, c, a, ms, mn, mf, flat=False, L=1.5, B=1.0, H=1.1):
    """a cod pot: the steel frames with the net between them, drawn as its own thin lines; flat: folded, as they are stacked"""
    c = V(c); u = V((math.cos(a), math.sin(a), 0)); v = V((-math.sin(a), math.cos(a), 0)); h = 0.13 if flat else H; P = lambda x, y, z: c + u * x + v * y + V((0, 0, z))
    fr = lambda z: [P(-L / 2, -B / 2, z), P(L / 2, -B / 2, z), P(L / 2, B / 2, z), P(-L / 2, B / 2, z)]
    for z in ((0.015, h) if flat else (0.015, h / 2, h)):
        q = fr(z); tau(A, q + [q[0]], 0.012, ms, 5)
    if flat:
        A.poly([p + V((0, 0, 0.05)) for p in fr(0.0)], mn, (0, 0, 1)); return
    for k in range(4):
        q0, q1 = fr(0.015), fr(h); j = (k + 1) % 4; tau(A, [q0[k], q1[k]], 0.008, ms, 4); e = q0[j] - q0[k]; n = max(4, int(e.length / 0.16))
        for i in range(n):      # the meshes, as leaning lines both ways
            t0, t1 = i / n, (i + 1.5) / n
            for ta, tb in ((t0, t1), (t1, t0)):
                if ta > 1 or tb > 1: continue
                tau(A, [q0[k] + e * ta, q1[k] + e * tb], 0.0045, mn, 3)
    blaase(A, P(0, 0, h - 0.18), 0.09, mf, mf, seg=8)


def torrfisk(A, p, m, rr, L=0.6, d=(0, 1, 0)):
    """a pair of gutted cod hung by the tails over a pole at p, the way they dry: flat, open in the belly, a little twisted"""
    p = V(p); d = V(d)
    for s in (-1, 1):
        l = L * rr.uniform(0.85, 1.12); tw = rr.uniform(-0.5, 0.5); o = p + d * (s * 0.055); R = []
        for t, w, th in ((-0.04, 0.012, 0.008), (0.05, 0.045, 0.01), (0.12, 0.022, 0.014), (0.35, 0.055, 0.022), (0.62, 0.085, 0.03), (0.85, 0.08, 0.03), (1.0, 0.045, 0.02)):
            a = tw * t + 0.25 * s; e = V((math.cos(a), math.sin(a), 0)); f = V((-math.sin(a), math.cos(a), 0)); c = o + V((0.02 * math.sin(3 * t), 0, 0.03 - t * l)) + d * (s * 0.03 * t)
            R.append([c + e * w, c + f * th, c - e * w, c - f * th * 0.3])
        rings(A, R, lambda i, k: m)


def tang(A, p, r, rr, m, m2, z0=0.05, z1=0.75, n=7):
    """bladder wrack on a pile at p (its foot's x, y): tufts that hang from the tide mark down along it"""
    for k in range(n):
        a = rr.uniform(0, 6.28); z = rr.uniform(z0 + 0.2, z1); l = rr.uniform(0.22, 0.5); w = rr.uniform(0.05, 0.11); e = V((math.cos(a), math.sin(a), 0)); t = V((-e.y, e.x, 0)); q = V((p[0], p[1], 0)); mm = m if rr.random() < 0.6 else m2
        P = [q + e * (r * 0.9) + V((0, 0, z)), q + e * (r + 0.05) + V((0, 0, z - 0.3 * l)), q + e * (r + 0.035) + t * rr.uniform(-0.05, 0.05) + V((0, 0, z - l))]; W = (w * 0.5, w, w * 0.25)
        for i in range(2): A.poly([P[i] - t * W[i], P[i] + t * W[i], P[i + 1] + t * W[i + 1], P[i + 1] - t * W[i + 1]], mm, e + V((0, 0, 0.3)))


def pall(A, c, a, m, L=1.2, B=0.8):
    """a pallet"""
    c = V(c); u = V((math.cos(a), math.sin(a), 0)); v = V((-math.sin(a), math.cos(a), 0)); P = lambda x, y, z: c + u * x + v * y + V((0, 0, z))
    for y in (-0.36, 0, 0.36):
        obox(A, P(0, y, 0.011), u * L / 2, v * 0.05, V((0, 0, 0.011)), m, ('-z',))
        for x in (-0.54, 0, 0.54): obox(A, P(x, y, 0.061), u * 0.07, v * 0.05, V((0, 0, 0.039)), m, ('-z', '+z'))
    for k in range(7): obox(A, P(-L / 2 + 0.05 + k * (L - 0.1) / 6, 0, 0.122), u * 0.05, v * B / 2, V((0, 0, 0.022)), m)


# ---------- the walls ----------
def kledning(A, a, b, nrm, zb, top, opens, rr, tones, cc=0.27, under=0.19, over=0.13, miss=0.0, lean=None, back=None, ends=0.05, cuts=(0.14, 0.42, 0.95, 1.8)):
    """standing board on board (tømmermannskledning), the wall the coast's sea houses have: under-boards side by side with a gap, and a
    narrower board over each gap. From a to b, facing nrm, from zb up to top(s) (s along the wall), round the openings [(s0, s1, z0, z1)];
    each board has corners at the heights in cuts over zb, so the weather can run down it (vaer). miss: how many over-boards are gone;
    tones: the materials the boards are drawn from; back: a material behind the gaps"""
    a = V((a[0], a[1], 0)); b = V((b[0], b[1], 0)); u = b - a; L = u.length; u.normalize(); n = V((nrm[0], nrm[1], 0)); N = max(2, round(L / cc)); c = L / N
    P = lambda s, z, o: a + u * s + n * o + V((0, 0, z)) + (lean(s, z) if lean else V())
    def bord(s0, s1, o, t, z0, m):
        pieces = [(s0, s1, z0, None)]
        for os0, os1, oz0, oz1 in opens:
            nx = []
            for pa, pb, za, zt in pieces:
                if pb <= os0 or pa >= os1: nx.append((pa, pb, za, zt)); continue
                if pa < os0 - 0.02: nx.append((pa, os0, za, zt))
                if pb > os1 + 0.02: nx.append((os1, pb, za, zt))
                ma, mb = max(pa, os0), min(pb, os1)
                if oz0 > za + 0.03: nx.append((ma, mb, za, oz0))
                nx.append((ma, mb, oz1, zt))
            pieces = nx
        for pa, pb, za, zt in pieces:
            ta = top(pa) if zt is None else zt; tb = top(pb) if zt is None else zt
            if max(ta, tb) - za < 0.02: continue
            zs = [za] + [zb + q for q in cuts if za + 0.04 < zb + q < min(ta, tb) - 0.05]; row = [(P(pa, z, o), P(pb, z, o)) for z in zs] + [(P(pa, max(ta, za), o), P(pb, max(tb, za), o))]
            for (p0, p1), (q0, q1) in zip(row, row[1:]):
                A.poly([p0, p1, q1, q0], m, n)
                for x, y, e in ((p0, q0, -u), (p1, q1, u)): A.poly([x, y, y - n * t, x - n * t], m, e)
            if zt is None or za == z0: A.poly([row[0][0], row[0][1], row[0][1] - n * t, row[0][0] - n * t], m, (0, 0, -1))
    for k in range(N):
        s = (k + 0.5) * c; w = under * rr.uniform(0.94, 1.06); bord(max(0, s - w / 2), min(L, s + w / 2), 0.022, 0.022, zb + rr.uniform(-ends, ends * 0.4), rr.choice(tones))
    for k in range(N + 1):
        if 0 < k < N and rr.random() < miss: continue
        s = k * c + rr.uniform(-0.012, 0.012); w = over * rr.uniform(0.92, 1.1); s0, s1 = max(0.0, s - w / 2), min(L, s + w / 2)
        bord(s0, s1, 0.044, 0.022, zb + rr.uniform(-ends * 1.3, ends * 0.3), rr.choice(tones))


def vaer(zb, top, opens=(), damp=0.5, lys=1.12, under=0.68, seed=0):
    """the weather on a wall as a tint for Acc.done: dark and green with damp at the foot (zb), silver where the sun and the rain reach,
    dark again under the eaves (top(p) the height of the roof over the point), streaks down from the sills (opens: [(p0, p1, z)] the sill's
    ends as points and its height). (point, material, normal) -> rgb, None for what is not a wall"""
    def t(p, m, n):
        h = p.z - zb; q = hash1(int(p.x * 3.7 + 1000), int(p.y * 3.7 + 1000), seed); q2 = hash1(int(p.x * 11 + 3000), int(p.y * 11 + 3000), seed + 7)
        k = smooth(h / (0.35 + 0.5 * q)); g = 1 - k; f = damp + (lys * (0.88 + 0.24 * q2) - damp) * k; f *= under + (1 - under) * smooth((top(p) - p.z) / 0.55)
        for a, b, z in opens:
            if p.z < z - 0.02 and (min(a[0], b[0]) - 0.12 < p.x < max(a[0], b[0]) + 0.12) and (min(a[1], b[1]) - 0.12 < p.y < max(a[1], b[1]) + 0.12): f *= 0.72 + 0.28 * smooth((z - p.z) / (0.9 + 0.8 * q))
        return (f * (1 - 0.10 * g), f * (1 - 0.01 * g), f * (1 - 0.16 * g))
    return t
