# The real places the game's trade places could stand on, per country: yards, tackle shops, fish buyers and marinas within 3 km of the
# sea in Overture Maps' places. Only category, country and point are read: no name, address or phone (no real firms in the game).
#   python3 tools/verden/steder.py    writes docs/planer/verden/steder-per-land.md (about a minute, 0.8 GB read)
import os, pickle, collections, concurrent.futures as cf, numpy as np, felles as F
KIND = dict(boat_service='v', boat_and_ship_manufacturer='v', boat_dealer='v', boat_storage_facility='v', boat_parts_store='b', hunting_and_fishing_store='b',   # as tools/steder/steder.py
            seafood_wholesaler='f', seafood_market='f', fishmonger='f', marina='m', pier='m', fuel_dock='m')
def one(a):
    import pyarrow as pa, pyarrow.compute as pc
    f = F.opened(a); out = []; keep = pa.array(list(KIND))
    for t in F.groups(f, ['taxonomy.primary', 'bbox.xmin', 'bbox.ymin', 'operating_status', 'confidence'], range(f[3].num_row_groups)):
        t = t.filter(pc.is_in(pc.struct_field(t['taxonomy'], 'primary'), keep))
        if t.num_rows: out += [(KIND[k], b['xmin'], b['ymin']) for k, b, s, c in zip(pc.struct_field(t['taxonomy'], 'primary').to_pylist(), t['bbox'].to_pylist(), t['operating_status'].to_pylist(), t['confidence'].to_pylist()) if s in (None, 'open') and (c is None or c >= .4)]
    return out
def main():
    from scipy.spatial import cKDTree
    p = os.path.join(F.CACHE, f'places-{F.RELEASE}.pkl')
    if not os.path.exists(p):
        os.makedirs(F.CACHE, exist_ok=True)
        with cf.ProcessPoolExecutor(8) as ex: R = [r for x in ex.map(one, F.listing('theme=places/type=place')) for r in x]
        pickle.dump(R, open(p, 'wb'))
    R = pickle.load(open(p, 'rb')); k = np.array([r[0] for r in R]); lo = np.array([r[1] for r in R]); la = np.array([r[2] for r in R]); C = F.coast()
    ok = cKDTree(F.xyz(C[:, 0], C[:, 1])).query(F.xyz(lo, la), workers=-1)[0] < 3; k, lo, la = k[ok], lo[ok], la[ok]
    n = collections.defaultdict(collections.Counter)
    for w, q in zip(F.country(lo, la), k): n[w][q] += 1
    c = C[::7]; cw = F.country(c[:, 0], c[:, 1]); X = F.xyz(c[:, 0], c[:, 1]); near = {q: cKDTree(F.xyz(lo[k == q], la[k == q])).query(X, workers=-1)[0] < 50 for q in 'vbf'}
    tl = collections.Counter(F.tiles()[2]); N = F.names(); L = []
    for w in sorted(tl, key=lambda w: N[w]):
        if w == 'ATA': continue
        m = cw == w; d = [f'{100 * near[q][m].mean():.0f}' if m.any() else '–' for q in 'vbf']; L.append(f"| {N[w]} | {tl[w]} | {n[w]['v']} | {n[w]['b']} | {n[w]['f']} | {n[w]['m']} | {d[0]} | {d[1]} | {d[2]} |")
    os.makedirs(F.DOC, exist_ok=True); z = collections.Counter(k); none = sum(1 for w in tl if not n[w]['v'])
    open(os.path.join(F.DOC, 'steder-per-land.md'), 'w').write(f'''# Ekte steder langs hver kyst

Laget av `python3 tools/verden/steder.py`, 29.12.2026. Rettes ikke for hånd. Planen: `docs/planer/verden.md`.

Kilde: Overture Maps, utgave {F.RELEASE}, stedene innen 3 km fra sjøen. Bare kategori og punkt er lest, aldri navn, adresse eller telefon. Det er de samme kategoriene som verftene og butikkene i Norge er laget av (`tools/steder/steder.py`).

- I alt {z['v']} verft og båtverksteder, {z['b']} utstyrsbutikker, {z['f']} fiskehandlere og grossister, {z['m']} marinaer og brygger.
- {none} land og områder har ingen verft i dataene. Det betyr at **dataene mangler**, ikke at stedene ikke finnes: Kina har {n['CHN']['v']} verft i lista.
- En fiskehandler er ikke et fiskemottak. Tallet sier bare hvor det omsettes fisk. Ekte mottak må hentes fra landets eget register.
- **Dekning** er andelen av kysten som har et slikt sted innen 50 km i luftlinje. Norge er med til sammenligning, med Svalbard.
- **Fliser** er kystruter på 50 × 50 km, altså hvor mye kart landet krever.

| Land | Fliser | Verft | Butikker | Fiskehandel | Marina, brygge | Dekning verft, % | Dekning butikk, % | Dekning fisk, % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
''' + '\n'.join(L) + '\n'); print(len(L), 'countries', dict(z), none, 'without a yard')
if __name__ == '__main__': main()
