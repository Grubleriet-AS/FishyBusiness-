# Usage: python3 -I tools/kalibrering/tral_tabell.py hal.json punkt1.json [punkt2.json …] [--ut src/data/tral.json]
# The bottom trawl's catch table (steg 32a, H4a of docs/planer/havsteget-h4-tral.md, read by src/js/core/10f-trawl.js): kilos an hour of
# towing for a trawler of 60 m by species, main area, month, depth and statistical location, from the ERS hauls of Norwegian trawlers of
# 28 m and over north of 62° N, 2024-2026 (ers_tral.py --hal), looked up on the game's own chart (tral_punkt.mjs).
#   rate = b[area][month] × g[depth] × l[location] (× the game's stock factor for the year, taken out here)
# fitted by iterative scaling so that every area-month, depth and location that has hauls gets the kilos its hauls took. A factor
# with few hauls is drawn towards what the others say (an area-month by K_AM hauls, a location by K_L), and a location's towards LOK0 of its
# area's mean: where few or no trawlers tow the fish is thinner than where they do (0.6 assumed). The vessel's length is a factor of its own and left out of the table (1 for 55-65 m).
import json, sys
import numpy as np

SP = {'torsk': ['COD'], 'hyse': ['HAD'], 'sei': ['POK'], 'snabeluer': ['REB'], 'uer': ['REG', 'RED'], 'blakveite': ['GHL'], 'lange': ['LIN'], 'brosme': ['USK'], 'kveite': ['HAL'], 'breiflabb': ['MON', 'ANF']}
D = [100, 175, 225, 275, 325, 375, 450, 600, 850]; DE = [150, 200, 250, 300, 350, 400, 500, 700]
LEN = [45, 55, 65, 72]; K_AM, K_L, LOK0, NA, NL = 20, 15, 0.6, 80, 8

def main(argv):
    ut = argv[argv.index('--ut') + 1] if '--ut' in argv else None; fs = [a for i, a in enumerate(argv) if a != '--ut' and (i == 0 or argv[i - 1] != '--ut')]
    H = json.load(open(fs[0])); P = [p for f in fs[1:] for p in json.load(open(f)) if p[2]]
    n = len(P); hom = [p[2] for p in P]; areas = sorted({a for a in hom if hom.count(a) >= NA}) + ['x']; ai = {a: i for i, a in enumerate(areas)}
    A = np.array([ai.get(a, len(areas) - 1) for a in hom]); M = np.array([int(H[p[0]][0][5:7]) - 1 for p in P]); G = np.digitize([p[1] for p in P], DE)
    loks = sorted({p[3] for p in P if p[3]}); li = {l: i for i, l in enumerate(loks)}; L = np.array([li.get(p[3], len(loks)) for p in P]); nl = len(loks) + 1
    V = np.digitize([H[p[0]][5] or 60 for p in P], LEN); hrs = np.array([H[p[0]][7] / 60 for p in P]); cnt = np.bincount(L, minlength=nl); AM = A * 12 + M; nam = len(areas) * 12; namc = np.bincount(AM, minlength=nam)
    out = {'meta': {'src': 'Fiskeridirektoratet, elektronisk rapportering (ERS), fangstmeldinger fra norske trålere på 28 m og over nord for 62° N 2024–2026, NLOD (tools/kalibrering/tral_tabell.py)', 'hal': n, 'unit': 'kg an hour of towing for a trawler of 60 m; b by main area and month, g by depth, l by location'}, 'd': D, 'lok0': LOK0, 'sp': {}}
    cls = (V == 2); print(n, 'hauls,', len(areas), 'areas,', len(loks), 'locations')
    for sp, codes in SP.items():
        kg = np.array([sum(H[p[0]][11].get(c, 0) for c in codes) for p in P]); j = {'torsk': 0, 'hyse': 1, 'sei': 2, 'blakveite': 3}.get(sp); sf = np.array([p[5][j] for p in P]) if j is not None else np.ones(n)
        w = hrs * sf; mean = kg.sum() / n; a, m, c, g, l, v = np.ones(len(areas)), np.ones(12), np.ones(nam), np.ones(len(DE) + 1), np.full(nl, 1.0), np.ones(len(LEN) + 1); base = kg.sum() / w.sum()
        fit = lambda idx, size, f, k=0.0: np.maximum(1e-5, (np.bincount(idx, kg, size) + k * mean) / (np.bincount(idx, ex() / f[idx], size) + k * mean / f + 1e-9))
        ex = lambda: base * a[A] * m[M] * c[AM] * g[G] * l[L] * v[V] * w
        la = np.array([areas.index(x[:2]) if x[:2] in areas else len(areas) - 1 for x in loks] + [len(areas) - 1])
        for it in range(25):
            a = fit(A, len(areas), a); m = fit(M, 12, m); c = np.clip(fit(AM, nam, c, K_AM), 0.05, 20); g = fit(G, len(g), g); l = np.clip(fit(L, nl, l, K_L), 0.01, 8); v = fit(V, len(v), v)
            s = np.bincount(la, l * cnt, len(areas)) / np.maximum(1, np.bincount(la, cnt, len(areas))); s = np.where(s > 0, s, 1); l = l / s[la]; a = a * s   # the mean location of an area is 1
            s = v[2]; v = v / s; base *= s; s = np.average(g, weights=np.bincount(G, minlength=len(g))); g = g / s; base *= s
        l = (cnt * l + K_L * LOK0) / (cnt + K_L); e60 = ex()
        B = [[round(float(base * a[i] * m[k] * c[i * 12 + k]), 1) for k in range(12)] for i in range(len(areas))]
        out['sp'][sp] = {'b': {ar: [int(round(x)) if x >= 20 else x for x in B[i]] for ar, i in ai.items()}, 'g': [round(float(x), 2) for x in g], 'l': {loks[i]: round(float(l[i]), 2) for i in range(len(loks)) if cnt[i] >= NL}}
        r = lambda q: kg[q].sum() / max(1, e60[q].sum())
        print(f"{sp:10s} {kg.sum() / hrs.sum():6.0f} kg/h  depth", ' '.join(f'{x:.2f}' for x in g), ' length', ' '.join(f'{x:.2f}' for x in v), ' real/table 55-65 m by month', ' '.join(f'{r(cls & (M == k)):.2f}' for k in (1, 3, 5, 10)))
    # the beaked redfish beside the other species by main area and month (kilos to kilos): the notes the NPC fleet's grounds are weighed by
    # (tools/npc/fiske.py) do not have it, so the trawlers' weights are multiplied by 1 + this (05d-hav.js havData)
    reb = np.array([H[p[0]][11].get('REB', 0) for p in P], float); alt = np.array([sum(H[p[0]][11].values()) for p in P], float) - reb
    out['rs'] = {ar: [round(float(reb[q].sum() / max(1, alt[q].sum())), 2) if (q := (A == i) & (M == k)).sum() >= 20 else 0 for k in range(12)] for ar, i in ai.items() if ar != 'x'}
    if ut:
        # (the sizes are sedler_tral.py's: kept)
        try: out.update({k: v for k, v in json.load(open(ut, encoding='utf-8')).items() if k in ('sz', 'sel')})
        except FileNotFoundError: pass
        open(ut, 'w', encoding='utf-8').write(json.dumps(out, ensure_ascii=False, separators=(',', ':'))); print('wrote', ut, len(json.dumps(out, separators=(',', ':'))) // 1024, 'KB')

main(sys.argv[1:])
