"""Sormaal (MK3, steg 189, 02.12.2026; docs/planer/arter-i-sor.md S3, valg 4): what a beginner gets near every receiving harbour, by region
and season, now that the mackerel (MK1) and the brown crab (MK2) are in the game. Jonas 01.12.2026: «La stå og mål på nytt etter makrell
og krabbe». The same measurement as AR4's beginner (docs/systemer/fiskerimodellen.md: the hand jig, one man, the best places within 8 km
of each receiving harbour, 8-120 m, kg an hour, the median per region of 08c-start.js REGIONS), which was run by hand and not kept; this
one is kept so it can be run again.

  - the harbours: every port with a receiver (PORTS mottak), the region as the start screen gives it (REGIONS in ui/08c-start.js);
  - the places: sea points on a 1 km grid within 8 km of the harbour point, 8-120 m deep (depthF); «the best» is the mean of the best
    quarter of them, per gear and season;
  - the months: every month, days 14-16, 8, 12 and 16 o'clock; the seasons are the notes' quarters (winter January-March …), the mean of
    their three months, and the year the mean of the twelve (the mackerel is there May-October, so the quarters' middles alone miss it);
  - the hand jig, one man (effort 2, JIG.hand): fish()'s own sum without the dice, the luck and the weather (30 × effort × density ×
    targetF × jig × biteF, per hour): «jukse» all species (the mackerel with the plain jig's 0.15), «jukse0» the same without the
    mackerel (what AR4 measured), «harp» the mackerel harp (S.target 'makrell', jigMakF); kr an hour at marketPrice;
  - the crab pots: 12 pots set for a day on the point (soakHour, the big crab pots, mackerel bait, nothing taken from the stock), kg of
    crab (king and brown) a pot and day, and kr of the whole catch;
  - (S6, steg 190) the same pots set for the Norway lobster (s.kr) on the places 20-300 m deep within 8 km (it lives from about 20 m,
    HI): «kreps» kg of Norway lobster a pot and day, «krepskr» kr of the whole catch, and «potkr» the better of the two rigs (the crab
    pots' «teinekr» or the lobster rig's «krepskr», each the best quarter of its own places);
  - (S4, steg 191) the pots set for the lobster (s.hu) on the places 5-60 m deep within 8 km, in October-December (its season; the other
    months 0): «hum» kg of lobster a pot and day, «humkr» kr of the whole catch; «potkr» takes it as a third rig;
  - (steg 192) a string of 30 monkfish nets (360 mm) standing 48 hours, and of 30 cod nets (180 mm) standing 24 hours, on every other of
    the 20-300 m places (half the grid, to keep the time): «bf» kg of anglerfish a string, «bfkr» kr of the monkfish nets' whole catch,
    «garnkr» kr of the cod nets' whole catch, a string; the monkfish net is stopped north of 62° N from 20 December to 20 May (§ 39: 0);
  - (S5, steg 193) 100 wrasse pots (POTS.lep, with crab in them) for a day on the places 2-10 m deep within 8 km (to 23.12.2026: 2-40 m, without bait), in July-October (the season, lepOpen;
    the other months 0): «lep» pieces of wrasse kept a day after § 8 (lepMix), «lepkr» kr of them at the kinds' prices a piece;
Needs the whole coast in the build (python3 tools/map/release.py, python3 tools/map/game.py, node build.mjs). Not in run.py's lists: a
measurement, run by hand (about five minutes).
  python3 tests/sormaal.py            one JSON line per harbour, the table per region and season; writes tests/out/sormaal.json
"""
import asyncio, json, os, sys
from _env import GAME_TUT, boot, OUT
from playwright.async_api import async_playwright

URL = GAME_TUT + '#notut,no3d'
Y = 2027

PORTS_JS = """() => PORTS.filter(q => q.mottak && q.p).map(q => { const ll = natLL(q.p); return {id:q.id, name:typeof q.name === 'string' ? q.name : (q.name.no || q.name.en),
  reg:REGIONS.find(r => r[3](ll.lat, ll.lon))[0], lat:+ll.lat.toFixed(3), lon:+ll.lon.toFixed(3)}; })"""

