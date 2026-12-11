#!/usr/bin/env python3
"""The production's editions on the game's server: one folder per build, and a pointer that is swapped in one step (live-drift fase 4,
18.11.2026; Jonas: «Egne utgavemapper per bygg på Hetzner med atomisk pekerbytte for umiddelbar tilbakerulling»).

/srv/detstorebla/
  neste/                 what the release job uploads into (rsync, as current/ was before): the next edition, unchanged files kept
  releases/<v>/          one folder per edition, <v> the build's version (version.json «v»): a copy of neste/ made of hard links, so an
                         edition costs only the files that changed
  releases/HISTORY.jsonl one line per swap: {"v", "commit", "at", "av" (slipp, nodbrems, omgjort, tilbake), "fra"}
  current -> releases/<v>  the pointer Caddy serves (root /srv/detstorebla/current); swapped with rename(2), so a request sees the old
                         edition or the new one, never half of each
  in/utgave, out/utgave.json  the release job's question {"id", "versjon", "commit"} and the answer {"id", "ok", "fra", "til", "hvorfor"}

The canary (steg 222, G4 of docs/planer/grunnmuren.md, 11.12.2026): an automatic fix alone goes to a share of the players first.
  kanari -> kanarier/<v>   there while a canary runs, gone otherwise (one unlink ends it). Caddy (tools/server/Caddyfile, «kanari») serves
                         kanari/ut to a request whose bucket has a file in kanari/b/, and current/ to every other
  kanarier/<v>/ut        -> ../../releases/<v>, the canary's edition
  kanarier/<v>/b/<xx>    one empty file per bucket that gets the canary: the lowest N of the 256 (00, 01, …). A player's bucket is the first
                         two hex digits of the cookie dsb_b, which Caddy sets once to a random id, so the same browser gets the same
                         edition every time until the canary is decided: the page, sw.js, version.json and the manifests all follow it.
                         A tool that wants the canary sends dsb_b=00…, one that wants the stable edition dsb_b=ff…
  status/kanari.json     the canary's state; releases/<v>/kanari.json (both editions) the public copy, https://detstorebla.no/kanari.json
  releases/KANARI.jsonl  one line per canary event (start, alle, tilbake, avlost)
The question carries "kanari": {"andel", "min_minutter", "maks_minutter", "min_okter", "pr"} when the release job wants one (the numbers
are tools/server/kanari.json's); the answer then has "kanari": true when it started. The brake (vakt/brems.py) decides it: to all
(the pointer is swapped as in a release) or back (the link is taken away; nothing else moved). Everything falls back to a release to
all, as before: a question without "kanari", a Caddyfile without the canary's lines (kanari_klar), numbers that do not hold.

Runs as the upload user (deploy), which owns /srv/detstorebla: dsb-utgave.path sees in/utgave and starts `utgave.py bytt`; the emergency
brake (tools/server/vakt/brems.py) calls back() itself. KEEP editions are kept, and always the current one and the one before it.

    python3 utgave.py bytt                 the release job's question (what dsb-utgave.service runs)
    python3 utgave.py tilbake --grunn "…"  back to the edition before (by hand; the brake does it from brems.py)
    python3 utgave.py status               the current edition and the ones before it
    python3 utgave.py omgjor               once, by setup.sh: current/ as a folder becomes releases/<v> and the pointer
    python3 utgave.py kanari               the canary now, if any
    python3 utgave.py kanari-tilbake --grunn "…"   end the canary by hand: everyone back on the stable edition
    python3 utgave.py prove start|stopp    a trial of the routing on the test edition (docs/spill-dette/222.md): half the buckets of
                                           test.<domain> get a copy of test/ whose version.json says "kanariprove"
    python3 utgave.py --selftest           the checks of this file, on a folder of its own
"""
import datetime, json, os, re, shutil, sys, tempfile

SITE = os.environ.get('DSB_SITE', '/srv/detstorebla')
KEEP = 6
LINK_MIN = 64 * 1024   # files this large are hard links (the map packs, the models: their names carry their hash, and rsync replaces a file
                       # it changes rather than writing into it); the small ones (the page, version.json, sw.js) are copied, so nothing
                       # that writes into neste/ can ever change an edition that has gone out


def _copy(src, dst):
    if os.path.getsize(src) >= LINK_MIN:
        try: os.link(src, dst); return dst
        except OSError: pass
    return shutil.copy2(src, dst)
V_RE = re.compile(r'^[0-9a-f]{8,40}$')
BUCKETS = 256          # the first two hex digits of the cookie dsb_b
ANDEL_MAKS = 50        # a canary is never more than half the players
KANARI_MAKS_MIN = 170  # brems_tall reads at most the last three hours, so a canary is decided before that
KLAR_RE = re.compile(r'^[ \t]*import[ \t]+kanari[ \t]+kanari[ \t]*$', re.M)   # the line of tools/server/Caddyfile that gives the production the canary
CADDYFILE = os.environ.get('DSB_CADDYFILE', '/etc/caddy/Caddyfile')


