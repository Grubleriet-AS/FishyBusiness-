"""Fiskarlag 2 FL4b part B, quota cooperation between two members of a lag (steg 202; ui/10x-lag.js, core/03d-quota.js COOP,
supabase/migrations/20261208010000_lag2_coop.sql, docs/planer/fiskarlag-2-kvotesamarbeid.md; § 31 in J-209-2026). The card
«Kvotesamarbeid i laget» on the lag's page: a member with a quota length under 11 m sees what the others offer and takes one with
two taps: the kilos come on her quota, the owner is aboard, and cod landed beyond her own quota costs her half its value; the open
group and a quota length of 11 m and over are refused with the ground and the source; she ends it, and her right cannot enter a new
one that year. The owner offers her quota with two taps: her boat lies in port, and she takes the offer back; taken by a member, her
half of the cod landed on her quota is fetched by itself and booked once: an answer lost on the way, or a «booked» that does not
get through, loses nothing and books nothing twice; when it is ended the kilos fished are off her quota and the boat goes out again.
The Kvote app has the state and the way to the card. Everything to tap is 48 px. A mock stands in for the database. Pictures in both
formats (lag2-coop-*.png). Prints OK or FEIL per check."""
from _env import GAME, OUT, boot
import asyncio, os
from playwright.async_api import async_playwright

ok = lambda c: 'OK  ' if c else 'FEIL'

