"""The page's own save still on its way when the page takes the game back (klynge:ec3115b7; ui/10f-cloud.js, cloudReceive). A device that
slept wakes: its save goes up and the beat says another device had the game, long since quiet, so the page claims it back by itself. The
account's game was read before that save was written and came back after its answer: older than what the page knew, «save_get invalid», and
the player met «Fikk ikke hentet spillet … Sjekk nettet» with SAVE_FETCH_FAILED in the error list, with nothing wrong with the network or
the account. One case with an ordinary save and one with a slow line. A game that really is older than the page's is still refused.
Prints OK or FEIL."""
from _env import GAME, boot
import asyncio, json, time
from playwright.async_api import async_playwright
from datetime import datetime, timezone

CFG = {'hosts': ['127.0.0.1', 'localhost'], 'supabaseUrl': 'https://sb.test', 'supabaseAnon': 'anon_test', 'workosClientId': 'client_test'}
STUB = """window.DSB_CLOUD = %s;
window.DSB_AUTHKIT = {createClient: async () => ({getUser: () => ({id:'user_egen', email:'egen@test.no'}), getAccessToken: async () => 'tok_egen',
  signIn: () => {}, signUp: () => {}, signOut: () => {}})};""" % json.dumps(CFG)
bad = []
def check(c, msg, d=None):
    print(('OK   ' if c else 'FEIL ') + msg, '' if c else json.dumps(d, ensure_ascii=False, default=str)[:600])
    if not c: bad.append(msg)
iso = lambda t=None: datetime.fromtimestamp(t or time.time(), timezone.utc).isoformat()

# the account: one save with its revision and the active device, as save_put4, save_claim, save_beat and save_head keep them in the SQL
DB = {'row': None}
def head():
    c = DB['row']
    return c and dict({k: v for k, v in c.items() if k not in ('data', 'active_at')}, now=iso(), active_age=time.time() - c['active_at'])
def put4(b):
    c = DB['row']; other = bool(c and c['active_dev'] != b['device'])
    if c and not b.get('force') and (c['rev'] != b.get('base_rev') or other and not b.get('handoff')):
        return {'ok': False, 'moved': c['device'] != b['device'], 'taken': other, 'cloud': {k: v for k, v in head().items() if k not in ('now', 'active_age')}}
    DB['row'] = dict({k: b[k] for k in ('data', 'saved_at', 'game_t', 'summary', 'device', 'device_name')}, rev=(c['rev'] if c else 0) + 1, updated_at=iso(),
                     active_dev=b['device'], active_name=b['device_name'], active_at=time.time(), active_since=c['active_since'] if c else iso())
    return {'ok': True, 'rev': DB['row']['rev'], 'saved_at': b['saved_at'], 'updated_at': DB['row']['updated_at']}
def claim(b):
    c = DB['row']
    if not c: return {'ok': False, 'now': iso()}
    r = {'ok': True, 'rev': c['rev'], 'now': iso(), 'prev_dev': c['active_dev'], 'prev_name': c['active_name'], 'prev_age': time.time() - c['active_at']}
    c.update(active_dev=b['device'], active_name=b['device_name'], active_at=time.time(), active_since=iso())
    return r
async def device(br):
    ctx = await br.new_context(viewport={'width': 1100, 'height': 800}); pg = await ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    await pg.add_init_script(STUB)
    async def handle(route):
        fn = route.request.url.rsplit('/', 1)[-1]
        try: b = json.loads(route.request.post_data or '{}')
        except Exception: b = {}
        c = DB['row']
        if c and fn == 'save_beat' and c['active_dev'] == b['device']: c['active_at'] = time.time()
        r = {'consent': False, 'owned': []} if fn == 'tm_hello' else put4(b) if fn == 'save_put4' else claim(b) if fn == 'save_claim' else \
            head() if fn in ('save_head', 'save_beat') else c and {k: v for k, v in c.items() if not k.startswith('active_')} if fn == 'save_get' else ''
        await route.fulfill(status=200, content_type='application/json', body=r if isinstance(r, str) else json.dumps(r))
    await pg.route('https://sb.test/**', handle)
    return ctx, pg, errs

