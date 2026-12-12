"""Up from the bunk while the crew haul the nets (tilbakemelding #1128, 12.12.2026; ui/10c-dock.js seaItems, core/15-energy.js): on a
speed sjark at sea with two hands awake on watch, the skipper goes down to the bunk and the crew start the haul. Before, the dock's
row under the gear work held only «Stopp arbeidet» and «Om bord», so «Opp av køya» was gone until the haul was done and the skipper
could not come up on deck. Prints OK/FEIL lines. No 3D."""
import asyncio, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _env import boot
from playwright.async_api import async_playwright

ok = lambda c: 'OK  ' if c else 'FEIL'


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        pg = await (await br.new_context(viewport={'width':1100, 'height':800})).new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg)
        await pg.wait_for_function("SIMREADY && S.boat.status === 'port'", timeout=60000)
        r = await pg.evaluate("""(()=>{ const R = {}, b = S.boat; S.tut = 0; S.settings.autoOn = false; S.me = S.cur; S.adm = null; S.skip = null; S.sleep = null; S.rest = null;
          const hand = () => Object.assign(genCrew(), {bi:false, off:false, fatigue:10, morale:62, traits:[]});
          S.crew = [hand(), hand()];
          b.type = 'hurtigsjark'; applyVessel(); b.status = 'idle'; b.port = null; b.anch = null; b.v = 0; S.energy = 20;
          const lbl = () => DOCK.items().map(i => i.lbl[0]);
          R.start = restStart(); R.resting = resting();
          // the crew haul a string of nets lying beside her (startHaul, core/10-gear.js)
          S.sets = [{id:'k1', vid:S.cur, kind:'garn', ty:'bunn', mesh:180, n:4, tSet:S.t - 600, a:{x:b.pos.x, y:b.pos.y}, b:{x:b.pos.x + 0.3, y:b.pos.y}, acc:{}, dead:0, lost:null, cond:1}];
          R.haul = startHaul('k1'); R.gop = !!b.gop; R.stillResting = resting();
          R.row = lbl();
          for (let i = 0; i < 3; i++) step();
          R.gopAfter3 = !!b.gop; R.row3 = lbl();
          // the button does what it says: up from the bunk, and the haul goes on
          const up = DOCK.items().find(i => i.act === 'restend'); if (up) doAct({dataset:{act:'restend'}, disabled:false});
          R.upAfter = resting(); R.gopUp = !!b.gop; R.rowUp = lbl();
          return R; })()""")
        print(json.dumps(r, ensure_ascii=False))
        print(ok(r['start'] is None and r['resting'] and r['haul'] is None and r['gop'] and r['stillResting']), 'in the bunk with two on watch, the crew start the haul and the skipper is still in the bunk')
        print(ok('Opp av køya' in r['row'] and 'Opp av køya' in r['row3']), '«Opp av køya» stays in the row while the nets come in', (r['row'], r['row3']))
        print(ok(not r['upAfter'] and r['gopUp'] and 'Opp av køya' not in r['rowUp']), 'tapping it brings the skipper up while the haul goes on', r['rowUp'])
        print('errors:', errs)
        await br.close()

asyncio.run(main())
