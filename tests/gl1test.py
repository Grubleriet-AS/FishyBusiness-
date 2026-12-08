"""The fall back to WebGL 1 and «Prøv full grafikk igjen» (07.12.2026; view3d/18-setup.js gl1Mark, gl1Want2, LEARNED; G3.learned,
G3.unlearn; the card in Innstillinger -> Grafikk). Before, any failed start on WebGL 2 kept the device on WebGL 1 for good (dsb_gl1 'a'),
and WebGL 1 has no FFT sea. In a real browser: (1) the old marker 'a' starts on WebGL 2; (2) a device held on WebGL 1 ('b') with a lower
sea shows the card's line, the button forgets the markers and the page starts again on WebGL 2 with the player's own settings kept;
(3) a strike ('b:1') with this session's fall back starts on WebGL 1, and a new session on WebGL 2, which takes the strike away.
The decision itself is tests/unit/webgl1.test.mjs. Pictures: gl1_kort_staaende.png, gl1_kort_liggende.png. Prints OK or FEIL."""
import asyncio, json, os
from playwright.async_api import async_playwright
from _env import boot, GAME3D_MIN, OUT

URL = GAME3D_MIN


def check(ok, what, extra=''):
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + str(extra)) if extra else ''))


def seed(ls, ss=None):
    # once per tab: the reload after the button must not put the markers back
    return ("(() => { if (sessionStorage.getItem('t_seeded')) return; sessionStorage.setItem('t_seeded', '1'); const L = %s, S = %s;"
            " for (const k in L) localStorage.setItem(k, L[k]); for (const k in S) sessionStorage.setItem(k, S[k]); })()") % (json.dumps(ls), json.dumps(ss or {}))


async def start3d(pg):
    await pg.evaluate("() => { if (!G3.isActive()) G3.show(true); }")
    await pg.wait_for_function("G3.isActive()", timeout=180000)
    await pg.wait_for_timeout(2000)


async def after_reload(pg):
    await pg.wait_for_function("typeof G3 !== 'undefined' && typeof S !== 'undefined' && !!S", timeout=120000)
    if await pg.locator('#obGo').is_visible():
        await pg.click('#obGo')
    await start3d(pg)


STATE = "({gl2:G3._debug.gl2, fft:G3._debug.fft.why, sea:G3._debug.seaLvl, down:G3.learned ? G3.learned().down : null, gl1:localStorage.getItem('dsb_gl1'), dsbSea:localStorage.getItem('dsb_sea'), gfx:localStorage.getItem('kystfiske_gfx'), fail:G3.failWhy})"


