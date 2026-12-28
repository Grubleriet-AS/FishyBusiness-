"""An older page of the game on the same device never goes over the day played since (tilbakemelding #1976; ui/10f-cloud.js cloudConflict,
cloudSync). A page left open since the morning wakes before it is told another page has the game (Chromium hands a page another page's
localStorage write a moment late), and sends its morning. The account refuses it, but the save there is this same device's own, and «the last
one saved goes on» compared it with S.lastReal, which is now on any page that lives: the morning was forced over the day without a word.
1. The count of the saves tells the older page: the day on the account goes on, never replaced, and the morning is kept there too.
2. The same when the account does not answer in the middle of it and is asked again (cloudRecheck, cloudSync),
and the day's last save was never answered, so the device's own record says nothing about it. 3. A page's own save whose answer was
lost still goes on without a question. 4. As 2 for a guest, who has no copies on the account: the day goes on without «Kopien er ikke
bekreftet på kontoen», which no answer could close, and the morning is the earlier save on the device. Prints OK or FEIL."""
from _env import GAME, boot
import asyncio, json
from playwright.async_api import async_playwright

bad = []
def check(c, msg, d=None):
    print(('OK   ' if c else 'FEIL ') + msg, '' if c else json.dumps(d, ensure_ascii=False, default=str)[:600])
    if not c: bad.append(msg)

CFG = {'hosts': ['127.0.0.1', 'localhost'], 'supabaseUrl': 'https://sb.test', 'supabaseAnon': 'anon_test', 'workosClientId': 'client_test'}
STUB = """window.DSB_CLOUD = %s;
window.DSB_AUTHKIT = {createClient: async () => ({getUser: () => window.__noUser ? null : ({id:'user_fane', email:'fane@test.no'}), getAccessToken: async () => 'tok_fane',
  signIn: () => {}, signUp: () => {}, signOut: () => {}})};""" % json.dumps(CFG)
READY = "typeof SIMREADY !== 'undefined' && SIMREADY && !document.getElementById('cloudGate')"
DB = {'row': None, 'forced': [], 'side': [], 'drop': False, 'getfail': 0}
HEAD = ('rev', 'saved_at', 'game_t', 'summary', 'device', 'device_name', 'updated_at', 'active_dev', 'active_name')

def put4(b):
    cur = DB['row']
    if cur and cur['rev'] != b.get('base_rev') and not b.get('force'):
        return {'ok': False, 'moved': cur['device'] != b['device'], 'taken': cur['active_dev'] != b['device'], 'cloud': {k: cur[k] for k in HEAD}}
    if b.get('force'): DB['forced'].append((b['summary'] or {}).get('cash'))
    rev = (cur['rev'] if cur else 0) + 1
    DB['row'] = {**{k: b[k] for k in ('data', 'saved_at', 'game_t', 'summary', 'device', 'device_name')}, 'rev': rev, 'updated_at': b['saved_at'],
                 'active_dev': b['device'], 'active_name': b['device_name']}
    return {'ok': True, 'rev': rev, 'saved_at': b['saved_at'], 'updated_at': b['saved_at']}

async def handle(route):
    req = route.request; fn = req.url.split('?')[0].rsplit('/', 1)[-1]
    try: b = json.loads(req.post_data or '{}')
    except Exception: b = {}
    cur = DB['row']; r = ''
    if fn == 'signup': r = {'access_token': 'gtok', 'refresh_token': 'grt', 'expires_in': 3600, 'user': {'id': 'g-1'}}
    elif fn == 'tm_hello': r = {'consent': False, 'owned': []}
    elif fn == 'save_get':
        if DB['getfail']: DB['getfail'] -= 1; return await route.fulfill(status=500, content_type='application/json', body='{}')
        r = cur
    elif fn in ('save_head', 'save_beat'): r = {k: cur[k] for k in HEAD} if cur else None
    elif fn == 'save_claim': r = {'ok': True, 'rev': cur['rev'], 'prev_dev': cur['active_dev'], 'prev_age': 1} if cur else {'ok': False, 'now': '2026-12-28T12:00:00+00:00'}
    elif fn == 'save_put4':
        r = put4(b)
        if DB['drop']: DB['drop'] = False; return await route.abort()
    elif fn == 'save_side_put': DB['side'].append((b.get('summary') or {}).get('cash')); r = {'ok': True, 'id': len(DB['side'])}
    elif fn == 'save_keep_cloud': r = {'ok': True}
    await route.fulfill(status=200, content_type='application/json', body=r if isinstance(r, str) else json.dumps(r))

PLAY = """async cash => { for (let i = 0; i < 40; i++) save(); S.cash = cash;
  for (let i = 0; i < 60 && CLOUD.saving; i++) await new Promise(r => setTimeout(r, 100));   // (one save at a time: one on its way would be the last)
  await cloudSaveSoon(false, true); return {cash:S.cash, seq:S.seq, rv:TAB.rv}; }"""
# the older page wakes before the newer page's mark has reached it: it still reads its own
LATE = """() => { const g = Storage.prototype.getItem, own = JSON.stringify({tab:TAB.id, at:TAB.at}); window.__late = true;
  Storage.prototype.getItem = function(k){ return window.__late && k === KEY_OWN ? own : g.call(this, k); }; }"""

