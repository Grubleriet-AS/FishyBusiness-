"""Signed in with another account than the one the game on the device belongs to (tilbakemelding #1607, 22.12.2026). The sign-in ran out,
and the next one was made another way (Google, Apple, e-mail), which can be a new account at WorkOS: the game on the device went on, was
saved to the new account without a word, and the friends and the fiskarlag, kept by account on the server, were gone. One device against a
stand-in for WorkOS and the database, with one save row and one player name per account:
  1. A plays and saves; back signed in as B, which this device has never been in step with: the player is asked, B's account named,
     and neither the game nor its name has gone to B; with no answer about B's name, the game does not start
  1b. the same when B has a game of its own: asked before it takes the place of the one here
  2. «another account»: signed out at WorkOS, the game on the device as it was; signed in as A again the game goes on, unasked
  3. as B again, «go on with this account»: the game goes on and is saved to B, and the next start does not ask
  4. not asked: A's name changed on another device, and a game without a player name (a guest's)
  5. A's game on a signed-out device (a guest there, #1804) and «Logg inn», signed in as E, a new account: asked before guest_merge, which
     moves the save and the landings for good; «another account» keeps the guest's code, and signed in as A the game moves to A, unasked;
     «go on with this account» moves it to E, asked once, also when E has a game of its own
Run by innloggtest.py (point 11), so it is in the regression and in COVER for the cloud file; alone: KYST_LITE=1 python3 tests/_annenkonto.py.
Prints OK or FEIL lines."""
import asyncio, json, os, time
from datetime import datetime, timezone
from _env import OUT, boot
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
FAIL, ROWS, CALLS, NAMES, DOWN = [], {}, [], {'user_a': 'Nils_A'}, set()
iso = lambda: datetime.fromtimestamp(time.time(), timezone.utc).isoformat()
def check(ok, what, info=None):
    print(('OK ' if ok else 'FEIL ') + what + ('' if info is None else ' ' + json.dumps(info, ensure_ascii=False, default=str)[:500]))
    if not ok: FAIL.append(what)

async def handle(route):
    req = route.request; fn = req.url.split('?')[0].rsplit('/', 1)[-1]
    try: b = json.loads(req.post_data or '{}')
    except Exception: b = {}
    who = (req.headers.get('authorization') or '').replace('Bearer tok_', ''); row = ROWS.get(who); CALLS.append((who, fn))
    if fn in DOWN: return await route.fulfill(status=500, content_type='application/json', body='{}')
    if fn == 'name_mine': r = {'name': NAMES[who], 'removed': False} if who in NAMES else None
    elif fn == 'name_claim': r = '"taken"' if b['name'] in NAMES.values() else '"ok"'
    elif fn == 'tm_hello': r = {'consent': False, 'owned': []}
    elif fn == 'save_get': r = row
    elif fn == 'guest_merge':   # (the server's: the guest's save moves when the account has none, and the guest is gone)
        g = ROWS.pop('guest_x', None); moved = bool(g) and not row
        if moved: ROWS[who] = g
        r = {'merged': bool(g), 'save': moved}
    elif fn in ('save_head', 'save_beat'): r = dict({k: v for k, v in row.items() if k != 'data'}, now=iso(), active_age=0) if row else None
    elif fn == 'save_claim': r = {'ok': bool(row), 'rev': row and row['rev'], 'now': iso(), 'prev_dev': row and row['device'], 'prev_age': 600}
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

