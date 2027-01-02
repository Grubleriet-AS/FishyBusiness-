# Driftsplan 4, D4-1c (docs/planer/start/D4-1c.md, 02.01.2027): does the game work out the very same thing in two builds? What makes the
# time away play faster must not change what it gives. The same companies, the same luck (a seeded Math.random) and the same start, played
# with the game closed in each build, and after every game minute a number made of the whole state: the boats, the holds, the money, the
# gear, the crews, the plans, the log, the market, and how many random numbers have been drawn. The first minute that differs is printed,
# with the fields that differ.
#   python3 tests/driftsplan4/plansamme.py <dist before> <dist after> [name ...] [--dager 7]
# «OK» a company: every minute is the same. Seen red with a build where one constant was changed in its tenth decimal (see the plan document).
# The same build given twice shows that the harness itself is the same from run to run.
import argparse, asyncio, json, os, subprocess, sys
os.environ.setdefault('KYST_LITE', '1')
HERE = os.path.dirname(os.path.abspath(__file__))

NORD, MIDT, SOR = (70.664, 23.68), (63.72, 8.83), (58.03, 7.45)
def co(c, *b, **k): return [dict(t=t, rig=r, la=c[0], lo=c[1], **k) for t, r in b]
# name: (the date (year, month from 0, day) or None for 6 March, the boats)
CASES = {
    'nord':   (None, co(NORD, ('sjark', 'line'), ('sjark', 'garn'), ('kyst15', 'garn'), ('skiff', 'juksa'), ('hurtigsjark', 'line'))),
    'midt':   (None, co(MIDT, ('sjark', 'garn'), ('garnsjark', 'garn'), ('sjark', 'line'), ('skiff', 'juksa'))),
    'sor':    (None, co(SOR, ('sjark', 'garn'), ('teinekat', 'teiner'), ('sjark', 'juksa'))),
    'vinter': ((2028, 0, 8), co(NORD, ('sjark', 'line'), ('kyst21', 'garn'))),          # rough seas: the breaking waves, the turning back
    'vest':   ((2028, 10, 20), co((61.93, 5.1), ('kyst15', 'line'), ('sjark', 'garn'))),  # Stad in the autumn
    'sommer': ((2028, 6, 1), co(MIDT, ('teinekat', 'teiner'), ('sjark', 'juksa'))),
    'ombord': (None, co(NORD, ('sjark', 'line'), me=True)),                               # with the player aboard
}

MARK = r"""window.SAMME = (() => {
  const hash = s => { let a = 0x811c9dc5, b = 0x1b873593; for (let i = 0; i < s.length; i++){ const c = s.charCodeAt(i); a = Math.imul(a ^ c, 0x01000193); b = Math.imul(b ^ c, 0x85ebca6b); b ^= b >>> 13; } return (a >>> 0).toString(36) + (b >>> 0).toString(36); };
  // (not the machine's own clock, and not what only the screen keeps)
  const SKIP = {lastReal:1, psayLast:1};
  // (a field nobody has set and one set to nothing are the same, and so is the order they were made in: a panel drawn between two minutes
  // writes S.boat.byc = null)
  // (obsK, the key a leg was last checked under, counts how many packs of the chart's things and of the sea marks have come over the net,
  // VEC.ver and MARKS.ver: that goes by how busy the machine is, not by the build. The two counts are left out, the way itself is not)
  const norm = v => { if (Array.isArray(v)) return v.map(norm); if (!v || typeof v !== 'object') return v; const o = {}; for (const k of Object.keys(v).sort()) if (v[k] != null) o[k] = k === 'obsK' ? String(v[k]).split('|').filter((x, i) => i !== 2 && i !== 3).join('|') : norm(v[k]); return o; };
  const text = v => JSON.stringify(norm(v)) || 'null';
  const fields = () => { const O = {}; for (const k of Object.keys(S).sort()) if (!SKIP[k]) O[k] = hash(text(S[k])); return O; };
  let R = null;
  // the quick number of a minute: what moves; the whole state every hour
  const quick = () => { let s = S.t + '|' + S.cash + '|' + R.rnd; storeVessel(curVessel()); for (const v of S.fleet){ const b = vget(v, 'boat'), o = vget(v, 'ops') || {}; s += '|' + v.id + text(b) + text(vget(v, 'hold')) + text(vget(v, 'crew')) + text(o.run) + text(o.stats); } s += text(S.sets) + text(S.log && S.log[0]); return hash(s); };
  // (the lines the screen writes between the minutes, by the machine's clock, are left out: what the people at the plant say to you; and the
  // look for new badges six seconds after the start, 11-boot.js: the minutes' own look, achMinute, is left)
  // (the badges' own number, which the days' dangers are drawn from too, mobRnd, is drawn when the screen first asks for the badges: fixed)
  let IN = false; function start(){ achState().seed = 7; R = {rnd:0, q:[], f:[]}; const st = step, lg = log, ms = msg, ac = achCheck; window.achCheck = function(){ if (IN) return ac.apply(this, arguments); }; window.log = function(){ if (IN) return lg.apply(this, arguments); }; window.msg = function(){ if (IN) return ms.apply(this, arguments); };
    window.step = function(){ const m = Math.random, d = Date.now; Math.random = () => { R.rnd++; return m(); }; Date.now = () => 1.8e12; IN = true; try { st(); } finally { IN = false; Math.random = m; Date.now = d; } R.q.push(quick()); if (S.t % 60 === 0){ R.f.push([S.t, fields()]); } if (R.keep && S.t === R.keep) R.full = JSON.stringify(S); };
    R.stop = () => { window.step = st; }; }
  return {start, hash, keep:t => { R.keep = t; }, end:() => { R.stop(); return {q:R.q, f:R.f, rnd:R.rnd, full:R.full || null, t:S.t}; }};
})();"""

