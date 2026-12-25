"""What sits on the new head (FB5, steg 122): the hair, the beards and the hats, built on the head itself (Jonas 13.11.2026: «Da funker
det ikke å bruke noe fra den gamle. Det blir ikke bra»). The same names as in worker.b64, so the looks and the saves know them:
hair_<style> and hair_<style>_h (the same style under a hat), b_<beard>, hat_<kind>, hardhat, beanie, skippercap.

Everything is laid on the head by rays from the skull's middle: a part's inner side is the skin under it, so nothing floats and nothing
lies inside the head. The hair and the hats are the same for the man and the woman (as today), so they are laid on whichever of the
two skulls stands furthest out at each place (the skulls lie alike seen from each one's head joint). The beards are the man's.

Used by kropp_bygg.py; each builder returns a kropp_plagg.Mesh in the man's rest pose."""
import math
import numpy as np
from mathutils import Vector
from kropp_plagg import Mesh
import kropp as K

NA = 16                      # round the head (0 at the right ear, 4 the face, 8 the left ear, 12 the back)


class Head:
    def __init__(self, BM, BF):
        self.BM, self.BF = BM, BF; j = np.array(BM.J['head'], float); self.j = j
        self.c = j + np.array([0.0, K.HEADY['m'], 0.105])                       # the skull's middle
        self.df = np.array(BF.J['head'], float) - j                              # the woman's head from the man's
        (ex, ey, ez), er = __import__('kropp_bygg').EYES['m']; self.eye = np.array([ex, ey, ez])
        self.kr = 0.22; self.rim0 = np.array([0.0, ey + 0.012, ez + 0.036])      # the hats' rim: a plane through the brow's top, lower at the back

    def r(self, o, d, both=True, far=0.3):
        """how far from o the skin is along d (the further of the two heads); 0 when the ray leaves no head"""
        d = np.array(d, float); d /= np.linalg.norm(d); a = self.BM.out(tuple(o), tuple(d), far) or 0.0
        if both: a = max(a, self.BF.out(tuple(np.array(o) + self.df), tuple(d), far) or 0.0)
        return a

    def on(self, th, ph, off=0.0, both=True):
        """a point over the head in the direction th round (degrees, 90 the face) and ph up from the skull's middle, off above the skin"""
        t, p = math.radians(th), math.radians(ph); d = np.array([math.cos(t) * math.cos(p), math.sin(t) * math.cos(p), math.sin(p)])
        return self.c + d * (self.r(self.c, d, both) + off)

    def far(self, o, d, reach=0.14, both=True):
        """as r, but the outermost skin within reach (over an ear, where r stops at the skull behind it)"""
        d = np.array(d, float); d /= np.linalg.norm(d); a = 0.0
        for B, off in ((self.BM, 0.0), (self.BF, self.df))[:2 if both else 1]:
            q = np.array(o, float) + off; h = B.surf(None).ray_cast(Vector(q + d * reach), Vector(-d), reach)
            if h[0] is not None: a = max(a, reach - h[3])
        return a

    def ears(self):
        """the ears' own corners on both heads (their rims are too thin for rays spread evenly to be sure to meet them)"""
        if getattr(self, '_ears', None) is None:
            q = np.concatenate([self.BM.v] + ([self.BF.v - self.df] if self.BF is not None else [])); self._ears = q[(np.abs(q[:, 0]) > 0.064) & (np.abs(q[:, 2] - self.c[2]) < 0.085) & (np.abs(q[:, 0]) < 0.12)]
        return self._ears

    def rim_z(self, y): return self.rim0[2] + self.kr * (y - self.rim0[1])

    def level(self, th, dz, off=0.0, floor=0.0):
        """a point at the height dz over the hats' rim plane in the direction th, off outside the skin (or floor from the axis)"""
        t = math.radians(th); d = np.array([math.cos(t), math.sin(t), self.kr * math.sin(t)]); d /= np.linalg.norm(d)
        a = np.array([0.0, self.c[1], self.rim_z(self.c[1]) + dz]); return a + d * max(self.r(a, d) + off, floor)


def _interp_line(pairs, x): return float(np.interp(x, [p[0] for p in pairs], [p[1] for p in pairs]))


def _n(i, k):
    """an even spread of numbers from -1 to 1, the same every time (the locks, the strands)"""
    q = math.sin(i * 12.9898 + k * 78.233) * 43758.5453; return 2.0 * (q - math.floor(q)) - 1.0