def P(*a): return os.path.join(SITE, *a)


def now(): return datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def version_of(d):
    try: return json.load(open(os.path.join(d, 'version.json')))
    except Exception: return {}


def current():
    """The version the pointer shows, or '' when current/ is not a pointer (before omgjor)."""
    c = P('current')
    if not os.path.islink(c): return ''
    return os.path.basename(os.readlink(c).rstrip('/'))


def history():
    try: return [json.loads(l) for l in open(P('releases', 'HISTORY.jsonl')) if l.strip()]
    except FileNotFoundError: return []


def _log(entry):
    with open(P('releases', 'HISTORY.jsonl'), 'a') as f: f.write(json.dumps(entry) + '\n')


def point(v):
    """The pointer to releases/<v>, swapped in one step (symlink beside it, then rename over the old one)."""
    if not V_RE.match(v) or not os.path.isdir(P('releases', v)): raise ValueError('ingen utgave %s' % v)
    tmp = P('.current.%d' % os.getpid())
    if os.path.lexists(tmp): os.unlink(tmp)
    os.symlink(os.path.join('releases', v), tmp)
    os.replace(tmp, P('current'))


def previous():
    """The edition before the current one: the «fra» of the newest swap to it, if its folder is still there."""
    cur = current()
    for e in reversed(history()):
        if e.get('v') == cur and e.get('fra') and os.path.isdir(P('releases', e['fra'])): return e['fra']
    return ''


def prune():
    keep = {current(), previous(), (kanari() or {}).get('v')}
    for e in reversed(history()):
        if len(keep) >= KEEP + 2: break
        keep.add(e.get('v'))
    for d in os.listdir(P('releases')):
        if V_RE.match(d) and d not in keep and os.path.isdir(P('releases', d)): shutil.rmtree(P('releases', d), ignore_errors=True)


def _edition(v):
    """releases/<v> made of neste/, if it is not there already."""
    if not V_RE.match(v or ''): raise ValueError('ikke en versjon: %r' % v)
    dest = P('releases', v)
    if not os.path.isdir(dest):
        meta = version_of(P('neste'))
        if meta.get('v') != v: raise ValueError('neste/ har versjon %r, ikke %s' % (meta.get('v'), v))
        if meta.get('ch'): raise ValueError('neste/ er et testbygg (ch=%s)' % meta.get('ch'))
        tmp = tempfile.mkdtemp(prefix='.ny-', dir=P('releases'))
        os.rmdir(tmp)
        shutil.copytree(P('neste'), tmp, copy_function=_copy, symlinks=True)   # hard links for the large files: an edition costs what changed
        os.rename(tmp, dest)
    return dest


def publish(v, commit='', av='slipp'):
    """neste/ as releases/<v>, and the pointer to it. Returns the edition before."""
    if not V_RE.match(v or ''): raise ValueError('ikke en versjon: %r' % v)
    if not os.path.islink(P('current')): raise ValueError('current/ er ikke en peker ennå (setup.sh: utgave.py omgjor)')
    fra = current()
    if fra == v: _edition(v); return fra
    k = kanari(); old = _kstate()
    # a canary is decided by the brake and by nothing else: its own edition does not go to all by a question that lacks "kanari" (a
    # re-run of the release job at night, or with the switch off), neither while it runs nor after it was taken back
    if k and k.get('v') == v: raise ValueError('utgaven %s går som kanari og avgjøres av serveren' % v)
    if old.get('v') == v and old.get('status') == 'tilbake': raise ValueError('utgaven %s ble rullet tilbake av kanarien (%s)' % (v, old.get('grunn', '')))
    _edition(v)
    if k: kanari_slutt('avlost', 'et slipp til alle (%s) kom mens kanarien gikk' % v)   # a release to all contains it, or replaces it
    point(v)
    _log({'v': v, 'commit': commit or '', 'at': now(), 'av': av, 'fra': fra})
    prune()
    return fra


def back(grunn='', av='tilbake'):
    """Back to the edition before. Returns (from, to)."""
    cur, prev = current(), previous()
    if not prev: raise ValueError('ingen utgave å gå tilbake til')
    point(prev)
    _log({'v': prev, 'commit': next((e.get('commit', '') for e in reversed(history()) if e.get('v') == prev), ''), 'at': now(), 'av': av, 'fra': cur,
          'grunn': (grunn or '')[:300]})
    return cur, prev


# ---------- the canary (steg 222) ----------

def bucket_of(cookie):
    """The bucket (0..255) of a cookie dsb_b, or None when it is not one Caddy made (Caddy then gives the request a new id)."""
    m = re.match(r'^([0-9a-f]{2})[0-9a-f-]+$', cookie or '')
    return int(m.group(1), 16) if m else None


