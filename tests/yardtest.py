"""The yard's ship lift (08.10.2026, tools/harbour/verft.py y, view3d.js liftStep/drawYardLift): at a yard (UNITS v 'y', the big unit UNIT_Y) a boat
with a job on the hull or a repair (the slip) is raised out of the water on the platform in front of the main berth and let down when the work is
done. For each size of boat the smallest platform that holds her is taken (skiff 14 m, coastal boats 26 m, the 45-50 m vessels 56 m, the trawler and
the pelagic seiner 90 m). Checked: the platform and cables are in the model, the class and the scale for each boat, the stroke up and down (k), the
hull's height on the lift (keel on the blocks, the deck flush with the quay's), that she lies still and her lines are not drawn, and that the
biggest boat in the game (the pelagic seiner) is lifted. Pictures: yard_<type>_up.png (and _mid). Then the small yards (steg 326, U.vs): the slip (look v) and the boat hoist
(look w), with a skiff and the 21 m boat: with a job she goes out from the quay with her hull clear of it, turns her bow to the land, comes up on
the cradle or in the slings to where the work is done, inside the block's opening and clear of the houses, and is back at her berth in time.
Prints OK or FEIL per check."""
from _env import GAME, boot, models
import asyncio, json
from playwright.async_api import async_playwright

ok = lambda c: 'OK  ' if c else 'FEIL'


PATH = """async ([id, ty]) => { const b = S.boat, D = G3._debug, U = UNITS[id], wait = ms => new Promise(r => setTimeout(r, ms)); b.type = ty; applyVessel(); S.jobs = []; b.status = 'port'; b.port = id; b.berth = 'main'; b.shift = null;
  const bp = berthPose(id, ty, 'main'), A = D.unitModel(U.v).A, G = D.GEO ? D.GEO(ty) : null, V = VESSELS[ty], L = V.len, B = V.beam; b.pos = {x:bp.x, y:bp.y}; D.lift.k = 0; D.lift.id = null; await wait(2500);
  const c = D.cam; c.helm = false; c.dist = Math.max(26, L * 1.8); c.pitch = 0.3; const at = () => { const f = [Math.sin(D.bv.head), -Math.cos(D.bv.head)], q = unitL(U, D.bv.x, D.bv.z); return {k:+D.lift.k.toFixed(3), x:+q[0].toFixed(2), z:+q[1].toFixed(2), n:+(f[0] * U.n[0] + f[1] * U.n[1]).toFixed(3), u:+(f[0] * U.u[0] + f[1] * U.u[1]).toFixed(3), y:+D.bv.y.toFixed(2), off:+D.lift.off.toFixed(2), pitch:+D.bv.pitch.toFixed(3)}; };
  const start = at(); S.jobs = [{kind:'hull', h:6, until:S.t + 360, no:'Slipp', en:'Slip'}]; await wait(2500); const k1 = D.lift.k, way = [];
  for (const k of [0.06, 0.12, 0.18, 0.24, 0.3, 0.36, 0.42, 0.55, 0.65, 0.8]){ D.lift.k = k; await wait(700); way.push(at()); }
  // (in drawn frames, not in seconds: here a frame can take two, and she looked at rest because none was drawn, 30.12.2026)
  const frames = n => new Promise(r => { const f = () => n-- > 0 ? requestAnimationFrame(f) : r(); f(); });
  D.lift.k = 1; await wait(1000); await frames(4); let still = 0; for (let i = 0; i < 20 && still < 1; i++){ const p = D.bv.pitch, r = D.bv.roll; await frames(4); still = Math.max(Math.abs(D.bv.pitch - p), Math.abs(D.bv.roll - r)) < 0.0003 ? 1 : 0; }
  const up = at(), R = []; for (let i = 0; i < 12; i++){ R.push([D.bv.pitch, D.bv.roll]); await frames(1); } const rock = Math.max(...[0, 1].map(j => Math.max(...R.map(q => q[j])) - Math.min(...R.map(q => q[j])))); return {start, k1, way, up, rock:+rock.toFixed(4), L, B, A:A.slipp || A.loft, draft:V.draft}; }"""


