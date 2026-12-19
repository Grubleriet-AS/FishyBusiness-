"""The route editor. Part 1: WP names, a card per waypoint with course, length and ETA, undo and redo, moving a point with a finger,
inserting one with the «+» on a leg, and the harbour's way-out points (A12). Touch goes through CDP, in landscape and portrait.
Part 2: «Følg leia» from Finnsnes to every fishing ground and to Botnhamn (clear of land and hazards, at most 12 WP, slices under
16 ms, and how its length compares with the hand-drawn routes in routes.json and the tightest way along the shore), the button and
the tap on the chart, undo in one step, and the comparison line for a hand-drawn route. Prints OK or FEIL per check."""
from _env import GAME, ROUTES, boot
import asyncio, json, re
from playwright.async_api import async_playwright


def check(ok, what, extra=''):
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + str(extra)) if extra else ''))


class Touch:
    def __init__(self, cdp): self.cdp = cdp
    async def ev(self, typ, pts): await self.cdp.send('Input.dispatchTouchEvent', {'type': typ, 'touchPoints': [{'x': x, 'y': y, 'id': i} for i, (x, y) in pts]})
    async def tap(self, x, y):
        await self.ev('touchStart', [(0, (x, y))]); await asyncio.sleep(0.05); await self.ev('touchEnd', []); await asyncio.sleep(0.15)
    async def drag(self, x0, y0, x1, y1, n=10):
        await self.ev('touchStart', [(0, (x0, y0))])
        for k in range(1, n + 1): await self.ev('touchMove', [(0, (x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n))]); await asyncio.sleep(0.02)
        await self.ev('touchEnd', []); await asyncio.sleep(0.2)


SETUP = """(() => { S.cash = 50000; S.boat.gear = true; openPlotter(); const r = svg.getBoundingClientRect(); view.cx = LG(56.3, 49.4).x; view.cy = LG(56.3, 49.4).y; view.z = MAP_H / 13; applyView(); scheduleStatic(); renderDyn(); return 1; })()"""
C = "(p => mapToClient(p))"
# a sea point about d px from w on screen, and a land point near it
NEAR = """([i, d, land]) => { const w = S.draft[i]; for (let k = 0; k < 64; k++){ const a = k / 64 * Math.PI * 2, r = (d + (k % 8) * 6) / view.px, p = {x:w.x + Math.cos(a) * r, y:w.y + Math.sin(a) * r};
  if (isLand(p) === land && (land || legClear(i ? S.draft[i - 1] : S.boat.pos, p) && (!S.draft[i + 1] || legClear(p, S.draft[i + 1])))) return JSON.stringify({p, c:mapToClient(p), w:mapToClient(w)}); } return 'null'; }"""


