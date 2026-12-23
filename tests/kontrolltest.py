"""The helm's controls (steg 294, S3 of docs/planer/styr-selv.md; ui/10d-helm.js, ui/10z-kontroll.js): the finger, the keys and a
controller give the same orders, and the same track within a centimetre, from outside and from the bridge; the keys do nothing while
something is written or lies over the game; a controller that goes away with the helm leaves the engine in neutral; and every target is
48 px or more and covers neither the drawer, the radio, the chart nor the status box, in the tablet's and the phone's formats.
The controller is a stand-in for navigator.getGamepads (there is none here to press); the finger is a real touch (CDP).
Prints OK or FEIL."""
import asyncio, json, os, sys
from _env import GAME, boot
from playwright.async_api import async_playwright

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out'); os.makedirs(OUT, exist_ok=True)


def check(ok, what, extra=''):
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + (extra if isinstance(extra, str) else json.dumps(extra, ensure_ascii=False))) if extra not in ('', None) else ''), flush=True)


INIT = """(() => { window.__pad = null; Object.defineProperty(navigator, 'getGamepads', {configurable:true, value:() => [window.__pad, null, null, null]});
  window.__mkpad = (id, map) => { window.__pad = {id, index:0, connected:true, mapping:map === undefined ? 'standard' : map, axes:[0, 0, 0, 0], buttons:Array.from({length:17}, () => ({pressed:false, value:0}))}; const e = new Event('gamepadconnected'); e.gamepad = window.__pad; window.dispatchEvent(e); };
  window.__unpad = () => { const p = window.__pad; window.__pad = null; const e = new Event('gamepaddisconnected'); e.gamepad = p; window.dispatchEvent(e); }; })()"""

# the boat out in the open at a fixed place, minute and weather, and the game's own steps taken by hand (T): what each way of steering gives
# is then the same to the last figure, or it is not the same order. The real step, with nothing of the model taken away
LAB = """(type) => { const b = S.boat; if (!window.__T){ window.__T = dynTick; dynTick = () => {}; step = () => {}; window.__t0 = S.t; window.__p0 = {x:b.pos.x, y:b.pos.y};
    // (open water: the farthest from land within 15 km)
    let best = null; for (let i = 0; i < 400; i++){ const a = i * 2.4, r = 15 * Math.sqrt(i / 400), q = {x:b.pos.x + Math.sin(a) * r, y:b.pos.y - Math.cos(a) * r}; if (isLand(q)) continue; let m = 9; for (let k = 0; k < 16 && m > 0; k++){ for (let d = 0.2; d < m; d += 0.2) if (groundCheck(q, {x:q.x + Math.sin(k * 0.3927) * d, y:q.y - Math.cos(k * 0.3927) * d})){ m = d; break; } } if (!best || m > best.m) best = {q, m}; } window.__q = best.q; window.__m = best.m; }
  S.plan = null; S.t = window.__t0; b.type = type; applyVessel(); b.port = null; b.status = 'sailing'; b.pos = {x:window.__q.x, y:window.__q.y}; b.heading = 0.5; b.v = 0; b.fuel = 500; b.damage = 0; b.dyn = null;
  S.settings.manual = true; S.helm = {on:true, thr:0, rud:0, v:0, yaw:0}; helmIdle(); HELM.pace = null; HELM.par = null; DYN.env = null; DYN.at = 0; const d = dynState(b); d.u = d.v = d.r = 0; HUI.tick(); return Math.round(window.__m * 10) / 10; }"""
STATE = "() => { const h = S.helm, d = S.boat.dyn; return {thr:h.thr, rud:Math.round(h.rud * 35), lock:HELM.lock && HELM.lock.kurs, tb:HELM.tb, ts:HELM.ts, x:Math.round(S.boat.pos.x * 1e5), y:Math.round(S.boat.pos.y * 1e5), hd:Math.round(S.boat.heading * 1e4), v:Math.round(h.v * 100)}; }"
GO = "(s) => { S.t = window.__t0; for (let i = 0; i < s * 5; i++) window.__T(0.2); HUI.tick(); }"

