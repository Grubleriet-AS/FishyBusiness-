"""Local berth and passage experiments, Vardø and Mandal. Never for navigation.

KYST_DIST=dist-vec python3 tools/autonav/rorbuplass.py /tmp/rorbu --fetch
Repeat with --variant clear or --variant pier, optionally --sail. Each variant
uses a disposable no3d page. The pier variant tests a berth offset only, not
the construction, rendering or clearance of the proposed extra deck.
A second pair of sites uses a wider chart window. Use --variant unmapped
--fetch to get that cache, then deck (T), left and right (straight).
"""
import argparse
import ast
import asyncio
import json
import math
import os
from pathlib import Path
from collections import defaultdict
import sys

from shapely import Point, Polygon, box, union_all
import benk
from sjoekart import CRS, LAYERS, ROOT, URL, parse

# Fixed WFS windows for all three experiments. Shore point (game metres) and
# tangent from shoreSpot, retaining the game's own 4.4 m rorbu face offset.
CASES = {
    'rb28': ('mF104', (1348700, 160800), [1348829.2, 161070.5, .3928, .9196]),
    'rb526': ('mVA90', (303400, 1594000), [303283.4, 1594238, .5306, .8476]),
}
# Shore point in game metres, tangent, extension. These are experiments only.
SITES = {
    'rb28': [1348318.8909935297, 160981.07508219648, .890254486099154, .4554634452734174, 36],
    'rb526': [303393.07179676974, 1594559, .460160082226296, .8878359638612803, 22],
}


def utm(x, z):
    return x - 250000, 8050000 - z


def fetch(bbox):
    import requests
    params = dict(request='GetFeature', service='WFS', version='2.0.0',
                  typeNames=','.join('app:'+v for v in LAYERS), srsName=CRS,
                  bbox=','.join(map(str, bbox))+','+CRS)
    response = requests.get(URL, params=params, timeout=90)
    response.raise_for_status()
    return response.content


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


def location(key, variant):
    if variant in ('left', 'right'):
        # Looking seaward, the positive tangent points left.
        return SITES[key][:4] + [54 if key == 'rb28' else 36, 1 if variant == 'left' else -1]
    if variant in ('deck', 'unmapped'):
        return SITES[key]
    return CASES[key][2]


PLACE = """async ([id,variant,shore])=>{
  const r=RBID.get(id), p=r.cand;
  await mapPreload([p],[['sim',6],['chart',6],['vec',3]]);
  const ready=()=>mapReadyAt(p,.8+NAUST_WAY.km)&&naustVecOk(p.x*1000,p.y*1000);
  for(let i=0;i<200&&!ready();i++) await new Promise(resolve=>setTimeout(resolve,80));
  if(!ready()) throw Error('Map unavailable '+id);
  delete r.site;
  ALS.clear();
  if(variant!=='clear'&&variant!=='original'){
    const [x,z,u,v]=shore;
    r.site={o:[x-v*RORBU.out,z+u*RORBU.out],u:[u,v]};
    const [a,b]=r.site.o;
    r.p={x:Math.round(a-v*15)/1000,y:Math.round(b+u*15)/1000};
    r.coast={x:(x+v*20)/1000,y:(z-u*20)/1000};
    r.xy=[r.p.x,r.p.y]; RORBU.ver=(RORBU.ver||0)+1;
    // Remove only this site's depth override on both the page and the
    // worker (farbDepthJob), and the observer's local foreshore exemption.
    const s=r.site, out=siteOut, candidates=siteCandidates, pocket=sitePockE;
    siteOut=t=>t===s?(shore[4] ?? 14):out(t);
    siteCandidates=(...args)=>candidates(...args).filter(q=>q!==r);
    sitePockE=(t,...args)=>t===s?Infinity:pocket(t,...args);
    if(variant==='deck'){
      const stock=farbSiteM;
      farbSiteM=()=>{
        const m=stock(),out=shore[4],n=Math.ceil((BOAT.len+4)/6),rows=Math.ceil((out+.5)/4.2);
        const add=(a,b,l,w,i)=>farbPut(m,{k:'b',x:s.o[0]+u*a-v*b,z:s.o[1]+v*a+u*b,l,w,ux:u,uz:v,what:'rorbukai',id:'deck#'+id+'#'+i});
        add(0,out-2.3,n*3,2.1,0);
        add(0,out-2.3-rows*2.1,3,(rows-1)*2.1,1);
        return m;
      };
    }else if(variant==='left'||variant==='right'){
      const sign=shore[5], len=shore[4], stockFace=rorbuFace, stockMap=farbSiteM;
      rorbuFace=key=>{
        const f=stockFace(key);
        if(key!==id||!f)return f;
        return {...f,x:a-v*(len-7.5)+sign*u*2.1,z:b+u*(len-7.5)+sign*v*2.1,
          ux:-v,uz:u,nx:sign*u,nz:sign*v,hl:7.5,out:0};
      };
      farbSiteM=()=>{
        const m=stockMap();
        farbPut(m,{k:'b',x:a-v*len/2,z:b+u*len/2,l:2.1,w:len/2,ux:u,uz:v,what:'rorbukai',id:'deck#'+id});
        return m;
      };
    }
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
  return {x,z,hull,contacts,offset:bp.face.out,depth:depthF(bp),length:bp.Lb,heading:bp.hd};
}"""