def _dir(th, ph): t, p = math.radians(th), math.radians(ph); return np.array([math.cos(t) * math.cos(p), math.sin(t) * math.cos(p), math.sin(p)])


# the hairline: how far down the hair reaches, as degrees up from the skull's middle, by the angle from the face's middle round to the nape
LINE = [(0, 24), (17, 24), (34, 21), (48, 13), (60, 2), (70, -12), (79, -18), (88, 0), (104, 4), (116, -20), (135, -40), (160, -49), (180, -50)]          # (down in front of the ear, over it, and down behind it to the nape)
LINE_MID = [(0, 31), (17, 31), (34, 25), (48, 14), (60, 0), (70, -16), (79, -30), (99, -38), (127, -46), (155, -50), (180, -51)]      # over the ears, cut at the nape
LINE_LONG = [(0, 31), (17, 31), (34, 25), (48, 14), (60, 0), (70, -14), (79, -22), (99, -24), (127, -22), (155, -20), (180, -20)]     # from there it falls
LINE_CURL = [(0, 30), (17, 28), (34, 23), (48, 12), (60, -2), (70, -14), (79, -24), (99, -32), (127, -44), (155, -50), (180, -51)]
LINE_BALD = [(0, 0), (60, -16), (70, -8), (79, 10), (99, 18), (140, 24), (180, 26)]                                    # thinning: where the band of hair begins (above it the scalp is bare)
# the columns of a head of hair, as degrees from the face's middle: close where the hairline turns (the temple, the sideburn, the ear)
FR = [0, 17, 34, 48, 60, 70, 79, 88, 99, 112, 127, 144, 162, 180]
COLS = [(90 + f, f) for f in FR] + [(90 - f, f) for f in reversed(FR[1:-1])]


def _clear(H, M, gap, faces=None, far=False, it=6, cut=None, c=None, both=True, most=1.0):
    """push a shell's corners out until the head is gap under it everywhere, also in the middle of its triangles (a flat triangle over
    a round skull lay up to 5 mm inside it, and the crown showed through the caps; 25.12.2026)"""
    w = [(a / 4, b / 4, (4 - a - b) / 4) for a in range(5) for b in range(5 - a)]; reach = (lambda o, d: H.far(o, d, both=both)) if far else (lambda o, d: H.r(o, d, both)); worst = 0.0; c = H.c if c is None else c
    for _ in range(it):
        push = {}
        for q in (faces if faces is not None else range(len(M.f))):
            ids = M.f[q][0]
            for tri in ([ids] if len(ids) == 3 else [(ids[0], ids[1], ids[2]), (ids[0], ids[2], ids[3]), (ids[1], ids[2], ids[3]), (ids[0], ids[1], ids[3])]):
                P = [M.v[i] for i in tri]
                if far:                                               # and over each corner of the ears that lies behind this triangle
                    E = H.ears() - c; n = np.cross(P[1] - P[0], P[2] - P[0]); den = E @ n
                    if abs(n @ n) > 1e-14:
                        t = ((P[0] - c) @ n) / np.where(np.abs(den) < 1e-12, 1e-12, den); X = E * t[:, None] + c; l = np.linalg.norm(E, axis=1)
                        b1 = np.cross(P[2] - P[1], X - P[1]) @ n / (n @ n); b2 = np.cross(P[0] - P[2], X - P[2]) @ n / (n @ n); ok = (t > 0) & (b1 > -0.02) & (b2 > -0.02) & (b1 + b2 < 1.02) & (l * (1 - t) + gap > 1e-5) & (l * (1 - t) + gap < min(most, 0.05))
                        if ok.any() and (not cut or cut(sum(P) / 3)):
                            m = float((l * (1 - t) + gap)[ok].max())
                            for i in tri: push[i] = max(push.get(i, 0.0), m)
                for u in w:
                    p = P[0] * u[0] + P[1] * u[1] + P[2] * u[2]; d = p - c; l = np.linalg.norm(d)
                    if l < 1e-6 or (cut and not cut(p)): continue
                    lack = reach(c, d) + gap - l
                    if 1e-5 < lack < most:
                        for i, uu in zip(tri, u):
                            if uu > 0.2: push[i] = max(push.get(i, 0.0), lack)
        if not push: return 0.0
        worst = max(push.values())
        for i, dl in push.items(): d = M.v[i] - c; M.v[i] = M.v[i] + d / np.linalg.norm(d) * dl
    return worst


