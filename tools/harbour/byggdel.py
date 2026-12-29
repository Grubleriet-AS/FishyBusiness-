"""The parts the harbour's buildings are put together from (steg 324, docs/planer/bygg-2.md): walls of boards, steel, panels and render with
real openings in them, windows and doors with their casings, roofs of corrugated iron, asbestos sheet, slate, felt and folded steel with
barge boards and gutters, and the three quay fronts of the coast: timber piles, sheet piling and concrete. Every function lays its faces in an
Acc (bpyutil.py) and takes its materials as arguments (kaiting.py does the same for what stands about).

A wall is a Vegg: from a to b seen from outside from the left to the right, so its outward side is to the viewer. s runs along it from a, z up,
o out from it. x along the quay, y inland, z up; metres."""
import math, random
from mathutils import Vector as V
from bpyutil import acyl, abox, obox, atorus, beam, board
from kaiting import kledning, tau, dekkr, hash1, smooth, rings

RND = random.Random(11)


class Vegg:
    def __init__(self, a, b):
        self.a = V((a[0], a[1], 0)); self.b = V((b[0], b[1], 0)); d = self.b - self.a; self.L = d.length; self.u = d / self.L
        self.n = V((self.u.y, -self.u.x, 0))                    # (the viewer stands outside with a on the left: u to the right, n to the viewer)
    def P(self, s, z, o=0.0): return self.a + self.u * s + self.n * o + V((0, 0, z))
    def box(self, A, s0, s1, z0, z1, o0, o1, m, skip=()):
        """a box on the wall from s0 to s1 along it, z0 to z1 and o0 to o1 out from it ('-y' its back)"""
        obox(A, self.P((s0 + s1) / 2, (z0 + z1) / 2, (o0 + o1) / 2), self.u * ((s1 - s0) / 2), -self.n * ((o1 - o0) / 2), V((0, 0, (z1 - z0) / 2)), m, skip)
    def pl(self, A, s0, s1, z0, z1, o, m): A.poly([self.P(s0, z0, o), self.P(s1, z0, o), self.P(s1, z1, o), self.P(s0, z1, o)], m, self.n)


def flat(A, w, z0, top, opens, m, o=0.0, sx=1.4, sz=1.4, brk=(), dyp=0.0, mk=None):
    """a wall in one plane with its openings [(s0, s1, z0, z1)] cut out, in squares of sx by sz so shade and weather can lie on it; top(s) its
    upper edge, brk where it breaks (the ridge); dyp: how deep the openings' sides go in, in mk. m a material or m(s, z)"""
    xs = {0.0, w.L, *brk}
    for a, b, _, _ in opens: xs |= {max(0.0, a), min(w.L, b)}
    xs = sorted(xs); X = []
    for a, b in zip(xs, xs[1:]):
        if b - a < 1e-4: continue
        n = max(1, round((b - a) / sx)); X += [(a + (b - a) * k / n, a + (b - a) * (k + 1) / n) for k in range(n)]
    mf = m if callable(m) else (lambda s, z: m)
    for a, b in X:
        c = (a + b) / 2; cut = sorted((oz0, oz1) for oa, ob, oz0, oz1 in opens if oa - 1e-4 < c < ob + 1e-4); ta, tb = top(a + 1e-5), top(b - 1e-5); lo = z0; run = []
        for q0, q1 in cut:
            if q0 > lo + 1e-4: run.append((lo, q0, False))
            lo = max(lo, q1)
        if min(ta, tb) > lo + 1e-4 or max(ta, tb) > lo + 1e-3: run.append((lo, None, True))
        for za, zb, last in run:
            e = min(ta, tb) if last else zb; n = max(1, round((e - za) / sz)) if e > za else 1; zs = [za + (e - za) * k / n for k in range(n + 1)] if e > za else [za]
            for k in range(len(zs) - 1):
                last_ = last and k == len(zs) - 2; A.poly([w.P(a, zs[k], o), w.P(b, zs[k], o), w.P(b, tb if last_ else zs[k + 1], o), w.P(a, ta if last_ else zs[k + 1], o)], mf(c, zs[k]), w.n)
            if len(zs) == 1: A.poly([w.P(a, za, o), w.P(b, za, o)] + ([w.P(b, tb, o)] if tb > za + 1e-3 else []) + ([w.P(a, ta, o)] if ta > za + 1e-3 else []), mf(c, za), w.n)
    if dyp: 
        for a, b, q0, q1 in opens: karm(A, w, a, b, q0, q1, o, o - dyp, mk or mf(a, q0))


