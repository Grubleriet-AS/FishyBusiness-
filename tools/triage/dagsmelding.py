#!/usr/bin/env python3
"""The day's message to Jonas, and the count of the trial week (G5 of docs/planer/grunnmuren.md, steg 223, 11.12.2026).

Jonas 10.–11.12.2026: «Hele support-driften av dette spillet skal automatiseres uten at det trenger meg», and the plan's «Ferdig når»:
seven days in a row in which Driften runs without him, with five points that hold. This script makes one message each morning, with
no model: what went out to the players by itself in the last day, what was rolled back, what waits for him, why a release stands,
and the five points with the day's numbers and yes or no for each. What cannot be measured says «kan ikke måles: <why>», never yes.

«Went out to the players» is what reached detstorebla.no: a commit of main that «Appen på Hetzner» (deploy.yml) laid out there with
success in the window. A fix merged into the working branch has reached only test.detstorebla.no, and is not counted.

FS6 (steg 263): warnings come first, in both the report and the lines for the morning push. They do not change the trial week.
The watch reads aggregate counts through the feedback agent, GitHub, the lock and the queue. It never acts on an alert.

The five points (docs/planer/grunnmuren.md, «Ferdig når (hele planen)»), and where each number is from:
1. no cluster or report taken by an Opus agent again after a take that gave no PR and no closed case: the lock's history
   (tools/triage/laas.py, runs(); the outcome of each take is in it from G1)
2. fixes of risk lav and middels that reached detstorebla.no with no click, at least SNITT a day on average over the trial days: the
   runs of deploy.yml on main, the commits of main between them, each fix's pull request (label autofix, merged by the gate and not
   by a person) and the run of «Slipp» that moved main (started by the workflow, or by the routine in the night's window)
3. no roll-back has hit a save and no save is lost: the emergency brake (nodbrems.json), the canaries taken back (the issues
   kanari-tilbake) and the roll-outs to detstorebla.no that failed (the save gate is a step of each). The number of saves lost can
   not be read by a script yet, so the point never says yes: it says what was measured and what was not
4. no message from a player has stood more than 24 hours with no note and no answer: `uten_svar_24t` of list2 (G3)
5. Jonas has not had to step in: what a person (not a bot) merged, or marked jonas-har-sett, in the last day on a pull request with
   the label autofix that is not `hoy` (what is `hoy` is his by «Det Jonas beholder»). The sessions and the routine use Jonas' own
   GitHub account, so only what they never do (merge, jonas-har-sett) can be told from them; a fix written by hand cannot

The count: day N of 7 from the first day in which all five say yes and everything is in use (the switch «Automatiske svar» of G3 and
the switch KANARI of G4 on; that the trial on /auto/ works is point 2 itself). A point that breaks is named, and the count starts
again. The state is the branch auto/dagsmelding, one commit a day whose message is the day's line («dag <date> <json>»), the way
the lock keeps its history (tools/triage/laas.py): the routine can write it without touching src/, the working branch or the
database, it starts no roll-out (deploy.yml runs on main and the working branch only), and `git log` shows every day.

    python3 tools/triage/dagsmelding.py --out DIR [--send] [--bare-morgen]
        --send: the message to /admin (agent.py run, as the weekly report) and the day's line to the branch; once a day
        --bare-morgen: nothing outside the hour 07 Norwegian time (Driften runs every hour)
        without --send it reads only: nothing is sent and nothing is written but DIR/dagsmelding.md
    python3 tools/triage/dagsmelding.py --selftest
"""
import argparse, datetime, importlib.util, json, os, re, shutil, subprocess, sys, tempfile, time, urllib.error, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'regresjon'))
import saker
REPO = 'Grubleriet-AS/FishyBusiness-'
WORK = 'ccr-5e1ba2f4-pusvyd'
PROD = 'https://detstorebla.no/'
BRANCH = 'auto/dagsmelding'      # the state: one commit a day, never deleted
SNITT = 5                        # point 2: fixes a day on average (the plan's target for this step; 50 is the next plan)
UKE = 7
VIS = 8                          # the most lines of what waits (the message is short; the rest is a number)
TIME = 7                         # the hour (Norwegian time) Driften sends it
NATT = (3, 5)                    # the routine's release window (tools/release/slipp.py NIGHT)
MED_RESULTAT = ('pr', 'sak', 'rettet', 'onske')   # the outcomes of a take that are a PR or a closed case (laas.py UTFALL)
IKKE_RETTING = ('slipp', 'nodbrems', 'steg', 'notat')
LAGRING = re.compile(r'lagring|save_(put|get)', re.I)   # the game's own error texts about saving, in the error list
JA, NEI, UMALT = 'ja', 'nei', 'kan ikke måles'


def ts(s):
    return datetime.datetime.fromisoformat(s.replace('Z', '+00:00')).timestamp() if s else None


def dogn(sek):
    d = sek / 86400
    return ('%d timer' % round(sek / 3600)) if d < 1 else ('%.0f døgn' % d if d >= 10 else ('%.1f døgn' % d).replace('.', ','))


def flere(n, en, fl): return '%d %s' % (n, en if n == 1 else fl)


# ---------- the five points: each gives (answer, the line Jonas reads) ----------

def punkt1(runs, now, timer=24):
    """runs: laas.runs() of the last week, oldest first. A break: a take in the last day that started an agent, of something an
    earlier take (in the week) started an agent for and gave back with no PR and no closed case."""
    import laas
    fix = [r for r in runs if r['hvem'] in ('driften', 'feilretting') and (r['hva'].split() or [''])[0] not in IKKE_RETTING and laas.started(r)]
    i_dag = [r for r in fix if r['t'] >= now - timer * 3600]
    brudd = []
    for r in i_dag:
        for f in fix:
            if f is not r and f['hva'] == r['hva'] and f['t'] < r['t'] and f['slutt'] is not None and f['utfall'] not in MED_RESULTAT and r['hva'] not in brudd:
                brudd.append(r['hva'])
    med = sum(1 for r in i_dag if r['utfall'] in MED_RESULTAT)
    tall = '%s startet siste døgn, %d endte med en PR eller en lukket sak' % (flere(len(i_dag), 'agent', 'agenter'), med)
    if brudd: return NEI, 'tatt på nytt etter et tak uten resultat: %s (%s)' % (', '.join(brudd[:5]), tall)
    return JA, tall


def punkt2(ut, tidligere):
    """ut: the fixes that reached detstorebla.no with no click in the last day; tidligere: the same number for each day of the count
    so far. None: the roll-outs could not be read."""
    if ut is None: return UMALT, 'utrullingene til detstorebla.no kunne ikke leses fra GitHub'
    alle = list(tidligere) + [ut]
    snitt = sum(alle) / len(alle)
    tekst = '%s siste døgn%s (målet er %d)' % (flere(ut, 'retting', 'rettinger'), '' if len(alle) == 1 else ', snitt %s over %d døgn' % (('%.1f' % snitt).replace('.', ','), len(alle)), SNITT)
    return (JA if snitt >= SNITT else NEI), tekst


def lagringsrader(tech):
    # Include rare errors outside the top 40, using the same merge as the fix queue. Keep older message matches.
    from klynge import with_save
    return [e for e in with_save(tech.get('errors'), tech.get('save'))
            if e.get('src') == 'save' or LAGRING.search(e.get('msg') or '')]


