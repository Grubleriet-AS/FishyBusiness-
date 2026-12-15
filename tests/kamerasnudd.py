"""Reversed left and right for the camera (#501, Magnus 14.12.2026): two switches under Innstillinger -> Spill, «PC» (the mouse) and
«Mobil» (a finger), each reversing only the left/right drag, at once, on the bridge and round the boat (view3d/25-controls.js), in the
pub (ui/09b-pub.js) and in the naust (ui/09c-naust3d.js). Up/down, the zoom and the other input stay as they were.
Checks: the two switches on the settings page; a mouse and a finger drag to the right turn the camera the old way with both off; each
switch reverses its own input only; up/down unchanged; the choice is in the save (S.settings) after a reload; no page errors.
python3 tests/kamerasnudd.py. Prints OK or FEIL."""
import asyncio, json
from _env import GAME3D_MIN, boot
from playwright.async_api import async_playwright

bad = []


def check(c, msg, d=None):
    if not c: bad.append(msg)
    print(('OK   ' if c else 'FEIL ') + msg + (' ' + json.dumps(d, ensure_ascii=False) if d is not None else ''), flush=True)


async def drag3d(pg, cdp, kind, dx, dy=0):
    """A drag across the middle of the 3D view, by the mouse or a finger (CDP: real input, as the browser gives it)."""
    x, y = 450, 300
    if kind == 'mouse':
        await cdp.send('Input.dispatchMouseEvent', {'type': 'mousePressed', 'x': x, 'y': y, 'button': 'left', 'buttons': 1, 'clickCount': 1})
        for i in range(1, 6):
            await cdp.send('Input.dispatchMouseEvent', {'type': 'mouseMoved', 'x': x + dx * i / 5, 'y': y + dy * i / 5, 'button': 'left', 'buttons': 1})
        await cdp.send('Input.dispatchMouseEvent', {'type': 'mouseReleased', 'x': x + dx, 'y': y + dy, 'button': 'left', 'buttons': 0, 'clickCount': 1})
    else:
        await cdp.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': x, 'y': y}]})
        for i in range(1, 6):
            await cdp.send('Input.dispatchTouchEvent', {'type': 'touchMove', 'touchPoints': [{'x': x + dx * i / 5, 'y': y + dy * i / 5}]})
        await cdp.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []})
    await pg.wait_for_timeout(150)


