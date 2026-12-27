"""The pub's chat (chatRefresh in ui/09b-pub.js, fetched by PUBSOC every 3 s while the chat panel is open): an answer that changes
nothing leaves the list's lines standing (the same nodes, nothing written inside .pb-chat-list); a new line is written and shows
(issue #1085). The cloud is stubbed in the page. 3D: the pub is a room in the 3D view. Prints OK or FEIL per check."""
from _env import boot
import asyncio, json
from playwright.async_api import async_playwright


def check(ok, what, extra=''):
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + json.dumps(extra, ensure_ascii=False, default=str)[:400]) if extra != '' else ''))


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-gpu-compositing'])
        pg = await (await b.new_context(viewport={'width': 1000, 'height': 640}, has_touch=True)).new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg)
        await pg.evaluate("""(() => { S.tut = 0; S.t = Math.round((Date.UTC(2027, 2, 3, 19) - EPOCH) / 6e4);
          const q = portById(S.boat.port) || PORTS.find(x => x.mottak); S.boat.status = 'port'; S.boat.port = q.id; S.boat.pos = {...q.p}; renderActs(); })()""")
        await pg.evaluate("doAct({dataset:{act:'pub'}, disabled:false})"); await pg.wait_for_timeout(2500)
        on = await pg.evaluate("PUB3.isOpen()")
        check(on, 'puben åpner', on)
        await pg.evaluate("""(() => { window.PCHAT = [{id:1, from:'aaaaaaaaaa', user:'Kari', body:'Full last i dag!', me:false, age:300}]; window._real = cloudRpc;
          window.cloudRpc = async (fn, a) => fn === 'pub_chat_get' ? {lines:PCHAT.map(x => Object.assign({}, x)), gone:[]} : fn === 'pub_blocks' ? [] : null;
          CLOUD.on = true; CLOUD.user = {id:'u1'}; CLOUD.guest = false; S.pubSoc = {};
          document.querySelector('#pub3 [data-q="chat"]').click(); })()""")
        await pg.wait_for_function("document.querySelector('#pub3 .pb-chat-list') && document.querySelector('#pub3 .pb-chat-list').textContent.includes('Full last')", timeout=30000)
        await pg.wait_for_timeout(500)
        r = await pg.evaluate("""(async () => { const l = document.querySelector('#pub3 .pb-chat-list'), c0 = l.firstElementChild; let n = 0;
          new MutationObserver(ms => { n += ms.length; }).observe(l, {childList:true, subtree:true, characterData:true});
          await new Promise(r => setTimeout(r, 7000)); const same = n, kept = document.querySelector('#pub3 .pb-chat-list') === l && l.firstElementChild === c0;
          PCHAT.push({id:2, from:'bbbbbbbbbb', user:'Per', body:'Hei fra Per', me:false, age:60}); n = 0;
          await new Promise(r => setTimeout(r, 7000)); const shown = document.querySelector('#pub3 .pb-chat-list').textContent.includes('Hei fra Per');
          return {same, kept, changed:n, shown}; })()""")
        check(r['same'] == 0 and r['kept'], 'pubchatten hentet på nytt med samme svar: linjene står, ingenting skrives i lista', r)
        check(r['changed'] > 0 and r['shown'], 'en ny linje i pubchatten: lista skrives, og linja står der', r)
        await pg.evaluate("() => { window.cloudRpc = window._real; CLOUD.on = false; CLOUD.user = null; }")
        check(errs == [], 'ingen sidefeil', errs)
        await b.close()

asyncio.run(main())
