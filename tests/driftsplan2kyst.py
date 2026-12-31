"""Driftsplan 2 and 3 along the coast (Driftsplan 3 since DP3-4, 16.11.2026: the plan from the page is a ring and a gear; Ø12 A+B, 07.11.2026; docs/planer/driftsplan-2/00-oppdrag.md kap. 4, the backlog's «Driftsplan 2: GUI-
gjennomgangen, det som står igjen» and «stikkprøver langs kysten mangler»). Needs the whole coast in the build (tools/map/out/game, from
release.py and game.py) and the vec packs (dist-vec: the harbours' berths come from them), without 3D (LITE). The same harness as
driftsplan2test (D2: a fixed date, a seeded Math.random, the game's loop held).

  Per town (Bergen, Bodø, Hammerfest), from the plant nearest the town:
    - Driftsplan 3 (DP3-4, 16.11.2026), the stikkprøve along the coast: the plan from the page as a player makes it (Lag driftsplan,
      line with its bait, a ring by the plant set as a tap on the chart does, PLAN2UI.ringPut, Start), one day closed: out once, the
      search with the echo sounder, the strings set in the ring, hauled after the soak, landed; the same with nets over two days.
    - Pause at sea: she anchors where anchorSpot lets her (4-40 m, 150 m from land), or drifts and says why; Start, and she goes on.
    (The home list, a rorbu or a harbour berth as home, F2 and U14, went with Driftsplan 2's page: the plan chooses the home itself.)
  Over several days with the real rules, quota and weather, played as catchUp plays them (playMinutes), and the push that would go out:
    - G, nets at Ålesund with one field in Borgundfjorden (closed to all fishing 1.3-31.5, rules.json layer 24, the real regulation):
      from 27 February it fishes on, sets nothing that would stand into 1 March and waits at the quay until 1 June with all the nets
      aboard, and push says so once; a save with the nets left out there hauls them first; from 27 May it waits with the date, and push says «Feltet er åpent igjen» on 1 June; then the nets set and hauled, the
      cod quota of the open group nearly used, so the cod over it is confiscated at the landing, and the weather as it comes; 8 days closed.
    - T, pots at Bodø, 10 + 10 at 48 h on the new speed sjark (kyst15 has no room for pots since OB16, valg 25 A), four days: the push for the gear in the sea while closed, the strings hauled after the soak.
    - M, a trip of several days from Hammerfest on a sjark with bunks: home only on the last night, the nights at a quay out there,
      the landing every third day on the trip's last day, before home (Jonas 08.11.2026: A); M2 the same with landing every second
      day: day 2 and day 3, the trip's last (valg 14: A).
  python3 driftsplan2kyst.py Bergen      only that town (Bergen, Bodø, Hammerfest, G, T, M, M2; several may be named)
  python3 driftsplan2kyst.py 3d          the drawer over the 3D sea (with 3D, alone): the plan page in 800x1280, 1280x800, 384x853
"""
import asyncio, json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); OUT = os.path.join(HERE, 'out')
# (dist-vec/ with the vec packs, as havntest: run.py builds it once before the tests that need it, KYST_VEC_BUILT; else it is built here)
os.environ['KYST_DIST'] = os.environ.get('KYST_DIST') or os.path.join(ROOT, 'dist-vec')
from playwright.async_api import async_playwright
from _env import boot, GAME_TUT
from driftsplan2test import D2
ok = lambda c: 'OK  ' if c else 'FEIL'
TOWNS = [('Bergen', 60.393, 5.312), ('Bodø', 67.285, 14.38), ('Hammerfest', 70.664, 23.68)]

