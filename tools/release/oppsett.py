#!/usr/bin/env python3
"""The server setup a release changes, and whether it has been run on the server (steg 230, 11.12.2026).

Jonas 11.12.2026, after the release of that day had to be started by hand: until then tools/release/slipp.py stopped the night's release
on every change under tools/server/ (rt/ apart): «setup.sh må kjøres på serveren først … venter på Jonas», with no way to see that it
had been run. A release with a server file never went by itself. The Edge Functions had the same fault until 07.12.2026
(tools/release/funksjoner.py); this is the same answer for the servers.

- **What a setup is.** A setup is the files one setup script puts on one server (SETS below): `spill` is what tools/server/setup.sh
  installs on the game's server, `port` what tools/server/gate/setup.sh installs on the save gate's. Its fingerprint is a hash over
  those files' paths and contents at a commit. A release changes a setup when its fingerprint at the head is not the one at the base.
  The rest of tools/server/ needs no setup (FREE: the relays the roll-out uploads itself, the numbers the workflows read from the
  checkout, the tools run by hand), and a file there that is in neither list is «utenfor»: the release waits for it, as every server
  file did before, until it is put in a list here.
- **The server says what it has.** tools/server/setup.sh ends by writing the fingerprint of what that run installed, and the time,
  to a file the game's server shows: https://detstorebla.no/oppsett.json ({"avtrykk", "tid"}, nothing else: no paths, no keys). It
  reckons it the same way as this file does (the selftest runs the script's own lines against this file's). When the server answers,
  its answer is what counts for `spill`. The gate's server shows nothing (only SSH listens there).
- **What is written down.** tools/release/oppsett-ute.json holds, for each setup, the fingerprint that was run on the server, read
  **from the commit being released**. It counts when the server does not answer (and always for `port`). It is written by `ute` below,
  by Jonas or a session with him, **after the setup script has been run as root on the server from that commit. A routine never
  writes it** and never runs a setup. tools/release/ is `hoy` in tools/ci/risiko.py, so the file reaches the working branch only
  through a pull request Jonas has let in.
- **Before or after.** A changed setup must be run **before** the release (the release's own jobs may need it): that is the
  standard, and the release waits. A change can say itself that the setup may be run **after** (tools/release/oppsett-etter.json,
  written by `etter` below in the same pull request as the change): «from fingerprint A to fingerprint B the server may lag, because
  …». It holds only from what the server is known to have (its own answer, or the file above), step by step; any other change to the
  setup gives another fingerprint, and the release waits again.
- **What cannot be read stops the release, as before:** no answer and nothing written down, a file that is not JSON, a fingerprint
  that is not one.

    python3 tools/release/oppsett.py                       the setups at HEAD: fingerprint, what is written down, what the server shows
    python3 tools/release/oppsett.py ute <navn> [--commit REF] [--tid UTC]
                                                           write <navn> (spill, port) as run, with the fingerprint at REF (HEAD)
    python3 tools/release/oppsett.py etter <navn> --grunn "…" [--fra REF]
                                                           the change in the working tree says: the setup may be run after the release
                                                           (from the fingerprint at REF, HEAD when not given, to the working tree's)
    python3 tools/release/oppsett.py --selftest            the checks of this file
"""
import argparse, datetime, hashlib, json, os, re, subprocess, sys, time, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRV = 'tools/server/'
RECORD = 'tools/release/oppsett-ute.json'
AFTER = 'tools/release/oppsett-etter.json'
WORK = 'ccr-5e1ba2f4-pusvyd'
RAW = 'https://raw.githubusercontent.com/Grubleriet-AS/FishyBusiness-/%s/tools/server/' % WORK
# the setups: the files (under tools/server/) each setup script installs, where the server shows the fingerprint of its last run, and
# what Jonas does when it is missing. `spill` must be the files tools/server/setup.sh reckons its fingerprint over (the selftest holds
# the two lists together)
SETS = {
    'spill': {'files': ('Caddyfile', 'rt-roll.sh', 'setup.sh', 'utgave.py', 'vakt/brems.py', 'vakt/setup.sh', 'vakt/vakt.sh'),
              'url': 'https://detstorebla.no/oppsett.json',
              'gjor': 'kjør setup.sh på spillets server som root (curl -fsSL %ssetup.sh -o /root/setup.sh && bash /root/setup.sh detstorebla.no); serveren viser da avtrykket selv på detstorebla.no/oppsett.json. Svarer den ikke der etterpå, føres det i en økt: python3 tools/release/oppsett.py ute spill' % RAW},
    'port': {'files': ('gate/gate.py', 'gate/migrer.py', 'gate/setup.sh'), 'url': None,
             'gjor': 'kjør gate/setup.sh på lagringsportens server som root (curl -fsSL %sgate/setup.sh | bash), og før det etterpå i en økt: python3 tools/release/oppsett.py ute port' % RAW},
}
# what needs no setup: the two relays (the roll-out uploads them and the server swaps them in itself), the canary's numbers (read by the
# workflows from the checkout), and the tools run by hand
FREE_DIRS = ('rt/', 'vhf/')
FREE_FILES = ('kanari.json', 'status.sh', 'flytt.sh', 'rt-roll-test.sh', 'dblast.sql')   # (dblast.sql: a read-only query run by hand)
LOOSE_GJOR = 'en fil under tools/server/ som tools/release/oppsett.py ikke kjenner: legg den i en av listene der (en PR), eller si «slipp nå» når den er på plass'
FP = re.compile(r'^[0-9a-f]{32}$')


