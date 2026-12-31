# Driftsplan 2 (docs/planer/driftsplan-2/02-design.md): the scenarios S1–S14 from the brief, one function each. A scenario whose part is
# not built yet prints VENTER, not FEIL. Without 3D (LITE). The harness: a fixed date, a seeded Math.random, the game's loop held, the
# boat at Finnsnes with crew and gear; the day is reckoned dry (planDay) in part 1, and played with the engine from part 2.
import asyncio, json, sys
from playwright.async_api import async_playwright
from _env import boot
ok = lambda c: 'OK  ' if c else 'FEIL'
BUILT = {'S1', 'S2', 'S3', 'S4', 'S5', 'S6', 'S7', 'S8', 'S9', 'S11', 'S12', 'S14', 'S15', 'S16', 'S17', 'S18', 'S19', 'S20'}   # the scenarios the parts built so far cover (part 1: dry; part 2: the engine; part 3: weather, energy, watches, rules, takeover; part 4: closed)

D2 = r"""window.D2 = (() => {
  // the seeded numbers are used only inside step(): the page's own frames between the awaits of an open run draw with the native ones, so two runs draw the same catch
  const NATIVE = Math.random, RNG = {f:null}; function seed(s){ let a = s >>> 0; Math.random = RNG.f = () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
  const T0 = Math.round((Date.UTC(2028, 2, 6, 3, 0) - EPOCH) / 6e4);
  const hod = t => driftClock(driftHod(t / 60)), when = t => 'D' + (Math.floor((t - T0) / 1440) + 1) + ' ' + hod(t);
  let SD = 1, NRUN = 0;   // the scenario's seed, and how many times the engine has run in it
  function reset(sd){
    TAB.held = true; DYN.on = false; WX_FORCE = null; SD = sd || 1; NRUN = 0; seed(SD);
    // (Driftsplan 3 is on since DP3-3, 16.11.2026, and switches a v4 plan off: this test plays the engine with Driftsplan 2's answers, the
    // same engine a v5 plan runs, so it switches DRIFT3 off for itself; driftsplan3test and driftsplan2ui check the switching off)
    if (window.D2_V4) DRIFT3 = false;
    S.fleet = S.fleet.filter(v => v.id === S.cur); S.me = S.cur;
    S.t = T0; S.qseed = 12345; S.stock = initStock(); S.marks = []; S.sales = []; S.log = []; S.msgs = []; S.sets = []; S.gearLog = []; S.jobs = [];
    S.energy = 100; S.sleep = null; S.rest = null; S.skip = null; S.drowsy = false; S.enWarn = false; S.cash = 1e6; S.tut = 0; S.settings.autoOn = false; S.lic = null; S.quota = null; S.shelter = null; S.plan = null; S.draft = []; S.tripOwner = false;
    S.stats.revenue = 0; S.stats.kg = 0; S.stats.costs = 0;
  }
  function boat(vt, n, me, port){
    const b = S.boat, home = portById(port || S.home || HOME0);
    b.type = vt; applyVessel(); b.status = 'port'; b.port = home.id; b.pos = {...home.p}; b.anch = null; b.berth = 'main'; S.plan = null; S.hold = []; b.fuel = BOAT.fuelCap; b.ice = BOAT.iceCap; b.gear = true; b.land = null; b.landWait = null; b.gop = null; b.fishUntil = null;
    // (a quay shift, a fuelling or the landing queue from the scenario before ends at a time after T0, so the plan waited for it: S19 waited two days, 07.11.2026)
    b.shift = null; b.fueling = null; b.after = null; b.landQ = null;
    S.crew = Array.from({length:n}, (_, i) => Object.assign(genCrew(), {bi:false, off:false, fatigue:10, traits:[], known:[true, true], name:['Ole Hansen', 'Per Berg', 'Kari Nilsen', 'Jan Olsen', 'Roger Strand', 'Rune Lie'][i] || 'Mann ' + i}));
    if (n){ setSkipper(S.crew[0].id); if (n > 1) setMate(S.crew[1].id); }
    S.me = me ? S.cur : 'nobody'; S.sets = (S.sets || []).filter(s => s.vid !== S.cur); S.jobs = []; S.ops = null; S.pgear = newPGear(); S.equip.jukse = 0;
    return home.id;
  }
  function gear(kind, n, bait){
    const pg = S.pgear; pg.kits.n = 6;
    if (kind === 'line'){ S.equip.linehaler = true; const L = pg.lines.hyse; L.n = n; L.baited = n; L.bt = {makrell:n}; }
    if (kind === 'garn'){ S.equip.garnhaler = true; pg.nets = [{id:'nx', mesh:180, ty:'bunn', n, cond:1, max:0.95}]; }
    if (kind === 'teine'){ S.equip.teinehaler = true; pg.pots.big = n; pg.bait = {makrell:bait == null ? n * GPRICE.potBait * 4 : bait}; }
  }
  function spots(k, r0, r1, c){
    const home = c || portById(S.home || HOME0).p, out = [];
    for (let r = r0 || 2; r < (r1 || 12) && out.length < k; r += 0.5) for (let a = 0; a < 24 && out.length < k; a++){ const q = {x:home.x + r * Math.sin(a * 0.26), y:home.y - r * Math.cos(a * 0.26)};
      try { if (!isLand(q) && depthF(q) > 20 && coastDist(q) > 0.4 && out.every(z => dist(z, q) > 1) && !ruBlockMsg({p:q, len:BOAT.len, gear:'juksa', sp:null, hand:true})) out.push({x:q.x, y:q.y}); } catch (e){} }
    return out;
  }
  // the nearest plant to the places, for the dry day (part 2 makes the plan properly)
  function plant(o){ const P = o.places; const mid = {x:P.reduce((a, q) => a + q.x, 0) / P.length, y:P.reduce((a, q) => a + q.y, 0) / P.length}; return PORTS.filter(q => q.mottak).sort((a, c) => dist(a.p, mid) - dist(c.p, mid))[0].id; }
  const felt = (id, q, n, soak, lk, hdg) => ({id, k:'felt', x:q.x, y:q.y, n, soak, hdg:hdg == null ? null : hdg, lk:lk || null}), juks = (id, q) => ({id, k:'juks', x:q.x, y:q.y});
  // a dry day: the day from the answers and a state (the live one, with overrides), and its text
  function dry(o, H0, over){ const st = Object.assign(plan2State(o), over || {}); if (over && over.aboard) st.aboard = Object.assign(plan2State(o).aboard, over.aboard); const day = planDay(o, H0, st); return {day, text:planDayText(o, day).map(x => x[0] + ' ' + x[1]), st}; }
  const h = t => Math.round((t - T0 / 60) * 100) / 100;   // hours since the test's start
  // the engine: the plan made (plan2Make), switched on, and the minutes played as catchUp plays them ('closed') or with the loop let go every ten minutes ('open')
  const make = o => new Promise(res => plan2Make(o, res));
  const st = (b, o) => { const pl = S.plan, w = pl && pl.wps[pl.idx - 1], r = o.run; return (pl && pl.ops ? pl.opsK : pl ? (pl.returning ? 'ret' : 'own') : '-') + ':' + b.status + (b.port ? '@' + b.port : '') + (b.gop ? '/' + b.gop.op + '-' + b.gop.kind : '') + (b.status === 'fishing' && w && w.jc ? '/J' + w.jc : '') + (b.anch ? '/anch' : '') + (S.shelter ? '/shelter' : '') + (b.land ? '/land' : '') + (r && r.wait ? '?' + r.wait.k : '') + (r && r.day ? '#' + r.i : '') + (o.held ? '!held' : '') + (o.stop ? '!stop:' + o.stop.k : '') + (!o.on ? '!off' : '') + (asleep() ? '/zz' : ''); };
  // The numbers start anew at every run (25.12.2026): while mapNeed and plan2Make are awaited the page's own
  // frames draw from the seeded ones too, 24-121 of them by the machine's load, so a run began somewhere else in the row each time.
  // Started anew in S2 alone (21.12.2026) it was still red in 3 of 7: S1, played just before, ended differently each time and left another
  // sea behind, and on some of them the weather takes a string on day 3. The second run of a scenario has a row of its own, not the first
  // one's again; `on` goes on in the row of the run right before it (S9 holds three days in one go against the same days in three parts)
  async function run(mins, mode, tag, hook, on){
    if (!on) seed(SD + 1000 * NRUN++);
    const b = S.boat, o = S.ops, L = {tag, mode, ev:[], log0:S.log.length, msg0:S.msgs.length, t0:S.t, days:[]}; let was = null, dayT0 = null;
    for (let i = 0; i < mins; i++){
      if (hook) hook(i);
      DYN.on = false; step();
      const r = o.run; if (r && r.day && r.t0 !== dayT0){ dayT0 = r.t0; L.days.push({at:when(S.t), text:planDayText(o, r.day).map(x => x[0] + ' ' + x[1])}); }
      const s2 = st(b, o); if (s2 !== was){ L.ev.push([when(S.t), s2, Math.round(S.energy), Math.round(Math.max(0, ...S.crew.map(c => c.fatigue))), Math.round(holdTotal())]); was = s2; }
      if (mode === 'away' && drWaiting()){ Math.random = NATIVE; for (const w0 = Date.now(); drWaiting() && Date.now() - w0 < 20000;) await new Promise(r => setTimeout(r, 5)); Math.random = RNG.f; }   // (as the time away is played: it waits for a way being found, 06d-plan-felles.js drWaiting)
      if (mode === 'open' && i % 10 === 9){ Math.random = NATIVE; await new Promise(r => setTimeout(r, 0)); Math.random = RNG.f; }
    }
    L.log = S.log.slice(L.log0).map(e => [when(e.t), (e.no || '').slice(0, 160)]); L.msgs = S.msgs.slice(L.msg0).map(m => [when(m.t), (m.no || '').slice(0, 200)]);
    L.gearLog = (S.gearLog || []).filter(e => (e.tSet || 0) >= L.t0).map(e => ({kind:e.kind, n:e.n, set:when(e.tSet), haul:e.tHaul ? when(e.tHaul) : null, soak:e.tHaul ? Math.round((e.tHaul - e.n * DRP2.work.trekk[e.kind] * 60 - e.tSet) / 6) / 10 : null, lost:e.lost ? when(e.lost) : null, kg:e.kg}));   // the soak: from the set to the start of the haul
    L.stats = JSON.parse(JSON.stringify(o.stats)); L.ops = {on:o.on, stop:o.stop, wait:o.run && o.run.wait, i:o.run && o.run.i, held:o.held, M:o.M, ly:o.ly};
    L.fin = {en:Math.round(S.energy), fat:S.crew.map(c => Math.round(c.fatigue)), cash:Math.round(S.cash), hold:Math.round(holdTotal()), status:b.status, port:b.port, sets:mySets().map(s => [s.fid, s.n])};
    return L;
  }
  return {seed, reset, boat, gear, spots, plant, felt, juks, dry, h, T0, when, make, run, st};
})();"""

def steps(d): return [s['k'] + (':' + s['pid'] if s.get('pid') else '') for s in d['steps']]

