"""Fiskarlag 2 FL8, fadder and recruitment (steg 206; ui/10x-lag.js, ui/10f-cloud.js lagLinkClaim, core/09r-lag.js LAG_FAD,
supabase/migrations/20261208080000_lag2_fadder.sql, docs/planer/fiskarlag-2-fadder.md). The link ?lag=<code> is kept on the device and
taken out of the address; a guest and a player in the first trip hand nothing in, and a registered player does, once: in the lag with
a message, a full lag with a message, already in a lag with nothing said, and a call that fails keeps the code. The card «Få med
flere» gives every member the link and says what it does in the lag's mode; a closed lag gives a member none. A member with ten
years has «Jeg tar imot lærlinger»; the fadder sees the apprentice's chapters with what is left by name and nothing else, and gives
the first ice and bait out of her own stock (both or nothing, back when the server says no, settled by the server when cut off). The
server's counts make the badges and never lower them. An apprentice is told who her fadder is before her game says anything, then it
says the ids of the milestones only, once per change, and nothing after she has turned it off. No kroner move. Everything to tap is
48 px. A mock stands in for the database. Pictures in both formats (lag2-fadder-*.png). Prints OK or FEIL per check."""
from _env import GAME, OUT, boot
import asyncio, os
from playwright.async_api import async_playwright

ok = lambda c: 'OK  ' if c else 'FEIL'
CODE = 'abcdef0123'

