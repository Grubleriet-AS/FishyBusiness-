"""Measure two proposed rorbu sites against the game's actual fine terrain grid.

KYST_DIST=dist-vec python3 tools/autonav/rorbuterreng.py /tmp/terreng
Requires Playwright, the local coast packs and Shapely 2. The local test page
omits the two cabins' bed and shoreline cuts. It never changes the build on
disk. Output is a diagnostic, not a sounding or a navigational clearance.
"""
import argparse
import ast
import asyncio
import base64
import hashlib
import json
import math
import os
from pathlib import Path
import re
import sys

from shapely import Polygon, get_coordinates, union_all

from rorbuplass import PLACE, ROOT, SITES, location

def trial_page(source, straight):
    """Recompute only the altered inline script's integrity hash for the local server."""
    terrain = 'if (s.pit){'
    mask = 'if (!s.pit || !near(s.o[0], s.o[1]))'
    condition = "s.id==='rb28' || s.id==='rb526'"
    for marker in (terrain, mask):
        if source.count(marker) != 1:
            raise ValueError('Unknown 3D build. Check siteTerr and buildLandMask.')

    def digest(script):
        return 'sha256-' + base64.b64encode(hashlib.sha256(script.encode()).digest()).decode()

    script, = [s for s in re.findall(r'<script(?: [^>]*)?>(.*?)</script>', source, re.S)
               if terrain in s and mask in s]
    changed = script.replace(terrain, f'if ({condition}) continue; {terrain}').replace(
        mask, f'if ({condition}) continue; {mask}')
    if straight:
        marker = 'const ownQuay = f =>'
        if changed.count(marker) != 1:
            raise ValueError('Unknown drawDocks build')
        changed = changed.replace(marker, """
        if(DKM.ktre)for(const s of sitesNow()){
          if(s.id!=='rb28'&&s.id!=='rb526')continue;
          const len=window.trialLength[s.id];
          if(!len)continue;
          const [u,v]=s.u, yaw=Math.atan2(-u,-v);
          for(let i=3;i<len;i+=6)
            drawN(DKM.ktre,model(s.o[0]-v*i-eye[0],-.012-eye[1],s.o[1]+u*i-eye[2],yaw,0,0));
        }
        """ + marker)
    if digest(script) not in source:
        raise ValueError('Missing local build hash')
    return source.replace(script, changed).replace(digest(script), digest(changed))


# The heights in FINEM.pos are the actual local vertex positions, unlike meshH
# which queries terrRaw again. Capture the grid only once it covers the site.
GRID = """id=>{
  const d=G3._debug,m=d.FINEM,s=d.sitesNow().find(t=>t.id===id);
  if(!s||!m||!d.landMask||Math.abs(m.cx-s.o[0])>220||Math.abs(m.cz-s.o[1])>220)return null;
  const V=[];
  for(let i=0;i<m.pos.length;i+=3){
    const x=m.x0+m.pos[i],z=m.z0+m.pos[i+2];
    if(Math.abs(x-s.o[0])<78&&Math.abs(z-s.o[1])<78)V.push([i/3,x,z,m.pos[i+1]]);
  }
  const ships={};
  for(const type of ['kyst15','sjark']){
    const bp=berthPose(id,type),b=farbBoat(type);
    ships[type]={hull:farbHull(bp.x*1000,bp.y*1000,bp.hd,b),length:b.L,draft:b.T,
      echo:depthNav(bp),zc:tideZC(bp),out:bp.face.out};
  }
  return {V,n:m.gn,o:s.o,u:s.u,lift:s.lift,ships};
}"""


def rectangles(o, u):
    def rect(a, b, low, high):
        return Polygon([(o[0]+u[0]*x-u[1]*z, o[1]+u[1]*x+u[0]*z)
                        for x, z in ((a, low), (b, low), (b, high), (a, high))])
    return rect


def pier(rect, length, out):
    # drawDocks / quayMod and brygge.py kai_tre. The deck only, no fenders.
    width = 3 * math.ceil((length+4)/6)
    rows = math.ceil((out+.5)/4.2)
    return union_all([rect(-width, width, out-4.4, out-.2),
                      rect(-3, 3, out-.2-4.2*rows, out-4.4)])


def triangles(grid):
    # Same two triangles as gridIdx in 03-berths-naust.js. Dry-pass culling
    # and shader discards are not modelled. This is the underlying terrain.
    v = {i: (x, z, h) for i, x, z, h in grid['V']}
    n = grid['n']
    for i, a in v.items():
        if i % n == n-1 or not all(j in v for j in (i+1, i+n, i+n+1)):
            continue
        b, c, d = v[i+1], v[i+n], v[i+n+1]
        yield (a, c, b)
        yield (d, b, c)


