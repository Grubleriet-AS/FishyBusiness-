"""Compare a harbour's rendered terrain with the sounder and Autonav, in game metres.

KYST_DIST=dist-vec python3 tools/autonav/kaiprofil.py mTF9 [--without-channels]
Requires the local map packs and Playwright. Development only, not for navigation.
The triangles here are the harbour terrain patch, not other meshes (decks, rocks,
ships) or the final shaded pixels. A hole in the patch has no measured depth.
"""
import argparse
import asyncio
import json
import math
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]

# UPATCH keeps local vertex positions, but only a WebGL handle for the indices.
# Observe the actual index order (including the hole for the quay block). Never
# reconstruct the grid from a presumed diagonal or substitute terrH for a hole.
HOOK = """
window.patchDraws = new WeakSet();
window.patchIndices = new WeakMap();
for (const C of [window.WebGL2RenderingContext, window.WebGLRenderingContext]){
  if (!C) continue;
  const a=C.prototype, upload=a.bufferData, draw=a.drawElements, bind=a.bindBuffer;
  const elements=new WeakMap();
  a.bindBuffer=function(t,b){
    if (t===this.ELEMENT_ARRAY_BUFFER) elements.set(this,b);
    return bind.call(this,t,b);
  };
  a.bufferData=function(t,data,...rest){
    if (t===this.ELEMENT_ARRAY_BUFFER && data instanceof Uint16Array){
      const k=this.getParameter(this.ELEMENT_ARRAY_BUFFER_BINDING);
      if (k) patchIndices.set(k,data.slice());
    }
    return upload.call(this,t,data,...rest);
  };
  a.drawElements=function(mode,count,type,offset){
    const k=elements.get(this);
    if (k && mode===this.TRIANGLES && type===this.UNSIGNED_SHORT && offset===0 &&
        !patchDraws.has(k) && patchIndices.get(k)?.length===count &&
        k===this.getParameter(this.ELEMENT_ARRAY_BUFFER_BINDING)) patchDraws.add(k);
    return draw.apply(this,arguments);
  };
}
"""

MOVE = """async id=>{
  const u=UNITS[id];
  if (!u || u.id!==id) throw Error('Unknown harbour unit: '+id);
  const p={x:u.o[0]/1000,y:u.o[1]/1000};
  await mapPreload([p],[['sim',3],['chart',3],['vec',1.5],['view',2]]);
  if (!mapReadyAt(p,0.2)) throw Error('Missing local map data');
  S.mult=0; S.t=Math.round((Date.UTC(2027,5,15,11)-EPOCH)/6e4);
  const b=S.boat;
  b.status='idle'; b.port=null; b.plan=null; S.plan=null;
  b.pos={x:p.x+u.n[0]*.065,y:p.y+u.n[1]*.065};
  b.heading=Math.atan2(-u.n[0],u.n[1]);
  const c=G3._debug.cam;
  c.helm=false; c.dist=55; c.pitch=.38; c.yaw=.2;
}"""

SAMPLE = """([id,extra])=>{
  const D=G3._debug, U=UNITS[id], m=D.UPATCH.find(m=>m.unit===id);
  if (!m || !patchDraws.has(m.ib)) return null;
  const a=patchIndices.get(m.ib), v=m.pos;
  if (!a || a.length!==m.n || a.length%3) throw Error('Missing patch triangles');
  function vertex(i){
    const j=a[i]*3;
    return [v[j]+m.o[0],v[j+2]+m.o[1],v[j+1]];
  }
  function mesh(x,z){
    for (let k=0;k<a.length;k+=3){
      const [u,t,h]=vertex(k), [b,d,y]=vertex(k+1), [f,g,r]=vertex(k+2);
      const det=(b-u)*(g-t)-(d-t)*(f-u);
      if (!det) continue;
      const w=((x-u)*(g-t)-(z-t)*(f-u))/det, q=((z-t)*(b-u)-(x-u)*(d-t))/det;
      if (w>=-1e-7 && q>=-1e-7 && w+q<=1.0000001) return h+w*(y-h)+q*(r-h);
    }
    return null;
  }
  function sample([x,z]){
    const p={x:x/1000,y:z/1000}, zc=tideZC(p), cd=h=>h==null?null:-h-zc;
    if (!mapReadyAt(p,0)) throw Error('Missing map at sample');
    // UI sounder = depthNav + tideCD. At chart datum the last term is zero.
    return {x,z,zc,local:unitL(U,x,z),pocket:inHarbourPocket(p),land:isLand(p),
      water:depthWater(p),echo:depthNav(p),nav:farbDepth(x,z),profile:cd(farbShoreG(x,z)),
      raw:cd(D.terrRaw(x,z)),terrain:cd(D.terrH(x,z)),mesh:cd(mesh(x,z))};
  }
  const line=[1,3,5,8,10,15,20,25,30,35,40,45,50,55,60].map(t=>unitW(U,0,t));
  return {id,origin:m.o,normal:U.n,triangles:m.n/3,channels:farbDug().length,
          points:extra.concat(line).map(sample)};
}"""


