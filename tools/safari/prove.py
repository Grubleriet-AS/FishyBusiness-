#!/usr/bin/env python3
"""The game in Safari on a simulated iPhone, on one of GitHub's Macs (28.12.2026; .github/workflows/safari.yml).

The crash in the chart on iPhone (klynge:730786ec) had 198 players in the error list on 27.12.2026, and the sessions can only run
Chromium. This opens the built game in Mobile Safari in Apple's simulator, with a small script in the page that opens the chart, zooms
and drags for some minutes and says how it goes, and measures what Safari itself holds: the memory of its page process (WebContent, seen from
the Mac with ps) and whether the page was loaded anew under way.

What it is not: the simulator runs on the Mac's processor with the Mac's memory, so iOS's own limit, which is what most likely ends the
page on a real phone, is not there. A page that grows and grows is seen; a page that is only too big for the phone is seen as a
number, not as a crash.

    python3 tools/safari/prove.py --dist dist --udid UDID [--minutter 3] --out DIR
    python3 tools/safari/prove.py --selftest

Prints OK or FEIL per check and MAAL {json}; DIR gets the pictures and maal.json. Exits 1 when a check is red, 2 when the game could not
be tried (the simulator, or a page that never started).
"""
import argparse, http.server, json, os, queue, re, subprocess, sys, threading, time

BRYTERE = '#qfix,bw0,seed=1,ro0,vis1#notut'   # (GAME in tests/_env.py: no calendar or guide over the chart; 3D is on, as the players have it)
VEKST_MB = 250         # the most the page may have grown from the first round of zooming to the last: a start value, raised or lowered on what the runs show


def mb_av_ps(tekst, udid):
    """{pid: MB} of the simulator's web page processes in `ps -axo pid=,rss=,command=`."""
    ut = {}
    for l in tekst.splitlines():
        m = re.match(r'\s*(\d+)\s+(\d+)\s+(.*)$', l)
        if m and 'WebKit.WebContent' in m.group(3) and ('CoreSimulator' in m.group(3) or udid in m.group(3)): ut[int(m.group(1))] = round(int(m.group(2)) / 1024, 1)
    return ut


def dom(maal, vekst=VEKST_MB):
    """[(ok, what)] of the measurements: {omlastinger, runder: [MB after each round], feil: [page errors]}."""
    r = [x for x in maal['runder'] if x]
    ut = [(maal['omlastinger'] == 0, 'siden ble ikke lastet på nytt mens kartet ble zoomet (%d omlastinger)' % maal['omlastinger'])]
    ut.append((not maal.get('heng'), 'hver runde med zoom og dra ble ferdig (%d ble ikke)' % maal.get('heng', 0)))
    ut.append((len(r) >= 3, 'minnet til siden ble målt i %d runder' % len(r)))
    if len(r) >= 3:
        # (the first round fills the caches; the median of the last three, so one collection of garbage does not decide)
        slutt = sorted(r[-3:])[1]; ut.append((slutt - r[0] <= vekst, 'minnet vokser ikke fra runde til runde: %.0f MB etter første, %.0f MB til slutt, topp %.0f MB (grensen er %d MB vekst)' % (r[0], slutt, max(r), vekst)))
    ut.append((not maal['feil'], 'ingen sidefeil %s' % (maal['feil'][:3] or '')))
    return ut


# What drives the game: a script put into the page as it is served. safaridriver could not start Safari in the simulator on GitHub's
# Macs (two runs on 27.12.2026), and this way needs only that Safari opens an address; it also runs in any browser, to try it here.
# One round: in and out through the scales, then a long drag, as a player who looks for a place. Twenty seconds
# whatever the frame rate, so a slow machine takes fewer steps and is not taken for one that hangs
KJOR = """(async () => {
  const si = (t, d) => fetch('/rapport', {method:'POST', body:JSON.stringify({t, d})}).catch(() => {});
  const vent = async (f, s, hva) => { for (let i = 0; i < s * 4; i++){ try { if (f()) return; } catch (e){} await new Promise(r => setTimeout(r, 250)); } throw new Error('ventet ' + s + ' s på ' + hva); };
  addEventListener('error', e => { if (e.message) si('feil', String(e.message).slice(0, 200)); });
  await si('lastet', navigator.userAgent);
  try {
    const go = () => document.querySelector('#obGo');
    await vent(() => go() && go().getClientRects().length, 240, 'startknappen'); go().click();
    await vent(() => S.intro === true && document.getElementById('modal').hidden, 120, 'spillet'); openPlotter(); await new Promise(r => setTimeout(r, 3000)); await si('klar');
    for (;;){
      await new Promise(done => { let i = 0; const t0 = performance.now(), x0 = view.cx, y0 = view.cy, z0 = view.z;
        const f = () => { if (i < 120) view.z = z0 * Math.pow(1.35, 6 * Math.sin(i / 120 * Math.PI * 2)); else { view.z = z0; view.cx = x0 + ((i - 120) % 30) * 60 / view.px; view.cy = y0 + Math.floor((i - 120) / 30) * 200 / view.px; }
          applyView(); i = Math.floor((performance.now() - t0) / 20000 * 300); if (i < 300) requestAnimationFrame(f); else { view.cx = x0; view.cy = y0; view.z = z0; applyView(); done(); } }; requestAnimationFrame(f); });
      await si('runde');
    }
  } catch (e){ await si('stopp', String(e && e.message || e).slice(0, 200)); }
})();"""


