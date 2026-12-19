"""The save as the app goes to the background, when another save is on its way to the account (ui/10f-cloud.js cloudSaveSoon;
tilbakemelding #1478). The tablet sells, an ordinary save (the half-minute round, or the one after the sale) is still on its way, the
player buys ice and closes the app. The beat stops while the page is hidden, so a PC started a while later takes the account's game
without a hand-over: what goes up as the page is hidden is all it gets. Before, the save on hiding gave up when another was on its way,
and the account kept the game from before the ice; the PC started without the last of the tablet's progress. Prints OK or FEIL."""
from _env import GAME, boot
import asyncio, json, time
from datetime import datetime, timezone
from playwright.async_api import async_playwright

TAB = 'Mozilla/5.0 (Linux; Android 14; SM-X200) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36'
PC = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36'
CFG = {'hosts': ['127.0.0.1', 'localhost'], 'supabaseUrl': 'https://sb.test', 'supabaseAnon': 'anon_test', 'workosClientId': 'client_test'}
STUB = """window.DSB_CLOUD = %s;
window.DSB_AUTHKIT = {createClient: async () => ({getUser: () => ({id:'user_close', email:'close@test.no'}), getAccessToken: async () => 'tok_close',
  signIn: () => {}, signUp: () => {}, signOut: () => {}})};""" % json.dumps(CFG)
READY = "typeof SIMREADY !== 'undefined' && SIMREADY && !document.getElementById('cloudGate')"
bad = []
def check(c, msg, d=None):
    print(('OK   ' if c else 'FEIL ') + msg, '' if c else json.dumps(d, ensure_ascii=False, default=str)[:400])
    if not c: bad.append(msg)

# the stand-in for the account: one save row with its revision and the active device (as in tests/synctest.py)
DB = {'row': None, 'puts': 0, 'slow': 0}
iso = lambda: datetime.now(timezone.utc).isoformat()
HEAD = ('rev', 'saved_at', 'game_t', 'summary', 'device', 'device_name', 'updated_at', 'active_dev', 'active_name', 'active_since')
def head(): return dict({k: DB['row'][k] for k in HEAD}, now=iso(), active_age=time.time() - DB['row']['active_at']) if DB['row'] else None
def put4(b):
    cur = DB['row']; other = bool(cur and cur.get('active_dev') and cur['active_dev'] != b['device'])
    if cur and not b.get('force') and (cur['rev'] != b.get('base_rev') or (other and not b.get('handoff'))):
        return {'ok': False, 'moved': cur['device'] != b['device'], 'taken': other, 'cloud': {k: cur[k] for k in HEAD}}
    rev = (cur['rev'] if cur else 0) + 1; DB['puts'] += 1
    DB['row'] = {'data': b['data'], 'saved_at': b['saved_at'], 'game_t': b['game_t'], 'summary': b['summary'], 'rev': rev, 'device': b['device'],
                 'device_name': b['device_name'], 'updated_at': iso(), 'active_dev': b['device'], 'active_name': b['device_name'],
                 'active_at': time.time(), 'active_since': cur['active_since'] if cur and cur.get('active_dev') == b['device'] else iso()}
    return {'ok': True, 'rev': rev, 'saved_at': b['saved_at'], 'updated_at': DB['row']['updated_at']}
def claim(b):
    cur = DB['row']
    if not cur: return {'ok': False, 'now': iso()}
    r = {'ok': True, 'rev': cur['rev'], 'now': iso(), 'prev_dev': cur.get('active_dev'), 'prev_name': cur.get('active_name'),
         'prev_age': time.time() - cur['active_at'] if cur.get('active_at') else None}
    if cur.get('active_dev') != b['device']: cur['active_since'] = iso()
    cur.update(active_dev=b['device'], active_name=b['device_name'], active_at=time.time())
    return r
def beat(b):
    cur = DB['row']
    if not cur: return None
    if cur['active_dev'] == b['device']: cur['active_at'] = time.time()
    return head()

