"""The three boats made for certain species (steg 272, 22.12.2026: teinekat, juksebat, garnsjark), bought and used as a player does, in
both formats: her card and sheet in the market with the picture, traded in for at her own price, and a trip from Finnsnes to the ground at her
own speed, an hour of jigging and home again with fish aboard (the other gear: the week's plans in docs/planer/nye-bater.md). Without 3D.
Pictures artsbater_<type>_<format>.png and artsbater_kjop_… (the contract, the boat at the quay) in tests/out. Prints OK or FEIL."""
import asyncio, json, os
from playwright.async_api import async_playwright
from _env import boot, OUT

ok = lambda c: 'OK  ' if c else 'FEIL'
PRIS = {'teinekat': 590000, 'juksebat': 2400000, 'garnsjark': 1650000}
SHEET = """(async t => { const b = S.boat; await mapNeed(PORTS.find(q => q.sted === 'verft').p, 14); S.fleet = [S.fleet[0]]; bindVessel(S.fleet[0]); b.type = 'skiff'; applyVessel(); const Y = PORTS.find(q => q.sted === 'verft');
  S.tut = 0; S.mult = 0; S.crew = []; S.hold = []; S.jobs = []; b.status = 'port'; b.port = Y.id; b.pos = {...Y.p}; S.order = null; S.cash = 5e6; S.fm = {n:10, last:-1, kr:2e5, b:true};
  if (S.sales.length < 3) S.sales = [{t:0, total:1}, {t:0, total:1}, {t:0, total:1}];
  const dr = () => document.getElementById('drawerBody'), tap = q => { const e = dr().querySelector(q); if (e) e.click(); return !!e; };
  DOCK.open('fartoy'); tap('[data-pa=mksel]:not([data-k])'); tap('[data-pa=mktab][data-s=open]');
  const c = dr().querySelector('.vcard[data-k=' + t + ']'), pic = !!(c && c.querySelector('svg polygon, img.vimg')); tap('[data-pa=mksel][data-k=' + t + ']'); const sh = dr().querySelector('.vsheet'), bt = dr().querySelector('[data-pa=buy][data-ti="1"]');
  return {pic, secs:sh ? sh.querySelectorAll('.vsec h5').length : 0, img:!!(sh && sh.querySelector('img, svg')), buy:!!bt && !bt.disabled, side:dr().scrollWidth > dr().clientWidth + 1,
    small:[...dr().querySelectorAll('button')].filter(e => e.offsetParent && e.getBoundingClientRect().height < 43).map(e => e.textContent.slice(0, 24))}; })"""
BUY = """(t => { const c0 = S.cash, dr = document.getElementById('drawerBody'), q = '[data-pa=buy][data-ti="1"]'; dr.querySelector(q).click(); const b2 = dr.querySelector(q); if (b2) b2.click(); DOCK.close();
  return {type:S.boat.type, paid:Math.round(c0 - S.cash), price:VESSELS[t].price, hold:BOAT.holdCap}; })"""
PLOT = """async ([t, g, fish]) => { await mapNeed(portById('finnsnes').p, 14); const b = S.boat, h = portById('finnsnes').p; b.type = t; applyVessel(); b.status = 'port'; b.port = 'finnsnes'; b.pos = {...h}; b.fuel = BOAT.fuelCap; b.gop = null; b.rig = 'juksa'; S.energy = 100; S.hold = []; S.equip.jukse = VESSELS[t].jukseMax;
  S.settings.autoOn = false; S.target = null; S.draft = [{...g, port:null, fish}, {x:h.x, y:h.y, port:'finnsnes', fish:0}]; routeChanged(); }"""
TRIP = """(async t => { doAct({dataset:{act:'start', ruok:'1', hzok:'1'}, disabled:false}); const b = S.boat, V = VESSELS[t], t0 = S.t; let v = 0, n = 0, kg = 0; const seen = []; for (; n < 900; n++){ for (let k = 0; !simAreaReady() && k < 200; k++){ await mapNeed(b.pos, 4); await new Promise(r => setTimeout(r, 20)); } step(); if (seen[seen.length - 1] !== b.status) seen.push(b.status); v = Math.max(v, b.status === 'sailing' ? b.v || 0 : 0); kg = Math.max(kg, holdTotal()); if (n > 30 && b.status === 'port') break; }
  return {seen, v:Math.round(v * 10) / 10, vc:V.vcruise, vmax:V.vmax, kg:Math.round(kg), plan:!!S.plan, log:b.port ? '' : S.log.slice(-3).map(e => e.no), min:Math.round(S.t - t0), port:b.port}; })"""
GROUND = {'x': 867.7466, 'y': 364.3926}   # (tests/trip2.py's ground outside Finnsnes)


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch()
        for f, (w, h) in {'liggende': (1280, 800), 'staaende': (800, 1280)}.items():
            pg = await br.new_page(viewport={'width': w, 'height': h}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e))); await boot(pg)
            for t, kr in PRIS.items():
                u = await pg.evaluate(SHEET, t); await pg.wait_for_timeout(900); await pg.screenshot(path=os.path.join(OUT, 'artsbater_%s_%s.png' % (t, f)))
                print(ok(u['pic'] and u['img'] and u['buy'] and u['secs'] >= 3 and not u['side'] and not u['small']), f, t, 'card with a picture, sheet, a button to buy, nothing too wide or too small', json.dumps(u, ensure_ascii=False))
                r = await pg.evaluate(BUY, t); print(ok(r['type'] == t and r['price'] == kr and 0 < r['paid'] < kr), f, t, 'traded in for: the price less the old boat', json.dumps(r))
                # (the contract comes a moment after the purchase: it must name this boat, and it is put away before the next one is bought)
                r = await (await pg.wait_for_function("(t => { const e = document.querySelector('#buyMoment .bm-sub'); return e && [e.textContent.includes(VESSELS[t].name.no), e.textContent]; })", arg=t, timeout=20000)).json_value()
                print(ok(r[0]), f, t, 'the contract names the boat', r[1])
                await pg.screenshot(path=os.path.join(OUT, 'artsbater_kjop_%s_%s.png' % (t, f))); await pg.evaluate("BUYM.close(true)")
                if f == 'staaende': continue
                # (first past the ground without a stop, for the speed: with a stop there the run is too short for the fast boat to reach hers)
                for fish in (0, 1):
                    await pg.evaluate(PLOT, [t, GROUND, fish]); await pg.wait_for_function("S.draft.every((w, i) => legReady(i ? S.draft[i - 1] : S.boat.pos, w))", timeout=30000)
                    r = await pg.evaluate(TRIP, t)
                    if fish: print(ok('fishing' in r['seen'] and r['port'] == 'finnsnes' and r['kg'] > 0), f, t, 'out to the ground, fish aboard, and home', json.dumps(r))
                    else: print(ok(r['port'] == 'finnsnes' and r['vmax'] * 0.9 <= r['v'] <= r['vmax'] * 1.01), f, t, 'out and home at her own top speed', json.dumps(r))
            print(ok(not errs), f, 'sidefeil', errs); await pg.close()
        await br.close()

asyncio.run(main())
