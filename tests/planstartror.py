# «Start planen» with the boat in your own hands (tilbakemelding #1921, 30.12.2026): taken out from the quay by hand in 3D and lying still at
# the helm, Start said «Driftsplanen er på», and the next minute the plan was held («du har tatt over båten») and she never set out; the
# same on a route of your own, and with you jigging by hand she jigged on for its hours. Start now hands her over as «Gi båten tilbake til
# planen» does. Without 3D, at three places along the coast (Bud, where the report came from, Bodø and Båtsfjord), with the whole coast
# in the build; with Senja alone, at Senja. For each: at the helm, on your own route, jigging, and (at the first place) lying still, a haul
# in hand (finished first, as before) and Start again after Pause. She must be on the plan's own trip within the hour.
import asyncio, json, os
from playwright.async_api import async_playwright
from _env import boot
from driftsplan2test import D2
ok = lambda c: 'OK  ' if c else 'FEIL'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLACES = [('Bud', 62.905, 6.94), ('Bodø', 67.285, 14.38), ('Båtsfjord', 70.633, 29.72)] if os.path.isdir(os.path.join(ROOT, 'tools/map/out/game')) else [('Senja', None, None)]
RUN = r"""async ([la, lo, how]) => {
  const near = la == null ? null : PORTS.filter(q => q.mottak && plantFor(q, 'sjark')).sort((a, b) => dist(a.p, P(la, lo)) - dist(b.p, P(la, lo)))[0].id;
  D2.reset(4); const home = D2.boat('sjark', 1, true, near), b = S.boat, M = portById(home); await mapNeed(M.p, 16);
  const [q, C] = [D2.spots(1, 2, 6, M.p)[0], D2.spots(1, 5, 12, M.p)[0]]; if (!q || !C) return {none:true};
  b.dyn = null; b.status = 'idle'; b.port = null; b.pos = {x:q.x, y:q.y}; b.v = 0; S.settings.manual = true; S.helm = null;
  const o = S.ops = plan3New(C, 'juksa', {tackle:'mark'}); const err = await new Promise(r => plan3Make(o, r)); if (err) return {err};
  const start = async () => { PLAN2UI.act('p2-start', {}); for (let i = 0; i < 300 && !o.on && !o.err; i++) await new Promise(r => setTimeout(r, 100)); };
  if (how === 'pause'){ await start(); await D2.run(20, 'open', 'p'); PLAN2UI.act('p2-pause', {}); }
  const R = {how, took:how === 'helm' ? helmTake() : null};
  if (how === 'rute'){ S.plan = {wps:[{x:C.x, y:C.y, port:null, fish:0}], idx:0, speed:4, returning:false}; b.status = 'sailing'; }
  if (how === 'juks'){ b.status = 'fishing'; b.fishUntil = S.t + 600; }
  if (how === 'trekk'){ b.status = 'fishing'; b.fishUntil = null; b.gop = {op:'haul', kind:'garn', n:2, done:0}; }
  R.before = helmOn() ? 'helm' : S.plan ? 'route' : b.status;
  await start(); R.on = o.on; R.atOnce = [b.status, !!b.gop];
  if (how === 'trekk'){ b.gop = null; return R; }
  let gone = null, held = false; for (let i = 0; i < 60 && gone == null; i++){ DYN.on = how === 'helm' && helmOn(); step(); if (o.held) held = true; if (S.plan && S.plan.ops && b.status === 'sailing') gone = i; await new Promise(r => setTimeout(r, 20)); }
  R.gone = gone; R.held = held; R.log = (o.log || []).map(e => e.kind); return R; }"""

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        pg = await (await b.new_context(viewport={'width': 1100, 'height': 800})).new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg)
        await pg.evaluate(D2)
        await pg.evaluate("lifeDay = () => {}; lifeInjury = () => {};")
        for i, (nm, la, lo) in enumerate(PLACES):
            for how in ['helm', 'rute', 'juks'] + (['stille', 'pause', 'trekk'] if i == 0 else []):
                r = await pg.evaluate(RUN, [la, lo, how])
                print(nm, json.dumps(r, ensure_ascii=False))
                if how == 'trekk': print(ok(r.get('on') and r['atOnce'] == ['fishing', True]), nm, 'trekk: a haul in hand is not cut by Start'); continue
                if how == 'helm': print(ok(r.get('before') == 'helm'), nm, 'helm: (you have the helm before Start)')
                print(ok(r.get('on') and r.get('gone') is not None and not r.get('held')), nm, how + ': she sets out on the plan within the hour, never held')
        print('sidefeil', errs)
        await b.close()

if __name__ == '__main__':
    asyncio.run(main())
