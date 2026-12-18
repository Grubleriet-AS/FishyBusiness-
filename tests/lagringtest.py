"""Steg 197 (issue #379): the save between devices fails loudly and never writes over the account in silence (ui/10f-cloud.js,
supabase/migrations/20261206120000_lagring_side.sql). Two devices on one account against a stand-in for the database, as synctest:

1. the iPhone plays and saves;
2. an unreadable account stops startup, preserves the local save and offers retry and feedback. In an existing session
   a failed account check shows a persistent banner and blocks uploads;
3. the account answers again: the PC was never in step with it, so its new game goes to save_side as 'local' and the account's game
   is loaded; the account is not written;
4. a device without its record of the account (cloudConflict with no sync key) takes the account's game the same way, no dialog;
5. a real conflict: both versions shown, the one further along marked; choosing the one behind asks once more; chosen, the account's
   is kept first (save_keep_cloud) and the game here written over it;
6. «Logg ut» saves first, then clears the game, the sync record and the guest keys from the device (the device id and «signed in
   before» stay), and the next start is the sign-in, not a guest with the old game;
7. «Logg ut» when the save does not reach the account: a card says so, and only «Logg ut likevel» clears;
8. a save put back by support (a row 'tilbake' with why 'admin') is loaded and said in the game's own words;
9. what /kontroll found: the recheck from a hidden page takes nothing; neither version is marked when one summary is missing; «Logg ut»
   waits while a choice is open; a fault in the code is not called «no network»; the sign-in card without a network cannot be played past.

The cards are seen in both formats. Prints OK or FEIL."""
from _env import GAME3D_MIN, OUT, boot
import asyncio, json, os, time
from datetime import datetime, timezone
from playwright.async_api import async_playwright

IOS = 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_4 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.4 Mobile/15E148 Safari/604.1'
WIN = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36'
CFG = {'hosts': ['127.0.0.1', 'localhost'], 'supabaseUrl': 'https://sb.test', 'supabaseAnon': 'anon_test', 'workosClientId': 'client_test'}
STUB = """window.DSB_CLOUD = %s;
window.DSB_AUTHKIT = {createClient: async () => ({getUser: () => localStorage.getItem('test_nouser') ? null : {id:'user_lagr', email:'lagr@test.no'},
  getAccessToken: async () => 'tok_lagr', signIn: () => {}, signUp: () => {},
  signOut: () => { localStorage.setItem('test_outs', String(+(localStorage.getItem('test_outs') || 0) + 1)); }})};
if (localStorage.getItem('test_offline')) Object.defineProperty(Navigator.prototype, 'onLine', {configurable:true, get:() => false});""" % json.dumps(CFG)
READY = "typeof SIMREADY !== 'undefined' && SIMREADY && !document.getElementById('cloudGate')"
bad = []
def check(c, msg, d=None):
    print(('OK   ' if c else 'FEIL ') + msg, '' if c else json.dumps(d, ensure_ascii=False, default=str)[:500])
    if not c: bad.append(msg)

DB = {'row': None, 'hist': [], 'side': [], 'kept': 0, 'calls': [], 'fail': set(), 'slow': set(), 'fixes': [], 'done': [], 'guest': 0}
iso = lambda t=None: datetime.fromtimestamp(t or time.time(), timezone.utc).isoformat()
HEAD = ('rev', 'saved_at', 'game_t', 'summary', 'device', 'device_name', 'updated_at', 'active_dev', 'active_name', 'active_since')
def head(): return dict({k: DB['row'][k] for k in HEAD}, now=iso(), active_age=(time.time() - DB['row']['active_at']) if DB['row'].get('active_at') else None) if DB['row'] else None
def put4(b):
    cur = DB['row']; other = bool(cur and cur.get('active_dev') and cur['active_dev'] != b['device'])
    if cur and not b.get('force') and (cur['rev'] != b.get('base_rev') or (other and not b.get('handoff'))):
        return {'ok': False, 'moved': cur['device'] != b['device'], 'taken': other, 'cloud': {k: cur[k] for k in HEAD}}
    if cur and b.get('force'): DB['hist'].append(dict(cur))
    rev = (cur['rev'] if cur else 0) + 1
    DB['row'] = {'data': b['data'], 'saved_at': b['saved_at'], 'game_t': b['game_t'], 'summary': b['summary'], 'rev': rev, 'device': b['device'],
                 'device_name': b['device_name'], 'updated_at': iso(), 'active_dev': b['device'], 'active_name': b['device_name'], 'active_at': time.time(),
                 'active_since': cur['active_since'] if cur and cur.get('active_dev') == b['device'] else iso()}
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
    if cur.get('active_dev') == b['device']: cur['active_at'] = time.time()
    return head()

