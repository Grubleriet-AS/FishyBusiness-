"""Puben 2 P1 (steg 193, docs/planer/puben-2.md; Jonas 02.12.2026: «Folkene der inne må ha samme nye modellene som i #folk2»): the people
in the pub are the game's own people, skinned in the pub's own canvas (ui/09b-pub.js FK), and the room is baked without them (tools/harbour/pub.py).

- The room from the bake has no people in it and their places in its anchors: the bartender standing, two on the stools, three at the
  crew's table, two at cards; and a player in the pub (rtPubIds stubbed: the relay is rttest's and pubfolk's) on her seat: nine figures,
  each the people's figure with its own look from the wardrobe's parts.
- No hand goes into a body: every hand's corners, as the shader bends them (figSkin on the same bones), against capsules round the trunk,
  the head, the thighs and the shins of its own body and of everybody's (and the arms of the others), swept over 8 s of breath, sway and
  glances: none more than 10 cm in (CLAUDE.md: a guard against gross faults, not a measure of «good enough»). The guard is seen red first,
  here in the test: a hand put into its own chest is caught.
- The hands rest where they were put (on the bar, on the table): the wrist within 5 cm of its place all through the sweep.
- The frames with the figures moving and sitting still (#pubfolk=live and =still), in SwiftShader (MÅLT: not a phone's numbers).
- A device that cannot carry them moving has the same people still, on the same places (#pubfolk=still): the same looks and triangles, the
  heads within 5 cm of where the moving ones have them.
- Pictures in both formats (pubfolk2_liggende.png, pubfolk2_staaende.png).
  python3 tests/pubfolk2.py          the checks
  python3 tests/pubfolk2.py klipp    and the frames of the clip for ask_gemini (pubklipp/, 4 s at 10 frames a second, the clock held)
Prints OK or FEIL."""
import asyncio, json, os, sys
from playwright.async_api import async_playwright
from _env import boot, GAME
ok = lambda c: 'OK  ' if c else 'FEIL'
def check(c, what, val=''): print(ok(c), what, json.dumps(val, ensure_ascii=False) if val != '' else '', flush=True)

