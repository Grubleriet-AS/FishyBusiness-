"""The end of a tow between players (tilbakemelding #1416; ui/10o-ptow.js). Towed in to a plant, the boat was left lying behind the
helper off the quay in 'ptow', for a day: the helper's tow_done never reached the server, nothing let go of the tow on the side of the one
towed, and the rescue boat she called was taken back into the tow at the next poll. Checks: the rescue boat called under tow stays
called and the tow is let go; a helper lying still in a harbour ends the tow there (the boat moored, diesel to be had); a helper lying
still at sea for 20 minutes lets go of the line; and a helper moored with the tow still on sends tow_done again. A mock stands in for
the database. Prints OK or FEIL per check."""
from _env import GAME, boot
import asyncio, json
from playwright.async_api import async_playwright

ok = lambda c: 'OK  ' if c else 'FEIL'


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--disable-gpu-compositing'])
        pg = await br.new_page(viewport={'width': 1000, 'height': 700}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg)
        r = await pg.evaluate("""(async () => { const R = {}, b = S.boat, calls = [], wait = ms => new Promise(f => setTimeout(f, ms));
          const real = cloudRpc, c0 = {on:CLOUD.on, user:CLOUD.user}; let mine = null;
          window.cloudRpc = async (fn, a) => { calls.push([fn, a]); if (fn === 'tow_mine') return mine; if (fn === 'tow_open') return [];
            if (fn === 'tow_cancel') return 'ok'; if (fn === 'tow_done') return {ok:true, pay:true}; return null; };
          CLOUD.on = true; CLOUD.user = {id:'user_x'}; S.tut = 0; const poll = async () => { PTOW._P.busy = false; PTOW.tick(); await wait(120); };
          const under = (id, o) => { S.ptowH = null; b.status = 'ptow'; b.port = null; b.tow = null; S.plan = null;
            S.ptow = {id, t0:Date.now() - 30 * 60000, st:'tow', took:Date.now() - 25 * 60000}; mine = {id, role:'needer', st:'tow', other:o}; };
          // ---- under tow at sea, the helper under way: the rescue boat called from the Redning app stays called
          const fp = portById('finnsnes').p, at = {x:fp.x + 2, y:fp.y + 1.5};
          b.pos = {x:at.x, y:at.y}; under(61, {user:'Ola', boat:'Fjordbris', x:at.x + 0.05, y:at.y, hd:Math.PI / 2, v:5, age:2});
          await poll(); R.towed = b.status === 'ptow';
          calls.length = 0; rescue(true); R.called = b.status; await poll();
          R.rescue = b.status === 'tow' && !!b.tow && !S.ptow && calls.some(c => c[0] === 'tow_cancel' && c[1].id === 61);
          b.tow = null; b.status = 'idle';
          // ---- the helper moored at the plant in Botnhamn and her tow_done was lost: the boat moors there in a couple of minutes
          const bp = portById('botnhamn').p; b.pos = {x:bp.x + 0.03, y:bp.y + 0.03};
          under(62, {user:'Ola', boat:'Fjordbris', x:bp.x + 0.005, y:bp.y, hd:0, v:0, age:20}); await poll();
          R.stillWait = b.status === 'ptow';   // (not at once: the helper's own tow_done is waited for)
          if (S.ptow) S.ptow.still = Date.now() - 3 * 60000; await poll();
          R.harbour = b.status === 'port' && b.port === 'botnhamn' && !S.ptow; R.fuel = !!portById('botnhamn').fuel;
          // ---- the helper lies still at sea (gone from the game): after 20 minutes the line is let go, and the rescue boat can be called
          b.port = null; b.pos = {x:at.x, y:at.y}; under(63, {user:'Ola', boat:'Fjordbris', x:at.x + 0.05, y:at.y, hd:0, v:0, age:900});
          await poll(); if (S.ptow) S.ptow.still = Date.now() - 10 * 60000; await poll(); R.seaWait = b.status === 'ptow';
          if (S.ptow) S.ptow.still = Date.now() - 21 * 60000; calls.length = 0; await poll();
          R.sea = b.status === 'adrift' && !S.ptow && calls.some(c => c[0] === 'tow_cancel' && c[1].id === 63);
          // ---- the helper: moored with the tow on (her tow_done lost): sent again at the next poll
          S.ptow = null; b.status = 'port'; b.port = 'finnsnes'; b.pos = {x:fp.x, y:fp.y};
          S.ptowH = {id:64, st:'tow', vid:S.cur, x:at.x, y:at.y, user:'Kari', boat:'Nordlys'};
          mine = {id:64, role:'helper', st:'tow', other:{user:'Kari', boat:'Nordlys', x:fp.x, y:fp.y + 0.05, hd:0, v:0, age:5}};
          calls.length = 0; await poll(); await wait(120);
          R.helper = calls.some(c => c[0] === 'tow_done' && c[1].id === 64 && c[1].port === 'finnsnes') && !S.ptowH;
          window.cloudRpc = real; CLOUD.on = c0.on; CLOUD.user = c0.user; b.status = 'port'; b.port = 'finnsnes'; return R; })()""")
        print(json.dumps(r, ensure_ascii=False)[:1200])
        print(ok(r['towed'] and r['called'] == 'tow' and r['rescue']), 'under tow: the rescue boat called stays called, and the tow is let go on the server')
        print(ok(r['stillWait'] and r['harbour'] and r['fuel']), 'the helper lying still in a harbour: after a couple of minutes the boat lies moored there, where diesel is sold')
        print(ok(r['seaWait'] and r['sea']), 'the helper lying still at sea: after 20 minutes the line is let go, and the boat is adrift (the rescue boat can be called)')
        print(ok(r['helper']), 'the helper moored with the tow still on: tow_done is sent again')
        print('errors:', errs[:3]); await br.close()

asyncio.run(main())