MOCK = """(() => { const b = S.boat; window.__calls = []; window.__real = cloudRpc; window.__c0 = {on:CLOUD.on, user:CLOUD.user}; window.__doneFail = 0; window.__claimFail = 0;
  const here = PORTS.filter(p => p.mottak && landsdel(p.p) === 'nord').sort((x, y) => (x.name < y.name ? -1 : 1))[0];
  b.type = 'sjark'; applyVessel(); b.port = here.id; b.status = 'port'; b.pos = {x:here.p.x, y:here.p.y}; S.hold = []; S.plan = null;
  const y = yearH(S.t / 60);
  const DB = window.__DB = {y, lag:{id:9, name:'Nordavind', col:3, mode:'open', lang:'no', at:'', n:4, cap:30, reg:'nord'}, rank:0,
    members:[{id:'c0ffee0001', user:'Meg', boat:'Havbris', rank:0, me:true, on:true, st:'port', days:0, land:false}],
    mine:[], offers:[{id:5, y, hj:'h8', q:4000, user:'Oda_Nord'}], due:{kr:0, kg:0, n:0, upto:0}, led:[]};
  window.cloudRpc = async (fn, a) => { __calls.push([fn, a]);
    if (fn === 'lag2_get') return DB.lag ? {lag:DB.lag, rank:DB.rank, members:DB.members, asks:[], invs:[]} : {lag:null, inv:[], asked:[]};
    if (fn === 'lag2_avtale_get') return {lag:!!DB.lag, w:48, from:0, to:0, now:0, gh:0, rank:0, left:3, open:false, due:[], cur:[], prev:[], wishes:[], ports:[]};
    if (fn === 'lag2_coop_get') return JSON.parse(JSON.stringify({mine:DB.mine, offers:DB.offers, due:DB.due}));
    if (fn === 'lag2_coop_take'){ const o = DB.offers.find(q => q.id === a.p_id); if (!o) return 'gone'; DB.offers = DB.offers.filter(q => q !== o);
      DB.mine = [{id:o.id, y:o.y, role:'fisher', hj:o.hj, q:o.q, used:0, own_left:a.p_own_left, taken:true, ended:false, by:'', user:o.user}]; return 'ok'; }
    if (fn === 'lag2_coop_offer'){ DB.mine = [{id:6, y:a.p_y, role:'owner', hj:a.p_hj, q:a.p_q - Math.round(quotaState().torsk || 0), used:0, own_left:0, taken:false, ended:false, by:'', user:''}]; return 'ok'; }
    if (fn === 'lag2_coop_end'){ const m = DB.mine.find(q => q.id === a.p_id); if (!m) return 'no'; if (!m.taken) DB.mine = []; else { m.ended = true; m.by = m.role; } return 'ok'; }
    if (fn === 'lag2_coop_claim'){ if (__claimFail > 0){ __claimFail--; throw new Error('rpc lag2_coop_claim 503'); } const rows = DB.led.filter(g => !g.got && g.id > (a.p_after || 0));
      return rows.length ? {ok:true, kr:rows.reduce((s, g) => s + g.kr, 0), kg:rows.reduce((s, g) => s + g.kg, 0), upto:Math.max(...rows.map(g => g.id))} : {ok:false}; }
    if (fn === 'lag2_coop_done'){ if (__doneFail > 0){ __doneFail--; throw new Error('rpc lag2_coop_done 503'); } for (const g of DB.led) if (g.id <= a.p_upto) g.got = true;
      const r = DB.led.filter(g => !g.got); DB.due = {kr:r.reduce((s, g) => s + g.kr, 0), kg:r.reduce((s, g) => s + g.kg, 0), n:r.length, upto:r.length ? Math.max(...r.map(g => g.id)) : 0}; return 'ok'; }
    if (fn === 'listings_get') return {list:[], mine:[], now:new Date().toISOString()};
    if (fn === 'lag2_mottak_top') return []; if (fn === 'lag2_find') return []; if (fn === 'lag2_of') return {}; if (fn === 'lag2_chat_n') return 0;
    if (fn === 'friend_code') return 'ABC234'; if (fn === 'friends_get') return {code:'ABC234', friends:[], in:[], out:[]};
    return 'ok'; };
  window.__land = (id, kg, kr) => { DB.led.push({id, kg, kr, got:false}); const r = DB.led.filter(g => !g.got); DB.due = {kr:r.reduce((s, g) => s + g.kr, 0), kg:r.reduce((s, g) => s + g.kg, 0), n:r.length, upto:Math.max(...r.map(g => g.id))}; };
  window.__w = ms => new Promise(f => setTimeout(f, ms)); window.__txt = () => document.getElementById('phView').innerText;
  window.__tap = sel => { const el = document.querySelector(sel); if (!el || el.disabled) return false; el.click(); return true; };
  window.__fn = n => __calls.filter(c => c[0] === n).map(c => c[1]);
  window.__sync = async () => { LAG2._G.at = 0; LAG2._CO.at = 0; LAG2.fetch(true); await __w(200); LAG2._CO.at = 0; LAG2.coFetch(true); await __w(350); PHONE.render(); await __w(60); };
  window.__card = () => { const c = document.querySelector('.lg-co'); return c ? c.innerText : ''; };
  window.__lic = id => { const l = {id, hl:HJ[id].hl, since:y - 3, landY:y}; licExtra(l); return l; };
  window.__fresh = () => { S.quota = null; quotaState(); S.crew = []; S.hold = []; S.lgCo = null; };
  return {here:here.name, y}; })()"""


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--disable-gpu-compositing'])
        pg = await (await br.new_context(viewport={'width': 800, 'height': 1280})).new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e) + ' ' + ' '.join(str(e.stack).split('\n')[1:4])))
        await boot(pg, GAME)
        P = await pg.evaluate(MOCK); ev = pg.evaluate
        shot = lambda n: pg.screenshot(path=os.path.join(OUT, n))

        # who can: the open group and 11 m and over are refused, with the ground and the source
        r = await ev("""(async () => { const R = {}; CLOUD.on = true; CLOUD.user = {id:'user_x', email:'x@y.no'}; S.lgSeen = {hint:1}; __fresh();
          S.lic = null; PHONE.show(true); PHONE.open('lag'); await __sync(); R.open = __card();
          R.openBtn = [!!document.querySelector('[data-pa="lgCoTake"]'), document.querySelector('[data-pa="lgCoTake"]').disabled, !!document.querySelector('[data-pa="lgCoOffer"]')];
          S.lic = __lic('h14'); PHONE.render(); await __w(80); R.len = __card(); R.lenBtn = document.querySelector('[data-pa="lgCoTake"]').disabled;
          S.lic = __lic('h9'); S.lic.since = __DB.y; PHONE.render(); await __w(80); R.since = __card();
          return R; })()""")
        print(ok('bare for fartøy i lukket gruppe' in r['open'] and 'J-209-2026' in r['open'] and '§ 31' in r['open'] and r['openBtn'] == [True, True, False]),
              'the open group is refused: the ground and the source stand on the card, the offer cannot be taken and nothing can be offered', [r['open'][-330:], r['openBtn']])
        print(ok('bare for hjemmelslengde under 11 m' in r['len'] and '11 m eller over' in r['len'] and 'J-209-2026' in r['len'] and r['lenBtn'] is True and 'siden i fjor' in r['since']),
              'a quota length of 11 m and over is refused with the ground and the source, and a right bought this year too', r['len'][-300:])

        # the one who fishes: sees the offer, takes it with two taps
        r = await ev("""(async () => { const R = {}, m0 = S.msgs.length; S.lic = __lic('h9'); __fresh(); const own = licQ(S.lic).torsk; R.own = own; quotaState().torsk = own - 500;
          PHONE.render(); await __w(80); const t = __card(); R.card = t;
          R.offer = /Oda Nord|Oda_Nord/.test(t) && /4,0 t torsk/.test(t) && /8–8,9 m/.test(t) && /Fisk kvoten/.test(t) && /Tilby torskekvoten min til laget/.test(t) && /deler verdien av den torsken likt/.test(t) && /J-209-2026/.test(t);
          const bs = [...document.querySelectorAll('.lg-co button')]; R.minH = Math.min(...bs.map(b => Math.round(b.getBoundingClientRect().height))); R.nB = bs.length;
          __tap('[data-pa="lgCoTake"]'); await __w(120); R.armed = /Trykk igjen/.test(__card()); R.notYet = __fn('lag2_coop_take').length;
          __tap('[data-pa="lgCoTake"]'); await __w(700); await __sync();
          R.call = __fn('lag2_coop_take')[0]; R.coop = S.lic.coop ? {y:S.lic.coop.y === __DB.y, id:S.lic.coop.id, srv:S.lic.coop.srv, kg:S.lic.coop.kg} : null;
          R.quota = licQ(S.lic).torsk - own; R.crew = S.crew.filter(c => c.coop).map(c => [c.share, /Oda/.test(c.name)]);
          R.msg = S.msgs.slice(m0).filter(m => m.from === 'Fiskarlag').map(m => m.no.slice(0, 60)); R.after = __card();
          return R; })()""")
        print(ok(r['offer'] and r['minH'] >= 48 and r['nB'] >= 2), 'a member with a quota length under 11 m sees what the others in the lag offer, the rule and the source; everything to tap is 48 px', [r['minH'], r['nB'], r['card'][:200]])
        print(ok(r['armed'] and r['notYet'] == 0 and r['call'] == {'p_id': 5, 'p_hj': 'h9', 'p_own_left': 500} and r['coop'] == {'y': True, 'id': 'h8', 'srv': 5, 'kg': 4000} and abs(r['quota'] - 4000) <= 1 and r['crew'] == [[0, True]] and len(r['msg']) == 1
                 and 'Du fisker torskekvoten til' in r['after'] and '0 av 4 000 kg' in r['after'].replace('\u00a0', ' ').replace('\u202f', ' ')),
              'she takes it with two taps: her quota length and what is left of her own quota go to the server, the 4 tonnes come on her quota, the owner is aboard without a share of the lot, and one message says so', {k: r[k] for k in ('call', 'coop', 'quota', 'crew', 'msg')})
        await shot('lag2-coop-fisker-staaende.png')
        await pg.set_viewport_size({'width': 1280, 'height': 800}); await ev("PHONE.render()"); await pg.wait_for_timeout(250); await shot('lag2-coop-fisker-liggende.png')
        hL = await ev("Math.min(...[...document.querySelectorAll('.lg-co button')].map(b => Math.round(b.getBoundingClientRect().height)))")
        await pg.set_viewport_size({'width': 800, 'height': 1280}); await ev("PHONE.render()"); await pg.wait_for_timeout(200)

        # the landing: of a tonne of cod, 500 kg are beyond her own quota: half their value is the owner's. Then the server's count, and the end
        r = await ev("""(async () => { const R = {}, lt0 = S.t, c0 = S.cash, rec0 = WSH.rec; WSH.rec = true; const n0 = wq().l.length; S.hold = [{sp:'torsk', kg:1000, fresh:90, bled:true, iced:true, c:1, g:'A'}]; sell(); const ls = S.lastSale || {};
          R.sent = wq().l.slice(n0).map(e => e.items.filter(x => x.sp === 'torsk').map(x => [x.kg, x.kgq]))[0]; WSH.rec = rec0;
          const cod = (ls.lines || []).filter(x => x.sp === 'torsk').reduce((a, x) => a + x.sum, 0), kg = (ls.lines || []).filter(x => x.sp === 'torsk').reduce((a, x) => a + x.kg, 0);
          R.coopKr = ls.coopKr; R.want = Math.round(0.5 * 500 * cod / Math.max(1, kg)); R.kg = kg;
          R.log = /får .* for torsken på kvoten sin \\(kvotesamarbeid, halve verdien\\)/.test(S.log.filter(e => e.t >= lt0).map(e => e.no).join(' '));
          __DB.mine[0].used = 500; await __sync(); R.used = /500 av 4\\s000 kg/.test(__card());
          PHONE.open('kvote'); PHONE.dact('kvote', 'sub', {s:'mkt'}); PHONE.render(); await __w(250); const k = __txt(); R.kvote = /Du fisker kvoten til/.test(k) && /Eierens andel\\s*50 %/.test(k) && /Åpne i Fiskarlag-appen/.test(k) && /J-209-2026 § 31/.test(k);
          const kb = document.querySelector('[data-pa="lgCo"]'); R.kvH = kb ? Math.round(kb.getBoundingClientRect().height) : 0; __tap('[data-pa="lgCo"]'); await __w(400); R.back = PHONE.app === 'lag' && !!document.querySelector('.lg-co');
          const m0 = S.msgs.length; __tap('[data-pa="lgCoEnd"]'); await __w(120); R.endArm = /Trykk igjen for å bekrefte/.test(__card()) && /går tilbake til eieren/.test(__card()); R.endNot = __fn('lag2_coop_end').length;
          __tap('[data-pa="lgCoEnd"]'); await __w(700); await __sync();
          R.end = {call:__fn('lag2_coop_end')[0], end:S.lic.coop.end === true, kg:S.lic.coop.kg, crew:S.crew.filter(c => c.coop).length, why:coopWhy(S.lic, __DB.y), quota:licQ(S.lic).torsk - licQ({...S.lic, coop:null}).torsk,
                   msg:S.msgs.slice(m0).filter(m => m.from === 'Fiskarlag').length, card:/er avsluttet\\. Du fisket 500 kg torsk på kvoten/.test(__card()), noBtn:!document.querySelector('[data-pa="lgCoOffer"]') && !document.querySelector('[data-pa="lgCoEnd"]')};
          await __sync(); R.endOnce = S.msgs.slice(m0).filter(m => m.from === 'Fiskarlag').length;
          return R; })()""")
        print(ok(r['coopKr'] == r['want'] and r['want'] > 0 and r['kg'] == 1000 and r['log'] and r['used'] and r['sent'] == [[1000, 500]]), 'of a tonne of cod landed with 500 kg left of her own quota, half the value of the other 500 kg is the owner\'s; the landing tells the server the 500 kg, the log says so, and the card shows the server\'s count', [r['coopKr'], r['want'], r['kg'], r['log'], r['used'], r['sent']])
        print(ok(r['kvote'] and r['kvH'] >= 48 and r['back']), 'the Kvote app has the cooperation, the owner\'s share and the source, and one tap opens the card in the Fiskarlag app', [r['kvote'], r['kvH'], r['back']])
        print(ok(r['endArm'] and r['endNot'] == 0 and r['end'] == {'call': {'p_id': 5}, 'end': True, 'kg': 500, 'crew': 0, 'why': 'have', 'quota': r['end']['quota'], 'msg': 1, 'card': True, 'noBtn': True} and abs(r['end']['quota'] - 500) <= 1 and r['endOnce'] == 1),
              'she ends it with two taps: the owner goes ashore, the 500 kg fished stay on her quota and the rest is gone, one message says so, and her right cannot enter a new one this year', r['end'])

        # the owner: offers with two taps, the boat lies in port, and she takes the offer back
        r = await ev("""(async () => { const R = {}; S.lic = __lic('h9'); __fresh(); __DB.mine = []; __DB.offers = []; __calls.length = 0; const own = licQ(S.lic).torsk; R.own = own; quotaState().torsk = 2000;
          await __sync(); R.none = /Ingen i laget tilbyr kvoten sin nå/.test(__card());
          S.hold = [{sp:'sei', kg:40, fresh:90, bled:true, iced:true, c:1, g:'A'}]; PHONE.render(); await __w(80); R.hold = document.querySelector('[data-pa="lgCoOffer"]').disabled && /Lever fangsten om bord først/.test(__card()); S.hold = [];
          const sets0 = S.sets; S.sets = [{id:'sx', vid:S.cur, kind:'garn', n:1, mesh:156, a:{...S.boat.pos}, b:{...S.boat.pos}, tSet:S.t, depth:50, acc:{}, dead:0, lost:null}]; simAreaReady(); /* (the clock may tick while it stands: a set without its ends threw there one run in fifteen, steg 298) */ PHONE.render(); await __w(80); R.gear = document.querySelector('[data-pa="lgCoOffer"]').disabled && /Ta inn redskapen som står i sjøen først/.test(__card()); S.sets = sets0;
          PHONE.render(); await __w(80); __tap('[data-pa="lgCoOffer"]'); await __w(120); R.arm = /Trykk igjen for å tilby/.test(__card()) && /blir liggende til kai/.test(__card()); R.notYet = __fn('lag2_coop_offer').length;
          S.plan = {x:1}; __tap('[data-pa="lgCoOffer"]'); await __w(700); await __sync();
          R.call = __fn('lag2_coop_offer')[0]; R.lent = S.lic.lent ? {y:S.lic.lent.y === __DB.y, srv:S.lic.lent.srv, q:S.lic.lent.q, taken:!!S.lic.lent.taken} : null; R.plan = S.plan; R.quota = licQ(S.lic).torsk;
          const n = S.log.length; R.depart = depart(); R.departLog = /kvotesamarbeid og kan ikke gå ut/.test(S.log.slice(n).map(e => e.no).join(' ') + S.log.slice(0, 3).map(e => e.no).join(' '));
          R.km = kmWhy({v:S.fleet.find(v => v.id === S.cur), kind:'right'}); R.card = /Du har tilbudt laget torskekvoten din for i år/.test(__card()) && /Ingen har tatt den ennå/.test(__card()) && /ligger til kai så lenge det varer/.test(__card());
          __tap('[data-pa="lgCoEnd"]'); await __w(120); __tap('[data-pa="lgCoEnd"]'); await __w(700); await __sync(); R.back = [S.lic.lent, coopWhy(S.lic, __DB.y), licQ(S.lic).torsk === own, !!document.querySelector('[data-pa="lgCoOffer"]')];
          // (steg 298: a tonne fished over last year is off what she offers, to the server and on the button)
          { const n0 = __fn('lag2_coop_offer').length; S.lic = __lic('h9'); S.lic.flex = {y:__DB.y, kg:-1000}; __DB.mine = []; await __sync(); PHONE.render(); await __w(80); __tap('[data-pa="lgCoOffer"]'); await __w(120); R.debtBtn = document.querySelector('[data-pa="lgCoOffer"]').textContent; __tap('[data-pa="lgCoOffer"]'); await __w(700); await __sync();
            const c = __fn('lag2_coop_offer')[n0]; R.debt = [c && c.p_q, S.lic.lent && S.lic.lent.q]; __tap('[data-pa="lgCoEnd"]'); await __w(120); __tap('[data-pa="lgCoEnd"]'); await __w(700); await __sync(); delete S.lic.flex; }
          return R; })()""")
        print(ok(r['debt'] == [r['own'] - 1000, r['own'] - 3000]), 'a tonne fished over last year is taken off the quota she offers, in the call to the server and in what she has lent', [r['debt'], r['debtBtn'], r['own']])
        print(ok(r['none'] and r['hold'] and r['gear'] and r['arm'] and r['notYet'] == 0 and r['call'] == {'p_hj': 'h9', 'p_y': P['y'], 'p_q': r['own']} and r['lent'] == {'y': True, 'srv': 6, 'q': r['own'] - 2000, 'taken': False} and r['plan'] is None and r['quota'] == 2000),
              'the owner offers her quota with two taps (not with catch aboard or gear in the sea): the year\'s quota goes to the server, which takes off what she has landed; what is left to her is what she has landed, and her plan is off', {k: r[k] for k in ('call', 'lent', 'plan', 'quota', 'own')})
        print(ok(r['depart'] is False and r['departLog'] and r['km'] == 'coop' and r['card'] and r['back'] == [None, None, True, True]),
              'while it is offered her boat does not go out and the right cannot be sold; she takes the offer back with two taps, and the year is not used', {k: r[k] for k in ('depart', 'departLog', 'km', 'card', 'back')})

        # taken by a member: her half is fetched by itself and booked once, whatever is lost on the way
        r = await ev("""(async () => { const R = {}, m0 = S.msgs.length; S.lic = __lic('h9'); __fresh(); quotaState().torsk = 2000; const own = licQ(S.lic).torsk; __calls.length = 0;
          PHONE.open('lag'); await __sync(); __tap('[data-pa="lgCoOffer"]'); await __w(120); __tap('[data-pa="lgCoOffer"]'); await __w(700); await __sync();
          Object.assign(__DB.mine[0], {taken:true, user:'Finn_Fisker', used:1200}); __land(7, 700, 17500); __land(8, 500, 12500);
          const c0 = S.cash; __claimFail = 2; await __sync(); R.lost = S.cash - c0;                       // the server's answer is lost (a sync asks twice: the lag's own fetch and the card's): nothing booked
          __doneFail = 1; await __sync(); await __w(300); R.first = S.cash - c0; R.upto = S.lgCo && S.lgCo.upto;   // booked; «booked» does not get through
          await __sync(); await __w(300); R.again = S.cash - c0; R.dones = __fn('lag2_coop_done').map(a => a.p_upto); R.claims = __fn('lag2_coop_claim').map(a => a.p_after);
          await __sync(); R.quiet = S.cash - c0;
          __land(9, 300, 7500); __DB.mine[0].used = 1500; await __sync(); await __w(300); R.next = S.cash - c0; R.upto2 = S.lgCo.upto; R.claims2 = __fn('lag2_coop_claim').map(a => a.p_after).slice(-1)[0];
          const ms = S.msgs.slice(m0).filter(m => m.from === 'Fiskarlag').map(m => m.no);
          R.msgTaken = ms.filter(m => /fisker nå torskekvoten din/.test(m)).length; R.msgPaid = ms.filter(m => /har landet .* kg torsk på kvoten din\\. Din halvdel, .* er utbetalt/.test(m)).length;
          R.card = /Finn Fisker|Finn_Fisker/.test(__card()) && /1\\s500 av/.test(__card()) && /også når spillet er lukket/.test(__card()); R.lent = {taken:S.lic.lent.taken, used:S.lic.lent.used};
          R.depart = depart();
          return R; })()""")
        print(ok(r['lost'] == 0 and r['first'] == 30000 and r['upto'] == 8 and r['again'] == 30000 and r['quiet'] == 30000 and r['dones'][:2] == [8, 8] and r['claims'][:2] == [0, 0] and r['next'] == 37500 and r['upto2'] == 9 and r['claims2'] == 8),
              'the owner\'s half is fetched by itself and booked once: nothing when the answer is lost, 30 000 kr once though «booked» did not get through the first time, and the next landing\'s 7 500 kr after the last row booked', {k: r[k] for k in ('lost', 'first', 'again', 'quiet', 'dones', 'claims', 'next', 'upto2', 'claims2')})
        print(ok(r['msgTaken'] == 1 and r['msgPaid'] == 2 and r['card'] and r['lent'] == {'taken': True, 'used': 1500} and r['depart'] is False),
              'she is told once that a member fishes her quota, and for each payment; the card shows who and how far, and her boat still lies in port', {k: r[k] for k in ('msgTaken', 'msgPaid', 'card', 'lent', 'depart')})
        await shot('lag2-coop-eier-staaende.png')
        await pg.set_viewport_size({'width': 1280, 'height': 800}); await ev("PHONE.render()"); await pg.wait_for_timeout(250); await shot('lag2-coop-eier-liggende.png')
        hL2 = await ev("Math.min(...[...document.querySelectorAll('.lg-co button')].map(b => Math.round(b.getBoundingClientRect().height)))")
        await pg.set_viewport_size({'width': 800, 'height': 1280}); await ev("PHONE.render()"); await pg.wait_for_timeout(200)
        print(ok(hL >= 48 and hL2 >= 48), 'the card\'s buttons are 48 px in the lying format too', [hL, hL2])

        # ended by the one who fishes while the owner was away: the kilos fished are off her quota, the boat goes out, no new one this year
        r = await ev("""(async () => { const R = {}, m0 = S.msgs.length, own = licQ({...S.lic, lent:null}).torsk; Object.assign(__DB.mine[0], {ended:true, by:'fisher'}); await __sync();
          R.end = S.lic.lent.end === true; R.quota = own - licQ(S.lic).torsk; R.why = coopWhy(S.lic, __DB.y); R.lentOn = lentOn(S.lic, __DB.y);
          R.msg = S.msgs.slice(m0).filter(m => m.from === 'Fiskarlag' && /er avsluttet\\. 1\\s500 kg torsk ble fisket på kvoten din/.test(m.no)).length; await __sync(); R.once = S.msgs.slice(m0).filter(m => m.from === 'Fiskarlag').length;
          R.card = /er avsluttet\\. 1\\s500 kg torsk ble fisket på kvoten din/.test(__card()) && !document.querySelector('[data-pa="lgCoOffer"]');
          PHONE.open('kvote'); PHONE.dact('kvote', 'sub', {s:'mkt'}); PHONE.render(); await __w(250); R.kvote = /samarbeidet er avsluttet/.test(__txt());
          // one who has left the lag still sees her cooperation; one in no lag with none sees no card
          __DB.lag = null; PHONE.open('lag'); await __sync(); R.noLag = !!document.querySelector('.lg-co'); S.lic.lent = null; PHONE.render(); await __w(80); R.noLagNone = !document.querySelector('.lg-co');
          window.cloudRpc = __real; CLOUD.on = __c0.on; CLOUD.user = __c0.user; PHONE.show(false); return R; })()""")
        print(ok(r['end'] and abs(r['quota'] - 1500) <= 1 and r['why'] == 'have' and r['lentOn'] is False and r['msg'] == 1 and r['once'] == 1 and r['card'] and r['kvote']),
              'ended by the one who fishes: the owner is told once, the 1.5 tonnes fished are off her quota and the rest is hers again, the boat is free, and the right cannot enter a new one this year', r)
        print(ok(r['noLag'] and r['noLagNone']), 'one who has left the lag still sees her cooperation; a player in no lag with none sees no card', [r['noLag'], r['noLagNone']])
        print('errors:', errs[:3]); await br.close()

asyncio.run(main())
