"""A guest registers while the line or the database is slow for a moment (klynge:30039b60, ui/10f-cloud.js guestRegister): the
first guest_claim gets no answer and runs into the time limit. The game asks once more, keeps the code it then gets and goes on to
WorkOS; the time-out is not logged as a fault of the game (console.error), and there is no page error.
Stand-ins for WorkOS and Supabase as in guesttest.py. Prints OK or FEIL per check."""
from _env import GAME, boot
import asyncio, json
from playwright.async_api import async_playwright


def check(ok, what, extra=''):
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + json.dumps(extra, ensure_ascii=False, default=str)[:400]) if extra != '' else ''))


CFG = {'hosts': ['127.0.0.1', 'localhost'], 'supabaseUrl': 'https://sb.test', 'supabaseAnon': 'anon_test', 'workosClientId': 'client_test'}
STUB = """window.DSB_CLOUD = %s; window.__noUser = 1;
window.DSB_AUTHKIT = {createClient: async () => ({getUser: () => null, getAccessToken: async () => 'tok_test',
  signIn: () => { window.__signIn = 1; }, signUp: () => { window.__signUp = 1; }, signOut: () => {}})};""" % json.dumps(CFG)


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        ctx = await br.new_context(viewport={'width': 1100, 'height': 800}); pg = await ctx.new_page()
        errs, cerr, calls, held = [], [], [], []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.on('console', lambda m: cerr.append(m.text) if m.type == 'error' else None)
        await pg.add_init_script(STUB)
        replies = {'tm_hello': {'consent': True, 'owned': []}, 'save_put2': {'ok': True, 'saved_at': '2026-12-07T10:00:00Z'}}

        async def handle(route):
            req = route.request; fn = req.url.split('?')[0].rsplit('/', 1)[-1]
            calls.append(fn)
            if fn == 'signup': return await route.fulfill(status=200, content_type='application/json', body=json.dumps({'access_token': 'gtok', 'refresh_token': 'grt', 'expires_in': 3600, 'user': {'id': 'g-1'}}))
            if fn == 'guest_claim' and calls.count('guest_claim') == 1:
                held.append(route); return   # the first one gets no answer: the server busy, the line gone for a moment
            if fn == 'guest_claim': return await route.fulfill(status=200, content_type='application/json', body='"code_abc"')
            r = replies.get(fn, 404 if fn in ('save_put3', 'save_head') else '')
            if r == 404: return await route.fulfill(status=404, content_type='application/json', body='{"code":"PGRST202"}')
            await route.fulfill(status=200, content_type='application/json', body=r if isinstance(r, str) else json.dumps(r))
        await pg.route('https://sb.test/**', handle)
        await boot(pg, GAME)
        g = await pg.evaluate("({guest:CLOUD.guest === true, id:CLOUD.user && CLOUD.user.id})")
        check(g['guest'] and g['id'] == 'g-1', 'the game starts as a guest', g)
        cerr.clear()
        await pg.evaluate("S.lastReal = Date.now(); CLOUD.lastSave = 0; guestRegister(false)")
        try: await pg.wait_for_function("window.__signUp === 1", timeout=40000); went = True
        except Exception: went = False
        kept = await pg.evaluate("JSON.parse(localStorage.getItem('dsb_guest_code') || 'null')")
        check(went and kept == {'code': 'code_abc', 'gid': 'g-1'} and calls.count('guest_claim') == 2,
              'a guest_claim that times out is asked once more: the code is kept on the device and the registration opens', {'went': went, 'kept': kept, 'claims': calls.count('guest_claim')})
        bad = [t for t in cerr if 'guest_claim' in t]
        check(not bad, 'the time-out is not logged as a fault of the game (console.error)', bad)
        check(errs == [], 'sidefeil', errs)
        await ctx.close(); await br.close()

asyncio.run(main())
