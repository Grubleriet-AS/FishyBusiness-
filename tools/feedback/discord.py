#!/usr/bin/env python3
"""The Discord listener (21.12.2026; the store from 22.12.2026; docs/planer/discord-lytting.md): reads the game's Discord server, never
writes there.

Jonas 21.12.2026: «lesetilgang i chattene der for å fange opp feil, forbedringsforslag, misnøye og andre relevante oppdagelser»,
«det vil også alltid være enkeltpersoner som plutselig har en game-breaking bug. Dette må fanges opp», «utrolig viktig at vi tar med
oss hva som er positivt».

The bot can only read (View Channels, Read Message History). Its token is a network secret for discord.com in the Claude Code
environment: the proxy adds the header, and no session sees the value. Outside that environment, set DISCORD_BOT_TOKEN. What is
fetched is the players' text: it goes to a folder outside the repo and never into git, a commit message or a PR. The files have no
names: a player is S1, S2 … in the order they first wrote that day, and the same player is another number the next day.

Three things are kept apart: what a message is (the type), how bad it is (the severity) and who said it. The severity is set by what
happened, never by who said it. The model sorts the day into findings after the schema in notatskjema.py; this file fetches, runs the
rule that needs no model, and refuses a report where a hit of that rule is not accounted for.

    python3 tools/feedback/discord.py rutine --out DIR       what Driften runs every hour. With the store out (the tables and the
                                                             Edge Function discord-agent): nye, and once a day (the first run
                                                             after 06.30 Norwegian time) the morning's report, sent to /admin
                                                             from here and then acknowledged in the store, so one that was not
                                                             sent comes again the next hour. Without it (MERK: …): fase 1, the watch
                                                             always and yesterday (hent) in the hour 07. A line FEIL: … when a
                                                             channel was not read
    python3 tools/feedback/discord.py nye --out DIR          everything written since the bookmark of each channel (also the hours
                                                             that were skipped), to DIR/discord-nye.json with the rule's hits and
                                                             the open findings to match against. Prints DISCORD NYE {…}
    python3 tools/feedback/discord.py lagre --funn FUNN.json --fra DIR/discord-nye.json
                                                             checks the model's findings as rapport does, stores them and moves the
                                                             bookmarks in one call. LAGRET {…} and a line ALVOR n: … per finding
                                                             that stops the game; IKKE LAGRET and the reasons otherwise
    python3 tools/feedback/discord.py morgen --out DIR       by hand: the report of the last whole day (to 06.30 Norwegian time),
                                                             to DIR/discord-morgen.md, neither sent nor acknowledged. Prints
                                                             DISCORD MORGEN {…}
    python3 tools/feedback/discord.py hent --dato 2026-12-20 --out DIR
                                                             a whole Norwegian day from the channels that are read (KANALER), to
                                                             DIR/discord-2026-12-20.json, with the hits of the rule
    python3 tools/feedback/discord.py vakt --out DIR         the previous clock hour, the rule only: the channels it hit in, to DIR/discord-vakt.json
    python3 tools/feedback/discord.py rapport --funn FUNN.json --fra DIR/discord-2026-12-20.json --out RAPPORT.md
                                                             checks the model's findings (the schema, its own words, every hit of
                                                             the rule accounted for) and writes the report with its three parts;
                                                             IKKE LAGET and the reasons when something does not hold
    python3 tools/feedback/discord.py merk --fra DIR/discord-*.json --n 50 --out MERK.csv
                                                             50 messages drawn for a person to label blind (funn, type, alvor)
    python3 tools/feedback/discord.py maal --fasit MERK.csv --modell MODELL.json
                                                             the model's labels against the person's
    python3 tools/feedback/discord.py --selftest

FUNN.json, written by the model:
    {"funn": [{"type": "teknisk", "omraade": "fiske", "alvor": 4, "kort": "in your own words", "meldinger": ["<id>", …]}, …],
     "ikke_funn": {"<id of a hit that is no finding>": "why, in your own words"}}
For lagre a finding may also have "id" (the number of the finding in «aapne» it is more of: that one grows, and no new one is made;
one that was set to fixed is opened again, one that was rejected counts on as it stands) and "dok" («svak» or «middels»: how well it is documented; left out, it is «middels» with two writers or a picture).

--test (before the command) uses the test project's store.
"""
import argparse, csv, datetime, glob, json, os, random, re, subprocess, sys, tempfile, time, urllib.error, urllib.request
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(ROOT, 'tools', 'triage'))
import notatskjema, viktighet

API = 'https://discord.com/api/v10'
EPOCH_MS = 1420070400000                     # Discord's epoch: an id is (ms since then) << 22
OSLO = ZoneInfo('Europe/Oslo')
TEXT = (0, 5)                                # text and announcement channels; threads and forums are not read yet
SAID = (0, 19)                               # an ordinary message and a reply; joins, pins and boosts are not something a player said
STAFF_BITS = 0x8 | 0x20 | 0x2000 | 0x2 | 0x4 | (1 << 40)   # administrator, manage server, manage messages, kick, ban, time out
MORNING = 7                                  # the hour (Norwegian time) the day before is read, as dagsmelding.py --bare-morgen
STOP_SEV = 4                                 # the severity from which a finding stops the game (notatskjema.SEV_TEXT)
# The channels Jonas chose 22.12.2026 («Den må lese: #feil-og-hjelp, #forslag-og-ønsker, #triks-og-tips, #generell-chat»; before: only
# the two for reports and wishes). DISCORD_KANALER=a,b reads others for one run; widening this list is a choice Jonas makes.
KANALER = ('feil-og-hjelp', 'forslag-og-ønsker', 'triks-og-tips', 'generell-chat')
PER_CHANNEL = 150                            # the messages of one channel in one reading; the rest wait an hour, the bookmark at the last one read
REPORT_MAX = 50000                           # the characters of one report sent to /admin: agent_run keeps the first 60 000 and
                                             # says nothing about the rest, so a longer morning's report goes as several
PUT_MAX = 1000                               # the findings the database takes in one storing (agent_discord_put). A full reading is
                                             # PER_CHANNEL messages in each channel, and each can be a finding of its own: it must fit
FIRST_HOURS = 24                             # a channel with no bookmark yet is read from this far back
OPEN_DAYS = 14                               # the findings the model matches the new messages against: the ones that grew this lately
DOK = ('svak', 'middels')                    # what the model may say of the documentation; «sterk» needs the error list (fase 2b)
TEST = False                                 # --test: the test project's store (the «test» block in src/data/cloud.json)

# The rule that needs no model: words and patterns a player uses when the game has stopped for them. It errs on the side of a hit: a
# hit only means that the message must be accounted for (a finding, or a reason why not), never that it is a finding. Norwegian with
# dialect spellings, Danish and English, since the players write all three.
STOP = (
    ('lagring eller konto', r'\bmist\w*|\bborte\b|\bvekk\b|forsv[aiu]n\w*|\bslett\w*|nullstil\w*|\bresat\w*|\blost\b|\bgone\b|disappear\w*|\bwiped?\b'
                            r'|logg\w* (meg |mæ |mig )?(ut|inn?)\b|(kom\w*|kj[eæø]m) (meg |mæ |mig |me )?ikk\w* inn?\b|can.?t log|logged out|lagr\w* ikk\w*|ikk\w* lagr\w*'),
    ('kjøp', r'\bbetal\w*|\btrukket\b.{0,30}\b(kr|krone\w*|penge\w*|kort\w*)\b|\bkjøp\w*\b.{0,60}\b(ikk\w* f[åa]tt|fikk ikk\w*|mangl\w*|aldri f[åa]tt)'
             r'|\brefund\w*|\bcharged\b|\bpaid\b|kvittering\w*|\bvipps\w*|\bstripe\b'),
    ('krasj eller heng', r'\bkrasj\w*|\bkræsj\w*|\bcrash\w*|(svart|hvit|blank|black|white) (skjerm|screen)|\bheng\w*|\bfrys\w*|\bfr[øo]s\b|\bfrosset\b|\bfreez\w*|\bfroze\w*'
                         r'|laste?r? ikk\w*|start\w* ikk\w*|[åa]pne\w* ikk\w*|\bstuck\b|won.?t (load|start|open)'),
    ('stopper spillet', r'f[åa]r ikk\w*|fikk ikk\w*|kan ikk\w*|klar\w* ikk\w*|g[åa]r ikk\w*|ikk\w* mulig|\bumulig\w*|ingen mulighet|can.?t\b|cannot\b|unable\b'
                        r'|virk\w* ikk\w*|funk\w* ikk\w*|funger\w* ikk\w*|ikk\w* (virk|funk|funger)\w*|\bødelagt\w*|\bbroken\b|doesn.?t work|not working'
                        r'|start\w* p[åa] nytt|begyn\w* p[åa] nytt|start\w* over|restart\w*'),
)
STOP_RX = tuple((name, re.compile(rx, re.I)) for name, rx in STOP)


def spillstopp(text):
    """The names of the rules the text hits ([] for none)."""
    return [name for name, rx in STOP_RX if rx.search(text or '')]


def snowflake(dt):
    """The lowest id a message written at dt (an aware datetime) can have."""
    return (int(dt.timestamp() * 1000) - EPOCH_MS) << 22


def when(mid):
    """When the message with this id was written (UTC)."""
    return datetime.datetime.fromtimestamp(((int(mid) >> 22) + EPOCH_MS) / 1000, datetime.timezone.utc)


def day_bounds(dato):
    """[start, end) in UTC of the Norwegian day dato ('2026-12-20'): 23 or 25 hours the nights the clock is moved."""
    d = datetime.date.fromisoformat(dato)
    a = datetime.datetime(d.year, d.month, d.day, tzinfo=OSLO); n = d + datetime.timedelta(days=1)
    b = datetime.datetime(n.year, n.month, n.day, tzinfo=OSLO)
    return a.astimezone(datetime.timezone.utc), b.astimezone(datetime.timezone.utc)


def hour_bounds(now):
    """[start, end) of the clock hour before now (an aware datetime): Driften runs once an hour, so the hours neither overlap nor leave a gap."""
    b = now.astimezone(datetime.timezone.utc).replace(minute=0, second=0, microsecond=0)
    return b - datetime.timedelta(hours=1), b


