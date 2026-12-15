"""The handbook's pages in the app, one picture each, in both formats and both languages (OV6, steg 245): the pages named on the command
line (or every page in src/handbok/), opened as a «?» opens them, the whole page scrolled into one picture of the phone. Prints the
pages that would not open, and the page errors last. The pictures go to tests/out/hbbilder/<format>-<lang>-<page>.png."""
from _env import GAME, boot
import asyncio, json, os, sys, glob
from playwright.async_api import async_playwright

OUT = os.path.join(os.path.dirname(__file__), 'out', 'hbbilder')


async def main(ids):
    os.makedirs(OUT, exist_ok=True)
    bad, n = [], 0
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--disable-gpu-compositing'])
        for W, H, tag in [(800, 1280, 'staaende'), (1280, 800, 'liggende')]:
            ctx = await br.new_context(viewport={'width': W, 'height': H}); pg = await ctx.new_page(); errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)))
            await boot(pg); await pg.wait_for_timeout(600)
            await pg.evaluate("OPPSLAG.hent()"); await pg.wait_for_function("OPPSLAG.klar()", timeout=30000)
            for lang in ['no', 'en']:
                await pg.evaluate("l => { S.lang = l; }", lang)
                for id in ids:
                    ok = await pg.evaluate("""id => { HBUI.side = id; HBUI.sideQ = true; PHONE.show(true); PHONE.open('handbok'); PHONE.render();
                      const c = document.querySelector('#phone .hb-side'); return !!c && c.id === 'hbs-' + id; }""", id)
                    if not ok: bad.append([tag, lang, id]); continue
                    await pg.wait_for_timeout(120)
                    # the whole page in one picture: the phone's view made as tall as its content for the shot
                    await pg.evaluate("""() => { const v = document.getElementById('phView'), ph = document.getElementById('phone');
                      ph.dataset.hbH = ph.style.height || ''; ph.style.height = 'auto'; ph.style.maxHeight = 'none'; v.style.maxHeight = 'none'; v.style.height = 'auto'; v.style.overflow = 'visible'; }""")
                    await pg.locator('#phone').screenshot(path=os.path.join(OUT, tag + '-' + lang + '-' + id + '.png'))
                    await pg.evaluate("""() => { const v = document.getElementById('phView'), ph = document.getElementById('phone');
                      ph.style.height = ph.dataset.hbH; ph.style.maxHeight = ''; v.style.maxHeight = ''; v.style.height = ''; v.style.overflow = ''; }""")
                    n += 1
            print('sidefeil ' + tag + ':', errs[:3])
            await ctx.close()
        await br.close()
    print('bilder:', n, 'kom ikke opp:', bad)


if __name__ == '__main__':
    ids = sys.argv[1:] or sorted(os.path.basename(f)[:-5] for f in glob.glob(os.path.join(os.path.dirname(__file__), '..', 'src', 'handbok', '*.json')))
    asyncio.run(main(ids))
