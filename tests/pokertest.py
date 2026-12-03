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
- The cash check on the server (cheat_cash) lets the winnings through: the most an evening at the tables can raise the account (30 000 kr:
  the two bring no more to a hand than is left of it), as one posting, twelve evenings a real day, grows its sum slower than the sum
  leaks, with the numbers read from the migration (the rate, the bucket, the leak and the mark).
- After 30 000 kr won in an evening no one will play her again before the next.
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
        await pg.click('[data-k="up"]'); await pg.wait_for_timeout(200)
        r = await pg.evaluate("({cash:S.cash, n:(S.ledger || []).length, last:(S.ledger || []).slice(-1)[0], pk:S.pk, on:PKR.state.on})")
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

        # ---- the night's limit and the cash check ----
        # 29 500 won tonight: the two bring no more than the 500 left between them to the next hand
        await pg.evaluate(SETUP, 50000); await pg.evaluate("(() => { PKR.why(); S.pk.got = PKR.PK.NIGHT - 500; })()")
        r = await pg.evaluate("(() => { PKR.open(); PKR.sit(5000); const st = PKR.state, o = {order:st.order, npc:st.order.reduce((a, id, k) => a + (id === 'me' ? 0 : st.stacks[k] + st.total[k]), 0)}; PKR.leave(); return o; })()")
        check(len(r['order']) >= 2 and 0 < r['npc'] <= 500, 'with 29 500 kr won tonight the two bring no more than the 500 left to a hand (so no hand takes the evening over 30 000)', r)
        await pg.evaluate(SETUP, 50000); await pg.evaluate("(() => { PKR.why(); S.pk.got = PKR.PK.NIGHT; })()")
        r = await pg.evaluate("(() => { PKR.open(); PKR.sit(5000); const o = {why:PKR.why(), on:PKR.state.on}; PKR.leave(); return o; })()")
        check(bool(r['why']) and not r['on'], 'after 30 000 kr won in an evening no one will play her again before the next', r)
        # the server's check (cheat_cash, 20261130120000_cheat_shared.sql): a rise from one save to the next over what the time explains
        # (rate × hours since the save before, rate = the fleet's hold, at least 500 kg, at 30 kr) is taken first by a bucket of one
        # hour's rate (filled again at the rate an hour); the rest goes into a sum that leaks 300 000 kr a day, and the account is marked
        # when the sum passes 300 000. The worst for the tables: each evening's 30 000 as one posting in one save, the bucket full (it is
        # full again after the two real hours of an evening), twelve evenings a real day: the sum must not grow faster than it leaks.
        sql = open(os.path.join(ROOT, 'supabase', 'migrations', '20261130120000_cheat_shared.sql'), encoding='utf-8').read()
        m = re.search(r"greatest\(coalesce\(\(select v\.hold from cheat_vt v[^;]*?\), 0\), (\d+)\)\), \d+\) \* ([\d.]+) into rate", sql)
        bucket = 'tok := least(rate,' in sql and 'used := least(tok, rest)' in sql
        leak = re.search(r"coalesce\(cc\.kr, 0\) - ([\d.]+) \* greatest", sql); mark = re.search(r"if acc > (\d+) then", sql)
        k = await pg.evaluate("({PK:PKR.PK, rate:GAME_RATE, open:[15, 3]})")
        hours = ((24 - k['open'][0]) + k['open'][1]) * 60 / k['rate'] / 60   # (the pub's evening in real hours: 15:00-03:00 game time)
        rate = int(m.group(1)) * float(m.group(2)) if m else 0
        evenings = 24 / hours if hours else 0
        grow = evenings * max(0, k['PK']['NIGHT'] - rate)
        check(bool(m and leak and mark) and bucket and rate > 0 and hours >= 1 and grow < float(leak.group(1)),
              'the cash check lets the winnings through: an evening\'s 30 000 as one posting, twelve evenings a day, grows its sum slower than it leaks (no mark)',
              {'kr an hour': rate, 'evening hours': hours, 'growth a day': grow, 'leak a day': float(leak.group(1)) if leak else None, 'mark over': int(mark.group(1)) if mark else None})
        check(not errs, 'no page errors', errs[:5])
        await br.close()

asyncio.run(main())
