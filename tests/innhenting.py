"""The time away played in behind the loading screen (O5 of docs/planer/oppstart.md, Magnus 14.12.2026: «it's a bit jarring for some
players to watch the game jump around while the client catches up»; ui/11-boot.js catchHold, catchShow, catchTick).
Checks, in the chart view, CPU 4x (8x for the start), the world's clock on (#world):
  1. a tab that slept 48 h: the loading screen comes up with «Spiller av de siste 2 dagene du var borte … N %», the bar only goes
     forward, and it goes when all the time away is played (CATCH_LEFT 0), not before
  0. the status line for one hour, some hours, days, and in English
  2. a save two weeks behind, reloaded: the loading screen stays up until the time away is played (not when the game is ready), and says so
  3. no page errors
KYST_LITE=1 python3 tests/innhenting.py. Prints OK or FEIL."""
import asyncio, json
from _env import GAME, boot
from playwright.async_api import async_playwright

URL = (GAME if 'no3d' in GAME else GAME.replace('#notut', ',no3d#notut')) + '#world'
bad = []


def check(ok, what, extra=''):
    if not ok: bad.append(what)
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + json.dumps(extra, ensure_ascii=False)) if extra != '' else ''), flush=True)


# from the page's first script: what the loading screen shows, every 100 ms, with what is left of the time away
WATCH = """(() => { window.__ld = [];
  setInterval(() => { const l = document.getElementById('loader'); if (!l) return; let left = null; try { left = CATCH_LEFT; } catch (e){}
    const s = l.querySelector('.ld-s'); window.__ld.push([Math.round(performance.now()), !l.classList.contains('gone'), s ? s.textContent : '', l.style.getPropertyValue('--ldp'), left]); }, 100);
})()"""

DONE = """(() => new Promise(res => { const t0 = performance.now();
  const f = () => { if ((CATCH_LEFT === 0 && worldT() - S.t <= 2 && window.__ld.length && !window.__ld.at(-1)[1]) ||
      performance.now() - t0 > 300000) res({left:CATCH_LEFT, behind:worldT() - S.t}); else setTimeout(f, 100); }; f(); }))()"""


def judge(ld, label):
    up = [r for r in ld if r[1]]
    said = [r for r in up if r[2].startswith('Spiller av de siste')]
    pct = [float(r[3].rstrip('%')) for r in up if r[3]]
    gone_left = [r[4] for i, r in enumerate(ld) if i and not r[1] and ld[i - 1][1]]   # (what was left when it went)
    early = [x for x in gone_left if x and x > 0]
    return said, pct, gone_left, early


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch()
        ctx = await br.new_context(viewport={'width': 800, 'height': 1280}); pg = await ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.add_init_script(WATCH)
        await boot(pg, URL); await pg.wait_for_timeout(1500)
        await pg.evaluate("document.getElementById('modal').hidden = true; window.__ld = []")
        cdp = await ctx.new_cdp_session(pg); await cdp.send('Emulation.setCPUThrottlingRate', {'rate': 4})
        # 0. what the status line says, by the real time away and the game's language
        tx = await pg.evaluate("[catchText(3600000, 10, false), catchText(6 * 3600000, 10, false), catchText(72 * 3600000, 10, false), catchText(3600000, 10, true), catchText(6 * 3600000, 10, true)]")
        check(tx == ['Spiller av den siste timen du var borte … 10 %', 'Spiller av de siste 6 timene du var borte … 10 %', 'Spiller av de siste 3 dagene du var borte … 10 %',
                     'Playing the last hour you were away … 10 %', 'Playing the last 6 hours you were away … 10 %'], 'the status line: one hour, hours, days, and in English', tx)
        # 1. a tab that slept 48 h
        await pg.evaluate("S.t = worldT() - 48 * 60 * 6")
        r = await pg.evaluate(DONE); ld = await pg.evaluate("window.__ld")
        said, pct, gone, early = judge(ld, 'wake')
        check(said and said[0][2].startswith('Spiller av de siste 2 dagene du var borte'), 'a tab that slept 48 h: the loading screen says the time away is played', said[:1])
        check(len(pct) > 2 and all(b >= a for a, b in zip(pct, pct[1:])), 'the bar only goes forward', pct[:3] + pct[-3:])
        check(r['left'] == 0 and abs(r['behind']) <= 2 and gone and not early and not ld[-1][1], 'it goes when all is played, not before', {'gone_left': gone, 'r': r})
        # 2. a save two weeks behind, reloaded
        await pg.evaluate("(m => { S.t = worldT() - m; S.intro = true; S.boatName = S.boatName || 'Prøve'; save(); window.removeEventListener('pagehide', save); })(%d)" % (14 * 24 * 60))
        # The models and the simulation load independently. Hold the simulation at a real
        # backlog until the view has had a chance to show it, even on a fast machine.
        # The game still has to play every minute and dismiss the loader itself.
        await cdp.send('Emulation.setCPUThrottlingRate', {'rate': 8})
        await pg.reload()
        ready = await pg.wait_for_function("""() => {
          if (typeof SIMREADY === 'undefined' || !SIMREADY || TAB.held) return false;
          TAB.held = true;
          return {left:CATCH_LEFT};
        }""", timeout=300000)
        left = (await ready.json_value())['left']
        check(left > 0, 'the saved game still has time to play at boot', left)
        try:
            await pg.wait_for_function("window.__ld.some(r => r[1] && r[2].startsWith('Spiller av de siste'))", timeout=90000)
        finally:
            await pg.evaluate('TAB.held = false')
        r = await pg.evaluate(DONE); ld = await pg.evaluate("window.__ld")
        said, pct, gone, early = judge(ld, "boot")
        # Fourteen game days at six times real time round to two days away.
        check(said and said[0][2].startswith('Spiller av de siste 2 dagene du var borte') and (said[0][4] or 0) > 0,
              'the start fourteen game days behind shows time away with minutes still to play', said[:1])
        check(r['left'] == 0 and abs(r['behind']) <= 2 and gone and not early and not ld[-1][1], 'the start: the loading screen goes when all is played, not before', {'gone_left': gone, 'r': r})
        await cdp.send('Emulation.setCPUThrottlingRate', {'rate': 1})
        check(not errs, 'ingen sidefeil', errs[:3])
        await br.close()
    print('FEIL %d' % len(bad) if bad else 'OK alt')

asyncio.run(main())
