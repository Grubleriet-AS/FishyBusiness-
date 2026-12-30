"""Inside Father's naust, as a photograph all round (steg 321, docs/planer/bygg-2.md): the same room as naustinne.py (its measures, hooks and
places to tap), built in full detail and path traced from the eye: six faces of a cube for each state of the upgrades. The game draws the
faces the player's own naust has (src/js/ui/09c-naust3d.js) and hangs the fish on top; naustinne.b64 is still the picture until they come,
and on a device that cannot.

What a face depends on (FASER below): the trophy wall is only in the front one, the bench in the left one and so on, so 24 faces make all
the states. A player downloads six.

    python3.11 tools/harbour/naustrom.py se [state] [px] [faces]    -> a quick look: out/rom/se_<face>.jpg
    python3.11 tools/harbour/naustrom.py alt                        -> all the faces (about an hour) to src/data/rom/naust-*.jpg

Frame: x to the right, y into the room towards the trophy wall, z up from the floor."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rom import *
from bpyutil import *
import naustinne as NI
from naustinne import X0, X1, Y0, Y1, EA, RG, EYE, SLOT_X, SLOT_Z, SLOTS, PLAQ, WALL, STOVE, BENCH, LAMP_W, LANT, DOORX, DOORH, WIN_R, WIN_L, WZ, roof_h
import kaiting as KT
WIN_R, WIN_L = [(1.22, 2.30)], [(2.50, 3.58)]; LANT = (0.0, 2.42, 2.36); STOLPER = (0.06, 1.12, 2.40, 3.70, 5.02, Y1 - 0.06)   # (the windows between the posts, the lantern on a tie beam)

UT = os.path.join(HERE, 'out', 'rom'); DATA = os.path.join(ROOT, 'src', 'data', 'rom')
TING = 'bench_vice_01 hand_plane_no4 handsaw_wood cross_pein_hammer wooden_hammer_01 rubber_boots fishermans_hat lifebuoy wooden_crate_01 wooden_crate_02 wooden_barrels_01 wooden_bucket_01 wooden_bucket_02 Lantern_01 oil_tin vintage_hand_drill pot_enamel_01 metal_jug pipe_wrench screwdrivers_02 wooden_stool_01 small_oil_can_01 rusted_hacksaw wooden_axe rusted_spade_01 fish_knife seadogs_compass metal_jerrycan_green painted_wooden_stool hatchet wooden_broom wicker_basket_01 crowbar_01'.split()
FLATER = 'rough_wood wood_planks_grey rusty_metal_04 bark_brown_02 dark_rock rough_linen brown_planks_09'.split()
C = {}; rr = random.Random(5)
hsh = KT.hash1; smooth = KT.smooth


def farger():
    def t(n, tint, size=0.9, **k): C[n] = stoff(mat(n, tint), 'rough_wood', size, tint, **k)
    t('vegg', (0.115, 0.078, 0.050), var=0.42, keep=0.6); t('vegg2', (0.165, 0.120, 0.082), var=0.35, keep=0.6); t('gulv', (0.185, 0.135, 0.092), var=0.30, keep=0.55, rough=0.92)
    t('bjelke', (0.120, 0.074, 0.043), var=0.25, keep=0.5, bevel=0.008); t('takgml', (0.080, 0.062, 0.048), var=0.5, keep=0.4); t('takny', (0.62, 0.40, 0.19), var=0.14, keep=0.25, bump=0.5); t('lekte', (0.36, 0.22, 0.10), var=0.14, keep=0.3, bump=0.5)
    t('benk', (0.215, 0.120, 0.055), var=0.2, keep=0.5, bevel=0.006, rough=0.85); t('eik', (0.150, 0.075, 0.032), var=0.16, keep=0.35, bump=0.5, rough=0.62); t('graa', (0.20, 0.175, 0.145), var=0.35, keep=0.5)
    t('spikerv', (0.15, 0.095, 0.058), var=0.35, keep=0.6); t('dor', (0.075, 0.055, 0.040), var=0.3, keep=0.5); t('lys', (0.40, 0.27, 0.15), var=0.2, keep=0.4, bump=0.6); t('ved', (0.46, 0.32, 0.18), var=0.22, keep=0.45); t('karm', (0.50, 0.47, 0.40), var=0.1, keep=0.3)
    C['bark'] = stoff(mat('bark', (0.3, 0.25, 0.2)), 'bark_brown_02', 0.7, (0.115, 0.085, 0.062), var=0.3)
    C['rustj'] = stoff(mat('rustj', (0.3, 0.2, 0.1)), 'rusty_metal_04', 1.0, (0.11, 0.05, 0.026), keep=0.9, metal=0.3); C['heller'] = stoff(mat('heller', (0.3, 0.3, 0.3)), 'dark_rock', 1.6, (0.085, 0.085, 0.09), keep=0.4, bevel=0.01)
    C['jern'] = glatt(mat('jern', (0.05, 0.05, 0.05)), (0.030, 0.029, 0.029), 0.52, 0.35, korn=0.35)
    C['duk'] = stoff(mat('duk', (0.5, 0.4, 0.3)), 'rough_linen', 0.6, (0.36, 0.29, 0.20), keep=0.3, bevel=0)
    for n, a in (('mork', dict(rgb=(0.006, 0.005, 0.004), rough=1.0)), ('messing', dict(rgb=(0.66, 0.43, 0.15), rough=0.30, metal=1.0)), ('skilt', dict(rgb=(0.72, 0.46, 0.15), rough=0.52, metal=0.55)), ('krok', dict(rgb=(0.05, 0.045, 0.04), rough=0.45, metal=0.9)), ('staal', dict(rgb=(0.42, 0.42, 0.43), rough=0.35, metal=1.0)),
                 ('tau', dict(rgb=(0.30, 0.205, 0.105), rough=0.95)), ('tau_l', dict(rgb=(0.42, 0.33, 0.21), rough=0.95)), ('tau_b', dict(rgb=(0.035, 0.12, 0.20), rough=0.7)), ('garn', dict(rgb=(0.13, 0.21, 0.15), rough=0.85)), ('garn_b', dict(rgb=(0.16, 0.085, 0.045), rough=0.9)),
                 ('line', dict(rgb=(0.36, 0.30, 0.20), rough=0.9)), ('rod', dict(rgb=(0.62, 0.075, 0.02), rough=0.42, coat=0.3)), ('hvit', dict(rgb=(0.62, 0.60, 0.54), rough=0.5)), ('blaa', dict(rgb=(0.02, 0.05, 0.19), rough=0.5)), ('kork', dict(rgb=(0.30, 0.165, 0.075), rough=0.9)),
                 ('gronngl', dict(rgb=(0.32, 0.66, 0.42), rough=0.06, trans=1.0)), ('blaagl', dict(rgb=(0.42, 0.66, 0.72), rough=0.06, trans=1.0)), ('glass', dict(rgb=(0.92, 0.95, 0.95), rough=0.03, trans=1.0)), ('emalje', dict(rgb=(0.022, 0.040, 0.095), rough=0.16, coat=0.6)), ('emaljeh', dict(rgb=(0.70, 0.70, 0.66), rough=0.18, coat=0.5)),
                 ('olje', dict(rgb=(0.78, 0.20, 0.012), rough=0.38, coat=0.35)), ('oljeg', dict(rgb=(0.72, 0.50, 0.05), rough=0.42, coat=0.3)), ('aske', dict(rgb=(0.12, 0.11, 0.10), rough=1.0)), ('sot', dict(rgb=(0.008, 0.007, 0.007), rough=0.9)), ('papir', dict(rgb=(0.62, 0.52, 0.36), rough=0.9)),
                 ('glo', dict(rgb=(0.02, 0.01, 0.01), rough=1.0, emit=(1.0, 0.17, 0.02), power=9.0)), ('flamme', dict(rgb=(0.0, 0.0, 0.0), rough=1.0, emit=(1.0, 0.36, 0.07), power=34.0)), ('flamme2', dict(rgb=(0.0, 0.0, 0.0), rough=1.0, emit=(1.0, 0.62, 0.22), power=70.0)), ('paere', dict(rgb=(1, 1, 1), rough=1.0, emit=(1.0, 0.60, 0.28), power=60.0)), ('vann', dict(rgb=(0.02, 0.02, 0.02), rough=0.03))):
        C[n] = glatt(mat(n, a['rgb']), **a)


LAG = {}   # state part -> its objects ('' is always there)
class Del:
    """what is made inside belongs to a part of the room: 'tak1', 'ovn0' ..."""
    def __init__(s, k): s.k = k
    def __enter__(s): s.a = set(bpy.data.objects); return s
    def __exit__(s, *e): LAG.setdefault(s.k, []).extend(o for o in bpy.data.objects if o not in s.a and o.type in ('MESH', 'LIGHT'))


def ferdig(A, seed=1, slitt=None, angle=30): return brett(A.done(angle), seed, slitt)


# ---------- the house ----------
def skall():
    A = Acc('gulv'); w = 0.21; n = round((X1 - X0) / w); w = (X1 - X0) / n   # the floor: broad planks towards the trophy wall, on joists over the dark
    for k in range(n):
        x = X0 + (k + 0.5) * w; y = Y0 - 0.1 - rr.uniform(0, 2.2)
        while y < Y1:
            e = min(Y1 + 0.02, y + rr.uniform(2.6, 4.2)); planke(A, (x, max(Y0, y) + 0.002, rr.uniform(-0.004, 0.003)), (x, e - 0.002, rr.uniform(-0.004, 0.003)), w - rr.uniform(0.004, 0.013), 0.03, C['gulv'], rr=rr, wob=0.0022)
            for yy in (max(Y0, y) + 0.05, e - 0.05): [acyl(A, (x + dx, yy, 0), (x + dx, yy, 0.0035), 0.006, lambda q: C['krok'], 7) for dx in (-0.06, 0.06)] if yy > Y0 + 0.06 else None
            y = e
    ferdig(A, 3, lambda p, m, m_: 1.0 if m_ == 'krok' else (0.62 + 0.62 * (1 - smooth((abs(p.x) - 0.35) / 1.6)) * (0.75 + 0.25 * math.sin(p.y * 2.1 + p.x))) * (0.7 + 0.3 * smooth((p.y - Y0) / 0.5)))
    B = Acc('mork'); abox(B, X0 - 0.2, X1 + 0.2, Y0 - 0.2, Y1 + 0.2, -0.3, -0.1, C['mork']); B.done()
    # the walls from the inside: posts and rails, and behind them the cladding's boards with the night between them
    W = Acc('vegg')
    def felt(p, q, inn, top, hull=()):
        p, q = V(p), V(q); u = (q - p); L = u.length; u.normalize(); inn = V(inn); s = 0.0
        while s < L:
            b = rr.uniform(0.13, 0.2); a0, a1 = s, min(L, s + b); m = C['vegg'] if rr.random() < 0.72 else C['vegg2']; off = 0.0 if rr.random() < 0.5 else -0.018; z = [(-0.05, None)]
            for h0, h1, z0, z1 in hull:
                if a1 > h0 + 0.01 and a0 < h1 - 0.01: z = [(-0.05, z0), (z1, None)] if z0 is not None else [(z1, None)]
            for z0, z1 in z:
                zt = min(top(a0), top(a1)) if z1 is None else z1
                if zt - z0 > 0.05: planke(W, p + u * ((a0 + a1) / 2) + V((0, 0, z0)) + inn * off, p + u * ((a0 + a1) / 2) + V((0, 0, zt)) + inn * off, a1 - a0 - 0.004, 0.02, m, up=inn, rr=rr, wob=0.002)
            zt = min(top(a0 - 0.05), top(a0 + 0.05)); h = next((h for h in hull if h[0] - 0.1 < a0 < h[1] + 0.1), None)
            for z0, z1 in ((-0.05, zt),) if h is None else (((-0.05, h[2]),) if h[2] is not None else ()) + ((h[3], zt),):
                if a0 > 0 and rr.random() < 0.93: planke(W, p + u * a0 + V((0, 0, z0)) - inn * 0.05, p + u * a0 + V((0, 0, z1)) - inn * 0.05, 0.1, 0.02, m, up=inn, rr=rr)   # (the cladding's over-board outside: a few are gone, and the evening shows)
            s = a1
    felt((X0 - 0.13, Y0 - 0.2, 0), (X0 - 0.13, Y1 + 0.2, 0), (1, 0, 0), lambda s: EA + 0.1, [(WIN_L[0][0] + 0.2, WIN_L[0][1] + 0.2, WZ[0], WZ[1])]); felt((X1 + 0.13, Y0 - 0.2, 0), (X1 + 0.13, Y1 + 0.2, 0), (-1, 0, 0), lambda s: EA + 0.1, [(WIN_R[0][0] + 0.2, WIN_R[0][1] + 0.2, WZ[0], WZ[1])])
    felt((X0 - 0.2, Y1 + 0.13, 0), (X1 + 0.2, Y1 + 0.13, 0), (0, -1, 0), lambda s: roof_h(X0 - 0.2 + s) + 0.13); felt((X0 - 0.2, Y0 - 0.13, 0), (X1 + 0.2, Y0 - 0.13, 0), (0, 1, 0), lambda s: roof_h(X0 - 0.2 + s) + 0.13, [(DOORX[0] - X0 + 0.2, DOORX[1] - X0 + 0.2, None, DOORH)])
    def vaer(p, n, m):
        h = 0.62 + 0.38 * smooth(p.z / 0.8); f = h * (0.86 + 0.14 * math.sin(p.x * 3.3 + p.y * 2.7 + p.z)); return (f, f * (0.98 + 0.03 * (1 - h)), f * 0.97)
    ferdig(W, 5, vaer)
    S = Acc('bjelker'); b = 0.12
    fr = STOLPER
    for sx in (-1, 1):
        x = sx * (3.0 + 0.06)
        for y in fr: planke(S, (x - sx * 0.06, y, 0), (x - sx * 0.06, y, EA - 0.1), b, b, C['bjelke'], up=(-sx, 0, 0), rr=rr, wob=0.004)
        planke(S, (x, Y0, EA + 0.03), (x, Y1, EA + 0.03), 0.13, 0.13, C['bjelke'], rr=rr, wob=0.004); planke(S, (x, Y0, 0.08), (x, Y1, 0.08), 0.13, 0.12, C['bjelke'], rr=rr)
        win = WIN_R[0] if sx > 0 else WIN_L[0]
        for y0, y1 in zip(fr, fr[1:]):   # the rails between the posts, and a brace at each end
            for z in (0.78, 1.72):
                if y0 < win[1] and y1 > win[0] and WZ[0] - 0.1 < z < WZ[1] + 0.05: continue
                planke(S, (x - sx * 0.035, y0 + b / 2, z), (x - sx * 0.035, y1 - b / 2, z), 0.07, 0.09, C['bjelke'], rr=rr)
        planke(S, (x - sx * 0.05, fr[-1] - 0.1, 0.2), (x - sx * 0.05, fr[-2] + 0.05, EA - 0.3), 0.1, 0.05, C['bjelke'], up=(-sx, 0, 0), rr=rr)
    for y in (Y0 - 0.02, Y1 + 0.02):
        s = 1 if y > 1 else -1
        for x in (-1.95, 1.95) if s > 0 else (-1.95, -1.2, 1.2, 1.95): planke(S, (x, y - s * 0.02, 0), (x, y - s * 0.02, roof_h(x) - 0.1), b, 0.1, C['bjelke'], up=(0, -s, 0), rr=rr)
        for z in (0.78, 1.72) if s > 0 else (): planke(S, (X0, y - s * 0.02, z), (X1, y - s * 0.02, z), 0.08, 0.08, C['bjelke'], rr=rr)
    for y in fr[:1] + fr[2:]: planke(S, (X0 - 0.1, y, EA + 0.14), (X1 + 0.1, y, EA + 0.14), 0.12, 0.15, C['bjelke'], rr=rr, wob=0.004)   # the tie beams
    for k in range(8):   # the rafters, in pairs, meeting at the ridge
        y = 0.12 + (Y1 - 0.24) * k / 7
        for sx in (-1, 1): planke(S, (sx * 3.2, y, roof_h(3.05) - 0.13), (0, y, RG - 0.05), 0.075, 0.14, C['bjelke'], rr=rr, wob=0.003)
    planke(S, (0, Y0, RG - 0.02), (0, Y1, RG - 0.02), 0.09, 0.2, C['bjelke'], rr=rr)
    for sx in (-1, 1): planke(S, (sx * 1.5, Y0, roof_h(1.5) - 0.2), (sx * 1.5, Y1, roof_h(1.5) - 0.2), 0.12, 0.14, C['bjelke'], rr=rr)
    ferdig(S, 7, lambda p, n, m: 0.75 + 0.35 * smooth(p.z / 1.2) - 0.18 * smooth((p.z - 3.2) / 0.8), 25)
    # the windows: six panes with putty, a deep sill
    K = Acc('karm'); G = Acc('ruter')
    for sx, (y0, y1) in ((1, WIN_R[0]), (-1, WIN_L[0])):
        x = sx * 3.07; z0, z1 = WZ; up = (-sx, 0, 0)
        for a, b_, w in (((x, y0 - 0.03, z0 - 0.05), (x, y0 - 0.03, z1 + 0.05), 0.09), ((x, y1 + 0.03, z0 - 0.05), (x, y1 + 0.03, z1 + 0.05), 0.09), ((x, y0 - 0.05, z1 + 0.03), (x, y1 + 0.05, z1 + 0.03), 0.09)): planke(K, a, b_, w, 0.06, C['karm'], up=up, rr=rr)
        planke(K, (x - sx * 0.02, y0 - 0.12, z0 - 0.0), (x - sx * 0.02, y1 + 0.12, z0 - 0.0), 0.2, 0.035, C['karm'], rr=rr)
        xi = x + sx * 0.03
        for q in (y0 + 0.02, (2 * y0 + y1) / 3, (y0 + 2 * y1) / 3, y1 - 0.02): planke(K, (xi, q, z0), (xi, q, z1), 0.034, 0.035, C['karm'], up=up, rr=rr, wob=0.0005)
        for q in (z0 + 0.03, (z0 + z1) / 2, z1 - 0.02): planke(K, (xi, y0, q), (xi, y1, q), 0.034, 0.035, C['karm'], up=up, rr=rr, wob=0.0005)
        G.poly([V((xi + sx * 0.02, y0, z0)), V((xi + sx * 0.02, y1, z0)), V((xi + sx * 0.02, y1, z1)), V((xi + sx * 0.02, y0, z1))], C['glass'], (-sx, 0, 0))
    ferdig(K, 9); g = G.done(); g.visible_shadow = False
    # the double door behind, the evening in the crack
    D = Acc('dor'); xm = (DOORX[0] + DOORX[1]) / 2
    for lf, (a, b_) in enumerate(((DOORX[0] + 0.01, xm - 0.004), (xm + 0.018, DOORX[1] - 0.01))):
        n = 6; w = (b_ - a) / n
        for k in range(n): planke(D, (a + (k + 0.5) * w, Y0 - 0.06, 0.03), (a + (k + 0.5) * w, Y0 - 0.06, DOORH - 0.02), w - 0.004, 0.028, C['dor'] if k % 3 else C['vegg'], up=(0, 1, 0), rr=rr, wob=0.002)
        for z in (0.35, 1.15, 1.95): planke(D, (a + 0.02, Y0 - 0.03, z), (b_ - 0.02, Y0 - 0.03, z), 0.13, 0.03, C['dor'], up=(0, 1, 0), rr=rr)
        planke(D, (a + 0.05, Y0 - 0.032, 0.42), (b_ - 0.05, Y0 - 0.032, 1.9), 0.11, 0.028, C['dor'], up=(0, 1, 0), rr=rr)
        h = a if lf == 0 else b_; e = 1 if lf == 0 else -1
        for z in (0.35, 1.95): obox(D, V((h + e * 0.24, Y0 - 0.022, z)), V((0.24, 0, 0)), V((0, 0.005, 0)), V((0, 0, 0.024)), C['rustj'])
    obox(D, V((xm, Y0 - 0.0, 1.05)), V((0.2, 0, 0)), V((0, 0.018, 0)), V((0, 0, 0.03)), C['rustj'])
    for x in (DOORX[0] - 0.05, DOORX[1] + 0.05): planke(D, (x, Y0 - 0.0, 0), (x, Y0 - 0.0, DOORH + 0.1), 0.1, 0.1, C['bjelke'], up=(0, 1, 0), rr=rr)
    planke(D, (DOORX[0] - 0.1, Y0 - 0.0, DOORH + 0.05), (DOORX[1] + 0.1, Y0 - 0.0, DOORH + 0.05), 0.11, 0.1, C['bjelke'], up=(0, 1, 0), rr=rr)
    ferdig(D, 11, lambda p, n, m: 0.7 + 0.3 * smooth(p.z / 0.9))


def tak(ny):
    A = Acc('tak%d' % ny); m = C['takny'] if ny else C['takgml']; b = 0.155; L = math.hypot(3.2, RG - roof_h(3.05)); n = int(L / b)
    for sx in (-1, 1):
        e = V((sx * 3.25, 0, roof_h(3.05) + 0.03)); t = V((0, 0, RG + 0.11)); d = t - e; up = V((d.z * sx, 0, -d.x * sx)); up = up if up.z > 0 else -up; up.normalize()
        for k in range(n):
            c = e + d * ((k + 0.5) / n); y = Y0 - 0.2 - rr.uniform(0, 2)
            while y < Y1 + 0.2:
                y1 = min(Y1 + 0.2, y + rr.uniform(1.6, 3.4)); h = hsh(k, int(y * 10), sx)
                if ny: planke(A, c + V((0, max(Y0 - 0.2, y), 0)), c + V((0, y1 - 0.003, 0)), d.length / n - 0.004, 0.02, m, up=up, rr=rr, wob=0.001)
                elif h > 0.13 or k in (0, n - 1): planke(A, c + V((0, max(Y0 - 0.2, y), 0)) - up * rr.uniform(0, 0.02), c + V((0, y1 - rr.uniform(0.003, 0.03), 0)) - up * rr.uniform(0, 0.03), d.length / n - rr.uniform(0.004, 0.02), 0.02, m, up=up, rr=rr, wob=0.005)
                y = y1
        if ny: obox(A, (e + t) / 2 + V((0, (Y0 + Y1) / 2, 0)) + up * 0.03, V((0, (Y1 - Y0) / 2 + 0.3, 0)), d * 0.52, up * 0.006, C['mork'])   # the new roofing over the boards: no light through
        if ny:   # the paper and battens the carpenter left visible at the eaves
            for k in (2, 8, 14):
                if k < n: c = e + d * ((k + 0.02) / n) - up * 0.021; planke(A, c + V((0, Y0, 0)), c + V((0, Y1, 0)), 0.045, 0.02, C['lekte'], up=-up, rr=rr, wob=0.001)
        else:   # the tiles that still lie over the old boards; the sky shows where they are gone
            for j in range(9):
                for i in range(22):
                    if hsh(i, j, sx, 3) < 0.16: continue
                    c = e + d * ((j + 0.5) / 9) + V((0, Y0 - 0.1 + 0.31 * i, 0)) + up * 0.05; obox(A, c, V((0, 0.15, 0)), d * (0.56 / 9), up * 0.012, C['sot'])
    ferdig(A, 13 + ny, (lambda p, n_, m_: 1.0) if ny else (lambda p, n_, m_: (lambda q: (q, q * 1.02, q))(0.55 + 0.7 * hsh(int(p.y * 2.2), int(p.z * 3), 4))))
    if not ny:   # it drips: a bucket under the worst place, a wet patch round it
        ting('wooden_bucket_02', (0.95, 2.95, 0.0), (0, 0, 20), 0.72); dreid('vannspeil', [(0.0, 0.17), (0.19, 0.17)], C['vann'], 24, (0.95, 2.95, 0)); v = flate('vaatt', lambda u, w: V((0.95 + (0.3 + 0.16 * math.sin(u * 6.283 * 3 + 1) + 0.07 * math.sin(u * 6.283 * 7)) * w * math.cos(u * 6.283) * 1.5, 2.95 + (0.3 + 0.16 * math.sin(u * 6.283 * 3 + 1)) * w * math.sin(u * 6.283) * 1.3, 0.0048)), 60, 8, vaat())


def vaat():
    """wet wood: a dark gloss that fades out towards the patch's edge"""
    m = glatt(mat('vaat', (0.02, 0.02, 0.02)), (0.012, 0.010, 0.008), 0.12, bevel=0); t, b = nodes(m); g = t.nodes.new('ShaderNodeNewGeometry'); d = t.nodes.new('ShaderNodeVectorMath'); d.operation = 'DISTANCE'; d.inputs[1].default_value = (0.95, 2.95, 0.0048)
    r = t.nodes.new('ShaderNodeMapRange'); r.inputs[1].default_value = 0.18; r.inputs[2].default_value = 0.42; r.inputs[3].default_value = 0.62; r.inputs[4].default_value = 0.0; t.links.new(g.outputs['Position'], d.inputs[0]); t.links.new(d.outputs['Value'], r.inputs[0]); t.links.new(r.outputs[0], b.inputs['Alpha']); return m


