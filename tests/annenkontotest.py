"""Signed in with another account than the one the game on the device belongs to (tilbakemelding #1607, 22.12.2026). The sign-in ran out,
and the next one was made another way (Google, Apple, e-mail), which can be a new account at WorkOS: the game on the device went on, was
saved to the new account without a word, and the friends and the fiskarlag, kept by account on the server, were gone. One device against a
stand-in for WorkOS and the database, with one save row per account:
  1. A plays and saves; back signed in as B, which this device has never been in step with: the player is asked, B's account named,
     and nothing has been sent for B
  2. «another account»: signed out at WorkOS, the game on the device as it was; signed in as A again the game goes on, unasked
  3. as B again, «go on with this account»: the game goes on and is saved to B, and the next start does not ask
  4. a guest's record of its own (a Supabase id) on the device is no other account: not asked
KYST_LITE=1 python3 tests/annenkontotest.py. Prints OK or FEIL lines."""
import asyncio, json, time
from datetime import datetime, timezone
from _env import GAME, boot
from playwright.async_api import async_playwright

CFG = {'hosts': ['127.0.0.1', 'localhost'], 'supabaseUrl': 'https://sb.test', 'supabaseAnon': 'anon_test', 'workosClientId': 'client_test'}
# who is signed in stands in localStorage (test_user), as AuthKit's own session does; signOut drops it, as WorkOS does
STUB = """window.DSB_CLOUD = %s;
window.DSB_AUTHKIT = {createClient: async () => { const who = () => localStorage.getItem('test_user'); return {
  getUser: () => who() ? {id:who(), email:who() + '@test.no'} : null,
  getAccessToken: async () => 'tok_' + who(),
  signIn: () => {}, signUp: () => {},
  signOut: async o => { localStorage.removeItem('test_user'); if (o && o.returnTo) location.reload(); }}; }};
if (!localStorage.getItem('test_init')){ localStorage.setItem('test_init', '1'); localStorage.setItem('test_user', 'user_a'); }""" % json.dumps(CFG)
UP = "typeof SIMREADY !== 'undefined' && SIMREADY && !document.getElementById('cloudGate')"
ASKED = "!!document.getElementById('cgOther')"
FAIL, ROWS, CALLS = [], {}, []
iso = lambda: datetime.fromtimestamp(time.time(), timezone.utc).isoformat()
def check(ok, what, info=None):
    print(('OK ' if ok else 'FEIL ') + what + ('' if info is None else ' ' + json.dumps(info, ensure_ascii=False, default=str)[:500]))
    if not ok: FAIL.append(what)

async def handle(route):
    req = route.request; fn = req.url.split('?')[0].rsplit('/', 1)[-1]
    try: b = json.loads(req.post_data or '{}')
    except Exception: b = {}
    who = (req.headers.get('authorization') or '').replace('Bearer tok_', ''); row = ROWS.get(who); CALLS.append((who, fn))
    if fn == 'tm_hello': r = {'consent': False, 'owned': []}
    elif fn == 'save_get': r = row
    elif fn in ('save_head', 'save_beat'): r = dict({k: v for k, v in row.items() if k != 'data'}, now=iso(), active_age=0) if row else None
    elif fn == 'save_claim': r = {'ok': bool(row), 'rev': row and row['rev'], 'now': iso(), 'prev_dev': row and row['device'], 'prev_age': 0}
    elif fn == 'save_put4':
        rev = (row['rev'] if row else 0) + 1
        ROWS[who] = {'data': b['data'], 'saved_at': b['saved_at'], 'game_t': b['game_t'], 'summary': b['summary'], 'rev': rev, 'device': b['device'],
                     'device_name': b['device_name'], 'updated_at': iso(), 'active_dev': b['device'], 'active_name': b['device_name'], 'active_since': iso()}
        r = {'ok': True, 'rev': rev, 'saved_at': b['saved_at'], 'updated_at': iso()}
    else: r = ''
    await route.fulfill(status=200, content_type='application/json', body=r if isinstance(r, str) else json.dumps(r))

