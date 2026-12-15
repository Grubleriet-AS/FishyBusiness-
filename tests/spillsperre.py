"""▶ by the chart (routePlay, ui/03b-route.js) starts the drawn route as «Kast loss» does, so it keeps the same stops: a leg over land and
too little diesel grey «Kast loss» (ui/07-guide.js, estimate().bad and .fuel), and ▶ must not start the route either; it says why.
Found by the cross-check of the plotter's handbook page (OV8, steg 249, 15.12.2026). Seen red before the fix: ▶ started both routes.
Prints OK or FEIL per check."""
from _env import boot
import asyncio, json
from playwright.async_api import async_playwright


def check(ok, what, extra=''):
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + str(extra)) if extra else ''))


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1280, 'height': 800}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg)
        # a point out at sea whose straight leg from the boat crosses land: searched round the boat
        r = json.loads(await pg.evaluate("""(() => { const b = S.boat; b.status = 'port'; S.plan = null;
          for (let km = 2; km <= 12; km += 1) for (let a = 0; a < 360; a += 10){ const pt = {x:b.pos.x + km * Math.sin(a * Math.PI / 180), y:b.pos.y - km * Math.cos(a * Math.PI / 180)};
            if (isLandUI(pt) || deepNear(pt, 0.3) === null) continue; S.draft = [{x:pt.x, y:pt.y}];
            if (estimate().bad >= 0) return JSON.stringify({ok:true, km, a, mode:routePlayMode()}); }
          return JSON.stringify({ok:false}); })()"""))
        check(r['ok'] and r['mode'] == 'play', 'en rute med en etappe over land, og ▶ står klar', r)
        if r['ok']:
            await pg.evaluate("routePlay()"); await pg.wait_for_timeout(300)
            st = json.loads(await pg.evaluate("JSON.stringify({plan:!!S.plan, st:S.boat.status, toast:(document.getElementById('toast') || {}).innerText || ''})"))
            check(not st['plan'] and st['st'] == 'port' and 'krysser land' in st['toast'], '▶ starter ikke en rute over land, og sier hvorfor', st)
        # a route at sea, but the tank nearly empty
        r = json.loads(await pg.evaluate("""(() => { const b = S.boat; b.status = 'port'; S.plan = null; toastClear && toastClear();
          for (let km = 2; km <= 12; km += 1) for (let a = 0; a < 360; a += 10){ const pt = {x:b.pos.x + km * Math.sin(a * Math.PI / 180), y:b.pos.y - km * Math.cos(a * Math.PI / 180)};
            if (isLandUI(pt) || deepNear(pt, 0.3) === null) continue; S.draft = [{x:pt.x, y:pt.y}];
            if (estimate().bad < 0){ b.fuel = Math.min(b.fuel, estimate().fuel / 4); return JSON.stringify({ok:estimate().fuel > b.fuel, mode:routePlayMode()}); } }
          return JSON.stringify({ok:false}); })()"""))
        check(r['ok'] and r['mode'] == 'play', 'en rute til sjøs med for lite diesel, og ▶ står klar', r)
        if r['ok']:
            await pg.evaluate("routePlay()"); await pg.wait_for_timeout(300)
            st = json.loads(await pg.evaluate("JSON.stringify({plan:!!S.plan, st:S.boat.status, toast:(document.getElementById('toast') || {}).innerText || ''})"))
            check(not st['plan'] and st['st'] == 'port' and 'drivstoff' in st['toast'], '▶ starter ikke en rute båten ikke har diesel til, og sier hvorfor', st)
        # and with the diesel back, ▶ starts it as before
        await pg.evaluate("S.boat.fuel = BOAT.fuelCap; routePlay()"); await pg.wait_for_timeout(300)
        check(await pg.evaluate("!!S.plan"), '▶ starter ruta når ingenting stopper den')
        check(errs == [], 'sidefeil', errs)
        await b.close()

asyncio.run(main())
