"""The detail map from the terrain model (DTM D2, steg 186, 02.12.2026; the layer 'dtm', one pack a 10 km block): who fetches it. At the
start (Finnsnes), with the 3D level chosen by hand:
  Low and Middle   no 'dtm' pack is asked of the network (Jonas' choice B1: High and Ultra first)
  High             the packs within 6 km of the view come (view3d dtmStream), only those, and nothing
                   counts in MAPD.miss; the other packs are the same as with «#dtm0». The 3D window (D3, steg 187) is made from the
                   blocks under it, and they are unpacked. Then the boat goes to Gryllefjord (about 40 km):
                   Finnsnes' packs are let go (farther than 15 km) and Gryllefjord's come, so a trip does not gather them in memory
  High, «#dtm0»    nothing is asked for
It prints what each level fetched and holds (the packs by kind, MAPD.bytes, the JS memory), which docs/planer/dtm-detaljkart.md keeps.
Needs the whole coast with the layer (python3 tools/map/release.py, python3 tools/map/game.py, node build.mjs); a build without it says so."""
from _env import BASE, SEED, boot
import asyncio, json, re
from playwright.async_api import async_playwright

ok = lambda c: 'OK  ' if c else 'FEIL'
URL = BASE + 'index.html#ro0,bw0' + (',seed=' + SEED if SEED != '0' else '') + '#notut'

SEA = """async ([la, lo]) => { const c = P(la, lo); if (mapSimAt(c)) await mapNeed(c, MAPD.simR + 1);
  const sea = q => mapSimAt(q) && mapReadyAt(q, 0) ? !isLand(q) && coastDist(q) >= 0.3 : !isLandFar(q) && coastDistFar(q) >= 0.3;
  for (let r = 0; r <= 60; r++) for (let a = 0; a < Math.max(1, r * 6); a++){
  const t = a / Math.max(1, r * 6) * 2 * Math.PI, q = {x:c.x + Math.cos(t) * r * 0.1, y:c.y + Math.sin(t) * r * 0.1};
  if (sea(q)) return q; } return null; }"""
HOLD = """() => { const ps = [...MAPD.byBlock.values()].filter(p => p.kind === 'dtm' && p.buf); return {n:ps.length, mb:+(ps.reduce((s, p) => s + p.buf.byteLength, 0) / 1e6).toFixed(2), files:ps.map(p => p.file).sort()}; }"""

async def one(p, lvl, extra='', trip=False):
    b = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-gpu-compositing', '--enable-precise-memory-info'])
    pg = await b.new_page(viewport={'width': 1280, 'height': 800})
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    got = {}
    async def seen(r):
        m = re.search(r'/map/([a-z0-9]+)-[^/]*\.wasm$', r.url)
        if m and r.ok:
            try: n = len(await r.body())
            except Exception: n = 0
            k = got.setdefault(m.group(1), [0, 0]); k[0] += 1; k[1] += n
    pg.on('response', lambda r: asyncio.ensure_future(seen(r)))
    await pg.add_init_script("(() => { const iv = setInterval(() => { try { if (typeof S !== 'undefined' && S && S.settings){ S.settings.q3d = '%s'; } } catch (e){} }, 50); setTimeout(() => clearInterval(iv), 600000); })()" % lvl)
    await boot(pg, URL + extra)
    await pg.evaluate("(lvl) => { S.settings.q3d = lvl; if (!G3.isActive()) G3.show(true); }", lvl)
    await pg.wait_for_function("G3.isActive()", timeout=60000)
    try:
        await pg.wait_for_function("(() => { const D = G3._debug; return D.NEARM && !D.NEARM.stale; })()", timeout=240000)
    except Exception as e:
        print('   (venter fortsatt:', lvl, str(e)[:80], ')')
    await pg.wait_for_timeout(20000)   # dtmStream asks every 2 s; the packs are small
    if lvl == 'high' and 'dtm0' not in extra:   # the window (D3) is made a slice a frame, and SwiftShader draws few
        try: await pg.wait_for_function("(() => { const w = G3._debug.dtmWin; return !MAPD.L.dtm || (w.tex && !w.job); })()", timeout=240000, polling=1000)
        except Exception as e: print('   (vinduet kom ikke:', str(e)[:80], ')')
    r = await pg.evaluate("""() => { const L = MAPD.L.dtm; let nb = 0, by = 0; if (L) for (const [k, a] of MAPD.blk) if (k % 64 === L.id){ nb++; by += a.byteLength; }
      const v = G3._debug.bv, x = v.x / 1000, z = v.z / 1000;
      const want = L ? mapPacksIn('dtm', x - 6, z - 6, x + 6, z + 6).map(p => p.file).sort() : [];
      const have = [...MAPD.byBlock.values()].filter(p => p.kind === 'dtm' && p.buf).map(p => p.file).sort();
      return {lag:!!L, pakkerIManifest:MAPD.byBlock.size, hentet:have, onsket:want, dtmBlokker:nb, dtmMB:+(by / 1e6).toFixed(2), mapdMB:+(MAPD.bytes / 1e6).toFixed(1),
        jsMB:performance.memory ? Math.round(performance.memory.usedJSHeapSize / 1048576) : null, miss:MAPD.miss, sted:[+x.toFixed(2), +z.toFixed(2)], vindu:G3._debug.dtmWin}; }""")
    r['holdt'] = await pg.evaluate(HOLD)
    snap = {k: list(v) for k, v in got.items()}   # (the start's network, before the trip: the levels are compared on it)
    if trip and r['lag']:   # to Gryllefjord: Finnsnes' packs go, Gryllefjord's come
        q = await pg.evaluate(SEA, [69.365, 17.07])
        if q:
            await pg.evaluate("(q) => mapNeed(q, MAPD.simR)", q)
            await pg.evaluate("""(q) => { const b = S.boat; b.status = 'idle'; b.port = null; b.pos = {x:q.x, y:q.y}; S.plan = null; S.draft = []; b.v = 0; }""", q)
            await pg.wait_for_timeout(30000)
            t = await pg.evaluate(HOLD); v = await pg.evaluate("(() => { const v = G3._debug.bv; return [+(v.x / 1000).toFixed(2), +(v.z / 1000).toFixed(2)]; })()")
            want = await pg.evaluate("(v) => mapPacksIn('dtm', v[0] - 6, v[1] - 6, v[0] + 6, v[1] + 6).map(p => p.file).sort()", v)
            r['tur'] = {'sted': v, 'holdt': t, 'onsket': want}
    r['nett'] = {k: [v[0], round(v[1] / 1e6, 2)] for k, v in sorted(snap.items())}; r['nettMB'] = round(sum(v[1] for v in snap.values()) / 1e6, 2); r['feil'] = errs[:3]
    if r.get('tur'): r['tur']['nett'] = {k: [v[0] - snap.get(k, [0, 0])[0], round((v[1] - snap.get(k, [0, 0])[1]) / 1e6, 2)] for k, v in sorted(got.items()) if v != snap.get(k)}
    await b.close(); return r