PLAY = """async cash => { for (let i = 0; i < 200 && CLOUD.saving; i++) await new Promise(r => setTimeout(r, 50));
  S.t = Math.max(S.t || 0, 900) + 60; S.boatName = S.boatName || 'Havbris'; S.intro = true; S.tut = 0; S.cash = cash;
  save(); CLOUD.headT = 0; await cloudSaveSoon(false, true); }"""
cash = lambda who: ((ROWS.get(who) or {}).get('summary') or {}).get('cash')

async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        pg = await (await br.new_context(viewport={'width': 800, 'height': 1280})).new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.add_init_script(STUB); await pg.route('https://sb.test/**', handle)
        async def back(who):   # back from WorkOS as who: the page loaded again; True when the player is asked
            await pg.evaluate("w => localStorage.setItem('test_user', w)", who); await pg.reload()
            await pg.wait_for_function('(' + UP + ') || ' + ASKED, timeout=240000)
            return await pg.evaluate(ASKED)
        # 1. A's game, then signed in as B
        await boot(pg); await pg.evaluate(PLAY, 101000)
        check(cash('user_a') == 101000, '1. the game is saved to A', cash('user_a'))
        n = len(CALLS)
        asked = await back('user_b'); sent = [c for c in CALLS[n:] if c[0] == 'user_b']
        text = await pg.evaluate("(document.getElementById('cloudGate') || {innerText:''}).innerText")
        check(asked and 'user_b@test.no' in text and not sent and not ROWS.get('user_b'), '1. signed in as B: asked, B named, nothing sent for B', {'asked': asked, 'sent': sent[:5], 'text': text[-300:]})
        if asked:
            raw = await pg.evaluate("localStorage.getItem('kystfiske_v2')")   # (as the question came: A's page saved once more as it closed)
            for w, h, f in ((1280, 800, 'liggende'), (800, 1280, 'staaende')):
                await pg.set_viewport_size({'width': w, 'height': h}); await pg.screenshot(path='annenkonto-' + f + '.jpg', type='jpeg', quality=70)
            # 2. another account
            await pg.click('#cgOther'); await pg.wait_for_selector('#cgUp')
            r = await pg.evaluate("({user:localStorage.getItem('test_user'), raw:localStorage.getItem('kystfiske_v2')})")
            check(r['user'] is None and json.loads(r['raw'])['cash'] == 101000 and r['raw'] == raw, '2. signed out, and the game on the device is as it was', r['user'])
            again = await back('user_a')
            check(not again and await pg.evaluate('S.cash') == 101000 and not ROWS.get('user_b'), '2. signed in as A again: the game goes on, unasked', again)
            # 3. B all the same
            check(await back('user_b'), '3. signed in as B again: asked again'); await pg.click('#cgKeep'); await pg.wait_for_function(UP, timeout=240000)
            await pg.evaluate(PLAY, 202000)
            check(cash('user_b') == 202000 and cash('user_a') == 101000, '3. «go on with this account»: the game is saved to B, A is as it was', [cash('user_a'), cash('user_b')])
            check(not await back('user_b') and await pg.evaluate('S.cash') == 202000, '3. the next start does not ask')
        # 4. only a guest's record on the device, as after a guest's registration that did not go through
        await pg.evaluate("() => { for (const k of Object.keys(localStorage)) if (k.startsWith('dsb_sync_')) localStorage.removeItem(k); localStorage.setItem('dsb_sync_5b0c1f0e-0000-4000-8000-000000000000', '{\"rev\":\"2026-12-01T00:00:00Z\",\"at\":0}'); }")
        check(not await back('user_c'), '4. a guest\'s own record is no other account: not asked')
        check(not errs, 'no page errors', errs[:3]); await br.close()
    print('FEIL %d' % len(FAIL) if FAIL else 'OK all')

asyncio.run(main())
