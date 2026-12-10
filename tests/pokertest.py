"""Puben 2 P3 (steg 194, docs/planer/puben-2.md; Jonas 02.12.2026 V1 C «Alle, spillkroner», V2 B «Ingen tak», 03.12.2026 «Spillkroner nå»):
Texas hold'em at the card table in the pub against Alf and Kåre, for game money from the current account (ui/09d-poker.js, the engine
core/09q-poker.js). Without 3D (LITE): the table opens on its own over the game (PKR.open), as it does from the pub's card players.

- An evening without the money for the table cannot be played: under 2 000 kr in the account, no buy-in and no sitting down.
- Ten hands with the seed, played through the buttons (call or check, a raise to the pot now and then, a fold now and then): every pot
  goes to the best hand among those who can win it (the engine's ranking checked again from the cards, the side pots from what each
  put in), no krone is made or lost in a hand, and her stack at the table moves with exactly what she won and lost.
- The account stands still while she plays and takes the sitting as one posting when she gets up: exactly what she won and lost.
- A page reloaded in the middle of a hand: the sitting is settled from the save the next time the game runs (what was in the pot of the
  hand not finished is lost, as a fold), so a reload never gives anything back.
- Each sitting is told to the server (poker_put, queued in the save as S.pk.q): the sitting's kroner, its hands and the harbour, sent
  when the game is signed in (the call stubbed here: no cloud in the tests), so the cash check can take the win as explained
  (tests/sqltest.py checks the server's side). No cap on the evening (Jonas 04.12.2026: «Ingen tak, endre sjekken»): a sitting after
  more than 30 000 kr won tonight is played. What the server believes of a pub, poker_port in the migration, is the three's 3 × PK.HAND.
- Table stakes (Jonas 09.12.2026): what an NPC has won stays in front of him into the next hand; nothing over 12 000 goes into a pocket.
  One who has doubled what he sat down with gets up between hands with it and is gone for the evening («Reiser seg ved 2×»).
- Every button 48 px or more, the buttons in the lower part of the screen (the thumb's reach), in both formats (pictures).
Prints OK or FEIL."""
import asyncio, json, os, re
from playwright.async_api import async_playwright
from _env import boot, GAME
ok = lambda c: 'OK  ' if c else 'FEIL'
def check(c, what, val=''): print(ok(c), what, json.dumps(val, ensure_ascii=False) if val != '' else '', flush=True)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

SETUP = """(cash => { S.tut = 0; S.cash = cash; S.t = Math.round((Date.UTC(2027, 2, 3, 19) - EPOCH) / 6e4); S.pk = null;
  const q = portById(S.boat.port) || PORTS.find(x => x.mottak); S.boat.status = 'port'; S.boat.port = q.id; S.boat.pos = {...q.p}; PKR.fast(true); return q.id; })"""
# the pots of a finished hand checked again from the cards: for each pot (from what each put in and who folded) the best hand among those
# who can win it, its winners and what each got; and that no krone was made or lost
VERIFY = """(() => { const st = PKR.state, n = st.order.length, sc = st.holes.map((h, i) => st.folded[i] ? -1 : POKER.eval7(h.concat(st.board)));
  const live = st.folded.map((f, i) => i).filter(i => !st.folded[i]), want = new Array(n).fill(0), pots = POKER.pots(st.total, st.folded);
  if (live.length === 1) want[live[0]] = st.total.reduce((a, b) => a + b, 0);
  else for (const p of pots){ const best = Math.max(...p.elig.map(i => sc[i])), w = p.elig.filter(i => sc[i] === best), each = Math.floor(p.amt / w.length); let odd = p.amt - each * w.length;
    const ord = w.sort((a, b) => ((a - st.dealer - 1 + n) % n) - ((b - st.dealer - 1 + n) % n)); for (const i of ord){ want[i] += each + (odd > 0 ? 1 : 0); if (odd > 0) odd--; } }
  return {won:st.won, want, same:JSON.stringify(st.won) === JSON.stringify(want), sum:[st.won.reduce((a, b) => a + b, 0), st.total.reduce((a, b) => a + b, 0)], show:st.show, live:live.length, pots:pots.length,
    me:st.won[0] - st.total[0], stack:st.stack, sess:st.sess, net:st.net, cash:S.cash, scoreOk:live.length < 2 || live.every(i => st.score[i] === sc[i])}; })()"""
