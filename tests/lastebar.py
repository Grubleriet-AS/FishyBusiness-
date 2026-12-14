"""The loading screen's bar and hints (O3 of docs/planer/oppstart.md, #519; ui/11-boot.js ldBar): a new player's start at 20 Mbit/s,
through Father's letter and «Start her», with the bar read every 100 ms until the screen is gone. The bar must only go forward, pass
through both parts (to the letter, 12-45; the models and the start place, 45-95), be at 95 or more before the screen goes, and the hint
under it must change; the status follows the game's language (Norwegian for a new game, English once S.lang is).
python3 tests/lastebar.py (3D: the screen goes when the 3D view is up). Prints OK or FEIL."""
from _env import GAME_TUT as GAME
import asyncio, json
from playwright.async_api import async_playwright

bad = []
def check(c, msg, d=None):
    print(('OK   ' if c else 'FEIL ') + msg, '' if c else json.dumps(d, ensure_ascii=False, default=str)[:600])
    if not c: bad.append(msg)

SAMPLE = """(() => { const L = window.__ld = []; const t0 = performance.now();
  const iv = setInterval(() => { const ld = document.getElementById('loader'); if (!ld) return;
    const p = parseFloat(ld.style.getPropertyValue('--ldp')), s = ld.querySelector('.ld-s'), tip = ld.querySelector('.ld-tip');
    L.push({t:Math.round(performance.now() - t0), p:isNaN(p) ? null : p, s:s ? s.textContent : '', tip:tip ? tip.textContent : '', gone:ld.classList.contains('gone')});
    if (ld.classList.contains('gone')) clearInterval(iv); }, 100); })()"""


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch()
        pg = await br.new_page(viewport={'width': 800, 'height': 1280}); errs = []
        pg.set_default_timeout(120000)
        pg.on('pageerror', lambda e: errs.append(str(e)))
        cdp = await pg.context.new_cdp_session(pg)
        await cdp.send('Network.enable')
        await cdp.send('Network.emulateNetworkConditions', {'offline': False, 'latency': 40, 'downloadThroughput': 20e6 / 8, 'uploadThroughput': 5e6 / 8})
        await pg.add_init_script(SAMPLE)
        await pg.goto(GAME)
        await pg.wait_for_selector('#ltEnv', timeout=120000)
        # the status in the game's language: English once the game says so (S.lang), back to Norwegian after
        await pg.wait_for_function('typeof BOOTW !== "undefined" && BOOTW.done', timeout=120000)
        no = await pg.evaluate("(document.querySelector('#loader .ld-s') || {}).textContent || ''")
        await pg.evaluate("S.lang = 'en'")
        try: await pg.wait_for_function("(() => { const t = document.querySelector('#loader .ld-tip'); return t && typeof LD_TIPS !== 'undefined' && LD_TIPS.flat().some(x => x[1] === t.textContent); })()", timeout=5000)
        except Exception: pass   # (the check below says what it was)
        en = await pg.evaluate("['#loader .ld-s', '#loader .ld-tip'].map(q => (document.querySelector(q) || {}).textContent || '')")
        await pg.evaluate("S.lang = 'no'")
        check(not no.startswith('Load') and en[0].startswith(('Loading', 'Getting')), 'the status in the game\'s language (Norwegian, then English with S.lang en)', [no, en])
        check(bool(en[1]) and en[1] in await pg.evaluate("typeof LD_TIPS === 'undefined' ? [] : LD_TIPS.flat().map(t => t[1])"), 'the hint in English with S.lang en', en)
        await pg.wait_for_timeout(2200); await pg.click('#ltEnv')
        await pg.wait_for_selector('#ltGo:not([hidden])', timeout=60000); await pg.wait_for_timeout(1600); await pg.click('#ltGo')
        await pg.wait_for_selector('#stGo', state='visible', timeout=60000); await pg.wait_for_timeout(500); await pg.click('#stGo')
        await pg.wait_for_function("document.getElementById('loader').classList.contains('gone')", timeout=240000)
        L = await pg.evaluate('window.__ld')
        ps = [x['p'] for x in L if x['p'] is not None]
        back = [(a, b) for a, b in zip(ps, ps[1:]) if b < a - 0.01]
        print('samples', len(L), 'first', ps[:3], 'last', ps[-3:], 'tips', len({x['tip'] for x in L if x['tip']}),
              'status', sorted({x['s'] for x in L}))
        check(len(ps) > 20, 'the bar was read through the start', len(ps))
        check(not back, 'the bar never goes back', back[:5])
        check(any(12 <= v < 45 for v in ps) and any(45 < v < 95 for v in ps), 'the bar passes through both parts (to the letter, then the models)', [min(ps or [0]), max(ps or [0])])
        last = [x['p'] for x in L if not x['gone'] and x['p'] is not None][-1:]
        check(last and last[0] >= 95, 'the bar is at 95 % or more before the screen goes', last)
        check(len({x['tip'] for x in L if x['tip']}) >= 2, 'the hint under the bar changes', sorted({x['tip'] for x in L})[:3])
        new_tips = await pg.evaluate("LD_TIPS[0].flat()")
        check(all(x['tip'] in new_tips for x in L if x['tip']), 'a new player gets the first list of hints', sorted({x['tip'] for x in L if x['tip']} - set(new_tips)))
        # the same device again: the game is saved, so the hints are the returning player's (ldTip: the save key, not parsed)
        await pg.wait_for_timeout(1500); await pg.reload()
        await pg.wait_for_function("(() => { const t = document.querySelector('#loader .ld-tip'); return t && t.textContent; })()", timeout=120000)
        back = await pg.evaluate("[document.querySelector('#loader .ld-tip').textContent, LD_TIPS[1].flat(), localStorage.getItem(KEY) !== null]")
        check(back[2] and back[0] in back[1], 'a returning player gets the second list of hints', back[0::2])
        check(errs == [], 'sidefeil []', errs)
        # The Cold Blue's door (core/00b-game-site.js gameLang): a new game there is English, so the screen is from the first tick
        pe = await br.new_page(viewport={'width': 1280, 'height': 800}); pe.set_default_timeout(120000)
        await pe.goto(GAME.replace('index.html', 'index-en.html?site=com', 1))
        await pe.wait_for_function("(() => { const t = document.querySelector('#loader .ld-tip'); return t && t.textContent; })()", timeout=120000)
        door = await pe.evaluate("[document.querySelector('#loader .ld-s').textContent, document.querySelector('#loader .ld-tip').textContent, LD_TIPS.flat().map(t => t[1])]")
        check(door[0].startswith(('Loading', 'Signing', 'Getting')) and door[1] in door[2], 'the English door: status and hint in English from the start', door[:2])
        await pe.close()
        await br.close()
    print('FEIL %d' % len(bad) if bad else 'OK alt')

asyncio.run(main())
