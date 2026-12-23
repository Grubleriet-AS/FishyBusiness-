"""The wrasse pot (leppefiskteine, 23.12.2026), built in Blender after three pictures Jonas sent of one for sale (the pictures are not in
the repo, only the measures; no maker's name anywhere). Until then the game drew the wrasse pots as the king crab pot made smaller.

    lep         the pot without its door, drawn close (over the rail, on the deck by it): a square frame about 80 × 40 × 28 cm, 4.7 kg, of
                bars wound all the way round with thick black rope that also holds the netting (the knobs), 11 mm knotless black netting
                on every side. Two frames across it make three rooms: the catch room (46 % of the length), the middle one and the end one
                (26 %). A square funnel with a slit (splittkalv) leads from the first frame into the catch room; a round entrance, a black
                ring 60 mm across on a net funnel held by thin cords, from the back into the middle room, and one more from the far end.
                A bar along the middle of the top and the bottom.
    lepdor      its door: the front of the first two rooms, hinged along the bottom; near the hinge two black plates with the escape
                openings (J-201-2026 § 19: at least 12 × 70 mm, three from the innermost room and two from the next). From the hinge, shut.
    lepagn      the bait bag, black netting with its green cord, from the cord's end (in the pot it hangs in the middle room)
    lepett      the whole pot, door shut, with few faces: one on deck, or going down in the sea
    gronngylt, bergnebb, berggylt
                the three wrasses of the fishery, each 1 m long with the head forward (-z in the game), as tools/fish/fisk.py builds the
                other fish: the game scales them (a grønngylt of 14 cm, a bergnebb of 13, a berggylt of 25)

Chosen here (not on the pictures): the netting drawn as twines 36 mm apart (its 11 mm cannot be drawn and would only flicker), 4 to a stack (the game puts the stack
together from the light ones, view3d/10-gear.js).

    pip install bpy==4.5.4   (Python 3.11)
    python3.11 tools/gear/lepteine.py          -> src/data/gear-lepteine.b64, renders in tools/gear/out/
    python3.11 tools/gear/lepteine.py fast     -> without the renders

Frames. Here in Blender: x along the pot (the catch room at -x), y forward (away from the door), z up, from the middle of its bottom.
The game's: x right, y up, z aft; to_game(p) = (x, z, -y): so the door faces +z."""
import os, sys, math, base64
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'boats')); sys.path.insert(0, os.path.join(ROOT, 'tools', 'fish'))
import bpy, bmesh
from bpyutil import *
import fittings as F
import fisk

OUT = os.path.join(HERE, 'out')
def to_game(p): return (p[0], p[2], -p[1])
def to_game_n(n): return (n[0], n[2], -n[1])
def g(p): return [round(v, 4) for v in to_game(p)]

L, W, H = 0.80, 0.40, 0.28               # length, width, height
X0, X1, Y0, Y1 = -L / 2, L / 2, -W / 2, W / 2
D1, D2 = X0 + 0.46 * L, X0 + 0.74 * L    # the two frames across
R = 0.0085                               # a wound bar's radius (the steel and the rope round it)
STACK = 4

C = {}
def colours():
    w = lambda n, rgb, gl=0.2, metal=0.0: C.__setitem__(n, mat('lep_' + n, rgb, gl, metal=metal))
    w('rope', (0.062, 0.062, 0.068), 0.16); w('rope2', (0.13, 0.13, 0.14), 0.16); w('net', (0.10, 0.105, 0.115), 0.12); w('net2', (0.075, 0.08, 0.09), 0.12)
    w('ring', (0.05, 0.05, 0.055), 0.5); w('plate', (0.045, 0.045, 0.05), 0.45); w('slot', (0.62, 0.64, 0.64), 0.1); w('cord', (0.06, 0.06, 0.065), 0.15)
    w('green', (0.10, 0.62, 0.50), 0.3); w('bag', (0.085, 0.085, 0.095), 0.12); w('bait', (0.62, 0.36, 0.22), 0.35)

