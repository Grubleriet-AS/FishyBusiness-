"""The three boats made for certain species (steg 272, 22.12.2026: teinekat, juksebat, garnsjark), in both formats, for sale since 23.12.2026
(part 2; part 1 had them with VESSELS lock). Her model stays on the server until it is asked for (ui/11-boot.js askOnly). Bought and used as
a player does: her card and sheet in the market with the picture, «brukt» and not «kommer», in the handbook's table, traded in for at her
own price, and a trip from Finnsnes to the ground at her own speed, an hour of jigging and home again with fish aboard (the other gear: the
week's plans in docs/planer/nye-bater.md). Last, one of them locked again in the page, as the next new type is in its first release
(docs/systemer/baater.md «En ny båttype går ut i to slipp»): «kommer», no button to buy, 3D to look at, and the purchase refused if asked for
all the same. Without 3D. Pictures artsbater_<type>_<format>.png and artsbater_kjop_… (the contract, the boat at the quay) in tests/out.
Prints OK or FEIL. Seen red with the lock still on, 23.12.2026."""
import asyncio, json, os
from playwright.async_api import async_playwright
from _env import boot, HAV, OUT

ok = lambda c: 'OK  ' if c else 'FEIL'
PRIS = {'teinekat': 590000, 'juksebat': 2400000, 'garnsjark': 1650000}
KOMMER = ('snurrevad11', 'snurrevad15')   # locked in the game itself until steg 283 (the Danish seiners, steg 285a and 285b)
SHEET = """(async t => { const b = S.boat; await mapNeed(PORTS.find(q => q.sted === 'verft').p, 14); S.fleet = [S.fleet[0]]; bindVessel(S.fleet[0]); b.type = 'skiff'; applyVessel(); const Y = PORTS.find(q => q.sted === 'verft');
  S.tut = 0; S.mult = 0; S.crew = []; S.hold = []; S.jobs = []; b.status = 'port'; b.port = Y.id; b.pos = {...Y.p}; S.order = null; S.cash = 5e6; S.fm = {n:10, last:-1, kr:2e5, b:true};
  if (S.sales.length < 3) S.sales = [{t:0, total:1}, {t:0, total:1}, {t:0, total:1}];
  const dr = () => document.getElementById('drawerBody'), tap = q => { const e = dr().querySelector(q); if (e) e.click(); return !!e; };
  DOCK.open('fartoy'); tap('[data-pa=mksel]:not([data-k])'); tap('[data-pa=mktab][data-s=' + VESSELS[t].cls + ']');
  const c = dr().querySelector('.vcard[data-k=' + t + ']'), pic = !!(c && c.querySelector('svg polygon, img.vimg')); tap('[data-pa=mksel][data-k=' + t + ']'); const sh = dr().querySelector('.vsheet'), bt = dr().querySelector('[data-pa=buy][data-ti="1"]');
  return {tag:c ? c.textContent : '', se3d:!!dr().querySelector('[data-pa=mk3d][data-k=' + t + ']'), pic, secs:sh ? sh.querySelectorAll('.vsec h5').length : 0, img:!!(sh && sh.querySelector('img, svg')), buy:!!bt && !bt.disabled, side:dr().scrollWidth > dr().clientWidth + 1,
    small:[...dr().querySelectorAll('button')].filter(e => e.offsetParent && e.getBoundingClientRect().height < 43).map(e => e.textContent.slice(0, 24))}; })"""
# (the purchase asked for without the button, as an old page or a script would)
LAAST = """(t => { const c0 = S.cash, was = S.boat.type, tap = () => { const e = document.createElement('button'); e.dataset.pa = 'buy'; e.dataset.ti = '1'; e.dataset.k = t; document.getElementById('drawerBody').firstElementChild.appendChild(e); e.click(); if (e.isConnected) e.remove(); };
  tap(); if (S.boat.type === was) tap(); DOCK.close(); return {type:S.boat.type, was, cash:S.cash - c0}; })"""   # (twice: the first asks, the second buys. Seen to buy with the lock off, 22.12.2026)
BUY = """(t => { const c0 = S.cash, dr = document.getElementById('drawerBody'), q = '[data-pa=buy][data-ti="1"]'; dr.querySelector(q).click(); const b2 = dr.querySelector(q); if (b2) b2.click(); DOCK.close();
  return {type:S.boat.type, paid:Math.round(c0 - S.cash), price:VESSELS[t].price, hold:BOAT.holdCap}; })"""
