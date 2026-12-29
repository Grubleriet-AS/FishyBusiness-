"""The three shipyards (steg 326, 29.12.2026, docs/planer/bygg-2.md B5; Jonas: «alle opp til 21m. Da må det gjøres mer intuitivt hva som er
småbåtverft og hva som er storbåtverft»). Made after aerial photographs of yards along the coast (Grøtvågen, Kyrksæterøra and others):

    v  småbåtverft, the old boatbuilder   a white house of two floors with its gable to the sea, a grey shed under rusty iron, two slips with timber
                                          ways running into the sea and a boat on its cradle, a hull in frame between shores, planks in stacks, a
                                          derrick in its stays, a timber pile quay
    w  småbåtverft, the new one           a steel hall with a door for a wheelhouse, a blue boat hoist on four wheels over its dock, plastic boats on
                                          stands with their red and blue bottoms, a washing place, containers, a quay of sheet piling
    y  storbåtverft                       a hall for ship's sections, a ship of 34 m on blocks in scaffolding, a tower crane, offices, sections in
                                          primer, plates in racks, the ship lift with its row of winch houses, 120 m of quay

The small yards' quay is UNIT_V in core/01-world.js, the big one's UNIT_Y; the berths, the pump, the ship lift with its platforms and cables
stand where the game has them. The slip and the dock are cut into the block, which is land to the simulation: the boat goes there only on the
screen, while she has a job on the hull (view3d/07-harbour-unit.js liftStep).

    python3.11 tools/harbour/verft.py <v|w|y>              -> src/data/harbour-unit-<look>.b64, renders in tools/harbour/out/
    python3.11 tools/harbour/verft.py <look> se [shot ...] -> only the renders to look at (SAMPLES=8 for quick ones)

Frame here: x along the quay face (y = 0, the middle x = 0), y inland, z up from mean sea level; the game's is x, z, -y."""
import sys
import mottak as M
from mottak import *
from mathutils import Matrix

LOOK = next((a for a in sys.argv[1:] if a in ('v', 'w', 'y')), 'v'); STOR = LOOK == 'y'
Q = M.Q; C = M.C; m = M.m
LOOKS = {'v': dict(name='Småbåtverft med slipp, båtbyggeri og diesel', door=(3.4, 3.6), crane=(0.16, 0.30, 0.48), truck=(0.90, 0.62, 0.10), tank=(0.62, 0.64, 0.60), band=(0.60, 0.13, 0.10), trim=(0.88, 0.88, 0.84), dcol=(0.86, 0.86, 0.82)),
         'w': dict(name='Småbåtverft med båtløfter, verkstedhall og diesel', door=(7.0, 6.8), crane=(0.10, 0.27, 0.50), truck=(0.86, 0.36, 0.07), tank=(0.86, 0.87, 0.86), band=(0.10, 0.27, 0.50), trim=(0.12, 0.14, 0.16), dcol=(0.86, 0.87, 0.88)),
         'y': dict(name='Storbåtverft med skipsløft, tårnkran, stor kai og diesel', door=(12.0, 11.0), crane=(0.90, 0.62, 0.08), truck=(0.94, 0.68, 0.10), tank=(0.90, 0.91, 0.90), band=(0.09, 0.20, 0.36), trim=(0.12, 0.14, 0.16), dcol=(0.80, 0.82, 0.84))}
L = LOOKS[LOOK]; M.LOOK = LOOK; M.L = L; FILE = 'harbour-unit-' + LOOK
# the block (core/01-world.js UNIT_V and UNIT_Y), the berths, the diesel
E, B, BOT = (60.4, 34.4, -14.0) if STOR else (34.0, 34.0, -9.0); HL, DEPTH = E - 0.4, B - 0.4
MAIN, BUNK = ((-20.0, 90.0), (30.0, 40.0)) if STOR else ((-1.5, 24.0), (21.0, 24.0))
K.PUMP = (BUNK[0] + 1.0, 1.7); K.TANK = (BUNK[0] + 3.0, 22.0) if STOR else (24.6, 28.6)
# the big yard's ship lift: the winch houses on the kerb (clear of the lamp posts and the ladders); its platforms, smallest first: [name, length, width
# from the inner edge's line] (the game takes the smallest with the boat's length + 3 m and her beam + 1.2 m, and scales it a little to fit); the
# platform's inner edge out from the face, the keel blocks' height over its deck, where the cables hang from, the deck at its top
WINCH = [-58.0 + 6.0 * k for k in range(14)]
CLASSES = [['yard_lift_a', 14.0, 6.4], ['yard_lift_b', 26.0, 9.6], ['yard_lift_c', 56.0, 14.0], ['yard_lift_d', 90.0, 21.0]]
EDGE, BLOCK, CABLE_Y, CABLE_Z, LDECK = 0.22, 0.55, 0.33, Q + 0.40, Q - 0.03
SONE = (-32.5, -17.0)                                              # the slips' or the dock's place, cut into the block
SLX, SLB, SLY = -21.5, 4.4, 31.0                                   # the slip: its middle, half its width, where its head is
SLOPE = 0.118; slz = lambda y: Q - SLOPE * (SLY - y)               # the rails' height
HX, HB, HY = -24.75, 4.0, 23.0                                     # the hoist's dock: its middle, half its width, how far in it goes
LADD = (-37.0, -7.0) if STOR else (-15.4, 5.5, 13.2)
BOLL = [-E + 3.9 + 7 * k for k in range(17)] if STOR else [-12.5 + 7 * k for k in range(7)]
TONE = lambda f: (f, f * 0.995, f * 0.98)
def ut(A, tint=None, angle=35): M.S.ut(A, tint, angle)
def utM(A, X, tint=None, angle=35):
    """what was built in its own frame, set in its place by the matrix X"""
    n = len(M.S.o); M.S.ut(A, tint, angle)
    for o in M.S.o[n:]: o.data.transform(X); o.data.update()
