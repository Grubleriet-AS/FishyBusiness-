"""The start's time with the page away (ui/11-boot.js BOOTW; klynge:fa51a4c9, 07.12.2026): «Treg oppstart» counts from the navigation to
the game built, less the time at the sign-in gate and in the background. Two kinds of time away were counted as the start's own:
  1. the background before the game's script ran (the page is 6 MB: a phone put away while it came in). The error trap, the first
     script on the page, saw the screen hidden and shown (errtrap.js T.spor), the boot did not: one start had 941 s with hid_s 0;
  2. a page frozen or a device asleep while «on the screen» (no visibilitychange): the start's own 5 s timer stood still.
Here both are made: the screen hidden for 35 s while the page loads (the init script hides it, as the browser would, once the error
trap listens, and holds the page there), and the main thread stopped for 35 s in «kart og data» while the first map file is held (the
timer cannot run, as in a freeze). The start must then be under 30 s, with the 35 s in hid_s and the stop in frz_s.
KYST_LITE=1 python3 tests/bootborte.py. Prints OK or FEIL."""
from _env import GAME, boot
import asyncio, json
from playwright.async_api import async_playwright

bad = []
def check(c, msg, d=None):
    print(('OK   ' if c else 'FEIL ') + msg, '' if c else json.dumps(d, ensure_ascii=False, default=str)[:500])
    if not c: bad.append(msg)

AWAY_S = 35
# the screen hidden: the first visibilitychange listener on the document is the error trap's (errtrap.js, the first script); once it
# listens, the page is hidden, waits AWAY_S seconds (the parser stands still, as a page in the background does) and is shown again
INIT = """(() => {
  let H = false, done = false;
  Object.defineProperty(document, 'hidden', {configurable:true, get:() => H});
  Object.defineProperty(document, 'visibilityState', {configurable:true, get:() => H ? 'hidden' : 'visible'});
  const add = document.addEventListener;
  document.addEventListener = function(t, f, o){
    const r = add.call(this, t, f, o);
    if (t === 'visibilitychange' && !done){ done = true;
      H = true; document.dispatchEvent(new Event('visibilitychange'));
      const t0 = performance.now(); while (performance.now() - t0 < %d);
      H = false; document.dispatchEvent(new Event('visibilitychange')); }
    return r;
  };
})()""" % (AWAY_S * 1000)
STOP = "(() => { const t0 = performance.now(); while (performance.now() - t0 < %d); return typeof BOOTW !== 'undefined' && !BOOTW.done; })()" % (AWAY_S * 1000)


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch()
        pg = await br.new_page(viewport={'width': 1280, 'height': 800}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.add_init_script(INIT)
        held = {}
        async def hold(route):
            if held: return await route.continue_()
            held['url'] = route.request.url
            held['in_boot'] = await pg.evaluate(STOP)
            await asyncio.sleep(1)   # (the start's timer runs once before the file comes, as after a freeze)
            await route.continue_()
        await pg.route('**/map/**', hold)
        await boot(pg)
        r = await pg.evaluate("BOOTW.res")
        print('res', json.dumps(r, ensure_ascii=False), 'held', json.dumps(held))
        check(held.get('in_boot') is True, 'the main thread stood still in «kart og data» (the first map file held)', held)
        check(r and r.get('hid_s', 0) >= AWAY_S - 2, 'the background before the game\'s script is in hid_s', r)
        check(r and r.get('frz_s', 0) >= AWAY_S - 10, 'the stop while on the screen is in frz_s', r)
        check(r and 0 < r.get('s', 999) < 30, 'the start is under 30 s without the time away (no «Treg oppstart»)', r)
        check(errs == [], 'sidefeil []', errs)
        await br.close()
    print('FEIL' if bad else 'OK alt', len(bad))

asyncio.run(main())
