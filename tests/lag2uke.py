"""Fiskarlag 2 FL4, the lag's week and the leaderboard of the lags (steg 201; ui/10x-lag.js, core/09r-lag.js, supabase/migrations/
20261207235000_lag2_uke.sql, docs/planer/fiskarlag-2.md): the week's card on the tab «Laget» shows the lag's points against the three
steps, what is missing to the next, the member's own points with her kilos and what gives 100 points for her boat, and the prize they give, and the lag's place;
a member under 20 points is told what gives a prize; a step reached is said once; the tab «Medlemmer» has each member's points; a
prize to fetch stands on «Laget» (not on «Avtaler»), is booked once under its own name, and the second step brings a gift from the
coast; the tab «Topplista» lists the lags by points, this week or the last, the whole coast or one part of it, with the player's
own lag marked; a player in no lag sees the same list and a prize from the lag she has left; when the week is over the card has the
result as it was fixed; the AIS card has the lag's place;
the Sunday card has the lag's line; Kystposten's story of the fiskarlag of the week has the lag's name and no player's. Everything
to tap is 48 px. A mock stands in for the database. Pictures in both formats (lag2-uke-*.png, lag2-topp-*.png). Prints OK or FEIL
per check."""
from _env import GAME, OUT, boot
import asyncio, os
from playwright.async_api import async_playwright

ok = lambda c: 'OK  ' if c else 'FEIL'

