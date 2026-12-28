"""«Ferdig nå» bought and used in a page that another page of the same device passes by is never lost (sak #583, 12.12.2026;
ui/10i-shop.js srvApply 5, yardSure, haillTell1). Back from the payment there were two pages: the new one read the game a moment before
the older one got the purchase, and the older one had not seen the new one's mark yet (localStorage reaches another page a moment later).
It finished the yard job in its own game and told the server at once that the purchase was used; then it was passed by, and the game that
went on had the job still running and nothing on the server to finish it with. Two pages against a stand-in for the account:
  1. the older page gets the purchase after the new one has read the game, and is passed by: it tells the server nothing, and the page
     that has the game finishes the job with the purchase, which is used once. The account ends with that game
  2. a page passed by asks for no purchases (shop_state delivers them), so nothing is delivered to a game that is not played
  3. closed right after the purchase: the use is in the save, so the next start gives nothing more and tells the server once
  4. another purchase while the first is not told yet is delivered at once, and an answer from the server read before the use was told
     never comes back as a credit
KYST_LITE=1 python3 tests/yardtab.py. Prints OK or FEIL lines."""
import asyncio, json, time
from datetime import datetime, timezone
from _env import GAME, boot
from playwright.async_api import async_playwright

CFG = {'hosts': ['127.0.0.1', 'localhost'], 'supabaseUrl': 'https://sb.test', 'supabaseAnon': 'anon_test', 'workosClientId': 'client_test'}
STUB = """window.DSB_CLOUD = %s;
window.DSB_AUTHKIT = {createClient: async () => ({getUser: () => ({id:'user_yard', email:'yard@test.no'}), getAccessToken: async () => 'tok_yard',
  signIn: () => {}, signUp: () => {}, signOut: () => {}})};""" % json.dumps(CFG)
READY = "typeof SIMREADY !== 'undefined' && SIMREADY && !document.getElementById('cloudGate')"
FAIL = []
def check(ok, what, info=None):
    print(('OK ' if ok else 'FEIL ') + what + ('' if info is None else ' ' + json.dumps(info, ensure_ascii=False, default=str)[:600]))
    if not ok: FAIL.append(what)

# the account: one save row with its revision (save_put4 as the SQL counts it), the grants (shop_state delivers the open ones and lists
# those not used, 20261112200000_hopp.sql) and the calls. slow: the next shop_state is read now and answered that many seconds later
DB = {'row': None, 'calls': [], 'grants': [], 'used': [], 'slow': 0}
iso = lambda: datetime.fromtimestamp(time.time(), timezone.utc).isoformat()
HEAD = ('rev', 'saved_at', 'game_t', 'summary', 'device', 'device_name', 'updated_at', 'active_dev', 'active_name', 'active_since')
def head(): return dict({k: DB['row'][k] for k in HEAD}, now=iso(), active_age=0) if DB['row'] else None
def put4(b):
    cur = DB['row']
    if cur and not b.get('force') and cur['rev'] != b.get('base_rev'): return {'ok': False, 'moved': False, 'taken': False, 'cloud': {k: cur[k] for k in HEAD}}
    DB['row'] = {'data': b['data'], 'saved_at': b['saved_at'], 'game_t': b['game_t'], 'summary': b['summary'], 'rev': (cur['rev'] if cur else 0) + 1, 'device': b['device'],
                 'device_name': b['device_name'], 'updated_at': iso(), 'active_dev': b['device'], 'active_name': b['device_name'], 'active_since': iso()}
    return {'ok': True, 'rev': DB['row']['rev'], 'saved_at': b['saved_at'], 'updated_at': DB['row']['updated_at']}
def state():
    out = []
    for g in DB['grants']:
        if g.get('used'): continue
        o = {'id': g['id'], 'product': 'verft_na', 'data': g['data'], 'held': True}
        if not g.get('done_at'): g['done_at'] = iso(); o['new'] = True
        out.append(dict(o, done_at=g['done_at']))
    return {'v': 4, 't': 0, 'list': out, 'on': None, 'imp': True, 'owned': [], 'pub': None}
