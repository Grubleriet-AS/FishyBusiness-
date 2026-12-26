"""The people aboard as agents who walk the deck (deckcrew.js CREW3D, over vessel3d.js deckMap; docs/mannskap-plan.md del 1). Without 3D:
the agents are stepped by hand with CREW3D.tick(dt). A sjark with two hands: at the first tick everyone stands at their place at once;
when the work changes (the tub is full, deck work: workAssign sends them to the gutting table and the tub) they walk there over
deck cells only, in real time at walking pace, and arrive; under way the crew go in through the door and the skipper stands at the
wheel; a hand given time off is gone from the deck. Prints OK or FEIL."""
from _env import boot
import asyncio, json
from playwright.async_api import async_playwright

bad = []
# genCrew draws the hands from Math.random; a seeded one inside each block that makes or moves them gives the same crew every run
# (the regression of 24.10.2026 saw the test fail now and then). The hands get no traits: a seasick one (sjosyk, 13-work.js idleWeights)
# stands over the rail in a sea over 1.2 m even under way, which is meant, and not what this test looks at. The game is not changed.
seed = lambda n: "{ let a = %d; Math.random = () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }" % n
def check(c, msg, d=None):
    print(('OK   ' if c else 'FEIL ') + msg, '' if c else json.dumps(d, ensure_ascii=False, default=str)[:400])
    if not c: bad.append(msg)

SETUP = """(() => { """ + seed(20261031) + """ const b = S.boat, g = GROUNDS[0].p; S.tut = 0; S.cash = 1e6; S.t = Math.round((Date.UTC(2027, 2, 12, 11) - EPOCH) / 6e4); S.settings.autoOn = false;
  b.type = 'sjark'; applyVessel(); S.crew = [Object.assign(genCrew(), {bi:false, off:false, fatigue:0, traits:[]}), Object.assign(genCrew(), {bi:false, off:false, fatigue:0, traits:[]})]; S.crew.forEach(c => { c.job = null; });
  S.equip.jukse = 2; S.target = 'torsk'; S.hold = []; b.ice = 300; b.status = 'fishing'; b.port = null; b.pos = {x:g.x, y:g.y}; b.heading = 0.4; b.v = 0; b.fishUntil = S.t + 600; b.gop = null; b.deckStop = false; S.plan = null; S.rest = null;
  CREW3D.reset(); CREW3D.tick(0.05); const M = deckMap('sjark');
  const A = CREW3D.agents().map(a => ({id:a.id, st:a.st, mode:a.mode, task:a.task, cell:a.cell, ok:M.ok(M.cellOf(a.x, a.z)), goal:a.goal && a.goal.k}));
  return {on:CREW3D.on(), A, people:workAssign().map(p => (p.c ? 'c' : 'me') + ':' + p.st)}; })()"""

# step the agents n times by dt seconds; every step checks that each visible agent stands on a deck cell (one who went in through the house and
# comes out on its other side has not walked that way: he is followed anew from there, 25.12.2026; red 35 nights before); returns the walked distance per agent and the end state
STEP = """(([n, dt]) => { """ + seed(20261032) + """ const M = deckMap('sjark'), walked = {}, off = [], last = {}; let moved = 0;
  for (let i = 0; i < n; i++){ CREW3D._st.ctxT = 0; CREW3D.tick(dt);
    for (const a of CREW3D.agents()){ if (a.mode === 'in'){ delete last[a.id]; continue; } if (!M.ok(M.cellOf(a.x, a.z))) off.push([a.id, +a.x.toFixed(2), +a.z.toFixed(2)]);
      if (last[a.id]){ const d = Math.hypot(a.x - last[a.id][0], a.z - last[a.id][1]); walked[a.id] = (walked[a.id] || 0) + d; if (d > dt * 2.5) off.push([a.id, 'too fast', d]); } last[a.id] = [a.x, a.z]; } }
  return {walked, off:off.slice(0, 5), A:CREW3D.agents().map(a => ({id:a.id, st:a.st, mode:a.mode, task:a.task, at:a.cell === (a.goal && a.goal.k), goal:a.goal && a.goal.task}))}; })"""