# ---------- the trophy wall ----------
def trofe(ny):
    x0, x1, z0, z1 = WALL; A = Acc('trofe%d' % ny)
    if not ny:
        n = round((z1 - z0) / 0.19); h = (z1 - z0) / n
        for k in range(n):
            z = z0 + (k + 0.5) * h; c = rr.uniform(-0.4, 0.4)
            for a, b in ((x0, c), (c, x1)): planke(A, (a + rr.uniform(-0.02, 0.0), Y1 - 0.045, z), (b - 0.004 + (rr.uniform(-0.03, 0.02) if b == x1 else 0), Y1 - 0.045, z), h - rr.uniform(0.004, 0.016), 0.024, C['spikerv'], up=(0, -1, 0), rr=rr, wob=0.003)
        for x, y, z in SLOTS:
            acyl(A, (x, Y1 - 0.04, z + 0.05), (x + rr.uniform(-0.004, 0.004), Y1 - 0.105, z + 0.062), 0.0036, lambda q: C['rustj'], 7); acyl(A, (x, Y1 - 0.104, z + 0.062), (x, Y1 - 0.107, z + 0.063), 0.009, lambda q: C['rustj'], 8)
        ferdig(A, 21, lambda p, n_, m_: 0.62 + 0.4 * smooth((p.z - z0) / 1.0) * (0.8 + 0.2 * math.sin(p.x * 5 + p.z * 3))); return
    n = 14; w = (x1 - x0) / n
    for k in range(n): planke(A, (x0 + (k + 0.5) * w, Y1 - 0.055, z0), (x0 + (k + 0.5) * w, Y1 - 0.055, z1), w - 0.0025, 0.03, C['eik'], up=(0, -1, 0), rr=rr, wob=0.0004)
    for (a, b, wd, o) in (((x0 - 0.14, z1 + 0.04), (x1 + 0.14, z1 + 0.04), 0.13, 0.09), ((x0 - 0.12, z0 - 0.04), (x1 + 0.12, z0 - 0.04), 0.13, 0.09), ((x0 - 0.04, z0 - 0.1), (x0 - 0.04, z1 + 0.1), 0.12, 0.08), ((x1 + 0.04, z0 - 0.1), (x1 + 0.04, z1 + 0.1), 0.12, 0.08), ((x0, (SLOT_Z[0] + SLOT_Z[1]) / 2 + 0.03), (x1, (SLOT_Z[0] + SLOT_Z[1]) / 2 + 0.03), 0.06, 0.068)):
        planke(A, (a[0], Y1 - o, a[1]), (b[0], Y1 - o, b[1]), wd, 0.05, C['eik'], up=(0, -1, 0), rr=rr, wob=0.0004)
    planke(A, (x0 - 0.2, Y1 - 0.1, z1 + 0.115), (x1 + 0.2, Y1 - 0.1, z1 + 0.115), 0.17, 0.028, C['eik'], rr=rr, wob=0.0004)   # the cornice
    ferdig(A, 22)
    for x, y, z in SLOTS:
        yb = Y1 - 0.055; H = [(x, yb, z + 0.06), (x, yb - 0.05, z + 0.06), (x, yb - 0.075, z + 0.045), (x, yb - 0.075, z + 0.02), (x, yb - 0.055, z + 0.008)]; traad('krok', [lin(H, 0.006)], 0.0055, C['messing'], 10); dreid('rosett', [(0.0, 0.008), (0.012, 0.007), (0.022, 0.0), (0.022, -0.004)], C['messing'], 20, (x, yb, z + 0.06), (90, 0, 0))
        B = Acc('skilt'); zz = z - PLAQ; obox(B, V((x, yb - 0.004, zz)), V((0.165, 0, 0)), V((0, 0.004, 0)), V((0, 0, 0.046)), C['skilt'])
        for dx in (-0.152, 0.152): acyl(B, (x + dx, yb - 0.008, zz), (x + dx, yb - 0.011, zz), 0.006, lambda q: C['krok'], 10)
        ferdig(B)


