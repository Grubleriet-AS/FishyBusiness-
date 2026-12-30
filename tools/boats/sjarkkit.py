"""What the sjarks' scripts share (28.12.2026, steg 302 on; plast31.py is the first): the lines of a round-sterned displacement hull read from
its tables, with the skin's points and normals all the way round the stern; and the parts of a small wheelhouse and its deck that every one of
them has: framed panes, gauges, a spoked wheel, tube rails, plates that follow the skin, the lettering's strips.

The hull itself is each boat's own (the tables, the section's bands, the decks): two boats of one class must not look alike
(sulebas-bygging.md kap. 18). hullkit.py has the pieces under these (Mesh, Sheet, windows, sweep, lathe)."""
import math
from bpyutil import *
import fittings as F
from hullkit import Mesh, Sheet, Wall, ss, lerp, circle, rr, bend, sweep, lathe, obb, rbox, foot, tube


def catmull(P, n=10):
    out = [P[0]]; R = [P[0]] + P + [P[-1]]
    for i in range(1, len(R) - 2):
        p0, p1, p2, p3 = R[i - 1], R[i], R[i + 1], R[i + 2]
        for k in range(1, n + 1):
            t = k / n; t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * (2 * p1[c] + (-p0[c] + p2[c]) * t + (2 * p0[c] - 5 * p1[c] + 4 * p2[c] - p3[c]) * t2 + (-p0[c] + 3 * p1[c] - 3 * p2[c] + p3[c]) * t3) for c in (0, 1)))
    return out
def bez(q, t): a, b, c = q; return a * (1 - t) ** 2 + b * (2 * t * (1 - t)) + c * t * t
def hsh(k): return math.modf(abs(math.sin(k * 12.9898 + 4.1) * 43758.5453))[0]
def smin(a, b, k):
    h = max(k - abs(a - b), 0.0) / k; return min(a, b) - h * h * k / 4


