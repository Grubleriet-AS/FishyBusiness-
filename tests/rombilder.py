"""Steg 321 and 329 (docs/planer/bygg-2.md B1, B8): the naust and the pub as pictures round the player (ui/09a-rom.js).

  1  both rooms open with their pictures, all six faces, and nothing is dark afterwards; the naust changes picture when an upgrade is bought
  2  the pictures do not come (no network, a file that is gone): the older room is drawn as before, within seconds, with its labels and taps
  3  #romav keeps the older room
  4  the lowest 3D level gets the smaller pictures
  5  the room is shut and opened again without asking for the pictures a second time from the network
  8  every program in the two rooms has its inputs numbered by the page itself: a driver may number them another way (tilbakemelding #1802)
  7  the pub's depth comes late: the older room is shown after two seconds, and the pictures when it is there
  6  shut, it has given its pictures' memory back (counted from the calls to WebGL: under 8 MB left of 33 and more), and opened again they are there

Prints OK or FEIL per check. KYST_ROMBILDE=1 keeps the pictures."""
from _env import boot, GAME
import asyncio, json, os
from playwright.async_api import async_playwright


def check(ok, what, extra=''):
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + json.dumps(extra, ensure_ascii=False, default=str)[:500]) if extra != '' else ''), flush=True)


HOME = """(async () => { const F = portById('finnsnes'); await mapNeed(F.p, MAPD.simR); S.home = 'finnsnes'; S.naust = null; naustSite(); S.tut = 0; S.cash = 100000; S.plan = null; S.draft = []; dock('finnsnes', 'naust'); S.naustUp = {}; S.rec = {}; renderActs(); NAUST3D.open(); })()"""
PUB = """(() => { NAUST3D.close(); S.t = Math.round((Date.UTC(2027, 2, 3, 19) - EPOCH) / 6e4); const q = PORTS.find(x => x.mottak); S.boat.status = 'port'; S.boat.port = q.id; S.boat.pos = {...q.p}; renderActs(); doAct({dataset:{act:'pub'}, disabled:false}); })()"""
# how light the canvas is (0-255), read in the frame it is drawn: a room that failed is black
LIGHT = """s => new Promise(done => { const c = document.querySelector(s); let n = 0; const f = () => { const o = document.createElement('canvas'); o.width = 48; o.height = 32; const g = o.getContext('2d'); g.drawImage(c, 0, 0, 48, 32); const d = g.getImageData(0, 0, 48, 32).data; let a = 0; for (let i = 0; i < d.length; i += 4) a += d[i] + d[i + 1] + d[i + 2]; a /= d.length * 0.75; if (a > 1 || ++n > 40) return done(Math.round(a * 10) / 10); requestAnimationFrame(f); }; requestAnimationFrame(f); })"""


# the pictures each room's canvas holds in the GPU, in MB, counted from what the page asks WebGL for
MEM = """(() => { const G = WebGLRenderingContext.prototype, bT = G.bindTexture, tI = G.texImage2D, dT = G.deleteTexture, B = new Map(); window.__mb = s => { const c = document.querySelector(s); let n = 0; for (const [t, q] of B) if (q.c === c) n += q.n; return +(n / 1048576).toFixed(1); };
  const bA = G.bindAttribLocation, lP = G.linkProgram, N = new Map(); window.__unummerert = []; window.__lenket = 0; G.bindAttribLocation = function (p, i, n){ N.set(p, (N.get(p) || []).concat(n)); return bA.call(this, p, i, n); };
  G.linkProgram = function (p){ const r = this.canvas.closest && this.canvas.closest('#naust3, #pub3'); if (r){ window.__lenket++; const src = this.getAttachedShaders(p).map(s => this.getShaderSource(s)).find(s => /attribute/.test(s)) || ''; for (const m of src.matchAll(/attribute\\s+\\w+\\s+(\\w+)/g)) if (!(N.get(p) || []).includes(m[1])) window.__unummerert.push(r.id + ' ' + m[1]); } return lP.call(this, p); };
  G.bindTexture = function (a, t){ this.__t = t; return bT.call(this, a, t); }; G.deleteTexture = function (t){ B.delete(t); return dT.call(this, t); };
  G.texImage2D = function (...a){ const w = a.length > 6 ? a[3] : a[5].width, h = a.length > 6 ? a[4] : a[5].height; if (this.__t && a[1] === 0) B.set(this.__t, {c:this.canvas, n:w * h * 4}); return tI.apply(this, a); }; })()"""


