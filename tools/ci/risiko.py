#!/usr/bin/env python3
"""The risk of a change: lav, middels or hoy (18.11.2026, phase 1 of docs/planer/live-drift.md).

Jonas 18.11.2026: «Alt som rører betaling, brukerkontoer og lagret spillerdata (kystfiske_v2 / save_put4) skal ferdigstilles og
testkjøres automatisk, men alltid kreve ett godkjenningsklikk på PR fra meg», and «Lavrisiko UI- og feilrettinger går automatisk til
produksjon; mellomrisiko kjernemekanikk og høyrisiko betaling/DB stoppes som klare 1-klikks PR-er til meg».

This file is the one place the classes are defined. tools/autofix/gate.py (only `lav` goes out by itself), tools/release/slipp.py
(a release with `hoy` in it waits for Jonas) and .github/workflows/slipp.yml read it, so the lists can never drift apart again (before
this, slipp.py knew two of the five files of real money).

- hoy: real money (the shop, the buy moment, the jump, the paint, Stripe, shop_*), accounts and saved player data (the cloud, the
  save format, kystfiske_v2, save_put*), the database (supabase/), the legal and admin pages, the app's worker, the error trap and
  the feedback, the workflows, the routines, the gates and the server. Goes out only after Jonas' click.
- middels: the core mechanics (src/js/core/), the 3D engine (view3d, vessel3d, the crew), the page template, the build, the data,
  the vendored libraries and anything not named here. From G2 (11.12.2026, docs/planer/grunnmuren.md; Jonas: «Jeg har ikke lyst til
  å måtte flette PRer hele dagen, jeg vil at systemet automatiseres i så stor grad som mulig, men som man fortsatt kan være trygg på
  at ikke slipper destruktive ting til spillet») a middels fix may go out by itself through the gate when it is within the budget
  below (budsjett: MIDDELS_MAX_LINES and MIDDELS_MAX_FILES in src/, no new name in the shared scope, no changed saved field) and
  the independent check has said yes after the last commit (the label `kontroll-ok`, tools/autofix/kontroll.md). Else: Jonas' click.
- lav: the UI (src/js/ui/ apart from the files above), the stylesheet, tests that are only added to, and docs. May go out by itself
  through the gate when it is also small (MAX_LINES, MAX_FILES).

`css_tekst` is true when the change is only the stylesheet, the text tables (i18n, patch notes) or docs: such a change is verified by
the build and a look at the screenshots, not by a red test first (Jonas 18.11.2026: «rene CSS- og tekstjusteringer skal kunne
verifiseres med bygg og visuell sjekk uten å strande på syntetisk testskriving»). Everything else that is a fix needs a test that is
red before it and green after (CLAUDE.md, «Se testen feile før den stoles på»).

    python3 tools/ci/risiko.py [--base REF] [--head REF] [--json]   the class of the diff base...head (merge base to head)
    python3 tools/ci/risiko.py --files a.js b.css                   the class of these files, by name only
    python3 tools/ci/risiko.py --selftest                           the checks of this file

Exits 0 and prints the class; 2 on a fault of its own.
"""
import argparse, json, os, re, subprocess, sys

LAV, MIDDELS, HOY = 'lav', 'middels', 'hoy'
ORDER = {LAV: 0, MIDDELS: 1, HOY: 2}
MAX_LINES, MAX_FILES = 150, 6          # the most a `lav` change may be and still go out by itself (was 400 and 15 until 18.11.2026)
# the budget of a `middels` fix that goes out by itself (G2, 11.12.2026): lines added and removed together, and files, in src/.
# Tests, screenshots, docs and the patch notes are not counted (Jonas' plan: «tester og skjermbilder teller ikke»); MAX_LINES and
# MAX_FILES are the `lav` fix's, which has no budget of its own
MIDDELS_MAX_LINES, MIDDELS_MAX_FILES = 40, 3
# (steg 238: and a patch note in a file of its own, src/js/ui/phone/patch/<id>.json; tools/ci/patchfil.py reads what it may hold)
BUDGET_FREE = re.compile(r'^src/js/ui/phone/(07-patch\.js|patch/[^/]+\.json)$')
PATCH_MAX = 12                         # ... but a patch note is a few lines: more than this in that file is counted as code

# real money: the files, and the names on a changed line anywhere in src/js/ or supabase/
MONEY = re.compile(r'^(src/js/ui/10i-shop\.js|src/js/ui/10q-buymoment\.js|src/js/ui/10u-hopp\.js|src/js/core/06j-hopp\.js|'
                   r'src/js/ui/10j-paint\.js|supabase/functions/(shop-|stripe-)[^/]*/)')
MONEY_TEXT = re.compile(r'\bshop_[a-z0-9_]+|\bStripe\b|\bstripe[-_.(]|\bSTRIPE_')   # (not «striper»)
LEGAL = re.compile(r'^src/legal/')
# accounts and saved player data: the files, and the names on a changed line
SAVES = re.compile(r'^(src/js/ui/10f-cloud\.js|src/js/ui/02-format-state\.js|supabase/functions/account-delete/)')
SAVES_TEXT = re.compile(r'kystfiske_v2|kystfiske_proto_v1|\bsave_(put|get)\d*\b|\bKEY_(PREV|OWN|V1)\b')
# the rest of what only Jonas lets out: the database, the admin page, the app's worker, the telemetry and the feedback (what the
# routines read), the shared test harness (a fix must not make itself green by changing it) and the packages it installs (tests/krav.txt:
# what the gate for automatic fixes installs, #772), the workflows, the hooks, the routines,
# the gates themselves, the server and the devcontainer (it runs on every developer's machine, with their GitHub login)
HOY_PATH = re.compile(r'^(supabase/|src/admin/|src/pwa/|src/data/cloud\.json$|src/js/errtrap\.js$|src/js/lib/|'
                      r'src/js/ui/10g-push\.js$|src/js/ui/06e-feedback\.js$|tests/_env\.py$|tests/run\.py$|tests/unit/run\.mjs$|tests/krav\.txt$|'
                      r'\.github/|\.claude/|\.githooks/|\.devcontainer/|CLAUDE\.md$|AGENTS\.md$|'
                      r'tools/(ci|autofix|release|feedback|plan|regresjon|server|saves|drift|feilretting|triage)/|'
                      r'docs/systemer/tilbakemelding-og-admin\.md$)')
