"""Autonav 2.0 behind #autonav2 (steg 143, core/17d-styr.js; Jonas 27.11.2026: «Ført langs banen»). At «Kast loss» the plan is put on
checked banes (styrFirst: planBane from her berth, with her whole hull), she lies moored while they are found, casts off when they are
(steg 145: the trip is counted then, once; till then she cast off first and waited with the lines in), and the minute step follows the
bane to the stop and back to her berth. Without the flag nothing of it happens.
1. Without the flag: depart leaves the plan as it was (no bane, no wait).
2. With it, out of Husøy to open water with the game shut (the minute step alone): she waits while the banes are found and has
   not moved, the plan gets a bane, the minute step follows it every minute to the stop, and she ends there, never aground.
3. Back in with the game looked at (the boat model each frame): the tick carries her along the bane, and she is in port.
Needs dist-vec/ (the vec packs the planner's map reads; run.py builds it once, KYST_VEC_BUILT). Prints OK or FEIL per check."""
import asyncio, json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('KYST_DIST', os.path.join(ROOT, 'dist-vec'))
from _env import GAME, boot
from playwright.async_api import async_playwright


def check(ok, what, extra=''):
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + str(extra)) if extra else ''))


# (TAB.held: the game's own loop is held, as the hunt holds it, tests/allesteder.py: the test plays the minutes and the frames itself)
PUT = """async () => { TAB.held = true; const b = S.boat, pid = 'husoy', pt = portById(pid); S.tut = 0; S.settings.autoOn = false; S.me = S.cur; S.plan = null; S.sleep = null; S.energy = 100;
  await mapNeed(pt.p, 6); b.status = 'port'; b.port = pid; b.berth = 'main'; b.pos = {x:pt.p.x, y:pt.p.y}; b.dyn = null; b.fuel = BOAT.fuelCap; b.landQ = null;
  let open = null; for (let rr = 0.5; rr <= 3 && !open; rr += 0.25) for (let a = 0; a < 6.28; a += 0.26){ const c = {x:pt.p.x + Math.cos(a) * rr, y:pt.p.y + Math.sin(a) * rr}; try { if (!isLand(c) && depthF(c) > 15 && coastDist(c) > 0.3){ open = c; break; } } catch (e){} }
  window.T2 = {pid, open, inc0:(S.incidents || []).length}; return {open:!!open, type:b.type, cast:CAST_MIN, hold:STYR.hold}; }"""

OFF = """() => { const b = S.boat, T = window.T2; PLAN.on = false; S.plan = {wps:[{x:T.open.x, y:T.open.y, port:null, fish:0}], idx:0, speed:BOAT.vcruise, returning:false, depAt:null};
  const pl = S.plan, ok = depart(), r = {dep:ok, wait:!!pl.b2w, b2:!!pl.b2, n:pl.wps.length};
  S.plan = null; b.status = 'port'; b.port = T.pid; b.castUntil = null; S.stats.trips--; return r; }"""

