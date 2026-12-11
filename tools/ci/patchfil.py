#!/usr/bin/env python3
"""A patch note in a file of its own, read without running anything (steg 238, 11.12.2026).

src/js/ui/phone/patch/<id>.json is one new entry of PATCH (src/js/ui/phone/07-patch.js); build.mjs lays the files in at the top of
the list (tools/ci/patchfil.mjs, which has the same rules for the build). This file is the gate's and the tools' reading of them:

    les(navn, tekst)        the entry of one file, or why it is not one
    fra_js(linjer)          an entry written the old way, as lines of 07-patch.js, as the same five fields (or None)
    som_fil(e)              the entry as a note file's text
    python3 tools/ci/patchfil.py --selftest      the rules, and that the build's reading (node) answers the same

A note file is text and cannot carry code: exactly the five fields, strings only, no «<» or «>» (the notes are laid into the page
as HTML), no control characters, limited lengths, the id the file's own name.
"""
import json, os, re, subprocess, sys

DIR = 'src/js/ui/phone/patch/'
LISTE = 'src/js/ui/phone/07-patch.js'
MAKS = {'fil': 16000, 'tittel': 120, 'linje': 1200, 'linjer': 20, 'id': 60}
ID = re.compile(r'^[a-z0-9][a-z0-9-]*$')
# (the date, and the time the note was written when the writer gives it: only for the order within a day. ASCII digits, as the build)
DATO = re.compile(r'^([0-9]{2})\.([0-9]{2})\.([0-9]{4})(?: ([0-9]{2}):([0-9]{2}))?$')
# (the same as FORBUDT in patchfil.mjs: no HTML, no control or unseen characters, nothing unreadable, and none of the build's own marks)
# (11.12.2026, the check of PR #571: the newer direction marks U+2066–2069 and U+061C, and the characters that show nothing; and a
# text has at least one Latin letter or digit, SYNLIG, so a title cannot be one character nobody can see. A fixed list of
# characters, not the Unicode classes: the build's reader and this one then answer the same whatever version each machine has)
FORBUDT = re.compile('[<>\x00-\x1f\x7f-\x9f\xad\u034f\u061c\u115f\u1160\u17b4\u17b5\u180b-\u180f\u200b-\u200f\u2028-\u202e\u2060-\u206f\u2800\u3164\ufeff\uffa0\ufff9-\ufffd\ud800-\udfff]|@@|@(?:include|text|patch)\\(')
SYNLIG = re.compile('[0-9A-Za-z\xc0-\xd6\xd8-\xf6\xf8-\u024f]')


def _u16(s):
    """The length as the build counts it (JavaScript's: UTF-16 units)."""
    return len(s.encode('utf-16-le', 'surrogatepass')) // 2


def _dato_ok(d):
    m = DATO.fullmatch(d) if isinstance(d, str) else None
    return bool(m and 1 <= int(m.group(1)) <= 31 and 1 <= int(m.group(2)) <= 12 and 2024 <= int(m.group(3)) <= 2100
                and (m.group(4) is None or (int(m.group(4)) <= 23 and int(m.group(5)) <= 59)))
FIL = re.compile(r'^' + re.escape(DIR) + r'[^/]+\.json$')


def er_notat(path):
    """Whether path is a note file's place (any .json right in the folder; les says whether it is a note)."""
    return bool(FIL.match(path or ''))


def _tekst(s, n):
    return isinstance(s, str) and bool(s.strip()) and _u16(s) <= n and not FORBUDT.search(s) and bool(SYNLIG.search(s))


