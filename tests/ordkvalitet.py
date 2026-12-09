"""An order (bestilling, a mission of the kind 'best') counts only fish of the quality it asks for (gradeOk in core/03-simulation.js:
«A eller bedre» is grade E or A, the freshness). Fish of the right species landed at the order's plant that is below that quality
did not count, and the landing said nothing about why (tilbakemelding #803): the order still stood at 0 kg after two landings of
more than it asked for. Now the plant says how much did not count and why, in both tongues. Prints OK or FEIL per check."""
from _env import boot
import asyncio, json
from playwright.async_api import async_playwright


def check(c, what, data=None):
    print(('OK   ' if c else 'FEIL ') + what + ('' if c or data is None else '  ' + json.dumps(data, ensure_ascii=False)[:500]), flush=True)


LAND = """(fresh => { const b = S.boat, q = portById('botnhamn'), c = CUSTOMERS[0];
  S.tut = 0; S.crew = []; S.quota = null; S.t = Math.round((Date.UTC(2027, 9, 12, 8) - EPOCH) / 6e4);
  b.status = 'port'; b.port = 'botnhamn'; b.pos = {...q.p}; b.berth = 'main'; b.shift = b.fueling = b.land = b.after = null; S.plan = null;
  const O = ordState(); O.offers = []; O.active = [{id:++O.seq, cust:c.id, port:'botnhamn', sp:'torsk', kg:100, left:100, q:'A', prem:0.1, bonus:1500, offerUntil:S.t, due:S.t + 1440, days:2}];
  S.hold = [{sp:'torsk', cls:SPECIES.torsk.ref, kg:150, n:40, bled:true, iced:true, hr:0, fresh, gut:false, hook:true}];
  S.log = []; S.msgs = []; sell();   // (both emptied first: they drop their oldest entries, so a count from before would not hold)
  const o = O.active[0], nm = S.msgs.filter(x => x.from === c.no), nl = S.log;
  return {grade:grade(fresh), left:o ? o.left : 0, active:O.active.length, msgs:nm.map(x => [x.no, x.en]), log:nl.map(x => x.no)}; })"""


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        pg = await b.new_page(viewport={'width': 1280, 'height': 800})
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg)
        # grade B cod at the plant of an order for «A eller bedre»: nothing counts, and the plant says so and why
        r = json.loads(await pg.evaluate('JSON.stringify(' + LAND + '(50))'))
        check(r['grade'] == 'B' and r['left'] == 100 and r['active'] == 1, 'torsk av kvalitet B teller ikke på en bestilling som krever A eller bedre', r)
        said = [m for m in r['msgs'] if '150' in m[0] and 'A eller bedre' in m[0] and 'B' in m[0] and 'A or better' in m[1]]
        check(len(said) == 1, 'mottaket sier hvor mye som ikke telte og hvorfor (kvaliteten), på norsk og engelsk', r)
        check(any('telte ikke' in x for x in r['log']), 'dekksloggen har det samme', r)
        # grade A cod: it counts as before, and there is no word about quality
        r = json.loads(await pg.evaluate('JSON.stringify(' + LAND + '(80))'))
        check(r['grade'] == 'A' and r['active'] == 0, 'torsk av kvalitet A fyller bestillingen som før', r)
        check(not any('telte ikke' in m[0] for m in r['msgs']) and not any('telte ikke' in x for x in r['log']), 'ingen melding om kvaliteten når fisken holdt den', r)
        print('errors:', errs[:3]); await b.close()

asyncio.run(main())
