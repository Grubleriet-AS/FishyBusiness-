#!/usr/bin/env python3
"""The emergency brake on the game's server (live-drift fase 4, 18.11.2026; Jonas: «Automatisk nødbrems i servervakta som overvåker
telemetrien i 2 timer etter hvert slipp, ruller tilbake til forrige utgavemappe hvis feilraten passerer tersklene, setter på sperrefil mot
nye automatiske slipp, varsler meg via ntfy, og lar neste kjøring av «Driften» åpne en reverserings-PR»).

Run once a minute by dsb-brems.timer (tools/server/setup.sh) as the upload user, with the watch's settings (/etc/dsb-vakt.env: SUPA_URL,
SUPA_KEY, NTFY_TOPIC, NTFY_URL). Within VINDU_T hours of a release (the newest swap in releases/HISTORY.jsonl by «slipp»), it asks the
database for the counts (supabase/migrations/20261118210000_brems_tall.sql, the publishable key: counts only) for the new edition since it
went out and the one before over the day before that, and decides (vurder):

- a severe fault is a crash, a black or one-coloured 3D picture, or NaN in the camera or the boat (the sessions it hit are counted);
  a crash is told by the next page that opens, and counts for the edition that died, not the one that told of it (brems_tall2,
  supabase/migrations/20261214160000_brems_tall2.sql, 14.12.2026: a release was pulled for seven crashes of the editions before it);
  and «the sessions it hit» are bouts: the severe rows of one device with no more than ten minutes between them are one (brems_tall3,
  supabase/migrations/20261221120000_brems_tall3.sql, 21.12.2026: a release was pulled for eleven crashes in four minutes from one
  phone in a restart loop, each row without a session and so a session of its own);
- it waits until the new edition has MIN_OKTER sessions, or VENT_MIN minutes have gone and it has MIN_OKTER_SENT;
- it pulls when the sessions with a severe fault are at least MIN_ALVORLIGE, their share is more than FAKTOR × the edition before
  (at least GULV) and that many would come by chance less than once in a thousand (P_GRENSE, the binomial tail), or when a severe message the edition before did not have, has hit NY_SIGN sessions;
- before it pulls, it asks once more for every edition the players had over the whole day before (releases/HISTORY.jsonl, numbers_dogn),
  and the edition before's share is never taken lower than theirs together (DOGN_MIN sessions or more): the crashes rise and fall with the
  hour, and on 16.12.2026 an edition that had only run in the night (5.5 %) pulled a release of eight lines of CSS in the morning (16.4 %),
  while the edition before itself had 12 % that same morning and all of them together 11 % over the day. A message any of them had, is
  not new either.

The numbers are starting values (CLAUDE.md: tallene er startverdier). When it pulls:
1. writes nodbrems.json into the edition before (so https://detstorebla.no/nodbrems.json answers once the pointer is back): from, to,
   the commits, why, the numbers. That file is the lock against automatic releases (autofix.yml, slipp.py --auto, slipp.yml), and Driften
   reads it to open the revert PR (tools/triage/brems.py). A new release, which Jonas starts himself, makes a new edition without it;
   by hand on the server: rm /srv/detstorebla/releases/<v>/nodbrems.json;
2. swaps the pointer back (utgave.back, one rename);
3. pushes to Jonas' phone through ntfy.sh;
4. writes in status/brems.json that this edition is done, so it pulls once.

The canary (steg 222, G4 of docs/planer/grunnmuren.md, 11.12.2026; tools/server/utgave.py «The canary»): while an automatic fix is out
to a share of the players, the same timer decides it, with no model (vurder_kanari). The canary's players are compared with the others
over the same minutes (brems_tall asked twice, each edition as «ny» since the canary started), and with the stable edition's day before:
- back at once when a severe message that the stable edition has neither now nor had the day before, has hit NY_SIGN of the canary's
  sessions; or when its share of sessions with a severe fault is more than FAKTOR × the stable edition's and that many would come by
  chance less than once in a thousand (P_GRENSE, the binomial tail: «enough sessions for the number to say something»);
- to all when it has held for min_minutter and has min_okter sessions (the numbers are the question's, tools/server/kanari.json);
- waits otherwise; and back when maks_minutter have gone without enough sessions, or without numbers from the database: a canary that
  cannot be decided never goes to all by itself.
Back is utgave.kanari_slutt('tilbake'): the link is taken away, and https://detstorebla.no/kanari.json says why. No push to Jonas and
no lock file: .github/workflows/kanari.yml reverts the fix on main, opens the case and writes the line for the day's message.

    python3 brems.py            what the timer runs
    python3 brems.py --selftest the checks of vurder() and the pull, on made-up numbers and a folder of its own
"""
import datetime, io, json, math, os, shutil, sys, tempfile, urllib.error, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..'))
import utgave

