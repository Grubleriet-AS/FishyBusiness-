# Steg 266 FM1 (docs/planer/start/266.md, docs/planer/fangst-lik.md): does the same fishing give another catch by how fast the device is?
# The same plan with the same boat, place, gear, time and seed (driftsplan2test's S9: a sjark at Finnsnes, line 2 + 2 at 6 h and one
# jig place, three days, seed 39), played in different ways, and the catch in kg for each run. Every minute of a run leaves a line in
# a trace (the seeded draws so far, the hold, the boat's place and status, the map packs in), and two runs are compared minute by
# minute: the first minute they part, and what differed there. An investigation, not a check of the game: it prints the numbers
# and «LIKT» or «ULIKT» per way against the first, and changes nothing in the game.
#
# The ways (python3 tests/fangstlik.py [way ...] [--n N]; all by default, N = 5):
#   rask      the map packs round the whole plan in first, the minutes played in one go (no frames between them)
#   utennull  as rask, but S is not put back between the runs, only D2.reset and D2.boat as driftsplan2test S9 does (fresh(true)):
#             what the run before left (the fouling, the engine hours, 50 keys of S) is in the next
#   aapen     the same packs in first, the page's own frames let in every ten minutes (an open game)
#   kald      the packs as the start left them (round the home harbour only), open, no barrier (driftsplan2test S9 without its warm-up)
#   langsom   the sim and chart packs dropped and fetched again with a delay of FL_DELAY ms (default 1500) each, open, and the minutes
#             played only while simAreaReady() says the waters are in, as the game's tick plays them
#   strupet   as aapen, with the processor throttled FL_CPU times (default 6, CDP Emulation.setCPUThrottlingRate, as on a phone)
#   lukket    open one day, then 30 hours as catchUp plays them (playMinutes(n, true): the barrier and the time away), open the rest
#   lukketl   as lukket, with the sim and chart packs dropped just before the 30 hours and fetched with the delay: what playMinutes
#             leaves (CATCH_LEFT) is played as the tick plays it once the packs are in
#   lukketv   as lukket, with the plan's legs forgotten just before the 30 hours: the departure inside them must find its ways while
#             the time is caught up (drFetch; playMinutes holds the minutes for it, drWaiting, two minutes for each way at most; 20 s for all of them until D4-1b)
#   lukketvs  lukketv with the processor throttled FL_CPU times
#   lukketvt  lukketv with every search answering FL_SOK ms (default 25 000) after it is done: a phone where a long way takes longer
#             than the 20 s the catch-up held the minutes for it until D4-1b (drWaiting; now two minutes for each way, DRBUSY_MAX)
#   sanntid   (only when named) the game's own tick in real time, the manoeuvring model on, from just before the departure at 05:00 to
#             ten minutes of fishing, against the minute step over the same stretch: the minute she starts fishing and where
#   sanntids  sanntid with the processor throttled FL_CPU times
#   sanntidf  (only when named) the game's own clock from 04:55 to 05:23 (the departure, the way out and the start of the first set),
#             then the minute step to the end of the three days; against the minute step all the way: where the strings stand, the catch
#   sanntidfs sanntidf with the processor throttled FL_CPU times
# Each way runs in a page of its own (a fresh start), N times after each other in that page. FL_HOME=<harbour id> plays the same plan
# from another home harbour (the samples along the coast need the whole coast in the build, KYST_DIST). FL_STACK=<from>,<to> prints
# where every seeded draw in those minutes of each run came from.
import asyncio, json, os, sys
from playwright.async_api import async_playwright
from _env import boot
from driftsplan2test import D2

DELAY = int(os.environ.get('FL_DELAY', '1500'))
CPU = float(os.environ.get('FL_CPU', '6'))
SOK = int(os.environ.get('FL_SOK', '25000'))
DAYS = 3

