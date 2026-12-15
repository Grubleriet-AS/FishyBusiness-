"""The radar (steg 181, core/12r-radar.js, ui/03h-radar.js; docs/planer/radar.md). Prints OK or FEIL per check, then the page errors.

Part 1, the picture on the chart plotter, in landscape and portrait: a sjark with the dome on a ground near the coast off Senja; the
sweep goes round and the picture fills (the land's echoes, at the scale's radius on the screen), a vessel coming head-on is painted
with the ARPA's ring and its CPA, «Radarbilde På/Av» under Innstillinger hides it and shows it again (and is kept in S.settings), no
picture without a radar, on the open trebåt (the dome does not fit her) or in port; the open array has the longer scale. The time a
frame takes, at normal speed and on a CPU four times slower. Screenshots: tests/out/radar_*.png.
(Steg 183) the pole buoys of own gear in the picture in fog, and gear adrift found by the radar (radar_*_boyer.png).
Part 2, Autonav in thick fog (0.5 km) with the Senja ferry on a crossing course (colregtest's set-up), the same meeting without and
with the radar: what 19 e does (the minimum steerage speed) and how long the meeting takes in game minutes; and with neither turning
(the CPA about nothing, a real risk) the radar still takes her down to the minimum steerage speed (19 e: only «når man er kommet til at
det ikke er fare» is she let off).
(Steg 184) the precipitation as echoes, in fog at night with the world clock locked: showers now and a front coming from the west-south-
west; the echoes move with the wind when the clock is moved six game minutes, the front comes closer, the button hides them, and a
pole buoy in a heavy shower is hidden by the rain; the land's shadow holds for the rain, what a frame costs with heavy rain on the
screen, and the day chart's colour (radar_*_regn.png, radar_*_front.png, radar_*_regn_dag.png). KYST_RADAR_R4=1 runs only that part.
"""
from _env import GAME, boot
import asyncio, json, os, time
from playwright.async_api import async_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
# colregtest's set-up and sampling for a meeting with an NPC on Autonav (its file runs its own test when imported, so only the part
# before its main is taken)
_src = open(os.path.join(HERE, 'colregtest.py'), encoding='utf-8').read()
_ns = {'__file__': os.path.join(HERE, 'colregtest.py')}
exec(compile(_src[:_src.index('async def main')], 'colregtest.py', 'exec'), _ns)
AT, run, summary = _ns['AT'], _ns['run'], _ns['summary']


def check(ok, what, extra=''):
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + str(extra)) if extra else ''))


# a sjark (or type) fishing on Senja's first ground, with the radar kind given, the chart plotter open over 30 km
SETUP = """async ([type, eq]) => { const b = S.boat, g = GROUNDS[0];
  b.type = type; applyVessel(); S.equip.radar = eq === 'radar'; S.equip.radarA = eq === 'radarA'; delete S.settings.radar;
  S.t = Math.round((Date.UTC(2028, 2, 10, 11) - EPOCH) / 6e4); b.status = 'fishing'; b.port = null; b.pos = {x:g.p.x + 1.2, y:g.p.y + 0.8}; b.fishUntil = S.t + 600; S.plan = null;
  await mapNeed(b.pos, MAPD.simR); openPlotter(); view.cx = b.pos.x; view.cy = b.pos.y; view.z = MAP_H / 30; applyView(); renderBase(); scheduleStatic(); renderDyn(); radarPaint(); return radarKind(); }"""
# what the picture shows: the radar, its radius on the screen against the scale, the bearings drawn, the land picture's lit pixels,
# the vessels tracked and the ones with the ARPA's alarm, and the frame time
STATE = """JSON.stringify((() => { const g = RADV.off.getContext('2d'), w = RADV.off.width, d = w ? g.getImageData(0, 0, w, RADV.off.height).data : [];
  let lit = 0; for (let i = 3; i < d.length; i += 16) if (d[i] > 0) lit++;
  const k = radarKind();
  return {kind:radCv.dataset.on || '', r:+radCv.dataset.r || 0, want:k ? radarRangeKm(k) * view.px : 0, shown:RADV.shown.reduce((a, x) => a + x, 0), lit, n:+radCv.dataset.n || 0, d:+radCv.dataset.d || 0, run:RADV.run, ms:RADV.ms, frames:RADV.n,
    btn:(plotSetOpen(true), [...document.querySelectorAll('#plotSet [data-act=radar]')].map(e => e.dataset.on + (e.classList.contains('on') ? '*' : ''))), txt:(document.querySelector('#plotSet .ecs') || {}).textContent || '', _:plotSetOpen(false)}; })())"""
