"""A boat sailing a route while the game is in the background for a minute or two (tilbakemelding #1246, 15.12.2026: an iPhone's
home-screen app put away for 1-2 minutes to answer a message, the sjark under way; back in the game she had not moved, the time away
was not caught up). One clock for everyone (#world): the world's minutes went on, and so must she.

On the world's clock a gap of more than ten game minutes is played with the minute step (catchUp, ui/08-actions.js tick); a shorter one
was stepped with the boat model, which moves her at most twenty seconds a tick (core/16b-dyn.js dynTick): 1-2 real minutes are 6-12
game minutes, so up to ten of them went by with the clock and the boat standing where she was.

Checks, the game's own tick after the page slept 90 s (9 game minutes) with the boat model sailing her on a route at sea:
  1. the clock is on the world's minute again
  2. she has come on as far as 9 minutes at her speed take her (at least 70 % of it; before the fix about a fifth)
  3. she is still sailing the route, and the model has her again on the next tick
  4. no page errors
KYST_LITE=1 python3 tests/bakgrunnseiling.py. Prints OK or FEIL."""
import asyncio, json
from _env import GAME, boot
from playwright.async_api import async_playwright

URL = (GAME if 'no3d' in GAME else GAME.replace('#notut', ',no3d#notut')) + '#world'
bad = []


def check(ok, what, extra=''):
    if not ok: bad.append(what)
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + json.dumps(extra, ensure_ascii=False)) if extra != '' else ''), flush=True)


# at sea off the first fishing field, a route 2.2 km on, at 6 knots; the game's own loop held while she is put there
PUT = """async () => { TAB.held = true; const b = S.boat, c = tutField().p; S.tut = 0; S.settings.autoOn = false; S.me = S.cur; S.sleep = null; S.energy = 100;
  await mapNeed(c, 6); b.status = 'idle'; b.port = null; b.pos = {x:c.x, y:c.y}; b.v = 0; b.dyn = null; b.fuel = BOAT.fuelCap; b.anch = null;
  const end = {x:c.x + 1.8, y:c.y - 1.2, fish:0}; b.heading = Math.atan2(0.9, 0.6); S.plan = {wps:[end], idx:0, speed:6}; b.status = 'sailing';
  S.t = worldT(); DYN.on = true; acc = 0; lastWall = Date.now(); TAB.held = false; return {type:b.type, wclock:WCLOCK.on}; }"""

# the page sleeps 90 s: nothing runs, the world's clock goes on; then the game's own tick, as when the page wakes
SLEEP = """() => { const b = S.boat, p0 = {x:b.pos.x, y:b.pos.y}, t0 = S.t, live0 = dynLive(), v0 = b.v || (b.dyn ? b.dyn.u / KN_MS : 0);
  WCLOCK.off += 90000; lastWall -= 90000; tick(); const t1 = S.t, behind = worldT() - S.t, p1 = {x:b.pos.x, y:b.pos.y};
  lastWall = Date.now() - 250; tick();
  return {live0, v0:+v0.toFixed(2), min:t1 - t0, behind, km:+dist(p0, p1).toFixed(3), st:b.status, plan:!!S.plan, live1:dynLive()}; }"""


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch()
        pg = await br.new_page(viewport={'width': 800, 'height': 1280}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg, URL); await pg.wait_for_timeout(1500)
        await pg.evaluate("document.getElementById('modal').hidden = true")
        r0 = await pg.evaluate(PUT)
        # (a few real seconds with the game's own loop: the model takes her and she gets her way on)
        await pg.wait_for_timeout(6000)
        r = await pg.evaluate(SLEEP)
        want = r['v0'] * 1.852 * r['min'] / 60   # (km at her speed over the minutes the clock went on)
        check(r0['wclock'] and r['live0'] and r['v0'] > 3, 'the boat model sails her on the route before the page sleeps', {**r0, **r})
        check(r['min'] >= 8 and r['behind'] <= 1, 'the clock is on the world\'s minute after 90 s asleep', r)
        check(r['km'] >= 0.7 * want, 'she has come on as far as the minutes take her (%.2f km of %.2f)' % (r['km'], want), r)
        check(r['st'] == 'sailing' and r['plan'] and r['live1'], 'still on the route, and the model has her again', r)
        check(not errs, 'ingen sidefeil', errs[:3])
        await br.close()
    print('FEIL %d' % len(bad) if bad else 'OK alt')

asyncio.run(main())
