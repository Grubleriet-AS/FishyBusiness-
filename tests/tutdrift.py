"""«Første tur» with the boat lying still at sea without a route (ui/07b-first-trip.js tutAdrift; Jonas 05.10.2026: «Båten stoppet midt
i ruta og nå kommer jeg ingen vei fordi jeg er låst i tutorialen og kan ikke lage ny rute til botnhamn»): on the way in to the plant
and on the way out to the grounds the guide leads to a new route and lets the chart and «Kast loss» through, and not while the boat
sails. Prints OK or FEIL per check."""
from _env import GAME, boot
import asyncio, json
from playwright.async_api import async_playwright


def check(ok, what, extra=''):
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + json.dumps(extra, ensure_ascii=False, default=str)[:400]) if extra != '' else ''))


SETUP = """(upto => { const ids = TSTEPS.map(s => s.id), m = {}; for (const id of ids.slice(0, ids.indexOf(upto) + 1)) m[id] = 1;
  S.tut = {v:2, m, catch:false, pAt:Date.now()}; const b = S.boat, g = tutField().p;
  b.status = 'idle'; b.port = null; b.land = null; b.tutWait = 0; b.v = 0; b.pos = {x:g.x + 0.3, y:g.y + 0.3}; S.plan = null; S.draft = []; S.hold = upto === 'cast1' ? [] : S.hold;
  if (upto === 'cast2') S.hold = [{sp:'torsk', kg:300, cls:'m', t:S.t}]; tutUpdate(); })"""
STATE = """(() => { const st = tutStep(), T = st && tutTip(st); return {drift:tutAdrift(), step:st && st.id, el:T && T.el ? (T.el.id || T.el.className) : null, noOk:!!(T && T.noOk),
  tip:T && T.no, okShown:!$('tipOk').hidden, wp:tutAllow('waypoint'), start:tutAllow('start')}; })()"""


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--disable-gpu-compositing'])
        ctx = await br.new_context(viewport={'width': 1100, 'height': 800}); pg = await ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg, GAME + '#notut'); await pg.wait_for_timeout(600)
        # 1. on the way in, stopped: the guide goes back to making the route to the plant
        await pg.evaluate(SETUP + "('cast2')"); await pg.wait_for_timeout(300)
        a = await pg.evaluate(STATE)
        check(a['drift'] == 'in' and a['el'] == 'miniPlot' and a['noOk'] and not a['okShown'] and 'på nytt' in (a['tip'] or '') and a['wp'] and not a['start'],
              'stopped on the way in: the guide points to the chart plotter for a new route, the chart may be used, «Kast loss» waits for a route to the plant', a)
        b = await pg.evaluate("(() => { const q = portById(tutLand()).p; S.draft = [{x:S.boat.pos.x + 0.2, y:S.boat.pos.y + 0.2}, {x:q.x, y:q.y, port:tutLand()}]; return {start:tutAllow('start')}; })()")
        check(b['start'], 'with a route ending at the plant, «Kast loss» is let through', b)
        c = await pg.evaluate("(() => { S.plan = {wps:S.draft.slice(), idx:0}; S.boat.status = 'sailing'; return {drift:tutAdrift(), wp:tutAllow('waypoint')}; })()")
        check(c['drift'] is None and not c['wp'], 'sailing again: the guide goes on as before', c)
        # 2. on the way out, stopped before the grounds
        await pg.evaluate(SETUP + "('cast1')"); await pg.wait_for_timeout(300)
        d = await pg.evaluate(STATE)
        check(d['drift'] == 'out' and d['el'] == 'miniPlot' and d['wp'] and not d['start'], 'stopped on the way out: a new route to the grounds may be made', d)
        e = await pg.evaluate("(() => { const g = tutField().p; S.draft = [{x:g.x, y:g.y, fish:2}]; return {start:tutAllow('start')}; })()")
        check(e['start'], 'with a point in the ring and 2 hours of fishing, «Kast loss» is let through', e)
        # 3. an upright phone with the route panel shut (issue #935): the ring stands on the chart's play button, which casts off, on the
        # way in (cast2) and lying still on the way out; with the panel's own button below the screen's edge the tip lay there too
        await pg.set_viewport_size({'width': 390, 'height': 844}); await pg.wait_for_timeout(300)
        PHONE = """(() => { setBodyView(false); renderRouteTools(); document.body.classList.remove('drawer'); tutUpdate(); return 1; })()"""
        RING = """(() => { tutUpdate(); const r = $('tutRing').getBoundingClientRect(), t = $('tip').getBoundingClientRect(), p = $('rPlay').getBoundingClientRect();
          return {step:tutCur && tutCur.st.id, drift:tutAdrift(), el:tutCur && tutCur.T0.el && (tutCur.T0.el.id || tutCur.T0.el.dataset.act), up:document.body.classList.contains('drawer'),
            ring:!$('tutRing').hidden && r.top >= 0 && r.bottom <= innerHeight, tip:!$('tip').hidden && t.top >= 0 && t.bottom <= innerHeight, txt:$('tipText').textContent.slice(0, 40),
            onPlay:r.left <= p.left && r.right >= p.right && r.top <= p.top && r.bottom >= p.bottom}; })()"""
        CAST = "(() => ({plan:!!S.plan, st:S.boat.status}))()"
        # (the straight line from the grounds to the plant crosses land, and the guide then rightly points at undo: the leg is let pass here,
        # as guesttest does, and put back after the cast-off)
        await pg.evaluate("(() => { const e0 = window.__est = estimate; estimate = (...q) => Object.assign({}, e0(...q), {bad:-1, fuel:0}); })()")
        await pg.evaluate(SETUP + "('route2')"); await pg.evaluate("(() => { const b = S.boat, q = portById(tutLand()).p; S.hold = [{sp:'torsk', kg:300, cls:'m', t:S.t}]; S.draft = [{x:b.pos.x + 0.2, y:b.pos.y + 0.2}, {x:q.x, y:q.y, port:tutLand()}]; })()")
        await pg.evaluate(PHONE); await pg.wait_for_timeout(600); f = await pg.evaluate(RING)
        check(f['step'] == 'cast2' and f['drift'] is None and f['el'] == 'rPlay' and not f['up'] and f['ring'] and f['tip'] and f['onPlay'] and '▶' in f['txt'],
              'issue #935, on the way in on an upright phone with the route panel shut: the whole tip and ring stand on the play button', f)
        await pg.click('#rPlay', timeout=5000); await pg.wait_for_timeout(400); g = await pg.evaluate(CAST)
        check(g['plan'] and g['st'] != 'idle', 'issue #935: the play button the ring stands on casts off for the plant', g)
        await pg.evaluate("estimate = window.__est")
        await pg.evaluate(SETUP + "('cast1')"); await pg.evaluate("(() => { const g = tutField().p; S.draft = [{x:g.x, y:g.y, fish:2}]; })()")
        await pg.evaluate(PHONE); await pg.wait_for_timeout(600); h = await pg.evaluate(RING)
        check(h['drift'] == 'out' and h['el'] == 'rPlay' and not h['up'] and h['ring'] and h['tip'] and h['onPlay'],
              'issue #935, lying still on the way out on an upright phone with the route panel shut: the whole tip and ring stand on the play button', h)
        await pg.click('#rPlay', timeout=5000); await pg.wait_for_timeout(400); k = await pg.evaluate(CAST)
        check(k['plan'] and k['st'] != 'idle', 'issue #935: the play button casts off for the grounds again', k)
        print('errors:', errs[:3]); await br.close()

asyncio.run(main())