PLOT = """async ([t, g, fish]) => { await mapNeed(portById('finnsnes').p, 14); const b = S.boat, h = portById('finnsnes').p; b.type = t; applyVessel(); b.status = 'port'; b.port = 'finnsnes'; b.pos = {...h}; b.fuel = BOAT.fuelCap; b.gop = null; b.rig = 'juksa'; S.energy = 100; S.hold = []; S.equip.jukse = VESSELS[t].jukseMax;
  S.settings.autoOn = false; S.target = null; S.draft = [{...g, port:null, fish}, {x:h.x, y:h.y, port:'finnsnes', fish:0}]; routeChanged(); }"""
TRIP = """(async t => { doAct({dataset:{act:'start', ruok:'1', hzok:'1'}, disabled:false}); const b = S.boat, V = VESSELS[t], t0 = S.t; let v = 0, n = 0, kg = 0; const seen = []; for (; n < 900; n++){ for (let k = 0; !simAreaReady() && k < 200; k++){ await mapNeed(b.pos, 4); await new Promise(r => setTimeout(r, 20)); } step(); if (seen[seen.length - 1] !== b.status) seen.push(b.status); v = Math.max(v, b.status === 'sailing' ? b.v || 0 : 0); kg = Math.max(kg, holdTotal()); if (n > 30 && b.status === 'port') break; }
  return {seen, v:Math.round(v * 10) / 10, vc:V.vcruise, vmax:V.vmax, kg:Math.round(kg), plan:!!S.plan, log:b.port ? '' : S.log.slice(-3).map(e => e.no), min:Math.round(S.t - t0), port:b.port}; })"""
# (asked about before her model is in, as the crew and the paint shop do, and again after. Seen red with what the kit gave kept (vesselFresh
# doing nothing): no net bin and no zones, 22.12.2026)
TIDLIG = """(async t => { const b = S.boat, was = b.type; b.type = t; applyVessel(); const g = () => { const G = geoOf(t); return G && ((G.kit || {}).garn || {}).at || (G ? 'uten garnplass' : null); };
  const r = {ute:glbWaits(t), for:g(), forCrew:CREW3D.on(), forSoner:Object.keys(glbZones(t)).join(''), forKart:deckMap(t).n}; for (let i = 0; i < 600 && glbWaits(t); i++) await new Promise(q => setTimeout(q, 50)); await new Promise(q => setTimeout(q, 50));
  r.garn = g(); r.crew = CREW3D.on() && !!((CREW3D._st.G || {}).kit || {}).garn; r.soner = Object.keys(glbZones(t)).join(''); r.kart = deckMap(t) ? deckMap(t).n : null; b.type = was; applyVessel(); return r; })"""
# (the handbook's table of the boats, longer with these three, scrolled up under the phone's title bar: what is seen in the bar is the bar, not
# the names of the boats over it, 23.12.2026; and the page opened from a link further down starts at its top, and
# the way back ends where the link was. Seen red before the two were put right: 1014 px down, two boats over the bar)
BOKA = """(async () => { const w = ms => new Promise(r => setTimeout(r, ms)); S.tut = 0; S.hb = {seen:{guide:1}, skip:{}, cur:null, at:Date.now()}; PHONE.show(true); PHONE.open('handbok'); for (let i = 0; i < 100 && !OPPSLAG.klar(); i++) await w(50);
  PHONE.dact('handbok', 'hbside', {id:'neste-baat'}); PHONE.render(); await w(200); const v = document.getElementById('phView'), l = [...v.querySelectorAll('[data-pa=hbside][data-id=baatene-side-om-side]')].pop(); const arter = /bestemte arter/.test(v.textContent);
  l.scrollIntoView({block:'center'}); await w(100); const ned = v.scrollTop; l.click(); await w(400); const topp = v.scrollTop, t = v.querySelector('.hb-tab'), bar = v.querySelector('.ph-top'), rader = t.querySelectorAll('tbody tr').length;
  const c = t.querySelector('tbody tr:nth-child(4) th').getBoundingClientRect(), b0 = bar.getBoundingClientRect(); v.scrollTop += c.top - b0.top - 8; await w(100);
  const b = bar.getBoundingClientRect(), k = t.querySelector('tbody th').getBoundingClientRect(), over = []; for (let y = b.top + 4; y < b.bottom - 2; y += 6) for (const x of [k.left + 6, k.left + k.width / 2, k.right - 6]){ const e = document.elementFromPoint(x, y); if (!e || !e.closest('.ph-top')) over.push((e && e.textContent || '').slice(0, 20)); }
  v.querySelector('.hb-up').click(); await w(300); const igjen = Math.abs(v.scrollTop - ned) < 2 && /bestemte arter/.test(v.textContent), r = {arter, ned:Math.round(ned), topp, igjen, rader, over:[...new Set(over)]}; PHONE.show(false); return r; })()"""
