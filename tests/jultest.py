"""Christmas on the coast, part two (steg 296; src/js/ui/06d-season-folk.js JULUI): the parcels on the chart and their distance on the real coast, a tap
on one sets the route right to it, sailing over it brings it aboard once and at most three a trip, the nisse's gift once a day, the red hats off and on in
the wardrobe, and nothing of it with the tests' own bw0. Chart only, no 3D; both formats."""
import asyncio
from playwright.async_api import async_playwright
from _env import *
OUT = []
def check(ok, msg, got=None):
    OUT.append(ok); print(('OK ' if ok else 'FEIL ') + msg + ('' if ok else '  ' + str(got)), flush=True)
JUL = GAME.replace(',bw0', '') + '#jul=2912-1200'
AT = """id => { const b = S.boat, q = portById(id); b.port = id; b.status = 'port'; b.berth = 'main'; b.v = 0; b.pos = {x:q.p.x, y:q.p.y}; S.plan = null; S.draft = []; delete S.jul; }"""
async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--disable-gpu-compositing']); errs = []
        pg = await (await br.new_context(viewport={'width': 800, 'height': 1280})).new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.add_init_script("addEventListener('DOMContentLoaded', () => { JUL.off = true; })")   # (the calendar's window, 24.12-1.1 by the real clock, would lie over the game: romjultest.py)
        await boot(pg, JUL)
        await pg.evaluate("() => { if (G3.isActive()) G3.show(false); }")
        for id in ('mVA2', 'mST343', 'finnsnes', 'mF161'):   # south, middle, north, east
            await pg.evaluate(AT, id)
            r = await pg.evaluate("""() => { const P = julaPakker(julaMs(), S.boat.pos, JULP.see), d = P.map(q => dist(q.p, S.boat.pos)); let lo = 1e9; for (const a of P) for (const b of P) if (a !== b) lo = Math.min(lo, dist(a.p, b.p)); return {n:P.length, near:Math.min(...d), lo, land:P.filter(q => isLandFar(q.p)).length}; }""")
            check(3 <= r['n'] <= 16 and r['near'] >= 3.5 and r['lo'] >= 6 and not r['land'], id + ': the parcels lie far apart, off the harbour and on the sea', r)
        for w, h in ((800, 1280), (1280, 800)):
            await pg.set_viewport_size({'width': w, 'height': h}); await pg.evaluate(AT, 'finnsnes')
            q = await pg.evaluate("""() => { const P = julaPakker(julaMs(), S.boat.pos, JULP.see).sort((a, b) => dist(a.p, S.boat.pos) - dist(b.p, S.boat.pos)); window._q = P[0]; view.cx = _q.p.x; view.cy = _q.p.y; view.z = 2; applyView(); renderDyn(); return {n:P.length, marks:document.querySelectorAll('.julpk').length}; }""")
            check(q['marks'] == q['n'], f'{w}x{h}: every one of them has its mark on the chart', q)
            await pg.wait_for_timeout(900)
            b = await pg.evaluate("""() => { let e = null; for (const g of document.querySelectorAll('.julpk')){ const r = g.getBoundingClientRect(); if (r.x > 0 && r.y > 0 && (!e || Math.hypot(r.x - innerWidth / 2, r.y - innerHeight / 2) < Math.hypot(e.x - innerWidth / 2, e.y - innerHeight / 2))) e = {x:r.x + r.width / 2, y:r.y + r.height / 2, w:r.width}; } return e; }""")
            await pg.mouse.click(b['x'] + 6, b['y'] + 5); await pg.wait_for_timeout(700)
            e = await pg.evaluate("""() => { const W = S.draft, l = W[W.length - 1]; return l ? {n:W.length, off:Math.round(dist(l, _q.p) * 1000)} : null; }""")
            check(e and e['off'] <= 1, f'{w}x{h}: a tap by the mark puts the route\'s end right at the parcel', [b, e])
            # far out, where a harbour is within a finger's width of the parcel; by hand, and with Autonav, which finds the way there
            for auto in (False, True):
                await pg.evaluate("a => { S.draft = []; LEIA_ARM = false; view.z = 0.3; view.cx = _q.p.x; view.cy = _q.p.y; applyView(); renderDyn(); if (a) leiaArm(true); }", auto); await pg.wait_for_timeout(900)
                c = await pg.evaluate("() => { const r = svg.getBoundingClientRect(), b = [...document.querySelectorAll('.julpk')].map(g => g.getBoundingClientRect()).map(q => ({x:q.x + q.width / 2, y:q.y + q.height / 2})); return b.sort((a, c) => Math.hypot(a.x - r.x - r.width / 2, a.y - r.y - r.height / 2) - Math.hypot(c.x - r.x - r.width / 2, c.y - r.y - r.height / 2))[0]; }")
                await pg.mouse.click(c['x'], c['y'])
                try: await pg.wait_for_function("() => S.draft.length", timeout=12000)
                except Exception: pass
                e = await pg.evaluate("() => { const l = S.draft[S.draft.length - 1]; return l ? {n:S.draft.length, port:l.port, off:Math.round(dist(l, _q.p) * 1000), toast:document.getElementById('toast').textContent} : null; }")
                check(e and e['off'] <= (60 if auto else 1) and not e['port'], f'{w}x{h}: far out too, ' + ('with Autonav' if auto else 'by hand'), [c, e])
        # she comes to it: aboard once; the radio has said it; three a trip
        r = await pg.evaluate("""async () => { const b = S.boat, kr = S.cash, wait = ms => new Promise(r => setTimeout(r, ms)), go = p => { b.port = null; b.status = 'idle'; b.v = 0; b.pos = {x:p.x, y:p.y}; }; S.plan = null; b.ice = 0; const ice = b.ice, fuel = b.fuel = 20, o = {};
          go({x:_q.p.x - 0.5, y:_q.p.y}); await wait(1500); o.far = (S.jul && S.jul.p || []).length; go({x:_q.p.x - 0.01, y:_q.p.y}); await wait(1500); o.one = (S.jul.p || []).slice(); o.toast = document.getElementById('toast').textContent; await wait(1500); o.still = S.jul.p.length;
          const L = julaPakker(julaMs(), b.pos, 60); for (const q of L.slice(0, 4)){ go(q.p); await wait(1300); } o.max = S.jul.p.length; renderDyn(); o.marks = document.querySelectorAll('.julpk').length; o.kr = S.cash - kr; o.got = b.ice > ice || b.fuel > fuel; o.saved = JSON.stringify(JSON.parse(localStorage.getItem(KEY))).includes('"jul":'); return o; }""")
        check(r['far'] == 0 and r['one'] == [await pg.evaluate("_q.id")] and r['still'] == 1 and '🎁' in r['toast'], 'half a kilometre off nothing; by it, it comes aboard, once', r)
        check(r['max'] == 3 and r['marks'] == 0 and r['got'] and r['kr'] == 0 and r['saved'], 'at most three a trip, then the marks are gone; the gift is aboard, no money, and it is in the save', r)
        # the page asleep, and a hop: what lay on the way is taken too, at the time it lay there. A parcel in the middle of a route of 6 km, played by
        # playMinutes (the screen off), by the tick's own minutes (asleep a little while) and by hopDo (a hop past it); a route broken off gives nothing
        w = await pg.evaluate("""async () => { const b = S.boat, wait = ms => new Promise(r => setTimeout(r, ms)), o = {}, has = () => (S.jul && S.jul.p || []).includes(_q.id);
          const rute = async (fra = 1.5) => { CATCH_LEFT = 0; S.plan = null; delete S.jul; b.port = null; b.status = 'idle'; b.fuel = 20; b.v = 0; b.dyn = null; b.pos = {x:_q.p.x - fra, y:_q.p.y}; S.trail = [{x:b.pos.x, y:b.pos.y, port:null}]; await wait(1300); S.jul = {r:julaTur()}; S.plan = {wps:[{..._q.p, port:null, fish:0}, {x:_q.p.x + 1.5, y:_q.p.y + 0.4, port:null, fish:0}], idx:0, speed:6}; b.status = 'sailing'; };
          const n0 = () => S.log.filter(l => /Pakke fra nissen/.test(l.no || '')).length;
          await rute(); let k = n0(); playMinutes(60, true); o.borte = has(); o.logg = n0() - k; o.forbi = dist(b.pos, _q.p) > 0.5;
          await rute(0.15); lastWall = Date.now() - 95000; tick(); o.sov = has(); o.sovforbi = b.pos.x - _q.p.x > 0.08;
          await rute(); await wait(1200); const q = hopRun(); hopDo(q); await wait(1300); o.hopp = has(); o.hoppforbi = dist(b.pos, _q.p) > 1;
          await rute(); await wait(1200); S.plan = null; b.status = 'idle'; await wait(1300); o.avbrutt = has();
          return o; }""")
        check(w['borte'] and w['logg'] == 1 and w['forbi'], 'the screen off while she sails over it: the parcel is aboard, and the log says it', w)
        check(w['sov'] and w['sovforbi'], 'the page asleep for a minute and a half: the same', w)
        check(w['hopp'] and w['hoppforbi'], 'a hop past it: the same', w)
        check(not w['avbrutt'], 'a route broken off before it gives nothing', w)
        # the nisse: the day's gift once; the hats
        await pg.evaluate("() => { delete S.jul; S.plan = null; S.boat.status = 'idle'; }")
        n = await pg.evaluate("""() => { const f = portById('finnsnes').p, U = julaHavn(f), N = julaNisse(U.id, {x:U.o[0] / 1000, y:U.o[1] / 1000}), a = JULUI.found(N), M = julaNisse(U.id, {x:U.o[0] / 1000, y:U.o[1] / 1000}), b = JULUI.found(M); return {k:N.k, a, b, n:S.jul.n, found:M.found, toast:document.getElementById('toast').textContent}; }""")
        check(n['a'] and n['b'] and n['n'] == 1 and n['found'] and 'I morgen' in n['toast'], 'the nisse: a gift, and a second tap the same day only says when he moves', n)
        await pg.evaluate("() => WARD.open()"); await pg.wait_for_timeout(500); await pg.evaluate("() => [...document.querySelectorAll('.wd-tab')].find(q => /Hatt/.test(q.textContent)).click()")
        await pg.click('[data-wd=jlue][data-v="0"]'); off = await pg.evaluate("[S.settings.jlue, julaLook(lookMe()).ht === lookMe().ht]"); await pg.click('[data-wd=jlue][data-v="1"]'); on = await pg.evaluate("['jlue' in S.settings, julaLook(lookMe()).ht, lookMe().ht !== 'nisse']")
        check(off == [False, True] and on == [False, 'nisse', True], 'the red hats off and on in the wardrobe, your own hat untouched', [off, on]); await pg.click('[data-wd=cancel]')
        print('sidefeil', errs); check(not errs, 'no page errors', errs)
        # the tests' own bw0: none of it
        pg = await (await br.new_context(viewport={'width': 1280, 'height': 800})).new_page(); await boot(pg); await pg.evaluate("() => { if (G3.isActive()) G3.show(false); }"); await pg.evaluate(AT, 'finnsnes')
        z = await pg.evaluate("() => { renderDyn(); return [julaPakker(julaMs(), S.boat.pos, 40).length, document.querySelectorAll('.julpk').length, julaLook(lookMe()).ht === lookMe().ht]; }"); check(z == [0, 0, True], 'bw0: no parcels, no hats', z)
        await br.close(); print('FERDIG', len([o for o in OUT if o]), 'av', len(OUT))
asyncio.run(main())