WARN = """lang => { S.lang = lang; HELM.warn = Object.assign(%s, {t:0, at:Date.now()}); HUI.tick(); const e = $('helmWarn'), bx = q => q.getBoundingClientRect(), p = bx(e), vis = q => q.offsetParent !== null && getComputedStyle(q).visibility !== 'hidden' && bx(q).width > 0;
  const over = [...document.querySelectorAll('#hud, #miniPlot, #compass3d, #dock .dk-b, #dockInfo, #phoneFab, #logbook, #camBtn, #kinoBtn, #kbBtn, #hopBtn, #vhfBtn, #vhfPtt, #vhfLine, #helmAct, #helmThr, #helmJoy .hj-row, #helmJoy .hj-t, #toast.on')].filter(vis).filter(b => { const q = bx(b); return p.left < q.right - 0.5 && q.left < p.right - 0.5 && p.top < q.bottom - 0.5 && q.top < p.bottom - 0.5; }).map(b => b.id || b.className);
  return {over, in:!e.hidden && p.width > 0 && p.left >= 0 && p.top >= 0 && p.right <= innerWidth && p.bottom <= innerHeight, px:Math.min(...[...e.children].map(q => parseFloat(getComputedStyle(q).fontSize))), t:[...e.children].map(q => q.textContent).filter(Boolean).join(' · ')}; }"""


class Finger:
    name = 'berøring'

    def __init__(self, pg, cdp): self.pg, self.cdp = pg, cdp

    async def at(self, sel, i=None):
        r = await self.pg.evaluate("([s, i]) => { const e = document.querySelector(s), r = e.getBoundingClientRect(); if (i == null) return [r.x + r.width / 2, r.y + r.height / 2]; const g = document.querySelector('#helmJoy .hj-g').getBoundingClientRect(); return [g.x + g.width * (i + 7) / 14, r.y + r.height / 2]; }", [sel, i]); return r

    async def touch(self, x, y): await self.cdp.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': x, 'y': y}]})
    async def move(self, x, y): await self.cdp.send('Input.dispatchTouchEvent', {'type': 'touchMove', 'touchPoints': [{'x': x, 'y': y}]})
    async def let(self): await self.cdp.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []})
    async def tap(self, sel, i=None): x, y = await self.at(sel, i); await self.touch(x, y); await self.let()
    async def tel(self, frm, to): await self.tap('#helmThr .ht-full [data-i="%d"]' % to)
    async def wheel(self, frm, to):
        x, y = await self.at('#helmJoy .hj-t', frm); await self.touch(x, y); x, y = await self.at('#helmJoy .hj-t', to); await self.move(x, y); await self.let()
    async def mid(self): await self.tap('#helmJoy .hj-m')
    async def lock(self): await self.tap('#helmJoy .hj-lock')
    async def by(self, k): await self.tap('#helmJoy [data-lk="%d"]' % k)
    async def bow(self, on):
        if on: await self.touch(*await self.at('#helmJoy [data-sp="b"][data-k="1"]'))
        else: await self.let()


class Keys:
    name = 'tastatur'

    def __init__(self, pg, up='w', dn='s', pt='a', sb='d'): self.pg, self.K = pg, (up, dn, pt, sb)

    async def tel(self, frm, to):
        for _ in range(abs(to - frm)): await self.pg.keyboard.press(self.K[0 if to > frm else 1])
    async def wheel(self, frm, to):
        for _ in range(abs(to - frm)): await self.pg.keyboard.press(self.K[3 if to > frm else 2])
    async def mid(self): await self.pg.keyboard.press('x')
    async def lock(self): await self.pg.keyboard.press('r')
    async def by(self, k): await self.pg.keyboard.press(('Shift+' if abs(k) == 10 else '') + ('Period' if k > 0 else 'Comma'))
    async def bow(self, on): await (self.pg.keyboard.down if on else self.pg.keyboard.up)('e')


class Pad:
    name = 'kontroller'

    def __init__(self, pg): self.pg = pg
    async def frames(self): await self.pg.evaluate("() => new Promise(r => { let n = 0; const f = () => ++n > 2 ? r() : requestAnimationFrame(f); requestAnimationFrame(f); })")
    async def btn(self, i, on): await self.pg.evaluate("([i, v]) => { window.__pad.buttons[i] = {pressed:v > 0.5, value:v}; }", [i, 1 if on else 0]); await self.frames()
    async def press(self, i): await self.btn(i, True); await self.btn(i, False)
    async def tel(self, frm, to):
        for _ in range(abs(to - frm)): await self.press(7 if to > frm else 6)
    async def wheel(self, frm, to):
        for _ in range(abs(to - frm)):
            for v in (0.5 if to > frm else -0.5, 0): await self.pg.evaluate("v => { window.__pad.axes[0] = v; }", v); await self.frames()
    async def mid(self): await self.press(2)
    async def lock(self): await self.press(3)
    async def by(self, k): await self.press({-10: 4, 10: 5, -1: 14, 1: 15}[k])
    async def bow(self, on): await self.btn(5, on)


