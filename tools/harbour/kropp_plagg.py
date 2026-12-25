"""The garments on the new body (FB5, steg 122): the jackets with their trouser tops, the sleeves and the trouser legs, the boots
and shoes and the life vests, built as structured meshes round the body of kropp.py. Nothing is taken from arbeider.py, garderobe.py
or hender.py (Jonas 13.11.2026). The hair, the beards and the hats are kropp_hode.py's; the gloves are made of the body's own hands
in kropp_bygg.py. Used by kropp_bygg.py.

Every builder takes a Ctx (a body) and returns a Mesh."""
import math
import numpy as np
from mathutils import Vector
import kropp as K

NC = 20                      # columns round the torso (0 at the right side, 5 the front, 10 the left side, 15 the back)
NS = 12                      # round a sleeve and a trouser leg
PHI = [0, 10, 20, 30, 40, 52, 63]      # the rows over the shoulders: degrees up from the chest's middle (the armhole is rows 0 to 4)

KINDS = {  # ease: room round the body; taper: how fast the cloth may come in again under what holds it out (m per m); hem: its height
    'torso':   dict(ease=0.022, taper=0.10, hem=0.985, rows=[1.07, 1.16, 1.245], collar='fold', cloth='suit'),
    'sweater': dict(ease=0.017, taper=0.22, hem=0.955, rows=[1.01, 1.08, 1.16, 1.245], collar='rib', cloth='knit'),
    'oilskin': dict(ease=0.032, taper=0.03, hem=0.775, rows=[0.86, 0.945, 1.03, 1.10, 1.17, 1.245], collar='stand', cloth='oil'),
    'parka':   dict(ease=0.034, taper=0.10, hem=0.935, rows=[1.00, 1.07, 1.13, 1.19, 1.25], collar='hood', cloth='shell'),
    'fleece':  dict(ease=0.019, taper=0.18, hem=0.975, rows=[1.06, 1.15, 1.245], collar='stand', cloth='knit'),
}


class Ctx:
    def __init__(self, B, form=None):
        self.B = B; self.form = form; self.J = {k: np.array(v, float) for k, v in B.joints(form).items()}
        self.J0 = {k: np.array(v, float) for k, v in B.joints(None).items()}
        self.kz = (self.J['neck'][2] - self.J['thigh_R'][2]) / (self.J0['neck'][2] - self.J0['thigh_R'][2])
        self._crotch = None

    def out(self, o, d, far=0.5, default=None):
        r = self.B.out(tuple(o), tuple(d), far, self.form)
        return default if r is None else r

    def z(self, z0):
        """a height of the base body, on this one (the legs and the back stretch with the height)"""
        h0 = self.J0['thigh_R'][2]; h1 = self.J['thigh_R'][2]
        return h1 + (z0 - h0) * self.kz if z0 >= h0 else z0 * h1 / h0

    def yc(self, z):
        """the middle of the body front to back at a height: along the back's joints"""
        names = ['hips', 'spine1', 'spine2', 'spine3', 'neck']; zs = [self.J[n][2] for n in names]; ys = [self.J[n][1] for n in names]
        return float(np.interp(z, zs, ys)) + 0.004

    def crotch(self):
        if self._crotch is None:
            h = self.J['hips']; r = self.out((0.0, h[1], h[2]), (0, 0, -1), 0.4, 0.10); self._crotch = h[2] - r
        return self._crotch


class Mesh:
    """vertices in a fixed order and faces with a material and the point their outside faces away from"""
    def __init__(self): self.v = []; self.f = []; self.s = []; self.under = {}; self.lay = {}; self.cloth = set(); self.src = None; self.coarse = None          # lay: the vertices laid on the cloth (its way out there, how far off it), cloth: the cloth's own (kropp_fin.py). s: how light each vertex is (1; less: a seam, a strand, a fold); under: the vertices that lie under a zip or a pocket, with those they take their shade from
    def add(self, p, s=1.0): self.v.append(np.array(p, float)); self.s.append(s); return len(self.v) - 1
    def face(self, ids, m, ref, inside=False): self.f.append((tuple(ids), m, np.array(ref, float), inside))
    def grid(self, ids, m, ref, closed=True, skip=None, inside=False):
        R = len(ids); C = len(ids[0])
        for i in range(R - 1):
            for j in range(C if closed else C - 1):
                if skip and skip(i, j): continue
                j1 = (j + 1) % C; self.face((ids[i][j], ids[i][j1], ids[i + 1][j1], ids[i + 1][j]), m, ref(i, j) if callable(ref) else ref, inside)
    def mirror(self, ids):
        """the same vertices on the other side (x -> -x), in the same order"""
        return [self.add((-self.v[i][0], self.v[i][1], self.v[i][2]), self.s[i]) for i in ids]
    def compact(self):
        used = sorted({i for f in self.f for i in f[0]}); mp = {o: n for n, o in enumerate(used)}
        if self.src: self.src = [self.src[i] for i in used]
        self.v = [self.v[i] for i in used]; self.s = [self.s[i] for i in used]; self.under = {mp[a]: [mp[b] for b in q if b in mp] for a, q in self.under.items() if a in mp}; self.lay = {mp[a]: q for a, q in self.lay.items() if a in mp}; self.cloth = {mp[a] for a in self.cloth if a in mp}; self.f = [(tuple(mp[i] for i in f[0]), f[1], f[2], f[3]) for f in self.f]; return self


def _smooth_ring(r, it=1):
    r = np.array(r, float)
    for _ in range(it): r = (np.roll(r, 1) + 2 * r + np.roll(r, -1)) / 4
    return r


# ---------------- the arm: the rings of the sleeve ----------------
def arm_axes(c):
    sh, el, wr = c.J['uarm_R'], c.J['farm_R'], c.J['hand_R']; d1 = (el - sh) / np.linalg.norm(el - sh); d2 = (wr - el) / np.linalg.norm(wr - el)
    return sh, el, wr, d1, d2


def _ring_frame(d):
    e1 = np.array([0, 1.0, 0]); e1 = e1 - d * (e1 @ d); e1 /= np.linalg.norm(e1); e2 = np.cross(d, e1)      # e1 forward, e2 out and up (the right arm)
    return e1, e2