# ---------- the stove ----------
def ovn():
    sx, sy = STOVE; A = Acc('ovn'); xf = sx - 0.27; J = C['jern']
    H = Acc('helle')
    for k, (x, y, a, b) in enumerate(((sx - 0.18, sy - 0.32, 0.42, 0.3), (sx - 0.2, sy + 0.28, 0.4, 0.3), (sx + 0.38, sy - 0.02, 0.17, 0.62))): obox(H, V((x, y, 0.012)), V((a, 0.01, 0)), V((-0.008, b, 0)), V((0, 0, 0.022)), C['heller'])
    P = Acc('plate')   # iron sheets on the wall behind it
    for k in range(3): obox(P, V((X1 + 0.0, sy - 0.55 + 0.55 * k, 0.9)), V((0.004, 0, 0)), V((0, 0.27, 0)), V((0, 0, 0.88)), C['rustj'])
    ferdig(H, 31); ferdig(P, 32, lambda p, n, m: 0.55 + 0.45 * abs(math.sin(p.z * 2)))
    # legs, the bottom, the firebox with its panels, the flat top; two hollow columns up to a smaller top storey, as the old Norwegian stoves have
    for dx in (-0.2, 0.2):
        for dy in (-0.2, 0.2): traad('bein', [lin([(sx + dx * 0.85, sy + dy * 0.85, 0.2), (sx + dx * 1.1, sy + dy * 1.1, 0.14), (sx + dx * 1.0, sy + dy * 1.0, 0.06), (sx + dx * 1.2, sy + dy * 1.2, 0.03)], 0.01)], 0.02, J, 8)
    def boks(x0, x1, y0, y1, z0, z1, panel=True, front=True):
        t = 0.012
        for a, b, c, d in ((x1 - t, x1, y0, y1), (x0, x1, y0, y0 + t), (x0, x1, y1 - t, y1)): abox(A, a, b, c, d, z0, z1, J)
        if front: abox(A, x0, x0 + t, y0, y1, z0, z1, J)
        for z, e, h in ((z0, 0.022, 0.018), (z0 + 0.02, 0.012, 0.012), (z1 - 0.02, 0.012, 0.012), (z1, 0.028, 0.02)): abox(A, x0 - e, x1 + e, y0 - e, y1 + e, z - h / 2, z + h / 2, J)
        if panel:
            for s, yy in ((-1, y0), (1, y1)):   # a raised frame and a rosette on each side
                m = 0.04
                for a, b, c, d in ((x0 + m, x1 - m, z0 + m, z0 + m + 0.012), (x0 + m, x1 - m, z1 - m - 0.012, z1 - m), (x0 + m, x0 + m + 0.012, z0 + m, z1 - m), (x1 - m - 0.012, x1 - m, z0 + m, z1 - m)): abox(A, a, b, min(yy, yy + s * 0.008), max(yy, yy + s * 0.008), c, d, J)
                for q in range(8): an = q * math.pi / 4; atorus(A, ((x0 + x1) / 2 + 0.05 * math.cos(an), yy + s * 0.004, (z0 + z1) / 2 + 0.05 * math.sin(an)), (0, 1, 0), 0.03, 0.006, lambda a: J, 14, 5)
    y0, y1 = sy - 0.24, sy + 0.24; boks(sx - 0.27, sx + 0.27, y0, y1, 0.2, 0.74, front=False)
    # the front: a frame round the open fire door, the door swung out, an ash drawer
    for a, b, c, d in ((y0, y0 + 0.075, 0.2, 0.74), (y1 - 0.075, y1, 0.2, 0.74), (y0, y1, 0.2, 0.34), (y0, y1, 0.66, 0.74)): abox(A, xf, xf + 0.014, a, b, c, d, J)
    abox(A, xf - 0.012, xf, sy - 0.13, sy + 0.13, 0.235, 0.31, J); dreid('knott', [(0.0, 0.02), (0.012, 0.016), (0.012, 0.004), (0.005, 0.0)], C['messing'], 16, (xf - 0.012, sy, 0.272), (0, -90, 0))
    hy = y1 - 0.07; ca, sa = math.cos(math.radians(112)), math.sin(math.radians(112)); D = lambda s_, z, o: V((xf - 0.006 - s_ * sa + o * ca, hy - s_ * ca * -1 * -1 + o * sa * 0, z))
    q0, q1 = V((xf - 0.004, hy, 0)), V((xf - 0.30, hy + 0.13, 0)); dr = (q1 - q0).normalized(); nr = V((-dr.y, dr.x, 0))
    obox(A, (q0 + q1) / 2 + V((0, 0, 0.5)), dr * (q1 - q0).length / 2, nr * 0.007, V((0, 0, 0.165)), J)
    for e in (-1, 1): obox(A, (q0 + q1) / 2 + V((0, 0, 0.5 + e * 0.13)), dr * 0.13, nr * 0.012, V((0, 0, 0.008)), J); obox(A, (q0 + q1) / 2 + dr * (e * 0.13) + V((0, 0, 0.5)), dr * 0.008, nr * 0.012, V((0, 0, 0.135)), J)
    dreid('haandtak', [(0, 0.05), (0.011, 0.046), (0.013, 0.03), (0.006, 0.015), (0.006, 0.0)], C['messing'], 16, tuple(q1 - dr * 0.03 + nr * -0.01 + V((0, 0, 0.5))), (90, 0, math.degrees(math.atan2(nr.y, nr.x)) + 90))
    for e in (-1, 1): boks(sx - 0.13, sx + 0.13, sy + e * 0.17 - 0.055, sy + e * 0.17 + 0.055, 0.76, 1.02, panel=False)
    boks(sx - 0.2, sx + 0.2, sy - 0.235, sy + 0.235, 1.03, 1.3); obox(A, V((sx - 0.206, sy, 1.165)), V((0.006, 0, 0)), V((0, 0.14, 0)), V((0, 0, 0.085)), J)
    for q in range(6): an = q * math.pi / 3; atorus(A, (sx - 0.213, sy + 0.04 * math.cos(an), 1.165 + 0.04 * math.sin(an)), (1, 0, 0), 0.026, 0.005, lambda a: J, 14, 5)
    acyl(A, (sx, sy, 0.75), (sx, sy, 0.758), 0.13, lambda z: J, 32); atorus(A, (sx, sy, 0.759), (0, 0, 1), 0.1, 0.004, lambda a: J, 32, 5)
    ferdig(A, 33, None, 30)
    # the pipe: up, an elbow's collar, through the roof
    top = roof_h(sx) + 0.4; dreid('ror', [(0.062, 1.3), (0.062, 1.62), (0.07, 1.62), (0.07, 1.67), (0.062, 1.67), (0.062, 2.2), (0.069, 2.2), (0.069, 2.24), (0.062, 2.24), (0.062, top)], J, 32, (sx + 0.04, sy, 0)); dreid('krage', [(0.062, 0.0), (0.12, -0.02), (0.125, -0.028)], J, 32, (sx + 0.04, sy, roof_h(sx) - 0.06))
    # the fire: birch burnt through, embers, flames
    F = Acc('kubber')
    for (a, b, r) in (((sx - 0.18, sy - 0.12, 0.375), (sx + 0.15, sy + 0.1, 0.39), 0.04), ((sx - 0.17, sy + 0.12, 0.375), (sx + 0.14, sy - 0.08, 0.39), 0.036), ((sx - 0.2, sy - 0.02, 0.44), (sx + 0.1, sy + 0.05, 0.46), 0.037)): acyl(F, a, b, r, lambda z: C['sot'], 9)
    ferdig(F)
    E = Acc('glor'); R = random.Random(3)
    for k in range(70): c = V((sx + R.uniform(-0.23, 0.15), sy + R.uniform(-0.16, 0.16), 0.34 + R.uniform(0, 0.03))); arock(E, c, R.uniform(0.012, 0.024), (1, 1, 0.8), R, lambda n, q: C['glo'] if R.random() < 0.75 else C['aske'])
    E.done()
    for k in range(13):
        x, y = sx + R.uniform(-0.17, 0.08), sy + R.uniform(-0.12, 0.12); h = R.uniform(0.09, 0.21); w = R.uniform(0.018, 0.035); m = C['flamme2'] if k % 3 == 0 else C['flamme']; ph = R.uniform(0, 6)
        dreid('fl', [(w * s, h * z) for s, z in ((0.35, 0), (0.85, 0.12), (1.0, 0.28), (0.8, 0.5), (0.45, 0.74), (0.16, 0.92), (0.0, 1.0))], m, 10, (x, y, 0.40 + R.uniform(0, 0.05)), (R.uniform(-10, 10), R.uniform(-10, 10), 0))
    # the coffee pot on the ring, a pot holder, the woodpile, the chopping block with the axe
    kaffekjele((sx - 0.015, sy, 0.762), 200, 0.72); V_ = Acc('ved')
    R = random.Random(8); z = 0.03
    for lag in range(6):
        y = sy + 0.5; h = 0.105
        while y < sy + 1.95:
            w = R.uniform(0.09, 0.15); kloyv(V_, V((X1 - 0.33 + R.uniform(-0.03, 0.03), y + w / 2, z + h * lag)), R.uniform(0.36, 0.42), w, h, R); y += w * 0.98
    for x in (0,): pass
    ferdig(V_, 35)
    for y in (sy + 0.47, sy + 2.0): S_ = Acc('stolpe'); planke(S_, (X1 - 0.32, y, 0), (X1 - 0.32, y, 0.95), 0.07, 0.05, C['graa'], up=(-1, 0, 0), rr=rr); ferdig(S_, 36)
    B = Acc('stabbe'); hogg((1.62, 4.75, 0), 0.19, 0.42, B); ferdig(B, 37); ting('wooden_axe', (1.62, 4.72, 0.62), (8, 180, 70))


