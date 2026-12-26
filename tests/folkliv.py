"""How the people on deck move from one pose to the next (FB8, first part, 25.12.2026; deckcrew.js LIV, view3d/08-plants.js drawWorker;
docs/systemer/folk-bevegelsen.md). Jonas: «Se på hvordan animasjonene til mannskapet fungerer, og om det kan forbedres mye». On a middle
boat the crew work the line, jig by hand, haul nets, bait, mend, lose a fish, cut a hand and take their break; the page's clock is held and moved 1/120 s at a time, and the
joints drawWorker drew (LEMMER.log and LEMMER.bodies) are read every step, in each one's own frame:
  1. no hand or head moves more than 8 cm in 1/120 s (10 m/s) in his own frame (the elbow 10), and his place on the deck no more, at a change of work or inside one
  1b. the back of the one at work goes no faster than a person's (130 degrees a second), and does not duck down and up again for every grip
  2. the head is turned to the hands of the work (HOLDT.eyes)
  3. the ones who stand idle are never quite still, and no two of them move in step
  4. the hands are on the work all the same: how much of the time a hand is more than 3 cm from where the pose has it on its way there, and how much it is there but short of it (the back not far enough down) or pushed aside
  4b. the one who bends down to a fish on the deck to bleed it, does not put his head into the one next to him
  5. on a slow device (20 and 6 frames a second) no hand is thrown past where it is going
  6. what it costs: ms a figure in drawDeckCrew with LIV on and off, on the same page

  python3 tests/folkliv.py               the checks (OK or FEIL a line, sidefeil last)
  python3 tests/folkliv.py juksa,garn    only these scenes
  KYST_LIV=0 python3 tests/folkliv.py    with #liv0, as it was before: red on 1, 2 and 3
"""
import asyncio, json, math, os, sys, time
from _env import boot, GAME3D_MIN
from lemmer import SET, BOATS, frames
from playwright.async_api import async_playwright

OFF = os.environ.get('KYST_LIV') == '0'
SCENES = {'arbeid': 24, 'juksa': 12, 'garn': 12, 'egning': 8, 'boting': 8, 'pause': 24, 'uhell': 16}   # s of each (uhell: at the nets, a fish slips over the side and a knife cuts, by turns, every 4 s)
FPS, MOST, ELBOW = 120, 8.0, 10.0   # steps a second, cm in one (the elbow's a little more: it swings when he hurries; 50 cm before)
bad = []


def check(ok, what, extra=''):
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + str(extra)) if extra != '' else ''), flush=True)
    if not ok: bad.append(what)


# the line work on and off, so everyone goes from the work to the break and back (as tests/fotgli.py WORK)
WORK = """((on) => { const b = S.boat, g = GROUNDS[0].p; const fish = (kg, gut, iced) => ({sp:'torsk', cls:SPECIES.torsk.ref, kg, n:Math.round(kg / 3), bled:true, iced, hr:Math.floor(S.t / 60), fresh:100, gut, hook:true});
  if (on){ S.hold = [fish(220, false, false), fish(12, true, false)]; b.status = 'fishing'; b.fishUntil = S.t + 600; S.pgear.lines.hyse.n = 4; S.pgear.lines.hyse.baited = 2; b.gop = {op:'haul', kind:'line', n:6, done:2, prog:0.3, sub:0, sl:6, hooksPer:600, a:{x:g.x, y:g.y}, b:{x:g.x + 0.6, y:g.y}, lead:0, kg:0, rel:0, dead:0}; }
  else { b.gop = null; S.hold = []; b.status = 'idle'; b.fishUntil = null; }
  CREW3D._st.ctxT = -1e9; })"""
