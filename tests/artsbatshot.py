"""screenshots of the boats made for certain species or one gear (steg 272: teinekat, juksebat, garnsjark; steg 285a and 285b: snurrevad15 and snurrevad11; tools/boats/<type>.py) in the game,
in both formats (for Jonas; not in run.py): under way from the starboard bow and the port quarter, from the helm, and on the deck
while she fishes with her own gear aboard (pots, jigging reels, nets) and the crew she takes. NIGHT=1: the lanterns (K6) from both
bows and astern instead. After tests/ky15shot.py. First it asks the game whether it draws the Blender model and has the anchors.
    python3 tests/artsbatshot.py teinekat [liggende|staaende]          (pictures artsbat_<type>_<name>_<format>.png in tests/out)"""
import asyncio, os, sys, json
sys.path.insert(0, os.path.dirname(__file__))
from _env import boot, OUT
from playwright.async_api import async_playwright
# distance outside, on the deck; the deck's yaw
CAM = {'teinekat': (11, 7.0, 0.7), 'juksebat': (11, 7.0, 0.7), 'garnsjark': (12, 7.5, 0.7), 'snurrevad11': (12, 7.5, 0.7), 'snurrevad15': (17, 10, 0.75)}
SET = """((a) => { const [t, scene, hour] = a, b = S.boat, V = VESSELS[t]; S.tut = 0; S.mult = 0; S.t = Math.round((Date.UTC(2027, 7, 12, hour) - EPOCH) / 6e4);
  b.type = t; applyVessel(); G3.vesselChanged(); S.boatName = 'Havbris'; S.equip = {}; S.jobs = []; S.cargo = []; b.gop = null; S.hold = []; S.pgear = newPGear(); b.rig = 'juksa';
  if (scene === 'dekk'){ const g = GROUNDS[0].p; S.crew = Array.from({length:V.crewMax}, () => Object.assign(genCrew(), {bi:false, off:false}));
    for (const h of ['linehaler', 'garnhaler', 'teinehaler']) if (equipFits(h, t) && (h !== 'teinehaler' || V.rigs.includes('teiner'))) S.equip[h] = true;
    if (t === 'teinekat'){ b.rig = 'teiner'; S.pgear.pots.big = V.gearMax.teine; } else S.equip.jukse = V.jukseMax;
    if (t === 'garnsjark'){ b.rig = 'garn'; const o = NETOPT.find(x => x[0] === 'brf') || NETOPT[0]; S.pgear.nets = [{id:'n1', ty:o[0], mesh:o[1], n:40, cond:1, max:1}]; }
    S.hold = [{sp:t === 'juksebat' ? 'sei' : 'torsk', kg:160, gut:true, iced:true}, {sp:t === 'juksebat' ? 'sei' : 'torsk', kg:60, gut:false, iced:false}];
    b.status = 'fishing'; b.port = null; b.pos = {x:g.x, y:g.y}; b.heading = 0.4; b.v = 0; b.fishUntil = S.t + 600; S.plan = null; return; }
  S.crew = [];
  b.status = 'sailing'; b.port = null; b.v = V.vcruise || 8; const p = P(69.532, 17.926); b.pos = {x:p.x, y:p.y}; b.heading = 1.2;
  S.plan = {wps:[{x:b.pos.x + 9, y:b.pos.y, port:null, fish:0}], idx:0, speed:b.v, returning:false}; })"""
ASK = """((t) => { const G = geoOf(t), m = buildVesselModel(t, 2), g = glbLoad(t);
  return {glbHas:glbHas(t), glb:!!(m && m.glb), tris:m ? m.o.p.length / 9 : 0, name:g && g.ex.name, eye:G && G.eye, kit:G && G.kit ? Object.keys(G.kit) : [], lights:G && G.lights ? G.lights.map(l => l[2]) : [],
    zones:Object.keys(glbZones(t)), jig:G3._debug.jigRail(t).length, jukseMax:VESSELS[t].jukseMax}; })"""
FMT = {'liggende': (1280, 800), 'staaende': (800, 1280)}


async def main():
    t = sys.argv[1]; dut, ddk, yaw = CAM[t]; night = os.environ.get('NIGHT')
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        for f in (sys.argv[2:] or list(FMT)):
            w, h = FMT[f]; print(t, f, 'start', flush=True)
            pg = await br.new_page(viewport={'width': w, 'height': h}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
            async def snap(nm, cam=None, wait=4500):
                if cam: await pg.evaluate("((a) => { const c = G3._debug.cam; c.helm = false; c.dist = a[0]; c.pitch = a[1]; c.yaw = a[2]; })", list(cam))
                await pg.wait_for_timeout(wait); await pg.screenshot(path=os.path.join(OUT, 'artsbat_%s_%s_%s.png' % (t, nm, f)), timeout=400000); print(' ', nm, flush=True)
            await boot(pg); await pg.wait_for_function("G3.isActive()", timeout=120000); await pg.wait_for_timeout(3000)
            await pg.evaluate("t => glbWant(t)", t); await pg.evaluate(SET, [t, 'ute', 22 if night else 11]); await pg.wait_for_function("(t => glbHas(t) && geoOf(t) && geoOf(t).kit)(%s)" % json.dumps(t), timeout=120000)
            print('model', json.dumps(await pg.evaluate(ASK, t)), flush=True)
            if night:
                for nm, y in (('natt_sb', 2.5), ('natt_bb', -2.5), ('natt_akter', 0.0)): await snap(nm, (dut + 6, 0.12, y), 6000)
            else:
                await snap('ute', (dut, 0.16, 2.5), 6000); await snap('akter', (dut, 0.30, -0.7))
                await pg.evaluate("G3.setHelm(true)"); await snap('bro'); await pg.evaluate("G3.setHelm(false)")
                await pg.evaluate(SET, [t, 'dekk', 11]); await snap('dekk', (ddk, 0.62, yaw), 8000); await snap('dekk2', (ddk, 0.75, -yaw))
            print('gl', await pg.evaluate("G3._debug.glErr()"), 'sidefeil', errs, flush=True); await pg.close()
        await br.close()

asyncio.run(main())
