"""Stambordet, the fiskarlag's table in every pub (Fiskarlag 2 FL9, steg 210; ui/10x-lag.js bordHtml and bordAct, ui/09c-pubsoc.js lagHtml,
docs/planer/fiskarlag-2-samlingssted.md; Jonas 08.12.2026: «et samlingsted og sosial arena for fiskarlaget», V1 «Stambordet», V2 the old
harbour club's weekly goal goes, V3 the table and what happens at it, V4 a round costs 120 kr a member at the table). Without an account
the table says how to get one; without a lag it points to the Fiskarlag app, and nobody joins the old harbour club; in a lag it has the
lag's name, who of the lag sits at the table and lies in the harbour, the week with the step, the place and the agreements filled, the
channel's last lines with the quick lines, the lag's records, a toast for the step reached and for an agreement filled (one tap, a fixed
line in the channel, once each), and a round on the members at the table (120 kr each from her own money to the game, once an evening,
said in the channel; not when nobody sits there or she cannot afford it). A week with points counts for the badge of the weeks. The old
harbour club: a goal reached in the game week Stambordet came is collected once, and after that week it is asked about no more; its card
in the Sesong app is gone. A page that does not have the game does nothing. The village contest's card in the Sesong app is as before.
A mock stands in for the database. Pictures of the table's text are in pubtest. Prints OK or FEIL per check."""
from _env import GAME, OUT, boot
import asyncio, json, os
from playwright.async_api import async_playwright