def _cap(H, M, thick, line=LINE, rows=6, top=None, bump=None, cover=False, hang=None, turn=True, jag=1.5, strand=0.16):
    """a shell of hair from the crown down to the hairline; thick(th, ph) its depth. It thins to nothing at the hairline, so it grows out
    of the skin; where hang(fr) says so (hair cut to a length) the edge keeps its depth and turns in. top(fr): where it begins (under a
    hat, or round a bald crown; nothing: at the crown). cover: over the ears. Returns the lowest ring (ids) per column, None where bare."""
    na = len(COLS); G = []; lo_ = []; hi_ = []; bare = []
    for k, (th, fr) in enumerate(COLS):
        lo = _interp_line(line, fr) + jag * _n(3, k if k < len(FR) else na - k); hi = 90.0 if top is None else top(fr); bare.append(hi < lo + 3.0); lo_.append(lo); hi_.append(hi)
    first = 1 if top is None else 0
    for i in range(first, rows + 1):
        row = []; rad = []
        for k, (th, fr) in enumerate(COLS):
            ph = hi_[k] - (hi_[k] - lo_[k]) * (i / rows) ** 0.9; d = _dir(th, ph); rad.append((H.far if cover else H.r)(H.c, d)); t = thick(th, ph) if callable(thick) else thick
            if top is None: t *= 0.75 + 0.75 * max(0.0, math.sin(math.radians(ph))) ** 0.7          # fuller on top than at the edges
            if bump: t += bump(th, ph, i, k)
            hg = hang is not None and hang(fr)
            if i == rows: t = t * 0.9 if hg else 0.0007
            elif i == rows - 1 and not hg: t *= 0.7
            if top is not None and i == 0: t = 0.0010            # (under a hat, and at a bald crown's edge: thin where it begins)
            if top is not None and i == 1: t = min(t, 0.0045)
            if bare[k] or bare[k - 1] or bare[(k + 1) % na]: t = min(t, 0.0012)
            row.append((d, t))
        if cover: sm = [(rad[k - 1] + 2 * rad[k] + rad[(k + 1) % na]) / 4 for k in range(na)]; rad = [max(a, b) for a, b in zip(rad, sm)]
        G.append([H.c + d * (r + t) for (d, t), r in zip(row, rad)])
    n0 = len(M.f); ids = [[M.add(p, 1.0 - strand * (k % 2) - 0.05 * abs(_n(i + 7, k)) - (0.06 if i >= len(G) - 1 else 0.0)) for k, p in enumerate(r)] for i, r in enumerate(G)]
    if top is None:
        ap = M.add(H.c + np.array([0, 0, 1.0]) * (H.r(H.c, (0, 0, 1)) + (thick(90, 90) if callable(thick) else thick) * 1.5), 0.92)
        for k in range(na): M.face((ids[0][k], ids[0][(k + 1) % na], ap), 'hair', H.c)
    skip = lambda i, j: bare[j] or bare[(j + 1) % na]
    M.grid(ids, 'hair', H.c, skip=skip); _clear(H, M, 0.0035 if cover else 0.0008, range(n0, len(M.f)), far=cover, it=10 if cover else 6)          # (over an ear with room: its rim is thinner than the places tried)
    if hang and turn:                                              # the edge turned in to the skin
        low = [M.add(M.v[ids[-1][k]] + (H.c - M.v[ids[-1][k]]) / np.linalg.norm(H.c - M.v[ids[-1][k]]) * 0.011 + np.array([0, 0, 0.002]), 0.6) for k in range(na)]
        M.grid([ids[-1], low], 'hair', H.c, skip=lambda i, j: skip(i, j) or not (hang(COLS[j][1]) and hang(COLS[(j + 1) % na][1])))
    return [None if bare[k] else ids[-1][k] for k in range(na)]


def _tube(M, path, radii, m='hair', seg=6, flat=1.0, strand=0.0, twist=0):
    """a round strand along a path (a tail, a braid); closed at its end"""
    prev = None; path = [np.array(p, float) for p in path]
    for i, (p, r) in enumerate(zip(path, radii)):
        d = path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]; d /= np.linalg.norm(d); a = np.cross(d, [1.0, 0, 0]); a /= np.linalg.norm(a); b = np.cross(d, a)
        ring = [M.add(p + (a * math.cos(2 * math.pi * q / seg) * flat + b * math.sin(2 * math.pi * q / seg)) * r, 1.0 - strand * ((q + i * twist) % 2) - strand * 0.4 * abs(_n(i, q))) for q in range(seg)]
        if prev is not None:
            for q in range(seg): q1 = (q + 1) % seg; M.face((prev[q], prev[q1], ring[q1], ring[q]), m, (path[i - 1] + p) / 2)
        prev = ring
    tip = M.add(path[-1] + (path[-1] - path[-2]) * 0.3)
    for q in range(seg): M.face((prev[q], prev[(q + 1) % seg], tip), m, path[-1])


