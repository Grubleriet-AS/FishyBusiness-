"""The pub in the bygd, as a photograph all round (steg 329, docs/planer/bygg-2.md): the same room as pub.py (its measures, the people's places,
the beers, the boards the game writes on), built in full detail and path traced from the stool at the bar and from the four chairs at the
card table. The game draws the faces round the player (src/js/ui/09a-rom.js) and puts the people, the wheel's face, the boards and the
cards on top; pub.b64 is the picture until they come, and on a device that cannot.

What stands in front of the people (the bar, the tables, the chairs, the beers) goes to the game as a mesh as well (dybde: only depth is
drawn with it, so a man at the table is behind the chair he sits behind); the wheel's face is rendered white and the game lays the
wheel's own picture over it, so the light on it is the room's.

    python3 tools/harbour/pubark.py                                       the printed things first (labels, notes, photographs)
    python3.11 tools/harbour/pubrom.py se [px] [faces] [samples] [eye]    a quick look: out/rom/se_<face>.jpg  (eye: bar, k0-k3)
    python3.11 tools/harbour/pubrom.py alt [eyes]                         all the faces to out/rom/pub-*.png, then romlagre.py pub
    python3.11 tools/harbour/pubrom.py dybde                              src/data/rom/pub-dybde.bin

Frame: x to the right along the bar, y into the room towards the bar, z up from the floor."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rom import *
from bpyutil import *
import pub as PB
from pub import X0, X1, Y0, Y1, H, BX0, BX1, BF, BB, BT, EYE, WC, WR, BOARD, CHALK, FIRE, T_CREW, T_LAG, T_CARD, CARD_CHAIRS, SIGN, WIN_F, WIN_R, WIN_L, DOOR, WZ, LAMPS, TABLE_LAMPS, SCONCES, GLASSES, FOLK
import naustrom as NR
from naustrom import ferdig, smooth, kaffekjele, krus, hogg, hsh
UT = os.path.join(HERE, 'out', 'rom'); DATA = os.path.join(ROOT, 'src', 'data', 'rom'); TRYKK = os.path.join(HERE, 'out', 'pub')
TING = 'round_wooden_table_01 bar_chair_round_01 painted_wooden_chair_02 brass_candleholders mantel_clock_01 dutch_ship_medium wicker_basket_01 Lantern_01 lifebuoy wooden_barrels_01 lemon wooden_cutting_board brass_goblets binoculars fishermans_hat dartboard tea_set_01 vintage_oil_lamp'.split()
FLATER = 'rough_wood wood_planks_grey dark_wood bark_brown_02 dark_rock rough_linen brown_planks_09 rosewood_veneer1'.split()
C = NR.C; rr = random.Random(9); KSTOL = []; FORAN = []   # (FORAN: what the people can be behind)
BEAMS = (1.4, 3.0, 4.6, 6.3)
# the eyes: the stool, and the four chairs at the card table (as sit() in ui/09b-pub.js puts them: 0.5 m back from the chair, 1.58 m up)
def oye(k):
    if k == 'bar': return EYE
    a = CARD_CHAIRS[int(k[1])]; r = 0.72 + 0.5; return (T_CARD[0] + r * math.cos(a), T_CARD[1] + r * math.sin(a), 1.58)


def farger():
    NR.farger()
    def t(n, tint, size=0.9, **k): C[n] = stoff(mat(n, tint), k.pop('pid', 'rough_wood'), size, tint, **k)
    t('golv', (0.150, 0.088, 0.048), 1.0, var=0.24, keep=0.4, bump=0.55, rough=0.60, bevel=0.002)
    t('panel', (0.075, 0.034, 0.016), 0.9, var=0.16, keep=0.3, bump=0.35, rough=0.50); t('malt', (0.115, 0.180, 0.152), 0.9, var=0.07, keep=0.05, bump=0.30, rough=0.80); t('list', (0.055, 0.026, 0.013), 0.9, var=0.1, keep=0.3, bump=0.3, rough=0.45)
    t('tak', (0.56, 0.45, 0.30), 0.9, var=0.10, keep=0.2, bump=0.35, rough=0.9); t('bjelkep', (0.070, 0.038, 0.020), 0.9, var=0.12, keep=0.5, bump=1.0, bevel=0.01)
    t('disk', (0.105, 0.036, 0.014), 0.8, pid='rosewood_veneer1', var=0.12, keep=0.25, bump=0.25, rough=0.5, bevel=0.004); t('plate', (0.150, 0.052, 0.019), 0.9, pid='rosewood_veneer1', var=0.10, keep=0.3, bump=0.08, rough=0.22, bevel=0.003); t('mobel', (0.100, 0.045, 0.019), 0.8, pid='rosewood_veneer1', var=0.16, keep=0.35, bump=0.3, rough=0.55)
    t('bord', (0.185, 0.098, 0.044), 0.8, var=0.18, keep=0.4, bump=0.35, rough=0.55); t('vindu', (0.56, 0.54, 0.47), 0.9, var=0.05, keep=0.05, bump=0.25, rough=0.6); t('dorb', (0.045, 0.085, 0.115), 0.9, var=0.08, keep=0.05, bump=0.4, rough=0.6)
    b = nodes(C['plate'])[1]; b.inputs['Coat Weight'].default_value = 0.7; b.inputs['Coat Roughness'].default_value = 0.08
    C['stein'] = stoff(mat('stein', (0.4, 0.4, 0.4)), 'dark_rock', 1.3, (0.250, 0.235, 0.215), var=0.30, keep=0.55, bevel=0.012); C['fug'] = glatt(mat('fug', (0.2, 0.2, 0.2)), (0.085, 0.078, 0.068), 0.95, korn=0.6, kornst=60)
    C['skinn'] = glatt(mat('skinn', (0.1, 0.05, 0.03)), (0.060, 0.020, 0.011), 0.42, korn=0.18, kornst=160, coat=0.15); C['filt'] = stoff(mat('filt', (0.1, 0.3, 0.2)), 'rough_linen', 0.3, (0.030, 0.095, 0.060), keep=0.05, bevel=0); C['handkle'] = stoff(mat('handkle', (0.8, 0.8, 0.8)), 'rough_linen', 0.3, (0.55, 0.53, 0.47), keep=0.2, bevel=0)
    C['gardin'] = stoff(mat('gardin', (0.5, 0.1, 0.1)), 'rough_linen', 0.35, (0.24, 0.035, 0.026), keep=0.1, bevel=0)
    for n, a in (('ol', dict(rgb=(0.80, 0.30, 0.02), rough=0.08, emit=(1.0, 0.36, 0.03), power=0.16)), ('skum', dict(rgb=(0.86, 0.79, 0.64), rough=0.75)), ('gg', dict(rgb=(0.10, 0.42, 0.13), rough=0.05, trans=1.0)), ('gb', dict(rgb=(0.36, 0.12, 0.02), rough=0.05, trans=1.0)), ('gk', dict(rgb=(0.93, 0.96, 0.95), rough=0.03, trans=1.0)), ('gd', dict(rgb=(0.08, 0.16, 0.07), rough=0.06, trans=1.0)),
                 ('rav', dict(rgb=(0.80, 0.32, 0.03), rough=0.02, trans=1.0)), ('rodv', dict(rgb=(0.42, 0.02, 0.03), rough=0.03, trans=1.0)), ('gyllen', dict(rgb=(0.95, 0.72, 0.18), rough=0.02, trans=1.0)), ('korkp', dict(rgb=(0.045, 0.028, 0.020), rough=0.5)), ('gullk', dict(rgb=(0.60, 0.40, 0.12), rough=0.35, metal=0.9)), ('svart', dict(rgb=(0.012, 0.012, 0.013), rough=0.3, coat=0.4)),
                 ('skjermu', dict(rgb=(0.020, 0.080, 0.050), rough=0.22, coat=0.6)), ('skjermi', dict(rgb=(0.24, 0.22, 0.18), rough=0.35)), ('lampett', dict(rgb=(0.95, 0.72, 0.42), rough=0.6, emit=(1.0, 0.60, 0.27), power=3.2)), ('perep', dict(rgb=(1, 1, 1), rough=1.0, emit=(1.0, 0.64, 0.32), power=70.0)), ('voks', dict(rgb=(0.80, 0.72, 0.55), rough=0.5)), ('lysfl', dict(rgb=(0, 0, 0), rough=1.0, emit=(1.0, 0.58, 0.20), power=45.0)),
                 ('korkt', dict(rgb=(0.33, 0.20, 0.10), rough=0.95, korn=0.5, kornst=260)), ('tavle', dict(rgb=(0.030, 0.038, 0.035), rough=0.85, korn=0.12, kornst=30)), ('kritt', dict(rgb=(0.72, 0.72, 0.68), rough=0.95)), ('skiltb', dict(rgb=(0.012, 0.020, 0.032), rough=0.38, coat=0.3)), ('hjulhvit', dict(rgb=(0.80, 0.80, 0.80), rough=0.7)), ('rust2', dict(rgb=(0.05, 0.045, 0.04), rough=0.6, metal=0.7, korn=0.2)),
                 ('nal', dict(rgb=(0.5, 0.03, 0.02), rough=0.3)), ('peis', dict(rgb=(0.016, 0.014, 0.013), rough=0.95, korn=0.5, kornst=40)), ('nattvann', dict(rgb=(0.004, 0.008, 0.014), rough=0.12)), ('as', dict(rgb=(0.004, 0.005, 0.008), rough=1.0)), ('snoas', dict(rgb=(0.05, 0.07, 0.11), rough=1.0)), ('husv', dict(rgb=(0.0, 0.0, 0.0), rough=1.0, emit=(1.0, 0.62, 0.28), power=9.0)), ('kaibord', dict(rgb=(0.02, 0.018, 0.016), rough=0.7))):
        C[n] = glatt(mat(n, a['rgb']), bevel=0 if n in ('ol', 'skum', 'rav', 'rodv', 'gyllen', 'gg', 'gb', 'gk', 'gd', 'lysfl', 'perep') else 0.002, **a)
    # the wheel's face: white for the eye (the game multiplies its own picture with it), the wheel's mean colour for all the rest of the light
    t, b = nodes(C['hjulhvit']); p = t.nodes.new('ShaderNodeLightPath'); m = t.nodes.new('ShaderNodeMix'); m.data_type = 'RGBA'; m.inputs[6].default_value = (0.13, 0.13, 0.10, 1); m.inputs[7].default_value = (0.80, 0.80, 0.80, 1); t.links.new(p.outputs['Is Camera Ray'], m.inputs[0]); [t.links.remove(l) for l in list(b.inputs['Base Color'].links)]; t.links.new(m.outputs[2], b.inputs['Base Color'])
    for n in ('etiketter', 'lapper', 'foto', 'draft'): trykk(n)


def trykk(n):
    """a printed sheet as a material, read by the UV map 'P'"""
    m = mat(n, (1, 1, 1)); t, b = nodes(m); [t.links.remove(l) for l in list(b.inputs['Base Color'].links)]; i = t.nodes.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(os.path.join(TRYKK, n + '.png'), check_existing=True); u = t.nodes.new('ShaderNodeUVMap'); u.uv_map = 'P'
    t.links.new(u.outputs[0], i.inputs[0]); t.links.new(i.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = 0.6; C[n] = m


def ark(name, P, uv, nu, nv, m):
    """a sheet over the surface P(u, v) that shows the part uv = (u0, v0, u1, v1) of a printed sheet (v from the bottom)"""
    o = flate(name, P, nu, nv, m); me = o.data; me.uv_layers.new(name='P'); L = me.uv_layers['P']
    for p in me.polygons:
        for li in p.loop_indices: i = me.loops[li].vertex_index; L.data[li].uv = (uv[0] + (uv[2] - uv[0]) * (i // (nv + 1)) / nu, uv[1] + (uv[3] - uv[1]) * (i % (nv + 1)) / nv)
    return o


def rute(n, nx, ny, k): x, y = k % nx, k // nx; e = 0.004; return (x / nx + e, 1 - (y + 1) / ny + e, (x + 1) / nx - e, 1 - y / ny - e)
def foran(O): FORAN.extend(O if isinstance(O, list) else [O]); return O


# ---------- the room ----------
def skall():
    A = Acc('golv'); w = 0.145; n = int((Y1 - Y0) / w) + 1
    for k in range(n):
        y = Y0 + (k + 0.5) * w; x = X0 - rr.uniform(0, 2.6)
        while x < X1: e = min(X1, x + rr.uniform(2.2, 4.4)); planke(A, (max(X0, x) + 0.001, y, rr.uniform(-0.002, 0.0015)), (e - 0.001, y, rr.uniform(-0.002, 0.0015)), w - rr.uniform(0.002, 0.006), 0.03, C['golv'], rr=rr, wob=0.001); x = e
    def gang(p, n_, m):   # worn pale where people walk: from the door to the bar, along the bar, round the tables; dark along the walls
        d = min(math.hypot(p.x - (4.0 - 2.4 * q), (p.y - (0.3 + 4.6 * q))) for q in (0, 0.2, 0.4, 0.6, 0.8, 1.0)); b = abs(p.y - 5.25) + max(0, abs(p.x + 0.4) - 3.0); f = max(1 - smooth(d / 1.3), 0.9 * (1 - smooth(b / 0.8))); k = smooth(min(p.x - X0, X1 - p.x, p.y - Y0, Y1 - p.y) / 0.5)
        return (0.72 + 0.62 * f) * (0.62 + 0.38 * k)
    ferdig(A, 3, gang); D = Acc('under'); abox(D, X0 - 0.3, X1 + 0.3, Y0 - 0.3, Y1 + 0.3, -0.12, -0.05, C['mork']); abox(D, X0 - 0.3, X1 + 0.3, Y0 - 0.3, Y1 + 0.3, H + 0.06, H + 0.14, C['mork']); D.done()
    walls()
    T = Acc('tak'); w = 0.128
    for k in range(int((X1 - X0) / w) + 1):
        x = X0 + (k + 0.5) * w; y = Y0 - rr.uniform(0, 2)
        while y < Y1: e = min(Y1, y + rr.uniform(2.6, 4.4)); planke(T, (x, max(Y0, y) + 0.001, H), (x, e - 0.001, H), w - 0.004, 0.02, C['tak'], up=(0, 0, -1), rr=rr, wob=0.0006); y = e
    def royk(p, n_, m): d = min(math.hypot(p.x - a, p.y - b) for a, b, _ in LAMPS + TABLE_LAMPS); q = 0.80 + 0.2 * smooth(d / 0.9); f = 0.55 + 0.45 * smooth((p.x - X0 - 0.3) / 2.0) if abs(p.y - 4.2) < 1.6 else 1.0; return (q * f, q * f * 0.98, q * f * 0.94)   # smoke over the lamps and the fire
    ferdig(T, 5, royk); B = Acc('bjelker')
    for y in BEAMS: planke(B, (X0 - 0.05, y, H - 0.24), (X1 + 0.05, y, H - 0.24), 0.21, 0.25, C['bjelkep'], up=(0, 0, -1), rr=rr, wob=0.006)
    for y in BEAMS:
        for sx in (-1, 1): x = sx * (X1 - 0.03); planke(B, (x, y, 0), (x, y, H - 0.2), 0.17, 0.13, C['bjelkep'], up=(-sx, 0, 0), rr=rr, wob=0.004); planke(B, (x - sx * 0.05, y, H - 0.85), (x - sx * 0.62, y, H - 0.26), 0.13, 0.13, C['bjelkep'], up=(-sx * 0.7, 0, -0.7), rr=rr, wob=0.004)
    ferdig(B, 7, None, 25)


def walls():
    W = Acc('vegg')
    def vegg(o, d, L, inn, hull):
        o, d, inn = V(o), V(d), V(inn); up = V((0, 0, 1)); s = 0.0; bw = 0.105
        while s < L - 1e-6:
            b = min(L - s, bw); c = s + b / 2; op = [h for h in hull if h[0] - 0.02 < c < h[1] + 0.02]
            for z0, z1, m, off in ((0.0, 0.96, C['panel'], 0.012), (0.96, H + 0.02, C['malt'], 0.0)):
                seg = [(z0, z1)]
                for h in op: seg = [q for a, e in seg for q in ((a, min(e, h[2])), (max(a, h[3]), e)) if q[1] - q[0] > 0.02]
                for a, e in seg: planke(W, o + d * c + up * a + inn * off, o + d * c + up * e + inn * off, b - 0.0035, 0.02, m, up=inn, rr=rr, wob=0.0004)
            s += b
        for z, w, t, off, m in ((0.985, 0.075, 0.035, 0.040, 'list'), (0.07, 0.14, 0.02, 0.03, 'list'), (H - 0.045, 0.085, 0.03, 0.026, 'list')):   # the chair rail, the skirting, the cornice
            s = 0.0; stops = sorted([(h[0] - 0.08, h[1] + 0.08) for h in hull if h[2] < z < h[3]])
            for a, e in stops + [(L, L)]:
                if a - s > 0.05: planke(W, o + d * s + up * z + inn * off, o + d * a + up * z + inn * off, w, t, C[m], up=inn, rr=rr, wob=0.0006)
                s = max(s, e)
        S = Acc('bak'); z0 = -0.1   # what is behind the boards, with the openings
        xs = sorted({-0.3, L + 0.3} | {q for h in hull for q in h[:2]}); zs = sorted({z0, H + 0.1} | {q for h in hull for q in h[2:]})
        for a, b in zip(xs, xs[1:]):
            for e, f in zip(zs, zs[1:]):
                if not any(h[0] <= (a + b) / 2 <= h[1] and h[2] <= (e + f) / 2 <= h[3] for h in hull): S.poly([o + d * a + up * e - inn * 0.03, o + d * b + up * e - inn * 0.03, o + d * b + up * f - inn * 0.03, o + d * a + up * f - inn * 0.03], C['mork'], inn)
        S.done()
        for h in hull:
            if h[2] > 0.5: vindu(o, d, inn, h)
    vegg((X0, Y0, 0), (1, 0, 0), X1 - X0, (0, 1, 0), [(a - X0, b - X0, *WZ) for a, b in WIN_F] + [(DOOR[0] - X0, DOOR[1] - X0, -0.1, 2.25)]); vegg((X1, Y1, 0), (-1, 0, 0), X1 - X0, (0, -1, 0), [])
    vegg((X1, Y0, 0), (0, 1, 0), Y1 - Y0, (-1, 0, 0), [(a, b, *WZ) for a, b in WIN_R]); vegg((X0, Y1, 0), (0, -1, 0), Y1 - Y0, (1, 0, 0), [(Y1 - b, Y1 - a, *WZ) for a, b in WIN_L])
    def eld(p, n, m):   # hands, chairs and smoke on the paint: darker at the rail and high up, greasy round the fire
        q = 0.80 + 0.2 * smooth((p.z - 1.0) / 0.35) if m == 'malt' else 0.70 + 0.3 * smooth(p.z / 0.35); q *= 1 - 0.20 * smooth((p.z - 2.3) / 0.6); f = 1 - 0.35 * (1 - smooth((math.hypot(p.y - 4.2, (p.z - 1.4) * 0.6) - 0.9) / 0.9)) if p.x < X0 + 0.1 else 1; v = q * f * (0.95 + 0.05 * math.sin(p.x * 2.3 + p.y * 3.1 + p.z * 1.7)); return (v, v * 0.99, v * 0.95)
    ferdig(W, 9, eld); dor()


def vindu(o, d, inn, h):
    s0, s1, z0, z1 = h; up = V((0, 0, 1)); K = Acc('karm'); G = Acc('rute'); Q = lambda s, z, i: o + d * s + up * z + inn * i; P = lambda a, b, w, t, i=inn: planke(K, a, b, w, t, C['vindu'], up=i, rr=rr, wob=0.0004)
    for s in (s0, s1): P(Q(s, z0 - 0.05, 0.030), Q(s, z1 + 0.05, 0.030), 0.10, 0.03); P(Q(s, z0, -0.07), Q(s, z1, -0.07), 0.16, 0.02, d if s == s0 else -d)
    P(Q(s0 - 0.1, z1 + 0.05, 0.036), Q(s1 + 0.1, z1 + 0.05, 0.036), 0.12, 0.036); P(Q(s0 - 0.12, z0 - 0.03, 0.02), Q(s1 + 0.12, z0 - 0.03, 0.02), 0.0, 0.0) if 0 else P(Q(s0 - 0.12, z0 + 0.0, 0.03), Q(s1 + 0.12, z0 + 0.0, 0.03), 0.20, 0.03, up); P(Q(s0 - 0.08, z0 - 0.075, 0.025), Q(s1 + 0.08, z0 - 0.075, 0.025), 0.09, 0.025); P(Q(s0, z1, -0.07), Q(s1, z1, -0.07), 0.16, 0.02, -up)
    m = (s0 + s1) / 2; zm = z0 + (z1 - z0) * 0.66
    for a, b in ((s0 + 0.02, m), (m, s1 - 0.02)):   # two casements with a small pane over a big one
        for s in (a + 0.025, b - 0.025): P(Q(s, z0, -0.05), Q(s, z1, -0.05), 0.055, 0.04)
        for z in (z0 + 0.03, zm, z1 - 0.03): P(Q(a, z, -0.05), Q(b, z, -0.05), 0.055 if z != zm else 0.034, 0.04)
    G.poly([Q(s0, z0, -0.075), Q(s1, z0, -0.075), Q(s1, z1, -0.075), Q(s0, z1, -0.075)], C['glass'], inn); ferdig(K, 11, lambda p, n, m_: 0.86 + 0.14 * smooth((p.z - z0) / 0.3)); g = G.done(); g.visible_shadow = False
    # a short red curtain on a brass rod
    r = Q(s0 - 0.12, z1 - 0.02, 0.085); traad('stang', [[r, Q(s1 + 0.12, z1 - 0.02, 0.085)]], 0.008, C['messing'], 10)
    for a, b, k in ((s0 - 0.1, s0 + 0.24, 0), (s1 - 0.24, s1 + 0.1, 1)):
        o_ = flate('gardin', lambda u, v, a=a, b=b, k=k: Q(a + (b - a) * u, z1 - 0.0 - (z1 - z0 + 0.02) * (1 - v), 0.085 + 0.020 * math.sin(u * 6 * 2 * math.pi + v * 1.3 + k) * (0.55 + 0.45 * (1 - v))), 72, 14, C['gardin'], 0.002); brett(o_)


def dor():
    A = Acc('dor'); x0, x1 = DOOR; y = Y0 - 0.02; n = 6; w = (x1 - x0 - 0.02) / n
    for k in range(n):
        x = x0 + 0.01 + (k + 0.5) * w
        for a, b in ((0.02, 2.23),) if k in (0, n - 1) else ((0.02, 1.28), (1.84, 2.23)): planke(A, (x, y, a), (x, y, b), w - 0.003, 0.04, C['dorb'], up=(0, 1, 0), rr=rr, wob=0.0006)
    for z in (0.25, 1.24, 1.88, 2.12): planke(A, (x0 + 0.02, y + 0.022, z), (x1 - 0.02, y + 0.022, z), 0.12 if z != 1.88 else 0.08, 0.022, C['dorb'], up=(0, 1, 0), rr=rr, wob=0.0005)
    for x in (x0 - 0.045, x1 + 0.045): planke(A, (x, Y0 + 0.035, 0), (x, Y0 + 0.035, 2.34), 0.11, 0.035, C['vindu'], up=(0, 1, 0), rr=rr)
    abox(A, x0 - 0.02, x0 + 0.035, y - 0.075, y - 0.022, -0.02, 2.27, C['mork']); abox(A, x1 - 0.035, x1 + 0.02, y - 0.075, y - 0.022, -0.02, 2.27, C['mork']); abox(A, x0 - 0.02, x1 + 0.02, y - 0.075, y - 0.022, 2.20, 2.27, C['mork']); abox(A, x0 - 0.02, x1 + 0.02, y - 0.075, y - 0.022, -0.02, 0.05, C['mork'])   # (the stops behind the leaf)
    planke(A, (x0 - 0.12, Y0 + 0.04, 2.30), (x1 + 0.12, Y0 + 0.04, 2.30), 0.13, 0.04, C['vindu'], up=(0, 1, 0), rr=rr); planke(A, (x0, Y0 + 0.02, 0.012), (x1, Y0 + 0.02, 0.012), 0.16, 0.02, C['list'], rr=rr); ferdig(A, 13, lambda p, n, m: 0.8 + 0.2 * smooth(p.z / 0.6))
    G = Acc('dorglass'); G.poly([V((x0 + w, y - 0.02, 1.28)), V((x1 - w, y - 0.02, 1.28)), V((x1 - w, y - 0.02, 1.84)), V((x0 + w, y - 0.02, 1.84))], C['glass'], (0, 1, 0)); g = G.done(); g.visible_shadow = False
    B = Acc('dorbes'); obox(B, V((x1 - 0.10, y + 0.03, 1.06)), V((0.022, 0, 0)), V((0, 0.004, 0)), V((0, 0, 0.09)), C['messing']); ferdig(B); traad('klinke', [lin([(x1 - 0.10, y + 0.03, 1.09), (x1 - 0.10, y + 0.075, 1.09), (x1 - 0.13, y + 0.085, 1.09), (x1 - 0.22, y + 0.085, 1.085)], 0.006)], 0.009, C['messing'], 10)
    # coat pegs beside it with oilskins and a hat, a lifebuoy
    K = Acc('knagger'); planke(K, (2.05, Y0 + 0.035, 1.78), (3.2, Y0 + 0.035, 1.78), 0.12, 0.022, C['list'], up=(0, 1, 0), rr=rr); ferdig(K, 15)
    for k in range(6): x = 2.18 + 0.18 * k; traad('knagg', [lin([(x, Y0 + 0.035, 1.79), (x, Y0 + 0.085, 1.785), (x, Y0 + 0.105, 1.82)], 0.006)], 0.007, C['messing'], 8)
    for x, m, s in ((2.18, C['oljeg'], 1), (2.54, C['olje'], 2), (2.72, C['blaa'], 3)): jakke((x, Y0 + 0.075, 1.77), m, s)
    ting('fishermans_hat', (3.08, Y0 + 0.13, 1.80), (-70, 0, 180), 0.95); ting('lifebuoy', (5.05, Y0 + 0.05, 1.30), (0, 0, 0), 0.75)


def jakke(p, m, seed):
    """a coat hung by its collar: it falls in folds, the sleeves down the sides"""
    R = random.Random(seed); p = V(p); ph = R.uniform(0, 6)
    def f(u, v): a = u * 2 * math.pi; h = 1 - v; b = 0.05 + 0.15 * smooth(h / 0.18) + 0.045 * h; k = 1 + 0.13 * math.sin(a * 5 + ph + h * 2) * h + 0.06 * math.sin(a * 9 + h * 5 + ph) * h; return p + V((b * k * math.cos(a), max(-0.03, 0.055 + (0.03 + 0.035 * h) * k * math.sin(a)), -0.02 - 0.86 * h))
    o = flate('jakke', f, 60, 26, m, 0.004); brett(o)
    for s in (-1, 1): traad('erme', [lin([p + V((s * 0.13, 0.05, -0.1)), p + V((s * 0.21, 0.06, -0.26)), p + V((s * 0.225, 0.065, -0.45)), p + V((s * 0.21, 0.08, -0.66))], 0.02)], 0.052, m, 18)


# ---------- the bar ----------
def bar():
    A = Acc('bar'); L = BX1 - BX0; n = 7; w = L / n
    planke(A, (BX0, BF + 0.02, 0.06), (BX1, BF + 0.02, 0.06), 0.13, 0.03, C['disk'], up=(0, -1, 0), rr=rr); abox(A, BX0 + 0.01, BX1 - 0.01, BF + 0.03, BB - 0.03, 0.02, BT - 0.05, C['disk'], skip=('-z',))
    for k in range(n + 1): planke(A, (BX0 + k * w + (0.05 if k == 0 else -0.05 if k == n else 0), BF + 0.004, 0.12), (BX0 + k * w + (0.05 if k == 0 else -0.05 if k == n else 0), BF + 0.004, BT - 0.05), 0.10, 0.03, C['disk'], up=(0, -1, 0), rr=rr, wob=0.0003)
    for z, h in ((0.17, 0.10), (BT - 0.10, 0.10)): planke(A, (BX0, BF + 0.006, z), (BX1, BF + 0.006, z), h, 0.03, C['disk'], up=(0, -1, 0), rr=rr, wob=0.0003)
    for k in range(n):   # raised panels in frames
        a, b = BX0 + k * w + 0.05, BX0 + (k + 1) * w - 0.05; c = (a + b) / 2; z0, z1 = 0.22, BT - 0.15
        for (r, o) in ((0.0, 0.018), (0.03, 0.026), (0.075, 0.006)): pass
        P = [(0.0, 0.030), (0.022, 0.012), (0.034, 0.028), (0.085, 0.010), (0.12, 0.010)]
        R = [[A.v(V((x, BF + y_, z))) for x, z in ((a + r, z0 + r), (b - r, z0 + r), (b - r, z1 - r), (a + r, z1 - r))] for r, y_ in P]
        for q, s in zip(R, R[1:]):
            for i in range(4): A.f([q[i], q[(i + 1) % 4], s[(i + 1) % 4], s[i]], C['disk'], (0, -1, 0))
        A.f(R[-1], C['disk'], (0, -1, 0))
    for x, s in ((BX0, -1), (BX1, 1)):
        for k in range(4): planke(A, (x, BF + 0.02 + (k + 0.5) * (BB - BF - 0.04) / 4, 0.02), (x, BF + 0.02 + (k + 0.5) * (BB - BF - 0.04) / 4, BT - 0.05), (BB - BF - 0.04) / 4 - 0.002, 0.02, C['disk'], up=(s, 0, 0), rr=rr, wob=0.0003)
    ferdig(A, 21, lambda p, n, m: (0.62 + 0.38 * smooth(p.z / 0.35)) * (0.9 + 0.1 * math.sin(p.x * 3)))
    # the top: three broad boards, oiled and lacquered, with a round nose towards the guests, rings after wet glasses
    T = Acc('barplate'); y0, y1 = BF - 0.07, BB; ex = 0.05; wd = [0.21, 0.26, 0.25]; y = y0
    for b in wd: planke(T, (BX0 - ex, y + b / 2, BT), (BX1 + ex, y + b / 2, BT), b - 0.0008, 0.055, C['plate'], rr=rr, wob=0.0002, seg=6); y += b
    ferdig(T, 22, lambda p, n, m: 0.92 + 0.10 * math.sin(p.x * 1.7 + p.y * 4)); foran([bpy.data.objects[-1]] if 0 else [o for o in bpy.data.objects if o.name.startswith(('bar', 'barplate'))])
    N = bpy.data.materials.new('ring'); RG = []
    for c in ((-1.1, 6.02), (0.33, 6.0), (0.21, 6.21), (-2.05, 6.1), (1.35, 6.06), (0.72, 6.17)): RG.append([(c[0] + 0.039 * math.cos(a * 0.13), c[1] + 0.039 * math.sin(a * 0.13), BT + 0.0004) for a in range(int(49 * rr.uniform(0.6, 1)))])
    traad('ringer', RG, 0.0011, C['panel'], 4)
    traad('fotstang', [[(BX0 + 0.08, BF - 0.2, 0.22), (BX1 - 0.08, BF - 0.2, 0.22)]], 0.024, C['messing'], 20)
    for x in [BX0 + 0.1 + k * (L - 0.2) / 5 for k in range(6)]: traad('arm', [lin([(x, BF, 0.16), (x, BF - 0.1, 0.165), (x, BF - 0.2, 0.2)], 0.01)], 0.013, C['messing'], 10); dreid('kule', [(0.0, -0.036), (0.024, -0.026), (0.034, 0), (0.024, 0.026), (0.0, 0.036)], C['messing'], 20, (x, BF - 0.2, 0.22), (0, 90, 0))
    tapper()
    # a runner of green felt along the guests' side, mats, a cloth, the bell, nuts, the till
    for x, y, a in ((EYE[0] + 0.05, BF + 0.16, 8), (-2.3, BF + 0.12, 30), (1.75, BF + 0.1, 12), (-1.18, BF + 0.13, 50)): brikke((x, y, BT), a)
    o = flate('klut', lambda u, v: V((-1.62 + 0.30 * u + 0.012 * math.sin(v * 9), 6.18 + 0.26 * v + 0.010 * math.sin(u * 8), BT + 0.004 + 0.010 * (0.5 + 0.5 * math.sin(u * 13 + 2 * math.sin(v * 5))) * (0.5 + 0.5 * math.sin(v * 8 + u * 3)))), 40, 34, C['handkle'], 0.003); brett(o); foran(o)
    foran(ting('wicker_basket_01', (0.70, 6.33, BT), (0, 0, 12), 0.55)); N_ = Acc('notter'); R = random.Random(2)
    for k in range(60): arock(N_, V((0.70 + R.gauss(0, 0.045), 6.33 + R.gauss(0, 0.03), BT + 0.042 + R.uniform(0, 0.018))), R.uniform(0.006, 0.010), (1, 1, 1.5), R, lambda n, q: C['lys'])
    foran(ferdig(N_)); klokke((1.05, 6.34, BT)); kasse((-3.12, 6.33, BT))   # (on the left: from the stool the wheel hangs over the bar's right end)


def brikke(c, a):
    c = V(c); an = math.radians(a); u = V((math.cos(an), math.sin(an), 0)); v = V((-u.y, u.x, 0)); A = Acc('brikke'); obox(A, c + V((0, 0, 0.0012)), u * 0.047, v * 0.047, V((0, 0, 0.0011)), C['papir']); ferdig(A); ark('br', lambda p, q: c + u * (p - 0.5) * 0.088 + v * (q - 0.5) * 0.088 + V((0, 0, 0.0025)), rute(0, 4, 3, 9), 1, 1, C['etiketter'])


def tapper():
    """the beer engine: a brass arch on two columns, three taps with porcelain handles, the tray under them"""
    x, y = -0.75, BF + 0.28; M = C['messing']
    for s in (-0.3, 0.3): foran(dreid('sokkel', [(0.062, 0.0), (0.062, 0.012), (0.050, 0.020), (0.036, 0.034), (0.031, 0.05), (0.031, 0.31), (0.036, 0.325), (0.031, 0.34), (0.031, 0.39)], M, 36, (x + s, y, BT)))
    foran(dreid('tverr', [(0.0, -0.375), (0.026, -0.372), (0.040, -0.350), (0.036, -0.334), (0.036, 0.334), (0.040, 0.350), (0.026, 0.372), (0.0, 0.375)], M, 36, (x, y, BT + 0.38), (0, 90, 0)))
    for k, m in enumerate((C['rod'], C['svart'], C['hvit'])):
        q = x - 0.2 + 0.2 * k; foran(traad('kran', [lin([(q, y - 0.02, BT + 0.38), (q, y - 0.075, BT + 0.382), (q, y - 0.108, BT + 0.366), (q, y - 0.115, BT + 0.30)], 0.006)], 0.0115, C['staal'], 14)); foran(dreid('hus', [(0.0, 0.0), (0.019, 0.004), (0.019, 0.03), (0.012, 0.04), (0.012, 0.055), (0.0, 0.056)], C['staal'], 24, (q, y - 0.062, BT + 0.392)))
        foran(dreid('spak', [(0.010, 0.0), (0.014, 0.01), (0.012, 0.03), (0.017, 0.07), (0.021, 0.13), (0.019, 0.165), (0.010, 0.182), (0.0, 0.186)], m, 28, (q, y - 0.062, BT + 0.445), (6, 0, 0)))
    A = Acc('rist'); abox(A, x - 0.34, x + 0.34, y - 0.235, y - 0.055, BT, BT + 0.014, C['staal'])
    for k in range(44): abox(A, x - 0.325 + k * 0.0151, x - 0.325 + k * 0.0151 + 0.006, y - 0.225, y - 0.065, BT + 0.014, BT + 0.018, C['staal'])
    foran(ferdig(A))


def klokke(c):
    """the bell for the last round, on its little stand"""
    c = V(c); foran(dreid('plate', [(0.0, 0.016), (0.05, 0.016), (0.056, 0.008), (0.056, 0.0)], C['mobel'], 32, c)); foran(traad('bue', [lin([c + V((0.0, 0, 0.012)), c + V((0.052, 0, 0.05)), c + V((0.055, 0, 0.14)), c + V((0.0, 0, 0.175))], 0.006)], 0.006, C['messing'], 10)); foran(dreid('bjelle', [(0.0, 0.0), (0.012, -0.002), (0.020, -0.014), (0.024, -0.04), (0.034, -0.062), (0.040, -0.066), (0.037, -0.066), (0.021, -0.040), (0.0, -0.02)], C['messing'], 36, c + V((0.0, 0, 0.170)))); traad('snor', [lin([c + V((0, 0, 0.11)), c + V((0.004, -0.004, 0.075)), c + V((0.0, 0.004, 0.045))], 0.005)], 0.003, C['rod'], 6)


def kasse(c):
    """an old mechanical till, its back to the guests: brass and dark wood"""
    x, y, z = c; A = Acc('kasse'); M = C['messing']; abox(A, x - 0.21, x + 0.21, y - 0.17, y + 0.2, z, z + 0.11, C['mobel']); abox(A, x - 0.215, x + 0.215, y - 0.175, y + 0.205, z + 0.105, z + 0.12, M); abox(A, x - 0.215, x + 0.215, y - 0.175, y + 0.205, z, z + 0.012, M)
    abox(A, x - 0.17, x + 0.17, y - 0.12, y + 0.10, z + 0.12, z + 0.36, M); abox(A, x - 0.145, x + 0.145, y - 0.127, y - 0.12, z + 0.15, z + 0.33, C['svart']); abox(A, x - 0.18, x + 0.18, y - 0.13, y + 0.11, z + 0.36, z + 0.375, M); abox(A, x - 0.12, x + 0.12, y - 0.05, y + 0.03, z + 0.375, z + 0.47, M); abox(A, x - 0.105, x + 0.105, y - 0.056, y - 0.05, z + 0.39, z + 0.455, C['hvit'])
    for q in range(5): a = q * 2 * math.pi / 5; atorus(A, (x + 0.05 * math.cos(a), y - 0.130, z + 0.24 + 0.05 * math.sin(a)), (0, 1, 0), 0.032, 0.005, lambda q_: M, 18, 6)
    atorus(A, (x, y - 0.130, z + 0.24), (0, 1, 0), 0.10, 0.004, lambda q_: M, 30, 6); foran(ferdig(A, 23)); traad('sveiv', [lin([(x + 0.17, y, z + 0.24), (x + 0.22, y, z + 0.24), (x + 0.225, y - 0.05, z + 0.20), (x + 0.225, y - 0.09, z + 0.19)], 0.008)], 0.007, M, 10)


# ---------- the bottles and glasses ----------
PROFIL = {   # radius, height: a bottle's outline
 'vin': [(0.0, 0.004), (0.030, 0.0), (0.037, 0.004), (0.0375, 0.18), (0.034, 0.205), (0.020, 0.235), (0.0145, 0.25), (0.0142, 0.30), (0.0155, 0.302), (0.0155, 0.312), (0.0, 0.312)],
 'sprit': [(0.0, 0.004), (0.034, 0.0), (0.041, 0.005), (0.0415, 0.165), (0.037, 0.190), (0.022, 0.208), (0.0155, 0.222), (0.0150, 0.262), (0.0165, 0.264), (0.0165, 0.272), (0.0, 0.272)],
 'lav': [(0.0, 0.004), (0.042, 0.0), (0.051, 0.006), (0.052, 0.10), (0.046, 0.128), (0.026, 0.148), (0.0165, 0.162), (0.0160, 0.200), (0.018, 0.202), (0.018, 0.212), (0.0, 0.212)],
 'hoy': [(0.0, 0.004), (0.028, 0.0), (0.0345, 0.005), (0.035, 0.205), (0.031, 0.225), (0.017, 0.246), (0.0130, 0.262), (0.0128, 0.315), (0.0145, 0.317), (0.0145, 0.326), (0.0, 0.326)],
 'kan': [(0.0, 0.004), (0.038, 0.0), (0.046, 0.005), (0.049, 0.08), (0.044, 0.135), (0.028, 0.175), (0.0165, 0.200), (0.0155, 0.245), (0.0175, 0.247), (0.0175, 0.256), (0.0, 0.256)]}
def flasker():
    """a row of kinds: glass, what is in it, the label; every bottle on the shelves is one of them"""
    K = []
    for i, (pr, gl, inn, fyll, et, kork) in enumerate((('sprit', 'gk', 'gyllen', 0.62, 0, 'gullk'), ('lav', 'gk', 'rav', 0.55, 1, 'korkp'), ('sprit', 'gk', 'rav', 0.50, 2, 'svart'), ('hoy', 'gk', None, 0.6, 3, 'staal'), ('kan', 'gg', None, 0, 4, 'korkp'), ('hoy', 'gk', 'gyllen', 0.66, 5, 'gullk'), ('lav', 'gb', None, 0, 6, 'korkp'), ('vin', 'gd', None, 0, 7, 'rodv'), ('kan', 'gb', None, 0, 8, 'gullk'),
                                                       ('sprit', 'gk', None, 0.6, 9, 'rod'), ('hoy', 'gk', None, 0.7, 10, 'blaa'), ('vin', 'gg', None, 0, 11, 'korkp'), ('sprit', 'gb', None, 0, 0, 'svart'), ('kan', 'gk', 'rodv', 0.5, 5, 'gullk'), ('vin', 'gb', None, 0, 11, 'gullk'))):
        P = PROFIL[pr]; h = P[-1][1]; r = max(q[0] for q in P); O = []
        if inn:   # what is left in it fills the glass up to a level: one body of its colour, the clear glass over it
            z = h * fyll; low = [q for q in P if q[1] < z]; a = next(q for q in P if q[1] >= z); b = low[-1]; k = (z - b[1]) / max(1e-6, a[1] - b[1]); rz = b[0] + (a[0] - b[0]) * k; O += [dreid('fl_i%d' % i, low + [(rz, z), (0.0, z)], C[inn], 28), dreid('fl_g%d' % i, [(0.0, z + 0.0008), (rz, z + 0.0008)] + [q for q in P if q[1] > z], C[gl], 28)]
        else: O.append(dreid('fl_g%d' % i, P, C[gl], 28))
        O.append(dreid('fl_k%d' % i, [(0.0, h - 0.004), (P[-2][0] + 0.0015, h - 0.004)] + ([(P[-2][0] + 0.0015, h - 0.045)] if i % 3 else []) + [(P[-2][0] + 0.0018, h + 0.012), (P[-2][0] - 0.001, h + 0.016), (0.0, h + 0.016)], C[kork], 20))
        z0, z1 = h * 0.16, h * 0.16 + min(0.085, h * 0.30); w = 1.05 * (z1 - z0) / 2 / r; O.append(ark('fl_e%d' % i, lambda u, v, r=r, z0=z0, z1=z1, w=w: V(((r + 0.0009) * math.sin((u - 0.5) * 2 * w), -(r + 0.0009) * math.cos((u - 0.5) * 2 * w), z0 + (z1 - z0) * v)), rute(0, 4, 3, et), 14, 1, C['etiketter']))
        for o in O: o.hide_render = True
        K.append((O, r))
    return K


def sett(O, loc, a=0.0, s=1.0):
    out = []
    for o in O: c = o.copy(); c.hide_render = False; bpy.context.scene.collection.objects.link(c); c.location = loc; c.rotation_euler = (0, 0, a); c.scale = (s, s, s); out.append(c)
    return out


def olglass(x, y, z, full):
    """a half-litre mug with a handle, the beer and its foam"""
    r, h = 0.040, 0.15; zf = h * full; O = [dreid('mugge', [(0.0, 0.010), (0.034, 0.008), (0.036, h * 0.4), (0.0365, h), (0.0395, h + 0.001), (0.0405, h - 0.004), (0.0392, h * 0.4), (0.0385, 0.012), (0.036, 0.0), (0.0, 0.0)], C['gk'], 40), dreid('ol', [(0.0, 0.0085), (0.0338, 0.0085), (0.0358, h * 0.4), (0.0361, zf - 0.022), (0.0, zf - 0.022)], C['ol'], 40), dreid('skum', [(0.0, zf - 0.0218), (0.0361, zf - 0.0218), (0.0362, zf + 0.004), (0.030, zf + 0.010), (0.0, zf + 0.012)], C['skum'], 40)]
    if full < 0.7: O.append(dreid('skumrest', [(0.0358, zf + 0.012), (0.0362, h - 0.02)], C['skum'], 40)); O[-1].hide_render = True
    for o in O: o.location = (x, y, z)
    k = traad('hank', [lin([(x + 0.036, y, z + 0.122), (x + 0.066, y, z + 0.124), (x + 0.074, y, z + 0.09), (x + 0.066, y, z + 0.045), (x + 0.036, y, z + 0.036)], 0.005)], 0.0062, C['gk'], 12); foran(O[:1] + [k])


def bakbar():
    A = Acc('bakbar'); a, b = BX0 + 0.2, BX1 - 0.2; yf = Y1 - 0.50; n = 9; w = (b - a) / n
    abox(A, a, b, yf + 0.02, Y1 - 0.01, 0.06, 0.92, C['disk'], skip=('-z', '+y')); abox(A, a, b, yf + 0.06, Y1 - 0.01, 0.0, 0.07, C['mork'], skip=('+y',)); planke(A, (a - 0.03, Y1 - 0.26, 0.95), (b + 0.03, Y1 - 0.26, 0.95), 0.52, 0.034, C['plate'], rr=rr, wob=0.0003)
    for k in range(n):
        q0, q1 = a + k * w + 0.012, a + (k + 1) * w - 0.012
        for z0, z1 in ((0.72, 0.90), (0.09, 0.69)):
            R = [[A.v(V((x, yf + o, z))) for x, z in ((q0 + r, z0 + r), (q1 - r, z0 + r), (q1 - r, z1 - r), (q0 + r, z1 - r))] for r, o in ((0, 0.02), (0, 0.0), (0.035, 0.0), (0.042, 0.010), (0.06, 0.010))]
            for p, s in zip(R, R[1:]):
                for i in range(4): A.f([p[i], p[(i + 1) % 4], s[(i + 1) % 4], s[i]], C['disk'], (0, -1, 0) if p is not R[0] else ((p[i].co + p[(i + 1) % 4].co) / 2 - V(((q0 + q1) / 2, yf, (z0 + z1) / 2))))
            A.f(R[-1], C['disk'], (0, -1, 0)); dreid('knott', [(0.0, 0.026), (0.012, 0.022), (0.013, 0.014), (0.006, 0.006), (0.009, 0.0)], C['messing'], 20, ((q0 + q1) / 2 if z0 > 0.5 else q1 - 0.05, yf, (z0 + z1) / 2 if z0 > 0.5 else z1 - 0.12), (90, 0, 0))
    # the shelves: a panelled back, uprights, three shelves with a brass rail in front
    n2 = 44; w2 = (b - a) / n2
    for k in range(n2): planke(A, (a + (k + 0.5) * w2, Y1 - 0.022, 0.97), (a + (k + 0.5) * w2, Y1 - 0.022, 2.28), w2 - 0.002, 0.012, C['panel'], up=(0, -1, 0), rr=rr, wob=0.0003)
    for x in (a, a + (b - a) / 3, b - (b - a) / 3, b): planke(A, (x, Y1 - 0.19, 0.96), (x, Y1 - 0.19, 2.02), 0.33, 0.032, C['disk'], up=(1, 0, 0), rr=rr, wob=0.0003)
    Z = (1.28, 1.60, 1.92)
    for z in Z: planke(A, (a - 0.02, Y1 - 0.185, z), (b + 0.02, Y1 - 0.185, z), 0.33, 0.028, C['disk'], rr=rr, wob=0.0003); traad('rekke', [[(a, Y1 - 0.34, z + 0.055), (b, Y1 - 0.34, z + 0.055)]], 0.0042, C['messing'], 8)
    planke(A, (a - 0.03, Y1 - 0.035, 2.29), (b + 0.03, Y1 - 0.035, 2.29), 0.05, 0.05, C['list'], up=(0, -1, 0), rr=rr, wob=0.0003); ferdig(A, 25)   # (nothing higher: the boards over the shelves are read from the stool)
    K = flasker(); R = random.Random(11)
    for j, z in enumerate(Z):
        x = a + 0.09; last = 0
        while x < b - 0.07:
            if min(abs(x - q) for q in (a, a + (b - a) / 3, b - (b - a) / 3, b)) < 0.075: x += 0.03; continue
            if R.random() < 0.05: x += R.uniform(0.05, 0.12); continue
            k = last if R.random() < 0.45 else R.randrange(len(K)); last = k; O, r = K[k]; sett(O, (x + r, Y1 - 0.20 + R.uniform(-0.035, 0.03), z), R.uniform(-0.35, 0.35), R.uniform(0.94, 1.02))
            if R.random() < 0.5: k2 = R.randrange(len(K)); sett(K[k2][0], (x + r + R.uniform(-0.03, 0.05), Y1 - 0.095, z), R.uniform(-0.6, 0.6))
            x += 2 * r + R.uniform(0.006, 0.03)
    # on the cupboard: glasses upside down on a cloth, the coffee pot, cups, a radio, goblets, the cutting board with lemons, the clock
    z = 0.951; o = flate('duk', lambda u, v: V((a + 0.12 + 1.25 * u, Y1 - 0.46 + 0.30 * v, z + 0.002)), 2, 2, C['handkle']); brett(o)
    g = [dreid('gl', [(0.0385, 0.0), (0.0365, 0.001), (0.033, 0.13), (0.0, 0.134), (0.0, 0.142), (0.036, 0.142), (0.0385, 0.13)], C['gk'], 30)]; g[0].hide_render = True
    for k in range(13):
        for m in range(2): sett(g, (a + 0.18 + 0.092 * k + 0.04 * m, Y1 - 0.40 + 0.10 * m, z + 0.003))
    s_ = [dreid('dram', [(0.0, 0.0), (0.017, 0.0), (0.019, 0.004), (0.024, 0.055), (0.0228, 0.055), (0.0175, 0.012), (0.0, 0.011)], C['gk'], 24)]; s_[0].hide_render = True
    for k in range(9): sett(s_, (0.95 + 0.055 * (k % 5), Y1 - 0.42 + 0.06 * (k // 5), z))
    kaffekjele((1.52, Y1 - 0.28, z), 215, 1.1); krus((1.72, Y1 - 0.40, z), C['emaljeh'], -60); krus((1.83, Y1 - 0.34, z), C['blaa'], 200); ting('wooden_cutting_board', (0.50, Y1 - 0.33, z), (0, 0, 78), 0.8); ting('lemon', (0.46, Y1 - 0.36, z + 0.02), (0, 0, 20)); ting('lemon', (0.55, Y1 - 0.31, z + 0.02), (0, 0, 130)); ting('brass_goblets', (2.12, Y1 - 0.30, z), (0, 0, 20), 0.75); radio((-1.42, Y1 - 0.30, z)); ting('vintage_oil_lamp', (-2.05 + 0.0, Y1 - 0.26, z), (0, 0, 0), 0.42) if 0 else None


def radio(c):
    """a tube radio in walnut: cloth over the speaker, a glowing dial, two knobs"""
    x, y, z = c; A = Acc('radio'); n = 12
    P = [(-0.21, 0.0), (0.21, 0.0), (0.21, 0.20)] + [(0.21 - 0.04 * (1 - math.cos(q * math.pi / 2 / 6)), 0.20 + 0.04 * math.sin(q * math.pi / 2 / 6)) for q in range(1, 7)] + [(-0.17 - 0.04 * math.sin(q * math.pi / 2 / 6), 0.24 - 0.04 * (1 - math.cos(q * math.pi / 2 / 6))) for q in range(0, 7)]
    F = [[A.v(V((x + a, y + d, z + b))) for a, b in P] for d in (-0.10, 0.10)]; m = len(P); A.f(F[0], C['mobel'], (0, -1, 0)); A.f(F[1], C['mobel'], (0, 1, 0))
    for i in range(m): c_ = (F[0][i].co + F[0][(i + 1) % m].co) / 2; A.f([F[0][i], F[0][(i + 1) % m], F[1][(i + 1) % m], F[1][i]], C['mobel'], V((c_.x - x, 0, c_.z - z - 0.12)))
    abox(A, x - 0.18, x + 0.04, y - 0.104, y - 0.098, z + 0.04, z + 0.21, C['duk']); abox(A, x + 0.065, x + 0.185, y - 0.104, y - 0.098, z + 0.11, z + 0.20, C['lampett'])
    for k in range(6): abox(A, x + 0.075 + 0.02 * k, x + 0.0765 + 0.02 * k, y - 0.1055, y - 0.104, z + 0.12, z + 0.19, C['svart'])
    ferdig(A, 27); [dreid('radk', [(0.0, 0.020), (0.014, 0.018), (0.017, 0.0)], C['svart'], 24, (x + q, y - 0.10, z + 0.065), (90, 0, 0)) for q in (0.09, 0.16)]


# ---------- the furniture ----------
def krakk(x, y, seat=0.81):
    """a bar stool: turned legs with a splay, a brass ring for the feet, a leather seat with studs"""
    O = []; L = []
    for k in range(4): a = k * math.pi / 2 + 0.4; c, s = math.cos(a), math.sin(a); O.append(dreid('bein', [(0.0, 0.0), (0.014, 0.0), (0.016, 0.02), (0.020, 0.24), (0.024, 0.30), (0.018, 0.33), (0.024, 0.36), (0.022, 0.55), (0.018, 0.70), (0.022, 0.755)], C['mobel'], 18, (x + 0.205 * c, y + 0.205 * s, 0), None)); d = V((-0.075 * c, -0.075 * s, 0.755)); O[-1].rotation_mode = 'QUATERNION'; O[-1].rotation_quaternion = V((0, 0, 1)).rotation_difference(d)
    O.append(traad('ring', [[(x + 0.172 * math.cos(q * 0.1309), y + 0.172 * math.sin(q * 0.1309), 0.235) for q in range(49)]], 0.0095, C['messing'], 12)); O.append(dreid('sarg', [(0.0, 0.735), (0.16, 0.735), (0.178, 0.745), (0.180, 0.775), (0.0, 0.775)], C['mobel'], 40, (x, y, 0))); O.append(dreid('sete', [(0.182, 0.772), (0.188, 0.785), (0.185, 0.800), (0.165, 0.812), (0.10, 0.818), (0.0, 0.812)], C['skinn'], 48, (x, y, 0)))
    for k in range(30): a = k * 2 * math.pi / 30; L.append((x + 0.1845 * math.cos(a), y + 0.1845 * math.sin(a), 0.781))
    A = Acc('stifter'); [acyl(A, V(p), V(p) + V((p[0] - x, p[1] - y, 0)).normalized() * 0.005, 0.0045, lambda q: C['messing'], 8, r1=0.002) for p in L]; O.append(ferdig(A)); foran(O)


def stol(x, y, h, k=0):
    """a kitchen chair of the pub's kind, seat 0.46 m, facing h (0 = +y)"""
    A = Acc('stol'); c, s = math.cos(h), math.sin(h); P = lambda a, b, z: V((x + a * c - b * s, y + a * s + b * c, z)); m = C['mobel']; O = []
    n = 5
    for i in range(n): a = -0.2 + 0.4 * (i + 0.5) / n; planke(A, P(a, -0.205, 0.462), P(a * 1.08, 0.215, 0.466), 0.4 / n - 0.0015, 0.022, m, rr=rr, wob=0.0004)
    for a in (-0.185, 0.185): O.append(traad('fbein', [lin([P(a, 0.185, 0.45), P(a * 1.03, 0.195, 0.2), P(a * 1.08, 0.205, 0.0)], 0.03)], 0.017, m, 12)); O.append(traad('bbein', [lin([P(a, -0.215, 0.0), P(a, -0.19, 0.3), P(a, -0.195, 0.5), P(a * 1.0, -0.235, 0.75), P(a * 1.02, -0.29, 0.965)], 0.03)], 0.0165, m, 12)); O.append(traad('sprosse', [[P(a, -0.195, 0.2), P(a * 1.05, 0.2, 0.2)]], 0.0095, m, 8))
    O.append(traad('sprosse', [[P(-0.19, 0.195, 0.27), P(0.19, 0.195, 0.27)], [P(-0.185, -0.195, 0.24), P(0.185, -0.195, 0.24)]], 0.0095, m, 8)); planke(A, P(-0.19, 0.19, 0.43), P(0.19, 0.19, 0.43), 0.05, 0.02, m, up=P(0, 1, 0) - P(0, 0, 0), rr=rr); [planke(A, P(a, -0.19, 0.43), P(a, 0.19, 0.43), 0.05, 0.02, m, up=P(1 if a > 0 else -1, 0, 0) - P(0, 0, 0), rr=rr) for a in (-0.19, 0.19)]
    for z, w in ((0.925, 0.085), (0.60, 0.045)):   # the bent top rail, a lower one, and the spindles between them
        b = lambda q: -0.195 - (z - 0.5) * 0.19 - 0.022 * (1 - (q / 0.19) ** 2); G = [P(q * 0.19 / 5, b(q * 0.19 / 5), z) for q in range(-5, 6)]
        for p, q in zip(G, G[1:]): planke(A, p, q, w, 0.016, m, up=P(0, 1, 0) - P(0, 0, 0), rr=rr, wob=0.0)
    for q in (-0.10, -0.035, 0.035, 0.10): O.append(traad('spile', [lin([P(q, -0.235, 0.60), P(q, -0.262, 0.75), P(q, -0.297, 0.90)], 0.03)], 0.0075, m, 8))
    O.append(ferdig(A, 31 + k)); foran(O)


