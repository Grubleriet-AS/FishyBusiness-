#!/usr/bin/env python3
"""The game in Safari on a simulated iPhone, on one of GitHub's Macs (28.12.2026; .github/workflows/safari.yml).

The crash in the chart on iPhone (klynge:730786ec) had 198 players in the error list on 27.12.2026, and the sessions can only run
Chromium. This opens the built game in Mobile Safari in Apple's simulator through safaridriver (plain WebDriver, no package), opens the
chart, zooms and drags for some minutes, and measures what Safari itself holds: the memory of its page process (WebContent, seen from
the Mac with ps) and whether the page was loaded anew under way.

What it is not: the simulator runs on the Mac's processor with the Mac's memory, so iOS's own limit, which is what most likely ends the
page on a real phone, is not there. A page that grows and grows is seen; a page that is only too big for the phone is seen as a
number, not as a crash.

    python3 tools/safari/prove.py --url http://127.0.0.1:8000/index.html --udid UDID [--minutter 3] --out DIR
    python3 tools/safari/prove.py --selftest

Prints OK or FEIL per check and MAAL {json}; DIR gets the pictures and maal.json. Exits 1 when a check is red, 2 when the game could not
be tried (the simulator or safaridriver).
"""
import argparse, base64, json, os, re, subprocess, sys, time, urllib.error, urllib.request

PORT = 4723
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


class Driver:
    def __init__(self, udid):
        self.p = subprocess.Popen(['safaridriver', '-p', str(PORT)], stdout=sys.stderr, stderr=sys.stderr)
        # (localhost, not 127.0.0.1: safaridriver may answer on ::1 only. And asked until it answers; the first run gave it two seconds)
        for i in range(60):
            if self.p.poll() is not None: raise RuntimeError('safaridriver stoppet med kode %s' % self.p.returncode)
            try: self.kall('GET', '/status', tid=5); break
            except OSError:
                if i == 59: self.p.terminate(); raise
                time.sleep(1)
        self.s = self.kall('POST', '/session', {'capabilities': {'alwaysMatch': {'browserName': 'Safari', 'platformName': 'iOS', 'safari:useSimulator': True, 'safari:deviceUDID': udid}}}, 300)['sessionId']

    def kall(self, metode, sti, data=None, tid=120):
        req = urllib.request.Request('http://localhost:%d%s' % (PORT, sti), method=metode, data=None if data is None else json.dumps(data).encode(), headers={'Content-Type': 'application/json'})
        try:
            with urllib.request.urlopen(req, timeout=tid) as r: return json.load(r)['value']
        except urllib.error.HTTPError as e: raise RuntimeError('%s %s: %s' % (metode, sti, e.read().decode('utf-8', 'replace')[:300]))

    def js(self, kode, tid=120): return self.kall('POST', '/session/%s/execute/sync' % self.s, {'script': kode, 'args': []}, tid)

    def bilde(self, sti): open(sti, 'wb').write(base64.b64decode(self.kall('GET', '/session/%s/screenshot' % self.s)))

    def slutt(self):
        try: self.kall('DELETE', '/session/' + self.s, tid=30)
        except Exception: pass
        self.p.terminate()


def vent(d, kode, sek, hva):
    slutt = time.time() + sek
    while time.time() < slutt:
        if d.js('try { return !!(%s); } catch (e){ return false; }' % kode): return
        time.sleep(1)
    raise RuntimeError('ventet %d s på %s' % (sek, hva))


# one round: in and out through the scales, then a long drag, a step per frame, as a player who looks for a place
RUNDE = """const st = {n:0}; window.__runde = false; const x0 = view.cx, y0 = view.cy, z0 = view.z;
const f = () => { const i = st.n++; if (i < 120) view.z = z0 * Math.pow(1.35, 6 * Math.sin(i / 120 * Math.PI * 2)); else { view.z = z0; view.cx = x0 + ((i - 120) % 30) * 60 / view.px; view.cy = y0 + Math.floor((i - 120) / 30) * 200 / view.px; }
  applyView(); if (i < 300) requestAnimationFrame(f); else { view.cx = x0; view.cy = y0; view.z = z0; applyView(); window.__runde = true; } }; requestAnimationFrame(f);"""


def prove(a):
    os.makedirs(a.out, exist_ok=True); maal = {'omlastinger': 0, 'runder': [], 'feil': []}
    minne = lambda: max(mb_av_ps(subprocess.run(['ps', '-axo', 'pid=,rss=,command='], capture_output=True, text=True).stdout, a.udid).values(), default=0)
    d = Driver(a.udid)
    try:
        d.kall('POST', '/session/%s/url' % d.s, {'url': a.url}, 300)
        vent(d, "document.querySelector('#obGo') && document.querySelector('#obGo').offsetParent", 240, 'startknappen')
        d.js("document.querySelector('#obGo').click()"); vent(d, "S.intro === true && document.getElementById('modal').hidden", 120, 'spillet')
        maal['ua'] = d.js('return navigator.userAgent'); maal['start'] = minne()
        d.js("window.__feil = []; addEventListener('error', e => __feil.push(String(e.message))); window.__prove = 1; openPlotter()"); time.sleep(3)
        d.bilde(os.path.join(a.out, 'kart-start.png')); slutt = time.time() + a.minutter * 60
        while time.time() < slutt or len(maal['runder']) < 3:
            d.js(RUNDE)
            for _ in range(90):
                time.sleep(1); st = d.js("return typeof __prove === 'undefined' ? 'borte' : window.__runde ? 'ferdig' : ''")
                if st: break
            if st == 'borte': maal['omlastinger'] += 1; break
            if st != 'ferdig': maal['heng'] = 1; break   # (a page that stands still is a red check, never a round)
            maal['runder'].append(minne())
        if not maal['omlastinger']: maal['feil'] = d.js('return __feil')
        d.bilde(os.path.join(a.out, 'kart-slutt.png'))
    finally: d.slutt()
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
    for b in bad: print('FEIL ' + b)
    print('OK safari selftest' if not bad else 'FEIL safari selftest: %d' % len(bad)); return 1 if bad else 0


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--url'); ap.add_argument('--udid'); ap.add_argument('--minutter', type=float, default=3); ap.add_argument('--out'); ap.add_argument('--selftest', action='store_true')
    a = ap.parse_args()
    if a.selftest: return selftest()
    if not (a.url and a.udid and a.out): ap.error('--url, --udid og --out er påkrevd')
    try: return prove(a)
    except Exception as e: print('KUNNE IKKE PRØVES: %s: %s' % (type(e).__name__, e)); return 2


if __name__ == '__main__': sys.exit(main())
