# Flisene (50 km, spillets rutenett) en ny kyst trenger, etter samme regel som Norges (tools/map/national.py tiles): sjø innen 20 km fra
# land, eller land innen 3 km fra sjøen. Landet er Overtures (divisions/division_area, land-flatene, med øyene). Skriver 'fliser' i
# tools/map/kyster.json. Leser alltid Overture, også når kysten har et lager: lageret (tools/map/ovarkiv.py) lages av flisene og har bare
# det de trenger, og nye fliser krever et nytt lager uansett. Er utgaven i kyster.json slettet, stopper den og sier det.
#   KYST_KYST=skottland python3 tools/verden/fliser.py
import sys, os, json, numpy as np
HER = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HER, '..', 'map'))
import ov, frame
from shapely import from_wkb, box, unary_union
from shapely.ops import transform
def main():
    f = os.path.join(HER, '..', 'map', 'kyster.json'); D = json.load(open(f, encoding='utf-8')); C = D['kyster'][ov.COAST]; land, reg = C['region']
    t = ov.features('divisions/division_area', tuple(C['boks']), ['geometry', 'subtype', 'class', 'country', 'region'], arkiv=False)
    G = [from_wkb(g) for g, s, c, k, r in zip(t.column('geometry').to_pylist(), t.column('subtype').to_pylist(), t.column('class').to_pylist(), t.column('country').to_pylist(), t.column('region').to_pylist())
         if c == 'land' and k == land and (s == 'region' and r == reg if reg else s == 'country')]
    nat = lambda x, y, z=None: frame.to_nat(np.asarray(x), np.asarray(y)); L = unary_union([transform(nat, g).buffer(0) for g in G]).simplify(0.05)
    k = L.boundary; Z = unary_union([L.buffer(20).difference(L), L.intersection(k.buffer(3))]); x0, y0, x1, y1 = Z.bounds; T = []
    # (the land border counts as a shore here: the tiles inland along it are taken out by the sea being more than 3 km away)
    S = [from_wkb(g) for g, s in zip(*[ov.features('base/land', tuple(C['boks']), ['geometry', 'subtype'], arkiv=False).column(c).to_pylist() for c in ('geometry', 'subtype')]) if s == 'land']
    A = unary_union([transform(nat, g).buffer(0) for g in S if g.geom_type in ('Polygon', 'MultiPolygon')]).simplify(0.05)
    for ty in range(int(y0 // 50), int(y1 // 50) + 1):
        for tx in range(int(x0 // 50), int(x1 // 50) + 1):
            b = box(tx * 50, ty * 50, tx * 50 + 50, ty * 50 + 50); q = Z.intersection(b)
            if q.is_empty or q.area < 0.04: continue
            hav = b.buffer(3).difference(A)
            if hav.area > 0.5 and (L.intersection(hav.buffer(3)).intersection(b).area > 0.04 or q.difference(A).area > 0.5): T.append([tx, ty])
    C['fliser'] = T; s = json.dumps(D, indent=1, ensure_ascii=False)
    import re; s = re.sub(r'\[\s+(-?\d+),\s+(-?\d+)\s+\]', r'[\1, \2]', s); s = re.sub(r'(\[-?\d+, -?\d+\],)\n\s+(?=\[)', r'\1 ', s); open(f, 'w', encoding='utf-8').write(s + '\n')
    print(len(G), 'flater,', round(L.area), 'km2 land,', len(T), 'fliser; x', min(t[0] for t in T) * 50, 'til', max(t[0] for t in T) * 50 + 50, 'y', min(t[1] for t in T) * 50, 'til', max(t[1] for t in T) * 50 + 50)
    med = [t for t in T if L.intersection(box(t[0] * 50, t[1] * 50, t[0] * 50 + 50, t[1] * 50 + 50)).area > 0.01]; print('med skotsk land', len(med), '; utenfor dagens ramme', [t for t in T if t[1] * 50 + 50 > frame.FRAME[3] or t[0] * 50 < frame.FRAME[0]])
if __name__ == '__main__': main()