FL = r"""window.FL = (() => {
  const NAT = Math.random; let made = null, home = null, F = null, J = null, cnt = 0, base = null;
  const T = {};
  // (FL_HOME: another home harbour for the same plan, for the samples along the coast; Finnsnes by default, as S9)
  const setup = () => { D2.reset(39); home = D2.boat('sjark', 2, true, window.FL_HOME || undefined); D2.gear('line', 4); S.pgear.bait = {makrell:60}; return home; };
  // the plan made once, with the packs round home in; every run starts from a copy of it
  async function prep(){
    setup(); await mapNeed(portById(home).p, 14);
    const c = portById(home).p; F = D2.spots(2, 4, 12, c); J = D2.spots(1, 2.5, 4, c);   // (round the home harbour: D2.spots reads S.home, which FL_HOME does not set)
    const o0 = S.ops = plan2New({home, rig:'line', jig:true, places:[D2.felt('f1', F[0], 2, 6), D2.felt('f2', F[1], 2, 6), D2.juks('j1', J[0])], dep:5, land:{mode:'near', port:null, when:'trip'}});
    const err = await D2.make(o0); if (err) return {err}; made = JSON.stringify(o0);
    return {home, M:o0.M, F, J, tile:MAPD.man.tile};
  }
  // every pack round the plan (home, the plant, the places), as driftsplan2test S9 loads them before its runs
  async function warm(){ const o = JSON.parse(made); for (const q of [portById(home).p, portById(o.M).p].concat(F, J)) await mapNeed(q, 12); }
  // the sim and chart packs forgotten (also in IndexedDB), so the next read must fetch them again
  async function drop(){ for (const pk of MAPD.packs) if ((pk.kind === 'sim' || pk.kind === 'chart') && pk.buf) await mapDrop(pk); }
  // the seeded draws counted: D2.reset seeds Math.random, this wraps it
  // D2.boat sets the boat's place and gear but leaves the rest of her as the run before left it: the fouling (foul), the engine hours,
  // the trip, the heading and speed (measured 16.12.2026: the fouling grew run by run, she sailed slower and fished another catch).
  // The rest of S as well (the stats, the market, the fleet's entries, 50 keys): so the whole of S is put back as it was after the first
  // setup, as a save is loaded, and the start of every run is compared with the first (sig)
  let boat0 = null, sig0 = null;
  const sig = () => { const o = {}; for (const k of Object.keys(S).sort()){ if (k === 'ops') continue; try { o[k] = JSON.stringify(S[k]); } catch (e){ o[k] = '?'; } } return o; };
  // (keep: S9 in driftsplan2test as it is, only setup between the runs; the way utennull)
  function fresh(keep){
    setup(); storeVessel(curVessel());
    if (!boat0) boat0 = JSON.stringify(S); else if (!keep){ const S0 = JSON.parse(boat0); for (const k of Object.keys(S)) if (!(k in S0)) delete S[k]; Object.assign(S, S0); bindVessel(curVessel()); }
    // (a way still being searched for from the run before is held per vessel outside S, DRBUSY: it made the next runs wait for a search
    // that was not theirs, lukketvt 16.12.2026; and the way round shallows likewise, SAIL_RP)
    DRBUSY.clear(); DRBUSY_T.clear(); SAIL_RP.wait = 0;
    // (FL_STACK = [from, to]: every draw in those minutes of a run leaves where it came from in FL.ST, to find what drew where two runs part)
    base = Math.random; cnt = 0; FL.ST = []; const SK = window.FL_STACK;
    Math.random = () => { cnt++; if (SK && FL.m >= SK[0] && FL.m <= SK[1]) FL.ST.push(FL.m + ' ' + (new Error().stack || '').split('\n').slice(2, 7).map(x => x.trim().replace(/\(.*index.html/, '(').replace(/^at /, '')).join(' < ')); return base(); };
    FL.m = 0; const o = S.ops = JSON.parse(made); o.on = true;
    const g = sig(); let d = null; if (!sig0) sig0 = g; else d = Object.keys(Object.assign({}, sig0, g)).filter(k => sig0[k] !== g[k]);
    return d;
  }
  const packsIn = () => MAPD.packs.filter(pk => (pk.kind === 'sim' || pk.kind === 'chart') && pk.buf).length + '/' + MAPD.packs.filter(pk => pk.kind === 'chart' && pk.coast).length;
  // (the plan's step and what it waits for, and the plant it lands at: where two runs part, these say which choice differed)
  const line = (b) => { const o = S.ops, r = o && o.run; return [cnt, Math.round(holdTotal() * 10), b.status, Math.round(b.pos.x * 1000), Math.round(b.pos.y * 1000), packsIn(), (r && r.i) + (r && r.wait ? ':' + r.wait.k : ''), o && o.M].join(' '); };
  // one stretch of minutes. open: the page's own frames every ten minutes (with the page's own Math.random, as D2.run). barrier: a
  // minute is played only while simAreaReady(), else the page waits (as the tick). catchup: the minutes through playMinutes(n, true)
  async function run(tag, mins, mode){
    const b = S.boat, tr = T[tag] || (T[tag] = []), w0 = performance.now(); let waits = 0, waitMs = 0;
    const let_in = async () => { const W = Math.random; Math.random = NAT; await new Promise(r => setTimeout(r, 0)); Math.random = W; };
    if (mode.catchup){
      // (playMinutes calls the global step: wrapped for the stretch, so every minute it plays leaves its line)
      const W = Math.random, step0 = step; let left = mins; CATCH_LEFT = 0;
      step = function (){ FL.m = tr.length; const r = step0.apply(this, arguments); tr.push(line(b) + ' c'); return r; };
      try {
        // (as catchUp and the tick: the first bit, then up to 3000 minutes or 250 ms of the main thread a turn, a turn every 200 ms)
        left -= playMinutes(left, true, 250);
        while (left > 0){ const t0 = performance.now(); Math.random = NAT; await new Promise(r => setTimeout(r, 200)); Math.random = W; waits++; waitMs += performance.now() - t0;
          const k = playMinutes(Math.min(left, 3000), true, 250); CATCH_LEFT = 0; left -= k; }
      } finally { step = step0; CATCH_LEFT = 0; }
    } else for (let i = 0; i < mins; i++){
      // (the wait with the page's own Math.random: the frames meanwhile must not draw the run's seeded numbers; a first version let them, 16.12.2026)
      if (mode.barrier) while (!simAreaReady()){ const t0 = performance.now(), W = Math.random; Math.random = NAT; await new Promise(r => setTimeout(r, 50)); Math.random = W; waits++; waitMs += performance.now() - t0; }
      DYN.on = false; FL.m = tr.length; step(); tr.push(line(b));
      if (mode.open && i % 10 === 9) await let_in();
    }
    return {wall_s:Math.round((performance.now() - w0) / 100) / 10, waits, waitMs:Math.round(waitMs)};
  }
  // the catch at the end: what was landed and what is in the hold, kg
  function catchKg(o){ return {landed:Math.round(o.stats.sum.kg), hold:Math.round(holdTotal()), trips:o.stats.sum.trips, days:o.stats.days.map(d => Math.round(d.kg)), draws:cnt}; }
  // the first minute two traces part, and the lines round it
  const game = l => { const w = l.split(' '); return w.slice(0, 5).concat(w.slice(6, 8)).join(' '); };   // (as game() in the Python below)
  function diff(a, b){ const A = T[a], B = T[b]; const n = Math.min(A.length, B.length); for (let i = 0; i < n; i++) if (game(A[i]) !== game(B[i])) return {i, at:D2.when(D2.T0 + i + 1), a:A.slice(Math.max(0, i - 2), i + 2), b:B.slice(Math.max(0, i - 2), i + 2)}; return A.length === B.length ? null : {i:n, len:[A.length, B.length]}; }
  // the game's own clock for one stretch (TAB.held off, the world's clock off, its tick and the manoeuvring model as in an open game,
  // DYN.on by dynTick): played closed (the minute step) to pre, then live until she has fished a few minutes or maxMin are gone; and
  // the same stretch closed all the way, for the minute she starts fishing and where. A live run cannot be seeded minute for minute
  // (the frames draw too), so it says when and where she arrives and what the hold has, not a trace
  async function live(tag, pre, maxMin){
    // (S.boat read anew each time: fresh puts a new boat object in S, and one held from before it lay still in the harbour, 16.12.2026)
    const at = () => ({min:S.t - D2.T0, x:Math.round(S.boat.pos.x * 1000), y:Math.round(S.boat.pos.y * 1000), hold:Math.round(holdTotal())});
    fresh(); let k0 = null; for (let i = 0; i < pre + maxMin; i++){ DYN.on = false; step(); if (!k0 && S.boat.status === 'fishing') k0 = at(); if (k0 && S.t - D2.T0 >= k0.min + 10) break; }
    const kin = {first:k0, end:at()};
    fresh(); await run(tag, pre, {});
    const wc = WCLOCK.on; WCLOCK.on = false; S.mult = 1; lastWall = Date.now(); acc = 0; TAB.held = false; const w0 = performance.now();
    let first = null, dynSeen = false, frames = 0;
    try { while (S.t - D2.T0 < pre + maxMin){ await new Promise(r => setTimeout(r, 200)); frames++; if (DYN.on) dynSeen = true;
        if (!first && S.boat.status === 'fishing') first = at(); if (first && S.t - D2.T0 >= first.min + 10) break; } }
    finally { TAB.held = true; WCLOCK.on = wc; }
    return {kin, live:{first, end:at(), dyn:dynSeen, wall_s:Math.round((performance.now() - w0) / 1000)}};
  }
  // the plan's legs forgotten (o.legs), so the next departure must find its ways (drFetch, leiaRoute) while the time is caught up; every
  // search timed (legMs), and the minutes the plan waited for a way (wait 'route') counted in the trace's column
  const legMs = [];
  // (slow: every search answers that many ms later than it is done, as on a phone where a long way takes that long; the way lukketvt)
  function legsOff(slow){ S.ops.legs = {}; FL.SLOW = slow || 0; if (!FL.LR0){ FL.LR0 = leiaRoute; leiaRoute = function (){ const t = performance.now(); return FL.LR0.apply(this, arguments).then(r => FL.SLOW ? new Promise(res => setTimeout(() => res(r), FL.SLOW)) : r).finally(() => legMs.push(Math.round(performance.now() - t))); }; } }
  // the open game for the start of the first trip, then closed: the minute step to pre, the game's own clock (the manoeuvring model) to
  // upto (past the start of the first set, whose direction is the boat's heading then, 10-gear.js startSet), and the minute step for the
  // rest of the days; the catch at the end and where each string stands
  // the string being set: its two ends (m), as startSet laid it out (10-gear.js: from the boat's heading when the plan gives none)
  const gopAt = () => { const g = S.boat.gop; return g && g.op === 'set' ? [Math.round(g.a.x * 1000), Math.round(g.a.y * 1000), Math.round(g.b.x * 1000), Math.round(g.b.y * 1000)] : null; };
  async function liveThen(tag, pre, upto, mins){
    fresh(); await run(tag, pre, {});
    const wc = WCLOCK.on; WCLOCK.on = false; S.mult = 1; lastWall = Date.now(); acc = 0; TAB.held = false; const w0 = performance.now();
    try { while (S.t - D2.T0 < upto) await new Promise(r => setTimeout(r, 200)); } finally { TAB.held = true; WCLOCK.on = wc; }
    const s1 = gopAt(), at = S.t - D2.T0, wall = Math.round((performance.now() - w0) / 1000);
    await run(tag, mins - at, {});
    return {at, wall, sets:s1, kg:catchKg(S.ops)};
  }
  // the searches still out from the run before, waited for before the next run starts: a job that answers in the next run would, in
  // drFetch's finally (core/06d-plan-felles.js), take the new run's own search off DRBUSY and DRBUSY_T, and the catch-up would go on
  // without waiting for it (Codex on PR #768, 16.12.2026)
  async function settle(){ for (let i = 0; i < 20 && DRBUSY.size; i++) await Promise.allSettled([...DRBUSY.values()]); return DRBUSY.size; }
  return {prep, warm, drop, fresh, run, catchKg, diff, T, packsIn, live, legsOff, legMs, liveThen, gopAt, settle};
})();"""

