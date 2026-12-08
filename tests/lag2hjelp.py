"""Fiskarlag 2 FL7, «Be laget» (steg 205; ui/10x-lag.js, core/09r-lag.js LAG_HELP, supabase/migrations/20261208070000_lag2_help.sql,
docs/planer/fiskarlag-2-be-laget.md). The card «Be laget» on the lag's page: a member asks for ice, bait or mending with one tap, and
not twice for the same; another member's ask has «Gi», which takes 200 kg of ice out of the giver's own stock and nothing else, counts
in the badge «Hjelpsom» and is put back when the server says no; a gift that was on its way when the game was cut off is settled by
what the server has (kept out if it got it, back in the stock if not); the one who asked gets her parts once, also when the answer or
the «had» is lost on the way, the ice to the room's ceiling and the rest waiting; «Takk» is one tap; the member list has given and
got; the week's card counts the givers' points in the step; a mark shared with the lag goes to the new lag; a member's call for a tow
says «Fra laget» in the chart and in the channel. No kroner move. Both saves stand after a restart. Everything to tap is 48 px. A mock
stands in for the database. Pictures in both formats (lag2-hjelp-*.png). Prints OK or FEIL per check."""
from _env import GAME, OUT, boot
import asyncio, os
from playwright.async_api import async_playwright

ok = lambda c: 'OK  ' if c else 'FEIL'