KY = r"""window.KY = (() => {
  // the vec packs over a box of km round p, loaded and decoded (the harbours' berths come from them); in the game the boat's AIS asks for them each minute
  async function vecIn(p, r){
    vecWant(p.x - r, p.y - r, p.x + r, p.y + r); const T = MAPD.man.tile * 1000; let n = -1;
    for (let k = 0; k < 600; k++){ const P = mapPacksIn('vec', p.x - r, p.y - r, p.x + r, p.y + r); n = P.length;
      if (P.every(pk => pk.buf) && vecTilesIn((p.x - r) * 1000, (p.y - r) * 1000, (p.x + r) * 1000, (p.y + r) * 1000).length >= n) return n;
      await new Promise(res => setTimeout(res, 100)); }
    return -n;
  }
  const page = () => PHONE.page('drift'), act = (a, d) => PHONE.dact('drift', a, d || {});
  // the plant nearest the town, the boat there with you and one crew, the map and the vec packs in
  async function town(la, lo, seed, vt, n){
    D2.reset(seed); const c = P(la, lo), M = PORTS.filter(q => q.mottak && plantFor(q, vt || 'sjark')).sort((a, b) => dist(a.p, c) - dist(b.p, c))[0];
    D2.boat(vt || 'sjark', n == null ? 1 : n, true, M.id); S.lang = S.settings.lang = 'no'; window.confirm = () => true;
    await mapNeed(M.p, 16); const vec = await vecIn(M.p, 26); return {M, vec};
  }
  // the ring as a tap on the chart sets it (PLAN2UI.ringPut checks land, depth and the rules): the first sea point 3-10 km from c it takes
  async function ring(o, c){ for (let r = 3; r < 10; r += 0.5) for (let a = 0; a < 24; a++){ const q = {x:c.x + r * Math.sin(a * 0.26), y:c.y - r * Math.cos(a * 0.26)};
      try { if (isLand(q) || depthF(q) < 30 || coastDist(q) < 0.8) continue; } catch (e){ continue; } const why = await new Promise(res => PLAN2UI.ringPut(o, q, res)); if (!why) return q; }
    return null; }
  async function start(o){ act('p2-start'); for (let k = 0; k < 600 && !o.on && !o.err; k++) await new Promise(r => setTimeout(r, 100)); return {on:o.on, err:o.err, M:o.M, chk:plan2Check(o)}; }
  // the run's departures from home, per day, and how she ended
  const outs = L => { const d = {}; for (const e of L.ev) if (/^fish:unmooring@/.test(e[1])) { const k = e[0].split(' ')[0]; d[k] = (d[k] || 0) + 1; } return d; };
  const sum = (L, o) => ({ev:L.ev.slice(0, 60), days:L.days.map(d => d.at + ' | ' + d.text.slice(0, 10).join(' | ')), gear:L.gearLog, stats:o.stats.days.map(d => [d.d, Math.round(d.kg), Math.round(d.kr), d.out || 0, Math.round(d.conf || 0), Object.keys(d.port || {}).join(',')]), sum:o.stats.sum, fin:L.fin, ops:L.ops,
    msgs:L.msgs.filter(m => /venter|stengt|Stoppet|inndr|kvote/i.test(m[1])).slice(0, 8), log:L.log.filter(e => /rorbua|Havneavgift|inndr|Inndr|ankr|Ankr|anker|Lettet/.test(e[1])).slice(0, 12)});
  return {vecIn, page, act, town, ring, start, outs, sum};
})();"""

# ---- per town (Driftsplan 3 since DP3-3/DP3-4, 16.11.2026): the plan made from the page as a player makes it, the ring by the plant and
# the gear (line with its bait, then nets), Start, and played closed: out once, the search with the echo sounder, the gear set in the
# ring, hauled, landed, home; and the pause at sea (anchors where it can, or drifts and says why), then Start again
TOWN = r"""async ([nm, la, lo, seed]) => { const R = {nm}; const {M, vec} = await KY.town(la, lo, seed); R.M = [M.id, M.name]; R.vec = vec;
  const make = async (kind) => { D2.gear(kind, kind === 'line' ? 4 : 12); S.pgear.bait = {makrell:60}; S.ops = null; KY.act('p2-new'); const o = S.ops; KY.act('p2-g3', {g:kind}); if (kind === 'line') KY.act('p2-bait3', {v:'sild'}); const ring = await KY.ring(o, M.p); return {o, ring}; };
  const one = async (kind, days, sd) => { if (sd) await KY.town(la, lo, sd); const {o, ring} = await make(kind), X = {ring:ring ? [Math.round(dist(ring, M.p) * 10) / 10, Math.round(depthF(ring))] : null}; if (!ring) return X;
    X.start = await KY.start(o); if (!o.on) return X; const seen = {};
    const L = await D2.run(days * 1440, 'closed', kind + nm, () => { for (const s of mySets()) if (!seen[s.id]) seen[s.id] = {a:{...s.a}, b:{...s.b}}; });
    X.run = KY.sum(L, o); X.outs = KY.outs(L); X.sok = o.sokN || 0; X.last = o.sokLast; X.home = [o.home, (portById(o.home) || {}).name]; X.plant = o.M;
    X.mids = Object.values(seen).map(s => +kmTrue({x:(s.a.x + s.b.x) / 2, y:(s.a.y + s.b.y) / 2}, o.ring).toFixed(2)); X.r = +o.ring.r.toFixed(2); return X; };
  R.line = await one('line', 1); R.garn = await one('garn', 2, seed + 7);
  // the pause at sea: played until she fishes, then Pause; once where she happens to be, once where she can anchor; Start again
  const pause = async (k, want) => { await KY.town(la, lo, seed + k); const {o: o2, ring} = await make('line'); if (!ring) return {none:true}; await KY.start(o2); let i = 0;
    for (; i < 1440 && !((S.boat.status === 'fishing' || (want && S.boat.status === 'sailing' && i > 30)) && !S.boat.gop && (!want || anchorSpot(S.boat.pos).ok)); i++){ DYN.on = false; step(); }
    if (i >= 1440) return {none:true};
    const at = {...S.boat.pos}, sp = anchorSpot(at), st0 = S.boat.status; KY.act('p2-pause'); const pp = KY.page(); for (let k = 0; k < 30; k++){ DYN.on = false; step(); }
    const X = {st:st0, min:i, depth:Math.round(depthF(at)), spot:sp.ok ? 'ok' : sp.why, anch:!!S.boat.anch, drift:o2.paused && o2.paused.drift, moved:Math.round(dist(at, S.boat.pos) * 1000), says:(pp.match(/På pause[^<]*/) || [''])[0].slice(0, 160)};
    KY.act('p2-start'); let gone = null; for (let k = 0; k < 900 && o2.on; k++){ DYN.on = false; step(); if (k % 10 === 9) await new Promise(r => setTimeout(r, 0)); if (gone == null && ['sailing', 'unmooring'].includes(S.boat.status) && !S.boat.anch) gone = k; if (gone != null) break; }
    X.after = {on:o2.on, anch:!!S.boat.anch, status:S.boat.status, gone, wait:o2.run && o2.run.wait && o2.run.wait.no}; return X; };
  R.P = await pause(4, false); R.PA = await pause(5, true);
  return R; }"""