WAYS = ['rask', 'utennull', 'aapen', 'kald', 'langsom', 'strupet', 'lukket', 'lukketl', 'lukketv', 'lukketvs', 'lukketvt']
LIVE = ['sanntid', 'sanntids', 'sanntidf', 'sanntidfs']   # (not by default: real time, about five minutes a run)

async def way(p, name, n, delay):
    b = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
    ctx = await b.new_context(viewport={'width': 1100, 'height': 800}); pg = await ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
    slow = {'on': False}
    async def route(r):
        if slow['on']: await asyncio.sleep(delay / 1000)
        await r.continue_()
    await pg.route('**/map/sim-*', route); await pg.route('**/map/chart-*', route)
    await boot(pg)
    await pg.evaluate("window.D2_V4 = true; window.FL_HOME = %s; window.FL_STACK = %s" % (json.dumps(os.environ.get('FL_HOME') or None), json.dumps([int(x) for x in os.environ['FL_STACK'].split(',')] if os.environ.get('FL_STACK') else None))); await pg.evaluate(D2); await pg.evaluate(FL)
    await pg.evaluate("lifeDay = () => {}; lifeInjury = () => {};")   # as driftsplan2test: no fever or wedding by chance
    pr = await pg.evaluate("FL.prep()")
    if pr.get('err'): print('FEIL plan2Make:', pr['err']); await b.close(); return None
    if name != 'kald': await pg.evaluate("FL.warm()")
    cdp = None
    if name in ('strupet', 'sanntids', 'sanntidfs', 'lukketvs'): cdp = await ctx.new_cdp_session(pg); await cdp.send('Emulation.setCPUThrottlingRate', {'rate': CPU})
    M = DAYS * 1440
    # one run first that is not counted: the first run in a page gives another catch than the runs after it (1 524 kg against 1 535,
    # measured 16.12.2026: what the game builds the first time, outside S; its first minute also makes the crew exchange's people,
    # borsTick -> genCrew, 58 seeded draws), so every way compares runs that come after one
    await pg.evaluate("(async () => { FL.fresh(); await FL.run('oppvarming', %d, {}); })()" % M)
    if name in ('sanntidf', 'sanntidfs'):
        # the same with the minute step all the way first (the closed game), for the strings' places and the catch to compare
        r0 = await pg.evaluate("(async () => { FL.fresh(); await FL.run('%s_k', 143, {}); const s = FL.gopAt(); await FL.run('%s_k', %d - 143, {}); return {sets:s, kg:FL.catchKg(S.ops)}; })()" % (name, name, DAYS * 1440))
        print('  minuttsteg hele veien: lina som settes ved minutt 143 (ender, m) %s, fangst %d kg, per dag %s' % (r0['sets'], r0['kg']['landed'] + r0['kg']['hold'], r0['kg']['days']), flush=True)
        for k in range(n):
            r = await pg.evaluate("FL.liveThen('%s%d', 115, 143, %d)" % (name, k, DAYS * 1440))
            print('  %s%d sanntid 115-%d (%d s), så minuttsteg: lina %s, fangst %d kg, per dag %s' % (name, k, r['at'], r['wall'], r['sets'], r['kg']['landed'] + r['kg']['hold'], r['kg']['days']), flush=True)
        if cdp: await cdp.send('Emulation.setCPUThrottlingRate', {'rate': 1})
        print('  sidefeil:', errs[:5]); await b.close(); return None
    if name in ('sanntid', 'sanntids'):
        # one departure (05:00) to the first ten minutes of fishing, live and closed; the live clock is real time (GAME_RATE: a game
        # minute is ten seconds), so n is kept small
        for k in range(n):
            r = await pg.evaluate("FL.live('%s%d', 115, 45)" % (name, k))
            kin, lv = r['kin'], r['live']
            print('  %s%d minuttsteg: fisker fra minutt %s, etter 10 min %s | sanntid (DYN %s, %d s): fisker fra minutt %s, etter 10 min %s' % (name, k, kin['first'] and kin['first']['min'], kin['end'], lv['dyn'], lv['wall_s'], lv['first'] and lv['first']['min'], lv['end']), flush=True)
        if cdp: await cdp.send('Emulation.setCPUThrottlingRate', {'rate': 1})
        print('  sidefeil:', errs[:5]); await b.close(); return None
    out = []
    for k in range(n):
        tag = '%s%d' % (name, k)
        if name in ('rask',): js = "(async () => { FL.fresh(); const r = await FL.run('%s', %d, {}); return [r]; })()" % (tag, M)
        elif name == 'utennull': js = "(async () => { FL.fresh(true); const r = await FL.run('%s', %d, {}); return [r]; })()" % (tag, M)
        elif name in ('aapen', 'kald', 'strupet'): js = "(async () => { FL.fresh(); const r = await FL.run('%s', %d, {open:true}); return [r]; })()" % (tag, M)
        elif name == 'langsom':
            slow['on'] = True
            js = "(async () => { await FL.drop(); FL.fresh(); const r = await FL.run('%s', %d, {open:true, barrier:true}); return [r]; })()" % (tag, M)
        elif name in ('lukket', 'lukketl', 'lukketv', 'lukketvs', 'lukketvt'):
            dropjs = "await slowOn(); await FL.drop();" if name == 'lukketl' else "FL.legsOff();" if name in ('lukketv', 'lukketvs') else "FL.legsOff(%d);" % SOK if name == 'lukketvt' else ''
            js = ("(async () => { FL.fresh(); const a = await FL.run('%s', 1440, {open:true}); %s const c = await FL.run('%s', 1800, {catchup:true});"
                  " const d = await FL.run('%s', %d, {open:true, barrier:true}); return [a, c, d]; })()") % (tag, dropjs, tag, tag, M - 1440 - 1800)
            if name == 'lukketl':
                slow['on'] = False
                await pg.expose_function('slowOn', lambda: slow.__setitem__('on', True)) if k == 0 else None
        left = await pg.evaluate("FL.settle()")
        if left: print('  %s: %d veisøk står fortsatt ute fra kjøringen før' % (tag, left))
        js = js.replace('FL.fresh();', 'const sd = FL.fresh(); window.FL_SD = sd;').replace('FL.fresh(true);', 'const sd = FL.fresh(true); window.FL_SD = sd;')
        r = await pg.evaluate(js)
        if name in ('lukketv', 'lukketvs', 'lukketvt'):
            lm = await pg.evaluate("FL.legMs.splice(0)"); waits = await pg.evaluate("FL.T['%s'].filter(l => / \\d+:route /.test(l)).length" % tag)
            print('  %s: veisøk %d, ms %s, minutter planen ventet på veien %d' % (tag, len(lm), lm[:12], waits))
        if os.environ.get('FL_STACK'):
            for l in await pg.evaluate("FL.ST"): print('    trekk', l[:400])
        sd = await pg.evaluate("window.FL_SD")
        if sd: print('  %s: starten ulik den første i %s' % (tag, sd))
        slow['on'] = False
        kg = await pg.evaluate("FL.catchKg(S.ops)")
        out.append((tag, kg, r))
        print('  %-9s landet %5d kg, i rommet %4d kg, turer %d, per dag %s, trekk %d, tid %s' % (tag, kg['landed'], kg['hold'], kg['trips'], kg['days'], kg['draws'], [(x['wall_s'], x['waits'], x['waitMs']) for x in r]), flush=True)
    if cdp: await cdp.send('Emulation.setCPUThrottlingRate', {'rate': 1})
    # the runs of the way against its own first: the same page, the same seed, nothing between them but the run before
    for k in range(1, n):
        d = await pg.evaluate("FL.diff('%s0', '%s%d')" % (name, name, k))
        print('  %s0 mot %s%d: %s' % (name, name, k, 'LIKT hvert minutt' if d is None else 'ULIKT fra ' + json.dumps(d, ensure_ascii=False)))
    T0 = [await pg.evaluate("FL.T['%s%d']" % (name, k)) for k in range(n)]
    print('  sidefeil:', errs[:5])
    await b.close()
    return {'name': name, 'kg': [(t, x['landed'] + x['hold']) for t, x, _ in out], 'T0': T0}

