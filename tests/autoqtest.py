"""Auto's graphics level aims at 60 frames a second (view3d/00-head.js qualTick, aqTrial; Magnus 16.12.2026): qualTick fed frame rates
per level by hand. A Pixel-like device (High 36, Mid 35, Low 60) ends on Low and does not climb back into a level that missed; an
iPhone-like one (41 on every level) goes back to High and does not try again; under 28 everywhere stays on Low; 60 everywhere climbs
a level per 20 s; the windows (5 s under 50 before a trial, 8 s per level) hold; a level chosen by hand and #qfix are not touched;
tapping Auto again does not stop a trial, choosing a level does; a crash in a trial counts from where it started; ultra goes back
under 50. Two strikes (Magnus 16.12.2026): one miss holds for the session, two within 7 days for the device and its next start. The
player is told when auto keeps a lower level, and the toast's button opens Innstillinger, Grafikk, where the card says auto chose it
(not that 3D failed); «Prøv full grafikk igjen» forgets the trials. With KYST_LITE no 3D frame is drawn. Prints OK or FEIL per check."""
import asyncio, json, os, time
from playwright.async_api import async_playwright
from _env import *

AUTO = BASE + 'index.html' + ('#seed=' + SEED if SEED != '0' else '') + '#notut,ro0,bw0'   # (no #qfix: the level is auto's; bw0: no Christmas calendar over the start, tests/_env.py)
# Drawing real frames while feeding synthetic frame rates can trigger the hang limiter on a software renderer.
if 'no3d' in GAME: AUTO += ',no3d'


def check(c, what, extra=''): print(('OK  ' if c else 'FEIL') + ' ' + what + (('  ' + json.dumps(extra, ensure_ascii=False)) if extra != '' else ''))


# one scenario in one evaluate, so nothing else ticks in between: fps per level (L), seconds, the level to start on, the setting, and
# taps [[second, what]] made on the way ('auto'/'high': G3.quality; 'qm': a crash, qmDown); keep: this session's strikes stay
RUN = """([L, secs, lvl, q, o]) => { o = o || {}; const D = G3._debug, Q = D.QUAL, A = D.AQ;
  if (!o.keep){ A.tr = null; A.hit = {miss:{}, nog:{}}; A.ses = {miss:{}, nog:{}}; A.bad = A.good = A.sf = 0; localStorage.removeItem('dsb_qauto'); }
  toastClear(); Q.fix = !!o.fix; S.settings.q3d = q || 'auto'; Q.lvl = lvl; Q.capT = -1e9;
  let now = 1e7, lv = -1, k = 0; const seen = [], taps = (o.taps || []).slice();
  for (let i = 0; i < secs * 10; i++){
    while (taps.length && taps[0][0] * 10 <= i){ const w = taps.shift()[1]; if (w === 'qm') D.qmDown('test'); else { S.settings.q3d = w; G3.quality(w); } }   // (the phone's order: the setting, then G3.quality)
    if (Q.lvl !== lv){ lv = Q.lvl; k = 0; } const f = L[Math.min(Q.lvl, L.length - 1)], fps = Array.isArray(f) ? (k % 10 === 9 ? f[1] : f[0]) : f; k++;   // ([a, b]: b the last tick of every second)
    D.qualTick(0.1, fps, now); now += 100; if (seen[seen.length - 1] !== Q.lvl) seen.push(Q.lvl); }
  const st = JSON.parse(localStorage.getItem('dsb_qauto') || 'null'), n = k => st ? Object.fromEntries(Object.entries(st[k]).map(([l, v]) => [l, v.length])) : {};
  const ts = document.getElementById('toast'), told = ts.classList.contains('on') ? ts.textContent : '';
  Q.fix = !o.live; S.settings.q3d = 'auto';   // (live: the level stays auto's after, for a toast that waits)
  return {lvl:Q.lvl, seen, ses:Object.keys(A.ses.miss).map(Number), sesNog:Object.keys(A.ses.nog).map(Number), hit:n('miss'), nog:n('nog'), told, trial:!!A.tr, fps0:A.tr ? A.tr.fps0 : null}; }"""


async def page(b, errs, store=None):
    ctx = await b.new_context(viewport={'width': 1000, 'height': 700})
    if store is not None: await ctx.add_init_script("localStorage.setItem('dsb_qauto', %s)" % json.dumps(json.dumps(store)))
    pg = await ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
    await boot(pg, AUTO)
    return ctx, pg


