# Shared paths for the Playwright scripts. They test the built game (run `node build.mjs` first),
# and screenshots and other output land in tests/out/.
import os, threading, functools, http.server

# the browser is headless and draws with SwiftShader: a Wayland socket handed in from the host (VS Code's Dev Containers sets
# WAYLAND_DISPLAY) makes Chromium ask Vulkan for a Wayland surface, the GPU process fails, and the page has no WebGL, so the game falls
# back to the chart with no dock and every 3D test is red (docktest, 04.12.2026). Popped before Playwright starts its driver, which the
# browser inherits the environment from
os.environ.pop('WAYLAND_DISPLAY', None)

HERE = os.path.dirname(os.path.abspath(__file__))
# the game is served over HTTP from dist/ (it fetches its map data from dist/map/, which a file:// page cannot), by a server of
# this test's own on a free port; each test gets its own origin, so its own localStorage
class _Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
# (KYST_DIST is made absolute here: the handler resolves its directory on every request, and this module chdirs to tests/out below, so
# a relative KYST_DIST=dist-pwa served nothing and the game never started, 29.10.2026)
class _Srv(http.server.ThreadingHTTPServer):
    # the page reloads or closes while a map pack is still on its way: the browser drops the connection, and the server's own
    # traceback (BrokenPipeError, ConnectionResetError) made run.py count a Python error in a test whose checks were all green
    # (crewwalk, boottest, fleet2test, streaktest, tabtest; Ø2 05.11.2026). Those are the browser's to drop; anything else is printed
    def handle_error(self, request, client_address):
        import sys
        if isinstance(sys.exc_info()[1], (BrokenPipeError, ConnectionResetError, ConnectionAbortedError)): return
        super().handle_error(request, client_address)


