"""The semi-diesel's thumps through a stalled main thread (ui/10e-sound.js; tilbakemelding #690, 04.12.2026): the wooden boat's engine
is nothing but thumps scheduled ahead from the 100 ms tick, so a main thread busy for longer than the look-ahead (a heavy frame on a
slow phone) left the engine silent until the next tick. After one such stall the look-ahead must grow, so the next stall of the same
length is bridged without a gap; on a smooth page it stays as it was. Prints OK or FEIL."""
from _env import boot, GAME_TUT
import asyncio
from playwright.async_api import async_playwright


def check(ok, what, extra=''):
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + str(extra)) if extra else ''))


# busy the main thread for ms milliseconds, then let the ticks run again; returns the stall's [start, end] in performance.now() ms
STALL = """async ms => { const t0 = performance.now(); while (performance.now() - t0 < ms){} const t1 = performance.now();
  await new Promise(r => setTimeout(r, 500)); return [t0, t1]; }"""
# the longest gap between two thumps that lie round the stall
GAP = """([t0, t1]) => { const a = window.__F.filter(x => x > t0 - 400 && x < t1 + 300).sort((x, y) => x - y); let g = 0;
  for (let i = 1; i < a.length; i++) g = Math.max(g, a[i] - a[i - 1]); return {gap:Math.round(g), n:a.length, T:Math.round(SND.LV.semiT * 1000)}; }"""


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
        pg = await (await b.new_context(viewport={'width': 1100, 'height': 760})).new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        # the chart (no 3D frames: SwiftShader's own long frames would stall the page more than the test does, and the 3D view takes
        # the firings off SND.FIRES for its smoke, so they are counted as they are pushed)
        await boot(pg, GAME_TUT + ',vis1#notut,no3d')
        await pg.wait_for_function("SIMREADY && S.boat.status === 'port'", timeout=60000)
        await pg.mouse.click(600, 380); await pg.wait_for_timeout(500)
        st = await pg.evaluate("[SND.started, SND.state, !!BOAT.semi]")
        check(st[0] and st[1] == 'running' and st[2], 'lyden går, og båten er trebåten med semidiesel', st)
        await pg.evaluate("(() => { const b = S.boat; b.status = 'sailing'; b.port = null; b.v = BOAT.vmax * 0.9; S.plan = {wps:[{x:b.pos.x + 3, y:b.pos.y}], idx:0, speed:BOAT.vmax, returning:false}; })()")
        # the firings at the revolutions of a boat under way whatever the sim makes of her speed (0.14-0.17 s apart)
        await pg.evaluate("(() => { BOAT.rpm = [700, 850]; window.__F = []; const F = SND.FIRES; F.push = function (x){ window.__F.push(x.at); return Array.prototype.push.call(this, x); }; })()")
        await pg.wait_for_timeout(2500)
        # under way the thumps come at their own spacing
        calm = await pg.evaluate("(() => { const t = performance.now(); return [t - 800, t - 300]; })()"); gc = await pg.evaluate(GAP, calm)
        check(gc['n'] > 3 and gc['gap'] < 1.5 * gc['T'], 'under seiling kommer motorslagene jevnt', {'calm': gc, 'la': await pg.evaluate("SND.LV.semiLA")})
        s1 = await pg.evaluate(STALL, 600); g1 = await pg.evaluate(GAP, s1)
        await pg.wait_for_timeout(1000)
        s2 = await pg.evaluate(STALL, 600); g2 = await pg.evaluate(GAP, s2)
        check(g2['T'] > 0 and g2['gap'] < 1.5 * g2['T'], 'etter en stopp i hovedtråden dekker motorslagene den neste stoppen like lang (ingen pause i motoren)', {'first': g1, 'second': g2})
        # ticks on time (here back to back) bring the look-ahead back to the quarter of a second it always was
        la = await pg.evaluate("(() => { const a = SND.LV.semiLA; for (let i = 0; i < 700; i++) SND.tick(); return [a, SND.LV.semiLA]; })()")
        check(la[0] is not None and la[0] > 0.6 and la[1] == 0.25, 'forspranget vokser etter en stopp og går tilbake til 0,25 s når tikkene kommer i tide', la)
        print('errors:', errs[:5])
        await b.close()


asyncio.run(main())
