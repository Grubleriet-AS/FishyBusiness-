# A key or a controller before the game is there (klynge:56e4cb4c, 30.12.2026): ui/10z-kontroll.js listens from the moment the page is
# read, but S comes first when the map is in (bootGame, ui/11-boot.js), and a key of the helm pressed on the loading screen gave
# «Cannot read properties of undefined (reading 'settings')». Without 3D. The map packs are held back, every key of the helm is pressed
# and a controller connected while S is still undefined; then the packs are let through. A: no page error while it loads, and the
# keys are left to the page. B: the game starts. C: a key and the controller told of before the start steer as they always have.
# Prints OK or FEIL.
import asyncio
from _env import GAME, boot
from playwright.async_api import async_playwright
from kontrolltest import INIT, LAB
ok = lambda c: 'OK  ' if c else 'FEIL'
CODES = ['KeyW', 'KeyA', 'KeyS', 'KeyD', 'ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight', 'KeyX', 'Space', 'KeyQ', 'KeyE', 'KeyZ', 'KeyC', 'KeyR', 'Comma', 'Period', 'KeyF', 'KeyH']


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); ctx = await b.new_context(viewport={'width': 1280, 'height': 800}); await ctx.add_init_script(INIT)
        pg = await ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e))); let = asyncio.Event()

        async def hold(route): await let.wait(); await route.continue_()
        await pg.route('**/map/**', hold)
        await pg.goto(GAME, wait_until='commit'); await pg.wait_for_function("typeof KTR !== 'undefined' && typeof bootGame === 'function'")
        early = await pg.evaluate("S === undefined")
        for c in CODES: await pg.keyboard.press(c)
        took = await pg.evaluate("c => c.filter(k => !window.dispatchEvent(new KeyboardEvent('keydown', {code:k, cancelable:true})))", CODES)
        await pg.evaluate("__mkpad('DualSense Wireless Controller (STANDARD GAMEPAD Vendor: 054c Product: 0ce6)')"); await pg.wait_for_timeout(200)
        still = await pg.evaluate("S === undefined")
        print(ok(early and still), 'the keys came before the game had its state', [early, still])
        print(ok(not errs and not took), 'A no page error from a key or a controller while the game loads, and no key taken', [errs[:3], len(errs), took])
        n = len(errs); let.set(); await pg.wait_for_function("SIMREADY && S && S.boat", timeout=90000)
        print(ok(True), 'B the game starts')
        await pg.close()

        # C. steering afterwards, on a page started the usual way but with the controller told of first
        pg = await ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.add_init_script("document.addEventListener('DOMContentLoaded', () => __mkpad('DualSense Wireless Controller (STANDARD GAMEPAD Vendor: 054c Product: 0ce6)'))")
        await boot(pg); await pg.wait_for_function("SIMREADY && S.boat.status === 'port'", timeout=60000)
        await pg.evaluate(LAB, 'kyst15'); await pg.wait_for_function("!glbWaits('kyst15') && $('loader').classList.contains('gone')", timeout=30000)
        await pg.evaluate("HUI.tick()"); await pg.wait_for_timeout(300)
        r = await pg.evaluate("[HUI.live(), S.helm.thr, !!KTR.pad]"); await pg.keyboard.press('w'); t = await pg.evaluate("S.helm.thr")
        print(ok(r == [True, 0, True] and t > 0), 'C W is a step ahead, and the controller from before the start is taken', [r, t])
        print('sidefeil:', errs[n:]); await b.close()


if __name__ == "__main__": asyncio.run(main())
