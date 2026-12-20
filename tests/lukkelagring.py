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

async def device(br, ua, state=None):
    ctx = await br.new_context(user_agent=ua, storage_state=state, viewport={'width': 1100, 'height': 800}); pg = await ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    await pg.add_init_script(STUB)
    async def handle(route):
        req = route.request; fn = req.url.rsplit('/', 1)[-1]
        try: b = json.loads(req.post_data or '{}')
        except Exception: b = {}
        if fn.startswith('save_'): DB.setdefault('calls', []).append(fn)
        if fn == 'tm_hello': r = {'consent': False, 'owned': []}
        elif fn == 'save_get': r = DB['row'] and {k: v for k, v in DB['row'].items() if not k.startswith('active_')}
        elif fn == 'save_head': r = head()
        elif fn in ('save_put4', 'save_put3'):
            # the ordinary save on its way: the answer takes a moment (a slow network), and the account has it when the answer comes
            if DB['slow']: DB['slow'] -= 1; await asyncio.sleep(2.5)
            r = put4(b)
            if DB.get('hold'):
                arrived, release = DB.pop('hold')
                arrived.set()
                await release.wait()
                if pg.is_closed(): return await route.abort()
        elif fn == 'save_side_put':
            if DB.get('refuse'): r = {'ok': False}
            else:
                DB['side'].append(b['data'])
                r = {'ok': True, 'id': len(DB['side'])}
        elif fn == 'save_claim': r = claim(b)
        elif fn == 'save_beat': r = beat(b)
        else: r = ''
        await route.fulfill(status=200, content_type='application/json', body=r if isinstance(r, str) else json.dumps(r))
    await pg.route('https://sb.test/**', handle)
    return ctx, pg, errs

async def reopen(br, state, account, choice):
    # Start each branch from the same two snapshots. Only the backup slot runs out of space.
    DB.update(row=dict(account, active_at=time.time()-120), side=[], refuse=True)
    ctx, pg, errors = await device(br, TAB, state)
    try:
        await pg.add_init_script("""const write = Storage.prototype.setItem;
          Storage.prototype.setItem = function(k,v){
            if (k === 'kystfiske_v2_prev') throw new DOMException('full','QuotaExceededError');
            return write.apply(this, arguments);
          }""")
        await pg.goto(GAME)
        await pg.wait_for_function("!!document.querySelector('#cgHere') || ("+READY+")", timeout=60000)
        pick = await pg.locator('#cgHere').is_visible()
        if not choice:
            check(not pick and await pg.evaluate("S.cash === 26789") and not DB['side'],
                  'an acknowledged tablet follows the PC without a choice')
            return
        check(pick and await pg.evaluate("JSON.parse(saveRaw()).cash === 24200"),
              'an unconfirmed tablet keeps its changes before choosing '+choice)
        if not pick: return
        expected = (await pg.evaluate("async data => (await codeRead(data)).raw", account['data'])
                    if choice=='cgHere' else await pg.evaluate('saveRaw()'))
        await pg.click('#'+choice)
        await pg.wait_for_selector('#cgTransferRetry')
        check(await pg.evaluate("JSON.parse(saveRaw()).cash === 24200") and DB['row']['rev']==account['rev']
              and not DB['side'], 'a refused backup stops the switch to '+choice)
        DB['refuse'] = False
        await pg.click('#cgTransferRetry')
        await pg.wait_for_function(READY, timeout=60000)
        keep, other = (24200,26789) if choice=='cgHere' else (26789,24200)
        saved = await pg.evaluate("async data => (await codeRead(data)).o.cash", DB['side'][0])
        archived = await pg.evaluate("async data => (await codeRead(data)).raw", DB['side'][0])
        check(archived==expected, 'the entire archived game matches the unchosen snapshot after '+choice)
        check(len(DB['side'])==1 and saved==other and DB['row']['summary']['cash']==keep
              and await pg.evaluate("S.cash")==keep, 'verified backup of the other game after '+choice)
    finally:
        await ctx.close()
        check(not errors, 'no page errors on return '+str(choice), errors[:3])

