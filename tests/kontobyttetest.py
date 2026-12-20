"""Another account at the sign-in (tilbakemelding #1607, ui/10f-cloud.js cloudGate). The sign-in ran out on an iPhone, and the player
signed in again another way (Apple's «Hide My Email», Google instead of the e-mail): WorkOS made a new, empty account. The account had
no game, so the game on the device went up to it without a word, and the player played on with the same boat and money, but without
the friends, the fiskarlag and the user name, which belong to the account the game was last with. Now the player is told before
anything goes to the new account, and picks:
  1. the device's game was last with another account (its record on the device, dsb_sync_<id>) and the new account has no game: the
     gate says so, with «Logg inn med den andre kontoen» and «Bruk denne kontoen», and nothing is saved to the new account
  2. «Logg inn med den andre kontoen» signs out of WorkOS without clearing the device (the game here is the other account's) and
     sends nothing to the new account
  3. «Bruk denne kontoen» goes on, and the game reaches the new account as before
  4. a device with no other account (a new player's first sign-in, the account's own record) is not asked
KYST_LITE=1 python3 tests/kontobyttetest.py. Prints OK or FEIL lines."""
import asyncio, json, sys
from _env import GAME, boot
from playwright.async_api import async_playwright

CFG = {'hosts': ['127.0.0.1', 'localhost'], 'supabaseUrl': 'https://sb.test', 'supabaseAnon': 'anon_test', 'workosClientId': 'client_test'}
STUB = """window.DSB_CLOUD = %s;
window.__AK = {uid:'%s', outs:0, outArgs:null};
window.DSB_AUTHKIT = {createClient: async () => ({
  getUser: () => ({id:__AK.uid, email:'k@test.no'}), getAccessToken: async () => 'tok_' + __AK.uid,
  signIn: () => {}, signUp: () => {}, signOut: (o) => { __AK.outs++; __AK.outArgs = o || null; }})};"""
FAIL = []
def check(ok, what, info=None):
    print(('OK ' if ok else 'FEIL ') + what + ('' if info is None else ' ' + json.dumps(info, ensure_ascii=False, default=str)[:600]))
    if not ok: FAIL.append(what)

def server(db, calls):
    async def handle(route):
        req = route.request; fn = req.url.split('?')[0].rsplit('/', 1)[-1]
        try: b = json.loads(req.post_data or '{}')
        except Exception: b = {}
        calls.append(fn)
        r = ''
        if fn == 'tm_hello': r = {'consent': False, 'owned': []}
        elif fn == 'save_get': r = db.get('row')
        elif fn == 'save_claim': r = {'ok': bool(db.get('row')), 'rev': db['row']['rev'] if db.get('row') else None, 'now': '2026-12-20T10:00:00+00:00', 'prev_dev': None, 'prev_age': 0}
        elif fn in ('save_put4', 'save_put3'):
            db['row'] = {'data': b.get('data'), 'saved_at': b.get('saved_at'), 'rev': 1, 'summary': b.get('summary')}
            r = {'ok': True, 'rev': 1, 'saved_at': b.get('saved_at'), 'updated_at': '2026-12-20T10:00:00+00:00'}
        await route.fulfill(status=200, content_type='application/json', body=r if isinstance(r, str) else json.dumps(r))
    return handle

GATE = "() => { const g = document.getElementById('cloudGate'); return g ? {text:g.innerText, btns:[...g.querySelectorAll('button')].map(b => b.id)} : null; }"
SAVE = "async () => { for (let i = 0; i < 100 && !CLOUD.ready; i++) await new Promise(r => setTimeout(r, 100)); S.cash = 777000; save(); CLOUD.headT = 0; await cloudSaveSoon(false, true); return CLOUD.ready; }"

async def page(br, uid, pre, db, calls):
    ctx = await br.new_context(viewport={'width': 1100, 'height': 800}); pg = await ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    await pg.add_init_script(STUB % (json.dumps(CFG), uid) + pre)
    await pg.route('https://sb.test/**', server(db, calls))
    return ctx, pg, errs

