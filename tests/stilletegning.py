"""An answer from the server in the background that changes nothing writes nothing (issue #1085; PHONE.renderQuiet in ui/phone/06-render.js,
the lag and its channel in ui/10x-lag.js, the friends in ui/10k-friends.js; the pub's chat in tests/pubchatstille.py). The cloud is stubbed in the page; a MutationObserver counts what is written
into the phone's page. The friends and the lag fetched again with the same answer: nothing written. A changed answer: written. A tap's
PHONE.render() writes the page as before. Prints OK or FEIL per check."""
from _env import boot
import asyncio, json
from playwright.async_api import async_playwright


def check(ok, what, extra=''):
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + json.dumps(extra, ensure_ascii=False, default=str)[:400]) if extra != '' else ''))


STUB = """(() => { window.DB = {friends:[{id:'aaaaaaaaaa', user:'Ola', boat:'Havbris', at:null, x:null, y:null}], lagN:0};
  window._real = cloudRpc;
  window.cloudRpc = async (fn, a) => {
    if (fn === 'friend_code') return 'KODE1234';
    if (fn === 'friends_get') return {friends:DB.friends.slice(), in:[], out:[]};
    if (fn === 'lag2_get') return {lag:null, inv:[], asked:[]};
    if (fn === 'lag2_find') return Array.from({length:DB.lagN}, (_, i) => ({id:i + 1, name:'Laget ' + i, col:0, mode:'open', lang:'no', n:2, act:1, reg:'nord'}));
    return null; };
  CLOUD.on = true; CLOUD.user = {id:'me', email:'me@x.no'}; CLOUD.guest = false;
  window.MUT = 0; new MutationObserver(m => { MUT += m.length; }).observe(document.getElementById('phView'), {childList:true, subtree:true, characterData:true}); })()"""
WAIT = "new Promise(r => setTimeout(r, 400))"


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--disable-gpu-compositing'])
        pg = await (await b.new_context(viewport={'width': 1100, 'height': 800}, has_touch=True)).new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg)
        await pg.evaluate(STUB)
        # the friends: fetched, then fetched again with the same answer, then with one more friend
        # (the handbook's pages first: the help button on top of every app changes once when they have come, a change of its own)
        await pg.evaluate("OPPSLAG.hent()"); await pg.wait_for_function("OPPSLAG.klar() || OPPSLAG.feilet()", timeout=60000)
        fr = await pg.evaluate("""(async () => { PHONE.show(true); PHONE.open('folk'); await %s; FRIENDS.fetch(true); await %s;
          MUT = 0; FRIENDS.fetch(true); await %s; const same = MUT;
          MUT = 0; DB.friends.push({id:'bbbbbbbbbb', user:'Kari', boat:'Sjøsprøyt', at:null, x:null, y:null}); FRIENDS.fetch(true); await %s; const changed = MUT;
          const shown = document.getElementById('phView').textContent.includes('Kari');
          MUT = 0; PHONE.render(); await %s; const tap = MUT; return {same, changed, shown, tap}; })()""" % (WAIT, WAIT, WAIT, WAIT, WAIT))
        check(fr['same'] == 0, 'vennene hentet på nytt med samme svar: ingenting skrives i telefonen', fr)
        check(fr['changed'] > 0 and fr['shown'], 'en ny venn i svaret: siden skrives, og vennen står der', fr)
        check(fr['tap'] > 0, 'et vanlig PHONE.render() (et trykk) skriver siden som før', fr)
        # the lag (not in one): fetched again with the same answer
        lg = await pg.evaluate("""(async () => { PHONE.open('lag'); await %s; LAG2.fetch(true); await %s;
          MUT = 0; LAG2.fetch(true); await %s; return {same:MUT, app:PHONE.app}; })()""" % (WAIT, WAIT, WAIT))
        check(lg == {'same': 0, 'app': 'lag'}, 'laget hentet på nytt med samme svar: ingenting skrives i telefonen', lg)
        # the lag's channel (chRefresh in ui/10x-lag.js, fetched by the game's own 12 s timer while the tab is open): the same answer leaves
        # the list's lines standing (the same nodes, nothing written inside #lgChat); a new line is written and shows
        await pg.evaluate("""(() => { const MEM = [{id:'c0ffee0001', user:'Meg', boat:'Havbris', rank:0, me:true, on:true, st:'port', days:0, land:false},
            {id:'aaaaaaaaaa', user:'Kari', boat:'Måken', rank:2, me:false, on:true, st:'port', days:0, land:false}];
          DB.chat = [{id:1, from:'aaaaaaaaaa', user:'Kari', body:'Full last i dag!', me:false, kind:0, age:300}];
          const prev = window.cloudRpc;
          window.cloudRpc = async (fn, a) => fn === 'lag2_get' ? {lag:{id:9, name:'Nordavind', col:3, mode:'open', lang:'no', at:'', n:2, cap:30, reg:'nord'}, rank:0, members:MEM, asks:[], invs:[]}
            : fn === 'lag2_chat_get' ? {lag:true, lines:DB.chat.map(x => Object.assign({}, x)), gone:[], notice:null, rank:0}
            : fn === 'lag2_tows' || fn === 'lag2_pos' || fn === 'pub_blocks' ? [] : prev(fn, a);
          window.CMUT = 0; new MutationObserver(ms => { for (const m of ms) if (m.target.id === 'lgChat' || (m.target.closest && m.target.closest('#lgChat'))) CMUT++; })
            .observe(document.getElementById('phView'), {childList:true, subtree:true, characterData:true});
          LAG2._G.off = false; LAG2._G.d = null; LAG2._G.at = 0; LAG2.fetch(true); })()""")
        await pg.wait_for_timeout(800)
        await pg.evaluate("PHONE.open('lag'); LAG2._G.tab = 'kan'; PHONE.render()")
        await pg.wait_for_function("document.getElementById('lgChat') && document.getElementById('lgChat').textContent.includes('Full last')", timeout=30000)
        await pg.wait_for_timeout(500)
        kn = await pg.evaluate("""(async () => { const box = document.getElementById('lgChat'), c0 = box.firstElementChild; CMUT = 0;
          await new Promise(r => setTimeout(r, 13500)); const same = CMUT, kept = document.getElementById('lgChat') === box && box.firstElementChild === c0;
          DB.chat.push({id:2, from:'bbbbbbbbbb', user:'Per', body:'Hei fra Per', me:false, kind:0, age:60}); CMUT = 0;
          await new Promise(r => setTimeout(r, 13500)); const shown = document.getElementById('lgChat').textContent.includes('Hei fra Per');
          return {same, kept, changed:CMUT, shown}; })()""")
        check(kn['same'] == 0 and kn['kept'], 'lagkanalen hentet på nytt med samme svar: linjene står, ingenting skrives i lista', kn)
        check(kn['changed'] > 0 and kn['shown'], 'en ny linje i kanalen: lista skrives, og linja står der', kn)
        await pg.evaluate("() => { window.cloudRpc = window._real; CLOUD.on = false; CLOUD.user = null; }")
        check(errs == [], 'ingen sidefeil', errs)
        await b.close()

asyncio.run(main())
