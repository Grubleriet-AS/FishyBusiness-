"""The picture watched (view3d/24-cinema.js gfxStart, gfxEnd, 02.11.2026) with stand-ins for WorkOS and Supabase, in 3D: a GL error
made between two frames is sent with the step it came after; a camera that is not a number is sent as «3D NaN i kameraet»; the nine
points of the picture are read back every fifteen seconds, and the real picture is neither black nor one colour; black in daylight
twice running is sent, at night not, and one colour only in clear weather. Last, the browser without the graphics card (without_card).
Prints OK or FEIL."""
from _env import GAME_TUT, GAME3D_MIN, boot
import asyncio, json, time
from playwright.async_api import async_playwright


def check(ok, what, extra=''):
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + json.dumps(extra, ensure_ascii=False, default=str)[:500]) if extra != '' else ''))


CFG = {'hosts': ['127.0.0.1', 'localhost'], 'supabaseUrl': 'https://sb.test', 'supabaseAnon': 'anon_test', 'workosClientId': 'client_test'}
STUB = """window.DSB_CLOUD = %s;
window.DSB_AUTHKIT = {createClient: async () => ({getUser: () => ({id:'user_test', email:'jonas@test.no'}), getAccessToken: async () => 'tok_test',
  signIn: () => {}, signUp: () => {}, signOut: () => {}})};""" % json.dumps(CFG)


WARP = 'ANGLE (Microsoft, Microsoft Basic Render Driver (0x0000008C) Direct3D11 vs_5_0 ps_5_0, D3D11)'
CARD = 'ANGLE (NVIDIA, NVIDIA GeForce RTX 5060 Ti (0x00002D04) Direct3D11 vs_5_0 ps_5_0, D3D11)'
SOFT = """([warp, card]) => { const Q = G3._debug.QUAL, R = {}, st = S.settings, px0 = 2.1e6;
  const fresh = q => { for (const [k, value] of [['lvl', 2], ['fix', false]]) Object.defineProperty(Q, k, {configurable:true, enumerable:true, writable:true, value}); Q.px0 = px0; Object.assign(SOFTG, {on:false, hand:false, q:''}); G3.quality(q); };   // a page just opened
  const saved = () => { save(); return JSON.stringify(JSON.parse(localStorage.getItem(KEY)).settings); };
  const now = () => ({lvl:G3.quality().lvl, q:st.q3d, px:Math.round(Q.px0), res:G3.gfx().res});
  const keep = Q.fix; try { Q.fix = false; G3.gfx({res:0.8, soft:null});
    fresh('ultra'); const s0 = saved(); R.ultra = G3.quality().lvl; R.how = softApply(warp); for (let i = 0; i < 50; i++) G3._debug.qualTick(0.1, 2, 1e7 + i * 100);
    R.soft = now(); R.sameSave = saved() === s0; R.again = [softApply(warp), now()];
    st.q3d = 'high'; G3.quality('high'); R.hand = now(); st.q3d = 'ultra'; G3.quality('ultra'); R.hand2 = now(); R.card = softCard();
    fresh('ultra'); R.none = [softApply(card), now()]; G3.gfx({soft:{d:'2026-01-01', n:2}}); R.back = [softApply(card), now(), G3.gfx().soft]; R.twice = softApply(card); R.noName = softApply('');
    fresh('low'); softApply(warp); R.low = now(); R.lowCard = softCard();
    fresh('auto'); softApply(warp); R.auto = now();
    const down = () => localStorage.getItem('dsb_qdown'), d0 = down(); R.hang = [G3._debug.qmDown('heng'), down() === d0]; fresh('auto'); R.hangCard = [G3._debug.qmDown('heng'), down() !== d0];
  } finally { fresh('auto'); G3.gfx({res:1, soft:null}); Q.fix = keep; }
  return R; }"""


