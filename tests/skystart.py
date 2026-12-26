"""The start asks the sign-in and the account beside the map (25.12.2026; ui/10f-cloud.js cloudWarm). Before, the clock, the sign-in, the
hello, the claim and the account's game were asked one after the other once the map was in: 1.0 s of some 3.2 s in the median start.
Here every answer from the cloud and the page's clock takes 400 ms, and the map 2.5 s more than it does. Checks, a signed-in player:
  1. from the map in to the game about to be built (BOOTW.steps «innlogging og skyen») under 1000 ms; one after the other it is 1.6 s and more
  2. the game is not taken from another device (save_claim) before the map is in, and the account's game is fetched once
  3. another device saved after the early read: the account's game is read again, and the newest one is played
  4. the map never comes: the claim is never sent
  5. the early hello and read fail (503): the start asks again, goes on with the account's game and knows the account's purchases,
     consent and admin flag
  6. the early sign-in fails (a line gone just as the page opened): it is tried once more when the map is in
  7. a guest back from registering: nothing is asked of the account before guest_merge has moved the game
  8. no page errors
Seen red before the change: 1 (over 2000 ms); 5 with the early hello's failure taken as the answer (Codex on #1045);
6 with the early sign-in's. python3 tests/skystart.py. Prints OK or FEIL."""
import asyncio, json, time
from datetime import datetime, timezone
from playwright.async_api import async_playwright
from _env import GAME, boot

CFG = {'hosts': ['127.0.0.1', 'localhost'], 'supabaseUrl': 'https://sb.test', 'supabaseAnon': 'anon_test', 'workosClientId': 'client_test'}
STUB = """window.DSB_CLOUD = %s;
window.DSB_AUTHKIT = {createClient: () => new Promise((r, no) => setTimeout(() => sessionStorage.getItem('ak_fail') ? (sessionStorage.removeItem('ak_fail'), no(new TypeError('Failed to fetch'))) : r({getUser: () => ({id:'user_start', email:'start@test.no'}), getAccessToken: async () => 'tok_start',
  signIn: () => {}, signUp: () => {}, signOut: () => {}}), 400))};""" % json.dumps(CFG)
URL = GAME.replace('#', '#world,no3d,', 1)
LAG = 0.4
iso = lambda t=None: datetime.fromtimestamp(t or time.time(), timezone.utc).isoformat()
DB = {}
bad = []


def check(ok, what, d=None):
    print(('OK   ' if ok else 'FEIL ') + what, json.dumps(d, ensure_ascii=False, default=str)[:500] if d is not None else '', flush=True)
    if not ok: bad.append(what)


def fresh(**kw):
    DB.clear(); DB.update(row=None, calls=[], map_at=0, map_dead=False, map_lag=0, bump=None, fail=set(), lag=0); DB.update(kw)


async def cloud(route):
    req = route.request; fn = req.url.rsplit('/', 1)[-1]
    try: b = json.loads(req.post_data or '{}')
    except Exception: b = {}
    DB['calls'].append((fn, time.time())); st = 200; r = ''
    if DB['lag']: await asyncio.sleep(DB['lag'])
    n = sum(1 for c in DB['calls'] if c[0] == fn)
    if fn in DB['fail'] and n == 1: st, r = 503, {'message': 'down'}
    elif fn == 'tm_hello': r = {'consent': False, 'owned': ['takt_ting'], 'admin': True}
    elif fn == 'guest_merge': r = {'merged': True, 'save': False}
    elif fn == 'save_get':
        r = dict(DB['row']) if DB['row'] else None
        # (the other device saves right after the first read)
        if DB['bump'] and n == 1: DB['row'] = DB['bump']
    elif fn == 'save_claim': r = {'ok': True, 'rev': DB['row']['rev'], 'now': iso(), 'prev_dev': None, 'prev_age': None} if DB['row'] else {'ok': False, 'now': iso()}
    elif fn in ('save_head', 'save_beat'): r = {k: v for k, v in DB['row'].items() if k != 'data'} if DB['row'] else None
    elif fn == 'save_put4':
        rev = (DB['row'] or {}).get('rev', 0) + 1
        DB['row'] = {k: b.get(k) for k in ('data', 'saved_at', 'game_t', 'summary', 'device', 'device_name')}; DB['row'].update(rev=rev, updated_at=iso())
        r = {'ok': True, 'rev': rev, 'saved_at': b['saved_at'], 'updated_at': iso()}
    await route.fulfill(status=st, content_type='application/json', body=r if isinstance(r, str) else json.dumps(r))


