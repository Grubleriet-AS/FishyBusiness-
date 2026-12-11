"""A cairn (varde, K; and Norway's beacon towers, D 'tower') whose ground in the game is sea (tilbakemelding #1013): Krabben in
Møre (62.864 N 6.715 E) is a cairn on a skerry the terrain does not have, and markInto (view3d/05-quays-breakwaters.js) drew it as a
grey box afloat on the water, which a player took for a grey buoy. Such a cairn must stand on a rock footing that goes down under the
sea and is wider than the cairn, its foot over high water; one on land is drawn as before (nothing under the ground). Checked at
Krabben and at the cairn in the sea nearest Bergen, Bodø and Hammerfest. Needs the whole coast in the build (tools/map/out/game).
Prints OK or FEIL per check."""
import asyncio, json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from _env import GAME3D_MIN, boot
from playwright.async_api import async_playwright


def check(ok, what, extra=''):
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + json.dumps(extra, ensure_ascii=False, default=str)[:400]) if extra != '' else ''))


# all the chart packs' marks, and the cairns among them (K, and D with the category 'tower')
ALL = """(async () => { await mapLoadKind('chart'); for (const pk of MAPD.packs.filter(p => p.kind === 'chart')) for (const t of pk.tiles || [pk.tile]){ const q = MAPD.byTile.get('chart:' + t[0] + ':' + t[1]); if (q){ await mapLoad(q); marksAdd(q); } }
  return [...MARKS.tiles.values()].filter(Boolean).flatMap(t => t.marks).filter(m => m[2] === 'K' || (m[2] === 'D' && m[3] === 'tower')).map(m => m.slice(0, 4)); })()"""
# the boat to a mark, its view pack in; then the ground there and what markInto builds: the lowest and highest point, how far from the
# middle the geometry under 0.5 m reaches (the footing)
AT = """(async (mk) => { const b = S.boat; b.status = 'idle'; b.port = null; b.v = 0; b.pos = {x:mk[0], y:mk[1] + 0.06}; const p = {x:mk[0], y:mk[1]};
  await mapNeed(p, 6); const T = MAPD.man.tile, k = Math.floor(p.x / T) + ':' + Math.floor(p.y / T), vp = MAPD.byTile.get('view:' + k);
  for (let i = 0; i < 120 && vp && !vp.buf; i++) await new Promise(r => setTimeout(r, 500));
  const D = G3._debug, x = mk[0] * 1000, z = mk[1] * 1000, g = D.terrH(x, z), m = D.MB(); D.markInto(m, mk, 'vt', false);
  let y0 = 1e9, y1 = -1e9, rLow = 0; const P = m.p;
  for (let i = 0; i < P.length; i += 3){ const y = P[i + 1], r = Math.hypot(P[i] - x, P[i + 2] - z); y0 = Math.min(y0, y); y1 = Math.max(y1, y); if (y < 0.5) rLow = Math.max(rLow, r); }
  return {ll:natLL(p), sea:!isLand(p), depth:Math.round(depthF(p) * 10) / 10, g:Math.round(g * 100) / 100, tris:P.length / 9, y0:Math.round(y0 * 100) / 100, y1:Math.round(y1 * 100) / 100, rLow:Math.round(rLow * 100) / 100, view:!!(vp && vp.buf)}; })"""
PLACES = [('Bergen', 60.39, 5.32), ('Bodø', 67.28, 14.40), ('Hammerfest', 70.66, 23.68)]


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        pg = await br.new_page(viewport={'width': 800, 'height': 600}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg, GAME3D_MIN); await pg.wait_for_function("G3.isActive()", timeout=120000)
        await pg.evaluate("S.tut = 0; S.mult = 0.00001;")
        cairns = await pg.evaluate(ALL)
        check(len(cairns) > 100, 'the chart packs have the coast\'s cairns', {'n': len(cairns)})
        # Krabben: the K at 62.8639 N 6.7153 E
        kr = await pg.evaluate("(C) => { const p = P(62.86394, 6.71525); return C.filter(m => m[2] === 'K').sort((a, b) => Math.hypot(a[0] - p.x, a[1] - p.y) - Math.hypot(b[0] - p.x, b[1] - p.y))[0]; }", cairns)
        picks = [('Krabben', kr)]
        # the nearest cairn standing in the sea round each place (the sim packs there are fetched for isLand)
        for name, lat, lon in PLACES:
            mk = await pg.evaluate("""(async ([C, lat, lon]) => { const p = P(lat, lon); const L = C.filter(m => Math.hypot(m[0] - p.x, m[1] - p.y) < 120).sort((a, b) => Math.hypot(a[0] - p.x, a[1] - p.y) - Math.hypot(b[0] - p.x, b[1] - p.y));
              for (const m of L.slice(0, 80)){ const q = {x:m[0], y:m[1]}; await mapNeed(q, 0); if (!isLand(q) && depthF(q) > 1) return m; } return null; })""", [cairns, lat, lon])
            picks.append((name, mk))
        land = await pg.evaluate("""(async (C) => { const p = P(62.86394, 6.71525); const L = C.filter(m => m[2] === 'K').sort((a, b) => Math.hypot(a[0] - p.x, a[1] - p.y) - Math.hypot(b[0] - p.x, b[1] - p.y));
          for (const m of L.slice(0, 60)){ const q = {x:m[0], y:m[1]}; await mapNeed(q, 0); if (isLand(q)) return m; } return null; })""", cairns)
        for name, mk in picks:
            if not mk:
                check(False, f'a cairn in the sea near {name}'); continue
            r = await pg.evaluate(AT, mk); r['mk'] = mk
            if not r['view'] or r['g'] >= 0.5:
                check(False, f'{name}: the cairn stands where the game\'s ground is sea', r); continue
            check(r['y0'] < -1 and r['rLow'] >= 1.5 and r['y1'] > 3, f'{name}: the cairn in the sea stands on a rock footing down under the water, wider than the cairn', r)
        if land:
            r = await pg.evaluate(AT, land); r['mk'] = land
            check(r['g'] >= 0.5 and r['y0'] >= r['g'] - 0.01 and abs(r['y1'] - r['y0'] - (2.6 if land[2] == 'K' else 3.4)) < 0.05, 'a cairn on land is drawn as before (one box on the ground, nothing under it)', r)
        else:
            check(False, 'a cairn on land near Krabben')
        print('errors:', errs[:3])
        await br.close()

asyncio.run(main())