# cast off with the flag, the minute steps while the banes are found (she waits), then till the search is done
GO = """async ([to, eng]) => { const b = S.boat, T = window.T2, p0 = {x:b.pos.x, y:b.pos.y}; PLAN.on = true; DYN.on = eng === 'modell';
  S.plan = {wps:[to === 'sea' ? {x:T.open.x, y:T.open.y, port:null, fish:0} : {x:portById(T.pid).p.x, y:portById(T.pid).p.y, port:T.pid, fish:0}], idx:0, speed:BOAT.vcruise, returning:false, depAt:null};
  const pl = S.plan, trips = S.stats.trips, r = {dep:depart(), wait0:!!pl.b2w, st0:b.status};
  // (three minutes of the game while the search is at it: she lies where she is, moored where she was moored)
  step(); const p1 = {x:b.pos.x, y:b.pos.y}; r.st1 = b.status; if (eng === 'modell') for (let k = 0; k < 40; k++) dynTick(0.25); step(); step(); r.waitStill = !!pl.b2w || !!pl.b2; r.moved = Math.round(dist(b.pos, p1) * 1000); r.cast = Math.round(dist(p1, p0) * 1000);
  const t0 = performance.now(); while (pl.b2w && performance.now() - t0 < 150000) await new Promise(q => setTimeout(q, 100));
  r.st2 = b.status; r.trips0 = S.stats.trips - trips; for (let k = 0; k < 4 && ['port', 'unmooring'].includes(b.status); k++) step(); r.trips = S.stats.trips - trips;
  r.ms = Math.round(performance.now() - t0); r.b2 = !!pl.b2; r.legs = pl.b2 ? pl.b2.legs.length : 0; r.n = pl.wps.length; r.same = S.plan === pl;
  const g = pl.b2 && pl.b2.legs[0]; r.time = g && baneOf(g) ? Math.round(baneOf(g).B.time) : null; r.len = g && baneOf(g) ? Math.round(baneOf(g).B.len) : null;
  const T0 = S.t, going = () => S.plan === pl && b.status !== 'port' && b.status !== 'idle' && b.status !== 'aground' && S.t - T0 < 240; let n = 0, on = 0;
  // the minute step alone (the game shut, catchUp), or the game's own loop with the boat model each frame (ui/08-actions.js)
  if (eng === 'modell'){ acc = 0; lastWall = Date.now(); while (going()){ if (!simAreaReady()){ await mapNeed(b.pos, 4); await new Promise(q => setTimeout(q, 20)); continue; } n++; if (styrOn(pl) && dynLive()) on++; dynTick(0.25); acc += 0.25 * simRate() / 60; lastWall = Date.now(); while (acc >= 1){ step(); acc -= 1; } } }
  else { let waits = 0; while (going()){ if (!simAreaReady()){ await mapNeed(b.pos, 4); await new Promise(q => setTimeout(q, 20)); continue; } if (sailWaiting() && waits++ < 1500){ await new Promise(q => setTimeout(q, 20)); continue; } n++; if (styrOn(pl)) on++; step(); } }   // (the map round her is waited for, as the game's own loop waits)
  r.min = S.t - T0; r.n = n; r.on = on; r.st = b.status; r.port = b.port; r.plan = !!S.plan; r.inc = (S.incidents || []).length - T.inc0;
  const end = to === 'sea' ? T.open : (planEnd(T.pid, b.type) || portById(T.pid).p); r.dEnd = Math.round(dist(b.pos, end) * 1000); return r; }"""


# A sea stop inside the old minimum manoeuvre distance. The harbour pin is 12 m from the berth.
SHORT = """async () => {
  PLAN.on = true;
  const b = S.boat, a = styrOrigin(b).point, sea = {x:a.x - 0.035*Math.cos(a.hd), y:a.y - 0.035*Math.sin(a.hd), port:null, fish:1};
  const goals = [sea, {...portById(T2.pid).p, port:T2.pid, fish:0}];
  const plot = () => styrPlot(goals, BOAT.vcruise, S.t/60), pl = await plot();
  const at = (q, p) => Math.hypot(q[0]-1000*p.x, q[1]-1000*p.y) <= 0.02;
  const [out, back] = pl?.b2?.legs || [];
  const exact = !!back && at(out.q[0], a) && at(out.q.at(-1), sea) && at(back.q[0], sea) && at(back.q.at(-1), a);
  const clear = !!back && await farbRunA(styrClearG(pl, b, S.t/60));
  const search = planHavnG, N = await hledGet(), veier = N && N.veier;
  try {
    // (a place with a ready way has its manoeuvre from that, and nothing is searched: with the ways it is still exact, and without them it is refused. Every boat has them from 29.12.2026)
    planHavnG = function*(){ return null; };
    const ready = veier ? await plot() : null, legs = ready?.b2?.legs || [];
    if (N) N.veier = null;
    const blocked = await plot();
    return {exact, clear, refused:!blocked?.b2, ready:!veier || !ready?.b2 || at(legs[0].q[0], a) && at(legs.at(-1).q.at(-1), a) && await farbRunA(styrClearG(ready, b, S.t/60))};
  } finally { planHavnG = search; if (N) N.veier = veier; }
}"""


