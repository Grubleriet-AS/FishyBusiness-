"""The radar (steg 181, core/12r-radar.js, ui/03h-radar.js; docs/planer/radar.md). Prints OK or FEIL per check, then the page errors.

Part 1, the picture on the chart plotter, in landscape and portrait: a sjark with the dome on a ground near the coast off Senja; the
sweep goes round and the picture fills (the land's echoes, at the scale's radius on the screen), a vessel coming head-on is painted
with the ARPA's ring and its CPA, «Radarbilde På/Av» under Innstillinger hides it and shows it again (and is kept in S.settings), no
picture without a radar, on the open trebåt (the dome does not fit her) or in port; the open array has the longer scale. The time a
frame takes, at normal speed and on a CPU four times slower. Screenshots: tests/out/radar_*.png.
Part 2, Autonav in thick fog (0.5 km) with the Senja ferry on a crossing course (colregtest's set-up), the same meeting without and
with the radar: what 19 e does (the minimum steerage speed) and how long the meeting takes in game minutes; and with neither turning
(the CPA about nothing, a real risk) the radar still takes her down to the minimum steerage speed (19 e: only «når man er kommet til at
det ikke er fare» is she let off).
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
    # off and on again with the button
    await pg.evaluate("() => plotSetOpen(true)"); await pg.click('#plotSet [data-act=radar][data-on="0"]'); await pg.wait_for_timeout(300)
    await pg.screenshot(path=f'radar_{tag}_innstillinger.png')
    await pg.evaluate("() => plotSetOpen(false)"); await pg.wait_for_timeout(1200)
    s = json.loads(await pg.evaluate(STATE)); off = await pg.evaluate("S.settings.radar")
    check(s['kind'] == '' and not s['run'] and off is False and s['btn'] == ['1', '0*'], f'{tag}: av: bildet er borte, loopen står, valget er lagret', {'kind': s['kind'], 'run': s['run'], 'set': off, 'btn': s['btn']})
    await pg.evaluate("() => plotSetOpen(true)"); await pg.click('#plotSet [data-act=radar][data-on="1"]'); await pg.evaluate("() => plotSetOpen(false)"); await pg.wait_for_timeout(1500)
    s = json.loads(await pg.evaluate(STATE))
    check(s['kind'] == 'radar' and s['run'], f'{tag}: på igjen: bildet kommer tilbake', s['kind'])


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        errs = []
        for tag, vp in (('liggende', {'width': 1280, 'height': 800}), ('staaende', {'width': 800, 'height': 1280})):
            if os.environ.get('KYST_TUT_ONE') == 'liggende' and tag == 'staaende': continue
            pg = await (await b.new_context(viewport=vp)).new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
            await boot(pg)
            await picture(pg, tag)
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
                check(res['med']['slow'] <= res['uten']['slow'] and res['med']['min'] <= res['uten']['min'] + 0.5, 'med radar går Autonav ikke saktere eller lenger (andel i minste styrefart %s mot %s, møtet %s mot %s spillminutter)' % (res['med']['slow'], res['uten']['slow'], res['med']['min'], res['uten']['min']))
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