def bord():
    for (x, y), r in ((T_CREW, 0.5), (T_CARD, 0.45)):
        O = ting('round_wooden_table_01', (x, y, 0), (0, 0, 25 if r > 0.47 else 70), 1.0); s = r / 0.7
        for o in O: o.matrix_world = mathutils.Matrix.Translation((x, y, 0)) @ mathutils.Matrix.Diagonal((s, s, 0.74 / 1.0037, 1)) @ mathutils.Matrix.Translation((-x, -y, 0)) @ o.matrix_world
        foran(O)
    for k in range(4): a = k * math.pi / 2 + math.pi / 4; stol(T_CREW[0] + 0.78 * math.cos(a), T_CREW[1] + 0.78 * math.sin(a), a + math.pi / 2, k)
    for k, a in enumerate(CARD_CHAIRS):
        n0 = set(bpy.data.objects); stol(T_CARD[0] + 0.72 * math.cos(a), T_CARD[1] + 0.72 * math.sin(a), a + math.pi / 2, 5 + k); KSTOL.append([o for o in bpy.data.objects if o not in n0])
    o = dreid('kortfilt', [(0.0, 0.0012), (0.375, 0.0012), (0.378, 0.0)], C['filt'], 64, (T_CARD[0], T_CARD[1], 0.7401)); brett(o)
    # the fiskarlag's long table: three planks on trestles, two benches, the pennant
    x, y = T_LAG; A = Acc('langbord')
    for k in range(3): planke(A, (x - 1.0, y - 0.267 + 0.267 * k, 0.75), (x + 1.0, y - 0.267 + 0.267 * k, 0.75), 0.264, 0.045, C['bord'], rr=rr, wob=0.0012)
    for s in (-0.78, 0.78):
        for e in (-1, 1): planke(A, (x + s, y + e * 0.31, 0.0), (x + s, y + e * 0.20, 0.705), 0.09, 0.06, C['bord'], up=(1, 0, 0), rr=rr)
        planke(A, (x + s, y - 0.34, 0.68), (x + s, y + 0.34, 0.68), 0.08, 0.06, C['bord'], up=(1, 0, 0), rr=rr); planke(A, (x + s, y - 0.25, 0.30), (x + s, y + 0.25, 0.30), 0.08, 0.05, C['bord'], up=(1, 0, 0), rr=rr)
    planke(A, (x - 0.78, y, 0.30), (x + 0.78, y, 0.30), 0.09, 0.045, C['bord'], rr=rr)
    for e in (-1, 1):
        yy = y + e * 0.68; planke(A, (x - 1.0, yy, 0.45), (x + 1.0, yy, 0.45), 0.31, 0.042, C['bord'], rr=rr, wob=0.0012)
        for s in (-0.82, 0.82): planke(A, (x + s, yy, 0.0), (x + s, yy, 0.41), 0.27, 0.045, C['bord'], up=(1, 0, 0), rr=rr)
        planke(A, (x - 0.82, yy, 0.33), (x + 0.82, yy, 0.33), 0.08, 0.03, C['bord'], up=(0, 1, 0), rr=rr)
    foran(ferdig(A, 41, lambda p, n, m: 0.7 + 0.3 * smooth(p.z / 0.3))); foran(dreid('vimpelfot', [(0.0, 0.03), (0.02, 0.028), (0.03, 0.014), (0.058, 0.010), (0.062, 0.0)], C['messing'], 32, (x, y, 0.75))); foran(traad('vimpelst', [[(x, y, 0.76), (x, y, 1.13)]], 0.004, C['messing'], 8)); dreid('vimpelk', [(0, 0.012), (0.008, 0.006), (0.008, 0), (0.0, -0.004)], C['messing'], 14, (x, y, 1.135))
    f = lambda u, v: V((x + 0.30 * u, y + 0.012 * math.sin(u * 7) * u, 1.01 + (v - 0.5) * 0.18 * (1 - u) - 0.03 * u * u)); foran(flate('vimpel', f, 18, 6, C['blaa'], 0.0012)); flate('vimpel2', lambda u, v: f(0.05 + 0.5 * u, 0.5 + (v - 0.5) * 0.34) + V((0, -0.0016, 0)), 10, 2, C['hvit']); flate('vimpel3', lambda u, v: f(0.05 + 0.5 * u, 0.5 + (v - 0.5) * 0.34) + V((0, 0.0016, 0)), 10, 2, C['hvit'])
    for g in GLASSES: olglass(*g)
    # on the crew's table: a candle in a bottle and a cap; at the lag's: a bowl, a paper
    kandl((T_CREW[0] - 0.02, T_CREW[1] + 0.04, 0.74)); kandl((T_LAG[0] - 0.36, T_LAG[1] - 0.05, 0.75))
    D = Acc('kort'); R = random.Random(3)
    for k in range(18): obox(D, V((T_CARD[0] + 0.14, T_CARD[1] + 0.265, 0.7418 + k * 0.0004)), V((0.031, 0.004 + R.uniform(-0.002, 0.002), 0)), V((-0.005, 0.044, 0)), V((0, 0, 0.00018)), C['papir'])
    ferdig(D)
    for x_ in (-2.4, -1.2, 0.0, 1.6): krakk(x_, BF - 0.42)


