"""Redskapsdag (B1 of docs/planer/balanse-redskap.md, 20.12.2026): a played week with each gear, by the game's own Driftsplan 3.
For each run the boat lies in a harbour with her crew and gear, the plan is made from a ring and the gear only (plan3New, plan3Make),
switched on, and the minutes are played as catchUp plays them (driftsplan2test's harness D2: a fixed date, a seeded Math.random, the loop
held, no 3D). What comes out is what the plan itself counts and what the game sends as «plan_day» for every day (the same record the
players' days are read from in the events table): kilos caught and landed, kroner, the crew's shares, the costs, the minutes by state.
  rig      juksa | line | garn | teiner (the cod net 180 mm, the haddock line with herring, the crab pots with mackerel)
  place    near: the first legal spot 5-10 km from the harbour (a beginner); best: the ring where the gear takes most within an hour's sailing (20 km at
           most), read with plan3Truth on a 3 km grid (one who knows the grounds)
  stock    own: the boat's own catch fishes the cells down, as in the game; none: nothing is taken from the stock;
           others: as own, with the other players' takes laid in: what a player who logs in is handed (world_get's formula over three
           days) first, and their take every game hour after (--andre <file>: {port: [[cell, kg at login, kg a game hour]]}, read from
           the catches table)
  line     ny (as built) | gammel (q and hauling time as before 19.12.2026) | fangst (only the catch doubled) | tid (only the time halved);
           on the boats with two places at the hauler the old second man's share (0.3) is in the build from main only: use KYST_DIST for those
A measurement, run by hand; not in run.py. Needs the whole coast in the build. The same run gives the same week (the numbers start anew when the plan is
switched on, and every run has a page of its own), so a week before a change and after it can be laid side by side: tests/redskapsdag_par.py.
  python3 tests/redskapsdag.py '<json list of runs>|@file.json' [--andre file.json] [--ut name]     each run {boat, port, rig, month, seed, days, place, stock, line, jigAdd, crew}
  -> one JSON line a run on stdout, all in tests/out/<name>.json (redskapsdag.json)
"""
import asyncio, json, os, sys, time
from playwright.async_api import async_playwright
from _env import OUT, boot
from driftsplan2test import D2
JS = r"""async ([c, others]) => {
  const nameOf = x => typeof x.name === 'string' ? x.name : x.name.no, V = VESSELS[c.boat], R = {c};
  const pt = PORTS.find(x => x.mottak && x.p && nameOf(x).toLowerCase().startsWith(c.port.toLowerCase())); if (!pt) return {c, err:'no port'};
  D2.reset(c.seed || 1); S.t = D2.T0 + Math.round((Date.UTC(2028, (c.month || 3) - 1, 6, 3, 0) - Date.UTC(2028, 2, 6, 3, 0)) / 6e4);
  S.home = pt.id; D2.boat(c.boat, c.crew == null ? (V.crewMax || 0) : c.crew, c.me !== false, pt.id); await mapNeed(pt.p, 26);
  S.cash = 5e6; S.equip.jukse = c.jig === 0 ? 0 : Math.min(V.jukseMax || 0, c.jig == null ? 99 : c.jig);
  const M = V.gearMax || {}, kind = RIGS[c.rig].kind;
  if (kind === 'line') D2.gear('line', c.n || M.stamp); if (kind === 'garn') D2.gear('garn', c.n || M.garn); if (kind === 'teine') D2.gear('teine', c.n || M.teine);
  // (the bait for the week is aboard, as one who buys it himself has it: round the clock the plan buys none, planDay's «!watch», and what is
  // used is counted and priced after)
  // (agn:'plan': no stock aboard, the plan buys what it needs, as the players' boats do; the control after the fix of 20.12.2026)
  const stock = c.agn !== 'plan';
  if (kind === 'line'){ const L = S.pgear.lines.hyse; L.bt = {sild:L.n}; S.pgear.bait = stock ? {sild:L.n * 5 * 30} : {}; S.pgear.baitPref = 'sild'; }
  if (kind === 'teine'){ S.pgear.bait = stock ? {makrell:(c.n || M.teine) * GPRICE.potBait * 30} : {}; S.pgear.baitPref = 'makrell'; }
  const baitKg = () => Object.values(S.pgear.bait || {}).reduce((a, v) => a + v, 0), bait0 = baitKg(), baitKr = kind === 'line' ? BAITS.sild.kr : kind === 'teine' ? BAITS.makrell.kr : 0;
  // the line as it was, or with one of the two changes of 19.12.2026 only
  const G0 = {q:GEAR.line.q, haul:GEAR.line.haul, trekk:DRP2.work.trekk.line};
  if (c.line === 'gammel' || c.line === 'tid') GEAR.line.q = 0.045;
  if (c.line === 'gammel' || c.line === 'fangst'){ GEAR.line.haul = 25 / 700; DRP2.work.trekk.line = 20 / 60; }   // (the plan's own pace is in hours a tub)
  // the stock: nothing taken, or the others' takes laid in first
  const take0 = takeStock; if (c.stock === 'none') takeStock = () => {};
  if (c.stock === 'others' && others){ for (const [k, kg] of others) if (kg) wshTake(k, kg); R.othersN = others.length; }   // what a player who logs in is handed (world_get's cells)
  const ev = [], ev0 = hooks.onPlanEv; hooks.onPlanEv = (k, d) => { if (k === 'plan_day') ev.push(JSON.parse(JSON.stringify(d))); };
  const life0 = [lifeDay, lifeInjury]; lifeDay = () => {}; lifeInjury = () => {};
  try {
    const pick = kind === 'line' ? {lk:'hyse', bait:'sild'} : kind === 'teine' ? {bait:'makrell'} : kind ? {} : {tackle:'mark'}; if (kind && c.jigAdd) pick.jigAdd = true;   // («juksa ved siden av»)
    const mk = C => { const o = S.ops = plan3New(C, c.rig, pick); return new Promise(res => plan3Make(o, err => res(err || null))); };
    let C = D2.spots(1, 5, 10, pt.p)[0] || D2.spots(1, 10, 30, pt.p)[0]; if (!C) return {c, err:'no spot'};   // (a boat over 15 m has farther to where she may fish)
    let err = await mk(C);
    if (c.place === 'best'){ const H = S.t / 60, o = S.ops, take = plan3Take(o, H), band = plan3Band(plan3GearKey(c.rig)); let best = null;
      const R0 = Math.min(20, (V.vcruise || 8) * 1.852) / 3;   // (within an hour's sailing, 20 km at most)
      for (let gy = -7; gy <= 7; gy++) for (let gx = -7; gx <= 7; gx++){ if (gx * gx + gy * gy > R0 * R0) continue; const p = {x:pt.p.x + gx * 3, y:pt.p.y + gy * 3};
        try { if (isLand(p)) continue; const d = depthF(p); if (band && (d < band[0] || d > band[1])) continue; if (ruBlockMsg({p, len:BOAT.len, gear:kind || 'juksa', sp:null, hand:false})) continue;
          const v = plan3Truth(p, H, take); if (!best || v > best.v) best = {p, v, d}; } catch (e){} }
      if (best){ const e2 = await mk(best.p); if (e2){ R.bestErr = e2; err = await mk(C); } else { err = null; C = best.p; R.best = {v:best.v, d:Math.round(best.d), km:+dist(best.p, pt.p).toFixed(1)}; } } }
    if (err) return Object.assign(R, {err});
    const o = S.ops, cash0 = S.cash, cost0 = S.stats.costs, rev0 = S.stats.revenue, fuel0 = S.boat.fuel, Y0 = Object.assign({}, bookYear()), s0 = (S.sales || []).length;
    R.made = {r:o.ring.r, km:+dist(C, pt.p).toFixed(1), places:o.places.map(q => [q.k, q.n || 0, Math.round(depthF(q))]), M:o.M, jig:o.jig, rhythm:o.rhythm};
    // (a week that can be played again, 21.12.2026: the numbers start anew here and the search's own seed is the run's. Before, the seed was
    // set at D2.reset and the search's drawn in plan3New, with mapNeed and plan3Make awaited in between: the page's own frames draw from the
    // seeded numbers too while those wait, so the same run set its nets at 86 m one time and 104 m the next, 3 780 to 4 840 kg a week)
    D2.seed(c.seed || 1); o.sokSeed = 7919 * (c.seed || 1);
    plan2Start(o); const L = await D2.run((c.days || 7) * 1440, c.mode || 'open', 'x', i => { if (c.stock === 'others' && others && i % 60 === 0) for (const [k,, r] of others) if (r) wshTake(k, r);   // and what they take every game hour after
      if (c.dbg && c.dbg.includes(i)){ const r = o.run || {}; (R.dbg = R.dbg || []).push({i, t:D2.when(S.t), en:Math.round(S.energy), rest:S.rest ? S.rest.w : null, sleep:!!S.sleep, anch:!!S.boat.anch, wno:r.wait ? String(r.wait.no || '').slice(0, 70) : null, steps:r.day ? r.day.steps.map(s => s.k + (s.port ? '@' + s.port : '')) : null, ri:r.i, wait:r.wait && r.wait.k, here:plan2Here(o), M:o.M, home:o.home, st:S.boat.status, port:S.boat.port, berth:S.boat.berth, bk:berthKind(S.boat), hold:Math.round(holdTotal()), open:mottakOpen(S.t / 60), plan:S.plan ? {k:S.plan.opsK, wps:S.plan.wps.length} : null}); } });
    if (o.dag) plan2DayEv(o, o.dag);
    const sum = L.stats.sum, m = {}; for (const d of ev) for (const k in d.min) m[k] = (m[k] || 0) + d.min[k];
    R.sum = {trips:sum.trips, kg:Math.round(sum.kg), kr:Math.round(sum.kr), lott:Math.round(sum.lott), cost:Math.round(sum.cost), conf:Math.round(sum.conf || 0), sp:Object.fromEntries(Object.entries(sum.sp || {}).map(([k, v]) => [k, Math.round(v.kg != null ? v.kg : v)]))};
    R.book = {cash:Math.round(S.cash - cash0), costs:Math.round(S.stats.costs - cost0), rev:Math.round(S.stats.revenue - rev0)};
    const Y1 = bookYear(), acct = {}; for (const k in Y1){ const v = Math.round(Y1[k] - (Y0[k] || 0)); if (v) acct[k] = v; } R.acct = acct;
    R.bait = {kg:Math.round(Math.max(0, bait0 - baitKg())), kr:Math.round(Math.max(0, bait0 - baitKg()) * baitKr)};   // (on top of what the plan bought, acct.agn)
    R.hold = BOAT.holdCap; R.crew = (S.crew || []).length; R.land = (S.sales || []).slice(s0).map(x => Math.round(x.kg || 0));
    R.days = ev.map(d => ({d:d.d, kg:Math.round(d.kg), kr:Math.round(d.kr), caught:Math.round(d.caught), out:d.out, trips:d.trips}));
    R.min = m; R.fin = L.fin; R.ops = {on:L.ops.on, stop:L.ops.stop && L.ops.stop.k, wait:L.ops.wait && L.ops.wait.k};
    R.gear = L.gearLog.length ? {n:L.gearLog.length, kg:Math.round(L.gearLog.reduce((a, e) => a + (e.kg || 0), 0)), units:L.gearLog.reduce((a, e) => a + (e.haul ? e.n : 0), 0), lost:L.gearLog.filter(e => e.lost).length} : null;
    // (the end state for a week that stood still: who rests where, the wait and the step; read at the end, so the week is not touched)
    { const o1 = plan2Ops(), r1 = (o1 && o1.run) || {}; R.end = {rest:(S.rest && S.rest.w) || null, sleep:!!S.sleep, anch:!!S.boat.anch, hove:!!S.boat.hove, restWhere:restWhere(S.boat), watch:plan2Watch(S.t / 60).w, crew:(S.crew || []).map(c => [c.off ? 1 : 0, c.sleepW ? 1 : 0]), wait:r1.wait ? {k:r1.wait.k, until:r1.wait.until != null ? +(r1.wait.until - S.t / 60).toFixed(1) : null} : null, i:r1.i, steps:r1.day ? r1.day.steps.map(x => x.k) : null, kai:!!r1.kai}; }
    R.msgs = L.msgs.slice(-3).map(x => x[1].slice(0, 110)); if (c.trace){ R.ev = L.ev.slice(0, c.trace); R.log = c.trace >= 9 ? L.log.filter(x => !/«|laget |Ny rekord|WP\d+ passert|^Fortøyd|^Kaste[rt] loss|^Går til .* for å levere|Synkronrulling/.test(x[1])).slice(-600) : L.log.slice(-25); R.allmsgs = L.msgs.slice(0, 40); }
    return R;
  } catch (e){ return Object.assign(R, {err:String(e && e.stack || e).slice(0, 400)}); }
  finally { GEAR.line.q = G0.q; GEAR.line.haul = G0.haul; DRP2.work.trekk.line = G0.trekk; takeStock = take0; hooks.onPlanEv = ev0; lifeDay = life0[0]; lifeInjury = life0[1]; }
}"""
async def main():
    runs = json.load(open(sys.argv[1][1:])) if sys.argv[1].startswith('@') else json.loads(sys.argv[1]); others = None
    if '--andre' in sys.argv: others = json.load(open(sys.argv[sys.argv.index('--andre') + 1]))
    res = []
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        pg = await (await br.new_context(viewport={'width': 1100, 'height': 800})).new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
        os.environ.setdefault('KYST_LITE', '1')
        await boot(pg); await pg.evaluate(D2)
        for i, c in enumerate(runs):
            t = time.time()
            # (a page of its own for every run: the second and third week in a page fished 1-20 % apart from the first with the same seed)
            if i:
                await pg.close(); pg = await (await br.new_context(viewport={'width': 1100, 'height': 800})).new_page(); pg.on('pageerror', lambda e: errs.append(str(e)[:300])); await boot(pg); await pg.evaluate(D2)
            try: r = await asyncio.wait_for(pg.evaluate(JS, [c, (others or {}).get(c['port']) if c.get('stock') == 'others' else None]), 420)
            except Exception as e:   # a run that hangs or kills the page: noted, and the page is made again for the next
                r = {'c': c, 'err': 'py: ' + str(e)[:200]}
                try: await pg.close()
                except Exception: pass
                pg = await (await br.new_context(viewport={'width': 1100, 'height': 800})).new_page(); pg.on('pageerror', lambda e: errs.append(str(e)[:300])); await boot(pg); await pg.evaluate(D2)
            r['s'] = round(time.time() - t, 1)
            res.append(r); print(json.dumps(r, ensure_ascii=False), flush=True)
        print('errs', errs[:3]); await br.close()
    ut = sys.argv[sys.argv.index('--ut') + 1] if '--ut' in sys.argv else 'redskapsdag'
    json.dump(res, open(os.path.join(OUT, ut + '.json'), 'w'), ensure_ascii=False, indent=1)
if __name__ == '__main__': asyncio.run(main())