async def settle(pg, secs=400):
    """Through the reloads a failed start makes (the shaders are made while the first screen shows, so a reload can come at any point)
    until 3D runs or has failed; then the state."""
    t0 = asyncio.get_event_loop().time()
    while asyncio.get_event_loop().time() - t0 < secs:
        await pg.wait_for_timeout(2000)
        try:
            if await pg.locator('#obGo').is_visible():
                await pg.click('#obGo'); continue
            r = await pg.evaluate("(() => { if (typeof G3 === 'undefined' || typeof S === 'undefined' || !S) return null; if (G3.failWhy) return 'fail'; if (!G3.isActive()){ G3.show(true); return null; } return 'on'; })()")
        except Exception:
            continue   # (the page is loading again)
        if r:
            await pg.wait_for_timeout(2000)
            return await pg.evaluate(STATE)
    return None


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        errs = []

        # (1) the marker from before the change
        pg = await (await b.new_context(viewport={'width': 960, 'height': 640})).new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.add_init_script(seed({'dsb_gl1': 'a'}))
        await boot(pg, URL); await start3d(pg)
        st = await pg.evaluate(STATE)
        check(st['gl2'] and st['fft'] != 'WebGL 1' and not st['down'], 'et merke «a» fra før 07.12.2026 starter på WebGL 2 med FFT-sjøen', st)
        await pg.context.close()

        # (1b) the shaders really fail on WebGL 2 (every link reads as failed there, WebGL 1 untouched): the catch path writes a strike and
        # this session's fall back and loads the page again on WebGL 1; the button soon after (inside the ten minutes of the reload guard)
        # tries WebGL 2, which fails again: held, and the page loads again by itself on WebGL 1, not a dead 3D view
        pg = await (await b.new_context(viewport={'width': 960, 'height': 640})).new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.add_init_script("(() => { if (typeof WebGL2RenderingContext === 'undefined') return; const P = WebGL2RenderingContext.prototype, g = P.getProgramParameter;"
                                 " P.getProgramParameter = function (p, n){ return n === this.LINK_STATUS ? false : g.call(this, p, n); }; })()")
        await pg.goto(URL)
        st = await settle(pg)
        ses = await pg.evaluate("sessionStorage.getItem('dsb_gl1_s')")
        check(st and not st['gl2'] and st['gl1'] == 'b:1' and ses == '1' and st['down'] and not st['fail'], 'shaderne feiler på WebGL 2: et prikk, økta på WebGL 1, og 3D går', [st, ses])
        await pg.evaluate("(() => { PHONE.open('innst'); PHONE.dact('innst', 'sub', {s:'grafikk'}); PHONE.render(); })()")
        async with pg.expect_navigation(timeout=60000):
            await pg.click('[data-pa=gfxRelearn]')
        # (WebGL 2 fails on the next start, and the page loads once more by itself)
        st = await settle(pg)
        # (the button forgot the strike, so the failure after it is a first strike again, with this session's fall back)
        check(st and not st['gl2'] and st['gl1'] == 'b:1' and not st['fail'], 'knappen like etter: WebGL 2 feiler igjen, og siden går tilbake til WebGL 1 av seg selv, ikke til et dødt 3D-bilde', st)
        await pg.context.close()

        # (2) held on WebGL 1 with a lower sea: the card, the button, and the start after it
        pg = await (await b.new_context(viewport={'width': 800, 'height': 1280})).new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.add_init_script(seed({'dsb_gl1': 'b', 'dsb_sea': '1', 'dsb_sea_re': 'r2:no', 'kystfiske_gfx': json.dumps({'res': 0.8, 'fps': 0, 'dist': 1, 'shadow': True, 'off': {}})}))
        await boot(pg, URL); await start3d(pg)
        st = await pg.evaluate(STATE)
        check(not st['gl2'] and st['fft'] == 'WebGL 1' and st['sea'] == 1 and st['down'], 'holdt på WebGL 1 og sjønivå 1: G3.learned().down', st)
        await pg.evaluate("(() => { PHONE.open('innst'); PHONE.dact('innst', 'sub', {s:'grafikk'}); PHONE.render(); const b = document.querySelector('[data-pa=gfxRelearn]'); b.scrollIntoView({block:'center'}); })()")
        await pg.wait_for_timeout(600)
        card = await pg.evaluate("(() => { const b = document.querySelector('[data-pa=gfxRelearn]'), c = b && b.closest('.ph-card'); return c ? {text:c.innerText, primary:b.classList.contains('p'), w:b.getBoundingClientRect().width, h:b.getBoundingClientRect().height} : null; })()")
        check(card and 'enklere grafikk etter en feil' in card['text'] and 'flatt' in card['text'] and card['primary'], 'kortet sier når knappen brukes og at enheten bruker enklere grafikk nå', card and card['text'][:120])
        # (36 px, as every button in the settings (.ph-btn): under the 48 px of the UX template, the same as its neighbours)
        hn = await pg.evaluate("document.querySelector('[data-pa=gfxApply]').getBoundingClientRect().height")
        check(card and abs(card['h'] - hn) < 3, 'knappen er like stor som de andre i innstillingene', card and [round(card['w']), round(card['h']), round(hn)])
        await pg.screenshot(path=os.path.join(OUT, 'gl1_kort_staaende.png'))
        await pg.set_viewport_size({'width': 1280, 'height': 800}); await pg.wait_for_timeout(800)
        await pg.evaluate("document.querySelector('[data-pa=gfxRelearn]').scrollIntoView({block:'center'})"); await pg.wait_for_timeout(400)
        await pg.screenshot(path=os.path.join(OUT, 'gl1_kort_liggende.png'))
        async with pg.expect_navigation(timeout=60000):
            await pg.click('[data-pa=gfxRelearn]')
        await after_reload(pg)
        st = await pg.evaluate(STATE)
        gfx = json.loads(st['gfx'] or '{}')
        check(st['gl2'] and st['gl1'] is None and st['dsbSea'] is None and st['sea'] == 0 and not st['down'], 'etter knappen: WebGL 2, full sjø og merkene borte', st)
        check(gfx.get('res') == 0.8, 'spillerens egne innstillinger står (oppløsning 80 %)', gfx)
        await pg.context.close()

        # (3) a strike: WebGL 1 for the rest of the session, WebGL 2 in a new one, which takes the strike away
        pg = await (await b.new_context(viewport={'width': 960, 'height': 640})).new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.add_init_script(seed({'dsb_gl1': 'b:1'}, {'dsb_gl1_s': '1'}))
        await boot(pg, URL); await start3d(pg)
        st = await pg.evaluate(STATE)
        check(not st['gl2'] and st['gl1'] == 'b:1', 'et prikk med fallet i økta: WebGL 1, og prikket står', st)
        async with pg.expect_navigation(timeout=60000):
            await pg.evaluate("() => { sessionStorage.removeItem('dsb_gl1_s'); save(); setTimeout(() => location.reload(), 50); }")
        await after_reload(pg)
        st = await pg.evaluate(STATE)
        check(st['gl2'] and st['gl1'] is None, 'ny økt: WebGL 2, og prikket er borte når shaderne kom gjennom', st)
        await pg.context.close()

        check(not errs, 'ingen sidefeil', errs[:3])
        await b.close()

asyncio.run(main())
