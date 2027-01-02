"""The chart in 2D (phase K7 of the coast plan, ui/03a-chart.js and paintChart in ui/03-map.js): zoom from the whole country to a
harbour with the coast at the level of detail for the view (coast0 from the core, coast1 and coast2 from the chart packs), the
graticule and the place names from the map packs, the chart near in agreeing with the route check (legClear takes the 25 m mask as
land), touch panning and pinching on the chart, and the time to paint each level with the CPU slowed four times (as a mid-range
phone). Lying and standing like a tablet. Prints OK or FEIL per check."""
from _env import GAME, boot
import asyncio, json
from playwright.async_api import async_playwright


def check(ok, what, extra=''):
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + str(extra)) if extra else ''))


# set the view (centre in km, height in km) and wait for the packs it needs; then paint with the CPU slowed and give the time
SETV = """([cx, cy, hh]) => { view.cx = cx; view.cy = cy; view.z = MAP_H / hh; applyView(); scheduleStatic(); return 1; }"""
READY = """() => { const r = svg.getBoundingClientRect(), hh = MAP_H / view.z, ww = hh * r.width / r.height, x0 = view.cx - ww / 2, y0 = view.cy - hh / 2;
  return (chartLevel(hh) === 0 && (!MAPD.chart0 || !!MAPD.chart0.buf)) || chartLevel(hh) !== 0 && ['sim', 'chart'].every(k => mapPacksIn(k, x0, y0, x0 + ww, y0 + hh).every(pk => pk.buf)); }"""
# the first picture (the tiles kept, the rest coarse) and the whole chart fine (chartFlush paints the queued tiles at once)
PAINT = """() => { clearTimeout(chartTimer); const t0 = performance.now(); paintChart(1); const t1 = performance.now(); chartFlush(); const ms = performance.now() - t0; renderStatic(); return [t1 - t0, ms]; }"""
# a canvas pixel's colour at a point of the map (km), and the names drawn
PIX = """(pts) => { const r = svg.getBoundingClientRect(), W = chartCv.width, H = chartCv.height, hh = MAP_H / view.z, ww = hh * r.width / r.height, x0 = view.cx - ww / 2, y0 = view.cy - hh / 2, c = chartCv.getContext('2d');
  return pts.map(p => { const i = Math.floor((p.x - x0) / ww * W), j = Math.floor((p.y - y0) / hh * H); if (i < 0 || j < 0 || i >= W || j >= H) return null; return Array.from(c.getImageData(i, j, 1, 1).data.slice(0, 3)); }); }"""
# the start's load of chart0 once more, slowed by 600 ms, as it is under way when the chart is painted
C0AGAIN = """() => { const pk = MAPD.chart0; pk.buf = null; pk.load = null; pk.idx = null; pk.vec = {}; for (const k of [...CHARTV.paths.keys()]) if (k.startsWith('p0:')) CHARTV.paths.delete(k);
  const f = mapFetch; mapFetch = q => q === pk ? new Promise(r => setTimeout(r, 600)).then(() => f(q)) : f(q);
  window.__c0 = (typeof chart0Load === 'function' ? chart0Load() : mapLoad(pk)).then(() => { mapFetch = f; }); CT.key = ''; }"""
NAMES = "[...document.querySelectorAll('#gStatic text')].map(t => t.textContent)"
LANDC = [(232, 215, 166), (204, 214, 172), (224, 206, 150)]
SEAC = [(249, 251, 252), (167, 203, 235), (134, 180, 223), (59, 106, 165)]
near = lambda c, cs: any(sum(abs(a - b) for a, b in zip(c, q)) < 18 for q in cs)


