# The whole coast's map packs for the build (tools/map/out/game/, which build.mjs takes when it is there): the core and the far
# heights from src/data/map (region.py), Senja's tiles from there too, and every other tile's 'sim', 'view' and 'chart' from a release
# (and every tile's 'vec', the buildings, roads, bridges, piers and quays, which src does not have), with the sea marks along the coast
# (sjomerker.py, fetched by release.py) in each tile's chart pack
# in the game's format (coast.py game, fetched by release.py). The small packs are joined so the artifact stays under its 511 files a
# version: the far heights 4 x 4 tiles a file, the chart 2 x 2. A joined pack lists its tiles ('tiles' in the manifest), and the loader
# (01b-mapdata.js) files it under each of them.
# From H1b R2 (03.11.2026) the release's ramme/ (ramme.py build, beside game/) adds the far heights and the land at 200 m of the tiles
# off the old frame (Svalbard, Jan Mayen, Iceland, the Faroes, East Greenland, Russia), and the far layers then cover the wide frame.
# From DTM D2 (steg 186, 02.12.2026) the detail map's packs ('dtm', one a 10 km block, release.fetch_dtm) come along with their layer;
# KYST_DTM=0 leaves them out.
# From DY2 (steg 288, 23.12.2026) the chart's own depths round the harbours ('sjo', one a window of 1.8 km, release.fetch_sjokart);
# KYST_SJO=0 leaves them out. The game fetches none of them without the try-out #dybde2 (core/01b-mapdata.js SJO).
#   python3 tools/map/game.py [release dir] [out]
import os, sys, json, gzip, hashlib, shutil, zlib
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
SRC = os.path.join(ROOT, 'src', 'data', 'map')
GROUP = {'far': 4, 'chart': 2}   # tiles a side per joined pack

def read(d, pk):
    data = open(os.path.join(d, pk['file']), 'rb').read(); assert data[:4] == b'KMP1', pk['file']
    hl = int.from_bytes(data[4:8], 'little'); head = json.loads(data[8:8 + hl]); return head, data[8 + hl:]

def write(out, kind, name, parts):
    off, blocks, body = 0, [], []
    for head, rest in parts:
        for l, bx, by, o, ln, *cnt in head['blocks']: blocks.append([l, bx, by, off, ln] + cnt); body.append(rest[o:o + ln]); off += ln
    head = {'kind': kind, 'tile': parts[0][0]['tile'], 'blocks': blocks}; hj = json.dumps(head, separators=(',', ':')).encode()
    data = b'KMP1' + len(hj).to_bytes(4, 'little') + hj + b''.join(body); h = hashlib.sha256(data).hexdigest()[:12]
    fn = f'{kind}-{name}-{h}.wasm'; open(os.path.join(out, fn), 'wb').write(data); return fn, h, len(data)