# the FAQ the routine answers players from (G3, tools/ci/faqsjekk.py): `middels`, not `lav` with the other documents (Jonas 11.12.2026,
# «FAQ-en blir middels risiko»): a change of an answer goes out without his click only with the independent control's yes (kontroll-ok),
# never as a text change nobody has read against the code
FAQ_PATH = re.compile(r'^docs/spill-faq\.md$')
LAV_PATH = re.compile(r'^(src/js/ui/|src/styles\.css$|tests/|docs/)')
# text only: verified by the build and the screenshots, no red test first
CSS_TEKST = re.compile(r'^(src/styles\.css|src/js/ui/01-i18n\.js|src/js/ui/phone/07-patch\.js|src/js/ui/phone/patch/[^/]+\.json|docs/.*)$')
SCAN = ('src/js/', 'supabase/')        # where changed lines are read for the names

# What Jonas keeps («Det Jonas beholder», docs/planer/grunnmuren.md): real money and Stripe, src/legal/, the save format, the
# database, account deletion, and the gates themselves (the gate, this file, the workflows, the hooks, the routines). Each is a file
# or a changed line that must be `hoy` whatever else is in the change; the selftest holds every one of them, here and in gate.py
# (where none may pass with the budget held and the check's yes). A new file of real money, accounts or the gates goes in here too.
JONAS_FILES = ['src/js/ui/10i-shop.js', 'src/js/ui/10q-buymoment.js', 'src/js/ui/10u-hopp.js', 'src/js/core/06j-hopp.js', 'src/js/ui/10j-paint.js',
               'supabase/functions/shop-checkout/index.ts', 'supabase/functions/stripe-webhook/index.ts', 'src/legal/vilkar.html', 'src/legal/kontakt.html',
               'src/js/ui/02-format-state.js', 'src/js/ui/10f-cloud.js', 'supabase/migrations/20261211_x.sql', 'supabase/functions/account-delete/index.ts',
               'supabase/functions/save-audit/index.ts', 'tools/autofix/gate.py', 'tools/autofix/kontroll.md', 'tools/ci/risiko.py', 'tools/ci/migsjekk.py',
               '.github/workflows/autofix.yml', '.github/workflows/slipp.yml', '.github/workflows/deploy.yml', '.claude/settings.json',
               '.claude/hooks/commitvakt.py', '.githooks/pre-push', 'CLAUDE.md', 'tools/drift/RUTINE.md', 'tools/feilretting/RUTINE.md',
               'tools/plan/RUTINE.md', 'tools/regresjon/RUTINE.md', 'tools/triage/klynge.py', 'tools/triage/laas.py', 'tools/release/slipp.py',
               'tools/server/vakt/brems.py', 'tests/run.py', 'tests/_env.py', 'tests/unit/run.mjs',
               # the second check (K1 of docs/planer/grunnmuren-2.md): what the other model reads first (its review guidelines), the reader of its answer and the workflow
               'AGENTS.md', 'tools/autofix/kontroll-codex.md', 'tools/autofix/codexdom.py', '.github/workflows/kontroll-codex.yml']
JONAS_LINES = ["localStorage.setItem('kystfiske_v2', j)", "cloudRpc('save_put4', a)", "rpc('save_get2')", "rpc('shop_buy', {sku})",
               'const s = Stripe(key)', 'localStorage.getItem(KEY_PREV)', "fetch(url + '/stripe-checkout')"]

# The budget's two checks of what a line does (G2). Both are a guess from the text of the diff, not a parse: they stop too much
# rather than too little, and what they do not catch is said in tools/autofix/kontroll.md and docs/systemer/publisering.md.
SHARED = re.compile(r'^src/js/(core|ui)/')        # one <script>, one scope: a new name at column 0 here is a new global
NAME = r'[A-Za-z_$][\w$]*'
TOP = re.compile(r'^(?:async\s+function\s*\*?|function\s*\*?|class|const|let|var)\s*(%s)' % NAME)
TOP_VAR = re.compile(r'^(?:const|let|var)\b')
TOP_MORE = re.compile(r',\s*(%s)\s*=(?!=)' % NAME)                  # const a = 1, b = 2
TOP_WIN = re.compile(r'\b(?:window|globalThis|self)\s*(?:\.\s*(%s)|\[\s*[\'"]([\w$]+)[\'"]\s*\])\s*(?:\|\||&&|\?\?)?=(?!=)' % NAME)
# the save: S is written whole (ui/02-format-state.js save(): JSON.stringify of S, and of each vessel in S.fleet), so a saved field is
# any property of anything reachable from S. Stopped: (1) a path S.a or S.a.b on an added line that is nowhere in the base tree; (2) one
# on a removed line that is nowhere in the tree after; (3) a property written (x.name = …, {name: …}, x['name'] = …) whose name is in
# no file of the base tree at all; (4) delete, a write to localStorage, and the save's own machinery named on a changed line or as the
# function a changed line is in
S_PATH = re.compile(r'(?<![\w$.])S((?:\s*\??\.\s*%s|\s*\[\s*[\'"][\w$]+[\'"]\s*\]){1,2})' % NAME)
S_PART = re.compile(r'[\w$]+')
PROP_SET = re.compile(r'\.\s*(%s)\s*(?:(?:[-+*/%%|&^]|\*\*|<<|>>>?|&&|\|\||\?\?)?=(?!=)|\+\+|--)' % NAME)
PROP_KEY = re.compile(r'(?:[{,]|^)\s*(?:(%s)|[\'"]([\w$]+)[\'"])\s*:(?!:)' % NAME)
PROP_IDX = re.compile(r'\[\s*[\'"]([\w$]+)[\'"]\s*\]\s*(?:[-+*/%%|&^]?=(?!=)|\+\+|--)')
SAVE_MACH = re.compile(r'\b(VKEYS|storeVessel|newState|migrateV2|calMigrate|saveJson|saveCode|loadCode|SAVE_OFF|SAVECHK)\b|'
                       r'\bdelete\s+[\w$(]|localStorage\s*\.\s*(setItem|removeItem|clear)\b|\bJSON\s*\.\s*stringify\s*\(\s*S\b')
