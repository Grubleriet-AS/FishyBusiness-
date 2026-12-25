"""The sign-in lost while the game runs (02.12.2026, ui/10f-cloud.js cloudLost). WorkOS turns down a refresh of the session; AuthKit
then drops it for good, and getAccessToken throws «No access token available» from then on. Before, cloudToken took that for «no
token» and every call went as anon, refused with 401 (some 1 300 refused saves a day in production, 88 % from iPhones and iPads,
for hours per player), and nothing told the player. One device against a stand-in for WorkOS and the database:
  1. signed in, a save reaches the account with the token
  2. WorkOS turns the refresh down (AuthKit's onRefreshFailure): the player is told at once, with «Logg inn» and «Senere», the status
     line says it, the error is reported with what we know of why, and no save goes to the account without a token
  3. «Senere» closes it, and it comes back when the page is on the screen again
  4. «Logg inn» saves the game on the device first, then goes to WorkOS
  5. back signed in (the page loaded again): the game played on the device since goes on and reaches the account
  5b. a refresh that fails for a moment (the network as the phone wakes, WorkOS busy; 10.12.2026): no call goes without a token, the
     player is not told the sign-in is gone, and the save reaches the account once the token is back (before, every call went as anon
     and was refused: some 1 500 a day in production's logs, 190 of them saves)
  5c. saves that have not reached the account for ten minutes, refused by the database while signed in (#515): the strip says the game is
     safe here and what not to do, with «Logg inn på nytt», which saves on the device and signs in; not before ten minutes, not offline,
     and gone with the next save that gets there
  6. the same found without AuthKit's word (a getAccessToken that throws «No access token available»): told the same way
  7. another device saved to the account while the sign-in was gone here, and the game here was saved after it (its clock says
     «last»): at the next sign-in the player picks, and the account's game can be had (before, the clock picked the one here, and a
     day's play on the other device went to «Tidligere lagringer»)
  8. signing out is not taken for a lost sign-in; no page errors; the AuthKit in src/vendor/ still has what the game listens for
  10. a game that has an account, on a device that knows none (25.12.2026, #1804: the browser's storage cleared, the save read in from its
     code): the card at the start, at the Christmas calendar and at casting off says whose it is and leads to «Logg inn»; a guest of the
     game's own meets «Registrer meg» as before
  11. signed in with another account than the game's (#1607): asked first, also for that guest, before the server moves the game (_annenkonto.py)
KYST_LITE=1 python3 tests/innloggtest.py. Prints OK or FEIL lines."""
import asyncio, json, os, time
from datetime import datetime, timezone
from _env import GAME, boot
from _annenkonto import other_account
from playwright.async_api import async_playwright

CFG = {'hosts': ['127.0.0.1', 'localhost'], 'supabaseUrl': 'https://sb.test', 'supabaseAnon': 'anon_test', 'workosClientId': 'client_test'}
# the stand-in for AuthKit: window.__AK.lost makes getAccessToken throw as AuthKit does once the session is gone; fail is the
# onRefreshFailure the game gave createClient (none before 02.12.2026)
STUB = """window.DSB_CLOUD = %s;
window.__AK = {lost:false, flaky:false, signIns:0, outs:0, fail:null};
window.DSB_AUTHKIT = {createClient: async (id, o) => { __AK.fail = (o || {}).onRefreshFailure || null; return {
  getUser: () => ({id:'user_inn', email:'inn@test.no'}),
  getAccessToken: async () => { if (__AK.lost) throw new Error('No access token available'); if (__AK.flaky) throw new TypeError('Failed to fetch'); return 'tok_inn'; },
  signIn: () => { __AK.signIns++; }, signUp: () => {}, signOut: () => { __AK.outs++; __AK.lost = true; }}; }};""" % json.dumps(CFG)
READY = "typeof SIMREADY !== 'undefined' && SIMREADY && !document.getElementById('cloudGate')"
FAIL = []
def check(ok, what, info=None):
    print(('OK ' if ok else 'FEIL ') + what + ('' if info is None else ' ' + json.dumps(info, ensure_ascii=False, default=str)[:600]))
    if not ok: FAIL.append(what)

