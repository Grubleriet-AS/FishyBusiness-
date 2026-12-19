#!/usr/bin/env python3
"""Compare proposed channels with Kartverket's public Sjøkart - Dybdedata WFS.

Developer diagnostic only. Not for navigation. Requires requests and shapely 2.
python3 tools/autonav/sjoekart.py /tmp/sjokart --fetch > /tmp/report.jsonl
Add --sail to compare hull samples from a local Playwright build (KYST_DIST).
Use --sail --channel alesund-verft --without-channels to try the same trip
with the named depth overrides removed from the entire bench (harbour rules remain).
Repeat without --fetch to work offline with the same local GML files.
The buffer is the footprint of the depth override before clipping to water,
not the hull track. A chart interval or a nearby sounding cannot certify a route.
Source: https://kartkatalog.geonorge.no/metadata/2751aacf-5472-4850-a208-3532a51c529a
"""
import argparse
from collections import defaultdict
import json
import math
from pathlib import Path
import time
import xml.etree.ElementTree as ET

from shapely import box, LineString, Point, Polygon, make_valid, union_all

ROOT = Path(__file__).resolve().parents[2]
URL = 'https://wfs.geonorge.no/skwms1/wfs.dybdedata'
CRS = 'urn:ogc:def:crs:EPSG::25833'
LAYERS = ['Dybdeareal', 'Dybdepunkt', 'Grunne', 'MudretOmråde', 'Tørrfall', 'Kystkontur',
          'KaiBrygge', 'Molo', 'Skjær', 'IkkeKartlagtSjømåltOmr']


def utm(x, z):
    return x - 250000, 8050000 - z


def footprints():
    data = json.loads((ROOT / 'src/data/renner.json').read_text(encoding='utf-8'))
    for key, channel in data['renner'].items():
        lines, beds = [], []
        for x, z, u, v, r, depth in channel['segs']:
            seg = LineString([utm(x, z), utm(u, v)])
            lines.append(seg)
            beds.append(seg.buffer(r, quad_segs=32))
        yield key, union_all(lines), union_all(beds)


def bounds(line):
    a, b, c, d = line.bounds
    return [math.floor(a)-100, math.floor(b)-100, math.ceil(c)+100, math.ceil(d)+100]


def fetch(bbox):
    import requests
    params = dict(request='GetFeature', service='WFS', version='2.0.0',
                  typeNames=','.join('app:'+v for v in LAYERS), srsName=CRS,
                  bbox=','.join(map(str, bbox))+','+CRS)
    response = requests.get(URL, params=params, timeout=90)
    response.raise_for_status()
    return response.content


def coords(node):
    xy = list(map(float, node.text.split()))
    if len(xy) % 2 or node.get('srsDimension', '2') != '2':
        raise ValueError('Expected coordinate pairs')
    return list(zip(xy[::2], xy[1::2]))


def geometry(feature):
    shapes = [v for v in feature.iter() if v.get('srsName')]
    if len(shapes) != 1 or shapes[0].get('srsName') != CRS:
        raise ValueError('Expected one EPSG:25833 geometry')
    shape = shapes[0]
    kind = shape.tag.split('}')[-1]
    if kind == 'Point':
        return Point(coords(shape.find('{*}pos'))[0])
    if kind == 'LineString':
        return LineString(coords(shape.find('{*}posList')))
    if kind == 'Polygon':
        shell = coords(shape.find('{*}exterior/{*}LinearRing/{*}posList'))
        holes = [coords(v) for v in shape.findall('{*}interior/{*}LinearRing/{*}posList')]
        return make_valid(Polygon(shell, holes))
    raise ValueError(kind)


def parse(content):
    root = ET.fromstring(content)
    members = root.findall('{*}member')
    # The service may report numberReturned=0 even when it sends members.
    if not root.tag.endswith('}FeatureCollection') or root.get('next') or not members or root.find('.//{*}Exception') is not None:
        raise ValueError('Missing or incomplete feature collection')
    count = root.get('numberMatched', 'unknown')
    if count != 'unknown' and int(count) != len(members):
        raise ValueError('Truncated feature collection')
    features = defaultdict(list)
    for member in members:
        item = member[0]
        kind = item.tag.split('}')[-1]
        if kind not in LAYERS:
            raise ValueError(kind)
        attrs = {v.tag.split('}')[-1]: v.text for v in item if v.text and v.text.strip()}
        features[kind].append((geometry(item), attrs))
    if not features['Dybdeareal']:
        raise ValueError('No charted depth areas returned in window')
    return root.get('timeStamp'), features


