"""«Tut» comes no sooner than the horn gets through (discord:69; ui/10n-hail.js, ui/10h-world.js): the server measures between the two
boats' last reports, up to a minute old while the relay is open, and the game shows both where they are now. With a mock server that
keeps the reports and measures as hail_send does: two boats closing in are within 1 nm on the chart, but not in the reports: no button,
and the world is asked for again (HAIL.stale); with the new reports the button is there and the horn gets through; two boats lying still
near each other ask for nothing more; a horn the server found too far can be tried again at once. Prints OK or FEIL."""
from _env import boot
import asyncio, json
from playwright.async_api import async_playwright

ok = lambda c: 'OK  ' if c else 'FEIL'


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--disable-gpu-compositing'])
        pg = await br.new_page(viewport={'width': 1000, 'height': 700}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg)
        r = await pg.evaluate("""(async () => { const R = {}, g = {...S.boat.pos}, real = cloudRpc, c0 = {on:CLOUD.on, user:CLOUD.user}, wait = ms => new Promise(f => setTimeout(f, ms));
          const srv = {me:null, her:null, sent:[]};   // the presence table: my report and hers
          window.cloudRpc = async (fn, a) => {
            if (fn === 'pos_put'){ srv.me = {x:a.x, y:a.y}; return null; }
            if (fn === 'pos_world2') return srv.her ? [['aaaaaaaaaa', 'Fjordbris', 'trebat', srv.her.x, srv.her.y, srv.her.hd, srv.her.v, srv.her.st, '', '', '', '', 'Ola', 0, (Date.now() - srv.her.at) / 1000]] : [];
            if (fn === 'hail_send'){ const d = Math.hypot(srv.me.x - srv.her.x, srv.me.y - srv.her.y), out = d > 1.852 * 1.1 ? 'far' : 'ok'; srv.sent.push(out); return out; }
            return null; };
          CLOUD.on = true; CLOUD.user = {id:'user_x'}; S.tut = 0;
          const I = (id, ic, no, en, o) => Object.assign({id, ic}, o || {}), shown = () => { const n = peerStates()[0]; return n ? dist(n.p, S.boat.pos) : null; };
          const stale = () => typeof HAIL.stale === 'function' ? HAIL.stale() : null, tut = () => HAIL.dockItem(I), press = async () => { const it = tut(); if (it) it.run(); await wait(60); return srv.sent.slice(); };
          const tick = async () => { WORLDP.busy = false; WORLDP.last = 0; await worldTick(); };
          // she comes towards this boat at 10 kn, her last report 40 s old and 2.6 km off: about 1.2 km off by now
          const spd = 10 * NM * GAME_RATE / 3600;
          srv.her = {x:g.x + 0.9 + spd * 40, y:g.y, hd:-Math.PI / 2, v:10, st:'sailing', at:Date.now() - 40000};
          await tick(); R.reported = +(srv.her.x - srv.me.x).toFixed(2); R.shown = +shown().toFixed(2);
          R.early = !!tut(); R.earlyStale = stale(); R.earlySent = await press();
          // her new report: the button, and the horn gets through
          HAIL._H.sent = {}; srv.sent.length = 0;
          srv.her = {x:g.x + 0.9, y:g.y, hd:-Math.PI / 2, v:10, st:'sailing', at:Date.now()}; await tick();
          R.now = !!tut(); R.nowStale = stale(); R.nowSent = await press();
          // both lying still in the same harbour: nothing more asked for
          srv.her = {x:g.x + 0.3, y:g.y, hd:0, v:0, st:'port', at:Date.now() - 50000}; await tick(); R.still = !!tut(); R.stillStale = stale();
          // the server finds her too far after all (she reported again since): the next press goes out, not «wait a little»
          HAIL._H.sent = {}; srv.sent.length = 0; srv.her = {...srv.her, x:g.x + 5}; HAIL.send(peerStates()[0], -1); await wait(60);
          srv.her = {...srv.her, x:g.x + 0.3}; HAIL.send(peerStates()[0], -1); await wait(60); R.retry = srv.sent.slice();
          // the game asks for the world again by itself while the reports are behind (worldStart's second tick), ten seconds after the last
          srv.her = {x:g.x + 0.9 + spd * 40, y:g.y, hd:-Math.PI / 2, v:10, st:'sailing', at:Date.now() - 40000}; PTRK.clear(); await tick();
          const asked = () => WORLDP.put !== p0; let p0 = WORLDP.put; R.autoStale = stale();
          worldStart(); await wait(1500); R.autoSoon = asked();
          p0 = WORLDP.put = Date.now() - 10500; await wait(1500); R.auto = asked();
          window.cloudRpc = real; CLOUD.on = c0.on; CLOUD.user = c0.user; PEERS.length = 0; R.none = stale(); return R; })()""")
        print(json.dumps(r, ensure_ascii=False))
        print(ok(r['shown'] < 1.852 and r['reported'] > 1.852 * 1.1 and not r['early'] and r['earlyStale'] is True and 'far' not in r['earlySent']),
              'near on the chart, not in the reports: no «Tut» the server would turn down, and the world is asked for again')
        print(ok(r['now'] and r['nowStale'] is False and r['nowSent'] == ['ok']), 'with the new reports «Tut» is there and gets through')
        print(ok(r['still'] and r['stillStale'] is False and r['none'] is False), 'lying still near each other, or with nobody near, nothing more is asked for')
        print(ok(r['autoStale'] and not r['autoSoon'] and r['auto']), 'the game reports and fetches anew by itself, at most every ten seconds', [r['autoSoon'], r['auto']])
        print(ok(r['retry'] == ['far', 'ok']), 'a horn that was too far can be tried again at once')
        print('errors:', errs[:3]); await br.close()

asyncio.run(main())