# a drag on a room's own canvas (the pub, the naust): their handlers take the pointer's id and type as the browser gives them
ROOMDRAG = """([sel, type, dx, dy]) => { const cv = document.querySelector(sel); const r = cv.getBoundingClientRect(), x = r.x + r.width / 2, y = r.y + r.height / 2;
  const ev = (k, X, Y) => cv.dispatchEvent(new PointerEvent(k, {pointerId:7, pointerType:type, clientX:X, clientY:Y, bubbles:true, isPrimary:true, buttons:k === 'pointerup' ? 0 : 1}));
  ev('pointerdown', x, y); ev('pointermove', x + dx / 2, y + dy / 2); ev('pointermove', x + dx, y + dy); ev('pointerup', x + dx, y + dy); }"""


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-gpu-compositing'])
        ctx = await br.new_context(viewport={'width': 900, 'height': 600}, has_touch=True); pg = await ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg, GAME3D_MIN)
        # the settings page: the two switches, in the game tab
        st = json.loads(await pg.evaluate("""(() => { PHONE.open('innst'); PHONE.dact('innst', 'sub', {s:'spill'}); PHONE.render();
          const b = k => [...document.querySelectorAll('[data-pa=camInv][data-k=' + k + ']')].map(e => e.dataset.v + (e.classList.contains('on') ? '*' : ''));
          const r = JSON.stringify({mus:b('mus'), touch:b('touch')}); PHONE.show(false); return r; })()"""))
        check(st['mus'] == ['0*', '1'] and st['touch'] == ['0*', '1'], 'Innstillinger -> Spill har «PC» og «Mobil», begge av fra start', st)
        await pg.evaluate("G3.show(true)"); await pg.wait_for_function("G3.isActive() && B3D.res", timeout=600000); await pg.wait_for_timeout(500)
        cdp = await ctx.new_cdp_session(pg)

        async def turn(kind, helm, dy=0):
            await pg.evaluate("(h) => { const c = G3._debug.cam; c.helm = h; c.yaw = 0.5; c.pitch = 0.3; c.hy = 0; c.hp = 0; c.zoom = 1; c.dist = 40; }", helm)
            await drag3d(pg, cdp, kind, 120 if not dy else 0, dy)
            return await pg.evaluate("(h) => { const c = G3._debug.cam; return h ? {x:c.hy, y:c.hp} : {x:c.yaw - 0.5, y:c.pitch - 0.3}; }", helm)

        async def setinv(m, t):
            await pg.evaluate("([m, t]) => { PHONE.open('innst'); PHONE.dact('innst', 'camInv', {k:'mus', v:m}); PHONE.dact('innst', 'camInv', {k:'touch', v:t}); PHONE.show(false); }", ['1' if m else '0', '1' if t else '0'])

        base = {}
        for helm in (False, True):
            for kind in ('mouse', 'touch'):
                base[(helm, kind)] = (await turn(kind, helm))['x']
        where = {False: 'rundt båten', True: 'på brua'}
        check(all(v < -0.05 for v in base.values()), 'begge av: et drag mot høyre snur kameraet som før (mot venstre i verdien)', {'%s %s' % (where[h], k): round(v, 3) for (h, k), v in base.items()})
        await setinv(True, False)
        for helm in (False, True):
            m, t = (await turn('mouse', helm))['x'], (await turn('touch', helm))['x']
            check(abs(m + base[(helm, 'mouse')]) < 0.02 and abs(t - base[(helm, 'touch')]) < 0.02, '«PC» på snur musa %s, ikke fingeren' % where[helm], {'mus': round(m, 3), 'finger': round(t, 3)})
        await setinv(False, True)
        for helm in (False, True):
            m, t = (await turn('mouse', helm))['x'], (await turn('touch', helm))['x']
            check(abs(m - base[(helm, 'mouse')]) < 0.02 and abs(t + base[(helm, 'touch')]) < 0.02, '«Mobil» på snur fingeren %s, ikke musa' % where[helm], {'mus': round(m, 3), 'finger': round(t, 3)})
        await setinv(True, True)
        for helm in (False, True):
            await pg.evaluate("1"); up = (await turn('mouse', helm, dy=60))['y']
            await setinv(False, False); up0 = (await turn('mouse', helm, dy=60))['y']; await setinv(True, True)
            check(abs(up - up0) < 0.01 and abs(up0) > 0.02, 'opp og ned er uendret %s' % where[helm], {'på': round(up, 3), 'av': round(up0, 3)})

        # the pub and the naust, each with its own camera
        rooms = {}
        await pg.evaluate("""(() => { S.tut = 0; S.cash = 50000; S.pubE = -1e9; S.pubLast = null; S.t = Math.round((Date.UTC(2027, 2, 3, 19) - EPOCH) / 6e4);
          const q = portById(S.boat.port) || PORTS.find(x => x.mottak); S.boat.status = 'port'; S.boat.port = q.id; S.boat.pos = {...q.p}; renderActs(); doAct({dataset:{act:'pub'}, disabled:false}); })()""")
        await pg.wait_for_timeout(2500)
        if await pg.evaluate("PUB3.isOpen()"):
            for m, t in ((False, False), (True, False), (False, True)):
                await setinv(m, t); r = {}
                for kind in ('mouse', 'touch'):
                    await pg.evaluate("PUB3.look(0, 0)"); await pg.evaluate(ROOMDRAG, ['#pub3 canvas', kind, 80, 0]); r[kind] = await pg.evaluate("PUB3.cam ? PUB3.cam.yaw : null")
                rooms[('pub', m, t)] = r
            await pg.evaluate("PUB3.close()"); await pg.wait_for_timeout(300)
        else: check(False, 'puben åpnet ikke i testen')
        await pg.evaluate("""(async () => { const F = portById('finnsnes'); await mapNeed(F.p, MAPD.simR); S.home = 'finnsnes'; S.naust = null; naustSite(); dock('finnsnes', 'naust'); renderActs(); NAUST3D.open(); })()""")
        await pg.wait_for_timeout(2500)
        if await pg.evaluate("NAUST3D.isOpen()"):
            for m, t in ((False, False), (True, False), (False, True)):
                await setinv(m, t); r = {}
                for kind in ('mouse', 'touch'):
                    await pg.evaluate("NAUST3D.look(0, 0)"); await pg.evaluate(ROOMDRAG, ['#naust3 canvas', kind, 80, 0]); r[kind] = await pg.evaluate("NAUST3D.cam.yaw")
                rooms[('naust', m, t)] = r
            await pg.evaluate("NAUST3D.close()"); await pg.wait_for_timeout(300)
        else: check(False, 'naustet åpnet ikke i testen')
        for room in ('pub', 'naust'):
            o, pc, mob = rooms.get((room, False, False)), rooms.get((room, True, False)), rooms.get((room, False, True))
            if not (o and pc and mob) or None in (o['mouse'], o['touch']): check(False, room + ': ingen målinger', rooms.get((room, False, False))); continue
            good = o['mouse'] > 0.02 and o['touch'] > 0.02 and abs(pc['mouse'] + o['mouse']) < 0.02 and abs(pc['touch'] - o['touch']) < 0.02 and abs(mob['touch'] + o['touch']) < 0.02 and abs(mob['mouse'] - o['mouse']) < 0.02
            check(good, room + ': hver bryter snur sin egen inndata', {'av': o, 'PC': pc, 'Mobil': mob})

        # kept in the save over a reload
        await setinv(True, False); await pg.evaluate("save()"); await pg.reload(); await pg.wait_for_function("typeof S !== 'undefined' && S.settings", timeout=120000); await pg.wait_for_timeout(1500)
        kept = await pg.evaluate("({m:!!S.settings.camInvMus, t:!!S.settings.camInvTouch})")
        check(kept == {'m': True, 't': False}, 'valget står etter at siden lastes på nytt', kept)
        check(errs == [], 'sidefeil []', errs[:3])
        await br.close()
    print('FEIL %d' % len(bad) if bad else 'OK alt')

asyncio.run(main())
