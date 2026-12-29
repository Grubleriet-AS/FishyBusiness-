# How richly the open vectors draw a harbour, in 2 x 2 km round 31 of them: quays and piers, breakwaters, buildings (and how many have a
# height) and roads in Overture Maps. The game's harbours in 3D are built from just this (tools/map/vectors.py), so it is what a coast can look like.
#   python3 tools/verden/havner.py    prints the table and draws docs/planer/verden/havner.jpg (a few minutes, needs matplotlib)
import collections, math, os, pickle, sys, concurrent.futures as cf, felles as F
H = {'Husøy NO': (17.688, 69.543), 'Myre NO': (15.093, 68.913), 'Egersund NO': (5.998, 58.452), 'Húsavík IS': (-17.345, 66.046), 'Klaksvík FO': (-6.59, 62.226), 'Peterhead UK': (-1.777, 57.502), 'Newlyn UK': (-5.547, 50.103), 'Killybegs IE': (-8.443, 54.634),
     'Hanstholm DK': (8.597, 57.123), 'Smögen SE': (11.224, 58.354), 'Le Guilvinec FR': (-4.285, 47.796), 'Burela ES': (-7.36, 43.66), 'Peniche PT': (-9.375, 39.355), 'Mazara IT': (12.588, 37.647), 'Lunenburg CA': (-64.31, 44.375), 'Gloucester US': (-70.657, 42.611),
     'Homer US': (-151.42, 59.603), 'Paita PE': (-81.11, -5.085), 'San Antonio CL': (-71.615, -33.583), 'Essaouira MA': (-9.773, 31.51), 'Kayar SN': (-17.121, 14.918), 'Tema GH': (0.012, 5.642), 'Kalk Bay ZA': (18.449, -34.129), 'Muttrah OM': (58.566, 23.622),
     'Negombo LK': (79.832, 7.205), 'General Santos PH': (125.15, 6.06), 'Vung Tau VN': (107.09, 10.36), 'Kesennuma JP': (141.58, 38.9), 'Jumunjin KR': (128.822, 37.893), 'Lyttelton NZ': (172.72, -43.606), 'Port Lincoln AU': (135.87, -34.725)}
BOX = {k: (x - 1 / (111.3 * math.cos(math.radians(y))), y - 1 / 111.3, x + 1 / (111.3 * math.cos(math.radians(y))), y + 1 / 111.3) for k, (x, y) in H.items()}
SHOW = ['Myre NO', 'Peterhead UK', 'Húsavík IS', 'Gloucester US', 'Kesennuma JP', 'Negombo LK']; MOLE = ('breakwater', 'groyne'); QUAY = ('pier', 'quay', 'dock')
def hit(b, q): return b[2] >= q[0] and b[0] <= q[2] and b[3] >= q[1] and b[1] <= q[3]
def rows(typ, cols, keep=H):
    import pyarrow as pa, pyarrow.compute as pc
    p = os.path.join(F.CACHE, f'havn-{typ.split("=")[-1]}-{len(keep)}.pkl')
    if os.path.exists(p): return pickle.load(open(p, 'rb'))
    with cf.ThreadPoolExecutor(24) as ex: fs = list(ex.map(F.opened, F.listing(typ)))
    def rd(f):
        m = f[3]; nm = [m.schema.column(i).path for i in range(m.num_columns)]; ix = [nm.index('bbox.' + q) for q in ('xmin', 'ymin', 'xmax', 'ymax')]; W = {}
        for g in range(m.num_row_groups):
            s = [m.row_group(g).column(i).statistics for i in ix]; w = [h for h in keep if hit((s[0].min, s[1].min, s[2].max, s[3].max), BOX[h])]
            if w: W[g] = w
        o = []
        for g, t in zip(W, F.groups(f, ['bbox'] + cols, W, 4)):
            b = t['bbox']; c = lambda n: pc.struct_field(b, n)
            for h in W[g]:
                q = BOX[h]; k = pc.and_(pc.and_(pc.greater_equal(c('xmax'), q[0]), pc.less_equal(c('xmin'), q[2])), pc.and_(pc.greater_equal(c('ymax'), q[1]), pc.less_equal(c('ymin'), q[3]))); o += [(h, *r) for r in zip(*(t.filter(k)[n].to_pylist() for n in cols))]
        return o
    with cf.ThreadPoolExecutor(12) as ex: R = [x for o in ex.map(rd, fs) for x in o]
    os.makedirs(F.CACHE, exist_ok=True); pickle.dump(R, open(p, 'wb')); return R
def draw(I, B, V):
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    from shapely import from_wkb, box
    L = rows('theme=base/type=land', ['geometry', 'class', 'subtype'], SHOW); f, ax = plt.subplots(2, 3, figsize=(15, 10.6), facecolor='white'); parts = lambda g: getattr(g, 'geoms', [g])
    for a, h in zip(ax.flat, SHOW):
        b = BOX[h]; a.set_facecolor('#a9cfe0'); a.set_xlim(b[0], b[2]); a.set_ylim(b[1], b[3]); a.set_aspect(1 / math.cos(math.radians(H[h][1]))); a.set_xticks([]); a.set_yticks([]); n = collections.Counter()
        def fill(g, c): [a.fill(*p.exterior.xy, color=c, lw=0) for p in parts(g) if p.geom_type == 'Polygon']
        def line(g, c, w): [a.plot(*p.xy, color=c, lw=w) for p in parts(g) if p.geom_type == 'LineString']
        for x, g, c, s in L:
            if x == h and (s == 'land' or c in ('island', 'islet', 'land')): fill(from_wkb(g).intersection(box(*b)), '#e9e4d4')
        for x, g, s in V:
            if x == h and s == 'road': line(from_wkb(g), '#b9b29c', .7)
        for x, g, *_ in B:
            if x == h: fill(from_wkb(g), '#8d8370'); n['b'] += 1
        for x, g, c in I:
            if x == h and c in QUAY + MOLE: m = c in MOLE; n[m] += 1; g = from_wkb(g); (fill(g, '#333333' if m else '#c2452d') if 'Polygon' in g.geom_type else line(g, '#333333' if m else '#c2452d', 2.6))
        a.set_title(f'{h[:-3]} ({h[-2:]}): {n[False]} kaier og brygger, {n[True]} moloer, {n["b"]} bygg', fontsize=12)
    f.suptitle(f'Åpne kartdata (Overture {F.RELEASE}), 2 × 2 km. Rødt: kaier og brygger. Svart: moloer.', fontsize=14); f.tight_layout(rect=(0, 0, 1, .965), h_pad=2); f.savefig(os.path.join(F.DOC, 'havner.jpg'), dpi=80, pil_kwargs=dict(quality=82))
if __name__ == '__main__':
    I = rows('theme=base/type=infrastructure', ['geometry', 'class']); B = rows('theme=buildings/type=building', ['geometry', 'height', 'num_floors']); V = rows('theme=transportation/type=segment', ['geometry', 'subtype'])
    for h in H:
        k = [c for x, _, c in I if x == h]; b = [(a, c) for x, _, a, c in B if x == h]; print(f'| {h[-2:]} | {h[:-3]} | {sum(c in QUAY for c in k)} | {sum(c in MOLE for c in k)} | {len(b)} | {100 * sum(a is not None or c is not None for a, c in b) / max(1, len(b)):.0f} | {sum(x == h for x, *_ in V)} |')
    draw(I, B, V)
