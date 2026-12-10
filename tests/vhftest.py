"""The VHF talk relay (steg 208, VHF2; tools/server/vhf/server.mjs, docs/planer/vhf-tale.md V2) on this machine, with small WebSocket
clients in Python that send frames in VHFA's format (ui/10y-vhf-audio.js, V1). No browser and no database: the tickets are made here
as vhf_ticket makes them (supabase/migrations/20261208090000_vhf_ticket.sql; sqltest checks that function).

- The way in: a good ticket opens; the same ticket again, a wrong signature, one run out, a wrong origin and a wrong path do not; a
  ticket from the test project opens only from the test edition's page, and its players never meet the production's.
- The channels: on 16 a boat 10 nm off hears clear, one 25 nm off hears with crackle, one 35 nm off hears nothing, nor one on 06;
  the sound goes on as it came with the sender's id and the distance in front. The lag's channel reaches a member 400 km off and
  no one of another lag; the lag's channel without a lag is refused.
- One at a time: a second sender within 30 nm gets «busy» and goes to no one; one 40 nm off may send, and a listener between them
  hears the first until it ends; the end gives the channel back, and so does an over whose frames stop; the lag's channel is one at
  a time for the whole lag. An over is cut at 30 s, the listeners get its end.
- Who may talk: a ticket that may only listen (a guest, silenced, under 13: vhf_ticket's send 0) hears but is not passed on; a fresh
  ticket on the open connection takes effect at once, one of another player is not taken.
- Opus or ADPCM: an Opus sender is asked for ADPCM too while a listener without Opus is in range, and told when not any more; each
  listener gets the codec she can play; an ADPCM-only sender is heard by all.
- Bad frames, a flood and text close the connection; the same player twice: the newest wins; the connection asks for a new ticket
  and closes without one; /stats has counts only and is not reached through Caddy; the relay writes no file and logs no id.
- (steg 211) Dual-watch ('W'): one on the lag's channel who listens on 16 too hears both, each over told by its channel first ('ov');
  an over on 16 breaks into one on the lag's channel (she gets its end, then 16, then the rest of the other), one on the lag's channel
  does not break into 16; two channels without 16: the first she caught; while she sends on hers she hears nothing on the other;
  'C' to the second channel turns it off (the swap is 'C' and 'W'), the lag's channel without a lag is 0, and so is a lag taken away.
- (steg 210, V4) The silence word from vhf_report ('M'), passed on by another player's game: an over going on stops at once (the
  listener gets its end, the sender «nosend», the rest goes to no one); a word with a wrong key, run out, or used before does nothing.
  The hour's counts go to the database (a stand-in here) signed with the realm's secret: talk seconds, overs, active channels, the
  most connections, and no id; the test realm without a database sends nothing.
Needs Node and the relay's ws (npm ci in tools/server/vhf; run here if it is missing). Prints OK or FEIL."""
import base64, hashlib, hmac, json, math, os, secrets, select, socket, struct, subprocess, sys, threading, time, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VDIR = os.path.join(ROOT, 'tools', 'server', 'vhf')
KEY, TKEY = secrets.token_hex(32), secrets.token_hex(32)
ORIGIN, TORIGIN = 'https://detstorebla.no', 'https://test.detstorebla.no'
NM = 1.852
RES = {}


def check(ok, what, extra=''):
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + json.dumps(extra, ensure_ascii=False, default=str)[:700]) if extra != '' else ''))


def ticket(pid, send=1, lag=0, exp=None, nonce=None, key=KEY):
    pay = 'V1.%s.%d.%d.%d.%s' % (pid, send, lag, exp or int(time.time()) + 60, nonce or secrets.token_hex(8))
    return pay + '.' + hmac.new(key.encode(), pay.encode(), hashlib.sha256).hexdigest()


def free_port():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); p = s.getsockname()[1]; s.close(); return p


PORT = free_port()


# the database's stand-in for the hour's counts (vhf_stats_put): what the relay posts, with its headers
DBPOSTS = []


def db_start():
    import http.server
    class H(http.server.BaseHTTPRequestHandler):
        def do_POST(self):
            n = int(self.headers.get('Content-Length') or 0); body = self.rfile.read(n)
            DBPOSTS.append({'path': self.path, 'apikey': self.headers.get('apikey'), 'auth': self.headers.get('Authorization'), 'body': body.decode()})
            self.send_response(200); self.send_header('Content-Type', 'application/json'); self.end_headers(); self.wfile.write(b'true')
        def log_message(self, *a): pass
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv.server_address[1]


def mword(p, key=KEY, exp=None, nonce=None):
    pay = 'M1.%s.%d.%s' % (p, exp or int(time.time()) + 60, nonce or secrets.token_hex(8))
    return b'M' + (pay + '.' + hmac.new(key.encode(), pay.encode(), hashlib.sha256).hexdigest()).encode()