async def one(name, days, keep):
    sys.argv = sys.argv[:1]
    from playwright.async_api import async_playwright
    import _planlab as LAB
    from _env import boot
    date, L = CASES[name]; errs = []
    async with async_playwright() as p:
        b, pg = await LAB.page(p, errs, boot); await pg.evaluate(MARK)
        # (the plan's places get their names from the machine's clock, plan2Sid: it stands still while the plans are made and in every minute)
        await pg.evaluate("window.NOW0 = Date.now; Date.now = () => 1.8e12")
        made = await pg.evaluate("([L, d]) => LAB.fleet(L, 5, d ? Math.round((Date.UTC(...d) - EPOCH) / 6e4) : null)", [L, date])
        await pg.evaluate("Date.now = NOW0")
        await pg.evaluate("t => { SAMME.start(); if (t) SAMME.keep(t); }", keep)
        T = await pg.evaluate("n => LAB.play(n, 'closed', 5)", days * 1440); R = await pg.evaluate("SAMME.end()")
        R['why'] = [m['why'] for m in made]; R['left'] = T['left']; R['busy'] = T['busy']; R['errs'] = errs
        R['trips'] = await pg.evaluate("S.fleet.map(v => ((vget(v, 'ops') || {stats:{sum:{trips:0}}}).stats.sum.trips))"); R['cash'] = await pg.evaluate("Math.round(S.cash)")
        R['hs'] = await pg.evaluate("S.fleet.map(v => Math.round(10 * hsAt(vget(v, 'boat').pos, S.t / 60)) / 10)")
        await b.close()
    return R

def run(dist, name, days, keep=0):
    env = dict(os.environ, KYST_DIST=dist); out = subprocess.run([sys.executable, os.path.abspath(__file__), '--en', name, '--dager', str(days), '--keep', str(keep)], env=env, capture_output=True, text=True)
    for l in out.stdout.splitlines():
        if l.startswith('{'): return json.loads(l)
    raise SystemExit(f'{name} on {dist}: {out.stdout[-800:]}{out.stderr[-1500:]}')

def diff(a, b, at=''):   # where two states differ, the first few
    if type(a) != type(b): return [f'{at}: {str(a)[:60]} / {str(b)[:60]}']
    if isinstance(a, dict): return [x for k in sorted(set(a) | set(b)) for x in diff(a.get(k), b.get(k), f'{at}.{k}')]
    if isinstance(a, list):
        if len(a) != len(b): return [f'{at}: {len(a)} / {len(b)} elements']
        return [x for i, (x1, x2) in enumerate(zip(a, b)) for x in diff(x1, x2, f'{at}[{i}]')]
    return [] if a == b else [f'{at}: {str(a)[:60]} / {str(b)[:60]}']

def main():
    A = argparse.ArgumentParser(); A.add_argument('dist', nargs='*'); A.add_argument('--dager', type=int, default=7); A.add_argument('--en'); A.add_argument('--keep', type=int, default=0); a = A.parse_args()
    if a.en: print(json.dumps(asyncio.run(one(a.en, a.dager, a.keep)))); return
    if len(a.dist) < 2: raise SystemExit('two builds are needed: <dist before> <dist after>')
    D1, D2, names = os.path.abspath(a.dist[0]), os.path.abspath(a.dist[1]), a.dist[2:] or list(CASES); bad = 0
    for n in names:
        R1, R2 = run(D1, n, a.dager), run(D2, n, a.dager); i = next((i for i, (x, y) in enumerate(zip(R1['q'], R2['q'])) if x != y), None)
        f = next(((t, [k for k in F1 if F1[k] != F2.get(k)] + [k for k in F2 if k not in F1]) for (t, F1), (_, F2) in zip(R1['f'], R2['f']) if F1 != F2), None)
        same = i is None and f is None and len(R1['q']) == len(R2['q']) == a.dager * 1440 and R1['rnd'] == R2['rnd'] and not R1['errs'] and not R2['errs']; bad += not same
        print(('OK   ' if same else 'FEIL ') + f"{n}: {len(R2['q'])} minutter, {len(R2['trips'])} båter, turer {R2['trips']}, {R2['cash']} kr, {R2['rnd']} tilfeldige tall; regning {R1['busy'] / 1000:.1f} -> {R2['busy'] / 1000:.1f} s" + (f"; uten plan: {[w for w in R2['why'] if w]}" if any(R2['why']) else '') + (f"; sidefeil {R1['errs'][:2]} {R2['errs'][:2]}" if R1['errs'] or R2['errs'] else ''), flush=True)
        if not same and (i is not None or f):
            t = R1['t'] - a.dager * 1440 + i + 1 if i is not None else f[0]; F1, F2 = (json.loads(run(d, n, a.dager, t)['full']) for d in (D1, D2))
            print((f'     første ulike minutt: nr. {i + 1}' if i is not None else f'     ulik hver time fra {t}: {f[1]}') + f', tilfeldige tall {R1["rnd"]} / {R2["rnd"]}; ulike felt: ' + '; '.join(diff(F1, F2)[:12]))
    print(f'{len(names) - bad} OK, {bad} FEIL')
    sys.exit(bool(bad))
if __name__ == '__main__': main()