# ---- G: nets at Ålesund with Borgundfjorden closed until 1 June, the cod quota nearly used, the weather as it comes; played as catchUp
REAL_G = r"""async () => { const R = {};
  const {M} = await KY.town(62.472, 6.154, 71, 'sjark', 1); R.M = [M.id, M.name];
  const at = (y, m, d) => Math.round((Date.UTC(y, m - 1, d, 3, 0) - EPOCH) / 6e4), day = t => gDate(t / 60).toISOString().slice(0, 16);
  // (a push's time is real, the server sends it: back to the game's clock here)
  const pz = re => pushItems().filter(p => re.test(p.tag)).map(p => [p.tag.slice(0, 9), day(S.t + (Date.parse(p.at) - Date.now()) / 60000 * GAME_RATE), p.body]);
  S.t = at(2028, 2, 27); S.quota = null; D2.gear('garn', 12);
  // field 1 inside Borgundfjorden (rules.json layer 24: all fishing banned 1.3-31.5 save hand line and rod), field 2 outside it; both open until then
  const Hc = at(2028, 3, 2) / 60, inB = q => /Borgundfjorden/.test(ruBlockMsg({p:q, len:BOAT.len, gear:'garn', sp:null, H:Hc}) || ''); let g1 = null, g2 = null;
  for (let r = 1; r < 25 && !(g1 && g2); r += 0.5) for (let a = 0; a < 36 && !(g1 && g2); a++){ const q = {x:M.p.x + r * Math.sin(a * 0.1745), y:M.p.y - r * Math.cos(a * 0.1745)};
    try { if (isLand(q) || depthF(q) < 20 || coastDist(q) < 0.3) continue; if (!g1 && inB(q) && !ruBlockMsg({p:q, len:BOAT.len, gear:'garn', sp:null})) g1 = q; else if (!g2 && !inB(q) && !ruBlockMsg({p:q, len:BOAT.len, gear:'garn', sp:null}) && !ruBlockMsg({p:q, len:BOAT.len, gear:'garn', sp:null, H:Hc}) && dist(q, M.p) > 3) g2 = q; } catch (e){} }
  if (!g1 || !g2) return {err:'fant ikke felt i og utenfor Borgundfjorden', g1, g2};
  R.d = [Math.round(dist(g1, M.p) * 10) / 10, Math.round(dist(g2, M.p) * 10) / 10]; R.why = ruBlockMsg({p:g1, len:BOAT.len, gear:'garn', sp:null, H:Hc});
  const o = S.ops = plan2New({v:DRV3, home:M.id, rig:'garn', jig:false, places:[D2.felt('g1', g1, 6, 24), D2.felt('g2', g2, 6, 24)], dep:5, land:{mode:'near', port:null, when:'trip'}});
  const err = await D2.make(o); if (err) return {err}; o.on = true;
  // 1. from 27 February: the nets are set, hauled and set again, but nothing that would still stand on 1 March, when the fjord closes for three
  // months: she waits at the quay with all of it aboard and says until when, and push says it once, the day before and no «har stoppet»
  await D2.run(60, 'open', 'G1a'); const to = async t => { while (S.t < t && o.on) playMinutes(Math.min(60, t - S.t), true); };
  await to(at(2028, 2, 28) + 540); const stood = JSON.parse(JSON.stringify(mySets())); R.set1 = stood.map(s => [day(s.tSet).slice(5), dist(setMid(s), g1) < 2 ? 'g1' : 'g2']);
  await to(at(2028, 2, 29) + 60); R.push1 = pz(/^ops-|^p2-/); const w1 = () => { const w = o.run && o.run.wait; return {on:o.on, stop:o.stop && o.stop.no, k:w && w.k, no:w && w.no, open:w && w.open && day(w.open * 60), sets:mySets().map(s => [s.kind, s.n, dist(setMid(s), g1) < 2 ? 'g1' : 'g2']), nets:S.pgear.nets.reduce((a, l) => a + l.n, 0), kg:Math.round(holdTotal()), port:S.boat.port}; };
  await to(at(2028, 3, 3)); R.closed = w1(); R.push2 = pz(/^ops-/);
  // a save from before 31.12.2026, with both strings left standing when it closed: hauled and landed, and then the same wait
  S.sets.push(...stood); S.pgear.nets = []; o.run = null; o.hold = 0; await to(at(2028, 3, 6)); R.old = w1();
  // 2. on 27 May (the nets taken up, the plan on again): Borgundfjorden opens on 1 June, within the month: the plan waits with the date, and the push
  // «Feltet er åpent igjen» goes on 1 June; the cod quota of the open group nearly used, so cod over it is confiscated at the landing; six days as catchUp
  S.sets = (S.sets || []).filter(s => s.vid !== S.cur); D2.gear('garn', 12); S.t = at(2028, 5, 27); S.quota = null; const T2 = S.t;
  for (const q of [M.p, g1, g2]) await mapNeed(q, 8);
  o.stop = null; o.on = true; o.run = null; o.hold = 0;
  S.tripOwner = true; const lim = codLimitNow(S.t / 60); quotaState().torsk = Math.max(0, lim - 40); R.quota = {lim:Math.round(lim), used:Math.round(quotaState().torsk)};
  await D2.run(60, 'open', 'G2a'); const w = o.run && o.run.wait; R.wait = w && {k:w.k, no:w.no, until:w.until && day(w.until * 60), open:w.open && day(w.open * 60)};
  R.push3 = pz(/^p2-|^ops-/);
  const wall = []; for (let d = 0; d < 8; d++){ const t0 = performance.now(); playMinutes(1440, true); wall.push(Math.round(performance.now() - t0)); }
  R.wall = wall; R.stats = o.stats.days.map(d => [d.d, Math.round(d.kg), Math.round(d.kr), Math.round(d.conf || 0), d.trips || 0]); R.sum = o.stats.sum;
  R.gear = (S.gearLog || []).filter(e => e.tSet >= T2).map(e => [day(e.tSet).slice(5), e.tHaul ? Math.round((e.tHaul - e.n * DRP2.work.trekk[e.kind] * 60 - e.tSet) / 6) / 10 : null, e.lost ? 'tapt' : '', Math.round(e.kg || 0), dist(e, g1) < 2 ? 'g1' : 'g2']);
  R.log = S.log.filter(e => e.t >= T2 && /stengt|Stengt|inndr|Inndr|venter|Venter|kvote|Kvote/.test(e.no || '')).slice(0, 10).map(e => day(e.t).slice(5) + ' ' + (e.no || '').slice(0, 150));
  R.fin = {on:o.on, stop:o.stop && o.stop.no, wait:o.run && o.run.wait && o.run.wait.no, port:S.boat.port, status:S.boat.status, q:Math.round(quotaState().torsk), conf:Math.round(quotaState().conf || 0)};
  R.wx = [0, 1, 2, 3, 4, 5, 6, 7].map(d => { const h = T2 / 60 + 9 + d * 24; return [Math.round(windAt(h, g2) * 10) / 10, Math.round((hsAt(g2, h) || 0) * 10) / 10]; });
  return R; }"""