def relay_start():
    if not os.path.isdir(os.path.join(VDIR, 'node_modules', 'ws')):
        subprocess.run(['npm', 'ci', '--omit=dev', '--no-audit', '--no-fund'], cwd=VDIR, capture_output=True)
    dbp = db_start()
    env = dict(os.environ, VHF_SECRET=KEY, VHF_TEST_SECRET=TKEY, VHF_PORT=str(PORT), VHF_HOST='127.0.0.1', VHF_ORIGINS=ORIGIN, VHF_TEST_ORIGINS=TORIGIN,
               VHF_PER_IP='200', VHF_PING_MS='1000', VHF_RENEW_MS='3000', VHF_AGE_MS='6000', VHF_DB_URL='http://127.0.0.1:%d/' % dbp, VHF_DB_KEY='anon_test', VHF_STATS_MS='1500')
    p = subprocess.Popen(['node', os.path.join(VDIR, 'server.mjs')], env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    for _ in range(100):
        try: urllib.request.urlopen('http://127.0.0.1:%d/stats' % PORT, timeout=1).read(); return p
        except Exception: time.sleep(0.1)
    p.kill(); print('FEIL the relay did not start', p.stdout.read()[-500:]); sys.exit(0)


def stats():
    return json.loads(urllib.request.urlopen('http://127.0.0.1:%d/stats' % PORT, timeout=2).read())


class WS:
    """A small WebSocket client: the handshake, binary and text frames up (masked), frames down; a thread reads, answers pings and
    keeps what came: the sound as (time, id, distance, frame) and the text as dicts."""
    def __init__(self, tk, origin=ORIGIN, path='/vhf', opus=1, renew=True):
        f = tk.split('.'); self.who = [f[1], int(f[2]), int(f[3]), TKEY if origin == TORIGIN else KEY] if len(f) == 7 else None; self.auto = renew
        self.sock = socket.create_connection(('127.0.0.1', PORT), timeout=5); self.buf = b''; self.snd = []; self.txt = []; self.close_code = None; self.lock = threading.Lock()
        req = ('GET %s?t=%s&o=%d HTTP/1.1\r\nHost: 127.0.0.1:%d\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Key: %s\r\n'
               'Sec-WebSocket-Version: 13\r\nOrigin: %s\r\n\r\n') % (path, tk, opus, PORT, base64.b64encode(os.urandom(16)).decode(), origin)
        self.sock.sendall(req.encode())
        while b'\r\n\r\n' not in self.buf:
            c = self.sock.recv(4096)
            if not c: break
            self.buf += c
        head, _, self.buf = self.buf.partition(b'\r\n\r\n')
        self.status = int(head.split()[1]) if head.startswith(b'HTTP/') else 0
        if self.status == 101: threading.Thread(target=self._read, daemon=True).start()
        else: self.sock.close()

    def send(self, data, op=2):
        n = len(data); mask = os.urandom(4)
        hdr = bytes([0x80 | op]) + (bytes([0x80 | n]) if n < 126 else bytes([0x80 | 126]) + struct.pack('>H', n))
        try:
            with self.lock: self.sock.sendall(hdr + mask + bytes(b ^ mask[i % 4] for i, b in enumerate(data)))
        except OSError: pass

    def _read(self):
        while self.close_code is None:
            try:
                r, _, _ = select.select([self.sock], [], [], 0.1)
                if r:
                    c = self.sock.recv(65536)
                    if not c: self.close_code = self.close_code or 1006; break
                    self.buf += c
            except OSError: self.close_code = self.close_code or 1006; break
            while len(self.buf) >= 2:
                op, n, o = self.buf[0] & 15, self.buf[1] & 127, 2
                if n == 126:
                    if len(self.buf) < 4: break
                    n = struct.unpack('>H', self.buf[2:4])[0]; o = 4
                if len(self.buf) < o + n: break
                pl, self.buf = self.buf[o:o + n], self.buf[o + n:]
                if op == 9: self.send(pl, 10)
                elif op == 8:
                    self.close_code = struct.unpack('>H', pl[:2])[0] if len(pl) >= 2 else 1005; self.send(pl[:2], 8)
                    try: self.sock.close()
                    except OSError: pass
                    break
                elif op == 2: self.snd.append((time.time(), pl[:5].hex(), pl[5], pl[6:]))
                elif op == 1:
                    m = json.loads(pl.decode()); self.txt.append(m)
                    if m.get('t') == 'renew' and self.auto and self.who: self.renew()   # as the game does: a fresh ticket on the open connection

    def close(self):
        self.send(struct.pack('>H', 1000), 8); time.sleep(0.05)
        try: self.sock.close()
        except OSError: pass
        self.close_code = self.close_code or 1000

    def renew(self, send=None, lag=None, other=None):
        if send is not None: self.who[1] = send
        if lag is not None: self.who[2] = lag
        self.send(b'T' + ticket(other or self.who[0], self.who[1], self.who[2], key=self.who[3]).encode())

    def pos(self, x, y): self.send(struct.pack('<BBii', 0x50, 0, int(round(x * 1e4)), int(round(y * 1e4))))
    def ch(self, n): self.send(bytes([0x43, n]))
    def dw(self, n): self.send(bytes([0x57, n]))
    def says(self, t): return [m for m in self.txt if m.get('t') == t]
    def clear(self): self.snd.clear(); self.txt.clear()


def vframe(over, seq, codec=1, flags=0, n=90):
    """A frame as VHFA makes it: 'V', codec, the number in the over, flags (1 first, 2 last), the over's number, the sound (a marker
    in the first byte: the codec)."""
    body = b'' if flags & 2 else bytes([codec]) + os.urandom(n - 1 if codec == 1 else 242)
    return struct.pack('<BBHBB', 0x56, codec, seq, flags, over) + body


def over(ws, n, frames=8, codec=1, dual=False, gap=0.06, end=True):
    for i in range(frames):
        ws.send(vframe(n, i, codec, 1 if i == 0 else 0))
        if dual: ws.send(vframe(n, i, 2, 1 if i == 0 else 0))
        time.sleep(gap)
    if end: ws.send(vframe(n, frames, codec, 2))


def wait(cond, t=3.0):
    t0 = time.time()
    while time.time() - t0 < t:
        if cond(): return True
        time.sleep(0.03)
    return cond()


def pid(): return secrets.token_hex(5)


def tune(ws, x, y, ch=16):
    ws.pos(x, y); ws.ch(ch); wait(lambda: ws.says('ch'), 2)


def main():
    p = relay_start(); X, Y = 500.0, 300.0
    try:
        # ---- the way in ----
        a, b = pid(), pid(); tk = ticket(a)
        A = WS(tk); again = WS(tk); bad = WS(ticket(b, key=secrets.token_hex(32))); old = WS(ticket(b, exp=int(time.time()) - 5))
        wrongO = WS(ticket(b), origin='https://evil.example'); wrongP = WS(ticket(b), path='/rt')
        testOnProd = WS(ticket(b, key=TKEY)); prodOnTest = WS(ticket(b), origin=TORIGIN); T1 = WS(ticket(b, key=TKEY), origin=TORIGIN)
        wait(lambda: A.says('hi') and T1.says('hi'))
        RES['in'] = [A.status, again.status, bad.status, old.status, wrongO.status, wrongP.status, testOnProd.status, prodOnTest.status, T1.status]
        hi = (A.says('hi') or [{}])[0]
        check(RES['in'] == [101, 401, 401, 401, 403, 404, 401, 401, 101] and hi.get('send') is True and hi.get('lag') is False and hi.get('chs') == [16, 6, 72, 77] and hi.get('max_s') == 30,
              'the way in: a good ticket opens and is greeted (may talk, no lag, the channels, 30 s); the same ticket again, a wrong signature, one run out, a wrong origin and a wrong path do not; a test ticket only from the test page', [RES['in'], hi])

        # ---- the public channels: the range and the distance ----
        L1, L2, L3, L4 = (WS(ticket(pid())) for _ in range(4))
        tune(A, X, Y); tune(L1, X + 10 * NM, Y); tune(L2, X, Y + 25 * NM); tune(L3, X + 35 * NM, Y); tune(L4, X + 1 * NM, Y, 6)
        tune(T1, X + 1 * NM, Y)   # the test edition's player beside her, on 16
        for w in (A, L1, L2, L3, L4, T1): w.clear()
        f0 = vframe(7, 0, 1, 1); A.send(f0); over(A, 7, 5, end=False); A.send(vframe(7, 6, 1, 2))
        wait(lambda: len(L1.snd) >= 7 and len(L2.snd) >= 7, 3); time.sleep(0.3)
        g = lambda w: [(s[1], s[2], s[3][1], s[3][4], s[3][5]) for s in w.snd]
        RES['pub'] = {'L1': g(L1)[:2] + g(L1)[-1:], 'n': [len(L1.snd), len(L2.snd), len(L3.snd), len(L4.snd), len(T1.snd), len(A.snd)], 'd2': L2.snd[0][2] if L2.snd else None}
        same = bool(L1.snd) and L1.snd[0][3] == f0 and L1.snd[0][1] == a
        d1, d2 = (L1.snd[0][2] if L1.snd else -1), RES['pub']['d2'] or -1
        check(same and RES['pub']['n'] == [7, 7, 0, 0, 0, 0] and abs(d1 - round(0.4 * 10 / 20 * 255)) <= 1 and abs(d2 - round((0.4 + 0.6 * 0.5) * 255)) <= 1 and L1.snd[-1][3][4] == 2,
              'channel 16: 10 nm off hears clear (0.2), 25 nm off with crackle (0.7), 35 nm off nothing, 1 nm off on 06 nothing, the test edition nothing, the sender not herself; the frame as it came with her id and the distance in front, and the end', RES['pub'])

        # ---- the lag's channel ----
        lagA = 42; M = WS(ticket(pid(), lag=lagA)); O = WS(ticket(pid(), lag=43)); N0 = WS(ticket(pid())); Sg = WS(ticket(pid(), lag=lagA))
        tune(Sg, X, Y, 255); tune(M, X + 400, Y - 300, 255); tune(O, X + 1, Y, 255); tune(N0, X + 1, Y, 255)
        RES['lagch'] = [Sg.says('ch')[-1]['ch'], M.says('ch')[-1]['ch'], N0.says('ch')[-1]['ch']]
        for w in (M, O, N0, Sg, L1): w.clear()
        over(Sg, 1, 6); wait(lambda: len(M.snd) >= 7, 3); time.sleep(0.2)
        RES['lag'] = [len(M.snd), len(O.snd), len(N0.snd), len(L1.snd), M.snd[0][2] if M.snd else None]
        check(RES['lagch'] == [255, 255, 0] and RES['lag'][:4] == [7, 0, 0, 0] and RES['lag'][4] == 102,
              "the lag's channel: a member 500 km off hears (0.4, the most crackle there is on it), another lag and a public channel do not; asked for without a lag it is 0", [RES['lagch'], RES['lag']])

        # ---- one at a time ----
        S1, S2, S3, Lm = (WS(ticket(pid())) for _ in range(4))
        tune(S1, X + 1000, Y); tune(S2, X + 1000 + 15 * NM, Y); tune(S3, X + 1000 + 40 * NM, Y); tune(Lm, X + 1000 + 20 * NM, Y)
        for w in (S1, S2, S3, Lm): w.clear()
        t1 = threading.Thread(target=over, args=(S1, 3, 20)); t1.start(); time.sleep(0.2)
        S2.send(vframe(9, 0, 1, 1)); S2.send(vframe(9, 1)); S3.send(vframe(4, 0, 1, 1))
        for i in range(1, 5): S3.send(vframe(4, i)); time.sleep(0.06)
        S3.send(vframe(4, 5, 1, 2))
        t1.join(); time.sleep(0.2)
        froms = [s[1] for s in Lm.snd]
        RES['one'] = {'busy2': S2.says('busy'), 'busy3': S3.says('busy'), 'lm': len(Lm.snd), 'kinds': sorted(set(froms))}
        st0 = stats()
        # after the end S2 may send; an over whose frames stop gives the channel back after 1.5 s
        S2.clear(); Lm.clear(); over(S2, 10, 3, end=False); time.sleep(0.2); n2 = len(Lm.snd)
        S1.clear(); S1.send(vframe(5, 0, 1, 1)); time.sleep(0.2); b1 = len(S1.says('busy'))
        time.sleep(1.8); S1.clear(); over(S1, 6, 2); time.sleep(0.2); b1b = len(S1.says('busy'))
        RES['one'].update({'n2': n2, 'busyWhileHeld': b1, 'busyAfterIdle': b1b, 'capt': st0['capt']})
        check(RES['one']['busy2'] == [{'t': 'busy', 'ch': 16}] and not RES['one']['busy3'] and RES['one']['lm'] == 21 and len(RES['one']['kinds']) == 1 and st0['capt'] >= 4 and n2 == 3 and b1 == 1 and b1b == 0,
              'one at a time on 16: a second sender 15 nm off gets «busy» (once) and goes to no one; one 40 nm off may send, but the listener between hears only the first until it ends; after the end the second may send; an over whose frames stop gives the channel back', RES['one'])
        # the lag's channel is one at a time for the whole lag, wherever the members are
        Sg.clear(); M.clear(); t1 = threading.Thread(target=over, args=(Sg, 2, 10)); t1.start(); time.sleep(0.15)
        M.send(vframe(1, 0, 1, 1)); t1.join(); time.sleep(0.1)
        RES['lag1'] = [M.says('busy'), len(Sg.snd)]
        check(RES['lag1'] == [[{'t': 'busy', 'ch': 255}], 0], "the lag's channel: one at a time for the whole lag, 500 km apart", RES['lag1'])

        # ---- who may talk ----
        Q = WS(ticket(pid(), send=0)); tune(Q, X + 2 * NM, Y); L1.clear(); Q.clear()
        over(Q, 1, 4); time.sleep(0.2)
        A.clear(); over(A, 20, 2); time.sleep(0.2)
        heardA = len(L1.snd)
        Np = WS(ticket(pid())); Np.ch(16); time.sleep(0.2); L1.clear(); over(Np, 1, 3); time.sleep(0.2)
        RES['listen'] = [Q.says('nosend'), heardA, len(Q.snd), Np.says('nopos'), len(L1.snd)]
        check(RES['listen'] == [[{'t': 'nosend'}], 3, 3, [{'t': 'nopos'}], 0], 'a ticket that may only listen (a guest, silenced, under 13) is told once and goes to no one, but hears the others; on a public channel an over without a position is not let out', RES['listen'])
        # a fresh ticket on the open connection: may talk now; one of another player is not taken; the lag follows the ticket
        Rn = WS(ticket(rid := pid(), send=0)); tune(Rn, X + 3 * NM, Y); L1.clear()
        Rn.renew(send=1, lag=42); time.sleep(0.2); over(Rn, 1, 2); time.sleep(0.2); heard = len(L1.snd)
        Rn.renew(other=pid()); time.sleep(0.5); L1.clear(); over(Rn, 2, 2); time.sleep(0.2); still = len(L1.snd)
        Rn.renew(lag=0); Rn.ch(255); time.sleep(0.3)
        RES['renew'] = [heard, still, Rn.says('ch')[-1]['ch'], stats()['renew']]
        check(RES['renew'][:3] == [3, 3, 0] and RES['renew'][3] >= 2, 'a fresh ticket on the open connection takes effect at once (may talk now), one of another player is not taken, and the lag follows the ticket', RES['renew'])
        # a fresh ticket that may not talk (silenced, banned) stops the over at once; a sender who goes stops hers; the listener gets the end
        Rv = WS(ticket(pid())); tune(Rv, X + 4 * NM, Y); L1.clear(); Rv.clear()
        over(Rv, 1, 3, end=False); n0 = len(L1.snd); Rv.renew(send=0); time.sleep(0.2); over(Rv, 1, 3, end=False); time.sleep(0.2)
        rv = [n0, [x[3][4] for x in L1.snd[n0:]], Rv.says('nosend')]
        time.sleep(0.5); Dp = WS(ticket(pid())); tune(Dp, X + 4 * NM, Y); L1.clear(); over(Dp, 1, 3, end=False); Dp.close(); time.sleep(0.4)
        RES['stop'] = rv + [[x[3][4] for x in L1.snd]]
        check(RES['stop'] == [3, [2], [{'t': 'nosend'}], [1, 0, 0, 2]], 'a fresh ticket that may not talk stops an over at once (the listener gets its end, the rest goes to no one); a sender who leaves mid-over gives the listeners its end', RES['stop'])

        # ---- Opus or ADPCM ----
        Po, La, Lo = WS(ticket(pid()), opus=1), WS(ticket(pid()), opus=0), WS(ticket(pid()), opus=1)
        tune(Po, X + 2000, Y); tune(Lo, X + 2000 + 5 * NM, Y); time.sleep(0.2); Po.pos(X + 2000, Y); time.sleep(0.2); before = list(Po.says('adpcm'))
        tune(La, X + 2000, Y + 5 * NM); Po.pos(X + 2000, Y); wait(lambda: Po.says('adpcm'), 2)
        for w in (La, Lo): w.clear()
        over(Po, 3, 4, dual=True); time.sleep(0.2)
        cod = lambda w: [s[3][1] for s in w.snd]; flg = lambda w: [s[3][4] for s in w.snd]
        RES['codec'] = {'before': before, 'asked': Po.says('adpcm'), 'La': cod(La), 'Lo': cod(Lo), 'endLa': flg(La)[-1:], 'endLo': flg(Lo)[-1:]}
        La.close(); time.sleep(0.2); Po.pos(X + 2000, Y); wait(lambda: len(Po.says('adpcm')) >= 2, 2)
        RES['codec']['off'] = Po.says('adpcm')[1:]
        Pa = WS(ticket(pid()), opus=0); La2 = WS(ticket(pid()), opus=0); tune(Pa, X + 2000, Y - 5 * NM); tune(La2, X + 2000 - 1, Y - 5 * NM); Lo.clear(); time.sleep(1.6)
        over(Pa, 1, 3, codec=2); time.sleep(0.2); RES['codec']['adpcmOnly'] = [cod(Lo), cod(La2), Pa.says('adpcm')]
        Pa.close(); La2.close(); time.sleep(0.2)
        # an Opus sender whose encoder fails mid-over goes on in ADPCM: the Opus listener gets it after 0.25 s without Opus; an Opus sender
        # asked for ADPCM mid-over sends both, and the Opus listener still gets only Opus
        Lo.clear(); over(Po, 4, 3, end=False); time.sleep(0.4); [Po.send(vframe(4, 3 + i, 2)) or time.sleep(0.06) for i in range(3)]; Po.send(vframe(4, 6, 2, 2)); time.sleep(0.2)
        RES['codec']['fallback'] = cod(Lo)
        time.sleep(0.5); Lo.clear(); over(Po, 5, 3, end=False); over(Po, 5, 3, dual=True); time.sleep(0.2); RES['codec']['midask'] = cod(Lo)
        c = RES['codec']
        check(c['before'] == [] and c['asked'] == [{'t': 'adpcm', 'on': True}] and c['La'] == [2, 2, 2, 2, 1] and c['Lo'] == [1, 1, 1, 1, 1] and c['endLa'] == [2] and c['endLo'] == [2]
              and c['off'] == [{'t': 'adpcm', 'on': False}] and c['adpcmOnly'] == [[2, 2, 2, 2], [2, 2, 2, 2], []] and c['fallback'] == [1, 1, 1, 2, 2, 2, 2] and c['midask'] == [1, 1, 1, 1, 1, 1, 1],
              'Opus or ADPCM: an Opus sender is asked for ADPCM too when one in range cannot play Opus, and told when no one needs it; the listener without Opus gets ADPCM, the one with Opus gets Opus, both the end; an ADPCM-only sender is heard by all; an Opus sender whose Opus fails mid-over is heard in ADPCM, and one who adds ADPCM mid-over is still heard in Opus by the Opus listener', c)

        # ---- the 30 s ----
        C1, CL = WS(ticket(pid())), WS(ticket(pid())); tune(C1, X + 3000, Y); tune(CL, X + 3000 + 1, Y); C1.clear(); CL.clear()
        t0 = time.time(); i = 0
        while time.time() - t0 < 32.5 and not C1.says('cut'):
            C1.send(vframe(8, i, 1, 1 if i == 0 else 0)); i += 1; time.sleep(0.06)
            if i % 50 == 0: C1.pos(X + 3000, Y)
        tcut = time.time() - t0; n_at = len(CL.snd)
        for j in range(5): C1.send(vframe(8, i + j)); time.sleep(0.06)
        time.sleep(0.2)
        after = len(CL.snd) - n_at
        C1.send(vframe(9, 0, 1, 1)); C2 = WS(ticket(pid())); tune(C2, X + 3000 + 2, Y); over(C2, 1, 2); time.sleep(0.2)
        RES['cut'] = {'again': C1.says('busy'), 'other': C2.says('busy'), 'cut_s': round(tcut, 1), 'said': C1.says('cut'), 'last_flag': CL.snd[n_at - 1][3][4] if n_at else None, 'after': after, 'frames': n_at, 'st': stats()['cut']}
        check(30.0 <= tcut <= 31.6 and RES['cut']['again'] == [{'t': 'busy', 'ch': 16}] and RES['cut']['other'] == [] and RES['cut']['said'] == [{'t': 'cut'}] and RES['cut']['last_flag'] == 2 and RES['cut']['after'] == 0 and RES['cut']['st'] == 1,
              'an over is cut at 30 s: the sender is told, the listeners get its end, what she sends after it goes to no one, she may not start again at once, and another may', RES['cut'])

        # ---- bad frames, a flood, text, the same player twice, the ticket asked for again ----
        Bd = WS(ticket(pid())); [Bd.send(b'V\x09' + b'\x00' * 10) for _ in range(25)]; wait(lambda: Bd.close_code, 3)
        Tx = WS(ticket(pid())); [Tx.send(b'{"hi":1}', 1) for _ in range(25)]; wait(lambda: Tx.close_code, 3)
        Fl = WS(ticket(pid())); tune(Fl, X + 4000, Y); d0 = stats()['drop']
        for _ in range(400): Fl.send(b'P\x00' + struct.pack('<ii', int((X + 4000) * 1e4), int(Y * 1e4)))
        wait(lambda: Fl.close_code, 3); d1 = stats()['drop']
        u = pid(); W1 = WS(ticket(u)); time.sleep(0.2); W2 = WS(ticket(u)); wait(lambda: W1.close_code, 3)
        Ag = WS(ticket(pid()), renew=False); wait(lambda: Ag.says('renew'), 6); wait(lambda: Ag.close_code, 6)
        RES['guard'] = [Bd.close_code, Tx.close_code, Fl.close_code, d1 - d0 > 100, W1.close_code, W2.close_code, Ag.says('renew'), Ag.close_code]
        check(RES['guard'] == [1008, 1008, 1008, True, 4001, None, [{'t': 'renew'}], 4002],
              'bad frames, text and a flood close the connection (the flood is dropped first); the same player twice: the newest page wins; the connection asks for a fresh ticket, and without one it closes (4002)', RES['guard'])

        # ---- (steg 210, V4) the silence word: another player's game passes it on, and the over going on stops at once ----
        Ms, Ml, Mo = WS(ticket(pid())), WS(ticket(pid())), WS(ticket(pid()))
        msid = None
        for w in (Ms, Ml, Mo): tune(w, X + 4400, Y + (0 if w is Ms else 2 * NM))
        Ml.clear(); Ms.clear()
        mu0 = stats().get('mute', 0)
        over(Ms, 2, 3, end=False); n0 = len(Ml.snd)
        # (the sender's id is what the listener got in front of the sound)
        msid = Ml.snd[0][1] if Ml.snd else None
        Mo.send(mword(msid, key=TKEY)); Mo.send(mword(msid, exp=int(time.time()) - 5)); time.sleep(0.2)
        bad = [len(Ml.snd) - n0, Ms.says('nosend'), stats().get('mute', 0) - mu0]
        w = mword(msid); Mo.send(w); time.sleep(0.25)
        after = [[x[3][4] for x in Ml.snd[n0:]], Ms.says('nosend')]
        over(Ms, 2, 3, end=False); time.sleep(0.2); n1 = len(Ml.snd)
        Mo.send(w); time.sleep(0.2)
        RES['mword'] = {'bad': bad, 'heard': n0, 'after': after, 'more': n1 - n0, 'again': stats().get('mute', 0) - mu0, 'open': [Mo.close_code, Ms.close_code]}
        check(RES['mword'] == {'bad': [0, [], 0], 'heard': 3, 'after': [[2], [{'t': 'nosend'}]], 'more': 1, 'again': 1, 'open': [None, None]},
              'the silence word (vhf_report, passed on by another game as M): the over going on stops at once (the listener gets its end, the sender «nosend», the rest goes to no one); a wrong key, a word run out and a word used before do nothing', RES['mword'])
        for w_ in (Ms, Ml, Mo): w_.close()
        # ---- (steg 211) dual-watch: the lag's channel and 16 at once, 16 first ----
        XD = X + 4200; Dg, G, G2, P16, P6 = WS(ticket(pid(), lag=77)), WS(ticket(pid(), lag=77)), WS(ticket(pid(), lag=77)), WS(ticket(pid())), WS(ticket(pid()))
        tune(Dg, XD, Y, 255); tune(G, XD + 200, Y, 255); tune(G2, XD + 1, Y, 255); tune(P16, XD + 2 * NM, Y); tune(P6, XD + 1 * NM, Y, 6)
        Dg.dw(16); wait(lambda: Dg.says('dw'), 2); dwSaid, hiDw = Dg.says('dw'), (Dg.says('hi') or [{}])[0].get('dw')
        for w in (Dg, G, G2, P16, P6): w.clear()
        over(G, 1, 4); time.sleep(0.15); over(P16, 1, 4); time.sleep(0.15); over(P6, 1, 4); time.sleep(0.3)
        tag = lambda w: [(s[1], s[3][4]) for s in w.snd]
        ids = {}
        for s_ in Dg.snd: ids.setdefault(s_[1], len(ids))
        RES['dw1'] = {'dw': dwSaid, 'hi': hiDw, 'ov': [(m['ch']) for m in Dg.says('ov')], 'n': len(Dg.snd), 'kinds': len(ids), 'g2ov': G2.says('ov')}
        check(RES['dw1'] == {'dw': [{'t': 'dw', 'ch': 16}], 'hi': True, 'ov': [255, 16], 'n': 10, 'kinds': 2, 'g2ov': []},
              "dual-watch: the relay says it knows it (hi.dw); on the lag's channel with 16 too she hears an over on each, told its channel first ('ov'), and nothing on 06; one without dual-watch is told nothing", RES['dw1'])
        gid = Dg.snd[0][1] if Dg.snd else None; sid = Dg.snd[5][1] if len(Dg.snd) > 5 else None
        # 16 breaks in: the lag's over ends for her, 16 is heard, then the rest of the lag's over; the other member hears all of it
        for w in (Dg, G2): w.clear()
        tg = threading.Thread(target=over, args=(G, 2, 30)); tg.start(); time.sleep(0.5); over(P16, 2, 6); tg.join(); time.sleep(0.3)
        seq = []
        for i_, f_ in tag(Dg):
            k = ('G' if i_ == gid else 'S' if i_ == sid else '?') + ('e' if f_ & 2 else '')
            if not seq or seq[-1][0] != k: seq.append([k, 1])
            else: seq[-1][1] += 1
        # (the end the relay makes is numbered after the last frame she got, so the game takes it: the kontroll of steg 211)
        gs = [(s_[3][2] | (s_[3][3] << 8), s_[3][4]) for s_ in Dg.snd if s_[1] == gid]; ie = next((i for i, x in enumerate(gs) if x[1] & 2), None)
        RES['dw2'] = {'seq': [k for k, _ in seq], 'ov': [m['ch'] for m in Dg.says('ov')], 'g2': len(G2.snd), 'prio': stats().get('prio'), 'endSeq': gs[ie - 1:ie + 1] if ie else None}
        check(RES['dw2']['seq'] == ['G', 'Ge', 'S', 'Se', 'G', 'Ge'] and RES['dw2']['ov'] == [255, 16, 255] and RES['dw2']['g2'] == 31 and RES['dw2']['prio'] == 1
              and RES['dw2']['endSeq'] and RES['dw2']['endSeq'][1][0] == RES['dw2']['endSeq'][0][0] + 1,
              "16 goes first: an over on 16 breaks into the lag's (she gets its end at once, numbered after the last frame she got, then 16, then the rest of the lag's, each told), and the member without dual-watch hears the lag's whole", RES['dw2'])
        # the lag's over does not break into 16
        Dg.clear(); tp = threading.Thread(target=over, args=(P16, 3, 20)); tp.start(); time.sleep(0.4); over(G, 3, 4); tp.join(); time.sleep(0.3)
        RES['dw3'] = [len([s_ for s_ in Dg.snd if s_[1] == sid]), len([s_ for s_ in Dg.snd if s_[1] == gid])]
        check(RES['dw3'] == [21, 0], "an over on the lag's channel does not break into one on 16 (she hears 16 to its end)", RES['dw3'])
        # two channels without 16: the first she caught
        Dg.dw(6); wait(lambda: Dg.says('dw')[-1:] == [{'t': 'dw', 'ch': 6}], 2); time.sleep(0.5); Dg.clear()
        tp = threading.Thread(target=over, args=(P6, 4, 15)); tp.start(); time.sleep(0.3); over(G, 4, 4); tp.join(); time.sleep(0.3)
        RES['dw4'] = [len(Dg.snd), len([s_ for s_ in Dg.snd if s_[1] == gid])]
        check(RES['dw4'] == [16, 0], 'two channels without 16: she hears the first she caught to its end, never two at once', RES['dw4'])
        # while she sends on hers, she hears nothing on the other: the over on 16 ends for her when she presses
        Dg.dw(16); wait(lambda: Dg.says('dw')[-1:] == [{'t': 'dw', 'ch': 16}], 2); time.sleep(0.5); Dg.clear(); G.clear()
        tp = threading.Thread(target=over, args=(P16, 5, 25)); tp.start(); time.sleep(0.4); n_before = len(Dg.snd)
        over(Dg, 1, 6); n_after = len(Dg.snd); tp.join(); time.sleep(0.3)
        mid = [s_[3][4] for s_ in Dg.snd[n_before:n_after]]
        RES['dw5'] = {'g': len(G.snd), 'mid': mid}
        check(RES['dw5']['g'] == 7 and mid == [2], 'while she sends on the lag\'s channel the over on 16 ends for her (its end, then nothing), and the lag hears her', RES['dw5'])
        # the swap: 'C' to the second channel turns it off, then 'W' puts the old one there; the lag's channel without a lag is 0
        # dual-watch turned on in the middle of an over on the other channel: she is told which channel it is on
        Dg.dw(0); time.sleep(0.2); Dg.ch(16); wait(lambda: Dg.says('ch')[-1:] == [{'t': 'ch', 'ch': 16}], 2); time.sleep(0.5); Dg.clear()
        tp = threading.Thread(target=over, args=(P16, 6, 12)); tp.start(); time.sleep(0.3); Dg.dw(255); time.sleep(0.2); midov = Dg.says('ov'); tp.join(); time.sleep(0.3)
        check(midov == [{'t': 'ov', 'id': sid, 'ch': 16}], 'dual-watch turned on in the middle of an over on the other channel: she is told which channel it is on', midov)
        Dg.ch(255); Dg.dw(0); time.sleep(0.6)
        Dg.clear(); Dg.ch(16); Dg.dw(255); time.sleep(0.3)
        sw = [Dg.says('ch'), Dg.says('dw')]
        Dg.dw(16); Np2 = WS(ticket(pid())); tune(Np2, XD, Y); Np2.dw(255); time.sleep(0.3)
        sw += [Dg.says('dw')[-1:], Np2.says('dw')]
        Dg.dw(255); time.sleep(0.2); Dg.renew(lag=0); time.sleep(0.3); sw.append(Dg.says('dw')[-1:])
        RES['dw6'] = sw
        check(sw == [[{'t': 'ch', 'ch': 16}], [{'t': 'dw', 'ch': 255}], [{'t': 'dw', 'ch': 0}], [{'t': 'dw', 'ch': 0}], [{'t': 'dw', 'ch': 0}]],
              "the swap: 'C' to the second channel, then 'W' the old one; the second channel the same as hers is 0, the lag's channel without a lag is 0, and a lag taken away turns it off", RES['dw6'])
        for w in (Dg, G, G2, P16, P6, Np2): w.close()

        # ---- (steg 210, V4) the hour's counts to the database, signed ----
        wait(lambda: any('"overs"' in x['body'] for x in DBPOSTS), 4)
        P = [x for x in DBPOSTS if x['path'] == '/rest/v1/rpc/vhf_stats_put']
        last = json.loads(P[-1]['body']) if P else {}
        body = last.get('body') or ''; B = json.loads(body) if body else {}
        sigok = bool(body) and hmac.new(KEY.encode(), body.encode(), hashlib.sha256).hexdigest() in str(last.get('sig')).split('.')
        tsig = any(hmac.new(TKEY.encode(), (json.loads(x['body']).get('body') or '').encode(), hashlib.sha256).hexdigest() in str(json.loads(x['body']).get('sig')) for x in P)
        ids = [x for x in (a, b, u, rid, msid) if x and any(x in y['body'] for y in P)]
        RES['db'] = {'n': len(P), 'keys': sorted(B.keys()), 'sig': sigok, 'test': tsig, 'apikey': P[-1]['apikey'] if P else None, 'auth': P[-1]['auth'] if P else None, 'ids': ids,
                     'h': B.get('h') == int(time.time()) // 3600 * 3600, 'nums': [B.get('talk_s', 0) > 1, B.get('overs', 0) >= 10, B.get('chans', 0) >= 2, B.get('peak', 0) >= 5], 'p': B.get('p')}
        check(RES['db']['n'] >= 1 and RES['db']['keys'] == ['chans', 'h', 'overs', 'p', 'peak', 'talk_s', 'v'] and sigok and not tsig and RES['db']['apikey'] == 'anon_test' and RES['db']['auth'] == 'Bearer anon_test'
              and not ids and RES['db']['h'] and all(RES['db']['nums']),
              "the hour's counts go to the database signed with the realm's secret (talk seconds, overs, active channels, the most connections; no id); the test realm without a database sends nothing", RES['db'])

        # ---- /stats, and nothing kept ----
        s = stats()
        via = urllib.request.Request('http://127.0.0.1:%d/stats' % PORT, headers={'X-Forwarded-For': '1.2.3.4'})
        try: urllib.request.urlopen(via, timeout=2); viaC = 200
        except urllib.error.HTTPError as e: viaC = e.code
        p.terminate(); out = p.stdout.read()
        src = open(os.path.join(VDIR, 'server.mjs')).read()
        ids_logged = [x for x in (a, b, u, rid) if x in out]
        RES['stats'] = {'keys': sorted(s.keys()), 'via': viaC, 'logged': ids_logged, 'fs': [k for k in ("from 'node:fs'", "require('fs')", 'writeFile', 'appendFile', 'createWriteStream') if k in src], 'out': out[-300:]}
        check(viaC == 404 and not ids_logged and not RES['stats']['fs'] and all(isinstance(s[k], (int, str)) or k == 'hour' and all(isinstance(v, (int, float)) for o in s[k].values() for v in o.values()) for k in s) and s['overs'] >= 10 and s['busy'] >= 2 and s['nosend'] >= 1,
              '/stats has counts only and is not reached through Caddy (X-Forwarded-For); the relay has no file to write and logs no id', RES['stats'])
    finally:
        try: p.kill()
        except Exception: pass


main()
