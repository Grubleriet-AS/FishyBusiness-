"""Own experiment for PR #877 (independent of tests/unit/swcrawler.test.mjs): the built PWA page, with and without the fix, in a real
Chromium, with a stand-in for the cloud that records what the game sends to tm_error. Synthetic data only.
usage: exp877.py <dist-dir> <label>"""
import asyncio, functools, http.server, json, sys, threading
from playwright.async_api import async_playwright

DIST, LABEL = sys.argv[1], sys.argv[2]


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


class Srv(http.server.ThreadingHTTPServer):
    def handle_error(self, request, client_address): pass


srv = Srv(('127.0.0.1', 0), functools.partial(Quiet, directory=DIST))
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d/' % srv.server_port
GAME = BASE + 'index.html#qfix,bw0,seed=1,ro0,vis1#notut,no3d'
CFG = {'hosts': ['127.0.0.1', 'localhost'], 'supabaseUrl': 'https://sb.test', 'supabaseAnon': 'anon_test', 'workosClientId': 'client_test'}
CLOUD = """window.DSB_CLOUD = %s;
window.DSB_AUTHKIT = {createClient: async () => ({getUser: () => ({id:'user_test', email:'spiller@test.no'}), getAccessToken: async () => 'tok_test',
  signIn: () => {}, signUp: () => {}, signOut: () => {}})};""" % json.dumps(CFG)

# Google's renderer: the stack in production is «at wrsParams.serviceWorkers.navigator.serviceWorker.register (<anonymous>:13:648)».
# V8 names an anonymous function after the expression it is assigned in; this stand-in is written so the engine itself makes that name.
WRS = """(() => { const wrsParams = window.wrsParams = {serviceWorkers:false};
  if (navigator.serviceWorker) wrsParams.serviceWorkers || (navigator.serviceWorker.register = function(){ return Promise.reject(new Error('Rejected')); });
})();"""
# the second sender found in production (20 of 96 in 14 days): «at ServiceWorkerContainer.<anonymous> (<anonymous>:570:453)
# at ServiceWorkerContainer.register (<anonymous>:362:195)», on real-looking devices
SWC = """(() => { const wrap = f => function(){ return f.apply(this, arguments); };
  ServiceWorkerContainer.prototype.register = wrap(function(){ return Promise.reject(new Error('Rejected')); });
})();"""
REJ_UNDEF = "navigator.serviceWorker.register = () => Promise.reject(undefined);"
REJ_STR = "navigator.serviceWorker.register = () => Promise.reject('Rejected wrsParams.x');"
# a rejection with an Error that has no stack at all
REJ_NOSTACK = "navigator.serviceWorker.register = () => { const e = new Error('Uten stakk'); delete e.stack; Object.defineProperty(e, 'stack', {value:undefined}); return Promise.reject(e); };"

results = []


def check(ok, what, extra=''):
    results.append(ok)
    print(('OK  ' if ok else 'FEIL') + ' [' + LABEL + '] ' + what + (('  ' + json.dumps(extra, ensure_ascii=False, default=str)[:700]) if extra != '' else ''))


async def scenario(br, name, init=None, sw_route=None, after=None, wait_sw=False):
    ctx = await br.new_context(viewport={'width': 1100, 'height': 760}); pg = await ctx.new_page()
    calls, warns, perr = [], [], []
    pg.on('console', lambda m: warns.append(m.text[:200]) if m.type == 'warning' and m.text.startswith('sw') else None)
    pg.on('pageerror', lambda e: perr.append(str(e)[:200]))
    await pg.add_init_script(CLOUD)
    if init: await pg.add_init_script(init)

    async def handle(route):
        req = route.request; fn = req.url.rsplit('/', 1)[-1]
        try: body = json.loads(req.post_data or '{}')
        except Exception: body = {}
        calls.append((fn, body))
        r = {'tm_hello': {'consent': True, 'owned': []}, 'save_get': 'null', 'save_put2': {'ok': True, 'saved_at': '2026-11-02T10:00:00+00:00'}}.get(fn, 404 if fn in ('save_put3', 'save_head', 'save_put4', 'save_claim', 'save_beat') else '')
        if r == 404: return await route.fulfill(status=404, content_type='application/json', body='{"code":"PGRST202"}')
        await route.fulfill(status=200, content_type='application/json', body=r if isinstance(r, str) else json.dumps(r))
    await pg.route('https://sb.test/**', handle)
    if sw_route: await ctx.route('**/sw.js', sw_route)
    pg.set_default_timeout(120000)
    await pg.goto(GAME)
    await pg.wait_for_selector('#obGo', state='visible', timeout=90000)
    await pg.click('#obGo')
    for _ in range(600):
        if await pg.evaluate("typeof ERR !== 'undefined' && ERR.ready"): break
        await pg.wait_for_timeout(100)
    extra = None
    if after: extra = await after(pg)
    if wait_sw:
        try: extra = await asyncio.wait_for(pg.evaluate("navigator.serviceWorker.ready.then(r => !!r.active)"), 30)
        except Exception as e: extra = 'no sw: ' + str(e)[:80]
    await pg.wait_for_timeout(2500)
    errs = [c[1] for c in calls if c[0] == 'tm_error']
    await ctx.close()
    return errs, warns, extra, perr


