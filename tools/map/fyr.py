#!/usr/bin/env python3
# The lighthouses along the whole coast for the missions «Bilde for Kystposten» (core/09g-turer.js turFoto, 07.10.2026): the named
# lights of the newest sjomerker- release (release.py marks(), from OpenStreetMap's seamark tags, in the national frame) that are
# lighthouses and not harbour, pier, leading or range lights: a major light, a range of 10 nautical miles or more, or «fyr» in the name.
#   python3 tools/map/fyr.py   ->  src/data/fyr.json  [[x km, y km, height m, name], ...]
# The saves keep a lighthouse by its place in this list (core/09m-kystkart.js, core/09h-press.js), so the ones there stay where they are
# and as they are, and a new one comes last (step 347: Andenes, Utsira and Ona).
import json, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
from release import marks
import rett
BAD = re.compile(r'molo|innflygning|havnefyr|bifyr|lykt|lanterne|overr?ett|ledfyr|ledlykt|øvre|nedre|kirke|tårn|bøye|stake|\d|[, ]N[ØV]?$|[, ]S[ØV]?$', re.I)
def main():
    f = marks()
    if not f: sys.exit('no sjomerker release')
    D = json.load(open(f)); rett.merker(D); L = D['lights']   # (with the lights the release lacks, as game.py has them)
    out, seen = [], []
    for q in L:
        name = (q[7] or '').strip()
        if not name or BAD.search(name) or q[2] < 8 or q[1] < 0: continue   # not Svalbard (north of the frame)
        if not (q[6] == 'M' or q[3] >= 10 or 'fyr' in name.lower()): continue
        if any(n == name and abs(x - q[0]) < 2 and abs(y - q[1]) < 2 for x, y, n in seen): continue   # one of each
        seen.append((q[0], q[1], name)); out.append([round(q[0], 3), round(q[1], 3), round(q[2], 1), name])
    out.sort(key=lambda r: (r[1], r[0]))
    dst = os.path.join(os.path.dirname(__file__), '..', '..', 'src', 'data', 'fyr.json'); har = json.load(open(dst, encoding='utf-8'))
    borte = [h for h in har if not any(h[3] == q[3] and abs(h[0] - q[0]) < 2 and abs(h[1] - q[1]) < 2 for q in out)]
    nye = [q for q in out if not any(h[3] == q[3] and abs(h[0] - q[0]) < 2 and abs(h[1] - q[1]) < 2 for h in har)]
    out = har + nye
    json.dump(out, open(dst, 'w'), ensure_ascii=False, separators=(',', ':'))
    print(json.dumps({'nye': nye, 'ikke lenger i kilden (står)': borte}, ensure_ascii=False))
    print(json.dumps({'fyr': len(out), 'kb': round(os.path.getsize(dst) / 1e3, 1), 'from': os.path.basename(os.path.dirname(f))}))
if __name__ == '__main__': main()
