"""Startup measurement (#502, docs/planer/oppstart.md): a new player's start throttled as a phone, until Father's letter.

  python3 tools/oppstart/maal.py                      the local dist/, profile «treg», 3 runs
  python3 tools/oppstart/maal.py --profil god --runs 3 --modeller --json tmp/oppstart/x.json
  python3 tools/oppstart/maal.py --url https://test.detstorebla.no/   (a served edition; #nocloud is added)

Three starts per run, in one browser profile on disk: cold (a first visit), warm (the same edition again) and slipp (the
day after a release: the page new, the map and the models in the cache; local only). Each is a new game, so the letter
comes. Per start: the seconds to the letter as the game counts it (B3D.lt), the page's own stages (BOOTW.steps), the
bytes and requests, the main thread's script time, and with --modeller the seconds and bytes after the letter until
every model is in (MODELS.done), and with --tre-d through the letter and «Start her» at once until the models the 3D view
waits for are in (d3_models_s from «Start her», d3_kb after the letter). The medians are printed last; --json writes all of it.
Served locally as Caddy serves it: gzip, ETag and 304, HTTP/1.1, the hashed files cached for good.
"""
import argparse, asyncio, gzip, http.server, io, json, os, re, statistics, tempfile, threading, time
from playwright.async_api import async_playwright

# Chrome's own presets for a phone: «treg» is Lighthouse's slow 4G with a mid-range CPU, «god» a good 4G line
PROFILES = {
    'treg': {'down': 1.6e6, 'up': 0.75e6, 'rtt': 150, 'cpu': 4},
    'god': {'down': 20e6, 'up': 5e6, 'rtt': 40, 'cpu': 2},
    'fri': {'down': 0, 'up': 0, 'rtt': 0, 'cpu': 1},
}
IMMUTABLE = re.compile(r'^/(map/.+\.(bin|wasm)|data/.+\.bin|js/.+-[0-9a-f]{8,}\.js)$')
# cold: a first visit; warm: the same edition again; slipp: the day after a release, the page new and the rest in the cache
KINDS = ('cold', 'warm', 'slipp')
ARGS = ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']
TMP = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tmp', 'oppstart-profiler')
GZ_TYPES = ('.html', '.js', '.css', '.json', '.svg', '.webmanifest', '.txt')


def serve(root):
    cache = {}

    class H(http.server.SimpleHTTPRequestHandler):
        # (HTTP/1.1 as Caddy: Chrome keeps no page from an HTTP/1.0 answer, so every warm start fetched it whole)
        protocol_version = 'HTTP/1.1'
        def __init__(self, *a, **k): super().__init__(*a, directory=root, **k)
        def log_message(self, *a): pass

        def send_head(self):
            path = self.translate_path(self.path.split('?')[0].split('#')[0])
            if os.path.isdir(path): path = os.path.join(path, 'index.html')
            if 'gzip' not in (self.headers.get('Accept-Encoding') or '') or not os.path.isfile(path):
                return super().send_head()
            body = None
            if os.path.isfile(path + '.gz'): body = open(path + '.gz', 'rb').read()
            elif path.endswith(GZ_TYPES):
                key = (path, os.path.getmtime(path))
                if key not in cache: cache[key] = gzip.compress(open(path, 'rb').read(), 6)
                body = cache[key]
            if body is None: return super().send_head()
            tag = '"%x-%x"' % (int(os.path.getmtime(path)), len(body))
            if self.headers.get('If-None-Match') == tag:
                self.send_response(304); self.send_header('ETag', tag); self.send_header('Content-Length', '0'); self.end_headers(); return None
            self.send_response(200)
            self.send_header('Content-Type', self.guess_type(path)); self.send_header('Content-Encoding', 'gzip')
            self.send_header('Content-Length', str(len(body))); self.send_header('ETag', tag)
            # (as the Caddyfile: the files with their hash in the name for good, the rest asked again)
            self.send_header('Cache-Control', 'public, max-age=31536000, immutable' if IMMUTABLE.search(self.path) else 'no-cache')
            self.end_headers()
            return io.BytesIO(body)

    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return 'http://127.0.0.1:%d/' % srv.server_port