def sted(x, y, z, a=0.0, pitch=0.0): return Matrix.Translation((x, y, z)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(-pitch, 4, 'Y')


# ---------- boats ashore ----------
def skrog(A, L_, Bm, D, T, mt, n=16, bul=0.5, hekk=0.72, keel=0.3, rake=0.16, sheer=(0.35, 0.10), full=3.0, dekk=None, sk=None, rust=False):
    """a hull in its own frame: x from the stern (-L/2) to the stem, z from the keel's foot. Bm its beam, D the depth at its middle, T where the
    bottom paint ends; hekk how wide the transom is (of the beam; 0.06 a pointed stern). mt = (bottom, stripe, side, rail)"""
    mb, mst, ms, mr = mt; X = [0.5 - 0.5 * math.cos(math.pi * k / n) if k > n / 2 else 0.5 * (2 * k / n) for k in range(n + 1)]; R = []
    def st(t):
        a = smooth(min(1.0, t / 0.42)); b = Bm / 2 * (hekk + (1 - hekk) * a if t < 0.42 else max(0.0, 1 - max(0.0, (t - 0.46) / 0.54) ** 2.5) ** 0.72)
        zk = keel + (max(0.0, (t - 0.80) / 0.20) ** 2.2) * D * 0.40 + (max(0.0, (0.26 - t) / 0.26) ** 1.4) * T * (0.55 if hekk > 0.3 else 0.35)
        zs = D + sheer[0] * D * max(0.0, (t - 0.45) / 0.55) ** 2 + sheer[1] * D * max(0.0, (0.4 - t) / 0.4) ** 2; pe = full + (1.15 - full) * smooth(max(0.0, (t - 0.55) / 0.45)) if t > 0.4 else full - (full - 1.9) * (1 - a); return b, zk, zs, pe
    for t in X:
        b, zk, zs, pe = st(t); zz = [zk + (max(zk + 0.02, T) - zk) * q for q in (0.0, 0.18, 0.42, 0.7, 1.0)]; tp = max(zk + 0.03, T); s2 = min(tp + 0.10 * D / 2.0, zs - 0.05); zz += [s2] + [s2 + (zs - s2) * q for q in (0.33, 0.66, 1.0)]
        pt = []
        for z in zz:
            u = max(0.0, min(1.0, (z - zk) / (zs - zk))); y = max(0.055, b * (1 - (1 - u) ** pe) ** 0.82); w = smooth(max(0.0, (t - 0.6) / 0.4)); x = -L_ / 2 + L_ * t * (1 - rake * 0.55) + rake * 0.55 * L_ * w * (z / (D * (1 + sheer[0]))) ** 0.8 * (t if t > 0.6 else 0); pt.append((x, y, z))
        R.append(pt)
    N = len(R[0]); mat_ = lambda j: mb if j < 4 else mst if j == 4 else ms
    for s in (-1, 1):
        vs = [[A.v(V((x, s * y, z))) for x, y, z in r] for r in R]
        for i in range(n):
            for j in range(N - 1): c = (vs[i][j].co + vs[i + 1][j + 1].co) / 2; A.f([vs[i][j], vs[i + 1][j], vs[i + 1][j + 1], vs[i][j + 1]], mat_(j), (0, s * 1.0, -0.25 if j < 3 else 0.02))
    for j in range(N - 1): a, b_ = R[0][j], R[0][j + 1]; A.poly([(a[0], -a[1], a[2]), (a[0], a[1], a[2]), (b_[0], b_[1], b_[2]), (b_[0], -b_[1], b_[2])], mat_(j), (-1, 0, 0)); a, b_ = R[-1][j], R[-1][j + 1]; A.poly([(a[0], -a[1], a[2]), (a[0], a[1], a[2]), (b_[0], b_[1], b_[2]), (b_[0], -b_[1], b_[2])], mat_(j), (1, 0, 0))
    for i in range(n):                                             # the deck inside its bulwark, the rail on top
        p, q = R[i][-1], R[i + 1][-1]; t0, t1 = X[i], X[i + 1]
        if dekk: A.poly([(p[0], -p[1] * 0.96, p[2] - bul), (q[0], -q[1] * 0.96, q[2] - bul), (q[0], q[1] * 0.96, q[2] - bul), (p[0], p[1] * 0.96, p[2] - bul)], dekk, (0, 0, 1))
        for s in (-1, 1):
            beam(A, (p[0], s * p[1], p[2] + 0.02), (q[0], s * q[1], q[2] + 0.02), 0.07 + 0.006 * L_, 0.06, mr)
            if dekk: A.poly([(p[0], s * (p[1] - 0.05), p[2] - bul), (q[0], s * (q[1] - 0.05), q[2] - bul), (q[0], s * (q[1] - 0.05), q[2]), (p[0], s * (p[1] - 0.05), p[2])], sk or ms, (0, -s, 0))
    f = next((r[0] for r, t in zip(R, X) if t > 0.8), R[-1][0]); kb = 0.05 + 0.005 * L_; a = R[0][0][0] + 0.03 * L_
    abox(A, a, f[0], -kb, kb, 0.0, keel + 0.06, mb); beam(A, (f[0] - 0.02, 0, keel * 0.55), (R[-1][1][0], 0, R[-1][1][2]), kb * 2, keel * 0.9, mb)
    beam(A, (R[-1][1][0] + 0.02, 0, R[-1][1][2]), (R[-1][-1][0] + 0.03, 0, R[-1][-1][2] + 0.10), kb * 2.1, 0.12 + 0.004 * L_, ms, (1, 0, 0)); return R, st

def ror_propell(A, L_, T, r, mb, x=None):
    """the rudder and the propeller under the stern"""
    x = -L_ / 2 + 0.02 * L_ if x is None else x; abox(A, x - r * 0.55, x + r * 0.35, -0.04, 0.04, 0.1, T * 0.92, mb); acyl(A, (x + r * 0.55, 0, T * 0.45), (x + r * 1.3, 0, T * 0.45), 0.06 + 0.01 * L_ / 10, lambda z: C['bronse'], 8)
    for k in range(4): a = math.pi / 2 * k + 0.4; u = V((0, math.cos(a), math.sin(a))); w = V((0.25, -math.sin(a), math.cos(a))).normalized(); c = V((x + r * 0.62, 0, T * 0.45)); A.poly([c + u * 0.05, c + u * r * 0.6 + w * r * 0.26, c + u * r * 0.95, c + u * r * 0.6 - w * r * 0.26], C['bronse'], (-1, 0, 0)); A.poly([c + u * 0.05 + V((0.01, 0, 0)), c + u * r * 0.6 + w * r * 0.26 + V((0.01, 0, 0)), c + u * r * 0.95 + V((0.01, 0, 0)), c + u * r * 0.6 - w * r * 0.26 + V((0.01, 0, 0))], C['bronse'], (1, 0, 0))

def styrhus(A, x0, x1, w, z0, h, mv, mt, skra=0.18, mast=2.2):
    """a wheelhouse: the walls with a band of panes round it, the roof with its edge, the lamp and the mast"""
    zb, zg = z0 + h * 0.52, z0 + h * 0.86; P = lambda z: [(x0, -w, z), (x1 + skra * (h * 0.52 - (z - z0)) / h, -w, z), (x1 + skra * (h * 0.52 - (z - z0)) / h, w, z), (x0, w, z)]
    rings(A, [P(z0), P(zb)], lambda i, k: mv, False, False); rings(A, [P(zb), P(zg)], lambda i, k: C['ruteglass'], False, False); rings(A, [P(zg), P(z0 + h)], lambda i, k: mv, False, False)
    c = [(x0, -w), (x1, -w), (x1, w), (x0, w)] + [((x0 + x1) / 2, s * w) for s in (-1, 1)] + [(x1, 0)]
    for x, y in c: abox(A, x - 0.05, x + 0.05, y - 0.05, y + 0.05, zb - 0.02, zg + 0.02, mv)
    abox(A, x0 - 0.12, x1 + 0.22, -w - 0.12, w + 0.12, z0 + h, z0 + h + 0.09, mt, ()); zt = z0 + h + 0.09
    if mast: xm = x0 + 0.25; tau(A, [(xm, 0, zt), (xm - 0.08, 0, zt + mast)], 0.045, C['galv'], 6); tau(A, [(xm - 0.05, -0.55, zt + mast * 0.62), (xm - 0.05, 0.55, zt + mast * 0.62)], 0.025, C['galv'], 5); abox(A, xm - 0.02, xm + 0.1, -0.28, 0.28, zt + mast * 0.80, zt + mast * 0.87, C['hvit'], ()); [tau(A, [(xm - 0.05, s * 0.5, zt + mast * 0.62), (xm - 0.05, s * 0.5, zt + mast * 1.25)], 0.008, C['hvit'], 4) for s in (-1, 1)]

def stotte(A, p, inn, mt):
    """a boat stand: three legs, a screw and its pad leaning on the hull; inn the way in to her"""
    p = V(p); u = V((inn[0], inn[1], 0)).normalized(); s = V((-u.y, u.x, 0)); z = V((0, 0, 1)); h = p.z - Q; foot = V((p.x, p.y, Q)) - u * (0.32 + 0.2 * h); top = foot + z * (h * 0.62) + u * 0.12
    for d in (-u * 0.45, u * 0.22 + s * 0.42, u * 0.22 - s * 0.42): tau(A, [foot + d + z * 0.03, top], 0.028, mt, 5)
    for d in (u * 0.22 + s * 0.42,): tau(A, [foot + d + z * 0.12, foot - u * 0.45 + z * 0.12, foot + u * 0.22 - s * 0.42 + z * 0.12, foot + d + z * 0.12], 0.016, mt, 4)
    tau(A, [top - z * 0.1, p], 0.022, C['galv'], 5); n = (u + z * 0.25).normalized(); obox(A, p, n.cross(s) * 0.16, s * 0.16, n * 0.03, C['trev'])

def paa_stotter(A, R, X, ys=(0.22, 0.42, 0.62, 0.80), mt=None, hk=0.45):
    """the stands along both sides of the hull R (skrog) set by the matrix X, and the blocks under her keel"""
    mt = mt or C['stottem']; n = len(R)
    for t in ys:
        r = R[round(t * (n - 1))]; x, y, z = r[3]
        for s in (-1, 1): p = X @ V((x, s * (y + 0.03), z)); i = (X.to_3x3() @ V((0, -s, 0))); stotte(A, p, (i.x, i.y), mt)
    for t in (0.12, 0.34, 0.56, 0.76): x = R[0][0][0] + (R[-1][0][0] - R[0][0][0]) * t; c = X @ V((x, 0, 0)); u = X.to_3x3() @ V((1, 0, 0)); k = 0; z = c.z - 0.0
    for t in (0.12, 0.34, 0.56, 0.74):
        x = R[0][0][0] + (R[-1][0][0] - R[0][0][0]) * t; c = X @ V((x, 0, 0)); u = (X.to_3x3() @ V((1, 0, 0))).normalized(); w = V((-u.y, u.x, 0)).normalized(); q = max(1, round((c.z - Q) / 0.22)); h = (c.z - Q) / q
        for k in range(q): a, b = (u, w) if k % 2 else (w, u); obox(A, (c.x, c.y, Q + h * (k + 0.5)), a * 0.42, b * 0.13 if k < q - 1 else b * 0.16, V((0, 0, h / 2 - 0.004)), C['trev'], ())

def stillas(A, x0, x1, y, n, w=1.1, lh=2.0, z0=None, rr=None, nett=None, retn=1):
    """a tube scaffold along x with n floors: standards, ledgers, boards, braces, a toe board; the working side toward retn"""
    z0 = Q if z0 is None else z0; f = max(1, round((x1 - x0) / 2.5)); dx = (x1 - x0) / f; g = C['galv']; y2 = y - retn * w
    for k in range(f + 1):
        x = x0 + dx * k
        for yy in (y, y2): tau(A, [(x, yy, z0), (x, yy, z0 + n * lh + 1.05)], 0.028, g, 4)
        for i in range(1, n + 1): tau(A, [(x, y, z0 + lh * i - 0.08), (x, y2, z0 + lh * i - 0.08)], 0.024, g, 4)
    for i in range(1, n + 1):
        z = z0 + lh * i
        for yy, h in ((y, 0.0), (y2, 0.0), (y2, 0.5), (y2, 1.0)): tau(A, [(x0, yy, z - 0.05 + h), (x1, yy, z - 0.05 + h)], 0.024, g, 4)
        for k in range(f):
            for q in range(4 if rr is None or rr.random() > 0.15 else 3): a = min(y, y2) + 0.04 + (w - 0.08) * q / 4; abox(A, x0 + dx * k + 0.02, x0 + dx * (k + 1) - 0.02, a, a + (w - 0.08) / 4 - 0.015, z - 0.02, z + 0.025, C['trev'], ())
        abox(A, x0, x1, min(y2, y2 + retn * 0.03), max(y2, y2 + retn * 0.03), z + 0.02, z + 0.17, C['trev'], ())
    for i in range(n):
        for k in range(0, f, 2): a, b = (x0 + dx * k, x0 + dx * (k + 1)) if i % 2 else (x0 + dx * (k + 1), x0 + dx * k); tau(A, [(a, y2, z0 + lh * i + 0.05), (b, y2, z0 + lh * (i + 1) - 0.05)], 0.022, g, 4)
    if nett:
        # sheets of plastic lashed bay by bay to the standards: each bellies in the wind between them, some are older than others, one hangs loose
        k0, k1, i0, i1, mts = nett; o = y2 - retn * 0.05; K_ = 14   # (in folds from top to bottom, as a sheet hangs: in squares it read as big pixels)
        for k in range(k0, k1):
            for i in range(i0, i1):
                a, b = x0 + dx * k + 0.05, x0 + dx * (k + 1) - 0.05; za, zb = z0 + lh * i + 0.12 - 0.35 * rr.random(), z0 + lh * (i + 1) + 0.15; mt = rr.choice(mts); d = rr.uniform(0.10, 0.24); w0 = rr.random() * 6; fri = rr.uniform(0.25, 0.8) if rr.random() < 0.3 else 0.0
                g_ = lambda u, v: (a + (b - a) * u, o - retn * (d * math.sin(math.pi * u) * (0.35 + 0.65 * math.sin(math.pi * min(1, v + 0.12 + fri * 0.4))) + 0.030 * math.sin(21 * u + 0.8 * v + w0) + 0.016 * math.sin(37 * u + w0 * 2) + fri * 0.25 * (1 - v) ** 2), za + (zb - za) * v - 0.07 * math.sin(math.pi * u) * v + (0.10 * math.sin(4 * u + w0) * (1 - v) if v < 0.3 else 0.0))
                P = [[g_(q / K_, j / 3) for j in range(4)] for q in range(K_ + 1)]
                for q in range(K_):
                    for j in range(3): f4 = (P[q][j], P[q + 1][j], P[q + 1][j + 1], P[q][j + 1]); A.poly(f4, mt, (0, -retn, 0)); A.poly([V(p_) + V((0, retn * 0.012, 0)) for p_ in f4], mt, (0, retn, 0))

def plankestabel(A, x, y, l, n, rr, a=0.0, b=1.2, mt=None):
    """sawn planks stacked with sticks between the layers, as they are left to dry"""
    u = V((math.cos(a), math.sin(a), 0)); w = V((-u.y, u.x, 0)); z = Q + 0.12; T = mt or M.toner('bord', (0.66, 0.53, 0.36), 4, 0.14, 0.08, 'tre', 0.0)
    for q in (-0.38, 0.0, 0.38): obox(A, V((x, y, Q + 0.06)) + u * (l * q), u * 0.07, w * (b / 2), V((0, 0, 0.06)), C['bjelke'], ('-z',))
    for i in range(n):
        for k in range(4): c = V((x, y, z + 0.03)) + w * (b * (k - 1.5) / 4) + u * rr.uniform(-0.12, 0.12); obox(A, c, u * (l / 2 - rr.uniform(0, 0.2)), w * (b / 8 - 0.02), V((0, 0, 0.03)), rr.choice(T), ('-z',) + (() if i == n - 1 else ('+z',)))
        z += 0.06
        if i < n - 1: [obox(A, V((x, y, z + 0.012)) + u * (l * q), u * 0.02, w * (b / 2), V((0, 0, 0.012)), C['trev'], ('-z', '+z')) for q in (-0.38, 0.0, 0.38)]; z += 0.024

def stokker(A, x, y, l, rr, n=4, a=0.0):
    """logs in a heap, their ends pale"""
    u = V((math.cos(a), math.sin(a), 0)); w = V((-u.y, u.x, 0)); r = 0.17
    for i in range(n):
        for k in range(n - i): c = V((x, y, Q + r + i * r * 1.74)) + w * ((k - (n - i - 1) / 2) * 2.04 * r); q = l / 2 + rr.uniform(-0.3, 0.3); acyl(A, c - u * q, c + u * q, r * rr.uniform(0.85, 1.0), lambda z: C['stokk'], 8); [acyl(A, c + u * s * q, c + u * s * (q + 0.012), r * 0.86, lambda z: C['endeved'], 8) for s in (-1, 1)]

def gassflasker(A, x, y, n=6):
    """gas bottles in their cage"""
    for k in range(n): c = (x + 0.26 * (k % 3), y + 0.26 * (k // 3)); mt = C['rodt'] if k % 3 else C['kasseb']; acyl(A, (*c, Q + 0.06), (*c, Q + 1.35), 0.11, lambda z: mt, 9); acyl(A, (*c, Q + 1.35), (*c, Q + 1.5), 0.11, lambda z: mt, 9, r1=0.04)
    for z in (0.05, 0.55, 1.1): H = [(x - 0.2, y - 0.2), (x + 0.72, y - 0.2), (x + 0.72, y + 0.46), (x - 0.2, y + 0.46)]; tau(A, [(*h, Q + z) for h in H + H[:1]], 0.02, C['galv'], 4)
    for h in ((x - 0.2, y - 0.2), (x + 0.72, y - 0.2), (x + 0.72, y + 0.46), (x - 0.2, y + 0.46)): tau(A, [(*h, Q), (*h, Q + 1.15)], 0.02, C['galv'], 4)

def ibc(A, x, y):
    """a tank of 1000 l in its cage on a pallet"""
    M.pallelett(A, V((x, y, Q)), 0.0); abox(A, x - 0.52, x + 0.52, y - 0.45, y + 0.45, Q + 0.16, Q + 1.12, C['hvitk'], ())
    for z in (0.3, 0.55, 0.8, 1.05, 1.16): tau(A, [(x - 0.56, y - 0.49, Q + z), (x + 0.56, y - 0.49, Q + z), (x + 0.56, y + 0.49, Q + z), (x - 0.56, y + 0.49, Q + z), (x - 0.56, y - 0.49, Q + z)], 0.012, C['galv'], 4)
    for k in range(5): xx = x - 0.56 + 0.28 * k; [tau(A, [(xx, y + s * 0.49, Q + 0.16), (xx, y + s * 0.49, Q + 1.16)], 0.012, C['galv'], 4) for s in (-1, 1)]

def lift_bukk(A, x, y, a, mt):
    """a trestle"""
    u = V((math.cos(a), math.sin(a), 0)); w = V((-u.y, u.x, 0)); c = V((x, y, Q)); obox(A, c + V((0, 0, 0.78)), u * 0.6, w * 0.05, V((0, 0, 0.06)), mt)
    for s in (-1, 1): [tau(A, [c + u * (s * 0.48) + V((0, 0, 0.75)), c + u * (s * 0.55) + w * (t * 0.28)], 0.03, mt, 4) for t in (-1, 1)]


# ---------- the quays ----------
def dekk(p, mt, n):
    if n.z < 0.8: return None
    g = M.bolger(p, 0.8); h = M.bolger(p, 2.7); f = 0.86 + 0.20 * g + 0.10 * (h - 0.5); f *= 0.82 + 0.18 * smooth((p.y - 0.4) / 1.6); r = 0.5 + 0.5 * math.sin(p.x * 0.9 + 2.0 * math.sin(p.y * 0.5)); f *= 1 - 0.10 * r * smooth((h - 0.62) / 0.2); return (f, f * 0.99, f * 0.97)

def vegger(W, fl, fine, side, st=2.0):
    """walls down into the sea: [(from, to, normal, top)]"""
    for a, b, n, zt in fl:
        w = Vegg(a, b); nn = max(1, round(w.L / st)) if fine else 1
        for z0, z1, mt in ((BOT, -1.6, side[0]), (-1.6, 0.6, side[1]), (0.6, zt, side[2])):
            if zt <= z0: continue
            for k in range(nn): W.poly([w.P(w.L * k / nn, z0), w.P(w.L * (k + 1) / nn, z0), w.P(w.L * (k + 1) / nn, z1), w.P(w.L * k / nn, z1)], mt, n)

def fronten(A, W, x0, x1, front, fine, rr, stig=()):
    """the quay's face from x0 to x1 with its edge, fenders, ladders: pel (timber piles) or spunt (sheet piling under a cast beam)"""
    if front == 'pel':
        if not fine: vegger(W, (((x0, 0), (x1, 0), (0, -1, 0), Q - 0.1),), False, (C['steinv'], C['tang_'], C['pel'])); abox(A, x0, x1, 0, 0.6, Q - 0.4, Q + 0.12, C['bjelke']); return
        P = lambda z: C['dyp'] if z < -0.7 else C['tang_'] if z < 0.3 else C['pelr'] if z < 0.9 else C['pel']; n = max(1, round((x1 - x0) / 2.8))
        front_pel(W, x0 + 0.2, x1 - 0.2, Q - 0.08, BOT, P, C['mork'], C['steinv'], C['bjelke'], C['dekk_'], rr, dekk=[x0 + (x1 - x0) * (k + 0.5) / n for k in range(n) if min([9] + [abs(x0 + (x1 - x0) * (k + 0.5) / n - s) for s in stig]) > 0.9], skip=stig, mu=C['steinm'])
        n = max(1, round((x1 - x0) / 6)); c = (x1 - x0) / n; [beam(A, (x0 + c * k + 0.02, 0.18, Q + 0.03), (x0 + c * (k + 1) - 0.02, 0.18, Q + 0.03 + rr.uniform(-0.01, 0.01)), 0.34, 0.3, C['bjelke']) for k in range(n)]
    else:
        if not fine: vegger(W, (((x0, 0), (x1, 0), (0, -1, 0), Q - 0.8),), False, (C['dyp'], C['spuntv'], C['spunt'])); abox(A, x0, x1, -0.05, KERB, Q - 0.9, Q + 0.12, C['betl']); return
        front_spunt(W, x0, x1, Q - 0.8, BOT, lambda z: C['dyp'] if z < -1.2 else C['tang_'] if z < -0.2 else C['spuntv'] if z < 0.6 else C['spunt'], b=0.6 if not STOR else 0.9)
        n = max(1, round((x1 - x0) / 4.0)); c = (x1 - x0) / n
        for k in range(n):
            x = x0 + c * k; abox(A, x + 0.012, x + c - 0.012, -0.05, KERB, Q - 0.9, Q + 0.12, C['betl'], ('+y',))
            if k % 5 != 3: abox(A, x + 0.1, x + c - 0.1 - (0.7 if k % 3 == 1 else 0), 0.06, 0.34, Q + 0.12, Q + 0.124, C['gul'], ('-z',))
        n = max(1, round((x1 - x0) / 3.85)); c = (x1 - x0) / n
        for k in range(n):
            x = x0 + c * (k + 0.5)
            if min([9] + [abs(x - s) for s in stig]) < 0.7: continue
            if not STOR and k % 2: D.dekklett(W, (x, -0.17, Q - 1.0), C['dekk_'], 0.58, 0.15, 16); [tau(W, [(x + s * 0.12, -0.15, Q - 0.45), (x + s * 0.2, -0.04, Q + 0.13), (x + s * 0.2, 0.3, Q + 0.14)], 0.02, C['galvd'], 4) for s in (-1, 1)]
            else: acyl(W, (x, -0.14, -1.7), (x, -0.14, Q + 0.02), 0.14, lambda z: C['gummi'], 8); [atorus(W, (x, -0.14, z), (0, 0, 1), 0.145, 0.02, lambda a: C['galvd'], 8, 4) for z in (-0.9, 0.6, 1.9)]
    for s in stig: stige(A, s, Q, -2.2, C['galvd'])

def kai_v(fine):
    """the old yard: timber piles in front, planks along the edge, gravel and shavings behind, and the two slips cut in at the west"""
    A = Acc('kai'); W = Acc('kaivegg'); rr = random.Random(7); st = (C['steinv'], C['steinv'], C['steinm']); a, b = SONE; k = 0.8
    vegger(W, (((-E, B), (-E, 0), (-1, 0, 0), Q - 0.1), ((E, 0), (E, B), (1, 0, 0), Q - 0.1), ((E, B), (-E, B), (0, 1, 0), Q - 0.1), ((-E, 0), (a, 0), (0, -1, 0), Q - 0.1)), fine, st)
    # the slips' cut: its two sides of stone down to the ways' bed, and the bed itself, which runs on out under the sea
    n = 12 if fine else 3; ys = [SLY * i / n for i in range(n + 1)]; bed = lambda y: slz(y) - 0.42
    for x, s in ((a, 1), (b, -1)):
        for y0, y1 in zip(ys, ys[1:]):
            for z0, z1, mt in ((-1.8, 0.35, C['steinv']), (0.35, Q, C['steinm'])):
                lo0, lo1 = max(z0, bed(y0) - 0.05), max(z0, bed(y1) - 0.05)
                if min(lo0, lo1) < z1: W.poly([(x, y0, min(lo0, z1)), (x, y1, min(lo1, z1)), (x, y1, z1), (x, y0, z1)], mt, (s, 0, 0))
        if fine: [beam(A, (x - s * 0.18, SLY * q / 5 + 0.02, Q + 0.02), (x - s * 0.18, SLY * (q + 1) / 5 - 0.02, Q + 0.02 + rr.uniform(-0.01, 0.01)), 0.36, 0.28, C['bjelke']) for q in range(5)]
    N = 10 if fine else 2; Y = [-18.0 + (SLY + 18.0) * i / (24 if fine else 6) for i in range(25 if fine else 7)]
    for i in range(N):
        for y0, y1 in zip(Y, Y[1:]):
            x0, x1 = a + (b - a) * i / N, a + (b - a) * (i + 1) / N; z = bed((y0 + y1) / 2); q = hash1(i * 7 + 3, int(y0 * 5) + 90); f = lambda x, y: bed(y) + (0.10 * math.sin(x * 2.1 + y * 0.9) if fine and a < x < b else 0)
            W.poly([(x0, y0, f(x0, y0)), (x1, y0, f(x1, y0)), (x1, y1, f(x1, y1)), (x0, y1, f(x0, y1))], C['dyp'] if z < -1.1 else C['tang_'] if z < 0.0 else C['steinv'] if z < 0.5 else C['grusb'], (0, 0, 1))
    if fine:
        for q in range(46):                                        # stones and weed along the ways' sides
            y = rr.uniform(1.0, 20.0); x = rr.choice((rr.uniform(a + 0.3, a + 1.2), rr.uniform(b - 1.4, b - 0.3), rr.uniform(-26.6, -25.6))); z = bed(y); arock(W, (x, y, z), rr.uniform(0.16, 0.42), (1.2, 1.0, 0.7), rr, lambda c, n_: C['tang_'] if c.z < 0.5 and n_.z > 0.2 else C['steinv'] if c.z < 0.9 else C['steinm'])
    skinner(A, SLX, 1.55, -26.0, SLY - 0.4, fine, rr); skinner(A, -29.3, 1.1, -14.0, 28.5, fine, rr)
    fronten(A, W, b, E, 'pel', fine, rr, LADD)
    if not fine:
        golv(A, b, E, k, B, Q, lambda c: C['trev'] if c.y < 9 else C['grusb'], 9.0); golv(A, -E, a, 0, B, Q, C['grusb'], 9.0); golv(A, a, b, SLY, B, Q, C['grusb'], 9.0); ut(A); ut(W); return
    T = M.toner('plank', (0.47, 0.435, 0.385), 5, 0.15, 0.08, 'tre', 0.0); planker(A, b + 0.4, HL, 0.36, 8.4, Q, T, rr, 0.21, md=C['mork']); abox(A, b, HL, 8.32, 8.46, Q - 0.1, Q + 0.012, C['bjelke'], ('-z',))
    golv(A, b + 0.36, E, 8.46, B, Q, C['grusb'], 1.7); golv(A, -E, a - 0.36, 0.0, B, Q, C['grusb'], 1.7); golv(A, a - 0.36, b + 0.36, SLY, B, Q, C['grusb'], 1.7); abox(A, HL, E, KERB, 8.4, Q - 0.55, Q + 0.04, C['bjelke'])
    for x in BOLL: M.puller(A, x)
    ut(A, dekk); ut(W, M.sidevaer)

def skinner(A, x, g, y0, y1, fine, rr):
    """a slip's ways: two timbers on sleepers with a rail on each, down into the sea; weed on what is under it"""
    lav = lambda y: slz(y) < 0.7
    for s in (-1, 1):
        n = 9 if fine else 2
        for k in range(n):
            a, b = y0 + (y1 - y0) * k / n, y0 + (y1 - y0) * (k + 1) / n; beam(A, (x + s * g, a, slz(a) - 0.20), (x + s * g, b, slz(b) - 0.20), 0.32, 0.30, C['pelr'] if lav((a + b) / 2) else C['bjelke']); 
            if fine: beam(A, (x + s * g, a, slz(a) - 0.02), (x + s * g, b, slz(b) - 0.02), 0.07, 0.07, C['rustj'])
    if fine:
        y = max(y0, -6.0) + 0.4
        while y < y1: beam(A, (x - g - 0.55 + rr.uniform(-0.1, 0.1), y, slz(y) - 0.38), (x + g + 0.55 + rr.uniform(-0.1, 0.1), y + rr.uniform(-0.05, 0.05), slz(y) - 0.38), 0.24, 0.16, C['pelr'] if lav(y) else C['pel']); y += 1.35

def kai_w(fine):
    """the new yard: sheet piling with a cast beam, asphalt, and the hoist's dock between its two runways"""
    A = Acc('kai'); W = Acc('kaivegg'); rr = random.Random(8); a, b = HX - HB, HX + HB; st = (C['dyp'], C['tang_'], C['bet'])
    vegger(W, (((-E, B), (-E, 0), (-1, 0, 0), Q - 0.05), ((E, 0), (E, B), (1, 0, 0), Q - 0.05), ((E, B), (-E, B), (0, 1, 0), Q - 0.05), ((a, 0), (a, HY), (1, 0, 0), Q - 0.5), ((b, HY), (b, 0), (-1, 0, 0), Q - 0.5), ((a, HY), (b, HY), (0, -1, 0), Q - 0.5)), fine, st)
    fronten(A, W, -E, a, 'spunt', fine, rr); fronten(A, W, b, E, 'spunt', fine, rr, LADD)
    for x0, x1 in ((a - 0.9, a), (b, b + 0.9)): abox(A, x0, x1, KERB, HY + 0.9, Q - 0.6, Q + 0.03, C['betl'], ('-z',))
    abox(A, a, b, HY, HY + 0.9, Q - 0.6, Q + 0.03, C['betl'], ('-z',)); st_ = 1.9 if fine else 9.0
    golv(A, -E, a - 0.9, KERB, B, Q, C['asf'], st_); golv(A, b + 0.9, E, KERB, B, Q, C['asf'], st_); golv(A, a - 0.9, b + 0.9, HY + 0.9, B, Q, C['betl'], st_)
    if not fine: ut(A); ut(W); return
    for s in (-1, 1):
        x = HX + s * (HB + 0.9); [abox(A, x + s * 0.02 - 0.05, x + s * 0.02 + 0.05, 1.2 + 4.1 * k, 4.3 + 4.1 * k, Q + 0.001, Q + 0.004, C['gul'], ('-z',)) for k in range(6)]
        for k in range(5): xx = HX + s * HB; y = 2.2 + 4.5 * k; acyl(W, (xx - s * 0.12, y, -1.6), (xx - s * 0.12, y, Q - 0.1), 0.12, lambda z: C['gummi'], 8)
        X = HX + s * (HB + 0.25); tau(A, [(X, 1.0, Q + 0.35), (X, HY + 0.5, Q + 0.35)], 0.05, C['gul'], 6); [abox(A, X - 0.06, X + 0.06, 1.0 + 3.7 * k, 1.12 + 3.7 * k, Q, Q + 0.36, C['gul'], ('-z',)) for k in range(7)]
    for x in BOLL: M.puller(A, x)
    for k in range(9): abox(A, -13.0 + 5.2 * k, -9.8 + 5.2 * k, KERB + 2.0, KERB + 2.1, Q, Q + 0.003, C['gul'], ('-z',))
    # the washing place inland of the dock: a grating with its channel, the ground dark and wet
    golv(A, a, b, HY + 1.5, HY + 7.5, Q + 0.004, C['vask'], 1.5); abox(A, a, b, HY + 4.3, HY + 4.7, Q + 0.006, Q + 0.012, C['svart'], ('-z',)); [abox(A, a + 0.2 * k + 0.03, a + 0.2 * k + 0.07, HY + 4.32, HY + 4.68, Q + 0.012, Q + 0.018, C['galvd'], ('-z',)) for k in range(40)]
    ut(A, dekk); ut(W, M.sidevaer)

def kai_y(fine):
    """the big yard's 120 m: sheet piling, rubber, asphalt with rails for the crane, the ship lift's kerb with its winch houses"""
    A = Acc('kai'); W = Acc('kaivegg'); rr = random.Random(9); st = (C['dyp'], C['tang_'], C['bet'])
    vegger(W, (((-E, B), (-E, 0), (-1, 0, 0), Q - 0.5), ((E, 0), (E, B), (1, 0, 0), Q - 0.5), ((E, B), (-E, B), (0, 1, 0), Q - 0.5)), fine, st, 3.0); fronten(A, W, -E, E, 'spunt', fine, rr, LADD)
    for x0, x1, y0, y1 in ((-E, -HL, KERB, B), (HL, E, KERB, B), (-HL, HL, DEPTH, B)): abox(A, x0, x1, y0, y1, Q - 0.55, Q + 0.05, C['bet'], ())
    golv(A, -HL, HL, KERB, DEPTH, Q, C['asf'], 2.4 if fine else 15.0)
    if fine:
        for x in BOLL: M.puller(A, x)
        for k in range(26): abox(A, -58.0 + 4.6 * k, -58.0 + 4.6 * k + 3.4, 3.4, 3.52, Q, Q + 0.003, C['gul'], ('-z',))
        for y in (5.0, 9.6): abox(A, -30.0, 40.0, y - 0.035, y + 0.035, Q, Q + 0.02, C['rustj'], ('-z',)); [abox(A, -30.0, 40.0, y + s * 0.12 - 0.02, y + s * 0.12 + 0.02, Q, Q + 0.004, C['svart'], ('-z',)) for s in (-1, 1)]
        for k in range(4): x = 6.0 + 8 * k; abox(A, x - 0.4, x + 0.4, 10.6, 11.4, Q, Q + 0.006, C['galvd'], ('-z',))
    ut(A, dekk); ut(W, M.sidevaer); vinsjer(fine)

def vinsjer(fine):
    """the ship lift's winches along the kerb, open and low: the drum with its wire, the gear and the motor in the yard's yellow, and a sheave
    out over the face at each, where the game hangs the cables (they were man-high houses, and read as a row of power cabinets)"""
    A = Acc('vinsjer'); g = C['kranf']; Z = CABLE_Z; H = Q + 0.78; w = m('vinsjwire', (0.20, 0.205, 0.21), 0.35, 'jern', 0.25)
    for k, x in enumerate(WINCH):
        abox(A, x - 1.2, x + 1.2, 1.0, 2.75, Q, Q + 0.2, C['bet'], ('-z',)); acyl(A, (x - 0.55, 1.9, H), (x + 0.45, 1.9, H), 0.40, lambda z: w, 16 if fine else 8)
        abox(A, x + 0.62, x + 1.1, 1.45, 2.35, Q + 0.2, Q + 1.3, g, ('-z',)); acyl(A, (x + 0.86, 2.3, Q + 0.62), (x + 0.86, 2.95, Q + 0.62), 0.24, lambda z: C['gelblaa'], 12 if fine else 6)
        if not fine: continue
        for q in range(9): xx = x - 0.5 + 0.112 * q; atorus(A, (xx, 1.9, H), (1, 0, 0), 0.40, 0.032, lambda a: w, 18, 5)
        for xx in (x - 0.6, x + 0.5): acyl(A, (xx - 0.03, 1.9, H), (xx + 0.03, 1.9, H), 0.56, lambda z: g, 20)
        for s_ in (-1, 1): beam(A, (x - 0.78, 1.9 + s_ * 0.55, Q + 0.2), (x - 0.78, 1.9 + s_ * 0.08, H + 0.12), 0.09, 0.12, g, (1, 0, 0))
        acyl(A, (x - 0.86, 1.9, H), (x + 0.64, 1.9, H), 0.075, lambda z: C['galvd'], 10); acyl(A, (x + 0.86, 2.95, Q + 0.62), (x + 0.86, 3.08, Q + 0.62), 0.20, lambda z: C['svart'], 12); abox(A, x + 0.68, x + 1.04, 1.5, 2.3, Q + 1.3, Q + 1.36, C['svart'], ('-z',))
        for q in range(5): abox(A, x + 0.60, x + 0.62, 1.55 + 0.17 * q, 1.62 + 0.17 * q, Q + 0.35, Q + 1.1, C['svart'], ('+x',))
        tau(A, [(x, 1.52, H + 0.12), (x, 0.36, Z + 0.02)], 0.03, C['svart'], 6)
        abox(A, x - 0.14, x + 0.14, -0.3, 1.05, Q + 0.12, Q + 0.3, C['svart']); acyl(A, (x - 0.12, 0, Z - 0.33), (x + 0.12, 0, Z - 0.33), 0.33, lambda z: C['rustj'], 18); acyl(A, (x - 0.14, 0, Z - 0.33), (x + 0.14, 0, Z - 0.33), 0.09, lambda z: C['galv'], 8); [obox(A, (x + s * 0.17, 0.05, Z - 0.42), (0.02, 0, 0), (0, 0.3, 0), (0, 0, 0.3), C['gul']) for s in (-1, 1)]
    # one low cabinet for all of them, behind the row, with its cable tray
    if fine: abox(A, WINCH[3] - 1.9, WINCH[3] - 0.4, 3.3, 3.8, Q + 0.1, Q + 1.25, C['galv'], ('-z',)); abox(A, WINCH[3] - 1.16, WINCH[3] - 1.14, 3.8, 3.81, Q + 0.2, Q + 1.2, C['svart'], ()); abox(A, WINCH[0] - 0.6, WINCH[-1] + 0.9, 3.02, 3.22, Q + 0.0, Q + 0.07, C['galvd'], ('-z',))
    ut(A, veggvaer(Q, Q + 1.4, 0.78, 1.03, 0.92, 31, 0.4) if fine else None)
    if fine: M.S.boks(WINCH[0] - 1.4, WINCH[-1] + 1.4, 0.8, 3.2, Q, Q + 1.4)


# ---------- the colours that only the yards have ----------
def farger():
    M.farger(); m('grusb', (0.45, 0.415, 0.36), 0.05, 'grus', 0.0); m('stokk', (0.40, 0.31, 0.22), 0.08, 'tre', 0.0); m('endeved', (0.76, 0.62, 0.42), 0.08); m('spunt', (0.35, 0.235, 0.17), 0.12, 'jern', 0.5); m('spuntv', (0.20, 0.165, 0.12), 0.25, 'jern', 0.4)
    m('bronse', (0.62, 0.45, 0.20), 0.6); m('stottem', (0.13, 0.28, 0.48), 0.35, 'jern', 0.06); m('vask', (0.30, 0.31, 0.32), 0.45, 'betong', 0.12); m('bunnrod', (0.46, 0.115, 0.085), 0.12, 'jern', 0.05); m('bunnblaa', (0.10, 0.16, 0.30), 0.12); m('bunnsvart', (0.10, 0.10, 0.11), 0.12)
    m('gelhvit', (0.88, 0.885, 0.87), 0.65); m('gelblaa', (0.09, 0.17, 0.33), 0.65); m('gelgraa', (0.62, 0.65, 0.67), 0.6); m('primer', (0.50, 0.20, 0.13), 0.12, 'jern', 0.10); m('primerg', (0.52, 0.54, 0.53), 0.12, 'jern', 0.05); m('presblaa', (0.12, 0.30, 0.56), 0.2); m('preshvit', (0.82, 0.84, 0.84), 0.15); m('pregronn', (0.20, 0.34, 0.24), 0.15)
    m('vinsjhus', (0.52, 0.56, 0.58), 0.3, 'jern', 0.05); m('dorm', (0.20, 0.23, 0.25), 0.3); m('loftb', (0.08, 0.25, 0.50), 0.4, 'jern', 0.03); m('kranf', (0.88, 0.60, 0.08), 0.35, 'jern', 0.04); m('skiltblaa', (0.08, 0.20, 0.34), 0.4); m('spon', (0.72, 0.58, 0.38), 0.05, 'grus', 0.0); m('skrap', (0.36, 0.25, 0.18), 0.12, 'jern', 0.6); m('staalpl', (0.34, 0.33, 0.33), 0.3, 'jern', 0.25); m('stroppb', (0.13, 0.20, 0.45), 0.1)

def lystavle(A, w, s, z, b, h, txt, size, mb, mt, o=0.07):
    """a board on the wall with its text"""
    w.box(A, s - b / 2, s + b / 2, Q + z, Q + z + h, 0.0, o, mb, ('+y',)); p = w.P(s, Q + z + h / 2, o + 0.008); tekst(txt, size, mt, tuple(p), (math.pi / 2, 0, math.atan2(w.u.y, w.u.x)))


# ---------- v: the old boatbuilder's yard ----------
def spanteskrog(A, W, L_, Bm, D, T, rr):
    """a wooden hull in frame, its lowest strakes planked: keel, stem and stern post, the ribs every 0.45 m, the shores that hold her"""
    G = Acc('gem'); R, st = skrog(G, L_, Bm, D, T, (C['trev'],) * 4, 22, hekk=0.10, full=2.6, rake=0.2, sheer=(0.42, 0.2)); G.bm.free(); e = C['endeved']; T3 = M.toner('nybord', (0.74, 0.58, 0.36), 4, 0.10, 0.10, 'tre', 0.0)
    abox(A, -L_ * 0.46, L_ * 0.32, -0.11, 0.11, 0.0, 0.34, e); P = [r for r in R]; beam(A, (L_ * 0.30, 0, 0.2), (P[-1][2][0], 0, P[-1][2][2]), 0.2, 0.3, e); beam(A, (P[-1][2][0], 0, P[-1][2][2] - 0.1), (P[-1][-1][0] + 0.05, 0, P[-1][-1][2] + 0.5), 0.2, 0.26, e, (1, 0, 0)); beam(A, (-L_ * 0.45, 0, 0.1), (P[0][-1][0] - 0.05, 0, P[0][-1][2] + 0.25), 0.2, 0.26, e, (1, 0, 0))
    n = len(P) - 1
    for i in range(1, n):
        for s in (-1, 1):
            q = [V((x, s * max(0.05, y - 0.05), z)) for x, y, z in P[i]]; q.append(q[-1] + (q[-1] - q[-2]).normalized() * rr.uniform(0.15, 0.45)); [beam(A, a, b, 0.09, 0.11, rr.choice(T3), (1, 0, 0), ()) for a, b in zip(q[::2] + [q[-1]], q[2::2] + [q[-1]]) if (b - a).length > 0.05]
    for s in (-1, 1):                                              # strakes: the garboard and three more, the rail's ribband, each cut where the builder has come to
        for j0, j1, a, b in ((0, 1, 1, n), (1, 2, 1, n), (2, 3, 1, n - 2), (3, 4, 4, n - 6), (6, 7, 0, n)):
            for i in range(a, b):
                p, q, r, t = P[i][j0], P[i + 1][j0], P[i + 1][j1], P[i][j1]; f = 0.96 if j0 < 5 else 0.35; r = tuple(q[k] + (r[k] - q[k]) * f for k in range(3)); t = tuple(p[k] + (t[k] - p[k]) * f for k in range(3)); A.poly([(v[0], s * (v[1] + 0.02), v[2]) for v in (p, q, r, t)], T3[(i // 4 + j0) % 4], (0, s, -0.2)); A.poly([(v[0], s * (v[1] - 0.02), v[2]) for v in (p, q, r, t)], T3[(i // 4 + j0 + 1) % 4], (0, -s, 0.2))
    for t in (0.2, 0.4, 0.6, 0.8): x = -L_ / 2 + L_ * t; beam(A, (x, -Bm * 0.5, D * 0.98), (x, Bm * 0.5, D * 0.98), 0.08, 0.1, e)
    for t in (0.18, 0.38, 0.58, 0.76):                             # the shores: raw poles from the ground to her side
        r = P[round(t * n)][5]
        for s in (-1, 1): acyl(W, (r[0] + rr.uniform(-0.3, 0.3), s * (r[1] + 1.15), -0.62), (r[0], s * (r[1] + 0.03), r[2] + 0.1), 0.055, lambda z: C['stokk'], 6, r1=0.04)
    for t in (0.06, 0.25, 0.45, 0.65): x = -L_ / 2 + L_ * t; [obox(W, (x, 0, -0.62 + 0.155 * (k + 0.5)), (0.15, 0, 0) if k % 2 else (0.42, 0, 0), (0, 0.42, 0) if k % 2 else (0, 0.15, 0), (0, 0, 0.075), C['trev'], ()) for k in range(4)]

def flekk(A, x, y, rx, ry, mt, rr, n=30, h=0.03):
    """shavings, thrown and trodden: a low heap with a ragged edge"""
    R = [[(x + math.cos(a) * rx * q * k, y + math.sin(a) * ry * q * k, Q + 0.006 + h * (1 - q)) for a, k in E_] for E_ in [[(2 * math.pi * i / n, 0.80 + 0.14 * math.sin(3 * 2 * math.pi * i / n + 1.0) + 0.10 * math.sin(7 * 2 * math.pi * i / n) + rr.uniform(-0.10, 0.12)) for i in range(n)]] for q in (1.0, 0.62)]
    for i in range(n): j = (i + 1) % n; A.poly([R[0][i], R[0][j], R[1][j], R[1][i]], mt, (0, 0, 1)); A.poly([R[1][i], R[1][j], (x, y, Q + 0.006 + h)], mt, (0, 0, 1))

def stillpaler(A, x0, x1, y, z, h, rr, s):
    """the boatbuilder's staging: raw poles in pairs with cross pieces and two planks to walk on"""
    n = max(1, round((x1 - x0) / 2.4))
    for k in range(n + 1):
        x = x0 + (x1 - x0) * k / n; [acyl(A, (x + rr.uniform(-0.08, 0.08), y + s * o, z), (x, y + s * o, z + h + rr.uniform(0.5, 1.2)), 0.055, lambda q: C['stokk'], 6, r1=0.035) for o in (0.0, 0.85)]; beam(A, (x, y - s * 0.15, z + h - 0.06), (x, y + s * 1.05, z + h - 0.06), 0.06, 0.11, C['trev'])
    for q in (0.12, 0.42, 0.70): beam(A, (x0 - 0.4, y + s * q, z + h + 0.02 + rr.uniform(0, 0.02)), (x1 + 0.4, y + s * q, z + h + 0.02), 0.24, 0.045, C['trev'])

def derrick(A, x, y, h, rr):
    """a pole in its stays with a boom, block and tackle, and the hand winch at its foot"""
    acyl(A, (x, y, Q - 0.1), (x, y, Q + h), 0.17, lambda z: C['pel'], 9, r1=0.10); top = V((x, y, Q + h - 0.25)); e = V((x - 4.4, y - 2.6, Q + 6.0)); acyl(A, (x - 0.15, y - 0.09, Q + 0.9), tuple(e), 0.10, lambda z: C['pel'], 8, r1=0.07); tau(A, [top, e], 0.016, C['svart'], 4); tau(A, [top + V((0, 0, -0.2)), e + V((0.05, 0, 0))], 0.012, C['svart'], 4)
    for a in ((x + 1.85, y + 1.95, 5.2), (x + 1.2, 33.2, 0.05), (x - 0.4, 1.0, 0.05)): tau(A, [top, V((a[0], a[1], Q + a[2]))], 0.013, C['galvd'], 4)   # (the first to the house's corner: to the deck it hung across the hall's door)
    acyl(A, tuple(e + V((-0.05, 0, -0.35))), tuple(e + V((0.05, 0, -0.35))), 0.13, lambda z: C['rustj'], 10); [tau(A, [e + V((d, 0, -0.35)), e + V((d * 0.4, 0, -3.3))], 0.010, C['tau_'], 4) for d in (-0.1, 0.1)]; atorus(A, tuple(e + V((0, 0, -3.45))), (1, 0, 0), 0.09, 0.025, lambda a: C['svart'], 10, 5)
    abox(A, x - 0.32, x + 0.32, y - 0.55, y - 0.2, Q + 0.75, Q + 1.1, C['rustj'], ()); acyl(A, (x - 0.3, y - 0.42, Q + 0.92), (x + 0.3, y - 0.42, Q + 0.92), 0.13, lambda z: C['tau_'], 10); tau(A, [(x + 0.32, y - 0.42, Q + 0.92), (x + 0.45, y - 0.42, Q + 0.92), (x + 0.45, y - 0.42, Q + 1.25), (x + 0.65, y - 0.42, Q + 1.25)], 0.018, C['svart'], 5)
    for z in (0.9, 1.15, 1.6, 2.6, 4.6): atorus(A, (x, y, Q + z), (0, 0, 1), 0.165, 0.016, lambda a: C['rustj'], 10, 4)

def bygg_v():
    A = Acc('v_del'); T = M.S.T; rr = random.Random(41); hv = M.toner('hvitbord', (0.86, 0.855, 0.81), 5, 0.035, 0.16, 'malt', 0.14); gr = M.toner('graabord', (0.50, 0.475, 0.435), 5, 0.12, 0.08, 'tre', 0.0); ro = M.toner('rodbord', (0.49, 0.135, 0.095), 5, 0.07, 0.12, 'malt', 0.14)
    et = m('eternitt', (0.43, 0.43, 0.41), 0.1, 'eternitt', 0.10); bl = m('blikktak', (0.44, 0.27, 0.20), 0.2, 'blikk', 0.45); gd = m('gronndor', (0.13, 0.27, 0.20), 0.22, 'malt', 0.14); mo = m('moneblikk', (0.36, 0.37, 0.36), 0.25, 'jern', 0.2); w6 = (2, 3)
    # the boatbuilder's house: the workshop below behind its big doors, the loft where the moulds are drawn above; small panes all along
    x0, x1, y0, y1 = -14.2, -5.4, 13.0, 30.5
    Vm, zr = M.hus(x0, x1, y0, y1, 5.5, 3.5, 'y', 'staa', hv, ('plan', et), C['hvitk'], {'f': [('v', 1.2, 1.2, 1.0, 1.3, w6), ('v', 7.6, 1.2, 1.0, 1.3, w6), ('v', 1.9, 4.35, 1.0, 1.25, w6), ('v', 6.9, 4.35, 1.0, 1.25, w6), ('v', 4.4, 7.15, 0.7, 0.8, (2, 2)), ('x', 4.4, 0.0, 3.3, 3.2)], 'v': [('v', 1.7 + 2.35 * k, z, 1.0, 1.2, w6) for k in range(7) for z in (1.25, 3.95)],
        'h': [('v', 1.7 + 2.35 * k, 3.95, 1.0, 1.2, w6) for k in range(7)] + [('v', 1.9, 1.25, 1.0, 1.2, w6)], 'b': [('v', 2.2, 1.25, 1.0, 1.25, w6), ('d', 4.4, 0.15, 1.0, 2.05, gd), ('v', 6.6, 4.2, 1.0, 1.2, w6), ('v', 2.2, 4.2, 1.0, 1.2, w6)]}, renne=C['galvd'], monne=mo, seed=61, sokkel=(0.32, C['sokkelgraa']), damp=0.62, rows=5, moss=0.2)
    f = Vm['f']; a, b, z1, d = 2.75, 6.05, Q + 3.2, 5.5; P = f.P; i = C['inne']
    A.poly([P(a, Q, 0), P(a, Q, -d), P(a, z1, -d), P(a, z1, 0)], i, f.u); A.poly([P(b, Q, 0), P(b, Q, -d), P(b, z1, -d), P(b, z1, 0)], i, -f.u); A.poly([P(a, z1, 0), P(b, z1, 0), P(b, z1, -d), P(a, z1, -d)], i, (0, 0, -1)); A.poly([P(a, Q + 0.02, 0), P(b, Q + 0.02, 0), P(b, Q + 0.02, -d), P(a, Q + 0.02, -d)], C['trev'], (0, 0, 1)); A.poly([P(a, Q, -d), P(b, Q, -d), P(b, z1, -d), P(a, z1, -d)], C['mork'], f.n)
    beam(A, P(a + 0.3, Q + 0.85, -2.6), P(b - 0.6, Q + 0.85, -2.6), 0.7, 0.09, C['trev']); [beam(A, P(s, Q, -2.6), P(s, Q + 0.8, -2.6), 0.09, 0.09, C['trev'], (0, 1, 0)) for s in (a + 0.45, b - 0.75)]; f.box(A, 4.25, 4.55, z1 - 0.1, z1 - 0.05, -2.8, -2.4, C['lampe']); [beam(A, P(a + 0.15 + 0.1 * k, Q, -0.8 - 0.3 * k), P(a + 0.12, Q + 2.6, -1.0 - 0.3 * k), 0.16, 0.03, C['endeved'], (0, 1, 0)) for k in range(3)]
    for s, sg in ((a, -1), (b, 1)):                                # the doors: boarded leaves, folded back on the wall, their hinges and stays
        c0, c1 = sorted((s + sg * 0.06, s + sg * 1.62)); nb = 11
        for k in range(nb): f.box(A, c0 + (c1 - c0) * k / nb + 0.004, c0 + (c1 - c0) * (k + 1) / nb - 0.004, Q + 0.06, Q + 3.16, 0.03, 0.085 + 0.005 * (k % 2), gd, ('+y',))
        for z in (0.5, 1.7, 2.75): f.box(A, c0, c1, Q + z, Q + z + 0.13, 0.085, 0.12, gd, ('+y',))
        f.box(A, s - 0.09 if sg < 0 else s, s if sg < 0 else s + 0.09, Q, z1 + 0.12, 0.0, 0.06, C['hvitk'], ('+y',))
    f.box(A, a - 0.09, b + 0.09, z1, z1 + 0.14, 0.0, 0.08, C['hvitk'], ('+y',)); lystavle(A, f, 4.4, 3.42, 6.4, 0.68, 'SMÅBÅTVERFT', 0.60, C['hvit'], C['svart']); [lampe(A, f, s, Q + 4.25, C['svart'], C['lampe']) for s in (3.2, 5.6)]
    nedlop(A, f, 0.12, Q + 5.4, Q, C['galvd'], 0.1, 0.1); nedlop(A, f, 8.68, Q + 5.4, Q, C['galvd'], 0.1, 0.1); pipe(A, -8.4, 24.6, Q + 6.8, Q + 10.9, 0.75, m('tegl', (0.41, 0.20, 0.15), 0.1, 'betong', 0.12), C['svart'])
    # the grey shed against it: open to the sea in its lower half, boards and iron
    k = lambda s: Q + 4.3 - 1.5 * s / 7.2; Vs, _ = M.hus(x1, x1 + 7.2, 16.0, 30.0, 2.8, 0, 'y', 'staa', gr, None, C['bjelke'], {'f': [('x', 2.9, 0.0, 4.6, 2.5), ('v', 6.2, 1.2, 1.0, 0.9, (2, 2))], 'h': [('v', 3.0, 1.2, 1.2, 0.9, (3, 2)), ('v', 6.0, 1.2, 1.2, 0.9, (3, 2)), ('l', 10.6, 0.0, 2.6, 2.4, gr[2])]}, vegger='fhb', seed=62, topp={'f': k, 'b': lambda s: Q + 2.8 + 1.5 * s / 7.2}, damp=0.6)
    R = Acc('v_pult'); X = x1 + 7.2; takflate(R, (X + 0.3, 15.6, Q + 2.78), (X + 0.3, 30.4, Q + 2.78), (x1, 15.6, Q + 4.35), (x1, 30.4, Q + 4.35), 'bolge', bl, rr, C['mork'], rows=3); beam(R, (X + 0.3, 15.58, Q + 2.77), (x1, 15.58, Q + 4.34), 0.03, 0.2, C['bjelke']); ut(R, M.takvaer(Q + 2.8, Q + 4.3, 8, 0.15))
    fs = Vs['f']; fs.pl(A, 0.6, 5.2, Q, Q + 2.5, -4.0, C['mork']); [A.poly([fs.P(s, Q, 0), fs.P(s, Q, -4.0), fs.P(s, Q + 2.5, -4.0), fs.P(s, Q + 2.5, 0)], C['inne'], fs.u * g) for s, g in ((0.6, 1), (5.2, -1))]; A.poly([fs.P(0.6, Q + 2.5, 0), fs.P(5.2, Q + 2.5, 0), fs.P(5.2, Q + 2.5, -4.0), fs.P(0.6, Q + 2.5, -4.0)], C['inne'], (0, 0, -1)); A.poly([fs.P(0.6, Q + 0.01, 0), fs.P(5.2, Q + 0.01, 0), fs.P(5.2, Q + 0.01, -4.0), fs.P(0.6, Q + 0.01, -4.0)], C['spon'], (0, 0, 1))
    beam(A, fs.P(2.9, Q, 0.02), fs.P(2.9, Q + 2.5, 0.02), 0.16, 0.16, C['bjelke'], (0, 1, 0)); beam(A, fs.P(0.9, Q + 0.86, -1.6), fs.P(4.9, Q + 0.86, -1.6), 0.6, 0.1, C['trev']); fs.box(A, 3.3, 4.1, Q, Q + 1.7, -2.4, -1.9, C['groennp']); [beam(A, fs.P(1.0 + 0.16 * q, Q + 1.9 + 0.12 * (q % 2), -0.4), fs.P(1.05 + 0.16 * q, Q + 1.9 + 0.12 * (q % 2), -3.8), 0.14, 0.04, C['endeved']) for q in range(9)]
    # the hull in frame, her stem to the sea, on her blocks with shores and staging
    H = Acc('v_spant'); W_ = Acc('v_stott'); spanteskrog(H, W_, 10.6, 3.5, 1.9, 1.0, rr); X_ = sted(8.4, 17.6, Q + 0.62, -math.pi / 2 - 0.04); utM(H, X_); utM(W_, X_)
    S_ = Acc('v_still'); stillpaler(S_, -4.0, 4.4, 0.0, 0.0, 1.25, rr, 1); utM(S_, sted(6.0, 17.4, Q, -math.pi / 2)); M.S.boks(5.0, 12.0, 11.5, 23.5, Q, Q + 3.6); G = Acc('v_spon'); flekk(G, 8.4, 17.6, 3.7, 6.2, C['spon'], rr); ut(G, dekk)
    # the boat on the second slip: 10.5 m, white over red, half her side burnt off and primed, hauled up on her cradle
    H = Acc('v_baat'); L_, D_ = 10.4, 2.35; R_, st = skrog(H, L_, 3.6, D_, 1.05, (C['bunnrod'], C['hvit'], C['hvitk'], C['trev']), 16, 0.5, 0.10, 0.34, 0.2, (0.42, 0.2), 2.6, C['trev']); ror_propell(H, L_, 1.05, 0.5, C['bunnrod']); styrhus(H, -3.6, -1.5, 0.95, D_ - 0.42, 2.05, C['hvitk'], C['trev']); tau(H, [(2.2, 0, D_ - 0.4), (2.2, 0, D_ + 4.4)], 0.07, C['endeved'], 7); tau(H, [(2.2, 0, D_ + 0.6), (-0.9, 0, D_ + 2.6)], 0.05, C['endeved'], 6); [tau(H, [(2.2, 0, D_ + 4.2), (a_, s_ * 1.5, D_ + 0.1)], 0.010, C['svart'], 3) for a_, s_ in ((1.2, 1), (1.2, -1), (4.9, 0))]; abox(H, 0.2, 1.7, -0.7, 0.7, D_ - 0.45, D_ + 0.05, C['trev']); acyl(H, (3.2, -0.3, D_ - 0.1), (3.2, 0.3, D_ - 0.1), 0.17, lambda z: C['groennp'], 10)
    yb = 20.8; pt = math.atan(SLOPE); X_ = Matrix.Translation((-29.3, yb, slz(yb) + 0.62)) @ Matrix.Rotation(math.pi / 2, 4, 'Z') @ Matrix.Rotation(-pt, 4, 'Y'); utM(H, X_, veggvaer(0.0, D_ + 3.0, 0.8, 1.02, 1.0, 44, 0.35)); H = Acc('v_vogn2'); vogn(H, 8.0, 2.7, C['bjelke']); utM(H, Matrix.Translation((-29.3, yb, slz(yb))) @ Matrix.Rotation(-pt * -1, 4, 'X')); M.S.boks(-31.4, -27.2, 15.0, 27.0, Q - 1.5, Q + 4.0)
    S_ = Acc('v_still2'); stillpaler(S_, -3.6, 3.6, 0.0, 0.0, 1.0, rr, 1); utM(S_, sted(-31.9, 20.6, Q, math.pi / 2)); lad = Acc('v_stigen'); [tau(lad, [(-27.35 + s * 0.2, 19.0, slz(19) - 0.2), (-27.95 + s * 0.2, 19.6, Q + 1.9)], 0.028, C['trev'], 4) for s in (-1, 1)]; [tau(lad, [(-27.55 - 0.6 * t, 19.0 + 0.6 * t, slz(19) - 0.2 + (Q + 2.1 - slz(19)) * t), (-27.15 - 0.6 * t, 19.0 + 0.6 * t, slz(19) - 0.2 + (Q + 2.1 - slz(19)) * t)], 0.02, C['trev'], 4) for t in [0.1 * k for k in range(1, 10)]]; ut(lad)
    # the winch at the head of the slip in its little red house, the rollers the wire runs over
    Vw, _ = M.hus(SLX - 1.5, SLX + 1.5, 31.2, 33.7, 2.2, 0.75, 'x', 'staa', ro, ('bolge', bl), C['hvitk'], {'f': [('k', 1.5, 0.05, 0.9, 1.0), ('v', 2.55, 1.15, 0.5, 0.6, (2, 1))], 'h': [('d', 1.25, 0.05, 0.85, 1.9, gd)]}, seed=63, cc=0.2)
    for y in (29.6, 25.0): acyl(A, (SLX - 0.18, y, slz(y) + 0.02), (SLX + 0.18, y, slz(y) + 0.02), 0.07, lambda z: C['rustj'], 9)
    # planks drying, logs, the steam box, a boat upside down, the tin shed, a boat under her tarpaulin, what gathers in a yard
    plankestabel(T, 15.6, 13.4, 6.0, 9, rr, 0.03, 1.3); plankestabel(T, 15.7, 15.4, 5.4, 6, rr, -0.02, 1.2); stokker(T, 16.4, 18.6, 6.2, rr, 4, 0.06); derrick(A, -16.1, 11.2, 11.5, rr)
    abox(A, 13.6, 18.6, 21.2, 21.75, Q + 0.75, Q + 1.25, C['trev'], ()); [lift_bukk(A, x, 21.47, math.pi / 2, C['trev']) for x in (14.4, 17.8)]; M.fat(T, 13.2, 21.5, C['rustj']); tau(A, [(13.2, 21.5, Q + 0.9), (13.2, 21.5, Q + 1.2), (13.6, 21.5, Q + 1.0)], 0.05, C['rustj'], 6)
    H = Acc('v_snu'); skrog(H, 5.2, 1.7, 0.62, 0.2, (C['trev'], C['trev'], C['trev'], C['bjelke']), 10, hekk=0.06, keel=0.08, rake=0.22, sheer=(0.5, 0.35), full=2.0); utM(H, Matrix.Translation((23.6, 12.6, Q + 1.15)) @ Matrix.Rotation(0.12, 4, 'Z') @ Matrix.Rotation(math.pi, 4, 'X')); [lift_bukk(A, x, 12.6, math.pi / 2, C['trev']) for x in (22.2, 25.0)]
    H = Acc('v_pres'); R_, st = skrog(H, 7.6, 2.6, 1.55, 0.6, (C['bunnblaa'], C['hvit'], C['gelhvit'], C['trev']), 14, hekk=0.7, keel=0.18, full=2.6); X_ = sted(30.0, 16.4, Q + 0.6, -math.pi / 2 + 0.05); presenning(H, R_, C['pregronn'], 0.95, rr); utM(H, X_); paa_stotter(A, R_, X_, (0.25, 0.7), C['rustj']); M.S.boks(28.4, 31.6, 12.0, 20.6, Q, Q + 3.4)
    Vb, _ = M.hus(20.6, 25.4, 17.4, 22.6, 2.4, 0.9, 'y', 'staa', ro, ('bolge', bl), C['hvitk'], {'f': [('d', 1.3, 0.05, 0.95, 1.95, gd), ('v', 3.4, 1.05, 1.0, 0.9, (3, 2))], 'v': [('v', 2.6, 1.05, 1.0, 0.9, (3, 2))]}, seed=64, moss=0.2)
    M.varebil(T, 4.2, 27.0, (0.32, 0.36, 0.40), -1); [M.fat(T, x, y, mt) for x, y, mt in ((-3.9, 15.3, C['fat']), (-3.2, 15.5, C['rustj']), (-3.7, 14.6, C['fat']), (20.1, 18.6, C['rustj']))]; plankestabel(T, -10.4, 31.9, 5.0, 4, rr, 0.0, 1.0)
    for x, y, r_, a_ in ((-0.4, 10.0, 0.3, 0.2), (0.4, 10.4, 0.22, 1.1), (11.6, 9.6, 0.25, 0.4)): kveil(T, (x, y, Q), r_, C['tau_'], 4, 0.022, rr, 2)
    for x, y in ((-0.2, 12.0), (0.9, 12.4), (13.0, 9.4)): M.slange(T, x, y, rr, C['rustj'])
    [obox(T, (18.6 + 0.45 * k, 9.9 + 0.15 * (k % 2), Q + 0.12), (0.22, 0.02, 0), (0, 0.5, 0), (0, 0, 0.12), C['trev'], ('-z',)) for k in range(4)]; anker(T, 26.4, 10.0, 0.5); propell(T, 12.7, 11.0); garnhaug(T, (31.8, 9.6, Q), 1.3, 0.9, 0.7, rr, C['garn'], C['tau_'], C['flott'], 8, 2, 0.06, True); [blaase(T, (30.6 + 0.4 * k, 8.8 + 0.2 * (k % 2), Q + 0.2), 0.2, C['blaaseo'], C['blaaset']) for k in range(3)]
    ut(A); return dict(sign=[13.0, 16.8, Q + 2.0, Q + 3.9, -9.2])

def vogn(A, l, g, mt, b=None):
    """a slip's cradle in its own frame: x across, y along the ways, z from the rails' top: two sills on wheels, cross timbers, the keel's blocks,
    the arms that hold her sides"""
    b = b or g + 1.0
    for s in (-1, 1):
        x = s * g / 2 * 0.92; beam(A, (x, -l / 2, 0.30), (x, l / 2, 0.30), 0.24, 0.24, mt)
        for k in range(4): y = -l / 2 + 0.5 + (l - 1.0) * k / 3; acyl(A, (x - 0.16, y, 0.14), (x + 0.16, y, 0.14), 0.15, lambda z: C['rustj'], 10)
    n = max(3, round(l / 1.9))
    for k in range(n): y = -l / 2 + 0.35 + (l - 0.7) * k / (n - 1); beam(A, (-b / 2, y, 0.49), (b / 2, y, 0.49), 0.22, 0.16, mt); obox(A, (0, y, 0.59), (0.3, 0, 0), (0, 0.13, 0), (0, 0, 0.03), C['trev'], ('-z',))
    for y in (-l * 0.36, -l * 0.08, l * 0.22):
        for s in (-1, 1): x = s * (b / 2 - 0.12); beam(A, (x, y, 0.4), (x, y, 3.0), 0.14, 0.14, mt, (0, 1, 0)); beam(A, (x, y, 2.62), (x, y, 3.02), 0.17, 0.17, C['hvitk'], (0, 1, 0)); beam(A, (x, y, 2.75), (x, y, 2.88), 0.18, 0.18, C['rodt'], (0, 1, 0)); beam(A, (x, y, 1.0), (s * (b / 2 - 0.75), y, 0.55), 0.09, 0.09, mt, (0, 1, 0)); obox(A, (x - s * 0.12, y, 1.75), (0.05, 0, 0), (0, 0.22, 0), (0, 0, 0.3), C['gummi'])

def presenning(A, R, mt, h, rr):
    """a tarpaulin over the hull: from a ridge pole down over her sides in folds"""
    n = len(R) - 1; zt = max(r[-1][2] for r in R); prev = None
    for i in range(n + 1):
        x, y, z = R[i][-1]; q = 0.05 * math.sin(i * 2.4); t = i / n; top = zt + h * (0.75 + 0.25 * math.sin(math.pi * min(1, 0.2 + t))) ; row = [V((x, s * (y + 0.07 + q * abs(s)) if abs(s) == 1 else s * (y * 1.02), zz)) for s, zz in ((-1, z - 0.55 + q), (-1, z + 0.05), (-0.5, (z + top) / 2 - 0.10 + q), (0, top + q * 0.4), (0.5, (z + top) / 2 - 0.10 - q), (1, z + 0.05), (1, z - 0.55 - q))]
        if prev: [A.poly([prev[k], row[k], row[k + 1], prev[k + 1]], mt, (0, -1 if k < 3 else 1, 0.6)) for k in range(6)]
        if i in (0, n): A.poly(row, mt, (-1 if i == 0 else 1, 0, 0))
        prev = row

def anker(A, x, y, a):
    c = V((x, y, Q)); u = V((math.cos(a), math.sin(a), 0)); w = V((-u.y, u.x, 0)); mt = C['rustj']; tau(A, [c + V((0, 0, 0.10)), c + u * 1.5 + V((0, 0, 0.16))], 0.05, mt, 6); tau(A, [c + w * 0.62 + u * 0.35 + V((0, 0, 0.12)), c + w * 0.3 - u * 0.05 + V((0, 0, 0.09)), c - w * 0.3 - u * 0.05 + V((0, 0, 0.09)), c - w * 0.62 + u * 0.35 + V((0, 0, 0.12))], 0.055, mt, 6); atorus(A, c + u * 1.58 + V((0, 0, 0.16)), (0, 0, 1), 0.09, 0.02, lambda q: mt, 10, 5); tau(A, [c + u * 1.35 + V((0, 0, 0.02)), c + u * 1.35 + V((0, 0, 0.85))], 0.035, mt, 5)

def propell(A, x, y, r=0.55):
    c = V((x, y, Q + 0.14)); acyl(A, c - V((0, 0, 0.14)), c + V((0, 0, 0.2)), 0.13, lambda z: C['bronse'], 10)
    for k in range(4): a = math.pi / 2 * k; u = V((math.cos(a), math.sin(a), 0)); w = V((-u.y, u.x, 0.45)).normalized(); [A.poly([c + u * 0.1 + V((0, 0, o)), c + u * r * 0.6 + w * r * 0.34 + V((0, 0, o)), c + u * r + V((0, 0, o)), c + u * r * 0.6 - w * r * 0.34 + V((0, 0, o))], C['bronse'], (0, 0, s)) for o, s in ((0.01, 1), (-0.01, -1))]


# ---------- w: the new small yard ----------
def bygg_w():
    A = Acc('w_del'); T = M.S.T; rr = random.Random(42); st = m('staalgraa', (0.66, 0.68, 0.69), 0.35, 'jern', 0.015); bd = m('staalblaa', (0.10, 0.27, 0.50), 0.35, 'jern', 0.02); tk = m('staaltak', (0.30, 0.32, 0.33), 0.3, 'plate', 0.02); hv = m('staalhvit', (0.86, 0.87, 0.87), 0.35, 'jern', 0.01); pd = m('dorgraa', (0.72, 0.74, 0.75), 0.35); mk = m('staalmork', (0.17, 0.19, 0.21), 0.3, 'jern', 0.02)
    x0, x1, y0, y1 = -14.6, 5.4, 12.0, 32.4; ph = 8.6; ds, dw, dh = 6.6, 7.0, 6.8
    Vm, zr = M.hus(x0, x1, y0, y1, ph, 2.0, 'y', 'staal', [st], ('fals', tk), hv, {'f': [('x', ds, 0.0, dw, dh), ('d', 12.4, 0.05, 1.0, 2.1, pd, (0.6, 0.7, 1.1), False), ('v', 14.7, 1.1, 2.0, 1.2, (2, 1)), ('v', 17.6, 1.1, 2.0, 1.2, (2, 1)), ('v', 14.7, 4.2, 2.0, 1.2, (2, 1)), ('v', 17.6, 4.2, 2.0, 1.2, (2, 1))], 'h': [('v', 2.2 + 3.0 * k, 4.2, 2.0, 1.2, (2, 1)) for k in range(3)] + [('v', 2.2, 1.1, 2.0, 1.2, (2, 1)), ('l', 13.5, 0.0, 4.0, 4.2, pd)],
        'v': [('v', 3.0 + 3.6 * k, 5.6, 2.8, 1.0, (4, 1)) for k in range(5)], 'b': [('l', 10.0, 0.0, 5.0, 5.0, pd)]}, seed=71, sokkel=(0.55, C['sokkelgraa']), damp=0.80, lys=1.03, moss=0.0, renne=C['galv'])
    f = Vm['f']; w_ = Vm['v']; f.box(A, 0.0, f.L, Q + ph - 0.55, Q + ph - 0.1, 0.0, 0.07, bd, ('+y',)); w_.box(A, 0.0, w_.L, Q + ph - 0.55, Q + ph - 0.1, 0.0, 0.07, bd, ('+y',)); Vm['h'].box(A, 0.0, Vm['h'].L, Q + ph - 0.55, Q + ph - 0.1, 0.0, 0.07, bd, ('+y',))
    # the big door stands open: the light room, the boat on her stands inside with her stern out
    rom(A, f, ds, dw, dh, 13.0, bd); H = Acc('w_inne'); L_ = 11.0; R_, _ = skrog(H, L_, 3.9, 2.5, 1.15, (C['bunnrod'], C['hvit'], C['gelblaa'], C['hvit']), 14, 0.45, 0.8, 0.3, 0.15, (0.34, 0.08), 3.0, C['gelgraa']); ror_propell(H, L_, 1.15, 0.5, C['bunnrod']); styrhus(H, -0.6, 2.6, 1.35, 2.2, 2.3, C['gelhvit'], C['hvit'], mast=0.9); X_ = sted(x0 + ds, 19.4, Q + 0.7, math.pi / 2); utM(H, X_); paa_stotter(A, R_, X_, (0.12, 0.4, 0.7))
    f.box(A, ds - dw / 2 - 0.35, ds + dw / 2 + 0.35, Q + dh - 0.02, Q + dh + 0.55, 0.0, 0.32, mk, ('+y',)); M.baldakin(A, f, 11.3, 19.6, Q + 3.0, 1.4, bd, C['galv']); lystavle(A, f, 14.6, 6.05, 9.2, 1.45, 'SMÅBÅTVERFT', 1.0, bd, C['hvit'], 0.10)
    for s in (ds - 4.4, ds + 4.4, 18.8): f.box(A, s - 0.22, s + 0.22, Q + 5.5, Q + 5.75, 0.0, 0.26, C['svart'], ('+y',)); f.box(A, s - 0.19, s + 0.19, Q + 5.48, Q + 5.5, 0.03, 0.24, C['lampe'])
    for s in (0.35, 19.7): nedlop(A, f, s, Q + ph - 0.15, Q, C['galv'], 0.12, 0.42)
    skap(A, f, 11.0, Q + 0.9, 0.7, 1.1, 0.28, C['galv'], C['svart']); [acyl(A, f.P(s, Q, 0.5), f.P(s, Q + 1.0, 0.5), 0.09, lambda z: C['gul'], 9) for s in (ds - dw / 2 - 0.4, ds + dw / 2 + 0.4)]; [acyl(A, (x, y1 - 5.0, zr - 0.4), (x, y1 - 5.0, zr + 1.0), 0.32, lambda z: C['galv'], 10) for x in (-8.0, -2.0)]
    lofter(A)
    # three boats on their stands along the yard, their bows to the sea; one shrunk in white plastic
    def baat(x, y, l, bm, d, bunn, side, hus_, a, pre=None, dekk_=None):
        H = Acc('w_b%d' % int(x)); R_, _ = skrog(H, l, bm, d, d * 0.42, (bunn, C['hvit'], side, C['hvit']), 14, 0.35, 0.82, 0.22, 0.17, (0.42, 0.06), 2.8, dekk_ or C['gelgraa']); zk = Q + 0.75; X_ = sted(x, y, zk, -math.pi / 2 + a)
        if pre: presenning(H, R_, pre, 1.5, rr)
        else: styrhus(H, *hus_, C['gelhvit'], C['hvit'], mast=1.3); tau(H, [(l * 0.40, -0.35, d * 1.25), (l * 0.40, -0.35, d * 1.25 + 0.7), (l * 0.49, 0, d * 1.38 + 0.7), (l * 0.40, 0.35, d * 1.25 + 0.7), (l * 0.40, 0.35, d * 1.25)], 0.022, C['galv'], 5); acyl(H, (-l * 0.32, -bm * 0.38, d * 1.0), (-l * 0.32, -bm * 0.38, d + 0.75), 0.16, lambda z: C['galvd'], 10); abox(H, -l * 0.30, -l * 0.12, -0.5, 0.5, d * 0.8, d * 0.98, C['gelhvit'])
        ror_propell(H, l, d * 0.42, 0.36, bunn); utM(H, X_, veggvaer(0.0, d + 2.0, 0.86, 1.02, 1.0, 45, 0.15)); paa_stotter(A, R_, X_, (0.16, 0.44, 0.72)); M.S.boks(x - bm / 2 - 0.4, x + bm / 2 + 0.4, y - l / 2, y + l / 2, Q, zk + d + 1.8)
    baat(10.4, 16.2, 9.8, 3.4, 1.95, C['bunnblaa'], C['gelhvit'], (0.2, 2.5, 1.15, 1.75, 2.0), 0.03); baat(15.6, 15.4, 8.2, 2.9, 1.65, C['bunnrod'], C['gelgraa'], (-1.9, 0.0, 0.9, 1.4, 1.9), -0.04); baat(20.6, 16.4, 10.6, 3.6, 2.1, C['bunnsvart'], C['gelhvit'], (0, 0, 0, 0, 0), 0.02, C['preshvit'])
    # what a yard of today has about it: containers, tanks, bottles, a skip, trestles, a scissor lift, pallets, the washer by the dock
    B_ = Acc('w_cont'); M.container(B_, (9.0, 30.6, Q), 'x', 'contb'); M.container(B_, (9.0, 28.0, Q), 'x', 'conth'); ut(B_, veggvaer(Q, Q + 3, 0.84, 1.03)); M.S.boks(8.9, 15.2, 27.9, 33.1, Q, Q + 2.7); [ibc(T, 27.2 + 1.35 * k, 14.2) for k in range(3)]; gassflasker(T, 6.6, 12.9); [M.palle(T, x, y, n, rr, a) for x, y, n, a in ((27.0, 12.2, 6, 0.04), (28.5, 12.3, 3, -0.03))]
    container_apen(T, 26.8, 18.6, rr); saksebukk(T, 5.6, 8.9); [lift_bukk(T, 24.4, 9.6 + 1.2 * k, 0.05, C['galv']) for k in range(2)]; beam(T, (24.3, 9.4, Q + 0.92), (24.5, 11.0, Q + 0.92), 0.5, 0.04, C['trev'])
    M.varebil(T, 28.6, 9.6, (0.88, 0.88, 0.88), 1); M.varebil(T, 31.2, 9.4, (0.10, 0.27, 0.50), 1); vasker(T, HX + 5.6, HY + 3.2, rr); [M.fat(T, x, y, mt) for x, y, mt in ((-15.6, 14.2, C['fat']), (-15.6, 14.9, C['kasseb']), (6.4, 14.6, C['fat']))]; M.tralle(T, 7.4, 11.2, 0.6); M.slange(T, HX + 5.0, HY + 1.4, rr, C['taub']); [kasse(T, (6.9, 15.8 + 0.6 * k, Q), 0.1 * k, C['karb']) for k in range(3)]
    M.S.boks(HX - 5.6, HX - 4.2, 3.4, 23.2, Q, Q + 10.6); M.S.boks(HX + 4.2, HX + 5.6, 3.4, 23.2, Q, Q + 10.6); ut(A); return dict(sign=[26.4, 30.2, Q + 2.0, Q + 3.9, -7.0])

def rom(A, w, s, b, h, d, trim):
    """a hall's room behind its open door: white walls, the lamps in rows, the floor wet"""
    a, e = s - b / 2, s + b / 2; P = w.P; hw = m('innevegg', (0.42, 0.43, 0.42), 0.1); gv = m('innegolv', (0.30, 0.30, 0.29), 0.4); a2, e2, h2 = a - 0.9, e + 0.9, h + 0.7
    A.poly([P(a2, Q, -0.25), P(a2, Q, -d), P(a2, Q + h2, -d), P(a2, Q + h2, -0.25)], hw, w.u); A.poly([P(e2, Q, -0.25), P(e2, Q, -d), P(e2, Q + h2, -d), P(e2, Q + h2, -0.25)], hw, -w.u); A.poly([P(a2, Q + h2, -0.25), P(e2, Q + h2, -0.25), P(e2, Q + h2, -d), P(a2, Q + h2, -d)], C['mork'], (0, 0, -1)); A.poly([P(a2, Q + 0.006, 0), P(e2, Q + 0.006, 0), P(e2, Q + 0.006, -d), P(a2, Q + 0.006, -d)], gv, (0, 0, 1)); A.poly([P(a2, Q, -d), P(e2, Q, -d), P(e2, Q + h2, -d), P(a2, Q + h2, -d)], hw, w.n)
    for q in range(3): [w.box(A, c - 0.12, c + 0.12, Q + h2 - 0.18, Q + h2 - 0.1, -d * (0.2 + 0.3 * q) - 1.2, -d * (0.2 + 0.3 * q), C['lampe']) for c in (s - b * 0.28, s + b * 0.28)]
    for q in (a - 0.16, e): w.box(A, q, q + 0.16, Q, Q + h + 0.02, -0.3, 0.10, trim)
    [w.box(A, a2 + 0.02, a2 + 0.5, Q + z, Q + z + 0.05, -d + 0.6, -d * 0.45, C['galv']) for z in (0.9, 1.5, 2.1)]; [w.box(A, a2 + 0.05, a2 + 0.42, Q + 0.95 + 0.6 * (k % 3), Q + 1.25 + 0.6 * (k % 3), -d + 0.9 + 0.5 * k, -d + 1.25 + 0.5 * k, C[('rodt', 'kasseb', 'gul', 'groennp')[k % 4]]) for k in range(9)]

def lofter(A):
    """the boat hoist astride its dock: two sides of box girders on their legs, one bridge across at the landward end, four wheels, the engine and the
    controls on one side, the drums and the sheaves the slings hang from (the slings are the game's own, with the boat in them)"""
    g = C['loftb']; y0, y1 = LBEN; h = Q + 9.6; X = HB + 0.85
    for s in (-1, 1):
        x = HX + s * X
        for y in (y0, y1):
            beam(A, (x, y, Q + 1.0), (x, y, h), 0.52, 0.62, g, (0, 1, 0)); [acyl(A, (x + s * o - 0.17, y, Q + 0.68), (x + s * o + 0.17, y, Q + 0.68), 0.68, lambda z: C['dekk_'], 20) for o in (-0.27, 0.27)]; [acyl(A, (x + q - 0.02, y, Q + 0.68), (x + q + 0.02, y, Q + 0.68), 0.36, lambda z: C['gul'], 14) for q in (-0.46, 0.46)]; abox(A, x - 0.3, x + 0.3, y - 0.45, y + 0.45, Q + 1.3, Q + 1.6, g)
        beam(A, (x, y0 - 0.3, Q + 1.75), (x, y1 + 0.3, Q + 1.75), 0.40, 0.55, g); beam(A, (x, y0 - 0.8, h - 0.1), (x, y1 + 0.3, h - 0.1), 0.50, 0.75, g)
        for y in (y0, y1): d = 1 if y == y0 else -1; beam(A, (x, y, h - 2.0), (x, y + d * 1.9, h - 0.35), 0.24, 0.24, g, (1, 0, 0))
        tau(A, [(x + s * 0.27, y0, Q + 2.1), (x + s * 0.27, y0, h - 0.4), (x + s * 0.27, y1, h - 0.4)], 0.03, C['svart'], 5)
    beam(A, (HX - X, y1, h + 0.18), (HX + X, y1, h + 0.18), 0.55, 0.85, g, (0, 0, 1)); [beam(A, (HX + s * X, y1, h - 1.6), (HX + s * (X - 1.5), y1, h - 0.2), 0.24, 0.24, g, (0, 1, 0)) for s in (-1, 1)]
    x = HX + X; abox(A, x + 0.25, x + 1.25, 12.2, 15.4, Q + 1.55, Q + 2.95, C['hvitk'], ()); [abox(A, x + 1.25, x + 1.27, 12.4 + 0.2 * k, 12.5 + 0.2 * k, Q + 1.75, Q + 2.75, C['svart']) for k in range(14)]; acyl(A, (x + 0.7, 15.0, Q + 2.95), (x + 0.7, 15.0, Q + 3.9), 0.06, lambda z: C['rustj'], 7); abox(A, x + 0.25, x + 1.0, 9.6, 10.6, Q + 1.4, Q + 1.5, C['galvd'], ()); abox(A, x + 0.3, x + 0.55, 9.8, 10.4, Q + 2.2, Q + 2.9, C['galv'], ()); tau(A, [(x + 1.0, 9.6, Q + 1.5), (x + 1.0, 9.6, Q + 2.5), (x + 1.0, 10.6, Q + 2.5), (x + 1.0, 10.6, Q + 1.5)], 0.02, C['gul'], 5)
    tekst('50 T', 0.62, C['hvit'], (HX, y1 - 0.285, h + 0.17)); tekst('50 T', 0.5, C['hvit'], (x + 0.26, 18.4, h - 0.1), (math.pi / 2, 0, math.pi / 2)); acyl(A, (HX - X, y0, h + 0.3), (HX - X, y0, h + 0.55), 0.09, lambda z: C['orange'], 8)
LBEN = (4.6, 22.3)
def kassedel():
    """the drum a sling hangs from, one on each side: it runs along the girder (the game sets it over the boat); its pivot where the strap leaves it, the dock at +x"""
    A = Acc('kasse'); abox(A, -0.42, 0.02, -0.45, 0.45, -0.13, 0.80, C['svart'], ()); acyl(A, (0.0, -0.28, 0.0), (0.0, 0.28, 0.0), 0.24, lambda z: C['galvd'], 14); o = A.done(); o.name = 'YARD_KASSE'; return o

def container_apen(A, x, y, rr):
    """an open skip with scrap in it"""
    mt = C['groennp']; l, b, h = 4.2, 2.1, 1.3; P = lambda q, z: [(x + s * l / 2 * q, y + t * b / 2, Q + z) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    rings(A, [P(0.72, 0.12), P(1.0, h), P(1.02, h + 0.02), P(1.02, h + 0.10)], lambda i, k: mt, True, False); rings_in_ = [P(1.0, h + 0.10), P(0.96, h * 0.75)]; A.poly(rings_in_[1], C['skrap'], (0, 0, 1)); [obox(A, (x + rr.uniform(-1.5, 1.5), y + rr.uniform(-0.6, 0.6), Q + h * 0.8 + 0.1 * k), (rr.uniform(0.2, 0.8), rr.uniform(-0.3, 0.3), rr.uniform(-0.1, 0.3)), (0.05, 0.12, 0), (0, 0, 0.04), C[('skrap', 'trev', 'hvitk', 'staalpl')[k % 4]]) for k in range(9)]
    [abox(A, x + q - 0.05, x + q + 0.05, y - b / 2 - 0.05, y + b / 2 + 0.05, Q + 0.3, Q + h, mt, ()) for q in (-1.0, 0.0, 1.0)]

def saksebukk(A, x, y):
    """a scissor lift, folded"""
    o = C['orange']; abox(A, x - 1.1, x + 1.1, y - 0.55, y + 0.55, Q + 0.32, Q + 0.62, o, ()); [acyl(A, (x + a * 0.8, y + b * 0.42, Q + 0.22), (x + a * 0.8, y + b * 0.6, Q + 0.22), 0.22, lambda z: C['dekk_'], 12) for a in (-1, 1) for b in (-1, 1)]; [beam(A, (x - 0.9, y + s * 0.4, Q + 0.65 + 0.12 * k), (x + 0.9, y + s * 0.4, Q + 0.75 + 0.12 * k), 0.05, 0.08, C['galvd']) for s in (-1, 1) for k in range(3)]; abox(A, x - 1.15, x + 1.15, y - 0.58, y + 0.58, Q + 1.05, Q + 1.13, C['galvd'], ())
    H = [(x - 1.1, y - 0.55), (x + 1.1, y - 0.55), (x + 1.1, y + 0.55), (x - 1.1, y + 0.55)]; [tau(A, [(*h, Q + z) for h in H + H[:1]], 0.022, o, 5) for z in (1.65, 2.15)]; [tau(A, [(*h, Q + 1.1), (*h, Q + 2.15)], 0.022, o, 5) for h in H]

def vasker(A, x, y, rr):
    """the pressure washer with its lance and hose"""
    abox(A, x - 0.35, x + 0.35, y - 0.28, y + 0.28, Q + 0.18, Q + 0.85, C['gul'], ()); acyl(A, (x - 0.42, y - 0.2, Q + 0.17), (x + 0.42, y - 0.2, Q + 0.17), 0.17, lambda z: C['svart'], 12); tau(A, [(x + 0.3, y + 0.28, Q + 0.8), (x + 0.3, y + 0.5, Q + 1.05), (x - 0.3, y + 0.5, Q + 1.05), (x - 0.3, y + 0.28, Q + 0.8)], 0.02, C['svart'], 5); kveil(A, (x - 0.9, y - 0.6, Q), 0.35, C['svart'], 4, 0.016, rr, 2); tau(A, [(x + 0.42, y + 0.1, Q + 0.3), (x + 0.52, y - 0.1, Q + 1.4)], 0.018, C['galvd'], 5)


# ---------- y: the big yard ----------
def gitter(A, p0, p1, w0, w1, n, r, mt, up=(0, 1, 0)):
    """a lattice girder from p0 to p1: four chords, w0 to w1 wide, with the laces between them"""
    p0, p1 = V(p0), V(p1); d = (p1 - p0).normalized(); s = d.cross(V(up)).normalized(); u = s.cross(d); C4 = ((-1, -1), (1, -1), (1, 1), (-1, 1)); P = lambda t, c: p0 + (p1 - p0) * t + (s * c[0] + u * c[1]) * ((w0 + (w1 - w0) * t) / 2)
    for c in C4: beam(A, P(0, c), P(1, c), r * 2, r * 2, mt, tuple(u))
    for k in range(n):
        for i in range(4): a, b = C4[i], C4[(i + 1) % 4]; tau(A, [P(k / n, a if (k + i) % 2 else b), P((k + 1) / n, b if (k + i) % 2 else a)], r * 0.62, mt, 4); (k % 2 == 0) and tau(A, [P(k / n, a), P(k / n, b)], r * 0.55, mt, 4)

def havnekran(A, x, y, a):
    """the yard's crane: a portal on its rails, the machine house and the cab turning on it, a lattice boom with its stays, wire and hook"""
    g = C['kranf']; h0 = Q + 9.0; dk = C['svart']
    for sx in (-1, 1):
        for sy in (-1, 1): beam(A, (x + sx * 3.4, y + sy * 2.3, Q + 0.9), (x + sx * 1.7, y + sy * 1.7, h0 - 0.4), 0.55, 0.55, g, (0, 1, 0)); abox(A, x + sx * 3.4 - 0.8, x + sx * 3.4 + 0.8, y + sy * 2.3 - 0.25, y + sy * 2.3 + 0.25, Q + 0.35, Q + 0.95, g, ()); [acyl(A, (x + sx * 3.4 + q, y + sy * 2.3 - 0.1, Q + 0.3), (x + sx * 3.4 + q, y + sy * 2.3 + 0.1, Q + 0.3), 0.29, lambda z: C['rustj'], 12) for q in (-0.5, 0.5)]
        beam(A, (x + sx * 2.65, y - 2.05, Q + 5.0), (x + sx * 2.65, y + 2.05, Q + 5.0), 0.3, 0.35, g)
    for sy in (-1, 1): beam(A, (x - 2.65, y + sy * 2.02, Q + 5.0), (x + 2.65, y + sy * 2.02, Q + 5.0), 0.3, 0.35, g)
    abox(A, x - 2.2, x + 2.2, y - 2.2, y + 2.2, h0 - 0.5, h0, g, ()); acyl(A, (x, y, h0), (x, y, h0 + 0.7), 1.55, lambda z: dk, 22); u = V((math.cos(a), math.sin(a), 0)); w = V((-u.y, u.x, 0)); P = lambda f, s, z: V((x, y, h0 + 0.7 + z)) + u * f + w * s
    obox(A, P(-0.6, 0, 0.2), u * 3.6, w * 1.7, V((0, 0, 0.2)), g, ()); obox(A, P(-2.2, 0, 1.75), u * 1.9, w * 1.55, V((0, 0, 1.35)), C['hvitk'], ()); obox(A, P(-2.2, 0, 3.16), u * 2.0, w * 1.65, V((0, 0, 0.06)), g, ()); obox(A, P(-3.9, 0, 0.9), u * 0.5, w * 1.5, V((0, 0, 0.75)), C['betl'], ())
    obox(A, P(1.7, 1.45, 1.5), u * 0.85, w * 0.7, V((0, 0, 1.05)), g, ()); obox(A, P(2.56, 1.45, 1.65), u * 0.02, w * 0.6, V((0, 0, 0.75)), C['ruteglass'], ()); [obox(A, P(1.9, 1.45 + s * 0.71, 1.75), u * 0.5, w * 0.015, V((0, 0, 0.6)), C['ruteglass'], ()) for s in (-1, 1)]
    top = P(-0.8, 0, 9.0); [beam(A, P(0.6, s * 1.1, 0.4), top + w * s * 0.35, 0.22, 0.22, g, tuple(w)) for s in (-1, 1)]; [beam(A, P(-2.9, s * 1.1, 3.2), top + w * s * 0.35, 0.18, 0.18, g, tuple(w)) for s in (-1, 1)]; acyl(A, top - w * 0.6, top + w * 0.6, 0.35, lambda z: dk, 12)
    e = P(2.2 + 27.0 * math.cos(0.92), 0, 1.0 + 27.0 * math.sin(0.92)); gitter(A, P(2.2, 0, 0.8), e, 1.5, 0.6, 15, 0.055, g, tuple(w)); [tau(A, [top + w * s * 0.3, e + w * s * 0.15], 0.022, dk, 4) for s in (-1, 1)]; [tau(A, [top + w * s * 0.3, P(-3.8, s * 1.0, 1.6)], 0.03, dk, 4) for s in (-1, 1)]
    acyl(A, e - w * 0.3, e + w * 0.3, 0.42, lambda z: dk, 14); hk = V((e.x, e.y, Q + 13.0)); [tau(A, [e + w * s * 0.12 + u * 0.35, hk + w * s * 0.12 + u * 0.35], 0.02, dk, 4) for s in (-1, 1)]; obox(A, hk + u * 0.35 - V((0, 0, 0.35)), u * 0.16, w * 0.25, V((0, 0, 0.42)), C['gul'], ()); atorus(A, hk + u * 0.35 - V((0, 0, 1.05)), tuple(w), 0.26, 0.07, lambda q: dk, 14, 6, -2.4, 2.2)
    for k in range(18): z = Q + 0.6 + 0.48 * k; t = (z - Q) / 9.0; xx = x + 3.4 - 1.7 * t; tau(A, [(xx + 0.32, y - 2.35 + 0.6 * t, z), (xx + 0.32, y - 1.95 + 0.6 * t, z)], 0.018, C['galv'], 4)

def seksjon(A, x, y, l, b, h, mt, rr, a=0.0):
    """a section of a ship on its supports: the outer skin curved up at the bilge, the frames and stringers showing in its cut end and top"""
    u = V((math.cos(a), math.sin(a), 0)); w = V((-u.y, u.x, 0)); P = lambda s, t, z: V((x, y, Q + 0.7 + z)) + u * s + w * t; prof = [(-b / 2, h), (-b / 2, 0.9), (-b / 2 + 0.25, 0.35), (-b / 2 + 0.8, 0.0), (b / 2, 0.0)]
    for (t0, z0), (t1, z1) in zip(prof, prof[1:]):
        for s0, s1 in ((-l / 2, 0), (0, l / 2)): nn = w * (-(z0 - z1)) + V((0, 0, -(t1 - t0))); A.poly([P(s0, t0, z0), P(s1, t0, z0), P(s1, t1, z1), P(s0, t1, z1)], mt, nn); A.poly([P(s0, t0 + 0.02, z0 + 0.02), P(s1, t0 + 0.02, z0 + 0.02), P(s1, t1 + 0.02, z1 + 0.02), P(s0, t1 + 0.02, z1 + 0.02)], mt, -nn)
    n = max(3, round(l / 0.8))
    for k in range(n + 1): s = -l / 2 + l * k / n; obox(A, P(s, -b / 2 + 0.22, h / 2 + 0.3), u * 0.012, w * 0.2, V((0, 0, h / 2 - 0.3)), mt, ()); obox(A, P(s, 0.2, 0.42), u * 0.012, w * (b / 2 - 0.25), V((0, 0, 0.42)), mt, ())
    obox(A, P(0, 0.2, 0.86), u * (l / 2), w * (b / 2 - 0.25), V((0, 0, 0.012)), mt, ()); [obox(A, P(0, -b / 2 + 0.12, z), u * (l / 2), w * 0.1, V((0, 0, 0.01)), mt, ()) for z in [1.3 + 0.6 * k for k in range(int((h - 1.3) / 0.6) + 1)]]
    for s in (-l * 0.36, l * 0.36): [obox(A, P(s, t, -0.35), u * 0.16, w * 0.35, V((0, 0, 0.35)), C['bjelke'], ()) for t in (-b * 0.2, b * 0.36)]

def bygg_y():
    A = Acc('y_del'); T = M.S.T; rr = random.Random(43); ly = m('elementlys', (0.80, 0.82, 0.83), 0.35, 'jern', 0.015); fu = m('elementfuge', (0.55, 0.57, 0.58), 0.2); bl = m('elementblaa', (0.09, 0.20, 0.36), 0.35, 'jern', 0.02); tk = m('takgraa', (0.32, 0.34, 0.35), 0.25, 'plate', 0.02); pd = m('dorgraa', (0.72, 0.74, 0.75), 0.35); mk = m('staalmork', (0.17, 0.19, 0.21), 0.3, 'jern', 0.02)
    x0, x1, y0, y1 = -14.0, 26.0, 12.0, 32.4; h = 14.2; ds, dw, dh = 12.6, 12.0, 11.2
    Vm, zr = M.hus(x0, x1, y0, y1, h, 1.5, 'x', 'elem', [ly, fu], ('fals', tk), bl, {'f': [('x', ds, 0, dw, dh), ('l', 27.4, 0, 8.0, 8.4, pd), ('d', 21.0, 0.05, 1.05, 2.15, pd, (0.6, 0.8, 1.05), False), ('d', 34.4, 0.05, 1.05, 2.15, pd, (0.6, 0.8, 1.05), False), ('v', 37.4, 1.2, 2.6, 1.3, (3, 1)), ('v', 37.4, 4.6, 2.6, 1.3, (3, 1))], 'h': [('v', 3.0 + 3.6 * k, 9.6, 3.0, 1.2, (4, 1)) for k in range(5)] + [('v', 3.0 + 3.6 * k, 1.2, 2.4, 1.3, (3, 1)) for k in range(2)], 'v': [('v', 3.0 + 3.6 * k, 9.6, 3.0, 1.2, (4, 1)) for k in range(5)] + [('l', 14.0, 0, 5.0, 5.2, pd)], 'b': [('l', 12.0, 0, 8.0, 8.0, pd)] + [('v', 20.0 + 3.8 * k, 9.6, 3.0, 1.2, (4, 1)) for k in range(5)]},
        seed=81, sokkel=(1.0, C['sokkelgraa']), damp=0.80, lys=1.03, h=0.34, omr=bl, hjorne=bl, oh=0.3, og=0.25, cc=1.02, moss=0.0, renne=C['galv'])
    f = Vm['f']
    for q in Vm.values(): q.box(A, 0.0, q.L, Q + h - 0.95, Q + h - 0.1, 0.0, 0.07, bl, ('+y',))
    rom(A, f, ds, dw, dh, 15.0, bl); f.box(A, ds - dw / 2 - 0.4, ds + dw / 2 + 0.4, Q + dh - 0.02, Q + dh + 0.7, 0.0, 0.4, mk, ('+y',)); lystavle(A, f, 28.6, 9.35, 20.4, 2.5, 'STORBÅTVERFT', 1.82, bl, C['hvit'], 0.12); seksjon(A, x0 + ds, y0 + 7.5, 9.0, 8.0, 5.2, C['primer'], rr, math.pi / 2); [beam(A, (x0 + ds - dw / 2 - 0.8, y, Q + dh + 0.2), (x0 + ds + dw / 2 + 0.8, y, Q + dh + 0.2), 0.4, 0.6, C['kranf']) for y in (y0 + 5.0,)]
    for s in (3.4, ds + dw / 2 + 1.4, 33.2, 39.0): f.box(A, s - 0.28, s + 0.28, Q + 8.7, Q + 9.0, 0.0, 0.32, C['svart'], ('+y',)); f.box(A, s - 0.24, s + 0.24, Q + 8.68, Q + 8.7, 0.03, 0.30, C['lampe'])
    for s in (0.4, 20.2, 39.6): nedlop(A, f, s, Q + h - 0.15, Q, C['galv'], 0.12, 0.42)
    for x in (-8.0, 0.0, 8.0, 16.0): acyl(A, (x, 27.0, zr - 0.9), (x, 27.0, zr + 0.9), 0.4, lambda z: C['galv'], 12); acyl(A, (x, 27.0, zr + 0.9), (x, 27.0, zr + 1.05), 0.62, lambda z: C['galvd'], 12, r1=0.15)
    [acyl(A, f.P(s, Q, 0.55), f.P(s, Q + 1.1, 0.55), 0.11, lambda z: C['gul'], 9) for s in (ds - dw / 2 - 0.5, ds + dw / 2 + 0.5, 23.0, 31.8)]
    # the ship on her blocks: 34 m, her bottom red, her side half primed, the scaffold along her, the plastic round her stern
    H = Acc('y_skip'); L_, D_ = 34.0, 6.6; R_, st = skrog(H, L_, 8.8, D_, 3.7, (C['bunnrod'], C['hvit'], C['gelblaa'], C['hvit']), 22, 1.1, 0.78, 0.5, 0.15, (0.36, 0.06), 3.2, C['dorm'], C['hvitk']); ror_propell(H, L_, 3.7, 1.5, C['bunnrod'])
    for s in (-1, 1):                                              # what the painters have primed: patches along the side
        for i0, i1 in ((3, 6), (9, 11), (14, 16)):
            for i in range(i0, i1):
                p, q, r, t = R_[i][6], R_[i + 1][6], R_[i + 1][7], R_[i][7]; H.poly([(v[0], s * (v[1] + 0.012), v[2]) for v in (p, q, r, t)], C['primerg'], (0, s, 0))
    zd = D_ - 1.1; ov = C['hvitk']; abox(H, 1.0, 11.0, -3.4, 3.4, zd, zd + 2.6, ov, ()); abox(H, 2.4, 10.4, -2.9, 2.9, zd + 2.6, zd + 5.0, ov, ()); [abox(H, a_ - 0.35, a_ + 0.35, s * 3.41 - 0.01, s * 3.41 + 0.01, zd + 1.2, zd + 1.8, C['ruteglass'], ()) for a_ in (2.4, 4.4, 6.4, 8.4) for s in (-1, 1)]; [abox(H, a_ - 0.35, a_ + 0.35, s * 2.91 - 0.01, s * 2.91 + 0.01, zd + 3.6, zd + 4.2, C['ruteglass'], ()) for a_ in (3.6, 5.4, 7.2, 9.0) for s in (-1, 1)]
    styrhus(H, 4.4, 10.0, 3.1, zd + 5.0, 2.5, ov, C['hvit'], 0.5, 0); tau(H, [(5.6, 0, zd + 7.6), (5.6, 0, zd + 12.6)], 0.14, C['gul'], 8); tau(H, [(5.6, -1.6, zd + 10.4), (5.6, 1.6, zd + 10.4)], 0.07, C['gul'], 6); abox(H, 5.5, 5.9, -1.0, 1.0, zd + 11.3, zd + 11.5, C['hvit'], ()); acyl(H, (5.6, 0, zd + 8.8), (5.6, 0, zd + 9.6), 0.38, lambda z: C['hvit'], 10)
    for s in (-1, 1): tau(H, [(-15.4, s * 2.9, zd), (-15.0, s * 2.7, zd + 6.2), (-15.0, 0, zd + 6.4)], 0.2, C['gul'], 8); tau(H, [(-15.0, s * 2.7, zd + 6.0), (-11.0, s * 2.7, zd)], 0.12, C['gul'], 7)
    for z in (0.55, 1.1): tau(H, [(11.0, -3.3, zd + 2.6 + z), (1.0, -3.3, zd + 2.6 + z), (1.0, 3.3, zd + 2.6 + z), (11.0, 3.3, zd + 2.6 + z)], 0.025, ov, 5)
    abox(H, -9.0, -5.0, -1.6, 1.6, zd, zd + 0.8, C['dorm'], ()); acyl(H, (-2.4, -1.5, zd + 0.8), (-2.4, 1.5, zd + 0.8), 0.75, lambda z: C['groennp'], 14); acyl(H, (-1.0, 2.2, zd), (-1.0, 2.2, zd + 5.4), 0.55, lambda z: C['gelblaa'], 12)
    xs, ys, zk = -39.4, 19.8, Q + 1.35; X_ = sted(xs, ys, zk, math.pi); utM(H, X_, veggvaer(0.0, D_ + 8.0, 0.84, 1.02, 1.0, 46, 0.35)); M.S.boks(xs - 17.5, xs + 17.5, ys - 6.4, ys + 6.0, Q, zk + D_ + 5.0)
    for k in range(9):
        c = xs - 13.0 + 3.1 * k; abox(A, c - 0.35, c + 0.35, ys - 0.75, ys + 0.75, Q, Q + 1.0, C['bet'], ('-z',)); abox(A, c - 0.3, c + 0.3, ys - 0.6, ys + 0.6, Q + 1.0, zk - 0.0, C['trev'], ('-z',))
        if k in (1, 3, 5, 7): [abox(A, c - 0.45, c + 0.45, ys + s * 2.6 - 0.45, ys + s * 2.6 + 0.45, Q, Q + 1.1, C['bet'], ('-z',)) or obox(A, (c, ys + s * 2.6, Q + 1.42), (0.4, 0, 0), (0, 0.4, s * 0.12), (0, 0, 0.30), C['trev'], ()) for s in (-1, 1)]
    PL = [m('plast%d' % i, c_, 0.3) for i, c_ in enumerate(((0.70, 0.725, 0.72), (0.60, 0.63, 0.63), (0.76, 0.775, 0.76), (0.52, 0.58, 0.61)))]; B_ = Acc('y_still'); stillas(B_, xs - 14.0, xs + 12.5, ys - 4.75, 4, 1.15, 2.0, None, rr, (6, 10, 1, 4, PL), 1); stillas(B_, xs - 14.0, xs + 12.5, ys + 4.75, 4, 1.15, 2.0, None, rr, None, -1); ut(B_)
    for k in range(4):                                             # the stair tower at her end
        z = Q + 2.0 * k; [tau(A, [(xs + 12.7, ys - 5.9 + s * 0.35, z), (xs + 15.0, ys - 5.9 + s * 0.35, z + 2.0)], 0.03, C['galv'], 4) for s in (-1, 1)]; [abox(A, xs + 12.7 + 0.23 * q, xs + 12.95 + 0.23 * q, ys - 6.22, ys - 5.58, z + 0.2 * q, z + 0.2 * q + 0.03, C['galvd'], ()) for q in range(1, 10)]; tau(A, [(xs + 12.7, ys - 6.26, z + 1.0), (xs + 15.0, ys - 6.26, z + 3.0)], 0.022, C['galv'], 4)
    [tau(A, [(xs + a_, ys - 5.9 + s * 0.38, Q), (xs + a_, ys - 5.9 + s * 0.38, Q + 9.2)], 0.028, C['galv'], 4) for a_ in (12.6, 15.1) for s in (-1, 1)]
    # the crane, the offices, a low workshop behind the ship
    havnekran(A, -18.6, 7.3, -2.45); M.S.boks(-22.4, -14.8, 4.6, 10.0, Q, Q + 13.5)
    Vk, _ = M.hus(41.6, 57.4, 16.6, 30.4, 10.2, 0, 'x', 'elem', [mk, fu], None, bl, {'f': [('v', 1.35 + 1.5 * k, z, 1.42, 1.7, (1, 1)) for k in range(10) for z in (1.0, 4.4, 7.7) if not (z == 1.0 and k in (4, 5))] + [('d', 7.9, 0.05, 1.9, 2.3, C['ruteglass'], (1.7, 1.8, 0.3), False)], 'v': [('v', 1.6 + 1.6 * k, z, 1.5, 1.7, (1, 1)) for k in range(7) for z in (4.4, 7.7)], 'h': [('v', 1.6 + 1.6 * k, z, 1.5, 1.7, (1, 1)) for k in range(7) for z in (1.0, 4.4, 7.7)]}, seed=82, damp=0.85, lys=1.03, omr=mk, hjorne=mk, cc=1.02)
    M.flattak(41.6, 57.4, 16.6, 30.4, Q + 10.2, m('papp', (0.27, 0.275, 0.28), 0.1, 'asfalt', 0.05), bl, 0.5, seed=83); M.baldakin(A, Vk['f'], 5.6, 10.2, Q + 2.9, 1.8, bl, C['galv']); lystavle(A, Vk['f'], 7.9, 3.35, 5.2, 0.6, 'KONTOR', 0.5, bl, C['hvit'], 0.10); M.takting(A, 47.0, 24.0, Q + 10.2, 3.0, 2.0, 1.2, 2); M.takting(A, 53.0, 25.0, Q + 10.2, 2.0, 1.6, 1.0, 1)
    M.hus(-58.0, -32.0, 27.6, 33.4, 4.6, 0.9, 'x', 'staal', [m('staalgraa', (0.44, 0.47, 0.49), 0.35, 'jern', 0.04)], ('fals', tk), C['galv'], {'f': [('l', 4.0 + 7.0 * k, 0, 3.6, 3.6, pd) for k in range(3)], 'b': [('v', 3.0 + 4.0 * k, 2.2, 2.4, 1.0, (3, 1)) for k in range(6)]}, seed=84, moss=0.0)
    # sections in primer, plates on their racks, profiles, containers, gas, a big propeller, cars by the office
    seksjon(T, 31.6, 14.9, 6.4, 5.0, 3.2, C['primer'], rr, 0.0)
    for k in range(4): x = 49.0 + 2.6 * k; [abox(T, x - 1.15, x + 1.15, 7.6, 12.6, Q + 0.30 + 0.05 * q, Q + 0.335 + 0.05 * q, C['staalpl'] if (q + k) % 3 else C['primer'], ()) for q in range(4 + k % 2 * 3)]; [abox(T, x - 1.2, x + 1.2, y - 0.1, y + 0.1, Q, Q + 0.3, C['bjelke'], ('-z',)) for y in (8.4, 11.8)]
    B_ = Acc('y_cont'); M.container(B_, (-21.4, 14.4, Q), 'y', 'contb'); M.container(B_, (-21.4, 21.0, Q), 'y', 'contr'); M.container(B_, (-21.4, 14.6, Q + 2.6), 'y', 'conth'); M.container(B_, (-18.6, 27.0, Q), 'y', 'contb'); ut(B_, veggvaer(Q, Q + 5.2, 0.84, 1.03)); M.S.boks(-21.5, -16.0, 14.3, 33.2, Q, Q + 5.3)
    gassflasker(T, -15.6, 13.2, 6); gassflasker(T, -15.6, 14.6, 6); propell(T, -24.6, 12.0, 1.35); [M.palle(T, x, y, n, rr, 0.03) for x, y, n in ((-15.4, 17.0, 6), (28.6, 11.0, 5))]; container_apen(T, 28.8, 30.8, rr); container_apen(T, 34.0, 30.8, rr); saksebukk(T, 24.6, 10.4); [ibc(T, 38.6 + 1.3 * k, 14.2) for k in range(2)]
    [M.varebil(T, 43.4 + 2.7 * k, 13.6, c, r_) for k, (c, r_) in enumerate((((0.88, 0.88, 0.88), 1), ((0.10, 0.20, 0.36), -1)))]; [M.fat(T, 39.0 + 0.62 * k, 12.6 + 0.2 * (k % 2), C['fat']) for k in range(3)]; [M.slange(T, x, 4.2, rr, C['rustj']) for x in (-46.0, -31.0, 24.0)]; anker(T, 57.0, 5.6, 2.2)
    tau(A, [(-58.5, 12.0, Q), (-58.5, 12.0, Q + 10.0)], 0.06, C['hvit'], 8)
    ut(A); return dict(sign=[43.0, 46.8, Q + 2.0, Q + 3.9, -6.0])


# ---------- the parts that move ----------
def vogndel():
    """the slip's cradle (v): 10 m long and 5 m between its arms, its pivot on the rails under her middle; the game scales it to the boat"""
    A = Acc('vogn'); vogn(A, 10.0, 3.1, C['bjelke'], 5.0); atorus(A, (0, 5.05, 0.32), (1, 0, 0), 0.10, 0.03, lambda a: C['rustj'], 10, 5); o = A.done(); o.name = 'YARD_VOGN'; return o
def stroppdel():
    """a piece of the hoist's sling (w), 1 m long down from its pivot and 0.32 m wide along the boat: the game stretches and leans it"""
    A = Acc('stropp'); abox(A, -0.012, 0.012, -0.16, 0.16, -1.0, 0.0, C['stroppb'], ()); o = A.done(); o.name = 'YARD_STROPP'; return o
def lofteplate(name, length, width):
    """one of the ship lift's platforms (y) at its top, the steel deck in plates, the girders under it, the keel's and the bilge's
    blocks, the yellow edge, the eyes the cables hold"""
    A = Acc(name); x0, x1 = MAIN[0] - length / 2, MAIN[0] + length / 2; ya, yb = -width, -EDGE; z = LDECK; g = m('girder', (0.30, 0.32, 0.33), 0.2, 'jern', 0.25); pl = m('platedekk', (0.37, 0.38, 0.38), 0.2, 'jern', 0.18); t = 0.28 if length < 40 else 0.4; gi = 0.85 if length < 40 else 1.5
    golv(A, x0, x1, ya, yb, z, pl, 2.0); abox(A, x0, x1, ya, yb, z - t, z - 0.002, pl, ('+z',)); nx = max(2, int(length / 2.0)); ny = max(2, int((width - EDGE) / 1.9))
    for k in range(nx + 1): x = x0 + length * k / nx; abox(A, x - 0.1, x + 0.1, ya, yb, z - gi, z - t, g, ('+z',))
    for k in range(ny + 1): y = ya + (width - EDGE) * k / ny; abox(A, x0, x1, y - 0.12, y + 0.12, z - gi - 0.05, z - t, g, ('+z',))
    for a in ((x0, x1, ya, ya + 0.14), (x0, x0 + 0.14, ya, yb), (x1 - 0.14, x1, ya, yb)): abox(A, *a, z, z + 0.16, C['gul'], ('-z',))
    ym = (ya + yb) / 2; sp = 1.4 if length < 40 else 1.8
    for k in range(int((length - 1.0) / sp)): x = x0 + 0.7 + sp * k; abox(A, x - 0.26, x + 0.26, ym - 0.32, ym + 0.32, z, z + BLOCK - 0.12, C['betl'], ('-z',)); abox(A, x - 0.24, x + 0.24, ym - 0.3, ym + 0.3, z + BLOCK - 0.12, z + BLOCK, C['trev'], ('-z',))
    st = 2.8 if length < 40 else 3.6
    for r in [1.5] if width < 8 else [width * 0.18, width * 0.34] if width < 17 else [width * 0.16, width * 0.28, width * 0.38]:
        for s in (-1, 1):
            for k in range(int((length - 2.0) / st)): x = x0 + 1.4 + st * k; abox(A, x - 0.3, x + 0.3, ym + s * r - 0.3, ym + s * r + 0.3, z, z + 0.68, C['betl'], ('-z',)); abox(A, x - 0.28, x + 0.28, ym + s * r - 0.28, ym + s * r + 0.28, z + 0.68, z + 0.85, C['trev'], ('-z',))
    for k in range(int(length / 6) + 1): x = x0 + 1.0 + 6.0 * k; abox(A, x - 0.25, x + 0.25, yb - 0.04, yb + 0.1, z - 0.4, z + 0.12, C['rustj'], ())
    o = A.done(35, lambda p, mt, n: (lambda f: (f, f * 0.99, f * 0.97))(0.84 + 0.24 * M.bolger(p, 1.9)) if n.z > 0.8 else None); o.name = name.upper(); return o
def vaierdel():
    A = Acc('vaier'); acyl(A, (0.0, -CABLE_Y, CABLE_Z), (0.0, -CABLE_Y, CABLE_Z - 1.0), 0.045, lambda z: C['svart'], 8); abox(A, -0.1, 0.1, -CABLE_Y - 0.1, -CABLE_Y + 0.1, CABLE_Z - 0.14, CABLE_Z, C['svart'], ()); o = A.done(); o.name = 'YARD_CABLE'; return o


# ---------- the simple versions, from afar ----------
def enkel():
    A = Acc('enkel'); c = lambda k, rgb: m('e_' + k, rgb, 0.15)
    def H(x0, x1, y0, y1, ze, rise, akse, w, t):
        abox(A, x0, x1, y0, y1, Q, Q + ze, w, ('-z',)); e, r = Q + ze, Q + ze + rise
        if not rise: abox(A, x0, x1, y0, y1, e, e + 0.3, t, ('-z',)); return
        o = 0.3
        if akse == 'y': cx = (x0 + x1) / 2; G = [[(x0 - o, y, e - o * rise / (cx - x0)), (cx, y, r), (x1 + o, y, e - o * rise / (cx - x0))] for y in (y0 - o, y1 + o)]; tri = [[(x0, y, e), (cx, y, r), (x1, y, e)] for y in (y0, y1)]; nn = [(0, -1, 0), (0, 1, 0)]
        else: cy = (y0 + y1) / 2; G = [[(x, y0 - o, e - o * rise / (cy - y0)), (x, cy, r), (x, y1 + o, e - o * rise / (cy - y0))] for x in (x0 - o, x1 + o)]; tri = [[(x, y0, e), (x, cy, r), (x, y1, e)] for x in (x0, x1)]; nn = [(-1, 0, 0), (1, 0, 0)]
        for k in range(2): A.poly([G[0][k], G[1][k], G[1][k + 1], G[0][k + 1]], t, (0, 0, 1)); A.poly(tri[k], w, nn[k])
    vin = lambda xs, z, b, h, y: [abox(A, x - b / 2, x + b / 2, y - 0.03, y, Q + z, Q + z + h, C['mork'], ('+y',)) for x in xs]
    def baat(x, y, z, l, b, d, t, mb, ms, a, hus=None):
        H_ = Acc('e_b'); skrog(H_, l, b, d, t, (mb, ms, ms, ms), 6, 0.3, 0.6, 0.2, 0.16, (0.38, 0.08), 2.6, C['trev']); hus and abox(H_, *hus, C['hvitk'], ('-z',)); utM(H_, sted(x, y, z, a))
    hv, ro, gr, st, by = c('hvit', (0.80, 0.80, 0.75)), c('rod', (0.46, 0.13, 0.095)), c('graa', (0.47, 0.45, 0.41)), c('staal', (0.63, 0.65, 0.66)), c('blaa', (0.10, 0.23, 0.42)); tg, tr = c('takgraa', (0.38, 0.38, 0.365)), c('takrust', (0.41, 0.26, 0.20))
    if LOOK == 'v':
        H(-14.2, -5.4, 13.0, 30.5, 5.5, 3.5, 'y', hv, tg); H(-5.4, 1.8, 16.0, 30.0, 2.8, 1.0, 'y', gr, tr); H(SLX - 1.5, SLX + 1.5, 31.2, 33.7, 2.2, 0.75, 'x', ro, tr); H(20.6, 25.4, 17.4, 22.6, 2.4, 0.9, 'y', ro, tr); abox(A, -11.4, -8.2, 12.97, 13.0, Q, Q + 3.2, C['mork'], ('+y',)); vin((-13, -6.6), 1.2, 1.0, 1.3, 13.0); vin((-12.3, -7.3), 4.35, 1.0, 1.25, 13.0)
        [abox(A, -14.23, -14.2, y - 0.5, y + 0.5, Q + z, Q + z + 1.2, C['mork'], ('+x',)) for y in [28.8 - 2.35 * k for k in range(7)] for z in (1.25, 3.95)]
        baat(-29.3, 20.8, slz(20.8) + 0.62, 10.4, 3.6, 2.35, 1.05, C['bunnrod'], hv, math.pi / 2, (-3.6, -1.5, -0.95, 0.95, 1.9, 4.0)); baat(8.4, 17.6, Q + 0.62, 10.6, 3.5, 1.9, 1.0, C['trev'], C['trev'], -math.pi / 2); baat(30.0, 16.4, Q + 0.6, 7.6, 2.6, 1.9, 0.6, C['bunnblaa'], C['pregronn'], -math.pi / 2); abox(A, 12.6, 18.6, 12.7, 16.0, Q, Q + 0.7, C['trev'], ('-z',)); acyl(A, (-16.1, 11.2, Q), (-16.1, 11.2, Q + 11.5), 0.16, lambda z: C['pel'], 5)
    if LOOK == 'w':
        H(-14.6, 5.4, 12.0, 32.4, 8.6, 2.0, 'y', st, c('staaltak', (0.30, 0.32, 0.33))); abox(A, -14.65, 5.45, 11.93, 12.0, Q + 8.05, Q + 8.5, by); abox(A, -11.5, -4.5, 11.97, 12.0, Q, Q + 6.8, C['mork'], ('+y',)); vin((0.1, 3.0), 1.1, 2.0, 1.2, 12.0); abox(A, -4.6, 4.6, 11.9, 12.0, Q + 6.05, Q + 7.5, by); X = HB + 0.85
        for s in (-1, 1):
            for y in LBEN: beam(A, (HX + s * X, y, Q), (HX + s * X, y, Q + 9.6), 0.55, 0.65, C['loftb'], (0, 1, 0))
            beam(A, (HX + s * X, 3.8, Q + 9.5), (HX + s * X, 22.6, Q + 9.5), 0.5, 0.75, C['loftb']); beam(A, (HX + s * X, 4.3, Q + 1.75), (HX + s * X, 22.6, Q + 1.75), 0.4, 0.55, C['loftb'])
        beam(A, (HX - X, 22.3, Q + 9.8), (HX + X, 22.3, Q + 9.8), 0.55, 0.85, C['loftb'])
        baat(10.4, 16.2, Q + 0.75, 9.8, 3.4, 1.95, 0.82, C['bunnblaa'], C['gelhvit'], -math.pi / 2, (0.2, 2.5, -1.1, 1.1, 1.6, 3.7)); baat(15.6, 15.4, Q + 0.75, 8.2, 2.9, 1.65, 0.7, C['bunnrod'], C['gelgraa'], -math.pi / 2, (-1.9, 0, -0.9, 0.9, 1.3, 3.3)); baat(20.6, 16.4, Q + 0.75, 10.6, 3.6, 3.0, 0.9, C['bunnsvart'], C['preshvit'], -math.pi / 2); H(9.0, 15.0, 30.6, 33.0, 2.3, 0, 'x', by, by); H(9.0, 15.0, 28.0, 30.4, 2.3, 0, 'x', c('cont', (0.80, 0.81, 0.80)), c('cont', (0.80, 0.81, 0.80)))
    if LOOK == 'y':
        ly = c('lys', (0.78, 0.80, 0.81)); mk = c('mork', (0.17, 0.19, 0.21)); H(-14.0, 26.0, 12.0, 32.4, 14.2, 1.5, 'x', ly, c('takg', (0.32, 0.34, 0.35))); abox(A, -14.07, 26.07, 11.93, 32.47, Q + 13.25, Q + 14.1, by); abox(A, -7.4, 4.6, 11.96, 12.0, Q, Q + 11.2, C['mork'], ('+y',)); abox(A, 4.4, 24.8, 11.88, 12.0, Q + 9.35, Q + 11.85, by); abox(A, 9.4, 17.4, 11.96, 12.0, Q, Q + 8.4, c('port', (0.66, 0.69, 0.71)), ('+y',))
        H(41.6, 57.4, 16.6, 30.4, 10.2, 0, 'x', mk, mk); [abox(A, 42.0, 57.0, 16.55, 16.6, Q + z, Q + z + 1.7, C['ruteglass']) for z in (4.4, 7.7)]; H(-58.0, -32.0, 27.6, 33.4, 4.6, 0.9, 'x', c('verk', (0.42, 0.45, 0.47)), tg); baat(-39.4, 19.8, Q + 1.35, 34.0, 8.8, 6.6, 3.7, C['bunnrod'], C['gelblaa'], math.pi); H(-50.4, -40.4, 16.4, 23.2, 9.4, 0, 'x', hv, hv); H(-49.0, -42.0, 16.9, 22.7, 13.9, 0, 'x', hv, hv)
        g = C['kranf']; x, y = -18.6, 7.3; [beam(A, (x + a * 3.4, y + b * 2.3, Q), (x + a * 1.7, y + b * 1.7, Q + 9.0), 0.55, 0.55, g, (0, 1, 0)) for a in (-1, 1) for b in (-1, 1)]; u = V((math.cos(-2.45), math.sin(-2.45), 0)); o = V((x, y, Q + 9.7)); obox(A, o - u * 2.0 + V((0, 0, 1.5)), u * 2.2, V((-u.y, u.x, 0)) * 1.6, V((0, 0, 1.5)), hv, ('-z',)); beam(A, o + u * 2.2 + V((0, 0, 0.8)), o + u * (2.2 + 27 * math.cos(0.92)) + V((0, 0, 1 + 27 * math.sin(0.92))), 0.8, 0.8, g); beam(A, o + u * 0.4, o - u * 0.8 + V((0, 0, 9.0)), 0.4, 0.4, g); H(-21.4, -19.0, 14.4, 27.0, 4.9, 0, 'x', by, by)
    tx, ty = K.TANK; acyl(A, (tx - 4.8, ty, Q + 2.2), (tx + 4.8, ty, Q + 2.2), 1.33, lambda z: K.C['tank'], 10); ut(A)


# ---------- what the game paints, the anchors ----------
HVIT, ROD, OKER, GRAA, GRONN = M.HVIT, M.ROD, M.OKER, M.GRAA, M.GRONN
M.SONER.update({'v': {4: ('hvitbord', 'e_hvit'), 5: ('rodbord', 'e_rod')}, 'w': {4: ('staalgraa', 'e_staal'), 5: ('staalblaa', 'e_blaa')}, 'y': {4: ('elementlys', 'e_lys'), 5: ('elementblaa', 'e_blaa')}})
M.BYGD.update({'v': [(0.86, 0.855, 0.81), (0.49, 0.135, 0.095)], 'w': [(0.66, 0.68, 0.69), (0.10, 0.27, 0.50)], 'y': [(0.80, 0.82, 0.83), (0.09, 0.20, 0.36)]})
M.FARGEVALG.update({'v': [[None, None], [ROD, HVIT], [OKER, ROD], [GRAA, ROD]], 'w': [[None, None], [(0.24, 0.27, 0.29), (0.62, 0.16, 0.10)], [(0.83, 0.83, 0.79), (0.12, 0.34, 0.24)], [(0.46, 0.52, 0.58), (0.78, 0.52, 0.10)]], 'y': [[None, None], [(0.60, 0.63, 0.65), (0.42, 0.10, 0.09)], [(0.83, 0.82, 0.76), (0.09, 0.28, 0.22)], [(0.42, 0.50, 0.58), (0.13, 0.16, 0.20)]]})
VL = ((-9.8, 13.0, 5.9),) if LOOK == 'v' else ()
LP = [(-48.0 + 24.0 * i, 1.4) for i in range(5)] + [(-48.0 + 24.0 * i, B - 1.0) for i in range(5)] if STOR else [(-15.9, 32.9), (3.0, 32.9), (14.5, 26.6), (33.2, 11.0)] if LOOK == 'v' else [(-15.0, 1.4), (2.0, 1.4), (31.0, 1.4), (6.6, 25.6), (32.8, 24.8)]

def build(fine=True):
    M.S = M.Sett(); {'v': kai_v, 'w': kai_w, 'y': kai_y}[LOOK](fine)
    if fine:
        M.INFO = {'v': bygg_v, 'w': bygg_w, 'y': bygg_y}[LOOK](); M.stolper(LOOK == 'v', LP, ((0, 1), (1, 2), (2, 3)), 3.4 if not STOR else -30.0, VL); M.bunkers(); ut(M.S.T); M.INFO['sol'] = M.S.sol; M.soner(M.S.o)
    else: enkel(); M.soner(M.S.o); return M.S.o, [box('noglass', 0, 0.01, 0, 0.01, -50, -49.99, C['ruteglass'])]
    return M.S.o, [M.S.Gl.done()]

def anchors():
    G = lambda x, y, z=Q: [round(v, 3) for v in K.to_game((x, y, z))]; K.HL, K.DEPTH, K.WALL_BOT = HL, DEPTH, BOT; A = K.anchors(); [A.pop(k, None) for k in ('crane', 'truck', 'silo', 'workers', 'rounds', 'stacks', 'drop', 'door')]
    R = lambda x0, x1, y0, y1: [round((x0 + x1) / 2, 2), round(-(y0 + y1) / 2, 2), round(x1 - x0, 2), round(y1 - y0, 2), BOT, Q]
    A.update(face={'hl': E, 'depth': B, 'kerb': KERB, 'deckY': Q, 'bottom': BOT}, deck=[G(-E, 0), G(E, 0), G(E, B), G(-E, B)], basin={'x': 66.0, 'z': 44.0, 'depth': -13.0} if STOR else {'x': 40.0, 'z': 26.0, 'depth': -6.6}, berths={'main': {'x': MAIN[0], 'len': MAIN[1]}, 'bunker': {'x': BUNK[0], 'len': BUNK[1]}},
             bollards=[G(x, 0.5, Q + 0.55) for x in BOLL], sign=[round(v, 3) for v in M.INFO['sign']], lamps=[G(*q) for q in M.lampepos(LP, VL)], farger=[[None if c is None else [round(c[i] / M.BYGD[LOOK][k][i], 3) for i in range(3)] for k, c in enumerate(v)] for v in M.FARGEVALG[LOOK]])
    blokk = [R(-E, E, 0, B)] if STOR else [R(SONE[1], E, 0, B), R(-E, SONE[0], 0, B), R(*SONE, SLY, B)] if LOOK == 'v' else [R(HX + HB, E, 0, B), R(-E, HX - HB, 0, B), R(HX - HB, HX + HB, HY, B)]
    A['solids'] = blokk + M.INFO['sol']
    if STOR: A['lift'] = {'x': MAIN[0], 'edge': EDGE, 'block': BLOCK, 'deck': round(LDECK, 3), 'cable': [round(CABLE_Y, 3), round(CABLE_Z, 3)], 'winch': [round(x, 3) for x in WINCH], 'depth': 13.0, 'classes': [{'part': n, 'len': l, 'wid': w} for n, l, w in CLASSES]}
    # the slip (the rails' height is top - slope * (head - y)) and the hoist's dock: where the boat is drawn up (view3d/07-harbour-unit.js liftStep)
    if LOOK == 'v': A['slipp'] = {'x': SLX, 'head': SLY, 'top': Q, 'slope': SLOPE, 'block': 0.62, 'len': 10.0, 'wid': 5.0, 'winch': [SLX, 31.1, round(Q + 0.55, 2)]}
    if LOOK == 'w': A['loft'] = {'x': HX, 'dock': HY, 'half': HB, 'keel': round(Q + 0.55, 2), 'top': round(Q + 9.18, 2), 'side': round(HB + 0.10, 2), 'run': [LBEN[0] + 0.9, LBEN[1] - 0.9]}
    return A

SHOTS = {'v': {'sjo': ((26.0, -44.0, 11.0), (-4.0, 10.0, 3.0), 30), 'sjo15': ((-14.0, -17.0, 3.6), (-14.0, 12.0, 4.5), 22), 'slipp': ((-23.0, -9.0, 5.5), (-23.0, 20.0, 1.5), 22), 'kaia': ((14.0, 2.2, Q + 1.7), (-9.0, 16.0, Q + 2.6), 24), 'spant': ((14.0, 6.5, Q + 1.8), (7.0, 17.0, Q + 1.8), 26), 'vest': ((-46.0, -18.0, 9.0), (-16.0, 14.0, 3.0), 30), 'over': ((24.0, -14.0, 34.0), (-4.0, 14.0, 0.0), 26), 'ost': ((33.0, 4.0, Q + 1.8), (14.0, 18.0, Q + 1.6), 24)},
         'w': {'sjo': ((26.0, -44.0, 11.0), (-4.0, 10.0, 3.0), 30), 'sjo15': ((-14.0, -17.0, 3.6), (-12.0, 12.0, 5.0), 22), 'loft': ((-23.0, -12.0, 5.0), (-24.5, 18.0, 5.0), 22), 'kaia': ((16.0, 2.2, Q + 1.7), (-9.0, 14.0, Q + 3.6), 22), 'baatene': ((26.0, 5.0, Q + 1.8), (13.0, 16.0, Q + 1.8), 24), 'vest': ((-46.0, -18.0, 9.0), (-16.0, 14.0, 3.0), 30), 'over': ((24.0, -14.0, 34.0), (-4.0, 14.0, 0.0), 26), 'hall': ((-7.0, 1.0, Q + 1.7), (-8.0, 18.0, Q + 3.4), 24)},
         'y': {'sjo': ((62.0, -84.0, 22.0), (-4.0, 12.0, 7.0), 30), 'sjo15': ((-30.0, -24.0, 5.0), (-30.0, 14.0, 7.5), 20), 'front': ((0.0, -96.0, 9.0), (0.0, 10.0, 8.0), 28), 'kaia': ((22.0, 3.8, Q + 1.7), (-20.0, 14.0, Q + 5.0), 22), 'skip': ((-26.0, 5.0, Q + 1.8), (-44.0, 18.0, Q + 5.0), 20), 'vest': ((-92.0, -34.0, 14.0), (-20.0, 14.0, 6.0), 32), 'over': ((40.0, -36.0, 62.0), (-6.0, 14.0, 0.0), 26), 'kontor': ((34.0, 3.6, Q + 1.8), (47.0, 18.0, Q + 4.0), 22)}}[LOOK]

def main():
    se = 'se' in sys.argv; os.makedirs(OUT, exist_ok=True); reset(); farger()
    solids, glass = build(True); print('%s: %d trekanter' % (LOOK, sum(len(p.vertices) - 2 for o in solids for p in o.data.polygons)), flush=True)
    if 'tell' in sys.argv and not se: return
    join(solids, 'BOAT0'); join(glass, 'GLASS0'); more = []
    if STOR: more = [{'name': n, 'obj': lofteplate(n, l, w), 'xf_p': K.rel_game((MAIN[0], 0.0, LDECK)), 'ao': True, 'show': True} for n, l, w in CLASSES] + [{'name': 'yard_cable', 'obj': vaierdel(), 'xf_p': K.rel_game((0.0, -CABLE_Y, CABLE_Z)), 'ao': False, 'show': True}]
    if LOOK == 'v': vg = vogndel(); more = [{'name': 'yard_vogn', 'obj': vg, 'xf_p': K.rel_game((0.0, 0.0, 0.0)), 'ao': True, 'show': True}]
    if LOOK == 'w': more = [{'name': 'yard_stropp', 'obj': stroppdel(), 'xf_p': K.rel_game((0.0, 0.0, 0.0)), 'ao': False, 'show': True}, {'name': 'yard_kasse', 'obj': kassedel(), 'xf_p': K.rel_game((0.0, 0.0, 0.0)), 'ao': False, 'show': True}]
    if 'fast' not in sys.argv:
        if STOR: [setattr(q['obj'], 'hide_render', True) for q in more[:3]]
        if LOOK == 'v': vg.data.transform(Matrix.Translation((SLX, 9.0, slz(9.0))) @ Matrix.Rotation(math.atan(SLOPE), 4, 'X'))
        s_ = 400; bm = bmesh.new(); xs = [-s_, SONE[0], SONE[1], s_]
        for i in range(3): y1 = s_ if i != 1 or STOR else (24.0 if LOOK == 'v' else HY); bm.faces.new([bm.verts.new(p) for p in ((xs[i], -s_, 0), (xs[i + 1], -s_, 0), (xs[i + 1], y1, 0), (xs[i], y1, 0))])
        obj_from_bm('water', bm, [mat('water', (0.03, 0.09, 0.12), 0.9)]); ys = [B - 0.4, B + 0.35, 90, 300]; zs = [-4.0, Q - 0.03, 9.0, 25.0]; grid('shore', [[(x, y, z) for y, z in zip(ys, zs)] for x in (-400, 400)], lambda i, j: mat('land', (0.27, 0.31, 0.22), 0.05), out=lambda c: (0, 0, 1))
        sr = bpyutil.setup_render; bpyutil.setup_render = lambda w_, h_, samples=32, **kw: sr(w_, h_, int(os.environ.get('SAMPLES', '16')), **kw); n = [a for a in sys.argv[1:] if a in SHOTS] or list(SHOTS); beauty(OUT, 've_' + LOOK, 0.0, [(k, *SHOTS[k]) for k in n])
        if se: return
        for k in ('shore', 'water'): bpy.data.objects.remove(bpy.data.objects[k], do_unlink=True)
        if LOOK == 'v': vg.data.transform((Matrix.Translation((SLX, 9.0, slz(9.0))) @ Matrix.Rotation(math.atan(SLOPE), 4, 'X')).inverted())
        if STOR: [setattr(q['obj'], 'hide_render', False) for q in more]
    ex = {'frame': 'kystfiske harbour unit: x along the quay face, y up from mean sea level, z out to sea; metres', 'name': L['name'], 'look': LOOK, 'anchors': anchors()}
    export_boat(build, K.to_game, K.to_game_n, OUT, FILE + '.glb', os.path.join(ROOT, 'src', 'data', FILE + '.b64'), ex, side=None, dry='dry' in sys.argv, more=more)
    if 'dry' not in sys.argv: fjern(ROOT)


if __name__ == '__main__':
    main()
