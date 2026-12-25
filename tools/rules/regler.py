# The rules' map data for the game (R1 of the rules plan, 04.10.2026): src/data/rules.json in the game's frame (UTM 33 in km,
# tools/map/frame.py), from the sources tools/rules/fetch.py keeps in tools/rules/cache/.
#  - bl, blin: the baseline along the mainland (Kartverket) and the area inside it, closed far inland through Sweden, Finland and
#    Russia, so a point in the sea is inside the baseline when it is in blin. The distance to the baseline from outside gives every
#    zone (1, 2, 4, 6, 10, 12, 24 nm); nm holds the lines to draw (the official ones, and 2 nm drawn here from the baseline).
#  - zones: the sea inside the closing lines across the fjords, from the game's own land (land200, 200 m): the lines are walls, the
#    sea is split where they cross it, and a part of the sea is inside a kind of line when the open sea cannot be reached without
#    crossing a line of that kind. Kinds: F the fjord lines for coastal cod (layer 2), O the outer limit of the Oslo fjord (38),
#    and B the parts inside the fjord lines on the outer side of a hook line in Finnmark (5), free of the hook limit in winter. Each zone: its kinds and the lines round it, its rings drawn through
#    the land halfway to the sea outside (the land does not count, only the sea), and the corners by the lines put on the lines.
#    (The lines for saithe seine, layer 4, are left out: the game has no seine.)
#  - L: the regulation layers that concern the game (KEEP below), with their texts. Areas that follow the shore in detail are drawn the same way
#    through the land (from the game's 25 m land, at 50 m), so they keep their edges across the sea and lose the shore's detail.
#  - hom, lok: the main statistics areas and the locations (from 2018), for the landing notes.
#  - sea, shelf (H1b R4, 04.11.2026): the zones off the coast (Norway's, the neighbours', the international waters) and Norway's
#    continental shelf, see seas() below.
#  - skag (Ø10, 07.11.2026): the Skagerrak of the cod regulation, see skagerrak() below.
#  - lokal (steg 278, 22.12.2026): the fjords where a local regulation bans snurrevad, made by lokal.py from the lines in the regulations.
# Coordinates: in units of 10 m, every ring or line as [x0, y0, dx1, dy1, ...].
#   python3 tools/rules/regler.py [map dir]      (default tools/map/out/game, else the newest kart- release through game.py)
#   python3 tools/rules/regler.py --skag         only skag, put into the rules.json there is (after fetch.py --skag), the rest untouched
import os, re, sys, json, time, math, datetime, numpy as np, shapely, contourpy
from PIL import Image, ImageDraw
from shapely.geometry import shape, LineString, MultiLineString, Polygon, MultiPolygon, Point
from scipy import ndimage
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); CACHE = os.path.join(HERE, 'cache')
sys.path.insert(0, os.path.join(ROOT, 'tools', 'map')); import pack
OUT = os.environ.get('KYST_RULES') or os.path.join(ROOT, 'src', 'data', 'rules.json')
E0, N1, U = -250000.0, 8050000.0, 0.01     # the frame (frame.py) and the unit of the coordinates in km
NM = 1.852
def to_frame(g): return shapely.transform(g, lambda c: np.column_stack([(c[:, 0] - E0) / 1000, (N1 - c[:, 1]) / 1000]))
def enc(coords):
    q = np.round(np.asarray(coords)[:, :2] / U).astype(np.int64); d = np.vstack([q[:1], np.diff(q, axis=0)])
    keep = np.ones(len(d), bool); keep[1:] = np.any(d[1:] != 0, axis=1); return d[keep].ravel().tolist()
def rings(g):
    out = []
    for p in getattr(g, 'geoms', [g]):
        if p.is_empty or p.geom_type != 'Polygon': continue
        out.append([enc(p.exterior.coords)] + [enc(r.coords) for r in p.interiors])
    return out