def nye_feiltyper(dag, uke, since):
    """How many of the last day's kinds of fault (dag, rows of the error list) are new: not seen before `since` in the longer list
    (uke, the same list over more days, each row with its 'first'). A kind the longer list does not show (it is cut at the most
    frequent) counts as new: what cannot be told to be old, is not called old. Only the count leaves here, never a text."""
    def naar(e):
        try: return ts(e.get('first'))
        except (ValueError, TypeError, AttributeError): return None   # (a time that cannot be read: the kind counts as new)
    sett = {e.get('msg'): naar(e) for e in uke}
    return sum(1 for e in dag if not (sett.get(e.get('msg')) is not None and sett[e.get('msg')] < since))


def punkt3(tilbake, feilet, lagringsfeil, tapt=None, nye=None):
    """tilbake: the roll-backs of the last day (texts); feilet: roll-outs to detstorebla.no that failed; lagringsfeil: (kinds, times)
    of the save faults in the error list, or None; tapt: the number of saves lost, None while nothing can count it; nye: how many of
    those kinds are new the last day, or None.
    Jonas 11.12.2026 (choice A, with no counter of saves lost in the database): the point holds when nothing was rolled back, no
    roll-out to detstorebla.no failed (the save gate is a step in each) and the error list has no new kind of save fault. A list that
    cannot be read is never yes."""
    malt = '%s, %s til detstorebla.no feilet' % (flere(len(tilbake), 'tilbakerulling', 'tilbakerullinger') if tilbake else 'ingen tilbakerulling', flere(feilet, 'utrulling', 'utrullinger') if feilet else 'ingen utrulling')
    if lagringsfeil is not None: malt += ', feillista har %s med lagringen (%d ganger)' % (flere(lagringsfeil[0], 'feiltype', 'feiltyper'), lagringsfeil[1])
    if tapt is None:
        if lagringsfeil is None or nye is None: return UMALT, 'feiltypene med lagringen kunne ikke leses fra feillista. Målt: %s' % malt
        malt += ', %s' % ('%s av dem ny siste døgn' % nye if nye else 'ingen ny siste døgn')
        return (NEI if tilbake or feilet or nye else JA), malt + ' (tapte lagringer telles ikke; dette er målet)'
    if tapt or tilbake: return NEI, '%s tapt. %s' % (flere(tapt, 'lagring', 'lagringer'), malt)
    return JA, malt


def punkt4(auto):
    """auto: the block `auto` of list2 ({on, venter, uten_svar_24t}), or None while the function is not deployed."""
    if not isinstance(auto, dict) or auto.get('uten_svar_24t') is None: return UMALT, 'tallet kommer fra `list2`, som ikke svarer i produksjon ennå (G3 er ikke deployet)'
    n = int(auto['uten_svar_24t'])
    return (NEI if n else JA), '%s har stått over 24 timer uten notat og uten svar' % flere(n, 'melding', 'meldinger')


def punkt5(grep):
    """grep: what a person did in the last day on pull requests with the label autofix: [{nr, hva, klasse}], or None when the events
    could not be read. What is hoy is Jonas' own; the rest is the system needing him."""
    if grep is None: return UMALT, 'hendelsene på PR-ene kunne ikke leses fra GitHub'
    inn = [g for g in grep if g['klasse'] != 'hoy']
    egne = len(grep) - len(inn)
    hale = ' (%s med høy risiko, som er dine)' % flere(egne, 'PR', 'PR-er') if egne else ''
    if inn: return NEI, 'en person måtte %s%s' % ('; '.join('%s #%s (%s risiko)' % (g['hva'], g['nr'], 'middels' if g['klasse'] == 'middels' else 'lav') for g in inn[:5]), hale)
    return JA, 'ingen automatisk retting med lav eller middels risiko er flettet eller merket av en person%s' % hale


def mangler(auto, kanari):
    """What is not in use yet: the two switches. auto: the block of list2 or None; kanari: True, False or None (cannot be read)."""
    m = []
    if not isinstance(auto, dict): m.append('bryteren «Automatiske svar» kan ikke leses (G3 er ikke deployet)')
    elif not auto.get('on'): m.append('bryteren «Automatiske svar» står av')
    if kanari is None: m.append('bryteren KANARI kan ikke leses, og ingen kanari er sett på detstorebla.no')
    elif not kanari: m.append('bryteren KANARI står av')
    return m


# ---------- what reached detstorebla.no ----------

PR_I_TITTEL = re.compile(r'^Merge pull request #(\d+)\b|\(#(\d+)\)\s*$')


def pr_nr(subject):
    m = PR_I_TITTEL.search(subject or '')
    return int(m.group(1) or m.group(2)) if m else None


def utrullinger(runs, since):
    """runs: the runs of deploy.yml on main. -> (the ones that succeeded in the window, oldest first, each with `fra`: the commit
    detstorebla.no had before it, None when not known; the number that failed in the window)."""
    done = sorted([r for r in runs if r.get('status') == 'completed' and r.get('updated_at')], key=lambda r: r['updated_at'])
    ok = [r for r in done if r.get('conclusion') == 'success']
    out = []
    for i, r in enumerate(ok):
        if ts(r['updated_at']) >= since: out.append(dict(r, fra=ok[i - 1]['head_sha'] if i else None))
    return out, sum(1 for r in done if r.get('conclusion') == 'failure' and ts(r['updated_at']) >= since)


def slipp_for(deploy, slipps):
    """The run of «Slipp» that moved main for this roll-out: the newest one that succeeded, started before the roll-out and at most
    half an hour before it."""
    t = ts(deploy['created_at'])
    c = [s for s in slipps if s.get('conclusion') == 'success' and t - 1800 <= ts(s['created_at']) <= t + 60]
    return max(c, key=lambda s: s['created_at']) if c else None


def hvordan(slipp):
    """How main was moved: 'alene' (the workflow started it: a fix released alone), 'natt' (the routine, in the night's window),
    'hand' (a person, or a session asked to) or 'ukjent'."""
    if not slipp: return 'ukjent'
    if ((slipp.get('triggering_actor') or slipp.get('actor') or {}).get('type')) == 'Bot': return 'alene'
    from zoneinfo import ZoneInfo
    h = datetime.datetime.fromtimestamp(ts(slipp['created_at']), ZoneInfo('Europe/Oslo')).hour
    return 'natt' if NATT[0] <= h < NATT[1] else 'hand'


def uten_klikk(pr, klasse, mate):
    """Whether a fix that reached detstorebla.no counts for point 2, and why not."""
    if klasse == 'hoy': return False, 'høy risiko (din)'
    if (pr.get('merged_by') or {}).get('type') != 'Bot': return False, 'flettet av en person'
    if mate not in ('alene', 'natt'): return False, 'slippet ble startet for hånd' if mate == 'hand' else 'fant ikke hvem som startet slippet'
    return True, 'alene' if mate == 'alene' else 'med nattens slipp'


# ---------- the count ----------

def i_gar(dato): return (datetime.date.fromisoformat(dato) - datetime.timedelta(days=1)).isoformat()


def rekke(logg, dato):
    """The days of the count that still runs: the trailing lines with dag > 0, when the last one is yesterday's."""
    if not logg or logg[-1].get('dato') != i_gar(dato) or not logg[-1].get('dag'): return []
    out = []
    for e in reversed(logg):
        if not e.get('dag'): break
        out.append(e)
    return out[::-1]