def highest(grid, area):
    """A planar triangle peaks at a vertex of its intersection with the footprint."""
    left, low, right, high = area.bounds
    total, peak = 0, -math.inf
    for a, b, c in triangles(grid):
        x, z, h = a
        if min(x, c[0]) > right or max(x, c[0]) < left or min(z, b[1]) > high or max(z, b[1]) < low:
            continue
        part = area.intersection(Polygon([pt[:2] for pt in (a, b, c)]))
        total += part.area
        for px, pz in get_coordinates(part):
            y = h + (px-x)*(c[2]-h)/(c[0]-x) + (pz-z)*(b[2]-h)/(b[1]-z)
            peak = max(peak, y)
    if not math.isfinite(peak) or abs(total-area.area) > 1e-4:
        raise ValueError('Incomplete fine grid coverage')
    return peak


def measure(grid, straight_length=None):
    rect = rectangles(grid['o'], grid['u'])
    report = dict(lift=grid['lift'], n=grid['n'])
    report['cabinGap'] = 2.62 + grid['lift'] - highest(grid, rect(-3.25, 3.25, -13.2, -5.2))
    for name, ship in grid['ships'].items():
        hull = Polygon(ship['hull'])
        deck = (rect(-2.1, 2.1, 0, straight_length) if straight_length else
                pier(rect, ship['length'], ship['out']))
        depth = -highest(grid, hull) - ship['zc']
        report[name] = dict(minDepth=depth, margin=depth-ship['draft'], echoCentre=ship['echo'],
                            deckGap=2.4-.012-highest(grid, deck), distance=hull.distance(deck))
    return report


async def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    parser.add_argument('--variant', choices=('deck','left','right'), default='deck')
    args = parser.parse_args()
    straight = args.variant != 'deck'
    directory = args.directory.resolve()
    directory.mkdir(exist_ok=True, parents=True)
    dist = Path(os.environ.setdefault('KYST_DIST', str(ROOT/'dist-vec'))).resolve()
    html = trial_page((dist/'index.html').read_text(encoding='utf-8'), straight)
    sys.path.insert(0, str(ROOT/'tests'))
    from _env import GAME, boot
    from playwright.async_api import async_playwright
    if 'no3d' in GAME or not GAME.startswith('http://127.0.0.1:'):
        raise ValueError('Use local 3D build with KYST_LITE unset')
    code = ast.parse((ROOT/'tests/allesteder.py').read_text(encoding='utf-8'))
    setup = next(ast.literal_eval(n.value) for n in code.body if isinstance(n, ast.Assign)
                 and any(isinstance(t, ast.Name) and t.id == 'SETUP' for t in n.targets))

    async def serve(route):
        await route.fulfill(content_type='text/html; charset=utf-8', body=html)

    async with async_playwright() as pw:
        browser = await pw.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader',
                                                 '--ignore-gpu-blocklist'])
        page = await browser.new_page(viewport={'width': 830, 'height': 530})
        errors = []
        page.on('pageerror', lambda e: errors.append(str(e)))
        await page.route(GAME.split('#')[0], serve)
        await page.add_init_script('window.trialLength={};')
        await boot(page, GAME)
        await page.wait_for_function('G3.isActive()', timeout=120000)
        await page.evaluate(setup, ['kyst15', 0, True])
        await page.add_style_tag(content='body *:not(#gl):not(:has(#gl)){visibility:hidden!important}'
                                         ' #gl {visibility:visible!important}')
        await page.evaluate('()=>{S.mult=0;window.BK={}}')
        for key in SITES:
            site = location(key, args.variant)
            await page.evaluate('([k,length])=>{window.trialLength[k]=length}', [key, site[4]])
            await page.evaluate(PLACE, [key, args.variant, site])
            await page.evaluate("""async id=>{
              ALS.put(id,'main');
              Object.assign(G3._debug.cam,{helm:false,pitch:.89,dist:105,yaw:.1});
              await mapPreload([S.boat.pos],[['view',2]]);
            }""", key)
            previous = None
            for _ in range(40):
                await page.wait_for_timeout(2200)
                data = await page.evaluate(GRID, key)
                if errors:
                    raise RuntimeError(errors)
                if data and data == previous:
                    break
                previous = data
            else:
                raise RuntimeError('No stable local terrain grid for '+key)
            result = measure(data, site[4] if straight else None)
            print(json.dumps(dict(id=key, **result), allow_nan=False), flush=True)
            (directory/(key+'.json')).write_text(json.dumps(data), encoding='utf-8')
            await page.evaluate("""([id,len])=>{
              const {o,u}=RBID.get(id).site, b=(len-12)/2;
              G3._debug.flkLook([o[0]-u[1]*b,2,o[1]+u[0]*b],len+21,.74,Math.atan2(u[0],-u[1])+.25);
              return new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(()=>resolve())));
            }""", [key, site[4]])
            await page.screenshot(path=directory/(key+'.png'))
        await browser.close()


if __name__ == '__main__':
    asyncio.run(main())
