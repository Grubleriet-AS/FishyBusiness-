"""The quality of the catch reads the same in the hold (panelHold, ui/07-guide.js), on the plant's landing note (portSlip) and on the
landing note in the deck log (bookSales, ui/06b-book-tabs.js): one lot of each grade aboard, landed through sell(), in Norwegian and
English (tilbakemelding #1873). Prints OK or FEIL per check, and the note in both formats to tests/out/kvalitetlik_*.png."""
from _env import GAME, boot
import asyncio, json
from playwright.async_api import async_playwright


def check(ok, what, extra=''):
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + str(extra)) if extra else ''))


# one species per grade, so a species' row is one lot in all three places; no time passes between the hold and the sale
SETUP = """(lang => { S.lang = lang; S.tut = 0; const b = S.boat, q = portById('botnhamn'), F = {torsk:95, hyse:70, sei:50, lyr:20, uer:5};
  b.status = 'port'; b.port = 'botnhamn'; b.pos = {...q.p}; b.berth = 'main'; b.shift = b.fueling = b.land = b.after = null; S.plan = null; ordState().active = [];
  S.hold = Object.keys(F).map(sp => ({sp, cls:SPECIES[sp].ref, kg:20, n:5, bled:true, iced:true, hr:0, fresh:F[sp], gut:false}));
  const read = (html, col) => { const e = document.createElement('div'), o = {}; e.innerHTML = html;
    for (const r of e.querySelectorAll('tbody tr')){ const c = [...r.cells].map(x => x.textContent.trim()); for (const sp in F) if (c[0] && c[0].startsWith(spName(sp)) && c[col]) o[sp] = c[col]; } return o; };
  const hold = read(panelHold(), 1); sell(); const pages = bookSales();
  return {hold, slip:read(portSlip(), 2), book:read(pages[pages.length - 1], 2), want:Object.fromEntries(Object.keys(F).map((sp, i) => [sp, t('grade_' + 'EABXV'[i])]))}; })"""


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        for w, h, tag in ((800, 1280, 'staaende'), (1280, 800, 'liggende'), (360, 740, 'telefon')):
            pg = await (await b.new_context(viewport={'width': w, 'height': h}, has_touch=True)).new_page(); errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)))
            await boot(pg)
            for lang in ('en', 'no'):
                R = json.loads(await pg.evaluate('l => JSON.stringify(' + SETUP + '(l))', lang))
                check(R['hold'] == R['want'], tag + ' ' + lang + ': lasterommet viser kvaliteten med ord', R['hold'])
                check(R['slip'] == R['hold'], tag + ' ' + lang + ': seddelen på mottaket har samme kvalitet som lasterommet', R['slip'])
                check(R['book'] == R['hold'], tag + ' ' + lang + ': sluttseddelen i dekksdagboka har samme kvalitet som lasterommet', R['book'])
                await pg.evaluate("BOOK.open('salg')"); await pg.wait_for_timeout(900)
                over = await pg.evaluate("[...document.querySelectorAll('#book .bk-one')].filter(e => e.getClientRects().length && e.scrollWidth > e.parentElement.clientWidth + 1).length")
                check(over == 0, tag + ' ' + lang + ': tabellen går ikke ut av sida', over or '')
                await pg.screenshot(path='kvalitetlik_' + tag + '_' + lang + '.png')
                await pg.evaluate("BOOK.close()"); await pg.wait_for_timeout(300)
            print('sidefeil', errs)
        await b.close()

asyncio.run(main())
