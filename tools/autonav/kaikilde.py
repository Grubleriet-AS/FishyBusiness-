"""Trace active coastal facilities to their packed quay faces. No game changes.

KYST_DIST=dist-vec python3 tools/autonav/kaikilde.py > /tmp/quays.json
Requires the vec packs, Playwright, numpy and requests. A 'coast' match is a
candidate inferred from a shoreline, not proof of a quay or a navigable berth.
"""
import asyncio
from collections import Counter, defaultdict
import json
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
TYPES = ('pier', 'pier-line', 'quay', 'coast')

# Use the game's actual selection of receivers. The purchase register has many
# more entries than there are distinct ports. Preserve the id used by saves.
FACILITIES = """()=>{
  const sites=new Map();
  for (const r of STEDER_D.r){
    const key=(r[5]?'sv':'sb')+Math.round(r[0]*1000)+'_'+Math.round(r[1]*1000);
    sites.set(STEDER_D.was?.[key] || key,r.slice(0,5));
  }
  for (const m of MOTTAK.m) if (m.q) sites.set('m'+m.id,m.q.slice(0,6));
  return PORTS.filter(p=>p.coastal && (p.sted || p.havMottak)).map(p=>{
    const face=sites.get(p.id), u=UNITS[p.id];
    if (!face || !u || Math.hypot(face[0]*1000-u.o[0],face[1]*1000-u.o[1])>.01)
      throw Error('Missing or displaced unit '+p.id);
    return {id:p.id,name:p.name,kind:p.sted || 'mottak',face,blockM:ugeo(u).E*2};
  });
}"""


def index_faces(columns):
    # Same rounding as the placement scripts. Multiple features can share
    # all five fields. Never infer the source from just the first match.
    index = defaultdict(set)
    for x, z, angle, length, depth, kind in zip(*columns, strict=True):
        key = (round(float(x), 4), round(float(z), 4), round(float(angle), 3),
               round(float(length), 1), round(float(depth), 2))
        if not 0 <= kind < len(TYPES):
            raise ValueError(f'Unknown face type {kind}')
        index[key].add(int(kind))
    return index


def classify(face, index):
    options = sorted(index.get(tuple(face[:5]), ()))
    # mottak.json stores the kind. In steder.json that slot means yard/shop,
    # so FACILITIES has deliberately excluded it.
    if len(face) == 6:
        source = TYPES[face[5]] if face[5] in options else 'unmatched'
    elif len(options) == 1:
        source = TYPES[options[0]]
    else:
        source = 'ambiguous' if options else 'unmatched'
    return source, [TYPES[k] for k in options]


async def audit():
    from playwright.async_api import async_playwright
    dist = Path(os.environ.get('KYST_DIST', ROOT / 'dist-vec')).resolve()
    os.environ['KYST_DIST'] = str(dist)
    sys.path[:0] = [str(ROOT / 'tests'), str(ROOT / 'tools/mottak')]
    from _env import GAME, boot
    from mottak import quay_faces

    md = dist / 'map'
    packs = json.loads((md / 'manifest.json').read_text(encoding='utf-8'))['packs']
    missing = [p['file'] for p in packs if p['kind'] == 'vec' and not (md / p['file']).is_file()]
    if missing:
        raise ValueError(f'Missing {len(missing)} vec packs, including {missing[0]}')
    columns = quay_faces(str(md))
    if columns is None:
        raise ValueError(f'No quay data in {md}')
    index = index_faces(columns)
    async with async_playwright() as pw:
        browser = await pw.chromium.launch()
        page = await browser.new_page()
        errors = []
        page.on('pageerror', lambda e: errors.append(str(e)))
        await boot(page, GAME if 'no3d' in GAME else GAME + ',no3d')
        sites = await page.evaluate(FACILITIES)
        if errors or not sites or len({s['id'] for s in sites}) != len(sites):
            raise ValueError(f'Invalid harbour list or page errors: {errors}')
        await browser.close()
    counts = defaultdict(Counter)
    for s in sites:
        s['source'], s['matches'] = classify(s['face'], index)
        counts[s['kind']][s['source']] += 1
    return {'counts': counts, 'sites': sites}


if __name__ == '__main__':
    print(json.dumps(asyncio.run(audit()), ensure_ascii=False, indent=2))
