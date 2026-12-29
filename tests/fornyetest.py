"""A sign-in WorkOS cannot renew right now is not a sign-in that has run out (klynge:8cf4a6d5, 29.12.2026; ui/10f-cloud.js cloudRpc).
The real AuthKit (src/vendor/authkit.js) against a stand-in for WorkOS and for Supabase. When WorkOS answers a refresh with 503, 429 or
408, or another page holds the refresh lock too long, AuthKit keeps the session and throws an error it marks as passing (isTransient).
The game called that «save_put4 401»: three rounds of it were logged as SAVE_AUTH_FAILED, and the strip told the player to sign in
again. Now it is the server or a time-out: nothing sent without a token, nothing logged, no «Logg inn på nytt», and the save goes up
when WorkOS answers again. A refresh refused for good (400) is still told as the sign-in lost, and a token the database refuses three
rounds in a row is still SAVE_AUTH_FAILED.
No 3D frame is drawn, also when it is run with 3D (the gate runs a new test so): on a machine without a graphics chip the frames hold the page
up until the refresh lock's ten seconds have passed, and every answer from WorkOS looked like a time-out (PR #987).
python3 tests/fornyetest.py. Prints OK or FEIL lines."""
import asyncio, base64, json, time
from _env import GAME, boot
from playwright.async_api import async_playwright


def check(ok, what, info=''):
    print(('OK   ' if ok else 'FEIL ') + what + ('' if info == '' else '  ' + json.dumps(info, ensure_ascii=False, default=str)[:500]))


def jwt(sec):
    b = lambda o: base64.urlsafe_b64encode(json.dumps(o).encode()).decode().rstrip('=')
    now = int(time.time())
    return b({'alg': 'none'}) + '.' + b({'sub': 'user_test', 'sid': 's1', 'iat': now, 'exp': now + sec}) + '.x'


