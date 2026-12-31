"""The service worker's install when the page breaks off midway (klynge:219b6b5d, 31.12.2026). «Cache.add() encountered a network error»
is what Chromium says when the answer began and its body broke off; a request that got no answer at all (tests/swinstall.py) says «Failed to
fetch». The page is by far the largest file the worker must have, and the browser goes on from where it broke (a Range request)
when the same file is asked for again, so each try gets further. Here the connection breaks four times on the way through index.html, as
a server with Range (Caddy) would see it: the worker must get there, and ask for the rest and not begin again. Prints OK or FEIL."""
import os, socket, tempfile, threading, functools, http.server
from _pwa import DIST, build
os.environ['KYST_LITE'] = '1'     # (no 3D frame is drawn: the test looks only at the worker)
from _env import GAME
import asyncio
from playwright.async_api import async_playwright

BREAKS = 4
SEEN = []     # (the first byte asked for, whether the answer broke off)


class H(http.server.SimpleHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'     # (the browser goes on from the middle only with a server that speaks 1.1 or later)

    def log_message(self, *a): pass

    def do_GET(self):
        p = self.path.split('?')[0].split('#')[0]
        if p != '/index.html' or not (self.headers.get('Referer') or '').split('?')[0].endswith('/sw.js'): return super().do_GET()
        with open(os.path.join(DIST, 'index.html'), 'rb') as f: body = f.read()
        n, rg = len(body), self.headers.get('Range')
        a, z = 0, n - 1
        if rg:
            x, y = rg.split('=')[1].split('-'); a = int(x); z = int(y) if y else n - 1
        self.send_response(206 if rg else 200)
        if rg: self.send_header('Content-Range', 'bytes %d-%d/%d' % (a, z, n))
        for k, v in (('ETag', '"%d"' % n), ('Accept-Ranges', 'bytes'), ('Cache-Control', 'no-cache'), ('Content-Type', 'text/html; charset=utf-8'), ('Content-Length', str(z - a + 1))): self.send_header(k, v)
        self.end_headers()
        piece = n // (BREAKS + 1) + 1
        cut = z - a + 1 > piece     # (the browser's own question for one byte, to see that the file is the same, is answered whole)
        if z > a: SEEN.append((a, cut))
        try: self.wfile.write(body[a:a + piece] if cut else body[a:z + 1]); self.wfile.flush()
        except OSError: return
        if cut:
            self.close_connection = True
            try: self.connection.shutdown(socket.SHUT_RDWR)
            except OSError: pass


class Srv(http.server.ThreadingHTTPServer):
    daemon_threads = True
    def handle_error(self, request, client_address): pass


def check(ok, what, extra=''):
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + str(extra)) if extra else ''))


STATE = """async () => {
  const reg = await navigator.serviceWorker.getRegistration(), page = (await caches.keys()).filter(k => k.startsWith('kyst-page-'));
  const hit = page.length ? await (await caches.open(page[0])).match('index.html') : null;
  return {active:!!(reg && reg.active), size:hit ? (await hit.arrayBuffer()).byteLength : 0};
}"""


async def main():
    build(check)
    srv = Srv(('127.0.0.1', 0), functools.partial(H, directory=DIST))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    async with async_playwright() as p:
        # A profile on disk, as a player has. _env.py keeps the tests from the live servers with a route, and a route turns the browser's
        # own HTTP cache off, where the half page is kept for the next try; here the hosts are blocked by name instead.
        prof = tempfile.TemporaryDirectory(prefix='dsb-swbrudd-', ignore_cleanup_errors=True)
        ctx = await p.chromium.launch_persistent_context(prof.name, viewport={'width': 1100, 'height': 760}, args=['--host-resolver-rules=MAP *.supabase.co ~NOTFOUND'])
        ctx._dsb_live = True; pg = await ctx.new_page()
        await pg.goto('http://127.0.0.1:%d/' % srv.server_port + GAME[GAME.index('#'):], wait_until='load', timeout=120000)
        st = None
        for _ in range(60):
            st = await pg.evaluate(STATE)
            if st['active']: break
            await pg.wait_for_timeout(500)
        cuts, full = sum(1 for s in SEEN if s[1]), os.path.getsize(os.path.join(DIST, 'index.html'))
        check(st['active'], 'siden brytes %d ganger underveis, og arbeideren blir likevel aktiv' % BREAKS, (st, SEEN))
        check(st['size'] == full, 'hele siden ligger i mellomlageret', (st['size'], full))
        check(cuts == BREAKS and all(SEEN[i][0] > SEEN[i - 1][0] for i in range(1, len(SEEN))), 'hvert forsøk fortsetter der det forrige brøt', SEEN)
        await ctx.close(); prof.cleanup()
    srv.shutdown()


asyncio.run(main())