MOCK = """(() => { const b = S.boat; b.type = 'sjark'; applyVessel(); window.__calls = []; window.__fail = ''; window.__claim = 'ok'; window.__gift = 'ok'; window.__shared = [];
  const DB = window.__DB = {lag:null, rank:0, mode:'open', kv:{on:false, mine:[], rows:[{id:'aaaaaaaaaa', user:'Oda_Nord', me:false, days:1, q:[{sp:'torsk', left:12500, limit:30000}, {sp:'hyse', left:800, limit:4000}]}], sum:{torsk:{left:12500, limit:30000, n:1}, hyse:{left:800, limit:4000, n:1}}},
    fd:{lag:true, on:false, years:12, n:0, gp:0, gave:[], verv:{max:5, total:0, week:0, rows:[]}, fadder:null, laer:[], max:{vpts:5, vweek:5, fpts:5, fweek:3, lag:100, years:10, cap:3, new:14}}};
  const LAG = () => ({id:9, name:'Nordavind', col:3, mode:DB.mode, lang:'no', at:'', n:3, cap:30, reg:'nord'});
  const MEM = [{id:'c0ffee0001', user:'Meg', boat:'Havbris', rank:0, me:true, on:true, st:'port', days:0, land:false}, {id:'aaaaaaaaaa', user:'Oda_Nord', boat:'Fjordbris', rank:2, me:false, on:true, st:'sailing', days:0, land:false}];
  window.cloudRpc = async (fn, a) => { __calls.push([fn, a]);
    if (__fail === fn) throw new Error('rpc ' + fn + ' 503');
    if (fn === 'lag2_get') return DB.lag ? {lag:LAG(), rank:DB.rank, members:MEM, asks:[], invs:[]} : {lag:null, inv:[], asked:[]};
    if (fn === 'lag2_lenke_claim'){ if (__claim === 'ok') DB.lag = true; return __claim; }
    if (fn === 'lag2_lenke_get') return DB.lag ? {ok:true, code:'0a1b2c3d4e', mode:DB.mode, direct:DB.mode === 'open' || DB.rank >= 1, max:5, week:DB.fd.verv.week, total:DB.fd.verv.total} : {ok:false};
    if (fn === 'lag2_fadder_get') return JSON.parse(JSON.stringify(DB.fd));
    if (fn === 'lag2_pos') return DB.pos || [];
    if (fn === 'lag2_kvote_get'){ const K = DB.kv; return {lag:true, on:K.on, rows:(K.on ? [{id:'c0ffee0001', user:'Meg', me:true, days:0, q:K.mine}] : []).concat(K.rows), sum:K.sum}; }
    if (fn === 'lag2_kvote_put'){ DB.kv.on = true; DB.kv.mine = a.p_q; return 'ok'; }
    if (fn === 'lag2_kvote_off'){ DB.kv.on = false; DB.kv.mine = []; return 'ok'; }
    if (fn === 'lag2_fadder_set'){ DB.fd.on = !!a.p_on; return 'ok'; }
    if (fn === 'lag2_laer_vis'){ if (DB.fd.fadder) DB.fd.fadder.vis = !!a.p_on; return 'ok'; }
    if (fn === 'lag2_laer_put') return {ok:true, vis:true};
    if (fn === 'lag2_fadder_gift'){ if (__fail === 'gift-before') throw new Error('rpc lag2_fadder_gift 503');
      const r = __gift; if (r === 'ok'){ const x = DB.fd.laer.find(q => q.id === a.p_target); if (x) x.gift = true; DB.fd.gave.push(a.p_target); }
      if (__fail === 'gift-after') throw new Error('rpc lag2_fadder_gift 503'); return r; }
    if (fn === 'lag2_avtale_get') return {lag:!!DB.lag, w:48, from:0, to:0, now:0, gh:0, rank:0, left:3, open:true, due:[], cur:[], prev:[], wishes:[], ports:[],
      uke:{pts:290, gp:12, gp_me:0, step:1, n:3, done:false, steps:[300, 800, 1500], min:20, loads:5, members:[], me:{kg:1000, hold:5000, pts:4, kr:[0, 0, 0]}, place:2, of:5}};
    if (fn === 'lag2_help_get') return {lag:!!DB.lag, w:48, due:{n:0, upto:0}, asks:[], left:{asks:3, gifts:10, kr:4000}, gave:[], got:[], thanks:[], members:[], gp:0};
    if (fn === 'lag2_coop_get') return {mine:[], offers:[], due:{kr:0, kg:0, n:0, upto:0}};
    if (fn === 'lag2_chat_get') return {lag:true, lines:[], gone:[], notice:null, rank:0}; if (fn === 'pub_blocks') return [];
    if (fn === 'lag2_tows' || fn === 'lag2_marks_get' || fn === 'lag2_mottak_top' || fn === 'lag2_find') return []; if (fn === 'lag2_of') return {}; if (fn === 'lag2_chat_n') return 0;
    if (fn === 'listings_get') return {list:[], mine:[], now:new Date().toISOString()};
    if (fn === 'friend_code') return 'ABC234'; if (fn === 'friends_get') return {code:'ABC234', friends:[], in:[], out:[]};
    return 'ok'; };
  try { Object.defineProperty(navigator, 'share', {configurable:true, value:async d => { __shared.push(d); }}); } catch (e){}
  window.__w = ms => new Promise(f => setTimeout(f, ms)); window.__n = v => String(v || '').replace(/\\s+/g, ' '); window.__txt = () => __n(document.getElementById('phView').innerText);
  window.__tap = sel => { const el = document.querySelector(sel); if (!el || el.disabled) return false; el.click(); return true; };
  window.__took = () => { const t = document.getElementById('toast'); return t ? t.textContent : ''; };
  window.__fn = n => __calls.filter(c => c[0] === n).map(c => c[1]);
  window.__key = () => { try { return JSON.parse(localStorage.getItem('dsb_lag') || 'null'); } catch (e){ return 'bad'; } };
  window.__msgs = m0 => (S.msgs || []).slice(m0).map(m => m.no || '');
  window.__fd = async () => { LAG2._FD.at = 0; LAG2.fdFetch(true); await __w(300); };
  window.__on = () => { CLOUD.on = true; CLOUD.guest = false; CLOUD.user = {id:'user_x', email:'x@y.no'}; };
  window.__open = async () => { __on(); LAG2._G.off = false; LAG2._G.d = null; LAG2._G.at = 0; LAG2._G.tab = 'lag'; PHONE.show(true); PHONE.open('lag'); LAG2.fetch(true); await __w(350); await __fd(); PHONE.render(); await __w(350); PHONE.render(); await __w(100); }; })()"""


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--disable-gpu-compositing'])
        pg = await (await br.new_context(viewport={'width': 800, 'height': 1280})).new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg, GAME.replace('index.html#', 'index.html?lag=' + CODE.upper() + '&x=1#'))
        ev = pg.evaluate
        shot = lambda n: pg.screenshot(path=os.path.join(OUT, n))
        r = await ev("({key:(() => { try { return JSON.parse(localStorage.getItem('dsb_lag')); } catch (e){ return null; } })(), q:location.search, hash:location.hash.length > 3})")
        print(ok(r['key'] and r['key']['c'] == CODE and r['q'] == '?x=1' and r['hash']), 'the link ?lag=<code> is kept on the device and taken out of the address; the rest of the address stands', r)
        await pg.evaluate(MOCK)

        # the code is handed in only by a registered player out of the first trip, once
        r = await ev("""(async () => { const R = {}, m0 = S.msgs.length;
          CLOUD.on = true; CLOUD.user = {id:'g1'}; CLOUD.guest = true; await lagLinkClaim(); R.guest = [__fn('lag2_lenke_claim').length, !!__key()];
          __on(); S.tut = {v:2}; const pr = lagLinkClaim(); S.tut = null; await pr; R.tut = [__fn('lag2_lenke_claim').length, !!__key()];
          TAB.held = true; await lagLinkClaim(); TAB.held = false; R.held = [__fn('lag2_lenke_claim').length, !!__key()];
          __fail = 'lag2_lenke_claim'; await lagLinkClaim(); __fail = ''; R.cut = [__fn('lag2_lenke_claim').length, !!__key()];
          __claim = 'guest'; await lagLinkClaim(); R.srvGuest = [!!__key(), __msgs(m0).length];
          __claim = 'ok'; __calls.length = 0; await lagLinkClaim(); await __w(400); R.ok = [__fn('lag2_lenke_claim'), __key(), __msgs(m0).filter(x => /lenke/.test(x)), !!LAG2.mine()];
          await lagLinkClaim(); R.once = __fn('lag2_lenke_claim').length;
          const again = async (ans) => { localStorage.setItem('dsb_lag', JSON.stringify({c:'abcdef0123', at:Date.now()})); __claim = ans; const m = S.msgs.length; await lagLinkClaim(); return [__key(), __msgs(m).join(' ')]; };
          R.inn = await again('in'); R.full = await again('full'); R.asked = await again('asked'); R.closed = await again('closed'); R.gone = await again('gone');
          localStorage.setItem('dsb_lag', JSON.stringify({c:'abcdef0123', at:Date.now() - 31 * 864e5})); __calls.length = 0; await lagLinkClaim(); R.old = [__key(), __fn('lag2_lenke_claim').length];
          localStorage.setItem('dsb_lag', '{"c":"<script>","at":1}'); await lagLinkClaim(); R.bad = [__key(), __fn('lag2_lenke_claim').length]; __claim = 'ok';
          return R; })()""")
        print(ok(r['guest'] == [0, True] and r['tut'] == [0, True] and r['held'] == [0, True] and r['cut'] == [1, True] and r['srvGuest'] == [True, 0]),
              'a guest, a player in the first trip and a page that does not have the game hand nothing in and keep the code; a call that fails, or a server that says «guest», keeps it too', {k: r[k] for k in ('guest', 'tut', 'held', 'cut', 'srvGuest')})
        print(ok(r['ok'][0] == [{'p_code': CODE}] and r['ok'][1] is None and len(r['ok'][2]) == 1 and 'Du er med i fiskarlaget' in r['ok'][2][0] and r['ok'][3] and r['once'] == 1),
              'a registered player hands the code in once: she is in the lag, is told so in one message, and the code is forgotten', r['ok'], r['once'])
        print(ok(r['inn'] == [None, ''] and r['full'][0] is None and 'er fullt' in r['full'][1] and 'Søknaden din er sendt' in r['asked'][1] and 'inviterer' in r['closed'][1] and 'gjelder ikke lenger' in r['gone'][1] and r['old'] == [None, 0] and r['bad'] == [None, 0]),
              'one who is in a lag hears nothing and stays where she is; a full lag, a request, a closed lag and a dead link are said in plain words; a code older than thirty days or not a code is dropped unasked', {k: r[k] for k in ('inn', 'full', 'asked', 'closed', 'gone', 'old', 'bad')})

        # «Få med flere»: the link for a member, and what it does in the lag's mode
        r = await ev("""(async () => { const R = {}; await __open(); const card = () => { const c = document.querySelector('#phView .lg-verv'); return c ? __n(c.innerText) : ''; };
          const t = card(); R.open = /Få med flere/.test(t) && /blir med i laget etter første tur/.test(t) && /gir 5 poeng til lagets uke/.test(t) && /Høyst 5 i uka teller/.test(t) && /Denne uka: 0 av 5/.test(t);
          const f = document.getElementById('lgLink'); R.url = f ? f.value : ''; R.ro = f ? f.readOnly : false;
          __tap('#phView [data-pa="lgShare"]'); await __w(200); R.share = __shared.map(d => [d.url, /Fiskarlaget Nordavind/.test(d.text)]);
          R.h = Math.min(...[...document.querySelectorAll('#phView .lg-verv button, #phView .lg-verv input')].map(e => Math.round(e.getBoundingClientRect().height)));
          const w = document.getElementById('phView').getBoundingClientRect(); R.fits = [...document.querySelectorAll('#phView .lg-verv, #phView .lg-verv input')].every(c => { const q = c.getBoundingClientRect(); return q.left >= w.left - 1 && q.right <= w.right + 1; });
          __DB.mode = 'ask'; LAG2.fetch(true); await __w(400); PHONE.render(); await __w(100); R.ask = /søker om plass/.test(card()) && !!document.querySelector('#phView [data-pa="lgShare"]');
          __DB.rank = 1; LAG2.fetch(true); await __w(400); PHONE.render(); await __w(100); R.board = /Lenka di er en invitasjon/.test(card()) && /Inviter til laget/.test(card());
          __DB.rank = 0; __DB.mode = 'closed'; LAG2.fetch(true); await __w(400); PHONE.render(); await __w(100); R.closed = /Bare lenker fra formannen og styret/.test(card()) && !document.querySelector('#phView [data-pa="lgShare"]') && !document.getElementById('lgLink');
          __DB.mode = 'open'; LAG2.fetch(true); await __w(400); PHONE.render(); await __w(100); return R; })()""")
        print(ok(r['open'] and r['url'] == 'https://detstorebla.no/?lag=0a1b2c3d4e' and r['ro'] and r['share'] == [['https://detstorebla.no/?lag=0a1b2c3d4e', True]]),
              'every member has «Del lenka til laget»: the link to detstorebla.no with her code, shared with the phone\'s own menu, with what a new player gives and how many count a week', {k: r[k] for k in ('open', 'url', 'ro', 'share')})
        print(ok(r['ask'] and r['board'] and r['closed']), 'the card says what the link does in this lag: a request in a lag by request, an invitation from the board, and no link from a member of a closed lag', {k: r[k] for k in ('ask', 'board', 'closed')})
        print(ok(r['h'] >= 48 and r['fits']), 'standing (800x1280): everything to tap on «Få med flere» is 48 px and inside the phone', [r['h'], r['fits']])

        # the fadder: the switch, the apprentices' ticks, and the first ice and bait
        r = await ev("""(async () => { const R = {}, b = S.boat, B = baitOf(S.pgear); for (const k in B) B[k] = 0; b.ice = 100; B.sild = 45; S.cash = 50000; window.__cash0 = S.cash;
          const card = () => [...document.querySelectorAll('#phView .lg-fad')].map(c => __n(c.innerText)).join(' || ');
          __DB.fd.years = 4; await __fd(); PHONE.render(); await __w(100); R.young = card();
          __DB.fd.years = 12; await __fd(); PHONE.render(); await __w(100); R.can = /Lærlinger/.test(card()) && /du tar ikke imot/.test(card()) && !!document.querySelector('#phView [data-pa="lgFdOn"][data-on="1"]');
          __calls.length = 0; __tap('#phView [data-pa="lgFdOn"]'); await __w(500); PHONE.render(); await __w(100); R.set = [__fn('lag2_fadder_set'), /du tar imot/.test(card()), /Ingen lærlinger ennå/.test(card())];
          const c0 = ACH.filter(a => a.ch === 0).map(a => a.id);
          __DB.fd.laer = [{id:'1111111111', user:'Nils_Ny', vis:true, d:c0.slice(0, 5).concat(['equip']), ch:[], gift:false}, {id:'2222222222', user:'Tora_Ny', vis:false, d:[], ch:[], gift:false}];
          const m0 = S.msgs.length; await __fd(); PHONE.render(); await __w(100); const t = card();
          R.laer = /Nils_Ny/.test(t) && /Fars båt · 5 av 7/.test(t) && /Gjenstår: /.test(t) && /Første natt i køya/.test(t) && /Egen skipper · 1 av 7/.test(t) && /en skjult milepæl/.test(t) && !/Kjent på kysten/.test(t);
          R.off = /Tora_Ny/.test(t) && /Har slått av visningen av milepæler/.test(t);
          R.newMsg = __msgs(m0).filter(x => /du er fadderen/.test(x)).length; await __fd(); R.newOnce = __msgs(m0).filter(x => /du er fadderen/.test(x)).length;
          const gb = id => document.querySelector('#phView [data-pa="lgFdGift"][data-id="' + id + '"]');
          R.noIce = gb('1111111111').disabled && /Du trenger 200 kg is og 20 kg av ett agn om bord/.test(t);
          R.h = Math.min(...[...document.querySelectorAll('#phView .lg-fad button')].map(e => Math.round(e.getBoundingClientRect().height)));
          const w = document.getElementById('phView').getBoundingClientRect(); R.fits = [...document.querySelectorAll('#phView .lg-fad, #phView .lg-fad .lg-hpr')].every(c => { const q = c.getBoundingClientRect(); return q.left >= w.left - 1 && q.right <= w.right + 1; });
          b.ice = 700; PHONE.render(); await __w(100); R.canGive = !gb('1111111111').disabled;
          const h0 = achC('hjelp'); __calls.length = 0; __tap('#phView [data-pa="lgFdGift"][data-id="1111111111"]'); await __w(500); PHONE.render(); await __w(100);
          R.give = [__fn('lag2_fadder_gift'), b.ice, B.sild, achC('hjelp') - h0, S.cash === __cash0, S.lgFad.out.length, /Første is og agn gitt/.test(card()), __took()];
          // the server says no: both are back
          __gift = 'cap'; __tap('#phView [data-pa="lgFdGift"][data-id="2222222222"]'); await __w(500); R.no = [b.ice, B.sild, achC('hjelp') - h0, S.lgFad.out.length, __took()]; __gift = 'ok';
          // cut off before the server got it: back; after it got it: out, and counted
          PHONE.render(); await __w(100); __fail = 'gift-before'; __tap('#phView [data-pa="lgFdGift"][data-id="2222222222"]'); await __w(700); R.before = [b.ice, B.sild, achC('hjelp') - h0, S.lgFad.out.length];
          PHONE.render(); await __w(100); __fail = 'gift-after'; __tap('#phView [data-pa="lgFdGift"][data-id="2222222222"]'); await __w(700); __fail = ''; R.after = [b.ice, B.sild, achC('hjelp') - h0, S.lgFad.out.length];
          return R; })()""")
        print(ok(r['young'] == '' and r['can'] and r['set'] == [[{'p_on': True}], True, True]), 'a member with ten years of sea time has «Jeg tar imot lærlinger», one tap; one with fewer has no such card', r['young'], r['can'], r['set'])
        print(ok(r['laer'] and r['off'] and r['newMsg'] == 2 and r['newOnce'] == 2),
              'the fadder sees the apprentice\'s open chapters with how many are taken and what is left by name (a hidden one unnamed, a chapter not open not shown), and nothing of one who has turned it off; a new apprentice is said once', {k: r[k] for k in ('laer', 'off', 'newMsg', 'newOnce')})
        print(ok(r['noIce'] and r['canGive'] and r['give'][:7] == [[{'p_target': '1111111111', 'p_sub': 'sild'}], 500, 25, 2, True, 0, True] and '200 kg is' in r['give'][7]),
              'the first ice and bait: closed with the ground without 200 kg of ice and 20 kg of a bait; one tap sends the apprentice and the bait, takes both out of the fadder\'s own stock and no kroner, and counts in «Hjelpsom»', r['noIce'], r['canGive'], r['give'])
        print(ok(r['no'][:4] == [500, 25, 2, 0] and 'på ett døgn' in r['no'][4] and r['before'] == [500, 25, 2, 0] and r['after'] == [300, 5, 4, 0]),
              'when the server says no, the ice and the bait are back; a gift cut off on its way is settled by what the server has', r['no'], r['before'], r['after'])
        print(ok(r['h'] >= 48 and r['fits']), 'standing: everything to tap on the fadder\'s card is 48 px and inside the phone', [r['h'], r['fits']])
        await ev("(() => { const el = document.querySelector('#phView .lg-fad'); if (el) el.scrollIntoView(); })()"); await pg.wait_for_timeout(150); await shot('lag2-fadder-staaende.png')

        # the honour: the server's counts make the badges, a chapter is said once, and the counts never go down
        r = await ev("""(async () => { const R = {}, A = achState(), m0 = S.msgs.length; window.__achOn = true;
          R.b0 = [achC('fadder'), achC('lverv'), A.l.fadder || 0, A.l.lverv || 0];
          __DB.fd.n = 1; __DB.fd.laer[0].ch = [0]; __DB.fd.verv = {max:5, total:2, week:2, rows:[{id:'3333333333', user:'Vera_Ny', st:'ok'}, {id:'4444444444', user:'Ulf_Ny', st:'over'}, {id:'5555555555', user:'Siv_Ny', st:'wait'}]};
          await __fd(); R.stock = [S.boat.ice, Math.round(baitOf(S.pgear).sild)]; R.b1 = [achC('fadder'), achC('lverv'), A.l.fadder || 0, A.l.lverv || 0]; const ms = __msgs(m0);
          R.msg = [ms.filter(x => /Nils_Ny har fullført kapittelet «Fars båt»/.test(x)).length, ms.filter(x => /Vera_Ny kom inn i laget med lenka di og har levert fisk. 5 poeng/.test(x)).length, ms.filter(x => /Ulf_Ny/.test(x) && /gir ingen/.test(x)).length, ms.filter(x => /Siv_Ny/.test(x)).length];
          await __fd(); R.once = __msgs(m0).length === ms.length;
          __DB.fd.n = 0; __DB.fd.verv.total = 0; await __fd(); R.b2 = [achC('fadder'), achC('lverv')]; R.cash = S.cash === __cash0; R.nogift = !A.g.fadder0 && !A.g.lverv0;
          PHONE.render(); await __w(100); R.week = /Denne uka: 2 av 5/.test(__n(document.querySelector('#phView .lg-verv').innerText)); R.uke = /12 av poengene er for gaver i «Be laget», verving og lærlinger/.test(__n(document.querySelector('#phView .lg-uke').innerText));
          PHONE.open('merker'); await __w(200); const mt = __n(document.getElementById('phone').innerText); R.app = /Læremester i laget/.test(mt) || /Verver/.test(mt); PHONE.open('lag'); await __w(200);
          return R; })()""")
        print(ok(r['b0'] == [0, 0, 0, 0] and r['b1'] == [1, 2, 1, 1] and r['b2'] == [1, 2] and r['cash'] and r['nogift']),
              'the badges «Læremester i laget» and «Verver» follow the server\'s counts, are honour only (no gift, no kroner), and never go down', r['b0'], r['b1'], r['b2'], r['cash'], r['nogift'])
        print(ok(r['msg'] == [1, 1, 1, 0] and r['once'] and r['week'] and r['uke']), 'an apprentice\'s chapter and a new member by the link are said once each, the sixth with why it gives nothing, one who has not landed not at all; the cards count the week', r['msg'], r['once'], r['week'], r['uke'], r['app'])

        print(ok(r['stock'] == [300, 5]), 'the two honorary badges leave ice and bait unchanged', r['stock'])

        # the apprentice: told first, then the ids only, once per change, and nothing when turned off
        r = await ev("""(async () => { const R = {}, m0 = S.msgs.length; __DB.fd.laer = []; __DB.fd.on = false; __DB.fd.fadder = {id:'aaaaaaaaaa', user:'Oda_Nord', vis:true, gift:true};
          // Switching roles: the apprentice has already collected the gifts for the simulated milestones.
          // Otherwise achCheck can roll a fresh ice or bait gift into the fadder's inventory before reload.
          const A = achState();
          for (const key of ['took', 'fish', 'land', 'own', 'l10']) if (!A.g[key]) A.g[key] = ['', '', -1];
          achState().d = {took:1, fish:2, land:3, hemmelig:4}; S.lgFad.sent = ''; S.lgFad.to = '';
          __calls.length = 0; await __fd(); R.first = [__fn('lag2_laer_put').length, __msgs(m0).filter(x => /Oda_Nord i laget er fadderen din/.test(x) && /bare hakene/.test(x) && /slå det av/.test(x)).length];
          await __fd(); const p1 = __fn('lag2_laer_put'); R.to = (p1[0] || {}).p_to; R.put = [p1.length, Object.keys(p1[0] || {}).join(), ((p1[0] || {}).p_d || []).every(id => typeof id === 'string' && ACH.some(a => a.id === id)), ((p1[0] || {}).p_d || []).includes('took'), ((p1[0] || {}).p_d || []).includes('hemmelig'), ((p1[0] || {}).p_d || []).includes('own')]; await __fd(); R.same = __fn('lag2_laer_put').length;
          achState().d.own = 5; await __fd(); R.change = __fn('lag2_laer_put').map(a => a.p_d.includes('own')); R.told = __msgs(m0).filter(x => /fadderen din/.test(x)).length;
          PHONE.render(); await __w(100); const t = [...document.querySelectorAll('#phView .lg-fad')].map(c => __n(c.innerText)).join(' ');
          R.card = /Fadderen din/.test(t) && /Oda_Nord er fadderen din i laget/.test(t) && /bare hakene, ingen tall, kroner eller hvor du er/.test(t) && /Første is og agn fra fadderen står under «Be laget»/.test(t);
          R.h = Math.min(...[...document.querySelectorAll('#phView .lg-fad button')].map(e => Math.round(e.getBoundingClientRect().height)));
          __calls.length = 0; __tap('#phView [data-pa="lgFdVis"]'); await __w(600); PHONE.render(); await __w(100); R.vis = [__fn('lag2_laer_vis'), /Fadderen ser ikke milepælene dine nå/.test(__txt()), !!document.querySelector('#phView [data-pa="lgFdVis"][data-on="1"]')];
          achState().d.l10 = 6; __calls.length = 0; await __fd(); await __fd(); R.offPut = __fn('lag2_laer_put').length;
          return R; })()""")
        print(ok(r['first'] == [0, 1] and r['put'] == [1, 'p_d,p_to', True, True, False, False] and r['to'] == 'aaaaaaaaaa' and r['same'] == 1 and r['change'] == [False, True] and r['told'] == 1),
              'an apprentice is told who her fadder is and what the fadder sees before her game says anything; then it says the ids of the milestones taken and which fadder they are for, and nothing else, once per change', {k: r[k] for k in ('first', 'put', 'to', 'same', 'change', 'told')})
        print(ok(r['card'] and r['h'] >= 48 and r['vis'] == [[{'p_on': False}], True, True] and r['offPut'] == 0), 'the apprentice\'s card names the fadder and what is seen, and one tap turns it off: after that her game says nothing', {k: r[k] for k in ('card', 'h', 'vis', 'offPut')})

        # the lag's quotas (steg 209): nothing of hers is said before she taps, then the rows of the meters and nothing else, again only when
        # they change, and nothing after she has turned it off
        r = await ev("""(async () => { const R = {}; const card = () => { const c = document.querySelector('#phView .lg-kvl'); return c ? __n(c.innerText) : ''; };
          const kf = async () => { LAG2._KV.at = 0; LAG2.kvFetch(true); await __w(300); PHONE.render(); await __w(100); };
          __calls.length = 0; await kf(); await kf(); const t = card();
          R.off = [/Lagets kvoter/.test(t), /du viser ikke dine/.test(t), /Laget har igjen: torsk 12,5 tonn · hyse 800 kg/.test(t), /Oda_Nord: torsk 12,5 tonn av 30 tonn · hyse 800 kg av 4 000 kg \\(i går\\)/.test(t), /Ingenting deles før du trykker/.test(t), __fn('lag2_kvote_put').length];
          R.h = Math.min(...[...document.querySelectorAll('#phView .lg-kvl button')].map(e => Math.round(e.getBoundingClientRect().height)));
          const w = document.getElementById('phView').getBoundingClientRect(); R.fits = [...document.querySelectorAll('#phView .lg-kvl, #phView .lg-kvl p')].every(c => { const q = c.getBoundingClientRect(); return q.left >= w.left - 1 && q.right <= w.right + 1; });
          __tap('#phView [data-pa="lgKvOn"][data-on="1"]'); await __w(500); await kf(); const p1 = __fn('lag2_kvote_put'), want = lagKvRows(S.t / 60);
          R.on = [p1.length, JSON.stringify(p1[0] && p1[0].p_q) === JSON.stringify(want), (p1[0] ? p1[0].p_q : []).every(x => Object.keys(x).sort().join() === 'left,limit,sp'), /du viser dine/.test(card()), /Deg: /.test(card()), S.lgKv.on];
          await kf(); await kf(); R.same = __fn('lag2_kvote_put').length;
          const real = rmMeters; rmMeters = () => [{sp:'torsk', kind:'open', limit:5000, left:1234, state:'ok'}]; await kf(); await kf(); R.change = __fn('lag2_kvote_put').map(a => a.p_q.map(x => x.left).join()).slice(-1); R.n2 = __fn('lag2_kvote_put').length; rmMeters = real;
          __calls.length = 0; __tap('#phView [data-pa="lgKvOn"][data-on="0"]'); await __w(500); await kf(); await kf();
          R.offNow = [__fn('lag2_kvote_off').length, __fn('lag2_kvote_put').length, /du viser ikke dine/.test(card()), !/Deg: /.test(card()), S.lgKv.on];
          // the save says «on» but the server does not (a save from another lag or account): nothing is said, and the save is put right
          S.lgKv.on = true; S.lgKv.sent = ''; __calls.length = 0; await kf(); R.stale = [__fn('lag2_kvote_put').length, S.lgKv.on];
          // on, and her numbers stand still: said again when the server's row is a day old, so she is not dropped as old
          __DB.kv.on = true; __DB.kv.mine = lagKvRows(S.t / 60); S.lgKv.on = true; S.lgKv.sent = lagKvRows(S.t / 60).map(r => r.sp + ':' + Math.round(r.left / 10) + ':' + Math.round(r.limit / 10)).join(','); __calls.length = 0; await kf(); const n0 = __fn('lag2_kvote_put').length;
          const g0 = cloudRpc; cloudRpc = async (fn, a) => { const r = await g0(fn, a); if (fn === 'lag2_kvote_get') r.rows[0].days = 1; return r; }; await kf(); R.again = [n0, __fn('lag2_kvote_put').length]; cloudRpc = g0;
          __tap('#phView [data-pa="lgKvOn"][data-on="0"]'); await __w(500); await kf();
          // «Avtaler»: the lag's sum by an offer where the quota is (north of 62° N), and her own quota full for other species than cod
          const north = PORTS.find(q => q.mottak && LL(q.p).lat > 66), south = PORTS.find(q => q.mottak && LL(q.p).lat < 61);
          R.sum = [/laget har 12,5 tonn kvote igjen \\(1 medlem viser\\)/.test(LAG2._kvSumTxt('torsk', north)), south ? LAG2._kvSumTxt('torsk', south) : '', LAG2._kvSumTxt('sei', north), !!south];
          const real2 = rmMeters; rmMeters = () => [{sp:'hyse', kind:'max', limit:4000, left:0, state:'full'}, {sp:'torsk', kind:'by', limit:2000, left:0, state:'full'}]; LAG2._KV.full = null;
          R.full = [LAG2._spFull('hyse', north), south ? LAG2._spFull('hyse', south) : false, LAG2._spFull('sei', north)]; rmMeters = real2; LAG2._KV.full = null;
          const el = document.querySelector('#phView .lg-kvl'); if (el) el.scrollIntoView(); await __w(100); return R; })()""")
        print(ok(r['stale'] == [0, False] and r['again'] == [0, 1] and r['sum'] == [True, '', '', True] and r['full'] == [True, False, False]),
              'the lag\'s quotas: a save that says «on» where the server does not says nothing and is put right; numbers that stand still are said again when the server\'s row is a day old; «Avtaler» has the lag\'s sum by an offer north of 62° N and not south of it, and her own full quota of haddock is marked there', {k: r[k] for k in ('stale', 'again', 'sum', 'full')})
        print(ok(r['off'] == [True, True, True, True, True, 0] and r['on'] == [1, True, True, True, True, True] and r['same'] == 1 and r['change'] == ['1234'] and r['n2'] == 2 and r['offNow'] == [1, 0, True, True, False]),
              'the lag\'s quotas: the card shows the members who show theirs and the lag\'s sum; nothing of hers is said before she taps «Vis kvotene mine til laget», then only the meters\' rows (species, kilos left, the limit), again only when they change, and nothing after she has turned it off', r)
        print(ok(r['h'] >= 48 and r['fits']), 'standing: everything to tap on «Lagets kvoter» is 48 px and inside the phone', [r['h'], r['fits']])
        await shot('lag2-kvoter-staaende.png')

        # the members whose game is closed, on the chart where the boat last lay (steg 208, lag2_pos)
        r = await ev("""(async () => { const R = {}, b = S.boat;
          __DB.pos = [{id:'aaaaaaaaaa', user:'Oda_Nord', boat:'Fjordbris', x:b.pos.x + 1.2, y:b.pos.y + 0.8, on:false, days:2}, {id:'9999999999', user:'Fremmed', boat:'Annen', x:b.pos.x - 1, y:b.pos.y + 1, on:false, days:2}];
          __calls.length = 0; LAG2.posFetch(); await __w(300); R.asked = __fn('lag2_pos').length; view.z = 3; const g = LAG2.svg(1, []);
          R.one = [(g.match(/lagoff/g) || []).length, /Fjordbris · for 2 døgn siden/.test(g), /Annen/.test(g), /stroke:#/.test(g)];
          R.live = LAG2.svg(1, [{player:true, id:'paaaaaaaaaa'}]); __DB.pos[0].on = true; LAG2.posFetch(); await __w(300); R.now = /Fjordbris · i spillet nå/.test(LAG2.svg(1, [])); __DB.pos[0].on = false; LAG2.posFetch(); await __w(300);
          const h0 = __fail; __fail = 'lag2_pos'; LAG2.posFetch(); await __w(200); __fail = h0; R.fail = (LAG2.svg(1, []).match(/lagoff/g) || []).length;
          TAB.held = true; __calls.length = 0; LAG2.posFetch(); await __w(100); TAB.held = false; R.held = __fn('lag2_pos').length;
          __tap('#phView [data-pa="lgTab"][data-t="med"]'); await __w(300); R.note = /ser hverandre i kartet, også der båten sist lå når spillet er lukket/.test(__txt()); __tap('#phView [data-pa="lgTab"][data-t="lag"]'); await __w(300);
          PHONE.show(false); openPlotter(); view.cx = b.pos.x + 0.6; view.cy = b.pos.y + 0.4; view.z = clamp(MAP_H / 6, ZMIN, ZMAX); applyView(); renderDyn(); await __w(400);
          R.ring = (() => { const c = document.querySelector('#map .lagoff'); if (!c) return null; const st = getComputedStyle(c); return [st.fill, st.stroke === 'rgb(201, 151, 28)']; })(); R.map = [document.querySelectorAll('#map .lagoff').length, [...document.querySelectorAll('#map text')].filter(e => /Fjordbris/.test(e.textContent)).length]; return R; })()""")
        print(ok(r['asked'] == 1 and r['one'] == [1, True, False, True] and r['live'] == '' and r['now'] is True and r['fail'] == 1 and r['held'] == 0 and r['note'] and r['map'][0] == 1 and r['map'][1] >= 1 and r['ring'] == ['none', True]),
              'a member whose game is closed stands on the chart where her boat last lay, as a dashed ring in the lag\'s colour with the boat\'s name and the whole days since (never the hour); not one whose boat the chart has now, not one who is not a member; the members\' page says so; a page without the game asks nothing', r)
        await shot('lag2-pos-staaende.png')
        await ev("(async () => { PHONE.show(true); PHONE.open('lag'); await __w(200); })()")

        # lying
        await pg.set_viewport_size({'width': 1280, 'height': 800}); await pg.wait_for_timeout(250)
        r = await ev("""(async () => { const R = {}; __DB.fd.on = true; __DB.fd.fadder = null; __DB.fd.laer = [{id:'1111111111', user:'Nils_Ny', vis:true, d:ACH.filter(a => a.ch === 0).map(a => a.id).slice(0, 6), ch:[], gift:false}];
          await __fd(); PHONE.render(); await __w(150);
          R.h = Math.min(...[...document.querySelectorAll('#phView .lg-fad button, #phView .lg-verv button, #phView .lg-verv input')].map(e => Math.round(e.getBoundingClientRect().height)));
          const w = document.getElementById('phView').getBoundingClientRect(); R.fits = [...document.querySelectorAll('#phView .lg-fad, #phView .lg-verv, #phView .lg-verv input, #phView .lg-fad .lg-hpr')].every(c => { const q = c.getBoundingClientRect(); return q.left >= w.left - 1 && q.right <= w.right + 1; });
          const el = document.querySelector('#phView .lg-fad'); if (el) el.scrollIntoView(); await __w(100); return R; })()""")
        print(ok(r['h'] >= 48 and r['fits']), 'lying (1280x800): everything to tap on the two cards is 48 px and inside the phone', [r['h'], r['fits']])
        await shot('lag2-fadder-liggende.png')
        rk = await ev("(async () => { const el = document.querySelector('#phView .lg-kvl'); if (!el) return null; el.scrollIntoView(); await __w(100); const w = document.getElementById('phView').getBoundingClientRect(), q = el.getBoundingClientRect(); return [Math.min(...[...el.querySelectorAll('button')].map(e => Math.round(e.getBoundingClientRect().height))) >= 48, q.left >= w.left - 1 && q.right <= w.right + 1]; })()")
        print(ok(rk == [True, True]), 'lying: «Lagets kvoter» is inside the phone, and its button is 48 px', rk); await shot('lag2-kvoter-liggende.png')
        rl = await ev("(async () => { const b = S.boat; PHONE.show(false); view.cx = b.pos.x + 0.6; view.cy = b.pos.y + 0.4; applyView(); renderDyn(); await __w(400); const c = document.querySelector('#map .lagoff'), q = c && c.getBoundingClientRect(); return q ? [document.querySelectorAll('#map .lagoff').length, q.left > 0 && q.right < innerWidth && q.top > 0 && q.bottom < innerHeight] : null; })()")
        print(ok(rl == [1, True]), 'lying: the member\'s ring stands on the chart, inside the picture', rl); await shot('lag2-pos-liggende.png'); await ev("(async () => { PHONE.show(true); PHONE.open('lag'); await __w(200); })()")
        await ev("(() => { const el = document.querySelector('#phView .lg-verv'); if (el) el.scrollIntoView(); })()"); await pg.wait_for_timeout(150); await shot('lag2-verv-liggende.png')
        await pg.set_viewport_size({'width': 800, 'height': 1280}); await pg.wait_for_timeout(250)
        await ev("(() => { PHONE.render(); const el = document.querySelector('#phView .lg-verv'); if (el) el.scrollIntoView(); })()"); await pg.wait_for_timeout(150); await shot('lag2-verv-staaende.png')
        # after a restart the save stands
        want = await ev("""(() => { TAB.held = true; save(); window.removeEventListener('pagehide', save); return [S.boat.ice, Math.round(baitOf(S.pgear).sild), achC('fadder'), achC('lverv'), S.lgFad.out.length, S.lgFad.sent]; })()""")
        await pg.reload(); await pg.wait_for_function("typeof S !== 'undefined' && S && S.boat && S.lgFad", timeout=90000)
        got = await ev("[S.boat.ice, Math.round(baitOf(S.pgear).sild), achC('fadder'), achC('lverv'), S.lgFad.out.length, S.lgFad.sent]")
        print(ok(got == want and want[:5] == [300, 5, 1, 2, 0]), 'after a restart the save stands: the ice and the bait given, the badges\' counts and what her game last said', want, got)
        print('errors:', errs[:3]); await br.close()

asyncio.run(main())