def git(*a, ok=True, raw=False):
    r = subprocess.run(['git'] + list(a), cwd=ROOT, capture_output=True)
    if ok and r.returncode: sys.exit('git %s: %s' % (' '.join(a), r.stderr.decode('utf-8', 'replace').strip()))
    out = r.stdout if r.returncode == 0 else b''
    return out if raw else out.decode('utf-8', 'replace')


def norm(b):
    """A file's content as it is hashed: whatever newlines it ends with are one (the server holds the files in shell variables, which
    drop them)."""
    return b.rstrip(b'\n') + b'\n'


def digest(files):
    """The fingerprint of {path under tools/server/: content in bytes}: a hash over one line «path sha256» per file, sorted."""
    lines = ''.join('%s %s\n' % (p, hashlib.sha256(norm(files[p])).hexdigest()) for p in sorted(files))
    return hashlib.sha256(lines.encode()).hexdigest()[:32]


def content(ref, name):
    """{path: bytes} of the setup's files at the commit (the working tree when ref is None); a file that is not there is left out."""
    out = {}
    for p in SETS[name]['files']:
        if ref is None:
            f = os.path.join(ROOT, SRV + p)
            if os.path.isfile(f): out[p] = open(f, 'rb').read()
        elif subprocess.run(['git', 'cat-file', '-e', '%s:%s%s' % (ref, SRV, p)], cwd=ROOT, capture_output=True).returncode == 0:
            out[p] = git('show', '%s:%s%s' % (ref, SRV, p), raw=True)
    return out


def fingerprints(ref):
    """{setup: fingerprint} at the commit (the working tree when ref is None)."""
    return {n: digest(content(ref, n)) for n in SETS}


def kind(path):
    """Which setup a file under tools/server/ belongs to: its name, '' when it needs none (FREE), None when nothing here knows it."""
    p = path[len(SRV):]
    for n in SETS:
        if p in SETS[n]['files']: return n
    if p.startswith(FREE_DIRS) or p in FREE_FILES: return ''
    return None


def release(base, head):
    """What a release does to the setups: {'changed': {setup: (fingerprint at base, at head, [its files the release touches])},
    'loose': [files under tools/server/ the release touches that are in no list here]}."""
    touched = [f for f in git('diff', '--name-only', '--no-renames', '-z', base, head, '--', SRV).split('\0') if f]
    fb, fh = fingerprints(base), fingerprints(head)
    return {'changed': {n: (fb[n], fh[n], [f for f in touched if kind(f) == n]) for n in SETS if fb[n] != fh[n]},
            'loose': sorted(f for f in touched if kind(f) is None)}


def _json(ref, path, want):
    try:
        d = json.loads(git('show', '%s:%s' % (ref, path), ok=False) or 'null')
        return d if isinstance(d, want) else want()
    except Exception:
        return want()


def record(ref):
    """The file of what has been run, as it stands in the commit (the one being released); {} when it is not there or cannot be read."""
    return _json(ref, RECORD, dict)


def after(ref):
    """The changes that say their setup may be run after the release, as the file stands in the commit; [] when it cannot be read."""
    return [e for e in _json(ref, AFTER, list) if isinstance(e, dict)]


def shown(name, get=None):
    """The fingerprint the server shows for the setup (the one its setup script last installed), or None: no address for it, no
    answer, not JSON, or not a fingerprint. `get(url)` gives the answer's text (the net when not given)."""
    url = SETS[name]['url']
    if not url: return None
    try:
        if get: txt = get(url)
        else:
            with urllib.request.urlopen(urllib.request.Request(url + '?t=%d' % int(time.time()), headers={'User-Agent': 'oppsett.py', 'Cache-Control': 'no-cache'}), timeout=15) as r:
                txt = r.read(4096).decode('utf-8')
        d = json.loads(txt)
        fp = d.get('avtrykk') if isinstance(d, dict) else None
        return fp if isinstance(fp, str) and FP.match(fp) else None
    except Exception:
        return None


def later(name, have, want, afters):
    """The reasons that let the server lag from fingerprint `have` to `want` (the entries of oppsett-etter.json for the setup, followed
    step by step), or None when they do not reach."""
    seen = {have}; todo = [(have, [])]
    while todo:
        at, why = todo.pop(0)
        if at == want: return why
        for e in afters:
            if e.get('navn') == name and e.get('fra') == at and FP.match(str(e.get('til') or '')) and str(e.get('grunn') or '').strip() and e['til'] not in seen:
                seen.add(e['til']); todo.append((e['til'], why + [str(e['grunn']).strip()]))
    return None