def api(path, _open=urllib.request.urlopen, _sleep=time.sleep):
    """GET from Discord, waiting as long as a 429 says (at most five times). The token comes from the proxy, or from DISCORD_BOT_TOKEN."""
    tok = os.environ.get('DISCORD_BOT_TOKEN', '')
    hdr = {'User-Agent': 'DiscordBot (lesebot, 1)', **({'Authorization': 'Bot ' + tok} if tok else {})}
    for _ in range(6):
        try:
            with _open(urllib.request.Request(API + path, headers=hdr), timeout=30) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            body = e.read().decode(errors='replace')[:300]
            if e.code == 429:
                try: wait = float(json.loads(body).get('retry_after', 1))
                except ValueError: wait = 1.0
                _sleep(min(30.0, wait) + 0.2); continue
            if e.code == 401:
                raise Stop('Discord tok ikke imot nøkkelen (401). Den ligger som nettverksnøkkel for discord.com i miljøet, med «Bot» foran; utenfor miljøet: DISCORD_BOT_TOKEN')
            raise Http(e.code, body)
        except urllib.error.URLError as e:
            raise Stop('når ikke discord.com: %s (er discord.com tillatt i miljøets nettverk?)' % e.reason)
    raise Stop('Discord ba om venting seks ganger på rad (429): %s' % path)


class Stop(Exception):
    """Something the routine reports in one line and goes on from."""


class Http(Exception):
    def __init__(self, code, body): super().__init__('HTTP %d %s' % (code, body)); self.code = code


def guild():
    """The one server the bot reads. More than one (the bot was added somewhere else) is refused unless DISCORD_GUILD names it."""
    want = os.environ.get('DISCORD_GUILD', '')
    gs = api('/users/@me/guilds')
    if want: gs = [g for g in gs if g['id'] == want]
    if len(gs) != 1:
        raise Stop('boten er på %d servere, og skal være på én: slå av «Public Bot» og ta den ut av de andre, eller sett DISCORD_GUILD' % len(gs))
    return gs[0]['id']


def wanted():
    env = os.environ.get('DISCORD_KANALER', '')
    return tuple(n.strip().lstrip('#') for n in env.split(',') if n.strip()) if env else KANALER


def channels(gid, only=None):
    """The text channels of the server that are to be read (only: their names), in the order they stand: [(id, name)]."""
    only = wanted() if only is None else only
    cs = [c for c in api('/guilds/%s/channels' % gid) if c.get('type') in TEXT and c.get('name') in only]
    return [(c['id'], c['name']) for c in sorted(cs, key=lambda c: (c.get('position', 0), int(c['id'])))]


def messages(cid, a, b):
    """The messages in the channel written in [a, b) (aware datetimes), oldest first. None when the bot may not read the channel."""
    lo, hi = snowflake(a), snowflake(b); out = []; after = lo - 1
    while True:
        try: page = api('/channels/%s/messages?limit=100&after=%d' % (cid, after))
        except Http as e:
            if e.code in (403, 404): return None
            raise
        if not page: break
        page.sort(key=lambda m: int(m['id']))
        out += [m for m in page if lo <= int(m['id']) < hi]
        if int(page[-1]['id']) >= hi or len(page) < 100: break
        after = int(page[-1]['id'])
    return out


def staff(gid, uids):
    """Those of uids who run the server: the owner, and members with a role that may moderate. No ids are kept in the repo for this."""
    if not uids: return set()
    may = {r['id'] for r in api('/guilds/%s/roles' % gid) if int(r.get('permissions') or 0) & STAFF_BITS}
    out = {api('/guilds/%s' % gid).get('owner_id')} & set(uids)
    for u in uids:
        try: m = api('/guilds/%s/members/%s' % (gid, u))
        except Http as e:
            if e.code in (403, 404): continue        # has left the server
            raise
        if may & set(m.get('roles') or ()): out.add(u)
    return out


class NoStore(Exception):
    """The store is not out where this runs (the tables come with a release, the Edge Function when Jonas deploys it): the routine goes
    as in fase 1 and says so in a line MERK, never FEIL."""


def store(op, _open=urllib.request.urlopen, **kw):
    """One call to the Edge Function discord-agent (supabase/functions/discord-agent has the operations). The token is the feedback
    agent's, added by the environment's proxy (or FEEDBACK_AGENT_TOKEN)."""
    cloud = json.load(open(os.path.join(ROOT, 'src', 'data', 'cloud.json'), encoding='utf-8'))
    url = (cloud['test']['supabaseUrl'] if TEST else cloud['supabaseUrl']).rstrip('/') + '/functions/v1/discord-agent'
    tok = os.environ.get('FEEDBACK_AGENT_TOKEN', '')
    hdr = {'Content-Type': 'application/json', **({'Authorization': 'Bearer ' + tok} if tok else {})}
    try:
        with _open(urllib.request.Request(url, data=json.dumps({'op': op, **kw}).encode(), method='POST', headers=hdr), timeout=120) as r:
            out = json.load(r)
    except urllib.error.HTTPError as e:
        body = e.read().decode(errors='replace')[:300]
        if e.code == 404: raise NoStore('Edge-funksjonen discord-agent er ikke lagt ut')
        if e.code == 401: raise Stop('lageret tok ikke imot nøkkelen (401): FEEDBACK_AGENT_TOKEN i miljøet er ikke den samme som i Supabase')
        try: out = json.loads(body)
        except ValueError: raise Stop('lageret %s: HTTP %d %s' % (op, e.code, body))
    except urllib.error.URLError as e:
        raise Stop('når ikke lageret: %s' % e.reason)
    if not out.get('ok'):
        why = str(out.get('why') or '')
        if re.search(r'could not find the function|does not exist|schema cache', why, re.I): raise NoStore('tabellene for Discord-funnene er ikke i databasen ennå')
        if why == 'unknown op': raise NoStore('discord-agent som er lagt ut, er eldre enn «%s»' % op)
        raise Stop('lageret %s: %s' % (op, why[:300]))
    return out.get('data')


def after(cid, last, cap=PER_CHANNEL):
    """The messages in the channel written after the message with id last, oldest first, at most cap of them (the oldest: the rest are
    read next time). None when the bot may not read the channel."""
    out = []; a = int(last)
    while len(out) < cap:
        try: page = api('/channels/%s/messages?limit=100&after=%d' % (cid, a))
        except Http as e:
            if e.code in (403, 404): return None
            raise
        if not page: break
        page.sort(key=lambda m: int(m['id'])); out += [m for m in page if int(m['id']) > a]
        if len(page) < 100: break
        a = int(page[-1]['id'])
    return out[:cap]


MENTION = re.compile(r'<@!?(\d+)>'); ROLE = re.compile(r'<@&\d+>'); CHAN = re.compile(r'<#\d+>')


def shape(per_channel, staff_ids=()):
    """The rows the model reads, oldest first across the channels: no names and no user ids. per_channel: [(channel id, name, messages)]."""
    raw = sorted(((m, cid, name) for cid, name, ms in per_channel for m in ms), key=lambda t: int(t[0]['id']))
    who = {}
    def alias(uid): return who.setdefault(uid, 'S%d' % (len(who) + 1))
    rows = []
    for m, cid, name in raw:
        if m.get('type') not in SAID: continue
        text = (m.get('content') or '').strip(); pics = len(m.get('attachments') or ())
        if not text and not pics: continue
        a = m['author']; me = alias(a['id'])
        text = MENTION.sub(lambda x: '@' + who.get(x.group(1), 'noen'), text)
        text = CHAN.sub('#kanal', ROLE.sub('@rolle', text))
        ref = (m.get('message_reference') or {}).get('message_id')
        rows.append({'id': m['id'], 'kanal': name, 'kanal_id': cid, 'tid': when(m['id']).astimezone(OSLO).strftime('%Y-%m-%d %H:%M'), 'hvem': me,
                     'stab': a['id'] in staff_ids or bool(a.get('bot')), 'svar_til': ref, 'tekst': text, 'bilder': pics,
                     'enige': sum(int(r.get('count') or 0) for r in m.get('reactions') or ())})
    return rows


def hits(rows):
    """The rule's hits among what the players wrote (the staff's own messages are answers, not reports)."""
    return [{'id': r['id'], 'regler': k} for r in rows for k in [spillstopp(r['tekst'])] if k and not r['stab']]


def context(rows, treff):
    """What the watch keeps: every message of the hour in the channels where the rule hit, so a hit is read with what came before and
    after it («mistet båten» and, two minutes later, «fant den» is no report)."""
    want = {h['id'] for h in treff}; chs = {r['kanal'] for r in rows if r['id'] in want}
    return [r for r in rows if r['kanal'] in chs]


def fetch(a, b):
    """Everything written in [a, b) in the channels that are read: {'server', 'kanaler', 'ulest', 'meldinger', 'treff'}."""
    gid = guild(); per = []; closed = []; cs = channels(gid)
    for cid, name in cs:
        ms = messages(cid, a, b)
        if ms is None: closed.append(name)
        else: per.append((cid, name, ms))
    uids = sorted({m['author']['id'] for _, _, ms in per for m in ms if not m['author'].get('bot')})
    rows = shape(per, staff(gid, uids))
    return {'server': gid, 'kanaler': [n for _, n, _ in per], 'ulest': closed, 'mangler': [n for n in wanted() if n not in {c[1] for c in cs}],
            'meldinger': rows, 'treff': hits(rows)}


def gaps(d):
    """The line that says a channel was not read (None when all were): the bot is not let in, or no channel has that name any more. Without
    it a watch that cannot read a channel looks like a quiet hour."""
    no = ['#%s (boten slipper ikke inn)' % n for n in d.get('ulest') or ()] + ['#%s (finnes ikke på serveren)' % n for n in d.get('mangler') or ()]
    return 'FEIL: Discord: ikke lest: %s' % ', '.join(no) if no else None


def outside(path):
    """The folder or file must be outside the repo: what the players wrote never goes into git."""
    if (os.path.abspath(path) + os.sep).startswith(ROOT + os.sep): raise Stop('--out må være utenfor repoet: det spillerne skriver, går aldri i git')
    return path