def les(navn, tekst):
    """(entry, why not) of a note file: its name (without the folder) and its text. entry is [id, date, no, en, [[no, en], …]]."""
    stamme = navn[:-5] if navn.endswith('.json') else ''
    if not ID.fullmatch(stamme) or len(stamme) > MAKS['id']: return None, 'navnet er ikke <id>.json med små bokstaver, tall og bindestrek'
    if not isinstance(tekst, str) or _u16(tekst) > MAKS['fil']: return None, 'fila er større enn %d tegn' % MAKS['fil']
    try: e = json.loads(tekst)
    except (ValueError, RecursionError): return None, 'ikke gyldig JSON'   # (nested too deep: no note either, as the build says)
    if not isinstance(e, list) or len(e) != 5: return None, 'ikke en liste med de fem feltene [id, dato, tittel, title, linjer]'
    i, dato, no, en, linjer = e
    if i != stamme: return None, 'id-en er ikke filas navn'
    if not _dato_ok(dato): return None, 'datoen er ikke dd.mm.åååå, med eller uten klokkeslett (tt:mm) etter'
    if not _tekst(no, MAKS['tittel']) or not _tekst(en, MAKS['tittel']): return None, 'tittelen mangler på et av språkene, er for lang, eller har tegn en tekst ikke skal ha (< > eller kontrolltegn)'
    if not isinstance(linjer, list) or not linjer or len(linjer) > MAKS['linjer']: return None, 'linjene er ikke en liste med 1 til %d par' % MAKS['linjer']
    for l in linjer:
        if not isinstance(l, list) or len(l) != 2 or not _tekst(l[0], MAKS['linje']) or not _tekst(l[1], MAKS['linje']):
            return None, 'en linje er ikke et par av tekster (norsk, engelsk), er for lang, eller har tegn en tekst ikke skal ha (< > eller kontrolltegn)'
    return [i, dato, no, en, [[l[0], l[1]] for l in linjer]], ''


def som_fil(e):
    """The text of the note file of entry e: the header on one line and each line of the note on its own, as LES.md shows it."""
    d = lambda x: json.dumps(x, ensure_ascii=False)
    return '[%s, %s, %s, %s, [\n%s\n]]\n' % (d(e[0]), d(e[1]), d(e[2]), d(e[3]), ',\n'.join('  [%s, %s]' % (d(l[0]), d(l[1])) for l in e[4]))


def sorter(es):
    """The newest first: by the date and the time, and then by the id (as the build does)."""
    def k(e): m = DATO.fullmatch(e[1]); return m.group(3) + m.group(2) + m.group(1) + (m.group(4) or '00') + (m.group(5) or '00')
    return sorted(sorted(es, key=lambda e: e[0]), key=k, reverse=True)


# ---------- an entry written the old way: lines of 07-patch.js ----------
_TOK = re.compile(r"\s*(?:('(?:[^'\\\n]|\\.)*')|([\[\],]))")
_ESC = {"'": "'", '"': '"', '\\': '\\', 'n': '\n', 't': '\t'}


def _streng(t):
    out, i, s = [], 0, t[1:-1]
    while i < len(s):
        c = s[i]
        if c != '\\': out.append(c); i += 1; continue
        n = s[i + 1] if i + 1 < len(s) else ''
        if n in _ESC: out.append(_ESC[n]); i += 2
        elif n == 'u' and re.fullmatch(r'[0-9a-fA-F]{4}', s[i + 2:i + 6]): out.append(chr(int(s[i + 2:i + 6], 16))); i += 6
        else: raise ValueError('ukjent tegn etter \\')
    return ''.join(out)


def fra_js(linjer):
    """The entry that the lines of one whole entry of PATCH are (the header to the line that closes it, as tools/release/patchplukk.py
    reads them), as the five fields, or None when the lines are anything but single-quoted strings in lists: no call, no «+», no
    template. Nothing is run: the lines are read token by token."""
    t = '\n'.join(linjer).strip()
    if t.endswith(','): t = t[:-1]
    toks, pos = [], 0
    while pos < len(t):
        m = _TOK.match(t, pos)
        if not m:
            if not t[pos:].strip(): break
            return None
        toks.append(m.group(1) or m.group(2)); pos = m.end()
    def verdi(i):
        if i >= len(toks): raise ValueError('slutt')
        if toks[i] == '[':
            out, i = [], i + 1
            while True:
                if i < len(toks) and toks[i] == ']': return out, i + 1
                v, i = verdi(i); out.append(v)
                if i < len(toks) and toks[i] == ',': i += 1
                elif i >= len(toks) or toks[i] != ']': raise ValueError('mangler komma')
        if toks[i].startswith("'"): return _streng(toks[i]), i + 1
        raise ValueError('ikke en tekst')
    try:
        e, i = verdi(0)
        if i != len(toks): return None
    except ValueError: return None
    if not isinstance(e, list) or len(e) != 5 or not isinstance(e[0], str): return None
    got, why = les(e[0] + '.json', json.dumps(e, ensure_ascii=False))
    return got