# n steps of dt s on a held clock, the drawing reckoned without the GPU (LEMMER.redraw); a fish on the hook every 0.9 s where there is fishing
# (own: a point in his own frame [ahead, up, to his right]; look: where the head points; eyes: whether his eyes are to be on the work)
STEPS = """(([n, dt, feed]) => { const out = []; if (!window._tk){ window._tk = CREW3D.tick; CREW3D.tick = d => { if (!window.HOLD) window._tk(d); }; const r = performance.now.bind(performance); window.__T = r(); performance.now = () => window.__T; }
  window.HOLD = true; if (FOT.clock == null) FOT.clock = 1000; const f4 = v => v.map(x => +x.toFixed(4));
  for (let i = 0; i < n; i++){ window.__T += dt * 1000; FOT.clock += dt; window.__f = (window.__f || 0) + dt; if (feed && window.__f > 0.9){ window.__f = 0; const Q = window.CATCHQ; if (Q.length < 3) Q.push({sp:'torsk', kg:3, t:performance.now()}); }
    window._tk(dt); LEMMER.log = []; LEMMER.bodies = []; LEMMER.redraw(); const V = CREW3D.visible().filter(a => !(G3._debug.cam.helm && (a.me || a.mode === 'helm')));
    // (m from his head to the nearest other who stands, their back and legs as rods: less than 0 is inside)
    const sg = (p, a, b) => { const v = [0, 1, 2].map(k => b[k] - a[k]), u = Math.max(0, Math.min(1, [0, 1, 2].reduce((s, k) => s + (p[k] - a[k]) * v[k], 0) / ([0, 1, 2].reduce((s, k) => s + v[k] * v[k], 0) || 1e-9))); return Math.hypot(...[0, 1, 2].map(k => a[k] + v[k] * u - p[k])); };
    const clear = (g, B) => { const hd = [B.J.head[0], B.J.head[1] + 0.08, B.J.head[2]]; let m = 9; for (const o of LEMMER.log){ const C = o !== g && !o.walk && LEMMER.bodies.find(b => b.i === o.idx); if (!C) continue; m = Math.min(m, sg(hd, C.J.hips, C.J.neck) - 0.27, ...[0, 1].map(i => Math.min(sg(hd, o.hip[i], o.knee[i]) - 0.2, sg(hd, o.knee[i], o.foot[i]) - 0.18))); } return +m.toFixed(3); };
    out.push(LEMMER.log.map(g => { const a = V[g.idx - 20], B = LEMMER.bodies.find(b => b.i === g.idx); if (!a || !B) return null;
      const F = [Math.sin(g.h), -Math.cos(g.h)], R = [Math.cos(g.h), Math.sin(g.h)], own = q => { const x = q[0] - g.at[0], z = q[2] - g.at[2]; return f4([x * F[0] + z * F[1], q[1] - g.at[1], x * R[0] + z * R[1]]); }, e = [0, 1, 2].map(k => B.J.farm_R[k] - g.el[0][k]);
      return {id:String(a.id), p:[g.at[0], g.at[2]], k:g.walk ? 'går' : g.put ? 'legger bort' : (g.task || 'står') + (g.ev ? '*' : ''), eyes:!g.walk && !g.put && !!HOLDT.eyes[g.task], clear:!g.walk && g.task === 'bleed' ? clear(g, B) : null, way:g.way && g.way.map(v => +v.toFixed(4)), goal:g.goal && g.goal.map(own), tg:g.tg.map(own), back:(v => +(Math.atan2(v[0] * F[0] + v[2] * F[1], v[1]) * 180 / Math.PI).toFixed(2))([0, 1, 2].map(k => B.J.neck[k] - B.J.hips[k])), ao:g.ao.map(v => +v.toFixed(4)), wr:g.wr.map(own), el:g.el.map(own), head:own(B.J.head.map((v, k) => v - e[k])), look:B.hd ? (v => f4([v[0] * F[0] + v[2] * F[1], v[1], v[0] * R[0] + v[2] * R[1]]))(B.hd.ax[2].map(v => -v)) : null}; }).filter(Boolean)); }
  LEMMER.log = null; LEMMER.bodies = null; return out; })"""
# ms a figure in drawDeckCrew, over n steps of 1/60 s with everyone at work (drawWorker's own reckoning, nothing sent to the GPU)
COST = """((n) => { const now = Date.now, one = on => { LIV.on = on; const t0 = now(); let k = 0; for (let i = 0; i < n; i++){ window.__T += 1000 / 60; FOT.clock += 1 / 60; window._tk(1 / 60); LEMMER.redraw(); k += CREW3D.visible().length; } return (now() - t0) / k; };
  LEMMER.log = []; const was = LIV.on, a = [], b = []; one(true); one(false); for (let i = 0; i < 5; i++){ LEMMER.log.length = 0; a.push(one(false)); LEMMER.log.length = 0; b.push(one(true)); } LIV.on = was; LEMMER.log = null; return [Math.min(...a), Math.min(...b)]; })"""


def dist(a, b): return math.sqrt(sum((a[i] - b[i]) ** 2 for i in range(3)))