def _ball(M, c, r, m='hair', seg=8, sq=(1, 1, 1), strand=0.0):
    c = np.array(c, float); rings = []
    for j, pa in enumerate((35, 70, 110, 145)):
        a = math.radians(pa); rings.append([M.add(c + np.array([r * math.sin(a) * math.cos(2 * math.pi * q / seg) * sq[0], r * math.sin(a) * math.sin(2 * math.pi * q / seg) * sq[1], r * math.cos(a) * sq[2]]), 1.0 - strand * ((q + j) % 2)) for q in range(seg)])
    t = M.add(c + np.array([0, 0, r * sq[2]])); b = M.add(c - np.array([0, 0, r * sq[2]]))
    for q in range(seg): q1 = (q + 1) % seg; M.face((t, rings[0][q], rings[0][q1]), m, c); M.face((b, rings[-1][q], rings[-1][q1]), m, c)
    for i in range(3):
        for q in range(seg): q1 = (q + 1) % seg; M.face((rings[i][q], rings[i][q1], rings[i + 1][q1], rings[i + 1][q]), m, c)


def _back(H, x, z):
    """the skin furthest back at a height, x to the side: its y (what the hair down the back lies on)"""
    y = 9.0
    for B, off in ((H.BM, np.zeros(3)), (H.BF, H.df)):
        h = B.surf(None).ray_cast(Vector((x + off[0], H.c[1] - 0.45 + off[1], z + off[2])), Vector((0, 1, 0)), 0.45)
        if h[0] is not None: y = min(y, h[0].y - off[1])
    return y


def _under(H, th):
    """for the hair under a hat: a little over where the hat's rim crosses the head in the direction th, as degrees up from the skull's
    middle (the hair goes in under the hat: when it began below the rim there was a strip of bare skin between them)"""
    p = H.level(th, 0.007, 0.0); v = p - H.c; return math.degrees(math.atan2(v[2], math.hypot(v[0], v[1])))


def _fall(H, M, low):
    """long hair from the cap's edge down over the back to the shoulder blades, short at the sides where it meets the shoulders: first
    out over a collar (a ring round the neck), then down the back outside the jacket"""
    use = [k for k, (th, fr) in enumerate(COLS) if fr >= 70]; bot = [(70, 1.535), (88, 1.520), (112, 1.490), (127, 1.450), (144, 1.415), (162, 1.390), (180, 1.380)]; zc = H.j[2] - 0.022; G = [[low[k] for k in use]]
    def put(p, k, i): return M.add(p, 0.98 - 0.16 * (k % 2) - 0.02 * i - 0.05 * abs(_n(i + 31, k)))
    ring = {}
    for k in use: th, fr = COLS[k]; a = math.radians(-6 + (fr - 70) / 110.0 * 96); sg = 1.0 if M.v[low[k]][0] >= 0 else -1.0; ring[k] = np.array([sg * (0.100 + 0.010 * math.sin(max(0.0, a))) * math.cos(a) if fr < 180 else 0.0, -0.022 - 0.124 * math.sin(a), zc])
    for i, f in ((1, 0.45), (2, 1.0)): G.append([put(M.v[low[k]] * (1 - f) + ring[k] * f + np.array([0, 0.004 * (1 - f), 0]), k, i) for k in use])
    for i in (3, 4, 5):
        f = (i - 2) / 3.0; row = []
        for k in use:
            z = zc + (_interp_line(bot, COLS[k][1]) + 0.007 * _n(5, k) - zc) * f; x = ring[k][0] * (1 - 0.14 * f); y = min(ring[k][1], _back(H, x, z) - 0.042 * min(1.0, (zc - z) / 0.05)) if z < zc - 0.03 else ring[k][1]; row.append(put((x, y, z), k, i))
        G.append(row)
    n0 = len(M.f)
    M.grid(G, 'hair', lambda i, j: np.array([0.0, 0.02, M.v[G[i][j]][2]]), closed=False)
    _clear(H, M, 0.004, range(n0, len(M.f)), far=True, cut=lambda p: p[2] > H.c[2] - 0.085)