# ---- T: pots at Bodø, 10 + 10 at 48 h on the new speed sjark, four days closed: the push for the gear while closed, the strings hauled after their soak
REAL_T = r"""async () => { const R = {};
  const {M} = await KY.town(67.285, 14.38, 81, 'sjarkny', 3); R.M = [M.id, M.name]; S.me = 'nobody'; setSkipper(S.crew[0].id); setMate(S.crew[1].id);
  D2.gear('teine', 12);
  const F = D2.spots(2, 4, 12, M.p);
  const o = S.ops = plan2New({v:DRV3, home:M.id, rig:'teiner', jig:false, places:[D2.felt('t1', F[0], 6, 48), D2.felt('t2', F[1], 6, 48)], dep:5, land:{mode:'near', port:null, when:'full'}});
  const err = await D2.make(o); if (err) return {err}; o.on = true;
  // the first day open, then the app closed: what push would tell while it is away, then three days as catchUp plays them
  const L1 = await D2.run(1440, 'open', 'T1'); R.sets = mySets().map(s => [s.kind, s.n, gDate(s.tSet / 60).toISOString().slice(5, 16)]);
  R.push = pushItems().filter(p => /^gear-|^p2-/.test(p.tag)).map(p => [p.tag.slice(0, 8), p.at.slice(5, 16), p.body.slice(0, 80)]);
  const t0 = performance.now(); playMinutes(3 * 1440, true); R.wall_ms = Math.round(performance.now() - t0);
  R.gear = (S.gearLog || []).filter(e => e.tSet >= D2.T0).map(e => [gDate(e.tSet / 60).toISOString().slice(5, 16), e.tHaul ? Math.round((e.tHaul - e.n * DRP2.work.trekk[e.kind] * 60 - e.tSet) / 6) / 10 : null, e.lost ? 'tapt' : '', Math.round(e.kg || 0)]);
  R.stats = o.stats.days.map(d => [d.d, Math.round(d.kg), Math.round(d.kr), d.trips || 0]); R.fin = {on:o.on, stop:o.stop && o.stop.no, wait:o.run && o.run.wait && o.run.wait.no, port:S.boat.port, status:S.boat.status};
  return R; }"""

