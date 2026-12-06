"""The detail map from the terrain model in 3D (DTM D3, steg 187, 03.12.2026; view3d/17-draw.js DTMW, terFS in view3d/01-shaders.js;
docs/planer/dtm-detaljkart.md «D3 bygd»). On High («#qfix»), with the whole coast and the layer in the build, at Gryllefjord, Kristiansund,
Bergen and Hammerfest on an October day:
  the window (1024² texels of 10 m round the boat) is made from the blocks, has data, and is put up in slices of a few ms
  pictures with the window and without it (the same frame, the window hidden: the mesh's normal as before), low over the sea and from a
  drone, tests/out/dtm_<place>_<lav|hoy>.png and dtm_<place>_<lav|hoy>_uten.png; the share of pixels that differ
  the frame time in SwiftShader with and without it (the mean of the frames over a few seconds)
At Gryllefjord also:
  the window made again with the CPU slowed 4× (CDP): its time in all, its slices and the longest, and the frames meanwhile
  the boat runs 3.5 km over open water, so the window is changed on the way: the frames while the new one is made and before
Then on Middle: not drawn (terFS has it on MATQ 2 only), and after 30 s no window and no texture. No GL errors and no page errors.
Prints the numbers that dtm-detaljkart.md keeps. Needs the whole coast with the layer (python3 tools/map/release.py, python3
tools/map/game.py, node build.mjs); a build without it says so and stops."""
import asyncio, base64, json, os, sys
from playwright.async_api import async_playwright
from _env import *

def check(c, what, extra=''): print(('OK  ' if c else 'FEIL') + ' ' + what + (('  ' + str(extra)) if extra else ''))

PLACES = [('gryllefjord', 69.365, 17.07), ('kristiansund', 63.11, 7.73), ('bergen', 60.395, 5.30), ('hammerfest', 70.664, 23.68)]

# the frames over ms: their mean, 95th percentile and longest (ms), and how many
FRAMES = """(ms) => new Promise(res => { const d = []; const t0 = performance.now(); let t = t0;
  const f = () => { const n = performance.now(); d.push(n - t); t = n; if (n - t0 < ms) requestAnimationFrame(f); else { d.shift(); d.sort((a, b) => a - b);
    res({n:d.length, mean:+(d.reduce((a, b) => a + b, 0) / Math.max(1, d.length)).toFixed(1), p95:+(d[Math.floor(d.length * 0.95)] || 0).toFixed(1), max:+(d[d.length - 1] || 0).toFixed(1)}); } };
  requestAnimationFrame(f); })"""

# a sea point 350-750 m off the land near a place, and the direction with the most land 1-4 km out (as tests/terrshot.py)
SEA = """([la, lo, dmin]) => { const c = P(la, lo); for (let r = 0; r <= 60; r++) for (let a = 0; a < Math.max(1, r * 6); a++){
  const t = a / Math.max(1, r * 6) * 2 * Math.PI, q = {x:c.x + Math.cos(t) * r * 0.1, y:c.y + Math.sin(t) * r * 0.1};
  if (!isLandFar(q) && coastDistFar(q) >= dmin && coastDistFar(q) <= dmin + 0.4) return q; } return null; }"""
AIM = """(q) => { let best = 0, bd = 0; for (let k = 0; k < 72; k++){ const a = k / 72 * 2 * Math.PI; let s = 0;
  for (let r = 1; r <= 4; r += 0.25) if (isLandFar({x:q.x + Math.sin(a) * r, y:q.y - Math.cos(a) * r})) s++;
  if (s > best){ best = s; bd = a; } } return bd; }"""

async def place(pg, lat, lon):
    q = await pg.evaluate(SEA, [lat, lon, 0.35])
    await pg.evaluate("(q) => mapNeed(q, MAPD.simR)", q)
    await pg.evaluate("""(q) => { window.cloudAt = () => 0.15; window.precipAt = () => 0; const b = S.boat; b.status = 'idle'; b.port = null; b.pos = {x:q.x, y:q.y}; S.plan = null; S.draft = []; b.v = 0;
      S.t = Math.round((Date.UTC(2027, 9, 8, 0) + 11.5 * 3.6e6 - EPOCH) / 6e4); if (!G3.isActive()) G3.show(true); }""", q)
    await pg.wait_for_function("G3.isActive()", timeout=120000)
    try:
        await pg.wait_for_function("""(q) => { const D = G3._debug, N = D.NEARM, F = D.FINEM; return N && !N.stale && F && !F.stale && Math.abs(N.cx - q.x * 1000) < 2500 && Math.abs(N.cz - q.y * 1000) < 2500 && mapViewIn(q); }""", arg=q, timeout=300000)
    except Exception as e:
        print('   (venter fortsatt:', lat, lon, str(e)[:80], ')')
    return q

