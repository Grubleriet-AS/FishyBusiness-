"""«Kjør dit» asked twice (05f-turer.js turSail; klynge:1a1b8eef, regresjon #166): the way asked for last is the one she takes.
A search for a way runs for seconds, longer on a slow phone. Asked for one place and then another, and stopped after the second way
was found, the first search could land late and set her off on the old way without anyone asking (kapplopshot on GitHub's machines,
07.12.2026: the race's way to Bergen was replaced by a tow's way to Egersund after the boat had stopped; the chart then showed the leg as a
straight line). Without 3D, in the harbour the game starts in:
  1. two ways asked for, the first search held back (as on a slow machine) until after the stop: the second way is found and she goes
  2. she is stopped (idle, no plan), and the first search lands after: she stays stopped, no plan; turSail said false for it
  3. one way asked for alone still goes as before
  4. no page errors
python3 tests/turseiltest.py. Prints OK or FEIL lines."""
import asyncio, json
from _env import boot
from playwright.async_api import async_playwright

FAIL = []
def check(ok, what, info=None):
    print(('OK ' if ok else 'FEIL ') + what + ('' if info is None else ' ' + json.dumps(info, ensure_ascii=False)[:600]))
    if not ok: FAIL.append(what)

# two harbours near the one she lies in, the nearest first; the boat in port with a full tank and you aboard
SETUP = """async () => { const b = S.boat, here = portById(b.port) || PORTS[0];
  const near = PORTS.filter(p => p.id !== here.id && p.p && dist(p.p, here.p) > 2).sort((a, c) => dist(a.p, here.p) - dist(c.p, here.p)).slice(0, 2);
  await mapNeed(here.p, 4);
  S.tut = 0; S.settings.autoOn = false; S.me = S.cur; S.sleep = null; S.skip = null; WX_FORCE = {w:3, d:180}; S.plan = null; S.jobs = [];
  b.status = 'port'; b.port = here.id; b.pos = {x:here.p.x, y:here.p.y}; b.v = 0; b.fuel = BOAT.fuelCap; save();
  return {here:here.id, a:near[0] && near[0].id, b:near[1] && near[1].id, an:near[0] && near[0].name, bn:near[1] && near[1].name}; }"""
# leiaRoute held back for the first search only (the slow machine) until the test lets it go (window.__go), every search's end noted
HOLD = """() => { const f = window.leiaRoute; window.__f0 = f; let n = 0; window.__lr = []; const gate = new Promise(z => { window.__go = z; });
  window.leiaRoute = async (...a) => { const k = ++n, r = await f(...a); if (k === 1) await gate; window.__lr.push([k, a[3]]); return r; }; }"""
PL = "() => ({st:S.boat.status, port:S.boat.port, plan:S.plan ? {n:S.plan.wps.length, to:S.plan.wps[S.plan.wps.length - 1].port} : null, lr:window.__lr})"

async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch()
        pg = await (await br.new_context(viewport={'width': 1280, 'height': 800})).new_page()
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg)
        await pg.wait_for_function("typeof SIMREADY !== 'undefined' && SIMREADY && S.boat.status === 'port'", timeout=120000)
        J = lambda js, *a: pg.evaluate(js, *a)
        s = await J(SETUP)
        check(s['a'] and s['b'], 'to havner i nærheten av ' + str(s['here']), s)
        # 1. the first way (to a) held back, the second (to b) asked for while it runs
        await J(HOLD)
        await J("(o) => { window.__r = []; const go = id => turSail(portById(id).p, id).then(v => window.__r.push([id, v])); go(o.a); setTimeout(() => go(o.b), 50); }", s)
        await pg.wait_for_function("S.plan && S.plan.wps.length > 1", timeout=120000)
        a = await J(PL)
        check(a['plan'] and a['plan']['to'] == s['b'], '1. den andre veien (til ' + str(s['bn']) + ') er funnet, og hun går', a)
        # 2. stopped as a player stops her (no plan, lying still), then the first search lands
        await J("() => { S.plan = null; S.boat.status = 'idle'; S.boat.v = 0; window.__go(); }")
        await pg.wait_for_function("window.__lr.length >= 2 && window.__r.length >= 2", timeout=120000); await pg.wait_for_timeout(500)
        b = await J(PL); r = await J("() => window.__r")
        check(b['plan'] is None and b['st'] == 'idle', '2. det første søket som kommer for sent, setter henne ikke i gang på den gamle veien', b)
        check([x for x in r if x[0] == s['a']] == [[s['a'], False]], '2. turSail sier nei for den gamle veien', r)
        # 3. one way alone, as before
        await J("() => { window.leiaRoute = window.__f0; S.plan = null; S.boat.status = 'idle'; S.boat.v = 0; }")
        ok = await J("(o) => turSail(portById(o.a).p, o.a)", s); c = await J(PL)
        check(ok and c['plan'] and c['plan']['to'] == s['a'], '3. én vei alene går som før', c)
        check(errs == [], '4. ingen sidefeil', errs[:3])
        await br.close()
    print('FERDIG', 'FEIL: ' + ', '.join(FAIL) if FAIL else 'alt OK')

asyncio.run(main())