def tell(logg, dato, svar, mangel, ut):
    """The day's line and the sentence about the trial week. logg: the earlier lines, oldest first; svar: the five answers; mangel:
    what is not in use (mangler()); ut: the day's number for point 2."""
    r = rekke(logg, dato)
    brudd = [i + 1 for i, s in enumerate(svar) if s == NEI]; umalt = [i + 1 for i, s in enumerate(svar) if s == UMALT]
    holder = not brudd and not umalt and not mangel
    e = {'dato': dato, 'dag': (r[-1]['dag'] + 1 if r else 1) if holder else 0, 'ut': ut, 'brudd': brudd, 'umalt': umalt}
    pkt = lambda L: 'punkt ' + (', '.join(map(str, L[:-1])) + ' og ' + str(L[-1]) if len(L) > 1 else str(L[0]))
    if holder:
        n = e['dag']
        txt = 'Prøveuka: dag %d av %d.' % (n, UKE) if n < UKE else 'Prøveuka er fullført: %d døgn på rad har alle fem punktene holdt.' % n
    else:
        hva = ([pkt(brudd) + ' holder ikke'] if brudd else []) + ([pkt(umalt) + ' kan ikke måles'] if umalt else []) + list(mangel)
        if r: txt = 'Prøveuka starter på nytt (den var på dag %d): %s.' % (r[-1]['dag'], '; '.join(hva))
        elif logg and logg[-1].get('dag') and logg[-1].get('dato') != dato: txt = 'Prøveuka starter på nytt: ingen dagsmelding i går. %s.' % '; '.join(hva).capitalize()
        else: txt = 'Prøveuka er ikke startet: %s.' % '; '.join(hva)
    return e, txt


# ---------- the message ----------

def regresjon_saker(issues):
    out = []
    for i in issues:
        d = saker.parse_issue(i)
        if not d or not isinstance(d.get('test'), str) or not saker.NAVN.fullmatch(d['test']): continue
        label = saker.miljo_merke(d['labels'])
        if label: out.append({'number': d['number'], 'test': d['test'], 'merke': label})
    return sorted(out, key=lambda i: i['number'])


# ---------- FS6: warnings, independent of the trial week's five answers ----------

def rapportering(window):
    """Only a measured, active window with error reports is evidence for FS5."""
    if not isinstance(window, dict) or any(type(window.get(k)) is not int or window[k] < 0 for k in ('sessions', 'errors')):
        return 'ukjent'
    if not window['sessions']: return 'uten-okter'
    return 'ok' if window['errors'] else 'stille'


def uavgjorte(issues, since, now, missing):
    # kanari.py numbers_lines: use the decision, not the later issue creation, update or a quoted client error.
    versions = set()
    for i in issues:
        if 'pull_request' in i: continue
        m = re.search(r'^- Kanarien (\S+) \(.*?\) ble rullet tilbake (\S+): `kunne ikke avgjøres:', i.get('body') or '', re.M)
        if not m: continue
        try: decision = ts(m[2])
        except (ValueError, OverflowError):
            missing.add('tidspunkt for kanariens avgjørelse')
            continue
        if since <= decision <= now: versions.add(m[1])
    return len(versions)


def gjentatte(runs, prs, since, now):
    from klynge import KLYNGE_REF
    # laas.runs joins renewals. A PR can exist even if the job died before giving back the lock.
    resolved, counts = {}, {}
    for p in prs:
        for key in KLYNGE_REF.findall((p.get('title') or '') + '\n' + (p.get('body') or '')):
            resolved[key] = max(resolved.get(key, 0), ts(p['created_at']))
    for r in runs:
        m = KLYNGE_REF.fullmatch(r['hva'])
        if not m or r['hvem'] not in ('driften', 'feilretting') or not since <= r['t'] <= now: continue
        key = m[1]
        if r['t'] <= resolved.get(key, 0): continue
        if r['utfall'] in ('pr', 'rettet'): counts[key] = 0
        else: counts[key] = counts.get(key, 0) + 1
    return ['klynge:%s (%d)' % (k, n) for k, n in sorted(counts.items()) if n >= 3]


def kroniske(issues, missing):
    out = []
    for i in issues:
        if not any((l.get('name') if isinstance(l, dict) else l) == saker.KRONISK for l in i.get('labels') or []): continue
        d = saker.parse_issue(i)
        if not d or not isinstance(d.get('test'), str) or not saker.NAVN.fullmatch(d['test']) or type(d.get('netter')) is not int:
            missing.add('kroniske tester (#%s)' % i['number'])
            continue
        # The third failing night is the first with the label. Count tested nights, not calendar days.
        nights = d['netter'] - saker.KRONISK_N + 1
        if nights > 14: out.append('%s (#%d, %d netter)' % (d['test'], d['number'], nights))
    return out


def varsler(now, window, canaries, runs, prs, issues, branches, mangler=()):
    missing = set(mangler)
    since = now - 7 * 86400
    lines = []
    def warn(text): lines.append('**Varsel** ' + text)
    def show(title, items):
        if items:
            rest = ' og %d til' % (len(items) - VIS) if len(items) > VIS else ''
            warn(title + ' ' + ', '.join(items[:VIS]) + rest + '.')
    state = rapportering(window)
    if state == 'ukjent': warn('Rapporteringen kan ikke måles for de siste seks timene.')
    if state == 'stille': warn('Feillista har ingen nye rader på seks timer med %s.' % flere(window['sessions'], 'økt', 'økter'))
    if canaries is not None:
        n = uavgjorte(canaries, since, now, missing)
        if n > 1: warn('%d kanarier ble rullet tilbake siste sju døgn fordi de ikke kunne avgjøres.' % n)
    if runs is not None and prs is not None:
        clusters = gjentatte(runs, prs, since, now)
        show('%s er tatt minst tre ganger uten PR eller retting siste sju døgn.' % flere(len(clusters), 'klynge', 'klynger'), clusters)
    if issues is not None:
        tests = kroniske(issues, missing)
        show('%s har vært kronisk%s i mer enn 14 netter.' % (flere(len(tests), 'test', 'tester'), 'e' if len(tests) != 1 else ''), tests)
    stale = sorted(b for b, t in branches.items() if t <= now - 3 * 86400)
    show('%s har stått uten ny commit i tre døgn.' % flere(len(stale), 'gren', 'grener'), stale)
    if missing: warn('Dette kan ikke måles nå (' + ', '.join(sorted(missing)) + ').')
    return lines


def ko_grener(text):
    section = text.split('## Øktene som kjører\n', 1)[1].split('\n## ', 1)[0]
    return set(re.findall(r'^- `([A-Za-z0-9_./-]+)`', section, re.M))


