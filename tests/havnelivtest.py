"""Steg 330, 331 and 333 (docs/planer/bygg-2.md L2, L3 and L5): the village and the harbour round the player, and the sea that mirrors it.
At the shop at Finnsnes, the whole scene (its houses, trees and forest), the view small.

  1  the frames go through without an error from the page or from WebGL, with the village's trees and the forest's both there
  2  gulls on the ridges by day and none at night, the flag on the shop's pole, no smoke in the summer's warmth and smoke in the cold
  3  the mirror comes after the shadows, and what stands on the quay is seen in the water; without it the same picture has only the sky there
  4  in a fresh breeze and on «Middels» it is not drawn at all
  5  a driver that refuses the sea with the mirror (#speilbad) keeps the sea it had, and it is reported once
  6  the stockfish racks stand at plants from Lofoten and north and nowhere else, with cod from February to June and empty in the autumn
  7  the time a frame takes with and without is printed

Prints OK or FEIL per check. KYST_LIVBILDE=1 keeps the pictures."""
from _env import boot, GAME
import asyncio, json, os
from playwright.async_api import async_playwright


def check(ok, what, extra=''):
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + json.dumps(extra, ensure_ascii=False, default=str)[:600]) if extra != '' else ''), flush=True)


PIC = """() => new Promise(done => { const c = document.getElementById('gl'); requestAnimationFrame(() => requestAnimationFrame(() => {
  const o = document.createElement('canvas'); o.width = 160; o.height = 100; const g = o.getContext('2d', {willReadFrequently:true}); g.drawImage(c, 0, 0, 160, 100); done(Array.from(g.getImageData(0, 0, 160, 100).data)); })); })"""
FR = """async n => { const P = [], L = () => new Promise(r => requestAnimationFrame(() => r())); await L(); let t = performance.now(); for (let i = 0; i < n; i++){ await L(); const u = performance.now(); P.push(u - t); t = u; } P.sort((a, b) => a - b); return Math.round(P[n >> 1]); }"""
ERR = "window.__err = []; { const i = setInterval(() => { if (typeof cloudErr !== 'function') return; clearInterval(i); cloudErr = (...a) => window.__err.push(a.join(' | ')); }, 5); }"
# the boat 55 m off to the side, the eye 26 m out from the quay's face looking at the shop; the clock, the wind and the air's warmth in the test's hand
SET = """async () => { const b = S.boat, s = G3._debug.sitesNow().find(q => q.k === 'shop'), n = [-s.u[1], s.u[0]], W = (x, y, z) => [s.o[0] + s.u[0] * x + n[0] * z, y, s.o[1] + s.u[1] * x + n[1] * z];
  window.__w = 1.5; windAt = () => window.__w; window.__c = 0.2; cloudAt = () => window.__c; window.__a = 14; airTemp = () => window.__a; precipAt = () => 0;
  const w = W(-60, 0, 45), L = W(-4, 3, 0), E = W(-24, 4.2, 28), dx = L[0] - E[0], dy = E[1] - L[1], dz = L[2] - E[2], d = Math.hypot(dx, dy, dz);
  b.status = 'idle'; b.port = null; b.pos = {x:w[0] / 1000, y:w[2] / 1000}; b.v = 0; window.__T = h => { S.t = Math.round((Date.UTC(2027, 5, 12, h) - EPOCH) / 6e4); }; __T(11);
  document.body.classList.add('shot'); G3._debug.flkLook(L, d, Math.asin(dy / d), Math.atan2(dx, -dz)); }"""
SPEIL_OK = "() => { const q = SPEILET.stand(); return q.st === 'på' && q.draws > 3 || q.st === 'av'; }"


def lum(a): return [a[i] * 0.3 + a[i + 1] * 0.59 + a[i + 2] * 0.11 for i in range(0, len(a), 4)]
def bare(a, c, b, y0, y1, by=8): A, C, B = lum(a), lum(c), lum(b); R = range(y0 * 160, y1 * 160); return round(sum(1 for i in R if abs(A[i] - C[i]) <= by and min(abs(A[i] - B[i]), abs(C[i] - B[i])) > by) / len(R), 3)   # the share of the picture's rows y0 to y1 that are alike in a and c, and not in b