async def without_card(br):
    """The browser without the graphics card (25.12.2026, #1804; ui/11b-watchdog.js softApply): it draws on the processor, and the game goes
    to Low with at most 960 x 540 pixels at the start, also when Ultra is chosen, in memory only: the save is the same before and after,
    and a page with the card is as the player left it; the player is told once a day, with the steps in Settings. GAME3D_MIN (logic, no
    picture)."""
    ctx = await br.new_context(viewport={'width': 1000, 'height': 700}); pg = await ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    # on Auto, with the mark of a page that stopped while it drew 3D (25.12.2026, Codex on #1041: judged against the held Low, Auto stayed on Low for a week with the card back)
    await ctx.add_init_script("if (!sessionStorage.getItem('sg')){ sessionStorage.setItem('sg', '1'); localStorage.setItem('dsb_q3d_alive', JSON.stringify({qother: Date.now() - 60000})); }")
    await boot(pg, GAME3D_MIN.replace(',no3d', '').replace('#qfix,', '#') + ',soft1')
    await pg.wait_for_function("typeof G3 !== 'undefined' && G3.isActive && G3.isActive()", timeout=180000); await pg.wait_for_timeout(1500)
    # this browser has no card, and #soft1 lets the start ask (the tests keep their level else)
    b = await pg.evaluate("(() => { const c = document.getElementById('gl'); return {on:SOFTG.on, lvl:G3.quality().lvl, q:S.settings.q3d || 'auto', px:c.width * c.height, gpu:cloudGpu()}; })()")
    check(b['on'] and b['lvl'] == 0 and b['q'] == 'auto' and 0 < b['px'] <= 960 * 540 * 1.01, 'a start without the graphics card draws on Low with at most 960 x 540 pixels, and the setting is as it was', b)
    q = await pg.evaluate("({down:JSON.parse(localStorage.getItem('dsb_qdown') || 'null'), hash:location.hash})")
    check('qfix' not in q['hash'] and q['down'] and q['down']['lvl'] == 1 and q['down']['why'] == 'krasj', 'a crash before the start is judged against the level it had (High to Medium), not against the held Low', q)
    # told once, with the steps behind the button
    await pg.evaluate("(() => { G3.gfx({soft:null}); S.tut = 0; document.getElementById('modal').hidden = true; toastClear(); softTell(); })()")
    await pg.wait_for_function("document.querySelector('#toast .tst-btn')", timeout=20000)
    t = await pg.evaluate("document.getElementById('toast').innerText"); await pg.evaluate("document.querySelector('#toast .tst-btn').click()"); await pg.wait_for_timeout(500)
    c = await pg.evaluate("({steps:document.querySelectorAll('#softCard li').length, first:!!document.querySelector('#phView .st-tabs + #softCard')})")
    n = await pg.evaluate("""(() => { const on = () => { PHONE.show(false); toastClear(); softTell(); return document.getElementById('toast').classList.contains('on'); }, next = () => G3.gfx({soft:{...G3.gfx().soft, d:'2026-01-01'}});
      const day = on(); next(); const two = on(); next(); const three = on(); next(); return {day, two, three, four:on()}; })()""")
    check('skjermkortet' in t and c == {'steps': 4, 'first': True} and n == {'day': False, 'two': True, 'three': True, 'four': False}, 'the player is told once a day, three times in all, and the button opens the steps first on the graphics page', [t, c, n])
    f = await pg.evaluate(SOFT, [WARP, CARD])
    check(f['ultra'] >= 2 and f['how'] == 'soft' and f['soft'] == {'lvl': 0, 'q': 'ultra', 'px': 518400, 'res': 0.8} and f['again'] == ['soft', f['soft']], 'Ultra chosen by hand draws on Low too, also after the 3D view has set its level again', f['soft'])
    check(f['sameSave'] is True, 'the settings in the save are the same before and after', f['sameSave'])
    check(f['hand']['lvl'] == 2 and f['hand2']['lvl'] == f['ultra'] and 'enkel grafikk' not in f['card'], 'a level the player chooses while the card is away holds for that page, also Ultra again', [f['hand'], f['hand2']])
    check(f['none'] == [None, {'lvl': f['ultra'], 'q': 'ultra', 'px': 2100000, 'res': 0.8}] and f['back'] == ['back', f['none'][1], None] and f['twice'] is None and f['noName'] is None, 'with the card nothing is changed, and what was told is forgotten; a browser that does not name its card is left alone', [f['none'], f['back']])
    check(f['low']['lvl'] == 0 and 'enkel grafikk så lenge.' in f['lowCard'] and f['auto']['lvl'] == 0 and f['auto']['q'] == 'auto', 'Low and Auto the same way', [f['low'], f['auto']])
    check(f['hang'] == [False, True] and f['hangCard'] == [True, True], 'hangs without the card take nothing down for the days after; with the card they do, as before', [f['hang'], f['hangCard']])
    check(errs == [], 'without the card: no page errors', errs)
    await ctx.close()


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        ctx = await br.new_context(viewport={'width': 1000, 'height': 700}); pg = await ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)) if 'NaN,NaN' not in str(e) else None)   # (the camera made NaN on purpose throws in the map reads until it is put back)
        await pg.add_init_script(STUB)
        calls = []
        replies = {'tm_hello': {'consent': True, 'owned': []}, 'save_get': 'null', 'save_put2': {'ok': True, 'saved_at': '2026-11-02T10:00:00+00:00'}}
        async def handle(route):
            req = route.request; fn = req.url.rsplit('/', 1)[-1]
            try: body = json.loads(req.post_data or '{}')
            except Exception: body = {}
            calls.append((fn, body))
            r = replies.get(fn, 404 if fn in ('save_put3', 'save_head', 'save_put4', 'save_claim', 'save_beat') else '')
            if r == 404: return await route.fulfill(status=404, content_type='application/json', body='{"code":"PGRST202"}')
            await route.fulfill(status=200, content_type='application/json', body=r if isinstance(r, str) else json.dumps(r))
        await pg.route('https://sb.test/**', handle)
        await boot(pg, GAME_TUT + '#notut')
        await pg.evaluate("if (!G3.isActive()) G3.show(true)")
        await pg.wait_for_function("G3.isActive() && ERR.ready && G3._debug.fps > 0", timeout=180000); await pg.wait_for_timeout(4000)
        # (SwiftShader is a GPU drawn by the CPU, where the game does not ask the driver for its errors: the test asks all the same)
        soft = await pg.evaluate("(() => { const g = G3._debug.gfx; const s = g.soft; g.force = true; return s; })()")
        check(soft is True, 'on a GPU drawn by the CPU (SwiftShader) the game does not ask the driver for its errors by itself', soft)
        gfx = lambda: [c[1] for c in calls if c[0] == 'tm_error' and c[1].get('src') == 'view3d gfx']
        # the real picture: read back, and neither black nor one colour
        await pg.evaluate("G3._debug.gfx.pixAt = 0")
        await pg.wait_for_function("G3._debug.gfx.pixAt > 0", timeout=120000, polling=1000)
        g0 = await pg.evaluate("(() => { const g = G3._debug.gfx; return {black:g.black, flat:g.flat}; })()")
        check(g0['black'] == 0 and g0['flat'] == 0 and not any('svart' in e['msg'] or 'én farge' in e['msg'] for e in gfx()), "the game's own picture is read back and is not taken for black or one colour", g0)
        # a GL error between two frames
        await pg.evaluate("""(() => { const c = document.getElementById('gl'), g = c.getContext('webgl2') || c.getContext('webgl'); g.bindTexture(0x1234, null); G3._debug.gfx.probeAt = 0; })()""")
        # (the report goes up with the next batch: it was sent by the end of the test, but not within a fixed 4 s, Ø2 05.11.2026.
        # And the frame that looks for the error's step asks the driver after every step, some twenty waits for a GPU drawn by the CPU:
        # on GitHub's machine the 30 s this waited ran out in three of four runs with SwiftShader, and in each of them the report was in
        # «gfx sent» at the end, #405 28.12.2026. So up to 180 s; it goes on the moment the report is in, and none at all is still red)
        t0 = time.time()
        while time.time() - t0 < 180 and not any(e['msg'].startswith('3D GL-feil INVALID_ENUM mellom rammene') for e in gfx()): await pg.wait_for_timeout(500)
        print('GL-feilen: ventet %.1f s på meldingen' % (time.time() - t0))
        gl = [e for e in gfx() if e['msg'].startswith('3D GL-feil INVALID_ENUM mellom rammene')]
        gj = json.loads(gl[0]['stack']) if gl else {}
        check(gl and ' · ' in gl[0]['msg'] and gj.get('code') == 1280 and 'lvl' in gj and 'gl2' in gj, 'a GL error is sent with the step it came after, the graphics chip, the quality and the view', gl[:1])
        # the steps of the frame are learnt, and each round asks about the next one (two questions to the driver a round)
        st = await pg.evaluate("(() => { const g = G3._debug.gfx; return {tags:g.tags.length, k:g.k}; })()")
        check(st['tags'] >= 6 and st['k'] >= 1, 'the frame\'s steps are learnt and one is asked about each round', st)
        # a camera that is not a number (with the driver's questions and the reads off again: forced on SwiftShader they make each frame long)
        # (frames with a camera that is not a number all but stop under SwiftShader: one frame in 118 s in one of Ø2's runs, so a fixed
        # 30 s was not enough. The NaN is set again on every round until the game has seen it (GFX.nan, set in the frame that sends the
        # report), and the camera is put back at once then, so the frames come again and the report gets out; at most 120 s. Ø2 05.11.2026)
        await pg.evaluate("G3._debug.cam.helm = false; G3._debug.gfx.force = false; window.__yaw = G3._debug.cam.yaw; G3._debug.cam.yaw = NaN")
        t0 = time.time(); seen = None
        while time.time() - t0 < 120:
            if any(e['msg'].startswith('3D NaN i kameraet') for e in gfx()): break
            if await pg.evaluate("(() => { const c = G3._debug.cam; if (G3._debug.gfx.nan){ c.yaw = window.__yaw || 0; return true; } if (isFinite(c.yaw)) c.yaw = NaN; return false; })()"): seen = seen or round(time.time() - t0, 1)
            await pg.wait_for_timeout(500)
        print('NaN sett av spillet etter %s s, meldingen inne etter %.1f s' % (seen, time.time() - t0))
        await pg.evaluate("G3._debug.cam.yaw = window.__yaw || 0")
        # the report goes up with the next batch, which can come after the camera is back (05.11.2026, PR #42: red once, the message was
        # sent by the end of the test): wait for it after the camera is set back too, at most 30 s more (Ø2)
        for _ in range(60):
            if any(e['msg'].startswith('3D NaN i kameraet') for e in gfx()): break
            await pg.wait_for_timeout(500)
        nan = [e for e in gfx() if e['msg'].startswith('3D NaN i kameraet')]
        nj = json.loads(nan[0]['stack']) if nan else {}
        check(len(nan) == 1 and nj.get('cam', {}).get('yaw') == 'NaN' and nj.get('bv', {}).get('x') not in (None, 'NaN'), 'a camera that is not a number is sent once, with the eye, the boat and the camera', nan[:1])
        # the judgement of the nine points: black in daylight twice running is sent, at night it is not; one colour only in clear weather
        j = await pg.evaluate("""(() => { const D = G3._debug, K = [[0, 0, 1]], B = Array(9).fill([1, 2, 3]), F = Array(9).fill([120, 140, 160]);
          return {black:D.gfxJudge(B, true, 40).k, night:D.gfxJudge(B, false, 40).k, flat:D.gfxJudge(F, true, 40).k, fog:D.gfxJudge(F, true, 4).k,
            mixed:D.gfxJudge(F.slice(0, 8).concat([[30, 90, 160]]), true, 40).k}; })()""")
        check(j == {'black': 'black', 'night': '', 'flat': 'flat', 'fog': '', 'mixed': ''}, 'nine points: black in daylight, nothing at night; one colour in clear weather, not in fog; a real picture nothing', j)
        n0 = len(gfx())
        await pg.evaluate("""(() => { const D = G3._debug; D.gfx.black = 0; const k = {k:'black', rgb:[1, 2, 3]}; D.gfxPix(k); D.gfxPix(k); D.gfxPix(k); D.gfx.black = 0; })()""")
        await pg.wait_for_timeout(800)
        bl = [e['msg'] for e in gfx()[n0:]]
        check(len(bl) == 1 and bl[0].startswith('3D svart skjerm på dagtid'), 'black twice running is sent, once', bl)
        print('gfx sent:', sorted({e['msg'][:70] for e in gfx()}))
        print('errors:', errs[:3]); await ctx.close()
        await without_card(br); await br.close()

asyncio.run(main())