def stable(a, b):
    """Ignore sub-millimetre changes in the game's cached local chart datum."""
    if isinstance(a, float) and isinstance(b, (int, float)):
        return abs(a - b) < .001
    if isinstance(a, dict) and isinstance(b, dict):
        return a.keys() == b.keys() and all(stable(a[k], b[k]) for k in a)
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(stable(x, y) for x, y in zip(a, b))
    return a == b


async def measure(args):
    from playwright.async_api import async_playwright
    os.environ.setdefault('KYST_DIST', str(ROOT / 'dist-vec'))
    sys.path.insert(0, str(ROOT / 'tests'))
    from _env import GAME, boot
    if 'no3d' in GAME:
        raise ValueError('Terrain measurement needs 3D. Unset KYST_LITE.')

    async with async_playwright() as pw:
        browser = await pw.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader',
                                                 '--ignore-gpu-blocklist'])
        page = await browser.new_page(viewport={'width': 640, 'height': 432})
        errors = []
        page.on('pageerror', lambda e: errors.append(str(e)))
        await page.add_init_script(HOOK)
        url = GAME + ',trees0,life0,vind0,marina0,near0'
        await boot(page, url + (',renne0' if args.without_channels else ''))
        await page.wait_for_function('G3.isActive()', timeout=120000)
        if args.without_channels:
            # renne0 skips only the 3D cuts. Clear them in navigation as well.
            await page.evaluate("""()=>{
              for (const k of Object.keys(RENNER.renner)) farbDig('renne:'+k,null);
              RENNER.renner={};
              if (farbDug().length) throw Error('Channel cuts remain');
            }""")
        for unit in args.units:
            await page.evaluate(MOVE, unit)
            previous = None
            for _ in range(8):
                await page.wait_for_function(
                    'id=>G3._debug.UPATCH.some(m=>m.unit===id && patchDraws.has(m.ib))',
                    arg=unit, timeout=150000)
                await page.evaluate('()=>new Promise(resolve=>requestAnimationFrame(()=>resolve()))')
                result = await page.evaluate(SAMPLE, [unit, args.point])
                if errors:
                    raise RuntimeError(errors)
                if result and stable(result, previous):
                    break
                previous = result
            else:
                raise RuntimeError('No stable drawn terrain patch for '+unit)
            if not any(pt['mesh'] is not None for pt in result['points']):
                raise RuntimeError('No patch coverage for '+unit)
            print(json.dumps(result, allow_nan=False), flush=True)
        await browser.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('units', nargs='+', help='harbour unit ids, e.g. mTF9')
    parser.add_argument('--point', type=float, nargs=2, action='append', default=[], metavar=('X', 'Z'),
                        help='extra point in game metres, for a single harbour')
    parser.add_argument('--without-channels', action='store_true')
    args = parser.parse_args()
    if args.point and (len(args.units) != 1 or not all(math.isfinite(x) for p in args.point for x in p)):
        parser.error('--point needs finite coordinates and a single harbour')
    asyncio.run(measure(args))


if __name__ == '__main__':
    main()
