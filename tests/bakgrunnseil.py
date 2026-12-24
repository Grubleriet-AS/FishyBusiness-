"""A phone's page out of sight for a minute or two while Autonav sails (tilbakemelding #1246): the clock went on to the world's minute
when the page came back, but the boat had stood still, so nothing seemed to have happened. The model that has her in the tick
(core/16b-dyn.js dynTick) moves her twenty seconds at most for one tick, and none for the time the page waited for the account
(TAB.wait, ui/10f-cloud.js cloudWake); only over ten game minutes (100 s) was the time away played. Now it is from two (ui/08-actions.js).
The sleep is made by moving Date.now on between two ticks, as a frozen page sees it. Checks, on the world's clock, a sjark at 7 knots on a straight leg:
  1. 30, 60 and 90 s asleep: she has gone the way of the whole time (85-115 %), and the clock is the world's
  2. the same when the account is asked first (TAB.wait for three seconds)
  3. five minutes asleep, as before: the whole way
  4. steered by hand, 60 s asleep: the hand still has her (the helm is not left)
  5. awake, eight seconds: she goes on without a jump
KYST_LITE=1 python3 tests/bakgrunnseil.py. Prints OK or FEIL."""
import asyncio, json
from _env import GAME, boot
from playwright.async_api import async_playwright

SETUP = """async hand => { const b = S.boat; S.tut = 0; S.lang = 'no'; b.type = 'sjark'; applyVessel(); b.fuel = 400; S.helm = null; b.anch = null; b.port = null; b.dyn = null; b.drv = null;
  const wa = window.__wa || (window.__wa = windAt); windAt = () => 2;   // (no weather in the measure)
  const c = P(69.45, 15.9); await mapNeed(c, 9); b.pos = {x:c.x, y:c.y}; b.heading = 0; b.v = 7; b.status = 'sailing'; S.draft = [];
  S.plan = {wps:[{x:c.x, y:c.y - 8, port:null, fish:0}], idx:0, speed:7, returning:false};
  if (hand){ S.settings.manual = true; S.plan = null; b.status = 'idle'; helmTake(); }
  window.__c = c; return {st:b.status, land:isLand(c), helm:helmOn()}; }"""
NOW = "() => ({x:S.boat.pos.x, y:S.boat.pos.y, v:S.boat.v, st:S.boat.status, t:S.t, w:worldT(), helm:helmOn(), left:CATCH_LEFT, now:Date.now()})"
# asleep: the clock moves on at once, and no tick comes between (the page is one thread)
SLEEP = """([ms, wait]) => { if (!window.__dn){ window.__dn = Date.now.bind(Date); window.__off = 0; Date.now = () => window.__dn() + window.__off; }
  const r = {x:S.boat.pos.x, y:S.boat.pos.y, now:Date.now()}; window.__off += ms; if (wait){ TAB.wait = true; setTimeout(() => { TAB.wait = false; }, wait); } return r; }"""


def check(ok, what, extra=''):
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + json.dumps(extra, ensure_ascii=False)) if extra != '' else ''), flush=True)


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch()
        pg = await (await br.new_context(viewport={'width': 800, 'height': 1280})).new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg, GAME + '#world'); await pg.wait_for_timeout(1500)
        await pg.evaluate("document.getElementById('modal').hidden = true; G3.show(false)")

        async def leg(ms, wait=0, hand=False):
            s = await pg.evaluate(SETUP, hand); await pg.wait_for_timeout(4000)
            a = await pg.evaluate(SLEEP, [ms, wait]); await pg.wait_for_timeout(wait + 1500); b = await pg.evaluate(NOW)
            await pg.evaluate("document.getElementById('modal').hidden = true")
            km = ((b['x'] - a['x']) ** 2 + (b['y'] - a['y']) ** 2) ** 0.5
            want = 7 * 1.852 / 3600 * 6 * (b['now'] - a['now']) / 1000   # (the world's clock goes at six times)
            return {'setup': s, 'km': round(km, 3), 'skal': round(want, 3), 'del': round(km / want, 2), 'bak': b['w'] - b['t'], 'st': b['st'], 'v': round(b['v'], 1), 'helm': b['helm']}

        for ms, wait, what in ((30000, 0, '30 s i bakgrunnen'), (60000, 0, '60 s i bakgrunnen'), (90000, 0, '90 s i bakgrunnen'), (60000, 3000, '60 s i bakgrunnen, kontoen spørres først'), (300000, 0, 'fem minutter i bakgrunnen (som før)')):
            r = await leg(ms, wait); check(0.85 <= r['del'] <= 1.15 and r['bak'] <= 1 and r['st'] == 'sailing', what + ': båten har seilt hele tida, og klokka er verdens', r)
        r = await leg(60000, 0, True); check(r['helm'] and r['bak'] <= 1, 'styrt for hånd, 60 s i bakgrunnen: roret er fortsatt spillerens', r)
        r = await leg(0); await pg.wait_for_timeout(2000)
        q = await pg.evaluate("""() => new Promise(res => { let m = 0, p = {...S.boat.pos}, t = Date.now(), t0 = t, s0 = {...p}; const iv = setInterval(() => { const n = Date.now(), d = dist(p, S.boat.pos); m = Math.max(m, d / Math.max((n - t) / 1000, 0.5)); p = {...S.boat.pos}; t = n;
          if (n - t0 > 8000){ clearInterval(iv); res({maks_km_s:+m.toFixed(4), snitt_km_s:+(dist(s0, p) / ((n - t0) / 1000)).toFixed(4)}); } }, 1000); })""")
        check(q['maks_km_s'] < 2 * q['snitt_km_s'] and q['snitt_km_s'] > 0.015, 'våken: hun går jevnt, uten hopp', q)
        check(not errs, 'ingen sidefeil', errs[:3])
        await br.close()

asyncio.run(main())
