"""Memory over many switches between the 3D view and the chart (14.12.2026, /feilsok of «Krasj: siden stoppet mens den var på
skjermen»): of the 78 crashes found within a minute 12.-14.12.2026, 22 had a switch between 3D and the chart as the last thing the page
did. If a switch keeps something it should let go, the page grows with each one until a phone ends it. Here: the GPU memory the game
counts (G3.glMB: buffers and textures), the live buffers and textures, and the JS heap after a forced collection, after the first 3D
view and after each of SWITCHES round trips 3D -> chart -> 3D. Prints the numbers and OK when nothing grows by more than the margin
from the second round trip to the last (the first may fill caches that are kept on purpose). Not in run.py: it measures, it is run by
hand when the switch is suspected again."""
import asyncio, json, os
from playwright.async_api import async_playwright
from _env import GAME, boot

SWITCHES = int(os.environ.get('KYST_BYTT', '8'))


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--js-flags=--expose-gc'])
        pg = await (await b.new_context(viewport={'width': 800, 'height': 1280}, has_touch=True)).new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        cdp = await pg.context.new_cdp_session(pg)
        await boot(pg, GAME)
        await pg.evaluate("() => { if (!G3.isActive()) G3.show(true); }")
        await pg.wait_for_function("G3.isActive() && document.getElementById('gl').width > 1", timeout=240000)
        await pg.wait_for_timeout(8000)

        async def take(tag):
            await cdp.send('HeapProfiler.collectGarbage'); await pg.wait_for_timeout(300)
            # (the JS heap from the debugger: performance.memory is rounded and seldom updated without a flag)
            r = await pg.evaluate("() => ({gl:G3.glMB(), canvas:[document.getElementById('gl').width, document.getElementById('gl').height]})")
            r['js'] = round((await cdp.send('Runtime.getHeapUsage'))['usedSize'] / 1048576)
            r['tag'] = tag; print(json.dumps(r, ensure_ascii=False)); return r

        rows = [await take('3d start')]
        for i in range(SWITCHES):
            await pg.evaluate("() => G3.show(false)"); await pg.wait_for_timeout(2500)
            await pg.evaluate("() => G3.show(true)")
            await pg.wait_for_function("G3.isActive() && document.getElementById('gl').width > 1", timeout=60000)
            await pg.wait_for_timeout(2500)
            rows.append(await take('etter bytte %d' % (i + 1)))
        a, z = rows[1], rows[-1]
        dgl, djs = z['gl'] - a['gl'], z['js'] - a['js']
        print(('OK  ' if dgl <= 8 and djs <= 25 else 'FEIL') + ' fra bytte 1 til %d vokser GPU-minnet %d MB og JS-minnet %d MB (grense 8 og 25)' % (SWITCHES, dgl, djs))
        print('sidefeil', errs[:5])
        await b.close()

asyncio.run(main())