async def small(pg, q, look, ty):
    r = await pg.evaluate(PATH, [q['id'], ty]); A, L, B, up = r['A'], r['L'], r['B'], r['up']; nm = q['name'] + ', ' + ty
    print(ok(abs(r['start']['n']) < 0.05 and r['start']['off'] == 0), nm + ': along the quay, in the water', r['start'])
    print(ok(0 < r['k1'] < 0.3), nm + ': a job on the hull starts it', r['k1'])
    # her corners on the way out and round: never over the quay's edge while she is outside the opening (half a metre for the hull's round)
    over = []
    for w in r['way']:
        for a in (-1, 1):
            for c in (-1, 1):
                z = w['z'] + a * L * 0.46 * w['n'] + c * B * 0.42 * w['u']; x = w['x'] + a * L * 0.46 * w['u'] - c * B * 0.42 * w['n']
                if z < -0.3 and abs(x - A['x']) > (A['half'] if look == 'w' else 4.6): over.append([w['k'], round(x, 1), round(z, 1)])
    print(ok(not over), nm + ': clear of the quay on the way', over[:4])
    print(ok(abs(up['x'] - A['x']) < 0.4 and up['n'] < -0.99 and up['z'] + L / 2 < 0.8 and up['off'] > 1), nm + ': up on land with her bow in, in the middle of the opening', up)
    print(ok(r['rock'] < 0.0015), nm + ': she stands still up there, no sea rocks her', r['rock'])
    if look == 'v': print(ok(0.09 < up['pitch'] < 0.15), nm + ': she lies as the slip does, the bow up', up['pitch'])
    else: print(ok(abs(up['pitch']) < 0.02 and abs(up['y'] - r['draft'] - A['keel']) < 0.35), nm + ': level in the slings, her keel over the quay\'s edge', [up['y'], r['draft'], A['keel']])
    await pg.screenshot(path='yard_%s_%s_up.png' % (look, ty), timeout=120000)
    # six minutes of the game before the work is done she is let down; done: along the quay again
    await pg.evaluate("S.jobs = [{kind:'hull', h:6, until:S.t + 4, no:'Slipp', en:'Slip'}]"); await pg.wait_for_timeout(3000); k = await pg.evaluate("G3._debug.lift.k")
    print(ok(k < 1), nm + ': let down before the work is done, so she is at her berth when it is', k)
    await pg.evaluate("S.jobs = []; G3._debug.lift.k = 0.001"); await pg.wait_for_timeout(2500)
    e = await pg.evaluate("({k:G3._debug.lift.k, off:G3._debug.lift.off, at:G3._debug.lift.at})"); print(ok(e['k'] == 0 and e['off'] == 0 and e['at'] is None), nm + ': back at the berth', e)


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        pg = await b.new_page(viewport={'width': 960, 'height': 600}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg, GAME + '#notut'); await models(pg, 'autoliner', 'snokrabbe', 'bunntral', 'pelagisk')
        await pg.wait_for_function("G3.isActive()", timeout=90000); await pg.wait_for_timeout(1500)
        pick = await pg.evaluate("""(() => { for (const q of PORTS) if (q.sted === 'verft' && q.coastal && q.p.y > 300 && q.p.y < 520 && UNITS[q.id] && UNITS[q.id].y) return {id:q.id, name:q.name}; return null; })()""")
        print(json.dumps(pick, ensure_ascii=False))
        print(ok(pick), 'a yard along the coast with the big unit')
        # to the yard: the packs round it, the boat at the main berth, the clock still
        await pg.evaluate("""(async id => { const q = portById(id); await mapNeed(q.p, 2); S.tut = 0; S.t = Math.round((Date.UTC(2027, 5, 12, 11) - EPOCH) / 6e4); S.mult = 0.00001; S.jobs = [];
          const b = S.boat; b.status = 'port'; b.port = id; b.berth = 'main'; b.plan = null; S.plan = null; })""", pick['id'])
        out = {}
        # the model: the four platforms, the cable, the winch row (the near model comes when the boat is there: view3d/07-harbour-unit.js byggNear; the yard's own copy of the look, in its colours, holds it: unitBody)
        try: await pg.wait_for_function("id => BYGGFLATE.mottak(id).lifts > 0", arg=pick['id'], timeout=200000)
        except Exception as e: print('the near model never came', str(e)[:80])
        m = await pg.evaluate("""(id => { const M = G3._debug.unitModel('y'); const L = M && M.A.lift; return {has:!!M, lifts:BYGGFLATE.mottak(id).lifts, cable:!!(M && M.cable), classes:L ? L.classes.map(c => [c.len, c.wid]) : null, winch:L ? L.winch.length : 0,
          solids:M ? M.A.solids.length : 0, bunker:M ? !!M.A.pump : false, berths:M ? M.A.berths : null, bottom:M ? M.A.face.bottom : null}; })""", pick['id'])
        print(json.dumps(m))
        print(ok(m['has'] and m['lifts'] == 4 and m['cable'] and m['winch'] >= 12 and m['bunker'] and m['berths']['main']['len'] == 90), 'the yard model has four platforms, the cable, a row of winch houses and the diesel pump', m)
        for ty, cls in (('skiff', 0), ('snekke', 0), ('kyst15', 1), ('kyst21', 1), ('autoliner', 2), ('snokrabbe', 2), ('bunntral', 3), ('pelagisk', 3)):
            # (the sizes: 14 x 6.4, 26 x 9.6, 56 x 14, 90 x 21; she needs her length + 3 m and her beam + 1.2 m)
            r = await pg.evaluate("""async ([id, ty]) => { const b = S.boat; b.type = ty; applyVessel(); S.jobs = []; b.status = 'port'; b.port = id; b.berth = 'main';
              const bp = berthPose(id, ty, 'main'); b.pos = {x:bp.x, y:bp.y}; const D = G3._debug; D.lift.k = 0; D.lift.id = null;
              const c = D.cam; c.helm = false; c.dist = Math.max(30, VESSELS[ty].len * 1.6); c.pitch = 0.2; c.yaw = 0.6; await new Promise(r => setTimeout(r, 2500));
              return {ty, ci:D.lift.ci, sx:+D.lift.sx.toFixed(2), sz:+D.lift.sz.toFixed(2), k:D.lift.k, off:D.lift.off, U:D.lift.U && D.lift.U.id, y0:D.bv.y, len:VESSELS[ty].len, beam:VESSELS[ty].beam, draft:VESSELS[ty].draft}; }""", [pick['id'], ty])
            out[ty] = r
            print(json.dumps(r))
            print(ok(r['ci'] == cls and r['U'] == pick['id'] and r['k'] == 0 and r['off'] == 0 and 0.4 <= r['sx'] <= 1.25 and 0.4 <= r['sz'] <= 1.3), '%s: platform %d, scale %.2f x %.2f, in the water' % (ty, r['ci'], r['sx'], r['sz']))
        # the stroke, with the pelagic seiner: a job on the hull -> the platform rises (k grows), she is lifted out of the water, lies still, her lines go; the job done -> down again
        await pg.evaluate("""(() => { const b = S.boat; b.type = 'pelagisk'; applyVessel(); const bp = berthPose(b.port, 'pelagisk', 'main'); b.pos = {x:bp.x, y:bp.y}; G3._debug.lift.k = 0; })()""")
        await pg.wait_for_timeout(1500)
        y0 = await pg.evaluate("G3._debug.bv.y")
        await pg.evaluate("S.jobs = [{kind:'hull', h:3, until:S.t + 180, no:'Slipp', en:'Slip'}]")
        await pg.wait_for_timeout(3500)
        k1 = await pg.evaluate("G3._debug.lift.k")
        await pg.evaluate("G3._debug.lift.k = 0.8"); await pg.wait_for_timeout(5000)
        mid = await pg.evaluate("({k:G3._debug.lift.k, off:G3._debug.lift.off, y:G3._debug.bv.y, yP:G3._debug.lift.yP})")
        await pg.screenshot(path='yard_pelagisk_mid.png', timeout=120000)
        await pg.evaluate("G3._debug.lift.k = 1"); await pg.wait_for_timeout(5000)
        up = await pg.evaluate("""(() => { const D = G3._debug, M = D.unitModel('y'), L = M.A.lift, V = VESSELS.pelagisk; return {k:D.lift.k, off:D.lift.off, y:D.bv.y, yP:D.lift.yP, deck:L.deck, block:L.block, draft:V.draft, tide:env_tide(), pitch:D.bv.pitch, roll:D.bv.roll}; })()""".replace("env_tide()", "0"))
        await pg.screenshot(path='yard_pelagisk_up.png', timeout=120000)
        print(json.dumps({'y0':y0, 'k1':k1, 'mid':mid, 'up':up}))
        print(ok(0 < k1 < 1), 'a job on the hull starts the stroke: the platform rises, k grows', k1)
        print(ok(mid['off'] > 0.5 and mid['y'] > y0 + 0.5 and mid['yP'] < up['deck']), 'half way up the platform has her keel and lifts her out of the water', mid)
        want = up['deck'] + up['block'] + up['draft']
        print(ok(up['k'] == 1 and abs(up['yP'] - up['deck']) < 0.05 and abs(up['y'] - want) < 0.8 and abs(up['pitch']) < 0.02 and abs(up['roll']) < 0.08), 'up: the platform\'s deck flush with the quay\'s, her keel on the blocks (the waterline %.1f m over the sea), she lies still' % want, up)
        await pg.evaluate("S.jobs = []"); await pg.wait_for_timeout(3500)
        k2 = await pg.evaluate("G3._debug.lift.k")
        print(ok(k2 < 1), 'the job done: the platform is let down again', k2)
        # a small boat on the smallest platform, in the picture too
        await pg.evaluate("""(() => { const b = S.boat; b.type = 'kyst15'; applyVessel(); const bp = berthPose(b.port, 'kyst15', 'main'); b.pos = {x:bp.x, y:bp.y}; S.jobs = [{kind:'repair', h:3, until:S.t + 180, no:'Reparasjon', en:'Repair'}]; G3._debug.lift.k = 1; G3._debug.cam.dist = 40; })()""")
        await pg.wait_for_timeout(5000)
        sm = await pg.evaluate("({k:G3._debug.lift.k, off:G3._debug.lift.off, ci:G3._debug.lift.ci, y:G3._debug.bv.y})")
        await pg.screenshot(path='yard_kyst15_up.png', timeout=120000)
        print(ok(sm['k'] == 1 and sm['off'] > 2 and sm['ci'] == 1), 'a repair lifts the coastal boat on the 26 m platform', sm)
        # away from the yard the lift is gone: the boat is under way
        await pg.evaluate("S.boat.status = 'sailing'; S.boat.port = null"); await pg.wait_for_timeout(1200)
        gone = await pg.evaluate("({k:G3._debug.lift.k, off:G3._debug.lift.off, U:G3._debug.lift.U})")
        print(ok(gone['k'] == 0 and gone['off'] == 0 and gone['U'] is None), 'under way she is not on the lift', gone)
        for look in ('v', 'w'):
            q = await pg.evaluate("""(async look => { const L = PORTS.filter(q => q.coastal && UNITS[q.id] && UNITS[q.id].v === look && q.p.y > 300 && q.p.y < 560), q = L[0]; if (!q) return null; await mapNeed(q.p, 2);
              const b = S.boat; S.jobs = []; b.status = 'port'; b.port = q.id; b.berth = 'main'; return {id:q.id, name:q.name, n:L.length}; })""", look)
            print(ok(q), 'a small yard along the coast with the ' + ('slip' if look == 'v' else 'boat hoist'), q)
            for ty in ('skiff', 'kyst21'): await small(pg, q, look, ty)
        print(ok(not errs), 'no page errors', errs[:3])
        await b.close()

asyncio.run(main())