def med_prove(html):
    """The game's page with the trial in it, and without its content policy, which rightly refuses a script it does not know."""
    html = re.sub(r'<meta[^>]*http-equiv=["\']?Content-Security-Policy["\']?[^>]*>', '', html, flags=re.I)
    i = html.rindex('</body>'); return html[:i] + '<script>' + KJOR + '</script>' + html[i:]


def tjener(mappe, ko):
    side = med_prove(open(os.path.join(mappe, 'index.html'), encoding='utf-8').read()).encode()
    class H(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *a, **k): super().__init__(*a, directory=mappe, **k)
        def log_message(self, *a): pass
        def do_GET(self):
            if self.path.split('?')[0].split('#')[0] not in ('/', '/index.html'): return super().do_GET()
            self.send_response(200); self.send_header('Content-Type', 'text/html; charset=utf-8'); self.send_header('Content-Length', str(len(side))); self.end_headers(); self.wfile.write(side)
        def do_POST(self):
            d = self.rfile.read(int(self.headers.get('Content-Length') or 0)); self.send_response(204); self.end_headers()
            try: ko.put(json.loads(d))
            except ValueError: pass
    s = http.server.ThreadingHTTPServer(('127.0.0.1', 0), H); threading.Thread(target=s.serve_forever, daemon=True).start(); return s


def folg(ko, minutter, minne, bilde=lambda n: None, start=300, runde=90):
    """The page's messages until the time is out: the measurements dom() reads. start and runde: how long it may be silent (s)."""
    maal = {'omlastinger': 0, 'runder': [], 'feil': []}; lastet = False; slutt = None; tid = time.time() + start
    while True:
        try: m = ko.get(timeout=max(0.1, tid - time.time()))
        except queue.Empty:
            if slutt is None: raise RuntimeError('siden sa ikke fra på %d s (%s)' % (start, 'lastet, men spillet startet ikke' if lastet else 'Safari åpnet den ikke'))
            maal['heng'] = 1; break   # (a page that stands still is a red check, never a round)
        if m['t'] == 'lastet':
            if slutt is not None: maal['omlastinger'] += 1; break
            lastet = True; maal['ua'] = m.get('d')
        elif m['t'] == 'stopp': raise RuntimeError(m.get('d'))
        elif m['t'] == 'feil': maal['feil'].append(m.get('d'))
        elif m['t'] == 'klar': maal['start'] = minne(); bilde('kart-start'); slutt = time.time() + minutter * 60; tid = time.time() + runde
        elif m['t'] == 'runde':
            maal['runder'].append(minne()); tid = time.time() + runde
            if time.time() >= slutt and len(maal['runder']) >= 3: break
    bilde('kart-slutt'); return maal


def apne(simctl, udid, url, ko, sov=time.sleep, vent=30):
    """Safari open on the address. A simulator that has just started may answer an opening with a time-out (code 60, five times in three
    minutes on 28.12.2026) and still open the page, so it is the page's own word that counts, and nothing is opened again after it.
    Three tries, the simulator started anew, and three more."""
    hvorfor = ''
    for runde in range(2):
        if runde: simctl('shutdown', udid); simctl('boot', udid); simctl('bootstatus', udid, '-b', tid=400)
        simctl('launch', udid, 'com.apple.mobilesafari'); sov(10)
        for _ in range(3):
            ok, feil = simctl('openurl', udid, url)
            for _ in range(vent):
                if not ko.empty(): return
                sov(1)
            hvorfor = feil or 'siden sa ikke fra på %d s' % vent; print('forsøk: ' + hvorfor, file=sys.stderr)
    raise RuntimeError('Safari åpnet ikke siden: ' + hvorfor)