GROUND = {'x': 867.7466, 'y': 364.3926}   # (tests/trip2.py's ground outside Finnsnes)


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch()
        for f, (w, h) in {'liggende': (1280, 800), 'staaende': (800, 1280)}.items():
            pg = await br.new_page(viewport={'width': w, 'height': h}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e))); await boot(pg)
            await pg.evaluate("bootDataLate()"); await pg.wait_for_function("MODELS.done", timeout=120000)
            r = await pg.evaluate("ks => ({ute:Object.keys(VESSELS).filter(k => glbWaits(k)), bytes:ks.filter(k => DATAB.has('glb-' + k)), failed:MODELS.failed})", list(PRIS))
            print(ok(sorted(r['ute']) == sorted([*PRIS, *KOMMER, *HAV]) and not r['bytes'] and not r['failed']), f, 'every model is in but the three, the two Danish seiners and the ocean fleet, which nobody has asked for', json.dumps(r))
            r = await pg.evaluate(TIDLIG, 'garnsjark')
            print(ok(r['ute'] and r['for'] == 'uten garnplass' and not r['forSoner'] and r['garn'] != r['for'] and r['garn'][2] > 3 and r['crew'] and r['soner'] and r['kart'] != r['forKart']), f, 'what is asked about her while her model is on its way is not kept: her net bin, her deck and her paint zones are the model\'s', json.dumps(r))
            r = await pg.evaluate("async ks => { await Promise.all([glbWant(ks[0]), glbWant(ks[0]), glbWant(ks[1])]); glbAsk(ks[2]); glbAsk(ks[2]); for (let i = 0; i < 400 && glbWaits(ks[2]); i++) await new Promise(r => setTimeout(r, 50)); return ks.map(k => [k, glbWaits(k), glbHas(k)]); }", list(PRIS))
            print(ok(all(not w and h for _, w, h in r)), f, 'and in when they are asked for', json.dumps(r))
            r = await pg.evaluate("ks => ({locked:ks.filter(k => VESSELS[k].lock), broker:ks.filter(k => mbSellable(k)), rows:['no', 'en'].map(l => { const n = hbTabell('baater', l).rader.map(r => r[0]); return ks.filter(k => n.includes(VESSELS[k].name[l])).length; })})", list(PRIS))
            print(ok(not r['locked'] and len(r['broker']) == 3 and r['rows'] == [3, 3]), f, 'the three are for sale at the yard and between players, and stand in the handbook\'s table in both languages', json.dumps(r))
            r = await pg.evaluate(BOKA); print(ok(r['arter'] and r['ned'] > 0 and r['topp'] == 0 and r['igjen'] and r['rader'] >= 12 and not r['over']), f, 'the handbook: the page about the next boat has them, its link opens the table at the top, «Tilbake» goes to where the page stood, and the table goes under the title bar', json.dumps(r, ensure_ascii=False))
            for t, kr in PRIS.items():
                u = await pg.evaluate(SHEET, t); await pg.wait_for_timeout(900); await pg.screenshot(path=os.path.join(OUT, 'artsbater_%s_%s.png' % (t, f)))
                print(ok(u['pic'] and u['img'] and u['buy'] and 'brukt' in u['tag'] and 'kommer' not in u['tag'] and u['se3d'] and u['secs'] >= 3 and not u['side'] and not u['small']), f, t, 'card with a picture, sheet, a button to buy and one for 3D, nothing too wide or too small', json.dumps(u, ensure_ascii=False))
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
            await pg.evaluate("VESSELS.juksebat.lock = true")
            for t in ('juksebat', *KOMMER):
                u = await pg.evaluate(SHEET, t); r = await pg.evaluate(LAAST, t)
                print(ok(u['pic'] and 'kommer' in u['tag'] and u['se3d'] and u['secs'] >= 3 and not u['buy'] and (t == 'juksebat' or not (u['side'] or u['small']))), f, t, 'a type not for sale yet (lock): the card says so, the sheet shows her in 3D and has no button to buy', json.dumps(u, ensure_ascii=False))
                print(ok(r['type'] == r['was'] == 'skiff' and r['cash'] == 0), f, t, 'and the purchase is refused', json.dumps(r))
            print(ok(not errs), f, 'sidefeil', errs); await pg.close()
        await br.close()

asyncio.run(main())
