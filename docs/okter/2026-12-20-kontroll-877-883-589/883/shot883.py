import asyncio, json, os, sys
sys.path.insert(0, '/home/user/FishyBusiness-/tests')
from _env import boot, GAME3D_MIN
from playwright.async_api import async_playwright
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
FEED = """() => { S.tut = 0; S.boat.status = 'fishing'; S.fsess = {t0:S.t - 60, kg:120}; for (const sp of ['hyse', 'sei', 'lyr', 'torsk']) CFEED.add(sp, 3.2); return 1; }"""
# the list as it stands now is kept for the picture (a copy with the same id; the game's own is hidden): a screenshot takes seconds here
FREEZE = """() => { const e = document.getElementById('catchFeed'); const c = e.cloneNode(true); c.querySelectorAll('.cf-c').forEach(x => x.style.animation = 'none'); e.style.display = 'none'; c.setAttribute('data-kopi', '1'); e.parentNode.appendChild(c);
  return {txt:c.textContent, n:c.querySelectorAll('.cf-c').length, rin:!!c.querySelector('.cf-rin'), own:!!c.querySelector('.cf-rate')}; }"""
THAW = """() => { document.querySelectorAll('[data-kopi]').forEach(x => x.remove()); document.getElementById('catchFeed').style.display = ''; }"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        pg = await b.new_page(viewport={'width': 384, 'height': 560}, has_touch=True, is_mobile=True, device_scale_factor=2)
        await boot(pg, GAME3D_MIN); await pg.wait_for_function("G3.isActive()", timeout=180000)
        for lang, vw, vh in (('no', 384, 560), ('en', 384, 560), ('no', 854, 384), ('no', 568, 320), ('no', 800, 1280), ('no', 1280, 800)):
            await pg.evaluate("(l) => { if (S.lang !== l){ S.lang = l; refreshAll(); } }", lang)
            await pg.set_viewport_size({'width': vw, 'height': vh}); await pg.wait_for_timeout(2500)
            await pg.evaluate(FEED)
            for _ in range(30):
                await pg.wait_for_timeout(300)
                if await pg.evaluate("document.querySelectorAll('#catchFeed .cf-c').length") : break
            r = await pg.evaluate(FREEZE); print(vw, vh, lang, json.dumps(r, ensure_ascii=False), flush=True)
            await pg.screenshot(path=os.path.join(OUT, 'fangst-%dx%d-%s.png' % (vw, vh, lang)))
            await pg.evaluate(THAW); await pg.wait_for_timeout(5000)
        await b.close()
asyncio.run(main())
