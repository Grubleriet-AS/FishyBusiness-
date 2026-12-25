"""The plan for the notifications when the page has no sign-in to send it with (klynge:a9c4e72d, ui/10g-push.js pushPlan):
  1. a refresh that fails for a moment as the player comes back (AuthKit's own time-out, not a «Failed to fetch»): the clearing of the
     plan is sent once more when the sign-in answers again, so no notification comes while they play, and it is no fault in the error log
  2. the refresh still failing at the second go: that one is logged, so a sign-in that does not mend stays in sight
  3. the page gone to the background before the second go: what is sent is the plan for the background, not the clearing
  4. the sign-in lost for good (cloudLost has told the player and logged it): no push_plan is tried and none is logged
  5. the sign-in found lost by the plan's own call: logged as lost, not as a push_plan as well
  6. signing out: the page closing after it does not log a push_plan
The second go comes after 65 s; the page's timer for it is cut to half a second here. No 3D view is drawn (no3d): a test in none of
tests/run.py's lists runs with it, and each frame held the page for up to four seconds, so the half second was over long after the test
had looked (red in the gate 24.12.2026, green alone). What is to come is waited for, not given a second. Prints OK or FEIL lines."""
import asyncio, json
from _env import GAME, boot
from playwright.async_api import async_playwright

CFG = {'hosts': ['127.0.0.1', 'localhost'], 'supabaseUrl': 'https://sb.test', 'supabaseAnon': 'anon_test', 'workosClientId': 'client_test'}
STUB = """window.DSB_CLOUD = %s;
window.__AK = {lost:false, flaky:false};
window.DSB_AUTHKIT = {createClient: async () => ({getUser: () => ({id:'user_p401', email:'p@test.no'}),
  getAccessToken: async () => { if (__AK.lost) throw new Error('No access token available'); if (__AK.flaky) throw new Error('Timed out waiting to refresh the session.'); return 'tok_test'; },
  signIn: () => {}, signUp: () => {}, signOut: async () => { __AK.lost = true; }})};
window.PushManager = function(){}; window.__sub = null;
Object.defineProperty(navigator, 'serviceWorker', {configurable:true, value:{register: async () => ({}), addEventListener(){}, ready: Promise.resolve({pushManager:{getSubscription: async () => null, subscribe: async () => null}})}});
window.Notification = {permission:'denied', requestPermission: async () => 'denied'};
Object.defineProperty(document, 'visibilityState', {configurable:true, get: () => window.__vis || 'visible'});
Object.defineProperty(document, 'hidden', {configurable:true, get: () => window.__vis === 'hidden'});
{ const st = window.setTimeout; window.setTimeout = (f, ms, ...a) => st(f, ms === 65000 ? 500 : ms, ...a); }""" % json.dumps(CFG)
FAIL = []


def check(ok, what, info=None):
    print(('OK ' if ok else 'FEIL ') + what + ('' if info is None else ' ' + json.dumps(info, ensure_ascii=False, default=str)[:500]))
    if not ok: FAIL.append(what)


async def start(br):
    """A signed-in game with notifications on, a boat at sea with nets out, and the plan's calls from here on in the list."""
    ctx = await br.new_context(viewport={'width': 1100, 'height': 800}); pg = await ctx.new_page(); plans, errs = [], []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    await pg.add_init_script(STUB)

    async def handle(route):
        fn = route.request.url.split('?')[0].rsplit('/', 1)[-1]
        if fn == 'push_plan': plans.append(json.loads(route.request.post_data or '{}').get('items'))
        r = {'push-send': {'key': 'BKeytest-abc_d12'}, 'tm_hello': {'consent': False, 'owned': []}, 'save_claim': {'ok': False, 'now': '2026-12-24T10:00:00Z'}, 'save_get': None}.get(fn, '')
        await route.fulfill(status=200, content_type='application/json', body=r if isinstance(r, str) else json.dumps(r))
    await pg.route('https://sb.test/**', handle)
    await boot(pg, GAME + ('' if 'no3d' in GAME else ',no3d')); await pg.wait_for_timeout(1500)
    await pg.evaluate("""() => { S.settings.push = true; const q = portById('finnsnes');
      S.sets = [{id:'s_t1', kind:'garn', n:6, mesh:180, vid:S.cur, tSet:S.t - 18 * 60, a:{...q.p}, b:{...q.p}, acc:{}}]; }""")
    await vis(pg, 'hidden')
    check(len(plans) and len(plans[-1]) >= 1, 'signed in: the plan goes up as the page goes to the background', len(plans))
    return ctx, pg, plans, errs