def save(d, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f: json.dump(d, f, ensure_ascii=False, indent=1)
    return path


def summary(d, path):
    rows = d['meldinger']
    return {'meldinger': len(rows), 'spillere': len({r['hvem'] for r in rows if not r['stab']}), 'kanaler': len(d['kanaler']), 'ulest': d['ulest'],
            'mangler': d.get('mangler') or [], 'treff': len(d['treff']), 'fil': path}


def hent(dato, out):
    a, b = day_bounds(dato); d = dict(fetch(a, b), dato=dato)
    path = save(d, os.path.join(outside(out), 'discord-%s.json' % dato))
    print('DISCORD %s' % json.dumps(dict(summary(d, path), dato=dato), ensure_ascii=False))
    if gaps(d): print(gaps(d))


def vakt(out, now=None):
    a, b = hour_bounds(now or datetime.datetime.now(datetime.timezone.utc)); d = fetch(a, b)
    d['timen'] = a.astimezone(OSLO).strftime('%Y-%m-%d %H'); d['meldinger'] = context(d['meldinger'], d['treff'])
    path = save(d, os.path.join(outside(out), 'discord-vakt.json'))
    print('DISCORD VAKT %s' % json.dumps({'timen': d['timen'], 'treff': len(d['treff']), 'ulest': d['ulest'], 'mangler': d['mangler'], 'fil': path}, ensure_ascii=False))
    if gaps(d): print(gaps(d))


# ---- the store (fase 2a): everything new since the bookmark, the findings as rows ----

def link(server, kanal_id, msg_id): return 'https://discord.com/channels/%s/%s/%s' % (server, kanal_id, msg_id)


def nye(out, now=None):
    """Everything written since each channel's bookmark, with the rule's hits and the open findings: what the model sorts this hour."""
    now = now or datetime.datetime.now(datetime.timezone.utc); marks = store('les') or {}
    gid = guild(); cs = channels(gid); per = []; closed = []; les = {}
    for cid, name in cs:
        fra = marks.get(cid)
        ms = after(cid, fra if fra else snowflake(now - datetime.timedelta(hours=FIRST_HOURS)) - 1)
        if ms is None: closed.append(name); continue
        per.append((cid, name, ms))
        if ms: les[cid] = {'kanal': name, 'fra': fra, 'til': ms[-1]['id']}
    uids = sorted({m['author']['id'] for _, _, ms in per for m in ms if not m['author'].get('bot')})
    rows = shape(per, staff(gid, uids))
    aapne = [dict({k: f.get(k) for k in ('id', 'type', 'omraade', 'alvor', 'kort', 'meldinger', 'status')}, lenke=link(f.get('server'), f.get('kanal_id'), f.get('msg_id')))
             for f in (store('list', days=OPEN_DAYS, lim=300) or [])] if rows else []   # also the closed ones: more of a fixed one opens it again (the database), more of a rejected one counts on
    d = {'server': gid, 'lest': now.astimezone(OSLO).strftime('%Y-%m-%d %H:%M'), 'kanaler': [n for _, n, _ in per], 'ulest': closed,
         'mangler': [n for n in wanted() if n not in {c[1] for c in cs}], 'meldinger': rows, 'treff': hits(rows), 'aapne': aapne, 'les': les}
    if not rows and les: store('put', funn=[], les=les)   # only joins, pins and empty messages: nothing to sort, and the bookmark moves
    path = save(d, os.path.join(outside(out), 'discord-nye.json'))
    print('DISCORD NYE %s' % json.dumps({'meldinger': len(rows), 'spillere': len({r['hvem'] for r in rows if not r['stab']}), 'treff': len(d['treff']), 'aapne': len(aapne),
                                         'ulest': closed, 'mangler': d['mangler'], 'fil': path}, ensure_ascii=False))
    if gaps(d): print(gaps(d))


def items(funn, d):
    """The checked findings as the store takes them: the counts from the messages (the players' own, never the staff's answers), and for
    a new finding where the first message stands. No text and no alias goes along."""
    by = {r['id']: r for r in d['meldinger']}; out = []
    for f in funn['funn']:
        rs = [by[i] for i in f['meldinger']]; pl = [r for r in rs if not r['stab']] or rs
        first = min(rs, key=lambda r: int(r['id'])); last = max(rs, key=lambda r: int(r['id'])); n = len({r['hvem'] for r in pl})
        it = {'type': f['type'], 'omraade': f['omraade'], 'alvor': f['alvor'], 'kort': f['kort'].strip(), 'meldinger': len(pl), 'skrivere': n,
              'enige': sum(r['enige'] for r in pl), 'siste': when(last['id']).isoformat(),
              'dok': f.get('dok') or ('middels' if n > 1 or any(r['bilder'] for r in pl) else 'svak')}
        if f.get('id') is not None: it['id'] = f['id']
        else: it.update(server=d['server'], kanal_id=first['kanal_id'], kanal=first['kanal'], msg_id=first['id'], ts=when(first['id']).isoformat())
        out.append(it)
    return out


def lagre(funn, d):
    """Stores the findings and moves the bookmarks in one call. Returns the lines to print: LAGRET {…}, then one line per finding that
    stops the game, heaviest first, with the link (the model's own words, never the players')."""
    its = items(funn, d); res = store('put', funn=its, les=d['les'])
    old = {a['id']: a for a in d.get('aapne') or []}; L = ['LAGRET %s' % json.dumps(res, ensure_ascii=False)]
    for it in sorted(its, key=lambda i: -i['alvor']):
        if it['alvor'] < STOP_SEV: continue
        url = old[it['id']]['lenke'] if 'id' in it else link(it['server'], it['kanal_id'], it['msg_id'])
        more = '' if 'id' not in it else ', åpnet igjen etter «Fikset»' if old[it['id']].get('status') == 'fixed' else ', vokser'
        L.append('ALVOR %d: %s: %s (%d meldinger%s) %s' % (it['alvor'], it['omraade'], it['kort'], it['meldinger'], more, url))
    return L


def morning_report(rows, fra, til, av=None, rettet=()):
    """The findings from the store, in Markdown, for the time from fra up to til (aware datetimes; a day, or more when a morning was
    missed). av: (this part, the parts, the findings in all) when the report is too long for one (report_parts). rows: agent_discord_dag's,
    the findings stored into in that time, each with «dag»: what those storings added, and whether one of them made the finding. The
    time is by when it was stored and is never rewritten, so a finding that grows again later is still in the report of the day it grew
    in. rettet: the findings that were set to fixed in that time and are with the players, with the PR («pr»), each with its link, so a
    person can tell the channel (the bot never writes there)."""
    T = datetime.datetime.fromisoformat
    L = sorted((dict(f, vekt=viktighet.weight(f['alvor'], f['skrivere'])) for f in rows if f.get('status') != 'no'), key=lambda f: (-f['vekt'], f['id']))
    def item(f, lnk):
        g = f['dag']; n = '%d meldinger fra %d skrivere' % (g['meldinger'], g['skrivere']) if g['meldinger'] > 1 else '1 melding'
        age = 'ny' if g['ny'] else 'vokser, først meldt %s, %d meldinger i alt' % (T(f['ts']).astimezone(OSLO).strftime('%d.%m'), f['meldinger'])
        return '- **[%d] %s:** %s (%s%s; #%s; %s; dokumentasjon %s)%s' % (f['alvor'], f['omraade'], f['kort'].strip(), n, ', %d reaksjoner' % g['enige'] if g['enige'] else '',
                                                                       f['kanal'], age, f['dok'], ' ' + link(f['server'], f['kanal_id'], f['msg_id']) if lnk else '')
    def part(title, fs, lnk=False, none='Ingen.'): return ['', '## %s' % title, ''] + ([item(f, lnk) for f in fs] or [none])
    stop = [f for f in L if f['alvor'] >= STOP_SEV]; rest = [f for f in L if f['alvor'] < STOP_SEV]
    kl = lambda t: t.astimezone(OSLO).strftime('%d.%m.%Y kl. %H.%M')
    out = ['# Discord, døgnet til %s' % kl(til) if til - fra == datetime.timedelta(days=1) else '# Discord, fra %s til %s' % (kl(fra), kl(til)), '',
           ('Del %d av %d: %d av %d funn, de tyngste i første del. ' % (av[0], av[1], len(L), av[2]) if av else '') +
           '%d funn fikk nye meldinger. Tallet i klammer er alvoret (1–5). Skriverne telles per lesing, uten å vite hvem de er. Det som er lest etter dette, står i /admin under Discord og kommer i morgen.' % len(L)]
    out += part('Spillstoppende', stop, True, 'Ingen dette døgnet.')
    out += part('Feil', [f for f in rest if f['type'] in ('teknisk', 'grunnstøting')], True)
    out += part('Ønsker og balanse', [f for f in rest if f['type'] in ('ønske', 'balanse')])
    out += part('Det spillerne liker', [f for f in rest if f['type'] == 'ros'], none='Ingen ros dette døgnet.')
    uklar = [f for f in rest if f['type'] == 'uklar']
    if uklar: out += part('Uklart', uklar, True)
    if rettet:
        out += ['', '## Rettet, først meldt på Discord', '', 'Ute hos spillerne. Svar gjerne i kanalen der det ble meldt; boten skriver aldri der selv.', '']
        out += ['- **%s:** %s (%sførst meldt %s i #%s) %s' % (f['omraade'], f['kort'].strip(), 'PR #%s; ' % f['pr'] if f.get('pr') else '', T(f['ts']).astimezone(OSLO).strftime('%d.%m'), f['kanal'],
                                                             link(f['server'], f['kanal_id'], f['msg_id'])) for f in rettet]
    return len(L), '\n'.join(out) + '\n'


def report_parts(rows, fra, til, rettet=()):
    """(the findings, [the report's texts]): one text when it is within what /admin stores of a report (REPORT_MAX), otherwise several,
    each within it, the heaviest findings in the first and what was fixed in the last (Codex on PR 946: a report of some hundred
    findings was cut where the store stops, and the rest was acknowledged as reported)."""
    rettet = list(rettet or []); n, text = morning_report(rows, fra, til, None, rettet)
    if len(text) <= REPORT_MAX: return n, [text]
    L = sorted((f for f in rows if f.get('status') != 'no'), key=lambda f: (-viktighet.weight(f['alvor'], f['skrivere']), f['id'])); groups = [[]]
    write = lambda g, av: morning_report([f for k, f in g if k == 'funn'], fra, til, av, [f for k, f in g if k == 'rettet'])[1]
    for f in [('funn', f) for f in L] + [('rettet', f) for f in rettet]:   # (9999: room for the widest numbers the heading can get)
        if groups[-1] and len(write(groups[-1] + [f], (9999, 9999, 9999))) > REPORT_MAX: groups.append([])
        groups[-1].append(f)
    return n, [write(g, (k, len(groups), n)) for k, g in enumerate(groups, 1)]


def day_end(now):
    """The end of the last whole day of storings: 06.30 Norwegian time, between two of the routine's hourly storings (they come just
    after the hour), so a storing never falls on the line."""
    local = now.astimezone(OSLO); til = local.replace(hour=MORNING - 1, minute=30, second=0, microsecond=0)
    return til if til <= local else til - datetime.timedelta(days=1)


def send(path):
    """The report in the file to /admin (the Agent tab), as agent.py run does it. The text never passes a shell here, so agent.py's
    guard against words lost in one (--likevel) cannot be what stops it. Stop when it was not sent."""
    r = subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'agent.py')] + (['--test'] if TEST else []) +
                       ['run', '--report', path, '--n', '0', '--likevel'], capture_output=True, text=True, timeout=180)
    if r.returncode != 0 or not r.stdout.startswith('report '): raise Stop('morgenrapporten ble ikke sendt til /admin (%s): den kommer igjen neste time' % ((r.stderr or r.stdout).strip()[-200:] or r.returncode))