ok = lambda c: 'OK  ' if c else 'FEIL'

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--disable-gpu-compositing', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        pg = await (await b.new_context(viewport={'width': 800, 'height': 1280})).new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg, GAME)
        r = await pg.evaluate("""(async () => { const R = {}; S.tut = 0; const q = portById(S.boat.port) || PORTS.find(x => x.mottak); S.boat.status = 'port'; S.boat.port = q.id; S.boat.pos = {...q.p}; S.cash = 50000;
          const w = ms => new Promise(f => setTimeout(f, ms)), n = v => String(v || '').replace(/<[^>]+>/g, ' ').replace(/\\s+/g, ' ');
          const calls = window.__calls = []; const fn = k => calls.filter(c => c[0] === k).map(c => c[1]);
          const DB = {lag:null, lines:[{id:1, from:'aaaaaaaaaa', user:'Oda_Nord', body:'Full last i dag!', me:false, kind:0, age:300}], old:{port:q.id, n:3, goal:4500, kg:5200, active:3, hit:true, hitAt:1, members:[{user:'Kari', kg:3000, me:false}, {user:'', kg:2200, me:true}]}};
          const MEM = [{id:'c0ffee0001', user:'Meg', boat:'Havbris', rank:0, me:true, on:true, st:'port', days:0, land:false}, {id:'aaaaaaaaaa', user:'Oda_Nord', boat:'Fjordbris', rank:2, me:false, on:true, st:'port', days:0, land:false},
            {id:'bbbbbbbbbb', user:'Kari_Vest', boat:'Nordlys', rank:0, me:false, on:true, st:'port', days:0, land:false}, {id:'cccccccccc', user:'Per_Sor', boat:'Von', rank:0, me:false, on:false, st:'', days:2, land:false}];
          const reg = landsdel(q.p), others = PORTS.filter(x => x.mottak && x.id !== q.id).slice(0, 6); const bygde = {[reg]:{n:7, rows:others.slice(0, 5).map((x, i) => ({port:x.id, kg:9000 - i * 1500, n:4 - (i > 2 ? 2 : 0), me:false, rank:i + 1})).concat([{port:q.id, kg:1200, n:1, me:true, rank:6}]), mine:{port:q.id, kg:1200, rank:6}}};
          window.cloudRpc = async (f, a) => { calls.push([f, a]);
            if (f === 'lag2_get') return DB.lag ? {lag:{id:9, name:'Nordavind', col:3, mode:'open', lang:'no', at:'', n:4, cap:30, reg:'nord'}, rank:0, members:MEM, asks:[], invs:[]} : {lag:null, inv:[], asked:[]};
            if (f === 'lag2_avtale_get') return {lag:!!DB.lag, w:48, from:0, to:0, now:0, gh:0, rank:0, left:3, open:true, due:[], cur:[{id:71, port:q.id, sp:'sei', size:1, kg:3000, pct:5, done_kg:3000, hit:true}, {id:72, port:q.id, sp:'hyse', size:1, kg:3000, pct:5, done_kg:100, hit:false}], prev:[], wishes:[], ports:[],
              uke:{pts:310, gp:12, gp_me:0, step:1, n:3, done:false, steps:[300, 800, 1500], min:20, loads:5, members:[], me:{kg:1000, hold:5000, pts:40, kr:[0, 0, 0]}, place:2, of:5}};
            if (f === 'lag2_chat_get') return {lag:true, lines:DB.lines.filter(x => x.id > (a.p_after || 0)), gone:[], notice:null, rank:0};
            if (f === 'lag2_chat_send'){ if (DB.refuse) return DB.refuse; DB.lines.push({id:DB.lines.length + 1, from:'c0ffee0001', user:'Meg', body:a.p_body, me:true, kind:0, age:0}); return {ok:true}; }
            if (f === 'lag2_rec_get') return [{sp:'torsk', kg:24.6, user:'Oda_Nord', me:false}, {sp:'kveite', kg:61.2, user:'', me:true}]; if (f === 'lag2_rec_put') return 'ok';
            if (f === 'lag2_help_get') return {lag:!!DB.lag, w:48, due:{n:0, upto:0}, asks:[], left:{asks:3, gifts:10, kr:4000}, gave:[], got:[], thanks:[], members:[], gp:0};
            if (f === 'lag2_coop_get') return {mine:[], offers:[], due:{kr:0, kg:0, n:0, upto:0}}; if (f === 'lag2_chat_n') return 0; if (f === 'pub_blocks') return [];
            if (f === 'lag2_fadder_get' || f === 'lag2_kvote_get' || f === 'lag2_lenke_get') return {lag:false, ok:false}; if (f === 'lag2_pos' || f === 'lag2_tows' || f === 'lag2_marks_get' || f === 'lag2_find') return []; if (f === 'lag2_of') return {};
            if (f === 'lag_get') return DB.old; if (f === 'bygde_top') return bygde; return null; };
          // who is here: Oda sits in the pub, Kari lies in the harbour (the pub's own list reads these two)
          peerStates = () => [{id:'paaaaaaaaaa', st:'port', p:{...q.p}, user:'Oda_Nord', name:'Fjordbris'}, {id:'pbbbbbbbbbb', st:'port', p:{...q.p}, user:'Kari_Vest', name:'Nordlys'}, {id:'pdddddddddd', st:'port', p:{...q.p}, user:'Fremmed', name:'Annen'}];
          let SIT = ['aaaaaaaaaa', 'dddddddddd']; rtPubIds = () => SIT;
          // not signed in
          CLOUD.on = false; R.noCloud = n(PUBSOC.lagHtml());
          CLOUD.on = true; CLOUD.user = {id:'user_x'}; CLOUD.guest = false; S.pubSoc = {}; LAG2._G.off = false; LAG2._G.d = null; LAG2._G.at = 0;
          // no lag: the way to the app, and nothing of the old harbour club to join
          PUBSOC.lagHtml(); await w(400); const h0 = PUBSOC.lagHtml(); R.noLag = [/Stambordet er fiskarlagets faste bord/.test(n(h0)), /Du er ikke med i et fiskarlag ennå/.test(n(h0)), /data-q="sb:app"/.test(h0), /lagjoin|Bli med i fiskarlaget|1 500 kg/.test(h0)];
          PHONE.show(false); PUBSOC.act('sb:app', null); await w(200); R.app = [PHONE.isOpen(), PHONE.app]; PHONE.show(false);
          // in a lag
          DB.lag = true; LAG2._G.at = 0; LAG2.fetch(true); await w(500); PUBSOC.lagHtml(); await w(700); const h1 = PUBSOC.lagHtml(), t1 = n(h1);
          R.table = [/Fiskarlaget Nordavind/.test(t1), /Ved bordet nå: Oda_Nord/.test(t1), /I havna: Kari_Vest/.test(t1), !/Fremmed/.test(t1), /2 medlemmer er i spillet nå/.test(t1), /322 poeng denne uka · trinn 1 nådd · nr\\. 2 blant lagene · 1 av 2 avtaler fylt/.test(t1)];
          R.kanal = [/Oda_Nord : Full last i dag!/.test(t1), (h1.match(/data-q="sb:q:/g) || []).length, /data-q="sb:kan"/.test(h1)];
          R.rec = [/Lagets rekorder på veggen/.test(t1), /Torsk · 24,6 kg · Oda_Nord/.test(t1), /Kveite · 61,2 kg · deg/.test(t1)];
          R.lagw = [Object.keys(S.pubSoc.lagWk || {}), achC('lag')];
          // the toast: one for the step and one for the agreement filled; one tap sends the fixed line, once
          const sk = [...h1.matchAll(/data-q="sb:(skal:[^"]+)"/g)].map(m => m[1]); R.skal0 = [sk.length, /Skål! Laget har nådd trinn 1 denne uka\\./.test(t1), /Skål! Laget har fylt avtalen på sei til /.test(t1)];
          calls.length = 0; const cash0 = S.cash; PUBSOC.act('sb:' + sk[0], null); await w(1500); const h2 = PUBSOC.lagHtml();
          R.skal1 = [fn('lag2_chat_send').map(a => a.p_body), [...h2.matchAll(/data-q="sb:(skal:[^"]+)"/g)].length, S.cash === cash0, /Deg : Skål! Laget har nådd trinn 1/.test(n(h2)), Object.keys(S.lgSkal).length];
          PUBSOC.act('sb:' + sk[0], null); await w(300); R.skalOnce = fn('lag2_chat_send').length;
          // the server refuses the line (its pace: one line every two seconds): the toast is not used up, and stands to be tapped again
          await w(2400); DB.refuse = {ok:false, why:'wait'}; calls.length = 0; PUBSOC.act('sb:' + sk[1], null); await w(600); const h3 = PUBSOC.lagHtml();
          R.skalNo = [fn('lag2_chat_send').length, Object.keys(S.lgSkal).length, /Skål! Laget har fylt avtalen på sei/.test(n(h3)), (document.getElementById('toast') || {}).textContent || ''];
          // and a round the server refuses costs nothing and is not used up
          await w(2400); const cr = S.cash; PUBSOC.act('sb:runde', null); await w(600); R.roundNo = [cr - S.cash, S.pubSoc.roundLagE == null, fn('lag2_chat_send').length]; DB.refuse = null;
          // the buttons rest for the two seconds after a line
          await w(2400); calls.length = 0; PUBSOC.act('sb:q:0', null); PUBSOC.act('sb:q:1', null); await w(300); R.rest = [fn('lag2_chat_send').length, /data-q="sb:q:1" disabled/.test(PUBSOC.lagHtml())];
          // a quick line
          await w(2400); calls.length = 0; PUBSOC.act('sb:q:2', null); await w(1500); R.quick = fn('lag2_chat_send').map(a => a.p_body);
          // the round: 120 kr for each member at the table (one: the stranger is no member), once an evening, said in the channel
          await w(2400); const hr = PUBSOC.lagHtml(); R.round0 = [/Spander en runde på laget · 120 kr/.test(n(hr)), /120 kr per medlem ved bordet, én gang i kvelden/.test(n(hr)), /data-q="sb:runde"(?! disabled)/.test(hr)];
          calls.length = 0; const m0 = S.msgs.length; PUBSOC.act('sb:runde', null); await w(1500); const hr2 = PUBSOC.lagHtml();
          R.round1 = [cash0 - S.cash, fn('lag2_chat_send').map(a => a.p_body), /data-q="sb:runde" disabled/.test(hr2), /Du har spandert en runde på laget i kveld/.test(n(hr2)), S.msgs.slice(m0).filter(m => /spanderte en runde på laget/.test(m.no)).length, fn('pub_greet').length];
          await w(2400); PUBSOC.act('sb:runde', null); await w(300); R.roundOnce = [cash0 - S.cash, fn('lag2_chat_send').length];
          // nobody at the table, and not enough money
          S.pubSoc.roundLagE = null; SIT = ['dddddddddd']; const hn = PUBSOC.lagHtml(); R.roundNone = [/data-q="sb:runde" disabled/.test(hn), /Ingen andre fra laget sitter ved bordet akkurat nå/.test(n(hn))];
          SIT = ['aaaaaaaaaa']; S.cash = 20; const kk = typeof kkLimit === 'function' ? kkLimit() : 0; const hp = PUBSOC.lagHtml(); R.roundPoor = [kk, kk > 100 || /data-q="sb:runde" disabled/.test(hp)]; S.cash = 50000;
          // «Skriv i kanalen» opens the app on the channel
          PHONE.show(false); PUBSOC.act('sb:kan', null); await w(300); R.kan = [PHONE.isOpen(), PHONE.app, LAG2._G.tab]; PHONE.show(false);
          // a page that does not have the game does nothing
          await w(2400); calls.length = 0; S.pubSoc.roundLagE = null; TAB.held = true; const c1 = S.cash; PUBSOC.act('sb:runde', null); PUBSOC.act('sb:q:0', null); await w(300); TAB.held = false; R.held = [c1 - S.cash, fn('lag2_chat_send').length];
          // the old harbour club: a goal reached in the game week Stambordet came is collected once; the next week it is asked about no more
          calls.length = 0; PUBSOC._lg.d = null; PUBSOC._lg.at = 0; PUBSOC.enter(); await w(400); const ho = PUBSOC.lagHtml(), c2 = S.cash;
          R.old = [fn('lag_get').length, /Det gamle havnelaget nådde ukas mål/.test(n(ho)), /data-q="lagpay"/.test(ho), fn('lag_join').length];
          PUBSOC.act('lagpay', null); await w(200); R.oldPay = [S.cash - c2, /data-q="lagpay"/.test(PUBSOC.lagHtml())]; PUBSOC.act('lagpay', null); R.oldOnce = S.cash - c2;
          S.t += 7 * 24 * 60; calls.length = 0; PUBSOC._lg.at = 0; PUBSOC.enter(); await w(400); R.oldNext = [fn('lag_get').length, /data-q="lagpay"/.test(PUBSOC.lagHtml()), /havnelaget/.test(n(PUBSOC.lagHtml()))];
          PUBSOC.lagHtml(); R.lagwNext = Object.keys(S.pubSoc.lagWk || {}).sort();
          R.seasonCard = PUBSOC.lagCard();
          // Kystposten's story of an old club's goal (as the server wrote it: no names) is still read
          const st = pressStory({id:1, kind:'lag', gh:100, x:q.p.x, y:q.p.y, d:{port:q.id, kg:14200, n:9}}); R.story = !!(st && /Fiskarlaget i .* nådde ukemålet/.test(st.h[0]) && /14\\u00a0200 kg levert av 9 båter/.test(st.ing[0]));
          // «Ukas fangst» has the lag's own week and nothing of the old harbour club, and asks the old club's function for nothing
          calls.length = 0; R.ukas = typeof ukeLag === 'undefined';
          // the village contest's card in the Sesong app, as before
          PHONE.show(true); PHONE.open('sesong'); PHONE.render(); await w(500); PHONE.render(); await w(200); const bc = [...document.querySelectorAll('#phView .ph-card')].find(c => /Bygdekampen/.test(c.textContent)), txt3 = bc ? bc.innerText : '', all3 = document.getElementById('phView').innerText;
          R.bygde = [new RegExp('Bygdekampen i ' + LANDSDEL[reg][0]).test(txt3), new RegExp('Ditt mottak, ' + q.name + ', er nummer 6 av 7').test(txt3), txt3.includes('1\\t' + others[0].name + '\\t9\\u00a0000\\t4'), txt3.includes('6\\t' + q.name + '\\t1\\u00a0200\\t1'), !/^4\t/m.test(txt3)];
          R.seasonOld = /Fiskarlaget i /.test(all3) || /1 500 kg for hver/.test(all3); R.port = q.name;
          return R; })()""")
        print(ok('Registrer deg for å være med i et fiskarlag' in r['noCloud'] and 'Stambordet er fiskarlagets faste bord' in r['noCloud']), 'without an account Stambordet says what it is and how to get an account', r['noCloud'][:160])
        print(ok(r['noLag'] == [True, True, True, False] and r['app'] == [True, 'lag']), 'without a lag the table points to the Fiskarlag app, and nothing of the old harbour club is offered', r['noLag'], r['app'])
        print(ok(r['table'] == [True] * 6), 'in a lag the table has the lag\'s name, who of it sits at the table and lies in the harbour (not a stranger), how many are in the game, and the week with the step, the place and the agreements filled', r['table'])
        print(ok(r['kanal'] == [True, 5, True] and r['rec'] == [True, True, True]), 'the channel\'s last lines stand on the table with the five quick lines and the way to write, and the lag\'s records hang on the wall', r['kanal'], r['rec'])
        print(ok(r['skal0'] == [2, True, True] and r['skal1'] == [['Skål! Laget har nådd trinn 1 denne uka.'], 1, True, True, 1] and r['skalOnce'] == 1), 'a toast for the step reached and one for the agreement filled: one tap says the fixed line in the channel, once, and costs nothing', r['skal0'], r['skal1'], r['skalOnce'])
        print(ok(r['quick'] == ['Full last i dag!'] and r['rest'] == [1, True]), 'a quick line is one tap at the table, and the buttons rest for the two seconds the server asks between lines', r['quick'], r['rest'])
        print(ok(r['skalNo'][:3] == [1, 1, True] and 'Vent litt' in r['skalNo'][3] and r['roundNo'] == [0, True, 2]), 'when the server refuses the line, the toast is not used up and the round costs nothing and can be bought again', r['skalNo'], r['roundNo'])
        print(ok(r['round0'] == [True, True, True] and r['round1'] == [120, ['Runden er på meg ved Stambordet i ' + r['port'] + '!'], True, True, 1, 0] and r['roundOnce'] == [120, 1]),
              'a round on the lag costs 120 kr for each member at the table (a stranger in the pub is not counted), is said in the channel, and is once an evening; the kroner go to the game and nobody is sent anything', r['round0'], r['round1'], r['roundOnce'])
        print(ok(r['roundNone'] == [True, True] and r['roundPoor'][1]), 'no round when nobody of the lag sits at the table, or she cannot afford it', r['roundNone'], r['roundPoor'])
        print(ok(r['kan'] == [True, 'lag', 'kan'] and r['held'] == [0, 0]), '«Skriv i kanalen» opens the Fiskarlag app on the channel; a page that does not have the game does nothing at the table', r['kan'], r['held'])
        print(ok(r['lagw'][0] == ['0'] and r['lagwNext'] == ['0', 'l48']), 'a week with points in the lag counts for the badge of the weeks, as a week in the old harbour club did, and the game week the old club counted is not counted twice', r['lagw'], r['lagwNext'])
        print(ok(r['old'] == [1, True, True, 0] and r['oldPay'] == [3000, False] and r['oldOnce'] == 3000 and r['oldNext'] == [0, False, False]),
              'the old harbour club: a goal reached in the game week Stambordet came is collected once; the week after it is asked about no more, and nobody joins it', r['old'], r['oldPay'], r['oldOnce'], r['oldNext'])
        print(ok(r['seasonCard'] == '' and not r['seasonOld'] and all(r['bygde']) and r['story'] and r['ukas']), 'the old club\'s card is gone from the Sesong app and its line from «Ukas fangst»; Kystposten still reads a story of an old club\'s goal; the village contest\'s card is as before, with three plants above', r['seasonCard'], r['seasonOld'], r['bygde'], r['story'], r['ukas'])
        print('errors:', errs[:3]); await b.close()

asyncio.run(main())
