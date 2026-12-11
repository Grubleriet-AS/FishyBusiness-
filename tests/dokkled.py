"""No floating dock of the coast's harbours across the way in to a place of trade (tilbakemelding #525, 11.12.2026). The coast's
harbours lay a floating dock for their boats under 11 m that the quays did not take (moorHarbour in core/05-vessels.js, FDOCK), and it kept
only 60-65 m from the harbour points; at Urangsvåg utstyrsbutikk (Bømlo) the shop lies at the end of a narrow inlet, and the dock lay
across the inlet 40-65 m out with its boats on both sides, on the way in (approachPath in core/07-harbours.js): a boat going in hit it.
At Urangsvåg, Brandasund, Bergen, Bodø, Hammerfest and Båtsfjord: every harbour's floating docks and the boats along them, against the way
in (approachPath and the harbour point) to each place of trade within 1.5 km: no pontoon nearer than 15 m to it, no boat at a dock nearer
than 12 m. Without the 3D view, the vec packs in the build (KYST_DIST, dist-vec as run.py builds it). Prints OK or FEIL per place."""
import asyncio, json, os
from playwright.async_api import async_playwright
ROOT0 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('KYST_DIST', os.path.join(ROOT0, 'dist-vec'))
from _env import *

def check(c, what, extra=''): print(('OK  ' if c else 'FEIL') + ' ' + what + (('  ' + json.dumps(extra, ensure_ascii=False)[:600]) if extra != '' else ''))

PLACES = [('Urangsvåg', 59.8340, 5.1325), ('Brandasund', 59.8921, 5.0947), ('Bergen', 60.3990, 5.3180), ('Bodø', 67.2830, 14.3800),
          ('Hammerfest', 70.6634, 23.6821), ('Båtsfjord', 70.6349, 29.7230)]

PROBE = """async ([la, lo]) => { const c = P(la, lo), b = S.boat; b.status = 'idle'; b.port = null; S.plan = null; b.v = 0; b.pos = c;
  S.t = Math.round((Date.UTC(2027, 6, 10, 12) - EPOCH) / 6e4); await mapNeed(c, MAPD.simR); vecWant(c.x - 3, c.y - 3, c.x + 3, c.y + 3);
  for (let i = 0; i < 60; i++){ vecTilesIn((c.x - 3) * 1000, (c.y - 3) * 1000, (c.x + 3) * 1000, (c.y + 3) * 1000); COASTM.k = ''; npcStates(S.t / 60); await new Promise(r => setTimeout(r, 250)); }
  const lanes = []; for (const pt of PORTS){ if (pt.havOnly || dist(pt.p, c) > 4) continue; let ap = []; try { ap = approachPath(pt) || []; } catch (e){} lanes.push({id:pt.id, L:[...ap, pt.p].map(q => [q.x * 1000, q.y * 1000])}); }
  const near = (x, z) => { let best = {d:1e9}; for (const l of lanes){ const L = l.L; for (let i = 0; i < L.length; i++){ const [ax, az] = L[Math.max(0, i - 1)], [bx, bz] = L[i], dx = bx - ax, dz = bz - az, l2 = dx * dx + dz * dz || 1, u = clamp(((x - ax) * dx + (z - az) * dz) / l2, 0, 1), d = Math.hypot(ax + dx * u - x, az + dz * u - z); if (d < best.d) best = {d, id:l.id}; } } return best; };
  const hits = [], seen = {harbours:0, docks:0, boats:0, lanes:lanes.length};
  for (const t of VEC.tiles.values()) for (const h of t.npc || []){ if (dist(h, c) > 3 || h.moorVer !== MOOR.ver) continue; seen.harbours++;
    for (const d of h.docks || []){ seen.docks++; const s1 = d.s0 + d.np * FDOCK.PL;
      for (let s = d.s0; s <= s1 + 0.01; s += 2){ const x = d.o[0] + d.n[0] * s, z = d.o[1] + d.n[1] * s, n = near(x, z); if (n.d < 15){ hits.push({what:'flytebrygge', place:n.id, d:+n.d.toFixed(1), at:[Math.round(x), Math.round(z)]}); break; } } }
    for (const q of h.boats){ if (!(q.moored && q.moored.dock)) continue; seen.boats++; const x = q.moored.p.x * 1000, z = q.moored.p.y * 1000, n = near(x, z); if (n.d < 12) hits.push({what:'båt ved flytebrygga', place:n.id, d:+n.d.toFixed(1), at:[Math.round(x), Math.round(z)]}); } }
  return {seen, hits:hits.slice(0, 6), n:hits.length}; }"""


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await (await b.new_context(viewport={'width': 900, 'height': 700})).new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg, GAME_TUT + '#notut,no3d')
        for name, la, lo in PLACES:
            r = await pg.evaluate(PROBE, [la, lo]); s = r['seen']
            check(s['harbours'] > 0 and s['lanes'] > 0 and r['n'] == 0, '%s: ingen flytebrygge eller båt ved den i veien inn til et handelssted (%d havner, %d flytebrygger, %d båter ved dem, %d handelssteder)' % (name, s['harbours'], s['docks'], s['boats'], s['lanes']), r['hits'] if r['n'] else '')
        check(not errs, 'ingen sidefeil', errs[:2])
        await b.close()
asyncio.run(main())