SAVE_FUNC = re.compile(r'\bfunction\s+(save|load|newState|migrateV2|calMigrate|saveJson|storeVessel|saveCode|loadCode)\s*\(')


def file_class(f):
    """(class, why) of a file by its path alone."""
    if MONEY.match(f): return HOY, 'ekte penger'
    if LEGAL.match(f): return HOY, 'src/legal/'
    if SAVES.match(f): return HOY, 'kontoer og lagret spillerdata'
    if HOY_PATH.match(f): return HOY, 'database, sikkerhet eller rutinene'
    if FAQ_PATH.match(f): return MIDDELS, 'svarene til spillerne (FAQ-en)'
    if LAV_PATH.match(f): return LAV, 'UI, stil, tester eller dokumenter'
    return MIDDELS, 'kjernemekanikk, 3D-motoren, bygget eller noe som ikke er klassifisert'


def line_class(line):
    """(class, why) of one changed line (without its +/-), or None."""
    if MONEY_TEXT.search(line): return HOY, 'ekte penger nevnt (shop_*, Stripe)'
    if SAVES_TEXT.search(line): return HOY, 'lagringen nevnt (kystfiske_v2, save_put*)'
    return None


def code_of(line):
    """A changed line as it is read for what it does: the whole line, always. Until round 9 of the check of PR #571 a line that was
    a // comment from its start was left out, and rule after rule was added for the comment lines that are code after all (a
    backtick, a line break only JavaScript sees, HTML). But whether such a line is a comment hangs on the line before it: a text
    or a block comment that is open makes it code («/* rydder» and then «// ferdig */ kode()»), and the reading is line by line.
    So no line is left out. A real comment that names something the patterns stop, stops the fix for a look: the right way to fail."""
    return line.strip()


def top_names(lines):
    """The names declared at column 0 on these lines (function, class, const, let, var), and those set on window/globalThis."""
    out = []
    for l in lines:
        c = code_of(l)
        if not c: continue
        if l[:1] not in ' \t':
            m = TOP.match(l)
            if m:
                out.append(m.group(1))
                if TOP_VAR.match(l): out += TOP_MORE.findall(c)
            elif TOP_VAR.match(l): out.append(c.split('=')[0].strip())     # (a destructuring: the pattern itself is the name)
        out += [a or b for a, b in TOP_WIN.findall(c)]
    return out


def new_names(added, removed):
    """The names in the shared scope the change adds: {path: [name]} for the files of one <script> (SHARED). A name also on a removed
    line of the same file is a changed line, not a new name."""
    out = {}
    for f, ls in added.items():
        if not SHARED.match(f): continue
        old = set(top_names(removed.get(f, [])))
        new = [n for n in dict.fromkeys(top_names(ls)) if n not in old]
        if new: out[f] = new
    return out


def s_paths(line):
    """S.a and S.a.b named on a line, as ['S.a', 'S.a.b']."""
    out = []
    for m in S_PATH.finditer(line):
        parts = S_PART.findall(m.group(1))
        out.append('S.' + parts[0])
        if len(parts) > 1: out.append('S.' + '.'.join(parts[:2]))
    return out


def props_written(line):
    return [n for n in PROP_SET.findall(line)] + [a or b for a, b in PROP_KEY.findall(line)] + PROP_IDX.findall(line)


def saved_fields(added, removed, in_base, in_head, funcs=None):
    """Why the change may alter a saved field: a list of strings, empty when nothing was found. added/removed: {path: [lines]} of
    src/js/; in_base(kind, name) and in_head(kind, name) say whether the tree before and after has it (kind 'sti': the path S.a.b as
    code; 'ord': the word anywhere); funcs: {path: [the function line git names for each hunk]}."""
    why = []
    def say(f, what):
        w = '%s: %s' % (f, what)
        if w not in why: why.append(w)
    for f, ls in added.items():
        if not f.startswith('src/js/'): continue
        for l in ls:
            c = code_of(l)
            if not c: continue
            for p in dict.fromkeys(s_paths(c)):
                if not in_base('sti', p): say(f, 'nytt felt i lagringen (%s finnes ikke fra før)' % p)
            for n in dict.fromkeys(props_written(c)):
                if not in_base('ord', n): say(f, 'en egenskap med et navn koden ikke har fra før (%s)' % n)
            m = SAVE_MACH.search(c)
            if m: say(f, 'lagringens maskineri eller en sletting på en endret linje (%s)' % m.group(0).strip()[:40])
    for f, ls in removed.items():
        if not f.startswith('src/js/'): continue
        for l in ls:
            c = code_of(l)
            if not c: continue
            for p in dict.fromkeys(s_paths(c)):
                if not in_head('sti', p): say(f, 'et felt i lagringen brukes ikke lenger (%s)' % p)
            m = SAVE_MACH.search(c)
            if m: say(f, 'lagringens maskineri eller en sletting på en fjernet linje (%s)' % m.group(0).strip()[:40])
    for f, hs in (funcs or {}).items():
        for h in hs:
            m = SAVE_FUNC.search(h)
            if m: say(f, 'endringen står i %s(), som lager, leser eller skriver lagringen' % m.group(1))
    return why