def kandl(c):
    """a candle stuck in a bottle, the wax run down its neck"""
    c = V(c); foran(dreid('kfl', PROFIL['kan'], C['gg'], 28, c)); R = random.Random(int(c.x * 100)); foran(dreid('kvoks', [(0.018, 0.225), (0.020, 0.250), (0.013, 0.262), (0.011, 0.275), (0.0105, 0.36), (0.008, 0.365), (0.0, 0.361)], C['voks'], 20, c)); S = []
    for k in range(9): a = R.uniform(0, 6.28); L = R.uniform(0.02, 0.10); S.append([c + V((q * math.cos(a), q * math.sin(a), z)) for q, z in ((0.012, 0.262), (0.019, 0.252), (0.0175 + 0.0, 0.238), (0.018 + L * 0.12, 0.225 - L * 0.4), (0.021 + L * 0.24, 0.225 - L))])
    traad('drypp', [lin(s, 0.006) for s in S], 0.0034, C['voks'], 7); dreid('fl', [(0.0, 0.0), (0.0042, 0.006), (0.0050, 0.012), (0.0030, 0.024), (0.0, 0.034)], C['lysfl'], 12, c + V((0, 0, 0.366))); LYSE.append(tuple(c + V((0, 0, 0.385))))
LYSE = []