KNIFE = []
def read(s, F, chunk):
    """The largest step of each joint by the work, the breaks of the way, the angle from the head to the nearest hand."""
    P = {}; J = {}; worst = {}; G = {}; mins = 0; H = {}; W = {}
    for i, L in enumerate(F):
        for g in L: P.setdefault(g['id'], {})[i] = g
    for pid, T in P.items():
        for i in sorted(T):
            g = T[i]; mins += 1 / FPS / 60
            if (g['eyes'] and g['way']): W.setdefault(g['k'].rstrip('*'), []).append((max(g['way']), max(a for a, w in zip(g['ao'] + [0], g['way'] + [0]) if w < 0.03)))   # (on its way there; and there, but short of it or pushed aside)
            if g['look'] and g['eyes']:
                G.setdefault(g['k'].rstrip('*'), []).append(min(math.degrees(math.acos(max(-1, min(1, sum((g['wr'][k][j] - g['head'][j]) * g['look'][j] for j in range(3)) / dist(g['wr'][k], g['head']))))) for k in (0, 1)))
                if g['k'] in ('bleed*', 'gaff*'): KNIFE.append(G[g['k'][:-1]][-1])
            if i - 1 not in T: continue
            q = T[i - 1]
            if i % chunk == 0: continue   # (the page's own frames came between, and the eye is another)
            go = math.hypot(g['p'][0] - q['p'][0], g['p'][1] - q['p'][1])
            if go > 0.5: continue   # (in or out of the house: not on deck in between, LIV.MOVED)
            k = g['k'] if g['k'] == q['k'] else q['k'] + ' → ' + g['k']; m = {'plass': go * 100, 'hånd': max(dist(g['wr'][j], q['wr'][j]) for j in (0, 1)) * 100, 'albue': max(dist(g['el'][j], q['el'][j]) for j in (0, 1)) * 100, 'hode': dist(g['head'], q['head']) * 100}
            for n, v in m.items():
                if v > worst.get(n, (0,))[0]: worst[n] = (v, k)
                if v > (ELBOW if n == 'albue' else MOST): J.setdefault(n, []).append((v, k))
            H.setdefault((pid, g['k']), []).append((i, g['head']))
    return mins, worst, J, G, H, W


