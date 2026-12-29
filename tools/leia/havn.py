#!/usr/bin/env python3
"""The ready ways between every place's berth and the fairway net (Autonav 2.0, steg 142, the waiting time): havn.js finds them with the planner's own search and
check, and they are put last in src/data/hovedled.b64, which 17e-hovedled.js reads (hledReady). To be run again when the net is (led.py bygg, sveip), for they
name its legs, and when a place, a quay or the depths by one have changed; a way that no longer holds is found out by the game, which then searches as before.
The mooring buoys of the harbour stand in the way when they are laid; the boats that lie there do not, for they come and go (the game goes round them, planAside).

    KYST_VEC=1 KYST_DIST=dist-vec node build.mjs, and then, taken up where it stopped (tools/leia/out/havn-<net>.jsonl):
    python3 tools/leia/havn.py lag [--sted id,id] [--del 1/2]     the ways
    python3 tools/leia/havn.py skjult                             where something stands that the chart's cells do not show
    python3 tools/leia/havn.py pakk [--ut fil]                    into the net's file
"""
import argparse, base64, collections, json, math, os, struct, sys, zlib
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); OUT = os.path.join(HERE, 'out')
sys.path.insert(0, HERE)
from ledside import work, lines
import led
FIL = os.path.join(ROOT, 'src', 'data', 'hovedled.b64')
# The boats, by class: in each the biggest a place takes has ways searched for her, and the others go them (havn.js LED.havn)
K, CELL = 100, 400   # (m: aapent)
CLASS = [['skiff'], ['trebat', 'teinekat', 'juksebat', 'snekke', 'plastsjark', 'sjark', 'hurtigsjark', 'garnsjark', 'breisjark', 'snurrevad11', 'sjarkny'], ['kyst15', 'snurrevad15', 'kyst21'], ['ringnot38'], ['autoliner'], ['snokrabbe'], ['bunntral'], ['pelagisk']]
PLACES = """async () => { const out = [], K = Object.keys(VESSELS); for (const p of PORTS){ if (p.p.y < -200) continue; const at = [Math.round(p.p.x * 1000), Math.round(p.p.y * 1000)]; await mapNeed(p.p, 1);
  out.push([p.id, ...at, K.filter(k => { try { return !placeWhy(p, k); } catch (e){ return false; } })]); const n = K.filter(k => { try { return VESSELS[k].len <= SITE_MAXLEN && (SITE_SILL[p.id] == null || siteFits(k, p.id)) && !!berthPose(p.id, k, 'naust'); } catch (e){ return false; } }); if (n.length) out.push([p.id + '~naust', ...at, n]); }
  return out; }"""
BOATS = "() => Object.fromEntries(Object.keys(VESSELS).map(k => { const b = farbBoat(k), bb = baneBoat(k); return [k, [b.L, b.B, b.T, dynSquat(dynCal(k).P, bb.vmax, false), bb.R, bb.vmax]]; }))"
setup = "() => { %s; }" % open(os.path.join(HERE, 'havn.js'), encoding='utf-8').read()


def bare(N): N = dict(N); N['head'] = {k: v for k, v in N['head'].items() if k not in 'lok'}; return N   # (the net alone, without ways that are in it already)


