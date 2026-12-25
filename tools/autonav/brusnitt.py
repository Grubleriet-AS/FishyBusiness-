#!/usr/bin/env python3
"""Probe the bridge transects in strekninger.json without changing the map or the planner.

KYST_DIST=dist-vec python3 tools/autonav/brusnitt.py [--strek bru-straumen,bru-maroyvegen]
One JSON line per deck crossing the straight test leg. Depth in metres at chart datum;
headroom over the highest tide. Try the model hull perpendicular to the span every
half metre, in both directions, with and without overhead obstacles. Repeat on
parallel sections for short bridges. Free poses need not form a continuous route.
Compare the standard terrain mesh (no fine layer) to the obstacle geometry.
The hits count the first obstruction reported in the second direction when
both directions failed with the decks ignored.
"""
import argparse
import ast
import asyncio
import json
import os
from pathlib import Path
import sys

import benk

ROOT = Path(benk.ROOT)

# Run the built renderer in a separate closure. Feed its bridge builder a mesh
# recorder instead of WebGL. No change to the page on disk or the live G3.
MESH = r"""
  window.measureBridge = async br => {
    if (bridgeUnderUnit(br, onSite)) return {hidden:true};
    const B = obsBridge(br), xs = br.slice(4).filter((_,i)=>!(i%2)), zs = br.slice(4).filter((_,i)=>i%2);
    const packs = mapPacksIn('view', Math.min(...xs)/1000-1, Math.min(...zs)/1000-1,
                             Math.max(...xs)/1000+1, Math.max(...zs)/1000+1);
    await Promise.all(packs.map(mapLoad));
    HG = true;
    if (xs.some((x,i)=>!Number.isFinite(tileH(MAPD.L.hgt,'view',x,zs[i])))) throw Error('Missing terrain');
    const faces = [], piers = [];
    let width;
    bridgeInto({
      quad(a,b,c,d,color){
        if (color === BRC.road) width = Math.hypot(a[0]-b[0],a[2]-b[2]);
        if (color === BRC.under) faces.push(Math.min(a[1],b[1],c[1],d[1]));
      },
      box(x,y,z){ piers.push([x,z]); }
    }, br, 'probe');
    // Each section has two slab faces and one lower girder face.
    if (faces.length !== 3*B.deck.length) throw Error('Unexpected bridge mesh');
    const wet = (x,z) => {
      const land = farbLand(x,z);
      if (!Number.isFinite(land)) throw Error('Missing shoreline at bridge');
      return !land;
    };
    const data = [];
    B.deck.forEach((d,i)=>{
      const x=(d.ax+d.bx)/2, z=(d.az+d.bz)/2;
      if (!wet(x,z)) return;
      const bottom = Math.min(...faces.slice(3*i,3*i+3));
      data.push({view:bottom-farbHat(x,z), obstacle:farbUnder(d),
                 ground:-terrH(x,z)-farbZC(x,z), depth:farbDepth(x,z)});
    });
    if (!data.length) throw Error('No sections over water');
    if (!Number.isFinite(width) || data.some(row=>!Object.values(row).every(Number.isFinite)))
      throw Error('Missing bridge profile');
    const max = fn => +Math.max(...data.map(fn)).toFixed(3);
    const missing = B.piers.filter(p=>!piers.some(([x,z])=>Math.hypot(p.x-x,p.z-z)<.01));
    return {width:+width.toFixed(2), obstacleWidth:+(2*B.deck[0].r).toFixed(2),
            piers:piers.length, obstaclePiers:B.piers.length,
            missingOverWater:missing.filter(p=>wet(p.x,p.z)).length,
            maxView:max(t=>t.view), maxObstacle:max(t=>t.obstacle),
            maxGap:max(t=>Math.abs(t.view-t.obstacle)), maxBedGap:max(t=>Math.abs(t.depth-t.ground))};
  };
"""


async def install_probe(pg):
    # Take the same local build as the test page, including its generated data.
    source = await pg.evaluate("""() => Array.from(document.scripts, s=>s.textContent)
        .find(s=>s.includes('const G3 = (() => {') && s.includes('function bridgeInto('))""")
    if not source:
        raise RuntimeError('Expected an unminified local build with G3')
    start = source.index('const G3 = (() => {')
    end = source.index('\n})();', start)
    renderer = source[start:end].replace('function bridgeInto(', MESH + 'function bridgeInto(', 1)
    await pg.evaluate('() => {\n' + renderer + '\n})();\n}')


