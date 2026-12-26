"""The end lines on deep water (tilbakemelding #1729): over 150 m the end lines run to the bottom before the string goes out (endLines and
g.lead, core/10-gear.js), up to ten game minutes with the boat lying still. All that time the screen said «Setter line 0/3» beside a bar at
nothing, so the player saw a set that had stopped. Now the status strip, the box and the action bar say that the end lines are on their
way down (or up, on a haul), and for how long. What the simulation does is as before. Set and hauled from the game's own functions, the
depth held at 240 m, then 72 m, where there are no end lines to wait for.
No 3D view is drawn (no3d): it is the numbers and the words that are looked at, and a test in none of tests/run.py's lists on the working
branch is run with 3D by the gate, where one frame can hold the page for seconds."""
import asyncio, os
os.environ.setdefault('KYST_LITE', '1')
from playwright.async_api import async_playwright
from _env import *

PREP = """()=>{ const b = S.boat, q = P(69.40, 17.20); S.lang = 'no'; S.plan = null; S.sets = []; S.hold = []; S.crew = []; S.energy = 90; b.type = 'sjark'; applyVessel();
  b.fuel = BOAT.fuelCap; b.rig = 'line'; b.status = 'idle'; b.port = null; b.anch = null; b.gop = null; b.drv = null; b.pos = {...q}; b.heading = 0;
  S.equip.linehaler = true; S.pgear = newPGear(); S.pgear.kits.n = 2; Object.assign(S.pgear.lines.hyse, {n:2, baited:2, bt:{makrell:2}});
  window.ruBlockMsg = () => null; window.fjordLimits = () => null; window.isLand = () => false; window.legClear = () => true; }"""
SAY = """(d)=>{ renderHud(); renderActs(); const g = S.boat.gop, t = g && gopText(); return g ? {lead:g.lead, done:g.done, prog:g.prog, no:t[0], en:t[1], sno:t[2], sen:t[3], x:S.boat.pos.x, y:S.boat.pos.y,
  hud:document.body.innerText.includes(t[0]) || document.body.innerText.includes(t[2])} : null; }"""

def ok(v): return 'OK  ' if v else 'FEIL'

async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        for W, H in ((800, 1280), (1280, 800)):
            pg = await (await br.new_context(viewport={'width':W, 'height':H})).new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
            await boot(pg, GAME + ('' if 'no3d' in GAME else ',no3d')); await pg.evaluate("mapNeed(P(69.40, 17.20), MAPD.simR)"); await pg.evaluate(PREP); tag = f'{W}x{H}: '
            why = await pg.evaluate("()=>{ window.depthF = () => 240; return startSet('line', {lk:'hyse', n:2}, 0, 0); }")
            a = await pg.evaluate(SAY)
            print(ok(why is None and a and a['lead'] > 5), tag + 'on 240 m the end lines go first', why, a and a['lead'])
            print(ok('Endetauene går ned' in a['no'] and 'Endetau ned' in a['sno'] and 'end lines' in a['en'].lower() and str(a['lead']) in a['no']), tag + 'the text says the end lines go down, with the minutes', a['no'], '|', a['en'], '|', a['sno'], '|', a['sen'])
            print(ok(a['hud']), tag + 'and it stands on the screen')
            b = await pg.evaluate("()=>{ for (let i = 0; i < 60 && S.boat.gop && S.boat.gop.lead > 0; i++) step(); step(); return (" + SAY + ")(); }")
            print(ok(b and b['prog'] > 0 and b['no'].startswith('Setter line 0/2')), tag + 'then the line goes out and is counted as before', b and b['no'])
            c = await pg.evaluate("()=>{ for (let i = 0; i < 200 && S.boat.gop; i++) step(); const s = S.sets[0]; S.boat.status = 'idle'; S.boat.pos = {...s.a}; s.depth = 240; const w = startHaul(s.id, false, 0); return Object.assign({w:w && w[0]}, (" + SAY + ")()); }")
            print(ok('Endetauene kommer opp' in (c.get('no') or '') and 'Endetau opp' in c['sno']), tag + 'hauling, the end lines come up first', c.get('w'), c.get('no'), '|', c.get('en'))
            await pg.evaluate(PREP); d = await pg.evaluate("()=>{ window.depthF = () => 72; startSet('line', {lk:'hyse', n:2}, 0, 0); return (" + SAY + ")(); }")
            print(ok(d['lead'] == 0 and d['no'].startswith('Setter line 0/2')), tag + 'on 72 m the line goes straight out, as before', d['no'])
            print(ok(not errs), tag + 'side errors', errs)
        await br.close()
asyncio.run(main())