def kloyv(A, c, L, w, h, R):
    """a split log lying along x: bark on the round side, two fresh faces"""
    a = R.uniform(-0.5, 0.5) + (math.pi if R.random() < 0.4 else 0); r = h * 0.98; n = 5; P = []
    for k in range(n + 1): t = -0.75 + 1.5 * k / n; P.append((math.sin(t) * r * 0.72, math.cos(t) * r * 0.55))
    P.append((0.0, -r * 0.52)); rot = lambda y, z: (y * math.cos(a) - z * math.sin(a), y * math.sin(a) + z * math.cos(a)); Q = [rot(*p) for p in P]; e = R.uniform(-0.015, 0.015)
    F = [[A.v(c + V((s * L / 2, q[0], q[1] + (e if s > 0 else 0)))) for q in Q] for s in (-1, 1)]; m = len(Q)
    for k in range(m): A.f([F[0][k], F[0][(k + 1) % m], F[1][(k + 1) % m], F[1][k]], C['bark'] if k < n else C['ved'], V((0, (Q[k][0] + Q[(k + 1) % m][0]) / 2, (Q[k][1] + Q[(k + 1) % m][1]) / 2)))
    A.f(F[0], C['ved'], (-1, 0, 0)); A.f(F[1], C['ved'], (1, 0, 0))


def hogg(c, r, h, A):
    n = 18; c = V(c); q = [1 + 0.05 * math.sin(3 * k * 0.349 + 1) + rr.uniform(-0.02, 0.02) for k in range(n)]; R = [[A.v(c + V((r * q[k] * f * math.cos(2 * math.pi * k / n), r * q[k] * f * math.sin(2 * math.pi * k / n), z))) for k in range(n)] for f, z in ((1.12, 0), (1.0, h * 0.4), (0.98, h))]
    for a, b in zip(R, R[1:]):
        for k in range(n): A.f([a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]], C['bark'], (a[k].co + a[(k + 1) % n].co) / 2 - c)
    A.f(R[-1], C['ved'], (0, 0, 1))


def kaffekjele(c, a=0, s=1.0):
    """the black-blue enamel coffee pot every stove had"""
    q = lambda P: [(r * s, z * s) for r, z in P]; c = V(c)
    dreid('kjele', q([(0.0, 0.0), (0.098, 0.0), (0.105, 0.008), (0.103, 0.05), (0.088, 0.115), (0.070, 0.158), (0.066, 0.165), (0.071, 0.172)]), C['emalje'], 40, c); dreid('lokk', q([(0.070, 0.170), (0.060, 0.186), (0.03, 0.197), (0.012, 0.2), (0.009, 0.208), (0.014, 0.218), (0.0, 0.226)]), C['emalje'], 32, c)
    an = math.radians(a); d = V((math.cos(an), math.sin(an), 0)); P = lambda r, z: c + (d * r + V((0, 0, z))) * s
    for k in range(1): traad('tut', [lin([P(0.085, 0.075), P(0.125, 0.095), P(0.145, 0.135), P(0.165, 0.165)], 0.006)], 0.015 * s, C['emalje'], 14)
    traad('hank', [lin([P(-0.072, 0.155), P(-0.125, 0.16), P(-0.14, 0.11), P(-0.098, 0.055)], 0.006)], 0.0075 * s, C['emalje'], 10)


