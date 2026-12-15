"""The service worker's install on a weak connection (klynge:d95debbe, 08.12.2026): one dropped request while the worker filled its
cache made the whole install fail (Cache.addAll), so the app stayed without a worker and the next start tried again. Now the page and
the two manifests (what the game needs to open offline) must be there, each fetched until it comes (klynge:219b6b5d, 15.12.2026: three
tries in three seconds were too few for a connection that was gone a little longer; now six tries over about half a minute), and the
rest (the web manifest, the icons, './') is kept when it comes. It builds dist-pwa/ itself and serves it with a server that drops the connection (a network
error, no answer) for the requests it is told to, only those the worker makes (their Referer is sw.js; the page fetches the manifests too). Prints OK or FEIL."""
import os, socket, subprocess, threading, functools, http.server
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.environ['KYST_DIST'] = os.path.join(ROOT, 'dist-pwa')
os.environ['KYST_LITE'] = '1'     # (no 3D frame is drawn: the test looks only at the worker)
from _env import GAME
import asyncio
from playwright.async_api import async_playwright

DIST = os.path.join(ROOT, 'dist-pwa')
RULE = {'path': None, 'times': 0}     # drop the worker's requests for this path, this many times (-1: always)
SEEN = []


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass

    def do_GET(self):
        p = self.path.split('?')[0].split('#')[0]
        if (self.headers.get('Referer') or '').split('?')[0].endswith('/sw.js') and p == RULE['path'] and RULE['times'] != 0:
            SEEN.append(p)
            if RULE['times'] > 0: RULE['times'] -= 1
            self.close_connection = True
            try: self.connection.shutdown(socket.SHUT_RDWR)
            except OSError: pass
            return
        return super().do_GET()


class Srv(http.server.ThreadingHTTPServer):
    daemon_threads = True
    def handle_error(self, request, client_address): pass


def check(ok, what, extra=''):
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + str(extra)) if extra else ''))


STATE = """async () => {
  const reg = await navigator.serviceWorker.getRegistration();
  const page = (await caches.keys()).filter(k => k.startsWith('kyst-page-'));
  const keys = page.length ? (await (await caches.open(page[0])).keys()).map(q => new URL(q.url).pathname) : [];
  return {active: !!(reg && reg.active), installing: !!(reg && reg.installing), keys};
}"""


async def scenario(b, base, path, times, wait_ms):
    RULE['path'], RULE['times'] = path, times; del SEEN[:]
    ctx = await b.new_context(viewport={'width': 1100, 'height': 760}); pg = await ctx.new_page()
    await pg.goto(base + GAME[GAME.index('#'):], wait_until='load', timeout=120000)
    st = None
    for _ in range(wait_ms // 500):
        st = await pg.evaluate(STATE)
        if st['active']: break
        await pg.wait_for_timeout(500)
    await ctx.close()
    return st, len(SEEN)


async def main():
    env = dict(os.environ, KYST_PWA='1'); env.pop('KYST_DIST', None)
    r = subprocess.run(['node', 'build.mjs'], cwd=ROOT, env=env, capture_output=True, text=True)
    check(r.returncode == 0 and os.path.exists(os.path.join(DIST, 'sw.js')), 'dist-pwa/ bygges med KYST_PWA=1', r.stdout.strip().splitlines()[-1:] or r.stderr[-300:])
    srv = Srv(('127.0.0.1', 0), functools.partial(H, directory=DIST))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = 'http://127.0.0.1:%d/' % srv.server_port
    async with async_playwright() as p:
        b = await p.chromium.launch()
        need = ['/index.html', '/map/manifest.json', '/data/manifest.json']
        st, n = await scenario(b, base, '/icon-512.png', -1, 30000)
        check(st['active'] and all(k in st['keys'] for k in need) and n > 0, 'et ikon som ikke kommer, stopper ikke installasjonen; siden og manifestene ligger i mellomlageret', (st, n))
        st, n = await scenario(b, base, '/map/manifest.json', 1, 30000)
        check(st['active'] and all(k in st['keys'] for k in need) and n == 1, 'ett tapt kall etter kartmanifestet prøves igjen, og installasjonen går', (st, n))
        st, n = await scenario(b, base, '/index.html', 4, 40000)
        check(st['active'] and all(k in st['keys'] for k in need) and n == 4, 'siden som faller bort fire ganger på rad (et nett som er borte i over ti sekunder), prøves igjen, og installasjonen går', (st, n))
        st, n = await scenario(b, base, '/data/manifest.json', -1, 45000)
        check(not st['active'] and not st['keys'] and n >= 1, 'uten datamanifestet blir ingen arbeider aktiv (det spillet trenger uten nett, må være med)', (st, n))
        await b.close()
    srv.shutdown()


asyncio.run(main())
