"""3D for the whole coast (phase K8 of the coast plan, view3d.js): the boat is moved to Kirkenes, Honningsvåg, Reine, Bergen, Hvaler
and Senja, and from H1b R2 of the ocean step to Bjørnøya, North Iceland, the Central Bank and the Pechora Sea (the open sea: no far
heights there, only the sea), and from R3 Longyearbyen and Jan Mayen, which have the coast's tiles with detail, and at each the far terrain's window follows it, the far heights' pack (200 m) comes, the mountains stand where they
should, there is no GL error and no page error, and a picture is taken (tests/out/tp_<place>.png). The frame rate is printed, but
SwiftShader's says nothing about a tablet. Then the quality: 'low' shortens the near terrain and draws fewer pixels (auto's own rules:
autoqtest.py, 16.12.2026).
First, on a page of its own (25.12.2026): the open boat off Lista, Frøya and Hammerfest while the place's map has not come (its pack is held
back, as on a slow net). The frame goes on with no page error; before, the wildlife (19-wildlife-npc.js wildSpawn) and the console's
plotter and sounder (13-instruments.js paintPlotter) read a depth that was not in, and each time a frame was lost, on the open boat
twice a second. When the pack comes, the animals do too. KYST_TP=kartborte runs that alone. Prints OK or FEIL per check."""
from _env import GAME, boot
import asyncio, json, os
from playwright.async_api import async_playwright


def check(ok, what, extra=''):
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + str(extra)) if extra else ''))


# the places: lat, lon near the harbour, and how high the ground within the far terrain's window must reach (m; the far heights are
# 200 m cells, so the tops come out lower than on the map)
PLACES = [('kirkenes', 69.727, 30.06, 200), ('honningsvag', 70.975, 25.985, 250), ('reine', 67.93, 13.095, 600),
          ('bergen', 60.40, 5.29, 450), ('hvaler', 59.03, 11.0, 40), ('senja', 69.36, 17.40, 600),
          ('bjornoya', 74.42, 18.85, 200), ('longyearbyen', 78.24, 15.50, 400), ('janmayen', 70.94, -8.75, 300), ('nordisland', 66.15, -17.45, 300), ('sentralbanken', 76.0, 35.0, None), ('petsjora', 69.5, 52.0, None)]
# KYST_TP=bjornoya,petsjora: only those places
if os.environ.get('KYST_TP'): PLACES = [q for q in PLACES if q[0] in os.environ['KYST_TP'].split(',')]
# a sea point near (lat, lon): the nearest 100 m cell that is sea at least 300 m from the land, by the tiles' fine coast where a tile
# has detail (its packs fetched first: from H1b R3 Svalbard and Jan Mayen have tiles, and the core's 1 km land misses their shore),
# else by the national core
SEA = """async ([la, lo]) => { const c = P(la, lo); if (mapSimAt(c)) await mapNeed(c, MAPD.simR + 1);
  const sea = q => mapSimAt(q) && mapReadyAt(q, 0) ? !isLand(q) && coastDist(q) >= 0.3 : !isLandFar(q) && coastDistFar(q) >= 0.3;
  for (let r = 0; r <= 60; r++) for (let a = 0; a < Math.max(1, r * 6); a++){
  const t = a / Math.max(1, r * 6) * 2 * Math.PI, q = {x:c.x + Math.cos(t) * r * 0.1, y:c.y + Math.sin(t) * r * 0.1};
  if (sea(q)) return q; } return null; }"""


# the page's clock can be put forward (__off, ms): an animal comes up only every 16-44 s, and the sea is calm enough for them
CLOCK = "() => { const r = performance.now.bind(performance); window.__off = 0; performance.now = () => r() + window.__off; hsAt = () => 0.3; }"


