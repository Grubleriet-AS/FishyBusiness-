"""tilbakemelding #1258: a sjark on the yard's ship lift (a job on the hull or a repair; view3d/07-harbour-unit.js liftStep lifts her
while one runs) was moved over to the bunker quay when Bunkring was pressed, and in 3D she went there still up on the platform, in the
air. While the slip job runs, the Bunkring button is off and says why (ui/10c-dock.js bunkerItem); a tap on it leaves her on the slip.
An engine service (not the slip) and a slip job that is done still take her over as before. At the yard of the report on Senja and at
three yards south, mid and north, whichever kind it is (the slip and the hoist of the small yards the same, steg 326). Prints OK or FEIL."""
import asyncio, json
from _env import boot
from playwright.async_api import async_playwright

ok = lambda c: 'OK  ' if c else 'FEIL'
YARDS = [(69.28, 17.06, 'Senja'), (59.4, 5.25, 'Rogaland'), (63.4, 8.5, 'Trøndelag'), (70.6, 23.7, 'Finnmark')]

RUN = """(([la, lo]) => {
  const b = S.boat, R = {};
  const yards = PORTS.filter(p => portServices(p).verft && hasBunker(p.id) && UNITS[p.id]);   // (the big and the small ones, steg 326)
  const pt = yards.map(p => [p, natLL(p.p)]).sort((a, c) => Math.hypot(a[1].lat - la, (a[1].lon - lo) * 0.4) - Math.hypot(c[1].lat - la, (c[1].lon - lo) * 0.4))[0][0];
  R.id = pt.id; R.ll = natLL(pt.p);
  S.tut = 0; S.cash = 1e6; S.plan = null;
  const quay = (kind, done) => { b.type = 'sjark'; applyVessel(); b.status = 'port'; b.port = pt.id; b.pos = {...pt.p}; b.berth = 'main'; b.shift = b.fueling = b.land = b.after = b.landQ = null; b.fuel = 10;
    S.jobs = kind ? [{kind, h:YARD_H, until:S.t + (done ? -1 : YARD_H * 60), no:'Arbeid', en:'Work'}] : []; refreshAll(); renderActs(); };
  const tap = () => { if (DOCK.menuOpen !== 'verft') DOCK.menu('verft'); const e = document.querySelector('#dockFan .dk-b[data-dk="bunker"]'); if (!e) return 'ingen knapp'; e.click(); return b.shift ? b.shift.to : null; };
  const item = () => DOCK.items('verft').find(x => x.id === 'bunker');
  for (const k of ['hull', 'repair']){ quay(k); const it = item(); R[k] = {off:it && it.off ? it.off[0] : null, why:it && it.why, tap:tap(), berth:b.berth}; }
  quay('svc'); R.svc = {off:!!(item() || {}).off, tap:tap()};
  quay('hull', true); R.done = {off:!!(item() || {}).off, tap:tap()};
  S.jobs = []; quay(null); return R; })"""


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--disable-gpu-compositing'])
        pg = await br.new_page(viewport={'width': 1280, 'height': 800})
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg)
        bad = 0
        for la, lo, name in YARDS:
            r = await pg.evaluate(RUN, [la, lo])
            print(json.dumps(r, ensure_ascii=False))
            for k in ('hull', 'repair'):
                c = r[k]['off'] and 'slippen' in r[k]['off'] and r[k]['why'] and r[k]['tap'] is None and r[k]['berth'] == 'main'
                bad += not c; print(ok(c), '%s (%s): på slipp (%s) er Bunkring av og sier hvorfor; et trykk lar båten stå' % (name, r['id'], k))
            c = not r['svc']['off'] and r['svc']['tap'] == 'bunker'; bad += not c; print(ok(c), '%s: service på motoren (ikke slipp): Bunkring tar henne til bunkerskaia som før' % name)
            c = not r['done']['off'] and r['done']['tap'] == 'bunker'; bad += not c; print(ok(c), '%s: når slippjobben er ferdig, tar Bunkring henne til bunkerskaia' % name)
        print(ok(not errs), 'sidefeil', errs[:3])
        await br.close()

asyncio.run(main())