def budget(rows, added, removed, in_base, in_head, funcs=None):
    """The budget of a middels fix (G2): rows [(added, removed, path)] of the whole change, added/removed {path: [lines]} of src/js/.
    Returns {linjer, filer, nye_navn, lagrede_felt, hvorfor, ok}."""
    src = [(a, d, f) for a, d, f in rows if f.startswith('src/') and not BUDGET_FREE.match(f)]
    lines = sum(a + d for a, d, f in src) + sum(a + d for a, d, f in rows if BUDGET_FREE.match(f) and a + d > PATCH_MAX)
    names = new_names(added, removed); fields = saved_fields(added, removed, in_base, in_head, funcs)
    why = []
    if lines > MIDDELS_MAX_LINES: why.append('%d kodelinjer i src/, budsjettet for middels er %d' % (lines, MIDDELS_MAX_LINES))
    if len(src) > MIDDELS_MAX_FILES: why.append('%d filer i src/, budsjettet for middels er %d' % (len(src), MIDDELS_MAX_FILES))
    for f, ns in names.items(): why.append('%s: nytt navn på toppnivå i det delte skopet (%s)' % (f, ', '.join(ns[:6])))
    why += fields[:12]
    return {'linjer': lines, 'filer': len(src), 'nye_navn': names, 'lagrede_felt': fields, 'hvorfor': why, 'ok': not why}


# The two JS files that are tables of text (the i18n table and the patch notes' list). A change there is «only text» when every
# changed line is an entry of the table and nothing else: keys, quoted strings, numbers, brackets and commas, read token by token
# (as tools/ci/patchfil.py reads an entry of the list). No call, no expression, no template text, no name that is not a key.
TEKST_JS = ('src/js/ui/01-i18n.js', 'src/js/ui/phone/07-patch.js')
_STR = r"""'(?:[^'\\\n]|\\.)*'|"(?:[^"\\\n]|\\.)*\""""
_TAB = re.compile(r"""\s+|(?P<s>""" + _STR + r""")|[A-Za-z_$][A-Za-z0-9_$]*\s*:|[\[\]{},]|-?\d+(?:\.\d+)?|//[^`$<>&\\\r\u2028\u2029]*$""")
# What a text of the tables never has in a line that is added (round 9 of the check of PR #571): the texts are laid into the page as
# HTML, so «<», «>», an entity («&» and then a letter or #), and any backslash escape but \' \" and \\ (\x3c, \u003c and \74 are
# «<» to JavaScript). The same as the note files refuse (FORBUDT in tools/ci/patchfil.py). None of the 2246 table lines of the two
# files had a tag or an entity when the rule came; seven old lines have \u2019, and are not touched by it.
_TEKST_NEI = re.compile(r"""[<>]|&[A-Za-z#]|\\(?!['"\\])""")
TAB_START = re.compile(r'^\s*const [A-Za-z_$][A-Za-z0-9_$]* = [\[{]\s*$')
TAB_SLUTT = re.compile(r'[\]}];\s*$')   # (the line that ends with «];» or «};»: the real list ends on the line of its last entry)


def _tabell(line):
    """The quoted texts of a line that has the shape of a table entry (keys, quoted strings, numbers, brackets, commas, a trailing
    comment), or None when the line is anything else."""
    pos, out = 0, []
    while pos < len(line):
        m = _TAB.match(line, pos)
        if not m or m.end() == pos: return None
        if m.group('s'): out.append(m.group('s')[1:-1])
        pos = m.end()
    return out


def tekst_feil(line, f=None):
    """Why a line with the shape of a table entry is not text ('' when it is, or when the line is not such a line at all). f: the
    file; in the i18n table a text has no «\"» either: four places lay t() raw into an attribute (ui/07-guide.js), and no text there
    has one (round 10 of the check of PR #571). The patch list's texts may: patch() escapes them."""
    ss = _tabell(line)
    if not ss: return ''
    for t in ss:
        if _TEKST_NEI.search(t.replace('\\\\', '')): return 'HTML, en entitet eller et tegn skrevet med omvendt skråstrek i en tekst (tekstene legges i siden som HTML)'
        if f == TEKST_JS[0] and '"' in t: return 'et anførselstegn (") i en tekst i teksttabellen (tekstene står i attributter i siden)'
    return ''


def tabell_linje(line, f=None):
    """Whether a changed line of one of TEKST_JS is only an entry of the table: the shape, at least one text (a line of only
    brackets and commas can move what a statement beside it means), and nothing in a text that is HTML."""
    ss = _tabell(line)
    return bool(ss) and not tekst_feil(line, f)


def utenfor_tabell(text, linjer):
    """Whether one of these line numbers (from 1) of the file's text lies outside its tables. A table is the lines after
    «const X = [» or «const X = {» up to the first line that ends with «];» or «};» (that line is the table's end, not in it). A table-shaped line outside one is code:
    «{a:'x'}» after an if is the if's body, and the statement after it runs always."""
    inne, i = set(), False
    for n, l in enumerate(text.split('\n'), 1):
        if i and TAB_SLUTT.search(l): i = False
        elif i: inne.add(n)
        elif TAB_START.match(l): i = True
    return any(n not in inne for n in linjer)


def bare_tekst(files, changed, utenfor=()):
    """css_tekst: only the stylesheet, the text tables, the note files or docs, and in the text tables only table entries, inside
    a table. changed None (the lines are not known): a change of a text table is then not called text. utenfor: the text tables
    with an added line outside a table."""
    if not files or not all(CSS_TEKST.match(f) for f in files): return False
    return all(changed is not None and f not in utenfor and all(tabell_linje(l, f) for l in changed.get(f, [])) for f in files if f in TEKST_JS)