class Lines:
    """the hull's lines from its tables (metres; x forward from the stern's top, z up from the keel's underside): sheer, bs and bw the
    half-breadths at the sheer and at the waterline wl, keel the profile's underside from the keel's after edge to the stem's top, root
    where the garboard meets the keel, siding the keel's half thickness; xr, ps the round stern in plan (a superellipse from full breadth
    at xr to the centre line at x = 0), rake how far its foot stands forward of its top, gb the garboard and the bilge. off(x, z): how far
    the moulded outside stands out of these lines (a knuckle, a bead), set by the script; flare: from where to where the topsides grow hollow
    forward, and how much (0.28: the middle 7 % of the breadth in from the straight line)"""
    def __init__(s, sheer, bs, bw, keel, root, siding, wl, xr, ps, rake, gb, fillet=0.14, flare=(0.0, 1.0, 0.0)):
        s.T = (sheer, bs, bw, keel, root, siding); s.wl, s.xr, s.ps, s.rake, s.gb, s.fil = wl, xr, ps, rake, gb, fillet; s.fl = flare
        s.xa, s.xf, s.xk = sheer[0][0], sheer[-1][0], keel[0][0]; s.xm = (s.xa + s.xf) / 2; s.off = lambda x, z: 0.0; s.cv, s.nr, s.sx = {}, {}, {}
    def zs(s, x): return interp(s.T[0], x)
    def round_(s, x): return 1.0 if x >= s.xr else max(0.0, 1 - ((s.xr - max(0.0, x)) / s.xr) ** s.ps) ** (1 / s.ps)
    def hbs(s, x): return max(0.0, interp(s.T[1], x) * s.round_(x))
    def hbw(s, x): return max(0.0, interp(s.T[2], x) * s.round_(x))
    def kb(s, x): return interp(s.T[3], x) if x >= s.xk - 1e-9 else None
    def wk(s, x): return interp(s.T[5], x) if x >= s.xk - 1e-9 else 0.0
    def zr(s, x):
        """the canoe body's centreline height: the root table aft and amidships, joining the profile forward with a soft fillet"""
        r = interp(s.T[4], x); return r if x < s.xk else -smin(-r, -(s.kb(x) + 0.02), s.fil)
    def x_of(s, x, z):
        """a station's point at height z, with the stern's rake carried into the stations aft of xr"""
        z0, z1 = s.zr(s.xa), s.zs(s.xa); t = max(0.0, min(1.0, (z - z0) / (z1 - z0))); return x + s.rake * (1 - t) * max(0.0, 1 - x / s.xr)
    def stem_x(s, z):
        """where the stem's fore edge is at height z"""
        k = round(z, 3)
        if k not in s.sx:
            lo, hi = s.xf * 0.6, s.xf
            if s.kb(hi) > z:
                for _ in range(40):
                    m = (lo + hi) / 2
                    if s.kb(m) < z: lo = m
                    else: hi = m
            s.sx[k] = hi
        return s.sx[k]
    def body(s, x):
        """the half-section at x from the keel's root to the sheer as a polyline (y, z) rising in z: a hollow garboard out of the keel, a soft
        round bilge to the waterline, the topsides flaring out to the sheer; forward of the stem's waterline a fine V"""
        k = round(x, 5)
        if k in s.cv: return s.cv[k]
        z0, sh, Bs, Bw = s.zr(x), s.zs(x), s.hbs(x), s.hbw(x); g = 1.9 - 0.85 * ss(s.xf - 2.6, s.xf - 1.0, x)            # the keel tapers to its root; the stem hardly
        w0 = s.wk(x) * (g if x >= s.xk + 0.16 else 1 + (g - 1) * max(0.0, x - s.xk) / 0.16)
        fl = s.fl[2] * ss(s.fl[0], s.fl[1], x); side = lambda y0, z_, m: [(y0 + (Bs - y0) * (t - fl * t * (1 - t)), z_ + (sh - z_) * t) for t in [j / m for j in range(m + 1)]]
        Bw = max(Bw, w0 + 0.001)                                                                                  # (the tables must bring the waterline to the stem's siding where the stem passes it)
        if z0 >= s.wl - 0.002: c = side(w0, z0, 28)
        else:
            D = s.wl - z0; b = Bw - w0; u = ((Bs - Bw) * (1 - fl), sh - s.wl); n = math.hypot(*u); u = (u[0] / n, u[1] / n); h = s.gb[1] * D / max(u[1], 0.3)
            R = [(w0, z0), (w0 + b * s.gb[0], z0 + D * s.gb[2]), (Bw - u[0] * h, s.wl - u[1] * h), (Bw, s.wl)]
            c = [tuple((1 - t) ** 3 * R[0][i] + 3 * (1 - t) ** 2 * t * R[1][i] + 3 * (1 - t) * t * t * R[2][i] + t ** 3 * R[3][i] for i in (0, 1)) for t in [j / 28 for j in range(29)]]
            c += side(Bw, s.wl, 16)[1:]
        mono = [c[0]]
        for p in c[1:]:
            if p[1] > mono[-1][1] + 1e-5: mono.append((max(w0, p[0]), p[1]))
        s.cv[k] = mono; return mono
    def y_at(s, x, z):
        """the outside's half-breadth at x and height z (the lines, without off)"""
        c = s.body(x)
        if z <= c[0][1]: return c[0][0] if x >= s.xk else 0.0
        for a, b in zip(c, c[1:]):
            if a[1] <= z <= b[1]: t = (z - a[1]) / max(1e-9, b[1] - a[1]); return a[0] + (b[0] - a[0]) * t
        return c[-1][0]
    def nrm(s, x, z):
        """the way out of the port side in plan at (x, z): right aft at the stern's middle, right forward at the stem"""
        if x <= 1e-4: return (-1.0, 0.0)
        if x >= s.xf - 1e-4: return (1.0, 0.0)
        k = (round(x, 4), round(z, 3))
        if k not in s.nr:
            h = min(0.01, x / 2, (s.xf - x) / 2); a, b = max(x - h, 0.0), min(x + h, s.xf); dx = s.x_of(b, z) - s.x_of(a, z); dy = s.y_at(b, z) - s.y_at(a, z); l = math.hypot(dx, dy); s.nr[k] = (-dy / l, dx / l)
        return s.nr[k]
    def skin(s, x, z, sg=1, o=0.0):
        """the point on the outside at station x and height z on the side sg, o out from it, and the way out"""
        x = min(max(x, 0.0), s.xf); n = s.nrm(x, z); d = s.off(x, z) + o; e = 0.03; dz = (s.y_at(x, z + e) - s.y_at(x, z - e)) / (2 * e)
        return V((s.x_of(x, z) + n[0] * d, sg * (s.y_at(x, z) + n[1] * d), z)), V((n[0], sg * n[1], -dz)).normalized()
    def arc_pts(s, x, z1, n):
        """n + 1 points along the body from its root up to height z1, evenly by length"""
        c = s.body(x); pts = [c[0]]
        for p in c[1:]:
            if p[1] >= z1:
                a = pts[-1]; t = (z1 - a[1]) / max(1e-9, p[1] - a[1]); pts.append((a[0] + (p[0] - a[0]) * t, z1)); break
            pts.append(p)
        if len(pts) == 1: return [pts[0]] * (n + 1)
        L = [0.0]
        for a, b in zip(pts, pts[1:]): L.append(L[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
        out = []
        for k in range(n + 1):
            q = L[-1] * k / n
            for i in range(1, len(L)):
                if L[i] >= q - 1e-12: t = (q - L[i - 1]) / max(1e-12, L[i] - L[i - 1]); a, b = pts[i - 1], pts[i]; out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)); break
        return out
    def pt_in(s, x, d, z=None):
        """the point d metres in from the sheer's outside at station x (along the way out in plan), at height z (the sheer's), port side"""
        h = s.zs(x); n = s.nrm(x, h); return V((s.x_of(x, h) - n[0] * d, max(0.0, s.y_at(x, h) - n[1] * d), h if z is None else z))
    def in_at(s, x, z, d):
        """the point d in from the outside at (x, z), port side"""
        n = s.nrm(x, z); return V((s.x_of(x, z) - n[0] * d, max(0.0, s.y_at(x, z) - n[1] * d), z))
    def stern_x(s, y, z):
        """the station of the round stern's outside at the half-breadth y and height z"""
        y = abs(y); lo, hi = 0.0, s.xr
        for _ in range(40):
            m = (lo + hi) / 2
            if s.y_at(m, z) < y: lo = m
            else: hi = m
        return hi
    def round_stations(s, n):
        """n + 1 stations round the stern, evenly along the sheer"""
        P = [(s.xr * (k / 240) ** 3, 0) for k in range(241)]; P = [(x, s.hbs(x)) for x, _ in P]; d = [0.0]; X = []
        for a, b in zip(P, P[1:]): d.append(d[-1] + math.dist(a, b))
        for k in range(n + 1): t = d[-1] * k / n; i = next(j for j in range(1, len(d)) if d[j] >= t - 1e-9); f = (t - d[i - 1]) / max(1e-9, d[i] - d[i - 1]); X.append(P[i - 1][0] + (P[i][0] - P[i - 1][0]) * f)
        return X
    def sheer_line(s, zu, off, step):
        """points evenly round the whole boat: from the stem's port side aft round the stern and forward to starboard, zu under the sheer, off out"""
        lo, hi = s.xf * 0.7, s.xf                                                          # where the line meets the stem's fore edge
        for _ in range(40):
            m = (lo + hi) / 2
            if s.kb(m) < s.zs(m) - zu: lo = m
            else: hi = m
        x0 = hi; X = sorted(set([0.0] + [s.xr * (k / 30) ** 2.6 for k in range(1, 31)] + [s.xr + (s.xf - 0.02 - s.xr) * k / 90 for k in range(1, 91)] + [x0 - d for d in (0.0005, 0.002, 0.005, 0.010, 0.018, 0.028, 0.040, 0.055, 0.075, 0.10)])); half = []
        for x in X: z = s.zs(x) - zu; n = s.nrm(x, z); half.append(V((s.x_of(x, z) + n[0] * off, s.y_at(x, z) + n[1] * off, z)))
        half = [p for p, x in zip(half, X) if x < x0 - 0.0003]; tip = V((x0 + off, 0, s.zs(x0) - zu)); line = [tip] + list(reversed(half)) + [V((p.x, -p.y, p.z)) for p in half[1:]] + [tip]; d = [0.0]
        for a, b in zip(line, line[1:]): d.append(d[-1] + (b - a).length)
        n = int(round(d[-1] / step)); n += n % 2; out = []; i = 1
        for k in range(n):
            t = d[-1] * k / n
            while d[i] < t and i < len(d) - 1: i += 1
            out.append(line[i - 1].lerp(line[i], (t - d[i - 1]) / max(1e-9, d[i] - d[i - 1])))
        return out