# one sweep: every hand's corners against the bodies, and the wrists against their places. In the figure's frame a capsule is a segment
# between two joints and a radius (m): generous, so a depth is never smaller than the truth
SWEEP = """(([ts, plant]) => { const SURF = 0.025;
  const F = PUB3.folk.list.filter(f => f.live), ex = glbLoad('worker').ex, B = ex.bones, ix = {}; B.forEach((n, i) => { ix[n] = i; });
  const CAP = [['hips', 'neck', 0.16, 'trunk'], ['head', null, 0.12, 'head'], ['thigh_R', 'shin_R', 0.085, 'thigh'], ['thigh_L', 'shin_L', 0.085, 'thigh'], ['shin_R', 'foot_R', 0.065, 'shin'], ['shin_L', 'foot_L', 0.065, 'shin'],
    ['uarm_R', 'farm_R', 0.06, 'arm'], ['uarm_L', 'farm_L', 0.06, 'arm']];
  const hand = n => /^(hand|thumb|index|middle|ring|little)/.test(n), sideOf = n => n.slice(-1);
  const M = {}; for (const f of F){ const L = lookFromKey(f.look); M[f.id] = figMesh(L, {bare:true}); }
  const seg = (p, a, b) => { const ab = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], ap = [p[0] - a[0], p[1] - a[1], p[2] - a[2]], l2 = ab[0] ** 2 + ab[1] ** 2 + ab[2] ** 2, k = l2 ? Math.max(0, Math.min(1, (ap[0] * ab[0] + ap[1] * ab[1] + ap[2] * ab[2]) / l2)) : 0;
    return Math.hypot(ap[0] - ab[0] * k, ap[1] - ab[1] * k, ap[2] - ab[2] * k); };
  const W = (f, v) => [f.p[0] + v[0] * f.c + v[2] * f.s, v[1], f.p[2] - v[0] * f.s + v[2] * f.c];
  const worst = {}, miss = {}, sink = {}, glass = {}, GL = PUB3.anchors.glasses || []; let n = 0, prev = null;
  if (plant){ const f = F.find(q => q.id === plant[0]); plant.push(f.hands[1].slice()); f.hands[1].splice(0, 3, ...plant[1]); }
  try {
  for (const t of ts){
    const P = {};
    for (const f of F){ const q = PUB3.folkPose(f.id, t, prev == null ? 0 : t - prev), S = q.S, J = i => W(q, [q.J[i * 3] * S, q.J[i * 3 + 1] * S, q.J[i * 3 + 2] * S]);
      const caps = CAP.map(c => [J(ix[c[0]]), c[1] ? J(ix[c[1]]) : null, c[2], c[3]]); caps[1][0] = [caps[1][0][0], caps[1][0][1] + 0.1, caps[1][0][2]];
      const m = M[f.id], sk = figSkin(m.p, null, m.j, m.w, new Float32Array(q.M)), hp = {R:[], L:[]};
      for (let i = 0; i < m.cnt; i++){ let bw = -1, bb = 0; for (let k = 0; k < 4; k++) if (m.w[i * 4 + k] > bw){ bw = m.w[i * 4 + k]; bb = m.j[i * 4 + k]; }
        const nm = B[bb]; if (hand(nm) && i % 3 === 0) hp[sideOf(nm)].push(W(q, [sk.p[i * 3] * S, sk.p[i * 3 + 1] * S, sk.p[i * 3 + 2] * S])); }
      P[f.id] = {f, q, caps, hp, wr:{R:J(ix.hand_R), L:J(ix.hand_L)}}; }
    for (const a of Object.values(P)) for (const sd of ['R', 'L']){
      // the wrist against where it was put
      const h = a.f.hands[sd === 'R' ? 1 : 0], want = W(a.q, h), d = Math.hypot(a.wr[sd][0] - want[0], a.wr[sd][1] - want[1], a.wr[sd][2] - want[2]);
      const mk = a.f.id + ' ' + sd; if (!miss[mk] || !(d * 100 <= miss[mk][0])) miss[mk] = [+(d * 100).toFixed(1), t];
      // the hand into what it rests on: the surface is SURF under the wrist's place (pub.py's hands: the bar's top + 0.02-0.03, the tables' + 0.03)
      // and into a beer on the bar or the table (pub.py GLASSES: a cylinder from its surface up)
      for (const g of GL){ let dp = 0; for (const p of a.hp[sd]) if (p[1] > g[1] && p[1] < g[1] + g[4]) dp = Math.max(dp, g[3] - Math.hypot(p[0] - g[0], p[2] - g[2]));
        if (dp > 0.002 && (!glass[mk] || dp * 100 > glass[mk][0])) glass[mk] = [+(dp * 100).toFixed(1), t, g.slice(0, 3)]; }
      let lo = 9; for (const p of a.hp[sd]) lo = Math.min(lo, p[1]); const sk2 = (h[1] - SURF) - lo; if (!sink[mk] || !(sk2 * 100 <= sink[mk][0])) sink[mk] = [+(sk2 * 100).toFixed(1), t];
      for (const b of Object.values(P)) for (const c of b.caps){
        if (b === a && c[3] === 'arm') continue;
        let dp = 0; for (const p of a.hp[sd]){ const r = c[1] ? seg(p, c[0], c[1]) : Math.hypot(p[0] - c[0][0], p[1] - c[0][1], p[2] - c[0][2]); dp = Math.max(dp, c[2] - r); }
        const k = a.f.id + ' ' + sd + ' > ' + (b === a ? 'egen ' : b.f.id + ' ') + c[3]; if (dp > 0.005 && (!worst[k] || dp * 100 > worst[k][0])) worst[k] = [+(dp * 100).toFixed(1), t];
      }
    }
    prev = t; n++;
  }
  } finally { if (plant){ const f = F.find(q => q.id === plant[0]); f.hands[1].splice(0, 3, ...plant[2]); } }
  return {n, figs:F.length, worst, miss, sink, glass};
})"""

async def frames_ms(pg, n=40):
    return await pg.evaluate("""(n => new Promise(r => { const t0 = performance.now(); let k = 0; (function f(){ if (++k < n) requestAnimationFrame(f); else r((performance.now() - t0) / n); })(); }))(%d)""" % n)

