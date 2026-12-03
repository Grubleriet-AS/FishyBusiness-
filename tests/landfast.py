"""A boat at sea with her middle a few metres on land (tilbakemelding #497, Myre in Øksnes, 03.12.2026; ui/03b-route.js draftWay): a
blow against the floating dock by the shore north of the plant left her there, and Autonav's search, which starts in no cell on land,
said «Fant ingen rute dit» to every tap, so she could not leave (players have no hand on the helm).
1. Two points 2-5 m inside the shore by the floating dock's root are land, as the game counts it.
2. From each, the chart plotter's way (draftWay, as a tap gives it) to open water 250 m out is found, and its first point is water
   within 60 m of her.
3. Sailed with the boat model from there, she comes off the land and reaches the end of the route.
4. From the water beside the dock the way is as before (no step off the land), and from 150 m inland there is still no way.
Needs the whole coast in the build (python3 tools/map/release.py, python3 tools/map/game.py, node build.mjs).
Prints OK or FEIL per check."""
from _env import GAME, boot
import asyncio, json
from playwright.async_api import async_playwright


def check(ok, what, extra=''):
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + json.dumps(extra, ensure_ascii=False)) if extra != '' else ''))


GOAL = [752.80, 405.40]
LOAD = """(async () => { const c = {x:752.61, y:405.52}, b = S.boat; b.status = 'idle'; b.port = null; b.pos = {...c};
  if (!mapSimAt(c)) return {err:'no detail at Myre: the build has Senja only'};
  await mapNeed(c, 3); return {ok:true}; })()"""
TRY = """(async (A) => { const b = S.boat; PHONE.show(false); S.tut = 0; b.type = 'trebat'; applyVessel(); b.fuel = BOAT.fuelCap; b.dmg = null; b.agSnap = null;
  S.plan = null; DYN.line = null; b.dyn = null; b.status = 'idle'; b.port = null; b.v = 0; b.berth = null; b.anch = null;
  b.pos = {x:A.p[0], y:A.p[1]}; b.heading = 0.8; S.trail = [{x:b.pos.x, y:b.pos.y, port:null}];
  const land0 = isLand(b.pos), goal = {x:A.g[0], y:A.g[1]};
  const res = await draftWay({x:b.pos.x, y:b.pos.y}, goal, null, null, false, null, null);
  if (res.why) return {land0, why:res.why[0]};
  const w0 = res.wps[0], first = {m:Math.round(dist(b.pos, w0) * 1000), land:isLand(w0)}, off = res.st && res.st.offLand;
  if (!A.sail) return {land0, first, off, n:res.wps.length};
  const wps = res.wps.map(q => ({x:q.x, y:q.y, port:null, fish:0, leia:true}));
  S.plan = {wps, idx:0, speed:BOAT.vcruise, full:false, returning:false, unsafe:wps.map(() => false), from:{x:b.pos.x, y:b.pos.y}}; depart();
  DYN.on = true; TAB.held = true; let acc = 0, offAt = null; const p0 = {...b.pos};
  for (let k = 0; k < 2400 && S.plan; k++){ dynTick(0.25); acc += 0.25 * simRate() / 60; while (acc >= 1){ step(); acc -= 1; }
    if (offAt == null && !isLand(b.pos)) offAt = k; if (k % 200 === 0) await new Promise(r => setTimeout(r, 0)); }
  return {land0, first, off, n:res.wps.length, offAt, end:Math.round(dist(b.pos, goal) * 1000), plan:!!S.plan, st:b.status, landNow:isLand(b.pos), moved:Math.round(dist(p0, b.pos) * 1000)}; })"""


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--use-gl=swiftshader'])
        pg = await br.new_page(viewport={'width': 1280, 'height': 800})
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg)
        await pg.wait_for_function("SIMREADY", timeout=60000)
        L = await pg.evaluate(LOAD)
        if L.get('err'):
            check(False, 'hele kysten i bygget', L); return
        for name, pt in (('2 m inn', [752.578, 405.504]), ('ved roten av flytebrygga', [752.582, 405.512])):
            r = await pg.evaluate(TRY, {'p': pt, 'g': GOAL, 'sail': True})
            print(name, json.dumps(r, ensure_ascii=False))
            check(r.get('land0') is True, '1. %s: midten av båten er på land' % name, r.get('land0'))
            ok2 = not r.get('why') and r.get('first') and not r['first']['land'] and r['first']['m'] <= 60
            check(ok2, '2. %s: Autonav finner vei ut til åpent vann, første punkt i vann innen 60 m' % name, r.get('why') or r.get('first'))
            ok3 = ok2 and r.get('offAt') is not None and not r.get('plan') and r.get('end', 1e9) < 30 and not r.get('landNow') and r.get('st') == 'idle'
            check(ok3, '3. %s: hun kommer av land og fram til enden av ruta' % name, {k: r.get(k) for k in ('offAt', 'end', 'plan', 'st', 'landNow', 'moved')})
        r = await pg.evaluate(TRY, {'p': [752.600, 405.494], 'g': GOAL, 'sail': False})
        check(not r.get('why') and not r.get('land0') and not r.get('off'), '4a. fra vannet ved brygga er veien som før (ikke noe steg av land)', r)
        r = await pg.evaluate(TRY, {'p': [752.460, 405.520], 'g': GOAL, 'sail': False})
        check(r.get('land0') is True and bool(r.get('why')), '4b. 150 m inne på land er det fortsatt ingen vei', r)
        check(not errs, 'sidefeil', errs)
        await br.close()

asyncio.run(main())
