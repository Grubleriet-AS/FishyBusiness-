# More gear than the plan was made with (tilbakemelding #1125, 30.12.2026): a line plan made with five tubs, then thirteen more bought. The
# fields kept their numbers from when the plan was made, so she set five of eighteen for good, also after Pause and Start. Without 3D. Off
# Andøya, and by Karmøy, Bodø and Hammerfest: A the plan with five; B the page says so while it runs and the running plan is not touched;
# C paused with the line in the sea: Start keeps the fields; D with the gear aboard Start shares out all she owns, and she sets them; E a
# Start more changes nothing, and nor do fewer tubs. F: a ring with one spot only is not made anew every time. Pots the same. Nets are the
# player's choice (06k-plan3.js plan3Grown, D4-1b): the page says so, and Start keeps the fields. Two days are played at Andøya only.
import asyncio, json
from playwright.async_api import async_playwright
from _env import boot
from driftsplan2test import D2
ok = lambda c: 'OK  ' if c else 'FEIL'

JS = """(async ([la, lo, kind, n0, n1, vt, play]) => { D2.reset(1); const near = natP(la, lo), M = PORTS.filter(q => q.mottak).sort((a, b) => dist(a.p, near) - dist(b.p, near))[0];
  D2.boat(vt, 2, true, M.id); await mapNeed(M.p, 14); await mapNeed(near, 14); const own = n => { D2.gear(kind, n); S.pgear.kits.n = 6; S.pgear.shore = []; S.jobs = []; }; own(n0);
  const rig = kind === 'teine' ? 'teiner' : kind, pick = kind === 'line' ? {lk:'hyse', bait:'makrell'} : kind === 'teine' ? {bait:'makrell'} : {}, R = {M:M.name};
  // the ring: the first by the point with water enough for the gear
  let C = null; for (let r = 0; r < 12 && !C; r += 1) for (let a = 0; a < 12 && !C; a++){ const q = {x:near.x + r * Math.sin(a * 0.52), y:near.y - r * Math.cos(a * 0.52)}; const t = plan3New(q, rig, pick); let k = 0; try { k = plan3Spots(t).length; } catch (e){} if (k >= 25) C = q; }
  if (!C) return Object.assign(R, {err:'no ring'});
  const o = S.ops = plan3New(C, rig, pick), F = () => o.places.filter(q => q.k === 'felt').map(q => q.n);
  // two days as the game plays the time away (playMinutes, ui/08-actions.js): it waits for a way being looked for, the plan's, Autonav's round
  // shallow water and the skipper's. Without that a busy machine left her lying from 08:21 to the end of the second day (31.12.2026)
  const away = async n => { const busy = () => sailWaiting() || drWaiting() || styrWaiting(), R = Math.random; for (let i = 0; i < n; i++){ DYN.on = false; step(); if (busy()){ Math.random = () => crypto.getRandomValues(new Uint32Array(1))[0] / 4294967296; while (busy()) await new Promise(q => setTimeout(q, 5)); Math.random = R; } } };
  const start = async () => { o.err = null; PLAN2UI.act('p2-start', {}); for (let i = 0; i < 900 && !o.on && !o.err; i++) await new Promise(q => setTimeout(q, 100)); return o.err; };
  const said = () => /Planen ble laget for/.test(PLAN2UI.page());
  R.err = await start(); if (R.err) return R; R.A = F(); R.A1 = said();
  own(n1); const j0 = JSON.stringify(o); R.B = said(); R.B1 = JSON.stringify(o) === j0;
  plan2Pause(o); S.sets = [{id:'zz', vid:S.cur, kind, lk:'hyse', n:1, tSet:S.t, a:{...C}, b:{x:C.x + 0.5, y:C.y}, acc:{}}]; if (kind === 'line') S.pgear.lines.hyse.n--; await start(); R.C = F(); plan2Pause(o); S.sets = []; own(n1);
  R.D0 = said(); R.err = await start(); R.D = F(); R.D1 = said();
  if (play){ const k0 = S.log.length, w0 = [windAt, hsAt, hsWork]; windAt = () => 4; hsAt = () => 0.6; hsWork = () => 0.6; try { await away(2880); } finally { [windAt, hsAt, hsWork] = w0; }   // (calm: the sea of that day was 2.6 m, over the plan's limit, and she went home)
    R.set = S.log.slice(k0).map(e => /^Satte (\\d+) stamp/.exec(e.no || '')).filter(Boolean).reduce((a, m) => a + +m[1], 0); R.lim = !!fjordLimits(C); }
  if (o.on) plan2Pause(o); S.sets = []; own(n1); const ids = JSON.stringify(o.places.map(q => q.id)); await start(); R.E = JSON.stringify(o.places.map(q => q.id)) === ids;
  plan2Pause(o); own(n0); await start(); R.E1 = JSON.stringify(o.places.map(q => q.id)) === ids; plan2Pause(o);
  // one spot in the ring: one field, and the kept candidates say there is no room for more
  own(n1); const s1 = plan3Split(o).n; o.places = o.places.slice(0, 1); o.places[0].n = s1[0]; o.sok.cand = o.sok.cand.slice(0, 1); R.F = said();
  return R; })"""

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        pg = await (await b.new_context(viewport={'width': 1100, 'height': 800})).new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg)
        await pg.evaluate(D2)
        await pg.evaluate("lifeDay = () => {}; lifeInjury = () => {};")
        for name, a in (('Andøya', [69.22, 15.75, 'line', 5, 18, 'plastsjark', True]), ('Karmøy', [59.3, 5.0, 'line', 5, 18, 'plastsjark', False]), ('Bodø', [67.3, 14.1, 'line', 5, 18, 'plastsjark', False]),
                        ('Hammerfest', [70.75, 23.4, 'line', 8, 16, 'plastsjark', False]), ('Andøya', [69.22, 15.75, 'garn', 12, 24, 'plastsjark', False]), ('Andøya', [69.22, 15.75, 'teine', 4, 12, 'sjarkny', False])):
            r = await pg.evaluate(JS, a); w = name + ' ' + a[2]
            print(w, json.dumps(r, ensure_ascii=False)[:900])
            if r.get('err'): print('FEIL', w, r['err']); continue
            print(ok(sum(r['A']) == a[3] and not r['A1']), w, 'A made with', a[3], r['A'])
            print(ok(r['B'] and r['B1']), w, 'B more bought: the page says so, and the running plan is not touched')
            print(ok(r['C'] == r['A']), w, 'C with gear in the sea Start keeps the fields')
            if a[2] == 'garn': print(ok(r['D0'] and r['D'] == r['A'] and r['D1']), w, 'D nets: Start keeps the fields, and the page still says there is more', r['D'])
            else: print(ok(r['D0'] and sum(r['D']) == a[4] and not r['D1']), w, 'D Start shares out all of', a[4], r['D'])
            if a[6]: print(ok(r['set'] >= (a[3] if r['lim'] else a[4])), w, 'D set in two days:', r['set'], '(inside the fjord line, 5 000 hooks a day)' if r['lim'] else '')
            print(ok(r['E'] and r['E1']), w, 'E another Start, or fewer, leaves the plan as it is')
            print(ok(not r['F']), w, 'F a ring with one spot is not grown')
        print('sidefeil:', errs)
        await b.close()

asyncio.run(main())