def wound(A, a, b, r=R, pitch=0.026, seg=4):
    """a bar wound with thick rope: a knob every pitch"""
    a, b = V(a), V(b); s, u, d = frame_of(b - a); n = max(2, int(round((b - a).length / pitch)))
    rings = []
    for i in range(2 * n + 1):
        rr = r * (1.28 if i % 2 else 0.86); c = a + (b - a) * (i / (2 * n)); t0 = 0.55 * i
        rings.append((c, [A.v(c + (s * math.cos(t) + u * math.sin(t)) * rr) for t in [2 * math.pi * k / seg + (math.pi / seg if i % 2 else 0) for k in range(seg)]]))
    for i in range(2 * n):
        (c0, r0), (c1, r1) = rings[i], rings[i + 1]; m = C['rope'] if i % 2 else C['rope2']
        for k in range(seg):
            j = (k + 1) % seg; A.f([r0[k], r0[j], r1[j], r1[k]], m, (r0[k].co + r1[j].co) / 2 - (c0 + c1) / 2)

def plain(A, a, b, r=R, seg=3): acyl(A, a, b, r * 1.12, lambda z: C['rope'], seg=seg, cap=False)

def strip(A, P, Q, w, m, nrm):
    P, Q, n = V(P), V(Q), V(nrm).normalized(); s = (Q - P).cross(n).normalized() * (w / 2)
    A.poly([P - s, Q - s, Q + s, P + s], m, n)

def panel(A, o, u, v, lu, lv, nrm, gap=0.036, w=0.0034, m=None, hole=None):
    """diamond netting over the rectangle from o along the unit vectors u and v, lu by lv: two families of twines on the slant, clipped
    at the edges; hole((pu, pv)) true cuts the twines away there"""
    o, u, v = V(o), V(u), V(v); m = m or C['net']
    for fam in (1, -1):
        k0 = -lv if fam > 0 else 0.0; k = k0 + gap * 0.5
        while k < (lu if fam > 0 else lu + lv):
            # the twine: pu = k + t (fam 1) or k - t (fam -1), pv = t
            t0, t1 = (max(0.0, -k), min(lv, lu - k)) if fam > 0 else (max(0.0, k - lu), min(lv, k))
            if t1 - t0 > gap * 0.2:
                at = lambda t: (k + fam * t, t); P = lambda t: o + u * at(t)[0] + v * at(t)[1]
                if hole:
                    n = 14; run = None
                    for i in range(n + 1):
                        t = t0 + (t1 - t0) * i / n; cut = hole(at(t))
                        if not cut and run is None: run = t
                        if (cut or i == n) and run is not None:
                            if t - run > 1e-4: strip(A, P(run), P(t), w, m, nrm)
                            run = None
                else: strip(A, P(t0), P(t1), w, m, nrm)
            k += gap

def bars(fine):
    """the frame's bars: the box, the two frames across, the bar along the middle of the top and the bottom"""
    B = []
    for y in (Y0, Y1):
        for z in (0, H): B.append(((X0, y, z), (X1, y, z), 1))
    for x in (X0, D1, D2, X1):
        for z in (0, H): B.append(((x, Y0, z), (x, Y1, z), 1))
        for y in (Y0, Y1): B.append(((x, y, 0), (x, y, H), 1))
    for z in (0, H): B.append(((X0, 0, z), (X1, 0, z), 0))
    return B