# A vessel lying still on the way just past the berth manoeuvre: she goes round it, out and in. Until 22.12.2026 the plan was given up
# there (a touch near a berth took the manoeuvre away, and a plotted trip has no harbour's point to end at instead), so places had no way.
MOORED = """async () => {
  PLAN.on = true;
  const b = S.boat, a = planEnd(T2.pid, b.type), sea = T2.open, {L, B} = farbBoat(b.type), N0 = npcStates, opt = back => ({[back ? 'to' : 'from']:a, exact:true});
  const plan = back => back ? planBane(sea, a, b.type, opt(true)) : planBane(a, sea, b.type, opt(false));
  const out = [], near = Math.max(PLAN.havn.dMin, PLAN.havn.d * L) + Math.max(8, PLAN.havn.join * L);
  try { for (const back of [false, true]){
    const R0 = await plan(back); if (!R0.bane){ out.push({back, why:R0.why}); continue; }
    const P = R0.pts.map(q => [q.x * 1000, q.y * 1000]); if (back) P.reverse();
    let s = 0, X = null; for (let i = 1; i < P.length && !X; i++){ const l = Math.hypot(P[i][0] - P[i-1][0], P[i][1] - P[i-1][1]), at = d => { const u = d / l; return [P[i-1][0] + (P[i][0] - P[i-1][0]) * u, P[i-1][1] + (P[i][1] - P[i-1][1]) * u]; };
      for (let d = 0; d < l && !X; d += 0.5){ const q = at(d); if (Math.hypot(q[0] - a.x * 1000, q[1] - a.y * 1000) > near) X = [q[0], q[1], Math.atan2(P[i][0] - P[i-1][0], -(P[i][1] - P[i-1][1]))]; } }
    npcStates = h => N0(h).concat([{id:'t143', p:{x:X[0] / 1000, y:X[1] / 1000}, cls:'moor', v:0, L:6, B:2.2, hd:X[2]}]);
    const R = await plan(back); npcStates = N0;
    const gap = R.bane ? Math.min(...Array.from({length:Math.ceil(R.bane.len)}, (_, i) => { const q = baneAt(R.bane, i); return Math.hypot(q.X - X[0], q.Z - X[1]); })) : null;
    out.push({back, found:!!R.bane, m0:Math.round(R0.bane.len), m:R.bane && Math.round(R.bane.len), gap:gap && +gap.toFixed(1), off:Math.round(Math.hypot(X[0] - a.x * 1000, X[1] - a.y * 1000)), berth:!!R.havn?.[back ? 'arr' : 'dep'], shut:R.shut, why:R.why}); }
  } finally { npcStates = N0; planFresh(); }
  return {out, B}; }"""


# The search for the berth manoeuvre came to its cap: greedier tries and then a bigger one for a plotted trip, the big ones counted
# over the whole plan, so a quay with no way out does not cost a search of seconds for each new way tried.
CAP = """async () => {
  PLAN.on = true;
  const N = await hledGet(), veier = N && N.veier; if (N) N.veier = null;   // (with a ready way nothing is searched, and a manoeuvre found in an earlier plan is not searched for again, PLAN.hvKept)
  const a = planEnd(T2.pid, S.boat.type), G0 = planHavnG, run = async (exact, from) => { const seen = []; PLAN.hvKept = null;
    planHavnG = function*(bp, goal, L, B, free, o){ seen.push([o && o.w || 1, (o && o.maxN || PLAN.havn.maxN) / PLAN.havn.maxN]); if (seen.length < from){ PLAN.hvWhy = 'taket:1'; return null; } return yield* G0(bp, goal, L, B, free, o); };
    try { const R = await planBane(a, T2.open, S.boat.type, {from:a, exact}); return {found:!!R.bane, berth:!!R.havn?.dep, seen, big:PLAN.hvBig}; } finally { planHavnG = G0; } };
  const r = {last:await run(true, 4), free:await run(false, 1e9)}, big = PLAN.havn.big; PLAN.havn.big = 0; try { r.none = await run(true, 4); } finally { PLAN.havn.big = big; if (N) N.veier = veier; } planFresh(); return r; }"""


# What the route keeps in the save (b2 with the plotted route's own mark, and «manual» on a drawn one): the game is saved, under way on the
# plotted one and at the quay before a planned departure on the drawn one, loaded again, and the trip goes on as it was. The page is loaded without the flag, as for one who takes it out of the address.
SAVE = """async kind => {
  PLAN.on = true; TAB.held = true; const b = S.boat, sea = {...T2.open, port:null, fish:0};
  S.plan = await styrPlot([sea], BOAT.vcruise, S.t / 60); if (!S.plan?.b2) return {why:'no route'};
  if (kind === 'manual') S.plan = {wps:S.plan.wps.map(w => ({x:w.x, y:w.y, port:null, fish:0})), idx:0, speed:BOAT.vcruise, returning:false, depAt:S.t + 30, manual:true};
  if (kind === 'plot'){ b.port = null; b.status = 'sailing'; step(); } S.lastReal = Date.now(); save();
  const pl = JSON.parse(localStorage.getItem('kystfiske_v2')).plan || S.plan;
  return {plot:pl.b2?.plot, manual:pl.manual, n:pl.wps.length, s:pl.b2 && Math.round(pl.b2.s), sea, inc:S.incidents.length}; }"""