def arm_ring(c, k):
    """ring k of the right sleeve (0 the armhole ... 6 the elbow ... 11 the cuff, 12 the cuff turned in): NS points, the first at the
    armpit side (270 degrees), going round by the front"""
    sh, el, wr, d1, d2 = arm_axes(c); L1 = np.linalg.norm(el - sh); L2 = np.linalg.norm(wr - el)
    al = [math.radians(270 + 30 * i) for i in range(NS)]
    if k <= 6:
        s = [0.036, 0.27 * L1, 0.40 * L1, 0.56 * L1, 0.75 * L1, 0.90 * L1, L1][k]; C = sh + d1 * s; d = d1 if k < 6 else (d1 + d2) / np.linalg.norm(d1 + d2)
    else:
        s = [0.13 * L2, 0.36 * L2, 0.60 * L2, 0.82 * L2, L2 - 0.034, L2 - 0.034][k - 7]; C = el + d2 * s; d = d2
    e1, e2 = _ring_frame(d); r = []
    floor = [0.060, 0.060, 0.058, 0.056, 0.053, 0.052, 0.053, 0.051, 0.049, 0.048, 0.048, 0.050, 0.050][k]
    for a in al:
        u = e1 * math.cos(a) + e2 * math.sin(a)
        if k == 0 and math.sin(a) < -0.2: rb = 0.0                       # (toward the chest the ray would run on through it)
        else: rb = min(c.out(C, u, 0.2, 0.0), 0.095)
        if k == 0: r.append(rb + 0.012 if rb > 0 else floor)             # the armhole lies on the shoulder's own roundness
        else: r.append(max(rb + (0.015 if k <= 6 else 0.013), floor))
    r = _smooth_ring(r, 1)
    if k == 0: r = np.array([rr * (1.0 + 0.04 * max(0.0, math.sin(a))) for rr, a in zip(r, al)])          # the armhole stands a little higher over the shoulder's top
    # the cloth's folds: a soft crease inside the elbow and slack under the upper arm, a bell at the cuff
    if k in (5, 7): r = r + 0.004 * np.cos(np.array(al) * 3 + k)
    if k in (1, 2): r = r + (0.009 if k == 1 else 0.004) * np.maximum(0, np.sin(np.array(al)))          # (the shoulder's bend shared by two rings)
    if k in (2, 3, 4): r = r + 0.005 * np.maximum(0, -np.sin(np.array(al)))
    if k == 12: r = r * 0.92
    return [C + (e1 * math.cos(a) + e2 * math.sin(a)) * rr for a, rr in zip(al, r)]


# ---------------- the leg: the rings of the trouser leg ----------------
AZ = [210, 240, 270, 300, 330, 0, 30, 60, 90, 120, 150, 180]         # round the right leg: from the back's middle, by the outside, to the front's middle, then the inside


def leg_ring(c, k, seat_ring=None):
    """ring k of the right trouser leg below the seat's (1 ... 5 the knee ... 10 the hem, 11 the hem turned in): NS points as AZ"""
    hp, kn, an = c.J['thigh_R'], c.J['shin_R'], c.J['foot_R']; zb = seat_bottom(c)
    if k <= 5:
        z = [None, zb - 0.075, zb - 0.075 - (zb - 0.075 - kn[2]) * 0.36, zb - 0.075 - (zb - 0.075 - kn[2]) * 0.66, kn[2] + 0.050, kn[2]][k]
        t = (hp[2] - z) / (hp[2] - kn[2]); C = hp + (kn - hp) * t
    else:
        zz = [kn[2] - 0.055, kn[2] - 0.13, kn[2] - 0.215, 0.215, 0.108, 0.108][k - 6]; z = zz
        t = (kn[2] - z) / (kn[2] - an[2]); C = kn + (an - kn) * t
    floor = [0, 0.094, 0.089, 0.084, 0.080, 0.079, 0.079, 0.079, 0.080, 0.081, 0.081, 0.081][k]; r = []     # work trousers: roomy, and straight from the knee down (clear of the boot's shaft)
    for a in AZ:
        u = np.array([math.cos(math.radians(a)), math.sin(math.radians(a)), 0.0])
        rb = min(c.out(C, u, 0.3, 0.0), 0.16); rr = max(rb + 0.020, floor)
        if u[0] < 0: rr = min(rr, (C[0] - 0.004) / max(1e-6, -u[0]))         # never over the middle
        r.append(rr)
    r = _smooth_ring(r, 1)
    for i, a in enumerate(AZ):
        u0 = math.cos(math.radians(a))
        if u0 < 0: r[i] = min(r[i], (C[0] - 0.004) / -u0)
    if k in (4, 6): r = r + 0.005 * np.cos(np.radians(AZ) * 3 + k)             # the creases round the knee
    if k == 11: r = r * 0.86
    return [C + np.array([math.cos(math.radians(a)), math.sin(math.radians(a)), 0.0]) * rr + np.array([0, 0, 0.011 * math.sin(math.radians(a)) if k >= 10 else 0.0]) for a, rr in zip(AZ, r)]          # (the hem lies up over the instep and down at the heel)


SEAT_EASE = 0.022


def seat_bottom(c): return c.crotch() + 0.018