def funnel(A, rim, ring, n_long, bands, m):
    """the netting of an entrance from the points of its rim to those of its inner ring"""
    n = len(rim)
    for k in range(0, n, max(1, n // n_long)):
        P, Q = V(rim[k]), V(ring[k]); cc = sum((V(p) for p in ring), V()) / n; strip(A, P, Q, 0.0036, m, P - cc)
        j = (k + max(1, n // n_long)) % n; strip(A, P, ring[j], 0.0030, m, P - cc)
    for b in bands:
        pts = [V(rim[k]) * (1 - b) + V(ring[k]) * b for k in range(n)]
        for k in range(n): strip(A, pts[k], pts[(k + 1) % n], 0.0036, m, pts[k] - sum(pts, V()) / n)

def rect_pts(x, y0, y1, z0, z1, n):
    """n points round a rectangle across the pot at x, evenly by the angle from its middle"""
    cy, cz, hy, hz = (y0 + y1) / 2, (z0 + z1) / 2, (y1 - y0) / 2, (z1 - z0) / 2; out = []
    for k in range(n):
        a = 2 * math.pi * k / n; c, s = math.cos(a), math.sin(a); q = 1 / max(abs(c) / hy, abs(s) / hz); out.append((x, cy + c * q, cz + s * q))
    return out

RZ = 0.150                               # the round entrances' height
RB = (0.10, Y1 - 0.135, RZ)              # the middle of the back entrance's ring, in the middle room
RE = (X1 - 0.150, 0.0, RZ)               # the end entrance's
SL = (D1 - 0.165, 0.0, 0.15)             # the slit's middle, in the catch room

def inside(A, fine):
    """the entrances: the slit funnel into the catch room, the two round ones, and their cords"""
    n = 20 if fine else 10; m = C['net2']
    rim = rect_pts(D1, Y0 + 0.02, Y1 - 0.02, 0.02, H - 0.02, n)
    slit = [(SL[0], SL[1] + 0.055 * math.cos(2 * math.pi * k / n), SL[2] + 0.018 * math.sin(2 * math.pi * k / n) + (0.05 * math.sin(2 * math.pi * k / n))) for k in range(n)]
    funnel(A, rim, slit, n, (0.0, 0.22, 0.45, 0.7, 1.0) if fine else (0.35, 1.0), m)
    # the back's round entrance: from the netting of the back in to its ring; the end's the same way
    for c, back in ((RB, True), (RE, False)):
        ax = (0, 1, 0) if back else (1, 0, 0); rr = 0.030
        P = lambda a, r, d: (c[0] + r * math.cos(a), d, c[2] + r * math.sin(a)) if back else (d, c[1] + r * math.cos(a), c[2] + r * math.sin(a))
        rim2 = [P(2 * math.pi * k / n, 0.105, Y1 if back else X1) for k in range(n)]; rn = [P(2 * math.pi * k / n, rr + 0.004, c[1] if back else c[0]) for k in range(n)]
        funnel(A, rim2, rn, n, (0.0, 0.3, 0.62) if fine else (0.0,), m)
        F.atorus(A, c, ax, rr + 0.004, 0.0058, lambda a: C['ring'], seg=20 if fine else 8, rseg=6 if fine else 3)
        if fine:
            to = [(c[0] + 0.09, Y0 + 0.01, 0.20), (c[0] - 0.05, Y0 + 0.01, 0.10)] if back else [(D2, Y1 - 0.02, 0.21), (D2, Y0 + 0.02, 0.21), (D2, 0.0, 0.01)]
            for q in to: acyl(A, (c[0], c[1], c[2] + 0.02), q, 0.0022, lambda z: C['cord'], seg=3, cap=False)
    if fine:
        for q in ((X0, Y0 + 0.02, H - 0.01), (X0, Y1 - 0.02, H - 0.01), (X0 + 0.03, Y0 + 0.03, 0.01), (X0 + 0.03, Y1 - 0.03, 0.01)): acyl(A, (SL[0], SL[1], SL[2]), q, 0.0020, lambda z: C['cord'], seg=3, cap=False)

def body():
    A = Acc('lep_b')     # (the bars in a mesh of their own, their knobs shaded smooth: a quarter of the corners in the file)
    for a, b, main in bars(True): wound(A, a, b, R if main else R * 0.85, 0.021 if main else 0.030)
    # the weight that balances the door: a second bar along the back's bottom edge
    wound(A, (X0 + 0.12, Y1 - 0.022, 0.004), (X1 - 0.12, Y1 - 0.022, 0.004), R * 0.8, 0.030)
    Bs = A.done(120); A = Acc('lep')
    for z, nz in ((0, -1), (H, 1)): panel(A, (X0, Y0, z), (1, 0, 0), (0, 1, 0), L, W, (0, 0, nz))
    panel(A, (X0, Y1, 0), (1, 0, 0), (0, 0, 1), L, H, (0, 1, 0), hole=lambda q: math.hypot(q[0] + X0 - RB[0], q[1] - RB[2]) < 0.105)
    panel(A, (D2, Y0, 0), (1, 0, 0), (0, 0, 1), X1 - D2, H, (0, -1, 0))
    panel(A, (X0, Y0, 0), (0, 1, 0), (0, 0, 1), W, H, (-1, 0, 0))
    panel(A, (X1, Y0, 0), (0, 1, 0), (0, 0, 1), W, H, (1, 0, 0), hole=lambda q: math.hypot(q[0] + Y0 - RE[1], q[1] - RE[2]) < 0.105)
    inside(A, True)
    return join([A.done(60), Bs], 'lep')

DL_ = D2 - X0                            # the door's length
def door():
    """the door from its hinge (the middle of the pot's bottom front edge along x as the pot: x is the pot's x), shut: standing up"""
    A = Acc('lepdor_b'); e = 0.010
    for a, b in (((X0 + e, 0, 0.012), (D2 - e, 0, 0.012)), ((X0 + e, 0, H - 0.012), (D2 - e, 0, H - 0.012)), ((X0 + e, 0, 0.012), (X0 + e, 0, H - 0.012)), ((D1, 0, 0.012), (D1, 0, H - 0.012)), ((D2 - e, 0, 0.012), (D2 - e, 0, H - 0.012))):
        wound(A, a, b, R * 0.9, 0.021)
    Bs = A.done(120); A = Acc('lepdor')
    PL = ((D1 - 0.075, 0.115, 3), (D1 + 0.070, 0.100, 2)); pz = 0.080
    panel(A, (X0 + e, 0, 0.012), (1, 0, 0), (0, 0, 1), DL_ - 2 * e, H - 0.024, (0, -1, 0), hole=lambda q: any(abs(q[0] + X0 + e - x) < w / 2 - 0.004 and abs(q[1] + 0.012 - pz) < 0.043 for x, w, _ in PL))
    for x, w, n in PL:
        # the plate with its openings: its frame and the bars between them (see-through openings, 14 × 72 mm), a lighter edge that catches the light
        zs, hz = pz, 0.045; sw = 0.014; gaps = [x + (k - (n - 1) / 2) * 0.030 for k in range(n)]
        xs = [x - w / 2] + [v for c in gaps for v in (c - sw / 2, c + sw / 2)] + [x + w / 2]
        for k in range(0, len(xs), 2): abox(A, xs[k], xs[k + 1], -0.004, 0.004, zs - hz, zs + hz, C['plate'])
        for c in gaps:
            for s in (1, -1): abox(A, c - sw / 2, c + sw / 2, -0.004, 0.004, min(zs + s * hz, zs + s * 0.036), max(zs + s * hz, zs + s * 0.036), C['plate'])
            for s in (1, -1): abox(A, c + s * sw / 2 - 0.0012, c + s * sw / 2 + 0.0012, -0.0052, 0.0052, zs - 0.036, zs + 0.036, C['slot'])
    return join([A.done(40), Bs], 'lepdor')

def bag():
    """the bait bag hanging from its cord's end: the cord, the knot, the black netting with the crushed crab in it"""
    A = Acc('lepagn'); n = 8
    F.pipe(A, [(0, 0, 0), (0.006, 0, -0.02), (0, 0, -0.045)], 0.0028, C['green'], 4)
    prof = [(-0.045, 0.006, 0.006), (-0.055, 0.020, 0.012), (-0.080, 0.034, 0.022), (-0.120, 0.040, 0.028), (-0.150, 0.036, 0.024), (-0.165, 0.030, 0.006)]
    rings = [[(a * math.cos(2 * math.pi * k / n), b * math.sin(2 * math.pi * k / n), z) for k in range(n)] for z, a, b in prof]
    F.loft(A, rings, lambda i: C['bait'] if i in (2, 3) else C['bag'], cap0=False, cap1=True)
    for k in range(n):
        for i in range(len(rings) - 1):
            P, Q = V(rings[i][k]), V(rings[i + 1][(k + 1) % n]); nm = V((P.x + Q.x, (P.y + Q.y) * 1.5, 0)); d = nm.normalized() * 0.002
            strip(A, P + d, Q + d, 0.003, C['bag'], nm); P, Q = V(rings[i][(k + 1) % n]), V(rings[i + 1][k]); strip(A, P + d, Q + d, 0.003, C['bag'], nm)
    return A.done(40)

def light():
    """the whole pot with few faces (its bars plain, the netting's twines further apart)"""
    B = Acc('lepett')
    for a, b, main in bars(False): plain(B, a, b, R if main else R * 0.8)
    kw = dict(gap=0.058, w=0.0052)
    panel(B, (X0, Y0, H), (1, 0, 0), (0, 1, 0), L, W, (0, 0, 1), **kw)
    for y, s in ((Y0, -1), (Y1, 1)): panel(B, (X0, y, 0), (1, 0, 0), (0, 0, 1), L, H, (0, s, 0), **kw)
    for x, s in ((X0, -1), (X1, 1)): panel(B, (x, Y0, 0), (0, 1, 0), (0, 0, 1), W, H, (s, 0, 0), **kw)
    inside(B, False)
    # the escape openings' plates on the door
    for x, w in ((D1 - 0.075, 0.115), (D1 + 0.070, 0.100)): B.poly([(x - w / 2, Y0 - 0.004, 0.035), (x + w / 2, Y0 - 0.004, 0.035), (x + w / 2, Y0 - 0.004, 0.125), (x - w / 2, Y0 - 0.004, 0.125)], C['plate'], (0, -1, 0))
    return B.done(130)

# ---------- the wrasses (the tables as tools/fish/fisk.py's): deep, a little flattened bodies, one long dorsal fin with a spiny front part,
# a rounded tail, a small mouth with thick lips. The colours: grønngylt greenish brown and mottled, bergnebb orange-brown, berggylt
# greenish or reddish brown with pale spots ----------
def wrasse(depth, wide, col, spots, eye=0.018):
    k, q = depth / 0.150, wide / 0.062
    return dict(tp=0.84, belly=0.95, ex=0.9,
        w=[(t, v * q) for t, v in ((0, 0.0), (0.02, 0.016), (0.07, 0.036), (0.15, 0.054), (0.30, 0.062), (0.48, 0.056), (0.64, 0.040), (0.77, 0.024), (0.84, 0.014))],
        h=[(t, v * k) for t, v in ((0, 0.0), (0.02, 0.024), (0.07, 0.066), (0.15, 0.112), (0.30, 0.150), (0.48, 0.142), (0.64, 0.106), (0.77, 0.066), (0.84, 0.054))],
        zc=[(0, -0.014), (0.07, -0.004), (0.30, 0.0), (0.84, 0.004)], col=col, spots=spots, lat=[(0.2, 0.42), (0.55, 0.36), (0.72, 0.10), (0.84, 0.0)], bands=(-0.35, 0.6),
        dors=[(0.24, 0.62, 0.062, 1.0, 'spiny'), (0.62, 0.80, 0.075, 0.9)], anal=[(0.56, 0.79, 0.070, 0.9)],
        tail=('round', 0.085), pect=(0.22, 0.12, 0.06), pelv=(0.23, 0.09), eye=(0.085, eye, 0.55), barbel=0.0, mouth=(0.045, -0.2))
WRASSE = {
  'gronngylt': wrasse(0.160, 0.062, dict(back=(0.27, 0.27, 0.13), side=(0.44, 0.46, 0.24), belly=(0.68, 0.70, 0.50), fin=(0.36, 0.36, 0.20), line=(0.33, 0.36, 0.20), spot=(0.42, 0.24, 0.14), spot2=(0.24, 0.42, 0.36), iris=(0.72, 0.52, 0.24)), 0.45),
  'bergnebb': wrasse(0.128, 0.056, dict(back=(0.46, 0.26, 0.13), side=(0.66, 0.42, 0.24), belly=(0.88, 0.74, 0.56), fin=(0.68, 0.40, 0.22), line=(0.52, 0.32, 0.18), spot=(0.52, 0.30, 0.16), spot2=(0.74, 0.52, 0.32), iris=(0.80, 0.42, 0.20)), 0.18),
  'berggylt': wrasse(0.150, 0.072, dict(back=(0.24, 0.24, 0.13), side=(0.38, 0.33, 0.18), belly=(0.62, 0.56, 0.40), fin=(0.34, 0.30, 0.18), line=(0.30, 0.27, 0.15), spot=(0.70, 0.66, 0.48), spot2=(0.26, 0.24, 0.14), iris=(0.74, 0.46, 0.22)), 0.40, 0.015),
}

def main():
    os.makedirs(OUT, exist_ok=True)
    reset(); colours()
    Bo, Do, Ba = body(), door(), bag()
    Li = light()
    fisk.SPEC.update(WRASSE); fish = []
    for sp in WRASSE:     # (small fish: a third of the faces the larger species have)
        o = fisk.build_fish(sp); d = o.modifiers.new('d', 'DECIMATE'); d.ratio = 0.34; apply_all(o); fish.append((sp, o))
    parts = [(nm, mesh_arrays(o, to_game, to_game_n, ao=False), 1.0) for nm, o in [('lep', Bo), ('lepdor', Do), ('lepagn', Ba), ('lepett', Li)] + fish]
    ex = {'frame': 'kystfiske wrasse pot: x along it (the catch room at -x), y up, z out through the door; from the middle of its bottom; the door from its hinge, turning about x; the bait bag from its cord; the fish 1 m long, head at -z',
          'half': [L / 2, W / 2], 'h': H, 'pitch': H + 0.012, 'stack': STACK, 'hinge': g((0, Y0, 0.0)), 'bag': g((D1 + 0.06, -0.06, H - 0.02)), 'catch': g(((X0 + D1) / 2 - 0.06, 0, 0.03)), 'kg': 4.7,
          'fish': {'gronngylt': 0.14, 'bergnebb': 0.13, 'berggylt': 0.25}}
    glb = os.path.join(OUT, 'gear-lepteine.glb'); n = write_glb(glb, parts, ex)
    if 'dry' not in sys.argv: open(os.path.join(ROOT, 'src', 'data', 'gear-lepteine.b64'), 'w').write(base64.b64encode(open(glb, 'rb').read()).decode())
    print('wrasse pot GLB %.1f KB, %s' % (n / 1024, ', '.join('%s %d' % (p[0], len(p[1]['idx']) // 3) for p in parts)))
    if 'fast' in sys.argv: return
    # renders: the pot as on the first picture (the door down, the bag beside it), the light one and a stack, the fish
    Do.location = (0, Y0, 0); Do.rotation_euler = (math.radians(88), 0, 0); Ba.location = (0.62, Y0 + 0.02, 0.03); Ba.rotation_euler = (0, math.radians(-80), 0)
    Li.location = (0.2, 1.3, 0)
    for k, (sp, o) in enumerate(fish): s = ex['fish'][sp]; o.scale = (s, s, s); o.rotation_euler = (0, 0, math.radians(90)); o.location = (-0.9 + 0.22 * k, -0.9, 0.06)
    setup_render(1500, 900, samples=24, sky=False)
    camera((-0.62, -1.62, 0.82), (0.10, -0.04, 0.08), lens=50); render(os.path.join(OUT, 'lep_1.png'))
    camera((-1.2, -2.6, 1.5), (0.2, 0.4, 0.15), lens=42); render(os.path.join(OUT, 'lep_2.png'))
    camera((-0.68, -1.9, 0.35), (-0.68, -0.9, 0.06), lens=60); render(os.path.join(OUT, 'lep_fisk.png'))

if __name__ == '__main__':
    main()