GATE = "(document.getElementById('cloudGate') || {}).innerText || ''"
FETCH = "Object.keys(CLOUD.errSeen||{}).filter(k=>k.startsWith('SAVE_FETCH_FAILED:'))"

async def wake(br, name, put_s, get_s, old=False):
    """put_s: how long after the claim the save is written; get_s: how long the account's game takes to come down once it is read"""
    DB['row'] = None
    ctx, pg, errs = await device(br)
    try:
        await boot(pg, GAME if 'no3d' in GAME else GAME + ',no3d')   # (nothing here looks at the 3D)
        await pg.evaluate("async()=>{ S.intro=true; S.tut=0; S.t=900; S.cash=1000; await cloudSaveSoon(false,true); }")
        await pg.wait_for_function("!CLOUD.saving && !CLOUD.beating && Number.isSafeInteger(TAB.rv) && !TAB.held", timeout=20000)
        claimed, log, rev0 = asyncio.Event(), [], DB['row']['rev']
        reply = lambda route, r: route.fulfill(status=200, content_type='application/json', body=json.dumps(r))
        async def put(route):
            b = route.request.post_data_json
            await claimed.wait(); await asyncio.sleep(put_s)
            r = put4(b); log.append(('put', r.get('ok'), r.get('rev'))); await reply(route, r)
        async def claim(route):
            await route.fallback(); claimed.set()
        async def get(route):
            row = {k: v for k, v in DB['row'].items() if not k.startswith('active_')}
            if old: row['rev'] -= 1
            log.append(('get', row['rev'])); await asyncio.sleep(get_s); await reply(route, row)
        if not old: await pg.route('**/rpc/save_put4', put)
        await pg.route('**/rpc/save_claim', claim); await pg.route('**/rpc/save_get', get)
        # another device took the game while this one slept, saved nothing and has been quiet for two minutes
        DB['row'].update(active_dev='annen', active_name='Mac', active_at=time.time() - 120, active_since=iso(time.time() - 600))
        t0 = time.time()
        await pg.evaluate("old=>{ S.cash=8000; save(); if (!old) cloudSaveSoon(); cloudWake(); }", old)
        # it ends in the game, or at a card with a button for the player
        await pg.wait_for_function("t => document.querySelector('#cloudGate button') || CLOUD.beatAt > t && !CLOUD.transferring && !TAB.held && !CLOUD.beating && !CLOUD.saving", arg=int(t0 * 1000), timeout=60000)
        d = await pg.evaluate("()=>({gate:%s, fetch:%s, held:!!TAB.held, off:!!SAVE_OFF, rv:TAB.rv, cash:S.cash})" % (GATE, FETCH))
        d.update(log=log, rev0=rev0, db=DB['row']['rev'], dbcash=DB['row']['summary']['cash'], s=round(time.time() - t0, 1), errs=errs)
        print(name, json.dumps(d, ensure_ascii=False))
        return d
    finally: await ctx.close()

async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
        for name, put_s, get_s in (('ordinary line', .5, 1.5), ('slow line', 12, 4)):
            d = await wake(br, name, put_s, get_s)
            check(('put', True, d['rev0'] + 1) in d['log'], name + ': the save was on its way through the claim and reached the account', d)
            check(not d['fetch'] and 'Fikk ikke hentet' not in d['gate'], name + ': the page does not call its own save a fetch failure', d)
            check(d['cash'] == 8000 and d['dbcash'] == 8000 and not d['errs'], name + ': what was played is on the page and on the account', d)
        d = await wake(br, 'older game', 0, 0, old=True)
        check(d['fetch'] and 'Fikk ikke hentet' in d['gate'], "an account's game older than the page's is still refused", d)
        await br.close()
    print('FEIL: ' + ', '.join(bad) if bad else 'alt OK')
    if bad: raise SystemExit(1)

if __name__ == '__main__': asyncio.run(main())