# a vessel coming straight for the boat from the north at 10 knots, 0.8 km off (TCPA about 2.6 game minutes, so the boat's own drift
# does not open the CPA past the limit) (added to npcStates, so the chart's AIS list has her)
FAKE = """() => { window.__np = npcStates; const b = S.boat, gs = gridScale(b.pos);
  npcStates = (H, only) => { const out = window.__np(H, only); if (!only) out.push({id:'tst', name:'Test', type:'sjark', p:{x:b.pos.x, y:b.pos.y - 0.8 * gs}, hd:Math.PI, cog:Math.PI, v:10, st:'sail', L:12, cls:'pow'}); return out; };
  renderDyn(); return 1; }"""


async def picture(pg, tag):
    k = await pg.evaluate(SETUP, ['sjark', 'radar'])
    check(k == 'radar', f'{tag}: sjarken med kuppel har radar', k)
    await pg.wait_for_timeout(3600)   # a turn and a half (24 rpm)
    s = json.loads(await pg.evaluate(STATE))
    check(s['kind'] == 'radar' and s['run'], f'{tag}: radarbildet går i kartplotteren', s['kind'])
    check(abs(s['r'] - s['want']) < 1.5, f'{tag}: radien på skjermen er skalaen (6 nm) i kartets mål', {k: round(s[k], 1) for k in ('r', 'want')})
    check(s['shown'] >= 300, f'{tag}: sveipen har gått rundt og tegnet peilingene', s['shown'])
    check(s['lit'] > 50, f'{tag}: landet nær Senja gir ekko i bildet', s['lit'])
    check(s['btn'] == ['1*', '0'] and 'Radarbilde' in s['txt'], f'{tag}: «Radarbilde På/Av» står under Innstillinger, på', s['btn'])
    await pg.screenshot(path=f'radar_{tag}_kuppel.png')
    # the head-on vessel: painted, with the ARPA's alarm
    await pg.evaluate(FAKE); await pg.wait_for_timeout(3200)
    s = json.loads(await pg.evaluate(STATE))
    check(s['n'] >= 1 and s['d'] >= 1, f'{tag}: båten som kommer rett mot, males og får ARPA-ringen (fare for sammenstøt)', {'n': s['n'], 'd': s['d']})
    await pg.screenshot(path=f'radar_{tag}_arpa.png')
    await pg.evaluate("() => { npcStates = window.__np; renderDyn(); }")
    # the seabird flocks (steg 182): two forced 3 km off, the dome sees them as flickering small echoes
    await pg.evaluate("() => { window.__ff = fuglFlocks; const b = S.boat; fuglFlocks = () => [{id:'a', p:{x:b.pos.x + 2.6, y:b.pos.y - 1.5}, n:60, mix:{sule:1}, age:0.5, str:1}, {id:'b', p:{x:b.pos.x - 2.0, y:b.pos.y - 2.4}, n:40, mix:{maake:1}, age:0.5, str:1}]; RADV.fT = 0; }")
    await pg.wait_for_timeout(3500); nf = await pg.evaluate("+radCv.dataset.f || 0")
    check(nf == 2, f'{tag}: fugleflokkene står som ekko i radarbildet', nf)
    await pg.screenshot(path=f'radar_{tag}_fugl.png')
    await pg.evaluate("() => { fuglFlocks = window.__ff; RADV.fT = 0; }")
    # the pole buoys (steg 183): own nets in open water 1.5 km off, both ends echo in fog at night; gear lost for good does not; a set
    # adrift 2 km off is found by the core's scan (radarGearScan, the real land) and is gear in the sea again where it drifted
    r3 = await pg.evaluate("""async () => { const b = S.boat, gs = gridScale(b.pos), H = S.t / 60;
      const free = r => { for (let i = 0; i < 72; i++){ const a = i * 5 * Math.PI / 180, q = d => ({x:b.pos.x + Math.sin(a) * d * gs, y:b.pos.y - Math.cos(a) * d * gs});
        if ([r - 0.25, r, r + 0.25].every(d => !isLand(q(d))) && radarLos(b.pos, q(r + 0.25), r + 0.25)) return [q(r - 0.2), q(r + 0.2)]; } return null; };
      const A = free(1.5), B = free(2.0); if (!A || !B) return {err:'no open water'};
      window.__vis = visibility; visibility = () => 0.2; S.sets = (S.sets || []).filter(s => !String(s.id).startsWith('r3'));
      const mk = (id, e, x) => Object.assign({id, vid:S.cur, kind:'garn', n:10, a:e[0], b:e[1], tSet:S.t - 60, depth:50, acc:{}, dead:0, lost:null, rep:false, warn:0, cond:0.9}, x || {});
      S.sets.push(mk('r3a', A), mk('r3b', [{x:A[0].x + 0.3, y:A[0].y}, {x:A[1].x + 0.3, y:A[1].y}], {lost:S.t - 30}));
      RADV.bT = 0; await new Promise(r => setTimeout(r, 3500));
      const nb = +radCv.dataset.b || 0, fog = visibility(H);
      const L = mk('r3c', [{x:B[0].x - 3, y:B[0].y}, {x:B[1].x - 3, y:B[1].y}]); S.sets.push(L); gearAdrift(L, 5000); L.drift.a = B[0]; L.drift.b = B[1];
      const early = radarGearScan(); S.t += RADAR.notice;   // (not in the first RADAR.notice minutes)
      const found = radarGearScan(), m = S.msgs[S.msgs.length - 1];
      return {nb, fog, early, found, lost:L.lost, drift:!!L.drift, at:Math.hypot(L.a.x - B[0].x, L.a.y - B[0].y), mine:mySets().some(s => s.id === 'r3c'), msg:m && m.no}; }""")
    print('   bøyestengene:', json.dumps(r3, ensure_ascii=False))
    check(r3.get('nb') == 2, f'{tag}: begge endene av egne garn står som ekko i tåke (sikt %s km), ikke det som er tapt for godt' % r3.get('fog'), r3.get('nb'))
    check(r3.get('early') == 0 and r3.get('found') == 1 and not r3.get('lost') and not r3.get('drift') and r3.get('at', 9) < 1e-6 and r3.get('mine'), f'{tag}: settet som drev, er funnet av radaren der det drev til, og kan trekkes', {k: r3.get(k) for k in ('early', 'found', 'lost', 'drift', 'mine')})
    check('Radaren har funnet bøyestengene' in (r3.get('msg') or ''), f'{tag}: meldingen sier at radaren fant det, og hvor', r3.get('msg'))
    await pg.wait_for_timeout(2700)
    await pg.screenshot(path=f'radar_{tag}_boyer.png')
    await pg.evaluate("() => { visibility = window.__vis; S.sets = (S.sets || []).filter(s => !String(s.id).startsWith('r3')); RADV.bT = 0; }")
    # off and on again with the button
    await pg.evaluate("() => plotSetOpen(true)"); await pg.click('#plotSet [data-act=radar][data-on="0"]'); await pg.wait_for_timeout(300)
    await pg.screenshot(path=f'radar_{tag}_innstillinger.png')
    await pg.evaluate("() => plotSetOpen(false)"); await pg.wait_for_timeout(1200)
    s = json.loads(await pg.evaluate(STATE)); off = await pg.evaluate("S.settings.radar")
    check(s['kind'] == '' and not s['run'] and off is False and s['btn'] == ['1', '0*'], f'{tag}: av: bildet er borte, loopen står, valget er lagret', {'kind': s['kind'], 'run': s['run'], 'set': off, 'btn': s['btn']})
    await pg.evaluate("() => plotSetOpen(true)"); await pg.click('#plotSet [data-act=radar][data-on="1"]'); await pg.evaluate("() => plotSetOpen(false)"); await pg.wait_for_timeout(1500)
    s = json.loads(await pg.evaluate(STATE))
    check(s['kind'] == 'radar' and s['run'], f'{tag}: på igjen: bildet kommer tilbake', s['kind'])


