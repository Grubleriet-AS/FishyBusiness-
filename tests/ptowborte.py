"""The boat in tow after her player has closed the game (tilbakemelding #2241; ui/10o-ptow.js). The server gives a player's boat for two
minutes after her last report, so the one towing saw neither the boat nor the line for the rest of the tow. Checks, with a mock for the
database: the boat is among the boats of the 3D view and the chart while she is heard, after she has gone quiet (the same look, astern of
the one towing), when the tow was made with her never heard, and no longer when she is heard again (once, not twice) or the tow is over;
she is no traffic to the rules of the road; and the 3D view draws her astern with the line. Prints OK or FEIL per check."""
from _env import GAME3D_MIN, boot
import asyncio, json
from playwright.async_api import async_playwright

ok = lambda c: 'OK  ' if c else 'FEIL'
# three places along the coast, in open water: south, mid and north (the report's, north of Magerøya)
PLACES = [(60.3, 4.3), (67.3, 13.0), (71.25, 25.9)]


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        pg = await br.new_page(viewport={'width': 400, 'height': 640}); errs = []; pg.set_default_timeout(200000)
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg, GAME3D_MIN)
        for lat, lon in PLACES:
            r = await pg.evaluate("""async ([lat, lon]) => { const R = {}, b = S.boat, q = P(lat, lon); await mapNeed(q, 2); S.tut = 0; S.plan = null;
              const real = cloudRpc, c0 = {on:CLOUD.on, user:CLOUD.user}, wait = ms => new Promise(f => setTimeout(f, ms));
              let mine = null; window.cloudRpc = async fn => fn === 'tow_mine' ? mine : fn === 'tow_hook' ? 'ok' : null; CLOUD.on = true; CLOUD.user = {id:'user_x'};
              const peer = () => ({id:'abc', boat:'Nordlys', vtype:'plastsjark', x:b.pos.x, y:b.pos.y + 0.05, hd:0, v:0, st:'ptow', user:'Kari', liv:'', at:Date.now()});
              const near = () => npcStates(S.t / 60).filter(n => n.player && dist(n.p, b.pos) < 0.2).map(n => ({id:n.id, name:n.name, vt:n.vtype, back:Math.round((n.p.y - b.pos.y) * 1000), skip:sjvSkip(n), is:n.id === S.ptowH.pid}));
              const hook = async () => { S.ptowH = {id:9, st:'come', x:b.pos.x, y:b.pos.y + 0.05, user:'Kari', boat:'Nordlys'}; PTOW.hook(); await wait(60); };
              b.type = 'teinekat'; b.status = 'idle'; b.port = null; b.pos = {...q}; b.heading = 0; b.v = 0;
              PEERS.length = 0; PEERS.push(peer()); await hook(); R.heard = near();
              PEERS.length = 0; R.quiet = near();
              PEERS.push(peer()); R.again = near();
              // the tow made with her gone from the game already, then heard again at the next poll
              S.ptowH = null; PEERS.length = 0; await hook(); R.never = near();
              PEERS.push(peer()); mine = {id:9, role:'helper', st:'tow', other:{user:'Kari', boat:'Nordlys', x:b.pos.x, y:b.pos.y + 0.05, age:3}};
              PTOW._P.busy = false; PTOW.tick(); await wait(80); R.back = near();
              // the tow over: nobody astern
              PEERS.length = 0; S.ptowH = null; R.over = npcStates(S.t / 60).filter(n => n.player).length;
              window.cloudRpc = real; CLOUD.on = c0.on; CLOUD.user = c0.user; return R; }""", [lat, lon])
            at = '%.1f N' % lat; one = lambda k: len(r[k]) == 1 and r[k][0]['is'] and r[k][0]['name'] == 'Nordlys'; print(at, json.dumps(r, ensure_ascii=False))
            print(ok(one('heard') and r['heard'][0]['vt'] == 'plastsjark'), at, 'the boat in tow is there while her player is in the game')
            print(ok(one('quiet') and r['quiet'][0]['vt'] == 'plastsjark' and 30 <= r['quiet'][0]['back'] <= 60 and r['quiet'][0]['skip']), at, 'her player has closed the game: still there astern, the same boat, and no traffic to steer for')
            print(ok(one('again') and r['again'][0]['id'] == 'pabc'), at, 'heard again: one boat, the real one')
            print(ok(one('never') and one('back') and r['back'][0]['id'] == 'pabc'), at, 'made fast with her player gone already: there, and the real one when she is heard')
            print(ok(r['over'] == 0), at, 'the tow over: nobody astern')
        # the 3D view at the last place, the boat gone quiet: drawn astern, with the line from the stern
        await pg.evaluate("() => { const b = S.boat; S.ptowH = {id:9, st:'tow', vid:S.cur, x:b.pos.x, y:b.pos.y, user:'Kari', boat:'Nordlys', pid:'pabc'}; PEERS.length = 0; if (!G3.isActive()) G3.show(true); }")
        await pg.wait_for_function('G3.isActive()'); await pg.wait_for_function('G3._debug.npcK.length > 0', timeout=90000) if r['quiet'] else await pg.wait_for_timeout(20000)
        k = await pg.evaluate("() => { G3._debug.cam.yaw = Math.PI + 0.45; G3._debug.cam.pitch = 0.35; return G3._debug.npcK; }"); await pg.wait_for_timeout(9000)
        print(ok(len(k) == 1 and k[0][2] is not None and k[0][2] < 90), 'the 3D view draws her astern', k)
        await pg.screenshot(path='ptowborte.png')
        print('errors:', errs[:3]); await br.close()

asyncio.run(main())