def judge(rel, rec, show=None, afters=()):
    """What the gate says of each setup the release changes (release()), in the order of the names, then one entry for the files no
    list knows: [{'navn', 'filer', 'avtrykk', 'venter', 'naar' ('kjørt', 'etter' or 'før'), 'hvorfor', 'gjor'}]. `rec` is record() at
    the head, `show(name)` the server's own answer (None when it is not asked or does not answer), `afters` after() at the head.

    A setup does not wait when the server shows the head's fingerprint; when the server does not answer and the file holds it; or when
    the changes from what the server is known to have (its answer, else the file) all say «after». When the server answers, the file
    is not asked: what the server says it has, is what it has."""
    out = []
    for n in sorted(rel['changed']):
        was, now, files = rel['changed'][n]
        e = {'navn': n, 'filer': files, 'avtrykk': now, 'venter': False, 'naar': 'kjørt', 'hvorfor': '', 'gjor': SETS[n]['gjor']}
        r = rec.get(n) if isinstance(rec.get(n), dict) else {}
        rh = r.get('hash') if isinstance(r.get('hash'), str) and FP.match(r.get('hash')) else None
        sh = show(n) if show and SETS[n]['url'] else None   # (the gate's server shows nothing: never asked)
        have = sh or rh
        if sh and sh == now: e['hvorfor'] = 'serveren viser avtrykket'
        elif not sh and rh == now: e['hvorfor'] = 'ført som kjørt (%s, %s)' % (r.get('commit', '?'), r.get('ute', '?'))
        else:
            why = later(n, have, now, afters) if have else None
            if why: e.update(naar='etter', hvorfor='; '.join(why))
            else: e.update(venter=True, naar='før', hvorfor='serveren viser et annet avtrykk (%s)' % sh if sh else 'ført med et annet avtrykk (%s), og serveren svarer ikke' % r.get('commit', '?') if rh
                           else 'serveren svarer ikke, og det er ikke ført' if SETS[n]['url'] else 'ikke ført som kjørt')
        out.append(e)
    if rel['loose']: out.append({'navn': 'utenfor', 'filer': list(rel['loose']), 'avtrykk': None, 'venter': True, 'naar': 'før', 'hvorfor': 'ingen liste kjenner filene', 'gjor': LOOSE_GJOR})
    return out


def behind(head, rel, show):
    """The setups the release does not change, but where the server answers with another fingerprint than the head's: one that was let
    go «after» in an earlier release and never run, or a server set up from another commit. Said in the release PR; never a stop
    (the gate stops only for what the release changes)."""
    fh = fingerprints(head); out = []
    for n in sorted(SETS):
        sh = show(n) if show and SETS[n]['url'] and n not in rel['changed'] else None
        if sh and sh != fh[n]:
            out.append({'navn': n, 'filer': [], 'avtrykk': fh[n], 'venter': False, 'naar': 'gjenstår', 'hvorfor': 'serveren viser et annet avtrykk (%s) enn commiten som slippes' % sh, 'gjor': SETS[n]['gjor']})
    return out


def _load(path, want):
    if not os.path.exists(path): return want()
    try: d = json.load(open(path, encoding='utf-8'))
    except Exception as e: sys.exit('%s kan ikke leses (%s): rett fila før noe føres.' % (path, e))
    if not isinstance(d, want): sys.exit('%s har feil form: rett fila før noe føres.' % path)
    return d


def _save(path, d):
    with open(path, 'w', encoding='utf-8') as f: f.write(json.dumps(d, indent=2, sort_keys=True, ensure_ascii=False) + '\n')


def _now(): return datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%MZ')


def write(name, ref='HEAD', path=None, tid=None):
    """Write the setup into the file as run on the server, with the fingerprint at the commit. Returns the entry. For Jonas or a session
    with him, after the setup script has been run as root from that commit; never a routine."""
    if name not in SETS: sys.exit('Ukjent oppsett: %s (%s).' % (name, ', '.join(sorted(SETS))))
    path = path or os.path.join(ROOT, RECORD); d = _load(path, dict)
    d[name] = {'hash': fingerprints(ref)[name], 'commit': git('rev-parse', '--short=8', ref).strip(), 'ute': tid or _now()}
    _save(path, d); return d[name]


def write_after(name, grunn, fra='HEAD', path=None, til=None):
    """Write that the setup may be run after the release, for the change from the fingerprint at `fra` to the working tree's (`til`
    when given). Returns the entry, None when the two are the same."""
    if name not in SETS: sys.exit('Ukjent oppsett: %s (%s).' % (name, ', '.join(sorted(SETS))))
    if not (grunn or '').strip(): sys.exit('«Etter» trenger en grunn (--grunn): hvorfor slippet ikke trenger det nye oppsettet.')
    a, b = fingerprints(fra)[name], til or fingerprints(None)[name]
    if a == b: return None
    path = path or os.path.join(ROOT, AFTER); d = _load(path, list)
    e = {'navn': name, 'fra': a, 'til': b, 'grunn': grunn.strip(), 'skrevet': _now()[:10]}
    d = [x for x in d if not (isinstance(x, dict) and x.get('navn') == name and x.get('fra') == a and x.get('til') == b)] + [e]
    _save(path, d); return e