# the sea marks (release.py marks(): the release kart-release.json pins as "sjomerker", fetched when it is not here) per tile
# {(tx, ty): {lights, marks, rocks}}; none when there is no sjomerker- release at all
def marks_by_tile(T, f=None):   # f: another coast's file (kystramme.py)
    sys.path.insert(0, HERE); import release, rett
    kyst = f is not None; f = f or release.marks()
    if not f: return {}
    fs = [f]; d = json.load(gzip.open(f, 'rt', encoding='utf-8') if f.endswith('.gz') else open(f)); out = {}; inn = 0 if kyst else rett.merker(d)   # (and those the release lacks, rett.json)
    for k in ('lights', 'marks', 'rocks'):
        for q in d[k]: out.setdefault((int(q[0] // T), int(q[1] // T)), {'lights': [], 'marks': [], 'rocks': []})[k].append(q)
    print(json.dumps({'marks': fs[-1], 'tiles': len(out), 'lights': len(d['lights']), 'marks_n': len(d['marks']), 'rocks': len(d['rocks']), 'rett': inn}))
    return out

# a chart pack's part (head, rest) with its tile's coast2 block cut where tools/map/rett.json says (rett.block: None when nothing is cut)
def fix_coast2(head, rest, block, T, rett, cut):
    B = T // block; tx, ty = head['tile']; blocks, body, off, hit = [], [], 0, False
    for l, bx, by, o, ln, *cnt in head['blocks']:
        b = rest[o:o + ln]
        if l == 'coast2' and bx == tx * B and by == ty * B:
            nb = rett.block(b, tx, ty)
            if nb is not None: b = nb; hit = True; cut.append([tx, ty])
        blocks.append([l, bx, by, off, len(b)] + cnt); body.append(b); off += len(b)
    return (dict(head, blocks=blocks), b''.join(body)) if hit else (head, rest)

# a vec pack's part with its breakwaters cut where tools/map/rett.json says (the 'pier' entry; rett.vec_block)
def fix_vec(head, rest, rett, cut):
    tx, ty = head['tile']; blocks, body, off, hit = [], [], 0, False
    for l, bx, by, o, ln, *cnt in head['blocks']:
        b = rest[o:o + ln]
        if l == 'pier':
            r = rett.vec_block(b, tx, ty)
            if r is not None: b, k = r; cnt = [k] + cnt[1:]; hit = True; cut.append(['vec', tx, ty])
        blocks.append([l, bx, by, off, len(b)] + cnt); body.append(b); off += len(b)
    return (dict(head, blocks=blocks), b''.join(body)) if hit else (head, rest)

# the windows of the chart's own depths (tools/map/sjokart.py), each .bin as a pack of its own: its one block is the file's own stream
# without zlib's two bytes before and four after (the game unpacks raw deflate), so nothing is packed again. 'mid' is the window's middle
# in the game's metres (east from E -250 000, south from N 8 050 000), which must be a whole 5 m, so windows that overlap have their
# cells in the same places; 'tile' only files it as the other kinds (a game from before the layer reads it)
def sjo_packs(sj, out, T):
    m = json.load(open(os.path.join(sj, 'manifest.json'))); N = 360; assert m['rute_m'] == 5, 'sjokart: the cells are not 5 m'; packs = []
    for k, q in sorted(m['steder'].items()):
        z = open(os.path.join(sj, k + '.bin'), 'rb').read(); raw = zlib.decompress(z); assert len(raw) == 2 * N * N, k; b = z[2:-4]; assert zlib.decompress(b, -15) == raw, k
        x, y = q['e'] + 250000, 8050000 - q['n']; assert x % 5 == 0 and y % 5 == 0, k; t = [int(x // (T * 1000)), int(y // (T * 1000))]
        fn, h, n = write(out, 'sjo', k, [({'tile': t, 'blocks': [['sjo', 0, 0, 0, len(b), N]]}, b)])
        packs.append(dict(file=fn, hash=h, kind='sjo', tile=t, mid=[int(x), int(y)], zc=q['zc'], bytes=n))
    print(json.dumps({'sjokart': len(packs), 'mb': round(sum(p['bytes'] for p in packs) / 1e6, 1)})); return packs

def main(rel, out, dtm=None, sjo=None):
    src = json.load(open(os.path.join(SRC, 'manifest.json'))); nat = json.load(open(os.path.join(rel, 'manifest.json')))
    assert nat.get('profile') == 'game', rel + ' is not in the game format (coast.py game, from kart-2)'
    T = src['tile']; assert nat['tile'] == T and nat['block'] == src['block'] and nat['frame'] == src['frame']
    if os.path.exists(out): shutil.rmtree(out)
    os.makedirs(out)
    # the layers: the tiles' rasters over the whole frame (the release's extents), the rest as src has them; the cells must agree
    layers = dict(src['layers'])
    for name, L in nat['layers'].items():
        if name in layers:
            a = layers[name]; assert all(a[k] == L[k] for k in ('c', 'n', 'type', 'kind', 'dec')), name
        layers[name] = L
    rdir = os.path.join(os.path.dirname(rel), 'ramme'); ram = json.load(open(os.path.join(rdir, 'manifest.json'))) if os.path.exists(os.path.join(rdir, 'manifest.json')) else None
    if ram:
        for name, L in ram['layers'].items():
            if name in layers:
                a = layers[name]; assert all(a.get(k) == L.get(k) for k in ('c', 'n', 'type', 'kind', 'dec')), name
            layers[name] = L
    # per kind and tile: Senja's own (src) first, then the release's for the tiles src does not have. Senja's region does not cover
    # its tiles whole (y from 310 km, the tiles from 300), so a tile both have is joined block by block, Senja's blocks first
    have = {}
    for d, man in ((SRC, src), (rel, nat)):
        for pk in man['packs']:
            if pk['kind'] == 'core' and d != SRC: continue
            have.setdefault((pk['kind'], tuple(pk['tile'])), []).append((d, pk))
    if ram:   # the tiles off the old frame: none of them is in src or the release's game/
        for pk in ram['packs']: assert (pk['kind'], tuple(pk['tile'])) not in have, pk['file']; have[(pk['kind'], tuple(pk['tile']))] = [(rdir, pk)]
    packs, groups = [], {}; sys.path.insert(0, HERE); import rett; cut = []
    omriss, RB = rett.grupper(); brukt = set(); kyst = {}   # the blocks put right where an island group had filled its sounds (rett-ryfylke.kmp, steg 347)
    for (kind, t), srcs in sorted(have.items()):
        g = GROUP.get(kind)
        if g: groups.setdefault((kind, t[0] // g, t[1] // g), []).append((t, srcs[0][0], srcs[0][1])); continue
        if len(srcs) == 1:
            d, pk = srcs[0]; B = RB.get(pk['file']) if d == rel else None
            if B or (kind == 'vec' and rett.entries(*t)):   # blocks put right, or a breakwater cut by tools/map/rett.json (steg 142): the pack written again
                h0, r0 = read(d, pk); h1, r1 = h0, r0
                if B: h1, r1 = rett.bytt(h0, r0, B); brukt.add(pk['file'])
                if kind == 'vec': h1, r1 = fix_vec(h1, r1, rett, cut)
                if h1 is not h0: fn, h, n = write(out, kind, f'{t[0]}-{t[1]}', [(h1, r1)]); packs.append(dict(pk, file=fn, hash=h, bytes=n)); continue
            shutil.copyfile(os.path.join(d, pk['file']), os.path.join(out, pk['file'])); packs.append(dict(pk)); continue
        (d0, p0), (d1, p1) = srcs; h0, r0 = read(d0, p0); h1, r1 = read(d1, p1); own = {(b[0], b[1], b[2]) for b in h0['blocks']}
        h1 = dict(h1, blocks=[b for b in h1['blocks'] if (b[0], b[1], b[2]) not in own])
        fn, h, n = write(out, kind, f'{t[0]}-{t[1]}', [(h0, r0), (h1, r1)])
        packs.append(dict(p0, file=fn, hash=h, bytes=n))
    MK = marks_by_tile(T)
    for (kind, gx, gy), mem in sorted(groups.items()):
        mem.sort(); parts = [read(d, pk) for t, d, pk in mem]
        for i, (t, d, pk) in enumerate(mem):
            if d == rel and pk['file'] in RB: parts[i] = rett.bytt(*parts[i], RB[pk['file']]); brukt.add(pk['file'])
            if kind == 'chart' and any(t[0] * T * 1000 <= x < (t[0] + 1) * T * 1000 and t[1] * T * 1000 <= z < (t[1] + 1) * T * 1000 for R in omriss.values() for x, z in R):
                kyst[t] = [q for b in parts[i][0]['blocks'] if b[0] == 'coast2' for q in rett.decode(zlib.decompress(parts[i][1][b[3]:b[3] + b[4]], -15))]
        if kind == 'chart':   # the cuts in the fine coast at single places (rett.py, rett.json; steg 142)
            parts = [fix_coast2(h, r, nat['block'], T, rett, cut) for h, r in parts]
        if kind == 'chart' and MK:   # each tile's sea marks as its 'marks' entry (one JSON, raw deflate, at the tile's first block)
            B = T // nat['block']
            for t, d, pk in mem:
                j = MK.get(tuple(t))
                if not j: continue
                z = zlib.compressobj(9, zlib.DEFLATED, -15); b = z.compress(json.dumps(j, separators=(',', ':'), ensure_ascii=False).encode()) + z.flush()
                parts.append(({'tile': list(t), 'blocks': [['marks', t[0] * B, t[1] * B, 0, len(b), len(j['lights']) + len(j['marks']) + len(j['rocks'])]]}, b))
        fn, h, n = write(out, kind, f'g{gx}-{gy}', parts)
        tl = [list(t) for t, d, pk in mem]; xs = [t[0] for t in tl]; ys = [t[1] for t in tl]
        packs.append(dict(file=fn, hash=h, kind=kind, tile=tl[0], tiles=tl, box=[min(xs) * T, min(ys) * T, (max(xs) + 1) * T, (max(ys) + 1) * T], bytes=n))
    rett.ferdig(brukt, RB, omriss, kyst)
    if cut or brukt: print(json.dumps({'rett': cut, 'grupper': {'pakker': len(brukt), 'blokker': sum(len(RB[f]) for f in brukt)}}))
    # the detail map (DTM D2, steg 186): the pinned dtm- release's packs, one a 10 km block, as they are, and its layer; the build is as
    # before when there is none (release.fetch_dtm: nothing pinned, or not fetched)
    if dtm:
        dm = json.load(open(os.path.join(dtm, 'manifest.json'))); D = dm['layers']['dtm']; M = layers['mask']
        assert abs(D['c'] * 2.5 - M['c']) < 1e-12 and D['ix0'] * 2 == M['ix0'] * 5 and D['iy0'] * 2 == M['iy0'] * 5 and dm['block'] == nat['block'], 'dtm: the layer is not in the frame'
        layers['dtm'] = D
        for pk in dm['packs']:
            shutil.copyfile(os.path.join(dtm, 'packs', pk['file']), os.path.join(out, pk['file']))
            packs.append({k: pk[k] for k in ('file', 'hash', 'kind', 'tile', 'block', 'box', 'bytes')})
    if sjo: packs += sjo_packs(sjo, out, T)
    packs.sort(key=lambda p: p['file'])
    tiles = sorted({tuple(p['tile']) for p in packs if p['kind'] == 'sim'})
    man = dict(v=2, frame=src['frame'], block=src['block'], tile=T, layers=layers, packs=packs, tiles=[list(t) for t in tiles],
               src='tools/map/game.py: src/data/map (' + src.get('src', '') + ') and ' + nat.get('src', rel))
    json.dump(man, open(os.path.join(out, 'manifest.json'), 'w'), separators=(',', ':'))
    kinds = {}
    for p in packs: kinds.setdefault(p['kind'], [0, 0]); kinds[p['kind']][0] += 1; kinds[p['kind']][1] += p['bytes']
    print(json.dumps({'out': out, 'files': len(packs) + 1, 'mb': round(sum(p['bytes'] for p in packs) / 1e6, 1), 'tiles': len(tiles),
                      'kinds': {k: [n, round(b / 1e6, 1)] for k, (n, b) in kinds.items()}}))

if __name__ == '__main__':
    rel = sys.argv[1] if len(sys.argv) > 1 else None
    if not rel:
        sys.path.insert(0, HERE); import release; tag = release.pinned(); rel = release.fetch(tag); release.fetch_ramme(tag)
    sys.path.insert(0, HERE); import release
    main(rel, sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, 'out', 'game'), None if os.environ.get('KYST_DTM') == '0' else release.fetch_dtm(),
         None if os.environ.get('KYST_SJO') == '0' else release.fetch_sjokart())