async def run(p, W, H, tag):
    ctx = await p.new_context(viewport={'width': W, 'height': H}, has_touch=True)
    pg = await ctx.new_page(); cdp = await ctx.new_cdp_session(pg); T = Touch(cdp)
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    await boot(pg)
    await pg.evaluate(SETUP); await pg.wait_for_timeout(700)
    J = lambda js, *a: pg.evaluate(js, *a)
    n = lambda: J("S.draft.length")
    # three taps on the sea: from Finnsnes out and up Gisundet
    for q in [{'x': 55.65, 'y': 54.05}, {'x': 56.35, 'y': 45.25}, {'x': 57.25, 'y': 44.35}]:
        c = await J("(q => mapToClient(LG(q.x, q.y)))", q); await T.tap(c['x'], c['y'])
    await pg.wait_for_timeout(300)
    d = json.loads(await J("JSON.stringify({n:S.draft.length, auto:S.draft.map(w => w.auto || ''), cards:[...document.querySelectorAll('#panel .wpc')].map(li => li.textContent), nums:[...document.querySelectorAll('#panel .wpc .n')].map(x => x.textContent), labels:[...document.querySelectorAll('#gDyn text.wpn')].map(t => t.textContent)})"))
    names = d['nums']
    check(d['n'] >= 3 and names == ['WP' + str(i) for i in range(d['n'] + 1)] and 'WP0' in d['labels'] and 'WP' + str(d['n']) in d['labels'], tag + ': WP0 er starten, så WP1 … i lista og på kartet', names)
    card = d['cards'][-1]
    check(re.search(r'Kurs \d{3}°', card) and re.search(r'[\d,]+ nm', card) and re.search(r'ETA \d\d:\d\d', card) and 'om ' in card and '°' in card and "'N" in card, tag + ': kortet har kurs, lengde, ETA med nedtelling og koordinat', card[:120])
    # the sea along the route (Ø8, 06.11.2026; the forecast from Jonas' R1 A the same day): every card has «Sjø … m», the highest of the
    # local forecast (hsAtFc, as the Vær tab's table) along the leg at the boat's time there; checked against hsAtFc sampled here the
    # same way (every half km, at most 24 a leg), red and the line under the cards only when a leg is over BOAT.risk[0]
    sea = json.loads(await J("""JSON.stringify((() => { const tl = draftTimeline(), q = draftSea(tl), now = S.t / 60, ind = [];
      S.draft.forEach((w, i) => { const a = i ? S.draft[i - 1] : draftOrigin(), T0 = i ? tl.legs[i - 1].leave : tl.dep, T1 = tl.legs[i].arrive, n = Math.max(1, Math.min(24, Math.ceil(dist(a, w) / 0.5))); let mx = 0;
        for (let k = i ? 1 : 0; k <= n; k++){ const f = k / n; mx = Math.max(mx, hsAtFc({x:a.x + (w.x - a.x) * f, y:a.y + (w.y - a.y) * f}, (T0 + (T1 - T0) * f) / 60, now)); } ind.push(+mx.toFixed(3)); });
      const cards = [...document.querySelectorAll('#panel .wpc[data-i] .wsea')], red = cards.map(e => !!e.querySelector('b').style.color);
      return {n:S.draft.length, cards:cards.map(e => e.textContent), red, lvl:q.map(x => x.lvl), vals:q.map(x => +x.hs.toFixed(3)), ind, line:!!document.querySelector('#panel p.wsea')}; })())"""))
    check(len(sea['cards']) == sea['n'] and all(re.match(r'Sjø [\d,]+ m', c) for c in sea['cards']) and all(abs(a - b) < 0.005 for a, b in zip(sea['vals'], sea['ind'])) and all(r == (l > 0) for r, l in zip(sea['red'], sea['lvl'])) and sea['line'] == (max(sea['lvl']) > 0), tag + ': hvert kort har varselet for sjøen på etappen når båten er der (hsAtFc), rød og linja under bare over båtens grense', sea)
    # and with a departure 30 hours ahead, where the forecast and the sea that comes part (the forecast's error grows with the time ahead)
    fc = json.loads(await J("""JSON.stringify((() => { const d0 = S.draftDep; S.draftDep = (Math.floor(S.t / 60) + 30) * 60; const tl = draftTimeline(), q = draftSea(tl), now = S.t / 60, ind = [], real = [];
      S.draft.forEach((w, i) => { const a = i ? S.draft[i - 1] : draftOrigin(), T0 = i ? tl.legs[i - 1].leave : tl.dep, T1 = tl.legs[i].arrive, n = Math.max(1, Math.min(24, Math.ceil(dist(a, w) / 0.5))); let mx = 0, mr = 0;
        for (let k = i ? 1 : 0; k <= n; k++){ const f = k / n, p = {x:a.x + (w.x - a.x) * f, y:a.y + (w.y - a.y) * f}, T = (T0 + (T1 - T0) * f) / 60; mx = Math.max(mx, hsAtFc(p, T, now)); mr = Math.max(mr, hsAt(p, T)); } ind.push(+mx.toFixed(3)); real.push(+mr.toFixed(3)); });
      S.draftDep = d0; return {vals:q.map(x => +x.hs.toFixed(3)), ind, real}; })())"""))
    check(all(abs(a - b) < 0.005 for a, b in zip(fc['vals'], fc['ind'])), tag + ': med avgang om 30 timer følger kortene varselet, ikke sjøen som kommer', fc)
    # undo and redo with the floating buttons
    tools = json.loads(await J("JSON.stringify(['rUndo', 'rRedo'].map(id => { const r = $(id).getBoundingClientRect(); return {w:Math.round(r.width), h:Math.round(r.height), x:r.x, y:r.y, vis:!$(id).hidden}; }))"))
    check(all(t['vis'] and t['w'] == 48 and t['h'] == 48 for t in tools), tag + ': angre og gjør om er 48 × 48 px', tools)
    n0 = await n()
    await T.tap(tools[0]['x'] + 22, tools[0]['y'] + 22); n1 = await n()
    await T.tap(tools[1]['x'] + 22, tools[1]['y'] + 22); n2 = await n()
    check(n1 == n0 - 1 and n2 == n0, tag + ': angre fjerner siste punkt, gjør om legger det tilbake', [n0, n1, n2])
    last = n0 - 1
    await J("i => doAct({dataset:{act:'fp', i}})", last); f1 = await J("i => S.draft[i].fish", last)
    await T.tap(tools[0]['x'] + 22, tools[0]['y'] + 22); f0 = await J("i => S.draft[i].fish", last)
    await T.tap(tools[1]['x'] + 22, tools[1]['y'] + 22); f2 = await J("i => S.draft[i].fish", last)
    check(f1 == 1 and f0 == 0 and f2 == 1, tag + ': fisketid kan angres og gjøres om', [f1, f0, f2])
    # your own mark: a finger held still sets it (no waypoint), the card names it, «Slett» takes it away
    c = await J("(() => mapToClient(LG(57.0, 51.5)))"); nd = await n(); np0 = await J("(S.pins || []).length")
    await T.ev('touchStart', [(0, (c['x'], c['y']))]); await asyncio.sleep(0.8); await T.ev('touchEnd', []); await asyncio.sleep(0.3)
    pin = json.loads(await J("JSON.stringify({n:(S.pins || []).length, draft:S.draft.length, card:!$('pinCard').hidden, flag:document.querySelectorAll('.pinflag').length})"))
    await pg.fill('#pinCard input', 'Torskehølet'); await J("$('pinCard').querySelector('input').dispatchEvent(new Event('change'))")
    named = await J("S.pins[S.pins.length - 1].name")
    db = await J("(() => { const r = $('pinCard').querySelector('[data-p=del]').getBoundingClientRect(); return {x:r.x + r.width / 2, y:r.y + r.height / 2}; })()")
    await T.tap(db['x'], db['y']); gone = await J("(S.pins || []).length")
    check(pin['n'] == np0 + 1 and pin['draft'] == nd and pin['card'] and pin['flag'] >= 1 and named == 'Torskehølet' and gone == np0, tag + ': hold fingeren stille gir et eget merke med navn (ikke et veipunkt), og det kan slettes', [pin, named, gone])

    # drag the middle point with a finger to open sea, then undo
    mid = n0 - 2
    s = json.loads(await J(NEAR, [mid, 50, False]))
    before = await J("i => JSON.stringify(S.draft[i])", mid)
    await T.drag(s['w']['x'], s['w']['y'], s['c']['x'], s['c']['y'])
    after = json.loads(await J("i => JSON.stringify(S.draft[i])", mid)); b0 = json.loads(before)
    moved = abs(after['x'] - s['p']['x']) < 0.02 and abs(after['y'] - s['p']['y']) < 0.02
    check(moved and await n() == n0, tag + ': punktet følger fingeren', [round(after['x'], 3), round(after['y'], 3), round(s['p']['x'], 3), round(s['p']['y'], 3)])
    await T.tap(tools[0]['x'] + 22, tools[0]['y'] + 22)
    back = json.loads(await J("i => JSON.stringify(S.draft[i])", mid))
    check(abs(back['x'] - b0['x']) < 1e-9 and abs(back['y'] - b0['y']) < 1e-9, tag + ': flyttingen kan angres')
    # on land: it goes back, with a message
    s = json.loads(await J(NEAR, [mid, 40, True]))
    await T.ev('touchStart', [(0, (s['w']['x'], s['w']['y']))])
    for k in range(1, 9): await T.ev('touchMove', [(0, (s['w']['x'] + (s['c']['x'] - s['w']['x']) * k / 8, s['w']['y'] + (s['c']['y'] - s['w']['y']) * k / 8))]); await asyncio.sleep(0.02)
    await pg.wait_for_timeout(120)
    red = await J("!!document.querySelector('#gDyn circle.wp.drag.landed')")
    await T.ev('touchEnd', []); await pg.wait_for_timeout(250)
    back = json.loads(await J("i => JSON.stringify(S.draft[i])", mid)); toast = await J("$('toast').textContent")
    check(red and abs(back['x'] - b0['x']) < 1e-9 and 'land' in toast, tag + ': på land blir punktet rødt og går tilbake', [red, toast])
    # a second finger cancels the move and pinches the chart
    s = json.loads(await J(NEAR, [mid, 50, False])); z0 = await J("view.z")
    await T.ev('touchStart', [(0, (s['w']['x'], s['w']['y']))])
    for k in range(1, 5): await T.ev('touchMove', [(0, (s['w']['x'] + 8 * k, s['w']['y']))]); await asyncio.sleep(0.02)
    ox, oy = s['w']['x'] + 32, s['w']['y']
    await T.ev('touchStart', [(0, (ox, oy)), (1, (ox + 120, oy + 20))])
    for k in range(1, 6): await T.ev('touchMove', [(0, (ox - 10 * k, oy)), (1, (ox + 120 + 10 * k, oy + 20))]); await asyncio.sleep(0.02)
    await T.ev('touchEnd', []); await pg.wait_for_timeout(250)
    back = json.loads(await J("i => JSON.stringify(S.draft[i])", mid)); z1 = await J("view.z")
    check(abs(back['x'] - b0['x']) < 1e-9 and abs(back['y'] - b0['y']) < 1e-9 and z1 > z0 * 1.05, tag + ': en finger til avbryter flyttingen og zoomer kartet', [round(z0, 2), round(z1, 2)])
    await J(SETUP); await pg.wait_for_timeout(300)

    # insert with the «+» on a leg: a tap puts a point in the middle
    hd = json.loads(await J("JSON.stringify(insHandles().map(h => ({i:h.i, p:h.p, c:mapToClient(h.p), land:isLand(h.p)})))"))
    hd = [h for h in hd if not h['land']]
    if hd:
        h = hd[-1]; m0 = await n()
        await T.tap(h['c']['x'], h['c']['y'])
        w = json.loads(await J("i => JSON.stringify(S.draft[i])", h['i']))
        check(await n() == m0 + 1 and abs(w['x'] - h['p']['x']) < 1e-6 and abs(w['y'] - h['p']['y']) < 1e-6, tag + ': + midt på etappen setter inn et punkt der', [m0, h['i']])
        # and a press on a handle that moves makes a new point where the finger lets go
        hd2 = json.loads(await J("JSON.stringify(insHandles().filter(h => !isLand(h.p)).map(h => ({i:h.i, p:h.p, c:mapToClient(h.p)})))"))
        h2 = hd2[0]; m1 = await n()
        tgt = json.loads(await J("""(h => { for (let k = 0; k < 32; k++){ const a = k / 32 * 6.283, r = 36 / view.px, p = {x:h.p.x + Math.cos(a) * r, y:h.p.y + Math.sin(a) * r}; if (!isLand(p)) return JSON.stringify({p, c:mapToClient(p)}); } return 'null'; })""", h2))
        await T.drag(h2['c']['x'], h2['c']['y'], tgt['c']['x'], tgt['c']['y'])
        w = json.loads(await J("i => JSON.stringify(S.draft[i])", h2['i']))
        check(await n() == m1 + 1 and abs(w['x'] - tgt['p']['x']) < 0.02, tag + ': dra fra + lager et nytt punkt der fingeren slipper')
    else:
        check(False, tag + ': fant ingen +-håndtak på sjøen')

    # end in Finnsnes: the harbour point cannot be dragged, the chart pans instead
    fs = await J("mapToClient(portById('finnsnes').p)")
    await T.tap(fs['x'], fs['y'])
    lastw = json.loads(await J("JSON.stringify(S.draft[S.draft.length - 1])")); cx0 = await J("view.cx")
    await T.drag(fs['x'], fs['y'], fs['x'] + 60, fs['y'] - 40)
    lastw2 = json.loads(await J("JSON.stringify(S.draft[S.draft.length - 1])")); cx1 = await J("view.cx")
    check(lastw['port'] == 'finnsnes' and lastw2['x'] == lastw['x'] and abs(cx1 - cx0) > 0.01, tag + ': havna kan ikke flyttes, kartet panorerer i stedet', [lastw['port'], round(cx1 - cx0, 3)])
    # the button row stays in view at the bottom of the panel
    if W <= 700: await J("document.body.classList.add('drawer')"); await pg.wait_for_timeout(400)
    bar = json.loads(await J("(() => { panel.scrollTop = 0; const b = document.querySelector('#panel .rbar [data-act=start]').getBoundingClientRect(), p = panel.getBoundingClientRect(); return JSON.stringify({b:b.bottom, p:p.bottom, top:b.top, ptop:p.top, sh:panel.scrollHeight, ch:panel.clientHeight}); })()"))
    check(bar['b'] <= bar['p'] + 1 and bar['top'] >= bar['ptop'] and bar['sh'] > bar['ch'], tag + ': Kast loss står fast nederst selv når lista er lang', bar)
    await pg.screenshot(path='route_' + tag + '.png')
    await ctx.close()
    return errs