def grenaktivitet(now, feil):
    # A recent registration on an old branch is not stale. Compare branch names, not the entire line
    # (other sessions may append notes to the row). Read remote tips, never a stale local checkout.
    from urllib.parse import quote
    path = 'docs/planer/koen.md'
    ref = 'origin/' + WORK
    before = git(ROOT, 'rev-list', '--first-parent', '-1', '--before=%d' % (now - 3 * 86400), ref).stdout.strip()
    if before:
        old = git(ROOT, 'show', before + ':' + path).stdout
    else:
        # A shallow checkout may not reach three days back. Ask for the queue at the cutoff.
        import base64
        cutoff = datetime.datetime.fromtimestamp(now - 3 * 86400, datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
        commits = gh('repos/%s/commits?sha=%s&path=%s&until=%s&per_page=1' % (REPO, WORK, path, cutoff))
        old = base64.b64decode(gh('repos/%s/contents/%s?ref=%s' % (REPO, path, commits[0]['sha']))['content']).decode()
    out = {}
    for b in ko_grener(git(ROOT, 'show', ref + ':' + path).stdout) & ko_grener(old):
        try:
            head = gh('repos/%s/commits/%s' % (REPO, quote(b, safe='')))
            date = head['commit']['committer']['date']
            if not date: raise ValueError('tom dato')
            out[b] = ts(date)
        except (RuntimeError, OSError, subprocess.TimeoutExpired, KeyError, TypeError, ValueError):
            feil.append('siste commit på ' + b)
    return out


def les_vakt(agent, now, runs, issues):
    import laas
    missing = []
    def read(name, fn):
        try: return fn()
        except (SystemExit, RuntimeError, OSError, subprocess.TimeoutExpired, KeyError, IndexError, TypeError, ValueError):
            missing.append(name)
            return None

    def recent(path):
        # Created newest first. Include closed PRs/issues, and stop only after the entire week.
        rows = []
        for row in saker.sider('repos/%s/%s&sort=created&direction=desc' % (REPO, path)):
            if ts(row['created_at']) < now - 7 * 86400: break
            rows.append(row)
        return rows

    try: window = agent.call('watch')
    except (SystemExit, OSError, ValueError, AttributeError): window = None
    if issues is None: missing.append('kroniske tester')
    if not runs and not laas.head(ROOT, 'origin'): missing.append('låshistorikk')
    canaries = read('kanarier', lambda: recent('issues?labels=kanari-tilbake&state=all'))
    # Check PR titles and bodies only if a cluster has reached the threshold in the lock.
    prs = read('PR-er for klyngene', lambda: recent('pulls?state=all')) if gjentatte(runs, [], now - 7 * 86400, now) else []
    branches = read('øktene i køen', lambda: grenaktivitet(now, missing))
    return dict(now=now, window=window, canaries=canaries, runs=runs, prs=prs, issues=issues, branches=branches or {}, mangler=missing)


def render(d):
    """d: {dato, venter_pr: [{number, title, alder}], venter_sak: [...], staar: [lines], ut: [{nr, tittel, klasse, nar, teller, hvorfor}],
    tilbake: [texts], punkter: [(answer, text)] * 5, uke: text}. -> (the message in Markdown, its top lines for the push)."""
    v = sorted(d['venter_pr'] + d['venter_sak'], key=lambda x: -x['alder'])
    if v: top = ['**Venter på deg: %s%s, den eldste i %s.**' % (flere(len(d['venter_pr']), 'PR', 'PR-er'), ' og ' + flere(len(d['venter_sak']), 'sak', 'saker') if d['venter_sak'] else '', dogn(v[0]['alder']))]
    else: top = ['**Ingenting venter på deg.**']
    top += d['staar']
    reg = d.get('regresjon') or []
    if reg: top.append('Testmiljø, pakker eller tidsavbrudd: %s i regresjonen.' % flere(len(reg), 'åpen sak', 'åpne saker'))
    talt = [u for u in d['ut'] if u['teller']]
    top.append('Ut til spillerne av seg selv siste døgn: %s. Rullet tilbake: %d.' % (flere(len(talt), 'retting', 'rettinger'), len(d['tilbake'])))
    top.append(d['uke'])
    if d.get('vakt'): top = varsler(**d['vakt']) + top
    L = ['# Dagsmelding %s' % d['dato'], ''] + top + ['']
    if v:
        L += ['## Venter på deg, eldste først', '']
        L += ['- %s #%s %s (%s)' % ('PR' if x in d['venter_pr'] else 'Sak', x['number'], x['title'][:90], dogn(x['alder'])) for x in v[:VIS]]
        if len(v) > VIS: L.append('- … og %d til (alle har merkelappen `venter-pa-jonas` eller `trenger-jonas` på GitHub).' % (len(v) - VIS))
        L.append('')
    if reg:
        L += ['## Testmiljø, pakker og tidsavbrudd', ''] + [
            '- `%s` · `%s` · [#%s](https://github.com/%s/issues/%s)' % (x['test'], x['merke'], x['number'], REPO, x['number'])
            for x in reg] + ['']
    L += ['## Gikk ut til spillerne (detstorebla.no) siste døgn', '']
    L += ['- #%s %s: %s risiko, %s, %s' % (u['nr'], u['tittel'][:80], {'hoy': 'høy'}.get(u['klasse'], u['klasse']), u['nar'], u['hvorfor'] if u['teller'] else 'telles ikke: ' + u['hvorfor']) for u in d['ut']] or ['Ingen rettinger.']
    L += ['', '## Rullet tilbake', ''] + (['- ' + t for t in d['tilbake']] or ['Ingenting.'])
    navn = ['Ingen feil tatt to ganger uten resultat', 'Minst %d rettinger i døgnet ut til spillerne uten klikk' % SNITT, 'Ingen lagring rammet eller tapt',
            'Ingen spillermelding uten svar i over 24 timer', 'Du har ikke måttet gripe inn']
    L += ['', '## De fem punktene', '']
    L += ['%d. **%s: %s.** %s.' % (i + 1, navn[i], s.upper() if s != UMALT else s, t[0].upper() + t[1:]) for i, (s, t) in enumerate(d['punkter'])]
    L += ['', '---', '_Driften (`tools/triage/dagsmelding.py`), uten modell_']
    return '\n'.join(L) + '\n', top


# ---------- the state: the branch auto/dagsmelding ----------

def git(cwd, *a):
    return subprocess.run(['git'] + list(a), cwd=cwd, capture_output=True, text=True)


def les_logg(cwd, remote='origin', n=30):
    """(the lines, oldest first; the branch's head or None)."""
    if git(cwd, 'fetch', '-q', remote, '+refs/heads/%s:refs/dagsmelding/logg' % BRANCH).returncode: return [], None
    out = []
    for s in git(cwd, 'log', '-%d' % n, '--format=%s', 'refs/dagsmelding/logg').stdout.splitlines():
        p = s.split(' ', 2)
        if len(p) == 3 and p[0] == 'dag':
            try: out.append(json.loads(p[2]))
            except ValueError: pass
    return out[::-1], git(cwd, 'rev-parse', 'refs/dagsmelding/logg').stdout.strip()


def skriv_logg(cwd, e, head, remote='origin'):
    """One commit on top of the branch (on the working branch's head the first time): no file changed, the line in the message."""
    if head is None:
        if git(cwd, 'fetch', '-q', remote, '+refs/heads/%s:refs/dagsmelding/base' % WORK).returncode: return False
        head = git(cwd, 'rev-parse', 'refs/dagsmelding/base').stdout.strip()
    tree = git(cwd, 'rev-parse', head + '^{tree}').stdout.strip()
    c = git(cwd, '-c', 'user.name=dagsmelding', '-c', 'user.email=dagsmelding@detstorebla.no', 'commit-tree', tree, '-p', head, '-m', 'dag %s %s' % (e['dato'], json.dumps(e, ensure_ascii=False, sort_keys=True)))
    return c.returncode == 0 and git(cwd, 'push', '-q', remote, '%s:refs/heads/%s' % (c.stdout.strip(), BRANCH)).returncode == 0   # (never forced)


# ---------- the real numbers ----------

def gh(path):
    p = subprocess.run(['gh', 'api', path], capture_output=True, text=True, timeout=90)
    if p.returncode: raise RuntimeError('gh api %s: %s' % (path, (p.stderr or p.stdout).strip()[:200]))
    return json.loads(p.stdout)


def hent(url):
    """The JSON at a URL, {} when the file is not there, None when it cannot be read."""
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'dagsmelding.py'}), timeout=20) as r:
            t = r.read().decode('utf-8', 'replace').strip()
            return json.loads(t) if t.startswith('{') else {}
    except urllib.error.HTTPError as e: return {} if e.code == 404 else None
    except Exception: return None


