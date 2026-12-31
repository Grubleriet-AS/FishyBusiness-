"""The 3D view's first picture without a hang (klynge:f17c3d6e, 30.12.2026). The error list has «Spillet hang i 15 s · kart · port» half
a minute after a saved game was opened, with a trace that ends before «3d». The watchdog's last sign of life comes up to a second before
the hang, so what stands still right after the view is shown is told with the chart as the place: the first frame. It made everything the
view needs the first time in one stretch: the four meshes of the ground, the people, the boats round her, and the programs of the lamps
and the near things. Here, with the CPU slowed six times, 7-9 s of script in one frame. Now the first picture is made over several
frames (view3d/24-cinema.js picStop): a try that has taken a quarter of a second stops at the next stage it has not been past, and the
next one goes on from there, as what is made is kept. The page is told of the view when the picture is finished.
Checks, a saved game in the harbour opened again, the whole scene:
 A. CPU 6x, each frame's script timed from the page's first script:
  1. none of the first frames takes more than 3.5 s, or, on a machine busy with other things, more than 30 % of the first twenty together
  2. the first picture is finished: a frame goes all the way to its end, with the ground's meshes and the squares of houses in
  3. what is on the screen: the loading screen over everything until the picture is finished, then the 3D view, one change
 B. the view left for the chart in the middle of its first picture, and asked for again from there: the whole chart (its depth canvas
    too) stands until the picture is finished, and the loading screen does not hang over it
 D. the same, left the way a player does it: openPlotter() (the little chart, the dock's Auto-nav, a place to go to), and E the gear's
    placing on the chart (setModeStart). G3.isActive() says no while the picture is on its way, so both took the chart for open already
    and let the view come: it came over the chart by itself and ended the placing. The chart stands, and 3D comes when it is asked for
 C. CPU 6x and a stand-in for the cloud: the watchdog (ui/11b-watchdog.js), its limit at 5 s for 15 s, tells of no hang from the game is
    built until the 3D view is seen. In a small window: SwiftShader draws the pixels on the CPU, and in a big one the wait for them
    alone took 5 s and more, before and after. Before the fix: «Spillet hang i N s · kart · port», the very message of the error list
 and no page errors in any of them.
python3 tests/hengbilde.py (HENG=A, B, C, D or E: that part alone). Prints OK or FEIL."""
import asyncio, json, os
from _env import GAME, boot
from playwright.async_api import async_playwright

LIMIT, PART, N, HOLD = 3500, 0.3, 20, 5
# what the player sees in the middle of the screen: the loading screen, the whole chart, the 3D view, or something in between ('feil')
SEEN = """window.__seen = () => { const g = document.getElementById('gl'), B = document.body.classList, l = document.getElementById('loader');
  if (l && !l.classList.contains('gone')) return 'laster'; const d3 = !g.hidden && g.style.opacity !== '0', c = getComputedStyle(document.getElementById('chartcv')).display !== 'none' && document.getElementById('map').style.visibility !== 'hidden';
  return d3 && !c && B.contains('v3d') ? '3d' : !d3 && c && B.contains('vplot') ? 'kart' : 'feil'; };"""
# after each frame of the view: its time, and what is seen; __leave: after that many frames the view is left for the chart
HOOK = SEEN + """(() => { const R = window.__fr = [], Q = window.__sett = [], raf = window.requestAnimationFrame.bind(window); window.__leave = 0;
  window.requestAnimationFrame = cb => raf(ts => { const on = cb.name === 'frame' && !document.getElementById('gl').hidden, t = performance.now();
    try { cb(ts); } finally { if (on){ R.push(Math.round(performance.now() - t)); Q.push(__seen()); if (Q[Q.length - 1] === '3d' && !window.__t3) window.__t3 = performance.now();
      if (window.__leave && R.length === window.__leave) (window.__ut || (() => G3.show(false)))(); } } }); })();"""