def compare(area, features):
    """Lengths in m for centre lines, areas in m² for footprints, counts for points."""
    measure = (lambda g: g.length) if area.area == 0 else (lambda g: g.area)
    result = {'total': round(measure(area), 2)}
    layers = defaultdict(list)
    for name in ['Dybdeareal', 'Tørrfall', 'MudretOmråde', 'IkkeKartlagtSjømåltOmr']:
        for obj, attrs in features[name]:
            if not area.intersects(obj):
                continue
            label = name
            if name == 'Dybdeareal':
                label = attrs['minimumsdybde'] + '..' + attrs['maksimumsdybde']
            layers[label].append(area.intersection(obj))
    for label, parts in sorted(layers.items()):
        result[label] = round(measure(union_all(parts)), 2)
    depths = [g for g, _ in features['Dybdeareal'] if g.intersects(area)]
    result['outsideDepthAreas'] = round(measure(area.difference(union_all(depths))), 2)
    result['crosses'] = [name for name in ('Kystkontur', 'KaiBrygge', 'Molo', 'Skjær')
                         if any(area.intersects(g) for g, _ in features[name])]
    result['depthPoints'] = sorted(float(d['dybde']) for name in ('Dybdepunkt', 'Grunne')
                                   for g, d in features[name] if area.intersects(g))
    return result


# Capture the hull on the same model ticks the bench observes. Subdivide between
# ticks to bound the motion of any vertex, including during turns. Keep the
# observer and the game untouched on disk. Coordinates here are game metres.
CAPTURE = """limit => {
  const {L,B,T} = farbBoat();
  const [left,top,right,bottom] = limit;
  const poses = [], sweep = BK.sweep, finish = BK.finish;
  let last, own = [];
  BK.finish = function(...args) {
    if (BK.cur) own = BK.cur.hits.filter(h=>h.own);
    return finish.apply(this,args);
  };
  BK.sweep = function(c,p,v) {
    const {X:x,Z:z,psi:h} = last || p;
    const dx=p.X-x, dz=p.Z-z, dh=BKO.norm(p.psi-h);
    const move = Math.hypot(dx,dz)+Math.abs(dh)*Math.hypot(L,B)/2;
    const n = Math.max(1,Math.ceil(move/BKO.STEP));
    for (let i=last?1:0;i<=n;i++){
      const a=x+dx*i/n,b=z+dz*i/n;
      if(a>=left-L && a<=right+L && b>=top-L && b<=bottom+L)
        poses.push(BKO.hull(a,b,h+dh*i/n,L,B));
    }
    last={X:p.X,Z:p.Z,psi:p.psi};
    return sweep.call(this,c,p,v);
  };
  window.finishCapture = () => { BK.sweep=sweep; BK.finish=finish; return {poses,T,own}; };
}"""