async def main():
    check(('no3d' in AUTO) == (os.environ.get('KYST_LITE') == '1') and 'qfix' not in AUTO,
          'the quality trial follows the requested drawing mode and never fixes quality', AUTO.split('index.html')[-1])
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        errs = []
        ctx, pg = await page(b, errs)
        PIX = [60, 35, 36]
        r = await pg.evaluate(RUN, [PIX, 300, 2, None])
        check(r['lvl'] == 0 and r['seen'] == [2, 1, 0] and r['ses'] == [1, 2] and r['hit'] == {'1': 1, '2': 1}, 'Pixel-like (High 36, Mid 35, Low 60): down to Low, stays there 5 min; High and Mid struck for the session, one strike stored', r)
        check('Lav' in r['told'] and 'Innstillinger → Grafikk' in r['told'], 'the player is told: the level and where to choose another', r['told'])
        # (pressed at once where it is: the toast stands 10 s, and pg.click's own waiting took longer than that in SwiftShader, #879)
        t = await pg.evaluate("""() => { const b = document.querySelector('#toast.on .tst-btn'); if (!b) return null; const r = b.getBoundingClientRect(), x = r.left + r.width / 2, y = r.top + r.height / 2; return {x, y, top: document.elementFromPoint(x, y) === b}; }""")
        check(t and t['top'], 'the toast has its button, and nothing lies over it', t)
        if t: await pg.mouse.click(t['x'], t['y'])
        await pg.wait_for_timeout(600)
        o = await pg.evaluate("() => ({open: PHONE.isOpen(), app: PHONE.app, tab: PHONE.tab('innst'), q: !!document.querySelector('#phone [data-pa=\"q3d\"]')})")
        check(o['open'] and o['app'] == 'innst' and o['tab'] == 'grafikk' and o['q'], 'the toast\'s button opens the phone on Innstillinger, Grafikk, with the level to choose', o)
        await pg.evaluate("() => PHONE.show(false)")
        r = await pg.evaluate(RUN, [[41, 41, 41], 120, 2, None])
        check(r['lvl'] == 2 and r['seen'] == [2, 1, 0, 2] and r['sesNog'] == [2] and r['nog'] == {'2': 1} and not r['ses'], 'iPhone-like (41 everywhere): tries, goes back to High, no second try in the session', r)
        check(not r['told'], 'back where it started: nothing to tell', r['told'])
        r = await pg.evaluate(RUN, [[20, 20, 20], 120, 2, None])
        check(r['lvl'] == 0 and r['ses'] == [1, 2], 'under 28 everywhere: stays on Low (the old floor)', r)
        r = await pg.evaluate(RUN, [[60, 55, 40], 120, 2, None])
        check(r['lvl'] == 1 and r['seen'] == [2, 1] and r['ses'] == [2], 'Mid at 55: stops on Mid, only High missed', r)
        r = await pg.evaluate(RUN, [[60, 60, 60], 45, 0, None])
        check(r['lvl'] == 2 and r['seen'] == [0, 1, 2], '60 everywhere from Low: up a level per 20 s, not past High', r)
        a = await pg.evaluate(RUN, [[60, 40, 40], 4.5, 2, None]); c = await pg.evaluate(RUN, [[60, 40, 40], 5.5, 2, None])
        check(a['seen'] == [2] and c['seen'] == [2, 1], '5 s under 50 before a trial: not at 4.5 s, at 5.5 s', [a['seen'], c['seen']])
        a = await pg.evaluate(RUN, [PIX, 12.5, 2, None]); c = await pg.evaluate(RUN, [PIX, 13.5, 2, None])
        check(a['seen'] == [2, 1] and a['trial'] and c['seen'] == [2, 1, 0], '8 s on each level of a trial', [a['seen'], c['seen']])
        r = await pg.evaluate(RUN, [[20, 20, 20], 60, 2, 'high'])
        check(r['lvl'] == 2 and r['seen'] == [2], 'a level chosen by hand stays', r)
        r = await pg.evaluate(RUN, [[20, 20, 20], 60, 2, None, {'fix': True}])
        check(r['lvl'] == 2 and r['seen'] == [2], '#qfix stays', r)
        r = await pg.evaluate(RUN, [PIX, 60, 2, None, {'taps': [[7, 'auto']]}])
        check(r['lvl'] == 0 and r['ses'] == [1, 2], 'tapping Auto again in a trial does not stop it', r)
        r = await pg.evaluate(RUN, [PIX, 7, 2, None, {'taps': [[6, 'high']]}])
        check(not r['trial'] and r['lvl'] == 2 and not r['ses'], 'choosing a level by hand ends the trial, with no strike', r)
        r = await pg.evaluate(RUN, [[60, 40, 40], 8.5, 2, None, {'taps': [[3, 'mid'], [4, 'auto']]}]); c = await pg.evaluate(RUN, [[60, 40, 40], 9.5, 2, None, {'taps': [[3, 'mid'], [4, 'auto']]}])
        check(r['seen'] == [2, 1] and not r['trial'] and c['seen'] == [2, 1, 0], 'a level chosen in the phone and Auto again: the 5 s start over (no slow seconds carried from before)', [r['seen'], c['seen']])
        r = await pg.evaluate(RUN, [[60, [30, 200], 36], 30, 2, None])
        check(r['lvl'] == 0 and r['seen'] == [2, 1, 0], 'a trial judges the mean, not the last reading (Mid 30 with 200 each second\'s last tick: mean 47, steps on)', r)
        r = await pg.evaluate(RUN, [[60, 60, 60, 48], 5, 3, None])
        check(r['lvl'] == 2, 'ultra goes back to High after 3 s under 50', r)
        # the toast waits while the time away is played back (awayQuiet stood in for: setting CATCH_LEFT starts a real catch-up), and is dropped when the player chose a level meanwhile
        await pg.evaluate("() => { window._aq = awayQuiet; window.awayQuiet = () => true; }")
        r = await pg.evaluate(RUN, [PIX, 30, 2, None, {'live': True}])
        await pg.evaluate("() => { window.awayQuiet = window._aq; }")
        try: w = await (await pg.wait_for_function("() => { const t = document.getElementById('toast'); return t.classList.contains('on') && t.textContent; }", timeout=20000)).json_value()
        except Exception: w = ''
        check(not r['told'] and 'Lav' in w, 'during the time away nothing is shown; after it, the toast comes', [r['told'], w[:40]])
        await pg.evaluate("() => { window._aq = awayQuiet; window.awayQuiet = () => true; }")
        await pg.evaluate(RUN, [PIX, 30, 2, None, {'live': True}]); await pg.evaluate("() => { toastClear(); S.settings.q3d = 'low'; G3.quality('low'); window.awayQuiet = window._aq; }"); await pg.wait_for_timeout(15000)
        w = await pg.evaluate("() => { const t = document.getElementById('toast'); return t.classList.contains('on') ? t.textContent : ''; }")
        check('Auto har satt' not in w, 'a level chosen by hand meanwhile: no Auto toast', w[:40])
        await pg.evaluate("() => { S.settings.q3d = 'auto'; }")
        await ctx.close()
        # the next start: two strikes within 7 days hold, one does not, old ones are forgotten
        now = int(time.time() * 1000)
        for st, want, what in [({'2': [now]}, 2, 'one strike on High from an earlier session: the start is on High'),
                               ({'2': [now - 864e5, now]}, 1, 'two strikes on High this week: the next start is on Mid'),
                               ({'2': [now - 9 * 864e5, now - 8 * 864e5]}, 2, 'two strikes 8 days old: forgotten, the start is on High'),
                               ({'2': [now - 8.5 * 864e5, now - 864e5]}, 2, 'two strikes 7.5 days apart: not within a week, the start is on High'),
                               ({'2': [now - 6.9 * 864e5, now - 6 * 864e5]}, 1, 'two strikes, the second 6 days ago: still held (7 days from the second)'),
                               ({'2': [now - 10 * 864e5, now - 5 * 864e5]}, 1, 'two strikes 10 and 5 days ago: the first is kept past 7 days, still held')]:
            ctx, pg = await page(b, errs, {'v': 'b', 'miss': st, 'nog': {}})
            check(await pg.evaluate("G3._debug.QUAL.lvl") == want, what, st)
            await ctx.close()
        # one strike stored, missed again this session: two, and the card says auto chose it
        ctx, pg = await page(b, errs, {'v': 'b', 'miss': {'2': [now - 864e5], '1': [now - 864e5]}, 'nog': {}})
        r = await pg.evaluate(RUN, [PIX, 30, 2, None, {'keep': True}])
        check(r['hit'] == {'1': 2, '2': 2}, 'a second miss in the week stores the second strike', r['hit'])
        await pg.evaluate("() => { PHONE.show(true); PHONE.open('innst:grafikk'); }"); await pg.wait_for_timeout(600)
        card = await pg.evaluate("() => { const l = G3.learned(); return {down: l.down, auto: l.auto, text: document.getElementById('phone').innerText}; }")
        check(card['auto'] and not card['down'] and 'Auto har valgt et lavere nivå' in card['text'] and 'etter en feil i 3D-bildet' not in card['text'], 'Innstillinger, Grafikk: says auto chose a lower level, not that 3D failed', {k: card[k] for k in ('down', 'auto')})
        u = await pg.evaluate("() => { G3.unlearn(); return localStorage.getItem('dsb_qauto'); }")
        check(u is None, '«Prøv full grafikk igjen» forgets auto\'s trials', u)
        await ctx.close()
        # a crash in a trial (High to Mid) takes the cap one level below High, not below Mid
        ctx, pg = await page(b, errs)
        await pg.evaluate(RUN, [PIX, 7, 2, None, {'taps': [[6.5, 'qm']]}])
        qm = await pg.evaluate("G3._debug.qm")
        check(qm['cap'] == 1, 'a crash in a trial counts from the level the trial left', qm)
        await ctx.close()
        # a crash in a slow spell: the next trial starts from the frames after it (40), not from a sum carried over
        ctx, pg = await page(b, errs)
        r = await pg.evaluate(RUN, [[60, 40, 40], 8.5, 2, None, {'taps': [[3, 'qm']]}])
        check(r['trial'] and abs(r['fps0'] - 40) < 1, 'a crash in a slow spell: the next trial\'s start is 40, not a sum from before it', r['fps0'])
        r = await pg.evaluate(RUN, [[60, 40, 40], 8.5, 2, None, {'taps': [[4, 'mid'], [4, 'auto']]}])
        check(r['seen'] == [1] and not r['trial'], 'Mid and back to Auto with no frame between (3D not drawing; capped on Mid by the crash above): the slow seconds start over', r)
        await ctx.close()
        check(not errs, 'no page errors', errs[:3])
        await b.close()
asyncio.run(main())