def krus(c, m, a=0):
    c = V(c); dreid('krus', [(0.0, 0.004), (0.036, 0.0), (0.040, 0.004), (0.041, 0.08), (0.043, 0.083), (0.039, 0.082), (0.038, 0.01), (0.0, 0.008)], m, 32, c); an = math.radians(a); d = V((math.cos(an), math.sin(an), 0))
    traad('hk', [lin([c + d * 0.04 + V((0, 0, 0.065)), c + d * 0.068 + V((0, 0, 0.06)), c + d * 0.066 + V((0, 0, 0.03)), c + d * 0.04 + V((0, 0, 0.02))], 0.004)], 0.004, m, 8)


# ---------- the bench ----------
def benk(ny):
    bx, y0, y1 = BENCH; xw = X0 + 0.02; xe = xw + 0.74; A = Acc('benk%d' % ny); R = random.Random(12)
    if not ny:   # the old trestle: a sagging plank, rust and rubbish
        for y in (y0 + 0.45, y1 - 0.45):
            for s in (-1, 1):
                for x in (xw + 0.1, xe - 0.1): planke(A, (x, y + s * 0.22, 0), (x, y + s * 0.03, 0.74), 0.07, 0.045, C['graa'], up=(1, 0, 0), rr=rr)
            planke(A, (xw + 0.03, y, 0.8), (xe, y, 0.8), 0.09, 0.07, C['graa'], rr=rr); planke(A, (xw + 0.1, y - 0.14, 0.3), (xw + 0.1, y + 0.14, 0.3), 0.06, 0.025, C['graa'], rr=rr)
        for x, w, b, e in ((xw + 0.17, 0.26, -0.05, 0.0), (xw + 0.52, 0.24, -0.085, 0.25)): planke(A, (x, y0 + 0.05 + e, 0.845), (x + 0.02, y1 - 0.1, 0.84), w, 0.04, C['graa'], rr=rr, bow=b, seg=8, wob=0.006)
        planke(A, (xe + 0.18, y0 + 0.5, 0.02), (xw + 0.36, y0 + 0.9, 0.80), 0.2, 0.035, C['graa'], up=(0.6, 0, 0.6), rr=rr)   # a board that fell off
        ferdig(A, 41, lambda p, n, m: 0.6 + 0.4 * smooth(p.z / 0.6))
        ting('rusted_hacksaw', (xw + 0.45, y0 + 1.0, 0.80), (90, 0, 60)); ting('crowbar_01', (xw + 0.5, y0 + 1.62, 0.79), (90, 0, 100)); ting('metal_jug', (xw + 0.25, y1 - 0.35, 0.0), (0, 0, 30)); ting('oil_tin', (xw + 0.22, y1 - 0.42, 0.835), (0, 0, 200)); ting('wooden_bucket_01', (xw + 0.4, y0 + 0.18, 0.12), (90, 0, 50), only=['wooden_bucket_01'])
        G = garnhaug_(V((xw + 0.4, (y0 + y1) / 2 + 0.1, 0.0)), 0.55, 0.4, 0.42, 'garn_b', 7); return
    n = 4; w = 0.72 / n
    for k in range(n): planke(A, (xw + (k + 0.5) * w, y0, 0.92), (xw + (k + 0.5) * w, y1, 0.92), w - 0.003, 0.065, C['benk'], rr=rr, wob=0.001)
    for y in (y0 + 0.1, (y0 + y1) / 2, y1 - 0.1):
        for x in (xw + 0.07, xe - 0.1): planke(A, (x, y, 0), (x, y, 0.855), 0.09, 0.09, C['benk'], up=(1, 0, 0), rr=rr)
        planke(A, (xw, y, 0.24), (xe - 0.05, y, 0.24), 0.07, 0.05, C['benk'], rr=rr)
    for k in range(4): planke(A, (xw + 0.09 + 0.155 * k, y0 + 0.06, 0.265), (xw + 0.09 + 0.155 * k, y1 - 0.06, 0.265), 0.145, 0.025, C['graa'], rr=rr)
    planke(A, (xe - 0.055, y0 + 0.05, 0.79), (xe - 0.055, y1 - 0.05, 0.79), 0.13, 0.03, C['benk'], up=(1, 0, 0), rr=rr)
    for k in range(3):   # three drawers with a turned knob
        ya = y0 + 0.18 + k * 0.72; obox(A, V((xe - 0.045, ya + 0.32, 0.665)), V((0.012, 0, 0)), V((0, 0.3, 0)), V((0, 0, 0.075)), C['benk']); dreid('knott', [(0.0, 0.035), (0.017, 0.03), (0.019, 0.02), (0.009, 0.008), (0.012, 0.0)], C['messing'], 20, (xe - 0.034, ya + 0.32, 0.665), (0, 90, 0)); abox(A, xw + 0.2, xe - 0.06, ya, ya + 0.64, 0.58, 0.6, C['graa'])
    # the tool board on both sides of the window, a shelf under it
    for a, b in ((y0 - 0.05, WIN_L[0][0] - 0.12), (WIN_L[0][1] + 0.12, y1 + 0.35)):
        nb = 5; h = 1.0 / nb
        for k in range(nb): planke(A, (X0 - 0.005, a, 1.12 + (k + 0.5) * h), (X0 - 0.005, b, 1.12 + (k + 0.5) * h), h - 0.003, 0.022, C['lys'], up=(1, 0, 0), rr=rr, wob=0.001)
    ferdig(A, 42, lambda p, n, m: 0.72 + 0.28 * smooth(p.z / 0.8))
    z = 0.921; T = ting
    T('bench_vice_01', (xe - 0.13, y1 - 0.32, z), (0, 0, 90), 1.0, only=['bench_vice']); T('hand_plane_no4', (xw + 0.44, y0 + 0.75, z), (0, 0, 68)); T('cross_pein_hammer', (xw + 0.55, y0 + 1.32, z + 0.016), (90, 0, 35)); T('small_oil_can_01', (xw + 0.16, y1 - 0.62, z), (0, 0, 200)); T('screwdrivers_02', (xw + 0.52, y0 + 1.6, z + 0.014), (0, 0, 20)); T('fish_knife', (xw + 0.6, y0 + 0.4, z + 0.01), (90, 0, 110))
    T('oil_tin', (xw + 0.12, y0 + 0.16, z), (0, 0, 170)); T('Lantern_01', (xw + 0.2, y0 + 0.36, z), (0, 0, 40), 1.15); krus((xw + 0.62, y0 + 0.95, z), C['emaljeh'], 40); T('seadogs_compass', (xw + 0.15, (y0 + y1) / 2 - 0.42, z), (0, 0, -70))
    yb = WIN_L[0][1] + 0.22; T('handsaw_wood', (X0 + 0.03, yb + 0.22, 1.86), (0, -8, 90 - 90), 1.0) ; T('vintage_hand_drill', (X0 + 0.07, yb + 0.62, 1.55), (0, 0, 90)); T('pipe_wrench', (X0 + 0.04, yb + 0.44, 1.42), (0, 0, 90))
    T('wooden_hammer_01', (X0 + 0.03, yb + 0.06, 1.4), (0, 0, 90)); T('hatchet', (X0 + 0.03, y0 + 0.02, 1.62), (0, 0, 0)); T('rusted_hacksaw', (X0 + 0.03, y0 + 0.05, 1.34), (0, 90, 90), 0.8)
    H = Acc('stemjern')   # a rail of chisels
    for k in range(6):
        y = yb + 0.02 + 0.055 * k; L = 0.13 + 0.02 * (k % 3); acyl(H, (X0 + 0.04, y, 1.25), (X0 + 0.04, y, 1.36), 0.012, lambda q: C['benk'], 12); obox(H, V((X0 + 0.04, y, 1.25 - L / 2)), V((0.002, 0, 0)), V((0, 0.006 + 0.0015 * k, 0)), V((0, 0, L / 2)), C['staal'])
    planke(H, (X0 + 0.04, yb - 0.03, 1.245), (X0 + 0.04, yb + 0.33, 1.245), 0.05, 0.02, C['benk'], rr=rr); ferdig(H, 43)
    # jars of nails and hooks on the lower shelf, tins, a coil; the half-built boat model
    for k in range(5): glasskrukke((xw + 0.18 + 0.02 * (k % 2), y0 + 0.3 + 0.13 * k, 0.266), R)
    T('wooden_crate_02', (xw + 0.36, y1 - 0.75, 0.266), (0, 0, 88), 0.62); T('pot_enamel_01', (xw + 0.45, y0 + 1.25, 0.266), (0, 0, 30), 0.9)
    baatmodell((xw + 0.4, (y0 + y1) / 2 + 0.2, z), 0.62, 95)
    S = Acc('spon'); 
    for k in range(40): c = V((xw + 0.45 + R.gauss(0, 0.12), y0 + 0.6 + R.gauss(0, 0.22), z + 0.004)); atorus(S, c, (R.uniform(-1, 1), R.uniform(-1, 1), 0.4), 0.007 + 0.004 * R.random(), 0.0012, lambda a: C['ved'], 10, 3, 0, R.uniform(3, 6))
    ferdig(S)
    T('wooden_stool_01', (xe + 0.5, y0 + 1.05, 0.0), (0, 0, 25))


def glasskrukke(c, R):
    c = V(c); h = R.uniform(0.12, 0.16); r = 0.042; g = dreid('krukke', [(0.0, 0.0), (r, 0.002), (r, h * 0.78), (r * 0.8, h * 0.88), (r * 0.8, h)], C['glass'], 28, c); g.visible_shadow = False
    dreid('kl', [(r * 0.86, h * 0.9), (r * 0.86, h * 1.03), (0.0, h * 1.04)], C['staal'], 28, c); A = Acc('spiker')
    for k in range(46): p = c + V((R.uniform(-1, 1) * r * 0.6, R.uniform(-1, 1) * r * 0.6, 0.01 + R.random() * h * 0.5)); d = V((R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(-0.5, 0.5))).normalized() * 0.018; acyl(A, p - d, p + d, 0.0016, lambda q: C['rustj'], 4)
    A.done()