SIZES = """(() => { const r = [], H = innerHeight; for (const b of document.querySelectorAll('#pk button')){ const q = b.getBoundingClientRect(); if (q.width && q.height) r.push({k:b.dataset.k, w:Math.round(q.width), h:Math.round(q.height), mid:+((q.top + q.height / 2) / H).toFixed(2)}); } return r; })()"""

async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        ctx = await br.new_context(viewport={'width': 800, 'height': 1280}); pg = await ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg, GAME + ',pkfast')

        # ---- no money, no evening ----
        await pg.evaluate(SETUP, 1500); await pg.evaluate("PKR.open()")
        r = await pg.evaluate("({why:PKR.why(), sit:document.querySelectorAll('#pk [data-k^=\"sit:\"]').length})")
        await pg.evaluate("PKR.sit(2000)"); r2 = await pg.evaluate("({on:PKR.state.on, cash:S.cash, sess:S.pk && S.pk.sess})")
        check(bool(r['why']) and r['sit'] == 0 and not r2['on'] and r2['cash'] == 1500 and not r2['sess'], 'with 1 500 kr in the account the table cannot be played: no buy-in, no sitting down, the account untouched', [r, r2])
        await pg.evaluate("PKR.leave()")

        # ---- ten hands with the seed, through the buttons ----
        cash0 = 50000; port = await pg.evaluate(SETUP, cash0); await pg.evaluate("PKR.open()")
        sz = await pg.evaluate(SIZES)
        check(any(b['k'] == 'sit:5000' for b in sz) and any(b['k'] == 'sit:all' for b in sz) and all(b['h'] >= 48 and b['w'] >= 48 for b in sz),
              'the buy-in: 2 000, 5 000, 10 000 or all of it (no cap), every button 48 px or more (portrait)', sz)
        await pg.screenshot(path='poker_sett_staaende.png')
        led0 = await pg.evaluate("(S.ledger || []).length")
        await pg.click('[data-k="sit:5000"]')
        hands, bad, cons, stackbad, cashmove, net, seen_show, seen_split, seen_side, acts, shots = 0, [], [], [], [], 0, 0, 0, 0, {}, 0
        prev_stack = 5000; rebuys = 0
        for k in range(600):
            st = await pg.evaluate("PKR.state")
            if st['done']:
                v = await pg.evaluate(VERIFY); hands += 1; net += v['me']
                if not v['same'] or not v['scoreOk']: bad.append(v)
                if v['sum'][0] != v['sum'][1]: cons.append(v['sum'])
                if v['stack'] != prev_stack + v['me'] or v['sess']['tbl'] != v['stack'] or v['net'] != net: stackbad.append([prev_stack, v['me'], v['stack'], v['sess'], v['net'], net])
                if v['cash'] != cash0: cashmove.append(v['cash'])
                seen_show += 1 if v['show'] else 0; seen_split += 1 if sum(1 for w in v['won'] if w > 0) > 1 else 0; seen_side += 1 if v['pots'] > 1 else 0
                prev_stack = v['stack']
                if hands == 3 and not shots:
                    await pg.screenshot(path='poker_hand_staaende.png'); await pg.set_viewport_size({'width': 1280, 'height': 800}); await pg.wait_for_timeout(300)
                    await pg.screenshot(path='poker_hand_liggende.png'); await pg.set_viewport_size({'width': 800, 'height': 1280}); shots = 1
                if hands >= 10: break
                if v['stack'] <= 0:   # (out: 5 000 more to the table, from what is not at the table already)
                    await pg.click('[data-k="next"]'); await pg.click('[data-k="re:5000"]'); prev_stack = 5000; rebuys += 1; continue
                await pg.click('[data-k="next"]'); continue
            if st['turn'] == 'me':
                g = st['legal']; n = sum(acts.values())
                if not shots and st['street'] >= 1 and 'portrait_turn' not in acts:
                    sz2 = await pg.evaluate(SIZES); acts['portrait_turn'] = 0
                    await pg.set_viewport_size({'width': 1280, 'height': 800}); await pg.wait_for_timeout(200); sz3 = await pg.evaluate(SIZES)
                    await pg.screenshot(path='poker_tur_liggende.png'); await pg.set_viewport_size({'width': 800, 'height': 1280}); await pg.wait_for_timeout(200)
                    await pg.screenshot(path='poker_tur_staaende.png')
                    keys = {'fold', 'call', 'check', 'raise'}
                    act2, act3 = [b for b in sz2 if b['k'] in keys], [b for b in sz3 if b['k'] in keys]
                    check(len(act2) >= 2 and all(b['h'] >= 48 and b['w'] >= 48 and b['mid'] > 0.75 for b in act2) and all(b['h'] >= 48 and b['w'] >= 48 and b['mid'] > 0.6 for b in act3),
                          'her turn: fold, check or call, raise, each 48 px or more, low on the screen in both formats (where the thumb reaches)', {'staaende': act2, 'liggende': act3})
                if n % 7 == 3 and g['canRaise']: key = 'raise'
                elif n % 11 == 5 and not g['canCheck']: key = 'fold'
                else: key = 'check' if g['canCheck'] else 'call'
                acts[key] = acts.get(key, 0) + 1
                await pg.click('[data-k="%s"]' % key)
            else:
                await pg.wait_for_timeout(40)
        check(hands == 10, 'ten hands played through the buttons', {'hands': hands, 'moves': acts, 'more to the table': rebuys})
        check(not bad, 'every pot to the best hand among those who could win it (the ranking checked again from the cards, the side pots from what each put in)', bad[:3] or {'showdowns': seen_show, 'split': seen_split, 'side pots': seen_side})
        check(not cons, 'no krone made or lost in a hand (what was won = what was put in)', cons[:3])
        check(not stackbad, 'her stack at the table moved with exactly what she won and lost, hand by hand, and stood in the save (S.pk.sess)', stackbad[:3] or {'net': net, 'stack': prev_stack})
        check(not cashmove, 'the account stood still while she played', cashmove[:3])
        q0 = await pg.evaluate("S.pk.q.length")
        await pg.click('[data-k="up"]'); await pg.wait_for_timeout(200)
        r = await pg.evaluate("({cash:S.cash, n:(S.ledger || []).length, last:(S.ledger || []).slice(-1)[0], pk:S.pk, on:PKR.state.on})")
        qq = r['pk']['q'][q0:] if r['pk'] else []
        check(len(qq) == 1 and qq[0]['kr'] == net and qq[0]['hands'] == 10 and qq[0]['port'] == port, 'the sitting waits in the save for the server: its kroner, its hands and the harbour (S.pk.q)', qq)
        # (the call to the server, stubbed: signed in, poker_put gets the sitting and the queue is empty)
        r2 = await pg.evaluate("""(async () => { const calls = [], was = [window.cloudRpc, CLOUD.on, CLOUD.user];
          window.cloudRpc = async (fn, a) => { calls.push([fn, a]); return {ok:true}; }; CLOUD.on = true; CLOUD.user = CLOUD.user || {id:'test'};
          try { await PKR.send(); } finally { window.cloudRpc = was[0]; CLOUD.on = was[1]; CLOUD.user = was[2]; }
          return {calls, left:S.pk.q.length}; })()""")
        check(r2['left'] == 0 and any(c[0] == 'poker_put' and c[1]['kr'] == net and c[1]['hands'] == 10 and c[1]['port'] == port for c in r2['calls']),
              'signed in, the sitting goes to the server (poker_put) and leaves the queue', r2)
        check(r['cash'] == cash0 + net and r['n'] == led0 + (1 if net else 0) and (not net or (r['last']['kr'] == net and r['last']['no'] == 'Poker på puben')) and not r['pk']['sess'] and not r['on'],
              'up from the table: the account took exactly what she won and lost, as one posting', {'net': net, 'cash': r['cash'], 'posting': r['last'] if net else None})

        # ---- a reload in the middle of a hand ----
        c1 = await pg.evaluate("S.cash"); await pg.evaluate("PKR.open()"); await pg.click('[data-k="sit:2000"]')
        for k in range(200):
            st = await pg.evaluate("PKR.state")
            if st['turn'] == 'me' and not st['done']: break
            if st['done']: await pg.click('[data-k="next"]')
            await pg.wait_for_timeout(40)
        await pg.click('[data-k="call"], [data-k="check"]'); await pg.wait_for_timeout(60)
        st = await pg.evaluate("PKR.state")
        # (what she has in front of her, as the save has it; the hand not finished, what she put in is lost)
        want = c1 + st['sess']['tbl'] - st['sess']['buy'] if not st['done'] else None
        await pg.evaluate("save()"); await pg.reload()
        await pg.wait_for_function("typeof SIMREADY !== 'undefined' && SIMREADY === true && typeof S !== 'undefined' && S && S.boat", timeout=120000)
        await pg.wait_for_timeout(2500)
        r = await pg.evaluate("({cash:S.cash, sess:S.pk && S.pk.sess, msg:(S.msgs || []).slice(-1)[0]})")
        check(want is not None and r['cash'] == want and not r['sess'],
              'a page reloaded in the middle of a hand: the sitting is settled from the save when the game runs again, what was in the pot lost (nothing back from a reload)', {'before': c1, 'want': want, 'cash': r['cash'], 'msg': (r['msg'] or {}).get('no', '')})

        # ---- no cap on the evening, and what the server believes of a pub ----
        await pg.evaluate(SETUP, 50000); await pg.evaluate("(() => { PKR.why(); S.pk.net = 60000; })()")
        r = await pg.evaluate("(() => { PKR.open(); PKR.sit(5000); const st = PKR.state, o = {why:PKR.why(), on:st.on, npc:st.order.reduce((a, id, k) => a + (id === 'me' ? 0 : st.stacks[k] + st.total[k]), 0), purse:PKR.state.pk.st}; PKR.leave(); return o; })()")
        check(not r['why'] and r['on'] and r['npc'] >= 8000, 'no cap on the evening: with 60 000 kr won tonight she sits down and the two bring what they have', r)
        # ---- table stakes (Jonas 09.12.2026, «ingen tak»): what an NPC has won stays in front of him, nothing goes into a pocket ----
        await pg.evaluate(SETUP, 50000); await pg.evaluate("PKR.open(); PKR.sit(5000)")
        for n in range(400):
            st = await pg.evaluate("({turn:PKR.state.turn, done:PKR.state.done})")
            if st['done']: break
            if st['turn'] == 'me': await pg.evaluate("PKR.play('fold')")
            await pg.wait_for_timeout(30)
        r = await pg.evaluate("""(() => { S.pk.st[S.boat.port].cards0 = 20000; document.querySelector('#pk [data-k="next"]').click(); const st = PKR.state, k = st.order.indexOf('cards0');
          const o = {alf:k >= 0 ? st.stacks[k] + st.total[k] : null, order:st.order}; PKR.leave(); return o; })()""")
        check(r['alf'] == 20000, 'table stakes: Alf with 20 000 kr in front of him takes all of it into the next hand (before: 12 000, the rest in his pocket)', r)
        # ---- one who has doubled what he sat down with gets up between hands with it (Jonas 09.12.2026, «Reiser seg ved 2×») ----
        await pg.evaluate(SETUP, 50000); await pg.evaluate("PKR.open(); PKR.why(); const st = S.pk.st[S.boat.port]; st.in = st.in || {}; st.cards0 = 30000; st.in.cards0 = 12000; st.cards1 = 8000; st.in.cards1 = 8000; PKR.sit(5000)")
        for n in range(400):
            st = await pg.evaluate("({turn:PKR.state.turn, done:PKR.state.done})")
            if st['done']: break
            if st['turn'] == 'me': await pg.evaluate("PKR.play('fold')")
            await pg.wait_for_timeout(30)
        r = await pg.evaluate("""(() => { const st = S.pk.st[S.boat.port], o = {alf:st.cards0, home:st.home || null, kare:st.cards1, msg:document.querySelector('#pk').innerText.includes('reiser seg fra bordet med'), tag:[...document.querySelectorAll('#pk .pk-tag[data-id=cards0] i')].map(e => e.textContent)};
          document.querySelector('#pk [data-k="next"]').click(); o.order = PKR.state.order; PKR.leave(); return o; })()""")
        check(r['alf'] == 0 and r['home'] and r['home'].get('cards0', 0) >= 24000 and 'cards0' not in r['order'] and r['msg'] and ('cards1' in r['order'] if r['kare'] > 0 else r['home'].get('cards1', 0) >= 16000),
              'Alf, who sat down with 12 000 and has 24 000 or more after a hand, gets up with it (the message says so) and is not dealt in again; Kåre plays on unless he too has doubled', r)
        # (the newest definition: Puben 2 P4 put Ottar at the table, 20261205100000_poker_bord.sql)
        sql = open(os.path.join(ROOT, 'supabase', 'migrations', '20261205100000_poker_bord.sql'), encoding='utf-8').read()
        m = re.search(r"function public\.poker_port\(\)[^$]*\$\$ select (\d+)::bigint", sql)
        k = await pg.evaluate("PKR.PK")
        check(bool(m) and int(m.group(1)) == 3 * k['HAND'] and 'pok' in sql and 'rest := rise - (land + led + pok + pkx + cap);' in sql,
              'the server believes of a pub what the three there can lose (poker_port = 3 × PK.HAND), and the cash check counts it', {'poker_port': int(m.group(1)) if m else None, 'HAND': k['HAND']})

        # ---- Puben 2 P4 (steg 196): four at the table, and the move to the table with players (a stand-in for the database) ----
        await pg.evaluate(SETUP, 50000)
        r = await pg.evaluate("(() => { PKR.open(); PKR.sit(5000); const st = PKR.state, o = {order:st.order, chairs:PKR.chairs(), view:PKR.view(), tags:[...document.querySelectorAll('#pk .pk-tag')].map(t => t.dataset.id)}; return o; })()")
        check('cards2' in r['order'] and r['chairs'] == [{'npc': 'cards0'}, {'me': True}, {'npc': 'cards1'}, {'npc': 'cards2'}] and r['view']['me'] == 1 and sorted(r['tags']) == ['cards0', 'cards1', 'cards2'],
              'four at the table: Ottar in the fourth chair, a tag for each of the three, the hands by chair', r)
        await pg.evaluate("PKR.leave()")
        # the stand-in: pk_here says someone wants to play once «want» is set; pk_sit seats her in chair 3 with Bjørn in chair 0 and Ottar
        # in chair 2, her turn; pk_act ends the hand; pk_leave pays out 7 000 (5 000 brought, 2 000 won); the ledger comes until done
        FAKE = """(() => { const F = window.__pk = {calls:[], rows:[], done:[], want:false, seated:false, hand:41, buy:0, me:3, acted:false};
          const seats = () => [{seat:0, mode:'table', user:'Bjørn', from:'b0b0b0b0b0', stack:6100, in:true}, ...(F.ottarUp ? [] : [{seat:2, mode:'npc', npc:'ottar', stack:9000, in:true}]),
            {seat:F.me, mode:'table', user:'Meg', from:'m0m0m0m0m0', me:true, stack:F.buy - 100, in:true}];
          const view = () => !F.seated ? {room:'x', live:false, seats:[{seat:0, mode:F.om || 'table', user:'Bjørn', from:'b0b0b0b0b0', stack:6000, in:false}], me:null}
            : {room:'x', hand:F.hand, live:true, done:F.acted, street:1, board:[48, 33, 22], dealer:0, toAct:F.acted ? -1 : F.me, left:F.acted ? null : 27, me:F.me, mine:[51, 47], curBet:100, minRaise:100,
               legal:F.acted ? null : {i:F.me, call:100, canCheck:false, minTo:200, maxTo:F.buy - 100, canRaise:true, pot:300},
               bets:[100, 0, 0, 0], total:[100, 0, 100, 100], folded:[false, false, false, false], allin:[false, false, false, false], inh:[true, false, true, true], stacks:[6000, 0, 9000, F.buy - 100],
               won:F.acted ? [0, 0, 0, 400] : null, score:null, pots:F.acted ? [{amt:400, win:[3], refund:false}] : null, shown:null, log:[{i:0, t:'raise', x:100, s:1}], seats:seats()};
          CLOUD.on = true; CLOUD.user = 'u1'; CLOUD.guest = false;
          window.cloudRpc = async (fn, a) => { F.calls.push([fn, a]);
            if (fn === 'pk_here') return {want:F.want, view:{seats:[{seat:F.hs == null ? 0 : F.hs, mode:F.hm || 'table', user:'Bjørn'}, {seat:1, mode:'local', me:true}]}};
            if (fn === 'pk_sit'){ F.seated = true; F.buy = a.buy; F.rows.push({id:900, kind:'buy', kr:-a.buy, room:a.room, data:{seat:F.me}}); return {ok:true, ledger:900, view:view()}; }
            if (fn === 'pk_state') return view();
            if (fn === 'pk_act'){ F.acted = true; return view(); }
            if (fn === 'pk_leave'){ if (F.seated){ F.seated = false; F.rows.push({id:901, kind:'out', kr:7000, room:a.room, data:{buy:5000, net:2000, hands:3, why:'up'}}); } return {ok:true}; }
            if (fn === 'pk_pending') return F.rows.filter(r => !F.done.includes(r.id));
            if (fn === 'pk_done'){ F.done.push(...a.ids); return null; }
            return {ok:true}; };
          return true; })()"""
        await pg.evaluate(SETUP, 50000); await pg.evaluate(FAKE)
        await pg.evaluate("(() => { PKR.open(); PKR.sit(5000); })()"); await pg.wait_for_timeout(300)
        r0 = await pg.evaluate("({here:__pk.calls.filter(c => c[0] === 'pk_here').length, dev:(__pk.calls.find(c => c[0] === 'pk_here') || [0, {}])[1].device, room:(__pk.calls.find(c => c[0] === 'pk_here') || [0, {}])[1].room})")
        await pg.evaluate("(() => { __pk.want = true; return PKR.here(true); })()"); await pg.wait_for_timeout(200)
        r1 = await pg.evaluate("({want:PKR.srv.want, note:(document.querySelector('#pk .pk-note') || {}).textContent || ''})")
        # (the hand played out by the buttons: then she moves)
        for _ in range(60):
            st = await pg.evaluate("({srv:PKR.srv.on, on:PKR.state.on, turn:PKR.state.turn, done:PKR.state.done})")
            if st['srv']: break
            if st['on'] and st['turn'] == 'me': await pg.evaluate("(() => { const g = PKR.state.legal; PKR.play(g && g.canCheck ? 'check' : 'call'); })()")
            await pg.wait_for_timeout(150)
        await pg.wait_for_timeout(400)
        stake = await pg.evaluate("(__pk.calls.find(c => c[0] === 'pk_sit') || [0, {}])[1].buy")
        r2 = await pg.evaluate("({srv:PKR.srv.on, sit:__pk.calls.filter(c => c[0] === 'pk_sit').length, cash:S.cash, srvSave:S.pk && S.pk.srv, put:__pk.calls.filter(c => c[0] === 'poker_put').length, ld:(S.pk.ld || []).slice(), tags:[...document.querySelectorAll('#pk .pk-tag b')].map(b => b.textContent), mine:document.querySelectorAll('#pk .pk-mine .pk-c').length, clock:(document.querySelector('#pk .pk-clock') || {}).textContent || '', chairs:PKR.chairs(), view:PKR.view()})")
        sz2 = await pg.evaluate(SIZES)
        await pg.screenshot(path='poker_spillere_staaende.png')
        cashA = await pg.evaluate("S.cash")
        check(r0['here'] >= 1 and len(r0['dev'] or '') >= 8 and r0['room'] and r1['want'] and 'Bjørn' in r1['note'] and r2['srv'] and r2['sit'] == 1 and stake and stake >= 2000 and r2['srvSave'] and r2['put'] >= 1,
              'alone at the table she holds her chair (pk_here, the device and the room); someone wants to play, the hand is played out, the sitting settled as before (poker_put) and she sits down at the players\' table with what was in front of her', {'r0': r0, 'r1': r1, 'stake': stake, 'r2': {k: r2[k] for k in ('srv', 'sit', 'srvSave', 'put', 'ld')}})
        check(r2['ld'] == [900] and any(t.startswith('Bjørn') for t in r2['tags']) and any(t.startswith('Ottar') for t in r2['tags']) and r2['mine'] == 2 and '27' in r2['clock'] and r2['chairs'][0] == {'from': 'b0b0b0b0b0', 'user': 'Bjørn', 'me': False} and r2['chairs'][2] == {'npc': 'cards2'} and r2['view']['me'] == 3,
              'at the players\' table: the buy-in in the account once (the ledger), Bjørn and Ottar round the table, her two cards, the clock, and the chairs for the pub', {k: r2[k] for k in ('ld', 'tags', 'mine', 'clock', 'chairs', 'view')})
        check(all(b['h'] >= 48 and b['w'] >= 48 for b in sz2) and any(b['k'] == 'call' for b in sz2) and all(b['mid'] > 0.55 for b in sz2 if b['k'] in ('fold', 'call', 'raise')), 'the buttons at the players\' table 48 px or more, in the thumb\'s reach (portrait)', sz2)
        await pg.click('[data-k="call"]'); await pg.wait_for_timeout(300)
        r3 = await pg.evaluate("({act:(__pk.calls.find(c => c[0] === 'pk_act') || [0, null])[1], msg:(document.querySelector('#pk .pk-msg') || {}).textContent || ''})")
        check(r3['act'] and r3['act']['mv'] == 'call' and r3['act']['hand'] == 41 and 'Du vinner' in r3['msg'], 'her move goes to the server with the hand\'s number, and the result is shown', r3)
        # (09.12.2026) one of the three gone from his chair with kroner in front of him: she is told he got up, and with how much
        await pg.evaluate("__pk.ottarUp = true"); await pg.wait_for_timeout(700)
        r3b = await pg.evaluate("(document.getElementById('toast') || {}).textContent || ''")
        await pg.evaluate("__pk.ottarUp = false")
        check('Ottar reiser seg fra bordet med 9' in r3b, 'at the players\' table: Ottar gone from his chair with 9 000 kr is told as getting up with them', r3b)
        await pg.set_viewport_size({'width': 1280, 'height': 800}); await pg.evaluate("__pk.acted = false"); await pg.wait_for_timeout(2000)
        sz3 = await pg.evaluate(SIZES); await pg.screenshot(path='poker_spillere_liggende.png')
        check(all(b['h'] >= 48 and b['w'] >= 48 for b in sz3) and any(b['k'] == 'call' for b in sz3), 'the buttons at the players\' table 48 px or more (landscape)', sz3)
        await pg.click('[data-k="up"]'); await pg.wait_for_timeout(600)
        r4 = await pg.evaluate("({srv:PKR.srv.on, leave:__pk.calls.filter(c => c[0] === 'pk_leave').length, cash:S.cash, ld:(S.pk.ld || []).slice(), done:__pk.done.slice(), srvSave:S.pk.srv, last:(S.ledger || []).slice(-2).map(e => [e.k || e.cat || '', e.kr])})")
        await pg.evaluate("PKR.ledger(true)"); await pg.wait_for_timeout(300); again = await pg.evaluate("S.cash")
        check(not r4['srv'] and r4['leave'] >= 1 and r4['cash'] == cashA + 7000 and r4['ld'] == [900, 901] and 900 in r4['done'] and 901 in r4['done'] and not r4['srvSave'] and again == r4['cash'],
              'up from the players\' table: what she takes up (7 000) in the account once, 5 000 back and 2 000 won, the ledger marked done, and never twice', {'before': cashA, 'r4': r4, 'again': again})
        # (kontrollen 05.12.2026) Bjørn sits alone at his own table: she, coming after, sits down at the players' table so he is asked,
        # not alone beside him; a guest sees him and is told to sign in, and plays at a table of her own
        await pg.evaluate(SETUP, 50000); await pg.evaluate("(() => { __pk.calls = []; __pk.rows = []; __pk.done = []; __pk.seated = false; __pk.om = 'local'; __pk.want = false; PKR.open(); })()"); await pg.wait_for_timeout(600)
        t6 = await pg.evaluate("(document.querySelector('#pk .pk-bot p') || {}).textContent || ''")
        await pg.click('[data-k="sit:5000"]'); await pg.wait_for_timeout(600)
        r6 = await pg.evaluate("({sit:__pk.calls.filter(c => c[0] === 'pk_sit').length, srv:PKR.srv.on, local:PKR.state.on})")
        await pg.evaluate("PKR.leave()"); await pg.wait_for_timeout(400)
        await pg.evaluate(SETUP, 50000); await pg.evaluate("(() => { __pk.calls = []; __pk.seated = false; CLOUD.guest = true; PKR.open(); })()"); await pg.wait_for_timeout(600)
        t7 = await pg.evaluate("(document.querySelector('#pk .pk-bot p') || {}).textContent || ''")
        await pg.click('[data-k="sit:5000"]'); await pg.wait_for_timeout(400)
        r7 = await pg.evaluate("({sit:__pk.calls.filter(c => c[0] === 'pk_sit').length, local:PKR.state.on, srv:PKR.srv.on})")
        await pg.evaluate("(() => { PKR.leave(); CLOUD.guest = false; })()"); await pg.wait_for_timeout(300)
        check('Bjørn' in t6 and r6['sit'] == 1 and r6['srv'] and not r6['local'] and 'Bjørn' in t7 and 'Logg inn' in t7 and r7['sit'] == 0 and r7['local'] and not r7['srv'],
              'one alone at his own table: she sits down at the players\' table (so he is asked); a guest sees him, is told to sign in and plays at her own', {'t6': t6, 'r6': r6, 't7': t7, 'r7': r7})
        # two alone at their own tables at once: the one in the higher chair goes over; the one in the lower stays and is asked later
        await pg.evaluate(SETUP, 50000); await pg.evaluate("(() => { __pk.calls = []; __pk.om = 'table'; __pk.hm = 'local'; __pk.hs = 0; PKR.open(); PKR.sit(5000); })()"); await pg.wait_for_timeout(300)
        await pg.evaluate("PKR.here(true)"); await pg.wait_for_timeout(300); r8 = await pg.evaluate("PKR.srv.want")
        await pg.evaluate("PKR.leave()"); await pg.evaluate(SETUP, 50000)
        await pg.evaluate("(() => { __pk.hs = 3; PKR.open(); PKR.sit(5000); })()"); await pg.wait_for_timeout(300)
        await pg.evaluate("PKR.here(true)"); await pg.wait_for_timeout(300); r9 = await pg.evaluate("PKR.srv.want")
        await pg.evaluate("(() => { PKR.leave(); __pk.hm = null; __pk.hs = null; })()")
        check(r8 is True and r9 is False, 'two alone at their own tables at once: she in the higher chair (1 against 0) goes over, in the lower (1 against 3) she stays', {'higher': r8, 'lower': r9})
        # the server stood her up (two moves missed): she is told, and the table closes
        await pg.set_viewport_size({'width': 800, 'height': 1280}); await pg.evaluate(SETUP, 50000)
        await pg.evaluate("(() => { __pk.want = false; __pk.rows = []; __pk.done = []; __pk.acted = false; __pk.seated = true; __pk.buy = 5000; PKR.open(); })()"); await pg.wait_for_timeout(600)
        a5 = await pg.evaluate("PKR.srv.on"); await pg.evaluate("__pk.seated = false"); await pg.wait_for_timeout(2500)
        r5 = await pg.evaluate("({srv:PKR.srv.on, hidden:document.getElementById('pk').hidden, msg:((S.msgs || []).find(m => /ikke svarte/.test(m.no || '')) || {}).no || ''})")
        check(a5 and not r5['srv'] and r5['hidden'] and 'ikke svarte' in r5['msg'], 'a seat at the players\' table is taken up again when the table opens; stood up by the server, she is told and the table closes', {'a5': a5, 'r5': r5})
        check(not errs, 'no page errors', errs[:5])
        await br.close()

asyncio.run(main())