async def day(ctx, errs, morning, evening, drop=False):
    """the page of the morning, and one opened after it that played the day; returns both"""
    A = await ctx.new_page(); A.on('pageerror', lambda e: errs.append(str(e))); await boot(A)
    await A.evaluate("() => { S.intro = true; S.tut = 0; }"); a = await A.evaluate(PLAY, morning)
    B = await ctx.new_page(); B.on('pageerror', lambda e: errs.append(str(e))); B.set_default_timeout(120000)
    await A.evaluate(LATE)
    await B.goto(GAME); await B.wait_for_function(READY, timeout=120000)
    DB['drop'] = drop   # (the day's last save reaches the account, and the answer never comes back: the device still counts from the morning)
    b = await B.evaluate(PLAY, evening)
    check(DB['row']['summary']['cash'] == evening and b['seq'] > a['seq'] and DB['row']['rev'] > (a['rv'] or 0) > 0 and not DB['drop'], 'the day is played on the newer page and is on the account', {'a': a, 'b': b, 'row': DB['row']['summary']})
    return A, B

async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        for n, fail in ((1, 0), (2, 1), (4, 1)):
            DB.update(row=None, forced=[], side=[]); guest = n == 4
            ctx = await br.new_context(viewport={'width': 1280, 'height': 800}); await ctx.add_init_script(('window.__noUser = 1;' if guest else '') + STUB); await ctx.route('https://sb.test/**', handle); errs = []
            A, B = await day(ctx, errs, 100000, 900000, n != 1)
            check(await A.evaluate("isGuest()") == guest, '%d. the player is %s' % (n, 'a guest' if guest else 'signed in'))
            await B.close()   # (the newer page is ended by the phone; the older one is what is left on the screen)
            DB['getfail'] = fail
            await A.evaluate("""async () => { window.__old = 1; S.cash = 100001;
              for (let i = 0; i < 60 && CLOUD.saving; i++) await new Promise(r => setTimeout(r, 100));
              cloudSaveSoon(false, true); window.__st = {saving:CLOUD.saving, lost:TAB.lost, held:TAB.held, ready:CLOUD.ready, rv:TAB.rv}; }""")
            if fail:
                try: await A.wait_for_function("!!CLOUD.unsure", timeout=60000)
                except Exception: pass
                check(await A.evaluate("!!CLOUD.unsure"), '%d. the account that does not answer is asked again, and nothing goes up meanwhile' % n, {'forced': DB['forced']})
                await A.evaluate("() => { cloudRecheck(); }")
            # what the older page comes to: the account's game loaded (the page is a new one then), or its own forced over it
            stop = False   # (the card that asks for a copy on the account)
            for _ in range(240):
                if DB['forced']: break
                try:
                    stop = await A.evaluate("!!document.getElementById('cgSideRetry')")
                    if stop: break
                    if await A.evaluate("typeof window.__old === 'undefined' && " + READY): break
                except Exception: pass   # (the page is loading)
                await asyncio.sleep(0.25)
            check(not stop, '%d. the player is not stopped by a copy that is not confirmed' % n)
            if not stop: await A.wait_for_function(READY, timeout=120000)
            s = await A.evaluate("({cash:S.cash, old:!!window.__old, note:(document.getElementById('toast') || {}).textContent || '', prev:JSON.parse(localStorage.getItem(KEY_PREV) || '{}').cash})")
            check(not DB['forced'] and DB['row']['summary']['cash'] == 900000, '%d. the morning is never forced over the day on the account' % n, {'forced': DB['forced'], 's': s, 'row': DB['row']['summary']['cash']})
            check(s['cash'] == 900000 and not s['old'], '%d. the older page goes on with the day' % n, s)
            if guest: check(s['prev'] == 100001 and not DB['side'], '%d. and the morning is the earlier save on the device' % n, {'s': s, 'side': DB['side']})
            else: check(DB['side'] == [100001], '%d. and the morning is kept on the account' % n, DB['side'])
            check(not errs, '%d. no page errors' % n, errs[:3]); await ctx.close()
        # 3. one page, a save that reached the account and was never answered: its own game goes on, no question
        DB.update(row=None, forced=[], side=[])
        ctx = await br.new_context(viewport={'width': 1280, 'height': 800}); await ctx.add_init_script(STUB); await ctx.route('https://sb.test/**', handle)
        A = await ctx.new_page(); await boot(A); await A.evaluate("() => { S.intro = true; S.tut = 0; }"); await A.evaluate(PLAY, 100000)
        DB['drop'] = True; await A.evaluate(PLAY, 200000); await A.evaluate("() => { RPCB.clear(); }")
        sent = DB['row']['summary']['cash']
        await A.evaluate("async () => { S.cash = 300000; save(); await cloudSaveSoon(false, true); }")
        for _ in range(240):
            if DB['row']['summary']['cash'] == 300000: break
            await asyncio.sleep(0.25)
        check(sent == 200000 and DB['row']['summary']['cash'] == 300000 and not await A.evaluate("!!document.getElementById('cgCloud')"), '3. a save never answered: the same page goes on without a question', {'sent': sent, 'cash': DB['row']['summary']['cash'], 'page': await A.evaluate("({stat:CLOUD.stat, saving:CLOUD.saving, choosing:CLOUD.choosing, unsure:CLOUD.unsure, force:CLOUD.forceNext, cash:S.cash, seq:S.seq, rv:TAB.rv, gate:(document.getElementById('cloudGate') || {}).innerText})")})
        await ctx.close(); await br.close()
    print('FEIL: ' + ', '.join(bad) if bad else 'alt OK')
asyncio.run(main())