def prove(a):
    os.makedirs(a.out, exist_ok=True); ko = queue.Queue(); s = tjener(a.dist, ko); url = 'http://127.0.0.1:%d/index.html%s' % (s.server_address[1], BRYTERE)
    minne = lambda: max(mb_av_ps(subprocess.run(['ps', '-axo', 'pid=,rss=,command='], capture_output=True, text=True).stdout, a.udid).values(), default=0)
    def bilde(n): subprocess.run(['xcrun', 'simctl', 'io', a.udid, 'screenshot', os.path.join(a.out, n + '.png')], capture_output=True)
    def simctl(*x, tid=180):
        try: p = subprocess.run(['xcrun', 'simctl'] + list(x), capture_output=True, text=True, timeout=tid); return p.returncode == 0, p.stderr.strip()[-200:]
        except subprocess.TimeoutExpired: return False, 'svarte ikke på %d s' % tid
    apne(simctl, a.udid, url, ko)
    try: maal = folg(ko, a.minutter, minne, bilde)
    except RuntimeError: bilde('stoppet'); raise
    svar = dom(maal)
    for ok, hva in svar: print(('OK   ' if ok else 'FEIL ') + hva)
    print('MAAL ' + json.dumps(maal, ensure_ascii=False)); json.dump(maal, open(os.path.join(a.out, 'maal.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    return 0 if all(ok for ok, _ in svar) else 1


def selftest():
    bad = []
    def eq(what, got, want):
        if got != want: bad.append('%s: %r, ventet %r' % (what, got, want))
    ps = ' 11 204800 /Library/Developer/CoreSimulator/x/com.apple.WebKit.WebContent\n 12 999999 /System/Library/WebKit.WebContent\n 13 1024 /CoreSimulator/x/WebKit.Networking'
    eq('bare simulatorens sideprosess', mb_av_ps(ps, 'UDID'), {11: 200.0})
    alle = lambda **k: [ok for ok, _ in dom(dict({'omlastinger': 0, 'runder': [300, 320, 310, 330], 'feil': []}, **k))]
    eq('alt i orden', alle(), [True] * 5); eq('vekst', alle(runder=[300, 500, 700, 900])[3], False); eq('én topp er ikke vekst', alle(runder=[300, 310, 900, 320])[3], True)
    eq('en runde som ikke ble ferdig', all(alle(heng=1)), False)
    eq('en omlasting', alle(omlastinger=1)[0], False); eq('uten målinger er det aldri grønt', all(alle(runder=[0, 0, 0])), False)
    def f(*ms, **k):
        q = queue.Queue()
        for m in ms: q.put({'t': m, 'd': 'x'})
        try: return {k2: v for k2, v in folg(q, 0, lambda: 300, start=0.2, runde=0.2, **k).items() if k2 in ('omlastinger', 'heng', 'runder', 'feil')}
        except RuntimeError as e: return str(e)[:12]
    eq('løpet: tre runder', f('lastet', 'klar', 'runde', 'runde', 'runde'), {'omlastinger': 0, 'runder': [300] * 3, 'feil': []})
    eq('løpet: lastet på nytt under veis', f('lastet', 'klar', 'runde', 'lastet')['omlastinger'], 1); eq('løpet: henger', f('lastet', 'klar', 'runde')['heng'], 1)
    eq('løpet: kom aldri i gang, og stoppet', (f('lastet'), f('lastet', 'stopp')), ('siden sa ikk', 'x'))
    def ap(nar):   # (the page says it is there at the opening number nar; 0: never)
        q = queue.Queue(); k = []
        def sim(*x, **_):
            k.append(x[0])
            if x[0] == 'openurl' and k.count('openurl') == nar: q.put({'t': 'lastet'})
            return False, 'code=60'
        try: apne(sim, 'U', 'u', q, sov=lambda s: None, vent=2); return k.count('openurl'), k.count('boot')
        except RuntimeError: return 'feil', k.count('openurl'), k.count('boot')
    eq('åpningen: sidens eget ord teller selv om kommandoen gikk ut på tid, og én omstart', (ap(1), ap(2), ap(4), ap(0)), ((1, 0), (2, 0), (4, 1), ('feil', 6, 1)))
    eq('siden: prøven inn, policyen ut', (lambda h: ('Policy' in h, h.endswith('</script></body>')))(med_prove('<meta http-equiv="Content-Security-Policy" content="x"><body></body>')), (False, True))
    for b in bad: print('FEIL ' + b)
    print('OK safari selftest' if not bad else 'FEIL safari selftest: %d' % len(bad)); return 1 if bad else 0


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--dist', default='dist'); ap.add_argument('--udid'); ap.add_argument('--minutter', type=float, default=3); ap.add_argument('--out'); ap.add_argument('--selftest', action='store_true')
    a = ap.parse_args()
    if a.selftest: return selftest()
    if not (a.udid and a.out): ap.error('--udid og --out er påkrevd')
    try: return prove(a)
    except Exception as e: print('KUNNE IKKE PRØVES: %s: %s' % (type(e).__name__, e)); return 2


if __name__ == '__main__': sys.exit(main())
