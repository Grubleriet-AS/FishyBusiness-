"""The deck crane follows real time and belongs to the boat she stands on (klynge:6363c4c0, regresjon #676; view3d/09-landing-deck.js
drawCrane). The frames are held for 12 s while the crane starts to unfold: she must be as far as 12 s gives, also when a phone or a test
machine draws few frames. Then another boat with a crane, at sea: folded from her first frames, not in the last boat's pose. Prints OK or FEIL."""
from _env import boot, GAME3D_MIN, models
import asyncio
from playwright.async_api import async_playwright


def check(ok, what, extra=''):
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + str(extra)) if extra != '' else ''), flush=True)


# requestAnimationFrame that can be held: the callbacks wait and go on when it is let loose
HOLD = """(() => { const R = window.requestAnimationFrame.bind(window), Q = []; let held = false;
  window.requestAnimationFrame = f => { if (held){ Q.push(f); return 0; } return R(f); };
  window.__hold = on => { held = on; if (!on) for (const f of Q.splice(0)) R(f); }; })()"""
SET = """(([type, quay]) => { const b = S.boat, g = GROUNDS[0].p; S.tut = 0; S.mult = 0;
  b.type = type; applyVessel(); G3.vesselChanged(); S.jobs = []; S.cargo = []; S.hold = []; b.gop = null; S.plan = null; S.equip = {}; S.pgear = newPGear(); b.rig = 'juksa';
  if (quay){ const q = portById('husoy'); b.status = 'port'; b.port = 'husoy'; b.pos = {...q.p}; b.berth = 'main'; b.shift = b.fueling = b.land = b.after = null; b.moorT = S.t - 60; }
  else { b.status = 'fishing'; b.port = null; b.pos = {x:g.x, y:g.y}; b.heading = 0.4; b.v = 0; b.fishUntil = S.t + 600; } })"""
LOAD = """(() => { S.cargo = [{tur:'t1', kg:1000, no:'proviant', en:'provisions'}]; S.jobs = [{kind:'last', crew:true, h:2, until:S.t + 120, no:'Lasting av proviant', en:'Loading the provisions'}]; })()"""
POSE = """(() => { const C = G3._debug.kitStat.crane, X = G3._debug.kitX('crane'); return C && X ? {a1:C.a1, a2:C.a2, job:C.job, off:Math.abs(C.a1 - X.stow.a1) + Math.abs(C.a2 - X.stow.a2)} : null; })()"""


async def frames(pg, t, n):
    n0 = await pg.evaluate("G3._debug.kitStat.n")
    await pg.wait_for_function("([t, m]) => { const K = G3._debug.kitStat; return K.vt === t && K.n >= m && K.crane; }", arg=[t, n0 + n], timeout=180000)


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        pg = await br.new_page(viewport={'width': 640, 'height': 420}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.add_init_script(HOLD)
        await boot(pg, GAME3D_MIN); await models(pg, 'kyst15', 'kyst21')
        await pg.wait_for_function("G3.isActive()", timeout=90000)
        await pg.evaluate(SET, ['kyst15', True]); await frames(pg, 'kyst15', 4)
        a = await pg.evaluate(POSE); check(a and a['off'] < 0.05, 'kranen står sammenfoldet ved kaia før lastingen', a)
        await pg.evaluate("__hold(true)"); await pg.evaluate(LOAD); await pg.wait_for_timeout(12000); await pg.evaluate("__hold(false)")
        await frames(pg, 'kyst15', 3)
        b = await pg.evaluate(POSE); check(b and b['job'] and b['off'] > 0.6, 'tolv sekunder uten bilder: kranen er kommet så langt som tiden gir', b)
        await pg.wait_for_function("G3._debug.kitStat.crane && G3._debug.kitStat.crane.unf", timeout=300000)
        await pg.evaluate(SET, ['kyst21', False]); await frames(pg, 'kyst21', 1)
        c = await pg.evaluate(POSE); check(c and c['off'] < 0.05, 'en annen båt på sjøen: kranen er foldet sammen fra første bilde', c)
        check(not errs, 'ingen sidefeil', errs[:3])
        await br.close()

asyncio.run(main())
