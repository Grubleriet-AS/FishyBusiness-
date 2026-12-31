#!/usr/bin/env python3
"""The fairway net for every size of boat (Autonav 2.0 F4 «Hovedleden», steg 144): Kystverket's fairways as today's Autonav has them
(src/data/leinett.json, tools/leia/leinett.py and bake.py), measured leg by leg on the planner's own map (led.js, 17-farbar.js) and
laid with what each leg has room for: how wide for each depth, the least water, the lowest deck. Out comes src/data/hovedled.b64, which
17e-hovedled.js reads; leinett.json is not touched.

    node build.mjs (with the whole coast and the vec packs in dist-vec/), then, each step kept in tools/leia/out/ and taken up where it stopped:
    python3 tools/leia/led.py maal        every leg of today's net measured
    python3 tools/leia/led.py bygg        that, the short cuts, the ways of their own (the big boats', the far quays', where the net
                                          goes a detour, between the quays of kaipar.json), and the file (two or three hours the first time)
    python3 tools/leia/led.py sveip       the file, every tight leg and turn swept with the whole hull; what it finds is shut for that boat in
                                          the file (run again till it finds nothing)
"""
import argparse, base64, collections, hashlib, heapq, json, math, os, subprocess, sys, zlib
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); OUT = os.path.join(HERE, 'out')
sys.path.insert(0, HERE)
from ledside import work, lines
D = [1.2, 1.7, 2.6, 3.5, 4.5, 5.2, 6.5, 8, 9.4]   # led.js LED.D

key = lambda a, b: '%d,%d,%d,%d' % (*a, *b) if a <= b else '%d,%d,%d,%d' % (*b, *a)
xy = lambda k: [int(v) for v in k.split(',')]


def base():
    """The legs of today's net, each once: {key}"""
    N = json.load(open(os.path.join(ROOT, 'src', 'data', 'leinett.json'), encoding='utf-8')); P = list(zip(N['nodes'][::2], N['nodes'][1::2]))
    return {key(P[a], P[b]) for w in N['ways'] for a, b in zip(w, w[1:]) if math.dist(P[a], P[b]) > 1}