VINDU_T = 2
MIN_OKTER, VENT_MIN, MIN_OKTER_SENT = 20, 30, 8
MIN_ALVORLIGE, FAKTOR, GULV = 5, 2.0, 0.01
NY_SIGN = 3
ANDRE_MIN = 30     # the canary: the others' sessions over the same minutes before their own share counts alone
P_GRENSE = 0.001   # the brake and the canary: a share of severe sessions this unlikely by chance, given the stable edition's share
DOGN_MIN = 200    # the brake: the sessions of the day before, all editions together, before their share counts
DOGN_MAKS = 6     # the brake: at most this many editions asked for the day before (the timer has 50 s, and each answer up to 6 s)
KANARI_STD = {'min_minutter': 60, 'maks_minutter': 150, 'min_okter': 60}   # when the state lacks them; tools/server/kanari.json has the real ones


def iso(t): return t.strftime('%Y-%m-%dT%H:%M:%SZ')


def ts(s):
    try: return datetime.datetime.fromisoformat(str(s).replace('Z', '+00:00'))
    except Exception: return None


def vurder(tall, minutter):
    """(pull, why) from brems_tall's numbers and the minutes since the release."""
    ny, gml, dogn = tall.get('ny') or {}, tall.get('gml') or {}, tall.get('dogn') or {}
    n, bad = int(ny.get('okter') or 0), int(ny.get('alvorlige') or 0)
    if n < MIN_OKTER and not (minutter >= VENT_MIN and n >= MIN_OKTER_SENT): return False, 'venter på økter (%d)' % n
    rate = bad / max(n, 1)
    dn = int(dogn.get('okter') or 0)
    # the day before, all editions together (numbers_dogn), when there are enough of them: the hour of the day is not the release's fault
    base = max(int(gml.get('alvorlige') or 0) / max(int(gml.get('okter') or 0), 1), (int(dogn.get('alvorlige') or 0) / dn) if dn >= DOGN_MIN else 0.0, GULV)
    # (and unlikely by chance, as for the canary: on 14.12.2026 7 of 20 against 16.5 % pulled a release, which chance gives once in 29;
    # the question is asked every minute for two hours, so the limit is the canary's strict one)
    if bad >= MIN_ALVORLIGE and rate > FAKTOR * base and hale(bad, n, base) < P_GRENSE:
        return True, '%d av %d økter med alvorlig feil (%.1f %%), mot %.1f %% i utgaven før' % (bad, n, rate * 100, base * 100)
    old = {x.get('melding') for x in (gml.get('signaturer') or []) + (dogn.get('signaturer') or [])}
    for x in ny.get('signaturer') or []:
        if x.get('melding') not in old and int(x.get('okter') or 0) >= NY_SIGN:
            return True, 'ny alvorlig feil i %d økter: %s' % (x['okter'], str(x['melding'])[:100])
    return False, '%d av %d økter med alvorlig feil (%.1f %%), utgaven før %.1f %%' % (bad, n, rate * 100, base * 100)


def hale(k, n, p):
    """P(X >= k) for X ~ Bin(n, p): how often k or more of n sessions would have a severe fault by chance at the share p."""
    if k <= 0: return 1.0
    if k > n: return 0.0
    p = min(max(p, 0.0), 1.0)
    return min(1.0, sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k, n + 1)))


