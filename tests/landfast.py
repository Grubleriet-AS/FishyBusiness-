"""A boat at sea with her middle a few metres on land (tilbakemelding #497, Myre in Øksnes, 07.12.2026): a knock against a floating
dock by the shore left her there, Autonav's search starts in no cell on land, so every tap said «Fant ingen rute dit», and players have
no hand on the helm. Now the tap pulls her off into the nearest water within 60 m (core/05-vessels.js refloatSpot, unstuck with that
spot; ui/03b-route.js leiaTo), and the route goes from there (Magnus 08.12.2026, «B: refloat to water»).
The checks go the way a player goes: a tap in the chart (leiaTo) and «Kast loss» in the route panel, not the search alone.
1. A spot 3 m up on the shore by the home harbour on Senja (found from the harbour, so it needs no whole coast) is land.
2. A tap in the chart: she is pulled into water within 60 m, a route lies, and «Kast loss» is not greyed (estimate().bad).
3. «Kast loss»: she sails the route to its end.
4. In the water by the shore a tap moves her not; far inland (land 80 m all round) nothing is moved (no route, as before); with a route running,
   refloatSpot gives nothing (unstuck would end the route).
5. With the whole coast in the build, the same at Myre, the place of the report (two spots by the floating dock's root).
Prints OK or FEIL per check."""
from _env import GAME, boot
import asyncio, json
from playwright.async_api import async_playwright


def check(ok, what, extra=''):
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + json.dumps(extra, ensure_ascii=False)) if extra != '' else ''), flush=True)


# from the home harbour's point, along 24 rays: the first land, and a spot 3 m inside it with water within 60 m; the water 250 m back
# along the ray as the goal
FIND = """(() => { const H = portById(HOME0), c = H.p, S2 = [];
  for (let i = 0; i < 24; i++){ const a = i * Math.PI / 12, ux = Math.sin(a), uy = -Math.cos(a);
    for (let d = 0.05; d < 1.5; d += 0.002){ const q = {x:c.x + ux * d, y:c.y + uy * d}; let land = false; try { land = isLand(q); } catch (e){ break; }
      if (!land) continue; const p = {x:q.x + ux * 0.003, y:q.y + uy * 0.003}, g = {x:q.x - ux * 0.25, y:q.y - uy * 0.25}, w = {x:q.x - ux * 0.012, y:q.y - uy * 0.012};
      let ok = false; try { ok = isLand(p) && !isLand(g) && !isLand(w) && depthF(g) > 3; } catch (e){}
      // (inland: the first point along the ray with land all round it for 80 m, so no water is within reach of the 60 m pull)
      const dry = z => { for (let r = 0.004; r <= 0.08; r += 0.008) for (let j = 0; j < 24; j++){ const e = j * Math.PI / 12; try { if (!isLand({x:z.x + Math.sin(e) * r, y:z.y - Math.cos(e) * r})) return false; } catch (er){ return false; } } return true; };
      let inl = null; if (ok) for (let k = 0.1; k < 1.2 && !inl; k += 0.01){ const z = {x:q.x + ux * k, y:q.y + uy * k}; if (dry(z)) inl = [z.x, z.y]; }
      if (ok) S2.push({p:[p.x, p.y], g:[g.x, g.y], w:[w.x, w.y], in:inl, a:i}); break; } }
  return S2.sort((u, v) => (v.in ? 1 : 0) - (u.in ? 1 : 0)); })()"""
SET = """((A) => { const b = S.boat; PHONE.show(false); S.tut = 0; b.fuel = BOAT.fuelCap; b.dmg = null; b.agSnap = null; S.unstuckAt = 0;
  S.plan = null; S.draft = []; DYN.line = null; b.dyn = null; b.status = 'idle'; b.port = null; b.v = 0; b.berth = null; b.anch = null;
  b.pos = {x:A[0], y:A[1]}; b.heading = 0.8; S.trail = [{x:b.pos.x, y:b.pos.y, port:null}]; return isLand(b.pos); })"""
