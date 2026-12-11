#!/usr/bin/env python3
"""One issue for the trial on test.detstorebla.no/auto/ when it stops fixes, and none when it holds (steg 225, 11.12.2026).

From 22.11.2026 to 11.12.2026 every automatic fix was stopped by the trial of its build on /auto/ (tools/release/autoprove.py), each
with a comment on its own PR and nothing else, so nobody saw that it was the same stop every time: no fix went alone to the players
for three weeks. .github/workflows/autofix.yml now tells this script each time the trial stops a fix and each time it lets one through:

    python3 tools/release/autosak.py rod --pr 522 --hva "oppstarten på /auto/" --logg auto.txt [--kjoring URL]
    python3 tools/release/autosak.py gronn --pr 530
    python3 tools/release/autosak.py --selftest

rod: the one open issue with the label `auto-proven` is opened or updated: how many fixes in a row it has stopped, since when, which
PRs, and the trial's own FEIL lines. From the third in a row it also gets `trenger-jonas`, which the week's report lists
(tools/triage/ukesrapport.py). gronn: the issue is closed with a line saying which fix got through. A fix counted once: the same PR
tried again adds nothing.

GitHub is reached with `gh api` and the workflow's GH_TOKEN (issues: write). --dry prints what it would do and writes nothing. It
never stops the workflow: whatever fails here is printed, and the exit code is 0.
"""
import argparse, datetime, json, os, re, subprocess, sys

REPO = os.environ.get('GITHUB_REPOSITORY') or 'Grubleriet-AS/FishyBusiness-'
LABEL, JONAS, JONAS_N = 'auto-proven', 'trenger-jonas', 3
MARK = re.compile(r'<!-- auto-proven (\{.*?\}) -->')
TITLE = 'Prøven på test.detstorebla.no/auto/ stopper de automatiske rettingene'


def parse(issue):
    m = MARK.search((issue or {}).get('body') or '')
    if not m: return None
    try: d = json.loads(m.group(1))
    except ValueError: return None
    return d if isinstance(d, dict) else None


def plan(meta, event, pr, hva, today):
    """What to do, without doing it: (action, meta). action: open, update, close, none. meta: the open issue's (None: no issue)."""
    if event == 'gronn': return ('close', meta) if meta else ('none', None)
    if not meta: return 'open', {'rad': 1, 'forst': today, 'sist': today, 'prs': [pr], 'hva': hva}
    prs = [p for p in meta.get('prs') or [] if isinstance(p, int)]; seen = pr in prs
    return 'update', {'rad': int(meta.get('rad') or len(prs) or 1) + (0 if seen else 1), 'forst': meta.get('forst') or today, 'sist': today,
                      'prs': (prs if seen else prs + [pr])[-30:], 'hva': hva}


def lines(text):
    """The trial's own words: its FEIL lines, else the last lines of the log."""
    L = [l.rstrip() for l in (text or '').splitlines() if l.strip()]
    feil = [l for l in L if l.startswith('FEIL')]
    return '\n'.join((feil[-6:] or L[-6:]))[:1800]


def body(meta, logg, kjoring):
    n = meta['rad']
    L = ['<!-- auto-proven %s -->' % json.dumps(meta, ensure_ascii=False),
         '**Prøven av bygget på test.detstorebla.no/auto/ har stoppet %d %s på rad** (først %s, sist %s). Så lenge den stopper, går ingen automatisk retting alene til spillerne: '
         'de venter på neste vanlige slipp.' % (n, 'retting' if n == 1 else 'rettinger', meta['forst'], meta['sist']), '',
         'Det som stoppet sist: **%s**.' % meta['hva'], '', 'Prøvens egne linjer:', '', '```', logg or '(ingen linjer i loggen)', '```', '',
         'Rettingene den har stoppet: ' + ', '.join('#%d' % p for p in meta['prs']) + '.', '']
    if kjoring: L += ['Siste kjøring: ' + kjoring, '']
    L += ['---', 'Én stopp kan være rettingens egen feil. Stopper den samme prøven flere rettinger på rad, er det prøven eller oppsettet som er galt '
          '(`tools/release/autoprove.py`, opplastingen i `.github/workflows/autofix.yml`, `/auto/` i `tools/server/Caddyfile`). Fra den tredje på rad får saken `%s`. '
          'Saken lukkes av seg selv når en retting kommer gjennom prøven (`tools/release/autosak.py`).' % JONAS]
    return '\n'.join(L)


def gh(args, data=None):
    p = subprocess.run(['gh', 'api'] + args + (['--input', '-'] if data is not None else []), input=json.dumps(data) if data is not None else None, capture_output=True, text=True)
    if p.returncode != 0: raise RuntimeError('gh api %s: %s' % (args[-1], (p.stderr or p.stdout).strip()[:300]))
    return json.loads(p.stdout) if p.stdout.strip() else None


