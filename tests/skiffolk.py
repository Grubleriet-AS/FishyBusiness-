"""Never more people drawn in a boat worked by hand than are aboard her (tilbakemelding #1682, 21.12.2026: a skiff at sea with one
hand and the player ashore showed two figures while the fish were gutted). The skiff at sea jigging, 220 kg of ungutted fish in the
tub so the deck work is on, in three crews: the player alone, the player and one hand, and one hand with the player ashore
(S.me elsewhere). Per frame the figures drawn on her are counted: the fixed figures of the hand-worked boat (the one at the tiller,
the crew figure, the one at the rail, the hands at the gear: their meshes' vertex buffers read by drawN) and the workers at the deck
work (drawWorker 7 and 8, the things drawn with them, LEMMER.things). Prints OK or FEIL per crew.

  python3 tests/skiffolk.py
"""
from _env import boot, GAME3D_MIN
import asyncio
from playwright.async_api import async_playwright


def check(ok, what, extra=''):
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + str(extra)) if extra != '' else ''))


SET = """((who) => { const b = S.boat, g = GROUNDS[0].p; S.tut = 0; S.settings.autoOn = false;
  b.type = 'skiff'; applyVessel(); G3.vesselChanged(); S.equip = Object.assign(S.equip || {}, {jukse:0}); S.jobs = []; S.cargo = []; b.gop = null; S.plan = null;
  S.settings.gut = true; S.settings.ice = true; S.settings.careAuto = false; S.rest = null; S.sleep = null; S.myJob = null; b.ice = 150; b.fuel = BOAT.fuelCap; b.deckStop = false;
  const hand = () => Object.assign(genCrew(), {bi:false, off:false, fatigue:5, morale:70, job:null});
  S.crew = who === 'me' ? [] : [hand()]; S.me = who === 'crew' ? 'nobody' : S.cur;
  S.hold = [{sp:'torsk', cls:SPECIES.torsk.ref, kg:220, n:70, bled:true, iced:false, hr:Math.floor(S.t / 60), fresh:100, gut:false, hook:true}];
  b.status = 'fishing'; b.port = null; b.pos = {x:g.x, y:g.y}; b.heading = 0.4; b.v = 0; b.fishUntil = S.t + 600; b.rig = 'juksa'; b.gear = true; S.target = 'torsk'; window.jigActive = false;
  const c = G3._debug.cam; c.helm = false; c.pitch = 0.9; c.yaw = 0.3; c.dist = 9; })"""

# the counting: every frame (requestAnimationFrame after the game's) the figures drawn since the last; the fixed figures' meshes get a
# getter on their vertex buffer (drawN reads it once a draw), set again when refreshPeople makes new ones
COUNT = """(() => { const C = window.FIGC = {per:[], n:0, wa:[]}; LEMMER.things = [];
  const tag = (m, k) => { if (!m || m.__fc) return; const pb = m.pb; Object.defineProperty(m, 'pb', {get(){ C.n++; return pb; }, configurable:true}); m.__fc = k; };
  const loop = () => { const SK = G3._debug.SK, ids = new Set((LEMMER.things || []).filter(t => t.i === 7 || t.i === 8).map(t => t.i));
    C.per.push(C.n + ids.size); C.wa.push(workAssign().map(p => (p.c ? 'c' : 'me') + ':' + p.st).join(',')); C.n = 0; LEMMER.things = [];
    if (SK) for (const k of ['skipper', 'crew', 'fisher', 'fisherC', 'setterC']) tag(SK[k], k);
    if (C.per.length < 400) requestAnimationFrame(loop); else LEMMER.things = null; };
  requestAnimationFrame(loop); })()"""


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        pg = await br.new_page(viewport={'width': 640, 'height': 400}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg, GAME3D_MIN)
        await pg.wait_for_function("G3.isActive()", timeout=90000); await pg.wait_for_timeout(3000)
        for who, most in (('me', 1), ('both', 2), ('crew', 1)):
            await pg.evaluate(SET, who); await pg.wait_for_timeout(4000)
            await pg.evaluate(COUNT)
            await pg.wait_for_function("window.FIGC.per.length >= 30", timeout=240000)
            r = await pg.evaluate("(() => { const C = window.FIGC, per = C.per.slice(2); C.per.length = 400; return {max:Math.max(...per), seen:per.filter(n => n > 0).length, n:per.length, wa:[...new Set(C.wa)].slice(0, 4)}; })()")
            gut = any('sloy' in w for w in r['wa'])
            check(gut and r['seen'] > 0, f'{who}: dekksarbeidet går, og noen er tegnet om bord', r)
            check(r['max'] <= most, f'{who}: høyst {most} figur(er) om bord tegnet i én ramme (fikk {r["max"]})', r)
        check(not errs, 'ingen sidefeil', errs[:3])
        await br.close()

asyncio.run(main())
