"""Your own eyes on deck (steg 299, FP1, Jonas 26.12.2026; view3d/24-cinema.js OWN, ui/10zb-egneoyne.js), on the havsjark:
the camera button has its third stop only for one with the Admin app's switch on; the view alone changes neither who works where nor
your own job; a tap on a station's sign (a touch) walks you there and gives you the job, a second tap gives it back, and so does
leaving the view; at every station, in five directions, the eye is where the head of your figure is, the head is drawn away (and
nobody else's is), no wall of the boat is between the head and the near plane, and no one else's head is in the eye; every job
can be reached by a button of at least 48 px that nothing covers, in 800x1280 and 1280x800.
Seen red 26.12.2026 on the build where the eye stood at a fixed height over the feet. Prints OK or FEIL.
python3 tests/egneoyne.py [part ...]: knapp jig line teiner land (all of them without arguments)."""
from _env import boot, GAME3D_MIN, OUT
import asyncio, json, os, sys
from playwright.async_api import async_playwright
import ombord

bad = 0


def check(ok, what, extra=''):
    global bad
    bad += not ok
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + str(extra)) if extra != '' else ''), flush=True)


DIRS = (('ahead', 0, None), ('down', 0, -1.2), ('port', 1.5, -0.2), ('starboard', -1.5, -0.2), ('back', 3.1, -0.2))
# the poses the figures get in a frame: how many have the head drawn away (figPose is one of the page's, so it can be listened to)
SPY = """(() => { const f = figPose, L = window.OE_P = []; window.figPose = function(){ const r = f.apply(null, arguments); r.sk0 = arguments[0]; L.push(r); if (L.length > 60) L.shift(); return r; };
  window.OE_HEADS = () => { const o = {gone:0, there:0}; for (const r of L){ const b = r.sk0.ix.head * 12, n = Math.hypot(r.M[b], r.M[b + 1], r.M[b + 2]); if (n < 1e-6) o.gone++; else o.there++; } L.length = 0; return o; }; })()"""
# what the eye is and what is round it, in the boat's frame
LOOK = """(() => { const O = G3._debug.own, a = CREW3D.visible().find(a => a.me), c = G3._debug.cam; if (!O.p || !a) return null;
  const e = O.p.p, y = O.p.yaw, N = [O.e[0], O.e[1] + O.UP, O.e[2]], F = [Math.sin(y) * Math.cos(c.hp), Math.sin(c.hp), -Math.cos(y) * Math.cos(c.hp)], R = [Math.cos(y), 0, Math.sin(y)], U = [-Math.sin(y) * Math.sin(c.hp), Math.cos(c.hp), Math.cos(y) * Math.sin(c.hp)];
  let clear = CREW3D.clearLine(N, e); for (const [i, k] of [[0, 0], [1, 1], [-1, 1], [1, -1], [-1, -1]]) clear = clear && CREW3D.clearLine(e, e.map((v, q) => v + F[q] * 0.1 + R[q] * i * 0.09 + U[q] * k * 0.07));
  const other = Math.min(9, ...O.heads.map(h => Math.hypot(h[0] - e[0], h[1] + O.UP - e[1], h[2] - e[2])));
  return {st:a.st, heads:O.heads.length, task:a.task, mode:a.mode, joint:!!O.u, off:O.u ? +Math.hypot(O.u[0] - O.e[0], O.u[1] - O.e[1], O.u[2] - O.e[2]).toFixed(3) : null, high:+(O.e[1] - a.y).toFixed(2), clear, other:+other.toFixed(2)}; })()"""
# a head 15 cm from yours, on the side asked for (rad from ahead): two who bend over the same fish come that near. With OE_C one more 25 cm away on the other side
NEAR = """(() => { const O = G3._debug.own; let A = O.hs; window.OE_B = window.OE_C = null; const at = f => ({enumerable:true, get:f}), head = (r, turn) => Object.defineProperties({}, {0:at(() => O.e[0] + Math.sin(OE_B + turn) * r), 1:at(() => O.e[1]), 2:at(() => O.e[2] - Math.cos(OE_B + turn) * r)}), H = head(0.15, 0), H2 = head(0.25, Math.PI);
  Object.defineProperty(O, 'hs', {configurable:true, get:() => A, set:v => { A = v; if (OE_B != null){ A.push(H); if (OE_C) A.push(H2); } }}); })()"""