LOADED = """async ([kind, was]) => {
  TAB.held = true; DYN.on = false; const b = S.boat, pl = S.plan, r = {flag:planOn(), st:b.status, plan:!!pl}; if (!pl) return r;
  r.plot = pl.b2?.plot; r.manual = pl.manual; r.n = pl.wps.length; r.leg = !!baneLeg(pl) && !!baneOf(baneLeg(pl)); r.s = pl.b2 && Math.round(pl.b2.s);
  if (kind === 'manual') PLAN.on = true;   // (with the flag still there: a drawn route is not searched for at its planned departure)
  let n = 0, on = 0, found = 0, waits = 0; await mapNeed(b.pos, 6);
  while (S.plan === pl && n < 200){ if (!simAreaReady() || sailWaiting() && waits++ < 1500){ await mapNeed(b.pos, 4); await new Promise(q => setTimeout(q, 20)); continue; } n++; if (styrOn(pl)) on++; if (pl.b2w || kind === 'manual' && pl.b2) found++; step(); }
  return Object.assign(r, {min:n, on, found, end:b.status, dEnd:Math.round(dist(b.pos, was.sea) * 1000), inc:S.incidents.length - was.inc}); }"""


# The plotter must show the route before cast-off, including the berth manoeuvre.
PLOT = """async () => {
  const b=S.boat, find=planBane, trials=S.stats.trips, goal=T2.open, start=()=>doAct({dataset:{act:'start'},disabled:false});
  PLAN.on=true; S.draft=[]; S.draftDep=null; view.px=500; const r={};
  try {
    planBane=async()=>({why:['Ingen vei','No route'],cause:'trangt'});
    await leiaTo(goal); r.refused=!S.draft.length && !S.plan && S.stats.trips===trials;
    S.draft=[]; planBane=find;
    await leiaTo(goal);
    // New obstruction AFTER plotting, before any cast-off effects.
    const sweep=baneFriG, old=JSON.stringify(S.draft);
    try {
      baneFriG=function*(){return {what:'båt'}};
      await start();
      r.blocked=!S.plan && S.stats.trips===trials && b.status==='port' && S.draft.length>0 && old===JSON.stringify(S.draft);
    } finally { baneFriG=sweep; }
    if (!r.blocked) return r;
    S.draft=[{x:goal.x,y:goal.y,port:null,fish:1}];
    await draftToLeia();
    r.stop=S.draft.at(-1)?.fish===1;
    // An edit between plotting and cast-off requires the new drawing to be shown first.
    S.draft.at(-1).fish=2; await start();
    r.edit=!S.plan && S.stats.trips===trials && S.draft.at(-1)?.fish===2;
    const shown=JSON.stringify(S.draft), count=S.draft.length, origin=draftOrigin(), timeline=draftTimeline();
    // The bane's own points are the shape of her way: one card, one name on the chart and one leg in the warnings per stop.
    panelDirty=true; renderPanel(); renderDyn(); { const c=[...document.querySelectorAll('#panel .wpcards .wpc[data-i]')], n=[...document.querySelectorAll('#map .wpn')].map(e=>e.textContent), nm=timeline.legs.reduce((a,l)=>a+l.nm,0);
      r.list={cards:c.length, name:c[0]?.querySelector('.n').textContent, nm:Math.abs(parseFloat((c[0]?.querySelectorAll('.wg b')[0]?.textContent||'').replace(',','.'))-nm)<0.006, sea:!!c[0], map:n.filter(x=>/^WP/.test(x)).join(), leg:[legName(0),legName(count-1)].join(), grab:routeGrab({x:S.draft[Math.floor(count/2)].x,y:S.draft[Math.floor(count/2)].y})?.i};
      const keep=JSON.stringify(S.draft), m=q=>({x:goal.x+q,y:goal.y,port:null,fish:0,leia:true,bane:true}), p=q=>({x:goal.x+q,y:goal.y,port:null,fish:1});
      S.draft=[m(1),m(2),p(3),m(4),m(5),p(6)]; const nos=wpNos(S.draft).join(); draftRemove(2); r.list.rm=[nos,S.draft.map(w=>Math.round(w.x-goal.x)).join()].join(' ');
      S.draft=[p(1),p(2),p(3)]; const nos0=wpNos(S.draft).join(); draftRemove(1); r.list.old=[nos0,S.draft.map(w=>Math.round(w.x-goal.x)).join()].join(' '); S.draft=JSON.parse(keep); }
    r.count=count; r.ready=!!count && !S.plan && S.boat.status==='port' && S.stats.trips===trials;
    let searches=0; planBane=async(...args)=>{searches++;return find(...args)};
    const first=start(); start(); await first;
    r.searches=searches; r.taken=S.plan?.wps.length;
    r.exact=!!S.plan?.b2 && !!baneLeg(S.plan) && shown===JSON.stringify(S.plan.wps);
    r.once=S.stats.trips===trials+1;
    if(r.exact){
      const g=baneLeg(S.plan), B=baneOf(g).B;
      r.offset=Math.hypot(origin.x*1000-g.q[0][0],origin.y*1000-g.q[0][1]);
      r.estimate=!!timeline.plot && Math.abs(timeline.plot.nm*1852-B.len)<0.01 && timeline.plot.hours*3600>=B.time-0.01 && timeline.plot.fuel>0;
    }
    return r;
  } finally { planBane=find; }
}"""