CFG = {'hosts': ['127.0.0.1', 'localhost'], 'supabaseUrl': 'https://sb.test', 'supabaseAnon': 'anon_test', 'workosClientId': 'client_test'}
CLOUD = """window.DSB_CLOUD = %s; window.DSB_AUTHKIT = {createClient: async () => ({getUser: () => ({id:'user_test', email:'jonas@test.no'}), getAccessToken: async () => 'tok_test', signIn: () => {}, signUp: () => {}, signOut: () => {}})};""" % json.dumps(CFG)


def check(ok, what, extra=''):
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + json.dumps(extra, ensure_ascii=False)) if extra != '' else ''), flush=True)


async def saved(br, errs, init, rate, size=(800, 1280)):
    ctx = await br.new_context(viewport={'width': size[0], 'height': size[1]}); pg = await ctx.new_page()
    pg.on('pageerror', lambda e: errs.append(str(e))); pg.set_default_timeout(300000)
    await boot(pg, GAME); await pg.wait_for_timeout(1500); pg.set_default_timeout(300000)
    await pg.evaluate("save()"); await pg.close()
    pg = await ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e))); pg.set_default_timeout(600000); await pg.add_init_script(init)
    cdp = await ctx.new_cdp_session(pg); await cdp.send('Emulation.setCPUThrottlingRate', {'rate': rate})
    return ctx, pg, cdp


def runs(q):
    return [x for i, x in enumerate(q) if not i or q[i - 1] != x]


async def a(br):
    errs = []; ctx, pg, cdp = await saved(br, errs, HOOK, 6); await pg.goto(GAME)
    await pg.wait_for_function("window.__fr && window.__fr.length >= %d && (B3D.res || window.__fr.length > 60)" % N)
    await cdp.send('Emulation.setCPUThrottlingRate', {'rate': 1})
    f = (await pg.evaluate("window.__fr"))[:N]; lim = max(LIMIT, PART * sum(f))
    check(max(f) < lim, 'ingen av de første bildene holder siden i %.1f s eller mer' % (lim / 1000), {'lengste_ms': max(f), 'sammen_ms': sum(f), 'bildene': f})
    # the picture's last step is the snapshot for the feedback app (snapTake, at the frame's end): it comes only from a frame that got there
    s = await pg.evaluate("G3.snap(400).then(x => x ? x.length : 0)"); v = await pg.evaluate("({ruter:G3._debug.vec.chunks, terreng:G3._debug.tjobs.now})")
    check(s > 5000 and v['ruter'] > 0 and v['terreng'] >= 3, 'bildet blir ferdig, med terrenget og husene', {'bilde_tegn': s, **v})
    q = await pg.evaluate("__sett"); check(runs(q) == ['laster', '3d'], 'lasteskjermen står til bildet er ferdig, og så 3D-bildet, uten noe imellom', {'sett': runs(q), 'bak_lasteskjermen': q.count('laster')})
    check(not errs, 'ingen sidefeil', errs[:3]); await ctx.close()


async def b(br):
    errs = []; ctx, pg, cdp = await saved(br, errs, HOOK + 'window.__leave = 3;', 6); await pg.goto(GAME)
    await pg.wait_for_function("window.__fr && window.__fr.length >= 3 && document.getElementById('gl').hidden"); await pg.wait_for_timeout(1500)
    k = await pg.evaluate("__seen()"); await pg.evaluate("__sett.length = 0; G3.show(true)"); first = await pg.evaluate("__seen()")
    await pg.wait_for_function("__sett.length > 3 && __sett[__sett.length - 1] === '3d' || __sett.length > 60")
    q = await pg.evaluate("__sett")
    check(k == 'kart', 'forlatt midt i det første bildet: hele kartet står der, uten lasteskjermen', k)
    check(first == 'kart' and runs(q) == ['kart', '3d'], 'bedt om igjen fra kartet: kartet står til bildet er ferdig, og så 3D-bildet', {'først': first, 'sett': runs(q), 'på_kartet': q.count('kart')})
    check(not errs, 'ingen sidefeil', errs[:3]); await ctx.close()


