"""Leppekal (S5, steg 193, 03.12.2026; docs/planer/arter-i-sor.md S5): the calibration of LPQ.q in core/10-gear.js. 100 wrasse pots
(POTS.lep) for a day at the best place within 20 km of a receiving harbour (sea points on a 1 km grid, 2-40 m deep), no luck and nothing
taken from the stock, on the 15th of July, August and September: the wrasse caught, the kilos and pieces kept after § 8 (lepMix: the
region's kinds, their shares kept and their weights), and the mean of the three months. Held against the landing notes' kilos per pot
landing for boats under 11 m in July-September (fiske-arter.json: Rogaland 89 kg, Vestlandet 100, Møre 53, the Skagerrak 26). Since
23.12.2026 the string has crab in its bait bags and stands on 2-10 m, as it is fished, and takes LPQ.now (0.5) of it (Jonas: about 9 a
pot); «old» as the argument after q measures a string from before that, 2-40 m. Needs
the whole coast in the build (release.py, game.py, node build.mjs). A measurement, run by hand; not in run.py's lists.
  python3 tests/leppekal.py "Egersund,Bergen"          harbours by the start of their name
  python3 tests/leppekal.py "#08,#28" [q]              every receiving harbour in those main areas (statistical area), with LPQ.q set to q
"""
import asyncio, json, sys
from _env import GAME_TUT, boot
from playwright.async_api import async_playwright
URL = GAME_TUT + '#notut,no3d'
JS = r"""async ([names, q, old]) => { const deep = old ? 40 : 10;
  if (q != null) LPQ.q = q;
  const res = [], L = [];
  for (const nm of names){ if (nm[0] === '#'){ for (const x of PORTS) if (x.mottak && x.p){ const c = lokOfCell(x.p); if (c.l >= 0 && RU.lok[c.l].c.startsWith(nm.slice(1))) L.push(typeof x.name === 'string' ? x.name : x.name.no); } } else L.push(nm); }
  for (const nm of L){
    const pt = PORTS.find(x => x.mottak && x.p && (typeof x.name === 'string' ? x.name : x.name.no).toLowerCase().startsWith(nm.toLowerCase())); if (!pt){ res.push({nm, miss:1}); continue; }
    await mapNeed(pt.p, 22);
    const Q = []; for (let gy = -20; gy <= 20; gy++) for (let gx = -20; gx <= 20; gx++){ if (gx * gx + gy * gy > 400) continue; const p = {x:pt.p.x + gx, y:pt.p.y + gy}; try { if (isLand(p)) continue; const d = depthF(p); if (d >= 2 && d <= deep) Q.push(p); } catch (e){} }
    const luck0 = luck, take0 = takeStock, t0 = S.t; luck = () => 1; takeStock = () => {};
    const ms = [], mx = lepMix(pt.p);
    try { for (const m of [7, 8, 9]){ const H0 = (Date.UTC(2027, m - 1, 15, 8) - EPOCH) / 3.6e6; let best = 0, bd = 0;
        for (const p of Q){ const s = {kind:'teine', pot:'lep', n:100, a:p, b:p, tSet:Math.round(H0 * 60), acc:{}, dead:0, dry:true, cond:1, ...(old ? {} : {bait:'krabbe', depth:depthF(p)})};
          for (let h = 1; h <= 24; h++){ S.t = s.tSet + h * 60; soakHour(s, H0 + h); }
          const n = (s.acc.leppefisk || {}).n || 0; if (n > best){ best = n; bd = depthF(p); } }
        ms.push([Math.round(best * mx.kw), Math.round(best * mx.kn), Math.round(best), Math.round(bd)]); } }
    finally { luck = luck0; takeStock = take0; S.t = t0; }
    const ll = natLL(pt.p); res.push({nm, id:pt.id, lat:+ll.lat.toFixed(2), lon:+ll.lon.toFixed(2), hm:RU.lok[lokOfCell(pt.p).l] ? RU.lok[lokOfCell(pt.p).l].c : '?', n:Q.length, ms, kg:Math.round(ms.reduce((a, x) => a + x[0], 0) / ms.length), stk:Math.round(ms.reduce((a, x) => a + x[1], 0) / ms.length)}); }
  return res; }"""
async def main():
    names = sys.argv[1].split(',')
    rest = [a for a in sys.argv[2:] if not a.startswith('--') and a != 'old']
    q = float(rest[0]) if rest else None
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        pg = await br.new_page(viewport={'width': 800, 'height': 600})
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
        await boot(pg, URL)
        await pg.evaluate("S.mult = 1; S.settings.autoOn = false; if (typeof DYN !== 'undefined') DYN.on = false")
        print('q', await pg.evaluate('LPQ.q'), flush=True)
        for r in await pg.evaluate(JS, [names, q, 'old' in sys.argv]): print(json.dumps(r, ensure_ascii=False), flush=True)
        print('errs', errs[:3])
        await br.close()
asyncio.run(main())
