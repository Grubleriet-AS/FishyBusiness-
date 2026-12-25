"""The rain on the radar does not cover the sounder's fish (tilbakemelding #1594).

The radar picture (#radcv, ui/03h-radar.js) lies over the heat map (#heatcv, ui/03c-heat.js) on the chart plotter. With the radar on
in a shower its rain echo (up to 70 % on the dark chart, 55 % on the day chart) was painted over the fish the sounder shows, so the
heat map could not be read. This test puts a block of dense fish round the boat (heatImage forced, so the fish does not depend on the
season), heavy rain over the whole picture (precipAt forced), and reads the two canvases pixel by pixel: where the heat shows fish,
the radar canvas must be (next to) clear; where it shows none, the rain must still be there. On the dark chart and the day chart, in
both formats.
"""
from _env import GAME, boot
import asyncio, json, os
from playwright.async_api import async_playwright


def check(ok, what, extra=''):
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + str(extra)) if extra else ''))


# a sjark with the dome fishing on Senja's first ground, the plotter open over 12 km, the clock locked, heavy rain everywhere, and
# a square of dense fish (red on the scale) 1.2 km across round the boat in the sounder's picture
SETUP = """async (dark) => { const b = S.boat, g = GROUNDS[0];
  b.type = 'sjark'; applyVessel(); S.equip.radar = true; S.equip.radarA = false; delete S.settings.radar; delete S.settings.echo;
  S.mult = 0; S.t = Math.round((Date.UTC(2028, 2, 10, dark ? 22 : 11) - EPOCH) / 6e4); b.status = 'fishing'; b.port = null;
  b.pos = {x:g.p.x + 1.2, y:g.p.y + 0.8}; b.fishUntil = S.t + 600; S.plan = null;
  await mapNeed(b.pos, MAPD.simR); openPlotter(); view.cx = b.pos.x; view.cy = b.pos.y; view.z = MAP_H / 12; applyView();
  precipAt = () => 1; RADV.wx.F = null; RADV.wx.wc = null;
  heatImage = () => { const cs = HEATC.cs || 0.1, n = Math.max(2, Math.round(1.2 / cs)), c = HP.off; c.width = n; c.height = n;
    const x = c.getContext('2d'); x.fillStyle = 'rgb(214,22,30)'; x.fillRect(0, 0, n, n);
    HP.ix0 = Math.floor(b.pos.x / cs) - (n >> 1); HP.iy0 = Math.floor(b.pos.y / cs) - (n >> 1); HP.w = n; HP.h = n; return true; };
  renderBase(); scheduleStatic(); renderDyn(); heatPaint(true); radarPaint(); return {radar:radarKind(), heat:heatTier()}; }"""
# the two canvases, pixel by pixel (every 3rd), inside the radar's ring: the radar's mean alpha where the heat shows fish (alpha over
# 200), and where it shows none; and whether the rain is drawn in the picture at all
READ = """JSON.stringify((() => { heatPaint(true);
  const W = radCv.width, H = radCv.height; if (!W || heatCv.width !== W || heatCv.height !== H) return {err:'size', W, H, hw:heatCv.width, hh:heatCv.height, on:radCv.dataset.on, hon:heatCv.dataset.on};
  const R = radCv.getContext('2d').getImageData(0, 0, W, H).data, Hd = heatCv.getContext('2d').getImageData(0, 0, W, H).data;
  let fa = 0, fn = 0, ra = 0, rn = 0;
  for (let y = 0; y < H; y += 3) for (let x = 0; x < W; x += 3){ const o = (y * W + x) * 4, h = Hd[o + 3], a = R[o + 3];
    if (h > 200){ fa += a; fn++; } else if (h === 0){ ra += a; rn++; } }
  return {on:radCv.dataset.on || '', hon:heatCv.dataset.on || '', w:+radCv.dataset.w || 0, fish:fn, fishA:fn ? fa / fn : -1, dry:rn, rainA:rn ? ra / rn : -1, ms:RADV.ms, cbg:svg.parentNode.dataset.cbg || ''}; })())"""


async def run(pg, tag):
    for dark in (True, False):
        name = f'{tag} {"natt" if dark else "dag"}'
        k = await pg.evaluate(SETUP, dark)
        check(k['radar'] == 'radar' and k['heat'], f'{name}: kuppelradar og ekkolodd om bord', k)
        await pg.wait_for_timeout(5600)   # two turns of the sweep (24 rpm), so the rain is painted all round
        s = json.loads(await pg.evaluate(READ))
        print('  ', name, s)
        if 'err' in s:
            check(False, f'{name}: radarbildet og varmekartet har samme mål', s); continue
        check(s['on'] == 'radar' and s['hon'] and s['w'] > 40, f'{name}: radarbildet viser regn og varmekartet er på', {x: s[x] for x in ('on', 'hon', 'w')})
        check(s['fish'] > 200 and s['fishA'] < 20, f'{name}: regnet dekker ikke fisken på ekkoloddet (radarens dekning over fisken under 20 av 255)', {x: s[x] for x in ('fish', 'fishA')})
        check(s['dry'] > 200 and s['rainA'] > 30, f'{name}: regnet står fortsatt der ekkoloddet ikke viser fisk', {x: s[x] for x in ('dry', 'rainA')})
        await pg.screenshot(path=os.path.join(OUT, f'radarvarme_{tag}_{"natt" if dark else "dag"}.jpg'), quality=70, type='jpeg')


OUT = os.environ.get('KYST_SHOTS') or os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out')
os.makedirs(OUT, exist_ok=True)


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        errs = []
        for tag, vp in (('liggende', {'width': 1280, 'height': 800}), ('staaende', {'width': 800, 'height': 1280})):
            if os.environ.get('KYST_TUT_ONE') == 'liggende' and tag == 'staaende': continue
            pg = await (await b.new_context(viewport=vp)).new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
            await boot(pg)
            await run(pg, tag)
            await pg.close()
        await b.close()
        print('sidefeil:', errs)


asyncio.run(main())
