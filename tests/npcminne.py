"""The other boats' models leave the JS memory once the GPU has them (klynge:161ab007, 25.12.2026). The page that stops in the 3D view is
most often an iPhone, which ends a page that holds too much. A model of the local fleet (by type, livery and level) was built as plain
lists, sent to the GPU (view3d/20-trawl-seine.js npcKB) and then kept in NPCMOD (vessel3d.js) for as long as the page lived, though nothing
read it again: only the painted ones of other players were ever let go. Here boats of seven sizes in the four liveries lie round her, as
she meets them over a long trip, and are drawn at the near level.
This shows the memory being given back, not the crash on an iPhone, which cannot be run here.
Checks: the view has made the models and draws the boats with no GL error; no model is left in NPCMOD; the JS memory grew by less than
120 MB (283 before; some 60 now, the types' own models as read, GLBM, once a type and shared by its liveries); a model asked for again is built again, whole; no page errors. Prints OK or FEIL."""
import asyncio, json
from playwright.async_api import async_playwright
from _env import GAME3D_MIN, boot


def check(c, what, extra=''): print(('OK  ' if c else 'FEIL') + ' ' + what + (('  ' + json.dumps(extra, ensure_ascii=False)) if extra != '' else ''), flush=True)


# (length, beam) of the seven boats of the kit the local fleet is drawn as (vessel3d.js npcKit), each in the four liveries
STAND = """() => { const T = ['plastsjark', 'sjark', 'breisjark', 'hurtigsjark', 'sjarkny', 'kyst15', 'kyst21'], p = S.boat.pos, own = npcStates; window.__n = 0;
  const L = T.flatMap((t, i) => [0, 1, 2, 3].map(liv => { const V = VESSELS[t], a = (i * 4 + liv) / 28 * 2 * Math.PI, r = 0.04 + 0.02 * liv;
    return {id:'fm' + i + '.' + liv, name:'Prøve', type:'sjark', p:{x:p.x + r * Math.cos(a), y:p.y + r * Math.sin(a)}, hd:0, cog:0, v:0, st:'port', fleet:true, L:V.len, B:V.beam, liv}; }));
  window.__kits = new Set(L.map(n => npcKit(n.L, n.B))).size;
  npcStates = (H, only) => { const o = own(H, only); if (!only) for (const n of L) o.push({...n, p:{...n.p}}); return o; }; }"""
# (the value as it lies there: reading NPCMOD[k] builds a model let go of again)
STATE = """() => { let left = 0, mb = 0; for (const k in NPCMOD){ const m = Object.getOwnPropertyDescriptor(NPCMOD, k).value; if (!m) continue; left++; for (const q of [m.o, m.glass]) if (q) mb += (q.p.length + q.n.length + q.c.length) * 8 / 1048576; }
  return {laget:Object.keys(NPCMOD).length, ligger_igjen:left, MB_i_listene:Math.round(mb), paa_GPU:G3._debug.npcBufs.all, typer:window.__kits, glErr:G3._debug.glErr()}; }"""


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        pg = await (await b.new_context(viewport={'width': 430, 'height': 700}, has_touch=True)).new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        cdp = await pg.context.new_cdp_session(pg)

        async def heap():
            await cdp.send('HeapProfiler.collectGarbage'); await pg.wait_for_timeout(500); await cdp.send('HeapProfiler.collectGarbage')
            h = await cdp.send('Runtime.getHeapUsage'); return round((h['usedSize'] + h.get('backingStorageSize', 0)) / 1048576)
        await boot(pg, GAME3D_MIN)
        await pg.evaluate("() => modelsReady()")
        await pg.evaluate("() => { if (!G3.isActive()) G3.show(true); }")
        await pg.wait_for_function("G3.isActive() && document.getElementById('gl').width > 1", timeout=240000)
        await pg.wait_for_timeout(8000); h0 = await heap()
        await pg.evaluate(STAND)
        try: await pg.wait_for_function("Object.keys(NPCMOD).filter(k => /\\|1\\|[0-3]$/.test(k)).length >= 4 * __kits", timeout=240000)
        except Exception: pass
        await pg.wait_for_timeout(3000); h1 = await heap(); s = await pg.evaluate(STATE)
        check(s['typer'] >= 6 and s['laget'] >= 4 * s['typer'] and s['paa_GPU'] >= 4 * s['typer'] and s['glErr'] == 0, 'modellene til de andre båtene er laget og på grafikkbrikken, uten GL-feil', s)
        check(s['ligger_igjen'] == 0, 'ingen modell ligger igjen i JS-minnet når grafikkbrikken har den', {'ligger_igjen': s['ligger_igjen'], 'MB_i_listene': s['MB_i_listene']})
        check(h1 - h0 < 120, 'JS-minnet vokser med mindre enn 120 MB', {'før': h0, 'etter': h1})
        r = await pg.evaluate("() => { const m = npcModel('sjark', 1, 1), n = m && m.o.p.length; return [n > 3000, !!m && m === npcModel('sjark', 1, 1)]; }")
        check(r == [True, True], 'en modell som spørres etter igjen, bygges hel på nytt', r)
        check(errs == [], 'sidefeil', errs[:5])
        await b.close()

asyncio.run(main())
