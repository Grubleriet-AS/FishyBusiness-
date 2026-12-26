"""A new player as a guest (ui/10f-cloud.js, supabase/migrations/20261006180000_guest.sql; Jonas 06.10.2026: no sign-in to start,
registering after the third landing) with stand-ins for WorkOS and Supabase: the game starts at once with an anonymous sign-in and
talks to the cloud with the guest's token; a card says one landing is left; after the third landing casting off waits for the letter
from Fiskeridirektoratet, which shows what is the player's and closes with «Ikke nå»; a guest cannot buy; «Registrer meg» puts the
game up, takes a one-time code and goes to WorkOS; back as an account the guest's things move over first, and a luxury luck is aboard:
the server's grant (HS1, supabase/migrations/20261110150000_reg_gift.sql; the stand-in gives it from shop_pending), given once, and the
key on the device alone gives nothing.
Prints OK or FEIL per check."""
from _env import GAME, GAME_TUT, boot, OUT
import asyncio, json, os
from playwright.async_api import async_playwright


def check(ok, what, extra=''):
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + json.dumps(extra, ensure_ascii=False, default=str)[:400]) if extra != '' else ''))


CFG = {'hosts': ['127.0.0.1', 'localhost'], 'supabaseUrl': 'https://sb.test', 'supabaseAnon': 'anon_test', 'workosClientId': 'client_test'}
STUB = """window.DSB_CLOUD = %s;
window.DSB_AUTHKIT = {createClient: async () => ({getUser: () => (window.__noUser ? null : {id:'user_test', email:'ny@test.no'}), getAccessToken: async () => 'tok_test',
  signIn: () => { window.__signIn = 1; }, signUp: () => { window.__signUp = 1; }, signOut: () => {}})};""" % json.dumps(CFG)