async def main():
    clip = 'klipp' in sys.argv
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-gpu-compositing'])
        ctx = await br.new_context(viewport={'width': 1280, 'height': 800}); pg = await ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg, GAME + ',pubfolk=live')
        await pg.evaluate("""(() => { S.tut = 0; S.cash = 50000; S.t = Math.round((Date.UTC(2027, 2, 3, 19) - EPOCH) / 6e4);
          const q = portById(S.boat.port) || PORTS.find(x => x.mottak); S.boat.status = 'port'; S.boat.port = q.id; S.boat.pos = {...q.p}; renderActs();
          window.rtPubIds = () => ['e1e1e1e1e1']; })()""")   # (one player in the pub: what the relay would say)
        await pg.wait_for_function("typeof glbHas === 'function' && glbHas('worker')", timeout=60000)
        await pg.evaluate("doAct({dataset:{act:'pub'}, disabled:false})")
        await pg.wait_for_function("PUB3.isOpen() && PUB3.folk.built >= 10", timeout=60000)
        fk = await pg.evaluate("PUB3.folk")
        A = await pg.evaluate("PUB3.anchors.folk")
        ids = sorted(f['id'] for f in fk['list'] if f['kind'] == 'npc')
        stand = [f['id'] for f in fk['list'] if not f['sit']]
        check(sorted(a['id'] for a in A) == ['bartender', 'cards0', 'cards1', 'cards2', 'crew0', 'crew1', 'crew2', 'regular1', 'regular2'] and ids == sorted(a['id'] for a in A) and stand == ['bartender'],
              'the bake has the people\'s places and not the people: the bartender standing, two on the stools, three at the crew\'s table, three at cards (Ottar since Puben 2 P4)', {'npc': ids, 'standing': stand})
        looks = [f['look'] for f in fk['list']]
        check(fk['mode'] == 'live' and fk['n'] == 10 and all(f['live'] for f in fk['list']) and len(set(looks)) == 10 and any(f['kind'] == 'pl' for f in fk['list']),
              'ten figures, the player\'s on her seat among them, every one the people\'s figure with a look of its own', {k: fk[k] for k in ('mode', 'n', 'built', 'pal', 'maxV', 'tris', 'draws')})

        ts = [round(i * 0.25, 2) for i in range(33)]
        r = await pg.evaluate(SWEEP, [ts, None])
        deep = {k: v for k, v in r['worst'].items() if v[0] > 10}
        top = dict(sorted(r['worst'].items(), key=lambda q: -q[1][0])[:6])
        check(r['n'] == len(ts) and r['figs'] == 10 and not deep, 'no hand more than 10 cm into a body, its own or another\'s, over 8 s (the deepest)', deep or top)
        far = {k: v for k, v in r['miss'].items() if not (v[0] <= 5)}   # (NaN is red)
        check(len(r['miss']) == 20 and not far, 'every hand rests where it was put (the bar, the table): the wrist within 5 cm all through (the farthest)', far or dict(sorted(r['miss'].items(), key=lambda q: -q[1][0])[:4]))
        dip = {k: v for k, v in r['sink'].items() if not (v[0] <= 1)}
        check(len(r['sink']) == 20 and not dip, 'no hand more than 1 cm down into the bar or the table it rests on (the deepest)', dip or dict(sorted(r['sink'].items(), key=lambda q: -q[1][0])[:4]))
        check(not r['glass'], 'no hand in a beer on the bar or a table', r['glass'])
        # every hand's place is on a real surface: the bar's top or a table's (pub.py TOPS), SURF under the place it is given
        tops = await pg.evaluate("PUB3.anchors.tops"); off = {}
        for f in fk['list']:
            for i, h in enumerate(f['hands']):
                d = min(abs(h[1] - 0.025 - v) for v in tops.values())
                if d > 0.01: off[f['id'] + ' ' + 'LR'[i]] = round(d * 100, 1)
        check(tops and not off, 'every hand is put on the bar or a table, none in the air over it (cm off the nearest surface)', off)
        # the guard seen red: the bartender's right hand put into his own chest
        red = await pg.evaluate(SWEEP, [[0, 0.25, 0.5], ['bartender', [0.02, 1.2, 0.02]]])
        caught = {k: v for k, v in red['worst'].items() if k.startswith('bartender R') and v[0] > 10}
        check(bool(caught), 'the guard is red when it should be: a hand put into its own chest is caught', caught)

        # the frames, the figures moving and still (SwiftShader: the numbers say how the two compare here, not on a phone)
        await pg.evaluate("PUB3.look(2.2, -0.15)"); await pg.wait_for_timeout(1500)
        ms2 = await frames_ms(pg); f2 = await pg.evaluate("PUB3.folk")
        await pg.screenshot(path='pubfolk2_liggende.png')
        await pg.set_viewport_size({'width': 800, 'height': 1280}); await pg.wait_for_timeout(1500); await pg.screenshot(path='pubfolk2_staaende.png')
        await pg.set_viewport_size({'width': 1280, 'height': 800}); await pg.wait_for_timeout(800)
        await pg.evaluate("PUB3.look(-0.2, -0.06)"); await pg.wait_for_timeout(1200); await pg.screenshot(path='pubfolk2_baren.png')

        # ---- Puben 2 P4 (steg 196): four chairs at the cards; at the table alone the three sit there, at the players' table the chairs
        # are the table's: a player in Alf's chair (Alf gone), Ottar moved to Kåre's (Kåre gone), she in Ottar's; the cards by chair ----
        await pg.evaluate("(() => { PKR.fast(false); PKR.open(); PKR.sit(5000); })()"); await pg.wait_for_timeout(2500)
        S4 = await pg.evaluate("PUB3.seats.slice(9).concat([PUB3.seats[1]])")
        at = lambda q: [round(q[0], 2), round(-q[1], 2)]
        r = await pg.evaluate("(() => { const V = PKR.view(); return {figs:PUB3.folk.list.filter(f => /^cards/.test(f.id)).map(f => [f.id, +f.p[0].toFixed(2), +f.p[2].toFixed(2)]).sort(), cards:PUB3.cardsDrawn, want:V ? V.board.length + 2 * Object.keys(V.hands).length : -1, chairs4:V ? Object.keys(V.hands).length : 0, eye:PUB3.seatEye, chairs:PKR.chairs()}; })()")
        await pg.screenshot(path='pubfolk2_kortbord4.png')
        check([f[0] for f in r['figs']] == ['cards0', 'cards1', 'cards2'] and r['cards'] == r['want'] and r['cards'] >= 4 and r['eye'] and [f[1:] for f in r['figs'] if f[0] == 'cards2'] == [at(S4[2])],
              'at the table alone: Alf, Kåre and Ottar in their chairs (Ottar in the fourth), the hands of four on the table, the eye in her chair', r)
        await pg.evaluate("""(() => { PKR.leave(); window.__c0 = [PKR.chairs, PKR.view]; window.rtPubIds = () => ['e1e1e1e1e1'];
          PKR.chairs = () => [{from:'e1e1e1e1e1', user:'Bjørn', me:false}, null, {npc:'cards2'}, {me:true}];
          PKR.view = () => ({board:[1, 2, 3], hands:{0:[-1, -1], 2:[-1, -1], 3:[-1, -1]}, me:3}); PUB3.sit(true, 3); })()""")
        await pg.wait_for_timeout(2500)
        r = await pg.evaluate("({figs:PUB3.folk.list.filter(f => /^cards/.test(f.id)).map(f => [f.id, +f.p[0].toFixed(2), +f.p[2].toFixed(2)]), pl:PUB3.players.map(q => [q.id, q.seat, q.mesh]), cards:PUB3.cardsDrawn, eye:PUB3.seatEye})")
        g = await pg.evaluate(SWEEP, [[0, 2, 4, 6], None])   # (the hands of those in other chairs kept clear of the beers there)
        await pg.screenshot(path='pubfolk2_spillerbord.png')
        check([f[0] for f in r['figs']] == ['cards2'] and [f[1:] for f in r['figs']] == [at(S4[1])] and r['pl'] == [['e1e1e1e1e1', 9, True]] and r['cards'] == 9
              and r['eye'] and abs(r['eye'][0] - S4[2][0]) < 0.6 and abs(r['eye'][2] + S4[2][1]) < 0.6 and not g['glass'],
              'at the players\' table: the player in Alf\'s chair and Alf gone, Ottar moved to Kåre\'s chair and Kåre gone, she in Ottar\'s chair, three hands and the board, no hand in a beer', dict(r, glass=g['glass']))
        await pg.evaluate("(() => { [PKR.chairs, PKR.view] = __c0; window.rtPubIds = () => ['e1e1e1e1e1']; PUB3.sit(false); })()"); await pg.wait_for_timeout(1500)

        if clip:
            os.makedirs('pubklipp', exist_ok=True)
            for nm, yaw, pitch in (('bord', 2.2, -0.2), ('bar', -0.2, -0.06)):
                await pg.evaluate("PUB3.look(%f, %f)" % (yaw, pitch))
                for i in range(40):
                    await pg.evaluate("PUB3.clock(%f)" % (100 + i * 0.1)); await pg.wait_for_timeout(250)
                    await pg.screenshot(path='pubklipp/%s_%02d.png' % (nm, i))
            await pg.evaluate("PUB3.clock(null)")

        # the pub is the same in every harbour (the same model, the people from its anchors): three ports far apart in the build
        seen = []
        for k in (0, 0.5, 1):
            nm = await pg.evaluate("""(k => { PUB3.close(); const M = PORTS.filter(q => q.mottak).sort((a, b) => a.p.y - b.p.y), q = M[Math.min(M.length - 1, Math.round(k * (M.length - 1)))];
              S.boat.port = q.id; S.boat.pos = {...q.p}; S.boat.status = 'port'; PUB3.open(); return q.place || q.name; })(%s)""" % k)
            await pg.wait_for_function("PUB3.isOpen() && PUB3.folk.built >= 10", timeout=60000); await pg.wait_for_timeout(600)
            q = await pg.evaluate("PUB3.folk"); seen.append([nm, q['built'], q['mode'], len({f['look'] for f in q['list']})])
        check(len({s[0] for s in seen}) == 3 and all(s[1] == 10 and s[2] == 'live' and s[3] == 10 for s in seen), 'the same ten people in the pub in three harbours far apart (north to south in the build)', seen)
        await pg.evaluate("history.replaceState(null, '', location.href.replace('pubfolk=live', 'pubfolk=still'))")
        await pg.wait_for_function("PUB3.folk.mode === 'still' && PUB3.folk.built >= 10", timeout=30000)
        await pg.evaluate("PUB3.look(2.2, -0.15)"); await pg.wait_for_timeout(1200)
        msv = await frames_ms(pg); vb = await pg.evaluate("PUB3.folk")
        await pg.screenshot(path='pubfolk2_stille.png')
        L0 = {f['id']: f for f in f2['list']}; far = {f['id']: round(max(abs(x - y) for x, y in zip(f['head'], L0[f['id']]['head'])) * 100, 1) for f in vb['list']}
        check(vb['n'] == 10 and not any(f['live'] for f in vb['list']) and all(f['look'] == L0[f['id']]['look'] and f['tris'] == L0[f['id']]['tris'] for f in vb['list']) and max(far.values()) < 5,
              'held still the same ten people are on the same ten places (cm from where the head is when they move)', dict({k: vb[k] for k in ('mode', 'n', 'built', 'tris', 'draws')}, cm=far))
        print('MÅLT', json.dumps({'levende': {'ms_per_bilde': round(ms2, 1), 'js_ms_folk': f2['ms'], 'trekanter': f2['tris'], 'tegnekall': f2['draws'], 'bein_per_kall': f2['pal']},
                                  'stille': {'ms_per_bilde': round(msv, 1), 'js_ms_folk': vb['ms'], 'trekanter': vb['tris'], 'tegnekall': vb['draws']}, 'swiftshader': True}, ensure_ascii=False), flush=True)
        # «#prof»: the line over the room says what the people cost
        await pg.evaluate("history.replaceState(null, '', location.href.replace('pubfolk=still', 'pubfolk=live') + ',prof')")
        await pg.wait_for_function("PUB3.folk.mode === 'live' && PUB3.folk.built >= 10", timeout=30000); await pg.wait_for_timeout(2500)
        prof = await pg.evaluate("(document.querySelector('#pub3 .pb-prof') || {}).textContent || ''")
        await pg.screenshot(path='pubfolk2_prof.png')
        print('PROF', prof, flush=True)
        check(prof.startswith('folk live · 10 fig') and ' b/s' in prof and ' ms JS' in prof, 'with #prof the pub shows what the people cost (figure, how many, draw calls, triangles, JS, frames a second)', prof)
        # a device under 4 frames a second steps down to the people sitting still (the page held at about 3 frames a second for 7 s)
        await pg.evaluate("history.replaceState(null, '', location.href.replace('pubfolk=live', 'pubfolk=au'))")
        await pg.evaluate("window.__burn = true; (function f(){ if (!window.__burn) return; const t = performance.now(); while (performance.now() - t < 300); requestAnimationFrame(f); })()")
        await pg.wait_for_timeout(7000)
        slow = await pg.evaluate("(() => { window.__burn = false; const f = PUB3.folk; return {mode:f.mode, down:f.down, fps:f.fps}; })()")
        check(slow['down'] == 1 and slow['mode'] == 'still', 'a device under 4 frames a second steps down to the people sitting still', slow)
        check(not errs, 'sidefeil', errs[:3])
        await br.close()

asyncio.run(main())
