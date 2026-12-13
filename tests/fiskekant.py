"""The fish map has no straight seams (tilbakemelding #1203, 13.12.2026): out at sea north-west of Senja (69.73° N 16.43° E) the echo
sounder showed the fish as rectangles, thick fish breaking to thin along straight lines. The lines were the depth's, not the fish's:
where Kartverket has no soundings, a coast tile holds the model's fill (about 240 m out there), and tileDepth (core/03-simulation.js)
swapped in the real sea floor (the core's layer deep) only where that floor was deeper than the fill. Over a bank (80-160 m) the fill
stayed, so the depth jumped by 80-160 m at the 10 km block where Kartverket's soundings begin and at the 50 km tile where the coast
tiles end, and depthFactor with it (0.3 against 1 for cod). Light and without 3D; Senja's map has the place. Prints OK or FEIL."""
from _env import GAME, boot
import asyncio, json
from playwright.async_api import async_playwright

ok = lambda c: 'OK  ' if c else 'FEIL'


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch()
        pg = await br.new_page(viewport={'width': 900, 'height': 700}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg)
        r = json.loads(await pg.evaluate("""(async () => {
          const c0 = P(69.73, 16.43); await mapNeed(c0, 10);
          const H = (Date.UTC(2027, 2, 1, 6) - EPOCH) / 3.6e6, R = {};
          // the depth along a line over the end of the coast tile (x 800 km), and how far the model's 240 m reaches past the block where
          // Kartverket's soundings (80-90 m there) begin (x 810 km): only the 50 m the depth is read across from the last filled cell
          let dmax = 0, at = null; for (let x = 799; x < 801; x += 0.025){ const a = depthF({x, y:318.5}), b = depthF({x:x + 0.025, y:318.5}); if (Math.abs(a - b) > dmax){ dmax = Math.abs(a - b); at = [+x.toFixed(3), +a.toFixed(0), +b.toFixed(0)]; } }
          let fill = 0; for (let x = 808; x < 812; x += 0.025) if (depthF({x, y:318.5}) > 120) fill++;
          R.dmax = +dmax.toFixed(1); R.dat = at; R.fill = fill;
          // the fish on a 12 x 12 km square round the place, 100 m apart: steps of more than half again between neighbours, and the
          // most of them on one row or column (a straight seam)
          const st = 0.1, N = 60, g = [];
          for (let j = -N; j <= N; j++){ const row = []; for (let i = -N; i <= N; i++){ const q = {x:c0.x + i * st, y:c0.y + j * st}; row.push(isLand(q) ? null : heatValue(heatSample(q, H), 'all')); } g.push(row); }
          let n = 0; const col = {}, row = {};
          for (let j = 0; j < g.length; j++) for (let i = 0; i < g.length; i++){ const a = g[j][i]; if (a == null) continue;
            const b = g[j][i + 1], c = g[j + 1] && g[j + 1][i];
            if (b != null && Math.max(a, b) > 5 && Math.max(a / b, b / a) > 1.5){ n++; col[i] = (col[i] || 0) + 1; }
            if (c != null && Math.max(a, c) > 5 && Math.max(a / c, c / a) > 1.5){ n++; row[j] = (row[j] || 0) + 1; } }
          R.steps = n; R.line = Math.max(0, ...Object.values(col), ...Object.values(row));
          // the depth where the fill gave way: the real floor of the bank, not the model's 240 m
          R.bank = +depthF({x:805, y:318.5}).toFixed(0); R.deep = +deepAt({x:805, y:318.5}).toFixed(0);
          return JSON.stringify(R); })()"""))
        print(json.dumps(r, ensure_ascii=False))
        print(ok(r['dmax'] < 25), 'the depth has no step over the end of the coast tile (at most 25 m in 25 m)', (r['dmax'], r['dat']))
        print(ok(r['fill'] <= 4), "the model's fill does not reach past where the soundings begin (at most 100 m of 4 km deeper than 120 m)", r['fill'])
        print(ok(abs(r['bank'] - r['deep']) < 5), "over the bank the depth is the sea floor, not the model's fill", (r['bank'], r['deep']))
        print(ok(r['line'] <= 10), 'the fish has no straight seam: no row or column of 12 km with steps of half again over more than 1 km', (r['line'], r['steps']))
        print('errors:', errs[:3]); await br.close()

asyncio.run(main())
