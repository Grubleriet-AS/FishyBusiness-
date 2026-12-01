"""The sea's try mark and a page put away while it is made (klynge:46fd07ca, 01.12.2026): on iPhones and Macs (Apple GPU) the next load
found the mark of a try that never came back (dsb_sea_try) and took it for a crash, «1 av 2», though the page had only been put away
(the app switched, the tab closed or reloaded) while the shaders were made, and the system ended it there. Two such starts in a row put
the sea a level down for good. Here a page is hidden right after the mark is written, and what it leaves in storage at that moment (what
a page ended while away leaves) is where the next load starts, twice; the third load must still be on the full sea with nothing counted.
And a page that is shown again while the sea is still being made writes its mark again, so a crash after that is still seen.
Prints OK or FEIL per check."""
import asyncio, json
from _env import GAME3D_MIN, boot
from playwright.async_api import async_playwright

# on the first write of this page's sea mark: the page is hidden (as when the app is switched away), and storage read at that moment;
# then shown again so the start goes on
HOOK = """(() => { const set = Storage.prototype.setItem; let done = false; let hid = false;
  const vis = h => { hid = h; try { Object.defineProperty(document, 'visibilityState', {configurable:true, get:() => hid ? 'hidden' : 'visible'});
    Object.defineProperty(document, 'hidden', {configurable:true, get:() => hid}); } catch (e){} document.dispatchEvent(new Event('visibilitychange')); };
  Storage.prototype.setItem = function(k, v){ const r = set.apply(this, arguments);
    if (k === 'dsb_sea_try' && !done && window.__hideOnTry){ done = true; vis(true);
      window.__left = {dsb_sea_try:localStorage.getItem('dsb_sea_try'), dsb_sea_gone:localStorage.getItem('dsb_sea_gone'), dsb_sea:localStorage.getItem('dsb_sea')};
      setTimeout(() => { vis(false); window.__shown = localStorage.getItem('dsb_sea_try'); }, 0); }
    return r; }; })();"""

async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--disable-gpu-compositing', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        ctx = await br.new_context(viewport={'width': 900, 'height': 600}); pg = await ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await ctx.add_init_script("window.__hideOnTry = window.name === 'hide' && /index\\.html/.test(location.pathname);" + HOOK)
        SITE = GAME3D_MIN.split('#')[0].rsplit('/', 1)[0] + '/kilder.html'
        KEYS = "['dsb_sea', 'dsb_sea_try', 'dsb_sea_gone', 'dsb_sea_ok', 'dsb_sea_mid', 'dsb_sea_midtry', 'dsb_sea_midgone', 'dsb_sea_re'].forEach(k => localStorage.removeItem(k))"
        booted = []
        async def load(left, hide):
            # the storage a page ended while away left behind (its mark's time put a minute back: that page is long gone), then the game anew
            await pg.goto(SITE); await pg.evaluate(KEYS)
            await pg.evaluate("l => { for (const [k, v] of Object.entries(l || {})) if (v !== null) localStorage.setItem(k, k === 'dsb_sea_try' && v.split(':').length >= 3 ? v.split(':').slice(0, 2).concat([Date.now() - 60000]).join(':') : v); }", left)
            await pg.evaluate("h => { window.name = h ? 'hide' : ''; }", hide)
            await pg.goto('about:blank')
            url = GAME3D_MIN + '#notut'
            if booted: pg.set_default_timeout(120000); await pg.goto(url)
            else: await boot(pg, url); booted.append(1)
            await pg.wait_for_function("typeof G3 !== 'undefined' && G3.isActive()", timeout=120000); await pg.wait_for_timeout(1500)
            return await pg.evaluate("({left:window.__left || null, shown:window.__shown === undefined ? 'unset' : window.__shown, lvl:G3._debug.seaLvl, sea:localStorage.getItem('dsb_sea'), gone:localStorage.getItem('dsb_sea_gone'), tryNow:localStorage.getItem('dsb_sea_try')})")
        R = {}
        R['a'] = await load(None, True)                                  # put away while the sea is made, ended there
        R['b'] = await load(R['a']['left'], True)                        # the same once more
        R['c'] = await load(R['b']['left'], False)                       # the third start
        print(json.dumps(dict(R, errs=errs[:3])))
        a, b, c = R['a'], R['b'], R['c']
        print(('OK  ' if a['left'] and a['left']['dsb_sea_try'] is None and b['left'] and b['left']['dsb_sea_try'] is None else 'FEIL') + ' a page hidden while its sea is made leaves no try mark behind (an end while away is not a crash)')
        print(('OK  ' if b['left'] and b['left']['dsb_sea_gone'] is None else 'FEIL') + ' the next load after one counts nothing (no «1 av 2»)')
        print(('OK  ' if c['lvl'] == 0 and c['sea'] is None and c['gone'] is None and c['tryNow'] is None else 'FEIL') + ' two such starts in a row: the third is still on the full sea')
        print(('OK  ' if isinstance(a['shown'], str) and a['shown'].startswith('0:') else 'FEIL') + ' shown again while the sea is still made, the mark is written again (a crash after it is still seen)')
        print(('OK  ' if not errs else 'FEIL') + ' no page errors')
        await br.close()
asyncio.run(main())