async def one(ctx, url, prof, letter_timeout, models=False, tre_d=False):
    pg = await ctx.new_page()
    cdp = await ctx.new_cdp_session(pg)
    await cdp.send('Network.enable')
    await cdp.send('Performance.enable')
    if prof['down']:
        await cdp.send('Network.emulateNetworkConditions', {'offline': False, 'latency': prof['rtt'],
                       'downloadThroughput': prof['down'] / 8, 'uploadThroughput': prof['up'] / 8})
    await cdp.send('Emulation.setCPUThrottlingRate', {'rate': prof['cpu']})
    net = {'bytes': 0, 'n': 0, 'stop': False}

    def done(e):
        if not net['stop']: net['bytes'] += e.get('encodedDataLength', 0); net['n'] += 1
    cdp.on('Network.loadingFinished', done)
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    # (a warm start is a new game with the files in the cache: the save of the run before is cleared, the HTTP cache kept)
    await cdp.send('Storage.clearDataForOrigin', {'origin': url.split('/index.html')[0], 'storageTypes': 'local_storage,indexeddb,cookies,websql'})
    t0 = time.monotonic()
    await pg.goto(url, wait_until='commit')
    # (the letter as the game counts it for first3d, ui/11-boot.js go3d: #letter, or the start place picker before it)
    await pg.wait_for_selector('#letter, #startPick', state='attached', timeout=letter_timeout * 1000)
    wall = time.monotonic() - t0
    net['stop'] = True
    r = await pg.evaluate("""(() => { const n = performance.getEntriesByType('navigation')[0];
      return {letter: performance.now() / 1000, lt: typeof B3D !== 'undefined' && B3D.lt ? B3D.lt / 1000 : null, pick: !!document.getElementById('startPick'), html: n ? n.responseEnd / 1000 : null, dcl: n ? n.domContentLoadedEventEnd / 1000 : null,
        steps: (typeof BOOTW !== 'undefined' && BOOTW.steps) || null, stage: (typeof BOOTW !== 'undefined' && BOOTW.stage) || null}; })()""")
    m = {x['name']: x['value'] for x in (await cdp.send('Performance.getMetrics'))['metrics']}
    # --modeller: how long after the letter until every model is in (MODELS.done, ui/11-boot.js), which the 3D view waits for
    models_s = models_kb = None
    if models:
        b0 = net['bytes']; net['stop'] = False
        await pg.wait_for_function('typeof MODELS !== "undefined" && MODELS.done', timeout=letter_timeout * 1000, polling=250)
        models_s = round(await pg.evaluate('performance.now() / 1000') - r['letter'], 1); models_kb = round((net['bytes'] - b0) / 1024); net['stop'] = True
    # --tre-d: through the letter and the start place at once, as a player in a hurry, until the models the 3D view waits for are in (O0):
    # d3_models_s from «Start her» (B3D.ask, ui/11-boot.js modelsReady), d3_kb what came after the letter
    d3 = {}
    if tre_d:
        b0 = net['bytes']; net['stop'] = False
        await pg.wait_for_selector('#ltEnv', timeout=letter_timeout * 1000); await pg.wait_for_timeout(2200); await pg.click('#ltEnv')
        await pg.wait_for_selector('#ltGo:not([hidden])', timeout=letter_timeout * 1000); await pg.wait_for_timeout(1600); await pg.click('#ltGo')
        await pg.wait_for_selector('#stGo', state='visible', timeout=letter_timeout * 1000); await pg.click('#stGo')
        # (the models the 3D view waits for: all of them before O0, the near ones after, MODELS.near; the 3D view's own start in a software
        # GPU is not the phone's, so it is left out)
        await pg.wait_for_function('typeof B3D !== "undefined" && B3D.ask && (MODELS.near || MODELS.done)', timeout=letter_timeout * 4000, polling=100)
        d3 = await pg.evaluate('({d3_models_s: Math.round((performance.now() - B3D.ask) / 100) / 10})'); d3['d3_kb'] = round((net['bytes'] - b0) / 1024); net['stop'] = True
    await pg.close()
    return {**d3, 'letter_s': round(r['lt'] or r['letter'], 2), 'wall_s': round(wall, 2), 'html_s': r['html'] and round(r['html'], 2),
            'dcl_s': r['dcl'] and round(r['dcl'], 2), 'pick': r['pick'], 'steps_ms': r['steps'], 'stage': r['stage'],
            'kb': round(net['bytes'] / 1024), 'requests': net['n'],
            'models_s': models_s, 'models_kb': models_kb, 'script_s': round(m.get('ScriptDuration', 0), 2), 'task_s': round(m.get('TaskDuration', 0), 2), 'errors': errs[:3]}


