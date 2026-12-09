#!/usr/bin/env python3
"""The fixed schema for the note on a player's feedback (AT3, docs/planer/admin-tilbakemeldinger.md), in one place.

The light model in the routine (tools/feilretting/RUTINE.md point 3) gives the fields to agent.py note; they are checked here before
anything is saved, kept in feedback.ai_meta, and the note's text is made from them with the type as its first word, as every reader of
the note expects (klynge.py's queue, agent_case_put, the admin page). When the model has not noted a message, klynge.py fills the
fields from its rules (from_rules), marked «regler»; the model's note goes before them.

The areas are Magnus' list (09.12.2026). Severity follows the priority in «Live-drift» in CLAUDE.md; tools/triage/viktighet.py (AT2)
reads it. supabase/migrations/20261209230000_fb_note_fields.sql checks the same lists in the database: change both together.

    python3 tools/feedback/notatskjema.py --selftest
"""
import unicodedata, os, re, sys

KINDS = ('teknisk', 'ønske', 'balanse', 'ros', 'grunnstøting', 'uklar')
AREAS = ('navigasjon', 'grunnstøting', 'fiske', 'båt og utstyr', 'handel og økonomi', 'kart og verden', 'grafikk og ytelse',
         'knapper og skjerm', 'veiledning', 'lagring og konto', 'kjøp', 'annet')
SEV_TEXT = {1: 'ønske, ros eller balanse', 2: 'forvirring eller ytelse', 3: 'feil', 4: 'feil som stopper spillet',
            5: 'tapt lagring, kjøp eller krasj'}
SHORT_MAX, REPLY_MAX = 200, 600
OWN_WORDS = 6   # a description that repeats this many of the player's words in a row is the player's text, not ours

WORD = re.compile(r'\w+', re.U)


def _words(s):
    """The words, lower case; numbers are left out (a version or a price the player also wrote is not the player's text): a word of
    only Nd and No characters, as the same rule in supabase/functions/_shared/issue.mjs (² and ½ too; isdigit would keep ½)."""
    return [w.lower() for w in WORD.findall(s or '') if not all(unicodedata.category(c) in ('Nd', 'No') for c in w)]


def copies(short, body, n=OWN_WORDS):
    """True when the description repeats n or more of the player's words in a row, or all of a shorter text (three words or more)."""
    a, b = _words(short), _words(body)
    if 3 <= len(b) < n: n = len(b)
    if len(a) < n or len(b) < n: return False
    grams = {tuple(b[i:i + n]) for i in range(len(b) - n + 1)}
    return any(tuple(a[i:i + n]) in grams for i in range(len(a) - n + 1))


def validate(m, body=None):
    """The ways the fields break the schema ([] when they hold)."""
    if not isinstance(m, dict): return ['ikke et objekt']
    err = []
    if m.get('type') not in KINDS: err.append('type må være en av %s' % ', '.join(KINDS))
    if m.get('omraade') not in AREAS: err.append('område må være en av %s' % ', '.join(AREAS))
    if not isinstance(m.get('alvor'), int) or isinstance(m.get('alvor'), bool) or not 1 <= m['alvor'] <= 5: err.append('alvor må være 1–5')
    if not isinstance(m.get('penger'), bool): err.append('penger må være ja eller nei')
    if m.get('gjentakbar') not in (True, False, None): err.append('gjentakbar må være ja, nei eller ukjent')
    k = m.get('kort')
    if not isinstance(k, str) or not 3 <= len(k.strip()) <= SHORT_MAX: err.append('kort må være 3–%d tegn' % SHORT_MAX)
    elif body and copies(k, body): err.append('kort gjentar spillerens ord: skriv det med egne ord')
    if m.get('svar') is not None and (not isinstance(m['svar'], str) or len(m['svar']) > REPLY_MAX): err.append('svar må være tekst, høyst %d tegn' % REPLY_MAX)
    extra = set(m) - {'type', 'omraade', 'alvor', 'penger', 'gjentakbar', 'kort', 'svar', 'kilde'}
    if extra: err.append('ukjente felt: %s' % ', '.join(sorted(extra)))
    return err


LEAD_KIND = re.compile(r'^\s*(teknisk|[øo]nske|balanse|ros|grunnst[øo]ting|uklar)\b\s*:?\s*', re.I)


