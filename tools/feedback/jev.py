#!/usr/bin/env python3
"""Jev (TypeSafe's decision model) as the feedback classifier, in shadow only (AT3; Magnus 09.12.2026: «We can try it out»).

Jev answers typed questions with probabilities instead of writing text. Here it gets one feedback at a time and the schema's
questions (tools/feedback/notatskjema.py): the type and the area as choices, the severity as a score, money or saves as yes/no. Its
answers are only written to a file and measured (tools/feedback/maal.py); nothing in the routine uses them. Before Jev reads the
players' text in the routine, it is named in src/legal/personvern.html (Magnus 09.12.2026).

The key is TYPESAFE_API_KEY or the file ~/.config/typesafe/key (never in the repo). Without it nothing is sent.

    python3 tools/feedback/jev.py maal ROWS.json OUT.json      Jev's fields for each row; OUT only in tmp/ or outside the repo
    python3 tools/feedback/jev.py --selftest
"""
import json, os, sys, time, urllib.error, urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import notatskjema as NS

URL = os.environ.get('JEV_URL') or 'https://api.typesafe.ai/v1/systemone'
MODEL = os.environ.get('JEV_MODEL') or 'jev-latest'

# the type: what each one means, from tools/feilretting/RUTINE.md point 3
KIND_TEXT = {
    'teknisk': 'Reports that something in the game does not work as it should: an error, a crash, a freeze, wrong behaviour, lost progress.',
    'ønske': 'Asks for something new or different in the game: a feature, content, an option or a change.',
    'balanse': 'Says that numbers in something that already exists are off: prices, pay, quotas, catch rates, times or difficulty.',
    'ros': 'Praise or thanks, without a fault to fix or a request.',
    'grunnstøting': 'The boat ran aground or hit land, a quay, a mole or a rock, often while the autopilot (Autonav) was steering.',
    'uklar': 'Too short, unclear or off-topic to tell what it is about.',
}
AREA_TEXT = {
    'navigasjon': 'Navigation, routes, the compass, the autopilot (Autonav).', 'grunnstøting': 'Running aground, collisions.',
    'fiske': 'Fishing, nets, lines, pots, catch, fish species, quotas.', 'båt og utstyr': 'Boats, engines, gear, the shipyard, fuel.',
    'handel og økonomi': 'Prices, selling, the fish buyers, pay, money in the game.', 'kart og verden': 'The map, weather, places, harbours.',
    'grafikk og ytelse': 'Graphics, frame rate, lag, battery, heat.', 'knapper og skjerm': 'Buttons, menus, text, the screen layout.',
    'veiledning': 'The tutorial, missions, the first trip.', 'lagring og konto': 'Saves, lost progress, the account, logging in.',
    'kjøp': 'Real-money purchases, subscriptions, payments.', 'annet': 'Anything else.',
}
QUESTIONS = {
    'type': {'type': 'choice', 'instructions': 'A player of a Norwegian coastal fishing game sent this feedback. What kind of feedback is it?',
             'criteria': KIND_TEXT},
    'omraade': {'type': 'choice', 'instructions': 'Which part of the game is the feedback about?', 'criteria': AREA_TEXT},
    'alvor': {'type': 'score', 'instructions': 'How severe is what the player reports, for the player?',
              'criteria': [NS.SEV_TEXT[k] for k in sorted(NS.SEV_TEXT)]},
    'penger': {'type': 'noul', 'instructions': 'Does the feedback concern real money (a purchase or payment) or a lost or broken save?'},
}


def key():
    k = os.environ.get('TYPESAFE_API_KEY')
    if k: return k.strip()
    try: return open(os.path.expanduser('~/.config/typesafe/key')).read().strip() or None
    except OSError: return None


