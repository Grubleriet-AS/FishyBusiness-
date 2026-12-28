"""The feedback agent's hands (06.10.2026; tools/feedback/RUTINE.md, supabase/functions/feedback-agent, docs/systemer/tilbakemelding-og-admin.md 4.22).

Talks to the Edge Function feedback-agent with the token FEEDBACK_AGENT_TOKEN (Jonas sets it as an API credential in the Claude
Code environment, which sessions use without seeing it; it is never written anywhere). What it fetches is the players' feedback: it goes to a folder outside the repo
(--out, by default a temporary folder) and never into git.

    python3 tools/feedback/agent.py list [--lim 40] [--out DIR] [--imgs]     the new feedback to DIR/feedback.json (pictures to DIR/img/)
    python3 tools/feedback/agent.py note ID --status seen --type teknisk --area navigasjon --sev 3 --money nei [--players 2] [--repeat ja]
                                     --short "..." [--note "klynge:<id> som #8"] [--reply "..."]
                                                                                the note after the schema (tools/feedback/notatskjema.py):
                                                                                checked before it is saved, the text made from the fields
    python3 tools/feedback/agent.py note ID --status planned --note "..."       a new note on one already noted; its fields stay
    python3 tools/feedback/agent.py run --report RAPPORT.md [--pr URL "title"]... [--n 12] [--likevel]
                                                                                the report to /admin; not sent when a line looks as if a
                                                                                word was lost on its way through the shell (steg 229)
    python3 tools/feedback/agent.py tech [--days 7] [--out DIR]                 the errors and the frame rate by device to DIR/tech.json;
                                                                                the save errors by themselves, whatever their count (steg 227)
    python3 tools/feedback/agent.py incidents [--days 30] [--out DIR]           the groundings, the blows and the collisions to DIR/incidents.json,
                                                                                summed up per place (17.11.2026)
    python3 tools/feedback/agent.py uke                                          the week's numbers (tools/triage/ukesrapport.py uses them)
    python3 tools/feedback/agent.py fixed ID --pr URL --ver V                    a fix of this feedback is out with the players: status
                                                                                fixed, a confirmation and the takk-haill once (18.11.2026;
                                                                                tools/triage/klynge.py --belonn does it by itself)
    python3 tools/feedback/agent.py cases [--lim 60] [--out DIR]               the open cases and the loose wishes and balance reports to
                                                                                DIR/cases.json (AT3, docs/planer/admin-tilbakemeldinger.md)
    python3 tools/feedback/agent.py case --fids 1,2,3 (--cid N | --title "..." --kind ønske|balanse)
                                                                                those into the open case N, or into a new proposal;
                                                                                with --funn 7,9 the findings from Discord too (cases
                                                                                lists them as discord:N), or alone
    python3 tools/feedback/agent.py drafts [--lim 10] [--out DIR]               the open cases without an issue that need a proposed issue
                                                                                text (none yet, or a report newer than it) to DIR/drafts.json
    python3 tools/feedback/agent.py draft CID --text "..." [--from DIR]         saves the proposal, in your own words: refused when it repeats
                                                                                six of a player's words in a row (AT6, Magnus 09.12.2026)
    python3 tools/feedback/agent.py cases --alle [--out DIR]                    every loose wish and balance report in one go (200 at a time
                                                                                until all are fetched), for the one big grouping (G3)
    python3 tools/feedback/agent.py auto [--lim 100] [--dry] [--out DIR]        the answers that go by themselves (G3, 11.12.2026): praise,
                                                                                groundings and the wishes in a case get their fixed text, and
                                                                                reports older than 30 days are closed with no answer; at most
                                                                                100 a call; --dry writes nothing and shows what would go
    python3 tools/feedback/agent.py svar ID --faq "the question in the FAQ" --text "..." --from DIR
                                                                                the answer to a question, from docs/spill-faq.md: checked
                                                                                here and in the database (no promise, nothing about money,
                                                                                a purchase or the account), then sent to the player
    python3 tools/feedback/agent.py --test list ...                             the same against the test project (what Jonas sends from
                                                                                test.detstorebla.no); use another --out than production's
"""
import argparse, base64, contextlib, importlib.util, io, json, os, re, subprocess, sys, tempfile, urllib.error, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import notatskjema as NS
sys.path.insert(0, os.path.join(ROOT, 'tools', 'triage'))
import viktighet as V
CLOUD = json.load(open(os.path.join(ROOT, 'src', 'data', 'cloud.json')))
URL = CLOUD['supabaseUrl'].rstrip('/') + '/functions/v1/feedback-agent'


def agent_url(test):
    # --test: the test project, where what is sent from test.detstorebla.no lands (the «test» block in cloud.json)
    return (CLOUD['test']['supabaseUrl'] if test else CLOUD['supabaseUrl']).rstrip('/') + '/functions/v1/feedback-agent'


def call(op, **kw):
    # an API credential in the Claude Code environment: the session may see the variable only as a stand-in, which the proxy swaps
    # for the real token on its way to Supabase; without the variable the call goes bare, in case the proxy adds the header itself
    tok = os.environ.get('FEEDBACK_AGENT_TOKEN', '')
    hdr = {'Content-Type': 'application/json', **({'Authorization': 'Bearer ' + tok} if tok else {})}
    req = urllib.request.Request(URL, data=json.dumps({'op': op, **kw}).encode(), method='POST', headers=hdr)
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            out = json.load(r)
    except urllib.error.HTTPError as e:
        body = e.read().decode(errors='replace')[:300]
        if e.code == 401:
            sys.exit('feedback-agent %s: the token was not accepted%s. Jonas sets FEEDBACK_AGENT_TOKEN as an API credential in the Claude Code environment, the same as the secret in Supabase' % (op, '' if tok else ' (FEEDBACK_AGENT_TOKEN is not in the environment)'))
        sys.exit('feedback-agent %s: HTTP %d %s' % (op, e.code, body))
    except urllib.error.URLError as e:
        sys.exit('feedback-agent %s: %s (is %s allowed in the environment\'s network access?)' % (op, e.reason, URL.split('/')[2]))
    if not out.get('ok'):
        sys.exit('feedback-agent %s: %s' % (op, out.get('why')))
    return out.get('data')


