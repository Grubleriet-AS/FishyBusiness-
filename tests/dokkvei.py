"""No floating dock across a trade place's way in (tilbakemelding #1204, 13.12.2026). The coast's harbours lay a floating dock for their
small boats (moorHarbour, dockFree in core/05-vessels.js) on the shore near the harbour; at Urangsvåg utstyrsbutikk (Bømlo) it ran
across the narrow sound to the shop's quay, right over the way in Autonav sails (approachPath), and a skiff struck it going in and out
(«Hardt støt mot flytebrygga», tests/allesteder.py with KYST_ALLE_ID=sb198221_1375848). For Urangsvåg and the three trade places
nearest Bergen, Bodø, Hammerfest and Båtsfjord (stikkprøver along the coast): the harbours round the place are moored, and every
floating dock within 1.5 km keeps CLEAR m from the place's way in (the dock's line from the shore to 2 m past its last pontoon).
Prints the docks it saw per place, so a run where no dock was laid at all is seen. Needs the whole coast (dist-vec). LITE."""
import asyncio, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.environ['KYST_DIST'] = os.environ.get('KYST_DIST') or os.path.join(ROOT, 'dist-vec')
from _env import GAME, boot
from playwright.async_api import async_playwright

CLEAR = 12   # m from the way's line to the dock's line (the boats along it lie up to 5.5 m off it, and the boat going in needs room)

PICK = r"""() => { const C = [[59.834, 5.1328, 1], [60.393, 5.324, 3], [67.283, 14.38, 3], [70.663, 23.682, 3], [70.636, 29.719, 3]], out = [];
  for (const [lat, lon, n] of C){ const c = P(lat, lon); for (const q of PORTS.filter(q => !q.havOnly && !out.includes(q.id)).sort((a, b) => dist(a.p, c) - dist(b.p, c)).slice(0, n)) out.push(q.id); }
  return out; }"""

ONE = r"""async ([pid, clear]) => { const pt = portById(pid), X = pt.p.x * 1000, Z = pt.p.y * 1000, R = {id:pid, name:pt.name, ll:natLL(pt.p)};
  await mapPreload([pt.p], [['sim', 3], ['chart', 3], ['vec', 2]]);
  for (let i = 0; i < 100 && !vecTilesIn(X - 1, Z - 1, X + 1, Z + 1).length; i++){ try { mapNeed(pt.p, 2); } catch (e){} await new Promise(r => setTimeout(r, 100)); }
  S.boat.pos = {x:pt.p.x, y:pt.p.y};
  // the harbours in reach moored (npcStates -> coastMoor -> moorHarbour), twice with a pause: the fine coast may come in between
  for (let k = 0; k < 2; k++){ try { npcStates(S.t / 60); } catch (e){} await new Promise(r => setTimeout(r, 300)); S.t++; }
  let A; try { A = approachPath(pt); } catch (e){ R.why = 'no way in: ' + String(e && e.message).slice(0, 80); return R; }
  const W = A.map(q => [q.x * 1000, q.y * 1000]).concat([[X, Z]]), seg = (px, pz) => { let m = 1e9; for (let i = 1; i < W.length; i++){ const [ax, az] = W[i - 1], dx = W[i][0] - ax, dz = W[i][1] - az, l2 = dx * dx + dz * dz || 1, u = clamp(((px - ax) * dx + (pz - az) * dz) / l2, 0, 1); m = Math.min(m, Math.hypot(ax + dx * u - px, az + dz * u - pz)); } return m; };
  R.docks = []; const seen = new Set();
  for (const d of docksIn(X - 1500, Z - 1500, X + 1500, Z + 1500)){ if (seen.has(d) || Math.hypot(d.o[0] - X, d.o[1] - Z) > 1500) continue; seen.add(d);
    const s1 = d.s0 + d.np * FDOCK.PL; let m = 1e9; for (let s = 0; s <= s1 + 2; s += 1) m = Math.min(m, seg(d.o[0] + d.n[0] * s, d.o[1] + d.n[1] * s));
    R.docks.push({at:[Math.round(d.o[0] - X), Math.round(d.o[1] - Z)], np:d.np, way:Math.round(m)}); }
  R.bad = R.docks.filter(d => d.way < clear); return R; }"""


async def main():
    if not os.path.isdir(os.path.join(ROOT, 'tools', 'map', 'out', 'game')):
        print('FEIL the whole coast is not in the build (tools/map/game.py, KYST_DIST=dist-vec KYST_VEC=1 node build.mjs)'); return
    async with async_playwright() as p:
        br = await p.chromium.launch()
        pg = await (await br.new_context(viewport={'width': 1280, 'height': 800})).new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg, GAME + ('' if 'no3d' in GAME else ',no3d'))
        await pg.evaluate("() => { TAB.held = true; S.t = Math.round((Date.UTC(2027, 5, 15, 11) - EPOCH) / 6e4); WX_FORCE = {w:3, d:225}; }")
        ids = await pg.evaluate(PICK); bad, nd, noway = [], 0, []
        for pid in ids:
            r = await pg.evaluate(ONE, [pid, CLEAR])
            print('dokkvei:', r.get('name'), [round(r['ll']['lat'], 4), round(r['ll']['lon'], 4)], json.dumps(r.get('docks')), r.get('why') or '', flush=True)
            if r.get('why'): noway.append(r.get('name'))
            nd += len(r.get('docks') or []); bad += [(r.get('name'), d) for d in r.get('bad') or []]
        print('places:', len(ids), '| docks within 1.5 km:', nd)
        print(('OK  ' if not noway else 'FEIL') + ' every place has its way in (approachPath)', noway)
        print(('OK  ' if not bad else 'FEIL') + ' no floating dock within %d m of a trade place\'s way in (%d)' % (CLEAR, len(bad)), bad)
        print(('OK  ' if nd else 'FEIL') + ' the harbours round the places laid docks at all (%d)' % nd)
        print('errors:', errs[:3])
        await br.close()

asyncio.run(main())