def kjor(*a):
    p = subprocess.run([sys.executable] + list(a), cwd=ROOT, capture_output=True, text=True, timeout=300)
    return [l for l in p.stdout.splitlines() if l.strip()]


def les_ut(since, feil):
    """([the fixes that reached detstorebla.no in the window], the roll-outs that failed), (None, 0) when GitHub does not answer."""
    import laas
    sp = importlib.util.spec_from_file_location('risiko', os.path.join(ROOT, 'tools', 'ci', 'risiko.py')); risiko = importlib.util.module_from_spec(sp); sp.loader.exec_module(risiko)
    try:
        dep = gh('repos/%s/actions/workflows/deploy.yml/runs?branch=main&per_page=40' % REPO).get('workflow_runs') or []
        sl = gh('repos/%s/actions/workflows/slipp.yml/runs?per_page=40' % REPO).get('workflow_runs') or []
    except Exception as e: feil.append('utrullingene: %s' % e); return None, 0
    laas.git(ROOT, 'fetch', '-q', 'origin', 'main')
    ok, feilet = utrullinger(dep, since)
    from zoneinfo import ZoneInfo
    out = []; sett = set()
    for r in ok:
        if not r['fra'] or r['fra'] == r['head_sha']: continue
        mate = hvordan(slipp_for(r, sl))
        nar = datetime.datetime.fromtimestamp(ts(r['updated_at']), ZoneInfo('Europe/Oslo')).strftime('%d.%m. kl. %H.%M')
        for l in laas.git(ROOT, 'log', '--format=%H\x01%s', '%s..%s' % (r['fra'], r['head_sha'])).stdout.splitlines():
            sha, _, sub = l.partition('\x01'); n = pr_nr(sub)
            if not n or n in sett: continue
            sett.add(n)
            try: pr = gh('repos/%s/pulls/%d' % (REPO, n))
            except Exception as e:
                if 'Not Found' not in str(e): feil.append('PR #%d: %s' % (n, e))   # (a «(#N)» that names an issue, not a pull request)
                continue
            if 'autofix' not in [x['name'] for x in pr.get('labels') or []]: continue
            try: klasse = risiko.from_git(sha + '^', sha)['klasse']
            except Exception: klasse = risiko.classify([f['filename'] for f in gh('repos/%s/pulls/%d/files?per_page=100' % (REPO, n))])['klasse']
            teller, hvorfor = uten_klikk(pr, klasse, mate)
            out.append({'nr': n, 'tittel': pr.get('title') or '', 'klasse': klasse, 'nar': nar, 'teller': teller, 'hvorfor': hvorfor})
    return out, feilet


def les_grep(since, feil):
    """What a person merged or marked jonas-har-sett in the window, on pull requests with the label autofix."""
    sp = importlib.util.spec_from_file_location('risiko', os.path.join(ROOT, 'tools', 'ci', 'risiko.py')); risiko = importlib.util.module_from_spec(sp); sp.loader.exec_module(risiko)
    out = []; sett = set()
    try:
        for page in (1, 2, 3):
            ev = gh('repos/%s/issues/events?per_page=100&page=%d' % (REPO, page))
            for e in ev:
                if ts(e['created_at']) < since or (e.get('actor') or {}).get('type') != 'User': continue
                hva = 'flette' if e['event'] == 'merged' else 'merke' if e['event'] == 'labeled' and (e.get('label') or {}).get('name') == 'jonas-har-sett' else ''
                i = e.get('issue') or {}; n = i.get('number')
                if not hva or (n, hva) in sett or 'autofix' not in [x['name'] for x in i.get('labels') or []]: continue
                sett.add((n, hva))
                out.append({'nr': n, 'hva': hva, 'klasse': risiko.classify([f['filename'] for f in gh('repos/%s/pulls/%d/files?per_page=100' % (REPO, n))])['klasse']})
            if not ev or ts(ev[-1]['created_at']) < since: break
    except Exception as e: feil.append('hendelsene: %s' % e); return None
    return out


def real(a):
    import laas
    from zoneinfo import ZoneInfo
    now = time.time(); oslo = datetime.datetime.fromtimestamp(now, ZoneInfo('Europe/Oslo')); dato = oslo.date().isoformat()
    if a.bare_morgen and oslo.hour != TIME: print('IKKE MORGEN'); return 0
    logg, head = les_logg(ROOT)
    if a.send and logg and logg[-1].get('dato') == dato: print('ALT SENDT I DAG'); return 0
    sp = importlib.util.spec_from_file_location('agent', os.path.join(ROOT, 'tools', 'feedback', 'agent.py')); agent = importlib.util.module_from_spec(sp); sp.loader.exec_module(agent)
    since = now - 86400; feil = []
    # what waits for Jonas
    alder = lambda x: now - ts(x['created_at'])
    try:
        prs = [p for page in (1, 2) for p in gh('repos/%s/pulls?state=open&per_page=100&page=%d' % (REPO, page))]
        venter_pr = [{'number': p['number'], 'title': p['title'], 'alder': alder(p)} for p in prs if any(l['name'] == 'venter-pa-jonas' for l in p.get('labels') or [])]
        venter_sak = [{'number': i['number'], 'title': i['title'], 'alder': alder(i)} for i in gh('repos/%s/issues?state=open&labels=trenger-jonas&per_page=100' % REPO) if not i.get('pull_request')]
    except Exception as e: feil.append('det som venter: %s' % e); venter_pr, venter_sak = [], []
    try: issues = saker.hent_regresjon(); reg = regresjon_saker(issues)
    except (RuntimeError, OSError, ValueError) as e: feil.append('regresjonssakene: %s' % e); reg = []; issues = None
    staar = [l for l in kjor('tools/release/slipp.py', '--staar') if not l.startswith('SLIPPET STÅR IKKE')]
    if staar and not staar[0].startswith('SLIPPET STÅR'): feil.append('slipp.py --staar: ' + staar[0][:120]); staar = []
    # what was rolled back: the canaries (the script's own lines) and the emergency brake
    tilbake = [l for l in kjor('tools/release/kanari.py', 'dagslinje') if l.startswith('Kanarien rullet tilbake')]
    nb = hent(PROD + 'nodbrems.json?t=%d' % now)
    if nb is None: feil.append('nodbrems.json svarte ikke')
    elif nb: tilbake.append('Nødbremsen står%s: detstorebla.no er rullet tilbake, og automatiske slipp er sperret til du slipper selv.' % (' (fra %s)' % nb['at'][:16].replace('T', ' ') if nb.get('at') else ''))
    # the five points
    runs = laas.runs(ROOT, 'origin', 24 * 7, now)
    vakt = les_vakt(agent, now, runs, issues)
    ut, feilet = les_ut(since, feil)
    try:
        err = lagringsrader(agent.tech_list(1) or {})
        lagringsfeil = (len(err), sum(int(e.get('n') or 0) for e in err))
        # (new the last day: against the same list over eight days, so a fault that has stood for a week is not counted as the day's)
        # (the list is cut at the 40 most frequent kinds: a kind the eight days do not show is looked for in three, where fewer kinds compete)
        uke = lagringsrader(agent.tech_list(8) or {}) if err else []
        if err and {e.get('msg') for e in err} - {e.get('msg') for e in uke}:
            uke = uke + [e for e in lagringsrader(agent.tech_list(3) or {}) if e.get('msg') not in {u.get('msg') for u in uke}]
        nye = nye_feiltyper(err, uke, since) if err else 0
    except SystemExit as e: lagringsfeil = None; nye = None; feil.append('feillista: %s' % str(e)[:120])
    try: auto = (agent.call('list2', lim=1) or {}).get('auto')        # (only the block of numbers is read; the rows are never kept)
    except SystemExit: auto = None
    kn = hent(PROD + 'kanari.json?t=%d' % now)
    kanari = True if kn and kn.get('status') else None              # (the file is there only while or right after a canary: the switch is in use)
    try: kanari = (gh('repos/%s/actions/variables/KANARI' % REPO).get('value') or '').strip().lower() == 'on'
    except Exception: pass                                           # (the variable cannot be read from every session: then the server's file decides)
    talt = None if ut is None else sum(1 for u in ut if u['teller'])
    punkter = [punkt1(runs, now), punkt2(talt, [e.get('ut') or 0 for e in rekke(logg, dato)]), punkt3(tilbake, feilet, lagringsfeil, nye=nye), punkt4(auto), punkt5(les_grep(since, feil))]
    e, uke = tell(logg, dato, [p[0] for p in punkter], mangler(auto, kanari), talt)
    body, top = render({'dato': oslo.strftime('%d.%m.%Y'), 'venter_pr': venter_pr, 'venter_sak': venter_sak, 'staar': staar, 'ut': ut or [],
                        'tilbake': tilbake, 'punkter': punkter, 'uke': uke, 'regresjon': reg, 'vakt': vakt})
    if feil: body += '\nKunne ikke leses: ' + '; '.join(feil) + '\n'
    os.makedirs(a.out, exist_ok=True); path = os.path.join(a.out, 'dagsmelding.md'); open(path, 'w', encoding='utf-8').write(body)
    if a.send:
        print('rapport', agent.call('run', report=body, prs=[], n=0))
        print('LOGG ' + ('skrevet' if skriv_logg(ROOT, e, head) else 'FEIL: dagens linje ble ikke skrevet til %s' % BRANCH))
    print('\n'.join(top)); print('DAGSMELDING ' + path)
    return 0