def morgen(out, now=None, given=None):
    """The morning's report from the store, to OUT/discord-morgen.md. Returns the line DISCORD MORGEN {…}. given: the report that
    waits in the store ({fra, til, funn, rettet}, the routine's): it is sent to /admin when it has a finding or something fixed (in several parts when it is long:
    -2.md, -3.md …), and only then acknowledged in
    the store, so a report that was not sent (Stop) waits there and comes again the next hour (Codex on PR 946: acknowledged when it
    was given out, one whose answer was lost on the way was never sent). The other way round it can come twice: sent, and the
    acknowledgement lost. Without given (by hand) the last whole day is read, and nothing is sent or acknowledged."""
    T = datetime.datetime.fromisoformat
    if given: fra, til, rows = T(given['fra']), T(given['til']), given['funn']
    else:
        til = day_end(now or datetime.datetime.now(datetime.timezone.utc)); fra = til - datetime.timedelta(days=1)
        rows = store('dag', fra=fra.isoformat(), til=til.isoformat()) or []
    rettet = (given or {}).get('rettet') or []   # (a store from before fase 2b gives none)
    n, texts = report_parts(rows, fra, til, rettet); base = os.path.join(outside(out), 'discord-morgen'); os.makedirs(os.path.dirname(base), exist_ok=True)
    paths = [base + ('.md' if k == 1 else '-%d.md' % k) for k in range(1, len(texts) + 1)]
    for path, text in zip(paths, texts):
        with open(path, 'w', encoding='utf-8') as f: f.write(text)
    if given:   # (every part is sent before the report is acknowledged: one that fails leaves all of it waiting)
        for path in paths if n or rettet else []: send(path)
        store('kvitter', fra=given['fra'], til=given['til'])
    return 'DISCORD MORGEN %s' % json.dumps({'funn': n, 'rettet': len(rettet), 'fil': paths[0], 'deler': len(paths), 'sendt': bool(given and (n or rettet))}, ensure_ascii=False)


def rutine(out, now=None):
    """What Driften runs every hour: with the store, everything new, and the morning's report when one waits; without it, fase 1.
    The store is asked every hour for the day that ended 06.30 and gives everything since the last report that was acknowledged
    (Codex on PR 946: a report chosen by the clock of the run skipped a day, or sent one twice, when the runs started on different
    sides of a line), so a run that is late, missing or doubled changes nothing."""
    now = now or datetime.datetime.now(datetime.timezone.utc); local = now.astimezone(OSLO)
    try: nye(out, now)
    except NoStore as e:
        print('MERK: Discord-lageret er ikke ute (%s): går som før, med vakta hver time og hele døgnet i timen 07' % e)
        vakt(out, now)
        if local.hour == MORNING: hent((local.date() - datetime.timedelta(days=1)).isoformat(), out)
        return
    given = store('rapport', til=day_end(now).isoformat())
    if given: print(morgen(out, now, given))


# ---- the report: the model's findings, checked, in three parts ----

def check(funn, d, lager=False):
    """Why the findings cannot become a report ([] when they can): the schema, the model's own words, every hit accounted for. lager:
    the findings go to the store, where one may name the open finding it is more of (id) and how well it is documented (dok)."""
    if not isinstance(funn, dict) or not isinstance(funn.get('funn'), list): return ['fila må være {"funn": [...], "ikke_funn": {...}}']
    by = {r['id']: r for r in d['meldinger']}; err = []; used = set()
    if lager and len(funn['funn']) > PUT_MAX: return ['%d funn: høyst %d kan lagres i én lagring. Slå sammen det som er samme sak' % (len(funn['funn']), PUT_MAX)]
    for k, f in enumerate(funn['funn'], 1):
        if not isinstance(f, dict): err.append('funn %d: ikke et objekt' % k); continue
        ids = f.get('meldinger')
        if not isinstance(ids, list) or not ids or any(i not in by for i in ids):
            err.append('funn %d: «meldinger» må være id-ene til minst én melding i fila' % k); continue
        body = '\n'.join(by[i]['tekst'] for i in ids)
        m = {'type': f.get('type'), 'omraade': f.get('omraade'), 'alvor': f.get('alvor'), 'kort': f.get('kort'), 'penger': False, 'gjentakbar': None}
        err += ['funn %d: %s' % (k, e) for e in notatskjema.validate(m, body)]
        extra = set(f) - {'type', 'omraade', 'alvor', 'kort', 'meldinger'} - ({'id', 'dok'} if lager else set())
        if extra: err.append('funn %d: ukjente felt: %s' % (k, ', '.join(sorted(extra))))
        if lager and f.get('id') is not None and (isinstance(f['id'], bool) or f['id'] not in {a['id'] for a in d.get('aapne') or []}):
            err.append('funn %d: «id» må være nummeret til et funn i «aapne», eller utelates for et nytt funn' % k)
        if lager and f.get('dok') is not None and f['dok'] not in DOK: err.append('funn %d: «dok» må være %s' % (k, ' eller '.join(DOK)))
        used |= set(ids)
    no = funn.get('ikke_funn') or {}
    if not isinstance(no, dict): return err + ['«ikke_funn» må være {"<id>": "hvorfor"}']
    for h in d['treff']:
        i = h['id']
        if i in used: continue
        why = no.get(i)
        if not isinstance(why, str) or len(why.strip()) < 3:
            err.append('regelen slo til på melding %s (%s): den må stå i et funn, eller i «ikke_funn» med grunnen' % (i, ', '.join(h['regler'])))
        elif notatskjema.copies(why, by[i]['tekst']): err.append('ikke_funn %s: grunnen gjentar spillerens ord: skriv den med egne ord' % i)
    return err


def lines(funn, d):
    """The findings as the report shows them: each with its players, its agreement, where and when, heaviest first."""
    by = {r['id']: r for r in d['meldinger']}; out = []
    for f in funn['funn']:
        rs = [by[i] for i in f['meldinger']]; first = min(rs, key=lambda r: int(r['id']))
        n = max(1, len({r['hvem'] for r in rs if not r['stab']}))
        out.append(dict(f, spillere=n, enige=sum(r['enige'] for r in rs), kanal=first['kanal'], tid=first['tid'][11:].replace(':', '.'),
                        vekt=viktighet.weight(f['alvor'], n), lenke='https://discord.com/channels/%s/%s/%s' % (d['server'], first['kanal_id'], first['id'])))
    return sorted(out, key=lambda f: (-f['vekt'], f['tid']))


def report(funn, d):
    """The report in Markdown: what stops the game, errors and wishes, what the players like. Never a name, never the players' words."""
    L = lines(funn, d); rows = d['meldinger']
    def item(f, link):
        folk = '%d spillere' % f['spillere'] if f['spillere'] > 1 else '1 spiller'
        enig = ', %d reaksjoner' % f['enige'] if f['enige'] else ''
        return '- **[%d] %s:** %s (%s%s; #%s kl. %s)%s' % (f['alvor'], f['omraade'], f['kort'].strip(), folk, enig, f['kanal'], f['tid'], ' %s' % f['lenke'] if link else '')
    def part(title, fs, link=False, none='Ingen.'):
        return ['', '## %s' % title, ''] + ([item(f, link) for f in fs] or [none])
    stop = [f for f in L if f['alvor'] >= STOP_SEV]; rest = [f for f in L if f['alvor'] < STOP_SEV]
    out = ['# Discord %s' % d.get('dato', d.get('timen', '')), '',
           '%d meldinger fra %d spillere i %d kanaler, %d funn. Tallet i klammer er alvoret (1–5).' % (
               len(rows), len({r['hvem'] for r in rows if not r['stab']}), len(d['kanaler']), len(L))]
    if d.get('ulest'): out.append('Ikke lest (boten slipper ikke inn): %s.' % ', '.join('#' + n for n in d['ulest']))
    if d.get('mangler'): out.append('Ikke lest (finnes ikke på serveren): %s.' % ', '.join('#' + n for n in d['mangler']))
    out += part('Spillstoppende', stop, True, 'Ingen i dag.')
    out += part('Feil', [f for f in rest if f['type'] in ('teknisk', 'grunnstøting')], True)
    out += part('Ønsker og balanse', [f for f in rest if f['type'] in ('ønske', 'balanse')])
    out += part('Det spillerne liker', [f for f in rest if f['type'] == 'ros'], none='Ingen ros i dag.')
    uklar = [f for f in rest if f['type'] == 'uklar']
    if uklar: out += part('Uklart', uklar, True)
    no = funn.get('ikke_funn') or {}; ids = [h['id'] for h in d['treff'] if h['id'] in no and h['id'] not in {i for f in L for i in f['meldinger']}]
    if ids: out += ['', '## Regelen slo til, ikke funn', ''] + ['- %s' % no[i].strip() for i in ids]
    return '\n'.join(out) + '\n'


# ---- the measuring: a person's blind labels against the model's ----

COLS = ('nr', 'kanal', 'tid', 'tekst', 'funn (ja/nei)', 'type', 'alvor (1-5)')


def merk(files, n, out, seed=1):
    rows = [r for p in files for r in json.load(open(p, encoding='utf-8'))['meldinger'] if not r['stab'] and r['tekst']]
    rows = sorted({r['id']: r for r in rows}.values(), key=lambda r: int(r['id']))
    pick = sorted(random.Random(seed).sample(rows, min(n, len(rows))), key=lambda r: int(r['id']))
    with open(outside(out), 'w', encoding='utf-8-sig', newline='') as f:        # the BOM and the semicolon: a Norwegian Excel opens it right
        w = csv.writer(f, delimiter=';'); w.writerow(COLS)
        for k, r in enumerate(pick, 1): w.writerow([k, r['kanal'], r['tid'], r['tekst'], '', '', ''])
    key = os.path.splitext(out)[0] + '-nokkel.json'
    save({str(k): r['id'] for k, r in enumerate(pick, 1)}, key)
    print('MERK %d meldinger i %s (nøkkelen i %s). Typene: %s. Alvoret: %s' % (len(pick), out, key, ', '.join(notatskjema.KINDS),
          '; '.join('%d %s' % kv for kv in sorted(notatskjema.SEV_TEXT.items()))))


