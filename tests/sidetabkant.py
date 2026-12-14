"""The route list's tab in the chart plotter stands clear of the phone's own swipe from the edge (tilbakemelding #246; ui/08-actions.js
#sideTab, styles.css): on an iPhone the tab lay flush with the screen's edge with the list away, at the bottom upright (the home swipe) and
at the right sideways (Safari's back/forward swipe), where the phone takes the touch. The safe-area insets of an iPhone are emulated
(CDP Emulation.setSafeAreaInsetsOverride), and with the list away the tab keeps 8 px inside them. Prints OK or FEIL."""
from _env import GAME, boot
import asyncio, json
from playwright.async_api import async_playwright

ok = lambda c: 'OK  ' if c else 'FEIL'
JS = """(() => { const e = document.getElementById('sideTab'); if (!e) return null; const b = e.getBoundingClientRect();
  return {x:Math.round(b.x), y:Math.round(b.y), r:Math.round(b.right), b:Math.round(b.bottom), hide:document.body.classList.contains('sidehide'), drawer:document.body.classList.contains('drawer')}; })()"""
SETTLE = "new Promise(r => { const el = document.getElementById('sideTab'); let last = null, n = 0; const t0 = performance.now(); (function f(){ const b = el.getBoundingClientRect(), x = b.x + ',' + b.y; n = x === last ? n + 1 : 0; last = x; if (n >= 5 || performance.now() - t0 > 4000) r(); else requestAnimationFrame(f); })(); })"

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--disable-gpu-compositing'])
        # an iPhone sideways (the notch and the home bar) and upright (the island and the home bar)
        for W, H, tag, ins in ((844, 390, 'land', {'top': 0, 'left': 47, 'right': 47, 'bottom': 21}), (390, 844, 'port', {'top': 47, 'left': 0, 'right': 0, 'bottom': 34})):
            pg = await (await b.new_context(viewport={'width': W, 'height': H})).new_page(); errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)))
            await (await pg.context.new_cdp_session(pg)).send('Emulation.setSafeAreaInsetsOverride', {'insets': ins})
            await boot(pg, GAME)
            await pg.evaluate("(() => { S.tut = 0; S.draft = [{x:S.boat.pos.x + 1, y:S.boat.pos.y + 1, port:null, fish:0}, {x:S.boat.pos.x + 2, y:S.boat.pos.y + 1, port:null, fish:0}]; setBodyView(false); applyView(); refreshAll(); })()")
            await pg.wait_for_timeout(700); await pg.evaluate(SETTLE)
            a = await pg.evaluate(JS)
            if tag == 'land':   # sideways the list stands out first: a tap slides it away
                await pg.click('#sideTab'); await pg.wait_for_timeout(300); await pg.evaluate(SETTLE)
            c = await pg.evaluate(JS)
            await pg.click('#sideTab'); await pg.wait_for_timeout(300); await pg.evaluate(SETTLE)
            d = await pg.evaluate(JS)
            print(tag, json.dumps({'a': a, 'c': c, 'd': d}))
            if tag == 'land':
                print(ok(c and c['hide'] and c['r'] <= W - ins['right'] - 8 and c['r'] > W - ins['right'] - 60), tag, 'the list away, the tab stands 8 px inside the right inset: right edge %s, the limit %d' % (c and c['r'], W - ins['right'] - 8))
                print(ok(d and not d['hide'] and d['r'] < W - 200), tag, 'a tap on it brings the list back, the tab on its edge')
            else:
                print(ok(c and not c['drawer'] and c['b'] <= H - ins['bottom'] - 8 and c['b'] > H - ins['bottom'] - 60), tag, 'the list down, the tab stands 8 px above the bottom inset: bottom %s, the limit %d' % (c and c['b'], H - ins['bottom'] - 8))
                print(ok(d and d['drawer'] and d['y'] < H - 150), tag, 'a tap on it lifts the list, the tab on its upper edge')
            print('errors:', errs[:3]); await pg.close()
        await b.close()
asyncio.run(main())
