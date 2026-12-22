# The local bans on snurrevad in the fjords (steg 278, 22.12.2026): `lokal` in src/data/rules.json, from the lines the regulations themselves
# give. Høstingsforskriften § 32 d lets a small vessel use a seine inside the fjord lines only where no local regulation bans it, and south of
# 62° N, where there are no fjord lines, these are the bans there are. Fiskeridirektoratet's map has none of them, so each area is made here: the
# regulation's line is a wall in the game's sea (50 m), and the area is the sea on the inner side of it, drawn through the land as regler.py does.
#   python3 tools/rules/lokal.py [map dir]   puts `lokal` into the rules.json there is, the rest untouched (regler.py keeps it when it runs whole)
# Read at Lovdata 22.12.2026, all in force: FOR-1988-11-03-875 (Troms), FOR-1989-10-04-1005 (Finnmark), -991 (Møre og Romsdal), -993 (Nord-Trøndelag),
# -1004 (Sør-Trøndelag), -979 (Sogn og Fjordane), FOR-1965-10-05-1 (Verrasundet), FOR-1975-05-23-14 (Agdenes), FOR-2010-03-09-376 (Bremanger).
# and FOR-1989-10-04-999 § 1 (Nordland, no snurrevad 18-08 from 1.10 to 30.4: the county as Kartverket draws it, inside the baseline).
# A place with a name only (no position in the regulation) is from Kartverket's place names (ws.geonorge.no); «~» in the note: the name is spelt another
# way there or is not found, and the point is the nearest that fits the text.
import os, sys, json, numpy as np, shapely
from shapely.geometry import LineString, MultiLineString
from scipy import ndimage
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import regler as R
def d(g, m=0.0): return g + m / 60
TR, FI, MR = 'FOR-1988-11-03-875', 'FOR-1989-10-04-1005', 'FOR-1989-10-04-991'
NT, ST, SF, BR = 'FOR-1989-10-04-993', 'FOR-1989-10-04-1004', 'FOR-1989-10-04-979', 'FOR-2010-03-09-376'
AR = None                       # the whole year
VAR, VAAR = [201, 430], [201, 531]
# what it bans: 'alt' every seine; 'np' all but sild, brisling, makrell (and lodde); 'torsk' the seine for cod; 'tid' the seine outside 10-16 (15.2-14.3)
# and 11-17 (15.3-30.4). Each: id, name, regulation, paragraph, what, when, a point inside, the line(s)
A = [
 # Troms § 1 (every seine and purse seine) and § 2 (snurrevad), the whole year
 ('stalvik', 'Stålvikbotn', TR, '§ 1', 'alt', AR, (69.3094, 18.8742), [[(69.3273, 18.9305), (69.322, 18.8956)]]),
 ('ramfjord', 'Ramfjorden', TR, '§ 1', 'alt', AR, (69.5451, 19.0618), [[(d(69, 31.7), d(19, 0.9)), (69.5183, 19.0101)]]),
 ('langarn', 'Langfjorden på Arnøya', TR, '§ 1', 'alt', AR, (70.0638, 20.5426), [[(70.034, 20.5369), (70.0489, 20.4987)]]),
 ('kvaenangen', 'Kvænangen innenfor straumen', TR, '§ 1', 'alt', AR, (69.7462, 22.0883), [[(69.8426, 21.8804), (69.8448, 21.8943)]]),
 ('grunnfarnes', 'Grunnfarnesbotn', TR, '§ 1', 'alt', AR, (69.3056, 17.0222), [[(69.2982, 16.9239), (69.2891, 16.956)]]),
 ('mefjord', 'Mefjorden', TR, '§ 2', 'alt', AR, (69.52, 17.45), [[(d(69, 32.6), d(17, 19.2)), (d(69, 36.05), d(17, 29.5))]]),
 ('lyngen', 'Lyngenfjorden', TR, '§ 2', 'alt', AR, (69.6, 20.3), [[(d(69, 45.7), d(20, 28.1)), (d(69, 46.25), d(20, 19.0))]]),
 ('rotsund', 'Rotsundet', TR, '§ 2', 'alt', AR, (69.82, 20.72), [[(69.7805, 20.6001), (69.7885, 20.5672)], [(69.8566, 20.7733), (69.8593, 20.6935)]]),
 ('oksnord', 'Oksfjorden i Nordreisa', TR, '§ 2', 'alt', AR, (69.9119, 21.2329), [[(69.937, 21.1871), (69.902, 21.2)]]),   # ~Klubbenes
 ('reisa', 'Reisafjorden', TR, '§ 2', 'alt', AR, (69.80, 20.95), [[(69.8736, 21.0338), (69.9425, 21.0674)]]),
 # Troms § 3, 1.2-30.4
 ('straumbotn', 'Straumbotn', TR, '§ 3', 'np', VAR, (68.8818, 17.2284), [[(68.9132, 17.182), (68.9132, 17.196)]]),
 ('torsken', 'Gryllefjorden og Torskenfjorden', TR, '§ 3', 'np', VAR, (69.35, 17.0), [[(d(69, 22.5), d(16, 52.4)), (d(69, 18.8), d(16, 54.3))]]),
 ('ersfjord', 'Ersfjorden på Senja', TR, '§ 3', 'np', VAR, (69.489, 17.3548), [[(d(69, 31.9), d(17, 18.5)), (69.4891, 17.3359)]]),   # ~Tungeneset; the regulation's 69°24.4' does not fit its own bearing
 ('kaldfjord', 'Indre Kaldfjorden', TR, '§ 3', 'np', VAR, (69.69, 18.665), [[(d(69, 42.35), d(18, 41.3)), (d(69, 42.5), d(18, 39.3))]]),
 ('balsfjord', 'Balsfjorden', TR, '§ 3', 'np', VAR, (69.30, 19.38), [[(d(69, 20.6), d(19, 18)), (d(69, 22), d(19, 21.5))]]),
 ('skogsfjord', 'Skogsfjorden', TR, '§ 3', 'np', VAR, (70.0366, 19.0454), [[(d(70, 2.6), d(19, 3.2)), (d(70, 2), d(19, 1.5))]]),
 ('dafjord', 'Dåfjorden', TR, '§ 3', 'np', VAR, (69.995, 19.38), [[(d(70, 0.8), d(19, 23.4)), (d(70, 0.72), d(19, 19.7))]]),
 ('badder', 'Badderfjorden', TR, '§ 3', 'np', VAR, (69.8735, 22.0059), [[(d(69, 50.4), d(21, 58)), (d(69, 52.8), d(21, 59.9))]]),
 ('burfjord', 'Burfjorden og Lille Altafjorden', TR, '§ 3', 'np', VAR, (69.95, 22.05), [[(d(70, 1.4), 22.0), (d(69, 59.5), 22.0)]]),
 ('jokelfjord', 'Jøkelfjorden', TR, '§ 3', 'np', VAR, (70.0716, 21.95), [[(70.061, 21.8617), (70.0678, 21.8188)]]),
 ('olderkv', 'Olderfjorden i Kvænangen', TR, '§ 3', 'np', VAR, (70.155, 21.42), [[(d(70, 8.75), d(21, 24.9)), (d(70, 9.45), d(21, 23))]]),   # the regulation has the two longitudes the other way round; its own bearing, 318°, holds only so
 # Finnmark § 1, 1.2-31.5
 ('alta', 'Indre Altafjorden', FI, '§ 1', 'np', VAAR, (69.99, 23.25), [[(d(70, 2), d(23, 18)), (d(69, 59), d(23, 7))]]),
 ('breivik', 'Breivikfjorden', FI, '§ 1', 'np', VAAR, (70.5931, 22.1787), [[(d(70, 35.5), d(21, 59)), (d(70, 30.8), d(22, 7.6))]]),
 ('kobbe', 'Kobbefjorden', FI, '§ 1', 'np', VAAR, (70.81, 25.25), [[(d(70, 51.1), d(25, 22)), (d(70, 49.5), d(25, 14.9))]]),
 ('skipsfjord', 'Skipsfjorden', FI, '§ 1', 'np', VAAR, (71.0138, 25.93), [[(d(71, 1.18), d(25, 57.4)), (d(71, 0.58), d(25, 57.75))]]),
 ('smorfjord', 'Smørfjorden og Olderfjorden', FI, '§ 1', 'np', VAAR, (70.4848, 25.1556), [[(d(70, 33.25), d(25, 11.3)), (d(70, 30.2), d(25, 20.8)), (70.4947, 25.3375), (70.4841, 25.29), (70.4716, 25.288), (70.4571, 25.25)]]),   # from ytre Langøykalven on over the islets to the mainland
 ('kjollefjord', 'Kjøllefjorden', FI, '§ 1', 'np', VAAR, (70.9814, 27.2564), [[(d(71, 1.1), d(27, 12.45)), (d(70, 58.8), d(27, 9.8))]]),
 ('maroy', 'Laksefjorden øst for Mårøya', FI, '§ 1', 'np', VAAR, (70.8324, 27.4411), [[(70.7557, 27.1114), (70.7955, 27.1817), (d(70, 52.8), d(27, 22.2))]]),
 ('lakse', 'Indre Laksefjorden', FI, '§ 1', 'np', VAAR, (70.46, 26.75), [[(70.5471, 26.9521), (d(70, 33.1), d(26, 37.2))]]),
 ('gulgo', 'Indre Gulgofjorden', FI, '§ 1', 'np', VAAR, (70.6806, 28.61), [[(d(70, 41.3), d(28, 35.2)), (d(70, 40.65), d(28, 33))]]),
 ('hops', 'Indre Hopsfjorden', FI, '§ 1', 'np', VAAR, (70.786, 27.76), [[(d(70, 47.7), d(27, 47.9)), (d(70, 47.35), d(27, 48.5))]]),
 ('skogs', 'Store Skogsfjorden', FI, '§ 1', 'np', VAAR, (70.755, 27.83), [[(d(70, 46.15), d(27, 49)), (d(70, 46.2), d(27, 51.2))]]),
 ('langtana', 'Langfjorden i Gamvik', FI, '§ 1', 'np', VAAR, (70.61, 27.77), [[(d(70, 37.7), d(27, 50.5)), (d(70, 38.5), d(27, 49.5))]]),
 # Finnmark § 2, the seine for cod: the whole year, and 1.2-31.5
 ('frakk', 'Frakkfjorden', FI, '§ 2', 'torsk', AR, (70.2337, 21.454), [[(70.2733, 21.4158), (70.2915, 21.458)]]),   # ~Kjæresnes, and the bearing 38° to the other side
 ('langloppa', 'Langfjorden i Loppa', FI, '§ 2', 'torsk', AR, (70.2135, 21.7897), [[(70.2344, 21.7204), (70.2418, 21.7673), (70.2386, 21.7824)]]),   # ~Vindholmen, and over the skerries to the shore
 ('langalta', 'Langfjorden i Alta', FI, '§ 2', 'torsk', VAAR, (70.12, 22.85), [[(70.1327, 22.9955), (70.1374, 23.0128), (d(70, 10.4), d(22, 58))]]),   # from the shore out to Langnesholmen
 ('leirbotn', 'Leirbotn', FI, '§ 2', 'torsk', VAAR, (70.115, 23.37), [[(d(70, 6.2), d(23, 20.5)), (70.1364, 23.305), (d(70, 8.3), d(23, 19.8))]]),
 ('skille', 'Skillefjorden', FI, '§ 2', 'torsk', VAAR, (70.179, 23.316), [[(d(70, 10.5), d(23, 17.2)), (70.187, d(23, 17.2))]]),
 ('kors', 'Korsfjorden', FI, '§ 2', 'torsk', VAAR, (70.2377, 23.3318), [[(70.2155, 23.1813), (70.2524, 23.2522)]]),
 ('lerres', 'Store Lerresfjorden', FI, '§ 2', 'torsk', VAAR, (70.2963, 23.472), [[(d(70, 16.7), d(23, 22.7)), (70.3315, 23.4467)]]),
 ('kufjord', 'Store Kufjorden', FI, '§ 2', 'torsk', VAAR, (70.36, 23.04), [[(70.3274, 23.042), (70.3361, 23.006)]]),
 ('kvalfjord', 'Lille Kvalfjorden på Stjernøya', FI, '§ 2', 'torsk', VAAR, (70.3009, 22.9278), [[(70.3295, 22.9562), (70.3034, 22.9493)]]),
 ('reppar', 'Repparfjorden', FI, '§ 2', 'torsk', VAAR, (70.4539, 24.3074), [[(d(70, 28.75), d(24, 16.2)), (d(70, 29.32), d(24, 18))]]),
 ('revsbotn', 'Revsbotn', FI, '§ 2', 'torsk', VAAR, (70.62, 24.68), [[(70.6433, 24.5672), (d(70, 39.46), d(24, 39.7))]]),   # ~Turnes, Kysserneset
 ('snofjord', 'Snøfjorden og Bakfjorden', FI, '§ 2', 'torsk', VAAR, (70.8084, 24.556), [[(70.8689, 24.388), (70.9048, 24.5499)]]),   # ~Skjarvodden
 ('eiter', 'Eiterfjorden', FI, '§ 2', 'torsk', VAAR, (70.9732, 24.6815), [[(70.9885, 24.683), (70.9925, 24.692), (70.9887, 24.7682)]]),   # ~Garpeskjær is taken as the skerry off the west side of the mouth
 ('kulfjord', 'Kullfjorden', FI, '§ 2', 'torsk', VAAR, (70.95, 24.86), [[(70.9887, 24.7682), (d(70, 58.48), d(24, 57.9))]]),
 ('rygge', 'Ryggefjorden og Kobbefjorden', FI, '§ 2', 'torsk', VAAR, (70.9203, 25.0389), [[(d(70, 58.48), d(24, 57.9)), (70.9789, 25.3299)]]),
 ('vannfjord', 'Vannfjorden', FI, '§ 2', 'torsk', VAAR, (71.02, 25.45), [[(70.9943, 25.3964), (71.0243, 25.3877)]]),   # ~Straumsnæringen, Innerværet
 ('lafjord', 'Lafjorden', FI, '§ 2', 'torsk', VAAR, (70.87, 25.48), [[(70.9194, 25.5316), (70.908, 25.6144)]]),
 ('sarnes', 'Sarnesfjorden', FI, '§ 2', 'torsk', VAAR, (70.9704, 25.755), [[(70.9462, 25.723), (70.9535, 25.858), (70.977, 25.965)]]),   # ~Klubben lykt is taken as the light Søre Honningsvåg; Storbukta is the head of the bay behind it
 ('strandbukta', 'Strandbukta', FI, '§ 2', 'torsk', VAAR, (70.769, 25.6431), [[(70.7579, 25.6893), (70.7878, 25.7297)]]),
 ('billefjord', 'Indre Porsangerfjorden', FI, '§ 2', 'torsk', VAAR, (70.33, 25.12), [[(70.4012, 25.247), (70.3804, 25.4928)]]),
 ('okslebesby', 'Oksfjorden i Lebesby', FI, '§ 2', 'torsk', VAAR, (70.9873, 27.5339), [[(71.0422, 27.4993), (71.0238, 27.4317)]]),
 ('tana', 'Tanafjorden', FI, '§ 2', 'torsk', VAAR, (70.6, 28.35), [[(70.7141, 28.2664), (70.6835, 28.5091)]]),   # ~Gulgoneset
 ('varanger', 'Indre Varangerfjorden', FI, '§ 2', 'torsk', VAAR, (70.1, 29.3), [[(69.966, 29.622), (d(69, 58.6), d(29, 41.5)), (70.0472, 29.8482), (d(70, 3.63), d(29, 51.9))]]),   # from the mainland out to Bugøya
 # Møre og Romsdal
 ('tingvoll', 'Tingvollvågen', MR, '§ 4', 'alt', [101, 430], (62.9085, 8.1844), [[(62.8992, 8.1672), (62.9118, 8.1619)]]),   # ~Røttingneset is taken as the point on the north side of the mouth (the name is found only on the other side of the peninsula)
 ('karihavet', 'Karihavet', MR, '§ 4', 'alt', AR, (63.0243, 7.9629), [[(63.0405, 7.955), (63.0405, 7.972)], [(62.9984, 7.9531), (62.9993, 8.0012)]]),   # ~Boksaspneset
 ('kalland', 'Kallandsvågen', MR, '§ 4', 'alt', AR, (63.3377, 8.5401), [[(63.3185, 8.599), (63.3133, 8.6101)], [(63.3014, 8.5356), (63.3072, 8.4909), (63.3105, 8.445)], [(63.3323, 8.4545), (63.3323, 8.4621)]]),
 ('borgund', 'Borgundfjorden, Åsefjorden og Aspevågen', MR, '§ 5', 'np', VAR, (62.45, 6.2), [[(62.4374, 6.0567), (62.4637, 6.0714), (62.4686, 6.0914)], [(62.4666, 6.1104), (62.4666, 6.1244)], [(62.4686, 6.1473), (62.4686, 6.1545)], [(62.47, 6.225), (62.47, 6.252)], [(62.4259, 6.3581), (62.4259, 6.4063)], [(62.4225, 6.3051), (62.4225, 6.3244)]]),   # and the sounds out of it (Steinvågsundet, Brosundet and Nørvasundet in Ålesund, and by Vegsund)
 # Trøndelag
 ('borgenfj', 'Borgenfjorden og utenfor Straumen', NT, '§ 3', 'alt', AR, (63.8854, 11.3379), [[(63.837, 11.3236), (63.836, 11.2996), (63.8533, 11.2148), (63.858, 11.2015)]]),   # from the islets on to the shore at both ends
 ('verra', 'Verrasundet', 'FOR-1965-10-05-1', 'I', 'alt', AR, (63.8771, 10.8592), [[(63.9044, 10.9407), (63.9044, 10.9235)]]),   # ~the light in Verrasundet is taken as Sandsøra
 ('agdenes', 'Verrafjorden i Agdenes', 'FOR-1975-05-23-14', 'I', 'alt', [201, 415], (63.5655, 9.5645), [[(63.581, 9.5005), (63.5703, 9.487)]]),
 ('vals', 'Valsfjorden', ST, '§ 5', 'tid', [215, 430], (63.8096, 9.637), [[(63.8157, 9.6164), (63.8089, 9.5967), (63.7967, 9.6124)]]),   # from the shore out to Valsholman
 ('bjugn', 'Bjugnfjorden', ST, '§ 5', 'tid', [215, 430], (63.755, 9.68), [[(63.738, 9.6346), (63.7489, 9.6264), (63.7588, 9.6191)]]),
 ('hell', 'Hellfjorden', ST, '§ 5', 'tid', [215, 430], (64.1951, 10.2873), [[(64.2063, 10.2854), (64.2123, 10.2834), (64.2111, 10.302)]]),
 # south of 62° N
 ('sorgulen', 'Sørgulenfjorden', BR, '§ 1', 'alt', AR, (61.7227, 5.1084), [[(61.7426, 5.1191), (61.7408, 5.106)]]),
 ('midtgulen', 'Midtgulenfjorden', BR, '§ 1', 'alt', AR, (61.7284, 5.1752), [[(61.7387, 5.1513), (61.7337, 5.147)]]),
 ('bortne', 'Bortnefjorden', BR, '§ 1', 'alt', AR, (61.851, 5.36), [[(61.8565, 5.3262), (61.8468, 5.3263)]]),   # as the regulation's own sketch draws it
 ('brepoll', 'Bremangerpollen', BR, '§ 1', 'alt', AR, (61.8275, 4.9288), [[(61.797, 4.8841), (61.8438, 4.8606), (61.849, 4.862)], [(61.797, 4.8841), (61.797, 4.9145)]]),   # and across the sound at Sleneset, which is not Bremangerpollen
 ('torskanger', 'Torskangerpollen', SF, '§ 2', 'alt', [101, 531], (61.957, 5.0517), [[(61.9651, 5.0365), (61.963, 5.063)]]),
]
C = 0.05
def area(land, a, m, dbg=None):
    lines = [LineString([R.ll2frame(*p) for p in l]) for l in a[7]]; seed = R.ll2frame(*a[6])
    x0, y0, x1, y1 = shapely.union_all(lines + [shapely.Point(*seed)]).bounds
    W, ox, oy = land.water(max(0, x0 - m), max(0, y0 - m), x1 + m, y1 + m, C); ny, nx = W.shape
    cell = lambda x, y: (min(ny - 1, max(0, int((y - oy) / C))), min(nx - 1, max(0, int((x - ox) / C))))
    def reach(e, u):   # a line that ends in the sea of this map (a skerry, an old position) goes on until it meets land, at most 1.5 km
        u = u / (np.hypot(*u) or 1)
        for t in np.arange(0.0, 1.5, 0.02):
            if not W[cell(*(e + u * t))]: return e + u * (t + 0.05), t
        return e + u * 1.5, 9
    wall = np.zeros(W.shape, bool); ext = []
    for l in lines:
        c = np.array(l.coords); p, ta = reach(c[0], c[0] - c[1]); q, tb = reach(c[-1], c[-1] - c[-2]); ext += [ta, tb]; c = np.vstack([p, c, q])
        for A_, B_ in zip(c[:-1], c[1:]):
            s = max(2, int(np.hypot(*(B_ - A_)) / (C * 0.25)))
            for x, y in zip(np.linspace(A_[0], B_[0], s), np.linspace(A_[1], B_[1], s)):
                j, i = cell(x, y); wall[j:j + 2, i:i + 2] = True
    sea = W & ~wall; lab, _ = ndimage.label(sea)
    js, is_ = np.nonzero(sea); sj, si = cell(*seed); k = np.argmin((js - sj) ** 2 + (is_ - si) ** 2); n = lab[js[k], is_[k]]; inn = lab == n
    leak = inn[0].any() or inn[-1].any() or inn[:, 0].any() or inn[:, -1].any()
    km2 = float(np.count_nonzero(inn)) * C * C
    if dbg is not None: dbg.update(W=W, sea=sea, inn=inn, ox=ox, oy=oy, st=(js[k], is_[k]))
    if leak: return None, dict(km2=km2, ext=ext, leak=True, seed=round(float(np.hypot(js[k] - sj, is_[k] - si)) * C, 2))
    # the sea the wall itself stands on goes with the nearest side, and the land is halved as in regler.py
    j, i = np.nonzero(inn); j0, j1, i0, i1 = max(0, j.min() - 40), min(ny, j.max() + 41), max(0, i.min() - 40), min(nx, i.max() + 41)
    cl = R.spread(sea[j0:j1, i0:i1], inn[j0:j1, i0:i1].astype(np.int32))
    g = R.trace(cl == 1, ox + i0 * C, oy + j0 * C, C, 0.12); g = R.snap(g, MultiLineString(lines), 0.15)
    P = np.column_stack([ox + (is_ + 0.5) * C, oy + (js + 0.5) * C]); got = shapely.contains_xy(g, P[:, 0], P[:, 1]); want = inn[js, is_]
    return g, dict(km2=round(km2, 1), ext=[round(float(t), 2) for t in ext], n=shapely.get_num_coordinates(g), feil=round(100 * float(np.mean(got[want] == False)), 2), utenfor=round(float(np.count_nonzero(got & ~want)) * C * C, 2),
                   seed=round(float(np.hypot(js[k] - sj, is_[k] - si)) * C, 2))
