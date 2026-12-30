"""Teineuke (#1137, 29.12.2026; docs/systemer/fiskerimodellen.md 5.3-1137): what a week with pots gives, for the five shellfish the
sounder shows, so a change of the stock layer or of KC, TK, KR, HU and LPQ can be held against the build before it. The best place within
10 km of some points along the coast, 6, 12 and 30 pots, the most the boats have (gearMax.teine; the wrasse 60, 120 and 300, lepCap), hauled and set again every day for seven days:
on one place, moved 1 km a day, and as two strings 1 km apart, each from four places in the 2 km stock cell; and the first haul alone, and
one haul after three days. The fish, the season and the
region are the best place's wherever the pots stand, so only the stock tells the places apart; no luck. And with the most pots on the best
place itself for three days and for seven: how many km² the sounder's map paints clear (under HEAT_STEPS[0] on the shown scale) that it did
not before, with the fish as it really lies there, and the lowest share of the stock left.
Needs the whole coast in the build (release.py, game.py, node build.mjs). A measurement, run by hand; not in run.py's lists.
  KYST_DIST=<old> python3 tests/teineuke.py krabbe --lagre før.json      the kilos of one build
  KYST_DIST=<new> python3 tests/teineuke.py krabbe --mot før.json        another build as shares of them
  … --n 1,2,3                                                            with other numbers of pots (a few: Codex on #1139)
  … --sett 'STK.near=1,STKR.Ds=0.01;STK.near=0.5'                        with other constants, to try: one table for each, split by ;
"""
import argparse, asyncio, json, math
from _env import GAME_TUT, boot
from playwright.async_api import async_playwright
# species: [name, lat, lon, month], depths, pots, what is on the string besides the crab pots' usual
ARTER = {
 'krabbe': ([['Magerøya', 71.111, 25.02, 9], ['Vardø', 70.40, 31.2, 9], ['Sørøya', 70.75, 22.6, 9], ['Kjøllefjord', 71.0, 27.3, 1], ['Varanger', 70.05, 30.1, 1]], [20, 300], [6, 12, 30], {}),
 'taskekrabbe': ([['Ålesund', 62.50, 6.0, 9], ['Egersund', 58.42, 5.9, 9], ['Bodø', 67.28, 14.2, 9], ['Rørvik', 64.86, 11.1, 8], ['Bergen', 60.35, 4.95, 10]], [5, 60], [6, 12, 30], {}),
 'sjokreps': ([['Ålesund', 62.50, 6.0, 9], ['Egersund', 58.42, 5.9, 6], ['Arendal', 58.42, 8.85, 9], ['Bergen', 60.35, 4.95, 6]], [20, 400], [6, 12, 30], {'kr': 1}),
 'hummer': ([['Egersund', 58.42, 5.9, 10], ['Arendal', 58.42, 8.85, 10], ['Bergen', 60.35, 4.95, 10], ['Ålesund', 62.50, 6.0, 10]], [5, 60], [6, 12, 30], {'hu': 1}),
 'leppefisk': ([['Egersund', 58.42, 5.9, 8], ['Bergen', 60.35, 4.95, 8], ['Arendal', 58.42, 8.85, 8], ['Ålesund', 62.50, 6.0, 8]], [2, 10], [60, 120, 300], {'pot': 'lep', 'bait': 'krabbe'})}