# ---- M: a trip of several days from Hammerfest on kyst15, you and three crew, line and jig, three days a trip
REAL_M = r"""async (N) => { N = N || 3; const R = {N};
  const {M} = await KY.town(70.664, 23.68, 91, 'sjark', 1); R.M = [M.id, M.name];
  D2.gear('line', 4); S.pgear.bait = {makrell:60};
  const F = D2.spots(2, 5, 16, M.p), J = D2.spots(1, 3, 8, M.p);
  const rb = rorbuNear(M.p, 30)[0]; if (rb) rorbuSite(rb.R); const home = rb ? rb.R.id : M.id; R.home = [home, portById(home).name];
  const o = S.ops = plan2New({v:DRV3, home, rig:'line', jig:true, rhythm:'multi', days:3, places:[D2.felt('f1', F[0], 2, 6), D2.felt('f2', F[1], 2, 6), D2.juks('j1', J[0])], dep:5, land:{mode:'near', port:null, when:'days', days:N}});
  R.chk = plan2Check(o); R.cap = Math.round(capHold()); R.landVal = (PHONE.page('drift').match(/>Levering<\/span><span class="dr-rv">([^<]*)/) || [])[1] || null; const err = await D2.make(o); if (err) return {err, chk:R.chk}; o.on = true;
  // ('open': a way round a shallow on the way is a promise the closed loop never lets answer, and she then lay still through day 4 once the
  // line's new curve had moved the day's hours, ST1 30.11.2026; the game's own catch-up waits for it, sailWaiting. As driftsplan3test F)
  const L = await D2.run(4 * 1440, 'open', 'M'); R.run = KY.sum(L, o); R.outs = KY.outs(L);
  // where she lay each night at 01:00
  R.nights = [0, 1, 2, 3].map(d => { const e = L.ev.filter(x => { const [dd, hh] = x[0].split(' '); return +dd.slice(1) < d + 2 || (+dd.slice(1) === d + 2 && hh <= '01:00'); }).pop(); return e ? e[0] + ' ' + e[1] : null; });
  return R; }"""

# ---- the drawer over the 3D sea (with 3D drawn): the plan page at Bodø in each format
SHOT = r"""async () => { const {M} = await KY.town(67.285, 14.38, 5); S.t = D2.T0 + 9 * 60; D2.gear('line', 4); S.ops = null; KY.act('p2-new'); const o = S.ops; KY.act('p2-g3', {g:'line'});
  await KY.ring(o, M.p); TAB.held = false; return {home:o.home, ring:!!o.ring, q:{...S.boat.pos}}; }"""
# the tile's 3D statics in (as vectest READY)
READY = """(q) => { const v = G3._debug.vec, tx = Math.floor(q.x / 50), ty = Math.floor(q.y / 50); return !vecHas(tx, ty) || (v.statics.some(s => s.k === tx + ':' + ty) && v.chunks > 15); }"""