def vurder_kanari(tall, minutter, k):
    """('tilbake' | 'alle' | 'venter', why) for a canary. tall: {'kanari', 'andre' (the stable edition over the same minutes), 'for' (the
    stable edition the day before)}, each brems_tall's {okter, alvorlige, signaturer}, or None when the database gave none."""
    lo, hi, need = (int(k.get(x) or KANARI_STD[x]) for x in ('min_minutter', 'maks_minutter', 'min_okter'))
    if not tall:
        if minutter >= hi: return 'tilbake', 'kunne ikke avgjøres: ingen tall fra databasen etter %d min' % minutter
        return 'venter', 'ingen tall fra databasen'
    kan, andre, forr = tall.get('kanari') or {}, tall.get('andre') or {}, tall.get('for') or {}
    if not int(andre.get('okter') or 0) and not int(forr.get('okter') or 0):
        # the edition the players have, with not one session now or over the day before, is not this game: the database asked is not
        # the players' (13.12.2026: the watch's setup read the test project's address, and the first canary went back with «0 økter»)
        why = 'ingen økter for utgaven spillerne har, verken nå eller døgnet før: spør vakta spillernes database?'
        return ('tilbake', 'kunne ikke avgjøres: ' + why) if minutter >= hi else ('venter', why)
    n, bad = int(kan.get('okter') or 0), int(kan.get('alvorlige') or 0)
    kjent = {x.get('melding') for x in (andre.get('signaturer') or []) + (forr.get('signaturer') or [])}
    for x in kan.get('signaturer') or []:
        if x.get('melding') not in kjent and int(x.get('okter') or 0) >= NY_SIGN:
            return 'tilbake', 'ny alvorlig feil bare i kanarien, i %d økter: %s' % (x['okter'], str(x['melding'])[:100])
    bn = int(andre.get('okter') or 0) + int(forr.get('okter') or 0); bb = int(andre.get('alvorlige') or 0) + int(forr.get('alvorlige') or 0)
    # the others' share: the day before and now together, or the others' own over these minutes when that is higher and they are
    # enough to say it (ANDRE_MIN): what hits everyone now (the database down) is not the canary's fault
    an, ab = int(andre.get('okter') or 0), int(andre.get('alvorlige') or 0)
    base = max(bb / max(bn, 1), (ab / an) if an >= ANDRE_MIN else 0.0, GULV); rate = bad / max(n, 1)
    tallene = '%d av %d økter med alvorlig feil i kanarien (%.1f %%), %.1f %% hos de andre' % (bad, n, rate * 100, base * 100)
    if bad >= MIN_ALVORLIGE and rate > FAKTOR * base and hale(bad, n, base) < P_GRENSE: return 'tilbake', tallene
    if minutter >= lo and n >= need: return 'alle', 'holdt i %d min: %s' % (minutter, tallene)
    if minutter >= hi: return 'tilbake', 'kunne ikke avgjøres: %d økter på %d min (trenger %d)' % (n, minutter, need)
    return 'venter', 'venter (%d min, %d av %d økter): %s' % (minutter, n, need, tallene)


def numbers(ny, gml, siden):
    key = os.environ['SUPA_KEY']
    body = json.dumps({'ny': ny, 'gml': gml, 'siden': iso(siden), 'gml_fra': iso(siden - datetime.timedelta(hours=24))}).encode()
    # brems_tall3 counts a device in a restart loop once, and like brems_tall2 a crash for the edition that died; a database that does
    # not have the newest yet (404: the script reached the server before the migration reached the database) is asked the way before
    for fn in ('brems_tall3', 'brems_tall2', 'brems_tall'):
        req = urllib.request.Request(os.environ['SUPA_URL'].rstrip('/') + '/rest/v1/rpc/' + fn, data=body, method='POST',
                                     headers={'apikey': key, 'Content-Type': 'application/json', **({'Authorization': 'Bearer ' + key} if key.startswith('eyJ') else {})})
        try:
            with urllib.request.urlopen(req, timeout=6) as r: return json.load(r)   # (6 s each: the canary asks twice and the brake once; a function the database lacks answers 404 at once, so the fallbacks stay inside the timer's 50 s)
        except urllib.error.HTTPError as e:
            if e.code != 404 or fn == 'brems_tall': raise


def numbers_dogn(h, t0, cur):
    """Every edition the players had in the day before t0 (HISTORY), the new one apart, over that day, added up: {okter, alvorlige,
    signaturer, versjoner}. brems_tall2 counts its «gml» from gml_fra (t0 - 24 h) to siden (t0), so each is asked as «gml»."""
    fra = t0 - datetime.timedelta(hours=24); vs = []
    for i, e in enumerate(h):
        at = ts(e.get('at'))
        if not at or at >= t0: continue
        nxt = next((ts(x.get('at')) for x in h[i + 1:] if ts(x.get('at'))), None)
        if (nxt is None or nxt > fra) and e.get('v') and e['v'] != cur and e['v'] not in vs: vs.append(e['v'])
    vs = vs[-DOGN_MAKS:]; ut = {'okter': 0, 'alvorlige': 0, 'signaturer': [], 'versjoner': vs}; sig = {}
    for v in vs:
        g = (numbers(cur, v, t0) or {}).get('gml') or {}
        ut['okter'] += int(g.get('okter') or 0); ut['alvorlige'] += int(g.get('alvorlige') or 0)
        for x in g.get('signaturer') or []: sig[x.get('melding')] = sig.get(x.get('melding'), 0) + int(x.get('okter') or 0)
    ut['signaturer'] = [{'melding': m, 'okter': k} for m, k in sorted(sig.items(), key=lambda x: -x[1])[:10]]
    return ut


def numbers_kanari(kan, stabil, siden):
    """The canary's sessions since it started, the stable edition's over the same minutes, and the stable edition's the day before."""
    a = numbers(kan, stabil, siden); b = numbers(stabil, kan, siden)
    return {'kanari': a.get('ny') or {}, 'andre': b.get('ny') or {}, 'for': a.get('gml') or {}}


