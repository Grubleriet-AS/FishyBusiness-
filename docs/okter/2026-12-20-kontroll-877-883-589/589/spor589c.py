"""Own measurement for issue #589 (sportest, the crash found at the start): the same stand-ins and the same dead page's note as
tests/sportest.py, but instead of waiting a fixed 30 s it waits up to WAIT s and writes when things happened: when the errors could be
sent (ERR.ready), every run of the crash watch (aliveCheck) with the gap since the one before and whether its wait started over, the
main thread's long tasks, when the 3D view was up, and when the «Krasj» was sent. Synthetic data only.
usage: [KYST_DIST=...] spor589.py <label> [wait_s]"""
import asyncio, json, sys, time
sys.path.insert(0, '/home/user/FishyBusiness-/tests')
from _env import GAME3D_MIN, boot
from playwright.async_api import async_playwright

LABEL = sys.argv[1]; WAIT = int(sys.argv[2]) if len(sys.argv) > 2 else 240
CFG = {'hosts': ['127.0.0.1', 'localhost'], 'supabaseUrl': 'https://sb.test', 'supabaseAnon': 'anon_test', 'workosClientId': 'client_test'}
NOW = int(time.time() * 1000); T0 = time.time()
SID = '11111111-2222-4333-8444-555555555555'
DEAD_SPOR = [[1.2, 'start'], [30.5, '3d'], [50, 'k:sell', 3], [61, 'catchup', 840, 95]]
STUB = """window.DSB_CLOUD = %s;
window.DSB_AUTHKIT = {createClient: async () => ({getUser: () => ({id:'user_test', email:'jonas@test.no'}), getAccessToken: async () => 'tok_test',
  signIn: () => {}, signUp: () => {}, signOut: () => {}})};
if (!sessionStorage.getItem('sportest_once')){ sessionStorage.setItem('sportest_once', '1');
  localStorage.setItem('dsb_alive', JSON.stringify({pdead:{t:%d - 60000, vis:true, up:300, view:'3d', lvl:2, mem:400, ready:true, v:'oldver', sid:'%s', spor:%s}}));
}
window.__wrapiv = setInterval(() => { try { if (typeof aliveCheck === 'function' && typeof ALIVE !== 'undefined' && !window.__al){ window.__al = []; const o = aliveCheck;
  aliveCheck = function(){ const gap = Date.now() - ALIVE.last, s0 = ALIVE.seen.pdead ? Math.round((Date.now() - ALIVE.seen.pdead.at) / 100) / 10 : null; o();
    __al.push({t:Math.round(performance.now() / 100) / 10, gap:Math.round(gap / 100) / 10, waited:s0, reset:gap > 12000 && ALIVE.last !== 0 && gap < 1e9, ready:ERR.ready, note:!!aliveRead().pdead}); }; clearInterval(window.__wrapiv); } } catch (e){} }, 50);
// the main thread's long tasks, from the page's first moment
window.__lt = []; try { new PerformanceObserver(l => { for (const e of l.getEntries()) if (e.duration >= 1000) __lt.push([Math.round(e.startTime / 100) / 10, Math.round(e.duration / 100) / 10]); }).observe({entryTypes:['longtask']}); } catch (e){}
""" % (json.dumps(CFG), NOW, SID, json.dumps(DEAD_SPOR))
# every run of the crash watch from here on: the page's time, the gap since the run before (the watch starts its wait over when it is
# more than 12 s), whether the dead page's note was being waited for before and after, whether the errors can be sent
WRAP = """() => { if (window.__al) return; window.__al = []; const o = aliveCheck;
  aliveCheck = function(){ const gap = Date.now() - ALIVE.last, s0 = ALIVE.seen.pdead ? Math.round((Date.now() - ALIVE.seen.pdead.at) / 100) / 10 : null; o();
    __al.push({t:Math.round(performance.now() / 100) / 10, gap:Math.round(gap / 100) / 10, waited:s0, reset:gap > 12000, ready:ERR.ready, note:!!aliveRead().pdead}); }; }"""


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        import subprocess, os
        GPUCORE = os.environ.get('GPUCORE'); NLOAD = int(os.environ.get('NLOAD') or 0); loads = []
        if GPUCORE:
            me = os.getpid()
            out = subprocess.run(['ps', '-eo', 'pid,ppid,args'], capture_output=True, text=True).stdout
            gp = [int(l.split()[0]) for l in out.splitlines() if '--type=gpu-process' in l]
            for g in gp:
                subprocess.run(['taskset', '-a', '-cp', GPUCORE, str(g)], capture_output=True)
            for _ in range(NLOAD):
                loads.append(subprocess.Popen(['taskset', '-c', GPUCORE, sys.executable, '-c', 'while True: pass']))
            print('GPU pinned', gp, 'core', GPUCORE, 'loads', [l.pid for l in loads], flush=True)
        ctx = await br.new_context(viewport={'width': 1100, 'height': 800}); pg = await ctx.new_page()
        await pg.add_init_script(STUB)
        calls = []
        replies = {'tm_hello': {'consent': True, 'owned': []}, 'save_get': 'null', 'save_put2': {'ok': True, 'saved_at': '2026-11-02T10:00:00+00:00'}}

        async def handle(route):
            req = route.request; fn = req.url.rsplit('/', 1)[-1]
            try: body = json.loads(req.post_data or '{}')
            except Exception: body = {}
            calls.append((fn, body, time.time()))
            r = replies.get(fn, 404 if fn in ('save_put3', 'save_head', 'save_put4', 'save_claim', 'save_beat') else '')
            if r == 404: return await route.fulfill(status=404, content_type='application/json', body='{"code":"PGRST202"}')
            await route.fulfill(status=200, content_type='application/json', body=r if isinstance(r, str) else json.dumps(r))
        await pg.route('https://sb.test/**', handle)
        t_goto = time.time()
        await boot(pg, GAME3D_MIN)
        t_boot = time.time()
        await pg.evaluate(WRAP)
        await pg.wait_for_function("ERR.ready", timeout=120000)
        t_ready = time.time(); page_ready = await pg.evaluate("Math.round(performance.now() / 100) / 10")
        await pg.wait_for_timeout(1500)
        t_crash = None; t_g3 = None
        while time.time() - t_ready < WAIT:
            c = [x for x in calls if x[0] == 'tm_error' and x[1].get('src') in ('crash', 'borte')]
            if c and t_crash is None: t_crash = c[0][2]
            if t_g3 is None:
                try:
                    if await asyncio.wait_for(pg.evaluate("typeof G3 !== 'undefined' && G3.isActive()"), 20): t_g3 = time.time()
                except Exception: pass
            if t_crash is not None and t_g3 is not None: break
            await pg.wait_for_timeout(500)
        d = await pg.evaluate("({al:window.__al, lt:window.__lt, now:Math.round(performance.now() / 100) / 10})")
        c = [x for x in calls if x[0] == 'tm_error' and x[1].get('src') in ('crash', 'borte')]
        r = {'label': LABEL, 'python_start_to_goto_s': round(t_goto - T0, 1), 'boot_s': round(t_boot - t_goto, 1), 'ERR_ready_page_s': page_ready,
             'crash_after_ready_s': round(t_crash - t_ready, 1) if t_crash else None, 'within_tests_31.5s': bool(t_crash and t_crash - t_ready <= 31.5),
             'src': c[0][1].get('src') if c else None, 'found_s': json.loads(c[0][1]['stack']).get('found_s') if c else None,
             'g3_active_after_ready_s': round(t_g3 - t_ready, 1) if t_g3 else None,
             'resets': sum(1 for a in d['al'] if a['reset']), 'max_gap_s': max([a['gap'] for a in d['al']] or [0]),
             'long_tasks_over_1s': d['lt'], 'alive_checks': [[a['t'], a['gap'], a['waited'], 'RESET' if a['reset'] else '', a['ready'], a['note']] for a in d['al']]}
        print(json.dumps(r, ensure_ascii=False))
        st = await pg.evaluate("({errs:CLOUD.errs, seen:Object.keys(CLOUD.errSeen), max:ERR_MAX, pend:ERR.pend.length, q:errQueue().length})")
        print('ERRSTATE', json.dumps(st, ensure_ascii=False))
        for fn, body, t in calls:
            if fn == 'tm_error': print('TM_ERROR', round(t - t_ready, 1), json.dumps({'msg': body.get('msg', '')[:160], 'src': body.get('src')}, ensure_ascii=False))
        import collections
        print('RPC', dict(collections.Counter(c[0] for c in calls)))
        for l in loads: l.kill()
        await br.close()

asyncio.run(main())