async def page(br, flag, errs):
    pg = await br.new_page(viewport={'width': 640, 'height': 400}); pg.on('pageerror', lambda e: errs.append(str(e)[:200])); pg.on('console', lambda m: errs.append(m.text[:200]) if 'INVALID' in m.text or 'GL ERROR' in m.text else None)
    await pg.add_init_script(ERR); await boot(pg, GAME + ',skygge1' + flag); pg.set_default_timeout(300000); await pg.wait_for_function("G3.isActive()"); await pg.evaluate(SET)
    await pg.evaluate("(() => { const st = document.createElement('style'); st.textContent = 'body *{visibility:hidden!important} #gl{visibility:visible!important}'; document.head.appendChild(st); })()")
    return pg


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']); errs = []
        pg = await page(br, ',speil1', errs); st = lambda: pg.evaluate("SPEILET.stand()"); liv = lambda: pg.evaluate("HAVNELIV.stand()")

        async def pic(nm):
            a = await pg.evaluate(PIC)
            if os.environ.get('KYST_LIVBILDE'): await pg.screenshot(path='havneliv_%s.png' % nm)
            return a
        await pg.wait_for_function(SPEIL_OK); await pg.wait_for_function("() => HAVNELIV.stand().nG > 0"); await pg.wait_for_timeout(6000); s = await st(); v = await liv()
        check(v['nG'] >= 1 and v['nF'] >= 1 and v['nR'] == 0, 'måker på mønet, flagget på stanga og ingen røyk om sommeren', v)
        check(s['on'] and s['k'] > 0.95 and s['draws'] > 3, 'speilet kommer etter skyggene', s)
        A = await pic('speil'); t1 = await pg.evaluate(FR, 9)
        await pg.evaluate("SPEILET.stand({want:false})"); await pg.wait_for_timeout(2500); B = await pic('uten'); t0 = await pg.evaluate(FR, 9)
        await pg.evaluate("SPEILET.stand({want:true})"); await pg.wait_for_timeout(2500); C = await pic('igjen')   # (with, without and with again: what the time alone changes in the water is A against C)
        d = bare(A, C, B, 66, 92); check(d > 0.12, 'kaia og butikken ses i vannet', {'likt med speilet, ulikt uten': d})
        print('     tiden for et bilde: %d ms med speilet, %d ms uten (SwiftShader, 640x400)' % (t1, t0))
        await pg.evaluate("SPEILET.stand({want:true}); window.__w = 12"); await pg.wait_for_function("() => SPEILET.stand().k < 0.02"); a = await st(); await pg.wait_for_timeout(2500); b = await st()
        check(b['draws'] == a['draws'] and b['k'] == 0, 'i frisk bris tegnes det ikke', [a['draws'], b['draws']])
        await pg.evaluate("window.__w = 1.5; G3._debug.QUAL.fix = false; G3.quality('mid')"); await pg.wait_for_function("() => SPEILET.stand().lvl === 1"); await pg.wait_for_timeout(1500); a = await st(); await pg.wait_for_timeout(2500); b = await st()
        check(b['draws'] == a['draws'] and b['k'] == 0, 'på Middels tegnes det ikke', [a['draws'], b['draws']])
        # the cold, at a fish plant with chimneys, on a day there is a fire in the house
        r = await pg.evaluate("""async () => { const U = UNITA.find(q => q.v === 'b'), n = [-U.u[1], U.u[0]]; await mapNeed({x:U.o[0] / 1000, y:U.o[1] / 1000}, 3); S.boat.pos = {x:(U.o[0] + n[0] * 60) / 1000, y:(U.o[1] + n[1] * 60) / 1000};
          G3._debug.flkLook([U.o[0], 5, U.o[1]], 60, 0.15, Math.atan2(-n[0], n[1])); const F = () => new Promise(q => requestAnimationFrame(() => requestAnimationFrame(q))); await F(); let i = 0; for (; i < 20 && !HAVNELIV.piper().length; i++){ S.t += 1440; await F(); }
          await F(); const warm = HAVNELIV.stand().nR; window.__a = -6; await new Promise(q => setTimeout(q, 2500)); return {dager:i, varmt:warm, kaldt:HAVNELIV.stand().nR, piper:HAVNELIV.piper()}; }""")
        check(r['varmt'] == 0 and r['kaldt'] > 0 and r['piper'], 'røyk fra pipene når det er kaldt, ingen når det er varmt', r)
        # the racks: where they are, the year's fish, and one behind the plant on Værøy drawn in April
        r = await pg.evaluate("""async () => { const ids = HAVNELIV.hjeller(), lat = ids.map(i => natLL({x:UNITS[i].o[0] / 1000, y:UNITS[i].o[1] / 1000}).lat), M = (m, d) => HAVNELIV.mengde(Math.floor((Date.UTC(2027, m - 1, d) - Date.UTC(2027, 0, 1)) / 864e5) + 1)[0];
          const U = UNITS.mN541, n = [-U.u[1], U.u[0]]; await mapNeed({x:U.o[0] / 1000, y:U.o[1] / 1000}, 3); S.boat.pos = {x:(U.o[0] + n[0] * 60) / 1000, y:(U.o[1] + n[1] * 60) / 1000}; G3._debug.flkLook([U.o[0], 5, U.o[1]], 60, 0.3, Math.atan2(-n[0], n[1]));
          const F = () => new Promise(q => requestAnimationFrame(() => requestAnimationFrame(q))), at = (m, d) => { S.t = Math.round((Date.UTC(2027, m - 1, d, 12) - EPOCH) / 6e4); }; let k = 0; at(4, 12); for (; k < 60 && !HAVNELIV.stand().hjell; k++){ await F(); await new Promise(q => setTimeout(q, 1000)); }
          await F(); const v = HAVNELIV.stand(), h = v.hjp[0]; return {n:ids.length, sor:Math.min(...lat).toFixed(1), nord:Math.max(...lat).toFixed(1), jan:M(1, 20), apr:M(4, 12), sep:M(9, 15), tegnet:v.hjell, fra:h && Math.round(Math.hypot(h[0] - U.o[0], h[1] - U.o[1]))}; }""")
        check(20 < r['n'] < 90 and float(r['sor']) > 67.3 and r['jan'] == 0 and r['apr'] == 1 and r['sep'] == 0 and r['tegnet'] >= 1 and 40 < r['fra'] < 235, 'hjeller fra Lofoten og nordover, med torsk om våren og tomme om høsten', r)
        if os.environ.get('KYST_LIVBILDE'): await pg.wait_for_timeout(5000); await pic('roeyk')
        await pg.evaluate("__T(23); window.__a = 8; S.t += 60 * 24 * 150"); await pg.wait_for_timeout(3000); v = await liv(); check(v['nG'] == 0, 'ingen måker på mønet om natta', v['nG'])
        check(not (er := await pg.evaluate("window.__err.filter(q => !q.startsWith('Heng'))")) and not errs, 'ingen feil fra siden eller fra WebGL', er + errs[:5]); await pg.close()
        e2 = []; bad = await page(br, ',speil1,speilbad', e2); await bad.wait_for_function("() => SPEILET.stand().st === 'av'"); s = await bad.evaluate("SPEILET.stand()"); await bad.wait_for_timeout(3000)
        rep = await bad.evaluate("window.__err.filter(q => q.includes('speil')).length"); c = await bad.evaluate(PIC)
        check(rep == 1 and not s['on'] and not [e for e in e2 if 'INVALID' in e] and max(lum(c)[70 * 160:]) > 20, 'en driver som nekter speilet, beholder sjøen den hadde, og det meldes én gang', {'meldt': rep, 'why': s['why'][:80]})
        print('sidefeil', errs); await br.close()


if __name__ == '__main__': asyncio.run(main())