def push(title, msg):
    topic = os.environ.get('NTFY_TOPIC', '')
    if not topic: return False
    req = urllib.request.Request(os.environ.get('NTFY_URL', 'https://ntfy.sh').rstrip('/') + '/' + topic, data=msg.encode('utf-8'), method='POST',
                                 headers={'Title': title.encode('utf-8').decode('latin-1', 'replace'), 'Priority': 'urgent', 'Tags': 'rotating_light'})
    try:
        urllib.request.urlopen(req, timeout=20).read(); return True
    except Exception: return False


def state():
    try: return json.load(open(utgave.P('status', 'brems.json')))
    except Exception: return {}


def save_state(s):
    os.makedirs(utgave.P('status'), exist_ok=True)
    tmp = utgave.P('status', '.brems.json'); open(tmp, 'w').write(json.dumps(s)); os.replace(tmp, utgave.P('status', 'brems.json'))


def pull(cur, prev, entry, why, tall):
    """The brake: the lock file into the edition before, the pointer back, the push."""
    commit_til = next((e.get('commit', '') for e in reversed(utgave.history()) if e.get('v') == prev and e.get('commit')), '')
    lock = {'aktiv': True, 'at': iso(datetime.datetime.now(datetime.timezone.utc)), 'fra': cur, 'til': prev, 'commit_fra': entry.get('commit', ''),
            'commit_til': commit_til, 'grunn': why, 'tall': tall}
    p = utgave.P('releases', prev, 'nodbrems.json'); tmp = p + '.tmp'
    open(tmp, 'w').write(json.dumps(lock, ensure_ascii=False, indent=1)); os.chmod(tmp, 0o644); os.replace(tmp, p)
    if utgave.kanari(): utgave.kanari_slutt('tilbake', 'nødbremsen trakk utgaven kanarien bygger på (%s)' % cur)
    utgave.back(why, 'nodbrems')
    sent = push('Nødbremsen: detstorebla.no rullet tilbake',
                'Slippet %s ble rullet tilbake til %s: %s. Nye automatiske slipp er sperret til du slipper selv. Driften åpner en PR som reverserer det.' % (cur, prev, why))
    return lock, sent


def run_kanari(now):
    """The canary's decision, or '' when none runs."""
    helet = utgave.kanari_hel()
    k = utgave.kanari()
    if not k: return ('kanari: ' + helet) if helet else ''
    t0 = ts(k.get('at')); minutter = int((now - t0).total_seconds() / 60) if t0 else 10 ** 6   # (a state with no time cannot be decided: back)
    try: tall = numbers_kanari(k['v'], k.get('fra') or utgave.current(), t0)
    except Exception: tall = None
    utfall, why = vurder_kanari(tall, minutter, k)
    if utfall in ('alle', 'tilbake'):
        try: utgave.kanari_slutt(utfall, why, tall)
        except Exception as e:
            # a decision that could not be carried out is back: the link goes, whatever else failed
            utfall, why = 'tilbake', 'avgjørelsen «%s» lot seg ikke gjennomføre (%s)' % (utfall, str(e)[:120])
            try: utgave.kanari_slutt('tilbake', why, tall)
            except Exception: utgave._klink('kanari', None)
    st = state(); st['kanari:' + k['v']] = {'sist': iso(now), 'vurdering': why, 'utfall': utfall}; save_state(st)
    return 'kanari %s: %s: %s' % (k['v'], {'alle': 'TIL ALLE', 'tilbake': 'TILBAKE', 'venter': 'venter'}[utfall], why)


def run(now=None):
    now = now or datetime.datetime.now(datetime.timezone.utc)
    kan = run_kanari(now)
    try: return '; '.join(x for x in (kan, run_brems(now)) if x)
    except Exception as e:
        if not kan: raise
        return '%s; FEIL i nødbremsen: %s' % (kan, str(e)[:200])   # (the canary's decision is made and must be seen in the log all the same)


