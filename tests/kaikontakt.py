"""The quay built out to a coast harbour's boat is something she strikes (tilbakemelding #1076, 14.12.2026: the sjark lay up on the quay
edge in the 3D view at Vannvåg, Nord-Troms). Where the 3D shore is in the way, a harbour's boat lies at a quay built out from the face to
her side (face.out, quayOut in core/07-harbours.js; view3d/22-docks-air.js quayMod draws it, as long as she is and 2 m more each end).
That deck stands over water on the fine coast, so the player's boat must meet it as she meets the other quays (core/11b-obstacles.js
fixIndex, which the boat model's contact reads, 16b-dyn.js dynContact).
1. At Vannvåg (nord), Bergen (sør) and Rørvik (midt): for every coast-harbour boat within 3 km moored at a face with a quay built out
   (out > 0.3 m), the points of the drawn deck that are water on the fine coast are inside a fixed obstacle (dynObsNear, dynInside).
2. At Vannvåg by hand: the sjark run slowly at the end of the built-out quay stops against its front, not on top of it.
Without the 3D view (no3d), the vec packs in the build (KYST_DIST, dist-vec as run.py builds it). Prints OK or FEIL per check."""
import asyncio, json, os
from playwright.async_api import async_playwright
ROOT0 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('KYST_DIST', os.path.join(ROOT0, 'dist-vec'))
from _env import *

def check(c, what, extra=''): print(('OK  ' if c else 'FEIL') + ' ' + what + (('  ' + json.dumps(extra, ensure_ascii=False)[:600]) if extra != '' else ''))

PLACES = [('Vannvåg', 70.0505, 19.9184), ('Bergen', 60.3990, 5.3180), ('Rørvik', 64.8610, 11.2370)]

LOAD = """async ([la, lo]) => { const c = P(la, lo), b = S.boat; b.status = 'idle'; b.port = null; S.plan = null; b.v = 0; b.pos = c;
  S.t = Math.round((Date.UTC(2027, 2, 10, 23) - EPOCH) / 6e4); await mapNeed(c, MAPD.simR); vecWant(c.x - 3, c.y - 3, c.x + 3, c.y + 3);
  for (let i = 0; i < 60; i++){ vecTilesIn((c.x - 3) * 1000, (c.y - 3) * 1000, (c.x + 3) * 1000, (c.y + 3) * 1000); COASTM.k = ''; npcStates(S.t / 60); await new Promise(r => setTimeout(r, 250)); }
  return true; }"""

# the built-out quays within 3 km: the deck's points (along it in 1.5 m steps, 0.8 m in from its front) that are water, and those of
# them no fixed obstacle has
DECKS = """([la, lo]) => { const c = P(la, lo), quays = [], miss = []; let water = 0;
  for (const t of VEC.tiles.values()) for (const h of t.npc || []){ if (dist(h, c) > 3 || h.moorVer !== MOOR.ver) continue;
    for (const q of h.boats){ const F = q.moored && !q.moored.none && q.moored.face; if (!F || F.dock || !(F.out > 0.3)) continue;
      const n = Math.ceil((q.L + 4) / 6); quays.push({id:q.id, out:+F.out.toFixed(1), n});
      for (let a = -n * 3 + 0.5; a <= n * 3 - 0.5; a += 1.5){ const x = F.x + F.ux * a + F.nx * (F.out - 0.8), z = F.z + F.uz * a + F.nz * (F.out - 0.8);
        if (isLand({x:x / 1000, y:z / 1000})) continue; water++;
        if (!dynInside(dynObsNear(x, z, 30), x, z)) miss.push({id:q.id, a:+a.toFixed(1), out:+F.out.toFixed(1)}); } } }
  return {quays:quays.length, water, miss:miss.length, first:miss.slice(0, 4)}; }"""

# by hand at the quay built out at Vannvåg, in a calm, through the harbour's boat lying at it (the player's boat does not strike her, SJV.ghost):
# from 20 m off its front straight in at a slow throttle; how far in over the deck her bow or a shoulder came (m)
HAND = """() => { const c = P(70.0505, 19.9184), b = S.boat; let best = null;
  for (const t of VEC.tiles.values()) for (const h of t.npc || []){ if (dist(h, c) > 0.5 || h.moorVer !== MOOR.ver) continue;
    for (const q of h.boats){ const F = q.moored && !q.moored.none && q.moored.face; if (F && !F.dock && F.out > 0.3 && (!best || F.out > best.F.out)) best = {F, q}; } }
  if (!best) return {none:true};
  const {F, q} = best, n = Math.ceil((q.L + 4) / 6), a = 0; WX_FORCE = {w:0, d:0};
  b.type = 'sjark'; applyVessel(); b.status = 'idle'; b.port = null; b.anch = null; S.plan = null; b.drv = null; b.dyn = null; b.v = 0;
  b.pos = {x:(F.x + F.ux * a + F.nx * (F.out + 20)) / 1000, y:(F.z + F.uz * a + F.nz * (F.out + 20)) / 1000}; b.heading = Math.atan2(-F.nx, F.nz);
  S.settings.manual = true; helmTake(); S.helm.thr = 0.12; S.helm.rud = 0; let deep = 0, at = null;
  // (her bow and shoulders: how far any of them came in over the deck, 6 m bays about the berth from 1.5 m in on the shore out to its
  // front: the depth to its nearest edge)
  for (let i = 0; i < 400; i++){ helmStep(0.2); const s = Math.sin(b.heading), cs = Math.cos(b.heading), L2 = BOAT.len / 2, B2 = BOAT.beam / 2;
    for (const [fa, fb] of [[1, 0], [0.6, 1], [0.6, -1]]){ const x = b.pos.x * 1000 + s * fa * L2 + cs * fb * B2, z = b.pos.y * 1000 - cs * fa * L2 + s * fb * B2;
      const al = (x - F.x) * F.ux + (z - F.z) * F.uz, ac = (x - F.x) * F.nx + (z - F.z) * F.nz;
      const pen = Math.min(F.out - ac, n * 3 - Math.abs(al), ac + 1.5); if (pen > deep){ deep = pen; at = {al:+al.toFixed(1), ac:+ac.toFixed(1)}; } } }
  helmOff(); WX_FORCE = null; const ex = b.pos.x * 1000 - F.x, ez = b.pos.y * 1000 - F.z;
  return {out:+F.out.toFixed(1), deep:+deep.toFixed(1), at, end:[+(ex * F.ux + ez * F.uz).toFixed(1), +(ex * F.nx + ez * F.nz).toFixed(1)], hits:(b.hits || []).slice(-3)}; }"""


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await (await b.new_context(viewport={'width': 900, 'height': 700})).new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg, GAME_TUT + '#notut,no3d')
        for name, la, lo in PLACES:
            await pg.evaluate(LOAD, [la, lo])
            r = await pg.evaluate(DECKS, [la, lo])
            check(r['quays'] > 0 and r['water'] > 0 and r['miss'] == 0, f'{name}: the quays built out to the harbours\' boats are obstacles where they stand over the water', r)
            if name == 'Vannvåg':
                h = await pg.evaluate(HAND)
                check(not h.get('none') and h['deep'] <= 0.5, 'Vannvåg: by hand into the built-out quay she stops at its front, not on it (bow and shoulders at most 0.5 m in over it)', h)
        check(not errs, 'no page errors', errs[:2])
        await b.close()
asyncio.run(main())
