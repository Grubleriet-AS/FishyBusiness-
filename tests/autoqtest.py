"""Auto's graphics level aims at 60 frames a second (view3d/00-head.js qualTick, aqTrial; Magnus 16.12.2026): qualTick fed frame rates
per level by hand. A Pixel-like device (High 36, Mid 35, Low 60) ends on Low and does not climb back into a level that missed; an
iPhone-like one (41 on every level) goes back to High and does not try again; under 28 everywhere stays on Low; 60 everywhere climbs
a level per 20 s; the levels that missed are remembered for the next start for 7 days; a level chosen by hand is not touched; ultra
goes back under 50; the player is told when auto keeps a lower level, and the toast's button opens Innstillinger, Grafikk; «Prøv full
grafikk igjen» forgets the trials. No 3D frame is drawn. Prints OK or FEIL per check."""
import asyncio, json, time
from playwright.async_api import async_playwright
from _env import *

AUTO = BASE + 'index.html' + ('#seed=' + SEED if SEED != '0' else '') + '#notut,ro0'   # (no #qfix: the level is auto's)


def check(c, what, extra=''): print(('OK  ' if c else 'FEIL') + ' ' + what + (('  ' + json.dumps(extra, ensure_ascii=False)) if extra != '' else ''))


# one scenario in one evaluate, so nothing else ticks in between: fps per level (L), seconds, the level to start on
RUN = """([L, secs, lvl, q]) => { const D = G3._debug, Q = D.QUAL, A = D.AQ;
  if (A){ A.tr = null; A.miss = {}; A.nog = {}; A.bad = A.good = 0; } localStorage.removeItem('dsb_qauto'); toastClear();
  Q.fix = false; S.settings.q3d = q || 'auto'; Q.lvl = lvl; Q.capT = -1e9;
  let now = 1e7; const seen = [];
  for (let i = 0; i < secs * 10; i++){ D.qualTick(0.1, L[Math.min(Q.lvl, L.length - 1)], now); now += 100; if (seen[seen.length - 1] !== Q.lvl) seen.push(Q.lvl); }
  const st = JSON.parse(localStorage.getItem('dsb_qauto') || 'null');
  const ts = document.getElementById('toast'), told = ts.classList.contains('on') ? ts.textContent : '';
  return {lvl:Q.lvl, seen, miss:st ? Object.keys(st.miss).map(Number) : [], nog:st ? Object.keys(st.nog).map(Number) : [], told, btn:!!ts.querySelector('.tst-btn')}; }"""


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        errs = []
        ctx = await b.new_context(viewport={'width': 1000, 'height': 700}); pg = await ctx.new_page()
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg, AUTO)
        r = await pg.evaluate(RUN, [[60, 35, 36], 300, 2, None])
        check(r['lvl'] == 0 and r['seen'] == [2, 1, 0] and r['miss'] == [1, 2], 'Pixel-like (High 36, Mid 35, Low 60): down to Low, stays there 5 min, High and Mid remembered as missed', r)
        check('Lav' in r['told'] and 'Innstillinger → Grafikk' in r['told'] and r['btn'], 'the player is told: the level, where to choose another, and a button', r['told'])
        await pg.click('#toast .tst-btn'); await pg.wait_for_timeout(600)
        o = await pg.evaluate("() => ({open: PHONE.isOpen(), app: PHONE.app, tab: PHONE.tab('innst'), q: !!document.querySelector('#phone [data-pa=\"q3d\"]')})")
        check(o['open'] and o['app'] == 'innst' and o['tab'] == 'grafikk' and o['q'], 'the button opens the phone on Innstillinger, Grafikk, with the level to choose', o)
        await pg.evaluate("() => PHONE.show(false)")
        r = await pg.evaluate(RUN, [[41, 41, 41], 120, 2, None])
        check(r['lvl'] == 2 and r['seen'] == [2, 1, 0, 2] and r['nog'] == [2] and not r['miss'], 'iPhone-like (41 everywhere): tries, goes back to High, no second try in 2 min', r)
        check(not r['told'], 'back where it started: nothing to tell', r['told'])
        r = await pg.evaluate(RUN, [[20, 20, 20], 120, 2, None])
        check(r['lvl'] == 0 and r['miss'] == [1, 2], 'under 28 everywhere: stays on Low (the old floor)', r)
        r = await pg.evaluate(RUN, [[60, 55, 40], 120, 2, None])
        check(r['lvl'] == 1 and r['seen'] == [2, 1] and r['miss'] == [2], 'Mid at 55: stops on Mid, only High missed', r)
        r = await pg.evaluate(RUN, [[60, 60, 60], 45, 0, None])
        check(r['lvl'] == 2 and r['seen'] == [0, 1, 2], '60 everywhere from Low: up a level per 20 s, not past High', r)
        r = await pg.evaluate(RUN, [[20, 20, 20], 60, 2, 'high'])
        check(r['lvl'] == 2 and r['seen'] == [2], 'a level chosen by hand stays', r)
        r = await pg.evaluate(RUN, [[60, 60, 60, 48], 5, 3, None])
        check(r['lvl'] == 2, 'ultra goes back to High after 3 s under 50', r)
        await ctx.close()
        # the next start: a level missed within 7 days is not started on; one missed 8 days ago is forgotten
        for age, want, what in [(0, 1, 'High missed today: the next start is on Mid'), (8, 2, 'High missed 8 days ago: forgotten, the start is on High')]:
            ctx = await b.new_context(viewport={'width': 1000, 'height': 700})
            t = int(time.time() * 1000) - age * 864e5
            await ctx.add_init_script("localStorage.setItem('dsb_qauto', JSON.stringify({v:'a', miss:{2:%d}, nog:{}}))" % t)
            pg = await ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
            await boot(pg, AUTO)
            lvl = await pg.evaluate("G3._debug.QUAL.lvl")
            check(lvl == want, what, lvl)
            if age == 0:
                u = await pg.evaluate("() => { const d = G3.learned().down; G3.unlearn(); return {d, st: localStorage.getItem('dsb_qauto')}; }")
                check(u['d'] and u['st'] is None, '«Prøv full grafikk igjen» shows, and forgets auto\'s trials', u)
            await ctx.close()
        check(not errs, 'no page errors', errs[:3])
        await b.close()
asyncio.run(main())
