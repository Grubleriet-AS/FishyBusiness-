"""The time away played in behind the loading screen (O5 of docs/planer/oppstart.md, Magnus 14.12.2026: «it's a bit jarring for some
players to watch the game jump around while the client catches up»; ui/11-boot.js catchHold, catchShow, catchTick).
Checks, in the chart view, CPU 4x (8x for the start), the world's clock on (#world):
  1. a tab that slept 48 h: the loading screen comes up with «Spiller av de siste 2 dagene du var borte … N %», the bar only goes
     forward, and it goes within 1.5 s of all the time away being played (CATCH_LEFT 0), not before
  0. the status line for one hour, some hours, days, and in English
  1b. nothing is drawn under it meanwhile (D4-1c, catchDark: the chart, the instruments, the panels, the sounder's picture, the small
     chart), the save goes on, and all of it is drawn once when the last minute is played, before the screen goes
  2. a save two weeks behind, reloaded: the same dismissal deadline, with the screen up until playback is done
  3. no page errors
KYST_LITE=1 python3 tests/innhenting.py. Prints OK or FEIL."""
import asyncio, json
from _env import GAME, TIDSFAKTOR, boot
from playwright.async_api import async_playwright

URL = (GAME if 'no3d' in GAME else GAME.replace('#notut', ',no3d#notut')) + '#world'
TOTAL_LIMIT = 300   # seconds for each scenario, including the wait for dismissal
bad = []


def check(ok, what, extra=''):
    if not ok: bad.append(what)
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + json.dumps(extra, ensure_ascii=False)) if extra != '' else ''), flush=True)


# From the page's first script: the loader and the clock sampled together every 100 ms.
WATCH = """(() => { window.__ld = [];
  setInterval(() => { const l = document.getElementById('loader'); if (!l) return;
    let left = null;
    try { left = CATCH_LEFT; } catch (e){}
    const shown = !l.classList.contains('gone'), s = l.querySelector('.ld-s');
    const hidden = !shown && getComputedStyle(l).visibility === 'hidden';
    window.__ld.push([performance.now(), shown, s ? s.textContent : '', l.style.getPropertyValue('--ldp'), left, hidden]);
  }, 100);
})()"""

# Start the 1.5 s from the first caught-up sample after a real backlog, regardless of the loader.
# Judge visibility using samples up to that deadline, even if a later sample already shows it hidden.
DONE = """(() => new Promise(resolve => {
  let played;
  function poll(){
    const samples = window.__ld;
    if (!played){
      const backlog = samples.findIndex(r => r[4] > 0);
      if (backlog >= 0) played = samples.find((r, i) => i > backlog && r[4] === 0);
    }
    if (played){
      const deadline = played[0] + 1500;
      if (samples.at(-1)[0] >= deadline){
        const atDeadline = samples.findLast(r => r[0] <= deadline);
        const hidden = samples.find(r => r[0] >= played[0] && r[5]);
        resolve({left:CATCH_LEFT, behind:worldT() - S.t, hiddenByDeadline:atDeadline[5],
          hiddenAfterMs:hidden ? Math.round(hidden[0] - played[0]) : null});
        return;
      }
    }
    setTimeout(poll, 100);
  }
  poll();
}))()"""


# What is drawn, counted from outside the minutes themselves: under (the loading screen up and time left to play) and last (the last
# time each was drawn, and the same for the screen going: the picture is there when it goes).
DRAWN = """() => { const D = window.__dr = {under:{}, last:{}, saved:0, gone:0}, ld = document.getElementById('loader'); let inne = 0;
  const wrap = (k, f) => { const g = window[k]; window[k] = function (){ return f(() => g.apply(this, arguments)); }; };
  wrap('playMinutes', go => { inne++; try { return go(); } finally { inne--; } });
  wrap('save', go => { if (CATCH_LEFT > 0) D.saved++; return go(); });
  for (const k of ['heatTick', 'renderDyn', 'renderHud', 'renderClock', 'renderActs', 'renderPanel', 'miniPaint'])
    wrap(k, go => { if (!inne){ if (CATCH_LEFT > 0 && !ld.classList.contains('gone')) D.under[k] = (D.under[k] || 0) + 1; D.last[k] = performance.now(); } return go(); });
  new MutationObserver(() => { if (!D.gone && CATCH_LEFT === 0 && ld.classList.contains('gone')){ D.gone = performance.now(); D.first = {...D.last}; } }).observe(ld, {attributes:true, attributeFilter:['class']}); }"""