# the county from Kartverket (Kommuneinfo, ws.geonorge.no), its sea too, cut 1 km outside the baseline there is in rules.json; the game asks for the baseline itself
def nordland(blin):
    f = os.path.join(R.CACHE, 'fylke-18.json')
    if not os.path.exists(f):
        import fetch; os.makedirs(R.CACHE, exist_ok=True); json.dump(fetch.get('https://ws.geonorge.no/kommuneinfo/v1/fylker/18/omrade', params={'utkoordsys': 25833}).json(), open(f, 'w'))
    dec = lambda a: np.cumsum(np.asarray(a, float).reshape(-1, 2), axis=0) * R.U
    b = shapely.union_all([shapely.Polygon(dec(r[0]), [dec(h) for h in r[1:]]).buffer(0) for r in blin]).buffer(1)
    g = shapely.intersection(R.to_frame(shapely.geometry.shape(json.load(open(f))['omrade'])).buffer(0), b).simplify(0.3)
    print('OK   nordland', shapely.get_num_coordinates(g), [round(v) for v in g.bounds])
    return dict(id='nordland', n='Nordland', f='FOR-1989-10-04-999', p='§ 1', a='natt', t=[1001, 430], r=R.rings(g))
def areas(land, blin, vis=True):
    out, bad = [], []
    for a in A:
        for m in (12, 30, 70):
            g, i = area(land, a, m)
            if g is not None: break
        if vis: print(('FEIL ' if g is None else 'OK   ') + a[0].ljust(12), i)
        if g is None: bad.append(a[0]); continue
        out.append({k: v for k, v in dict(id=a[0], n=a[1], f=a[2], p=a[3], a=a[4], t=a[5], r=R.rings(g)).items() if v is not None})
    if bad: raise SystemExit('lokal: linja stenger ikke for ' + ', '.join(bad) + '; rules.json er ikke skrevet')
    return out + [nordland(blin)]
SRC = 'Lovdata, lokale forskrifter om snurrevad og notredskaper (lest 2026-12-22), linjene tegnet mot spillets kystlinje i tools/rules/lokal.py'
if __name__ == '__main__':
    md = sys.argv[1] if len(sys.argv) > 1 else os.path.join(R.ROOT, 'tools', 'map', 'out', 'game')
    D = json.load(open(R.OUT, encoding='utf-8')); D['lokal'] = areas(R.Land(md), D['blin']); D['src']['lokal'] = SRC
    s = json.dumps(D, separators=(',', ':'), ensure_ascii=False); open(R.OUT, 'w').write(s)
    print(f'{R.OUT}: {len(s) / 1e6:.2f} MB, lokal {len(D["lokal"])} områder, {len(json.dumps(D["lokal"], separators=(",", ":"))) / 1000:.1f} kB')
