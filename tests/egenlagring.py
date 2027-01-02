"""This device's own save lands while it takes the game back (ui/10f-cloud.js cloudReceive; klynge:ec3115b7, 01.01.2027). A page that
slept with the save to the account still on its way wakes, hears that another, silent device has the game, and takes it back by itself.
The claim lets the save through on the server, after the account's game was read or before the head is checked: the game read is then one
revision behind this page's own. That was read as an invalid answer: «Fikk ikke hentet spillet … Sjekk nettet», and SAVE_FETCH_FAILED in
the error list. Now the account is asked once more, and no card about the network comes up. An answer behind without a save of our own on
its way still stops the switch. Prints OK or FEIL."""
import asyncio, json, time
from datetime import datetime, timezone
from playwright.async_api import async_playwright
from _env import boot

CFG = {'hosts': ['127.0.0.1', 'localhost'], 'supabaseUrl': 'https://sb.test', 'supabaseAnon': 'anon_test', 'workosClientId': 'client_test'}
STUB = """window.DSB_CLOUD = %s;
window.DSB_AUTHKIT = {createClient: async () => ({getUser: () => ({id:'user_own', email:'own@test.no'}), getAccessToken: async () => 'tok_own',
  signIn: () => {}, signUp: () => {}, signOut: () => {}})};""" % json.dumps(CFG)
bad = []


def check(c, msg, d=None):
    print(('OK   ' if c else 'FEIL ') + msg, '' if c else json.dumps(d, ensure_ascii=False, default=str)[:400])
    if not c: bad.append(msg)


# the stand-in for the account: one save with its revision and the active device, as the SQL keeps them (20261013120000_active.sql)
DB = {'row': None, 'calls': []}
def iso(): return datetime.now(timezone.utc).isoformat()
def game(): return {k: v for k, v in DB['row'].items() if not k.startswith('active_')} if DB['row'] else None
def head():
    r = DB['row']
    return dict({k: v for k, v in r.items() if k not in ('data', 'active_at')}, now=iso(), active_age=time.time() - r['active_at']) if r else None
def put4(b):
    cur = DB['row']; other = bool(cur and cur['active_dev'] != b['device'])
    if cur and not b.get('force') and (cur['rev'] != b.get('base_rev') or (other and not b.get('handoff'))):
        return {'ok': False, 'moved': cur['device'] != b['device'], 'taken': other, 'cloud': head()}
    row = {k: b[k] for k in ('data', 'saved_at', 'game_t', 'summary', 'device', 'device_name')}
    row.update(rev=(cur['rev'] if cur else 0) + 1, updated_at=iso())
    if other and b.get('handoff'): row.update({k: v for k, v in cur.items() if k.startswith('active_')})
    else: row.update(active_dev=b['device'], active_name=b['device_name'], active_at=time.time(), active_since=cur['active_since'] if cur and not other else iso())
    DB['row'] = row
    return {'ok': True, 'rev': row['rev'], 'saved_at': row['saved_at'], 'updated_at': row['updated_at']}
def claim(b):
    cur = DB['row']
    if not cur: return {'ok': False, 'now': iso()}
    r = {'ok': True, 'rev': cur['rev'], 'now': iso(), 'prev_dev': cur['active_dev'], 'prev_name': cur['active_name'], 'prev_age': time.time() - cur['active_at']}
    if cur['active_dev'] != b['device']: cur['active_since'] = iso()
    cur.update(active_dev=b['device'], active_name=b['device_name'], active_at=time.time())
    return r
def beat(b):
    if DB['row'] and DB['row']['active_dev'] == b['device']: DB['row']['active_at'] = time.time()
    return head()


