"""The game's two names and addresses (steg 233, The Cold Blue, docs/planer/the-cold-blue.md): the English door (index-en.html, which
Caddy serves for / on thecoldbluegame.com) has The Cold Blue's name, logo and sharing picture before a line of the game has run; a new
game there starts in English and the tab says The Cold Blue; the links for a lag and a referral point at thecoldbluegame.com; the
player's own choice of language in Innstillinger still decides, and the name follows it. The Norwegian door is as before.
?site=com stands in for the address here (the tests run on 127.0.0.1). Screenshots of the English opening in both formats in
tests/out/spillnavn/. Prints OK or FEIL per check, the page errors last."""
import asyncio, json, os
from playwright.async_api import async_playwright
from _env import *

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', 'spillnavn'); os.makedirs(OUT, exist_ok=True)

def check(ok, what, extra=''):
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + json.dumps(extra, ensure_ascii=False, default=str)[:300]) if extra != '' else ''))

HEAD = """() => ({title:document.title, lang:document.documentElement.lang, logo:(document.querySelector('#loader .ld-t svg') || {getAttribute:() => null}).getAttribute('aria-label'),
  k:(document.querySelector('#loader .ld-k') || {}).textContent, og:(document.querySelector('meta[property="og:image"]') || {}).content,
  url:(document.querySelector('meta[property="og:url"]') || {}).content})"""

async def main():
    errs = []
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--disable-gpu-compositing'])
        for door, url in [('en', GAME.replace('index.html', 'index-en.html?site=com', 1)), ('no', GAME)]:
            ctx = await br.new_context(viewport={'width': 1280, 'height': 800}); pg = await ctx.new_page()
            pg.on('pageerror', lambda e: errs.append(str(e)))
            pg.set_default_timeout(120000)
            # Hold the map until the first hint. A fast local load can otherwise hide a wrong language before bootGame sets S.
            release = asyncio.Event()
            async def hold_map(route):
                await release.wait()
                await route.continue_()
            await pg.route('**/map/manifest.json', hold_map)
            try:
                await pg.goto(url, wait_until='domcontentloaded')
                await pg.wait_for_function("document.querySelector('#loader .ld-tip')?.textContent")
                loading = await pg.evaluate("""() => {
                  const tip = document.querySelector('#loader .ld-tip').textContent;
                  return [!!S, document.querySelector('#loader .ld-s').textContent, LD_TIPS[0].find(pair => pair.includes(tip))?.indexOf(tip)];
                }""")
                check(loading == [False, 'Loading the coast …' if door == 'en' else 'Laster kysten …', int(door == 'en')],
                      door + ': status og tips er på riktig språk før kartet er lastet', loading)
                if door == 'en':
                    for w, hgt in [(1280, 800), (800, 1280)]:
                        await pg.set_viewport_size({'width': w, 'height': hgt})
                        await pg.screenshot(path=os.path.join(OUT, 'loader-en-%d.png' % w))
                    await pg.set_viewport_size({'width': 1280, 'height': 800})
            finally:
                release.set()
            h = await pg.evaluate(HEAD)
            discovery = await pg.evaluate("""() => ({
              canonical:[...document.querySelectorAll('link[rel=canonical]')].map(a => a.href),
              languages:[...document.querySelectorAll('link[rel=alternate][hreflang]')].map(a => [a.hreflang,a.href]),
              description:document.querySelector('meta[name=description]')?.content,
              preview:document.querySelector('meta[property="og:description"]')?.content,
              title:document.querySelector('meta[property="og:title"]')?.content,
              test:!!document.querySelector('meta[name=dsb-channel]')
            })""")
            paths = {'no':'https://detstorebla.no/', 'en':'https://thecoldbluegame.com/'}
            if discovery['test']:
                check(not discovery['canonical'] and not discovery['languages'], 'testutgaven gir ingen språklenker til produksjon', discovery)
            else:
                check(discovery['canonical'] == [paths[door]] and len(discovery['languages']) == 3
                      and dict(discovery['languages']) == {**paths, 'x-default':paths['en']}, door + ': hovedadresse og språklenker', discovery)
            if door == 'en':
                manifest = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src', 'pwa', 'manifest-en.webmanifest')
                with open(manifest, encoding='utf8') as f:
                    description = json.load(f)['description']
                check(discovery['description'] == discovery['preview'] == description and 'browser' in description.lower()
                      and 'The Cold Blue' in discovery['title'] and 'fishing' in discovery['title'].lower(),
                      'søk, deling og appen beskriver det samme fiskespillet', discovery)
                check(h['title'] == 'The Cold Blue' and h['lang'] == 'en' and h['logo'] == 'The Cold Blue' and h['k'] == 'Coastal fishing in Norway'
                      and h['og'] == 'https://thecoldbluegame.com/og-image-en.jpg' and h['url'] == 'https://thecoldbluegame.com/', 'den engelske døra: navnet, logoen, linja og delingsbildet før spillet har kjørt', h)
            else:
                check(h['title'] == 'Det Store Blå' and h['lang'] == 'no' and h['logo'] == 'Det Store Blå' and h['og'] == 'https://detstorebla.no/og-image.jpg', 'den norske døra er som før', h)
            await pg.wait_for_selector('#obGo', state='visible', timeout=90000)
            if door == 'en':
                for W, H_, tag in [(1280, 800, 'liggende'), (800, 1280, 'staaende')]:
                    await pg.set_viewport_size({'width': W, 'height': H_}); await pg.wait_for_timeout(400)
                    await pg.screenshot(path=os.path.join(OUT, 'apning-en-' + tag + '.png'))
                await pg.set_viewport_size({'width': 1280, 'height': 800})
            await pg.click('#obGo')
            await pg.wait_for_function("S.intro === true && document.getElementById('modal').hidden", timeout=30000)
            r = await pg.evaluate("() => ({lang:S.lang, title:document.title, name:t('title'), lag:lagLinkUrl('K1'), ref:refUrl('R1'), gate:typeof gameLogo === 'function' && gameLogo(S.lang).includes('aria-label=\"' + gameName(S.lang) + '\"')})")
            if door == 'en':
                check(r['lang'] == 'en' and r['title'] == 'The Cold Blue' and r['name'] == 'The Cold Blue' and r['gate'], 'et nytt spill på .com begynner på engelsk, og fanen og navnet sier The Cold Blue', r)
                check(r['lag'] == 'https://thecoldbluegame.com/?lag=K1' and r['ref'] == 'https://thecoldbluegame.com/?verv=R1', 'lenkene til et lag og en verving peker til thecoldbluegame.com', r)
                await pg.evaluate("() => document.getElementById('lang').click()")
                s = await pg.evaluate("() => ({lang:S.lang, title:document.title, lag:lagLinkUrl('K1')})")
                check(s['lang'] == 'no' and s['title'] == 'Det Store Blå' and s['lag'] == 'https://detstorebla.no/?lag=K1', 'spilleren velger norsk selv: navnet og lenkene følger språket', s)
            else:
                check(r['lang'] == 'no' and r['title'] == 'Det Store Blå' and r['lag'] == 'https://detstorebla.no/?lag=K1', 'et nytt spill på .no begynner på norsk som før', r)
            await ctx.close()
        await br.close()
    check(not errs, 'ingen sidefeil', errs)
    print('sidefeil:', errs)

asyncio.run(main())