async def left(br, what, ut):
    errs = []; ctx, pg, cdp = await saved(br, errs, HOOK + 'window.__leave = 3; window.__ut = () => { window.__left = performance.now(); %s; };' % ut, 6); await pg.goto(GAME)
    await pg.wait_for_function("window.__left"); await cdp.send('Emulation.setCPUThrottlingRate', {'rate': 1})
    await pg.wait_for_function("window.__t3 || performance.now() - __left > 20000"); v = await pg.evaluate("({ser:__seen(), aktiv:G3.isActive(), bilder:__fr.length, setter:!!SETM})")
    check(v['ser'] == 'kart' and not v['aktiv'] and v['bilder'] == 3, what + ' midt i det første bildet: kartet står, og 3D kommer ikke av seg selv', v)
    if 'setMode' in ut: check(v['setter'], 'plasseringen av redskapet står', v['setter'])
    await pg.evaluate("__sett.length = 0; SETM ? setModeEnd(false) : G3.show(true)"); await pg.wait_for_function("__sett.length > 3 && __sett[__sett.length - 1] === '3d' || __sett.length > 60")
    q = await pg.evaluate("__sett"); check(runs(q) == ['kart', '3d'], 'tilbake til 3D etterpå: kartet står til bildet er ferdig, og så 3D-bildet', runs(q))
    check(not errs, 'ingen sidefeil', errs[:3]); await ctx.close()


async def d(br): await left(br, 'kartplotteren åpnet', 'openPlotter()')
async def e(br): await left(br, 'redskapet plasseres', "S.boat.status = 'idle'; setModeStart({kind:'line', n:1, spec:{lk:'hyse', n:1}})")


async def c(br):
    errs, said = [], []; ctx, pg, cdp = await saved(br, errs, CLOUD + HOOK, 6, (320, 480))

    async def handle(route):
        try: body = json.loads(route.request.post_data or '{}')
        except Exception: body = {}
        if route.request.url.endswith('/tm_error'): said.append(str(body.get('msg', '')))
        fn = route.request.url.rsplit('/', 1)[-1]
        if fn in ('save_put3', 'save_head', 'save_put4', 'save_claim', 'save_beat'): return await route.fulfill(status=404, content_type='application/json', body='{"code":"PGRST202"}')
        await route.fulfill(status=200, content_type='application/json', body=json.dumps({'tm_hello': {'consent': True, 'owned': []}, 'save_put2': {'ok': True, 'saved_at': '2026-11-02T10:00:00+00:00'}}.get(fn)))
    await ctx.route('https://sb.test/**', handle)   # (the context: the worker's requests too)
    await pg.goto(GAME); await pg.wait_for_function("typeof SIMREADY !== 'undefined' && SIMREADY && WD.w")
    # the same worker with its limit at HOLD s for 15 s, as this machine at 6x is some three times faster than one that hangs for 15 s
    await pg.evaluate("s => { const c = CLOUD_CFG; WD.w.postMessage({cfg:{url:c.supabaseUrl, key:c.supabaseAnon, bearer:null, limit:s, max:WD_MAX}}); window.__bt = []; let l = performance.now(); setInterval(() => { const n = performance.now(); __bt.push(Math.round(n - l)); l = n; }, 1000); }", HOLD)
    await pg.wait_for_function("window.__fr && window.__fr.length >= 3 && window.__t3"); gap = await pg.evaluate("Math.max(...__bt)")
    await cdp.send('Emulation.setCPUThrottlingRate', {'rate': 1}); await pg.wait_for_timeout(3000); f = (await pg.evaluate("window.__fr"))[:N]; h = [m for m in said if m.startswith('Spillet hang i') and 'oppstart' not in m]
    check(await pg.evaluate("!!WD.w") and not h, 'vakta melder ikke noe heng etter at spillet er bygd', {'meldt': h, 'lengste_ramme_ms': max(f), 'lengst_mellom_livstegn_ms': gap})
    check(not errs, 'ingen sidefeil', errs[:3]); await ctx.close()


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        for k, f in (('A', a), ('B', b), ('C', c), ('D', d), ('E', e)):
            if os.environ.get('HENG', k) == k: await f(br)
        await br.close()

asyncio.run(main())