def run(a):
    today = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%d')
    issues = [] if a.dry and os.environ.get('SAKER_UTEN_GH') else gh(['repos/%s/issues?state=open&labels=%s&per_page=20' % (REPO, LABEL)]) or []
    issue = next((i for i in issues if parse(i) and 'pull_request' not in i), None)
    act, meta = plan(parse(issue), a.event, a.pr, a.hva or 'prøven', today)
    print('autosak: %s %s' % (act, json.dumps(meta, ensure_ascii=False) if meta else ''))
    if a.dry or act == 'none': return
    if act == 'close':
        gh(['-X', 'POST', 'repos/%s/issues/%d/comments' % (REPO, issue['number'])], {'body': 'Rettingen #%d kom gjennom prøven på /auto/ %s. Lukket av `autofix.yml`.' % (a.pr, today)})
        gh(['-X', 'PATCH', 'repos/%s/issues/%d' % (REPO, issue['number'])], {'state': 'closed', 'state_reason': 'completed'})
        return
    logg = ''
    try: logg = lines(open(a.logg, encoding='utf-8', errors='replace').read()) if a.logg else ''
    except OSError: pass
    b = body(meta, logg, a.kjoring)
    for name, color in ((LABEL, 'D93F0B'), (JONAS, 'D93F0B')):
        subprocess.run(['gh', 'api', 'repos/%s/labels' % REPO, '-f', 'name=' + name, '-f', 'color=' + color], capture_output=True)
    labels = [LABEL] + ([JONAS] if meta['rad'] >= JONAS_N else [])
    if act == 'open': gh(['-X', 'POST', 'repos/%s/issues' % REPO], {'title': TITLE, 'body': b, 'labels': labels})
    else:
        gh(['-X', 'PATCH', 'repos/%s/issues/%d' % (REPO, issue['number'])], {'body': b})
        gh(['-X', 'POST', 'repos/%s/issues/%d/labels' % (REPO, issue['number'])], {'labels': labels})


def selftest():
    bad = []
    def eq(what, got, want):
        if got != want: bad.append(what); print('FEIL %s: %r != %r' % (what, got, want))
    act, m = plan(None, 'rod', 178, 'oppstarten på /auto/', '2026-11-22')
    eq('the first stop opens the issue', (act, m['rad'], m['prs'], m['forst']), ('open', 1, [178], '2026-11-22'))
    act, m2 = plan(m, 'rod', 218, 'oppstarten på /auto/', '2026-11-25')
    eq('the next fix stopped is one more in a row, in the same issue', (act, m2['rad'], m2['prs'], m2['forst'], m2['sist']), ('update', 2, [178, 218], '2026-11-22', '2026-11-25'))
    act, m3 = plan(m2, 'rod', 218, 'bygget', '2026-11-25')
    eq('the same fix tried again is not counted twice', (act, m3['rad'], m3['prs'], m3['hva']), ('update', 2, [178, 218], 'bygget'))
    act, m4 = plan(m3, 'rod', 251, 'oppstarten på /auto/', '2026-11-27')
    eq('the third in a row', (m4['rad'], m4['rad'] >= JONAS_N), (3, True))
    eq('a fix that gets through closes it', plan(m4, 'gronn', 530, '', '2026-12-12')[0], 'close')
    eq('and with no issue there is nothing to do', plan(None, 'gronn', 530, '', '2026-12-12'), ('none', None))
    b = body(m4, lines('noe\nOK   the address serves the build\nFEIL the game starts (stopped at: Father\'s letter)\nAUTO STOPPET'), 'https://example.test/run/1')
    eq('the body is read back as it was written', parse({'body': b}), m4)
    eq('the issue has the trial\'s FEIL line and not the rest of the log', ('FEIL the game starts' in b, 'AUTO STOPPET' in b, '#178, #218, #251' in b), (True, False, True))
    eq('with no FEIL line the last lines of the log stand in', lines('a\nb\n\nrsync: connection refused'), 'a\nb\nrsync: connection refused')
    eq('a body that is not ours is no issue of ours', parse({'body': 'tekst'}), None)
    print('autosak --selftest: %s' % ('%d FEIL' % len(bad) if bad else 'OK'))
    return 1 if bad else 0


def main():
    if '--selftest' in sys.argv: return selftest()
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('event', choices=['rod', 'gronn']); ap.add_argument('--pr', type=int, required=True); ap.add_argument('--hva', default='')
    ap.add_argument('--logg', default=''); ap.add_argument('--kjoring', default=''); ap.add_argument('--dry', action='store_true')
    a = ap.parse_args()
    try: run(a)
    except Exception as e: print('autosak: %s' % str(e)[:400])   # (never the workflow's stop: the comment on the PR is already written)
    return 0


if __name__ == '__main__':
    sys.exit(main())
