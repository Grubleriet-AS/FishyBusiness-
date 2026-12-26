"""Redskapsmaal (docs/planer/balanse-redskap.md, 20.12.2026): every coastal gear held against the jig, with the game's own functions.
For each harbour and month (the 15th) it finds, for each gear on its own, the best place within 20 km (sea points on a 2 km grid) and
writes what one unit gives there in kilos and kroner, without luck, weather, wear and anything taken from the stock:
  the jig          an hour of effort 1 (30 x density x targetF x jig x biteF), the mean of 08-20; also fished high, the mackerel harp
                   and the halibut pilk
  the lines        a tub of haddock line and of bank line, herring bait, 5 hours
  the nets         a cod net 180 mm, a floating net 156 mm and a Greenland halibut net for 24 hours, a monkfish net for 72
  the pots         a crab pot for 24 hours (the crabs that live there), rigged for Norway lobster and for lobster, and a wrasse pot
Then, for each boat, the kroner an hour of work at sea with all the gear she carries (GEAR's minutes a unit as gopUnitMin reckons them,
a rested crew of crewMax, the hauler where it fits, no upgrades, the bait drawn from the line's and the pots' kroner), and a day of ten
hours: the gear first, the jig in what is left of the day.
Needs the whole coast in the build (tools/map/release.py, tools/map/game.py, node build.mjs). A measurement, run by hand; not in run.py.
  python3 tests/redskapsmaal.py ["Husøy,Båtsfjord,..."] ["3,6,8,10"]    -> tests/out/redskapsmaal.json and a table on stdout
"""
import asyncio, json, os, sys
from _env import GAME_TUT, OUT, boot
from playwright.async_api import async_playwright
URL = GAME_TUT + '#notut,no3d'
PORTS = 'Husøy,Båtsfjord,Henningsvær,Rørvik,Ålesund,Kvitsøy,Egersund,Arendal'
JS = r"""async ([names, months]) => {
  const res = [], luck0 = luck, take0 = takeStock, t0 = S.t, tg0 = S.target;
  const nameOf = x => typeof x.name === 'string' ? x.name : x.name.no;
  // a unit of each passive gear: what is set (n units), for how long, and where it may stand (depth)
  const SETS = {
    'line:hyse':{mk:(p, T) => ({kind:'line', lk:'hyse', n:10, hooks:6000, baitW:{sild:10}}), h:5, d:[10, 700], hook:true},
    'line:bank':{mk:(p, T) => ({kind:'line', lk:'bank', n:10, hooks:3000, baitW:{sild:10}}), h:5, d:[10, 900], hook:true},
    'garn:180':{mk:() => ({kind:'garn', ty:'bunn', mesh:180, n:30}), h:24, d:[10, 700]},
    'garn:flyt':{mk:() => ({kind:'garn', ty:'flyt', mesh:156, n:30}), h:24, d:[10, 700]},
    'garn:kveite':{mk:() => ({kind:'garn', ty:'kveite', mesh:360, n:30}), h:24, d:[200, 1200]},
    'garn:breiflabb':{mk:() => ({kind:'garn', ty:'breiflabb', mesh:360, n:30}), h:72, d:[30, 600], shut:(p, H) => brfClosed(p, H)},
    'teine:krabbe':{mk:() => ({kind:'teine', pot:'big', n:12, bait:'makrell'}), h:24, d:[5, 400]},
    'teine:kreps':{mk:() => ({kind:'teine', pot:'big', n:12, bait:'makrell', kr:1}), h:24, d:[20, 400]},
    'teine:hummer':{mk:() => ({kind:'teine', pot:'big', n:12, bait:'makrell', hu:1}), h:24, d:[5, 60]},
    'teine:lep':{mk:() => ({kind:'teine', pot:'lep', n:100, bait:'krabbe'}), h:24, d:[2, 10]}};
  const JIGS = {juksa:null, 'juksa:hoyt':'hoyt', 'juksa:makrell':'makrell', 'juksa:kveite':'kveite'};
  try {
    luck = () => 1; takeStock = () => {};
    for (const nm of names){
      const pt = PORTS.find(x => x.mottak && x.p && nameOf(x).toLowerCase().startsWith(nm.toLowerCase())); if (!pt){ res.push({nm, miss:1}); continue; }
      await mapNeed(pt.p, 22);
      const Q = []; for (let gy = -10; gy <= 10; gy++) for (let gx = -10; gx <= 10; gx++){ if (gx * gx + gy * gy > 100) continue; const p = {x:pt.p.x + gx * 2, y:pt.p.y + gy * 2}; try { if (isLand(p)) continue; const d = depthF(p); if (d >= 2) Q.push({p, d}); } catch (e){} }
      for (const m of months){
        const H0 = (Date.UTC(2027, m - 1, 15, 8) - EPOCH) / 3.6e6, pr = {};
        const price = (sp, hook) => { const k = sp + (hook ? 'h' : ''); if (pr[k] == null){ try { pr[k] = clsPrice(pt, sp, clsOf(sp, SPECIES[sp].size[0]), H0 + 4, !!hook); } catch (e){ pr[k] = 0; } } return pr[k]; };
        const row = {nm:nameOf(pt), m, n:Q.length, g:{}};
        // the jig, an hour of effort 1
        for (const jk in JIGS){ let best = null;
          for (const q of Q){ let kg = 0, kr = 0; const mix = {};
            for (let h = 0; h <= 12; h++){ const H = H0 + h;
              for (const sp of SP){ const tf = jk === 'juksa:kveite' ? targetF(sp, H, true) : jk === 'juksa:hoyt' ? jigHighF(sp, q.p, H) : jk === 'juksa:makrell' ? jigMakF(sp, q.p, H) : 1;
                const r = 30 * density(sp, q.p, H) * tf * (SPECIES[sp].jig != null ? SPECIES[sp].jig : 1) * biteF(sp, q.p, H) / 13; if (!(r > 0)) continue; kg += r; kr += r * price(sp, true); mix[sp] = (mix[sp] || 0) + r; } }
            if (!best || kr > best.kr) best = {kr, kg, d:Math.round(q.d), mix}; }
          if (best){ const top = Object.entries(best.mix).sort((a, b) => b[1] - a[1]).slice(0, 3).map(([sp, v]) => sp + ' ' + Math.round(100 * v / best.kg)); row.g[jk] = {kr:Math.round(best.kr), kg:+best.kg.toFixed(1), d:best.d, top}; } }
        // the gear that stands in the sea, a unit
        for (const gk in SETS){ const G = SETS[gk]; let best = null;
          for (const q of Q){ if (q.d < G.d[0] || q.d > G.d[1]) continue; if (G.shut && G.shut(q.p, H0)) continue;
            const s = Object.assign({a:q.p, b:q.p, tSet:Math.round(H0 * 60), acc:{}, dead:0, dry:true, cond:1, depth:q.d}, G.mk());
            try { for (let h = 1; h <= G.h; h++){ S.t = s.tSet + h * 60; soakHour(s, H0 + h); } } catch (e){ row.err = String(e).slice(0, 200); break; }
            let kg = 0, kr = 0; for (const sp in s.acc){ kg += s.acc[sp].kg; kr += s.acc[sp].kg * price(sp, G.hook); }
            kg /= s.n; kr /= s.n; if (!best || kr > best.kr) best = {kr, kg, d:Math.round(q.d), acc:s.acc}; }
          if (best && best.kg > 0){ const top = Object.entries(best.acc).sort((a, b) => b[1].kg - a[1].kg).slice(0, 3).map(([sp, v]) => sp + ' ' + Math.round(100 * v.kg / Object.values(best.acc).reduce((a, x) => a + x.kg, 0))); row.g[gk] = {kr:Math.round(best.kr), kg:+best.kg.toFixed(1), d:best.d, top}; } }
        res.push(row); } }
  } finally { luck = luck0; takeStock = take0; S.t = t0; S.target = tg0; }
  // the boats: crew, jig effort, units carried, minutes a unit (gopUnitMin's reckoning with a rested crew and no upgrades)
  const boats = {}, per = EQUIP.jukseLv.tiers[0].tend;
  for (const t in VESSELS){ const V = VESSELS[t]; if (V.cls === 'hav') continue; const w = V.crewMax || 1, hp = (V.stations && V.stations.hauler) || 1, R = V.rigs || [], M = V.gearMax || {};
    const fit = k => equipFits(k, t), B = {len:V.len, price:V.price, crew:w, hp, jig:R.includes('juksa') ? effortOf(w, V.jukseMax || 0, JIG.hand, per) : 0, hand:R.includes('juksa') ? w * JIG.hand : 0, u:{}};
    if (R.includes('line') && M.stamp){ const pull = Math.min(w, hp), hand = fit('linehaler') ? 1 : GEAR.line.hand, mn = hk => GEAR.line.set * hk / 700 / (1 + 0.3 * (pull - 1)) + GEAR.line.haul * hk * hand / (1 + 0.6 * (pull - 1));
      B.u['line:hyse'] = {n:M.stamp, min:+mn(LINE_KINDS.hyse.hooks).toFixed(2), cost:LINE_KINDS.hyse.baitKg * BAITS.sild.kr}; B.u['line:bank'] = {n:M.stamp, min:+mn(LINE_KINDS.bank.hooks).toFixed(2), cost:LINE_KINDS.bank.baitKg * BAITS.sild.kr}; }
    if (R.includes('garn') && M.garn){ const ps = Math.min(w, hp), ph = Math.min(hp, Math.max(1, w - 1)), hand = fit('garnhaler') ? 1 : GEAR.garn.hand, mn = +(GEAR.garn.set / (1 + 0.4 * (ps - 1)) + GEAR.garn.haul * hand / (1 + 0.4 * (ph - 1))).toFixed(2);
      for (const k of ['garn:180', 'garn:flyt', 'garn:kveite', 'garn:breiflabb']) B.u[k] = {n:M.garn, min:mn, cost:0}; }
    if (R.includes('teiner') && M.teine){ const pull = Math.min(w, hp + 1), cf = 1 + 0.3 * (pull - 1), sort = w > pull ? 1 : 1.3, mn = +(GEAR.teine.set / cf + GEAR.teine.haul * sort / cf).toFixed(2), cost = GPRICE.potBait * BAITS.makrell.kr;
      for (const k of ['teine:krabbe', 'teine:kreps', 'teine:hummer']) B.u[k] = {n:M.teine, min:mn, cost}; }
    { const n = lepCap(t); if (n > 0){ const cf = 1 + 0.3 * (Math.min(w, hp) - 1); B.u['teine:lep'] = {n, min:+((POTS.lep.set + POTS.lep.haul) / cf).toFixed(2), cost:0}; } }
    boats[t] = B; }
  return {res, boats, q:{line:GEAR.line.q, lineHaul:GEAR.line.haul, garn:GEAR.garn.q, teine:GEAR.teine.q, jig:[JIG.hand, JIG.machine]}}; }"""