def footprint(points):
    return Polygon([utm(x, z) for x, z in points])


def dock_clearance(site, length, shore, area):
    """Plan-view distances to the timber deck and its separate posts (kai_tre)."""
    out = shore[4]
    x, z = site['o']
    u, v = site['u']

    def at(a, b):
        return utm(x+u*a-v*b, z+v*a+u*b)

    # Six-metre modules in quayMod. For a straight pier rotate the module
    # by 90 degrees, with its positive x-axis pointing seaward.
    if len(shore) == 5:
        n = math.ceil((length+4)/6)
        bays = [((i-(n-1)/2)*6, out-2.3) for i in range(n)]
        bays += [(0, out-2.3-4.2*j) for j in range(1, math.ceil((out+.5)/4.2))]
    else:
        bays = [(0, b) for b in range(3, out, 6)]
    decks, posts, fenders = [], [], []
    for ax, bz in bays:
        def world(a, b):
            return at(ax+a, bz+b) if len(shore) == 5 else at(ax-b, bz+a)

        decks.append(Polygon([world(a, b) for a, b in
                              [(-3, -2.1), (3, -2.1), (3, 2.1), (-3, 2.1)]]))
        posts.extend(Point(world(a, b)) for a in (-3, 0) for b in (-1.75, 0, 1.75))
        fenders.extend(Point(world(1.5, b)) for b in (-2.28, 2.28))

    deck = union_all(decks)
    return dict(overlap=area.intersection(deck).area, deck=area.distance(deck),
                post=min(area.distance(p) for p in posts)-.16,
                fender=min(area.distance(p) for p in fenders)-.14)


async def measure(page, args, key, setup):
    port, centre, _ = CASES[key]
    shore = location(key, args.variant)
    e, n = utm(*centre)
    radius = 880 if len(shore) > 4 else 400
    bbox = [e-radius, n-radius, e+radius, n+radius]
    file = args.directory / (key+('-wide' if radius == 880 else '')+'.gml')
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
                if args.variant == 'deck':
                    await page.evaluate('()=>{RORBU.ver++;}')  # Deck width follows boat length.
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
                    clearance = dock_clearance(site, prep['L'], shore, area) if len(shore) > 4 else None
                    record['trips'].append(dict(reverse=reverse, engine=engine, arrived=trip['at'],
                                                clearance=clearance,
                                                minutes=trip['min'], hits=trip['hits'], own=trace['own'],
                                                nm=route['nm'], track=compare(area, features)))
        print(json.dumps(record, ensure_ascii=False), flush=True)


async def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    parser.add_argument('--fetch', action='store_true')
    parser.add_argument('--sail', action='store_true')
    parser.add_argument('--variant', choices=['original', 'clear', 'pier', 'unmapped', 'deck', 'left', 'right'], default='original')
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