async def device(br, ua, who):
    ctx = await br.new_context(user_agent=ua, viewport={'width': 1280, 'height': 800}); pg = await ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    await pg.add_init_script(STUB)
    async def handle(route):
        req = route.request; url = req.url; fn = url.rsplit('/', 1)[-1].split('?')[0]
        if '/auth/v1/' in url: DB['guest'] += 1; return await route.fulfill(status=404, content_type='application/json', body='{}')
        try: b = json.loads(req.post_data or '{}')
        except Exception: b = {}
        DB['calls'].append((who, fn, b.get('force'), (b.get('summary') or {}).get('cash') if isinstance(b.get('summary'), dict) else None))
        if fn in DB['fail']: return await route.fulfill(status=500, content_type='application/json', body='{}')
        if fn in DB['slow']: await asyncio.sleep(3)
        if fn == 'tm_hello': r = {'consent': False, 'owned': []}
        elif fn == 'save_get': r = DB['row'] and {k: v for k, v in DB['row'].items() if k != 'active_at'}
        elif fn == 'save_head': r = head()
        elif fn in ('save_put4', 'save_put3'): r = put4(b)
        elif fn == 'save_claim': r = claim(b)
        elif fn == 'save_beat': r = beat(b)
        elif fn == 'save_side_put': DB['side'].append(b); r = {'ok': True, 'id': len(DB['side'])}
        elif fn == 'save_keep_cloud': DB['kept'] += 1; DB['hist'].append(dict(DB['row'], kind='conflict')); r = {'ok': True}
        elif fn == 'save_list2': r = []
        elif fn == 'fix_pending': r = [f for f in DB['fixes'] if f['id'] not in DB['done']]
        elif fn == 'fix_done': DB['done'].append(b.get('fid')); r = ''
        else: r = ''
        await route.fulfill(status=200, content_type='application/json', body=r if isinstance(r, str) else json.dumps(r))
    await pg.route('https://sb.test/**', handle)
    return ctx, pg, errs

async def ev(pg, js):
    try: return await pg.evaluate(js)
    except Exception as e: return {'err': str(e)[:200]}

async def until(pg, js, ms=120000):
    try: await pg.wait_for_function(js, timeout=ms, polling=200); return True
    except Exception: return False

async def shots(pg, name, sel):
    for nm, w, hh in (('liggende', 1280, 800), ('staaende', 800, 1280)):
        await pg.set_viewport_size({'width': w, 'height': hh}); await pg.wait_for_timeout(400)
        await pg.screenshot(path=os.path.join(OUT, 'lagring_' + name + '_' + nm + '.png'))
        try: box = await pg.evaluate("s => { const e = document.querySelector(s); if (!e) return null; const r = e.getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom, innerWidth, innerHeight]; }", sel)
        except Exception as e: box = str(e)[:120]
        check(isinstance(box, list) and box[0] >= 0 and box[1] >= 0 and box[2] <= box[4] + 1 and box[3] <= box[5] + 1, 'the ' + name + ' card is inside the screen (' + nm + ')', box)
    await pg.set_viewport_size({'width': 1280, 'height': 800})

