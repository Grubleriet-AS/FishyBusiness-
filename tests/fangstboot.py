"""The catch taken while the game was closed is reported to the shared world (03.12.2026). The time away is played by catchUp in
bootGame (ui/11-boot.js), and the fish the nets and lines took meanwhile is taken from the stock by takeStock, which queues it for
catch_put only when WSH.rec is on. WSH.rec was set by worldStart, after the game was built (cloudStart), so a signed-in player who
set gear, closed the game and came back to haul landed fish the server never heard was caught, and the cheat check (cheat_land,
why: catch) marked him: a trebåt with 4 498 kg landed in four days against 370 kg reported (merke 263, Ree_Master).
The page is patched so the boot's catchUp takes 50 kg from the stock as it starts (standing in for the nets that soaked); the check
is that WSH.rec is on then (the first call of catchUp is the boot's own: since klynge:38184905 it passes 250 ms like the tick's, so the first call is taken, not the one without ms), that the 50 kg is in the queue, and that it goes up with catch_put.
Seen red before the fix in ui/11-boot.js: rec false, nothing queued, no catch_put. Prints OK or FEIL."""
import os, re, asyncio, json, time
from _env import GAME, boot
from playwright.async_api import async_playwright
HERE = os.path.dirname(os.path.abspath(__file__))
ok = lambda c: 'OK  ' if c else 'FEIL'

CFG = {'hosts': ['127.0.0.1', 'localhost'], 'supabaseUrl': 'https://sb.test', 'supabaseAnon': 'anon_test', 'workosClientId': 'client_test'}
STUB = """window.DSB_CLOUD = %s;
window.DSB_AUTHKIT = {createClient: async () => ({getUser: () => ({id:'user_test', email:'test@test.no'}), getAccessToken: async () => 'tok_test',
  signIn: () => {}, signUp: () => {}, signOut: () => {}})};""" % json.dumps(CFG)
PATCH_FROM = 'function catchUp(realMs, ms){'
PATCH_TO = PATCH_FROM + ' if (!window.__boot && S && S.stock){ window.__boot = {rec:WSH.rec}; takeStock(S.boat.pos, 50); window.__boot.q = Object.values(wq().c).reduce((a, v) => a + v, 0); }'


def patched():
    body = open(os.path.join(os.environ.get('KYST_DIST') or os.path.join(HERE, '..', 'dist'), 'index.html'), encoding='utf-8').read()
    assert body.count(PATCH_FROM) == 1, 'catchUp not found once in the page'
    # (the page's Content-Security-Policy has the hash of every script: a patched script would be refused, boostklokke.py does the same)
    return re.sub(r'<meta http-equiv="Content-Security-Policy"[^>]*>', '', body.replace(PATCH_FROM, PATCH_TO))


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--disable-gpu-compositing'])
        ctx = await br.new_context(viewport={'width': 1000, 'height': 760}); pg = await ctx.new_page(); errs = []; calls = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.add_init_script(STUB)
        replies = {'tm_hello': {'consent': None, 'owned': []}, 'save_get': 'null', 'save_put2': {'ok': True, 'saved_at': '2026-12-03T10:00:00.123+00:00'},
                   'catch_put': 'null', 'land_put': 'null', 'world_get': 'null'}
        async def cloud(route):
            fn = route.request.url.rsplit('/', 1)[-1]
            try: body = json.loads(route.request.post_data or '{}')
            except Exception: body = {}
            calls.append((fn, body))
            if fn not in replies: return await route.fulfill(status=404, content_type='application/json', body='{"code":"PGRST202"}')
            r = replies[fn]; await route.fulfill(status=200, content_type='application/json', body=r if isinstance(r, str) else json.dumps(r))
        await pg.route('https://sb.test/**', cloud)
        async def page(route):
            if not route.request.url.split('#')[0].split('?')[0].endswith('/index.html'): return await route.continue_()
            await route.fulfill(status=200, content_type='text/html; charset=utf-8', body=patched())
        await pg.route('**/index.html*', page)
        await boot(pg)
        # a started game with a boat, closed three hours ago (the save written by hand so lastReal stays back, and no save after it)
        await pg.evaluate("""() => { S.boatName = S.boatName || 'Testbåt'; S.wq = {c:{}, l:[]}; S.lastReal = Date.now() - 3 * 3600e3;
          localStorage.setItem(KEY, saveJson(S)); SAVE_OFF = true; }""")
        nr = len(calls); await pg.reload(); await pg.wait_for_function("typeof SIMREADY !== 'undefined' && SIMREADY && window.__boot", timeout=120000)
        b = await pg.evaluate("window.__boot")
        await pg.evaluate("worldShare()"); await pg.wait_for_timeout(1500)
        cp = [c[1] for c in calls[nr:] if c[0] == 'catch_put']
        kg = sum(c[1] for x in cp for c in x.get('cells', []))
        print(ok(b.get('rec') is True), 'fangsten meldes alt når tida borte spilles av ved oppstart (WSH.rec på i catchUp)', b)
        print(ok(abs((b.get('q') or 0) - 50) < 0.5), 'de 50 kiloene fra tida borte står i køen til den felles verdenen', b.get('q'))
        print(ok(abs(kg - 50) < 0.5), 'og de går opp med catch_put', round(kg, 2))
        print(ok(not errs), 'ingen sidefeil', errs)
        await ctx.close(); await br.close()

asyncio.run(main())