# ---------- the checks ----------

def selftest():
    import laas
    bad = []
    def eq(what, got, want):
        if got != want: bad.append('%s: %r, ventet %r' % (what, got, want))
    N = 1_800_000_000; H = 3600
    tak = lambda t, hva, sek, utfall='', hvem='driften': {'t': N - t * H, 'hvem': hvem, 'hva': hva, 'slutt': N - t * H + sek, 'sek': sek, 'utfall': utfall, 'rest': []}
    # 1: the loop of 10.–11.12.2026 (#989 taken again after a take with no outcome) is a break; a take again after a PR is not
    eq('1: tatt på nytt uten resultat', punkt1([tak(30, '#989', 300), tak(5, '#989', 400, 'pr')], N)[0], NEI)
    eq('1: nevner id-en', '#989' in punkt1([tak(30, '#989', 300), tak(5, '#989', 400)], N)[1], True)
    eq('1: på nytt etter en PR er lov', punkt1([tak(30, '#989', 300, 'pr'), tak(5, '#989', 400, 'pr')], N), (JA, '1 agent startet siste døgn, 1 endte med en PR eller en lukket sak'))
    eq('1: et tak på 13 s uten utfall startet ingen agent', punkt1([tak(30, '#989', 13), tak(5, '#989', 400, 'sak')], N)[0], JA)
    eq('1: begge gamle: ikke dagens brudd', punkt1([tak(60, '#989', 300), tak(40, '#989', 400)], N)[0], JA)
    eq('1: slippet og stegene er ikke rettinger', punkt1([tak(30, 'slipp', 300), tak(5, 'slipp', 400), tak(29, 'steg 12', 900), tak(4, 'steg 12', 900)], N)[0], JA)
    # 2: the average over the days of the count
    eq('2: fem i dag', punkt2(5, [])[0], JA); eq('2: fire i dag', punkt2(4, [])[0], NEI)
    eq('2: snittet over uka', (punkt2(2, [8, 6])[0], punkt2(2, [5, 5])[0]), (JA, NEI))
    eq('2: kan ikke leses er aldri ja', punkt2(None, [9, 9])[0], UMALT)
    # 3: never yes while nothing counts the saves lost
    # (Jonas 11.12.2026, choice A: with no counter of saves lost, the day holds when nothing was rolled back, no roll-out to
    # detstorebla.no failed and the error list has no new kind of save fault; what cannot be read is never yes)
    backup = {'src': 'save', 'msg': 'BACKUP_UPLOAD_FAILED: kopien kunne ikke sendes'}
    rare = {'src': 'save', 'msg': 'SAVE_FETCH_FAILED: spillet kunne ikke hentes fra kontoen'}
    old = {'src': 'console', 'msg': 'save_put 400'}
    eq('3: save source, rare saves, no duplicates, old messages', lagringsrader({
        'errors': [old, backup, {'src': 'promise', 'msg': 'NS_ERROR_FAILURE: failed'}], 'save': [backup, rare]}), [old, backup, rare])
    eq('3: uten teller, alt rolig', punkt3([], 0, (2, 9), nye=0)[0], JA)
    eq('3: uten teller, en ny feiltype med lagringen', punkt3([], 0, (1, 3), nye=1)[0], NEI)
    eq('3: uten teller, en tilbakerulling eller en feilet utrulling', (punkt3(['x'], 0, (0, 0), nye=0)[0], punkt3([], 1, (0, 0), nye=0)[0]), (NEI, NEI))
    eq('3: feillista kan ikke leses er aldri ja', (punkt3([], 0, None, nye=0)[0], punkt3([], 0, (0, 0))[0]), (UMALT, UMALT))
    uke = [{'msg': 'gammel lagring', 'first': '2026-12-05T08:00:00+00:00'}, {'msg': 'ny lagring', 'first': '2026-12-11T09:00:00.5+00:00'}]
    eq('3: en feiltype sett før siste døgn er ikke ny', nye_feiltyper([{'msg': 'gammel lagring'}], uke, ts('2026-12-10T12:00:00Z')), 0)
    eq('3: en feiltype først sett siste døgn er ny', nye_feiltyper([{'msg': 'ny lagring'}, {'msg': 'gammel lagring'}], uke, ts('2026-12-10T12:00:00Z')), 1)
    eq('3: en tid som ikke kan leses, regnes som ny', nye_feiltyper([{'msg': 'a'}], [{'msg': 'a', 'first': 'i går'}], 0), 1)
    eq('3: en feiltype uka ikke viser (lista er kuttet), regnes som ny', nye_feiltyper([{'msg': 'utenfor lista'}], uke, ts('2026-12-10T12:00:00Z')), 1)
    eq('3: sier hva som er målt', 'ingen tilbakerulling, ingen utrulling til detstorebla.no feilet' in punkt3([], 0, None)[1], True)
    eq('3: med teller', (punkt3([], 0, None, tapt=0)[0], punkt3([], 0, None, tapt=2)[0], punkt3(['x'], 0, None, tapt=0)[0]), (JA, NEI, NEI))
    # 4
    eq('4: list2 ikke deployet', punkt4(None)[0], UMALT)
    eq('4: tallet', (punkt4({'on': True, 'uten_svar_24t': 0})[0], punkt4({'on': True, 'uten_svar_24t': 3}), punkt4({'on': True})[0]), (JA, (NEI, '3 meldinger har stått over 24 timer uten notat og uten svar'), UMALT))
    # 5: what is hoy is his own; a lav or middels fix a person had to merge is the system needing him
    eq('5: ingenting', punkt5([])[0], JA); eq('5: kan ikke leses', punkt5(None)[0], UMALT)
    eq('5: bare høy', punkt5([{'nr': 468, 'hva': 'flette', 'klasse': 'hoy'}])[0], JA)
    eq('5: en middels flettet for hånd', punkt5([{'nr': 523, 'hva': 'flette', 'klasse': 'middels'}, {'nr': 468, 'hva': 'flette', 'klasse': 'hoy'}]),
       (NEI, 'en person måtte flette #523 (middels risiko) (1 PR med høy risiko, som er dine)'))
    # the switches
    eq('i bruk', mangler({'on': True}, True), [])
    eq('ikke i bruk', [len(mangler(None, None)), len(mangler({'on': False}, False)), len(mangler({'on': True}, None))], [2, 2, 1])
    # what reached detstorebla.no: the roll-outs on main, never a merge into the working branch
    run = lambda sha, t, c='success': {'status': 'completed', 'conclusion': c, 'head_sha': sha, 'created_at': t, 'updated_at': t}
    dep = [run('c', '2026-12-11T09:31:13Z'), run('x', '2026-12-10T21:25:35Z', 'failure'), run('b', '2026-12-10T12:04:58Z'), run('a', '2026-12-09T09:00:00Z')]
    ok, feilet = utrullinger(dep, ts('2026-12-10T10:00:00Z'))
    eq('utrullingene i vinduet, eldste først, med forrige commit', ([(r['fra'], r['head_sha']) for r in ok], feilet), ([('a', 'b'), ('b', 'c')], 1))
    eq('ingen utrulling i vinduet', utrullinger(dep, ts('2026-12-11T10:00:00Z')), ([], 0))
    eq('PR-en i tittelen', [pr_nr(s) for s in ('Merge pull request #524 from Grubleriet-AS/fix/x', 'VHF: et nei er ingen feil (#522)', 'Køen: steg 221 flettet (PR #531)', 'Rettet #989 i kartet')], [524, 522, None, None])
    sl = lambda t, typ, c='success': {'conclusion': c, 'created_at': t, 'actor': {'type': typ}}
    S = [sl('2026-12-11T09:06:47Z', 'User'), sl('2026-12-11T02:20:40Z', 'Bot'), sl('2026-12-11T03:30:00Z', 'User'), sl('2026-12-11T03:40:00Z', 'User', 'failure')]
    eq('slippet for utrullingen', slipp_for({'created_at': '2026-12-11T09:07:37Z'}, S), S[0])
    eq('ingen slipp like før', slipp_for({'created_at': '2026-12-11T12:00:00Z'}, S), None)
    eq('hvem flyttet main', [hvordan(S[0]), hvordan(S[1]), hvordan(S[2]), hvordan(None)], ['hand', 'alene', 'natt', 'ukjent'])
    bot, person = {'merged_by': {'type': 'Bot'}}, {'merged_by': {'type': 'User'}}
    eq('uten klikk', [uten_klikk(bot, 'lav', 'alene')[0], uten_klikk(bot, 'middels', 'natt')[0], uten_klikk(person, 'lav', 'alene')[0], uten_klikk(bot, 'hoy', 'alene')[0], uten_klikk(bot, 'lav', 'hand')[0], uten_klikk(bot, 'lav', 'ukjent')[0]],
       [True, True, False, False, False, False])
    # the count: starts on the first day all five hold and all is in use, goes on day by day, and starts again on a break
    J = [JA] * 5; logg = []
    e, t = tell(logg, '2026-12-14', J, [], 6); eq('dag 1', (e['dag'], t), (1, 'Prøveuka: dag 1 av 7.')); logg.append(e)
    e, t = tell(logg, '2026-12-15', J, [], 5); eq('dag 2', e['dag'], 2); logg.append(e)
    eq('tallene for snittet', [x['ut'] for x in rekke(logg, '2026-12-16')], [6, 5])
    e3, t = tell(logg, '2026-12-16', [JA, NEI, JA, JA, JA], [], 1)
    eq('et brudd nevnes, og tellingen starter på nytt', (e3['dag'], e3['brudd'], t), (0, [2], 'Prøveuka starter på nytt (den var på dag 2): punkt 2 holder ikke.'))
    e, t = tell(logg + [e3], '2026-12-17', J, [], 7); eq('dag 1 igjen etter bruddet', e['dag'], 1)
    e, t = tell(logg, '2026-12-17', J, [], 7); eq('en dag uten melding bryter rekka', e['dag'], 1)
    e, t = tell(logg, '2026-12-16', [JA, JA, UMALT, JA, JA], [], 7); eq('kan ikke måles er ikke ja', (e['dag'], e['umalt'], 'punkt 3 kan ikke måles' in t), (0, [3], True))
    e, t = tell([], '2026-12-12', [JA, NEI, UMALT, UMALT, JA], ['bryteren KANARI står av'], 0)
    eq('ikke startet: alt som mangler', t, 'Prøveuka er ikke startet: punkt 2 holder ikke; punkt 3 og 4 kan ikke måles; bryteren KANARI står av.')
    e, t = tell([], '2026-12-12', J, ['bryteren KANARI står av'], 9); eq('alle fem holder, men ikke alt er i bruk', e['dag'], 0)
    for i in range(3, 8): e, t = tell(logg, '2026-12-%d' % (13 + i), J, [], 5); logg.append(e)
    eq('dag 7', (e['dag'], t), (7, 'Prøveuka er fullført: 7 døgn på rad har alle fem punktene holdt.'))
    # the message: what Jonas must do first, short, and nothing said as yes that was not measured
    P = [(JA, '3 agenter startet siste døgn, 3 endte med en PR eller en lukket sak'), punkt2(1, []), punkt3([], 0, (2, 14)), punkt4(None), punkt5([])]
    d = {'dato': '12.12.2026', 'venter_pr': [{'number': 530, 'title': 'Kartet: x', 'alder': 20 * H}, {'number': 494, 'title': 'Havna: y', 'alder': 4.2 * 86400}], 'venter_sak': [{'number': 124, 'title': 'Trenger Jonas: klynge:3d38e0da', 'alder': 2 * 86400}],
         'staar': [], 'ut': [{'nr': 522, 'tittel': 'VHF: z', 'klasse': 'lav', 'nar': '11.12. kl. 03.41', 'teller': True, 'hvorfor': 'alene'}, {'nr': 523, 'tittel': 'Kart: w', 'klasse': 'middels', 'nar': '11.12. kl. 10.31', 'teller': False, 'hvorfor': 'flettet av en person'}],
         'tilbake': [], 'punkter': P, 'uke': 'Prøveuka er ikke startet: punkt 2 holder ikke.'}
    body, top = render(d)
    # FS6: exercise both outputs with the actual issue formats, one alarm at a time.
    stamp = lambda t: datetime.datetime.fromtimestamp(t, datetime.timezone.utc).isoformat()
    def canary(v, hours, reason='kunne ikke avgjøres: 0 økter på 150 min (trenger 60)'):
        return {'body': '- Kanarien %s (50.0 %% av spillerne, fra x) ble rullet tilbake %s: `%s`\n' %
                (v, stamp(N - hours * H), reason), 'created_at': stamp(N), 'state': 'closed'}
    def chronic(n, labels=('kronisk',)):
        return {'number': 45, 'body': '<!-- regresjon {"test":"trip2","netter":%s} -->' % n, 'labels': labels}
    key = 'klynge:a0123456'
    attempts = [tak(h, key, 200, 'sak') for h in (168, 50, 3)]
    base = dict(now=N, window={'errors': 1, 'sessions': 2}, canaries=[], runs=[], prs=[], issues=[], branches={})
    def check(title, match, **kw):
        msg, lines = render(dict(d, vakt=dict(base, **kw)))
        if match:
            eq('FS6 ' + title, match in lines[0] and msg.splitlines()[2] == lines[0], True)
        else: eq('FS6 stille ' + title, lines, top)
    check('seks timer', 'Feillista', window={'errors': 0, 'sessions': 1})
    check('ingen økter', '', window={'errors': 0, 'sessions': 0})
    check('måling mangler', 'kan ikke måles', window=None)
    check('ufullstendig måling', 'kan ikke måles', window={'errors': 0, 'sessions': False})
    one = canary('465d37db0478', 1)
    check('to forskjellige avgjørelser', '2 kanarier', canaries=[one, canary('1ebbac45e9f0', 168)])
    check('gammel, dobbeltført eller annen grunn', '', canaries=[one, one, canary('b', 169), canary('c', 2, 'krasj')])
    check('tre tak', key, runs=attempts)
    check('tredje tak pågår', key, runs=attempts[:2] + [dict(attempts[2], slutt=None, utfall='')])
    check('pågående tak med PR', '', runs=attempts[:2] + [dict(attempts[2], slutt=None, utfall='')],
          prs=[{'title': key, 'created_at': stamp(N - H)}])
    check('to og ett for gammelt', '', runs=[tak(169, key, 250)] + attempts[1:])
    for result in ('pr', 'rettet'):
        check('løst ' + result, '', runs=attempts + [tak(1, key, 200, result)])
    check('PR uten utfall i låsen', '', runs=attempts, prs=[{'body': key, 'created_at': stamp(N - H)}])
    check('fornyelse', '', runs=laas.parse([(N - h * H, 'kjører t driften ' + key) for h in (4, 3, 2)], N))
    check('15 netter med merket', 'trip2', issues=[chronic(saker.KRONISK_N + 14)])
    check('14 netter eller uten merke', '', issues=[chronic(saker.KRONISK_N + 13), chronic(30, [])])
    check('tre døgn', 'gren/eldre', branches={'gren/eldre': N - 72 * H})
    check('ny commit', '', branches={'gren/ny': N - 72 * H + 1})
    queue = '## Øktene som kjører\n\n- `gren/ny` (2026)\n- `gren/eldre` steg 143\n- Design (ferdig)\n## Steg\n- `utenfor`'
    eq('køen: bare registreringene', ko_grener(queue), {'gren/ny', 'gren/eldre'})
    eq('FS5: skill målefeil, ingen bruk, taushet og aktivitet', [rapportering(w) for w in
       (None, {'errors': 0, 'sessions': 0}, {'errors': 0, 'sessions': 2}, base['window'])], ['ukjent', 'uten-okter', 'stille', 'ok'])
    check('ugyldig nattall', 'kan ikke måles', issues=[chronic('"?"')])
    check('ugyldig avgjørelse', 'kan ikke måles', canaries=[{'body': one['body'].replace(stamp(N - H), 'ukjent')}])
    eq('øverst: det som venter', top[0], '**Venter på deg: 2 PR-er og 1 sak, den eldste i 4,2 døgn.**')
    eq('øverst står først i meldingen', body.split('\n')[2], top[0])
    eq('eldste først', body.index('#494') < body.index('#124') < body.index('#530'), True)
    eq('ut: bare den uten klikk telles', ('Ut til spillerne av seg selv siste døgn: 1 retting. Rullet tilbake: 0.' in top, 'telles ikke: flettet av en person' in body), (True, True))
    eq('punktene med ja, nei og kan ikke måles', ('1. **Ingen feil tatt to ganger uten resultat: JA.**' in body, '2. **Minst 5 rettinger i døgnet ut til spillerne uten klikk: NEI.**' in body,
                                                  '3. **Ingen lagring rammet eller tapt: kan ikke måles.**' in body, '4. **Ingen spillermelding uten svar i over 24 timer: kan ikke måles.**' in body), (True, True, True, True))
    eq('kort', len(top) <= 4 and len(body.split('\n')) < 40, True)
    mange, _ = render(dict(d, venter_sak=[{'number': 200 + i, 'title': 'Trenger Jonas: x', 'alder': (30 - i) * 86400} for i in range(23)]))
    eq('mange som venter: de eldste og et tall', (mange.count('\n- Sak #'), '… og 17 til' in mange, len(mange.split('\n')) < 45), (VIS, True, True))
    _, top = render(dict(d, venter_pr=[], venter_sak=[], staar=['SLIPPET STÅR: 12 endringer venter på spillerne, den eldste i 2,0 døgn.']))
    eq('ingenting venter', top[:2], ['**Ingenting venter på deg.**', 'SLIPPET STÅR: 12 endringer venter på spillerne, den eldste i 2,0 døgn.'])
    # the state: a branch of its own, one commit a day, no file changed, read back oldest first
    tmp = tempfile.mkdtemp(prefix='dagsmelding-')
    try:
        bare, a = os.path.join(tmp, 'o.git'), os.path.join(tmp, 'a')
        git(tmp, 'init', '-q', '--bare', bare); git(tmp, 'init', '-q', a); git(a, 'remote', 'add', 'o', bare)
        open(os.path.join(a, 'f'), 'w').write('x'); git(a, 'add', 'f'); git(a, '-c', 'user.name=t', '-c', 'user.email=t@t', 'commit', '-qm', 'base'); git(a, 'push', '-q', 'o', 'HEAD:refs/heads/' + WORK)
        eq('tom logg før første dag', les_logg(a, 'o'), ([], None))
        eq('første linje skrives', skriv_logg(a, logg[0], None, 'o'), True)
        L, head = les_logg(a, 'o'); eq('andre linje skrives', skriv_logg(a, logg[1], head, 'o'), True)
        eq('et kappløp avvises (ikke tvunget)', skriv_logg(a, logg[2], head, 'o'), False)
        L, head = les_logg(a, 'o'); eq('lest tilbake, eldste først', L, logg[:2])
        eq('ingen fil endret', git(a, 'diff', '--name-only', head, 'HEAD').stdout.strip(), '')
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    for b in bad: print('FEIL ' + b)
    print('OK dagsmelding selftest' if not bad else 'FEIL dagsmelding selftest: %d' % len(bad))
    return 1 if bad else 0


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--out'); ap.add_argument('--send', action='store_true'); ap.add_argument('--bare-morgen', action='store_true')
    ap.add_argument('--selftest', action='store_true')
    a = ap.parse_args()
    if a.selftest: return selftest()
    if not a.out: ap.error('--out er påkrevd')
    return real(a)


if __name__ == '__main__':
    sys.exit(main())
