from _env import GAME, ROUTES, boot
# Fleet phase 2: access rules at landing, two vessels on standing plans (Driftsplan 2) for a simulated week, the fleet buttons, and save/load.
import asyncio, json
from playwright.async_api import async_playwright

R = json.load(open(ROUTES))['4']
ok = lambda c: 'OK  ' if c else 'FEIL'

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        ctx = await b.new_context(viewport={'width':900,'height':800}); pg = await ctx.new_page()
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        dialogs = []
        async def on_dialog(d):
            dialogs.append(d.type)
            await (d.accept('Testbåt') if d.type == 'prompt' else d.accept())
        pg.on('dialog', lambda d: asyncio.ensure_future(on_dialog(d)))
        await boot(pg)

        # 1. landing with and without access
        land = await pg.evaluate("""(()=>{
          S.tut = 0; S.t = Math.round((Date.UTC(2028, 2, 7, 10) - EPOCH) / 6e4); S.cash = 5e6; S.crew = []; S.ops = null;
          const lic = O => ({id:O.id, hl:O.hl, cod:O.cod, hyse:O.hyse, sei:O.sei, kpk:O.kpk});
          const land = hold => { S.crew = []; S.boat.status = 'port'; S.boat.port = 'husoy'; S.boat.pos = {...portById('husoy').p};
            S.hold = hold.map(([sp, kg]) => ({sp, cls:SPECIES[sp].ref, kg, n:1, bled:true, iced:true, hr:0, fresh:95, gut:false, hook:true}));
            sell(); const q = quotaState(); return {acc:S.lastSale.acc, confKg:Math.round(S.lastSale.confKg * 10) / 10, torsk:Math.round(q.torsk), byCod:Math.round((q.byCod || 0) * 10) / 10, hyse:Math.round(q.hyse * 10) / 10}; };
          const mix = [['torsk', 100], ['hyse', 50], ['sei', 50], ['lange', 300]];
          const v1 = curVessel(), v2 = newVesselObj('snekke', 'finnsnes'), R = {};
          S.tripOwner = true; R.openOwner = land(mix);
          S.tripOwner = false; R.openOps = land(mix);
          withVessel(v2, () => { S.tripOwner = true; R.second = land(mix); quotaState().byCod = 1990; R.secondCap = land(mix); });
          R.openBefore = openVesselId();
          const v3 = newVesselObj('sjark', 'finnsnes', lic(LIC_OFFERS.find(o => o.id === 'h10')));
          R.openAfterLic = openVesselId();
          S.tripOwner = true; R.firstAfterLic = land(mix);
          withVessel(v3, () => { R.licensed = land(mix); });
          R.names = S.fleet.map(v => vget(v, 'boatName'));
          // clean up: back to one vessel
          S.fleet = [v1]; S.cur = v1.id; S.me = v1.id; S.quota = null;
          return R; })()""")
        print('landing:', json.dumps(land, ensure_ascii=False))
        print(ok(land['openOwner']['acc'] == 'open' and land['openOwner']['confKg'] == 0 and land['openOwner']['torsk'] == 100), 'open-group vessel, owner aboard: cod on the quota, nothing confiscated')
        print(ok(land['openOps']['acc'] == 'none' and land['openOps']['confKg'] == 150 and land['openOps']['byCod'] == 25), 'open-group vessel without the owner: 10 % bycatch, 150 kg confiscated, 25 kg cod as bycatch')
        print(ok(land['second']['acc'] == 'none' and land['second']['confKg'] == 150), 'second vessel: no access')
        print(ok(land['secondCap']['confKg'] == 165 and land['secondCap']['byCod'] == 2000), 'bycatch cod capped at 2 t a year')
        print(ok(land['openBefore'] == 'v1' and land['openAfterLic'] is None and land['firstAfterLic']['acc'] == 'none'), 'a closed-group vessel in the fleet takes away the open group')
        print(ok(land['licensed']['acc'] == 'lukket' and land['licensed']['confKg'] == 0 and land['licensed']['torsk'] == 100), 'closed-group vessel lands on its own quota')

        # 2. two vessels on standing plans for a simulated week
        week = await pg.evaluate("""(async ()=>{
          // a working day from Husøy (which has a fish plant): jig at the end of the local boats' route into Øyfjorden, land, and home
          S.t = Math.round((Date.UTC(2028, 4, 8, 0) - EPOCH) / 6e4); S.cash = 5e6; S.stock = initStock(); S.settings.autoW = 14;
          const rt = FLEET.find(f => f.home === 'husoy' && f.L < 15).rt[0], end = rt[rt.length - 1];
          const mk = () => plan2New({v:DRV3, home:'husoy', rig:'juksa', jig:true, places:[{id:'a', k:'juks', x:end[0], y:end[1]}], dep:5, wx:{wind:16, hs:3.5}, land:{mode:'near', port:null, when:'trip'}});   // (Driftsplan 2 since Ø12 C 08.11.2026)
          const hand = () => Object.assign(genCrew(), {bi:false, off:false}); const v1 = curVessel();
          // the first boat has room for one hand, so it runs the plan with you aboard, from home (Husøy: you rest in the boathouse between
          // the days; away from home with no rorbu and no bunk the plan waits for your rest, rightly); the second boat is the first with a
          // right that has room for a skipper and a mate (the snekke has room for one hand since the boats' crews were set; red from 10.11.2026)
          S.home = 'husoy'; S.crew = [hand()]; S.hold = []; S.boat.status = 'port'; S.boat.port = 'husoy'; S.boat.pos = {...portById('husoy').p}; S.boat.fuel = BOAT.fuelCap; S.boat.gear = true; S.me = v1.id;
          S.ops = mk(); const e1 = await new Promise(r => plan2Make(S.ops, r)); S.ops.on = true;
          const O = LIC_OFFERS.find(o => (VESSELS[o.ves].crewMax || 0) >= 2), v2 = newVesselObj(O.ves, 'husoy', {id:O.id, hl:O.hl, cod:O.cod, hyse:O.hyse, sei:O.sei, kpk:O.kpk});
          const o2 = withVessel(v2, () => { S.crew = [hand(), hand()]; setSkipper(S.crew[0].id); setMate(S.crew[1].id); S.boat.gear = true; return S.ops = mk(); });
          const e2 = await new Promise(r => withVessel(v2, () => plan2Make(o2, r))); o2.on = true;
          const log0 = S.log.length; let onLand = 0, maxAtSea = 0;
          for (let i = 0; i < 7 * 1440; i++){ DYN.on = false; step(); if (i % 10 === 0){ let n = 0; for (const v of S.fleet){ const b = vget(v, 'boat'); if (b.status !== 'port'){ n++; if (isLand(b.pos)) onLand++; } } maxAtSea = Math.max(maxAtSea, n); }
            if (i % 240 === 0) await new Promise(r => setTimeout(r, 0)); }
          const ev = S.log.slice(log0).map(e => e.no);
          const per = S.fleet.map(v => { const q = vget(v, 'quota') || {}, nm = vget(v, 'boatName'), o = vget(v, 'ops') || {}; return {id:v.id, name:nm, type:vget(v, 'boat').type, status:vget(v, 'boat').status, hold:Math.round((vget(v, 'hold') || []).reduce((a, x) => a + x.kg, 0)),
            torsk:Math.round(q.torsk || 0), byCod:Math.round(q.byCod || 0), conf:Math.round(q.conf || 0), trips:ev.filter(t => t.startsWith(nm + ': Kastet loss')).length, landed:(o.stats && o.stats.sum.trips) || 0, stop:o.stop || null}; });
          const v2log = ev.filter(t => t.startsWith(S.fleet[1] && vget(S.fleet[1], 'boatName') + ':') && /Kastet loss|Leverte|Fortøyd|Vinden/.test(t)).map(t => t.split(': ')[1].slice(0, 22)); return {e1, e2, v2log, per, onLand, maxAtSea, sample:ev.filter(t => /Kastet loss|Leverte|inndratt|på land/.test(t)).slice(0, 8)}; })""", R)
        print('week:', json.dumps(week, ensure_ascii=False))
        p1, p2 = week['per']
        print(ok(week['onLand'] == 0), 'no vessel on land during the week')
        print(ok(p1['trips'] > 0 and p2['trips'] > 0 and week['maxAtSea'] == 2), 'both vessels went out, at the same time')
        print(ok(p1['torsk'] == 0 and p1['landed'] > 0 and p2['landed'] > 0 and p2['torsk'] > 0 and p2['byCod'] == 0), 'quotas kept apart: the first boat has no access (the closed-group vessel in the fleet takes the open group), the second boat lands on its own quota')

        # 3. the fleet buttons, clicked for real
        btn = await pg.evaluate("""(()=>{
          const R = {}; const v1 = curVessel(), v2 = S.fleet[1]; S.cash = 5e6; R.v2 = v2.id;   // (her id: ids are not used again since steg 148, so not «v2» after the boats made above)
          for (const v of S.fleet) withVessel(v, () => { S.plan = null; S.ops && (S.ops.on = false); S.boat.status = 'port'; S.boat.port = 'finnsnes'; S.boat.pos = {...PORTS[0].p}; });
          PHONE.open('rederi'); const q = s => document.querySelector(s);
          q('[data-pa="vfollow"][data-id="' + v2.id + '"]').click(); R.follow = S.cur;
          R.hudRow = document.getElementById('hud').innerText.includes(S.boatName) && !document.getElementById('hud').innerText.includes('⚓');
          q('[data-pa="vboard"][data-id="' + v2.id + '"]').click(); R.board = S.me; R.hudAnchor = document.getElementById('hud').innerText.includes('⚓');
          q('[data-pa="vname"][data-id="' + v2.id + '"]').click(); return R; })()""")
        await pg.wait_for_timeout(300)
        # the change of boat that costs something (D4-2, 02.01.2027): a dialog before you go, with «Følg» first, and nothing done until you choose
        cost = await pg.evaluate("""(async ()=>{
          const R = {}, v1 = S.fleet[0], v2 = S.fleet[1], q = s => document.querySelector(s), on0 = v1.ops && v1.ops.on; R.v = [v1.id, v2.id]; withVessel(v1, () => { S.ops.on = true; }); S.energy = 20; PHONE.render();
          const tap = () => { q('[data-pa="p2-board"][data-id="' + v1.id + '"]').click(); }, at = () => [S.cur, S.me, q('#modal').hidden];
          tap(); R.asked = at(); R.txt = q('#modal .box').innerText; q('#modal [data-close]').click(); R.cancel = at();
          tap(); q('#bdFol').click(); R.follow = at(); PHONE.open('rederi'); tap(); R.stay = !q('#bdFol') && q('#modal .btn.primary').hasAttribute('data-close'); q('#bdGo').click(); R.go = at();
          withVessel(v1, () => { S.ops.on = on0; }); S.energy = 100; S.me = v2.id; if (S.cur !== v2.id){ storeVessel(curVessel()); bindVessel(v2); } refreshAll(); PHONE.open('rederi'); return R; })()""")
        print('change of boat:', json.dumps(cost, ensure_ascii=False)); c1, c2 = cost['v']
        print(ok(cost['asked'] == [c2, c2, False] and '20 %' in cost['txt'] and cost['cancel'] == [c2, c2, True]), 'a change that costs something is said first, and nothing is done when you cancel')
        print(ok(cost['follow'] == [c1, c2, True] and cost['stay'] and cost['go'] == [c1, c1, True]), 'follow: you stay aboard your own; take the helm: you go')
        btn2 = await pg.evaluate("""(()=>{
          const R = {name:S.boatName}; const q = s => document.querySelector(s), v1 = S.fleet[0], val = Math.round(vesselValue(v1) * 0.9), c0 = S.cash;   // «Selg nå» to the broker: 90 % (B4, 07.11.2026)
          PHONE.render(); q('[data-pa="vsell"][data-id="' + v1.id + '"]').click(); return Object.assign(R, {val, c0}); })()""")
        await pg.wait_for_timeout(300)
        btn3 = await pg.evaluate("""(([c0, val])=>{
          const R = {fleet:S.fleet.length, cashUp:Math.round(S.cash - c0) === val, got:Math.round(S.cash - c0), val, openNow:openVesselId(), me:S.me, cur:S.cur};
          // buy a skiff for the fleet from the market tab, with the real button
          // the market lists a card per boat; the buttons are on her sheet
          DOCK.open('fartoy:marked'); { const dr = document.getElementById('drawerBody'), tap = s => { const e = dr.querySelector(s); if (e) e.click(); }; tap('[data-pa=mksel]:not([data-k])'); tap('[data-pa=mktab][data-s=open]'); tap('[data-pa=mksel][data-k=skiff]'); }
          const bt = document.querySelector('[data-pa="buy"][data-ti="0"][data-k="skiff"]'); R.buyEnabled = !bt.disabled; bt.click(); { const b2 = document.querySelector('[data-pa="buy"][data-ti="0"][data-k="skiff"]'); if (b2) b2.click(); }
          R.after = S.fleet.map(v => vget(v, 'boatName') + ':' + vget(v, 'boat').type + ':' + vget(v, 'boat').port);
          // not aboard and no crew: the new skiff cannot leave
          const nv = S.fleet[S.fleet.length - 1]; R.depart = onVessel(nv, () => { S.crew = []; S.plan = {wps:[{...LG(1, 1), port:null, fish:0}], idx:0, speed:10}; return depart(); });
          return R; })""", [btn2['c0'], btn2['val']])
        print('buttons:', json.dumps([btn, btn2['name'], btn3], ensure_ascii=False))
        print(ok(btn['follow'] == btn['v2'] and btn['hudRow']), 'follow: the HUD shows the followed vessel, no anchor')
        print(ok(btn['board'] == btn['v2'] and btn['hudAnchor']), 'go aboard: the anchor shows')
        print(ok(btn2['name'] == 'Testbåt'), 'rename via prompt')
        print(ok(btn3['fleet'] == 1 and btn3['cashUp']), 'sell the other vessel now to Kystmegleren for 90 % of its value (B4)')
        print(ok(btn3['buyEnabled'] and len(btn3['after']) == 2 and btn3['depart'] is False), 'buy for the fleet, and a crewless vessel without you cannot leave')

        # 4. save and load with two vessels
        await pg.evaluate("save()")
        await pg.reload(); await pg.wait_for_function("typeof S !== 'undefined' && S && S.fleet && S.fleet.length > 0", timeout=60000); await pg.wait_for_timeout(300)
        rl = await pg.evaluate("JSON.stringify({fleet:S.fleet.map(v => vget(v, 'boatName')), me:S.me, cur:S.cur, bound:curVessel().boat === S.boat && curVessel().hold === S.hold})")
        print('after reload:', rl)
        r = json.loads(rl)
        print(ok(len(r['fleet']) == 2 and r['me'] == btn3['me'] and r['bound']), 'two vessels, the one you are aboard and the bound aliases survive a reload')

        # 5. a new build ordered for the fleet is added when the yard delivers
        order = await pg.evaluate("""(()=>{ S.cash = 2e7; S.order = null; for (const v of S.fleet) withVessel(v, () => { S.plan = null; S.boat.status = 'port'; S.boat.port = 'finnsnes'; });
          DOCK.open('fartoy:marked'); { const dr = document.getElementById('drawerBody'), tap = s => { const e = dr.querySelector(s); if (e) e.click(); }; tap('[data-pa=mksel]:not([data-k])'); tap('[data-pa=mktab][data-s=open]'); tap('[data-pa=mksel][data-k=sjarkny]'); }
          const n0 = S.fleet.length; (q => { document.querySelector(q).click(); const b2 = document.querySelector(q); if (b2) b2.click(); })('[data-pa="buy"][data-ti="0"][data-k="sjarkny"]'); const vid = S.order ? 'an order' : null;
          const nv = S.fleet[S.fleet.length - 1];
          return {n0, n1:S.fleet.length, vid, order:S.order, type:vget(nv, 'boat').type, port:vget(nv, 'boat').port, msg:S.msgs[S.msgs.length - 1].no}; })()""")
        print('new build:', json.dumps(order, ensure_ascii=False))
        print(ok(order['vid'] is None and order['n1'] == order['n0'] + 1 and order['type'] == 'sjarkny' and order['order'] is None), 'the new build joins the fleet at once, at the yard (no building time)')
        print('dialogs:', dialogs)
        print('errors:', errs[:4]); await b.close()
asyncio.run(main())
