"""Steg 332 (docs/planer/bygg-2.md L4): the painted steel of the ships (view3d/12b-staal.js): the welds, the plates drawn in between the
frames and the first rust, in a program of its own.

  1  a steel ship by the quay is drawn with it, and it is seen: the picture of her side is another than without
  2  the paint is the same: the side's mean colour with it and without, and so is the sea beside her
  3  the boats that have their material in the model (wood, aluminium, fibreglass, the riveted 21 m one) are never drawn with it
  4  the bumps and scratches of a hard life (core/16c-hull.js b.dmg) are on her still
  5  a driver that refuses the program shows her as with it switched off, told once; and a frame that broke
     off in the middle of her leaves nothing behind
  6  on Lav it waits for the device's trial of the buildings' surfaces (gfxProve)
  7  with the birds and animals switched off she keeps her steel (GAME3D_MIN has life0, so this is what the page is run with)

The time of drawing her hull with it and without is printed (SwiftShader). KYST_STAALBILDE=1 keeps the pictures. Prints OK or FEIL."""
from _env import boot, GAME3D_MIN
import asyncio, json, os
from playwright.async_api import async_playwright
from byggflatetest import PIC


def check(ok, what, extra=''):
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + json.dumps(extra, ensure_ascii=False, default=str)[:500]) if extra != '' else ''), flush=True)


# a piece of her side w by h: its mean colour, and how much there is to see on it (how far each pixel is from the one beside it and the one
# under it). She rocks a few pixels between two pictures, so they are not held against each other pixel by pixel
def side(a, w, h):
    g = [a[i] + a[i + 1] + a[i + 2] for i in range(0, len(a), 4)]
    return {'farge': [round(sum(a[k::4]) / (w * h), 1) for k in range(3)], 'fint': round(sum(abs(g[y * w + x] - g[y * w + x + 1]) + abs(g[y * w + x] - g[(y + 1) * w + x]) for y in range(h - 1) for x in range(w - 1)) / (w * h * 6), 3)}


def off(a, b): return max(abs(x - y) for x, y in zip(a['farge'], b['farge']))


# the boat t at Husøy's quay, the eye d metres from her side, looking at it from the sea; HL.meAge and the sun held
LIE = """async t => { S.t = Math.round((Date.UTC(2027, 5, 12, 7) - EPOCH) / 6e4); const q = portById('husoy'), b = S.boat; await mapNeed(q.p, 3); b.type = t; applyVessel(); b.dmg = null; b.status = 'port'; b.port = 'husoy'; b.berth = 'main';
  b.pos = {...q.p}; const bp = berthPose('husoy', t, 'main'); if (bp) b.heading = bp.hd; return !!bp; }"""