JIG = ['juksa', 'juksa:hoyt', 'juksa:makrell', 'juksa:kveite']
def table(D, day=10):
    """For each harbour and month and each boat: kroner an hour of work per gear, and the day's kroner with the jig in the rest of it."""
    out = []
    for r in D['res']:
        if r.get('miss'): out.append({'nm': r['nm'], 'miss': 1}); continue
        g = r['g']; jig = max((g[k]['kr'] for k in JIG if k in g and k != 'juksa:kveite'), default=0)
        for t, B in D['boats'].items():
            row = {'nm': r['nm'], 'm': r['m'], 'boat': t, 'jig_h': round(jig * B['jig']), 'jig_day': round(jig * B['jig'] * day), 'gear': {}}
            for k, U in B['u'].items():
                if k not in g: continue
                hrs = U['n'] * U['min'] / 60; net = U['n'] * (g[k]['kr'] - U['cost']); used = min(day, hrs); frac = used / hrs if hrs else 0
                row['gear'][k] = {'n': U['n'], 'hrs': round(hrs, 1), 'kr_h': round(net / hrs) if hrs else 0,
                                  'day': round(net * frac + max(0, day - hrs) * jig * B['jig'])}
            out.append(row)
    return out
async def main():
    names = (sys.argv[1] if len(sys.argv) > 1 else PORTS).split(',')
    months = [int(x) for x in (sys.argv[2] if len(sys.argv) > 2 else "3,6,8,10").split(',')]
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        pg = await br.new_page(viewport={'width': 800, 'height': 600})
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
        await boot(pg, URL)
        await pg.evaluate("S.mult = 1; S.settings.autoOn = false; if (typeof DYN !== 'undefined') DYN.on = false")
        D = await pg.evaluate(JS, [names, months])
        await br.close()
    D['table'] = table(D)
    json.dump(D, open(os.path.join(OUT, 'redskapsmaal.json'), 'w'), ensure_ascii=False, indent=1)
    print('q', json.dumps(D['q']))
    for r in D['res']: print(json.dumps(r, ensure_ascii=False))
    for t, B in D['boats'].items(): print(t, json.dumps(B, ensure_ascii=False))
    print('errs', errs[:3])
asyncio.run(main())
