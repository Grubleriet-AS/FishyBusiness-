"""The VHF radio in the game (steg 209, VHF3; ui/10y-vhf.js, docs/planer/vhf-tale.md V3), against stand-ins for WorkOS and Supabase
(as rttest.py), first a stand-in relay in the page (a WebSocket that records what the game sends and answers what the test says), then
the relay itself on this machine (tools/server/vhf/server.mjs, started as vhftest.py starts it) with small WebSocket clients in Python.

- Out for everyone (10.12.2026): without #vhf the radio is there all the same, but only the button till the talk is turned on: no
  ticket, no connection, no microphone; the handbook and the patch notes have it. The panel links to «VHF-tale» in the privacy policy.
- Hidden in the chart plotter (body.vplot, Jonas 10.12.2026).
- Only accounts from 13 listen or talk (Jonas 10.12.2026): a guest, or one whose age is not known to be 13, gets a ticket but no
  connection to the relay, and no PTT.
- Without a VHF on the boat she follows, the panel says where it is bought (the tackle shop), and nothing connects.
- On: a ticket, /vhf?t=…&o=…, the channel (C) and the position (P) once a second; the birth year asked once when the ticket says
  'age', saved with vhf_birth_year, and a fresh ticket (T) on the open connection; the channels 16, 06, 72, 77 and the lag's; the
  lag's lost: back to 16.
- The PTT: frames while held, the end when let go; ADPCM too while the relay asks; busy, nosend, nopos and cut shown; renew answered.
- Who talks: the name and the boat from the world's list; the dashboard's VHF shows the channel and TX/RX (G3._debug.vhfPaint).
- Closed when the talk is off, the page hidden, the game on another page, the boat without a VHF; not back soon after «replaced».
- The PTT at least 64 px in the thumb's reach, every other target at least 48 px, nothing over the phone's button, the dock or the
  throttle, in 800×1280 and 1280×800 (screenshots in tests/out/vhfui-*.png).
- The relay on this machine: the game is heard by an Opus and an ADPCM listener (the relay asks for ADPCM, the game sends both), and
  hears a sender in Python.
- (steg 211) Dual-watch: hidden till the relay says it knows it (hi.dw); «Lytt også på» with Av and every channel but the one she
  sends on; the choice goes to the relay ('W') after the channel and is kept on the device; the button says «L+16»; an over on the
  second channel stands with its channel and «Svar på 16» (48 px, nothing covered), which swaps the two ('C' 16, then 'W' 255);
  a tap on the second channel among the first's swaps too; Av turns it off.
- (steg 210, V4) Mute, block and report: on the line over the PTT after an over, the name and three buttons of 48 px; report takes two
  taps (the reasons on the line) and sends exactly the frames heard from that player (never what the player herself said) with
  vhf_report, mutes for me, and passes the relay's word on ('M'); a muted or blocked player's frames are not played and not kept;
  «Hørt nylig» in the panel with the same, and undo; mute is one tap and kept in the save; block is pub_block; the last 60 s and the
  last five only; turning the talk off forgets them. Against the relay on this machine the word stops a sender's over at once.
Prints OK or FEIL."""
from _env import GAME, BASE, OUT, boot
import asyncio, base64, hashlib, hmac, json, math, os, secrets, select, socket, struct, subprocess, sys, threading, time, urllib.request, wave
from playwright.async_api import async_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VDIR = os.path.join(ROOT, 'tools', 'server', 'vhf')
ORIGIN = BASE.rstrip('/')
TKEY = secrets.token_hex(32)
URL = (GAME if 'no3d' in GAME else GAME.replace('#notut', ',no3d#notut'))
URLV = URL.replace('#notut', ',vhf#notut')


def check(ok, what, extra=''):
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + json.dumps(extra, ensure_ascii=False, default=str)[:700]) if extra != '' else ''))


def ticket(pid, send=1, lag=0, key=TKEY):
    pay = 'V1.%s.%d.%d.%d.%s' % (pid, send, lag, int(time.time()) + 60, secrets.token_hex(8))
    return pay + '.' + hmac.new(key.encode(), pay.encode(), hashlib.sha256).hexdigest()


def free_port():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); p = s.getsockname()[1]; s.close(); return p


PORT = free_port()


def tone_wav(path, hz=1000, secs=4, rate=48000):
    with wave.open(path, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate)
        w.writeframes(b''.join(struct.pack('<h', int(12000 * math.sin(2 * math.pi * hz * i / rate))) for i in range(int(secs * rate))))


class WS:
    """A small WebSocket client (as vhftest.py's): binary and text up, the sound down as (id, distance, frame) and the text as dicts."""
    def __init__(self, tk, opus=1):
        self.sock = socket.create_connection(('127.0.0.1', PORT), timeout=5); self.buf = b''; self.snd = []; self.txt = []; self.closed = False; self.lock = threading.Lock()
        req = ('GET /vhf?t=%s&o=%d HTTP/1.1\r\nHost: 127.0.0.1:%d\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Key: %s\r\n'
               'Sec-WebSocket-Version: 13\r\nOrigin: %s\r\n\r\n') % (tk, opus, PORT, base64.b64encode(os.urandom(16)).decode(), ORIGIN)
        self.sock.sendall(req.encode())
        while b'\r\n\r\n' not in self.buf:
            c = self.sock.recv(4096)
            if not c: break
            self.buf += c
        head, _, self.buf = self.buf.partition(b'\r\n\r\n')
        self.status = int(head.split()[1]) if head.startswith(b'HTTP/') else 0
        if self.status == 101: threading.Thread(target=self._read, daemon=True).start()

    def send(self, data, op=2):
        n = len(data); mask = os.urandom(4)
        hdr = bytes([0x80 | op]) + (bytes([0x80 | n]) if n < 126 else bytes([0x80 | 126]) + struct.pack('>H', n))
        try:
            with self.lock: self.sock.sendall(hdr + mask + bytes(b ^ mask[i % 4] for i, b in enumerate(data)))
        except OSError: pass

    def _read(self):
        while not self.closed:
            try:
                r, _, _ = select.select([self.sock], [], [], 0.1)
                if r:
                    c = self.sock.recv(65536)
                    if not c: self.closed = True; break
                    self.buf += c
            except OSError: self.closed = True; break
            while len(self.buf) >= 2:
                op, n, o = self.buf[0] & 15, self.buf[1] & 127, 2
                if n == 126:
                    if len(self.buf) < 4: break
                    n = struct.unpack('>H', self.buf[2:4])[0]; o = 4
                if len(self.buf) < o + n: break
                pl, self.buf = self.buf[o:o + n], self.buf[o + n:]
                if op == 9: self.send(pl, 10)
                elif op == 8: self.closed = True; break
                elif op == 2: self.snd.append((pl[:5].hex(), pl[5], pl[6:]))
                elif op == 1: self.txt.append(json.loads(pl.decode()))

    def close(self):
        self.send(struct.pack('>H', 1000), 8); time.sleep(0.05)
        try: self.sock.close()
        except OSError: pass
        self.closed = True

    def pos(self, x, y): self.send(struct.pack('<BBii', 0x50, 0, int(round(x * 1e4)), int(round(y * 1e4))))
    def ch(self, n): self.send(bytes([0x43, n]))