async def run(p, w, h, tag, full):
    b = await p.chromium.launch(args=['--disable-gpu-compositing'])
    ctx = await b.new_context(viewport={'width': w, 'height': h}, has_touch=True)
    pg = await ctx.new_page(); cdp = await ctx.new_cdp_session(pg); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    await boot(pg)
    await pg.evaluate("() => { S.settings.plotter = false; S.settings.chartNight = 'day'; openPlotter(); renderBase(); }")   # the day colours (the night ones are checked on their own)
    await pg.wait_for_function("document.body.classList.contains('vplot') && !!MAPD.core && !!MAPD.core.buf", timeout=60000)
    print('--', tag, w, 'x', h)
    P = lambda la, lo: pg.evaluate("([a, b]) => P(a, b)", [la, lo])
    home = await pg.evaluate("PORTS[0].p")
    levels = [('hele landet', 725, 900, 1800, 0), ('regionen', 850, 355, 100, 1), ('fjorden', home['x'], home['y'], 20, 1), ('havna', home['x'], home['y'], 2.2, 2)]
    times = {}; firsts = {}
    # the whole frame's coast (chart0) comes after the start (ui/11-boot.js chart0Load): a chart painted while that load is under way
    # is painted again by itself when it comes, without the view being moved. Seen red 12.11.2026 with the load as it was (no
    # chartCame after it): the three land points stayed sea ([167, 203, 235]) until the next paint.
    await pg.wait_for_function("!MAPD.chart0 || !!MAPD.chart0.buf", timeout=60000)
    if await pg.evaluate("!!MAPD.chart0"):
        await pg.evaluate(C0AGAIN)
        await pg.evaluate(SETV, [725, 900, 1800]); await pg.evaluate("() => { clearTimeout(chartTimer); paintChart(1); }")
        pts0 = [await P(60.2, 7.6), await P(64.0, 13.5), await P(69.3, 20.3)]
        c0 = await pg.evaluate(PIX, pts0); await pg.evaluate("window.__c0"); await pg.wait_for_timeout(1500); c1 = await pg.evaluate(PIX, pts0)
        check(all(x is not None and near(x, LANDC) for x in c1), 'hele rammens kyst (chart0) som kommer mens kartet står oppe, males inn av seg selv', [c0, c1])
    for name, cx, cy, hh, lv in levels:
        await pg.evaluate(SETV, [cx, cy, hh]); await pg.wait_for_function(READY, timeout=30000)
        await pg.evaluate(PAINT)   # the first paint unpacks the blocks and builds the paths; the second is the one a moving chart repaints
        await cdp.send('Emulation.setCPUThrottlingRate', {'rate': 4})
        await pg.evaluate("() => { CT.key = ''; }")   # the tiles of the first paint go, so the time is a fresh view's
        first, ms = await pg.evaluate(PAINT)
        # the better of two paints: the throttling is an emulation, and one sample of the fjord's paint went from 2,0 to 3,2 s on the same build
        # (the raster tiles in chartFlush; the vectors take 15 ms), with the load of the machine
        await pg.evaluate("() => { CT.key = ''; }"); first2, ms2 = await pg.evaluate(PAINT); first, ms = min(first, first2), min(ms, ms2)
        await cdp.send('Emulation.setCPUThrottlingRate', {'rate': 1})
        got = await pg.evaluate("chartLevel(MAP_H / view.z)"); times[name] = round(ms); firsts[name] = round(first)
        check(got == lv, name + ': detaljnivå ' + str(lv), got)
        names = await pg.evaluate(NAMES)
        if name == 'hele landet':
            # (Lyngen is probed inside the alps, 69,3 N 20,3 E: the point at 69,6 N 19,0 E lay on the coast's own stroke at this scale, which
            # the standing layout's pixel grid hit and the lying one missed, so the check failed standing in the regression of 24.10.2026)
            pts = [await P(60.2, 7.6), await P(64.0, 13.5), await P(69.3, 20.3), await P(67.5, 6.0), await P(63.0, 2.5)]
            c = await pg.evaluate(PIX, pts)   # standing, the sea points can be off the screen (None)
            check(any(c[:3]) and all(x is None or near(x, LANDC) for x in c[:3]) and all(x is None or near(x, SEAC) or x[2] > x[0] for x in c[3:]), 'hele landet: Hardangervidda, Børgefjell og Lyngen er land (ingen sømmer mellom landbitene), Norskehavet er sjø (kysten fra kjernen)', c)
            # the four cities that are inside the view (standing, the view is narrower)
            want = await pg.evaluate("(() => { const r = svg.getBoundingClientRect(), hh = MAP_H / view.z, ww = hh * r.width / r.height; return chartNamesOf(MAPD.core, 'names0', 0.01, 0, 0).filter(q => ['Oslo', 'Bergen', 'Trondheim', 'Tromsø'].includes(q[4]) && Math.abs(q[0] - view.cx) < ww / 2 - 30 && Math.abs(q[1] - view.cy) < hh / 2 - 10).map(q => q[4]); })()")
            check(len(want) >= 3 and all(n in names for n in want), 'hele landet: byene står på kartet (navn fra kjernen)', (want, [n for n in want if n not in names]))
            grid = await pg.evaluate("CHARTV.grid")
            check(grid and grid[2] >= 4 and grid[0] >= 1, 'hele landet: gradnettet går med hele grader', grid)
            if full:
                await pg.screenshot(path='chart_land.png')
        if name == 'regionen':
            pts = [await P(69.33, 17.45)] + await pg.evaluate("GROUNDS.slice(0, 3).map(g => g.p)")
            c = await pg.evaluate(PIX, pts)
            check(c[0] and near(c[0], LANDC) and not any(x and near(x, LANDC) for x in c[1:]), 'regionen: Senja er land, tre av feltene sjø (coast1 fra kartpakkene)', c)
            fj = ('Malangen', 'Andfjorden') if full else ()   # standing, the view is narrower and the fjords' names lie outside it
            # the harbours' labels come first and a place name that covers one is dropped (kartplotter.md, 03a-chart.js chartNamesSvg): since
            # the coast's receivers and Vangshamn got labels, Malangen's turned name meets Botnhamn's and Vangshamn's lying, so the fjords are
            # checked as the packs place them with no harbour in the way (chartNamesSvg with nothing taken), and the island and the town as drawn
            free = await pg.evaluate("""() => { const vr = svg.getBoundingClientRect(), vhh = MAP_H / view.z / 2 + 0.5, vww = vhh * (vr.width / (vr.height || 1)) + 0.5, u = 1 / view.px;
              const t = document.createElement('div'); t.innerHTML = '<svg>' + chartNamesSvg(view.cx - vww, view.cy - vhh, view.cx + vww, view.cy + vhh, u, []) + '</svg>'; return [...t.querySelectorAll('text')].map(e => e.textContent); }""")
            check('Senja' in names and 'Finnsnes' in names and all(n in free for n in fj), 'regionen: Senja og byene har navn, og fjordene er plassert (vist der ingen havn står i veien)', (names, [n for n in fj if n not in free]))
            # the night colours (the user's list 04.10.2026): the sea dark at night, light by day, and the overlay takes the dark look
            nc = []
            for m in ('night', 'day'):
                await pg.evaluate("(m) => { S.settings.chartNight = m; renderBase(); }", m); await pg.evaluate(PAINT)
                nc.append([await pg.evaluate(PIX, pts[1:]), await pg.evaluate("svg.classList.contains('plot')")])
            await pg.evaluate("() => { S.settings.chartNight = 'day'; renderBase(); }"); await pg.evaluate(PAINT)
            dark = lambda c: c is None or sum(c) < 200 or list(c) == [78, 118, 160]   # (a depth line in the night colours is no sea)
            check(all(dark(x) for x in nc[0][0]) and any(nc[0][0]) and nc[0][1] and not any(x and dark(x) for x in nc[1][0]) and not nc[1][1], 'nattmodus: sjøen er mørk om natta og lys om dagen, og merkene får den mørke stilen', nc)
            if full:
                await pg.screenshot(path='chart_region.png')
        if name == 'havna':
            # near in the chart shows what legClear takes as land: compare a grid of pixels with isLand
            r = await pg.evaluate("""() => { const r = svg.getBoundingClientRect(), W = chartCv.width, H = chartCv.height, hh = MAP_H / view.z, ww = hh * r.width / r.height, x0 = view.cx - ww / 2, y0 = view.cy - hh / 2, c = chartCv.getContext('2d'), d = c.getImageData(0, 0, W, H).data, out = [];
              for (let a = 0; a < 60; a++) for (let b2 = 0; b2 < 40; b2++){ const i = Math.floor((a + 0.5) / 60 * W), j = Math.floor((b2 + 0.5) / 40 * H), o = (j * W + i) * 4; const q = {x:x0 + (i + 0.5) / W * ww, y:y0 + (j + 0.5) / H * hh}, L = isLand(q) ? 1 : 0, e = 0.015;
                // a point within 15 m of the mask's edge does not count: the chart draws that edge as a smooth line between the 25 m cells
                const edge = [[e, 0], [-e, 0], [0, e], [0, -e]].some(([u, v]) => (isLand({x:q.x + u, y:q.y + v}) ? 1 : 0) !== L); out.push([d[o], d[o + 1], d[o + 2], edge ? -1 : L]); }
              return out; }""")
            agree = n = land = 0
            for R, G, B, L in r:
                if L < 0: continue
                c = (R, G, B); isl = near(c, LANDC); iss = near(c, SEAC) and not isl
                if not (isl or iss): continue
                n += 1; agree += (isl == bool(L)); land += isl
            check(n > 1500 and agree / n >= 0.995 and 0.05 < land / n < 0.95, 'havna: kartet viser det ruta regner som land (vektorkysten med moloene, 4.19), %d av %d punkter like' % (agree, n), round(agree / max(n, 1), 4))
            check(len(names) >= 3, 'havna: stedsnavn nær inne', names[:12])
            if full:
                await pg.screenshot(path='chart_harbour.png')
    print('tegnetid med CPU strupet 4x (ms), første bilde:', json.dumps(firsts, ensure_ascii=False), 'hele kartet fint:', json.dumps(times, ensure_ascii=False))
    check(max(times.values()) < 2500, 'tegnetiden for hele kartet fint er under 2,5 s på hvert nivå med CPU strupet 4x', times)
    check(max(firsts.values()) < 600, 'det første bildet (grove fliser) kommer innen 0,6 s på hvert nivå med CPU strupet 4x', firsts)
    # dragging the chart half a view at the fjord level: the next frame has no dark or empty pixel (the tiles kept are drawn where
    # they now are, the new ones coarse), and a little later every tile is fine
    await pg.evaluate(SETV, [home['x'], home['y'], 20]); await pg.wait_for_function(READY, timeout=30000); await pg.evaluate(PAINT)
    pan = await pg.evaluate("""() => new Promise(res => { const hh = MAP_H / view.z; view.cx += hh * 0.5; applyView(); requestAnimationFrame(() => {
      const W = chartCv.width, H = chartCv.height, d = chartCv.getContext('2d').getImageData(0, 0, W, H).data; let bad = 0, n = 0;
      for (let a = 0; a < 50; a++) for (let b = 0; b < 30; b++){ const o = (Math.floor((b + 0.5) / 30 * H) * W + Math.floor((a + 0.5) / 50 * W)) * 4; n++; if (d[o + 3] < 255 || (d[o] < 40 && d[o + 1] < 50 && d[o + 2] < 60)) bad++; }
      res({bad, n, kept:CT.tiles.size}); }); })""")
    await pg.wait_for_timeout(1500)
    left = await pg.evaluate("CT.job.length")
    check(pan['bad'] == 0 and left == 0, 'kartet dras et halvt utsnitt: ingen mørke eller tomme piksler i neste bilde, og alle flisene er fine etter 1,5 s', (pan, left))

    if full:
        # touch: one finger pans the chart, two pinch it out to the whole region and beyond the old limit (0.8)
        await pg.evaluate(SETV, [home['x'], home['y'], 20]); await pg.wait_for_timeout(300)
        r = await pg.evaluate("(() => { const q = svg.getBoundingClientRect(); return {x:q.x + q.width / 2, y:q.y + q.height / 2, px:view.px, cx:view.cx, cy:view.cy}; })()")
        x, y = r['x'], r['y']
        await cdp.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': x, 'y': y, 'id': 0}]})
        for k in range(1, 11):
            await cdp.send('Input.dispatchTouchEvent', {'type': 'touchMove', 'touchPoints': [{'x': x - 20 * k, 'y': y - 10 * k, 'id': 0}]}); await asyncio.sleep(0.03)
        await cdp.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []}); await asyncio.sleep(0.3)
        v = await pg.evaluate("({cx:view.cx, cy:view.cy, n:S.draft.length})")
        dx, dy = (v['cx'] - r['cx']) * r['px'], (v['cy'] - r['cy']) * r['px']
        check(abs(dx - 200) < 12 and abs(dy - 100) < 12 and v['n'] == 0, 'berøring: én finger drar kartet 200 x 100 px uten å sette et punkt', (round(dx), round(dy)))
        await cdp.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': x - 200, 'y': y, 'id': 0}, {'x': x + 200, 'y': y, 'id': 1}]})
        for k in range(1, 13):
            s = 200 - 15 * k
            await cdp.send('Input.dispatchTouchEvent', {'type': 'touchMove', 'touchPoints': [{'x': x - s, 'y': y, 'id': 0}, {'x': x + s, 'y': y, 'id': 1}]}); await asyncio.sleep(0.03)
        await cdp.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []}); await asyncio.sleep(0.4)
        z = await pg.evaluate("view.z")
        want = (await pg.evaluate("MAP_H")) / 200   # 20 km tall, fingers from 400 to 40 px apart
        check(z < 0.8 and abs(z / want - 1) < 0.1, 'berøring: to fingre knipser kartet ut forbi den gamle grensen', (round(z, 3), round(want, 3)))
        await pg.wait_for_timeout(600)
        await pg.screenshot(path='chart_pinch.png')
    # the places only from PLACE_Z, Kartverket's sea names only from FELT_S_Z, and the zoom to ZMAX 320 (Jonas 11.11.2026)
    Z = await pg.evaluate("""(() => { const at = (x, y, z) => { view.cx = x; view.cy = y; view.z = z; applyView(); renderStatic(); renderDyn(); };
      const n = q => document.querySelectorAll('#map ' + q).length, hp = portById(S.home).p, out = {};
      at(hp.x, hp.y, PLACE_Z * 0.8); out.far = [n('.pi'), n('.rorbu'), n('.lbl-port')];
      at(hp.x, hp.y, PLACE_Z); out.near = [n('.pi'), n('.rorbu'), n('.lbl-port')];
      const far = PORTS.find(p => !placeOwn(p) && dist(p.p, hp) > 20); const tap = z => { at(far.p.x, far.p.y, z); S.draft = []; addWaypoint({x:far.p.x, y:far.p.y}); const hit = S.draft.some(w => w.port === far.id); S.draft = []; return hit; };
      out.tapNear = tap(PLACE_Z); out.tapFar = tap(PLACE_Z * 0.8);
      const h = P(70.66, 23.68), ks = () => [...document.querySelectorAll('#map .lbl-felt')].filter(e => e.getAttribute('data-k') === 's').length, kf = () => document.querySelectorAll('#map .lbl-felt').length;
      at(h.x, h.y, 2); out.z2 = [ks(), kf()]; at(h.x, h.y, FELT_S_Z * 0.9); out.zb = [ks(), kf()]; at(h.x, h.y, FELT_S_Z); out.z6 = [ks(), kf()];
      out.zmax = clamp(1e9, ZMIN, ZMAX); out.pz = PLACE_Z; out.sz = FELT_S_Z; return out; })()""")
    check(Z['far'][0] >= 1 and Z['far'][0] <= 2 and Z['far'][1] == 0 and Z['far'][2] == 0, f'langt ute (view.z {Z["pz"] * 0.8:.2f}): bare spillerens egne steder står i kartet, ingen rorbuer og ingen stedsnavn', Z['far'])
    check(Z['near'][0] > 4 and Z['near'][2] > 4, f'fra view.z {Z["pz"]}: mottakene, verftene og butikkene står med navn', Z['near'])
    check(Z['tapNear'] is True and Z['tapFar'] is False, 'et trykk på et sted går dit når stedet vises, og ikke langt ute der det er skjult', [Z['tapNear'], Z['tapFar']])
    check(Z['z2'][0] == 0 and Z['z2'][1] > 5 and Z['zb'][0] == 0 and Z['z6'][0] > 0, f'Hammerfest: Kartverkets sjønavn står først fra view.z {Z["sz"]} (feltnavnene fra 2)', [Z['z2'], Z['zb'], Z['z6']])
    check(Z['zmax'] == 320, 'kartet kan zoomes inn til view.z 320', Z['zmax'])
    await check_queue(pg)
    check(not errs, 'ingen sidefeil', errs[:3])
    await b.close()