_SRV = _Srv(('127.0.0.1', 0), functools.partial(_Quiet, directory=os.path.abspath(os.environ.get('KYST_DIST') or os.path.join(os.path.dirname(HERE), 'dist'))))
threading.Thread(target=_SRV.serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d/' % _SRV.server_port
# «#qfix»: the 3D view keeps its high quality (view3d.js QUAL), so SwiftShader's few frames a second do not step it down.
# «#seed=N» (29.10.2026): the game swaps Math.random for a seeded generator (core/01-world.js), so the weather, the catch and the crew
# repeat from run to run and a red test is a bug, not a bad roll. KYST_SEED=0 turns it off, another number gives another run.
SEED = os.environ.get('KYST_SEED', '1')
# «ro0» (UI 2, U2-4, 07.11.2026): the calm is off. In the game the buttons slide out when the screen has not been touched for eight
# seconds (ui/10c-dock.js CALM), and most tests wait longer than that between their clicks: Playwright would wait for a button the
# calm has hidden until its time-out. So every test plays with the calm off, but the two that are about it: tut.py (the calm must
# never come in the first trip; the port for U2-4) and roetest.py, which open GAME_RO, the game as a player has it
# «bw0» (27.11.2026): the Black Week pack, sold till 30.11.2026, is off in the tests' games (core/03-simulation.js), so no test says one
# thing before that day and another after; bwtest.py turns it on round its own «now»
GAME_RO = BASE + 'index.html#qfix,bw0' + (',seed=' + SEED if SEED != '0' else '')
GAME_TUT = GAME_RO + ',ro0'
# the tests play without the first-trip tutorial; tut.py uses GAME_TUT
# vis1: «Vis alt» (steg 152, ui/phone/04-kvote.js stAll): the pages show everything at once, as before the stages, so a test finds every tab
# and card where it was. The tests of the stages themselves set S.settings.rmAll = false; tut.py plays the game as a new player has it
GAME = GAME_TUT + ',vis1#notut'
# KYST_LITE=1 (tests/run.py sets it for the tests that do not look at 3D): the game runs as before, but no 3D frame is drawn,
# which is most of the time a test takes with SwiftShader
if os.environ.get('KYST_LITE') == '1':
    GAME = GAME_TUT + ',vis1#notut,no3d'
# KYST_MERKE=<flag>: one more flag in the address of every test that opens GAME (KYST_MERKE=folk2bad: the people bent on the processor,
# as on a device whose driver does not link their program); several with a comma
if os.environ.get('KYST_MERKE'):
    GAME = GAME + ',' + os.environ['KYST_MERKE']
# GAME3D_MIN (15.11.2026, testeffektiviseringen): the game as GAME, but without the parts of the 3D scene a test of logic does not look
# at: the trees, the wildlife and the hull's life, the wind turbines and lines, the shore's band, the rocks and breakers, the marinas and
# the near objects (#trees0, #life0, #vind0, #shore0, #rocks0, #marina0, #near0). Measured in SwiftShader 15.11.2026: 10-20 % less a
# frame. The sea (FFT and all) stays: it moves the boat. For the 3D tests that check motion, mooring, landing and the like, never for the
# tests of the graphics or a picture someone looks at (CLAUDE.md, «3D-tester tegner bare det de ser på»)
GAME3D_MIN = GAME + ',trees0,life0,vind0,shore0,rocks0,marina0,near0'
# the hand-drawn routes, in the national frame (km, UTM 33: x = (E + 250 km) / 1000, y = (8050 km - N) / 1000)
ROUTES = os.path.join(HERE, 'routes.json')
OUT = os.path.join(HERE, 'out')
os.makedirs(OUT, exist_ok=True)
os.chdir(OUT)


# wait_for_function under the game's Content-Security-Policy (L1e, 11.11.2026, build.mjs CSP_OF): Playwright checks the condition
# with eval inside the page, between its polls, and the policy has no 'unsafe-eval' (rightly), so every wait that did not hold at once
# ended in «EvalError: Evaluating a string as JavaScript violates the following Content Security Policy directive» (boottest, the first
# run under the policy). evaluate goes through the debugger and is let through, so the wait is done here, with evaluate every 100 ms
# (or `polling` ms). As Playwright's own: it returns the handle of the value, an error in the condition stops it, a page that is on its
# way to another document is waited for, and the time-out is the page's default (30 s, or what set_default_timeout said).
def _csp_wait():
    import asyncio, time
    from playwright.async_api import Page, Error, TimeoutError
    if getattr(Page.wait_for_function, '_dsb', False): return
    async def wait_for_function(self, expression, *, arg=None, timeout=None, polling=None):
        if timeout is None:
            try: timeout = self._impl_obj._timeout_settings.timeout()
            except Exception: timeout = 30000
        end = time.monotonic() + timeout / 1000 if timeout else None
        step = polling / 1000 if isinstance(polling, (int, float)) else 0.1
        while True:
            try:
                h = await self.evaluate_handle(expression, arg)
                if await h.evaluate('v => !!v'): return h
                await h.dispose()
            except Error as e:
                if isinstance(e, TimeoutError) or not any(w in str(e) for w in ('context was destroyed', 'navigation', 'Cannot find context', 'Target page, context or browser has been closed')) or 'has been closed' in str(e): raise
            if end and time.monotonic() > end: raise TimeoutError('Page.wait_for_function: Timeout %dms exceeded.' % timeout)
            await asyncio.sleep(step)
    wait_for_function._dsb = True
    Page.wait_for_function = wait_for_function
try: _csp_wait()
except ImportError: pass


# No test talks to the live servers (15.11.2026): at start the game asks the production Supabase for the server's minute (rpc/sp_now),
# and its error list and events go there too, so a test depended on the network and could leave its errors in the real list. Every
# request to a *.supabase.co host is aborted, in every context a test opens, before its first page load; the game plays on as it does
# offline. The tests that play the cloud stub their own fake host (https://sb.test), which this leaves alone. KYST_NETT=1 lets them through.
def _no_live():
    import re
    from playwright.async_api import Page, BrowserContext
    if getattr(Page.goto, '_dsb', False) or os.environ.get('KYST_NETT') == '1': return
    LIVE = re.compile(r'^https?://[^/]*\.supabase\.co(/|$)')
    async def guard(ctx):
        if not getattr(ctx, '_dsb_live', False):
            ctx._dsb_live = True
            await ctx.route(LIVE, lambda route: route.abort())
    goto0, reload0 = Page.goto, Page.reload
    async def goto(self, url, **kw):
        await guard(self.context); return await goto0(self, url, **kw)
    async def reload(self, **kw):
        await guard(self.context); return await reload0(self, **kw)
    goto._dsb = True
    Page.goto, Page.reload = goto, reload
try: _no_live()
except ImportError: pass


# A screenshot gets at least SHOT_MIN, times KYST_TIDSFAKTOR (27.11.2026). In the regression on GitHub's machines (regresjon.yml, the
# night to Monday 23.11.2026) nine tests ended the same way, twice each, «Page.screenshot: Timeout … exceeded», the call log ending in
# «fonts loaded»: aurorashot, skoddeshot, deckshot, workshot, brotest, h2dshot and camtest on the page's default of 120 s (boot),
# vessel3d on its own default of 120 s and ultratest on the 120 s it gives each picture. The tests that give their pictures 300 s
# themselves (sunshot, kaishot, wetshot, havnshot and more) were green on the same machines that night. SwiftShader draws on the CPU, a
# picture waits for a frame, and those machines draw slower than the sessions' (KYST_TIDSFAKTOR, which until now only tests/run.py read,
# for the limit of a whole test). A picture's limit is no check: a limit a test sets higher stands, 0 (no limit) stays 0, and a picture
# that hangs is still stopped, by this limit and by run.py's for the whole test.
SHOT_MIN = 300000
TIDSFAKTOR = float(os.environ.get('KYST_TIDSFAKTOR') or 1)
def shot_limit(given, default, factor=TIDSFAKTOR):
    """The time-out in ms of a screenshot: what the test gave (None: the page's default), but at least SHOT_MIN × factor."""
    t = default if given is None else given
    return 0 if t == 0 else max(t, SHOT_MIN * factor)
def _shot_time():
    from playwright.async_api import Page
    if getattr(Page.screenshot, '_dsb', False): return
    shot0 = Page.screenshot
    async def screenshot(self, **kw):
        try: d = self._impl_obj._timeout_settings.timeout()
        except Exception: d = 30000
        kw['timeout'] = shot_limit(kw.get('timeout'), d)
        return await shot0(self, **kw)
    screenshot._dsb = True
    Page.screenshot = screenshot
try: _shot_time()
except ImportError: pass


# The software renderer the 3D tests draw with, chosen in one place (#405, 20.12.2026). Every test that draws 3D starts the browser
# with SwiftShader's flags of its own; with KYST_GL=mesa those flags are swapped, as the browser starts, for ANGLE on Mesa's llvmpipe
# through EGL (no X display). Measured on eight 3D tests on four threads: 2 057 s with SwiftShader, 809 s with Mesa, the same answers
# (docs/systemer/testing.md). The game treats the two alike (GFX.soft in view3d/24-cinema.js). Without KYST_GL nothing here changes
# anything: the default is SwiftShader, exactly as each test asks for it (or, for the six that ask for nothing, the browser's own). With KYST_GL set (to either) the test's log also gets one
# line with the renderer the browser really got, and a FEIL line when it is not the one asked for, so a silent fall back is red.
GL_FLAGS = {'swiftshader':['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'], 'mesa':['--use-angle=gl-egl', '--ignore-gpu-blocklist']}
GL_SAYS = {'swiftshader':'SwiftShader', 'mesa':'llvmpipe'}
GL = os.environ.get('KYST_GL') or ''
if GL and GL not in GL_FLAGS: raise SystemExit('KYST_GL=%s: ukjent, bruk %s' % (GL, ' eller '.join(sorted(GL_FLAGS))))
# A test that draws 3D: every test but those tests/run.py starts with KYST_LITE=1 (also one run by hand, without the runner). Six
# of the 108 start the browser without flags of their own (saytest, chunkstart, krengtest, fotgli, folk2fall, lastebar) and drew
# with the browser's own fall back, SwiftShader, whatever KYST_GL said (Jonas on PR #889, 21.12.2026)
GL_D3 = os.environ.get('KYST_LITE') != '1'
def gl_asks(args):
    """True when the arguments ask for a renderer themselves."""
    return any(a.startswith(('--use-angle=', '--use-gl=')) for a in (args or []))
def gl_args(args, gl, d3=False):
    """The browser's arguments with the renderer's flags swapped for gl's: for a test that asked for a software renderer itself,
    and for a test that draws 3D (d3) whatever it asked for. A test without 3D that asked for none keeps it so. The other
    arguments stay, in their order."""
    args = list(args or [])
    if not gl or not (d3 or gl_asks(args)): return args
    own = [a for a in args if a.startswith(('--use-angle=', '--use-gl=')) or a in ('--enable-unsafe-swiftshader', '--ignore-gpu-blocklist')]
    return [a for a in args if a not in own] + GL_FLAGS[gl]
if GL == 'mesa':
    # (before Playwright starts its driver, which the browser inherits the environment from: the CPU, not a graphics card the
    # machine happens to have, and Mesa's EGL where another vendor's is installed beside it)
    os.environ.setdefault('LIBGL_ALWAYS_SOFTWARE', '1'); os.environ.setdefault('GALLIUM_DRIVER', 'llvmpipe')
    _mesa_egl = '/usr/share/glvnd/egl_vendor.d/50_mesa.json'
    if os.path.isfile(_mesa_egl): os.environ.setdefault('__EGL_VENDOR_LIBRARY_FILENAMES', _mesa_egl)
GL_ASK = """() => { const g = document.createElement('canvas').getContext('webgl2') || document.createElement('canvas').getContext('webgl'); if (!g) return '';
  const e = g.getExtension('WEBGL_debug_renderer_info'); return String(g.getParameter(e ? e.UNMASKED_RENDERER_WEBGL : g.RENDERER)); }"""
def _gl_launch():
    from playwright.async_api import BrowserType
    if getattr(BrowserType.launch, '_dsb', False): return
    launch0 = BrowserType.launch
    async def launch(self, **kw):
        asked = kw.get('args')
        kw['args'] = gl_args(asked, GL, GL_D3)
        br = await launch0(self, **kw)
        if GL_D3 or gl_asks(asked):   # (every browser whose renderer was chosen here is asked what it got)
            ctx = await br.new_context(); pg = await ctx.new_page()
            try: got = await pg.evaluate(GL_ASK)
            except Exception as e: got = 'ukjent: ' + str(e)[:80]
            await ctx.close()
            print(('   gl: ' if GL_SAYS[GL].lower() in got.lower() else 'FEIL gl: ba om %s, fikk ' % GL) + (got or 'ingen WebGL'), flush=True)
        return br
    launch._dsb = True
    BrowserType.launch = launch
if GL:
    try: _gl_launch()
    except ImportError: pass


# The ocean fleet's five types (VESSELS cls 'hav'): their models are fetched when asked for (npc:false, ui/11-boot.js askOnly; 24.12.2026)
HAV = ('snokrabbe', 'autoliner', 'bunntral', 'pelagisk', 'ringnot38')


async def models(pg, *types):
    """Ask for these boats' own models and wait till they are in: a test that puts a boat of such a type in the game itself, and reads her
    model or her deck at once, would else see the stand-in the page has until her model comes."""
    await pg.evaluate("ts => Promise.all(ts.map(t => glbWant(t)))", list(types))


def autonav2_js(js):
    """A test's own JS as the new Autonav needs it: one that plays the minutes in one go waits after each of them while a way is being searched. None: nothing in it plays any."""
    import re
    if not isinstance(js, str) or not re.search(r'\bstep\(\);|\bplayMinutes\(|\bdepart\(\);', js): return None
    t = re.sub(r'(?<![.\w])step\(\);', '{ step(); if (AN2VENT.on()) await AN2VENT.wait(); }', js)
    t = re.sub(r'(?<![.\w])depart\(\);', '{ if (!depart() && AN2VENT.on()){ await AN2VENT.wait(); depart(); } }', t)
    t = re.sub(r'(?<![.\w])(?:await )?playMinutes\(', 'await AN2VENT.play(', t)
    t = re.sub(r'if \(!simAreaReady\(\)\)\s*\{', 'if (!simAreaReady() || AN2VENT.on()){ await AN2VENT.wait();', t)
    return re.sub(r'^(\s*\(?\s*)(?!async\b)((?:\([^()]*\)|\w+)\s*=>)', r'\1async \2', t, count=1)

async def autonav2_wait(pg):
    """KYST_MERKE=autonav2 (steg 146): her way is searched in the pauses between the frames while she lies waiting, and the time away waits for it (06d-plan-felles.js drWaiting).
    A test that plays the minutes in one go leaves no pause, and she never goes: so it waits as the game does. Where the JS cannot wait (the minutes in a plain
    function of its own, a SyntaxError before anything has run) it runs as it stands. (DYN.on off after it: the frames meanwhile took the boat over, and the minutes would not move her.)"""
    if getattr(pg, '_an2', False): return
    pg._an2 = True; plain = pg.evaluate
    src = """(() => { window.AN2VENT = {on:() => styrWaiting() || drWaiting(), wait:async () => { for (const t0 = Date.now(); AN2VENT.on() && Date.now() - t0 < 20000;) await new Promise(r => setTimeout(r, 4)); DYN.on = false; },
      play:async (n, ...a) => { let k = 0; for (let i = 0; i < n; i++){ k += playMinutes(1, ...a); if (AN2VENT.on()) await AN2VENT.wait(); } return k; } }; })()"""
    await pg.add_init_script(src); await plain(src)   # (and on a page a test loads again)
    async def evaluate(js, *a, **k):
        t = autonav2_js(js)
        if t is not None:
            try: return await plain(t, *a, **k)
            except Exception as e:
                if 'SyntaxError' not in str(e): raise
                print('(autonav2: the minutes are played in one go here, with no wait for her way)')
        return await plain(js, *a, **k)
    pg.evaluate = evaluate

async def boot(pg, url=None):
    """Open the game and press «Start» on the first screen. It waits for the page and the start, not for fixed pauses."""
    # the software GPU of the test machine draws only a few 3D frames a second (05.10.2026): a screenshot or a wait without its own
    # limit gets 120 s instead of Playwright's 30
    pg.set_default_timeout(120000)
    await pg.goto(url or GAME)
    await pg.wait_for_selector('#obGo', state='visible', timeout=90000)
    await pg.click('#obGo')
    await pg.wait_for_function("S.intro === true && document.getElementById('modal').hidden", timeout=30000)
    if 'autonav2' in os.environ.get('KYST_MERKE', ''): await autonav2_wait(pg)