async def towns(pg, names):
    for nm, la, lo in TOWNS:
        if names and nm not in names: continue
        print('== ' + nm)
        try: r = await pg.evaluate(TOWN, [nm, la, lo, 11 + len(nm)])
        except Exception as e: print('FEIL', nm + ': the plan page and the town\'s run threw:', str(e).split('\n')[0][:300]); continue
        print('  mottak', r['M'], 'vec', r['vec'])
        for kind, days, soak in (('line', 1, (7.5, 11)), ('garn', 2, (23.5, 28))):
            X = r.get(kind) or {}; st = X.get('start') or {}
            print(ok(X.get('ring') and st.get('on') and not st.get('err')), nm + ': %s, the plan made from the page (a ring by %s, %s) is made and starts from port' % (kind, r['M'][1], kind), [X.get('ring'), st.get('err'), (st.get('chk') or {}).get('errors')])
            if not st.get('on'): continue
            B = X['run']; print('  %s (hjem %s, mottak %s, søk %s):' % (kind, X.get('home'), X.get('plant'), X.get('last'))); [print('    ', d) for d in B['days'][:3]]; [print('    ', e) for e in B['ev'][:30]]
            print('    redskap', [(g['set'], g['haul'], g['soak'], g['kg']) for g in B['gear']], 'midt fra ringens midte', X.get('mids'), 'r', X.get('r')); print('    stats', B['stats'], 'fin', B['fin'])
            hauls = [g for g in B['gear'] if g['haul']]; land = [d for d in B['stats'] if d[1] > 0]
            print(ok(X.get('sok', 0) >= 1 and B['gear'] and all(m <= X['r'] + 0.05 for m in X['mids'])), nm + ': %s, the search with the echo sounder before the gear went out, and every string with its middle in the ring' % kind, [X.get('sok'), X.get('mids')])
            print(ok(hauls and all(soak[0] <= g['soak'] <= soak[1] for g in hauls) and land and B['ops']['on'] and not B['ops']['stop'] and sum(X['outs'].values()) <= days), nm + ': %s, %d day(s) closed: set, hauled after the soak, landed, and the plan still on; out once a day' % (kind, days), [[g['soak'] for g in hauls], [d[:2] for d in land], X.get('outs'), B['ops'].get('stop')])
        for k in ('P', 'PA'):
            P = r.get(k) or {}
            if P.get('none'): print('HOPP', nm + ': ingen fiskeplass i dag der hun kan ankre'); continue
            print('  pause ' + k + ':', P)
            print(ok((P['anch'] if P['spot'] == 'ok' else (not P['anch'] and P['drift'] == P['spot'])) and P['says'] and ('ankers' in P['says'] if P['anch'] else 'driver' in P['says'])), nm + ': Pause at sea (' + str(P['depth']) + ' m, ' + str(P.get('st')) + '): ' + ('she anchors where she is' if P['anch'] else 'she drifts and the page says why'), P.get('says'))
            print(ok(P['after']['on'] and not P['after']['anch'] and P['after']['gone'] is not None), nm + ': Start after the pause: she goes on' + (' and the anchor comes up when she goes' if P['anch'] else ''), P['after'])

