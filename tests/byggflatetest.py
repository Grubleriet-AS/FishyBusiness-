"""Steg 320 (docs/planer/bygg-2.md B0): the buildings' surfaces and their near models (view3d/07b-byggflater.js, 07-harbour-unit.js).

  1  the near models are not in what the start waits for: at the start only bygg (the simple versions, the anchors), and the naust's own
     near model when the boat lies there; a plant's near model comes when the boat is by it
  2  the surfaces are drawn (their own program) and seen: the picture with them differs from the one without on the building
  3  a driver that refuses the shader (FLATE.bad: a shader that cannot compile) gives the buildings as before, picture for picture as with
     the surfaces switched off, and it is reported once
  4  the time of drawing the near model is measured with and without

KYST_FLATEBILDE=1 keeps the pictures. Prints OK or FEIL per check."""
from _env import boot, GAME3D_MIN
import asyncio, json, os
from playwright.async_api import async_playwright


def check(ok, what, extra=''):
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + json.dumps(extra, ensure_ascii=False, default=str)[:500]) if extra != '' else ''), flush=True)


# the eye held in front of a building (the model's own frame: z out to sea), the clock, the sea and the people still, so two pictures differ
# only by what is tested
EYE = """([k, eye, look]) => { const D = G3._debug, s = k === 'naust' ? D.sitesNow().find(q => q.k === k) : UNITA.find(q => q.id === k), n = [-s.u[1], s.u[0]], lift = s.lift || 0;
  const W = p => [s.o[0] + s.u[0] * p[0] + n[0] * p[2], p[1] + lift, s.o[1] + s.u[1] * p[0] + n[1] * p[2]], L = W(look), E = W(eye), dx = L[0] - E[0], dy = E[1] - L[1], dz = L[2] - E[2], d = Math.hypot(dx, dy, dz);
  D.flkLook(L, d, Math.asin(dy / d), Math.atan2(dx, -dz)); }"""
# the picture of the middle of the building, small, as numbers (drawn by the game itself: preserveDrawingBuffer is off, so in a frame)
PIC = """([x, y, w, h]) => new Promise(done => { const c = document.getElementById('gl'); requestAnimationFrame(() => requestAnimationFrame(() => {
  const k = c.width / innerWidth, o = document.createElement('canvas'); o.width = w; o.height = h; const g = o.getContext('2d', {willReadFrequently:true}); g.drawImage(c, x * k, y * k, w * k, h * k, 0, 0, w, h); done(Array.from(g.getImageData(0, 0, w, h).data)); })); })"""