# the account: one save row with its revision, as save_put4 counts it; a call without a token is refused as the database does (anon
# has no right to the game's functions but tm_error and tm_perf: «permission denied», 401 through PostgREST)
DB = {'row': None, 'calls': []}
iso = lambda: datetime.fromtimestamp(time.time(), timezone.utc).isoformat()
HEAD = ('rev', 'saved_at', 'game_t', 'summary', 'device', 'device_name', 'updated_at', 'active_dev', 'active_name', 'active_since')
def head(): return dict({k: DB['row'][k] for k in HEAD}, now=iso(), active_age=0) if DB['row'] else None
def put4(b):
    cur = DB['row']
    if cur and not b.get('force') and cur['rev'] != b.get('base_rev'): return {'ok': False, 'moved': False, 'taken': False, 'cloud': {k: cur[k] for k in HEAD}}
    rev = (cur['rev'] if cur else 0) + 1
    DB['row'] = {'data': b['data'], 'saved_at': b['saved_at'], 'game_t': b['game_t'], 'summary': b['summary'], 'rev': rev, 'device': b['device'],
                 'device_name': b['device_name'], 'updated_at': iso(), 'active_dev': b['device'], 'active_name': b['device_name'], 'active_since': iso()}
    return {'ok': True, 'rev': rev, 'saved_at': b['saved_at'], 'updated_at': DB['row']['updated_at']}

async def handle(route):
    req = route.request; fn = req.url.split('?')[0].rsplit('/', 1)[-1]
    try: b = json.loads(req.post_data or '{}')
    except Exception: b = {}
    tok = 'tok_inn' in (req.headers.get('authorization') or '')
    DB['calls'].append((fn, tok))
    if DB.get('refuse') == 500 and fn == 'save_put4':
        return await route.fulfill(status=500, content_type='application/json', body='{"message":"upstream"}')
    if DB.get('refuse') and fn == 'save_put4':
        return await route.fulfill(status=401, content_type='application/json', body='{"code":"42501","message":"permission denied for function save_put4"}')
    if not tok and fn not in ('tm_error', 'tm_perf'):
        return await route.fulfill(status=401, content_type='application/json', body='{"code":"42501","message":"permission denied for function %s"}' % fn)
    if fn == 'tm_hello': r = {'consent': False, 'owned': []}
    elif fn == 'save_get': r = DB['row']
    elif fn == 'save_side_put':
        DB['copy'] = b
        r = {'ok': True, 'id': 1}
    elif fn in ('save_head', 'save_beat'): r = head()
    elif fn == 'save_claim': r = {'ok': bool(DB['row']), 'rev': DB['row'] and DB['row']['rev'], 'now': iso(), 'prev_dev': DB['row'] and DB['row']['device'], 'prev_age': DB.get('prev_age', 0)}
    elif fn in ('save_put4', 'save_put3'): r = put4(b)
    else: r = ''
    await route.fulfill(status=200, content_type='application/json', body=r if isinstance(r, str) else json.dumps(r))

PLAYED = """async (cash) => { for (let i = 0; i < 200 && CLOUD.saving; i++) await new Promise(r => setTimeout(r, 50));
  S.t = Math.max(S.t || 0, 900) + 60; S.boatName = S.boatName || 'Havbris'; S.intro = true; S.tut = 0; S.cash = cash;
  save(); CLOUD.headT = 0; await cloudSaveSoon(false, true); return {rv:TAB.rv, text:cloudStatusText()}; }"""
STRIP = "() => { const b = document.getElementById('syncBanner'); return b ? {text:b.innerText, inn:!!document.getElementById('sbIn')} : null; }"
GATE = "() => { const g = document.getElementById('cloudGate'); return g ? {text:g.innerText, inn:!!document.getElementById('cgIn'), later:!!document.getElementById('cgLater')} : null; }"

CARD = "() => { const b = document.querySelector('#modal .ob.reg'), p = b && b.querySelector('.btn.primary'); return b && !document.getElementById('modal').hidden ? {text:b.innerText, main:p && p.innerText.trim(), id:p && p.id, two:b.querySelectorAll('.btns .btn').length} : null; }"