def when(i): t = 3 * 60 + i + 1; return 'D%d %02d:%02d' % (t // 1440 + 1, t % 1440 // 60, t % 60)   # (minute i of a run, the run starting D1 03:00)

# (a line without the packs in (column 5) and the mark of a minute caught up (« c»): they say how the minute was played, not what the game did)
def game(l): w = l.split(' '); return ' '.join(w[:5] + w[6:8])

def first_diff(A, B):
    for i in range(min(len(A), len(B))):
        if game(A[i]) != game(B[i]): return i, A[max(0, i - 2):i + 2], B[max(0, i - 2):i + 2]
    return None if len(A) == len(B) else (min(len(A), len(B)), [], [])

async def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    n = int(sys.argv[sys.argv.index('--n') + 1]) if '--n' in sys.argv else 5
    args = [a for a in args if a in WAYS + LIVE] or WAYS
    res = []
    async with async_playwright() as p:
        for name in args:
            print('== %s (%d ganger)' % (name, n), flush=True)
            r = await way(p, name, n, DELAY)
            if r: res.append(r)
    # every way's first run against the first way's first run (different pages: a fresh start each)
    if len(res) > 1:
        A = res[0]
        print('== Hver kjøring mot %s0 (første minutt de skiller lag)' % A['name'])
        for r in res:
            kgs = [k for _, k in r['kg']]
            print('  %-8s fangst (landet + i rommet) kg: %s  snitt %.0f  spenn %d' % (r['name'], kgs, sum(kgs) / len(kgs), max(kgs) - min(kgs)))
            for k, Tk in enumerate(r['T0']):
                if r is A and k == 0: continue
                d = first_diff(A['T0'][0], Tk)
                print('    %s0 mot %s%d: %s' % (A['name'], r['name'], k, 'LIKT hvert minutt' if d is None else 'ULIKT fra minutt %d (%s): %s' % (d[0], when(d[0]), json.dumps([d[1], d[2]], ensure_ascii=False))))
    json.dump([{'name': r['name'], 'kg': r['kg']} for r in res], open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', 'fangstlik.json'), 'w'))

if __name__ == '__main__': asyncio.run(main())
