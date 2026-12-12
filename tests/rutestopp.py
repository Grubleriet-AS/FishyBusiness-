# The rest of your own route becomes the draft again when you stop her under way or stop the fishing at one of its places
# (ui/08-actions.js routeRest, routeKeep; 07.12.2026, a player's wish: to add a place to a route already going). Before, the stop threw
# the route away. Without 3D (LITE). The plan's own trips and a way back leave no draft.
import asyncio, json
from playwright.async_api import async_playwright
from _env import boot
ok = lambda c: 'OK  ' if c else 'FEIL'

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        pg = await (await b.new_context(viewport={'width': 1100, 'height': 800})).new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg)
        r = await pg.evaluate(r"""async () => { TAB.held = true; S.tut = 0; S.settings.autoOn = false; const b = S.boat, P = portById(S.home || HOME0).p; await mapNeed(P, 12);
          // three places in open water in a row off the home harbour, 0.8 km apart, and she lies still 0.8 km before the first
          const sea = q => { try { return !isLand(q) && depthF(q) > 15 && coastDist(q) > 0.3; } catch (e){ return false; } };
          let line = null; for (let a = 0; a < 24 && !line; a++) for (let r0 = 1.5; r0 < 6 && !line; r0 += 0.5){ const u = {x:Math.sin(a * 0.26), y:-Math.cos(a * 0.26)}, pts = [0, 1, 2, 3, 4].map(k => ({x:P.x + u.x * (r0 + k * 0.8), y:P.y + u.y * (r0 + k * 0.8)})); if (pts.every(sea)) line = pts; }
          if (!line) return {err:'no open water'};
          const R = {}, wp = (q, fish) => ({x:q.x, y:q.y, port:null, fish:fish || 0});
          const put = () => { b.status = 'idle'; b.port = null; b.anch = null; b.pos = {...line[0]}; b.v = 0; S.plan = null; S.draft = []; S.energy = 100; b.fuel = BOAT.fuelCap; b.gear = true; };
          const go = () => doAct({dataset:{act:'start', ruok:'1', hzok:'1'}, disabled:false});
          const act = a => doAct({dataset:{act:a}, disabled:false});
          const same = (A, B) => A.length === B.length && A.every((w, i) => Math.abs(w.x - B[i].x) < 1e-6 && Math.abs(w.y - B[i].y) < 1e-6);
          // 1. under way to the first of three: «Stopp» keeps all three as the draft
          put(); S.draft = [wp(line[1]), wp(line[2]), wp(line[3])]; S.draftSpeed = 6; go(); R.started = [b.status, S.plan && S.plan.wps.length, S.draft.length];
          for (let i = 0; i < 2; i++) step(); R.under = b.status; const log0 = S.log.length;
          act('stop'); R.easing = !!(S.plan && S.plan.halt); if (R.easing){ routePause(); R.pause = [S.draft.length, b.status]; }   // (⏸ while she eases off leaves the rest where it is)
          for (let i = 0; i < 6 && b.status === 'sailing'; i++) step();
          R.stop = {st:b.status, plan:!!S.plan, n:S.draft.length, same:same(S.draft, [line[1], line[2], line[3]]), said:S.log.slice(log0).some(e => /Resten av ruta/.test(e.no || ''))};
          // a place more at the end, and off again: the plan is the draft with the new place
          S.draft.push(wp(line[4])); go(); R.again = [b.status, S.plan && S.plan.wps.length, S.plan && same(S.plan.wps.slice(-1), [line[4]]), S.draft.length];
          // 2. fishing at the first place of three (two hours): «Stopp fisket» keeps the two still ahead
          put(); b.pos = {...line[1]}; S.plan = {wps:[wp(line[1], 2), wp(line[2]), wp(line[3])], idx:1, speed:6, full:false, returning:false, unsafe:[]}; b.status = 'fishing'; b.fishUntil = S.t + 120;
          act('stopfish'); R.fish = {st:b.status, plan:!!S.plan, n:S.draft.length, same:same(S.draft, [line[2], line[3]])};
          // 3. the plan's own trip and a way back: nothing kept
          put(); S.plan = {wps:[wp(line[1]), wp(line[2])], idx:0, speed:6, returning:false, ops:true, unsafe:[]}; b.status = 'sailing'; b.v = 5; act('stop'); for (let i = 0; i < 6 && b.status === 'sailing'; i++) step(); R.ops = S.draft.length;
          put(); S.plan = {wps:[wp(line[1]), wp(line[2])], idx:0, speed:6, returning:true, unsafe:[]}; b.status = 'sailing'; b.v = 5; act('stop'); for (let i = 0; i < 6 && b.status === 'sailing'; i++) step(); R.back = S.draft.length;
          // 4. a draft already there is never written over
          put(); S.draft = [wp(line[4])]; S.plan = {wps:[wp(line[1]), wp(line[2])], idx:0, speed:6, returning:false, unsafe:[]}; b.status = 'sailing'; b.v = 5; act('stop'); R.own = [S.draft.length, same(S.draft, [line[4]])];
          // 5. a place with fishing hours 40 m ahead, nearer than she needs to stop: it is kept, not counted as passed
          put(); { const u = {x:(line[1].x - line[0].x) / 0.8, y:(line[1].y - line[0].y) / 0.8}, near = {x:line[0].x + u.x * 0.04, y:line[0].y + u.y * 0.04};
            S.plan = {wps:[wp(near, 2), wp(line[2])], idx:0, speed:6, full:false, returning:false, unsafe:[]}; b.status = 'sailing'; b.v = 6; b.heading = Math.atan2(u.x, -u.y);
            act('stop'); R.near = [S.draft.length, S.draft[0] && S.draft[0].fish]; }
          // 6. (Discord 12.12.2026: «endre seilasplanen mens vi fisker») fishing at the first place of three: «Endre ruta» makes the two ahead the
          // draft while she fishes on; a point more can be put on the chart; «Kast loss» waits; when the hours are up she lies still with the draft
          put(); b.pos = {...line[1]}; S.plan = {wps:[wp(line[1], 2), wp(line[2]), wp(line[3])], idx:1, speed:6, full:false, returning:false, unsafe:[]}; b.status = 'fishing'; b.fishUntil = S.t + 120;
          renderPanel(); R.btn = !!document.querySelector('[data-act=planedit]'); act('planedit');
          R.edit = {st:b.status, plan:!!S.plan, n:S.draft.length, can:canEditDraft(), until:b.fishUntil - S.t};
          addWaypoint({x:line[4].x, y:line[4].y}); R.added = S.draft.length; renderPanel(); { const st = document.querySelector('[data-act=start]'); R.startOff = !!st && st.disabled; }
          b.fishUntil = S.t; endFishing('done'); R.after = {st:b.status, n:S.draft.length};
          // fishing on the route's last place (the usual case: out to the ground and fish there): «Endre ruta» is there too, and the route for after can be drawn
          put(); b.pos = {...line[2]}; S.plan = {wps:[wp(line[1]), wp(line[2], 2)], idx:2, speed:6, full:false, returning:false, unsafe:[]}; b.status = 'fishing'; b.fishUntil = S.t + 120;
          renderPanel(); R.lastBtn = !!document.querySelector('[data-act=planedit]'); act('planedit'); addWaypoint({x:line[4].x, y:line[4].y}); R.last = [b.status, !!S.plan, S.draft.length, b.fishUntil - S.t];
          // with no plan at all she fishes and the route for after can be drawn
          put(); b.status = 'fishing'; b.fishUntil = S.t + 60; addWaypoint({x:line[2].x, y:line[2].y}); R.free = [S.draft.length, canEditDraft()];
          S.plan = null; S.draft = []; b.status = 'idle'; return R; }""")
        if r.get('err'): print('FEIL', r)
        else:
            print(ok(r['started'] == ['sailing', 3, 0] and r['under'] == 'sailing'), 'she is under way on a route of three places, the draft empty', r['started'], r['under'])
            print(ok(r['stop']['st'] == 'idle' and not r['stop']['plan'] and r['stop']['n'] == 3 and r['stop']['same'] and r['stop']['said']), '«Stopp» under way: she lies still, and the three places still ahead are the draft again, said in the log', r['stop'])
            print(ok(r['again'][0] == 'sailing' and r['again'][1] == 4 and r['again'][2] and r['again'][3] == 0), 'a place more at the end and «Kast loss»: she goes on with all four', r['again'])
            print(ok(r['fish']['st'] == 'idle' and not r['fish']['plan'] and r['fish']['n'] == 2 and r['fish']['same']), '«Stopp fisket» at the first place: the two still ahead are the draft', r['fish'])
            print(ok(r['ops'] == 0 and r['back'] == 0), 'the plan\'s own trip and a way back leave no draft', [r['ops'], r['back']])
            print(ok(r['own'] == [1, True]), 'a draft already there is not written over', r['own'])
            print(ok(not r['easing'] or r['pause'] == [3, 'idle']), 'pause while she eases off after «Stopp» leaves the rest in the draft', [r['easing'], r.get('pause')])
            print(ok(r['near'] == [2, 2]), 'a place with fishing hours nearer than she needs to stop is kept in the draft', r['near'])
            print(ok(r['btn'] and r['edit']['st'] == 'fishing' and not r['edit']['plan'] and r['edit']['n'] == 2 and r['edit']['can'] and r['edit']['until'] == 120), '«Endre ruta» while she fishes: the two places ahead are the draft, she fishes on with the same hours', [r['btn'], r['edit']])
            print(ok(r['added'] == 3 and r['startOff'] and r['after'] == {'st': 'idle', 'n': 3}), 'a point more on the chart while she fishes, «Kast loss» waits, and after the fishing she lies still with all three', [r['added'], r['startOff'], r['after']])
            print(ok(r['free'] == [1, True]), 'fishing with no route: the route for after can be drawn', r['free'])
            print(ok(r['lastBtn'] and r['last'] == ['fishing', False, 1, 120]), 'fishing on the route\'s last place: «Endre ruta» is there, and a point for after can be put on the chart', [r['lastBtn'], r['last']])
        print(json.dumps(errs))
        await b.close()
asyncio.run(main())
