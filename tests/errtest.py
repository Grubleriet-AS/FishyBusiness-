"""The error trap (js/errtrap.js and the errors in ui/10f-cloud.js, 02.11.2026) with stand-ins for WorkOS and Supabase: what goes wrong
while the page loads (a throw, a console.error from a catch, a picture that does not load) waits until the game is up and goes then,
after the hello and the save; a page that stopped while it was on the screen is sent as «Krasj» at the next start, one that was in the
background is not; what could not be sent before goes now, with how late; the places in the stack are the source files and lines
(DSB_SRCMAP from build.mjs); an error the network stops waits on the device and goes when the cloud answers again; a hang of seconds is
sent as «Heng»; the same error goes once, and a fetch the network let down not at all. Prints OK or FEIL."""
from _env import GAME, boot
from pathlib import Path
import asyncio, json, os, re, sys, time
from playwright.async_api import async_playwright


def check(ok, what, extra=''):
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + json.dumps(extra, ensure_ascii=False, default=str)[:500]) if extra != '' else ''))


CFG = {'hosts': ['127.0.0.1', 'localhost'], 'supabaseUrl': 'https://sb.test', 'supabaseAnon': 'anon_test', 'workosClientId': 'client_test'}
NOW = int(time.time() * 1000)
STUB = """window.DSB_CLOUD = %s;
window.DSB_AUTHKIT = {createClient: async () => ({getUser: () => ({id:'user_test', email:'jonas@test.no'}), getAccessToken: async () => 'tok_test',
  signIn: () => {}, signUp: () => {}, signOut: () => {}})};
if (!sessionStorage.getItem('errtest_once')){ sessionStorage.setItem('errtest_once', '1');
  // a page that stopped on the screen a minute ago, one that was in the background, and an error that could not be sent two minutes ago
  localStorage.setItem('dsb_alive', JSON.stringify({pold:{t:%d - 60000, vis:true, up:300, view:'3d', lvl:2, mem:400, ready:true, v:'oldver'},
    pbg:{t:%d - 60000, vis:false, up:90, view:'kart', ready:true, v:'oldver'},
    pwake:{t:%d - 60000, vis:true, up:4000, view:'kart', ready:true, v:'wakever'},
    // (pgone: on the screen when it was last heard of two hours ago and not found before now: an app swiped away as likely as a crash,
    // «Ukjent slutt»; pfound: as old, but a page found it 20 s after it stopped and closed before it could tell: a crash)
    pgone:{t:%d - 7200000, vis:true, up:600, view:'kart', ready:true, v:'gonever'},
    pfound:{t:%d - 7200000, f:%d - 7180000, vis:true, up:700, view:'3d', ready:true, v:'foundver'}}));
  // (pwake: a page on the screen of a computer that slept; it beats again four seconds after this page starts, as such a page does when
  // the computer wakes, so it was never dead)
  window.__wake = setTimeout(function beat(){ const a = JSON.parse(localStorage.getItem('dsb_alive') || '{}');
    if (window.__wakeStop) return; a.pwake = Object.assign(a.pwake || {vis:true, view:'kart', ready:true, v:'wakever'}, {t:Date.now()});
    localStorage.setItem('dsb_alive', JSON.stringify(a)); window.__wake = setTimeout(beat, 4000); }, 4000);
  localStorage.setItem('dsb_errq', JSON.stringify([{msg:'errtest queued', src:'x', stack:'', meta:{}, at:%d - 120000}]));
  // while the page loads: a throw, a console.error and a picture that is not there
  document.addEventListener('readystatechange', () => { if (document.readyState !== 'interactive') return;
    setTimeout(() => { throw new Error('errtest early'); }, 0);
    console.error('errtest console early', {a:1});
    const i = new Image(); i.src = '/nope-errtest.png?x=1'; document.body.appendChild(i); });
}""" % (json.dumps(CFG), NOW, NOW, NOW, NOW, NOW, NOW, NOW)


