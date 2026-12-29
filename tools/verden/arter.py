# What is really fished along every coast: the catch in each country's own seas by species, from FAO's «Global capture production»
# (Capture_2025.1.0, the mean of 2019-2023, sea areas, live weight; CC BY 4.0 with FAO's own terms: used for planning, not in the game).
# Own seas: the FAO major areas the country's coast lies on, so a fleet's distant water is left out (the areas are big: it is a coarse cut).
#   python3 tools/verden/arter.py     writes docs/planer/verden/arter-per-land.md (under a minute)
import csv, json, os, collections, felles as F
GAME = dict(COD='torsk', HAD='hyse', POK='sei', POL='lyr', LIN='lange', USK='brosme', REG='uer', HAL='kveite', GHL='blåkveite', KCD='kongekrabbe', HER='sild', MAC='makrell',
            CRQ='snøkrabbe', CRE='taskekrabbe', NEP='sjøkreps', LBE='hummer', MON='breiflabb', REB='snabeluer')
def named(sci): w = sci.split(); return len(w) >= 2 and 'spp' not in sci and ',' not in sci and '(' not in w[1]
def data():
    d = F.unzip('https://www.fao.org/fishery/static/Data/Capture_2025.1.0.zip', 'fao'); R = lambda f: csv.DictReader(open(os.path.join(d, f), encoding='utf-8-sig'))
    C = {r['UN_Code']: r for r in R('CL_FI_COUNTRY_GROUPS.csv')}; S = {r['3A_Code']: r for r in R('CL_FI_SPECIES_GROUPS.csv')}
    sea = {r['Code'] for r in R('CL_FI_WATERAREA_GROUPS.csv') if r['InlandMarine_Group_En'] == 'Marine areas'}; q = collections.Counter()
    for r in R('Capture_Quantity.csv'):
        if '2019' <= r['PERIOD'] <= '2023' and r['MEASURE'] == 'Q_tlw' and r['VALUE'] and r['AREA.CODE'] in sea: q[r['COUNTRY.UN_CODE'], r['SPECIES.ALPHA_3_CODE'], r['AREA.CODE']] += float(r['VALUE']) / 5
    return C, S, q
def home():
    from shapely.geometry import shape, Point
    from shapely.strtree import STRtree
    f = F.fetch('https://www.fao.org/fishery/geoserver/fifao/ows', 'faoareas.json', params=dict(service='WFS', version='1.0.0', request='GetFeature', typeName='fifao:FAO_AREAS_ERASE_LOWRES', outputFormat='application/json', CQL_FILTER="F_LEVEL='MAJOR'"))
    A = [(x['properties']['F_CODE'], shape(x['geometry'])) for x in json.load(open(f))['features']]; lo, la, w = F.tiles(); I = F.iso(); H = collections.defaultdict(set)
    for c, n in zip(w, STRtree([a[1] for a in A]).nearest([Point(*p) for p in zip(lo, la)])): H[I.get(c, c)].add(A[n][0])
    return H
def main():
    C, S, q = data(); H = home(); O = {}
    for (c, s, a), v in q.items():
        i = C[c]['ISO3_Code']
        if v <= 0 or a not in H.get(i, ()): continue
        o = O.setdefault(i, dict(navn=C[c]['Name_En'], t=0, u=0, sp=collections.Counter())); o['t'] += v
        if named(S[s]['Scientific_Name']): o['sp'][s] += v
        else: o['u'] += v
    T = sum(q.values()); nm = lambda s: S[s]['Name_En'] or S[s]['Scientific_Name']; L = []
    for i, o in sorted(O.items(), key=lambda x: -x[1]['t']):
        g = sum(v for s, v in o['sp'].items() if s in GAME); top = ', '.join(('**%s**' if s in GAME else '%s') % f'{nm(s)} {100 * v / o["t"]:.0f}' for s, v in o['sp'].most_common(10) if v / o['t'] >= .005)
        L.append(f"| {o['navn']} | {o['t'] / 1000:,.1f} | {100 * g / o['t']:.0f} | {100 * o['u'] / o['t']:.0f} | {top} |".replace(',', ' ', 1) if o['t'] >= 1e6 else f"| {o['navn']} | {o['t'] / 1000:.1f} | {100 * g / o['t']:.0f} | {100 * o['u'] / o['t']:.0f} | {top} |")
    os.makedirs(F.DOC, exist_ok=True)
    open(os.path.join(F.DOC, 'arter-per-land.md'), 'w').write(f'''# Artene som fiskes langs hver kyst

Laget av `python3 tools/verden/arter.py`, 29.12.2026. Rettes ikke for hånd. Planen: `docs/planer/verden.md`.

Kilde: FAO, «Global capture production», utgave 2025.1.0, snittet av 2019–2023 (siste år i utgaven er 2023), levende vekt, bare havområder. Lisensen er CC BY 4.0 med FAOs egne tilleggsvilkår, så tallene brukes til å planlegge og ikke i spillet.

- Verden: {T / 1e6:.1f} millioner tonn i året fra {len({c for c, _, _ in q})} land og områder. Tabellen har {len(O)} med fangst i eget farvann.
- **Eget farvann** betyr FAO-områdene landets egen kyst ligger i. Områdene er store, så tallet er grovt.
- **Uthevet** er arter spillet har i dag. Tallet etter arten er prosent av fangsten.
- **Uten art** er prosenten som bare er meldt som en gruppe («Marine fishes NEI»). Er den høy, vet FAO ikke hva som ble tatt, og artene må hentes fra landet selv.
- **Tonn er ikke småbåter.** Store ringnotbåter og trålere veier mest. Hva en båt på 6–21 m lever av, må hentes fra landets egne landinger før et land bygges.

| Land | 1000 tonn i året | Arter spillet har, % | Uten art, % | De ti største (prosent av fangsten) |
|---|---:|---:|---:|---|
''' + '\n'.join(L) + '\n'); print(len(O), 'countries')
if __name__ == '__main__': main()
