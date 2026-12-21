"""The speed limits' data file behind a web filter (klynge:5b3cae73, 21.12.2026): on three players' Windows machines the file of
Kystverket's speed areas, data/fart-r-<hash>.bin, came back 403 four times in a row at every start, from 14.12.2026 on, while every
other data file came in, and the server itself gives it 200 with and without compression. A school's or an office's word filter
blocks a URL with the English word «fart» in it; the game went on without the areas (boot, 'slow'), so those players sailed with no
speed limits and the error list got the line at each start. Here every request whose path has «fart» in it is answered 403, as
such a filter does; the areas must still come in, and no data file may fail.
Seen red on the working branch before the fix: MODELS.failed was ["fart-r"] and fartRuns() false.
Prints OK or FEIL per check."""
from _env import GAME, boot
import asyncio, json
from playwright.async_api import async_playwright


def check(ok, what, extra=''):
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + json.dumps(extra, ensure_ascii=False, default=str)[:600]) if extra != '' else ''), flush=True)


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch()
        ctx = await br.new_context(viewport={'width': 1280, 'height': 800})
        blocked = []

        async def filt(route):
            blocked.append(route.request.url.rsplit('/', 1)[-1])
            await route.fulfill(status=403, body='blocked')
        # (the path only: the page's own address has no «fart» in it)
        await ctx.route(lambda u: 'fart' in u.split('#')[0].split('?')[0].lower(), filt)
        pg = await ctx.new_page()
        perr = []
        pg.on('pageerror', lambda e: perr.append(str(e)))
        await boot(pg, GAME)
        await pg.wait_for_function("!document.querySelector('#fart-r[data-src]') || MODELS.failed.includes('fart-r')", timeout=120000)
        r = await pg.evaluate("({failed:MODELS.failed.slice(), runs:(() => { const R = fartRuns(); return R ? (R.length || Object.keys(R).length || 1) : R; })()})")
        check('fart-r' not in r['failed'], 'the speed areas\' file came in behind the filter', {'failed': r['failed'], 'blocked': blocked[:5]})
        check(bool(r['runs']), 'fartRuns() has the areas', r['runs'])
        print('sidefeil', perr)
        await br.close()

asyncio.run(main())