async def sail(pg, h):
    """The same trip with each hand: half ahead, fifteen degrees to starboard, amidships, the course lock and eleven degrees of it, off,
    stop and slow astern, and the bow thruster held. What the helm has after each order, and where she is after each leg."""
    await pg.evaluate(LAB, 'kyst15'); R = []

    async def leg(s): a = await pg.evaluate(STATE); await pg.evaluate(GO, s); R.append([a, await pg.evaluate(STATE)])
    await h.tel(0, 3); await leg(20)
    await h.wheel(0, 3); await leg(8)
    await h.mid(); await leg(5)
    await h.lock(); await h.by(10); await h.by(1); await leg(12)
    await h.lock(); await h.tel(3, 0); await leg(6)
    await h.tel(0, -2); await h.wheel(0, -2); await leg(12)
    await h.tel(-2, 0); await h.mid(); await h.bow(True); await leg(6); await h.bow(False); await leg(2)
    return R


def same(a, b):
    """The orders exactly; the place within a centimetre and the heading within a thousandth of a radian (the stream round her is read
    from what was fetched as she went, and differs in the sixth figure from one trip to the next with the same hand)."""
    return all(p[k] == q[k] for p, q in zip(a, b) for k in ('thr', 'rud', 'lock', 'tb', 'ts')) and all(abs(p[k] - q[k]) <= d for p, q in zip(a, b) for k, d in (('x', 1), ('y', 1), ('hd', 10), ('v', 1)))