async def vis(pg, v, wait=250):
    await pg.evaluate("(v) => { window.__vis = v; document.dispatchEvent(new Event('visibilitychange')); }", v)
    await pg.wait_for_timeout(wait)


async def until(pg, done, ms=20000):
    """Waits till done() holds, then a little more for what should not come as well; at the longest ms."""
    for _ in range(ms // 100):
        if done(): break
        await pg.wait_for_timeout(100)
    await pg.wait_for_timeout(300)


async def logged(pg): return await pg.evaluate("Object.keys(CLOUD.errSeen).filter(k => /push_plan/.test(k))")


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--disable-gpu-compositing']); allerr = []
        # 1. a refresh that fails for a moment on the way back
        ctx, pg, plans, errs = await start(br); allerr.append(errs); n = len(plans)
        await pg.evaluate("__AK.flaky = true"); await vis(pg, 'visible')
        n1 = len(plans); await pg.evaluate("__AK.flaky = false"); await until(pg, lambda: len(plans) > n)
        check(n1 == n and plans[n:] == [[]], 'a refresh that fails for a moment: the plan is cleared at the second go', plans[n:])
        check(await logged(pg) == [], 'and it is no fault in the error log', await logged(pg))
        # 3. gone to the background again before the second go (that call fails too, so nothing but the second go can lay the plan)
        await vis(pg, 'hidden'); await pg.evaluate("__AK.flaky = true"); await vis(pg, 'visible', 100); await vis(pg, 'hidden', 100); n = len(plans)
        await pg.evaluate("__AK.flaky = false"); await until(pg, lambda: len(plans) > n)
        check(len(plans) > n and all(len(x) >= 1 for x in plans[n:]), 'in the background by the second go: the plan is laid, not cleared', [len(x) for x in plans[n:]])
        # 2. still failing at the second go
        await pg.evaluate("__AK.flaky = true"); await vis(pg, 'visible', 1500)
        check(await logged(pg) == ['Error: push_plan 401'], 'still no sign-in at the second go: logged', await logged(pg))
        await ctx.close()
        # 4. lost for good, and told
        ctx, pg, plans, errs = await start(br); allerr.append(errs); n = len(plans)
        await pg.evaluate("__AK.lost = true; cloudLost('refresh')"); await vis(pg, 'visible'); await vis(pg, 'hidden', 1000)
        r = await pg.evaluate("({lost:!!CLOUD.lost, told:Object.keys(CLOUD.errSeen).some(k => /Innloggingen gikk ut/.test(k))})")
        check(r['lost'] and r['told'] and len(plans) == n and await logged(pg) == [], 'the sign-in lost: logged once as that, never as a push_plan', {'r': r, 'log': await logged(pg)})
        await ctx.close()
        # 5. found lost by the plan's own call
        ctx, pg, plans, errs = await start(br); allerr.append(errs)
        await pg.evaluate("__AK.lost = true; pushPlan(false)"); await pg.wait_for_timeout(1000)
        r = await pg.evaluate("({lost:!!CLOUD.lost, told:Object.keys(CLOUD.errSeen).some(k => /Innloggingen gikk ut/.test(k))})")
        check(r['lost'] and r['told'] and await logged(pg) == [], 'found lost by the plan\'s own call: logged as lost only', {'r': r, 'log': await logged(pg)})
        await ctx.close()
        # 6. signing out, and the page closing after it
        ctx, pg, plans, errs = await start(br); allerr.append(errs)
        await vis(pg, 'visible')
        await pg.evaluate("cloudLogout(true)"); await pg.wait_for_timeout(500)
        await pg.evaluate("window.dispatchEvent(new Event('pagehide'))"); await pg.wait_for_timeout(1000)
        r = await pg.evaluate("({out:!!CLOUD.out})")
        check(r['out'] and await logged(pg) == [], 'signed out, then the page closing: no push_plan in the error log', {'r': r, 'log': await logged(pg)})
        await ctx.close()
        check(not any(allerr), 'no page errors', allerr)
        await br.close()
    print('FEIL: %d' % len(FAIL) if FAIL else 'OK alt')

asyncio.run(main())
