"""The page loaded again just as she goes out from the quay on Autonav, as when the player signs in (tilbakemelding #520, Sandshamn): she goes
on along the way out from the berth (core/16b-dyn.js dynAuto, the way out laid again from the berth she left; core/05-vessels.js sail, the
minute caught up begins at the harbour's point). Before, the line was drawn from where she lay straight to the route's first point, and she
turned in circles by the quay. For each place the way out is sailed once without a break, and then with the page loaded again:
  while the lines come in and the cast-off minute is caught up; 3 m off the berth with no time away; 3 m off the berth with a minute away;
  10 m off the berth with no time away
How much she turns in the 75 s after (real seconds, the boat model each frame) is never over 60 degrees more than in the whole way out without
a break, and she touches neither land nor quay more than then.
KYST_LITE=1 python3 tests/utkaiinnlogg.py [name of a harbour ...] (KYST_BAAT=<type>, the boat; default Husøy, and Sandshamn where the build has the
whole coast). Prints OK or FEIL lines."""
import asyncio, os, sys
from _env import GAME, boot
from playwright.async_api import async_playwright

READY = "typeof SIMREADY !== 'undefined' && SIMREADY"
SET = """async ([q, type]) => { TAB.held = true; WX_FORCE = {w:3, d:180};
  const pt = PORTS.find(p => p.name === q && p.mottak && !p.rorbu) || PORTS.find(p => p.name === q && !p.rorbu); if (!pt) return {none:true};
  const b = S.boat; S.tut = 0; S.intro = true; S.boatName = S.boatName || 'Prøven'; S.settings.autoOn = false; S.me = S.cur; S.sleep = S.rest = null; S.energy = 100; S.t = Math.max(S.t, 900);
  if (type && type !== b.type){ b.type = type; if (!S.owned.includes(type)) S.owned.push(type); applyVessel(); }
  await mapNeed(pt.p, 8); dock(pt.id); S.jobs = []; b.landQ = null; b.fuel = BOAT.fuelCap; S.crew.length = 0;
  let g = null; for (let r = 2; r <= 7 && !g; r += 0.5) for (let k = 0; k < 24 && !g; k++){ const a = k * Math.PI / 12, c = {x:pt.p.x + Math.sin(a) * r, y:pt.p.y - Math.cos(a) * r}; try { if (!isLand(c) && depthF(c) > 15 && coastDist(c) > 0.2) g = c; } catch (e){} }
  if (!g) return {err:'no water'}; const R = await leiaRoute({x:pt.p.x, y:pt.p.y}, g, pt.id, null); if (R.why) return {err:R.why[0]};
  S.plan = {wps:R.wps.map(w => ({...w})), idx:0, speed:BOAT.vcruise, returning:false, depAt:null, unsafe:R.wps.map(() => false)};
  return {ok:depart(), st:b.status, type:b.type}; }"""
# secs real seconds of the game's own loop (ui/08-actions.js tick) without its clock; stops once she has gone cut metres
RUN = """async ([secs, cut]) => { TAB.held = true; WX_FORCE = {w:3, d:180}; const b = S.boat, h0 = (b.hits || []).length; let turn = 0, hd = null, len = 0, p0 = null, land = 0, acc = 0;
  for (let i = 0; i < secs * 4; i++){ for (let w = 0; !simAreaReady() && w < 500; w++){ await mapNeed(b.pos, 4); await new Promise(r => setTimeout(r, 10)); }
    if (S.plan && S.plan.replan) await new Promise(r => setTimeout(r, 20));
    dynTick(0.25); acc += 0.25 * simRate() / 60; while (acc >= 1){ step(); acc -= 1; }
    if (!S.plan) break; if (b.status !== 'sailing') continue;
    if (hd !== null) turn += Math.abs(dynAng(hd, b.heading)); hd = b.heading; if (p0) len += dist(p0, b.pos) * 1000; p0 = {x:b.pos.x, y:b.pos.y}; if (isLand(b.pos)) land++;
    if (cut && len >= cut) break; }
  return {turn:Math.round(turn * 57.3), len:Math.round(len), land, hits:(b.hits || []).length - h0, st:b.status}; }"""
# the game saved now, as if ago seconds before the page is loaded again; the page itself saves no more
SAVE = """ago => { save(); const k = 'kystfiske_v2', o = JSON.parse(localStorage.getItem(k)); o.lastReal = Date.now() - ago * 1000; localStorage.setItem(k, JSON.stringify(o)); TAB.lost = true; }"""
CASES = [('while the lines come in', 0, 11), ('3 m off the berth', 3, 0), ('3 m off the berth, a minute away', 3, 11), ('10 m off the berth', 10, 0)]
TYPE = os.environ.get('KYST_BAAT')
FAIL = []
def check(ok, what, info=''):
    print(('OK ' if ok else 'FEIL ') + what + ' ' + str(info), flush=True)
    if not ok: FAIL.append(what)

async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(); errs = []
        for name in sys.argv[1:] or ['Husøy', 'Sandshamn']:
            base = None
            for what, cut, ago in [(None, 0, 0)] + CASES:
                ctx = await br.new_context(); pg = await ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)[:300])); await boot(pg)
                s = await pg.evaluate(SET, [name, TYPE])
                if s.get('none') or not s.get('ok'):
                    print('not in this build' if s.get('none') else 'FEIL no departure', name, s); await ctx.close(); break
                if what is None: base = await pg.evaluate(RUN, [90, 0]); print(name, s['type'], 'without a break', base); await ctx.close(); continue
                if cut: await pg.evaluate(RUN, [60, cut])
                await pg.evaluate(SAVE, ago); await pg.reload(); await pg.wait_for_function(READY, timeout=240000)
                r = await pg.evaluate(RUN, [75, 0])
                check(r['turn'] <= base['turn'] + 60 and r['land'] <= base['land'] and r['hits'] <= base['hits'] and r['st'] == 'sailing' or r['st'] == base['st'] == 'idle' and r['turn'] <= base['turn'] + 60, name + ': the page loaded again ' + what, r)
                await ctx.close()
        check(not errs, 'no page errors', errs); await br.close()
    print('FAIL ' + str(len(FAIL)) if FAIL else 'ALL OK')
asyncio.run(main())