def feedback_list(lim=40):
    """The new feedback and what was noted before. list2 (G3, 20261211120000_fb_auto.sql) has the schema's fields on each noted row and
    a noted window without praise, groundings and what the agent answered itself; until it is deployed, the old list."""
    try: return call('list2', lim=lim)
    except SystemExit as e:
        if not OLD_ONLY.search(str(e)): raise
        return call('list', lim=lim)


SAVE_ERR = re.compile(r'lagringen feilet|save_put|kystfiske_v2', re.I)


def tech_list(days=7):
    """The error list with the save errors by themselves («save», steg 227: agent_tech2, 20261211150000_tech_save.sql; the list of
    errors is cut at the 40 most frequent kinds, and a save error with few hits fell outside it). Until tech2 is deployed: the old
    list, with the save errors of the last day looked up where fewer kinds compete (as the day's report does)."""
    try: return call('tech2', days=days)
    except SystemExit as e:
        if not OLD_ONLY.search(str(e)): raise
    d = call('tech', days=days) or {}
    is_save = lambda e: (e.get('src') or '') == 'save' or bool(SAVE_ERR.search(e.get('msg') or ''))
    d['save'] = [e for e in (d.get('errors') if days <= 1 else (call('tech', days=1) or {}).get('errors')) or [] if is_save(e)]
    for e in d['save']:   # (the sizes the game sent in the stack: {"kb":…,"store":…})
        for k, v in re.findall(r'"(kb|store)":\s*(\d+)', str(e.get('stack') or '')[:2000]) if (e.get('src') or '') == 'save' else (): e.setdefault(k, int(v))
    return d


def dcall(op, **kw):
    """One call to the findings from Discord (tools/feedback/discord.py store, the Edge Function discord-agent), in the same project."""
    sp = importlib.util.spec_from_file_location('discord_lytter', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'discord.py'))
    m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); m.TEST = URL == agent_url(True)
    return m.store(op, **kw)


def funn_all(lim, alle, top=20):
    """(the loose wishes and balance findings from Discord and how much of each open case is from there, a note or None). Without that
    store the grouping goes on with the game's own feedback."""
    out = None; seen = {}
    try:
        for _ in range(top if alle else 1):
            d = dcall('saker', lim=200 if alle else lim) or {}
            if out is None: out = d
            new = [x for x in d.get('loose') or [] if x['id'] not in seen]
            for x in new: seen[x['id']] = x
            if not new or len(seen) >= (d.get('left') or 0): break
    except Exception as e:
        if out is None: return {}, 'MERK: funnene fra Discord: %s' % e
    return dict(out or {}, loose=sorted(seen.values(), key=lambda x: x.get('siste') or '', reverse=True)), None


def cases_all(lim=200, top=20):
    """Every loose wish and balance report, for the one big grouping: agent_cases shows the least recently shown first, so call after
    call goes through the pile until an id comes again or all that are left are fetched."""
    out = None; seen = {}
    for _ in range(top):
        d = call('cases', lim=lim) or {}
        if out is None: out = d
        new = [x for x in d.get('loose') or [] if x['id'] not in seen]
        for x in new: seen[x['id']] = x
        if not new or len(seen) >= (d.get('left') or 0): break
    out = dict(out or {}); out['loose'] = sorted(seen.values(), key=lambda x: x.get('ts') or '', reverse=True)
    return out


