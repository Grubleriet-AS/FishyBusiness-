"""The value in the hold's table (Om bord, tilbakemelding #2038): each lot is priced by its own class, as the sale pays it. Before, every
kilo of a species was priced as its reference class, so king crab of all sorts stood as males of 2.2-3.2 kg, far over the landing note.
The table takes the mean of the eight nearest plants and the note one plant, so the two are compared within a margin."""
from _env import boot
import asyncio, json
from playwright.async_api import async_playwright

LOT = "const lot = (sp, cls, kg, fresh = 90, hook = false) => ({sp, cls, kg, n:Math.max(1, Math.round(kg / 2)), bled:true, iced:true, hr:0, fresh, gut:false, hook});"
# the table's rows [species, grade, kg, kr] and its sum, and what sell() then pays for the lots (the gross lines), at a plant by pos
RUN = """(([id, lots]) => { %s
  S.tut = 0; S.crew = []; S.quota = null; S.market = {}; const q = portById(id); S.boat.status = 'port'; S.boat.port = q.id; S.boat.pos = {...q.p};
  S.hold = lots.map(a => lot(...a)); const num = s => +s.replace(/[^0-9]/g, ''), d = document.createElement('div'); d.innerHTML = panelHold();
  const rows = [...d.querySelectorAll('tbody tr:not(.sum):not(.holdconf)')].map(r => [...r.children].map(c => c.textContent)).map(c => [c[0], c[1], num(c[2]), num(c[3])]);
  const sum = num(d.querySelector('tr.sum td:last-child').textContent);
  S.lastSale = null; sell(); return {rows, sum, paid:S.lastSale ? S.lastSale.lines.reduce((a, r) => a + r.sum, 0) : null}; })""" % LOT


def check(c, what, data=None):
    print(('OK   ' if c else 'FEIL ') + what + ('' if c or data is None else '  ' + json.dumps(data, ensure_ascii=False)[:500]), flush=True)


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        pg = await b.new_page(viewport={'width': 1280, 'height': 800})
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg)
        near = lambda r, m: bool(r['paid']) and abs(r['sum'] / r['paid'] - 1) < m
        ports = await pg.evaluate("""[[60.4, 5.3], [67.3, 14.4], [70.66, 23.68], [70.63, 29.72]].map(([la, lo]) => { const p = natP(la, lo); return PORTS.filter(x => x.mottak && !portWhy(x, S.boat.type)).sort((a, c) => dist(a.p, p) - dist(c.p, p))[0].id; })""")
        print('mottakene:', ports)
        mix = [['krabbe', 0, 300], ['krabbe', 1, 700], ['krabbe', 2, 600], ['krabbe', 3, 500], ['krabbe', 4, 1200], ['krabbe', 5, 170], ['krabbe', 6, 200]]
        for q in ports[2:]:
            r = await pg.evaluate(RUN, [q, mix])
            check(near(r, 0.1), q + ': blandet kongekrabbe i lasten er verdsatt som sluttseddelen betaler den', r)
        r = await pg.evaluate(RUN, [ports[3], [['krabbe', 1, 500]]])
        check(near(r, 0.1), 'bare hanner på 2,2-3,2 kg: samme pris i lasten og på sluttseddelen', r)
        r = await pg.evaluate(RUN, [ports[3], [['krabbe', 1, 500], ['krabbe', 1, 100, 20]]])
        check(near(r, 0.1) and any(x[2] == 100 and x[3] == 0 for x in r['rows']), 'død kongekrabbe er verdt 0 i lasten, som i salget', r)
        last = await pg.evaluate('SPECIES.torsk.cls.length - 1')
        for q in ports:
            r = await pg.evaluate(RUN, [q, [['torsk', last, 400, 90, False]]])
            check(near(r, 0.1), q + ': små torsk er verdsatt som små torsk, ikke som middelstor', r)
        check(not errs, 'ingen sidefeil', errs[:3])
        await b.close()

asyncio.run(main())
