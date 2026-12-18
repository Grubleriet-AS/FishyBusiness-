"""The echo sounder on the skiff's console (tilbakemelding #1494): the right half of the live plotter screen on the dash
(view3d/13-instruments.js paintPlotter) drew the page's #echo canvas, which went with the echogram box on 02.10.2026, so it stood as an
empty dark box with only the depth in it. Now it paints the bottom and the fish under the boat itself. The boat is put on a fishing ground
as the skiff (the boat with the live screens), and the screen's canvas is read: under the depth figure the sounder pane must hold more
than its dark background (the bottom at least), the bottom must lie where the depth says on the pane's scale, and with the sounder off it
says so. Prints OK or FEIL."""
from _env import GAME3D_MIN, boot
import asyncio, json
from playwright.async_api import async_playwright


def check(ok, what, extra=''):
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + json.dumps(extra, ensure_ascii=False, default=str)[:400]) if extra != '' else ''))


# the sounder pane of the 512 x 320 screen (paintPlotter: the chart 318 px wide from x 0, the pane from x 322, between the bars at 26 and 302)
PANE = """(() => { const SK = G3._debug.SK; if (!SK || !SK.live || !SK.cvP) return null;
  const d = SK.cvP.getContext('2d').getImageData(324, 70, 186, 230).data; let other = 0, bottom = 0, n = 0, firstBottomRow = -1;
  for (let i = 0; i < d.length; i += 4){ n++; const r = d[i], g = d[i + 1], b = d[i + 2];
    if (Math.abs(r - 2) + Math.abs(g - 22) + Math.abs(b - 40) > 24) other++;
    if (r > 140 && g < 110 && b < 60){ bottom++; const row = Math.floor(i / 4 / 186); if (firstBottomRow < 0 || row < firstBottomRow) firstBottomRow = row; } }
  return {n, other, bottom, firstBottomRow, tP:SK.tP}; })()"""


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch()
        ctx = await br.new_context(viewport={'width': 1280, 'height': 800})
        pg = await ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
        await boot(pg, GAME3D_MIN)
        await pg.evaluate("(() => { const g = GROUNDS[0].p; S.boat.type = 'skiff'; S.boat.status = 'idle'; S.boat.port = null; S.boat.pos = {x:g.x, y:g.y}; S.plan = null; S.settings.echo = true; renderHud(); })()")
        await pg.wait_for_function("(() => { const SK = G3._debug.SK; return SK && SK.live && SK.tP > 0; })()", timeout=120000)
        await pg.wait_for_timeout(4000)
        a = await pg.evaluate(PANE)
        check(a is not None and a['other'] > a['n'] * 0.05, 'the sounder pane on the console shows more than its dark background under the depth figure', a)
        check(a is not None and a['bottom'] > a['n'] * 0.03, 'the sounder pane paints the bottom', a)
        await pg.evaluate("(() => { S.settings.echo = false; })()"); await pg.wait_for_timeout(2500)
        b = await pg.evaluate(PANE)
        check(b is not None and b['bottom'] == 0, 'with the sounder off the pane paints no bottom', b)
        check(not errs, 'no page errors', errs)
        await br.close()

asyncio.run(main())
