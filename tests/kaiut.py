"""Out from a quay in a pocket (01.12.2026, core/07-harbours.js berthPath0): at the plant's quay in Ålesund both points astern of the
berth lie on land, and the way out went straight out from the quay three beams; the 21 m boat's after half then lay over the tongue of
land 28 m off the quay (tools/autonav/benk.py: «land ut fra kai»). Now the point straight out is the farthest of three to one beam where
her whole hull is clear of the land. The bench's observer (tools/autonav/benkobs.js) sweeps her hull as the boat model takes her out
towards the tackle shop: no touch on the way out, for kyst21 and the sjark. Needs the whole coast in dist-vec/ (tools/map/release.py,
tools/map/game.py, KYST_VEC=1 KYST_DIST=dist-vec node build.mjs). Prints OK or FEIL per check."""
import asyncio, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); HERE = os.path.join(ROOT, 'tools', 'autonav')
sys.path.insert(0, os.path.dirname(__file__)); sys.path.insert(0, HERE)
os.environ['KYST_DIST'] = os.environ.get('KYST_DIST') or os.path.join(ROOT, 'dist-vec')
import benk
src = open(os.path.join(ROOT, 'tests', 'allesteder.py'), encoding='utf-8').read().split('\nasync def main():')[0]
ns = {'__file__': os.path.join(ROOT, 'tests', 'allesteder.py'), '__name__': 'allesteder_js'}; exec(compile(src, ns['__file__'], 'exec'), ns)
from _env import GAME, boot
from playwright.async_api import async_playwright

def ok(c): return 'OK  ' if c else 'FEIL'

async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(); pg = await (await br.new_context(viewport={'width': 1280, 'height': 800})).new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        await boot(pg, GAME + ('' if 'no3d' in GAME else ',no3d'))
        await pg.evaluate(ns['SETUP'], ['kyst21', 0, True]); await pg.evaluate(open(os.path.join(HERE, 'benkobs.js'), encoding='utf-8').read()); await pg.evaluate(open(os.path.join(HERE, 'benk.js'), encoding='utf-8').read())
        await pg.evaluate("() => { BK.ny = false; BK.strek = 'kaiut'; }")
        for t in ('kyst21', 'sjark'):
            pr = await pg.evaluate(benk.PREP, [{'port': 'mM317'}, {'port': 'sb296282_1092449'}, t, 3, None])
            if pr.get('skip'): print(ok(False), t, 'not set up', pr); continue
            r = await pg.evaluate(benk.ROUTE, True)
            if not r.get('nm'): print(ok(False), t, 'no route', r); continue
            res = await pg.evaluate(benk.SAIL, 'modell')
            out = [(h['what'], h.get('dS')) for h in res.get('hits', []) if h.get('phase') == 'ut fra kai']
            print(ok(not out and res.get('end') == 'port'), t + ': out from the plant\'s quay in Ålesund with no touch, and in at the shop', {'out': out, 'end': res.get('end'), 'hands': res.get('hands')})
        print(ok(not errs), 'no page errors', errs[:3])
        await br.close()
asyncio.run(main())