async def handle(route):
    req = route.request; fn = req.url.split('?')[0].rsplit('/', 1)[-1]
    try: b = json.loads(req.post_data or '{}')
    except Exception: b = {}
    DB['calls'].append(fn)
    if fn == 'tm_hello': r = {'consent': False, 'owned': []}
    elif fn == 'save_get': r = DB['row']
    elif fn in ('save_head', 'save_beat'): r = head()
    elif fn == 'save_claim': r = {'ok': bool(DB['row']), 'rev': DB['row'] and DB['row']['rev'], 'now': iso(), 'prev_dev': DB['row'] and DB['row']['device'], 'prev_age': 0}
    elif fn in ('save_put4', 'save_put3'): r = put4(b)
    elif fn == 'shop_state':
        r = state(); s, DB['slow'] = DB['slow'], 0
        if s: await asyncio.sleep(s)
    elif fn == 'yard_use':
        g = next((g for g in DB['grants'] if g['id'] == b.get('id') and not g.get('used')), None); DB['used'].append(b.get('id')); r = bool(g)
        if g: g['used'] = True
    else: r = ''
    await route.fulfill(status=200, content_type='application/json', body=r if isinstance(r, str) else json.dumps(r))

# a yard job of five hours on the boat in port, and the game on the device and the account
JOB = """async () => { const q = portById(S.boat.port) || PORTS.find(x => x.mottak); S.intro = true; S.tut = 0; S.boatName = S.boatName || 'Havbris'; S.t = Math.max(S.t || 0, 900);
  S.boat.status = 'port'; S.boat.port = q.id; S.boat.pos = {...q.p}; S.jobs = []; queueJob({kind:'hull', h:5});
  for (let i = 0; i < 200 && CLOUD.saving; i++) await new Promise(r => setTimeout(r, 50)); await cloudSaveSoon(false, true); return S.cur; }"""
IS = """() => ({run:(S.jobs || []).filter(j => YARD_KINDS.includes(j.kind) && j.until != null && j.until > S.t).length, credit:S.yardCredit || 0,
  given:(S.shopGiven || []).slice(), q:(S.yardQ || []).slice(), lost:TAB.lost})"""
CLAIM = "async () => { const n = await shopClaim(); document.getElementById('modal').hidden = true; return n; }"
# the older page reads its own mark as the owner's until __see: the new page's has not reached it yet
STALE = """() => { const get = Storage.prototype.getItem, own = get.call(localStorage, KEY_OWN); window.__see = false;
  Storage.prototype.getItem = function (k){ return k === KEY_OWN && !window.__see ? own : get.call(this, k); }; }"""
SETTLE = 22   # seconds: longer than the page waits before it tells the server (YARD_SURE_MS)