# The plot in two rounds (steg 142): the route found at once is up, and a shorter one looked for behind it takes its place, but only where the player has not
# touched it, and not when she has cast off. The search is a stand-in: round by a point first, straight when it is let go. What is up is checked whole behind it.
TWO = """async () => {
  const b = S.boat, find = planBane, clear = styrClearG, goal = T2.open, tr0 = S.stats.trips, r = {}, wait = ms => new Promise(q => setTimeout(q, ms)); PLAN.on = true; S.plan = null; S.draftDep = null; view.px = 500;
  const lay = (a, z, o, by) => { const m = Math.hypot(z.x - a.x, z.y - a.y), u = [-(z.y - a.y) / m, (z.x - a.x) / m], B = baneBuild([[a.x * 1000, a.y * 1000, 0]].concat(by ? [[(a.x + z.x) * 500 + u[0] * by, (a.y + z.y) * 500 + u[1] * by, 0]] : [], [[z.x * 1000, z.y * 1000, 0]]), Object.assign({}, baneBoat(b.type, o.kn), {end:o.end !== false})); return {bane:B, pts:banePts(B), nm:B.len / 1852, Hmin:o.hour}; };
  let go = null, more = 0, whole = () => true, off = null; const nm = () => { const p = draftPlotCurrent(); return p ? Math.round(p.b2.legs.reduce((s, g) => s + baneOf(g).B.len, 0)) : null; }, hint = () => { panelDirty = true; renderPanel(); return [...document.querySelectorAll('#panel .leiacmp')].map(e => e.textContent).join('|'); };
  const fresh = async () => { if (DRAFT_JOB && DRAFT_JOB.done){ if (go) go(); await DRAFT_JOB.done; } DRAFT_JOB = null; DRAFT_PLOT = null; DRAFT_LEGS.clear(); S.draft = []; delete RHIST[S.cur]; go = null; more = 0; }, plot = async () => { await fresh(); const ok = await draftPlot([{x:goal.x, y:goal.y, port:null, fish:1}], false); for (let i = 0; i < 100 && !go && draftSeeking(); i++) await wait(10); return ok; };
  try {
    planBane = async (a, z, ty, o) => Object.assign(lay(a, z, o, 400), o.later ? {more:async f => { more++; off = f; await new Promise(q => { go = q; }); return f() ? {why:['stanset']} : lay(a, z, o, 0); }} : {});
    styrClearG = function*(pl, bt, h, fr){ return fr || whole(pl); };
    // 1: up at once, said on the panel, ready to cast off; then the shorter one, and one step back takes the whole route away
    r.ok = await plot(); r.first = nm(); r.seek = draftSeeking(); r.hint = hint(); r.up = rhist().u.length; r.more = more; const d1 = DRAFT_JOB.done; go(); await d1; r.last = nm(); r.done = !draftSeeking() && !/kortere/.test(hint()); r.up2 = rhist().u.length; draftUndo(); r.undo = S.draft.length;
    // 2: another stop put in while it is looked for: the search is told to stop, and the route is the player's
    await plot(); const d2 = DRAFT_JOB.done, key = JSON.stringify([...S.draft, {x:goal.x + 0.2, y:goal.y, port:null, fish:1}]); S.draft = JSON.parse(key); r.off = off(); go(); await d2; r.touched = JSON.stringify(S.draft) === key;
    // 3: a point held by the finger
    await plot(); const d3 = DRAFT_JOB.done, was = nm(); RDRAG = {i:0}; go(); await d3; RDRAG = null; r.held = nm() === was;
    // 4: cast off meanwhile: she sails the one that was up
    await plot(); const d4 = DRAFT_JOB.done, shown = JSON.stringify(S.draft); await doAct({dataset:{act:'start'}, disabled:false}); r.sails = !!S.plan && JSON.stringify(S.plan.wps) === shown; go(); await d4; r.same = !!S.plan && JSON.stringify(S.plan.wps) === shown && !S.draft.length;
    S.plan = null; b.status = 'port'; b.port = T2.pid; b.castUntil = null; S.stats.trips = tr0;
    // 5: the check of the whole of it says no to the one that is up: the other takes its place, and where that does not hold either there is none to cast off on
    whole = pl => baneOf(pl.b2.legs[0]).B.len < r.first - 1; const asked = []; planBane = async (a, z, ty, o) => { asked.push(o.strict ? 1 : 0); return lay(a, z, o, o.later ? 400 : 0); }; await fresh(); await draftPlot([{x:goal.x, y:goal.y, port:null, fish:1}], false); await DRAFT_JOB.done; r.swapped = nm(); r.strict = asked.join();
    planBane = async (a, z, ty, o) => lay(a, z, o, 400); whole = () => false; await fresh(); await draftPlot([{x:goal.x, y:goal.y, port:null, fish:1}], false); await DRAFT_JOB.done; r.none = draftPlotCurrent() === null && S.draft.length > 0;
    return r;
  } finally { RDRAG = null; planBane = find; styrClearG = clear; if (go) go(); S.plan = null; S.draft = []; DRAFT_JOB = null; DRAFT_PLOT = null; DRAFT_LEGS.clear(); }
}"""

