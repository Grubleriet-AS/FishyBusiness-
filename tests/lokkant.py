"""The heat has no hard edge where one fishing location meets the next (tilbakemelding #1498, 19.12.2026). The fish's level from the
landing notes is per location (fkAvail, 03f-fiske.js), and the location of a point is that of its 2 km cell (lokOfCell), so the
density stepped along a straight 2 km cell edge where two locations met: on the chart plotter a vertical (or horizontal) line where
the heat stopped (off Smøla 28.7 -> 7.8 kg an hour across 200 m in August). The location's part is now read between the four nearest
2 km cells where they lie in different locations, as the stock is (heattest: «bestanden har ingen brå kant»).

Senja's map (the local build): every 2 km cell edge with a different location on either side, all sea, is crossed 20 m apart in four
months, with the same ground under both points (depth, slope and exposure step at the 50 m cells, which lie on the 2 km edges too);
the heat ('all' and each of cod, haddock and saithe) may differ by at most 4 % between the two sides, as 20 m inside a location does.
Before the fix the edges differed by up to 94 % (seen red on the work branch, 19.12.2026). Off Bergen (the whole coast, the arguments
60.30 5.0) a location's edge against the sea outside them all differed by 56 % with the grounds' lift (feltLiftP) on one side only. Prints OK or FEIL, then the page errors."""
from _env import GAME, boot
import asyncio, json, sys
from playwright.async_api import async_playwright

ok = lambda c: 'OK  ' if c else 'FEIL'
# another place with the whole coast in the build: python3 lokkant.py 60.30 5.0 (off Bergen, where a location meets the sea outside them all)
LAT, LON = (float(sys.argv[1]), float(sys.argv[2])) if len(sys.argv) > 2 else (69.30, 17.2)


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch()
        pg = await br.new_page(viewport={'width': 900, 'height': 700}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg)
        r = json.loads(await pg.evaluate(("""(async () => {
          const c0 = P(%s, %s); await mapNeed(c0, 30); const R = {n:0, worst:0, at:null, months:[]};
          const sea = q => { try { return !isLand(q) && !isLand({x:q.x - 0.3, y:q.y}) && !isLand({x:q.x + 0.3, y:q.y}) && !isLand({x:q.x, y:q.y - 0.3}) && !isLand({x:q.x, y:q.y + 0.3}); } catch (e){ return false; } };
          const edges = [];
          for (let ex = Math.ceil((c0.x - 28) / 2) * 2; ex <= c0.x + 28 && edges.length < 40; ex += 2)
            for (let cy = Math.floor((c0.y - 28) / 2) * 2 + 1; cy <= c0.y + 28 && edges.length < 40; cy += 2){
              const a = {x:ex - 0.01, y:cy}, b = {x:ex + 0.01, y:cy}; if (lokOfCell(a).l === lokOfCell(b).l || !sea(a) || !sea(b)) continue; edges.push([a, b]); }
          for (let ey = Math.ceil((c0.y - 28) / 2) * 2; ey <= c0.y + 28 && edges.length < 60; ey += 2)
            for (let cx = Math.floor((c0.x - 28) / 2) * 2 + 1; cx <= c0.x + 28 && edges.length < 60; cx += 2){
              const a = {x:cx, y:ey - 0.01}, b = {x:cx, y:ey + 0.01}; if (lokOfCell(a).l === lokOfCell(b).l || !sea(a) || !sea(b)) continue; edges.push([a, b]); }
          R.n = edges.length;
          // the other side with the same ground under it (depth, slope, exposure, the grounds), so only what the cell and its location give can differ
          const same = (p, qa, H) => { const keep = denPlace; denPlace = x => { const q = keep(x); return q && Object.assign(q, {d:qa.d, E:qa.E, edge:qa.edge, h:qa.h, fl:qa.fl}); };
            try { return heatSample(p, H); } finally { denPlace = keep; } };
          const rel = (u, v) => Math.abs(u - v) / Math.max(1, (u + v) / 2);
          for (const mo of [1, 4, 7, 10]){ const H = (Date.UTC(2027, mo, 15, 10) - EPOCH) / 36e5; let w = 0;
            for (const [a, b] of edges){ const va = heatSample(a, H), vb = same(b, denPlace(a), H);
              for (const sp of ['all', 'torsk', 'hyse', 'sei']){ const d = rel(heatShown(va, sp), heatShown(vb, sp)); if (d > w) w = d;
                if (d > R.worst){ R.worst = d; R.at = {mo, sp, a:+heatShown(va, sp).toFixed(2), b:+heatShown(vb, sp).toFixed(2), la:RU.lok[lokOfCell(a).l] ? RU.lok[lokOfCell(a).l].c : -1, lb:RU.lok[lokOfCell(b).l] ? RU.lok[lokOfCell(b).l].c : -1, x:+a.x.toFixed(2), y:+a.y.toFixed(2)}; } } }
            R.months.push(+w.toFixed(3)); }
          // the same 20 m inside one location, for scale
          let inside = 0; const H = (Date.UTC(2027, 7, 15, 10) - EPOCH) / 36e5;
          for (const [a] of edges.slice(0, 20)){ const q = {x:a.x - 0.9, y:a.y - 0.9}, q2 = {x:q.x + 0.02, y:q.y}; if (!sea(q) || !sea(q2) || lokOfCell(q).l !== lokOfCell(q2).l) continue;
            inside = Math.max(inside, rel(heatShown(heatSample(q, H), 'all'), heatShown(same(q2, denPlace(q), H), 'all'))); }
          R.inside = +inside.toFixed(3); return JSON.stringify(R); })()""") % (LAT, LON)))
        print(json.dumps(r, ensure_ascii=False))
        print(ok(r['n'] >= 10), 'stedet har kanter mellom to lokasjoner å prøve', r['n'])
        print(ok(r['worst'] <= 0.04), 'varmen har ingen brå kant der to lokasjoner møtes (høyst 4 % over 20 m, fire måneder)', {'verst': round(r['worst'], 3), 'per måned': r['months'], 'der': r['at']})
        print(ok(r['inside'] <= 0.04), 'inne i en lokasjon er 20 m like jevnt', r['inside'])
        print('errors:', errs[:3]); await br.close()

asyncio.run(main())
