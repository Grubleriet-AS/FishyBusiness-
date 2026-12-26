"""The tow goes to the yard with the shortest way by sea (tilbakemelding #1582; core/05-vessels.js towRoutes), not to the one nearest in a
straight line, which between two fjords can lie behind a headland: from Burfjord the tow went 88 nautical miles to Nuvsvåg with Skjervøy
25 away. Four places along the coast (south, mid, north), the words about the way (the log, the Redning app), the
paper's harbour, and the harbour she ends in. Needs the whole coast in the build. Prints OK/FEIL lines. No 3D."""
import asyncio, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _env import boot
from playwright.async_api import async_playwright

ok = lambda c: 'OK  ' if c else 'FEIL'
SPOTS = [('Sævelandsvik', 59.27, 5.191), ('Nordfold', 67.765, 15.257), ('Burfjord', 70.024, 22.027), ('Russenes', 70.529, 25.107)]

RUN = """async ([la, lo]) => { const b = S.boat, p = P(la, lo); await mapNeed(p, 3);
  S.tut = 0; S.cash = 1e6; S.member = false; S.settings.autoOn = false; S.free = {tow:1, rep:1}; S.plan = null;
  b.type = 'plastsjark'; applyVessel(); b.tow = null; b.status = 'engine'; b.port = null; b.anch = null; b.v = 0; b.pos = {...p};
  const n0 = S.log.length, m0 = pressState().own.length, air = nearestYard(p).id, R = {air}; rescue(true); const t = b.tow;
  for (let i = 0; i < 1200 && !(t.P1 && t.P2); i++) await new Promise(r => setTimeout(r, 50));
  const nm = P2 => prepRoute(P2).len / NM; R.port = t.port; R.nm = +nm(t.P2).toFixed(1);
  // the ways to the four yards nearest in a straight line, by the same planner
  const ways = []; for (const y of PORTS.filter(q => portKind(q) === 'verft').sort((u, v) => dist(u.p, p) - dist(v.p, p)).slice(0, 4)){
    const r = await leiaRoute(towSea(p), y.p, null, y.id); if (r && !r.why) ways.push([y.id, +(leiaLen([towSea(p)].concat(r.wps)) / NM).toFixed(1)]); }
  R.ways = ways; R.best = Math.min(...ways.map(w => w[1]));
  let n = 0; while (b.tow && b.tow.ph !== 'tow' && n < 3000){ step(); n++; }
  PHONE.open('redning'); R.card = document.getElementById('phone').textContent.replace(/\\s+/g, ' ').match(/sleper deg til[^.]*\\.[^.]*\\./); R.card = R.card && R.card[0];
  while (b.tow && n < 6000){ step(); n++; }
  R.end = [b.status, b.port]; R.log = S.log.slice(n0).map(e => e.no).filter(x => /sleper deg til/.test(x)); R.press = pressState().own.slice(m0).filter(x => x.kind === 'rescue').map(x => x.d.port);
  return R; }"""


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        pg = await br.new_page(viewport={'width':800, 'height':1280}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg)
        for name, la, lo in SPOTS:
            r = await pg.evaluate(RUN, [la, lo]); print(name, json.dumps(r, ensure_ascii=False))
            print(ok(r['port'] != r['air'] and r['nm'] <= r['best'] * 1.02 + 0.1), name + ': the tow goes to the yard nearest by sea', r['nm'], 'nm, the shortest', r['best'])
            print(ok(r['end'] == ['port', r['port']] and r['press'] == [r['port']]), name + ': moored there, and the paper names it once', r['end'], r['press'])
            print(ok(len(r['log']) == 1 and 'nautiske mil' in r['log'][0] and 'nautiske mil' in (r['card'] or '')), name + ': the way is told in the log and the app', r['log'], r['card'])
        print('errors:', errs)
        await br.close()

asyncio.run(main())