def ask(state, send=None):
    """Jev's answers for one feedback ({question id: answer}). send(body) -> response dict replaces the network (the selftest)."""
    body = {'model': MODEL, 'state': state, 'questions': QUESTIONS}
    if send: return send(body)['answers']
    k = key()
    if not k: sys.exit('jev: no key (TYPESAFE_API_KEY or ~/.config/typesafe/key): nothing sent')
    req = urllib.request.Request(URL, data=json.dumps(body, ensure_ascii=False).encode(), method='POST',
                                 headers={'Authorization': 'Bearer ' + k, 'Content-Type': 'application/json', 'User-Agent': 'dsb-feedback'})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=30) as r: return json.load(r)['answers']
        except urllib.error.HTTPError as e:
            if e.code in (429, 529) and attempt < 2: time.sleep(2 + 4 * attempt); continue
            sys.exit('jev: HTTP %d %s' % (e.code, e.read()[:300].decode('utf-8', 'replace')))


def fields(a):
    """The schema's fields from Jev's answers, with its confidence. A refusal leaves the field out."""
    out = {}
    if (a.get('type') or {}).get('type') == 'choice': out['type'], out['type_conf'] = a['type']['choice'], a['type'].get('confidence')
    if (a.get('omraade') or {}).get('type') == 'choice': out['omraade'] = a['omraade']['choice']
    if (a.get('alvor') or {}).get('type') == 'score':
        out['alvor'] = max(1, min(5, int(round(a['alvor']['score'])) + 1)); out['alvor_conf'] = a['alvor'].get('confidence')
    if (a.get('penger') or {}).get('type') == 'noul': out['penger'] = a['penger']['noul'] >= 0.5
    out['status'] = 'seen'
    return out


def state_of(r):
    return {'topic the player chose': r.get('topic'), 'feedback': r.get('body') or ''}


def selftest():
    bad = 0
    def eq(name, got, want):
        nonlocal bad
        if got == want: print('OK', name)
        else: bad += 1; print('FEIL', name, got, '!=', want)
    eq('spørsmålene dekker skjemaets lister', (sorted(KIND_TEXT) == sorted(NS.KINDS), sorted(AREA_TEXT) == sorted(NS.AREAS), len(QUESTIONS['alvor']['criteria'])), (True, True, 5))
    seen = []
    fake = lambda body: (seen.append(body), {'answers': {
        'type': {'type': 'choice', 'choice': 'teknisk', 'confidence': 0.91}, 'omraade': {'type': 'choice', 'choice': 'navigasjon'},
        'alvor': {'type': 'score', 'score': 2.4, 'confidence': 0.6}, 'penger': {'type': 'noul', 'noul': 0.1}}})[1]
    f = fields(ask(state_of({'topic': 'bug', 'body': 'Autonav går over land'}), fake))
    eq('svarene blir feltene (nivå 2,4 er alvor 3)', f, {'type': 'teknisk', 'type_conf': 0.91, 'omraade': 'navigasjon', 'alvor': 3, 'alvor_conf': 0.6, 'penger': False, 'status': 'seen'})
    eq('det som sendes', (seen[0]['model'], seen[0]['state']['feedback'], sorted(seen[0]['questions'])), (MODEL, 'Autonav går over land', ['alvor', 'omraade', 'penger', 'type']))
    eq('et avslag tar bare feltet ut', fields({'type': {'type': 'refusal'}, 'penger': {'type': 'noul', 'noul': 0.7}}), {'penger': True, 'status': 'seen'})
    print(('FEIL jev selftest: %d' % bad) if bad else 'OK jev selftest')
    return 1 if bad else 0


def main():
    if '--selftest' in sys.argv: sys.exit(selftest())
    if len(sys.argv) != 4 or sys.argv[1] != 'maal': sys.exit(__doc__)
    import maal
    rows, out = json.load(open(sys.argv[2])), sys.argv[3]
    if not maal.safe_out(out): sys.exit('%s: player text and answers go only to tmp/ or outside the repo' % out)
    if not key(): sys.exit('jev: no key (TYPESAFE_API_KEY or ~/.config/typesafe/key): nothing sent')
    res = {}
    for i, r in enumerate(rows, 1):
        res[str(r['id'])] = fields(ask(state_of(r)))
        if i % 10 == 0: print('%d av %d' % (i, len(rows)), flush=True)
    json.dump(res, open(out, 'w'), ensure_ascii=False, indent=1); print('skrev', out)


if __name__ == '__main__':
    main()