def fletteprove(mate):
    """Two branches from the same commit, each with a new patch note, merged into each other both ways with real git, and the
    notes of the result as the build lays them into PATCH (tools/ci/patchfil.mjs settInn, node). mate: 'filer' (each note a file
    of its own, steg 238) or 'liste' (each a new entry at the top of 07-patch.js, as until then). Returns [(the merge went
    clean, the ids at the top of PATCH in the build's order), …], one for each way."""
    import shutil, tempfile
    here = os.path.dirname(os.path.abspath(__file__)); d = tempfile.mkdtemp(prefix='patchfil-flett-'); out = []
    try:
        g = lambda *a: subprocess.run(['git', '-c', 'user.name=t', '-c', 'user.email=t@t', '-c', 'commit.gpgsign=false', '-c', 'init.defaultBranch=main'] + list(a), cwd=d, capture_output=True, text=True)
        def skriv(f, t): os.makedirs(os.path.dirname(os.path.join(d, f)), exist_ok=True); open(os.path.join(d, f), 'w', encoding='utf-8').write(t)
        E = lambda i, dato: [i, dato, 'Tittel ' + i, 'Title ' + i, [['Linje.', 'Line.']]]
        js = lambda e: "    ['%s', '%s', '%s', '%s', [\n       ['%s', '%s']]],\n" % (e[0], e[1], e[2], e[3], e[4][0][0], e[4][0][1])
        liste = lambda *es: "  const PATCH = [\n    .../*@patch(js/ui/phone/patch)*/[],\n" + ''.join(js(e) for e in es) + "  ];\n  const patchNew = () => 0;\n"
        gammel, a, b = E('gammel-011226', '01.12.2026'), E('kart-111226', '11.12.2026'), E('rutefane-111226', '11.12.2026')
        g('init', '-q'); skriv(LISTE, liste(gammel)); skriv('kode.js', 'a\n'); g('add', '-A'); g('commit', '-q', '-m', 'utgangspunktet')
        for gren, e, kode in (('a', a, 'a.js'), ('b', b, 'b.js')):
            g('checkout', '-q', '-b', gren, 'main')
            if mate == 'filer': skriv(DIR + e[0] + '.json', som_fil(e))
            else: skriv(LISTE, liste(e, gammel))
            skriv(kode, 'x\n'); g('add', '-A'); g('commit', '-q', '-m', 'rettingen ' + gren)
        prog = ("import {settInn} from %s; import {readFileSync} from 'node:fs'; import vm from 'node:vm'; const t = settInn(readFileSync(%s, 'utf8'), %s);"
                "const a = t.indexOf('const PATCH = ['), b = t.indexOf('const patchNew', a); console.log(JSON.stringify(vm.runInNewContext(t.slice(a + 14, b).trim().replace(/;$/, '')).map(p => p[0])));"
                ) % (json.dumps('file://' + os.path.join(here, 'patchfil.mjs')), json.dumps(os.path.join(d, LISTE)), json.dumps(os.path.join(d, 'src')))
        for inn, i in (('a', 'b'), ('b', 'a')):
            g('checkout', '-q', '-f', '-B', 'flett', inn); m = g('merge', '--no-edit', '-q', i)
            if m.returncode: g('merge', '--abort'); out.append((False, [])); continue
            p = subprocess.run(['node', '--input-type=module', '-e', prog], capture_output=True, text=True, timeout=60)
            out.append((True, json.loads(p.stdout) if p.returncode == 0 else p.stderr[-200:]))
        return out
    finally: shutil.rmtree(d, ignore_errors=True)