async def main():
    fixed = LABEL != 'uten'
    async with async_playwright() as p:
        br = await p.chromium.launch()
        sw = lambda errs: [e for e in errs if e.get('msg', '').startswith('sw ')]

        # A. Google's renderer
        errs, warns, _, _ = await scenario(br, 'wrs', WRS)
        s = sw(errs)
        if fixed: check(len(s) == 0 and not warns, 'A  Googles gjengiver (wrsParams): ingenting sendes som spillets feil', {'sendt': s, 'warn': warns})
        else: check(len(s) == 1 and 'wrsParams.serviceWorkers.navigator.serviceWorker.register' in s[0]['stack'], 'A  Googles gjengiver (wrsParams): feilen gjenskapt, sendes som «sw Error: Rejected» med samme stakk som i produksjon', s)

        # B. the second sender (ServiceWorkerContainer patched by an injected script)
        errs, warns, _, _ = await scenario(br, 'swc', SWC)
        s = sw(errs)
        check(len(s) == 1 and 'ServiceWorkerContainer' in s[0]['stack'] and 'wrsParams' not in s[0]['stack'], 'B  den andre avsenderen (ServiceWorkerContainer.register byttet ut): sendes fortsatt', s)

        # C. a real failure: sw.js answers 404
        async def r404(route): await route.fulfill(status=404, content_type='text/plain', body='nope')
        errs, warns, _, _ = await scenario(br, '404', None, r404)
        s = sw(errs)
        check(len(s) == 1 and 'Failed to register' in s[0]['msg'], 'C  ekte feil: sw.js svarer 404, nettleserens egen TypeError sendes', s)

        # D. a real failure: sw.js does not parse
        async def rbad(route): await route.fulfill(status=200, content_type='text/javascript', body='this is not ( javascript')
        errs, warns, _, _ = await scenario(br, 'syntax', None, rbad)
        s = sw(errs)
        check(len(s) == 1 and 'ServiceWorker' in s[0]['msg'], 'D  ekte feil: sw.js kan ikke tolkes, nettleserens feil sendes', s)

        # D2. a real failure: sw.js is redirected (SecurityError)
        async def rredir(route): await route.fulfill(status=302, headers={'location': BASE + 'version.json'}, body='')
        errs, warns, _, _ = await scenario(br, 'redir', None, rredir)
        s = sw(errs)
        check(len(s) == 1, 'D2 ekte feil: sw.js blir omdirigert (SecurityError), sendes', s)

        # E. the registration works: nothing sent, the worker becomes active
        errs, warns, act, _ = await scenario(br, 'ok', None, None, None, True)
        check(len(sw(errs)) == 0 and act is True and not warns, 'E  vanlig start: service workeren registreres og blir aktiv, ingen sw-feil', {'sw': sw(errs), 'active': act, 'warn': warns, 'alle': [e['msg'][:80] for e in errs]})

        # F. a player's other errors, with the registration working
        async def faults(pg):
            await pg.evaluate("""() => {
              setTimeout(() => { throw new Error('exp877 kastet feil'); }, 0);
              Promise.reject(new Error('exp877 avvist løfte'));
              console.error('exp877 console.error', new Error('inni'));
              console.warn('exp877 warn', new Error('fra en catch i spillet'));
              // an error of the game's own whose stack happens to hold the name: only the registration's catch looks for it
              const e = new Error('exp877 warn med navnet'); e.stack = 'Error: x\\n    at wrsParams.noe (' + location.href.split('#')[0] + ':100:1)'; console.warn('exp877 navn', e);
            }""")
            await pg.wait_for_timeout(1500)
        errs, warns, _, _ = await scenario(br, 'faults', None, None, faults)
        got = [e['msg'] for e in errs]
        want = ['exp877 kastet feil', 'exp877 avvist løfte', 'exp877 console.error', 'exp877 warn Error: fra en catch i spillet', 'exp877 navn Error: exp877 warn med navnet']
        miss = [w for w in want if not any(w in g for g in got)]
        check(not miss, 'F  ekte spillerfeil (kastet, avvist løfte, console.error, console.warn med Error, også med «wrsParams.» i stakken utenfor registreringen): alle fem sendes', {'mangler': miss, 'sendt': got})

        # F2. the same faults at Google's renderer are still sent (only the registration's refusal is left out)
        errs, warns, _, _ = await scenario(br, 'wrs+faults', WRS, None, faults)
        got = [e['msg'] for e in errs]
        miss = [w for w in want if not any(w in g for g in got)]
        check(not miss and (len(sw(errs)) == 0) == fixed, 'F2 hos Googles gjengiver sendes de samme fem feilene fortsatt; bare avvisningen av registreringen er borte med rettingen', {'mangler': miss, 'sw': [e['msg'] for e in sw(errs)]})

        # G. rejections that are not an Error, or have no stack: as before the fix
        errs, warns, _, perr = await scenario(br, 'undef', REJ_UNDEF)
        check(len(sw(errs)) == 0 and len(warns) == 1 and not perr, 'G1 avvist med undefined: advarsel i konsollen, ingen rapport (som før), ingen ny feil fra catch-en', {'sw': sw(errs), 'warn': warns, 'perr': perr})
        errs, warns, _, perr = await scenario(br, 'str', REJ_STR)
        check(len(sw(errs)) == 0 and len(warns) == 1 and not perr, 'G2 avvist med en tekst som har «wrsParams.» i seg: advarsel, ingen rapport (som før)', {'sw': sw(errs), 'warn': warns, 'perr': perr})
        errs, warns, _, perr = await scenario(br, 'nostack', REJ_NOSTACK)
        s = sw(errs)
        check(len(s) == 1 and 'Uten stakk' in s[0]['msg'] and not perr, 'G3 avvist med en Error uten stakk: sendes', {'sw': s, 'perr': perr})
        await br.close()
    print('SUM [%s] %d OK, %d FEIL' % (LABEL, sum(1 for r in results if r), sum(1 for r in results if not r)))

asyncio.run(main())
