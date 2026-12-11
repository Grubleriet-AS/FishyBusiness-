"""The quay the game builds out over the shore for the coast's own boats is solid to the player's boat too (tilbakemelding #1076,
11.12.2026: a sjark lay up on the quay's edge in the 3D view in a harbour of Nord-Troms, 70.05 N 19.92 E). Where the harbour's boat lies
at a coast face with a fish plant behind it (07-harbours.js quayReal, face.mod), the 3D view draws a concrete quay from the shore out to
her (view3d drawDocks quayMod, face.out m out from the face). The simulation saw only the fine coast there, so the player's hull could
go into that deck. Here: the harbour by Vannvåg in Karlsøy (the place of the report), its boat moored at the face with the quay built out;
a point on the quay's deck a metre inside its front is inside an obstacle of the dynamics (11b-obstacles.js fixNear, 16b-dyn.js
dynInside), and the player's sjark steered by hand into the quay at a few knots stops at its front, not on its deck. Needs the whole
coast (tools/map/release.py, game.py, KYST_VEC=1). Prints OK or FEIL."""
import os, sys, asyncio, json
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
from _env import GAME, boot
from playwright.async_api import async_playwright


def check(ok, what, extra=''):
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + json.dumps(extra)) if extra != '' else ''))


URL = GAME if 'no3d' in GAME else GAME + ',no3d'

# the harbour at the report's place, its boats moored (moorHarbour), and the first with a quay the game builds out over the shore
SETUP = """async () => {
  const c = {x:937.109, y:270.934}; await mapNeed(c, MAPD.simR); const b = S.boat; b.status = 'idle'; b.port = null; b.pos = {x:c.x + 0.05, y:c.y + 0.05}; b.v = 0; S.plan = null;
  vecWant(c.x - 1, c.y - 1, c.x + 1, c.y + 1); let h = null;
  for (let i = 0; i < 150 && !h; i++){ try { for (const t of vecTilesIn(c.x * 1000 - 600, c.y * 1000 - 600, c.x * 1000 + 600, c.y * 1000 + 600)) for (const g of t.npc || []) if (dist(g, c) < 0.1) h = g; } catch (e){} if (!h) await new Promise(r => setTimeout(r, 200)); }
  if (!h) return {err:'no harbour'};
  for (let i = 0; i < 100 && h.moorVer !== MOOR.ver; i++){ try { MOOR.ver = VEC.ver * 1000 + COAST.built; moorHarbour(h); } catch (e){} if (h.moorVer !== MOOR.ver) await new Promise(r => setTimeout(r, 200)); }
  const q = h.boats.find(o => o.moored && o.moored.face && o.moored.face.mod && o.moored.face.out > 0.3);
  if (!q) return {err:'no built-out quay', boats:h.boats.map(o => o.moored && o.moored.face)};
  const f = q.moored.face; window._kq = {f, L:q.L};
  // a metre inside the quay's front, and 2 m along from her middle
  const X = f.x + f.nx * (f.out - 1) + f.ux * 2, Z = f.z + f.nz * (f.out - 1) + f.uz * 2, I = dynInside(dynObsNear(X, Z, 30), X, Z);
  return {out:+f.out.toFixed(2), kind:f.kind, L:q.L, water:!isLand({x:X / 1000, y:Z / 1000}), inside:I ? {d:+I.d.toFixed(2), k:I.k} : null};
}"""

# the player's sjark 30 m out from the quay's front, bow to it, steered by hand at about a third of the throttle for 14 s (game time),
# then astern; how far in past the front any of her seven hull points went (m, along the face's normal; 0 = at the front)
HELM = """async () => {
  const {f} = window._kq, b = S.boat; b.type = 'sjark'; applyVessel(); b.status = 'idle'; b.port = null; b.drv = null; b.dyn = null; b.v = 0;
  b.pos = {x:(f.x + f.nx * (f.out + 30)) / 1000, y:(f.z + f.nz * (f.out + 30)) / 1000}; b.heading = Math.atan2(-f.nx, f.nz);
  S.settings.manual = true; helmTake(); S.helm.thr = 0.35; S.helm.rud = 0;
  const P = dynCal(b.type).P; let deep = -99, minOff = 99;
  const meas = () => { const d = b.dyn; if (!d) return; const c = Math.cos(d.psi), sn = Math.sin(d.psi);
    for (const [fx, fy] of DYN_HULL){ const xc = fx * P.L, yc = fy * P.B, X = d.X + xc * sn + yc * c, Z = d.Y - (xc * c - yc * sn), off = (X - f.x) * f.nx + (Z - f.z) * f.nz, al = (X - f.x) * f.ux + (Z - f.z) * f.uz;
      if (Math.abs(al) < f.hl) deep = Math.max(deep, f.out - off); }
    minOff = Math.min(minOff, (d.X - f.x) * f.nx + (d.Y - f.z) * f.nz); };
  for (let i = 0; i < 70; i++){ helmStep(0.2); meas(); }
  S.helm.thr = -0.3; for (let i = 0; i < 20; i++){ helmStep(0.2); meas(); }
  helmOff(); return {deep:+deep.toFixed(2), minOff:+minOff.toFixed(1), out:+f.out.toFixed(2), hits:(b.hits || []).slice(-3)};
}"""


async def main():
    if not os.path.exists(os.path.join(ROOT, 'tools', 'map', 'out', 'game', 'manifest.json')):
        check(False, 'hele kysten i tools/map/out/game (python3 tools/map/release.py og game.py)'); return
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        pg = await br.new_page(viewport={'width': 1100, 'height': 700}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg, URL)
        await pg.evaluate("() => { SIMREADY = false; }")
        s = await pg.evaluate(SETUP)
        if s.get('err'):
            check(False, 'havna ved Vannvåg med en kai bygd ut over fjæra for båten sin', s)
        else:
            check(s['water'] and s['out'] > 0.3, 'havna ved Vannvåg: båten ligger ved en kai spillet bygger ut over fjæra (simuleringen har vann der)', s)
            check(s['inside'] is not None and s['inside']['k'] == 'kai', 'et punkt på kaidekket en meter innenfor fronten er inne i en hindring for båten', s)
            await pg.evaluate("() => { SIMREADY = true; }")
            h = await pg.evaluate(HELM)
            check(h['deep'] < 0.5, 'sjarken styrt for hånd inn mot kaia stopper ved fronten, ikke oppe på kaidekket', h)
        check(errs == [], 'sidefeil', errs)
        await br.close()


asyncio.run(main())