async def other_account(br):
    pg = await (await br.new_context(viewport={'width': 800, 'height': 1280})).new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    await pg.add_init_script(STUB); await pg.route('https://sb.test/**', handle)
    async def back(who):   # back from WorkOS as who: the page loaded again; True when the player is asked
        await pg.evaluate("w => localStorage.setItem('test_user', w)", who); await pg.reload()
        await pg.wait_for_function('(' + UP + ') || ' + ASKED, timeout=90000)
        return await pg.evaluate(ASKED)
    # 1. A's game, then signed in as B
    await boot(pg); await pg.evaluate("nameCheck()"); await pg.evaluate(PLAY, 101000)
    check(cash('user_a') == 101000, '1. the game is saved to A', cash('user_a'))
    n = len(CALLS)
    asked = await back('user_b'); sent = [c for c in CALLS[n:] if c[0] == 'user_b' and c[1] in ('save_put4', 'save_side_put', 'name_claim')]
    text = await pg.evaluate("(document.getElementById('cloudGate') || {innerText:''}).innerText")
    check(asked and 'user_b@test.no' in text and not sent and not ROWS.get('user_b'), '1. signed in as B: asked, B named, the game not sent to B', {'asked': asked, 'sent': sent[:5], 'text': text[-300:]})
    if asked:
        raw = await pg.evaluate("localStorage.getItem('kystfiske_v2')")   # (as the question came: A's page saved once more as it closed)
        for w, h, f in ((1280, 800, 'liggende'), (800, 1280, 'staaende')):
            await pg.set_viewport_size({'width': w, 'height': h}); await pg.screenshot(path=os.path.join(OUT, 'annenkonto-' + f + '.jpg'), type='jpeg', quality=70)
        # 2. another account
        await pg.click('#cgOther'); await pg.wait_for_selector('#cgUp')
        r = await pg.evaluate("({user:localStorage.getItem('test_user'), raw:localStorage.getItem('kystfiske_v2')})")
        check(r['user'] is None and json.loads(r['raw'])['cash'] == 101000 and r['raw'] == raw, '2. signed out, and the game on the device is as it was', r['user'])
        again = await back('user_a')
        check(not again and await pg.evaluate('S.cash') == 101000 and not ROWS.get('user_b'), '2. signed in as A again: the game goes on, unasked', again)
        DOWN.add('name_mine'); n = len(CALLS); await pg.evaluate("localStorage.setItem('test_user', 'user_b')"); await pg.reload(); await pg.wait_for_selector('#cgRetry', timeout=240000)
        check(not [c for c in CALLS[n:] if c[0] == 'user_b' and c[1] in ('save_put4', 'save_side_put', 'name_claim')], '2. B, and the name not answered: the start stops, the game not sent to B'); DOWN.clear()
        # 1b. an account with a game of its own
        ROWS['user_d'] = dict(ROWS['user_a'], device='d_annen', device_name='Nettbrettet', saved_at=iso())
        check(await back('user_d') and not [c for c in CALLS if c == ('user_d', 'save_side_put')], '1b. signed in on an account with a game of its own: asked first')
        # 3. B all the same
        check(await back('user_b'), '3. signed in as B again: asked again'); await pg.click('#cgKeep'); await pg.wait_for_function(UP, timeout=240000)
        await pg.evaluate(PLAY, 202000)
        check(cash('user_b') == 202000 and cash('user_a') == 101000, '3. «go on with this account»: the game is saved to B, A is as it was', [cash('user_a'), cash('user_b')])
        check(not await back('user_b') and await pg.evaluate('S.cash') == 202000, '3. the next start does not ask')
    # 4. not asked: the name changed on another device; a game without a name, on an account and a device never in step
    await back('user_a'); await pg.evaluate("nameCheck()"); NAMES['user_a'] = 'Nils_Ny'
    named = await pg.evaluate('S.user')
    check(named == 'Nils_A' and not await back('user_a'), '4. A\'s name changed on another device: not asked', named)
    await pg.evaluate("() => { S.user = null; save(); for (const k of Object.keys(localStorage)) if (k.startsWith('dsb_sync_')) localStorage.removeItem(k); }")
    check(not await back('user_c'), '4. a game without a player name (a guest\'s): not asked')
    # 5. a guest on a device with A's game, back from «Logg inn»
    merges = lambda: [c[0] for c in CALLS if c[1] == 'guest_merge']
    async def guest(who):   # a new device where A played, then a guest there with A's game, in step with the guest's row; back as who
        nonlocal pg
        await pg.context.close(); pg = await (await br.new_context(viewport={'width': 800, 'height': 1280})).new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.add_init_script(STUB); await pg.route('https://sb.test/**', handle)
        ROWS.clear(); NAMES['user_a'] = 'Nils_A'; await boot(pg); await pg.evaluate("nameCheck()"); await pg.evaluate(PLAY, 303000)
        ROWS['guest_x'] = ROWS['user_a']; ROWS['user_f'] = dict(ROWS['user_a'], device='d_annen', rev=7); CALLS.clear()
        await pg.evaluate("""() => { localStorage.setItem('dsb_sync_guest_x', localStorage.getItem('dsb_sync_user_a')); localStorage.removeItem('dsb_sync_user_a');
          localStorage.setItem('dsb_guest_code', JSON.stringify({code:'kode', gid:'guest_x'})); }""")
        return await back(who)
    ask = await guest('user_e')
    check(ask and not merges() and not ROWS.get('user_e'), '5. a guest with A\'s game signed in as E: asked before anything is moved', {'asked': ask, 'merges': merges()})
    if ask:
        await pg.click('#cgOther'); await pg.wait_for_selector('#cgUp'); code = await pg.evaluate("localStorage.getItem('dsb_guest_code')")
        check(code and not merges(), '5. «another account»: the guest\'s code is kept', code)
        ROWS.pop('user_a'); ask = await back('user_a')
        check(not ask and merges() == ['user_a'] and cash('user_a') == 303000 and not ROWS.get('user_e'), '5. signed in as A: moved to A, unasked', {'asked': ask, 'merges': merges()})
        for who in ('user_e', 'user_f'):
            ask = await guest(who); await pg.evaluate("document.getElementById('cgOther').id = 'cgFirst'"); await pg.click('#cgKeep')
            await pg.wait_for_function(UP + " || " + ASKED + " || !!document.querySelector('#cloudGate .cg-btns button:not(#cgFirst):not(#cgKeep)')", timeout=60000); twice = await pg.evaluate(ASKED)
            check(ask and not twice and merges() == [who], '5. «go on with this account», %s: moved, and asked once' % ('a new one' if who == 'user_e' else 'one with a game of its own'), {'asked': ask, 'twice': twice, 'merges': merges()})
    # 5. … and with no answer about the name nothing is moved, and the code is kept
    await guest('user_a'); DOWN.add('name_mine'); ROWS['guest_x'] = ROWS['user_a']; CALLS.clear()
    await pg.evaluate("() => { localStorage.setItem('dsb_guest_code', JSON.stringify({code:'kode', gid:'guest_x'})); localStorage.setItem('test_user', 'user_e'); }"); await pg.reload(); await pg.wait_for_selector('#cgRetry', timeout=90000)
    check(not merges() and await pg.evaluate("!!localStorage.getItem('dsb_guest_code')"), '5. the name not answered: the start stops, nothing moved, the code kept'); DOWN.clear()
    check(not errs, 'no page errors', errs[:3]); await pg.context.close()
    return FAIL

async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        bad = await other_account(br); await br.close()
    print('FEIL %d' % len(bad) if bad else 'OK all')

if __name__ == '__main__': asyncio.run(main())