MOCK = """(() => { window.__calls = []; window.__real = cloudRpc; window.__c0 = {on:CLOUD.on, user:CLOUD.user};
  const now = Math.round(Date.now() / 1000), hold = BOAT.holdCap;
  const DB = window.__DB = {rank:0, lag:{id:9, name:'Nordavind', col:3, mode:'open', lang:'no', at:'', n:4, cap:30, reg:'nord'},
    members:[{id:'c0ffee0001', user:'Meg', boat:'Havbris', rank:0, me:true, on:true, st:'port', days:0, land:false}, {id:'c0ffee0002', user:'Kari', boat:'Sjøsprøyt', rank:2, on:true, st:'sea', days:0, land:false},
             {id:'c0ffee0003', user:'Ola', boat:'Måken', rank:1, on:false, st:'port', days:2, land:false}, {id:'c0ffee0004', user:'Liv', boat:'Terna', rank:0, on:false, st:'port', days:9, land:false}],
    A:{lag:true, w:48, from:now - 3 * 86400, to:now + 3 * 86400 + 5 * 3600, now, gh:S.t / 60, rank:0, left:3, open:true, due:[], cur:[], prev:[], wishes:[], ports:[],
       uke:{pts:640, step:1, n:3, steps:[300, 800, 1500], min:20, loads:5, place:4, of:23, prev:{pts:910, step:2},
            me:{kg:Math.round(hold * 2.3), hold, pts:46, kr:[lagUkeKr(hold, 1, 46), lagUkeKr(hold, 2, 46), lagUkeKr(hold, 3, 46)]},
            members:[{id:'c0ffee0001', pts:46}, {id:'c0ffee0002', pts:100}, {id:'c0ffee0003', pts:100}, {id:'c0ffee0004', pts:0}]}},
    top:{'0|':{w:48, reg:'', n:23, rows:[{place:1, id:5, name:'Havsula', col:2, reg:'vest', pts:1820, m:22, fyl:3, step:3, mine:false}, {place:2, id:7, name:'Skarven', col:5, reg:'nord', pts:1210, m:14, fyl:1, step:2, mine:false},
              {place:3, id:8, name:'Brottsjø', col:1, reg:'midt', pts:790, m:9, fyl:0, step:1, mine:false}, {place:4, id:9, name:'Nordavind', col:3, reg:'nord', pts:640, m:3, fyl:1, step:1, mine:true},
              {place:5, id:11, name:'Kveldssol', col:7, reg:'sor', pts:310, m:4, fyl:0, step:1, mine:false}, {place:6, id:12, name:'Stormyra', col:8, reg:'nord', pts:120, m:2, fyl:0, step:0, mine:false}]},
         '-1|':{w:47, reg:'', n:2, rows:[{place:1, id:9, name:'Nordavind', col:3, reg:'nord', pts:910, m:5, fyl:2, step:2, mine:true}, {place:2, id:5, name:'Havsula', col:2, reg:'vest', pts:400, m:4, fyl:0, step:1, mine:false}]},
         '0|nord':{w:48, reg:'nord', n:3, rows:[{place:1, id:7, name:'Skarven', col:5, reg:'nord', pts:1210, m:14, fyl:1, step:2, mine:false}, {place:2, id:9, name:'Nordavind', col:3, reg:'nord', pts:640, m:3, fyl:1, step:1, mine:true}]},
         '0|sor':{w:48, reg:'sor', n:0, rows:[]}}};
  window.cloudRpc = async (fn, a) => { __calls.push([fn, a]);
    if (fn === 'lag2_get') return DB.lag ? {lag:DB.lag, rank:DB.rank, members:DB.members, asks:[], invs:[]} : {lag:null, inv:[], asked:[]};
    if (fn === 'lag2_avtale_get') return DB.lag ? JSON.parse(JSON.stringify(DB.A)) : {lag:false, due:JSON.parse(JSON.stringify(DB.A.due))};
    if (fn === 'lag2_avtale_claim'){ const x = DB.A.due.find(q => q.id === a.p_id); return x ? {ok:true, kr:x.kr} : {ok:false, why:'paid'}; }
    if (fn === 'lag2_avtale_done'){ DB.A.due = DB.A.due.filter(q => q.id !== a.p_id); return 'ok'; }
    if (fn === 'lag2_top') return JSON.parse(JSON.stringify(DB.top[a.p_w + '|' + a.p_reg] || {w:48, reg:a.p_reg, n:0, rows:[]}));
    if (fn === 'lag2_of'){ const o = {}; for (const h of a.p_ids) if (h === 'aaaaaaaaaa') o[h] = {id:7, name:'Skarven', col:5, mode:'open', place:2}; return o; }
    if (fn === 'lag2_mottak_top' || fn === 'lag2_find') return [];
    if (fn === 'friend_code') return 'ABC234'; if (fn === 'friends_get') return {code:'ABC234', friends:[], in:[], out:[]};
    return 'ok'; };
  window.__w = ms => new Promise(f => setTimeout(f, ms)); window.__txt = () => document.getElementById('phView').innerText;
  window.__tap = sel => { const el = document.querySelector(sel); if (!el) return false; el.click(); return true; };
  window.__fn = n => __calls.filter(c => c[0] === n).map(c => c[1]);
  window.__sync = async () => { LAG2._G.at = 0; LAG2.fetch(true); await __w(150); LAG2._G.av.at = 0; LAG2.avFetch(true); await __w(200); PHONE.render(); await __w(60); };
  return {hold, kr:DB.A.uke.me.kr}; })()"""


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--disable-gpu-compositing'])
        pg = await (await br.new_context(viewport={'width': 800, 'height': 1280})).new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg, GAME)
        P = await pg.evaluate(MOCK); ev = pg.evaluate
        shot = lambda n: pg.screenshot(path=os.path.join(OUT, n))

        # the week's card on «Laget», the step said once, the members' points
        r = await ev("""(async () => { const R = {}, m0 = S.msgs.length, K = __DB.A.uke.me.kr; CLOUD.on = true; CLOUD.user = {id:'user_x', email:'x@y.no'}; S.lgSeen = {hint:1}; S.lgPaid = {};
          PHONE.show(true); PHONE.open('lag'); await __sync(); const t = __txt(); R.page = t.slice(0, 700);
          R.tabs = [...document.querySelectorAll('.lg-tabs button')].map(b => b.textContent);
          const c = document.querySelector('.lg-uke'), ct = c ? c.innerText : '';
          R.card = /Lagets uke/.test(ct) && /trinn 1 nådd/.test(ct) && /640 poeng · mangler 160 til trinn 2/.test(ct) && /Hvert kilo teller: fem ganger båttypens lasterom gir 100 poeng, som er det meste et medlem kan gi i uka/.test(ct) && /Uka går til søndag kl\\. 20 norsk tid/.test(ct);
          R.bar = c ? c.querySelector('.lg-ubar div').style.width : ''; R.marks = c ? [...c.querySelectorAll('.lg-ubar i')].map(i => i.style.left) : []; R.steps = c ? [...c.querySelectorAll('.lg-ustep span')].map(s => s.textContent.replace(/\\s/g, '') + (s.classList.contains('on') ? '*' : '')) : [];
          R.me = ct.includes('Du har gitt 46 poeng: ' + fmt(__DB.A.uke.me.kg, 0) + ' kg levert, og ' + fmt(5 * __DB.A.uke.me.hold, 0) + ' kg gir 100 poeng for båten din. Premien din når uka er omme: ' + kr(K[0]) + ', og ' + kr(K[1]) + ' på trinn 2.'); R.meTxt = (ct.match(/Du har gitt[^\\n]*/) || [''])[0];
          R.place = /Nr\\. 4 av 23 lag denne uka · forrige uke: 910 poeng, trinn 2/.test(ct);
          R.msgs = S.msgs.slice(m0).filter(m => /Laget har nådd trinn 1 denne uka \\(640 poeng\\)/.test(m.no)).length; await __sync(); R.once = S.msgs.slice(m0).filter(m => /Laget har nådd trinn/.test(m.no)).length;
          R.line = LAG2.ukeLine();
          const hs = [...document.querySelectorAll('#phView .ph-btn, #phView .ph-sub button')].map(e => Math.round(e.getBoundingClientRect().height)).filter(h => h > 0); R.minH = Math.min(...hs);
          return R; })()""")
        print(ok(r['card'] and r['bar'] == '43%' and r['marks'] == ['20%', '53%'] and r['steps'] == ['300*', '800', '1500']), 'the week\'s card on «Laget»: the lag\'s points on a bar with the three steps, the step reached, and what is missing to the next', [r['bar'], r['marks'], r['steps'], r['page'][:260]])
        print(ok(r['me'] and r['place'] and P['kr'][0] > 0 and P['kr'][1] > P['kr'][0]), 'the member\'s own points with her kilos and what gives 100 for her boat, the prize they give at the step reached and at the next, and the lag\'s place this week and its last week', [r['meTxt'], P])
        print(ok(r['msgs'] == 1 and r['once'] == 1), 'a step the lag has reached is said in a message, once', [r['msgs'], r['once']])
        print(ok(r['tabs'] == ['Laget', 'Kanal', 'Avtaler', 'Medlemmer (4)', 'Topplista', 'Liga'] and r['minH'] >= 48), 'six tabs, and everything to tap on «Laget» is at least 48 px', [r['tabs'], r['minH']])
        print(ok(r['line'] == ['Fiskarlaget Nordavind', '640 poeng denne uka, trinn 1 nådd, nr. 4 blant lagene']), 'the Sunday card\'s line of the lag', r['line'])
        await ev("document.getElementById('phView').scrollTop = 0"); await shot('lag2-uke-staaende.png')
        await pg.set_viewport_size({'width': 1280, 'height': 800}); await ev("PHONE.render()"); await pg.wait_for_timeout(250); await shot('lag2-uke-liggende.png')
        hL = await ev("Math.min(...[...document.querySelectorAll('#phView .ph-btn, #phView .ph-sub button')].map(e => Math.round(e.getBoundingClientRect().height)).filter(h => h > 0))")
        await pg.set_viewport_size({'width': 800, 'height': 1280}); await ev("PHONE.render()"); await pg.wait_for_timeout(200)

        r = await ev("""(async () => { const R = {};
          __tap('[data-pa="lgTab"][data-t="med"]'); await __w(150); const cards = [...document.querySelectorAll('.lg-mem')].map(c => c.querySelector('.fr-row').innerText.replace(/\\s+/g, ' '));
          R.mem = cards; R.memOk = /Deg Medlem · 46 poeng/.test(cards[0]) && /Kari Formann · 100 poeng/.test(cards[1]) && /Liv Medlem · 0 poeng/.test(cards[3]) && /Poengene er ukas: inntil 100 per medlem, for fem ganger båttypens lasterom levert/.test(__txt());
          // under 20 points: what gives a prize; no points at all: no place; every step reached
          const U = __DB.A.uke, keep = JSON.parse(JSON.stringify(U)); U.me.pts = 12; U.me.kg = Math.round(U.me.hold * 0.6); U.me.kr = [0, 0, 0];
          __tap('[data-pa="lgTab"][data-t="lag"]'); await __sync(); let ct = document.querySelector('.lg-uke').innerText;
          R.low = ct.includes('Du har gitt 12 poeng: ' + fmt(U.me.kg, 0) + ' kg levert, og ' + fmt(5 * U.me.hold, 0) + ' kg gir 100 poeng for båten din. Med 20 poeng eller mer får du premie når laget når et trinn.');
          U.pts = 0; U.step = 0; U.place = null; U.of = 0; U.prev = null; U.me.pts = 0; U.me.kg = 0; await __sync(); ct = document.querySelector('.lg-uke').innerText;
          R.none = /mot trinn 1/.test(ct) && /0 poeng · mangler 300 til trinn 1/.test(ct) && /Ingen poeng ennå denne uka/.test(ct) && document.querySelector('.lg-ubar div').style.width === '0%';
          U.pts = 1730; U.step = 3; U.place = 1; U.of = 23; U.me.pts = 100; U.me.kg = U.me.hold * 7; U.me.kr = [lagUkeKr(U.me.hold, 1, 100), lagUkeKr(U.me.hold, 2, 100), lagUkeKr(U.me.hold, 3, 100)]; await __sync(); ct = document.querySelector('.lg-uke').innerText;
          R.full = /trinn 3 nådd/.test(ct) && /1\\s730 poeng · alle tre trinnene er nådd/.test(ct) && ct.includes('Du har gitt 100 poeng: ' + fmt(U.me.kg, 0) + ' kg levert, og ' + fmt(5 * U.me.hold, 0) + ' kg gir 100 poeng for båten din. Premien din når uka er omme: ' + kr(U.me.kr[2]) + '.') && document.querySelector('.lg-ubar div').style.width === '100%' && /Nr\\. 1 av 23 lag/.test(ct);
          R.fullTxt = (ct.match(/Du har gitt[^\\n]*/) || [''])[0];
          // Sunday 20:00 to Monday 06:00: the week is over, the result stands as it was fixed
          U.done = true; __DB.A.open = false; U.pts = 640; U.step = 1; U.me.pts = 46; await __sync(); ct = document.querySelector('.lg-uke').innerText;
          R.over = /uka er omme/.test(ct) && /640 poeng · laget nådde trinn 1/.test(ct) && /Ny uke begynner mandag kl\\. 06\\. Det som leveres før det, teller ikke i noen uke\\. Premien din står øverst på denne siden når den er klar\\./.test(ct) && !/mangler/.test(ct) && !/Du har gitt/.test(ct);
          __DB.A.open = true; __DB.A.uke = keep; await __sync(); return R; })()""")
        print(ok(r['memOk']), 'the tab «Medlemmer» has each member\'s points this week', r['mem'])
        print(ok(r['low'] and r['none'] and r['full'] and r['over']), 'a member under 20 points is told what gives a prize; a lag with no points has no place; with every step reached the card says so and the prize is the third step\'s; when the week is over the card has the result as it was fixed and says when the next begins', [r['low'], r['none'], r['full'], r['over'], r['fullTxt']])

        # the prize to fetch: on «Laget», booked once under its own name; the second step brings a gift from the coast
        r = await ev("""(async () => { const R = {}, m0 = S.msgs.length;
          __DB.A.due = [{id:81, port:'', sp:'', w:47, pct:0, kr:9100, name:'Nordavind', step:2}]; await __sync();
          R.tabs = [...document.querySelectorAll('.lg-tabs button')].map(b => b.textContent).slice(0, 3); const t = __txt();
          R.card = /Lagets uke: trinn 2 nådd/.test(t) && /Premien din for uka \\(Fiskarlaget Nordavind\\): etter båten din og poengene du ga laget\\./.test(t) && /Hent premien · 9\\s100 kr/.test(t) && t.indexOf('Lagets uke: trinn 2 nådd') < t.indexOf('medlemmer');
          R.said = S.msgs.slice(m0).filter(m => /Uka er omme, og laget nådde trinn 2\\. Premien din kan hentes i Fiskarlag-appen\\./.test(m.no)).length;
          __tap('[data-pa="lgTab"][data-t="avt"]'); await __w(200); R.notAvt = !document.querySelector('[data-pa="lgClaim"]'); __tap('[data-pa="lgTab"][data-t="lag"]'); await __w(150);
          const c0 = S.cash, l0 = (S.ledger || []).length, tut = typeof tutOn === 'function' && tutOn(); __calls.length = 0; __tap('[data-pa="lgClaim"]'); await __w(500);
          R.claim = [__fn('lag2_avtale_claim'), __fn('lag2_avtale_done')]; R.cash = S.cash - c0; R.led = (S.ledger || []).slice(l0).map(x => [x.no || x.t || '', x.kr || x.sum || 0]).filter(x => x[1] === 9100);
          const gift = S.ach && S.ach.g ? S.ach.g['lagu81'] : null, owed = !!(S.ach && (S.ach.owe || []).some(o => o[0] === 'lagu81')); R.gift = tut ? owed : !!gift; R.giftTxt = gift ? gift[0] : (owed ? 'owed' : '');
          const pm = S.msgs.slice(m0).filter(m => /Premien fra lagets uke er utbetalt: 9\\s100 kr\\./.test(m.no)); R.paidMsg = pm.length === 1 && (tut || /Med den fulgte en gave fra kysten: /.test(pm[0].no)); R.pm = pm.map(m => m.no);
          await __sync(); await __sync(); R.gone = !document.querySelector('[data-pa="lgClaim"]') && S.lgPaid[81] === 9100;
          // a first step's prize has no gift
          __DB.A.due = [{id:82, port:'', sp:'', w:46, pct:0, kr:2800, name:'Nordavind', step:1}]; await __sync(); const c1 = S.cash; __tap('[data-pa="lgClaim"]'); await __w(500);
          R.first = [S.cash - c1, !(S.ach && S.ach.g && S.ach.g['lagu82']) && !(S.ach && (S.ach.owe || []).some(o => o[0] === 'lagu82'))]; await __sync(); await __sync();
          return R; })()""")
        print(ok(r['tabs'] == ['Laget · 1', 'Kanal', 'Avtaler'] and r['card'] and r['said'] == 1 and r['notAvt']), 'a prize of the lag\'s week to fetch stands first on «Laget» (the tab counts it), not on «Avtaler», and is said once', [r['tabs'], r['card'], r['said'], r['notAvt']])
        print(ok(r['claim'] == [[{'p_id': 81}], [{'p_id': 81}]] and r['cash'] >= 9100 and len(r['led']) == 1 and r['led'][0][0] == 'Premie fra fiskarlagets uke' and r['gone']), 'the prize is booked once, as «Premie fra fiskarlagets uke»', [r['claim'], r['cash'], r['led']])
        print(ok(r['gift'] and r['paidMsg'] and r['first'][0] == 2800 and r['first'][1]), 'the second step brings a gift from the coast with the prize; the first step\'s prize has none', [r['giftTxt'], r['pm'], r['first']])

        # the leaderboard of the lags
        r = await ev("""(async () => { const R = {}; __calls.length = 0; __tap('.lg-uke [data-pa="lgTab"][data-t="top"]'); await __w(300);
          R.first = __fn('lag2_top'); const rows = () => [...document.querySelectorAll('.lg-lt li')].map(li => li.innerText.replace(/\\s+/g, ' ').trim());
          R.rows = rows(); R.me = [...document.querySelectorAll('.lg-lt li.me')].map(li => li.querySelector('.lg-pl').textContent);
          R.list = R.rows.length === 6 && /^1 Fiskarlaget Havsula Vestlandet · 22 medlemmer leverte · 3 avtaler fylt · trinn 3 1\\s820 p$/.test(R.rows[0]) && /^4 Fiskarlaget Nordavind Ditt lag · Nord-Norge · 3 medlemmer leverte · 1 avtale fylt · trinn 1 640 p$/.test(R.rows[3]) && /23 lag har poeng/.test(__txt());
          const hs = [...document.querySelectorAll('#phView .ph-btn, #phView .ph-sub button')].map(e => Math.round(e.getBoundingClientRect().height)).filter(h => h > 0); R.minH = Math.min(...hs); R.nH = hs.length;
          return R; })()""")
        await shot('lag2-topp-staaende.png')
        await pg.set_viewport_size({'width': 1280, 'height': 800}); await ev("PHONE.render()"); await pg.wait_for_timeout(250); await shot('lag2-topp-liggende.png')
        hT = await ev("Math.min(...[...document.querySelectorAll('#phView .ph-btn, #phView .ph-sub button')].map(e => Math.round(e.getBoundingClientRect().height)).filter(h => h > 0))")
        await pg.set_viewport_size({'width': 800, 'height': 1280}); await ev("PHONE.render()"); await pg.wait_for_timeout(200)
        r2 = await ev("""(async () => { const R = {}, rows = () => [...document.querySelectorAll('.lg-lt li')].map(li => li.innerText.replace(/\\s+/g, ' ').trim());
          __calls.length = 0; __tap('[data-pa="lgLtW"][data-w="-1"]'); await __w(300); R.last = [__fn('lag2_top'), rows().length, /^1 Fiskarlaget Nordavind .* 910 p$/.test(rows()[0] || '')];
          __tap('[data-pa="lgLtW"][data-w="0"]'); await __w(200); __calls.length = 0; __tap('[data-pa="lgLtR"][data-r="nord"]'); await __w(300); R.nord = [__fn('lag2_top'), rows().length, /^2 Fiskarlaget Nordavind/.test(rows()[1] || '')];
          __tap('[data-pa="lgLtR"][data-r="sor"]'); await __w(300); R.empty = /Ingen lag har poeng ennå denne uka/.test(__txt());
          __calls.length = 0; __tap('[data-pa="lgLtR"][data-r=""]'); await __w(200); R.kept = __fn('lag2_top').length;   // (asked for a moment ago: not asked for again)
          // a player in no lag: the first five (and no more), and a prize from the lag she has left
          __DB.lag = null; __DB.A.due = [{id:83, port:'', sp:'', w:47, pct:0, kr:4400, name:'Nordavind', step:1}]; __tap('[data-pa="lgTab"][data-t="lag"]'); await __sync(); const t = __txt();
          R.noLag = /Topplista for lag/.test(t) && rows().length === 6 && /Hent premien · 4\\s400 kr/.test(t) && /Stift et lag/.test(t) && !document.querySelector('.lg-tabs');
          __calls.length = 0; __tap('[data-pa="lgLtW"][data-w="-1"]'); await __w(300); R.noLagLast = [__fn('lag2_top').length <= 1, rows().length, /^1 Fiskarlaget Nordavind/.test(rows()[0] || '')]; __tap('[data-pa="lgLtR"][data-r="nord"]'); await __w(300); R.noLagReg = !!document.querySelector('[data-pa="lgLtR"][data-r="nord"].on'); __tap('[data-pa="lgLtW"][data-w="0"]'); __tap('[data-pa="lgLtR"][data-r=""]'); await __w(300);
          const c0 = S.cash; __tap('[data-pa="lgClaim"]'); await __w(500); R.noLagClaim = S.cash - c0;
          // the AIS card of a player in a lag: the lag's place this week
          LAG2.chip('aaaaaaaaaa'); await __w(300); const ch = LAG2.chip('aaaaaaaaaa').replace(/<[^>]+>/g, ' ').replace(/\\s+/g, ' ');
          R.chip = /Fiskarlaget Skarven Nr\\. 2 blant lagene denne uka · Åpent for alle/.test(ch); R.chipTxt = ch.slice(0, 120);
          // Kystposten
          const st = pressStory({kind:'lagu', d:{lag:'Nord<b>avind', reg:'nord', pts:1730, n:19, step:3}, x:300, y:400, gh:S.t / 60});
          R.story = !!st && st.h[0] === 'Fiskarlaget Nordbavind ble ukas fiskarlag i Nord-Norge' && /19 medlemmer leverte, og laget fikk 1\\s730 poeng og nådde trinn 3\\./.test(st.ing[0]) && pressStory({kind:'lagu', d:{lag:'X', reg:'utland', pts:5, n:1}, x:0, y:0, gh:0}) === null && pressStory({kind:'lagu', d:{lag:'', reg:'nord', pts:5, n:1}, x:0, y:0, gh:0}) === null;
          window.cloudRpc = __real; CLOUD.on = __c0.on; CLOUD.user = __c0.user; PHONE.show(false); return R; })()""")
        r.update(r2)
        print(ok(r['first'] == [{'p_w': 0, 'p_reg': ''}] and r['list'] and r['me'] == ['4']), 'the tab «Topplista»: the lags by points with the part of the coast, the members who landed, the agreements filled and the step; the player\'s own lag is marked', [r['first'], r['rows'][:2], r['me']])
        print(ok(r['minH'] >= 48 and r['nH'] >= 10 and hL >= 48 and hT >= 48), 'everything to tap on «Topplista» is at least 48 px, and on both tabs in the lying format too', [r['minH'], r['nH'], hL, hT])
        print(ok(r['last'] == [[{'p_w': -1, 'p_reg': ''}], 2, True] and r['nord'] == [[{'p_w': 0, 'p_reg': 'nord'}], 2, True] and r['empty'] and r['kept'] == 0), 'last week\'s list and one part of the coast are asked for and shown; an empty list says so; a list just fetched is not asked for again', [r['last'], r['nord'], r['empty'], r['kept']])
        print(ok(r['noLag'] and r['noLagLast'] == [True, 2, True] and r['noLagReg'] and r['noLagClaim'] == 4400), 'a player in no lag sees the leaderboard with the same choices of week and part of the coast, and fetches a prize from the lag she has left', [r['noLag'], r['noLagLast'], r['noLagReg'], r['noLagClaim']])
        print(ok(r['chip']), 'the AIS card of a player in a lag has the lag\'s place this week', r['chipTxt'])
        print(ok(r['story']), 'Kystposten\'s story of the fiskarlag of the week has the lag\'s name (signs that could be code taken out) and no player\'s; an unknown part of the coast or no name gives no story')
        # Romjulskampen is drawn from this club's server week. Compare all the ordinary steps with and without it.
        await pg.close()
        pg = await br.new_page(viewport={'width': 412, 'height': 880})
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg, GAME)
        await pg.evaluate(MOCK)
        await pg.evaluate("""async () => {
          CLOUD.on = true; CLOUD.user = {id:'user_x'}; S.lgSeen = {hint:1}; S.lgPaid = {}; JUL.off = false;
          const from = Date.UTC(2026,11,28,5)/1000, to = Date.UTC(2027,0,3,19)/1000;
          Object.assign(__DB.A, {w:51, from, to, now:from});
          Object.assign(__DB.A.uke, {pts:199, gp:0, step:0});
          PHONE.show(true); PHONE.open('lag'); await __sync();
        }""")
        for lang, w, h in [('no', 800, 1280), ('en', 1280, 800)]:
            await pg.set_viewport_size({'width': w, 'height': h})
            await pg.wait_for_timeout(350)  # let the phone slide into place
            for gp in [0, 1]:
                card = await pg.evaluate("""([lang, gp]) => {
                  S.lang = lang; LAG2._G.av.d.uke.gp = gp; PHONE.render();
                  const e = document.querySelector('.lg-jul'); if (!e) return {};
                  e.scrollIntoView({block:'center'});
                  return {text:e.innerText, art:!!e.querySelector('svg'), fits:e.scrollWidth <= e.clientWidth + 1};
                }""", [lang, gp])
                word = ('låst opp' if gp else '1 poeng') if lang == 'no' else ('unlocked' if gp else '1 more point')
                print(ok(word in card.get('text', '') and card['art'] == bool(gp) and card['fits']), 'holiday goal with 199 points and', gp, 'gift point', lang, card)
                await pg.screenshot(path=os.path.join(OUT, f'romjulslag-{lang}-{gp}.png'))
        holiday = await pg.evaluate("""() => {
          const G = LAG2._G, A = G.av.d, U = A.uke, cash = S.cash;
          const plain = () => { PHONE.render(); const c = document.querySelector('.lg-uke').cloneNode(true);
            c.querySelector('.lg-jul')?.remove(); return c.innerHTML; };
          A.now = Date.UTC(2027,0,2)/1000; U.gp = 0;
          const same = [200,299,300,800,1500].every(p => {
            U.pts = p; U.step = U.steps.filter(n => n <= p).length; JUL.off = true; const c = plain(); JUL.off = false;
            return c === plain() && !!document.querySelector('.lg-jul svg');
          });
          const visible = () => { PHONE.render(); return !!document.querySelector('.lg-jul'); };
          A.now = A.to - 1; G.av.received = Date.now() - 2000; const ended = !visible();
          A.now = A.from; const before = visible(); CLOUD.user.id = 'user_y'; const account = !visible();
          CLOUD.user.id = 'user_x'; G.lagId++; const changed = !visible();
          return {same, ended, before, account, changed, cash:S.cash === cash};
        }""")
        print(ok(all(holiday.values())), 'ordinary steps, cash, closing time and switching clubs', holiday)
        print('errors:', errs[:3]); await br.close()

asyncio.run(main())
