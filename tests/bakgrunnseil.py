"""A phone's page out of sight for a minute or two while Autonav sails (tilbakemelding #1246): the clock went on to the world's minute
when the page came back, but the boat had stood still, so nothing seemed to have happened. The model that has her in the tick
(core/16b-dyn.js dynTick) moves her twenty seconds at most for one tick, and none for the time the page waited for the account
(TAB.wait, ui/10f-cloud.js cloudWake); only over ten game minutes (100 s) was the time away played. Now the tick has the model move her
all the seconds she was not moved, a minute at a time (ui/08-actions.js).
The sleep is made by moving Date.now on between two ticks, as a frozen page sees it. Checks, on the world's clock, a sjark at 7 knots on a straight leg:
  1. 30, 60 and 90 s asleep: she has gone the way of the whole time (85-115 %), and the clock is the world's
  2. the same when the account is asked first (TAB.wait for three seconds)
  3. five minutes asleep, as before: the whole way
  4. steered by hand, 60 s asleep: the hand still has her (the helm is not left)
  5. awake, eight seconds: she goes on without a jump
  6. every vessel in VESSELS, a way with two turns, the clock in the test's hand: asleep 60 s, 60 s with 5 s of waiting for the account,
     and 15 s (one tick of the model, as before the fix) she ends where she would have been awake (a tick each quarter second), the
     clock on the same minute, and the traffic rules still live (sjvLive); and what the longest such tick takes, the CPU slowed four times
KYST_LITE=1 python3 tests/bakgrunnseil.py. Prints OK or FEIL."""
import asyncio, json
from _env import GAME, boot
from playwright.async_api import async_playwright

# (the chart first: with the wait between «no harbour» and «sailing» a frame could come while she lay in a harbour that was not there)
SETUP = """async hand => { const c = P(69.45, 15.9); await mapNeed(c, 9); const b = S.boat; S.tut = 0; S.lang = 'no'; b.type = 'sjark'; applyVessel(); b.fuel = 400; S.helm = null; b.anch = null; b.port = null; b.dyn = null; b.drv = null;
  const wa = window.__wa || (window.__wa = windAt); windAt = () => 2;   // (no weather in the measure)
  b.pos = {x:c.x, y:c.y}; b.heading = 0; b.v = 7; b.status = 'sailing'; S.draft = [];
  S.plan = {wps:[{x:c.x, y:c.y - 8, port:null, fish:0}], idx:0, speed:7, returning:false};
  if (hand){ S.settings.manual = true; S.plan = null; b.status = 'idle'; helmTake(); }
  window.__c = c; return {st:b.status, land:isLand(c), helm:helmOn()}; }"""
NOW = "() => ({x:S.boat.pos.x, y:S.boat.pos.y, v:S.boat.v, st:S.boat.status, t:S.t, w:worldT(), helm:helmOn(), left:CATCH_LEFT, now:Date.now()})"
# asleep: the clock moves on at once, and no tick comes between (the page is one thread)
SLEEP = """([ms, wait]) => { if (!window.__dn){ window.__dn = Date.now.bind(Date); window.__off = 0; Date.now = () => window.__dn() + window.__off; }
  const r = {x:S.boat.pos.x, y:S.boat.pos.y, now:Date.now()}; window.__off += ms; if (wait){ TAB.wait = true; setTimeout(() => { TAB.wait = false; }, wait); } return r; }"""

# one vessel from the same place and minute, awake or asleep, the page's own ticks kept out (one evaluate); how far apart they end, in metres
FLEET = """async types => { const c = P(69.45, 15.9), dn = Date.now, T0 = dn.call(Date); await mapNeed(c, 12); const b = S.boat, out = {}; let now = T0; Date.now = () => now;
  const run = (type, plan) => { now = T0; b.type = type; applyVessel(); const kn = BOAT.vcruise; S.t = worldT(); acc = worldTf() - S.t; lastWall = now; CATCH_LEFT = 0; TAB.wait = false; S.helm = null; HELM.pace = null; DYN.hold = false; DYN.debt = 0; DYN.line = null;
    b.fuel = BOAT.fuelCap; b.anch = null; b.port = null; b.dyn = null; b.drv = null; b.pos = {x:c.x, y:c.y}; b.heading = 0; b.v = kn; b.status = 'sailing'; S.draft = [];
    const k = kn / 7; S.plan = {wps:[{x:c.x, y:c.y - 0.6 * k, port:null, fish:0}, {x:c.x + 0.4 * k, y:c.y - 1 * k, port:null, fish:0}, {x:c.x + 0.4 * k, y:c.y - 9 * k, port:null, fish:0}], idx:0, speed:kn, returning:false};
    let ms = 0; const go = d => { now += d; const t0 = performance.now(); tick(); ms = Math.max(ms, performance.now() - t0); };
    for (let i = 0; i < 40; i++) go(250); ms = 0; plan(go); go(250); return {x:b.pos.x, y:b.pos.y, st:b.status, t:S.t - worldT(), live:sjvLive(), kn, ms:Math.round(ms), fuel:b.fuel}; };
  const awake = s => go => { for (let i = 0; i < s * 4; i++) go(250); }, m = (p, q) => Math.round(dist(p, q) * 1000);
  try { for (const t of types){ const A = run(t, awake(60)), Z = run(t, go => go(60000)), a15 = run(t, awake(15)), z15 = run(t, go => go(15000));
      const w = run(t, go => { go(10000); TAB.wait = true; for (let i = 0; i < 20; i++) go(250); TAB.wait = false; now += 45000 - 250; go(250); });
      out[t] = {kn:A.kn, vei_m:Math.round(A.kn * 1852 / 3600 * 360), sov60_m:m(A, Z), konto60_m:m(A, w), sov15_m:m(a15, z15), st:[A.st, Z.st, w.st], bak:[Z.t, w.t], live:Z.live && w.live, ms:Z.ms, olje_l:+(Z.fuel - A.fuel).toFixed(2)}; } }
  finally { Date.now = dn; lastWall = Date.now(); S.t = worldT(); acc = 0; } return out; }"""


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
        cdp = await pg.context.new_cdp_session(pg); types = await pg.evaluate("Object.keys(VESSELS)")
        for t in types:
            await cdp.send('Emulation.setCPUThrottlingRate', {'rate': 4 if t == 'sjark' else 1})
            f = (await pg.evaluate(FLEET, [t]))[t]; lim = 25
            check(max(f['sov60_m'], f['konto60_m']) <= lim and f['sov15_m'] <= 10 and set(f['st']) == {'sailing'} and not any(f['bak']) and f['live'] and f['ms'] < 2000, t + ': sov hun 60 eller 15 s, er hun der hun ville vært våken', f)
        await cdp.send('Emulation.setCPUThrottlingRate', {'rate': 1})
        check(not errs, 'ingen sidefeil', errs[:3])
        await br.close()

asyncio.run(main())
