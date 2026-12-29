# How far the game's map frame (UTM 33, core/00-proj.js) can grow before it stretches the map, and how many frames the world needs.
#   python3 tools/verden/ramme.py     prints the harbours' scale k, the tiles inside the frame and a greedy cover of the rest (seconds)
import collections, numpy as np, felles as F
from pyproj import Proj, Transformer
W = {'Husøy (NO)': (17.7, 69.55), 'Reykjavik (IS)': (-21.9, 64.15), 'Tórshavn (FO)': (-6.77, 62.0), 'Lerwick (UK)': (-1.14, 60.15), 'Peterhead (UK)': (-1.77, 57.5), 'Newlyn (UK)': (-5.55, 50.1), 'Castletownbere (IE)': (-9.91, 51.65), 'Hirtshals (DK)': (9.96, 57.6),
     'Helsinki (FI)': (25, 60.1), 'IJmuiden (NL)': (4.6, 52.46), 'Le Guilvinec (FR)': (-4.28, 47.8), 'A Coruña (ES)': (-8.4, 43.37), 'Nuuk (GL)': (-51.7, 64.18), "St. John's (CA)": (-52.7, 47.56), 'Gloucester (US)': (-70.66, 42.6)}
T = Transformer.from_crs(4326, 25833, always_xy=True); P = Proj('EPSG:25833'); km = lambda lo, la: (lambda E, N: ((np.asarray(E) + 250000) / 1000, (8050000 - np.asarray(N)) / 1000))(*T.transform(lo, la))
for n, (lo, la) in W.items():
    x, y = km(lo, la); f = P.get_factors(lo, la); print(f'{n:22} x {x:6.0f}  y {y:6.0f}  k {f.meridional_scale:.3f}  gamma {f.meridian_convergence:6.1f}  {"today" if -1100 <= x <= 2500 and -1250 <= y <= 1720 else "south" if -1100 <= x <= 2500 and y <= 2750 else "outside"}')
lo, la, w = F.tiles(); x, y = km(lo, la); near = np.abs((lo - 15 + 180) % 360 - 180) < 60; inn = lambda y1: near & (x >= -1100) & (x <= 2500) & (y >= -1250) & (y <= y1)
print(len(lo), 'coast tiles in the world,', int(((la <= 72) & (la >= -60)).sum()), 'between 60 S and 72 N,', len(set(w)), 'areas')
for t, y1 in (('today (to 57.5 N)', 1720), ('south to 46.5 N', 2750)): m = inn(y1) & (w != 'NOR'); print(t, int(m.sum()), collections.Counter(w[m].tolist()).most_common(26))
R = 6371; left = ~inn(2750) & (la > -60) & (la < 72.5); n0 = left.sum(); s = 0   # the rest: frames of 3600 x 4000 km, transverse Mercator round their own meridian (k <= 1.04)
def cover(l0, p0):
    d = np.radians((lo - l0 + 180) % 360 - 180); f = np.radians(la); X = R * np.arctanh(np.clip(np.cos(f) * np.sin(d), -.999, .999)); Y = R * (np.arctan2(np.tan(f), np.cos(d)) - np.radians(p0)); return (np.abs(X) <= 1780) & (np.abs(Y) <= 2000) & (np.abs(d) < 1.2)
C = [(l, p, cover(l, p)) for l in range(-180, 180, 5) for p in range(-50, 71, 5)]
for i in range(1, 25):
    l, p, c = max(C, key=lambda q: (q[2] & left).sum()); g = c & left; s += g.sum(); print(i, f'lon {l} lat {p}: {int(g.sum())} tiles, {s / n0:.0%} in all', [a for a, _ in collections.Counter(w[g].tolist()).most_common(6)]); left &= ~c
