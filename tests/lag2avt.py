"""Fiskarlag 2 FL3, the agreements with the fish plants (steg 200; ui/10x-lag.js, core/09r-lag.js, supabase/migrations/
20261207230000_lag2_avtale.sql, docs/planer/fiskarlag-2.md): the tab «Avtaler» in the Fiskarlag app. The bonus of a finished agreement
is fetched once and booked; this week's agreements show how far they are, how many have landed and what the member's own share gives;
the plants' offers are the ones the core draws for the week (in season, the same for all), listed where the boat lies, where the lag
has an agreement or lands most, and the nearest, or by search; the formann signs with two taps (the plant's place goes along), a member
wishes and takes the wish back; a closed week offers nothing to sign; the plant's board opens under the plant; the landing page at a
plant says how far the lag's agreement there is and who leads the board, also for a player in no lag, and after the landing what went on
the agreement; an agreement filled and a bonus to fetch are said once; Kystposten's story has the lag's name. Everything to tap is 48 px.
A mock stands in for the database. Pictures in both formats (lag2-avtaler-*.png). Prints OK or FEIL per check."""
from _env import GAME, OUT, boot
import asyncio, json, os
from playwright.async_api import async_playwright

ok = lambda c: 'OK  ' if c else 'FEIL'

MOCK = """(() => { const b = S.boat; window.__calls = []; window.__real = cloudRpc; window.__c0 = {on:CLOUD.on, user:CLOUD.user};
  // (the test's harbour has no fish plant: the boat is put at the quay of the nearest one)
  const here = plantsNear(b.pos, 1)[0].pt; b.port = here.id; b.status = 'port'; b.pos = {x:here.p.x, y:here.p.y};
  const far = PORTS.filter(p => p.mottak && p.id !== here.id).sort((x, y) => dist(y.p, b.pos) - dist(x.p, b.pos))[0];
  const now = Math.round(Date.now() / 1000);
  const DB = window.__DB = {here:here.id, far:far.id, rank:2, lag:{id:9, name:'Nordavind', col:3, mode:'open', lang:'no', at:'', n:4, cap:30, reg:'nord'},
    members:[{id:'c0ffee0001', user:'Meg', boat:'Havbris', rank:2, me:true, on:true, st:'port', days:0, land:false}],
    A:{w:48, from:now - 3 * 86400, to:now + 3 * 86400 + 5 * 3600, now, gh:S.t / 60, rank:2, left:2, open:true,
       cur:[{id:21, port:here.id, sp:'sei', size:2, kg:20000, pct:7, auto:false, hit:false, got:6400, n:4, me_kg:1000, me_kr:20000}],
       prev:[{id:11, w:47, port:far.id, sp:'hyse', size:1, kg:4500, pct:4, got:5100, n:3, f:1, me_kr:315000, kr:12600, paid:false},
             {id:12, w:47, port:here.id, sp:'lyr', size:1, kg:6000, pct:4, got:2000, n:3, f:0, me_kr:10000, kr:0, paid:false}],
       wishes:[], ports:[{port:far.id, kg:9000}]},
    top:{}};
  DB.top[here.id] = [{id:5, name:'Havsula', col:2, kg:12400, n:6, mine:false}, {id:9, name:'Nordavind', col:3, kg:6400, n:4, mine:true}];
  window.cloudRpc = async (fn, a) => { __calls.push([fn, a]);
    if (fn === 'lag2_get') return DB.lag ? {lag:DB.lag, rank:DB.rank, members:DB.members, asks:[], invs:[]} : {lag:null, inv:[], asked:[]};
    if (fn === 'lag2_avtale_get') return DB.lag ? JSON.parse(JSON.stringify(Object.assign({}, DB.A, {rank:DB.rank}))) : null;
    if (fn === 'lag2_avtale_sign'){ if (!DB.A.open) return 'late'; if (DB.A.left < 1) return 'full';
      DB.A.cur.push({id:30 + DB.A.cur.length, port:a.p_port, sp:a.p_sp, size:a.p_size, kg:lagAvtKg(a.p_sp, a.p_size), pct:lagAvtPct(a.p_size), auto:false, hit:false, got:0, n:0, me_kg:0, me_kr:0}); DB.A.left--; return 'ok'; }
    if (fn === 'lag2_avtale_wish'){ DB.A.wishes = a.p_port ? [{port:a.p_port, sp:a.p_sp, size:a.p_size, n:1, mine:true}] : []; return 'ok'; }
    if (fn === 'lag2_avtale_claim'){ const x = DB.A.prev.find(q => q.id === a.p_id); if (!x || x.paid) return {ok:false, why:'paid'}; x.paid = true; return {ok:true, kr:x.kr}; }
    if (fn === 'lag2_mottak_top') return DB.top[a.p_port] || [];
    if (fn === 'lag2_find') return []; if (fn === 'lag2_of') return {};
    if (fn === 'friend_code') return 'ABC234'; if (fn === 'friends_get') return {code:'ABC234', friends:[], in:[], out:[]};
    return 'ok'; };
  window.__w = ms => new Promise(f => setTimeout(f, ms)); window.__txt = () => document.getElementById('phView').innerText;
  window.__tap = sel => { const el = document.querySelector(sel); if (!el) return false; el.click(); return true; };
  window.__took = () => { const t = document.getElementById('toast'); return t ? t.textContent : ''; };
  window.__fn = n => __calls.filter(c => c[0] === n).map(c => c[1]);
  window.__sync = async () => { LAG2._G.at = 0; LAG2.fetch(true); await __w(150); LAG2._G.av.at = 0; LAG2.avFetch(true); await __w(200); PHONE.render(); await __w(60); };
  return {here:here.name, hereId:here.id, far:far.name, farId:far.id, mottak:!!here.mottak}; })()"""


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--disable-gpu-compositing'])
        pg = await (await br.new_context(viewport={'width': 800, 'height': 1280})).new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg, GAME)
        P = await pg.evaluate(MOCK); ev = pg.evaluate
        shot = lambda n: pg.screenshot(path=os.path.join(OUT, n))
        print(ok(P['mottak']), 'the boat lies at a fish plant, and another plant is far away', P)

        # the formann: the tab, the bonus to fetch, this week's agreement, the offers
        r = await ev("""(async () => { const R = {}, m0 = S.msgs.length; CLOUD.on = true; CLOUD.user = {id:'user_x', email:'x@y.no'}; S.lgSeen = {hint:1};
          PHONE.show(true); PHONE.open('lag'); await __sync(); R.tabs = [...document.querySelectorAll('.lg-tabs button')].map(b => b.textContent);
          __tap('[data-pa="lgTab"][data-t="avt"]'); await __w(250); const t = __txt(); R.page = t.slice(0, 700);
          R.claimCard = /Hyse til /.test(t) && /Avtalen ble fylt: 5,1 tonn av 4,5 tonn/.test(t) && /Hent tillegget · 12\\s600 kr/.test(t);
          R.lost = /Lyr til /.test(t) && /Avtalen ble ikke fylt: 2 tonn av 6 tonn\\. Ingenting er tapt/.test(t);
          R.week = /Ukas avtaler/.test(t) && /Uka går til søndag kl\\. 20: 3 døgn og \\d+ timer igjen/.test(t);
          R.cur = /Sei til /.test(t) && /Middels · \\+7 %/.test(t) && /6,4 tonn av 20 tonn/.test(t) && /4 medlemmer har levert/.test(t) && /mangler 13,6 tonn/.test(t) && /Du har levert 1 tonn for 20\\s000 kr\\. Tillegget ditt når avtalen er fylt: 1\\s400 kr, og mer for hvert kilo/.test(t) && /En tegnet avtale står uka ut og kan ikke angres/.test(t);
          R.bar = document.querySelector('.lg-avt .lg-bar div').style.width;
          R.msgs = S.msgs.slice(m0).filter(m => m.from === 'Fiskarlag').map(m => m.no.slice(0, 44)); await __sync(); R.once = S.msgs.slice(m0).filter(m => m.from === 'Fiskarlag').length;
          // the offers: the plant where the boat lies first, then the one the lag lands most at; what each offers is what the core draws
          const cards = [...document.querySelectorAll('.lg-offer')]; R.ports = cards.map(c => c.querySelector('b').textContent).slice(0, 3);
          const A = LAG2._G.av.d, want = pid => lagTilbud(portById(pid), A.w, lagMonth(A.gh)).map(o => o.sp);
          const got = c => [...c.querySelectorAll('.lg-sp b')].map(e => e.textContent);
          R.offers = [got(cards[0]), want(__DB.here).map(s => SPECIES[s].no), got(cards[1]), want(__DB.far).map(s => SPECIES[s].no)];
          R.signed = /Tegnet: 20 tonn/.test(cards[0].innerText) || !want(__DB.here).includes('sei');
          R.sizes = [...cards[1].querySelectorAll('.lg-sizes')].map(z => [...z.querySelectorAll('button')].map(b => b.dataset.pa + ':' + b.dataset.z)).slice(0, 1);
          const hs = [...document.querySelectorAll('#phView .ph-btn, #phView .ph-sub button, #phView input')].map(e => Math.round(e.getBoundingClientRect().height)).filter(h => h > 0); R.minH = Math.min(...hs); R.nH = hs.length;
          return R; })()""")
        print(ok(r['tabs'][:2] == ['Laget', 'Avtaler · 1'] and r['claimCard'] and r['lost'] and r['week'] and r['cur'] and r['bar'] == '32%'),
              'the tab «Avtaler» counts the bonus to fetch; last week\'s agreements (filled with the bonus, and not filled with nothing lost); this week\'s with the bar, who has landed and the member\'s own bonus', [r['tabs'], r['bar'], r['page'][:260]])
        print(ok(len(r['msgs']) == 1 and r['once'] == 1), 'a bonus to fetch is said in a message, once', [r['msgs'], r['once']])
        print(ok(r['ports'][:2] == [P['here'], P['far']] and r['offers'][0] == r['offers'][1] and r['offers'][2] == r['offers'][3] and len(r['offers'][3]) >= 1 and r['signed'] and r['sizes'] == [['lgSign:1', 'lgSign:2', 'lgSign:3']]),
              'the offers: where the boat lies, then where the lag lands most; each plant offers what the core draws for the week, in three sizes the formann can sign', [r['ports'], r['offers'], r['sizes']])
        print(ok(r['minH'] >= 48 and r['nH'] >= 12), 'everything to tap on the tab is at least 48 px', [r['minH'], r['nH']])
        await ev("document.getElementById('phView').scrollTop = 0"); await shot('lag2-avtaler-staaende.png')
        await pg.set_viewport_size({'width': 1280, 'height': 800}); await ev("PHONE.render()"); await pg.wait_for_timeout(250); await shot('lag2-avtaler-liggende.png')
        await ev("document.querySelector('.lg-offer').scrollIntoView()"); await pg.wait_for_timeout(150); await shot('lag2-tilbud-liggende.png')
        await pg.set_viewport_size({'width': 800, 'height': 1280}); await ev("PHONE.render()"); await pg.wait_for_timeout(200)
        await ev("document.querySelector('.lg-offer').scrollIntoView()"); await pg.wait_for_timeout(150); await shot('lag2-tilbud-staaende.png')

        # the bonus is fetched once and booked; signing takes two taps and sends the plant's place; the plant's board
        r = await ev("""(async () => { const R = {}, c0 = S.cash, l0 = (S.ledger || []).length, m0 = S.msgs.length;
          __calls.length = 0; __tap('[data-pa="lgClaim"]'); await __w(400); R.claim = __fn('lag2_avtale_claim'); R.cash = S.cash - c0; R.led = (S.ledger || []).slice(l0).map(x => [x.no || x.t || '', x.kr || x.sum || 0]).slice(0, 2);
          R.msg = S.msgs.slice(m0).filter(m => m.from === 'Fiskarlag').map(m => m.no); R.gone = !document.querySelector('[data-pa="lgClaim"]') && /Tillegget er hentet/.test(__txt());
          
          const card = [...document.querySelectorAll('.lg-offer')][1], btn = () => [...document.querySelectorAll('.lg-offer')][1].querySelector('[data-pa="lgSign"][data-z="1"]'), sp = btn().dataset.sp, port = btn().dataset.port;
          __calls.length = 0; btn().click(); await __w(80); R.sign1 = __fn('lag2_avtale_sign').length; R.armed = /Trykk igjen: står uka ut/.test([...document.querySelectorAll('.lg-offer')][1].innerText);
          btn().click(); await __w(400); R.sign2 = __fn('lag2_avtale_sign'); const q = portById(port); R.xy = R.sign2.length === 1 && Math.abs(R.sign2[0].p_x - q.p.x) < 1e-6 && Math.abs(R.sign2[0].p_y - q.p.y) < 1e-6 && R.sign2[0].p_port === __DB.far && R.sign2[0].p_sp === sp && R.sign2[0].p_size === 1;
          const t = __txt(); R.after = new RegExp(SPECIES[sp].no + ' til ' + q.name).test(t) && /Tegnet: /.test([...document.querySelectorAll('.lg-offer')][1].innerText) && /Du kan tegne 1 til denne uka/.test(t);
          __calls.length = 0; R.topLbl = /Lagene som leverer her denne uka/.test(document.querySelector('.lg-offer [data-pa="lgTop"]').textContent) && /du ligger her/.test(document.querySelector('.lg-offer').innerText) && / nm unna/.test([...document.querySelectorAll('.lg-offer')][1].innerText);
          __tap('.lg-offer [data-pa="lgTop"]'); await __w(300); R.top = __fn('lag2_mottak_top'); const bd = document.querySelector('.lg-top');
          R.board = !!bd && /Fiskarlaget Havsula/.test(bd.innerText) && /ukas leverandør/.test(bd.innerText) && /12,4 tonn · 6 båter/.test(bd.innerText) && /Fiskarlaget Nordavind/.test(bd.innerText) && bd.querySelectorAll('li.me').length === 1;
          return R; })()""")
        print(ok(r['claim'] == [{'p_id': 11}] and r['cash'] == 12600 and r['gone'] and len(r['msg']) == 1 and '12' in r['msg'][0] and len(r['led']) == 1 and r['led'][0][1] == 12600),
              'the bonus is fetched with one tap, booked once (12 600 kr in the cash and the ledger), and said', [r['claim'], r['cash'], r['led'], r['msg']])
        print(ok(r['sign1'] == 0 and r['armed'] and r['xy'] and r['after']), 'signing takes a second tap, sends the plant, the species, the size and the plant\'s place, and the agreement stands on the tab', [r['sign1'], r['sign2'], r['after']])
        print(ok(r['top'] == [{'p_port': P['hereId']}] and r['board'] and r['topLbl']), 'the plant\'s board opens under the plant: the lags by kilos, the first the supplier of the week, your own marked', [r['top'], r['board']])

        # a member wishes and takes it back; a closed week has nothing to sign or wish for
        r = await ev("""(async () => { const R = {}; __DB.rank = 0; await __sync(); const b = () => [...document.querySelectorAll('.lg-offer')][1].querySelector('[data-pa="lgWish"]');
          R.wishBtn = !!b() && !document.querySelector('[data-pa="lgSign"]') && /Trykk på en størrelse for å ønske den/.test(__txt()); const d = Object.assign({}, b().dataset);
          __calls.length = 0; b().click(); await __w(400); R.wish = __fn('lag2_avtale_wish'); R.on = !!document.querySelector('.lg-size.on') && /1 ønske/.test(document.querySelector('.lg-size.on').innerText);
          __calls.length = 0; document.querySelector('.lg-size.on').click(); await __w(400); R.unwish = __fn('lag2_avtale_wish'); R.off = !document.querySelector('.lg-size.on');
          R.d = [d.port === __DB.far, +d.z];
          __DB.A.open = false; __DB.rank = 2; await __sync(); R.closed = !document.querySelector('[data-pa="lgSign"]') && !document.querySelector('[data-pa="lgWish"]') && /Nye avtaler kan tegnes fra mandag kl\\. 06/.test(__txt()) && document.querySelectorAll('.lg-size[disabled]').length >= 3;
          __DB.A.open = true; return R; })()""")
        print(ok(r['wishBtn'] and len(r['wish']) == 1 and r['wish'][0]['p_port'] == P['farId'] and r['on'] and r['unwish'] == [{'p_port': None}] and r['off']),
              'a member wishes for a size with one tap, the board sees the count, and the same tap takes the wish back', [r['wish'], r['unwish']])
        print(ok(r['closed']), 'when the week\'s agreements are closed there is nothing to sign or wish for, and the app says when the next week opens')

        # the landing page at the plant, and the note after the landing; an agreement filled is said once
        r = await ev("""(async () => { const R = {}, here = portById(__DB.here), m0 = S.msgs.length; __DB.A.cur[0].hit = true; await __sync();
          R.hitMsg = S.msgs.slice(m0).filter(m => /Laget har fylt avtalen: sei til /.test(m.no)).length; await __sync(); R.hitOnce = S.msgs.slice(m0).filter(m => /Laget har fylt avtalen/.test(m.no)).length;
          __calls.length = 0; LAG2._G.topAt = {}; LAG2._G.top = {}; let d = LAG2.dockLine(here); await __w(300); d = LAG2.dockLine(here); R.dock = d.replace(/<[^>]+>/g, '');
          R.dockOk = /På lagets avtale: Sei, 6,4 tonn av 20 tonn, \\+7 % når den er fylt/.test(R.dock) && /Ukas leverandør her: Fiskarlaget Havsula \\(12,4 tonn\\)/.test(R.dock) && !/Fiskarlag-appen/.test(R.dock);
          R.topOnce = __fn('lag2_mottak_top').length; R.notPlant = LAG2.dockLine({id:'x', mottak:false}) === '' && LAG2.dockLine(null) === '';
          S.hold.push({sp:'sei', kg:480, cls:1, n:100, fresh:100, bled:true, iced:true, hr:0}); R.aboard = /Du har 480 kg om bord/.test(LAG2.dockLine(here).replace(/<[^>]+>/g, ''));
          try { const pg = landPage(); R.inPage = /På lagets avtale/.test(pg) && pg.indexOf('På lagets avtale') < pg.indexOf('data-act="sell"'); } catch (e){ R.inPage = 'err ' + e.message; }
          S.hold.pop();
          S.lastSale = {port:here.id, t:S.t, lines:[{sp:'sei', kg:1200, kr:24000}, {sp:'torsk', kg:300, kr:15000}], total:39000}; const sl = LAG2.slipLine().replace(/<[^>]+>/g, '');
          R.slip = sl; R.slipOk = /Levert på lagets avtale: 1\\s200 kg sei\\. Tillegget på 7 % kommer når avtalen er fylt og uka er omme/.test(sl) && !/torsk/.test(sl);
          S.lastSale.t = S.t - 500; R.slipOld = LAG2.slipLine(); S.lastSale = null;
          // a player in no lag: the supplier of the week, and where the lags are
          __DB.lag = null; await __sync(); const n = LAG2.dockLine(here).replace(/<[^>]+>/g, '');
          R.noLag = /Ukas leverandør her: Fiskarlaget Havsula/.test(n) && /Lagene står i Fiskarlag-appen på telefonen/.test(n) && !/På lagets avtale/.test(n);
          // Kystposten
          const st = pressStory({kind:'avt', d:{lag:'Nord<b>avind', port:here.id, sp:'sei', kg:60000, n:5}, x:here.p.x, y:here.p.y, gh:S.t / 60});
          R.story = !!st && st.h[0] === 'Fiskarlaget Nordbavind fylte avtalen med mottaket i ' + here.name && /5 medlemmer leverte 60 tonn sei/.test(st.ing[0]) && st.big === true && pressStory({kind:'avt', d:{lag:'', port:here.id, sp:'sei', kg:1, n:3}, x:0, y:0, gh:0}) === null;
          window.cloudRpc = __real; CLOUD.on = __c0.on; CLOUD.user = __c0.user; PHONE.show(false); return R; })()""")
        print(ok(r['hitMsg'] == 1 and r['hitOnce'] == 1), 'an agreement the lag has filled is said in a message, once', [r['hitMsg'], r['hitOnce']])
        print(ok(r['dockOk'] and r['topOnce'] == 1 and r['notPlant'] and r['aboard'] and r['inPage'] is True), 'the landing page at the plant says how far the lag\'s agreement is, what you have aboard of it, and who leads the plant\'s board (asked for once), above «Lever»', [r['dock'], r['topOnce'], r['inPage']])
        print(ok(r['slipOk'] and r['slipOld'] == ''), 'after the landing the page says what went on the agreement, for a few hours', r['slip'])
        print(ok(r['noLag']), 'a player in no lag sees the supplier of the week at the plant, and where the lags are')
        print(ok(r['story']), 'Kystposten\'s story of a large agreement filled has the lag\'s name (signs that could be code taken out) and no player\'s')
        print('errors:', errs[:3]); await br.close()

asyncio.run(main())