def sent(who, fns): return [c for c in DB['calls'] if c[0] == who and c[1] in fns]

async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--disable-gpu-compositing'])
        # 1. the iPhone plays and saves
        B = await device(br, IOS, 'B'); await boot(B[1], GAME3D_MIN); await until(B[1], READY)
        r = await ev(B[1], "(async () => { S.intro = true; S.tut = 0; S.t = Math.max(S.t || 0, 900); S.boatName = 'Telefonbåten'; S.cash = 424242; save(); CLOUD.headT = 0; await cloudSaveSoon(false, true); return TAB.rv; })()")
        check(r == 1 and DB['row'] and DB['row']['device_name'] == 'iPhone', 'the iPhone saves its game to the account', r)
        seed = await B[1].evaluate("()=>{const o=JSON.parse(saveRaw()); o.lastReal-=600000; o.cash=1234; o.boatName='Ny båt'; o.t=60; return JSON.stringify(o)}")
        await B[0].close(); DB['row']['active_at'] -= 300
        # 2. the PC starts while the account cannot be read
        DB['fail'] = {'save_get'}
        A = await device(br, WIN, 'A')
        await A[1].add_init_script("if(!sessionStorage.seeded){sessionStorage.seeded='1';localStorage.setItem('kystfiske_v2',"+json.dumps(seed)+");}")
        await A[1].goto(GAME3D_MIN)
        card = await until(A[1], "!!document.getElementById('cgRetry')", 150000)
        txt = await ev(A[1], "(document.getElementById('cloudGate') || {}).innerText || ''")
        check(card and 'Får ikke kontakt med kontoen' in str(txt) and all(x in str(txt) for x in ('Prøv igjen', 'Send tilbakemelding'))
              and 'Spill uten nett' not in str(txt) and await ev(A[1], """!document.getElementById('cgOffline') &&
              !!document.querySelector('a#cgFb[href="kontakt.html"]') && !CLOUD.ready && !CLOUD.unsure && !SIMREADY""") is True
              and not sent('A', ('save_put4','save_put3')) and await ev(A[1],"saveRaw()") == seed,
              'a failed account read blocks offline startup and preserves the existing game, with retry and feedback', txt)
        if card: await shots(A[1], 'oppstart', '#cloudGate .cg-card')
        DB['fail'] = set(); s0 = len(DB['side']); rev0 = DB['row']['rev']
        await A[1].click('#cgRetry')
        loaded = await until(A[1], READY+" && S.cash===424242",150000)
        check(loaded and len(DB['side'])==s0+1 and DB['side'][-1]['summary']['cash']==1234 and DB['row']['rev']==rev0,
              'retry after the server returns preserves the local save and opens the account game')
        await ev(A[1], """()=>{sessionStorage.removeItem('dsb_pulled');localStorage.removeItem(syncKey());cloudUnsureNow(new Error('save_get 503'),'conflict')}""")
        n0 = len(sent('A', ('save_put4', 'save_put3', 'save_head')))
        a2 = await ev(A[1], """(async () => { S.intro = true; S.tut = 0; S.t = Math.max(S.t || 0, 60); S.boatName = 'Ny båt'; S.cash = 1234; save(); CLOUD.headT = 0;
          await cloudSaveSoon(false, true); await new Promise(r => setTimeout(r, 1500));
          const b = document.getElementById('syncBanner'); return {banner:!!b && b.getBoundingClientRect().height > 0, text:b ? b.innerText : ''}; })()""")
        n1 = len(sent('A', ('save_put4', 'save_put3', 'save_head')))
        check(isinstance(a2, dict) and a2.get('banner') and 'kontoen' in a2.get('text', '') and n1 == n0, 'loss of account contact during play: a banner says the game is not saved to the account, and nothing is sent', {'a2': a2, 'sent': n1 - n0})
        if isinstance(a2, dict) and a2.get('banner'):
            await ev(A[1], "document.getElementById('sbFold').click()")
            f = await ev(A[1], "(() => { const b = document.getElementById('syncBanner'); return {fold:b.classList.contains('fold'), h:b.getBoundingClientRect().height}; })()")
            check(f.get('fold') and f.get('h', 0) > 0, 'the banner folds, but stays in sight', f)
            await shots(A[1], 'banner', '#syncBanner')
        # 3. the account answers again: the PC was never in step, so its game is kept as 'local' and the account's is loaded
        DB['fail'] = set(); s0 = len(DB['side']); rev0 = DB['row']['rev']
        await ev(A[1], "(() => { window.__beforeTake = 1; cloudRecheck(); })()")
        ok3 = await until(A[1], READY + " && !window.__beforeTake && S.cash === 424242", 150000)
        side = DB['side'][s0:] if len(DB['side']) > s0 else [{}]
        check(ok3 and side[0].get('kind') == 'local' and (side[0].get('summary') or {}).get('cash') == 1234 and DB['row']['rev'] == rev0 and DB['row']['summary']['cash'] == 424242,
              'back in touch: the never-in-step game goes to save_side as local, the account\'s game is loaded, and the account is not written', {'ok3': ok3, 'side': [{k: v for k, v in x.items() if k != 'data'} for x in side], 'row': DB['row']['summary']})
        # 4. a device without its record of the account takes the account's game in cloudConflict too, with no dialog
        s0 = len(DB['side'])
        await ev(A[1], "(() => { localStorage.removeItem(syncKey()); S.cash = 555; save(); window.__beforeTake = 1; cloudConflict(" + json.dumps(head()) + ", true); })()")
        dialog = await until(A[1], "!!document.getElementById('cgHere')", 4000)
        ok4 = await until(A[1], READY + " && !window.__beforeTake && S.cash === 424242", 150000)
        check(not dialog and ok4 and len(DB['side']) > s0 and DB['side'][-1].get('kind') == 'local', 'a device that was never in step takes the account\'s game without a dialog, and its own is kept', {'dialog': dialog, 'ok4': ok4, 'side': len(DB['side']) - s0})
        # 4b. (/kontroll before the release, 08.12.2026) a device without its record whose own first save reached the account, but whose
        # answer never came (a time-out on the phone): the account's save is this device's own, so the newer game here goes on, as before
        # steg 197; no «Henter spillet ditt», nothing to save_side
        row0, s1 = dict(DB['row']), len(DB['side'])
        dev = await ev(A[1], "deviceId()")
        DB['row'].update(device=dev, saved_at='2000-01-01T00:00:00Z', updated_at='2000-01-01T00:00:00Z')
        await ev(A[1], "(() => { localStorage.removeItem(syncKey()); S.cash = 777; save(); cloudConflict(" + json.dumps(head()) + "); })()")
        fetched = await until(A[1], "!!document.getElementById('cloudGate') && /Henter spillet/.test(document.getElementById('cloudGate').innerText)", 4000)
        await asyncio.sleep(3)
        kept4b = await ev(A[1], "S.cash")
        check(not fetched and kept4b == 777 and len(DB['side']) == s1, 'a device whose own first save lost its answer keeps its newer game (no fetch, nothing to save_side)', {'fetched': fetched, 'cash': kept4b, 'side': len(DB['side']) - s1})
        DB['row'] = row0
        # 4c. a guest has no copy kept on the server (save_side_put and save_keep_cloud say «not signed in» to a guest): nothing is sent,
        # so no error goes to the error list
        n4c = len(sent('A', ('save_side_put', 'save_keep_cloud')))
        await ev(A[1], "(async () => { const g = CLOUD.guest; CLOUD.guest = true; try { await cloudSide(localStorage.getItem(KEY), 'local'); await cloudKeepCloud(); } finally { CLOUD.guest = g; } })()")
        check(len(sent('A', ('save_side_put', 'save_keep_cloud'))) == n4c, 'a guest sends no copy to the server (save_side_put, save_keep_cloud)', {'sent': len(sent('A', ('save_side_put', 'save_keep_cloud'))) - n4c})
        # 5. a real conflict: guided, the one further along marked, the one behind asked once more; the account's kept before it is written over
        await ev(A[1], "(() => { S.cash = 5000; save(); })()")
        DB['row'].update(rev=DB['row']['rev'] + 1, device='devB', device_name='iPhone', updated_at=iso(), summary=dict(DB['row']['summary'], cash=999999))
        k0 = DB['kept']
        await ev(A[1], "(() => { cloudConflict(" + json.dumps(head()) + ", true); })()")   # (not awaited: it waits for the choice)
        shown = await until(A[1], "!!document.getElementById('cgHere')", 15000)
        g = await ev(A[1], "(() => ({best:!!document.querySelector('#cgCloud .pick-best'), hereBest:!!document.querySelector('#cgHere .pick-best'), text:document.getElementById('cloudGate').innerText}))()")
        check(shown and g.get('best') and not g.get('hereBest') and 'Tidligere lagringer' in g.get('text', '') and '30 dager' in g.get('text', ''),
              'a real conflict shows both, marks the one further along, and says the other is kept 30 days', g)
        if shown:
            await shots(A[1], 'valg', '#cloudGate .cg-card')
            await A[1].click('#cgHere')
            sure = await until(A[1], "!!document.getElementById('cgSure')", 5000)
            check(sure, 'choosing the version behind asks once more')
            if sure:
                await shots(A[1], 'sikker', '#cloudGate .cg-card')
                await A[1].click('#cgSure')
            await until(A[1], "!document.getElementById('cloudGate')", 15000)
            for _ in range(60):
                if DB['row'].get('device_name') == 'PC': break
                await A[1].wait_for_timeout(250)
        check(DB['kept'] == k0 + 1 and DB['row'].get('device_name') == 'PC' and DB['row']['summary'].get('cash') == 5000, 'chosen, the account\'s version is kept first and the game here written over it', {'kept': DB['kept'] - k0, 'row': DB['row'].get('device_name'), 'cash': DB['row']['summary'].get('cash')})
        # 6. «Logg ut»: saves first, clears the device, and the next start is the sign-in
        await ev(A[1], "(() => { S.cash = 6000; save(); })()")
        await ev(A[1], "cloudAct('cloudOut')")
        await until(A[1], "localStorage.getItem('test_outs') === '1'", 20000)
        o = await ev(A[1], """(() => ({game:!!localStorage.getItem('kystfiske_v2'), prev:!!localStorage.getItem('kystfiske_v2_prev'), sync:Object.keys(localStorage).filter(k => k.startsWith('dsb_sync_')).length,
          signed:!!localStorage.getItem('dsb_signed'), dev:!!localStorage.getItem('dsb_device'), outs:localStorage.getItem('test_outs')}))()""")
        check(DB['row']['summary'].get('cash') == 6000 and isinstance(o, dict) and o.get('outs') == '1' and not o.get('game') and not o.get('prev') and o.get('sync') == 0 and o.get('signed') and o.get('dev'),
              '«Logg ut» saves to the account first, then clears the game and the sync record (the device id and «signed in before» stay)', {'o': o, 'cash': DB['row']['summary'].get('cash')})
        g0 = DB['guest']
        await ev(A[1], "localStorage.setItem('test_nouser', '1')"); await A[1].reload()
        gate = await until(A[1], "!!document.getElementById('cgUp')", 120000)
        check(gate and DB['guest'] == g0, 'the start after «Logg ut» is the sign-in, not a guest with the old game', {'gate': gate, 'guest': DB['guest'] - g0})
        # 7. «Logg ut» when the save does not reach the account
        await ev(A[1], "localStorage.removeItem('test_nouser')"); await A[1].reload()
        await until(A[1], READY, 150000)
        await ev(A[1], "(() => { S.cash = 7000; save(); })()")
        DB['fail'] = {'save_put4'}
        await ev(A[1], "cloudAct('cloudOut')")
        warned = await until(A[1], "!!document.getElementById('cgOutAnyway')", 30000)
        w = await ev(A[1], "({game:!!localStorage.getItem('kystfiske_v2'), outs:localStorage.getItem('test_outs'), text:(document.getElementById('cloudGate') || {}).innerText || ''})")
        check(warned and w.get('game') and w.get('outs') == '1' and 'ikke lagret på kontoen' in w.get('text', ''), '«Logg ut» when the save does not reach the account says so, and clears nothing yet', w)
        if warned:
            await shots(A[1], 'loggut', '#cloudGate .cg-card')
            await A[1].click('#cgOutAnyway')
            await until(A[1], "localStorage.getItem('test_outs') === '2'", 15000)
            w2 = await ev(A[1], "({game:!!localStorage.getItem('kystfiske_v2'), outs:localStorage.getItem('test_outs')})")
            check(not w2.get('game') and w2.get('outs') == '2', '«Logg ut likevel» clears and signs out', w2)
        # 8. a save put back by support is loaded and said so
        DB['fail'] = set(); await A[1].reload(); await until(A[1], READY, 150000)
        DB['fixes'] = [{'id': 9, 'kind': 'tilbake', 'data': {'why': 'admin'}, 'note': None}]
        await ev(A[1], "(() => { fixBackNow(); })()")
        said = await until(A[1], "/[Ss]upport/.test(document.body.innerText)", 150000)
        check(said and 9 in DB['done'], 'a save put back by support is loaded and the game says so', {'said': said, 'done': DB['done']})
        # 9. what /kontroll found
        await until(A[1], READY, 150000)
        c0 = len(sent('A', ('save_claim',)))
        h9 = await ev(A[1], """(async () => { CLOUD.ready = false; CLOUD.unsure = {why:'tid', at:Date.now()}; Object.defineProperty(document, 'hidden', {configurable:true, get:() => true});
          await cloudRecheck(); delete document.hidden; const r = {ready:CLOUD.ready}; CLOUD.ready = true; CLOUD.unsure = null; syncBanner(); return r; })()""")
        check(isinstance(h9, dict) and not h9.get('ready') and len(sent('A', ('save_claim',))) == c0, 'the recheck from a hidden page takes nothing from the device in use', {'h9': h9, 'claims': len(sent('A', ('save_claim',))) - c0})
        # 9b. the recheck takes the game from a device heard just now: as at the start, it waits for that device's last state before it
        # reads the account (red with cloudClaim(false): save_get went before the iPhone's last save, and nothing said «Henter spillet»)
        await until(A[1], READY + " && !TAB.held", 30000)
        DB['row'].update(active_dev='devB', active_name='iPhone', active_at=time.time()); i0 = len(DB['calls'])
        await ev(A[1], "(() => { CLOUD.ready = false; CLOUD.unsure = {why:'tid', at:Date.now()}; CLOUD.forceNext = true; window.__rc = 0; cloudRecheck().then(() => { window.__rc = 1; }); })()")
        await asyncio.sleep(2)
        gate9 = await ev(A[1], "(document.getElementById('cloudGate') || {}).innerText || ''")
        if 'Henter spillet fra' in str(gate9): await shots(A[1], 'henter', '#cloudGate .cg-card')
        ib = len(DB['calls']); DB['row'].update(rev=DB['row']['rev'] + 1, updated_at=iso())   # (the iPhone's last state reaches the account)
        done9 = await until(A[1], "window.__rc === 1", 60000)
        a9 = [c[1] for c in DB['calls'][i0:] if c[0] == 'A']; g9 = [i for i, c in enumerate(DB['calls'][i0:], i0) if c[0] == 'A' and c[1] == 'save_get']
        left9 = await ev(A[1], "!!document.getElementById('cloudGate')")
        check(done9 and 'Henter spillet fra iPhone' in str(gate9) and g9 and g9[0] >= ib and 'save_head' in a9[:a9.index('save_get')] and not left9,
              'the recheck waits for the last state of a device heard just now, says so, and reads the account after it', {'done': done9, 'gate': str(gate9)[-80:], 'calls': a9[:8], 'getAt': g9[:1], 'bumpAt': ib, 'left': left9})
        await ev(A[1], "(() => { CLOUD.forceNext = false; CLOUD.ready = true; CLOUD.unsure = null; syncBanner(); })()")
        b9 = await ev(A[1], """(async () => { const p = cloudPick(saveSum(S), null, {dev:'iPhone', when:new Date().toISOString(), how:'asked'}); await new Promise(r => setTimeout(r, 300));
          const r = {marked:!!document.querySelector('#cloudGate .pick-best'), dev:(document.getElementById('cgHere') || {}).innerText || ''}; document.getElementById('cgHere').click(); r.pick = await p; cloudGateHide(); return r; })()""")
        check(isinstance(b9, dict) and not b9.get('marked') and b9.get('pick') == 'here' and 'PC' in b9.get('dev', ''), 'neither version is marked when one summary is missing, and the device here is named', b9)
        # (another device saved; the conflict starts, and «Logg ut» is pressed while it still asks for the corrections first)
        DB['row'].update(rev=DB['row']['rev'] + 1, device='devB', device_name='iPhone', updated_at=iso()); DB['slow'] = {'fix_pending'}
        o9 = await ev(A[1], """(async () => { const n = localStorage.getItem('test_outs'); cloudConflict(%s, true); await new Promise(r => setTimeout(r, 100)); await cloudLogout(false);
          return {same:localStorage.getItem('test_outs') === n, game:!!localStorage.getItem('kystfiske_v2'), asked:!!document.getElementById('cgOutAnyway')}; })()""" % json.dumps(head()))
        check(isinstance(o9, dict) and o9.get('same') and o9.get('game') and not o9.get('asked'), '«Logg ut» waits while a choice is on its way, and offers nothing to clear', o9)
        DB['slow'] = set(); await until(A[1], "!!document.getElementById('cgHere')", 15000)
        w9 = await ev(A[1], "({code:cloudWhy(new TypeError('x is not a function')), net:cloudWhy(new TypeError('Failed to fetch'))})")
        check(w9 == {'code': 'annet', 'net': 'nett'}, 'a fault in the code is not called «no network»; a fetch that failed is', w9)
        await ev(A[1], "(() => { save(); localStorage.setItem('test_nouser', '1'); localStorage.setItem('test_offline', '1'); })()"); await A[1].reload()
        off = await until(A[1], "!!document.getElementById('cgRetry') || !!document.getElementById('cgOffline')", 120000)
        if off: await shots(A[1], 'innlogging_utennett', '#cloudGate .cg-card')
        blocked = await ev(A[1], """!document.getElementById('cgOffline') && !!document.getElementById('cgRetry') &&
          /nett/.test(document.getElementById('cloudGate').innerText) && !!localStorage.getItem(KEY) && !SIMREADY && !CLOUD.ready""")
        check(off and blocked is True, 'offline sign-in blocks play and keeps the local game for retry', blocked)
        await ev(A[1], "(() => { localStorage.removeItem('test_nouser'); localStorage.removeItem('test_offline'); })()")
        check(not A[2] and not B[2], 'no page errors', (A[2] + B[2])[:3])
        await A[0].close(); await br.close()
    print('FEIL: ' + ', '.join(bad) if bad else 'alt OK')
    if bad: raise SystemExit(1)
asyncio.run(main())
