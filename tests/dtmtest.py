"""The detail map from the terrain model (DTM D2, steg 186, 02.12.2026; the layer 'dtm', one pack a 10 km block): who fetches it. At the
start (Finnsnes), with the 3D level chosen by hand:
  Low and Middle   no 'dtm' pack is asked of the network (Jonas' choice B1: High and Ultra first)
  High             the packs within 6 km of the view come (view3d dtmStream), only those, none is unpacked yet (that is D3), and nothing
                   counts in MAPD.miss; the other packs are the same as with «#dtm0»
  High, «#dtm0»    nothing is asked for
It prints what each level fetched and holds (the packs by kind, MAPD.bytes, the JS memory), which docs/planer/dtm-detaljkart.md keeps.
Needs the whole coast with the layer (python3 tools/map/release.py, python3 tools/map/game.py, node build.mjs); a build without it says so."""
from _env import BASE, SEED, boot
import asyncio, json, re
from playwright.async_api import async_playwright

ok = lambda c: 'OK  ' if c else 'FEIL'
URL = BASE + 'index.html#ro0' + (',seed=' + SEED if SEED != '0' else '') + '#notut'

async def one(p, lvl, extra=''):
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
    r = await pg.evaluate("""() => { const L = MAPD.L.dtm; let nb = 0, by = 0; if (L) for (const [k, a] of MAPD.blk) if (k % 64 === L.id){ nb++; by += a.byteLength; }
      const v = G3._debug.bv, x = v.x / 1000, z = v.z / 1000;
      const want = L ? mapPacksIn('dtm', x - 6, z - 6, x + 6, z + 6).map(p => p.file).sort() : [];
      const have = [...MAPD.byBlock.values()].filter(p => p.kind === 'dtm' && p.buf).map(p => p.file).sort();
      return {lag:!!L, pakkerIManifest:MAPD.byBlock.size, hentet:have, onsket:want, dtmBlokker:nb, dtmMB:+(by / 1e6).toFixed(2), mapdMB:+(MAPD.bytes / 1e6).toFixed(1),
        jsMB:performance.memory ? Math.round(performance.memory.usedJSHeapSize / 1048576) : null, miss:MAPD.miss, sted:[+x.toFixed(2), +z.toFixed(2)]}; }""")
    r['nett'] = {k: [v[0], round(v[1] / 1e6, 2)] for k, v in sorted(got.items())}; r['nettMB'] = round(sum(v[1] for v in got.values()) / 1e6, 2); r['feil'] = errs[:3]
    await b.close(); return r

async def main():
    async with async_playwright() as p:
        R = {}
        for name, lvl, extra in (('lav', 'low', ''), ('middels', 'mid', ''), ('hoy', 'high', ''), ('hoy_dtm0', 'high', '#dtm0')):
            R[name] = r = await one(p, lvl, extra)
            print(name, json.dumps({k: v for k, v in r.items() if k not in ('hentet', 'onsket')}, ensure_ascii=False), 'hentet', len(r['hentet']), 'ønsket', len(r['onsket']))
        if not R['hoy']['lag']: print('bygget har ikke laget dtm: bare tallene over (hele kysten med dtm: release.py, game.py, build)'); print('sidefeil:', sum((r['feil'] for r in R.values()), [])); return
        for name in ('lav', 'middels', 'hoy_dtm0'):
            r = R[name]; print(ok('dtm' not in r['nett'] and not r['hentet'] and r['dtmBlokker'] == 0), name + ': ingen dtm-pakke hentet', r['nett'].get('dtm'), len(r['hentet']))
        r = R['hoy']
        print(ok('dtm' in r['nett'] and r['hentet'] and set(r['hentet']) <= set(r['onsket']) and len(r['hentet']) >= len(r['onsket']) - 1), 'hoy: pakkene innen 6 km kom, og bare de', r['nett'].get('dtm'), len(r['hentet']), 'av', len(r['onsket']))
        print(ok(r['dtmBlokker'] == 0), 'hoy: ingen dtm-blokk pakket ut ennå (det gjør D3)', r['dtmBlokker'])
        print(ok(all(x['miss'] == 0 for x in R.values())), 'ingen blokk telt som MAPD.miss', [x['miss'] for x in R.values()])
        same = lambda a, c: {k: v for k, v in a['nett'].items() if k != 'dtm'} == {k: v for k, v in c['nett'].items() if k != 'dtm'}
        print(ok(same(R['hoy'], R['hoy_dtm0'])), 'hoy: de andre pakkene er de samme med og uten laget', {k: v for k, v in R['hoy']['nett'].items() if k != 'dtm'}, {k: v for k, v in R['hoy_dtm0']['nett'].items() if k != 'dtm'})
        print('minnet på Høy ved starten: med laget', R['hoy']['jsMB'], 'MB JS,', R['hoy']['mapdMB'], 'MB kartbuffer; uten', R['hoy_dtm0']['jsMB'], 'MB JS,', R['hoy_dtm0']['mapdMB'], 'MB kartbuffer')
        print('sidefeil:', sum((r['feil'] for r in R.values()), []))

asyncio.run(main())
