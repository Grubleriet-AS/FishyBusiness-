"""Fiskarlag 2 FL1 (steg 198; ui/10x-lag.js, supabase/migrations/20261207200000_lag2.sql, docs/planer/fiskarlag-2.md): the Fiskarlag app
on the phone. Without an account it says how to get one; signed in without a lag it tells once that the fiskarlag are here, shows the
invitation, the lags to join (the ones that land where you land first) and «Stift et lag»; a name with a real organisation in it or a
place's name is refused before the server is asked; a lag is founded with a name and a colour and joined with one tap; the formann lets
in the one who asks, makes the board, hands over and takes out (two taps), changes the settings; the AIS card of a player's boat has the
lag's name with the way in, or the invitation from the formann; the Venner app invites a friend; leaving takes two taps; the pub's long
table and the Sesong app point to the app; a database without the functions (404) is left alone. The buttons and the colours are at
least 48 px to tap, on every page of the app and on the AIS card. Founding and joining are tapped in both formats. A page that does not
have the game asks the server for nothing. A mock stands in for the database. Pictures in both formats (lag2-*.png). Prints OK or FEIL per check."""
from _env import GAME, OUT, boot
import asyncio, json, os
from playwright.async_api import async_playwright

ok = lambda c: 'OK  ' if c else 'FEIL'