async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        ctx = await br.new_context(viewport={'width': 1100, 'height': 800}); errs = []
        await ctx.add_init_script(STUB); await ctx.route('https://sb.test/**', handle)
        async def page():
            pg = await ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e))); pg.set_default_timeout(120000); return pg
        async def told(pg, ids):
            t0 = time.time()
            while time.time() - t0 < 60 and (DB['used'] != ids or (await pg.evaluate(IS))['q']): await asyncio.sleep(0.5)
        grant = lambda i, boat: DB['grants'].append({'id': i, 'data': {'give': 'yard', 'boat': boat}})

        # ---- 1. the older page gets the purchase after the new one has read the game ----
        A = await page(); await boot(A); cur = await A.evaluate(JOB); await A.evaluate(STALE)
        B = await page(); await B.goto(GAME); await B.wait_for_function(READY); await B.evaluate(CLAIM)
        b0 = await B.evaluate(IS); grant(1, cur)
        n = await A.evaluate(CLAIM); a = await A.evaluate(IS); kept = await A.evaluate("(JSON.parse(localStorage.getItem(KEY)).shopGiven || []).includes(1)")
        check(b0['run'] == 1 and n == 1 and a['run'] == 0 and a['given'] == [1] and kept, '1. (the case) the new page has the job running; the older one, not passed by yet, gets the purchase, finishes the job in its own game and saves it', {'new': b0, 'old': a})
        await A.wait_for_timeout(2400); a = await A.evaluate("() => { window.__see = true; save(); return {lost:TAB.lost}; }")
        await A.wait_for_timeout(SETTLE * 1000); u = DB['used'][:]
        check(a['lost'] and u == [], '1. passed by, it has not told the server that the purchase is used', {'lost': a, 'yard_use': u})
        await B.evaluate(CLAIM); b = await B.evaluate(IS)
        check(b['run'] == 0 and b['credit'] == 0 and 1 in b['given'], '1. the page that has the game finishes the job with the purchase', b)
        await told(B, [1]); b = await B.evaluate(IS)
        check(DB['used'] == [1] and b['q'] == [] and b['credit'] == 0, '1. and it is used once, told by that page', {'yard_use': DB['used'], 'page': b})
        await B.evaluate("async () => { for (let i = 0; i < 5; i++){ await cloudSaveSoon(false, true); await new Promise(r => setTimeout(r, 800)); } }")
        c = await B.evaluate("async d => { const o = (await codeRead(d)).o; return {given:o.shopGiven, seq:o.seq, here:S.seq, run:(o.jobs || (o.fleet || []).flatMap(v => v.jobs || [])).filter(j => YARD_KINDS.includes(j.kind) && j.until > o.t).length}; }", DB['row']['data'])
        check(c['given'] == [1] and c['run'] == 0 and c['here'] - c['seq'] <= 5, '1. the account ends with that game: the purchase in it and the job done', c)

        # ---- 2. a page passed by asks for nothing ----
        k = DB['calls'].count('shop_state'); n = await A.evaluate(CLAIM); k = DB['calls'].count('shop_state') - k
        check(n == 0 and k == 0, '2. a page passed by asks for no purchases', {'n': n, 'shop_state': k})
        await A.close()

        # ---- 3 and 4. two purchases after each other, and the page closed before the server is told ----
        await B.evaluate(JOB); grant(2, cur); n2 = await B.evaluate(CLAIM); b2 = await B.evaluate(IS)
        await B.evaluate(JOB); grant(3, cur); n3 = await B.evaluate(CLAIM); b3 = await B.evaluate(IS)
        check(n2 == 1 and n3 == 1 and b2['run'] == 0 and b3['run'] == 0 and b3['credit'] == 0, '4. a second purchase is delivered at once, also before the first is told as used', {'first': b2, 'second': b3})
        await B.reload(); await B.wait_for_function(READY); await B.evaluate(CLAIM); b = await B.evaluate(IS)
        check(b['run'] == 0 and b['credit'] == 0 and b['given'] == [1, 2, 3], '3. closed right after the purchase: the next start gives nothing more', b)
        await told(B, [1, 2, 3]); await B.evaluate(CLAIM); b = await B.evaluate(IS)
        check(DB['used'] == [1, 2, 3] and b['q'] == [] and b['credit'] == 0, '3. and tells the server once for each', {'yard_use': DB['used'], 'page': b})
        # (the server read before the use was told, and answered after it: asked some seconds before the use is told, answered 8 s later)
        await B.evaluate(JOB); grant(4, cur); await B.evaluate(CLAIM); await B.wait_for_timeout(11000); u0 = DB['used'][:]; DB['slow'] = 8
        await B.evaluate("() => { window.__n = null; shopClaim().then(n => { window.__n = n; }); }"); await told(B, [1, 2, 3, 4]); u = DB['used'][:]
        early = await B.evaluate("window.__n === null"); await B.wait_for_function("window.__n !== null"); b = await B.evaluate(IS)
        check(u0 == [1, 2, 3] and u == [1, 2, 3, 4] and early and b['credit'] == 0 and b['run'] == 0, '4. an answer read before the use was told, and come after it, does not come back as a credit', {'before': u0, 'yard_use': u, 'under way': early, 'page': b})
        check(not errs, 'no page errors', errs[:3])
        await ctx.close(); await br.close()
    print('FEIL: ' + ', '.join(FAIL) if FAIL else 'alt OK')
asyncio.run(main())