def judge(ld):
    up = [r for r in ld if r[1]]
    said = [r for r in up if r[2].startswith('Spiller av de siste')]
    pct = [float(r[3].rstrip('%')) for r in up if r[3]]
    gone_left = [r[4] for i, r in enumerate(ld) if i and not r[1] and ld[i - 1][1]]   # (what was left when it went)
    early = [x for x in gone_left if x and x > 0]
    return said, pct, gone_left, early


async def observe_playback(pg, start, label):
    try:
        async with asyncio.timeout(TOTAL_LIMIT):
            await start()
            return await pg.evaluate(DONE), await pg.evaluate('window.__ld')
    except TimeoutError:
        check(False, f'{label}: playback and loader must finish within {TOTAL_LIMIT} s')
        raise SystemExit(1) from None


def finished_on_time(r, ld, gone, early):
    return r['left'] == 0 and abs(r['behind']) <= 2 and gone and not early and not ld[-1][1] and r['hiddenByDeadline']


async def reload_for_playback(pg):
    # Hold a real backlog until the view shows it. The game plays every minute and dismisses its own loader.
    await pg.reload()
    try:
        ready = await pg.wait_for_function("""() => {
          if (typeof SIMREADY === 'undefined' || !SIMREADY || TAB.held) return false;
          TAB.held = true;
          window.__ldHeld = true;
          return {left:CATCH_LEFT};
        }""", timeout=300000)
        left = (await ready.json_value())['left']
        check(left > 0, 'the saved game still has time to play at boot', left)
        # Only scale renderer readiness. The 1.5 s visibility and 300 s total limits stay fixed.
        await pg.wait_for_function("window.__ld.some(r => r[1] && r[2].startsWith('Spiller av de siste'))", timeout=90000 * TIDSFAKTOR)
    finally:
        # The total deadline closes the page with Playwright. Do not wait on a stalled renderer to release it.
        if not asyncio.current_task().cancelling():
            await pg.evaluate('if (window.__ldHeld) TAB.held = false')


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
        await pg.evaluate(DRAWN)
        r, ld = await observe_playback(pg, lambda: pg.evaluate('S.t = worldT() - 48 * 60 * 6'), 'wake')
        dr = await pg.evaluate('window.__dr')
        said, pct, gone, early = judge(ld)
        check(said and said[0][2].startswith('Spiller av de siste 2 dagene du var borte'), 'a tab that slept 48 h: the loading screen says the time away is played', said[:1])
        check(len(pct) > 2 and all(b >= a for a, b in zip(pct, pct[1:])), 'the bar only goes forward', pct[:3] + pct[-3:])
        check(finished_on_time(r, ld, gone, early), 'it goes when all is played, not before', {'gone_left': gone, 'r': r})
        # 1b. nothing drawn under it, the save goes on, and the picture is there when it goes
        check(not dr['under'], 'nothing is drawn under the loading screen while the time away is played', dr['under'])
        check(dr['saved'] > 0, 'and the save goes on meanwhile', dr['saved'])
        age = {k: round(dr['gone'] - (dr.get('first') or {}).get(k, -1e9)) for k in ('renderHud', 'renderClock', 'renderPanel')}
        check(dr['gone'] > 0 and all(0 <= v < 1500 for v in age.values()), 'the numbers, the clock and the panel are drawn anew before it goes (ms before)', age)
        # 2. a save two weeks behind, reloaded
        await pg.evaluate("(m => { S.t = worldT() - m; S.intro = true; S.boatName = S.boatName || 'Prøve'; save(); window.removeEventListener('pagehide', save); })(%d)" % (14 * 24 * 60))
        await cdp.send('Emulation.setCPUThrottlingRate', {'rate': 8})
        r, ld = await observe_playback(pg, lambda: reload_for_playback(pg), 'boot')
        said, _, gone, early = judge(ld)
        # Fourteen game days at six times real time round to two days away.
        check(said and said[0][2].startswith('Spiller av de siste 2 dagene du var borte') and (said[0][4] or 0) > 0,
              'the start fourteen game days behind shows time away with minutes still to play', said[:1])
        check(finished_on_time(r, ld, gone, early), 'the start: the loading screen goes when all is played, not before', {'gone_left': gone, 'r': r})
        await cdp.send('Emulation.setCPUThrottlingRate', {'rate': 1})
        check(not errs, 'ingen sidefeil', errs[:3])
        await br.close()
    print('FEIL %d' % len(bad) if bad else 'OK alt')
    raise SystemExit(1 if bad else 0)

asyncio.run(main())
