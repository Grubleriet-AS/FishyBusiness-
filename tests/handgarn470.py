"""The nets hauled by hand on the skiff (view3d/10-gear.js drawGearOp, the hand path; tilbakemelding #470, 09.12.2026): as the net
comes in over the rail, the fish drawn in its meshes follow the catch the set holds, a little thicker so it reads at a glance (haulFish's
3x), not a fish in nearly every row of meshes. Before the fix every row (an eighth of the stretch from the rail to the sea, about 0.3 m
of net) had the chance haulFish gives per metre, times three again: some 30x the real fish per metre.
Reads G3._debug.kitStat (hRows, hFish, hRowM, hP) over a number of frames. Pictures: handgarn_staaende.png and handgarn_liggende.png.
Prints OK or FEIL."""
from _env import GAME3D_MIN, boot
import asyncio
from playwright.async_api import async_playwright


def check(ok, what, extra=''):
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + str(extra)) if extra else ''))


# 10 cod (30 kg) on a string of 6 nets with 2 hauled: 4 nets left, 120 m (haulFish counts 30 m a net), 0.083 fish a metre
SET = """(() => { const b = S.boat, g = GROUNDS[0].p; S.t = Math.round((Date.UTC(2027, 5, 12, 11) - EPOCH) / 6e4); b.type = 'skiff'; applyVessel(); G3.vesselChanged();
  S.me = S.cur; b.rig = 'garn'; S.equip.garnhaler = false; S.equip.linehaler = false; S.equip.teinehaler = false;
  b.status = 'fishing'; b.port = null; b.deckStop = false; b.deckEnd = null; S.hold = []; b.pos = {x:g.x, y:g.y}; b.heading = 0.4; b.v = 0; b.fishUntil = S.t + 600; S.plan = null; S.mult = 0;
  S.sets = [{id:'h470', kind:'garn', n:6, a:{x:g.x, y:g.y}, b:{x:g.x + 0.5, y:g.y}, tSet:S.t - 600, acc:{torsk:{kg:30, n:10}}, dead:0, cond:1}];
  b.gop = {op:'haul', kind:'garn', sid:'h470', n:6, done:2, prog:0.4, a:{x:g.x, y:g.y}, b:{x:g.x + 0.5, y:g.y}, kg:0, rel:0, dead:0, hooksPer:0};
  const c = G3._debug.cam; c.helm = false; c.dist = 4.5; c.pitch = 0.35; c.yaw = -1.2; })()"""


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        pg = await br.new_page(viewport={'width': 800, 'height': 1280}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg, GAME3D_MIN)
        await pg.wait_for_function("G3.isActive()", timeout=90000); await pg.wait_for_timeout(2000)
        await pg.evaluate(SET); await pg.wait_for_timeout(1500)
        # the rows move in with the net (a new set of hashes each eighth): sum over the frames, one sample a frame
        rows = fish = 0; rowM = hp = 0; frames = 0; last = -1
        # (the simulation ends the haul it is handed after a few frames on the skiff: it is set again then, the same catch)
        for _ in range(600):
            k = await pg.evaluate("(() => { const K = G3._debug.kitStat, g = S.boat.gop; return {n:K.hN, r:K.hRows, f:K.hFish, m:K.hRowM, p:K.hP, op:g && g.op}; })()")
            if k['op'] != 'haul':
                await pg.evaluate(SET); last = -1; await pg.wait_for_timeout(300); continue
            if last != -1 and k['n'] != last and k['r'] is not None:
                frames += 1; rows += k['r']; fish += k['f']; rowM = k['m']; hp = k['p']
            last = k['n']
            if frames >= 40: break
            await pg.wait_for_timeout(120)
        real = 10 / (4 * 30)   # fish a metre on what is left of the string
        dens = fish / max(1, rows) / max(1e-6, rowM or 0)
        print('frames', frames, 'rows', rows, 'fish', fish, 'rowM', round(rowM or 0, 3), 'haulFish p', round(hp or 0, 3), 'fish/m drawn', round(dens, 3), 'real', round(real, 3))
        check(frames >= 20 and rows > 0, 'garnet hales for hånd på skiffen, og radene av masker telles', (frames, rows))
        check(dens <= real * 4, 'fisken i garnet som hales for hånd er høyst fire ganger den ekte tettheten (ikke fisk i nesten hver rad, #470)', (round(dens, 3), round(real, 3)))
        check(fish > 0, 'det synes fortsatt fisk i garnet når settet har fangst', fish)
        await pg.screenshot(path='handgarn_staaende.png', type='png')
        await pg.set_viewport_size({'width': 1280, 'height': 800}); await pg.evaluate(SET); await pg.wait_for_timeout(2500)
        await pg.screenshot(path='handgarn_liggende.png', type='png')
        gerr = await pg.evaluate("G3._debug.glErr()")
        check(gerr == 0, 'ingen GL-feil', gerr)
        print('errors:', errs[:5])
        await br.close()


asyncio.run(main())
