"""The item card (M1 in docs/planer/butikker-og-sponsorer.md): every thing sold for the game's kroner at the tackle shop and the plant is
one card with a picture, one line in numbers, the price, what is aboard and the buttons; the long texts are in the Håndboka, opened by
«Mer»; a purchase confirms in the button itself and falls back after a few seconds; nothing says the prices are provisional. Pictures of
the shop, the electronics, the ice and the bait in both formats. Prints OK or FEIL per check."""
from _env import boot
import asyncio, json
from playwright.async_api import async_playwright


def check(ok, what, extra=''):
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + str(extra)) if extra else ''))


CARDS = """(() => { const cs = [...document.querySelectorAll('#drawerBody .ph-card.ic')];
  return cs.map(c => ({k:c.dataset.ic, pic:!!c.querySelector('.ic-pic svg, .ic-pic .ic-img'), img:!!c.querySelector('.ic-pic .ic-img'), name:(c.querySelector('h4') || {}).textContent || '', fx:(c.querySelector('.ic-fx') || {}).textContent || '',
    price:(c.querySelector('.ic-pr b') || {}).textContent || '', more:!!c.querySelector('.ic-more'), btns:c.querySelectorAll('.ic-btns .ph-btn').length, have:(c.querySelector('.ic-have') || {}).textContent || ''})); })()"""
