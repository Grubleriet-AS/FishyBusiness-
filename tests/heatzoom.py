"""The heat map on the chart plotter zoomed far in (tilbakemelding #1420: the game froze while fishing when the chart was zoomed out
and in). The heat's blur was set in screen pixels as a twentieth of the ring's radius, so zoomed in to a harbour (ZMAX) the sonar's
ring is thousands of pixels and the blur hundreds, painted anew every 100 ms while the chart moves: 0.3 s a paint on a PC. Checks,
in portrait on a phone-like screen (two device pixels a CSS pixel), off Trøndelag with the simple sounder and the sonar:
- a paint of the heat (with the canvas flushed) far in costs no more than at the plotter's usual zoom (twice that, or 40 ms);
- it looks the same as before: the heat picture painted the old way (blur in screen pixels) and the new differ by under 2 of 255 on
  average per channel, at ten zoom levels up to ZMAX;
- a zoom in and out, 1.5 s each way, holds no frame up longer with the heat on than with the echo sounder off (plus 150 ms).
Prints OK or FEIL per check, then the page errors.
"""
from _env import boot
import asyncio, json
from playwright.async_api import async_playwright


failures = 0


def check(ok, what, extra=''):
    global failures
    if not ok:
        failures += 1
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + str(extra)) if extra else ''))


SETUP = """(([tier, echo]) => { const b = S.boat, p = P(63.85, 9.3);   // Frohavet, off Trøndelag
  S.t = Math.round((Date.UTC(2028, 2, 10, 9) - EPOCH) / 6e4); S.stock = initStock(); S.mult = 1; S.tut = 0;
  b.status = 'fishing'; b.port = null; b.pos = {...p}; b.fishUntil = S.t + 600; b.gear = true; b.ice = 150; S.plan = null;
  S.equip.chirp = tier !== 'basic'; S.equip.sonar = tier === 'sonar'; S.equip.plotter = true; S.settings.chart = 'fish';
  S.settings.echo = echo; S.settings.sonar = echo; delete S.settings.heatSp;
  heatReset(); openPlotter(); view.cx = b.pos.x; view.cy = b.pos.y; view.z = MAP_H / 9; applyView(); renderBase(); scheduleStatic(); renderDyn(); renderPanel(); heatTick();
  return JSON.stringify({land:isLand(p), tier:heatTier()}); })"""
DONE = "!HEATC.busy && HEATC.qi >= HEATC.queue.length && HEATC.cells.size > 0"

# a paint of the heat at the zoom z, the canvas flushed (getImageData waits for the drawing); the best of three
COST = """(z) => { view.z = z; applyView(); let best = 1e9;
  for (let n = 0; n < 3; n++){ const t0 = performance.now(); heatPaint(); heatCv.getContext('2d').getImageData(0, 0, 1, 1); best = Math.min(best, performance.now() - t0); }
  return best; }"""

# the heat painted now against the same picture painted the old way (one blur in screen pixels over the whole upscaled picture)
LOOK = """(z) => { view.z = z; applyView(); heatPaint();
  const W = heatCv.width, H = heatCv.height, r = svg.getBoundingClientRect(), k = W / (MAP_H / view.z * (r.width / r.height)), hh = MAP_H / view.z, ww = hh * (r.width / r.height);
  const x0 = view.cx - ww / 2, y0 = view.cy - hh / 2, cs = HEATC.cs, rad = HEAT.tiers[heatTier()].r * k;
  const ref = document.createElement('canvas'); ref.width = W; ref.height = H; const g = ref.getContext('2d');
  g.imageSmoothingEnabled = true; g.imageSmoothingQuality = 'high'; g.filter = 'blur(' + Math.max(2, rad * 0.05).toFixed(1) + 'px)';
  g.drawImage(HP.off, (HP.ix0 * cs - x0) * k, (HP.iy0 * cs - y0) * k, HP.w * cs * k, HP.h * cs * k); g.filter = 'none';
  const a = heatCv.getContext('2d').getImageData(0, 0, W, H).data, b = g.getImageData(0, 0, W, H).data; let d = 0, on = 0, ref0 = 0;
  for (let i = 0; i < a.length; i++){ d += Math.abs(a[i] - b[i]); if ((i & 3) === 3){ if (a[i] > 20) on++; if (b[i] > 20) ref0++; } }
  return JSON.stringify({diff:d / a.length, on:on / (W * H), ref:ref0 / (W * H)}); }"""