# the row: for each station what the finger meets, its own button or what covers it. And the signs on deck now (48 px; one moved a part of a pixel measures 47.99997)
SIGNS = """(() => { const o = {}, of = b => { const r = b.getBoundingClientRect(), t = b.hidden ? null : document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
    return t === b && r.width >= 47.9 && r.height >= 47.9 && r.left >= 0 && r.right <= innerWidth && r.top >= 0 && r.bottom <= innerHeight ? 'ok' : b.hidden ? 'hidden' : [Math.round(r.left), Math.round(r.top), Math.round(r.width), Math.round(r.height), t && (t.id || t.className || t.tagName)].join(); };
  for (const k of WORK.posts()) o[k] = of(document.querySelector('.oe-row button[data-st=' + k + ']')); for (const b of document.querySelectorAll('#ownEyes > button')) if (!b.hidden) o['deck ' + b.dataset.st] = of(b); return o; })()"""
# in the same moment (the clock and the fish go on): who does what and the whole save, in the view and out of it and in it again
SAME = """(() => { const who = () => JSON.stringify(workAssign().map(p => [p.c ? p.c.id : 0, p.st])), all = () => JSON.stringify(S), own = G3.isOwn(), a = [who(), all()]; if (own) G3.setHelm(false); else G3.setOwn(true); OWNEYES.tick();
  const b = [who(), all()]; if (own) G3.setOwn(true); else G3.setHelm(false); OWNEYES.tick(); const c = [who(), all()]; return [a[0] === b[0] && b[0] === c[0], a[1] === b[1] && b[1] === c[1], a[0]]; })()"""
# her walk, wound on (0.05 s a step) until she stands at the station
THERE = """k => { let n = 0; const at = () => { const a = CREW3D.visible().find(a => a.me); return !!a && a.st === k && a.mode === 'at' && a.cell === a.goal.k && a.task !== 'door'; }; while (n < 1600 && !at()){ CREW3D.tick(0.05); n++; } return at(); }"""
# at the quay with the crew's own jobs in the queue: baiting, stripping, mending and new hooks
LAND = """(() => { const b = S.boat; QUAY('husoy'); S.jobs = [{kind:'egn', n:2, h:1.5}, {kind:'strip', n:2, h:1.5}, {kind:'mend', nid:1, h:2}, {kind:'hk', lk:'torsk', h:1}].map(j => Object.assign({no:j.kind, en:j.kind}, j)); CREW3D.reset(); CREW3D._st.ctxT = -1e9; })()"""


