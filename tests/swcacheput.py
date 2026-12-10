"""The service worker's page cache on a connection that breaks mid-answer (klynge:81601e68, 09.12.2026): a file that comes from the net
first (the page, the manifests, anything not a map pack or a data file) is kept in the cache with Cache.put while the page reads it. When
the connection broke after the headers, the put failed with a NetworkError nobody caught, and the worker's error trap sent it as an error
of the game. The cache is best effort: the page has its answer (or its own error), and the next fetch tries again. It builds dist-pwa/
itself and serves it with a server that, for one path, sends the headers and a few bytes of a longer body and closes. Prints OK or FEIL."""
import os, socket, subprocess, threading, functools, http.server
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.environ['KYST_DIST'] = os.path.join(ROOT, 'dist-pwa')
os.environ['KYST_LITE'] = '1'     # (no 3D frame is drawn: the test looks only at the worker)
from _env import GAME, boot
import asyncio
from playwright.async_api import async_playwright

DIST = os.path.join(ROOT, 'dist-pwa')
CUT = '/cut.json'     # the path whose answer breaks off after the headers
SEEN = []


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass

    def do_GET(self):
        if self.path.split('?')[0].split('#')[0] == CUT:
            SEEN.append(CUT)
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Content-Length', '200000')
            self.end_headers()
            self.wfile.write(b'{"a":"' + b'x' * 64); self.wfile.flush()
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


async def main():
    env = dict(os.environ, KYST_PWA='1'); env.pop('KYST_DIST', None)
    r = subprocess.run(['node', 'build.mjs'], cwd=ROOT, env=env, capture_output=True, text=True)
    check(r.returncode == 0 and os.path.exists(os.path.join(DIST, 'sw.js')), 'dist-pwa/ bygges med KYST_PWA=1', r.stdout.strip().splitlines()[-1:] or r.stderr[-300:])
    srv = Srv(('127.0.0.1', 0), functools.partial(H, directory=DIST))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = 'http://127.0.0.1:%d/' % srv.server_port
    async with async_playwright() as p:
        b = await p.chromium.launch()
        ctx = await b.new_context(viewport={'width': 1100, 'height': 760}); pg = await ctx.new_page()
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg, base + GAME[GAME.index('#'):])
        ctl = await pg.wait_for_function("!!(navigator.serviceWorker && navigator.serviceWorker.controller)", timeout=60000)
        check(bool(ctl), 'arbeideren styrer siden')
        # what the worker reports, caught as the game's own listener (ui/10f-cloud.js) would get it
        await pg.evaluate("() => { window.__swErrs = []; navigator.serviceWorker.addEventListener('message', e => { if (e.data && Array.isArray(e.data.dsbErr)) for (const q of e.data.dsbErr) window.__swErrs.push(q.msg); }); }")
        got = await pg.evaluate("() => fetch('cut.json').then(r => r.text()).then(() => 'body', x => 'error: ' + x.name)")
        await pg.wait_for_timeout(2500)
        await pg.evaluate("() => navigator.serviceWorker.controller.postMessage({dsbErrPull:1})")
        await pg.wait_for_timeout(1500)
        sw = await pg.evaluate("() => window.__swErrs")
        check(len(SEEN) >= 1, 'svaret som brytes, gikk gjennom arbeideren til tjeneren', (len(SEEN), got))
        put = [m for m in sw if 'put' in m.lower() or 'networkerror' in m.lower()]
        check(not put, 'et brutt svar gir ingen feil fra Cache.put i arbeiderens feilfelle', put)
        # the worker still answers: the data manifest comes from the net first, and is in the page cache after
        man = await pg.evaluate("() => fetch('data/manifest.json').then(r => r.ok).catch(() => false)")
        check(man, 'arbeideren svarer fortsatt etter det brutte svaret')
        check(not errs, 'sidefeil', errs)
        await ctx.close(); await b.close()
    srv.shutdown()


asyncio.run(main())
