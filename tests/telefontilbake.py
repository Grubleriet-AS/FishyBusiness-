"""The phone's back and home (Magnus 08.12.2026): ‹ goes one step back, first up within the app (the page's own way up, data-up), then to
the app a link came from, and last to the home screen; the home button is a house of the same size as ‹ and ✕ and always goes home.
Taps the real buttons in the phone's bottom line. Prints OK or FEIL per check, and a screenshot of the line in both formats."""
from _env import boot
import asyncio, os
from playwright.async_api import async_playwright

OUT = 'telefontilbake'   # (_env chdirs to tests/out)


def check(ok, what, extra=''):
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + str(extra)) if extra else ''))


STATE = "(() => ({app:PHONE.app, sp:!!document.querySelector('#phView .gd-back'), sub:(document.querySelector('#phView .ph-appv') || {dataset:{}}).dataset.sub || '', open:PHONE.isOpen()}))()"


async def tap(pg, sel):
    await pg.evaluate("(s => document.querySelector(s).click())", sel); await pg.wait_for_timeout(250)


async def species(pg):
    # Fiskeguiden on its list of species (setup: a species left open by an earlier step would skip the list), then the first species
    await pg.evaluate("GUIDE.st.sp = null"); await tap(pg, '#phView [data-pa=open][data-a=guide]'); await tap(pg, '#phView [data-pa=gdSp]')


async def run(b, w, h, tag, full):
    pg = await b.new_page(viewport={'width': w, 'height': h}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    await boot(pg); await pg.evaluate("S.boat.status = 'port'; renderActs()")
    await pg.evaluate("PHONE.show(true)"); await pg.wait_for_timeout(600)
    back, home = '#phone .ph-nav [data-pa=back]', '#phone .ph-nav [data-pa=home]'
    # the home button: as large as the others, and something to see (not a 5 px line)
    sz = await pg.evaluate("[...document.querySelectorAll('#phone .ph-nav button')].map(e => { const r = e.getBoundingClientRect(); return [Math.round(r.width), Math.round(r.height)]; })")
    check(len(sz) == 3 and sz[1][1] >= sz[0][1] and sz[1][0] >= sz[0][0] * 0.9, tag + ': hjem-knappen er like stor som ‹ og ✕', sz)
    await pg.locator('#phone .ph-nav').screenshot(path=os.path.join(OUT, tag + '-linja.png'))
    if full:
        # up within the app: Fiskeguiden › a species › back gives the list, not the home screen
        await species(pg)
        s0 = await pg.evaluate(STATE)
        await tap(pg, back); s1 = await pg.evaluate(STATE)
        check(s0['app'] == 'guide' and s0['sp'] and s1['app'] == 'guide' and not s1['sp'], tag + ': ‹ fra en art går til artslista i Fiskeguiden', [s0, s1])
        await tap(pg, back); s2 = await pg.evaluate(STATE)
        check(s2['app'] == 'home' and s2['open'], tag + ': ‹ fra artslista går til hjemskjermen', s2)
        # up within the Net: the shop and Kystmegleren go to the Net's front page, and from there home
        await tap(pg, '#phView [data-pa=open][data-a=nett]'); await tap(pg, '#phView [data-pa=sub][data-s=shop]'); n0 = await pg.evaluate(STATE)
        await tap(pg, back); n1 = await pg.evaluate(STATE)
        await tap(pg, '#phView [data-pa=sub][data-s=megler]'); n2 = await pg.evaluate(STATE)
        await tap(pg, back); n3 = await pg.evaluate(STATE)
        await tap(pg, back); n4 = await pg.evaluate(STATE)
        check([n0['sub'], n1['sub'], n2['sub'], n3['sub'], n4['app']] == ['shop', 'home', 'megler', 'home', 'home'] and n1['app'] == n3['app'] == 'nett',
              tag + ': ‹ fra butikken og Kystmegleren går til Nettets forside, så hjem', [n0['sub'], n1, n2['sub'], n3, n4['app']])
        # to the app a link came from: Fiskeguiden › a species › Regler, back to the species, the list, home
        await species(pg)
        await tap(pg, '#phView [data-pa=open][data-a=regler]'); r0 = await pg.evaluate(STATE)
        await tap(pg, back); r1 = await pg.evaluate(STATE)
        await tap(pg, back); r2 = await pg.evaluate(STATE)
        await tap(pg, back); r3 = await pg.evaluate(STATE)
        check(r0['app'] == 'regler' and r1['app'] == 'guide' and r1['sp'] and r2['app'] == 'guide' and not r2['sp'] and r3['app'] == 'home',
              tag + ': ‹ fra Regler går tilbake til arten, så lista, så hjem', [r0['app'], r1, r2, r3['app']])
        # home clears the way back: Fiskeguiden › a species › Regler › home › Vær › back is the home screen, not Regler
        await species(pg); await tap(pg, '#phView [data-pa=open][data-a=regler]')
        await tap(pg, home); h0 = await pg.evaluate(STATE)
        await tap(pg, '#phView [data-pa=open][data-a=vaer]'); await tap(pg, back); h1 = await pg.evaluate(STATE)
        check(h0['app'] == 'home' and h1['app'] == 'home' and h1['open'], tag + ': hjem tømmer veien tilbake', [h0['app'], h1['app']])
        # a phone closed and opened again starts without a way back
        await species(pg); await tap(pg, '#phView [data-pa=open][data-a=regler]')
        await pg.evaluate("PHONE.show(false)"); await pg.wait_for_timeout(400); await pg.evaluate("PHONE.show(true, 'vaer')"); await pg.wait_for_timeout(400)
        await tap(pg, back); c1 = await pg.evaluate(STATE)
        check(c1['app'] == 'home', tag + ': en telefon som lukkes og åpnes igjen, har ingen gammel vei tilbake', c1['app'])
    check(not errs, tag + ': sidefeil', errs)
    await pg.close()


async def main():
    os.makedirs(OUT, exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        await run(b, 1280, 800, 'liggende', True)
        await run(b, 800, 1280, 'staaende', False)
        await run(b, 390, 844, 'telefon', False)
        await b.close()

asyncio.run(main())