TAP = """(async (G) => { const b = S.boat, p0 = {...b.pos}; await leiaTo({x:G[0], y:G[1]}); setTab('route'); panelDirty = true; renderPanel();
  const bt = document.querySelector('[data-act="start"]'), e = S.draft.length ? estimate() : null;
  return {moved:Math.round(dist(p0, b.pos) * 1000), land:isLand(b.pos), n:S.draft.length, bad:e ? e.bad : null, can:!!bt && !bt.disabled, st:b.status}; })"""
SAIL = """(async (G) => { const b = S.boat, goal = {x:G[0], y:G[1]}; document.querySelector('[data-act="start"]').click();
  DYN.on = true; TAB.held = true; let acc = 0;
  for (let k = 0; k < 2400 && S.plan; k++){ dynTick(0.25); acc += 0.25 * simRate() / 60; while (acc >= 1){ step(); acc -= 1; } if (k % 200 === 0) await new Promise(r => setTimeout(r, 0)); }
  const end = S.trail.length ? S.trail[S.trail.length - 1] : b.pos;
  return {plan:!!S.plan, st:b.status, land:isLand(b.pos), end:Math.round(dist(b.pos, goal) * 1000), port:b.port || null}; })"""


async def spot(pg, name, p, g):
    land = await pg.evaluate(SET, p)
    check(land is True, '1. %s: midten av båten er på land' % name, p)
    t = await pg.evaluate(TAP, g)
    check(not t['land'] and 0 < t['moved'] <= 60 and t['n'] > 0 and t['bad'] == -1 and t['can'],
          '2. %s: et trykk i kartet drar henne ut i vann innen 60 m, ruta ligger og «Kast loss» er ikke grå' % name, t)
    if t['can']:
        s = await pg.evaluate(SAIL, g)
        check(not s['plan'] and not s['land'] and (s['end'] < 40 or s['port']), '3. %s: «Kast loss», og hun seiler ruta til enden' % name, s)


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--use-gl=swiftshader'])
        pg = await br.new_page(viewport={'width': 1280, 'height': 800})
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg)
        await pg.wait_for_function("SIMREADY", timeout=60000)
        F = await pg.evaluate(FIND)
        check(len(F) > 0, '0. en strand ved hjemmehavna der båten kan bli liggende 3 m inne på land', len(F))
        if F:
            f = F[0]
            await spot(pg, 'Senja', f['p'], f['g'])
            await pg.evaluate(SET, f['w']); t = await pg.evaluate(TAP, f['g'])
            check(t['moved'] == 0 and t['n'] > 0, '4a. i vannet ved stranda flytter trykket henne ikke', t)
            if f['in']:
                land = await pg.evaluate(SET, f['in']); t = await pg.evaluate(TAP, f['g'])
                check(land is True and t['moved'] == 0 and t['n'] == 0, '4b. langt inne på land (land 80 m rundt) flyttes ingenting, og det er ingen rute', t)
            else:
                check(False, '4b. fant et sted langt inne på land å prøve fra', f)
            await pg.evaluate(SET, f['p'])
            r = await pg.evaluate("(() => { S.plan = {wps:[{x:S.boat.pos.x + 0.3, y:S.boat.pos.y}], idx:0}; const q = refloatSpot(); S.plan = null; return q; })()")
            check(r is None, '4c. med en rute i gang gir refloatSpot ingenting', r)
        myre = await pg.evaluate("(async () => { const c = {x:752.61, y:405.52}; if (!mapSimAt(c)) return false; await mapNeed(c, 3); return true; })()")
        if myre:
            for name, pt in (('Myre 2 m inn', [752.578, 405.504]), ('Myre ved roten av flytebrygga', [752.582, 405.512])):
                await spot(pg, name, pt, [752.80, 405.40])
        else:
            print('(Myre: bygget har bare Senja, punkt 5 er ikke prøvd)')
        check(not errs, 'ingen sidefeil', errs[:3])
        await br.close()

asyncio.run(main())