# Use real gzip bytes, then vary only the failure type and stage. Each case gets a fresh
# error quota so a false report cannot hide a second one with the same fixed code.
IMPORT_CASES = """async () => {
  const valid = await rawCode(JSON.stringify({v:2, boat:{}, company:'PRIVATE_FS2'}));
  const bytes = b64bytes(valid.slice(6)), damaged = bytes.slice();
  damaged[damaged.length - 8] ^= 1; // corrupt the CRC, keeping the gzip header and body intact
  const truncated = 'KYST2:' + b64of(bytes.slice(0, -6)), corrupt = 'KYST2:' + b64of(damaged);
  const original = {text:Response.prototype.text, unzip:DecompressionStream, on:cloudOn, rpc:cloudRpc,
    ready:ERR.ready, seen:CLOUD.errSeen, errs:CLOUD.errs};
  const cases = [], snapshot = () => [localStorage.getItem(KEY), localStorage.getItem(KEY_PREV), SAVEFULL.raw, SAVE_OFF];
  const earlier = localStorage.getItem(KEY_PREV);
  localStorage.setItem(KEY_PREV, 'previous-save');
  try {
    cloudOn = () => true; ERR.ready = true;
    async function attempt(label, code, stage, fault){
      const reports = [], before = snapshot();
      CLOUD.errSeen = {}; CLOUD.errs = 0;
      cloudRpc = async (fn, args) => { if (fn === 'tm_error') reports.push(args); };
      if (stage === 'setup') window.DecompressionStream = class { constructor(){ throw fault; } };
      if (stage === 'read') Response.prototype.text = async () => { throw fault; };
      let rejected = false;
      try { await loadCode(code); } catch (e){ rejected = true; }
      finally { Response.prototype.text = original.text; window.DecompressionStream = original.unzip; }
      const after = snapshot();
      cases.push({label, rejected, unchanged:!!before[0] && before.every((value, i) => value === after[i]),
        codes:reports.map(r => r.msg.split(':')[0]), names:reports.map(r => JSON.parse(r.stack).name),
        private:JSON.stringify(reports).includes('PRIVATE_FS2')});
    }
    await attempt('truncated', truncated);
    await attempt('bad CRC', corrupt);
    await attempt('decode TypeError', truncated, 'read', new TypeError('PRIVATE_FS2'));
    await attempt('decode DataError', corrupt, 'read', new DOMException('PRIVATE_FS2', 'DataError'));
    await attempt('decode AbortError', truncated, 'read', new DOMException('PRIVATE_FS2', 'AbortError'));
    await attempt('setup TypeError', valid, 'setup', new TypeError('compressed data'));
    await attempt('read NotReadableError', valid, 'read', new DOMException('Failed to fetch', 'NotReadableError'));
  } finally {
    cloudOn = original.on; cloudRpc = original.rpc; ERR.ready = original.ready;
    CLOUD.errSeen = original.seen; CLOUD.errs = original.errs;
    if (earlier == null) localStorage.removeItem(KEY_PREV); else localStorage.setItem(KEY_PREV, earlier);
  }
  return cases;
}"""