def shell_fingerprint(files):
    """The fingerprint as tools/server/setup.sh reckons it: its own lines (between the two «avtrykk» marks) run in bash over the files
    ({path: a file on the disk}). For the selftest."""
    src = open(os.path.join(ROOT, SRV, 'setup.sh'), encoding='utf-8').read()
    m = re.search(r'^# >>> avtrykk\n(.*?)^# <<< avtrykk$', src, re.S | re.M)
    if not m: return None
    sh = 'set -euo pipefail\n' + m.group(1) + ''.join('fp %s "$(cat %s)"\n' % (p, files[p]) for p in sorted(files, reverse=True)) + 'fp_sum\n'   # (backwards: the script sorts)
    r = subprocess.run(['bash', '-c', sh], capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else 'bash: ' + r.stderr.strip()[:200]


def shell_sky(cfg):
    """(url, key) as tools/server/vakt/setup.sh reads them from a cloud.json: its own lines, from «CFG=» to the topic, run in bash
    over the file `cfg`. For the selftest: on 13.12.2026 a greedy sed read the "test" block of the one-line file, and the watch, the
    emergency brake and the canary on the game's server all asked the test project."""
    src = open(os.path.join(ROOT, SRV, 'vakt', 'setup.sh'), encoding='utf-8').read()
    m = re.search(r'^CFG=\$\(get src/data/cloud\.json\)\n(.*?)^# the topic', src, re.S | re.M)
    if not m: return None
    sh = 'set -euo pipefail\nCFG=$(cat %s)\n%sprintf \'%%s\\n%%s\\n\' "$SUPA_URL" "$SUPA_KEY"\n' % (cfg, m.group(1))
    r = subprocess.run(['bash', '-c', sh], capture_output=True, text=True)
    return tuple(r.stdout.strip().split('\n')[-2:]) if r.returncode == 0 else ('bash: ' + r.stderr.strip()[:200], '')


def selftest():
    global ROOT
    bad = 0
    def chk(c, what, got=''):
        nonlocal bad; bad += 0 if c else 1; print(('OK   ' if c else 'FEIL ') + what, got)
    A, B, C, D = 'a' * 32, 'b' * 32, 'c' * 32, 'd' * 32
    # the watch's setup reads the players' database from the game's own cloud.json, never the "test" block's (13.12.2026)
    cj = os.path.join(ROOT, 'src', 'data', 'cloud.json'); cd = json.load(open(cj, encoding='utf-8')); sk = shell_sky(cj)
    chk(sk == (cd['supabaseUrl'], cd['supabaseAnon']) and sk[0] != (cd.get('test') or {}).get('supabaseUrl'),
        'vakt/setup.sh: the watch, the brake and the canary ask the database of cloud.json\'s top level, not the test block\'s', (sk or ('',))[0])
    import shutil, tempfile
    dt = tempfile.mkdtemp(prefix='oppsett-sky-'); ct = os.path.join(dt, 'c.json')
    open(ct, 'w').write(json.dumps({'supabaseUrl': '', 'supabaseAnon': 'k', 'test': {'supabaseUrl': 'https://t.example', 'supabaseAnon': 'tk'}}))
    chk((shell_sky(ct) or ('',))[0].startswith('bash: '), 'vakt/setup.sh: a cloud.json with no address of its own stops the setup, the test block is never the reserve', (shell_sky(ct) or ('',))[0][:60])
    open(ct, 'w').write(json.dumps({'supabaseUrl': 'https://t.example', 'supabaseAnon': 'k', 'test': {'supabaseUrl': 'https://t.example', 'supabaseAnon': 'tk'}}))
    chk((shell_sky(ct) or ('',))[0].startswith('bash: '), 'vakt/setup.sh: the test project\'s address as the game\'s own stops the setup', (shell_sky(ct) or ('',))[0][:60])
    shutil.rmtree(dt, ignore_errors=True)
    # the fingerprint: over paths and contents, the order of the files apart, the newlines at the end apart
    f1 = {'setup.sh': b'echo 1\n', 'Caddyfile': b'x {\n}\n'}
    chk(FP.match(digest(f1)) and digest(f1) == digest(dict(reversed(list(f1.items())))), 'digest: 32 hex digits, the same whatever order the files come in', digest(f1))
    chk(digest(f1) != digest({**f1, 'setup.sh': b'echo 2\n'}) and digest(f1) != digest({'setup.sh': f1['setup.sh'], 'Caddyfil': f1['Caddyfile']}) and digest(f1) != digest({'setup.sh': f1['setup.sh']}),
        'digest: another content, another name, or a file less: another fingerprint', '')
    chk(digest(f1) == digest({**f1, 'setup.sh': b'echo 1'}) == digest({**f1, 'setup.sh': b'echo 1\n\n\n'}) and digest(f1) != digest({**f1, 'setup.sh': b'echo 1 \n'}), 'digest: the newlines a file ends with do not count, a space does', '')
    # every file under tools/server/ is in one list, and in one only
    here = [f for f in git('ls-files', '-z', '--', SRV).split('\0') if f]
    unk = [f for f in here if kind(f) is None]
    chk(here and not unk, 'kind: every file under tools/server/ in the repository is a setup\'s or needs none', unk)
    allf = [p for n in SETS for p in SETS[n]['files']]
    chk(len(allf) == len(set(allf)) and not [p for p in allf if p.startswith(FREE_DIRS) or p in FREE_FILES], 'kind: no file is in two lists', '')
    chk(not [p for p in allf if not os.path.isfile(os.path.join(ROOT, SRV + p))], 'kind: every file in a setup\'s list is there', [p for p in allf if not os.path.isfile(os.path.join(ROOT, SRV + p))])
    chk(kind(SRV + 'rt/server.mjs') == '' and kind(SRV + 'vhf/package.json') == '' and kind(SRV + 'kanari.json') == '' and kind(SRV + 'setup.sh') == 'spill' and kind(SRV + 'gate/gate.py') == 'port'
        and kind(SRV + 'ny.sh') is None and kind(SRV + 'gate/ny.py') is None and kind(SRV + 'vakt/setup.sh.bak') is None, 'kind: the relays and the numbers need none, a new file is unknown', '')
    # the server's script reckons the same fingerprint: its own lines, run over the same files; and it reckons over the same files
    src = open(os.path.join(ROOT, SRV, 'setup.sh'), encoding='utf-8').read()
    calls = sorted(re.findall(r'^\s*fp ([A-Za-z0-9_./-]+) ', src, re.M))
    chk(calls == sorted(SETS['spill']['files']), 'setup.sh: it reckons its fingerprint over the files of «spill», each once', calls)
    took = {'setup.sh': '"$(cat "$HERE")"', 'rt-roll.sh': '"$(cat /usr/local/sbin/dsb-rt-roll)"', 'Caddyfile': '"$CF"', 'vakt/setup.sh': '"$VS"', 'vakt/vakt.sh': '"$(cat /opt/dsb-vakt/vakt.sh)"',
            'utgave.py': '"$(cat "$UDIR/utgave.py")"', 'vakt/brems.py': '"$(cat "$UDIR/brems.py")"'}
    wrong = [p for p in took if ('\nfp %s %s\n' % (p, took[p])) not in src]
    chk(not wrong and 'rm -f "$OPPDIR/oppsett.json"' in src[:src.index('# ---------- look first')], 'setup.sh: each file is reckoned from its own source or installed copy, and what an earlier run showed is taken away first', wrong)
    # the Caddyfile is reckoned as it stands in the repository: nothing between its reading and its «fp» may change CF (steg 233: the
    # domain of The Cold Blue put into CF itself made the server's fingerprint one the gate could never match)
    i0 = src.find('CF=$(cat'); i1 = src.find('\nfp Caddyfile "$CF"')
    seg = src[i0:i1].split('\n', 1)[1] if 0 <= i0 < i1 else 'CF=?'
    chk(not re.search(r'^\s*CF=', seg, re.M), 'setup.sh: CF stays the Caddyfile as it is in the repository until its fingerprint (the domains go into a copy)', re.findall(r'^\s*CF=.*$', seg, re.M))
    sf = shell_fingerprint({p: os.path.join(ROOT, SRV + p) for p in SETS['spill']['files']})
    chk(sf == fingerprints(None)['spill'], 'setup.sh: its own lines give the fingerprint this file gives for the working tree', (sf, fingerprints(None)['spill']))
    import shutil, tempfile
    d0 = tempfile.mkdtemp(prefix='oppsett-sh-')
    try:
        odd = {'a.sh': b'echo "\xc3\xa5 $HOME \\n" `x`\n\n\n', 'b/c': b'no newline at the end', 'tom': b''}
        for p, b in odd.items():
            os.makedirs(os.path.dirname(os.path.join(d0, p)), exist_ok=True); open(os.path.join(d0, p), 'wb').write(b)
        sf = shell_fingerprint({p: os.path.join(d0, p) for p in odd})
        chk(sf == digest(odd), 'setup.sh: the same for a file with other letters, quotes and backslashes, one with no newline at the end and an empty one', (sf, digest(odd)))
    finally: shutil.rmtree(d0, ignore_errors=True)
    chk(re.search(r'"avtrykk":"%s","tid":"%s"', src) and 'oppsett.json' in src, 'setup.sh: the file it writes holds the fingerprint and the time, and nothing else', '')
    # the file is shown from root's own folder, the same one setup.sh writes to, and before the canary's root (after it, a browser in a
    # canary got a 404: tried with Caddy 11.12.2026)
    cf = open(os.path.join(ROOT, SRV, 'Caddyfile'), encoding='utf-8').read(); site = cf[cf.index('\n@DOMAIN@ {'):]; site = site[:site.index('\n}')]
    m = re.search(r'^OPPDIR=(\S+)$', src, re.M); line = 'root /oppsett.json %s\n' % (m.group(1) if m else '?')
    chk(m and line in site and site.index(line) < site.index('import kanari ') and '"$OPPDIR/oppsett.json"' in src and SETS['spill']['url'].endswith('/oppsett.json') and re.search(r'@fresh path .* /oppsett\.json', cf),
        'Caddyfile: /oppsett.json is served from the folder setup.sh writes to, before the canary\'s root, never cached', line.strip())
    # what the server shows
    chk(shown('spill', lambda u: '{"avtrykk":"%s","tid":"2026-12-11T20:00Z"}' % A) == A, 'shown: the fingerprint in the server\'s answer', '')
    chk(shown('spill', lambda u: '<html>404</html>') is None and shown('spill', lambda u: '{"avtrykk":"kort"}') is None and shown('spill', lambda u: '["%s"]' % A) is None
        and shown('spill', lambda u: json.dumps({'avtrykk': None})) is None and shown('spill', lambda u: 1 / 0) is None, 'shown: a page, a fingerprint that is not one, a list, null, an error: nothing', '')
    chk(shown('port', lambda u: '{"avtrykk":"%s"}' % A) is None, 'shown: the gate\'s server has no address and is not asked', '')
    # what waits
    rel = {'changed': {'spill': (A, B, [SRV + 'Caddyfile'])}, 'loose': []}
    w = lambda *a, **k: [(e['navn'], e['venter'], e['naar']) for e in judge(*a, **k)]
    chk(w({'changed': {}, 'loose': []}, {}) == [], 'judge: a release that changes no setup has nothing to say', '')
    chk(w(rel, {}) == [('spill', True, 'før')], 'judge: changed, not written down, the server not asked: waits', judge(rel, {})[0]['hvorfor'])
    chk(w(rel, {}, lambda n: None) == [('spill', True, 'før')], 'judge: changed, not written down, the server does not answer: waits', judge(rel, {}, lambda n: None)[0]['hvorfor'])
    chk(w(rel, {}, lambda n: B) == [('spill', False, 'kjørt')], 'judge: the server shows the head\'s fingerprint: does not wait, with nothing written down', '')
    chk(w(rel, {'spill': {'hash': B}}, lambda n: None) == [('spill', False, 'kjørt')] and w(rel, {'spill': {'hash': B}}) == [('spill', False, 'kjørt')], 'judge: the server does not answer, the file holds the head\'s fingerprint: does not wait', '')
    chk(w(rel, {'spill': {'hash': A}}, lambda n: None) == [('spill', True, 'før')] and w(rel, {'spill': B}) == [('spill', True, 'før')] and w(rel, {'spill': {'hash': None}}) == [('spill', True, 'før')],
        'judge: written down with an older fingerprint, or an entry that is not one: waits', '')
    chk(w(rel, {'spill': {'hash': B}}, lambda n: A) == [('spill', True, 'før')] and 'annet avtrykk' in judge(rel, {'spill': {'hash': B}}, lambda n: A)[0]['hvorfor'],
        'judge: the server answers with another fingerprint: waits, whatever the file says', judge(rel, {'spill': {'hash': B}}, lambda n: A)[0]['hvorfor'])
    chk(w(rel, {}, lambda n: C) == [('spill', True, 'før')], 'judge: the server shows something else: waits', '')
    # before or after
    ab = [{'navn': 'spill', 'fra': A, 'til': B, 'grunn': 'bryteren er av'}]
    chk(w(rel, {}, lambda n: A, ab) == [('spill', False, 'etter')] and judge(rel, {}, lambda n: A, ab)[0]['hvorfor'] == 'bryteren er av', 'judge: the change says «after» from what the server shows: does not wait, and says why', '')
    chk(w(rel, {'spill': {'hash': A}}, None, ab) == [('spill', False, 'etter')], 'judge: the same from what the file holds, when the server does not answer', '')
    chk(w(rel, {}, None, ab) == [('spill', True, 'før')], 'judge: «after», but nothing says what the server has: waits', '')
    chk(w(rel, {}, lambda n: C, ab) == [('spill', True, 'før')], 'judge: «after» from A, but the server has C (a change before it was never run): waits', '')
    chk(w({'changed': {'spill': (A, D, [])}, 'loose': []}, {}, lambda n: A, ab) == [('spill', True, 'før')], 'judge: «after» to B, but the head is D (changed again): waits', '')
    chk(w({'changed': {'spill': (A, D, [])}, 'loose': []}, {}, lambda n: A, ab + [{'navn': 'spill', 'fra': B, 'til': D, 'grunn': 'bare en kommentar'}]) == [('spill', False, 'etter')],
        'judge: two changes that both say «after», one after the other: does not wait', '')
    chk(w(rel, {}, lambda n: A, [{'navn': 'port', 'fra': A, 'til': B, 'grunn': 'x'}]) == [('spill', True, 'før')] and w(rel, {}, lambda n: A, [{'navn': 'spill', 'fra': A, 'til': B, 'grunn': ' '}]) == [('spill', True, 'før')]
        and w(rel, {}, lambda n: A, [{'navn': 'spill', 'fra': A, 'til': B}]) == [('spill', True, 'før')], 'judge: «after» for another setup, or with no reason: waits («before» is the standard)', '')
    # the gate's server, and files no list knows
    relp = {'changed': {'port': (A, B, [SRV + 'gate/gate.py'])}, 'loose': [SRV + 'ny.sh']}
    chk(w(relp, {}, lambda n: B) == [('port', True, 'før'), ('utenfor', True, 'før')] and judge(relp, {})[1]['filer'] == [SRV + 'ny.sh'], 'judge: the gate\'s setup is never shown by a server, and a file no list knows waits', '')
    chk(w(relp, {'port': {'hash': B}}, lambda n: None) == [('port', False, 'kjørt'), ('utenfor', True, 'før')], 'judge: the gate\'s setup written down does not wait; the unknown file still does', '')
    chk(all(e['gjor'] for e in judge(relp, {})) and 'setup.sh' in SETS['spill']['gjor'] and 'oppsett.py ute port' in SETS['port']['gjor'], 'judge: every entry that waits says what Jonas does', '')
    # release() and the two files, in a repository of its own
    keep = ROOT; d = tempfile.mkdtemp(prefix='oppsett-selftest-')
    try:
        ROOT = d
        def put(path, text):
            f = os.path.join(d, path); os.makedirs(os.path.dirname(f), exist_ok=True); open(f, 'w', encoding='utf-8').write(text)
        def commit(msg):
            git('add', '-A'); git('-c', 'user.name=t', '-c', 'user.email=t@t', 'commit', '-q', '-m', msg); return git('rev-parse', 'HEAD').strip()
        git('init', '-q')
        for p in allf: put(SRV + p, '1\n')
        put(SRV + 'rt/server.mjs', '1'); put(SRV + 'vhf/server.mjs', '1'); put(SRV + 'kanari.json', '{}')
        c0 = commit('0')
        put(SRV + 'rt/server.mjs', '2'); put(SRV + 'vhf/server.mjs', '2'); put(SRV + 'kanari.json', '{"a":1}'); c1 = commit('1'); r = release(c0, c1)
        chk(r == {'changed': {}, 'loose': []}, 'release: the relays and the canary\'s numbers change no setup', r)
        put(SRV + 'Caddyfile', '2\n'); put(SRV + 'vakt/brems.py', '2\n'); c2 = commit('2'); r = release(c1, c2)
        chk(sorted(r['changed']) == ['spill'] and r['changed']['spill'][2] == [SRV + 'Caddyfile', SRV + 'vakt/brems.py'] and not r['loose'], 'release: two of the game server\'s files change that setup only, and are named', r)
        put(SRV + 'gate/migrer.py', '2\n'); put(SRV + 'ny/fil.sh', '1\n'); c3 = commit('3'); r = release(c2, c3)
        chk(sorted(r['changed']) == ['port'] and r['loose'] == [SRV + 'ny/fil.sh'], 'release: the gate\'s file changes the gate\'s setup, and a new file no list knows is outside', r)
        put(SRV + 'Caddyfile', '1\n'); put(SRV + 'vakt/brems.py', '1\n'); c4 = commit('4')
        chk('spill' not in release(c1, c4)['changed'] and fingerprints(c4)['spill'] == fingerprints(c0)['spill'], 'release: a setup changed and changed back is not changed', '')
        os.remove(os.path.join(d, SRV + 'vakt/vakt.sh')); c5 = commit('5')
        chk('spill' in release(c4, c5)['changed'], 'release: a file of the setup removed changes it', '')
        # written down at a commit, read from the commit asked for
        os.makedirs(os.path.join(d, 'tools/release')); e = write('spill', c2, path=os.path.join(d, RECORD)); c6 = commit('6')
        chk(e['hash'] == fingerprints(c2)['spill'] and record(c6)['spill']['hash'] == e['hash'] and record(c5) == {} and e['commit'] and e['ute'], 'ute: the entry holds the fingerprint at the commit, and is read from the commit asked for', e)
        chk(w(release(c1, c2), record(c6)) == [('spill', False, 'kjørt')] and w(release(c1, c2), record(c5)) == [('spill', True, 'før')], 'ute: what is written down does not wait; from the commit before it was written, it does', '')
        put(RECORD, '{ikke json'); put(AFTER, '{"ikke": "en liste"}'); c7 = commit('7')
        chk(record(c7) == {} and after(c7) == [], 'record, after: a file that cannot be read, or has another form, says nothing', '')
        # «after»: from HEAD's fingerprint to the working tree's
        os.remove(os.path.join(d, AFTER)); put(SRV + 'Caddyfile', '3\n')
        ea = write_after('spill', 'bryteren er av', path=os.path.join(d, AFTER)); h7 = fingerprints(c7)['spill']; c8 = commit('8')
        chk(ea and ea['fra'] == h7 and ea['til'] == fingerprints(c8)['spill'] and after(c8) == [ea], 'etter: the entry goes from the fingerprint at HEAD to the working tree\'s, and is read from the commit', ea)
        chk(w(release(c7, c8), {}, lambda n: h7, after(c8)) == [('spill', False, 'etter')] and w(release(c7, c8), {}, lambda n: h7, after(c7)) == [('spill', True, 'før')], 'etter: with it the release does not wait; without it, it does', '')
        chk(write_after('spill', 'x', path=os.path.join(d, AFTER)) is None, 'etter: no change in the setup: nothing is written', '')
        none = {'changed': {}, 'loose': []}; h8 = fingerprints(c8)['spill']
        bh = behind(c8, none, lambda n: h7)
        chk([(e['navn'], e['venter'], e['naar']) for e in bh] == [('spill', False, 'gjenstår')] and behind(c8, none, lambda n: h8) == [] and behind(c8, none, lambda n: None) == [] and behind(c8, none, None) == []
            and behind(c8, {'changed': {'spill': (h7, h8, [])}, 'loose': []}, lambda n: h7) == [], 'behind: an unchanged setup the server shows another fingerprint for is said (never a stop); one that matches, no answer, or one the release changes is not', bh)
    finally:
        ROOT = keep; shutil.rmtree(d, ignore_errors=True)
    # the repository's own history (when the commits are in the clone)
    has = lambda r: bool(git('rev-parse', '--verify', '-q', r + '^{commit}', ok=False).strip())
    if has('0d78a93') and has('259bcf1') and has('dd898ff'):
        chk(release('0d78a93^', '0d78a93') == {'changed': {}, 'loose': []}, 'history: 0d78a93 (steg 226) changed kanari.json only: no setup', release('0d78a93^', '0d78a93'))
        chk(release('dd898ff^', 'dd898ff') == {'changed': {}, 'loose': []}, 'history: dd898ff changed the VHF relay only: no setup', '')
        r = release('259bcf1^', '259bcf1')
        chk(sorted(r['changed']) == ['spill'] and r['changed']['spill'][2] == [SRV + 'Caddyfile'] and not r['loose'], 'history: 259bcf1 changed the Caddyfile: the game server\'s setup', r)
    else: print('--   history: the commits are not in this clone, not checked')
    print('%s oppsett.py --selftest' % ('OK  ' if not bad else 'FEIL')); return 1 if bad else 0


def main():
    ap = argparse.ArgumentParser(description='Serveroppsettet i et slipp, og om det er kjørt på serveren')
    ap.add_argument('cmd', nargs='?', default=''); ap.add_argument('navn', nargs='?', default='')
    ap.add_argument('--commit', default='HEAD', help='commiten setup-skriptet ble kjørt fra (HEAD)')
    ap.add_argument('--tid', default=None, help='når det ble kjørt (UTC, f.eks. 2026-12-11T20:00Z); nå når den ikke er gitt')
    ap.add_argument('--grunn', default='', help='med etter: hvorfor slippet ikke trenger det nye oppsettet')
    ap.add_argument('--fra', default='HEAD', help='med etter: commiten før endringen (HEAD)')
    ap.add_argument('--offline', action='store_true', help='spør ikke serveren')
    ap.add_argument('--selftest', action='store_true')
    a = ap.parse_args()
    if a.selftest: return selftest()
    if a.cmd == 'ute':
        if not a.navn: sys.exit('Bruk: oppsett.py ute <%s> [--commit REF] [--tid UTC]' % '|'.join(sorted(SETS)))
        e = write(a.navn, a.commit, tid=a.tid)
        print('Ført som kjørt: %s, avtrykk %s ved %s. Bare etter at setup-skriptet er kjørt som root på serveren fra den commiten, og bare av Jonas eller en økt med ham; aldri av en rutine.' % (a.navn, e['hash'], e['commit']))
        print('Commit %s; fila leses fra commiten som slippes.' % RECORD)
        return 0
    if a.cmd == 'etter':
        if not a.navn: sys.exit('Bruk: oppsett.py etter <%s> --grunn "…" [--fra REF]' % '|'.join(sorted(SETS)))
        e = write_after(a.navn, a.grunn, a.fra)
        if not e: print('Oppsettet %s er det samme i arbeidstreet som ved %s: ingenting å føre.' % (a.navn, a.fra)); return 0
        print('Ført: oppsettet %s kan kjøres etter slippet, fra avtrykk %s til %s (%s).' % (a.navn, e['fra'], e['til'], e['grunn']))
        print('Commit %s sammen med endringen. Endres oppsettet igjen, gjelder det ikke lenger (kjør da kommandoen på nytt med --fra).' % AFTER)
        return 0
    if a.cmd: sys.exit('Ukjent kommando: %s' % a.cmd)
    fp, rec = fingerprints('HEAD'), record('HEAD')
    for n in sorted(SETS):
        r = rec.get(n) if isinstance(rec.get(n), dict) else None
        st = 'ikke ført' if not r else 'ført som kjørt (%s, %s)' % (r.get('commit', '?'), r.get('ute', '?')) if r.get('hash') == fp[n] else 'ENDRET etter at det ble ført som kjørt (%s)' % r.get('commit', '?')
        if SETS[n]['url'] and not a.offline:
            sh = shown(n); st += '; serveren ' + ('svarer ikke' if not sh else 'viser avtrykket' if sh == fp[n] else 'viser et annet avtrykk (%s)' % sh)
        print('%-6s %s  %s' % (n, fp[n], st))
    return 0


if __name__ == '__main__':
    sys.exit(main())