def selftest():
    bad = []
    def eq(what, got, want):
        if got != want: bad.append(what); print('FEIL %s: %r != %r' % (what, got, want))
    ok = ['rutefane-111226', '11.12.2026', 'Rutefanen', 'The route tab', [['Norsk «linje» & mer.', "English line, the boat's."]]]
    j = lambda e: json.dumps(e, ensure_ascii=False)
    eq('en vanlig notatfil', les('rutefane-111226.json', j(ok)), (ok, ''))
    eq('fila slik som_fil skriver den, leses tilbake', les('rutefane-111226.json', som_fil(ok))[0], ok)
    eq('plassen', (er_notat(DIR + 'a-1.json'), er_notat(DIR + 'under/a-1.json'), er_notat(DIR + 'LES.md'), er_notat('src/js/ui/phone/07-patch.js')), (True, False, False, False))
    def nei(what, navn, e): eq('ikke et notat: ' + what, les(navn, e if isinstance(e, str) else j(e))[0], None)
    cases = [('navnet er ikke id-en', 'annet-111226.json', ok), ('store bokstaver i navnet', 'Rutefane.json', ['Rutefane'] + ok[1:]), ('ikke .json', 'rutefane-111226.js', ok),
             ('en sti i navnet', '../rutefane-111226.json', ok), ('ikke JSON', 'rutefane-111226.json', "['rutefane-111226', 'x']"), ('et objekt', 'rutefane-111226.json', {'id': 'x'}),
             ('fire felt', 'rutefane-111226.json', ok[:4]), ('seks felt', 'rutefane-111226.json', ok + ['x']), ('datoen', 'rutefane-111226.json', ok[:1] + ['2026-12-11'] + ok[2:]),
             ('tittelen er et tall', 'rutefane-111226.json', ok[:2] + [7] + ok[3:]), ('tittelen er en liste', 'rutefane-111226.json', ok[:2] + [['a']] + ok[3:]), ('tom tittel', 'rutefane-111226.json', ok[:3] + ['  '] + ok[4:]),
             ('HTML i tittelen', 'rutefane-111226.json', ok[:2] + ['<img src=x onerror=alert(1)>'] + ok[3:]), ('HTML i en linje', 'rutefane-111226.json', ok[:4] + [[['a', '<script>x</script>']]]),
             ('et større-enn-tegn alene', 'rutefane-111226.json', ok[:4] + [[['a > b', 'c']]]), ('et linjeskift i en tekst', 'rutefane-111226.json', ok[:4] + [[['a\nb', 'c']]]),
             ('ingen linjer', 'rutefane-111226.json', ok[:4] + [[]]), ('en linje med tre tekster', 'rutefane-111226.json', ok[:4] + [[['a', 'b', 'c']]]), ('en linje som er en tekst', 'rutefane-111226.json', ok[:4] + [['a']]),
             ('en linje med et objekt', 'rutefane-111226.json', ok[:4] + [[[{'a': 1}, 'b']]]), ('for mange linjer', 'rutefane-111226.json', ok[:4] + [[['a', 'b']] * (MAKS['linjer'] + 1)]),
             ('en for lang linje', 'rutefane-111226.json', ok[:4] + [[['a' * (MAKS['linje'] + 1), 'b']]]), ('en for lang tittel', 'rutefane-111226.json', ok[:2] + ['a' * (MAKS['tittel'] + 1)] + ok[3:]),
             ('en for stor fil', 'rutefane-111226.json', j(ok) + ' ' * MAKS['fil']),
             # what the independent check of the step found the two readers apart on, or found let through: each is no note in both
             ('en tittel som bare er et usynlig tegn', 'rutefane-111226.json', ok[:2] + ['\ufeff'] + ok[3:]), ('andre sifre i datoen', 'rutefane-111226.json', ok[:1] + ['\u0661\u0661.\u0661\u0662.\u0662\u0660\u0662\u0666'] + ok[2:]),
             ('fullbredde-sifre i datoen', 'rutefane-111226.json', ok[:1] + ['\uff11\uff11.\uff11\uff12.\uff12\uff10\uff12\uff16'] + ok[2:]), ('en dato som ikke finnes', 'rutefane-111226.json', ok[:1] + ['99.99.9999'] + ok[2:]),
             ('et klokkeslett som ikke finnes', 'rutefane-111226.json', ok[:1] + ['11.12.2026 25:00'] + ok[2:]),
             ('en tittel som er lang i byggets mål (61 emoji)', 'rutefane-111226.json', ok[:2] + ['\U0001F41F' * 61] + ok[3:]), ('en linje som er lang i byggets mål', 'rutefane-111226.json', ok[:4] + [[['\U0001F41F' * 601, 'b']]]),
             ('en enslig surrogat', 'rutefane-111226.json', '["rutefane-111226", "11.12.2026", "a\\ud800b", "T", [["a", "b"]]]'), ('et tegn som ikke lot seg lese', 'rutefane-111226.json', ok[:2] + ['a\ufffdb'] + ok[3:]),
             ('byggets merke @include i en tekst', 'rutefane-111226.json', ok[:2] + ['a@include(../docs/x.md)b'] + ok[3:]), ('byggets merke @text', 'rutefane-111226.json', ok[:4] + [[['a', '/*@text(data/x.json)*/null']]]),
             ('byggets kildemerke', 'rutefane-111226.json', ok[:4] + [[['/*@@src js/ui/10i-shop.js:1@@*/', 'b']]]), ('et usynlig tegn i en linje', 'rutefane-111226.json', ok[:4] + [[['a\u200bb', 'c']]]),
             ('et tegn som snur leseretningen', 'rutefane-111226.json', ok[:4] + [[['a\u202eb', 'c']]]),
             # the check of PR #571: the newer direction marks, and texts that show nothing
             ('et retningsmerke (U+2066)', 'rutefane-111226.json', ok[:4] + [[['a\u2066b', 'c']]]), ('et retningsmerke (U+2069)', 'rutefane-111226.json', ok[:2] + ['a\u2069b'] + ok[3:]),
             ('det arabiske retningsmerket (U+061C)', 'rutefane-111226.json', ok[:4] + [[['a\u061cb', 'c']]]),
             ('en tittel som bare er et mykt bindestrektegn', 'rutefane-111226.json', ok[:2] + ['\u00ad'] + ok[3:]), ('en tittel som bare er et usynlig fylltegn', 'rutefane-111226.json', ok[:2] + ['\u3164'] + ok[3:]),
             ('en tittel som bare er blank blindeskrift', 'rutefane-111226.json', ok[:2] + ['\u2800'] + ok[3:]), ('en linje som bare er tegnsetting', 'rutefane-111226.json', ok[:4] + [[['...', 'c']]]), ('en tittel av bare emoji', 'rutefane-111226.json', ok[:2] + ['\U0001F41F' * 3] + ok[3:]),
             ('et usynlig fylltegn inne i en tekst', 'rutefane-111226.json', ok[:4] + [[['a\u3164b', 'c']]])]
    # ... and what is a note in both: the time after the date, entities and look-alikes (they are text on the screen), emoji within the limits
    godtas = [('klokkeslett etter datoen', ok[:1] + ['11.12.2026 16:05'] + ok[2:]), ('en entitet er tekst', ok[:4] + [[['&lt;img onerror=x&gt; &#60;', 'b']]]), ('fullbredde-tegn er tekst', ok[:4] + [[['\uff1cb\uff1e javascript:x', 'b']]]),
              ('emoji innenfor lengdene', ok[:2] + ['Fisk ' + '\U0001F41F' * 56 + '\u26a0\ufe0f'] + ok[3:]), ('et krøllalfa alene', ok[:4] + [[['skriv til post@detstorebla.no', 'b']]]),
              ('en tekst som bare er et tall', ok[:4] + [[['9', '9']]]), ('samiske og andre latinske bokstaver', ok[:2] + ['Čáhci \u2013 đ'] + ok[3:])]
    for what, e in godtas: eq('et notat: ' + what, les('rutefane-111226.json', j(e))[0] is not None, True)
    eq('to notater samme dag: det som er skrevet sist, står øverst; uten klokkeslett regnes det som 00:00',
       [e[0] for e in sorter([['a-1', '11.12.2026 09:00', 'a', 'a', []], ['z-1', '11.12.2026 16:05', 'a', 'a', []], ['m-1', '11.12.2026', 'a', 'a', []], ['aal-1', '12.12.2026', 'a', 'a', []], ['z-2', '12.12.2026', 'a', 'a', []]])], ['aal-1', 'z-2', 'z-1', 'a-1', 'm-1'])
    for what, navn, e in cases: nei(what, navn, e)
    eq('rekkefølgen: nyeste dato først, så id-en', [e[0] for e in sorter([['b-1', '10.12.2026', 'a', 'a', []], ['c-1', '11.12.2026', 'a', 'a', []], ['a-1', '11.12.2026', 'a', 'a', []], ['d-1', '01.01.2027', 'a', 'a', []]])], ['d-1', 'a-1', 'c-1', 'b-1'])
    # the old way read as the same fields
    js = ["    ['rutefane-111226', '11.12.2026', 'Rutefanen', 'The route tab', [", "       ['Norsk «linje» & mer.', 'English line, the boat\\'s.']]],"]
    eq('en oppføring skrevet i 07-patch.js er de samme fem feltene', fra_js(js), ok)
    eq('to linjer', fra_js([js[0], "       ['a', 'b'],", "       ['c', 'd']]],"])[4], [['a', 'b'], ['c', 'd']])
    for what, l in (('et kall', "       [L('a'), 'b']]],"), ('en sammensetting', "       ['a' + x, 'b']]],"), ('en mal', "       [`a`, 'b']]],"), ('doble anførselstegn', '       ["a", "b"]]],'),
                    ('en kommentar', "       ['a', 'b']]], // x"), ('HTML', "       ['<b>a</b>', 'b']]],"), ('en linje som ikke lukkes', "       ['a', 'b'],")):
        eq('den gamle måten, ikke bare tekst: ' + what, fra_js([js[0], l]), None)
    # the build's reading (tools/ci/patchfil.mjs) answers the same on every case
    here = os.path.dirname(os.path.abspath(__file__))
    alle = [('ok', 'rutefane-111226.json', j(ok))] + [(w, n, e if isinstance(e, str) else j(e)) for w, n, e in cases] + [(w, 'rutefane-111226.json', j(e)) for w, e in godtas]
    prog = "import {les} from %s; const c = JSON.parse(process.argv[1]); console.log(JSON.stringify(c.map(([w, n, t]) => !les(n, t).feil)));" % json.dumps('file://' + os.path.join(here, 'patchfil.mjs'))
    try:
        p = subprocess.run(['node', '--input-type=module', '-e', prog, json.dumps(alle)], capture_output=True, text=True, timeout=60)
        eq('bygget og porten leser notatfilene likt', json.loads(p.stdout) if p.returncode == 0 else p.stderr[-300:], [les(n, t)[0] is not None for _, n, t in alle])
        # the order too, whatever language the machine speaks (localeCompare put «aal» after «z» in Norwegian)
        es = [['aal-1', '11.12.2026', 'a', 'a', [['a', 'b']]], ['z-1', '11.12.2026', 'a', 'a', [['a', 'b']]], ['ab-1', '11.12.2026 09:00', 'a', 'a', [['a', 'b']]], ['a1-1', '10.12.2026', 'a', 'a', [['a', 'b']]]]
        prog2 = "import {sorter, somJs} from %s; const es = JSON.parse(process.argv[1]); console.log(JSON.stringify([sorter(es).map(e => e[0]), JSON.parse(somJs(sorter(es))).map(e => e[1])]));" % json.dumps('file://' + os.path.join(here, 'patchfil.mjs'))
        for lc in ('nb_NO.UTF-8', 'da_DK.UTF-8', 'C'):
            p2 = subprocess.run(['node', '--input-type=module', '-e', prog2, json.dumps(es)], capture_output=True, text=True, timeout=60, env=dict(os.environ, LC_ALL=lc, LANG=lc))
            eq('rekkefølgen i bygget er portens, på en maskin med språket %s, og klokkeslettet legges ikke i siden' % lc, json.loads(p2.stdout) if p2.returncode == 0 else p2.stderr[-200:], [[e[0] for e in sorter(es)], ['11.12.2026', '11.12.2026', '11.12.2026', '10.12.2026']])
    except (OSError, subprocess.TimeoutExpired) as x: print('--   node ikke her: byggets leser er ikke sammenlignet (%s)' % x)
    # two fixes with a note each (ferdig-når 1 of steg 238): each note a file of its own merges clean both ways, and the build has
    # both at the top in the same order whichever way; the old way, two entries at the top of the list, is a conflict both ways
    try:
        eq('to rettinger med hver sin notatfil fletter rent begge veier, og bygget har begge øverst i samme rekkefølge', fletteprove('filer'), [(True, ['kart-111226', 'rutefane-111226', 'gammel-011226'])] * 2)
        eq('den gamle måten (to toppoppføringer i 07-patch.js) er en konflikt begge veier', fletteprove('liste'), [(False, [])] * 2)
    except (OSError, subprocess.TimeoutExpired) as x: print('--   git eller node ikke her: fletteprøven er ikke kjørt (%s)' % x)
    print('OK patchfil selftest' if not bad else 'FEIL patchfil selftest: %d' % len(bad))
    return 1 if bad else 0


if __name__ == '__main__':
    if sys.argv[1:] == ['--selftest']: sys.exit(selftest())
    print(__doc__); sys.exit(2)
