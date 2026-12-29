"""Fuel in the harbours whose plant only takes ocean vessels (havOnly, core/06b-coastports.js; tilbakemelding #1898): a sjark that lies in
Lødingen with a nearly empty tank had no way to the pump, for «Bunkring» stood only in the fans of the plant and the yard, and neither is
there for her. Now the button is in the row itself: it takes her to the bunker quay and fills the tank. Checked in every such harbour, in both
formats; an ocean vessel there and a sjark at an ordinary plant or a shop keep their rows as before. Prints OK or FEIL per check."""
from _env import GAME, OUT, boot
import asyncio, json
from playwright.async_api import async_playwright


def check(ok, what, extra=''):
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + json.dumps(extra, ensure_ascii=False, default=str)[:600]) if extra != '' else ''))


LIE = """((id, type) => { const b = S.boat, q = portById(id); S.plan = null; S.rest = null; S.energy = 100; b.type = type; b.status = 'port'; b.port = id; b.berth = null;
  b.shift = b.fueling = b.land = b.after = null; b.pos = {x:q.p.x, y:q.p.y}; S.cash = 500000; b.fuel = 3; applyVessel(); renderActs();
  return [...document.querySelectorAll('#dock [data-dk]')].map(e => e.dataset.dk); })"""


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--disable-gpu-compositing'])
        for name, w, h in (('staaende', 800, 1280), ('liggende', 1280, 800)):
            ctx = await br.new_context(viewport={'width': w, 'height': h}); pg = await ctx.new_page(); errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)))
            await boot(pg, GAME + '#notut'); await pg.wait_for_timeout(800)
            q = await pg.evaluate("PORTS.filter(q => q.havOnly).map(q => [q.id, q.name])")
            rows = {n: await pg.evaluate(f"{LIE}({json.dumps(i)}, 'sjark')") for i, n in q}
            check(len(q) >= 8 and all(r.count('bunker') == 1 for r in rows.values()), name + ': Bunkring i raden for en sjark i alle havnene med mottak bare for havflåten', rows)
            x = await pg.evaluate("PORTS.filter(q => q.fuel && !q.havOnly && !q.mottak && !/verft/.test(q.sted || '')).map(q => q.name)")
            check(not x, name + ': ingen andre havner med drivstoff mangler mottak og verft', x)
            check(await pg.evaluate("PORTS.filter(q => q.havOnly).every(q => !placeWhy(q, 'sjark'))"), name + ': kartplotteren sender en sjark dit')
            await pg.evaluate(f"{LIE}('mN830', 'sjark')"); await pg.wait_for_timeout(300)
            await pg.screenshot(path=f'{OUT}/havbunker-{name}.jpg', type='jpeg', quality=70)
            await pg.evaluate("(() => { const e = document.querySelector('#dock [data-dk=bunker]'); if (e) e.click(); })()")
            r = await pg.evaluate("""(() => { const b = S.boat, f0 = b.fuel, cap = BOAT.fuelCap; let n = 0; while ((b.shift || b.fueling) && n < 600){ step(); n++; } renderActs();
              const e = document.querySelector('#dock [data-dk=bunker]'); return {f0, fuel:b.fuel, cap, n, st:b.status, port:b.port, txt:e && e.dataset.why}; })()""")
            check(r['f0'] < 10 and r['fuel'] > r['cap'] - 1 and r['port'] == 'mN830', name + ': Lødingen: et trykk fyller tanken', r)
            check('full' in (r['txt'] or ''), name + ': med full tank sier knappen det', r['txt'])
            o = await pg.evaluate("""(() => { const L = %s, pt = PORTS.find(q => q.coastal && q.mottak), sh = PORTS.find(q => q.coastal && q.sted === 'butikk' && !q.fuel);
              return {hav:L('mN830', 'ringnot38'), mottak:L(pt.id, 'sjark'), butikk:L(sh.id, 'sjark')}; })()""" % LIE)
            check('marked' in o['hav'] and 'marked' in o['mottak'] and 'butikk' in o['butikk'] and not any('bunker' in v for v in o.values()), name + ': havbåten der, et vanlig mottak og en butikk har raden som før', o)
            check(not errs, name + ': ingen sidefeil', errs); await ctx.close()
        await br.close()

asyncio.run(main())
