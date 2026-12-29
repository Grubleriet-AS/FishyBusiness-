# Hva skjer med været i spillet om Norges 32 klimapunkter byttes til de nye (tools/climate/fetch.py --check <fil>)? Regner som spillet:
# de tre nærmeste punktene (1/d2), forholdet til Senja, vinden dempet med potensen 0,2 og holdt i 0,92-1,12 (core/03-simulation.js).
# Under står temperaturen slik spillet får den (Senjas egen kurve AIRT + avviket fra Senja) mot ERA5 over sjøen: hvor nær kilden den er nå og med de nye.
#   python3 tools/verden/vaereffekt.py <ny.json>
import sys, os, json, numpy as np
HER = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HER, '..', 'map')); import frame
O = json.load(open(os.path.join(HER, '..', '..', 'src', 'data', 'climate.json')))['pts']; N = json.load(open(sys.argv[1]))
H = dict(Fredrikstad=(59.2, 10.95), Egersund=(58.45, 6.0), Bergen=(60.4, 5.3), Ålesund=(62.47, 6.15), Rørvik=(64.86, 11.24), Bodø=(67.28, 14.4), Svolvær=(68.23, 14.57), Senja=(69.48, 18.05), Tromsø=(69.65, 18.96), Honningsvåg=(70.98, 25.97), Båtsfjord=(70.63, 29.72), Vikingbanken=(60.0, 2.0), Lerwick=(60.15, -1.14))
def ved(P, la, lo):
    x, y = frame.to_nat(np.array([p['lon'] for p in P]), np.array([p['lat'] for p in P])); a, b = frame.to_nat(lo, la); d = np.hypot(x - a, y - b); i = np.argsort(d)[:3]; w = 1 / np.maximum(d[i], .01) ** 2; w /= w.sum()
    r = next(p for p in P if p['n'] == 'Senja'); v = lambda k: sum(q * np.array(P[j][k], float) for j, q in zip(i, w)); f = lambda k: np.clip(v(k) / np.array(r[k], float), .3, 3)
    return np.clip(f('wmax') ** .2, .92, 1.12), v('t') - np.array(r['t']), 0.18 * np.log(f('p')), v('sst') - np.array(r['sst'])
print(f'{"":14}vind i forhold til Senja  |  luft, avvik fra Senja (°C) | sjø (°C)     (vinter: des-feb, sommer: jun-aug)')
V, S = [11, 0, 1], [5, 6, 7]
for n, (la, lo) in H.items():
    a, b = ved(O, la, lo), ved(N, la, lo); m = lambda q, i: q[i].mean()
    print(f'{n:13} vinter {m(a[0], V):.2f} -> {m(b[0], V):.2f}  sommer {m(a[0], S):.2f} -> {m(b[0], S):.2f} | vinter {m(a[1], V):+.1f} -> {m(b[1], V):+.1f}  sommer {m(a[1], S):+.1f} -> {m(b[1], S):+.1f} | {a[3].mean():+.1f} -> {b[3].mean():+.1f}')
A = np.array([-2.5, -2.5, -1.5, 1.5, 5.5, 9, 12, 11.5, 8, 3.5, 0.5, -1.5])   # AIRT i core/03-simulation.js
o, n = [{p['n']: np.array(p['t'], float) for p in P} for P in (O, N)]; d = []
print('\nvinteren, °C: ERA5 over sjøen | i spillet nå | med nye tall')
for k in o:
    if k not in n: continue
    e, a, b = n[k][V].mean(), (A + o[k] - o['Senja'])[V].mean(), (A + n[k] - n['Senja'])[V].mean(); d.append((abs(a - e), abs(b - e))); print(f'{k:15} {e:6.1f} | {a:6.1f} | {b:6.1f}')
print('avvik fra kilden, median: nå %.1f °C, med nye tall %.1f °C (%d punkter)' % (*np.median(d, axis=0), len(d)))