def lag(a, N):
    f = os.path.join(OUT, 'havn-%s.jsonl' % led.mark(N)); os.makedirs(OUT, exist_ok=True)
    Z = work(PLACES, [('steder', None)], f[:-1] + '.steder', 1)[-1]['r']; only = set(a.sted.split(',')) if a.sted else None; i, n = (int(v) for v in a.dele.split('/'))
    J = [(s, x, y, T) for s, x, y, T in sorted(Z, key=lambda z: (z[2] // 40000, z[1])) if not only or s in only][i - 1::n]
    have = {k for c in CLASS for k in c}; new = {t for *_, T in J for t in T} - have
    if new: print('båter uten klasse (CLASS):', sorted(new))
    work("([id, t]) => LED.havn(id, t)", [('%s|%d' % (s, k), [s, [t for t in c if t in T]]) for s, _, _, T in J for k, c in enumerate(CLASS) if set(c) & set(T)], f, a.par, fresh=40, secs=900, setup=setup)
    return f


def skjult(a, N):
    """The squares of 100 m where the chart's cells say there is room and there is not (havn.js LED.skjult), of the whole coast: {x0, y0, c, w, h} and a grid of bools"""
    f = os.path.join(OUT, 'skjult.jsonl'); man = json.load(open(os.path.join(ROOT, 'tools', 'map', 'out', 'game', 'manifest.json'))); J = [('%d,%d' % tuple(p['tile']), p['tile']) for p in man['packs'] if p['kind'] == 'vec']
    R = work('([x, y]) => LED.skjult(x, y)', sorted(J, key=lambda j: j[1][::-1]), f, a.par, fresh=12, secs=600, setup=setup); bad = [l['k'] for l in R if isinstance(l['r'], dict)]; R = {l['k']: l['r'] for l in R if isinstance(l['r'], list)}
    if len(R) < len(J): sys.exit('ruter uten svar, kjør om igjen: %s' % bad[:10])
    P = np.concatenate([np.array(r, 'i8').reshape(-1, 2) for r in R.values()]); k = json.load(open(os.path.join(OUT, 'kart.json'))); c = k['c']; H = {'x0': k['x0'], 'y0': k['y0'], 'c': c, 'w': k['w'], 'h': k['h']}; G = np.zeros((k['h'], k['w']), bool)
    G[P[:, 1] - k['y0'] // c, P[:, 0] - k['x0'] // c] = True; return H, G


def hav(a):
    """The sea outside the coast's tiles, on the sea floor's own squares of 1 km (havn.js LED.hav): (x0, y0 (km), the squares with 12 m of water or more and none less beside them, those that
    lie in a tile). There is no finer chart there in the game, and nothing stands in it"""
    L = {l['k']: l['r'] for l in work('ty => LED.hav(ty)', [(str(k), k) for k in range(62)], os.path.join(OUT, 'hav.jsonl'), a.par, setup=setup)}; r0 = L['0']; W = np.zeros((r0['h'], r0['w']), bool); T = W.copy()
    for k in range(62):
        for G, rows in ((W, L[str(k)]['wet']), (T, L[str(k)]['til'])):
            for d, q in enumerate(rows):
                for u, n in zip(q[::2], q[1::2]):
                    if k * 50 + d < len(G): G[k * 50 + d, u:u + n] = True
    P = np.pad(W | T, 1); O = W.copy()
    for b in (-1, 0, 1):
        for u in (-1, 0, 1): O &= P[1 + b:P.shape[0] - 1 + b, 1 + u:P.shape[1] - 1 + u]
    return r0['x0'], r0['y0'], O, T


def aapent(a, N):
    """Open water for every boat: cells of 400 m where all the water within them and `K` m to every side is 12 m or more (out/kart.bin, ledkart.mjs, and outside the coast's tiles hav) and
    nothing stands that the chart's cells do not show (skjult). {x0, y0, c, w, h} and the cells as a grid of bools, the sea floor's whole frame"""
    k = json.load(open(os.path.join(OUT, 'kart.json'))); A = np.fromfile(os.path.join(OUT, 'kart.bin'), 'u1').reshape(k['h'], k['w']) >= 4; c = k['c']; assert A.any(), 'kart.bin er fra før klassen 4: node tools/leia/ledkart.mjs'
    hx, hy, O, T = hav(a); f = 1000 // c; e = CELL // c * 5 // f   # (2 km more on every side than kart.bin has, so its edge is no edge)
    i0, j0 = k['x0'] // 1000 - round(hx) - e, k['y0'] // 1000 - round(hy) - e; big = lambda G: G[j0:j0 + k['h'] // f + 2 * e, i0:i0 + k['w'] // f + 2 * e].repeat(f, 0).repeat(f, 1)
    A = np.where(big(T), np.pad(A & ~skjult(a, N)[1], e * f), big(O)); P = np.pad(A, K // c)
    for ax in (0, 1):   # (the least of the cells K m to each side, one axis at a time)
        Q = P.copy()
        for d in range(1, K // c + 1): Q &= np.roll(P, d, ax) & np.roll(P, -d, ax)
        P = Q
    A = P[K // c:-(K // c), K // c:-(K // c)]; m = CELL // c; h, w = A.shape[0] // m, A.shape[1] // m; A = A[:h * m, :w * m].reshape(h, m, w, m).all((1, 3))
    # (and the rest of the frame, whose squares are of 1 km: a cell where each of them it lies over is open)
    H, W = O.shape[0] * 1000 // CELL, O.shape[1] * 1000 // CELL; at = lambda n: (np.arange(n) * CELL // 1000, (np.arange(n) * CELL + CELL - 1) // 1000); (v0, v1), (u0, u1) = at(H), at(W)
    G = O[np.ix_(v0, u0)] & O[np.ix_(v0, u1)] & O[np.ix_(v1, u0)] & O[np.ix_(v1, u1)]; y, x = j0 * 1000 // CELL, i0 * 1000 // CELL; assert j0 * 1000 % CELL == 0 == i0 * 1000 % CELL
    n = e * 1000 // CELL - 1; G[y + n:y + h - n, x + n:x + w - n] = A[n:h - n, n:w - n]; return {'x0': round(hx * 1000), 'y0': round(hy * 1000), 'c': CELL, 'w': W, 'h': H}, G


def runs(G):
    """The grid's rows as bytes: for each how many runs of open cells, then for each run the cells from the last one's end and its length, as numbers of 7 bits a byte"""
    out = bytearray()
    def put(v):
        while v > 127: out.append(v & 127 | 128); v >>= 7
        out.append(v)
    for row in G:
        e = np.flatnonzero(np.diff(np.concatenate([[0], row.astype('i1'), [0]]))); put(len(e) // 2); at = 0
        for a, b in zip(e[::2], e[1::2]): put(int(a) - at); put(int(b - a)); at = int(b)
    return bytes(out)


def pakk(a, N):
    f = os.path.join(OUT, 'havn-%s.jsonl' % led.mark(N)); R = {l['k']: l['r'] for l in lines(f) if isinstance(l['r'], list)}; V = work(BOATS, [('b', None)], f[:-1] + '.baater', 1)[-1]['r']; X, Y, A = N['X'], N['Y'], N['A']
    places = collections.defaultdict(list)
    for k in sorted(R, key=lambda k: (k.split('|')[0], int(k.split('|')[1]))): places[k.split('|')[0]] += [e for e in R[k] if e['w']]
    P = sorted(s for s in places if places[s]); B = sorted({e['type'] for s in P for e in places[s]}, key=lambda t: V[t]); T = sorted({m[0] for s in P for e in places[s] for m in e['m']}); ways = man = b''; n = q = 0
    for s in P:
        g0 = 0
        for e in places[s]:
            kept = set()
            for w in e['w']:
                x0, y0 = int(X[A[w['i']]]), int(Y[A[w['i']]]); p = w['p']
                if len(p) > 255 or w['len'] > 65535 or any(abs(v[0] - x0) > 8190 or abs(v[1] - y0) > 8190 for v in p): print('for lang:', s, e['type'], w['len'], len(p)); continue
                kept.add(w['g']); ways += struct.pack('<HBBHHBBB', P.index(s), B.index(e['type']), len(p), w['i'], w['len'], *w['r'], g0 + w['g']) + b''.join(struct.pack('<hhBB', round((v[0] - x0) * 4), round((v[1] - y0) * 4), min(255, int(v[2])), min(255, round(v[3] * 10))) for v in p); n += 1
            for t, g, d, k, mv in e['m']:
                if g not in kept: continue
                bits = sum(int(c) << 3 * i for i, c in enumerate(mv)); man += struct.pack('<HBBBB', P.index(s), T.index(t), g0 + g + 128 * d, k, len(mv)) + bits.to_bytes(-(-3 * len(mv) // 8), 'little'); q += 1
            g0 += 1 + max((w['g'] for w in e['w']), default=-1)
        assert g0 < 128, s
    M = bare(N); H, G = aapent(a, N); sea = runs(G); M['head']['o'] = dict(H, n=len(sea)); H, E = skjult(a, N); hid = runs(E); M['head']['k'] = dict(H, n=len(hid)); M['head']['l'] = {'n': n, 'q': q, 'p': P, 't': T, 'b': [[round(v, 3) for v in V[t]] for t in B]}; b = led.pack(M) + sea + hid + ways + man; print('åpent vann: %.0f km2, %.0f kB; skjult: %d ruter, %.0f kB' % (G.sum() * (CELL / 1000) ** 2, len(sea) / 1000, E.sum(), len(hid) / 1000))
    print('%d veier (%.0f kB) og %d manøvrer (%.0f kB) for %d steder; fila %.0f kB, %.0f kB pakket' % (n, len(ways) / 1000, q, len(man) / 1000, len(P), len(b) / 1000, len(zlib.compress(b, 9)) / 1000)); open(a.ut or FIL, 'w').write(base64.b64encode(b).decode())
    none = [(s + ' ' + e['type'], ' '.join(sorted(set(e['why'] if isinstance(e['why'], list) else [e['why']]))) if e.get('why') else '') for k, r in R.items() for s in [k.split('|')[0]] for e in r if not e['w']]; print('uten vei: %d' % len(none), collections.Counter(w for _, w in none).most_common(8))
    print('feilet:', [(l['k'], l['r'].get('feil')) for l in lines(f) if isinstance(l['r'], dict) and l['k'] not in R][:8])


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('hva', choices=['lag', 'skjult', 'pakk']); ap.add_argument('--sted', default=''); ap.add_argument('--del', dest='dele', default='1/1'); ap.add_argument('--par', type=int, default=3); ap.add_argument('--ut', default='')
    a = ap.parse_args(); N = bare(led.load(FIL)); {'lag': lag, 'skjult': skjult, 'pakk': pakk}[a.hva](a, N)