# Finish fishing 12 m off the planned start. Catch-up must wait for a checked return
# leg instead of spending all the minutes before the worker can answer.
DRIFT = """async () => {
  PLAN.on = true; DYN.on = false; CATCH_LEFT = 0;
  const b = S.boat, sea = {...T2.open, port:null, fish:1};
  const pl = await styrPlot([sea, {...portById(T2.pid).p, port:T2.pid}], BOAT.vcruise, S.t/60);
  if (!pl?.b2) return {why:'no route'};
  S.plan = pl; b.port = null; b.status = 'sailing';
  for (let i=0; i<40 && b.status==='sailing'; i++) step();
  if (b.status !== 'fishing') return {why:b.status};
  const old = baneLeg(pl), start = {x:sea.x+0.012, y:sea.y};
  b.pos = {...start}; endFishing('time');
  const t = S.t, played = playMinutes(40, true), left = CATCH_LEFT;
  const held = played === 1 && left === 39 && pl.b2w && dist(b.pos, start) < 1e-8 && !b.v;
  const t0 = performance.now();
  while (pl.b2w && performance.now()-t0 < 30000) await new Promise(r => setTimeout(r, 20));
  const g = baneLeg(pl);
  const from = g && Math.hypot(g.q[0][0]-1000*start.x, g.q[0][1]-1000*start.y);
  CATCH_LEFT = 0; playMinutes(left, true);
  return {held:!!held, checked:!!g && g !== old && from < 0.02, from, played, left,
    home:b.status === 'port' && b.port === T2.pid && S.t-t === 40 && (S.incidents||[]).length === T2.inc0};
}"""


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        pg = await br.new_page(viewport={'width': 1280, 'height': 800}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        await boot(pg, GAME + ('' if 'no3d' in GAME else ',no3d'))
        put = await pg.evaluate(PUT); print('oppsett', json.dumps(put))
        check(put['open'], 'open water is found by Husøy')
        short = await pg.evaluate(SHORT); print('kort tur', json.dumps(short))
        check(short['exact'] and short['clear'], '35 m out of Husøy and back, both checked curves meet at the stop and use the real berth')
        check(short['refused'], 'a failed berth manoeuvre cannot be replaced with a route to the harbour pin')
        check(short['ready'], 'and with the ready ways there, what comes without a search ends at the berth as well, and holds')
        still = await pg.evaluate(MOORED); print('båt som ligger stille', json.dumps(still, ensure_ascii=False))
        check(all(r.get('found') and r['berth'] and r['gap'] > still['B'] / 2 + 1.1 for r in still['out']) and len(still['out']) == 2, 'a vessel lying still just past the berth manoeuvre is gone round, out and in, and the manoeuvre is kept')
        cap = await pg.evaluate(CAP); print('taket', json.dumps(cap))
        check(cap['last']['found'] and cap['last']['berth'] and cap['last']['seen'] == [[1, 1], [1.5, 2], [4, 2], [1.5, 8]], 'where the search for the manoeuvre comes to its cap, a plotted trip gets the greedier and then the bigger one', cap['last']['seen'])
        check(not cap['none']['found'] and cap['none']['seen'] == [[1, 1], [1.5, 2], [4, 2]] and cap['free']['seen'] == [[1, 1], [1.5, 2]], 'the big one is not run past PLAN.havn.big in a plan, and neither where the harbour point is there to end at', [cap['none']['seen'], cap['free']['seen']])
        off = await pg.evaluate(OFF); print('uten flagget', json.dumps(off))
        check(off['dep'] and not off['wait'] and not off['b2'] and off['n'] == 1, 'without the flag «Kast loss» leaves the plan as it was (no bane, no wait)')
        ut = await pg.evaluate(GO, ['sea', 'bakgrunn']); print('ut', json.dumps(ut))
        check(not ut['dep'] and ut['wait0'] and ut['st0'] == 'port', 'with the flag she waits for her banes at «Kast loss»', [ut['dep'], ut['st0']])
        check(ut['st1'] == 'port' and ut['st2'] == 'port' and ut['moved'] == 0 and ut['waitStill'] and ut['trips0'] == 0, 'and lies moored while they are found (three minute steps: 0 m), with no trip counted', [ut['st1'], ut['st2'], ut['moved'], ut['cast'], ut['trips0']])
        check(ut['trips'] == 1, 'then she casts off, and the trip is counted once', ut['trips'])
        check(ut['b2'] and ut['legs'] == 1 and ut['len'] > 300 and ut['same'], 'the plan gets a bane in place of its one point', [ut['legs'], ut['len'], ut['ms']])
        check(ut['on'] == ut['n'] and ut['n'] > 1, 'the minute step follows the bane every minute she sails (the game shut)', [ut['on'], ut['n']])
        check(ut['st'] == 'idle' and ut['dEnd'] <= 3 and ut['inc'] == 0, 'she ends at the stop, never aground', [ut['st'], ut['dEnd'], ut['inc']])
        check(ut['time'] is not None and ut['min'] <= ut['time'] / 60 * 3 + 6, 'in the time the bane and the harbour\'s 5 knots give (under three times the bane\'s own, and 6 min)', [ut['min'], ut['time']])
        inn = await pg.evaluate(GO, ['port', 'modell']); print('inn', json.dumps(inn))
        check(inn['dep'] and inn['b2'] and inn['legs'] == 1 and inn['len'] > 300, 'back in: the plan gets a bane from where she lies at sea', [inn['legs'], inn['len'], inn['ms']])
        check(inn['moved'] == 0, 'she lies still while it is found, with the boat model on too', inn['moved'])
        check(inn['on'] > 0.9 * inn['n'] and inn['n'] > 100, 'the boat model\'s tick carries her along it (the game looked at)', [inn['on'], inn['n']])
        check(inn['st'] == 'port' and inn['port'] == 'husoy' and inn['inc'] == 0, 'and she is in port at Husøy, never aground', [inn['st'], inn['port'], inn['inc']])
        check(inn['time'] is not None and inn['min'] <= inn['time'] / 60 * 3 + 6, 'in the same time as the minute step would take her', [inn['min'], inn['time']])
        await pg.evaluate(PUT)
        plot = await pg.evaluate(PLOT); print('kartplotter', json.dumps(plot))
        check(plot['refused'], 'a rejected search leaves no unchecked draft or departure')
        check(plot.get('blocked'), 'an obstruction after plotting prevents cast-off without losing the draft or counting a trip')
        check(plot.get('stop') and plot.get('edit'), 'conversion preserves fishing and editing requires a new confirmation')
        li = plot.get('list') or {}
        check(plot.get('count', 0) > 5 and li.get('cards') == 1 and li.get('name') == 'WP1' and li.get('nm'), 'the list has one card per stop, with the whole way there on it, not one per small turn', li)
        check(li.get('map') == 'WP0,WP1' and li.get('leg') == 'WP0→WP1,WP0→WP1', 'and the chart and the warnings use the same names', li)
        check(li.get('rm') == '1,1,1,2,2,2 6' and li.get('old') == '1,2,3 1,3', 'a stop taken out takes the turns to it and from it along, and a drawn route is numbered and cut as before', li)
        check(li.get('grab') is None or li.get('grab') == plot['count'] - 1, 'a turn without a mark cannot be grabbed by a finger', li.get('grab'))
        check(plot.get('ready') and plot.get('exact'), 'cast-off takes precisely the points the player saw, with a checked bane')
        check(plot.get('once') and plot.get('searches') == 0, 'a single departure, no second search or silent change of route')
        check(plot.get('offset', 1e9) < 0.02, 'WP0 is the start of the departure manoeuvre', plot.get('offset'))
        check(plot.get('estimate'), 'distance, duration and fuel refer to the plotted curves')
        await pg.evaluate(PUT)
        two = await pg.evaluate(TWO); print('to runder', json.dumps(two, ensure_ascii=False))
        check(two['ok'] and two['first'] > two['last'] + 50 and two['seek'] and two['more'] == 1, 'the route found at once is up while a shorter one is looked for, and that takes its place', [two['first'], two['last'], two['seek']])
        check('kortere vei' in two['hint'] and two['done'], 'the panel says so meanwhile, and not after', two['hint'])
        check(two['up'] == two['up2'] and two['undo'] == 0, 'the change is no step of its own: one step back takes the route away', [two['up'], two['up2'], two['undo']])
        check(two['off'] and two['touched'] and two['held'], 'a route the player has touched, or has a finger on, is left as it is, and the search is told to stop', [two['off'], two['touched'], two['held']])
        check(two['sails'] and two['same'], 'cast off meanwhile: she sails the route that was up', [two['sails'], two['same']])
        check(two['swapped'] == two['last'] and two['none'], 'one that does not hold when all of it is checked is replaced, or taken away', [two['swapped'], two['none']])
        check(two['strict'] == '0,1', 'and the one asked for instead is told to take nothing for known', two['strict'])
        await pg.evaluate(PUT)
        drift = await pg.evaluate(DRIFT); print('avdrift', json.dumps(drift))
        check(drift.get('held'), 'catch-up keeps the remaining minutes and waits where fishing finished')
        check(drift.get('checked'), 'the checked return leg starts where the vessel drifted to')
        check(drift.get('home'), 'the remaining minutes play once and the boat gets home without incident')
        for kind in ('plot', 'manual'):
            await pg.evaluate(PUT); was = await pg.evaluate(SAVE, kind); print('lagret', kind, json.dumps(was))
            await pg.reload(); await pg.wait_for_function("typeof S === 'object' && !!S && !!S.boat && typeof TAB === 'object' && document.getElementById('modal') && simAreaReady()", timeout=90000)
            got = await pg.evaluate(LOADED, [kind, was]); print('lastet', kind, json.dumps(got))
            if kind == 'plot':
                check(was.get('plot') and got.get('plot') == was['plot'] and got.get('n') == was['n'] and got.get('leg') and got.get('s', -1) >= was['s'], 'a plotted route saved under way is the same checked bane when the game is loaded', got)
                check(not got['flag'] and got.get('on') == got.get('min') and got.get('min', 0) > 0, 'and she follows it on every minute, also without the flag', [got['flag'], got.get('on'), got.get('min')])
            else:
                check(was.get('manual') is True and got.get('manual') is True and got.get('n') == was['n'] and got.get('found') == 0, 'a drawn route is still a drawn route when the game is loaded: Autonav does not take it over', got)
            check(got.get('end') == 'idle' and got.get('dEnd', 99) <= 3 and got.get('inc') == 0, 'she ends where the player set the stop, never aground (%s)' % kind, [got.get('end'), got.get('dEnd'), got.get('inc')])
        print('sidefeil', errs); await br.close()
asyncio.run(main())
