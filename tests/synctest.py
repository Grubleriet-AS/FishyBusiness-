"""The save between devices, one device at a time (ui/10f-cloud.js; supabase/migrations/20261011120000_sync.sql and
20261013120000_active.sql; Jonas 13.10.2026: «Det skal ikke kunne være mulig å spille på to enheter samtidig … Lagringen mellom enhetene
må være 100% bulletproof og oppdatert til enhver tid»). Two devices (an Android tablet and an iPhone) on one account against a stand-in
for the database that counts the saves and keeps the active device the way the SQL does. The tablet plays and saves, then plays on
without saving; the phone starts: it takes the game, waits for the tablet's very last state (the hand-over) and goes on exactly from it;
the tablet stops playing and says the game is on the iPhone (stående and liggende). «Spill her i stedet» on the tablet takes the game
back with what the phone did meanwhile, and the phone stops in its turn. A tablet that slept wakes paused, before it plays. When two
games really went apart, the choice shows both, each with what it is, and «Spillet på denne enheten» writes over (the other kept in the
history). The card in Settings says when the game was saved. Prints OK or FEIL."""
from _env import GAME, OUT, boot
import asyncio, json, os, time
from datetime import datetime, timezone
from playwright.async_api import async_playwright

IOS = 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_4 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.4 Mobile/15E148 Safari/604.1'
TAB = 'Mozilla/5.0 (Linux; Android 14; SM-X200) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36'
CFG = {'hosts': ['127.0.0.1', 'localhost'], 'supabaseUrl': 'https://sb.test', 'supabaseAnon': 'anon_test', 'workosClientId': 'client_test'}
STUB = """window.DSB_CLOUD = %s;
window.DSB_AUTHKIT = {createClient: async () => ({getUser: () => ({id:'user_sync', email:'sync@test.no'}), getAccessToken: async () => 'tok_sync',
  signIn: () => {}, signUp: () => {}, signOut: () => {}})};""" % json.dumps(CFG)
READY = "typeof SIMREADY !== 'undefined' && SIMREADY && !document.getElementById('cloudGate')"
bad = []
def check(c, msg, d=None):
    print(('OK   ' if c else 'FEIL ') + msg, '' if c else json.dumps(d, ensure_ascii=False, default=str)[:400])
    if not c: bad.append(msg)

# the stand-in for the cloud: one save row with its revision and the active device, and what was written over
DB = {'side': [], 'side_reply': 'ok', 'row': None, 'hist': [], 'calls': []}
iso = lambda t=None: datetime.fromtimestamp(t or time.time(), timezone.utc).isoformat()
HEAD = ('rev', 'saved_at', 'game_t', 'summary', 'device', 'device_name', 'updated_at', 'active_dev', 'active_name', 'active_since')
def head(): return dict({k: DB['row'][k] for k in HEAD}, now=iso(), active_age=(time.time() - DB['row']['active_at']) if DB['row'].get('active_at') else None) if DB['row'] else None
def put4(b):
    cur = DB['row']; other = bool(cur and cur.get('active_dev') and cur['active_dev'] != b['device'])
    if cur and not b.get('force') and (cur['rev'] != b.get('base_rev') or (other and not b.get('handoff'))):
        return {'ok': False, 'moved': cur['device'] != b['device'], 'taken': other, 'cloud': {k: cur[k] for k in HEAD}}
    if cur and b.get('force'): DB['hist'].append(dict(cur))
    rev = (cur['rev'] if cur else 0) + 1
    keep = b.get('handoff') and other
    DB['row'] = {'data': b['data'], 'saved_at': b['saved_at'], 'game_t': b['game_t'], 'summary': b['summary'], 'rev': rev, 'device': b['device'],
                 'device_name': b['device_name'], 'updated_at': iso(),
                 'active_dev': cur['active_dev'] if keep else b['device'], 'active_name': cur['active_name'] if keep else b['device_name'],
                 'active_at': cur['active_at'] if keep else time.time(),
                 'active_since': cur['active_since'] if keep else (cur['active_since'] if cur and cur.get('active_dev') == b['device'] else iso())}
    return {'ok': True, 'rev': rev, 'saved_at': b['saved_at'], 'updated_at': DB['row']['updated_at']}
def claim(b):
    cur = DB['row']
    if not cur: return {'ok': False, 'now': iso()}
    r = {'ok': True, 'rev': cur['rev'], 'now': iso(), 'prev_dev': cur.get('active_dev'), 'prev_name': cur.get('active_name'),
         'prev_age': (time.time() - cur['active_at']) if cur.get('active_at') else None}
    if cur.get('active_dev') != b['device']: cur['active_since'] = iso()
    cur.update(active_dev=b['device'], active_name=b['device_name'], active_at=time.time())
    return r
def beat(b):
    cur = DB['row']
    if not cur: return None
    if not cur.get('active_dev'): cur.update(active_dev=b['device'], active_at=time.time(), active_since=iso())
    elif cur['active_dev'] == b['device']: cur['active_at'] = time.time()
    return head()

async def device(br, ua, guest=False):
    ctx = await br.new_context(user_agent=ua, viewport={'width': 1100, 'height': 800}); pg = await ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    await pg.add_init_script(STUB + ("window.DSB_AUTHKIT.createClient=async()=>({getUser:()=>null})" if guest else ""))
    async def handle(route):
        req = route.request; fn = req.url.rsplit('/', 1)[-1]
        try: b = json.loads(req.post_data or '{}')
        except Exception: b = {}
        DB['calls'].append(fn)
        if fn == 'tm_hello': r = {'consent': False, 'owned': []}
        elif fn == 'save_get': r = DB['row'] and {k: v for k, v in DB['row'].items() if not k.startswith('active_')}
        elif fn == 'save_head': r = head()
        elif fn in ('save_put4', 'save_put3'): r = put4(b)
        elif fn == 'save_side_put':
            if DB['side_reply'] == 'deny': r = {'ok': False, 'why': 'many'}
            elif DB['side_reply'] == 'empty': r = None
            elif DB['side_reply'] == 'no_id': r = {'ok': True}
            else:
                DB['side'].append(dict(b, src='side', id=len(DB['side']) + 1, at=iso()))
                r = {'ok': True, 'id': len(DB['side'])}
        elif fn == 'save_list2': r = [{k: v for k, v in x.items() if k != 'data'} for x in DB['side']]
        elif fn == 'save_side_get': r = next((x for x in DB['side'] if x['id'] == b['sid']), None)
        elif fn == 'save_claim': r = claim(b)
        elif fn == 'save_beat': r = beat(b)
        else: r = ''
        await route.fulfill(status=200, content_type='application/json', body=r if isinstance(r, str) else json.dumps(r))
    await pg.route('https://sb.test/**', handle)
    return ctx, pg, errs

async def shots(pg, name, sel):
    for nm, w, hh in (('liggende', 1280, 800), ('stående', 800, 1280)):
        await pg.set_viewport_size({'width': w, 'height': hh}); await pg.wait_for_timeout(300)
        await pg.screenshot(path=os.path.join(OUT, 'sync_' + name + '_' + nm + '.png'))
        box = await pg.evaluate("s => { const r = document.querySelector(s).getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom, innerWidth, innerHeight]; }", sel)
        check(box[0] >= 0 and box[1] >= 0 and box[2] <= box[4] and box[3] <= box[5], 'the ' + name + ' card is inside the screen (' + nm + ')', box)
    await pg.set_viewport_size({'width': 1100, 'height': 800})

async def backup_choice(pg, phone):
    # Replay the real save sent by profile C against three different games played on A.
    # Capture the notification before the new page consumes it, without replacing loadCode or cloudTake.
    await pg.add_init_script("window.takeNote = sessionStorage.getItem('dsb_note') || ''")
    for i, (full, retry, live) in enumerate(((False, False, False), (True, False, True), (True, True, False))):
        cash = 410001 + i
        await pg.wait_for_function("!CLOUD.saving && !CLOUD.beating && !TAB.held")
        await pg.evaluate("""([cash, full]) => {
          TAB.held = true; S.cash = cash; save(); window.beforeChoice = true;
          syncSet('2026-01-01T00:00:00Z', Date.now() - 600000, TAB.rv, S.seq - 1);
          sessionStorage.removeItem('dsb_pulled'); localStorage.removeItem(KEY_PREV);
          if (full){
            const set = Storage.prototype.setItem;
            Storage.prototype.setItem = function(k, v){
              if (k === KEY_PREV) throw new DOMException('quota', 'QuotaExceededError');
              return set.call(this, k, v);
            };
          }
        }""", [cash, full])
        DB['row'] = dict(phone, rev=DB['row']['rev'] + 1, active_at=time.time() - 120)
        DB['side_reply'] = 'deny'
        n, calls = len(DB['side']), DB['calls'].count('save_side_put')
        await pg.evaluate("""live => {
          if (live) cloudRpc('save_head', {}).then(h => cloudConflict(h, true));
          else cloudRpc('save_get', {}).then(cloudSync);
        }""", live)
        await pg.wait_for_selector('#cgCloud')
        prompt = await pg.evaluate("document.getElementById('cloudGate').innerText")
        check('Vi prøver' in prompt and 'slettes ikke' not in prompt, 'the choice does not promise a backup in advance, case %d' % i)
        await pg.click('#cgCloud')
        await pg.wait_for_selector('#cgSideRetry', timeout=20000)
        if retry:
            await shots(pg, 'backup', '#cloudGate .cg-card')
        state = await pg.evaluate("""() => ({
          text:document.getElementById('cloudGate').innerText, cash:JSON.parse(saveRaw()).cash,
          prev:JSON.parse(localStorage.getItem(KEY_PREV))?.cash, held:cloudChoosing()
        })""")
        check(state['held'] and state['cash'] == cash and state.get('prev') == (None if full else cash)
              and ('Ingen sikkerhetskopi' if full else 'Lokal kopi') in state['text']
              and 'tatt vare på' not in state['text'] and len(DB['side']) == n and DB['row']['summary']['cash'] == 777777,
              'rejected archive stops before replacement and reports the actual local copy, case %d' % i, state)
        if retry:
            for attempt, reply in enumerate(('empty', 'no_id'), 2):
                DB['side_reply'] = reply
                await pg.click('#cgSideRetry')
                await pg.wait_for_selector('#cgSideRetry', timeout=20000)
                check(DB['calls'].count('save_side_put') == calls + attempt and len(DB['side']) == n
                      and await pg.evaluate("JSON.parse(saveRaw()).cash") == cash,
                      'unconfirmed archive keeps the original and the choice open: ' + reply)
            DB['side_reply'] = 'ok'
        await pg.click('#cgSideRetry' if retry else '#cgSideContinue')
        await pg.wait_for_function("!window.beforeChoice && " + READY + " && S.cash === 777777", timeout=180000)
        after = await pg.evaluate("""async () => {
          await cloudHist();
          const h = CLOUD.hist.list.find(x => x.src === 'side' && x.kind === 'conflict');
          const copy = h && await cloudRpc('save_side_get', {sid:+h.id.split(':')[1]});
          return {note:window.takeNote, prev:CLOUD.hist.prev?.summary.cash,
                  cash:copy && (await codeRead(copy.data)).o.cash};
        }""")
        check(len(DB['side']) == n + int(retry) and after.get('cash') == (cash if retry else None)
              and after.get('prev') == (None if full else cash) and bool(after['note'])
              and ('på kontoen i 30 dager' in after['note']) == retry
              and ('tatt vare på' not in after['note'] or retry)
              and ('på kontoen i 30 dager' if retry else 'Ingen sikkerhetskopi' if full else 'Lokal kopi') in after['note'],
              'account save loaded, discarded game retrievable only where confirmed, case %d' % i, after)
    DB['side_reply'] = 'ok'