async def leia(p):
    R = json.load(open(ROUTES))
    ctx = await p.new_context(viewport={'width': 1293, 'height': 830}, has_touch=True)
    pg = await ctx.new_page(); cdp = await ctx.new_cdp_session(pg); T = Touch(cdp)
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    await boot(pg)
    await pg.wait_for_function("DEPTH !== null", timeout=90000); await pg.evaluate(SETUP); await pg.wait_for_timeout(800)
    # the algorithm: Finnsnes to each fishing ground (the hand-drawn routes end there) and to Botnhamn
    rows = []
    for k in sorted(k for k in R if isinstance(R[k], list)):   # ('hav' is autonavtest's ocean routes, H1b R6)
        rows.append(json.loads(await pg.evaluate("""async (rt) => { const F = portById('finnsnes'), g = rt[rt.length - 1], sd = safeDepth(); const res = await leiaRoute(F.p, g, 'finnsnes', null);
          if (res.why) return JSON.stringify({why:res.why}); const ti = await leiaRoute(F.p, g, 'finnsnes', null, {tight:true}); let man = dist(F.p, rt[0]); for (let i = 1; i < rt.length; i++) man += dist(rt[i - 1], rt[i]);
          let a = F.p, bad = 0; res.wps.forEach(w => { if (!clearLine(a, w) || legHazard(a, w, sd).unsafe) bad++; a = w; });
          return JSON.stringify({n:res.wps.filter(w => !w.obs).length, obs:res.wps.filter(w => w.obs).length, max:res.st.maxWp, mended:res.st.mendPts || 0, nm:+res.nm.toFixed(2), hand:+(res.nm / (man / NM)).toFixed(3), tight:+(res.nm / ti.nm).toFixed(3), bad, slice:+res.st.maxSlice.toFixed(1), at:res.st.at, ms:Math.round(res.st.ms)}); }""", R[k])))
    rows.append(json.loads(await pg.evaluate("""async () => { const F = portById('finnsnes'), B = portById('botnhamn'), sd = safeDepth(); const res = await leiaRoute(F.p, B.p, 'finnsnes', 'botnhamn'); let a = F.p, bad = 0; res.wps.forEach(w => { if (!clearLine(a, w) || legHazard(a, w, sd).unsafe) bad++; a = w; });
      const last = res.wps[res.wps.length - 1]; return JSON.stringify({n:res.wps.filter(w => !w.obs).length, obs:res.wps.filter(w => w.obs).length, max:res.st.maxWp, mended:res.st.mendPts || 0, nm:+res.nm.toFixed(2), bad, end:dist(last, B.p) < 0.001, slice:+res.st.maxSlice.toFixed(1), at:res.st.at, ms:Math.round(res.st.ms)}); }""")))
    print('    ', rows)
    ok = [r for r in rows if 'why' not in r]
    check(len(ok) == len(rows) and all(r['bad'] == 0 for r in ok) and rows[-1]['end'], 'Autonav: alle etapper til de seks feltene og Botnhamn er fri for land, grunner og skjær')
    check(all(r['n'] <= r['max'] + r.get('mended', 0) for r in ok), 'Autonav: høyst maxWp WP (12 på ruter under 80 km, flere på lengre), pluss omveiene rundt bropilarer og merker og punktene som legger en etappe utenom grunt vann (mended)', [(r['n'], r['max'], r.get('obs'), r.get('mended')) for r in ok])
    check(all(r['slice'] < 60 for r in ok), 'Autonav: hver bit tar under 60 ms (under 16 på en rask maskin; testmaskinen ga 10–42 ms 08.10.2026)', [(r['slice'], r.get('at')) for r in ok])
    tight = [r['tight'] for r in ok[:-1]]; hand = [r['hand'] for r in ok[:-1]]
    check(all(0.99 <= x <= 1.35 for x in tight), 'Autonav er litt lengre enn den strammeste veien langs land (eller like lang: 1 % for avrundingen)', tight)
    check(all(0.85 <= x <= 1.35 for x in hand), 'og 0,85–1,35 ganger de håndtegnede testrutene (de er ikke de korteste)', hand)

    # phase K9: Autonav anywhere on the coast. The ends are the nearest sea 300 m or more from the land and deep enough near each town (the tiles' detail); a way must be
    # found, clear of land and hazards, within 40 waypoints (maxWp is a target), no more than 1.6 times the straight line, in slices under 16 ms, and
    # Bergen to Florø inside the skerries (no point of it more than 4 km from the land)
    nat = {}
    for name, a, bb, aport in [('Finnsnes–Tromsø', None, (69.652, 18.962), 'finnsnes'), ('Bodø–Reine', (67.287, 14.385), (67.931, 13.088), None), ('Bergen–Florø', (60.398, 5.315), (61.599, 5.035), None)]:
        nat[name] = json.loads(await pg.evaluate("""async ([a, b, aport]) => { const sd = safeDepth(), sea = async ([la, lo]) => { const c = P(la, lo); await mapNeed(c, 7); for (let r = 0; r <= 60; r++) for (let k = 0; k < Math.max(1, r * 6); k++){ const t = k / Math.max(1, r * 6) * 2 * Math.PI, q = {x:c.x + Math.cos(t) * r * 0.1, y:c.y + Math.sin(t) * r * 0.1}; if (!isLand(q) && coastDist(q) >= 0.3 && depthF(q) >= sd + 1) return q; } return null; };
          const A = aport ? portById(aport).p : await sea(a), B = await sea(b), t0 = performance.now(), res = await leiaRoute(A, B, aport, null);
          if (res.why) return JSON.stringify({why:res.why[0]});
          let p = A, bad = 0, far = 0, len = 0; const badLegs = []; for (const w of res.wps){ const cl = clearLine(p, w), hz = legHazard(p, w, sd); if (!cl || hz.unsafe){ bad++; badLegs.push({i:badLegs.length + bad, from:[+p.x.toFixed(2), +p.y.toFixed(2)], to:[+w.x.toFixed(2), +w.y.toFixed(2)], ll:(q => [+q.lat.toFixed(4), +q.lon.toFixed(4)])(natLL(w)), clear:cl, minD:+hz.minD.toFixed(1), rocks:hz.rocks, sd}); } const L = dist(p, w); for (let k = 1; k < L / 0.25; k++){ const u = k * 0.25 / L; far = Math.max(far, coastDistFar({x:p.x + (w.x - p.x) * u, y:p.y + (w.y - p.y) * u})); } len += L; p = w; }
          return JSON.stringify({n:res.wps.filter(w => !w.obs).length, obs:res.wps.filter(w => w.obs).length, max:res.st.maxWp, mended:res.st.mendPts || 0, km:+len.toFixed(1), ratio:+(len / dist(A, B)).toFixed(2), bad, far:+far.toFixed(1), slice:+res.st.maxSlice.toFixed(1), at:res.st.at, cell:res.st.cell, s:+((performance.now() - t0) / 1000).toFixed(1), badLegs}); }""", [a, bb, aport]))
    print('     K9:', json.dumps(nat, ensure_ascii=False))
    okn = all('why' not in v for v in nat.values())
    check(okn and all(v['bad'] == 0 and v['n'] <= max(40, v['km'] / 2) + v.get('mended', 0) for v in nat.values()), 'Autonav over hele kysten: Finnsnes–Tromsø, Bodø–Reine og Bergen–Florø gir en vei fri for land, grunner og skjær, med høyst 40 punkter, eller ett per 2 km der ruta følger leia (maxWp er et mål), pluss de som legger etapper utenom grunt vann', {k: (v.get('n'), v.get('max'), v.get('mended'), v.get('bad'), v.get('why')) for k, v in nat.items()})
    check(okn and all(v['ratio'] <= 1.6 for v in nat.values()), 'og ingen er mer enn 1,6 ganger den rette linja', {k: v.get('ratio') for k, v in nat.items()})
    check(okn and nat['Bergen–Florø']['far'] <= 4, 'Bergen–Florø går innaskjærs (ingen punkt mer enn 4 km fra land)', nat['Bergen–Florø'].get('far'))
    check(okn and all(v['slice'] < 60 for v in nat.values()), 'og hver bit tar under 60 ms', {k: (v.get('slice'), v.get('at')) for k, v in nat.items()})

    # the button, then a tap on Botnhamn: the route follows the fairway there, and undo takes it all away at once
    await pg.evaluate("view.cx = LG(55.2, 38.5).x; view.cy = LG(55.2, 38.5).y; view.z = MAP_H / 36; applyView(); scheduleStatic(); renderDyn()"); await pg.wait_for_timeout(500)
    lb = json.loads(await pg.evaluate("JSON.stringify((r => ({x:r.x + r.width / 2, y:r.y + r.height / 2, vis:!$('rAuto').hidden, txt:$('rAuto').textContent}))($('rAuto').getBoundingClientRect()))"))
    await T.tap(lb['x'], lb['y'])
    armed = await pg.evaluate("LEIA_ARM && /Autonav/.test($('panel').textContent) && !document.querySelector('#panel [data-act=leia]')")
    bh = await pg.evaluate("mapToClient(portById('botnhamn').p)")
    await T.tap(bh['x'], bh['y'])
    await pg.wait_for_function("!LEIA_BUSY && S.draft.length > 0", timeout=30000); await pg.wait_for_timeout(300)
    d = json.loads(await pg.evaluate("JSON.stringify({n:S.draft.length, last:S.draft[S.draft.length - 1].port, leia:S.draft.filter(w => w.leia).length, bad:estimate().bad, txt:$('panel').textContent})"))
    check(lb['vis'] and lb['txt'] == 'Autonav' and armed and d['last'] == 'botnhamn' and d['leia'] >= 1 and d['bad'] < 0 and 'Ruta følger leia' in d['txt'], 'Autonav-knappen i kartplotteren og et trykk på Botnhamn gir en rute langs leia (ingen «Følg leia»-knapp i panelet)', {k: d[k] for k in ('n', 'last', 'leia', 'bad')})
    await pg.screenshot(path='route_leia.png')
    await pg.evaluate("$('rUndo').click()"); n1 = await pg.evaluate("S.draft.length")
    check(n1 == 0, 'angre tar bort hele autoruta i ett steg', n1)
    # a hand-drawn route gets the comparison with following the fairway
    await pg.evaluate(SETUP); await pg.wait_for_timeout(400)
    for q in R['4'][:-1]:
        c = await pg.evaluate(C, q); await T.tap(c['x'], c['y'])
    await pg.wait_for_function("/Din rute:/.test($('panel').textContent)", timeout=30000)
    cmp = await pg.evaluate("document.querySelector('#panel .leiacmp').textContent")
    check(re.search(r'Autonav: [\d,]+ nm · .+ · [\d,]+ L\. Din rute: [−+][\d,]+ nm, [−+]\d+ min, [−+][\d,]+ L\.', cmp), 'håndtegnet rute får sammenligningen med leia', cmp)
    # Route 4 crosses a shoal. The warning must keep her moored until the
    # skipper explicitly accepts the yellow legs of this manual route.
    await pg.click('#panel .rbar [data-act=start]')
    await pg.wait_for_selector('#modal #hzGo', state='visible', timeout=10000)
    check(await pg.evaluate("!S.plan && S.boat.status === 'port' && !!$('hzLeia')"),
          'grunnevarslet tilbyr Autonav og holder båten ved kai')
    await pg.click('#modal #hzGo')
    k = await pg.evaluate("""() => ({plan:!!S.plan, plot:document.body.classList.contains('vplot'),
        g3:G3.isActive(), warned:!!S.plan?.unsafe?.some(Boolean), status:S.boat.status})""")
    check(k['plan'] and k['warned'] and k['status'] in ('unmooring', 'sailing') and k['plot'] and not k['g3'],
          'Kast loss likevel starter den merkede ruta med kartplotteren åpen', k)
    await ctx.close()
    return errs