def hair(H, style, hat=False):
    M = Mesh(); top = None
    if hat:                                                          # under a hat: only what shows below the rim (the band at the sides and the back), and what hangs
        top = lambda fr: max(_under(H, 90 + fr), _under(H, 90 - fr))
    elif style == 'ring': top = lambda fr: _interp_line(LINE_BALD, fr) + 14.0 if fr > 66 else _interp_line(LINE, fr)      # bare on top and at the front: only the band
    low = style in ('mid', 'long', 'curl'); line = {'mid': LINE_MID, 'long': LINE_LONG, 'curl': LINE_CURL}.get(style, LINE)
    th_ = {'short': 0.007, 'side': 0.009, 'mid': 0.012, 'long': 0.012, 'pony': 0.007, 'braid': 0.007, 'bun': 0.007, 'curl': 0.015, 'ring': 0.006}[style]; bump = None; hang = (lambda fr: fr >= 70) if low else None
    if style == 'short' and not hat: bump = lambda th, ph, i, k: 0.0035 * max(0.0, math.cos(math.radians(th - 90))) * (1.0 if ph > 30 else 0.3)                       # a little longer at the front
    if style == 'side' and not hat: bump = lambda th, ph, i, k: 0.011 * max(0.0, math.cos(math.radians(th - 50))) * (1.0 if 30 < ph < 75 else 0.4)     # fuller over one side of the forehead: the fringe swept across
    if style == 'mid': bump = lambda th, ph, i, k: 0.007 * max(0.0, math.sin(math.radians(-ph * 2.2))) if ph < 0 else 0.0                                 # fuller over the ears and the nape
    if style == 'curl': bump = lambda th, ph, i, k: 0.0065 * _n(i, k) + (0.004 if ph < 20 and abs(((th - 90 + 180) % 360) - 180) > 66 else 0.0)
    edge = _cap(H, M, th_, line, rows=4 if (hat or style == 'ring') else 6, top=top, bump=bump, cover=low, hang=hang, turn=style != 'long', jag=2.5 if style == 'curl' else 1.5, strand=0.20 if style == 'curl' else 0.16)
    if style == 'long': _fall(H, M, edge)
    if style in ('pony', 'braid'):                                   # gathered at the back of the head and hanging free from there: it does not come back in to the neck
        p0 = H.on(270, 12 if not hat else -20, 0.004); n_ = 7 if style == 'pony' else 10; L = 0.185 if not hat else 0.150; path = [p0 + np.array([0, 0.012, 0.002]), p0 + np.array([0, -0.010, 0.004])]; rad = [0.011, 0.0115]
        for i in range(n_):
            f = i / (n_ - 1); z = p0[2] - 0.004 - L * f; r = (0.017 + 0.009 * math.sin(math.pi * min(1.0, f * 1.35 + 0.1)) - 0.004 * f) if style == 'pony' else 0.0165 - 0.0045 * f + (0.0012 if i % 2 else -0.0012)
            y = p0[1] - 0.030 - 0.012 * math.sin(math.pi * min(1.0, 0.15 + f)); y = min(y, _back(H, 0.0, z) - r - (0.030 if z < H.j[2] - 0.04 else 0.004)); path.append(np.array([0.003 * (1 if i % 2 else -1) if style == 'braid' else 0.0, y, z])); rad.append(r)
        _tube(M, path, rad, seg=7 if style == 'pony' else 6, flat=1.1, strand=0.22 if style == 'pony' else 0.34, twist=0 if style == 'pony' else 1)
    if style == 'bun':
        b = H.on(270, 26 if not hat else -22, 0.0); d = b - H.c; d /= np.linalg.norm(d); _ball(M, b + d * 0.019, 0.034, sq=(1.05, 0.92, 0.92), strand=0.2)
    return M.compact()