def yes(v): return str(v).strip().lower() in ('ja', 'j', 'yes', 'y', '1', 'true', 'x')


def read_labels(path):
    """{nr: {'funn', 'type', 'alvor'}} from the person's file; a row without ja or nei is not labelled yet."""
    out = {}
    with open(path, encoding='utf-8-sig', newline='') as f:
        for row in csv.DictReader(f, delimiter=';'):
            v = (row.get(COLS[4]) or '').strip()
            if not v: continue
            try: sev = int((row.get(COLS[6]) or '').strip() or 0)
            except ValueError: sev = 0
            out[str(row[COLS[0]]).strip()] = {'funn': yes(v), 'type': (row.get(COLS[5]) or '').strip().lower() or None, 'alvor': sev or None}
    return out


def compare(fasit, modell):
    """The numbers of the measuring, as (name, hits, of)."""
    both = [k for k in fasit if k in modell]
    f = [(fasit[k], modell[k]) for k in both]
    fy = [(a, b) for a, b in f if a['funn'] and b.get('funn')]
    stop = [(a, b) for a, b in f if a['funn'] and (a['alvor'] or 0) >= STOP_SEV]
    return [('funn eller prat', sum(1 for a, b in f if a['funn'] == bool(b.get('funn'))), len(f)),
            ('funn modellen ikke tok', sum(1 for a, b in f if a['funn'] and not b.get('funn')), sum(1 for a, _ in f if a['funn'])),
            ('typen (der begge sier funn)', sum(1 for a, b in fy if a['type'] and a['type'] == b.get('type')), sum(1 for a, _ in fy if a['type'])),
            ('alvoret likt', sum(1 for a, b in fy if a['alvor'] and a['alvor'] == b.get('alvor')), sum(1 for a, _ in fy if a['alvor'])),
            ('alvoret innen ett trinn', sum(1 for a, b in fy if a['alvor'] and abs(a['alvor'] - int(b.get('alvor') or 0)) <= 1), sum(1 for a, _ in fy if a['alvor'])),
            ('spillstoppende (4–5) som modellen også ga 4–5', sum(1 for a, b in stop if b.get('funn') and int(b.get('alvor') or 0) >= STOP_SEV), len(stop))]


