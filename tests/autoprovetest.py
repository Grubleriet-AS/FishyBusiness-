"""The trial of a build where it is served (tools/release/autoprove.py), tried here as the workflow uses it (steg 225, 11.12.2026): the
build under /auto/ on a host that is not this machine's own name, so the game takes no test flag from the address («#notut» counts on
localhost only, ui/08-actions.js) and shows a new player's first screens. From 22.11.2026 to 11.12.2026 every trial on
test.detstorebla.no/auto/ stopped there, waiting for «Ta over båten» behind Father's letter, and no test said so: the tests all run on
127.0.0.1, where the flag works.

1. the build (KYST_DIST, else dist/) served under /auto/ and nowhere else: the trial gets through, the clock steps, no page error;
2. the same with the data files gone (data/ and map/ answer 404): the trial stops and says where. It is not made kinder to get green.

Prints OK or FEIL per check."""
import asyncio, functools, http.server, json, os, sys, threading

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'tools', 'release'))
DIST = os.path.abspath(os.environ.get('KYST_DIST') or os.path.join(HERE, '..', 'dist'))   # (before _env moves to tests/out: KYST_DIST may be relative)
import _env   # (the tests' guards, and the working directory tests/out)
import autoprove

HOST = 'auto.dsb.test'
ok = lambda c: 'OK  ' if c else 'FEIL'


class Under(http.server.SimpleHTTPRequestHandler):
    """dist/ at /auto/ and nothing at any other path, as Caddy's block for test.<domain>/auto/* serves it."""
    gone = ()
    def log_message(self, *a): pass
    def translate_path(self, path):
        p = path.split('?', 1)[0].split('#', 1)[0]
        if not p.startswith('/auto/') or any(p.startswith('/auto/' + g) for g in self.gone): return os.path.join(DIST, '__nothing_here__')
        return super().translate_path(p[len('/auto'):])


def serve(gone=()):
    srv = _env._Srv(('127.0.0.1', 0), functools.partial(type('U', (Under,), {'gone': tuple(gone)}), directory=DIST))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def args(port):
    # the name goes to this machine (past a proxy, where the machine has one), and the page is a secure context as on https (the
    # service worker, crypto.subtle)
    return ['--host-resolver-rules=MAP %s 127.0.0.1' % HOST, '--proxy-bypass-list=' + HOST, '--unsafely-treat-insecure-origin-as-secure=http://%s:%d' % (HOST, port)]


async def main():
    srv = serve(); base = 'http://%s:%d/auto/' % (HOST, srv.server_port)
    r = await autoprove.start(base, args(srv.server_port))
    print(json.dumps(r, ensure_ascii=False)[:600])
    print(ok(not r['stopped']), 'under /auto/ on a host that is not localhost the trial gets through a new player\'s first screens', r['stopped'] or '')
    print(ok(r['t0'] is not None and r['t1'] is not None and r['t1'] > r['t0'] and not r['errs']), 'the clock steps there and the page has no error', [r['t0'], r['t1'], r['errs']])
    srv.shutdown()

    # a build that cannot start is still stopped: the limits are a tenth here, so the check does not take the minutes the real one may
    srv = serve(gone=('data/', 'map/')); base = 'http://%s:%d/auto/' % (HOST, srv.server_port)
    steps = autoprove.STEPS; autoprove.STEPS = [(n, s, ms // 6) for n, s, ms in steps]
    try: r = await autoprove.start(base, args(srv.server_port))
    finally: autoprove.STEPS = steps
    print(json.dumps(r, ensure_ascii=False)[:600])
    print(ok(bool(r['stopped']) or bool(r['errs'])), 'a build with its data files gone is stopped, and the trial says where', r['stopped'] or r['errs'])
    srv.shutdown()

asyncio.run(main())
