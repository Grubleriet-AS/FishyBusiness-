# The search in the chart plotter reads the chart's names from one small pack (ui/03f-search.js, tools/map/navnpakke.mjs, issue #1082):
# opening the field fetches the names pack and no chart pack (before, every chart pack of the coast: 62 packs, 12.1 MB), a fjord's
# name from the chart is found, and the search knows the same chart names as the chart packs hold.
import asyncio, json, re
from playwright.async_api import async_playwright
from _env import *
ok = lambda c: 'OK  ' if c else 'FEIL'

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--disable-gpu-compositing'])
        pg = await (await b.new_context(viewport={'width': 1100, 'height': 800}, has_touch=True)).new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg)
        await pg.evaluate("() => { S.tut = 0; S.settings.plotter = false; openPlotter(); renderBase(); }")
        await pg.wait_for_function("document.body.classList.contains('vplot')")
        # as along the whole coast, where most chart packs are not in: the chart close round the boat, the other tiles taken out of
        # memory, and every pack the page asks for (from the network or IndexedDB, mapFetch) written down from when the field opens
        left = await pg.evaluate("""(async () => { view.z = ZMAX; view.cx = S.boat.pos.x; view.cy = S.boat.pos.y; applyView(); renderBase();
          await new Promise(r => setTimeout(r, 1500)); const T = MAPD.man.tile, bt = [Math.floor(S.boat.pos.x / T), Math.floor(S.boat.pos.y / T)] + '';
          let n = 0; for (const pk of MAPD.byTile.values()) if (pk.kind === 'chart' && pk.tile + '' !== bt){ pk.buf = null; pk.load = null; pk.idx = null; pk.vec = {}; n++; }
          SRCH.list = null; window.ASKED = []; const f0 = mapFetch; window.mapFetch = pk => { ASKED.push(pk.file); return f0(pk); }; return n; })()""")
        await pg.click('#zsearch'); await pg.fill('#srch input', 'mefjord')
        await pg.wait_for_function("SRCH.rs && SRCH.rs.some(it => /Mefjord/.test(it.name))", timeout=120000)
        await pg.wait_for_timeout(1500)
        asked = await pg.evaluate("ASKED")
        charts = [f for f in asked if f.startswith('chart-')]; navn = [f for f in asked if f.startswith('navn-')]
        print(ok(left > 0), 'før søket er det sjøkartpakker som ikke er hentet, så prøven skiller', left)
        print(ok(len(navn) == 1 and not charts), 'å åpne søket henter navnepakken og ingen sjøkartpakker', {'navn': navn, 'chart': charts})
        f = await pg.evaluate("SRCH.rs.filter(it => /Mefjord/.test(it.name)).map(it => it.name).slice(0, 3)")
        print(ok(len(f) > 0), 'navn fra sjøkartet (fjorder) blir funnet', f)
        # the same chart names as the chart packs hold (each tile's own pack, read the way the chart draws them)
        same = json.loads(await pg.evaluate("""(async () => {
          const tiles = [...MAPD.byTile.values()].filter(pk => pk.kind === 'chart'); await Promise.all(tiles.map(mapLoad));
          const T = MAPD.man.tile, fromCharts = new Set(), fromSearch = new Set(srchItems().filter(it => it.rank >= 3).map(it => it.name));
          for (const pk of tiles) if (mapVec(pk, 'names')) for (const q of chartNamesOf(pk, 'names', 0.001, pk.tile[0] * T, pk.tile[1] * T)) fromCharts.add(q[4]);
          const miss = [...fromCharts].filter(n => !fromSearch.has(n) && !srchItems().some(it => it.name === n));
          return JSON.stringify({charts:fromCharts.size, search:fromSearch.size, miss:miss.slice(0, 5), nmiss:miss.length}); })()"""))
        print(ok(same['charts'] > 50 and same['nmiss'] == 0), 'søket kjenner de samme navnene som sjøkartpakkene', same)
        # the names pack not come (or failed): the chart pack already in for the boat's tile is searched, as before (the check of PR #1088)
        fb = json.loads(await pg.evaluate("""(() => { const T = MAPD.man.tile, bt = [Math.floor(S.boat.pos.x / T), Math.floor(S.boat.pos.y / T)] + '';
          for (const pk of MAPD.byTile.values()) if (pk.kind === 'navn' || (pk.kind === 'chart' && pk.tile + '' !== bt)){ pk.buf = null; pk.load = null; pk.idx = null; pk.vec = {}; }
          const own = [...MAPD.byTile.values()].find(pk => pk.kind === 'chart' && pk.tile + '' === bt);
          const nm = own && own.buf && mapVec(own, 'names') ? chartNamesOf(own, 'names', 0.001, own.tile[0] * T, own.tile[1] * T).map(q => q[4]).find(n => n.length > 3 && !PORTS.some(p => p.name === n)) : null;
          SRCH.list = null; const hit = !!nm && srchFind(nm.toLowerCase()).some(it => it.name === nm && it.rank >= 3);
          return JSON.stringify({nm, hit}); })()"""))
        print(ok(fb['nm'] and fb['hit']), 'uten navnepakken (ikke kommet eller feilet) finnes navnene i sjøkartpakken som alt er lastet', fb)
        print('sidefeil', errs)
        await b.close()

asyncio.run(main())