# the order along the coast: strips of 40 km from the north, so the jobs after each other share the map's tiles
def order(K):
    def f(k): a = xy(k); y = (a[1] + a[3]) / 2; x = (a[0] + a[2]) / 2; s = int(y // 40000); return (s, x if s % 2 else -x)
    return sorted(K, key=f)


MAAL = "async a => ({p:await LED.pieces(...a), s:SJO.on ? sjoIn(Math.min(a[0], a[2]) / 1000 - 0.1, Math.min(a[1], a[3]) / 1000 - 0.1, Math.max(a[0], a[2]) / 1000 + 0.1, Math.max(a[1], a[3]) / 1000 + 0.1).length : 0})"


def measure(K, name, par):
    """The legs' pieces: {key: [[w ...], d, u] ...}, the least of the map with the chart's own depths at the harbours (#dybde2) and
    without them, where a leg comes into one of their windows"""
    A = {l['k']: l['r'] for l in work(MAAL, [(k, xy(k)) for k in order(K)], os.path.join(OUT, name + '.jsonl'), par)}
    B = {l['k']: l['r'] for l in work(MAAL, [(k, xy(k)) for k in order(k for k in K if A[k].get('s'))], os.path.join(OUT, name + '-uten.jsonl'), par, flags='')}
    R = {}
    for k in K:
        a = A[k]
        if 'p' not in a: print('ikke målt', k, a); continue
        p = a['p']
        if k in B and 'p' in B[k]: p = [[[min(v) for v in zip(q[0], r[0])], min(q[1], r[1]), min(q[2], r[2])] for q, r in zip(p, B[k]['p'])]
        R[k] = p
    return R


# ---- the boats, and what each can use (17e-hovedled.js hledNeeds, hledOpen, hledTurn) ----
def boats():
    f = os.path.join(OUT, 'baater.json')
    if not os.path.exists(f):
        js = "() => Object.fromEntries(Object.keys(VESSELS).map(k => { const b = farbBoat(k), bb = baneBoat(k); let sq = 0; try { sq = dynSquat(dynCal(k).P, bb.vmax, false); } catch (e){} return [k, {L:b.L, B:b.B, T:b.T, sq, R:bb.R, v:bb.vmax, air:Math.max(2, Math.min(16, b.L * 0.35))}]; }))"
        r = work(js, [('b', None)], f + 'l', 1); json.dump(r[-1]['r'], open(f, 'w'))
    return json.load(open(f))


# her draught raised to what the net's class asks of the water (VEI's last argument), so a way found for her is open to her in the net
def deep(b): z = b['T'] + KEEL + b['sq']; return [round(D[cls(z)] - KEEL - b['sq'], 3)] if cls(z) < len(D) else []
KEEL, SIDE = 0.47, 2   # 17-farbar.js FARB.keel less FARB.eps, FARB.side
cls = lambda z: next((i for i, d in enumerate(D) if d >= z - 1e-9), len(D))


def opens(b, w, u):
    """0 shut, 1 open at full speed, 2 open slowly. (The deck by the game's rule for her height, 17c-plan.js planBoat, with no tide taken
    off: at worst shut here and open in the game.)"""
    c = b['B'] / 2 + SIDE; f, s = cls(b['T'] + KEEL + b['sq']), cls(b['T'] + KEEL)
    if u < b['air'] + 1: return 0
    return 1 if f < len(D) and w[f] >= c else 2 if s < len(D) and w[s] >= c else 0


least = lambda p: ([min(v) for v in zip(*(q[0] for q in p))], min(q[1] for q in p), min(q[2] for q in p))


class Graph:
    """Legs, {key: length}, as places and their neighbours"""
    def __init__(s, legs):
        s.adj = {}
        for k, l in legs.items(): a = xy(k); p, q = (a[0], a[1]), (a[2], a[3]); s.adj.setdefault(p, []).append((q, l)); s.adj.setdefault(q, []).append((p, l))

    def comps(s):
        C = {}; n = 0
        for r in s.adj:
            if r in C: continue
            C[r] = n; st = [r]
            while st:
                u = st.pop()
                for v, _ in s.adj[u]:
                    if v not in C: C[v] = n; st.append(v)
            n += 1
        return C

    def far(s, a, lim, to=None):
        d = {a: 0}; H = [(0, a)]; done = {}
        while H:
            f, u = heapq.heappop(H)
            if u in done: continue
            done[u] = f
            if u == to: break
            for v, l in s.adj.get(u, ()):
                if f + l <= lim and f + l < d.get(v, 1e18): d[v] = f + l; heapq.heappush(H, (f + l, v))
        return done


length = lambda k: math.dist(xy(k)[:2], xy(k)[2:])


# ---- straight short cuts over open water ----
def snar(R):
    """The keys of the short cuts, laid against the legs with room for the biggest boat (ledsnar.mjs)"""
    f = os.path.join(OUT, 'snar.json')
    if not os.path.exists(os.path.join(OUT, 'kart.bin')): subprocess.run(['node', os.path.join(HERE, 'ledkart.mjs')], check=True)
    if not os.path.exists(f):
        P = sorted({p for k in R for p in (tuple(xy(k)[:2]), tuple(xy(k)[2:]))}); I = {p: i for i, p in enumerate(P)}
        L = [[I[tuple(xy(k)[:2])], I[tuple(xy(k)[2:])]] for k, p in R.items() if min(least(p)[0]) >= 25]
        json.dump({'nodes': P, 'legs': L}, open(f + '.inn', 'w')); subprocess.run(['node', os.path.join(HERE, 'ledsnar.mjs'), f + '.inn', f + '.ut'], check=True)
        json.dump([key(P[a], P[b]) for a, b in json.load(open(f + '.ut'))], open(f, 'w'))
    return set(json.load(open(f)))


# ---- ways of their own where a boat cannot follow the fairway ----
VEI = """async ([ax, az, bx, bz, type, side, T]) => { fixBoats = () => []; if (!LED.farb){ LED.farb = farbBoat; LED.lowW = planLowWater; } farbBoat = t => T && t === type ? Object.assign({}, LED.farb(t), {T}) : LED.farb(t); planLowWater = (...a) => { const r = LED.lowW(...a); return T ? {Hmin:r.Hmin, lv:Math.min(0, r.lv)} : r; }; let r = null; for (const turn of [false, true]) if (!r || !r.bane) r = await planBane({x:ax / 1000, y:az / 1000}, {x:bx / 1000, y:bz / 1000}, type, {near:true, end:false, side, hrs:360, alt:false, room:PLAN.room, turn});   // (from the other end too, before it says there is none)
  return r.bane ? {q:r.bane.Q.map(q => [Math.round(q[0]), Math.round(q[1])]), len:Math.round(r.bane.len)} : {why:r.why[0], cause:r.cause, at:r.at && r.at.map(Math.round)}; }"""


def around(R, b, name, side, par):
    """For one boat: between the places where the net open to her meets the legs shut to her, a way searched by the planner itself, with
    more room to the sides than it asks (side, m), wherever the open net has none or goes a clear detour. The keys of the ways' legs"""
    st = {k: opens(b, *least(p)[::2]) for k, p in R.items()}
    G = Graph({k: length(k) for k in R if st[k]}); C = G.comps(); size = collections.Counter(C.values()); shut = Graph({k: length(k) for k in R if not st[k]}); jobs = set()
    for a in shut.adj:
        if a not in C or size[C[a]] < 4: continue
        # the places by the open net that this one reaches over shut legs, the nearest first
        near = sorted((l, q) for q, l in shut.far(a, 30000).items() if q != a and q in C and size[C[q]] >= 4)
        for l, q in near[:3]:
            if C[a] != C[q] or q not in G.far(a, l * 1.25 + 500, q): jobs.add(key(a, q))
    tail = ',%s,%d' % (name, side)
    r = {l['k']: l['r'] for l in work(VEI, [(k + tail, xy(k) + [name, side]) for k in order(jobs)], os.path.join(OUT, 'vei.jsonl'), par, fresh=40, secs=300)}
    ways = [v['q'] for k, v in r.items() if k.endswith(tail) and v.get('q')]
    print('%s, %d m til sidene: %d strekk spurt, %d veier' % (name, side, len(jobs), sum(1 for k in jobs if r.get(k + tail, {}).get('q'))), flush=True)
    return {key(tuple(u), tuple(v)) for q in ways for u, v in zip(q, q[1:]) if u != v}


# ---- ways out to the net from the quays that lie far from it ----
def quays(R, V, par, least_m=5000):
    """The fairways pass some places by: from the west of Dønna it is 19 km by water to the nearest, and the planner's own search for so far an
    end took minutes on a fast machine. From open water by every quay with more than `least_m` to the net, the planner's own ways to the nearest
    places on it: to one, and to one or two more where the way there over the net from the first is a clear detour (the other way out). For the
    biggest boat the place takes, and for smaller ones where hers goes round or there is none. A place that takes no boat has none (src/data/innseiling.json).
    The keys of the ways' legs"""
    st = {k: opens(V['kyst21'], *least(p)[::2]) for k, p in R.items()}; G = Graph({k: length(k) for k in R if st[k]}); C = G.comps(); main = collections.Counter(C.values()).most_common(1)[0][0]; P = sorted(p for p in C if C[p] == main)
    Z = work("() => PORTS.filter(p => p.p.y > -200).map(p => [p.id, Math.round(p.p.x * 1000), Math.round(p.p.y * 1000)])", [('steder', None)], os.path.join(OUT, 'steder.jsonl'), 1)[-1]['r']   # (not Svalbard's: there is no net there)
    near = {i: [p for p in P if math.dist(p, (x, z)) < 50000] for i, x, z in Z}; jobs = [(i, [i, near[i]]) for i, x, z in sorted(Z, key=lambda q: (q[2] // 40000, q[1])) if near[i] and min(math.dist(p, (x, z)) for p in near[i]) > least_m / 2]
    A = {l['k']: l['r'] for l in work("([id, Q]) => LED.quay(id, Q)", jobs, os.path.join(OUT, 'kaier.jsonl'), par, fresh=40)}; W = []
    for i, _ in jobs:
        a = A[i]
        if not a.get('s') or not a.get('c') or not a.get('t') or min(m for _, m in a['c']) <= least_m: continue
        c = sorted((m, near[i][k]) for k, m in a['c']); to = [c[0]]; far = [G.far(c[0][1], c[0][0] * 3 + 40000)]
        for m, p in c:
            if len(to) == 3 or m > min(c[0][0] * 2.5 + 15000, 40000): break
            if all(q[0] + f.get(p, 1e9) > 1.2 * m + 1500 for q, f in zip(to, far)): to.append((m, p)); far.append(G.far(p, m * 3 + 40000))
        W += [(i, key(tuple(a['s']), p), m, [t for t in V if t in a['t']]) for m, p in to]
    print('%d kaier over %.0f km fra nettet, %d veier spurt' % (len({w[0] for w in W}), least_m / 1000, len(W)), flush=True); got = {}; short = {}
    size = lambda t: V[t]['L']
    def ask(L, d=False, flags=None):
        tail = lambda t, side: ',%s,%d%s' % (t, side, ',null' + ('' if flags is None else ',uten') if d else '')
        r = {l['k']: l['r'] for l in work(VEI, [(k + tail(t, s), xy(k) + [t, s] + (deep(V[t]) if d else [])) for k, t, s in dict.fromkeys(L)], os.path.join(OUT, 'kaivei.jsonl'), par, fresh=12, secs=420, **({} if flags is None else {'flags': flags}))}
        for k, t, s in L:
            if r.get(k + tail(t, s), {}).get('q'): got.setdefault((k, t), r[k + tail(t, s)])
    names = lambda T: [max(T, key=size)] + [t for t in ('kyst21', 'sjark', 'skiff') if t in T and size(t) < size(max(T, key=size))]
    for n in range(4):
        # (the smaller only where the one before her has no way, or one clearly longer than the chart's cells say)
        L = [(k, names(T)[n]) for _, k, m, T in W if len(names(T)) > n and (n == 0 or (k, names(T)[n - 1]) not in got or got[k, names(T)[n - 1]]['len'] > 1.15 * m + 500)]
        for side in (6, 4): ask([(k, t, side) for k, t in L if (k, t) not in got])
        # (a way that goes round comes by other places on the net before the one the chart's cells pointed at: it ends at the first of them, and the net has the rest)
        grid = collections.defaultdict(list); [grid[p[0] // 1500, p[1] // 1500].append(p) for p in P]; new = {}
        for k, t in L:
            if (k, t) not in got or (k, t) in new: continue
            i, m = next((i, m) for i, q, m, _ in W if q == k); s = tuple(A[i]['s']); q = [tuple(u) for u in got[k, t]['q']]; q = q if q[0] == s else q[::-1]; d = 0; hit = None
            for u, v in zip(q, q[1:]):
                l = math.dist(u, v)
                for j in range(int(l // 200) + 1):
                    x, z = u[0] + (v[0] - u[0]) * j * 200 / max(l, 1), u[1] + (v[1] - u[1]) * j * 200 / max(l, 1); a, b = int(x // 1500), int(z // 1500)
                    if d + j * 200 > 1500 and (c := [p for e in (-1, 0, 1) for f in (-1, 0, 1) for p in grid[a + e, b + f] if math.dist(p, (x, z)) < 1200]): hit = (d + j * 200, min(c, key=lambda p: math.dist(p, (x, z)))); break
                if hit: break
                d += l
            if hit and hit[0] < 0.8 * got[k, t]['len'] and hit[1] not in [tuple(xy(k)[:2]), tuple(xy(k)[2:])]: new[k, t] = key(s, hit[1])
        for side in (6, 4): ask([(b, t, side) for (_, t), b in new.items() if (b, t) not in got])
        for (k, t), b in new.items():
            if (b, t) in got and got[b, t]['len'] < 0.95 * got[k, t]['len']: print('    %s: %.1f km ble %.1f km' % (t, got[k, t]['len'] / 1000, got[b, t]['len'] / 1000)); short[k, t] = b
    # (the planner goes by the depth itself and the lowest tide of the days ahead, the net by its classes at chart datum: over 4.3 m a boat that needs
    # 4.2 is let through by the first and stopped by the second, which has 3.5 and 4.5. A way with a leg shut to the boat it was searched for is
    # searched once more as the net counts, and then with the chart as it is without the harbours' own depths, #dybde2: the net holds for both)
    legs = lambda q: {key(tuple(u), tuple(v)) for u, v in zip(q, q[1:]) if u != v}
    def shut(L): M = measure({x for a in L for x in legs(got[a]['q'])}, 'veier', par); return [(k, t) for k, t in L if any(not opens(V[t], *least(M[x])[::2]) for x in legs(got[k, t]['q']))]
    bad = shut([a for a in got if a not in short]); old = {a: got.pop(a) for a in bad}
    # (10 m to the sides first: she asks for depth in whole cells of 4 m round her, and with 6 the deep water was often 5 m to a side where she needs 5.6)
    first = {}
    for flat in (None, ''):
        for side in (10, 6, 4):
            ask([(k, t, side) for k, t in bad if (k, t) not in got], True, flat)
            for a in shut([a for a in bad if a in got]): w = got.pop(a); first.setdefault(a, w)
    left = [a for a in bad if a not in got]; print('%d veier hadde en etappe stengt for båten, %d av dem søkt på nytt og åpne' % (len(bad), len(bad) - len(left)))
    for a in bad:
        if a in left: got[a] = first.get(a) or old[a]; print('  stengt et sted: %s %s, %.1f km' % (*a, got[a]['len'] / 1000))
    for i, k, m, T in W: print('  %-20s %6.1f km etter kartet: %s' % (i, m / 1000, ', '.join('%s %.1f' % (t, got[k, t]['len'] / 1000) for t in names(T) if (k, t) in got) or 'ingen vei'))
    return {key(tuple(u), tuple(v)) for k, g in got.items() if k not in short for u, v in zip(g['q'], g['q'][1:]) if u != v}


# ---- the net ----
# ---- ways where the net goes a detour ----
def tverr(R, V, par, t=1.2, far=45000, apart=5000, more=2500):
    """The fairways go along the coast and in to the towns, not always from one to the next: north along the west side of Dønna there was none, and she
    went round by the east, 38 nautical miles for 29. Between places of the net where the shortest way by sea on the coast's grid is much shorter
    (ledtverr.mjs), the planner's own way for an ocean vessel of 45 m, or for the 21 m vessel where that has none as short. The keys of the ways' legs"""
    f = os.path.join(OUT, 'tverr.json'); L = {k: length(k) for k, p in R.items() if opens(V['kyst21'], *least(p)[::2])}; P = sorted({p for k in L for p in (tuple(xy(k)[:2]), tuple(xy(k)[2:]))}); I = {p: i for i, p in enumerate(P)}
    json.dump({'nodes': P, 'legs': [[I[tuple(xy(k)[:2])], I[tuple(xy(k)[2:])], round(l, 1)] for k, l in sorted(L.items())]}, open(f + '.inn', 'w'))
    subprocess.run(['node', '--max-old-space-size=6000', os.path.join(HERE, 'ledtverr.mjs'), f + '.inn', f + '.ut', str(t), str(far), str(apart), str(more)], check=True)
    W = {key(P[a], P[b]): (g, n) for a, b, g, n in json.load(open(f + '.ut'))}; got = {}
    for name in ('autoliner', 'kyst21'):
        tail = ',%s,6,null' % name; ask = [k for k in W if k not in got]
        r = {l['k']: l['r'] for l in work(VEI, [(k + tail, xy(k) + [name, 6] + deep(V[name])) for k in order(ask)], os.path.join(OUT, 'tverrvei.jsonl'), par, fresh=12, secs=300)}
        for k in ask:
            q = r.get(k + tail, {})
            if q.get('q') and q['len'] < (W[k][0] * 1.1 + 1000 if name == 'autoliner' else W[k][1] * 0.92): got[k] = q
    print('%d omveier i nettet, %d av dem fikk en egen vei, %.0f km' % (len(W), len(got), sum(q['len'] for q in got.values()) / 1000), flush=True)
    return {key(tuple(u), tuple(v)) for q in got.values() for u, v in zip(q['q'], q['q'][1:]) if u != v}


# ---- between quays, where the planner's own way is shorter than the net's ----
def kaipar(R, V, par, reach=1200, apart=1500, t=1.05, more=500):
    """The pairs of quays in kaipar.json ([[from, to, boat] ...], par.py --til-nettet: the net's way was clearly longer than one the planner has found
    itself, or it took minutes to find one). The planner's own way from the sea by the one to the sea by the other, and of it what the net lacks: from the
    quay to the first place of the net it passes, where that is far, and between two places it passes, where the net between them is a detour. Each of
    these is searched once more by itself, so its ends are the net's own places. The keys of the ways' legs"""
    J = [tuple(j) for j in json.load(open(os.path.join(HERE, 'kaipar.json'), encoding='utf-8'))]; Z = {i: (x, z) for i, x, z in lines(os.path.join(OUT, 'steder.jsonl'))[-1]['r']}; got = {}; G = {}; grid = {}
    for name in {j[2] for j in J}:
        g = Graph({k: length(k) for k, p in R.items() if opens(V[name], *least(p)[::2])}); C = g.comps(); main = collections.Counter(C.values()).most_common(1)[0][0]; G[name] = g; grid[name] = collections.defaultdict(list)
        for p in C:
            if C[p] == main: grid[name][p[0] // reach, p[1] // reach].append(p)
    # (the sea by a quay is the same as for the quays far from the net, LED.quay: asked with the net's place nearest it)
    ids = sorted({i for j in J for i in j[:2]}); P = [p for c in grid[min(grid, key=lambda n: V[n]['L'])].values() for p in c]
    S = {l['k'].split('|')[0]: l['r'].get('s') for l in work("([id, Q]) => LED.quay(id, Q)", [(i + '|par', [i, sorted(P, key=lambda p: math.dist(p, Z[i]))[:40]]) for i in ids], os.path.join(OUT, 'kaipar-sjo.jsonl'), par, fresh=40)}
    def ask(L):
        tail = lambda n, side: ',%s,%d,null' % (n, side)
        for side in (6, 4, 2):   # (2: what she sails with. The 38 m purse seiner in to the yard in Tvedestrand has no more)
            jobs = [(k + tail(n, side), xy(k) + [n, side] + deep(V[n])) for k, n in dict.fromkeys(L) if (k, n) not in got]
            r = {l['k']: l['r'] for l in work(VEI, jobs, os.path.join(OUT, 'kaiparvei.jsonl'), par, fresh=12, secs=900)}
            for k, n in L:
                if r.get(k + tail(n, side), {}).get('q'): got.setdefault((k, n), r[k + tail(n, side)])
    whole = {j: key(tuple(S[j[0]]), tuple(S[j[1]])) for j in J if S.get(j[0]) and S.get(j[1])}; ask([(k, j[2]) for j, k in whole.items()]); need = {}
    for j, k in whole.items():
        n = j[2]; w = got.get((k, n))
        if not w: print('  ingen vei for seg selv: %s > %s, %s' % j); continue
        q = [tuple(u) for u in w['q']]; q = q if q[0] == tuple(S[j[0]]) else q[::-1]; hits = []; d = 0
        for u, v in zip(q, q[1:]):
            l = math.dist(u, v)
            for i in range(int(l // 200) + 1):
                e = min(1, i * 200 / max(l, 1)); x, z = u[0] + (v[0] - u[0]) * e, u[1] + (v[1] - u[1]) * e; a, b = x // reach, z // reach
                c = min((p for f in (-1, 0, 1) for g in (-1, 0, 1) for p in grid[n].get((a + f, b + g), ())), key=lambda p: math.dist(p, (x, z)), default=None)
                if c and math.dist(c, (x, z)) < reach and (not hits or d + i * 200 - hits[-1][0] >= apart and c != hits[-1][1]): hits.append((d + i * 200, c))
            d += l
        ends = ([(tuple(S[j[0]]), hits[0][1], hits[0][0])] if hits[0][0] > 5000 else []) + ([(hits[-1][1], tuple(S[j[1]]), d - hits[-1][0])] if d - hits[-1][0] > 5000 else []) if hits else [(tuple(S[j[0]]), tuple(S[j[1]]), d)]
        for (d0, p0), (d1, p1) in zip(hits, hits[1:]):
            m = max(d1 - d0, math.dist(p0, p1))
            if p1 not in G[n].far(p0, m * t + more, p1): ends.append((p0, p1, m))
        need[j] = [(key(a, b), m) for a, b, m in ends if a != b]
    ask([(k, j[2]) for j, L in need.items() for k, _ in L]); use = {(k, j[2]) for j, L in need.items() for k, m in L if (k, j[2]) in got and got[k, j[2]]['len'] < m * 1.25 + 1000}
    print('%d par av kaier, %d strekk manglet i nettet, %d av dem fikk en egen vei, %.0f km' % (len(J), len({(k, j[2]) for j, L in need.items() for k, _ in L}), len(use), sum(got[u]['len'] for u in use) / 1000), flush=True)
    for g in use:
        for u, v in zip(got[g]['q'], got[g]['q'][1:]): OWN[key(tuple(u), tuple(v))].add(g[1])
    return {key(tuple(u), tuple(v)) for g in use for u, v in zip(got[g]['q'], got[g]['q'][1:]) if u != v}


OWN = collections.defaultdict(set)   # (the legs of these ways, and for which boats: lift)


def net(par):
    V = boats(); R = measure(base(), 'maal', par); R.update(measure(snar(R) - set(R), 'snar', par))
    for name in ('pelagisk', 'snokrabbe', 'bunntral', 'autoliner', 'ringnot38', 'kyst21', 'sjark', 'skiff'):
        for side in (6, 4): R.update(measure(around(R, V[name], name, side, par) - set(R), 'veier', par))
    R.update(measure(quays(R, V, par) - set(R), 'veier', par))
    R.update(measure(tverr(R, V, par) - set(R), 'veier', par))
    R.update(measure(kaipar(R, V, par) - set(R), 'veier', par))
    return V, weld(V, R, par)


def weld(V, R, par, most=15):
    """Two places less than `most` m apart made one (ways that cross, or end by a fairway's bend): a long vessel cannot turn on a leg of a few
    metres. The legs of the one with the fewest go to the other, measured there; where they have less room for some boat, both stand"""
    ends = lambda k: (tuple(xy(k)[:2]), tuple(xy(k)[2:])); done = set(); n0 = len(R); n = 0
    while True:
        adj = collections.defaultdict(set); used = set(); plan = []
        for k in R: a, b = ends(k); adj[a].add(b); adj[b].add(a)
        for k in sorted((k for k in R if length(k) < most and k not in done), key=lambda k: (length(k), k)):
            h, g = sorted(ends(k), key=lambda p: (len(adj[p]), p)); near = adj[h] - {g}
            if ({h, g} | near) & used: continue
            used |= {h, g} | near; done.add(k); plan.append((h, g, [(key(p, h), key(p, g)) for p in near]))
        if not plan: break
        R.update(new := measure({b for *_, L in plan for _, b in L} - set(R), 'sveis', par))
        for h, g, L in plan:
            # (as open to every boat as the leg it takes the place of, and at the same speed)
            if all(opens(b, *least(R[y])[::2]) in ((1,) if (o := opens(b, *least(R[x])[::2])) == 1 else (1, 2) if o == 2 else (0, 1, 2)) for x, y in L for b in V.values()):
                n += 1
                for x, _ in L: del R[x]
                del R[key(h, g)]
    print('%d steder lagt sammen med ett ved siden av: %d etapper ble %d' % (n, n0, len(R)), flush=True)
    return R


def cut(k, p):
    """A leg cut where its room changes for some boat, so a narrow in the middle of an open leg asks slow going and gentle turns only
    there: [(key, w, d, u, w as measured) ...]"""
    a = xy(k); n = len(p); lev = lambda q: tuple(sum(v >= t for t in (3.2, 4.4, 5.7, 7.3, 9.8, 20, 40)) for v in q[0]) + (q[2] < 17,)
    S = [[0, 1, lev(p[0])]]
    for i in range(1, n):
        if lev(p[i]) == S[-1][2]: S[-1][1] = i + 1
        else: S.append([i, i + 1, lev(p[i])])
    # (parts that differ little are one: at most eight to a leg, the two most alike joined first, by what is lost)
    lost = lambda A, B: (B[1] - B[0]) * sum(max(0, y - x) for x, y in zip(A[2], B[2])) + (A[1] - A[0]) * sum(max(0, x - y) for x, y in zip(A[2], B[2]))
    while len(S) > 1:
        c, i = min((lost(S[i], S[i + 1]), i) for i in range(len(S) - 1))
        if c > 6 and len(S) <= 8: break
        S[i:i + 2] = [[S[i][0], S[i + 1][1], tuple(min(x, y) for x, y in zip(S[i][2], S[i + 1][2]))]]
    P = lambda i: (round(a[0] + (a[2] - a[0]) * i / n), round(a[1] + (a[3] - a[1]) * i / n)); out = []
    for i, j, _ in S:
        w, d, u = least(p[i:j]); raw = w
        if len(S) > 1: w = [v if v >= 57 else max(0, v - 1) for v in w]   # (the places between are rounded to the metre)
        out.append((key(P(i), P(j)), w, d, u, raw))
    return out


def lift(b, w, raw):
    """On a way the planner found for this very boat (kaipar): less than a metre short of what she asks to each side is the rounding down to whole metres, not
    a leg too narrow for her. The sound at 63.32° N 8.06° E with the 21 m boat, 28.12.2026: 5 of 5.6 m over 207 m, and the net went 13 nautical miles round. The
    sweep (sveip) goes along it with her whole hull and shuts it again where she touches"""
    c = b['B'] / 2 + SIDE; w = list(w)
    for j in {cls(b['T'] + KEEL + b['sq']), cls(b['T'] + KEEL)}:
        if j < len(D) and raw[j] > c - 1: w = [max(v, math.ceil(c)) if i <= j else v for i, v in enumerate(w)]
    return w


def write(V, R, path, par):
    L = {}
    for k, p in R.items():
        for q, w, d, u, raw in cut(k, p):
            for n in OWN.get(k, ()): w = lift(V[n], w, raw)
            if any(opens(b, w, u) for b in V.values()): L[q] = (w, d, u)
    # only what hangs together: a part of its own is no use to a long way
    C = Graph({k: 1 for k in L}).comps(); main = collections.Counter(C.values()).most_common(1)[0][0]; L = {k: v for k, v in L.items() if C[tuple(xy(k)[:2])] == main}
    P = sorted({p for k in L for p in (tuple(xy(k)[:2]), tuple(xy(k)[2:]))}, key=lambda p: (p[1] // 20000, p[0])); I = {p: i for i, p in enumerate(P)}; K = sorted(L, key=lambda k: (I[tuple(xy(k)[:2])], I[tuple(xy(k)[2:])]))
    assert len(P) < 65536
    X = np.array([p[0] for p in P], '<i4'); Y = np.array([p[1] for p in P], '<i4'); A = np.array([I[tuple(xy(k)[:2])] for k in K], '<u2'); B = np.array([I[tuple(xy(k)[2:])] for k in K], '<u2')
    W = np.array([L[k][0] for k in K], np.uint8); DM = np.array([min(127, int(L[k][1] * 10 + 1e-6)) for k in K], np.uint8); U = np.array([255 if L[k][2] >= 63 else int(L[k][2] * 4 + 1e-6) for k in K], np.uint8)
    N = {'head': {'D': D, 'src': 'Kystverket: hovedled og biled (Geonorge WFS farled), NLOD; malt mot spillets kart (tools/leia/led.py)', 'boats': [[V[n][k] for k in ('L', 'B', 'T', 'sq', 'R')] for n in BIG]},
         'X': X, 'Y': Y, 'A': A, 'B': B, 'W': W, 'DM': DM, 'U': U, 'T': []}
    N['T'] = turns(N, par); save(N, path)
    print('%d steder, %d etapper, %.0f km, %d svinger prøvd fri' % (len(P), len(K), sum(length(k) for k in K) / 1000, len(N['T'])))
    for n, v in V.items():
        o = {k: length(k) for k in K if opens(v, L[k][0], L[k][2])}; c = collections.Counter(Graph(o).comps().values()).most_common(3); print('  %-12s %5d etapper, %6.0f km, største sammenhengende: %s steder' % (n, len(o), sum(o.values()) / 1000, [q[1] for q in c]))


# ---- the file (17e-hovedled.js hledRead has its layout). T: [(leg, leg, which of BIG, times her radius is halved)] ----
BIG = ['skiff', 'sjark', 'kyst15', 'kyst21', 'ringnot38', 'autoliner', 'snokrabbe', 'bunntral', 'pelagisk']


def pack(N):
    T = N['T']; h = json.dumps(dict(N['head'], n=len(N['X']), m=len(N['A']), t=len(T))).encode(); b = b'HLD1' + len(h).to_bytes(4, 'little') + h; b += bytes(-len(b) % 4)
    b += b''.join(N[k].tobytes() for k in 'XYAB') + np.array([q[0] for q in T], '<u2').tobytes() + np.array([q[1] for q in T], '<u2').tobytes()
    return b + b''.join(N[k].tobytes() for k in ('W', 'DM', 'U')) + bytes(q[2] * 8 + q[3] for q in T)


def save(N, path):
    b = pack(N); print('%.0f kB (%.0f kB pakket)' % (len(b) / 1000, len(zlib.compress(b, 9)) / 1000))
    with open(path, 'w') as f: f.write(base64.b64encode(b).decode())


def load(path):
    # (the net alone: what havn.py puts last in the file, o, k and l in the header, is not read, and is not written again. The ways there name the legs by number, so havn.py is run after this)
    b = base64.b64decode(open(path).read()); hl = int.from_bytes(b[4:8], 'little'); h = {k: v for k, v in json.loads(b[8:8 + hl]).items() if k not in 'okl'}; at = 8 + hl; at += -at % 4; n, m, c, K = h['n'], h['m'], h.get('t', 0), len(h['D'])
    def take(kind, n):
        nonlocal at
        a = np.frombuffer(b, kind, n, at).copy(); at += a.nbytes; return a
    N = {'head': h, 'X': take('<i4', n), 'Y': take('<i4', n), 'A': take('<u2', m), 'B': take('<u2', m)}; I, J = take('<u2', c), take('<u2', c)
    N['W'] = take('u1', m * K).reshape(m, K); N['DM'] = take('u1', m); N['U'] = take('u1', m); N['T'] = [(int(i), int(j), int(k) >> 3, int(k) & 7) for i, j, k in zip(I, J, take('u1', c))]
    return N


places = lambda N: [((int(N['X'][p]), int(N['Y'][p])), (int(N['X'][q]), int(N['Y'][q]))) for p, q in zip(N['A'], N['B'])]   # the legs as the game numbers them
mark = lambda N: hashlib.sha256(pack(N)).hexdigest()[:8]
given = lambda N: "() => { HLED.net = hledRead(b64bytes('%s')); }" % base64.b64encode(pack(N)).decode()   # the net itself, put in the page: the build's own is not asked


def turns(N, par):
    """The turns the widths shut (LED.shut) that her whole hull goes free round, boat by boat. A leg is asked again only where it, or a turn
    from it, is new"""
    L = places(N); K = [key(*l) for l in L]; no = {k: i for i, k in enumerate(K)}; g = given(N)
    S = work("async t => { const N = await hledGet(), out = []; for (let i = 0; i < N.m; i++) for (const k of t){ const s = LED.shut(N, LED.boat(N, k), i); if (s.length) out.push([i, k, s.map(v => v[0])]); } return out; }", [('liste', BIG)], os.path.join(OUT, 'sving-%s.jsonl' % mark(N)), 1, setup=g)[-1]['r']
    ask = collections.defaultdict(list); [ask[i].append((b, sorted(K[j] for j in J))) for i, b, J in S]
    name = lambda i: K[i] + '|' + hashlib.sha256(json.dumps(sorted(ask[i])).encode()).hexdigest()[:8]
    jobs = {K[i]: (name(i), [i, [b for b, _ in ask[i]]]) for i in ask}; mine = {v[0] for v in jobs.values()}
    R = [l for l in work("async ([i, t]) => { const N = await hledGet(), r = await LED.turns(i, t), p = k => [N.X[k], N.Y[k]]; return {n:r.n, t:r.t.map(v => [v[0], v[3], ...p(N.A[v[2]]), ...p(N.B[v[2]])])}; }", [jobs[k] for k in order(jobs)], os.path.join(OUT, 'sving.jsonl'), par, fresh=250, setup=g) if l['k'] in mine]
    T = sorted({(*sorted((no[l['k'].split('|')[0]], no[key(tuple(v[2:4]), tuple(v[4:]))])), BIG.index(v[0]), v[1]) for l in R for v in l['r'].get('t', [])})
    print('%d svinger breddene stenger for en av båtene, %d av dem er fri for skroget, ikke prøvd %d' % (sum(len(J) for *_, J in S), len(T), sum(1 for l in R if 'feil' in l['r'])), flush=True)
    return T


# ---- the check: every leg and turn that is tight for a boat swept with her whole hull, as the game sails it ----
def around_it(N, L, reach=110):
    """By leg: a name for it and all the sweep of it goes by, the legs within `reach` m of its ends (half the longest vessel, and half a leg she may
    lie over) with their room, and the turns tried between them"""
    at = collections.defaultdict(list); T = collections.defaultdict(list); K = [key(*l) for l in L]
    for i, l in enumerate(L):
        for p in l: at[p].append(i)
    for i, j, b, h in N['T']: T[i].append((j, b, h)); T[j].append((i, b, h))
    out = []
    for i, l in enumerate(L):
        d = {p: 0 for p in l}; st = list(l); S = {i}
        while st:
            p = st.pop()
            for j in at[p]:
                S.add(j); q = L[j][1] if L[j][0] == p else L[j][0]; e = d[p] + math.dist(p, q)
                if e < d.get(q, reach): d[q] = e; st.append(q)
        out.append(K[i] + '|' + hashlib.sha256(json.dumps(sorted([K[j], N['W'][j].tolist(), int(N['U'][j]), sorted((K[k], int(b), int(h)) for k, b, h in T[j] if k in S)] for j in S)).encode()).hexdigest()[:12])
    return out


def sveip(par, path):
    N = load(path); L = places(N); f = os.path.join(OUT, 'sveip-%s.jsonl' % mark(N)); no = {}
    for i, (p, q) in enumerate(L): no.setdefault(key(p, q), i)
    # (a leg that was free, in this net or one before it, and has all as it was round it, is not swept again: out/sveip-fri.jsonl, to be deleted
    # when the boats, the map or how the hull is swept are changed)
    fri = os.path.join(OUT, 'sveip-fri.jsonl'); had = {l['k'] for l in lines(f)}; name = around_it(N, L); free = {l['k']: l['n'] for l in lines(fri)}
    with open(f, 'a') as g:
        for i in no.values():
            if str(i) not in had and name[i] in free: g.write(json.dumps({'k': str(i), 'r': {'n': free[name[i]], 'hit': []}}, separators=(',', ':')) + '\n')
    R = work("([i, t]) => LED.sweep(i, t)", [(str(no[k]), [no[k], BIG]) for k in order(no)], f, par, fresh=250, setup=given(N))
    n = sum(l['r'].get('n', 0) for l in R); bad = [l for l in R if l['r'].get('hit') or l['r'].get('feil')]
    print('%d svinger og etapper sveipt, %d etapper med treff' % (n, len(bad)))
    with open(fri, 'a') as g:
        for l in R:
            if 'n' in l['r'] and not l['r'].get('hit') and name[int(l['k'])] not in free: g.write(json.dumps({'k': name[int(l['k'])], 'n': l['r']['n']}, separators=(',', ':')) + '\n')
    if any(l['r'].get('feil') or any(h[3] == 'ukjent' for h in l['r'].get('hit', [])) for l in bad): sys.exit('noe er ikke sveipt: kjør på nytt')
    if not bad: return
    # What it found is shut for that boat: a turn that was tried by itself is taken out again; else the leg the touch lies by is made too narrow, at the
    # depth she used it at and all deeper (the cells the legs are measured on are 4 m, so a ridge between two of them can lie a few centimetres
    # higher). Run again: with a turn gone she goes other ways, and what is found after the first touch at a leg is not looked for
    V = boats(); T = set(N['T']); K = len(D)
    off = lambda p, q, x: (p[0] + (q[0] - p[0]) * (u := max(0, min(1, ((x[0] - p[0]) * (q[0] - p[0]) + (x[1] - p[1]) * (q[1] - p[1])) / math.dist(p, q) ** 2))), p[1] + (q[1] - p[1]) * u)   # the place on the leg nearest x
    for name, i, j, what, x, z, *_ in [h for l in bad for h in l['r']['hit']]:
        g = [q for q in T if q[:2] == (i, j) and q[2] >= BIG.index(name)]
        if g: T -= set(g); print('  svingen tatt ut:', name, L[i], L[j], what); continue
        v = V[name]; k = min((i, j), key=lambda k: math.dist((x, z), off(*L[k], (x, z)))); w = N['W'][k]; c = v['B'] / 2 + SIDE; f, s = cls(v['T'] + KEEL + v['sq']), cls(v['T'] + KEEL)
        for q in range(f if f < K and w[f] >= c else s, K): w[q] = min(w[q], math.ceil(c) - 1)
        print('  etappen stengt:', name, 'og større', L[k], what, w.tolist())
    N['T'] = sorted(T); save(N, path)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('steg', choices=['maal', 'bygg', 'sveip']); ap.add_argument('--par', type=int, default=2)
    ap.add_argument('--ut', default=os.path.join(ROOT, 'src', 'data', 'hovedled.b64'))
    a = ap.parse_args(); os.makedirs(OUT, exist_ok=True)
    if a.steg == 'maal': R = measure(base(), 'maal', a.par); print(len(R), 'etapper målt')
    elif a.steg == 'sveip': sveip(a.par, a.ut)
    else: write(*net(a.par), a.ut, a.par)


if __name__ == '__main__': main()