MEASURE_JS = r"""async ([id, y]) => {
  const pt = PORTS.find(q => q.id === id); await mapNeed(pt.p, 10);
  // the places: a 1 km grid within 8 km, sea, 8-120 m
  const Q = [], QK = [], QH = [], QL = [];
  for (let gy = -8; gy <= 8; gy++) for (let gx = -8; gx <= 8; gx++){ if (gx * gx + gy * gy > 64) continue;
    const q = {x:pt.p.x + gx, y:pt.p.y + gy}; try { if (isLand(q)) continue; const d = depthF(q); if (d >= 8 && d <= 120) Q.push(q); if (d >= 20 && d <= 300) QK.push(q); if (d >= 5 && d <= 60) QH.push(q); if (d >= 2 && d <= 10) QL.push(q); } catch (e){} }
  const pots = (q, H0, rig) => { const s = {kind:'teine', pot:'big', n:12, a:q, b:q, tSet:Math.round(H0 * 60), acc:{}, dead:0, dry:true, bait:'makrell', cond:1}; if (rig) s[rig === true ? 'kr' : rig] = 1;
    for (let h = 1; h <= 24; h++){ S.t = s.tSet + h * 60; soakHour(s, H0 + h); } let kr0 = 0; for (const sp in s.acc) kr0 += s.acc[sp].kg * (marketPrice(sp, H0) || 0); return {A:s.acc, kr:kr0}; };
  // (steg 192) a string of 30 nets: the monkfish net for 48 hours, the cod net (180 mm) for 24
  // (a build before steg 192: no monkfish net, 0)
  const nets = (q, H0, bf) => { if (bf && (typeof brfClosed !== 'function' || brfClosed(q, H0))) return {A:{}, kr:0}; const s = {kind:'garn', ty:bf ? 'breiflabb' : 'bunn', mesh:bf ? 360 : 180, n:30, a:q, b:{x:q.x + 0.9, y:q.y}, tSet:Math.round(H0 * 60), acc:{}, dry:true, cond:1};
    for (let h = 1; h <= (bf ? 48 : 24); h++){ S.t = s.tSet + h * 60; soakHour(s, H0 + h); } let kr0 = 0; for (const sp in s.acc) kr0 += s.acc[sp].kg * (marketPrice(sp, H0) || 0); return {A:s.acc, kr:kr0}; };
  // (S5) 100 wrasse pots for a day: the pieces kept and their kroner (a build before S5: none)
  const leps = (q, H0) => { if (typeof lepMix !== 'function' || !lepOpen(q, H0)) return {n:0, kr:0}; const s = {kind:'teine', pot:'lep', n:100, bait:'krabbe', depth:depthF(q), a:q, b:q, tSet:Math.round(H0 * 60), acc:{}, dead:0, dry:true, cond:1};
    for (let h = 1; h <= 24; h++){ S.t = s.tSet + h * 60; soakHour(s, H0 + h); } const n = (s.acc.leppefisk || {}).n || 0, M = lepMix(q), T = SPECIES.leppefisk, pr = marketPrice('leppefisk', H0) || 0;
    return {n:n * M.kn, kr:n * M.p.reduce((a, x, k) => a + x * lepKeep(k) * LEP.w[k] * pr * T.cls[k][1] / T.cls[0][1], 0)}; };
  const luck0 = luck, take0 = takeStock, t0 = S.t, tg0 = S.target; luck = () => 1; takeStock = () => {};
  const SPS = SP.filter(sp => sp !== 'makrell'), out = {id, n:Q.length, s:[]};
  const best = v => { const a = v.slice().sort((x, z) => z - x), k = Math.max(1, Math.ceil(a.length / 4)); return a.length ? a.slice(0, k).reduce((x, z) => x + z, 0) / k : 0; };
  try {
    for (let m = 1; m <= 12; m++){
      const hrs = []; for (let d = 14; d <= 16; d++) for (const h of [8, 12, 16]) hrs.push((Date.UTC(y, m - 1, d, h) - EPOCH) / 3.6e6);
      const V = {jukse:[], jukse0:[], harp:[], juksekr:[], harpkr:[], teine:[], teinekr:[], tk:[], kreps:[], krepskr:[], hum:[], humkr:[], bf:[], bfkr:[], garnkr:[], lep:[], lepkr:[]};
      for (const q of Q){
        let j = 0, j0 = 0, hp = 0, jk = 0, hk = 0;
        for (const H of hrs){
          for (const sp of SP){
            const dn = density(sp, q, H); if (!(dn > 0)) continue;
            const jf = SPECIES[sp].jig != null ? SPECIES[sp].jig : 1, bf = biteF(sp, q, H), pr = marketPrice(sp, H) || 0;
            S.target = 'mix'; const a = 30 * 2 * dn * targetF(sp, H) * jf * bf;
            S.target = 'makrell'; const b = 30 * 2 * dn * targetF(sp, H) * jf * bf * jigMakF(sp, q, H);
            j += a; hp += b; jk += a * pr; hk += b * pr; if (sp !== 'makrell') j0 += a; } }
        const n = hrs.length; V.jukse.push(j / n); V.jukse0.push(j0 / n); V.harp.push(hp / n); V.juksekr.push(jk / n); V.harpkr.push(hk / n);
        // 12 crab pots for a day, from the first of the hours
        const H0 = hrs[0], {A, kr} = pots(q, H0, false), ck = ((A.krabbe || {}).kg || 0) + ((A.taskekrabbe || {}).kg || 0);
        V.teine.push(ck / 12); V.teinekr.push(kr / 12); V.tk.push(((A.taskekrabbe || {}).kg || 0) / 12); }
      // (S6) the pots set for the Norway lobster, on the 20-300 m places
      for (const q of QK){ const {A, kr} = pots(q, hrs[0], true); V.kreps.push(((A.sjokreps || {}).kg || 0) / 12); V.krepskr.push(kr / 12); }
      // (steg 192) the nets, on every other of the 20-300 m places
      QK.forEach((q, i) => { if (i % 2) return; const b = nets(q, hrs[0], true), c = nets(q, hrs[0], false); V.bf.push((b.A.breiflabb || {}).kg || 0); V.bfkr.push(b.kr); V.garnkr.push(c.kr); });
      // (S4) the pots set for the lobster, on the 5-60 m places, in its season (October-December; from the 15th at 08:00 local)
      if (m >= 10) for (const q of QH){ const {A, kr} = pots(q, hrs[0], 'hu'); V.hum.push(((A.hummer || {}).kg || 0) / 12); V.humkr.push(kr / 12); }
      // (S5) the wrasse pots, on the 2-10 m places, in July-October (from the 15th at 08:00 local)
      if (m >= 7 && m <= 10) for (const q of QL){ const L = leps(q, hrs[0]); V.lep.push(L.n); V.lepkr.push(L.kr); }
      const r = {m}; for (const k in V) r[k] = +best(V[k]).toFixed(1); r.potkr = Math.max(r.teinekr, r.krepskr, r.hum != null ? r.humkr : 0); out.s.push(r); }
  } finally { luck = luck0; takeStock = take0; S.t = t0; S.target = tg0; }
  return out; }"""

