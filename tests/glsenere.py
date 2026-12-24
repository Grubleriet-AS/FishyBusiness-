"""No WebGL context for a moment while Father's letter is read (klynge:dbbf31ef): the cloud's error list had «ingen WebGL-kontekst» from
initGL called by G3.prep (view3d/18-setup.js), also from devices whose graphics chip was known, so they have WebGL at other times. A
browser gives no context while its GPU process starts again. The letter's prep asked once, and its failure was kept (glErr) and thrown
when the 3D view was asked for, with no new try: no 3D the whole session. Here getContext on the 3D view's canvas #gl gives null
until the test opens it. «senere»: null in the letter, given before the letter is put down; expected: the 3D view comes and nothing is
reported. «aldri»: always null, as on a device without WebGL; expected: the chart, with the reason, and one start's report.
Prints OK or FEIL."""
import asyncio, json
from playwright.async_api import async_playwright
from _env import GAME_TUT

# (without #notut: the prep runs only behind Father's letter and the choice of place)
URL = GAME_TUT + ',trees0,life0,vind0,shore0,rocks0,marina0,near0'


def check(c, what, data=None):
    print(('OK   ' if c else 'FEIL ') + what + ('' if data is None else '  ' + json.dumps(data, ensure_ascii=False)[:500]), flush=True)


NO_GL = """(() => { window.__no = 0; window.__open = false;
  const g = HTMLCanvasElement.prototype.getContext;
  HTMLCanvasElement.prototype.getContext = function (type, o){
    if (this.id === 'gl' && !window.__open){ window.__no++; return null; }
    return g.call(this, type, o); };
})()"""


async def run(b, later):
    tag = 'senere' if later else 'aldri'
    ctx = await b.new_context(viewport={'width': 960, 'height': 640})
    pg = await ctx.new_page(); pg.set_default_timeout(120000)
    errs, said = [], []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.on('console', lambda m: said.append(m.text) if m.type == 'error' and 'WebGL-kontekst' in m.text else None)
    await pg.add_init_script(NO_GL)
    await pg.goto(URL)
    await pg.wait_for_selector('#ltEnv', state='visible')
    await pg.wait_for_function("window.__no > 0")   # the prep, 2.5 s into the letter
    await pg.wait_for_timeout(500)
    r = await pg.evaluate("({asked:window.__no, start:!!(document.getElementById('letter') || document.getElementById('startPick')), fail:G3.failWhy})")
    check(r['start'] and not r['fail'], tag + ': forberedelsen under brevet fikk ingen kontekst', r)
    if later: await pg.evaluate("window.__open = true")
    n0 = r['asked']
    await pg.click('#ltEnv')
    await pg.wait_for_selector('#ltGo.on'); await pg.click('#ltGo')
    await pg.wait_for_selector('#stGo', state='visible')
    await pg.evaluate("document.querySelector('#stAll > .st-it').click()"); await pg.click('#stGo')
    await pg.wait_for_function("G3.isActive() || !!G3.failWhy", timeout=400000)
    r = await pg.evaluate("({on:G3.isActive(), fail:G3.failWhy, v3d:document.body.classList.contains('v3d'), asked:window.__no})")
    if later:
        check(r['on'] and r['v3d'] and not r['fail'], 'senere: 3D-bildet kommer når nettleseren gir en kontekst igjen', r)
        check(not said, 'senere: ingen feil meldt', said[:2])
    else:
        check(not r['on'] and 'ingen WebGL-kontekst' in r['fail'], 'aldri: kartet, med grunnen', r)
        check(r['asked'] > n0, 'aldri: prøvd på nytt da 3D-bildet ble bedt om', [n0, r['asked']])
        await pg.wait_for_timeout(1500)
        check(len(said) == 1, 'aldri: feilen meldes én gang', len(said))
    check(not errs, tag + ': ingen sidefeil', errs[:3])
    await ctx.close()


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        await run(b, False)
        await run(b, True)
        await b.close()

asyncio.run(main())
