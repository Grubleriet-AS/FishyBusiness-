"""Fiskarlag 2 FL5, the league of the lags (steg 203; ui/10x-lag.js, core/09r-lag.js, supabase/migrations/20261208030000_lag2_liga.sql,
docs/planer/fiskarlag-2-liga.md): the tab «Liga» shows the division's table with the lags that go up and down marked in words, each
week's points, the player's own lag marked, what is missing to pass the lag above, what her own points give at each place, and last
season's result; another division is asked for and shown; when the season is closed the table says who goes up and down; a prize of
the league to fetch stands on «Laget», is said once and booked once under its own name; the division and the place stand by the
lag's name on the AIS card, on the plant's board, on the leaderboard, on the week's card and on the Sunday card; the Sesong app has the
lags' board of a season event; Kystposten's story of a division's winner has the lag's name and no player's. Everything to tap is
48 px in both formats. A mock stands in for the database. Pictures in both formats (lag2-liga-*.png, lag2-ligaais-*.png, lag2-ligatavle-*.png).
Prints OK or FEIL per check."""
from _env import GAME, OUT, boot
import asyncio, os
from playwright.async_api import async_playwright

ok = lambda c: 'OK  ' if c else 'FEIL'

MOCK = """(() => { window.__calls = []; window.__real = cloudRpc; window.__c0 = {on:CLOUD.on, user:CLOUD.user};
  const now = Math.round(Date.now() / 1000), hold = BOAT.holdCap, nm = ['Havsula', 'Skarven', 'Brottsjø', 'Nordavind', 'Kveldssol', 'Stormyra', 'Tinden', 'Båra', 'Fjordlys', 'Holmen', 'Skjæret', 'Måsen', 'Vika', 'Odden', 'Leia', 'Svaet', 'Nuten', 'Tangen', 'Sundet', 'Grunnen'];
  const rows2 = nm.map((n, i) => ({place:i + 1, id:i === 3 ? 9 : 100 + i, name:n, col:i % 12, pts:i === 19 ? 0 : 2400 - i * 110, fyl:Math.max(0, 4 - i), mv:0, mine:i === 3, wk:[i === 19 ? 0 : 1300 - i * 60, i === 19 ? 0 : 1100 - i * 50, 0, 0]}));
  const DB = window.__DB = {rank:0, lag:{id:9, name:'Nordavind', col:3, mode:'open', lang:'no', at:'', n:4, cap:30, reg:'nord'},
    members:[{id:'c0ffee0001', user:'Meg', boat:'Havbris', rank:0, me:true, on:true, st:'port', days:0, land:false}, {id:'c0ffee0002', user:'Kari', boat:'Sjøsprøyt', rank:2, on:true, st:'sea', days:0, land:false}],
    A:{lag:true, w:49, from:now - 3 * 86400, to:now + 3 * 86400 + 5 * 3600, now, gh:S.t / 60, rank:0, left:3, open:true, due:[], cur:[], prev:[], wishes:[], ports:[], liga:{div:2, place:4, pts:2070, s:12},
       uke:{pts:640, step:1, n:3, steps:[300, 800, 1500], min:20, loads:5, place:4, of:23, prev:null, me:{kg:hold, hold, pts:20, kr:[0, 0, 0]}, members:[{id:'c0ffee0001', pts:20}, {id:'c0ffee0002', pts:100}]}},
    L:{2:{s:12, w:49, wn:2, from:now - 10 * 86400, to:now + 17 * 86400, now, open:true, done:false, divs:3, div:2, n:20, size:20, up:3, down:3, hours:[2, 1, 0.5], min:20, full:400, prizes:3,
          my:{div:2, place:4, pts:2070, prizes:3}, me:{pts:146, hold, kr:[lagLigaKr(hold, 1, 146), lagLigaKr(hold, 2, 146), lagLigaKr(hold, 3, 146)]}, prev:{s:11, div:3, place:2, pts:1900, mv:1}, rows:rows2},
       1:{s:12, w:49, wn:2, from:now - 10 * 86400, to:now + 17 * 86400, now, open:true, done:false, divs:3, div:1, n:2, size:20, up:3, down:3, hours:[2, 1, 0.5], min:20, full:400,
          prizes:0, my:{div:2, place:4, pts:2070, prizes:3}, me:{pts:146, hold, kr:[lagLigaKr(hold, 1, 146), lagLigaKr(hold, 2, 146), lagLigaKr(hold, 3, 146)]}, prev:null, rows:[{place:1, id:301, name:'Toppen', col:1, pts:3900, fyl:6, mv:0, mine:false, wk:[2000, 1900, 0, 0]}, {place:2, id:302, name:'Ryggen', col:2, pts:10, fyl:0, mv:0, mine:false, wk:[10, 0, 0, 0]}]},
       3:{s:12, w:49, wn:2, from:now - 10 * 86400, to:now + 17 * 86400, now, open:true, done:false, divs:3, div:3, n:0, size:20, up:3, down:3, hours:[2, 1, 0.5], min:20, full:400, my:{div:2, place:4, pts:2070}, me:null, prev:null, rows:[]}},
    ev:[{rank:1, id:7, name:'Skarven', col:5, kg:84200, n:12, mine:false}, {rank:2, id:9, name:'Nordavind', col:3, kg:31900, n:3, mine:true}]};
  window.cloudRpc = async (fn, a) => { __calls.push([fn, a]);
    if (fn === 'lag2_get') return DB.lag ? {lag:DB.lag, rank:DB.rank, members:DB.members, asks:[], invs:[]} : {lag:null, inv:[], asked:[]};
    if (fn === 'lag2_avtale_get') return DB.lag ? JSON.parse(JSON.stringify(DB.A)) : {lag:false, due:JSON.parse(JSON.stringify(DB.A.due))};
    if (fn === 'lag2_avtale_claim'){ const x = DB.A.due.find(q => q.id === a.p_id); return x ? {ok:true, kr:x.kr} : {ok:false, why:'paid'}; }
    if (fn === 'lag2_avtale_done'){ DB.A.due = DB.A.due.filter(q => q.id !== a.p_id); return 'ok'; }
    if (fn === 'lag2_liga_get') return JSON.parse(JSON.stringify(DB.L[a.p_div || 2]));
    if (fn === 'lag2_top') return {w:49, reg:'', n:2, rows:[{place:1, id:7, name:'Skarven', col:5, reg:'nord', pts:1210, m:14, fyl:1, step:2, div:1, mine:false}, {place:2, id:9, name:'Nordavind', col:3, reg:'nord', pts:640, m:3, fyl:1, step:1, div:2, mine:true}]};
    if (fn === 'lag2_of'){ const o = {}; for (const h of a.p_ids){ if (h === 'aaaaaaaaaa') o[h] = {id:7, name:'Skarven', col:5, mode:'open', place:2, liga:{div:1, place:3, pts:3100, s:12}}; if (h === 'bbbbbbbbbb') o[h] = {id:8, name:'Nyelaget', col:6, mode:'ask', place:null, liga:{div:3, place:7, pts:0, s:12}}; if (h === 'cccccccccc') o[h] = {id:6, name:'Utenfor', col:7, mode:'open', place:null, liga:null}; } return o; }
    if (fn === 'lag2_mottak_top') return [{id:7, name:'Skarven', col:5, kg:41200, n:6, liga:{div:1, place:3, pts:3100, s:12}, mine:false}, {id:9, name:'Nordavind', col:3, kg:9800, n:2, liga:{div:2, place:4, pts:2070, s:12}, mine:true}, {id:6, name:'Utenfor', col:7, kg:500, n:1, liga:null, mine:false}];
    if (fn === 'lag2_ev_top') return JSON.parse(JSON.stringify(DB.ev));
    if (fn === 'lag2_rec_put') return '1'; if (fn === 'lag2_rec_get') return [{sp:'kveite', kg:61.5, id:'c0ffee0002', user:'Kari', me:false}, {sp:'torsk', kg:24.9, id:'c0ffee0001', user:'Meg', me:true}];
    if (fn === 'lag2_find') return [];
    if (fn === 'ev_top') return {ev:a.ev, y:a.y, kg:500000, n:40, rows:[], plants:[], mine:null};
    if (fn === 'friend_code') return 'ABC234'; if (fn === 'friends_get') return {code:'ABC234', friends:[], in:[], out:[]};
    return 'ok'; };
  window.__w = ms => new Promise(f => setTimeout(f, ms)); window.__txt = () => document.getElementById('phView').innerText;
  window.__tap = sel => { const el = document.querySelector(sel); if (!el) return false; el.click(); return true; };
  window.__fn = n => __calls.filter(c => c[0] === n).map(c => c[1]);
  window.__minH = () => { const hs = [...document.querySelectorAll('#phView .ph-btn, #phView .ph-sub button')].map(e => Math.round(e.getBoundingClientRect().height)).filter(h => h > 0); return [Math.min(...hs), hs.length]; };
  window.__sync = async () => { LAG2._G.at = 0; LAG2.fetch(true); await __w(150); LAG2._G.av.at = 0; LAG2.avFetch(true); await __w(200); PHONE.render(); await __w(60); };
  return {hold, kr:DB.L[2].me.kr}; })()"""


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--disable-gpu-compositing'])
        pg = await (await br.new_context(viewport={'width': 800, 'height': 1280})).new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg, GAME)
        P = await pg.evaluate(MOCK); ev = pg.evaluate
        shot = lambda n: pg.screenshot(path=os.path.join(OUT, n))

        r = await ev("""(async () => { const R = {}, K = __DB.L[2].me.kr; CLOUD.on = true; CLOUD.user = {id:'user_x', email:'x@y.no'}; S.lgSeen = {hint:1}; S.lgPaid = {};
          S.rec = {torsk:{sp:'torsk', kg:24.94, t:S.t, at:'', boat:'Havbris', how:'juksa'}, sei:{sp:'sei', kg:999, t:S.t, at:'', boat:'Havbris', how:'juksa'}};
          PHONE.show(true); PHONE.open('lag'); await __sync(); await __w(400); PHONE.render(); await __w(60);
          const rc = document.querySelector('.lg-rec'), rt = rc ? rc.innerText.replace(/\\s+/g, ' ') : ''; R.recTxt = rt; R.rec = /Lagets rekorder Kveite 61,5 kg Kari Torsk 24,9 kg Deg Den største fisken av hver art blant medlemmene nå\\./.test(rt) && !!rc.querySelector('tr.here');
          R.put = __fn('lag2_rec_put'); await __sync(); await __w(300); R.putOnce = __fn('lag2_rec_put').length;
          R.tabs = [...document.querySelectorAll('.lg-tabs button')].map(b => b.textContent);
          const uc = document.querySelector('.lg-uke').innerText; R.ukeLiga = /Lagligaen: 2\\. divisjon, nr\\. 4/.test(uc); R.line = LAG2.ukeLine();
          __calls.length = 0; __tap('.lg-uke [data-pa="lgTab"][data-t="lig"]'); await __w(300); R.asked = __fn('lag2_liga_get'); const t = __txt(); R.page = t.slice(0, 600);
          R.head = /Lagligaen\\s+uke 2 av 4/.test(t) && /2\\. divisjon, nr\\. 4 · 2\\s070 poeng i sesongen/.test(t) && /Mangler 111 poeng for å gå forbi Fiskarlaget Brottsjø\\./.test(t);
          R.me = t.includes('Du har gitt 146 poeng i sesongen. Premien din om laget ender blant de tre beste i divisjonen: nr. 1 ' + kr(K[0]) + ', nr. 2 ' + kr(K[1]) + ', nr. 3 ' + kr(K[2]) + '.');
          R.prev = /Forrige sesong: nr\\. 2 i 3\\. divisjon, og laget rykket opp\\./.test(t);
          const li = [...document.querySelectorAll('.lg-liga li')]; R.n = li.length; R.rows = li.map(x => x.innerText.replace(/\\s+/g, ' ').trim());
          R.up = li.filter(x => x.classList.contains('up')).map(x => x.querySelector('.lg-pl').textContent); R.dn = li.filter(x => x.classList.contains('dn')).map(x => x.querySelector('.lg-pl').textContent); R.mine = li.filter(x => x.classList.contains('me')).map(x => x.querySelector('.lg-pl').textContent);
          R.words = /^1 Fiskarlaget Havsula opprykksplass · uke 1: 1\\s300 · uke 2: 1\\s100 2\\s400 p$/.test(R.rows[0]) && /^4 Fiskarlaget Nordavind Ditt lag · uke 1: 1\\s120 · uke 2: 950 2\\s070 p$/.test(R.rows[3]) && /^18 Fiskarlaget Tangen nedrykksplass · /.test(R.rows[17]) && /^20 Fiskarlaget Grunnen nedrykksplass · uke 1: 0 · uke 2: 0 0 p$/.test(R.rows[19]);
          R.rule = /Ligapoengene en uke er summen av de ti medlemmene med flest poeng, høyst 1\\s000, pluss 100, 200 eller 300 for hver avtale laget fyller/.test(t) && /De tre beste i hver divisjon rykker opp og de tre siste ned; ingenting annet går tapt/.test(t);
          R.nav = [...document.querySelectorAll('.lg-divnav .ph-btn')].map(b => b.textContent.trim() + (b.disabled ? '!' : '')); R.minH = __minH();
          return R; })()""")
        print(ok(r['tabs'] == ['Laget', 'Kanal', 'Avtaler', 'Medlemmer (2)', 'Topplista', 'Liga'] and r['ukeLiga'] and r['line'] == ['Fiskarlaget Nordavind', '640 poeng denne uka, trinn 1 nådd, nr. 4 blant lagene, 2. divisjon, nr. 4']), 'the tab «Liga» is there; the week\'s card and the Sunday card\'s line have the lag\'s division and place', [r['tabs'], r['ukeLiga'], r['line']])
        print(ok(r['asked'] == [{'p_div': None}] and r['head'] and r['me'] and r['prev'] and P['kr'][0] > P['kr'][1] > P['kr'][2] > 0), 'the league\'s card: the week of the season, the lag\'s division, place and points, what is missing to pass the lag above, what the member\'s own points give at each place, and last season\'s result', [r['asked'], r['page'], P])
        print(ok(r['n'] == 20 and r['up'] == ['1', '2', '3'] and r['dn'] == ['18', '19', '20'] and r['mine'] == ['4'] and r['words'] and r['rule']), 'the table: twenty lags, the three that go up and the three that go down marked and said in words, each week\'s points, the player\'s own lag marked, and the rule under it', [r['up'], r['dn'], r['mine'], r['rows'][:1], r['rows'][3:4], r['rows'][17:18], r['rows'][19:]])
        print(ok(r['rec'] and r['put'] == [{'p_recs': [{'sp': 'torsk', 'kg': 24.9}]}] and r['putOnce'] == 1), 'the lag\'s records stand on «Laget»: the largest fish of each species with who, the player\'s own marked; the game tells the server its own records once, and not one over the species\' ceiling', [r['recTxt'], r['put'], r['putOnce']])
        await ev("document.getElementById('phView').scrollTop = 0"); await shot('lag2-liga-staaende.png')
        await pg.set_viewport_size({'width': 1280, 'height': 800}); await ev("PHONE.render()"); await pg.wait_for_timeout(250); await shot('lag2-liga-liggende.png'); hL = await ev("__minH()")
        await pg.set_viewport_size({'width': 800, 'height': 1280}); await ev("PHONE.render()"); await pg.wait_for_timeout(200)
        print(ok(r['nav'] == ['‹ 1. divisjon', '3. divisjon ›'] and r['minH'][0] >= 48 and r['minH'][1] >= 8 and hL[0] >= 48), 'the divisions above and below can be opened, and everything to tap on «Liga» is at least 48 px in both formats', [r['nav'], r['minH'], hL])

        r = await ev("""(async () => { const R = {}; const rows = () => [...document.querySelectorAll('.lg-liga li')].map(x => x.innerText.replace(/\\s+/g, ' ').trim());
          __calls.length = 0; __tap('.lg-divnav [data-d="1"]'); await __w(300); R.own = /Premien din om laget ender blant de tre beste i divisjonen: nr\\. 1 /.test(__txt()) && !/for få lag/.test(__txt()); R.d1 = [__fn('lag2_liga_get'), rows(), [...document.querySelectorAll('.lg-divnav .ph-btn')].map(b => b.textContent.trim() + (b.disabled ? '!' : '')), document.querySelectorAll('.lg-liga li.up, .lg-liga li.dn').length];
          __tap('.lg-divnav [data-d="2"]'); await __w(250); __calls.length = 0; __tap('.lg-divnav [data-d="3"]'); await __w(300); R.d3 = [__fn('lag2_liga_get'), /Ingen lag er i ligaen ennå/.test(__txt())];
          // the season is closed (Sunday night after the fourth week): who goes up and down as the server fixed it
          const L2 = __DB.L[2], keep = JSON.stringify(L2); L2.open = false; L2.done = true; L2.wn = 4; L2.rows[0].mv = 1; L2.rows[1].mv = 1; L2.rows[2].mv = 1; L2.rows[17].mv = 0; L2.rows[18].mv = -1; L2.rows[19].mv = -1;
          LAG2._G.lg.c = {}; __tap('[data-pa="lgTab"][data-t="lig"]'); await __w(300); const t = __txt(), rr = rows();
          R.over = /sesongen er over/.test(t) && !/Mangler/.test(t) && /^1 Fiskarlaget Havsula rykker opp · /.test(rr[0]) && !/rykker|plass ·/.test(rr[17].replace(/^18 /, '')) && /^19 Fiskarlaget Sundet rykker ned · /.test(rr[18]) && /uke 1: 1\\s300 · uke 2: 1\\s100 · uke 3: 0 · uke 4: 0/.test(rr[0]);
          __DB.L[2] = JSON.parse(keep); LAG2._G.lg.c = {};
          // a lag that is not in the league yet
          const my = __DB.L[2].my, lg = __DB.A.liga; __DB.L[2].my = null; __DB.L[2].me = null; __DB.L[2].rows[3].mine = false; __DB.A.liga = null; __tap('[data-pa="lgTab"][data-t="lig"]'); await __w(300);
          R.out = /Laget kommer inn i ligaen, i nederste divisjon, den første uka det har poeng\\./.test(__txt()) && !/Du har gitt/.test(__txt());
          __DB.L[2] = JSON.parse(keep); __DB.A.liga = lg; LAG2._G.lg.c = {};
          // a division with few lags: one prize place for each three, none under three
          __DB.L[2].prizes = 1; __DB.L[2].my.prizes = 1; __tap('[data-pa="lgTab"][data-t="lig"]'); await __w(300); R.one = /Premien din om laget vinner divisjonen: nr\\. 1 [\\d\\s]+kr\\./.test(__txt()) && !/nr\\. 2 [\\d\\s]+kr/.test(__txt());
          __DB.L[2].prizes = 0; __DB.L[2].my.prizes = 0; LAG2._G.lg.c = {}; __tap('[data-pa="lgTab"][data-t="lig"]'); await __w(300); R.zero = /Divisjonen har for få lag til premie denne sesongen: det trengs minst tre\\./.test(__txt());
          __DB.L[2] = JSON.parse(keep); LAG2._G.lg.c = {}; return R; })()""")
        print(ok(r['own'] and r['d1'][0] == [{'p_div': 1}] and len(r['d1'][1]) == 2 and r['d1'][2] == ['‹!', '2. divisjon ›'] and r['d1'][3] == 0 and r['d3'] == [[{'p_div': 3}], True]), 'another division is asked for and shown; nobody goes up from the first division, and nobody down from a division with three lags or fewer; an empty division says so; the prize line is my own division\'s whichever division is shown', [r['own'], r['d1'], r['d3']])
        print(ok(r['over'] and r['out'] and r['one'] and r['zero']), 'when the season is closed the table says who goes up and down as the server fixed it; a lag that is not in the league yet is told how it enters; a division with few lags has fewer prize places, and says so', [r['over'], r['out'], r['one'], r['zero']])

        # the prize of the league: on «Laget», said once, booked once under its own name
        r = await ev("""(async () => { const R = {}, m0 = S.msgs.length;
          __DB.A.due = [{id:91, port:'', sp:'', w:47, pct:0, kr:14600, name:'Nordavind', step:0, liga:11, div:3, place:2}, {id:92, port:'u1', sp:'sei', w:47, pct:4, kr:900, name:'Nordavind', step:0}];
          __tap('[data-pa="lgTab"][data-t="lag"]'); await __sync(); const t = __txt();
          R.tabs = [...document.querySelectorAll('.lg-tabs button')].map(b => b.textContent).slice(0, 3);
          R.card = /Lagligaen: nr\\. 2 i 3\\. divisjon/.test(t) && /Premien din for sesongen \\(Fiskarlaget Nordavind\\): etter båten din og poengene du ga laget i de fire ukene\\./.test(t) && /Hent premien · 14\\s600 kr/.test(t) && document.querySelectorAll('[data-pa="lgClaim"]').length === 1;
          R.said = S.msgs.slice(m0).filter(m => /Sesongen i lagligaen er over, og laget ble nr\\. 2 i 3\\. divisjon\\. Premien din kan hentes i Fiskarlag-appen\\./.test(m.no)).length;
          const c0 = S.cash, l0 = (S.ledger || []).length; __calls.length = 0; __tap('[data-pa="lgClaim"]'); await __w(500);
          R.claim = [__fn('lag2_avtale_claim'), __fn('lag2_avtale_done')]; R.cash = S.cash - c0; R.led = (S.ledger || []).slice(l0).map(x => [x.no || x.t || '', x.kr || x.sum || 0]).filter(x => x[1] === 14600);
          R.paidMsg = S.msgs.slice(m0).filter(m => /Premien fra lagligaen er utbetalt: 14\\s600 kr\\./.test(m.no)).length; R.gift = !!(S.ach && S.ach.g && S.ach.g['lagu91']);
          await __sync(); await __sync(); R.gone = !document.querySelector('[data-pa="lgClaim"]') && S.lgPaid[91] === 14600; R.said2 = S.msgs.slice(m0).filter(m => /Sesongen i lagligaen er over/.test(m.no)).length;
          __tap('[data-pa="lgTab"][data-t="avt"]'); await __w(250); R.avt = document.querySelectorAll('[data-pa="lgClaim"]').length === 1 && /Hent tillegget · 900 kr/.test(__txt()); __DB.A.due = [];
          return R; })()""")
        print(ok(r['tabs'] == ['Laget · 1', 'Kanal', 'Avtaler · 1'] and r['card'] and r['said'] == 1 and r['said2'] == 1 and r['avt']), 'a prize of the league to fetch stands on «Laget» with the place and the division (the agreement\'s bonus stays on «Avtaler»), and is said once', [r['tabs'], r['card'], r['said'], r['said2'], r['avt']])
        print(ok(r['claim'] == [[{'p_id': 91}], [{'p_id': 91}]] and r['cash'] >= 14600 and len(r['led']) == 1 and r['led'][0][0] == 'Premie fra lagligaen' and r['paidMsg'] == 1 and r['gone'] and not r['gift']), 'the prize is booked once, as «Premie fra lagligaen», and the game says so to the server', [r['claim'], r['cash'], r['led'], r['paidMsg'], r['gone']])

        # the division by the lag's name: the AIS card, the plant's board, the leaderboard; the season event's board; Kystposten
        r = await ev("""(async () => { const R = {}; const tx = h => h.replace(/<[^>]+>/g, ' ').replace(/\\s+/g, ' ').trim();
          for (const h of ['aaaaaaaaaa', 'bbbbbbbbbb', 'cccccccccc']){ LAG2.chip(h); await __w(250); }   // (one question at a time: a card asks for its own boat)
          R.chip = [tx(LAG2.chip('aaaaaaaaaa')).slice(0, 90), tx(LAG2.chip('bbbbbbbbbb')).slice(0, 70), tx(LAG2.chip('cccccccccc')).slice(0, 60)];
          R.chipOk = /^Fiskarlaget Skarven 1\\. divisjon, nr\\. 3 · Nr\\. 2 blant lagene denne uka · Åpent for alle/.test(R.chip[0]) && /^Fiskarlaget Nyelaget 3\\. divisjon · Tar inn etter søknad/.test(R.chip[1]) && /^Fiskarlaget Utenfor Åpent for alle/.test(R.chip[2]);
          __tap('[data-pa="lgTab"][data-t="top"]'); await __w(300); const lt = [...document.querySelectorAll('.lg-lt li')].map(li => li.innerText.replace(/\\s+/g, ' ').trim()); R.top = lt;
          R.topOk = /^1 Fiskarlaget Skarven 1\\. divisjon · Nord-Norge · /.test(lt[0] || '') && /^2 Fiskarlaget Nordavind Ditt lag · 2\\. divisjon · /.test(lt[1] || '');
          const pl = PORTS.find(q => q.mottak); __tap('[data-pa="lgTab"][data-t="avt"]'); await __w(200);
          return Object.assign(R, {port:pl.id}); })()""")
        b = await ev("""(async () => { const R = {}; const G = LAG2._G; const b = document.querySelector('[data-pa="lgTop"]'); if (b){ b.click(); await __w(400); }
          const ol = document.querySelector('.lg-top'); R.board = ol ? [...ol.querySelectorAll('li')].map(li => li.innerText.replace(/\\s+/g, ' ').trim()) : []; R.has = !!b; return R; })()""")
        a = await ev("""(async () => { const R = {}, g = S.boat.pos, now = Date.now(); PEERS.length = 0;
          PEERS.push({id:'aaaaaaaaaa', boat:'Fjordbris', vtype:'skiff', x:g.x + 1, y:g.y, hd:0, v:0, st:'port', user:'Ola', fs:0, at:now});
          PHONE.show(false); openPlotter(); renderBase(); renderDyn(); await __w(60); AISSEL = 'paaaaaaaaaa'; renderAisCard(); await __w(300);
          const c = document.getElementById('aisCard'), q = c.getBoundingClientRect(), l = c.querySelector('.lg-ais'), lq = l ? l.getBoundingClientRect() : null; R.txt = l ? l.innerText.replace(/\\s+/g, ' ') : '';
          R.inside = !!lq && q.top >= 0 && q.bottom <= innerHeight && lq.left >= q.left - 1 && lq.right <= q.right + 1 && l.scrollWidth <= l.clientWidth + 1; return R; })()""")
        await shot('lag2-ligaais-staaende.png')
        await pg.set_viewport_size({'width': 1280, 'height': 800}); await pg.wait_for_timeout(300); await ev("renderAisCard()"); await pg.wait_for_timeout(200)
        aL = await ev("(() => { const c = document.getElementById('aisCard'), q = c.getBoundingClientRect(), l = c.querySelector('.lg-ais'), lq = l ? l.getBoundingClientRect() : null; return !!lq && q.top >= 0 && q.bottom <= innerHeight && lq.left >= q.left - 1 && lq.right <= q.right + 1 && l.scrollWidth <= l.clientWidth + 1; })()")
        await shot('lag2-ligaais-liggende.png'); await pg.set_viewport_size({'width': 800, 'height': 1280}); await pg.wait_for_timeout(200)
        await ev("(async () => { AISSEL = null; if (typeof closePlotter === 'function') closePlotter(); PHONE.show(true); PHONE.open('lag'); await __w(150); })()")
        print(ok('1. divisjon, nr. 3' in a['txt'] and a['inside'] and aL), 'the AIS card drawn in the chart has the division and the place by the lag\'s name, inside the card in both formats', [a, aL])
        print(ok(r['chipOk']), 'the AIS card has the division and the place by the lag\'s name; a lag with no points yet has the division alone, and one outside the league neither', r['chip'])
        print(ok(r['topOk']), 'the leaderboard has each lag\'s division', r['top'])
        print(ok(b['has'] and len(b['board']) == 3 and '1. divisjon, nr. 3' in b['board'][0] and '2. divisjon, nr. 4' in b['board'][1] and 'divisjon' not in b['board'][2]), 'the plant\'s board has the division and the place by each lag\'s name', b)
        await ev("document.querySelector('.lg-top') && document.querySelector('.lg-top').scrollIntoView({block:'center'})"); await shot('lag2-ligatavle-staaende.png')
        await pg.set_viewport_size({'width': 1280, 'height': 800}); await pg.wait_for_timeout(250); await ev("document.querySelector('.lg-top') && document.querySelector('.lg-top').scrollIntoView({block:'center'})"); await shot('lag2-ligatavle-liggende.png')
        await pg.set_viewport_size({'width': 800, 'height': 1280}); await pg.wait_for_timeout(200)
        r = await ev("""(async () => { const R = {};
          const e0 = EVENTS[0], y = yearH(S.t / 60); LAG2.evHtml(e0.id, y); await __w(300); const h = LAG2.evHtml(e0.id, y); R.calls = __fn('lag2_ev_top').slice(-1);
          R.ev = h.replace(/<[^>]+>/g, ' ').replace(/\\s+/g, ' ').trim(); R.evOk = /Fiskarlagene i sesongen # Lag kg båter 1 Skarven 84\\s200 12 2 Nordavind 31\\s900 3/.test(R.ev) && /class="here"/.test(h); __DB.ev = []; LAG2._G.evt = {}; LAG2.evHtml(e0.id, y); await __w(300); R.evNone = LAG2.evHtml(e0.id, y) === '';
          const st = pressStory({kind:'ligs', d:{lag:'Nord<b>avind', div:2, pts:4310, s:11}, x:300, y:400, gh:S.t / 60}), s1 = pressStory({kind:'ligs', d:{lag:'Toppen', div:1, pts:9000, s:11}, x:300, y:400, gh:S.t / 60});
          R.story = !!st && st.h[0] === 'Fiskarlaget Nordbavind vant 2. divisjon i lagligaen' && /Laget samlet 4\\s310 poeng på sesongens fire uker og rykker opp\\./.test(st.ing[0]) && !!s1 && !/rykker opp/.test(s1.ing[0]) && pressStory({kind:'ligs', d:{lag:'', div:1, pts:5}, x:0, y:0, gh:0}) === null && pressStory({kind:'ligs', d:{lag:'X', div:0, pts:5}, x:0, y:0, gh:0}) === null && pressStory({kind:'ligs', d:{lag:'X', div:1, pts:0}, x:0, y:0, gh:0}) === null;
          R.h = st ? st.h : null; window.cloudRpc = __real; CLOUD.on = __c0.on; CLOUD.user = __c0.user; PHONE.show(false); return R; })()""")
        print(ok(r['evOk'] and r['calls'] and r['calls'][0]['p_ev'] and r['evNone']), 'the Sesong app\'s card of a season event has the lags\' board, the player\'s own lag marked; with no lag on it there is no board', [r['ev'], r['calls']])
        print(ok(r['story']), 'Kystposten\'s story of a division\'s winner has the lag\'s name (signs that could be code taken out) and no player\'s; the first division\'s winner does not go up; no name, no division or no points gives no story', r['h'])
        print('errors:', errs[:3]); await br.close()

asyncio.run(main())
