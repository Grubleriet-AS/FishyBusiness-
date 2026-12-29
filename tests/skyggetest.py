"""Steg 322 (docs/planer/bygg-2.md L1): the shadows of the near things (view3d/17j-skygger.js).

  1  they come after the start, on every lit program, without an error from the page or from WebGL, and the picture gets darker where the
     boat shades herself and the quay
  2  grey weather gives the soft shade straight down, sun the sharp one
  3  a driver that refuses the shadow programs (#skyggebad) shows the picture as with the shadows off (#skygge0), and it is reported once
  4  the device's own trial: a device that gets clearly slower is told no, one that stays fast yes
  5  the time a frame takes with and without is printed

Prints OK or FEIL per check. KYST_SKYGGEBILDE=1 keeps the pictures."""
from _env import boot, GAME3D_MIN
import asyncio, json, os
from playwright.async_api import async_playwright


def check(ok, what, extra=''):
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + json.dumps(extra, ensure_ascii=False, default=str)[:600]) if extra != '' else ''), flush=True)


PIC = """() => new Promise(done => { const c = document.getElementById('gl'); requestAnimationFrame(() => requestAnimationFrame(() => {
  const o = document.createElement('canvas'); o.width = 160; o.height = 100; const g = o.getContext('2d', {willReadFrequently:true}); g.drawImage(c, 0, 0, 160, 100); done(Array.from(g.getImageData(0, 0, 160, 100).data)); })); })"""
FR = """async n => { const P = [], L = () => new Promise(r => requestAnimationFrame(() => r())); await L(); let t = performance.now(); for (let i = 0; i < n; i++){ await L(); const u = performance.now(); P.push(u - t); t = u; } P.sort((a, b) => a - b); return Math.round(P[n >> 1]); }"""
# the boat at the quay at Husøy, held still (the clock, the sea and the people as they are), the eye from the sea side
ERR = "window.__err = []; { const i = setInterval(() => { if (typeof cloudErr !== 'function') return; clearInterval(i); cloudErr = (...a) => window.__err.push(a.join(' | ')); }, 5); }"   # (before the view's first second: a refused program is reported early)
SET = """(async () => { cloudAt = () => window.__cl || 0; window.__cl = 0.1;
  const q = portById('husoy'); await mapNeed(q.p, 3); S.boat.port = q.id; S.boat.status = 'port'; S.boat.pos = {x:q.p.x, y:q.p.y}; S.t = Math.round((Date.UTC(2027, 5, 12, 11) - EPOCH) / 6e4); document.body.classList.add('shot'); })()"""


def lum(a): return [a[i] * 0.3 + a[i + 1] * 0.59 + a[i + 2] * 0.11 for i in range(0, len(a), 4)]
def share(a, b, by=14): A, B = lum(a), lum(b); return sum(1 for x, y in zip(A, B) if y - x > by) / len(A)   # the share of the picture that is darker in a than in b
def diff(a, b): return sum(abs(x - y) for x, y in zip(lum(a), lum(b))) / (len(a) / 4)


