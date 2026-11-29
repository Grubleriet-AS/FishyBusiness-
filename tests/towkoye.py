"""The bunk while the boat waits for or is under tow (tilbakemelding #442, 29.11.2026; ui/10c-dock.js seaItems): on a boat with berths
and a hand awake on watch, «Hvil i køya» is in the dock row when the energy is low, also after an engine stop and under the rescue
boat's tow. Before, the row there was only «Om bord», and the box's bunk row is only for energy above the warning, so a tired skipper
had no way to the bunk until the tow was done. Prints OK/FEIL lines. No 3D."""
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
        r = await pg.evaluate("""async () => { const R = {}, b = S.boat; S.tut = 0; S.settings.autoOn = false; S.me = S.cur; S.adm = null; S.skip = null; S.sleep = null; S.rest = null;
          S.cash = 1e6; S.member = false; S.free = {tow:1, rep:1};
          S.crew = [Object.assign(genCrew(), {bi:false, off:false, fatigue:10, morale:62, traits:[]})];
          b.type = 'hurtigsjark'; applyVessel();
          const q = portById('finnsnes'), lq = LGI(q.p), W = LG(lq.x - 1.5, lq.y + 0.3);
          b.status = 'idle'; b.port = null; b.anch = null; b.v = 0; b.pos = {...W}; S.plan = null;
          const restIn = () => DOCK.items().filter(i => i.id === 'rest').map(i => i.act);
          // the engine stops (status 'engine'), the energy nearly gone
          S.energy = 12; b.status = 'engine';
          R.engWhere = restWhere(b); R.engRow = restIn();
          // the rescue boat is called and tows
          b.status = 'idle'; rescue(true); R.st = b.status; R.towWhere = restWhere(b); R.towRow = restIn();
          for (let i = 0; i < 200 && !(b.tow.P1 && b.tow.P2); i++) await new Promise(r => setTimeout(r, 50));
          let n = 0; while (b.tow && b.tow.ph !== 'tow' && n < 600){ S.energy = 12; step(); n++; }
          R.ph = b.tow && b.tow.ph; S.energy = 12; R.underRow = restIn();
          // the bunk taken from the row: resting, and the tow goes on to the harbour
          R.start = restStart(); R.resting = resting(); const e0 = S.energy; for (let i = 0; i < 4; i++) step(); R.gain = +(S.energy - e0).toFixed(1);
          R.upSt = b.status; R.upRow = DOCK.items().filter(i => i.id === 'rest').map(i => i.act);
          n = 0; while (b.tow && n < 2000){ step(); n++; } R.end = {st:b.status, port:b.port, rest:!!S.rest};
          b.status = 'port'; b.port = 'finnsnes'; b.pos = {...q.p}; S.crew = []; S.rest = null; S.energy = 100; return R; }""")
        print(json.dumps(r, ensure_ascii=False))
        print(ok(r['engWhere'] == 'koye' and r['engRow'] == ['rest']), 'after an engine stop, tired, with a hand on watch: «Hvil i køya» is in the row', r['engRow'])
        print(ok(r['st'] == 'tow' and r['towWhere'] == 'koye' and r['towRow'] == ['rest']), 'waiting for the rescue boat: «Hvil i køya» is in the row', r['towRow'])
        print(ok(r['ph'] == 'tow' and r['underRow'] == ['rest']), 'under tow: «Hvil i køya» is in the row', r['ph'], r['underRow'])
        print(ok(r['start'] is None and r['resting'] and r['gain'] > 0 and r['upSt'] == 'tow' and r['upRow'] == ['restend']), 'in the bunk under tow the energy comes back, and the row has «Opp av køya»', r['gain'], r['upSt'], r['upRow'])
        print(ok(r['end']['st'] == 'port' and r['end']['port'] == 'finnsnes'), 'the tow goes on to the harbour all the same', r['end'])
        print('errors:', errs)
        await br.close()

asyncio.run(main())