def note_text(m, extra=''):
    """The note's text: the type first, then the description, then what the routine adds (klynge:<id>, som #8, a PR link). A type word
    the routine put first in what it adds is left out: the type is written once, from the field."""
    return ('%s: %s %s' % (m['type'], ' '.join(m['kort'].split()), ' '.join(LEAD_KIND.sub('', extra or '').split()))).strip()


def kind_of_note(note):
    """The type an old free-text note begins with, or None (rettet:, autonav: and the like say nothing about the type)."""
    w = (_words(note) or [''])[0]
    w = {'onske': 'ønske', 'grunnstoting': 'grunnstøting'}.get(w, w)
    return w if w in KINDS else None


# ---------- the rules (klynge.py classify_feedback), for a message the model has not noted ----------
AREA_KW = (('grunnstøting', r'grunnst[øo]t|kollis|traff (land|kai|brygga?|skjær|molo)|gikk på (land|grunn|skjær)|aground|collid'),
           ('navigasjon', r'autonav|autopilot|kurs|navig|rute|leia\b|kompass'),
           ('kjøp', r'haill|betal|stripe|kjøpte|kjøpt|abonnement|refund|payment|purchase'),
           ('lagring og konto', r'lagring|lagret|mistet (alt|fremgang)|fremgang(en)? (er )?borte|forsvant alt|progress|konto|logg(e)? inn|login|innlogg'),
           ('veiledning', r'veiledning|tutorial|oppdrag|guide|første tur'),
           ('fiske', r'fisk|garn|\bliner?\b|\blina\b|teine|fangst|torsk|\bsei\b|hyse|makrell|kvote|dorg|jukse|fish|catch'),
           ('handel og økonomi', r'pris|kroner|\bkr\b|mottak|selge|solgte|lønn|tjener|økonomi|price|sell|money'),
           ('båt og utstyr', r'båt|motor|utstyr|verft|skrog|drivstoff|diesel|boat|engine'),
           ('grafikk og ytelse', r'fps|treg|lagg|hakk|grafikk|ytelse|varm|batteri|slow|graphic|lag\b'),
           ('knapper og skjerm', r'knapp|skjerm|meny|trykk|tekst|button|screen|menu'),
           ('kart og verden', r'kart|vær|vind|havn|øy|fjord|sted|map|weather'))
TOPIC_AREA = {'fish': 'fiske', 'perf': 'grafikk og ytelse', 'ui': 'knapper og skjerm', 'tut': 'veiledning', 'boat': 'båt og utstyr',
              'econ': 'handel og økonomi', 'world': 'kart og verden'}
MONEY = re.compile(r'haill|betal|stripe|kjøpte|kjøpt|abonnement|refund|payment|purchase|lagring|lagret ikke|mistet (alt|fremgang)|fremgang(en)? (er )?borte|forsvant alt|progress|lost (my|all)', re.I)


def area_of(body, topic):
    for a, rx in AREA_KW:
        if re.search(rx, body or '', re.I): return a
    return TOPIC_AREA.get(topic, 'annet')


def from_rules(row, cls=(), classify=None):
    """The fields from the rules (klynge.py classify_feedback, the keyword lists), marked «regler». The description is the area, not the
    player's words; a reply is not proposed. classify: klynge's own function when klynge.py calls this (it is not loaded twice)."""
    if classify is None:
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'triage'))
        import klynge; classify = klynge.classify_feedback
    c = classify(row, list(cls))
    body = row.get('body') or ''
    typ = c['type'] if c['type'] in KINDS else 'uklar'
    sev = max(1, min(5, int(c['alvor']))) if typ in ('teknisk', 'grunnstøting') else (1 if typ in ('ønske', 'ros', 'balanse') else min(2, int(c['alvor'])))
    area = 'grunnstøting' if typ == 'grunnstøting' else area_of(body, row.get('topic'))
    return {'type': typ, 'omraade': area, 'alvor': sev, 'penger': bool(MONEY.search(body)), 'gjentakbar': None,
            'kort': '%s, %s (fra reglene)' % (typ, area), 'kilde': 'regler'}


