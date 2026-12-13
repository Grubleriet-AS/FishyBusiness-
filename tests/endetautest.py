"""Tilbakemelding #1127 (13.12.2026): nets set from a sjark on deep water. Before the first net the end line goes down (g.lead,
core/10-gear.js endLines: about 60 m a minute, 23 minutes on 700 m), and the boat lies at 0.3 knots meanwhile. The status line said
only «Setter 0/10» the whole time, and the 3D view showed the net with its floats going over the stern, so the counter at 0 looked
like a hang. Now the status line says the end line is going down and for how long, and the 3D view shows the rope alone until the
first net goes (as the autoline's setting already did, drawAutoSet).
  1 the status line and the action bar while the end line goes down: «endetau», the minutes left of it, the counter at 0
  2 the 3D view: no floats or mesh go over the stern while the end line goes down (KST.aSet 0, the count the autoline's setting has), and they do when the nets go
  3 after the end line: the status line is as before, and the set finishes with all the nets in the sea
3D (GAME3D_MIN): run alone. Prints OK or FEIL."""
from _env import GAME3D_MIN, boot
import asyncio
from playwright.async_api import async_playwright

def check(ok, what, extra=''):
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + str(extra)) if extra else ''))

# a sjark on the grounds with one hand and ten nets, the set started eastwards; the end line as on 700 m (endLines, the game's own number)
SETUP = """async () => { S.tut = 0; S.settings.autoOn = false; const b = S.boat; b.type = 'sjark'; applyVessel(); b.fuel = BOAT.fuelCap;
  S.crew = [Object.assign(genCrew(), {bi:false, off:false})]; S.me = S.cur; S.pgear = newPGear(); S.pgear.kits.n = 2; S.sets = []; S.hold = [];
  S.pgear.nets.push({id:'n1127', mesh:180, n:10, cond:1, max:0.95}); S.equip.garnhaler = true;
  const g0 = GROUNDS.find(g => !isLand(g.p) && depthF(g.p) > 20).p; await mapNeed(g0, MAPD.simR);
  b.status = 'idle'; b.port = null; b.pos = {...g0}; b.heading = 1.2; b.gop = null; b.rig = 'garn'; b.deckStop = false; S.plan = null;
  const why = startSet('garn', {nid:'n1127'}, 0, 1.2), g = b.gop; if (g) g.lead = endLines('set', 'garn', 700);
  return {why, lead:g && g.lead, n:g && g.n}; }"""
TEXT = """() => { const g = gopText(); return g && {lg:g[0], sh:g[2], lgEn:g[1], shEn:g[3]}; }"""

async def frames(pg, n=3):
    for _ in range(n): await pg.evaluate("new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))")

async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        pg = await br.new_page(viewport={'width': 1280, 'height': 800}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg, GAME3D_MIN)
        await pg.wait_for_function("G3.isActive()", timeout=120000); await pg.wait_for_timeout(2000)
        R = await pg.evaluate(SETUP); print('  settingen:', R)
        # 1 the status line while the end line goes down
        t = await pg.evaluate(TEXT); print('  tekst:', t)
        check(R['why'] is None and R['lead'] and R['lead'] > 15 and t and 'endetau' in t['lg'] and 'endetau' in t['sh'] and '0/10' in t['sh']
              and 'end line' in t['lgEn'] and 'end line' in t['shEn'] and ' min' in t['sh'],
              'statuslinja sier at endetauet går ned og hvor lenge, mens telleren står på 0/10', t)
        # 2 the 3D view while the end line goes down: the rope alone
        await frames(pg, 4); u = await pg.evaluate("({u:G3._debug.kitStat.aSet, lead:S.boat.gop && S.boat.gop.lead})")
        check(u['u'] == 0 and u['lead'] > 0, '3D: bare tauet går over hekken mens endetauet går ned, ikke garnet med flottørene', u)
        # 3 the nets go: the floats in 3D, the status line as before, and the set finishes
        await pg.evaluate("(() => { S.boat.gop.lead = 0; })()"); await frames(pg, 4)
        u2 = await pg.evaluate("G3._debug.kitStat.aSet"); t2 = await pg.evaluate(TEXT)
        check((u2 or 0) > 0 and 'endetau' not in t2['lg'] and 'endetau' not in t2['sh'] and t2['sh'].startswith('Setter ') and '/10' in t2['sh'],
              'når garna går: garnet med flottørene i 3D, og statuslinja som før', {'aSet':u2, 'tekst':t2})
        done = await pg.evaluate("(() => { for (let i = 0; i < 60 && S.boat.gop; i++) step(); const s = (S.sets || []).find(x => x.kind === 'garn'); return {gop:!!S.boat.gop, n:s && s.n}; })()")
        check(not done['gop'] and done['n'] == 10, 'settingen blir ferdig med alle ti garna i sjøen', done)
        check(not errs, 'ingen sidefeil', errs[:3])
        await br.close()

asyncio.run(main())
