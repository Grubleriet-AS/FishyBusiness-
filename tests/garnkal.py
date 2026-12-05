"""Garnkal (steg 192, 03.12.2026; docs/planer/arter-i-sor.md «Breiflabb»): the calibration of SPECIES.breiflabb.k in
core/02-species-gear.js (q: the monkfish net's take, SELQ['garn:breiflabb'].breiflabb, 1 in the game, to try a scale). A string of 30 monkfish nets (360 mm) standing 48 hours at the best place within 20 km of a receiving harbour (sea
points on a 2 km grid, 20-400 m deep), no luck and nothing taken from the stock, on the 15th of the months asked: kg of anglerfish for
the string, the depth of the best place, and what else it took. Held against the landing notes' kilos per net landing for boats under
11 m (fiske-arter.json, the main area's month): one landing is one string of 30 nets hauled after two days, the game's assumption (the
notes have no count of nets or soak). --torsk: the same with a string of 30 cod nets (180 mm) for 24 hours, the anglerfish they take as
bycatch. Needs the whole coast in the build (release.py, game.py, node build.mjs). A measurement, run by hand; not in run.py's lists.
  python3 tests/garnkal.py "Ålesund,Bodø"              harbours by the start of their name
  python3 tests/garnkal.py "#07,#06,#00" [q]           every receiving harbour in those main areas, with the take set to q
  python3 tests/garnkal.py "#07" [q] --mnd 6,7,8,9,10  the months (default June-October)
"""
import asyncio, json, sys
from _env import GAME_TUT, boot
from playwright.async_api import async_playwright
URL = GAME_TUT + '#notut,no3d'
JS = r"""async ([names, q, ms, cod]) => {
  const key = cod ? 'garn' : 'garn:breiflabb'; if (q != null) SELQ[key].breiflabb = q;
  const res = [];
  // the notes: kg per net landing of boats under 11 m by main area and month (gear 0, length group 0), as breiflabbAv reads them
  const D = fkaData(), o = D.sp.breiflabb, M = D.meta, KG = {}, N = {};
  for (const [part, lok] of [['k', M.lok], ['h', M.hom]]) for (const [a, mm] of o[part]){ const h = lok[a].slice(0, 2); KG[h] = KG[h] || new Float64Array(12); N[h] = N[h] || new Float64Array(12);
    for (let m = 0; m < 12; m++){ const cl = mm[m]; for (let i = 0; i < cl.length; i += 3) if (cl[i] === 0){ KG[h][m] += cl[i + 1]; N[h][m] += cl[i + 2]; } } }
  const L = []; for (const nm of names){ if (nm[0] === '#'){ for (const x of PORTS) if (x.mottak && x.p){ const c = lokOfCell(x.p); if (c.l >= 0 && RU.lok[c.l].c.startsWith(nm.slice(1))) L.push(typeof x.name === 'string' ? x.name : x.name.no); } } else L.push(nm); }
  for (const nm of L){
    const pt = PORTS.find(x => x.mottak && x.p && (typeof x.name === 'string' ? x.name : x.name.no).toLowerCase().startsWith(nm.toLowerCase())); if (!pt){ res.push({nm, miss:1}); continue; }
    await mapNeed(pt.p, 22);
    const Q = []; for (let gy = -10; gy <= 10; gy++) for (let gx = -10; gx <= 10; gx++){ if (gx * gx + gy * gy > 100) continue; const p = {x:pt.p.x + 2 * gx, y:pt.p.y + 2 * gy}; try { if (isLand(p)) continue; const d = depthF(p); if (d >= 20 && d <= 400) Q.push(p); } catch (e){} }
    const luck0 = luck, take0 = takeStock, t0 = S.t; luck = () => 1; takeStock = () => {};
    const hm = RU.lok[lokOfCell(pt.p).l] ? RU.lok[lokOfCell(pt.p).l].c.slice(0, 2) : '?', out = [];
    try { for (const m of ms){ const H0 = (Date.UTC(2027, m - 1, 15, 8) - EPOCH) / 3.6e6; let best = 0, bd = 0, other = '';
        for (const p of Q){ const e = {x:p.x + 0.9, y:p.y}, s = {kind:'garn', ty:cod ? 'bunn' : 'breiflabb', mesh:cod ? 180 : 360, n:30, a:p, b:e, tSet:Math.round(H0 * 60), acc:{}, dry:true, cond:1};
          for (let h = 1; h <= (cod ? 24 : 48); h++){ S.t = s.tSet + h * 60; soakHour(s, H0 + h); }
          const k = (s.acc.breiflabb || {}).kg || 0; if (k > best){ best = k; bd = depthF(p); other = Object.entries(s.acc).filter(([sp, A]) => sp !== 'breiflabb' && A.kg >= 1).map(([sp, A]) => sp + ' ' + Math.round(A.kg)).join(', '); } }
        const nk = N[hm] && N[hm][m - 1] ? Math.round(KG[hm][m - 1] / N[hm][m - 1]) : 0;
        out.push([m, Math.round(best), nk, Math.round(bd), other]); } }
    finally { luck = luck0; takeStock = take0; S.t = t0; }
    const ll = natLL(pt.p); res.push({nm, lat:+ll.lat.toFixed(2), lon:+ll.lon.toFixed(2), hm, n:Q.length, ms:out}); }
  return res; }"""
async def main():
    names = sys.argv[1].split(',')
    args = sys.argv[2:]; cod = '--torsk' in args
    ms = [6, 7, 8, 9, 10]
    if '--mnd' in args: ms = [int(x) for x in args[args.index('--mnd') + 1].split(',')]
    rest = [a for i, a in enumerate(args) if not a.startswith('--') and (i == 0 or args[i - 1] != '--mnd')]
    q = float(rest[0]) if rest else None
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        pg = await br.new_page(viewport={'width': 800, 'height': 600})
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
        await boot(pg, URL)
        await pg.evaluate("S.mult = 1; S.settings.autoOn = false; if (typeof DYN !== 'undefined') DYN.on = false")
        print('take', await pg.evaluate("[SELQ['garn:breiflabb'].breiflabb, SELQ.garn.breiflabb]"), 'cod nets' if cod else 'monkfish nets', 'months', ms)
        print('# [month, kg anglerfish best place, notes kg per landing <11 m in the main area, depth, the rest]')
        for r in await pg.evaluate(JS, [names, q, ms, cod]): print(json.dumps(r, ensure_ascii=False), flush=True)
        print('errs', errs[:3])
        await br.close()
asyncio.run(main())