SEASON = {'vinter': [1, 2, 3], 'vår': [4, 5, 6], 'sommer': [7, 8, 9], 'høst': [10, 11, 12], 'år': list(range(1, 13))}
KEYS = ['jukse0', 'jukse', 'harp', 'juksekr', 'harpkr', 'teine', 'teinekr', 'kreps', 'krepskr', 'hum', 'humkr', 'potkr', 'bf', 'bfkr', 'garnkr', 'lep', 'lepkr']


def med(v):
    v = sorted(v); n = len(v)
    return 0 if not n else v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2


async def main():
    res = []
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        pg = await br.new_page(viewport={'width': 800, 'height': 600})
        errs = []; pg.on('pageerror', lambda e: errs.append((getattr(e, 'stack', '') or str(e))[:600]))
        await boot(pg, URL)
        await pg.evaluate("S.mult = 1; S.settings.autoOn = false; if (typeof DYN !== 'undefined') DYN.on = false")
        if not await pg.evaluate("PORTS.filter(q => q.coastal).length"):
            print('FEIL: the build has no coastal receivers (the whole coast is needed: release.py, game.py, node build.mjs)'); return
        ports = await pg.evaluate(PORTS_JS)
        only = sys.argv[1:]
        for pt in ports:
            if only and pt['reg'] not in only: continue
            r = await pg.evaluate(MEASURE_JS, [pt['id'], Y]); r.update(pt)
            print(json.dumps(r, ensure_ascii=False), flush=True); res.append(r)
        await br.close()
    regs = []
    for r in res:
        if r['reg'] not in regs: regs.append(r['reg'])
    print('\nmedian per region of the harbours (the best quarter of the places within 8 km, 8-120 m): kg an hour (hand jig without mackerel, '
          'with, harp), kr an hour (hand jig, harp), crab kg and kr a pot and day, Norway lobster kg and kr a pot and day (20-300 m), lobster kg and kr, the better rig in kr, '
          'anglerfish kg and kr for 30 monkfish nets in 48 h, kr for 30 cod nets in 24 h, wrasse kept and kr for 100 wrasse pots a day')
    tab = {}
    for g in regs:
        R = [r for r in res if r['reg'] == g and r['n']]
        for sn, ms in SEASON.items():
            tab.setdefault(g, {})[sn] = {k: round(med([sum(r['s'][m - 1][k] for m in ms) / len(ms) for r in R]), 1) for k in KEYS}
        print(f'{g:6s} {len(R):3d} havner  ' + '  '.join(f'{s}: ' + '/'.join(str(tab[g][s][k]) for k in KEYS) for s in tab[g]))
    print('page errors:', errs[:3])
    os.makedirs(OUT, exist_ok=True); json.dump({'ports': res, 'tab': tab}, open(os.path.join(OUT, 'sormaal.json'), 'w'), ensure_ascii=False, indent=1)

if __name__ == '__main__':
    asyncio.run(main())