async def device(br, ua):
    ctx = await br.new_context(user_agent=ua, viewport={'width': 1100, 'height': 800}); pg = await ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    await pg.add_init_script(STUB)
    async def handle(route):
        req = route.request; fn = req.url.rsplit('/', 1)[-1]
        try: b = json.loads(req.post_data or '{}')
        except Exception: b = {}
        if fn == 'tm_hello': r = {'consent': False, 'owned': []}
        elif fn == 'save_get': r = DB['row'] and {k: v for k, v in DB['row'].items() if not k.startswith('active_')}
        elif fn == 'save_head': r = head()
        elif fn in ('save_put4', 'save_put3'):
            # the ordinary save on its way: the answer takes a moment (a slow network), and the account has it when the answer comes
            if DB['slow']: DB['slow'] -= 1; await asyncio.sleep(2.5)
            r = put4(b)
        elif fn == 'save_claim': r = claim(b)
        elif fn == 'save_beat': r = beat(b)
        else: r = ''
        await route.fulfill(status=200, content_type='application/json', body=r if isinstance(r, str) else json.dumps(r))
    await pg.route('https://sb.test/**', handle)
    return ctx, pg, errs

async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        A = await device(br, TAB); await boot(A[1])
        await A[1].wait_for_function("CLOUD.ready && !CLOUD.saving", timeout=60000)
        await A[1].evaluate("() => { S.intro = true; S.tut = 0; S.t = Math.max(S.t || 0, 900); S.cash = 10000; save(); CLOUD.headT = 0; }")
        for _ in range(40):
            if DB['row'] and DB['row']['summary'].get('cash') == 10000: break
            await A[1].evaluate("async () => { if (!CLOUD.saving) await cloudSaveSoon(false, true); }"); await asyncio.sleep(0.25)
        r = await A[1].evaluate("({rv:TAB.rv, saving:CLOUD.saving})")
        check(DB['row'] and DB['row']['summary'].get('cash') == 10000 and r['rv'] == DB['row']['rev'], 'the tablet has saved its game to the account', [r, DB['row'] and DB['row']['summary']])
        # the sale: an ordinary save goes up and its answer is slow; the ice is bought meanwhile and the app is closed (hidden)
        DB['slow'] = 1
        r = await A[1].evaluate("""async () => {
          S.cash = 25000; save(); const sent = cloudSaveSoon();
          await new Promise(res => setTimeout(res, 300)); const busy = CLOUD.saving;
          S.cash = 24200; save();
          Object.defineProperty(document, 'hidden', {configurable:true, get:() => true});
          Object.defineProperty(document, 'visibilityState', {configurable:true, get:() => 'hidden'});
          document.dispatchEvent(new Event('visibilitychange'));
          await sent;
          // what the page does in the few seconds it is still alive in the background (well short of the half-minute round)
          await new Promise(res => setTimeout(res, 4000));
          return {busy, saving:CLOUD.saving, cash:S.cash};
        }""")
        sent = await A[1].evaluate("async d => (await codeRead(d)).o.cash", DB['row']['data'])
        check(r['busy'], 'the ordinary save was on its way as the app was closed', r)
        check(sent == 24200 and not r['saving'], 'the account has the tablet\'s game as it was closed, the ice bought after the sale too', {'sent': sent, 'r': r, 'puts': DB['puts']})
        # the tablet is asleep; a while later the PC is started and signed in: it takes the account's game
        errs_a = list(A[2]); await A[0].close(); DB['row']['active_at'] -= 120
        B = await device(br, PC)
        await B[1].goto(GAME); await B[1].wait_for_function(READY, timeout=180000)
        cash = await B[1].evaluate("S.cash")
        check(cash == 24200, 'the PC starts from the tablet\'s last state (the sale and the ice)', cash)
        check(not errs_a and not B[2], 'no page errors', (errs_a + B[2])[:3])
        await B[0].close(); await br.close()
    print('FEIL: ' + ', '.join(bad) if bad else 'alt OK')
    if bad: raise SystemExit(1)
asyncio.run(main())
