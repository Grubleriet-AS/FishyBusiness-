"""The hulls' lists and the shore texture's canvas leave the memory when they have been used (klynge:161ab007, 02.01.2027). vesselModel
(vessel3d.js) kept the near model of every boat type the page met, some 5 MB each, though what is measured on it (the deck, the strips for
the names, the waterline) is measured once and kept by itself; and buildLandMask (view3d/17-draw.js) kept the canvas it draws the shore
on, 2048 x 2048 (16 MB; 4096 x 4096, 64 MB, at the highest quality), after the GPU had its copy. This shows the memory being given back,
not the crash, which has not been reproduced.
Checks: the shore's canvas is 0 x 0 once the texture is up, and again after the boat has moved and it was drawn anew; after a collection no
type's near model is held; a model asked for again is, number for number, the
one the file gives, and the places on her (geo) are the same object; no GL error, no page error. Prints OK or FEIL.
The JS memory before and after every type is met is printed (MÅLT), not checked. Needs 3D: run it by itself, or with run.py smoke --3d."""
import asyncio, json
from playwright.async_api import async_playwright
from _env import GAME3D_MIN, boot


def check(c, what, extra=''): print(('OK  ' if c else 'FEIL') + ' ' + what + (('  ' + json.dumps(extra, ensure_ascii=False)) if extra != '' else ''), flush=True)


# every canvas the page makes that has been as big as the shore's (its width set to 2048 or more), before the page runs
HOOK = """(() => { const D = Object.getOwnPropertyDescriptor(HTMLCanvasElement.prototype, 'width'), big = window.__big = [];
  Object.defineProperty(HTMLCanvasElement.prototype, 'width', {...D, set(v){ if (v >= 2048 && !this.isConnected){ window.__laget = (window.__laget || 0) + 1; if (!big.includes(this)) big.push(this); } D.set.call(this, v); }}); })()"""
SHORE = "() => ({tegnet:window.__laget || 0, holdt:__big.filter(c => c.width * c.height > 0).map(c => [c.width, c.height])})"
# every type met as the game does (the model, the deck, the strips), her near model remembered weakly only
MEET = """() => { window.__ref = {}; window.__geo = {}; for (const t of Object.keys(SPEC3D)){ if (!VESSELS[t] || !glbHas(t)) continue; const m = vesselModel(t); if (!m || !m.glb) continue;
  deckMap(t); nameStrips(t); __ref[t] = new WeakRef(m.o); __geo[t] = m.geo; } return Object.keys(__ref).length; }"""
HELD = "() => Object.keys(__ref).filter(t => __ref[t].deref())"
SAME = """() => { const bad = []; for (const t of Object.keys(__ref)){ const m = vesselModel(t), b = buildVesselModel(t, 1); if (m.geo !== __geo[t]) bad.push(t + ' geo');
  for (const k of ['o', 'glass']) for (const x of 'pnc'){ const A = m[k][x], B = b[k][x]; if (A.length !== B.length || (k === 'o' && !A.length) || A.some((v, i) => v !== B[i])) bad.push(t + ' ' + k + '.' + x); } } return bad; }"""


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        pg = await (await b.new_context(viewport={'width': 430, 'height': 700}, has_touch=True)).new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e))); await pg.add_init_script(HOOK)
        cdp = await pg.context.new_cdp_session(pg)

        async def heap():
            for _ in range(3): await cdp.send('HeapProfiler.collectGarbage'); await pg.wait_for_timeout(300)
            h = await cdp.send('Runtime.getHeapUsage'); return round((h['usedSize'] + h.get('backingStorageSize', 0)) / 1048576)

        async def shore(what, low):
            try: await pg.wait_for_function("(n) => (window.__laget || 0) >= n && __big.every(c => c.width * c.height === 0)", arg=low, timeout=60000)
            except Exception: pass
            s = await pg.evaluate(SHORE); check(s['tegnet'] >= low and s['holdt'] == [], what, s); return s['tegnet']
        await boot(pg, GAME3D_MIN); await pg.evaluate("() => modelsReady()")
        await pg.evaluate("() => { if (!G3.isActive()) G3.show(true); }")
        await pg.wait_for_function("G3.isActive() && document.getElementById('gl').width > 1", timeout=240000); await pg.wait_for_timeout(6000)
        n = await shore('strandbildets lerret er sluppet når grafikkbrikken har det', 1)
        await pg.evaluate("() => { const f = FLEET.map(f => ({x:f.hp[0], y:f.hp[1]})).find(q => dist(q, S.boat.pos) > 10), b = S.boat; b.status = 'idle'; b.port = null; b.pos = f; S.plan = null; S.draft = []; b.v = 0; }")
        await pg.wait_for_timeout(6000); await shore('båten flyttet: tegnet på nytt og sluppet igjen', n + 1)
        # every boat's file fetched first, as on a tour where they are all met
        await pg.evaluate("() => { for (const t of Object.keys(SPEC3D)) if (VESSELS[t] && glbWaits(t)) glbAsk(t); }")
        try: await pg.wait_for_function("Object.keys(SPEC3D).filter(t => VESSELS[t]).every(t => !glbWaits(t))", timeout=120000)
        except Exception: pass
        await pg.evaluate("() => G3.show(false)"); h0 = await heap(); n = await pg.evaluate(MEET); await pg.wait_for_timeout(500); h1 = await heap(); q = await pg.evaluate(HELD)
        check(n >= 20 and q == [], 'ingen båttypes liste ligger igjen i minnet etter at den er målt', {'typer': n, 'ligger_igjen': len(q)})
        print('MÅLT', json.dumps({'JS_MB_før': h0, 'JS_MB_med_alle_typene': h1, 'vekst': h1 - h0}), flush=True)
        r = await pg.evaluate(SAME); check(r == [], 'en modell som spørres etter igjen, er tall for tall den fila gir, og plassene om bord er de samme', r[:8])
        await pg.evaluate("() => G3.show(true)"); await pg.wait_for_timeout(5000)
        check(await pg.evaluate("G3.isActive() && G3._debug.glErr() === 0"), '3D-bildet går etterpå, uten GL-feil')
        check(errs == [], 'sidefeil', errs[:5])
        await b.close()

asyncio.run(main())
