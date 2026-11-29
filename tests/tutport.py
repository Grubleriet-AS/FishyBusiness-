"""«Første tur» with the boat moored in a harbour on the way (tilbakemelding #222, 29.11.2026): the rescue boat tows to the nearest
yard (core/05-vessels.js rescue, the first tow free with the catch kept), and a start that finds the route over land moves the boat to
the nearest harbour (ui/11-boot.js). The guide then waited for the boat on the grounds or for the fishing to end at sea, while the chart
and «Kast loss» were shut on those steps: the boat lay in the harbour, and the player could neither make a route nor cast off. Checks:
towed in before the first fish, the guide leads to a route out to the grounds, and «Kast loss» is let through once it is made; towed in
with the catch, the guide leads to the route in to the plant, and «Kast loss» is let through once it ends there; and the ordinary
steps still stand (at home before the first cast-off, and at the plant's quay with the catch). Senja (the tests' game, Finnsnes as home
and its yard, the catch to Botnhamn). LITE. Prints OK or FEIL per check."""
from _env import GAME, boot
import asyncio, json
from playwright.async_api import async_playwright


def check(ok, what, extra=''):
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + json.dumps(extra, ensure_ascii=False, default=str)[:400]) if extra != '' else ''))


# a new game, the first trip done up to the step given, the boat moored in harbour pid (main quay), kg of catch aboard
SETUP = """((upto, pid, kg) => { const ids = TSTEPS.map(s => s.id), m = {}; for (const id of ids.slice(0, ids.indexOf(upto) + 1)) m[id] = 1;
  S.tut = {v:2, m, catch:false, pAt:Date.now(), land:'botnhamn'}; const b = S.boat, pt = portById(pid);
  b.land = null; b.landQ = null; b.tutWait = 0; b.v = 0; b.shift = null; b.fueling = null; b.tow = null; S.plan = null; S.draft = []; draftForget(true);
  b.status = 'port'; b.port = pt.id; b.berth = 'main'; b.pos = {x:pt.p.x, y:pt.p.y}; b.moorT = S.t - 60; b.fishUntil = null;
  S.hold = kg ? [{sp:'torsk', kg, cls:'m', t:S.t}] : []; S.lastSale = null;
  if (DOCK.page) DOCK.close(); PHONE.show(false); tutUpdate(); const st = tutStep(), T = st && tutTip(st);
  return {step:st && st.id, drift:tutAdrift(), el:T && T.el ? (T.el.id || T.el.className) : null, tip:T && T.no, wp:tutAllow('waypoint')}; })"""


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--disable-gpu-compositing'])
        ctx = await br.new_context(viewport={'width': 1100, 'height': 800}); pg = await ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg, GAME); await pg.wait_for_timeout(600)
        yard = await pg.evaluate("(() => { const y = nearestYard(tutField().p); return y && y.id !== tutLand() ? y.id : null; })()")
        check(bool(yard), 'the nearest yard to the grounds is not the plant (Finnsnes, also the home harbour of the tests\' game)', yard)
        if not yard:
            print('errors:', errs[:3]); await br.close(); return
        # 1. towed to the yard on the way out, before the first fish: the chart is let through, and the guide points at it
        a = await pg.evaluate(SETUP + "('cast1', %s, 0)" % json.dumps(yard))
        check(a['wp'] and a['drift'] == 'out' and a['el'], 'towed in before the first fish: the guide leads to a route out, and the chart may be used', a)
        b = await pg.evaluate("""(async () => { S.draft = []; draftForget(true); const g = tutField().p, ts = [], T0 = toast; toast = m => { ts.push(String(m)); };
          try { await leiaTo({x:g.x, y:g.y}); } catch (e){ ts.push(String(e && e.message)); }
          const k = tutFieldWp(S.draft); if (k >= 0) S.draft[k].fish = TUT_FISH_H; const start = tutAllow('start'); toast = T0;
          return {n:S.draft.length, field:k, start, why:tutStartWhy(), toasts:ts}; })()""")
        check(b['field'] >= 0 and b['start'] and not b['why'], 'from the yard, a route out to the ring with an hour of fishing, and «Kast loss» is let through', b)
        # 2. towed to the yard with the catch: the chart is let through for the route in to the plant
        c = await pg.evaluate(SETUP + "('deck', %s, 200)" % json.dumps(yard))
        check(c['wp'] and c['el'], 'towed in with the catch: the guide points at something there, and the chart may be used', c)
        d = await pg.evaluate("""(async () => { S.draft = []; draftForget(true); const q = portById('botnhamn').p, ts = [], T0 = toast; toast = m => { ts.push(String(m)); };
          try { await leiaTo({x:q.x, y:q.y}); } catch (e){ ts.push(String(e && e.message)); } const start = tutAllow('start'); toast = T0; const e = S.draft[S.draft.length - 1] || {};
          return {n:S.draft.length, port:e.port || null, start, why:tutStartWhy(), step:(tutStep() || {}).id, toasts:ts}; })()""")
        check(d['port'] == 'botnhamn' and d['start'] and not d['why'], 'from the yard, Autonav to the plant makes the route, and «Kast loss» is let through', d)
        # under way from the yard with that route (the plan as «Kast loss» leaves it): the guide says the boat is on her way to the plant
        g = await pg.evaluate("""(() => { const b = S.boat; S.plan = {wps:S.draft.map(w => ({...w})), idx:0, speed:6}; S.draft = []; b.status = 'sailing'; b.port = null; b.berth = null;
          const st = tutStep(), T = st && tutTip(st); return {step:st && st.id, drift:tutAdrift(), tip:T && T.no}; })()""")
        check(g['step'] == 'land' and not g['drift'], 'under way from the yard to the plant, the guide is on the landing (the boat on her way)', g)
        # 3. the ordinary steps stand: at home before the first cast-off, and at the plant's quay with the catch
        e = await pg.evaluate(SETUP + "('intro', S.home || HOME0, 0)")
        check(e['step'] == 'gps' and not e['drift'], 'at home before the first cast-off, the guide is on its own step', e)
        f = await pg.evaluate(SETUP + "('cast2', 'botnhamn', 200)")
        check(f['step'] == 'land' and not f['drift'] and not f['wp'], 'at the plant\'s quay with the catch, the guide is on the landing', f)
        print('errors:', errs[:3]); await br.close()

asyncio.run(main())