async def old_game(br):
    """10. An account's game on a device that is not signed in."""
    ctx = await br.new_context(viewport={'width': 1100, 'height': 800}); pg = await ctx.new_page(); errs, calls = [], []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    async def server(route):
        fn = route.request.url.split('?')[0].rsplit('/', 1)[-1]; calls.append(fn)
        if fn == 'signup': return await route.fulfill(status=200, json={'access_token': 'gtok', 'refresh_token': 'grt', 'expires_in': 3600, 'user': {'id': 'g-1'}})
        if fn in ('save_put3', 'save_put4', 'save_head', 'save_claim'): return await route.fulfill(status=404, json={'code': 'PGRST202'})
        r = {'tm_hello': {'consent': False, 'owned': []}, 'guest_claim': 'code_abc', 'save_put2': {'ok': True, 'saved_at': iso()}}.get(fn, '')
        await route.fulfill(status=200, json=r)
    await pg.route('https://sb.test/**', server)
    await pg.add_init_script(STUB.replace("getUser: () => ({id:'user_inn', email:'inn@test.no'})", 'getUser: () => null').replace('signUp: () => {}', 'signUp: () => { __AK.ups = (__AK.ups || 0) + 1; }'))
    await boot(pg, GAME)
    shut = "() => { document.getElementById('modal').hidden = true; }"
    # a guest of the game's own: as before
    new = await pg.evaluate("(() => { S.tut = 0; S.landN = 2; guestAsk('jul'); return (%s)(); })()" % CARD)
    check(new and new['id'] == 'regGo' and new['main'] == 'Registrer meg', "10a. a guest of the game's own is asked to register, as before", new)
    # the game that comes from an account: 19 landings, with its player name
    await pg.evaluate(shut); await pg.evaluate("S.landN = 19; S.user = 'Testfisker'; guestAsk('jul')"); jul = await pg.evaluate(CARD)
    check(jul and jul['id'] == 'regIn' and jul['main'] == 'Logg inn' and 'Testfisker' in jul['text'] and 'Romjulskalenderen' not in jul['text'] and 'romjulskalenderen' in jul['text'] and 'Lag en ny konto' in jul['text'] and 'Tidligere lagringer' in jul['text'],
          '10b. an account\'s game: the card says whose it is, and «Logg inn» is the button', jul)
    await pg.evaluate(shut); await pg.evaluate('CLOUD.regT = 0; depart()'); cast = await pg.evaluate(CARD)
    check(cast and cast['id'] == 'regIn' and 'Fiskeridirektoratet' not in cast['text'], '10c. the same at casting off', cast)
    await pg.evaluate(shut); await pg.evaluate("S.user = null; guestAsk('soft')"); bare = await pg.evaluate(CARD)
    check(bare and bare['id'] == 'regIn' and 'ser ut til' in bare['text'], '10d. without a player name, far more landings than a guest gets says the same, less surely', bare)
    # at the start it comes by itself, once the screen is free, and the button signs in with the game kept
    await pg.evaluate(shut); await pg.evaluate("S.user = 'Testfisker'; S.boatName = 'Havbris'; S.intro = true; S.t = 5000; save()"); await pg.reload()
    await pg.wait_for_function("document.querySelector('#modal .ob.reg') && !document.getElementById('modal').hidden", timeout=60000); start = await pg.evaluate(CARD)
    await pg.evaluate("CLOUD.lastSave = 0; document.getElementById('regIn').click()"); await pg.wait_for_function('window.__AK.signIns === 1', timeout=15000)
    end = await pg.evaluate("({ups:__AK.ups || 0, code:!!localStorage.getItem('dsb_guest_code'), game:!!localStorage.getItem('kystfiske_v2')})")
    check(start and start['id'] == 'regIn' and end == {'ups': 0, 'code': True, 'game': True} and 'save_put2' in calls, '10e. told at the start by itself, and «Logg inn» goes to the sign-in with the game kept', {'start': start, 'end': end})
    check(errs == [], '10f. no page errors', errs)
    await ctx.close()