async def closed_tab(br):
    # Keep the reply in flight until the tab has actually gone away.
    DB.update(row=None, puts=0, slow=0, side=[])
    ctx, pg, errors = await device(br, TAB)
    await boot(pg)
    await pg.wait_for_function("CLOUD.ready && !CLOUD.saving", timeout=60000)
    await pg.evaluate("""async () => {
      S.intro=true; S.tut=0; S.t=Math.max(S.t||0,900); S.cash=10000;
      await cloudSaveSoon(false,true);
    }""")
    check(DB['row']['summary']['cash']==10000 and await pg.evaluate('cloudCurrent()'),
          'tablet has an exact receipt before the next upload', DB['row']['summary'])
    confirmed = await ctx.storage_state()
    arrived, release = DB['hold'] = asyncio.Event(), asyncio.Event()
    await pg.evaluate("()=>{ S.cash=25000; save(); void cloudSaveSoon(); }")
    await asyncio.wait_for(arrived.wait(),timeout=15)
    try:
        pending = await pg.evaluate("""()=>{
          S.cash=24200; save();
          Object.defineProperty(document,'hidden',{configurable:true,get:()=>true});
          document.dispatchEvent(new Event('visibilitychange'));
          window.dispatchEvent(new Event('pagehide'));
          const local=JSON.parse(saveRaw()), sync=syncGet();
          return CLOUD.saving && local.cash===24200 && local.seq>sync.sq && local.lastReal-sync.at<=150000;
        }""")
        check(pending and DB['row']['summary']['cash']==25000,
              '25 000 reached the account while 24 200 is pending locally',[pending,DB['row']['summary']])
        await pg.close()
    finally:
        release.set()
    tablet = await ctx.storage_state()
    await ctx.close()
    DB['row']['active_at'] -= 120
    pc, page, pc_errors = await device(br, PC)
    await page.goto(GAME)
    await page.wait_for_function(READY, timeout=60000)
    await page.evaluate('async()=>{ S.cash=26789; await cloudSaveSoon(false,true); }')
    await pc.close()
    check(DB['row']['summary']['cash']==26789,'PC progressed after the missed reply',DB['row']['summary'])
    account = DB['row']
    check(not errors and not pc_errors, 'no page errors during actual close and PC play', errors+pc_errors)
    await reopen(br, confirmed, account, None)
    for choice in ('cgCloud','cgHere'):
        await reopen(br, tablet, account, choice)

def stored(state, key):
    return json.loads(next(x['value'] for x in state['origins'][0]['localStorage'] if x['name'] == key))

