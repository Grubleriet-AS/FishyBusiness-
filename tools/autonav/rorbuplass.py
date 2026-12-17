"""Local berth and passage experiments, Vardø and Mandal. Never for navigation.

KYST_DIST=dist-vec python3 tools/autonav/rorbuplass.py /tmp/rorbu --fetch
Repeat with --variant clear or --variant pier, optionally --sail. Each variant
uses a disposable no3d page. The pier variant tests a berth offset only, not
the construction, rendering or clearance of the proposed extra deck.
"""
import argparse
import ast
import asyncio
import json
import os
from pathlib import Path
import sys

from shapely import Point, Polygon, box, union_all
import benk
from sjoekart import CAPTURE, ROOT, compare, fetch, parse, utm

# Fixed WFS windows for all three experiments. Shore point (game metres) and
# tangent from shoreSpot, retaining the game's own 4.4 m rorbu face offset.
CASES = {
    'rb28': ('mF104', (1348700, 160800), [1348829.2, 161070.5, .3928, .9196]),
    'rb526': ('mVA90', (303400, 1594000), [303283.4, 1594238, .5306, .8476]),
}
PLACE = """async ([id,variant,shore])=>{
  const r=RBID.get(id), p=r.cand;
  await mapPreload([p],[['sim',6],['chart',6],['vec',3]]);
  const ready=()=>mapReadyAt(p,.8+NAUST_WAY.km)&&naustVecOk(p.x*1000,p.y*1000);
  for(let i=0;i<200&&!ready();i++) await new Promise(resolve=>setTimeout(resolve,80));
  if(!ready()) throw Error('Map unavailable '+id);
  delete r.site;
  ALS.clear();
  if(variant==='pier'){
    const [x,z,u,v]=shore;
    r.site={o:[x-v*RORBU.out,z+u*RORBU.out],u:[u,v]};
    const [a,b]=r.site.o;
    r.p={x:Math.round(a-v*15)/1000,y:Math.round(b+u*15)/1000};
    r.coast={x:(x+v*20)/1000,y:(z-u*20)/1000};
    r.xy=[r.p.x,r.p.y]; RORBU.ver=(RORBU.ver||0)+1;
    // Remove only this site's depth override on both the page and the
    // worker (farbDepthJob), and the observer's local foreshore exemption.
    const s=r.site, out=siteOut, candidates=siteCandidates, pocket=sitePockE;
    siteOut=t=>t===s?14:out(t);
    siteCandidates=(...args)=>candidates(...args).filter(q=>q!==r);
    sitePockE=(t,...args)=>t===s?Infinity:pocket(t,...args);
  }else{
    const find=shoreSpot;
    if(variant==='clear') shoreSpot=(x,z,a,b,o)=>find(x,z,a,b,{
      ...o,avoid:(...args)=>o.avoid(...args)||!!naustClash(...args,false)
    });
    try{rorbuSite(r);}finally{shoreSpot=find;}
  }
  if(!r.site) throw Error('No berth '+id);
  BK.strek=id;
  return r.site;
}"""
BERTH = """([id,type])=>{
  const bp=berthPose(id,type), x=bp.x*1000,z=bp.y*1000;
  const hull=farbHull(x,z,bp.hd,farbBoat(type));
  const tiles=vecTilesIn(x-120,z-120,x+120,z+120), contacts=[];
  if(!tiles.length) throw Error('Missing vector tiles '+id);
  for(const t of tiles){
    const v=farbRun(farbDrawnG(t));
    for(const q of v.piers){
      if(q.closed&&!q.bw&&!q.made&&t.slabs&&t.slabs[q.src]) continue;
      const o=farbPier(q);
      if(!farbPolyD(hull,o)) contacts.push(o.id);
    }
    for(const [P] of v.slabs) if(!farbPolyD(hull,{k:'p',P})) contacts.push('slab');
  }
  return {x,z,hull,contacts,offset:bp.face.out,depth:depthF(bp)};
}"""


