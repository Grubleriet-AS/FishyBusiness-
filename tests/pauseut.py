"""Pause (⏸) on the route while she backs off the quay, and ▶ again (tilbakemelding #1968, 28.12.2026).

The way out from the berth (berthPath: astern off the quay, the turn, out to the harbour point) was only laid at cast off. Paused on it,
the route went on from there straight to its next point, by the quay or through it: a plastsjark struck the pier at Ramberg at 2.5 knots,
and at other plants a floating dock at 4.7 or the quay, or stood against it until the hands took her («stuck»), and at some ▶ was refused
(the leg from there crossed the quay's land). Now the way out goes on from where she stopped on it (core/16b-dyn.js dynAuto, DYN.dep),
and the engine holds her there meanwhile.

For each place, from the north to the south: a route drawn from the plant's quay, paused 6 m out on the way from the berth, ▶ after a good
game minute, paused and started once more, and out. She must be 300 m off within eight game minutes with no knock and none of the last
ways out, and never leap on the way (over 6 m in a quarter of a second). Then the same with «Stopp» in place of ⏸, and a route
sailed after she has been moved off the way out while she lay paused: from where she is, not back to the old way.
Last, she has drifted 3 m along the way out while she lay paused, ahead or behind: the way made in 1.5 and 6 game seconds after ▶ is what
her speed gives and the 3 m at most (the drift was laid on again in every step of the model, and she shot off at some 14 m/s; Codex on
PR #1123), and after 30 game seconds she is on the line again.
Needs the whole coast in the build (tools/map/release.py, tools/map/game.py, node build.mjs). LITE. Prints OK or FEIL per check."""
import asyncio, json
from _env import boot
from driftsplan2test import D2
from playwright.async_api import async_playwright

ok = lambda c: 'OK  ' if c else 'FEIL'
# [the plant, the way the route goes (twelfths of a turn from north), «pause», «stop», «moved», «ahead» or «behind»]
RUNS = [['mF827', 5, 'pause'], ['mTF14', 0, 'pause'], ['mF433', None, 'pause'], ['mT82', 1, 'pause'], ['mN1113', 4, 'pause'], ['mH81', 0, 'pause'], ['mTF14', 0, 'stop'], ['mTF14', 0, 'moved'],
        ['mTF14', 0, 'ahead'], ['mTF14', 0, 'behind'], ['mH81', 0, 'ahead'], ['mH81', 0, 'behind']]