# ---------------- the beards (the man's) ----------------
def _face_grid(H, M, ths, ph, thick, nr=6, m='hair', strand=0.18):
    """a patch of beard on the face: a column for each of ths (degrees round, 90 the face's middle), rows at the heights ph(th) -> (low,
    high) seen from the mouth's own middle; thick(u, v) its depth. The outermost row and column lie in the skin, so the beard grows out
    of it with no edge of its own; the lines between the columns are the strands"""
    cb = np.array([0.0, H.c[1] - 0.012, H.eye[2] - 0.062]); na = len(ths) - 1
    def pt(th, p, off): d = _dir(th, p); return cb + d * (H.far(cb, d, both=False) + off)          # (the outermost: the first skin a ray meets here is the inside of the mouth)
    ids = []
    for i in range(nr + 1):
        row = []
        for k, th in enumerate(ths):
            lo, hi = ph(th); p = lo + (hi - lo) * i / nr; e = min(i, nr - i, k, na - k); t = thick(k / na, i / nr) if callable(thick) else thick
            row.append(M.add(pt(th, p + (1.3 * _n(i + 11, k) if e == 0 and 0 < k < na else 0.0), 0.0004 if e == 0 else 0.0014 + t * (0.75 if e == 1 else 1.0) * (1.0 + 0.16 * _n(i, k + 40))), 1.0 - strand * (k % 2) - 0.08 * abs(_n(i, k))))
        ids.append(row)
    n0 = len(M.f); M.grid(ids, m, cb, closed=False); _clear(H, M, 0.0005, range(n0, len(M.f)), c=cb, both=False, far=True, it=3, most=0.004); return ids


def _ths(*dth): return [90 - d for d in reversed(dth) if d] + [90 + d for d in dth]          # columns the same on both sides of the face's middle


def beard(H, kind):
    M = Mesh(); D = lambda th: abs(th - 90); LN = lambda *p: (lambda th: _interp_line(p, D(th)))
    def stache(w=17, t=0.006, droop=0.0):          # fullest a little out from the middle under the nose, thin at the ends
        lo, hi = LN((0, 1.2), (w * 0.5, 0.2), (w, -1.0 - droop)), LN((0, 5.6), (w * 0.35, 7.0), (w * 0.7, 5.0), (w, 1.2 - droop))
        _face_grid(H, M, _ths(0, w * 0.28, w * 0.55, w * 0.8, w), lambda th: (lo(th), hi(th)), lambda u, v: t * (0.55 + 0.45 * abs(math.sin(2 * math.pi * u))), nr=3)
    # the beard's upper edge: under the lower lip in the middle, up round the corners of the mouth to the moustache, and over the cheek
    # to the sideburn in front of the ear; its lower edge follows the jaw
    up = LN((0, -14), (8, -13), (13, -9), (17, -2), (22, 2), (34, 3), (48, 8), (62, 17), (72, 27), (79, 32))
    if kind == 'stache': stache(20, 0.006, 3.5)
    elif kind == 'goat':
        stache(16, 0.004, 3.0); hi = LN((0, -13), (8, -13), (13, -14), (19, -22)); lo = LN((0, -58), (10, -55), (15, -46), (19, -34))
        _face_grid(H, M, _ths(0, 5, 10, 15, 19), lambda th: (lo(th), hi(th)), lambda u, v: 0.0085 * (1.0 - 0.45 * v), nr=5)
    elif kind in ('short', 'full'):
        s = kind == 'short'; lo = LN((0, -50), (20, -47), (40, -38), (60, -25), (72, -10), (79, 6)) if s else LN((0, -58), (20, -56), (40, -46), (60, -32), (72, -16), (79, 2))
        t = (lambda u, v: 0.0022) if s else (lambda u, v: 0.0085 * (0.55 + 0.45 * math.sin(math.pi * u)) * (1.0 + 1.1 * (1 - v) ** 1.5 * math.sin(math.pi * u) ** 3))
        _face_grid(H, M, _ths(0, 7, 13, 17, 23, 32, 43, 54, 64, 72, 79), lambda th: (lo(th), up(th)), t); stache(19, 0.0026 if s else 0.0065, 2.0)
    elif kind == 'mutton':                                            # down in front of the ear and out along the jaw, rounded toward the chin
        hi = LN((24, -14), (30, -4), (43, 3), (54, 9), (64, 18), (72, 27), (79, 32)); lo = LN((24, -22), (30, -34), (43, -37), (54, -31), (64, -21), (72, -9), (79, 6))
        for sg in (1, -1): _face_grid(H, M, [90 + sg * d for d in (24, 30, 37, 46, 55, 64, 72, 79)], lambda th: (lo(th), hi(th)), lambda u, v: 0.0085 * (0.6 + 0.4 * math.sin(math.pi * u)), nr=5)
        stache(20, 0.0055, 2.5)
    return M.compact()


