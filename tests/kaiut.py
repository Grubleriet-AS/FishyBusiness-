"""Out from a quay in a pocket (01.12.2026, core/07-harbours.js berthPath0): at the plant's quay in Ålesund both points astern of the
berth lie on land, and the way out went straight out from the quay three beams; the 21 m boat's after half then lay over the tongue of
land 28 m off the quay (tools/autonav/benk.py: «land ut fra kai»). Now the point straight out is the farthest of three to one beam where
her whole hull is clear of the land. The bench's observer (tools/autonav/benkobs.js) sweeps her hull as the boat model takes her out
towards the tackle shop: no touch on the way out, for kyst21 and the sjark; and kyst21 out from the plant's quay in Rørvik
and the shop on Givær, moved 01.12.2026. A touch is land, a quay, a pier, a mark and the like: not the foreshore as the 3D view draws it, under the water ('fjære': 1 in 3
from the coastline, so a 3.4 m keel is over it within some 16 m of the shore at nearly every quay) nor over it ('strand'): the old
Autonav's line keeps her middle off the coastline, not her hull 5 m off it, and Autonav 2.0 (steg 143-146), which sweeps her hull,
has no foreshore on these ways (the bench, 01.12.2026). Needs the whole coast in dist-vec/ (tools/map/release.py,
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
WDIR = float(os.environ.get('KYST_KAIUT_DIR', '225'))   # the wind from (degrees), as the bench's default

async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(); pg = await (await br.new_context(viewport={'width': 1280, 'height': 800})).new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        await boot(pg, GAME + ('' if 'no3d' in GAME else ',no3d'))
        await pg.evaluate(ns['SETUP'], ['kyst21', 0, True]); await pg.evaluate(open(os.path.join(HERE, 'benkobs.js'), encoding='utf-8').read()); await pg.evaluate(open(os.path.join(HERE, 'benk.js'), encoding='utf-8').read())
        await pg.evaluate("() => { BK.ny = false; BK.strek = 'kaiut'; }")
        # (and the plant's quay in Rørvik and the shop on Givær, moved 01.12.2026 to quays she gets out from with her hull off the foreshore)
        for pid, til, t, what in (('mM317', {'port': 'sb296282_1092449'}, 'kyst21', 'the plant\'s quay in Ålesund'), ('mM317', {'port': 'sb296282_1092449'}, 'sjark', 'the plant\'s quay in Ålesund'),
                                  ('mNT169', {'sea': 'mNT169'}, 'kyst21', 'the plant\'s quay in Rørvik'), ('sb695082_584007', {'sea': 'sb695082_584007'}, 'kyst21', 'the shop on Givær')):
            pr = await pg.evaluate(benk.PREP, [{'port': pid}, til, t, 3, WDIR])
            if pr.get('skip'): print(ok(False), t, 'not set up', pr); continue
            r = await pg.evaluate(benk.ROUTE, True)
            if not r.get('nm'): print(ok(False), t, 'no route', r); continue
            res = await pg.evaluate(benk.SAIL, 'modell')
            out = [(h['what'], h.get('dS'), h.get('near'), h.get('lat'), h.get('lon')) for h in res.get('hits', []) if h.get('phase') == 'ut fra kai' and h['what'] not in ('fjære', 'strand')]
            print(ok(not out and res.get('end') in ('port', 'idle')), t + ': out from ' + what + ' with no touch, and at the end of the way', {'out': out, 'end': res.get('end'), 'hands': res.get('hands')})
        print(ok(not errs), 'no page errors', errs[:3])
        await br.close()
asyncio.run(main())