def selftest():
    bad = 0
    def eq(name, got, want):
        nonlocal bad
        if got == want: print('OK', name)
        else: bad += 1; print('FEIL', name, got, '!=', want)
    good = {'type': 'teknisk', 'omraade': 'navigasjon', 'alvor': 3, 'penger': False, 'gjentakbar': True, 'kort': 'Autonav legger leia over land ved Gibostad', 'svar': 'Takk!'}
    eq('et godt notat holder', validate(good), [])
    eq('feil i hvert felt', validate({'type': 'feil', 'omraade': 'havet', 'alvor': 7, 'penger': 'ja', 'gjentakbar': 'kanskje', 'kort': 'x', 'svar': 3, 'vekt': 9}),
       ['type må være en av ' + ', '.join(KINDS), 'område må være en av ' + ', '.join(AREAS), 'alvor må være 1–5', 'penger må være ja eller nei',
        'gjentakbar må være ja, nei eller ukjent', 'kort må være 3–200 tegn', 'svar må være tekst, høyst 600 tegn', 'ukjente felt: vekt'])
    eq('alvor som sann/usann er ikke et tall', validate(dict(good, alvor=True)), ['alvor må være 1–5'])
    body = 'Båten la seg på land ved Gibostad da jeg brukte Autonav i går kveld'
    eq('spillerens ord i beskrivelsen', validate(dict(good, kort='båten la seg på land ved Gibostad'), body), ['kort gjentar spillerens ord: skriv det med egne ord'])
    eq('egne ord går', validate(good, body), [])
    eq('tall telles bort som i issue.mjs (² og ½ også)', [copies('en to tre fire fem seks', 'en to tre %s fire fem seks' % x) for x in ('7', '²', '½', '2½')], [True] * 4)
    eq('notatteksten: typen først', note_text(good, 'klynge:1a2b3c4d  som #8'), 'teknisk: Autonav legger leia over land ved Gibostad klynge:1a2b3c4d som #8')
    eq('notatteksten: typen bare én gang', note_text(good, 'Teknisk: klynge:1a2b3c4d'), 'teknisk: Autonav legger leia over land ved Gibostad klynge:1a2b3c4d')
    eq('en kort tekst kopiert hel', validate(dict(good, kort='Knappen virker ikke i menyen'), 'knappen virker ikke'), ['kort gjentar spillerens ord: skriv det med egne ord'])
    eq('tall er ikke spillerens ord', validate(dict(good, kort='Versjon 1 2 3 4 5 6 krasjer'), 'versjon 1 2 3 4 5 6'), [])
    eq('typen i gamle notater', [kind_of_note(n) for n in ('ønske: større båt', 'Onske om mer', 'teknisk: x', 'rettet: i 1.2', 'Grunnstøting ved Bodø', None)],
       ['ønske', 'ønske', 'teknisk', None, 'grunnstøting', None])
    r = from_rules({'id': 1, 'topic': 'bug', 'body': 'Jeg mistet alt etter at spillet krasjet', 'meta': {}})
    eq('reglene: tap er alvor 5, penger eller lagring', (r['type'], r['alvor'], r['penger'], r['omraade'], r['kilde'], validate(r)),
       ('teknisk', 5, True, 'lagring og konto', 'regler', []))
    r = from_rules({'id': 2, 'topic': 'idea', 'body': 'Kunne dere lagt til flere fiskeslag?', 'meta': {}})
    eq('reglene: et ønske', (r['type'], r['alvor'], r['omraade'], validate(r)), ('ønske', 1, 'fiske', []))
    eq('reglene: et krasj er ikke en grunnstøting, «online» og «seilbåten» er ikke fiske, et mistet garn er ikke lagring',
       [(lambda r: (r['omraade'], r['penger']))(from_rules({'id': 4, 'topic': 'other', 'body': b, 'meta': {}})) for b in
        ('Spillet krasjet i går kveld', 'Spillet er bare online', 'Seilbåten er for treg', 'Jeg mistet garnet mitt')],
       [('annet', False), ('annet', False), ('båt og utstyr', False), ('fiske', False)])
    r = from_rules({'id': 3, 'topic': 'other', 'body': '[Grunnstøting] ved Bodø', 'meta': {}})
    eq('reglene: grunnstøting', (r['type'], r['omraade'], validate(r)), ('grunnstøting', 'grunnstøting', []))
    print(('FEIL notatskjema selftest: %d' % bad) if bad else 'OK notatskjema selftest')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(selftest() if '--selftest' in sys.argv else 0)