# (steg 184) the precipitation on the radar: the weather forced (precipAt at the boat: showers now, a front from H0 + 0.4), the wind
# from 250° at 12 m/s, thick fog at night, the clock locked (S.mult 0); where the echoes stand (their centre on the grid, km from the
# boat), and how many cells of the picture show rain
WXSET = """async () => { const b = S.boat; window.__keep = {t:S.t, mult:S.mult, wx:WX_FORCE}; S.mult = 0; S.t = Math.round((Date.UTC(2028, 2, 10, 22) - EPOCH) / 6e4); window.__H0 = S.t / 60;
  window.__pr = precipAt; window.__vis2 = visibility; WX_FORCE = {w:12, d:250}; visibility = () => 0.3;
  precipAt = (H, p) => H >= window.__H0 + 0.4 ? 0.85 : 0.3; RADV.wx.F = null; RADV.wx.wc = null; return 1; }"""
WXSTATE = """JSON.stringify((() => { const W = RADV.wx, F = W.F; if (!F) return {n:0, on:radCv.dataset.on || ''}; const b = S.boat.pos, gs = F.gs, G = F.G;
  let n = 0, sx = 0, sy = 0, s = 0, west = 0, east = 0, wsum = 0;
  for (let j = 0; j < G; j++) for (let i = 0; i < G; i++){ const a = W.disp[j * G + i]; if (a < 0.05) continue; n++;
    const x = (F.x0 + (i + 0.5) * F.cell * gs - b.x) / gs, y = (F.y0 + (j + 0.5) * F.cell * gs - b.y) / gs; sx += a * x; sy += a * y; s += a; if (x < -2) west++; if (x > 2) east++; }
  return {n, cx:s ? sx / s : 0, cy:s ? sy / s : 0, west, east, on:radCv.dataset.on || '', w:+radCv.dataset.w || 0, ms:RADV.ms}; })())"""