async def look(pg, q, dist=260, pitch=0.1):
    a = await pg.evaluate(AIM, q)
    await pg.evaluate("([a, dist, pitch]) => { window.__dtmA = a; const c = G3._debug.cam; c.helm = false; c.dist = dist; c.pitch = pitch; c.yaw = a - G3._debug.bv.head; }", [a, dist, pitch])
    await pg.wait_for_timeout(3500)
    return round(a * 180 / 3.14159)

# the window hidden or not, the boat where she is and the camera's yaw set again, then two frames drawn
HOLD = """async ([dist, pitch, hide]) => { const D = G3._debug, c = D.cam, a = window.__dtmA; G3._debug.dtmHide = hide; c.dist = dist; c.pitch = pitch; if (a != null) c.yaw = a - D.bv.head;
  for (let i = 0; i < 2; i++) await new Promise(r => requestAnimationFrame(r)); }"""

# the canvas read in a frame, right after the game has drawn it (no HUD; a Playwright screenshot waits for a still page)
async def shot(pg, fn):
    url = await pg.evaluate("() => new Promise(res => requestAnimationFrame(() => res(document.getElementById('gl').toDataURL('image/png'))))")
    open(os.path.join(OUT, fn), 'wb').write(base64.b64decode(url.split(',', 1)[1]))
    # the share of pixels that differ from the last shot (by more than 6 of 255 in a channel), read in the page
    return await pg.evaluate("""(u) => new Promise(res => { const i = new Image(); i.onload = () => { const c = document.createElement('canvas'); c.width = i.width; c.height = i.height; const g = c.getContext('2d'); g.drawImage(i, 0, 0);
      const d = g.getImageData(0, 0, c.width, c.height).data, p = window.__dtmPrev; window.__dtmPrev = d; if (!p || p.length !== d.length){ res(null); return; } let n = 0; for (let k = 0; k < d.length; k += 4) if (Math.abs(d[k] - p[k]) > 6 || Math.abs(d[k + 1] - p[k + 1]) > 6 || Math.abs(d[k + 2] - p[k + 2]) > 6) n++; res(+(n / (d.length / 4)).toFixed(3)); }; i.src = u; })""", url)

WIN = "(() => { const D = G3._debug, w = D.dtmWin; return w.tex && !w.job && w.fade >= 1 && Math.max(Math.abs(D.bv.x - w.cx), Math.abs(D.bv.z - w.cz)) < 3000; })()"

