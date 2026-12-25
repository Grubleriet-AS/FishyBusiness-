"""The kg-an-hour line answers the haill (tilbakemelding #1606, 20.12.2026): the line over the catch cards (ui/05j-catchfeed.js) was the
kilos an hour since the boat came to the place (S.fsess), so a haill switched on after hours on the same place moved it only a little,
and a player saw no change in the figure after switching on 100 % or 200 %. Now the line starts over when a haill is switched on while
fishing: it says what the place gives with the luck aboard. A haill switched on before the place keeps the session's own count.
No 3D view is drawn (no3d): the figure is looked at, not the picture, and a test in none of tests/run.py's lists on the working branch
is run with 3D by the gate, where one frame can hold the page for longer than the feed's own clock (400 ms) and the waits here."""
from _env import boot, GAME
import asyncio, json
from playwright.async_api import async_playwright


def check(c, what, data=None):
    print(('OK   ' if c else 'FEIL ') + what + ('' if c or data is None else '  ' + json.dumps(data, ensure_ascii=False)[:500]), flush=True)


# three hours on the place at 30 kg an hour, then the haill on
START = """() => { S.tut = 0; S.boat.status = 'fishing'; S.haill = null; S.fsess = {x:S.boat.pos.x, y:S.boat.pos.y, t0:S.t - 180, kg:90};
  return 1; }"""
HAILL = """() => { giveHaill('haill'); return useHaill('haill') ? 1 : 0; }"""
# an hour later with the haill aboard: 60 kg more (the figure as the line shows it, read with the feed's own tick)
HOUR = """() => { S.boat.status = 'fishing'; S.t += 60; S.fsess.kg += 60; return 1; }"""
RATE = """() => { const e = document.getElementById('catchFeed'), m = e && e.textContent.match(/(\\d+) kg\\/[th]/); return m ? +m[1] : (e ? e.textContent : null); }"""


async def step(pg, js):
    """Sets the state and reads the line once the feed's own tick has drawn it anew (the page is busy in SwiftShader, so a fixed wait read
    the line from the step before)."""
    await pg.evaluate("() => { const e = document.getElementById('catchFeed'); if (e) e.innerHTML = ''; return 1; }")
    await pg.evaluate(js)
    try:
        await pg.wait_for_function("() => /\\d+ kg\\/[th]/.test((document.getElementById('catchFeed') || {}).textContent || '')", timeout=8000)
    except Exception:
        pass
    await pg.wait_for_timeout(400)
    return await pg.evaluate(RATE)


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        pg = await b.new_page(viewport={'width': 800, 'height': 1280}, has_touch=True)
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg, GAME + ('' if 'no3d' in GAME else ',no3d'))
        await pg.wait_for_timeout(1500)
        r0 = await step(pg, START)
        check(r0 == 30, 'før haillen: 30 kg/t på plassen', {'r0': r0})
        check(await pg.evaluate(HAILL) == 1, 'haillen er aktivert')
        await pg.wait_for_timeout(1500)
        r1 = await step(pg, HOUR)
        check(isinstance(r1, int) and r1 >= 55, 'en time etter haillen viser linja det plassen gir med haillen (60 kg/t, ikke snittet 38)', r1)
        # another boat in the fleet sets a record in the same moment, before the feed's next tick: the core works that boat with S.fsess bound to
        # hers (onVessel), and the record draws the feed at once. The switch must not be taken as hers (Codex on #887)
        await pg.evaluate("() => { S.haill = null; return 1; }"); await pg.wait_for_timeout(1000)
        await step(pg, START)
        await pg.evaluate("""() => { giveHaill('haill'); useHaill('haill'); const fs = S.fsess; S.fsess = {x:fs.x + 5, y:fs.y, t0:S.t - 60, kg:5}; catchRec('torsk', 3); S.fsess = fs; return 1; }""")
        await pg.wait_for_timeout(1500)
        r3 = await step(pg, HOUR)
        check(isinstance(r3, int) and r3 >= 55, 'en rekord på en annen båt i samme øyeblikk: linja starter fortsatt på nytt for båten du følger', r3)
        # a new place with the haill aboard from before: the session's own count, as before
        r2 = await step(pg, """() => { S.boat.status = 'fishing'; S.fsess = {x:S.boat.pos.x, y:S.boat.pos.y, t0:S.t - 120, kg:100}; return 1; }""")
        check(r2 == 50, 'ny plass med haillen om bord fra før: snittet på plassen (50 kg/t)', r2)
        check(not errs, 'ingen sidefeil', errs[:3])
        await b.close()

asyncio.run(main())
