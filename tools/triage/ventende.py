#!/usr/bin/env python3
"""What waits for Jonas, in one short list, and the issues that no longer do (28.12.2026; Jonas: «Bygg alt som bør bygges»).

On 27.12.2026 132 issues `trenger-jonas` were open: 46 red tests the fix agent was not allowed to touch, 61 reports from players it
mostly could not reproduce, and among them one about a purchase that had waited for two weeks. This script reads them all, with no model:

- **Closed by itself** (--rydd), with a comment that says why, at most MAKS a run:
  1. a red test that is green again: its issue `regresjon` is closed, so nothing is left to do;
  2. a red test given up before 28.12.2026 because the test itself was wrong: Driften may fix those now (tools/feilretting/RUTINE.md,
     «En test som er feil»), so the issue is closed and the test goes back in the queue, TEST_MAKS a run;
  3. what could not be reproduced and nobody has reported for STILLE_D days. A report gets the label `stille`, which keeps it out of
     the queue (klynge.given_up); an error cluster gets none, and is handed out again if the error comes back.
- **Never closed by itself:** real money, purchases, accounts and saves, by the reason's own words or the note's fields; and a report
  whose fields cannot be read, since then nobody knows whether it is one of those.
- **The list:** money and saves first, then crashes, then fixes that are ready for a click, then the rest as a number.

    python3 tools/triage/ventende.py --out DIR [--rydd] [--send] [--bare-morgen]
        DIR is the folder klynge.py wrote (feedback.json); --bare-morgen does nothing outside the hour 07 in Norway
    python3 tools/triage/ventende.py --selftest
"""
import argparse, datetime, json, os, re, subprocess, sys
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import klynge

REPO = klynge.REPO
STILLE_D = 14          # days with no new report before what could not be reproduced is closed (Jonas 27.12.2026)
MAKS, TEST_MAKS = 20, 5
LISTE_MAKS = 40        # how many kinds of errors the server's list holds (tech_view, supabase/migrations/20261006160000_device_data.sql)
TESTREGEL = '2026-12-28T00:00:00Z'   # from here Driften may fix a test that is wrong itself; an issue opened later was given up with that rule
EGNE = ('OWNER', 'MEMBER', 'COLLABORATOR')
# (wide on purpose: a word too many only means that an issue stays open)
PENGER = re.compile(r'ekte penger|kjøp|betal|refusjon|haill|💎|stripe|lagring|lagret|\bkonto|innlogg|logget inn|borte|tapt|mistet|forsv[aiu]nn|10f-cloud|02-format-state|shop', re.I)
EKTE = re.compile(r'ekte penger|refusjon|stripe|purchases', re.I)   # (what goes on top of the list)
PENGEOMRAADE = ('kjøp', 'lagring og konto')
IKKE_GJENSKAPT = re.compile(r'(ikke|umulig å) (seg )?(la[rt]?e? seg )?(\w+ )?gjenska|lot seg ikke gjenska|ikke lar seg gjenska|kunne ikke gjenska|ingen kodefeil', re.I)
# (only a plain statement that the test itself is wrong: «testen viser en feil i spillet» is the opposite, and what can be read both ways stays with Jonas)
TESTFEIL = re.compile(r'\b(?:sjekken|testen|oppsettet)(?: selv)?(?: \w+)?(?: i (?:testen|tests/\S+))? (?:er (?:selv )?(?:feil|foreldet|utdatert)\b|har for korte? ventetid|passer ikke)|\bfeilen er i testen\b|\bdet er (?:trolig )?testen \w+ som må endres', re.I)
SPILLFEIL = re.compile(r'feilen er ekte|(?<!ikke )(?<!ingen )\bfeil i (?:spillet|spillkoden|koden)\b|(?:spillet|spillkoden|koden) er feil', re.I)
KRASJ = re.compile(r'krasj|heng|stoppet', re.I)


def merker(x): return {l['name'] if isinstance(l, dict) else l for l in x.get('labels') or []}


def grunn(body):
    m = re.search(r'\*\*Hvorfor[^*]*\*\*\s*(.*?)(?:\n\n|$)', body or '', re.S)
    return ' '.join(m.group(1).split()) if m else ''


