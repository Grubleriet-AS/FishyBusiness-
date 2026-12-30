# «Stopp» by the shore (discord:97, 30.12.2026): a route that runs into land, and the player taps «Stopp». Before, the easing off was a
# little route of its own over the same ground: Autonav went looking for a way round it («Går videre» after «Stopp»), she went up to the
# shore again, and every further tap did nothing as long as she was easing off. In open water the first tap still eases her off gently.
# At eight places by the shore round the home harbour, with the boat model's ticks and the minute steps. Without 3D (LITE).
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
          const stop = () => doAct({dataset:{act:'stop'}, disabled:false}), at = (q, h, m) => ({x:q.x + Math.sin(h) * m / 1000, y:q.y - Math.cos(h) * m / 1000});
          const wet = q => { try { return !isLand(q) && depthF(q) > 6; } catch (e){ return false; } };
          const ticks = n => { for (let k = 0; k < n && b.status === 'sailing'; k++) dynTick(1 / boatRate()); };
          const put = (q, h, w) => { b.status = 'idle'; b.port = null; b.anch = null; b.pos = {...q}; b.heading = h; b.v = 0; b.dyn = null; b.hits = []; DYN.line = null; S.draft = []; S.energy = 100; b.fuel = BOAT.fuelCap;
            S.plan = {wps:[{x:w.x, y:w.y, port:null, fish:0, leia:true}], idx:0, speed:6, returning:false, depAt:null, unsafe:[false], from:{...q}}; b.status = 'sailing'; };
          const said = n => S.log.slice(n).map(e => e.no || '').filter(s => /Går videre|finner en vei rundt/.test(s)).length;
          // the shores: 12 to 27 m of water ahead, and ground for the game's own check (nearer than the 30 m she eases off over at the least), then land, and water again on the other side
          const shores = []; for (let n = 0; n < 60000 && shores.length < 8; n++){ const a = n * 2.399963, q = {x:P.x + Math.cos(a) * 5 * Math.sqrt((n % 997) / 997), y:P.y + Math.sin(a) * 5 * Math.sqrt((n % 997) / 997)}, h = (n * 0.7548) % 6.283;
            if (!wet(q) || shores.some(s => dist(s.q, q) < 0.4)) continue; let d = 0; for (let m = 6; m <= 27 && !d; m += 3) if (isLand(at(q, h, m))) d = m; if (d < 12 || !groundCheck(q, at(q, h, 30))) continue;
            let w = null; for (let m = d + 40; m < 1200 && !w; m += 40) if (wet(at(q, h, m)) && wet(at(q, h, m + 60))) w = at(q, h, m + 60); if (w) shores.push({q, h, w, d}); }
          // 1. under way straight for the shore: «Stopp» while it is right ahead; ten game minutes more, and no going on
          const A = []; for (const s of shores){ put(s.q, s.h, s.w); if (S.plan) S.plan.replan = null; const n = S.log.length; stop(); const st = b.status, p0 = {...b.pos};
            for (let i = 0; i < 10 && b.status === 'sailing'; i++){ ticks(60); if (b.status === 'sailing') step(); await new Promise(f => setTimeout(f, 40)); } A.push([st, said(n), Math.round(dist(p0, b.pos) * 1000), S.draft.length]); }
          // 2. she lies still while Autonav looks for a way round, and «Stopp» is tapped then
          const B = []; for (const s of shores){ put(s.q, s.h, s.w); for (let i = 0; i < 3 && S.plan && !S.plan.replan; i++) step(); const w = !!(S.plan && S.plan.replan), n = S.log.length; stop(); const st = b.status;
            await new Promise(f => setTimeout(f, 300)); B.push([w, st, b.status, said(n), !!S.plan]); }
          // 3. open water: the first tap eases her off, the second stops her where she is, and the rest of the route is kept
          let sea = null; for (let n = 0; n < 5000 && !sea; n++){ const a = n * 2.399963, q = {x:P.x + Math.cos(a) * n / 700, y:P.y + Math.sin(a) * n / 700}; try { if (coastDist(q) > 0.5 && wet(q) && !groundCheck(q, at(q, a, 900))) sea = {q, h:a, w:at(q, a, 900)}; } catch (e){} }
          put(sea.q, sea.h, sea.w); ticks(40); stop(); const C = {first:[b.status, !!(S.plan && S.plan.halt)], draft:S.draft.length}; ticks(2); stop(); C.second = [b.status, !!S.plan]; C.kept = S.draft.length;
          S.plan = null; S.draft = []; b.status = 'idle'; return {n:shores.length, A, B, C}; }""")
        print(ok(r['n'] == 8), 'eight places by the shore', r['n'])
        print(ok(all(a[0] == 'idle' and a[1] == 0 and a[2] == 0 and a[3] == 1 for a in r['A'])), '«Stopp» with the shore right ahead: she stops there, never looks for a way round it, and the route is kept [status, «videre», m, draft]', r['A'])
        print(ok(any(x[0] for x in r['B']) and all(x[1] == x[2] == 'idle' and x[3] == 0 and not x[4] for x in r['B'] if x[0])), '«Stopp» while a way round is being found: she lies still and stays so [waiting, status, status after, «videre», plan]', r['B'])
        print(ok(r['C']['first'] == ['sailing', True] and r['C']['draft'] == 1), 'open water: the first tap eases her off', r['C'])
        print(ok(r['C']['second'] == ['idle', False] and r['C']['kept'] == 1), 'open water: a second tap stops her where she is, the route kept', r['C'])
        print(json.dumps(errs))
        await b.close()
asyncio.run(main())
