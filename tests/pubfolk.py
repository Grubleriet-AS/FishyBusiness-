"""Puben 2 P2 (docs/planer/puben-2.md; Jonas 02.12.2026: «se hverandre i puben med navn over figuren», V4 A: the player's name over the
figure and the boat's under it): the players see each other in the pub, through the real-time relay (tools/server/rt/server.mjs, the
real one on this machine, as rttest.py) and the state byte 11 a game sends while its pub is open (ui/10h-world.js RT_ST, rtPubIds).

- The game (one page, signed in, in port at 19:00) opens the pub: its reports to the others say «in the pub» (11) and nothing more, and
  say «in port» (3) again when it leaves.
- Another player (a small client in Python, as rttest.py) in the same harbour says «in the pub»: the page draws her figure on a free seat
  in the room (ui/09b-pub.js PL), with her player name over it and her boat's name under it, both from the database's list (pos_world), and
  «I kveld» has her first, marked «i puben».
- A guest saying «in the pub» is drawn for no one (the relay passes a guest's boat to no one, as pos_world).
- She leaves the pub (back to 3): her figure and her name go within a few seconds.
- Pictures in both formats with her at the stool next to the player's (pub_folk_liggende.png, pub_folk_staaende.png).
Prints OK or FEIL."""
import asyncio, json, time
from playwright.async_api import async_playwright
from _env import boot
from rttest import relay_start, ticket, WS, Sender, STUB, check, stats