async def real(pg, names):
    if not names or 'G' in names:
        print('== G: garn ved Ålesund med ett felt i Borgundfjorden (stengt 1.3.-31.5.), fra 27.2. og fra 27.5. i åtte døgn, torskekvoten nesten brukt, været som det kommer, lukket')
        r = await pg.evaluate(REAL_G); print('  ', json.dumps({k: r.get(k) for k in ('err', 'M', 'd', 'why', 'push1', 'closed', 'old', 'push2', 'quota', 'wait', 'push3', 'wall', 'stats', 'fin', 'wx')}, ensure_ascii=False)[:3000])
        if r.get('err'): print('FEIL G:', r['err'])
        else:
            [print('    ', x) for x in r['gear']]; [print('    ', x) for x in r['log']]
            c, u = r['closed'], r['old']; inne = lambda x: x['on'] and not x['stop'] and x['k'] == 'closed' and (x['open'] or '').startswith('2028-06-01') and '1.6.' in x['no'] and 'Borgundfjorden' in x['no'] and x['port'] == r['M'][0] and not x['sets'] and x['nets'] == 12 and x['kg'] == 0
            print(ok(len(r['set1']) == 2 and inne(c) and 'døgn på klokka' in c['no']), 'G from 27 February: both strings fished, and on 1 March, when Borgundfjorden closes for three months, all the nets are aboard, the fish is landed and the plan waits at home with the reason and the date, on her own clock too', [r['set1'], c])
            print(ok(inne(u)), 'G a save from before with both strings left in the sea when it closed: hauled and landed, and then the same wait', u)
            print(ok(any(p[0].startswith('ops-') and p[1].startswith('2028-03-01') and 'venter ved kai' in p[2] and '1.6.' in p[2] for p in r['push1']) and not any('stopp' in p[2] for p in r['push1'] + r['push2'])), 'G push: «venter ved kai» for 1 March with the date it goes on, while the app is away the day before, and never that it stops', [r['push1'], r['push2']])
            w = r.get('wait') or {}
            print(ok(w.get('k') == 'closed' and (w.get('open') or '').startswith('2028-06-01') and '1.6.' in (w.get('no') or '')), 'G from 27 May: Borgundfjorden opens on 1 June, within the month: the plan waits and says until when', w)
            print(ok(any(p[0].startswith('p2-closed') and p[1].startswith('2028-06-01') and 'åpent igjen' in p[2] for p in r['push3']) and not any(p[0].startswith('p2-closed') and p[1] < '2028-06-01' for p in r['push3'])), 'G push: «Feltet er åpent igjen» on 1 June, not the next day the plan looks again', r['push3'])
            g1 = [g for g in r['gear'] if g[4] == 'g1']; hauled = [g for g in r['gear'] if g[1] is not None]
            print(ok(g1 and all(g[0] >= '06-01' for g in g1) and hauled and all(23.9 <= g[1] <= 27 for g in hauled)), 'G nothing set in Borgundfjorden before 1 June, then both fields set, and the nets hauled after 24-27 h', [g[:3] for g in r['gear']])
            print(ok(r['sum']['conf'] > 0 or r['fin']['conf'] > 0), 'G the cod over the open group\'s quota is confiscated at the landing and counted in the plan\'s statistics', [r['sum'].get('conf'), r['fin']])
            print(ok(r['fin']['on'] and not r['fin']['stop'] and sum(r['wall']) < 30000), 'G eight days closed (playMinutes) in under 30 s, and the plan still on', [r['wall'], r['fin']])
    if not names or 'T' in names:
        print('== T: teiner ved Bodø, 10 + 10 ved 48 t på den nye hurtigsjarken, mannskapet alene, første døgn åpent og tre døgn lukket')
        r = await pg.evaluate(REAL_T); print('  ', json.dumps(r, ensure_ascii=False)[:2000])
        if r.get('err'): print('FEIL T:', r['err'])
        else:
            hauls = [g for g in r['gear'] if g[1] is not None]; lost = [g for g in r['gear'] if g[2] == 'tapt' and g[1] is None]
            print(ok(len(r['sets']) == 2 and any(p[0].startswith('gear-') for p in r['push'])), 'T two strings in the sea after day 1, and push tells when they have soaked', [r['sets'], r['push'][:3]])
            print(ok(len(hauls) + len(lost) >= 2 and hauls and all(48.0 - 0.05 <= g[1] <= 54 for g in hauls)), 'T the pots are hauled after 48 h (a string lost in the weather is not), three days closed', [r['gear'], r['wall_ms']])
            print(ok(r['fin']['on'] and not r['fin']['stop'] and r['stats'] and sum(x[1] for x in r['stats']) > 0), 'T landed, and the plan still on after four days', [r['stats'], r['fin']])
    if not names or 'M' in names:
        print('== M: flerdøgnstur fra Hammerfest på sjarken med køyer, deg og én i mannskapet, tre døgn per tur, levering hvert 3. døgn')
        r = await pg.evaluate(REAL_M, 3)
        if r.get('err'): print('FEIL M:', r['err'], r.get('chk'))
        else:
            R = r['run']; [print('    ', d) for d in R['days']]; [print('    ', e) for e in R['ev'][:50]]; print('    netter', r['nights']); print('    stats', R['stats'], 'fin', R['fin']); print('    logg', R['log'][:8], R['msgs'][:4])
            hm = [e for e in r['run']['ev'] if e[1].startswith('fish:unmooring@' + r['home'][0])]
            print(ok(r['chk']['ok'] and len(hm) <= 1 and r['nights'][2] and '@' + r['home'][0] in r['nights'][2]), 'M a trip of three days: home only on the last night, out from home once (she started at the plant)', [[e[0] for e in hm], r['nights']])
            print(ok(r['nights'][0] and r['nights'][1] and '@' + r['home'][0] not in r['nights'][0] and '@' + r['home'][0] not in r['nights'][1]), 'M the first two nights of the trip are out (at anchor or a quay out there), not at home (' + r['home'][1] + ')', r['nights'])
            print(ok(len(R['stats']) >= 4 and R['stats'][2][1] > 0 and not any(x[1] > 0 for x in R['stats'][:2]) and R['stats'][3][1] == 0 and R['ops']['on'] and not R['ops']['stop']), 'M the catch is landed on the trip\'s third and last day, before home, not on day 1, nor on day 4, the next trip\'s first (Levering every third day; Jonas 08.11.2026: A), and the plan is still on', [R['stats'], R['ops']['stop']])

    if not names or 'M2' in names:
        print('== M2: den samme flerdøgnsturen med levering hvert 2. døgn (valg 14 A: turens siste dag, og hvert 2. døgn fra turens første)')
        r = await pg.evaluate(REAL_M, 2)
        if r.get('err'): print('FEIL M2:', r['err'], r.get('chk'))
        else:
            R = r['run']; [print('    ', d) for d in R['days']]; print('    netter', r['nights']); print('    stats', R['stats'], 'fin', R['fin'])
            st = R['stats']; got = [i + 1 for i, x in enumerate(st) if x[1] > 0]
            print(ok(len(st) >= 4 and got == [2, 3] and st[1][1] < 0.8 * r['cap'] and R['ops']['on'] and not R['ops']['stop']), 'M2 levering hvert 2. døgn på en tur på 3: levert dag 2 (lasten under 80 %, så etter regelen, ikke full last) og dag 3 (turens siste), ikke dag 1 eller 4 (Jonas 08.11.2026, valg 14: A)', [got, st, r['cap']])
            # (the Levering row went with Driftsplan 3's page, DP3-3: the engine's landing rule is what M2 checks)
            print(ok(r['nights'][1] and '@' + r['home'][0] not in r['nights'][1] and r['nights'][2] and '@' + r['home'][0] in r['nights'][2]), 'M2 leveringen dag 2 avslutter ikke turen: natta ute, hjem dag 3', r['nights'])