# ---------- the fireplace ----------
def peis():
    x, y0, y1 = FIRE; dep = 0.55; xf = x + dep; fb0, fb1, fh = y0 + 0.45, y1 - 0.45, 0.90; A = Acc('peis'); R = random.Random(17); z = 0.0
    abox(A, x - 0.05, xf - 0.05, y0 + 0.02, y1 - 0.02, fh + 0.02, H, C['fug'], skip=('-x',)); abox(A, x, xf - 0.05, y0 + 0.02, fb0 - 0.02, 0, fh + 0.03, C['fug'], skip=('-x',)); abox(A, x, xf - 0.05, fb1 + 0.02, y1 - 0.02, 0, fh + 0.03, C['fug'], skip=('-x',))
    def stein(p, u, v, n, m=C['stein']):   # one stone: a face a little round, its corners knocked off
        q = [0.94, 0.80, 0.80, 0.94, 0.94, 0.80, 0.80, 0.94]; O = [(-1, -0.7), (-0.75, -1), (0.75, -1), (1, -0.7), (1, 0.72), (0.72, 1), (-0.74, 1), (-1, 0.7)]; J = [(a + R.uniform(-0.05, 0.05), b + R.uniform(-0.07, 0.07)) for a, b in O]
        B = [[A.v(p + u * a * k + v * b * k + n * (h + (R.uniform(-0.006, 0.006) if h > 0 else 0))) for a, b in J] for k, h in ((1.0, -0.05), (0.985, 0.012), (0.90, 0.034), (0.62, 0.044))]
        for s, t in zip(B, B[1:]):
            for i in range(8): A.f([s[i], s[(i + 1) % 8], t[(i + 1) % 8], t[i]], m, (s[i].co + s[(i + 1) % 8].co) / 2 - p + n * 0.02)
        A.f(B[-1], m, n)
    k = 0
    while z < H - 0.02:
        h = min(H - z, R.uniform(0.15, 0.25)); h = H - z if H - z - h < 0.1 else h; arch = z < fh
        if arch and z + h > fh: h = fh - z if fh - z > 0.09 else h
        for a, b in (((y0, fb0), (fb1, y1)) if z + h / 2 < fh else ((y0, y1),)):
            y = a
            while y < b - 0.02:
                w = R.uniform(0.20, 0.46); w = b - y if b - y - w < 0.14 else w; stein(V((xf - 0.03, y + w / 2, z + h / 2)), V((0, w / 2 - 0.007, 0)), V((0, 0, h / 2 - 0.007)), V((1, 0, 0))); y += w
        for yy, n in ((y0, -1), (y1, 1)):
            q = x
            while q < xf - 0.03: w = min(xf - 0.02 - q, R.uniform(0.2, 0.34)); stein(V((q + w / 2, yy - n * 0.02, z + h / 2)), V((w / 2 - 0.006, 0, 0)), V((0, 0, h / 2 - 0.007)), V((0, n, 0))); q += w
        z += h; k += 1
    # a lintel of one long stone, the firebox of sooty brick, the hearth of slate
    planke(A, (xf - 0.015 + 0.06, fb0 - 0.2, fh + 0.1), (xf - 0.015 + 0.06, fb1 + 0.2, fh + 0.1), 0.2, 0.2, C['stein'], up=(1, 0, 0), rr=R, wob=0.012, seg=9)
    for P, n in ((((x + 0.06, fb0, 0), (x + 0.06, fb1, 0), (x + 0.06, fb1, fh + 0.5), (x + 0.06, fb0, fh + 0.5)), (1, 0, 0)), (((x, fb0, 0), (xf - 0.03, fb0, 0), (xf - 0.03, fb0, fh + 0.05), (x, fb0, fh + 0.5)), (0, 1, 0)), (((x, fb1, 0), (xf - 0.03, fb1, 0), (xf - 0.03, fb1, fh + 0.05), (x, fb1, fh + 0.5)), (0, -1, 0))): A.poly([V(p) for p in P], C['peis'], n)
    for r in range(11):   # brick courses in the back
        for q in range(7):
            a = fb0 + (q - 0.5 * (r % 2)) * 0.155; b = a + 0.147
            if b > fb0 + 0.02 and a < fb1 - 0.02: obox(A, V((x + 0.062, (max(a, fb0) + min(b, fb1)) / 2, 0.045 + r * 0.075)), V((0.006, 0, 0)), V((0, (min(b, fb1) - max(a, fb0)) / 2, 0)), V((0, 0, 0.033)), C['peis'])
    for q in range(4): w = (fb1 - fb0 + 0.7) / 4; obox(A, V((xf + 0.08, fb0 - 0.35 + (q + 0.5) * w, 0.022)), V((0.33, R.uniform(-0.01, 0.01), 0)), V((0, w / 2 - 0.005, 0)), V((0, 0, 0.022)), C['heller'])
    def sot(p, n, m):
        d = math.hypot((p.y - (y0 + y1) / 2) * 0.8, p.z - fh); return 1.0 if m != 'stein' else 0.34 + 0.66 * smooth((d - 0.25) / 0.55) if p.z > fh - 0.1 else 0.75 + 0.25 * smooth(abs(p.y - (y0 + y1) / 2) - 0.45)
    ferdig(A, 51, sot, 40); M = Acc('hylle'); planke(M, (x + 0.33, y0 - 0.12, 1.19), (x + 0.33, y1 + 0.12, 1.19), 0.72, 0.085, C['bjelkep'], rr=rr, wob=0.005, seg=5); [planke(M, (xf + 0.02, yy, 0.94), (xf + 0.10, yy, 1.12), 0.12, 0.12, C['bjelkep'], up=(1, 0, 0.3), rr=rr) for yy in (y0 + 0.2, y1 - 0.2)]; ferdig(M, 52)
    ild(x + 0.33, (fb0 + fb1) / 2)
    # firedogs, the poker set, a basket of birch, on the shelf: the clock, the ship, brass
    for yy in ((fb0 + fb1) / 2 - 0.26, (fb0 + fb1) / 2 + 0.26): traad('bukk', [lin([(x + 0.12, yy, 0.12), (x + 0.44, yy, 0.12), (x + 0.50, yy, 0.13), (x + 0.505, yy, 0.30)], 0.02), lin([(x + 0.47, yy - 0.08, 0.045), (x + 0.49, yy, 0.12), (x + 0.47, yy + 0.08, 0.045)], 0.02)], 0.011, C['jern'], 10); dreid('bkule', [(0, 0.05), (0.02, 0.04), (0.026, 0.022), (0.014, 0.004), (0.016, 0)], C['messing'], 20, (x + 0.505, yy, 0.30))
    ting('mantel_clock_01', (x + 0.36, (y0 + y1) / 2, 1.19), (0, 0, 90), 1.15); ting('dutch_ship_medium', (x + 0.36, y1 - 0.42, 1.235), (0, 0, 78), 0.0215); ting('brass_candleholders', (x + 0.36, y0 + 0.30, 1.19), (0, 0, 90), 0.72, only=['brass_candleholder_02'])
    ting('wicker_basket_01', (xf + 0.12, y0 - 0.36, 0), (0, 0, 80), 1.55); W = Acc('ved'); Q = random.Random(4)
    for k in range(9): NR.kloyv(W, V((xf + 0.12 + 0.0, y0 - 0.50 + 0.105 * (k % 4) + 0.05 * (k // 4), 0.10 + 0.085 * (k // 4))), 0.34, 0.10, 0.085, Q)
    ferdig(W, 53); traad('ildrake', [[(xf + 0.20, y1 + 0.22, 0.0), (xf - 0.02, y1 + 0.16, 0.86)], [(xf + 0.12, y1 + 0.30, 0.0), (xf - 0.03, y1 + 0.24, 0.80)]], 0.006, C['jern'], 8)
    ratt((xf + 0.03, (y0 + y1) / 2, 1.92))


def ratt(c):
    """a ship's wheel hung on the chimney"""
    c = V(c); A = Acc('ratt'); m = C['eik']; [atorus(A, c, (1, 0, 0), r, w, lambda q: k, 56, 10) for r, w, k in ((0.27, 0.022, m), (0.27, 0.0235 * 0.25, C['messing']), (0.065, 0.028, m))]; acyl(A, c - V((0.03, 0, 0)), c + V((0.045, 0, 0)), 0.045, lambda q: C['messing'], 28); ferdig(A, 55)
    for k in range(8): a = k * math.pi / 4 + 0.2; o = dreid('spake', [(0.010, 0.05), (0.015, 0.09), (0.010, 0.13), (0.014, 0.18), (0.017, 0.25), (0.017, 0.29), (0.011, 0.30), (0.015, 0.335), (0.016, 0.37), (0.010, 0.41), (0.0, 0.415)], m, 14, c); o.rotation_euler = (a, 0, 0)


def ild(x, y):
    F = Acc('kubber'); R = random.Random(6)
    for a, b, r in (((x - 0.06, y - 0.34, 0.165), (x + 0.03, y + 0.33, 0.175), 0.058), ((x + 0.09, y - 0.30, 0.165), (x - 0.02, y + 0.34, 0.18), 0.052), ((x + 0.02, y - 0.27, 0.265), (x + 0.03, y + 0.25, 0.272), 0.050)): acyl(F, a, b, r, lambda z: C['sot'], 11)
    ferdig(F); E = Acc('glor')
    for k in range(190): c = V((x + R.uniform(-0.17, 0.16), y + R.gauss(0, 0.17), 0.05 + R.uniform(0, 0.055))); arock(E, c, R.uniform(0.012, 0.030), (1, 1, 0.8), R, lambda n, q: C['glo'] if R.random() < 0.62 else C['aske'])
    E.done()
    # the flames: thin tongues that lean together, pale at the root and orange at the tip, seen through each other
    m = flamme()
    for k in range(34):
        yy = y + R.gauss(0, 0.13); xx = x + R.uniform(-0.09, 0.09); h = R.uniform(0.20, 0.52) * (1 - min(0.6, abs(yy - y) / 0.4)); w = R.uniform(0.022, 0.050); ph = R.uniform(0, 6.28); lean = (y - yy) * 0.35
        o = flate('fl', lambda u, v: V((xx + 0.02 * math.sin(ph + v * 5) + w * 0.5 * (1 - v) ** 0.7 * math.sin(u * 6.2832), yy + lean * v + 0.035 * v * math.sin(ph * 2 + v * 6) + w * min(1, 0.35 + v * 6) * (1 - v) ** 0.75 * math.cos(u * 6.2832), 0.20 + 0.10 * R.random() * 0 + h * v)), 12, 16, m); me = o.data; me.uv_layers.new(name='P'); L = me.uv_layers['P']
        for p in me.polygons:
            for li in p.loop_indices: i = me.loops[li].vertex_index; L.data[li].uv = (i // 17 / 12, i % 17 / 16)
        o.visible_shadow = False


def flamme():
    m = glatt(mat('flammeg', (0, 0, 0)), (0, 0, 0), 1.0, bevel=0); t, b = nodes(m); u = t.nodes.new('ShaderNodeUVMap'); u.uv_map = 'P'; s = t.nodes.new('ShaderNodeSeparateXYZ'); t.links.new(u.outputs[0], s.inputs[0]); r = t.nodes.new('ShaderNodeValToRGB'); t.links.new(s.outputs[1], r.inputs[0]); e = r.color_ramp.elements
    e[0].position = 0.0; e[0].color = (1.0, 0.52, 0.16, 1); e[1].position = 1.0; e[1].color = (0.9, 0.12, 0.01, 1); q = e.new(0.45); q.color = (1.0, 0.34, 0.06, 1); t.links.new(r.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 17
    a = t.nodes.new('ShaderNodeMapRange'); a.inputs[1].default_value = 0.05; a.inputs[2].default_value = 1.0; a.inputs[3].default_value = 0.42; a.inputs[4].default_value = 0.03; t.links.new(s.outputs[1], a.inputs[0]); t.links.new(a.outputs[0], b.inputs['Alpha']); return m


# ---------- the lamps, the walls ----------
def lamper():
    for x, y, z in LAMPS + TABLE_LAMPS:
        dreid('skjerm', [(0.030, 0.20), (0.034, 0.165), (0.050, 0.150), (0.110, 0.118), (0.175, 0.060), (0.205, 0.0), (0.209, -0.004)], C['skjermu'], 56, (x, y, z)); dreid('skjermi', [(0.028, 0.158), (0.048, 0.146), (0.107, 0.114), (0.172, 0.057), (0.203, 0.0), (0.209, -0.004)], C['skjermi'], 56, (x, y, z)); dreid('fat', [(0.0, 0.25), (0.012, 0.25), (0.022, 0.235), (0.030, 0.20)], C['messing'], 28, (x, y, z)); traad('ledning', [[(x, y, z + 0.24), (x, y, H)]], 0.0035, C['svart'], 8); dreid('rose', [(0.0, -0.03), (0.03, -0.028), (0.05, 0.0)], C['hvit'], 28, (x, y, H)); dreid('pere', [(0.0, 0.0), (0.020, 0.006), (0.030, 0.028), (0.022, 0.055), (0.013, 0.075), (0.013, 0.13)], C['perep'], 24, (x, y, z + 0.030))
    for x, y, z in SCONCES:   # brass arms with a small cloth shade
        nx = 1 if abs(x - X0) < 0.5 else -1 if abs(x - X1) < 0.5 else 0; ny = 1 if abs(y - Y0) < 0.5 else 0; n = V((nx, ny, 0)); p = V((x, y, z)); w = p - n * 0.12; dreid('rosett', [(0.0, 0.022), (0.02, 0.018), (0.034, 0.008), (0.045, 0.0)], C['messing'], 28, w + n * 0.012, (0, 90 * nx, 0) if nx else (-90, 0, 0))
        traad('arm', [lin([w, w + n * 0.07 + V((0, 0, -0.03)), w + n * 0.13 + V((0, 0, -0.02)), w + n * 0.145 + V((0, 0, 0.05))], 0.008)], 0.006, C['messing'], 10); dreid('lskjerm', [(0.082, 0.0), (0.055, 0.125)], C['lampett'], 36, w + n * 0.145 + V((0, 0, 0.055)))


def ramme(c, n, w, h, blad, uv, b=0.032, m='list'):
    """a framed picture on a wall: c its middle on the wall, n out from it"""
    c, n = V(c), V(n); u = V((0, 0, 1)).cross(n); up = V((0, 0, 1)); A = Acc('ramme')
    for s in (-1, 1): planke(A, c + up * s * (h / 2 + b / 2) - u * (w / 2 + b) + n * 0.024, c + up * s * (h / 2 + b / 2) + u * (w / 2 + b) + n * 0.024, b, 0.022, C[m], up=n, rr=rr, wob=0.0002); planke(A, c + u * s * (w / 2 + b / 2) - up * h / 2 + n * 0.024, c + u * s * (w / 2 + b / 2) + up * h / 2 + n * 0.024, b, 0.022, C[m], up=n, rr=rr, wob=0.0002)
    ferdig(A, int(c.x * 50) % 97); ark('bilde', lambda p, q: c + u * (p - 0.5) * w + up * (q - 0.5) * h + n * 0.008, uv, 1, 1, C[blad]); G = Acc('rglass'); G.poly([c + u * a * w / 2 + up * e * h / 2 + n * 0.014 for a, e in ((-1, -1), (1, -1), (1, 1), (-1, 1))], C['glass'], n); g = G.done(); g.visible_shadow = False


def vegger():
    # the notice board and the quiz board
    x, y0, y1, z0, z1 = BOARD; A = Acc('oppslag'); abox(A, x - 0.018, x + 0.02, y0, y1, z0, z1, C['korkt'])
    for a, b in (((y0 - 0.05, z0 - 0.02), (y1 + 0.05, z0 - 0.02)), ((y0 - 0.05, z1 + 0.02), (y1 + 0.05, z1 + 0.02)), ((y0 - 0.02, z0), (y0 - 0.02, z1)), ((y1 + 0.02, z0), (y1 + 0.02, z1))): planke(A, (x - 0.035, *a), (x - 0.035, *b), 0.05, 0.04, C['list'], up=(-1, 0, 0), rr=rr)
    R = random.Random(12)
    for k, (yy, zz, h) in enumerate(((0.05, 0.40, 0.36), (0.36, 0.44, 0.31), (0.65, 0.41, 0.34), (0.98, 0.45, 0.30), (0.07, 0.05, 0.31), (0.36, 0.07, 0.33), (0.70, 0.04, 0.32), (0.99, 0.08, 0.33))):   # (seen from the room: y runs to the left)
        w = h * 300 / 380; a = R.uniform(-0.06, 0.06); c = V((x - 0.021 - k * 0.0006, y0 + yy + w / 2, z0 + zz + h / 2)); u = V((0, -math.cos(a), math.sin(a))); v = V((0, math.sin(a), math.cos(a))); ark('lapp', lambda p, q: c + u * (p - 0.5) * w + v * (q - 0.5) * h - V((0.012 * (1 - q) ** 2 * (0.4 + 0.6 * abs(p - 0.5) * 2), 0, 0)), rute(0, 4, 2, k), 8, 8, C['lapper']); acyl(A, c + v * (h / 2 - 0.018) - V((0.001, 0, 0)), c + v * (h / 2 - 0.018) - V((0.012, 0, 0)), 0.006, lambda q: C['nal'], 12)
    x, y0, y1, z0, z1 = CHALK; abox(A, x, x + 0.018, y0, y1, z0, z1, C['tavle']); [planke(A, (x + 0.034, *a), (x + 0.034, *b), 0.05, 0.036, C['bord'], up=(1, 0, 0), rr=rr) for a, b in (((y0 - 0.05, z0 - 0.02), (y1 + 0.05, z0 - 0.02)), ((y0 - 0.05, z1 + 0.02), (y1 + 0.05, z1 + 0.02)), ((y0 - 0.02, z0), (y0 - 0.02, z1)), ((y1 + 0.02, z0), (y1 + 0.02, z1)))]; planke(A, (x + 0.05, y0, z0 - 0.045), (x + 0.05, y1, z0 - 0.045), 0.08, 0.012, C['bord'], rr=rr); ferdig(A, 61)
    T = Acc('kritt'); ym = (y0 + y1) / 2; PB.text(T, 'UKAS QUIZ', 0.125, C['kritt'], (x + 0.0185, ym, z1 - 0.13), (0, 1, 0), (0, 0, 1)); Q = random.Random(8)
    for i, s in enumerate(('1. Hvor dypt står uera?', '2. Hva er en gangvad?', '3. Hvem eier fyret?', '4. Hvor mange kvarter i en time?')): PB.text(T, s, 0.050, C['kritt'], (x + 0.0185, ym + Q.uniform(-0.02, 0.02), z1 - 0.30 - i * 0.105), (0, 1, Q.uniform(-0.02, 0.02)), (0, 0, 1))
    T.done(); S = Acc('krittb'); [acyl(S, (x + 0.05, y0 + 0.2 + 0.09 * k, z0 - 0.038), (x + 0.055, y0 + 0.25 + 0.09 * k, z0 - 0.038), 0.005, lambda q: C['kritt'], 10) for k in range(3)]; ferdig(S)
    # the name board (the game paints the place's name on it), the wheel's back board with its rim, hub and pointer
    x0, x1, y, z0, z1 = SIGN; B = Acc('navn'); obox(B, V(((x0 + x1) / 2, y - 0.02, (z0 + z1) / 2)), V(((x1 - x0) / 2, 0, 0)), V((0, 0.02, 0)), V((0, 0, (z1 - z0) / 2)), C['skiltb'])
    for s in (z0 - 0.015, z1 + 0.015): planke(B, (x0 - 0.035, y - 0.05, s), (x1 + 0.035, y - 0.05, s), 0.035, 0.03, C['skilt'], up=(0, -1, 0), rr=rr, wob=0)
    for s in (x0 - 0.018, x1 + 0.018): planke(B, (s, y - 0.05, z0), (s, y - 0.05, z1), 0.035, 0.03, C['skilt'], up=(0, -1, 0), rr=rr, wob=0)
    ferdig(B, 63); hjul()
    # photographs, the chart, floats in nets, oars over the beams, a net along the wall
    for c, n, w, h, k in (((-5.15, Y1, 1.62), (0, -1, 0), 0.40, 0.30, 0), ((-4.55, Y1, 1.78), (0, -1, 0), 0.32, 0.24, 2), ((-4.50, Y1, 1.42), (0, -1, 0), 0.32, 0.24, 4), ((-0.62, Y0, 1.66), (0, 1, 0), 0.42, 0.31, 1), ((-0.10, Y0, 1.58), (0, 1, 0), 0.32, 0.24, 3), ((X1, 6.35, 1.60), (-1, 0, 0), 0.40, 0.30, 5), ((X1, 6.95, 1.68), (-1, 0, 0), 0.34, 0.255, 0), ((X0, 2.75, 1.45), (1, 0, 0), 0.34, 0.255, 1), ((5.35, Y1, 1.62), (0, -1, 0), 0.42, 0.315, 3)): ramme(c, n, w, h, 'foto', tuple(q + (0.008 if i < 2 else -0.008) for i, q in enumerate(rute(0, 3, 2, k))))
    ramme((X1, 0.62 + 2.35 - 0.05, 1.66), (-1, 0, 0), 0.56, 0.40, 'draft', (0, 0, 1, 1), 0.04, 'eik')
    for (fx, fy, fz, r, g) in ((X1 - 0.17, 7.45, 2.28, 0.14, 'gronngl'), (X1 - 0.15, 7.18, 2.02, 0.11, 'blaagl'), (X0 + 0.17, 0.42, 2.3, 0.13, 'gronngl'), (-5.62, Y1 - 0.16, 2.28, 0.13, 'blaagl'), (-5.36, Y1 - 0.14, 2.02, 0.10, 'gronngl')): kule(V((fx, fy, fz)), r, C[g])
    for k, (yy, s) in enumerate(((3.0, 1), (4.6, -1))): aare((-5.2 if s > 0 else 5.3, yy - 0.17, H - 0.33), (-1.4 if s > 0 else 1.7, yy - 0.17, H - 0.31))
    garn(); ting('dartboard', (-3.0, Y0 + 0.045, 1.72), (0, 0, 180)) if 0 else None
    N = Acc('hyllev'); planke(N, (X0 + 0.11, 5.30, 2.08), (X0 + 0.11, 6.05, 2.08), 0.2, 0.028, C['list'], rr=rr); ferdig(N); ting('Lantern_01', (X0 + 0.12, 5.45, 2.095), (0, 0, 90), 1.0); ting('binoculars', (X0 + 0.12, 5.75, 2.095), (0, 0, 60), 1.0)
    ting('wooden_barrels_01', (5.35, 7.35, 0), (0, 0, 0), 1.0, only=['barrel01']) if 0 else tonne((5.40, 7.42, 0))
    # in the windows: a float, a lantern, a geranium's pot
    ting('Lantern_01', (-1.95, Y0 + 0.02, WZ[0] + 0.015), (0, 0, 30), 0.9); kule(V((1.38, Y0 + 0.05, WZ[0] + 0.085)), 0.07, C['gronngl'], False)


def tonne(c):
    c = V(c); A = Acc('tonne'); n = 20
    for k in range(n):
        a0, a1 = 2 * math.pi * k / n + 0.004, 2 * math.pi * (k + 1) / n - 0.004; q = [(0.245, 0.0), (0.285, 0.2), (0.300, 0.42), (0.285, 0.64), (0.245, 0.84)]; P = [[A.v(c + V((r * math.cos(a), r * math.sin(a), z))) for a in (a0, a1)] for r, z in q]
        for s, t in zip(P, P[1:]): A.f([s[0], s[1], t[1], t[0]], C['eik'], V((math.cos((a0 + a1) / 2), math.sin((a0 + a1) / 2), 0)))
    acyl(A, c + V((0, 0, 0.78)), c + V((0, 0, 0.81)), 0.243, lambda q: C['eik'], 40); ferdig(A, 71); [dreid('baand', [(r + 0.003, z - 0.02), (r + 0.0045 + 0.002, z + 0.02)], C['rust2'], 48, c) for r, z in ((0.254, 0.05), (0.284, 0.2), (0.283, 0.64), (0.254, 0.79))]; kandl(c + V((0.03, -0.02, 0.81)))


def kule(c, r, m, nett=True):
    dreid('kule', [(r * math.sin(q * math.pi / 24), -r * math.cos(q * math.pi / 24)) for q in range(25)], m, 40, c)
    if not nett: return
    L = []
    for s in (1, -1):
        for k in range(8): L.append([c + V((math.cos(a) * math.sin(t), math.sin(a) * math.sin(t), -math.cos(t))) * (r + 0.004) for t, a in ((0.12 + (math.pi - 0.24) * i / 24, k * math.pi / 4 + s * 1.6 * i / 24) for i in range(25))])
    traad('knett', L, 0.0035, C['tau'], 6); traad('oppheng', [[c + V((0, 0, r)), c + V((0, 0, r + 0.12))]], 0.005, C['tau'], 6)


def aare(a, b):
    a, b = V(a), V(b); d = (b - a).normalized(); L = (b - a).length; o = dreid('aare', [(0.0, 0.0), (0.016, 0.004), (0.016, 0.12), (0.024, 0.16), (0.026, L * 0.4), (0.021, L * 0.72), (0.016, L * 0.76)], C['lys'], 18, a); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = V((0, 0, 1)).rotation_difference(d)
    s = d.cross(V((0, 0, 1))).normalized(); u = s.cross(d); o = flate('blad', lambda p, q: a + d * (L * (0.72 + 0.28 * p)) + s * ((q - 0.5) * 2 * (0.016 + 0.058 * smooth(p / 0.35))) + u * (0.010 * (1 - (2 * q - 1) ** 2) + 0.01 * p * p), 24, 8, C['lys'], 0.012); brett(o); traad('surr', [[a + d * L * t + V((0.028 * math.cos(q) * 0 + 0.0, 0.032 * math.cos(q), 0.032 * math.sin(q))) + d * q * 0.002 for q in [k * 0.4 for k in range(60)]] for t in (0.2, 0.62)], 0.004, C['tau'], 6)


def garn():
    """a net with cork floats slung along the wall over the windows and round the corner"""
    def f(u, v): s = u * 4; q = abs(math.sin(s * math.pi)); return V((-5.6 + 4.7 * u, Y0 + 0.10 + 0.04 * math.sin(u * 40), 2.72 - 0.16 * q - (0.30 + 0.10 * math.sin(u * 23)) * (1 - v) * (0.55 + 0.45 * q)))
    garnduk('garn', f, 120, 14, 0.0013, C['garn_b']); traad('telne', [lin([f(i / 80, 1.0) for i in range(81)], 0.03)], 0.006, C['tau'], 6)
    for k in range(20): p = f((k + 0.5) / 20, 1.0); dreid('kork', [(0.0, -0.03), (0.024, -0.03), (0.028, -0.024), (0.028, 0.024), (0.024, 0.03), (0.0, 0.03)], C['kork'], 18, p, (0, 90, 0))


def hjul():
    """the wheel's place on the wall: the axle's plate, the rim, the hub, the pegs' ring and the pointer; its face is white (the game's picture
    is laid over it, and turns)"""
    x, y, z = WC; f = y - 0.05   # (the axle's plate on the wall: a round board as wide as the wheel lay in its shadow, and read as a black hole)
    dreid('hjulbak', [(0.0, 0.0), (0.15, 0.0), (0.16, -0.010), (0.16, -0.03)], C['eik'], 48, (x, Y1 - 0.030, z), (90, 0, 0)); A = Acc('hjul'); atorus(A, (x, f + 0.012, z), (0, 1, 0), WR + 0.018, 0.030, lambda q: C['eik'], 80, 14); atorus(A, (x, f - 0.014, z), (0, 1, 0), WR + 0.018, 0.0075, lambda q: C['messing'], 80, 8); ferdig(A, 65)
    dreid('hjulflate', [(0.0, 0.0), (WR, 0.0)], C['hjulhvit'], 72, (x, f, z), (90, 0, 0)); dreid('nav', [(0.0, 0.075), (0.022, 0.072), (0.036, 0.058), (0.040, 0.045), (0.062, 0.035), (0.075, 0.014), (0.078, 0.0)], C['messing'], 48, (x, f, z), (90, 0, 0))
    P = Acc('peker'); t = z + WR + 0.012; [P.poly(q, C['rod'], n) for q, n in (([V((x - 0.045, f - 0.045, t + 0.13)), V((x + 0.045, f - 0.045, t + 0.13)), V((x, f - 0.045, t))], (0, -1, 0)), ([V((x - 0.045, f - 0.030, t + 0.13)), V((x + 0.045, f - 0.030, t + 0.13)), V((x, f - 0.030, t))], (0, 1, 0)), ([V((x - 0.045, f - 0.045, t + 0.13)), V((x, f - 0.045, t)), V((x, f - 0.030, t)), V((x - 0.045, f - 0.030, t + 0.13))], (-1, 0, -0.3)), ([V((x + 0.045, f - 0.045, t + 0.13)), V((x, f - 0.045, t)), V((x, f - 0.030, t)), V((x + 0.045, f - 0.030, t + 0.13))], (1, 0, -0.3)), ([V((x - 0.045, f - 0.045, t + 0.13)), V((x + 0.045, f - 0.045, t + 0.13)), V((x + 0.045, f - 0.030, t + 0.13)), V((x - 0.045, f - 0.030, t + 0.13))], (0, 0, 1)))]
    obox(P, V((x, (f + Y1) / 2 - 0.03, t + 0.115)), V((0.018, 0, 0)), V((0, (Y1 - f) / 2, 0)), V((0, 0, 0.018)), C['messing']); PB.text(P, 'LYKKEHJULET', 0.105, C['skilt'], (x, Y1 - 0.006, z + WR + 0.33), (1, 0, 0), (0, 0, 1), 0.006); ferdig(P, 66)


# ---------- outside the windows: the harbour in the blue hour ----------
def ute():
    A = Acc('ute'); R = random.Random(20); A.poly([V((-60, -90, -1.6)), V((60, -90, -1.6)), V((60, 60, -1.6)), V((-60, 60, -1.6))], C['nattvann'], (0, 0, 1)); abox(A, -9, 9, -3.2, -0.25, -1.7, -0.35, C['kaibord'])
    for sgn, ax in ((1, 0), (1, 1), (-1, 1)):   # the hills across the sound, snow on their upper part
        P = lambda s, z, d: V((s, -78 + d, z)) if ax == 0 else V((sgn * (58 - d), s, z))
        for lag, (h0, d, m) in enumerate(((15, 0, C['snoas']), (7, 6, C['as']))):
            q = [(-80 + 4 * i, h0 * (0.55 + 0.45 * math.sin(i * 0.41 + lag * 2 + ax)) + 2.2 * math.sin(i * 1.7 + lag)) for i in range(41)]
            for (a, za), (b, zb) in zip(q, q[1:]): A.poly([P(a, -1.6, d), P(b, -1.6, d), P(b, max(0.2, zb), d), P(a, max(0.2, za), d)], m, (0, 1, 0) if ax == 0 else (-sgn, 0, 0))
        for k in range(26):
            s = R.uniform(-45, 45); z = R.uniform(-0.6, 1.8); w = R.uniform(0.10, 0.2); c = P(s, z, 12); u = V((1, 0, 0)) if ax == 0 else V((0, 1, 0)); A.poly([c + u * a * w + V((0, 0, e * w)) for a, e in ((-1, -1), (1, -1), (1, 1), (-1, 1))], C['husv'], (0, 1, 0) if ax == 0 else (-sgn, 0, 0))
    ferdig(A)
    for x, y in ((-3.2, -2.5), (1.2, -2.6), (6.0, -2.4)): traad('lykt', [lin([(x, y, -0.35), (x, y, 2.6), (x, y + 0.25, 2.85), (x, y + 0.5, 2.8)], 0.05)], 0.04, C['svart'], 8); dreid('lyktp', [(0.0, -0.06), (0.09, -0.03), (0.09, 0.02), (0.0, 0.05)], C['husv'], 16, (x, y + 0.5, 2.74))
    B = Acc('mast'); [planke(B, (x, -4.6, -0.6), (x + 0.1, -4.6, h), 0.12, 0.12, C['svart'], up=(0, 1, 0), rr=rr) for x, h in ((-1.4, 4.2), (-4.6, 3.6), (0.9, 3.1))]; abox(B, -3.2, 0.2, -5.6, -4.2, -1.2, 0.25, C['blaa']); abox(B, -2.9, -1.9, -5.3, -4.5, 0.25, 1.75, C['hvit']); abox(B, -2.75, -2.05, -4.5, -4.49, 1.0, 1.45, C['husv']); ferdig(B)
    sc = bpy.context.scene; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; t = w.node_tree; bg = next(n for n in t.nodes if n.type == 'BACKGROUND'); c = t.nodes.new('ShaderNodeTexCoord'); s = t.nodes.new('ShaderNodeSeparateXYZ'); t.links.new(c.outputs['Generated'], s.inputs[0]); r = t.nodes.new('ShaderNodeValToRGB'); t.links.new(s.outputs[2], r.inputs[0]); e = r.color_ramp.elements; e[0].position = 0.0; e[0].color = (0.085, 0.120, 0.215, 1); e[1].position = 0.7; e[1].color = (0.010, 0.020, 0.060, 1); q = e.new(0.12); q.color = (0.050, 0.085, 0.190, 1); t.links.new(r.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = 1.6


# ---------- light, build, picture ----------
LY = {}; EXPO = 1.35
def lys():
    def pt(n, p, w, col, r, syn=False): l = bpy.data.lights.new(n, 'POINT'); l.energy = w; l.color = col; l.shadow_soft_size = r; o = bpy.data.objects.new(n, l); bpy.context.scene.collection.objects.link(o); o.location = p; o.visible_camera = syn; LY[n] = o; return o
    for k, (x, y, z) in enumerate(LAMPS): pt('lamp%d' % k, (x, y, z + 0.05), 46, (1.0, 0.68, 0.38), 0.03)
    for k, (x, y, z) in enumerate(TABLE_LAMPS): pt('blamp%d' % k, (x, y, z + 0.05), 40, (1.0, 0.66, 0.35), 0.03)
    for k, (x, y, z) in enumerate(SCONCES):
        nx = 1 if abs(x - X0) < 0.5 else -1 if abs(x - X1) < 0.5 else 0; ny = 1 if abs(y - Y0) < 0.5 else 0; pt('lampett%d' % k, (x + nx * 0.03, y + ny * 0.03, z + 0.10), 11, (1.0, 0.60, 0.28), 0.03)
    for k, p in enumerate(LYSE): pt('stearin%d' % k, p, 1.6, (1.0, 0.52, 0.18), 0.008)
    s = bpy.data.lights.new('hjullys', 'SPOT'); s.energy = 120; s.color = (1.0, 0.72, 0.44); s.spot_size = math.radians(56); s.spot_blend = 0.7; s.shadow_soft_size = 0.05; o = bpy.data.objects.new('hjullys', s); bpy.context.scene.collection.objects.link(o); o.location = (WC[0] - 0.1, WC[1] - 1.35, H - 0.12); d = V((WC[0], WC[1] - 0.05, WC[2] + 0.05)) - V(o.location); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = d.to_track_quat('-Z', 'Y'); o.visible_camera = o.visible_glossy = False; LY['hjullys'] = o   # (a lamp on the beam at the wheel)
    pt('ild', (FIRE[0] + 0.66, (FIRE[1] + FIRE[2]) / 2, 0.50), 80, (1.0, 0.38, 0.10), 0.16)
    # a warm strip under the top of the shelves, over the bottles
    for k, z in enumerate((2.24, 1.88, 1.56)): l = bpy.data.lights.new('hylle%d' % k, 'AREA'); l.energy = 9; l.color = (1.0, 0.70, 0.40); l.shape = 'RECTANGLE'; l.size = BX1 - BX0 - 0.6; l.size_y = 0.02; o = bpy.data.objects.new('hylle%d' % k, l); bpy.context.scene.collection.objects.link(o); o.location = ((BX0 + BX1) / 2, Y1 - 0.31, z); o.rotation_euler = (math.radians(-20), 0, 0); o.visible_camera = o.visible_glossy = False; LY['hylle%d' % k] = o
    l = bpy.data.lights.new('skilt', 'AREA'); l.energy = 14; l.color = (1.0, 0.74, 0.46); l.shape = 'RECTANGLE'; l.size = 5.6; l.size_y = 0.06; o = bpy.data.objects.new('skilt', l); bpy.context.scene.collection.objects.link(o); o.location = (-0.4, Y1 - 0.42, H - 0.17); o.rotation_euler = (math.radians(20), 0, 0); o.visible_camera = o.visible_glossy = False; LY['skilt'] = o
    f = bpy.data.lights.new('fyll', 'AREA'); f.energy = 135; f.color = (1.0, 0.78, 0.56); f.size = 6; o = bpy.data.objects.new('fyll', f); bpy.context.scene.collection.objects.link(o); o.location = (0, 3.4, H - 0.3); o.visible_camera = False; o.visible_glossy = False; LY['fyll'] = o   # (the smoke and dust in the air, what a camera set for the room would lift)


def bygg():
    bpy.ops.wm.read_factory_settings(use_empty=True); MATS.clear(); hent(TING, FLATER); farger(); skall(); bar(); bakbar(); bord(); peis(); lamper(); vegger(); ute(); lys(); PB.shadow_bodies()
    for o in bpy.data.objects:   # (no light goes through glass as a shadow here, so the beer and the brandy would stand in the dark)
        if o.type == 'MESH' and o.data.materials and o.data.materials[0] in [C[k] for k in ('gk', 'gg', 'gb', 'gd', 'rav', 'gyllen', 'rodv', 'gronngl', 'blaagl')]: o.visible_shadow = False


def sitt(eye):
    """her own chair at the cards is not in her way: the eye is over her shoulder there (sit() in ui/09b-pub.js)"""
    for k, O in enumerate(KSTOL):
        for o in O: o.hide_render = eye == 'k%d' % k


def se(px=440, faces='f', samples=16, eye='bar'):
    os.makedirs(UT, exist_ok=True); bygg(); oppsett(samples, EXPO); sitt(eye)
    for f in faces.split(','): kamera(oye(eye), *SIDER[f]); bilde(os.path.join(UT, 'se_%s%s.jpg' % (f, '' if eye == 'bar' else '_' + eye)), px, px, 'JPEG', 92)


PXB = {'f': 1536, 'l': 1536, 'r': 1280, 'b': 1280, 'u': 768, 'd': 768}; PXK = {'f': 1024, 'l': 1024, 'r': 1024, 'b': 1024, 'u': 512, 'd': 1024}
def alt(eyes='bar,k1,k0,k2,k3', samples=28):
    """pub-<face>-<eye>.png, then the fire's share for each eye"""
    os.makedirs(UT, exist_ok=True); hjulbilde(); bygg(); oppsett(samples, EXPO)
    for e in eyes.split(','):
        sitt(e)
        for f in 'flrbud':
            p = os.path.join(UT, 'pub-%s-%s.png' % (f, e)); px = (PXB if e == 'bar' else PXK)[f]
            if not os.path.exists(p): kamera(oye(e), *SIDER[f]); bilde(p, px, px); print('FERDIG', p, flush=True)
    ild_andel(eyes.split(','))


def flekk(eyes='bar,k1,k0,k2,k3', samples=48):
    """what stands on the wall by the wheel, drawn again into the pictures there are (a new wheel does not need two hours of the whole room)"""
    import numpy as np
    bygg(); oppsett(samples, EXPO); sc = bpy.context.scene; r = WR + 0.34; Pk = [V((WC[0] + r * math.cos(k * math.pi / 12), q, WC[2] + r * math.sin(k * math.pi / 12))) for k in range(24) for q in (WC[1] - 0.1, Y1)]
    def les(p, w): i = bpy.data.images.load(p, check_existing=False); a = np.array(i.pixels[:], np.float32).reshape(w, w, 4); bpy.data.images.remove(i); return a
    for e in eyes.split(','):
        sitt(e)
        for f in SIDER:
            px = (PXB if e == 'bar' else PXK)[f]; cam = kamera(oye(e), *SIDER[f]); bpy.context.view_layer.update(); L = [cam.matrix_world.inverted() @ q for q in Pk]
            if min(-q.z for q in L) < 0.05: continue
            U = [(0.5 - q.x / q.z / 2, 0.5 - q.y / q.z / 2) for q in L]; x0, x1, y0, y1 = [min(max(v, 0), 1) for v in (min(u[0] for u in U), max(u[0] for u in U), min(u[1] for u in U), max(u[1] for u in U))]
            if x1 - x0 < 0.01 or y1 - y0 < 0.01: continue
            x0, x1, y0, y1 = [round(v * px) for v in (x0, x1, y0, y1)]; R = sc.render; R.use_border = True; R.use_crop_to_border = False; R.border_min_x, R.border_max_x, R.border_min_y, R.border_max_y = x0 / px, x1 / px, y0 / px, y1 / px
            p = os.path.join(UT, 'pub-%s-%s.png' % (f, e)); t = os.path.join(UT, 'flekk.png'); bilde(t, px, px); R.use_border = False; A, B = les(p, px), les(t, px); m = max(4, px // 90)
            w = lambda n, a, b: np.clip(np.minimum((np.arange(n) - a) / m if a else np.ones(n), (b - 1 - np.arange(n)) / m if b < n else np.ones(n)), 0, 1); K = (w(px, y0, y1)[:, None] * w(px, x0, x1)[None, :])[:, :, None]
            A[..., :3] = A[..., :3] * (1 - K) + B[..., :3] * K; i = bpy.data.images.new('ut', px, px); i.pixels[:] = A.ravel(); i.filepath_raw = p; i.file_format = 'PNG'; i.save(); bpy.data.images.remove(i); print('FLEKK', f, e, x0, x1, y0, y1, flush=True)


def ild_andel(eyes, px=160):
    """how much of the light on each face is the fire's, for every eye: six squares side by side"""
    import numpy as np
    sc = bpy.context.scene; bg = next(n for n in sc.world.node_tree.nodes if n.type == 'BACKGROUND'); sc.cycles.samples = 48; A = {}
    def les(n): p = os.path.join(UT, n + '.exr'); bilde(p, px, px, 'OPEN_EXR'); i = bpy.data.images.load(p, check_existing=False); a = np.array(i.pixels[:]).reshape(px, px, 4)[::-1, :, :3]; bpy.data.images.remove(i); return a @ np.array([0.2126, 0.7152, 0.0722])
    for e in eyes:
        sitt(e)
        for f in SIDER: kamera(oye(e), *SIDER[f]); A[e, f] = les('pall')
    bg.inputs[1].default_value = 0
    for n, l in LY.items():
        if n != 'ild': l.hide_render = True
    for m in ('perep', 'lampett', 'lysfl', 'husv'): nodes(C[m])[1].inputs['Emission Strength'].default_value = 0
    for e in eyes:
        S = []; sitt(e)
        for f in SIDER: kamera(oye(e), *SIDER[f]); S.append(np.clip(les('pild') / np.maximum(A[e, f], 1e-5), 0, 1))
        np.save(os.path.join(UT, 'pub-ild-%s.npy' % e), np.concatenate(S, 1).astype(np.float32)); print('FERDIG ild', e, flush=True)


def hjulbilde(px=1024, samples=48):
    """the wheel's face straight on, on white: the game multiplies it with the white face in the room's picture, so the light is the room's.
    Painted fields with a worn gold line between, the names along the radius, brass pegs with their shadows"""
    p = os.path.join(UT, 'pub-hjul.png')
    if os.path.exists(p): return
    os.makedirs(UT, exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True); MATS.clear(); hent(TING, FLATER); farger(); A = Acc('felt'); K = Acc('strek'); T = Acc('tekst'); tot = sum(w for _, w in PB.WHEEL); a = 0.0
    COL = {'tom': (0.070, 0.115, 0.155), 'rykte': (0.40, 0.185, 0.030), 'haill': (0.030, 0.165, 0.060), 'luksus': (0.62, 0.40, 0.06)}; M = {k: stoff(mat('felt_' + k, c), 'rough_wood', 0.5, c, var=0.10, keep=0.06, bump=0.15, rough=0.5, bevel=0) for k, c in COL.items()}
    gull = glatt(mat('gullstrek', (0.7, 0.5, 0.2)), (0.66, 0.44, 0.13), 0.5, bevel=0); krem = glatt(mat('krem', (0.9, 0.86, 0.7)), (0.80, 0.74, 0.58), 0.6, bevel=0); P = lambda r, t, z=0.0: V((r * math.sin(t), r * math.cos(t), z))
    for k, w in PB.WHEEL:
        s0, s1 = a, a + w / tot * 2 * math.pi; a = s1; n = max(3, int((s1 - s0) / math.radians(3)))
        for i in range(n): t0, t1 = s0 + (s1 - s0) * i / n, s0 + (s1 - s0) * (i + 1) / n; A.poly([P(0.05, t0), P(WR, t0), P(WR, t1), P(0.05, t1)], M[k], (0, 0, 1))
        e = P(1, s0); q = V((-e.y, e.x, 0)); K.poly([e * 0.07 - q * 0.003 + V((0, 0, 0.001)), e * WR - q * 0.004 + V((0, 0, 0.001)), e * WR + q * 0.004 + V((0, 0, 0.001)), e * 0.07 + q * 0.003 + V((0, 0, 0.001))], gull, (0, 0, 1))
        for c in ([s0] + [s0 + (s1 - s0) * j / 2 for j in (1,)] if s1 - s0 > 0.9 else [s0]): dreid('pinne', [(0.0, 0.034), (0.006, 0.032), (0.0085, 0.026), (0.0075, 0.0)], C['messing'], 18, P(WR - 0.032, c))
        m = (s0 + s1) / 2; er = P(1, m); up = V((-er.y, er.x, 0))
        lab = {'rykte': ('RYKTE', 0.105), 'haill': ('HAILL', 0.072)}.get(k)
        if lab: PB.text(T, lab[0], lab[1], krem, er * 0.375 + V((0, 0, 0.0012)), er, up)
        elif k == 'luksus': c = er * 0.44 + V((0, 0, 0.0012)); pt = [c + V((r * math.sin(m + math.pi + j * math.pi / 5), r * math.cos(m + math.pi + j * math.pi / 5), 0)) for j in range(10) for r in ((0.046 if j % 2 == 0 else 0.019),)]; [T.poly([c, pt[j], pt[(j + 1) % 10]], C['rod'], (0, 0, 1)) for j in range(10)]
        else:   # an empty field: a small painted anchor's ring, so it reads as a nought
            c = er * 0.40 + V((0, 0, 0.0012)); [T.poly([c + P(r_, j * math.pi / 16) for r_, j in ((0.030, i), (0.040, i), (0.040, i + 1), (0.030, i + 1))], krem, (0, 0, 1)) for i in range(32)]
    for r0, r1 in ((WR - 0.062, WR - 0.057), (0.135, 0.14), (WR - 0.007, WR)): [K.poly([P(r0, j * math.pi / 60, 0.0016), P(r1, j * math.pi / 60, 0.0016), P(r1, (j + 1) * math.pi / 60, 0.0016), P(r0, (j + 1) * math.pi / 60, 0.0016)], gull, (0, 0, 1)) for j in range(120)]
    ferdig(A, 3, lambda p, n, m: 0.86 + 0.14 * smooth((p.length - 0.1) / 0.2)); [ferdig(x) for x in (K, T)]
    sc = oppsett(samples, 0.0, 'None'); sc.view_settings.view_transform = 'Standard'; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (1, 1, 1, 1); bg.inputs[1].default_value = 1.02
    l = bpy.data.lights.new('sol', 'SUN'); l.energy = 0.75; l.angle = 0.15; o = bpy.data.objects.new('sol', l); sc.collection.objects.link(o); o.rotation_euler = (math.radians(-35), math.radians(-25), 0)
    cam = kamera((0, 0, 2)); cam.rotation_euler = (0, 0, 0); cam.data.type = 'ORTHO'; cam.data.ortho_scale = 2 * WR; bilde(p, px, px); print('FERDIG hjul', flush=True)


def dybde(limit=1.0):
    """what the people can be behind, as triangles in the game's frame (millimetres, 16 bits): its depth is drawn before them"""
    import numpy as np, struct
    bygg(); dg = bpy.context.evaluated_depsgraph_get(); VV, FF = [], []; n0 = 0; tot = 0
    for o in dict.fromkeys(FORAN):
        if o is None or o.type != 'MESH': continue
        k = len(o.data.polygons); tri = sum(len(p.vertices) - 2 for p in o.data.polygons); tot += tri; c = bpy.data.objects.new('d', o.data.copy()); bpy.context.scene.collection.objects.link(c); c.matrix_world = o.matrix_world
        w = c.modifiers.new('w', 'WELD'); w.merge_threshold = 0.0006; size = max(o.dimensions); want = max(16, min(tri, int(limit * (22 + 95 * min(size, 2.2)))))
        if o.name.startswith('stol'): want = tri   # (a chair is of separate boards: made simpler, every other triangle went and the back stood as saw teeth on the one who sits in it)
        if tri > want: d = c.modifiers.new('d', 'DECIMATE'); d.ratio = want / tri
        t = c.modifiers.new('t', 'TRIANGULATE'); bpy.context.view_layer.update(); dg.update(); e = c.evaluated_get(dg); me = e.to_mesh(); P = np.array([c.matrix_world @ v.co for v in me.vertices]).reshape(-1, 3); F = np.array([list(p.vertices) for p in me.polygons]).reshape(-1, 3)
        VV.append(np.stack([P[:, 0], P[:, 2], -P[:, 1]], 1)); FF.append(F + n0); n0 += len(P); e.to_mesh_clear(); bpy.data.objects.remove(c)
    P = np.concatenate(VV); F = np.concatenate(FF); Q = np.round(P * 1000).astype(np.int32); Q, ix = np.unique(Q, axis=0, return_inverse=True); F = ix.reshape(-1)[F]; F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]; assert len(Q) < 65536 and abs(Q).max() < 32768
    os.makedirs(DATA, exist_ok=True); p = os.path.join(DATA, 'pub-dybde.bin'); open(p, 'wb').write(struct.pack('<II', len(Q), len(F)) + Q.astype('<i2').tobytes() + F.astype('<u2').tobytes()); print('DYBDE %d ting, %d av %d trekanter, %d punkter, %.0f KB' % (len(VV), len(F), tot, len(Q), os.path.getsize(p) / 1024))


if __name__ == '__main__':
    a = sys.argv[1:]
    if a and a[0] == 'se': se(int(a[1]) if len(a) > 1 else 440, a[2] if len(a) > 2 else 'f', int(a[3]) if len(a) > 3 else 16, a[4] if len(a) > 4 else 'bar')
    if a and a[0] == 'alt': alt(*a[1:2])
    if a and a[0] == 'hjul': hjulbilde()
    if a and a[0] == 'dybde': dybde(float(a[1]) if len(a) > 1 else 1.0)
    if a and a[0] == 'flekk': flekk(*a[1:2])