def footprint(points):
    return Polygon([utm(x, z) for x, z in points])


async def measure(page, args, key, setup):
    port, centre, shore = CASES[key]
    e, n = utm(*centre)
    bbox = [e-400, n-400, e+400, n+400]
    file = args.directory / (key+'.gml')
    content = fetch(bbox) if args.fetch else file.read_bytes()
    _, features = parse(content)
    if args.fetch:
        file.write_bytes(content)
    from _env import GAME, boot
    await boot(page, GAME if 'no3d' in GAME else GAME+',no3d')
    await page.evaluate(setup, ['sjark', 0, True])
    for script in ('benkobs.js', 'benk.js'):
        await page.evaluate(Path(__file__).with_name(script).read_text(encoding='utf-8'))
    await page.evaluate('()=>{BK.ny=true}')
    site = await page.evaluate(PLACE, [key, args.variant, shore])
    for boat in ('kyst15', 'sjark'):
        berth = await page.evaluate(BERTH, [key, boat])
        window = Point(utm(berth['x'], berth['z'])).buffer(90)
        if not box(*bbox).covers(window):
            raise ValueError('Outside chart window')
        berth['chart'] = compare(footprint(berth['hull']), features)
        record = dict(id=key, port=port, variant=args.variant, boat=boat, site=site,
                      berth=berth, bbox=bbox, trips=[])
        if args.sail:
            for reverse in (False, True):
                a, b = {'rorbu': key}, {'port': port}
                prep = await page.evaluate(benk.PREP, [b, a, boat, 3, 225] if reverse else [a, b, boat, 3, 225])
                if 'skip' in prep:
                    raise ValueError(prep['skip'])
                route = await page.evaluate(benk.ROUTE, True)
                if 'nm' not in route:
                    record['trips'].append(dict(reverse=reverse, refused=route.get('why')))
                    continue
                x, z = berth['x'], berth['z']
                for engine in ('modell', 'bakgrunn'):
                    await page.evaluate(CAPTURE, [x-90, z-90, x+90, z+90])
                    trip = await page.evaluate(benk.SAIL, engine)
                    trace = await page.evaluate('()=>finishCapture()')
                    if trip.get('err') or len(trace['own']) != trip['own']:
                        raise RuntimeError(trip.get('err') or 'Incomplete log')
                    area = union_all([footprint(v) for v in trace['poses']]).intersection(window)
                    if area.is_empty:
                        raise ValueError('No samples near berth')
                    record['trips'].append(dict(reverse=reverse, engine=engine, arrived=trip['at'],
                                                minutes=trip['min'], hits=trip['hits'], own=trace['own'],
                                                nm=route['nm'], track=compare(area, features)))
        print(json.dumps(record, ensure_ascii=False), flush=True)


async def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    parser.add_argument('--fetch', action='store_true')
    parser.add_argument('--sail', action='store_true')
    parser.add_argument('--variant', choices=['original', 'clear', 'pier'], default='original')
    args = parser.parse_args()
    args.directory = args.directory.resolve()
    args.directory.mkdir(exist_ok=True, parents=True)
    os.environ.setdefault('KYST_DIST', str(ROOT/'dist-vec'))
    sys.path.insert(0, str(ROOT/'tests'))
    import _env  # Start the local test server before opening a browser.
    from playwright.async_api import async_playwright
    code = ast.parse((ROOT/'tests/allesteder.py').read_text(encoding='utf-8'))
    setup = next(ast.literal_eval(n.value) for n in code.body if isinstance(n, ast.Assign)
                 and any(isinstance(t, ast.Name) and t.id == 'SETUP' for t in n.targets))
    async with async_playwright() as pw:
        browser = await pw.chromium.launch()
        for key in CASES:
            errors = []
            page = await browser.new_page()
            page.on('pageerror', lambda e: errors.append(str(e)))
            await measure(page, args, key, setup)
            await page.close()
            if errors:
                raise RuntimeError(errors)
        await browser.close()


if __name__ == '__main__':
    asyncio.run(main())
