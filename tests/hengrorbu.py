"""The rorbu's stretch of shore without a hang (klynge:f17c3d6e, 11.12.2026). The error list has «Spillet hang i 15 s · kart · port»
right after «Start her» (#stGo, the last button pressed) on new games: the start picker goes, the 3D view is built, and its first frame
looks for the stretch of shore of the rorbuer within 4 km of the boat (rorbuSoon, one a frame: core/07d-rorbu.js rorbuSite). At Myre,
the top of the list that day, one of them took 1.7 s on this machine with the CPU at full speed: shoreSpot tries the stretches round
its point, and asks each that would be the best so far whether a boat gets out from it by water (naustWay, a search over the 25 m
cells within 1.2 km); where the nearest stretches lie with no way out, hundreds of them each searched the same cells again. On a slow
phone that is the rest of the 15 s. Now what does not hang on the stretch itself is kept over one run (NAUST_WAY.memo), and the
stretch found is the same.
Checks, the rorbuer within 4 km of Myre and of Finnsnes, their maps in, CPU 4x:
  1. no rorbu's stretch takes 1.5 s or more to find (the hang message starts at 15 s; the frame it is in has the 3D build before it)
  2. each stretch is the same as the one found without the kept cells (NAUST_WAY.memo held off), at full speed
  3. no page errors
python3 tests/hengrorbu.py. Prints OK or FEIL."""
import asyncio, json
from _env import GAME, boot
from playwright.async_api import async_playwright

PLACES = ['mN141', 'finnsnes']   # Myre (the hang's place), Finnsnes (Senja, the tests' start)

LOAD = """async (ids) => { const out = [];
  for (const id of ids){ const pt = portById(id); if (!pt) continue;
    for (const {R} of rorbuNear(pt.p, 4)){ if (out.some(x => x.id === R.id)) continue; await mapNeed(R.cand, 0.8 + NAUST_WAY.km + 0.3);
      out.push({id:R.id, at:id, ready:mapReadyAt(R.cand, 0.8 + NAUST_WAY.km)}); } }
  return out; }"""
# the stretch found, as rorbuSite gives it, from scratch (R.site forgotten, and its harbour point put back to the candidate's)
FIND = """(ids) => ids.map(id => { const R = RBID.get(id); delete R.site; const t0 = performance.now(), s = rorbuSite(R);
  return {id, ms:Math.round(performance.now() - t0), s:s ? s.o.concat(s.u) : null}; })"""


def check(ok, what, extra=''):
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + json.dumps(extra, ensure_ascii=False)) if extra != '' else ''), flush=True)


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch()
        ctx = await br.new_context(viewport={'width': 1280, 'height': 800}); pg = await ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg, GAME if 'no3d' in GAME else GAME + ',no3d'); pg.set_default_timeout(600000)
        rb = await pg.evaluate(LOAD, PLACES)
        ids = [x['id'] for x in rb if x['ready']]
        print('rorbuer:', json.dumps(rb, ensure_ascii=False), flush=True)
        # the reference: the same search with nothing kept between the stretches (the memo held off)
        ref = await pg.evaluate("""(ids) => { const W = NAUST_WAY; Object.defineProperty(W, 'memo', {configurable:true, get:() => null, set:() => {}});
          try { return (""" + FIND + """)(ids); } finally { delete W.memo; W.memo = null; } }""", ids)
        cdp = await ctx.new_cdp_session(pg); await cdp.send('Emulation.setCPUThrottlingRate', {'rate': 4})
        got = await pg.evaluate(FIND, ids)
        await cdp.send('Emulation.setCPUThrottlingRate', {'rate': 1})
        print('uten minne, full fart:', json.dumps(ref), flush=True)
        print('CPU 4x:', json.dumps(got), flush=True)
        worst = max(got, key=lambda x: x['ms']) if got else {'ms': -1}
        check(len(ids) >= 2 and worst['ms'] < 1500, 'ingen rorbu bruker 1,5 s eller mer på å finne strandstykket sitt (CPU 4x)', {'lengste': worst, 'n': len(ids)})
        same = [r['id'] for r, g in zip(ref, got) if r['s'] != g['s']]
        check(len(ref) == len(got) and not same and any(r['s'] for r in ref), 'strandstykket er det samme som uten minnet', {'ulike': same})
        check(not errs, 'ingen sidefeil', errs[:3])
        await br.close()

asyncio.run(main())