# anything wider than the drawer, and buttons under the touch size
FIT = """(() => { const d = document.getElementById('drawerBody'), r = d.getBoundingClientRect();
  const wide = [...d.querySelectorAll('.ph-card.ic, .ph-card.ic *')].filter(e => { const q = e.getBoundingClientRect(); return q.width && q.right > r.right + 1; }).map(e => e.tagName + '.' + e.className).slice(0, 5);
  const small = [...d.querySelectorAll('.ic-btns .ph-btn')].filter(e => { const q = e.getBoundingClientRect(); return q.width && q.height < 30; }).length;
  return {wide, small, sw:d.scrollWidth, cw:d.clientWidth}; })()"""


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        pg = await b.new_page(viewport={'width': 1280, 'height': 800})
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg)
        J = lambda js: pg.evaluate("JSON.stringify(" + js + ")")
        # the painted pictures (13.11.2026): the atlas comes with the late data; the cards draw it once it is in
        try: await pg.wait_for_function("() => { const e = document.getElementById('pic-items'); return !!e && !e.dataset.src; }", timeout=60000)
        except Exception: pass
        await pg.evaluate("S.cash = 500000; S.boat.gear = false; S.boat.status = 'port'; S.boat.type = 'snekke'; applyVessel(); S.equip.garnhaler = true; S.crew = S.crew || []; renderActs()")

        # the tackle shop in Finnsnes: the hand jig and the halibut gear, then the gear
        await pg.evaluate("DOCK.open('fiske')"); await pg.wait_for_timeout(300)
        cs = json.loads(await J(CARDS)); ks = [c['k'] for c in cs]
        check(ks[:2] == ['jig', 'kgear'] and all(k in ks for k in ['net', 'line', 'pot', 'kit', 'hooks']), 'Fiskeutstyr: juksa, kveiteutstyr, garn, line, teiner, blåser og kroker er varekort', ks)
        check(all(c['pic'] and c['name'] and c['price'] and c['fx'] for c in cs), 'hvert kort har bilde, navn, pris og én linje med hva det gjør', [c for c in cs if not (c['pic'] and c['name'] and c['price'] and c['fx'])])
        check(all(c['img'] for c in cs), 'hvert kort har det malte bildet fra arket (pic-items)', [c['k'] for c in cs if not c['img']])
        check(all(c['more'] for c in cs), 'hvert kort har «Mer» til Håndboka', [c['k'] for c in cs if not c['more']])
        net = next(c for c in cs if c['k'] == 'net')
        check(net['btns'] == 7 and '156 mm' in net['fx'], 'garnkortet har de sju garnvalgene (breiflabbgarnet fra steg 192) og maskeviddene i linja', net)
        txt = await pg.evaluate("document.getElementById('drawerBody').textContent")
        check('foreløpig' not in txt and 'Minste lovlige maskevidde' not in txt, 'ingen «prisene er foreløpige» og ingen leksikontekst i butikken', [w for w in ['foreløpig', 'Minste lovlige maskevidde'] if w in txt])

        # the confirm lives in the button: a tap shows «Bekreft» with a ✕ in the same card, and it falls back by itself
        await pg.evaluate("document.querySelector('#drawerBody [data-pa=shop][data-k=jig]').click()"); await pg.wait_for_timeout(200)
        r = json.loads(await J("{cf:!!document.querySelector('#drawerBody [data-ic=jig] .ic-cf [data-pa=shop0]'), btn:document.querySelector('#drawerBody [data-pa=shop][data-k=jig]').textContent, rows:document.querySelectorAll('#drawerBody .ph-row2').length}"))
        check(r['cf'] and 'Bekreft' in r['btn'], 'første trykk gjør knappen til «Bekreft» med ✕ ved siden av', r)
        await pg.wait_for_timeout(5000)
        btn = await pg.evaluate("document.querySelector('#drawerBody [data-pa=shop][data-k=jig]').textContent")
        check('Bekreft' not in btn, 'bekreftelsen faller tilbake av seg selv etter noen sekunder', btn)
        await pg.evaluate("document.querySelector('#drawerBody [data-pa=shop][data-k=jig]').click()"); await pg.wait_for_timeout(150)
        await pg.evaluate("document.querySelector('#drawerBody [data-pa=shop][data-k=jig]').click()"); await pg.wait_for_timeout(200)
        r = json.loads(await J("{gear:S.boat.gear, card:!!document.querySelector('#drawerBody [data-ic=jig]'), aboard:(document.querySelector('#drawerBody .ic-aboard') || {}).textContent || ''}"))
        check(r['gear'] and not r['card'] and 'Håndjuksa' in r['aboard'], 'to trykk kjøper juksa, og den flytter til «Om bord» nederst', r)
        fit = json.loads(await J(FIT)); check(not fit['wide'] and not fit['small'] and fit['sw'] <= fit['cw'] + 1, 'liggende: ingenting stikker ut av skuffen, knappene er store nok', fit)
        await pg.screenshot(path='itemcard_fiske_liggende.png')

        # «Mer» opens the handbook's page (OV6, steg 245: the old entries of kap. 8 are pages in src/handbok/ now), and ‹ closes the phone
        # again, since it was opened from the drawer
        await pg.evaluate("document.querySelector('#drawerBody [data-ic=net] .ic-more').click()"); await pg.wait_for_timeout(400)
        await pg.wait_for_function("OPPSLAG.klar() && !!document.querySelector('#phone .hb-side')", timeout=20000)
        r = json.loads(await J("{open:PHONE.isOpen(), side:HBUI.side, btn:(document.querySelector('#drawerBody [data-ic=net] .ic-more') || {}).textContent || '', h:(document.querySelector('#phone .hb-side h3, #phone .hb-side h2, #phone .hb-side h4') || {}).textContent || '', txt:(document.querySelector('#phone .hb-side') || {}).textContent || '', up:!!document.querySelector('#phone .hb-up[data-pa=close]')}"))
        check(r['open'] and r['side'] == 'garn' and '156' in r['txt'] and 'Torskegarn' in r['txt'] and r['up'], '«Mer i Håndboka» på garnet åpner siden om garn, med tabellen, og ‹ lukker telefonen', r)
        await pg.evaluate("document.querySelector('#phone .hb-up[data-pa=close]').click()"); await pg.wait_for_timeout(300)
        check(not json.loads(await J("PHONE.isOpen()")), '‹ fra en side åpnet i skuffen lukker telefonen', '')
        # (the tips are still there, without the lexicon: kap. 8 is gone, and every chapter has its «Jeg kan dette»)
        # (as from the home screen: the app opened by its icon starts on the front page, ui/phone/14-act.js)
        await pg.evaluate("(() => { HBUI.vis = null; HBUI.q = ''; PHONE.show(true); PHONE.open('handbok'); })()"); await pg.wait_for_timeout(300)
        await pg.evaluate("document.querySelector('#phone [data-pa=hbtips]').click()"); await pg.wait_for_timeout(300)
        r = json.loads(await J("{n:document.querySelectorAll('#phone .hb-list .ph-card').length, lex:HB.filter(t => t.lex || /^lex_/.test(t.id)).length, skip:document.querySelectorAll('#phone [data-pa=hbskip]').length, chs:HB_CH.length}"))
        check(r['n'] > 20 and r['lex'] == 0 and r['skip'] == r['chs'], 'Tips underveis: tipsene, ingen leksikonoppføringer, og «Jeg kan dette» på hvert kapittel', r)
        await pg.evaluate("PHONE.show(false)")

        # electronics and haulers: the equipment and the clothes are cards too
        await pg.evaluate("DOCK.open('utstyrb')"); await pg.wait_for_timeout(300)
        cs = json.loads(await J(CARDS)); ks = [c['k'] for c in cs]
        check(all(k in ks for k in ['linehaler', 'ais', 'olje', 'varme']) and all(c['pic'] and c['price'] for c in cs), 'Elektronikk og haler: utstyret og klærne er varekort med bilde og pris', ks)
        check(all(c['img'] for c in cs), 'Elektronikk og haler: hvert kort har det malte bildet', [c['k'] for c in cs if not c['img']])
        lh = next(c for c in cs if c['k'] == 'linehaler')
        check('raskere enn for hånd' in lh['fx'], 'linehaleren sier hvor mye raskere den trekker enn for hånd', lh)
        await pg.evaluate("document.querySelector('#drawerBody [data-pa=equip][data-k=ais]').click()"); await pg.wait_for_timeout(300)
        r = json.loads(await J("{job:(S.jobs || []).some(j => j.kind === 'fit' && j.k === 'ais'), have:(document.querySelector('#drawerBody [data-ic=ais] .ic-have') || {}).textContent}"))
        check(r['job'] and str(r['have']).startswith('Til montering'), 'kjøpt utstyr står «Til montering» på kortet', r)
        await pg.screenshot(path='itemcard_utstyr_liggende.png')

        # ice and bait at the plant in Botnhamn
        await pg.evaluate("DOCK.close(); const b = S.boat, q = portById('botnhamn'); b.port = 'botnhamn'; b.pos = {x:q.p.x, y:q.p.y}; b.berth = 'main'; b.ice = 0; DOCK.open('is')"); await pg.wait_for_timeout(300)
        cs = json.loads(await J(CARDS))
        check(len(cs) == 1 and cs[0]['k'] == 'ice' and cs[0]['btns'] == 2 and 'kr/kg' in cs[0]['price'], 'Is er ett varekort med kilopris og to knapper', cs)
        await pg.screenshot(path='itemcard_is_liggende.png')
        await pg.evaluate("S.pgear.lines.hyse.n = 2; DOCK.open('agn')"); await pg.wait_for_timeout(300)
        cs = json.loads(await J(CARDS))
        check(cs and cs[0]['k'] == 'bait' and cs[0]['btns'] == 0 and await pg.evaluate("document.querySelectorAll('#baitStore [data-pa=grbuy][data-w=bait]').length === 2 * Object.keys(BAITS).length"), 'Agn er et varekort med alle slagene (BAITS: saury kom til 05.11.2026) og 20 og 100 kg', cs[:1])

        # standing: the same pages, nothing outside the drawer
        await pg.set_viewport_size({'width': 800, 'height': 1280}); await pg.wait_for_timeout(300)
        for pgid in ['agn', 'is']:
            await pg.evaluate("DOCK.open('" + pgid + "')"); await pg.wait_for_timeout(300)
            fit = json.loads(await J(FIT)); check(not fit['wide'] and not fit['small'], 'stående ' + pgid + ': ingenting stikker ut, knappene er store nok', fit)
            await pg.screenshot(path='itemcard_' + pgid + '_staaende.png')
        await pg.evaluate("DOCK.close(); const b = S.boat, q = portById('finnsnes'); b.port = 'finnsnes'; b.pos = {x:q.p.x, y:q.p.y}; b.berth = 'main'"); await pg.wait_for_timeout(200)
        for pgid in ['fiske', 'utstyrb']:
            await pg.evaluate("DOCK.open('" + pgid + "')"); await pg.wait_for_timeout(300)
            fit = json.loads(await J(FIT)); check(not fit['wide'] and not fit['small'], 'stående ' + pgid + ': ingenting stikker ut, knappene er store nok', fit)
            await pg.screenshot(path='itemcard_' + pgid + '_staaende.png')
        print('sidefeil', errs)
        await b.close()

asyncio.run(main())