def classify(files, changed=None, lines=None, tests_cut=(), utenfor=()):
    """The class of a change: files is the paths, changed {path: [changed lines]} (optional), lines the size (added + removed,
    screenshots apart), tests_cut the tests that had lines removed. Returns {klasse, grunner, css_tekst, liten}."""
    why = []
    for f in files:
        k, w = file_class(f)
        why.append({'fil': f, 'klasse': k, 'hvorfor': w})
    for f, ls in (changed or {}).items():
        if not f.startswith(SCAN): continue
        for l in ls:
            r = line_class(l)
            if r: why.append({'fil': f, 'klasse': r[0], 'hvorfor': r[1], 'linje': l.strip()[:120]}); break
    for f in tests_cut:
        why.append({'fil': f, 'klasse': MIDDELS, 'hvorfor': 'en test har fått linjer fjernet'})
    k = max([w['klasse'] for w in why] or [LAV], key=ORDER.get)
    small = len(files) <= MAX_FILES and (lines is None or lines <= MAX_LINES)
    return {'klasse': k, 'grunner': [w for w in why if w['klasse'] == k], 'css_tekst': bare_tekst(files, changed, utenfor),
            'liten': small, 'filer': len(files), 'linjer': lines}


def max_class(*ks):
    return max(ks, key=ORDER.get)


def _git(root, *a):
    # (core.quotePath=false: a path with æøå is given as it is, not quoted, so the lists match it)
    # (bytes, decoded as they are: read as text, a lone CR became a line break and the rest of an added line was never seen)
    return subprocess.run(['git', '-c', 'core.quotePath=false'] + list(a), cwd=root, capture_output=True, check=True).stdout.decode('utf-8', 'surrogateescape')


def from_git(base, head='HEAD', root=None, shots=None):
    """classify() of the diff merge-base(base, head)..head. shots: a regex of added files not counted as lines (the screenshots)."""
    root = root or os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    mb = _git(root, 'merge-base', head, base).strip()
    files = [f for f in _git(root, 'diff', '--name-only', '--no-renames', mb, head).split('\n') if f]   # (a rename is a file gone and a file new: both are judged)
    changed, added, removed, funcs, cur, hdr, nr, ny = {}, {}, {}, {}, None, True, {}, 0
    for l in _git(root, 'diff', '--unified=0', '--no-renames', mb, head, '--', *SCAN).split('\n'):
        if l.startswith('diff --git '): cur = l.split(' b/', 1)[-1]; hdr = True; continue
        if cur and l.startswith('@@'):
            funcs.setdefault(cur, []).append(l.split('@@', 2)[-1]); hdr = False
            m = re.match(r'@@ -\d+(?:,\d+)? \+(\d+)', l); ny = int(m.group(1)) if m else 0; continue
        # (hdr: the «--- a/» and «+++ b/» lines are only before the first hunk; a line of code that starts with ++ or -- is read)
        if cur and not hdr and l[:1] in ('+', '-'):
            changed.setdefault(cur, []).append(l[1:]); (added if l[0] == '+' else removed).setdefault(cur, []).append(l[1:])
            if l[0] == '+': nr.setdefault(cur, []).append(ny); ny += 1
    lines, rows = 0, []
    for l in _git(root, 'diff', '--numstat', '--no-renames', mb, head).split('\n'):
        p = l.split('\t')
        if len(p) != 3: continue
        n = (int(p[0]) if p[0].isdigit() else 999, int(p[1]) if p[1].isdigit() else 999)
        rows.append((n[0], n[1], p[2]))
        if p[0] == '-' and shots is not None and shots.match(p[2]): continue
        lines += n[0] + n[1]
    cut = []
    for l in _git(root, 'diff', '--numstat', '--no-renames', '--diff-filter=MD', mb, head, '--', 'tests/').split('\n'):   # (D: a test deleted or renamed is cut too)
        p = l.split('\t')
        if len(p) == 3 and p[1] not in ('0', '-'): cut.append(p[2])
    # (the text tables: an added line must lie inside a table of the file as the change leaves it)
    utenfor = [f for f in TEKST_JS if nr.get(f) and utenfor_tabell(_git(root, 'show', '%s:%s' % (head, f)), nr[f])]
    res = classify(files, changed, lines, cut, utenfor)
    def has(ref):
        def f(kind, name):
            # 'sti': S.a.b as code (not a longer name, not x.S.a.b); 'ord': the word anywhere in the game's code
            rx = (r'(^|[^A-Za-z0-9_$.])' + re.escape(name) + r'($|[^A-Za-z0-9_$])') if kind == 'sti' else (r'(^|[^A-Za-z0-9_$])' + re.escape(name) + r'($|[^A-Za-z0-9_$])')
            return subprocess.run(['git', 'grep', '-q', '-E', '-e', rx, ref, '--', 'src/js/'], cwd=root, capture_output=True).returncode == 0
        return f
    res['budsjett'] = budget(rows, added, removed, has(mb), has(head), funcs)
    return res


def pakker(regresjon, autofix):
    """What is wrong with the packages the two workflows install (#772, 16.12.2026; Codex on PR #774): every pip install in the
    regression and in the gate's Playwright steps comes from tests/krav.txt, the gate's from porten/ (never the fix's checkout).
    regresjon, autofix: the two files' text. Returns a list of the lines that do not, empty when all do."""
    out = []
    for i, l in enumerate(regresjon.splitlines(), 1):
        if 'pip install' in l and '-r tests/krav.txt' not in l: out.append('regresjon.yml:%d %s' % (i, l.strip()[:80]))
    steps = 0
    for i, l in enumerate(autofix.splitlines(), 1):
        if 'pip install' not in l or 'tools/map/game.py' in l: continue   # (the build of the map needs only the standard library)
        steps += 1
        if 'pip install -r porten/tests/krav.txt' not in l or ' tests/krav.txt' in l.replace('porten/tests/krav.txt', ''):
            out.append('autofix.yml:%d %s' % (i, l.strip()[:80]))
    if not steps: out.append('autofix.yml: ingen pip install funnet')
    return out