async def main():
    relay = relay_start()
    try:
        async with async_playwright() as p:
            br = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-gpu-compositing'])
            ctx = await br.new_context(viewport={'width': 1280, 'height': 800}); pg = await ctx.new_page(); errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)))
            await pg.add_init_script(STUB)
            W = {'at': None}
            replies = {'tm_hello': {'consent': True, 'owned': []}, 'save_get': 'null', 'save_put2': {'ok': True, 'saved_at': '2026-12-02T10:00:00+00:00'}}

            def peers():
                if not W['at']: return []
                x, y = W['at']
                return [{'id': 'c1c1c1c1c1', 'boat': 'Havbris', 'vtype': 'skiff', 'x': x, 'y': y, 'hd': 0, 'v': 0, 'st': 'port', 'age': 0, 'user': 'Kari Kyst', 'fs': 0, 'lk': ''}]

            async def handle(route):
                fn = route.request.url.rsplit('/', 1)[-1]
                if fn == 'rt_ticket': return await route.fulfill(status=200, content_type='application/json', body=json.dumps(ticket('bbbbbbbbbb')))
                if fn in ('pos_world', 'pos_near'): return await route.fulfill(status=200, content_type='application/json', body=json.dumps(peers()))
                r = replies.get(fn, 404 if fn in ('save_put3', 'save_head', 'save_put4', 'save_claim', 'save_beat') else '')
                if r == 404: return await route.fulfill(status=404, content_type='application/json', body='{"code":"PGRST202"}')
                await route.fulfill(status=200, content_type='application/json', body=r if isinstance(r, str) else json.dumps(r))
            await pg.route('https://sb.test/**', handle)
            await boot(pg)
            await pg.evaluate("""(() => { S.tut = 0; S.cash = 50000; S.t = Math.round((Date.UTC(2027, 2, 3, 19) - EPOCH) / 6e4);
              const q = portById(S.boat.port) || PORTS.find(x => x.mottak); S.boat.status = 'port'; S.boat.port = q.id; S.boat.pos = {...q.p}; renderActs(); })()""")
            await pg.wait_for_function("typeof RT !== 'undefined' && RT.st === 'open'", timeout=30000)
            pt = await pg.evaluate("(() => { const q = portById(S.boat.port); return [q.p.x, q.p.y]; })()")
            W['at'] = (pt[0] + 0.05, pt[1] + 0.03)
            await pg.evaluate("worldTick()"); await pg.wait_for_timeout(800)

            # another player in the same harbour, in the pub; a guest beside her, also «in the pub»
            K = WS(ticket('c1c1c1c1c1')); ks = Sender(K, lambda t: (11, 0, W['at'][0], W['at'][1], 0), hz=1); ks.start()
            G = WS(ticket('9999999999', g=1)); gs = Sender(G, lambda t: (11, 0, pt[0] + 0.02, pt[1], 0), hz=1); gs.start()

            n0 = len(K.entries())
            await pg.evaluate("doAct({dataset:{act:'pub'}, disabled:false})")
            await pg.wait_for_function("PUB3.isOpen()", timeout=20000)
            await pg.wait_for_timeout(3500)
            mine = [e for e in K.entries()[n0:] if e[0] == 'bbbbbbbbbb']
            check(mine and mine[-1][1] == 11 and all(e[2] == 0 for e in mine[-2:]), "the game's own reports say «in the pub» (11) while the pub is open, still lying in port", [e[1] for e in mine][-6:])

            await pg.wait_for_function("PUB3.players && PUB3.players.some(q => q.id === 'c1c1c1c1c1' && q.mesh)", timeout=15000)
            pl = await pg.evaluate("PUB3.players")
            seat = await pg.evaluate("PUB3.seats[0]")
            # look at the stool left of the player's, where the first player sits
            await pg.evaluate("""(() => { const A = PUB3.anchors, E = A.eye, h = PUB3.players[0].head, dx = h[0] - E[0], dy = h[1] - 0.4 - E[1], dz = h[2] - E[2];
              PUB3.look(Math.atan2(-dx, -dz), Math.atan2(dy, Math.hypot(dx, dz))); })()""")
            await pg.wait_for_timeout(1500)
            lab = await pg.evaluate("""(() => { const b = document.querySelector('#pub3 .pb-pl[data-p="c1c1c1c1c1"]'); if (!b) return null; const r = b.getBoundingClientRect();
              return {txt:b.textContent, name:(b.querySelector('b') || {}).textContent || '', boat:(b.querySelector('small') || {}).textContent || '', shown:b.style.display !== 'none' && r.width > 0, x:r.x + r.width / 2, y:r.bottom}; })()""")
            check(len(pl) == 1 and pl[0]['seat'] == 0 and pl[0]['mesh'], 'the other player in the pub is drawn on a free seat (the stool next to the player); the guest is drawn for no one', pl)
            check(lab and lab['shown'] and lab['name'] == 'Kari Kyst' and lab['boat'] == '«Havbris»', 'her player name stands over her figure and her boat\'s name under it', lab)
            # the label stands over her head on the screen (projected from the figure's head)
            hp = await pg.evaluate("PUB3.project(PUB3.players[0].head)")
            check(lab and hp and abs(lab['x'] - hp[0]) < 2 and abs(lab['y'] - hp[1]) < 2, 'the name is where her head is on the screen', {'label': lab and [round(lab['x']), round(lab['y'])], 'head': hp and [round(hp[0]), round(hp[1])]})
            ms = await pg.evaluate("""(() => { const t0 = performance.now(); let n = 0; return new Promise(r => { (function f(){ if (++n < 60) requestAnimationFrame(f); else r((performance.now() - t0) / 60); })(); }); })()""")
            print('MÅLT', json.dumps({'trekanter_per_figur': pl[0].get('tris'), 'ms_per_bilde_swiftshader': round(ms, 1)}, ensure_ascii=False))
            await pg.screenshot(path='pub_folk_liggende.png')
            await pg.set_viewport_size({'width': 800, 'height': 1280}); await pg.wait_for_timeout(1500)
            await pg.screenshot(path='pub_folk_staaende.png')
            await pg.set_viewport_size({'width': 1280, 'height': 800}); await pg.wait_for_timeout(600)

            here = await pg.evaluate("PUBSOC.here()")
            who = await pg.evaluate("(() => { PUB3.openSpot('who'); return document.querySelector('#pub3 .pb-panel').innerHTML; })()")
            check(here and here[0]['id'] == 'c1c1c1c1c1' and here[0]['pub'] and 'i puben' in who and 'Kari Kyst' in who, '«I kveld» has her first, marked «i puben»', here)
            await pg.evaluate("PUB3.openSpot('who')"); await pg.wait_for_timeout(200)
            await pg.evaluate("(() => { const b = document.querySelector('#pub3 .pb-panel [data-q=\"x\"]'); if (b) b.click(); })()")

            # she leaves the pub (back to «in port»): her figure and her name go
            ks.pose = lambda t: (3, 0, W['at'][0], W['at'][1], 0)
            await pg.wait_for_timeout(4500)
            gone = await pg.evaluate("({n:PUB3.players.length, lab:!!document.querySelector('#pub3 .pb-pl[data-p=\"c1c1c1c1c1\"]'), here:PUBSOC.here().map(q => [q.id, q.pub])})")
            check(gone['n'] == 0 and not gone['lab'] and gone['here'] == [['c1c1c1c1c1', False]], 'when she leaves the pub, her figure and her name go; her boat is still in the harbour in «I kveld»', gone)

            # the game leaves: its reports say «in port» again
            # (counted from before it closes: the report «in port» goes at once; the world's 3D view starting again slows the page's clock in SwiftShader)
            n1 = len(K.entries()); await pg.evaluate("PUB3.close()"); await pg.wait_for_timeout(4000)
            out = [e[1] for e in K.entries()[n1:] if e[0] == 'bbbbbbbbbb']
            check(out and out[-1] == 3, "out of the pub, the game's reports say «in port» (3) again", out[-4:])
            check(not errs, 'sidefeil', errs[:3])
            ks.run_ = False; gs.run_ = False; K.close(); G.close()
            await br.close()
    finally:
        relay.terminate()
        try: relay.wait(5)
        except Exception: relay.kill()

asyncio.run(main())
