"""Santa's parcels stay on the chart till the next trip (discord:31): one that has been on it is not gone because the boat has sailed more than
JULP.see km from it (a way round the land, or on to another parcel first), not after a reload either; what is taken goes, a boat moved by hand sees only
what is near her, and the next trip's take over. Chart only, no 3D; three places along the coast."""
import asyncio
from playwright.async_api import async_playwright
from _env import *
OUT = []
def check(ok, msg, got=None):
    OUT.append(ok); print(('OK ' if ok else 'FEIL ') + msg + ('' if ok else '  ' + str(got)), flush=True)
JUL = GAME.replace(',bw0', '') + '#jul=2412-1910'
AT = """id => { const b = S.boat, q = portById(id); b.port = id; b.status = 'port'; b.berth = 'main'; b.v = 0; b.pos = {x:q.p.x, y:q.p.y}; S.plan = null; S.draft = []; S.trail = [{x:q.p.x, y:q.p.y, port:id}]; delete S.jul; }"""
MARKS = "() => { renderDyn(); return document.querySelectorAll('.julpk').length; }"
# on her way to the parcel furthest off from the one she is to pass first: she is set down there on the leg, as the time would have brought her
SAIL = """() => { const b = S.boat, P = julaPakker(julaMs(), b.pos, JULP.see); let A = null, m = 0; for (const a of P) for (const c of P) if (dist(a.p, c.p) > m){ m = dist(a.p, c.p); A = a; }
  window._n0 = P.length; b.port = null; b.status = 'sailing'; b.fuel = 20; b.dyn = null; S.plan = {wps:[{x:A.p.x, y:A.p.y}, {x:A.p.x + 0.2, y:A.p.y}], idx:0}; return {n:P.length, m, id:A.id, p:A.p}; }"""
async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--disable-gpu-compositing']); errs = []
        pg = await (await br.new_context(viewport={'width': 800, 'height': 1280})).new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.add_init_script("addEventListener('DOMContentLoaded', () => { JUL.off = true; })")
        await boot(pg, JUL); await pg.evaluate("() => { if (G3.isActive()) G3.show(false); }")
        for id in ('mVA2', 'mST343', 'finnsnes'):
            await pg.evaluate(AT, id); n = await pg.evaluate(MARKS); await pg.wait_for_timeout(1300)
            a = await pg.evaluate(SAIL); check(a['n'] == n and a['m'] > 41, id + ': the parcels round the harbour are on the chart', [n, a])
            await pg.wait_for_timeout(1300)
            r = await pg.evaluate("""q => { S.boat.pos = {x:q.p.x + 0.15, y:q.p.y}; renderDyn(); return {marks:document.querySelectorAll('.julpk').length, near:julaPakker(julaMs(), S.boat.pos, JULP.see).length}; }""", a)
            await pg.wait_for_timeout(1300)
            s = await pg.evaluate("""() => { const L = julaPakker(julaMs(), portById('%s').p, JULP.see), M = [...document.querySelectorAll('.julpk rect')].map(e => ({x:+e.getAttribute('x') + e.getAttribute('width') / 2, y:+e.getAttribute('y') + e.getAttribute('height') / 2}));
              return {left:L.length, gone:L.filter(q => !M.some(m => dist(m, q.p) < 0.01)).map(q => [q.id, Math.round(dist(q.p, S.boat.pos))]), got:julaHar(0).length}; }""" % id)
            check(s['left'] >= a['n'] - 1 and not s['gone'], id + ': at the first one, the others are on the chart still, also over 40 km off', [r, s])
        # the page loaded again on the way
        await pg.evaluate("() => { const b = S.boat; b.status = 'idle'; b.v = 0; S.plan = null; save(); }"); await pg.reload(); await pg.wait_for_function("() => typeof SIMREADY !== 'undefined' && SIMREADY && S && S.boat", timeout=120000)
        await pg.evaluate("() => { if (G3.isActive()) G3.show(false); }"); await pg.wait_for_timeout(1500)
        s = await pg.evaluate("""() => { renderDyn(); const L = julaPakker(julaMs(), portById('finnsnes').p, JULP.see); return {left:L.length, far:L.filter(q => dist(q.p, S.boat.pos) > JULP.see).length, gone:L.filter(q => !JULUI.tap(q.p, 0.01)).length}; }""")
        check(s['far'] > 0 and not s['gone'], 'loaded again: still there, and a tap finds them', s)
        z = await pg.evaluate("""() => { S.jul = {i:0, p:['a', 'b', 'c']}; renderDyn(); return document.querySelectorAll('.julpk').length; }"""); check(z == 0, 'three taken: none left for you', z)
        await pg.evaluate(AT, 'mVA2'); z = await pg.evaluate("() => { renderDyn(); return [document.querySelectorAll('.julpk').length, julaPakker(julaMs(), S.boat.pos, JULP.see).length]; }"); check(z[0] == z[1] > 0, 'a boat moved by hand: only those near her', z)
        z = await pg.evaluate("""() => { JULA.at = JULA.trips[1].ms + 200e3; JULA.at0 = Date.now(); renderDyn(); return [document.querySelectorAll('.julpk').length, julaPakker(julaMs(), S.boat.pos, JULP.see).length]; }"""); check(z[0] == z[1] > 0, 'after the next trip: only its own', z)
        print('sidefeil', errs); check(not errs, 'no page errors', errs)
        await br.close(); print('FERDIG', len([o for o in OUT if o]), 'av', len(OUT))
asyncio.run(main())