def egn_ok(hauls, egn):
    """S1 (19.12.2026, PR #871): every fishing day's tubs are baited again before the boat goes out next (05:00 the day after). hauls: the
    gear log's hauled rows ({'n', 'haul': 'D2 12:30'}); egn: the log's «N stamper er egnet» rows (['D2 15:46', '4 stamper er egnet.']).
    Counted in tubs and by day: a line count let four baitings of one tub pass for twelve hauled, and a sum over the run let a whole day
    without baiting pass (the cross-check of b2f7ba0b1). A lost line is not hauled, so its tubs are not asked for. Returns (ok, [[day,
    tubs hauled till then, tubs baited before the next morning], …])."""
    days = sorted({g['haul'][:2] for g in hauls}); rows = []
    for d in days:
        nxt = 'D%d 05:00' % (int(d[1:]) + 1)
        h = sum(g['n'] for g in hauls if g['haul'][:2] <= d)
        e = sum(int(x[1].split()[0]) for x in egn if x[0] < nxt and x[1].split()[0].isdigit())
        rows.append([d, h, e])
    return bool(rows) and all(e >= h for _, h, e in rows), rows


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        pg = await (await b.new_context(viewport={'width': 1100, 'height': 800})).new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        try: await boot(pg)
        except Exception as e: print('FEIL boot:', str(e)[:200], 'sidefeil:', errs[:5]); raise
        await pg.evaluate("window.D2_V4 = true"); await pg.evaluate(D2)
        # the crew's own life (a fever, a wedding, 14-crewlife.js) is not what is tested here: it would give the skipper days off by chance
        NOLIFE = "lifeDay = () => {}; lifeInjury = () => {};"; await pg.evaluate(NOLIFE)
        R = {}; S1L = None

        # S1 (dry): line 2 + 2 at 6 h, one jig place, out at 05:00, you aboard: the day from the answers, and the next days
        r = await pg.evaluate("""(async () => { D2.reset(1); const home = D2.boat('sjark', 2, true); D2.gear('line', 4); await mapNeed(portById(home).p, 14);
          const F = D2.spots(2, 4, 12), J = D2.spots(1, 2.5, 4);
          const o = S.ops = plan2New({home, rig:'line', jig:true, places:[D2.felt('f1', F[0], 2, 6), D2.felt('f2', F[1], 2, 6), D2.juks('j1', J[0])], dep:5, land:{mode:'near', port:null, when:'trip'}});
          o.M = D2.plant(o); const H = S.t / 60, H0 = plan2NextDep(o, H), d1 = D2.dry(o, H0);
          // day 2: the line was hauled and baited by the crew in the evening; the next departure waits for the baiting if it must
          const H2 = plan2NextDep(o, H0 + 20, d1.day.end), d2 = D2.dry(o, H2);
          // day 2 when the line is NOT baited yet
          const d2u = D2.dry(o, H2, {aboard:{line:{n:4, baited:0}}});
          const chk = plan2Check(o);
          return {H0:D2.h(H0), dep:driftClock(driftHod(H0)), d1:{steps:d1.day.steps, text:d1.text, end:D2.h(d1.day.end), home:D2.h(d1.day.home), why:d1.day.why[0], skipped:d1.day.skipped}, d2:{steps:d2.day.steps, text:d2.text, H2:D2.h(H2), dep:driftClock(driftHod(H2))}, d2u:{text:d2u.text, skipped:d2u.day.skipped}, chk, M:o.M}; })()""")
        d1, d2 = r['d1'], r['d2']; k1 = steps(d1); k2 = steps(d2)
        print('S1 dag 1:'); print('  ' + '\n  '.join(d1['text']))
        tr = [s for s in d1['steps'] if s['k'] == 'trekk']; st_ = [s for s in d1['steps'] if s['k'] == 'sett']; jg = [s for s in d1['steps'] if s['k'] == 'juks']
        print(ok(r['chk']['ok'] and r['dep'] == '05:00' and k1[:3] == ['avgang', 'sett:f1', 'sett:f2'] and 'juks:j1' in k1 and k1.index('juks:j1') < k1.index('trekk:f1') < k1.index('trekk:f2') < k1.index('lever') < k1.index('hjem')), 'S1 the day: out at 05:00, set field 1 and 2, jig, haul 1 and 2, land, home', k1)
        print(ok(len(tr) == 2 and all(6.0 - 1e-6 <= s['soakH'] <= 7.0 for s in tr) and all(not s['reset'] for s in tr)), 'S1 the line is hauled when the soak is up (6 h, at most 7), not set again, and comes home for baiting', [round(s['soakH'], 2) for s in tr])
        print(ok(jg and jg[0]['h'] >= 3 and abs(jg[0]['until'] - tr[0]['t']) < 0.4), 'S1 the jig gets the hours until the first haul is due', [round(jg[0]['h'], 2) if jg else None])
        eg = [s for s in d1['steps'] if s['k'] == 'egning']; hv = [s for s in d1['steps'] if s['k'] == 'hvile']
        print(ok(d1['home'] - r['H0'] <= 15 and ('kortere dag' in d1['why'] or d1['home'] - r['H0'] <= 14) and eg and eg[0]['n'] == 4 and eg[0]['where'] == 'mannskapet' and hv and hv[0]['until'] >= eg[0]['ready']), 'S1 home within 15 h and the day says why it runs over 14 (the plant 16 nm away); the crew bait the 4 tubs at home and the rest lasts until they are ready', [round(d1['home'] - r['H0'], 2), d1['why'], eg[0]['where'] if eg else None])
        same = len(k1) == len(k2) and all(a == c for a, c in zip(k1, k2)) and all(abs((a['t'] - r['H0']) - (c['t'] - r['d2']['H2'])) < 0.2 for a, c in zip(d1['steps'], d2['steps']) if a['t'] is not None)
        print(ok(same and r['d2']['dep'] == '05:00'), 'S1 day 2 is day 1 again, at 05:00, step for step within 12 minutes', [r['d2']['dep'], k2])
        print(ok(any('ikke egnet' in x['no'] for x in r['d2u']['skipped']) and 'sett:f1' not in steps({'steps': []})), 'S1 with the line not baited the fields are skipped with the reason', [x['no'] for x in r['d2u']['skipped']])

        # S2 (dry): nets 6 + 6 + 6 at 24 h, crew alone: day 1 sets, day 2 hauls and sets again in order
        r = await pg.evaluate("""(async () => { D2.reset(2); const home = D2.boat('sjark', 3, false); D2.gear('garn', 18); await mapNeed(portById(home).p, 14);
          const F = D2.spots(3, 4, 12), J = D2.spots(1, 2.5, 4);
          const o = S.ops = plan2New({home, rig:'garn', jig:true, places:[D2.felt('g1', F[0], 6, 24), D2.felt('g2', F[1], 6, 24), D2.felt('g3', F[2], 6, 24), D2.juks('j1', J[0])], dep:5, land:{mode:'near', port:null, when:'trip'}});
          o.M = D2.plant(o); const H0 = plan2NextDep(o, S.t / 60), d1 = D2.dry(o, H0);
          const sets = d1.day.steps.filter(s => s.k === 'sett').map(s => ({fid:s.pid, kind:'garn', n:s.n, tSet:Math.round((s.t + s.h) * 60), x:0, y:0}));
          const H2 = plan2NextDep(o, H0 + 20, d1.day.end), d2 = D2.dry(o, H2, {sets, aboard:{garn:0}}), chk = plan2Check(o);
          return {chk:chk.ok, d1:{steps:d1.day.steps, text:d1.text, skipped:d1.day.skipped}, d2:{steps:d2.day.steps, text:d2.text}}; })()""")
        k1 = steps(r['d1']); k2 = steps(r['d2']); tr = [s for s in r['d2']['steps'] if s['k'] == 'trekk']
        print('S2 dag 1:'); print('  ' + '\n  '.join(r['d1']['text'])); print('S2 dag 2:'); print('  ' + '\n  '.join(r['d2']['text']))
        print(ok(r['chk'] and k1[:4] == ['avgang', 'sett:g1', 'sett:g2', 'sett:g3'] and 'juks:j1' in k1 and 'trekk:g1' not in k1 and len(r['d1']['skipped']) == 3), 'S2 day 1 sets the three strings, jigs, and says the hauls come tomorrow', [k1, [x['no'] for x in r['d1']['skipped']]])
        print(ok([k for k in k2 if k.startswith('trekk')] == ['trekk:g1', 'trekk:g2', 'trekk:g3'] and all(24.0 - 1e-6 <= s['soakH'] <= 26 and s['reset'] for s in tr) and k2.count('sett:g1') == 1 and 'lever' in k2), 'S2 day 2 hauls and sets again in order, each after 24–26 h, and lands', [k2, [round(s['soakH'], 2) for s in tr]])

        # S3 (dry): pots 6 + 6 at 48 h (on the new speed sjark, who has room for 12 since OB10: since OB16, valg 25 A, kyst15 has no room for pots) with the jig; bait bought at the plant when it is short
        r = await pg.evaluate("""(async () => { D2.reset(3); const home = D2.boat('sjarkny', 3, false); D2.gear('teine', 12, 0); await mapNeed(portById(home).p, 14);
          const F = D2.spots(2, 4, 12), J = D2.spots(1, 2.5, 4);
          const o = S.ops = plan2New({home, rig:'teiner', jig:true, places:[D2.felt('t1', F[0], 6, 48), D2.felt('t2', F[1], 6, 48), D2.juks('j1', J[0])], dep:5, land:{mode:'near', port:null, when:'full'}});
          o.M = D2.plant(o); const H0 = plan2NextDep(o, S.t / 60), d0 = D2.dry(o, H0);
          const d1 = D2.dry(o, H0, {aboard:{teine:12, bait:12 * GPRICE.potBait * 2}});
          const sets = d1.day.steps.filter(s => s.k === 'sett').map(s => ({fid:s.pid, kind:'teine', n:s.n, tSet:Math.round((s.t + s.h) * 60), x:0, y:0}));
          const H2 = plan2NextDep(o, H0 + 20, d1.day.end), d2 = D2.dry(o, H2, {sets, aboard:{teine:0, bait:12 * GPRICE.potBait}});
          const H3 = plan2NextDep(o, H2 + 20, d2.day.end), d3 = D2.dry(o, H3, {sets, aboard:{teine:0, bait:12 * GPRICE.potBait}});
          return {d0:{steps:d0.day.steps, text:d0.text, skipped:d0.day.skipped}, d1:{steps:d1.day.steps, text:d1.text}, d2:{steps:d2.day.steps, text:d2.text, skipped:d2.day.skipped}, d3:{steps:d3.day.steps, text:d3.text}}; })()""")
        k0 = steps(r['d0']); k1 = steps(r['d1']); k2 = steps(r['d2']); k3 = steps(r['d3']); tr = [s for s in r['d3']['steps'] if s['k'] == 'trekk']
        print('S3 uten agn:'); print('  ' + '\n  '.join(r['d0']['text'])); print('S3 dag 3:'); print('  ' + '\n  '.join(r['d3']['text']))
        print(ok('agn' in k0 and 'sett:t1' not in k0 and any('agn' in x['no'] for x in r['d0']['skipped'])), 'S3 without bait the pots are not set, and the day buys bait at the plant', [k0, [x['no'] for x in r['d0']['skipped']]])
        print(ok(k1[:3] == ['avgang', 'sett:t1', 'sett:t2'] and 'juks:j1' in k1 and 'trekk:t1' not in k2 and any('døgn' in x['no'] or 'morgen' in x['no'] for x in r['d2']['skipped'])), 'S3 day 1 sets both strings; day 2 only jigs and says when the pots are hauled', [k1, k2, [x['no'] for x in r['d2']['skipped']]])
        print(ok([k for k in k3 if k.startswith('trekk')] == ['trekk:t1', 'trekk:t2'] and all(48.0 - 1e-6 <= s['soakH'] <= 51 and s['reset'] for s in tr)), 'S3 day 3 hauls the pots after 48 h and sets them again', [k3, [round(s['soakH'], 2) for s in tr]])

        # S7 (dry): the landing rule: nearest or chosen plant; every trip, when the hold is full or the fish must go, every N days
        r = await pg.evaluate("""(async () => { D2.reset(7); const home = D2.boat('sjark', 2, true); await mapNeed(portById(home).p, 14);
          const J = D2.spots(2, 2.5, 6), mk = land => { const o = S.ops = plan2New({home, rig:'juksa', jig:true, places:[D2.juks('j1', J[0]), D2.juks('j2', J[1])], dep:5, land}); o.M = land.mode === 'port' ? land.port : D2.plant(o); return o; };
          const H0 = plan2NextDep(mk({mode:'near', when:'trip'}), S.t / 60), K = (o, over) => { const d = D2.dry(o, H0, over); return {k:d.day.steps.map(s => s.k + (s.port ? ':' + s.port : '') + (s.kg ? ':' + s.kg : '')), text:d.text}; };
          const near = K(mk({mode:'near', when:'trip'})), port = K(mk({mode:'port', port:'husoy', when:'trip'}));
          const full0 = K(mk({mode:'near', when:'full'}), {hold:1000, cap:6500, fresh:100}), full1 = K(mk({mode:'near', when:'full'}), {hold:6000, cap:6500, fresh:100}), fresh = K(mk({mode:'near', when:'full'}), {hold:1000, cap:6500, fresh:60});
          const days0 = K(mk({mode:'near', when:'days', days:2}), {hold:500, cap:6500, fresh:100, dayIndex:1}), days1 = K(mk({mode:'near', when:'days', days:2}), {hold:500, cap:6500, fresh:100, dayIndex:2});
          const chkBad = plan2Check(mk({mode:'port', port:'finnsnes', when:'trip'})).errors;
          return {near, port, full0, full1, fresh, days0, days1, chkBad}; })()""")
        L = lambda x: [k for k in x['k'] if k.startswith('lever') or k.startswith('behold')]
        print('S7:', {k: L(v) for k, v in r.items() if k != 'chkBad'})
        print(ok(L(r['near']) == ['lever:botnhamn'] and L(r['port']) == ['lever:husoy']), 'S7 the nearest plant, or the chosen one', [L(r['near']), L(r['port'])])
        print(ok(L(r['full0']) == ['behold:1000'] and L(r['full1']) == ['lever:botnhamn'] and L(r['fresh']) == ['lever:botnhamn']), 'S7 «when the hold is full»: keeps 1 000 of 6 500 kg aboard, lands at 6 000 kg, and lands when the fish must go', [L(r['full0']), L(r['full1']), L(r['fresh'])])
        print(ok(L(r['days0']) == ['behold:500'] and L(r['days1']) == ['lever:botnhamn'] and any('fiskemottak' in e for e in r['chkBad'])), 'S7 «every 2 days» lands on the even day; a chosen port without a plant is refused', [L(r['days0']), L(r['days1']), r['chkBad']])

        # S12 (dry): older plans are switched off with a word and a v4 is kept; nothing else is touched: the gear in the sea, the crew, the
        # catch and the money stay (Ø12 C 08.11.2026: the old plan's code is gone, so its engine and the switch's off side are not asked for)
        r = await pg.evaluate("""(() => { const R = {}; D2.reset(12); D2.boat('sjark', 2, true); D2.gear('garn', 6);
          S.sets = [{id:'s12', vid:S.cur, kind:'garn', n:6, a:{x:S.boat.pos.x, y:S.boat.pos.y - 2}, b:{x:S.boat.pos.x + 0.3, y:S.boat.pos.y - 2}, t:S.t, fid:'f1'}];
          S.hold = [{sp:'torsk', kg:120, cls:'m', t:S.t, fresh:90}];
          const keep = () => JSON.stringify([S.sets, S.crew.map(c => c.id), holdTotal(), S.cash, S.pgear.nets]), k0 = keep();
          S.ops = {v:3, on:true, home:'finnsnes', rig:'garn', fields:[{id:'f1', x:0, y:0, n:6, soak:24}], jigs:[], rep:[]};
          const n = S.msgs.length; R.v3 = plan2Ops() === null && S.ops === null && S.msgs.length === n + 1 && /slått av/.test(S.msgs[n].no) && /Redskapet i sjøen står/.test(S.msgs[n].no);
          R.kept = keep() === k0;
          S.ops = {v:2, on:true, sess:[]}; R.v2 = plan2Ops() === null && S.ops === null && keep() === k0;
          const o4 = S.ops = plan2New({home:'finnsnes'}); R.v4 = plan2Ops() === o4 && S.ops === o4;
          R.oldGone = ['driftOps', 'driftNew', 'driftMake', 'driftCheck', 'driftSketch', 'DRIFTUI', 'DRIFTCTX'].filter(k => { try { return typeof eval(k) !== 'undefined'; } catch (e){ return false; } });
          S.sets = []; S.hold = []; return R; })()""")
        print(ok(r['v3'] and r['kept'] and r['v2'] and r['v4'] and not r['oldGone']), 'S12 v3 and v2 are switched off with a word, the gear in the sea, the crew, the catch and the money stay; a v4 is kept; the old plan\'s code is gone', r)

        # the watch rules (Jonas 26.10.2026): four hands, a wheelhouse, bunks for everyone aboard, two watches of 12 hours
        r = await pg.evaluate("""(async () => { D2.reset(6); const J = D2.spots(2, 4, 12); const mk = (vt, n, me) => { const home = D2.boat(vt, n, me); const o = S.ops = plan2New({home, rig:'juksa', jig:true, places:[D2.juks('j1', J[0]), D2.juks('j2', J[1])], rhythm:'watch'}); o.M = D2.plant(o); return o; };
          const R = {}; R.three = plan2Check(mk('kyst15', 3, false)).errors; R.four = plan2Check(mk('kyst15', 4, false)).ok; R.fiveOnSjark = plan2Check(mk('sjark', 4, true)).errors;
          const o = mk('kyst15', 4, false); const d = D2.dry(o, S.t / 60 + 3); R.text = d.text; R.vakt = d.day.steps.filter(s => s.k === 'vakt').map(s => [driftClock(driftHod(s.t)), s.w, s.who.length, driftClock(driftHod(s.until))]); R.lever = d.day.steps.some(s => s.k === 'lever' && s.full); return R; })()""")
        print('S6 (vaktene):'); print('  ' + '\n  '.join(r['text']))
        print(ok(any('fire' in e for e in r['three']) and r['four'] and any('køyer til alle' in e for e in r['fiveOnSjark'])), 'S6 (dry) three hands refused, four go, and five aboard with four bunks refused', [r['three'], r['fiveOnSjark']])
        print(ok(len(r['vakt']) >= 2 and all(v[2] == 2 for v in r['vakt']) and r['vakt'][0][1] != r['vakt'][1][1] and all(v[3] in ('06:00', '18:00') for v in r['vakt']) and r['lever']), 'S6 (dry) two watches of two, changing at 06:00 and 18:00, landing when the hold is full', r['vakt'])

        # ---- the engine (part 2): the days played minute by minute
        def tl(L, n=60): return '\n'.join('  %-10s %-48s en=%3s fat=%3s hold=%5s' % tuple(e[:5]) for e in L['ev'][:n])
        def days(L): return [d for d in L['days']]
        def outs(L): return [e[0] for e in L['ev'] if 'unmooring@' in e[1] and e[1].startswith('fish')]
        def logs(L, pat): return [e for e in L['log'] if pat in e[1]]
        print('== S1 med motoren: line 2 + 2 ved 6 t, juksa, ut kl. 05:00, deg om bord, tre døgn')
        L = await pg.evaluate("""(async () => { D2.reset(21); const home = D2.boat('sjark', 2, true); D2.gear('line', 4); S.pgear.bait = {makrell:60}; await mapNeed(portById(home).p, 14);
          const F = D2.spots(2, 4, 12), J = D2.spots(1, 2.5, 4);
          const o = S.ops = plan2New({home, rig:'line', jig:true, places:[D2.felt('f1', F[0], 2, 6), D2.felt('f2', F[1], 2, 6), D2.juks('j1', J[0])], dep:5, land:{mode:'near', port:null, when:'trip'}});
          const err = await D2.make(o); if (err) return {err}; o.on = true;
          const L = await D2.run(3 * 1440, 'open', 'S1e'); L.err = err; L.legs = Object.keys(o.legs).length; return L; })()""")
        if L.get('err') and not L.get('ev'): print('FEIL S1e plan2Make:', L['err'])
        else:
            print(tl(L, 70)); print('  dager:', len(L['days'])); [print('   ' + d['at'] + ' | ' + ' | '.join(d['text'][:12])) for d in L['days']]
            print('  log:', '\n   '.join(['%s %s' % tuple(e) for e in L['log'] if 'WP' not in e[1] and 'rekord' not in e[1] and ': «' not in e[1]][:70]))
            print('  gearLog:', L['gearLog']); print('  stats:', json.dumps(L['stats'], ensure_ascii=False)[:800]); print('  ops:', json.dumps(L['ops'], ensure_ascii=False)[:300]); print('  fin:', L['fin'])
            o_ = outs(L); hauls = [g for g in L['gearLog'] if g['haul']]
            print(ok(not L['err'] and len(o_) >= 3 and all(x.endswith('05:00') or x.endswith('05:01') or x.endswith('05:02') or x.endswith('05:03') or x.endswith('05:04') or x.endswith('05:05') for x in o_[:3])), 'S1 out at 05:00 (within 5 min) three days running', o_)
            # (a line lost in the weather is the sea's own chance, gearHour: its tubs are gone for the rest of the run, so the field after it
            # is left and fewer tubs come home to be baited; one of three open runs lost one, 07.11 and 08.11.2026. Forced at 08:00 on day 1
            # 12.11.2026: out and home each day as before, 3 hauls and 3 baitings instead of 6)
            lost = [g for g in L['gearLog'] if g.get('lost') and not g['haul']]; days = {g['set'][:2] for g in L['gearLog']}
            print(ok(len(lost) <= 1 and len(days) >= 3 and len(hauls) >= (6 if not lost else 3) and all(6.0 - 0.05 <= g['soak'] <= 7.5 for g in hauls)), 'S1 the line is set on both fields and hauled after 6-7.5 h each day (a line lost in the weather is not hauled, and its field is left after)', [(g['set'], g['soak']) for g in hauls], 'tapt', [(g['set'], g['lost']) for g in lost])
            print(ok(len(logs(L, 'Ferdig med fisket')) >= 3), 'S1 the jig fishes each day', len(logs(L, 'Ferdig med fisket')))
            print(ok(len(L['stats']['days']) >= 3 and all(d['trips'] >= 1 and d['kg'] > 0 for d in L['stats']['days'][:3])), 'S1 landed each day: the statistics have three days with kg and kr', [(d['d'], d['trips'], d['kg'], d['kr']) for d in L['stats']['days']])
            # (19.12.2026, PR #871: the tubs baited are counted by day, egn_ok above; before, the log lines were counted, four asked for)
            eok, erows = egn_ok(hauls, logs(L, 'stamper er egnet'))
            print(ok(len(logs(L, 'Fortøyd i Finnsnes')) >= 3 and eok), 'S1 home at Finnsnes each day, and every day\'s tubs hauled are baited again before the next morning (at sea on the way home, or at the quay)', [len(logs(L, 'Fortøyd i Finnsnes')), erows])
            print(ok(L['ops']['on'] and not L['ops']['stop']), 'S1 the plan is still on after three days', L['ops'])
            S1L = L
        print('== S2 med motoren: garn 6 + 6 + 6 ved 24 t, mannskapet alene, tre døgn')
        L = await pg.evaluate("""(async () => { D2.reset(22); const home = D2.boat('sjark', 3, false); D2.gear('garn', 18); await mapNeed(portById(home).p, 14);
          const F = D2.spots(3, 4, 12), J = D2.spots(1, 2.5, 4);
          const o = S.ops = plan2New({home, rig:'garn', jig:true, places:[D2.felt('g1', F[0], 6, 24), D2.felt('g2', F[1], 6, 24), D2.felt('g3', F[2], 6, 24), D2.juks('j1', J[0])], dep:5, land:{mode:'near', port:null, when:'trip'}});
          const err = await D2.make(o); if (err) return {err}; o.on = true;
          const L = await D2.run(3 * 1440, 'open', 'S2e'); L.err = err; return L; })()""")
        if L.get('err') and not L.get('ev'): print('FEIL S2e plan2Make:', L['err'])
        else:
            print(tl(L, 70)); [print('   ' + d['at'] + ' | ' + ' | '.join(d['text'][:12])) for d in L['days']]
            print('  log:', '\n   '.join(['%s %s' % tuple(e) for e in L['log'] if 'WP' not in e[1] and 'rekord' not in e[1] and ': «' not in e[1]][:60]))
            print('  gearLog:', L['gearLog']); print('  stats:', json.dumps(L['stats'], ensure_ascii=False)[:600]); print('  ops:', json.dumps(L['ops'], ensure_ascii=False)[:300]); print('  fin:', L['fin'])
            hauls = [g for g in L['gearLog'] if g['haul']]; d1 = [g for g in L['gearLog'] if g['set'].startswith('D1')]
            print(ok(not L['err'] and len(d1) == 3 and all(g['n'] == 6 for g in d1)), 'S2 day 1 sets the three strings of six', [(g['set'], g['n']) for g in d1])
            print(ok(len(hauls) >= 6 and all(24.0 - 0.05 <= g['soak'] <= 26 for g in hauls)), 'S2 every string is hauled after 24-26 h, and set again', [(g['set'], g['soak']) for g in hauls])
            print(ok(len(L['fin']['sets']) == 3 and len(L['stats']['days']) >= 2), 'S2 three strings stand at the end, and the catch was landed on day 2 and 3', [L['fin']['sets'], [(d['d'], d['kg']) for d in L['stats']['days']]])
        print('== S3 med motoren: 6 + 6 teiner ved 48 t, juksa, agn kjøpt på mottaket, fire døgn (den nye hurtigsjarken: kyst15 har ikke plass til teiner fra OB16, valg 25 A)')
        L = await pg.evaluate("""(async () => { D2.reset(23); const home = D2.boat('sjarkny', 3, false); D2.gear('teine', 12, 0); await mapNeed(portById(home).p, 14);
          const F = D2.spots(2, 4, 12), J = D2.spots(1, 2.5, 4);
          const o = S.ops = plan2New({home, rig:'teiner', jig:true, places:[D2.felt('t1', F[0], 6, 48), D2.felt('t2', F[1], 6, 48), D2.juks('j1', J[0])], dep:5, land:{mode:'near', port:null, when:'full'}});
          const err = await D2.make(o); if (err) return {err}; o.on = true; const c0 = S.cash;
          const L = await D2.run(4 * 1440, 'open', 'S3e'); L.err = err; L.spent = Math.round(c0 - S.cash); L.bait = S.pgear.bait; return L; })()""")
        if L.get('err') and not L.get('ev'): print('FEIL S3e plan2Make:', L['err'])
        else:
            print(tl(L, 80)); [print('   ' + d['at'] + ' | ' + ' | '.join(d['text'][:12])) for d in L['days']]
            print('  log:', '\n   '.join(['%s %s' % tuple(e) for e in L['log'] if 'WP' not in e[1] and 'rekord' not in e[1] and ': «' not in e[1]][:60]))
            print('  gearLog:', L['gearLog']); print('  ops:', json.dumps(L['ops'], ensure_ascii=False)[:300]); print('  fin:', L['fin'], 'spent', L['spent'], 'bait', L['bait'])
            hauls = [g for g in L['gearLog'] if g['haul']]; bought = logs(L, 'Kjøpte')
            print(ok(not L['err'] and bought and all(g['n'] == 6 for g in L['gearLog'][:2]) and len(L['gearLog']) >= 2), 'S3 bait is bought at the plant, then both strings of 6 pots are set', [bought[:2], [(g['set'], g['n']) for g in L['gearLog'][:2]]])
            # (a string lost in the weather is the sea's own chance, gearHour: about 1 % a string over two days in ordinary weather; the plan
            # says so and does not haul it, so it is counted with the hauled ones, 07.11.2026)
            lost = [g for g in L['gearLog'][:2] if g.get('lost') and not g['haul']]
            print(ok(len(hauls) >= 1 and len(lost) <= 1 and len(hauls) + len(lost) >= 2 and all(48.0 - 0.05 <= g['soak'] <= 52 for g in hauls)), 'S3 the pots are hauled after 48-52 h and set again (a string lost in the weather is not hauled)', [(g['set'], g['soak']) for g in hauls], 'tapt', [(g['set'], g['lost']) for g in lost])
            print(ok(L['ops']['on'] and not L['ops']['stop']), 'S3 the plan is still on after four days', L['ops'])
        print('== S7 med motoren: valgt mottak, og «når lasten er full» holder fangsten om bord')
        L = await pg.evaluate("""(async () => { D2.reset(27); const home = D2.boat('sjark', 2, true); await mapNeed(portById(home).p, 14);
          const J = D2.spots(1, 2.5, 4);
          const o = S.ops = plan2New({home, rig:'juksa', jig:true, places:[D2.juks('j1', J[0])], dep:5, land:{mode:'port', port:'husoy', when:'trip'}});
          const err = await D2.make(o); if (err) return {err}; o.on = true; const L = await D2.run(1440, 'open', 'S7e');
          D2.reset(28); const home2 = D2.boat('sjark', 2, true); await mapNeed(portById(home2).p, 14);
          const o2 = S.ops = plan2New({home:home2, rig:'juksa', jig:true, places:[D2.juks('j1', J[0])], dep:5, land:{mode:'near', port:null, when:'full'}});
          const err2 = await D2.make(o2); if (err2) return {err:err2}; o2.on = true; const L2 = await D2.run(1440, 'open', 'S7f');
          return {err, M:o.M, port:L.stats.sum.port, days:L.days.map(d => d.text.slice(0, 8)), ev:L.ev.slice(0, 30), full:{M:o2.M, hold:L2.fin.hold, port:L2.fin.port, days:L2.days.map(d => d.text.slice(0, 8)), stats:L2.stats.sum, ev:L2.ev.slice(0, 30), log:L2.log.filter(e => /Fortøyd|Beholder|levert/.test(e[1]))}}; })()""")
        if L.get('err') and 'M' not in L: print('FEIL S7e plan2Make:', L['err'])
        else:
            print('  valgt:', L['M'], L['port'], L['days']); print('  full:', json.dumps(L['full'], ensure_ascii=False)[:1200])
            print(ok(L['M'] == 'husoy' and 'husoy' in L['port']), 'S7 the chosen plant (Husøy) is where the plan lands', [L['M'], L['port']])
            print(ok(L['full']['hold'] > 0 and L['full']['port'] == 'finnsnes' and L['full']['stats']['trips'] == 0), 'S7 «when the hold is full»: the day\'s small catch stays aboard at home, nothing landed yet', [L['full']['hold'], L['full']['port'], L['full']['stats']['trips']])
        print('== S14: statistikken etter S1, og etter lagring og omlasting')
        if S1L:
            d = S1L['stats']['days']; sm = S1L['stats']['sum']
            print(ok(len(d) >= 3 and sum(x['kg'] for x in d) == sm['kg'] and sum(x['trips'] for x in d) == sm['trips'] and all(x['sp'] and x['port'] for x in d[:3])), 'S14 three days with kg, kr, species and plant, and the sum adds up', [(x['d'], x['kg'], x['kr'], list(x['sp'].items())[:3], x['port']) for x in d[:3]])
            r = await pg.evaluate("""(async () => { D2.reset(29); const home = D2.boat('sjark', 2, true); const o = S.ops = plan3New({x:portById(home).p.x, y:portById(home).p.y - 3}, 'juksa', {tackle:'mark'}); o.home = home; o.stats.days.push({d:'2028-03-06', trips:1, kg:216, kr:3875, lott:2087, cost:761, conf:0, sp:{torsk:120}, port:{botnhamn:216}}); o.stats.sum.kg = 216; save(); return S.ops.stats.sum.kg; })()""")
            await pg.reload(); await pg.wait_for_timeout(2500)
            # (a v5 plan since DP3-3: a v4 plan is switched off when the game starts with DRIFT3 on, which is what it should do now)
            r2 = await pg.evaluate("S.ops && S.ops.v === 5 && S.ops.stats && S.ops.stats.days.length === 1 && S.ops.stats.days[0].kg === 216 && S.ops.stats.sum.kg === 216")
            print(ok(r == 216 and r2), 'S14 the statistics survive a save and a reload', [r, r2])
            # (the page is new, so the crew's own life is switched off again, 25.12.2026: every scenario after this one had it on, and the
            # hand S21 follows went down with a fever at 06:00 on some rows)
            await pg.evaluate("window.D2_V4 = true"); await pg.evaluate(D2); await pg.evaluate(NOLIFE)
        # ---- part 3: the weather without a search, the energy and the tiredness, the watches, the rules with a date, the takeover
        print('== S4: været. Grense 10 m/s. Dag 1: 12 m/s kl. 03–08. Dag 2: fint ved avgang, 15 m/s kl. 11–14. Mannskapet alene.')
        L = await pg.evaluate("""(async () => { D2.reset(24); const home = D2.boat('sjark', 2, false); D2.gear('line', 4); S.pgear.bait = {makrell:60}; await mapNeed(portById(home).p, 14);
          const F = D2.spots(2, 4, 12), J = D2.spots(1, 2.5, 4);
          const o = S.ops = plan2New({home, rig:'line', jig:true, places:[D2.felt('f1', F[0], 2, 6), D2.felt('f2', F[1], 2, 6), D2.juks('j1', J[0])], dep:5, wx:{wind:10, hs:1.5}, land:{mode:'near', port:null, when:'trip'}});
          const err = await D2.make(o); if (err) return {err}; o.on = true;
          let LR = 0; const lr0 = leiaRoute; leiaRoute = (...a) => { LR++; return lr0(...a); };
          // the wind by the hour asked for, so the forecast sees it too: 12 m/s 03-08 on day 1, 15 m/s 11-14 on day 2, else 5
          const wind0 = windAt; windAt = (H, p) => { const h = driftHod(H), d = Math.floor((H * 60 - D2.T0) / 1440) + 1; return d === 1 && h >= 3 && h < 8 ? 12 : d === 2 && h >= 11 && h < 14 ? 15 : 5; }; const dir0 = windDir; windDir = () => 200;
          const L = await D2.run(2 * 1440 + 600, 'open', 'S4e'); leiaRoute = lr0; windAt = wind0; windDir = dir0; L.err = err; L.LR = LR; L.ly = o.ly; return L; })()""")
        if L.get('err') and not L.get('ev'): print('FEIL S4e plan2Make:', L['err'])
        else:
            print(tl(L, 90)); [print('   ' + d['at'] + ' | ' + ' | '.join(d['text'][:10])) for d in L['days']]
            print('  log:', '\n   '.join(['%s %s' % tuple(e) for e in L['log'] if 'WP' not in e[1] and 'rekord' not in e[1] and ': «' not in e[1]][:70]))
            print('  msgs:', '\n   '.join(['%s %s' % tuple(e) for e in L['msgs'] if 'Trofeveggen' not in e[1]][:20]))
            print('  gearLog:', L['gearLog']); print('  ops:', json.dumps(L['ops'], ensure_ascii=False)[:400]); print('  LR:', L['LR'], 'ly:', L['ly'])
            o_ = outs(L); waits = [m for m in L['msgs'] if 'Venter på været' in m[1]]
            print(ok(len(o_) >= 1 and o_[0].startswith('D1 08:') and waits and 'Går kl. 08:00' in waits[0][1]), 'S4 day 1: the plan waits for the weather with the hour it will go, and goes at 08:00', [o_[:1], waits[:1]])
            ly = logs(L, 'Går i ly'); back = [e for e in L['ev'] if e[0].startswith('D2') and '-:port@' in e[1]]
            print(ok(len(o_) >= 2 and o_[1].startswith('D2 05:0') and ly and back), 'S4 day 2: out at 05:00, the gale at 11 sends her to shelter on the kept legs, and she is moored', [o_[1:2], ly[:1], back[:1]])
            out3 = [x for x in o_ if x.startswith('D2 1')]; hauls = [g for g in L['gearLog'] if g['haul'] and g['set'].startswith('D2')]
            print(ok(out3 and hauls and all(g['soak'] >= 6 for g in hauls) and L['ops']['on'] and not L['ops']['stop']), 'S4 day 2: she goes out again when the wind drops, hauls the line that stood, and the plan is still on', [out3, [(g['set'], g['soak']) for g in hauls], L['ops']['on']])
            print(ok(L['LR'] == 0), 'S4 no route was searched while the plan ran (the shelter used the kept legs)', L['LR'])
        print('== S5: energien. Deg om bord med 0 % kl. 03:00; så mannskapet slitne midt på dagen.')
        S5 = lambda at, fat: pg.evaluate("""(async ([at, fat]) => { D2.reset(25); const home = D2.boat('sjark', 2, true); D2.gear('line', 4); S.pgear.bait = {makrell:60}; await mapNeed(portById(home).p, 14);
          const F = D2.spots(2, 4, 12), J = D2.spots(1, 2.5, 4);
          const o = S.ops = plan2New({home, rig:'line', jig:true, places:[D2.felt('f1', F[0], 2, 6), D2.felt('f2', F[1], 2, 6), D2.juks('j1', J[0])], dep:5, land:{mode:'near', port:null, when:'trip'}});
          const err = await D2.make(o); if (err) return {err}; o.on = true; S.energy = 0;
          let dep = null; const hook = i => { if (dep == null && S.boat.status === 'unmooring') dep = S.t; if (dep != null && S.t === dep + at) for (const c of S.crew) c.fatigue = fat; };
          const L = await D2.run(1440 + 600, 'open', 'S5e', hook); L.err = err; return L; })""", [at, fat])
        # tired (72) with strength left when the line is due: five hours and a half after the departure, the line has stood four. Till 31.12.2026 they were
        # set to 75 after four hours; that is worn out (85, DRP2.worn, D4-1b no. 6) before the line is due, and has a check of its own below
        L = await S5(330, 73)
        if L.get('err') and not L.get('ev'): print('FEIL S5e plan2Make:', L['err'])
        else:
            print(tl(L, 60)); [print('   ' + d['at'] + ' | ' + ' | '.join(d['text'][:10])) for d in L['days']]
            print('  log:', '\n   '.join(['%s %s' % tuple(e) for e in L['log'] if 'WP' not in e[1] and 'rekord' not in e[1] and ': «' not in e[1]][:40]))
            print('  msgs:', '\n   '.join(['%s %s' % tuple(e) for e in L['msgs'] if 'Trofeveggen' not in e[1]][:12])); print('  gearLog:', L['gearLog'])
            o_ = outs(L); waits = [m for m in L['msgs'] if 'Du må hvile til' in m[1]]; enAt = [e for e in L['ev'] if 'unmooring' in e[1]]
            print(ok(waits and o_ and not o_[0].startswith('D1 05:0') and enAt and enAt[0][2] >= 50), 'S5 with 0 % energy the plan waits, says until when, and goes out rested', [waits[:1], o_[:1], enAt[:1]])
            cut = logs(L, 'Mannskapet er slitne'); hauls = [g for g in L['gearLog'] if g['haul']]
            d1h = [g for g in hauls if g['set'].startswith('D1')]; d1l = [g for g in L['gearLog'] if g['set'].startswith('D1') and g.get('lost') and not g['haul']]   # (a line lost in the weather, as in S1)
            print(ok(cut and len(d1h) >= 1 and len(d1h) + len(d1l) == 2 and all(5.9 <= g['soak'] <= 7 for g in d1h) and logs(L, 'Fortøyd i Finnsnes')), 'S5 the tired crew end the day: no more jigging, the line is still hauled when due (within 3 h), then in', [cut[:1], [(g['set'], g['soak']) for g in d1h]])
        W = await S5(240, 75)
        if W.get('err') and not W.get('ev'): print('FEIL S5w plan2Make:', W['err'])
        else:
            g1 = [(g['set'], g['haul'], g['soak'], bool(g.get('lost'))) for g in W['gearLog'] if g['set'].startswith('D1')]; up = [g for g in g1 if g[1]]
            print(ok(logs(W, 'Mannskapet er utslitt') and len(g1) == 2 and len(up) >= 1 and all(g[1].startswith('D2') and g[2] <= 24 for g in up) and all(g[1] or g[3] for g in g1)), 'S5 worn out (85) before the line is due: it stands, they rest, and it is hauled next morning within the day it may stand', [logs(W, 'Mannskapet er utslitt')[:1], g1])
        print('== S6: døgndrift med fire på kyst15, 48 timer')
        L = await pg.evaluate("""(async () => { D2.reset(26); const home = D2.boat('kyst15', 4, false); await mapNeed(portById(home).p, 14);
          const J = D2.spots(2, 4, 12);
          const o = S.ops = plan2New({home, rig:'juksa', jig:true, places:[D2.juks('j1', J[0]), D2.juks('j2', J[1])], rhythm:'watch', dep:5, land:{mode:'near', port:null, when:'full'}});
          const err = await D2.make(o); if (err) return {err}; o.on = true;
          const W = []; let fatMax = 0, offWait = 0; const hook = i => { if (i % 60 === 0) W.push(S.crew.map(c => c.sleepW ? 'z' : 'w').join('')); fatMax = Math.max(fatMax, ...S.crew.map(c => c.fatigue)); if (o.run && o.run.wait && o.run.wait.k === 'off') offWait++; };
          const L = await D2.run(2 * 1440, 'open', 'S6e', hook); L.err = err; L.W = W; L.fatMax = Math.round(fatMax); L.offWait = offWait; return L; })()""")
        if L.get('err') and not L.get('ev'): print('FEIL S6e plan2Make:', L['err'])
        else:
            print(tl(L, 40)); [print('   ' + d['at'] + ' | ' + ' | '.join(d['text'][:10])) for d in L['days']]
            print('  vaktene per time:', ''.join(w[0] for w in L['W']), '|', ''.join(w[1] for w in L['W'])); print('  fatMax', L['fatMax'], 'offWait', L['offWait'], 'stats', json.dumps(L['stats']['sum'])[:200], 'fin', L['fin'])
            seq = ''.join(w[0] for w in L['W']); changes = sum(1 for a, c in zip(seq, seq[1:]) if a != c)
            print(ok(L['fatMax'] < 85 and 3 <= changes <= 6 and 'z' in seq and 'w' in seq), 'S6 two watches of 12 hours: the skipper sleeps and wakes at 06 and 18, and the tiredness stays under 85 (a 12-hour watch, Jonas 26.10.2026)', [L['fatMax'], changes])
            print(ok(L['offWait'] == 0 and L['stats']['sum']['trips'] >= 1 and L['ops']['on']), 'S6 the boat never waits for the watch asleep, lands and goes out again', [L['offWait'], L['stats']['sum']['trips'], L['ops']['on']])
        print('== S8: reglene. Et felt stengt til en dato; torskekvoten oppbrukt; åpen gruppe uten deg om bord.')
        L = await pg.evaluate("""(async () => { D2.reset(28); const home = D2.boat('sjark', 2, false); D2.gear('line', 4); await mapNeed(portById(home).p, 14);
          const F = D2.spots(2, 4, 12), J = D2.spots(1, 2.5, 4), R = {};
          const o = S.ops = plan2New({home, rig:'line', jig:true, places:[D2.felt('f1', F[0], 2, 6), D2.felt('f2', F[1], 2, 6), D2.juks('j1', J[0])], dep:5, land:{mode:'near', port:null, when:'trip'}});
          R.warn = plan2Check(o).warnings; const err = await D2.make(o); if (err) return {err}; o.on = true;
          // field 1 closed until the day after tomorrow at 05:00 (the rules with the hour)
          const closeUntil = D2.T0 / 60 + 48 + 2, rb0 = ruBlockMsg; ruBlockMsg = q => { const H = q.H == null ? S.t / 60 : q.H; if (q.gear === 'line' && q.p && dist(q.p, F[0]) < 0.01 && H < closeUntil) return 'Stengt felt (test).'; return rb0(q); };
          const L1 = await D2.run(3 * 1440, 'open', 'S8a'); ruBlockMsg = rb0;
          R.a = {ev:L1.ev.slice(0, 12), wait:L1.ev.filter(e => e[1].includes('?closed')).map(e => e[0]), msgs:L1.msgs.filter(m => /stengt|Stengt/.test(m[1])).slice(0, 3), outs:L1.ev.filter(e => e[1].includes('unmooring@finnsnes') && e[1].startsWith('fish')).map(e => e[0]), on:o.on, stop:o.stop, sets:L1.gearLog.map(g => g.set)};
          // the cod quota used up: not the plan's business (Jonas 27.10.2026): she goes on, the check only notes it
          S.tripOwner = true; const lim = codLimitNow(S.t / 60), q0 = quotaState().torsk; quotaState().torsk = lim + 10; o.on = true; o.stop = null; o.hold = 0; o.run = null; await D2.run(10, 'open', 'S8b'); R.b = {stop:o.stop && o.stop.k, fix:o.stop && o.stop.fix, access:access()}; quotaState().torsk = q0;
          return R; })()""")
        if L.get('err'): print('FEIL S8 plan2Make:', L['err'])
        else:
            print('  S8:', json.dumps(L, ensure_ascii=False)[:1500])
            a = L['a']
            print(ok(any('om bord for å fiske torsk' in w for w in L['warn'])), 'S8 open group without you aboard: the check warns (cod, haddock and saithe are bycatch)', L['warn'][:1])
            print(ok(a['wait'] and a['msgs'] and 'venter til' in a['msgs'][0][1] and a['on'] and not a['stop'] and a['outs'] and a['outs'][0].startswith('D3')), 'S8 a field closed until a date: the plan waits with the date, does not stop, and goes out when it opens', [a['wait'][:1], a['msgs'][:1], a['outs'][:1]])
            print(ok(not L['b']['stop']), 'S8 the cod quota used up does not stop the plan (the rules confiscate cod over the bycatch share at the landing)', L['b'])
        print('== S11: du tar over midt i S1, seiler et stykke, og gir båten tilbake')
        L = await pg.evaluate("""(async () => { D2.reset(31); const home = D2.boat('sjark', 2, true); D2.gear('line', 4); S.pgear.bait = {makrell:60}; await mapNeed(portById(home).p, 14);
          const F = D2.spots(2, 4, 12), J = D2.spots(1, 2.5, 4), R = {};
          const o = S.ops = plan2New({home, rig:'line', jig:true, places:[D2.felt('f1', F[0], 2, 6), D2.felt('f2', F[1], 2, 6), D2.juks('j1', J[0])], dep:5, land:{mode:'near', port:null, when:'trip'}});
          const err = await D2.make(o); if (err) return {err}; o.on = true;
          const L1 = await D2.run(60 * 4, 'open', 'S11a');   // 07:00: jigging with the line in the sea
          R.before = {status:S.boat.status, sets:mySets().length, i:o.run.i};
          // your own route: a kilometre north, then stop there
          const p = {x:S.boat.pos.x, y:S.boat.pos.y - 1}; S.plan = {wps:[{x:p.x, y:p.y, port:null, fish:0}], idx:0, speed:6, returning:false}; S.boat.status = 'sailing'; S.boat.fishUntil = null;
          const L2 = await D2.run(60, 'open', 'S11b'); R.held = !!o.held; R.took = {status:S.boat.status, plan:!!S.plan, held:!!o.held};
          if (S.plan){ S.plan = null; S.boat.status = 'idle'; }
          plan2Resume(o); const L3 = await D2.run(60 * 14, 'open', 'S11c');
          R.after = {days:L3.days.map(d => d.text.slice(0, 8)), ev:L3.ev.slice(0, 20), gearLog:L3.gearLog, log:L3.log.filter(e => /Trekker|Trakk|Fortøyd|tatt over|Gikk ut/.test(e[1])), on:o.on, stop:o.stop, fin:L3.fin};
          R.sets = mySets().length; return R; })()""")
        if L.get('err'): print('FEIL S11 plan2Make:', L['err'])
        else:
            print('  S11:', json.dumps(L, ensure_ascii=False)[:2000])
            a = L['after']; hauls = [g for g in a['gearLog'] if g['haul']]
            print(ok(L['before']['status'] == 'fishing' and L['before']['sets'] == 2 and L['held'] and L['took']['held']), 'S11 the plan waits while you have the boat; the line stands in the sea', [L['before'], L['took']])
            trakk = [e for e in a['log'] if 'Trakk line' in e[1]]
            print(ok(a['days'] and any('Trekker felt 1' in x for x in a['days'][0]) and len(trakk) == 2 and all('sto 6 t' in e[1] or 'sto 7 t' in e[1] for e in trakk) and L['sets'] == 0 and a['on'] and not a['stop'] and a['fin']['port'] == 'finnsnes'), 'S11 given back, the day goes on from where she is: the line is hauled when due, landed, and home', [a['days'][0][:5] if a['days'] else None, trakk, a['fin']['port']])
        # S20 (moved from drifttest scenario 2, Ø12 C 08.11.2026): you ashore, the engine asks for a skipper and a mate and stops without
        # them; a boat with room for one hand waits in port while you are ashore, and goes out with you aboard (the wait is an hour at a
        # time, plan2Wait H + 1, so two hours are played after you come aboard)
        print('== S20: uten deg om bord: skipper og styrmann, og båten med plass til én')
        r = await pg.evaluate("""(async () => { D2.reset(20); const R = {}, home = D2.boat('sjark', 2, false); await mapNeed(portById(home).p, 14);
          const J = D2.spots(1, 2.5, 4), H = Math.floor(driftHod(S.t / 60));
          for (const c of S.crew){ delete c.sk; delete c.mate; }
          const o = S.ops = plan2New({home, rig:'juksa', jig:true, places:[D2.juks('j1', J[0])], dep:H, land:{mode:'near', port:null, when:'trip'}});
          R.check = plan2Check(o).errors.map(String); setSkipper(S.crew[0].id); setMate(S.crew[1].id); const err = await D2.make(o); if (err) return {err};
          for (const c of S.crew){ delete c.sk; delete c.mate; }
          // (one hand left, nobody to appoint: the plan stops and asks for more; with the two of them it appoints them itself, D4-1b no. 6)
          const C2 = S.crew; S.crew = [C2[0]]; o.on = true; await D2.run(5, 'closed', 'S20a'); R.stop = o.stop && o.stop.k; R.on = o.on;
          S.crew = C2; for (const c of S.crew){ delete c.sk; delete c.mate; } o.stop = null; o.on = true; o.hold = 0; await D2.run(5, 'closed', 'S20a2'); { const sk = crewSkipper(), mt = crewMate(); R.two = {on:o.on, stop:o.stop && o.stop.k, sk:!!sk, mate:!!mt && mt !== sk, said:(o.log || []).some(e => e.kind === 'roles')}; }
          const h2 = D2.boat('skiff', 1, false), o2 = S.ops = plan2New({home:h2, rig:'juksa', jig:true, places:[D2.juks('j1', J[0])], dep:H, land:{mode:'near', port:null, when:'trip'}});
          S.me = S.cur; const err2 = await D2.make(o2); if (err2) return {err:err2}; S.me = 'nobody'; o2.on = true;
          await D2.run(30, 'closed', 'S20b'); R.one = o2.run && o2.run.wait && o2.run.wait.k; R.oneOn = o2.on; R.left = S.boat.status;
          S.me = S.cur; await D2.run(120, 'closed', 'S20c'); R.withMe = S.boat.status !== 'port' || !!S.plan; R.withMeSt = S.boat.status; return R; })()""")
        if r.get('err'): print('FEIL S20 plan2Make:', r['err'])
        else:
            print(ok(any('skipper' in e for e in r['check']) and r['stop'] == 'roles' and not r['on']), 'S20 without you aboard a skipper and a mate must be appointed: the check says so, and the engine stops when there is nobody to appoint', [r['check'], r['stop'], r['on']])
            print(ok(r['two'] == {'on': True, 'stop': None, 'sk': True, 'mate': True, 'said': True}), 'S20 two aboard and neither appointed: the plan appoints them, says so and goes on', r['two'])
            print(ok(r['one'] == 'one' and r['oneOn'] and r['left'] == 'port' and r['withMe']), 'S20 a boat with room for one hand waits in port while you are ashore, and goes out with you aboard', r)
        # ---- Jonas' round of 27.10.2026: the line's kind per field and the units owned (points 2 and 4), the order of the places (5), the
        # string's heading from the chart (3), and round the clock with you as the skipper and three crew (the question)
        print('== S15: to linetyper, stampene fordelt på feltene, og dagen i den rekkefølgen plassene står')
        L = await pg.evaluate("""(async () => { const R = {};
          D2.reset(51); const home = D2.boat('sjark', 2, true); D2.gear('line', 4); const pg = S.pgear; pg.lines.bank.n = 10; pg.lines.bank.baited = 10; pg.lines.bank.bt = {makrell:10}; pg.bait = {makrell:80};
          await mapNeed(portById(home).p, 14); const F = D2.spots(2, 4, 12), J = D2.spots(1, 2.5, 4);
          const o = S.ops = plan2New({home, rig:'line', jig:true, places:[D2.felt('f1', F[0], 4, 6, 'hyse'), D2.felt('f2', F[1], 4, 6, 'bank'), D2.juks('j1', J[0])], dep:5, land:{mode:'near', port:null, when:'trip'}}); o.M = D2.plant(o);
          R.units = {hyse:p2Units('line', 'hyse'), bank:p2Units('line', 'bank'), leftF1:p2Left(o, o.places[0]), leftF2:p2Left(o, o.places[1]), kind:p2LineKind(o)};
          const d = D2.dry(o, D2.T0 / 60 + 2); R.dryText = d.text; R.sets = d.day.steps.filter(s => s.k === 'sett').map(s => [s.pid, s.lk, s.n]);
          // a third field of hyseline gets nothing: the four tubs are on field 1 (the page refuses it, the day skips it)
          o.places.splice(2, 0, D2.felt('f3', F[1], 2, 6, 'hyse')); const d2 = D2.dry(o, D2.T0 / 60 + 2); R.skipped3 = d2.day.skipped.map(x => x.id); o.places.splice(2, 1);
          const err = await D2.make(o); if (err) return {err}; o.on = true; let seaMax = {};
          const Lr = await D2.run(1440, 'open', 'S15', () => { for (const s of mySets()) seaMax[s.fid] = [s.lk, s.n]; }); R.sea = seaMax; R.ev = Lr.ev.length; R.fin = Lr.fin; R.log = Lr.msgs.filter(e => /Kunne ikke|plass/i.test(e[1])).slice(0, 4); return R; })()""")
        if L.get('err'): print('FEIL S15 plan2Make:', L['err'])
        else:
            print('  enheter:', L['units']); print('  sett:', L['sets']); print('  i sjøen:', L['sea'], L['log'])
            print(ok(L['units']['hyse'] == 4 and L['units']['bank'] == 10 and L['units']['leftF1'] == 4 and L['units']['leftF2'] == 10 and L['units']['kind'] == 'bank'), 'S15 the tubs are counted per line kind, and a new field would get the kind with most left', L['units'])
            print(ok(L['sets'] == [['f1', 'hyse', 4], ['f2', 'bank', 4]]), 'S15 the day sets each field with its own kind and tubs', L['sets'])
            print(ok('f3' in L['skipped3']), 'S15 a third hyseline field has no tubs left and is skipped in the day', L['skipped3'])
            print(ok(L['sea'].get('f1') == ['hyse', 4] and L['sea'].get('f2') == ['bank', 4]), 'S15 the engine sets the haddock line at field 1 and the bank line at field 2', L['sea'])
        print('== S16: juksplassen først i lista: juksa mesteparten av dagen, lina settes før hjemturen og trekkes neste morgen')
        L = await pg.evaluate("""(async () => { const R = {};
          D2.reset(52); const home = D2.boat('sjark', 2, true); D2.gear('line', 4); await mapNeed(portById(home).p, 14); const F = D2.spots(1, 4, 10), J = D2.spots(1, 2.5, 4);
          const o = S.ops = plan2New({home, rig:'line', jig:true, places:[D2.juks('j1', J[0]), D2.felt('f1', F[0], 4, 10, 'hyse')], dep:6, land:{mode:'near', port:null, when:'trip'}}); o.M = D2.plant(o);
          const d = D2.dry(o, D2.T0 / 60 + 3); R.dryText = d.text; const ks = d.day.steps.map(s => s.k); R.order = ks; const jk = d.day.steps.find(s => s.k === 'juks'), st = d.day.steps.find(s => s.k === 'sett'); R.jigH = jk ? Math.round(jk.h * 10) / 10 : null; R.setAfterJig = !!(jk && st && st.t > jk.t); R.dayH = Math.round((d.day.home - d.day.t0) * 10) / 10;
          const err = await D2.make(o); if (err) return {err}; o.on = true;
          // (the line is not lost in the weather here: gearHour's own chance took it at 11:00 on day 2, 54 minutes before she came to haul it, 31.12.2026)
          const ga = gearAdrift; let Lr; gearAdrift = () => {}; try { Lr = await D2.run(2 * 1440, 'open', 'S16'); } finally { gearAdrift = ga; } R.gear = Lr.gearLog.map(g => [g.set, g.haul, g.soak]); R.fin = Lr.fin; R.days = Lr.days.map(x => x.text); return R; })()""")
        if L.get('err'): print('FEIL S16 plan2Make:', L['err'])
        else:
            print('  dagen:', L['dryText']); print('  redskap:', L['gear'])
            print(ok(L['setAfterJig'] and L['jigH'] and L['jigH'] >= 3 and L['order'].index('juks') < L['order'].index('sett') and L['dayH'] <= 14.5), 'S16 the jig comes first with most of the day, the line is set after it, within the day', [L['jigH'], L['dayH'], L['order']])
            g = L['gear']; setH = int(g[0][0].split(' ')[1].split(':')[0]) + int(g[0][0].split(':')[1]) / 60 if g else None
            print(ok(len(g) >= 1 and g[0][1] is not None and g[0][2] is not None and g[0][2] >= 9.5 and setH is not None and setH >= 6 + 4 and g[0][1].startswith('D2')), 'S16 the engine sets the line after four hours or more of jigging and hauls it next day after the soak', g)
        print('== S17: lenkeretningen fra kartet: lina settes i den retningen')
        L = await pg.evaluate("""(async () => { const R = {};
          D2.reset(53); const home = D2.boat('sjark', 2, true); D2.gear('line', 4); await mapNeed(portById(home).p, 14); const F = D2.spots(1, 4, 10);
          const km = 4 * LINE_KINDS.hyse.hooks * GEAR.line.kmHook; let hdg = null; for (let a = 0; a < 16 && hdg == null; a++){ const h = a * Math.PI / 8; try { if (setGeomExact(F[0], h, km)) hdg = h; } catch (e){} } if (hdg == null) return {err:'ingen retning passer'};
          const o = S.ops = plan2New({home, rig:'line', jig:false, places:[D2.felt('f1', F[0], 4, 8, 'hyse', hdg)], dep:6, land:{mode:'near', port:null, when:'trip'}}); o.M = D2.plant(o);
          const err = await D2.make(o); if (err) return {err}; o.on = true; let got = null;
          await D2.run(600, 'open', 'S17', () => { const s = mySets()[0]; if (s && !got) got = {a:s.a, b:s.b}; }); if (!got) return {err:'ingen setting på 10 t', hdg};
          const dh = Math.atan2(got.b.x - got.a.x, -(got.b.y - got.a.y)); R.hdg = hdg; R.got = ((dh % (2 * Math.PI)) + 2 * Math.PI) % (2 * Math.PI); R.km = Math.round(dist(got.a, got.b) * 100) / 100; R.want = Math.round(km * 100) / 100; return R; })()""")
        if L.get('err'): print('FEIL S17:', L['err'])
        else:
            dd = abs(L['got'] - L['hdg']); dd = min(dd, 2 * 3.14159 - dd)
            print(ok(dd < 0.05 and abs(L['km'] - L['want']) < 0.2), 'S17 the string goes out exactly on the heading from the card, at its length', L)
        print('== S18: døgndrift med deg som skipper og tre i mannskapet: du går dagvakt og sover i køya om natta')
        L = await pg.evaluate("""(async () => { const R = {};
          D2.reset(54); const home = D2.boat('kyst15', 3, true); D2.gear('line', 10); S.pgear.bait = {makrell:200}; await mapNeed(portById(home).p, 16); const F = D2.spots(2, 4, 12), J = D2.spots(1, 2.5, 4);
          const o = S.ops = plan2New({home, rig:'line', jig:true, places:[D2.felt('f1', F[0], 5, 8, 'hyse'), D2.felt('f2', F[1], 5, 8, 'hyse'), D2.juks('j1', J[0])], rhythm:'watch', dep:6, land:{mode:'near', port:null, when:'full'}}); o.M = D2.plant(o);
          const C = plan2Check(o); R.check = {ok:C.ok, errors:C.errors}; if (!C.ok) return R;
          const err = await D2.make(o); if (err) return {err}; o.on = true;
          const W = []; let enMin = 100, bunkAt = [], upAt = [];
          const Lr = await D2.run(2 * 1440, 'open', 'S18', i => { if (i % 60 === 0){ const h = driftHod(S.t / 60); W.push([Math.round(h), S.boat.status, resting() ? 'koye' : '-', Math.round(S.energy), plan2Watch(S.t / 60).w, S.crew.filter(c => c.sleepW).length]); } enMin = Math.min(enMin, S.energy); if (resting() && S.rest && S.rest.w === 'koye') bunkAt.push(Math.round(driftHod(S.t / 60))); });
          R.W = W; R.enMin = Math.round(enMin); R.bunkHours = [...new Set(bunkAt)].sort((a, b) => a - b); R.fin = Lr.fin; R.trips = o.stats.sum.trips; R.on = o.on; R.stop = o.stop; R.wait = o.run && o.run.wait && o.run.wait.no; R.ev = Lr.ev.slice(0, 14); return R; })()""")
        if L.get('err'): print('FEIL S18:', L['err'])
        elif not L['check']['ok']: print('FEIL S18 the check refuses round the clock with you and three crew:', L['check'])
        else:
            print('  timer:', L['W'][:30]); print('  køya:', L['bunkHours'], 'energi min', L['enMin'], 'turer', L['trips'], 'på', L['on'], 'venter', L['wait'])
            night = [h for h in L['bunkHours'] if h >= 19 or h < 5]; day = [h for h in L['bunkHours'] if 7 <= h < 17]
            print(ok(L['on'] and not L['stop'] and L['enMin'] >= 15 and len(night) >= 6 and len(day) == 0), 'S18 with you and three crew the plan runs round the clock: you sleep in the bunk at night, are up by day, and never run out of energy', [L['enMin'], L['bunkHours'], L['on'], L['stop'], L['wait']])
        # S19 (U11, Jonas 05.11.2026: «Ja, så lenge mannskapet og brukeren får den søvnen de trenger»): dagdrift with you aboard an open
        # boat (no bunks), home at a rorbu or Father's naust, played closed as catchUp plays it: you go in to rest by yourself when she is
        # home, the rorbu is paid, and the next day goes out rested; without the money for the rorbu you get the night on credit
        print('== S19: din egen hvile på rorbua og i naustet når planen er hjemme (U11)')
        L = await pg.evaluate("""(async () => { const R = {};
          const H0p = portById(S.home || HOME0).p, rb = RORBUER.slice().sort((a, c) => dist(a.p, H0p) - dist(c.p, H0p));
          const one = async (tag, port, cash, naust) => { D2.reset(61); const home = D2.boat('snekke', 1, true, port); S.energy = 60; if (cash != null) S.cash = cash - kkLimit(); if (naust) S.home = naust;
            if (portById(home).rorbu) rorbuSite(portById(home)); await mapNeed(portById(home).p, 14); const J = D2.spots(2, 2.5, 6, portById(home).p); if (J.length < 2) return {err:'ingen juksplasser ved ' + home};
            const o = S.ops = plan2New({home, rig:'juksa', jig:true, places:[D2.juks('j1', J[0]), D2.juks('j2', J[1])], dep:5, land:{mode:'near', port:null, when:'trip'}}); o.M = D2.plant(o);
            const err = await D2.make(o); if (err) return {err, home}; o.on = true; const cash0 = S.cash; let enMin = 100, rest = 0, eW = 0, low = S.cash;
            const Lr = await D2.run((cash != null ? 1 : 3) * 1440, cash != null ? 'away' : 'closed', tag, i => { low = Math.min(low, S.cash); enMin = Math.min(enMin, S.energy); if (resting()) rest++; if (o.run && o.run.wait && o.run.wait.k === 'energy') eW++; });
            return {home, days:o.stats.days.map(d => [d.d, d.out || 0, Math.round(d.cost)]), trips:o.stats.sum.trips, enMin:Math.round(enMin), restH:Math.round(rest / 6) / 10, energyWaitH:Math.round(eW / 6) / 10, paid:Lr.log.filter(e => /rorbua/.test(e[1])).map(e => e[0] + ' ' + e[1].slice(0, 110)), debt:Math.round(low), cash:Math.round(S.cash - cash0), on:o.on, stop:o.stop, port:S.boat.port, en:Math.round(S.energy), wait:o.run && o.run.wait && o.run.wait.no, ev:Lr.ev.filter(e => /\\?energy|\\?rest|\\?dep/.test(e[1])).slice(0, 10)}; };
          for (const r of rb.slice(0, 6)){ const x = await one('S19rb', r.id); if (!x.err){ R.rb = x; break; } R.rbErr = x.err; }
          R.naust = await one('S19naust', S.home || HOME0);
          if (R.rb){ const h0 = S.home || HOME0, far = PORTS.slice().sort((a, c) => dist(c.p, portById(R.rb.home).p) - dist(a.p, portById(R.rb.home).p))[0].id;
            R.poor = await one('S19poor', R.rb.home, 10, far); S.home = h0; R.near = await one('S19near', R.rb.home, 10); R.near.naust = h0; }
          return R; })()""")
        if not L.get('rb'): print('FEIL S19 ingen rorbu ved hjemmet ga en plan:', L.get('rbErr'))
        else:
            for k in ('rb', 'naust', 'poor', 'near'):
                x = L.get(k) or {}; print('  ' + k + ':', {q: x.get(q) for q in ('home', 'days', 'trips', 'enMin', 'restH', 'energyWaitH', 'cash', 'wait', 'err')}); print('    ', x.get('paid'), x.get('ev'))
            rb, na, po, ne = L['rb'], L['naust'], L.get('poor') or {}, L.get('near') or {}
            print(ok(rb['on'] and not rb['stop'] and len([d for d in rb['days'] if d[1] >= 1]) >= 3 and rb['restH'] >= 6 and rb['energyWaitH'] < 1 and rb['enMin'] >= 14), 'S19 home at a rorbu, you aboard an open boat: you go in to rest by yourself each night and the plan goes out every day, played closed', [rb['days'], rb['restH'], rb['energyWaitH'], rb['enMin']])
            nights = [e for e in rb['paid'] if 'tok inn' in e]
            print(ok(len(nights) >= 3 and all(d[2] >= 150 for d in rb['days'])), 'S19 the rorbu is paid a night at a time (150 kr) and counted in the plan\'s costs for the day', [len(nights), [d[2] for d in rb['days']]])
            print(ok(not na.get('err') and na['on'] and len([d for d in na['days'] if d[1] >= 1]) >= 3 and na['restH'] >= 6 and na['energyWaitH'] < 1 and na['enMin'] >= 14), 'S19 home at Father\'s naust: the same, without paying', [na.get('err'), na.get('days'), na.get('restH'), na.get('energyWaitH')])
            # (Jonas 26.12.2026 and 31.12.2026: the night on credit. Until then she lay at the rorbu and the plan waited for the money with the naust
            # far off, and went to the naust with it near by; now you sleep where she lies, one night is owed, and she is out the same day)
            for q, x in (('far off', po), ('near by', ne)):
                tab = [e for e in x.get('paid') or [] if 'på kreditt' in e]
                print(ok(x.get('on') and not x.get('err') and not x.get('stop') and len(tab) == 1 and x.get('debt', 0) < 0 and (x.get('trips') or 0) >= 1), 'S19 without the money for the rorbu, your naust ' + q + ': one night on credit, and she fishes the same day', [x.get('trips'), x.get('en'), x.get('debt'), x.get('cash'), x.get('paid'), x.get('wait')])
        # ---- part 4: the game closed. The same plan with the same seed: open all the way; open, 30 h closed (playMinutes, as catchUp), open;
        # nine days closed with the wall clock on; and «Mens du var borte»
        print('== S9: lukket spill')
        # (a page of its own, 31.12.2026: the scenarios before it leave another world behind, S19 now fishes where it lay still, and in that
        # world the weather, kept by the 5 km square from wherever the first to ask stood (wxPlace, 03-simulation.js), was 0.02 m/s apart
        # open and closed and grew to 0.17-0.55 % of the catch. Alone it was alike to the kilo in 6 of 6, three at a time; the source is
        # written down for step 267, docs/planer/fangst-lik.md F4)
        pg9 = await (await b.new_context(viewport={'width': 1100, 'height': 800})).new_page(); pg9.on('pageerror', lambda e: errs.append(str(e))); await boot(pg9)
        await pg9.evaluate("window.D2_V4 = true"); await pg9.evaluate(D2); await pg9.evaluate(NOLIFE)
        L = await pg9.evaluate("""(async () => { const R = {};
          const setup = async () => { D2.reset(39); const home = D2.boat('sjark', 2, true); D2.gear('line', 4); S.pgear.bait = {makrell:60}; S.boat.svcAt = S.boat.engH || 0;   /* (19.12.2026, PR #871: every run starts with the engine just serviced. The engine hours ran on from run to run, and the run that crossed the service interval, svcOverdue, got «Motorstopp. Motoren trenger service» on the way home where the run it is held against did not: 335 h against 250 at the end) */ await mapNeed(portById(home).p, 14); return home; };
          const home = await setup(); const F = D2.spots(2, 4, 12), J = D2.spots(1, 2.5, 4);
          const mk = () => plan2New({home, rig:'line', jig:true, places:[D2.felt('f1', F[0], 2, 6), D2.felt('f2', F[1], 2, 6), D2.juks('j1', J[0])], dep:5, land:{mode:'near', port:null, when:'trip'}});
          const o0 = S.ops = mk(); const err = await D2.make(o0); if (err) return {err}; const made = JSON.stringify(o0);
          // (every run starts from the very same save, 25.12.2026: what reset does not clear, the fouled bottom, the routes sailed, the trips,
          // over a thousand fields, went on from run to run, and the run held against the open one began in another world: 2.0-2.8 % apart, red in
          // 4 of 5. Written and read as the game's own saves are, the boat in the fleet's list first. Two open runs first: what the core remembers outside the save has settled after them)
          let SNAP = null;
          const fresh = async () => { await setup(); if (!SNAP){ storeVessel(curVessel()); SNAP = JSON.stringify(S); } S = JSON.parse(SNAP); ensureFleet(); applyVessel(); DRBUSY.clear(); DRBUSY_T.clear(); SAIL_RP.wait = 0; const o = S.ops = JSON.parse(made); o.on = true; return o; };
          // the map's tiles round the whole plan in first, and one open run as a warm-up: the density reads the sim tiles as they come in, and a
          // tile that comes in between two frames of an open run gives another catch than one that was in from the start
          for (const q of [portById(home).p, portById(o0.M).p].concat(F, J)) await mapNeed(q, 12);
          for (let i = 0; i < 2; i++){ await fresh(); await D2.run(3 * 1440, 'open', 'S9warm'); }
          // open all the way
          await fresh(); const A = await D2.run(3 * 1440, 'open', 'S9open');
          // open, then 30 hours in one go, then open
          const o2 = await fresh(); const B1 = await D2.run(1440, 'open', 'S9b1'); const t0 = performance.now(); const B2 = await D2.run(1800, 'closed', 'S9b2', null, true); const ms30 = performance.now() - t0; const B3 = await D2.run(3 * 1440 - 1440 - 1800, 'open', 'S9b3', null, true);
          const cat = (...Ls) => Ls.reduce((a, L) => a.concat(L.ev.filter((e, i) => !(i === 0 && a.length && a[a.length - 1][1] === e[1]))), []);
          const B = {ev:cat(B1, B2, B3), stats:JSON.parse(JSON.stringify(o2.stats)), gearLog:B3.gearLog, fin:B3.fin, log:B1.log.concat(B2.log, B3.log)};
          B.gearLogAll = (S.gearLog || []).filter(e => e.tSet >= D2.T0).map(e => [D2.when(e.tSet), e.tHaul ? D2.when(e.tHaul) : null, e.kg]);
          const gl = (S.gearLog || []); 
          // the open run's gear log, for the comparison (kept from run A)
          R.A = {ev:A.ev, stats:A.stats, gearLog:A.gearLog, fin:A.fin, days:A.days.length}; R.B = {ev:B.ev, stats:B.stats, gearLogAll:B.gearLogAll, fin:B.fin, ms30:Math.round(ms30)};
          R.A.gearLogAll = A.gearLog.map(g => [g.set, g.haul, g.kg]);
          // nine days closed, the wall clock on
          const o3 = await fresh(); const t1 = performance.now(); const C = await D2.run(9 * 1440, 'closed', 'S9c'); R.C = {wall_s:Math.round((performance.now() - t1) / 100) / 10, trips:o3.stats.sum.trips, kg:o3.stats.sum.kg, days:C.days.length, on:o3.on, stop:o3.stop, wait:o3.run && o3.run.wait && o3.run.wait.k, fin:C.fin, sets:mySets().length, lr:0};
          // «Mens du var borte»: two days away, played as catchUp plays them, with the away screen before and after
          const o4 = await fresh(); D2.seed(39); awayStart(2 * 1440, 2 * 1440 / GAME_RATE * 60000); playMinutes(2 * 1440); awayEnd(); await new Promise(r => setTimeout(r, 1600));
          const md = document.getElementById('modal'); R.away = {shown:!!md && !md.hidden, text:(md ? md.innerText : '').replace(/\\s+/g, ' ').slice(0, 400), trips:o4.stats.sum.trips, kg:o4.stats.sum.kg}; if (typeof closeModal === 'function') closeModal(); else if (md) md.hidden = true;
          return R; })()""")
        if L.get('err'): print('FEIL S9 plan2Make:', L['err'])
        else:
            A, B, C = L['A'], L['B'], L['C']
            print('  åpent: dager', A['days'], 'stats', [(d['d'], d['kg'], d['kr']) for d in A['stats']['days']], 'fin', A['fin']); print('  lukket 30 t:', [(d['d'], d['kg'], d['kr']) for d in B['stats']['days']], 'fin', B['fin'], 'ms', B['ms30'])
            print('  redskap åpent:', A['gearLogAll']); print('  redskap lukket:', B['gearLogAll'])
            tm = lambda w: int(w[1:].split(' ')[0]) * 1440 + int(w.split(' ')[1].split(':')[0]) * 60 + int(w.split(':')[1])
            same_ev = [e[1] for e in A['ev']] == [e[1] for e in B['ev']] and all(abs(tm(a[0]) - tm(b[0])) <= 5 for a, b in zip(A['ev'], B['ev']))
            if not same_ev:
                import itertools
                for i, (ea, eb) in enumerate(itertools.zip_longest(A['ev'], B['ev'])):
                    if ea is None or eb is None or ea[1] != eb[1] or abs(tm(ea[0]) - tm(eb[0])) > 5: print('  første avvik ved', i, ea, eb); break
            kgA = sum(d['kg'] for d in A['stats']['days']); kgB = sum(d['kg'] for d in B['stats']['days']); krA = sum(d['kr'] for d in A['stats']['days']); krB = sum(d['kr'] for d in B['stats']['days'])
            print(ok(len(A['stats']['days']) == 3 and len(B['stats']['days']) == 3 and abs(kgA - kgB) <= 0.001 * max(1, kgA) and abs(krA - krB) <= 0.001 * max(1, krA)), 'S9 30 h closed in the middle gives the same landings as open (kg and kr within 0.1 %: the same save and the same numbers, so they are alike to the kilo; 0.5 % before 31.12.2026)', [(kgA, krA), (kgB, krB)])
            # the kg a set gives differs a little between the runs (the density reads the sim tiles as they come in between the frames of an open run), so the minutes are compared, not the kg
            gA = [g[:2] for g in A['gearLogAll']]; gB = [g[:2] for g in B['gearLogAll']]
            # (the gear within five minutes too, as the steps: two open runs from the same state set a minute apart now and then, before
            # anything is closed, D1 05:32 and 05:33 on 12.11.2026 on the working branch's build as well; the open run's frames are not seeded)
            near = lambda x, y: (x is None) == (y is None) and (x is None or abs(tm(x) - tm(y)) <= 5)
            same_g = len(gA) == len(gB) and all(near(a[0], c[0]) and near(a[1], c[1]) for a, c in zip(gA, gB))
            print(ok(same_ev and same_g and A['fin']['port'] == B['fin']['port'] and A['fin']['en'] == B['fin']['en'] and A['fin']['sets'] == B['fin']['sets']), 'S9 the same steps in the same order within five minutes, the same gear set and hauled within five minutes, the same place and rest at the end', ['likt' if same_ev else 'ulikt', same_g, A['fin'], B['fin']])
            print('  ni døgn lukket:', C)
            print(ok(C['wall_s'] < 20 and C['trips'] >= 8 and C['on'] and not C['stop'] and C['days'] >= 9), 'S9 nine days closed: played in under 20 s (8 s alone, more with other tests beside it), with a landing every day and the plan still on', [C['wall_s'], C['trips'], C['days']])
            print('  borte:', L['away'])
            print(ok(L['away']['shown'] and 'borte' in L['away']['text'] and L['away']['trips'] >= 2), 'S9 «Mens du var borte» shows what the plan landed', L['away'])
        for s in ['S10', 'S13']:
            if s not in BUILT: print('VENTER', s, 'bygges i en senere del (02-design.md kapittel 7)')
        # (last: with it before S9, S9's open-against-closed landings were 2.2 % apart once, over its 2 %; the kontroll's run with it before was
        # green, and nothing of S21 was found to leak into S9, so it was S9's known sensitivity to the load, run.py SOLO; it stays last anyway)
        # S21 (Mannskapsstyring S5, V5 A, docs/planer/mannskapsstyring.md): the orders hold on the plan, with you ashore and the game closed.
        # A havsjark with three and four reels, Kari (neither skipper nor mate) set to the gutting table; a day played minute by minute as
        # the fleet loop plays it ('closed': step() with the loop held; catchUp's waits for a way round, playMinutes, are not played here).
        # While fish waits on deck at sea, she stands at the table, or where a rule that comes before the order puts her (the helm, the
        # lines, the meal: «fast jobb, men …»); never on Auto somewhere else. The plan's view says the order.
        print('== S21: ordrene i driftsplanen')
        r = await pg.evaluate("""(async () => { D2.reset(21); const R = {}, home = D2.boat('sjark', 3, false); await mapNeed(portById(home).p, 14);
          S.equip.jukse = 4; applyVessel(); const J = D2.spots(1, 2.5, 4), H = Math.floor(driftHod(S.t / 60)), K = S.crew[2]; K.post = 'sloy';
          const o = S.ops = plan2New({home, rig:'juksa', jig:true, places:[D2.juks('j1', J[0])], dep:H, land:{mode:'near', port:null, when:'trip'}});
          const err = await D2.make(o); if (err) return {err}; o.on = true;
          let deck = 0, atSloy = 0, before = 0, other = {}, rest = 0, maxF = 0, sea = 0;
          const L = await D2.run(1440, 'closed', 'S21', () => { const A = workAssign(), p = A.find(q => q.c === K); maxF = Math.max(maxF, K.fatigue); if (S.boat.status !== 'port'){ sea++; if (K.bunk || K.sleepW) rest++; }
            if (p && S.boat.status !== 'port' && workCtx().sloy && workCtx().gutKg / gutPace() > 0.01 && !S.boat.gop){ deck++;   // (more than the table has work for, 13-work.js left.sloy: 35 g left ungutted for 16 minutes read as fish waiting, 31.12.2026)
               // (fish waiting for the knife: with only gutted fish for the ice, the table has no work, and she helps out, V3)
             if (p.st === 'sloy') atSloy++; else if (/^post(Ror|Fort|Hal|Cook)$/.test(p.why) || p.why === 'tired') before++; else other[p.st + ':' + p.why] = (other[p.st + ':' + p.why] || 0) + 1; } });
          // (the plan's view, of a v5 plan, Driftsplan 3; the engine here plays a v4): the line «Mannskapet» with the order, and «auto» without
          const view = () => { const o3 = Object.assign(plan2New({v:DRV3, home, rig:'juksa', jig:true, places:[D2.juks('j1', J[0])], dep:H, land:{mode:'near', port:null, when:'trip'}}), {ring:{x:J[0].x, y:J[0].y, r:3}}); S.ops = o3; const v = document.createElement('div'); v.innerHTML = PLAN2UI.page(); S.ops = o;
            const k = [...v.querySelectorAll('.ph-kv')].find(e => e.firstChild && e.firstChild.textContent === 'Mannskapet'); return k ? k.lastChild.textContent : null; };
          R.view = view(); delete K.post; R.viewAuto = view(); K.post = 'sloy';
          // the bunk with the order: worn out (92) at sea on the plan, she goes to the bunk within the hour (Auto, over 90), and the order stands
          // ('open', as the game open: the way home the plan takes then is found asynchronously, SAIL_RP, which the closed loop does not wait for)
          let set = null, inBunk = null;
          await D2.run(360, 'open', 'S21b', i => { if (set == null && S.boat.status === 'fishing'){ K.fatigue = 92; set = i; } if (set != null && inBunk == null && K.bunk) inBunk = i - set; });
          R.bunk = {set, after:inBunk, post:K.post};
          Object.assign(R, {deck, atSloy, before, other, rest, sea, maxF:Math.round(maxF), fat:Math.round(K.fatigue), kg:L.fin.hold, days:L.days.length, on:o.on, stop:o.stop && o.stop.k, post:K.post, out:L.ev.filter(e => /fishing/.test(e[1])).length}); return R; })()""")
        if r.get('err'): print('FEIL S21 plan2Make:', r['err'])
        else:
            print('S21', json.dumps(r, ensure_ascii=False))
            print(ok(r['on'] and r['out'] and r['deck'] >= 10 and r['atSloy'] + r['before'] == r['deck'] and r['atSloy'] >= 0.8 * r['deck'] and r['post'] == 'sloy'), 'S21 the orders on the plan: with you ashore and the game closed, Kari set to the table stands there while fish waits for the knife, or where the helm, the lines or the meal puts her first; never on Auto elsewhere', r)
            print(ok(r['view'] == 'Kari: sløying · de andre på auto' and r['viewAuto'] == 'auto'), 'S21 the plan says the order: «Mannskapet: Kari: sløying · de andre på auto», and «auto» without it', [r['view'], r['viewAuto']])
            print(ok(r['bunk']['set'] is not None and r['bunk']['after'] is not None and r['bunk']['after'] <= 61 and r['bunk']['post'] == 'sloy'), 'S21 worn out at sea on the plan, she goes to the bunk within the hour, and the set job stands', r['bunk'])
        print('sidefeil:', errs[:5])
        await b.close()
# (driftsplan2kyst.py uses the same harness, D2)
if __name__ == '__main__': asyncio.run(main())