async def sail(cases, args):
    import ast
    import os
    import sys
    import benk
    os.environ.setdefault('KYST_DIST', str(ROOT / 'dist-vec'))
    sys.path.insert(0, str(ROOT / 'tests'))
    from _env import GAME, boot
    from playwright.async_api import async_playwright

    # As in brusnitt.py, take only the setup from allesteder.
    code = ast.parse((ROOT / 'tests/allesteder.py').read_text(encoding='utf-8'))
    setup = next(ast.literal_eval(n.value) for n in code.body if isinstance(n, ast.Assign)
                 and any(isinstance(t, ast.Name) and t.id == 'SETUP' for t in n.targets))
    legs = {s['id']: s for s in benk.load_list()}
    channels = json.loads((ROOT / 'src/data/renner.json').read_text(encoding='utf-8'))['renner']
    errors = []
    async with async_playwright() as pw:
        browser = await pw.chromium.launch()
        page = await browser.new_page()
        page.on('pageerror', lambda e: errors.append(str(e)))
        await boot(page, GAME if 'no3d' in GAME else GAME + ',no3d')
        await page.evaluate(setup, ['sjark', 0, True])
        if await page.evaluate('()=>RENNER.renner') != channels:
            raise ValueError('Channel data differs from the local build')
        if args.boat and not await page.evaluate('id=>Object.hasOwn(VESSELS,id)', args.boat):
            raise ValueError('Unknown vessel type')
        if args.without_channels:
            # Reset navigation and the independent observer before its first
            # read. This page is headless and never builds the 3D scene.
            count = await page.evaluate('''()=>{
              for(const k of Object.keys(RENNER.renner)) farbDig('renne:'+k,null);
              RENNER.renner={};
              return farbDug().length;
            }''')
            if count:
                raise ValueError('Unexpected channels in test page')
        for name in ('benkobs.js', 'benk.js'):
            await page.evaluate((Path(benk.HERE) / name).read_text(encoding='utf-8'))
        for key, bed, features, result in cases:
            c = channels[key]
            leg = legs[c['strek']]
            await page.evaluate('s=>{BK.ny=true; BK.strek=s}', leg['id'])
            start, end = leg['fra'], leg['til']
            if args.reverse:
                start, end = end, start
            boat = args.boat or c['for']
            result.update(boat=boat, reverse=args.reverse, withoutChannels=args.without_channels,
                          engine=args.engine, tideM=args.tide)
            prep = await page.evaluate(benk.PREP, [start, end, boat, 3, 225])
            result['boat'] = prep.get('type', boat)
            if 'skip' in prep:
                raise ValueError(prep['skip'])
            if args.tide:
                await page.evaluate('m => { tideH=(h,p)=>m-tideZC(p); }', args.tide)
            route = await page.evaluate(benk.ROUTE, True)
            if 'nm' not in route:
                result['noRoute'] = route.get('why', 'unknown')
            else:
                # Also look outside the planned channels. Our WFS window
                # extends 100 m from the centreline. Never count areas outside it.
                window = bed.buffer(80).intersection(box(*result['bbox']))
                a, b, u, v = window.bounds
                await page.evaluate(CAPTURE, [a+250000, 8050000-v, u+250000, 8050000-b])
                trip = await page.evaluate(benk.SAIL, args.engine)
                track = await page.evaluate('()=>finishCapture()')
                if trip.get('err'):
                    raise RuntimeError(trip['err'])
                hulls = [Polygon([utm(x, z) for x, z in pose]) for pose in track['poses']]
                area = union_all(hulls).intersection(window)
                if len(track['own']) != trip['own']:
                    raise ValueError('Incomplete contact log')
                result.update(ownDetails=track['own'], hands=trip['hands'], minutes=trip['min'],
                              hullNearbyM2=compare(area, features))
                if area.is_empty:
                    result['noSamplesNearChannel'] = True
                result.update(draft=track['T'], arrived=trip['at'], nm=route['nm'],
                              contacts=len(trip['hits']), own=trip['own'], hullInsideM2=compare(area.intersection(bed), features))
            if errors:
                raise RuntimeError(errors)
            print(json.dumps(result, ensure_ascii=False), flush=True)
        await browser.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    parser.add_argument('--fetch', action='store_true', help='fetch missing GML files only')
    parser.add_argument('--sail', action='store_true', help='also sail once per selected channel')
    parser.add_argument('--channel', help='one channel id, e.g. kamoyvaer')
    parser.add_argument('--without-channels', action='store_true', help='remove all channel cuts for this sailing')
    parser.add_argument('--reverse', action='store_true')
    parser.add_argument('--boat', help='bench vessel type, e.g. sjark')
    parser.add_argument('--engine', choices=['modell', 'bakgrunn'])
    parser.add_argument('--tide', type=float, help='fixed water level in metres above chart datum')
    args = parser.parse_args()
    if not args.sail and (args.without_channels or args.reverse or args.boat or args.engine or args.tide is not None):
        parser.error('sailing options require --sail')
    args.tide = args.tide or 0
    if not math.isfinite(args.tide) or args.tide < 0:
        parser.error('expected a finite non-negative water level')
    args.engine = args.engine or 'modell'
    channels = list(footprints())
    if args.channel is not None:
        channels = [entry for entry in channels if entry[0] == args.channel]
        if not channels:
            parser.error('unknown channel')
    args.directory = args.directory.resolve()
    cases = []
    if args.fetch:
        args.directory.mkdir(exist_ok=True, parents=True)
    for key, line, bed in channels:
        bbox = bounds(line)
        path = args.directory / (key+'_'+'_'.join(map(str, bbox))+'.gml')
        download = args.fetch and not path.exists()
        content = fetch(bbox) if download else path.read_bytes()
        stamp, features = parse(content)
        if download:
            path.write_bytes(content)
            time.sleep(.5)
        result = dict(id=key, date=stamp, centreM=compare(line, features), areaM2=compare(bed, features))
        if args.sail:
            result['bbox'] = bbox
            cases.append((key, bed, features, result))
        else:
            print(json.dumps(result, ensure_ascii=False), flush=True)
    if args.sail:
        import asyncio
        asyncio.run(sail(cases, args))


if __name__ == '__main__':
    main()