def thin_loop(P, tol):
    """a closed line with only the points it needs to keep within tol of itself (Douglas and Peucker's way): few along a straight side, many
    round the stern and the stem"""
    def keep(a, b):
        if b - a < 2: return []
        p, q = P[a], P[b % len(P)]; d = q - p; l = max(1e-9, d.length); d = d / l; e = [((P[k] - p) - d * (P[k] - p).dot(d)).length for k in range(a + 1, b)]; m = max(range(len(e)), key=lambda k: e[k])
        if e[m] <= tol and l < 1.2: return []
        k = a + 1 + (m if e[m] > tol else (b - a) // 2 - 1); return keep(a, k) + [k] + keep(k, b)
    n = len(P); h = n // 2; return [P[k] for k in [0] + keep(0, h) + [h] + keep(h, n)]


def letters(G, H, R, o=0.006, n=12):
    """where something is written on her two sides, between the stations R[0] and R[1], from R[2] to R[3] under the sheer, o off the skin: [[bottom
    row, top row] starboard (from aft forward), the same to port (from the bow aft)], each a row of n + 1 points left to right as it is
    read (on a plate off the hull's own paint: 48, and o the plate's face plus the 12 mm vessel3d.js stripProud reckons the letters float)"""
    out = []
    for sg in (-1, 1):
        X = [R[0] + (R[1] - R[0]) * k / n for k in range(n + 1)]; X = X if sg < 0 else X[::-1]; far = lambda x, u: H.skin(x, H.zs(x) - u, sg, o)[0]
        out.append([[G(*far(x, R[3])) for x in X], [G(*far(x, R[2])) for x in X]])
    return out

def skin_plate(A, H, R, m, sg, t=0.005, n=10, screws=None):
    """a thin plate screwed to the skin on the side sg, over the strip R (as letters()), its edge broken: the black plate behind a white mark"""
    X = [lerp(R[0], R[1], k / n) for k in range(n + 1)]; row = lambda u, o, e=0.0: [A.v(H.skin(min(max(x, R[0] + e), R[1] - e), H.zs(x) - u, sg, o)[0]) for x in X]
    um = (R[2] + R[3]) / 2; rows = [row(R[3], -0.002), row(R[3], t * 0.5), row(R[3] - 0.004, t, 0.004), row(um, t, 0.004), row(R[2] + 0.004, t, 0.004), row(R[2], t * 0.5), row(R[2], -0.002)]
    for i in range(6):
        for k in range(n):
            q = H.skin((X[k] + X[k + 1]) / 2, H.zs(X[k]) - um, sg)[1]; A.f([rows[i][k], rows[i][k + 1], rows[i + 1][k + 1], rows[i + 1][k]], m, q + V((0, 0, (-1.2, -0.5, 0, 0, 0.5, 1.2)[i])))
    for k, d in ((0, -1), (n, 1)): p, q = H.skin(X[k], H.zs(X[k]) - um, sg); a = V((-q.y, q.x, 0)); a = a if a.x * d > 0 else -a; A.f([r[k] for r in rows], m, a)
    if screws:
        for x in (R[0] + 0.025, R[1] - 0.025):
            for u in (R[2] + 0.022, R[3] - 0.022): p, q = H.skin(x, H.zs(x) - u, sg, t - 0.0005); lathe(A, p, q, [(0, 0.006), (0.0008, 0.0045)], screws, 8)


# ---------- rails ----------
def stretch(P, a, b):
    """the stretch of a polyline between the lengths a and b along it, at(l) the point there, and the whole length"""
    L = [0.0]
    for p, q in zip(P, P[1:]): L.append(L[-1] + (q - p).length)
    def at(s):
        for i in range(1, len(P)):
            if L[i] >= s - 1e-9: return P[i - 1].lerp(P[i], (s - L[i - 1]) / max(1e-9, L[i] - L[i - 1]))
        return P[-1].copy()
    return [at(a)] + [p.copy() for p, l in zip(P, L) if a + 0.02 < l < b - 0.02] + [at(b)], at, L[-1]
def tube_rail(A, P, h, posts, at, m, Q, r=0.0125, mids=(), br=0.09, flange=0.030, down=(True, True)):
    """a rail of bent steel tube over the line P, h high: its ends bent down to the deck (down), posts at the lengths posts, thinner ones at
    the heights mids between"""
    up = V((0, 0, h)); hi = Q == 2; T = [p + up for p in P]; pts = ([P[0]] if down[0] else []) + T + ([P[-1]] if down[1] else [])
    sweep(A, bend(pts, br, 5) if hi else pts, r, m, 10 if hi else 4)
    if Q:
        for z in mids: sweep(A, [p + V((0, 0, z)) for p in P], r * 0.8, m, 6 if hi else 3)
        for l in posts: p = at(l); sweep(A, [p, p + up], r * 0.92, m, 8 if hi else 3)
    if hi:
        for p in ([P[0]] if down[0] else []) + ([P[-1]] if down[1] else []) + [at(l) for l in posts]: foot(A, p, flange, m)


# ---------- panes, gauges, wheels ----------
def framed(A, G, q, m, m_glass, m_rub, Q, w=0.030, t=0.030, rub=0.009):
    """a pane between four corners (foot left, foot right, head right, head left, seen from outside): the mitred metal frame round it, the
    rubber inside that, the glass"""
    q = [V(p) for p in q]; n = (q[1] - q[0]).cross(q[3] - q[0]).normalized(); k = 4
    def ins(d):
        out = []
        for i in range(k): a, b, c = q[i - 1], q[i], q[(i + 1) % k]; u, v = (a - b).normalized(), (c - b).normalized(); s = max(0.3, (1 - u.dot(v) ** 2) ** 0.5); out.append(b + (u + v) * (d / s))
        return out
    g = ins(w + rub); G.poly(g, m_glass, n); a, b = ins(0.0), ins(w); f = n * (t / 2 if Q == 2 else 0.0); c = (q[0] + q[2]) / 2
    for i in range(k):
        j = (i + 1) % k; mid = (b[i] + b[j]) / 2
        for s in (1, -1):
            A.poly([a[i] + f * s, a[j] + f * s, b[j] + f * s, b[i] + f * s], m, n * s)
            if Q == 2: A.poly([b[i] + f * (0.55 * s), b[j] + f * (0.55 * s), g[j] + f * (0.12 * s), g[i] + f * (0.12 * s)], m_rub, n * s); A.poly([b[i] + f * s, b[j] + f * s, b[j] + f * (0.5 * s), b[i] + f * (0.5 * s)], m, c - mid)
        if Q == 2: A.poly([a[i] + f, a[j] + f, a[j] - f, a[i] - f], m, (a[i] + a[j]) / 2 - c)

def gauge(A, g, n, up, R, C, needle=100, ticks=7):
    """an instrument with its chrome ring, dial, ticks and needle; n the way it faces, up its twelve o'clock"""
    g, n, up = V(g), V(n).normalized(), V(up).normalized(); side = up.cross(n)
    lathe(A, g, n, [(0, R + 0.006), (0.006, R + 0.006), (0.009, R), (0.0078, R - 0.002)], C['chrome'], 18, caps=False); lathe(A, g, n, [(0.0084, R), (0.0084, R * 0.80), (0.0084, R * 0.03)], C['dial'], 16, caps=False)
    for k in range(ticks): e = math.radians(215 - 250 * k / (ticks - 1)); d = side * math.cos(e) + up * math.sin(e); w = n.cross(d) * (R * 0.035); p = g + n * 0.0091; A.poly([p + d * (R * 0.92) + w, p + d * (R * 0.92) - w, p + d * (R * 0.70)], C['mark'], n)
    e = math.radians(needle); d = side * math.cos(e) + up * math.sin(e); p = g + n * 0.0098; A.poly([p + d * (R * 0.80), p + n.cross(d) * (R * 0.06) - d * R * 0.12, p - n.cross(d) * (R * 0.06) - d * R * 0.12], C['needle'], n)

def switches(A, at, n, up, us, C, on=lambda k: k % 3 != 1):
    """a row of breakers in a panel: at(u) each one's place; the rocker, its light"""
    n, up = V(n).normalized(), V(up).normalized(); sd = up.cross(n)
    for k, u in enumerate(us):
        g = V(at(u)); obb(A, g + n * 0.003, sd * 0.011, up * 0.018, n * 0.003, C['switch'], 0.002); obb(A, g + n * 0.007, sd * 0.0065, up * 0.011 + n * (0.003 if on(k) else -0.003), n * 0.003, C['black'], 0.0015)
        A.poly([g + n * 0.0066 + up * (0.026 + b) + sd * a for a, b in ((-0.003, -0.003), (0.003, -0.003), (0.003, 0.003), (-0.003, 0.003))], C['lampG'] if on(k) else C['lampR'], n)

def spoke_wheel(A, c, ax, R, C, n=6, turn=0.2):
    """a wooden ship's wheel: the turned rim with its brass ring, n spokes out through it to their handles, the brass hub"""
    c, ax = V(c), V(ax).normalized(); s, u, d = frame_of(ax); w, b = C['wheel'], C['brass']; ring = lambda r, o, k=40: [c + d * o + (s * math.cos(2 * math.pi * i / k) + u * math.sin(2 * math.pi * i / k)) * r for i in range(k)]
    sweep(A, ring(R, 0), 0.014, w, closed=True, prof=[(-0.017, -0.010), (-0.013, 0.012), (0.013, 0.012), (0.017, -0.010), (0.010, -0.014), (-0.010, -0.014)], up=d); sweep(A, ring(R, 0.0125), 0.003, b, 5, closed=True)
    for k in range(n):
        a = turn + 2 * math.pi * k / n; e = s * math.cos(a) + u * math.sin(a)
        lathe(A, c, e, [(0.030, 0.010), (0.05, 0.010), (R * 0.40, 0.014), (R * 0.52, 0.009), (R * 0.62, 0.015), (R * 0.80, 0.010), (R - 0.012, 0.011), (R + 0.018, 0.009), (R + 0.032, 0.013), (R + 0.070, 0.0155), (R + 0.100, 0.012), (R + 0.108, 0.006)], w, 9)
    lathe(A, c, d, [(-0.030, 0.030), (-0.022, 0.040), (0.018, 0.040), (0.024, 0.034), (0.026, 0.018), (0.038, 0.015), (0.044, 0.008)], [w, w, b, b, b, b], 18)

def vhf_set(A, vc, f, u, C, w=0.088, h=0.032, dep=0.075, hang=None, mic=1):
    """a VHF radio at vc facing f, u its up: the case, the knobs, the bracket up to the height hang, the handset with its curly cord on the
    side mic. The screen is the script's (face())"""
    vc, f, u = V(vc), V(f).normalized(), V(u).normalized(); sd = u.cross(f); obb(A, vc, f * dep, sd * w, u * h, C['dark'], 0.006)
    for a in (-0.75, 0.73): lathe(A, vc + f * (dep - 0.001) + sd * (a * w) + u * 0.004, f, [(0, 0.012), (0.012, 0.011)], C['black'], 10)
    if hang is not None:
        for a in (-1, 1): p = vc + sd * (a * (w + 0.008)); obb(A, V((p.x, p.y, (p.z + hang) / 2)), (0.012, 0, 0), (0, 0.004, 0), (0, 0, (hang - p.z) / 2 + 0.006), C['steel'], 0.001)
    q = vc + sd * (mic * (w + 0.062)) + f * 0.02; obb(A, q, f * 0.018, sd * 0.030, u * 0.042, C['black'], 0.008); P = []
    for k in range(40): t = k / 39; b = bez((q - u * 0.045, q - u * 0.16 - sd * (mic * 0.04), vc + f * 0.03 - u * h + sd * (mic * w * 0.5)), t); a = t * 2 * math.pi * 9; P.append(b + (sd * math.cos(a) + f * math.sin(a)) * 0.010)
    sweep(A, P, 0.0028, C['black'], 4)
def face(c, f, u, w, h, o):
    """a screen's corners as the skipper reads them, bottom left first, then round; o off the face"""
    c, f, u = V(c), V(f).normalized(), V(u).normalized(); r = u.cross(f); return [c + f * o + r * a + u * b for a, b in ((-w, -h), (w, -h), (w, h), (-w, h))]