def relay_start():
    if not os.path.isdir(os.path.join(VDIR, 'node_modules', 'ws')):
        subprocess.run(['npm', 'ci', '--omit=dev', '--no-audit', '--no-fund'], cwd=VDIR, capture_output=True)
    env = dict(os.environ, VHF_SECRET=secrets.token_hex(32), VHF_TEST_SECRET=TKEY, VHF_PORT=str(PORT), VHF_HOST='127.0.0.1', VHF_ORIGINS='https://detstorebla.no',
               VHF_TEST_ORIGINS=ORIGIN, VHF_PER_IP='200')
    p = subprocess.Popen(['node', os.path.join(VDIR, 'server.mjs')], env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    for _ in range(100):
        try: urllib.request.urlopen('http://127.0.0.1:%d/stats' % PORT, timeout=1).read(); return p
        except Exception: time.sleep(0.1)
    p.kill(); print('FEIL the relay did not start'); return None


def stats():
    return json.loads(urllib.request.urlopen('http://127.0.0.1:%d/stats' % PORT, timeout=2).read())


CFG = {'hosts': ['127.0.0.1', 'localhost'], 'supabaseUrl': 'https://sb.test', 'supabaseAnon': 'anon_test', 'workosClientId': 'client_test'}
AUTH = "window.DSB_AUTHKIT = {createClient: async () => ({getUser: () => ({id:'user_vhf', email:'vhf@test.no'}), getAccessToken: async () => 'tok_test', signIn: () => {}, signUp: () => {}, signOut: () => {}})};"
# the stand-in relay: a WebSocket for /vhf that records what is sent and is driven by the test (__ws[i]._open(), _text(o), _bin(a), _drop(code));
# and the microphone counted
FAKE = """(() => { const Real = window.WebSocket; window.__ws = []; window.__gum = 0;
  const md = navigator.mediaDevices; if (md && md.getUserMedia){ const g = md.getUserMedia.bind(md); md.getUserMedia = c => { window.__gum++; return g(c); }; }
  class F { constructor(u){ this.url = u; this.readyState = 0; this.sent = []; this.binaryType = 'blob'; window.__ws.push(this); }
    send(b){ this.sent.push(typeof b === 'string' ? b : Array.from(b instanceof ArrayBuffer ? new Uint8Array(b) : new Uint8Array(b.buffer, b.byteOffset, b.byteLength))); }
    close(c){ if (this.readyState === 3) return; this.readyState = 3; this.closedBy = c || 1000; setTimeout(() => this.onclose && this.onclose({code:c || 1000}), 0); }
    _open(){ this.readyState = 1; this.onopen && this.onopen({}); }
    _text(o){ this.onmessage && this.onmessage({data:JSON.stringify(o)}); }
    _bin(a){ this.onmessage && this.onmessage({data:new Uint8Array(a).buffer}); }
    _drop(code){ this.readyState = 3; this.onclose && this.onclose({code}); } }
  if (window.__fakeVhf) window.WebSocket = function(u, p){ if (/\\/vhf(\\?|$)/.test(String(u))) return new F(u); return new Real(u, p); };
  if (window.__fakeVhf) Object.assign(window.WebSocket, {CONNECTING:0, OPEN:1, CLOSING:2, CLOSED:3});
})();"""


def adpcm_frame(over, seq, flags=0):
    return [0x56, 2, seq & 255, seq >> 8, flags, over] + ([] if flags & 2 else [0, 0, 0] + [0x37] * 240)


async def layout(pg, tag):
    """The targets measured: the PTT, the radio's button and the panel's, and what they must not cover."""
    return await pg.evaluate("""() => { const r = e => { if (!e) return null; const b = e.getBoundingClientRect(); return b.width && b.height && getComputedStyle(e).visibility !== 'hidden' ? {x:b.x, y:b.y, w:b.width, h:b.height} : null; };
      const pan = document.getElementById('vhfPanel'), W = innerWidth, H = innerHeight;
      const small = pan && !pan.hidden ? [...pan.querySelectorAll('button, input')].map(e => [e.dataset.v || e.id, r(e)]).filter(x => x[1] && (x[1].h < 48 || x[1].w < 48)).map(x => [x[0], Math.round(x[1].w), Math.round(x[1].h)]) : [];
      const others = [...document.querySelectorAll('#phoneFab, #dock .dk-b, #helmThr, #logbook, #miniPlot, #hud')].map(e => [e.id || e.className, r(e)]).filter(x => x[1]);
      const mine = [['ptt', r(document.getElementById('vhfPtt'))], ['btn', r(document.getElementById('vhfBtn'))], ['line', r(document.getElementById('vhfLine'))]].filter(x => x[1]);
      const hit = (a, b) => a.x < b.x + b.w && b.x < a.x + a.w && a.y < b.y + b.h && b.y < a.y + a.h;
      const over = []; for (const [n, a] of mine) for (const [m, b] of others) if (hit(a, b)) over.push([n, m]);
      if (pan && !pan.hidden){ const pb = r(pan); for (const [n, a] of mine) if (n !== 'btn' && pb && hit(a, pb)) over.push([n, 'panel']); }
      // the free way from the PTT to the helm's own targets (steg 294: the PTT stands beside the telegraph): the wider of the gaps in x and
      // in y, below 0 when they overlap; «Fortøy» is shown while it is measured, it is hidden away from a quay
      const act = document.getElementById('helmAct'), ah = act && act.hidden, at = act && act.innerHTML; if (act && ah){ act.hidden = false; if (!act.textContent.trim()) act.textContent = 'Fortøy i Kristiansund'; }
      const P = r(document.getElementById('vhfPtt')), gap = {}; if (P && document.body.classList.contains('helm')) for (const k of ['helmThr', 'helmJoy', 'helmAct']){ const b = r(document.getElementById(k)); if (b) gap[k] = Math.round(Math.max(b.x - P.x - P.w, P.x - b.x - b.w, b.y - P.y - P.h, P.y - b.y - b.h)); }
      if (act && ah){ act.innerHTML = at; act.hidden = true; }
      return {W, H, ptt:P, btn:r(document.getElementById('vhfBtn')), panel:r(pan), small, over, gap}; }""")


async def set_helm(pg, on):
    """The boat steered by hand, as the screen has it: body.v3d.helm, held on while it is measured (ui/10d-helm.js takes 'helm' away at
    every tick when the hand is not on the helm, and the test has no 3D, so without this the throttle's place was never measured)."""
    await pg.evaluate("""on => { if (window.__helmKeep){ window.__helmKeep.disconnect(); window.__helmKeep = null; }
      const add = () => { if (!document.body.classList.contains('helm') || !document.body.classList.contains('v3d')) document.body.classList.add('v3d', 'helm'); };
      if (on){ add(); window.__helmKeep = new MutationObserver(add); window.__helmKeep.observe(document.body, {attributes:true, attributeFilter:['class']}); }
      else document.body.classList.remove('v3d', 'helm'); }""", on)
    await pg.wait_for_timeout(250)
    return await pg.evaluate("getComputedStyle(document.getElementById('helmThr')).display")


def at_helm(L):
    """The PTT at the helm: 64 px, in the thumb's reach, and at least 8 px free of the telegraph, the rudder and «Fortøy», on any side of them."""
    p, g = L['ptt'], L['gap']
    return bool(p) and p['w'] >= 64 and p['h'] >= 64 and thumb(L) and sorted(g) == ['helmAct', 'helmJoy', 'helmThr'] and min(g.values()) >= 8


def thumb(L):
    """The PTT's middle in the thumb's reach: the lower right in portrait, the right side's lower two thirds in landscape."""
    p = L['ptt']
    if not p: return False
    cx, cy = p['x'] + p['w'] / 2, p['y'] + p['h'] / 2
    return (cx > 0.6 * L['W'] and cy > 0.55 * L['H']) if L['H'] > L['W'] else (cx > 0.75 * L['W'] and cy > 0.35 * L['H'])


async def main():
    wav = os.path.join(OUT, 'vhfui-tone.wav'); tone_wav(wav)
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--use-fake-ui-for-media-stream', '--use-fake-device-for-media-stream', '--use-file-for-fake-audio-capture=' + wav,
                                           '--autoplay-policy=no-user-gesture-required'])
        W = {'ticket': 0, 'year': [], 'send': False, 'why': 'age', 'lag': True, 'until': None, 'real': False, 'reports': [], 'blocks': []}
        peers = []

        async def handle(route):
            req = route.request; fn = req.url.rsplit('/', 1)[-1]
            if fn == 'vhf_ticket':
                W['ticket'] += 1
                tk = ticket('bbbbbbbbbb', 1 if W['send'] else 0, 7 if W['lag'] else 0) if W['real'] else 'V1.bbbbbbbbbb.%d.%d.%d.%s.%s' % (1 if W['send'] else 0, 7 if W['lag'] else 0, int(time.time()) + 60, '0' * 16, 'f' * 64)
                return await route.fulfill(status=200, content_type='application/json', body=json.dumps({'t': tk, 'send': W['send'], 'why': None if W['send'] else W['why'], 'until': W['until'], 'lag': W['lag']}))
            if fn == 'vhf_birth_year':
                y = json.loads(req.post_data or '{}').get('y'); W['year'].append(y)
                if y and y <= time.localtime().tm_year - 13: W['send'] = True; W['why'] = None; return await route.fulfill(status=200, content_type='application/json', body='{"ok":true,"why":null}')
                return await route.fulfill(status=200, content_type='application/json', body='{"ok":false,"why":"young"}')
            if fn in ('pos_world', 'pos_near'): return await route.fulfill(status=200, content_type='application/json', body=json.dumps(peers))
            if fn == 'vhf_report':
                body = json.loads(req.post_data or '{}'); W['reports'].append(body)
                pay = 'M1.%s.%d.%s' % (body.get('who'), int(time.time()) + 60, secrets.token_hex(8))
                m = pay + '.' + hmac.new(TKEY.encode(), pay.encode(), hashlib.sha256).hexdigest()
                return await route.fulfill(status=200, content_type='application/json', body=json.dumps({'ok': True, 'why': None, 'muted': True, 'm': m}))
            if fn == 'pub_block':
                body = json.loads(req.post_data or '{}'); W['blocks'].append(body)
                return await route.fulfill(status=200, content_type='application/json', body='"ok"')
            if fn == 'pub_blocks':
                on = {}
                for x in W['blocks']: on[x.get('who')] = x.get('on_')
                return await route.fulfill(status=200, content_type='application/json', body=json.dumps([{'who': k, 'user': 'Per'} for k, v in on.items() if v]))
            if fn == 'tm_hello': return await route.fulfill(status=200, content_type='application/json', body='{"consent":true,"owned":[]}')
            if fn == 'save_get': return await route.fulfill(status=200, content_type='application/json', body='null')
            if fn == 'save_put2': return await route.fulfill(status=200, content_type='application/json', body='{"ok":true,"saved_at":"2026-12-08T10:00:00+00:00"}')
            if fn in ('rt_ticket', 'save_put3', 'save_head', 'save_put4', 'save_claim', 'save_beat'): return await route.fulfill(status=404, content_type='application/json', body='{"code":"PGRST202"}')
            await route.fulfill(status=200, content_type='application/json', body='null')

        async def page(url, vw, vh, fake=True, extra=''):
            ctx = await br.new_context(viewport={'width': vw, 'height': vh}, has_touch=True); pg = await ctx.new_page(); errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)))
            await pg.add_init_script(('window.__fakeVhf = true; window.DSB_VHF = "ws://127.0.0.1:9/vhf";' if fake else '') + 'window.DSB_CLOUD = %s;' % json.dumps(CFG) + AUTH + extra + FAKE)
            await pg.route('https://sb.test/**', handle)
            await boot(pg, url)
            return ctx, pg, errs

        # ---- without #vhf (out for everyone 10.12.2026): the radio is there, nothing connects till it is on; a guest gets no connection ----
        ctx, pg, errs = await page(URL, 1280, 800)
        await pg.evaluate("S.equip.vhf = true"); await pg.wait_for_timeout(2500)
        a = await pg.evaluate("({dock:!!document.getElementById('vhfDock'), ws:__ws.length, gum:__gum, on:vhfOn(), st:VHFR.state.st, a:VHFA.state})")
        check(a['dock'] and a['on'] and a['ws'] == 0 and a['gum'] == 0 and W['ticket'] == 0 and not any(a['a'].values()), 'uten #vhf (for alle fra 10.12.2026): radioen er der, men ingen billett, forbindelse eller mikrofon før talen slås på', a)
        hp = await pg.evaluate("(async () => { const hb = HB.some(t => t.id === 'vhftale'); PHONE.open('patch'); await new Promise(r => setTimeout(r, 400)); const txt = () => document.getElementById('phone').innerText; for (let k = 0; k < 40; k++){ for (let w = 0; w < 100 && document.querySelector('#phView #patchHenter'); w++) await new Promise(r => setTimeout(r, 50)); const m = document.querySelector('#phView [data-pa=patchmore]'); if (!m) break; m.click(); await new Promise(r => setTimeout(r, 50)); } const t = txt(); PHONE.show(false); return {hb, patch:t.includes('VHF-tale')}; })()")
        check(hp == {'hb': True, 'patch': True}, 'uten #vhf: VHF-tale i håndboka og patchnotes', hp)
        await pg.evaluate("VHFR.panel(true)"); await pg.wait_for_timeout(300)
        lk = await pg.evaluate("(() => { const a = document.querySelector('#vhfPanel a.vhf-link'); if (!a) return null; const r = a.getBoundingClientRect(); return {href:a.getAttribute('href'), h:Math.round(r.height)}; })()")
        check(lk is not None and lk['href'] == 'personvern.html#vhf' and lk['h'] >= 48, 'panelet lenker til «VHF-tale» i personvernerklæringen (48 px)', lk)
        # the chart plotter (body.vplot): the radio is hidden there (Jonas 10.12.2026); back in 3D it is there again
        pl = await pg.evaluate("(() => { const b = document.body, v = b.classList.contains('v3d'); b.classList.remove('v3d'); b.classList.add('vplot'); const d = getComputedStyle(document.getElementById('vhfDock')).display, w = document.getElementById('vhfBtn').getBoundingClientRect().width; b.classList.remove('vplot'); if (v) b.classList.add('v3d'); return {d, w, back:getComputedStyle(document.getElementById('vhfDock')).display}; })()")
        check(pl['d'] == 'none' and pl['w'] == 0 and pl['back'] != 'none', 'kartplotteren: radioen er skjult, og tilbake i 3D er den der igjen', pl)
        W['why'] = 'guest'; await pg.click('#vhfPanel [data-v=on]'); await pg.wait_for_timeout(2500)
        gu = await pg.evaluate("({ws:__ws.length, st:VHFR.state.st, ptt:!document.getElementById('vhfPtt').hidden, txt:document.getElementById('vhfPanel').innerText})")
        check(gu['ws'] == 0 and gu['st'] == 'gate' and not gu['ptt'] and W['ticket'] == 1 and 'Lag en konto' in gu['txt'], 'gjest: talen slått på gir ingen forbindelse (verken lytte eller snakke), og panelet sier at den er for kontoer fra 13 år', {k: v for k, v in gu.items() if k != 'txt'})
        W['why'] = 'age'
        # opened again from the home screen, the list starts at 20 again, and «Vis flere» is a touch target of 48 px (the check of PR #1087)
        ro = await pg.evaluate("(async () => { PHONE.open('patch'); await new Promise(r => setTimeout(r, 300)); for (let k = 0; k < 3; k++){ for (let w = 0; w < 100 && document.querySelector('#phView #patchHenter'); w++) await new Promise(r => setTimeout(r, 50)); const m = document.querySelector('#phView [data-pa=patchmore]'); if (m) m.click(); await new Promise(r => setTimeout(r, 100)); } const n0 = document.querySelectorAll('#phView .patchc').length; PHONE.open('home'); await new Promise(r => setTimeout(r, 300)); const t = document.querySelector('#phView .ph-app[data-a=patch]'); if (t) t.click(); else PHONE.dact('home', 'open', {a:'patch'}); await new Promise(r => setTimeout(r, 300)); const b = document.querySelector('#phView [data-pa=patchmore]'); return {n0, tile:!!t, n:document.querySelectorAll('#phView .patchc').length, h:b ? Math.round(b.getBoundingClientRect().height) : 0}; })()")
        check(ro['n0'] > 20 and ro['n'] == 20 and ro['h'] >= 48 and ro['tile'], 'Patchnotes åpnet på nytt fra hjemskjermen begynner på 20 igjen, og «Vis flere» er minst 48 px', ro)
        check(errs == [], 'sidefeil uten #vhf', errs); await ctx.close()

        shots = {}
        for (vw, vh) in ((800, 1280), (1280, 800)):
            tag = '%dx%d' % (vw, vh); W.update(ticket=0, year=[], send=False, why='age', lag=True, until=None, reports=[], blocks=[])
            ctx, pg, errs = await page(URLV, vw, vh)
            await pg.evaluate("localStorage.removeItem('kystfiske_vhf'); S.equip.vhf = false; VHFR.render()")
            me = await pg.evaluate("({x:S.boat.pos.x, y:S.boat.pos.y})")
            peers[:] = [{'id': i, 'boat': b, 'vtype': 'sjark', 'x': me['x'] + 0.5 + k * 0.2, 'y': me['y'], 'hd': 0, 'v': 0, 'st': 'port', 'age': 0, 'user': u, 'fs': 0}
                        for k, (i, u, b) in enumerate((('aaaaaaaaaa', 'Ola', 'Havbris'), ('cccccccccc', 'Kari', 'Sjøblomst'), ('dddddddddd', 'Per', 'Måken')))]
            await pg.evaluate("worldTick()"); await pg.wait_for_timeout(1500)
            # ---- nothing before it is used; without a VHF the panel says where it is bought ----
            a = await pg.evaluate("({dock:!!document.getElementById('vhfDock'), btn:!document.getElementById('vhfBtn').hidden, ptt:!document.getElementById('vhfPtt').hidden, ws:__ws.length, gum:__gum, a:VHFA.state, peers:PEERS.length})")
            await pg.click('#vhfBtn'); await pg.wait_for_timeout(300)
            txt = await pg.inner_text('#vhfPanel'); L0 = await layout(pg, tag)
            await pg.screenshot(path=os.path.join(OUT, 'vhfui-%s-utenvhf.png' % tag))
            check(a['dock'] and a['btn'] and not a['ptt'] and a['ws'] == 0 and a['gum'] == 0 and W['ticket'] == 0 and not any(a['a'].values()) and 'utstyrsbutikken' in txt and 'VHF-tale' not in txt.split('\n')[1:2],
                  tag + ': med #vhf bare knappen; ingen billett, forbindelse eller mikrofon; uten VHF på båten står det at den kjøpes i utstyrsbutikken', {'a': a, 'txt': txt[:160]})
            if tag == '800x1280':
                hp = await pg.evaluate("(async () => { const hb = HB.find(t => t.id === 'vhftale'); PHONE.open('patch'); await new Promise(r => setTimeout(r, 400)); const txt = () => document.getElementById('phone').innerText; for (let k = 0; k < 40; k++){ for (let w = 0; w < 100 && document.querySelector('#phView #patchHenter'); w++) await new Promise(r => setTimeout(r, 50)); const m = document.querySelector('#phView [data-pa=patchmore]'); if (!m) break; m.click(); await new Promise(r => setTimeout(r, 50)); } const t = txt(); PHONE.show(false); return {hb:!!hb, ch:hb && hb.ch, patch:t.includes('VHF-tale') && t.includes('PTT')}; })()")
                check(hp == {'hb': True, 'ch': 6, 'patch': True}, 'med #vhf: VHF-tale i håndboka (Sosialt og økonomi) og øverst i patchnotes', hp)
                await pg.evaluate("VHFR.panel(true)"); await pg.wait_for_timeout(200)
            # ---- the VHF on the boat: off by default; on without a known age of 13: a ticket, but no connection (Jonas 10.12.2026) ----
            await pg.evaluate("S.equip.vhf = true; VHFR.render()"); await pg.wait_for_timeout(1300)
            off = await pg.evaluate("({ws:__ws.length, tog:document.querySelector('#vhfPanel [data-v=on]') ? document.querySelector('#vhfPanel [data-v=on]').getAttribute('aria-pressed') : null})")
            await pg.click('#vhfPanel [data-v=on]'); await pg.wait_for_timeout(2500)
            g = await pg.evaluate("({ws:__ws.length, st:VHFR.state.st, yr:!!document.getElementById('vhfYear'), ptt:!document.getElementById('vhfPtt').hidden})")
            check(off['ws'] == 0 and off['tog'] == 'false' and W['ticket'] == 1 and g == {'ws': 0, 'st': 'gate', 'yr': True, 'ptt': False},
                  tag + ': av som standard; slått på uten kjent alder: én billett, ingen forbindelse og ingen PTT, og fødselsåret spørres', {'off': off, 'g': g, 'tickets': W['ticket']})
            await pg.screenshot(path=os.path.join(OUT, 'vhfui-%s-fodselsar.png' % tag)); L1 = await layout(pg, tag)
            if tag == '800x1280':
                # an answer under 13: nothing kept in the database (the stand-in answers 'young'), kept on the device so it is not asked
                # again, still no connection, and «Skrev du feil år?» brings the question back (the kontroll of steg 209)
                await pg.fill('#vhfYear', '2019'); await pg.click('#vhfPanel [data-v=year]'); await pg.wait_for_timeout(1500)
                yg = await pg.evaluate("({field:!!document.getElementById('vhfYear'), txt:document.getElementById('vhfPanel').innerText, ung:VHFR.state.ung, kept:JSON.parse(localStorage.getItem('kystfiske_vhf') || '{}').ung, re:!!document.querySelector('#vhfPanel [data-v=reyear]'), ws:__ws.length, st:VHFR.state.st})")
                await pg.click('#vhfPanel [data-v=reyear]'); await pg.wait_for_timeout(300)
                back = await pg.evaluate("!!document.getElementById('vhfYear')")
                check(not yg['field'] and 'fra 13 år' in yg['txt'] and yg['ung'] == 2019 and yg['kept'] and yg['kept'].get('y') == 2019 and yg['re'] and back and W['year'] == [2019]
                      and yg['ws'] == 0 and yg['st'] == 'gate' and not await pg.evaluate("VHFR.state.send"),
                      tag + ': under 13 år: ingen forbindelse (verken lytte eller snakke), året lagres ikke i databasen og spørres ikke igjen på enheten; «Skrev du feil år?» gir spørsmålet tilbake',
                      {'yg': {k: v for k, v in yg.items() if k != 'txt'}, 'back': back})
                W['year'].clear()
            await pg.fill('#vhfYear', '1990'); await pg.click('#vhfPanel [data-v=year]')
            await pg.wait_for_function("__ws.length === 1", timeout=10000)
            u = await pg.evaluate("__ws[0].url"); await pg.evaluate("__ws[0]._open(); __ws[0]._text({t:'hi', v:1, send:true, lag:true})")
            await pg.wait_for_timeout(3200)
            sent = await pg.evaluate("__ws[0].sent")
            P = [m for m in sent if isinstance(m, list) and m[0] == 0x50]; C = [m for m in sent if isinstance(m, list) and m[0] == 0x43]
            px = struct.unpack('<ii', bytes(P[0][2:10])) if P else None
            yr2 = await pg.evaluate("!!document.getElementById('vhfYear')")
            check(W['year'] == [1990] and W['ticket'] == 2 and '/vhf?t=V1.bbbbbbbbbb.1.7.' in u and ('&o=1' in u or '&o=0' in u) and C and C[0] == [0x43, 16]
                  and 3 <= len(P) <= 5 and all(len(m) == 10 for m in P) and px and abs(px[0] / 1e4 - me['x']) < 0.01 and abs(px[1] / 1e4 - me['y']) < 0.01
                  and not yr2 and await pg.evaluate("VHFR.state.send"),
                  tag + ': fødselsåret lagres med vhf_birth_year, så en ny billett som kan sende, /vhf?t=…&o=…, kanal 16 og posisjonen én gang i sekundet fra båten',
                  {'year': W['year'], 'tickets': W['ticket'], 'url': u[:60], 'C': C[:2], 'P': len(P), 'px': px, 'asked_after': yr2})
            # ---- the channels; the lag's lost: back to 16 ----
            n0 = len(await pg.evaluate("__ws[0].sent"))
            await pg.click('#vhfPanel [data-v=ch][data-c="72"]'); await pg.click('#vhfPanel [data-v=ch][data-c="255"]'); await pg.wait_for_timeout(200)
            await pg.evaluate("__ws[0]._text({t:'ch', ch:0})"); await pg.wait_for_timeout(300)
            C2 = [m for m in (await pg.evaluate("__ws[0].sent"))[n0:] if isinstance(m, list) and m[0] == 0x43]
            chips = await pg.evaluate("[...document.querySelectorAll('#vhfPanel [data-v=ch]')].map(e => e.textContent)")
            check([m[1] for m in C2] == [72, 255, 16] and chips == ['16', '06', '72', '77', 'Laget'] and await pg.evaluate("VHFR.state.ch") == 16,
                  tag + ': kanalene 16, 06, 72, 77 og lagets; valgt kanal går til reléet, og uten lag går den tilbake til 16', {'C': C2, 'chips': chips})
            await pg.screenshot(path=os.path.join(OUT, 'vhfui-%s-panel.png' % tag)); L2 = await layout(pg, tag)
            await pg.click('#vhfPanel [data-v=x]'); await pg.wait_for_timeout(200)
            # ---- the PTT: frames while held, the end when let go; the dashboard says TX ----
            b = await pg.evaluate("(() => { const r = document.getElementById('vhfPtt').getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2]; })()")
            n0 = len(await pg.evaluate("__ws[0].sent"))
            await pg.mouse.move(*b); await pg.mouse.down(); await pg.wait_for_timeout(1300)
            mid = await pg.evaluate("(() => { const c = document.createElement('canvas'); c.width = 256; c.height = 140; return {line:document.getElementById('vhfLine').textContent, tx:document.getElementById('vhfPtt').classList.contains('tx'), dash:G3._debug.vhfPaint(c), img:c.toDataURL()}; })()")
            await pg.screenshot(path=os.path.join(OUT, 'vhfui-%s-sender.png' % tag)); L3 = await layout(pg, tag)
            await pg.mouse.up(); await pg.wait_for_timeout(600)
            V = [m for m in (await pg.evaluate("__ws[0].sent"))[n0:] if isinstance(m, list) and m[0] == 0x56]
            check(len(V) >= 12 and V[-1][4] & 2 and len({m[5] for m in V}) == 1 and mid['tx'] and 'Sender' in mid['line'] and mid['dash'] == {'ch': '16', 'mode': 'TX'},
                  tag + ': PTT holdt sender rammer og sluttrammen når den slippes; linja sier «Sender på 16», og dashbordets VHF viser 16 og TX', {'frames': len(V), 'line': mid['line'], 'dash': mid['dash']})
            if tag == '1280x800':
                import base64 as b64
                open(os.path.join(OUT, 'vhfui-dash-tx.png'), 'wb').write(b64.b64decode(mid['img'].split(',', 1)[1]))
            # ---- a tap, not a hold: the line says the button is held ----
            await pg.mouse.down(); await pg.wait_for_timeout(120); await pg.mouse.up(); await pg.wait_for_timeout(300)
            tap = await pg.evaluate("document.getElementById('vhfLine').textContent")
            check('Hold knappen inne' in tap, tag + ': et kort trykk på PTT sier at knappen skal holdes inne', tap)
            # ---- ADPCM too while the relay asks ----
            await pg.evaluate("__ws[0]._text({t:'adpcm', on:true})"); n0 = len(await pg.evaluate("__ws[0].sent"))
            await pg.mouse.down(); await pg.wait_for_timeout(1200); await pg.mouse.up(); await pg.wait_for_timeout(500)
            V = [m for m in (await pg.evaluate("__ws[0].sent"))[n0:] if isinstance(m, list) and m[0] == 0x56 and not (m[4] & 2)]
            k1, k2 = sum(1 for m in V if m[1] == 1), sum(1 for m in V if m[1] == 2)
            await pg.evaluate("__ws[0]._text({t:'adpcm', on:false})"); ad = await pg.evaluate("VHFA.adpcm")
            opus = await pg.evaluate("VHFA.caps().then(c => c.opusEnc && c.opusDec)")
            check((k1 >= 10 and abs(k1 - k2) <= 2 if opus else k2 >= 10) and len({m[5] for m in V}) == 1 and ad is False,
                  tag + ': mens reléet ber om ADPCM, sender PTT begge kodekene i samme sending; etterpå bare Opus igjen', {'opus': k1, 'adpcm': k2, 'opus_caps': opus})
            # ---- busy, nosend, nopos, cut: shown short and plain ----
            async def answer(o, hold=True):
                if hold: await pg.mouse.down(); await pg.wait_for_timeout(500)
                await pg.evaluate("__ws[0]._text(%s)" % json.dumps(o)); await pg.wait_for_timeout(400)
                r = await pg.evaluate("({line:document.getElementById('vhfLine').hidden ? '' : document.getElementById('vhfLine').textContent, tx:VHFA.state.tx})")
                if hold: await pg.mouse.up(); await pg.wait_for_timeout(300)
                return r
            busy = await answer({'t': 'busy', 'ch': 16}); cut = await answer({'t': 'cut'}); nopos = await answer({'t': 'nopos'})
            W.update(send=False, why='muted', until='2026-12-09T10:00:00+00:00'); t0 = W['ticket']
            nos = await answer({'t': 'nosend'}); await pg.wait_for_timeout(500)
            T = [m for m in await pg.evaluate("__ws[0].sent") if isinstance(m, list) and m[0] == 0x54]
            check('Opptatt' in busy['line'] and not busy['tx'] and '30 sekunder' in cut['line'] and not cut['tx'] and 'posisjonen' in nopos['line'] and 'dempet' in nos['line'] and not nos['tx'] and W['ticket'] == t0 + 1 and len(T) == 1,   # (the first T on the connection: the year is given before it opens since 10.12.2026)
                  tag + ': svarene opptatt, 30 s, ingen posisjon og ikke lov å sende vises kort, og sendingen stopper', {'busy': busy, 'cut': cut, 'nopos': nopos, 'nosend': nos})
            W.update(send=True, why=None, until=None)
            # ---- renew: a fresh ticket on the open connection ----
            t0 = W['ticket']; await pg.evaluate("__ws[0]._text({t:'renew'})"); await pg.wait_for_timeout(600)
            T2 = [m for m in await pg.evaluate("__ws[0].sent") if isinstance(m, list) and m[0] == 0x54]
            check(W['ticket'] == t0 + 1 and len(T2) == 2 and await pg.evaluate("VHFR.state.send"), tag + ': reléet ber om ny billett, og spillet sender den (T)', {'tickets': W['ticket'] - t0, 'T': len(T2)})
            # ---- who talks: the name and the boat; the dashboard says RX ----
            await pg.evaluate("__ws[0]._bin([0xaa,0xaa,0xaa,0xaa,0xaa,0].concat(%s))" % json.dumps(adpcm_frame(9, 0, 1)))
            for i in range(1, 6): await pg.evaluate("__ws[0]._bin([0xaa,0xaa,0xaa,0xaa,0xaa,0].concat(%s))" % json.dumps(adpcm_frame(9, i)))
            await pg.wait_for_timeout(250)
            rx = await pg.evaluate("(() => { const c = document.createElement('canvas'); c.width = 256; c.height = 140; return {line:document.getElementById('vhfLine').textContent, cls:document.getElementById('vhfLine').className, rx:VHFR.state.rx, played:VHFA.stats().played, dash:G3._debug.vhfPaint(c)}; })()")
            await pg.screenshot(path=os.path.join(OUT, 'vhfui-%s-mottar.png' % tag)); L4 = await layout(pg, tag)
            await pg.evaluate("__ws[0]._bin([0xaa,0xaa,0xaa,0xaa,0xaa,0].concat(%s))" % json.dumps(adpcm_frame(9, 6, 2))); await pg.wait_for_timeout(300)
            rx2 = await pg.evaluate("VHFR.state.rx")
            check(rx['rx'] == 'aaaaaaaaaa' and rx['line'] == 'Ola · Havbris' and 'rx' in rx['cls'] and rx['played'] >= 4 and rx['dash'] == {'ch': '16', 'mode': 'RX'} and rx2 is None,
                  tag + ': den som snakker, står med spillernavn og båtnavn (ingen haill), lyden spilles, dashbordet viser RX, og sluttrammen tar det bort', {'rx': rx, 'after': rx2})
            # ---- V4 (steg 210): mute, block and report ----
            async def over_from(pid, n, frames=3):
                for i in range(frames): await pg.evaluate("__ws[0]._bin(%s)" % json.dumps([int(pid[k:k + 2], 16) for k in range(0, 10, 2)] + [0] + adpcm_frame(n, i, 1 if i == 0 else 0)))
                await pg.evaluate("__ws[0]._bin(%s)" % json.dumps([int(pid[k:k + 2], 16) for k in range(0, 10, 2)] + [0] + adpcm_frame(n, frames, 2))); await pg.wait_for_timeout(250)
            LN = "(() => { const l = document.getElementById('vhfLine'); return {hid:l.hidden, txt:l.textContent, cls:l.className, bs:[...l.querySelectorAll('button')].map(b => { const r = b.getBoundingClientRect(); return [b.dataset.v, Math.round(r.width), Math.round(r.height)]; })}; })()"
            ln = await pg.evaluate(LN); hd = await pg.evaluate("VHFR.state.heard")
            await pg.screenshot(path=os.path.join(OUT, 'vhfui-%s-linje.png' % tag)); L6 = await layout(pg, tag)
            check(not ln['hid'] and ln['txt'] == 'Ola · Havbris' and [b[0] for b in ln['bs']] == ['mute', 'block', 'rep'] and all(b[1] >= 48 and b[2] >= 48 for b in ln['bs'])
                  and [h['id'] for h in hd] == ['aaaaaaaaaa'] and hd[0]['frames'] == 7 and hd[0]['ms'] == 360,
                  tag + ': etter sendingen står navnet med Demp, Blokker og Rapporter (minst 48 px) over PTT; telefonen holder bare det som er hørt fra den spilleren (ikke det jeg selv sa)', {'line': ln, 'heard': hd})
            # report: two taps on the line (report, a reason); the clip is exactly the frames heard; muted for me; the relay's word goes on
            await pg.click('#vhfLine [data-v=rep]'); await pg.wait_for_timeout(200)
            # (the kontroll of steg 210: the reasons went away 8 s after the over; they stay till one is chosen)
            if tag == '800x1280': await pg.wait_for_timeout(8500)
            lr = await pg.evaluate(LN); await pg.screenshot(path=os.path.join(OUT, 'vhfui-%s-rapport.png' % tag)); L7 = await layout(pg, tag)
            n0 = len(await pg.evaluate("__ws[0].sent")); await pg.click('#vhfLine [data-v=why][data-i="1"]'); await pg.wait_for_timeout(700)
            rp = W['reports'][-1] if W['reports'] else {}; raw = base64.b64decode(rp.get('clip') or ''); fr = []; o = 3
            while o + 6 <= len(raw):
                t_, n_ = struct.unpack('<IH', raw[o:o + 6]); fr.append(list(raw[o + 6:o + 6 + n_])); o += 6 + n_
            want = [adpcm_frame(9, 0, 1)] + [adpcm_frame(9, i) for i in range(1, 6)] + [adpcm_frame(9, 6, 2)]
            Mw = [m for m in (await pg.evaluate("__ws[0].sent"))[n0:] if isinstance(m, list) and m[0] == 0x4d]
            st = await pg.evaluate("({muted:VHFR.state.muted, save:(S.vhfMute || []).map(m => m.id), heard:VHFR.state.heard.map(h => [h.id, h.frames]), line:document.getElementById('vhfLine').textContent})")
            check(not lr['hid'] and lr['txt'].startswith('Rapporter Ola for:') and [b[0] for b in lr['bs']] == ['why'] * 4 + ['rep'] and 'why' in lr['cls'] and all(b[1] >= 48 and b[2] >= 48 for b in lr['bs']) and len(W['reports']) == 1
                  and rp.get('who') == 'aaaaaaaaaa' and rp.get('why') == 1 and rp.get('ch') == 16 and abs(rp.get('secs', 0) - 0.4) < 0.05 and raw[:3] == b'VC1' and fr == want
                  and len(Mw) == 1 and bytes(Mw[0][1:]).decode().startswith('M1.aaaaaaaaaa.') and st['muted'] == ['aaaaaaaaaa'] and st['save'] == ['aaaaaaaaaa'] and st['heard'] == [['aaaaaaaaaa', 0]] and 'Rapporten er sendt' in st['line'],
                  tag + ': Rapporter er to trykk på linja (fire grunner, minst 48 px, som står til en er valgt); rapporten har nøyaktig rammene som ble hørt, demper spilleren for meg, og ordet fra databasen går til reléet (M)',
                  {'reasons': lr['bs'], 'report': {k: v for k, v in rp.items() if k != 'clip'}, 'frames': len(fr), 'same': fr == want, 'M': len(Mw), 'st': st})
            # muted: not played, not kept, not shown
            p0 = await pg.evaluate("({p:VHFA.stats().played, d:VHFR.state.dropped})"); await over_from('aaaaaaaaaa', 10, 3)
            p1 = await pg.evaluate("({p:VHFA.stats().played, d:VHFR.state.dropped, rx:VHFR.state.rx, heard:VHFR.state.heard.map(h => [h.id, h.frames])})")
            check(p1['p'] == p0['p'] and p1['d'] - p0['d'] == 4 and p1['rx'] is None and p1['heard'] == [['aaaaaaaaaa', 0]],
                  tag + ': en dempet spiller spilles ikke av, holdes ikke i minnet og vises ikke', {'before': p0, 'after': p1})
            # «Hørt nylig» in the panel, and undo
            await pg.evaluate("VHFR.panel(true)"); await pg.wait_for_timeout(250)
            pt = await pg.inner_text('#vhfPanel'); await pg.screenshot(path=os.path.join(OUT, 'vhfui-%s-hort.png' % tag)); L8 = await layout(pg, tag)
            await pg.click('#vhfPanel [data-v=unmute][data-id=aaaaaaaaaa]'); await pg.wait_for_timeout(200)
            un = await pg.evaluate("({muted:VHFR.state.muted, save:(S.vhfMute || []).length, btn:!!document.querySelector('#vhfPanel [data-v=mute][data-id=aaaaaaaaaa]')})")
            await pg.evaluate("VHFR.panel(false)"); await pg.wait_for_timeout(150)
            check('Hørt nylig' in pt and 'Ola · Havbris' in pt and 'Dempet · opphev' in pt and un == {'muted': [], 'save': 0, 'btn': True},
                  tag + ': «Hørt nylig» i panelet viser spilleren som dempet, og «opphev» tar dempingen bort', {'panel': pt[-220:], 'undo': un})
            # mute with one tap on the line, kept in the save
            await over_from('cccccccccc', 11, 3); lc = await pg.evaluate(LN)
            await pg.click('#vhfLine [data-v=mute]'); await pg.wait_for_timeout(300)
            mc = await pg.evaluate("({muted:VHFR.state.muted, kept:(localStorage.getItem('kystfiske_v2') || '').includes('\"vhfMute\":[{\"id\":\"cccccccccc\"')})")
            d0 = await pg.evaluate("VHFR.state.dropped"); await over_from('cccccccccc', 12, 2); d1 = await pg.evaluate("VHFR.state.dropped")
            check(lc['txt'] == 'Kari · Sjøblomst' and mc['muted'] == ['cccccccccc'] and mc['kept'] and d1 - d0 == 3,
                  tag + ': Demp er ett trykk på linja, gjelder med en gang og lagres i lagringen', {'line': lc['txt'], 'mute': mc, 'dropped': d1 - d0})
            # block from the panel: pub_block, then not heard; and undo
            await over_from('dddddddddd', 13, 3); await pg.evaluate("VHFR.panel(true)"); await pg.wait_for_timeout(250)
            await pg.click('#vhfPanel [data-v=block][data-id=dddddddddd]'); await pg.wait_for_timeout(700)
            bk = await pg.evaluate("VHFR.state.blocks"); d0 = await pg.evaluate("VHFR.state.dropped"); await over_from('dddddddddd', 14, 2); d1 = await pg.evaluate("VHFR.state.dropped")
            await pg.click('#vhfPanel [data-v=unblock][data-id=dddddddddd]'); await pg.wait_for_timeout(700)
            ub = await pg.evaluate("VHFR.state.blocks"); await pg.evaluate("VHFR.panel(false)")
            check(W['blocks'] == [{'who': 'dddddddddd', 'on_': True}, {'who': 'dddddddddd', 'on_': False}] and bk == ['dddddddddd'] and d1 - d0 == 3 and ub == [],
                  tag + ': Blokker i panelet bruker pub_block (som puben og lagkanalen), og den blokkerte høres ikke; «opphev» slipper henne inn igjen', {'calls': W['blocks'], 'blocks': bk, 'dropped': d1 - d0, 'after': ub})
            await pg.evaluate("VHFR.act('unmute', 'cccccccccc')")
            if tag == '800x1280':
                # the last 60 s only, and the last five who talked only
                await pg.evaluate("(() => { const id = [0xee,0xee,0xee,0xee,0xee,0]; for (let o = 0; o < 4; o++){ for (let i = 0; i < 280; i++){ const f = [0x56, 2, i & 255, i >> 8, i ? 0 : 1, 20 + o, 0, 0, 0].concat(new Array(240).fill(0x37)); __ws[0]._bin(id.concat(f)); } __ws[0]._bin(id.concat([0x56, 2, 24, 1, 2, 20 + o])); } })()")
                for k, pid in enumerate(('1111111111', '2222222222')): await over_from(pid, 30 + k, 1)
                cap = await pg.evaluate("({heard:VHFR.state.heard.map(h => [h.id, h.ms]), clip:VHFR.clip('eeeeeeeeee') ? VHFR.clip('eeeeeeeeee').secs : null})")
                check(len(cap['heard']) == 5 and cap['heard'][2] == ['eeeeeeeeee', 60000] and 'aaaaaaaaaa' not in [h[0] for h in cap['heard']] and cap['clip'] == 60,
                      tag + ': minnet holder de siste 60 sekundene fra hver av de fem siste som snakket, ikke mer', cap)
            # ---- the layout: the PTT in the thumb's reach, the targets big enough, nothing covered; in helm mode beside the telegraph ----
            thr = await set_helm(pg, True)
            await pg.screenshot(path=os.path.join(OUT, 'vhfui-%s-ror.png' % tag)); L5 = await layout(pg, tag)
            await set_helm(pg, False)
            Ls = {'utenvhf': L0, 'fodselsar': L1, 'panel': L2, 'sender': L3, 'mottar': L4, 'ror': L5, 'linje': L6, 'rapport': L7, 'hort': L8}
            bad = {k: {'small': v['small'], 'over': v['over']} for k, v in Ls.items() if v['small'] or v['over']}
            pt = L3['ptt']; shots[tag] = {k: (v['ptt'], v['btn']) for k, v in Ls.items()}
            check(thr != 'none' and at_helm(L5) and pt and pt['w'] >= 64 and pt['h'] >= 64 and thumb(L3) and L0['btn']['w'] >= 48 and L0['btn']['h'] >= 48 and L3['btn']['h'] >= 48 and not bad,
                  tag + ': PTT er minst 64 px i tommelsonen, ved rattet også og minst 8 px fra telegrafen, roret og «Fortøy», alle andre trykkflater minst 48 px, og ingenting dekker telefonknappen, knappelinja eller telegrafen', {'ptt': pt, 'ror': L5['ptt'], 'fri': L5['gap'], 'gass': thr, 'btn': L0['btn'], 'bad': bad})
            if tag == '1280x800':
                # a phone on its side (844×390): the PTT, the line and the panel on the screen, at the helm too, beside the throttle
                await pg.set_viewport_size({'width': 844, 'height': 390}); await pg.wait_for_timeout(300)
                low = {}
                for helm in (False, True):
                    if helm: await set_helm(pg, True)
                    await pg.wait_for_timeout(200); a = await layout(pg, 'lav')
                    await pg.screenshot(path=os.path.join(OUT, 'vhfui-844x390%s.png' % ('-ror' if helm else '')))
                    await pg.evaluate("VHFR.panel(true)"); await pg.wait_for_timeout(300); b = await layout(pg, 'lav')
                    await pg.screenshot(path=os.path.join(OUT, 'vhfui-844x390%s-panel.png' % ('-ror' if helm else '')))
                    await pg.evaluate("VHFR.panel(false)")
                    inside = lambda r: r and r['x'] >= 0 and r['y'] >= 0 and r['x'] + r['w'] <= a['W'] + 0.5 and r['y'] + r['h'] <= a['H'] + 0.5
                    if helm:
                        low['gass'] = await pg.evaluate("""() => { const r = id => { const e = document.getElementById(id); if (!e) return null; const b = e.getBoundingClientRect(); return b.width && getComputedStyle(e).display !== 'none' ? b : null; };
                          const hit = (a, b) => a && b && a.x < b.x + b.width && b.x < a.x + a.width && a.y < b.y + b.height && b.y < a.y + a.height;
                          const T = r('helmThr'), J = r('helmJoy'); return {thr:['camBtn', 'kinoBtn', 'kbBtn', 'phoneFab'].filter(k => hit(T, r(k))), joy:['hud', 'miniPlot', 'logbook'].filter(k => hit(J, r(k))), thrH:T && Math.round(T.height), joyW:J && Math.round(J.width)}; }""")
                    low['ror' if helm else 'vanlig'] = {'ptt': inside(a['ptt']), 'panel': inside(b['panel']), 'h': b['panel'] and round(b['panel']['h']), 'thumb': thumb(a) and (not helm or at_helm(a)), 'fri': a['gap'], 'over': a['over'], 'small': b['small']}
                await set_helm(pg, False); await pg.set_viewport_size({'width': vw, 'height': vh}); await pg.wait_for_timeout(300)
                G = low.pop('gass', {})
                check(not G.get('thr') and not G.get('joy') and G.get('thrH', 0) >= 120 and G.get('joyW', 0) >= 100,
                      '844x390 ved rattet: gasshendelen dekker ikke knappene oppe til høyre eller telefonknappen, og styrespaken ikke statusboksen eller kartet', G)
                check(all(v['ptt'] and v['panel'] and v['h'] >= 200 and v['thumb'] and not v['over'] and not v['small'] for v in low.values()),
                      '844x390 (telefon på tvers): PTT og panelet er på skjermen og nås med tommelen, også ved rattet ved siden av gassen, uten overlapp', low)
            # ---- (steg 211) dual-watch: «Lytt også på», «L+16», the channel on the line and «Svar på 16» ----
            WL = "__ws[__ws.length - 1]"
            await pg.evaluate("VHFR.panel(true)"); await pg.wait_for_timeout(200)
            hidden0 = await pg.evaluate("!document.querySelector('#vhfPanel [data-v=dw]')")
            await pg.evaluate(WL + "._text({t:'hi', v:1, send:true, lag:true, dw:true})"); await pg.wait_for_timeout(300)
            n0 = len(await pg.evaluate(WL + ".sent"))
            DWC = "[...document.querySelectorAll('#vhfPanel [data-v=dw]')].map(e => e.textContent + (e.getAttribute('aria-pressed') === 'true' ? '*' : ''))"
            c16 = await pg.evaluate(DWC)
            await pg.click('#vhfPanel [data-v=ch][data-c="255"]'); await pg.wait_for_timeout(150)
            await pg.click('#vhfPanel [data-v=dw][data-c="16"]'); await pg.wait_for_timeout(300)
            cL = await pg.evaluate(DWC)
            CW = lambda xs: [m[:2] for m in xs if isinstance(m, list) and m[0] in (0x43, 0x57)]
            sent1 = CW((await pg.evaluate(WL + ".sent"))[n0:])
            hd = await pg.evaluate("({hd:document.querySelector('#vhfPanel .vhf-hd span').textContent, st:(document.querySelector('#vhfPanel .vhf-st') || {}).textContent, btn:document.querySelector('#vhfBtn b').textContent, kept:JSON.parse(localStorage.getItem('kystfiske_vhf') || '{}').dw})")
            await pg.screenshot(path=os.path.join(OUT, 'vhfui-%s-dw-panel.png' % tag)); Ld1 = await layout(pg, tag)
            check(hidden0 and c16 == ['Av*', '06', '72', '77', 'Laget'] and cL == ['Av', '16*', '06', '72', '77'] and sent1 == [[0x43, 255], [0x57, 16]]
                  and hd == {'hd': 'Kanal Laget + 16', 'st': 'Lytter på laget og kanal 16. 16 går foran.', 'btn': 'L+16', 'kept': 16} and not Ld1['small'] and not Ld1['over'],
                  tag + ': dual-watch: skjult til reléet sier det kan (hi.dw); «Lytt også på» har Av og alle kanaler unntatt den man sender på; valget går til reléet (W) etter kanalen, huskes, og knappen viser «L+16»',
                  {'hidden0': hidden0, 'c16': c16, 'cL': cL, 'sent': sent1, 'hd': hd, 'bad': [Ld1['small'], Ld1['over']]})
            # the volume: a slider of 48 px at the top of the panel; heard at once, kept on the device; at 0 the button says the sound is off
            VS = "(v => { const i = document.getElementById('vhfVol'); i.value = v; i.dispatchEvent(new Event('input', {bubbles:true})); i.dispatchEvent(new Event('change', {bubbles:true})); })"
            VG = "({vol:VHFA.volume, gain:Math.round(VHFA.gain * 100) / 100, txt:document.getElementById('vhfVolV').textContent, still:document.getElementById('vhfBtn').classList.contains('stille'), kept:JSON.parse(localStorage.getItem('kystfiske_vhf') || '{}').vol})"
            v0 = await pg.evaluate("(() => { const i = document.getElementById('vhfVol'), r = i.getBoundingClientRect(), p = document.querySelector('#vhfPanel .vhf-tog').getBoundingClientRect(); return {v:+i.value, h:Math.round(r.height), w:Math.round(r.width), top:r.y < document.querySelector('#vhfPanel .vhf-chs').getBoundingClientRect().y}; })()")
            await pg.evaluate(VS + "(0)"); await pg.wait_for_timeout(250); vz = await pg.evaluate(VG)
            await pg.evaluate(VS + "(100)"); await pg.wait_for_timeout(250); vm = await pg.evaluate(VG)
            await pg.evaluate(VS + "(70)"); await pg.wait_for_timeout(250); vd = await pg.evaluate(VG)
            # a finger on the slider: the panel is not drawn again under it while an over starts (the kontroll of steg 211)
            n_el = await pg.evaluate("(() => { window.__vol = document.getElementById('vhfVol'); window.__vol.dispatchEvent(new PointerEvent('pointerdown', {bubbles:true})); return 1; })()")
            for i in range(3): await pg.evaluate(WL + "._bin([0xee,0xee,0xee,0xee,0xee,0].concat(%s))" % json.dumps(adpcm_frame(30, i, 1 if i == 0 else 0)))
            await pg.wait_for_timeout(1300); same = await pg.evaluate("document.getElementById('vhfVol') === window.__vol")
            await pg.evaluate("document.dispatchEvent(new PointerEvent('pointerup', {bubbles:true}))"); await pg.evaluate(WL + "._bin([0xee,0xee,0xee,0xee,0xee,0].concat(%s))" % json.dumps(adpcm_frame(30, 3, 2))); await pg.wait_for_timeout(1300)
            redrawn = await pg.evaluate("document.getElementById('vhfVol') !== window.__vol && /Lytter på/.test(document.querySelector('#vhfPanel .vhf-st').textContent)")
            check(same and redrawn, tag + ': mens fingeren er på volumglideren, tegnes ikke panelet på nytt under den (en sending som starter); når fingeren slipper, tegnes det', {'same': same, 'redrawn': redrawn})
            check(v0 == {'v': 70, 'h': 48, 'w': v0['w'], 'top': True} and v0['w'] >= 120 and vz == {'vol': 0, 'gain': 0, 'txt': 'Lyd av', 'still': True, 'kept': 0}
                  and vm['vol'] == 100 and 1.35 <= vm['gain'] <= 1.45 and vm['txt'] == '100 %' and not vm['still'] and vm['kept'] == 100 and vd['gain'] == 0.9 and vd['kept'] == 70,
                  tag + ': volumet: en glidebryter på 48 px øverst i panelet (70 som før), høres med en gang og huskes på enheten; på 0 sier knappen at lyden er av, 100 er litt høyere',
                  {'slider': v0, 'null': vz, 'max': vm, 'tilbake': vd})
            # the same volume in Innstillinger → Lyd (13.12.2026, Magnus' own feedback): the panel's value shows there, and a change there moves the panel's slider and the sound
            MS = "(v => { const i = document.querySelector('[data-mix=vhf]'); i.value = v; i.dispatchEvent(new Event('input', {bubbles:true})); i.dispatchEvent(new Event('change', {bubbles:true})); })"
            await pg.evaluate(VS + "(45)")
            ms = await pg.evaluate("(() => { PHONE.open('innst'); PHONE.dact('innst', 'sub', {s:'lyd'}); PHONE.render(); const a = {there:+document.querySelector('[data-mix=vhf]').value}; (" + MS + ")(30);"
                                   " return Object.assign(a, {panel:+document.getElementById('vhfVol').value, vol:VHFA.volume, kept:JSON.parse(localStorage.getItem('kystfiske_vhf') || '{}').vol}); })()")
            await pg.evaluate("(() => { (" + MS + ")(70); PHONE.show(false); VHFR.panel(true); })()"); await pg.wait_for_timeout(300)
            check(ms == {'there': 45, 'panel': 30, 'vol': 30, 'kept': 30}, tag + ': volumet i Innstillinger → Lyd er det samme som i radiopanelet, begge veier', ms)
            await pg.click('#vhfPanel [data-v=x]'); await pg.wait_for_timeout(200)
            await pg.evaluate(WL + "._text({t:'ov', id:'aaaaaaaaaa', ch:16})")
            for i in range(4): await pg.evaluate(WL + "._bin([0xaa,0xaa,0xaa,0xaa,0xaa,0].concat(%s))" % json.dumps(adpcm_frame(21, i, 1 if i == 0 else 0)))
            await pg.wait_for_timeout(250)
            LD = "(() => { const l = document.getElementById('vhfLine'), s = l.querySelector('.vhf-svar, [data-v=svar]'), r = s && s.getBoundingClientRect(); return {hid:l.hidden, tag:(l.querySelector('.vhf-tag') || {}).textContent, who:(l.querySelector('.vhf-who') || {}).textContent, svar:s ? [s.textContent, Math.round(r.width), Math.round(r.height)] : null, rxCh:VHFR.state.rxCh}; })()"
            d1 = await pg.evaluate(LD)
            await pg.screenshot(path=os.path.join(OUT, 'vhfui-%s-dw-linje.png' % tag)); Ld2 = await layout(pg, tag)
            n1 = len(await pg.evaluate(WL + ".sent"))
            await pg.click('#vhfLine [data-v=svar]'); await pg.wait_for_timeout(300)
            sent2 = CW((await pg.evaluate(WL + ".sent"))[n1:]); st2 = await pg.evaluate("({ch:VHFR.state.ch, dw:VHFR.state.dw, btn:document.querySelector('#vhfBtn b').textContent, svar:!!document.querySelector('#vhfLine [data-v=svar]')})")
            await pg.evaluate(WL + "._bin([0xaa,0xaa,0xaa,0xaa,0xaa,0].concat(%s))" % json.dumps(adpcm_frame(21, 4, 2))); await pg.wait_for_timeout(200)
            # 16 broke in and ended this over for her; the rest of it comes when 16 ends: played as a fresh start, not dropped (the kontroll)
            rs0 = await pg.evaluate("[VHFA.test.rx('aaaaaaaaaa'), VHFA.stats().played]")
            for i in range(8, 11): await pg.evaluate(WL + "._bin([0xaa,0xaa,0xaa,0xaa,0xaa,0].concat(%s))" % json.dumps(adpcm_frame(21, i)))
            await pg.wait_for_timeout(250); rs1 = await pg.evaluate("[VHFA.test.rx('aaaaaaaaaa'), VHFA.stats().played, VHFR.state.rx]")
            await pg.evaluate(WL + "._bin([0xaa,0xaa,0xaa,0xaa,0xaa,0].concat(%s))" % json.dumps(adpcm_frame(21, 11, 2))); await pg.wait_for_timeout(200)
            check(rs0[0] and rs0[0]['done'] and rs1[0] and not rs1[0]['done'] and rs1[0]['seq'] == 11 and rs1[1] - rs0[1] >= 2 and rs1[2] == 'aaaaaaaaaa',
                  tag + ': resten av en sending som 16 brøt inn i, spilles som en ny start (ny dekoder), og linja viser den', {'etter_slutt': rs0, 'resten': rs1})
            check(not d1['hid'] and d1['tag'] == '16' and d1['who'] == '16Ola · Havbris' and d1['svar'] and d1['svar'][0] == 'Svar på 16' and d1['svar'][1] >= 48 and d1['svar'][2] >= 48 and d1['rxCh'] == 16
                  and not Ld2['small'] and not Ld2['over'] and sent2 == [[0x43, 16], [0x57, 255]] and st2 == {'ch': 16, 'dw': 255, 'btn': '16+L', 'svar': False},
                  tag + ': en sending på den andre kanalen står med kanalen og «Svar på 16» (48 px, dekker ingenting); trykket bytter kanalene (C 16, så W 255), så neste PTT svarer der',
                  {'line': d1, 'bad': [Ld2['small'], Ld2['over']], 'sent': sent2, 'after': st2})
            # the lag's over now on the second channel: «Svar på Laget»; a tap on the second channel among the first's swaps too; Av turns it off
            await pg.evaluate(WL + "._text({t:'ov', id:'cccccccccc', ch:255})")
            for i in range(3): await pg.evaluate(WL + "._bin([0xcc,0xcc,0xcc,0xcc,0xcc,0].concat(%s))" % json.dumps(adpcm_frame(22, i, 1 if i == 0 else 0)))
            await pg.wait_for_timeout(250); d2 = await pg.evaluate(LD)
            await pg.evaluate(WL + "._bin([0xcc,0xcc,0xcc,0xcc,0xcc,0].concat(%s))" % json.dumps(adpcm_frame(22, 3, 2)))
            await pg.evaluate("VHFR.panel(true)"); await pg.wait_for_timeout(200); n2 = len(await pg.evaluate(WL + ".sent"))
            await pg.click('#vhfPanel [data-v=ch][data-c="255"]'); await pg.wait_for_timeout(200); st3 = await pg.evaluate("[VHFR.state.ch, VHFR.state.dw]")
            await pg.click('#vhfPanel [data-v=ch][data-c="255"]'); await pg.wait_for_timeout(100)
            await pg.click('#vhfPanel [data-v=ch][data-c="16"]'); await pg.wait_for_timeout(200)
            await pg.click('#vhfPanel [data-v=dw][data-c="0"]'); await pg.wait_for_timeout(300)
            sent3 = CW((await pg.evaluate(WL + ".sent"))[n2:]); st4 = await pg.evaluate("({ch:VHFR.state.ch, dw:VHFR.state.dw, btn:document.querySelector('#vhfBtn b').textContent, kept:JSON.parse(localStorage.getItem('kystfiske_vhf') || '{}').dw})")
            await pg.click('#vhfPanel [data-v=x]'); await pg.wait_for_timeout(200)
            check(d2['tag'] == 'L' and d2['svar'] and d2['svar'][0] == 'Svar på laget' and st3 == [255, 16] and sent3 == [[0x43, 255], [0x57, 16], [0x43, 16], [0x57, 255], [0x57, 0]] and st4 == {'ch': 16, 'dw': 0, 'btn': '16', 'kept': 0},
                  tag + ': lagets sending på den andre kanalen gir «Svar på laget»; et trykk på den andre kanalen blant kanalene bytter også; Av slår dual-watch av',
                  {'line': d2, 'swap': st3, 'sent': sent3, 'off': st4})
            # ---- closed: hidden, the game on another page, no VHF, off; «replaced» is not retried soon ----
            async def closes(do, undo):
                n = await pg.evaluate("__ws.length"); await pg.evaluate(do); await pg.wait_for_timeout(1500)
                shut = await pg.evaluate("__ws[%d].readyState === 3" % (n - 1)); await pg.evaluate(undo); await pg.wait_for_timeout(2600)
                back = await pg.evaluate("__ws.length") > n
                if back: await pg.evaluate("__ws[__ws.length - 1]._open(); __ws[__ws.length - 1]._text({t:'hi', v:1, send:true, lag:true})"); await pg.wait_for_timeout(200)
                return [shut, back]
            hid = await closes("Object.defineProperty(document, 'hidden', {configurable:true, get:() => true}); document.dispatchEvent(new Event('visibilitychange'))",
                               "delete document.hidden; document.dispatchEvent(new Event('visibilitychange'))")
            tab = await closes("TAB.held = true", "TAB.held = false")
            nov = await closes("S.equip.vhf = false", "S.equip.vhf = true")
            pttHid = await pg.evaluate("S.equip.vhf = false; VHFR.render(); const h = document.getElementById('vhfPtt').hidden; S.equip.vhf = true; VHFR.render(); h")
            n = await pg.evaluate("__ws.length"); await pg.evaluate("__ws[%d]._drop(4001)" % (n - 1)); await pg.wait_for_timeout(4000)
            rep = await pg.evaluate("__ws.length") == n
            await pg.evaluate("VHFR.panel(true)"); await pg.wait_for_timeout(200); await pg.click('#vhfPanel [data-v=on]'); await pg.wait_for_timeout(300)
            n = await pg.evaluate("__ws.length"); await pg.wait_for_timeout(2500); offs = await pg.evaluate("({n:__ws.length, last:__ws[__ws.length - 1].readyState, mic:VHFA.state.mic, st:VHFR.state.st, heard:VHFR.state.heard.length})")
            check(hid == [True, True] and tab == [True, True] and nov == [True, True] and pttHid and rep and offs['n'] == n and offs['last'] == 3 and offs['st'] == 'off' and offs['heard'] == 0,
                  tag + ': forbindelsen lukkes når siden skjules, spillet tas av en annen side, båten mangler VHF og talen slås av (og det som er hørt, glemmes), og kommer tilbake når det går; «replaced» prøves ikke straks igjen',
                  {'hidden': hid, 'tab': tab, 'novhf': nov, 'ptt_hidden': pttHid, 'replaced': rep, 'off': offs})
            check(errs == [], tag + ': sidefeil', errs)
            await ctx.close()

        # ---- the relay on this machine: the game heard by an Opus and an ADPCM listener, and hearing a sender ----
        relay = relay_start()
        if relay:
            try:
                W.update(ticket=0, year=[], send=True, why=None, lag=False, until=None, real=True)
                ctx, pg, errs = await page(URLV, 1280, 800, fake=False, extra="window.DSB_VHF = 'ws://127.0.0.1:%d/vhf';" % PORT)
                me = await pg.evaluate("({x:S.boat.pos.x, y:S.boat.pos.y})")
                lo, la, tx = WS(ticket('c1c1c1c1c1'), opus=1), WS(ticket('c2c2c2c2c2'), opus=0), WS(ticket('c3c3c3c3c3'), opus=0)
                for w, dx in ((lo, 1.0), (la, 2.0), (tx, 3.0)): w.pos(me['x'] + dx, me['y']); w.ch(16)
                await pg.evaluate("S.equip.vhf = true; VHFR.panel(true)"); await pg.wait_for_timeout(300); await pg.click('#vhfPanel [data-v=on]'); await pg.click('#vhfPanel [data-v=x]')
                await pg.wait_for_function("VHFR.state.st === 'open'", timeout=20000); await pg.wait_for_timeout(1500)
                s0 = stats(); ad = await pg.evaluate("VHFA.adpcm")
                b = await pg.evaluate("(() => { const r = document.getElementById('vhfPtt').getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2]; })()")
                await pg.mouse.move(*b); await pg.mouse.down(); await pg.wait_for_timeout(1500); await pg.mouse.up(); await pg.wait_for_timeout(800)
                got_o = [f for i, d, f in lo.snd if i == 'bbbbbbbbbb']; got_a = [f for i, d, f in la.snd if i == 'bbbbbbbbbb']
                opus = await pg.evaluate("VHFA.caps().then(c => c.opusEnc && c.opusDec)")
                check(s0['conns'] == 4 and s0['on'] == 4 and ad and len(got_a) >= 15 and all(f[1] == 2 for f in got_a if not f[4] & 2) and (not opus or sum(1 for f in got_o if f[1] == 1) >= 15) and got_a[-1][4] & 2,
                      'mot reléet lokalt: spillet kobler til med billetten, reléet ber om ADPCM fordi en lytter ikke har Opus, og PTT høres av begge, hver i sin kodek, med slutten',
                      {'stats': {k: s0[k] for k in ('conns', 'on', 'opus')}, 'adpcm_asked': ad, 'opus_listener': [f[1] for f in got_o], 'adpcm_listener': len(got_a), 'opus_caps': opus})
                await pg.wait_for_timeout(600)
                for i in range(8):
                    tx.send(struct.pack('<BBHBB', 0x56, 2, i, 1 if i == 0 else 0, 3) + bytes(3) + bytes([0x37]) * 240); await asyncio.sleep(0.06)
                await pg.wait_for_timeout(200)
                heard = await pg.evaluate("({rx:VHFR.state.rx, played:VHFA.stats().played})")
                tx.send(struct.pack('<BBHBB', 0x56, 2, 8, 2, 3)); await pg.wait_for_timeout(500)
                check(heard['rx'] == 'c3c3c3c3c3' and heard['played'] >= 7, 'mot reléet lokalt: spillet hører en sender på kanal 16 (ADPCM) og vet hvem det er', heard)
                # (V4) a report whose answer carries the relay's word (signed here as vhf_report signs it): the sender's over stops at once
                await pg.wait_for_timeout(600); lo.snd.clear(); tx.txt.clear()
                for i in range(4):
                    tx.send(struct.pack('<BBHBB', 0x56, 2, i, 1 if i == 0 else 0, 4) + bytes(3) + bytes([0x37]) * 240); await asyncio.sleep(0.06)
                await pg.wait_for_timeout(150); n_lo = len(lo.snd)
                await pg.evaluate("VHFR.act('rep', 'c3c3c3c3c3'); VHFR.act('why', 'c3c3c3c3c3', 0)"); await pg.wait_for_timeout(700)
                for i in range(4, 7):
                    tx.send(struct.pack('<BBHBB', 0x56, 2, i, 0, 4) + bytes(3) + bytes([0x37]) * 240); await asyncio.sleep(0.06)
                await pg.wait_for_timeout(300)
                mw = {'nosend': [m for m in tx.txt if m.get('t') == 'nosend'], 'lo_before': n_lo, 'lo_after': [f[4] for i_, d_, f in lo.snd[n_lo:]], 'mute': stats()['mute'], 'report': (W['reports'][-1] or {}).get('who') if W['reports'] else None}
                check(mw['nosend'] == [{'t': 'nosend'}] and mw['lo_before'] >= 3 and mw['lo_after'] == [2] and mw['mute'] == 1 and mw['report'] == 'c3c3c3c3c3',
                      'mot reléet lokalt: når rapporten gir terskelen, sender spillet ordet videre, og reléet stopper sendingen med en gang (lytteren får slutten, senderen «nosend»)', mw)
                await pg.evaluate("Object.defineProperty(document, 'hidden', {configurable:true, get:() => true}); document.dispatchEvent(new Event('visibilitychange'))")
                await pg.wait_for_timeout(1500); s1 = stats()
                check(s1['conns'] == 3, 'mot reléet lokalt: skjules siden, lukkes forbindelsen', s1['conns'])
                check(errs == [], 'sidefeil mot reléet', errs)
                for w in (lo, la, tx): w.close()
                await ctx.close()
            finally:
                relay.kill()
        await br.close()

asyncio.run(main())