# ---------------- the hats ----------------
def _crown(H, M, levels, dome, apex, m, na=NA, shade=None):
    """a hat as rings: first levels [(dz, off, floor)] over the rim plane: the height over the rim, how far outside the skin, and the least
    distance from the axis (what gives a crown its own shape where the skull falls away under it); then dome [(f, off)] from the last of
    them (f 0) over the skull to its top (f 1), and apex outside the skin there. off and floor may go by the degrees from the face's
    middle. shade(ring, column) darkens (a seam, a band, the ribs of the knitting). Returns the rings (ids)."""
    val = lambda q, th: q(abs(((th - 90 + 180) % 360) - 180)) if callable(q) else q; T = [360.0 * k / na for k in range(na)]; n0 = len(M.f)
    G = [[H.level(th, dz, val(off, th), val(fl, th)) for th in T] for dz, off, fl in levels]
    for f, off in dome:
        row = []
        for th, p in zip(T, G[len(levels) - 1]):
            v = p - H.c; ph0 = math.degrees(math.atan2(v[2], math.hypot(v[0], v[1]))); d = _dir(math.degrees(math.atan2(v[1], v[0])), ph0 + (90 - ph0) * f); row.append(H.c + d * (H.r(H.c, d) + val(off, th)))
        G.append(row)
    ids = [[M.add(p, shade(i, k) if shade else 1.0) for k, p in enumerate(r)] for i, r in enumerate(G)]; cen = np.array([0.0, H.c[1], H.rim_z(H.c[1]) + 0.03]); M.grid(ids, m, cen)
    ap = M.add(H.c + np.array([0, 0, H.r(H.c, (0, 0, 1)) + apex]))
    for k in range(na): M.face((ids[-1][k], ids[-1][(k + 1) % na], ap), m, cen)
    _clear(H, M, 0.0035, range(n0, len(M.f)), cut=lambda p: p[2] > H.rim_z(p[1]) + 0.012); return ids


def _peak(H, M, ring, depth, drop, m, half=62, curve=0.010, n=8, thick=0.0035):
    """a cap's peak: from the hat's lowest ring over the brow, straight forward more than out to the sides, bent down toward its corners"""
    na = len(ring); up = []; un = []; oo = []; ou = []
    for q in range(n + 1):
        u = 2.0 * q / n - 1.0; th = 90 + u * half; k = th * na / 360.0; k0 = int(math.floor(k)); p = M.v[ring[k0 % na]] * (1 - k + k0) + M.v[ring[(k0 + 1) % na]] * (k - k0)
        r = np.array([p[0], p[1] - H.c[1], 0.0]); r /= np.linalg.norm(r); p = p - r * 0.003 + np.array([0, 0, 0.003]); d = r * 0.35 + np.array([0, 0.65, 0]); d /= np.linalg.norm(d); w = max(0.0, 1.0 - abs(u) ** 2.6) ** 0.55
        o = p + d * depth * w - np.array([0, 0, drop * w + curve * u * u]); up.append(M.add(p)); oo.append(M.add(o)); un.append(M.add(p - np.array([0, 0, thick * w]), 0.7)); ou.append(M.add(o - np.array([0, 0, thick * w]), 0.7))
    c = np.array([0.0, H.c[1], M.v[up[0]][2]])
    M.grid([up, oo], m, c - np.array([0, 0, 0.5]), closed=False); M.grid([un, ou], m, c + np.array([0, 0, 0.5]), closed=False); M.grid([oo, ou], m, c, closed=False)


def _brim(H, M, ring, depth, drop, m, thick=0.004):
    """a brim all the way round from the hat's lowest ring: depth(fr) out and drop(fr) down, fr the degrees from the face's middle"""
    na = len(ring); out = []; und = []
    for k in range(na):
        fr = abs(((360.0 * k / na - 90 + 180) % 360) - 180); p = M.v[ring[k]]; d = np.array([p[0], p[1] - H.c[1], 0.0]); d /= np.linalg.norm(d); q = p + d * depth(fr) - np.array([0, 0, drop(fr)]); out.append(M.add(q)); und.append(M.add(q - np.array([0, 0, thick]), 0.8))
    c = np.array([0.0, H.c[1], M.v[ring[0]][2]]); M.grid([ring, out], m, c - np.array([0, 0, 0.5])); M.grid([ring, und], m, c + np.array([0, 0, 0.5])); M.grid([out, und], m, c)