# FS3 (steg 260): the trace before the fault, with the page's own cloudRpc and a stand-in for the network. (1) a save to the account
# that fails gives one report with its fixed code, and the trace in it shows the save started and failed; (2) twenty saves in a row
# are one entry that counts 20, on the device and to the account alike (each save to the account comes after a save on the device, so
# its tries are never next to each other); (3) a full trace of the longest entries is under 2000 characters in a report and in the
# watchdog's message, and the important entries are the ones left when some must go.
FS3 = """async () => {
  const T = DSB_ERRTRAP, N = T.spor.n, sent = [], out = {N};
  const o = {on:cloudOn, tok:cloudToken, fetch:window.fetch, ready:ERR.ready, seen:CLOUD.errSeen, errs:CLOUD.errs, rv:TAB.rv,
    cl:{on:CLOUD.on, ready:CLOUD.ready, user:CLOUD.user, guest:CLOUD.guest}};
  const codes = a => (a || []).map(e => e[1]);
  try {
    cloudOn = () => true; cloudToken = async () => 'tok_test';
    Object.assign(CLOUD, {on:true, ready:true, user:{id:'test'}, guest:false}); TAB.rv = 1; ERR.ready = true; CLOUD.errSeen = {}; CLOUD.errs = 0; RPCB.clear();
    window.fetch = async (u, op) => { const fn = String(u).split('/rpc/')[1] || '';
      if (fn === 'tm_error'){ sent.push(JSON.parse(op.body)); return new Response('', {status:204}); }
      if (fn === 'save_put4') return new Response('{"message":"x"}', {status:409, headers:{'Content-Type':'application/json'}});
      return new Response('null', {status:200, headers:{'Content-Type':'application/json'}}); };
    S.t = Math.max(1, S.t);
    await cloudSaveSoon(false, true);
    const up = sent.filter(r => r.msg.startsWith('SAVE_UPLOAD_FAILED:'));
    let sp = null; try { sp = JSON.parse(up[0].stack).spor; } catch (e){}
    out.up = {n:up.length, codes:codes(sp)};
    for (let i = 0; i < 20; i++) save();
    out.local = T.spor().slice(-1)[0];
    for (let i = 0; i < 19; i++){ RPCB.clear(); await cloudSaveSoon(false, true); }
    out.fail = T.spor().slice(-3); out.reports = sent.filter(r => r.msg.startsWith('SAVE_UPLOAD_FAILED:')).length;
    // (a call that takes seconds while the player does other things: its end still finds its start, and «ferdig» takes its place)
    T.spor('sky-henting-start'); for (let i = 1; i <= 4; i++) T.spor('k:lang' + i); T.spor('sky-henting-ferdig');
    out.long = codes(T.spor().slice(-6));
    // (a start and its failure right after each other, twenty times: the newest start stays, and the failure counts 20)
    for (let i = 0; i < 20; i++){ T.spor('sky-henting-start'); T.spor('sky-henting-feilet'); }
    out.pairs = T.spor().slice(-2);
    // (3) the important ones first, then twice the buffer of the longest entries there are (a button's id of 24 letters)
    T.spor('offline'); T.spor('gl-mistet', 1); T.spor('catchup', 123456, 4321);
    for (let i = 0; i < 2 * N; i++) T.spor('k:' + 'abcdefghijklmnopqrstuvw' + String.fromCharCode(97 + i % 26));
    for (let i = 0; i < 2 * N; i++) T.spor('k:' + 'x' + i + 'bcdefghijklmnopqrstuv');
    // (the watchdog, ui/11b-watchdog.js, sends the trace as it is, uncut, and the server keeps 2000 characters: N of the longest entry
    // there can be, a page up for a day, a button's id of 24 letters pressed 12 345 times, must fit with the rest of its message)
    const full = T.spor(), worst = Array(N).fill([86400.1, 'k:' + 'x'.repeat(24), 12345]), wdOf = sp => JSON.stringify({s:120, where:'oppstart: kart og data', version:'0123456789ab', ch:'test', spor:sp}).length;
    out.full = {n:full.length, codes:codes(full), chars:JSON.stringify(full).length, per:JSON.stringify(full).length / full.length, wd:wdOf(full), wdWorst:wdOf(worst)};
    CLOUD.errSeen = {}; CLOUD.errs = 0;
    cloudErr('SAVE_FS3_FAILED: prøve', 'save', JSON.stringify({system:'save', op:'cloud', pad:'p'.repeat(1300)}), 'save');
    for (let i = 0; i < 40 && !sent.some(r => r.msg.startsWith('SAVE_FS3_FAILED:')); i++) await new Promise(r => setTimeout(r, 50));
    const big = sent.filter(r => r.msg.startsWith('SAVE_FS3_FAILED:'))[0];
    let bj = null; try { bj = JSON.parse(big.stack); } catch (e){}
    out.big = {len:big ? big.stack.length : 0, codes:codes(bj && bj.spor), pad:!!(bj && bj.pad)};
  } finally {
    cloudOn = o.on; cloudToken = o.tok; window.fetch = o.fetch; ERR.ready = o.ready; CLOUD.errSeen = o.seen; CLOUD.errs = o.errs; TAB.rv = o.rv;
    Object.assign(CLOUD, o.cl); RPCB.clear();
  }
  return out;
}"""


async def until(cond, s=10):
    # (a reply in SwiftShader can take more than the half second these checks once waited, and then came in the next check's window:
    # four checks red in a row, before and after the change of 14.12.2026 alike; so each waits for what it looks for, at most s seconds)
    for _ in range(int(s * 4)):
        if cond(): return True
        await asyncio.sleep(0.25)
    return False