async def device(br):
    ctx = await br.new_context(viewport={'width': 1100, 'height': 800}); pg = await ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    await pg.add_init_script(STUB)
    async def handle(route):
        fn = route.request.url.rsplit('/', 1)[-1]; b = json.loads(route.request.post_data or '{}'); DB['calls'].append(fn)
        answer = {'tm_hello': lambda: {'consent': False, 'owned': []}, 'save_get': game, 'save_head': head, 'save_put4': lambda: put4(b),
                  'save_claim': lambda: claim(b), 'save_beat': lambda: beat(b)}.get(fn)
        await route.fulfill(status=200, content_type='application/json', body=json.dumps(answer()) if answer else '')
    await pg.route('https://sb.test/**', handle)
    return ctx, pg, errs


STATE = """()=>({retry:!!document.querySelector('#cgTransferRetry'), text:(document.getElementById('cloudGate') || {}).innerText || '',
  pick:!!document.querySelector('#cgHere'), held:TAB.held, rv:TAB.rv, cash:S.cash, stored:JSON.parse(saveRaw()).cash,
  fetch:Object.keys(CLOUD.errSeen || {}).filter(k => k.startsWith('SAVE_FETCH_FAILED:'))})"""
DONE = "!TAB.held || !!document.querySelector('#cgTransferRetry,#cgHere')"


async def own_save(br, mode):
    """mode: the save is answered before save_get is («get»), after save_head is («head»), or there is none and the answer is old («old»)"""
    DB.update(row=None, calls=[])
    ctx, pg, errs = await device(br)
    try:
        await boot(pg)
        await pg.evaluate("async()=>{ S.intro=true; S.tut=0; S.t=900; S.cash=3100; await cloudSaveSoon(false,true); }")
        await pg.wait_for_function("!CLOUD.saving")
        on_way, read, landed, answered = asyncio.Event(), asyncio.Event(), asyncio.Event(), asyncio.Event()
        async def put(route):
            b = json.loads(route.request.post_data); on_way.set()
            await read.wait(); r = put4(b); landed.set()       # (the server takes it after the claim and the read)
            if mode == 'head': await answered.wait(); await asyncio.sleep(0.5)
            await route.fulfill(status=200, content_type='application/json', body=json.dumps(r))
        async def get(route):
            row = game()
            if mode == 'old': row['rev'] -= 1
            else:
                read.set(); await landed.wait()
                if mode == 'get': await pg.wait_for_function("TAB.rv === 2")
            await route.fulfill(status=200, content_type='application/json', body=json.dumps(row))
        async def asked_head(route):
            await route.fallback(); answered.set()
        await pg.route('**/rpc/save_get', get, times=1)
        if mode != 'old':
            await pg.route('**/rpc/save_put4', put, times=1)
            await pg.route('**/rpc/save_head', asked_head)
            await pg.evaluate("()=>{ S.cash=4200; save(); cloudSaveSoon(); }")
            await asyncio.wait_for(on_way.wait(), 30)
        # another device took the game while this one slept, and has been silent since
        claim({'device': 'phone', 'device_name': 'iPhone'}); DB['row']['active_at'] -= 120
        await pg.evaluate("()=>{ cloudBeat(true); }")
        await pg.wait_for_function("CLOUD.transferring")
        await pg.wait_for_function(DONE, timeout=90000)
        r = await pg.evaluate(STATE)
        if mode == 'old':
            check(r['retry'] and r['held'] and len(r['fetch']) == 1 and DB['row']['rev'] == 1 and not errs,
                  'an answer behind this page with no save of our own on its way still stops the switch', r)
        else:
            check(not r['retry'] and not r['fetch'] and not r['pick'] and not r['held'] and r['cash'] == r['stored'] == 4200 and r['rv'] == 2
                  and DB['row']['rev'] == 2 and DB['row']['summary']['cash'] == 4200 and 'save_side_put' not in DB['calls'] and not errs,
                  'our own save lands during the take: the game goes on, no card (%s)' % mode, [r, DB['row']['rev'], DB['calls'][-12:], errs])
    finally:
        await ctx.close()


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        for mode in ('get', 'head', 'old'):
            try: await own_save(br, mode)
            except Exception as e: check(False, 'the run went through (%s)' % mode, str(e)[:300])
        await br.close()
    print('errors:', bad)

asyncio.run(main())