def baatmodell(c, L, a):
    """a model of a Nordland boat with some of its strakes on: the hull as a loft, ribs, a keel with high stems"""
    c = V(c); an = math.radians(a); d = V((math.cos(an), math.sin(an), 0)); s = V((-d.y, d.x, 0)); P = lambda x, y, z: c + d * x + s * y + V((0, 0, z + 0.012))
    def half(t, k):   # t along (0-1), k up the side (0-1)
        x = (t - 0.5) * 2; b = max(0.0, 1 - abs(x) ** 2.4) ** 0.75; y = 0.13 * L * b * (0.12 + 0.88 * k ** 0.62) * (k > 0); z = L * (0.02 + 0.105 * k * (1 + 0.9 * abs(x) ** 3) + 0.11 * abs(x) ** 5); return x * L * 0.5 * (1 + 0.04 * k), y, z
    for sg in (-1, 1): flate('skrog', lambda u, v: P(*(lambda q: (q[0], sg * q[1], q[2]))(half(u, v * (1.0 if sg < 0 else 0.62)))), 40, 10, C['lys'], 0.004)
    K = [P(*half(k / 30, 0)) for k in range(31)]; Q = [P(L * 0.55 * sg, 0, L * 0.30) for sg in (-1, 1)]; traad('kjol', [lin([Q[0]] + K[1:-1:3] + [Q[1]], 0.008)], 0.006, C['benk'], 6)
    for k in range(2, 11): t = k / 12; traad('spant', [lin([P(*(lambda q: (q[0], -q[1] * 0.97, q[2]))(half(t, 1 - j / 6))) for j in range(6)] + [P(*half(t, j / 6)) for j in range(0, 7)], 0.01)], 0.0035, C['ved'], 5)
    A = Acc('krybbe'); [obox(A, P(x, 0, -0.004), s * 0.09, d * 0.012, V((0, 0, 0.012)), C['graa']) for x in (-L * 0.25, L * 0.25)]; ferdig(A)


def garnhaug_(c, sx, sy, h, m, seed, flott=True):
    """a net thrown in a heap: layers of folds, its floats along the edge"""
    R = random.Random(seed); f = [R.uniform(0, 6.3) for _ in range(8)]
    def top(x, y): q = max(0.0, 1 - x * x - y * y); return h * q ** 0.7 * (0.72 + 0.2 * math.sin(4.1 * x + 2.3 * y + f[0]) + 0.16 * math.sin(8.3 * x - 5.1 * y + f[1]) + 0.12 * math.sin(14 * y + 6 * x + f[2])) + 0.012
    for lag in range(4):
        k = 1 - 0.03 * lag; a0 = R.uniform(0, 3)
        def S(u, v):
            x, y = u * 2 - 1, v * 2 - 1; q = math.sqrt(max(1e-9, x * x + y * y)); m_ = max(abs(x), abs(y)); x, y = x * m_ / q, y * m_ / q; xr, yr = x * math.cos(a0) - y * math.sin(a0), x * math.sin(a0) + y * math.cos(a0)
            w = 0.05 * math.sin(xr * 17 + f[lag] + yr * 4) + 0.03 * math.sin(yr * 23 + f[lag + 2]); return c + V((xr * sx * k * (1 + w), yr * sy * k * (1 + w), max(0.006, top(xr, yr) * k + 0.02 * math.sin(xr * 31 + f[lag + 3]) * math.sin(yr * 27 + f[lag + 1]) - 0.012 * lag)))
        garnduk('garn', S, 58, 58, 0.0011, C[m])
    inner = flate('garnkjerne', lambda u, v: (lambda x, y: c + V((x * sx * 0.93, y * sy * 0.93, max(0.0, top(x, y) * 0.86 - 0.02))))((u * 2 - 1) * math.sqrt(max(0, 1 - (v * 2 - 1) ** 2 / 2)), (v * 2 - 1) * math.sqrt(max(0, 1 - (u * 2 - 1) ** 2 / 2))), 40, 40, C['garnk'] if 'garnk' in C else C['mork'])
    if flott:
        for j in range(3):
            y = -0.55 + 0.5 * j; P = lin([c + V((x * sx, (y + 0.22 * math.sin(3.1 * x + f[j]) + 0.1 * math.sin(7 * x + f[j + 3])) * sy, top(x, y + 0.22 * math.sin(3.1 * x + f[j]) + 0.1 * math.sin(7 * x + f[j + 3])) + 0.02)) for x in [-0.95 + 0.1 * i for i in range(20)]], 0.012); tauverk('telne', [P[::4]], 0.004, C['tau_l'])
            for i in range(6, len(P) - 8, 11): q = P[i]; d = (P[i + 3] - P[i - 3]).normalized(); korkflott(q, d, C['kork'])


def korkflott(p, d, m, r=0.026, L=0.075):
    o = dreid('kork', [(0.004, -L / 2), (r * 0.8, -L / 2), (r, -L * 0.36), (r, L * 0.36), (r * 0.8, L / 2), (0.004, L / 2)], m, 14, p); o.rotation_euler = V((0, 0, 1)).rotation_difference(V(d)).to_euler(); return o


# ---------- what has gathered there ----------
def farstavle():
    """the varnished board Father's cod is mounted on (the game hangs the fish itself in front of it), with its small brass plate"""
    x, y, z = 0.0, Y1 - 0.062, 1.55 + 0.82; A = Acc('farstavle'); n = 72; R = []
    def ring(k, o):   # a long oval with drawn-in ends
        P = []
        for i in range(n): a = 2 * math.pi * i / n; c, s = math.cos(a), math.sin(a); e = 0.62; P.append(A.v(V((x + k * 0.61 * math.copysign(abs(c) ** e, c), y - o, z + (0.215 * k - 0.0 * abs(c)) * math.copysign(abs(s) ** e, s)))))
        return P
    R = [ring(1.0, 0.0), ring(1.0, 0.014), ring(0.975, 0.024), ring(0.95, 0.026), ring(0.935, 0.034)]
    for a, b in zip(R, R[1:]):
        for i in range(n): c = (a[i].co + b[(i + 1) % n].co) / 2; A.f([a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]], C['eik'], (c.x - x, -0.12, (c.z - z) * 2))
    A.f(R[-1], C['eik'], (0, -1, 0)); ferdig(A, 61); B = Acc('farskilt'); obox(B, V((x, y - 0.036, z - 0.165)), V((0.11, 0, 0)), V((0, 0.003, 0)), V((0, 0, 0.022)), C['skilt']); ferdig(B, 62)


def losore():
    T = ting; R = random.Random(21); farstavle()
    # left, from the door: sea chest with a wicker basket, nets hung to dry between two posts, glass floats
    T('wooden_crate_01', (X0 + 0.36, 0.78, 0.008), (0, 0, 92), 1.05); T('wicker_basket_01', (X0 + 0.34, 0.72, 0.38), (0, 0, 80)); kv = kveilpunkt((X0 + 0.34, 0.72, 0.40), 0.12, 6, 0.007, R); tauverk('linekveil', [kv], 0.007, C['tau_l'])
    def heng(u, v):
        y = 0.18 + 1.55 * u; fold = 0.05 * math.sin(u * 38) * (0.3 + 0.7 * v) + 0.03 * math.sin(u * 71 + 1); sag = 0.10 * math.sin(math.pi * ((u * 2) % 1)); return V((X0 + 0.12 + fold * 0.9, y, 2.32 - sag - (1.42 - 0.3 * math.sin(u * 5 + 1)) * v))
    garnduk('hengegarn', heng, 150, 78, 0.0010, C['garn']); garnduk('hengegarn2', lambda u, v: heng(min(1, u * 0.92 + 0.05), v * 0.93) + V((0.045, 0, 0)), 130, 70, 0.0010, C['garn'])
    top = [heng(k / 24, 0) + V((0.03, 0, 0.01)) for k in range(25)]; tauverk('flottelne', [top], 0.006, C['tau_l'])
    for k in range(1, 24, 2): korkflott(top[k], top[min(24, k + 1)] - top[k - 1], C['kork'])
    for k, (y, z, q, g) in enumerate(((0.42, 1.66, 0.105, 'gronngl'), (0.64, 1.42, 0.082, 'blaagl'), (1.62, 1.78, 0.095, 'gronngl'))): glasskule((X0 + 0.26, y, z), q, C[g], (X0 + 0.14, y, 2.3))
    # the barrel, the line tub with its hooks along the rim
    T('wooden_barrels_01', (-2.52, 1.62, 0.0), (0, 0, 0), 0.85, only=['barrel01']) if False else None
    linestamp((-2.36, 1.62, 0.0), R)
    # behind: oilskins on their pegs, boots, spade and broom by the door
    P = Acc('knagg'); planke(P, (1.28, Y0 + 0.045, 1.78), (2.85, Y0 + 0.045, 1.78), 0.1, 0.025, C['graa'], up=(0, 1, 0), rr=rr)
    for x in (1.45, 1.88, 2.3, 2.7): acyl(P, (x, Y0 + 0.045, 1.78), (x, Y0 + 0.14, 1.805), 0.012, lambda q: C['graa'], 10, r1=0.009)
    ferdig(P, 51); oljejakke((1.82, Y0 + 0.17, 1.78), C['olje'], 1); oljejakke((2.42, Y0 + 0.16, 1.78), C['oljeg'], 4); T('fishermans_hat', (1.45, Y0 + 0.16, 1.76), (70, 0, 180))
    T('rubber_boots', (1.72, Y0 + 0.42, 0.003), (0, 0, 168), 1.0, only=['boots_l', 'boots_r']); T('rusted_spade_01', (-1.42, Y0 + 0.12, 0.52), (8, 0, 180)); T('wooden_broom', (-1.7, Y0 + 0.16, 0.13), (6, 4, 170))
    T('metal_jerrycan_green', (-2.25, 0.32, 0.0), (0, 0, 200)); T('lifebuoy', (X1 - 0.12, 3.02, 1.98), (0, 4, 90), 0.92)
    # right: oars and a boat hook on the wall, buoys on the floor and hung, a grapnel, coils on pegs
    for k, (z, dy) in enumerate(((2.44, 0.0), (2.33, 0.12))): aare((X1 - 0.10, 0.25 + dy, z), (X1 - 0.10, 3.35 + dy, z + 0.02))
    KN = Acc('aarekrok')
    for y in (0.75, 2.75): [obox(KN, V((X1 - 0.09, y, z)), V((0.09, 0, 0)), V((0, 0.014, 0)), V((0, 0, 0.012)), C['graa']) for z in (2.375, 2.265)]
    ferdig(KN, 52)
    B = Acc('blaaser'); KT.blaase(B, (X1 - 0.35, 0.42, 0.235), 0.235, C['rod'], C['blaa'], (0.5, 0.3, 0.8), 28); KT.blaase(B, (X1 - 0.30, 0.92, 0.205), 0.205, C['rod'], C['blaa'], (-0.6, 0.4, 0.5), 28); KT.blaase(B, (X1 - 0.72, 0.62, 0.165), 0.165, C['hvit'], C['blaa'], (-0.5, -0.3, 0.6), 28); B.done(40)
    tauverk('blaasetau', [[(X1 - 0.23, 0.49, 0.46), (X1 - 0.35, 0.62, 0.42), (X1 - 0.55, 0.85, 0.10), (X1 - 0.62, 1.15, 0.012), (X1 - 0.4, 1.35, 0.012), (X1 - 0.75, 1.42, 0.012)]], 0.009, C['tau'])
    for y, z, q, m, rad in ((0.55, 1.55, 0.17, 'tau', 0.011), (0.98, 1.5, 0.15, 'tau_b', 0.007), (2.62, 1.52, 0.16, 'tau_l', 0.009)):
        P = []
        for k in range(16 * 9): a = 2 * math.pi * k / 16; P.append(V((X1 - 0.05 - 0.05 * R.random() - 0.02 * math.sin(a * 0.31), y + q * (0.82 + 0.05 * math.sin(a * 0.27)) * math.sin(a), z - q * 1.25 + q * 1.3 * math.cos(a) * (1 + 0.05 * math.sin(a * 0.19)))))
        tauverk('kveil', [P], rad, C[m]); Kn = Acc('pinne'); acyl(Kn, (X1 + 0.02, y, z), (X1 - 0.15, y, z + 0.015), 0.012, lambda q_: C['graa'], 10); ferdig(Kn, 53)
    dregg((X1 - 0.42, 2.45, 0.0)); T('wooden_crate_02', (X1 - 0.36, 1.85, 0.008), (0, 0, 3), 0.8)
    # overhead, on the tie beams: a mast with its sail furled round it, spare planks, an old rudder, more oars, a lantern hanging
    zb = EA + 0.145; M = Acc('lager')
    for k, (x, w, m, l0, l1) in enumerate(((-1.35, 0.2, 'graa', 0.2, 5.8), (-1.12, 0.17, 'lys', 0.9, 6.2), (-1.3, 0.18, 'graa', 1.4, 6.1), (-1.6, 0.15, 'vegg2', 0.1, 5.2))): planke(M, (x, l0, zb + 0.03 + 0.032 * (k > 1)), (x + rr.uniform(-0.05, 0.05), l1, zb + 0.03 + 0.032 * (k > 1)), w, 0.028, C[m], rr=rr, wob=0.004)
    acyl(M, (1.15, 0.1, zb + 0.075), (1.22, 6.3, zb + 0.062), 0.062, lambda q: C['lys'], 16, r1=0.045); ferdig(M, 54)
    seil((1.18, 0.9, zb + 0.1), (1.22, 5.3, zb + 0.1)); aare((0.62, 1.1, zb + 0.04), (0.55, 4.4, zb + 0.04), flat=True); aare((0.78, 0.8, zb + 0.04), (0.74, 4.1, zb + 0.04), flat=True)
    lantern()
    # beside the wall: a stool with the chart, a crowbar, a small heap of nets in the far left corner, the lamp over the wall
    garnhaug_(V((-2.35, 5.65, 0.0)), 0.5, 0.52, 0.5, 'garn', 3); T('wooden_bucket_01', (2.42, Y1 - 0.42, 0.0), (0, 0, 40), 0.85) if False else None
    vegglampe(); T('wooden_barrels_01', (-2.55 + 2.0, 0, 0), (0, 0, 0), 0.8, only=['barrel01']) if False else None
    tonne_((2.62, Y1 - 0.42, 0.0)); tauverk('golvkveil', [kveilpunkt((-1.35, 4.95, 0.004), 0.2, 7, 0.011, R, h=3) + [V((-1.1, 5.2, 0.012)), V((-0.8, 5.25, 0.012)), V((-0.62, 5.45, 0.012))]], 0.011, C['tau_l'])