def selftest():
    bad = []
    # (#772) the two workflows as they are, and a step that installs on its own again
    try:
        rot0 = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        wf = lambda n: open(os.path.join(rot0, '.github', 'workflows', n), encoding='utf-8').read()
        reg, af = wf('regresjon.yml'), wf('autofix.yml')
        if pakker(reg, af): bad.append('pakkelista: %s' % pakker(reg, af)[:3])
        if not pakker(reg, af + '\n        run: pip install requests playwright==1.63.0\n'): bad.append('pakkelista: et steg med egne pakker ble ikke sett')
        if not pakker(reg.replace('-r tests/krav.txt', 'requests numpy'), af): bad.append('pakkelista: regresjonen uten lista ble ikke sett')
        if not pakker(reg, af.replace('porten/tests/krav.txt', 'tests/krav.txt')): bad.append('pakkelista: porten som leser rettingens liste ble ikke sett')
    except OSError as e:
        bad.append('pakkelista: %s' % e)
    def eq(what, got, want):
        if got != want: bad.append('%s: %r, ventet %r' % (what, got, want))
    for f, want in [('src/js/ui/10i-shop.js', HOY), ('src/js/ui/10u-hopp.js', HOY), ('src/js/core/06j-hopp.js', HOY), ('src/js/ui/10j-paint.js', HOY),
                    ('src/js/ui/10q-buymoment.js', HOY), ('supabase/functions/stripe-webhook/index.ts', HOY), ('src/legal/vilkar.html', HOY),
                    ('src/js/ui/10f-cloud.js', HOY), ('src/js/ui/02-format-state.js', HOY), ('supabase/migrations/x.sql', HOY),
                    ('supabase/functions/account-delete/index.ts', HOY), ('.github/workflows/autofix.yml', HOY), ('tools/autofix/gate.py', HOY),
                    ('tools/ci/risiko.py', HOY), ('tests/run.py', HOY), ('tests/krav.txt', HOY), ('src/pwa/sw.js', HOY), ('CLAUDE.md', HOY), ('.devcontainer/devcontainer.json', HOY),
                    ('src/js/core/03-simulation.js', MIDDELS), ('src/js/view3d/18-setup.js', MIDDELS), ('src/js/vessel3d.js', MIDDELS),
                    ('src/index.html', MIDDELS), ('build.mjs', MIDDELS), ('tools/map/game.py', MIDDELS),
                    ('src/js/ui/08-actions.js', LAV), ('src/styles.css', LAV), ('tests/nytest.py', LAV), ('docs/BACKLOG.md', LAV),
                    ('docs/spill-faq.md', MIDDELS)]:
        eq(f, file_class(f)[0], want)
    eq('ui med kystfiske_v2', classify(['src/js/ui/05f-turer.js'], {'src/js/ui/05f-turer.js': ["localStorage.getItem('kystfiske_v2')"]})['klasse'], HOY)
    eq('ui med save_put4', classify(['src/js/ui/08-actions.js'], {'src/js/ui/08-actions.js': ["cloudRpc('save_put4', a)"]})['klasse'], HOY)
    eq('ui med shop_', classify(['src/js/ui/08-actions.js'], {'src/js/ui/08-actions.js': ["rpc('shop_buy')"]})['klasse'], HOY)
    eq('ui med striper', classify(['src/js/ui/08-actions.js'], {'src/js/ui/08-actions.js': ['// striper på skroget']})['klasse'], LAV)
    eq('ui og kjerne', classify(['src/js/ui/08-actions.js', 'src/js/core/10-gear.js'])['klasse'], MIDDELS)
    eq('test kuttet', classify(['tests/tabtest.py'], tests_cut=['tests/tabtest.py'])['klasse'], MIDDELS)
    # round 2 of the check of PR #571: «only text» was decided by the file's name, so a line of code in the text table or the patch
    # notes went out as text, with no test seen red. It is text only when every changed line of the two JS files is a table entry
    i18n, pl = 'src/js/ui/01-i18n.js', 'src/js/ui/phone/07-patch.js'
    ct = lambda f, *ls: classify([f, 'src/styles.css'], {f: list(ls)})['css_tekst']
    eq('en tekst med HTML, en entitet eller et tegn skrevet med omvendt skråstrek er ikke tekst', [bool(tekst_feil(l)) for l in (" a:'<b>x</b>',", " a:'x &amp; y',", " a:'\\x3cb',", " a:'\\u003c',", " a:'\\74',", " a:'a > b',",
        " a:'Hei & hå, «du» – 5 × 3',", " a:'boat\\'s',", " a:'en \\\\ strek',", "function f(){ return '<b>'; }")], [True, True, True, True, True, True, False, False, False, False])
    eq('en linje av bare klammer og komma er ikke tekst', [tabell_linje(l) for l in ('{}', '  ],', ' },', "  ['a'],")], [False, False, False, True])
    eq('en tabellinje utenfor tabellen', [utenfor_tabell("const T = {\n a:'b',\n};\nfunction f(){\n  if (x)\n  {a:'x'}\n  g();\n}\n  const P = [\n  ['a'],\n  ];\n", ns) for ns in ([2], [6], [10], [2, 10], [1], [3], [11])], [False, True, False, False, True, True, True])
    # round 10 of the check: the real list ends on the line of its last entry («…']]]];»), no line is only «];», so the rest of
    # the file counted as inside the table
    ekte = "  const P = [\n    ['a', 'A', [\n       ['b', 'B']]]];\n  const f = () => 0;\n  function g(){\n    if (x)\n      {'x'}\n    h();\n  }\n"
    eq('tabellen slutter på linja som ender med «];», og linjene etter er utenfor', [utenfor_tabell(ekte, [n]) for n in (2, 3, 4, 7)], [False, True, True, True])
    rot = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    for f in TEKST_JS:
        try: ls = open(os.path.join(rot, f), encoding='utf-8').read().split('\n')
        except OSError: continue
        inne = [n for n in range(1, len(ls) + 1) if not utenfor_tabell('\n'.join(ls), [n])]
        kode = [n for n, l in enumerate(ls, 1) if re.search(r'\bfunction\b|=>|\bif \(|\bfor \(|\breturn\b', l)]
        eq('%s: tabellene er funnet, og ingen linje med kode ligger i en tabell' % f, (len(inne) > 50, [n for n in kode if n in inne]), (True, []))
        eq('%s: hver linje i en tabell har tabellform, bortsett fra dem med byggets merke eller \\u2019' % f, [ls[n - 1].strip()[:60] for n in inne if _tabell(ls[n - 1]) is None and '/*@patch(' not in ls[n - 1]], [])
    eq('et anførselstegn i en tekst i teksttabellen (tekstene står rått i attributter fire steder)', [bool(tekst_feil(l, f)) for l, f in ((""" speed:'Fart" style="position:fixed" x="',""", TEKST_JS[0]), (" a:'vanlig',", TEKST_JS[0]), ("""       ['Trykk "Tegn rute".', 'b'],""", TEKST_JS[1]))], [True, False, False])
    eq('css og tekst: nye oppføringer i teksttabellen', ct(i18n, " ny_tekst:'Hei', en_til:'Hallo «du»',", " tab_x:'Rute',  // (fanen)"), True)
    eq('en funksjon lagt til i teksttabellen er kode, ikke tekst', [ct(i18n, l) for l in ("function evil(){ fetch('/x'); }", " a:'x' + navigator.userAgent,", ' a:`x${document.title}`,', " a:f('x'),", " a:'x', b:(() => 1)(),",
        "const X = 1;", " a:'x'}; fetch('/x'); const Y = {b:'y',", " a:'x', // `${evil()}`", " a:b,")], [False] * 9)
    eq('en oppføring i patchnotatene er tekst, et kall der er kode', [ct(pl, l) for l in ("    ['kart-111226', '11.12.2026', 'Kartet', 'The chart', [", "       ['Norsk.', 'English.']]],", "       [L('a'), 'b']]],", "  const patchNew = () => 0;")], [True, True, False, False])
    eq('stilarket alene er tekst; teksttabellen uten linjene å lese er det ikke', (classify(['src/styles.css', 'docs/x.md'])['css_tekst'], classify(['src/styles.css', i18n])['css_tekst']), (True, False))
    eq('ui-logikk er ikke tekst', classify(['src/styles.css', 'src/js/ui/08-actions.js'])['css_tekst'], False)
    eq('for stor', classify(['src/js/ui/08-actions.js'], lines=MAX_LINES + 1)['liten'], False)
    eq('for mange filer', classify(['docs/%d.md' % i for i in range(MAX_FILES + 1)])['liten'], False)
    eq('ingen filer', classify([])['klasse'], LAV)
    # what Jonas keeps is hoy, alone and beside anything else, and a line that names it makes any file hoy (G2, 11.12.2026)
    for f in JONAS_FILES:
        eq('Jonas beholder ' + f, file_class(f)[0], HOY)
        eq('Jonas beholder %s sammen med UI og kjerne' % f, classify(['src/js/ui/08-actions.js', f, 'src/js/core/10-gear.js', 'docs/x.md'])['klasse'], HOY)
    for l in JONAS_LINES:
        for f in ('src/js/ui/08-actions.js', 'src/js/core/10-gear.js', 'src/js/view3d/18-setup.js'):
            eq('Jonas beholder linja %r i %s' % (l, f), classify([f], {f: [l]})['klasse'], HOY)
    # the budget of a middels fix
    core, ui = 'src/js/core/05-vessels.js', 'src/js/ui/08-actions.js'
    base = {'sti': {'S.boat', 'S.boat.fuel', 'S.money', 'S.gone'}, 'ord': {'fuel', 'money', 'boat', 'speed', 'gone'}}
    inb = lambda kind, n: n in base[kind]
    inh = lambda kind, n: n in base[kind] and n != 'S.gone'
    def bud(rows, added=None, removed=None, funcs=None): return budget(rows, added or {}, removed or {}, inb, inh, funcs)
    r523 = [(999, 999, 'docs/pr/fiks/2026-12-11-t1047/liggende.jpg'), (999, 999, 'docs/pr/fiks/2026-12-11-t1047/staaende.jpg'), (2, 1, core),
            (2, 0, 'src/js/ui/phone/07-patch.js'), (31, 0, 'tests/unit/blakveitesett.test.mjs')]
    b = bud(r523, {core: ['  if (S.boat.fuel < 0) S.boat.fuel = 0;', '  return speed;']}, {core: ['  return S.boat.fuel;']})
    eq('budsjett #523', (b['ok'], b['linjer'], b['filer']), (True, 3, 1))
    eq('budsjett 40 linjer', bud([(30, 10, core)])['ok'], True)
    eq('budsjett 41 linjer', bud([(31, 10, core)])['ok'], False)
    eq('budsjett 3 filer', bud([(1, 0, core), (1, 0, ui), (1, 0, 'src/styles.css'), (500, 0, 'tests/ny.py'), (9, 0, 'src/js/ui/phone/07-patch.js')])['ok'], True)
    eq('budsjett 4 filer', bud([(1, 0, core), (1, 0, ui), (1, 0, 'src/styles.css'), (1, 0, 'src/js/core/10-gear.js')])['ok'], False)
    eq('nytt toppnivånavn', bud([(1, 0, core)], {core: ['function nyHjelper(a){ return a; }']})['ok'], False)
    eq('nytt toppnivånavn const', bud([(1, 0, ui)], {ui: ['const A = 1, NY_B = 2;']})['nye_navn'], {ui: ['A', 'NY_B']})
    eq('nytt navn på window', bud([(1, 0, ui)], {ui: ['  window.nyTing = 1;']})['ok'], False)
    eq('endret linje er ikke et nytt navn', bud([(1, 1, core)], {core: ['function speedOf(v, w){']}, {core: ['function speedOf(v){']})['ok'], True)
    eq('innrykket er ikke toppnivå', bud([(1, 0, core)], {core: ['  const lokal = S.money;']})['ok'], True)
    eq('3D-motoren er ikke det delte skopet', bud([(1, 0, 'src/js/vessel3d.js')], {'src/js/vessel3d.js': ['function nyDel(){}']})['ok'], True)
    eq('nytt felt på S', bud([(1, 0, core)], {core: ['  S.nyttFelt = 1;']})['ok'], False)
    eq('nytt felt under S', bud([(1, 0, core)], {core: ["  x = S.boat.trim + S['boat']['fuel'];"]})['lagrede_felt'], [core + ': nytt felt i lagringen (S.boat.trim finnes ikke fra før)'])
    eq('ny egenskap', bud([(1, 0, core)], {core: ['  v.sistRettet = t;']})['ok'], False)
    eq('ny nøkkel', bud([(1, 0, core)], {core: ['  S.boat = {fuel: 1, nyNokkel: 2};']})['ok'], False)
    eq('kjent egenskap', bud([(1, 0, core)], {core: ['  v.fuel += 2; o = {money: 1};', '  // drivstoffet fylles']})['ok'], True)
    eq('et nytt felt i en kommentarlinje leses som kode (ingen linje hoppes over)', bud([(1, 0, core)], {core: ['  v.fuel += 2;', '  // v.ukjent = 1']})['ok'], False)
    eq('kode etter // i en tekst', bud([(1, 0, core)], {core: ["  x = 'a //'; v.ukjent = 1;"]})['ok'], False)
    eq('ny nøkkel på egen linje', bud([(1, 0, core)], {core: ['    heltNyNokkel: 2,']})['ok'], False)
    eq('function*', bud([(1, 0, core)], {core: ['function*nyGen(){}']})['nye_navn'], {core: ['nyGen']})
    eq('window ||=', bud([(1, 0, ui)], {ui: ['  window.nyTing ||= 1;']})['ok'], False)
    eq('S?.', bud([(1, 0, core)], {core: ['  x = S?.nyttFelt;']})['ok'], False)
    eq('patchnotat', bud([(1, 0, core), (12, 0, 'src/js/ui/phone/07-patch.js')])['linjer'], 1)
    eq('kode i patchnotatet', bud([(1, 0, core), (600, 0, 'src/js/ui/phone/07-patch.js')])['ok'], False)
    # steg 238: a patch note in a file of its own is text as the list is: free of the budget up to PATCH_MAX lines, lav, and no red test first
    nf = 'src/js/ui/phone/patch/rutefane-111226.json'
    eq('notatfil: utenfor budsjettet', bud([(1, 0, core), (5, 0, nf)])['linjer'], 1)
    eq('notatfil: mer enn et notat er kode', bud([(1, 0, core), (600, 0, nf)])['ok'], False)
    eq('notatfil: lav, og ren tekst', (classify([nf])['klasse'], classify([nf])['css_tekst'], classify([nf, 'src/styles.css'])['css_tekst']), (LAV, True, True))
    eq('notatfil: en annen fil i mappa er ikke et notat', (bool(BUDGET_FREE.match('src/js/ui/phone/patch/x.js')), bool(CSS_TEKST.match('src/js/ui/phone/patch/under/x.json'))), (False, False))
    eq('felt borte', bud([(0, 1, core)], {}, {core: ['  S.gone = 1;']})['ok'], False)
    eq('sletting', bud([(1, 0, core)], {core: ['  delete v.fuel;']})['ok'], False)
    eq('VKEYS', bud([(1, 1, core)], {core: ["const VKEYS = ['boat', 'money'];"]}, {core: ["const VKEYS = ['boat'];"]})['ok'], False)
    eq('localStorage', bud([(1, 0, ui)], {ui: ["  localStorage.setItem('x', '1');"]})['ok'], False)
    eq('i newState', bud([(1, 0, core)], {core: ['    fuel: 2,']}, funcs={core: [' function newState(){']})['ok'], False)
    eq('i en annen funksjon', bud([(1, 0, core)], {core: ['    fuel: 2,']}, funcs={core: [' function saveTheDay(){']})['ok'], True)
    for b in bad: print('FEIL ' + b)
    print('OK risiko selftest' if not bad else 'FEIL risiko selftest: %d' % len(bad))
    return 1 if bad else 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--base', default='origin/ccr-5e1ba2f4-pusvyd'); ap.add_argument('--head', default='HEAD')
    ap.add_argument('--files', nargs='*'); ap.add_argument('--json', action='store_true'); ap.add_argument('--selftest', action='store_true')
    a = ap.parse_args()
    if a.selftest: return selftest()
    r = classify(a.files) if a.files is not None else from_git(a.base, a.head)
    if a.json: print(json.dumps(r, ensure_ascii=False))
    else:
        print('risiko: %s%s%s' % (r['klasse'], ', bare stil og tekst' if r['css_tekst'] else '', '' if r['liten'] else ', for stor for en automatisk retting'))
        for w in r['grunner'][:20]: print('  %s: %s%s' % (w['fil'], w['hvorfor'], (' (%s)' % w['linje']) if w.get('linje') else ''))
    return 0


if __name__ == '__main__':
    try: sys.exit(main())
    except subprocess.CalledProcessError as e: print('FEIL i risiko.py:', e, e.stderr); sys.exit(2)