async def site(route):
    req = route.request
    if req.method == 'HEAD' and '?clock=' in req.url:
        if DB['lag']: await asyncio.sleep(DB['lag'])
        return await route.fulfill(status=200, headers={'Date': time.strftime('%a, %d %b %Y %H:%M:%S GMT', time.gmtime())})
    if '/map/' in req.url:
        if DB['map_dead']: return await route.abort()
        if DB['map_lag'] and not DB['map_at']: await asyncio.sleep(DB['map_lag'])
    await route.continue_()


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--disable-gpu-compositing'])
        ctx = await br.new_context(viewport={'width': 1000, 'height': 760}); pg = await ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.add_init_script(STUB); await pg.route('https://sb.test/**', cloud); await pg.route('http://**/*', site)
        ready = lambda: pg.wait_for_function("typeof BOOTW !== 'undefined' && BOOTW.done && !document.getElementById('cloudGate')", timeout=60000)
        first = lambda fn: next((t for f, t in DB['calls'] if f == fn), None)
        count = lambda fn: sum(1 for f, _ in DB['calls'] if f == fn)

        async def again(**kw):   # the game opened again, with what the account has kept
            await pg.evaluate("SAVE_OFF = true"); row = DB['row']; fresh(row=row, **kw)
            await pg.reload()

        # a game begun and saved, on the account as well
        fresh(); await boot(pg, URL)
        await pg.evaluate("async () => { S.boatName = 'Startbåten'; S.cash = 111000; save(); await cloudSaveSoon(false, true); }")
        check(DB['row'] and DB['row']['summary']['cash'] == 111000, 'spillet ligger på kontoen', (DB['row'] or {}).get('rev'))

        await again(lag=LAG, map_lag=2.5); await ready()
        r = await pg.evaluate("({steps:BOOTW.steps, cash:S.cash, off:WCLOCK.off, on:WCLOCK.on, map0:performance.timeOrigin + BOOTW.steps['kart og data']})")
        ms = r['steps'].get('innlogging og skyen')
        check(ms is not None and ms < 1000, 'fra kartet er inne til spillet bygges: under 1000 ms med svar på 400 ms', r['steps'])
        check(first('save_claim') and first('save_claim') * 1000 > r['map0'] - 20, 'spillet tas ikke over fra en annen enhet før kartet er inne', {'etter_kartet_ms': round(first('save_claim') * 1000 - r['map0'])})
        check(count('save_get') == 1 and count('tm_hello') == 1 and r['cash'] == 111000, 'kontoens spill hentes én gang, og det er det som spilles', {'save_get': count('save_get'), 'cash': r['cash']})
        check(r['on'] and r['off'] != 0 and abs(r['off']) < 1500, 'klokka er stilt etter serveren', r['off'])

        # another device plays on and saves between the early read and the claim
        await pg.evaluate("async () => { save(); await cloudSaveSoon(false, true); }")
        old = dict(DB['row'])
        await pg.evaluate("async () => { S.cash = 222000; save(); await cloudSaveSoon(false, true); }")
        newer = dict(DB['row'], device='annen', device_name='iPhone', saved_at=iso(time.time() + 5)); here = dict(old, rev=newer['rev'] - 1)
        await pg.evaluate("""([at, rv]) => { SAVE_OFF = true; const o = JSON.parse(localStorage.getItem(KEY)); o.cash = 111000; o.lastReal = Date.now() - 1000; localStorage.setItem(KEY, JSON.stringify(o));
          localStorage.setItem(syncKey(), JSON.stringify({rev:at, at:o.lastReal, rv, sq:o.seq})); sessionStorage.removeItem('dsb_pulled'); }""", [here['saved_at'], here['rev']])
        DB['row'] = here; fresh(row=here, bump=newer, map_lag=1.5); await pg.reload()
        await pg.wait_for_function("typeof BOOTW !== 'undefined' && BOOTW.done && S.cash === 222000 && !document.getElementById('cloudGate')", timeout=120000)
        check(count('save_get') >= 2, 'en annen enhet lagret i mellomtida: det nyeste spillet hentes og spilles', {'save_get': count('save_get'), 'cash': await pg.evaluate("S.cash")})

        # the early answers fail: asked again in the gate
        await again(fail={'tm_hello', 'save_get'}, map_lag=1.0)
        try: await ready()
        except Exception: pass   # (one after the other the one answer that failed stops the start at «Prøv igjen»)
        check(count('save_get') == 2 and await pg.evaluate("CLOUD.ready && S.cash === 222000"), 'det tidlige svaret feiler: spillet hentes på nytt, og starten går videre', {'save_get': count('save_get')})
        h = await pg.evaluate("({consent:CLOUD.consent, owned:CLOUD.owned, admin:CLOUD.admin})")
        check(count('tm_hello') == 2 and h == {'consent': False, 'owned': ['takt_ting'], 'admin': True}, 'det tidlige svaret feiler: kjøpene, samtykket og admin-flagget hentes på nytt', dict(h, tm_hello=count('tm_hello')))

        # the early sign-in fails
        await pg.evaluate("sessionStorage.setItem('ak_fail', '1')"); await again(map_lag=1.0)
        try: await ready()
        except Exception: pass
        check(await pg.evaluate("CLOUD.ready && S.cash === 222000 && !sessionStorage.getItem('ak_fail')"), 'den tidlige innloggingen feiler: den prøves på nytt når kartet er inne, og starten går videre', {'save_get': count('save_get'), 'gate': await pg.evaluate("(document.getElementById('cloudGate') || {}).innerText || null")})

        # the map never comes
        await again(map_dead=True); await pg.wait_for_timeout(9000)
        check(count('save_get') >= 1 and count('save_claim') == 0, 'kartet kommer aldri: spillet tas ikke fra den andre enheten', {'save_get': count('save_get'), 'save_claim': count('save_claim')})

        # a guest back from registering
        DB['map_dead'] = False; await pg.evaluate("localStorage.setItem('dsb_guest_code', JSON.stringify({code:'abc', gid:'gjest'}))")
        row = DB['row']; fresh(row=row, map_lag=1.0, lag=0.1); await pg.reload(); await ready()
        order = [f for f, _ in DB['calls'] if f in ('guest_merge', 'tm_hello', 'save_get', 'save_claim')]
        check(order[:1] == ['guest_merge'] and 'save_claim' in order, 'etter registreringen flyttes gjestens spill først', order)
        check(not [e for e in errs if 'map' not in e.lower()], 'ingen sidefeil', errs[:3])
        await br.close()
    print('FEIL: %d' % len(bad) if bad else 'alt OK')

asyncio.run(main())
