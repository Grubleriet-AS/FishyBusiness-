"""Teinekal (S6, steg 190, 02.12.2026; docs/planer/arter-i-sor.md S6): the calibration of KR.q in core/10-gear.js. 12 crab pots set for
the Norway lobster (s.kr) for a day at the best place within 20 km of a receiving harbour (sea points on a 1 km grid, 20-400 m deep),
mackerel bait, no luck and nothing taken from the stock, on the 15th of every month: kg of Norway lobster for the 12 pots, the depth of
the best place and the crab it took, and the mean of the year. Held against the landing notes' kilos per pot landing for boats under
11 m (fiske-arter.json: Møre 97 kg, Skagerrak 23, Rogaland 35, Vestlandet 38). Needs the whole coast in the build (release.py, game.py,
node build.mjs). A measurement, run by hand; not in run.py's lists.
  python3 tests/teinekal.py "Ålesund,Arendal"         harbours by the start of their name
  python3 tests/teinekal.py "#07,#09" [q]             every receiving harbour in those main areas (statistical area), with KR.q set to q
  python3 tests/teinekal.py "#09,#08" [q] --hummer    (S4, steg 191) the pots set for the lobster (s.hu, HU.q), 5-60 m, October-December
"""
import asyncio, json, sys
from _env import GAME_TUT, boot
from playwright.async_api import async_playwright
URL = GAME_TUT + '#notut,no3d'
JS = r"""async ([names, q, rig]) => {
  const R = rig === 'hu' ? {C:HU, sp:'hummer', d:[5, 60], ms:[10, 11, 12]} : {C:KR, sp:'sjokreps', d:[20, 400], ms:[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12]};
  if (q != null) R.C.q = q;
  const res = [];
  const L = []; for (const nm of names){ if (nm[0] === '#'){ for (const x of PORTS) if (x.mottak && x.p){ const c = lokOfCell(x.p); if (c.l >= 0 && RU.lok[c.l].c.startsWith(nm.slice(1))) L.push(typeof x.name === 'string' ? x.name : x.name.no); } } else L.push(nm); }
  for (const nm of L){
    const pt = PORTS.find(x => x.mottak && x.p && (typeof x.name === 'string' ? x.name : x.name.no).toLowerCase().startsWith(nm.toLowerCase())); if (!pt){ res.push({nm, miss:1}); continue; }
    await mapNeed(pt.p, 22);
    const Q = []; for (let gy = -20; gy <= 20; gy++) for (let gx = -20; gx <= 20; gx++){ if (gx * gx + gy * gy > 400) continue; const p = {x:pt.p.x + gx, y:pt.p.y + gy}; try { if (isLand(p)) continue; const d = depthF(p); if (d >= R.d[0] && d <= R.d[1]) Q.push(p); } catch (e){} }
    const luck0 = luck, take0 = takeStock, t0 = S.t; luck = () => 1; takeStock = () => {};
    const ms = [];
    try { for (const m of R.ms){ const H0 = (Date.UTC(2027, m - 1, 15, 8) - EPOCH) / 3.6e6; let best = 0, bd = 0, crab = 0;
        for (const p of Q){ const s = {kind:'teine', pot:'big', n:12, a:p, b:p, tSet:Math.round(H0 * 60), acc:{}, dead:0, dry:true, bait:'makrell', cond:1, [rig]:1};
          for (let h = 1; h <= 24; h++){ S.t = s.tSet + h * 60; soakHour(s, H0 + h); }
          const k = (s.acc[R.sp] || {}).kg || 0; if (k > best){ best = k; bd = depthF(p); crab = ((s.acc.krabbe || {}).kg || 0) + ((s.acc.taskekrabbe || {}).kg || 0); } }
        ms.push([Math.round(best), Math.round(bd), Math.round(crab)]); } }
    finally { luck = luck0; takeStock = take0; S.t = t0; }
    const ll = natLL(pt.p); res.push({nm, id:pt.id, lat:+ll.lat.toFixed(2), lon:+ll.lon.toFixed(2), hm:RU.lok[lokOfCell(pt.p).l] ? RU.lok[lokOfCell(pt.p).l].c : '?', n:Q.length, ms, mean:Math.round(ms.reduce((a, x) => a + x[0], 0) / ms.length)}); }
  return res; }"""
async def main():
    names = sys.argv[1].split(',')
    rest = [a for a in sys.argv[2:] if not a.startswith('--')]; rig = 'hu' if '--hummer' in sys.argv else 'kr'
    q = float(rest[0]) if rest else None
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        pg = await br.new_page(viewport={'width': 800, 'height': 600})
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
        await boot(pg, URL)
        await pg.evaluate("S.mult = 1; S.settings.autoOn = false; if (typeof DYN !== 'undefined') DYN.on = false")
        print('q', await pg.evaluate('[KR.q, HU.q]'), rig)
        for r in await pg.evaluate(JS, [names, q, rig]): print(json.dumps(r, ensure_ascii=False), flush=True)
        print('errs', errs[:3])
        await br.close()
asyncio.run(main())