async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        # the game played with the old account: its game and its record on the device
        dbA, cA = {}, []
        ctx, pg, errs0 = await page(br, 'user_gammel', '', dbA, cA)
        await boot(pg)
        await pg.evaluate("() => { S.t = Math.max(S.t || 0, 900) + 60; S.boatName = S.boatName || 'Havbris'; S.cash = 555000; }")
        await pg.evaluate(SAVE)
        raw = await pg.evaluate('saveRaw()'); rec = await pg.evaluate("localStorage.getItem('dsb_sync_user_gammel')")
        check(bool(raw) and bool(rec), '0. the old account has the game and its record on the device', {'rec': rec})
        await ctx.close()
        # the device after the sign-in ran out: the game and the old account's record kept, the sign-in gone
        pre = ("if (!sessionStorage.getItem('__pre')){ sessionStorage.setItem('__pre','1'); localStorage.setItem('kystfiske_v2', %s); localStorage.setItem('dsb_signed','1');"
               " localStorage.setItem('dsb_sync_user_gammel', %s); }") % (json.dumps(raw), json.dumps(rec))
        # 1–2: a new account; the player picks the other one
        dbB, cB = {}, []
        ctx, pg, errs = await page(br, 'user_ny', pre, dbB, cB)
        await pg.goto(GAME)
        try: await pg.wait_for_function("() => !!document.getElementById('cgOther') || (typeof SIMREADY !== 'undefined' && SIMREADY && !document.getElementById('cloudGate'))", timeout=120000)
        except Exception as e: print('vent:', str(e)[:200])
        g1 = await pg.evaluate(GATE)
        await pg.wait_for_timeout(1500)
        put1 = [c for c in cB if c.startswith('save_put')]
        check(bool(g1) and 'cgOther' in g1['btns'] and 'cgKeep' in g1['btns'] and 'annen konto' in g1['text'], '1. the new account without a game: the player is told the game here is another account’s', {'g1': g1})
        check(not put1 and dbB.get('row') is None, '1. nothing is saved to the new account meanwhile', {'calls': put1})
        if g1 and 'cgOther' in g1['btns']:
            await pg.click('#cgOther'); await pg.wait_for_timeout(800)
            st = await pg.evaluate("() => ({outs:__AK.outs, raw:saveRaw() === %s, rec:!!localStorage.getItem('dsb_sync_user_gammel')})" % json.dumps(raw))
            put2 = [c for c in cB if c.startswith('save_put')]
            check(st['outs'] == 1 and st['raw'] and st['rec'] and not put2, '2. «Logg inn med den andre kontoen» signs out without clearing the device, and nothing goes to the new account', {'st': st, 'calls': put2})
        await ctx.close()
        # 3: the player keeps the new account
        dbC, cC = {}, []
        ctx, pg, errs3 = await page(br, 'user_ny', pre, dbC, cC)
        await pg.goto(GAME)
        try:
            await pg.wait_for_selector('#cgKeep', timeout=120000); await pg.click('#cgKeep')
            await pg.wait_for_function("typeof SIMREADY !== 'undefined' && SIMREADY && !document.getElementById('cloudGate')", timeout=120000)
            await pg.evaluate(SAVE)
        except Exception as e: print('vent:', str(e)[:200])
        sm = (dbC.get('row') or {}).get('summary') or {}
        check(sm.get('cash') == 777000, '3. «Bruk denne kontoen»: the game goes on and reaches the new account', {'summary': sm})
        await ctx.close()
        # 4: a device with only the account's own record (or none) is not asked
        dbD, cD = {}, []
        pre4 = pre.replace('dsb_sync_user_gammel', 'dsb_sync_user_ny')
        ctx, pg, errs4 = await page(br, 'user_ny', pre4, dbD, cD)
        await pg.goto(GAME)
        try: await pg.wait_for_function("() => !!document.getElementById('cgOther') || (typeof SIMREADY !== 'undefined' && SIMREADY && !document.getElementById('cloudGate'))", timeout=120000)
        except Exception as e: print('vent:', str(e)[:200])
        g4 = await pg.evaluate(GATE)
        check(not (g4 and 'cgOther' in g4['btns']), '4. no other account on the device: not asked', {'g4': g4})
        await ctx.close()
        allerr = errs0 + errs + errs3 + errs4
        check(not allerr, 'no page errors', allerr[:3])
        print('sidefeil:', allerr[:3])
        await br.close()
    print('KONTOBYTTE', 'OK' if not FAIL else 'FEIL ' + str(len(FAIL)))

asyncio.run(main())