# minutes of everyone changing places every 12 s: how many passings (nearer than 0.7 m), how many nearer than 0.2 m, and the longest anybody stood waiting on his way
SWAP = """(([min, dt]) => { """ + seed(7) + """ S.crew.forEach((c, i) => { c.sex = 'm'; c.age = 30 + i * 7; c.traits = []; }); CREW3D.reset(); CREW3D.tick(0.05); const B = S.boat, sv = {h:S.hold, g:B.gop, st:B.status}, open = {}, w8 = {}, N = Math.round(12 / dt); let n = 0, near = 0, still = 0;
  for (let i = 0; i < min * 60 / dt; i++){ CREW3D._st.ctxT = 0; CREW3D.tick(dt);
    if (i % N === 0){ const w = [1, 0, 2, 0][i / N % 4]; S.hold = w === 1 ? sv.h : w === 2 ? sv.h.slice(0, 1) : []; B.gop = w ? sv.g : null; B.status = w ? sv.st : 'idle'; B.fishUntil = w ? S.t + 600 : null; S.crew.push(S.crew.shift()); }
    const A = CREW3D.agents().filter(a => a.mode !== 'in' && a.mode !== 'helm');
    for (const a of A){ w8[a.id] = a.wT ? (w8[a.id] || 0) + dt : 0; still = Math.max(still, w8[a.id]); if (a.mode !== 'walk') continue;
      for (const o of A){ if (o === a || Math.abs(o.y - a.y) > 0.6 || (o.mode === 'walk' && String(o.id) < String(a.id))) continue; const k = a.id + '>' + o.id, d = Math.hypot(a.x - o.x, a.z - o.z);
        if (d < 0.7) open[k] = Math.min(d, open[k] || 9); else if (open[k]){ n++; if (open[k] < 0.2) near++; delete open[k]; } } } }
  return {n, near, still}; })"""

