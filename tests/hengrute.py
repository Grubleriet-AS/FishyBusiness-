"""A long route drawn in the chart, and the game opened with one in the save, without a hang from the sea along it (klynge:38184905,
30.12.2026). The error list still had «Heng: spillet sto stille i 5–30 s · kart», right after the start or right after the chart was
opened from 3D. With the whole coast in the build, the CPU slowed four times and a draft of 185 points (the Oslofjord to Hammerfest), the
start stood still for 9.7 s, and 3.8 s of it was routeSeaDraw (ui/03b-route.js): the forecast sea and the stream on every leg, worked out in one
stretch each time the route panel was drawn, once a second. Now it is worked out in bits, and the answer is kept till the next game minute.
Checks, a draft of 180 points in the chart view, CPU 4x, the game's clock held so the answer can be compared:
  1. with nothing remembered of the sea, drawing the sea on the cards holds the page under 300 ms at a time (in one stretch: seconds)
  2. every card gets the sea and the stream that the whole sum (draftSea) gives
  3. the panel drawn again has the sea on the cards at once, from the answer kept
  4. a route changed while the first one's sea is worked out ends with the new route's sea, never the old one's
  5. a short route has its sea at once, as before
  6. no page errors
KYST_LITE=1 python3 tests/hengrute.py. Prints OK or FEIL."""
import asyncio, json
from _env import GAME, boot
from playwright.async_api import async_playwright

URL = GAME if 'no3d' in GAME else GAME.replace('#notut', ',no3d#notut')
# a way to and fro past Senja's coast and sounds, 12 km between the points (the sea does not ask whether a leg can be sailed); __R(n, dx)
# puts it in as the draft, with nothing of the sea remembered
SETUP = """(() => { SIMREADY = false; window.__R = (n, dx) => { const o = S.boat.pos; S.draft = [];
    for (let i = 0; i < n; i++) S.draft.push({x:o.x - 22 + dx + (i % 2) * 12, y:o.y - 20 + i * 0.22, port:null, fish:0});
    S.plan = null; hzCache.k = ''; setTab('route'); draftHazards(); estimate(); draftTimeline(); FETCH_C.clear(); };
  window.__cards = () => [...document.querySelectorAll('#panel .wpc[data-i]')].map(li => [...li.querySelectorAll('.wsea')].map(e => e.textContent).join('|'));
  // the whole sum, for the cards: the sea with one decimal and the stream's speed
  window.__want = () => draftSea(draftTimeline()).map(q => 'Sjø ' + fmt(q.hs, 1) + ' m' + (q.lvl > 1 ? ' farlig' : '') + (q.cur ? '|Strøm ' + fmt(q.cur.kn, 1) + ' kn' : ''));
  return S.lang; })()"""
FIRST = """n => { __R(n, 0); const el = document.getElementById('panel'); renderPanel(); el.querySelectorAll('.wsea').forEach(e => e.remove());
  FETCH_C.clear(); if (typeof ROUTE_SEA === 'object') ROUTE_SEA.key = ROUTE_SEA.job = null; const t = performance.now(); routeSeaDraw(); return {ms:Math.round(performance.now() - t), cards:__cards().length}; }"""
SAME = "(() => { const c = __cards(), w = __want(); return {n:c.length, want:w.length, sea:c.filter(x => x).length, bad:c.map((x, i) => [i, x, w[i]]).filter(q => !q[1].startsWith(q[2])).slice(0, 4)}; })()"


def check(ok, what, extra=''):
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + json.dumps(extra, ensure_ascii=False)) if extra != '' else ''), flush=True)


async def cards(pg):
    try: await pg.wait_for_function("__cards().length && __cards().every(x => x)", timeout=90000)
    except Exception: pass


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(); ctx = await br.new_context(viewport={'width': 800, 'height': 1280}); pg = await ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e))); pg.set_default_timeout(180000)
        await boot(pg, URL); await pg.wait_for_function("typeof SIMREADY !== 'undefined' && SIMREADY"); await pg.wait_for_timeout(1500)
        await pg.evaluate(SETUP)
        cdp = await ctx.new_cdp_session(pg); await cdp.send('Emulation.setCPUThrottlingRate', {'rate': 4})
        r = await pg.evaluate(FIRST, 180); await cards(pg)
        check(r['cards'] == 180 and r['ms'] < 300, 'sjøen langs en lang rute holder ikke siden i ett strekk', r)
        await cdp.send('Emulation.setCPUThrottlingRate', {'rate': 1})
        s = await pg.evaluate(SAME); check(s['n'] == s['want'] == s['sea'] == 180 and not s['bad'], 'hvert kort har sjøen og strømmen som hele regnestykket gir', s)
        a = await pg.evaluate("(async () => { renderPanel(); await Promise.resolve(); return __cards().filter(x => x).length; })()")
        check(a == 180, 'panelet tegnet på nytt har sjøen på kortene med en gang', a)
        # the first route's sea begun, and then another route
        await pg.evaluate("n => { __R(n, 0); if (typeof ROUTE_SEA === 'object') ROUTE_SEA.key = ROUTE_SEA.job = null; renderPanel(); }", 180); await pg.wait_for_timeout(20)
        await pg.evaluate("n => { __R(n, 7); renderPanel(); }", 150); await cards(pg); await pg.wait_for_timeout(1500)
        s = await pg.evaluate(SAME); check(s['n'] == s['want'] == s['sea'] == 150 and not s['bad'], 'ruta endret underveis: kortene ender med sjøen på den nye ruta', s)
        a = await pg.evaluate("(async () => { __R(2, 3); renderPanel(); await Promise.resolve(); return __cards(); })()")
        s = await pg.evaluate(SAME); check(len(a) == 2 and all(a) and not s['bad'], 'en kort rute har sjøen med en gang', a)
        check(not errs, 'ingen sidefeil', errs[:3])
        await br.close()

asyncio.run(main())