def diff(a, b):   # the mean difference of the colours (0-255) of two pictures
    return sum(abs(a[i] - b[i]) for i in range(len(a)) if i % 4 != 3) / (len(a) * 0.75)


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        pg = await br.new_page(viewport={'width': 960, 'height': 600}); errs, said = [], []
        pg.on('pageerror', lambda e: errs.append((e.stack or str(e))[:600])); pg.on('console', lambda m: said.append(m.text) if '3D flater' in m.text else None)
        await boot(pg, GAME3D_MIN); pg.set_default_timeout(180000)
        await pg.wait_for_function("G3.isActive()")
        await pg.evaluate("S.t = Math.round((Date.UTC(2027, 5, 12, 13) - EPOCH) / 6e4)")   # (a summer afternoon whatever the clock says: at night the wood is black in every picture)
        T = "['harbour','harbour-b','harbour-c','harbour-d','harbour-e','harbour-f','harbour-s','harbour-t','harbour-u','harbour-y','harbour-v','harbour-w','naust','rorbu','rorbu-d','rorbu-g','rorbu-h','shop']"
        r = await pg.evaluate("({byGG:DATAB.has('glb-bygg') || glbHas('bygg'), ute:%s.filter(t => glbWaits(t)), venter:[...MODELS.need].filter(k => !VESSELS[k])})" % T)
        check(r['byGG'] and not r['venter'] and len(r['ute']) >= 5, 'starten har de enkle byggene, venter ikke på en nær modell, og henter bare dem som er i nærheten', r)
        await pg.wait_for_function("BYGGFLATE.stand().st === 'på' && BYGGFLATE.stand().k === 1")
        st = await pg.evaluate("BYGGFLATE.stand()")
        check(st['near'] >= 1 and st['px'] == 512, 'overflatene er hentet etter at 3D-bildet kom, og naustet er tegnet med dem', st)
        # the pictures with the game's clock and the sea held: the same moment each time
        await pg.evaluate("document.body.classList.add('shot')"); await pg.add_style_tag(content='body *{visibility:hidden!important} #gl{visibility:visible!important}')
        await pg.evaluate(EYE, ['naust', [-4, 4, 5], [-3, 3.6, -3.4]]); await pg.wait_for_timeout(2500)
        box = [330, 120, 300, 200]
        async def pic(nm):
            a = await pg.evaluate(PIC, box)
            if os.environ.get('KYST_FLATEBILDE'): await pg.screenshot(path='byggflate_%s.png' % nm)
            return a
        A = await pic('med'); A2 = await pic('med2'); ms1 = await pg.evaluate("BYGGFLATE.ms('naust', 40)")
        await pg.evaluate("BYGGFLATE.stand('av')"); await pg.wait_for_timeout(1500); st = await pg.evaluate("BYGGFLATE.stand()"); B = await pic('uten'); ms0 = await pg.evaluate("BYGGFLATE.ms('naust', 40)")
        check(st['cur'] is False and diff(A, B) > 3 * max(diff(A, A2), 0.3), 'bildet med overflatene er et annet enn uten', {'med/uten': round(diff(A, B), 2), 'to like': round(diff(A, A2), 2)})
        print('     tiden for det nære naustet: %.2f ms med overflatene, %.2f ms uten (SwiftShader, 960x600)' % (ms1, ms0))
        await pg.evaluate("window.__err = []; cloudErr = (...a) => window.__err.push(a.join(' | ')); BYGGFLATE.stand('bad')")
        await pg.wait_for_function("BYGGFLATE.stand().st === 'av'"); await pg.wait_for_timeout(1500); st = await pg.evaluate("BYGGFLATE.stand()"); C = await pic('nektet')
        rep = await pg.evaluate("window.__err.filter(q => q.includes('view3d flater'))")
        check(st['cur'] is False and st['why'] and diff(B, C) <= max(1.0, 1.5 * diff(A, A2)) and len(rep) == 1 and len(said) == 1, 'en enhet som ikke tåler overflatene, viser byggene som før, og det meldes én gang', {'why': st['why'][:80], 'uten/nektet': round(diff(B, C), 2), 'meldt': len(rep)})
        await pg.evaluate("BYGGFLATE.stand('ny')")
        # by a plant: its near model is asked for and comes
        r = await pg.evaluate("(async () => { const U = UNITA.find(q => q.id === 'gryllefjord'); await mapNeed({x:U.o[0] / 1000, y:U.o[1] / 1000}, 3); S.boat.status = 'idle'; S.boat.port = null; const n = [-U.u[1], U.u[0]]; const t = 'harbour' + (U.v && U.v !== 'a' ? '-' + U.v : ''), w = glbWaits(t); S.boat.pos = {x:(U.o[0] + n[0] * 60) / 1000, y:(U.o[1] + n[1] * 60) / 1000}; S.boat.v = 0; return {t, w}; })()")
        await pg.evaluate(EYE, ['gryllefjord', [-16, 7, 24], [0, 5, -8]])
        await pg.wait_for_function("t => !glbWaits(t) && BYGGFLATE.stand().near >= 2", arg=r['t'])
        check(r['w'], 'mottakets nære modell hentes først når båten er der', r)
        await pg.wait_for_timeout(2500); await pic('mottak')
        # the plants (steg 323): the colours of the place, the snow on the roofs in winter, and the simple version is not drawn behind the near one
        r = await pg.evaluate("(() => { const L = UNITA.filter(U => U.v === 'b'), a = L.find(U => U.c === 0), b = L.find(U => U.c === 1); return {a:BYGGFLATE.mottak(a.id), b:BYGGFLATE.mottak(b.id), g:BYGGFLATE.mottak('gryllefjord')}; })()")
        check(r['a']['vegg'][0] > 2 * r['a']['vegg'][1] and r['b']['vegg'][1] > 0.8 * r['b']['vegg'][0], 'to like bygg på to steder har hver sin farge på veggen (rød og hvit)', {'a': r['a']['vegg'], 'b': r['b']['vegg']})
        check('gryllefjord' not in r['g']['far'] and r['g']['near'], 'mottaket båten ligger ved, tegnes bare i den nære utgaven, ikke også i den enkle bak', {'far': len(r['g']['far'])})
        som = r['g']['tak']; await pg.evaluate("S.t = Math.round((Date.UTC(2027, 11, 24, 11) - EPOCH) / 6e4)")
        await pg.wait_for_function("BYGGFLATE.mottak('gryllefjord').tak[2] > 0.7", timeout=60000); v = await pg.evaluate("BYGGFLATE.mottak('gryllefjord')")
        check(min(v['tak']) > 0.6 > max(som) + 0.3, 'i jula ligger det snø på takene, om sommeren ikke', {'sommer': som, 'vinter': v['tak'], 'snølinje': v['snow']})
        print('sidefeil', errs); await br.close()


if __name__ == '__main__': asyncio.run(main())   # (its pictures' helpers are staaltest.py's too)
