"""«?» i hver meny (steg 244, ui/07e-hjelpknapp.js, sak #629): every phone app and drawer page has a «?» in its head, 48 × 48 px. With a
handbook page that names the menu (src/handbok/, «flater») it opens the page: the phone's in Håndboka with ‹ back to the app, the
drawer's in the drawer with «Tilbake» back to the page (Magnus 14.12.2026). Without one it is grey, and a tap says so and is counted
apart (hjelp_mangler {s}) from a tap that opens a page (hjelp {s, a}). Håndboka has no «?» of its own. The test gives the page
«spilltid» the menu «vaer» in the fetched pages, so the phone has an app with a page; the drawer's «Redskap» has one in the files.
Prints OK or FEIL per check, and screenshots in both formats."""
from _env import boot
import asyncio, json, os
from playwright.async_api import async_playwright

OUT = 'hjelpknapptest'   # (_env chdirs to tests/out)


def check(ok, what, extra=''):
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + str(extra)) if extra else ''))


async def tap(pg, sel):
    await pg.evaluate("(s => document.querySelector(s).click())", sel); await pg.wait_for_timeout(300)


SIZE = "(s => { const e = document.querySelector(s); if (!e || e.hidden) return null; const r = e.getBoundingClientRect(); return [Math.round(r.width), Math.round(r.height)]; })"
EV = "(k => window.__ev.filter(e => e[0] === k))"


