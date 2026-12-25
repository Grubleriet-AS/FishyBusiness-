#!/usr/bin/env python3
"""How much a player's feedback weighs, in one place (AT2, docs/planer/admin-tilbakemeldinger.md; the order in «Live-drift» in CLAUDE.md).

The weight: the severity (1-5, tools/feedback/notatskjema.py SEV_TEXT) x the reach (1 + log2 of the different players: the second player
adds as much as the first, the hundredth little) x 2 at the start (under an hour played or in the tutorial: the first ten minutes cannot be
read from the report, which has the hours played only in bands; meta.t is the shared world clock, minutes since 05.10.2026, not time played) x 1.5 over 20 hours (the players who stay). The model counts the
players; it never writes a weight (tools/feedback/agent.py note, tools/triage/klynge.py).

The importance: the weight halved for every seven days since the latest report, so what players still meet comes first. The weight
decides whether something is fixed at all (klynge.py MIN_FIX), the importance only the order: nothing old falls out of the queue.

    python3 tools/triage/viktighet.py --selftest
"""
import datetime, math, sys

HALF_DAYS = 7
VETERAN = ('20-100 t', '100+ t')


def reach(players):
    return 1 + math.log2(max(1, int(players or 1)))


def factor(start=False, veteran=False):
    return (2.0 if start else 1.0) * (1.5 if veteran else 1.0)


def weight(alvor, players=1, start=False, veteran=False):
    return round(float(alvor) * reach(players) * factor(start, veteran), 1)


def at_start(row):
    """Under an hour played (the band) or in the tutorial (the topic, or meta.tut: the tutorial step it was sent from)."""
    return row.get('topic') == 'tut' or bool((row.get('meta') or {}).get('tut')) or row.get('played') == '<1 t'


def veteran(row):
    return row.get('played') in VETERAN


INCIDENT = 'grunnstøting'


def of_row(row, alvor, players=1, kind=None):
    """A feedback's weight. The game's own grounding reports weigh their severity alone: they belong to Autonav and are not fixed one by
    one, and heavier they filled the window of the 150 heaviest notes the queue is read from (28.11.2026, 88 of them with weight 5)."""
    if kind == INCIDENT: return weight(alvor)
    return weight(alvor, players, at_start(row), veteran(row))


def of_funn(f):
    """A finding from Discord (alvor, skrivere) weighs as a report from a player with more than 20 hours. Jonas 23.12.2026: «Jeg stoler
    litt mer på tilbakemeldingene jeg får via discord fordi spillerne som er der virker å være kjernespillerne som spiller mye, og de
    diskuterer ofte seg i mellom». The weight follows the place it was written, never who wrote it, and the writers in a talk about the
    same count as players do. The same in the database: discord_vekt (supabase/migrations/20261223020000_discord_saker.sql)."""
    return weight(f['alvor'], f.get('skrivere'), veteran=True)


def importance(w, last, now):
    """The weight halved for every HALF_DAYS since last (a datetime, without a zone read as UTC; None or later than now: not halved)."""
    if last and last.tzinfo is None: last = last.replace(tzinfo=datetime.timezone.utc)
    days = max(0.0, (now - last).total_seconds() / 86400) if last else 0.0
    return round(float(w or 0) * 0.5 ** (days / HALF_DAYS), 2)


def selftest():
    bad = 0
    def eq(name, got, want):
        nonlocal bad
        if got == want: print('OK', name)
        else: bad += 1; print('FEIL', name, got, '!=', want)
    now = datetime.datetime(2026, 12, 9, 12, tzinfo=datetime.timezone.utc); day = datetime.timedelta(days=1)
    eq('én spiller: alvoret', (weight(3), weight(5), weight(1)), (3.0, 5.0, 1.0))
    eq('rekkevidden: to spillere dobler, fire tredobler', (weight(3, 2), weight(3, 4), weight(3, 0)), (6.0, 9.0, 3.0))
    eq('starten × 2, over 20 timer × 1,5', (weight(3, 1, True), weight(3, 1, False, True), weight(2, 1, True, True)), (6.0, 4.5, 6.0))
    eq('starten fra raden (verdensklokka meta.t teller ikke)', [at_start(r) for r in ({'meta': {'t': 30}}, {'meta': {'tut': 'dock'}}, {'topic': 'tut'},
                                                   {'played': '<1 t'}, {'played': '1-5 t', 'meta': {'tut': None}}, {})], [False, True, True, True, False, False])
    eq('grunnstøtingene veier bare alvoret', (of_row({'played': '100+ t', 'meta': {'t': 5}}, 2, 3, INCIDENT), of_row({'played': '100+ t'}, 2, 1, 'teknisk')), (2.0, 3.0))
    eq('over 20 timer fra raden', (veteran({'played': '20-100 t'}), veteran({'played': '100+ t'}), veteran({'played': '5-20 t'})), (True, True, False))
    eq('et funn fra Discord veier som en rapport fra en med over 20 timer, og en samtale mer enn én melding',
       (of_funn({'alvor': 3, 'skrivere': 1}), of_row({'played': '20-100 t'}, 3), of_funn({'alvor': 3, 'skrivere': 4}), of_funn({'alvor': 2})), (4.5, 4.5, 13.5, 3.0))
    eq('viktigheten halveres hver sjuende dag', (importance(8, now, now), importance(8, now - 7 * day, now), importance(8, now - 14 * day, now),
                                                importance(8, now - 3.5 * day, now), importance(8, (now - 7 * day).replace(tzinfo=None), now),
                                                importance(8, None, now), importance(8, now + day, now)), (8.0, 4.0, 2.0, 5.66, 4.0, 8.0, 8.0))
    print(('FEIL viktighet selftest: %d' % bad) if bad else 'OK viktighet selftest')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(selftest() if '--selftest' in sys.argv else (print(__doc__) or 0))
