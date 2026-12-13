"""Esc on a keyboard (Discord 10.12.2026: «Hadde vært en QOL å kunne lukke kart/navigasjons-visningen med for eksempel ESC»): one press
closes the topmost layer and only it, and last the chart plotter goes back to 3D as «Lukk» does. Before, Esc did nothing in the plotter,
and the phone, the book and the dock each had a listener of their own, so one press could close two layers."""
from _env import boot
import asyncio, json
from playwright.async_api import async_playwright


def check(c, what, data=None):
    print(('OK   ' if c else 'FEIL ') + what + ('' if c or data is None else '  ' + json.dumps(data, ensure_ascii=False)[:400]), flush=True)


ST = "JSON.stringify({plot:document.body.classList.contains('vplot'), v3d:document.body.classList.contains('v3d'), set:!$('plotSet').hidden, phone:PHONE.isOpen(), dock:!!DOCK.page, srch:!!(SRCH.el && !SRCH.el.hidden)})"


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        pg = await b.new_page(viewport={'width': 1280, 'height': 800})
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg)
        st = lambda: pg.evaluate(ST)
        async def esc():
            await pg.keyboard.press('Escape'); await pg.wait_for_timeout(250); return json.loads(await st())
        await pg.evaluate("(() => { S.tut = 0; S.boat.status = 'port'; openPlotter(); })()"); await pg.wait_for_timeout(300)
        a = json.loads(await st()); r = await esc()
        check(a['plot'] and not r['plot'] and r['v3d'], 'Esc i kartplotteren går tilbake til 3D, som «Lukk»', [a, r])
        await pg.evaluate("openPlotter(); plotSetOpen(true)"); await pg.wait_for_timeout(300)
        r1 = await esc(); r2 = await esc()
        check(not r1['set'] and r1['plot'] and not r2['plot'], 'med Innstillinger åpne lukker første Esc bare dem, andre Esc kartplotteren', [r1, r2])
        await pg.evaluate("(() => { G3.show(true); DOCK.open('oppdrag'); PHONE.show(true); })()"); await pg.wait_for_timeout(400)
        r1 = await esc(); r2 = await esc()
        check(not r1['phone'] and r1['dock'] and not r2['dock'], 'telefonen over skuffen: første Esc lukker bare telefonen, andre skuffen', [r1, r2])
        await pg.evaluate("(() => { openPlotter(); srchOpen(true); })()"); await pg.wait_for_timeout(300)
        r1 = await esc()
        check(not r1['srch'] and r1['plot'], 'i søkefeltet lukker Esc bare søket, kartet står', r1)
        await pg.evaluate("G3.show(true)")
        # a dialog over the drawer: Esc closes nothing under it; the card over the little chart is closed alone (the independent check 12.12.2026)
        await pg.evaluate("(() => { G3.show(true); DOCK.open('oppdrag'); PHONE.show(true); $('modal').hidden = false; })()"); await pg.wait_for_timeout(300)
        r1 = await esc(); await pg.evaluate("(() => { $('modal').hidden = true; PHONE.show(false); DOCK.close(); })()")
        check(r1['phone'] and r1['dock'], 'med en dialog åpen lukker Esc ikke telefonen eller skuffen under den', r1)
        await pg.evaluate("(() => { window.__hm = S.settings.hudMin; S.settings.hudMin = true; PHONE.show(true); hudCardOpen(true); })()"); await pg.wait_for_timeout(200)
        c0 = await pg.evaluate("hudCard"); r1 = await esc(); card = await pg.evaluate("hudCard"); await pg.evaluate("(() => { hudCardOpen(false); PHONE.show(false); S.settings.hudMin = window.__hm; renderHud(); })()")
        check(c0 and r1['phone'] and not card, 'kortet over det lille kartet lukkes alene, telefonen står', {'open': c0, 'phone': r1['phone'], 'card': card})
        check(not errs, 'ingen sidefeil', errs[:3])
        await b.close()

asyncio.run(main())