async def page(br, flag='', stop=None):
    ctx = await br.new_context(viewport={'width': 1000, 'height': 640}, has_touch=True, service_workers='block'); pg = await ctx.new_page(); pg.errs = []; pg.asked = []
    pg.on('pageerror', lambda e: pg.errs.append(str(e))); pg.on('request', lambda q: pg.asked.append(q.url.split('/')[-1]) if '/data/rom-' in q.url else None)
    if stop:
        await pg.route('**/data/rom-*', stop)
    await pg.add_init_script(MEM); await boot(pg, GAME + flag); pg.set_default_timeout(90000); return pg


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-gpu-compositing'])
        pg = await page(br); await pg.evaluate(HOME); await pg.wait_for_function("NAUST3D.rom && NAUST3D.rom.a === 1")
        r = await pg.evaluate("NAUST3D.rom"); l = await pg.evaluate(LIGHT, '#naust3 canvas')
        check(len(r['navn']) == 6 and r['navn'][0] == 'naust-f-a00' and l > 8, 'naustet åpner med bildene, seks sider', {**r, 'lys': l})
        if os.environ.get('KYST_ROMBILDE'): await pg.screenshot(path='rom_naust.png')
        await pg.evaluate("S.naustUp = {tak:1, ovn:1, benk:1}"); await pg.wait_for_function("NAUST3D.rom.navn[0] === 'naust-f-c10' && !NAUST3D.rom.busy"); r = await pg.evaluate("NAUST3D.rom")
        check(r['a'] == 1 and 'naust-l-c1' in r['navn'], 'taket, ovnen og benken gir nye bilder uten at skjermen går i svart', r)
        n = len(pg.asked); m0 = await pg.evaluate("__mb('#naust3 canvas')"); await pg.evaluate("NAUST3D.close()"); await pg.wait_for_timeout(700); m1 = await pg.evaluate("__mb('#naust3 canvas')"); await pg.evaluate("NAUST3D.open()"); await pg.wait_for_function("NAUST3D.rom && NAUST3D.rom.a === 1")
        check(await pg.evaluate(LIGHT, '#naust3 canvas') > 8, 'naustet åpnes igjen med bildene', {'spurt etter': len(pg.asked) - n})
        m2 = await pg.evaluate("__mb('#naust3 canvas')"); check(m0 > 30 and m1 < 8 and m2 == m0 and len(pg.asked) == n, 'naustet slipper bildeminnet når det lukkes, og henter ingenting på nytt fra nettet (MB: åpent, lukket, åpnet igjen)', [m0, m1, m2, len(pg.asked) - n])
        await pg.evaluate(PUB); await pg.wait_for_function("PUB3.isOpen() && PUB3.rom && PUB3.rom.vist && PUB3.rom.vist !== 'modell' && PUB3.rom.a === 1"); r = await pg.evaluate("PUB3.rom"); l = await pg.evaluate(LIGHT, '#pub3 canvas')
        check(len(r['navn']) == 6 and r['navn'][0] == 'pub-f-bar' and r['dybde'] > 0 and r['hjul'] and l > 8, 'puben åpner med bildene, dybden og hjulet', {**r, 'lys': l})
        if os.environ.get('KYST_ROMBILDE'): await pg.screenshot(path='rom_pub.png')
        n = len(pg.asked); m0 = await pg.evaluate("__mb('#pub3 canvas')"); await pg.evaluate("PUB3.close()"); await pg.wait_for_timeout(700); m1 = await pg.evaluate("__mb('#pub3 canvas')"); await pg.evaluate("doAct({dataset:{act:'pub'}, disabled:false})")
        await pg.wait_for_function("PUB3.isOpen() && PUB3.rom && PUB3.rom.inne && PUB3.rom.a === 1"); m2 = await pg.evaluate("__mb('#pub3 canvas')"); l = await pg.evaluate(LIGHT, '#pub3 canvas')
        check(m0 > 30 and m1 < 10 and m2 == m0 and len(pg.asked) == n and l > 8, 'puben også', [m0, m1, m2, len(pg.asked) - n, l])
        # shut while the pictures are on their way: they are not put in the closed room's memory, and the next time they are all there
        await pg.evaluate("NAUST3D.close(); PUB3.close()"); await pg.evaluate("(() => { S.naustUp = {}; doAct({dataset:{act:'pub'}, disabled:false}); PUB3.close(); })()"); await pg.wait_for_timeout(3000); m1 = await pg.evaluate("__mb('#pub3 canvas')")
        await pg.evaluate("doAct({dataset:{act:'pub'}, disabled:false})"); await pg.wait_for_function("PUB3.isOpen() && PUB3.rom && PUB3.rom.inne && PUB3.rom.a === 1"); check(m1 < 10 and not await pg.evaluate("PUB3.rom.bad"), 'lukket midt i hentingen: ingenting blir liggende, og bildene er der neste gang', m1)
        u = await pg.evaluate("[window.__lenket, window.__unummerert]"); check(u[0] > 8 and not u[1], 'alle programmene i de to rommene nummererer det de leser selv', u)
        errs = pg.errs; await pg.context.close()
        # the pictures do not come
        async def cut(route): await route.abort()
        async def gone(route): await route.fulfill(status=404, body='nei')
        for nm, stop in (('uten nett', cut), ('når fila er borte', gone)):
            pg = await page(br, '', stop); await pg.evaluate(HOME); await pg.wait_for_function("NAUST3D.isOpen() && NAUST3D.anchors"); await pg.wait_for_timeout(6000); r = await pg.evaluate("NAUST3D.rom"); l = await pg.evaluate(LIGHT, '#naust3 canvas')
            await pg.evaluate("NAUST3D.openSpot('ovn')"); t = await pg.evaluate("document.querySelector('#naust3 .pb-panel').innerText")
            await pg.evaluate(PUB); await pg.wait_for_function("PUB3.isOpen()"); await pg.wait_for_timeout(6000); r2 = await pg.evaluate("PUB3.rom"); l2 = await pg.evaluate(LIGHT, '#pub3 canvas')
            check(len(pg.asked) > 0 and not r['inne'] and l > 8 and len(t) > 10 and (not r2 or not r2['inne']) and l2 > 8, nm + ': de enkle rommene vises og virker', {'naust': l, 'pub': l2, 'spurt': len(pg.asked)}); errs += pg.errs; await pg.context.close()
        # the pub's depth, a file of its own, is slow: the older room after two seconds, not the dark, and the pictures when it comes
        let = asyncio.Event()
        async def slow(route):
            if 'dybde' in route.request.url: await let.wait()
            await route.continue_()
        pg = await page(br, '', slow); await pg.evaluate(HOME); await pg.evaluate(PUB); await pg.wait_for_function("PUB3.isOpen() && PUB3.rom && PUB3.rom.inne"); await pg.wait_for_timeout(4000); r = await pg.evaluate("PUB3.rom"); l = await pg.evaluate(LIGHT, '#pub3 canvas')
        let.set(); await pg.wait_for_function("PUB3.rom.vist === 'bar' && PUB3.rom.a === 1"); l2 = await pg.evaluate(LIGHT, '#pub3 canvas')
        check(r['vist'] == 'modell' and not r['dybde'] and l > 8 and l2 > 8, 'dybden i puben er treg: det enkle rommet vises så lenge, og bildene når den kommer', {'vist': r['vist'], 'lys': [l, l2]}); errs += pg.errs; await pg.context.close()
        pg = await page(br, ',romav'); await pg.evaluate(HOME); await pg.wait_for_timeout(2500); await pg.evaluate(PUB); await pg.wait_for_timeout(2500)
        check(not pg.asked and await pg.evaluate("!NAUST3D.rom && !PUB3.rom"), '#romav: de enkle rommene, og ingen bilder hentes'); errs += pg.errs; await pg.context.close()
        print('sidefeil', errs); await br.close()


asyncio.run(main())