async def shots(p):
    # (with 3D drawn, as Jonas sees it: the drawer over the sea; not in run.py, run alone)
    for fmt, (w, h) in (('staaende', (800, 1280)), ('liggende', (1280, 800)), ('telefon', (384, 853))):
        b = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        ctx = await b.new_context(viewport={'width': w, 'height': h}, has_touch=True, is_mobile=fmt != 'liggende'); pg = await ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg, GAME_TUT + '#notut'); await pg.evaluate(D2); await pg.evaluate(KY)
        r = await pg.evaluate(SHOT)
        try: await pg.wait_for_function(READY, arg=r['q'], timeout=240000)
        except Exception as e: print('  3D-flisa kom ikke inn:', str(e)[:120])
        await pg.evaluate("PHONE.close && PHONE.close(); DOCK.open('drift')")
        await pg.wait_for_timeout(8000)
        f = os.path.join(OUT, 'driftsplan2kyst-3d-' + fmt + '.png'); await pg.screenshot(path=f, timeout=300000)
        info = await pg.evaluate("(() => { const d = document.getElementById('drawer'); return {drawer:!!d && !d.hidden && Math.round(d.getBoundingClientRect().height), page:DOCK.page, three:!document.body.classList.contains('no3d') && typeof G3 !== 'undefined' && !!G3._debug, w:innerWidth, sx:document.documentElement.scrollWidth > innerWidth + 1}; })()")
        print(ok(info['drawer'] and info['three'] and not info['sx'] and not errs), '3d ' + fmt + ': the plan drawer over the 3D sea', r, info, f, errs[:2])
        await b.close()


async def main():
    names = [a for a in sys.argv[1:]]
    if not os.path.exists(os.path.join(ROOT, 'tools', 'map', 'out', 'game', 'manifest.json')):
        print('HOPP driftsplan2kyst: trenger hele kysten i bygget (python3 tools/map/release.py && python3 tools/map/game.py, så bygg)'); return
    if not os.environ.get('KYST_VEC_BUILT') and os.environ['KYST_DIST'].rstrip('/').endswith('dist-vec') and not os.environ.get('KYST_NOBUILD'):
        r = subprocess.run(['node', 'build.mjs'], cwd=ROOT, env=dict(os.environ, KYST_VEC='1'), capture_output=True, text=True)
        if r.returncode: print('FEIL dist-vec/ bygges med vec-pakkene', r.stderr[-200:]); return
    async with async_playwright() as p:
        if names == ['3d']: await shots(p); return
        b = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        pg = await (await b.new_context(viewport={'width': 1100, 'height': 800})).new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        try: await boot(pg)
        except Exception as e: print('FEIL boot:', str(e)[:200], 'sidefeil:', errs[:5]); raise
        await pg.evaluate(D2); await pg.evaluate(KY)
        await pg.evaluate("lifeDay = () => {}; lifeInjury = () => {};")
        tn = [n for n in names if n in [t[0] for t in TOWNS]]; rn = [n for n in names if n in ('G', 'T', 'M', 'M2')]
        if not names or tn: await towns(pg, tn)
        if not names or rn: await real(pg, rn)
        print('sidefeil:', errs[:5])
        await b.close()
if __name__ == '__main__': asyncio.run(main())
