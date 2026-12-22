"""A manual route from Finnsnes must warn on shoals. A clear one must actually sail, fish and return."""
import asyncio
import json

from playwright.async_api import async_playwright, TimeoutError
from _env import boot, ROUTES

# The old trip crossed a shoal between its first two points. For the sail, go
# 1.8 km north and 0.4 km west instead, outside the harbour's exemption from depth checks.
with open(ROUTES) as routes:
    SHOAL = json.load(routes)['4'][:2]
GROUND = {'x': 867.3466, 'y': 364.3926}


async def plot(pg, points, *, retrace=False):
    await pg.evaluate("""([points, retrace]) => {
        const home = portById('finnsnes').p;
        S.settings.autoOn = false;
        S.draft = points.map((p, i) => ({...p, port:null, fish:i === points.length - 1 ? 1 : 0}));
        if (retrace) S.draft.push({...S.draft[0], fish:0});
        S.draft.push({x:home.x, y:home.y, port:'finnsnes', fish:0});
        routeChanged();
        renderPanel();
        document.body.classList.add('drawer');
    }""", [points, retrace])
    # A leg awaiting its map pack is provisionally shown as clear.
    await pg.wait_for_function("S.draft.every((w,i) => legReady(i ? S.draft[i-1] : S.boat.pos, w))", timeout=15000)


async def check(pg, condition, message, timeout=10000, *, arg=None):
    try:
        await pg.wait_for_function(condition, timeout=timeout, arg=arg)
    except TimeoutError:
        state = await pg.evaluate("""() => [S.t, S.boat.status, S.boat.port, S.plan?.idx,
            document.querySelector('#modal:not([hidden]) h3')?.textContent]""")
        print('FEIL', message, state)
        return False
    print('OK  ', message)
    return True


async def trip(pg):
    await boot(pg)
    await pg.wait_for_function('G3.isActive()', timeout=40000)
    await pg.click('#miniPlot')
    await pg.wait_for_function("document.body.classList.contains('vplot')")
    start = pg.locator('#panel [data-act=start]')

    # The direct leg from the second point back to Finnsnes cuts the coast (step 268).
    # Keep the blocked route as a separate check, then retrace the outbound legs for the shoal warning.
    await plot(pg, SHOAL)
    if not await check(pg, """estimate().bad === 2 && document.querySelector('#panel [data-act=start]').disabled
            && !S.plan && S.boat.status === 'port'""", 'the direct return over land blocks departure'):
        return
    await plot(pg, SHOAL, retrace=True)
    if not await check(pg, "estimate().bad < 0 && draftHazards().some(h => h.unsafe)",
                       'the same shoal on a route with no land crossing'):
        return
    await start.click()
    if not await check(pg, """document.querySelector('#modal:not([hidden]) #hzGo') &&
            !S.plan && S.boat.status === 'port' && S.boat.port === 'finnsnes'""",
            'the shallow-water warning keeps the boat at Finnsnes'):
        return
    await pg.click('#modal [data-close]')

    await plot(pg, [GROUND])
    if not await check(pg, "estimate().bad < 0 && draftHazards().every(h => !h.unsafe)",
                       'both legs to the fishing ground and back are clear'):
        return
    await start.click()
    if not await check(pg, "S.plan && S.boat.status !== 'port'", 'Cast off starts the trip'):
        return

    # Let the game clock move the boat. A status alone is not proof of movement
    # and a fishing stop can be a wait without jigging. A catch is not guaranteed.
    await pg.evaluate('S.mult = 30')
    if not await check(pg, "S.boat.status === 'sailing' && dist(S.boat.pos, portById('finnsnes').p) > 0.1",
                       'sailed more than 100 m from the quay', 30000):
        return
    await pg.evaluate('S.mult = 90')
    # Leaving the harbour can add a waypoint before the requested ground.
    if not await check(pg, """ground => S.boat.status === 'fishing' && fishEffort() > 0 &&
            S.fsess && S.t > S.fsess.t0 && dist(S.fsess, ground) < 0.3""", 'jigging at the plotted ground', 30000, arg=GROUND):
        return
    await pg.evaluate('S.mult = 180')
    await check(pg, """S.boat.status === 'port' && S.boat.port === 'finnsnes' &&
            dist(S.boat.pos, portById('finnsnes').p) < 0.01 && !S.plan""", 'moored back at Finnsnes', 60000)


async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(args=['--disable-gpu-compositing'])
        pg = await browser.new_page(viewport={'width': 390, 'height': 760})
        errors = []
        pg.on('pageerror', lambda e: errors.append('ERR ' + str(e)))
        try:
            await trip(pg)
            # tests/run.py checks the compact port status and the page error list.
            print('end', await pg.evaluate('JSON.stringify({st:S.boat.status, port:S.boat.port, acts:DOCK.text()})'))
        finally:
            print(errors)
            await browser.close()


asyncio.run(main())