def med(rows, k):
    v = [r[k] for r in rows if isinstance(r.get(k), (int, float))]
    return round(statistics.median(v), 2) if v else None


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dir', default='dist'); ap.add_argument('--url'); ap.add_argument('--profil', default='treg', choices=PROFILES)
    ap.add_argument('--runs', type=int, default=3); ap.add_argument('--json'); ap.add_argument('--timeout', type=int, default=240)
    ap.add_argument('--modeller', action='store_true'); ap.add_argument('--tre-d', action='store_true')
    a = ap.parse_args()
    base = a.url or serve(os.path.abspath(a.dir))
    # (not #notut: it leaves out the introduction, and with it Father's letter)
    url = base + ('' if base.endswith('/') else '/') + 'index.html#nocloud'
    prof = PROFILES[a.profil]
    out = {'url': base, 'profil': a.profil, 'cold': [], 'warm': [], 'slipp': []}
    # a browser profile on disk per run, as a phone has
    os.makedirs(TMP, exist_ok=True)
    async with async_playwright() as p:
        for i in range(a.runs):
            with tempfile.TemporaryDirectory(dir=TMP) as prof_dir:
                ctx = await p.chromium.launch_persistent_context(prof_dir, args=ARGS, viewport={'width': 412, 'height': 915}, is_mobile=True,
                                                                 has_touch=True, device_scale_factor=2.6, bypass_csp=True,
                                                                 service_workers='block')   # (the app's worker fetches past the throttle and the byte count)
                for kind in KINDS if not a.url else ('cold', 'warm'):
                    if kind == 'slipp': os.utime(os.path.join(a.dir, 'index.html'))   # (a new edition of the page: a new ETag, the rest cached)
                    r = await one(ctx, url, prof, a.timeout, a.modeller, a.tre_d); out[kind].append(r)
                    print('%-5s %d: letter %5.1f s  html %5s s  %6d kB  %3d req  script %5.1f s  models %s s %s kB  %s %s' % (
                        kind, i + 1, r['letter_s'], r['html_s'], r['kb'], r['requests'], r['script_s'], r['models_s'], r['models_kb'], r['steps_ms'], r['errors'] or ''), flush=True)
                await ctx.close()
    for kind in KINDS:
        rows = out.get(kind) or []
        if not rows: continue
        out[kind + '_median'] = {k: med(rows, k) for k in ('letter_s', 'html_s', 'dcl_s', 'kb', 'requests', 'script_s', 'task_s', 'models_s', 'models_kb', 'd3_models_s', 'd3_kb')}
        print('median %-5s' % kind, json.dumps(out[kind + '_median']))
    if a.json:
        os.makedirs(os.path.dirname(os.path.abspath(a.json)), exist_ok=True); json.dump(out, open(a.json, 'w'), indent=1)

if __name__ == '__main__':
    asyncio.run(main())