async def round_trip(br):
    # Hold only the simulation tick between the receipt and the real close. The browser
    # still dispatches pagehide and visibilitychange and all save handlers run.
    DB.update(row=None, puts=0, slow=0, side=[], calls=[])
    ctx, pg, errors = await device(br, TAB)
    await boot(pg)
    await pg.wait_for_function('CLOUD.ready && !CLOUD.saving && !CLOUD.beating')
    sent = await pg.evaluate("""async () => {
      TAB.wait=true; S.intro=true; S.tut=0; S.t=Math.max(S.t||0,900); S.cash=10000; S.equip.jukse=1;
      await cloudSaveSoon(false,true);
      return JSON.parse(CLOUD.receipt.raw);
    }""")
    confirmed = await ctx.storage_state()
    await pg.close()
    closed = await ctx.storage_state()
    await ctx.close()
    receipt = stored(closed, 'dsb_sync_user_close')
    here = stored(closed, 'kystfiske_v2')
    print('close', receipt['sq'], here['seq'], here['t'], DB['calls'])
    check(here['seq'] > receipt['sq'] == sent['seq'] and
          dict(here, seq=sent['seq'], lastReal=sent['lastReal']) == sent,
          'a real close saves again without changing the game')
    DB['row']['active_at'] -= 120
    pc, page, pc_errors = await device(br, PC)
    await page.goto(GAME)
    await page.wait_for_function(READY, timeout=90000)
    check(await page.evaluate('[S.cash,S.equip.jukse,TAB.rv]') == [10000,1,DB['row']['rev']],
          'PC receives money, gear and revision from tablet')
    # A later PC save puts its local timestamp beyond the tablet's 150 s window on reload.
    await page.evaluate("""async () => {
      S.cash=26789; S.equip.jukse=0; S.t+=500;
      const now=Date.now; Date.now=()=>now()+300000;
      try { await cloudSaveSoon(false,true); } finally { Date.now=now; }
    }""")
    await pc.close()
    account = DB['row']
    check(account['summary']['cash']==26789,'PC saved its progress after ordinary close',account['summary'])
    check(not errors and not pc_errors, 'no page errors during ordinary close or PC play', errors+pc_errors)
    legacy = json.loads(json.dumps(closed))
    for entry in legacy['origins'][0]['localStorage']:
        if entry['name']=='dsb_sync_user_close':
            entry['value'] = json.dumps({k:receipt[k] for k in ('rev','at','rv','sq')})
    for mode, state in [('normal',closed), ('upgraded',legacy), ('sync full',confirmed)]:
        DB.update(row=dict(account, active_at=time.time()-120), side=[], calls=[])
        ctx, page, errors = await device(br, TAB, state)
        navigations = []
        async def bounded(route):
            navigations.append(route.request.url)
            if len(navigations)>2: return await route.abort()
            await route.continue_()
        await page.route('**/index.html', bounded)
        if mode == 'sync full':
            await page.add_init_script("""const write = Storage.prototype.setItem;
              Storage.prototype.setItem = function(k,v){
                if (k === 'dsb_sync_user_close'){
                  sessionStorage.syncFailed='yes';
                  throw new DOMException('full','QuotaExceededError');
                }
                return write.apply(this, arguments);
              }""")
        await page.goto(GAME)
        await page.wait_for_function("!!document.querySelector('#cgHere,#cgRetry') || ("+READY+")", timeout=90000)
        result = await page.evaluate("""() => {
          const game = typeof S === 'undefined' ? null : S;
          return {pick:!!document.querySelector('#cgHere,#cgRetry'), cash:game?.cash, gear:game?.equip?.jukse,
            t:game?.t, rv:TAB.rv, failed:sessionStorage.syncFailed};
        }""")
        print(mode, result, DB['calls'], 'loads', len(navigations), 'copies', len(DB['side']))
        check(not result['pick'] and result['cash']==26789 and result['gear']==0 and
              result['t']>=account['summary']['t'] and result['rv']==account['rev'] and
              (mode!='sync full' or result.get('failed')=='yes') and len(navigations)==DB['calls'].count('save_get')==2 and
              'save_side_put' not in DB['calls'] and not DB['side'] and not errors,
              mode+': one pull, PC game playable without a choice or backup', [result, errors])
        await ctx.close()

    # A restored snapshot can have the very same clock, counter and balance. Only
    # the equipment differs. A new account revision during the choice must stop it.
    entry = next(x for x in confirmed['origins'][0]['localStorage'] if x['name']=='kystfiske_v2')
    changed = json.loads(entry['value'])
    changed['fleet'][0]['equip']['jukse'] = 2
    entry['value'] = json.dumps(changed, ensure_ascii=False, separators=(',',':'))
    DB.update(row=dict(account, active_at=time.time()-120), side=[], calls=[])
    ctx, page, errors = await device(br, TAB, confirmed)
    await page.goto(GAME)
    await page.wait_for_function("!!document.querySelector('#cgHere,#cgRetry') || ("+READY+")", timeout=90000)
    pick = await page.locator('#cgHere').is_visible() and await page.locator('#cgCloud').is_visible()
    check(pick and await page.evaluate('JSON.parse(saveRaw()).fleet[0].equip.jukse===2'),
          'equipment alone needs a choice even at the same balance, time and counter')
    if pick:
        DB['row']['rev'] += 1
        await page.click('#cgHere')
        await page.wait_for_selector('#cgRetry')
        check(not errors and not DB['side'] and 'save_put4' not in DB['calls'] and
              await page.evaluate('JSON.parse(saveRaw()).fleet[0].equip.jukse===2'),
              'revision changed before choice: retry, no overwrite or copy', [DB['calls'],errors])
    await ctx.close()

