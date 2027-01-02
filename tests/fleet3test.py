from _env import GAME, boot
# Fleet phase 3: the Company app with alerts, the vessel selector in the vessel apps, income per vessel and hourly work per vessel.
import asyncio, json
from playwright.async_api import async_playwright

ok = lambda c: 'OK  ' if c else 'FEIL'

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        pg = await b.new_page(viewport={'width':900, 'height':900})
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg)

        r = await pg.evaluate("""(async ()=>{
          const R = {}, q = s => document.querySelector(s), view = () => document.getElementById('phView').innerText;
          S.tut = 0; S.cash = 500000; S.t = Math.round((Date.UTC(2027, 5, 7, 10) - EPOCH) / 6e4);
          S.boatName = 'Havbris'; delete S.unnamed;   // a new game's boat is nameless until named (08-actions.js boatUnnamed)
          const v1 = curVessel(), v2 = newVesselObj('snekke', 'husoy');
          // something to report on each vessel
          S.boat.engH = 150; S.boat.svcAt = 0;
          withVessel(v2, () => { const c = Object.assign(genCrew(), {bi:false, off:false}); S.crew = [c]; S.boat.fuel = 10; S.ops = Object.assign(plan2New({v:DRV3, home:'husoy'}), {on:false, stop:{t:S.t, k:'roles', no:'Når du ikke er om bord, må både en skipper og en styrmann være utnevnt.', en:'When you are not aboard, both a skipper and a mate must be appointed.', fix:'mannskap'}}); });
          // the cod quota 95 % fished on the first vessel: a quiet line on her card, not an alert (Jonas 07.11.2026)
          const H0 = S.t / 60; R.acc = access(); quotaState().torsk = codLimitNow(H0) * 0.95;
          R.alerts = PHONE.alerts().map(a => a.id + ':' + a.k);
          PHONE.open('home'); const bd = [...document.querySelectorAll('.ph-app')].find(x => x.dataset.a === 'rederi'); R.badge = bd && bd.querySelector('.bd') ? bd.querySelector('.bd').textContent : null;
          // the Company app lists both vessels and the alerts
          PHONE.open('rederi'); R.cards = (view().match(/«/g) || []).length; R.hasFuel = view().includes('Lite drivstoff');
          R.quotaLine = view().includes('Torskekvoten 95 % fisket'); R.quotaAlert = view().includes('nesten brukt opp');
          // an alert opens the right app on the right vessel, without changing the vessel you follow
          const go = [...document.querySelectorAll('[data-pa="goto"]')].find(x => x.dataset.id === v2.id && x.dataset.a === 'drift'); go.click();
          R.goto = {app:DOCK.page, sel:PHONE.sel, cur:S.cur, crewShown:document.getElementById('drawerBody').innerText.includes('«' + vget(v2, 'boatName') + '»')};   // (the second vessel's own page: its name in the title; the Crew row went with Driftsplan 3, DP3-3)
          // equipment bought with the selector on the second vessel is fitted there (in the equipment shop, with her at its quay:
          // docs/handelssteder.md)
          const bu = PORTS.filter(p => p.sted === 'butikk').sort((x, y) => dist(x.p, v2.boat.pos) - dist(y.p, v2.boat.pos))[0]; await mapNeed(bu.p, 3); withVessel(v2, () => dock(bu.id));
          PHONE.open('utstyrb'); [...document.querySelectorAll('[data-pa="vsel"]')].find(x => x.dataset.id === v2.id).click();
          q('[data-pa="equip"][data-k="chirp"]').click(); q('[data-pa="equip"][data-k="chirp"]').click();
          R.equip = {v2jobs:(vget(v2, 'jobs') || []).map(j => j.kind + ':' + j.k), v1jobs:(S.jobs || []).map(j => j.kind + ':' + j.k), cur:S.cur, sel:PHONE.sel};
          // income per vessel
          withVessel(v2, () => { S.boat.status = 'port'; S.boat.port = 'husoy'; S.hold = [{sp:'sei', cls:1, kg:200, n:40, bled:true, iced:true, hr:0, fresh:95, gut:false, hook:true}]; S.tripOwner = true; sell(); });
          const last = S.sales[S.sales.length - 1]; R.sale = {v:last.v, total:last.total};
          PHONE.open('rederi'); R.incomeShown = view().includes(kr(last.total));
          // hourly work per vessel: the service reminder names the vessel
          withVessel(v2, () => { S.boat.engH = 400; S.svcTold = false; }); hourly();
          R.svcMsgs = S.msgs.filter(m => m.from === 'Verkstedet').map(m => m.no.slice(0, 40));
          return R; })()""")
        print(json.dumps(r, ensure_ascii=False))
        a = r['alerts']
        print(ok('v1:svc' in a and 'v2:fuel' in a and 'v2:ops' in a), 'alerts: service on the first vessel, low fuel and a stopped plan (no skipper and mate) on the second')
        print(ok(r['badge'] == str(len(a))), 'the Company icon shows the number of alerts')
        print(ok(r['cards'] >= 2 and r['hasFuel']), 'the Company app shows the fleet and the alerts')
        print(ok(r['acc'] != 'none' and not any(x.endswith(':quota') for x in a) and r['quotaLine'] and not r['quotaAlert']),
              'the cod quota 95 % fished is a line on the card, not an alert in «Trenger deg» or on the icon', [r['acc'], a])
        print(ok(r['goto']['app'] == 'drift' and r['goto']['sel'] == 'v2' and r['goto']['cur'] == 'v1' and r['goto']['crewShown']), 'an alert opens the Drift page in the drawer on the second vessel, following stays on the first')
        print(ok(r['equip']['v2jobs'] == ['fit:chirp'] and r['equip']['v1jobs'] == [] and r['equip']['cur'] == 'v1'), 'equipment bought with the selector goes to the selected vessel')
        print(ok(r['sale']['v'] == 'v2' and r['incomeShown']), 'the landing is booked on the vessel and shows as its income today')
        print(ok(any(m.startswith('«Kystværing»') for m in r['svcMsgs']) and any(m.startswith('«Havbris»') for m in r['svcMsgs'])), 'service reminders per vessel, with the vessel name')
        # a fault aboard the boat you follow, under way (Driftsplan 4 D4-1b no. 4): the game's own clock runs on, and she lies still between the
        # minutes too, with «Start igjen» in the Company app, tapped as the player does
        h = await pg.evaluate("""(async ()=>{
          const R = {}, wait = ms => new Promise(r => setTimeout(r, ms)), b = S.boat, c = PORTS.find(p => p.id === 'husoy').p; await mapNeed(c, 12); let leg = null;
          for (let r = 2; r < 9 && !leg; r += 0.5) for (let a = 0; a < 24 && !leg; a++){ const p = {x:c.x + Math.sin(a * Math.PI / 12) * r, y:c.y - Math.cos(a * Math.PI / 12) * r}, q = {x:p.x + Math.sin(a * Math.PI / 12) * 2, y:p.y - Math.cos(a * Math.PI / 12) * 2};
            try { if (!isLand(p) && depthF(p) > 40 && !groundCheck(p, q)) leg = [p, q]; } catch (e){} }
          if (!leg) return {leg:null}; DOCK.close(); S.ops = null; S.jobs = []; S.boat.svcAt = 400; b.fuel = BOAT.fuelCap;
          const off = m => Math.hypot(b.pos.x - m.x, b.pos.y - m.y) * 1000, at = () => ({x:b.pos.x, y:b.pos.y});
          Object.assign(b, {status:'sailing', port:null, anch:null, pos:leg[0], v:6, heading:Math.atan2(leg[1].x - leg[0].x, -(leg[1].y - leg[0].y))}); b.dyn = null; S.plan = {wps:[leg[1]], idx:0, speed:6}; S.me = S.cur;
          let m = at(); await wait(2500); R.sails = Math.round(off(m));
          const real = window.holdMinute; window.holdMinute = (H, p) => { if (S.boat === b){ S.cash -= 100; throw new Error('prøvefeil'); } return real(H, p); };
          const k0 = S.cash; for (let i = 0; i < 300 && !b.halt; i++) await wait(100); window.holdMinute = real; R.halt = !!b.halt; R.kr = k0 - S.cash;
          m = at(); const t0 = S.t, f0 = b.fuel; await wait(12000); R.minutes = S.t - t0; R.still = Math.round(off(m) * 10) / 10; R.pose = Math.round(Math.hypot(livePose(0.9).p.x - m.x, livePose(0.9).p.y - m.y) * 1000); R.fuel = f0 - b.fuel; R.says = statusText(); R.plan = !!S.plan;
          PHONE.open('rederi'); const e = document.querySelector('[data-pa="p2-wake"]'); R.button = !!e; if (e) e.click(); m = at(); await wait(2500); R.again = Math.round(off(m)); R.wake = !b.halt;
          return R; })()""")
        print(json.dumps(h, ensure_ascii=False))
        print(ok(h.get('sails', 0) > 5 and h['halt'] and h['kr'] == 100), 'a fault under way after a payment: she is laid at rest, and it is drawn once')
        print(ok(h['minutes'] > 0 and h['still'] == 0 and h['pose'] == 0 and h['fuel'] == 0), 'the clock runs on, and she lies still, in the boat model and on the chart, and burns nothing')
        print(ok('i ro' in h['says'] and h['plan'] and h['button']), 'the status line says so, and the Company app has «Start igjen»')
        print(ok(h['wake'] and h['again'] > 5), 'started again, she sails on along the same route')
        print('errors:', errs[:4]); await b.close()
asyncio.run(main())