async def main():
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools/triage'))
    from klynge import save_code_errors
    drift = save_code_errors()
    check(not drift, 'FS2 approved codes and source files match all errOp calls', drift)
    dist = Path(os.environ.get('KYST_DIST') or Path(__file__).resolve().parent.parent / 'dist') / 'index.html'
    page_lines = dist.read_text(encoding='utf-8').split('\n')
    src_lines = (Path(__file__).resolve().parent.parent / 'src/js/ui/10f-cloud.js').read_text(encoding='utf-8').split('\n')
    pl = next(i + 1 for i, l in enumerate(page_lines) if l.startswith('function cloudErr('))
    sl = next(i + 1 for i, l in enumerate(src_lines) if l.startswith('function cloudErr('))
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        ctx = await br.new_context(viewport={'width': 1100, 'height': 800}); pg = await ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)) if 'errtest' not in str(e) else None)
        await pg.add_init_script(STUB)
        calls = []; state = {'down': False}
        replies = {'tm_hello': {'consent': True, 'owned': []}, 'save_get': 'null', 'save_put2': {'ok': True, 'saved_at': '2026-11-02T10:00:00+00:00'}}
        async def handle(route):
            req = route.request; fn = req.url.rsplit('/', 1)[-1]
            try: body = json.loads(req.post_data or '{}')
            except Exception: body = {}
            if fn == 'tm_error' and state['down']: return await route.fulfill(status=503, body='')
            calls.append((fn, body, req.headers.get('authorization', '')))
            r = replies.get(fn, 404 if fn in ('save_put3', 'save_head', 'save_put4', 'save_claim', 'save_beat') else '')
            if r == 404: return await route.fulfill(status=404, content_type='application/json', body='{"code":"PGRST202"}')
            await route.fulfill(status=200, content_type='application/json', body=r if isinstance(r, str) else json.dumps(r))
        await pg.route('https://sb.test/**', handle)
        await boot(pg)
        await pg.wait_for_function("ERR.ready", timeout=30000); await pg.wait_for_timeout(2500)
        names = [c[0] for c in calls]
        errc = [c[1] for c in calls if c[0] == 'tm_error']; msgs = [e['msg'] for e in errc]
        i_err = names.index('tm_error') if 'tm_error' in names else -1
        check(i_err > names.index('save_get') if 'save_get' in names and i_err >= 0 else False,
              'nothing is sent before the game is up: the first error goes after the hello and the save', names[:8])
        early = next((e for e in errc if e['msg'] == 'Error: errtest early' or 'errtest early' in e['msg']), None)
        cons = next((e for e in errc if 'errtest console early' in e['msg']), None)
        res = next((e for e in errc if e['msg'].startswith('resource: img') and 'nope-errtest.png' in e['msg']), None)
        check(early and cons and cons['src'] == 'console' and '{"a":1}' in cons['msg'] and res and '?x' not in res['msg'],
              'what went wrong while the page loaded is sent: the throw, the console.error with what it was given, the picture that did not load (without its query)', msgs)
        check(early and early['meta'].get('browser') and early['meta'].get('version') and 'gpu' in early['meta'], 'each error has the device and the version with it', early and early['meta'])
        # (a note found stale is told when it has stood still ALIVE_WAIT more, so the crash may come after the start)
        for _ in range(60):
            if sum(1 for c in calls if c[0] == 'tm_error' and c[1]['src'] in ('crash', 'borte')) >= 3: break
            await pg.wait_for_timeout(500)
        await pg.wait_for_timeout(1000)
        crash = [c[1] for c in calls if c[0] == 'tm_error' and c[1]['src'] == 'crash']
        cv = {json.loads(c['stack']).get('version'): c for c in crash}
        cj = json.loads(cv['oldver']['stack']) if 'oldver' in cv else {}
        alive = await pg.evaluate("JSON.parse(localStorage.getItem('dsb_alive') || '{}')")
        check(len(crash) == 2 and sorted(cv) == ['foundver', 'oldver'] and all(c['msg'] == 'Krasj: siden stoppet mens den var på skjermen · 3d' for c in crash)
              and cj.get('js_mb') == 400 and cj.get('up_s') == 300 and 55 <= (cj.get('found_s') or 0) <= 120 and json.loads(cv['foundver']['stack']).get('found_s') == 20
              and not any(k in alive for k in ('pold', 'pbg', 'pgone', 'pfound')) and 'pwake' in alive and len(alive) == 2,
              'a page that stopped on the screen and was found soon is sent once as a crash, with its version, view, memory, time up and how soon it was found (also by a page that closed before it could tell); the one in the background is not, and the notes are cleared; one that beats again (a computer that woke) is not sent and keeps its note', {'crash': crash, 'alive': list(alive)})
        gone = [c[1] for c in calls if c[0] == 'tm_error' and c[1]['src'] == 'borte']
        check(len(gone) == 1 and gone[0]['msg'] == 'Ukjent slutt: siden ble borte mens den var på skjermen · kart' and json.loads(gone[0]['stack']).get('version') == 'gonever'
              and json.loads(gone[0]['stack']).get('found_s', 0) >= 7190,
              'a page last heard of on the screen hours before it was found is sent as «Ukjent slutt», not as a crash (an app swiped away looks the same)', gone)
        q = next((e for e in errc if e['msg'] == 'errtest queued'), None)
        check(q and q['meta'].get('late_min', 0) >= 2 and await pg.evaluate("localStorage.getItem('dsb_errq') === null"), 'an error that could not be sent before goes now, with how late it is', q)
        check(all(c[2] == 'Bearer tok_test' for c in calls if c[0] == 'tm_error'), 'the errors go with the signed-in token (the server keeps who only with the consent)')
        # the places in the stack are the source files and lines
        m = await pg.evaluate("(L) => srcMapStr('    at cloudErr (' + location.origin + location.pathname + ':' + L + ':7)\\nf@' + location.origin + location.pathname + ':' + L + ':3\\nhttps://other.test/x.js:5:1')", pl)
        check(m == '    at cloudErr (ui/10f-cloud.js:%d:7)\nf@ui/10f-cloud.js:%d:3\nhttps://other.test/x.js:5:1' % (sl, sl), "a place in the page's stack becomes the source file and line (Chrome's and Safari's form), another site's is left as it is", m)
        n0 = len(calls)
        await pg.evaluate("setTimeout(() => { throw new Error('errtest real') }, 0); 0")
        await until(lambda: any(c[0] == 'tm_error' and 'errtest real' in c[1]['msg'] for c in calls[n0:]))
        real = next((c[1] for c in calls[n0:] if c[0] == 'tm_error' and 'errtest real' in c[1]['msg']), None)
        check(real and 'index.html:' not in real['stack'] and 'errtest real' in real['msg'], 'an error thrown in the page is sent at once', real)
        # the same error once, and a fetch the network let down not at all
        n0 = len(calls)
        await pg.evaluate("""() => { console.error(new TypeError('Failed to fetch')); console.error('errtest twice'); console.error('errtest twice'); }""")
        await until(lambda: any(c[0] == 'tm_error' and c[1]['msg'] == 'errtest twice' for c in calls[n0:])); await pg.wait_for_timeout(1000)   # (time for a second one to come, which it must not)
        tw = [c[1]['msg'] for c in calls[n0:] if c[0] == 'tm_error']
        check(tw == ['errtest twice'], 'the same error goes once a session, and «Failed to fetch» not at all', tw)
        # the cloud does not answer: the error waits on the device and goes when it answers again
        state['down'] = True
        await pg.evaluate("console.error('errtest offline')")
        for _ in range(40):
            kept = await pg.evaluate("JSON.parse(localStorage.getItem('dsb_errq') || '[]').map(e => e.msg)")
            if kept: break
            await pg.wait_for_timeout(250)
        state['down'] = False; n0 = len(calls)
        # (a 503 starts cloudRpc's pause for tm_error, RPCB, at most two minutes, and the timer every 2.5 minutes asks again after it:
        # the pause is taken as gone here, so the test does not wait for it)
        await pg.evaluate("RPCB.delete('tm_error'); errFlush()")
        await until(lambda: any(c[0] == 'tm_error' and c[1]['msg'] == 'errtest offline' for c in calls[n0:]))
        sent = [c[1]['msg'] for c in calls[n0:] if c[0] == 'tm_error']
        check(kept == ['errtest offline'] and sent == ['errtest offline'] and await pg.evaluate("localStorage.getItem('dsb_errq') === null"),
              'an error the cloud did not take waits on the device and goes when it answers again', {'kept': kept, 'sent': sent})
        # a hang: the page stands still for six seconds
        n0 = len(calls)
        await pg.evaluate("for (const k of Object.keys(CLOUD.errSeen)) if (k.startsWith('Heng')) delete CLOUD.errSeen[k]")   # (the start itself may have stood still that long in SwiftShader)
        await pg.evaluate("setTimeout(() => { const t = performance.now(); while (performance.now() - t < 6000); }, 0); 0"); await pg.wait_for_timeout(8000)
        await until(lambda: any(c[0] == 'tm_error' and c[1]['src'] == 'hang' for c in calls[n0:]))
        hang = [c[1] for c in calls[n0:] if c[0] == 'tm_error' and c[1]['src'] == 'hang']
        hj = json.loads(hang[0]['stack']) if hang else {}
        # (the page stands still six seconds and SwiftShader's next frame may add more, so the bucket follows what was measured)
        bk = '5–10' if hj.get('s', 0) < 10 else '10–30'
        check(len(hang) == 1 and hang[0]['msg'].startswith('Heng: spillet sto stille i %s s' % bk) and 5.5 <= hj.get('s', 0) < 30, 'a page that stood still for seconds is sent as a hang, with how long', hang)
        # a page that stops on the screen while this one runs (Safari reloads a crashed page at once, within the 25 s): told while this
        # one runs, not first at some later start, also in the same view as the crash told above (each dead page is its own); and the
        # page that woke is never told
        await pg.evaluate("(() => { const a = JSON.parse(localStorage.getItem('dsb_alive') || '{}'); a.pmid = {t:Date.now() - 30000, vis:true, up:120, view:'3d', ready:true, v:'midver'}; localStorage.setItem('dsb_alive', JSON.stringify(a)); })()")
        n0 = len(calls); t0 = time.time(); ins = await pg.evaluate("Date.now()")
        # (the first sight is written into the note itself, f, so a page that closes before it can tell leaves it for the next one)
        await pg.wait_for_timeout(7000)
        pf = await pg.evaluate("(JSON.parse(localStorage.getItem('dsb_alive') || '{}').pmid || {}).f || null")
        check(pf is not None and ins <= pf <= ins + 7000, 'the page that first finds a stopped page writes when into its note (f)', {'f_s': None if pf is None else round((pf - ins) / 1000, 1)})
        for _ in range(70):
            if any(c[0] == 'tm_error' and c[1]['src'] == 'crash' for c in calls[n0:]): break
            await pg.wait_for_timeout(500)
        mid = [json.loads(c[1]['stack']).get('version') for c in calls[n0:] if c[0] == 'tm_error' and c[1]['src'] == 'crash']
        woke = [c[1] for c in calls if c[0] == 'tm_error' and c[1]['src'] == 'crash' and 'wakever' in c[1]['stack']]
        check(mid == ['midver'] and 14 <= time.time() - t0 <= 30 and not woke,
              'a page that stops while this one runs is sent as a crash within half a minute, after the wait; the page that beat again never', {'mid': mid, 's': round(time.time() - t0, 1), 'woke': len(woke)})
        await pg.evaluate("window.__wakeStop = true; clearTimeout(window.__wake); (() => { const a = JSON.parse(localStorage.getItem('dsb_alive') || '{}'); delete a.pwake; localStorage.setItem('dsb_alive', JSON.stringify(a)); })()")
        # the page closes the right way: its note is gone
        # (read in the same turn as the event: the page's own beat every 5 s would write its note again a moment later, as a page that did
        # not close does)
        left = await pg.evaluate("(() => { dispatchEvent(new PageTransitionEvent('pagehide')); return JSON.parse(localStorage.getItem('dsb_alive') || '{}'); })()")
        check(len(left) == 0, 'a page that closes takes its note away, so it is never counted as a crash', left)
        print('errors:', errs[:3]); await ctx.close()

        # without the cloud (the tests, the artifact): the trap is there, console.error writes as before, and nothing is sent
        ctx = await br.new_context(viewport={'width': 1100, 'height': 800}); pg = await ctx.new_page(); errs = []; sent = []; logged = []
        pg.on('pageerror', lambda e: errs.append(str(e)) if 'errtest' not in str(e) else None)
        pg.on('console', lambda m: logged.append(m.text) if m.type == 'error' else None)
        pg.on('request', lambda r: sent.append(r.url) if 'rpc/tm_error' in r.url else None)
        await boot(pg)
        await pg.evaluate("console.error('errtest local'); setTimeout(() => { throw new Error('errtest local throw') }, 0); 0"); await pg.wait_for_timeout(500)
        t = await pg.evaluate("({trap:!!window.DSB_ERRTRAP, to:typeof DSB_ERRTRAP.to, q:DSB_ERRTRAP.q.length, map:!!(window.DSB_SRCMAP && DSB_SRCMAP.m.length)})")
        check(t['trap'] and t['to'] == 'function' and t['q'] == 0 and t['map'] and 'errtest local' in logged and not sent, 'without the cloud the trap hands on to nothing, console.error still writes, and nothing is sent', {'t': t, 'logged': logged[-3:]})
        await pg.evaluate('save()')
        for case in await pg.evaluate(IMPORT_CASES):
            expected = {'setup TypeError': 'TypeError', 'read NotReadableError': 'NotReadableError'}.get(case['label'])
            check(case['rejected'] and case['unchanged'] and not case['private'] and
                  case['codes'] == (['IMPORT_READ_FAILED'] if expected else []) and
                  case['names'] == ([expected] if expected else []),
                  'FS2 import preserves both saves and classifies ' + case['label'], case)
        fs3 = await pg.evaluate(FS3); N = fs3['N'] or 0
        up = fs3['up']; uc = up['codes'] or []
        check(up['n'] == 1 and uc[-2:] == ['sky-lagring-start', 'sky-lagring-feilet'],
              'FS3 a failed save to the account gives one report with its fixed code, and its trace shows the save started and failed', up)
        loc, fail = fs3['local'], fs3['fail']
        check(loc[1:] == ['lagring-ferdig', 20], 'FS3 twenty saves on the device in a row are one entry that counts 20', loc)
        check([e[1] for e in fail] == ['lagring-ferdig', 'sky-lagring-start', 'sky-lagring-feilet'] and fail[-1][2:] == [20] and fs3['reports'] == 1,
              'FS3 twenty failed saves to the account (each after a save on the device) are one entry that counts 20, and one report', fail)
        check(fs3['long'][-5:] == ['k:lang1', 'k:lang2', 'k:lang3', 'k:lang4', 'sky-henting-ferdig'] and 'sky-henting-start' not in fs3['long'],
              'FS3 a call to the account that takes seconds, with buttons pressed meanwhile: its end takes the place of its start', fs3['long'])
        pr = fs3['pairs']
        check([e[1] for e in pr] == ['sky-henting-start', 'sky-henting-feilet'] and pr[1][2:] == [20],
              'FS3 a start and its failure right after each other twenty times: the newest start stays, and the failure counts 20', pr)
        fu = fs3['full']; imp = ['offline', 'gl-mistet', 'catchup']
        check(fu['n'] == N and all(c in fu['codes'] for c in imp) and fu['wd'] < 2000 and fu['wdWorst'] < 2000,
              'FS3 a full buffer keeps the important entries when the oldest must go, and the watchdog\'s message with it is under 2000 characters', fu)
        bg = fs3['big']
        check(0 < bg['len'] <= 2000 and bg['pad'] and all(c in bg['codes'] for c in imp) and 0 < len(bg['codes']) < N,
              'FS3 a report with a full trace is under 2000 characters, and the less important entries are cut before the important ones', bg)
        # FS2: capture the complete RPC payload after cloudErr's filtering and formatting.
        result = await pg.evaluate("""async () => {
          const reports = [], stream = Blob.prototype.stream, gzip = CompressionStream;
          cloudOn = () => true;
          Object.assign(CLOUD, {on:true, ready:true, user:{id:'test'}, guest:false});
          TAB.rv = 1; ERR.ready = true;
          let offline = true;
          const calls = [];
          cloudRpc = async (fn, args) => {
            if (fn === 'tm_error') reports.push(args);
            if (!fn.startsWith('save_')) return;
            calls.push(fn);
            if (offline){
              if (fn === 'save_keep_cloud') throw new TypeError('Load failed');
              if (fn === 'save_list2') throw new TypeError('NetworkError when attempting to fetch resource.');
              if (fn === 'save_hist_list') throw new DOMException('PRIVATE_FS2', 'AbortError');
              throw new TypeError('Failed to fetch');
            }
            const fault = new Error('PRIVATE_FS2');
            fault.name = 'PRIVATE_FS2';
            throw fault;
          };
          S.company = 'PRIVATE_FS2'; S.t = Math.max(1, S.t); save();
          Blob.prototype.stream = () => new ReadableStream({start(c){
            c.error(new DOMException('The I/O read operation failed.', 'NotReadableError'));
          }});
          let ok = false;
          try { ok = (await codeRead(await saveCode())).o.company === 'PRIVATE_FS2' && !reports.length; }
          finally { Blob.prototype.stream = stream; }
          // Network failures must not consume the one report per code before a real fault.
          await cloudSaveSoon(false, true);
          await cloudSide(saveRaw(), 'conflict');
          await cloudKeepCloud();
          await cloudHist();
          await cloudRestore('hist:42');
          const network = {calls:calls.slice(), messages:reports.map(r => r.msg)};
          offline = false;
          const invalid = ['', 'KYST2:PRIVATE_FS2', 'KYST2:YWJj', await rawCode('not JSON'), await rawCode('{}')];
          let refused = 0;
          for (const text of invalid) try { await loadCode(text); } catch (e){ refused++; }
          const badInput = refused === invalid.length && !reports.some(r => r.msg.startsWith('IMPORT_READ_FAILED:'));
          window.CompressionStream = class { constructor(){ throw new Error('PRIVATE_FS2'); } };
          try { await cloudSaveSoon(false, true); } finally { window.CompressionStream = gzip; }
          await cloudSaveSoon(false, true);
          await cloudSide(saveRaw(), 'conflict');
          const valid = await saveCode(), unzip = DecompressionStream;
          window.DecompressionStream = class { constructor(){ throw new DOMException('PRIVATE_FS2', 'NotReadableError'); } };
          let rejected = false;
          try { await loadCode(valid); } catch (e){ rejected = true; } finally { window.DecompressionStream = unzip; }
          await cloudRestore('hist:42');
          cloudStartFail(new Error('save_get 503'));
          const gated = !!document.getElementById('cgRetry') && !document.getElementById('cgOffline');
          return {ok, reports, rejected, network, badInput, gated};
        }""")
        check(result['gated'], 'FS2 failed account read offers retry without offline play')
        check(result['ok'], '#725: the saved game round-trips without reporting the Blob read failure')
        network = result['network']
        check(set(network['calls']) == {'save_put4', 'save_side_put', 'save_keep_cloud', 'save_list2', 'save_hist_list', 'save_hist_get'}
              and not network['messages'], 'FS2 lost network during save, backup and restore stays quiet, including fallback', network)
        check(result['badInput'], 'FS2 empty, malformed and incompatible player input is rejected without an error report')
        reports = result['reports']
        for code, op, step, local, cloud in [
            ('SAVE_COMPRESS_FAILED', 'save', 'compress', 'ok', 'skipped'),
            ('SAVE_UPLOAD_FAILED', 'cloud', 'upload', 'ok', 'failed'),
            ('BACKUP_UPLOAD_FAILED', 'backup', 'upload', 'ok', 'failed'),
            ('RESTORE_FETCH_FAILED', 'restore', 'fetch', 'skipped', 'failed'),
            ('SAVE_START_FAILED', 'cloud', 'start', 'skipped', 'failed'),
            ('IMPORT_READ_FAILED', 'import', 'read', 'skipped', 'skipped'),
        ]:
            rows = [r for r in reports if r['msg'].startswith(code + ':')]
            detail = json.loads(rows[0]['stack']) if rows else {}
            check(len(rows) == 1 and rows[0]['src'] == 'save' and
                  [detail.get(k) for k in ('system', 'op', 'step', 'local', 'cloud')] == ['save', op, step, local, cloud]
                  and detail.get('online') is True and 'since' in detail and isinstance(detail.get('kb'), int),
                  'FS2 ' + code, detail)
            if code == 'IMPORT_READ_FAILED':
                check(detail.get('name') == 'NotReadableError', 'FS2 valid code with a real read error keeps the safe error name', detail)
            if code == 'SAVE_START_FAILED':
                check(detail.get('status') == 503 and detail.get('why') == 'server' and detail.get('name') == 'Error',
                      'FS2 keeps HTTP status and the start failure category', detail)
        check(result['rejected'] and len(reports) == 6 and all(s not in json.dumps(reports)
              for s in ('PRIVATE_FS2', 'company', 'lastReal', 'home', 'cash', 'KYST2:')), 'FS2 rejects bad imports and sends no save or player text')
        print('errors:', errs[:3]); await br.close()

asyncio.run(main())
