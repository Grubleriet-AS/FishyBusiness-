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
            W = {'at': None, 'chat': [], 'said': [], 'rep': [], 'block': []}
            replies = {'tm_hello': {'consent': True, 'owned': []}, 'save_get': 'null', 'save_put2': {'ok': True, 'saved_at': '2026-12-02T10:00:00+00:00'}}

            def peers():
                if not W['at']: return []
                x, y = W['at']
                return [{'id': 'c1c1c1c1c1', 'boat': 'Havbris', 'vtype': 'skiff', 'x': x, 'y': y, 'hd': 0, 'v': 0, 'st': 'port', 'age': 0, 'user': 'Kari Kyst', 'fs': 0, 'lk': ''}]

            async def handle(route):
                fn = route.request.url.rsplit('/', 1)[-1]
                if fn == 'rt_ticket': return await route.fulfill(status=200, content_type='application/json', body=json.dumps(ticket('bbbbbbbbbb')))
                if fn in ('pos_world', 'pos_near'): return await route.fulfill(status=200, content_type='application/json', body=json.dumps(peers()))
                # the pub's chat (supabase/migrations/20261203100000_pub_chat.sql): what the server would answer
                if fn in ('pub_chat_get', 'pub_say', 'pub_chat_report', 'pub_block'):
                    a = json.loads(route.request.post_data or '{}')
                    if fn == 'pub_chat_get': r = {'lines': [x for x in W['chat'] if x['id'] > (a.get('after') or 0)], 'gone': W.get('gone', [])}
                    elif fn == 'pub_say':
                        W['said'].append(a); r = {'ok': False, 'why': 'filter', 'what': 'contact'} if 'snap' in a.get('body', '') else {'ok': True, 'id': 100 + len(W['said'])}
                        if r['ok']: W['chat'].append({'id': r['id'], 'from': 'bbbbbbbbbb', 'user': 'Meg', 'body': a.get('body'), 'age': 0, 'me': True})
                    elif fn == 'pub_chat_report': W['rep'].append(a); r = 'ok'
                    else: W['block'].append(a); r = 'ok'
                    return await route.fulfill(status=200, content_type='application/json', body=json.dumps(r))
                if fn == 'pub_blocks':
                    return await route.fulfill(status=200, content_type='application/json', body=json.dumps([{'who': b['who'], 'user': 'Kari Kyst'} for b in W['block'] if b.get('on_')]))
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

            # the pub is the place's: a player 1 km off whose nearest port is another place (Olderdalen and Rotsund, 1.9 km apart) is not in it
            sep = await pg.evaluate("""(() => { const pt = portById(S.boat.port), other = PORTS.find(q => q.id !== pt.id && (q.place || q.name) !== (pt.place || pt.name));
              const x = pt.p.x + 0.7, y = pt.p.y + 0.7, np = nearestPort, R = {buf:[{t:0, st:'port', v:0, x, y, hd:0}], gone:false, seen:performance.now(), pub:true};
              RT.peers.set('d1d1d1d1d1', R); const same = rtPubIds(pt).includes('d1d1d1d1d1');
              nearestPort = p => (p.x === x ? other : np(p)); const apart = rtPubIds(pt).includes('d1d1d1d1d1'); nearestPort = np; RT.peers.delete('d1d1d1d1d1');
              return {same, apart}; })()""")
            check(sep['same'] and not sep['apart'], 'the pub is the place\'s: a player 1 km off is in it when her nearest port is the same place, and not when it is another place', sep)
            cap = await pg.evaluate("PUB3.playerCap")
            check(cap >= 2, 'at most as many players as the device carries (the cap, two fewer each time the frames are slow)', cap)
            here = await pg.evaluate("PUBSOC.here()")
            who = await pg.evaluate("(() => { PUB3.openSpot('who'); return document.querySelector('#pub3 .pb-panel').innerHTML; })()")
            check(here and here[0]['id'] == 'c1c1c1c1c1' and here[0]['pub'] and 'i puben' in who and 'Kari Kyst' in who, '«I kveld» has her first, marked «i puben»', here)
            await pg.evaluate("PUB3.openSpot('who')"); await pg.wait_for_timeout(200)
            await pg.evaluate("(() => { const b = document.querySelector('#pub3 .pb-panel [data-q=\"x\"]'); if (b) b.click(); })()")

            # ---- the chat (Jonas 03.12.2026, «Fritekst nå»): her line comes, stands as a bubble over her name, and 💬 counts it ----
            W['chat'].append({'id': 7, 'from': 'c1c1c1c1c1', 'user': 'Kari Kyst', 'body': 'Hei! Skål for fangsten!', 'age': 1, 'me': False})
            await pg.wait_for_function("document.querySelector('#pub3 .pb-pl[data-p=\"c1c1c1c1c1\"] .pb-say')", timeout=15000)
            bub = await pg.evaluate("(() => { const b = document.querySelector('#pub3 .pb-pl[data-p=\"c1c1c1c1c1\"] .pb-say'), c = document.querySelector('#pub3 [data-q=\"chat\"]'); return {say:b && b.textContent, btn:c && c.textContent}; })()")
            check(bub['say'] == 'Hei! Skål for fangsten!' and bub['btn'] == '💬 1', 'a line from one sitting in the pub stands as a bubble over her name, and 💬 counts it', bub)
            await pg.screenshot(path='pub_chat_boble.png')
            # the panel: her line, and Enter in the field sends mine to the pub's room
            await pg.evaluate("PUB3.openSpot('chat')"); await pg.wait_for_timeout(400)
            room = await pg.evaluate("PUBSOC.chatRoom()")
            await pg.fill('#pub3 .pb-chat-in', 'Torsken står ved Gryllefjord'); await pg.press('#pub3 .pb-chat-in', 'Enter'); await pg.wait_for_timeout(1500)
            lst = await pg.evaluate("(() => ({items:[...document.querySelectorAll('#pub3 .pb-chat li')].map(li => li.textContent.replace(/\\s+/g, ' ').trim()), val:document.querySelector('#pub3 .pb-chat-in').value, btn:document.querySelector('#pub3 [data-q=\"chat\"]').textContent}))()")
            check(W['said'] and W['said'][-1] == {'room': room, 'body': 'Torsken står ved Gryllefjord'} and room and lst['val'] == '' and any('Kari Kyst' in t and 'Skål' in t for t in lst['items'])
                  and any(t.startswith('Deg') and 'Gryllefjord' in t for t in lst['items']) and lst['btn'] == '💬',
                  'the chat panel has her line and mine; Enter sends it to the pub\'s room, the field is emptied, and nothing is unread', {'room': room, 'said': W['said'][-1:], 'list': lst})
            await pg.screenshot(path='pub_chat_liggende.png')
            await pg.set_viewport_size({'width': 800, 'height': 1280}); await pg.wait_for_timeout(1200); await pg.screenshot(path='pub_chat_staaende.png')
            await pg.set_viewport_size({'width': 1280, 'height': 800}); await pg.wait_for_timeout(600)
            # the server refuses a line (an app to talk elsewhere): the game says why and keeps the text in the field
            await pg.fill('#pub3 .pb-chat-in', 'snap meg'); await pg.press('#pub3 .pb-chat-in', 'Enter'); await pg.wait_for_timeout(1000)
            ref = await pg.evaluate("({val:document.querySelector('#pub3 .pb-chat-in').value, toast:(document.querySelector('#toast') || document.querySelector('.toast') || {}).textContent || ''})")
            check(ref['val'] == 'snap meg' and 'Telefonnummer' in ref['toast'], 'a line the server refuses stays in the field, and the game says why', ref)
            # report her line, then block her: the right calls, and her line is gone from my list
            await pg.click('#pub3 .pb-chat [data-q="cr:7"]'); await pg.wait_for_timeout(300)
            opts = await pg.evaluate("[...document.querySelectorAll('#pub3 .pb-rep button')].map(b => b.textContent)")
            await pg.click('#pub3 .pb-rep [data-q="crw:7:0"]'); await pg.wait_for_timeout(800)
            await pg.click('#pub3 .pb-chat [data-q="cr:7"]'); await pg.wait_for_timeout(300); await pg.click('#pub3 .pb-rep [data-q="cb:c1c1c1c1c1"]'); await pg.wait_for_timeout(800)
            left = await pg.evaluate("[...document.querySelectorAll('#pub3 .pb-chat li')].map(li => li.textContent).join(' | ')")
            check(opts[:4] == ['Plaging', 'Stygt språk', 'Seksuelt', 'Annet'] and any('Blokker' in o for o in opts) and W['rep'] == [{'line': 7, 'why': 0}]
                  and W['block'] == [{'who': 'c1c1c1c1c1', 'on_': True}] and 'Skål' not in left, 'a line is reported with a reason, and its writer blocked: her lines are gone from the list', {'opts': opts, 'rep': W['rep'], 'block': W['block'], 'left': left})
            # a line hidden since (by reports or the admin) goes from the list of one who has it; the blocked list has «Opphev»
            W['chat'].append({'id': 200, 'from': 'c2c2c2c2c2', 'user': 'Ola Hav', 'body': 'Godt levert i dag', 'age': 0, 'me': False})
            await pg.wait_for_function("[...document.querySelectorAll('#pub3 .pb-chat li')].some(li => li.textContent.includes('Godt levert'))", timeout=15000)
            # (with nobody else in the pub the chat is fetched every 10 s, ui/09c-pubsoc.js chatTick: wait as for the line coming, above)
            W['gone'] = [200]
            try: await pg.wait_for_function("![...document.querySelectorAll('#pub3 .pb-chat li')].some(li => li.textContent.includes('Godt levert'))", timeout=15000)
            except Exception: pass
            g2 = await pg.evaluate("({left:[...document.querySelectorAll('#pub3 .pb-chat li')].map(li => li.textContent).join(' | '), unb:!!document.querySelector('#pub3 [data-q=\"cub:c1c1c1c1c1\"]')})")
            check('Godt levert' not in g2['left'] and g2['unb'], 'a line hidden since goes from the list of one who already has it, and the blocked player stands with «Opphev»', g2)
            await pg.evaluate("(() => { const b = document.querySelector('#pub3 .pb-panel [data-q=\"x\"]'); if (b) b.click(); })()")

            # she leaves the pub (back to «in port»): her figure and her name go
            ks.pose = lambda t: (3, 0, W['at'][0], W['at'][1], 0)
            await pg.wait_for_timeout(4500)
            gone = await pg.evaluate("({n:PUB3.players.length, lab:!!document.querySelector('#pub3 .pb-pl[data-p=\"c1c1c1c1c1\"]'), here:PUBSOC.here().map(q => [q.id, q.pub])})")
            check(gone['n'] == 0 and not gone['lab'] and gone['here'] == [['c1c1c1c1c1', False]], 'when she leaves the pub, her figure and her name go; her boat is still in the harbour in «I kveld»', gone)

            # the game leaves: its reports say «in port» again
            # (counted from before it closes: the report «in port» goes at once; the world's 3D view starting again slows the page's clock in SwiftShader)
            n1 = len(K.entries()); await pg.evaluate("PUB3.close()")
            for _ in range(20):
                await pg.wait_for_timeout(500); out = [e[1] for e in K.entries()[n1:] if e[0] == 'bbbbbbbbbb']
                if out and out[-1] == 3: break
            check(out and out[-1] == 3, "out of the pub, the game's reports say «in port» (3) again", out[-4:])
            check(not errs, 'sidefeil', errs[:3])
            ks.run_ = False; gs.run_ = False; K.close(); G.close()
            await br.close()
    finally:
        relay.terminate()
        try: relay.wait(5)
        except Exception: relay.kill()

asyncio.run(main())