async def main():
    parts = sys.argv[1:] or ['knapp', 'jig', 'line', 'teiner', 'land']
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        pg = await br.new_page(viewport={'width': 1280, 'height': 800}, device_scale_factor=0.4, has_touch=True); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg, GAME3D_MIN); await pg.wait_for_function("G3.isActive()", timeout=90000); await pg.evaluate("t => glbWant(t)", 'sjark'); await pg.evaluate(SPY)
        cdp = await pg.context.new_cdp_session(pg)

        async def frames(n):
            n0 = await pg.evaluate("G3._debug.kitStat.n"); await pg.wait_for_function("n => G3._debug.kitStat.n >= n", arg=n0 + n, timeout=90000)

        async def tap(sel):
            r = await pg.evaluate("s => { const r = document.querySelector(s).getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; }", sel)
            await cdp.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': r[0], 'y': r[1], 'id': 0}]}); await asyncio.sleep(0.05)
            await cdp.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []}); await asyncio.sleep(0.15)

        async def scene(fish, op):
            await pg.evaluate(ombord.BASE.replace('__GI__', '0'), ['sjark', fish, op])
            if op == 'land': await pg.evaluate(LAND)
            else: await pg.evaluate("(async (a) => { const [type, fish, op] = a, b = S.boat, V = VESSELS[type], g = GROUNDS[0].p; " + ombord.OPS[op][2] + " })", ['sjark', fish, op])
            await pg.evaluate("S.settings.hudMin = S.settings.plotMin = S.settings.hudOff = false; renderHud()"); await frames(4)

        async def eyes():
            await pg.evaluate("OWNEYES.allow(true); if (!G3.isOwn()){ G3.setHelm(true); OWNEYES.next(); }"); await frames(3)
            await pg.wait_for_function("(() => { const c = G3._debug.cam, o = G3._debug.own; return !G3.ownDeck() || Math.abs(c.hy) < 0.02 && (Math.abs(c.hp - o.HP) < 0.02 || Math.abs(c.hp - o.GO) < 0.02); })()", timeout=60000); await asyncio.sleep(0.8); await frames(1)   # (the look has settled)

        async def look(k):
            """at the station k: the five directions, and the signs of the others in each"""
            for name, hy, hp in DIRS:
                await pg.evaluate("([y, p]) => { const c = G3._debug.cam, o = G3._debug.own; o.auto = false; c.hy = y; c.hp = p == null ? o.HP : p; OE_HEADS(); }", [hy, hp]); await frames(2)
                q, h = await pg.evaluate(LOOK), await pg.evaluate("OE_HEADS()")
                check(bool(q) and q['joint'] and q['off'] < 0.15 and q['clear'] and q['other'] > 0.25 and h['gone'] > 0, '%s, looking %s: the eye is in the head, which is drawn away, and clear of the boat and the others' % (k, name), json.dumps([q, h]) if not q or not q['joint'] or q['off'] >= 0.15 or not q['clear'] or q['other'] <= 0.25 or not h['gone'] else '')
                await asyncio.sleep(0.8); await frames(1); s = await pg.evaluate(SIGNS); miss = {i: v for i, v in s.items() if v != 'ok'}
                if miss: check(False, '%s, looking %s: every job can be tapped, and so can the signs on deck' % (k, name), miss)

        async def take(k, sel=None):
            await pg.wait_for_function("k => WORK.has(k)", arg=k, timeout=60000)
            await tap((sel or '.oe-row button[data-st=%s]') % k); got = await pg.evaluate("myPost()"); there = await pg.evaluate(THERE, k); await frames(5)
            check(got == k and there, 'a tap on «%s»: the job is yours, and you walk there' % k, '' if got == k and there else [got, there, await pg.evaluate("JSON.stringify(CREW3D.agents().map(a => [a.me, a.st, a.mode, a.task]))")])

        if 'knapp' in parts:
            await scene('line', 'trekk'); H = "[G3.isHelm(), G3.isOwn()]"
            async def round3():
                o = [await pg.evaluate(H)]
                for _ in range(3): await tap('#camBtn'); o.append(await pg.evaluate(H))
                return o
            two = [[False, False], [True, False], [False, False], [True, False]]
            check(await round3() == two, 'without the switch the camera button has its two stops'); await tap('#camBtn')
            await pg.evaluate("OWNEYES.allow(true); window.OE_ADM = adminOk; window.adminOk = () => false"); check(await round3() == two, 'and with it, for one who is not an admin'); await tap('#camBtn')
            await pg.evaluate("window.adminOk = OE_ADM"); check(await round3() == [[False, False], [True, False], [False, True], [False, False]], 'with it: the boat, the bridge, your own eyes, the boat')
            check(await pg.evaluate("!JSON.stringify(S).match(/egneoyne|ownEyes|admEyes/i)"), 'the switch is not in the save')
            await eyes(); on = await pg.wait_for_function("G3.ownDeck() === CREW3D.visible().some(a => a.me && a.mode !== 'helm')", timeout=60000); q = await pg.evaluate("[myPost()].concat(" + SAME + ")"); check(bool(on) and q[:3] == [None, True, True], 'the view alone: the eye is on deck when you are, the same people at the same work, and nothing of it in the save', q)
            await take('haling'); await tap('#ownEyes .oe-me'); check(await pg.evaluate("myPost()") is None, 'a tap on the job you have gives it back')
            await tap('.oe-row button[data-st=kokk]'); q = await pg.evaluate("[myPost(), WORK.has('kokk'), document.getElementById('toast').textContent]"); check(q[:2] == [None, False] and 'Ikke noe arbeid her nå' in q[2], 'a tap on a job without work gives no order, and says so', q)
            q = await pg.evaluate("(() => { const m = S.meal; S.meal = {due:S.t + 5, cook:null, hist:[]}; OWNEYES.take('kokk'); const me = workAssign().find(p => !p.c), r = [myPost(), me.st]; OWNEYES.take('kokk'); S.meal = m; return r.concat(myPost()); })()"); check(q == ['kokk', 'kokk', None], 'and with a meal to cook the galley is yours', q)
            await take('blogg'); await tap('#camBtn'); q = await pg.evaluate("[myPost(), G3.isOwn(), document.getElementById('ownEyes').hidden]"); check(q == [None, False, True], 'leaving the view gives it back', q)
            q = await pg.evaluate(SAME); check(q[0] and q[1], 'and the work is shared as before', q)
            # the save, as a closed page leaves it with the view still on: never the job taken here, and always the choice from the Mannskap page
            SAVED = "[myPost(), JSON.parse(JSON.stringify(S)).myPost || null]"; await eyes(); q = []
            for k in ('haling', 'sloy'): await pg.evaluate("k => { const h = WORK.has; if (!h(k)) S.hold.push({sp:'torsk', cls:1, kg:90, n:30, bled:true, iced:false, hr:0, fresh:100, gut:false, hook:true}); OWNEYES.take(k); }", k); q.append(await pg.evaluate(SAVED))
            check(q == [['haling', None], ['sloy', None]], 'a job taken here is not in the save, gutting neither', q); await pg.evaluate("G3.setHelm(false); OWNEYES.tick()")
            await pg.evaluate("S.myPost = 'sloy'; OWNEYES.tick()"); await eyes(); await take('haling'); q = [await pg.evaluate(SAVED)]; await tap('#ownEyes .oe-me'); q.append(await pg.evaluate(SAVED)); await take('haling'); await pg.evaluate("G3.setHelm(false); OWNEYES.tick()"); q.append(await pg.evaluate(SAVED))
            check(q == [['haling', 'sloy'], ['sloy', 'sloy'], ['sloy', 'sloy']], '«Sløye selv» from the Mannskap page stays in the save while another job is taken here, and is back when it is given back or the view is left', q)
            # the other ways out of the view: the job never goes on without the row that gives it back, and the choice from the Mannskap page stands
            await eyes(); await take('haling'); await tap('#miniPlot'); await pg.wait_for_function("!G3.isActive()", timeout=20000); await asyncio.sleep(1.5); q = [await pg.evaluate(SAVED)]; await tap(await pg.evaluate("['#ecClose', '#plotClose'].find(i => document.querySelector(i).offsetWidth)")); await pg.wait_for_function("G3.isActive()", timeout=60000); await frames(3); q.append(await pg.evaluate(SAVED))
            check(q == [['sloy', 'sloy']] * 2, 'over to the chart: the job is given back, and it is not taken again on the way in', q)
            q = {k: await pg.evaluate("([a, b]) => { OWNEYES.tick(); if (myPost() !== 'haling') OWNEYES.take('haling'); const was = myPost(); window.OE_U = null; (0, eval)(a); OWNEYES.tick(); const r = [was, myPost(), S.myPost]; (0, eval)(b); OWNEYES.tick(); return r; }", v) for k, v in {
                'film': ["G3.kino(true)", "G3.kino(false)"], 'asleep': ["OE_U = S.sleep; S.sleep = {until:S.t + 60}", "S.sleep = OE_U"], 'by hand': ["OE_U = VESSELS[S.boat.type].hand; VESSELS[S.boat.type].hand = true", "VESSELS[S.boat.type].hand = OE_U"], 'ashore': ["OE_U = S.me; S.me = 'x'", "S.me = OE_U"]}.items()}
            check(all(v == ['haling', 'sloy', 'sloy'] for v in q.values()), 'so do the film camera, sleep, a boat worked by hand and being off the boat', q); await pg.evaluate("G3.setHelm(false); S.myPost = null; OWNEYES.tick()")
            # two signs on deck that drift together as she rolls: only one stands, at once, so a tap never meets the wrong job
            await eyes(); q = await pg.evaluate("""(() => { const el = k => document.querySelector('#ownEyes > button[data-st=' + k + ']'), [a, b] = WORK.posts().filter(k => el(k).dataset.own !== '1'), M = (x, y) => ({[a]:{x, y:0.4, turn:0}, [b]:{x:y, y:0.4, turn:0}}), on = () => [!el(a).hidden, !el(b).hidden];
              const t = performance.now(); do hooks.onOwnEyes(M(0.4, 0.6)); while (performance.now() - t < 700); const r = [on()]; hooks.onOwnEyes(M(0.5, 0.5)); r.push(on()); return r; })()"""); check(q == [[True, True], [True, False]], 'two signs on deck that come together: one of them goes at once', q); await pg.evaluate("G3.setHelm(false); OWNEYES.tick()")
            # a camera that sees you from outside with the view still chosen: you have your head, the row is gone, and a drag turns that camera and not your look
            await pg.evaluate("S.myPost = 'sloy'"); await eyes(); await pg.evaluate(THERE, 'sloy'); await frames(3); q = {}   # (at the table on deck all the way: on Auto he goes below to the ice now and then, and the view is the bridge)
            for k, a, b in (('film', "G3.kino(true)", "G3.kino(false)"), ('paint shop', "G3.paintView(true)", "G3.paintView(false)"), ('photo', "(() => { const v = G3._debug.bv; G3.film({eye:[v.x + 7, v.y + 5, v.z + 4]}); })()", "G3.film(null)")):
                await pg.evaluate(a); await frames(3); await pg.evaluate("OE_HEADS()"); await frames(2); h = await pg.evaluate("OE_HEADS()")
                q[k] = [h['gone'], h['there'], await pg.evaluate("(() => { const c = G3._debug.cam, a = [c.hy, c.yaw]; G3.look(60, 0); const r = [c.hy !== a[0], c.yaw !== a[1]]; c.hy = a[0]; c.yaw = a[1]; OWNEYES.tick(); return r.concat(document.getElementById('ownEyes').hidden); })()")]
                await pg.evaluate(b); await frames(3); await pg.evaluate("OE_HEADS()"); await frames(2); h = await pg.evaluate("OE_HEADS()"); q[k] += [h['gone'] > 0, h['there'], await pg.evaluate("(() => { const a = CREW3D.agents().find(a => a.me); return [G3.ownDeck(), a && a.st, a && a.mode]; })()")]
            check(all(v[0] == 0 and (v[1] > 0 or k == 'film') and v[2] == [False, True, True] and v[3] for k, v in q.items()), 'seen from outside by the film camera, in the paint shop and in a photo: you have your head, and in your own eyes again it is drawn away', q); await pg.evaluate("G3.setHelm(false); S.myPost = null; OWNEYES.tick()")
        for part, fish, op, ks in (('line', 'line', 'trekk', ('haling', 'blogg')), ('teiner', 'teiner', 'trekk', ('sort',)), ('jig', 'juksa', 'jig', ('fiske',)), ('jig', 'juksa', 'sloy', ('sloy', 'is')), ('land', 'line', 'land', ('egn', 'strip', 'mend', 'stell'))):
            if part not in parts: continue
            await pg.set_viewport_size({'width': 800, 'height': 1280} if part in ('jig', 'teiner') else {'width': 1280, 'height': 800}); await scene(fish, op); await eyes(); await pg.evaluate("S.myPost = OWN_POST = null; OWNEYES.tick()"); await frames(2)
            for k in ks:
                if k == 'is':   # (the icing is under deck on the havsjark: the bridge view, and it is said)
                    await tap('.oe-row button[data-st=is]'); await pg.evaluate("(() => { for (let i = 0; i < 1600; i++) CREW3D.tick(0.05); OWNEYES.tick(); })()"); await frames(3)
                    q = await pg.evaluate("[myPost(), G3.isOwn(), G3.ownDeck(), document.querySelector('#ownEyes .oe-me').textContent]"); check(q[:3] == ['is', True, False] and 'under dekk' in q[3], 'the icing is under deck: from the bridge, and the sign says so', q); continue
                await take(k); await look(k)
                if part != 'line': continue
                await pg.evaluate("window.OE_B === undefined && " + NEAR)
                for two in (0, 1):
                    q = []; await pg.evaluate("c => { OE_C = !!c; }", two)
                    for i in range(8): await pg.evaluate("b => { OE_B = b; }", i * 0.785); await frames(3); g = await pg.evaluate(LOOK); q.append([g['other'], g['clear']] if g else None)
                    check(all(g and g[0] > 0.25 and g[1] for g in q), '%s, a head 15 cm from yours on any side%s: the eye is clear of it, and of the boat' % (k, ' and one behind you' if two else ''), q)
                await pg.evaluate("OE_B = null"); await frames(2)
            if part != 'teiner':
                w, h = (800, 1280) if part != 'jig' else (1280, 800); await pg.set_viewport_size({'width': w, 'height': h}); await frames(2); await pg.evaluate("OWNEYES.tick()"); await asyncio.sleep(0.8); await frames(2); s = await pg.evaluate(SIGNS)
                check(all(v == 'ok' for v in s.values()), '%dx%d, %s: every job can be tapped, and so can the signs on deck' % (w, h, part), s)
        check(not errs, 'no errors on the page', errs)
        await br.close()
    print('SUM: %d FEIL' % bad)

asyncio.run(main())
