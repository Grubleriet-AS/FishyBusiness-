"""Never more people drawn in an open boat than there are aboard (tilbakemelding #1682: a skiff with one hand and the player on another of
their boats showed two figures while the catch was gutted). The figures of each frame are counted as they are drawn: those of the boat
itself (view3d/13-instruments.js drawSkiff: at the tiller, on the thwart, at the rail) and those on the deck work (09-landing-deck.js
drawDeck, workers 7 and 8), for the crew alone and with the player aboard. Prints OK or FEIL."""
from _env import boot, GAME3D_MIN
import asyncio, json
from playwright.async_api import async_playwright

bad = []
def check(c, msg, d=None):
    print(('OK   ' if c else 'FEIL ') + msg, '' if c else json.dumps(d, ensure_ascii=False, default=str)[:400], flush=True)
    if not c: bad.append(msg)

SETUP = """(() => { S.tut = 0; S.mult = 0; S.settings.autoOn = false; S.settings.gut = true; S.settings.ice = true;
  S.t = Math.round((Date.UTC(2027, 2, 12, 11) - EPOCH) / 6e4); const b = S.boat, p = P(69.532, 17.926); b.type = 'skiff'; applyVessel(); G3.vesselChanged();
  S.jobs = []; S.cargo = []; S.plan = null; S.rest = null; S.equip = {}; b.rig = 'juksa'; b.gop = null; b.status = 'idle'; b.port = null; b.v = 0; b.pos = {x:p.x, y:p.y}; b.heading = 1.2; })()"""
# n hands, the player aboard or not, the catch ('gut': round in the tub, 'ice': gutted, null: none); a stop for the deck work or fishing on
CASE = """(([n, me, fish, stop]) => { const b = S.boat; S.mult = 0; S.crew = Array.from({length:n}, () => Object.assign(genCrew(), {bi:false, off:false, fatigue:0, traits:[], job:null}));
  S.me = me ? S.cur : 'elsewhere'; b.status = 'fishing'; b.gear = true; b.fishUntil = S.t + 6000; b.deckStop = stop; b.deckEnd = stop ? 'full' : null; b.ice = 100;
  S.hold = fish ? [{sp:'torsk', cls:SPECIES.torsk.ref, kg:60, n:18, bled:true, iced:false, hr:Math.floor(S.t / 60), fresh:100, gut:fish === 'ice', hook:true}] : [];
  return {hands:handsAboard(), work:workAssign().map(p => (p.c ? 'c' : 'me') + ':' + p.st)}; })"""
# (no gear in the sea here, so the hand at the gear, fisherC and setterC, is never drawn)
# the figures of the frames from now on: the boat's clock (rodT) is set once a frame, before any of her people are drawn
SPY = """(() => { const K = G3._debug.SK, F = window.__F = []; let cur = null, rod = K.rodT; LEMMER.log = [];
  const end = () => { if (cur) F.push([...cur, ...LEMMER.log.filter(q => q.idx === 7 || q.idx === 8).map(q => 'deck' + q.idx)]); LEMMER.log.length = 0; };
  Object.defineProperty(K, 'rodT', {configurable:true, get:() => rod, set(x){ rod = x; end(); cur = new Set(); }});
  for (const k of ['skipper', 'crew', 'fisher']){ let v = K[k]; Object.defineProperty(K, k, {configurable:true, get(){ if (cur) cur.add(k); return v; }, set(x){ v = x; }}); }
  // (the people are made anew at the start of the frame, before the clock is set: those reads are the old frame's, so it is closed there)
  let pp = K.pp; Object.defineProperty(K, 'pp', {configurable:true, get(){ if (cur){ end(); cur = null; } return pp; }, set(x){ pp = x; }}); })()"""

async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        pg = await br.new_page(viewport={'width': 480, 'height': 360}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg, GAME3D_MIN); await pg.wait_for_function("G3.isActive()", timeout=240000); await pg.evaluate(SETUP)
        await pg.wait_for_function("geoOf('skiff') && geoOf('skiff').skipperAt && G3._debug.SK && G3._debug.SK.crew", timeout=240000)
        await pg.evaluate("G3.setHelm(false)"); await pg.evaluate(SPY)
        for name, a, want in (('one hand alone, stopped to gut', [1, False, 'gut', True], 1), ('one hand alone, the fish to ice', [1, False, 'ice', True], 1),
                              ('one hand alone, fishing', [1, False, None, False], 1), ('the player alone, stopped to gut', [0, True, 'gut', True], 1),
                              ('the player and a hand, stopped to gut', [1, True, 'gut', True], 2), ('the player and a hand, fishing', [1, True, None, False], 2)):
            info = await pg.evaluate(CASE, a)
            await pg.wait_for_timeout(9000)   # (the walk between the places is over)
            await pg.evaluate("__F.length = 0"); await pg.wait_for_function("__F.length >= 4", timeout=240000)
            F = await pg.evaluate("__F.slice(1)")
            check(all(len(f) == want for f in F), f'{name}: {want} drawn aboard', {'frames': F[:4], **info})
        await pg.evaluate("LEMMER.log = null"); print('sidefeil:', errs[:4]); await br.close()
    print('FEIL: ' + str(len(bad)) if bad else 'OK   alt')
asyncio.run(main())