# a zoom from the usual view in to ZMAX and out again, a step every 30 ms as a pinch gives them; the longest gap between frames
SWEEP = """() => new Promise(res => { const z0 = MAP_H / 9, n = 50; let i = 0, last = performance.now(), worst = 0, go = true;
  const raf = () => { const t = performance.now(); worst = Math.max(worst, t - last); last = t; if (go) requestAnimationFrame(raf); }; requestAnimationFrame(raf);
  const step = () => { const u = i < n ? i / n : 2 - i / n; view.z = z0 * Math.pow(ZMAX / z0, u); applyView(); scheduleStatic(); i++;
    if (i <= 2 * n) setTimeout(step, 30); else setTimeout(() => { go = false; res(worst); }, 600); };
  step(); })"""


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--disable-gpu-compositing', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        ctx = await b.new_context(viewport={'width': 400, 'height': 640}, device_scale_factor=2, has_touch=True)
        pg = await ctx.new_page()
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg)
        await pg.wait_for_function("typeof DEPTH !== 'undefined' && DEPTH", timeout=60000)
        # The start harbour can be hundreds of km away. Load the fishing ground before isLand or the first sample.
        await pg.evaluate('() => mapNeed(P(63.85, 9.3), MAPD.simR)')
        for tier in ('basic', 'sonar'):
            r = json.loads(await pg.evaluate(SETUP, [tier, True])); await pg.wait_for_function(DONE, timeout=30000); await pg.wait_for_timeout(500)
            check(not r['land'] and r['tier'] == tier, f'{tier}: båten fisker på sjøen utenfor Trøndelag med {tier}', r)
            z0, zmax = await pg.evaluate('[MAP_H / 9, ZMAX]')
            usual = await pg.evaluate(COST, z0); far = await pg.evaluate(COST, zmax)
            check(far <= max(40, 2 * usual), f'{tier}: varmen tegnes helt inne (ZMAX) like raskt som på vanlig zoom (høyst det doble, eller 40 ms)', {'vanlig ms': round(usual, 1), 'ZMAX ms': round(far, 1)})
            for z in (40, 60, 80, 100, 120, 160, 200, 240, 280, zmax):
                name = 'ZMAX' if z == zmax else f'z {z}'
                r = json.loads(await pg.evaluate(LOOK, z))
                check(r['diff'] < 2 and r['on'] > 0.02 and abs(r['on'] - r['ref']) < 0.01, f'{tier}: varmen ser ut som før ved {name} (snittavvik under 2 av 255)', {k: round(v, 3) for k, v in r.items()})
            await pg.screenshot(path=f'heatzoom_{tier}.png')
            # Warm the chart once. Toggle only the instruments between measured sweeps. Reopening the plotter
            # only for the second sweep also resets the view, stock and base layers on that side of the comparison.
            await pg.evaluate(SETUP, [tier, False]); await pg.wait_for_timeout(500); await pg.evaluate(SWEEP)
            check(await pg.evaluate("heatCv.dataset.on === ''"), f'{tier}: varmelaget er av under referansemålingen')
            without = await pg.evaluate(SWEEP)
            await pg.evaluate("() => { S.settings.echo = S.settings.sonar = true; heatReset(); heatTick(); }")
            await pg.wait_for_function(DONE, timeout=30000)
            await pg.wait_for_function('tier => heatCv.dataset.on === tier', arg=tier, timeout=30000)
            check(await pg.evaluate('heatCv.dataset.on') == tier, f'{tier}: varmelaget er på før zoom')
            with_heat = await pg.evaluate(SWEEP)
            check(await pg.evaluate('heatCv.dataset.on') == tier, f'{tier}: varmelaget er fortsatt på etter zoom')
            check(with_heat <= without + 150, f'{tier}: zoom inn og ut holder ingen skjermramme lenger med varmen på enn uten (+150 ms)', {'med ms': round(with_heat), 'uten ms': round(without)})
        check(not errs, 'ingen sidefeil', errs)
        await b.close()

asyncio.run(main())
raise SystemExit(1 if failures else 0)