def seat_grid(c):
    """the trousers' top: rings from the waist down to the crotch's height (NC round), and the point between the legs"""
    zb = seat_bottom(c); zt = c.z(1.045); rows = []
    for z in (zt, zt - (zt - zb) * 0.36, zt - (zt - zb) * 0.72, zb):
        o = np.array([0.0, c.yc(z) - 0.004, z]); r = []
        for k in range(NC):
            a = 2 * math.pi * k / NC; r.append(c.out(o, (math.cos(a), math.sin(a), 0), 0.4, 0.15) + SEAT_EASE)
        r = _smooth_ring([(r[k] + r[(NC // 2 - k) % NC]) / 2 for k in range(NC)], 1);          # (the two sides alike: the left leg is the right one's mirror image, and its rim missed the seat's)
        rows.append([o + np.array([math.cos(2 * math.pi * k / NC), math.sin(2 * math.pi * k / NC), 0]) * r[k] for k in range(NC)])
    cv = np.array([0.0, c.yc(zb) - 0.004, c.crotch() - 0.022])
    return rows, cv


def leg_ring0(c):
    rows, cv = seat_grid(c); b = rows[-1]
    return [b[15], b[16], b[17], b[18], b[19], b[0], b[1], b[2], b[3], b[4], b[5], cv]


# ---------------- the parts ----------------
def sleeves(c, upper):
    """'uarm' (the armhole to the elbow) or 'farm' (the elbow to the cuff), both arms in one part"""
    M = Mesh(); ks = range(0, 7) if upper else range(6, 13)
    R = [[M.add(p) for p in arm_ring(c, k)] for k in ks]; L = [M.mirror(r) for r in R]
    sh, el, wr, d1, d2 = arm_axes(c)
    for side, rings in ((1, R), (-1, L)):
        for i in range(len(rings) - 1):
            k = list(ks)[i]; ax = (sum(M.v[q] for q in rings[i]) + sum(M.v[q] for q in rings[i + 1])) / (2 * NS)
            for j in range(NS):
                j1 = (j + 1) % NS; M.face((rings[i][j], rings[i][j1], rings[i + 1][j1], rings[i + 1][j]), 'sleeve', ax, inside=(k == 11))
    return M


def legs(c, upper):
    """'thigh' (the seat's leg ring to the knee) or 'shin' (the knee to the hem), both legs in one part"""
    M = Mesh()
    if upper: R = [[M.add(p) for p in leg_ring0(c)]] + [[M.add(p) for p in leg_ring(c, k)] for k in range(1, 6)]
    else: R = [[M.add(p) for p in leg_ring(c, k)] for k in range(5, 12)]
    L = [M.mirror(r) for r in R]; hp, kn, an = c.J['thigh_R'], c.J['shin_R'], c.J['foot_R']
    for side, rings in ((1, R), (-1, L)):
        for i in range(len(rings) - 1):
            ax = (sum(M.v[q] for q in rings[i]) + sum(M.v[q] for q in rings[i + 1])) / (2 * NS)       # the middle of the two rings
            last = (not upper) and i == len(rings) - 2
            for j in range(NS):
                j1 = (j + 1) % NS; M.face((rings[i][j], rings[i][j1], rings[i + 1][j1], rings[i + 1][j]), 'trousers', ax, inside=last)
    return M


def arm_inside(c):
    """how far out a jacket's side may stand at each height before the sleeve hanging beside it goes into it: (heights, the
    least x of the sleeve's cloth there) with the arms as the game holds them standing (13 degrees out) and in the rest pose.
    Jonas 13.11.2026: «Clipper den ene armen gjennom siden på jakken?» (measured: the sleeves went into the side of all ten jackets)"""
    if getattr(c, '_arm_in', None) is None:
        rings = [np.array(arm_ring(c, k)) for k in range(13)]; pts = []
        for a_, b_ in zip(rings[:-1], rings[1:]):
            for t in np.linspace(0, 1, 7): pts.append(a_ * (1 - t) + b_ * t)
        pts = np.concatenate(pts); idx, w = K.weights(c.J, pts, cls='arm'); L, root = K.POSES(c.J)['stå']; Mx, _ = K.pose_mats(c.J, L, root)
        q = np.concatenate([K.skin(pts, idx, w, Mx), pts]); q = q[q[:, 0] > 0]; zs = np.arange(0.70, c.J['uarm_R'][2], 0.01)
        lim = np.array([q[np.abs(q[:, 2] - z) < 0.012][:, 0].min() if (np.abs(q[:, 2] - z) < 0.012).any() else 9.0 for z in zs])
        ok = np.where(lim < 5)[0]; lim[:ok[0]] = lim[ok[0]] - 0.012          # (below the cuff: the glove, a little wider than the cuff it goes over)
        c._arm_in = (zs, lim)
    return c._arm_in


def jacket(c, kind, collar=True):
    """a jacket with its sleeves' holes, its collar (not for what the vests are laid on: the vest goes under it) and what is on it, and
    the trousers' top under it (the seat). The armholes' rims are the sleeves' first rings and the seat's leg holes the legs' first
    rings, vertex for vertex."""
    Kd = KINDS[kind]; M = Mesh(); cl = Kd['cloth']; sh = c.J['uarm_R']; J = c.J
    z0 = sh[2] - 0.105; O = np.array([0.0, c.yc(z0), z0]); ease = Kd['ease']
    zrows = [c.z(Kd['hem'])] + [c.z(z) for z in Kd['rows']]; nz = len(zrows)
    th = [2 * math.pi * k / NC for k in range(NC)]
    # the body under each vertex, as a distance from the row's middle
    rb = []; org = []; dirs = []
    for z in zrows:
        o = np.array([0.0, c.yc(z), z]); org.append([o] * NC); dirs.append([np.array([math.cos(a), math.sin(a), 0.0]) for a in th])
        rb.append([c.out(o, d, 0.45, 0.16) for d in dirs[-1]])
    for ph in PHI:
        p = math.radians(ph); org.append([O] * NC); dirs.append([np.array([math.cos(a) * math.cos(p), math.sin(a) * math.cos(p), math.sin(p)]) for a in th])
        rb.append([c.out(O, d, 0.45, 0.16) for d in dirs[-1]])
    rb = np.array(rb); nr = len(rb)
    # the cloth: the body and its ease; under what holds it out it hangs, coming in no faster than the taper
    rg = rb + ease
    rg[nz:] = rb[nz:] + ease * np.array([1.0, 1.0, 0.95, 0.85, 0.75, 0.6, 0.55])[:, None]
    for i in range(nz - 1, -1, -1):
        dz = (zrows[i + 1] if i + 1 < nz else z0) - zrows[i]
        rg[i] = np.maximum(rg[i], rg[i + 1] - Kd['taper'] * dz)
    for i in range(nr): rg[i] = np.maximum(_smooth_ring(rg[i], 1), rb[i] + ease * 0.5)
    zt = c.z(1.045)
    for i in range(nz):
        if zrows[i] < zt + 0.03: rg[i] = np.maximum(rg[i], _smooth_ring(rb[i] + SEAT_EASE, 1) + 0.011)      # over the trousers' top, never in it
    if kind == 'sweater': rg[1] = rg[1] + 0.006                                                             # the body blouses a little over the ribbed hem
    if kind == 'parka':
        for i in range(1, nz, 2): rg[i] = rg[i] + 0.008                                                       # the quilting
    if kind == 'oilskin': rg[0] = rg[0] + 0.006 + 0.004 * np.cos(np.array(th) * 2); rg[1] = rg[1] + 0.002 * np.cos(np.array(th) * 2)   # stiff: it stands out in a few broad folds
    # the sides stay inside the hanging sleeves: under the armhole no row stands further out than the sleeve's inner side there, less
    # a few millimetres (but never inside the body, and over the trousers' top as above)
    za, xa = arm_inside(c)
    for i in range(nz):
        z = zrows[i]; lim = float(np.interp(z, za, xa)) - 0.004; g = float(K._ss(z, sh[2] - 0.10, sh[2] - 0.15))
        if lim > 5 or g <= 0: continue
        floor_ = rb[i] + ease * 0.3
        if z < zt + 0.03: floor_ = np.maximum(floor_, _smooth_ring(rb[i] + SEAT_EASE, 1) + 0.011)
        for k in range(NC):
            dx = abs(dirs[i][k][0])
            if dx > 1e-6 and rg[i][k] * dx > lim: rg[i][k] = max(rg[i][k] * (1 - g) + (lim / dx) * g, floor_[k]) if lim / dx < rg[i][k] else rg[i][k]
    P = [[org[i][k] + dirs[i][k] * rg[i][k] for k in range(NC)] for i in range(nr)]
    # the neck's opening: a clean ring round the neck itself (the rays from the chest meet the neck unevenly)
    nc_ = np.array([0.0, J['neck'][1] + 0.006, J['neck'][2] + 0.004]); rn = _smooth_ring([c.out(nc_, (math.cos(a), math.sin(a), 0.0), 0.2, 0.06) for a in th], 3) + 0.010 + ease * 0.4
    P[-1] = [nc_ + np.array([math.cos(a), math.sin(a), 0.0]) * rn[k] + np.array([0, 0, -0.012 * max(0.0, math.sin(a))]) for k, a in enumerate(th)]
    for k in range(NC):
        if k % 10 not in (0,): P[-2][k] = P[-3][k] * 0.5 + P[-1][k] * 0.5 + np.array([0, 0, 0.004])
    # the armholes: the rim is the sleeve's first ring
    ja = nz; ring = arm_ring(c, 0)
    loop = [(ja, 0), (ja, 1), (ja + 1, 1), (ja + 2, 1), (ja + 3, 1), (ja + 4, 1), (ja + 4, 0), (ja + 4, -1), (ja + 3, -1), (ja + 2, -1), (ja + 1, -1), (ja, -1)]
    for (i, k), p in zip(loop, ring):
        P[i][k % NC] = p; P[i][(10 - k) % NC] = p * np.array([-1, 1, 1])
    # next to the rim the cloth eases toward it (so no vertex of the chest stands outside the sleeve's top)
    for i in range(ja - 1, ja + 6):
        for k, kk in ((2, 1), (-2, -1)):
            if 0 <= i < nr:
                a = P[i][k % NC]; b = P[min(max(i, ja), ja + 4)][kk % NC]; q = a * 0.8 + b * 0.2; P[i][k % NC] = q; P[i][(10 - k) % NC] = q * np.array([-1, 1, 1])
    rib = lambda i, k: 0.86 if kind == 'sweater' and i == 0 and k % 2 else 1.0          # (the ribbed hem)
    ids = [[M.add(p, rib(i, k)) for k, p in enumerate(row)] for i, row in enumerate(P)]
    hole = lambda i, j: ja <= i < ja + 4 and (j % NC) in (19, 0, 9, 10)
    M.grid(ids, cl, lambda i, j: np.array([0.0, c.yc(P[i][j][2]), min(P[i][j][2], z0 + 0.06)]), skip=hole)
    # the hem turned in (the cloth's thickness)
    hin = [M.add(org[0][k] + dirs[0][k] * (rg[0][k] - 0.010) + np.array([0, 0, 0.004])) for k in range(NC)]
    M.grid([hin, ids[0]], cl, np.array([0.0, c.yc(zrows[0]), zrows[0] + 0.3]))
    S = lambda i, kf, off=0.0: _surf(P, i, kf, off)
    def put(i, kf, off, s=1.0): v = M.add(S(i, kf, off), s); n = S(i, kf, 0.01) - S(i, kf, 1e-9); M.lay[v] = (n / np.linalg.norm(n), off); return v
    M.cloth |= {q for r in ids for q in r}
    # ---- what is on it: the pockets with their flaps, the zip, the buttons ----
    def pocket(sg, i0, i1, k0, k1, flap=None):
        q = (k0, k1) if sg > 0 else (10 - k1, 10 - k0); rows = _patch(M, S, put, i0, i1, *q, 0.004, cl)
        for r in rows:                                                                         # (and so does the pocket itself, a little darker than the cloth: under its flap it was a black hole)
            for v in r: M.under[v] = [ids[round((i0 + i1) / 2)][2 if sg > 0 else 8]]; M.s[v] = 0.93
        if flap: _patch(M, S, put, flap[0], flap[1], q[0] - 0.05, q[1] + 0.05, 0.008, cl)
        for i in range(math.ceil(i0 - 0.35), math.floor(i1 + 0.35) + 1):                      # (the cloth under it takes its shade from beside it)
            for k in range(math.ceil(q[0] - 0.35), math.floor(q[1] + 0.35) + 1): M.under[ids[i][k]] = [ids[i][2 if sg > 0 else 8]]
    if kind == 'torso':
        for sg in (1, -1): pocket(sg, 2.0, 3.0, 3.12, 4.08, (2.78, 3.14))
    if kind == 'parka':
        for sg in (1, -1): pocket(sg, 0.35, 1.75, 2.95, 4.3, (1.45, 1.95))
    if kind == 'fleece':
        pocket(1, 2.0, 3.0, 3.12, 4.08); _patch(M, S, put, 2.94, 3.04, 3.12, 4.08, 0.006, 'zip', edge=False)
    if kind != 'sweater':
        half = 0.13 if kind != 'oilskin' else 0.24; zs_ = 1.0 if kind != 'oilskin' else 0.80; za = [(put(i, 5 - half, 0.0035, zs_), put(i, 5 + half, 0.0035, zs_)) for i in range(nr)]          # (the oilskin has no zip but a placket of its own cloth, a shade darker, that the buttons sit on)
        for i in range(nr): M.under[ids[i][5]] = [ids[i][4], ids[i][6]]
    if kind == 'oilskin':
        for i in (1, 3, 4, 5):                                           # the buttons down the placket
            b = [put(i + 0.5 + 0.12 * math.sin(math.radians(a)) * (0.7 if i == 1 else 1.0), 5 + 0.17 * math.cos(math.radians(a)), 0.0065) for a in range(0, 360, 60)]
            M.face(b, 'button', np.array([0.0, c.yc(P[i][5][2]), P[i][5][2]]))
    # ---- the collar ----
    top = ids[-1]; ptop = P[-1]; nk = J['neck'] + np.array([0, 0.0, 0.02]); col = Kd['collar'] if collar else None; inn = nk + np.array([0, 0, 0.02])
    lean = (J['head'][1] - J['neck'][1]) / (J['head'][2] - J['neck'][2]); fr = [min(abs(k - 5), NC - abs(k - 5)) for k in range(NC)]          # fr: columns from the front's middle
    def up(k, dz, dr):          # over the neck's opening: the collar stands along the neck, which leans forward
        p = ptop[k]; rad = np.array([p[0], p[1] - nk[1], 0.0]); return p + rad / np.linalg.norm(rad) * dr + np.array([0, lean * dz, dz])
    def lie(k, dist, off):      # down on the cloth, dist from the neck's opening
        i = nr - 1
        while i > ja:
            l = np.linalg.norm(P[i - 1][k] - P[i][k])
            if dist <= l: return S(i - dist / l, k, off)
            dist -= l; i -= 1
        return S(i, k, off)
    rows_ = []
    if col == 'fold':                                                    # turned down, open at the throat, with its two points
        A = [M.add(up(k, (0.019, 0.025, 0.028)[fr[k]] if fr[k] < 3 else 0.030, 0.002), 0.9) for k in range(NC)]; M.grid([top, A], cl, inn)
        ks = list(range(6, NC)) + list(range(0, 5)); d_ = lambda k: (0.0, 0.062, 0.047, 0.038)[min(fr[k], 3)]
        B_ = [M.add(up(k, 0.033 if fr[k] >= 3 else (0.0, 0.028, 0.031)[fr[k]], 0.011)) for k in ks]; C_ = [M.add(lie(k, d_(k) * 0.55, 0.013)) for k in ks]; D_ = [M.add(lie(k, d_(k), 0.007), 0.92) for k in ks]
        M.grid([[A[k] for k in ks], B_, C_, D_], cl, inn, closed=False)
        for i in (nr - 2, nr - 1):
            for k in range(NC): M.under[ids[i][k]] = [ids[nr - 3][k]]
    elif col in ('rib', 'stand'):
        hs = {'sweater': (0.022, 0.044), 'oilskin': (0.030, 0.062), 'fleece': (0.028, 0.052)}[kind]; dr_ = (-0.003, -0.004) if col == 'rib' else (0.000, 0.004)
        rows_ = [[M.add(up(k, h - ((0.015, 0.009, 0.003)[fr[k]] if q and fr[k] < 3 else 0.0), d), 0.84 if col == 'rib' and k % 2 else 1.0) for k in range(NC)] for q, (h, d) in enumerate(zip(hs, dr_))]
        M.grid([top] + rows_, cl, inn); ringup_in(M, rows_[-1], nk, 0.009, cl)
    elif col == 'hood':                                                  # rolled down round the neck: thick at the back, thin toward the throat, lying on the shoulders
        bk = [float(K._ss(f, 0.5, 8.0)) for f in fr]
        rows_ = [[M.add(up(k, 0.024 + 0.014 * b, 0.003 + 0.004 * b)) for k, b in enumerate(bk)], [M.add(up(k, 0.030 + 0.026 * b, 0.012 + 0.012 * b)) for k, b in enumerate(bk)], [M.add(up(k, 0.016 + 0.026 * b, 0.022 + 0.020 * b)) for k, b in enumerate(bk)], [M.add(lie(k, 0.026 + 0.024 * b, 0.005), 0.8) for k, b in enumerate(bk)]]
        M.grid([top] + rows_, cl, inn)
        for i in (nr - 2, nr - 1):
            for k in range(NC): M.under[ids[i][k]] = [ids[nr - 3][k]]
    if kind != 'sweater':                                                # the zip, up through a standing collar too
        for r in (rows_ if col == 'stand' else []):
            v5, v4, v6 = (M.v[r[k]] for k in (5, 4, 6)); u = np.array([0, 0.0035, 0]); za.append((M.add(v5 * (1 - half) + v4 * half + u, zs_), M.add(v5 * (1 - half) + v6 * half + u, zs_)))
        for a, b in zip(za[:-1], za[1:]): q = M.v[a[0]]; M.face((a[0], a[1], b[1], b[0]), 'zip' if kind != 'oilskin' else cl, np.array([0.0, c.yc(q[2]) - 0.02, q[2]]))
    # ---- the seat: the trousers' top under the jacket, down to the leg holes ----
    rows, cv = seat_grid(c); sid = [[M.add(p) for p in r] for r in rows]; icv = M.add(cv)
    M.grid(sid, 'trousers', lambda i, j: np.array([0.0, c.yc(rows[i][j][2]), rows[i][j][2]]))
    return M.compact()


def ringup_in(M, ring, nk, dr, m):
    """the collar's rim turned in (its thickness)"""
    cur = []
    for i in ring:
        p = M.v[i]; rad = np.array([p[0], p[1] - nk[1], 0.0]); u = rad / np.linalg.norm(rad); cur.append(M.add(p - u * dr - np.array([0, 0, 0.006]), 0.8))
    M.grid([ring, cur], m, nk + np.array([0, 0, 0.3]))


def _surf(P, i, kf, off):
    """a point on the jacket's grid at row i (may be between rows) and column kf, pushed off along the cloth's own way out"""
    def at(i, kf):
        i = min(max(i, 0.0), len(P) - 1.0); i0 = int(math.floor(i)); fi = i - i0; i1 = min(i0 + 1, len(P) - 1); k0 = int(math.floor(kf)) % NC; fk = kf - math.floor(kf); k1 = (k0 + 1) % NC
        return (P[i0][k0] * (1 - fk) + P[i0][k1] * fk) * (1 - fi) + (P[i1][k0] * (1 - fk) + P[i1][k1] * fk) * fi
    p = at(i, kf)
    if not off: return p
    n = np.cross(at(i, kf + 0.3) - at(i, kf - 0.3), at(i + 0.3, kf) - at(i - 0.3, kf)); return p + n / np.linalg.norm(n) * off          # (the columns go round to the left, the rows up: the way out)


def _patch(M, S, put, i0, i1, k0, k1, off, m, edge=True):
    """a piece of cloth sewn on the jacket: it follows the rows and the columns it crosses (four corners alone sank into a rounded chest),
    and its edge goes down to the cloth"""
    cuts = lambda a, b: [a] + [q for q in range(math.ceil(a), math.floor(b) + 1) if q - a > 0.1 and b - q > 0.1] + [b]
    I, Q = cuts(i0, i1), cuts(k0, k1); mid = S((i0 + i1) / 2, (k0 + k1) / 2, -0.10); ids = [[put(i, k, off) for k in Q] for i in I]; M.grid(ids, m, mid, closed=False)
    if edge:
        rim = [(I[0], k, ids[0][q]) for q, k in enumerate(Q)] + [(i, Q[-1], ids[q + 1][-1]) for q, i in enumerate(I[1:])] + [(I[-1], k, ids[-1][len(Q) - 2 - q]) for q, k in enumerate(Q[-2::-1])] + [(i, Q[0], ids[len(I) - 2 - q][0]) for q, i in enumerate(I[-2:0:-1])]
        lo = [put(i, k, -0.001, 0.8) for i, k, _ in rim]; M.grid([[r[2] for r in rim], lo], m, S((i0 + i1) / 2, (k0 + k1) / 2, off / 2))
    return ids


# ---------------- the shoes: built on the body's own feet (Jonas 13.11.2026: nothing of the old; «at sålene på skoene ikke er firkanter») ----------------
SHOES = {   # sole: its thickness; ankle: the height of the ring round the ankle; box: how high it stands over the toes; shaft: the rings above it (none: a low shoe, with a sock up into the trouser leg)
    'boot':    dict(sole=0.024, ankle=0.098, shaft=[0.145, 0.190], m='boot', solem='gum', box=0.036),                                      # a rubber deck boot, its shaft up inside the trousers
    'shoe':    dict(sole=0.026, ankle=0.090, shaft=[0.118, 0.142], m='shoe', solem='sole', box=0.032, lace=(0.50, 0.68, 0.86)),            # an ankle boot
    'sneaker': dict(sole=0.024, ankle=0.070, shaft=[], m='shoe', solem='cream', box=0.026, lace=(0.56, 0.74, 0.92), cap=True),             # a deck shoe: a light sole and toe cap
}
NF = 20                      # columns round a shoe: 0 the heel's middle, by the outside to 10 the toes' middle, and back by the inside


def foot_shape(c, n=11):
    """the right foot seen from above and from the side: its line from the heel to the toes, and at n places along it how far it
    reaches to the inside and the outside and how high it stands (the instep; the leg above the ankle is not the foot's)"""
    v = c.B.v; f = v[(v[:, 0] > 0) & (v[:, 2] < 0.16)]; low = f[f[:, 2] < 0.05]
    c0 = low[low[:, 1] < low[:, 1].min() + 0.03].mean(0); c1 = low[low[:, 1] > low[:, 1].max() - 0.03].mean(0); ax = (c1 - c0)[:2]; ax /= np.linalg.norm(ax); nx = np.array([ax[1], -ax[0]])
    t = (f[:, :2] - c0[:2]) @ ax; u = (f[:, :2] - c0[:2]) @ nx; ts = np.linspace(t.min(), t.max(), n); lo = []; hi = []; top = []
    for tk in ts:
        m = np.abs(t - tk) < 0.016; q = f[m]; lo.append(u[m].min()); hi.append(u[m].max()); zz = q[q[:, 2] < 0.112][:, 2]; top.append(zz.max() if len(zz) else 0.05)
    sm = lambda a: np.convolve(np.pad(np.array(a, float), 1, mode='edge'), [0.25, 0.5, 0.25], mode='valid')
    return c0[:2], ax, nx, ts, sm(lo), sm(hi), sm(top)


def shoes(c, kind):
    """a pair of shoes on the body's feet, in one piece from the sole to the shaft: columns from the sole's outline (the foot's own, rounded
    at the heel and the toe) up over the foot to the ring round the ankle; over the toes they follow the instep, at the sides and the heel
    they go straight up"""
    S = SHOES[kind]; M = Mesh(); o, ax, nx, ts, lo, hi, top = foot_shape(c); sh = S['sole']; kn, an = c.J['shin_R'], c.J['foot_R']
    P3 = lambda t, u, z: np.array([o[0] + ax[0] * t + nx[0] * u, o[1] + ax[1] * t + nx[1] * u, z]); t0, t1 = ts[0] - 0.007, ts[-1] + 0.009; cc = lambda z: an + (kn - an) * (z - an[2]) / (kn[2] - an[2])
    def end(t): return min(math.sqrt(max(0.0, 1 - max(0.0, 1 - (t - t0) / 0.034) ** 2.2)), math.sqrt(max(0.0, 1 - max(0.0, 1 - (t1 - t) / 0.058) ** 2.2)))
    def half(t): l, h = np.interp(t, ts, lo), np.interp(t, ts, hi); return (l + h) / 2, (h - l) / 2 + 0.006
    ta = float((an[:2] - o) @ ax); st = []                       # ta: the ankle's place along the foot
    for j in range(NF):
        q = j if j <= NF // 2 else NF - j; sg = 1.0 if j <= NF // 2 else -1.0; t = t0 + (t1 - t0) * (1 - math.cos(math.pi * q / (NF // 2))) / 2; uc, hw = half(t)
        e = end(t); st.append((t, uc + sg * hw * e, uc, hw)); 
    va = math.acos(1 - 2 * (ta - t0) / (t1 - t0)) / math.pi * (NF // 2)          # the column beside the ankle
    def ankle(j, z, more=0.0):
        q = j if j <= NF // 2 else NF - j; a = math.radians((-90 + 90 * q / va) if q < va else 90 * (q - va) / (NF // 2 - va)); d = np.array([math.cos(a) * (1 if j <= NF // 2 else -1), math.sin(a), 0.0])
        zz = z + 0.012 * max(0.0, math.sin(a)) * (z < 0.11); C = cc(zz); return C + d * (min(max(c.out(C, d, 0.2, 0.05) + 0.010, 0.046), 0.066) + more)
    def over(t, u):                                                   # the foot's height under a place on it
        uc, hw = half(t); tp = max(sh + S['box'], float(np.interp(t, ts, top)) + 0.008); e = max(0.0, 1 - abs((u - uc) / (hw * max(end(t), 0.05))) ** 2.3) ** (1 / 2.3); f = min(1.0, max(0.0, (t1 - t) / 0.045)); return sh + (tp - sh) * min(e, 0.5 + 0.5 * f ** 0.5 if f < 1 else 1.0)
    A = [ankle(j, S['ankle']) for j in range(NF)]; rows = [[], []]; QS = (0.10, 0.36, 0.68)
    for t, u, uc, hw in st:
        arch = 0.007 * float(K._ss(t, t0 + 0.055, t0 + 0.080) * K._ss(t, t1 - 0.095, t1 - 0.120)); rows[0].append(P3(t, uc + (u - uc) * 0.95, arch)); rows[1].append(P3(t, u + (0.003 if u > uc else -0.003), sh))          # (the heel stands under the arch)
    for q in QS:
        row = []
        for j, (t, u, uc, hw) in enumerate(st):
            p0 = P3(t, u, sh); g = q * 1.0; p = p0 + (A[j] - p0) * g; away = np.linalg.norm((A[j] - p0)[:2]); fw = float(K._ss(away, 0.022, 0.060) * K._ss(t, ta, ta + 0.055))
            tt = float((p[:2] - o) @ ax); uu = float((p[:2] - o) @ nx); zs = sh + (A[j][2] - sh) * (q ** 0.85); row.append(np.array([p[0], p[1], zs * (1 - fw) + min(over(tt, uu), A[j][2]) * fw]))
        rows.append(row)
    rows.append(A); nup = len(rows)
    for z in S['shaft']: rows.append([ankle(j, z, 0.001) for j in range(NF)])
    rows.append([p + (np.append(cc(p[2])[:2], p[2]) - p) * 0.16 - np.array([0, 0, 0.004]) for p in rows[-1]])          # the rim turned in
    toe = lambda j: abs(j + 0.5 - NF / 2) < 3
    for mir in (np.array([1, 1, 1.0]), np.array([-1, 1, 1.0])):
        ids = [[M.add(p * mir, (0.72 if i == 0 else 0.86 if i == 1 and S['m'] == 'boot' else 1.0)) for p in r] for i, r in enumerate(rows)]
        for i in range(len(rows) - 1):
            cen = sum(rows[i]) / NF * 0.5 + sum(rows[i + 1]) / NF * 0.5
            for j in range(NF):
                j1 = (j + 1) % NF; m = S['solem'] if i == 0 else ('cream' if S.get('cap') and toe(j) and i in (1, 2) else S['m']); mid = (rows[i][j] + rows[i + 1][j1]) / 2; ref = cen * mir if i in (0,) or i >= nup - 1 else np.append((mid[:2] * 0.35 + cen[:2] * 0.65), min(mid[2], cen[2]) - 0.03) * mir
                M.face((ids[i][j], ids[i][j1], ids[i + 1][j1], ids[i + 1][j]), m, ref, inside=(i == len(rows) - 2))
        for j in range(NF // 2):                                       # under the sole
            a, b, d, e = ids[0][j], ids[0][j + 1], ids[0][(NF - j - 1) % NF], ids[0][(NF - j) % NF]; q = [a, b, d] if a == e else [a, b, e] if b == d else [a, b, d, e]; M.face(q, S['solem'], np.array([M.v[a][0], M.v[a][1], 0.3]))
        for g in S.get('lace', ()):                                    # the laces over the instep
            r = [i for i in range(1, nup - 1) if (QS + (1.0,))[max(i - 2, 0)] <= g][-1]; f = (g - (QS + (1.0,))[r - 2]) / ((QS + (1.0,))[r - 1] - (QS + (1.0,))[r - 2])
            line = []
            for j in (8, 9, 10, 11, 12): p = rows[r][j] * (1 - f) + rows[r + 1][j] * f; al = rows[r + 1][j] - rows[r][j]; al /= np.linalg.norm(al); ac = rows[r][j - 1] - rows[r][j + 1]; n_ = np.cross(ac, al); n_ /= np.linalg.norm(n_); n_ = n_ if n_[2] > 0 else -n_; line.append((p + n_ * (0.0035 if 8 < j < 12 else 0.001), al))
            e = [[M.add((p + al * d) * mir) for p, al in line] for d in (-0.0035, 0.0035)]; M.grid(e, 'cream', np.array([an[0] * mir[0], an[1], 0.0]), closed=False)
        if not S['shaft']:                                             # the sock
            prev = None
            for z in (0.045, 0.095, 0.185):
                C = cc(z); ring = [M.add((C + np.array([math.cos(a), math.sin(a), 0]) * min(max(c.out(C, (math.cos(a), math.sin(a), 0), 0.2, 0.04) + 0.004, 0.038), 0.056)) * mir, 1.0 - 0.12 * (q % 2)) for q, a in enumerate(2 * math.pi * q / NS for q in range(NS))]
                if prev is not None: M.grid([prev, ring], 'sock', (C - np.array([0, 0, 0.02])) * mir)
                prev = ring
    return M


# ---------------- the inflatable lifejacket, new (Jonas' references 28.10.2026, described in docs/planer/lover-og-regler.md L6: a collar
# round the neck running down the chest in two thick tubes, a black belt with a buckle, a crotch strap, a red pull handle) ----------------
VEST_GROUPS = [('vest', ['torso', 'sweater', 'fleece']), ('vest_o', ['oilskin']), ('vest_p', ['parka']), ('vestF', ['jacketF', 'sweaterF', 'fleeceF']), ('vest_oF', ['oilskinF']), ('vest_pF', ['parkaF'])]
VEST_FOR = {j: v for v, js in VEST_GROUPS for j in js}
VEST_HAIR = {'long': 'bun', 'pony': 'bun', 'braid': 'bun'}            # long hair is put up under the vest's collar (as today)


VEST_AT = {'vest': dict(up=24), 'vest_o': dict(up=26, strap=False), 'vest_p': dict(up=12)}          # up: how high round the neck the collar lies, as degrees; under the oilskin's long skirt the crotch strap is not seen


def vest(c, hit, up=24.0, strap=True):
    """a vest over what hit(origin, direction) meets: hit casts a ray from far out in toward origin + direction * far and gives the
    outermost point of the jackets there, or None. They have no collars on: a collar and a hood come up out of the vest's. Two
    tubes from under the belt up the chest and round the neck, one piece: they meet in one ring at the middle of the back."""
    M = Mesh(); J = c.J; sh = J['uarm_R']; nk = J['neck']; GAP = 0.005; U = lambda v: np.array(v, float) / np.linalg.norm(v)
    zb = c.z(1.105); yc = c.yc(zb); cen = np.array([0.0, yc, zb])
    # the belt: at each of its corners as far out as the cloth is anywhere within half a side of it
    NB = 24; ring = []
    for k in range(NB):
        a = 2 * math.pi * k / NB; d = np.array([math.cos(a), math.sin(a), 0.0]); r = 0.0
        for dz in (-0.021, -0.007, 0.007, 0.021):
            for da in (-7.5, -3.75, 0, 3.75, 7.5):
                a2 = a + math.radians(da); h = hit(cen + np.array([0, 0, dz]), (math.cos(a2), math.sin(a2), 0.0))
                if h is not None: r = max(r, float((h - cen) @ d))
        ring.append((d, (r or 0.2) + 0.0045))
    rows = [[M.add(cen + d * (r + dr * (0.6 if abs(d[0]) > 0.8 else 1.0)) + np.array([0, 0, dz])) for d, r in ring] for dz, dr in ((-0.02, 0.0), (-0.02, 0.005), (0.02, 0.005), (0.02, 0.0))]
    M.grid(rows, 'belt', lambda i, j: cen + np.array([0, 0, (0.3, 0.0, -0.3)[i]]) if i != 1 else cen)
    fr = cen + ring[NB // 4][0] * (ring[NB // 4][1] + 0.005)
    for sx in (-1, 1):                                  # the buckle's two halves
        b = [M.add(fr + np.array([sx * dx, 0.004, dz])) for dx, dz in ((0.002, -0.017), (0.027, -0.017), (0.027, 0.017), (0.002, 0.017))]; M.face(b, 'buckle', cen)
    # the right tube's line on the cloth, and the cloth's own way out along it, smoothed
    pts = []; zs = sh[2] - 0.035; za = zb - 0.036
    def cloth(o, d):
        d = U(d); h = hit(o, d); t1 = U(np.cross(d, [0, 0, 1.0])); t2 = np.cross(t1, d); q = [hit(o + v * 0.022, d) for v in (t1, -t1, t2, -t2)]; h = o + d * 0.14 if h is None else h; q = [h if x is None else x for x in q]
        n = np.cross(q[0] - q[1], q[2] - q[3]); l = np.linalg.norm(n); n = d if l < 1e-9 else n / l; n = -n if n @ d < 0 else n; return h, (n if n @ d > 0.5 else U(n + d))
    for i in range(7): f = i / 6; pts.append(cloth(np.array([0.068 + 0.026 * f, yc, za + (zs - za) * f]), (0, 1, 0)))
    o2 = np.array([0.0, nk[1] - 0.004, nk[2] - 0.085])
    for i in range(7): ps = math.radians(44 + 136 * i / 6); e = math.radians(up); pts.append(cloth(o2, (math.sin(ps) * math.cos(e), math.cos(ps) * math.cos(e), math.sin(e))))
    C_ = np.array([p for p, n in pts]); N_ = np.array([n for p, n in pts]); C_[-1][0] = 0.0; N_[-1][0] = 0.0; n = len(pts)
    ext = lambda A, s: np.concatenate([A[:1], A, (A[-2] * np.array([-1, 1, 1]))[None]]) if s else A          # (at the back's middle it goes on into its mirror image)
    for _ in range(3): E = ext(N_, 1); N_ = (E[:-2] + 2 * E[1:-1] + E[2:]) / 4; N_ /= np.linalg.norm(N_, axis=1, keepdims=True)
    E = ext(C_, 1); C_ = np.concatenate([C_[:1], (E[1:-3] + 2 * E[2:-2] + E[3:-1])[0:] / 4, ((E[-3] + 2 * E[-2] + E[-1]) / 4)[None]]) if False else (E[:-2] + 2 * E[1:-1] + E[2:]) / 4
    E = ext(C_, 1); rR = []
    for i in range(n):
        p, nr = C_[i], N_[i]; a = U(E[i + 2] - E[i]); side = U(np.cross(a, nr)); nr = U(np.cross(side, a)); e = (0.62, 0.90, 1.0)[min(i, 2)]; w = (0.074 if i < 7 else 0.068) * e; t = (0.026 if i < 7 else 0.023) * (0.6, 0.92, 1.0)[min(i, 2)]
        r = []
        for sx, tz in ((-1, 0.0), (-0.82, 0.72), (0, 1.0), (0.82, 0.72), (1, 0.0)):          # each point on the cloth under itself: a tube's edge does not dip into a rounded chest
            b0 = p + side * (w / 2 * sx); h = hit(b0 - nr * 0.10, nr); lift = float((h - b0) @ nr) if h is not None else 0.0; q = b0 + nr * (min(max(lift, -0.02), 0.03) + GAP + t * tz)
            if i == n - 1: q[0] = 0.0
            r.append(M.add(q, 0.9 if tz == 0 else 1.0))
        rR.append(r)
    rL = [M.mirror(r) for r in rR[:-1]] + [rR[-1]]
    for mir, rg in ((1, rR), (-1, rL)):
        for i in range(n - 1):
            for q in range(4):
                nr = N_[i] * np.array([mir, 1, 1]); m = 'vestzip' if q == 0 else 'refl' if q in (1, 2) and i in (3, n - 2) else 'vest'
                M.face((rg[i][q], rg[i][q + 1], rg[i + 1][q + 1], rg[i + 1][q]), m, (M.v[rg[i][q]] + M.v[rg[i + 1][q + 1]]) / 2 - nr * 0.05)
        M.face(rg[0], 'vest', C_[1] * np.array([mir, 1, 1]))
    # the pull handle: a red tab under the left tube's foot (the wearer's left)
    f0 = (M.v[rL[0][0]] + M.v[rL[0][4]] + 2 * M.v[rL[0][2]]) / 4; G = []
    for dz, w, t in ((0.004, 0.006, 0.004), (-0.012, 0.007, 0.004), (-0.018, 0.012, 0.006), (-0.040, 0.012, 0.006)): G.append([M.add(f0 + np.array([sx * w, sy * t + 0.002, dz])) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    M.grid(G, 'toggle', f0 + np.array([0, 0.002, -0.026])); M.face(G[-1], 'toggle', f0)
    # the crotch strap: from under the belt's buckle down the front, between the legs, and up to the belt's back
    if strap:
        cz = c.crotch(); zl = cz + 0.05; zt = zb - 0.020; st = 6; way = [(zt - (zt - zl) * i / st, 0.0) for i in range(st)] + [(zl, 180.0 * i / 8) for i in range(9)] + [(zl + (zt - zl) * i / st, 180.0) for i in range(1, st + 1)]; path = []
        def out(z, al, o, d):
            e = math.radians(al); q = np.array([0.0, math.cos(e), -math.sin(e)]); r = 0.0
            for dx in (-0.013, 0.0, 0.013):
                h = hit(np.array([dx, yc, z]), q)
                if h is not None: r = max(r, float((h - o) @ d))
            return r
        for i, (z, al) in enumerate(way):                # (as far out as the cloth is anywhere half a step to each side: the strap spans the jacket's hem)
            e = math.radians(al); d = np.array([0.0, math.cos(e), -math.sin(e)]); o = np.array([0.0, yc, z]); r = 0.0
            for j in (i - 1, i + 1):
                if 0 <= j < len(way):
                    for f in (0.0, 0.25, 0.5, 0.65): r = max(r, out(z + (way[j][0] - z) * f, al + (way[j][1] - al) * f, o, d))
            if d[2] < -0.3: r = min(r or 0.12, 0.072 / -d[2])          # (never below the trousers' crotch: between the legs the outermost thing a ray meets is a trouser leg far down)
            path.append(o + d * ((r or 0.12) + 0.004))
        rr = [[M.add(p + np.array([dx, 0, 0])) for dx in (-0.0125, 0.0125)] for p in path]; M.grid(rr, 'belt', lambda i, j: np.array([0.0, yc, cz + 0.06 if st <= i < st + 8 else M.v[rr[i][0]][2]]), closed=False)
    return M


BUILDERS = {
    'uarm': lambda c: sleeves(c, True), 'farm': lambda c: sleeves(c, False), 'thigh': lambda c: legs(c, True), 'shin': lambda c: legs(c, False),
}
JACKETS_M = {'torso': 'torso', 'sweater': 'sweater', 'oilskin': 'oilskin', 'parka': 'parka', 'fleece': 'fleece'}
JACKETS_F = {'jacketF': 'torso', 'sweaterF': 'sweater', 'oilskinF': 'oilskin', 'parkaF': 'parka', 'fleeceF': 'fleece'}
