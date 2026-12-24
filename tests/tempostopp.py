"""The admin pace and a page that stalls (klynge:b281b958, regresjon #940, 24.12.2026). At the pace of 30 every page stall over six
seconds went the way of time away (ui/08-actions.js tick), which counts real time at the base rate: ticks 7 s apart moved the clock by
nothing, and a stall of 110 s was eleven minutes away, so the landing in it ended under the card «Mens du var borte» and the guide
stood without its tip. The pace is stepped, never caught up. At the base rate a long stall is time away as before.

Checks: the clock and the guide's landing note step after ticks 7 s apart and after one stall of 110 s at pace 30, and the stall of
110 s at pace 1. Without 3D. Ends with the page errors."""
from _env import BASE, SEED
import asyncio
from playwright.async_api import async_playwright

GAME_EN = BASE + 'index-en.html?site=com#no3d,qfix,bw0,ro0' + (',seed=' + SEED if SEED != '0' else '')
# the guide at its landing note step, the crane at work on 60 kg at the plant. All in one go, and the page's own ticks held (TAB.held)
SETUP = """mult => { TAB.held = true; S.mult = mult; acc = 0; const b = S.boat, pt = portById(tutLand());
  for (const q of TSTEPS){ if (q.id === 'slip') break; tutMark(q.id); }
  b.status = 'port'; b.port = pt.id; b.berth = 'main'; b.pos = {x:pt.p.x, y:pt.p.y}; S.plan = null;
  S.hold = [{sp:'torsk', kg:60, size:2, q:0.95, t:S.t, bled:true}]; return startLanding(false) && S.boat.land.until - S.t; }"""
# n ticks, each after a stall of s seconds; what the clock did and what the player sees
STALL = """([n, s]) => { const t0 = S.t; TAB.held = false; for (let i = 0; i < n; i++){ lastWall = Date.now() - s * 1000; tick(); } TAB.held = true;
  tutUpdate(); return {min:S.t - t0, land:!!S.boat.land, step:(tutStep() || {}).id, card:!$('modal').hidden, tip:$('tip').hidden ? '' : $('tipText').textContent}; }"""


def check(ok, what, extra=''):
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + str(extra)) if extra else ''))


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        errs = []
        for mult, n, s, lo, hi, what in ((30, 6, 7, 120, 135, 'pace 30, six ticks 7 s apart'), (30, 1, 110, 325, 340, 'pace 30, one stall of 110 s'),
                                         (1, 1, 110, 10, 12, 'pace 1, one stall of 110 s is time away')):
            ctx = await b.new_context(viewport={'width': 800, 'height': 1280}, has_touch=True); pg = await ctx.new_page()
            pg.set_default_timeout(120000); pg.on('pageerror', lambda e: errs.append(str(e)))
            await pg.goto(GAME_EN); await pg.wait_for_selector('#ltEnv'); await pg.wait_for_timeout(2200); await pg.click('#ltEnv')
            await pg.wait_for_selector('#ltGo.on'); await pg.click('#ltGo'); await pg.wait_for_selector('#stGo', state='visible')
            await pg.evaluate("document.querySelector('#startPick .st-it[data-id=vangshamn]').click()"); await pg.click('#stGo')
            await pg.wait_for_selector('#obGo', state='visible'); await pg.wait_for_timeout(500); await pg.click('#obGo')
            await pg.wait_for_function("SIMREADY && simAreaReady() && document.getElementById('modal').hidden"); await pg.wait_for_timeout(500)
            dur = await pg.evaluate(SETUP, mult); r = await pg.evaluate(STALL, [n, s])
            check(lo <= r['min'] <= hi, what + ': the clock went as far as it should (landing %s min)' % dur, r['min'])
            if mult > 1: check(not r['land'] and not r['card'] and r['step'] == 'slip' and r['tip'].startswith('The catch is landed'), what + ': the landing is done, no card, and the guide shows the way on', r)
            else: check(r['card'] == (not r['land']), what + ': the card shows as before when the landing ended in it', r)
            await ctx.close()
        print(errs)
        await b.close()

asyncio.run(main())
