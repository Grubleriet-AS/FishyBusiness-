#!/usr/bin/env python3
"""The place names a fiskarlag cannot have as its name (Fiskarlag 2 FL1, steg 198; docs/planer/fiskarlag-2.md V3 A).

The game shows a lag as «Fiskarlaget <name>», so a lag named after a place would read as a real local fiskarlag («Vardø Fiskarlag»,
«Finnmark Fiskarlag»). The list is the municipalities and counties of the game's harbours (tools/regions/fylke.json), the places of the
plants, the yards and the shops (src/data/mottak.json, src/data/steder.json), Senja's harbours and the regions below. Lower case, hyphens as spaces. Prints the SQL array for lag2_place() in supabase/migrations/20261207200000_lag2.sql:

    python3 tools/lag/steder.py          the array, one line
    python3 tools/lag/steder.py --n      how many names
"""
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
REGIONS = ('norge', 'noreg', 'norway', 'nord norge', 'sør norge', 'sor norge', 'midt norge', 'vest norge', 'øst norge', 'vestlandet', 'sørlandet', 'østlandet', 'nordland', 'troms',
           'finnmark', 'nord troms', 'sør troms', 'midt troms', 'øst finnmark', 'vest finnmark', 'lofoten', 'vesterålen', 'senja', 'helgeland', 'salten', 'ofoten', 'varanger',
           'hålogaland', 'nordkalotten', 'trøndelag', 'nord trøndelag', 'sør trøndelag', 'fosen', 'namdal', 'nordmøre', 'romsdal', 'sunnmøre', 'møre', 'møre og romsdal',
           'sogn og fjordane', 'sogn', 'fjordane', 'sunnfjord', 'nordfjord', 'hordaland', 'sunnhordland', 'nordhordland', 'ryfylke', 'jæren', 'dalane', 'lista', 'agder',
           'aust agder', 'vest agder', 'skagerrak', 'oslofjorden', 'svalbard', 'bjørnøya', 'jan mayen', 'barentshavet', 'norskehavet', 'nordsjøen', 'kysten')
SENJA = ['Finnsnes', 'Botnhamn', 'Husøy', 'Senjahopen', 'Gryllefjord', 'Sommarøy', 'Brensholmen', 'Torsken', 'Frovåg', 'Vangshamn', 'Mefjordvær', 'Fjordgård', 'Skaland', 'Hamn']


def norm(s):
    return re.sub(r'\s+', ' ', re.sub(r'[-–/,.()]', ' ', str(s).lower())).strip()


def names():
    out = set()
    f = json.load(open(os.path.join(ROOT, 'tools', 'regions', 'fylke.json'), encoding='utf-8'))
    for v in f.values(): out.add(norm(v['kommune'])); out.add(norm(v['fylke']))
    for r in json.load(open(os.path.join(ROOT, 'src', 'data', 'mottak.json'), encoding='utf-8'))['m']:   # (v: the place, k: the municipality)
        for n in (r.get('v'), r.get('k')):
            if n: out.add(norm(n))
    for r in json.load(open(os.path.join(ROOT, 'src', 'data', 'steder.json'), encoding='utf-8'))['r']:   # (the last of the row is the name)
        if r and isinstance(r[-1], str): out.add(norm(r[-1]))
    for n in SENJA + list(REGIONS): out.add(norm(n))
    return sorted(n for n in out if re.fullmatch(r'[a-zæøå0-9 ]{2,24}', n))


if __name__ == '__main__':
    ns = names()
    if '--n' in sys.argv: print(len(ns))
    else: print("array[" + ','.join("'%s'" % n for n in ns) + "]")