async def page(br, calls, replies, init='', delays=None):
    ctx = await br.new_context(viewport={'width': 1100, 'height': 800}); pg = await ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    await pg.add_init_script(STUB + init)
    async def handle(route):
        req = route.request; fn = req.url.split('?')[0].rsplit('/', 1)[-1]
        try: body = json.loads(req.post_data or '{}')
        except Exception: body = {}
        calls.append((fn, body, req.headers.get('authorization', '')))
        if delays and fn in delays: await asyncio.sleep(delays[fn]); calls.append((fn + ':svar', {}, ''))
        if fn == 'signup': return await route.fulfill(status=200, content_type='application/json', body=json.dumps({'access_token': 'gtok', 'refresh_token': 'grt', 'expires_in': 3600, 'user': {'id': 'g-1'}}))
        r = replies.get(fn, 404 if fn in ('save_put3', 'save_head', 'save_claim') else '')
        if r == 404: return await route.fulfill(status=404, content_type='application/json', body='{"code":"PGRST202"}')
        await route.fulfill(status=200, content_type='application/json', body=r if isinstance(r, str) else json.dumps(r))
    await pg.route('https://sb.test/**', handle)
    return ctx, pg, errs


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        # 1. a new player: no gate, an anonymous sign-in, and the cloud with the guest's token
        calls = []; replies = {'tm_hello': {'consent': None, 'owned': []}, 'guest_claim': '"code_abc"', 'save_put2': {'ok': True, 'saved_at': '2026-10-06T10:00:00Z'}}
        ctx, pg, errs = await page(br, calls, replies, "window.__noUser = 1;")
        # (by a link from a video, ?fra=: the opening's funnel from the saves keeps it in the game, core/05-vessels.js fraOf, openSum)
        await boot(pg, GAME.replace('index.html#', 'index.html?fra=TT-Test_1#'))
        st = await pg.evaluate("({gate:!!document.getElementById('cloudGate'), guest:CLOUD.guest === true, id:CLOUD.user && CLOUD.user.id, on:CLOUD.on})")
        hello = [c for c in calls if c[0] == 'tm_hello']
        check(not st['gate'] and st['guest'] and st['id'] == 'g-1' and st['on'] and any(c[0] == 'signup' for c in calls) and hello and hello[0][2] == 'Bearer gtok',
              'a new player starts at once as a guest: no gate, an anonymous sign-in, and the cloud with the guest\'s token', st)
        # the opening's funnel from the saves (supabase/migrations/20261201230000_apning.sql; Jonas 01.12.2026 «Tell fra lagringene»): the new game
        # is marked and keeps the link it came by, and the summary every save carries says how far it has come; nothing else is sent for it
        op = await pg.evaluate("({op:S.op, fra:S.fra, sum:saveSum(S).op, old:saveSum(Object.assign({}, S, {op:undefined})).op === undefined})")
        check(op['op'] == 1 and op['fra'] == 'tt-test1' and (op['sum'] or {}).get('fra') == 'tt-test1' and sorted(op['sum'] or {}) == ['dn', 'f1', 'fra', 'le', 'lm', 'ln', 'lr', 'lt', 'mp', 'n3', 'ns', 'pk', 'st', 'tk'] and op['old']
              and not any(c[0] == 'tm_step' for c in calls),
              'the opening\'s funnel: a new game by a link keeps the link (lower case, safe), the save\'s summary says how far it has come, a game begun before sends nothing for it', op)
        # 2. one landing left: a card that says so, with «Senere» (after the statistics question, which comes first and is answered here)
        try: await pg.wait_for_selector('#cgNo', timeout=8000); await pg.click('#cgNo')
        except Exception: pass
        await pg.evaluate("(() => { S.tut = 0; S.landN = 1; S.regAsk = 1; guestNudge(2); })()"); await pg.wait_for_selector('#modal .ob.reg', timeout=15000)
        soft = await pg.evaluate("(() => { const t = document.querySelector('#modal .ob.reg').innerText; document.getElementById('regLater').click(); return {t, closed:document.getElementById('modal').hidden}; })()")
        check('Én landing til' in soft['t'] and 'Senere' in soft['t'] and soft['closed'], 'after the first landing a card says one landing is left on Father\'s papers, and «Senere» closes it', soft['t'][:160])
        # 3. after the second landing: casting off waits, the letter shows what is the player's (the boat still by her mark), asks for the
        # boat's name and a player name, and «Ikke nå» closes it
        d = await pg.evaluate("""(() => { const b = S.boat; S.landN = 2; S.cash = 23456; S.stats.kg = 789; CLOUD.regT = 0; const st0 = b.status, r = depart();
          const box = document.querySelector('#modal .ob.reg'), t = box ? box.innerText : ''; const wide = box ? box.querySelector('.reg-have').getBoundingClientRect().width : 0;
          return {r, st0, st:b.status, t, wide, plan:!!S.plan, unnamed:S.unnamed === true, mark:S.boatName, boat:!!document.getElementById('regBoat'), user:!!document.getElementById('regUser')}; })()""")
        await pg.click('#regLater'); closed = await pg.evaluate("document.getElementById('modal').hidden")
        check(d['r'] is False and d['st'] == d['st0'] == 'port' and 'fiskermanntallet' in d['t'] and 'levert 2 ganger' in d['t'] and d['unnamed'] and d['mark'] in d['t'] and '«' not in d['t'].split('båten din')[0][-30:]
              and not d['boat'] and not d['user'] and 'etterpå' in d['t'] and '23 456 kr' in d['t'] and '789 kg' in d['t']
              and 'denne nettleseren' in d['t'] and 'Luksushaill' in d['t'] and 'Registrer meg' in d['t'] and closed,
              'after the second landing casting off waits: the letter from Fiskeridirektoratet shows the nameless boat by her mark, the money and the fish, says it takes ten seconds and that the names come afterwards, says the game lives only in this browser, offers a luxury luck, and «Ikke nå» closes it', d['t'][:300])
        # 4. a guest cannot buy, and the account card says what a guest is
        g = await pg.evaluate("""(() => { payBuy('haill', () => { window.__given = 1; }); const t = (document.querySelector('#modal .ob.reg') || {}).innerText || ''; document.getElementById('modal').hidden = true;
          (PHONE.open('innst'), PHONE.dact('innst', 'sub', {s:'konto'}), PHONE.render()); const card = document.getElementById('phView').innerText; PHONE.show(false); return {t, given:!!window.__given, card:card.includes('Du spiller som gjest') && card.includes('Registrer meg')}; })()""")
        check('Kjøp krever registrering' in g['t'] and not g['given'] and g['card'], 'a guest cannot buy with real money (the letter asks to register instead), and Settings says the game lives in this browser until then', g)
        # 5. «Registrer meg»: the game up first, a one-time code kept on the device, then WorkOS
        await pg.evaluate("(() => { CLOUD.regT = 0; depart(); })()"); await pg.wait_for_selector('#regGo', timeout=10000)
        # one tap: no names before the sign-in (they are asked for afterwards, with a name suggested)
        await pg.evaluate("S.lastReal = Date.now(); CLOUD.lastSave = 0; document.getElementById('regGo').click()")
        await pg.wait_for_function("window.__signUp === 1", timeout=15000)
        check(await pg.evaluate("localStorage.getItem('dsb_names')") is None and not [c for c in calls if c[0] == 'name_free'], 'registering is one tap: nothing is asked or kept before the sign-in', {})
        kept = await pg.evaluate("JSON.parse(localStorage.getItem('dsb_guest_code') || 'null')")
        claim = [c for c in calls if c[0] == 'guest_claim']; puts = [c for c in calls if c[0] == 'save_put2']
        check(kept == {'code': 'code_abc', 'gid': 'g-1'} and claim and claim[0][2] == 'Bearer gtok' and puts and calls.index(puts[-1]) < calls.index(claim[0]),
              '«Registrer meg» puts the game up, takes a one-time code as the guest, keeps it on the device and goes to WorkOS', {'kept': kept, 'order': [c[0] for c in calls[-6:]]})
        check(errs == [], 'sidefeil som gjest', errs)
        await ctx.close()

        # 1b. the hello is slow (steg 254, docs/planer/forste-uka.md: «tm_hello timeout» 265 times from 118 players in four days, each
        # holding the letter back up to 15 s): the letter comes without waiting for it, and the guest's consent from it still starts the
        # statistics once it answers, without asking again. Seen red before the change: the letter waited the 8 s for the hello
        calls = []; replies = {'tm_hello': {'consent': True, 'owned': []}, 'save_put2': {'ok': True, 'saved_at': '2026-10-06T10:00:00Z'}}
        ctx, pg, errs = await page(br, calls, replies, "window.__noUser = 1;", delays={'tm_hello': 8})
        pg.set_default_timeout(120000); await pg.goto(GAME_TUT)
        await pg.wait_for_selector('#ltEnv', state='visible', timeout=90000)
        names = [c[0] for c in calls]; early = {'asked': 'tm_hello' in names, 'answered': 'tm_hello:svar' in names, 'consent': await pg.evaluate("CLOUD.consent")}
        await pg.wait_for_function("CLOUD.consent === true && !!CLOUD.sid", timeout=30000)
        late = await pg.evaluate("({sid:!!CLOUD.sid, ask:!!document.getElementById('cgNo')})")
        check(early['asked'] and not early['answered'] and early['consent'] is None and late['sid'] and not late['ask'],
              'a slow hello does not hold the letter back: the envelope is up before it answers, and a guest\'s consent from it starts the statistics afterwards without asking again', {**early, **late})
        check(errs == [], 'sidefeil med treg hello', errs)
        await ctx.close()

        # (the buttons over the 3D view are clicked in the page: Playwright's click waits for a still picture, which 3D never gives)
        # 1c. a player with an account who opens the game on a new device (#831): «Logg inn» is easy to see on the letter, stands on the choice
        # of place and on the guide's tips, and goes straight to the sign-in without guest_claim (which would move the guest's landings into
        # the account); back signed in the account's game goes on, the guest's is kept as a copy, and nothing is written over the account's
        calls = []; replies = {'tm_hello': {'consent': False, 'owned': []}, 'save_put2': {'ok': True, 'saved_at': '2026-10-06T10:00:00Z'}, 'save_side_put': {'ok': True, 'id': 1}}
        ctx, pg, errs = await page(br, calls, replies, "window.__noUser = !sessionStorage.getItem('inn');")
        pg.set_default_timeout(120000); await pg.set_viewport_size({'width': 1280, 'height': 800}); await pg.goto(GAME_TUT + ',no3d')
        await pg.wait_for_selector('#ltEnv', state='visible')
        lt = await pg.evaluate("(() => { const b = document.getElementById('ltLogin'), r = b.getBoundingClientRect(); return {h:r.height, px:parseFloat(getComputedStyle(b).fontSize)}; })()")
        check(lt['h'] >= 48 and lt['px'] >= 16, 'the letter: «Logg inn» is at least 48 px high with 16 px text', lt)
        async def shots(name):
            for f, w, h in (('staaende', 800, 1280), ('mobil', 390, 844), ('liggende', 1280, 800)):
                await pg.set_viewport_size({'width': w, 'height': h}); await pg.wait_for_timeout(400); await pg.screenshot(path=os.path.join(OUT, 'guest-logginn-%s-%s.png' % (name, f)))
        await pg.wait_for_timeout(3500); await shots('brev')
        await pg.click('#ltEnv'); await pg.wait_for_selector('#ltGo.on'); await pg.click('#ltGo'); await pg.wait_for_selector('#stGo', state='visible')
        await shots('sted')
        st = await pg.evaluate("(() => { const b = document.getElementById('stLogin'); if (!b) return null; window.__signIn = 0; b.click(); return {t:b.innerText, h:b.getBoundingClientRect().height, go:window.__signIn}; })()")
        check(bool(st) and 'Logg inn' in st['t'] and st['h'] >= 48 and st['go'] == 1, 'the choice of place: «Logg inn» goes to the sign-in', st)
        await pg.click('#stGo'); await pg.wait_for_selector('#obGo', state='visible'); await pg.evaluate("document.getElementById('obGo').click()")
        await pg.wait_for_selector('#tip', state='visible'); await shots('tips')
        tip = await pg.evaluate("(() => { const b = document.getElementById('tipAlt'); return {t:b.hidden ? null : b.textContent, step:tutCur && tutCur.st.id, ok:!document.getElementById('tipOk').hidden}; })()")
        check(tip['t'] == 'Har du konto? Logg inn' and tip['step'] == 'n1' and tip['ok'], 'the first tip of the guide has «Har du konto? Logg inn» beside «Skjønner»', tip)
        late = await pg.evaluate("(() => { const out = {}; S.landN = 1; tutUpdate(); out.landed = document.getElementById('tipAlt').hidden; S.landN = 0; CLOUD.guest = false; tutUpdate(); out.account = document.getElementById('tipAlt').hidden; CLOUD.guest = true; tutUpdate(); out.back = !document.getElementById('tipAlt').hidden; return out; })()")
        check(all(late.values()), '«Logg inn» leaves the tips after the first landing (then registering moves the game along) and is not there with an account', late)
        if tip['t']:
            await pg.evaluate("window.__signIn = 0; S.cash = 4321"); await pg.evaluate("document.getElementById('tipAlt').click()")
            go = await pg.evaluate("({go:window.__signIn, cash:JSON.parse(saveRaw()).cash, code:localStorage.getItem('dsb_guest_code'), step:tutCur && tutCur.st.id})")
            check(go['go'] == 1 and go['cash'] == 4321 and not go['code'] and not any(c[0] == 'guest_claim' for c in calls) and go['step'] == 'n1',
                  'the tip\'s «Logg inn» saves the game here and goes to the sign-in, takes no code for a merge, and leaves the guide where it was', go)
            data = await pg.evaluate("async () => { const c = S.cash, i = S.tut; S.cash = 777000; S.tut = 0; const d = await saveCode(); S.cash = c; S.tut = i; save(); return d; }")
            replies['save_get'] = {'data': data, 'saved_at': '2026-10-01T10:00:00+00:00', 'game_t': 9999, 'rev': 5, 'device': 'd_annen', 'device_name': 'PC', 'updated_at': '2026-10-01T10:00:00+00:00', 'summary': {'cash': 777000}}
            replies['save_claim'] = {'ok': True, 'rev': 5, 'prev_dev': 'd_annen', 'prev_age': 9999}
            n = len(calls); await pg.evaluate("sessionStorage.setItem('inn', 1)"); await pg.reload()
            await pg.wait_for_function("typeof SIMREADY !== 'undefined' && SIMREADY && !document.getElementById('cloudGate') && S.cash === 777000")
            back = await pg.evaluate("({cash:S.cash, guest:!!CLOUD.guest, tut:tutOn(), letter:!!document.getElementById('letter')})")
            names = [c[0] for c in calls[n:]]; first = next((i for i, c in enumerate(names) if c.startswith('save_put')), len(names))
            side = [c[1] for c in calls[n:] if c[0] == 'save_side_put']
            kept = await pg.evaluate("async d => (await codeRead(d)).o.cash", side[0]['data']) if side else None
            check(back == {'cash': 777000, 'guest': False, 'tut': False, 'letter': False} and 'guest_merge' not in names and kept == 4321 and names.index('save_side_put') < first,
                  'back signed in the account\'s game goes on without the guide, the guest\'s is kept as a copy, and nothing is merged or written before that', {'back': back, 'kept': kept, 'names': names[:14]})
        check(errs == [], 'sidefeil ved innlogging fra veiledningen', errs)
        await ctx.close()

        # 1d. inside the game without an account (#831, what the report was about): a fixed «Logg inn» under the status box, in the
        # game's view (laid out as with 3D, only not drawn) and in the chart plotter, and never twice when the tip has it
        PILL = """(() => { GUEST_IN.at = -1e9; guestInTick(); const b = document.getElementById('guestIn'); if (!b || b.hidden) return null; const r = b.getBoundingClientRect(), e = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
          return {t:b.textContent, h:Math.round(r.height), on:e === b ? 'fri' : (e && (e.id || e.className)), inn:r.left >= 0 && r.right <= innerWidth && r.bottom <= innerHeight, at:[r.left, r.top].map(Math.round)}; })()"""
        calls = []; ctx, pg, errs = await page(br, calls, {'tm_hello': {'consent': False, 'owned': []}}, "window.__noUser = 1;"); await boot(pg, GAME_TUT + ',vis1#notut,no3d')
        for view in ('spill', 'kart'):
            await pg.evaluate("document.getElementById('modal').hidden = true"); seen = {}
            if view == 'kart': await pg.evaluate("document.getElementById('miniPlot').click()"); await pg.wait_for_function("document.body.classList.contains('vplot')", timeout=30000)
            for f, w, h in (('staaende', 800, 1280), ('mobil', 390, 844), ('mobil-liggende', 844, 390), ('liggende', 1280, 800)):
                await pg.set_viewport_size({'width': w, 'height': h}); await pg.wait_for_timeout(500); seen[f] = await pg.evaluate(PILL); await pg.screenshot(path=os.path.join(OUT, 'guest-logginn-%s-%s.png' % (view, f)))
            check(all(v and v['t'] == 'Logg inn' and v['h'] >= 48 and v['on'] == 'fri' and v['inn'] for v in seen.values()), view + ': inside the game a guest has «Logg inn» under the status box, whole and free to tap', seen)
            if view == 'spill':
                act = await pg.evaluate("""(() => { const b = document.getElementById('guestIn'), o = {}, m = document.getElementById('modal'), T = () => { GUEST_IN.at = -1e9; tutUpdate(); }; if (!b) return o;
                  window.__signIn = 0; b.click(); o.go = window.__signIn; S.landN = 1; window.__signIn = 0; b.click(); o.card = !!m.querySelector('#regIn') && window.__signIn === 0; m.hidden = true; S.landN = 0;
                  S.tut = tutNew(); T(); T(); o.tip = !document.getElementById('tipAlt').hidden && b.hidden; S.tut = 0; T(); T(); o.back = !b.hidden;
                  CLOUD.guest = false; T(); o.gone = !document.getElementById('guestIn'); CLOUD.guest = true; return o; })()""")
                check(act == {'go': 1, 'card': True, 'tip': True, 'back': True, 'gone': True}, 'it goes to the sign-in, after a landing to the card with both ways, gives way to the tip\'s own, and is gone with an account', act)
        # «Kast loss» on an upright phone: the route panel is up with the start button (step 293), so the tip is on the screen with a «Logg inn» of
        # its own, whole and free to tap, and the fixed button gives way. If the player shuts the panel (issue #935), the tip instead
        # points at the chart's play button, without reopening the drawer or losing the sign-in.
        await pg.set_viewport_size({'width': 390, 'height': 844})
        await pg.evaluate("(() => { S.landN = 0; S.tut = tutNew(); for (const k of ['n1', 'nout', 'intro', 'gps']) S.tut.m[k] = 1; const g = tutField().p; S.draft = [{x:g.x, y:g.y, fish:TUT_FISH_H}]; const e0 = window.__est = estimate; estimate = (...q) => Object.assign({}, e0(...q), {bad:-1, fuel:0}); panelDirty = true; })()"); await pg.wait_for_timeout(1500)
        CAST = """(() => { tutUpdate(); const step = tutCur && tutCur.st.id, A = $('tipAlt'), a = A.getBoundingClientRect();
          const whole = el => { if (!el || el.hidden) return false; const r = el.getBoundingClientRect(); return r.width > 0 && r.height > 0 && r.left >= 0 && r.top >= 0 && r.right <= innerWidth && r.bottom <= innerHeight; };
          const free = el => { if (!whole(el)) return false; const r = el.getBoundingClientRect(); return el.contains(document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2)); };
          const target = tutCur && tutCur.T0.el, pill = """ + PILL + """;
          return {step, drift:tutAdrift(), up:document.body.classList.contains('drawer'), anchor:target && (target.id || target.dataset.act),
            tipAlt:[a.top, a.bottom].map(Math.round), t:A.textContent, free:free(A), below:a.bottom > innerHeight, pill,
            tip:whole($('tip')), ring:whole($('tutRing')), target:free(target), why:tutStartWhy()}; })()"""
        up = await pg.evaluate(CAST); await pg.screenshot(path=os.path.join(OUT, 'guest-logginn-kastloss-mobil.png'))
        check(up['step'] == 'cast1' and up['up'] and not up['below'] and up['free'] and up['t'].endswith('Logg inn') and up['pill'] is None, '«Kast loss» on an upright phone: the route panel is up, and the tip is on the screen with its own «Logg inn»', up)
        await pg.evaluate("document.body.classList.remove('drawer')"); await pg.wait_for_timeout(1000)
        cast = await pg.evaluate(CAST); await pg.screenshot(path=os.path.join(OUT, 'guest-logginn-kastloss-lukket.png'))
        def collapsed(c):
            return not c['up'] and c['anchor'] == 'rPlay' and c['tip'] and c['ring'] and c['target'] and c['free'] and c['t'].endswith('Logg inn') and c['pill'] is None and c['why'] is None
        check(cast['step'] == 'cast1' and collapsed(cast), 'issue #935: with the panel shut at «Kast loss», the whole tip and ring point to the tappable play button and the tip has its own sign-in', cast)
        for f, w, h in (('nettbrett', 800, 1280), ('skrivebord', 1280, 800)):
            await pg.set_viewport_size({'width': w, 'height': h}); await pg.wait_for_timeout(500); wide = await pg.evaluate(CAST)
            check(wide['step'] == 'cast1' and wide['anchor'] == 'start' and wide['tip'] and wide['ring'] and wide['target'] and wide['free'] and wide['pill'] is None,
                  'issue #935: ' + f + ' keeps the route panel start with its sign-in', wide)
        await pg.set_viewport_size({'width': 390, 'height': 844}); await pg.wait_for_timeout(500)
        # the route found in 3D: the step begins there, and the chart opened afterwards has the route panel up with the start button (#959, step 293)
        drw = await pg.evaluate("""(() => { const out = {}, up = () => document.body.classList.contains('drawer'); setBodyView(false); S.draft = []; renderRouteTools();
          const g = tutField().p; setBodyView(true); S.draft = [{x:g.x, y:g.y, fish:TUT_FISH_H}]; tutUpdate(); renderRouteTools(); out.in3d = up();
          setBodyView(false); renderRouteTools(); out.chart = up(); document.body.classList.remove('drawer'); renderRouteTools(); out.shut = up(); return out; })()""")
        check(drw == {'in3d': False, 'chart': True, 'shut': False}, 'a route found in 3D: the chart opens with the route panel up at «Kast loss», and a panel you shut stays shut', drw)
        await pg.evaluate("(() => { estimate = window.__est; S.draft = []; S.tut = 0; tutUpdate(); })()")
        # 1e. the storage full (Jonas on #927): neither button leaves the page with the newest game only on it; the player is told, and the next
        # tap, with room again, goes with the game saved
        await pg.evaluate("document.getElementById('ecClose').click()"); await pg.set_viewport_size({'width': 390, 'height': 844})
        full = await pg.evaluate("""async () => { const set = Storage.prototype.setItem, out = {}, T = () => { GUEST_IN.at = -1e9; tutUpdate(); }, wait = ms => new Promise(r => setTimeout(r, ms));
          let no = false; Storage.prototype.setItem = function(k, v){ if (no && k === KEY) throw new DOMException('full', 'QuotaExceededError'); return set.call(this, k, v); };
          for (const id of ['tipAlt', 'guestIn']){ const o = out[id] = {}, cash = () => JSON.parse(localStorage.getItem(KEY)).cash;
            document.getElementById('modal').hidden = true; S.landN = 0; S.tut = id === 'tipAlt' ? tutNew() : 0; S.cash = 4321; save(); T(); T();
            no = true; S.cash = 8765; window.__signIn = 0; const b = document.getElementById(id); o.shown = !b.hidden; b.click(); await wait(300); T();
            o.stay = window.__signIn === 0; o.old = cash(); o.told = document.getElementById('toast').textContent;
            const r = b.getBoundingClientRect(), e = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2); o.free = e === b;
            no = false; b.click(); o.go = window.__signIn; o.saved = cash(); }
          S.tut = 0; return out; }""")
        check(all(v['shown'] and v['stay'] and v['old'] == 4321 and 'Frigjør plass på enheten' in v['told'] and v['free'] and v['go'] == 1 and v['saved'] == 8765 for v in full.values()),
              'the storage full: «Logg inn» on the tip and under the status box waits until the newest game is on the device, says what to do, can be tapped again under the strip, and then goes', full)
        check(errs == [], 'sidefeil: Logg inn i spillet', errs)
        await ctx.close()

        # 5b. another dialog (a badge, the landing note) takes the card's place just after it opened: the card is not counted as asked, and comes again
        calls = []; replies = {'tm_hello': {'consent': True, 'owned': []}, 'save_put2': {'ok': True, 'saved_at': '2026-10-06T10:00:00Z'}}
        ctx, pg, errs = await page(br, calls, replies, "window.__noUser = 1;")
        await boot(pg)
        await pg.evaluate("(() => { S.tut = 0; S.landN = 1; S.regAsk = 0; guestNudge(2); setTimeout(() => modal('<h2>Første levering</h2><button data-close>OK</button>'), 3200); })()")
        await pg.wait_for_function("(document.querySelector('#modal h2') || {}).textContent === 'Første levering'", timeout=15000)
        first = await pg.evaluate("S.regAsk || 0")
        await pg.evaluate("document.getElementById('modal').hidden = true")
        await pg.wait_for_selector('#modal .ob.reg', timeout=20000)
        check(first == 0, 'a card that another dialog took the place of is not counted as asked, and comes again when the screen is free', {'regAsk_after_overwrite': first})
        await ctx.close()

        # 6. back from registering: the guest's things move to the account first, then the welcome gift
        GIFT = [{'id': 7, 'product': 'reg_luksus', 'data': {'give': 'haill', 'type': 'luksus', 'gift': True}}]   # what tm_hello made on the server
        calls = []; replies = {'tm_hello': {'consent': True, 'owned': []}, 'save_get': 'null', 'guest_merge': {'merged': True, 'save': True}, 'name_claim': '"ok"', 'shop_pending': GIFT, 'shop_done': '', 'haill_use': 'false'}   # (haill_use answers: the server keeps the haill, HS2)
        ctx, pg, errs = await page(br, calls, replies, "localStorage.setItem('dsb_guest_code', JSON.stringify({code:'code_abc', gid:'g-1'})); localStorage.setItem('dsb_guest', JSON.stringify({at:'gtok', rt:'grt', exp:9e9, id:'g-1'})); if (!sessionStorage.getItem('n')){ sessionStorage.setItem('n', 1); localStorage.setItem('dsb_names', JSON.stringify({boat:'Havbris', user:'Kystjenta'})); }")
        await boot(pg)
        STOCK = "(typeof haillStock === 'function' ? haillStock(S.haillInv, S.haillSrv, S.haillUsed) : Object.assign({haill:0, luksus:0, takk:0}, S.haillInv))"   # (HS2: the gift is a haill the server keeps, S.haillSrv; the Luck app shows this number)
        await pg.wait_for_function(STOCK + ".luksus >= 1 && S.user === 'Kystjenta'", timeout=20000)
        r = await pg.evaluate("""({code:localStorage.getItem('dsb_guest_code'), guestKey:localStorage.getItem('dsb_guest'), gift:localStorage.getItem('dsb_reg_gift'), guest:!!CLOUD.guest,
          msg:S.msgs.some(m => m.from === 'Fiskeridirektoratet' && /fiskermanntallet/.test(m.no))})""")
        # (the pictures for Jonas: the toast, then the message in Meldinger, standing and lying)
        try: await pg.wait_for_function("(t => t && t.classList.contains('on') && /Registrert|fiskermanntallet/.test(t.textContent))(document.getElementById('toast'))", timeout=20000)   # (the toasts wait for the start to end)
        except Exception: pass
        for nm_, w, h in (('staaende', 800, 1280), ('liggende', 1280, 800)):
            await pg.set_viewport_size({'width': w, 'height': h}); await pg.wait_for_timeout(250); await pg.screenshot(path=os.path.join(OUT, 'guest-gave-toast-%s.png' % nm_))
        for nm_, w, h in (('staaende', 800, 1280), ('liggende', 1280, 800)):
            await pg.set_viewport_size({'width': w, 'height': h}); await pg.evaluate("document.getElementById('modal').hidden = true; PHONE.show(true); PHONE.open('meld'); PHONE.render()")
            await pg.wait_for_timeout(300); await pg.screenshot(path=os.path.join(OUT, 'guest-gave-meld-%s.png' % nm_))
        await pg.evaluate("PHONE.show(false)"); await pg.set_viewport_size({'width': 1100, 'height': 800})
        # the stand-in goes on offering the grant, and the key asks once more after five seconds: still one luck, one message, and the server told
        await pg.wait_for_timeout(6500)
        one = await pg.evaluate("({luksus:" + STOCK + ".luksus, srv:S.haillSrv, own:S.haillInv.luksus, msgs:S.msgs.filter(m => m.from === 'Fiskeridirektoratet' && /fiskermanntallet/.test(m.no)).length, given:S.shopGiven, shoprc:!!document.querySelector('.shoprc'), bought:S.msgs.some(m => /Takk for kjøpet|59 kr/.test(m.no))})")
        done = [c[1] for c in calls if c[0] == 'shop_done']
        check(one['luksus'] == 1 and one['srv'] == [{'id': 7, 'type': 'luksus'}] and one['own'] == 0 and one['msgs'] == 1 and one['given'] == [7] and done and all(d == {'ids': [7]} for d in done) and not one['shoprc'] and not one['bought'],
              'the welcome gift is the server\'s grant: one luxury luck however often it is asked for, the server told it is given, and no purchase confirmation or price', {'one': one, 'done': done})
        nm = await pg.evaluate("({boat:S.boatName, unnamed:!!S.unnamed, user:S.user, kept:localStorage.getItem('dsb_names')})")
        claim = [c for c in calls if c[0] == 'name_claim']
        check(nm['boat'] == 'Havbris' and not nm['unnamed'] and nm['user'] == 'Kystjenta' and not nm['kept'] and claim and claim[0][1] == {'name': 'Kystjenta'} and claim[0][2] == 'Bearer tok_test',
              'on the account the boat is named «Havbris» and the player name is taken (as the account), and the names are gone from the device', {'nm': nm, 'claim': claim[:1]})
        order = [c[0] for c in calls if c[0] in ('guest_merge', 'tm_hello', 'save_get')]; mg = [c for c in calls if c[0] == 'guest_merge']
        check(order[:3] == ['guest_merge', 'tm_hello', 'save_get'] and mg[0][1] == {'code': 'code_abc'} and mg[0][2] == 'Bearer tok_test' and not r['code'] and not r['guestKey'] and not r['gift'] and not r['guest'] and r['msg'],
              'back as an account: the guest\'s things move over first (with the code, as the account), the guest is forgotten on the device, and a luxury luck and a message from Fiskeridirektoratet are aboard', {'order': order, 'r': r})
        check(errs == [], 'sidefeil som ny konto', errs)
        await ctx.close()
        # 6b. the key alone gives nothing (HS1): an account with dsb_reg_gift set by hand and no grant on the server gets no luck and no message
        calls = []; replies = {'tm_hello': {'consent': True, 'owned': []}, 'save_get': 'null', 'shop_pending': [], 'shop_done': '', 'haill_use': 'false'}
        ctx, pg, errs = await page(br, calls, replies, "if (!sessionStorage.getItem('n')){ sessionStorage.setItem('n', 1); localStorage.setItem('dsb_reg_gift', '1'); }")
        await boot(pg)
        await pg.wait_for_function("!localStorage.getItem('dsb_reg_gift')", timeout=20000); await pg.wait_for_timeout(7000)
        k = await pg.evaluate("({luksus:" + STOCK + ".luksus, msg:S.msgs.some(m => m.from === 'Fiskeridirektoratet' && /fiskermanntallet/.test(m.no)), key:localStorage.getItem('dsb_reg_gift')})")
        asked = len([c for c in calls if c[0] == 'shop_pending'])
        check(k['luksus'] == 0 and not k['msg'] and not k['key'] and asked >= 2, 'the key set by hand with no grant on the server gives no luxury luck and no message; it only asks the server', {'k': k, 'shop_pending': asked})
        check(errs == [], 'sidefeil nøkkelen alene', errs)
        await ctx.close()
        # 7. back as an account with no name and an unnamed boat: one card with a name suggested and the boat to name, one tap to save
        calls = []; replies = {'tm_hello': {'consent': True, 'owned': []}, 'save_get': 'null', 'name_mine': 'null', 'name_free': 'true', 'name_claim': '"ok"', 'save_put2': {'ok': True, 'saved_at': '2026-10-11T10:00:00Z'}}
        ctx, pg, errs = await page(br, calls, replies)
        await boot(pg)
        await pg.evaluate("(() => { S.tut = 0; S.unnamed = true; S.user = null; nameAsk(); })()")   # (the tests, #notut, ask for it themselves)
        await pg.wait_for_selector('#nmUser', timeout=30000)
        sug = await pg.evaluate("({v:document.getElementById('nmUser').value, boat:!!document.getElementById('nmBoat2')})")
        await pg.fill('#nmBoat2', 'Havbris'); await pg.click('#nmUserGo')
        await pg.wait_for_function("S.user && S.boatName === 'Havbris'", timeout=15000)
        claim = [c for c in calls if c[0] == 'name_claim']
        check(sug['boat'] and len(sug['v']) >= 5 and claim and claim[-1][1] == {'name': sug['v']}, 'after the sign-in the card has a free player name suggested and the boat to name; one tap saves both', {'sug': sug, 'claim': [c[1] for c in claim]})
        check(errs == [], 'sidefeil navnekortet', errs)
        await ctx.close(); await br.close()

asyncio.run(main())