async def startup_access(br, raw, theirs):
    """A refused claim must neither strand a player nor let an unverified account through. The account's game may be read beside the map
    from 25.12.2026 (ui/10f-cloud.js cloudWarm), so save_get before the claim is allowed: after a refused one nothing more is read, and
    the game that was read (theirs: 777 777 kroner, another revision) is not in use, not on the device and not sent back."""
    for case in ('closed', 'lost', '401', 'get401', 'other400', 'unknown', 'ban401', 'ban503'):
        ctx = await br.new_context(viewport={'width': 390, 'height': 844})
        pg = await ctx.new_page()
        calls, errors = [], []
        pg.on('pageerror', lambda e: errors.append(str(e)))
        try:
            async def server(route):
                fn = route.request.url.rsplit('/', 1)[-1]
                calls.append(fn)
                status, reply = 200, None
                if fn == 'tm_hello': reply = {'consent': False}
                if fn == 'save_claim':
                    if case == 'get401': reply = {'ok': True, 'rev': 3}
                    elif case == '401': status = 401
                    else: status, reply = 400, {'message': 'banned' if case == 'closed' else 'rejected'}
                if fn == 'ban_state':
                    reply = {'ok': True, 'banned': case == 'closed', 'why':'admin', 'note':'Kontroll 847'}
                    if case == 'unknown': reply = {'ok':True, 'banned':'false'}
                    if case in ('ban401','ban503'): status, reply = int(case[3:]), None
                if fn == 'save_get':
                    if case in ('closed', 'other400', 'unknown', 'ban503'):
                        reply = {'data': theirs, 'rev': 3, 'saved_at': iso(), 'updated_at': iso(), 'game_t': 1, 'summary': {'cash': 777777}, 'device': 'annen', 'device_name': 'iPhone'}
                    else: status = 401
                if fn == 'fb_send2': reply = 847
                await route.fulfill(status=status, json=reply)
            await pg.route('https://sb.test/**', server)
            await pg.add_init_script(STUB + "localStorage.setItem('kystfiske_v2'," + json.dumps(raw) + ");" +
                                     ("__AK.lost=true;" if case == 'lost' else '') +
                                     ("localStorage.setItem('dsb_passed_user_inn','2');" if case == 'get401' else ''))
            await pg.goto(GAME)
            # Wait for the final decision even when AuthKit briefly shows the in-game card.
            await pg.wait_for_selector('#banFb, #cgTransferRetry, #cgRetry, #obGo', timeout=90000)
            # nothing read after the first refused claim, and nothing of the account's game here
            def refused(): return 'save_claim' in calls and 'save_get' not in calls[calls.index('save_claim'):]
            unused = lambda: pg.evaluate("raw => !(saveRaw() || '').includes('777777') && (typeof S === 'undefined' || !S || S.cash !== 777777) && TAB.rv !== 3 && (SIMREADY || saveRaw() === raw)", raw)
            if case == 'closed':
                shown = await pg.is_visible('#banFb')
                if shown:
                    await pg.wait_for_function('SIMREADY', timeout=90000)
                    for w, h in [(1280,800), (800,1280), (844,390), (390,844)]:
                        await pg.set_viewport_size({'width':w,'height':h})
                        await pg.locator('#banFb').click(trial=True, timeout=10000)
                        await pg.screenshot(path=f'closed-{w}.png')
                    check('Kontroll 847' in await pg.inner_text('#modal') and 'Kontoen er stengt' in await pg.inner_text('#modal'),
                          'the closure notice explains the reason')
                    await pg.click('#banFb')
                    await pg.wait_for_selector('#fbBody')
                    await pg.locator('[data-pa="fbTopic"]').first.click()
                    await pg.fill('#fbBody','Klage fra en syntetisk konto')
                    async with pg.expect_request('**/rpc/fb_send2'):
                        await pg.click('[data-pa="fbSend"]')
                    await pg.wait_for_selector('.fb-ok')
                    await pg.evaluate('async()=>{save(); await cloudSaveSoon(false,true); await cloudBeat(true)}')
                check(shown and 'fb_send2' in calls and refused() and await unused() and
                      await pg.evaluate('CLOUD.banned && S.cash===101000'), 'closed account can appeal with its local game intact', calls[:12])
            elif case == 'ban503':
                check(await pg.is_visible('#cgRetry') and refused() and await unused() and
                      await pg.evaluate('!CLOUD.banned && !CLOUD.ready && !SIMREADY'), 'ban check unavailable blocks startup', calls[:10])
            elif case in ('other400','unknown'):
                check(await pg.is_visible('#cgTransferRetry') and refused() and await unused() and
                      await pg.evaluate('!CLOUD.banned && !CLOUD.ready && !SIMREADY'),
                      'unconfirmed ban never releases the gate: '+case, calls[:10])
            else:
                gate = await pg.evaluate(GATE)
                login = gate and gate['inn'] and not gate['later'] and 'Innloggingen må fornyes' in gate['text']
                if login:
                    for w, h in [(1280,800), (800,1280), (844,390), (390,844)]:
                        await pg.set_viewport_size({'width':w,'height':h})
                        await pg.locator('#cgIn').click(trial=True, timeout=10000)
                        if case == 'lost': await pg.screenshot(path=f'renew-{w}.png')
                    await pg.click('#cgIn')
                check(login and 'Sjekk nettet' not in gate['text'] and
                      await pg.evaluate("raw=>!CLOUD.ready && !SIMREADY && __AK.signIns===1 && !document.querySelector('#cgOffline') && saveRaw()===raw",raw),
                      'startup offers sign-in without saving or opening an old game: '+case, gate)
                if login and case == '401':
                    async with pg.expect_navigation():
                        await pg.click('#cgRetry')
                    await pg.wait_for_selector('#cgIn')
                    check(await pg.evaluate('!CLOUD.ready && !SIMREADY'), 'retry reloads the page and checks access again')
            if case not in ('other400','unknown','ban503'):
                check(not await pg.evaluate("Object.keys(CLOUD.errSeen).some(k=>/^SAVE_(FETCH|START)_FAILED:/.test(k))"),
                      'account state is not reported as a fetch failure: '+case)
            check(not errors and not any(f.startswith('save_put') or f=='save_beat' for f in calls),
                  'no page errors or writes before a confirmed claim: '+case, errors)
        finally:
            await ctx.close()


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        ctx = await br.new_context(viewport={'width': 1100, 'height': 800}); pg = await ctx.new_page(); errs = []; cons = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.on('console', lambda m: cons.append(m.text) if m.type == 'error' else None)
        await pg.add_init_script(STUB); await pg.route('https://sb.test/**', handle)
        await boot(pg)
        # 1. signed in: the save reaches the account with the token
        r1 = await pg.evaluate(PLAYED, 101000)
        check(DB['row'] and (DB['row']['summary'] or {}).get('cash') == 101000 and 'Lagret på kontoen kl.' in r1['text'], '1. signed in, the save reaches the account', {'r1': r1})
        startup_raw = await pg.evaluate('saveRaw()')
        startup_theirs = await pg.evaluate("raw => rawCode(JSON.stringify({...JSON.parse(raw), cash:777777}))", startup_raw)
        # 2. WorkOS turns the refresh down
        n0 = len(DB['calls'])
        await pg.evaluate("() => { __AK.lost = true; if (__AK.fail) __AK.fail({signIn:() => {}}); }")
        await pg.wait_for_timeout(300)
        g2 = await pg.evaluate(GATE)
        r2 = await pg.evaluate(PLAYED, 202000)
        bare = [c for c in DB['calls'][n0:] if not c[1] and c[0] not in ('tm_error', 'tm_perf')]
        told = [c for c in cons if 'Innloggingen gikk ut midt i spillet (refresh' in c]
        check(bool(g2) and g2['inn'] and g2['later'] and 'Innloggingen har gått ut' in g2['text'], '2. the refresh turned down: the player is told at once, with «Logg inn» and «Senere»', {'g2': g2})
        check('gått ut' in r2['text'] and (DB['row']['summary'] or {}).get('cash') == 101000 and not bare, '2. the status line says it, and nothing goes to the account without a token', {'r2': r2, 'bare': bare[:5]})
        check(len(told) == 1, '2. the error is reported once, with what we know of why', told[:2] or cons[-3:])
        # 3. «Senere» closes it; back on the screen, it comes again
        await pg.click('#cgLater'); g3a = await pg.evaluate(GATE)
        await pg.evaluate("() => { Object.defineProperty(document, 'hidden', {configurable:true, get:() => false}); document.dispatchEvent(new Event('visibilitychange')); }")
        g3b = await pg.evaluate(GATE)
        check(g3a is None and bool(g3b) and g3b['inn'], '3. «Senere» closes it, and it comes back when the page is on the screen again', {'after': g3a, 'back': bool(g3b)})
        # 4. «Logg inn»: the game saved on the device first, then to WorkOS
        await pg.evaluate("() => { S.cash = 303000; }")
        await pg.click('#cgIn')
        r4 = await pg.evaluate("() => ({ins:__AK.signIns, cash:JSON.parse(localStorage.getItem(KEY)).cash})")
        check(r4['ins'] == 1 and r4['cash'] == 303000, '4. «Logg inn» saves the game on the device, then goes to WorkOS', r4)
        # 5. back signed in: the game played here since goes on, and reaches the account
        n5 = len(DB['calls']); await pg.reload(); await pg.wait_for_function(READY, timeout=240000)   # (the stand-in starts signed in again, as back from WorkOS)
        r5 = await pg.evaluate("(async () => { for (let i = 0; i < 200 && CLOUD.saving; i++) await new Promise(r => setTimeout(r, 50)); const c = S.cash; save(); CLOUD.headT = 0; await cloudSaveSoon(false, true); return {cash:c, lost:!!CLOUD.lost, text:cloudStatusText()}; })()")
        check(r5['cash'] == 303000 and not r5['lost'] and (DB['row']['summary'] or {}).get('cash') == 303000, '5. back signed in: the game played on the device goes on and reaches the account', {'r5': r5, 'row': DB['row']['summary']})
        # 5b. the refresh fails for a moment: nothing goes without a token, nothing is told, and the save gets there once the token is back
        nb = len(DB['calls'])
        await pg.evaluate("() => { __AK.flaky = true; }")
        rb1 = await pg.evaluate(PLAYED, 350000)
        # (the network down as the phone wakes is the network, not the sign-in: the player is not told to sign in, and the error list
        #  does not get «401», as it did not before the call stopped going without a token)
        eb = await pg.evaluate("(async () => { try { await cloudRpc('news_get', {}, {now:true}); return null; } catch (e){ return {msg:String(e.message), why:cloudWhy(e), noise:errNoise(String(e))}; } })()")
        bareb = [c for c in DB['calls'][nb:] if not c[1] and c[0] not in ('tm_error', 'tm_perf', 'sp_now', 'sp_paint')]
        gb = await pg.evaluate(GATE)
        await pg.evaluate("() => { __AK.flaky = false; RPCB.clear(); }")   # (the back-off after the failed save, as if its minutes had passed)
        rb2 = await pg.evaluate(PLAYED, 360000)
        check(not bareb and gb is None and not await pg.evaluate("!!CLOUD.lost") and (DB['row']['summary'] or {}).get('cash') == 360000
              and eb and eb['why'] == 'nett' and eb['noise'],
              '5b. a refresh failing for a moment: no call went without a token, the player is not told, a network fault stays one, and the save got there after', {'bare': bareb[:6], 'gate': bool(gb), 'err': eb, 'rb1': rb1, 'rb2': rb2})
        # 5c. ten minutes without a save reaching the account (#515)
        DB['refuse'] = True
        await pg.evaluate("() => { RPCB.clear(); }")
        await pg.evaluate(PLAYED, 370000); c0 = await pg.evaluate(STRIP)   # (one refused round: under ten minutes)
        await pg.evaluate("() => { CLOUD.behindSince = Date.now() - 11 * 60000; RPCB.clear(); Object.defineProperty(navigator, 'onLine', {configurable:true, get:() => false}); }")
        await pg.evaluate(PLAYED, 375000); c1 = await pg.evaluate(STRIP)   # (offline: the status line says it already)
        await pg.evaluate("() => { delete navigator.onLine; RPCB.clear(); }")
        await pg.evaluate(PLAYED, 380000); c2 = await pg.evaluate(STRIP)
        cg = await pg.evaluate("() => { CLOUD.guest = true; syncBanner(); const b = !!document.getElementById('sbIn'); CLOUD.guest = false; syncBanner(); return b; }")   # (a guest has no sign-in to renew)
        ins0 = await pg.evaluate("() => { S.cash = 385000; return __AK.signIns; }")   # (played on, not yet on the device: «Logg inn på nytt» saves it first)
        if c2 and c2['inn']: await pg.click('#sbIn')
        c3 = await pg.evaluate("() => ({ins:__AK.signIns, cash:JSON.parse(localStorage.getItem(KEY)).cash})")
        DB['refuse'] = 500   # (the server, not the sign-in: the strip stays, without the button, unless the sign-in is lost)
        await pg.evaluate("() => { RPCB.clear(); }")
        await pg.evaluate(PLAYED, 386000); c5 = await pg.evaluate(STRIP)
        cl = await pg.evaluate("() => { CLOUD.lost = true; syncBanner(); const b = !!document.getElementById('sbIn'); CLOUD.lost = false; syncBanner(); return b; }")
        c6 = await pg.evaluate("async () => { CLOUD.lastSave = S.lastReal; CLOUD.lastSeq = S.seq; await cloudSaveSoon(); return !!document.getElementById('syncBanner'); }")   # (nothing left to save: the account has it all)
        DB['refuse'] = False
        await pg.evaluate("() => { RPCB.clear(); }")
        await pg.evaluate(PLAYED, 390000); c4 = await pg.evaluate(STRIP)
        check(c0 is None and c1 is None and bool(c2) and c2['inn'] and 'trygt på denne enheten' in c2['text'] and not cg and c3['ins'] == ins0 + 1 and c3['cash'] == 385000
              and bool(c5) and not c5['inn'] and cl and c6 is False and c4 is None and (DB['row']['summary'] or {}).get('cash') == 390000,
              '5c. ten minutes without a save reaching the account: the strip (not before, not offline), «Logg inn på nytt» when the sign-in is refused or lost (not for a guest, saving first), gone when nothing is left to save and with the next save',
              {'under': c0, 'offline': c1, 'strip': c2, 'guest_btn': cg, 'relog': c3, 'server': c5, 'lost_btn': cl, 'pending_gone': c6, 'after': c4})
        # 6. without AuthKit's word: the first call that asks for a token finds it
        # (the sponsors' list, sent without a token by design 1.5 s after the script has run, ui/10r-sponsor.js: waited for, so it is not counted)
        for _ in range(100):
            if any(c[0] == 'sp_now' for c in DB['calls'][n5:]): break
            await pg.wait_for_timeout(100)
        n6 = len(DB['calls'])
        await pg.evaluate("() => { __AK.lost = true; }")
        r6 = await pg.evaluate(PLAYED, 404000); await pg.wait_for_timeout(300); g6 = await pg.evaluate(GATE)
        bare6 = [c for c in DB['calls'][n6:] if not c[1] and c[0] not in ('tm_error', 'tm_perf')]
        check(bool(g6) and g6['inn'] and 'gått ut' in await pg.evaluate("cloudStatusText()") and not bare6 and any('Innloggingen gikk ut midt i spillet (token' in c for c in cons),
              '6. the same found by a token asked for: told the same way, and no call went without a token (the error report and the frame rate may)', {'g6': bool(g6), 'bare': bare6[:4], 'r6': r6})
        # 7. another device saves while the sign-in is gone here; then the game here is saved (its clock after the other's)
        # (the phone's own game: this one with other money, coded as the game codes a save; the game here set back after)
        phone = await pg.evaluate("async () => { const c = S.cash; S.cash = 999000; const d = await saveCode(); S.cash = c; save(); return d; }")
        other = {'data': phone, 'saved_at': iso(), 'game_t': 99999, 'summary': {'t': 99999, 'day': 70, 'cash': 999000, 'boat': 'Telefonen', 'type': 'trebat', 'fleet': 1},
                 'base_rev': None, 'force': True, 'device': 'd_telefon', 'device_name': 'Telefonen'}
        put4(other); rev7 = DB['row']['rev']
        DB['prev_age'] = 600   # (the phone was last heard from ten minutes ago: the start does not wait for it to hand the game over)
        await pg.wait_for_timeout(50)
        # (the game here as played for minutes since it was last in step: the sync's time put back five minutes)
        await pg.evaluate("() => { save(); const k = syncKey(), s = JSON.parse(localStorage.getItem(k)); s.at -= 300000; localStorage.setItem(k, JSON.stringify(s)); }")
        await pg.reload()
        try: await pg.wait_for_selector('#cgCloud', timeout=120000)   # (before 02.12.2026 the clock picked the game here, and nobody was asked)
        except Exception: pass
        g7 = await pg.evaluate("() => { const g = document.getElementById('cloudGate'); return {text:g ? g.innerText : '', here:!!document.getElementById('cgHere'), cloud:!!document.getElementById('cgCloud')}; }")
        before7 = await pg.evaluate("JSON.parse(saveRaw()).cash")
        DB.pop('copy', None)
        if g7['cloud']:
            async with pg.expect_navigation(timeout=120000): await pg.click('#cgCloud')   # (the account's game is loaded with the page anew)
        await pg.wait_for_function(READY, timeout=240000)
        a7 = await pg.evaluate("({cash:S.cash, lostMark:Object.keys(localStorage).filter(k => k.startsWith('dsb_lost_'))})")
        check(g7['here'] and 'Hvilket spill vil du fortsette med?' in g7['text']   # (steg 197: the guided choice, cloudPick)
               and a7['cash'] == 999000 and not a7['lostMark'] and DB['row']['rev'] == rev7,
              '7. another device saved while the sign-in was gone here: at the next sign-in the player picks, and the account\'s game is had', {'g7': g7['text'][:160], 'a7': a7})
        copy = DB.get('copy') or {}
        archived = await pg.evaluate("async data => (await codeRead(data)).o.cash", copy['data']) if copy.get('data') else None
        check(copy.get('kind') == 'conflict' and archived == before7 and before7 != a7['cash'],
              '7b. the discarded game from the device is in the acknowledged backup', {'before': before7, 'archived': archived})
        # 8. signing out (the account card's «Logg ut»; the stand-in's signOut drops the session and stays on the page) is not a lost sign-in
        await pg.reload(); await pg.wait_for_function(READY, timeout=240000)
        r7 = await pg.evaluate("(async () => { cloudAct('cloudOut'); await cloudToken(); await new Promise(r => setTimeout(r, 200)); return {outs:__AK.outs, lost:!!CLOUD.lost, gate:!!document.getElementById('cloudGate')}; })()")
        check(r7['outs'] == 1 and not r7['lost'] and not r7['gate'], '8. signing out is not taken for a lost sign-in', r7)
        check(not errs, '8. no page errors', errs[:3])
        # (the stand-in above plays AuthKit: the vendored copy must still say what the game listens for, or this test proves nothing)
        ak = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src', 'vendor', 'authkit.js')).read()
        check('"No access token available"' in ak and 'onRefreshFailure' in ak and '_onRefreshFailure).call(this' in ak,
              '8. the AuthKit in src/vendor/ throws «No access token available» and calls onRefreshFailure, as the stand-in does')
        # 9. A pending save across app switches and network breaks (#604). Run synchronously so the
        # mock clock only advances for this sequence. The real requests and recovery are covered by 5c.
        pause = await pg.evaluate("""() => {
          const real = Date.now, start = real(), err = new Error('save_put4 503');
          let minute = 0;
          const fail = m => { minute = m; cloudBehind(true, err); return !!document.getElementById('syncBanner'); };
          const visible = (m, hidden) => { minute = m; Object.defineProperty(document, 'hidden', {configurable:true, value:hidden});
            document.dispatchEvent(new Event('visibilitychange')); };
          const network = (m, online) => { minute = m; Object.defineProperty(navigator, 'onLine', {configurable:true, value:online});
            window.dispatchEvent(new Event(online ? 'online' : 'offline')); };
          try {
            Date.now = () => start + minute * 60000;
            cloudBehind(false);
            const first = fail(0);
            visible(4, true); network(6, false); visible(20, false); network(30, true);
            const resume = fail(31);  // 4 + 1 minutes
            visible(33, true); visible(80, false);
            const under = fail(82), warned = fail(83);  // 4 + 3 + 2, then 4 + 3 + 3
            cloudBehind(false);
            const cleared = !document.getElementById('syncBanner'), fresh = fail(84);
            network(89, false); network(109, true);
            return {first, resume, under, warned, cleared, fresh, early:fail(113), online:fail(114)};
          } finally {
            Date.now = real; delete document.hidden; delete navigator.onLine; cloudBehind(false);
          }
        }""")
        check(not pause['first'] and not pause['resume'] and not pause['under'] and pause['warned'],
              '9a. ten visible online minutes across app switches, excluding overlapping breaks', pause)
        check(pause['cleared'] and not pause['fresh'] and not pause['early'] and pause['online'],
              '9b. success resets the clock, reconnecting only resumes it', pause)
        await ctx.close()
        await startup_access(br, startup_raw, startup_theirs)
        await old_game(br)
        print('11. signed in with another account:'); FAIL.extend('11. ' + w for w in await other_account(br))
        await br.close()
    print('FEIL: ' + ', '.join(FAIL) if FAIL else 'alt OK')
    if FAIL: raise SystemExit(1)
if __name__ == "__main__": asyncio.run(main())