def run_brems(now):
    h = utgave.history()
    if not h: return 'ingen historikk'
    e = h[-1]; cur = utgave.current()
    if e.get('v') != cur: return 'pekeren og historikken er ulike (%s, %s)' % (cur, e.get('v'))
    if e.get('av') != 'slipp': return 'siste bytte var %s, ikke et slipp' % e.get('av')
    t0 = ts(e.get('at'))
    if not t0 or (now - t0).total_seconds() > VINDU_T * 3600: return 'utenfor vinduet'
    prev = e.get('fra') or ''
    if not prev or not os.path.isdir(utgave.P('releases', prev)): return 'ingen utgave å gå tilbake til'
    st = state()
    if st.get(cur, {}).get('trukket'): return 'alt trukket for %s' % cur
    tall = numbers(cur, prev, t0)
    pull_it, why = vurder(tall, (now - t0).total_seconds() / 60)
    if pull_it:
        # asked only when it would pull: the whole day before, every edition, so the hour of the day does not pull a release (16.12.2026)
        dogn = st.get('dogn:' + cur)
        if not dogn:
            try: dogn = numbers_dogn(h, t0, cur)
            except Exception: dogn = None
            if dogn and dogn.get('okter', 0) >= DOGN_MIN: st['dogn:' + cur] = dogn   # (the day before does not change: asked once per release)
        if dogn:
            tall['dogn'] = dogn; pull_it, why = vurder(tall, (now - t0).total_seconds() / 60)
    st[cur] = {'sist': iso(now), 'vurdering': why, 'trukket': pull_it}
    if pull_it:
        lock, sent = pull(cur, prev, e, why, tall)
        st[cur]['varslet'] = sent
    save_state(st)
    return ('TRUKKET: ' if pull_it else 'ok: ') + why