CORS = {'access-control-allow-origin': '*', 'access-control-allow-headers': '*', 'access-control-allow-methods': '*'}


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch()
        pg = await (await br.new_context(viewport={'width': 1100, 'height': 800})).new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        st = {'auth': 200, 'put': 200, 'ttl': 1, 'authN': 0, 'puts': []}

        async def workos(route):
            if route.request.method == 'OPTIONS': return await route.fulfill(status=204, headers=CORS)
            st['authN'] += 1
            if st['auth'] != 200: return await route.fulfill(status=st['auth'], headers=CORS, content_type='application/json', body='{"error":"x","error_description":"x"}')
            await route.fulfill(status=200, headers=CORS, content_type='application/json', body=json.dumps({
                'user': {'id': 'user_test', 'email': 'a@test.no'}, 'access_token': jwt(st['ttl']), 'refresh_token': 'rt'}))

        async def rpc(route):
            if route.request.method == 'OPTIONS': return await route.fulfill(status=204, headers=CORS)
            fn = route.request.url.rsplit('/', 1)[-1]
            if fn != 'save_put4': return await route.fulfill(status=200, headers=CORS, content_type='application/json', body='null')
            st['puts'].append((await route.request.all_headers()).get('authorization', ''))
            ok = st['put'] == 200
            await route.fulfill(status=st['put'], headers=CORS, content_type='application/json',
                                body=json.dumps({'ok': True, 'rev': 7, 'saved_at': '2026-12-23T12:00:00Z'}) if ok else '{}')
        await pg.route('**/user_management/authenticate', workos)
        await pg.route('**/rest/v1/rpc/**', rpc)
        await boot(pg, GAME + ('' if 'no3d' in GAME else ',no3d')); await pg.wait_for_timeout(1000)
        kind = await pg.evaluate("""async () => {
          localStorage.setItem('workos:refresh-token:client_test', 'rt'); localStorage.setItem('workos:refresh-token', 'rt');
          CLOUD.guest = false; CLOUD.starting = false; CLOUD.lost = null; CLOUD.ready = true; CLOUD.user = {id:'user_test', email:'a@test.no'}; CLOUD.on = true;
          CLOUD.noPut3 = CLOUD.noPut4 = false; CLOUD.forceNext = false; TAB.held = TAB.lost = false; TAB.rv = 5; if (!S.lastReal) S.lastReal = Date.now();
          CLOUD.ak = await AuthKit.createClient('client_test', {devMode:true, onBeforeAutoRefresh:() => false, onRefreshFailure:() => cloudLost('refresh')});
          window.__ce = []; const ce = console.error; console.error = function(){ __ce.push([].map.call(arguments, a => String(a && a.message || a)).join(' ')); return ce.apply(console, arguments); };
          return (CLOUD.ak.getUser() || {}).id; }""")
        check(kind == 'user_test', 'the real AuthKit is signed in', kind)
        st['auth'] = 503; await pg.wait_for_timeout(1500)   # the token has run out, and the game's own calls get no new one

        async def rounds(n, behind=True):
            """n saves in a row, each as after the wait; behind: the account has been behind for eleven minutes"""
            a = len(st['puts'])
            r = await pg.evaluate("""async ([n, behind]) => { __ce.length = 0; CLOUD.e401 = 0;
              if (behind) CLOUD.behindSince = Date.now() - 11 * 60000;
              for (let i = 0; i < n; i++){ RPCB.clear(); CLOUD.saving = false; CLOUD.forceAt = 0; CLOUD.receipt = null; CLOUD.lastSave = 0; S.seq = (S.seq || 0) + 1; await cloudSaveSoon(); }
              const b = document.getElementById('syncBanner');
              return {logged:__ce.filter(s => /SAVE_|save_put4/.test(s)), e401:CLOUD.e401 || 0, why:CLOUD.behind && CLOUD.behind.why, strip:!!b, inn:!!document.getElementById('sbIn'), lost:!!CLOUD.lost, saved:CLOUD.lastSave > 0, stat:CLOUD.stat}; }""", [n, behind])
            r['sendt'] = len(st['puts']) - a
            return r

        for code in (503, 429, 408):
            st['auth'] = code; n0 = st['authN']
            r = await rounds(3)
            check(st['authN'] > n0 and r['sendt'] == 0 and not r['lost'] and not r['saved'] and r['stat'] == 'error', 'WorkOS answers %d: the session is kept, and nothing is sent without a token' % code, r)
            check(r['logged'] == [] and r['e401'] == 0, 'WorkOS answers %d three rounds: not logged as a sign-in that ran out' % code, r['logged'])
            check(r['strip'] and r['why'] == 'server' and not r['inn'], 'WorkOS answers %d: the strip says the save waits, and does not ask for a new sign-in' % code, {'why': r['why'], 'inn': r['inn']})

        # another page holds the refresh lock: AuthKit gives up after ten seconds (two goes a token), shortened here
        st['auth'] = 200
        await pg.evaluate("""() => { const t = AbortSignal.timeout; window.__at = t; AbortSignal.timeout = ms => t.call(AbortSignal, Math.min(ms, 200));
          return new Promise(got => { navigator.locks.request('WORKOS_REFRESH_SESSION', () => new Promise(r => { window.__slipp = r; got(); })); }); }""")
        r = await rounds(3)
        check(r['logged'] == [] and r['e401'] == 0 and r['why'] == 'tid' and not r['inn'] and not r['lost'] and r['sendt'] == 0, 'another page holds the refresh lock: a time-out, not a sign-in that ran out', r)
        await pg.evaluate("() => { AbortSignal.timeout = window.__at; window.__slipp(); }")

        st['ttl'] = 3600
        r = await rounds(1, False)
        check(r['saved'] and r['sendt'] == 1 and st['puts'][-1].startswith('Bearer ey') and not r['strip'], 'WorkOS answers again: the save reaches the account, and the strip goes', r)

        st['put'] = 401
        r = await rounds(3)
        check(len(r['logged']) == 1 and 'SAVE_AUTH_FAILED' in r['logged'][0] and r['why'] == 'innlogging' and r['inn'], 'a token the database refuses three rounds in a row is still logged, with the way to sign in', r)

        st['put'] = 200; st['auth'] = 400
        r = await rounds(1)   # (the token is good: no refresh is asked for)
        r = await pg.evaluate("async () => { CLOUD.forceAt = 0; await cloudToken(true); const g = document.getElementById('cloudGate'); return {lost:!!CLOUD.lost, inn:!!(g && document.getElementById('cgIn'))}; }")
        check(r['lost'] and r['inn'], 'a refresh refused for good (400) is still told as the sign-in lost', r)
        print('errors:', errs[:3]); await br.close()

asyncio.run(main())