def n_buckets(andel):
    """How many of the 256 buckets a share in per cent is: at least one, at most ANDEL_MAKS per cent."""
    a = max(0.0, min(float(andel), float(ANDEL_MAKS)))
    return max(1, min(int(round(a * BUCKETS / 100.0)), BUCKETS * ANDEL_MAKS // 100))


def serves(cookie, name='kanari'):
    """What Caddy's lines do, for the checks here: the folder a request with this cookie is served from."""
    b = bucket_of(cookie)
    if b is not None and os.path.exists(P(name, 'b', '%02x' % b)) and os.path.isdir(P(name, 'ut')): return os.path.realpath(P(name, 'ut'))
    return os.path.realpath(P('current'))


def kanari_klar():
    """Caddy on this server has the canary's lines (setup.sh has been run since steg 222). Without them a canary would reach no one."""
    try: return bool(KLAR_RE.search(open(CADDYFILE, encoding='utf-8').read()))
    except Exception: return False


def _kstate():
    try: return json.load(open(P('status', 'kanari.json')))
    except Exception: return {}


def _kwrite(st):
    os.makedirs(P('status'), exist_ok=True)
    tmp = P('status', '.kanari.json'); open(tmp, 'w').write(json.dumps(st, ensure_ascii=False)); os.replace(tmp, P('status', 'kanari.json'))
    # the public copy, in both editions, so the address answers the same whichever edition a request gets (counts and versions only)
    pub = {k: st.get(k) for k in ('status', 'v', 'fra', 'commit', 'pr', 'andel', 'at', 'avgjort', 'grunn', 'tall', 'min_minutter', 'maks_minutter', 'min_okter')}
    for d in {st.get('v'), st.get('fra'), current()}:
        if d and V_RE.match(d) and os.path.isdir(P('releases', d)):
            p = P('releases', d, 'kanari.json'); t = p + '.tmp'
            open(t, 'w').write(json.dumps(pub, ensure_ascii=False, indent=1)); os.chmod(t, 0o644); os.replace(t, p)


def _klog(entry):
    with open(P('releases', 'KANARI.jsonl'), 'a') as f: f.write(json.dumps(entry, ensure_ascii=False) + '\n')


def kanari():
    """The canary that runs now ({v, fra, commit, pr, andel, buckets, at, …}), or None. The link is what counts: without it no one gets it."""
    st = _kstate()
    if st.get('status') != 'gar' or not os.path.islink(P('kanari')): return None
    if os.path.basename(os.readlink(P('kanari')).rstrip('/')) != st.get('v'): return None
    return st


def _klink(name, target):
    """The link <name> -> target swapped in one step, or taken away (target None)."""
    if target is None:
        try: os.unlink(P(name))
        except FileNotFoundError: pass
        return
    tmp = P('.%s.%d' % (name, os.getpid()))
    if os.path.lexists(tmp): os.unlink(tmp)
    os.symlink(target, tmp); os.replace(tmp, P(name))


def _kfolder(key, edition_rel, n):
    """kanarier/<key>/ with ut -> the edition and the n lowest buckets, made whole beside the old one before the link is swapped."""
    d = P('kanarier', key)
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(os.path.join(d, 'b'))
    os.symlink(edition_rel, os.path.join(d, 'ut'))
    for i in range(n): open(os.path.join(d, 'b', '%02x' % i), 'w').close()
    return d


def kanari_tall(k):
    """The numbers of a question's "kanari", held to what is safe: (andel, min_minutter, maks_minutter, min_okter), or a ValueError."""
    try:
        andel = float(k.get('andel')); lo = int(k.get('min_minutter')); hi = int(k.get('maks_minutter')); n = int(k.get('min_okter'))
    except Exception: raise ValueError('kanariens tall mangler eller er ikke tall')
    if not (1 <= andel <= ANDEL_MAKS): raise ValueError('andelen %s er utenfor 1–%d %%' % (andel, ANDEL_MAKS))
    if not (10 <= lo <= hi <= KANARI_MAKS_MIN): raise ValueError('tida %s–%s min er utenfor 10–%d' % (lo, hi, KANARI_MAKS_MIN))
    if not (20 <= n <= 5000): raise ValueError('min_okter %s er utenfor 20–5000' % n)
    return andel, lo, hi, n


def kanari_start(v, commit, k):
    """neste/ as releases/<v>, served to a share of the players; current stays. Returns the state."""
    andel, lo, hi, n = kanari_tall(k)
    if not os.path.islink(P('current')): raise ValueError('current/ er ikke en peker ennå (setup.sh: utgave.py omgjor)')
    fra = current()
    if fra == v: raise ValueError('%s er alt utgaven alle har' % v)
    old = _kstate()
    if old.get('v') == v and old.get('status') == 'tilbake': raise ValueError('utgaven %s ble rullet tilbake av kanarien (%s)' % (v, old.get('grunn', '')))
    cur = kanari()
    if cur and cur.get('v') == v: return cur
    _edition(v)
    if cur: kanari_slutt('avlost', 'en ny kanari (%s) kom mens denne gikk' % v)
    nb = n_buckets(andel)
    _kfolder(v, os.path.join('..', '..', 'releases', v), nb)
    pr = str(k.get('pr') or '')
    st = {'status': 'gar', 'v': v, 'fra': fra, 'commit': commit or '', 'pr': pr if re.match(r'^[0-9]{1,9}$', pr) else '', 'andel': round(nb * 100.0 / BUCKETS, 1),
          'buckets': nb, 'at': now(), 'min_minutter': lo, 'maks_minutter': hi, 'min_okter': n}
    _kwrite(st)                                        # the state first: a link without a state would be a canary no one decides
    _klink('kanari', os.path.join('kanarier', v))
    _klog(dict(st, hva='start'))
    return st


def kanari_slutt(utfall, grunn='', tall=None):
    """The canary's end. 'alle': the pointer to its edition, as a release (the brake then watches it for two hours as any release).
    'tilbake' and 'avlost': the link is taken away and everyone is on the stable edition again; nothing else has moved. Returns the state."""
    st = _kstate()
    if st.get('status') != 'gar': raise ValueError('ingen kanari går')
    v = st.get('v', '')
    if utfall == 'alle':
        if not os.path.isdir(P('releases', v)): raise ValueError('kanariens utgave %s er borte' % v)
        # (safe to run again after a stop half-way: the pointer is moved once, and logged once with the stable edition as the one before)
        if current() != v: point(v)
        h = history()
        if not h or h[-1].get('v') != v: _log({'v': v, 'commit': st.get('commit', ''), 'at': now(), 'av': 'slipp', 'fra': st.get('fra', ''), 'kanari': True})
    elif utfall in ('tilbake', 'avlost'):
        # (a stop half-way through «alle» may have left the pointer on the canary: back is then back for everyone)
        if utfall == 'tilbake' and current() == v and st.get('fra') and os.path.isdir(P('releases', st['fra'])):
            point(st['fra']); _log({'v': st['fra'], 'commit': '', 'at': now(), 'av': 'kanari-tilbake', 'fra': '', 'grunn': (grunn or '')[:300]})
    else: raise ValueError('ukjent utfall %r' % utfall)
    _klink('kanari', None)
    st = dict(st, status=utfall, avgjort=now(), grunn=(grunn or '')[:300], tall=tall)
    _kwrite(st)
    _klog(dict(st, hva=utfall))
    shutil.rmtree(P('kanarier', v), ignore_errors=True)
    if utfall == 'alle': prune()
    return st


def kanari_hel(alder_s=120):
    """A state and a link that do not agree (a stop between the two writes) are put right, to the safe side: no one gets the canary, and
    the state says back. Not within the first two minutes, while a start may be between its two writes. Returns what it did, or ''."""
    st = _kstate(); link = os.path.basename(os.readlink(P('kanari')).rstrip('/')) if os.path.islink(P('kanari')) else ''
    ok = st.get('status') == 'gar' and link == st.get('v')
    if ok or (st.get('status') != 'gar' and not link): return ''
    try: age = (datetime.datetime.now(datetime.timezone.utc) - datetime.datetime.fromisoformat(str(st.get('at')).replace('Z', '+00:00'))).total_seconds()
    except Exception: age = 10 ** 9
    if st.get('status') == 'gar' and age < alder_s: return ''
    if st.get('status') == 'gar':
        kanari_slutt('tilbake', 'kanarien sto uten lenke (et stopp midt i et bytte)'); return 'tilstanden «går» uten lenke: satt til tilbake'
    _klink('kanari', None); return 'en lenke uten kanari (%s) er tatt bort' % link


def prove(what):
    """A trial of Caddy's lines on the test edition, with no release: kanari-test -> a copy of test/ whose version.json says so."""
    if what == 'stopp':
        _klink('kanari-test', None); shutil.rmtree(P('kanarier', 'prove'), ignore_errors=True); shutil.rmtree(P('kanarier', 'prove-ut'), ignore_errors=True)
        return 'prøven er tatt bort: test-adressen gir alle test/'
    if not os.path.isdir(P('test')): raise ValueError('ingen test/ å prøve på')
    ut = P('kanarier', 'prove-ut')
    shutil.rmtree(ut, ignore_errors=True); os.makedirs(P('kanarier'), exist_ok=True)
    shutil.copytree(P('test'), ut, copy_function=_copy, symlinks=True)
    meta = version_of(ut); meta['kanariprove'] = True
    t = os.path.join(ut, 'version.json'); os.unlink(t); open(t, 'w').write(json.dumps(meta)); os.chmod(t, 0o644)
    _kfolder('prove', os.path.join('..', 'prove-ut'), BUCKETS // 2)
    _klink('kanari-test', os.path.join('kanarier', 'prove'))
    return 'prøven står: bøttene 00–7f på test-adressen får en kopi av test/ med "kanariprove" i version.json (Caddy klar: %s)' % ('ja' if kanari_klar() else 'NEI')


def migrate():
    """current/ as a folder (before fase 4) becomes releases/<v>, the pointer, and neste/ a copy to upload into."""
    os.makedirs(P('releases'), exist_ok=True)
    c = P('current')
    if os.path.islink(c): return 'allerede en peker: ' + current()
    v = version_of(c).get('v') or ''
    if not V_RE.match(v):
        v = '0' * 8 + datetime.datetime.now(datetime.timezone.utc).strftime('%H%M%S')   # a placeholder page, before the first upload
    if os.path.isdir(P('releases', v)): os.rename(c, c + '.gammel-' + now().replace(':', ''))
    else: os.rename(c, P('releases', v))
    os.symlink(os.path.join('releases', v), c)
    if not os.path.isdir(P('neste')): shutil.copytree(P('releases', v), P('neste'), copy_function=_copy, symlinks=True)
    _log({'v': v, 'commit': '', 'at': now(), 'av': 'omgjort', 'fra': ''})
    return 'omgjort: ' + v


def answer_question():
    q, res = {}, {}
    try:
        q = json.load(open(P('in', 'utgave')))
        v, commit, k = q.get('versjon', ''), q.get('commit', ''), q.get('kanari')
        started, why_not = False, ''
        if isinstance(k, dict):
            # a canary when everything for it holds; anything missing, and the release goes to all as before steg 222
            try:
                kanari_tall(k)
                if not kanari_klar(): raise ValueError('Caddy på serveren har ikke kanariens linjer (setup.sh)')
                if current() == v: raise ValueError('utgaven er alt ute')
            except ValueError as e: why_not = str(e)[:200]
            if not why_not:
                fra = current(); kanari_start(v, commit, k); started = True   # (an error here is the question's error: nothing goes out)
        if not started: fra = publish(v, commit, 'slipp')
        res = {'id': q.get('id', ''), 'ok': True, 'fra': fra, 'til': current(), 'hvorfor': ''}
        if isinstance(k, dict): res.update({'kanari': started, 'hvorfor_ikke': why_not, 'andel': (kanari() or {}).get('andel')})
    except Exception as e:
        res = {'id': q.get('id', ''), 'ok': False, 'fra': current(), 'til': current(), 'hvorfor': str(e)[:300]}
    os.makedirs(P('out'), exist_ok=True)
    tmp = P('out', '.utgave.json'); open(tmp, 'w').write(json.dumps(res) + '\n'); os.chmod(tmp, 0o644); os.replace(tmp, P('out', 'utgave.json'))
    print(json.dumps(res))
    return 0


def selftest():
    global SITE
    bad = []
    def eq(what, got, want):
        if got != want: bad.append('%s: %r, ventet %r' % (what, got, want))
    old, SITE = SITE, tempfile.mkdtemp(prefix='utgave-')
    try:
        def build(v, extra=''):
            os.makedirs(P('neste'), exist_ok=True)
            json.dump({'v': v, 'at': now()}, open(P('neste', 'version.json'), 'w'))
            open(P('neste', 'index.html'), 'w').write('<p>%s%s</p>' % (v, extra))
            if not os.path.exists(P('neste', 'stor.bin')): open(P('neste', 'stor.bin'), 'w').write('x' * (LINK_MIN + 10))   # unchanged between editions
        os.makedirs(P('current')); json.dump({'v': 'aaaaaaaa0001'}, open(P('current', 'version.json'), 'w')); open(P('current', 'index.html'), 'w').write('gammel')
        open(P('current', 'stor.bin'), 'w').write('x' * (LINK_MIN + 10))
        eq('omgjør', migrate(), 'omgjort: aaaaaaaa0001')
        eq('pekeren', (os.path.islink(P('current')), current(), open(P('current', 'index.html')).read()), (True, 'aaaaaaaa0001', 'gammel'))
        eq('omgjør igjen', migrate(), 'allerede en peker: aaaaaaaa0001')
        build('bbbbbbbb0002')
        eq('slipp', publish('bbbbbbbb0002', 'c2'), 'aaaaaaaa0001')
        eq('ny side', open(P('current', 'index.html')).read(), '<p>bbbbbbbb0002</p>')
        eq('harde lenker', os.stat(P('releases', 'bbbbbbbb0002', 'stor.bin')).st_ino == os.stat(P('neste', 'stor.bin')).st_ino, True)
        build('cccccccc0003', ' ny')
        eq('neste endret rører ikke utgaven', open(P('releases', 'bbbbbbbb0002', 'index.html')).read(), '<p>bbbbbbbb0002</p>')
        try: publish('dddddddd0004'); bad.append('feil versjon ble sluppet')
        except ValueError: pass
        eq('feil versjon står', current(), 'bbbbbbbb0002')
        publish('cccccccc0003', 'c3')
        eq('forrige', previous(), 'bbbbbbbb0002')
        eq('tilbake', back('prøve', 'nodbrems'), ('cccccccc0003', 'bbbbbbbb0002'))
        eq('etter tilbake', (current(), open(P('current', 'index.html')).read(), history()[-1]['av'], history()[-1]['commit']), ('bbbbbbbb0002', '<p>bbbbbbbb0002</p>', 'nodbrems', 'c2'))
        json.dump({'v': 'eeeeeeee0005', 'ch': 'test'}, open(P('neste', 'version.json'), 'w'))
        try: publish('eeeeeeee0005'); bad.append('et testbygg ble sluppet')
        except ValueError: pass
        for i in range(10):
            build('f%011d' % i); publish('f%011d' % i)
        dirs = sorted(d for d in os.listdir(P('releases')) if V_RE.match(d))
        eq('ryddet', len(dirs) <= KEEP + 2 and current() in dirs and previous() in dirs, True)
        os.makedirs(P('in'), exist_ok=True); build('abcdef012345')
        json.dump({'id': 'q1', 'versjon': 'abcdef012345', 'commit': 'c9'}, open(P('in', 'utgave'), 'w')); answer_question()
        r = json.load(open(P('out', 'utgave.json')))
        eq('spørsmålet', (r['id'], r['ok'], r['til']), ('q1', True, 'abcdef012345'))
        json.dump({'id': 'q2', 'versjon': '../../etc'}, open(P('in', 'utgave'), 'w')); answer_question()
        r = json.load(open(P('out', 'utgave.json')))
        eq('stier nektes', (r['id'], r['ok'], r['til']), ('q2', False, 'abcdef012345'))
        # ---- the canary (steg 222): two editions at once, the same one for the same player each time ----
        global CADDYFILE
        caddy_old, CADDYFILE = CADDYFILE, P('Caddyfile')
        K = {'andel': 50, 'min_minutter': 60, 'maks_minutter': 150, 'min_okter': 60, 'pr': '777'}
        ck = lambda b: '%02x' % b + '3f9c1e-0000-4000-8000-000000000000'
        read = lambda cookie, f='index.html', name='kanari': open(os.path.join(serves(cookie, name), f)).read()
        stable = current()
        # a server whose Caddy has not got the canary's lines: the question's canary becomes a release to all, as before
        build('c0ffee000001'); json.dump({'id': 'k0', 'versjon': 'c0ffee000001', 'commit': 'k0c', 'kanari': K}, open(P('in', 'utgave'), 'w')); answer_question()
        r = json.load(open(P('out', 'utgave.json')))
        eq('uten Caddys linjer: til alle', (r['ok'], r['kanari'], r['til'], kanari(), os.path.lexists(P('kanari'))), (True, False, 'c0ffee000001', None, False))
        open(P('Caddyfile'), 'w').write('x.no {\n\troot * /srv/x/current\n\timport kanari kanari\n}\ntest.x.no {\n\timport kanari kanari-test\n}\n')
        stable = current()
        build('c0ffee000002'); json.dump({'id': 'k1', 'versjon': 'c0ffee000002', 'commit': 'k1c', 'kanari': K}, open(P('in', 'utgave'), 'w')); answer_question()
        r = json.load(open(P('out', 'utgave.json')))
        eq('kanarien startet, pekeren står', (r['ok'], r['kanari'], r['til'], current(), (kanari() or {}).get('v')), (True, True, stable, stable, 'c0ffee000002'))
        got = [read(ck(b)) for b in range(256)]
        eq('halvparten får den nye', (sum(1 for g in got if 'c0ffee000002' in g), sum(1 for g in got if stable in g)), (128, 128))
        eq('fast per spiller', [read(ck(b)) for b in range(256)] + [read(ck(b)) for b in range(256)], got + got)
        eq('de laveste bøttene', ('c0ffee000002' in got[0], 'c0ffee000002' in got[127], stable in got[128], stable in got[255]), (True, True, True, True))
        eq('version.json følger utgaven', (json.loads(read(ck(0), 'version.json'))['v'], json.loads(read(ck(255), 'version.json'))['v']), ('c0ffee000002', stable))
        eq('ukjent kjeks får den stabile', (stable in read(''), stable in read('../../etc'), stable in read('ZZ')), (True, True, True))
        eq('status ute i begge', (json.load(open(os.path.join(serves(ck(0)), 'kanari.json')))['status'], json.load(open(os.path.join(serves(ck(255)), 'kanari.json')))['status']), ('gar', 'gar'))
        eq('forrige er ikke kanarien', previous() != 'c0ffee000002', True)
        for i in range(8): prune()
        eq('ryddingen lar kanarien stå', os.path.isdir(P('releases', 'c0ffee000002')), True)
        # back: one unlink, everyone on the stable edition, nothing else moved, and the same edition does not come again as a canary
        st = kanari_slutt('tilbake', 'ny alvorlig feil i 3 økter', {'kanari': {'okter': 9}})
        eq('tilbake', (current(), kanari(), os.path.lexists(P('kanari')), [stable in read(ck(b)) for b in (0, 127, 128, 255)]), (stable, None, False, [True] * 4))
        eq('status tilbake', (json.load(open(P('current', 'kanari.json')))['status'], json.load(open(P('current', 'kanari.json')))['commit'], st['pr']), ('tilbake', 'k1c', '777'))
        eq('forrige etter tilbake', previous() != 'c0ffee000002', True)
        json.dump({'id': 'k2', 'versjon': 'c0ffee000002', 'commit': 'k1c', 'kanari': K}, open(P('in', 'utgave'), 'w')); answer_question()
        r = json.load(open(P('out', 'utgave.json')))
        eq('en tilbakerullet kanari kommer ikke igjen', (r['ok'], current(), kanari()), (False, stable, None))
        # to all: the pointer is swapped as in a release, and the edition before is the stable one
        build('c0ffee000003'); st = kanari_start('c0ffee000003', 'k3c', dict(K, andel=25))
        eq('en firedel', (st['buckets'], sum(1 for b in range(256) if 'c0ffee000003' in read(ck(b)))), (64, 64))
        kanari_slutt('alle', 'holdt')
        h = history()[-1]
        eq('til alle', (current(), previous(), kanari(), h['av'], h.get('kanari'), h['commit'], all('c0ffee000003' in read(ck(b)) for b in (0, 200))), ('c0ffee000003', stable, None, 'slipp', True, 'k3c', True))
        # a release to all while a canary runs replaces it; numbers outside the bounds are a release to all
        build('c0ffee000004'); kanari_start('c0ffee000004', 'k4c', K); build('c0ffee000005'); publish('c0ffee000005', 'k5c')
        eq('et slipp avløser kanarien', (current(), kanari(), _kstate()['status']), ('c0ffee000005', None, 'avlost'))
        build('c0ffee000006'); json.dump({'id': 'k6', 'versjon': 'c0ffee000006', 'commit': 'k6c', 'kanari': dict(K, andel=80)}, open(P('in', 'utgave'), 'w')); answer_question()
        r = json.load(open(P('out', 'utgave.json')))
        eq('tall utenfor grensene: til alle', (r['ok'], r['kanari'], current()), (True, False, 'c0ffee000006'))
        for bad_k in (dict(K, maks_minutter=400), dict(K, min_okter=2), dict(K, min_minutter='x'), {}):
            try: kanari_tall(bad_k); bad.append('kanari_tall godtok %r' % bad_k)
            except ValueError: pass
        eq('bøtter', (n_buckets(50), n_buckets(25), n_buckets(0.1), n_buckets(99), bucket_of('7f-abc'), bucket_of('7'), bucket_of('7g00')), (128, 64, 1, 128, 127, None, None))
        # the real Caddyfile of the repository has the line kanari_klar looks for (beside this file in a checkout; not on the server)
        real = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'Caddyfile')
        if os.path.exists(real):
            CADDYFILE = real; eq('repoets Caddyfile er klar', kanari_klar(), True); CADDYFILE = P('Caddyfile')
        open(P('Caddyfile.gml'), 'w').write('x.no {\n\troot * /srv/x/current\n}\ntest.x.no {\n\timport kanari kanari-test\n}\n')
        CADDYFILE = P('Caddyfile.gml'); eq('bare testadressens linje er ikke klar', kanari_klar(), False); CADDYFILE = P('Caddyfile')
        # a canary's own edition never goes to all by a question without "kanari": not while it runs, not after it was taken back
        stable = current(); build('c0ffee000007'); kanari_start('c0ffee000007', 'k7c', K)
        json.dump({'id': 'k7', 'versjon': 'c0ffee000007', 'commit': 'k7c'}, open(P('in', 'utgave'), 'w')); answer_question()
        r = json.load(open(P('out', 'utgave.json')))
        eq('kanarien går ikke til alle av et spørsmål', (r['ok'], current(), (kanari() or {}).get('v')), (False, stable, 'c0ffee000007'))
        kanari_slutt('tilbake', 'prøve')
        json.dump({'id': 'k8', 'versjon': 'c0ffee000007', 'commit': 'k7c'}, open(P('in', 'utgave'), 'w')); answer_question()
        r = json.load(open(P('out', 'utgave.json')))
        eq('en tilbakerullet utgave går ikke til alle av et spørsmål', (r['ok'], current()), (False, stable))
        # «alle» stopped half-way (the pointer moved, the rest not) and run again: one line in the history, the stable edition before it
        build('c0ffee000008'); kanari_start('c0ffee000008', 'k8c', K); point('c0ffee000008'); n0 = len(history())
        kanari_slutt('alle', 'holdt')
        eq('alle etter et halvt bytte', (current(), previous(), len(history()) - n0, kanari()), ('c0ffee000008', stable, 1, None))
        # and back after such a half swap is back for everyone
        stable = current(); build('c0ffee000009'); kanari_start('c0ffee000009', 'k9c', K); point('c0ffee000009')
        kanari_slutt('tilbake', 'feil')
        eq('tilbake etter et halvt bytte', (current(), kanari(), os.path.lexists(P('kanari'))), (stable, None, False))
        # a state and a link that do not agree are put right to the safe side, but not while a start may be between its writes
        build('c0ffee00000a'); kanari_start('c0ffee00000a', 'kac', K); os.unlink(P('kanari'))
        eq('ung tilstand uten lenke røres ikke', (kanari_hel(), _kstate()['status']), ('', 'gar'))
        eq('tilstand uten lenke heles', (bool(kanari_hel(0)), _kstate()['status'], kanari_hel(0)), (True, 'tilbake', ''))
        os.makedirs(P('kanarier', 'c0ffee00000a', 'b'), exist_ok=True); os.symlink(os.path.join('kanarier', 'c0ffee00000a'), P('kanari'))
        eq('lenke uten kanari tas bort', (bool(kanari_hel(0)), os.path.lexists(P('kanari'))), (True, False))
        # the trial on the test edition: half the buckets get a copy of test/ that says so, and it goes away whole
        os.makedirs(P('test')); json.dump({'v': 'abc123abc123', 'ch': 'test'}, open(P('test', 'version.json'), 'w')); open(P('test', 'index.html'), 'w').write('test')
        prove('start')
        tv = lambda b: json.load(open(P('kanari-test', 'ut', 'version.json'))) if os.path.exists(P('kanari-test', 'b', '%02x' % b)) else json.load(open(P('test', 'version.json')))
        eq('prøven', (tv(0).get('kanariprove'), tv(127).get('kanariprove'), tv(128).get('kanariprove'), tv(0)['v'], 'kanariprove' in open(P('test', 'version.json')).read()), (True, True, None, 'abc123abc123', False))
        prove('stopp')
        eq('prøven borte', (os.path.lexists(P('kanari-test')), os.path.isdir(P('kanarier', 'prove-ut'))), (False, False))
        CADDYFILE = caddy_old
    finally:
        shutil.rmtree(SITE, ignore_errors=True); SITE = old
    for b in bad: print('FEIL ' + b)
    print('OK utgave selftest' if not bad else 'FEIL utgave selftest: %d' % len(bad))
    return 1 if bad else 0


def main():
    a = sys.argv[1:]
    if a == ['--selftest']: return selftest()
    if a == ['bytt']: return answer_question()
    if a == ['status']:
        print('nå: %s, før: %s' % (current() or '(ingen peker)', previous() or '-'))
        k = kanari()
        if k: print('  kanari: %s til %s %% siden %s' % (k.get('v'), k.get('andel'), k.get('at')))
        for e in history()[-8:]: print('  %s %s %s fra %s %s' % (e.get('at'), e.get('av'), e.get('v'), e.get('fra') or '-', e.get('grunn', '')))
        return 0
    if a == ['omgjor']: print(migrate()); return 0
    if a == ['kanari']:
        k = kanari(); print(json.dumps(k, ensure_ascii=False) if k else 'ingen kanari går (siste: %s)' % json.dumps(_kstate(), ensure_ascii=False)[:300])
        print('Caddy har kanariens linjer: %s' % ('ja' if kanari_klar() else 'nei')); return 0
    if a[:1] == ['kanari-tilbake']:
        g = a[2] if len(a) > 2 and a[1] == '--grunn' else 'for hånd'
        st = kanari_slutt('tilbake', g); print('kanarien %s er tatt bort; alle har %s' % (st.get('v'), current())); return 0
    if a[:1] == ['prove'] and a[1:] in (['start'], ['stopp']): print(prove(a[1])); return 0
    if a[:1] == ['tilbake']:
        g = a[2] if len(a) > 2 and a[1] == '--grunn' else 'for hånd'
        print('tilbake: %s -> %s' % back(g)); return 0
    print(__doc__); return 2


if __name__ == '__main__':
    sys.exit(main())