JS = r"""async ([nm, lat, lon, mo, sp, dd, N, x]) => {
  const c = natP(lat, lon); await mapNeed(c, 26); const H0 = (Date.UTC(2026, mo - 1, 8, 8) - EPOCH) / 3.6e6, clean = () => { S.cstk = {}; S.lstk = {}; S.stock = {}; }; clean(); S.haill = null;
  let b = null; for (let gy = -10; gy <= 10; gy++) for (let gx = -10; gx <= 10; gx++){ const p = {x:c.x + gx, y:c.y + gy}; try { if (isLand(p)) continue; const d = depthF(p); if (d < dd[0] || d > dd[1]) continue; const v = density(sp, p, H0); if (!b || v > b.v) b = {x:p.x, y:p.y, v, d}; } catch (e){} }
  if (!b || !(b.v > 0)) return {nm, miss:1};
  const x0 = Math.floor(b.x / STK.c) * STK.c, y0 = Math.floor(b.y / STK.c) * STK.c, d0 = density, m0 = lepMix, o0 = lepOpen, l0 = luck, t0 = S.t, mx = m0(b), dn = {};
  density = (s, p, H) => { const k = s + H; let v = dn[k]; if (v === undefined){ const a = [S.cstk, S.lstk, S.stock]; clean(); v = dn[k] = d0(s, b, H); [S.cstk, S.lstk, S.stock] = a; } return v * (SPECIES[s].shell ? stockAt(p, s, H) : 1); };
  lepMix = () => mx; lepOpen = (p, H) => o0(b, H); luck = () => 1;
  const P = [[.2, .2], [1, 1], [1.6, .4], [.5, 1.5]].map(([i, j]) => ({x:x0 + i, y:y0 + j}));
  const pat = {staar:p => () => [p], flytt:p => d => [{x:p.x + .7 * d, y:p.y + .7 * d}], to:p => () => [p, {x:p.x + 1, y:p.y}]};
  // one string left out for three days and hauled once
  const lang = (p, n) => { clean(); const s = Object.assign({id:'q', kind:'teine', pot:'big', n, a:p, b:p, depth:b.d, tSet:Math.round(H0 * 60), acc:{}, dead:0, bait:'makrell', cond:1}, x); for (let h = 1; h <= 72; h++){ const H = H0 + h; S.t = Math.round(H * 60); soakHour(s, H); stockHour(H); } return (s.acc[sp] || {}).kg || 0; };
  const run = (p, k, n, days) => { clean(); const L = []; for (let d = 0; d < days; d++){ const at = pat[k](p)(d), sets = at.map(a => Object.assign({id:'q', kind:'teine', pot:'big', n:n / at.length, a, b:a, depth:b.d, tSet:Math.round((H0 + d * 24) * 60), acc:{}, dead:0, bait:'makrell', cond:1}, x));
      for (let h = 1; h <= 24; h++){ const H = H0 + d * 24 + h; S.t = Math.round(H * 60); for (const s of sets) soakHour(s, H); stockHour(H); } L.push(sets.reduce((a, s) => a + ((s.acc[sp] || {}).kg || 0), 0)); } return L; };
  const out = {nm, d:Math.round(b.d), kg:{}, x:{}, d1:0, d3:0}, n1 = N[N.length - 1], sum = L => L.reduce((a, v) => a + v, 0);
  try { for (const n of N) { for (const k in pat) out.kg[k + n] = P.map(p => sum(run(p, k, n, 7))); out.x['første' + n] = P.map(p => run(p, 'staar', n, 1)[0]); out.x['3 døgn' + n] = P.map(p => lang(p, n)); }
    for (const p of P){ const L = run(p, 'staar', n1, 3); out.d1 += L[0] / n1 / P.length; out.d3 += L[2] / n1 / P.length; }
    // (the map: the real density, before and after)
    const G = [], see = H => G.map(g => { try { return 30 * d0(sp, g, H) * (HEATSC[sp] || 1); } catch (e){ return 0; } }); for (let i = -40; i <= 40; i++) for (let j = -40; j <= 40; j++) G.push({x:b.x + i * .15, y:b.y + j * .15});
    out.svart = [3, 7].map(d => { const H = H0 + d * 24; clean(); const a = see(H); run(b, 'staar', n1, d); const e = see(H); out.lav = stockAt(b, sp, H); return a.reduce((q, v, i) => q + (v >= HEAT_STEPS[0] && e[i] < HEAT_STEPS[0] ? .0225 : 0), 0); }); }
  finally { density = d0; lepMix = m0; lepOpen = o0; luck = l0; S.t = t0; clean(); }
  return out; }"""
gm = lambda L: math.exp(sum(map(math.log, L)) / len(L))
async def main():
    a = argparse.ArgumentParser(); a.add_argument('art', choices=ARTER); a.add_argument('--lagre'); a.add_argument('--mot'); a.add_argument('--sett', default=''); a.add_argument('--n', default=''); a = a.parse_args()
    st, dd, N, x = ARTER[a.art]; N = [int(q) for q in a.n.split(',')] if a.n else N; ref = {r['nm']: r for r in json.load(open(a.mot))} if a.mot else None
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        pg = await br.new_page(viewport={'width': 800, 'height': 600}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
        await boot(pg, GAME_TUT + '#notut,no3d')
        await pg.evaluate("S.mult = 1; S.settings.autoOn = false; if (typeof DYN !== 'undefined') DYN.on = false")
        for v in a.sett.split(';'):
            for q in filter(None, v.split(',')): await pg.evaluate(q.replace('=', ' = '))
            vis(a, v, [r for r in [await pg.evaluate(JS, [*q, a.art, dd, N, x]) for q in st] if not r.get('miss')], ref, errs, N)
        await br.close()
def vis(a, v, R, ref, errs, N):
    ids = [k + str(n) for n in N for k in ('staar', 'flytt', 'to')]; mean = lambda k: sum(r[k] for r in R) / len(R)
    print(a.art, v, [r['nm'] for r in R], 'errs', errs[:3])
    if a.lagre: json.dump(R, open(a.lagre, 'w'), ensure_ascii=False)
    if not ref:
        for r in R: print('  ', r['nm'].ljust(12), f"{r['d']} m, kg i uka:", {i: round(sum(r['kg'][i]) / len(r['kg'][i])) for i in ids})
    else:
        q = {r['nm']: {i: gm([u / w for u, w in zip(r['kg'][i], ref[r['nm']]['kg'][i])]) for i in ids} for r in R}
        for nm in q: print('   mot før', nm.ljust(12), f"{gm(list(q[nm].values())):.2f}", {i: round(w, 2) for i, w in q[nm].items()})
        print('   MOT FØR, alle:', f"{gm([w for o in q.values() for w in o.values()]):.2f}", {i: round(gm([o[i] for o in q.values()]), 2) for i in ids})
        print('   mot før, det første draget og ett drag etter 3 døgn:', {i: round(gm([gm([u / w for u, w in zip(r['x'][i], ref[r['nm']]['x'][i])]) for r in R]), 2) for i in R[0]['x']})
    print(f"   kg per teine døgn 1 {mean('d1'):.2f}, døgn 3 {mean('d3'):.2f}; svart på kartet etter 3 og 7 døgn med {N[-1]} teiner, km²:", {r['nm']: [round(v, 1) for v in r['svart']] for r in R}, f"snitt {sum(r['svart'][0] for r in R) / len(R):.1f} og {sum(r['svart'][1] for r in R) / len(R):.1f}; igjen der de står etter 7: {mean('lav'):.2f}")
asyncio.run(main())