async def kartborte(b):
    pg = await b.new_page(viewport={'width': 430, 'height': 700}); errs = []
    # (the readers of the map in each error's stack, the innermost first: what asked for a depth that was not in)
    pg.on('pageerror', lambda e: errs.append(str(e)[:70] + ' @ ' + ' < '.join(q.strip().split(' ')[1] for q in (e.stack or '').split('\n')[1:9] if q.count(' ') > 1)))
    await boot(pg, GAME + ',trees0,vind0,shore0,rocks0,marina0,near0'); await pg.evaluate("() => modelsReady()")
    await pg.evaluate("() => { S.boat.type = 'skiff'; curVessel().type = 'skiff'; G3.vesselChanged(); if (!G3.isActive()) G3.show(true); }")
    await pg.wait_for_function("G3._debug.fps > 0", timeout=120000)
    held = []

    async def hold(route): held.append(route)
    await pg.route('**/map/sim-*', hold); await pg.evaluate(CLOCK)

    async def on(n):   # n times a minute on, a few frames each; the animals seen
        seen = []
        for _ in range(n):
            await pg.evaluate("() => { __off += 50000; }"); await pg.wait_for_timeout(1500); seen += await pg.evaluate("G3._debug.wild")
        return seen
    for name, la, lo in (('Lista', 58.02, 6.62), ('Frøya', 63.75, 8.25), ('Hammerfest', 70.72, 23.55)):
        errs.clear(); away = await pg.evaluate("([la, lo]) => { const q = P(la, lo), b = S.boat; b.status = 'idle'; b.port = null; b.pos = {x:q.x, y:q.y}; S.plan = null; b.v = 0; return mapSimAt(q) && !mapReadyAt(q, 0); }", [la, lo])
        seen = await on(4); still = await pg.evaluate("() => !mapReadyAt(S.boat.pos, 0)")
        check(away and still and not errs and not seen, name + ': kartet er ikke kommet, og 3D-bildet går videre uten sidefeil (og uten dyr)', (len(errs), list(dict.fromkeys(errs))[:4]) if errs else (away, still, seen))
        while held: await held.pop().continue_()
        await pg.wait_for_function("() => mapReadyAt(S.boat.pos, 0.6)", timeout=60000); errs.clear(); seen = await on(6)
        check(seen and not errs, name + ': når kartet er inne, kommer dyrene, uten sidefeil', errs[:2] or seen)
    await pg.close()


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-gpu-compositing'])
        if not os.environ.get('KYST_TP') or 'kartborte' in os.environ['KYST_TP']: await kartborte(b)
        if not PLACES: await b.close(); return
        pg = await b.new_page(viewport={'width': 1100, 'height': 700})
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg)
        # a June forenoon, so the pictures have daylight (the sun is still Senja's until phase K10)
        await pg.evaluate("() => { S.cash = 1e6; S.t = Math.round((Date.UTC(2027, 5, 15, 9) - EPOCH) / 6e4); if (!G3.isActive()) G3.show(true); }")
        await pg.wait_for_function("G3.isActive()", timeout=60000)
        R = {}
        for name, la, lo, hmin in PLACES:
            # (a place the build has no far pack for cannot get its heights: Bjørnøya and Svalbard are in the far packs only with the
            # whole coast and the islands in the build, H1b R3; with Senja alone they were red on «hmax 3» and the run went past its
            # time, Ø2 05.11.2026. Said, not passed: the regression is run with the whole coast)
            if hmin is not None and not await pg.evaluate("([la, lo]) => { const c = P(la, lo); return mapPacksIn('far', c.x, c.y, c.x, c.y).length > 0; }", [la, lo]):
                print('HOPP ' + name + ': bygget har ingen fjernpakke her (trenger hele kysten med øyene: release.py, game.py)'); continue
            q = await pg.evaluate(SEA, [la, lo])
            if not q:
                check(False, name + ': fant sjø nær stedet'); continue
            # the tiles' detail round the place first, as the barrier loads it before a boat gets there (a jump skips that)
            await pg.evaluate("(q) => mapNeed(q, MAPD.simR)", q)
            await pg.evaluate("""(q) => { const b = S.boat; b.status = 'idle'; b.port = null; b.pos = {x:q.x, y:q.y}; S.plan = null; S.draft = []; b.v = 0; }""", q)
            # the window moves and the far pack comes: wait for the far terrain round the boat to be built from it
            try:
                await pg.wait_for_function("""([q, open]) => { const T = G3._debug.TERR; return T && !T.stale && Math.abs(T.cx - q.x * 1000) <= 10000 && Math.abs(T.cz - q.y * 1000) <= 10000 && (open || mapFarIn(q)); }""", arg=[q, hmin is None], timeout=240000)   # (at 0.3 frames a second in SwiftShader the far mesh is built in slices over minutes: 90 s ran out at Kirkenes, Bergen and Hvaler, Ø2 05.11.2026)
            except Exception as e:
                print('     (venter fortsatt:', name, str(e)[:80], ')')
            await pg.wait_for_timeout(2500)
            r = await pg.evaluate("""(q) => { const T = G3._debug.TERR, M = G3._debug.MIDM; let hmax = -1e9; for (const v of T.h) hmax = Math.max(hmax, v);
              let mmax = -1e9; if (M) for (const v of M.h) mmax = Math.max(mmax, v);
              return {stale:!!T.stale, far:mapFarIn(q), view:mapViewIn(q), hmax:Math.round(hmax), mid:Math.round(mmax), win:[Math.round(T.cx / 1000), Math.round(T.cz / 1000)], boat:[+q.x.toFixed(1), +q.y.toFixed(1)], gl:G3._debug.glErr(), fps:+G3._debug.fps.toFixed(1), mb:+(MAPD.bytes / 1e6).toFixed(1), land:isLand(q)}; }""", q)
            await pg.screenshot(path='tp_' + name + '.png')
            # the picture is not one colour: the spread of the grey levels
            spread = await pg.evaluate("""() => new Promise(res => { const c = document.getElementById('gl'), w = 64, h = 40, o = document.createElement('canvas'); o.width = w; o.height = h; requestAnimationFrame(() => { const x = o.getContext('2d'); x.drawImage(c, 0, 0, w, h); const d = x.getImageData(0, 0, w, h).data; let s = 0, s2 = 0, n = 0; for (let i = 0; i < d.length; i += 4){ const g = (d[i] + d[i + 1] + d[i + 2]) / 3; s += g; s2 += g * g; n++; } res(Math.sqrt(s2 / n - (s / n) ** 2)); }); })""")
            r['spread'] = round(spread, 1); R[name] = r
            print('  ', name.ljust(12), json.dumps(r))
            if hmin is None:   # the open sea: no land near, no far pack, the sea in the view
                check(not r['land'] and r['gl'] == 0 and r['hmax'] <= 0 and r['spread'] > 4, name + ': åpent hav, ingen GL-feil, og bildet har innhold', r['hmax'])
            else:
                check(r['far'] and not r['land'] and r['gl'] == 0 and r['hmax'] >= hmin and r['spread'] > 4, name + ': fjernhøydene er inne, fjellene når %d m eller mer, ingen GL-feil, og bildet har innhold' % hmin, r['hmax'])
        check(all(abs(v['win'][0] - v['boat'][0]) <= 10 and abs(v['win'][1] - v['boat'][1]) <= 10 for v in R.values()), 'fjernterrenget følger båten (vinduet innen 10 km)')
        check(max(v['mb'] for v in R.values()) <= 97, 'minnet til kartblokkene holder seg innenfor budsjettet (96 MB, det eldste går ut) etter tolv steder', max(v['mb'] for v in R.values()))
        print('bilder/s i SwiftShader (sier lite om et nettbrett):', {k: v['fps'] for k, v in R.items()})
        # quality: low draws fewer pixels and a shorter near terrain
        q0 = await pg.evaluate("(() => ({w:document.getElementById('gl').width, near:G3._debug.NEARM && G3._debug.NEARM.sx}))()")
        await pg.evaluate("() => { G3._debug.QUAL.fix = false; G3.quality('low'); }"); await pg.wait_for_timeout(2500)
        q1 = await pg.evaluate("(() => ({w:document.getElementById('gl').width, near:G3._debug.NEARM && G3._debug.NEARM.sx, lvl:G3.quality().lvl}))()")
        check(q1['lvl'] == 0 and q1['near'] < q0['near'] and q1['w'] <= q0['w'], 'Lav: kortere nærterreng og ikke flere piksler', (q0, q1))
        # the setting on the phone: Auto, Lav, Middels, Høy, Ultra
        await pg.evaluate("(PHONE.open('innst'), PHONE.dact('innst', 'sub', {s:'grafikk'}), PHONE.render())"); nb = await pg.evaluate("document.querySelectorAll('#phView [data-pa=q3d]').length"); await pg.evaluate("PHONE.show(false)")
        check(nb == 5, 'Innstillinger på telefonen har grafikkvalget (Auto, Lav, Middels, Høy, Ultra)', nb)
        check(not errs, 'ingen sidefeil', errs[:3])
        await b.close()

asyncio.run(main())