async def main():
    async with async_playwright() as p:
        R = {}
        for name, lvl, extra in (('lav', 'low', ''), ('middels', 'mid', ''), ('hoy', 'high', ''), ('hoy_dtm0', 'high', '#dtm0')):
            R[name] = r = await one(p, lvl, extra, trip=name == 'hoy')
            print(name, json.dumps({k: (v if k != 'holdt' else {'n': v['n'], 'mb': v['mb']}) for k, v in r.items() if k not in ('hentet', 'onsket', 'tur', 'vindu')}, ensure_ascii=False), 'hentet', len(r['hentet']), 'ønsket', len(r['onsket']))
        if not R['hoy']['lag']: print('bygget har ikke laget dtm: bare tallene over (hele kysten med dtm: release.py, game.py, build)'); print('sidefeil:', sum((r['feil'] for r in R.values()), [])); return
        for name in ('lav', 'middels', 'hoy_dtm0'):
            r = R[name]; print(ok('dtm' not in r['nett'] and not r['hentet'] and r['dtmBlokker'] == 0 and not r['vindu']['tex']), name + ': ingen dtm-pakke hentet og intet vindu', r['nett'].get('dtm'), len(r['hentet']))
        r = R['hoy']
        print(ok('dtm' in r['nett'] and r['hentet'] and set(r['hentet']) <= set(r['onsket']) and len(r['hentet']) >= len(r['onsket']) - 1), 'hoy: pakkene innen 6 km kom, og bare de', r['nett'].get('dtm'), len(r['hentet']), 'av', len(r['onsket']))
        w = r['vindu']; wl = w.get('last') or {}
        print(ok(w['tex'] and wl.get('blocks') and r['dtmBlokker'] >= wl['blocks']), 'hoy: vinduet i 3D (D3) er laget av blokkene under det, og de er pakket ut', {'blokker i vinduet': wl.get('blocks'), 'utpakket': r['dtmBlokker'], 'MB': r['dtmMB']})
        print('hoy: vinduet ved starten', {'tekstur MB': w['mb'], 'CPU MB': w['cpu'], 'ms': wl.get('ms'), 'biter': wl.get('slices'), 'lengste': wl.get('maxSlice')})
        print('hoy: dtm-pakkene i minnet ved starten', r['holdt']['n'], 'pakker,', r['holdt']['mb'], 'MB')
        T = r.get('tur')
        if T:
            old = set(r['holdt']['files']); now = set(T['holdt']['files'])
            print(ok(not (old & now - set(T['onsket'])) and set(T['onsket']) <= now and T['holdt']['n'] <= len(T['onsket']) + 4), 'turen til Gryllefjord: Finnsnes-pakkene sluppet, Gryllefjords kom', 'før', sorted(old), 'nå', sorted(now), 'ønsket', T['onsket'], T['holdt']['mb'], 'MB', 'hentet på turen', T.get('nett'))
        else: print('FEIL turen til Gryllefjord ble ikke tatt (fant ikke sjø der)')
        print(ok(all(x['miss'] == 0 for x in R.values())), 'ingen blokk telt som MAPD.miss', [x['miss'] for x in R.values()])
        same = lambda a, c: {k: v for k, v in a['nett'].items() if k != 'dtm'} == {k: v for k, v in c['nett'].items() if k != 'dtm'}
        print(ok(same(R['hoy'], R['hoy_dtm0'])), 'hoy: de andre pakkene er de samme med og uten laget', {k: v for k, v in R['hoy']['nett'].items() if k != 'dtm'}, {k: v for k, v in R['hoy_dtm0']['nett'].items() if k != 'dtm'})
        print('minnet på Høy ved starten: med laget', R['hoy']['jsMB'], 'MB JS,', R['hoy']['mapdMB'], 'MB kartbuffer; uten', R['hoy_dtm0']['jsMB'], 'MB JS,', R['hoy_dtm0']['mapdMB'], 'MB kartbuffer')
        print('sidefeil:', sum((r['feil'] for r in R.values()), []))

asyncio.run(main())