def tonne_(c):
    """a herring barrel from the kit, laid with the photographed wood"""
    A = Acc('tonne'); KT.tonne(A, V(c), C['spikerv'], C['rustj'], 0.8, 0.27, 24); ferdig(A, 59)


def linestamp(c, R):
    """a tub of long-line: the line in rings, the hooks in rows on the rim"""
    c = V(c); ting('wooden_bucket_02', c, (0, 0, 15), 1.05); P = []
    for k in range(22 * 16): a = 2 * math.pi * k / 16; q = 0.22 * (0.45 + 0.55 * abs(math.sin(k * 0.021))) + R.uniform(-0.006, 0.006); P.append(c + V((q * math.cos(a), q * math.sin(a), 0.27 + 0.0002 * k + R.uniform(0, 0.012))))
    tauverk('linekveil', [P], 0.0042, C['line']); K = []
    for k in range(34):
        a = -2.6 + 0.115 * k; p = c + V((0.292 * math.cos(a), 0.292 * math.sin(a), 0.372)); o = V((math.cos(a), math.sin(a), 0)); K.append(lin([p - o * 0.03 + V((0, 0, -0.03)), p + V((0, 0, 0.004)), p + o * 0.022 + V((0, 0, -0.016)), p + o * 0.020 + V((0, 0, -0.040)), p + o * 0.008 + V((0, 0, -0.036))], 0.006))
    traad('angler', K, 0.0014, C['staal'], 5)


def glasskule(c, r, m, opp):
    """a glass float in its net of tarred cord"""
    c = V(c); g = dreid('kule', [(r * math.sin(math.pi * k / 24), -r * math.cos(math.pi * k / 24)) for k in range(25)], m, 48, c); s = g.modifiers.new('s', 'SOLIDIFY'); s.thickness = 0.004; L = []
    for k in range(9):
        a0 = 2 * math.pi * k / 9
        for sg in (-1, 1): L.append([c + V((math.sin(t) * math.cos(a0 + sg * t * 0.9), math.sin(t) * math.sin(a0 + sg * t * 0.9), -math.cos(t))) * (r * 1.02) for t in [math.pi * j / 22 for j in range(23)]])
    traad('nett', L, 0.0022, C['tau'], 5); tauverk('oppheng', [[c + V((0, 0, r)), (c + V(opp)) / 2 + V((0.01, 0.01, 0.1)), V(opp)]], 0.0035, C['tau'])


def oljejakke(p, m, seed):
    """an oilskin jacket on its peg: gathered at the neck, folds that open downwards, the sleeves hanging"""
    p = V(p); R = random.Random(seed); f = [R.uniform(0, 6) for _ in range(6)]
    def S(u, v):
        a = 2 * math.pi * u; w = (0.05 + 0.185 * smooth(v / 0.18) + 0.03 * v); d = 0.04 + 0.055 * smooth(v / 0.25) + 0.02 * v; k = 1 + (0.05 + 0.13 * v) * math.sin(7 * a + f[0] + 1.5 * v) + 0.05 * v * math.sin(13 * a + f[1]) + 0.02 * math.sin(9 * v + 3 * a + f[2])
        return p + V((w * k * math.cos(a), 0.0 + d * k * math.sin(a), -0.02 - 0.80 * v - (0.02 * math.cos(a) ** 2 if v < 0.2 else 0) - 0.05 * smooth(v / 0.2) * abs(math.cos(a)) ** 3))
    flate('jakke', S, 120, 60, m, 0.002)
    for sg in (-1, 1):
        def E(u, v, sg=sg): a = 2 * math.pi * u; q = (0.062 - 0.012 * v) * (1 + 0.13 * math.sin(3 * a + 11 * v + f[3]) + 0.09 * math.sin(26 * v + f[4]) * math.cos(a)); return p + V((sg * (0.185 + 0.055 * smooth(v / 0.3)) + q * math.cos(a), 0.012 + 0.03 * math.sin(2.4 * v) + q * 0.8 * math.sin(a), -0.10 - 0.62 * v))
        flate('erme', E, 28, 60, m, 0.002)
    flate('hette', lambda u, v: p + V((0.085 * math.cos(math.pi * (u - 0.0)) * (1 - 0.3 * v), 0.05 + 0.055 * math.sin(math.pi * u) * (1 - v * 0.6) + 0.02 * math.sin(9 * u), 0.03 - 0.20 * v + 0.012 * math.sin(12 * u + 5 * v))), 30, 16, m, 0.002)


def aare(p, q, flat=False):
    """an oar: a round loom, a square part by the thole, a long narrow blade"""
    p, q = V(p), V(q); d = (q - p); L = d.length; d.normalize(); up = V((0, 0, 1)) if not flat else V((1, 0, 0)); up = (up - d * up.dot(d)).normalized(); s = d.cross(up); A = Acc('aare'); R = []
    for t, a, b in ((0, 0.014, 0.014), (0.035, 0.017, 0.017), (0.04, 0.027, 0.027), (0.3, 0.029, 0.029), (0.62, 0.024, 0.024), (0.70, 0.032, 0.018), (0.80, 0.058, 0.010), (0.97, 0.066, 0.007), (1.0, 0.055, 0.005)): c = p + d * (L * t); R.append([A.v(c + up * (a * math.cos(2 * math.pi * k / 14)) + s * (b * math.sin(2 * math.pi * k / 14))) for k in range(14)])
    for a, b in zip(R, R[1:]):
        for k in range(14): A.f([a[k], a[(k + 1) % 14], b[(k + 1) % 14], b[k]], C['lys'], (a[k].co + a[(k + 1) % 14].co) / 2 - sum((v.co for v in a), V()) / 14)
    A.f(R[0], C['lys'], -d); A.f(R[-1], C['lys'], d); ferdig(A, 55)


def seil(p, q):
    """the sail furled round the mast and lashed"""
    p, q = V(p), V(q); d = q - p; L = d.length
    def S(u, v): a = 2 * math.pi * u; r = (0.085 + 0.025 * math.sin(v * 9) * math.sin(math.pi * v)) * (1 + 0.16 * math.sin(5 * a + v * 14) + 0.10 * math.sin(9 * a - v * 23)) * (0.55 + 0.45 * smooth(min(v, 1 - v) * 9)) * (1 - 0.18 * abs(math.sin(math.pi * v * 6)) ** 14); return p + d * v + V((r * math.cos(a), 0, r * math.sin(a) * 0.85 - 0.01))
    o = flate('seil', S, 70, 260, C['duk']); brett(o, 57)
    for k in range(1, 6): c = p + d * (k / 6); tauverk('lisse', [[c + V((0.082 * math.cos(a), 0.012 * j, 0.072 * math.sin(a) - 0.01)) for j in range(3) for a in [2 * math.pi * i / 12 for i in range(12)]]], 0.004, C['tau'])