RUN = r"""async ([port, dir0, how]) => { const b = S.boat; if (!portById(port)) return {none:true};
  D2.reset(6); const home = D2.boat('plastsjark', 2, true, port), Q = portById(home), R = {n:Q.name}; await mapNeed(Q.p, 6);
  let W = null;
  for (const dir of dir0 == null ? [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11] : [dir0]) for (const r of [0.7, 1.2, 2, 3]){ if (W) break;
    const g = {x:Q.p.x + Math.sin(dir * Math.PI / 6) * r, y:Q.p.y - Math.cos(dir * Math.PI / 6) * r}; if (isLand(g) || depthF(g) <= 8) continue;
    S.draft = exitWps(Q, g).map(q => ({x:q.x, y:q.y, port:null, fish:0, auto:'out'})).concat([{x:g.x, y:g.y, port:null, fish:0}]); if (estimate().bad < 0) W = S.draft; }
  if (!W) return {...R, err:'no route'};
  DYN.on = true; DYN.line = null; b.dyn = null; b.hits = []; acc = 0; DYN.handsK = {}; R.leap = 0;
  doAct({dataset:{act:'start', ruok:'1', hzok:'1'}, disabled:false});
  const run = async (until, max) => { const T0 = S.t; let k = 0; while (S.t - T0 < max && !until()){
    if (!simAreaReady()){ await mapNeed(b.pos, 4); await new Promise(r => setTimeout(r, 20)); continue; }
    const p = b.pos, live = b.status === 'sailing'; dynTick(0.25); if (live && b.status === 'sailing') R.leap = Math.max(R.leap, dist(p, b.pos) * 1000);
    acc += 0.25 * simRate() / 60; lastWall = Date.now(); while (acc >= 1){ step(); acc -= 1; }
    if (S.plan && S.plan.replan) await new Promise(r => setTimeout(r, 40)); else if (++k % 400 === 0) await new Promise(r => setTimeout(r, 0)); } return +(S.t - T0).toFixed(1); };
  await run(() => DYN.line && DYN.line.dep && DYN.line.s >= 6, 20); if (!DYN.line || !DYN.line.dep) return {...R, err:'no way out', st:b.status};
  const stop = async () => { if (how === 'stop') doAct({dataset:{act:'stop'}, disabled:false}); else routePause(); await run(() => b.status === 'idle', 3); await run(() => false, 1.2); };
  await stop(); R.still = [b.status, S.draft.length];
  if (how === 'moved'){ const T = DYN.line, bp = T.dep.bp, q = dynLineAt(T, T.sOut), a = {x:q[0] / 1000 + bp.face.nx * 0.03, y:q[1] / 1000 + bp.face.nz * 0.03}; b.pos = a; b.dyn = null; S.plan = {wps:S.draft.map(w => ({...w})), idx:0, speed:BOAT.vcruise, returning:false, unsafe:[]}; b.status = 'sailing'; await run(() => DYN.line && DYN.line.plan === S.plan, 3); R.fresh = !DYN.line.dep; R.off = Math.round(dist(b.pos, a) * 1000); S.plan = null; S.draft = []; return R; }
  if (how === 'ahead' || how === 'behind'){ const T0 = DYN.line, s0 = DYN.dep.s, sg = how === 'ahead' ? 1 : -1, p0 = dynLineAt(T0, s0), q = dynLineAt(T0, s0 + 3 * sg); R.s0 = +s0.toFixed(1); R.back = +T0.back.toFixed(1);
    b.pos = {x:b.pos.x + (q[0] - p0[0]) / 1000, y:b.pos.y + (q[1] - p0[1]) / 1000}; b.dyn = null; S.plan = {wps:S.draft.map(w => ({...w})), idx:0, speed:BOAT.vcruise, returning:false, unsafe:[]}; b.status = 'sailing';
    const a = {...b.pos}, T = () => DYN.line; let way = 0, g = 0, p = b.pos; R.along = [];
    for (let n = 1; n <= 20; n++){ dynTick(0.25); g += 0.25 * simRate(); way += dist(p, b.pos) * 1000; p = b.pos; if (n === 1 || n === 4) R.along.push({g, way:+way.toFixed(1), off:+(dist(a, b.pos) * 1000).toFixed(1), ds:+(T().s - s0).toFixed(1), max:+(0.8 * g + 3).toFixed(1), u:+Math.abs(b.dyn.u).toFixed(2)}); }
    const e = dynLineAt(T(), T().s); R.dep = !!T().dep; R.left = +Math.hypot(e[0] - b.pos.x * 1000, e[1] - b.pos.y * 1000).toFixed(2); S.plan = null; S.draft = []; return R; }
  routePlay(); R.play = b.status; { let n = 0; await run(() => ++n > 4, 5); } await stop(); routePlay();
  R.min = await run(() => dist(b.pos, Q.p) > 0.3 || b.status === 'aground' || !S.plan, 25);
  R.end = [b.status, Math.round(dist(b.pos, Q.p) * 1000)]; R.hits = b.hits.map(h => [h.k, h.kn]); R.leap = +R.leap.toFixed(1);
  R.last = Object.keys(DYN.handsK).filter(k => ['stuck', 'held', 'knock'].includes(k)); S.plan = null; S.draft = []; return R; }"""

async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']); errs = []
        pg = await br.new_page(viewport={'width': 1100, 'height': 800}); pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        await boot(pg); await pg.evaluate(D2)
        for port, d, how in RUNS:
            try: r = await asyncio.wait_for(pg.evaluate(RUN, [port, d, how]), 120)
            except Exception as e: r = {'err': str(e)[:300]}
            tag = '%s (%s), %s: ' % (r.get('n'), port, how)
            if r.get('none'): print('FEIL the whole coast is not in the build: no', port); continue
            if how == 'moved': print(ok(not r.get('err') and r.get('fresh') and r['off'] <= 5), tag + 'moved off the way out, she goes on from where she is', json.dumps(r, ensure_ascii=False)); continue
            if how in ('ahead', 'behind'):
                good = not r.get('err') and r.get('dep') and r['s0'] + 0.8 * 6 < r['back'] + 14 and r['left'] < 0.5 and all(q['way'] <= q['max'] + 0.3 and abs(q['ds'] - 0.8 * q['g']) < 0.3 for q in r['along'])
                print(ok(good), tag + 'drifted 3 m along the way out, she goes on at her own speed and is on the line again after 30 game seconds', json.dumps(r, ensure_ascii=False)); continue
            print(ok(not r.get('err') and r['still'][0] == 'idle' and r['play'] == 'sailing' and r['end'][1] >= 300 and r['min'] <= 8), tag + 'out from the quay within eight game minutes', json.dumps(r, ensure_ascii=False))
            print(ok(not r.get('err') and not r['hits'] and not r['last'] and r['leap'] <= 6), tag + 'no knock, none of the last ways out, no leap', json.dumps({k: r.get(k) for k in ('hits', 'last', 'leap')}))
        print(ok(not errs), 'sidefeil', errs[:3]); await br.close()

if __name__ == '__main__': asyncio.run(main())