async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(); pg = await br.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e))); await boot(pg)
        r = await pg.evaluate(SETUP)
        check(r['on'] and len(r['A']) == 3, 'a sjark with two hands has three agents (the skipper and two)', r)
        check(all(a['ok'] or a['mode'] in ('in', 'helm') for a in r['A']) and all(a['mode'] != 'walk' for a in r['A']), 'the first tick puts everyone straight at their place, on the deck', r['A'])
        # the deck work: the tub fills, fishing stops for gutting, and the chains send people to the table and the tub (03.10.2026 deck work)
        r2 = await pg.evaluate("""(() => { S.settings.gut = true; S.settings.ice = true; addCatch('torsk', 90, null, true); S.boat.deckStop = true; S.boat.deckEnd = S.t + 60; return workAssign().map(p => (p.c ? 'c' : 'me') + ':' + p.st); })()""")
        st = await pg.evaluate(STEP, [60, 0.05])   # 3 s: on their way
        # (in the first three seconds: someone walked to the table or the tub; after steg 125c-d the way there is 1-2 s on the sjark, so
        # by the third second the first are there or in through the door, and «on the way at 3 s» was red without anything being wrong)
        walking = [a for a in st['A'] if a['st'] in ('sloy', 'is') and st['walked'].get(a['id'], 0) > 0.3]
        check(walking, 'with the tub full someone goes to the table or the tub (walked there in the first three seconds)', {'wa':r2, 'A':st['A'], 'walked':st['walked']})
        check(not st['off'], 'nobody leaves the deck or goes faster than walking', st['off'])
        st2 = await pg.evaluate(STEP, [400, 0.05])   # 20 s more: all arrived
        check(all(a['at'] or a['mode'] in ('in', 'helm') for a in st2['A']) and not st2['off'], 'twenty seconds later everyone has arrived at their place', st2)
        check(sum(st['walked'].values()) + sum(st2['walked'].values()) > 1.0, 'they walked there (metres on deck), they did not jump', {'first':st['walked'], 'then':st2['walked']})
        # under way: the crew go inside through the door, the skipper at the wheel
        await pg.evaluate("(() => { S.hold = []; S.boat.deckStop = false; S.boat.status = 'sailing'; S.boat.v = 7; S.plan = {wps:[{x:S.boat.pos.x + 5, y:S.boat.pos.y, port:null, fish:0}], idx:0, speed:8, returning:false}; })()")
        st3 = await pg.evaluate(STEP, [600, 0.05])
        me = [a for a in st3['A'] if a['id'] == 'me']; crew = [a for a in st3['A'] if a['id'] != 'me']
        check(me and me[0]['mode'] == 'helm' and all(a['mode'] == 'in' for a in crew), 'under way the crew are inside and the skipper is at the wheel', st3['A'])
        # time off: the hand is gone from the deck
        r4 = await pg.evaluate("(() => { S.boat.status = 'fishing'; S.boat.v = 0; S.plan = null; S.crew[1].off = true; CREW3D._st.ctxT = 0; CREW3D.tick(0.05); return CREW3D.agents().length; })()")
        check(r4 == 2, 'a hand given time off has no agent', r4)
        # each on a place of their own (Jonas 20.10.2026, tilbakemelding #75: «To av mannskapet står også inni hverandre»): hauling line on
        # the new sjark with three hands, one hauls, one bleeds, one guts and one packs, none closer to another than 0.4 m and none in the deck kit
        r5 = await pg.evaluate("""(() => { """ + seed(20261033) + """ const b = S.boat; b.type = 'sjarkny'; applyVessel(); S.crew = [0, 1, 2].map(() => Object.assign(genCrew(), {bi:false, off:false, fatigue:0, traits:[]})); S.crew.forEach(c => { c.job = null; });
          S.equip.linehaler = true; S.hold = [{sp:'torsk', cls:SPECIES.torsk.ref, kg:60, n:18, bled:true, iced:false, hr:Math.floor(S.t / 60), fresh:100, gut:false, hook:true}]; b.status = 'fishing'; b.deckStop = false; b.ice = 300;
          b.gop = {op:'haul', kind:'line', n:4, done:0, prog:0, sub:0, sl:1, hooksPer:600, a:{...b.pos}, b:{x:b.pos.x + 0.2, y:b.pos.y}};
          CREW3D.reset(); for (let i = 0; i < 600; i++) CREW3D.tick(0.05);
          const A = CREW3D.visible(), d = []; for (let i = 0; i < A.length; i++) for (let j = i + 1; j < A.length; j++) d.push(+Math.hypot(A[i].x - A[j].x, A[i].z - A[j].z).toFixed(2));
          const M = CREW3D._st.M; b.gop = null; S.hold = [];
          return {nopack:!!((geoOf('sjarkny').work || {}).nopack), packIn:CREW3D.agents().some(a => a.st === 'is' && a.mode === 'in'), st:A.map(a => a.st + ':' + a.task).sort(), d, kit:M.kit || 0, inKit:A.filter(a => a.mode === 'at' && !M.ok(M.cellOf(a.x, a.z))).map(a => a.id)}; })()""")
        # (steg 125d: a deck with work.nopack has no place for the packer, the hold is iced below: he is inside, deckcrew.js work; the
        # check took him on deck before that and was red since)
        want = ['blogg:bleedst', 'haling:haul', 'sloy:gut'] + ([] if r5['nopack'] else ['is:pack'])
        check(sorted(r5['st']) == sorted(want) and (r5['packIn'] or not r5['nopack']) and min(r5['d']) >= 0.39 and not r5['inKit'] and r5['kit'] > 0, 'hauling line on the new sjark: one hauls, one bleeds, one guts, one packs and ices (below in the hold where the deck has no place for it, work.nopack), each on a place of their own (no two closer than 0.4 m), none in the kit', r5)
        # a break on deck (leaning on the rail, looking out) ends as she gets under way: the crew go in at once, not after the spell
        # (Jonas 21.10.2026: two leant over the rail at 23 knots as if jigging, for up to a minute and a half)
        r6 = await pg.evaluate("""(() => { """ + seed(20261034) + """ const b = S.boat; b.status = 'idle'; b.v = 0; S.plan = null; S.hold = []; CREW3D.reset(); for (let i = 0; i < 40; i++){ CREW3D._st.ctxT = 0; CREW3D.tick(0.05); }
          const before = CREW3D.agents().filter(a => !a.me && a.goal && a.goal.idle).length;
          b.status = 'sailing'; b.v = 8; S.plan = {wps:[{x:b.pos.x + 5, y:b.pos.y, port:null, fish:0}], idx:0, speed:8, returning:false};
          for (let i = 0; i < 20; i++){ CREW3D._st.ctxT = 0; CREW3D.tick(0.05); }
          return {before, after:CREW3D.agents().filter(a => !a.me).map(a => a.st + ':' + (a.goal && a.goal.idle ? (a.goal.task === 'smoke' ? 'smoke' : 'idle') : a.goal && a.goal.inside || 'deck'))}; })()""")
        # (a smoker may step out aft for a smoke, never in the wheelhouse: Jonas 23.10.2026; nobody leans on the rail)
        check(r6['before'] > 0 and all(x.endswith(':in') or x.endswith(':smoke') for x in r6['after']), 'a break on deck ends as she gets under way: the crew are on their way in within a second (a smoker may go aft)', r6)
        # the rail places (vessel3d.js deckPoints lean) on every boat: no deck at their height further out the way they face (a wall, a locker
        # or the house with deck beyond is no rail: #83 and #85; the bulwark's cap, higher, and a ledge of a cell outside it are), the hand
        # boats aside (no crew on deck), and on the working deck where she has four or
        # more there (not on the bulwark or a locker's top: #82)
        r7 = await pg.evaluate("""(() => { const bad = {}; for (const t of Object.keys(VESSELS)){ const P = deckPoints(t), M = deckMap(t), G = geoOf(t); if (!P || !M || !P.lean || G.hand) continue;
            const dy = (G.deck || {}).y, low = P.lean.filter(l => Math.abs(M.at(l.k)[1] - dy) < 0.6).length;
            for (const l of P.lean){ const p = M.at(l.k), dx = Math.sin(l.h), dz = -Math.cos(l.h); let out = false;
              for (let s = 0.4; s < 12; s += 0.2){ const f = M.floorAt(p[0] + dx * s, p[2] + dz * s); const g = M.floorAt(p[0] + dx * (s + 0.2), p[2] + dz * (s + 0.2)); if (f === f && g === g && Math.abs(f - p[1]) < 0.3 && Math.abs(g - p[1]) < 0.3){ out = true; break; } }
              if (out || (low >= 4 && Math.abs(p[1] - dy) >= 0.6)) (bad[t] || (bad[t] = [])).push(p.map(v => +v.toFixed(2)).concat(+l.h.toFixed(2))); } }
          return bad; })()""")
        check(not r7, 'the rail places on every boat face the open air off the hull (no deck beyond them) and stand on the working deck', r7)
        # the helm (deckPoints ror, or the door) is never over the wheel: the sjark's skipper steered from the wheelhouse roof (#77, #80)
        r8 = await pg.evaluate("""(() => { const bad = {}; for (const t of Object.keys(VESSELS)){ const P = deckPoints(t), M = deckMap(t), G = geoOf(t); if (!P || !M || !G.skipperAt || G.hand) continue;
            const q = P.ror || P.door; if (q && M.at(q.k)[1] > G.skipperAt[1] + 0.6) bad[t] = [+M.at(q.k)[1].toFixed(2), +G.skipperAt[1].toFixed(2)]; }
          return {bad, sjark:deckPoints('sjark').ror ? 'ror' : 'door'}; })()""")
        check(not r8['bad'], "the skipper's place at the helm is at the wheel, not on the roof over it, on every boat", r8)
        # (FB8, 25.12.2026: he who walks past one standing in his way gives way at a person's speed, at any rate of frames: the push was 3 cm
        # a frame, 3.6 m/s sideways on a 120 Hz screen, a tenth of that on a slow one. One stands 10 cm to the side of the way of
        # another, on the new sjark; the walker's speed at every step, and how near they came)
        r9 = await pg.evaluate("""(() => { const R = {}, g = GROUNDS[0].p, b = S.boat; b.type = 'sjarkny'; applyVessel(); S.crew = []; S.crew.push(Object.assign(genCrew(), {bi:false, off:false, fatigue:0, traits:[]})); S.crew[0].job = null; S.hold = []; b.status = 'idle'; b.port = null; b.pos = {x:g.x, y:g.y}; b.v = 0; b.gop = null; b.deckStop = false; S.plan = null;
          CREW3D.reset(); CREW3D._st.ctxT = -1e9; CREW3D.tick(0.05); const ST = CREW3D._st, M = ST.M, [a, o] = CREW3D.agents();
          const K = ['haling', 'sloy', 'is', 'blogg', 'door'].map(n => ST.PT[n] && ST.PT[n].k).concat((ST.PT.lean || []).map(l => l.k)).filter(k => k != null && M.ok(k)); let W = null;   // (the longest straight way there is between two places)
          for (const p of K) for (const q of K){ const P = p !== q && deckPath(M, p, q); if (!P) continue; const A = M.at(p), B = M.at(q), L = Math.hypot(B[0] - A[0], B[2] - A[2]), m = M.at(P[P.length >> 1]); if (Math.hypot((A[0] + B[0]) / 2 - m[0], (A[2] + B[2]) / 2 - m[2]) < 0.3 && (!W || L > W.L)) W = {p, q, L, m, d:[(B[0] - A[0]) / L, (B[2] - A[2]) / L]}; }
          for (const hz of [120, 60, 20]){ const p = M.at(W.p); Object.assign(a, {x:p[0], y:p[1], z:p[2], cell:W.p, mode:'at', path:null, sub:null, v:0, goal:{k:W.q, h:0, task:'look'}});
            let top = 0, near = 9, last = null; for (let n = 0; n < 12 * hz; n++){ const x = W.m[0] - W.d[1] * 0.1, z = W.m[2] + W.d[0] * 0.1, c = M.cellOf(x, z); Object.assign(o, {x, z, y:W.m[1], cell:c, mode:'at', path:null, sub:null, goal:{k:c, h:0, task:'look'}});
              ST.ctxT = 1e12; CREW3D.tick(1 / hz); if (last) top = Math.max(top, Math.hypot(a.x - last[0], a.z - last[1]) * hz); last = [a.x, a.z]; near = Math.min(near, Math.hypot(a.x - x, a.z - z)); if (a.cell === W.q && a.mode !== 'walk') break; }
            R[hz] = [+top.toFixed(2), +near.toFixed(2)]; }
          return {way:+W.L.toFixed(1), R}; })()""")
        print('     past one standing in the way (m/s at the most, m apart at the least, by frames a second):', json.dumps(r9))
        check(r9['way'] > 1.5 and all(v[0] < 1.7 and v[1] > 0.28 for v in r9['R'].values()) and max(v[1] for v in r9['R'].values()) - min(v[1] for v in r9['R'].values()) < 0.06, 'he who walks past one standing in his way goes round him at a walk, alike on a quick and a slow screen', r9)
        # (FB3, steg 121: the agents speed up and slow down at FOT.ACC; the walks between the stations take as long as before within
        # 10 %. The same start each time (seeded, from a stand at their places), the work changed, and the seconds until each has
        # arrived; with the acceleration off (as before the step) and on. On three boats: small, middle, large by VESSELS' fields)
        WT = """((on) => { const R = {}, g = GROUNDS[0].p, b = S.boat;
          const boats = Object.keys(VESSELS).filter(t => VESSELS[t].cls !== 'hav' && VESSELS[t].hold.kind === 'rom').sort((x, y) => VESSELS[x].len - VESSELS[y].len).filter((t, i, A) => i === 0 || i === (A.length >> 1) || i === A.length - 1);
          for (const vt of boats){ const T = R[vt] = {}; FOT.on = on; b.type = vt; applyVessel(); S.crew = []; S.hold = []; b.status = 'idle'; b.port = null; b.pos = {x:g.x, y:g.y}; b.v = 0; b.gop = null; b.deckStop = false; S.plan = null;
            CREW3D.reset(); CREW3D._st.ctxT = -1e9; CREW3D.tick(0.05); const ST = CREW3D._st, M = ST.M, a = CREW3D.agents()[0];
            // (the stations on her deck: the hauler, the gutting table, the packing, the bleeding tub, the door, and the first rail places)
            const K = ['haling', 'sloy', 'is', 'blogg', 'door'].map(n => ST.PT[n] && ST.PT[n].k).concat((ST.PT.lean || []).slice(0, 2).map(l => l.k)).filter(k => k != null && M.ok(k));
            for (let i = 0; i + 1 < K.length; i++){ const p = M.at(K[i]); a.x = p[0]; a.y = p[1]; a.z = p[2]; a.cell = K[i]; a.mode = 'at'; a.path = null; a.sub = null; a.v = 0; a.goal = {k:K[i + 1], h:0, task:'look'};
              let tt = 0; for (let n = 0; n < 1200; n++){ ST.ctxT = 1e12; CREW3D.tick(0.05); tt += 0.05; if (a.cell === K[i + 1] && a.mode !== 'walk') break; }
              T[i + '>' + (i + 1)] = +tt.toFixed(2); } }
          FOT.on = true; return R; })"""
        t0 = await pg.evaluate(WT, False); t1 = await pg.evaluate(WT, True)
        rows = []; worst = 0; n = 0
        for vt in t0:
            # (a way he does not get to in a minute either way, through the house: not a walk to time)
            gone = [k for k in t0[vt] if t0[vt][k] >= 59.9 or t1[vt].get(k, 60) >= 59.9]
            for k in gone: t0[vt].pop(k); t1[vt].pop(k, None)
            if gone: rows.append('%s: %s ikke nådd på et minutt (gjennom huset), ikke med' % (vt, gone))
            a, b = sum(t0[vt].values()), sum(t1[vt].get(k, 0) for k in t0[vt])
            if a > 0: rows.append('%s, %d strekninger: %.1f s mot %.1f s (%+.1f %%); verst én strekning %+.0f %% %s %s' % (vt, len(t0[vt]), a, b, (b / a - 1) * 100, max((t1[vt][k] / t0[vt][k] - 1) * 100 for k in t0[vt]), t0[vt], t1[vt])); worst = max(worst, abs(b / a - 1)); n += 1
        for r in rows: print('     ', r)
        check(n >= 3 and worst <= 0.10, 'gangtidene mellom stasjonene med myk start og stopp (FOT.ACC %.1f m/s²) er som før innen 10 %% for arbeidet på hver båt (verst %+.1f %%, %d båter)' % (await pg.evaluate("FOT.ACC"), worst * 100, n), {'av': t0, 'paa': t1})
        # (FB8, 26.12.2026: the whole crew change places again and again on boats with narrow decks: they go round the ones who stand, wait
        # behind the one in front and at the door, and let the one they would meet in a narrow place come first. Nearer than 20 cm is through him)
        from lemmer import SET
        n = near = 0; still = 0
        for v, sc in (('plastsjark', 'arbeid'), ('sjark', 'arbeid'), ('sjarkny', 'garn'), ('kyst21', 'garn')):
            await pg.evaluate(SET.replace('G3.vesselChanged();', ''), [v, sc, 1, 0, 0, 6]); r = await pg.evaluate(SWAP, [6, 1 / 20]); n += r['n']; near += r['near']; still = max(still, r['still']); print('     %s %s: %d passeringer, %d nærmere enn 20 cm, lengst ventet %.1f s' % (v, sc, r['n'], r['near'], r['still']))
        check(n > 150 and near < 0.25 * n, 'they do not walk through each other, not when all change places at once either (nearer than 20 cm in under a quarter: %d of %d)' % (near, n)); check(still < 6, 'and nobody is left standing on his way (the longest wait %.1f s)' % still)
        check(not errs, 'no page errors', errs[:3])
        await br.close()
    print('FEIL: ' + ', '.join(bad) if bad else 'alt OK')
asyncio.run(main())
