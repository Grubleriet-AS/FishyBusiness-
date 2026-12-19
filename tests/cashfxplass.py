"""The green amount a landing note pays (ui/02-format-state.js cashFx) rises from the cash the player sees, and stays on the screen
(tilbakemelding #1326: on a wide window it stood half outside the left edge). The header's #cash it was placed by is hidden
(styles.css header{display:none}), so its box is 0,0 and the amount was centred on the screen's left edge. Here, in a wide window and
in both formats, the amount must lie wholly inside the window and under the cash in the HUD."""
from _env import boot
import asyncio, json
from playwright.async_api import async_playwright
ok = lambda c: 'OK  ' if c else 'FEIL'
SIZES = [(1920, 911), (1280, 800), (800, 1280)]
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--disable-gpu-compositing'])
        errs = []
        for w, h in SIZES:
            pg = await b.new_page(viewport={'width': w, 'height': h})
            pg.on('pageerror', lambda e: errs.append(str(e)))
            await boot(pg)
            r = await pg.evaluate("""(async () => {
              CASHFX.force = true; SND.cash = () => {}; SND.coin = () => {};
              renderClock(); await new Promise(r => setTimeout(r, 200));
              S.cash += 1234567; cashFx(1234567);
              const f = document.querySelector('.cashfx'); if (!f) return null;
              // the box as it is laid out, without the animation's scale and lift
              f.style.animation = 'none'; const a = f.getBoundingClientRect();
              const c = [...document.querySelectorAll('#hud .hc, #hud .hd b')].find(x => x.getClientRects().length);
              const cb = c ? c.getBoundingClientRect() : null;
              return {W:innerWidth, H:innerHeight, l:Math.round(a.left), r:Math.round(a.right), t:Math.round(a.top), b:Math.round(a.bottom),
                cash:cb ? {l:Math.round(cb.left), r:Math.round(cb.right), b:Math.round(cb.bottom)} : null}; })()""")
            print(w, h, json.dumps(r))
            inside = r and r['l'] >= 0 and r['r'] <= r['W'] and r['t'] >= 0 and r['b'] <= r['H']
            print(ok(inside), '%dx%d: the green amount is wholly inside the window' % (w, h), r and (r['l'], r['r'], r['W']))
            near = r and r['cash'] and r['t'] >= r['cash']['b'] - 4 and r['t'] <= r['cash']['b'] + 40 and r['r'] >= r['cash']['l'] - 40 and r['l'] <= r['cash']['r'] + 40
            print(ok(near), '%dx%d: it rises from under the cash in the HUD' % (w, h), r and r['cash'])
            await pg.close()
        print('errors:', errs[:3]); await b.close()
asyncio.run(main())