async def run(b, w, h, tag, full):
    pg = await b.new_page(viewport={'width': w, 'height': h}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    await boot(pg)
    # the funnel: every event the game sends, kept here (cloudEv sends nothing without a cloud session in a test)
    await pg.evaluate("window.__ev = []; cloudEv = (k, d) => window.__ev.push([k, d]); S.boat.status = 'port'; renderActs()")
    await pg.evaluate("PHONE.show(true)"); await pg.wait_for_timeout(500)
    await tap(pg, '#phView [data-pa=open][data-a=vaer]')
    await pg.wait_for_function("OPPSLAG.klar()", timeout=10000); await pg.wait_for_timeout(200)
    q = '#phView .ph-top .hj-q'
    sz = await pg.evaluate(SIZE, q)
    check(sz is not None and sz[0] >= 48 and sz[1] >= 48, tag + ': Vær har en «?» i tittellinja, minst 48 × 48 px', sz)
    top = await pg.evaluate("Math.round(document.querySelector('#phView .ph-top').getBoundingClientRect().height)")
    check(top <= 64, tag + ': tittellinja er ikke blitt høyere av «?»', top)
    check(await pg.evaluate("!document.querySelector('" + q + "').classList.contains('mangler')"), tag + ': Vær har en side, så «?» er ikke grå (oppdatert da sidene kom)')
    await pg.locator('#phView .ph-top').screenshot(path=os.path.join(OUT, tag + '-tittel-aktiv.png'))
    await tap(pg, q)
    st = await pg.evaluate("({app:PHONE.app, side:!!document.querySelector('#phView #hbs-vaeret-og-bolgene')})")
    check(st['app'] == 'handbok' and st['side'], tag + ': «?» åpner siden i Håndboka', st)
    check(await pg.evaluate(EV, 'hjelp') == [['hjelp', {'s': 'vaer', 'a': 'vaeret-og-bolgene'}]], tag + ': trykket går til trakten som hjelp {s, a}', await pg.evaluate(EV, 'hjelp'))
    check(await pg.evaluate("!document.querySelector('#phView .ph-top .hj-q')"), tag + ': Håndboka har ingen «?» selv')
    if full: await pg.screenshot(path=os.path.join(OUT, tag + '-side.png'))
    await tap(pg, '#phone .ph-nav [data-pa=back]')
    check(await pg.evaluate("PHONE.app") == 'vaer', tag + ': ‹ går tilbake til Vær')
    # an app without a page: a grey «?» that says so, and a tap of its own in the funnel (Post: Kvote got its page in OV2b, 14.12.2026)
    await tap(pg, '#phone .ph-nav [data-pa=home]'); await tap(pg, '#phView [data-pa=open][data-a=post]')
    g = await pg.evaluate("(e => e && {grey:e.classList.contains('mangler'), label:e.getAttribute('aria-label')})(document.querySelector('" + q + "'))")
    check(g is not None and g['grey'] and 'ingen side' in g['label'], tag + ': Post, uten side, har en grå «?»', g)
    await pg.locator('#phView .ph-top').screenshot(path=os.path.join(OUT, tag + '-tittel-graa.png'))
    await tap(pg, q)
    st = await pg.evaluate("({app:PHONE.app, toast:(document.getElementById('toast') || {}).innerText || ''})")
    check(st['app'] == 'post' and 'ingen side' in st['toast'], tag + ': en grå «?» blir i appen og sier at siden ikke finnes ennå', st)
    check(await pg.evaluate(EV, 'hjelp_mangler') == [['hjelp_mangler', {'s': 'post'}]] and len(await pg.evaluate(EV, 'hjelp')) == 1,
          tag + ': det grå trykket telles for seg som hjelp_mangler {s}', await pg.evaluate(EV, 'hjelp_mangler'))
    await pg.evaluate("PHONE.show(false)"); await pg.wait_for_timeout(300)
    # the drawer: «Redskap» has a page (src/handbok/line-staatid.json), shown in the drawer, «Tilbake» to the page
    await pg.evaluate("DOCK.open('redskap')"); await pg.wait_for_timeout(400)
    dsz = await pg.evaluate(SIZE, '#drawerHelp')
    check(dsz is not None and dsz[0] >= 48 and dsz[1] >= 48, tag + ': skuffen «Redskap» har en «?», minst 48 × 48 px', dsz)
    check(await pg.evaluate("!document.querySelector('#drawerHelp').classList.contains('mangler')"), tag + ': skuffens «?» er ikke grå når siden finnes')
    await tap(pg, '#drawerHelp')
    check(await pg.evaluate("!!document.querySelector('#drawerBody #hbs-line-staatid') && !document.querySelector('#drawer').hidden"), tag + ': «?» viser siden i skuffen')
    last = (await pg.evaluate(EV, 'hjelp'))[-1:]
    check(last == [['hjelp', {'s': 'redskap', 'a': 'line-staatid'}]], tag + ': skuffens «?» går til trakten', last)
    await pg.screenshot(path=os.path.join(OUT, tag + '-skuff-side.png'))
    await tap(pg, '#drawerBody [data-hjback]')
    check(await pg.evaluate("!document.querySelector('#drawerBody #hbs-line-staatid') && document.querySelector('#drawerBody').innerText.length > 20"), tag + ': «Tilbake» viser siden igjen')
    # closing the drawer on the page and opening the menu again: the menu, not the page
    await tap(pg, '#drawerHelp'); await pg.evaluate("DOCK.close(); DOCK.open('redskap')"); await pg.wait_for_timeout(400)
    check(await pg.evaluate("!document.querySelector('#drawerBody #hbs-line-staatid')"), tag + ': skuffen åpnet igjen viser menyen, ikke siden')
    if full:
        # the same «?» a second time closes the page again; «Se også» in the drawer's page opens that page in the handbook
        await tap(pg, '#drawerHelp'); await tap(pg, '#drawerHelp')
        check(await pg.evaluate("!document.querySelector('#drawerBody #hbs-line-staatid')"), tag + ': samme «?» lukker siden i skuffen')
        await tap(pg, '#drawerHelp')
        se = await pg.evaluate("(document.querySelector('#drawerBody [data-pa=hbside]') || {dataset:{}}).dataset.id || null")
        if se:
            await tap(pg, '#drawerBody [data-pa=hbside]')
            st = await pg.evaluate("(id => ({open:PHONE.isOpen(), app:PHONE.app, side:!!document.querySelector('#phView #hbs-' + id)}))", se)
            check(st['open'] and st['app'] == 'handbok' and st['side'], tag + ': «Se også» i skuffens side åpner ' + se + ' i Håndboka', st)
            await pg.evaluate("PHONE.show(false)"); await pg.wait_for_timeout(300)
    # Om bord's tabs each count as the page they were: «Redskap» has a page and «Last» its own (OV2b, 14.12.2026), so the «?» follows the tab
    await pg.evaluate("DOCK.open('last')"); await pg.wait_for_timeout(400)
    g = await pg.evaluate("(e => ({hjs:e.dataset.hjs, grey:e.classList.contains('mangler'), page:!!document.querySelector('#drawerBody #hbs-line-staatid')}))(document.getElementById('drawerHelp'))")
    check(g == {'hjs': 'last', 'grey': False, 'page': False}, tag + ': på fanen «Last» i Om bord gjelder «?» fanen, som har sin egen side', g)
    await tap(pg, '#drawerHelp')
    check(await pg.evaluate("!!document.querySelector('#drawerBody #hbs-lasterommet-fullt')"), tag + ': «?» på fanen «Last» viser siden om lasterommet')
    await tap(pg, '#drawerHelp')
    # a drawer page without a page: grey, stays on the page, counted apart
    # (OV3, 14.12.2026: «Agn og egning» got its page, agn-og-egning; OV6, 15.12.2026: the bank got skatten, so the paint shop is the one now)
    await pg.evaluate("DOCK.open('maler')"); await pg.wait_for_timeout(400)
    g = await pg.evaluate("(e => ({shown:!e.hidden, grey:e.classList.contains('mangler')}))(document.getElementById('drawerHelp'))")
    check(g['shown'] and g['grey'], tag + ': «Malerverksted», uten side, har en grå «?»', g)
    body = await pg.evaluate("document.querySelector('#drawerBody').innerHTML.length")
    await tap(pg, '#drawerHelp')
    check(await pg.evaluate("document.querySelector('#drawerBody').innerHTML.length") == body and (await pg.evaluate(EV, 'hjelp_mangler'))[-1:] == [['hjelp_mangler', {'s': 'maler'}]],
          tag + ': skuffens grå «?» viser ingen side og telles som hjelp_mangler', (await pg.evaluate(EV, 'hjelp_mangler'))[-1:])
    if full: await pg.locator('#drawer .dr-head').screenshot(path=os.path.join(OUT, tag + '-skuff-graa.png'))
    check(errs == [], tag + ': sidefeil', errs)
    await pg.close()


async def offline(b):
    # the pages do not come: the «?» is not grey (it is not known), a tap says the handbook did not come and is no «hjelp_mangler»,
    # and the pages are not asked for again on every redraw
    pg = await b.new_page(viewport={'width': 800, 'height': 1280}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    n = {'hent': 0}
    async def nei(route):
        n['hent'] += 1; await route.abort()
    await pg.route('**/handbok.json*', nei)
    await boot(pg)
    await pg.evaluate("window.__ev = []; cloudEv = (k, d) => window.__ev.push([k, d]); cloudErr = () => {}; S.boat.status = 'port'; renderActs()")
    await pg.evaluate("DOCK.open('redskap')"); await pg.wait_for_timeout(3000)
    g = await pg.evaluate("(e => ({shown:!e.hidden, grey:e.classList.contains('mangler')}))(document.getElementById('drawerHelp'))")
    check(g == {'shown': True, 'grey': False} and n['hent'] == 1, 'uten nett: «?» er ikke grå, og sidene er bedt om én gang på tre sekunder', [g, n['hent']])
    await tap(pg, '#drawerHelp'); await pg.wait_for_timeout(300)
    st = await pg.evaluate("({toast:(document.getElementById('toast') || {}).innerText || '', ev:window.__ev.filter(e => e[0].startsWith('hjelp'))})")
    check('kom ikke fram' in st['toast'] and st['ev'] == [] and n['hent'] == 2, 'uten nett: trykket ber om sidene igjen, sier at Håndboka ikke kom fram, og telles ikke', [st, n['hent']])
    check(errs == [], 'uten nett: sidefeil', errs)
    await pg.close()


async def sent(b):
    # the pages come slowly: a tap on the «?» and then home before they come opens nothing behind the player's back
    pg = await b.new_page(viewport={'width': 800, 'height': 1280}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    async def treg(route):
        await asyncio.sleep(2.5); r = await route.fetch(); await route.fulfill(response=r)
    await pg.route('**/handbok.json*', treg)
    await boot(pg)
    await pg.evaluate("window.__ev = []; cloudEv = (k, d) => window.__ev.push([k, d]); S.boat.status = 'port'; renderActs(); PHONE.show(true)"); await pg.wait_for_timeout(300)
    await tap(pg, '#phView [data-pa=open][data-a=vaer]'); await tap(pg, '#phView .ph-top .hj-q'); await tap(pg, '#phone .ph-nav [data-pa=home]')
    await pg.wait_for_function("OPPSLAG.klar()", timeout=10000); await pg.wait_for_timeout(300)
    st = await pg.evaluate("({app:PHONE.app, ev:window.__ev.filter(e => e[0].startsWith('hjelp'))})")
    check(st == {'app': 'home', 'ev': []}, 'sidene kom sent: et trykk før spilleren gikk hjem, åpner ingenting', st)
    check(errs == [], 'sent: sidefeil', errs)
    await pg.close()


async def main():
    os.makedirs(OUT, exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch()
        await run(b, 800, 1280, 'staaende', True)
        await run(b, 1280, 800, 'liggende', True)
        await run(b, 390, 844, 'telefon', False)
        await offline(b)
        await sent(b)
        await b.close()

asyncio.run(main())