def selftest():
    global api, store, send
    bad = 0
    def eq(name, got, want):
        nonlocal bad
        if got == want: print('OK', name)
        else: bad += 1; print('FEIL', name, got, '!=', want)
    utc = datetime.timezone.utc
    # the clock: a Norwegian winter day starts 23.00 UTC the evening before, and the night the clock is moved has 23 hours
    a, b = day_bounds('2026-12-20')
    eq('døgnet er norsk tid', (a.isoformat(), b.isoformat()), ('2026-12-19T23:00:00+00:00', '2026-12-20T23:00:00+00:00'))
    a2, b2 = day_bounds('2026-03-29')
    eq('natta klokka stilles, har 23 timer', (b2 - a2).total_seconds() / 3600, 23.0)
    eq('id-en bærer tiden', when(snowflake(a)), a)
    h = hour_bounds(datetime.datetime(2026, 12, 21, 9, 14, 3, tzinfo=utc))
    eq('vakta tar forrige hele time', (h[0].isoformat(), h[1].isoformat()), ('2026-12-21T08:00:00+00:00', '2026-12-21T09:00:00+00:00'))

    # the rule: made-up reports of the kinds that must never be sorted away, and ordinary talk that must not hit
    must = {'Ble kastet ut i går, og nå er hele vennelista tom og laget mitt borte': 'lagring eller konto',
            'jeg har mistet alt, båten og pengene': 'lagring eller konto', 'kjem mæ ikkje inn i spillet lenger': 'lagring eller konto',
            'I lost my boat after the update': 'lagring eller konto', 'Betalte for pakken men har ikke fått noe': 'kjøp',
            'kjøpte en ting i butikken i går og har aldri fått den': 'kjøp', 'spillet krasjer hver gang jeg åpner kartet': 'krasj eller heng',
            'alt fryser i flere sekunder når jeg trykker': 'krasj eller heng', 'bare svart skjerm etter innlogging': 'krasj eller heng',
            'Teinene har stått i tre døgn og jeg får ikke trukket dem': 'stopper spillet', 'har ingen mulighet til å levere fangsten': 'stopper spillet',
            'planen funker ikke, båten blir liggende': 'stopper spillet', 'måtte starte på nytt for å komme videre': 'stopper spillet',
            'the game is not working on my phone': 'stopper spillet'}
    eq('regelen tar det som stopper spillet', {t: k in spillstopp(t) for t, k in must.items()}, {t: True for t in must})
    talk = ('Fin fangst i dag, 400 kilo torsk utenfor Andøya', 'Hvor ser jeg prisene på mottaket?', 'Skulle gjerne hatt kveitegarn',
            'haha den var god', 'Takk for hjelpen!', 'Noen som vil være med i laget vårt?', 'Nydelig lys over fjorden i kveld')
    eq('regelen lar vanlig prat være', [spillstopp(t) for t in talk], [[] for _ in talk])

    # the fetching: pages of 100, whichever way Discord orders a page, and nothing outside [a, b)
    lo = snowflake(a)
    def msg(k, uid='1', text='hei', **kw): return dict({'id': str(lo + (k << 22)), 'type': 0, 'content': text, 'author': {'id': uid}}, **kw)
    alle = [msg(k) for k in range(230)] + [msg(24 * 3600 * 1000 + 5)]          # 230 within the day, one the day after
    asked = []
    def fake(path):
        asked.append(path); after = int(path.split('after=')[1])
        page = [m for m in alle if int(m['id']) > after][:100]
        return list(reversed(page))                                              # newest first, as Discord gives a page
    real = api; api = fake
    try:
        got = messages('7', a, b)
        eq('alle sidene hentes, og bare døgnet', (len(got), got[0]['id'], got[-1]['id'], len(asked)), (230, alle[0]['id'], alle[229]['id'], 3))
        def closed(path): raise Http(403, 'Missing Access')
        api = closed
        eq('en kanal boten ikke slipper inn i, er None og stopper ikke resten', messages('7', a, b), None)
        api = lambda path: [{'id': '5', 'type': 0, 'name': 'generell-chat', 'position': 0}, {'id': '6', 'type': 0, 'name': 'feil-og-hjelp', 'position': 2},
                            {'id': '7', 'type': 0, 'name': 'forslag-og-ønsker', 'position': 1}, {'id': '8', 'type': 2, 'name': 'feil-og-hjelp'},
                            {'id': '9', 'type': 0, 'name': 'spillbilder', 'position': 3}, {'id': '10', 'type': 0, 'name': 'triks-og-tips', 'position': 4},
                            {'id': '11', 'type': 5, 'name': 'nyheter', 'position': 5}]
        eq('bare de fire kanalene Jonas valgte, leses', (channels('1'), channels('1', ('spillbilder',))),
           ([('5', 'generell-chat'), ('7', 'forslag-og-ønsker'), ('6', 'feil-og-hjelp'), ('10', 'triks-og-tips')], [('9', 'spillbilder')]))
        # a channel that is not read must be said, also by the watch: a watch that cannot read #feil-og-hjelp and says «treff: 0» is
        # a watch that is off without anyone knowing (Codex on #903, 22.12.2026)
        def halv(path):
            if path == '/users/@me/guilds': return [{'id': '1'}]
            if path == '/guilds/1/channels': return [{'id': '6', 'type': 0, 'name': 'feil-og-hjelp'}, {'id': '7', 'type': 0, 'name': 'forslag-og-ønsker'}, {'id': '5', 'type': 0, 'name': 'generell-chat'}]
            if path.startswith('/channels/6/'): raise Http(403, 'Missing Access')
            if path.startswith('/channels/'): return []
            return {} if path == '/guilds/1' else []
        api = halv
        import contextlib, io
        buf = io.StringIO()
        with tempfile.TemporaryDirectory() as td, contextlib.redirect_stdout(buf): vakt(td, datetime.datetime(2026, 12, 21, 9, 14, tzinfo=utc))
        ut = buf.getvalue().splitlines()
        eq('vakta sier fra om en kanal den ikke fikk lest, og en som ikke finnes', [l[:6] for l in ut] + ['feil-og-hjelp' in ut[-1], 'triks-og-tips' in ut[-1]], ['DISCOR', 'FEIL: ', True, True])
        def hel(path): return [] if path.startswith('/channels/6/') else halv(path) if path != '/guilds/1/channels' else halv(path) + [{'id': '10', 'type': 0, 'name': 'triks-og-tips'}]
        api = hel; buf = io.StringIO()
        with tempfile.TemporaryDirectory() as td, contextlib.redirect_stdout(buf): vakt(td, datetime.datetime(2026, 12, 21, 9, 14, tzinfo=utc))
        eq('en vakt som leste alle fire, har ingen feillinje', [l[:12] for l in buf.getvalue().splitlines()], ['DISCORD VAKT'])
        api = lambda path: [{'id': '1'}, {'id': '2'}]
        try: guild(); two = 'ingen feil'
        except Stop as e: two = 'stoppet'
        eq('to servere nektes', two, 'stoppet')
    finally: api = real

    # a 429 waits as long as Discord says and tries again
    class R:
        def __init__(s, v): s.v = v
        def __enter__(s): return s
        def __exit__(s, *a): return False
        def read(s): return json.dumps(s.v).encode()
    calls = []; slept = []
    def opener(req, timeout=0):
        calls.append(req.full_url)
        if len(calls) == 1:
            import io
            raise urllib.error.HTTPError(req.full_url, 429, 'Too Many', {}, io.BytesIO(b'{"retry_after": 0.5}'))
        return R({'ok': 1})
    eq('429: vent og prøv igjen', (api('/x', _open=opener, _sleep=slept.append), len(calls), slept), ({'ok': 1}, 2, [0.7]))

    # the rows: no names and no user ids, the staff marked, joins left out
    per = [('10', 'feil', [msg(1, '111', 'får ikke trukket garna <@222> <@999> <#5> <@&6>', reactions=[{'count': 2}, {'count': 1}]),
                           msg(3, '222', 'skal se på det', message_reference={'message_id': str(lo + (1 << 22))}), dict(msg(4, '333', ''), type=7)]),
           ('11', 'prat', [msg(2, '222', 'God morgen'), msg(5, '111', '', attachments=[{}])])]
    rows = shape(per, {'222'})
    eq('radene: alias etter første melding, ingen id-er, stab merket', [(r['kanal'], r['hvem'], r['stab'], r['tekst'], r['bilder'], r['enige']) for r in rows],
       [('feil', 'S1', False, 'får ikke trukket garna @noen @noen #kanal @rolle', 0, 3), ('prat', 'S2', True, 'God morgen', 0, 0),
        ('feil', 'S2', True, 'skal se på det', 0, 0), ('prat', 'S1', False, '', 1, 0)])
    eq('ingen bruker-id i fila', any('111' in json.dumps(r) or '222' in json.dumps(r) for r in rows), False)
    eq('vakta beholder hele samtalen i kanalen der regelen slo til', [(r['kanal'], r['hvem']) for r in context(rows, hits(rows))], [('feil', 'S1'), ('feil', 'S2')])
    eq('treffene er spillernes, ikke stabens', hits(rows + [dict(rows[1], id='9', tekst='vi fikk ikke rettet det i går')]), [{'id': rows[0]['id'], 'regler': ['stopper spillet']}])

    # the report: refused when a hit is not accounted for, when the schema breaks, and when the model repeats the player's words
    d = {'server': '1', 'dato': '2026-12-20', 'kanaler': ['feil', 'prat'], 'ulest': [], 'meldinger': rows, 'treff': hits(rows)}
    i0, i3 = rows[0]['id'], rows[3]['id']
    ok = {'funn': [{'type': 'teknisk', 'omraade': 'fiske', 'alvor': 4, 'kort': 'Garn som står ute, lar seg ikke hale inn', 'meldinger': [i0]}]}
    eq('et regeltreff som ikke er gjort rede for, stopper rapporten', [e[:23] for e in check({'funn': []}, d)], ['regelen slo til på meld'])
    eq('et treff med en grunn går', check({'funn': [], 'ikke_funn': {i0: 'Et spørsmål om redskap, besvart av staben'}}, d), [])
    eq('grunnen kan ikke være spillerens ord', len(check({'funn': [], 'ikke_funn': {i0: 'får ikke trukket garna noen noen kanal'}}, d)), 1)
    eq('et funn som holder', check(ok, d), [])
    eq('skjemaet: type, område, alvor', len(check({'funn': [dict(ok['funn'][0], type='klage', omraade='havet', alvor=9)]}, d)), 3)
    eq('kort med spillerens ord nektes', len(check({'funn': [dict(ok['funn'][0], kort='Han får ikke trukket garna noen noen kanal rolle')]}, d)), 1)
    eq('en melding som ikke finnes', len(check({'funn': [dict(ok['funn'][0], meldinger=['404'])], 'ikke_funn': {i0: 'ikke en feil i spillet'}}, d)), 1)
    full = {'funn': ok['funn'] + [{'type': 'ros', 'omraade': 'grafikk og ytelse', 'alvor': 1, 'kort': 'Liker lyset om kvelden', 'meldinger': [i3]},
                                  {'type': 'ønske', 'omraade': 'båt og utstyr', 'alvor': 1, 'kort': 'Vil lagre redskap på land', 'meldinger': [i3]}]}
    rep = report(full, d)
    eq('rapporten har de tre delene i rekkefølge', [l for l in rep.split('\n') if l.startswith('## ')],
       ['## Spillstoppende', '## Feil', '## Ønsker og balanse', '## Det spillerne liker'])
    eq('det spillstoppende står under sin overskrift, med lenke og uten navn',
       (rep.split('## Feil')[0].count('- **[4] fiske:** Garn som står ute'), 'https://discord.com/channels/1/10/%s' % i0 in rep, 'S1' in rep, 'trukket' in rep), (1, True, False, False))
    eq('uten funn sier hver del det', report({'funn': [], 'ikke_funn': {i0: 'Ikke en feil i spillet'}}, d).count('Ingen'), 4)

    # the measuring
    fas = {'1': {'funn': True, 'type': 'teknisk', 'alvor': 5}, '2': {'funn': False, 'type': None, 'alvor': None}, '3': {'funn': True, 'type': 'ønske', 'alvor': 1},
           '4': {'funn': True, 'type': 'teknisk', 'alvor': 3}}
    mod = {'1': {'funn': True, 'type': 'teknisk', 'alvor': 4}, '2': {'funn': True, 'type': 'ros', 'alvor': 1}, '3': {'funn': True, 'type': 'balanse', 'alvor': 1},
           '4': {'funn': False}}
    eq('målingen teller', [(h, n) for _, h, n in compare(fas, mod)], [(2, 4), (1, 3), (1, 2), (1, 2), (2, 2), (1, 1)])
    with tempfile.TemporaryDirectory() as t:
        p = save(d, os.path.join(t, 'discord-x.json')); c = os.path.join(t, 'merk.csv')
        old = sys.stdout; sys.stdout = open(os.devnull, 'w')
        try: merk([p], 50, c)
        finally: sys.stdout.close(); sys.stdout = old
        txt = open(c, encoding='utf-8-sig').read().replace(';;;', ';ja;teknisk;4', 1)
        open(c, 'w', encoding='utf-8-sig', newline='').write(txt)
        eq('fila til merking: bare spillernes tekst, og det som er merket, leses', (txt.count('\n'), read_labels(c), list(json.load(open(os.path.join(t, 'merk-nokkel.json'))).values())),
           (2, {'1': {'funn': True, 'type': 'teknisk', 'alvor': 4}}, [i0]))
    # ---- the store (fase 2a): the bookmark, the findings as rows, the routine with and without the store ----
    import contextlib, io
    real_api, real_store = api, store
    def printed(fn, *a, **k):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf): fn(*a, **k)
        return buf.getvalue().splitlines()
    nu = datetime.datetime(2026, 12, 21, 9, 14, tzinfo=utc); base = snowflake(nu - datetime.timedelta(hours=2))
    def m2(k, uid='1', text='hei', **kw): return dict({'id': str(base + (k << 22)), 'type': 0, 'content': text, 'author': {'id': uid}}, **kw)
    kan = {'6': [m2(1, '111', 'gammel, lest før'), m2(5, '111', 'får ikke trukket teinene fra sjarken'), m2(6, '222', 'vi ser på det'), m2(7, '333', 'samme her', attachments=[{}])],
           '7': [m2(8, '333', 'kunne vi fått en maks-knapp', reactions=[{'count': 3}])]}
    def api2(path):
        if path == '/users/@me/guilds': return [{'id': '1'}]
        if path == '/guilds/1/channels': return [{'id': '6', 'type': 0, 'name': 'feil-og-hjelp'}, {'id': '7', 'type': 0, 'name': 'forslag-og-ønsker'},
                                                 {'id': '5', 'type': 0, 'name': 'generell-chat'}, {'id': '10', 'type': 0, 'name': 'triks-og-tips'}]
        if path == '/guilds/1/roles': return [{'id': '90', 'permissions': '8'}]
        if path == '/guilds/1': return {'owner_id': '999'}
        if path.startswith('/guilds/1/members/'): return {'roles': ['90'] if path.endswith('/222') else []}
        mm = re.match(r'/channels/(\d+)/messages\?limit=100&after=(\d+)', path)
        if mm: return sorted((x for x in kan.get(mm.group(1), []) if int(x['id']) > int(mm.group(2))), key=lambda x: -int(x['id']))[-100:]
        raise Http(404, path)
    puts = []; dager = []; spurt = []; meldt = ['2026-12-20T05:30:00+00:00']; venter = []; sendt = []; real_send = send; lager = {'les': {'6': kan['6'][0]['id']},
                        'list': [dict(x, ts='2026-12-20T07:00:00+00:00', siste='2026-12-21T07:00:00+00:00', server='1', kanal_id='7', kanal='forslag-og-ønsker', dok='svak', skrivere=1, enige=0)
                                 for x in ({'id': 41, 'type': 'ønske', 'omraade': 'knapper og skjerm', 'alvor': 1, 'kort': 'En knapp som fyller inn det meste', 'meldinger': 4, 'status': 'fixed', 'msg_id': '777'},
                                           {'id': 42, 'type': 'uklar', 'omraade': 'annet', 'alvor': 1, 'kort': 'Avvist av Jonas', 'meldinger': 1, 'status': 'no', 'msg_id': '778'})]}
    def store2(op, **kw):
        if op == 'put': puts.append(kw); return {'nye': sum(1 for f in kw['funn'] if 'id' not in f), 'vokst': sum(1 for f in kw['funn'] if 'id' in f)}
        if op == 'dag': dager.append(kw); return []
        if op == 'rapport':   # as the database: the time since the last acknowledged report, until it is acknowledged
            spurt.append(kw['til']); T = datetime.datetime.fromisoformat
            return None if T(kw['til']) <= T(meldt[-1]) else {'fra': meldt[-1], 'til': kw['til'], 'funn': venter[:]}
        if op == 'kvitter': meldt.append(kw['til']); return True
        return lager[op]
    def send2(path):
        if sendt and sendt[-1] == 'feiler': sendt.pop(); raise Stop('morgenrapporten ble ikke sendt til /admin')
        sendt.append(open(path, encoding='utf-8').read().splitlines()[0])
    api, store, send = api2, store2, send2
    try:
        eq('etter lesemerket: bare det nyere, eldst først, og høyst taket', ([x['id'] for x in after('6', kan['6'][0]['id'])], len(after('6', kan['6'][0]['id'], cap=2))),
           ([x['id'] for x in kan['6'][1:]], 2))
        with tempfile.TemporaryDirectory() as td:
            ut = printed(nye, td, nu); dn = json.load(open(os.path.join(td, 'discord-nye.json'), encoding='utf-8'))
            eq('nye: alt etter lesemerket, en kanal uten merke fra et døgn tilbake, og merket flyttes ikke før funnene er lagret',
               (ut[0][:11], dn['les'], [r['tekst'][:6] for r in dn['meldinger']], len(dn['treff']), puts),
               ('DISCORD NYE', {'6': {'kanal': 'feil-og-hjelp', 'fra': kan['6'][0]['id'], 'til': kan['6'][3]['id']}, '7': {'kanal': 'forslag-og-ønsker', 'fra': None, 'til': kan['7'][0]['id']}},
                ['får ik', 'vi ser', 'samme ', 'kunne '], 1, []))
            eq('de kjente funnene følger med til modellen med status og lenke, også de lukkede', [(a['id'], a['status'], a['lenke']) for a in dn['aapne']],
               [(41, 'fixed', 'https://discord.com/channels/1/7/777'), (42, 'no', 'https://discord.com/channels/1/7/778')])
            ids = [r['id'] for r in dn['meldinger']]
            f1 = {'type': 'teknisk', 'omraade': 'fiske', 'alvor': 4, 'kort': 'Teiner lar seg ikke hale inn fra små båter', 'meldinger': ids[:3]}
            f2 = {'type': 'ønske', 'omraade': 'knapper og skjerm', 'alvor': 1, 'kort': 'En knapp som fyller inn det meste', 'meldinger': [ids[3]], 'id': 41, 'dok': 'middels'}
            eq('lagringen tar «id» og «dok», rapporten gjør ikke', (check({'funn': [f1, f2]}, dn, lager=True), len(check({'funn': [f1, f2]}, dn))), ([], 1))
            eq('et funn som vokser, må peke på et funn lageret kjenner', [e[8:12] for e in check({'funn': [f1, dict(f2, id=43)]}, dn, lager=True)], ['«id»'])
            alle = {'funn': [dict(f1, meldinger=[i]) for i in ids] * (PUT_MAX // len(ids)), 'ikke_funn': {}}
            eq('en full lesing der hver melding er sitt eget funn, får plass i én lagring, og flere funn enn databasen tar, nektes med grunnen',
               (PER_CHANNEL * len(KANALER) <= PUT_MAX, check(alle, dn, lager=True), [e[:9] for e in check(dict(alle, funn=alle['funn'] + [f1]), dn, lager=True)]), (True, [], ['%d funn' % (PUT_MAX + 1)]))
            eq('«sterk» er ikke modellens å sette', [e[8:13] for e in check({'funn': [dict(f1, dok='sterk'), f2]}, dn, lager=True)], ['«dok»'])
            its = items({'funn': [f1, f2]}, dn)
            eq('det som lagres: tellingen uten stabens svar, første melding for et nytt funn, bare nummeret for et som vokser',
               [(i.get('id'), i.get('msg_id'), i['meldinger'], i['skrivere'], i['enige'], i['dok']) for i in its], [(None, ids[0], 2, 2, 0, 'middels'), (41, None, 1, 1, 3, 'middels')])
            eq('ingen tekst og ingen alias i det som lagres', [w for w in ('teinene', 'maks-knapp', 'S1', 'S2', 'hvem', 'tekst') if w in json.dumps(its, ensure_ascii=False)], [])
            igjen = lagre({'funn': [dict(f2, alvor=4)], 'ikke_funn': {}}, dict(dn, les={}))[1]; puts.pop()
            eq('nye meldinger på et funn som var satt til Fikset, sies som åpnet igjen', (igjen[:8], 'åpnet igjen etter «Fikset»' in igjen, igjen.endswith('https://discord.com/channels/1/7/777')), ('ALVOR 4:', True, True))
            ln = lagre({'funn': [f1, f2]}, dn)
            eq('lagre: funnene og lesemerkene i ett kall, og en linje for det som stopper spillet',
               (ln[0], [l[:8] for l in ln[1:]], ln[1].endswith('https://discord.com/channels/1/6/%s' % ids[0]), puts[-1]['les'] == dn['les'], len(puts)),
               ('LAGRET {"nye": 1, "vokst": 1}', ['ALVOR 4:'], True, True, 1))
        kan2 = dict(kan); kan = {'6': [m2(1), dict(m2(9), type=7)]}
        with tempfile.TemporaryDirectory() as td:
            n0 = len(puts); printed(nye, td, nu)
            eq('bare en innmelding: ingenting å sortere, og lesemerket flyttes', (len(puts) - n0, puts[-1]['funn'], puts[-1]['les']['6']['til']), (1, [], str(base + (9 << 22))))
        kan = kan2
        def nostore(op, **kw): raise NoStore('tabellene for Discord-funnene er ikke i databasen ennå')
        with tempfile.TemporaryDirectory() as td:
            R = lambda d, h, m: [l.split(' {')[0] for l in printed(rutine, td, datetime.datetime(2026, 12, d, h, m, tzinfo=utc))]   # (UTC: Norwegian time is an hour later)
            med = [R(21, 5, 15), R(21, 6, 15), R(21, 6, 45), R(21, 14, 0), R(22, 6, 45), R(23, 6, 2), R(23, 6, 58), R(25, 9, 0)]
            hode = open(os.path.join(td, 'discord-morgen.md'), encoding='utf-8').read().splitlines()[0]; tomme = (sendt[:], len(meldt)); m2 = meldt[-2:]
            # a day with a finding: the report is sent and then acknowledged; when the sending fails, it waits and comes the next hour
            venter.append(dict(lager['list'][0], status='new', dag={'ny': True, 'meldinger': 2, 'skrivere': 2, 'enige': 0})); sendt.append('feiler')
            try: R(26, 6, 5); feil = 'ingen feil'
            except Stop as e: feil = str(e)[:30]
            etter_feil = (len(meldt), sendt[:]); n_for = len(sendt)   # (and a report in parts: when the second part fails, none is acknowledged)
            venter.extend(dict(venter[0], id=100 + k, kort='Funn nummer %d ' % k + 'x' * 170) for k in range(600))
            def send3(path):
                if path.endswith('-2.md') and not delt: delt.append(1); raise Stop('morgenrapporten ble ikke sendt til /admin')
                sendt.append('del')
            delt = []; send = send3
            try: R(26, 6, 30); feil2 = 'ingen feil'
            except Stop: feil2 = 'stopp'
            antall = len(glob.glob(os.path.join(td, 'discord-morgen*.md'))); delvis = (feil2, len(meldt), len(sendt) - n_for); del sendt[n_for:]; send = send2; del venter[1:]; igjen = [printed(rutine, td, datetime.datetime(2026, 12, 26, 7, 5, tzinfo=utc))[-1].split(' {')[1], R(26, 8, 5)]
            morgen(td, datetime.datetime(2026, 12, 27, 9, 0, tzinfo=utc))   # (by hand, a day the routine has not asked for yet)
            kl7 = datetime.datetime(2026, 12, 21, 6, 58, tzinfo=utc)   # 07.58 Norwegian time
            store = nostore
            uten = [l.split(' {')[0][:12] for l in printed(rutine, td, nu)]; uten7 = [l.split(' {')[0][:12] for l in printed(rutine, td, kl7)]
        N, M = ['DISCORD NYE'], ['DISCORD NYE', 'DISCORD MORGEN']
        eq('rutinen med lageret: alt nytt hver time, og morgenrapporten én gang per døgn uansett når i timen kjøringene starter (før og etter halv, to i samme time, en dag uten)',
           med, [N, M, N, N, M, M, N, M])
        eq('lageret spørres hver time om døgnet som sluttet 06.30 norsk tid, og det som gis ut etter en dag uten rapport, går fra forrige rapport',
           (spurt[:3], m2, hode), (['2026-12-20T06:30:00+01:00', '2026-12-21T06:30:00+01:00', '2026-12-21T06:30:00+01:00'], ['2026-12-23T06:30:00+01:00', '2026-12-25T06:30:00+01:00'],
                                             '# Discord, fra 23.12.2026 kl. 06.30 til 25.12.2026 kl. 06.30'))
        eq('en rapport uten funn sendes ikke, men kvitteres', tomme, ([], 5))
        eq('en rapport som ikke ble sendt, kvitteres ikke: den venter i lageret og sendes neste time, og så ikke igjen',
           (feil, etter_feil, '"sendt": true' in igjen[0], igjen[1], sendt, len(meldt)), ('morgenrapporten ble ikke sendt', (5, []), True, N, ['# Discord, døgnet til 26.12.2026 kl. 06.30'], 6))
        eq('en rapport i flere deler kvitteres ikke før alle delene er sendt', (antall > 1, delvis), (True, ('stopp', 5, 1)))
        eq('morgenrapporten for hånd leser siste hele døgn uten å sende eller kvittere', ([(k['fra'], k['til']) for k in dager], len(meldt), len(sendt)), ([('2026-12-26T06:30:00+01:00', '2026-12-27T06:30:00+01:00')], 6, 1))
        eq('rutinen uten lageret: sier det i en MERK-linje og går som i fase 1', (uten, uten7), (['MERK: Discor', 'DISCORD VAKT'], ['MERK: Discor', 'DISCORD VAKT', 'DISCORD']))
    finally: api, store, send = real_api, real_store, real_send
    class Ran:
        def __init__(self, rc, out): self.returncode, self.stdout, self.stderr = rc, out, ''
    real_run = subprocess.run; kalt = []
    def sending(rc, out):
        subprocess.run = lambda a, **k: (kalt.append(a[2:]), Ran(rc, out))[1]
        try: send('/x/r.md'); return 'sendt'
        except Stop: return 'stopp'
        finally: subprocess.run = real_run
    eq('sendingen: bare «report N» med kode 0 fra agent.py er sendt, alt annet stopper (og rapporten venter)',
       ([sending(0, 'report 41\n'), sending(1, ''), sending(0, 'IKKE SENDT: linje 3'), sending(1, 'report 41\n')], kalt[0]), (['sendt', 'stopp', 'stopp', 'stopp'], ['run', '--report', '/x/r.md', '--n', '0', '--likevel']))
    class R2:
        def __init__(self, o): self.o = o
        def __enter__(self): return self
        def __exit__(self, *a): return False
        def read(self): return json.dumps(self.o).encode()
    def svar(o=None, code=0):
        def op(req, timeout=0):
            if code: raise urllib.error.HTTPError(req.full_url, code, 'x', {}, io.BytesIO(json.dumps(o or {}).encode()))
            return R2(o)
        return op
    def utfall(o=None, code=0):
        try: return store('les', _open=svar(o, code))
        except NoStore: return 'ikke ute'
        except Stop: return 'stopp'
    eq('lageret: svaret, og «ikke ute» når funksjonen eller tabellene mangler, ellers en feil',
       [utfall({'ok': True, 'data': {'6': '9'}}), utfall(code=404), utfall({'ok': False, 'why': 'Could not find the function public.agent_discord_les without parameters in the schema cache'}, 400),
        utfall({'ok': False, 'why': 'a finding does not hold the schema'}, 400), utfall(code=401)], [{'6': '9'}, 'ikke ute', 'ikke ute', 'stopp', 'stopp'])
    eq('lageret: en dør fra før en ny operasjon er «ikke ute», ikke en feil', utfall({'ok': False, 'why': 'unknown op'}, 400), 'ikke ute')
    rad = lambda **k: dict({'id': 1, 'ts': '2026-12-21T07:00:00+00:00', 'siste': '2026-12-21T08:00:00+00:00', 'server': '1', 'kanal_id': '6', 'kanal': 'feil-og-hjelp', 'msg_id': '5',
                            'type': 'teknisk', 'omraade': 'fiske', 'alvor': 4, 'kort': 'Teiner lar seg ikke hale inn', 'dok': 'middels', 'meldinger': 3, 'skrivere': 2, 'enige': 1, 'status': 'new'}, **k)
    dag = lambda **k: dict({'ny': True, 'meldinger': 3, 'skrivere': 2, 'enige': 1}, **k)
    nr, mr = morning_report([rad(meldinger=9, skrivere=5, dag=dag()), rad(id=2, alvor=1, type='ros', kort='Lyden av motoren', ts='2026-12-19T07:00:00+00:00', meldinger=7, dag=dag(ny=False, meldinger=1, skrivere=1, enige=0)),
                             rad(id=3, status='no', kort='Avvist', dag=dag())], datetime.datetime(2026, 12, 20, 5, 30, tzinfo=utc), datetime.datetime(2026, 12, 21, 5, 30, tzinfo=utc))
    eq('morgenrapporten fra lageret: det døgnet la til, det spillstoppende først med lenke, nytt og voksende skilt, det avviste ute',
       (nr, mr.splitlines()[0], mr.split('## Feil')[0].count('- **[4] fiske:** Teiner lar seg ikke hale inn (3 meldinger fra 2 skrivere, 1 reaksjoner; #feil-og-hjelp; ny; dokumentasjon middels) https://discord.com/channels/1/6/5'),
        '(1 melding; #feil-og-hjelp; vokser, først meldt 19.12, 7 meldinger i alt; dokumentasjon middels)' in mr, 'Avvist' in mr), (2, '# Discord, døgnet til 21.12.2026 kl. 06.30', 1, True, False))
    # what was fixed and is with the players now, first told on Discord (fase 2b): its own part, so the channel can be told by a person
    fer = lambda **k: dict({'id': 7, 'ts': '2026-12-19T07:00:00+00:00', 'server': '1', 'kanal_id': '6', 'kanal': 'feil-og-hjelp', 'msg_id': '5', 'type': 'teknisk', 'omraade': 'fiske', 'alvor': 3,
                            'kort': 'Teiner lar seg ikke hale inn', 'pr': 505}, **k)
    d0, d1 = datetime.datetime(2026, 12, 20, 5, 30, tzinfo=utc), datetime.datetime(2026, 12, 21, 5, 30, tzinfo=utc)
    nf, tf = report_parts([], d0, d1, [fer(), fer(id=8, pr=None, kort='Noe annet')])
    eq('morgenrapporten: det som er rettet, står for seg med lenke, også uten nye funn', (nf, '## Rettet, først meldt på Discord' in tf[0],
        '- **fiske:** Teiner lar seg ikke hale inn (PR #505; først meldt 19.12 i #feil-og-hjelp) https://discord.com/channels/1/6/5' in tf[0], '- **fiske:** Noe annet (først meldt 19.12 i #feil-og-hjelp) https' in tf[0],
        'Rettet, først' in report_parts([rad(dag=dag())], d0, d1)[1][0]), (0, True, True, True, False))
    n9, t9 = report_parts([rad(id=k, kort='Funn nummer %d ' % k + 'x' * 170, dag=dag()) for k in range(1, 301)], d0, d1, [fer(id=k, kort='Rettet nummer %d ' % k + 'x' * 170) for k in range(1, 201)])
    eq('en lang rapport med mye rettet: alt står i nøyaktig én del, og hver får plass', (n9, all(len(t) <= REPORT_MAX for t in t9), sorted(int(x) for t in t9 for x in re.findall(r'Funn nummer (\d+) ', t)) == list(range(1, 301)),
        sorted(int(x) for t in t9 for x in re.findall(r'Rettet nummer (\d+) ', t)) == list(range(1, 201))), (300, True, True, True))
    kalte = []; real_store, real_send = store, send
    store, send = lambda op, **kw: kalte.append(op), lambda path: kalte.append(open(path, encoding='utf-8').read().count('PR #505'))
    try:
        with tempfile.TemporaryDirectory() as td: svarte = morgen(td, None, {'fra': d0.isoformat(), 'til': d1.isoformat(), 'funn': [], 'rettet': [fer()]})
    finally: store, send = real_store, real_send
    eq('en morgen med bare noe rettet sendes også, og kvitteres etterpå', (kalte, '"sendt": true' in svarte), ([1, 'kvitter'], True))
    mange = [rad(id=k, alvor=1 + k % 5, kort='Funn nummer %d ' % k + 'x' * 170, dag=dag()) for k in range(1, 601)]
    fra6, til6 = datetime.datetime(2026, 12, 20, 5, 30, tzinfo=utc), datetime.datetime(2026, 12, 21, 5, 30, tzinfo=utc)
    n6, deler = report_parts(mange, fra6, til6); en = report_parts(mange[:3], fra6, til6)
    eq('en morgenrapport lengre enn /admin lagrer, deles: hver del får plass, hvert funn står i nøyaktig én, de tyngste først, og en kort er én',
       (n6, len(deler) > 1, all(len(t) <= REPORT_MAX for t in deler), sorted(int(x) for t in deler for x in re.findall(r'Funn nummer (\d+) ', t)) == list(range(1, 601)),
        deler[0].splitlines()[2][:12], '[5]' in deler[0] and '[5]' not in deler[-1], len(en[1]), 'Del ' in en[1][0]),
       (600, True, True, True, 'Del 1 av %d: ' % len(deler), True, 1, False))
    de = lambda d, h, m: day_end(datetime.datetime(2026, 12, d, h, m, tzinfo=utc)).strftime('%d. %H.%M')   # (UTC in, Norwegian time out: an hour later)
    eq('døgnet slutter 06.30 norsk tid, likt for hver kjøring fram til neste morgen',
       [de(21, 6, 0), de(21, 6, 15), de(21, 6, 59), de(22, 6, 45), de(22, 6, 2), de(23, 6, 15)], ['21. 06.30', '21. 06.30', '21. 06.30', '22. 06.30', '22. 06.30', '23. 06.30'])
    eq('for hånd: før 06.30 er det gårsdagens døgn som er over, senere på dagen dagens', [de(21, 5, 29), de(21, 5, 30), de(21, 14, 0)], ['20. 06.30', '21. 06.30', '21. 06.30'])
    try: outside(os.path.join(ROOT, 'tmp', 'x')); inne = 'ingen feil'
    except Stop: inne = 'stoppet'
    eq('ingenting skrives inne i repoet', inne, 'stoppet')
    print(('FEIL discord selftest: %d' % bad) if bad else 'OK discord selftest')
    return 1 if bad else 0


def main():
    if '--selftest' in sys.argv: return selftest()
    global TEST
    ap = argparse.ArgumentParser(); ap.add_argument('--test', action='store_true'); sub = ap.add_subparsers(dest='cmd', required=True)
    tmp = os.path.join(tempfile.gettempdir(), 'dsb-discord')
    for name in ('rutine', 'vakt', 'nye', 'morgen'): sub.add_parser(name).add_argument('--out', default=tmp)
    lg = sub.add_parser('lagre'); lg.add_argument('--funn', required=True); lg.add_argument('--fra', required=True)
    h = sub.add_parser('hent'); h.add_argument('--dato', required=True); h.add_argument('--out', default=tmp)
    r = sub.add_parser('rapport'); r.add_argument('--funn', required=True); r.add_argument('--fra', required=True); r.add_argument('--out', required=True)
    m = sub.add_parser('merk'); m.add_argument('--fra', nargs='+', required=True); m.add_argument('--n', type=int, default=50); m.add_argument('--out', required=True)
    m.add_argument('--seed', type=int, default=1)
    c = sub.add_parser('maal'); c.add_argument('--fasit', required=True); c.add_argument('--modell', required=True)
    o = ap.parse_args(); TEST = o.test
    try:
        if o.cmd == 'hent': hent(o.dato, o.out)
        elif o.cmd == 'nye': nye(o.out)
        elif o.cmd == 'morgen': print(morgen(o.out))
        elif o.cmd == 'lagre':
            d = json.load(open(o.fra, encoding='utf-8')); funn = json.load(open(o.funn, encoding='utf-8'))
            err = check(funn, d, lager=True)
            if err:
                print('IKKE LAGRET: %d ting holder ikke' % len(err)); print('\n'.join('- ' + e for e in err)); return 1
            print('\n'.join(lagre(funn, d)))
        elif o.cmd == 'vakt': vakt(o.out)
        elif o.cmd == 'rutine': rutine(o.out)
        elif o.cmd == 'rapport':
            d = json.load(open(o.fra, encoding='utf-8')); funn = json.load(open(o.funn, encoding='utf-8'))
            err = check(funn, d)
            if err:
                print('IKKE LAGET: %d ting holder ikke' % len(err)); print('\n'.join('- ' + e for e in err)); return 1
            with open(outside(o.out), 'w', encoding='utf-8') as f: f.write(report(funn, d))
            print('RAPPORT %s (%d funn, %d spillstoppende)' % (o.out, len(funn['funn']), sum(1 for f in funn['funn'] if f['alvor'] >= STOP_SEV)))
        elif o.cmd == 'merk':
            merk([p for g in o.fra for p in sorted(glob.glob(g))], o.n, o.out, o.seed)
        elif o.cmd == 'maal':
            fas = read_labels(o.fasit); mod = json.load(open(o.modell, encoding='utf-8'))
            print('MÅLT %d merkede meldinger (%d av dem har modellen merket)' % (len(fas), sum(1 for k in fas if k in mod)))
            for name, hit, n in compare(fas, mod): print('- %s: %d av %d%s' % (name, hit, n, ' (%d %%)' % round(100 * hit / n) if n else ''))
    except NoStore as e:
        print('MERK: Discord-lageret er ikke ute (%s)' % e); return 1
    except (Stop, Http) as e:
        print('FEIL: Discord: %s' % e); return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
