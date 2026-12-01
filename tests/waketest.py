"""The screen kept on (01.12.2026, ui/10e-wake.js): with a stand-in for navigator.wakeLock the game asks for the lock when it is shown,
the setting «Som telefonen» lets it go and is kept on this device, «Alltid på» asks again, and the game asks again when the page is
shown after being hidden (the browser lets go of the lock then). Prints OK or FEIL per check."""
import asyncio, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from _env import boot
from playwright.async_api import async_playwright

def ok(c): return 'OK  ' if c else 'FEIL'

STUB = """(() => { window.__wl = {req:0, rel:0, held:null};
  const mk = () => { const l = new EventTarget(); l.released = false; l.release = async () => { if (!l.released){ l.released = true; window.__wl.rel++; window.__wl.held = null; l.dispatchEvent(new Event('release')); } }; return l; };
  Object.defineProperty(navigator, 'wakeLock', {value:{request:async t => { window.__wl.req++; if (window.__wl.delay) await new Promise(r => setTimeout(r, window.__wl.delay)); const l = mk(); window.__wl.held = l; return l; }}, configurable:true}); })()"""

async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(); pg = await br.new_page(viewport={'width': 800, 'height': 1280}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.add_init_script(STUB)
        await boot(pg)
        await pg.wait_for_timeout(500)
        r0 = await pg.evaluate("({req:__wl.req, held:!!__wl.held, set:localStorage.getItem('kystfiske_wake')})")
        print(ok(r0['req'] >= 1 and r0['held']), 'the game asks for the lock when it is shown, the setting on by default', r0)
        card = await pg.evaluate("""(() => { PHONE.open('innst'); const dr = document.getElementById('phone'), b = dr.querySelectorAll('[data-pa=wakeSet]');
          return {n:b.length, on:[...b].map(e => e.className), txt:b.length ? b[0].closest('.ph-card').textContent : ''}; })()""")
        print(ok(card['n'] == 2 and card['on'][0] == 'on' and 'Skjermen' in card['txt'] and 'slukner ikke' in card['txt']), 'the card «Skjermen» in the settings, «Alltid på» chosen', card)
        r1 = await pg.evaluate("""(() => { document.querySelector('#phone [data-pa=wakeSet][data-v="0"]').click();
          return {rel:__wl.rel, held:!!__wl.held, set:localStorage.getItem('kystfiske_wake'), lock:!!WAKE.lock}; })()""")
        await pg.wait_for_timeout(200)
        print(ok(r1['rel'] >= 1 and not r1['held'] and r1['set'] == '0' and not r1['lock']), '«Som telefonen» lets the lock go and is kept on this device', r1)
        r2 = await pg.evaluate("""(async () => { const n = __wl.req; document.dispatchEvent(new Event('visibilitychange')); document.body.dispatchEvent(new PointerEvent('pointerdown', {bubbles:true})); await new Promise(r => setTimeout(r, 100)); return {asked:__wl.req - n}; })()""")
        print(ok(r2['asked'] == 0), 'off: shown again or touched, nothing is asked for', r2)
        r3 = await pg.evaluate("""(async () => { PHONE.open('innst'); document.querySelector('#phone [data-pa=wakeSet][data-v="1"]').click(); await new Promise(r => setTimeout(r, 100));
          const a = {req:__wl.req, held:!!__wl.held, set:localStorage.getItem('kystfiske_wake')};
          await __wl.held.release(); const n = __wl.req; document.dispatchEvent(new Event('visibilitychange')); await new Promise(r => setTimeout(r, 100));
          return {...a, again:__wl.req - n, heldAfter:!!__wl.held}; })()""")
        print(ok(r3['held'] and r3['set'] == '1' and r3['again'] == 1 and r3['heldAfter']), '«Alltid på» asks again, and the page shown after the browser let go asks once more', r3)
        # the kontroll 01.12.2026: three asks before the first answer hold one lock, and «Som telefonen» while one is asked for lets it go
        r4 = await pg.evaluate("""(async () => { await (__wl.held && __wl.held.release()); WAKE.lock = null; __wl.delay = 150; const n = __wl.req, r0 = __wl.rel;
          wakeGet(); wakeGet(); document.dispatchEvent(new Event('visibilitychange')); await new Promise(r => setTimeout(r, 300));
          const one = {asked:__wl.req - n, held:!!__wl.held};
          await __wl.held.release(); WAKE.lock = null; const m = __wl.req; wakeGet(); wakeSet(false); await new Promise(r => setTimeout(r, 300));
          return {...one, asked2:__wl.req - m, heldOff:!!__wl.held, lock:!!WAKE.lock}; })()""")
        print(ok(r4['asked'] == 1 and r4['held'] and not r4['heldOff'] and not r4['lock']), 'one lock for asks made at once, and none left when turned off while it was asked for', r4)
        print(ok(not errs), 'no page errors', errs[:3])
        await br.close()
asyncio.run(main())