MOCK = """(() => { const b = S.boat, g = b.pos; window.__calls = []; window.__miss = false; window.__real = cloudRpc; window.__c0 = {on:CLOUD.on, user:CLOUD.user};
  const ME = {id:'c0ffee0001', user:'Meg', boat:'Havbris', rank:2, me:true, on:true, st:'port', days:0, land:false};
  const DB = window.__DB = {mine:null, rank:0, members:[], asks:[], invs:[], inv:[{id:6, name:'Måsen', col:1, n:5, by:'Ola'}], asked:[], old:'x',
    lags:[{id:6, name:'Måsen', col:1, mode:'closed', lang:'no', n:5, act:5, reg:'nord', near:true}, {id:8, name:'Stormfugl', col:5, mode:'ask', lang:'en', n:12, act:9, reg:'vest', near:false}, {id:7, name:'Havsula', col:2, mode:'open', lang:'no', n:5, act:4, reg:'nord', near:true}],
    of:{'aaaaaaaaaa':{id:7, name:'Havsula', col:2, mode:'open'}, 'abababab01':{id:8, name:'Stormfugl', col:5, mode:'ask'}}, taken:false, invFull:false};
  const get = () => DB.mine ? {lag:Object.assign({n:DB.members.length, cap:30, reg:'nord'}, DB.mine), rank:DB.rank, members:DB.members, asks:DB.asks, invs:DB.invs} : {lag:null, inv:DB.inv, asked:DB.asked, old:DB.old};
  window.cloudRpc = async (fn, a) => { __calls.push([fn, a]); if (__miss) throw new Error('rpc ' + fn + ' 404');
    if (fn === 'lag2_get') return get();
    if (fn === 'lag2_find') return DB.lags.filter(l => !a.p_q || l.name.toLowerCase().includes(String(a.p_q).toLowerCase())).sort((x, y) => (y.near ? 1 : 0) - (x.near ? 1 : 0));
    if (fn === 'lag2_create'){ if (DB.taken) return {ok:false, why:'taken'}; if (/^Sunnm/.test(a.p_name)) return {ok:false, why:'place'}; DB.mine = {id:9, name:a.p_name, col:a.p_col, mode:a.p_mode, lang:a.p_lang, at:''}; DB.rank = 2; DB.members = [ME]; DB.inv = []; return {ok:true, id:9}; }
    if (fn === 'lag2_join'){ const l = DB.lags.find(x => x.id === a.p_lag); if (!l) return 'no';
      if (l.mode === 'ask' && !DB.inv.some(i => i.id === l.id)){ DB.asked = [{id:l.id, name:l.name, col:l.col}]; return 'asked'; }
      DB.mine = {id:l.id, name:l.name, col:l.col, mode:l.mode, lang:l.lang, at:''}; DB.rank = 0; DB.inv = [];
      DB.members = [{id:'ffffffffff', user:'Ola', boat:'Fjordbris', rank:2, me:false, on:true, st:'sailing', days:0, land:false}, Object.assign({}, ME, {rank:0})]; return 'ok'; }
    if (fn === 'lag2_invite' && DB.invFull && !a.p_undo) return 'full';
    if (fn === 'lag2_leave'){ DB.mine = null; DB.members = []; DB.asks = []; return 'ok'; }
    if (fn === 'lag2_answer'){ DB.asks = DB.asks.filter(q => q.id !== a.p_target); return 'ok'; }
    if (fn === 'lag2_rank'){ const m = DB.members.find(x => x.id === a.p_target); if (m) m.rank = a.p_rank; return 'ok'; }
    if (fn === 'lag2_kick'){ DB.members = DB.members.filter(x => x.id !== a.p_target); return 'ok'; }
    if (fn === 'lag2_set'){ if (a.p_mode) DB.mine.mode = a.p_mode; if (a.p_col != null) DB.mine.col = a.p_col; if (a.p_lang) DB.mine.lang = a.p_lang; if (a.p_name) DB.mine.name = a.p_name; return 'ok'; }
    if (fn === 'lag2_of'){ const o = {}; for (const h of a.p_ids) if (DB.of[h]) o[h] = DB.of[h]; return o; }
    if (fn === 'friend_code') return 'ABC234';
    if (fn === 'friends_get') return {code:'ABC234', friends:[{id:'bbbbbbbbbb', user:'Kari', boat:'Nordlys', vtype:'trebat', x:g.x + 20, y:g.y + 30, hd:0, st:'port', age:50}], in:[], out:[]};
    return 'ok'; };
  window.__w = ms => new Promise(f => setTimeout(f, ms)); window.__txt = () => document.getElementById('phView').innerText;
  window.__tap = sel => { const el = document.querySelector(sel); if (!el) return false; el.click(); return true; };
  window.__took = () => { const t = document.getElementById('toast'); return t ? t.textContent : ''; };
  window.__fn = n => __calls.filter(c => c[0] === n).map(c => c[1]); })()"""


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--disable-gpu-compositing'])
        pg = await (await br.new_context(viewport={'width': 800, 'height': 1280})).new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg, GAME)
        await pg.evaluate(MOCK)
        ev = pg.evaluate
        shot = lambda n: pg.screenshot(path=os.path.join(OUT, n))

        # not signed in, and the app on the home screen
        r = await ev("""(async () => { const R = {}; CLOUD.on = false; PHONE.show(true); PHONE.open('home');
          R.tile = [...document.querySelectorAll('#phone .ph-app')].some(x => x.dataset.a === 'lag' && /Fiskarlag/.test(x.textContent));
          PHONE.open('lag'); R.noCloud = /Registrer deg/.test(__txt()); return R; })()""")
        print(ok(r['tile'] and r['noCloud']), 'the Fiskarlag app is on the phone, and without an account it says how to get one', r)

        # signed in, no lag: the word once, the invitation, the lags to join and the form
        r = await ev("""(async () => { const R = {}, m0 = S.msgs.length; CLOUD.on = true; CLOUD.user = {id:'user_x', email:'x@y.no'};
          LAG2._G.at = 0; LAG2.fetch(true); await __w(200); PHONE.open('lag'); await __w(200); const t = __txt(); R.page = t.slice(0, 500);
          R.msgs = S.msgs.slice(m0).filter(m => m.from === 'Fiskarlag').map(m => m.no.slice(0, 40));
          LAG2.fetch(true); await __w(150); R.once = S.msgs.slice(m0).filter(m => m.from === 'Fiskarlag').length;
          R.inv = /Fiskarlaget Måsen/.test(t) && /Ola har invitert deg/.test(t) && /Nei takk/.test(t);
          R.old = /Fiskarlaget er nytt/.test(t);
          R.make = /Stift et lag/.test(t) && !!document.getElementById('lgName') && document.querySelectorAll('.lg-sw').length === 12;
          const rows = [...document.querySelectorAll('.lg-row')].map(c => c.innerText.replace(/\\s+/g, ' '));
          R.rows = rows; R.find = rows.length === 2 && /Havsula/.test(rows[0]) && /Leverer der du leverer/.test(rows[0]) && /Bli med/.test(rows[0]) && /Åpent for alle/.test(rows[0]) && /Stormfugl/.test(rows[1]) && /Søk om plass/.test(rows[1]) && /Formannen eller styret tar inn/.test(rows[1]) && /English/.test(rows[1]) && /Vestlandet/.test(rows[1]);
          R.tick = document.querySelector('.lg-sw.on').textContent === '✓' && document.querySelectorAll('.lg-sw').length === 12;
          const hs = [...document.querySelectorAll('.lg .ph-btn, .lg .lg-sw, .lg input')].map(e => Math.round(e.getBoundingClientRect().height)).filter(h => h > 0); R.minH = Math.min(...hs); R.nH = hs.length;
          return R; })()""")
        print(ok(len(r['msgs']) == 2 and r['once'] == 2), 'the word that the fiskarlag are here and the invitation come as messages, once each', [r['msgs'], r['once']])
        print(ok(r['inv'] and r['old'] and r['make'] and r['find'] and r['tick']), 'without a lag: the card for the harbour club\'s members, the invitation, «Stift et lag» with twelve colours (the chosen one ticked), and the lags to join with how one gets in, the ones that land where you land first, and not the lag that has invited you once more', r['rows'])
        print(ok(r['minH'] >= 48 and r['nH'] >= 16), 'the buttons, the colours and the fields are at least 48 px to tap', [r['minH'], r['nH']])
        await shot('lag2-finn-staaende.png')
        await pg.set_viewport_size({'width': 1280, 'height': 800}); await ev("PHONE.render()"); await pg.wait_for_timeout(250); await shot('lag2-finn-liggende.png')
        await pg.set_viewport_size({'width': 800, 'height': 1280}); await ev("PHONE.render()"); await pg.wait_for_timeout(200)

        # the names the game refuses itself, and founding with a name and a colour: two taps
        r = await ev("""(async () => { const R = {}; __calls.length = 0; const set = v => { document.getElementById('lgName').value = v; };
          set('Vardø Fiskarlag'); __tap('[data-pa="lgMake"]'); await __w(60); R.org = __took();
          set(PORTS[0].name); __tap('[data-pa="lgMake"]'); await __w(60); R.place = __took(); R.placeName = PORTS[0].name;
          set('ab'); __tap('[data-pa="lgMake"]'); await __w(60); R.bad = __took(); R.sent0 = __fn('lag2_create').length;
          R.why = [LAG2.nameWhy('Nordavind'), LAG2.nameWhy('Norges Beste'), LAG2.nameWhy('Sør-Norge'), LAG2.nameWhy('Norge'), LAG2.nameWhy('Kystens Forbund'), LAG2.nameWhy('Hav--bris'), LAG2.nameWhy(PORTS[PORTS.length - 1].name + ' kommune'), LAG2.nameWhy('Sjømat Vest')];
          set('Sunnmørslaget'); __tap('[data-pa="lgMake"]'); await __w(250); R.srvPlace = __took(); R.keptPlace = document.getElementById('lgName').value;
          __DB.taken = true; set('Opptatt'); document.getElementById('lgName').focus(); __tap('[data-pa="lgMake"]'); await __w(250); R.takenToast = __took(); R.keptTaken = document.getElementById('lgName').value; __DB.taken = false;
          __calls.length = 0; set('  Nord   avind '); __tap('.lg-sw[data-c="4"]'); await __w(60); R.kept = document.getElementById('lgName').value; R.swOn = document.querySelector('.lg-sw.on').dataset.c;
          // (a phone keeps the focus in the field after a tap on the button: the page must still show the lag)
          document.getElementById('lgName').focus(); __tap('[data-pa="lgMake"]'); await __w(300); R.sent = __fn('lag2_create'); const t = __txt(); R.page = t.slice(0, 300);
          R.made = /Fiskarlaget Nord avind/.test(t) && /Du er formann/.test(t) && /1 av 30 medlemmer/.test(t) && /Du er alene i laget/.test(t);
          R.evs = (CLOUD.q || []).filter(e => /^lag2_/.test(e.k)).map(e => e.k); return R; })()""")
        print(ok('ekte organisasjon' in r['org'] and 'et sted' in r['place'] and '3 til 24 tegn' in r['bad'] and r['sent0'] == 0 and r['why'] == [None, 'org', 'place', 'place', 'org', 'bad', 'place', 'org']),
              'a name with a real organisation in it, a place\'s name and a name of the wrong form are refused before the server is asked', [r['org'], r['place'], r['placeName'], r['bad'], r['why']])
        print(ok('et sted' in r['srvPlace'] and r['keptPlace'] == 'Sunnmørslaget' and 'er tatt' in r['takenToast'] and r['keptTaken'] == 'Opptatt'),
              'the server\'s word for a place or a taken name is said, and what was typed stays in the field', [r['srvPlace'], r['keptPlace'], r['takenToast'], r['keptTaken']])
        print(ok(r['kept'] == '  Nord   avind ' and r['swOn'] == '4' and r['sent'] == [{'p_name': 'Nord avind', 'p_col': 4, 'p_mode': 'open', 'p_lang': 'no'}] and r['made']),
              'a lag is founded with a name and a colour (two taps), also with the field still in focus, and you are its formann', [r['sent'], r['page'][:120]])

        # leaving takes two taps; then one tap joins an open lag, and a lag that asks gets the request
        r = await ev("""(async () => { const R = {}; __calls.length = 0;
          __tap('[data-pa="lgLeave"]'); await __w(80); R.leave1 = __fn('lag2_leave').length; R.warn = /siste i laget/.test(__txt());
          __tap('[data-pa="lgLeave"]'); await __w(250); R.leave2 = __fn('lag2_leave').length; R.none = /Stift et lag/.test(__txt());
          __calls.length = 0; __tap('.lg-row [data-pa="lgJoin"][data-id="8"]'); await __w(250); R.ask = __fn('lag2_join'); R.askToast = __took(); R.asked = /Angre søknaden/.test(__txt());
          __calls.length = 0; __tap('.lg-row [data-pa="lgJoin"][data-id="7"]'); await __w(250); R.join = __fn('lag2_join'); const t = __txt();
          R.in = /Fiskarlaget Havsula/.test(t) && /Du er medlem/.test(t) && /Ola/.test(t) && /På sjøen nå/.test(t) && !/Lagets innstillinger/.test(t); return R; })()""")
        print(ok(r['leave1'] == 0 and r['warn'] and r['leave2'] == 1 and r['none']), 'leaving the lag takes a second tap, and the last one out is told the lag ends', [r['leave1'], r['leave2']])
        print(ok(r['ask'] == [{'p_lag': 8}] and 'søkt om plass' in r['askToast'] and r['asked'] and r['join'] == [{'p_lag': 7}] and r['in']),
              'one tap joins an open lag; a lag that asks gets the request, which can be taken back; a member sees who is at sea and no settings', [r['ask'], r['askToast'], r['join']])

        # the formann: the one who asks, the board, handing over and taking out (two taps), the settings
        r = await ev("""(async () => { const R = {}, D = __DB; D.rank = 2; D.members[0].rank = 0; D.members[1].rank = 2; D.asks = [{id:'dddddddddd', user:'Per'}]; D.invs = [{id:'9999999999', user:'Lise'}];
          const m0 = S.msgs.length; LAG2.fetch(true); await __w(200); PHONE.render(); let t = __txt(); R.askMsg = S.msgs.slice(m0).filter(m => m.from === 'Fiskarlag' && /Per vil bli med/.test(m.no)).length;
          R.head = /Du er formann/.test(t) && /Per/.test(t) && /Vil bli med i laget/.test(t) && /Lise · invitert/.test(t) && /Lagets innstillinger/.test(t);
          const hh = sel => [...document.querySelectorAll(sel)].map(e => Math.round(e.getBoundingClientRect().height)).filter(h => h > 0);
          __tap('[data-pa="lgSet"]'); await __w(60); R.minLag = Math.min(...hh('#phView .ph-btn, #phView .lg-sw, #phView .ph-sub button, #phView input')); __tap('[data-pa="lgSet"]'); await __w(60);
          __calls.length = 0; __tap('[data-pa="lgYes"]'); await __w(200); R.yes = __fn('lag2_answer');
          __calls.length = 0; __tap('[data-pa="lgUnInv"]'); await __w(200); R.undo = __fn('lag2_invite');
          __tap('[data-pa="lgSet"]'); await __w(60); __calls.length = 0; __tap('[data-pa="lgMode"][data-m="ask"]'); await __w(200); R.mode = __fn('lag2_set');
          __calls.length = 0; document.getElementById('lgNew').value = 'Norges Fiskarlag'; __tap('[data-pa="lgRename"]'); await __w(60); R.reOrg = __fn('lag2_set').length;
          document.getElementById('lgNew').value = 'Havørn'; __tap('[data-pa="lgRename"]'); await __w(200); R.re = __fn('lag2_set');
          __tap('[data-pa="lgTab"][data-t="med"]'); await __w(60); t = __txt(); R.med = /Ola/.test(t) && /Deg/.test(t) && /Formann/.test(t) && /Medlem/.test(t);
          R.meBtn = document.querySelectorAll('.lg-mem').length === 2 && document.querySelectorAll('[data-pa="lgSel"]').length === 1;
          __tap('[data-pa="lgSel"]'); await __w(60); R.minMed = Math.min(...hh('#phView .ph-btn, #phView .ph-sub button')); __calls.length = 0; __tap('[data-pa="lgRank"][data-r="1"]'); await __w(200); R.board = __fn('lag2_rank');
          __tap('[data-pa="lgSel"]'); await __w(60); __calls.length = 0; __tap('[data-pa="lgGive"]'); await __w(60); R.give1 = __fn('lag2_rank').length; R.giveArm = /Trykk igjen for å gi fra deg/.test(__txt());
          __tap('[data-pa="lgKick"]'); await __w(60); R.kick1 = __fn('lag2_kick').length; R.kickArm = /Trykk igjen for å ta ut/.test(__txt()) && !/Trykk igjen for å gi fra deg/.test(__txt());
          __tap('[data-pa="lgKick"]'); await __w(200); R.kick2 = __fn('lag2_kick');
          // a second tap that comes too late is a first tap again
          __DB.members.push({id:'ffffffffff', user:'Ola', boat:'Fjordbris', rank:0, me:false, on:true, st:'sailing', days:0, land:false}); LAG2.fetch(true); await __w(200);
          __tap('[data-pa="lgSel"]'); await __w(60); __calls.length = 0; __tap('[data-pa="lgKick"]'); await __w(60); LAG2._G.armAt -= 9000; __tap('[data-pa="lgKick"]'); await __w(120); R.late = __fn('lag2_kick').length; return R; })()""")
        print(ok(r['askMsg'] == 1 and r['head'] and r['yes'] == [{'p_target': 'dddddddddd', 'p_yes': True}] and r['undo'] == [{'p_target': '9999999999', 'p_undo': True}]),
              'the formann hears of the one who asks (a message once), lets her in, and takes an invitation back', [r['askMsg'], r['yes'], r['undo']])
        print(ok(r['mode'] == [{'p_mode': 'ask'}] and r['reOrg'] == 0 and r['re'] == [{'p_name': 'Havørn'}]), 'the settings: who can join, and a new name (a real organisation\'s refused before the server)', [r['mode'], r['reOrg'], r['re']])
        print(ok(r['med'] and r['meBtn'] and r['board'] == [{'p_target': 'ffffffffff', 'p_rank': 1}] and r['give1'] == 0 and r['giveArm'] and r['kick1'] == 0 and r['kickArm'] and r['kick2'] == [{'p_target': 'ffffffffff'}] and r['late'] == 0),
              'the members with their rank; the formann puts a member on the board, and handing over and taking out take a second tap within eight seconds', [r['board'], r['give1'], r['kick1'], r['kick2'], r['late']])
        print(ok(r['minLag'] >= 48 and r['minMed'] >= 48), 'the lag\'s page with the settings open, and the members\' page, have nothing under 48 px to tap', [r['minLag'], r['minMed']])
        await ev("""(async () => { const D = __DB; D.members = [D.members[0], {id:'ffffffffff', user:'Ola', boat:'Fjordbris', rank:1, me:false, on:true, st:'sailing', days:0, land:false}, {id:'eeeeeeee01', user:'Kari', boat:'Nordlys', rank:0, me:false, on:false, st:'', days:1, land:false}, {id:'eeeeeeee02', user:'Nils', boat:'Havørn', rank:0, me:false, on:false, st:'', days:46, land:true}];
          D.asks = [{id:'dddddddddd', user:'Per'}]; LAG2._G.sel = null; LAG2.fetch(true); await __w(200); document.querySelector('[data-pa="lgTab"][data-t="lag"]').click(); await __w(80); document.getElementById('phView').scrollTop = 0; })()""")
        await shot('lag2-laget-staaende.png')
        await pg.set_viewport_size({'width': 1280, 'height': 800}); await ev("PHONE.render()"); await pg.wait_for_timeout(250); await shot('lag2-laget-liggende.png')
        await ev("document.querySelector('[data-pa=\"lgTab\"][data-t=\"med\"]').click()"); await pg.wait_for_timeout(150); await shot('lag2-medlemmer-liggende.png')
        await pg.set_viewport_size({'width': 800, 'height': 1280}); await ev("PHONE.render()"); await pg.wait_for_timeout(200); await shot('lag2-medlemmer-staaende.png')

        # the AIS card of a player's boat, and the Venner app
        r = await ev("""(async () => { const R = {}, D = __DB, b = S.boat, g = b.pos, now = Date.now(); PEERS.length = 0;
          PEERS.push({id:'aaaaaaaaaa', boat:'Fjordbris', vtype:'skiff', x:g.x + 1, y:g.y, hd:0, v:0, st:'port', user:'Ola', fs:0, at:now}, {id:'eeeeeeeeee', boat:'Havørn', vtype:'trebat', x:g.x - 1, y:g.y, hd:0, v:0, st:'port', user:'Nils', fs:0, at:now});
          PHONE.show(false); openPlotter(); renderBase(); renderDyn(); await __w(60); const card = () => document.getElementById('aisCard').innerText;
          // as the formann: her lag's name on the card, and the one without a lag can be invited
          AISSEL = 'paaaaaaaaaa'; renderAisCard(); await __w(250); R.name = /Fiskarlaget Havsula/.test(card()) && !document.querySelector('#aisCard [data-lgj]') && !document.querySelector('#aisCard [data-lgi]');
          AISSEL = 'peeeeeeeeee'; renderAisCard(); await __w(250); R.invBtn = /Inviter til laget/.test(card());
          R.hBtn = Math.round(document.querySelector('#aisCard [data-lgi]').getBoundingClientRect().height);
          R.hAll = Math.min(...[...document.querySelectorAll('#aisCard button')].map(e => Math.round(e.getBoundingClientRect().height)).filter(h => h > 0));
          const cq = document.getElementById('aisCard').getBoundingClientRect(); R.inside = cq.top >= 0 && cq.bottom <= innerHeight;
          D.invFull = true; __calls.length = 0; __tap('#aisCard [data-lgi]'); await __w(250); R.fullToast = __took(); R.backBtn = !!document.querySelector('#aisCard [data-lgi]'); D.invFull = false;
          __calls.length = 0; __tap('#aisCard [data-lgi]'); await __w(200); R.inv = __fn('lag2_invite'); R.invited = /Invitert til laget/.test(card());
          // without a lag: the way in
          D.mine = null; D.inv = []; LAG2._G.of = {}; LAG2._G.ofAt = {}; LAG2.fetch(true); await __w(200);
          AISSEL = 'paaaaaaaaaa'; renderAisCard(); await __w(250); R.joinBtn = /Bli med i laget/.test(card());
          // a boat in a lag that asks: «Søk om plass i laget», and when the request is sent the card says so and offers nothing more
          PEERS.push({id:'abababab01', boat:'Stormsvale', vtype:'trebat', x:g.x, y:g.y + 1, hd:0, v:0, st:'port', user:'Siv', fs:0, at:now}); renderDyn(); D.asked = []; LAG2.fetch(true); await __w(200);
          AISSEL = 'pabababab01'; renderAisCard(); await __w(250); R.askBtn = /Søk om plass i laget/.test(card()) && /Fiskarlaget Stormfugl/.test(card());
          __calls.length = 0; __tap('#aisCard [data-lgj]'); await __w(300); R.askSent = __fn('lag2_join'); renderAisCard(); await __w(60); R.askChip = /Du har søkt om plass/.test(card()) && !document.querySelector('#aisCard [data-lgj]');
          D.asked = []; LAG2.fetch(true); await __w(200);
          AISSEL = 'paaaaaaaaaa'; renderAisCard(); await __w(250); window.__aisShot = true; return R; })()""")
        await shot('lag2-ais-staaende.png')
        await pg.set_viewport_size({'width': 1280, 'height': 800}); await pg.wait_for_timeout(250); await shot('lag2-ais-liggende.png'); await pg.set_viewport_size({'width': 800, 'height': 1280}); await pg.wait_for_timeout(200)
        r2 = await ev("""(async () => { const R = {}, D = __DB, b = S.boat, g = b.pos;
          __calls.length = 0; __tap('#aisCard [data-lgj]'); await __w(250); R.join = __fn('lag2_join'); AISSEL = null; renderAisCard();
          // Venner: the formann invites a friend without a lag
          D.rank = 2; D.members.forEach(m => { m.rank = m.me ? 2 : 0; }); LAG2.fetch(true); await __w(200); FRIENDS._F.at = 0; FRIENDS.fetch(true); await __w(200);
          PHONE.show(true); PHONE.open('folk'); await __w(300); R.frBtn = !!document.querySelector('#phView [data-lgi="bbbbbbbbbb"]');
          __calls.length = 0; __tap('#phView [data-lgi="bbbbbbbbbb"]'); await __w(200); R.frInv = __fn('lag2_invite'); PEERS.length = 0; return R; })()""")
        r.update(r2)
        print(ok(r['name'] and r['invBtn'] and r['inv'] == [{'p_target': 'eeeeeeeeee', 'p_undo': False}] and r['invited'] and r['hBtn'] >= 48 and r['hAll'] >= 48 and r['inside']), 'the AIS card of a player\'s boat has her lag\'s name, and the formann invites the one without a lag; every button on the card is 48 px, and the card stays on the screen', [r['name'], r['invBtn'], r['inv'], r['hBtn'], r['hAll'], r['inside']])
        print(ok('fullt' in r['fullToast'] and r['backBtn']), 'an invitation that did not go through is not left standing as «Invitert»', [r['fullToast'], r['backBtn']])
        print(ok(r['joinBtn'] and r['join'] == [{'p_lag': 7}]), 'without a lag, the AIS card of a boat in an open lag has «Bli med i laget»', [r['joinBtn'], r['join']])
        print(ok(r['askBtn'] and r['askSent'] == [{'p_lag': 8}] and r['askChip']), 'the AIS card of a boat in a lag that asks has «Søk om plass i laget», and says so when the request is sent', [r['askBtn'], r['askSent'], r['askChip']])
        print(ok(r['frBtn'] and r['frInv'] == [{'p_target': 'bbbbbbbbbb', 'p_undo': False}]), 'the Venner app lets the formann invite a friend without a lag', [r['frBtn'], r['frInv']])

        # the Sesong app and the pub point to the app; a database without the functions
        r = await ev("""(async () => { const R = {}; PHONE.open('sesong'); await __w(150); const c = [...document.querySelectorAll('#phView .lg-s')][0]; R.season = !!c && /Fiskarlaget Havsula/.test(c.innerText);
          if (c){ c.querySelector('[data-pa="open"]').click(); await __w(120); R.opens = PHONE.app === 'lag'; }
          R.pub = /Åpne Fiskarlag-appen/.test(PUBSOC.lagHtml()) && /data-q="o:lag"/.test(PUBSOC.lagHtml()) && /Laget i havna/.test(PUBSOC.lagHtml());
          __miss = true; LAG2._G.off = false; LAG2._G.d = null; LAG2.fetch(true); await __w(200); PHONE.open('lag'); await __w(100); R.off = LAG2._G.off && /ikke klare/.test(__txt());
          window.cloudRpc = __real; CLOUD.on = __c0.on; CLOUD.user = __c0.user; PHONE.show(false); return R; })()""")
        print(ok(r['season'] and r.get('opens') and r['pub']), 'the Sesong app\'s card and the pub\'s long table open the Fiskarlag app', r)
        print(ok(r['off']), 'a database without the functions is left alone, with a word')
        await pg.set_viewport_size({'width': 1280, 'height': 800}); await pg.evaluate(MOCK)
        r = await ev("""(async () => { const R = {}; CLOUD.on = true; CLOUD.user = {id:'user_x', email:'x@y.no'}; LAG2._G.off = false; LAG2._G.d = null; LAG2._G.find = null; LAG2._G.q = ''; LAG2._G.draft.lgQ = '';
          PHONE.show(true); PHONE.open('lag'); LAG2.fetch(true); await __w(300); PHONE.render(); await __w(200);
          document.getElementById('lgName').value = 'Liggende'; __tap('.lg-sw[data-c="9"]'); await __w(60); __tap('[data-pa="lgMake"]'); await __w(300); R.made = __fn('lag2_create'); R.page = /Fiskarlaget Liggende/.test(__txt());
          __tap('[data-pa="lgLeave"]'); await __w(60); __tap('[data-pa="lgLeave"]'); await __w(300);
          __calls.length = 0; __tap('.lg-row [data-pa="lgJoin"][data-id="7"]'); await __w(300); R.join = __fn('lag2_join'); R.in = /Fiskarlaget Havsula/.test(__txt());
          const w = document.getElementById('phView').getBoundingClientRect(); R.fits = [...document.querySelectorAll('#phView .ph-card')].every(c => { const q = c.getBoundingClientRect(); return q.left >= w.left - 1 && q.right <= w.right + 1; });
          // a page that does not have the game (another device steers) asks the server for nothing
          __calls.length = 0; const h0 = TAB.held; TAB.held = true; LAG2._G.at = 0; LAG2.fetch(true); LAG2.need(['1234567890']); await __w(150); R.heldAll = __calls.map(c => c[0]); R.held = __calls.filter(c => /^lag2_/.test(c[0])).length; TAB.held = h0;
          window.cloudRpc = __real; CLOUD.on = __c0.on; CLOUD.user = __c0.user; PHONE.show(false); return R; })()""")
        print(ok(r['made'] == [{'p_name': 'Liggende', 'p_col': 9, 'p_mode': 'open', 'p_lang': 'no'}] and r['page'] and r['join'] == [{'p_lag': 7}] and r['in'] and r['fits']),
              'lying (1280x800): a lag is founded with two taps and joined with one, and the cards stay inside the phone', [r['made'], r['join'], r['fits']])
        print(ok(r['held'] == 0), 'a page that does not have the game asks the server for nothing about the lag', [r['held'], r['heldAll']])
        print('errors:', errs[:3]); await br.close()

asyncio.run(main())
