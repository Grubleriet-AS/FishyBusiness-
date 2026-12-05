"""A page sent out of sight while the 3D view makes its sea (klynge:46fd07ca, iPhones 28.11.-05.12.2026): the try mark (dsb_sea_try,
view3d/18-setup.js) is written before the sea's shaders are made and cleared when they came through. A page put in the background then
(another app, the screen locked, the PWA closed) has its timers stopped, and iOS may end it there: the next start took that for a driver
that never came back. The mark is off while the page is out of sight and back when it is seen again, so only a try made in view counts.
The page is hidden and shown again (document.hidden and visibilitychange) right after the mark is written. Prints OK or FEIL per check."""
import asyncio, json
from _env import GAME3D_MIN, boot
from playwright.async_api import async_playwright

# hidden and shown again right after the sea's try mark is first written, with the mark read in between
HIDE = """(() => { let H = false; window.__sh = null;
  Object.defineProperty(document, 'hidden', {configurable:true, get:() => H});
  Object.defineProperty(document, 'visibilityState', {configurable:true, get:() => H ? 'hidden' : 'visible'});
  const set = Storage.prototype.setItem;
  Storage.prototype.setItem = function(k, v){ set.call(this, k, v);
    if (k === 'dsb_sea_try' && !window.__sh){ window.__sh = {set:String(v)};
      H = true; document.dispatchEvent(new Event('visibilitychange')); window.__sh.hidden = localStorage.getItem('dsb_sea_try');
      H = false; document.dispatchEvent(new Event('visibilitychange')); window.__sh.shown = localStorage.getItem('dsb_sea_try'); } };
})()"""

async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--disable-gpu-compositing', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        ctx = await br.new_context(viewport={'width': 900, 'height': 600}); pg = await ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await ctx.add_init_script(HIDE)
        await boot(pg, GAME3D_MIN + '#notut')
        await pg.wait_for_function("typeof G3 !== 'undefined' && G3.isActive()", timeout=120000); await pg.wait_for_timeout(2000)
        r = await pg.evaluate("({sh:window.__sh, tryLeft:localStorage.getItem('dsb_sea_try'), gone:localStorage.getItem('dsb_sea_gone'), sea:localStorage.getItem('dsb_sea'), lvl:G3._debug.seaLvl, why:G3.failWhy || ''})")
        print(json.dumps(dict(r, errs=errs[:3])))
        sh = r['sh'] or {}
        print(('OK  ' if sh.get('set') and sh.get('hidden') is None else 'FEIL') + ' the sea try mark is off while the page is out of sight (a page ended there is not a driver that never came back)')
        print(('OK  ' if sh.get('shown') and sh['shown'].split(':')[0] == sh['set'].split(':')[0] else 'FEIL') + ' the mark is back when the page is seen again, the sea still being made')
        print(('OK  ' if r['tryLeft'] is None and r['gone'] is None and r['lvl'] == 0 and r['sea'] is None and not r['why'] else 'FEIL') + ' the sea came through: no mark left, the full sea')
        print(('OK  ' if not errs else 'FEIL') + ' sidefeil: ' + json.dumps(errs[:3]))
        await br.close()
asyncio.run(main())