def selftest():
    global numbers, push
    bad = []
    def eq(what, got, want):
        if got != want: bad.append('%s: %r, ventet %r' % (what, got, want))
    T = lambda n, a, sig=(): {'okter': n, 'alvorlige': a, 'signaturer': [{'melding': m, 'okter': k} for m, k in sig]}
    eq('for få økter', vurder({'ny': T(5, 5), 'gml': T(100, 1)}, 10)[0], False)
    eq('få økter, men lenge nok', vurder({'ny': T(10, 6), 'gml': T(100, 1)}, 40)[0], True)
    eq('dobbelt så mange krasj', vurder({'ny': T(50, 6), 'gml': T(200, 4)}, 20)[0], True)
    eq('like mange som før', vurder({'ny': T(50, 6), 'gml': T(200, 22)}, 20)[0], False)
    eq('under fem alvorlige', vurder({'ny': T(50, 4), 'gml': T(200, 0)}, 20)[0], False)
    eq('gulvet: null før', vurder({'ny': T(500, 5), 'gml': T(200, 0)}, 20)[0], False)
    eq('ny alvorlig melding', vurder({'ny': T(60, 3, [('3D svart skjerm på dagtid', 3)]), 'gml': T(200, 4, [('Krasj: x', 4)])}, 20)[0], True)
    eq('kjent melding', vurder({'ny': T(60, 3, [('Krasj: x', 3)]), 'gml': T(200, 4, [('Krasj: x', 4)])}, 20)[0], False)
    eq('ingen tall', vurder({}, 200)[0], False)
    # 14.12.2026: 28556250819f was pulled on 7 of 20 against 65 of 395; that many come by chance once in 29 at that share
    eq('7 av 20 mot 16,5 % kan være tilfeldig', vurder({'ny': T(20, 7), 'gml': T(395, 65)}, 8)[0], False)
    eq('samme andel med flere økter er ikke tilfeldig', vurder({'ny': T(80, 28), 'gml': T(395, 65)}, 40)[0], True)
    eq('halvparten krasjer: trekker på 20 økter', vurder({'ny': T(20, 11), 'gml': T(395, 65)}, 8)[0], True)
    # 16.12.2026: 12 of 73 in the morning against 10 of 181 in the night pulled eight lines of CSS; the day before, all editions, was 11 %
    K16 = [('Krasj: siden stoppet mens den var på skjermen · 3d', 7), ('Krasj: siden stoppet mens den var på skjermen · kart', 4)]
    eq('16.12: uten døgnet trekker den', vurder({'ny': T(73, 12, K16), 'gml': T(181, 10, K16)}, 111)[0], True)
    eq('16.12: døgnet før holder den', vurder({'ny': T(73, 12, K16), 'gml': T(181, 10, K16), 'dogn': T(3604, 394, K16)}, 111)[0], False)
    eq('døgnet med for få økter teller ikke', vurder({'ny': T(73, 12), 'gml': T(181, 10), 'dogn': T(150, 40)}, 111)[0], True)
    eq('døgnet gjør aldri gulvet lavere', vurder({'ny': T(80, 28), 'gml': T(395, 65), 'dogn': T(3000, 30)}, 40)[0], True)
    eq('dobbelt så mye som hele døgnet trekker fortsatt', vurder({'ny': T(100, 30), 'gml': T(181, 10), 'dogn': T(3604, 394)}, 60)[0], True)
    eq('en melding fra døgnet er ikke ny', vurder({'ny': T(60, 3, [('3D svart skjerm på dagtid', 3)]), 'gml': T(200, 4), 'dogn': T(3000, 300, [('3D svart skjerm på dagtid', 9)])}, 20)[0], False)
    # numbers_dogn: the editions live in the day before, the new one apart, asked as «gml» and added up
    H = lambda v, h: {'v': v, 'at': iso(datetime.datetime(2026, 12, 16, 3, tzinfo=datetime.timezone.utc) - datetime.timedelta(hours=h)), 'av': 'slipp'}
    t16 = datetime.datetime(2026, 12, 16, 3, tzinfo=datetime.timezone.utc); spurt = []
    def fake_numbers(ny, gml, siden):
        spurt.append((ny, gml, siden)); return {'gml': T({'b': 100, 'c': 50, 'd': 30}[gml], {'b': 10, 'c': 5, 'd': 3}[gml], [('Krasj: x', 2)])}
    real_n = numbers; numbers = fake_numbers
    try:
        d = numbers_dogn([H('a', 40), H('b', 30), H('c', 10), H('d', 4), H('e', 0)], t16, 'e')
        eq('døgnet: utgavene i døgnet før, den nye ikke', (d['versjoner'], d['okter'], d['alvorlige'], d['signaturer']), (['b', 'c', 'd'], 180, 18, [{'melding': 'Krasj: x', 'okter': 6}]))
        eq('døgnet: spurt som «gml» fram til slippet', {(x[0], x[2]) for x in spurt}, {('e', t16)})
    finally: numbers = real_n
    # the numbers: brems_tall3, then brems_tall2 and brems_tall when the database does not have the newer yet (404); any other answer is an error
    asked = []; real_open = urllib.request.urlopen; env = {k: os.environ.get(k) for k in ('SUPA_URL', 'SUPA_KEY')}
    def fake_open(mangler):
        def f(req, timeout=None):
            fn = req.full_url.rsplit('/', 1)[-1]; asked.append(fn)
            if fn in mangler: raise urllib.error.HTTPError(req.full_url, mangler[fn], 'x', {}, io.BytesIO(b''))
            return io.BytesIO(json.dumps({'fn': fn}).encode())
        return f
    os.environ['SUPA_URL'], os.environ['SUPA_KEY'] = 'https://x.invalid', 'sb_publishable_x'
    try:
        t = datetime.datetime(2026, 12, 14, tzinfo=datetime.timezone.utc)
        urllib.request.urlopen = fake_open({}); eq('tallene: brems_tall3 først', (numbers('a', 'b', t), list(asked)), ({'fn': 'brems_tall3'}, ['brems_tall3']))
        del asked[:]; urllib.request.urlopen = fake_open({'brems_tall3': 404}); eq('tallene: brems_tall2 når den nyeste mangler', (numbers('a', 'b', t), list(asked)), ({'fn': 'brems_tall2'}, ['brems_tall3', 'brems_tall2']))
        del asked[:]; urllib.request.urlopen = fake_open({'brems_tall3': 404, 'brems_tall2': 404}); eq('tallene: brems_tall når begge de nye mangler', (numbers('a', 'b', t), list(asked)), ({'fn': 'brems_tall'}, ['brems_tall3', 'brems_tall2', 'brems_tall']))
        del asked[:]; urllib.request.urlopen = fake_open({'brems_tall3': 500})
        try: numbers('a', 'b', t); eq('tallene: en annen feil er en feil', 'svar', 'feil')
        except urllib.error.HTTPError: pass
    finally:
        urllib.request.urlopen = real_open
        for k, v in env.items():
            if v is None: os.environ.pop(k, None)
            else: os.environ[k] = v
    # the pull, in a folder of its own: a release, the brake, the lock file in the edition before, the pointer back, once
    old = utgave.SITE; utgave.SITE = tempfile.mkdtemp(prefix='brems-')
    real_numbers, real_push = numbers, push
    try:
        P = utgave.P
        def build(v):
            os.makedirs(P('neste'), exist_ok=True); json.dump({'v': v}, open(P('neste', 'version.json'), 'w')); open(P('neste', 'index.html'), 'w').write(v)
        os.makedirs(P('current')); json.dump({'v': 'aaaaaaaa0001'}, open(P('current', 'version.json'), 'w')); utgave.migrate()
        build('bbbbbbbb0002'); utgave.publish('bbbbbbbb0002', 'cb2', 'slipp')
        build('cccccccc0003'); utgave.publish('cccccccc0003', 'cc3', 'slipp')
        sent = []
        push = lambda t, m: sent.append(m) or True
        numbers = lambda ny, gml, siden: {'ny': T(40, 8), 'gml': T(300, 3)}
        r = run()
        eq('trekker', r.startswith('TRUKKET'), True)
        lock = json.load(open(P('current', 'nodbrems.json')))
        eq('tilbake og sperre', (utgave.current(), lock['fra'], lock['til'], lock['commit_fra'], lock['commit_til'], len(sent)),
           ('bbbbbbbb0002', 'cccccccc0003', 'bbbbbbbb0002', 'cc3', 'cb2', 1))
        eq('ikke to ganger', run().startswith('siste bytte var nodbrems'), True)
        build('dddddddd0004'); utgave.publish('dddddddd0004', 'cd4', 'slipp')
        eq('ny utgave har ingen sperre', os.path.exists(P('current', 'nodbrems.json')), False)
        numbers = lambda ny, gml, siden: {'ny': T(40, 1), 'gml': T(300, 3)}
        eq('holder', run().startswith('ok:'), True)
        later = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=3)
        eq('etter to timer', run(later), 'utenfor vinduet')
        # ---- the canary (steg 222): decided against the others over the same minutes, with no model ----
        K = {'min_minutter': 60, 'maks_minutter': 150, 'min_okter': 60}
        D = T(2400, 250, [('Krasj: siden stoppet mens den var på skjermen', 230), ('3D svart skjerm på dagtid', 20)])   # the stable edition the day before
        vk = lambda kan, andre, minutter, forr=D: vurder_kanari({'kanari': kan, 'andre': andre, 'for': forr}, minutter, K)[0]
        # 0. the wrong database (13.12.2026): no session at all for the edition the players have is said as that, and is never «to all»
        z = vurder_kanari({'kanari': T(0, 0), 'andre': T(0, 0), 'for': T(0, 0)}, 151, K)
        eq('kanari: ingen økter for den stabile utgaven er feil database, sagt slik', (z[0], 'spillernes database' in z[1]), ('tilbake', True))
        eq('kanari: feil database venter til taket', vurder_kanari({'kanari': T(80, 0), 'andre': T(0, 0), 'for': T(0, 0)}, 61, K)[0], 'venter')
        # 1. a made-up new severe fault that only the canary has: back at once, long before there are sessions enough for the rate
        eq('1 ny feiltype bare i kanarien', vk(T(9, 3, [('Krasj: TypeError: x er ikke en funksjon', 3)]), T(11, 1, [('Krasj: siden stoppet mens den var på skjermen', 1)]), 6), 'tilbake')
        eq('1b samme feiltype hos de andre nå', vk(T(9, 3, [('Krasj: ny', 3)]), T(11, 3, [('Krasj: ny', 3)]), 6), 'venter')
        eq('1c kjent fra dagen før', vk(T(9, 3, [('3D svart skjerm på dagtid', 3)]), T(11, 0), 6), 'venter')
        eq('1d ny, men bare i to økter', vk(T(9, 2, [('Krasj: ny', 2)]), T(11, 0), 6), 'venter')
        # 2. too few sessions: no decision, it waits; and when the time is out it goes back, never to all
        eq('2 for få økter venter', vk(T(12, 1), T(14, 2), 70), 'venter')
        eq('2b for få økter når tida er ute', vk(T(12, 1), T(14, 2), 150), 'tilbake')
        eq('2c nok økter, men for tidlig', vk(T(80, 8), T(85, 9), 40), 'venter')
        eq('2d ingen tall venter, og går tilbake når tida er ute', (vurder_kanari(None, 30, K)[0], vurder_kanari(None, 150, K)[0], vurder_kanari({}, 150, K)[0]), ('venter', 'tilbake', 'tilbake'))
        # 3. a clean edition goes to all when the time and the sessions are there
        eq('3 ren utgave til alle', vk(T(64, 7), T(70, 8), 61), 'alle')
        eq('3b like mange krasj som de andre', vk(T(120, 14), T(118, 13), 90), 'alle')
        # the rate: only when the number says something
        eq('4 tre ganger så mange krasj', vk(T(60, 20), T(62, 6), 45), 'tilbake')
        eq('4b alt krasjer, fem økter', vk(T(5, 5), T(6, 0), 3), 'tilbake')
        eq('4c dobbelt i få økter er ikke nok', vk(T(20, 5), T(22, 2), 20), 'venter')
        eq('4d fire alvorlige er under fem', vk(T(8, 4), T(9, 0), 5), 'venter')
        eq('4e alle krasjer nå, også de andre', vk(T(60, 30), T(62, 29), 45), 'venter')
        eq('4f få andre: dagen før teller', vk(T(60, 30), T(10, 5), 45), 'tilbake')
        eq('halen', (round(hale(5, 5, 0.1), 6), hale(0, 9, 0.1), hale(3, 2, 0.5), round(hale(1, 2, 0.5), 3)), (1e-05, 1.0, 0.0, 0.75))
        # and the whole of it in the folder: a canary, the timer, the link and the pointer
        caddy_old, utgave.CADDYFILE = utgave.CADDYFILE, P('Caddyfile'); open(P('Caddyfile'), 'w').write('\timport kanari kanari\n')
        stable = utgave.current(); sent.clear(); calls = []
        def fake(kan, andre):
            def f(ny, gml, siden):
                calls.append((ny, gml)); return {'ny': kan if ny != stable else andre, 'gml': T(0, 0) if ny == stable and gml != 'bbbbbbbb0002' else D}
            return f
        KQ = dict(K, andel=50, pr='41')
        build('eeeeeeee0005'); utgave.kanari_start('eeeeeeee0005', 'ce5', KQ)
        numbers = fake(T(12, 1), T(14, 2)); r = run()
        eq('kanarien venter', ('venter' in r, utgave.current(), bool(utgave.kanari())), (True, stable, True))
        eq('begge spurt for samme tidsrom', (('eeeeeeee0005', stable) in calls, (stable, 'eeeeeeee0005') in calls), (True, True))
        numbers = fake(T(9, 3, [('Krasj: TypeError: x er ikke en funksjon', 3)]), T(11, 1)); r = run()
        kj = json.load(open(P('current', 'kanari.json')))
        eq('kanarien tilbake', ('TILBAKE' in r, utgave.current(), utgave.kanari(), os.path.lexists(P('kanari')), kj['status'], kj['commit'], kj['pr'], ((kj.get('tall') or {}).get('kanari') or {}).get('okter')),
           (True, stable, None, False, 'tilbake', 'ce5', '41', 9))
        eq('ingen push og ingen sperre', (len(sent), os.path.exists(P('current', 'nodbrems.json'))), (0, False))
        build('ffffffff0006'); utgave.kanari_start('ffffffff0006', 'cf6', KQ)
        numbers = fake(T(64, 7), T(70, 8))
        eq('for tidlig', 'venter' in run(), True)
        r = run(datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(minutes=61))
        eq('kanarien til alle', ('TIL ALLE' in r, utgave.current(), utgave.previous(), utgave.kanari(), utgave.history()[-1]['av'], len(sent)), (True, 'ffffffff0006', stable, None, 'slipp', 0))
        # the brake still watches the edition after it has gone to all, and takes a canary with it when it pulls what the canary stands on
        build('abababab0007'); utgave.kanari_start('abababab0007', 'c07', KQ)
        numbers = lambda ny, gml, siden: {'ny': T(40, 20), 'gml': T(300, 30)} if (ny, gml) == ('ffffffff0006', stable) else {'ny': T(3, 0), 'gml': T(300, 30)}
        r = run()
        eq('nødbremsen tar kanarien med', ('TRUKKET' in r, utgave.current(), utgave.kanari(), utgave._kstate()['status'], len(sent)), (True, stable, None, 'tilbake', 1))
        # the database does not answer: it waits, and goes back when the time is out
        build('cdcdcdcd0008'); utgave.kanari_start('cdcdcdcd0008', 'c08', KQ)
        def boom(ny, gml, siden): raise OSError('nede')
        numbers = boom
        eq('ingen tall: venter', ('venter' in run(), bool(utgave.kanari())), (True, True))
        r = run(datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(minutes=151))
        eq('ingen tall når tida er ute: tilbake', ('TILBAKE' in r, utgave.kanari(), utgave.current()), (True, None, stable))
        # a decision that cannot be carried out (the canary's edition is gone) is back, and a state without its link is put right
        build('efefefef0009'); utgave.kanari_start('efefefef0009', 'c09', KQ); shutil.rmtree(P('releases', 'efefefef0009'))
        numbers = fake(T(64, 7), T(70, 8)); r = run(datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(minutes=61))
        eq('til alle som ikke lar seg gjøre: tilbake', ('TILBAKE' in r, utgave.kanari(), os.path.lexists(P('kanari')), utgave.current()), (True, None, False, stable))
        utgave.CADDYFILE = caddy_old
    finally:
        shutil.rmtree(utgave.SITE, ignore_errors=True); utgave.SITE = old
        numbers, push = real_numbers, real_push
    for b in bad: print('FEIL ' + b)
    print('OK brems selftest' if not bad else 'FEIL brems selftest: %d' % len(bad))
    return 1 if bad else 0


def main():
    if sys.argv[1:] == ['--selftest']: return selftest()
    try: print(run())
    except Exception as e: print('FEIL i brems.py: %s' % str(e)[:300]); return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