MOCK = """(() => { const b = S.boat; window.__calls = []; window.__real = cloudRpc; window.__c0 = {on:CLOUD.on, user:CLOUD.user}; window.__giveFail = ''; window.__doneFail = 0; window.__claimFail = 0; window.__give = 'ok';
  const here = PORTS.filter(p => p.mottak && landsdel(p.p) === 'nord').sort((x, y) => (x.name < y.name ? -1 : 1))[0];
  b.type = 'sjark'; applyVessel(); b.port = here.id; b.status = 'port'; b.pos = {x:here.p.x, y:here.p.y}; S.hold = []; S.plan = null;
  const DB = window.__DB = {lag:{id:9, name:'Nordavind', col:3, mode:'open', lang:'no', at:'', n:3, cap:30, reg:'nord'},
    members:[{id:'c0ffee0001', user:'Meg', boat:'Havbris', rank:0, me:true, on:true, st:'port', days:0, land:false}, {id:'aaaaaaaaaa', user:'Oda_Nord', boat:'Fjordbris', rank:2, me:false, on:true, st:'sailing', days:0, land:false},
             {id:'bbbbbbbbbb', user:'Kari_Vest', boat:'Nordlys', rank:0, me:false, on:false, st:'', days:1, land:false}],
    asks:[{id:31, kind:'is', n:1, per:3, user:'Oda_Nord', from:'aaaaaaaaaa', me:false, mine:false, age:600}, {id:32, kind:'agn', n:0, per:3, user:'Kari_Vest', from:'bbbbbbbbbb', me:false, mine:false, age:60},
          {id:33, kind:'bot', n:2, per:3, user:'Kari_Vest', from:'bbbbbbbbbb', me:false, mine:false, age:90}],
    left:{asks:3, gifts:10, kr:4000}, gave:[], led:[], thanks:[], gp:0, tows:[], uke:{pts:290, gp:0}};
  const due = () => { const r = DB.led.filter(g => !g.got_at); return {n:r.length, upto:r.length ? Math.max(...r.map(g => g.id)) : 0}; };
  window.cloudRpc = async (fn, a) => { __calls.push([fn, a]);
    if (fn === 'lag2_get') return {lag:DB.lag, rank:0, members:DB.members, asks:[], invs:[]};
    if (fn === 'lag2_avtale_get') return {lag:true, w:48, from:0, to:0, now:0, gh:0, rank:0, left:3, open:true, due:[], cur:[], prev:[], wishes:[], ports:[],
      uke:{pts:DB.uke.pts, gp:DB.uke.gp, gp_me:DB.gp, step:DB.uke.pts + DB.uke.gp >= 300 ? 1 : 0, n:3, done:false, steps:[300, 800, 1500], min:20, loads:5, members:[], me:{kg:1000, hold:5000, pts:4, kr:[0, 0, 0]}, place:2, of:5}};
    if (fn === 'lag2_help_get') return JSON.parse(JSON.stringify({lag:true, w:48, due:due(), asks:DB.asks, left:DB.left, gave:DB.gave, got:DB.led.map(g => ({id:g.id, kind:g.kind, sub:g.sub, qty:g.qty, user:g.user, thanked:!!g.thanked, age:120})).reverse(),
      thanks:DB.thanks, members:[{id:'c0ffee0001', gitt:DB.gave.length, fatt:DB.led.length}, {id:'aaaaaaaaaa', gitt:2, fatt:1}, {id:'bbbbbbbbbb', gitt:0, fatt:0}], gp:DB.gp}));
    if (fn === 'lag2_help_ask'){ if (DB.asks.some(x => x.me && x.kind === a.p_kind)) return 'open'; if (DB.left.asks < 1) return 'max'; DB.left.asks--; DB.asks.unshift({id:40 + DB.asks.length, kind:a.p_kind, n:0, per:3, user:'Meg', from:'c0ffee0001', me:true, mine:false, age:0}); return 'ok'; }
    if (fn === 'lag2_help_give'){ if (__giveFail === 'before') throw new Error('rpc lag2_help_give 503');
      const x = DB.asks.find(q => q.id === a.p_id), r = __give; if (r === 'ok' && x){ x.n++; x.mine = true; DB.gave.push(x.id); DB.left.gifts--; DB.gp = Math.min(20, DB.gp + 2); DB.uke.gp += 2; }
      if (__giveFail === 'after') throw new Error('rpc lag2_help_give 503'); return r; }
    if (fn === 'lag2_help_claim'){ if (__claimFail > 0){ __claimFail--; throw new Error('rpc lag2_help_claim 503'); } const rows = DB.led.filter(g => !g.got_at && g.id > (a.p_after || 0));
      return rows.length ? {ok:true, upto:Math.max(...rows.map(g => g.id)), rows:rows.map(g => ({id:g.id, kind:g.kind, sub:g.sub, qty:g.qty, user:g.user}))} : {ok:false}; }
    if (fn === 'lag2_help_done'){ if (__doneFail > 0){ __doneFail--; throw new Error('rpc lag2_help_done 503'); } for (const g of DB.led) if (g.id <= a.p_upto) g.got_at = 1; return 'ok'; }
    if (fn === 'lag2_help_thank'){ const g = DB.led.find(x => x.id === a.p_id); if (!g) return 'no'; g.thanked = true; return 'ok'; }
    if (fn === 'lag2_tows') return DB.tows; if (fn === 'lag2_marks_get') return []; if (fn === 'lag2_mark_share') return 'ok';
    if (fn === 'tow_open') return [{id:71, user:'Oda_Nord', boat:'Fjordbris', x:S.boat.pos.x + 3, y:S.boat.pos.y + 2, age:30}, {id:72, user:'Fremmed', boat:'Annen', x:S.boat.pos.x - 3, y:S.boat.pos.y + 2, age:30}];
    if (fn === 'lag2_coop_get') return {mine:[], offers:[], due:{kr:0, kg:0, n:0, upto:0}};
    if (fn === 'lag2_chat_get') return {lag:true, lines:[], gone:[], notice:null, rank:0}; if (fn === 'pub_blocks') return [];
    if (fn === 'listings_get') return {list:[], mine:[], now:new Date().toISOString()};
    if (fn === 'lag2_mottak_top') return []; if (fn === 'lag2_find') return []; if (fn === 'lag2_of') return {}; if (fn === 'lag2_chat_n') return 0;
    if (fn === 'friend_code') return 'ABC234'; if (fn === 'friends_get') return {code:'ABC234', friends:[], in:[], out:[]};
    return 'ok'; };
  window.__gift = (id, kind, sub, qty, user) => DB.led.push({id, kind, sub, qty, user});
  window.__w = ms => new Promise(f => setTimeout(f, ms)); window.__n = v => String(v || '').replace(/\\s+/g, ' '); window.__txt = () => __n(document.getElementById('phView').innerText);
  window.__tap = sel => { const el = document.querySelector(sel); if (!el || el.disabled) return false; el.click(); return true; };
  window.__took = () => { const t = document.getElementById('toast'); return t ? t.textContent : ''; };
  window.__fn = n => __calls.filter(c => c[0] === n).map(c => c[1]);
  window.__hp = () => { LAG2._HP.at = 0; LAG2.hpFetch(true); };
  window.__open = async () => { CLOUD.on = true; CLOUD.user = {id:'user_x', email:'x@y.no'}; LAG2._G.off = false; LAG2._G.d = null; LAG2._G.at = 0; LAG2._G.tab = 'lag'; PHONE.show(true); PHONE.open('lag'); LAG2.fetch(true); await __w(350); __hp(); await __w(250); PHONE.render(); await __w(150); }; })()"""


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--disable-gpu-compositing'])
        pg = await (await br.new_context(viewport={'width': 800, 'height': 1280})).new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg, GAME)
        await pg.evaluate(MOCK)
        ev = pg.evaluate
        shot = lambda n: pg.screenshot(path=os.path.join(OUT, n))

        # the card, and giving ice out of her own stock
        r = await ev("""(async () => { const R = {}, b = S.boat, pg = S.pgear, B = baitOf(pg); b.ice = 150; for (const k in B) B[k] = 0; B.sild = 45; S.cash = 50000; window.__cash0 = S.cash;
          await __open(); const t = __txt(); R.card = /Be laget/.test(t) && /Oda_Nord ber om is/.test(t) && /1 av 3 gaver gitt/.test(t) && /Om bord nå: 150 kg is og 45 kg sild og lodde/.test(t) && /Kari_Vest ber om agn/.test(t);
          const gi = id => document.querySelector('#phView [data-pa="lgHpGive"][data-id="' + id + '"]');
          R.noIce = gi(31).disabled && /Du har ikke 200 kg is om bord/.test(t); R.baitBtn = !gi(32).disabled && /20 kg sild og lodde/.test(gi(32).textContent); R.botBtn = !gi(33).disabled;
          R.h = Math.min(...[...document.querySelectorAll('#phView .lg-hp button')].map(e => Math.round(e.getBoundingClientRect().height)));
          const w = document.getElementById('phView').getBoundingClientRect(); R.fits = [...document.querySelectorAll('#phView .lg-hp, #phView .lg-hp .lg-hpr')].every(c => { const q = c.getBoundingClientRect(); return q.left >= w.left - 1 && q.right <= w.right + 1; });
          b.ice = 500; PHONE.render(); await __w(100); R.iceBtn = !gi(31).disabled;
          __calls.length = 0; __tap('#phView [data-pa="lgHpGive"][data-id="31"]'); await __w(400);
          R.give = __fn('lag2_help_give'); R.ice = b.ice; R.out = S.lgHp.out.length; R.ach = achC('hjelp'); R.toast = __took(); R.cash = S.cash === __cash0; R.given = /Du har gitt/.test(__txt());
          save(); const sv = load(); R.saved = [sv.fleet ? (sv.fleet.find(v => v.id === sv.cur) || {}).boat ? sv.fleet.find(v => v.id === sv.cur).boat.ice : sv.boat.ice : sv.boat.ice, (sv.lgHp || {}).out.length];
          return R; })()""")
        print(ok(r['card'] and r['noIce'] and r['baitBtn'] and r['botBtn'] and r['iceBtn']), 'the card «Be laget» has the lag\'s asks with how many have given; «Gi» is open for what she has aboard (20 kg of the bait she has most of, mending always) and closed with the ground without 200 kg of ice', {k: r[k] for k in ('card', 'noIce', 'baitBtn', 'botBtn', 'iceBtn')})
        print(ok(r['give'] == [{'p_id': 31, 'p_sub': ''}] and r['ice'] == 300 and r['out'] == 0 and r['ach'] == 1 and r['cash'] and r['given'] and '200 kg is' in r['toast'] and r['saved'] == [300, 0]),
              'a tap on «Gi» sends the ask and nothing else to the server, takes 200 kg of ice out of her own stock and no kroner, counts in «Hjelpsom», and the save has it', {k: r[k] for k in ('give', 'ice', 'out', 'ach', 'cash', 'toast', 'saved')})
        print(ok(r['h'] >= 48 and r['fits']), 'standing (800x1280): everything to tap on the card is 48 px, and the rows stay inside the phone', [r['h'], r['fits']])
        await shot('lag2-hjelp-staaende.png')

        # bait and mending, a no from the server, and a gift cut off on its way
        r = await ev("""(async () => { const R = {}, b = S.boat, B = baitOf(S.pgear), H = S.lgHp;
          __calls.length = 0; __tap('#phView [data-pa="lgHpGive"][data-id="32"]'); await __w(400); R.bait = [__fn('lag2_help_give'), B.sild, achC('hjelp')];
          __calls.length = 0; __tap('#phView [data-pa="lgHpGive"][data-id="33"]'); await __w(400); R.bot = [__fn('lag2_help_give'), b.ice, B.sild, achC('hjelp'), S.cash === __cash0];
          // the server says no (her ten of the day are given): the ice is back
          __DB.asks.push({id:34, kind:'is', n:0, per:3, user:'Kari_Vest', from:'bbbbbbbbbb', me:false, mine:false, age:10}, {id:35, kind:'is', n:0, per:3, user:'Oda_Nord', from:'aaaaaaaaaa', me:false, mine:false, age:10},
            {id:36, kind:'is', n:0, per:3, user:'Oda_Nord', from:'aaaaaaaaaa', me:false, mine:false, age:10}); __hp(); await __w(300); PHONE.render(); await __w(100);
          __give = 'max'; __tap('#phView [data-pa="lgHpGive"][data-id="34"]'); await __w(400); R.no = [b.ice, H.out.length, achC('hjelp'), __took()]; __give = 'ok';
          // cut off after the server got it: the ice stays out, and the badge counts it
          __giveFail = 'after'; __tap('#phView [data-pa="lgHpGive"][data-id="35"]'); await __w(500); R.after = [b.ice, H.out.length, achC('hjelp'), __DB.gave.includes(35)];
          // cut off before the server got it: the ice is back
          PHONE.render(); await __w(100); __giveFail = 'before'; __tap('#phView [data-pa="lgHpGive"][data-id="36"]'); await __w(500); R.before = [b.ice, H.out.length, achC('hjelp'), __DB.gave.includes(36)]; __giveFail = '';
          return R; })()""")
        print(ok(r['bait'] == [[{'p_id': 32, 'p_sub': 'sild'}], 25, 2] and r['bot'] == [[{'p_id': 33, 'p_sub': ''}], 300, 25, 3, True]),
              'bait is given as 20 kg of the bait she has (the server is told which); mending takes nothing from her stock and no kroner', r['bait'], r['bot'])
        print(ok(r['no'][:3] == [300, 0, 3] and 'ti ganger' in r['no'][3]), 'when the server says no (ten given in the day), the ice is back in her stock and nothing is counted', r['no'])
        print(ok(r['after'] == [100, 0, 4, True] and r['before'] == [100, 0, 4, False]),
              'a gift cut off on its way is settled by what the server has: out of her stock and counted when it got there, back in her stock when it did not', r['after'], r['before'])

        # asking, and getting: once, the ice to the room's ceiling, the rest waiting; «Takk»
        r = await ev("""(async () => { const R = {}, b = S.boat, pg = S.pgear, B = baitOf(pg), H = S.lgHp, cap = BOAT.iceCap;
          __calls.length = 0; __tap('#phView [data-pa="lgHpAsk"][data-k="is"]'); await __w(450); PHONE.render(); await __w(100);
          R.ask = __fn('lag2_help_ask'); R.mine = /Du ber om is/.test(__txt()); R.askOff = document.querySelector('#phView [data-pa="lgHpAsk"][data-k="is"]').disabled && !document.querySelector('#phView [data-pa="lgHpAsk"][data-k="agn"]').disabled;
          R.left = /Du kan spørre 2 ganger til/.test(__txt());
          // three parts come: two of ice and one of mending; the room has 250 kg free
          b.ice = cap - 250; pg.nets = [{id:1, n:10, cond:0.5, max:0.9}]; __gift(5, 'is', '', 200, 'Oda_Nord'); __gift(6, 'is', '', 200, 'Kari_Vest'); __gift(7, 'bot', '', 600, 'Oda_Nord'); __gift(8, 'agn', 'reke', 20, 'Oda_Nord');
          const m0 = (S.msgs || []).length; __claimFail = 1; __hp(); await __w(400); R.lost = [b.ice === cap - 250, H.upto];
          __doneFail = 1; __hp(); await __w(500); R.got = [b.ice === cap, H.pend.is, B.reke, Math.abs(pg.nets[0].cond - (0.5 + lagHelpBot(600, 10))) < 0.002, H.upto, S.cash === __cash0];
          // the «had» was lost: the server offers the same rows again, and nothing is taken twice
          __hp(); await __w(500); __hp(); await __w(400); R.once = [b.ice === cap, H.pend.is, B.reke, __DB.led.every(g => g.got_at), __fn('lag2_help_claim').length];
          R.msg = (S.msgs || []).slice(m0).map(m => m.no || m.t || '').join(' | ').slice(0, 300);
          b.ice = cap - 100; __hp(); await __w(400); R.later = [b.ice === cap, H.pend.is];
          PHONE.render(); await __w(120); const t = __txt(); R.list = /Oda_Nord ga deg 200 kg is/.test(t) && /Kari_Vest ga deg 200 kg is/.test(t) && /ga deg 20 kg reke/.test(t) && /Venter på plass om bord: 50 kg is/.test(t);
          __calls.length = 0; __tap('#phView [data-pa="lgHpThank"][data-id="8"]'); await __w(300); R.thank = [__fn('lag2_help_thank'), /Takket/.test(__txt())];
          save(); const sv = load(), sb = sv.fleet && sv.fleet.find(v => v.id === sv.cur) && sv.fleet.find(v => v.id === sv.cur).boat || sv.boat; R.saved = [sb.ice === cap, sv.lgHp.upto, sv.lgHp.pend.is, sv.lgHp.out.length]; R.cap = cap;
          return R; })()""")
        print(ok(r['ask'] == [{'p_kind': 'is'}] and r['mine'] and r['askOff'] and r['left']), 'one tap asks the lag for ice; the same cannot be asked for again while it stands, and the card says how many asks are left', {k: r[k] for k in ('ask', 'mine', 'askOff', 'left')})
        print(ok(r['lost'] == [True, 0] and r['got'] == [True, 150, 20, True, 8, True] and r['once'][:4] == [True, 150, 20, True]),
              'the parts are taken into the save once: nothing when the answer is lost, then the ice to the room\'s ceiling with the rest waiting, the bait and the mending on her worst string; a lost «had» takes nothing twice; no kroner', r['lost'], r['got'], r['once'], r['msg'])
        print(ok(r['later'] == [True, 50] and r['list'] and r['thank'] == [[{'p_id': 8}], True] and r['saved'] == [True, 8, 50, 0]),
              'what waited goes aboard when there is room; the card lists who gave what; «Takk» is one tap; the save has the ice, the last row and what waits', r['later'], r['list'], r['thank'], r['saved'])

        # the member list, the week's card, the mark and the call for a tow
        r = await ev("""(async () => { const R = {}, b = S.boat;
          LAG2._G.av.at = 0; __tap('#phView [data-pa="lgTab"][data-t="med"]'); await __w(400); PHONE.render(); await __w(100); const t = __txt();
          R.med = /gitt 4, fått 4/.test(t) && /gitt 2, fått 1/.test(t) && !/gitt 0/.test(t);
          __tap('#phView [data-pa="lgTab"][data-t="lag"]'); await __w(400); PHONE.render(); await __w(100); const u = __n(document.querySelector('#phView .lg-uke').innerText);
          R.uke = [/298 poeng/.test(u), /8 av poengene er for gaver/.test(u), /mot trinn 1/.test(u)];
          __DB.uke.pts = 294; LAG2._G.av.at = 0; PHONE.render(); await __w(400); PHONE.render(); await __w(100); R.step = /trinn 1 nådd/.test(__n(document.querySelector('#phView .lg-uke').innerText));
          // a mark shared with the lag goes to the new lag
          __calls.length = 0; S.marks = [{x:b.pos.x + 1, y:b.pos.y + 1, t:S.t, kgph:30, g:'', lf:1}]; PHONE.show(false); SHARE.fetch(true); await __w(200); R.marksGet = __fn('lag2_marks_get').length === 1 && __fn('marks_get').length === 0;
          return R; })()""")
        print(ok(r['med']), 'the member list has given and got for the week, for those who have', r['med'])
        print(ok(r['uke'] == [True, True, True] and r['step']), 'the week\'s card counts the givers\' points in the step, and says how many they are', r['uke'], r['step'])
        r2 = await ev("""(async () => { const R = {}, b = S.boat;
          __DB.tows = [{id:71, user:'Oda_Nord', boat:'Fjordbris', age:30}]; b.status = 'idle'; b.v = 0; PTOW._P.at = 0; PTOW._P.busy = false; PTOW._P.open = []; PTOW._P.seen = {}; const m0 = (S.msgs || []).length;
          PTOW.tick(); await __w(600); const o = PTOW._P.open; R.open = o.map(x => [x.id, !!x.lag]); const g = PTOW.svg(1);
          R.svg = [(g.match(/Fra laget/g) || []).length, (g.match(/Trenger slep/g) || []).length]; R.tmsg = (S.msgs || []).slice(m0).map(m => String(m.from || m.f || m.who || JSON.stringify(m).slice(0, 60))).filter(x => /Slep/.test(x));
          LAG2._HP.towAt = 0; PHONE.show(true); PHONE.open('lag'); __tap('#phView [data-pa="lgTab"][data-t="kan"]'); await __w(500);
          const tw = document.getElementById('lgTow'); const tt = tw ? __n(tw.innerText) : ''; R.kan = /Fra laget/.test(tt) && /Oda_Nord/.test(tt) && /roper om slep/.test(tt) && !/Fremmed/.test(tt);
          b.status = 'port'; return R; })()""")
        r.update(r2)
        print(ok(r['marksGet']), 'the marks shared with her are read from the new lag\'s list', r['marksGet'])
        print(ok(r['open'] == [[71, True], [72, False]] and r['svg'] == [1, 2] and r['kan'] and sum('Fra laget' in x for x in r['tmsg']) == 1 and len(r['tmsg']) == 2), 'a member\'s call for a tow says «Fra laget» in the chart, in the message the first time it is seen, and in the lag\'s channel; another player\'s call does not', r['open'], r['svg'], r['kan'], r['tmsg'])
        await shot('lag2-hjelp-kanal-staaende.png')

        # lying, and after a restart both the giver's ice and what she got stand
        await pg.set_viewport_size({'width': 1280, 'height': 800}); await pg.wait_for_timeout(250)
        r = await ev("""(async () => { const R = {}; __tap('#phView [data-pa="lgTab"][data-t="lag"]'); await __w(400); PHONE.render(); await __w(150);
          R.h = Math.min(...[...document.querySelectorAll('#phView .lg-hp button')].map(e => Math.round(e.getBoundingClientRect().height)));
          const w = document.getElementById('phView').getBoundingClientRect(); R.fits = [...document.querySelectorAll('#phView .lg-hp, #phView .lg-hp .lg-hpr')].every(c => { const q = c.getBoundingClientRect(); return q.left >= w.left - 1 && q.right <= w.right + 1; });
          const el = document.querySelector('#phView .lg-hp'); if (el) el.scrollIntoView(); await __w(100); return R; })()""")
        print(ok(r['h'] >= 48 and r['fits']), 'lying (1280x800): everything to tap on the card is 48 px, and the rows stay inside the phone', [r['h'], r['fits']])
        await shot('lag2-hjelp-liggende.png')
        r = await ev("""(async () => { const R = {}; LAG2._HP.towAt = 0; __tap('#phView [data-pa="lgTab"][data-t="kan"]'); await __w(500);
          const tw = document.getElementById('lgTow'), w = document.getElementById('phView').getBoundingClientRect(), q = tw.querySelector('.lg-tow').getBoundingClientRect();
          R.kan = /Fra laget/.test(__n(tw.innerText)) && q.left >= w.left - 1 && q.right <= w.right + 1 && q.height > 20; document.getElementById('phView').scrollTop = 0;
          S.boat.status = 'idle'; S.boat.v = 0; PTOW._P.at = 0; PTOW._P.busy = false; LAG2._HP.towAt = 0; PTOW.tick(); await __w(600); S.boat.status = 'port';
          PHONE.show(false); openPlotter(); view.cx = S.boat.pos.x; view.cy = S.boat.pos.y; applyView(); renderDyn(); await __w(300); R.map = [...document.querySelectorAll('.lbl-ptow')].map(e => e.textContent).filter(t => /Fra laget/.test(t)).length; return R; })()""")
        print(ok(r['kan'] and r['map'] == 1), 'lying: the call for a tow from the lag stands in the channel inside the phone, and the chart\'s label says «Fra laget»', r)
        await shot('lag2-hjelp-slep-liggende.png')
        await ev("(async () => { PHONE.show(true); PHONE.open('lag'); await __w(200); __tap('#phView [data-pa=\"lgTab\"][data-t=\"kan\"]'); await __w(300); })()"); await shot('lag2-hjelp-kanal-liggende.png')
        want = await ev("""(() => { S.boat.ice = 123; TAB.held = true; save(); window.removeEventListener('pagehide', save); return [S.boat.ice, S.lgHp.upto, S.lgHp.pend.is, achC('hjelp'), Math.round(baitOf(S.pgear).sild), baitOf(S.pgear).reke]; })()""")
        await pg.reload(); await pg.wait_for_function("typeof S !== 'undefined' && S && S.boat && S.lgHp", timeout=90000)
        got = await ev("[S.boat.ice, S.lgHp.upto, S.lgHp.pend.is, achC('hjelp'), Math.round(baitOf(S.pgear).sild), baitOf(S.pgear).reke]")
        print(ok(got == want and want[1:] == [8, 50, 4, 25, 20]), 'after a restart the save stands: the ice, the bait given and got, the last row taken, what waits and the badge\'s count', want, got)
        print('errors:', errs[:3]); await br.close()

asyncio.run(main())