async def verified_switch(br):
    """A transfer with a failed last write, then no space for the previous save on the old phone."""
    DB.update(row=None, side=[], side_reply='ok', hist=[], calls=[])
    pc, a, ea = await device(br, 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/124.0.0.0')
    mobile, b, eb = await device(br, IOS)
    try:
        await boot(a)
        await a.evaluate("async()=>{ S.intro=true; S.tut=0; S.t=900; S.cash=1000; save(); await cloudSaveSoon(false,true); }")
        await b.goto(GAME)
        await b.wait_for_function("document.body.innerText.includes('Henter spillet fra')", timeout=60000)
        await a.evaluate("cloudWake()")
        await b.wait_for_function(READY+" && S.cash===1000", timeout=120000)
        await a.wait_for_selector('#cgPlay')
        async def down(route):
            await route.fulfill(status=503, body='{}')
        await a.route('**/rpc/save_claim', down)
        await a.click('#cgPlay')
        await a.wait_for_function("!TAB.held || !!document.querySelector('#cgTransferRetry')")
        blocked = await a.evaluate("TAB.held && !!document.querySelector('#cgTransferRetry')")
        check(blocked and DB['row']['active_name']=='iPhone', 'failed claim at equal revision keeps the PC blocked')
        if not blocked: return
        await a.unroute('**/rpc/save_claim', down)
        await b.evaluate("()=>{ S.cash=8000; save(); }")
        await b.route('**/rpc/save_put4', down)
        claims = DB['calls'].count('save_claim')
        await a.evaluate("()=>{ const retry=document.querySelector('#cgTransferRetry'); retry.click(); retry.click(); }")
        await a.wait_for_function("document.body.innerText.includes('Henter spillet fra')")
        check(DB['calls'].count('save_claim') == claims+1, 'double tap starts only one transfer')
        await b.evaluate('cloudWake()')
        await b.wait_for_selector('#cgPlay')
        await a.wait_for_selector('#cgVerified', timeout=80000)
        check(await a.evaluate("TAB.held && /ikke bekreftet/.test(document.querySelector('#cloudGate').innerText)")
              and await b.evaluate("TAB.held && S.cash===8000") and DB['row']['summary']['cash']==1000,
              'a failed handover requires an explicit choice even with a readable account')
        await shots(a, 'transfer', '#cloudGate .cg-card')
        await a.click('#cgTransferRetry')
        await a.wait_for_selector('#cgVerified')
        check(await a.evaluate("TAB.held"), 'a second claim cannot erase an unresolved handover')
        # A third device can take control while this warning is on screen.
        async def stolen(route):
            await route.fulfill(json=dict(head(),active_dev='third'))
        await a.route('**/rpc/save_head', stolen)
        await a.click('#cgVerified')
        await a.wait_for_selector('#cgTransferRetry')
        check(await a.evaluate("TAB.held && !document.querySelector('#cgVerified')"), 'ownership is checked again after accepting the warning')
        await a.unroute('**/rpc/save_head', stolen)
        await a.click('#cgTransferRetry')
        await a.click('#cgVerified')
        await a.wait_for_function(READY+' && S.cash===1000 && !TAB.held', timeout=120000)
        await a.evaluate("async()=>{ S.cash=1200; save(); await cloudSaveSoon(false,true); }")
        await b.unroute('**/rpc/save_put4', down)
        await b.evaluate("""()=>{localStorage.removeItem(KEY_PREV); const set=Storage.prototype.setItem;
          Storage.prototype.setItem=function(k,v){
            if(k===KEY_PREV) throw new DOMException('quota','QuotaExceededError');
            return set.call(this,k,v);
          };
        }""")
        DB['side_reply']='deny'
        await b.click('#cgPlay')
        await b.wait_for_function("document.body.innerText.includes('Henter spillet fra')")
        await a.evaluate('cloudWake()')
        await a.wait_for_selector('#cgPlay')
        await b.wait_for_selector('#cgCloud')
        check(await b.evaluate("TAB.held && !!document.querySelector('#cgHere')") and not DB['side'],
              'the previous device must choose before an unconfirmed save can be replaced')
        await b.click('#cgCloud')
        await b.wait_for_selector('#cgTransferRetry')
        check(await b.evaluate("TAB.held && JSON.parse(saveRaw()).cash===8000 && !localStorage.getItem(KEY_PREV)")
              and not DB['side'], 'the only copy stays in place when its archive is refused')
        DB['side_reply']='ok'
        await b.click('#cgTransferRetry')
        await b.wait_for_function(READY+' && S.cash===1200 && !TAB.held', timeout=120000)
        check(len(DB['side'])==1 and await b.evaluate("async data=>(await codeRead(data)).o.cash", DB['side'][0]['data'])==8000,
              'retry preserves the actual phone game before replacing it even without room for KEY_PREV')
        await mobile.close()
        DB['row']['active_at'] -= 120
        rev=DB['row']['rev']
        for failure in ['null','timeout','stale','taken','invalid']:
            async def fault(route):
                if failure=='timeout': return await route.abort('timedout')
                if failure=='null': return await route.fulfill(body='null', content_type='application/json')
                if failure=='taken': return await route.fulfill(json=dict(head(),active_dev='another'))
                row=dict(DB['row'], rev=rev-1) if failure=='stale' else dict(DB['row'], data='not a save')
                await route.fulfill(json=row)
            target='**/rpc/save_head' if failure=='taken' else '**/rpc/save_get'
            await a.route(target, fault)
            await a.click('#cgPlay' if failure=='null' else '#cgTransferRetry')
            await a.wait_for_selector('#cgTransferRetry')
            check(await a.evaluate("TAB.held && !CLOUD.forceNext && S.cash===1200 && !document.querySelector('#cgVerified')")
                  and DB['row']['rev']==rev, 'no stale play or write after '+failure)
            await a.unroute(target, fault)
        await a.click('#cgTransferRetry')
        await a.wait_for_function(READY+' && !TAB.held && S.cash===1200',timeout=120000)
        check(not ea and not eb and DB['row']['active_dev']==await a.evaluate('deviceId()'), 'normal retry restores control with no page errors', ea+eb)
        # Existing saves received revision 0 when counting was introduced. A reload must keep a pending 0 distinct from no wait.
        await a.evaluate("()=>{TAB.held=true; transferRevision(0)}")
        DB['row']['rev']=0
        await a.reload()
        await a.wait_for_selector('#cgVerified',timeout=60000)
        check(await a.evaluate("transferRevision()===0 && !CLOUD.ready"), 'revision zero still requires confirmation after reload')
        await a.click('#cgVerified')
        await a.wait_for_function("!!document.querySelector('#cgCloud') || ("+READY+")",timeout=120000)
        if await a.locator('#cgCloud').count():
            check(await a.evaluate("transferRevision()===0 && !CLOUD.ready"),'pending revision zero stays protected during comparison')
            await a.click('#cgCloud')
        await a.wait_for_function(READY+' && S.cash===1200',timeout=120000)
        check(await a.evaluate("transferRevision()===null") and not ea, 'confirmed pre-counter save opens and clears the wait',ea)
    finally:
        await pc.close()
        await mobile.close()

async def receipts(br):
    """Two saves on the same clock tick must still identify different snapshots."""
    DB.update(row=None, side=[], side_reply='ok', hist=[], calls=[])
    ctx, pg, errs = await device(br, TAB)
    try:
        await boot(pg)
        await pg.evaluate("""()=>{S.intro=true; S.tut=0; S.t=900; S.cash=6000; save();
          PHONE.show(true); PHONE.open('innst'); PHONE.dact('innst','sub',{s:'konto'}); PHONE.render();
        }""")
        async def empty(route):
            await route.fulfill(body='null',content_type='application/json')
        await pg.route('**/rpc/save_put4',empty)
        note=await pg.evaluate("""async()=>{CLOUD.ready=false; CLOUD.unsure={why:'nett',at:Date.now()};
          await cloudRecheck(); return document.querySelector('#syncNote').innerText;}""")
        check('Lagret' not in note and 'Vent' in note and DB['row'] is None, 'contact alone gives neither a save time nor permission to switch',note)
        await pg.wait_for_function("!CLOUD.saving && CLOUD.stat!=='ok' && CLOUD.stat!=null")
        note=await pg.evaluate("document.querySelector('#syncNote').innerText")
        check('Vent' in note and 'Lagrer' not in note and 'Du kan bytte' not in note, 'empty reply ends the saving state and warns the player',note)
        await pg.unroute('**/rpc/save_put4',empty)
        state=await pg.evaluate("""async()=>{
          const now=Date.now, stamp=now()+5; let sent;
          try {
            Date.now=()=>stamp; S.cash=7000; save(); sent=cloudSaveSoon(false,true);
            S.cash=9000; save();
          } finally {Date.now=now;}
          await sent;
          return {sq:syncGet()?.sq,seq:S.seq,note:document.querySelector('#syncNote').innerText};
        }""")
        row=DB['row']
        payload=await pg.evaluate("async data=>{const {o}=await codeRead(data);return [o.cash,o.seq,new Date(o.lastReal).toISOString()]}",row['data'])
        check(payload==[7000,state['sq'],row['saved_at']] and row['summary']['cash']==7000 and state['sq']<state['seq'],
              'summary and acknowledged sequence belong to the encoded snapshot', [payload,state,row['summary']['cash']])
        check('Du kan bytte' not in state['note'] and 'Vent' in state['note'], 'later progress in the same millisecond blocks switching',state)
        note=await pg.evaluate("async()=>{await cloudSaveSoon();return document.querySelector('#syncNote').innerText}")
        check(DB['row']['rev']>row['rev'] and 'Du kan bytte enhet' in note
              and await pg.evaluate("async data=>(await codeRead(data)).o.cash",DB['row']['data'])==9000,
              'next ordinary upload acknowledges the remaining change',note)
        changed=await pg.evaluate("""()=>{
          const cash=S.cash;
          S.cash++; save();
          const dirty=document.getElementById('syncNote').innerText;
          S.lang='en'; const english=cloudStatusText();
          S.lang='no'; S.cash=cash; save();
          return {dirty,english};
        }""")
        check('Vent' in changed['dirty'] and 'Du kan bytte' not in changed['dirty'] and 'Wait' in changed['english'],
              'new local save immediately revokes the visible switch permission in Settings',changed)
        await ctx.close()
        DB['row']['active_at']-=120
        mobile,b,eb=await device(br,IOS)
        await b.goto(GAME)
        await b.wait_for_function(READY,timeout=120000)
        check(await b.evaluate("S.cash===9000") and not errs and not eb, 'new mobile profile loads the acknowledged progress',errs+eb)
        await mobile.close()
    finally:
        await ctx.close()

async def rejected_start(br):
    """A new device must not play or keep anything of the account before it has actually claimed it. The account's game may be read beside
    the map from 25.12.2026 (ui/10f-cloud.js cloudWarm), so it is no longer enough that save_get was not called: after a refused claim
    nothing more is read, and nothing of what was read early is in the game, on the device or sent back."""
    DB.update(row=None, side=[], side_reply='ok', hist=[], calls=[])
    ctx, pg, errs = await device(br, TAB)
    await boot(pg); await pg.wait_for_function("CLOUD.ready && !CLOUD.saving", timeout=60000)
    await pg.evaluate("async()=>{S.intro=true; S.tut=0; S.t=925; S.cash=777777; save(); await cloudSaveSoon(false,true);}")
    await ctx.close(); account = dict(DB['row'], active_dev=None, active_name=None, active_at=None, active_since=None)   # (nobody plays it now: no hand-over to wait for)
    for failure, row in [(f, r) for r in (None, account) for f in ('503', 'timeout', 'empty')]:
        DB.update(row=row and dict(row), side=[], side_reply='ok', hist=[], calls=[])
        what = failure + (', an account with a game' if row else '')
        ctx, pg, errs = await device(br, IOS)
        try:
            async def reject(route):
                DB['calls'].append('save_claim')
                if failure == 'timeout': return await route.abort('timedout')
                await route.fulfill(status=503 if failure == '503' else 200, body='{}' if failure == '503' else '')
            await pg.route('**/rpc/save_claim', reject)
            await pg.goto(GAME)
            for _ in range(600):
                if await pg.locator('#cgTransferRetry').count() or await pg.evaluate("typeof CLOUD !== 'undefined' && !!CLOUD.ready"): break
                await asyncio.sleep(.1)
            await asyncio.sleep(.5)   # (an early answer still on its way has come)
            blocked = await pg.locator('#cgTransferRetry').is_visible(); calls = list(DB['calls'])
            after = calls[calls.index('save_claim'):] if 'save_claim' in calls else ['save_get']
            st = await pg.evaluate("({ready:CLOUD.ready, sim:SIMREADY, cash:typeof S !== 'undefined' && S ? S.cash : null, raw:(saveRaw() || '').length, rv:TAB.rv ?? null})")
            check(blocked and 'save_get' not in after and not any(c.startswith('save_put') for c in calls) and not st['ready'] and not st['sim'] and
                  st['cash'] != 777777 and st['raw'] == 0 and st['rv'] is None,
                  'new device stays blocked with nothing of the account in use on claim '+what, [calls[:8], st])
            logged = await pg.evaluate("Object.keys(CLOUD.errSeen).some(k=>k.startsWith('SAVE_FETCH_FAILED:'))")
            check(logged == (failure=='empty'), 'only invalid claim replies count as fetch faults: '+what)
            if blocked:
                await pg.unroute('**/rpc/save_claim', reject); DB['calls'].clear()
                await pg.click('#cgTransferRetry')
                # (the account's game taken loads the page again)
                await pg.wait_for_function("typeof CLOUD !== 'undefined' && CLOUD.ready && typeof S !== 'undefined' && !!S" + (" && S.cash === 777777" if row else ""), timeout=90000)
                cash = await pg.evaluate('S.cash')
                check(DB['calls'][0] == 'save_claim' and not errs and (cash == 777777) == bool(row), 'confirmed account starts with its own game after '+what, [errs, cash, DB['calls'][:6]])
        finally:
            await ctx.close()


async def skipped_transfer(br):
    DB.update(row=None, side=[], side_reply='ok', hist=[], calls=[])
    ctx, pg, errs = await device(br, TAB)
    try:
        await boot(pg)
        # A handoff sends the stored fleet, whereas an ordinary upload reads the bound vessel from the live game.
        summaries = await pg.evaluate("""() => {
          const fleet = [{id:4, boatName:'Nord', boat:{type:'trebat'}, lic:{id:'a'}},
                         {id:7, boatName:'Sør', boat:{type:'sjark'}, lic:{id:'h9'}}];
          const stored = {v:2, cur:7, fleet}, raw = JSON.stringify(stored);
          const pick = o => { const m = saveSum(o); return [m.boat, m.type, m.hj]; };
          return [pick(stored), pick({...stored, boatName:'', boat:{type:'snekke'}, lic:null}),
                  pick({boatName:'Sol', boat:{type:'trebat'}}), JSON.stringify(stored) === raw];
        }""")
        check(summaries == [['Sør','sjark',['a','h9']], ['','snekke',['a']], ['Sol','trebat',[]], True],
              'stored summary follows the selected vessel, live clears win, old saves still work, input is unchanged', summaries)
        # Quota cooperation tests membership. Repeated lengths must not crowd the last vessel out of the summary.
        rights = await pg.evaluate("""() => {
          const fleet = Array.from({length:13}, (_,i) => ({id:i+1, lic:{id:i===12 ? 'h9' : 'h7'}}));
          return [saveSum({fleet,cur:1}).hj, saveSum({fleet,cur:13}).hj, saveSum({fleet,cur:13,lic:null}).hj];
        }""")
        check(rights == [['h7','h9'], ['h7','h9'], ['h7']],
              'a repeated quota length never hides a later length, including on the selected vessel', rights)
        await pg.evaluate("""async()=>{S.intro=true; S.tut=0; S.t=925; S.cash=111111; save();
          await cloudSaveSoon(false,true); S.cash=123456; S.t=1570; save();}""")
        n = DB['calls'].count('save_put4')
        for reason in ['late', 'revision', 'not ready', 'old server']:
            state = await pg.evaluate("""async why=>{
              TAB.held=false; passSet(false); cloudGateHide();
              CLOUD.beatAt=Date.now()-(why==='late'?44782:1); CLOUD.ready=why!=='not ready'; CLOUD.noPut4=why==='old server';
              await cloudPassed({active_dev:'other',active_name:'iPhone',active_since:new Date().toISOString(),
                active_age:1,rev:TAB.rv+(why==='revision'?1:0)});
              return [passState(),TAB.held,JSON.parse(saveRaw()).cash];
            }""", reason)
            check(state==['2',True,123456] and DB['calls'].count('save_put4')==n,
                  'skipping a handoff protects the tablet game: '+reason,state)
        await pg.evaluate("()=>{CLOUD.noPut4=false;CLOUD.ready=true;passSet(true,true);}")
        await pg.reload()
        await pg.wait_for_function("!!document.querySelector('#cgHere') || ("+READY+")",timeout=120000)
        if not await pg.locator('#cgHere').count():
            check(False,'reload asks before taking even this device’s own older account game',await pg.evaluate('S.cash'))
            return
        choices = await pg.evaluate("""()=>['cgHere','cgCloud'].map(k=>document.getElementById(k).innerText)""")
        check('123 456' in choices[0] and '111 111' in choices[1] and '02:10' in choices[0] and '15:25' in choices[1]
              and not DB['side'] and DB['row']['rev']==1, 'reload compares both balances and game times before changes',choices)
        await shots(pg,'recovery','#cgHere')
        DB['side_reply']='deny'
        await pg.click('#cgHere')
        await pg.wait_for_selector('#cgTransferRetry')
        check(await pg.locator('#cgExport').is_visible() and DB['row']['rev']==1 and await pg.evaluate('JSON.parse(saveRaw()).cash===123456'),
              'archive limit offers verified file backup without overwriting either game')
        DB['side_reply']='ok'
        await pg.click('#cgTransferRetry')
        await pg.wait_for_function(READY+' && S.cash===123456',timeout=120000)
        check(len(DB['side'])==1 and await pg.evaluate("async d=>(await codeRead(d)).o.cash",DB['side'][0]['data'])==111111
              and DB['row']['summary']['cash']==123456 and not DB['hist'] and not errs,
              'local choice keeps the exact account game and uploads without force',errs)
    finally:
        await ctx.close()


async def serialization_failure(br):
    DB.update(row=None, side=[], side_reply='ok', hist=[], calls=[])
    ctx, pg, errs = await device(br, TAB)
    try:
        await boot(pg)
        failed = await pg.evaluate("""async()=>{
          S.cash=5500;save();SAVEFULL.raw=saveRaw();S.cash=8800;
          const original=saveJson;
          try{saveJson=()=>{throw new Error('synthetic serialization failure')};await saveCode({});return false}
          catch(e){return true}finally{saveJson=original}
        }""")
        check(failed and not errs, 'full storage plus serialization error cannot send old bytes as a new save',errs)
    finally:
        await ctx.close()


async def recovery_options(br):
    """Test a real resend and a file verified by reading it back, not a click on a download link."""
    DB.update(row=None, side=[], side_reply='ok', hist=[], calls=[])
    ctx, pg, errs = await device(br, TAB)
    try:
        await boot(pg)
        await pg.evaluate("""async()=>{S.intro=true; S.tut=0; S.t=900; S.cash=2000; save();
          await cloudSaveSoon(false,true); S.cash=3000;save(); CLOUD.beatAt=Date.now()-45000;}""")
        claim({'device':'other','device_name':'iPhone'})
        await pg.evaluate("h=>cloudPassed(h)",head())
        await pg.click('#cgSendAgain')
        await pg.wait_for_function("passState()==='1' && !CLOUD.resending")
        check(DB['row']['active_dev']=='other' and DB['row']['summary']['cash']==3000 and
              await pg.evaluate("async d=>(await codeRead(d)).o.cash",DB['row']['data'])==3000,
              'resend writes the tablet game without taking control from the other device')
        await pg.evaluate("""()=>{cloudGateHide();TAB.held=false;S.cash=4000;save();CLOUD.beatAt=0;}""")
        await pg.evaluate("h=>cloudPassed(h)",head())
        DB['row']['active_at']-=120
        DB['side_reply']='deny'
        await pg.click('#cgPlay')
        await pg.click('#cgCloud')
        await pg.wait_for_selector('#cgExport')
        await shots(pg,'filecard','#cloudGate .cg-card')
        async with pg.expect_download() as pending:
            await pg.click('#cgExport')
        download = await pending.value
        raw = (await download.path()).read_bytes()
        check(await pg.evaluate("async d=>(await codeRead(d)).o.cash",raw.decode())==4000 and
              await pg.evaluate("TAB.held && JSON.parse(saveRaw()).cash===4000"),
              'download contains the untransferred game and download alone does not release the gate')
        for content in [b'x'*len(raw),raw]:
            async with pg.expect_file_chooser() as picker:
                await pg.click('#cgVerify')
            await (await picker.value).set_files({'name':'save.txt','mimeType':'text/plain','buffer':content})
            if content != raw:
                await pg.wait_for_function("!!document.querySelector('#cgFileError')?.textContent")
                check(await pg.evaluate("TAB.held && JSON.parse(saveRaw()).cash===4000"), 'wrong file leaves the tablet game protected')
        await pg.wait_for_function(READY+' && S.cash===3000',timeout=120000)
        check(not DB['side'] and await pg.evaluate("!passState() && !TAB.held"), 'only the verified backup allows the account game to open')
        await pg.evaluate("async()=>{CLOUD.guest=true; await cloudPassed({active_dev:'other'})}")
        await pg.click('#cgGuestStay')
        check(await pg.evaluate("!CLOUD.ready && !TAB.held && !document.querySelector('#cloudGate') && S.cash===3000")
              and not errs,'guest can keep playing locally without claiming or replacing a game',errs)
    finally:
        await ctx.close()


async def guest_resume(br):
    """A guest must not claim another device's game or stay disconnected after ownership returns."""
    DB.update(row=None, side=[], side_reply='ok', hist=[], calls=[])
    ctx, pg, errs = await device(br, TAB, guest=True)
    try:
        await pg.route('**/auth/v1/signup', lambda route: route.fulfill(json={
            'access_token':'test_guest','refresh_token':'refresh','expires_in':3600,'user':{'id':'guest_847'}}))
        await boot(pg)
        await pg.evaluate("""async()=>{S.intro=true; S.t=900; S.cash=4000; save(); await cloudSaveSoon(false,true)}""")
        rev, owner = DB['row']['rev'], DB['row']['active_dev']
        claim({'device':'other','device_name':'other'})
        await pg.evaluate("""async()=>{S.cash=5000; save(); await cloudSaveSoon(false,true)}""")
        await pg.click('#cgGuestStay')
        puts = DB['calls'].count('save_put4')
        await pg.evaluate("cloudSaveSoon(false,true)")
        check(await pg.evaluate("CLOUD.guest && !CLOUD.ready && S.cash===5000") and DB['calls'].count('save_put4')==puts
              and DB['row']['active_dev']=='other', 'guest stays local while another device owns the game')
        DB['row'].update(active_dev=owner, rev=rev+1)
        await pg.evaluate("cloudSaveSoon(false,true)")
        check(DB['calls'].count('save_put4')==puts and not await pg.evaluate('CLOUD.ready'),
              'even the right device cannot resume from a different revision')
        DB['row']['rev'] = rev
        await pg.evaluate("cloudSaveSoon(false,true)")
        check(await pg.evaluate('CLOUD.ready && S.cash===5000') and DB['row']['summary']['cash']==5000
              and DB['row']['rev']==rev+1 and not DB['hist'] and 'save_claim' not in DB['calls'] and not errs,
              'guest resumes ordinary saving only on the same device and revision', DB['calls'])
    finally:
        await ctx.close()


async def upgrade_recovery(br):
    """A legacy page wrote '1' before its first attempt. Preserve even bytes that cannot be decoded."""
    for scenario in ('legacy', 'damaged', 'late'):
        broken = scenario == 'damaged'
        DB.update(row=None, side=[], side_reply='ok', hist=[], calls=[])
        ctx, pg, errs = await device(br, TAB)
        try:
            await boot(pg)
            await pg.evaluate("""async()=>{S.intro=true; S.tut=0; S.t=925; S.cash=111111; save();
              await cloudSaveSoon(false,true); S.t=1570; S.cash=123456; save()}""")
            DB['row'].update(device='phone', device_name='iPhone', active_dev='phone', active_at=time.time()-180)
            # Seed storage before the next script runs, not with the new writer.
            if scenario == 'late':
                # A legacy tab writes after cloudReceive has checked the mark but before cloudSync.
                async def mark(route):
                    await pg.evaluate("localStorage.setItem('dsb_passed_user_sync','1')")
                    await route.fallback()
                await pg.route('**/rpc/save_get', mark, times=1)
            else:
                await pg.evaluate("broken=>sessionStorage.setItem('seed_upgrade',broken?'bad':'good')", broken)
            await pg.add_init_script("""const seed847=sessionStorage.getItem('seed_upgrade');
                if(seed847){sessionStorage.removeItem('seed_upgrade');
                  localStorage.setItem('dsb_passed_user_sync',seed847==='bad'?'2':'1');
                  if(seed847==='bad')localStorage.setItem('kystfiske_v2','{"v":2,"cash":123456,');}""")
            await pg.reload()
            await pg.wait_for_function("!!document.querySelector('#cgHere,#cgDamaged,#cgTransferRetry') || ("+READY+")",timeout=120000)
            if broken:
                raw = '{"v":2,"cash":123456,'
                seen = await pg.locator('#cgDamaged').is_visible()
                check(seen and await pg.evaluate("saveRaw()") == raw and not DB['side'],
                      'unreadable local game offers recovery without replacing or uploading it')
                if not seen: continue
                await shots(pg,'damaged','#cgVerify')
                async with pg.expect_download() as pending:
                    await pg.click('#cgExport')
                download = await pending.value
                file = (await download.path()).read_bytes()
                check(json.loads(file)['raw']==raw and await pg.evaluate("saveRaw()") == raw,
                      'private recovery file contains exact unreadable text')
                for content in [b'?'*len(file),file]:
                    async with pg.expect_file_chooser() as chooser:
                        await pg.click('#cgVerify')
                    await (await chooser.value).set_files({'name':'copy.json','mimeType':'application/json','buffer':content})
                    if file!=content:
                        await pg.wait_for_function("!!document.querySelector('#cgFileError')?.textContent")
                        check(await pg.evaluate("saveRaw()") == raw, 'wrong recovery file preserves the original')
                await pg.click('#cgUseAccount')
            else:
                choice = await pg.locator('#cgHere').is_visible()
                check(choice and await pg.evaluate("JSON.parse(saveRaw()).cash===123456 && passState()==='2'") and
                      not DB['side'] and '123 456' in await pg.inner_text('#cgHere') and '111 111' in await pg.inner_text('#cgCloud'),
                      'legacy mark 1 cannot silently replace unsent progress: '+scenario)
                if not choice: continue
                await pg.click('#cgCloud')
            await pg.wait_for_function(READY+' && S.cash===111111',timeout=120000)
            archived = not DB['side'] if broken else len(DB['side'])==1 and await pg.evaluate(
                "async data=>(await codeRead(data)).o.cash",DB['side'][0]['data'])==123456
            check(archived and not errs and await pg.evaluate("!passState()") and DB['row']['summary']['cash']==111111,
                  'account game opens only after protecting '+('damaged bytes' if broken else 'legacy local game'),errs)
        finally:
            await ctx.close()


async def late_retry(br):
    DB.update(row=None, side=[], side_reply='ok', hist=[], calls=[])
    ctx, pg, errs = await device(br, TAB)
    try:
        await boot(pg)
        await pg.evaluate("""async()=>{S.intro=true; S.tut=0; S.t=900; S.cash=2000;save();await cloudSaveSoon(false,true);
          S.cash=3000;save();CLOUD.beatAt=0;}""")
        claim({'device':'other','device_name':'iPhone'})
        await pg.evaluate("h=>cloudPassed(h)",head())
        # A phone waiting at the gate does not beat. Keep the same session and revision.
        DB['row']['active_at']-=125
        await pg.click('#cgSendAgain')
        await pg.wait_for_function("!CLOUD.resending && !!document.getElementById('cgPlay')")
        check(DB['row']['active_dev']=='other' and DB['row']['summary']['cash']==3000 and
              await pg.evaluate("passState()==='1' && TAB.held && !!document.querySelector('#cgSendResult')"),
              'resend still works after 125s on the same revision and reports success')
        await pg.evaluate("""()=>{cloudGateHide();TAB.held=false;S.cash=4000;save();CLOUD.beatAt=0;}""")
        DB['row']['active_at']=time.time()
        await pg.evaluate("h=>cloudPassed(h)",head())
        before = DB['calls'].count('save_put4')
        claim({'device':'third','device_name':'PC'})
        await pg.click('#cgSendAgain')
        await pg.wait_for_function("!CLOUD.resending && !!document.getElementById('cgPlay')")
        check(DB['calls'].count('save_put4')==before and not errs and await pg.evaluate("""passState()==='2' &&
              JSON.parse(saveRaw()).cash===4000 && TAB.held && !document.querySelector('#cgSendAgain') &&
              !!document.querySelector('#cgSendResult')?.innerText"""),
              'changed receiver explicitly rejects retry and cannot silently become the new target',errs)
    finally:
        await ctx.close()


async def delayed_handoff(br):
    """The old device times out, but the server commits the write after the warning is visible."""
    DB.update(row=None, side=[], side_reply='ok', hist=[], calls=[])
    old, a, ea = await device(br, TAB)
    new, b, eb = await device(br, IOS)
    pending = []
    try:
        await boot(a)
        refresh = await a.evaluate("""async()=>{
          S.intro=true; S.tut=0; S.t=900; S.cash=1000;
          const original=cloudRefreshStatus;
          try {cloudRefreshStatus=()=>{throw new Error('synthetic render error')}; save();}
          finally {cloudRefreshStatus=original}
          const ok=!SAVEFULL.at && JSON.parse(localStorage.getItem(KEY)).cash===1000;
          await cloudSaveSoon(false,true); S.cash=8000; save(); return ok;
        }""")
        check(refresh, 'a failed status redraw cannot turn a successful local save into a storage failure')
        async def delay(route):
            data = route.request.post_data_json
            if not data.get('handoff'): return await route.fallback()
            pending.append(data)
            await route.abort('timedout')
        async def fresh(route):
            await a.evaluate('cloudBeat(true)')
            await route.fallback()
        await a.route('**/rpc/save_put4',delay)
        await b.route('**/rpc/save_claim',fresh,times=1)
        await b.goto(GAME)
        await b.wait_for_function("document.body.innerText.includes('Henter spillet fra')",timeout=60000)
        await a.evaluate('cloudWake()')
        await b.wait_for_selector('#cgVerified',timeout=80000)
        check(await b.evaluate('''()=>{
          const node=document.createElement('div'), boat='A<B &lt; C', summary={day:1,cash:1000,boat};
          node.innerHTML=sumText(summary);
          return node.innerText.includes(boat) && !node.children.length &&
                 sumText(summary,null,true).includes(boat);
        }'''), 'vessel name survives HTML and plain-text summaries exactly')
        check(len(pending)==1 and DB['row']['summary']['cash']==1000 and
              await b.evaluate("!CLOUD.ready && transferRevision()===1") and
              await a.evaluate("TAB.held && passState()==='2'"), 'both devices wait while the handoff is still pending')
        if len(pending)!=1: return
        receipt=put4(pending[0])
        await b.click('#cgVerified')
        await b.wait_for_function("document.body.innerText.includes('Fikk ikke hentet spillet')")
        # (19.12.2026, Driftens kontroll av d61919edb, funn 2: the late handoff is an expected race, not a fault: no SAVE_FETCH_FAILED
        # for the error list, and the card says what happened, not «Sjekk nettet»)
        race = await b.evaluate("""()=>({gate:document.getElementById('cloudGate').innerText,
          fetch:Object.keys(CLOUD.errSeen||{}).filter(k=>k.startsWith('SAVE_FETCH_FAILED:'))})""")
        check(not race['fetch'] and 'Sjekk nettet' not in race['gate'] and 'lagret nettopp' in race['gate'],
              'a handoff that lands during the warning is no fetch failure and says the other device just saved', race)
        check(receipt['ok'] and DB['row']['summary']['cash']==8000 and
              await b.evaluate("!CLOUD.ready && !document.querySelector('#cgVerified')"),
              'a handoff committed after the warning prevents opening the old account snapshot')
        await b.click('#cgTransferRetry')
        await b.wait_for_function(READY+' && S.cash===8000', timeout=120000)
        check(not ea and not eb and not DB['hist'] and await b.evaluate("transferRevision()===null") and
              await a.evaluate("TAB.held && JSON.parse(saveRaw()).cash===8000"),
              'retry loads the delayed handoff and leaves the old device protected',ea+eb)
    finally:
        await old.close()
        await new.close()


async def confirmed_takeover(br):
    """Drive the phone write before the tablet wakes. Never depend on the 30 s timer."""
    for mode in ('silent', 'button', 'unsent', 'changed bytes', 'old mark'):
        DB.update(row=None, side=[], side_reply='ok', hist=[], calls=[])
        ctx, pg, errs = await device(br, TAB)
        try:
            await boot(pg)
            sent = await pg.evaluate("""async()=>{
              S.intro=true; S.tut=0; S.t=900; S.cash=3100; await cloudSaveSoon(false,true);
              const next=JSON.parse(saveRaw()); next.cash=8400; next.seq++;
              return {current:cloudCurrent(),data:await rawCode(JSON.stringify(next))};
            }""")
            assert sent['current'] and DB['row']['rev']==1
            if mode=='unsent':
                await pg.evaluate("()=>{S.cash=9700; save()}")
            elif mode=='changed bytes':
                await pg.evaluate("()=>{const o=JSON.parse(saveRaw());o.cash=9700;localStorage.setItem(KEY,JSON.stringify(o))}")
            elif mode=='old mark':
                await pg.evaluate("localStorage.setItem(passKey(),'1')")
            uncertain = mode in ('unsent', 'changed bytes', 'old mark')
            phone = {'device':'phone', 'device_name':'iPhone'}
            claim(phone)
            assert put4(dict(phone, base_rev=1, saved_at=iso(), game_t=900, data=sent['data'],
                             summary=dict(DB['row']['summary'],cash=8400)))['rev']==2
            if mode!='silent':
                await pg.evaluate("cloudBeat(true)")
                await pg.wait_for_selector('#cgPlay')
                check(await pg.evaluate("passState()")==('2' if uncertain else '1'),
                      'a skipped upload respects the exact previous receipt: '+mode)
            DB['row']['active_at']-=120
            if mode=='silent':
                await pg.evaluate("cloudBeat(true)")
            else:
                await pg.click('#cgPlay')
            await pg.wait_for_function("!!document.querySelector('#cgHere,#cgTransferRetry') || ("+READY+
                                       " && !TAB.held && S.cash===8400)",timeout=120000)
            result = await pg.evaluate("""()=>({cash:S.cash,held:TAB.held,pick:!!document.querySelector('#cgHere'),
              gate:!!document.querySelector('#cloudGate'),rv:TAB.rv,pass:passState(),stored:JSON.parse(saveRaw()).cash})""")
            if uncertain:
                check(result['held'] and result['pick'] and result['stored']==(3100 if mode=='old mark' else 9700)
                      and result['pass']=='2','uncertain progress still requires a choice: '+mode,result)
            else:
                check(not result['held'] and not result['gate'] and result['cash']==result['stored']==8400
                      and result['rv']==2 and not result['pass'], 'confirmed tablet follows the phone without a choice: '+mode,result)
            check(not errs and not DB['hist'] and not DB['side'] and DB['row']['summary']['cash']==8400
                  and DB['row']['active_name']=='Android-nettbrett','no overwrite or side effects: '+mode,errs)
        finally:
            await ctx.close()


async def expired_takeover(br):
    """A held page must be able to renew its session without writing over either game."""
    for failure in ('lost', 'save_claim', 'save_get', 'save_head', 'full'):
        DB.update(row=None, side=[], side_reply='ok', hist=[], calls=[])
        ctx, pg, errs = await device(br, TAB)
        try:
            await boot(pg)
            await pg.evaluate("""async()=>{
              S.intro=true; S.tut=0; S.t=900; S.cash=3100; await cloudSaveSoon(false,true);
              S.cash=9700; save(); CLOUD.beatAt=0; window.signIns=0; CLOUD.ak.signIn=()=>signIns++;
            }""")
            if failure=='full':
                await pg.evaluate('''()=>{
                  const set=Storage.prototype.setItem;
                  Storage.prototype.setItem=function(k,v){
                    if(k===KEY)throw new DOMException('quota','QuotaExceededError');
                    return set.call(this,k,v);
                  };
                  S.cash=9800;save();
                }''')
            claim({'device':'phone','device_name':'iPhone'})
            await pg.evaluate("h=>cloudPassed(h)",head())
            DB['row']['active_at']-=120
            calls=[]
            async def denied(route):
                calls.append(route.request.url)
                await route.fulfill(status=401,body='{}')
            if failure in ('lost','full'):
                await pg.evaluate("()=>{CLOUD.ak.getAccessToken=async()=>{throw new Error('No access token available')};cloudLost('refresh')}")
            else:
                await pg.route('**/rpc/'+failure, denied)
            await pg.evaluate("()=>{window.original=saveRaw()}")
            await pg.click('#cgPlay')
            await pg.wait_for_selector('#cgIn,#cgTransferRetry,#cgExport')
            if failure=='full':
                export = await pg.is_visible('#cgExport')
                check(export and await pg.evaluate("TAB.held && !signIns && !document.querySelector('#cgIn,#cgRetry')"),
                      'a memory-only save must be secured before redirecting to sign-in')
                if not export: continue
                async with pg.expect_download() as pending:
                    await pg.click('#cgExport')
                raw = (await (await pending.value).path()).read_bytes()
                check(await pg.evaluate("async d=>(await codeRead(d)).raw===original && JSON.parse(original).cash===9800",
                                        raw.decode()), 'renewal backup contains the unsent game')
                async with pg.expect_file_chooser() as picker:
                    await pg.click('#cgVerify')
                await (await picker.value).set_files({'name':'save.txt','mimeType':'text/plain','buffer':raw})
                await pg.wait_for_selector('#cgIn')
            sign = await pg.is_visible('#cgIn')
            check(sign and await pg.inner_text('#cgIn')=='Logg inn' and
                  await pg.evaluate("""TAB.held && SAVE_OFF && !document.querySelector('#cgLater') &&
                  document.querySelector('#cloudGate').innerText.includes('Innloggingen må fornyes')"""),
                  'held device can sign in directly: '+failure,await pg.inner_text('#cloudGate'))
            if sign:
                if failure=='save_claim': await shots(pg,'renewHeld','#cgIn')
                await pg.click('#cgIn')
            check(await pg.evaluate("""signIns===1 && TAB.held && original===saveRaw() && passState()==='2' &&
                  !Object.keys(CLOUD.errSeen).some(k=>k.startsWith('SAVE_FETCH_FAILED:'))""")
                  and len(calls)==(0 if failure in ('lost','full') else 2) and DB['row']['rev']==1
                  and DB['row']['summary']['cash']==3100 and not DB['side'] and not errs,
                  'renewal preserves both games and never reports a fetch failure: '+failure,errs)
        finally:
            await ctx.close()


async def banned_takeover(br):
    """A closed account mid-game (19.12.2026, kontrollen av d61919edb): «Spill her i stedet» on a held device gets save_claim 400
    from ban_block. The start's way must take it: the card about the closed account with feedback, this device's own game, and no
    loop of «Sjekk nettet», no SAVE_FETCH_FAILED and nothing written to the account."""
    DB.update(row=None, side=[], side_reply='ok', hist=[], calls=[])
    ctx, pg, errs = await device(br, TAB)
    try:
        await boot(pg)
        await pg.evaluate("async()=>{ S.intro=true; S.tut=0; S.t=900; S.cash=3100; await cloudSaveSoon(false,true); }")
        # (the account must hold this device's game before the other device takes it: wait for the save to land)
        await pg.wait_for_function("!CLOUD.saving")
        for _ in range(100):
            if DB['row']: break
            await asyncio.sleep(0.1)
        claim({'device': 'phone', 'device_name': 'iPhone'})
        await pg.evaluate("h=>cloudPassed(h)", head())
        await pg.wait_for_selector('#cgPlay')
        rev0, claims = DB['row']['rev'], []
        async def banned(route):
            fn = route.request.url.rsplit('/', 1)[-1]
            if fn == 'save_claim':
                claims.append(1)
                return await route.fulfill(status=400, content_type='application/json', body='{"message":"banned"}')
            return await route.fulfill(status=200, content_type='application/json',
                                       body=json.dumps({'ok': True, 'banned': True, 'at': iso(), 'max': 3, 'why': 'admin'}))
        await pg.route('https://sb.test/rest/v1/rpc/save_claim', banned)
        await pg.route('https://sb.test/rest/v1/rpc/ban_state', banned)
        await pg.evaluate("()=>{ window.beforeBan = true; }")
        await pg.click('#cgPlay')
        try:
            await pg.wait_for_function("""typeof BAN !== 'undefined' && BAN.shown && !TAB.held &&
              document.getElementById('modal').innerText.includes('Kontoen er stengt')""", timeout=180000)
        except Exception:
            pass
        r = await pg.evaluate("""()=>({reloaded:!window.beforeBan, held:typeof TAB !== 'undefined' && TAB.held, shown:typeof BAN !== 'undefined' && BAN.shown,
          card:(document.getElementById('modal')||{}).innerText || '', gate:(document.getElementById('cloudGate')||{}).innerText || '',
          fetch:Object.keys(CLOUD.errSeen||{}).filter(k=>k.startsWith('SAVE_FETCH_FAILED:')), cash:typeof S !== 'undefined' && S.cash})""")
        check(r['shown'] and not r['held'] and 'Kontoen er stengt' in r['card'] and 'Tilbakemelding' in r['card']
              and 'Sjekk nettet' not in r['gate'] and not r['fetch'] and r['cash'] == 3100
              and DB['row']['rev'] == rev0 and len(claims) <= 2 and not errs,
              'a closed account on «Spill her i stedet» shows the closed-account card, plays this device\'s game, no fetch loop',
              dict(r, claims=len(claims), errs=errs[:2]))
    finally:
        await ctx.close()


async def banned_full(br):
    """A closed account on «Spill her i stedet» while the device is full (Codex 19.12.2026, after the merge of #847): the newest
    progress (9 800 kr) is only in memory, the device's storage holds 3 100 kr. A reload read the storage and the progress was gone.
    The closed account is shown in place, nothing goes to the account, and the game goes on from memory with 9 800 kr."""
    DB.update(row=None, side=[], side_reply='ok', hist=[], calls=[])
    ctx, pg, errs = await device(br, TAB)
    try:
        await boot(pg)
        await pg.evaluate("async()=>{ S.intro=true; S.tut=0; S.t=900; S.cash=3100; await cloudSaveSoon(false,true); }")
        await pg.wait_for_function("!CLOUD.saving")
        for _ in range(100):
            if DB['row']: break
            await asyncio.sleep(0.1)
        await pg.evaluate('''()=>{
          const set=Storage.prototype.setItem;
          Storage.prototype.setItem=function(k,v){ if(k===KEY) throw new DOMException('quota','QuotaExceededError'); return set.call(this,k,v); };
          S.cash=9800; save();
        }''')
        check(await pg.evaluate("SAVEFULL.raw != null && JSON.parse(localStorage.getItem(KEY)).cash === 3100 && S.cash === 9800"),
              'the newest progress is only in memory: the device holds 3 100 kr, the game 9 800 kr')
        claim({'device': 'phone', 'device_name': 'iPhone'})
        await pg.evaluate("h=>cloudPassed(h)", head())
        await pg.wait_for_selector('#cgPlay')
        rev0 = DB['row']['rev']
        async def banned(route, request=None):
            fn = route.request.url.rsplit('/', 1)[-1]
            if fn == 'save_claim':
                return await route.fulfill(status=400, content_type='application/json', body='{"message":"banned"}')
            return await route.fulfill(status=200, content_type='application/json',
                                       body=json.dumps({'ok': True, 'banned': True, 'at': iso(), 'max': 3, 'why': 'admin'}))
        await pg.route('https://sb.test/rest/v1/rpc/save_claim', banned)
        await pg.route('https://sb.test/rest/v1/rpc/ban_state', banned)
        # (lastSave now: no autosave for 5 s, so the strip read below is what the closure itself drew, not the next failed save)
        await pg.evaluate("()=>{ window.beforeBan = true; lastSave = Date.now(); }")
        await pg.click('#cgPlay')
        try:
            await pg.wait_for_function("typeof BAN !== 'undefined' && BAN.shown && !TAB.held", timeout=120000)
        except Exception:
            pass
        # (Codex 19.12.2026, on fd6189b31: the strip still promised the account for up to 5 s after the closure)
        strip = await pg.evaluate("(document.getElementById('syncBanner')||{}).innerText || ''")
        check('lagres på kontoen' not in strip and 'Rydd plass i nettleseren' in strip and 'ikke lagret noe sted' in strip,
              'the strip says at once that the game is saved nowhere, not that the account takes it', strip)
        await pg.wait_for_timeout(1500)
        r = await pg.evaluate("""()=>({same:!!window.beforeBan, cash:typeof S !== 'undefined' && S.cash, held:typeof TAB !== 'undefined' && TAB.held,
          shown:typeof BAN !== 'undefined' && BAN.shown, card:(document.getElementById('modal')||{}).innerText || '',
          gate:!!document.getElementById('cloudGate'), fetch:Object.keys(CLOUD.errSeen||{}).filter(k=>k.startsWith('SAVE_FETCH_FAILED:'))})""")
        check(r['same'] and r['cash'] == 9800 and not r['held'] and r['shown'] and 'Kontoen er stengt' in r['card'] and not r['gate']
              and not r['fetch'] and DB['row']['rev'] == rev0 and not errs,
              'a closed account on a full device keeps the progress in memory (9 800 kr), shows the card, writes nothing after the closure', dict(r, errs=errs[:2]))
    finally:
        await ctx.close()


async def banned_recheck(br):
    """A closed account found by the account check mid-session (cloudRecheck, 19.12.2026): the game goes on here without the account,
    as after a start: no reload, CLOUD.ready stays false (no cloud save), the status says the account is closed, no switch card."""
    DB.update(row=None, side=[], side_reply='ok', hist=[], calls=[])
    ctx, pg, errs = await device(br, TAB)
    try:
        await boot(pg)
        await pg.evaluate("async()=>{ S.intro=true; S.tut=0; S.t=900; S.cash=3100; await cloudSaveSoon(false,true); S.cash=4200; save(); }")
        await pg.wait_for_function("!CLOUD.saving")
        rev0 = DB['row']['rev'] if DB['row'] else None
        async def banned(route, request=None):
            fn = route.request.url.rsplit('/', 1)[-1]
            if fn == 'save_claim':
                return await route.fulfill(status=400, content_type='application/json', body='{"message":"banned"}')
            return await route.fulfill(status=200, content_type='application/json',
                                       body=json.dumps({'ok': True, 'banned': True, 'at': iso(), 'max': 3, 'why': 'admin'}))
        await pg.route('https://sb.test/rest/v1/rpc/save_claim', banned)
        await pg.route('https://sb.test/rest/v1/rpc/ban_state', banned)
        r = await pg.evaluate("""async()=>{
          window.beforeBan = true; cloudUnsureNow(new Error('save_get 503'), 'tid');
          await Promise.race([cloudRecheck(), new Promise(res => setTimeout(res, 60000))]);
          await new Promise(res => setTimeout(res, 1500));
          return {same:!!window.beforeBan, banned:CLOUD.banned, ready:CLOUD.ready, held:TAB.held, cash:S.cash,
                  gate:!!document.getElementById('cloudGate'), shown:typeof BAN !== 'undefined' && BAN.shown,
                  fetch:Object.keys(CLOUD.errSeen||{}).filter(k=>k.startsWith('SAVE_FETCH_FAILED:'))};
        }""")
        check(r['same'] and r['banned'] and not r['ready'] and not r['held'] and r['cash'] == 4200 and not r['gate'] and r['shown']
              and not r['fetch'] and (DB['row']['rev'] if DB['row'] else None) == rev0 and not errs,
              'a closed account found by the account check mid-session goes on here without the account, no reload', r)
    finally:
        await ctx.close()


async def wake_streak(br):
    """A device woken a new day (19.12.2026, the check of d61919edb, funn 1): the screen comes on, the day's bonus is counted
    (streakTouch) and the page used to save at once (ui/11-boot.js visibilitychange), before the loop asked the account. The device's
    exact receipt was then gone, and a tablet the phone had passed while it slept got the choice between two saves it did not need.
    Now the bonus waits for the next save, after the account is asked: the confirmed tablet follows the phone without a choice."""
    DB.update(row=None, side=[], side_reply='ok', hist=[], calls=[])
    ctx, pg, errs = await device(br, TAB)
    try:
        await boot(pg)
        sent = await pg.evaluate("""async()=>{
          S.intro=true; S.tut=0; S.t=900; S.cash=3100; await cloudSaveSoon(false,true);
          const next=JSON.parse(saveRaw()); next.cash=8400; next.seq++;
          return {current:cloudCurrent(),data:await rawCode(JSON.stringify(next))};
        }""")
        check(sent['current'] and DB['row'] and DB['row']['rev'] == 1, 'the tablet holds the exact receipt before it sleeps')
        phone = {'device': 'phone', 'device_name': 'iPhone'}
        claim(phone)
        put4(dict(phone, base_rev=1, saved_at=iso(), game_t=900, data=sent['data'], summary=dict(DB['row']['summary'], cash=8400)))
        DB['row']['active_at'] -= 120
        # the page slept: no loop since (lastWall), then the screen comes on a new day
        await pg.evaluate("""()=>{
          window.streakTouch=()=>true; lastWall=Date.now()-60000; CLOUD.beatAt=0;
          Object.defineProperty(document,'hidden',{value:false,configurable:true});
          document.dispatchEvent(new Event('visibilitychange'));
          sessionStorage.setItem('afterWake', JSON.stringify({current:cloudCurrent()}));   // (the take reloads the page)
        }""")
        await pg.wait_for_function("!!document.querySelector('#cgHere,#cgTransferRetry') || (" + READY +
                                   " && !TAB.held && S.cash===8400)", timeout=120000)
        r = await pg.evaluate("""()=>({wake:JSON.parse(sessionStorage.getItem('afterWake') || '{}'), cash:S.cash, held:TAB.held, pick:!!document.querySelector('#cgHere'),
          gate:!!document.querySelector('#cloudGate'), stored:JSON.parse(saveRaw()).cash, pass:passState()})""")
        check(r['wake'].get('current') and not r['held'] and not r['pick'] and not r['gate'] and r['cash'] == r['stored'] == 8400
              and not r['pass'] and not errs and not DB['side'] and DB['row']['summary']['cash'] == 8400,
              'a tablet woken a new day keeps its receipt and follows the phone without a choice', r)
    finally:
        await ctx.close()


async def recheck_claim_fail(br):
    """The account asked again mid-session (cloudRecheck: every 30 s, online again, the page shown) while save_claim fails a moment
    (19.12.2026, Driftens kontroll av d61919edb, funn 1): no device has switched, so the game must not stop behind «Byttet er ikke
    bekreftet»; the strip says the account could not be reached and the game goes on, as before the PR."""
    DB.update(row=None, side=[], side_reply='ok', hist=[], calls=[])
    ctx, pg, errs = await device(br, TAB)
    try:
        await boot(pg)
        await pg.evaluate("async()=>{ S.intro=true; S.tut=0; S.t=900; S.cash=3100; await cloudSaveSoon(false,true); }")
        await pg.wait_for_function("!CLOUD.saving")
        for code in (503, 'timedout'):
            async def fail(route, request=None, code=code):
                if code == 'timedout': return await route.abort('timedout')
                return await route.fulfill(status=code, content_type='application/json', body='{}')
            await pg.route('https://sb.test/rest/v1/rpc/save_claim', fail)
            r = await pg.evaluate("""async()=>{
              cloudUnsureNow(new Error('save_get 503'), 'tid');
              await Promise.race([cloudRecheck(), new Promise(res => setTimeout(res, 60000))]);
              return {gate:(document.getElementById('cloudGate')||{}).innerText || '', held:TAB.held, ready:CLOUD.ready,
                      unsure:!!CLOUD.unsure, fetch:Object.keys(CLOUD.errSeen||{}).filter(k=>k.startsWith('SAVE_FETCH_FAILED:'))};
            }""")
            await pg.unroute('https://sb.test/rest/v1/rpc/save_claim')
            check(not r['gate'] and not r['held'] and r['unsure'] and not r['ready'] and not r['fetch'] and not errs,
                  'a failed account check mid-session keeps playing with the strip, no switch card: %s' % code, r)
    finally:
        await ctx.close()


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        # 1. the tablet plays and saves, then plays on (the catch on the way in) without saving yet
        A = await device(br, TAB); await boot(A[1])
        r = await A[1].evaluate("""async () => { S.intro = true; S.tut = 0; S.t = Math.max(S.t || 0, 900); S.cash = 111111; save(); CLOUD.headT = 0; await cloudSaveSoon(false, true);
          S.cash = 123456; save(); return {rv:TAB.rv, text:cloudStatusText()}; }""")
        check(r['rv'] == 1 and DB['row']['device_name'] == 'Android-nettbrett' and DB['row']['active_dev'] and 'Lagret på kontoen kl.' in r['text'], 'the tablet saves: revision 1, and it has the game', r)
        # 2. the phone starts: takes the game, waits for the tablet's last state, and goes on exactly from it
        B = await device(br, IOS)
        # Make the handoff case start with a fresh beat even when the phone takes a long time to start.
        # The skipped case below covers a stale beat separately.
        async def before_claim(route):
            await A[1].evaluate('cloudBeat(true)')
            await route.fallback()
        await B[1].route('**/rpc/save_claim',before_claim, times=1)
        await B[1].goto(GAME)
        waited = True
        try: await B[1].wait_for_function("/Henter spillet fra Android-nettbrett/.test(document.body.innerText)", timeout=60000, polling=100)
        except Exception: waited = False
        told = True
        try: await B[1].wait_for_function("/Fortsetter der du slapp på Android-nettbrett/.test(document.body.innerText)", timeout=120000, polling=100)
        except Exception: told = False
        await B[1].wait_for_function(READY, timeout=120000)
        b0 = await B[1].evaluate("({cash:S.cash, rv:TAB.rv})")
        check(waited and told and b0['cash'] == 123456 and DB['row']['active_name'] == 'iPhone', 'the phone takes the game, waits for the tablet\'s last state and goes on from exactly there (the catch not saved yet came along)', {'waited': waited, 'told': told, 'b0': b0, 'active': DB['row']['active_name']})
        # 3. the tablet has stopped: it says the game is on the iPhone, and plays no more
        await A[1].wait_for_selector('#cgPlay', timeout=20000)
        a1 = await A[1].evaluate("(async () => { const t0 = S.t, txt = document.getElementById('cloudGate').innerText; await new Promise(r => setTimeout(r, 3000)); return {held:TAB.held, txt, same:S.t === t0}; })()")
        check(a1['held'] and a1['same'] and 'Spillet er åpent på iPhone' in a1['txt'] and 'Spill her i stedet' in a1['txt'], 'the tablet stops playing at once and says the game is on the iPhone', a1)
        await shots(A[1], 'held', '#cgPlay')
        # 4. the phone plays on; «Spill her i stedet» on the tablet takes the game back with what the phone did, and the phone stops
        await B[1].evaluate("(() => { S.cash = 222222; save(); })()")
        await A[1].click('#cgPlay')
        await A[1].wait_for_function(READY + " && S.cash === 222222", timeout=120000)
        await B[1].wait_for_selector('#cgPlay', timeout=20000)
        check(DB['row']['active_name'] == 'Android-nettbrett' and await B[1].evaluate("TAB.held"), '«Spill her i stedet» brings the game back to the tablet as the phone left it, and the phone stops in its turn', DB['row']['active_name'])
        # 5. a device that slept wakes paused, before it plays anything (the phone took the game back meanwhile)
        await B[1].click('#cgPlay'); await B[1].wait_for_function(READY + " && !TAB.held", timeout=120000)
        await A[1].wait_for_selector('#cgPlay', timeout=20000)
        await B[1].evaluate("(() => { TAB.held = false; })()")
        # as if it slept through it (19.12.2026: a sleeping page runs no loop; with TAB.held off and lastWall fresh between these two
        # steps the loop autosaved once, 1 of 8 runs, and the tablet lost its exact receipt; the receipt is what the next check needs)
        await A[1].evaluate("(() => { document.getElementById('cloudGate').remove(); TAB.held = false; CLOUD.beatAt = 0; lastSave = Date.now(); })()")
        w = await A[1].evaluate("(async () => { const t0 = S.t; lastWall = Date.now() - 60000; tick(); const waiting = TAB.wait; await new Promise(r => setTimeout(r, 2500)); return {waiting, held:TAB.held, same:S.t === t0}; })()")
        check(w['waiting'] and w['held'] and w['same'], 'a tablet that slept asks the account before it plays, and stays paused while the phone has the game open', w)
        # the phone's screen goes off (it is silent): the tablet opened again takes the game back by itself, no card, the time played on
        previous = DB['row']['rev']
        await B[1].wait_for_function("!CLOUD.saving")
        await B[1].evaluate("async()=>{S.cash=222333; await cloudSaveSoon(false,true)}")
        check(DB['row']['rev']>previous and DB['row']['summary']['cash']==222333 and
              await A[1].evaluate("cloudCurrent() && TAB.rv<"+str(DB['row']['rev'])),
              'phone advances after the tablet’s exact receipt, before going silent')
        await B[0].close(); DB['row']['active_at'] -= 120
        await A[1].evaluate("(() => { window.__beforeTake = 1; document.getElementById('cloudGate').remove(); TAB.held = false; lastWall = Date.now() - 60000; tick(); })()")
        # (the phone saved after it took the game, so the tablet takes that save, and cloudTake loads it with a reload of the page: the
        # wait has to live through the reload and the new start, which takes over 30 s under SwiftShader; Ø2 05.11.2026)
        s = {}
        for _ in range(240):
            try:
                s = await A[1].evaluate("({held:typeof TAB !== 'undefined' && TAB.held, wait:typeof TAB !== 'undefined' && TAB.wait, gate:!!document.getElementById('cloudGate'), ready:typeof SIMREADY !== 'undefined' && !!SIMREADY, pick:!!document.querySelector('#cgHere'), reloaded:!window.__beforeTake})")
                if s['pick'] or (s['ready'] and not s['held'] and not s['wait'] and not s['gate']): break
            except Exception: s = {'loading': True}
            await asyncio.sleep(0.5)
        check(s.get('ready') and not s.get('held') and not s.get('gate') and DB['row']['active_name'] == 'Android-nettbrett'
              and s.get('reloaded') and await A[1].evaluate('S.cash===222333'), 'with the phone silent (screen off), the tablet takes the game back by itself, without a card', {'s': s, 'active': DB['row']['active_name']})
        # 6. two games that really went apart: both shown with what they are; «Spillet på denne enheten» writes over, the other kept
        await A[1].evaluate("(() => { const g = document.getElementById('cloudGate'); if (g) g.remove(); TAB.held = false; })()")
        await A[1].evaluate("(() => { cloudConflict({rev:99, device:'x', device_name:'iPhone', updated_at:new Date().toISOString(), summary:{t:70000, day:49, cash:333333, boat:'Havbris', type:'sjark', fleet:1}}, true); })()")
        await A[1].wait_for_selector('#cloudGate .handoff #cgHere', timeout=15000)
        h = await A[1].evaluate("document.getElementById('cloudGate').innerText")
        check('Hvilket spill vil du fortsette med?' in h and 'Spillet fra iPhone' in h and '333 333' in h.replace(' ', ' ') and 'Spillet på denne enheten' in h and 'Tidligere lagringer' in h,
              'when two games went apart, the choice shows both, each with what it is, and says the other is kept', h)
        await shots(A[1], 'choice', '#cloudGate .handoff')
        n0 = len(DB['hist'])
        await A[1].click('#cgHere')
        # (steg 197: the one behind is asked once more)
        try: await A[1].click('#cgSure', timeout=3000)
        except Exception: pass
        for _ in range(60):
            if len(DB['hist']) > n0: break
            await A[1].wait_for_timeout(250)
        check(len(DB['hist']) > n0 and DB['row']['device_name'] == 'Android-nettbrett', '«Spillet på denne enheten» writes over, and the other game is kept in the history', {'hist': len(DB['hist']), 'row': DB['row']['device_name']})
        # 7. a device that lost the game and is loaded again takes the account's game, never its own old one over it (tilbakemelding 376,
        # 23.11.2026: a PC left open since the day before, the phone played all day, and the PC loaded again wrote its day-old game
        # over the account: every save on the page that was passed, the one as it is hidden or closed too, sets the time of the game
        # here to now, so the start read it as «played here since» and the last one by the clock went on)
        for _ in range(80):
            if DB['row']['device_name'] == 'Android-nettbrett' and await A[1].evaluate("!CLOUD.saving && !CLOUD.forceNext"): break
            await A[1].wait_for_timeout(250)
        C = await device(br, IOS); await C[1].goto(GAME); await C[1].wait_for_function(READY, timeout=180000)
        await C[1].evaluate("(async () => { S.cash = 777777; save(); CLOUD.headT = 0; await cloudSaveSoon(false, true); })()")
        await A[1].wait_for_selector('#cgPlay', timeout=30000)
        phone = dict(DB['row'])
        c0 = {'dev': DB['row']['device_name'], 'cash': (DB['row'].get('summary') or {}).get('cash'), 'hist': len(DB['hist'])}
        await C[0].close(); DB['row']['active_at'] -= 120
        # hours go by on the tablet with the card up; the page is hidden and then loaded again (what visibilitychange does: save())
        await A[1].evaluate("(() => { const k = syncKey(), o = JSON.parse(localStorage.getItem(k)); o.at -= 6 * 3600e3; localStorage.setItem(k, JSON.stringify(o)); save(); })()")
        await A[1].reload()
        await A[1].wait_for_function(READY, timeout=180000)
        await A[1].wait_for_timeout(1500)
        a7 = await A[1].evaluate("(async () => { CLOUD.headT = 0; save(); await cloudSaveSoon(false, true); return {cash:S.cash, held:TAB.held}; })()")
        check(c0['dev'] == 'iPhone' and c0['cash'] == 777777 and a7['cash'] == 777777 and len(DB['hist']) == c0['hist'] and (DB['row'].get('summary') or {}).get('cash') == 777777,
              'a tablet that lost the game to the phone and is loaded again hours later goes on with the phone\'s game, and writes nothing over it', {'c0': c0, 'a7': a7, 'hist': len(DB['hist']), 'row': DB['row'].get('summary'), 'rowdev': DB['row']['device_name']})
        await backup_choice(A[1], phone)
        check(not A[2] and not B[2] and not C[2], 'no page errors', (A[2] + B[2] + C[2])[:3])
        await A[0].close()
        await confirmed_takeover(br)
        await expired_takeover(br)
        await banned_takeover(br)
        await banned_full(br)
        await banned_recheck(br)
        await wake_streak(br)
        await recheck_claim_fail(br)
        await verified_switch(br)
        await receipts(br)
        await rejected_start(br)
        await skipped_transfer(br)
        await serialization_failure(br)
        await recovery_options(br)
        await guest_resume(br)
        await upgrade_recovery(br)
        await late_retry(br)
        await delayed_handoff(br)
        await br.close()
    print('FEIL: ' + ', '.join(bad) if bad else 'alt OK')
    if bad: raise SystemExit(1)
asyncio.run(main())
