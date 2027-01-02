"""The depth in the chart (tilbakemelding #2216): on the way in from the open sea and round Senja it was restless. Two things: the chart
painted the filling a tile has where it has no soundings (the depth model) while the game itself, the echo sounder and the numbers on
the chart take the sea floor offshore there (tileDepth), so square fields of a wrong depth lay north of Andenes; and the depth lines at
60-120 km broke into specks and dashes over rough ground. Here: the raster's depth against depthF, and the share of the lines' pixels
that lie in pieces of under 12. Round Senja, and at Bergen, Bodø and Hammerfest when the build has the whole coast. Prints OK or FEIL."""
from _env import GAME, boot
import asyncio
from playwright.async_api import async_playwright


def check(ok, what, extra=''):
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + str(extra)) if extra != '' else ''))


ENDS = 30   # loose ends per 1000 pixels of line
PLACES = [('nord for Andenes', 69.50, 16.35, 1), ('vest for Senja', 69.45, 17.0, 1), ('Bergen', 60.4, 4.9, 0), ('Bodø', 67.3, 14.1, 0), ('Hammerfest', 70.75, 23.4, 0)]
# the packs under a tile's box and a kilometre round it
LOAD = """async ([la, lo, hh]) => { const p = P(la, lo), e = hh / 1266 * 256, a = Math.floor(p.x / e) * e, b = Math.floor(p.y / e) * e, pk = mapPacksIn('sim', a - 1, b - 1, a + e + 1, b + e + 1);
  if (!pk.length) return 0; await Promise.all(pk.map(q => mapLoad(q))); return pk.every(q => q.buf) ? pk.length : 0; }"""
# a fine tile as the chart paints it on a phone (844 px high, 1.5 samples a pixel), with its depth lines in pieces (8 neighbours)
TILE = """([la, lo, hh]) => { const p = P(la, lo), kr = hh / 1266, V = {kr, lv:1, fish:false, night:false, sd:safeDepth()}, e = kr * 256, i = Math.floor(p.x / e), j = Math.floor(p.y / e);
  const t = chartTile(V, i, j, 1), n = t.cv.width, d = t.cv.getContext('2d').getImageData(0, 0, n, n).data, on = new Uint8Array(n * n);
  for (let o = 0; o < n * n; o++) on[o] = d[o * 4] === 112 && d[o * 4 + 1] === 150 && d[o * 4 + 2] === 188 ? 1 : 0;
  // the loose ends: a line's pixel with one neighbour or none that is not at the tile's edge (a whole line closes or runs off the tile)
  // (nor where it runs in to land: within three pixels of the land's colours, 232 215 166 and 224 206 150)
  const byLand = (x, y) => { for (let b = -3; b <= 3; b++) for (let a = -3; a <= 3; a++){ const X = x + a, Y = y + b; if (X < 0 || Y < 0 || X >= n || Y >= n) continue; const o = (Y * n + X) * 4; if (d[o + 2] < 180 && d[o] > 200) return true; } return false; };
  let ends = 0; for (let y = 1; y < n - 1; y++) for (let x = 1; x < n - 1; x++){ if (!on[y * n + x] || byLand(x, y)) continue; let c = -1; for (let b = -1; b <= 1; b++) for (let a = -1; a <= 1; a++) c += on[(y + b) * n + x + a]; if (c < 2) ends++; }
  let all = 0, small = 0; for (let o = 0; o < n * n; o++) if (on[o] === 1){ const q = [o]; on[o] = 2; let edge = false;
    for (let h = 0; h < q.length; h++){ const x = q[h] % n, y = q[h] / n | 0; if (!x || !y || x === n - 1 || y === n - 1) edge = true;
      for (let b = -1; b <= 1; b++) for (let a = -1; a <= 1; a++){ const X = x + a, Y = y + b; if (X >= 0 && Y >= 0 && X < n && Y < n && on[Y * n + X] === 1){ on[Y * n + X] = 2; q.push(Y * n + X); } } }
    all += q.length; if (q.length < 12 && !edge) small += q.length; }
  // the raster's own depth in the tiles' water, every fourth sample, against the game's (not by land, where the two read the shore's cells differently)
  const scr = {}, N = 64, s = e / N, img = new ImageData(N, N), step = chartRasterJob(img.data, N, N, i * e, j * e, s, s, V, null, scr); while (step());
  let bad = 0, m = 0, worst = 0; for (let y = 0; y < N; y++) for (let x = 0; x < N; x++){ const o = y * N + x; if (scr.SV[o] !== 2 || !scr.MK[o]) continue; const q = {x:i * e + (x + 0.5) * s, y:j * e + (y + 0.5) * s}; if (coastDistFar(q) < 1) continue;
    const g = depthF(q), f = Math.abs(scr.VV[o] - g); m++; if (f > 5 + 0.05 * g) bad++; worst = Math.max(worst, f); }
  return {all, small, ends:all ? ends / all * 1000 : 0, share:all ? small / all : 0, m, bad, worst:Math.round(worst)}; }"""


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 390, 'height': 844}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg)
        for name, la, lo, must in PLACES:
            for hh in (120, 60):
                if not await pg.evaluate(LOAD, [la, lo, hh]):
                    if must: check(False, name + ': kartpakkene kom', hh)
                    else: print('--   ' + name + ': ikke i dette bygget (bare Senja)')
                    continue
                r = await pg.evaluate(TILE, [la, lo, hh]); w = '%s, utsnitt %d km: ' % (name, hh)
                check(r['m'] == 0 or r['bad'] <= 0.02 * r['m'], w + 'kartet har dybden spillet har', '%d av %d punkter feil, verst %d m' % (r['bad'], r['m'], r['worst']))
                check(r['all'] > 0 and r['ends'] <= ENDS and r['share'] <= 0.08, w + 'dybdelinjene er hele, ikke prikker og streker', '%.0f løse ender per 1000 piksler, %.0f %% av %d i småbiter' % (r['ends'], 100 * r['share'], r['all']))
        print('sidefeil', errs)
        await b.close()

asyncio.run(main())