async def moving(br, direct=False):
    # Let the simulation run between the last receipt and the closing upload.
    # One branch guarantees delivery without a reply. In the other only the
    # browser closes the tab: decide what is safe from what actually arrived.
    DB.update(row=None, puts=0, slow=0, side=[], calls=[])
    ctx, pg, errors = await device(br, TAB)
    await boot(pg)
    await pg.wait_for_function('CLOUD.ready && !CLOUD.saving && !CLOUD.beating')
    first = await pg.evaluate("""async () => {
      S.intro=true; S.tut=0; S.t=Math.max(S.t||0,900); S.cash=10000; S.equip.jukse=1;
      await cloudSaveSoon(false,true);
      return JSON.parse(CLOUD.receipt.raw).t;
    }""")
    await pg.wait_for_timeout(25000)
    # The periodic upload might have run during those 25 seconds. Close on
    # a new game minute so that the last receipt alone cannot pass this test.
    await pg.wait_for_function('!CLOUD.saving')
    previous = DB['row']['summary']['t']
    await pg.wait_for_function('t => !CLOUD.saving && S.t > t', arg=previous)
    if direct:
        await pg.close()
    else:
        arrived, release = asyncio.Event(), asyncio.Event()
        DB['hold'] = arrived, release
        try:
            await pg.evaluate("""() => {
              Object.defineProperty(document,'hidden',{configurable:true,get:()=>true});
              document.dispatchEvent(new Event('visibilitychange'));
            }""")
            await asyncio.wait_for(arrived.wait(), 15)
            await pg.close()
        finally:
            release.set()
    closed = await ctx.storage_state()
    await ctx.close()
    local = stored(closed, 'kystfiske_v2')
    receipt = stored(closed, 'dsb_sync_user_close')
    row = DB['row']
    pc, page, pc_errors = await device(br, PC)
    row['active_at'] -= 120
    await page.goto(GAME)
    await page.wait_for_function(READY, timeout=90000)
    sent = await page.evaluate("async d => (await codeRead(d)).o", row['data'])
    start = await page.evaluate('[S.cash,S.equip.jukse,TAB.rv,S.t]')
    same = dict(local,seq=sent['seq'],lastReal=sent['lastReal'])==sent
    print('direct' if direct else 'moving',first,previous,sent['t'],local['t'],receipt['rv'],row['rev'],start,same)
    check(local['t']>previous>=first and start[:3]==[10000,1,row['rev']] and start[3]>=sent['t'],
          'PC starts from what actually reached the account after 25 seconds of play', [first,local['t'],start])
    if not direct:
        check(same and sent['t']>previous and receipt['rv']<row['rev'],
              'the closing upload arrived but its reply was lost', [receipt['rv'],row['rev'],local['t'],sent['t']])
    # Two PC writes must still trace back to the game actually loaded.
    await page.evaluate("""async () => {
      S.cash=24500; await cloudSaveSoon(false,true);
      S.equip.jukse=0; S.cash=26789; S.t+=500; await cloudSaveSoon(false,true);
    }""")
    await pc.close()
    account = DB['row']
    check(account['summary']['cash']==26789 and account['rev']>=row['rev']+2 and not errors+pc_errors,
          'two confirmed PC saves after the closing save', [account['summary'],errors+pc_errors])
    modes = ('direct',) if direct else ('moving','old receipt','unsent gear','old PC','invalid revision')
    for mode in modes:
        # The first two are the same game the PC received. In the rest the
        # local bytes differ, or there is no valid link to the PC's game.
        remote = json.loads(json.dumps(account))
        if mode=='old PC':
            remote['summary'].pop('continued',None)
        if mode=='invalid revision':
            for origin in remote['summary'].get('continued',[]):
                origin['rv'] = remote['rev']
        state = json.loads(json.dumps(closed))
        for entry in state['origins'][0]['localStorage']:
            if mode=='old receipt' and entry['name']=='dsb_sync_user_close':
                entry['value'] = json.dumps({k:receipt[k] for k in ('rev','at','rv','sq')})
            if mode=='unsent gear' and entry['name']=='kystfiske_v2':
                game = json.loads(entry['value'])
                game['fleet'][0]['equip']['jukse'] += 1
                entry['value'] = json.dumps(game,ensure_ascii=False,separators=(',',':'))
        DB.update(row=dict(remote,active_at=time.time()-120),side=[],calls=[])
        ctx, page, errors = await device(br,TAB,state)
        await page.goto(GAME)
        await page.wait_for_function("!!document.querySelector('#cgHere,#cgRetry') || ("+READY+")", timeout=90000)
        pick = await page.locator('#cgHere').is_visible() and await page.locator('#cgCloud').is_visible()
        result = await page.evaluate("""() => typeof S !== 'undefined' && S && [S.cash,S.equip.jukse,TAB.rv,S.t]""")
        print(mode,pick,result,DB['calls'])
        safe = not errors and not DB['side'] and 'save_side_put' not in DB['calls']
        if direct and not same:
            here = await page.evaluate('JSON.parse(saveRaw())')
            check(safe and pick and here==local, 'direct close: protect the entire unsent game', [result,errors])
        elif mode=='unsent gear':
            check(safe and pick and await page.evaluate('JSON.parse(saveRaw()).fleet[0].equip.jukse===2'),
                  'an unsent change after the snapshot the PC took must still be protected',errors)
        elif mode in ('old PC','invalid revision'):
            check(safe and pick and await page.evaluate('JSON.parse(saveRaw()).t')==local['t'],
                  mode+': no automatic replacement with missing or invalid evidence', [result,errors])
        else:
            check(safe and not pick and result and result[:3]==[26789,0,account['rev']] and
                  result[3]>=account['summary']['t'], mode+': follow the PC without choice or copy', [result,errors])
        await ctx.close()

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
        await B[0].close()
        await closed_tab(br)
        await round_trip(br)
        await moving(br)
        await moving(br, direct=True)
        await br.close()
    print('FEIL: ' + ', '.join(bad) if bad else 'alt OK')
    if bad: raise SystemExit(1)
asyncio.run(main())