async def check_queue(pg):
    # Move before the first six loads can finish (one JS task). The chart can drop its own waiting
    # tiles, never a load already shared with the simulation or a route's separate warm-up queue.
    await pg.wait_for_function("!CHQ.n && !CHQ.q.length && !CT.came")
    q = await pg.evaluate("""() => {
      const show = (p, km) => { view.cx = p.x; view.cy = p.y; view.z = MAP_H / km;
        applyView(); clearTimeout(chartTimer); paintChart(1); };
      const bergen = P(60.393, 5.312), south = P(58.146, 8);
      show(bergen, 140);
      const queued = CHQ.q.length, active = [...CT.want].filter(pk => !CHQ.q.includes(pk));
      chartWarm([P(64.86, 11.24), P(64.9, 11.34)]);
      const route = CHQ.warm.slice();
      show(south, 140);
      const {x0, y0, ww, hh} = CT.v;
      const need = ['sim','chart'].flatMap(k => mapPacksIn(k, x0-ww/2, y0-hh/2, x0+1.5*ww, y0+1.5*hh)).filter(p => !p.buf);
      const stale = CHQ.q.filter(p => !need.includes(p)).length, missing = need.filter(p => !CT.want.has(p)).length;
      show(south, 1800);
      const overview = CHQ.q.length, hidden = CHQ.el.hidden;
      show(bergen, 140);
      const back = CHQ.q.length;
      setBodyView(true);
      const closed = CHQ.q.length, kept = active.every(p => CT.want.has(p)) && active.length === CT.want.size,
        count = CHQ.tot - CHQ.done, warm = route.length > 0 && route.every(p => CHQ.warm.includes(p));
      setBodyView(false); show(bergen, 140);
      return {queued, active:active.length, need:need.length, stale, missing, overview, hidden, back, closed, kept, count, warm};
    }""")
    check(q['queued'] > 0 and q['need'] > 0 and not q['stale'] and not q['missing'],
          'a move keeps all and only the new chart and its margin in the queue', q)
    check(q['overview'] == q['closed'] == 0 and q['hidden'] and q['back'] == q['queued'] and q['kept'] and q['count'] == q['active'] > 0 and q['warm'],
          'overview and 3D drop waiting tiles, keeping active loads and the route', q)
    await pg.wait_for_function("!CHQ.n && !CHQ.q.length && !CHQ.warmOn && !CHQ.warm.length", timeout=60000)
    check(await pg.evaluate(READY) and await pg.evaluate("CHQ.el.hidden && !CT.want.size && !CHQ.tot && !CHQ.done"),
          'back in the chart the area loads again and the progress line clears')
    # The last image is old enough for a mid-gesture repaint. A centred zoom in can use
    # it immediately and still has to sharpen the new view after the gesture stops.
    reused = await pg.evaluate("""() => {
      view.z = MAP_H / 20; applyView(); clearTimeout(chartTimer); paintChart(1); chartFlush();
      const before = CT.v; CT.paintT = performance.now() - 500;
      view.z *= 1.5; applyView();
      return CT.v === before && new DOMMatrix(chartCv.style.transform).a === 1.5;
    }""")
    await pg.wait_for_function("CT.v.z === view.z && !CT.job.length && !CT.came && !CHQ.n")
    check(reused and await pg.evaluate("!chartCv.style.transform && CT.tiles.size > 0"),
          'a centred zoom follows the gesture without a full repaint and finishes at full resolution')
    # Free a slot between a zoom and its delayed paint. Uncover the old queue with no real
    # downloads in flight, so even a fast local server cannot race this check.
    moving = await pg.evaluate("""() => {
      const max = CHQ.max, p = P(70.66, 23.68);
      CHQ.max = 0;
      try {
        view.cx = p.x; view.cy = p.y; view.z = MAP_H / 120; applyView(); clearTimeout(chartTimer); paintChart(1);
      } finally { CHQ.max = max; }
      const waiting = CHQ.q.length;
      view.z = MAP_H / 1800; applyView(); chartPump();
      return {waiting, started:CHQ.n, left:CHQ.q.length};
    }""")
    check(moving['waiting'] > 0 and moving['started'] == moving['left'] == 0,
          'no old download starts between the zoom gesture and the next paint', moving)


async def main():
    async with async_playwright() as p:
        await run(p, 1280, 800, 'liggende', True)
        await run(p, 800, 1280, 'stående', False)

asyncio.run(main())
