"""A chart pack whose download stands still (tilbakemelding #309; core/01b-mapdata.js mapFetch): the rescue boat comes and tows her in, and
Autonav finds its way, all the same. The packs off the boat's own waters are dropped and the first request for each is never answered;
the ones after are. Two boats. (MAPD.still is 2 s here, not 45.) tests/unit/kartstille.test.mjs has the loader alone. Prints OK/FEIL. No 3D."""
import asyncio, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ['KYST_LITE'] = '1'
from _env import boot
from playwright.async_api import async_playwright

ok = lambda c: 'OK  ' if c else 'FEIL'
RUN = """async type => { const b = S.boat, R = {}, wait = ms => new Promise(r => setTimeout(r, ms)); MAPD.still = 2000;
  S.tut = 0; S.cash = 1e6; S.member = true; S.settings.autoOn = false; b.type = type; applyVessel();
  const pos = P(69.75, 17.0); b.status = 'idle'; b.port = null; b.v = 0; b.pos = pos; S.plan = null;
  const keep = new Set(mapSimPacks(pos, MAPD.simR));
  for (const k of MAPD.packs) if ((k.kind === 'sim' || k.kind === 'chart') && k.buf && !keep.has(k)) k.buf = k.idx = k.load = k.coast = k.coastLoad = null;
  const db = await mapIdb(); if (db) await new Promise(r => { const t = db.transaction('f', 'readwrite'); t.objectStore('f').clear(); t.oncomplete = t.onerror = r; });
  leiaRoute({x:pos.x, y:pos.y}, portById('finnsnes').p, null, 'finnsnes').then(r => { R.nav = r.why || r.wps.length; }, e => { R.nav = String(e); });
  rescue(true); const t0 = performance.now(); while (!(b.tow.P1 && b.tow.P2 && R.nav) && performance.now() - t0 < 15000) await wait(50);
  let n = 0; while (b.tow && n < 3000){ step(); n++; } return Object.assign(R, {n, st:b.status, port:b.port, txt:statusText()}); }"""


def still(hung):
    async def net(route):
        f = route.request.url.split('/')[-1]
        if f in hung: await route.continue_()
        else: hung.add(f)   # (the first request: no answer, ever)
    return net


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        for type_ in ('skiff', 'hurtigsjark'):
            pg = await (await br.new_context(viewport={'width':1100, 'height':800})).new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
            await boot(pg); await pg.wait_for_function("SIMREADY && S.boat.status === 'port'", timeout=60000)
            hung = set(); await pg.route('**/map/*.wasm', still(hung))
            r = await pg.evaluate(RUN, type_)
            print(ok(len(hung) > 0), type_ + ': the case itself: packs on the way stand still', len(hung))
            print(ok(r['st'] == 'port' and r['port']), type_ + ': the rescue boat comes and tows her in', json.dumps(r, ensure_ascii=False))
            print(ok(isinstance(r.get('nav'), int) and r['nav'] > 1), type_ + ': Autonav finds its way (waypoints)', r.get('nav'))
            print('errors:', errs); await pg.close()
        await br.close()

asyncio.run(main())