def auto(o):
    """The answers that go by themselves. What may go is decided in the database (agent_auto_run): the fixed texts, never the model's."""
    if os.path.abspath(o.out).startswith(ROOT + os.sep): sys.exit('--out must be outside the repo')
    d = call('auto', lim=o.lim, dry=bool(o.dry)) or {}
    os.makedirs(o.out, exist_ok=True); json.dump(d, open(os.path.join(o.out, 'auto.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    if not d.get('on') and not o.dry:
        print('AUTO av: svarene er slått av i admin (auto_svar), ingenting sendt'); return
    n = d.get('n') or {}
    print('AUTO %s: %d %s (ros %d, ønske %d, balanse %d, grunnstøting %d; lukket uten svar fordi de er eldre enn %d dager: %d); %d ønsker venter på en sak%s; %s'
          % ('prøve' if o.dry else 'sendt', d.get('sent') or 0, 'ville gått' if o.dry else 'behandlet', n.get('ros', 0), n.get('ønske', 0), n.get('balanse', 0), n.get('grunnstøting', 0),
             NS.AUTO_OLD_DAYS, n.get('gammel', 0), d.get('venter_sak') or 0, '' if d.get('on') else ' (bryteren står av)', os.path.join(o.out, 'auto.json')))
    if (d.get('sent') or 0) >= o.lim: print('MER: bolken er full; neste kjøring tar de neste')


def svar(o):
    """The answer to a question, from one paragraph of the FAQ. Checked here first (the same lists as the database), so the model sees why."""
    heads = NS.faq_headings()
    if o.faq not in heads: sys.exit('svar %d: «%s» er ikke en overskrift (###) i docs/spill-faq.md, ingenting sendt' % (o.id, o.faq))
    row = row_of(o.id, o.src) if o.src else None
    if row is None: sys.exit('svar %d: fant ikke meldingen i %s: gi --from med mappa som har feedback.json, ingenting sendt' % (o.id, os.path.join(o.src or '?', 'feedback.json')))
    text = ' '.join(o.text.split())
    why = NS.reply_why(text) or ('meldingen gjelder penger, kjøp eller konto: den svarer Jonas på' if NS.money_auto(row.get('body')) else None)
    if why: sys.exit('svar %d: %s, ingenting sendt' % (o.id, why))
    d = call('svar', fid=o.id, reply=text, faq=o.faq) or {}
    print(('svart %d fra FAQ-en («%s»)' % (o.id, o.faq)) if d.get('ok') else 'ikke svart %d: %s' % (o.id, d.get('why')))


def to_ll(x, y):
    # the game's frame (UTM zone 33 in km, core/00-proj.js natP): x = (E + 250 km) / 1000, y = (8 050 km - N) / 1000; None without pyproj
    try:
        from pyproj import Transformer
        lon, lat = Transformer.from_crs('EPSG:25833', 'EPSG:4326', always_xy=True).transform(x * 1000 - 250000, 8050000 - y * 1000)
        return round(lat, 4), round(lon, 4)
    except Exception:
        return None


def incidents(d, out):
    # the groundings ('aground'), the blows against a quay, a pier, a breakwater or a sea mark ('hit') and the collisions with another
    # vessel ('clash'), each with where, the boat, the speed and who steered (leia = Autonav, route, return, ops, helm, sleep, drift)
    if os.path.abspath(out).startswith(ROOT + os.sep):
        sys.exit('--out must be outside the repo')
    os.makedirs(out, exist_ok=True)
    json.dump(d, open(os.path.join(out, 'incidents.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    rows = d.get('rows') or []
    print('the last %s days: %d incidents; written to %s' % (d.get('days'), len(rows), os.path.join(out, 'incidents.json')))
    for t in d.get('totals') or []:
        print('  %-8s %-7s %4d times, %3d players' % (t['kind'], t.get('how') or '-', t['n'], t['players']))
    # per place (1 km cells), most first: where the same thing happens to several players is a fault in the game, not a slip
    cells = {}
    for r in rows:
        x, y = (r.get('d') or {}).get('x'), (r.get('d') or {}).get('y')
        if not isinstance(x, (int, float)) or not isinstance(y, (int, float)):
            continue
        c = cells.setdefault((r['kind'], int(x), int(y)), {'n': 0, 'who': set(), 'how': {}, 'boat': {}, 'x': x, 'y': y, 'last': r['ts'], 'ver': set()})
        c['n'] += 1; c['who'].add(r.get('who')); c['ver'].add(r.get('version'))
        h = (r.get('d') or {}).get('how') or '-'; c['how'][h] = c['how'].get(h, 0) + 1
        bt = (r.get('d') or {}).get('boat') or '-'; c['boat'][bt] = c['boat'].get(bt, 0) + 1
    print('places (1 km), most players first:')
    for (k, cx, cy), c in sorted(cells.items(), key=lambda kv: (-len(kv[1]['who']), -kv[1]['n']))[:40]:
        print('  %-7s %3d times %2d players  at %s (x %.2f, y %.2f)  %s  %s  last %s' % (k, c['n'], len(c['who']), to_ll(c['x'], c['y']), c['x'], c['y'],
              ','.join('%s %d' % kv for kv in c['how'].items()), ','.join('%s %d' % kv for kv in c['boat'].items()), c['last'][:16]))


def row_of(fid, src):
    """The feedback from feedback.json (klynge.py's or list's --out), or None. klynge.py keeps the new ones in rows."""
    try: d = json.load(open(os.path.join(src, 'feedback.json'), encoding='utf-8'))
    except (OSError, ValueError): return None
    rows = (d.get('rows') or []) + (d.get('noted') or [])
    return next((x for x in rows if x.get('id') == fid), None)


def body_of(fid, src):
    return (row_of(fid, src) or {}).get('body')


def fields(o):
    """The schema's fields from the arguments, and what breaks it."""
    m = {'type': o.type, 'omraade': o.area, 'alvor': o.sev, 'penger': {'ja': True, 'nei': False}.get(o.money), 'gjentakbar': {'ja': True, 'nei': False}.get(o.repeat),
         'kort': o.short, 'svar': o.reply}
    body = body_of(o.id, o.src) if o.src else None
    if body is None:   # without the player's text the check for the player's own words cannot be made: never saved unchecked
        return m, ['fant ikke meldingen #%d i %s: gi --from med mappa som har feedback.json (klynge.py --out)' % (o.id, os.path.join(o.src or '?', 'feedback.json'))]
    return m, NS.validate(m, body)


def note(o):
    """The first note with the schema's fields, or a new note on one already noted (no --type: its fields, score and reply stay).
    Until note2 is deployed (feedback-agent, 20261209230000_fb_note_fields.sql) the note goes the old way, without the fields: klynge.py's
    rules fill them, and a re-note needs --score then (the old way sets a missing score to 0)."""
    if o.type is None:
        if not o.note: sys.exit('note: --type and the fields, or --note for a new note on one already noted')
        m, text = None, o.note
    else:
        if o.score is not None: sys.exit('note %d: no --score on a first note, nothing saved: the weight is worked out from --sev and --players (tools/triage/viktighet.py)' % o.id)
        m, err = fields(o)
        if o.players < 1: err.append('--players: at least 1 (the player who sent it)')
        if err: sys.exit('note %d does not hold the schema, nothing saved:\n  - ' % o.id + '\n  - '.join(err))
        text = NS.note_text(m, o.note)
        # (what happened just before, for the fix agent: the row is only fetched while the report is new, and it may wait in the queue)
        sp = NS.spor_tekst(((row_of(o.id, o.src) or {}).get('meta') or {}).get('spor')) if m['type'] == 'teknisk' else ''
        if sp: text += ' spor=' + sp
        o.score = V.of_row(row_of(o.id, o.src) or {}, m['alvor'], o.players, m['type'])
    try: call('note2', fid=o.id, note=text, score=o.score if m else None, st=o.status, reply=o.reply, meta=m)   # (a new note keeps its weight)
    except SystemExit as e:
        if not OLD_ONLY.search(str(e)): raise
        if o.score is None: sys.exit('note %d: note2 is not deployed yet, and the old way needs --score (it would set the score to 0)' % o.id)
        call('note', fid=o.id, note=text, score=o.score, st=o.status, reply=o.reply)
        print('noted', o.id, '(the old way: note2 is not deployed yet, so the fields come from the rules)'); return
    print('noted', o.id, '(%s, %s, %d)' % (m['type'], m['omraade'], m['alvor']) if m else '(new note, the fields stay)')


OLD_ONLY = re.compile(r'unknown op|agent_note2|does not exist|could not find the function', re.I)


def main():
    global URL
    ap = argparse.ArgumentParser()
    ap.add_argument('--test', action='store_true', help='the test project (feedback sent from test.detstorebla.no), not production')
    sub = ap.add_subparsers(dest='cmd', required=True)
    a = sub.add_parser('list'); a.add_argument('--lim', type=int, default=40); a.add_argument('--out', default=os.path.join(tempfile.gettempdir(), 'dsb-feedback'))
    a.add_argument('--imgs', action='store_true')
    n = sub.add_parser('note'); n.add_argument('id', type=int); n.add_argument('--score', type=float); n.add_argument('--status', choices=['new', 'seen', 'fixed', 'planned', 'no'])
    n.add_argument('--note', help='with --type: what comes after the description (klynge:<id>, som #8, a PR link); without: the whole note, '
                                  'for a new note on one already noted (rettet: …, a PR) that keeps its fields'); n.add_argument('--reply')
    # the schema's fields (tools/feedback/notatskjema.py, AT3): the first note on a message gives them all
    n.add_argument('--type'); n.add_argument('--area'); n.add_argument('--sev', type=int); n.add_argument('--money', choices=['ja', 'nei'])
    n.add_argument('--players', type=int, default=1, help='how many different players report the same (the weight is worked out from it)')
    n.add_argument('--repeat', choices=['ja', 'nei', 'ukjent'], default='ukjent'); n.add_argument('--short', help='what it is about, in your own words')
    n.add_argument('--from', dest='src', required=False, help='the folder with feedback.json (klynge.py\'s --out, <scratchpad>/triage), for the player\'s text')
    tc = sub.add_parser('tech'); tc.add_argument('--days', type=int, default=7); tc.add_argument('--out', default=os.path.join(tempfile.gettempdir(), 'dsb-feedback'))
    ic = sub.add_parser('incidents'); ic.add_argument('--days', type=int, default=30); ic.add_argument('--out', default=os.path.join(tempfile.gettempdir(), 'dsb-feedback'))
    fx = sub.add_parser('fixed'); fx.add_argument('id', type=int); fx.add_argument('--pr', required=True); fx.add_argument('--ver', default='?')
    sub.add_parser('uke')
    cs = sub.add_parser('cases'); cs.add_argument('--lim', type=int, default=60); cs.add_argument('--alle', action='store_true'); cs.add_argument('--out', default=os.path.join(tempfile.gettempdir(), 'dsb-feedback'))
    cp = sub.add_parser('case'); ids = lambda v: [int(x) for x in v.replace('discord:', '').split(',') if x.strip()]
    cp.add_argument('--fids', default=[], type=ids); cp.add_argument('--funn', default=[], type=ids, help='the findings from Discord (discord:N)')
    cp.add_argument('--cid', type=int); cp.add_argument('--title'); cp.add_argument('--kind', choices=['ønske', 'balanse'])
    ds = sub.add_parser('drafts'); ds.add_argument('--lim', type=int, default=10); ds.add_argument('--out', default=os.path.join(tempfile.gettempdir(), 'dsb-feedback'))
    dr = sub.add_parser('draft'); dr.add_argument('cid', type=int); dr.add_argument('--text', required=True)
    dr.add_argument('--from', dest='src', default=os.path.join(tempfile.gettempdir(), 'dsb-feedback'), help='the folder with drafts.json (drafts --out)')
    au = sub.add_parser('auto'); au.add_argument('--lim', type=int, default=100); au.add_argument('--dry', action='store_true')
    au.add_argument('--out', default=os.path.join(tempfile.gettempdir(), 'dsb-feedback'))
    sv = sub.add_parser('svar'); sv.add_argument('id', type=int); sv.add_argument('--text', required=True); sv.add_argument('--faq', required=True)
    sv.add_argument('--from', dest='src', required=False, help='the folder with feedback.json, for the player\'s text')
    r = sub.add_parser('run'); r.add_argument('--report', required=True); r.add_argument('--pr', nargs=2, action='append', metavar=('URL', 'TITLE'), default=[])
    r.add_argument('--n', type=int, default=0); r.add_argument('--likevel', action='store_true', help='send a report although a line looks as if a word was lost')
    o = ap.parse_args()
    URL = agent_url(o.test)
    if o.cmd == 'list':
        d = feedback_list(o.lim)
        if os.path.abspath(o.out).startswith(ROOT + os.sep):
            sys.exit('--out must be outside the repo: the feedback never goes into git')
        os.makedirs(o.out, exist_ok=True)
        json.dump(d, open(os.path.join(o.out, 'feedback.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        rows = d.get('rows') or []
        print('%d new (%d not yet read), %d noted before; written to %s' % (len(rows), d.get('left', 0) - len(rows), len(d.get('noted') or []), os.path.join(o.out, 'feedback.json')))
        for x in rows:
            m = x.get('meta') or {}
            print('#%s %s %s %s who=%s played=%s earlier=%s img=%s vid=%s %s/%s' % (x['id'], x['ts'][:16], x['topic'], ('*' * (x.get('rating') or 0)) or '-', x['who'], x.get('played'),
                  x.get('earlier'), x.get('nimg'), x.get('nvid'), m.get('version'), m.get('platform')))
            print('   ' + ' '.join(x['body'].split())[:300])
            if o.imgs and x.get('nimg'):
                os.makedirs(os.path.join(o.out, 'img'), exist_ok=True)
                for k, u in enumerate(call('imgs', fid=x['id']) or []):
                    head, _, b64 = u.partition(',')
                    ext = 'png' if 'png' in head else 'webp' if 'webp' in head else 'jpg'
                    p = os.path.join(o.out, 'img', '%s-%d.%s' % (x['id'], k, ext)); open(p, 'wb').write(base64.b64decode(b64)); print('   picture', p)
    elif o.cmd == 'incidents':
        incidents(call('incidents', days=o.days), o.out)
    elif o.cmd == 'tech':
        d = tech_list(o.days) or {}
        os.makedirs(o.out, exist_ok=True); json.dump(d, open(os.path.join(o.out, 'tech.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        s = d.get('sessions') or {}
        print('the last %s days: %s sessions, %s rage quits, %s min on average; written to %s' % (d.get('days'), s.get('n'), s.get('rage'), s.get('avg_min'), os.path.join(o.out, 'tech.json')))
        print('errors (most first):')
        for e in (d.get('errors') or [])[:15]:
            print('  %4d × in %d sessions, %d players  %s  [%s]  %s' % (e['n'], e['sessions'], e['players'], ' '.join(str(e['msg']).split())[:110], ','.join(e.get('versions') or []), ' · '.join(e.get('gpus') or [])[:80]))
        if d.get('save'):
            print('save errors (whatever their count; kb: the save, store: the device\'s storage):')
            for e in d['save'][:15]:
                print('  %4d × in %d sessions, %d players  %s  [%s]  kb %s, store %s' % (e['n'], e['sessions'], e['players'], ' '.join(str(e['msg']).split())[:110], ','.join(e.get('versions') or []), e.get('kb'), e.get('store')))
        print('frame rate by device (most measured first):')
        for f in (d.get('fps_device') or [])[:15]:
            print('  %5s fps (low %s, drops %s, 3D level %s)  %s / %s / %s  n=%s' % (f.get('fps'), f.get('low'), f.get('drops'), f.get('lvl'), f.get('platform'), f.get('browser'), f.get('gpu'), f.get('n')))
        print('by version:', ', '.join('%s %s fps (%s under 20)' % (v['version'], v['fps'], v['slow']) for v in d.get('fps_version') or []))
    elif o.cmd == 'cases':
        d = cases_all() if o.alle else call('cases', lim=o.lim) or {}
        dc, merk = funn_all(o.lim, o.alle); d = dict(d, discord=dc)
        if os.path.abspath(o.out).startswith(ROOT + os.sep):
            sys.exit('--out must be outside the repo: the feedback never goes into git')
        os.makedirs(o.out, exist_ok=True); json.dump(d, open(os.path.join(o.out, 'cases.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print('%d open cases, %d loose of %d to group; written to %s' % (len(d.get('cases') or []), len(d.get('loose') or []), d.get('left') or 0, os.path.join(o.out, 'cases.json')))
        if merk: print(merk)
        else: print('from Discord: %d loose of %d to group (--funn)' % (len(dc.get('loose') or []), dc.get('left') or 0))
        for c in d.get('cases') or []:
            f = (dc.get('cases') or {}).get(str(c['id']))
            print('  case %s [%s%s] %s (%s%s)' % (c['id'], c['kind'], '' if c.get('ok') else ', forslag', c['title'], c['n'],
                  ', og fra Discord %d funn, %d meldinger fra %d skrivere' % (f['funn'], f['meldinger'], f['skrivere']) if f else ''))
        for x in d.get('loose') or []:
            print('#%s %s %s  %s  | %s' % (x['id'], x['ts'][:10], x['topic'], ' '.join(str(x.get('note') or '').split())[:80], ' '.join(x['body'].split())[:160]))
        for x in dc.get('loose') or []:
            print('discord:%s %s %s, %s  %s%s  (%d meldinger fra %d skrivere)' % (x['id'], x['siste'][:10], x['type'], x['omraade'], x['kort'], (' | ' + x['notat']) if x.get('notat') else '', x['meldinger'], x['skrivere']))
    elif o.cmd == 'case':
        if (o.cid is None) == (o.title is None) or (o.title is not None and not o.kind):
            sys.exit('case: either --cid, or --title with --kind')
        if not 0 < len(o.fids) + len(o.funn) or max(len(o.fids), len(o.funn)) > 200:
            sys.exit('case: 1 to 200 ids (--fids, --funn)')
        hvor = {'cid': o.cid} if o.cid is not None else {'title': o.title, 'kind': o.kind}
        if o.fids:
            d = call('case', fids=o.fids, **hvor) or {}
            print('case %s: %s put in' % (d.get('cid'), d.get('n')))
            if d.get('cid') is not None: hvor = {'cid': d['cid']}   # (the findings into the same case)
        if o.funn:
            try: d = dcall('sak', fids=o.funn, **hvor) or {}
            except Exception as e: sys.exit('the findings were not put in case %s: %s' % (hvor.get('cid', '«%s»' % o.title), e))
            print('case %s: %s findings from Discord put in' % (d.get('cid'), d.get('n')))
    elif o.cmd == 'drafts':
        if os.path.abspath(o.out).startswith(ROOT + os.sep):
            sys.exit('--out must be outside the repo: the feedback never goes into git')
        d = call('drafts', lim=o.lim) or []
        os.makedirs(o.out, exist_ok=True); json.dump(d, open(os.path.join(o.out, 'drafts.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print('%d cases need a proposed issue text; written to %s' % (len(d), os.path.join(o.out, 'drafts.json')))
        for c in d:
            print('  case %s [%s] %s: %d reports from %s players%s%s' % (c['id'], c['kind'], c['title'], len(c.get('rows') or []), c.get('players'), ', %d findings from Discord' % len(c['discord']) if c.get('discord') else '',
                                                                       ', new since the last proposal' if c.get('had') else ''))
    elif o.cmd == 'draft':
        draft(o)
    elif o.cmd == 'auto':
        auto(o)
    elif o.cmd == 'svar':
        svar(o)
    elif o.cmd == 'uke':
        print(json.dumps(call('uke'), ensure_ascii=False, indent=1))
    elif o.cmd == 'fixed':
        d = call('fixed', fid=o.id, pr=o.pr, ver=o.ver) or {}
        print(('fixed %d%s' % (o.id, ', takk-haill sendt' if d.get('rewarded') else '')) if d.get('ok') else 'not fixed %d: %s' % (o.id, d.get('why')))
    elif o.cmd == 'note':
        note(o)
    else:
        rep = open(o.report, encoding='utf-8').read()
        lines, ok = send_report(rep, [{'url': u, 'title': t} for u, t in o.pr], o.n, o.likevel)
        for l in lines: print(l)
        if not ok: sys.exit(1)


# What a word taken out of a line leaves behind (steg 229). Driften's report 11.12.2026 lost three words, a test's name among them,
# where lines were put in by hand: a line written through the shell (echo "…", cat <<EOF, sed) has what stands in backticks run as a
# command and what follows a dollar sign read as a variable, and both become nothing. The report itself is stored and shown as it is
# sent (agent_run keeps 60 000 characters, the admin page escapes it and reads only headings and bold).
# (the independent check: a function's name with (), two spaces after a full stop or a colon and double backticks round code are not
# lost words; klynge.py's own draft has «G3.draw() failed»)
LOST = (('to mellomrom midt i linja', re.compile(r'[^\s.:!?] {2,}\S')), ('tom parentes', re.compile(r'(?:^|\s)\(\s*\)')),
        ('mellomrom før komma eller punktum', re.compile(r'\S [,.;](\s|$)')), ('tomt kodefelt', re.compile(r'(?:^|[\s(])``(?=[\s,.;:)]|$)')))


def lost_words(text):
    """[(line number, what)] for the lines of a report that look as if a word was lost. Indentation, tables, code blocks and the two
    spaces of a Markdown line break are not signs of it."""
    out = []; code = False
    for k, l in enumerate((text or '').split('\n'), 1):
        b = l.strip()
        if b.startswith('```'): code = not code; continue
        if code or b.startswith('|'): continue
        out += [(k, what) for what, rx in LOST if rx.search(b)]
    return out


def send_report(rep, prs, n, force=False):
    """(the lines to print, sent or not). A report with a line that looks as if a word was lost is not sent unless forced."""
    lost = [] if force else lost_words(rep)
    if lost:
        L = rep.split('\n')
        return (['IKKE SENDT: linje %d ser ut til å ha mistet et ord (%s): %s' % (k, what, L[k - 1].strip()[:120]) for k, what in lost[:10]] +
                ['Skriv linja på nytt i fila med filverktøyet (aldri med echo, cat <<EOF eller sed i skallet: det tolker backticks og dollartegn), og send igjen; --likevel sender den som den er.']), False
    return ['report %s' % call('run', report=rep, prs=prs, n=n)], True


def draft(o):
    """The proposed issue text for case o.cid, checked against the players' texts the proposal was written from (drafts.json)."""
    text = ' '.join(o.text.split()) if '\n' not in o.text else o.text.strip()
    if not 10 <= len(text) <= 3000:
        sys.exit('draft %d: 10 to 3000 characters, nothing saved' % o.cid)
    try: cases = json.load(open(os.path.join(o.src, 'drafts.json'), encoding='utf-8'))
    except (OSError, ValueError): sys.exit('draft %d: no drafts.json in %s (run drafts first), nothing saved' % (o.cid, o.src))
    c = next((x for x in cases if x.get('id') == o.cid), None)
    if c is None:
        sys.exit('draft %d: not among the cases in drafts.json, nothing saved' % o.cid)
    rep = [r['id'] for r in c.get('rows') or [] if NS.copies(text, r.get('body'))]
    if rep:
        sys.exit('draft %d repeats the words of %s: write it in your own words (the repo is public), nothing saved' % (o.cid, ', '.join('#%s' % i for i in rep)))
    call('draft', cid=o.cid, draft=text, of=c.get('of'))
    print('draft %d saved' % o.cid)


def selftest():
    """agent.py note without the network: what is sent, and what is never sent."""
    global call
    bad = 0
    def eq(name, got, want):
        nonlocal bad
        if got == want: print('OK', name)
        else: bad += 1; print('FEIL', name, got, '!=', want)
    d = tempfile.mkdtemp()
    try:
        json.dump({'rows': [{'id': 5, 'body': 'Båten la seg på land ved Gibostad da jeg brukte Autonav', 'played': '20-100 t', 'meta': {'t': 900, 'spor': []}}, {'id': 6, 'body': 'Kartet stoppet', 'meta': {'spor': [[9, 'kart'], [1, 'k:zoomInn'], [0, 'slett alt']]}}]}, open(os.path.join(d, 'feedback.json'), 'w'))
        def run(args, fail=None):
            sent = []
            def fake(op, **kw):
                if fail and op == 'note2': sys.exit('agent note2: unknown op')
                sent.append((op, kw.get('meta'), kw.get('note'), kw.get('score')))
            global call; call = fake
            sys.argv = ['agent.py', 'note', '5'] + args
            try: main(); return sent, None
            except SystemExit as e: return sent, str(e).split('\n')[0][:60]
        F = ['--type', 'teknisk', '--area', 'navigasjon', '--sev', '3', '--money', 'nei', '--short', 'Autonav går over land', '--from', d]
        sent, err = run(F + ['--note', 'teknisk: klynge:1a2b3c4d'])
        eq('feltene går til note2, vekten regnet ut (3 × 1,5 over 20 timer)', [(op, m and m['type'], t, sc) for op, m, t, sc in sent] + [err], [('note2', 'teknisk', 'teknisk: Autonav går over land klynge:1a2b3c4d', 4.5), None])
        def run6(): sent = []; globals()['call'] = lambda op, **kw: sent.append(kw.get('note')); sys.argv = ['agent.py', 'note', '6'] + F; main(); return sent
        eq('de siste hendelsene legges til i notatet, bare spillets egne koder', run6(), ['teknisk: Autonav går over land spor=kart>k:zoomInn'])
        G = ['--type', 'grunnstøting', '--area', 'navigasjon', '--sev', '2', '--money', 'nei', '--short', 'Autonav i kai på Finnsnes', '--from', d]
        eq('grunnstøting: bare alvoret, uansett spilletid', [sc for *_, sc in run(G + ['--players', '3'])[0]], [2.0])
        eq('to spillere: rekkevidden dobler', [sc for *_, sc in run(F + ['--players', '2'])[0]], [9.0])
        eq('--score på et første notat: ingenting sendt', run(F + ['--score', '3']), ([], 'note 5: no --score on a first note, nothing saved: the weigh'))
        eq('--players 0: ingenting sendt', run(F + ['--players', '0']), ([], 'note 5 does not hold the schema, nothing saved:'))
        eq('feil i feltene: ingenting sendt', run(F[:-2] + ['--from', d, '--sev', '9']), ([], 'note 5 does not hold the schema, nothing saved:'))
        eq('spillerens ord: ingenting sendt', run(F[:-4] + ['--short', 'Båten la seg på land ved Gibostad', '--from', d])[0], [])
        eq('uten --from: ingenting sendt', run(F[:-2])[0], [])
        eq('et nytt notat beholder feltene', run(['--status', 'planned', '--note', 'PR https://github.com/x/y/pull/9']), ([('note2', None, 'PR https://github.com/x/y/pull/9', None)], None))
        eq('et nytt notat beholder vekten, også med --score', run(['--note', 'teknisk: noe annet', '--score', '2'])[0], [('note2', None, 'teknisk: noe annet', None)])
        eq('den gamle veien: et nytt notat sender --score (samme vekt som før)', run(['--note', 'PR x', '--score', '4.5'], fail=True)[0], [('note', None, 'PR x', 4.5)])
        eq('før note2 er deployet: den gamle veien, med den utregnede vekten', run(F, fail=True)[0], [('note', None, 'teknisk: Autonav går over land', 4.5)])
        eq('før note2 er deployet: uten score sendes ingenting', run(['--status', 'planned', '--note', 'PR x'], fail=True),
           ([], 'note 5: note2 is not deployed yet, and the old way needs --s'))
        json.dump([{'id': 7, 'title': 'Garn', 'kind': 'ønske', 'of': 'a' * 32, 'rows': [{'id': 3, 'body': 'Kan vi få sette garn fra kaia uten båt'}]}], open(os.path.join(d, 'drafts.json'), 'w'))
        def rund(args):
            sent = []
            global call; call = lambda op, **kw: sent.append((op, kw.get('cid'), kw.get('draft'), kw.get('of')))
            sys.argv = ['agent.py', 'draft'] + args + ['--from', d]
            try: main(); return sent, None
            except SystemExit as e: return sent, str(e)[:40]
        eq('forslaget med egne ord lagres', rund(['7', '--text', 'Spillerne vil sette  garn fra land.']), ([('draft', 7, 'Spillerne vil sette garn fra land.', 'a' * 32)], None))
        eq('forslaget som gjentar en spiller: ingenting sendt', rund(['7', '--text', 'De skriver: kan vi få sette garn fra kaia.']), ([], 'draft 7 repeats the words of #3: write i'))
        eq('en sak som ikke er i drafts.json: ingenting sendt', rund(['8', '--text', 'Spillerne vil sette garn fra land.']), ([], 'draft 8: not among the cases in drafts.j'))
        eq('for kort: ingenting sendt', rund(['7', '--text', 'Garn.']), ([], 'draft 7: 10 to 3000 characters, nothing '))
        # the answers that go by themselves (G3): the FAQ answer is checked before anything is sent, and list falls back to the old way
        def runs(args):
            sent = []; out = []
            def fake(op, **kw):
                sent.append((op, kw.get('fid'), kw.get('reply'), kw.get('faq'))); return {'ok': True}
            global call; call = fake
            sys.argv = ['agent.py', 'svar'] + args
            try: main(); return sent, None
            except SystemExit as e: return sent, str(e)[:44]
        H = (NS.faq_headings() or ['?'])[0]
        eq('svaret fra FAQ-en sendes', runs(['5', '--faq', H, '--text', 'Du  legger til kai og velger levering.', '--from', d]), ([('svar', 5, 'Du legger til kai og velger levering.', H)], None))
        eq('et svar som lover noe: ingenting sendt', runs(['5', '--faq', H, '--text', 'Det kommer snart.', '--from', d]), ([], 'svar 5: svaret lover noe, ingenting sendt'))
        eq('en overskrift som ikke står i FAQ-en: ingenting sendt', runs(['5', '--faq', 'Finnes ikke', '--text', 'Hei.', '--from', d])[0], [])
        eq('uten spillerens tekst: ingenting sendt', runs(['5', '--faq', H, '--text', 'Du legger til kai.'])[0], [])
        json.dump({'rows': [{'id': 6, 'body': 'Jeg kjøpte haill og ble værfast, hva gjør jeg?'}]}, open(os.path.join(d, 'feedback.json'), 'w'))
        eq('en melding om kjøp: ingenting sendt', runs(['6', '--faq', H, '--text', 'Værmeldingen står i Vær-appen.', '--from', d]), ([], 'svar 6: meldingen gjelder penger, kjøp eller'))
        ops = []
        def old(op, **kw):
            ops.append(op)
            if op == 'list2': sys.exit('feedback-agent list2: unknown op')
            return {'rows': [], 'noted': []}
        call = old
        eq('list: list2 først, den gamle veien til den er deployet', (feedback_list(5), ops), ({'rows': [], 'noted': []}, ['list2', 'list']))
        pages = [{'cases': [{'id': 1}], 'left': 5, 'loose': [{'id': k, 'ts': str(k)} for k in p]} for p in ((1, 2), (3, 4), (5,), (1, 2))]
        call = lambda op, **kw: pages.pop(0)
        # (steg 229) the report: a line put in through the shell loses what stands in backticks or after a dollar sign (the shell runs
        # it as a command), as three words did in Driften's report 11.12.2026. Such a report is not sent as it is
        skall = subprocess.run(['sh', '-c', 'cat <<EOF\n- Testen `ikkeenkommando229` er rød, og $IKKESATT229 mangler (`x229`).\nEOF'], capture_output=True, text=True).stdout
        eq('skallet tar ordene i backticks og etter dollartegn', skall, '- Testen  er rød, og  mangler ().\n')
        eq('en linje som har mistet ord, pekes ut', lost_words('## Topp\n\n' + skall), [(3, 'to mellomrom midt i linja'), (3, 'tom parentes')])
        eq('tegnene etter et tapt ord', [w for _, w in lost_words('Testen  er rød\nSe  og `b`\nFila , som\nSaken ``, altså\nSlutt .')],
           ['to mellomrom midt i linja', 'to mellomrom midt i linja', 'mellomrom før komma eller punktum', 'tomt kodefelt', 'mellomrom før komma eller punktum'])
        hel = '## Driften\n\n**Det viktigste:** `klynge:0123abcd` (regresjon #1, `rulestest` R3) ble gitt opp.\n\n- #7: teknisk, fiske, alvor 3.\n  - innrykk\n| a  | b |\n```\nx  y\n```\n1. `a`, `b`.  \n'
        eq('en hel rapport har ingen funn (innrykk, tabeller, kodeblokker og linjeskift med to mellomrom er lov)', lost_words(hel), [])
        eq('kontrollen: funksjonsnavn med (), to mellomrom etter punktum eller kolon og doble backticks rundt kode er ikke tapte ord',
           lost_words('- `klynge:0123abcd` TypeError: G3.draw() failed × 3 økter\n- The play() request was interrupted by a call to pause().\nFerdig.  Neste\nScore:  5\nSe ``kode med ` i`` her'), [])
        sendt = []; forrige = call; call = lambda op, **kw: sendt.append((op, kw.get('n'))) or 41
        try:
            eq('rapporten med tapte ord sendes ikke', (send_report('## Topp\n' + skall, [], 2), sendt),
               ((['IKKE SENDT: linje 2 ser ut til å ha mistet et ord (to mellomrom midt i linja): - Testen  er rød, og  mangler ().',
                  'IKKE SENDT: linje 2 ser ut til å ha mistet et ord (tom parentes): - Testen  er rød, og  mangler ().',
                  'Skriv linja på nytt i fila med filverktøyet (aldri med echo, cat <<EOF eller sed i skallet: det tolker backticks og dollartegn), og send igjen; --likevel sender den som den er.'], False), []))
            eq('--likevel sender den som den er', (send_report('## Topp\n' + skall, [], 2, True)[1], sendt), (True, [('run', 2)]))
            eq('en hel rapport sendes', send_report(hel, [], 1), (['report 41'], True))
        finally: call = forrige
        eq('cases --alle: alle løse i én gjennomgang', [x['id'] for x in cases_all(2)['loose']], [5, 4, 3, 2, 1])
        # the findings from Discord in the same grouping (fase 2b, 23.12.2026): shown for themselves, never added to the players, and put
        # into the same case as the feedback, or one of their own
        def sak(args, dc, spill=None):
            global call, dcall
            sent = []; gc, gd = call, dcall
            def fd(op, **kw):
                if isinstance(dc, Exception): raise dc
                sent.append(('discord ' + op, kw)); return dc(op, kw) if callable(dc) else dc
            call = lambda op, **kw: (sent.append((op, kw)), (spill or {}).get(op))[1]; dcall = fd
            sys.argv = ['agent.py'] + args; ut = io.StringIO()
            try:
                with contextlib.redirect_stdout(ut): main()
                err = None
            except SystemExit as e: err = str(e)
            finally: call, dcall = gc, gd
            return sent, ut.getvalue(), err
        spill = {'cases': {'cases': [{'id': 3, 'kind': 'ønske', 'title': 'Tråler', 'n': 4}, {'id': 4, 'kind': 'ønske', 'title': 'Musikk', 'n': 1}], 'loose': [], 'left': 0}, 'case': {'cid': 8, 'n': 2},
                 'drafts': [{'id': 3, 'kind': 'ønske', 'title': 'Tråler', 'rows': [], 'players': 0, 'discord': [{'kort': 'Vil ha en tråler'}]}]}
        funn = {'loose': [{'id': 12, 'siste': '2026-12-21T08:00:00+00:00', 'type': 'ønske', 'omraade': 'fiske', 'alvor': 1, 'kort': 'Vil ha en tråler', 'meldinger': 5, 'skrivere': 3}], 'left': 1,
                'cases': {'3': {'funn': 2, 'meldinger': 7, 'skrivere': 4}}}
        s_, ut, err = sak(['cases', '--out', d], funn, spill)
        eq('cases: funnene fra Discord står for seg, i saken og som løse', (err, 'case 3 [ønske, forslag] Tråler (4, og fra Discord 2 funn, 7 meldinger fra 4 skrivere)' in ut, 'case 4 [ønske, forslag] Musikk (1)' in ut,
            'discord:12 2026-12-21 ønske, fiske  Vil ha en tråler  (5 meldinger fra 3 skrivere)' in ut, json.load(open(os.path.join(d, 'cases.json'), encoding='utf-8'))['discord'] == funn), (None, True, True, True, True))
        s_, ut, err = sak(['cases', '--out', d], RuntimeError('ikke ute'), spill)
        eq('cases: uten Discord-lageret som før, med en merknad', (err, 'case 3 [ønske, forslag] Tråler (4)' in ut, 'MERK: funnene fra Discord: ikke ute' in ut), (None, True, True))
        ny = lambda op, kw: {'cid': kw.get('cid') or 9, 'n': len(kw['fids'])}
        s_, ut, err = sak(['case', '--fids', '1,2', '--funn', '12,13', '--title', 'Tråler', '--kind', 'ønske'], ny, spill)
        eq('case: meldingene lager saken, og funnene legges i den samme', (err, s_), (None, [('case', {'fids': [1, 2], 'title': 'Tråler', 'kind': 'ønske'}), ('discord sak', {'fids': [12, 13], 'cid': 8})]))
        eq('case: bare funn, i en ny sak eller en åpen', [sak(['case', '--funn', '12'] + a, ny, spill)[0] for a in (['--title', 'Tråler', '--kind', 'ønske'], ['--cid', '3'])],
           [[('discord sak', {'fids': [12], 'title': 'Tråler', 'kind': 'ønske'})], [('discord sak', {'fids': [12], 'cid': 3})]])
        s_, ut, err = sak(['case', '--fids', '1', '--funn', '12', '--title', 'Tråler', '--kind', 'ønske'], ny, dict(spill, case={'cid': None, 'n': 0}))
        eq('case: ingen av meldingene var løse: funnene lager saken selv', s_[1], ('discord sak', {'fids': [12], 'title': 'Tråler', 'kind': 'ønske'}))
        s_, ut, err = sak(['case', '--fids', '1', '--funn', '12', '--cid', '3'], RuntimeError('når ikke lageret'), dict(spill, case={'cid': 3, 'n': 1}))
        eq('case: funnene kom ikke inn: det sies hvilken sak de mangler i', ('case 3: 1 put in' in ut, err), (True, 'the findings were not put in case 3: når ikke lageret'))
        eq('case: verken meldinger eller funn', sak(['case', '--cid', '3'], ny, spill)[2], 'case: 1 to 200 ids (--fids, --funn)')
        eq('drafts: en sak med bare funn', 'case 3 [ønske] Tråler: 0 reports from 0 players, 1 findings from Discord' in sak(['drafts', '--out', d], ny, spill)[1], True)
    finally:
        for f in os.listdir(d): os.remove(os.path.join(d, f))
        os.rmdir(d)
    print(('FEIL agent selftest: %d' % bad) if bad else 'OK agent selftest')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(selftest()) if '--selftest' in sys.argv else main()
