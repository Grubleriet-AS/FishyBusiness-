"""Fiskarlag 2 FL2, the lag's channel and the lag on the chart (steg 199; ui/10x-lag.js, ui/03-map.js, supabase/migrations/
20261208000000_lag2_kanal.sql, docs/planer/fiskarlag-2.md): the app and the tab «Kanal» count the lines not read; the tab has the
day's word at the top and the lines with who wrote them; opening it reads them (the count goes, and the save keeps how far); a line
is sent with its text and comes on the list, the field is emptied; a line the filter refuses says why and stays in the field; a line
with one tap; the formann writes the day's word (a member has no such button); new lines come when the channel is fetched again, from
the last id, and the field being written in is left alone; a line gone on the server goes; ⚑ opens the reasons, a report is sent, a
block takes the writer's lines away; a player in no lag has no channel; a boat of the lag has a ring in the lag's colour on the
chart, another player's has none. Everything to tap is 48 px. A mock stands in for the database. Pictures in both formats
(lag2-kanal-*.png, lag2-kart-*.png). Prints OK or FEIL per check."""
from _env import GAME, OUT, boot
import asyncio, os
from playwright.async_api import async_playwright

ok = lambda c: 'OK  ' if c else 'FEIL'

MOCK = """(() => { window.__calls = []; window.__real = cloudRpc; window.__c0 = {on:CLOUD.on, user:CLOUD.user};
  const DB = window.__DB = {rank:0, next:14, refuse:null, lag:{id:9, name:'Nordavind', col:3, mode:'open', lang:'no', at:'', n:3, cap:30, reg:'nord'},
    members:[{id:'c0ffee0001', user:'Meg', boat:'Havbris', rank:0, me:true, on:true, st:'port', days:0, land:false}, {id:'aaaaaaaaaa', user:'Kari', boat:'Sjøsprøyt', rank:2, on:true, st:'sea', days:0, land:false},
             {id:'bbbbbbbbbb', user:'Ola', boat:'Måken', rank:1, on:false, st:'port', days:2, land:false}],
    lines:[{id:10, from:'aaaaaaaaaa', user:'Kari', body:'Seien står tett utenfor Vardø i dag.', age:7200, me:false, kind:0}, {id:11, from:'bbbbbbbbbb', user:'Ola', body:'Jeg går ut i morgen tidlig. Noen som vil slå følge?', age:3600, me:false, kind:0},
           {id:12, from:'aaaaaaaaaa', user:'Kari', body:'Vi leverer sei i Vardø denne uka: avtalen mangler seks tonn.', age:1800, me:false, kind:1}, {id:13, from:'c0ffee0001', user:'Meg', body:'Jeg kommer med en last i kveld.', age:600, me:true, kind:0}],
    gone:[], blocked:[]};
  window.cloudRpc = async (fn, a) => { __calls.push([fn, a]);
    if (fn === 'lag2_get') return DB.lag ? {lag:DB.lag, rank:DB.rank, members:DB.members, asks:[], invs:[]} : {lag:null, inv:[], asked:[]};
    if (fn === 'lag2_chat_n') return DB.lag ? DB.lines.filter(x => x.id > a.p_after && !x.me).length : 0;
    if (fn === 'lag2_chat_get'){ if (!DB.lag) return {lag:false}; const nt = [...DB.lines].reverse().find(x => x.kind === 1);
      return {lag:true, rank:DB.rank, lines:JSON.parse(JSON.stringify(DB.lines.filter(x => x.id > a.p_after))), gone:DB.gone.filter(id => id <= a.p_after), notice:nt ? {id:nt.id, from:nt.from, user:nt.user, body:nt.body, age:nt.age, me:nt.me} : null}; }
    if (fn === 'lag2_chat_send'){ if (DB.refuse) return DB.refuse; const id = DB.next++; DB.lines.push({id, from:'c0ffee0001', user:'Meg', body:a.p_body, age:0, me:true, kind:a.p_kind}); return {ok:true, id}; }
    if (fn === 'lag2_chat_report') return 'ok';
    if (fn === 'pub_block'){ if (a.on_){ DB.blocked.push({who:a.who, user:'Ola'}); DB.gone.push(...DB.lines.filter(x => x.from === a.who).map(x => x.id)); DB.lines = DB.lines.filter(x => x.from !== a.who); } else DB.blocked = DB.blocked.filter(b => b.who !== a.who); return 'ok'; }
    if (fn === 'pub_blocks') return JSON.parse(JSON.stringify(DB.blocked));
    if (fn === 'lag2_of' ) return {}; if (fn === 'lag2_find' || fn === 'lag2_mottak_top') return [];
    if (fn === 'friend_code') return 'ABC234'; if (fn === 'friends_get') return {code:'ABC234', friends:[], in:[], out:[]};
    return 'ok'; };
  window.__w = ms => new Promise(f => setTimeout(f, ms)); window.__txt = () => document.getElementById('phView').innerText;
  window.__tap = sel => { const el = document.querySelector(sel); if (!el) return false; el.click(); return true; };
  window.__took = () => { const t = document.getElementById('toast'); return t ? t.textContent : ''; };
  window.__fn = n => __calls.filter(c => c[0] === n).map(c => c[1]);
  window.__sync = async () => { LAG2._G.at = 0; LAG2.fetch(true); await __w(250); PHONE.render(); await __w(60); };
  window.__again = async () => { LAG2._CH.at = 0; PHONE.render(); await __w(300); };   // (the channel fetched again, as every 12 seconds while the tab is open)
  window.__rows = () => [...document.querySelectorAll('.lg-chat li')].map(li => li.innerText.replace(/\\s+/g, ' ').trim());
  return true; })()"""


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--disable-gpu-compositing'])
        pg = await (await br.new_context(viewport={'width': 800, 'height': 1280})).new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg, GAME)
        await pg.evaluate(MOCK); ev = pg.evaluate
        shot = lambda n: pg.screenshot(path=os.path.join(OUT, n))

        r = await ev("""(async () => { const R = {}; CLOUD.on = true; CLOUD.user = {id:'user_x', email:'x@y.no'}; S.lgSeen = {hint:1}; S.lgPaid = {}; S.lgChat = 10;
          PHONE.show(true); PHONE.open('lag'); await __sync(); await __w(200); PHONE.render(); await __w(60);
          R.n = [__fn('lag2_chat_n'), LAG2.unread(), [...document.querySelectorAll('.lg-tabs button')].map(b => b.textContent)]; R.before = __fn('lag2_chat_get').length;
          PHONE.open('home'); await __w(150); const tile = document.querySelector('.ph-app[data-a="lag"] .bd'); R.tile = tile ? tile.textContent : ''; PHONE.open('lag'); await __w(100);
          __calls.length = 0; __tap('[data-pa="lgTab"][data-t="kan"]'); await __w(350);
          R.get = __fn('lag2_chat_get'); R.rows = __rows(); const nt = document.querySelector('.lg-note');
          R.note = !!nt && /Dagens beskjed fra Kari/.test(nt.innerText) && /avtalen mangler seks tonn/.test(nt.innerText) && nt.compareDocumentPosition(document.querySelector('.lg-chat')) & 4;
          R.list = R.rows.length === 3 && /^Kari 2 t ⚑ Seien står tett utenfor Vardø i dag\\.$/.test(R.rows[0]) && /^Ola 1 t ⚑ Jeg går ut i morgen tidlig/.test(R.rows[1]) && /^Deg 10 min Jeg kommer med en last i kveld\\.$/.test(R.rows[2]) && !R.rows.some(t => /Vi leverer sei/.test(t));
          R.read = [LAG2.unread(), S.lgChat, [...document.querySelectorAll('.lg-tabs button')].map(b => b.textContent)[1]];
          R.noteFlag = !!document.querySelector('.lg-note .lg-flag[data-id="12"]'); const v0 = document.getElementById('phView'); R.bottom = v0.scrollHeight - v0.scrollTop - v0.clientHeight < 4;
          R.noNote = !document.querySelector('[data-pa="lgCNote"]'); R.quick = document.querySelectorAll('[data-pa="lgCQuick"]').length; R.max = document.getElementById('lgC').maxLength;
          const hs = [...document.querySelectorAll('#phView .ph-btn, #phView .ph-sub button, #phView .lg-flag, #phView textarea')].map(e => Math.round(e.getBoundingClientRect().height)).filter(h => h > 0); R.minH = Math.min(...hs); R.nH = hs.length;
          return R; })()""")
        print(ok(r['n'][0] == [{'p_after': 10}] and r['n'][1] == 2 and r['n'][2][1] == 'Kanal · 2' and r['tile'] == '2' and r['before'] == 0), 'the lines not read (two after the last one seen) stand on the app and on the tab «Kanal», and the channel itself is not fetched before the tab is opened', [r['n'], r['tile'], r['before']])
        print(ok(r['get'] == [{'p_after': 0}] and r['note'] and r['list'] and r['noteFlag'] and r['bottom']), 'the tab «Kanal»: the day\'s word from the formann at the top (and not once more among the lines), and the lines with who wrote them and when, the player\'s own as «Deg» without ⚑; the day\'s word has its own ⚑, and the tab opens at the newest line and the field', [r['get'], r['rows'], r['noteFlag'], r['bottom']])
        print(ok(r['read'] == [0, 13, 'Kanal'] ), 'opening the tab reads the lines: the count goes, and the save keeps how far', r['read'])
        print(ok(r['noNote'] and r['quick'] == 5 and r['max'] == 420 and r['minH'] >= 48 and r['nH'] >= 10), 'a field of 420 signs, five lines to send with one tap, no day\'s word for a member, and everything to tap is at least 48 px', [r['noNote'], r['quick'], r['max'], r['minH'], r['nH']])
        await ev("document.getElementById('phView').scrollTop = 0"); await shot('lag2-kanal-staaende.png')
        await pg.set_viewport_size({'width': 1280, 'height': 800}); await ev("PHONE.render()"); await pg.wait_for_timeout(300); await shot('lag2-kanal-liggende.png')
        hL = await ev("Math.min(...[...document.querySelectorAll('#phView .ph-btn, #phView .ph-sub button, #phView .lg-flag, #phView textarea')].map(e => Math.round(e.getBoundingClientRect().height)).filter(h => h > 0))")
        await pg.set_viewport_size({'width': 800, 'height': 1280}); await ev("PHONE.render()"); await pg.wait_for_timeout(250)

        r = await ev("""(async () => { const R = {}, F = () => document.getElementById('lgC');
          // a line is sent and comes on the list; the field is emptied
          F().value = '  Fin   sei på Østbanken, kom dere ut!  '; __calls.length = 0; __tap('[data-pa="lgCSend"]'); await __w(450);
          R.send = __fn('lag2_chat_send'); R.after = __fn('lag2_chat_get'); R.last = __rows().slice(-1)[0]; R.empty = F().value === '';
          // the filter refuses: the reason is said and the line stays in the field
          __DB.refuse = {ok:false, why:'filter', what:'contact'}; F().value = 'Ring meg på 912 34 567'; __tap('[data-pa="lgCSend"]'); await __w(300); R.refused = [__took(), F().value, __rows().length];
          __DB.refuse = {ok:false, why:'wait'}; __tap('[data-pa="lgCSend"]'); await __w(300); R.wait = __took(); __DB.refuse = null; F().value = '';
          // one tap
          __calls.length = 0; __tap('[data-pa="lgCQuick"][data-i="2"]'); await __w(450); R.quick = [__fn('lag2_chat_send'), __rows().slice(-1)[0]];
          // new lines from the others come when the channel is fetched again, from the last id, and what is being written is left alone
          F().value = 'halvskrevet'; F().focus(); __DB.lines.push({id:__DB.next++, from:'bbbbbbbbbb', user:'Ola', body:'Jeg er med!', age:0, me:false, kind:0}); const lastId = __DB.next - 2;
          __calls.length = 0; LAG2._CH.at = 0; await new Promise(f => { const t0 = Date.now(), iv = setInterval(() => { if (__fn('lag2_chat_get').length || Date.now() - t0 > 14000){ clearInterval(iv); f(); } }, 200); }); await __w(300);
          R.poll = [__fn('lag2_chat_get'), lastId, __rows().slice(-1)[0], F().value, document.activeElement === F()]; F().value = ''; F().blur();
          // a line gone on the server goes here
          __DB.gone.push(10); __DB.lines = __DB.lines.filter(x => x.id !== 10); await __again(); R.gone = !__rows().some(t => /Seien står tett/.test(t));
          // ⚑: the reasons, a report, a block
          __tap('.lg-chat li:nth-child(1) .lg-flag'); await __w(100); const rep = document.querySelector('.lg-rep'); R.repOpen = !!rep && rep.querySelectorAll('[data-pa="lgCWhy"]').length === 4 && /Blokker Ola/.test(rep.innerText);
          R.repH = rep ? Math.min(...[...rep.querySelectorAll('.ph-btn')].map(e => Math.round(e.getBoundingClientRect().height))) : 0;
          __calls.length = 0; __tap('.lg-rep [data-pa="lgCWhy"][data-i="1"]'); await __w(300); R.rep = [__fn('lag2_chat_report'), __took(), !document.querySelector('.lg-rep')];
          __tap('.lg-note .lg-flag'); await __w(100); __calls.length = 0; __tap('.lg-note .lg-rep [data-pa="lgCWhy"][data-i="0"]'); await __w(300); R.repNote = __fn('lag2_chat_report');
          __tap('.lg-chat li:nth-child(1) .lg-flag'); await __w(100); __calls.length = 0; __tap('.lg-rep [data-pa="lgCBlock"]'); await __w(300); R.arm = [__fn('pub_block').length, (document.querySelector('.lg-rep [data-pa="lgCBlock"]') || {}).textContent];
          __tap('.lg-rep [data-pa="lgCBlock"]'); await __w(500); R.block = [__fn('pub_block'), __rows().filter(t => /^Ola /.test(t)).length, __took()];
          const ub = document.querySelector('[data-pa="lgCUnblock"]'); R.unb = [!!ub && /Blokkert: Ola/.test(document.querySelector('.lg-blk').innerText), ub ? Math.round(ub.getBoundingClientRect().height) : 0]; __calls.length = 0; if (ub) ub.click(); await __w(500); R.unblock = [__fn('pub_block'), !document.querySelector('[data-pa="lgCUnblock"]')];
          // a page nobody looks at fetches nothing
          Object.defineProperty(document, 'hidden', {configurable:true, get:() => true}); __calls.length = 0; LAG2._CH.at = 0; PHONE.render(); await __w(300); R.hidden = __fn('lag2_chat_get').length; delete document.hidden; await __again();
          return R; })()""")
        print(ok(r['send'] == [{'p_body': 'Fin sei på Østbanken, kom dere ut!', 'p_kind': 0}] and r['after'] == [{'p_after': 13}] and r['last'].startswith('Deg nå Fin sei på Østbanken') and r['empty']), 'a line is sent with its text (blanks tidied), comes on the list from the last id, and the field is emptied', [r['send'], r['after'], r['last']])
        print(ok(r['refused'][0].startswith('Telefonnumre og brukernavn i andre apper kan ikke deles') and r['refused'][1] == 'Ring meg på 912 34 567' and r['refused'][2] == 4 and r['wait'].startswith('Vent litt')), 'a line the filter refuses says why and stays in the field; too fast says wait', [r['refused'], r['wait']])
        print(ok(r['quick'][0] == [{'p_body': 'Full last i dag!', 'p_kind': 0}] and r['quick'][1].startswith('Deg nå Full last i dag!')), 'a line with one tap is sent as it stands', r['quick'])
        print(ok(r['poll'][0] == [{'p_after': r['poll'][1]}] and r['poll'][2].startswith('Ola nå ⚑ Jeg er med!') and r['poll'][3] == 'halvskrevet' and r['poll'][4] is True), 'while the tab is open the channel is fetched again by itself (within 12 seconds) from the last id; the new line comes, and the field being written in keeps its text and the cursor', r['poll'])
        print(ok(r['gone']), 'a line gone on the server (hidden, or from one silenced or blocked) goes from the list')
        print(ok(r['repOpen'] and r['repH'] >= 48 and r['rep'][0] == [{'p_line': 11, 'p_why': 1}] and r['rep'][1].startswith('Takk. Linja er rapportert') and r['rep'][2]), '⚑ opens the four reasons and «Blokker»; a reason sends the report and closes them', [r['repOpen'], r['repH'], r['rep']])
        print(ok(r['repNote'] == [{'p_line': 12, 'p_why': 0}] and r['arm'] == [0, 'Trykk igjen for å blokkere'] and r['block'][0] == [{'who': 'bbbbbbbbbb', 'on_': True}] and r['block'][1] == 0 and r['block'][2].startswith('Spilleren er blokkert') and r['unb'][0] and r['unb'][1] >= 48 and r['unblock'] == [[{'who': 'bbbbbbbbbb', 'on_': False}], True]),
              'the day\'s word is reported as any line; «Blokker» takes two taps, blocks the writer (the same list as in the pub) and takes her lines away; «Opphev» stands at the bottom of the channel and lets her through again', [r['repNote'], r['arm'], r['block'], r['unb'], r['unblock']])
        print(ok(r['hidden'] == 0), 'a page nobody looks at (a tab in the background) fetches nothing', r['hidden'])

        # the formann: the day's word. A player in no lag: no channel
        r = await ev("""(async () => { const R = {}; __DB.rank = 2; await __sync(); PHONE.render(); await __w(100);
          R.btn = !!document.querySelector('[data-pa="lgCNote"]'); __tap('[data-pa="lgCNote"]'); await __w(120); R.on = !!document.querySelector('[data-pa="lgCNote"].on') && /Send beskjeden/.test(document.querySelector('[data-pa="lgCSend"]').textContent);
          document.getElementById('lgC').value = 'Møt opp ved mottaket i Vardø lørdag.'; __calls.length = 0; __tap('[data-pa="lgCSend"]'); await __w(500);
          R.send = __fn('lag2_chat_send'); const nt = document.querySelector('.lg-note'); R.note = !!nt && /Dagens beskjed fra deg/.test(nt.innerText) && /lørdag/.test(nt.innerText) && __rows().some(t => /^Kari dagens beskjed · .* Vi leverer sei/.test(t));   /* the earlier day's word is an ordinary line in the list now */ R.offAgain = !document.querySelector('[data-pa="lgCNote"].on');
          __DB.lag = null; await __sync(); R.noLag = !document.querySelector('.lg-tabs') && LAG2.unread() === 0 && !document.getElementById('lgC');
          return R; })()""")
        print(ok(r['btn'] and r['on'] and r['send'] == [{'p_body': 'Møt opp ved mottaket i Vardø lørdag.', 'p_kind': 1}] and r['note'] and r['offAgain']), 'the formann writes the day\'s word: it is sent as such and stands at the top, and the next line is an ordinary one again', [r['send'], r['note']])
        print(ok(r['noLag']), 'a player in no lag has no channel and no count')

        # the chart: a boat of the lag has a ring in the lag's colour, another player's has none
        r = await ev("""(async () => { const R = {}; __DB.lag = {id:9, name:'Nordavind', col:3, mode:'open', lang:'no', at:'', n:3, cap:30, reg:'nord'}; __DB.rank = 0; await __sync();
          const g = S.boat.pos, now = Date.now(); PEERS.length = 0;
          PEERS.push({id:'aaaaaaaaaa', boat:'Sjøsprøyt', vtype:'skiff', x:g.x + 1, y:g.y, hd:0, v:0, st:'port', user:'Kari', fs:0, at:now}, {id:'eeeeeeeeee', boat:'Havørn', vtype:'trebat', x:g.x - 1, y:g.y + 0.5, hd:1, v:5, st:'out', user:'Nils', fs:0, at:now},
                     {id:'bbbbbbbbbb', boat:'Måken', vtype:'trebat', x:g.x + 0.5, y:g.y - 1, hd:2, v:5, st:'out', user:'Ola', fs:0, at:now});
          PHONE.show(false); openPlotter(); renderBase(); renderDyn(); await __w(80); const rings = [...document.querySelectorAll('#map .ais-halo.lagm')];
          R.rings = rings.length; R.col = rings.map(c => c.style.stroke || c.getAttribute('style')); R.want = LAG2.col(); R.is = [LAG2.is('aaaaaaaaaa'), LAG2.is('eeeeeeeeee'), LAG2.is('c0ffee0001')];
          R.halos = document.querySelectorAll('#map .ais-halo').length; return R; })()""")
        await shot('lag2-kart-staaende.png')
        await pg.set_viewport_size({'width': 1280, 'height': 800}); await ev("renderBase(); renderDyn()"); await pg.wait_for_timeout(300); await shot('lag2-kart-liggende.png')
        r2 = await ev("""(async () => { const n = document.querySelectorAll('#map .ais-halo.lagm').length; __DB.lag = null; await __sync(); renderDyn(); await __w(60); const none = document.querySelectorAll('#map .ais-halo.lagm').length;
          PEERS.length = 0; window.cloudRpc = __real; CLOUD.on = __c0.on; CLOUD.user = __c0.user; return [n, none]; })()""")
        print(ok(r['rings'] == 2 and r['is'] == [True, False, False] and r['halos'] >= 5 and all('rgb' in c or '#' in c for c in r['col']) and r2 == [2, 0]), 'on the chart the two boats of the lag have a ring in the lag\'s colour outside the halo, in both formats; another player\'s boat has none, and without a lag there are none', [r['rings'], r['col'], r['want'], r['is'], r2])
        print(ok(hL >= 48), 'everything to tap on «Kanal» is at least 48 px in the lying format too', hL)
        print('errors:', errs[:3]); await br.close()

asyncio.run(main())