def vurder(i, now, reg_apne, noted, krasj_ider):
    """One issue: {nr, gruppe, lukk, hvorfor}. reg_apne: the cluster ids of the open `regresjon` issues; noted: {feedback id: its
    fields}; krasj_ider: the ids in the error list of the last STILLE_D days. A list that could not be read is None: nothing is
    closed on it."""
    title = i.get('title') or ''; g = grunn(i.get('body')); tekst = title + '\n' + (i.get('body') or '')
    kl = klynge.KLYNGE_REF.findall(title); fb = [int(x) for x in klynge.FB_REF.findall(title)]; dc = klynge.DC_REF.findall(title)
    er_test = 'Regresjon:' in title
    felt = [noted.get(n) if noted is not None else None for n in fb]
    penger = not er_test and (bool(PENGER.search(title + ' ' + g)) or any((f or {}).get('penger') is True or (f or {}).get('omraade') in PENGEOMRAADE for f in felt))
    r = {'nr': i['number'], 'title': title, 'dager': int((now - klynge.ts(i['created_at'])).total_seconds() // 86400), 'lukk': None, 'grunn': g,
         'ekte': bool(EKTE.search(g)), 'gruppe': 'test' if er_test else 'krasj' if kl and KRASJ.search(title) else 'penger' if penger else 'annet'}
    if penger or i.get('author_association') not in EGNE: return r
    if er_test:
        if reg_apne is not None and kl and not set(kl) & reg_apne: r['lukk'] = 'gronn'
        elif i['created_at'] < TESTREGEL and TESTFEIL.search(g) and not SPILLFEIL.search(g): r['lukk'] = 'testfeil'
        return r
    sist = max(klynge.ts(i['created_at']), klynge.ts(i.get('updated_at')) or klynge.ts(i['created_at']))
    if (now - sist).total_seconds() < STILLE_D * 86400 or not IKKE_GJENSKAPT.search(g): return r
    if kl: r['lukk'] = 'stille' if krasj_ider is not None and not set(kl) & krasj_ider else None
    elif fb and all(f and f.get('penger') is False and f.get('omraade') for f in felt): r['lukk'] = 'stille'
    # (a Discord finding or a report without fields: nobody knows whether it is about money, so it stays)
    return r


def krasjider(errors):
    """The cluster ids of the error list, or None when the list may have been cut: then no cluster is closed on its absence."""
    return None if errors is None or len(errors) >= LISTE_MAKS else {c['id'] for c in klynge.clusters(errors)}


def velg(rows):
    """What is closed in this run: the oldest first, at most MAKS, and at most TEST_MAKS tests sent back to the queue."""
    ut, t = [], 0
    for r in sorted((r for r in rows if r['lukk']), key=lambda r: r['nr']):
        if r['lukk'] == 'testfeil':
            if t >= TEST_MAKS: continue
            t += 1
        ut.append(r)
        if len(ut) >= MAKS: break
    return ut


KOMMENTAR = {
    'gronn': 'Lukket av seg selv: testen er grønn igjen i regresjonen, så det er ingenting igjen å gjøre her.',
    'testfeil': 'Lukket av seg selv: grunnen over sier at testen er feil, ikke spillet. Driften kan rette slike tester nå, så den går tilbake i køen. Klarer den det ikke, åpnes en ny sak.',
    'stille': 'Lukket av seg selv: feilen lot seg ikke gjenskape, og ingen har meldt den på %d dager. Kommer den igjen, tas den opp på nytt. Åpne saken igjen hvis du vil ha den stående.' % STILLE_D}


def lukk(r, rapport, kjor=None):
    """Closes one issue. The label comes before the closing: an issue closed without it would send the report back in the queue."""
    def gh(*a):
        p = subprocess.run(['gh', 'api'] + list(a), capture_output=True, text=True)
        if p.returncode: raise RuntimeError((p.stderr or p.stdout).strip()[:160])
    gh = kjor or gh; base = 'repos/%s/issues/%d' % (REPO, r['nr'])
    if r['lukk'] == 'stille' and rapport: gh('-X', 'POST', base + '/labels', '-f', 'labels[]=' + klynge.STILLE)
    gh('-X', 'POST', base + '/comments', '-f', 'body=' + KOMMENTAR[r['lukk']] + '\n\n---\n_Generated by [Claude Code](https://claude.ai/code)_')
    gh('-X', 'PATCH', base, '-f', 'state=closed', '-f', 'state_reason=' + ('completed' if r['lukk'] == 'gronn' else 'not_planned'))


def liste(rows, prs, now):
    """(the lines for the phone, the whole list in Markdown)."""
    apne = [r for r in rows if not r.get('lukket')]
    av = lambda g: sorted((r for r in apne if r['gruppe'] == g), key=lambda r: (not r['ekte'], r['nr']))
    kort = lambda t: re.sub(r'^Trenger Jonas: ', '', t)[:90]
    p = [{'nr': x['number'], 'title': x['title'], 'hoy': bool(re.search(r'risiko:\s*hoy', x.get('body') or '')), 'dager': int((now - klynge.ts(x['created_at'])).total_seconds() // 86400)}
         for x in prs if merker(x) & {'venter-pa-jonas', 'autofix-stoppet'}]
    p.sort(key=lambda x: (not x['hoy'], x['nr']))
    penger, krasj, rest = av('penger'), av('krasj'), av('test') + av('annet')
    top = ['Venter på deg: %d om penger, kjøp eller lagring, %d PR-er, %d krasj og heng, %d andre.' % (len(penger), len(p), len(krasj), len(rest))]
    top += ['Sak #%d, %d dager: %s' % (r['nr'], r['dager'], (r['grunn'] or kort(r['title']))[:140]) for r in penger[:3]]
    top += ['PR #%d%s, %d dager: %s' % (x['nr'], ' (høy risiko)' if x['hoy'] else '', x['dager'], x['title'][:90]) for x in p[:3]]
    L = ['# Det som venter på Jonas', '', top[0], '']
    for navn, rr in (('Penger, kjøp og lagring', penger), ('Krasj og heng', krasj), ('Andre', rest)):
        L += ['## %s (%d)' % (navn, len(rr)), ''] + (['- #%d, %d dager: %s. %s' % (r['nr'], r['dager'], kort(r['title']), r['grunn'][:200]) for r in rr] or ['Ingen.']) + ['']
    L += ['## PR-er (%d)' % len(p), ''] + (['- #%d%s, %d dager: %s' % (x['nr'], ' (høy)' if x['hoy'] else '', x['dager'], x['title']) for x in p] or ['Ingen.']) + ['']
    return top, '\n'.join(L)


def real(a):
    now = datetime.datetime.now(datetime.timezone.utc)
    if a.bare_morgen and now.astimezone(ZoneInfo('Europe/Oslo')).hour != 7: print('IKKE MORGEN'); return 0
    if os.path.abspath(a.out).startswith(klynge.ROOT + os.sep): sys.exit('--out must be outside the repo: the feedback never goes into git')
    issues = [i for i in klynge.gh_alle('repos/%s/issues?state=open&labels=%s' % (REPO, klynge.GIVEN_UP)) if 'pull_request' not in i]
    prs = klynge.gh_alle('repos/%s/pulls?state=open' % REPO)
    feil = []
    try: reg = {c['id'] for c in klynge.reg_clusters(klynge.gh_alle('repos/%s/issues?state=open&labels=%s' % (REPO, klynge.REG_LABEL)), None, True)}
    except RuntimeError as e: reg = None; feil.append('regresjonssakene: %s' % e)
    agent = klynge.load_agent()
    try:
        fbd = json.load(open(os.path.join(a.out, 'feedback.json'), encoding='utf-8')) if os.path.exists(os.path.join(a.out, 'feedback.json')) else agent.feedback_list(100)
        noted = {int(n['id']): n.get('meta') or {} for n in fbd.get('noted') or []}
    except (SystemExit, OSError, ValueError) as e: noted = None; feil.append('notatene: %s' % str(e)[:120])
    # (the server gives the LISTE_MAKS most frequent kinds: a full list says nothing about an error that is not in it)
    try: ider = krasjider(agent.tech_list(STILLE_D).get('errors'))
    except (SystemExit, AttributeError) as e: ider = None; feil.append('feillista: %s' % str(e)[:120])
    rows = [vurder(i, now, reg, noted, ider) for i in issues]
    valgt = velg(rows); by = {i['number']: i for i in issues}
    for r in valgt:
        if a.rydd:
            try: lukk(r, not klynge.KLYNGE_REF.search(by[r['nr']]['title'])); r['lukket'] = True
            except RuntimeError as e: feil.append('sak #%d: %s' % (r['nr'], e)); continue
        print('%s #%d (%s): %s' % ('LUKKET' if a.rydd else 'VILLE LUKKET', r['nr'], r['lukk'], r['title'][15:85]))
    top, body = liste(rows, prs, now)
    if valgt and a.rydd: body += '## Lukket av seg selv (%d)\n\n' % sum(bool(r.get('lukket')) for r in valgt) + '\n'.join('- #%d: %s' % (r['nr'], KOMMENTAR[r['lukk']]) for r in valgt if r.get('lukket')) + '\n'
    if feil: body += '\nKunne ikke leses: ' + '; '.join(feil) + '\n'
    path = os.path.join(a.out, 'venter-pa-jonas.md'); os.makedirs(a.out, exist_ok=True); open(path, 'w', encoding='utf-8').write(body)
    if a.send: print('rapport', agent.call('run', report=body, prs=[], n=0))
    for f in feil: print('FEIL: ' + f)
    print('\n'.join('VENTER: ' + l for l in top)); print('LISTE ' + path)
    return 0


def selftest():
    bad = []
    def eq(what, got, want):
        if got != want: bad.append('%s: %r, ventet %r' % (what, got, want))
    now = datetime.datetime(2026, 12, 28, 6, tzinfo=datetime.timezone.utc)
    def sak(n, ref, hvorfor, dager=20, **k):
        at = (now - datetime.timedelta(days=dager)).strftime('%Y-%m-%dT%H:%M:%SZ')
        return dict({'number': n, 'title': 'Trenger Jonas: ' + ref, 'body': 'x\n\n- %s\n\n**Hvorfor:** %s\n\nLukk saken' % (ref.split(' Reg')[0], hvorfor), 'created_at': at, 'updated_at': at, 'author_association': 'MEMBER', 'labels': []}, **k)
    ok = {'penger': False, 'omraade': 'fiske'}; T = 'klynge:0123abcd Regresjon: x er rød'; K = 'klynge:0123abcd Krasj: siden stoppet'
    v = lambda i, reg={'0123abcd'}, noted={7: ok}, ider={'ffffffff'}: vurder(i, now, reg, noted, ider)['lukk']
    IG = 'Kan ikke gjenskapes: alt virker her.'
    eq('stille rapport', v(sak(1, 'tilbakemelding #7', IG)), 'stille')
    eq('for ny', v(sak(1, 'tilbakemelding #7', IG, 13)), None)
    eq('noen skrev i saken', v(sak(1, 'tilbakemelding #7', IG, updated_at='2026-12-27T00:00:00Z')), None)
    eq('gjenskapt, ikke rettet', v(sak(1, 'tilbakemelding #7', 'Gjenskapt: lagene trekkes som én rute.')), None)
    eq('ukjente felt lukkes aldri', (v(sak(1, 'tilbakemelding #8', IG)), v(sak(1, 'tilbakemelding #7', IG), noted=None)), (None, None))
    eq('funn fra Discord lukkes aldri', v(sak(1, 'discord:7', IG)), None)
    for g, f in ((IG + ' Kjøpet må slås opp', ok), (IG + ' Lasta ble borte', ok), (IG, {'penger': True, 'omraade': 'annet'}), (IG, {'penger': False, 'omraade': 'lagring og konto'})):
        r = vurder(sak(1, 'tilbakemelding #7', g), now, set(), {7: f}, set()); eq('penger og lagring lukkes aldri: ' + g, (r['gruppe'], r['lukk']), ('penger', None))
    r = vurder(sak(1, K, IG + ' Lagringen er ikke prøvd'), now, set(), {}, set()); eq('et krasj som nevner lagringen, står under krasj og lukkes ikke', (r['gruppe'], r['lukk']), ('krasj', None))
    eq('klynge borte fra feillista', v(sak(1, K, IG)), 'stille')
    eq('klynge som fortsatt meldes, og feillista som ikke svarte', (v(sak(1, K, IG), ider={'0123abcd'}), v(sak(1, K, IG), ider=None)), (None, None))
    eq('grønn test', v(sak(1, T, 'Kan ikke gjenskapes', 1), reg=set()), 'gronn')
    eq('regresjonen svarte ikke', v(sak(1, T, 'Kan ikke gjenskapes', 1), reg=None), None)
    eq('testen er feil', [v(sak(1, T, g, 1)) for g in ('Sjekken selv er feil, spillet gjør det riktige', 'Sjekken i testen er foreldet', 'Testen selv har for korte ventetider', 'Feilen er ekte, men gjelder bare ringnot38')], ['testfeil'] * 3 + [None])
    eq('testen avdekker en feil i spillet, eller det kan leses begge veier: blir stående', [v(sak(1, T, g, 1)) for g in ('Testen viser en feil i spillet som krever en større retting', 'Sjekken er foreldet, men det er også en feil i spillet',
        'Testen feiler fordi spillkoden er feil', 'Testen mangler noe')], [None] * 4)
    eq('en full feilliste kan være kuttet, så ingen klynge lukkes på den', (krasjider([{'msg': 'x%d' % i} for i in range(LISTE_MAKS)]), krasjider(None), krasjider([])), (None, None, set()))
    eq('gitt opp etter regelen: blir stående', v(sak(1, T, 'Sjekken selv er feil', 0, created_at='2026-12-28T05:00:00Z')), None)
    eq('en fremmed sin sak', v(sak(1, 'tilbakemelding #7', IG, author_association='NONE')), None)
    many = [{'nr': n, 'lukk': 'testfeil' if n % 2 else 'stille'} for n in range(80)]
    eq('høyst så mange', (len(velg(many)), sum(r['lukk'] == 'testfeil' for r in velg(many))), (MAKS, TEST_MAKS))
    kall = []; lukk({'nr': 5, 'lukk': 'stille'}, True, lambda *a: kall.append(a[2]))
    eq('merkelappen før lukkingen', [k.split('/')[-1] for k in kall], ['labels', 'comments', '5'])
    top, _ = liste([vurder(sak(2, 'tilbakemelding #7', 'Et kjøp i spillet'), now, set(), {}, set()), vurder(sak(3, 'tilbakemelding #7', 'Kjøpet mangler. Vurder refusjon'), now, set(), {}, set()), vurder(sak(1, K, 'x'), now, set(), {}, set())],
                   [{'number': 9, 'title': 'lav', 'body': 'risiko: lav', 'created_at': '2026-12-20T00:00:00Z', 'labels': [{'name': 'autofix-stoppet'}]}, {'number': 11, 'title': 'konto', 'body': 'risiko: hoy', 'created_at': '2026-12-20T00:00:00Z', 'labels': [{'name': 'venter-pa-jonas'}]}], now)
    eq('penger først, så høy risiko', [l.split(',')[0] for l in top[1:]], ['Sak #3', 'Sak #2', 'PR #11 (høy risiko)', 'PR #9'])
    for b in bad: print('FEIL ' + b)
    print('OK ventende selftest' if not bad else 'FEIL ventende selftest: %d' % len(bad))
    return 1 if bad else 0


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--out'); ap.add_argument('--rydd', action='store_true'); ap.add_argument('--send', action='store_true')
    ap.add_argument('--bare-morgen', action='store_true'); ap.add_argument('--selftest', action='store_true')
    a = ap.parse_args()
    if a.selftest: return selftest()
    if not a.out: ap.error('--out er påkrevd')
    return real(a)


if __name__ == '__main__':
    sys.exit(main())