def dregg(c):
    c = V(c) + V((0, 0, 0.03)); L = [lin([c + V((0, 0, 0.0)), c + V((-0.02, 0.1, 0.32)), c + V((-0.04, 0.18, 0.62))], 0.01)]; b = L[0][0]
    for k in range(4): a = math.pi / 4 + k * math.pi / 2; o = V((math.cos(a), math.sin(a), 0)); L.append(lin([b, b + o * 0.10 + V((0, 0, -0.01)), b + o * 0.17 + V((0, 0, 0.06)), b + o * 0.175 + V((0, 0, 0.13))], 0.01))
    traad('dregg', L, 0.011, C['rustj'], 10); A = Acc('ring'); atorus(A, L[0][-1] + V((0, 0, 0.03)), (1, 0.3, 0), 0.032, 0.006, lambda a: C['rustj'], 20, 8); A.done()
    tauverk('dreggtau', [[L[0][-1] + V((0, 0, 0.05)), c + V((-0.15, 0.32, 0.35)), c + V((-0.22, 0.3, 0.02)), c + V((-0.42, 0.12, -0.02)), c + V((-0.5, -0.15, -0.02)), c + V((-0.3, -0.3, -0.02)), c + V((-0.15, -0.12, -0.02)), c + V((-0.35, 0.05, 0.0))]], 0.008, C['tau'])


def lantern():
    x, y, z = LANT; ting('Lantern_01', (x, y, z - 0.29), (0, 0, 25), 1.25)
    A = Acc('lkrok'); acyl(A, (x, y, z + 0.06), (x, y, EA + 0.02), 0.003, lambda q: C['krok'], 8); ferdig(A)
    dreid('veke', [(0.0, 0.0), (0.011, 0.006), (0.014, 0.018), (0.009, 0.034), (0.0, 0.05)], C['paere'], 14, (x, y, z - 0.185))


def vegglampe():
    x, y, z = LAMP_W; traad('arm', [lin([(x, Y1 + 0.02, z + 0.12), (x, Y1 - 0.25, z + 0.26), (x, y + 0.12, z + 0.24), (x, y, z + 0.1)], 0.01)], 0.009, C['krok'], 10); dreid('rosett', [(0.0, 0.02), (0.035, 0.012), (0.045, 0.0)], C['krok'], 24, (x, Y1 - 0.03, z + 0.12), (90, 0, 0))
    dreid('skjerm', [(0.02, 0.12), (0.03, 0.10), (0.045, 0.085), (0.05, 0.06), (0.10, 0.03), (0.19, -0.02), (0.193, -0.026), (0.188, -0.022), (0.098, 0.026)], C['emaljeg'], 48, (x, y, z)); dreid('paere', [(0.0, -0.075), (0.02, -0.068), (0.03, -0.045), (0.027, -0.02), (0.014, 0.005), (0.013, 0.03)], C['paere'], 24, (x, y, z))


# ---------- the light ----------
LY = {}
def lys():
    himmel('small_harbour_sunset', -84, 0.7, '4k', vest=-186)
    def pt(n, p, w, col, r): l = bpy.data.lights.new(n, 'POINT'); l.energy = w; l.color = col; l.shadow_soft_size = r; o = bpy.data.objects.new(n, l); bpy.context.scene.collection.objects.link(o); o.location = p; LY[n] = o; return o
    pt('lantern', (LANT[0], LANT[1], LANT[2] - 0.17), 40, (1.0, 0.56, 0.24), 0.03)
    s = bpy.data.lights.new('wall', 'SPOT'); s.energy = 105; s.color = (1.0, 0.66, 0.36); s.spot_size = math.radians(150); s.spot_blend = 0.6; s.shadow_soft_size = 0.04; o = bpy.data.objects.new('wall', s); bpy.context.scene.collection.objects.link(o); o.location = (LAMP_W[0], LAMP_W[1], LAMP_W[2] - 0.05); o.rotation_euler = (math.radians(12), 0, 0); LY['wall'] = o
    with Del('tak1'): pt('takl', (0, 2.9, 2.75), 16, (1.0, 0.70, 0.42), 0.35); LY['takl'].visible_camera = LY['takl'].visible_glossy = False   # (new boards throw the lantern's light back)
    with Del('benk1'): pt('benk', (X0 + 0.22, BENCH[1] + 0.36, 1.13), 7, (1.0, 0.56, 0.24), 0.02)
    with Del('ovn1'): pt('ild', (STOVE[0] - 0.12, STOVE[1], 0.50), 34, (1.0, 0.36, 0.09), 0.09)
    for n, x, (y0, y1), sg in (('vr', X1 + 0.35, WIN_R[0], 1), ('vl', X0 - 0.35, WIN_L[0], -1)):   # the evening through the window, stronger than the picture of it: the eye is used to the room
        l = bpy.data.lights.new(n, 'AREA'); l.energy = 75; l.color = (0.62, 0.74, 1.0) if sg < 0 else (1.0, 0.80, 0.62); l.shape = 'RECTANGLE'; l.size = 1.0; l.size_y = 1.3; o = bpy.data.objects.new(n, l); bpy.context.scene.collection.objects.link(o); o.location = (x, (y0 + y1) / 2, 1.75); o.rotation_euler = (0, math.radians(78 * sg), 0); o.visible_camera = o.visible_transmission = o.visible_glossy = False; LY[n] = o


def bygg():
    bpy.ops.wm.read_factory_settings(use_empty=True); MATS.clear(); hent(TING, FLATER); farger(); C['garnk'] = glatt(mat('garnk', (0.1, 0.1, 0.1)), (0.022, 0.034, 0.026), 1.0); C['emaljeg'] = glatt(mat('emaljeg', (0.1, 0.2, 0.15)), (0.022, 0.075, 0.048), 0.2, coat=0.5)
    with Del(''): skall(); losore()
    for k in (0, 1):
        with Del('tak%d' % k): tak(k)
        with Del('vegg%d' % k): trofe(k)
        with Del('benk%d' % k): benk(k)
    with Del('ovn1'): ovn()
    with Del('ovn0'):   # the cold corner: a stack of crates and a tarpaulin where a stove could stand
        ting('wooden_crate_01', (2.5, 3.75, 0.008), (0, 0, 88)); ting('wooden_crate_02', (2.52, 3.72, 0.37), (0, 0, 80), 0.8); garnhaug_(V((2.4, 4.75, 0.0)), 0.5, 0.42, 0.4, 'garn_b', 9); ting('metal_jug', (2.62, 5.6, 0.0), (0, 0, 10))
    lys()


def tilstand(t):
    """t: a string of the upgrades that are done, as 'tak ovn vegg'"""
    on = set(t.split())
    for k, O in LAG.items():
        if not k: continue
        v = (k[:-1] in on) == (k[-1] == '1')
        for o in O: o.hide_render = not v


def se(state='tak ovn benk vegg', px=700, faces='f', samples=40):
    os.makedirs(UT, exist_ok=True); bygg(); tilstand(state); oppsett(samples, EXPO)
    for f in faces.split(','): kamera(EYE, *SIDER[f]); bilde(os.path.join(UT, 'se_%s.jpg' % f), px, px, 'JPEG', 92)


EXPO = 1.35
# ---------- all the faces ----------
TILST = {'a': '', 'b': 'tak', 'c': 'tak ovn'}   # the roof and the stove (which comes after the roof): the light on everything
PX = {'f': 1536, 'l': 1280, 'r': 1280, 'u': 1024, 'b': 1024, 'd': 768}
def alt(samples=28, q=86):
    """f-<abc><benk><vegg>, l-<abc><benk>, r-, u-, b-, d-<abc>. The front face is rendered with neither and both of the bench and the wall,
    and the two others are put together from them: the bench is left of the wall, with only the bare corner between"""
    import numpy as np
    os.makedirs(UT, exist_ok=True); os.makedirs(DATA, exist_ok=True); bygg(); oppsett(samples, EXPO); J = []
    for t in 'cab': J += [('f', t, '11'), ('f', t, '00'), ('l', t, '1'), ('r', t, ''), ('l', t, '0'), ('u', t, ''), ('b', t, ''), ('d', t, '')]
    for f, t, x in J:
        p = os.path.join(UT, 'naust-%s-%s%s.png' % (f, t, x))
        if os.path.exists(p): continue
        tilstand(TILST[t] + (' benk' if x[:1] == '1' else '') + (' vegg' if x == '11' else '')); kamera(EYE, *SIDER[f]); bilde(p, PX[f], PX[f]); print('FERDIG', p, flush=True)
    ild()


def ild(px=192):
    """how much of the light on each face is the fire's: six squares side by side"""
    import numpy as np
    sc = bpy.context.scene; tilstand('tak ovn benk vegg'); S = []; bg = next(n for n in sc.world.node_tree.nodes if n.type == 'BACKGROUND'); b0 = bg.inputs[1].default_value; sc.cycles.samples = 64
    def les(n): p = os.path.join(UT, n + '.exr'); bilde(p, px, px, 'OPEN_EXR'); i = bpy.data.images.load(p, check_existing=False); a = np.array(i.pixels[:]).reshape(px, px, 4)[::-1, :, :3]; bpy.data.images.remove(i); return a @ np.array([0.2126, 0.7152, 0.0722])
    A = {}
    for f in SIDER: kamera(EYE, *SIDER[f]); A[f] = les('all')
    bg.inputs[1].default_value = 0
    for n, l in LY.items():
        if n != 'ild': l.hide_render = True
    nodes(C['paere'])[1].inputs['Emission Strength'].default_value = 0
    for f in SIDER: kamera(EYE, *SIDER[f]); S.append(np.clip(les('ild') / np.maximum(A[f], 1e-5), 0, 1))
    np.save(os.path.join(UT, 'ild.npy'), np.concatenate(S, 1).astype(np.float32)); print('FERDIG ild', flush=True)


if __name__ == '__main__':
    a = sys.argv[1:]
    if a and a[0] == 'alt': alt()
    if a and a[0] == 'se': se(a[1] if len(a) > 1 else 'tak ovn benk vegg', int(a[2]) if len(a) > 2 else 700, a[3] if len(a) > 3 else 'f')