LOOK = """([d, pitch]) => { const X = S.boat.pos.x * 1000, Z = S.boat.pos.y * 1000, U = UNITA.slice().sort((a, q) => Math.hypot(a.o[0] - X, a.o[1] - Z) - Math.hypot(q.o[0] - X, q.o[1] - Z))[0], c = G3._debug.cam;
  c.helm = false; c.dist = d + VESSELS[S.boat.type].beam / 2; c.pitch = pitch; c.yaw = Math.atan2(U.n[0], -U.n[1]) - S.boat.heading + Math.PI + 0.35; }"""


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        pg = await br.new_page(viewport={'width': 960, 'height': 600}); errs, said = [], []
        pg.on('pageerror', lambda e: errs.append((e.stack or str(e))[:600])); pg.on('console', lambda m: said.append(m.text) if '3D staal' in m.text else None)
        await boot(pg, GAME3D_MIN); pg.set_default_timeout(180000); await pg.wait_for_function("G3.isActive()")
        await pg.add_style_tag(content='body *{visibility:hidden!important} #gl{visibility:visible!important}')
        stand = lambda t='': pg.evaluate("t => BYGGSTAAL.stand(t || undefined)", t)
        async def lie(t):
            await pg.evaluate(LIE, t); await pg.wait_for_function("t => G3._debug.ownLod && !glbWaits(t)", arg=t); await pg.evaluate(LOOK, [14, 0.14]); await pg.wait_for_timeout(6000)
        HVIT, SKROG, SEA = (180, 132, 400, 66), (20, 344, 240, 52), (700, 500, 200, 60)   # (her white side under the windows, the painted hull between its lines, the sea beside her)
        async def pic(nm):   # (once the light on her stands: the shadows round a boat just put there come one by one)
            old = None
            for _ in range(12):
                q = [side(await pg.evaluate(PIC, list(b)), b[2], b[3]) for b in (HVIT, SKROG, SEA)]
                if old and max(off(q[0], old[0]), off(q[1], old[1])) < 1.2: break
                old = q; await pg.wait_for_timeout(1000)
            if os.environ.get('KYST_STAALBILDE'): await pg.screenshot(path='staal_%s.png' % nm)
            return q
        # 3: the boats with their material in the model
        r = {}
        for t in ('trebat', 'skiff', 'sjark', 'kyst21'):
            await lie(t); q = await stand(); r[t] = [q['st'], q['n']]
        check(all(v == ['', 0] for v in r.values()), 'båtene som har materialet i modellen, ber aldri om programmet', r)
        # 1 and 2
        await lie('bunntral'); await pg.wait_for_function("BYGGSTAAL.stand().st === 'på'"); await pg.wait_for_timeout(2500); st = await stand()
        check(st['n'] > 0 and st['by'] == 'stål 60.3' and st['back'], 'stålskipet ved kaia tegnes med platene, uten at fugler og dyr er på', st)
        A = await pic('med'); ms = await pg.evaluate("BYGGSTAAL.ms(12)")
        await stand('av'); await pg.wait_for_timeout(1500); B = await pic('uten')
        check(A[0]['fint'] > 1.5 * B[0]['fint'] and A[1]['fint'] > 1.15 * B[1]['fint'], 'skjøtene og platene synes på siden, både på det hvite og på skroget', {'med': [q['fint'] for q in A[:2]], 'uten': [q['fint'] for q in B[:2]]})
        # the paint: with and without in turn, close together, so the sun and the clouds, which go on all the while, fall out of the sum
        sums = {'på': [[0] * 3, [0] * 3], 'av': [[0] * 3, [0] * 3]}
        for k in ('av', 'på', 'på', 'av', 'av', 'på', 'på', 'av'):
            await stand(k); await pg.wait_for_timeout(1200); q = [side(await pg.evaluate(PIC, list(b)), b[2], b[3])['farge'] for b in (HVIT, SKROG)]
            sums[k] = [[a + b / 4 for a, b in zip(x, y)] for x, y in zip(sums[k], q)]
        d = [[round(a - b, 2) for a, b in zip(x, y)] for x, y in zip(sums['på'], sums['av'])]; await stand('av'); await pg.wait_for_timeout(1200)
        check(max(abs(v) for x in d for v in x) < 1.5, 'malingen er den samme: middelfargen er uendret (av 255)', {'forskjell på det hvite og på skroget': d, 'uten': [[round(v) for v in x] for x in sums['av']]})
        check(off(A[2], B[2]) < 4, 'og sjøen ved siden av er som før', [A[2]['farge'], B[2]['farge']])
        print('     tiden for skroget: %s ms med platene, %s ms uten (SwiftShader, 960x600)' % (ms['med'], ms['uten']) if ms else '     tiden: ingen')
        # 4: the wear
        await stand('på'); await pg.wait_for_timeout(1500); await pg.evaluate("S.boat.dmg = {s:1, h:0.8}"); await pg.wait_for_timeout(1500); W = await pic('ripet'); st = await stand()
        check(off(W[0], A[0]) > 15 and off(W[1], A[1]) > 3 and W[0]['fint'] > 2 * A[0]['fint'] and st['by'], 'ripene og bulkene hun har fått, ligger på som før', {'hel': A[:2], 'ripet': W[:2]}); await pg.evaluate("S.boat.dmg = null")
        # 5
        await pg.evaluate("window.__err = []; cloudErr = (...a) => window.__err.push(a.join(' | ')); BYGGSTAAL.stand('bad')"); await pg.wait_for_function("BYGGSTAAL.stand().st === 'av'"); await pg.wait_for_timeout(1500)
        C = await pic('nektet'); st = await stand(); rep = await pg.evaluate("window.__err.filter(q => q.includes('view3d staal'))")
        await stand('av'); await pg.wait_for_timeout(1500); B = await pic('uten3')   # (a fresh one: the sun and the clouds have gone on some minutes since the first; from picture to picture they are worth up to 3 of 255 on the white)
        check(st['why'] and off(B[0], C[0]) < 4 and C[0]['fint'] < 1.2 * B[0]['fint'] and len(rep) == 1 and len(said) == 1, 'en enhet som ikke tar programmet, viser henne som før, og det meldes én gang', {'why': st['why'][:80], 'uten': B[0], 'nektet': C[0], 'meldt': len(rep)})
        await stand('på'); await pg.wait_for_function("BYGGSTAAL.stand().st === 'på'"); await pg.wait_for_timeout(1500)
        A = await pic('igjen'); r = await pg.evaluate("BYGGSTAAL.broken()"); await pg.wait_for_timeout(1500); st = await stand(); D = await pic('etter')
        check(r['swapped'] and st['back'] and off(A[0], D[0]) < 4 and D[0]['fint'] > 1.5 * B[0]['fint'], 'et bilde som brytes midt i skroget, etterlater ingenting: neste bilde er som det skal', {'r': r, 'før': A[0], 'etter': D[0]})
        # 6: Lav
        await pg.evaluate("G3._debug.QUAL.fix = false; G3.quality('low')"); await pg.wait_for_function("G3._debug.QUAL.lvl === 0 && G3.isActive()"); await pg.wait_for_timeout(4000)
        s = await pg.evaluate("(() => { const f = BYGGFLATE.stand(), s = BYGGSTAAL.stand(); return {trial:f.trial && f.trial.st, hold:f.hold, may:s.may, lvl:s.lvl}; })()")
        check(s['lvl'] == 0 and s['may'] == (bool(s['trial']) and not s['hold']) and (s['may'] is False or s['trial'] != 'før'), 'på Lav venter stålet på at enheten har prøvd overflatene på byggene', s)
        print('sidefeil', errs); await br.close()


if __name__ == '__main__': asyncio.run(main())