def backs(F, chunk):
    """By the work: the back's quickest (degrees a second, over 6 steps), its dips of over 8 degrees down and up within 0.3 s (a peck; down to a fish on the deck and up with it takes 2 s), and the s looked at."""
    P = {}; R = {}
    for i, L in enumerate(F):
        for g in L:
            if g['eyes']: P.setdefault((g['id'], g['k'].rstrip('*'), i // chunk), {})[i] = g['back']
    for (_, k, _), T in P.items():
        r = R.setdefault(k, [0, 0, 0])
        for i in T:
            r[2] += 1 / FPS
            if i - 6 in T: r[0] = max(r[0], abs(T[i] - T[i - 6]) / 6 * FPS)
            if i - 18 in T and i + 18 in T and T[i] - max(T[i - 18], T[i + 18]) > 8 and T[i] >= max(T.get(j, -99) for j in range(i - 18, i + 19)): r[1] += 1
    return R


async def main():
    want = [s for s in (sys.argv[1].split(',') if len(sys.argv) > 1 else SCENES) if s in SCENES]
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        pg = await br.new_page(viewport={'width': 320, 'height': 240}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg, GAME3D_MIN + (',liv0' if OFF else '')); await pg.wait_for_function("G3.isActive()", timeout=120000)
        has = await pg.evaluate("typeof LIV !== 'undefined'"); check(has and await pg.evaluate("LIV.on") == (not OFF), '«#liv0» i adressen slår overgangene, blikket og pusten av, ellers er de på')
        t = (await pg.evaluate(BOATS))[1]; await pg.evaluate("G3._debug.studio(2)"); gaze = {}; idle = {}; way = {}; spine = {}; head = []; first = True
        for s in want:   # (want grows: see the break below)
            t0 = time.time(); await pg.evaluate("window.HOLD = false; SJOBEIN.test = {roll:0, pitch:0}"); await pg.evaluate(SET, [t, 'garn' if s == 'uhell' else s, 1, -0.9, 0.3, 6]); await pg.evaluate("clearInterval(window.FEED)")
            if first: await frames(pg, t, 3)
            else: await pg.wait_for_timeout(3000)
            first = False; await pg.evaluate("LEMMER.log = []"); await pg.wait_for_function("typeof LEMMER.redraw === 'function'", timeout=200000)
            F = []; feed = s in ('arbeid', 'garn', 'juksa')
            for q in range(SCENES[s] // 4):
                if s == 'arbeid' and q and q % 2 == 0: feed = not feed; await pg.evaluate(WORK, feed)   # (every 8 s: to the break, and back)
                fx = 0
                if s == 'uhell': fx = await pg.evaluate("(k => S.crew.filter(c => hooks.onCrewFx(c, k, {sp:'torsk', kg:3})).length)", ('slip', 'cut')[q % 2])
                F += await pg.evaluate(STEPS, [4 * FPS, 1 / FPS, feed])
                if s == 'uhell': seen = sum(any(g['k'].rstrip('*') == ('slip', 'cut')[q % 2] for g in L) for L in F[-4 * FPS:]); check(fx > 0 and seen > FPS, 'uhellet «%s» er vist' % ('slip', 'cut')[q % 2], '%d folk, %.1f s' % (fx, seen / FPS))
            mins, worst, J, G, H, W = read(s, F, 4 * FPS); n = sum(len(v) for v in J.values()); top = sorted((x for v in J.values() for x in v), reverse=True)[:3]
            check(n == 0 and mins > 0.2, '%s: ingen hånd, hode eller kropp flytter seg over %.0f cm på 1/%d s, og ingen albue over %.0f (%.1f personminutter, %d hopp)' % (s, MOST, FPS, ELBOW, mins, n), '; '.join('%s %.1f cm (%s)' % (a, v[0], v[1]) for a, v in worst.items()) + (' | ' + '; '.join('%.0f cm %s' % x for x in top) if top else ''))
            for k, v in backs(F, 4 * FPS).items(): q = spine.setdefault(k, [0, 0, 0]); q[0] = max(q[0], v[0]); q[1] += v[1]; q[2] += v[2]
            for k, v in G.items(): gaze.setdefault(k, []).extend(v)
            head += [g['clear'] for L in F for g in L if g['clear'] is not None]
            for k, v in W.items(): way.setdefault(k, []).extend(v)
            for (pid, k), v in H.items():
                if k in ('look', 'lean', 'back', 'coffee', 'står', 'smoke') and len(v) > 4 * FPS: idle[(s, pid, k)] = v
            # (the break again with new people, twice at the most, when chance gave fewer than two who stand still for 4 s)
            if s == 'pause' and sum(k[0] == 'pause' for k in idle) < 2 and want.count('pause') < 3: idle = {k: v for k, v in idle.items() if k[0] != 'pause'}; want.append('pause')
            print('     %s tok %.0f s' % (s, time.time() - t0), flush=True)
        # 1b. the back
        if spine: check(max(v[0] for v in spine.values()) < 130 and sum(v[1] for v in spine.values()) == 0, 'ryggen går i et menneskes fart i arbeid (høyst 130° i sekundet) og dukker ikke ned og opp for hvert grep', ', '.join('%s %.0f°/s%s' % (k, v[0], ' og %d dukk på %.0f s' % (v[1], v[2]) if v[1] else '') for k, v in sorted(spine.items(), key=lambda x: -x[1][0])))
        # 2. the eyes: the middle of the angles from the way the head points to the nearest hand (the eyes themselves turn 30 to 35° more; before: 46 to 83°, 68 in the mean)
        med = {k: sorted(v)[len(v) // 2] for k, v in gaze.items() if len(v) > FPS}
        if med: check(max(med.values()) < 60 and sum(med.values()) / len(med) < 42, 'de som jobber, har ansiktet vendt mot hendene', ', '.join('%s %.0f°' % x for x in sorted(med.items(), key=lambda x: -x[1])))
        # (and with a fish in his hands or the gaff out he does not look up from it: 11 % of the time over 60 degrees off before)
        if len(KNIFE) > 10 * FPS: check(sum(v > 60 for v in KNIFE) < 0.05 * len(KNIFE), 'med en fisk i hendene, kniven eller kleppen ute ser de ikke bort (over 60° fra hendene under 5 %% av tida: %.0f %%)' % (100 * sum(v > 60 for v in KNIFE) / len(KNIFE)))
        # 4. the hands on the work
        off = {k: [sum(x[n] > 0.03 for x in v) / len(v) for n in (0, 1)] for k, v in way.items() if len(v) > FPS}; al = [x for v in way.values() for x in v]; pt = lambda k, x: ', '.join('%s %.0f %%' % (a, 100 * v[k]) for a, v in sorted(x.items(), key=lambda q: -q[1][k]))
        if off:
            check(sum(x[0] > 0.03 for x in al) < 0.3 * len(al), 'hendene er på vei til neste grep (over 3 cm fra) høyst 30 %% av tida (%.0f %%)' % (100 * sum(x[0] > 0.03 for x in al) / len(al)), pt(0, off))
            check(max(v[1] for v in off.values()) < 0.22 and sum(x[1] > 0.03 for x in al) < 0.08 * len(al), 'og er de framme, er de på det de holder: mer enn 3 cm for kort høyst 8 %% av tida (%.0f %%), og høyst 22 %% i én oppgave' % (100 * sum(x[1] > 0.03 for x in al) / len(al)), pt(1, off))   # (bleeding 26 % before the fish was held nearer and the back went with the hand)
        if len(head) > FPS: check(sum(v < -0.03 for v in head) < 0.05 * len(head), 'den som bøyer seg etter en fisk på dørken, går ikke med hodet inn i naboen (under 5 % av tida)', '%.0f %%, nærmest %.0f cm' % (100 * sum(v < -0.03 for v in head) / len(head), 100 * min(head)))
        # 3. the idle: the head moves (the breath, the weight) all the time, and not as the next one's
        if 'pause' in want:
            slow = {k: max(dist(a[1], b[1]) for a, b in zip(v[::FPS], v[FPS::FPS])) * 100 for k, v in idle.items()}
            still = {k: sum(dist(a[1], b[1]) < 0.0005 for a, b in zip(v[::FPS // 2], v[FPS // 2::FPS // 2])) / max(1, len(v[FPS // 2::FPS // 2])) for k, v in idle.items()}
            check(len(idle) >= 2 and max(still.values()) < 0.25, 'den som står, er aldri helt stille (andel halve sekunder der hodet flytter seg under 0,5 mm)', ', '.join('%s/%s %.0f %% (inntil %.1f cm på 1 s)' % (k[0], k[2], 100 * v, slow[k]) for k, v in still.items()))
            ks = [k for k in idle if k[0] == 'pause']; same = []
            for a in range(len(ks)):
                for b in range(a + 1, len(ks)):
                    A, B = dict(idle[ks[a]]), dict(idle[ks[b]]); I = sorted(set(A) & set(B))[::12]
                    if len(I) < 40: continue
                    x = [A[i][2] for i in I]; y = [B[i][2] for i in I]; mx, my = sum(x) / len(x), sum(y) / len(y); sx, sy = (math.sqrt(sum((v - m) ** 2 for v in w)) for w, m in ((x, mx), (y, my))); same.append(sum((u - mx) * (v - my) for u, v in zip(x, y)) / (sx * sy) if sx > 1e-6 and sy > 1e-6 else 1)
            check(bool(same) and max(same) < 0.9, 'og ingen to av dem beveger seg i takt (samvariasjonen, 1 er helt likt)', ', '.join('%.2f' % v for v in same))
        # 5. a slow device: the same work at 20 and at 6 frames a second
        if has and not OFF:
            far = {}   # (cm a hand lies farther from where the pose has it than it did the frame before: thrown past it. To have a long way to go is not that: 1.3 m from the line to the tub in a frame of 1/6 s)
            for sc in ('juksa', 'arbeid'):
                await pg.evaluate("window.HOLD = false"); await pg.evaluate(SET, [t, sc, 1, -0.9, 0.3, 6]); await pg.evaluate("clearInterval(window.FEED)"); await pg.wait_for_timeout(2500)
                for hz in (20, 6):
                    F = await pg.evaluate(STEPS, [hz * 12, 1 / hz, True]); w = (0, ''); P = {}
                    for i, L in enumerate(F):
                        for g in L:
                            q = P.get(g['id']); P[g['id']] = (i, g)
                            if q and q[0] == i - 1 and g['goal'] and math.hypot(g['p'][0] - q[1]['p'][0], g['p'][1] - q[1]['p'][1]) < 0.05: w = max(w, max((100 * (dist(g['tg'][k], g['goal'][k]) - dist(q[1]['tg'][k], g['goal'][k])), '%s, bilde %d' % (g['k'], i)) for k in (0, 1)))
                    far['%s %d/s' % (sc, hz)] = w
            check(max(v[0] for v in far.values()) < 20, 'på en treg enhet (20 og 6 bilder i sekundet) blir ingen hånd kastet forbi det den skal til (høyst 20 cm)', ', '.join('%s %.0f cm (%s)' % (k, v[0], v[1]) for k, v in far.items()))
        if has and not OFF:
            await pg.evaluate(SET, [t, 'arbeid', 1, -0.9, 0.3, 6]); await pg.evaluate("clearInterval(window.FEED)"); await pg.evaluate(STEPS, [240, 1 / FPS, True])
            c = await pg.evaluate(COST, 300); check(c[1] - c[0] < 0.06, 'det koster under 0,06 ms mer å regne ut hver figur', 'før %.3f ms, nå %.3f ms' % (c[0], c[1]))
        print('sidefeil', errs[:3]); await br.close()
    print('FEIL: %d' % len(bad) if bad or errs else 'OK  alt grønt'); sys.exit(1 if bad or errs else 0)


if __name__ == '__main__': asyncio.run(main())
