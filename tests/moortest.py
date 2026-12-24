from _env import GAME3D_MIN as GAME, models  # (GAME3D_MIN: the 3D scene without the parts this test does not look at, CLAUDE.md 15.11.2026)
# Mooring (B2) and the fish plants (B3): a berth alongside the quay in every harbour, coming alongside with the lines going on, and casting off before moving.
import asyncio, json
from playwright.async_api import async_playwright

ok = lambda c: 'OK  ' if c else 'FEIL'

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        pg = await b.new_page(viewport={'width':800, 'height':600})
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(GAME); await pg.wait_for_timeout(1200); await pg.click('#obGo')
        await pg.wait_for_function("G3.isActive()", timeout=90000); await pg.wait_for_timeout(1000)
        berths = await pg.evaluate("""JSON.stringify(PORTS.filter(q => !q.coastal).map(q => Object.keys(BEAM).filter(t => VESSELS[t].cls !== 'hav').map(t => { const b = berthPose(q.id, t); return b ? {ok:b.face.hl * 2 >= b.Lb + 2 && (QUAYS[q.id] || !isLand({x:b.x, y:b.y})), d:Math.round(Math.hypot(b.x - q.p.x, b.y - q.p.y) * 1000)} : null; })).flat())""")
        B = json.loads(berths)
        print(ok(all(x and x['ok'] and x['d'] < 120 for x in B)), 'every harbour has a berth for every vessel type, in the water, on a long enough face, near the harbour point (the real quays are checked against the 3D coastline in harbourtest)')
        # coming alongside at Husøy
        r = await pg.evaluate("""(()=>{ S.tut = 0; S.mult = 1;
          const q = portById('husoy'), a = portApproach(q), k = 0.06 / Math.hypot(a.x - q.p.x, a.y - q.p.y), b = S.boat;
          b.status = 'sailing'; b.port = null; b.pos = {x:q.p.x + (a.x - q.p.x) * k, y:q.p.y + (a.y - q.p.y) * k}; S.plan = null; G3.vesselChanged();
          const t0 = performance.now() / 1000; G3._debug.stepBoat(0.05, t0, 0); dock('husoy');
          const seen = []; for (let i = 0; i < 2000; i++){ G3._debug.stepBoat(0.05, t0 + i * 0.05, 0); const ph = G3._debug.MO.phase; if (seen[seen.length - 1] !== ph) seen.push(ph); }
          const bp = berthPose('husoy', 'skiff'), bv = G3._debug.bv;
          return {seen, lines:G3._debug.MO.lines, off:Math.round(Math.hypot(bv.px - bp.x * 1000, bv.pz - bp.y * 1000) * 10) / 10, head:Math.round(Math.abs(Math.atan2(Math.sin(bv.cog - bp.hd), Math.cos(bv.cog - bp.hd))) * 100) / 100}; })()""")
        print('alongside:', json.dumps(r))
        print(ok(r['seen'] == ['in', 'lines', 'moored'] and r['lines'] == 4 and r['off'] < 0.5 and r['head'] < 0.05), 'comes in, puts the four lines on and lies alongside, parallel to the quay')
        # casting off: the lines come in before the boat moves
        c = await pg.evaluate("""(()=>{ const b = S.boat; S.plan = {wps:[{x:b.pos.x, y:b.pos.y - 0.3, port:null, fish:0}], idx:0, speed:10, returning:false}; depart();
          const st0 = b.status, until = b.castUntil - S.t, R = {st0, until, st:[]};
          for (let i = 0; i < 3; i++){ step(); R.st.push(b.status); }
          return R; })()""")
        print('cast off:', json.dumps(c))
        cm = await pg.evaluate('CAST_MIN')
        print(ok(c['st0'] == 'unmooring' and c['until'] == cm and c['st'] == ['unmooring'] * (cm - 1) + ['sailing'] * (4 - cm)), 'casting off takes CAST_MIN game minutes, then she sails', cm)
        pl = json.loads(await pg.evaluate("JSON.stringify(G3._debug.PLANTS.map(P => P.id))"))
        print(ok(sorted(pl) == sorted(['husoy', 'senjahopen', 'botnhamn', 'gryllefjord', 'sommaroy', 'brensholmen', 'torsken', 'frovag'])), 'all eight fish plants are laid out in 3D (plant, silo, crane, people)')
        # the harbours further off than the 40 km round the start (south, middle and north): the quay's bollards are there and all four lines are drawn
        await models(pg, 'bunntral')
        GO = """async ([la, lo, t]) => { const b = S.boat, at = P(la, lo); S.mult = 0; b.type = t; applyVessel(); let best = null;
          for (const q of PORTS){ const bp = berthPose(q.id, t); if (!bp || !bp.face) continue; const d = dist(q.p, at); if (!best || d < best.d) best = {d, q}; }
          const q = best.q, was = Math.round(dist(q.p, b.pos)); await mapNeed(q.p, 6); S.plan = null; b.status = 'port'; b.port = q.id; b.pos = {x:q.p.x, y:q.p.y}; b.v = 0; b.berth = 'main'; S.me = null; G3.vesselChanged(); return [q.name, was]; }"""
        # the lowest water of the next 16 days, spring tide (Vadsø has the greatest range of the four): the fenders are lowered furthest then, to where a
        # coastal seiner's side has freeing ports, and one that went in through them hung over her deck
        LOW = "(() => { let b = S.t, l = 9; for (let m = 0; m < 23000; m += 10){ const h = tideH((S.t + m) / 60); if (h < l){ l = h; b = S.t + m; } } S.t = b; return +l.toFixed(2); })()"
        for la, lo, t in ((58.1, 6.8, 'sjark'), (62.47, 6.15, 'bunntral'), (70.37, 31.1, 'sjark'), (70.07, 29.75, 'ringnot38')):
            nm = await pg.evaluate(GO, [la, lo, t]); n = 0; low = await pg.evaluate(LOW) if t == 'ringnot38' else None
            for _ in range(20):
                await pg.wait_for_timeout(1000); m = await pg.evaluate("(() => { const M = G3._debug.MO; return {n:M.drawn, f:(M.fp || []).map(q => [+Math.abs(q[0]).toFixed(1), +q[1].toFixed(1)]), beam:VESSELS[S.boat.type].beam, fuel:!!portById(S.boat.port).fuel, pump:G3._debug.BUNKERS.some(B => B.id === S.boat.port)}; })()"); n = m['n']
                if n == 4: break
            print(ok(n == 4), 'moored at', nm[0], nm[1], 'km from the last harbour:', n, 'of four lines drawn')
            print(ok(m['pump'] or not m['fuel']), 'the pump there is found (hose, meter and whoever holds the nozzle); fuel sold there:', m['fuel'])
            if t == 'bunntral': print(ok(len(m['f']) == 3 and max(f[1] for f in m['f']) < 3.2), "the trawler's fenders hang at the quay's edge and not up under her rail", m['f'])
            # (the two after ones: her side is straight there, the first is where the bow narrows)
            if t == 'ringnot38': print(ok(low < -0.8 and len(m['f']) == 3 and min(f[0] for f in m['f'][1:]) > m['beam'] / 2 - 0.3), 'at low water', low, "the seiner's fenders are outside her side and not in on her deck", m['f'], m['beam'])
        print('errors:', errs[:4]); await b.close()
asyncio.run(main())