def lines(g): return [enc(l.coords) for l in getattr(g, 'geoms', [g]) if l.geom_type == 'LineString' and not l.is_empty]
# ---------- the game's land: land200 over everything, the 25 m mask where there are tiles ----------
class Land:
    def __init__(s, d):
        s.d = d; s.man = json.load(open(os.path.join(d, 'manifest.json'))); s.heads = {}
        s.L200, _ = pack.read_layer(d, 'land200'); s.L200 = s.L200 > 0
    def head(s, p):
        if p['file'] not in s.heads:
            data = open(os.path.join(s.d, p['file']), 'rb').read(); hl = int.from_bytes(data[4:8], 'little'); s.heads[p['file']] = (json.loads(data[8:8 + hl]), data, 8 + hl)
        return s.heads[p['file']]
    # water (True) over a box in km at cell c (0.2 from land200, 0.05 from the 25 m mask: water when any of the four is water)
    def water(s, x0, y0, x1, y1, c):
        if c >= 0.2:
            i0, j0, i1, j1 = int(x0 / 0.2), int(y0 / 0.2), int(math.ceil(x1 / 0.2)), int(math.ceil(y1 / 0.2))
            return ~s.L200[j0:j1, i0:i1], i0 * 0.2, j0 * 0.2
        L = s.man['layers']['mask']; n = L['n']; k = round(c / L['c'])
        i0, j0 = int(x0 / c) * k, int(y0 / c) * k; i1, j1 = int(math.ceil(x1 / c)) * k, int(math.ceil(y1 / c)) * k
        M = np.repeat(np.repeat(s.L200[j0 // 8:(j1 + 7) // 8, i0 // 8:(i1 + 7) // 8], 8, 0), 8, 1)
        M = M[j0 - (j0 // 8) * 8:, i0 - (i0 // 8) * 8:][:j1 - j0, :i1 - i0].astype(np.uint8).copy()   # land200 where no tile has the mask
        for p in s.man['packs']:
            if p['kind'] != 'sim' or not p['box']: continue
            bx = p['box']
            if bx[2] <= x0 or bx[0] >= x1 or bx[3] <= y0 or bx[1] >= y1: continue
            head, data, at = s.head(p)
            for l, bx_, by_, off, ln, *_ in head['blocks']:
                if l != 'mask': continue
                gi, gj = bx_ * n, by_ * n
                if gi + n <= i0 or gi >= i1 or gj + n <= j0 or gj >= j1: continue
                import zlib
                blk = np.frombuffer(zlib.decompress(data[at + off:at + off + ln], -15), np.uint8).reshape(n, n)
                a0, b0 = max(gi, i0), max(gj, j0); a1, b1 = min(gi + n, i1), min(gj + n, j1)
                M[b0 - j0:b1 - j0, a0 - i0:a1 - i0] = blk[b0 - gj:b1 - gj, a0 - gi:a1 - gi] > 0
        ny, nx = M.shape[0] // k, M.shape[1] // k
        W = (M[:ny * k, :nx * k].reshape(ny, k, nx, k) == 0).any(axis=(1, 3))
        return W, i0 // k * c, j0 // k * c
# a class per cell of the sea, the land given the class of the nearest sea, and the polygon of one class traced and simplified
def spread(W, cls):
    idx = ndimage.distance_transform_edt(~W, return_distances=False, return_indices=True)
    return cls[idx[0], idx[1]]
def trace(mask, ox, oy, c, tol):
    z = np.pad(mask.astype(np.float32), 1)
    gen = contourpy.contour_generator(z=z, fill_type=contourpy.FillType.OuterOffset, line_type=contourpy.LineType.Separate)
    pts, offs = gen.filled(0.5, 1.5); polys = []
    for P, O in zip(pts, offs):
        rr = [P[O[i]:O[i + 1]] for i in range(len(O) - 1)]
        rr = [np.column_stack([ox + (r[:, 0] - 0.5) * c, oy + (r[:, 1] - 0.5) * c]) for r in rr if len(r) >= 4]
        if rr: polys.append(Polygon(rr[0], rr[1:]))
    g = shapely.union_all([p.buffer(0) for p in polys]) if polys else Polygon()
    return g.simplify(tol, preserve_topology=True)
# the corners of g within d of the lines put on them, so the edges across the sea lie on the lines
def snap(g, ln, d):
    if ln is None or ln.is_empty: return g
    def f(c):
        P = shapely.points(c); dist = shapely.distance(P, ln); near = dist < d
        if near.any():
            q = shapely.get_point(shapely.shortest_line(P[near], ln), 1)
            c = c.copy(); c[near] = shapely.get_coordinates(q)
        return c
    return shapely.transform(g, f).buffer(0)
# ---------- the sources ----------
def gml(path):
    t = open(path, encoding='utf8').read(); out = []
    for m in re.finditer(r'<gml:featureMember>(.*?)</gml:featureMember>', t, re.S):
        b = m.group(1); ty = re.search(r'<app:(\w+) gml:id', b).group(1)
        land = re.search(r'<app:land>([^<]*)', b); zone = re.search(r'<app:soneNautisk>([^<]*)', b)
        parts = [np.array(p.split(), float).reshape(-1, 2) for p in re.findall(r'<gml:posList[^>]*>([^<]*)', b)]
        out.append(dict(type=ty, land=land and land.group(1), zone=zone and zone.group(1), parts=parts))
    return out
def mainland(parts):   # the mainland's lines (Svalbard, Jan Mayen and Bouvet lie outside 57-72 N in the frame's terms)
    return [p for p in parts if len(p) > 1 and 6400e3 < p[:, 1].mean() < 7990e3 and -150e3 < p[:, 0].mean() < 1200e3]
def baseline(G):
    pts = []
    for f in G:
        if f['type'] == 'Grunnlinje' and f['land'] == 'NO': pts += mainland(f['parts'])
    L = shapely.line_merge(MultiLineString([LineString(p) for p in pts])); return to_frame(L)
def official_nm(G):
    out = {}
    for f in G:
        k = {'Territorialgrense': '12', 'YttergrenseTilstøtendeSone': '24'}.get(f['type']) or (f['zone'] if f['type'] == 'LovVirkeområdeGrense' else None)
        if not k: continue
        ls = [LineString(p) for p in mainland(f['parts'])]
        if ls: out.setdefault(k, []).extend(ls)
    return {k: to_frame(shapely.line_merge(MultiLineString(v))) for k, v in out.items()}
def fd(lid, service='fiske'):
    d = json.load(open(os.path.join(CACHE, f'fd-{service}-{lid}.geojson')))
    return [(to_frame(shape(x['geometry'])), x['properties']) for x in d['features'] if x.get('geometry')]
# ---------- the attributes kept ----------
SKIP = re.compile(r'^(objectid.*|globalid|iid|id|uuid|shape.*|st_.*|geom.*|.*_count|symbol|areal.*|kystkontur_lengde|sjoareal|i_bruk_av.*|jmelding_id|esri_oid|'
                  r'gmlid|creator_uuid|last_modified_by|create_date|modify_date|end_date|keep_history.*|is_active.*|config|erstatt.*|vurderes.*|'
                  r'bounds_bbox|stengt|type|kat_omraade|kat_ordning|kat_arttype|fmelding_id|jmelding_erstat.*|paragrafantall|omraade_stengt|label)$', re.I)
# the WFS (fetch.py's fallback) names the same fields otherwise
REN = {'Navn': 'navn', 'Beskrivelse': 'beskrivelse', 'Type_': 'type_text', 'Ordning': 'kat_ordning_text', 'Fiskeart': 'kat_arttype_text',
       'J-melding_url': 'url', 'J-melding__gjelder_fra_': 'jmelding_fra_dato', 'J-melding__gjelder_til_': 'jmelding_til_dato', 'Område': 'kat_omraade_text',
       'Paragraf': 'paragraf', 'Stengt_dato': 'stengt_dato', 'Stengt_': 'stengt_text'}
def attrs(p):
    a = {}
    for k, v in p.items():
        k = REN.get(k, k)
        if v in ('None', 'null'): continue
        if isinstance(v, str) and re.fullmatch(r'\d\d\.\d\d\.\d{4}', v): v = f'{v[6:]}-{v[3:5]}-{v[:2]}'
        if v is None or v == '' or SKIP.match(k): continue
        if isinstance(v, str):
            m = re.search(r'href=\\?"([^"\\]+)', v)
            if m: v = m.group(1)
            v = re.sub(r'<[^>]+>', ' ', v).strip()
            if re.fullmatch(r'\d{12,13}', v): v = int(v)
        if isinstance(v, (int, float)) and re.search(r'dato|tid_start|tid_stopp|gjelder', k) and abs(v) > 1e11:
            v = datetime.datetime.fromtimestamp(v / 1000, datetime.timezone.utc).date().isoformat()
        if isinstance(v, str) and len(v) > 700: v = v[:700] + '…'
        a[k] = v
    return a
# ---------- the parts ----------
def inside_baseline(bl):
    c = list(bl.coords)
    if c[0][1] < c[-1][1]: c = c[::-1]   # from Sweden (south) to Russia (north)
    s, e = c[0], c[-1]
    ring = c + [(e[0] + 400, e[1]), (e[0] + 400, s[1] + 300), (s[0] + 150, s[1] + 300), (s[0] + 150, s[1])]
    return Polygon(ring).buffer(0)
def nm_lines(bl, blin, official):
    out = {k: lines(v) for k, v in official.items()}
    for k in (2,):
        b = shapely.union_all([blin, bl.buffer(k * NM, quad_segs=16)]).exterior
        keep = shapely.distance(shapely.points(np.array(b.coords)), bl) < k * NM + 0.05
        segs, cur = [], []
        for pt, kp in zip(b.coords, keep):
            if kp: cur.append(pt)
            elif len(cur) > 1: segs.append(LineString(cur)); cur = []
            else: cur = []
        if len(cur) > 1: segs.append(LineString(cur))
        out[str(k)] = lines(MultiLineString(segs).simplify(0.02))
    return out
KINDS = {'F': (2, 'fjordlinje'), 'K': (5, 'krok'), 'O': (38, 'Oslofjorden')}
# the lines as walls in the sea W (cells of c km from ox, oy); each wall cell knows its line. A line ends on a point of land that the
# 200 m land may not have (a holm, a narrow sound filled in or bridged): each end goes on in the line's direction until it reaches land,
# at least 0.2 km and at most 2.5 km
def walls(L, W, ox, oy, c):
    wall = np.full(W.shape, -1, np.int32); ny, nx = W.shape; geo = []; wk = np.zeros(W.shape, np.uint8); kb = {}
    # the big land (20 km² or more): a line that ends on a holm or a skerry (Akanes – Gisløy) goes on to the nearest big land, since the
    # regulation closes the fjord with the line and the coast, and the sounds through the skerries behind the holm are not the open sea
    ll, nl = ndimage.label(~W, structure=np.ones((3, 3))); sz = np.bincount(ll.ravel()) * c * c; sz[0] = 0
    big = sz[ll] >= 20; _, bidx = ndimage.distance_transform_edt(~big, return_indices=True)
    def to_big(e):
        j, i = cell(*e); r = max(1, int(0.6 / c))
        if big[max(0, j - r):j + r + 1, max(0, i - r):i + r + 1].any(): return None
        bj, bi = bidx[0][j, i], bidx[1][j, i]; q = np.array([ox + (bi + 0.5) * c, oy + (bj + 0.5) * c])
        return q if np.hypot(*(q - e)) < 8 else None
    cell = lambda x, y: (min(ny - 1, max(0, int((y - oy) / c))), min(nx - 1, max(0, int((x - ox) / c))))
    def reach(e, d):
        d = d / (np.hypot(*d) or 1)
        for t in np.arange(0.025, 2.5, 0.025):
            q = e + d * t
            if t >= 0.2 and not W[cell(*q)]: return q + d * 0.1
        return e + d * 2.5
    for n, (k, i, l, p) in enumerate(L):
        a = np.array(l.coords)
        a = np.vstack([reach(a[0], a[0] - a[1])[None], a, reach(a[-1], a[-1] - a[-2])[None]])
        segs = [(a[q], a[q + 1]) for q in range(len(a) - 1)]
        t = to_big(np.array(l.coords[0]))
        if t is not None: segs.append((t, np.array(l.coords[0])))   # oriented as the line runs, so its sides stay the line's sides
        t = to_big(np.array(l.coords[-1]))
        if t is not None: segs.append((np.array(l.coords[-1]), t))
        geo.append(segs)
        for A, B in segs:
            a = np.array([A, B]); q = 0
            s = max(2, int(np.hypot(*(a[q + 1] - a[q])) / (c * 0.25)))
            xs = np.linspace(a[q][0], a[q + 1][0], s); ys = np.linspace(a[q][1], a[q + 1][1], s)
            ii = ((xs - ox) / c).astype(int); jj = ((ys - oy) / c).astype(int)
            for di, dj in ((0, 0), (1, 0), (0, 1)):   # 4-connected sea cannot slip past
                wall[np.clip(jj + dj, 0, ny - 1), np.clip(ii + di, 0, nx - 1)] = n
                wk[np.clip(jj + dj, 0, ny - 1), np.clip(ii + di, 0, nx - 1)] |= kb.setdefault(k, 1 << len(kb))
    return wall, geo, wk, kb
def zones(land, groups):
    out, info = [], []
    for kinds in groups:
        L = []
        for k in kinds:
            for i, (g, p) in enumerate(fd(KINDS[k][0])):
                for l in getattr(g, 'geoms', [g]): L.append((k, i, l, p))
        x0, y0, x1, y1 = shapely.union_all([l for _, _, l, _ in L]).bounds; m = 40
        W, ox, oy = land.water(max(0, x0 - m), max(0, y0 - m), x1 + m, y1 + m, 0.2); c = 0.2
        wall, geo, wk, kb = walls(L, W, ox, oy, c)
        sea = W & (wall < 0)
        lab, nl = ndimage.label(sea)
        sizes = np.bincount(lab.ravel()); sizes[0] = 0; ocean = int(sizes.argmax())
        # the parts of the sea next to each wall, and on which side of its line each lies (by the nearest piece of the line). Small
        # pockets the wall cut off (under 3 km²) are one with the biggest part on the same side of the same line; parts meet across a
        # line where the same wall cell has them on its two sides
        # (only the cells right next to a wall, so no cell sees past another line where two lines cross; the cells where lines of two
        # kinds lie on each other are left out, and the 3 x 3 blocks of a wall pair the parts on its two sides)
        one = np.isin(wk, [1, 2, 4, 8])
        js, is_ = np.nonzero((wall >= 0) & one); wn = wall[js, is_]; widx = (js // 3) * 100000 + is_ // 3
        rows = []
        for dj, di in ((-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (1, 1), (-1, 1), (1, -1)):
            qj, qi = np.clip(js + dj, 0, W.shape[0] - 1), np.clip(is_ + di, 0, W.shape[1] - 1); a = lab[qj, qi]; ok = a > 0
            for n in np.unique(wn[ok]):
                sel = ok & (wn == n); P0 = np.array([g[0] for g in geo[n]]); P1 = np.array([g[1] for g in geo[n]])
                Q = np.column_stack([ox + (qi[sel] + 0.5) * c, oy + (qj[sel] + 0.5) * c]); D = P1 - P0
                t = np.clip(((Q[:, None, :] - P0[None]) * D[None]).sum(2) / np.maximum((D * D).sum(1), 1e-12)[None], 0, 1)
                near = P0[None] + t[..., None] * D[None]; k = np.argmin(((Q[:, None, :] - near) ** 2).sum(2), axis=1)
                side = (D[k, 0] * (Q[:, 1] - P0[k, 1]) - D[k, 1] * (Q[:, 0] - P0[k, 0]) > 0).astype(np.int64)
                rows.append(np.column_stack([widx[sel], np.full(sel.sum(), n), a[sel], side]))
        R4 = np.unique(np.vstack(rows), axis=0) if rows else np.zeros((0, 4), np.int64)
        area = sizes * c * c
        par = list(range(nl + 1))
        def find(a, par=par):
            while par[a] != a: par[a] = par[par[a]]; a = par[a]
            return a
        by_line = {}
        for w_, n, x, sd in R4: by_line.setdefault(int(n), ([], []))[int(sd)].append(int(x))
        by_line = {n: (sorted(set(a)), sorted(set(b))) for n, (a, b) in by_line.items()}
        for n, grps in by_line.items():
            for g in grps:
                if not g: continue
                big = max(g, key=lambda x: area[x])
                for x in g:
                    if x != big and area[x] < 3: par[find(x)] = find(big)
        root = lambda x: find(x)
        cross = set()
        order = np.lexsort((R4[:, 1], R4[:, 0])); R4 = R4[order]
        cuts = np.flatnonzero(np.diff(R4[:, 0]) | np.diff(R4[:, 1])) + 1
        for grp in np.split(R4, cuts):
            if not len(grp): continue
            n = int(grp[0, 1]); A = {root(int(x)) for x, sd in grp[:, 2:] if sd == 0}; B = {root(int(x)) for x, sd in grp[:, 2:] if sd == 1}
            ks = kb[L[n][0]]
            for a in A:
                for b in B:
                    if a != b: cross.add((ks, min(a, b), max(a, b), n))
        cross = sorted(cross)
        touched = sorted({root(x) for sa, sb in by_line.values() for x in sa + sb} - {root(ocean)})
        # a part is inside the kind k when the open sea is out of reach without crossing a line of kind k (F and O; the hook lines K are
        # walls, and B marks the parts inside the fjord lines on the outer side of a hook line, which are free of the hook limit from
        # 1 November to 30 April: høstingsforskriften § 33 andre ledd. The outer side is the one nearer the baseline, since a hook line
        # need not close its fjord on its own: Porsangerfjorden's runs to Magerøya, and Magerøysundet stays open behind it)
        flags = {x: '' for x in touched}
        for k in [k for k in kinds if k != 'K']:
            pk = list(range(nl + 1))
            def fk(a):
                while pk[a] != a: pk[a] = pk[pk[a]]; a = pk[a]
                return a
            for ks, a, b, n in cross:
                if not ks & kb.get(k, 0): pk[fk(a)] = fk(b)
            for x in touched:
                if fk(x) != fk(root(ocean)): flags[x] += k
        if 'K' in kinds:
            blg = baseline(gml(os.path.join(CACHE, 'nmg-25833.gml')))
            for n, (sa, sb) in by_line.items():
                if L[n][0] != 'K': continue
                A = np.array(L[n][2].coords); mid = len(A) // 2; d = A[mid] - A[mid - 1]; d = d / (np.hypot(*d) or 1); m = (A[mid] + A[mid - 1]) / 2
                nrm = np.array([-d[1], d[0]]); pa, pb = m + nrm * 2, m - nrm * 2
                sgn = lambda q: int(d[0] * (q[1] - A[mid - 1][1]) - d[1] * (q[0] - A[mid - 1][0]) > 0)
                outer = sgn(pa) if shapely.distance(shapely.Point(*pa), blg) < shapely.distance(shapely.Point(*pb), blg) else sgn(pb)
                for x in (sa, sb)[outer]:
                    r = root(x)
                    if r in flags and 'F' in flags[r] and 'B' not in flags[r]: flags[r] += 'B'
        # the class of every cell: the part's root for parts inside something, 0 for the sea outside, and the land as its nearest sea
        R = np.array([find(x) for x in range(nl + 1)], np.int32); RL = R[lab]; RL[lab == 0] = 0
        keepn = {x for x in touched if flags[x]}
        cls = np.where(np.isin(RL, list(keepn)), RL, 0).astype(np.int32)
        known = sea & ((cls > 0) | (RL == root(ocean)) | ~np.isin(RL, touched))
        C = spread(known, cls)
        allL = shapely.union_all([l for _, _, l, _ in L])
        for x in sorted(keepn):
            js, is_ = np.nonzero(C == x)
            if not len(js): continue
            j0, j1, i0, i1 = max(0, js.min() - 2), js.max() + 3, max(0, is_.min() - 2), is_.max() + 3
            g = trace(C[j0:j1, i0:i1] == x, ox + i0 * c, oy + j0 * c, c, 0.12)
            g = snap(g, allL, 0.45)
            ln = sorted({n for n, (sa, sb) in by_line.items() if x in [root(y) for y in sa + sb]})
            refs = [f'{L[n][0]}{L[n][1]}' for n in ln]
            area = float(np.count_nonzero(RL == x)) * c * c
            out.append(dict(f=flags[x], l=refs, km2=round(area, 1), r=rings(g)))
            info.append((flags[x], refs, round(area), shapely.get_num_coordinates(g)))
    return out, info
# the areas that follow the shore: the sea inside (cell centres in the polygon) and the land given to the nearest sea's side
def raster(g, ox, oy, c, shape):
    im = Image.new('1', (shape[1], shape[0]), 0); d = ImageDraw.Draw(im)
    tf = lambda r: [((x - ox) / c - 0.5, (y - oy) / c - 0.5) for x, y in r.coords]
    for p in getattr(g, 'geoms', [g]):
        if p.geom_type != 'Polygon' or p.is_empty: continue
        d.polygon(tf(p.exterior), fill=1)
        for h in p.interiors: d.polygon(tf(h), fill=0)
    return np.array(im, bool)
def through_land(land, g, tol=0.04):
    x0, y0, x1, y1 = g.bounds; m = 3; c = 0.05 if (x1 - x0) * (y1 - y0) < 150 * 150 else 0.1
    W, ox, oy = land.water(max(0, x0 - m), max(0, y0 - m), x1 + m, y1 + m, c)
    inn = W & raster(g, ox, oy, c, W.shape)
    # the sea just outside the polygon along its shore is where the game's shore and the source's disagree: it counts as land
    near = ndimage.binary_dilation(inn, iterations=max(1, round(0.08 / c)))
    K = W & ~(near & ~inn)
    C = spread(K, inn.astype(np.int32)); h = trace(C == 1, ox, oy, c, tol); h = snap(h, g.boundary, 2 * c)
    # how well it holds: the sea cells that change side
    strip = near & ~inn & W
    bad = np.count_nonzero(((W & raster(h, ox, oy, c, W.shape)) != inn) & ~strip)
    return h, bad / max(1, np.count_nonzero(W & ~strip))
BIG = 400   # an area with more corners than this, near the coast, is drawn through the land
# the layers the game uses: only what concerns its species (cod, haddock, saithe, pollack, ling, tusk, redfish, halibut, brown crab)
# and its gear (jig, line, net, pot), and king crab, which is coming (Jonas 04.10.2026: «Kongekrabbe skal kunne fiskes i spillet»). Left
# out (Jonas 04.10.2026: no lobster, nothing for species the game does not have): lobster (9, 10), oysters (15), the fjord lines' points (3, the lines carry the names), wrasse (17), beaked redfish (20), plaice (40), wolffish (34), sea ranching (27), trawl and
# seine (4, 11, 13, 14, 32, 33, 35, 36). Of 0 the closed fields for conventional gear, of 7 the halibut area (§ 40). From H1b R4
# (04.11.2026) Svalbard's are in: 26 the areas closed by høstingsforskriften § 58 (Bjørnøya 20 nm, the west of Spitsbergen 15 and 20 nm)
# and 25 the vulnerable ecosystems round Svalbard (bottom gear: closed areas and new fishing areas).
# (S4, steg 191, 03.12.2026: 9, the lobster's protected areas, forskrift 2006-07-06-883 with J-132-2026: §§ 1 and 3 nothing but hand
# line, rod, jig, troll or purse seine; § 2 no pots or fyke nets down to 50 m; § 4 no lobster pots down to 50 m; Jonas: «Alle redskap»)
# (steg 278, 22.12.2026: of the closed fields, 0, also those shut for cod trawl and snurrevad; rulesAt tells only the seine of them)
KEEP = {0, 1, 2, 5, 6, 7, 8, 9, 12, 16, 18, 19, 24, 25, 26, 28, 29, 30, 31, 37, 38, 39}
def keep_feat(lid, a):
    if lid == 0: return re.search(r'line|garn|konvensjonell|alle|snurrevad', (a.get('type_text') or '') + ' ' + (a.get('kat_ordning_text') or ''), re.I) is not None
    if lid == 7: return 'kveite' in (a.get('navn') or '').lower()
    return True
def layers(land):
    meta = json.load(open(os.path.join(CACHE, 'fd-meta.json'))); out = {}; log = []
    for m in meta['layers']:
        if m['service'] != 'Fiskerireguleringer': continue
        lid = m['id']
        if lid not in KEEP: continue
        out[str(lid)], lg = layer_one(land, lid, m['name'], m['desc']); log += lg
    return out, log
def layer_one(land, lid, name, desc):
    feats, log = [], []
    for g, p in fd(lid):
        a = attrs(p)
        if not keep_feat(lid, a): continue
        if lid == 0 and a.get('navn'): a['navn'] = re.sub(r'\s*--\s*Kopi$', '', a['navn'])   # (the Directorate's own working name)
        poly = g.geom_type in ('Polygon', 'MultiPolygon')
        n0 = shapely.get_num_coordinates(g); how = ''
        far = g.bounds[0] > FRAME[2] or g.bounds[2] < FRAME[0] or g.bounds[1] > FRAME[3] or g.bounds[3] < FRAME[1]   # Bouvet
        if far: continue
        old = g.bounds[1] >= 0 and g.bounds[3] <= 1750 and g.bounds[0] >= 0 and g.bounds[2] <= 1450   # land200 is the old frame's
        coast = poly and old and land.L200[int(max(0, g.bounds[1]) / 0.2):int(g.bounds[3] / 0.2) + 1, int(max(0, g.bounds[0]) / 0.2):int(g.bounds[2] / 0.2) + 1].any()
        if coast and n0 > BIG:
            g2, bad = through_land(land, g); how = f'gjennom land, {bad * 100:.2f} % av sjøcellene bytter side'
        else:
            g2 = g.simplify(0.2 if not old else 0.05 if poly and not coast else 0.02, preserve_topology=True)   # off the old frame: the open sea
        f = {'a': a}
        if poly: f['r'] = rings(g2)
        elif g.geom_type in ('LineString', 'MultiLineString'): f['l'] = lines(g2)
        else: f['p'] = [enc(np.array([pt.coords[0] for pt in getattr(g2, 'geoms', [g2])]))]
        feats.append(f); log.append(f'{lid:>2} {n0:>7} -> {shapely.get_num_coordinates(g2):>6} {how}')
    return dict(n=name, d=desc[:400], f=feats), log
# (S4, steg 191) one regulation layer fetched now and put into the rules.json there is, the rest untouched (as --skag): a layer the game
# did not read before, without the weekly changes of the others coming along
#   python3 tools/rules/regler.py --layer 9 [map dir]
def layer_only(lid, md):
    sys.path.insert(0, HERE); import fetch
    R = json.load(open(OUT, encoding='utf-8')); land = Land(md); os.makedirs(CACHE, exist_ok=True)
    info = fetch.get(f'{fetch.FD}/Fiskerireguleringer/MapServer/{lid}', params={'f': 'json'}).json()
    fs = fetch.query('Fiskerireguleringer', lid)
    if lid in fetch.WFS_TYPE and all(x.get('geometry') is None for x in fs): fs = fetch.wfs(fetch.WFS_TYPE[lid]) or fs   # (as fetch.py does)
    json.dump({'type': 'FeatureCollection', 'features': fs}, open(os.path.join(CACHE, f'fd-fiske-{lid}.geojson'), 'w'), ensure_ascii=False)
    desc = re.sub(r'<[^>]+>', ' ', info.get('description') or '').strip()[:600]
    R['L'][str(lid)], log = layer_one(land, lid, info['name'], desc)
    R['src'][f'L{lid}'] = f'Fiskeridirektoratet, Yggdrasil/Fiskerireguleringer lag {lid} «{info["name"]}» (NLOD), hentet ' + time.strftime('%Y-%m-%d')
    for l in log: print(l)
    s = json.dumps(R, separators=(',', ':'), ensure_ascii=False); open(OUT, 'w').write(s)
    print(f'{OUT}: {len(s) / 1e6:.2f} MB, lag {lid}: {len(R["L"][str(lid)]["f"])} objekter')
# ---------- the seas off the coast (H1b R4, 04.11.2026) ----------
# The zones the rules tell apart beyond the mainland's baseline zones: Norway's own (NØS, the fisheries protection zone at Svalbard,
# the fishery zone at Jan Mayen, the territorial waters of Svalbard and Jan Mayen, the continental shelf) exactly as Kartverket draws
# them; the neighbours' zones (Russia, Iceland, Greenland, the Faroes, the United Kingdom, Denmark and Sweden in the south) and the
# international waters between them (Smutthullet in the Barents Sea, Smottet in the Norwegian Sea) from the sea split by every line
# there is: Kartverket's boundaries and Fiskeridirektoratet's sea boundaries (the 200 nm lines of the neighbours and the agreed lines
# between them), with the game's land at 1 km (land1k) as the walls the lines end on. Each part of the sea takes its zone from a seed
# point (SEA_SEEDS); a large part no seed is in is international waters, a small one (a pocket between two lines that nearly meet) goes
# to its neighbour. The parts are traced at 1 km and their corners put on the lines within 1.5 km, so the edges at sea lie on them.
# The game looks Norway's exact zones up before these (03e-rules.js), so the neighbours' polygons only need to be right at sea.
FRAME = (-1100, -1250, 2500, 1720)
SEA_SEEDS = {
    # (74.9, 39.7): east of the 2010 line beyond Russia's 200 nm from the mainland, the treaty's special area where Russia has the zone's rights
    'ru': [(70.5, 40), (69.5, 52), (75, 45), (73, 62), (80, 45), (74.86, 39.74)],
    'smh': [(73.8, 36.5)],
    'is': [(67.2, -18), (64, -26), (66.5, -12)],
    'gl': [(70, -19), (66, -30), (78, -8), (75, -12)],
    'fo': [(63, -6)],
    'gb': [(59.5, -0.5), (60.5, -3)],
    'dk': [(57.25, 8.8)],
    'se': [(58.4, 10.9)],
    'smt': [(66.4, -3.3)],     # Smottet: the hole between NØS, the Jan Mayen zone, the Faroes and Iceland
    # far off the game's waters, not looked into (the Baltic, Ireland and Rockall, the Faroese-British special area): closed in the game
    'xx': [(60.65, 19.18), (61.5, 19.5), (63.5, 21.5), (60.04, 28.07), (58.79, 22.97), (57.5, 23.5), (58.81, -16), (55.42, -11.55), (60.05, -7.55)],
    'no': [(70, 20), (66, 5), (60, 3)],
    'sv': [(76, 20), (75.5, 30), (79, 5), (78.25, 14.5), (77.5, 19.5), (79.3, 19), (78.85, 27.2), (78.6, 26.5)],
    'jm': [(71, -5)],
}
def ll2frame(lat, lon):
    from pyproj import Transformer
    E, N = Transformer.from_crs(4326, 25833, always_xy=True).transform(lon, lat); return (E - E0) / 1000, (N1 - N) / 1000
def frame2ll(x, y):
    from pyproj import Transformer
    lon, lat = Transformer.from_crs(25833, 4326, always_xy=True).transform(x * 1000 + E0, N1 - y * 1000); return round(lat, 2), round(lon, 2)
# Kartverket's polygons (Surface > PolygonPatch > exterior/interior, each a LinearRing or a Ring of curve members) by type and land
def gml_polys(path, ty, land=None, name=None):
    t = open(path, encoding='utf8').read(); out = []
    for m in re.finditer(r'<gml:featureMember>\s*<app:%s .*?</gml:featureMember>' % ty, t, re.S):
        b = m.group(0)
        if land and f'<app:land>{land}<' not in b: continue
        if name and name not in b: continue
        for pp in re.finditer(r'<gml:PolygonPatch>(.*?)</gml:PolygonPatch>', b, re.S):
            ring = lambda r: np.vstack([np.array(q.split(), float).reshape(-1, 2) for q in re.findall(r'<gml:posList[^>]*>([^<]*)', r)])
            ext = re.search(r'<gml:exterior>(.*?)</gml:exterior>', pp.group(1), re.S).group(1)
            ints = re.findall(r'<gml:interior>(.*?)</gml:interior>', pp.group(1), re.S)
            out.append(Polygon(ring(ext), [ring(i) for i in ints]).buffer(0))
    return to_frame(shapely.union_all(out)) if out else Polygon()
def seas(md):
    nmg = os.path.join(CACHE, 'nmg-25833.gml')
    exact = {'no': gml_polys(nmg, 'NorgesØkonomiskeSone'), 'sv': gml_polys(nmg, 'Fiskevernsone'), 'jm': gml_polys(nmg, 'Fiskerisone'),
             'svt': gml_polys(nmg, 'Territorialfarvann', 'SJ', 'Svalbard'), 'jmt': gml_polys(nmg, 'Territorialfarvann', 'SJ', 'Jan Mayen'),
             'ks': gml_polys(nmg, 'Kontinentalsokkel', 'NO')}
    # every line: the exact zones' edges, Kartverket's agreed and 200 nm lines, and Fiskeridirektoratet's sea boundaries
    L = [exact[k].boundary for k in ('no', 'sv', 'jm')]
    for f in gml(nmg):
        if f['type'] in ('AvtaltAvgrensningslinje', 'Grense200NautiskeMil', 'AvtaltAvgrensningslinjeSokkel'):
            L += [to_frame(LineString(q)) for q in f['parts'] if len(q) > 1]
    for g, p in fd(0, 'sjøgr'): L.append(g)
    box = shapely.box(*FRAME); lines_ = shapely.intersection(shapely.union_all(L), box)
    land1k, LL = pack.read_layer(md, 'land1k'); c = 1.0
    ox, oy = FRAME[0], FRAME[1]; nx, ny = int((FRAME[2] - ox) / c), int((FRAME[3] - oy) / c)
    land = land1k[oy - LL['iy0']:oy - LL['iy0'] + ny, ox - LL['ix0']:ox - LL['ix0'] + nx] > 0
    # land1k is empty over the old frame, where the core's land200 has the land: at 1 km, land where most of the 25 cells are
    L200, L2 = pack.read_layer(md, 'land200'); k = 5; a = (L200[:L2['ny'] // k * k, :L2['nx'] // k * k] > 0)
    a = a.reshape(L2['ny'] // k, k, L2['nx'] // k, k).mean(axis=(1, 3)) > 0.5; j0, i0 = -oy, -ox
    land[j0:j0 + a.shape[0], i0:i0 + a.shape[1]] |= a[:ny - j0, :nx - i0]
    im = Image.new('1', (nx, ny), 0); d = ImageDraw.Draw(im)
    for l in getattr(lines_, 'geoms', [lines_]):
        if l.geom_type != 'LineString' or l.is_empty: continue
        d.line([((x - ox) / c - 0.5, (y - oy) / c - 0.5) for x, y in l.coords], fill=1, width=1)
    wall = np.array(im, bool); wall[[0, -1], :] = True; wall[:, [0, -1]] = True   # the frame's edge closes the lines that run off it
    W = ~land & ~wall
    lab, nl = ndimage.label(W); size = np.bincount(lab.ravel()) * c * c; size[0] = 0
    code = {}; names = list(SEA_SEEDS) + ['int']
    for k, pts in SEA_SEEDS.items():
        for lat, lon in pts:
            x, y = ll2frame(lat, lon); i, j = int((x - ox) / c), int((y - oy) / c)
            if not (0 <= i < nx and 0 <= j < ny): continue
            r = lab[j, i]
            if r == 0: print('  seed on land or a line', k, lat, lon); continue
            if code.get(r, k) != k:
                if os.environ.get('KYST_SEADBG'): np.save(os.environ['KYST_SEADBG'], np.stack([lab == r, wall, land]))
                raise SystemExit(f'one part of the sea seeded {code[r]} and {k} ({lat}, {lon}): a line is missing')
            code[r] = k
    for r in np.flatnonzero(size >= 5000):
        if r and r not in code:
            js, is_ = np.nonzero(lab == r); print('  international', frame2ll(ox + is_.mean() * c, oy + js.mean() * c), int(size[r]), 'km2'); code[r] = 'int'
    cls = np.zeros(nl + 1, np.int32)
    for r, k in code.items(): cls[r] = names.index(k) + 1
    # Smutthullet reaches east of the 2010 line to Russia's 200 nm: the part of the strip between them that lies beyond 200 nm of both
    # Svalbard's and the mainland's baselines is the Loophole, the rest of the strip is the treaty's special area (Russia's rights)
    x, y = ll2frame(74.86, 39.74); r = lab[int((y - oy) / c), int((x - ox) / c)]
    js, is_ = np.nonzero(lab == r); P = shapely.points(ox + (is_ + 0.5) * c, oy + (js + 0.5) * c)
    bls = shapely.union_all([to_frame(LineString(q)) for f in gml(nmg) if f['type'] == 'Grunnlinje' and f['land'] in ('NO', 'SJ')
                             for q in f['parts'] if len(q) > 1 and q[:, 1].mean() > 6000e3])
    far = shapely.distance(P, bls) > 200 * NM * 1.0046   # the grid's scale factor there (pyproj, 74.5° N 37° E)
    C = cls[lab]; C[js[far], is_[far]] = names.index('smh') + 1; known = C > 0
    C = spread(known, C)
    out, info = [], {}
    for k in ['no', 'sv', 'jm', 'xx', 'int', 'smt', 'smh', 'dk', 'se', 'gb', 'fo', 'is', 'gl', 'ru']:   # Norway's raster parts first, under all: they fill the slivers where two copies of a line differ
        m = C == names.index(k) + 1
        if not m.any(): continue
        # widened by 0.3 km so no sliver of sea between two zones is left without one (Norway's exact zones are looked up over these,
        # and between two neighbours the later in this list wins the 0.3 km)
        g = snap(trace(m, ox, oy, c, 0.02), lines_, 1.5).simplify(0.1, preserve_topology=True).buffer(0.3, join_style='mitre').simplify(0.05)
        out.append(dict(c=k, r=rings(g))); info[k + ('~' if k in ('no', 'sv', 'jm') else '')] = (round(g.area), int(shapely.get_num_coordinates(g)))
    for k in ['no', 'jm', 'sv', 'jmt', 'svt']:
        # NØS and the zones at Svalbard and Jan Mayen share their edges, so they are kept as Kartverket has them (simplified on their
        # own they would leave slivers between them); the territorial waters lie inside a zone and are simplified
        g = shapely.intersection(exact[k], box)
        if k in ('svt', 'jmt'): g = g.simplify(0.1, preserve_topology=True).buffer(0.2, join_style='mitre').simplify(0.05)   # over the zone's hole
        out.append(dict(c=k, r=rings(g))); info[k] = (round(g.area), int(shapely.get_num_coordinates(g)))
    shelf = shapely.intersection(exact['ks'], box).simplify(0.1, preserve_topology=True)
    print('seas', json.dumps(info))
    return out, rings(shelf), (C, ox, oy, c, names, lines_)
def stats():
    hom = [dict(c=p.get('havomr'), r=rings(g.simplify(0.3, preserve_topology=True))) for g, p in fd(6, 'stati')]
    lok = []
    for g, p in fd(8, 'stati'):
        if g.bounds[2] < FRAME[0] or g.bounds[0] > FRAME[2] or g.bounds[3] < FRAME[1] or g.bounds[1] > FRAME[3]: continue   # outside the game's frame
        old = g.bounds[0] >= 0 and g.bounds[2] <= 1450 and g.bounds[1] >= 0 and g.bounds[3] <= 1750
        lok.append(dict(c=p.get('lokref') or f"{p.get('havomr')}-{p.get('lokasjon')}", r=rings(g.simplify(0.4 if old else 1.0, preserve_topology=True))))
    return hom, lok
# ---------- the Skagerrak (Ø10, 07.11.2026) ----------
# Forskrift 19. desember 2025 nr. 2805 om regulering av fisket etter torsk i Nordsjøen og Skagerrak i 2026 § 1 (the same words in the 2023
# one, FOR-2022-12-16-2281): «Det er forbudt for norske fartøy å fiske og lande torsk» «I Skagerrak, det vil si utenfor den norske
# grunnlinjen og videre avgrenset mot vest av en rett linje gjennom fra Hanstholmen fyr til Lindesnes fyr og i sør av en rett linje gjennom
# Skagen fyr til Tistlarna fyr utenfor 4 nautiske mil av de svenske og danske grunnlinjene.» Those are ICES's own lines round 3.a.20, so the
# area is ICES 3.a.20 as Fiskeridirektoratet draws it (Statistikområder layer 3, fetch.py), its west edge the straight line from Hanstholm to
# Lindesnes. The game asks it only outside the Norwegian baseline and in Norway's waters (03e-rules.js ruSkag; the Danish and Swedish zones
# are closed anyway), so its shore does not matter: before it is simplified the area is widened over the land and the inner waters inside
# the baseline (blin) east of the line, so the simplification moves only edges that lie inside the baseline, and the holes (islands) go.
SKAG_TOL = 0.2
def skagerrak(blin):
    f = [g for g, p in fd(3, 'stati') if p.get('area_27') == '3.a.20']; assert len(f) == 1, len(f)
    ices = shapely.union_all([Polygon(p.exterior) for p in getattr(f[0], 'geoms', [f[0]])])
    # the west edge: the ring's corners at the two lights (ICES's polygon has Lindesnes at 57.97993 N 7.05134 E and Hanstholm at 57.11789 N
    # 8.58917 E, with 39 points on the straight line between them), and the side of it the Skagerrak is on
    ring = np.asarray(max(getattr(f[0], 'geoms', [f[0]]), key=lambda p: p.area).exterior.coords); bb = ices.bounds
    near = lambda la, lo: min(ring, key=lambda c, q=ll2frame(la, lo): (c[0] - q[0]) ** 2 + (c[1] - q[1]) ** 2)
    a, b = near(57.98, 7.05), near(57.118, 8.589)   # Lindesnes, Hanstholm
    d = np.array(b) - np.array(a); d /= np.hypot(*d); n = np.array([-d[1], d[0]])   # n points east of the line (to the Skagerrak)
    if np.dot(np.array(ices.centroid.coords[0]) - a, n) < 0: n = -n
    far = 2000; east = Polygon([a - d * far, b + d * far, b + d * far + n * far, a - d * far + n * far])
    box = Polygon([(bb[0], bb[1]), (bb[2], bb[1]), (bb[2], bb[3]), (bb[0], bb[3])])
    wide = shapely.union_all([ices, blin.intersection(box).intersection(east)])
    S = shapely.union_all([Polygon(p.exterior) for p in getattr(wide, 'geoms', [wide]) if p.area > 1]).simplify(SKAG_TOL, preserve_topology=True)
    S = MultiPolygon([p for p in getattr(S, 'geoms', [S]) if p.geom_type == 'Polygon' and p.area > 1]) if S.geom_type != 'Polygon' else S
    # checks: outside the baseline the simplified area says what ICES's says, and the places the game is tested at
    shapely.prepare(blin); shapely.prepare(ices); shapely.prepare(S)
    rng = np.random.default_rng(1); X = rng.uniform(bb[0], bb[2], 40000); Y = rng.uniform(bb[1], bb[3], 40000); o = ~shapely.contains_xy(blin, X, Y)
    agree = (shapely.contains_xy(S, X, Y) == shapely.contains_xy(ices, X, Y))[o]
    chk = {'skag outside the baseline vs ICES 3.a.20': f'{agree.mean() * 100:.2f} % of {agree.size}', 'skag corners': sum(len(p.exterior.coords) for p in getattr(S, 'geoms', [S])),
           'Lindesnes': frame2ll(*a), 'Hanstholm': frame2ll(*b)}
    for k, (la, lo, want) in {'57.7 N 7.3 E (west of the line)': (57.7, 7.3, False), '57.7 N 7.8 E (east of it)': (57.7, 7.8, True),
                              'off Kristiansand 57.95 N 8.0 E': (57.95, 8.0, True), 'off Egersund 58.35 N 5.8 E': (58.35, 5.8, False),
                              'off Lista 58.0 N 6.6 E': (58.0, 6.6, False), 'off Karmøy 59.3 N 5.0 E': (59.3, 5.0, False)}.items():
        x, y = ll2frame(la, lo); got = bool(shapely.contains_xy(S, x, y)) and not bool(shapely.contains_xy(blin, x, y))
        chk[k] = 'OK' if got == want else f'FEIL ({got})'
    print('skag', json.dumps(chk, ensure_ascii=False))
    bad = [k for k, v in chk.items() if str(v).startswith('FEIL')]
    if bad or agree.mean() < 0.995: raise SystemExit(f'skag: the area is wrong ({bad or "agreement"}); rules.json not written')
    return rings(S)
SKAG_SRC = 'Fiskeridirektoratet, Statistikområder lag 3 (ICES-områder f.o.m. 2018, NLOD): Skagerrak 3.a.20, hentet '
skag_src = lambda: SKAG_SRC + time.strftime('%Y-%m-%d', time.gmtime(os.path.getmtime(os.path.join(CACHE, 'fd-stati-3.geojson'))))   # the day the file was fetched
def skag_only():
    # the rules.json there is: its blin back to polygons in the frame, skag computed and put in, the rest as it was
    R = json.load(open(OUT, encoding='utf-8'))
    dec = lambda a: np.cumsum(np.asarray(a, float).reshape(-1, 2), axis=0) * U
    blin = shapely.union_all([Polygon(dec(r[0]), [dec(h) for h in r[1:]]).buffer(0) for r in R['blin']])
    R['skag'] = skagerrak(blin); R['src']['ices'] = skag_src()
    s = json.dumps(R, separators=(',', ':'), ensure_ascii=False); open(OUT, 'w').write(s); print(f'{OUT}: {len(s) / 1e6:.2f} MB, skag {len(json.dumps(R["skag"]))} B')
def main():
    t0 = time.time(); md = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'tools', 'map', 'out', 'game')
    land = Land(md); G = gml(os.path.join(CACHE, 'nmg-25833.gml'))
    bl = baseline(G); assert bl.geom_type == 'LineString', bl.geom_type
    blin = inside_baseline(bl); off = official_nm(G)
    # checks: the official lines lie at their distance from the baseline, and the inside agrees with Kartverket's land and inner waters
    chk = {}
    for k, v in off.items():
        d = shapely.distance(shapely.points(shapely.get_coordinates(v)), bl); chk[k + ' nm'] = [round(float(np.median(d)) / NM, 3), round(float(np.percentile(d, 99)) / NM, 3)]
    lif = [f for f in G if f['type'] == 'LandIndreFarvann' and f['land'] == 'NO']
    LIF = to_frame(shapely.union_all([Polygon(f['parts'][0], [p for p in f['parts'][1:] if len(p) > 3]).buffer(0) for f in lif]))
    rng = np.random.default_rng(1); X = rng.uniform(150, 1400, 20000); Y = rng.uniform(100, 1600, 20000)
    shapely.prepare(blin); shapely.prepare(LIF)
    sea = ~land.L200[np.clip((Y / 0.2).astype(int), 0, land.L200.shape[0] - 1), np.clip((X / 0.2).astype(int), 0, land.L200.shape[1] - 1)]
    near = shapely.distance(shapely.points(X, Y), bl) < 60
    agree = (shapely.contains_xy(blin, X, Y) == shapely.contains_xy(LIF, X, Y))[sea & near]
    chk['inside baseline vs Kartverket (sea within 60 km)'] = f'{agree.mean() * 100:.2f} % of {agree.size}'
    print(json.dumps(chk, ensure_ascii=False))
    Z, zinfo = zones(land, [('F', 'K'), ('O',)])
    for z in zinfo: print('zone', z)
    Lyr, llog = layers(land)
    for l in llog: print(l)
    hom, lok = stats()
    sea, shelf, _ = seas(md)
    skag = skagerrak(blin); sys.path.insert(0, HERE); import lokal
    meta = json.load(open(os.path.join(CACHE, 'fd-meta.json')))
    R = dict(v=1, made=meta['fetched'], unit=U,
             src=dict(fd='Fiskeridirektoratet, Yggdrasil/Fiskerireguleringer og Statistikområder (NLOD), hentet ' + meta['fetched'],
                      nmg='Kartverket, Norges maritime grenser (CC BY 4.0, Geonorge)',
                      sjo='Fiskeridirektoratet, Yggdrasil/Sjøgrenser_linje (NLOD): nabolandenes 200 nm og grenselinjene mellom dem',
                      ices=skag_src(), lokal=lokal.SRC),
             bl=enc(bl.coords), blin=rings(blin.simplify(0.05)), nm=nm_lines(bl, blin, off), zones=Z, L=Lyr, hom=hom, lok=lok, sea=sea, shelf=shelf, skag=skag, lokal=lokal.areas(land, rings(blin.simplify(0.05))))
    s = json.dumps(R, separators=(',', ':'), ensure_ascii=False)
    open(OUT, 'w').write(s)
    print(f'{OUT}: {len(s) / 1e6:.2f} MB, {time.time() - t0:.0f} s')
if __name__ == '__main__':
    if '--layer' in sys.argv:
        i = sys.argv.index('--layer'); rest = [a for a in sys.argv[i + 2:] if not a.startswith('--')]
        layer_only(int(sys.argv[i + 1]), rest[0] if rest else os.path.join(ROOT, 'tools', 'map', 'out', 'game'))
    else: skag_only() if '--skag' in sys.argv else main()
