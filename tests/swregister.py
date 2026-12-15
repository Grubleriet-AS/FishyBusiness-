"""The service worker's registration refused by the browser (klynge:c00449ac, 15.12.2026): a browser that will not have a worker for
the page (a plain Error «Rejected», a SecurityError when its site data is blocked, an InvalidStateError while the page goes away)
rejects navigator.serviceWorker.register before it has fetched sw.js. The game plays on without the worker, nothing of ours failed,
and the error trap sent it on as «sw Error: Rejected», placed in view3d/25-controls.js (the registration's inline script is after
the last mapped file). Only a failure of the worker's own script (a TypeError: it could not be fetched or did not run) is told.
It builds dist-pwa/ itself, replaces register before the page runs, and records what reaches the error trap. Prints OK or FEIL."""
import os, subprocess, threading, functools, http.server
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.environ['KYST_DIST'] = os.path.join(ROOT, 'dist-pwa')
os.environ['KYST_LITE'] = '1'     # (no 3D frame is drawn: the test looks only at the registration)
from _env import GAME
import asyncio
from playwright.async_api import async_playwright

DIST = os.path.join(ROOT, 'dist-pwa')


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


class Srv(http.server.ThreadingHTTPServer):
    daemon_threads = True
    def handle_error(self, request, client_address): pass


def check(ok, what, extra=''):
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + str(extra)) if extra else ''))


# register rejects with the given error; what the error trap hands on (DSB_ERRTRAP.to, set by ui/10f-cloud.js) is recorded
INIT = """(() => {
  const make = %s;
  window.__got = [];
  try { navigator.serviceWorker.register = () => Promise.reject(make()); } catch (e){}
  let T;
  Object.defineProperty(window, 'DSB_ERRTRAP', {configurable:true, get(){ return T; }, set(v){
    T = v; let to = v.to;
    Object.defineProperty(v, 'to', {configurable:true, get(){ return to; }, set(f){ to = f && ((m, s, st, k) => { window.__got.push([String(m), String(s), String(k)]); return f(m, s, st, k); }); }});
  }});
})();"""


async def scenario(b, base, make):
    ctx = await b.new_context(viewport={'width': 1100, 'height': 760}); pg = await ctx.new_page()
    await pg.add_init_script(INIT % make)
    await pg.goto(base + GAME[GAME.index('#'):], wait_until='load', timeout=120000)
    await pg.wait_for_timeout(1500)
    got = await pg.evaluate("() => window.__got.filter(g => /^sw\\b/.test(g[0]))")
    await ctx.close()
    return got


async def main():
    env = dict(os.environ, KYST_PWA='1'); env.pop('KYST_DIST', None)
    r = subprocess.run(['node', 'build.mjs'], cwd=ROOT, env=env, capture_output=True, text=True)
    check(r.returncode == 0 and os.path.exists(os.path.join(DIST, 'sw.js')), 'dist-pwa/ bygges med KYST_PWA=1', r.stdout.strip().splitlines()[-1:] or r.stderr[-300:])
    srv = Srv(('127.0.0.1', 0), functools.partial(H, directory=DIST))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = 'http://127.0.0.1:%d/' % srv.server_port
    async with async_playwright() as p:
        b = await p.chromium.launch()
        got = await scenario(b, base, "() => new Error('Rejected')")
        check(not got, 'nettleseren sier nei til arbeideren (Error «Rejected»): ingen feil til feillista', got)
        got = await scenario(b, base, "() => new DOMException('The user denied permission to use Service Worker.', 'SecurityError')")
        check(not got, 'nettleseren sier nei (SecurityError, blokkerte nettstedsdata): ingen feil til feillista', got)
        got = await scenario(b, base, "() => new TypeError('Failed to register a ServiceWorker: ServiceWorker script evaluation failed')")
        check(len(got) == 1 and 'TypeError' in got[0][0], 'arbeiderens eget skript feiler (TypeError): feilen meldes fortsatt', got)
        await b.close()
    srv.shutdown()


asyncio.run(main())