PROBE = r"""async types => {
  const A = BK.from, B = BK.Z.p, ax = A.x * 1000, az = A.y * 1000, bx = B.x * 1000, bz = B.y * 1000;
  if (!await BK.vecReady([A,B]) || !await farbNeed([A,B], 2)) throw Error('Missing map data');
  const crosses = (d) => {
    const p = farbTurn(ax,az,bx,bz,d.ax,d.az), q = farbTurn(ax,az,bx,bz,d.bx,d.bz);
    return p !== q && p*q <= 0 && farbTurn(d.ax,d.az,d.bx,d.bz,ax,az)*farbTurn(d.ax,d.az,d.bx,d.bz,bx,bz) <= 0;
  };
  const tiles = vecTilesIn(Math.min(ax,bx)-1500,Math.min(az,bz)-1500,Math.max(ax,bx)+1500,Math.max(az,bz)+1500);
  const bridges = BRIDGES.concat(tiles.flatMap(t=>t.bridges || []));
  const round = v => +v.toFixed(3);
  // Trace the inputs of depthWater. Call the game itself for the depth.
  function chart(x,z){
    const p = {x:x/1000,y:z/1000}, L = MAPD.L.depth;
    if (!mapSimAt(p) || !depthHas(p)) throw Error('Outside depth chart');
    const i = Math.floor(clamp(p.x/L.c-.5,L.ix0,L.ix0+L.nx-1.001));
    const j = Math.floor(clamp(p.y/L.c-.5,L.iy0,L.iy0+L.ny-1.001));
    const near = [], outer = [];
    for (let b=-1; b<=2; b++) for (let a=-1; a<=2; a++){
      if (!mapIn(L,i+a,j+b)) continue;
      const v = depthCell(L,i+a,j+b)*L.k;
      if (v>0) (a>=0 && a<=1 && b>=0 && b<=1 ? near : outer).push(v);
    }
    return {x,z,cell:L.c*1000,near,outer,water:round(depthWater(p)),land:!!isLand(p)};
  }
  const out = [], H = S.t/60, opt = {m:FARB.side,keel:FARB.keel,squat:0,boats:true};
  for (const br of bridges){
    if (bridgeUnderUnit(br)) continue;
    const ds = obsBridge(br).deck, points = [];
    if (!ds.some(crosses)) continue;
    const id = 'dekk#'+Math.round(br[4])+','+Math.round(br[5]);
    const len = d => Math.hypot(d.bx-d.ax,d.bz-d.az);
    const total = ds.reduce((s,d)=>s+len(d),0);
    let midpoint, s = 0;
    for (const d of ds){
      const L = len(d), dx = (d.bx-d.ax)/L, dz = (d.bz-d.az)/L;
      if (s<=total/2 && total/2<s+L) midpoint = chart(d.ax+dx*(total/2-s),d.az+dz*(total/2-s));
      for (let t=Math.ceil(s*2)/2; t<s+L; t+=.5){
        const x = d.ax+dx*(t-s), z = d.az+dz*(t-s);
        points.push([x,z,dx,dz]);
      }
      s += L;
    }
    // Nearby cross sections distinguish an opening under the middle of a short
    // span from an approach blocked by the shoreline. Keep piers in both trials.
    const sections = [];
    for (const offset of total < 100 ? [-20,-10,0,10,20] : [0]){
      const water = [];
      for (const [x,z,dx,dz] of points){
        const X = x + dz*offset, Z = z - dx*offset, land = farbLand(X,Z);
        if (!Number.isFinite(land)) throw Error('Missing shore '+id);
        if (!land) water.push([X,Z,Math.atan2(dz,dx)]);
      }
      const boats = {};
      for (const type of types){
        const boat = farbBoat(type), low = {...boat,air:-Infinity};
        const hits = {}, profile = {air:round(boat.air+FARB.airOver),depth:round(boat.T+FARB.keel+FARB.eps),
                                    free:0,withoutDeck:0,hits};
        for (const [x,z,psi] of water){
          const pose = (b,angle) => {
            const hit = farbPose(x,z,angle,b,H,opt);
            if (hit?.what === 'ukjent') throw Error('Unknown geometry '+id);
            return hit;
          };
          const test = b => pose(b,psi) && pose(b,psi+Math.PI);
          const hit = test(low);
          if (hit) hits[hit.what] = (hits[hit.what]||0)+1;
          else {
            profile.withoutDeck++;
            if (!test(boat)) profile.free++;
          }
        }
        boats[type] = profile;
      }
      sections.push({offset,samples:water.length,boats});
    }
    out.push({id,midpoint,mesh:await window.measureBridge(br),headroom:round(Math.max(...ds.map(farbUnder))),sections});
  }
  if (!out.length) throw Error('No deck crossed by '+BK.strek);
  return out;
}"""


async def run(legs):
    os.environ.setdefault('KYST_DIST', str(ROOT / 'dist-vec'))
    sys.path.insert(0, str(ROOT / 'tests'))
    from _env import GAME, boot
    from playwright.async_api import async_playwright
    # Use the same setup as benk.py, without running the allesteder suite.
    path = ROOT / 'tests' / 'allesteder.py'
    setup = next(ast.literal_eval(node.value) for node in ast.parse(path.read_text()).body
                 if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == 'SETUP' for t in node.targets))
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        pg = await browser.new_page()
        errors = []
        pg.on('pageerror', lambda e: errors.append(str(e)))
        await boot(pg, GAME if 'no3d' in GAME else GAME + ',no3d')
        await pg.evaluate(setup, ['skiff', 0, True])
        for file in ('benkobs.js', 'benk.js'):
            await pg.evaluate((Path(benk.HERE) / file).read_text())
        await install_probe(pg)
        for leg in legs:
            await pg.evaluate('s => { BK.strek = s; }', leg['id'])
            prep = await pg.evaluate(benk.PREP, [leg['fra'], leg['til'], 'skiff', 3, 225])
            if 'skip' in prep:
                raise RuntimeError(prep['skip'])
            rows = await pg.evaluate(PROBE, ['skiff', 'sjark', 'kyst21'])
            if errors:
                raise RuntimeError(errors)
            for row in rows:
                print(json.dumps(dict(strek=leg['id'], **row), ensure_ascii=False), flush=True)
        await browser.close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--strek', help='comma-separated bru-* ids (default all)')
    args = parser.parse_args()
    legs = {s['id']: s for s in benk.load_list() if s['id'].startswith('bru-')}
    selected = args.strek.split(',') if args.strek else list(legs)
    if not selected or set(selected) - legs.keys():
        parser.error('unknown bridge leg')
    asyncio.run(run([legs[k] for k in selected]))