async def report(R, errs, b):
    for name in [n for n, _, _ in PLACES if n in R]:
        r = R[name]; w = r['win']; last = w['last'] or {}
        check(w['tex'] and r['data'] and r['data'] > 0.05, name + ': vinduet er laget og har data (andelen av vinduet med data)', {'data': r['data'], 'blokker': last.get('blocks')})
        check(last.get('maxSlice', 99) <= 8, name + ': bitene er korte (lengste, ms)', {'maxSlice': last.get('maxSlice'), 'ms': last.get('ms'), 'bilder': last.get('slices'), 'tid': last.get('wall')})
        check(any(d[0] is not None and d[0] >= d[1] + 0.02 for d in r['diff'].values()), name + ': bildene med og uten vinduet skiller seg mer enn to bilder uten, lavt eller høyt (andelen piksler [med mot uten, uten mot uten]; lavt er landet ofte langt unna og lite)', r['diff'])
    s = R.get('strupet4x') or {'last': None}
    if 'strupet4x' in R: check((s['last'] or {}).get('maxSlice', 99) <= 12, 'strupet 4x: den lengste biten (ms; tidsbudsjettet er 3 ms, en rad kan gå over)', s['last'])
    mid = R.get('middels')
    if mid: check(mid['lvl'] == 1 and not mid['on'] and not mid['tex'] and not mid['job'] and not mid['cpu'], 'på Middels: etter 30 s intet vindu, ingen tekstur og ingen buffere', mid)
    check(R.get('gl', 0) == 0 and R.get('gl2', 0) == 0, 'ingen GL-feil', [R.get('gl'), R.get('gl2')])
    check(not errs, 'ingen sidefeil', errs[:2])
    print(json.dumps({k: v for k, v in R.items() if k in ('strupet4x', 'tur', 'minne')}))

    await b.close()

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--enable-precise-memory-info'])
        pg = await (await b.new_context(viewport={'width': 1280, 'height': 800})).new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg, GAME)
        if not await pg.evaluate("!!MAPD.L.dtm"):
            print('FEIL bygget har ikke laget dtm (hele kysten med laget: tools/map/release.py, tools/map/game.py, node build.mjs)'); await b.close(); return
        R = {}
        only = sys.argv[1] if len(sys.argv) > 1 else ''   # 'steder': the pictures only; 'logikk': the slowed CPU, the run, the memory and Middle only
        for name, lat, lon in (PLACES if only != 'logikk' else []):
            q = await place(pg, lat, lon)
            try: await pg.wait_for_function(WIN, timeout=240000)
            except Exception as e: print('   (vinduet kom ikke:', name, str(e)[:80], ')')
            await pg.wait_for_timeout(6000)   # the chunks with the trees and the houses, a few a frame
            w = await pg.evaluate("G3._debug.dtmWin")
            # how much of the window has data (dtmAt every 200 m)
            cov = await pg.evaluate("""(r) => { if (!r) return null; let n = 0, d = 0; for (let j = 0; j < 51; j++) for (let i = 0; i < 51; i++){ n++; if (dtmAt(r[0] + 100 + i * 200, r[1] + 100 + j * 200)) d++; } return +(d / n).toFixed(3); }""", w['r'])
            R[name] = {'win': w, 'data': cov, 'diff': {}}
            for view, dist, pitch in (('lav', 260, 0.1), ('hoy', 1100, 0.42)):
                R[name]['dir'] = await look(pg, q, dist, pitch)
                # the pair in two frames one after the other, the boat held still and the camera set again (she swings and drifts)
                # (the sea moves between two frames: the share that differs between two without the window is the base)
                await pg.evaluate(HOLD, [dist, pitch, True]); await shot(pg, 'dtm_%s_%s_uten0.png' % (name, view))
                await pg.evaluate(HOLD, [dist, pitch, True]); base = await shot(pg, 'dtm_%s_%s_uten.png' % (name, view))
                await pg.evaluate(HOLD, [dist, pitch, False])
                R[name]['diff'][view] = [await shot(pg, 'dtm_%s_%s.png' % (name, view)), base]
                if view == 'lav':
                    R[name]['frames_med'] = await pg.evaluate(FRAMES, 6000)
                    await pg.evaluate("() => { G3._debug.dtmHide = true; }"); R[name]['frames_uten'] = await pg.evaluate(FRAMES, 6000); await pg.evaluate("() => { G3._debug.dtmHide = false; }")
            print(name, json.dumps(R[name]))
        # Gryllefjord again, in a page that draws only what the logic needs (GAME3D_MIN, 640 × 400: with the CPU slowed 4× SwiftShader
        # draws the full scene a frame every few seconds, and the window takes a slice a frame): the window made with the CPU slowed 4×,
        # and a run of 3.5 km over open water
        R['gl'] = await pg.evaluate("G3._debug.glErr()"); errs0 = list(errs)
        await pg.close()
        if only == 'steder': return await report(R, errs0, b)
        pg = await (await b.new_context(viewport={'width': 640, 'height': 400})).new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg, GAME3D_MIN)
        q = await place(pg, 69.365, 17.07)
        await pg.wait_for_function(WIN, timeout=240000); await look(pg, q)
        cdp = await pg.context.new_cdp_session(pg)
        base = await pg.evaluate(FRAMES, 4000)
        await cdp.send('Emulation.setCPUThrottlingRate', {'rate': 4})
        n0 = await pg.evaluate("G3._debug.dtmWin.builds"); await pg.evaluate("() => { G3._debug.dtmMaxReset(); G3._debug.dtmRebuild(); }")
        fr = asyncio.ensure_future(pg.evaluate(FRAMES, 30000))
        await pg.wait_for_function("G3._debug.dtmWin.builds > %d" % n0, timeout=1200000, polling=1000)
        slow = await pg.evaluate("G3._debug.dtmWin"); slow_fr = await fr
        slow_base = await pg.evaluate(FRAMES, 6000)
        await cdp.send('Emulation.setCPUThrottlingRate', {'rate': 1})
        R['strupet4x'] = {'last': slow['last'], 'maxSlice': slow['maxSlice'], 'frames_under': slow_fr, 'frames_etter': slow_base, 'frames_ustrupet': base}
        print('strupet4x', json.dumps(R['strupet4x']))
        # the run: a straight line over the sea (every 100 m at least 150 m from the land), 100 m a step
        LINE = """() => { const b = S.boat.pos; for (let k = 0; k < 72; k++){ const a = k / 72 * 2 * Math.PI; let ok = true;
            for (let r = 0.1; r <= 3.6 && ok; r += 0.1){ const q = {x:b.x + Math.sin(a) * r, y:b.y - Math.cos(a) * r}; if (isLandFar(q) || coastDistFar(q) < 0.08) ok = false; }
            if (ok) return a; } return null; }"""
        line = await pg.evaluate(LINE)
        if line is None:   # off the fjord's mouth, farther from the land
            q2 = await pg.evaluate(SEA, [69.365, 17.07, 1.5])
            if q2:
                await pg.evaluate("(q) => mapNeed(q, MAPD.simR)", q2)
                await pg.evaluate("(q) => { const b = S.boat; b.pos = {x:q.x, y:q.y}; b.v = 0; }", q2)
                await pg.wait_for_function(WIN, timeout=600000, polling=1000)
                line = await pg.evaluate(LINE)
        if line is None:
            check(False, 'fant en rett linje over sjøen ved Gryllefjord for turen');
        else:
            await pg.evaluate("() => { G3._debug.dtmMaxReset(); }"); n0 = await pg.evaluate("G3._debug.dtmWin.builds")
            run = await pg.evaluate("""async (a) => { const b = S.boat, p0 = {x:b.pos.x, y:b.pos.y}, D = G3._debug, out = {during:[], other:[], builds0:D.dtmWin.builds}; let t = performance.now();
              let k = 0; const step = () => new Promise(r => requestAnimationFrame(() => { const n = performance.now(); (D.dtmWin.job ? out.during : out.other).push(n - t); t = n; r(); }));
              for (; k <= 120; k++){ const r = Math.min(3.5, k * 0.05); b.pos = {x:p0.x + Math.sin(a) * r, y:p0.y - Math.cos(a) * r}; b.heading = a; await step(); }
              const t1 = performance.now(); while (performance.now() - t1 < 15000){ await step(); if (!D.dtmWin.job && D.dtmWin.builds > out.builds0) break; }
              const st = d => { d = d.slice().sort((x, y) => x - y); return {n:d.length, mean:+(d.reduce((x, y) => x + y, 0) / Math.max(1, d.length)).toFixed(1), p95:+(d[Math.floor(d.length * 0.95)] || 0).toFixed(1), max:+(d[d.length - 1] || 0).toFixed(1)}; };
              const v = D.bv; return {during:st(out.during), other:st(out.other), builds:D.dtmWin.builds - out.builds0, moved:+(Math.hypot(v.x - p0.x * 1000, v.z - p0.y * 1000) / 1000).toFixed(2), maxSlice:D.dtmWin.maxSlice, last:D.dtmWin.last}; }""", line)
            R['tur'] = run; print('tur', json.dumps(run))
            check(run['builds'] >= 1, 'vinduet byttes på turen (3,5 km)', run['builds'])
            check(run['maxSlice'] <= 8, 'bitene av vinduet under turen er korte (lengste, ms)', run['maxSlice'])
        # memory with the window (Finnsnes is in dtmtest; here what the window holds)
        R['minne'] = await pg.evaluate("""() => { const L = MAPD.L.dtm; let nb = 0, by = 0; for (const [k, a] of MAPD.blk) if (k % 64 === L.id){ nb++; by += a.byteLength; }
          const ps = [...MAPD.byBlock.values()].filter(p => p.kind === 'dtm' && p.buf); const w = G3._debug.dtmWin;
          return {dtmBlokker:nb, dtmMB:+(by / 1e6).toFixed(1), pakker:ps.length, pakkeMB:+(ps.reduce((s, p) => s + p.buf.byteLength, 0) / 1e6).toFixed(2), mapdMB:+(MAPD.bytes / 1e6).toFixed(1), texMB:w.mb, cpuMB:w.cpu, jsMB:performance.memory ? Math.round(performance.memory.usedJSHeapSize / 1048576) : null}; }""")
        print('minne', json.dumps(R['minne']))
        # Middle: no window
        await pg.evaluate("() => { G3._debug.QUAL.fix = false; S.settings.q3d = 'mid'; }"); await pg.wait_for_timeout(4000)
        R['middels_straks'] = await pg.evaluate("(() => ({...G3._debug.dtmWin, lvl:G3._debug.QUAL.lvl}))()")
        await pg.wait_for_timeout(32000)   # (the window is let go when Middle has held 30 s: on 'auto' it may come and go)
        R['middels'] = mid = await pg.evaluate("(() => ({...G3._debug.dtmWin, lvl:G3._debug.QUAL.lvl}))()")
        await pg.evaluate("() => { S.settings.q3d = 'auto'; G3._debug.QUAL.fix = true; }")
        R['gl2'] = await pg.evaluate("G3._debug.glErr()")
        await report(R, errs0 + errs, b)
        await b.close()
if __name__ == "__main__": asyncio.run(main())