async def main():
    async with async_playwright() as p:
        # software compositing: with SwiftShader compositing the plotter draws about one frame a second, and each touch move waits for a frame
        b = await p.chromium.launch(args=['--disable-gpu-compositing', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        errs = await run(b, 1293, 830, 'liggende')
        errs += await run(b, 915, 1208, 'staaende')
        errs += await leia(b)
        # A12: the harbour adds a way-out or way-in point only when the way from it is clear
        pg = await b.new_page(viewport={'width': 900, 'height': 700})
        await boot(pg)
        r = json.loads(await pg.evaluate("""(() => { const R = {n:0, out:0, inn:0, bad:[]}; let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
          for (const pt of PORTS.filter(q => !q.coastal)){ approachPath(pt); for (let k = 0; k < 150; k++){ const a = rnd() * 6.283, r = 0.4 + rnd() * 4, to = {x:pt.p.x + Math.cos(a) * r, y:pt.p.y + Math.sin(a) * r}; if (isLand(to)) continue; R.n++;
            const ex = exitWps(pt, to), en = entryWps(pt, to); if (ex.length) R.out++; if (en.length) R.inn++;
            const chain = [pt.p].concat(ex, [to]); for (let i = 1; i < chain.length; i++) if (ex.length && !clearLine(chain[i - 1], chain[i])) { R.bad.push([pt.id, 'out', i]); break; }
            if (ex.some(q => dist(q, pt.p) < 0.002) || en.some(q => dist(q, pt.p) < 0.002)) R.bad.push([pt.id, 'harbour point']);
            const ch2 = [to].concat(en, [pt.p]); for (let i = 1; i < ch2.length; i++) if (en.length && !clearLine(ch2[i - 1], ch2[i])) { R.bad.push([pt.id, 'in', i]); break; } } }
          return JSON.stringify(R); })()"""))
        check(r['n'] > 500 and r['out'] > 20 and r['inn'] > 20 and not r['bad'], 'A12: innseilingspunkter bare med fri sikt hele veien, og aldri selve havnepunktet', {k: r[k] for k in ('n', 'out', 'inn')} | {'bad': r['bad'][:5]})
        # the 3D boat at a route's last waypoint (the user's test 04.10.2026: she spun round it): the game's own loop held (TAB.held, as
        # tick() in ui/08-actions.js checks first), the manoeuvring model (core/16b-dyn.js dynTick, Fysikk 2 of 19.10.2026: it has her on
        # every route at the normal pace, and ends the route exactly on the point) and the minutes stepped by hand as tick() steps them, and
        # the 3D follower stepped at 30 frames a second (G3._debug.stepBoat): she comes in to the point without turning round. (Before, with
        # SIMREADY off, the model could not run (dynCan) and the test drove the old kinematic follower, which stopped 22 m short: the game
        # never sails a route on it any more.)
        sp = []
        # 23 kn to a fishing stop: the simulation brakes from 23 to 8 knots in one minute and the follower came past the point it steers
        # for and turned round for it (the user's test 04.10.2026: a pirouette before the stop)
        # OPP3 (12.11.2026): the speed sjark at her top speed with propeller 3 and the engine at step 2 (30.7 kn), and with turbo trim on top
        # (52.7 kn), to a fishing stop: she brakes in time and comes to the point without turning round (the stop lengths are measured up to
        # her own top speed, dynCalOf)
        FAST = {'type': 'hurtigsjark', 'propLv': 3, 'engLv': 2}
        for spd, fish, far, o in ((16, 0, 1, None), (5, 0, 1, None), (23, 1, 2, None), (0, 1, 2, FAST), (0, 1, 2, dict(FAST, trim=1))):   # (2 km as the 23 kn: 3 and 4 km from the field end in shallow water)
            sp.append(await pg.evaluate("""([spd, fish, far, o]) => { TAB.held = true; const b = S.boat, c = tutField().p, keep = {type:b.type, propLv:b.propLv, engLv:b.engLv, trim:b.trim};
              if (o){ b.type = o.type; b.propLv = o.propLv; b.engLv = o.engLv; if (o.trim) b.trim = {k:'turbo', t0:S.t, until:S.t + 72 * 60}; else delete b.trim; applyVessel(); spd = BOAT.vmax; }
              b.status = 'idle'; b.port = null; b.pos = {x:c.x, y:c.y}; b.v = 0;
              const end = {x:c.x + 0.9 * far, y:c.y - 0.6 * far, fish}; b.heading = Math.atan2(0.9, 0.6); S.plan = {wps:[end], idx:0, speed:spd}; b.status = 'sailing';
              const D = G3._debug; D.bv.init = false; D.stepBoat(0, 0, 0); let frac = 0, turn = 0, prev = null, idleK = -1; const R = 1 / 30;
              // the distance to the point is read as she stops (the route over), and the turning up to two seconds after it: from the next
              // minute step on she lies still and drifts off the point with the wind and the sea (core/16b-dyn.js lieDrift, Fysikk 2, 19.10.2026:
              // «hun står på punktet ... og driver derfra når hun ligger»), and turns to the drift; that was the 22 m the check saw before
              let endD = null, drift = null;
              for (let k = 0; k < 30 * 400; k++){ dynTick(R); frac += R * simRate() / 60; if (frac >= 1){ frac -= 1; step(); } D.stepBoat(R, k * R, b.status === 'sailing' ? frac : 0);
                const bv = D.bv, d = Math.hypot(bv.px - end.x * 1000, bv.pz - end.y * 1000);
                if (b.status !== 'sailing' && idleK < 0){ idleK = k; endD = d; }
                if ((d < 500 || idleK >= 0) && (idleK < 0 || k - idleK <= 60)){ if (prev !== null){ let a = bv.cog - prev; while (a > Math.PI) a -= 2 * Math.PI; while (a < -Math.PI) a += 2 * Math.PI; turn += Math.abs(a); } prev = bv.cog; }
                if (idleK >= 0 && k - idleK > 600){ drift = d; break; } }
              const vtop = BOAT.vmax; if (o){ b.type = keep.type; if (keep.propLv) b.propLv = keep.propLv; else delete b.propLv; if (keep.engLv) b.engLv = keep.engLv; else delete b.engLv; if (keep.trim) b.trim = keep.trim; else delete b.trim; applyVessel(); }
              TAB.held = false; lastWall = Date.now(); return {spd:+spd.toFixed(1), vtop:+vtop.toFixed(1), turn:+(turn * 180 / Math.PI).toFixed(1), end:endD == null ? null : +endD.toFixed(1), drift:drift == null ? null : +drift.toFixed(1), st:b.status, model:!!S.boat.dyn}; }""", [spd, fish, far, o]))
        check(all(v['end'] is not None and v['turn'] < 30 and v['end'] < 5 for v in sp), 'båten i 3D kommer inn til siste veipunkt og til et stopp i 23 knop, og stopper der uten å snurre (gammel kode: 360 grader); etterpå driver hun av punktet (drift)', sp)
        check(len(sp) == 5 and abs(sp[3]['spd'] - 30.7) < 0.1 and abs(sp[4]['spd'] - 52.7) < 0.1 and all(v['end'] is not None and v['end'] < 5 and v['turn'] < 30 and v['st'] == 'fishing' for v in sp[3:]), 'hurtigsjarken med propell 3 og motor 2 går til stoppet i 30,7 kn, og med turbotrim i 52,7 kn (summen, OPP3), og begge stopper på punktet', sp[3:])
        print('sidefeil', errs)
        await b.close()

asyncio.run(main())