async def regn(pg, tag):
    await pg.evaluate(SETUP, ['sjark', 'radar'])
    await pg.evaluate(WXSET); await pg.wait_for_timeout(5600)   # two turns
    a = json.loads(await pg.evaluate(WXSTATE))
    print(f'   {tag} regn nå:', a)
    check(a['n'] > 40 and a['w'] > 40, f'{tag}: bygene står som ekko i radarbildet i tåke om natta', a['n'])
    await pg.screenshot(path=f'radar_{tag}_regn.png')
    # the clock moved six game minutes, still locked: the showers have moved downwind (towards 070°, 4.3 km at 12 m/s): the best match
    # of the picture before and after, shifted cell by cell; then six more, and the front (0.4 h off at first, 17 km; then 8.6 km) has
    # come into the west of the picture
    await pg.evaluate("() => { const F = RADV.wx.F; window.__d0 = {d:Float32Array.from(RADV.wx.disp), x0:F.x0, y0:F.y0}; S.t += 6; }"); await pg.wait_for_timeout(5600)
    b2 = json.loads(await pg.evaluate(WXSTATE))
    mv = await pg.evaluate("""() => { const F = RADV.wx.F, G = F.G, D0 = window.__d0, D1 = RADV.wx.disp, c = F.cell * F.gs;
      const ox = Math.round((F.x0 - D0.x0) / c), oy = Math.round((F.y0 - D0.y0) / c); let best = null, bs = -1;
      for (let sy = -14; sy <= 14; sy++) for (let sx = -14; sx <= 14; sx++){ let v = 0;
        for (let j = 0; j < G; j++){ const j0 = j + oy - sy; if (j0 < 0 || j0 >= G) continue;
          for (let i = 0; i < G; i++){ const i0 = i + ox - sx; if (i0 < 0 || i0 >= G) continue; v += D0.d[j0 * G + i0] * D1[j * G + i]; } }
        if (v > bs){ bs = v; best = [sx, sy]; } }
      const dx = best[0] * F.cell, dy = best[1] * F.cell; return {dx, dy, km:Math.hypot(dx, dy), brg:(Math.atan2(dx, -dy) * 180 / Math.PI + 360) % 360}; }""")
    print(f'   {tag} regn seks spillminutter senere:', b2, 'flyttet', mv)
    check(abs(mv['km'] - 4.32) < 1.3 and abs(((mv['brg'] - 70 + 180) % 360) - 180) < 20, f'{tag}: bygene har flyttet seg med vinden på seks spillminutter (%.1f km mot %03.0f°; vinden fra 250° gir 4,3 km mot 070°)' % (mv['km'], mv['brg']))
    await pg.evaluate("() => { S.t += 6; }"); await pg.wait_for_timeout(5600)
    c = json.loads(await pg.evaluate(WXSTATE))
    print(f'   {tag} regn tolv spillminutter senere:', c)
    check(c['west'] > b2['west'] + 20 and c['cx'] < b2['cx'], f'{tag}: fronten fra vest kommer inn i bildet og nærmer seg', {'vest': (a['west'], b2['west'], c['west'])})
    await pg.screenshot(path=f'radar_{tag}_front.png')
    # heavy rain everywhere: the land's shadow holds for the rain as for the land (along the bearings with land, behind its face the
    # cells stay dark; along the bearings without, most of them echo: the far edge of heavy rain fades by the rain on the way), and
    # what a frame costs with the rain on the screen
    await pg.evaluate("() => { precipAt = () => 1; RADV.wx.F = null; }"); await pg.wait_for_timeout(5600)
    sh = await pg.evaluate("""() => { const W = RADV.wx, F = W.F, G = F.G, gs = F.gs, b = S.boat.pos, rk = radarRangeKm(RADV.kind), c = F.cell * gs, n = RADAR.spokes;
      let bl = 0, bn = 0, ol = 0, on = 0;
      for (let i = 0; i < n; i++){ const sp = RADV.sp[i]; if (!sp) continue; const a = (i + 0.5) / n * 2 * Math.PI, dx = Math.sin(a), dy = -Math.cos(a), open = !(sp.sh < rk);
        for (let r = (open ? 1 : sp.sh + 2 * F.cell); r < rk - F.cell; r += F.cell){ const ci = Math.floor((b.x + dx * r * gs - F.x0) / c), cj = Math.floor((b.y + dy * r * gs - F.y0) / c);
          const lit = W.disp[cj * G + ci] > 0.05; if (open){ on++; if (lit) ol++; } else { bn++; if (lit) bl++; } } }
      return {behind:+(bl / Math.max(1, bn)).toFixed(3), bn, open:+(ol / Math.max(1, on)).toFixed(3), on}; }""")
    check(sh['bn'] > 50 and sh['behind'] < 0.15 and sh['open'] > 0.5, f'{tag}: landets skygge gjelder regnet: mørkt bak kysten, ekko i åpen sjø', sh)
    if tag == 'liggende':
        async def frames(sec):
            v = []; t0 = time.time()
            while time.time() - t0 < sec: v.append(await pg.evaluate("RADV.ms")); await asyncio.sleep(0.1)
            v = sorted(v[5:]); return {'median': round(v[len(v) // 2], 2), 'p90': round(v[int(len(v) * 0.9)], 2), 'max': round(v[-1], 2)}
        f1 = await frames(4); cdp = await pg.context.new_cdp_session(pg); await cdp.send('Emulation.setCPUThrottlingRate', {'rate': 4})
        f4 = await frames(5); await cdp.send('Emulation.setCPUThrottlingRate', {'rate': 1})
        print('   tid per bilde med kraftig regn (ms): normal', f1, 'CPU ×4', f4)
        check(f1['median'] < 4 and f4['median'] < 16, 'med regnet i bildet koster radarbildet fortsatt lite (median under 4 ms, under 16 ms med CPU ×4)', (f1, f4))
    # the day chart: the precipitation in its darker ochre (Gemini's review 15.12.2026)
    await pg.evaluate("() => { S.t = Math.round((Date.UTC(2028, 2, 10, 11) - EPOCH) / 6e4); precipAt = () => 0.45; RADV.wx.F = null; renderBase(); scheduleStatic(); }"); await pg.wait_for_timeout(5600)
    dc = await pg.evaluate("() => ({c:radarRainCol().c.join(','), want:RADV.COL.rainDay.join(','), w:+radCv.dataset.w || 0})")
    check(dc['c'] == dc['want'] and dc['w'] > 40, f'{tag}: på dagkartet står regnet i oker', dc)
    await pg.screenshot(path=f'radar_{tag}_regn_dag.png')
    # a pole buoy in a heavy shower 1.4 km off is hidden by the rain; in the dry it is seen
    r = await pg.evaluate("""async () => { const b = S.boat, gs = gridScale(b.pos);
      precipAt = () => 1; RADV.wx.F = null; S.sets = (S.sets || []).filter(s => !String(s.id).startsWith('r4'));
      let q = null; for (let i = 0; i < 72 && !q; i++){ const a = i * 5 * Math.PI / 180, z = d => ({x:b.pos.x + Math.sin(a) * d * gs, y:b.pos.y - Math.cos(a) * d * gs});
        if ([1.2, 1.4, 1.6].every(d => !isLand(z(d))) && radarLos(b.pos, z(1.6), 1.6)) q = [z(1.3), z(1.5)]; }
      if (!q) return {err:'no open water'};
      S.sets.push({id:'r4a', vid:S.cur, kind:'garn', n:10, a:q[0], b:q[1], tSet:S.t - 60, depth:50, acc:{}, dead:0, lost:null, rep:false, warn:0, cond:0.9});
      RADV.bT = 0; await new Promise(r => setTimeout(r, 3500)); const wet = +radCv.dataset.b || 0;
      precipAt = () => 0; RADV.wx.F = null; RADV.bT = 0; await new Promise(r => setTimeout(r, 3500)); const dry = +radCv.dataset.b || 0;
      S.sets = S.sets.filter(s => !String(s.id).startsWith('r4')); return {wet, dry}; }""")
    check(r.get('wet') == 0 and r.get('dry') == 2, f'{tag}: bøyestengene i en kraftig byge skjules av regnet, i opphold ses de (6 b iii)', r)
    # the button hides the rain with the rest
    await pg.evaluate("() => { precipAt = () => 0.6; RADV.wx.F = null; S.settings.radar = false; radarPaint(); }"); await pg.wait_for_timeout(1300)
    off = json.loads(await pg.evaluate(WXSTATE))
    check(off['on'] == '', f'{tag}: «Radarbilde Av» skjuler regnet med resten', off['on'])
    await pg.evaluate("() => { S.settings.radar = true; precipAt = window.__pr; visibility = window.__vis2; WX_FORCE = window.__keep.wx; S.mult = window.__keep.mult; S.t = window.__keep.t; RADV.wx.F = null; RADV.wx.wc = null; renderBase(); radarPaint(); }")
    return a, b2, c


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        errs = []
        for tag, vp in (('liggende', {'width': 1280, 'height': 800}), ('staaende', {'width': 800, 'height': 1280})):
            if os.environ.get('KYST_TUT_ONE') == 'liggende' and tag == 'staaende': continue
            pg = await (await b.new_context(viewport=vp)).new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
            await boot(pg)
            if os.environ.get('KYST_RADAR_R4'):
                await regn(pg, tag); await pg.close(); continue
            await picture(pg, tag)
            await regn(pg, tag)
            if tag != 'liggende': await pg.close(); continue
            # no radar, the open trebåt, port, and the open array's longer scale
            out = {}
            for name, args in (('ingen', ['sjark', '']), ('trebat', ['trebat', 'radar']), ('aapen', ['breisjark', 'radarA'])):
                await pg.evaluate(SETUP, args); await pg.wait_for_timeout(1500); out[name] = json.loads(await pg.evaluate(STATE))
                if name == 'ingen': await pg.screenshot(path='radar_liggende_uten.png')   # (the before picture: the same place without a radar)
            check(out['ingen']['kind'] == '' and out['ingen']['btn'] == [], 'uten radar: ikke noe bilde og ingen knapp', out['ingen']['btn'])
            check(out['trebat']['kind'] == '' and out['trebat']['btn'] == [], 'på den åpne trebåten passer ikke kuppelen: ikke noe bilde', out['trebat']['kind'])
            check(out['aapen']['kind'] == 'radarA' and abs(out['aapen']['r'] - out['aapen']['want']) < 1.5 and out['aapen']['want'] > 0, 'den åpne antennen: 8 nm', round(out['aapen']['r'], 1))
            await pg.screenshot(path='radar_liggende_aapen.png')
            await pg.evaluate("() => { S.boat.status = 'port'; S.boat.port = 'husoy'; S.boat.pos = {...portById('husoy').p}; radarPaint(); }"); await pg.wait_for_timeout(1300)
            s = json.loads(await pg.evaluate(STATE)); check(s['kind'] == '' and not s['run'], 'i havn: ikke noe bilde', s['kind'])
            # the frame time: a few seconds at normal speed, then on a CPU four times slower
            await pg.evaluate(SETUP, ['sjark', 'radar']); await pg.evaluate(FAKE)
            async def frames(sec):
                v = []; t0 = time.time()
                while time.time() - t0 < sec: v.append(await pg.evaluate("RADV.ms")); await asyncio.sleep(0.1)
                v = sorted(v[5:]); return {'median': round(v[len(v) // 2], 2), 'p90': round(v[int(len(v) * 0.9)], 2), 'max': round(v[-1], 2)}
            n0 = await pg.evaluate("RADV.n"); f1 = await frames(4); n1 = await pg.evaluate("RADV.n")
            cdp = await pg.context.new_cdp_session(pg); await cdp.send('Emulation.setCPUThrottlingRate', {'rate': 4})
            f4 = await frames(5); await cdp.send('Emulation.setCPUThrottlingRate', {'rate': 1})
            print('   tid per bilde (ms): normal', f1, 'CPU ×4', f4, 'bilder i sekundet', round((n1 - n0) / 4.0, 1))
            check(f1['median'] < 4 and f4['median'] < 16, 'radarbildet koster lite per bilde (median under 4 ms, under 16 ms med CPU ×4)', (f1, f4))
            check((n1 - n0) / 4.0 <= 22, 'høyst rundt 20 bilder i sekundet', round((n1 - n0) / 4.0, 1))
            # a pinch: the scale changes a little every 50 ms for two seconds; the picture is rebuilt only now and then, not every frame
            z = await pg.evaluate("""async () => { const z0 = view.z, rb0 = RADV.rb || 0; let mx = 0, n = 0; const t0 = performance.now();
              while (performance.now() - t0 < 2000){ view.z *= 1.02; applyView(); await new Promise(r => setTimeout(r, 50)); mx = Math.max(mx, RADV.ms); n++; }
              await new Promise(r => setTimeout(r, 600)); const rb = (RADV.rb || 0) - rb0; view.z = z0; applyView(); return {steps:n, rb, max:+mx.toFixed(2)}; }""")
            print('   pinch-zoom:', z)
            check(z['rb'] <= z['steps'] / 4 + 2 and z['max'] < 25, 'under zoom bygges landbildet sjelden på nytt (%d ganger på %d steg), høyst %.1f ms per bilde' % (z['rb'], z['steps'], z['max']))
            await pg.evaluate("() => { npcStates = window.__np; }")

            # ---- part 2: Autonav in thick fog with the ferry, without and with the radar ----
            await pg.evaluate("() => { S.settings.autoOn = false; const b = S.boat; b.type = 'sjark'; applyVessel(); b.fuel = BOAT.fuelCap; S.equip.radarA = false; }")
            res = {}
            for name, rad in (('uten', False), ('med', True)):
                await pg.evaluate("(r) => { S.equip.radar = r; window.__vis = visibility; visibility = () => 0.5; SJV.sigLog.length = 0; }", rad)
                try: r = await run(pg, 'ferje', 'npc', 7, 4)
                finally: await pg.evaluate("() => { visibility = window.__vis; }")
                if not r or 'S' not in r: check(False, f'tåke {name} radar (oppsettet)', r); continue
                s = summary(r); S_ = r['S']; s['min'] = round((S_[-1]['H'] - S_[0]['H']) * 60, 1); s['radar'] = await pg.evaluate("SJV.radar")
                s['slow'] = round(sum(1 for q in S_ if q['e19'] == 'on') / max(1, len(S_)), 2); res[name] = s
                print(f'   tåke {name} radar:', json.dumps({k: s[k] for k in ('radar', 'min', 'e19', 'slow', 'vmin', 'rngMin', 'warn1', 'own', 'E')}))
            if 'uten' in res and 'med' in res:
                check(res['med']['radar'] == 'radar' and res['uten']['radar'] is None, 'Autonav ser radaren bare når den finnes', (res['uten']['radar'], res['med']['radar']))
                check(res['med']['rngMin'] >= 150 and res['uten']['rngMin'] >= 150, 'de passerer klar av hverandre med og uten radar (%d og %d m)' % (res['uten']['rngMin'], res['med']['rngMin']))
                # (a tolerance of two samples on the share, Jonas 02.12.2026, A: one sample of about a hundred at the minimum steerage speed made it red
                # while the meeting took as long; 19 e takes her down for a moment when the plot shows a real risk before the turn opens the CPA)
                check(res['med']['slow'] <= res['uten']['slow'] + 0.02 and res['med']['min'] <= res['uten']['min'] + 0.5, 'med radar går Autonav ikke saktere eller lenger (andel i minste styrefart %s mot %s, møtet %s mot %s spillminutter)' % (res['med']['slow'], res['uten']['slow'], res['med']['min'], res['uten']['min']))
            # neither turning (the ferry's and Autonav's reach set to nothing, so the CPA stays under the limit unless she slows): 19 e takes
            # her down with and without the radar; with it she is let off as soon as the plot shows the CPA over the limit («inntil faren
            # for sammenstøt er over»), without it only over 1.3 times the limit. Both pass clear
            stiff = {}
            for name, rad in (('uten', False), ('med', True)):
                await pg.evaluate("(r) => { S.equip.radar = r; window.__vis = visibility; visibility = () => 0.5; window.__rn = [SJV.RNPCF, SJV.ROWNF, RADAR.rown]; SJV.RNPCF = 0; SJV.ROWNF = 0; RADAR.rown = 0; window.__lead = sjvLead; sjvLead = () => -1; }", rad)
                try: r = await run(pg, 'ferje', 'npc', 7, 4)
                finally: await pg.evaluate("() => { visibility = window.__vis; SJV.RNPCF = window.__rn[0]; SJV.ROWNF = window.__rn[1]; RADAR.rown = window.__rn[2]; sjvLead = window.__lead; S.equip.radar = false; }")
                if not r or 'S' not in r: check(False, f'19 e {name} radar (oppsettet)', r); continue
                s = summary(r); S_ = r['S']; s['slow'] = round(sum(1 for q in S_ if q['e19'] == 'on') / max(1, len(S_)), 2)
                past = next((q['H'] for q in S_ if q['tcpa'] < 0), S_[-1]['H']); s['min'] = round((past - S_[0]['H']) * 60, 1); s['rng0'] = S_[0]['rng']; stiff[name] = s
                print(f'   19 e, ingen svinger, {name} radar:', json.dumps({k: s[k] for k in ('min', 'rng0', 'e19', 'slow', 'vmin', 'rngMin')}))
            if 'uten' in stiff and 'med' in stiff:
                check(stiff['med']['e19'] and stiff['uten']['e19'], '19 e: tåkesignalet forut og reell fare tar Autonav ned i fart med og uten radar')
                check(stiff['med']['rngMin'] >= 150 and stiff['uten']['rngMin'] >= 150, 'de går klar av hverandre (nærmest %d m uten og %d m med radar)' % (stiff['uten']['rngMin'], stiff['med']['rngMin']))
            await pg.close()
        check(errs == [], 'ingen sidefeil', errs[:3])
        await b.close()

asyncio.run(main())