def hat(H, kind):
    M = Mesh(); front = lambda fr: max(0.0, math.cos(math.radians(fr)))
    if kind in ('beanie', 'hat_bobble'):                             # knitted, the edge folded up
        ids = _crown(H, M, [(0.002, 0.003, 0), (-0.007, 0.0125, 0), (0.012, 0.0185, 0), (0.030, 0.0165, 0), (0.033, 0.0095, 0)], [(0.30, 0.010), (0.60, 0.011), (0.84, 0.013)], 0.015, 'hat', shade=lambda i, k: (0.86 if k % 2 else 1.0) * (0.72 if i == 4 else 1.0))
        if kind == 'hat_bobble': _ball(M, H.c + np.array([0, 0, H.r(H.c, (0, 0, 1)) + 0.036]), 0.029, 'hat', strand=0.16)
    elif kind == 'skippercap':
        ids = _crown(H, M, [(0.003, 0.003, 0), (0.0, 0.011, 0), (0.032, 0.012, 0), (0.044, 0.022, 0.102), (0.070, 0.025, 0.105), (0.086, 0.014, 0.090)], [(0.55, 0.026)], 0.024, 'wool', shade=lambda i, k: 0.72 if i in (1, 2) else 1.0)
        _peak(H, M, ids[1], 0.052, 0.018, 'peak', curve=0.012)
    elif kind == 'hat_flat':                                         # full at the front, where it comes down on the peak
        ids = _crown(H, M, [(0.003, 0.003, 0), (0.0, 0.010, 0), (0.022, lambda fr: 0.013 + 0.010 * front(fr), 0), (0.046, lambda fr: 0.014 + 0.014 * front(fr), lambda fr: 0.092 + 0.012 * front(fr))], [(0.42, lambda fr: 0.014 + 0.008 * front(fr)), (0.76, 0.013)], 0.013, 'hat', shade=lambda i, k: 0.82 if i == 1 else 1.0)
        _peak(H, M, ids[1], 0.046, 0.014, 'hat', curve=0.008)
    elif kind == 'hat_ball':
        ids = _crown(H, M, [(0.003, 0.003, 0), (0.0, 0.0095, 0), (0.022, 0.0105, 0)], [(0.30, lambda fr: 0.010 + 0.008 * front(fr)), (0.60, lambda fr: 0.010 + 0.004 * front(fr)), (0.84, 0.0095)], 0.0095, 'hat', shade=lambda i, k: 0.86 if k % 4 == 2 else 1.0)          # (the panels' seams)
        _peak(H, M, ids[1], 0.072, 0.016, 'hat', curve=0.016)
    elif kind == 'hat_bucket':                                       # a sou'wester: the brim short at the front, long and low at the back
        ids = _crown(H, M, [(0.0, 0.0115, 0), (0.030, 0.013, 0)], [(0.32, 0.013), (0.62, 0.012), (0.85, 0.012)], 0.012, 'hat', shade=lambda i, k: 0.84 if k % 4 == 2 else 1.0)
        _brim(H, M, ids[0], lambda fr: 0.040 + 0.058 * (fr / 180.0) ** 1.5, lambda fr: 0.012 + 0.052 * (fr / 180.0) ** 1.5, 'hat')
    elif kind == 'hardhat':
        ids = _crown(H, M, [(0.004, 0.024, 0), (0.030, 0.024, 0.098)], [(0.32, 0.024), (0.62, 0.023), (0.85, 0.022)], 0.022, 'helmet', na=20)
        _brim(H, M, ids[0], lambda fr: 0.010 + 0.036 * front(fr) ** 2, lambda fr: 0.004 + 0.006 * front(fr), 'helmet')
        path = []; rad = []                                          # the ridge over the top, sunk into the shell at both ends
        for th, ph in ((90, 34), (90, 48), (90, 70), (270, 88), (270, 66), (270, 46), (270, 32)): d = _dir(th, ph); path.append(H.c + d * (H.r(H.c, d) + (0.021 if ph < 40 else 0.0245))); rad.append(0.009 if ph < 40 else 0.015)
        _tube(M, path, rad, 'helmet', seg=6, flat=0.5)
    return M.compact()


HAIRS = ['short', 'side', 'mid', 'long', 'pony', 'braid', 'bun', 'curl']
BEARDS = ['stache', 'goat', 'short', 'full', 'mutton']
HATS = ['hardhat', 'beanie', 'skippercap', 'hat_bobble', 'hat_flat', 'hat_ball', 'hat_bucket']


def build_all(BM, BF):
    """{name: Mesh} for every part on the head"""
    H = Head(BM, BF); out = {}
    for s in HAIRS: out['hair_' + s] = hair(H, s); out['hair_%s_h' % s] = hair(H, s, hat=True)
    out['hair_ring'] = hair(H, 'ring')
    for b in BEARDS: out['b_' + b] = beard(H, b)
    for h in HATS: out[h] = hat(H, h)
    return out
