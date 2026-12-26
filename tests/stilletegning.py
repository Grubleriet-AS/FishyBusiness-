"""An answer from the server in the background that changes nothing writes nothing (issue #1085; PHONE.renderQuiet in ui/phone/06-render.js,
the lag in ui/10x-lag.js, the friends in ui/10k-friends.js). The cloud is stubbed in the page; a MutationObserver counts what is written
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
        await pg.evaluate("() => { window.cloudRpc = window._real; CLOUD.on = false; CLOUD.user = null; }")
        check(errs == [], 'ingen sidefeil', errs)
        await b.close()

asyncio.run(main())
