# The sea marks of another coast than Norway's (VK5, step 346): what sjomerker.py makes of Norway's extract, of the coast's own ('osm' in
# kyster.json: Geofabrik's extracts of OpenStreetMap). Geofabrik is closed to the cloud session, so .github/workflows/kystmerker.yml runs
# this when kystmerker.json changes, and keeps the marks and their source as a release sjomerker-<coast>-<n>, which kyster.json names.
#   python3 tools/map/kystmerker.py lag <coast> <dir>                        downloads, filters (osmium) and converts into <dir>
#   python3 tools/map/kystmerker.py gjor <coast> <kilde.geojsonseq.gz> <dir>  the same from the source a release keeps
#   python3 tools/map/kystmerker.py prove                                    the checks of this file, without network
import os, sys, json, gzip, time, subprocess
from collections import Counter
HER = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HER)
import frame, sjomerker
def kyst(k): return json.load(open(os.path.join(HER, 'kyster.json'), encoding='utf-8'))['kyster'][k]

# A lighthouse is often drawn as its building, not as a point (Bressay, Muckle Flugga, Out Skerries), and osmium gives such a shape twice, as
# a line and as an area. sjomerker.convert() takes the shapes of the extract for nothing, as they have no 'center'; here each is one mark
def samlet(els):
    ut = {}
    for e in els:
        i = e['id']
        if i[:1] == 'a' and i[1:].isdigit(): i = ('r' if int(i[1:]) % 2 else 'w') + str(int(i[1:]) // 2)
        ut[i] = dict(e, type='node', id=i)
    return list(ut.values())

# only the marks on the coast's own tiles: an extract has inland waterways and its neighbours' waters too
def gjor(k, kilde, ut):
    els = samlet(sjomerker.from_geojsonseq(kilde)); d = sjomerker.convert(els); T = {tuple(t) for t in kyst(k)['fliser']}; n = {a: len(d[a]) for a in ('lights', 'marks', 'rocks')}
    paa = lambda q: (int(q[0] // frame.TILE), int(q[1] // frame.TILE)) in T
    d = {a: [q for q in d[a] if paa(q)] for a in n}; d['src'] = f'OpenStreetMap (ODbL) seamark tags from Geofabrik\'s extract {kyst(k)["osm"]}, ' + time.strftime('%Y-%m-%d')
    os.makedirs(ut, exist_ok=True)
    with gzip.open(os.path.join(ut, 'sjomerker.json.gz'), 'wt', encoding='utf-8') as g: json.dump(d, g, separators=(',', ':'), ensure_ascii=False)
    print(json.dumps({'elements': len(els), 'in the extract': n, 'on the tiles': {a: len(d[a]) for a in n}, 'types': Counter(m[2] for m in d['marks']).most_common()}, ensure_ascii=False)); return d

def lag(k, ut):
    os.makedirs(ut, exist_ok=True); p = os.path.join(ut, 'utdrag.osm.pbf'); f = os.path.join(ut, 'sm.osm.pbf'); s = os.path.join(ut, 'sjomerker-kilde.geojsonseq')
    subprocess.run(['curl', '-fsSL', '--retry', '3', '-o', p, 'https://download.geofabrik.de/' + kyst(k)['osm'] + '-latest.osm.pbf'], check=True)
    subprocess.run(['osmium', 'tags-filter', p, 'nwr/seamark:type', 'n/seamark:light:colour', 'n/seamark:light:1:colour', '-o', f, '--overwrite'], check=True)
    subprocess.run(['osmium', 'export', f, '-f', 'geojsonseq', '-o', s, '--overwrite', '--add-unique-id=type_id', '-x', 'print_record_separator=false'], check=True)
    subprocess.run(['gzip', '-9', '-f', s], check=True); os.remove(p); os.remove(f); d = gjor(k, s + '.gz', ut)
    if len(d['lights']) < 50 or len(d['marks']) < 100: raise SystemExit('far too few marks for a coast: no release')

def prove():
    import tempfile
    global kyst
    bad = 0
    def sjekk(ok, hva, v=''):
        nonlocal bad; bad += not ok; print('OK  ' if ok else 'FEIL', hva, v)
    # a lighthouse drawn as its building, which osmium gives as a line (w5) and as an area (a10: twice the line's number)
    FLATE = [[-0.8856, 60.8554], [-0.8854, 60.8554], [-0.8854, 60.8555], [-0.8856, 60.8554]], None; SKAW = {'seamark:type': 'light_major', 'seamark:light:character': 'Fl', 'seamark:light:period': '20', 'seamark:light:colour': 'white', 'seamark:name': 'Skaw'}
    # made up: a lighthouse on Bressay, a port buoy off Lerwick, a rock, and a light in Trondheim
    E = [('n1', -1.1208, 60.1165, {'seamark:type': 'light_major', 'seamark:light:character': 'Fl', 'seamark:light:period': '20', 'seamark:light:colour': 'white', 'seamark:light:height': '18', 'seamark:light:range': '10', 'seamark:name': 'Bressay'}),
         ('n2', -1.13, 60.16, {'seamark:type': 'buoy_lateral', 'seamark:buoy_lateral:category': 'port', 'seamark:buoy_lateral:colour': 'red'}),
         ('n3', -1.10, 60.20, {'seamark:type': 'rock'}), ('w5', *FLATE, SKAW), ('a10', *FLATE, SKAW), ('n4', 10.4, 63.44, {'seamark:type': 'light_minor', 'seamark:light:colour': 'red'})]
    with tempfile.TemporaryDirectory() as t:
        f = os.path.join(t, 'k.geojsonseq.gz')
        with gzip.open(f, 'wt', encoding='utf-8') as g:
            for i, lo, la, p in E: g.write(json.dumps({'type': 'Feature', 'id': i, 'geometry': {'type': 'Point', 'coordinates': [lo, la]} if la else {'type': 'LineString', 'coordinates': lo} if i[0] == 'w' else {'type': 'MultiPolygon', 'coordinates': [[lo]]}, 'properties': p}) + '\n')
        d = gjor('skottland', f, t); r = json.load(gzip.open(os.path.join(t, 'sjomerker.json.gz'), 'rt', encoding='utf-8'))
        n = [q[7] for q in d['lights']]; sjekk(n.count('Bressay') == 1 and d['lights'][n.index('Bressay')][6] == 'M' and '' not in n, 'Bressay is a major light, and Trondheim\'s is left out', n)
        sjekk(n.count('Skaw') == 1, 'a lighthouse drawn as a building comes along, once', n)
        lo, la = frame.to_ll(*[[d['lights'][n.index('Bressay')][i]] for i in (0, 1)]); sjekk(abs(lo[0] + 1.1208) < 1e-3 and abs(la[0] - 60.1165) < 1e-3, 'it stands where it stands', (round(float(lo[0]), 4), round(float(la[0]), 4)))
        sjekk([m[2:4] for m in d['marks'] if m[2] == 'B'] == [['B', 'port']], 'the buoy keeps its side'); sjekk(len(d['rocks']) == 1, 'the rock is there'); sjekk(r['marks'] == d['marks'] and 'Geofabrik' in r['src'], 'the file says what was made and from what')
    return bad

if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['lag'] and len(a) == 3: lag(a[1], a[2])
    elif a[:1] == ['gjor'] and len(a) == 4: gjor(a[1], a[2], a[3])
    elif a == ['prove']: sys.exit(1 if prove() else 0)
    else: sys.exit('lag <coast> <dir> | gjor <coast> <kilde.geojsonseq.gz> <dir> | prove')