async def page(br, flag, errs):
    pg = await br.new_page(viewport={'width': 960, 'height': 600}); pg.on('pageerror', lambda e: errs.append(str(e)))
    await pg.add_init_script(ERR); await boot(pg, GAME3D_MIN + flag); pg.set_default_timeout(240000); await pg.wait_for_function("G3.isActive()"); await pg.evaluate(SET)
    await pg.evaluate("(() => { const st = document.createElement('style'); st.textContent = 'body *{visibility:hidden!important} #gl{visibility:visible!important}'; document.head.appendChild(st); const c = G3._debug.cam; c.helm = false; c.yaw = 2.2; c.pitch = 0.4; c.dist = 24; })()")
    return pg


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']); errs = []
        pg = await page(br, ',skygge1', errs)
        await pg.wait_for_function("() => { const s = SKYGGE.stand(); return s.on && s.q === 0 && s.k > 0.98 && BYGGFLATE.stand().k === 1; }"); await pg.wait_for_timeout(4000)
        st = await pg.evaluate("SKYGGE.stand()"); gle = await pg.evaluate("document.getElementById('gl').getContext('webgl2').getError()")
        check(st['up'] >= 6 and st['no'] == 0 and st['mode'] == 1 and st['still'][0] > 0 and st['move'][0] > 0 and gle == 0, 'skyggene kommer etter starten på alle lysprogrammene, uten feil fra WebGL', {k: st[k] for k in ('up', 'no', 'mode', 'still', 'move', 'names')})
        async def pic(g, nm):
            a = await g.evaluate(PIC)
            if os.environ.get('KYST_SKYGGEBILDE'): await g.screenshot(path='skygge_%s.png' % nm)
            return a
        A = await pic(pg, 'sol'); t1 = await pg.evaluate(FR, 15)
        await pg.evaluate("SKYGGE.stand({off:true})"); await pg.wait_for_timeout(3500); B = await pic(pg, 'uten'); B2 = await pic(pg, 'uten2'); t0 = await pg.evaluate(FR, 15)
        noise = share(B2, B)
        check(share(A, B) > 0.03 + 2 * noise and share(B, A) < 0.02 + 2 * noise, 'bildet er mørkere der noe skygger, og ingen steder lysere', {'mørkere': round(share(A, B), 3), 'lysere': round(share(B, A), 3), 'to like': round(noise, 3)})
        print('     tiden for et bilde: %d ms med skyggene, %d ms uten (SwiftShader, 960x600)' % (t1, t0))
        await pg.evaluate("window.__cl = 0.98; SKYGGE.stand({off:false})"); await pg.wait_for_function("() => { const s = SKYGGE.stand(); return s.on && s.mode === 2 && s.k > 0.98; }"); await pg.wait_for_timeout(1500); C = await pic(pg, 'graa')
        await pg.evaluate("SKYGGE.stand({off:true})"); await pg.wait_for_timeout(3500); D = await pic(pg, 'graauten')
        check(0.004 < share(C, D, 8) and share(D, C, 8) < 0.02 + 2 * noise, 'gråvær gir myk skygge rett ned', {'mørkere': round(share(C, D, 8), 3), 'lysere': round(share(D, C, 8), 3)})
        v = await pg.evaluate("[SKYGGE.verdict(16.7, 16.8), SKYGGE.verdict(20, 21), SKYGGE.verdict(30, 32), SKYGGE.verdict(30, 40), SKYGGE.verdict(17, 21), SKYGGE.verdict(18, 33)]")
        check(v == ['ok', 'ok', 'ok', 'av', 'ok', 'av'], 'enhetens egen prøve sier nei bare når bildet blir klart tregere', v)
        # the sun gone at once and no moon (a jump in time, the end of a bright night): the shadow fades out with no light to take its way from (29.12.2026: every frame of it failed)
        await pg.evaluate("window.__cl = 0; SKYGGE.stand({off:false})"); await pg.wait_for_function("() => { const s = SKYGGE.stand(); return s.mode === 1 && s.k > 0.98; }"); n0 = len(errs)
        await pg.evaluate("S.t = Math.round((Date.UTC(2027, 11, 27, 23) - EPOCH) / 6e4)"); await pg.wait_for_function("() => SKYGGE.stand().mode !== 1"); await pg.wait_for_timeout(2500)
        check(len(errs) == n0, 'når lyset forsvinner, tones skyggen ut uten feil', errs[n0:n0 + 1])
        check(not (er := await pg.evaluate("window.__err.filter(q => !q.startsWith('Heng'))")), 'ingen feil er meldt', er); await pg.close()
        bad = await page(br, ',skygge1,skyggebad', errs)
        await bad.wait_for_function("() => { const s = SKYGGE.stand(); return s.no > 1 && s.q === 0; }"); await bad.wait_for_function("BYGGFLATE.stand().k === 1"); await bad.wait_for_timeout(3000)
        st = await bad.evaluate("SKYGGE.stand()"); rep = await bad.evaluate("window.__err.length ? window.__err.filter(q => q.includes('skygge')).length : 0")
        check(st['up'] == 0 and st['no'] == 2 and rep == 1, 'en enhet som nekter skyggene, beholder de gamle programmene, og det meldes én gang', {'up': st['up'], 'no': st['no'], 'meldt': rep, 'why': st['why'][:80]})
        E0 = await pic(bad, 'nektet0'); await bad.wait_for_timeout(3500); E = await pic(bad, 'nektet'); n2 = max(share(E0, E), share(E, E0))   # (what the time alone changes on this page: the people, the clouds' shadows)
        await bad.evaluate("SKYGGE.stand({off:true})"); await bad.wait_for_timeout(3500); G = await pic(bad, 'nektetuten')   # (the same page: the people stand elsewhere in another)
        check(n2 < 0.04 and max(share(E, G), share(G, E)) < 0.01 + 2 * max(noise, n2), 'og bildet er som uten skyggene', {'to like': round(n2, 3), 'mørkere': round(share(E, G), 3), 'lysere': round(share(G, E), 3)})
        print('sidefeil', errs); await br.close()


asyncio.run(main())