LAY = """() => { const vis = e => e && e.offsetParent !== null && getComputedStyle(e).visibility !== 'hidden' && e.getBoundingClientRect().width > 0, n = e => e.id || e.className, bx = e => e.getBoundingClientRect();
  const A = [...document.querySelectorAll('#helmThr, #helmJoy .hj-row, #helmJoy .hj-t, #helmAct')].filter(vis), B = [...document.querySelectorAll('#hud, #miniPlot, #compass3d, #dock .dk-b, #dockInfo, #phoneFab, #logbook, #camBtn, #kinoBtn, #kbBtn, #hopBtn, #vhfBtn, #vhfPtt, #vhfLine, #drawer, #helmAct')].filter(vis), T = [...document.querySelectorAll('#helmThr .ht-s, #helmJoy button, #helmJoy .hj-t, #helmAct')].filter(vis);
  const over = []; for (const a of A) for (const b of B){ if (a === b) continue; const p = bx(a), q = bx(b); if (p.left < q.right - 0.5 && q.left < p.right - 0.5 && p.top < q.bottom - 0.5 && q.top < p.bottom - 0.5) over.push(n(a) + ' over ' + n(b)); }
  // (every target can be hit: what lies at its middle is itself)
  const hid = T.filter(e => { const r = bx(e), h = document.elementFromPoint(r.x + r.width / 2, r.y + r.height / 2); return !h || !(e.contains(h) || h.contains(e)); }).map(n);
  // (a message, the longest the lock has: over none of the controls, on the screen, and no taller than its lines; and a key's letter not over
  // the button's own text)
  const cut = (p, q) => p.left < q.right - 0.5 && q.left < p.right - 0.5 && p.top < q.bottom - 0.5 && q.top < p.bottom - 0.5;
  toast('Kurslåsen er av: hun klarer ikke å holde kursen i denne farten.'); const tb = bx(document.getElementById('toast')), msg = T.length ? T.concat(B.filter(e => /^vhf/.test(e.id))).filter(e => cut(bx(e), tb)).map(n) : []; if (tb.top < 0 || tb.left < 0 || tb.right > innerWidth || tb.height > 90) msg.push('skjermen ' + [tb.left, tb.top, tb.width, tb.height].map(Math.round));
  const tegn = T.filter(e => { const k = e.querySelector('.hk'), t = e.querySelector('span'); if (!k || !vis(k) || !t || !t.textContent) return false; const g = document.createRange(); g.selectNodeContents(t); return [...g.getClientRects()].some(q => cut(bx(k), q)); }).map(e => n(e) + ' ' + e.innerText.trim());
  // (a finger that misses: 8 px to the dock's buttons, where «Stopp båten» lets go of the helm, and 6 to every other)
  const near = []; for (const a of T) for (const b of document.querySelectorAll('button, [role=button], a')){ if (!vis(b) || b.closest('#helmThr, #helmJoy, #drawer') || b.id === 'helmAct') continue; const p = bx(a), q = bx(b), d = Math.hypot(Math.max(p.left - q.right, q.left - p.right, 0), Math.max(p.top - q.bottom, q.top - p.bottom, 0)); if (d < (b.closest('#dock') ? 8 : 6)) near.push([n(a) + ' ' + a.innerText.trim(), b.id || b.innerText.trim(), Math.round(d * 10) / 10]); }
  return {msg, tegn, near, over, small:T.filter(e => bx(e).width < 48 || bx(e).height < 48).map(e => [n(e), Math.round(bx(e).width), Math.round(bx(e).height)]), out:T.filter(e => bx(e).left < 0 || bx(e).right > innerWidth || bx(e).top < 0 || bx(e).bottom > innerHeight).map(n), hid, n:T.length, vhf:!!B.find(e => e.id === 'vhfBtn')}; }"""


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--disable-gpu-compositing']); ctx = await b.new_context(viewport={'width': 1280, 'height': 800}, has_touch=True)
        await ctx.add_init_script(INIT); pg = await ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        cdp = await ctx.new_cdp_session(pg); await boot(pg); await pg.wait_for_function("SIMREADY && S.boat.status === 'port'", timeout=60000)

        # 1. the same orders and the same track from each hand
        free = await pg.evaluate(LAB, 'kyst15'); pad = Pad(pg)
        # (a type she has not had before: «Henter båten …» comes up a moment later and lies over the game till her model is in, and took the first order)
        await pg.wait_for_function("!glbWaits('kyst15') && $('loader').classList.contains('gone')", timeout=30000)
        await pg.evaluate("__mkpad('DualSense Wireless Controller (STANDARD GAMEPAD Vendor: 054c Product: 0ce6)')"); await pad.frames()
        hands = [Finger(pg, cdp), Keys(pg), Keys(pg, 'ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight'), pad]; runs = {}
        for i, h in enumerate(hands): runs[h.name + ('' if i != 2 else ' (pilene)')] = await sail(pg, h)
        await pg.evaluate("$('camBtn').click()"); bridge = await pg.evaluate("G3.isHelm()")
        for h in hands[1:2] + hands[3:] + hands[:1]: runs[h.name + ' fra broa'] = await sail(pg, h)
        await pad.press(11); out = await pg.evaluate("G3.isHelm()"); await pad.press(11); back = await pg.evaluate("G3.isHelm()"); await pg.evaluate("G3.setHelm(false)")
        ref = runs['berøring']; o = [[a['thr'], a['rud'], a['lock'], a['tb']] for a, _ in ref]; k0 = o[3][2]
        far = max(abs(e['x'] - ref[0][0]['x']) + abs(e['y'] - ref[0][0]['y']) for _, e in ref) / 100
        check([q[:2] + q[3:] for q in o] == [[0.6, 0, 0], [0.6, 15, 0], [0.6, 0, 0], [0.6, 0, 0], [0, 0, 0], [-0.3, -10, 0], [0, 0, 1], [0, 0, 0]] and k0 is not None and [q[2] is None for q in o] == [True] * 3 + [False] + [True] * 4 and far > 50 and free > 1,
              'fingeren gir ordrene som er på knappene: halv, styrbord 15, midtskips, kurslås, stopp, sakte bakk og baugpropellen', {'ordrer': o, 'm': far, 'fritt vann km': free})
        diff = {k: next((i for i, (x, y) in enumerate(zip(ref, r)) if not same(x, y)), None) for k, r in runs.items()}
        check(len(runs) == 7 and bridge and all(v is None for v in diff.values()), 'berøring, tastatur, piltaster og kontroller gir samme trinn, samme ror og samme spor innen en centimeter, også fra broa', diff if any(v is not None for v in diff.values()) else list(runs))
        if any(v is not None for v in diff.values()):
            for k, i in diff.items():
                if i is not None: print('     ', k, i, ref[i], runs[k][i])
        check(out is False and back is True, 'høyre stikke trykket inn bytter mellom broa og utsiden', [out, back])

        # 2. the wheel stays, and goes on while a key or the stick is held
        await pg.evaluate(LAB, 'sjark'); await pg.keyboard.down('d'); await pg.wait_for_timeout(1500); await pg.keyboard.up('d'); a = await pg.evaluate("wheelAt()"); await pg.wait_for_timeout(400); a2 = await pg.evaluate("wheelAt()")
        await pg.keyboard.press('x'); await pg.evaluate("__pad.axes[0] = -1"); await pg.wait_for_timeout(1500); await pg.evaluate("__pad.axes[0] = 0"); await pad.frames(); c = await pg.evaluate("wheelAt()"); await pg.wait_for_timeout(300); c2 = await pg.evaluate("wheelAt()")
        check([a, a2, c, c2] == [7, 7, -7, -7], 'holdt inne går roret helt over, og det blir stående når du slipper (tast og stikke)', [a, a2, c, c2])
        await pg.evaluate("__pad.axes[0] = 0.2"); await pg.wait_for_timeout(300); d = await pg.evaluate("wheelAt()"); await pg.evaluate("__pad.axes[0] = 0"); check(d == -7, 'en stikke som henger litt, rører ikke roret', d)
        n0 = await pg.evaluate("S.helm.thr"); await pg.keyboard.down('w'); await pg.wait_for_timeout(200)
        for _ in range(6): await pg.keyboard.down('w')
        t1 = await pg.evaluate("S.helm.thr"); await pg.keyboard.up('w'); check([n0, t1] == [0, 0.15], 'W holdt inne er ett trinn, ikke full fart', [n0, t1])
        await pg.keyboard.press('Space'); s0 = await pg.evaluate("S.helm.thr"); check(s0 == 0, 'mellomrom stopper', s0)
        # (a button the mouse has pressed keeps the focus: the space is still the engine's; one reached with the tab key keeps its own space)
        await pg.evaluate("() => { window.__c = 0; $('plotMin').addEventListener('click', () => { window.__c++; }); }"); q = await pg.evaluate("(() => { const r = $('plotMin').getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2]; })()"); await pg.mouse.click(*q)
        await pg.keyboard.press('w'); w1 = await pg.evaluate("[S.helm.thr, document.activeElement.id, __c]"); await pg.keyboard.press('Space'); w2 = await pg.evaluate("[S.helm.thr, __c]")
        await pg.keyboard.press('w'); await pg.evaluate("$('plotMin').blur()"); n = 0
        while n < 60 and await pg.evaluate("document.activeElement.id") != 'plotMin': await pg.keyboard.press('Tab'); n += 1
        await pg.keyboard.press('Space'); w3 = await pg.evaluate("[S.helm.thr, document.activeElement.id, __c]"); await pg.evaluate("document.activeElement.blur(); helmOrder(0)")
        check(w1 == [0.15, 'plotMin', 1] and w2 == [0, 1] and w3 == [0.15, 'plotMin', 2], 'mellomrom stopper også etter et klikk på en annen knapp, og en knapp du har gått til med tabulator, får sitt eget mellomrom', [w1, w2, w3])
        has = await pg.evaluate("[getComputedStyle(document.querySelector('#helmJoy .hj-sp')).display, HELM.tb]"); await pg.keyboard.down('q'); tb = await pg.evaluate("HELM.tb"); await pg.keyboard.up('q')
        check(has == ['none', 0] and tb == 0, 'havsjarken har ingen sidepropell, og verken knappene eller Q gjør noe', [has, tb])
        look = await pg.evaluate("async () => { G3.setHelm(true); const a = G3.eyeAt ? 0 : 0; const L = []; const l0 = G3.look; G3.look = (x, y) => { L.push([x, y]); l0(x, y); }; __pad.axes[2] = 1; await new Promise(r => setTimeout(r, 300)); __pad.axes[2] = 0.1; await new Promise(r => setTimeout(r, 100)); const n = L.length; await new Promise(r => setTimeout(r, 200)); G3.look = l0; G3.setHelm(false); return {n, still:L.length === n, sum:L.reduce((s, q) => s + q[0], 0), y:L.some(q => q[1])}; }")
        check(look['n'] > 2 and look['still'] and 40 < look['sum'] < 300 and not look['y'], 'høyre stikke dreier kameraet, og bare det', look)

        # 3. nothing while something is written, or lies over the game
        async def dead(what, on, off):
            await pg.evaluate(LAB, 'kyst15'); await pg.evaluate("HUI.tick()"); await pg.evaluate(on); await pg.wait_for_timeout(250)
            for k in ('w', 'd', 'ArrowUp', 'ArrowRight', 'r'): await pg.keyboard.press(k)
            await pg.keyboard.down('e'); q = await pg.evaluate("[S.helm.thr, S.helm.rud, HELM.tb, !!HELM.lock]"); await pg.keyboard.up('e'); await pad.press(7); await pad.btn(5, True); q2 = await pg.evaluate("[S.helm.thr, HELM.tb]"); await pad.btn(5, False)
            typed = await pg.evaluate("(document.getElementById('ktIn') || {}).value"); await pg.evaluate(off); await pg.wait_for_timeout(250); await pg.keyboard.press('w'); r = await pg.evaluate("S.helm.thr")
            return {'mens': q, 'kontroller': q2, 'etterpå': r, 'ok': q == [0, 0, 0, False] and q2 == [0, 0] and r == 0.15, 'skrevet': typed}
        D = {'tekstfelt': await dead('tekstfelt', "() => { const i = document.createElement('input'); i.id = 'ktIn'; i.style.cssText = 'position:fixed;left:400px;top:300px;z-index:99'; document.body.append(i); i.focus(); }", "document.getElementById('ktIn').remove()"),
             'telefonen': await dead('telefonen', "PHONE.show(true)", "PHONE.show(false)"), 'dekksdagboka': await dead('dagboka', "BOOK.open()", "async () => { BOOK.close(); while (BOOK.isOpen()) await new Promise(r => setTimeout(r, 50)); }"),
             'en dialog': await dead('dialog', "modal('<h3>Prøve</h3><button>Ja</button>')", "$('modal').hidden = true"),
             'kartplotteren': await dead('kartet', "G3.show(false)", "G3.show(true)")}
        check(all(v['ok'] for v in D.values()) and sorted(D['tekstfelt']['skrevet'] or '') == list('derw'), 'tastene og kontrolleren gjør ingenting mens et tekstfelt, telefonen, dagboka, en dialog eller kartet er framme, og virker igjen etterpå', {k: v for k, v in D.items() if not v['ok']} or D['tekstfelt'])
        await pg.evaluate(LAB, 'kyst15')
        m = await pg.evaluate("() => { const f = o => window.dispatchEvent(new KeyboardEvent('keydown', Object.assign({code:'KeyS', key:'s', cancelable:true, bubbles:true}, o))); f({ctrlKey:true}); f({metaKey:true}); const a = S.helm.thr; f({}); return [a, S.helm.thr]; }"); check(m == [0, -0.15], 'Ctrl og Cmd med en tast er nettleserens', m)
        await pg.keyboard.up('s')
        # a thruster held as the window goes away
        await pg.evaluate(LAB, 'kyst15'); await pg.keyboard.down('e'); a = await pg.evaluate("HELM.tb"); await pg.evaluate("window.dispatchEvent(new Event('blur'))"); z = await pg.evaluate("HELM.tb"); await pg.keyboard.up('e'); check([a, z] == [1, 0], 'baugpropellen slipper når vinduet mister tastaturet', [a, z])
        # not for a player without the setting
        await pg.evaluate("() => { S.settings.manual = false; HUI.tick(); }"); q0 = await pg.evaluate("S.helm.thr"); await pg.keyboard.press('w'); await pad.press(7); q1 = await pg.evaluate("S.helm.thr"); check(q0 == q1 == 0, 'uten «Manuell styring» gjør verken tastene eller kontrolleren noe', [q0, q1])

        # 4. a controller that goes away
        await pg.evaluate(LAB, 'kyst15'); await pg.evaluate("HUI.tick()"); await pad.frames(); await pad.tel(0, 3); await pad.wheel(0, 2); await pad.btn(5, True); a = await pg.evaluate("[S.helm.thr, wheelAt(), HELM.tb]"); await pg.evaluate("__unpad()"); z = await pg.evaluate("[S.helm.thr, wheelAt(), HELM.tb, helmOn()]"); say = await pg.evaluate("$('toast') ? $('toast').textContent : ''")
        check(a == [0.6, 2, 1] and z == [0, 0, 0, True] and 'fri' in say, 'en kontroller som kobles fra, setter motoren i fri og roret midtskips, og det sies', [a, z, say])
        await pg.evaluate("__mkpad('Xbox Wireless Controller (STANDARD GAMEPAD Vendor: 045e Product: 0b13)')"); await pad.frames(); kind = await pg.evaluate("[KTR.kind, document.querySelector('#helmThr .hk').dataset.s]"); await pad.tel(0, 2); await pg.evaluate("HUI.show()"); await hands[0].tap('#helmThr .ht-full [data-i="3"]'); await pg.evaluate("__unpad()"); z = await pg.evaluate("S.helm.thr")
        check(kind == ['xbox', 'RT'] and z == 0.6, 'har du tatt gassen med fingeren etterpå, står den, og tegnene er kontrollerens egne', [kind, z])
        # (whoever took the helm has it, also when it was taken from a route by a thruster alone; and a key that gives no order takes it from nobody)
        who = {}
        for nm, i in (('baugpropellen', 5), ('hekkpropellen', 15)):
            await pg.evaluate(LAB, 'kyst15'); await pg.evaluate("__mkpad('Xbox Wireless Controller (STANDARD GAMEPAD Vendor: 045e Product: 0b13)')"); await pad.frames(); await pg.evaluate("HUI.hand('skjerm'); S.helm.on = false; S.boat.v = 5"); await pad.btn(i, True); a = await pg.evaluate("[helmOn(), S.helm.thr > 0.1]"); await pad.btn(i, False)
            await pg.evaluate("__unpad()"); who[nm] = [a, await pg.evaluate("[S.helm.thr, $('toast').textContent.includes('fri')]")]
        await pg.evaluate(LAB, 'kyst15'); await pg.evaluate("__mkpad('Xbox Wireless Controller (STANDARD GAMEPAD Vendor: 045e Product: 0b13)')"); await pad.frames(); await pad.tel(0, 3); await pg.keyboard.press('h'); await pg.keyboard.press('Comma'); a = await pg.evaluate("[helmOn(), S.helm.thr > 0.1]"); await pg.evaluate("__unpad()"); who['hornet på tastaturet'] = [a, await pg.evaluate("[S.helm.thr, $('toast').textContent.includes('fri')]")]
        check(all(v == [[True, True], [0, True]] for v in who.values()), 'motoren går i fri også når kontrolleren tok roret fra ruta med baug- eller hekkpropellen, og etter en tast som ikke er en ordre', who)
        await pg.evaluate(LAB, 'kyst15'); await pg.evaluate("__mkpad('ukjent', '')"); await pad.frames(); await pad.press(7); say = await pg.evaluate("$('toast') ? $('toast').textContent : ''"); z = await pg.evaluate("S.helm.thr"); check(z == 0 and 'Chrome' in say, 'en kontroller nettleseren ikke kjenner, gjør ingenting, og det sies', [z, say]); await pg.evaluate("__unpad()")

        # 5. the targets, and what they must not cover, in every format
        bad = {}; seen = 0; near = {}; msg = {}; tegn = {}; await pg.keyboard.press('KeyX'); TAST = await pg.evaluate("Object.fromEntries([...document.querySelectorAll('#helmThr .hk, #helmJoy .hk, #helmAct .hk')].map(e => [e.dataset.hk, e.dataset.s]))")
        for typ in ('sjark', 'kyst15'):
            await pg.evaluate(LAB, typ)
            for w, h in ((800, 1280), (1280, 800), (390, 844), (844, 390), (390, 664), (1366, 650), (1024, 700), (1180, 820), (800, 360), (360, 740)):
                await pg.set_viewport_size({'width': w, 'height': h})
                for st in ('fri', 'låst', 'kai', 'skuffen'):
                    await pg.evaluate("st => { S.helm.v = st === 'kai' ? 1 : 5; HELM.lock = st === 'låst' ? {kurs:45, i:0, chk:9, lost:0} : null; if (st === 'kai'){ if (!window.__hm) window.__hm = helmMoorable; helmMoorable = () => ({name:'Fjordgård fiskemottak', kind:'port'}); } else if (window.__hm) helmMoorable = window.__hm; if (st === 'skuffen') DOCK.open('fiske'); else DOCK.close(); HUI.tick(); }", st)
                    await pg.wait_for_timeout(120); r = await pg.evaluate(LAY); seen += r['n']
                    k = '%s %dx%d %s' % (typ, w, h, st)
                    if r['msg']: msg[k] = r['msg']
                    if r['near']: near[k] = r['near']
                    if st == 'låst':   # (the controller's names are wider than the keys')
                        await pg.evaluate("HUI.hint({opp:'R2', ned:'L2', stopp:'✚↓', babord:'LS', styrbord:'LS', midt:'□', laas:'△', fortoy:'✕', bb:'L1', bs:'R1', hb:'✚←', hs:'✚→', 'l-10':'L1', 'l-1':'✚←', l1:'✚→', l10:'R1'})"); r['tegn'] += (await pg.evaluate(LAY))['tegn']; await pg.evaluate("KEYS => HUI.hint(KEYS)", TAST)
                    if r['tegn']: tegn[k] = r['tegn']
                    full = w > h and w > 1250 and not (h <= 760 and w <= 1313)   # (the drawer beside the helm, or in its place)
                    if r['over'] or r['small'] or r['out'] or r['hid'] or not r['vhf'] or (r['n'] == 0) != (st == 'skuffen' and not full): bad[k] = r
        check(not bad and seen > 400, 'hver trykkflate er minst 48 px og kan treffes, og ingen dekker skuffen, VHF-en, kartet, statusboksen eller knappelinja, i ti formater', bad or seen)
        check(not near, 'det er minst 8 px fra kontrollene til knappelinja («Stopp båten» slipper roret), og 6 til de andre knappene, i ti formater', near)
        check(not msg, 'en melding legger seg ikke over telegrafen, roret, «Fortøy» eller VHF-en, i ti formater', msg)
        check(not tegn and TAST.get('stopp') == ' ' and TAST.get('fortoy') == 'F', 'tastens og kontrollerens tegn dekker ikke teksten på knappen, i ti formater', tegn or TAST)
        await pg.set_viewport_size({'width': 1280, 'height': 800}); await pg.evaluate("DOCK.close()")
        # 6. the warning of the land, the bottom or a rock (steg 297): on the screen, over nothing else, in both tongues and at its longest
        bad = {}; seen = []
        for w, h in ((800, 1280), (1280, 800), (390, 844), (844, 390), (390, 664), (1366, 650), (1024, 700), (1180, 820), (800, 360), (360, 740)):
            await pg.set_viewport_size({'width': w, 'height': h})
            for lang in ('no', 'en'):
                for q in ("{k:'grunn', m:240, s:14, w:1.2, back:true, lvl:1, on:false}", "{k:'skjær', m:140, s:5, w:null, back:false, lvl:2, on:false}", "{k:'grunn', m:0, s:0, w:0, back:false, lvl:2, on:true}"):
                    r = await pg.evaluate(WARN % q, lang); seen.append(r['t'])
                    if r['over'] or not r['in'] or r['px'] < 14: bad['%dx%d %s %s' % (w, h, lang, r['t'])] = r
        away = await pg.evaluate("() => { S.lang = 'no'; HELM.warn = null; HUI.tick(); return $('helmWarn').hidden; }")
        check(not bad and len(set(seen)) == 6 and away, 'varselet om grunne, land og skjær står på skjermen og dekker ingenting, på norsk og engelsk, i ti formater', bad or sorted(set(seen)))
        await pg.set_viewport_size({'width': 1280, 'height': 800})
        # (the chosen step ahead and the same word astern, on the nine steps and on the three buttons)
        col = []
        for w, h, q in ((1280, 800, '.ht-full'), (844, 390, '.ht-mini')):
            await pg.set_viewport_size({'width': w, 'height': h})
            for i in (2, -2, 0): col.append(await pg.evaluate("([q, i]) => { helmOrder(i); HUI.tick(); const e = document.querySelectorAll('#helmThr ' + q + ' .on'); return [e.length, e[0].innerText.trim().split(/\\s+/).slice(1).join(' '), getComputedStyle(e[0]).backgroundColor]; }", [q, i]))
        check(all(c[0] == 1 for c in col) and all(col[k][1].startswith('Sakte') and col[k + 1][1].startswith('Sakte') and len({col[k][2], col[k + 1][2]}) == 2 and col[k][2] == col[k + 2][2] for k in (0, 3)), '«Sakte» akterover har en annen farge enn «Sakte» forover når trinnet er valgt', col)
        await pg.set_viewport_size({'width': 1280, 'height': 800})
        print('errors:', errs[:5]); await b.close()


if __name__ == "__main__": asyncio.run(main())