def karm(A, w, a, b, z0, z1, o0, o1, m):
    """the four sides of an opening, from the wall's face o0 in to o1"""
    c = w.P((a + b) / 2, (z0 + z1) / 2, 0)
    for p, q in (((a, z0), (a, z1)), ((b, z0), (b, z1)), ((a, z0), (b, z0)), ((a, z1), (b, z1))):
        k = V(w.P((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, 0)); A.poly([w.P(p[0], p[1], o0), w.P(q[0], q[1], o0), w.P(q[0], q[1], o1), w.P(p[0], p[1], o1)], m, c - k)


def tommermann(A, w, z0, top, opens, tones, rr, **kw): kledning(A, w.a, w.b, w.n, z0, top, opens, rr, tones, **kw)


def staaende(A, w, z0, top, opens, tones, rr, cc=0.27, over=0.12, cuts=(0.35, 1.3), brk=(), d=0.024, ends=0.05):
    """standing boards for a whole building: the under-boards as strips in one plane, the narrow boards over their joints standing out (kaiting.py
    kledning makes both as boards, for what is seen from a metre away)"""
    n = max(2, round(w.L / cc)); c = w.L / n; e = 1e-4
    def strip(s0, s1, o, m, lo0, sides):
        lo = lo0; cut = sorted((q0, q1) for a, b, q0, q1 in opens if a < (s0 + s1) / 2 < b)
        for q0, q1 in cut + [(None, None)]:
            ta, tb = (top(s0 + e), top(s1 - e)) if q0 is None else (q0, q0)
            if max(ta, tb) > lo + 0.02:
                zs = [lo] + [z0 + q for q in cuts if lo + 0.1 < z0 + q < min(ta, tb) - 0.1]; R = [(z, z) for z in zs] + [(max(ta, lo), max(tb, lo))]
                for (a0, b0), (a1, b1) in zip(R, R[1:]):
                    A.poly([w.P(s0, a0, o), w.P(s1, b0, o), w.P(s1, b1, o), w.P(s0, a1, o)], m, w.n)
                    if sides: A.poly([w.P(s0, a0, o), w.P(s0, a1, o), w.P(s0, a1, 0), w.P(s0, a0, 0)], m, -w.u); A.poly([w.P(s1, b0, o), w.P(s1, b1, o), w.P(s1, b1, 0), w.P(s1, b0, 0)], m, w.u)
            if q1 is not None: lo = max(lo, q1)
    xs = sorted({0.0, w.L, *brk, *[c * k for k in range(n + 1)], *[min(max(q, 0.0), w.L) for a, b, _, _ in opens for q in (a, b)]}); tone = [rr.choice(tones) for _ in range(n + 1)]
    for a, b in zip(xs, xs[1:]):
        if b - a > 0.004: strip(a, b, 0.0, tone[min(n, int((a + b) / 2 / c))], z0 - 0.0, False)
    for k in range(n + 1):
        s = k * c + rr.uniform(-0.01, 0.01); h = over / 2 * rr.uniform(0.92, 1.08); a, b = max(0.0, s - h), min(w.L, s + h)
        for x in brk:                                              # (a board under the ridge is cut in the middle)
            if a < x < b: strip(a, x, d, tone[k], z0 + rr.uniform(-ends, 0), True); a = x
        strip(a, b, d, tone[k], z0 + rr.uniform(-ends, 0), True)


def liggende(A, w, z0, top, opens, tones, rr, h=0.145, brk=()):
    """lying weatherboards: each leans out over the one below"""
    k = 0; ztop = max(top(0.01), top(w.L - 0.01), *[top(b) for b in brk]) if brk else max(top(0.01), top(w.L - 0.01)); z = z0
    while z < ztop - 0.02:
        # where the row is under the roof
        n = 40; ok = [s for s in [w.L * i / n for i in range(n + 1)] if top(min(max(s, 1e-3), w.L - 1e-3)) > z + 0.02]
        if not ok: break
        runs = [(ok[0], ok[-1])]
        for a, b, q0, q1 in opens:
            if q0 < z + h - 0.02 and q1 > z + 0.02: runs = [r for x0, x1 in runs for r in ((x0, min(a, x1)), (max(b, x0), x1)) if r[1] - r[0] > 0.02]
        for x0, x1 in runs:
            s = x0
            while s < x1 - 0.02:                                  # (boards end somewhere: each its own length and shade)
                e = min(x1, s + rr.uniform(2.4, 5.0)); m = rr.choice(tones)
                if x1 - e < 0.5: e = x1
                za, zb = min(z + h, top(max(s, 1e-3))), min(z + h, top(min(e, w.L - 1e-3)))
                A.poly([w.P(s, z, 0.028), w.P(e, z, 0.028), w.P(e, zb, 0.006), w.P(s, za, 0.006)], m, w.n + V((0, 0, 0.1))); A.poly([w.P(s, z, 0.028), w.P(e, z, 0.028), w.P(e, z, 0.0), w.P(s, z, 0.0)], m, (0, 0, -1)); s = e
        z += h; k += 1


def staal(A, w, z0, top, opens, m, cc=0.30, rib=0.05, d=0.032, brk=()):
    """steel sheets with standing ribs (cc apart, d deep)"""
    flat(A, w, z0, top, opens, m, 0.0, brk=brk); n = max(1, round(w.L / cc)); c = w.L / n
    for k in range(n):
        s = (k + 0.5) * c; a, b = s - rib, s + rib; lo = z0; t = min(top(a), top(b)); cut = sorted((q0, q1) for oa, ob, q0, q1 in opens if oa < b and ob > a)
        for q0, q1 in cut + [(t, t)]:
            if q0 > lo + 0.05:
                i, j = a + rib * 0.35, b - rib * 0.35; A.poly([w.P(i, lo, d), w.P(j, lo, d), w.P(j, q0, d), w.P(i, q0, d)], m, w.n)
                A.poly([w.P(a, lo, 0), w.P(i, lo, d), w.P(i, q0, d), w.P(a, q0, 0)], m, w.n - w.u); A.poly([w.P(j, lo, d), w.P(b, lo, 0), w.P(b, q0, 0), w.P(j, q0, d)], m, w.n + w.u)
            lo = max(lo, q1)


def element(A, w, z0, top, opens, m, mj, h=1.0, brk=(), stripe=None):
    """sandwich panels laid flat, h high, with their joints; stripe (row, material) paints one row"""
    mf = (lambda s, z: stripe[1] if int((z - z0 + 0.01) / h) == stripe[0] else m) if stripe else m
    flat(A, w, z0, top, opens, mf, 0.0, sx=1.6, sz=h, brk=brk); z = z0 + h
    while z < max(top(0.01), top(w.L - 0.01)) - 0.1:
        runs = [(0.0, w.L)]
        for a, b, q0, q1 in opens:
            if q0 < z < q1: runs = [r for x0, x1 in runs for r in ((x0, min(a, x1)), (max(b, x0), x1)) if r[1] - r[0] > 0.02]
        for a, b in runs: w.pl(A, a, b, z - 0.012, z + 0.012, 0.004, mj)
        z += h
    s = 6.0
    while s < w.L - 2.0:
        if not any(a < s < b for a, b, _, _ in opens): w.pl(A, s - 0.03, s + 0.03, z0, min(top(s - 0.03), top(s + 0.03)), 0.012, mj)
        s += 6.0


# ---------- windows and doors ----------
def vindu(A, Gl, w, s, z, b, h, mo, mr, mg, ruter=(2, 2), inn=0.05, omr=0.1, o=0.05, brett=True, sprosse=0.032, bak=None):
    """a window with its sill's middle at s, z: casing boards omr wide in mo standing o out, the frame and the bars in mr, the glass inn inside the
    wall's face; ruter panes across and up; bak: what is seen behind the glass (a blind, a lit room), else the glass alone"""
    a, c = s - b / 2, s + b / 2
    if omr:
        for x0, x1, z0, z1 in ((a - omr, a, z - 0.03, z + h + omr), (c, c + omr, z - 0.03, z + h + omr), (a, c, z + h, z + h + omr)): w.box(A, x0, x1, z0, z1, 0.0, o, mo, ('+y',))
        w.box(A, a - omr - 0.02, c + omr + 0.02, z + h + omr, z + h + omr + 0.035, 0.0, o + 0.05, mo, ('+y',))
    if brett: w.box(A, a - omr - 0.03, c + omr + 0.03, z - 0.075, z - 0.025, 0.0, o + 0.06, mo, ('+y',))
    karm(A, w, a, c, z, z + h, o * 0.5, -inn - 0.03, mr); f = 0.05
    for x0, x1, z0, z1 in ((a, a + f, z, z + h), (c - f, c, z, z + h), (a + f, c - f, z, z + f), (a + f, c - f, z + h - f, z + h)): w.pl(A, x0, x1, z0, z1, -inn + 0.02, mr)
    for i in range(1, ruter[0]): x = a + b * i / ruter[0]; w.box(A, x - sprosse / 2, x + sprosse / 2, z + f, z + h - f, -inn - 0.01, -inn + 0.022, mr, ('+y', '-z', '+z'))
    for j in range(1, ruter[1]): y = z + h * j / ruter[1]; w.box(A, a + f, c - f, y - sprosse / 2, y + sprosse / 2, -inn - 0.01, -inn + 0.02, mr, ('+y', '-x', '+x'))
    w.pl(Gl, a + f, c - f, z + f, z + h - f, -inn, mg)
    if bak: w.pl(A, a, c, z, z + h, -inn - 0.03, bak)


def dor(A, Gl, w, s, z, b, h, m, mo, mj, mg=None, plank=True, rute=None, trapp=None):
    """a door: its casing, its leaf of standing boards (or smooth), a handle and hinges in mj, a step in trapp; rute (b, h, z) a pane in it"""
    a, c = s - b / 2, s + b / 2; karm(A, w, a, c, z, z + h, 0.0, -0.09, mo)
    for x0, x1, z0, z1 in ((a - 0.1, a, z, z + h + 0.1), (c, c + 0.1, z, z + h + 0.1), (a, c, z + h, z + h + 0.1)): w.box(A, x0, x1, z0, z1, 0.0, 0.05, mo, ('+y',))
    n = max(1, round(b / 0.14)) if plank else 1
    for k in range(n): w.pl(A, a + b * k / n + (0.004 if plank else 0), a + b * (k + 1) / n - (0.004 if plank else 0), z + 0.02, z + h, -0.06 + (0.004 * (k % 2)), m)
    if plank: w.pl(A, a, c, z, z + h, -0.066, mj)
    if rute and mg: rb, rh, rz = rute; w.box(A, s - rb / 2 - 0.05, s + rb / 2 + 0.05, z + rz - 0.05, z + rz + rh + 0.05, -0.07, -0.035, mo, ('+y',)); w.pl(Gl, s - rb / 2, s + rb / 2, z + rz, z + rz + rh, -0.03, mg)
    w.box(A, c - 0.13, c - 0.09, z + 0.95, z + 1.15, -0.06, -0.03, mj); w.box(A, c - 0.22, c - 0.09, z + 1.05, z + 1.08, -0.02, 0.0, mj)
    for q in (0.3, h - 0.35): w.box(A, a, a + 0.18, z + q, z + q + 0.05, -0.056, -0.045, mj, ('+y',))
    if trapp: w.box(A, a - 0.15, c + 0.15, z - 0.18, z - 0.02, -0.1, 0.45, trapp)


def lampe(A, w, s, z, m, ml):
    """an outside light on the wall: a bulkhead lamp in its cage"""
    w.box(A, s - 0.09, s + 0.09, z - 0.13, z + 0.13, 0.0, 0.05, m); w.box(A, s - 0.065, s + 0.065, z - 0.1, z + 0.1, 0.05, 0.11, ml); w.box(A, s - 0.1, s + 0.1, z + 0.12, z + 0.15, 0.0, 0.14, m)


def rist(A, w, s, z, b, h, m, md):
    """a ventilation grille"""
    w.box(A, s - b / 2 - 0.05, s + b / 2 + 0.05, z - 0.05, z + h + 0.05, 0.0, 0.03, m, ('+y',)); w.pl(A, s - b / 2, s + b / 2, z, z + h, 0.032, md); n = max(3, round(h / 0.09))
    for k in range(n): y = z + h * (k + 0.5) / n; A.poly([w.P(s - b / 2, y - 0.03, 0.06), w.P(s + b / 2, y - 0.03, 0.06), w.P(s + b / 2, y + 0.02, 0.034), w.P(s - b / 2, y + 0.02, 0.034)], m, w.n + V((0, 0, 0.6)))


def skap(A, w, s, z, b, h, d, m, mj, rr=None):
    """a steel cupboard on the wall (the electricity, the hose) with its door's edge, a handle and the pipe down from it"""
    w.box(A, s - b / 2, s + b / 2, z, z + h, 0.0, d, m); w.box(A, s - b / 2 + 0.03, s + b / 2 - 0.03, z + 0.03, z + h - 0.03, d, d + 0.012, m, ('+y',)); w.box(A, s + b / 2 - 0.1, s + b / 2 - 0.07, z + h * 0.45, z + h * 0.6, d, d + 0.04, mj)


def ror(A, w, s, z0, z1, o, r, m, mj=None):
    """a pipe up the wall with its clips"""
    tau(A, [w.P(s, z0, o), w.P(s, z1, o)], r, m, 6); z = z0 + 0.5
    while z < z1 - 0.2: w.box(A, s - r * 1.6, s + r * 1.6, z, z + 0.03, 0.0, o + r * 1.1, mj or m, ('+y',)); z += 1.8


# ---------- roofs ----------
def takflate(A, e0, e1, r0, r1, kind, m, rr, mu=None, t=0.05, rows=None, tint=None):
    """one roof slope: its eave from e0 to e1, its ridge from r0 to r1 (the same way along). kind: 'bolge' corrugated iron (76 mm waves drawn
    double), 'eternitt' (177 mm), 'fals' folded steel (a seam every 0.5 m), 'plan' a flat skin (slate, felt: the surface makes it). m a
    material or m(t, f): t along, f up the slope, 0-1. mu the underside"""
    e0, e1, r0, r1 = V(e0), V(e1), V(r0), V(r1); n = (e1 - e0).cross(r0 - e0); n = n.normalized() * (1 if n.z > 0 else -1); mf = m if callable(m) else (lambda a, b: m)
    L = (e1 - e0).length; H = (r0 - e0).length; P = lambda a, f, o=0.0: (e0 + (e1 - e0) * a) * (1 - f) + (r0 + (r1 - r0) * a) * f + n * o
    rows = rows or max(2, round(H / 1.9))
    if kind in ('bolge', 'eternitt'):
        p, amp, sub = (0.152, 0.019, 4) if kind == 'bolge' else (0.177, 0.026, 4); N = max(4, round(L / p)); K = N * sub
        for r in range(rows):      # each row of sheets lies over the one below, and the row ends show
            f0, f1 = r / rows, min(1.0, (r + 1) / rows + 0.012); sk = rr.uniform(-0.004, 0.004); a = []; b = []; c = []
            for i in range(K + 1):
                o = amp * math.cos(2 * math.pi * i / sub) if sub > 2 else 0; x = i / K; q = 0.012 * hash1(i // (sub * 6), r, 5); a.append(A.v(P(x, f0 - (q / H if r == 0 else 0), t + o + 0.008 + sk))); b.append(A.v(P(x, f1, t + o)))
            for i in range(K): A.f([a[i], a[i + 1], b[i + 1], b[i]], mf((i + 0.5) / K, (f0 + f1) / 2), n)
    else:
        nx = max(1, round(L / 1.5))
        for i in range(nx):
            for r in range(rows): a0, a1, f0, f1 = i / nx, (i + 1) / nx, r / rows, (r + 1) / rows; A.poly([P(a0, f0, t), P(a1, f0, t), P(a1, f1, t), P(a0, f1, t)], mf((a0 + a1) / 2, (f0 + f1) / 2), n)
        if kind == 'fals':
            u = (e1 - e0).normalized(); k = 0.25
            while k < L:
                a = k / L; q0, q1 = P(a, 0, t), P(a, 1, t); obox(A, (q0 + q1) / 2 + n * 0.02, u * 0.012, (q1 - q0) / 2, n * 0.022, mf(a, 0.5), ('-z', '+z') if False else ('-z',)); k += 0.5
    if mu: A.poly([P(0, 0), P(1, 0), P(1, 1), P(0, 1)], mu, -n)
    ed = mu or mf(0.5, 0)
    for q in ((0, 0, 1, 0), (0, 0, 0, 1), (1, 0, 1, 1)): A.poly([P(q[0], q[1]), P(q[2], q[3]), P(q[2], q[3], t), P(q[0], q[1], t)], ed, (P(0.5, 0) - P(0.5, 1)) if q[1] == q[3] else (e0 - e1) * (1 if q[0] == 0 else -1))


def saltak(A, x0, x1, y0, y1, ze, rise, akse, kind, m, rr, mv, mu, oh=0.35, og=0.3, renne=None, monne=None, h=0.2, rows=None):
    """a gabled roof over x0..x1, y0..y1 (the walls), its ridge along akse ('x' or 'y'), the eaves at ze: both slopes, barge boards (mv) on
    the gables, the eave boards, a ridge cap (monne) and gutters with their pipes down (renne)"""
    if akse == 'x': W = (y1 - y0) / 2; c = (y0 + y1) / 2; T = lambda s, d, z: V((s, c + d, z)); s0, s1 = x0 - og, x1 + og
    else: W = (x1 - x0) / 2; c = (x0 + x1) / 2; T = lambda s, d, z: V((c + d, s, z)); s0, s1 = y0 - og, y1 + og
    k = rise / W; zr = ze + rise
    for sg in (-1, 1):
        takflate(A, T(s0, sg * (W + oh), ze - oh * k), T(s1, sg * (W + oh), ze - oh * k), T(s0, 0, zr), T(s1, 0, zr), kind, m, rr, mu, rows=rows)
        for s in (s0, s1):       # the barge boards, two of them, the outer one narrower
            q = 1 if s == s1 else -1; p0, p1 = T(s, sg * (W + oh + 0.02), ze - oh * k - 0.02 * k), T(s, 0, zr)
            for w_, o in ((h, 0.02), (h * 0.55, 0.045)): d = T(s + q * o, 0, 0) - T(s, 0, 0); z_ = 0.06 - w_ / 2 + (0.0 if o < 0.03 else 0.02); beam(A, p0 + d + V((0, 0, z_)), p1 + d + V((0, 0, z_)), 0.024, w_, mv)
        p0, p1 = T(s0 + 0.05, sg * (W + oh - 0.01), ze - oh * k - 0.05), T(s1 - 0.05, sg * (W + oh - 0.01), ze - oh * k - 0.05); beam(A, p0, p1, 0.024, 0.15, mv)
        if renne:
            g0, g1 = T(s0 + 0.1, sg * (W + oh + 0.075), ze - oh * k - 0.03), T(s1 - 0.1, sg * (W + oh + 0.075), ze - oh * k - 0.06); renna(A, g0, g1, renne)
    if monne:
        a, b = T(s0, 0, zr + 0.055), T(s1, 0, zr + 0.055)
        for sg in (-1, 1): d = T(0, sg * 0.22, -0.22 * k) - T(0, 0, 0); A.poly([a + V((0, 0, 0.03)), b + V((0, 0, 0.03)), b + d + V((0, 0, 0.03)), a + d + V((0, 0, 0.03))], monne, T(0, sg, 1) - T(0, 0, 0))
    return zr


def renna(A, p0, p1, m, r=0.065):
    """a half-round gutter from p0 to p1"""
    p0, p1 = V(p0), V(p1); d = (p1 - p0).normalized(); s = V((0, 0, 1)).cross(d).normalized(); n = 6
    for q, sg in ((1.0, 1), (0.86, -1)):
        R = [[p + s * (math.cos(a) * r * q) - V((0, 0, math.sin(a) * r * q)) for a in [math.pi * k / n for k in range(n + 1)]] for p in (p0, p1)]
        for k in range(n): c = (R[0][k] + R[0][k + 1]) / 2 - p0; A.poly([R[0][k], R[0][k + 1], R[1][k + 1], R[1][k]], m, c * sg)


def nedlop(A, w, s, zt, zb, m, o=0.09, ut=0.42):
    """a downpipe from the gutter over the wall: the bend in under the eave, down, the shoe at the foot"""
    tau(A, [w.P(s, zt, ut), w.P(s, zt - 0.12, ut), w.P(s, zt - 0.12 - ut * 0.6, o), w.P(s, zb + 0.25, o), w.P(s, zb + 0.1, o + 0.16)], 0.04, m, 7); z = zb + 0.8
    while z < zt - 0.8: w.box(A, s - 0.055, s + 0.055, z, z + 0.03, 0.0, o + 0.045, m, ('+y',)); z += 1.9


def pipe(A, x, y, z0, z1, b, m, mt, mb=None):
    """a brick chimney with its crown, the sheet at its foot (mb)"""
    abox(A, x - b / 2, x + b / 2, y - b / 2, y + b / 2, z0, z1, m, ('-z',)); abox(A, x - b / 2 - 0.05, x + b / 2 + 0.05, y - b / 2 - 0.05, y + b / 2 + 0.05, z1 - 0.18, z1, m, ()); abox(A, x - b / 2 + 0.02, x + b / 2 - 0.02, y - b / 2 + 0.02, y + b / 2 - 0.02, z1, z1 + 0.07, mt)


# ---------- the quay's front ----------
def dekklett(A, c, m, R=0.33, r=0.12, seg=14):
    """a fender tyre hung on a quay's face (its axis along y), few faces for the many there are"""
    c = V(c); prof = ((0.52, 0.55), (0.62, 1.0), (0.9, 1.0), (1.0, 0.6), (1.0, -0.6), (0.9, -1.0)); A_ = [2 * math.pi * k / seg for k in range(seg)]
    from kaiting import rings
    rings(A, [[c + V((math.cos(a) * R * q, -h * r, math.sin(a) * R * q)) for a in A_] for q, h in prof], lambda i, k: m, False, False)


def front_pel(A, x0, x1, zt, zb, mp, md, ms, mt, mr, rr, dekk=(), skip=(), mu=None):
    """a timber pile quay seen from the sea: piles every 2 m with two walings and crossed braces, the dark behind them with the stone fill
    showing, tyres on chains (dekk: their x). Everything stands within 0.3 m of the face y = 0, where the fenders of a concrete quay are.
    mp(z) a pile's material at a height (the tide), md the dark, ms the stones in the tide and mu over it, mt the timber, mr rubber and iron (tyre, chain)"""
    n = max(2, round((x1 - x0) / 2.0)); X = [x0 + (x1 - x0) * k / n for k in range(n + 1)]
    for k, x in enumerate(X):
        if k in (0, n) or not any(abs(x - q) < 0.5 for q in skip): acyl(A, (x + rr.uniform(-0.06, 0.06), -0.02, zb), (x, -0.02, zt - 0.05), 0.17, mp, 9, cuts=(-1.7, -0.6, 0.3, 0.9))
    for z, h in ((zt - 0.75, 0.24), (0.55, 0.22)): beam(A, (x0 - 0.1, -0.2, z), (x1 + 0.1, -0.2, z), 0.12, h, mt)
    for k in range(0, n - 1, 3): a, b = X[k], X[k + 1]; beam(A, (a, -0.17, -1.2), (b, -0.17, 1.3), 0.08, 0.2, mt); beam(A, (b, -0.15, -1.2), (a, -0.15, 1.3), 0.08, 0.2, mt)
    # behind the piles the fill of blasted stone slopes in under the deck, and the crossheads carry the planks over it (one flat black
    # surface before 29.12.2026: the tyres hung before a hole)
    D = 1.5; top = zt - 0.42; f = lambda z: 0.04 + (D - 0.04) * max(0.0, min(1.0, (z + 1.4) / (top + 1.4))); mo = mu or ms; nn = max(2, round((x1 - x0) / 1.1)); Z = (zb, -1.4, -0.4, 0.5, 1.2, top)
    G = [[V((x0 + (x1 - x0) * i / nn, f(z) + (rr.uniform(-0.08, 0.10) if 0 < i < nn and 0 < j < 5 else 0), z + (rr.uniform(-0.10, 0.10) if 0 < i < nn and 1 < j < 5 else 0))) for i in range(nn + 1)] for j, z in enumerate(Z)]
    for j in range(5):
        for i in range(nn): A.poly([G[j][i], G[j][i + 1], G[j + 1][i + 1], G[j + 1][i]], ms if Z[j + 1] < 0.8 else mo, (0, -1, 0.4))
    for i in range(nn):
        for z in (0.25, 0.85, 1.4):
            if z > top - 0.1 or rr.random() < 0.2: continue
            r = rr.uniform(0.20, 0.42); a = rr.uniform(0, 3.1); b = rr.uniform(-0.5, 0.5); q = V((x0 + (x1 - x0) * (i + rr.random()) / nn, f(z) - 0.02, z)); q.x = min(max(q.x, x0 + 0.3), x1 - 0.3)
            obox(A, q, V((math.cos(a), math.sin(a) * 0.5, b)) * r, V((-math.sin(a) * 0.6, math.cos(a) * 0.7, 0.2)) * r * 0.8, V((-b * 0.6, 0.1, 0.8)) * r * 0.75, mo if z > 0.6 else ms, ())
    A.poly([V((x0, 0.0, zt - 0.02)), V((x1, 0.0, zt - 0.02)), V((x1, D, zt - 0.02)), V((x0, D, zt - 0.02))], md, (0, 0, -1)); A.poly([V((x0, D, top)), V((x1, D, top)), V((x1, D, zt)), V((x0, D, zt))], md, (0, -1, 0))
    for k, x in enumerate(X): beam(A, (x, -0.1, zt - 0.2), (x, D, zt - 0.2), 0.22, 0.3, mt)
    for x in dekk: dekklett(A, (x, -0.2, zt - 1.05), mr, 0.42, 0.11); tau(A, [(x - 0.08, -0.14, zt - 0.72), (x, -0.1, zt + 0.1)], 0.018, mr, 4); tau(A, [(x + 0.08, -0.14, zt - 0.72), (x, -0.1, zt + 0.1)], 0.018, mr, 4)


def front_spunt(A, x0, x1, zt, zb, mf, y=0.0, d=0.2, b=0.6):
    """sheet piling: the folded steel wall of a newer quay, mf(z) its colour at a height (rust over the tide line, weed under it)"""
    n = max(2, round((x1 - x0) / (2 * b))); p = (x1 - x0) / n; zs = [zb, -1.7, -0.7, 0.2, 0.9, zt]; prof = []
    for k in range(n): a = x0 + k * p; prof += [(a, y), (a + p * 0.26, y), (a + p * 0.38, y + d), (a + p * 0.76, y + d), (a + p * 0.88, y)]
    prof.append((x1, y)); w = lambda z, i: z if z in (zb, zt) else z + 0.08 * math.sin(i * 0.43 + z) + 0.08 * math.sin(i * 0.17 + 2.0 * z) + 0.03 * math.sin(i * 2.9)   # (the weed and the rust end where they end, not along a ruler)
    for za, zc in zip(zs, zs[1:]):
        for i, ((xa, ya), (xb, yb)) in enumerate(zip(prof, prof[1:])): A.poly([V((xa, ya, w(za, i))), V((xb, yb, w(za, i + 1))), V((xb, yb, w(zc, i + 1))), V((xa, ya, w(zc, i)))], mf((za + zc) / 2), (ya - yb if abs(ya - yb) > 1e-6 else 0, -1, 0))


def stige(A, x, zt, zb, m, y=-0.12):
    """a quay ladder with the handles over the edge"""
    for s in (-0.22, 0.22): tau(A, [(x + s, y, zb), (x + s, y, zt + 0.95), (x + s, y + 0.18, zt + 1.08), (x + s, y + 0.42, zt + 1.0), (x + s, y + 0.55, zt + 0.1)], 0.022, m, 6)
    z = zb + 0.2
    while z < zt + 0.1: tau(A, [(x - 0.22, y, z), (x + 0.22, y, z)], 0.016, m, 4); z += 0.3


def planker(A, x0, x1, y0, y1, z, tones, rr, b=0.2, gap=0.014, along='y', t=0.05, md=None):
    """deck planks across the quay (along y) or along it, each its own shade and height; md the dark in the gaps between them"""
    if md:
        n = max(1, round((x1 - x0) / b)); c = (x1 - x0) / n; A.poly([V((x0, y0, z - 0.03)), V((x1, y0, z - 0.03)), V((x1, y1, z - 0.03)), V((x0, y1, z - 0.03))], md, (0, 0, 1))
        for k in range(n):
            a = x0 + k * c + gap / 2; e = a + c - gap; q = z + rr.uniform(-0.006, 0.006); m = rr.choice(tones); g = y0 + rr.uniform(-0.03, 0.0); h = y0 + (y1 - y0) * rr.uniform(0.35, 0.65)
            A.poly([V((a, g, q)), V((e, g, q)), V((e, h, q)), V((a, h, q))], m, (0, 0, 1)); A.poly([V((a, h, q)), V((e, h, q)), V((e, y1, q)), V((a, y1, q))], m, (0, 0, 1)); A.poly([V((a, g, q)), V((e, g, q)), V((e, g, q - t)), V((a, g, q - t))], m, (0, -1, 0))
        return
    if along == 'y':
        n = max(1, round((x1 - x0) / b)); c = (x1 - x0) / n
        for k in range(n): a = x0 + k * c; dz = rr.uniform(-0.006, 0.006); abox(A, a + gap / 2, a + c - gap / 2, y0, y1, z - t, z + dz, rr.choice(tones), ('-z', '+y'))
    else:
        n = max(1, round((y1 - y0) / b)); c = (y1 - y0) / n
        for k in range(n):
            a = y0 + k * c; s = x0
            while s < x1 - 0.05: e = min(x1, s + rr.uniform(3.5, 5.5)); abox(A, s + 0.004, e - 0.004, a + gap / 2, a + c - gap / 2, z - t, z + rr.uniform(-0.005, 0.005), rr.choice(tones), ('-z',)); s = e
