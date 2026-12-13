"""Out of a plant's basin and round its own quay with the game closed (tilbakemelding #1187, 13.12.2026). At Engenes (mTF14, Troms) the
plant's quay faces south, and the way to the grounds to the north-east goes straight over it. The harbour is deep, so it has no lane out
(approachPath is empty) and Autonav's way is the leg itself; the minute step (groundCheck) sees the quay as ground 20-30 m ahead, the
search for a way round gives the same leg, and with the game closed (no manoeuvring model, so no hands) she lay still at the quay for
good: a plan's boat that had landed there never went out again. The same on the way in from the north.
A: from the quay at Engenes on the route to the north-east, played closed: she gets clear of the quay, never on the plant's quay or on
land. B: in from 1 km north of the quay to the plant: she moors there. C: out at every other place of the coast (plants, shops, yards)
whose quay lies between the berth and the water behind it (the route straight over the quay): she gets clear. Without 3D (LITE). Prints OK or FEIL per check."""
import asyncio, json
from playwright.async_api import async_playwright
from _env import boot

ok = lambda c: 'OK  ' if c else 'FEIL'

# the minute step as the time away plays it (no manoeuvring model), with the boat's track checked each minute (land as the step reads it:
# in a harbour its own land, isLandHarbour, not the fill the berth's point may lie on)
RUN = r"""async ([pid, mode, tx, ty, mins]) => {
  TAB.held = true; DYN.on = false; WX_FORCE = {w:3, d:180}; S.tut = 0;
  const P = portById(pid), b = S.boat; await mapNeed(P.p, 3);
  S.plan = null; S.draft = []; S.jobs = []; b.land = null; b.landQ = null; b.landWait = null; b.anch = null; b.hove = null; b.fuel = BOAT.fuelCap; b.v = 0; b.shift = null; b.fueling = null; b.after = null;
  const tgt = {x:tx, y:ty};
  if (mode === 'out'){ b.status = 'port'; b.port = pid; b.berth = 'main'; b.pos = {...P.p};
    S.plan = {wps:[{x:tgt.x, y:tgt.y, port:null, fish:0}], idx:0, speed:BOAT.vcruise, full:false, returning:false, unsafe:[false], from:{...b.pos}}; depart(); }
  else { b.status = 'idle'; b.port = null; b.pos = {...tgt};
    S.plan = {wps:[{x:P.p.x, y:P.p.y, port:pid, fish:0}], idx:0, speed:BOAT.vcruise, full:false, returning:false, unsafe:[false], from:{...b.pos}}; b.status = 'sailing'; }
  const q0 = {...b.pos}; let onQuay = 0, onLand = 0, far = 0, st = [];
  for (let i = 0; i < mins; i++){ DYN.on = false; step(); if (!SAIL_RP.wait) await new Promise(r => setTimeout(r, 0)); else for (let k = 0; k < 200 && SAIL_RP.wait; k++) await new Promise(r => setTimeout(r, 10));
    if (b.status !== 'port'){ if (onUnitGround(b.pos)) onQuay++; if (inHarbour(b.pos) ? isLandHarbour(b.pos) : isLand(b.pos)) onLand++; }
    far = Math.max(far, dist(b.pos, q0)); if (!st.length || st[st.length - 1] !== b.status) st.push(b.status); }
  return {pid, name:P.name, far:+(far * 1000).toFixed(0), end:b.status, port:b.port, onQuay, onLand, st:st.slice(0, 8), log:S.log.slice(-3).map(e => (e.no || '').slice(0, 90))}; }"""

# the plants of the map whose quay lies between the berth and the water behind it: from the berth to a point 400 m behind the quay the
# leg is on the plant's own ground, the point behind is open water, and Autonav's way from the berth there is the leg itself
SCAN = r"""async () => { const out = [];
  for (const P of PORTS){ const U = UNITA.find(U => U.id === P.id); if (!U || P.rorbu) continue;
    try { await mapNeed(P.p, 1.5); const g = ugeo(U), w = unitW(U, 0, -g.B - 400), t = {x:w[0] / 1000, y:w[1] / 1000};
      if (isLand(t) || depthF(t) < 6) continue; const gp = groundCheck(P.p, t); if (!gp || !onUnitGround(gp)) continue;
      const r = await leiaRoute(P.p, t, P.id, null); if (!r || r.why || !r.wps || r.wps.length !== 1) continue;
      out.push({id:P.id, name:P.name, tx:t.x, ty:t.y}); } catch (e){} }
  return out; }"""

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        pg = await (await b.new_context(viewport={'width': 1100, 'height': 800})).new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg)
        await pg.evaluate("() => { S.boat.type = 'hurtigsjark'; applyVessel(); lifeDay = () => {}; lifeInjury = () => {}; }")
        # A: out from Engenes to the north-east, the first point of the plan's way to its grounds
        r = await pg.evaluate(RUN, ['mTF14', 'out', 846.86, 395.073, 60])
        print('A:', json.dumps(r, ensure_ascii=False))
        print(ok(r['far'] > 1000), 'A out from the quay at Engenes to the north-east, closed: clear of the quay within the hour', [r['far'], r['end']])
        print(ok(r['onQuay'] == 0 and r['onLand'] == 0), 'A never on the plant\'s quay or on land on the way', [r['onQuay'], r['onLand']])
        # B: in from 1 km north of the quay (behind it)
        r = await pg.evaluate(RUN, ['mTF14', 'in', 835.28, 401.48, 40])
        print('B:', json.dumps(r, ensure_ascii=False))
        print(ok(r['end'] == 'port' and r['port'] == 'mTF14' and r['onQuay'] == 0 and r['onLand'] == 0), 'B in from the north to the plant at Engenes, closed: moored, never on the quay or land', [r['end'], r['port'], r['onQuay'], r['onLand']])
        # C: the other plants with the same lie
        L = [x for x in await pg.evaluate(SCAN) if x['id'] != 'mTF14']
        print('C: plants with the quay between the berth and the water behind it:', [x['name'] for x in L])
        bad = []
        for x in L:
            r = await pg.evaluate(RUN, [x['id'], 'out', x['tx'], x['ty'], 30])
            if not (r['far'] > 350 and r['onQuay'] == 0 and r['onLand'] == 0): bad.append(r)
        print(ok(not bad), 'C out from the berth to the water behind the quay at', len(L), 'more places, closed: clear, never on a quay or land', bad[:3])
        print('sidefeil', errs[:3])
        await b.close()
asyncio.run(main())
