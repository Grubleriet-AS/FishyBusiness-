#!/usr/bin/env python3
"""The trial of the canary's routing where it is served (steg 222, «Ferdig når» 1; docs/spill-dette/222.md). Run against the test edition
while `utgave.py prove start` stands on the server (half the buckets get a copy of test/ whose version.json has "kanariprove"), from
anywhere: it only asks the public address, with cookies it makes itself.

    python3 tools/release/kanariprove.py https://test.detstorebla.no

It checks: (1) a request with no cookie gets one (dsb_b, 30 days, HttpOnly); (2) each of the 256 buckets gets the same edition every
time it asks (three rounds), for version.json, sw.js and the page alike; (3) exactly the lower half gets the trial edition and the upper
half the ordinary one; (4) a cookie that is not ours gets a new one and an edition. Prints OK or FEIL lines; exit 0 when all hold.
Without the trial (or before setup.sh) it is red at (1) and (3): that is how it is seen red first.
"""
import hashlib, json, sys, time, urllib.request


def get(base, path, cookie=None):
    h = {'User-Agent': 'kanariprove', 'Cache-Control': 'no-cache'}
    if cookie: h['Cookie'] = 'dsb_b=' + cookie
    with urllib.request.urlopen(urllib.request.Request(base + path + '?t=%d' % (time.time() * 1000), headers=h), timeout=20) as r:
        return r.read(), r.headers.get_all('Set-Cookie') or []


def check(ok, what, extra=''):
    print(('OK   ' if ok else 'FEIL ') + what + (('  ' + str(extra)[:300]) if extra != '' else ''), flush=True); return ok


def main():
    if len(sys.argv) < 2: print(__doc__); return 2
    base = sys.argv[1].rstrip('/') + '/'
    ck = lambda b: '%02x' % b + '3f9c1e-0000-4000-8000-000000000000'
    ok = True
    body, sc = get(base, 'version.json')
    mine = [c for c in sc if c.startswith('dsb_b=')]
    ok &= check(len(mine) == 1 and 'Max-Age=2592000' in mine[0] and 'HttpOnly' in mine[0] and 'Secure' in mine[0], 'a request with no cookie is given dsb_b', sc)
    body, sc = get(base, 'version.json', ck(5))
    ok &= check(not [c for c in sc if c.startswith('dsb_b=')], 'a request with the cookie is not given a new one', sc)
    body, sc = get(base, 'version.json', 'ikke-var')
    ok &= check(len([c for c in sc if c.startswith('dsb_b=')]) == 1 and b'"v"' in body, 'a cookie that is not ours gets a new one, and an edition', sc)
    from concurrent.futures import ThreadPoolExecutor
    plain = [bool(json.loads(get(base, 'version.json')[0]).get('kanariprove')) for _ in range(12)]
    ok &= check(not any(plain), 'version.json with no cookie is the ordinary edition every time (12 asks)', plain)
    rounds = []
    with ThreadPoolExecutor(12) as ex:
        for r in range(3):
            rounds.append(list(ex.map(lambda b: bool(json.loads(get(base, 'version.json', ck(b))[0]).get('kanariprove')), range(256))))
    ok &= check(rounds[0] == rounds[1] == rounds[2], 'each bucket gets the same edition every time (3 rounds of 256)')
    n = sum(rounds[0])
    ok &= check(n == 128 and all(rounds[0][:128]) and not any(rounds[0][128:]), 'the lower half of the buckets gets the trial edition, the upper half the ordinary one', '%d of 256' % n)
    # the page and the worker follow the same edition as version.json (here the two editions' files are the same bytes, so what is
    # checked is that they are served at all on both sides)
    for f in ('index.html', 'sw.js', 'data/manifest.json'):
        a, b = get(base, f, ck(0))[0], get(base, f, ck(255))[0]
        ok &= check(len(a) > 100 and hashlib.sha256(a).hexdigest() == hashlib.sha256(b).hexdigest(), '%s is served on both sides' % f, '%d bytes' % len(a))
    print('KANARIRUTINGEN HOLDER' if ok else 'KANARIRUTINGEN HOLDER IKKE (står prøven? utgave.py prove start; er setup.sh kjørt?)')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
