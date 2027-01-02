// ===== Driftsplan 2, part 2: the engine (26.10.2026, docs/planer/driftsplan-2/02-design.md chapter 2). It follows the day that planDay
// (06g-plan2.js) reckoned: one step at a time (o.run = {day, i, trip, wait}), and when a step cannot go, it WAITS with a reason and an
// hour to try again, never «three failures and stop». A trip is the steps from where she lies to the next port call, sailed on the legs
// kept when the plan was made (plan2Make: the plant, the anchorages, every leg between home, the plant, the places and each place's
// shelter port, found with leiaRoute and checked with the sailing's own groundCheck). Nothing here searches while the plan runs, so the
// day plays the same with the game closed (catchUp) as open. The gates are in 05-vessels.js (plan2Step, plan2Landed, plan2Wx) and 04-crew.js, 07-harbours.js.
const P2_PORTCALL = {lever:1, agn:1, hjem:1, hvile:1};
function plan2Key(o){ return JSON.stringify([o.home, !!o.anchor, o.rig, o.places.map(q => [q.k, +q.x.toFixed(3), +q.y.toFixed(3)]), o.rhythm, o.land ? [o.land.mode, o.land.port] : null, S.boat.type]); }
const plan2Made = o => !!(o && o.made && o.made.key === plan2Key(o));
// where she lies, as a place of the plan
function plan2Here(o){
  const b = S.boat;
  if (b.status === 'port' || b.status === 'unmooring'){ const pt = portById(b.port); return {p:{x:pt.p.x, y:pt.p.y}, port:b.port}; }
  if (o.homeA && dist(b.pos, o.homeA) < 0.4) return {p:o.homeA, port:null};
  if (o.restA && dist(b.pos, o.restA) < 0.4) return {p:o.restA, port:null};
  // (Driftsplan 3: at a field's fixed point, where the search's pattern ends, the kept legs go from the point itself, DP3-2)
  if (o.v === DRV3) for (const q of o.places) if (dist(b.pos, q) < 0.05) return {p:{x:q.x, y:q.y}, port:null};
  return {p:{x:b.pos.x, y:b.pos.y}, port:null};
}
// a kept leg, checked point by point with the check the boat sails by (groundCheck): true when she can sail it without a way round
// (as groundCheck, 01-world.js, but at the lowest water of the coming fortnight, so a leg that is safe when the plan is made is safe at low tide too)
let P2_TLMIN = {t:-1e9, v:0};
function plan2TideMin(){ if (S.t - P2_TLMIN.t < 1440) return P2_TLMIN.v; let v = Infinity; for (let k = 0; k < 15 * 24; k++) v = Math.min(v, tideCD(S.t / 60 + k)); P2_TLMIN = {t:S.t, v}; return v; }
function plan2LegOk(o, a, ap, b, bp){
  if (drCK(a, ap) === drCK(b, bp) || dist(a, b) < 0.005) return true;   // (no way to sail: home is the plant, H2c)
  const L = o.legs[drLK(a, ap, b, bp)]; if (!L || L.none) return false;
  // (Autonav 2.0: the kept leg is how far it is and that there is a way, and each trip is searched for its own hour before she casts off, 17d-styr.js styrFirst: round what is dry
  // then, or she waits for the tide. Found at today's water, a leg between Forsøl and its rorbu with 1.4 m at the fortnight's lowest had the whole plan refused; steg 146, 02.01.2027)
  if (planOn()) return true;
  const pts = [a].concat((L.w || []).map(q => ({x:q[0], y:q[1]})), [b]), tl = plan2TideMin();
  for (let i = 1; i < pts.length; i++){ const p0 = pts[i - 1], p1 = pts[i], d = dist(p0, p1), n = Math.max(1, Math.ceil(d / 0.005));
    for (let j = 1; j <= n; j++){ const p = {x:p0.x + (p1.x - p0.x) * j / n, y:p0.y + (p1.y - p0.y) * j / n}; try { if (inHarbour(p)){ if (((j & 3) === 0 || j === n) && depthShort(p, BOAT.draft - tl)) return false; continue; } if (isLand(p) || ((j & 3) === 0 || j === n) && depthF(p) + tl < BOAT.draft) return false; } catch (e){ return false; } } }
  return true;
}
// ---- is the plan being made? o.building is saved with the state, so a page closed or reloaded while a plan was being made came back
// with it on and nothing to clear it: «Lager planen …» for good, the place and the gear locked and the engine skipping the plan (feedback
// 220, 21.11.2026). A build counts only while this page runs it (P2MAKING, not saved) and not past P2MAKE_MAX ms, a map or route fetch
// that never answers; else the flag goes
const P2MAKING = new WeakMap(), P2MAKE_MAX = 180000;
function plan2Building(o){
  if (!o || !o.building) return false;
  const m = P2MAKING.get(o); if (m && Date.now() - m.t < P2MAKE_MAX) return true;
  P2MAKING.delete(o); o.building = false; return false;
}
// ---- making the plan: the plant, the anchorages, the legs and the shelter ports. Async; cb(err) when done
// The plan is made over many searches and map fetches, and S and BOAT are the followed boat's again after each: with another boat chosen on
// the way, or a plan made by the engine for a boat of the company, the rest of it read the wrong boat's gear, crew and draught, and could
// re-rig her (Driftsplan 4 D4-1b no. 6, 31.12.2026). So it is written as a generator, and every slice of it is run bound to the plan's own
// boat (p2Bound); cb too. A boat that is gone meanwhile (sold, or the game begun anew) gets no more of it and no answer: the vessel herself
// is asked for, not her id, which the next boat bought can take
function p2Bound(vid, it){ const her = () => (S.fleet || []).find(v => v.id === vid) || null, v0 = her(); return new Promise((res, rej) => { const step = (k, v) => { if (her() !== v0){ res(); return; } let r; try { r = p2On(vid, () => it[k](v)); } catch (e){ rej(e); return; } if (r.done) res(r.value); else Promise.resolve(r.value).then(x => step('next', x), e => step('throw', e)); }; step('next'); }); }
function plan2Make(o, cb){ return p2Bound(S.cur, plan2MakeG(o, cb)); }
function* plan2MakeG(o, cb){
  const vid = S.cur, key = plan2Key(o), tok = {t:Date.now()}; o.building = true; o.err = null; P2MAKING.set(o, tok);
  // (a build given up by plan2Building that answers late, after a phone that slept, does nothing more: no made or err and no cb, so a
  // newer build is not stopped or started twice; it stops at the next await, the control 21.11.2026)
  const own = () => P2MAKING.get(o) === tok, done = () => { P2MAKING.delete(o); o.building = false; };
  try {
    const C = plan2Check(o); if (!C.ok) throw C.errors[0];
    const P = o.places, mid = {x:P.reduce((a, q) => a + q.x, 0) / P.length, y:P.reduce((a, q) => a + q.y, 0) / P.length}, home = portById(o.home), big = (BOAT.len || 0) >= DRP.bigLen;
    if (home && home.rorbu && !siteFits(S.boat.type, home.id)){ const w = siteWhy(S.boat.type, home.id); throw gL(w[0] + ' Velg mottaket eller en havneplass som hjem.', w[1] + ' Choose the plant or a harbour berth as home.'); }   // (SITE_MAXLEN, SITE_SILL, 07-harbours.js)
    try { yield mapNeed(mid, 14); yield mapNeed(home.p, 6); for (const q of P) yield mapNeed(q, p2Sno(o) ? 6 + DRP2.sno.row * Math.ceil(q.n / DRP2.sno.cols) + DRP2.sno.cols * DRP2.sno.col / 2 : 2); } catch (e){}
    if (!own()) return;
    // (the snow crab's strings, H3c: their room checked again now the map round them is in)
    if (p2Sno(o)){ P2SNO_FIT.clear(); const C2 = plan2Check(o); if (!C2.ok) throw C2.errors[0]; }
    // the plant: the chosen one, or of the three nearest the grounds the one reached soonest from the nearest place
    const first = P.slice().sort((x, y) => dist(x, mid) - dist(y, mid))[0];
    if (o.land && o.land.mode === 'port' && p2PlantOk(portById(o.land.port))) o.M = o.land.port;
    else {
      const near = p2Plants().map(q => ({q, d:dist(q.p, mid)})).sort((x, y) => x.d - y.d).slice(0, 3).map(x => x.q);   // (an ocean vessel: the plants whose quay takes her, H2c)
      if (!near.length) throw gL('Fant ikke noe fiskemottak.', 'Found no fish plant.');
      let M = null, mh = 1e9;
      for (const q of near){ const k = drLK(first, null, q.p, q.id); if (!o.legs[k] || o.legs[k].none){ let r = null; try { r = yield drRoute(vid, first, q.p, null, q.id); } catch (e){} drLegPut(o, k, r, first, q.p); }
        const L = o.legs[k]; if (L && !L.none && L.d < mh){ mh = L.d; M = q; } }
      if (!own()) return;
      if (!M) throw gL('Fant ingen vei fra plassene til et fiskemottak.', 'Found no way from the places to a fish plant.');
      o.M = M.id;
    }
    o.homeA = null; o.restA = null;
    if (o.anchor && big){ const a = driftAnchorage(o.home); if (!a) throw gL('Fant ingen ankerplass nær ' + home.name + '.', 'Found no anchorage near ' + home.name + '.'); o.homeA = {x:a.x, y:a.y}; }
    if (o.rhythm === 'multi' && big){ const np = nearestPort(mid); try { yield mapNeed(np.p, 14); } catch (e){} if (!own()) return; const a = driftAnchorage(np.id); if (a) o.restA = {x:a.x, y:a.y}; }
    // the shelter port of each place: the nearest quays that are not rorbuer (the first with a way to it is kept in o.ly)
    o.ly = {}; const lyC = {};
    // (an ocean vessel has none: over her limits she lies to where she is, 05-vessels.js lieTo, H2c)
    for (const q of P) lyC[q.id] = BOAT.cls === 'hav' ? [] : PORTS.filter(p => !p.rorbu).map(p => ({p, d:dist(p.p, q)})).sort((x, y) => x.d - y.d).slice(0, 2).map(x => x.p);
    // the legs: from home and the plant to each place and back, between the places, home from the plant, and each place to its shelter
    const ks = P.map(q => q.id), ends = ['H', 'M'].concat(o.homeA ? ['Q'] : [], o.restA ? ['A'] : []), pairs = [];
    const add = (x, y) => { const a = plan2P(o, x), b = plan2P(o, y), ap = plan2Port(o, x), bp = plan2Port(o, y); if (!a || !b) return; const L = drLeg(o, a, ap, b, bp), k = drLK(a, ap, b, bp);
      if (!L) pairs.push({a, ap, b, bp}); else if (!o.legs[k] && L.d > 0) o.legs[k] = {w:[], d:Math.round(L.d * 1000) / 1000, t:S.t}; };
    for (const k of ks){ for (const e of ends){ add(e, k); add(k, e); } for (const j of ks) if (j !== k) add(k, j); for (const p of lyC[k]){ const a = plan2P(o, k); const L = drLeg(o, a, null, p.p, p.id), kk = drLK(a, null, p.p, p.id); if (!L) pairs.push({a, ap:null, b:p.p, bp:p.id}); else if (!o.legs[kk]) o.legs[kk] = {w:[], d:Math.round(L.d * 1000) / 1000, t:S.t}; } }
    add('M', 'H'); add('H', 'M'); if (o.homeA){ add('M', 'Q'); add('Q', 'M'); add('Q', 'H'); add('H', 'Q'); }
    // from where she lies as the plan is made, when that is not its home or its plant (Driftsplan 3 picks the home itself, and the player
    // starts the plan where the boat is): the way to each place, the home and the plant. Before, the first trip asked for its way when
    // it was to leave, the next morning, most often with the game closed, and the time away is played in with no pause long enough for
    // a way to be found on a phone (drWaiting): she lay at the quay with «Finner veien …» for as long as the player was away (Adrian
    // 24.11.2026: «Sto på i en dag på ordentlig. Han gikk ikke ut å fiska en gang»; tilbakemeldingene 367, 398). A way not found here
    // is no error: the trip asks again as before
    if (vid === S.cur){ const hr = plan2Here(o), hp = hr.port || null;
      if (hp !== o.home && hp !== o.M) for (const y of ks.concat(['H', 'M'])){ const b2 = plan2P(o, y), bp = plan2Port(o, y); if (b2 && !drLeg(o, hr.p, hp, b2, bp)) pairs.push({a:{x:hr.p.x, y:hr.p.y}, ap:hp, b:b2, bp}); } }
    drLegsStale(o); yield drFetch(o, pairs, vid);
    const left = pairs.filter(q => !o.legs[drLK(q.a, q.ap, q.b, q.bp)]); if (left.length) yield drFetch(o, left, vid);
    if (!own()) return;
    for (const q of P){ const a = plan2P(o, q.id); o.ly[q.id] = (lyC[q.id].find(p => plan2LegOk(o, a, null, p.p, p.id)) || {id:null}).id; }
    // every leg the day can use must be there and sailable: a place without one is refused now, not out at sea
    const nmOf = k => k === 'H' || k === 'Q' ? home.name : k === 'M' ? (portById(o.M) || {}).name : k === 'A' ? gL('ankerplassen', 'the anchorage') : (() => { const i = P.findIndex(q => q.id === k), q = P[i]; return (q && q.k === 'juks' ? gL('juksplass ', 'jig place ') : gL('felt ', 'field ')) + (q ? P.filter(x => x.k === q.k).indexOf(q) + 1 : '?'); })();
    const bad = (x, y) => { const a = plan2P(o, x), b = plan2P(o, y); if (!a || !b) return null; const L = drLeg(o, a, plan2Port(o, x), b, plan2Port(o, y)); if (!L) return gL('Fant ingen vei mellom ' + nmOf(x) + ' og ' + nmOf(y) + '. Flytt plassen litt.', 'Found no way between ' + nmOf(x) + ' and ' + nmOf(y) + '. Move the place a little.'); if (!plan2LegOk(o, a, plan2Port(o, x), b, plan2Port(o, y))) return gL('Leia mellom ' + nmOf(x) + ' og ' + nmOf(y) + ' går over grunt vann. Flytt plassen litt.', 'The way between ' + nmOf(x) + ' and ' + nmOf(y) + ' crosses shallow water. Move the place a little.'); return null; };
    for (const k of ks){ for (const e of ends){ const w = bad(e, k) || bad(k, e); if (w) throw w; } for (const j of ks) if (j !== k){ const w = bad(k, j); if (w) throw w; } }
    { const w = bad('M', 'H') || bad('H', 'M'); if (w) throw w; }
    o.made = {key, t:S.t}; o.err = null; done(); if (cb) cb(null);
  } catch (e){ if (!own()) return; o.err = typeof e === 'string' ? e : String(e && e.message || e); o.made = null; done(); console.warn('plan2Make', vid, o.err); if (cb) cb(o.err); }
}
// ---- what the plan says, waits for and stops at
// (who says it: the skipper you named, the ocean vessel's own skipper of the teams (H2c), or the plan)
const p2SkName = () => { if (meAboard()) return null; const sk = crewSkipper(); return sk ? sk.name : p2Lag() ? gL('Skipperen', 'The skipper') : null; };
const plan2Say = (o, no, en) => { msg(p2SkName() || gL('Driftsplan', 'Operations plan'), no, en); };
// steg 162 (V-C: «planen sier fra i dagsmeldingen når den fisker tilsiktet over kvoten»): the plan's word once a day for each species it
// sets or fishes on purpose over the quota (05-vessels.js addCatch, 10-gear.js finishSet), not only in the report at the landing
function plan2TiSay(sps){
  // (S.ops as it is, not plan2Ops(): that switches an older plan off, and a word must change nothing)
  const o = S.ops; if (!o || !o.on || !sps || !sps.length) return;
  const d = gDate(S.t / 60).toISOString().slice(0, 10), D = o.tiDay && o.tiDay.d === d ? o.tiDay : (o.tiDay = {d, sp:[]}), nw = sps.filter(sp => !D.sp.includes(sp));
  if (!nw.length) return; D.sp.push(...nw); const w = tiWarn(nw);
  plan2Say(o, w[0] + ' Planen fisker videre der. Vil du unngå det, flytter du feltene eller bytter redskap.', w[1] + ' The plan fishes on there. To avoid it, move the fields or change the gear.');
}
// a set or haul the boat could not do at the place (05-vessels.js, the waypoint's act refused: no buoy set, no bait, a hauler missing): said once, kept for the page, and the day goes on
function plan2ActWhy(w, why){ const o = plan2Ops(); if (!o || !o.run) return; const what = w.act && w.act.only === 'set' ? ['sette', 'set'] : ['trekke', 'haul']; if (o.run.fail && o.run.fail.no === why[0]) return; o.run.fail = {t:S.t, no:why[0], en:why[1] || why[0]}; plan2Say(o, 'Kunne ikke ' + what[0] + ' redskapet: ' + why[0], 'Could not ' + what[1] + ' the gear: ' + (why[1] || why[0])); plan2Note(o, 'fail', what[1], 'Kunne ikke ' + what[0] + ' redskapet: ' + why[0], 'Could not ' + what[1] + ' the gear: ' + (why[1] || why[0])); }
// the trip she is on cut short where she is (the page's «Hent redskapet» at sea): the boat stops, and the engine lays the day again from here
function plan2Abort(o){ const b = S.boat; if (!S.plan || !S.plan.ops) return; if (b.gop) gopAbort('return'); if (b.status === 'fishing') endFishing('move'); S.plan = null; if (b.status !== 'port'){ b.status = 'idle'; b.v = 0; } if (o && o.run) o.run.trip = null; }
// (open: the hour the wait really ends, when it is later than until, the next look at it: a field closed by the rules is looked at
// again each day but opens on its date, and the push says «Feltet er åpent igjen» then, not tomorrow; Ø12 07.11.2026)
function plan2Wait(o, k, no, en, until, open){
  const r = o.run || (o.run = {day:null, i:0, trip:null, wait:null});
  if (!r.wait || r.wait.k !== k){ r.wait = {k, t:S.t, no, en, until, open:open == null ? null : open}; if (!P2LOG.quiet.includes(k)){ plan2Say(o, no, en); plan2Note(o, 'wait', k, no, en); } }
  else { r.wait.no = no; r.wait.en = en; r.wait.until = until; r.wait.open = open == null ? null : open; }
  o.hold = until == null ? 0 : until;
}
function plan2Stop(o, k, no, en, fix){
  o.on = false; o.stop = {t:S.t, k, no, en, fix:fix || null}; if (o.run) o.run.wait = null;
  msg(gL('Driftsplan', 'Operations plan'), 'Driftsplanen for «' + S.boatName + '» har stoppet: ' + no, 'The plan for «' + S.boatName + '» has stopped: ' + en);
  plan2Note(o, 'stop', k, no, en);
  if (hooks.onOpsStop) hooks.onOpsStop(S.cur, k, no, en);
}
// ---- the plan's own log (#539; 9 of 22 reports on the plan said it stopped or stood still without them seeing why, and only the last
// stop was kept): stops, the waits it speaks of, takeovers, what it could not do, Start, Pause, «Gi tilbake», and a state it has stood
// silent in for stallH hours. The last `max` in the save (o.log) for the page and the feedback, each sent through hooks.onPlanEv (the
// usage events, with consent); o.dag counts the day's minutes by state and goes out as plan_day when the date turns (o.blk: the state now
// and since when)
const P2LOG = {max:20, stallH:3, quiet:['dep', 'rest', 'make', 'route', 'jobs', 'open'], stall:['held', 'hove', 'mob', 'land', 'w:make', 'w:route'], brief:8};
const P2STALL = {held:['du har tatt over båten', 'you have taken the boat over'], hove:['båten ligger bi i uværet', 'she is lying to in the storm'], mob:['mann over bord', 'man overboard'],
  land:['båten venter i lossekøen', 'she waits in the landing queue'], 'w:make':['planen blir ikke ferdig laget', 'the plan is not finished being made'], 'w:route':['planen finner ikke veien', 'the plan does not find the way'],
  shelter:['båten venter på en vei i ly', 'she waits for a way to shelter'], landing:['lossingen blir ikke ferdig', 'the landing does not finish'], shift:['forhalingen blir ikke ferdig', 'the shift along the quay does not finish'],
  busy:['arbeidet på kaia blir ikke ferdig', 'the work at the quay does not finish'], route:['båten har en rute som ikke er planens', 'she has a route that is not the plan\'s']};
const P2STATUS = {adrift:['er tom for drivstoff', 'out of fuel'], aground:['står på grunn', 'aground'], engine:['har motorstopp', 'with a stopped engine'], sailing:['seiler', 'sailing'], fishing:['fisker', 'fishing'],
  tow:['er på slep', 'under tow'], ptow:['er på slep', 'under tow'], unmooring:['kaster loss', 'casting off']};
const plan2Ev = (k, d) => { if (hooks.onPlanEv) try { hooks.onPlanEv(k, d); } catch (e){} };
function plan2Note(o, kind, k, no, en){
  if (!o) return null;
  if ((kind === 'start' || kind === 'pause' || kind === 'stop') && typeof DSB_ERRTRAP !== 'undefined') DSB_ERRTRAP.spor(kind === 'start' ? 'plan-lagt' : 'plan-avbrutt');   // (steg 260 FS3)
  const b = S.boat, p = b && b.pos, H = S.t / 60, r1 = v => Math.round(v * 10) / 10;
  let hs = null, w = null; try { if (p){ hs = r1(hsAt(p, H)); w = r1(windAt(H, p)); } } catch (e){}
  const e = {t:Math.round(S.t), kind, k:k == null ? null : String(k), no:String(no || ''), en:String(en || no || ''), x:p ? r1(p.x) : null, y:p ? r1(p.y) : null, st:b ? b.status : null, e:Math.round(S.energy || 0), hs, w};
  const L = Array.isArray(o.log) ? o.log : (o.log = []); L.push(e); while (L.length > P2LOG.max) L.shift();
  let gear = null; try { gear = p2Kind(o) || 'juks'; } catch (x){}
  plan2Ev(kind === 'wait' ? 'plan_wait' : 'plan_stop', {kind, k:e.k, t:e.t, st:e.st, e:e.e, hs, w, x:p ? Math.round(p.x / 10) * 10 : null, y:p ? Math.round(p.y / 10) * 10 : null, gear, boat:b ? b.type : null, v:o.v || null, no:e.no.slice(0, 160)});
  return e;
}
// the plan's state this minute (plan2Minute) into the day's minutes and the silent-state watch
const P2_BLKL = new WeakMap();   // (o.blk: the last minute of the wait; not in the save)
function plan2Tick(o, H, s){
  const d = gDate(H).toISOString().slice(0, 10);
  if (o.dag && o.dag.d !== d){ plan2DayEv(o, o.dag); o.dag = null; }
  const D = o.dag || (o.dag = {d, m:{}}); D.m[s] = (D.m[s] || 0) + 1;
  // (the minute it tries again, 'act', does not begin a wait anew: «Finner veien …» every ten minutes for days never got to the three hours
  // the word is said after, D4-1b no. 5)
  if (s === 'act' && o.blk && /^w:/.test(o.blk.s) && P2LOG.stall.includes(o.blk.s) && S.t - (P2_BLKL.get(o.blk) || o.blk.t) <= 1) return;
  const B = o.blk && o.blk.s === s ? o.blk : (o.blk = {s, t:S.t, said:false}); if (/^w:/.test(s)) P2_BLKL.set(B, S.t);
  if (B.said || !(s.startsWith('g:') || P2LOG.stall.includes(s)) || S.t - B.t < P2LOG.stallH * 60) return;
  if (s === 'g:landing' && p2Hav() && S.boat.land && S.t <= S.boat.land.until) return;   // (an ocean trip's fish takes longer than that to land: no word while it goes as reckoned)
  B.said = true; const st = s.startsWith('g:st:') ? s.slice(5) : null, sw = P2STATUS[st] || [st, st], why = st ? ['båten ' + sw[0], 'she is ' + sw[1]] : P2STALL[s.startsWith('g:') ? s.slice(2) : s] || [s, s];
  plan2Note(o, 'stall', s, 'Planen har stått i ro i ' + P2LOG.stallH + ' timer: ' + why[0] + '.', 'The plan has stood still for ' + P2LOG.stallH + ' hours: ' + why[1] + '.');
}
// the day's minutes by state, with what the plan's statistics say of that day
function plan2DayEv(o, D){
  const n = Object.values(D.m).reduce((a, v) => a + v, 0); if (!n) return;
  const X = o.stats && o.stats.days ? o.stats.days.find(x => x.d === D.d) : null;
  plan2Ev('plan_day', {d:D.d, min:D.m, n, trips:X ? X.trips : 0, kg:X ? X.kg : 0, kr:X ? X.kr : 0, caught:X ? X.caught || 0 : 0, out:X ? X.out || 0 : 0, boat:S.boat ? S.boat.type : null, v:o.v || null});
}
// plan2Make answers after its awaits, when the fleet loop has let go and S is the boat you follow: what it says is said on the plan's own
// boat (before, a make that failed for another boat in the fleet stopped her plan with your boat's name in the message, and the log took
// your boat's place and status; found by the independent check of #539)
function p2On(vid, fn){ const v = vid != null && vid !== S.cur && typeof vesselById === 'function' ? vesselById(vid) : null; if (v) return onVessel(v, fn); return fn(); }
const plan2MakeFail = (o, vid) => err => { if (err && o.on) p2On(vid, () => plan2Stop(o, 'make', err, err)); };
// a plan the page could not make (Start, «Hent redskapet»): the toast says it, and the log keeps it
function plan2MakeErr(o, vid, err){ if (o && err) p2On(vid, () => plan2Note(o, 'err', 'make', 'Planen kunne ikke lages: ' + err, 'The plan could not be made: ' + err)); }
// the time of an entry on the page, said from now by the game's date: «i dag 09:00», «i går 22:00», «8.3. 10:00»
function plan2LogWhen(t, now){
  const H = t / 60, g = gDate(H), dd = Math.round((H - driftHod(H) - (now / 60 - driftHod(now / 60))) / 24), c = driftClock(driftHod(H)), dm = g.getUTCDate() + '.' + (g.getUTCMonth() + 1) + '. ' + c;
  return dd === 0 ? ['i dag ' + c, 'today ' + c] : dd === -1 ? ['i går ' + c, 'yesterday ' + c] : [dm, dm];
}
// the feedback's meta kept under the server's limit (fb_send drops all of it over 4 000 bytes, as jsonb text): the plan's log goes first,
// then the plan; the rest is not touched
function plan2MetaFit(M, max){
  const size = () => new TextEncoder().encode(JSON.stringify(M)).length;
  if (M.plan && size() > max) M.plan = {...M.plan, log:[]};
  if (M.plan && size() > max) delete M.plan;
  return M;
}
// for the feedback (ui/06e-feedback.js): the state and the last codes, no texts, a few hundred bytes
function plan2Brief(o){
  if (!o) return null; const r = o.run, w = r && r.wait;
  return {on:!!o.on, v:o.v || null, held:!!o.held, paused:!!o.paused, stop:o.stop ? o.stop.k : null, wait:w ? w.k : null, err:o.err ? String(o.err).slice(0, 80) : null, now:o.blk ? o.blk.s : null,
    log:(o.log || []).slice(-P2LOG.brief).map(e => [e.t, e.kind, e.k])};
}
// Pause (U4, Jonas 05.11.2026: «Ja, pause stopper båten der den er»): the trip is cut where she is (a set or a haul in hand stops with what
// is over the side, as gopAbort does), and the gear in the sea stays; o.paused says so on the page until Start, which lays the day again
// from where she lies (plan2Start). At sea she anchors where the depth and the room to swing allow it (Jonas 05.11.2026: «Ankre der det
// går», anchorSpot: 4-40 m and clear of the land), else she drifts with the wind as before (lieDrift, held off the land when someone is
// awake aboard); o.paused.drift says why she could not anchor
function plan2Pause(o){
  const sea = !!(S.plan && S.plan.ops); plan2Abort(o);
  o.on = false; o.stop = null; o.held = null; o.hold = 0; o.fetch = null; o.p3j = null; if (o.run) o.run.wait = null;
  const b = S.boat, atSea = b.status !== 'port'; let drift = null;
  if (atSea && !b.anch){ const sp = anchorSpot(b.pos); if (sp.ok) dropAnchor(true); if (!b.anch) drift = sp.ok ? 'nomap' : sp.why; }
  o.paused = {t:S.t, sea:atSea, cut:sea, drift};
  plan2Note(o, 'pause', drift ? 'drift' : atSea ? 'sea' : 'port', 'Du satte planen på pause.', 'You paused the plan.');
}
// «Slett driftsplanen» (ui/05d-plan2.js), also while the plan is on (06.12.2026; before, the button did nothing then): the trip she is
// on for the plan ends where she is, as Pause ends it (anchored where it can; the gear in the sea stays), and the plan is gone. True when
// a trip was cut. Nothing of the trip is left as a route of your own, which would hold the next plan («Venter: du har tatt over båten»)
function plan2Delete(o){ const hm = o.home, cut = !!(S.plan && S.plan.ops); if (cut) plan2Pause(o); if (o.dag){ plan2DayEv(o, o.dag); o.dag = null; } S.ops = null; if (isBerth(hm)) havnFree(hm); return cut; }
// Start: a plan paused at sea (or started there) lays the day from where she lies, after the rest if the day's work is spent (plan2Spent);
// an anchor Pause dropped comes up when she goes (depart weighs it), so she lies at anchor through that rest instead of drifting
function plan2Start(o){
  if (o === S.ops) vesselWake();   // (at rest after a fault, vesselTry: the player's Start starts her)
  const sea = S.boat.status !== 'port' && !(o.homeA && dist(S.boat.pos, o.homeA) < 0.4);
  o.on = true; o.stop = null; o.held = null; o.hold = 0; o.paused = null; o.blk = null; if (o.t0 == null) o.t0 = S.t;
  o.run = sea ? {day:null, i:0, trip:null, wait:null, replan:true, dayN:(o.run && o.run.dayN) || 0} : null;
  plan2Note(o, 'start', sea ? 'sea' : 'port', 'Du startet planen.', 'You started the plan.');
}
// «Gi båten tilbake til planen»: what you have in hand ends where she is, as «Stopp båten» ends it (your own route, the helm), and so does
// a jigging by hand; a set or a haul in hand is finished first, and the plan's own trips (her way to shelter too) and a tow are left alone.
// A route of yours she cannot leave this minute (casting off, the engine stopped) stands, and the page says so (drTook after the call). The day is laid again from
// where she lies. Before 06.12.2026 only the plan's side was let go: on your own route or at the helm the plan was held again the same
// minute, and with you jigging by hand it was neither held nor going for the hours the jigging had left, «på» all the while and the boat
// drifting where she lay (tilbakemelding #624 and #708, and the same player on Discord 05.12.2026)
function plan2HandJig(){ const b = S.boat; return b.status === 'fishing' && !b.gop && !(S.plan && S.plan.ops); }
function plan2Resume(o){
  const b = S.boat;
  if (plan2HandJig()){ S.plan = null; endFishing('move'); }
  else if (b.status === 'sailing' && !b.tow && !shelterBusy() && ((S.plan && !S.plan.ops) || (typeof helmOn === 'function' && helmOn()))){
    S.plan = null; if (typeof helmOff === 'function') helmOff(); b.status = 'idle'; b.v = 0; }
  o.held = null; o.hold = 0; o.blk = null; if (o.run){ o.run.wait = null; o.run.trip = null; o.run.replan = true; }
  plan2Note(o, 'resume', null, 'Du ga båten tilbake til planen.', 'You gave the boat back to the plan.');
}
// who sails her: null when she can go; {wait} when she waits; else what is missing. The watch asleep in the bunks counts as aboard
function plan2CrewWhy(o, work){
  // nets need two aboard (GEAR.garn.crewMin, 10-gear.js): you alone, the plan waits rather than go out and not haul (Ø12 D); only while
  // the day still has nets to set or haul (work), so a trip on her way home or to the plant goes on when the other is gone on the way
  if (work !== false && meAboard() && p2Kind(o) === 'garn' && gearHands() < GEAR.garn.crewMin) return {wait:true, k:'nets', no:'Garn krever minst to om bord: deg og én til. Planen venter til det er to om bord.', en:'Nets need at least two aboard: you and one more. The plan waits until there are two aboard.'};
  if (meAboard() || p2Lag()) return null;   // (the ocean vessel's teams have a skipper and a mate on the bridge, a watch each, H2b)
  const V = VESSELS[S.boat.type];
  if ((V.crewMax || 0) < 2) return {wait:true, k:'one', no:'Båten har plass til bare én i mannskapet, så planen går bare når du er om bord. Mens du er i land, venter den.', en:'The boat has room for only one crew, so the plan runs only when you are aboard. While you are ashore, it waits.'};
  const sk = crewSkipper(), mt = crewMate();
  // (too few for both: hire, or wait for the one ashore. Asked to appoint someone when there is nobody to appoint, players did not find out why)
  if (!sk || !mt || sk === mt){ const n = (S.crew || []).length, on = crewAboard(null, true).length;
    if (n < 2) return {k:'roles', fix:'mannskap', no:'Når du ikke er om bord, trenger båten både en skipper og en styrmann, og ' + (n ? 'bare ' + S.crew[0].name + ' er igjen' : 'det er ingen i mannskapet') + '. Ansett ' + (n ? 'én' : 'to') + ' på Mannskapsbørsen, eller gå om bord selv.', en:'When you are not aboard, the boat needs both a skipper and a mate, and ' + (n ? 'only ' + S.crew[0].name + ' is left' : 'there is no crew') + '. Hire ' + (n ? 'one' : 'two') + ' at the crew exchange, or go aboard yourself.'};
    if (on < 2) return {wait:true, k:'off', no:'Båten trenger både en skipper og en styrmann når du ikke er om bord, og det er ' + (on ? 'bare én' : 'ingen') + ' om bord nå. Planen venter til flere er tilbake.', en:'The boat needs both a skipper and a mate when you are not aboard, and there is ' + (on ? 'only one' : 'nobody') + ' aboard now. The plan waits until more are back.'}; }
  if (!sk || !mt || sk === mt) return {k:'roles', fix:'mannskap', no:'Når du ikke er om bord, må både en skipper og en styrmann være utnevnt. Gjør det under mannskapet i Om bord › Mannskap og drift.', en:'When you are not aboard, both a skipper and a mate must be appointed. Do it with the crew under Aboard › Crew and plan.'};
  const on = crewAboard(null, true); if (!on.includes(sk) || !on.includes(mt)) return {wait:true, k:'off', no:(on.includes(sk) ? mt : sk).name.split(' ')[0] + ' har fri, så båten venter.', en:(on.includes(sk) ? mt : sk).name.split(' ')[0] + ' has time off, so the boat waits.'};
  return null;
}
// the weather the trip allows (05-vessels.js turns back over it), and the most wind and sea over the hours ahead at the trip's places
function plan2Wx(){ const o = plan2Ops(); if (!o) return null;
  // (an ocean vessel on the plan, at sea on a trip or waiting there: her own lying-to limits, 4.12j, not a shelter quay; the gear's
  // working limit is the plan's o.wx, kept by plan2Sea and plan2Go, H2c)
  if (BOAT.cls === 'hav' && o.on && !o.held && S.boat.status !== 'port' && (S.plan ? S.plan.ops : true)) return {wind:windLim(), hs:seaLim(), shelter:false, hav:true};
  if (!S.plan || !S.plan.ops) return null; return {wind:o.wx.wind, hs:Math.min(o.wx.hs, BOAT.risk[1] * 0.95), shelter:true}; }
function plan2WxAhead(o, H, dur, pts, L){
  const P = (pts || []).filter(Boolean);
  const seaAt = Hk => { if (!P.length) return hsOpen(Hk); let m = 0; for (const p of P){ let v; try { v = hsAt(p, Hk); } catch (e){ v = hsOpen(Hk); } m = Math.max(m, v); } return m; };
  const windOn = Hk => { if (!P.length) return windAt(Hk); let m = 0; for (const p of P) m = Math.max(m, windAt(Hk, p)); return m; };
  let w = 0, h = 0; for (let k = 0; k <= Math.ceil(dur); k++){ w = Math.max(w, windOn(H + k)); h = Math.max(h, seaAt(H + k)); }
  // (L: other limits than the plan's, as the ocean vessel's lying-to limits on the way out, H2c)
  const wind = L ? L.wind : o.wx.wind, lim = L ? L.hs : Math.min(o.wx.hs, BOAT.risk[1] * 0.95);
  return {w, h, lim, wind, boatLim:!L && BOAT.risk[1] * 0.95 < o.wx.hs, ok:w <= wind && h <= lim};
}
// the points the departure reads the forecast at: the trip's own (where she works and ends), and the point where the weather last turned
// her (plan2Turn, set by plan2Shelter) while the trip passes within a kilometre of it. Before, the quay let her out again at once with the
// stretch that turned her still over her limit: out, turned and back three times in a morning (Rørvik in March, measured 21.12.2026).
// The point is kept in the page and not in the save (no new saved field): after a reload she may be turned there once more, and knows it again
const plan2Turn = {};   // {[vessel id]: {x, y}}: each boat of the fleet her own
function plan2WxPts(o, T, from){
  const q = plan2Turn[S.cur]; if (!q) return T.pts;
  let a = from; for (const w of T.wps){ if (segDist(q, a, w) < 1) return T.pts.concat([{x:q.x, y:q.y}]); a = w; }
  return T.pts;
}
function plan2WxWait(o, wx, H){
  const why = wx.w > wx.wind ? ['vinden blir ' + fmt(wx.w, 0) + ' m/s, og grensen er ' + wx.wind + ' m/s', 'the wind gets to ' + fmt(wx.w, 0) + ' m/s, and the limit is ' + wx.wind + ' m/s']
    : wx.boatLim ? ['sjøen blir ' + fmt(wx.h, 1) + ' m, og båten tåler ' + fmt(wx.lim, 1) + ' m', 'the sea gets to ' + fmt(wx.h, 1) + ' m, and the boat takes ' + fmt(wx.lim, 1) + ' m'] : ['sjøen blir ' + fmt(wx.h, 1) + ' m, og grensen er ' + fmt(wx.lim, 1) + ' m', 'the sea gets to ' + fmt(wx.h, 1) + ' m, and the limit is ' + fmt(wx.lim, 1) + ' m'];
  const until = H + 1;
  plan2Wait(o, 'wx', 'Venter på været: ' + why[0] + '. Prøver igjen kl. ' + driftClock(driftHod(until)) + '.', 'Waiting for the weather: ' + why[1] + '. Trying again at ' + driftClock(driftHod(until)) + '.', until);
}
// the first hour within DRP2.late the forecast lets the trip go, or null when the day is lost (windAt and hsAt are deterministic, so this is a look-up, not a wait-and-see)
function plan2WxFirstOk(o, H, dur, pts){ for (let k = 1; k <= DRP2.late; k++) if (plan2WxAhead(o, H + k, Math.min(dur, DRP2.fcH), pts).ok) return H + k; return null; }
// ---- shelter without a search (part 3): back the way she came to the last place or port she passed, and from a place the kept leg to its
// shelter quay (o.ly). Called from startReturn (06-services.js) when the weather turns over the plan's limits. False when nothing is known
// (she is on a leg the plan did not lay): then today's shelterReturn looks for a quay
function plan2Shelter(W, hsOver){
  const o = plan2Ops(), b = S.boat, pl = S.plan; if (!o || !pl || !pl.p2 || pl.returning) return false;
  plan2Turn[S.cur] = {x:b.pos.x, y:b.pos.y};   // (where she turned: the next departure reads the forecast here too, plan2WxPts; kept whichever way she finds shelter)
  let pi = -1; for (let i = pl.idx - 1; i >= 0; i--){ const w = pl.wps[i]; if (w.act || w.fish > 0 || w.jc || w.port || w.anchor){ pi = i; break; } }
  const back = []; for (let i = pl.idx - 1; i > pi; i--) back.push(pl.wps[i]);
  const place = pi >= 0 ? pl.wps[pi] : null, st = pl.p2.start;
  const wps = back.map(w => ({x:w.x, y:w.y, port:null, fish:0, leia:true})); let to = null;
  if (place && place.port){ wps.push({x:place.x, y:place.y, port:place.port, fish:0}); to = place.port; }
  else if (place){
    const q = o.places.find(z => dist(z, place) < 0.05), lyId = q ? o.ly[q.id] : null, ly = lyId ? portById(lyId) : null; if (!ly) return false;
    const L = drLeg(o, {x:place.x, y:place.y}, null, ly.p, ly.id); if (!L) return false;
    if (dist(b.pos, place) > 0.03) wps.push({x:place.x, y:place.y, port:null, fish:0, leia:true});
    for (const z of L.w) wps.push({x:z[0], y:z[1], port:null, fish:0, leia:true}); wps.push({x:ly.p.x, y:ly.p.y, port:ly.id, fish:0}); to = ly.id;
  }
  else if (st && st.port){ wps.push({x:st.x, y:st.y, port:st.port, fish:0}); to = st.port; }
  else return false;
  if (b.gop) gopAbort('return');
  const why = hsOver ? ['Sjøen økte til ' + hsOver.toFixed(1).replace('.', ',') + ' m', 'The sea rose to ' + hsOver.toFixed(1) + ' m'] : ['Vinden økte til ' + W.toFixed(1).replace('.', ',') + ' m/s', 'Wind rose to ' + W.toFixed(1) + ' m/s'];
  S.plan = {wps, idx:0, speed:pl.speed, full:pl.full, returning:true, ops:true, opsK:'ly', unsafe:wps.map(() => false), p2:{from:pl.p2.from, to:pl.p2.to, ly:true, start:st}};
  b.status = 'sailing'; b.fishUntil = null; b.v = 0;
  log(why[0] + '. Går i ly til ' + (portById(to) || {name:'?'}).name + (back.length ? ' samme vei tilbake' : '') + '.', why[1] + '. Going to shelter at ' + (portById(to) || {name:'?'}).name + (back.length ? ', back the same way' : '') + '.');
  return true;
}
// The weather holds her and she is out (17.11.2026; Jonas: «når driftsplanen stopper må jo båten på til land eller noe, ikke bare ligge
// midt på havet? Også må den starte igjen automatisk så snart den har anledning»): she goes home on the way Autonav finds (kept in o.legs,
// fetched first when it is not there, drFetch), and waits there; in port plan2Landed lays the day again, and the engine sends her out
// when the forecast lets her (the wait's hour, as before). True when she is on her way home or the way is being found. Not for an
// ocean vessel (she lies to where she is, H2c), nor at the home anchorage
// (your rest and not the weather, on a boat with no bunks: the nearest bed, by the same rule as at a quay with none, and home only when there
// is none in reach; Jonas 26.12.2026: «Nærmeste rorbu». Before, always home: from Mandal 34 km past a rorbu 6 km off, 31.12.2026)
function plan2WxHome(o, H, wx){
  const b = S.boat, here = plan2Here(o), home = portById(o.home); if (here.port || !home || BOAT.cls === 'hav' || (o.homeA && dist(b.pos, o.homeA) < 0.4)) return false;
  // (from the point the way was asked from while she is within 300 m of it: she drifts while it is fetched, tilbakemelding #166, plan2Trip)
  const f = o.seaFrom, from = f && dist(here.p, f) < 0.3 ? {x:f.x, y:f.y} : (o.seaFrom = {x:here.p.x, y:here.p.y});
  // (no way from here to two beds: it is where she lies, on land or shut in, and not the beds; the way home is asked for, and plan2NoWay takes
  // it from there. Before, with six rorbuer or more near by, one after the other was asked for and the first again after the hour, for good)
  const B0 = !wx && meAboard() && !bunks(b) ? plan2Bed(o, {p:from, port:null}) : null, B = B0 && B0.miss < 2 ? B0 : null; if (B && B.pend) return plan2BedMap(o, B.pend, H);
  const sell = B && plan2BedSell(o, B, {p:from, port:null}), to = sell || (B && B.to) || {id:home.id, p:home.p, name:home.name}, isHome = !sell && to.id === home.id;
  const L = drLeg(o, from, null, to.p, to.id);
  if (!L){ const q = [{a:from, ap:null, b:to.p, bp:to.id}]; if (plan2NoWay(o, H, q)) return true; plan2Wait(o, 'route', isHome ? 'Finner veien hjem …' : 'Finner veien til ' + to.name + ' …', isHome ? 'Finding the way home …' : 'Finding the way to ' + to.name + ' …', H + 10 / 60); drFetch(o, q); return true; }
  const wps = (L.w || []).map(z => ({x:z[0], y:z[1], port:null, fish:0, leia:true})).concat([{x:to.p.x, y:to.p.y, port:to.id, fish:0}]);
  const r = o.run || (o.run = {day:null, i:0, trip:null, wait:null}); if (r.trip) plan2Caught(o, r.trip); if (r.day && !r.replan && r.closed !== r.t0){ r.closed = r.t0; plan2CostDay(o, r); } r.i = r.day ? r.day.steps.length : 0; r.day = null; r.trip = null;
  if (b.gop) gopAbort('return'); if (b.status === 'fishing') endFishing('move');
  S.plan = {wps, idx:0, speed:BOAT.vmax, full:true, returning:true, ops:true, opsK:'ly', unsafe:wps.map(() => false), p2:{from:r.i, to:r.i, ly:true, start:{x:here.p.x, y:here.p.y, port:null}}};
  // (no wx: you alone aboard, asleep or with only the way home left in you, lying at sea between trips, plan2MeIn)
  const gear = (S.sets || []).some(s => s.vid === S.cur && !s.lost) ? [', og redskapet står til neste tur', ', and the gear stands until the next trip'] : ['', ''];
  // (a home with no rest for you, an ordinary quay and no bunks aboard: said, not promised)
  const bed = p2MeRate(to.id) > 0 ? [' og hviler der', ' to rest'] : [', men der får du ikke hvilt', ', but there is no rest for you there'], way = sell ? ['Går til ' + to.name + ' og leverer fisken først', 'Going to ' + to.name + ' to land the fish first']
    : to.rorbu ? ['Går til ' + plan2BedName(to)[0], 'Going to ' + plan2BedName(to)[1]] : [(isHome ? 'Går hjem til ' : 'Går til ') + to.name + bed[0], (isHome ? 'Going home to ' : 'Going to ') + to.name + bed[1]];
  // (with a crew aboard: your rest is needed, and the plan gives none out there, plan2Boundary and plan2Go, tilbakemelding #1653)
  if (!wx && crewAboard().length) plan2Wait(o, 'mehome', 'Du må hvile før neste tur. ' + way[0] + gear[0] + '.', 'You must rest before the next trip. ' + way[1] + gear[1] + '.', null);
  else if (!wx) plan2Wait(o, 'mehome', 'Du er for sliten til å fortsette alene. ' + way[0] + gear[0] + '.', 'You are too tired to go on alone. ' + way[1] + gear[1] + '.', null);
  else { const why = wx.h > wx.lim ? ['sjøen blir ' + wx.h.toFixed(1).replace('.', ',') + ' m', 'the sea gets to ' + wx.h.toFixed(1) + ' m'] : ['vinden blir ' + Math.round(wx.w) + ' m/s', 'the wind gets to ' + Math.round(wx.w) + ' m/s'];
    plan2Wait(o, 'wxhome', 'Været holder båten inne: ' + why[0] + '. Går hjem til ' + home.name + ' og venter der, og går ut igjen når været tillater det.', 'The weather keeps her in: ' + why[1] + '. Going home to ' + home.name + ' to wait there, and out again when the weather allows.', null); }
  if (!depart()){ S.plan = null; if (!wx) r.replan = true; plan2Wait(o, 'cant', 'Båten kom ikke av sted. Prøver igjen om en halv time.', 'The boat could not leave. Trying again in half an hour.', H + 0.5); }
  return true;
}
// ---- you need rest, and the quay she lies at gives you none (an open boat in shelter at a small harbour, a home quay with no bed), or she
// lies at sea (plan2WxHome): the nearest place that does, your naust or a rorbu (Jonas 21.12.2026 and 26.12.2026: «Nærmeste rorbu»). Before,
// she lay there for good: the hours of rest were 0 where there was no rest to be had, so the departure was put off half an hour at a
// time and your energy never rose (Driftsplan 4 D4-1b no. 2, 31.12.2026). A rorbu's night counts DRP3.homeKm.rorbu km against it, as when the plan chooses
// its home, and without the money for it the night is on credit (rorbuTab, 15-energy.js: Jonas 26.12.2026); when no rorbu takes the boat your
// naust may then lie further off, as far as the tank takes her. miss: how many beds no way was found to within the hour. {to, pend, dry, miss}: the place (to.credit: the night there is on credit), a
// rorbu whose map is still being fetched, or that the tank does not last to one
const P2_BEDMAP = new Map();   // (rorbu id: when its map was last asked for; not saved)
// how far she gets on the way to a bed (km), at the full speed she goes home in: on what is in the tank, or a full one with a pump here, for
// what the money does not last to there is on credit (fuelTabL, 02-species-gear.js; before, what was left when the bed was paid)
const plan2Pump = (b = S.boat) => { const pt = b.status === 'port' ? portById(b.port) : null; return !!(pt && pt.fuel) && berthKind(b) !== 'naust'; };
const plan2TankKm = (l, v = BOAT.vmax) => { v = Math.max(1, v || 7); return Math.max(0, l || 0) / Math.max(0.2, fuelLph(v, 6)) * v * NM; };
const plan2BedKm = () => plan2TankKm(plan2Pump() ? BOAT.fuelCap : S.boat.fuel);
// how far the tank must take her to get there (km): the way when it is known, with some to spare, else the straight line and four tenths. Asked
// of a bed and of the plant before it (plan2BedSell): never sent out on what does not take her there
const plan2BedNeed = (o, here, id, p) => { const L = o.legs && o.legs[drLK(here.p, here.port, p, id)]; return L && !L.none && L.d != null ? L.d * 1.15 : kmTrue(here.p, p) * 1.4; };
function plan2Bed(o, here = plan2Here(o)){
  const b = S.boat, R0 = DRP2.bedKm, got = [], credit = rorbuPoor(), R1 = credit ? Math.max(R0, DRP2.bedKmPoor) : R0, km = p => kmTrue(here.p, p), far = plan2BedKm(); let dry = false, miss = 0;
  const lasts = (id, p) => { const ok = plan2BedNeed(o, here, id, p) <= far; if (!ok) dry = true; return ok; };
  const noWay = (id, p) => { const L = o.legs && o.legs[drLK(here.p, here.port, p, id)]; if (!(L && L.none && S.t - (L.t || 0) < 60)) return false; miss++; return true; };   // (no way there was found: the next nearest, tried again after an hour)
  for (const id of new Set([S.home || HOME0, o.home])){ const p = portById(id); if (p && id !== here.port && !isRorbu(id) && p2MeRate(id, false) > 0 && km(p.p) <= R1 && !noWay(id, p.p) && lasts(id, p.p)) got.push({id, p:p.p, name:p.name, d:km(p.p)}); }
  got.sort((a, q) => a.d - q.d); const near = got[0] || null, less = d => !near || d + DRP3.homeKm.rorbu < near.d;
  let n = 0;
  if (siteFits(b.type) && MAPD.man) for (const {R} of rorbuNear(here.p, R0)){   // (MAPD.man: before the map's index is in, no rorbu's shore can be judged)
    if (R.id === here.port) continue; if (!less(km(R.cand))) break; if (!lasts(R.id, R.cand)) continue;
    if (!mapReadyAt(R.cand, 0.8 + NAUST_WAY.km)){ const t0 = P2_BEDMAP.get(R.id); if (t0 != null && S.t - t0 >= 0 && S.t - t0 < 60 && !DRBUSY.has(S.cur)) continue; return {to:null, pend:R, dry, miss}; }
    if (rorbuUsable(R) && siteFits(b.type, R.id) && !noWay(R.id, R.p)) return {to:{id:R.id, p:R.p, name:R.name, d:km(R.p), rorbu:true, credit}, pend:null, dry, miss}; if (++n >= 12) break; }
  return {to:near, pend:null, dry, miss};
}
const plan2BedName = to => ['rorbua i ' + to.name + ' (' + kr(RORBU.kr) + ' natta' + (to.credit ? ', på kreditt)' : ')'), 'the rorbu in ' + to.name + ' (' + kr(RORBU.kr) + ' a night' + (to.credit ? ', on credit)' : ')')];
// the map at a rorbu fetched before its shore can be judged
function plan2BedMap(o, R, H){
  const vid = S.cur; plan2Wait(o, 'route', 'Finner nærmeste sted du kan hvile …', 'Finding the nearest place you can rest …', H + 10 / 60);
  if (!DRBUSY.has(vid)){ P2_BEDMAP.set(R.id, S.t); DRBUSY_T.set(vid, Date.now()); DRBUSY.set(vid, mapNeed(R.cand, 0.8 + NAUST_WAY.km).then(() => drFound(o, []), () => {}).finally(() => { DRLATE.delete(vid); DRBUSY.delete(vid); DRBUSY_T.delete(vid); })); } return true;
}
// fish aboard and no money for the bed, or not for the fuel there with the bed paid (plan2BedTab; it would be on credit, 31.12.2026): the plan's plant, landed first, so the night is paid and not owed; null
// when there is nothing to land, when she lies at a plant (landed there, plan2BedGo), the tank does not last to it or no way there was found
const plan2BedTab = (o, to, here) => plan2Pump() && (fuelTripL(plan2BedNeed(o, here, to.id, to.p) / NM) - S.boat.fuel) * fuelPrice() > Math.max(0, spendable() - (to.rorbu ? RORBU.kr : 0));
const plan2BedShort = (o, B, here) => holdTotal() >= 0.5 && (B.to ? !!B.to.credit || plan2BedTab(o, B.to, here) : B.dry);
function plan2BedSell(o, B, here){ const M = plan2BedShort(o, B, here) && portById(o.M) || null; return M && o.M !== here.port && !(here.port && plantFor(portById(here.port), S.boat.type)) && plan2BedNeed(o, here, o.M, M.p) <= plan2BedKm() && !plan2Dead(o, {a:here.p, ap:here.port, b:M.p, bp:o.M}) ? {id:o.M, p:M.p, name:M.name, sell:true} : null; }
// ---- the tank before she casts off (31.12.2026) ----
// The plan never looked: with no money and a litre left she went out on the day's trip and lay adrift for good, at six places of six along the
// coast (tests/driftsplan4/plantank.py). Now the trip's fuel is taken on credit where there is a pump (fuelTabL), and from a quay with none she
// goes to the nearest pump first when the tank does not last the trip
const plan2LegKm = (o, a, ap, p, pid) => { const L = drLeg(o, a, ap, p, pid); return L && L.d != null ? L.d : kmTrue(a, p) * 1.4; };
// how far she is to go from here on the way pl (km), to where it ends; and when there is no pump there, the next trip too: over the place of
// the plan furthest off and in to the plant
function plan2WayKm(pl, from){ let a = from, km = 0; for (const w of pl.wps.slice(pl.idx || 0)){ km += kmTrue(a, w); a = w; } return km; }
function plan2FuelNm(o, pl){
  const z = pl.wps[pl.wps.length - 1], pt = z && z.port ? portById(z.port) : null, M = plan2P(o, 'M'); let km = plan2WayKm(pl, S.boat.pos);
  if (z && !(pt && pt.fuel) && M) km += Math.max(plan2LegKm(o, z, z.port || null, M, o.M), ...o.places.map(q => plan2LegKm(o, z, z.port || null, q, null) + plan2LegKm(o, q, null, M, o.M)));
  return km / NM * FUELTAB.spare + FUELTAB.more;
}
// (what the pump asks when the plan fills, startFueling in 07-harbours.js: the trip it is about to go on; none, and nothing is on credit)
const plan2TabNm = () => { const o = S.plan && S.plan.p2 ? plan2Ops() : null; return o ? plan2FuelNm(o, S.plan) : 0; };
// fuel for the way S.plan at the pump here, on credit when the money does not last to it (startFueling); true when that is under way
function plan2FuelTab(o){
  const b = S.boat, l = S.plan && plan2Pump(b) ? fuelTabL(plan2FuelNm(o, S.plan)) : 0, f = b.fueling; if (!(l > 0)) return false;
  if (f){ f.ops = true; if (f.liters - f.done < l){ f.liters = f.done + l; f.until = Math.max(S.t, f.pumpAt) + l / f.lpm + PUMP.stow; } }   // (the pump at it already, for what the money lasted to: now for the trip)
  else if (b.shift ? b.after !== 'fuelops' : !startFueling(true)) return false;
  plan2Say(o, 'Pengene rekker ikke til drivstoffet turen trenger (' + fmt(l, 0) + ' L i ' + portById(b.port).name + '). Resten er på kreditt, og neste levering dekker det.', 'The money does not last to the fuel the trip takes (' + fmt(l, 0) + ' L at ' + portById(b.port).name + '). The rest is on credit, and the next landing covers it.'); return true;
}
// from where a trip ends to the nearest pump (km; 0 with one there): a tank with less left than that is one she never gets filled by herself
const plan2Pumps = p => PORTS.filter(q => q.fuel && !q.rorbu && !portWhy(q, S.boat.type)).map(q => ({q, d:kmTrue(p, q.p)})).sort((x, y) => x.d - y.d);
function plan2LastKm(pl){ const z = pl.wps[pl.wps.length - 1], pt = z && z.port ? portById(z.port) : null, q = pt && pt.fuel ? null : plan2Pumps(z)[0]; return q ? q.d * 1.4 : 0; }
// km: what the trip takes at the least; last: from its end to a pump. False when the tank lasts, or there is a pump here; else she is on her way to the nearest pump, or
// waits for the way, the weather or you, and says so. At the speed that takes her furthest on what there is, the cruise
function plan2PumpGo(o, H, km, last = 0){
  const b = S.boat, here = plan2Here(o), v = Math.min(BOAT.vmax || 7, BOAT.vcruise || 7), sf = o.seaFrom; if (BOAT.cls === 'hav' || plan2Pump(b) || plan2TankKm(b.fuel) >= km + last) return false;
  const from = here.port ? here.p : sf && dist(here.p, sf) < 0.3 ? {x:sf.x, y:sf.y} : (o.seaFrom = {x:here.p.x, y:here.p.y});   // (she drifts while the way is fetched, #166)
  const far = plan2TankKm(b.fuel, v) * 0.95, r = o.run || (o.run = {day:null, i:0, trip:null, wait:null}), none = plan2TankKm(b.fuel) >= km ? ['Tanken holder ikke til turen og til en pumpe etterpå', 'The tank does not last the trip and on to a pump after it'] : ['Tanken holder ikke til turen', 'The tank does not last the trip'];
  for (const {q} of plan2Pumps(here.p).filter(e => e.q.id !== here.port && e.d <= far).slice(0, 6)){
    const w = {a:from, ap:here.port, b:q.p, bp:q.id}, K = o.legs && o.legs[drLK(w.a, w.ap, w.b, w.bp)], L = drLeg(o, w.a, w.ap, w.b, w.bp); if (!L && K && K.none && S.t - (K.t || 0) < 60) continue;
    if (!L){ plan2Wait(o, 'route', none[0] + '. Finner veien til pumpa i ' + q.name + ' …', none[1] + '. Finding the way to the pump at ' + q.name + ' …', H + 10 / 60); drFetch(o, [w]); return true; }
    const pts = (L.w || []).map(z => ({x:z[0], y:z[1]})), wps = pts.map(z => ({x:z.x, y:z.y, port:null, fish:0, leia:true})).concat([{x:q.p.x, y:q.p.y, port:q.id, fish:0}]); if (plan2WayKm({wps}, here.p) > far) continue;
    const dur = Math.max(1, L.h || 1), at0 = [here.p].concat(pts, [q.p]), wx = plan2WxAhead(o, H, Math.min(dur, DRP2.fcH), at0);
    if (!wx.ok){ const at = plan2WxFirstOk(o, H, dur, at0), t1 = at != null ? at : H + DRP2.late; plan2Wait(o, 'wx', none[0] + ', og nærmeste pumpe er i ' + q.name + '. Venter på været. Prøver igjen kl. ' + driftClock(driftHod(t1)) + '.', none[1] + ', and the nearest pump is at ' + q.name + '. Waiting for the weather. Trying again at ' + driftClock(driftHod(t1)) + '.', t1); r.replan = true; return true; }
    if (r.day && !r.replan && r.closed !== r.t0){ r.closed = r.t0; plan2CostDay(o, r); } r.i = r.day ? r.day.steps.length : 0; r.day = null; r.trip = null; r.replan = true;
    S.plan = {wps, idx:0, speed:v, full:false, returning:true, ops:true, opsK:'ly', unsafe:wps.map(() => false), p2:{from:r.i, to:r.i, ly:true, start:{x:here.p.x, y:here.p.y, port:here.port}}};
    plan2Wait(o, 'fuel', none[0] + '. Går til ' + q.name + ' og fyller drivstoff først.', none[1] + '. Going to ' + q.name + ' for fuel first.', null);
    if (!depart() && !(S.plan && S.plan.depAt)){ S.plan = null; plan2Wait(o, 'cant', 'Båten kom ikke av sted. Prøver igjen om en halv time.', 'The boat could not leave. Trying again in half an hour.', H + 0.5); }
    return true; }
  if (!here.port || km === Infinity || plan2TankKm(b.fuel) >= km) return false;   // (out there with no pump in reach, or none in reach but the trip is: on, as before)
  if (portById(here.port).fuel){ plan2Wait(o, 'fuel', none[0] + ', og båten ligger ved naustet. Seil bort til kaia i ' + portById(here.port).name + ' og fyll drivstoff.', none[1] + ', and the boat lies at the boathouse. Sail over to the quay in ' + portById(here.port).name + ' and fill fuel.', H + 1); return true; }   // (plan2Pump: no pump at the naust)
  plan2Wait(o, 'fuel', none[0] + ', og det er ingen pumpe i ' + portById(here.port).name + ' eller så nær at hun når den. Kast loss selv og tilkall slep når hun er tom: redningsskøyta gir deg drivstoff til å komme videre.', none[1] + ', and there is no pump at ' + portById(here.port).name + ' or near enough to reach. Cast off yourself and call a tow when she runs dry: the rescue boat leaves you fuel to get on.', H + 1); return true;
}
const plan2NoBed = port => !!port && BOAT.cls !== 'hav' && meAboard() && S.energy != null && !energyOff() && !skipOn() && !(p2MeRate(port) > 0);   // (you aboard, and this quay gives you no rest)
const plan2StockKr = pt => { const b = S.boat; return (pt.fuel ? Math.max(0, BOAT.fuelCap - b.fuel) * fuelPrice() : 0) + (pt.ice ? Math.max(0, BOAT.iceCap - b.ice) * PRICE.ice : 0) + (b.gear ? 0 : PRICE.gear); };   // (what autoRestock buys here when the money lasts)
// off to that bed. True when she is on her way, or waits for the way, the weather or the money and says so; false when the quay she lies
// at will do (or it is not your rest that is missing)
function plan2BedGo(o, H){
  const b = S.boat, here = plan2Here(o); if (!plan2NoBed(here.port) || resting() || plan2JobsHold()) return false;
  const r = o.run || (o.run = {day:null, i:0, trip:null, wait:null}), B = plan2Bed(o), en = Math.round(S.energy);
  if (B.pend) return plan2BedMap(o, B.pend, H);
  // (no money for a bed, or not for the fuel there, and fish aboard: landed first, where she lies or at the plan's plant, and the bed is
  // looked for again after it)
  const poor = !!(B.to && B.to.credit), lack = poor ? ['har ikke ' + kr(RORBU.kr) + ' til en natt på rorbua', 'do not have ' + kr(RORBU.kr) + ' for a night at the rorbu'] : ['tanken holder ikke til et sted du kan hvile', 'the tank does not last to a place you can rest'];
  const sell = plan2BedSell(o, B, here), to = sell || B.to;
  if (!sell && plan2BedShort(o, B, here) && portById(o.M) && startLanding(true)){ plan2Wait(o, 'open', 'Leverer fisken her først: du må hvile, og ' + lack[0] + '.', 'Landing the fish here first: you must rest, and ' + lack[1] + '.', H + 0.5); r.replan = true; return true; }
  if (!to && B.dry && plan2PumpGo(o, H, Infinity)) return true;
  if (!to){ const w = B.dry ? ['tanken holder ikke til et sted du kan hvile, og ingen pumpe er nær nok. Kast loss selv, og tilkall slep når hun er tom: redningsskøyta gir deg drivstoff til å komme videre', 'the tank does not last to a place you can rest, and no pump is near enough. Cast off yourself, and call a tow when she runs dry: the rescue boat leaves you fuel to get on'] : ['her får du ikke hvilt, og det er ingen rorbu i nærheten som tar båten. Ta henne selv til et sted du kan hvile', 'there is no rest for you here, and no rorbu near by takes the boat. Take her to a place you can rest yourself'];
    plan2Wait(o, 'energy', 'Du må hvile før neste tur (' + en + ' % energi), men ' + w[0] + '.', 'You must rest before the next trip (' + en + ' % energy), but ' + w[1] + '.', H + 1); return true; }
  const L = drLeg(o, here.p, here.port, to.p, to.id);
  if (!L){ plan2Wait(o, 'route', 'Finner veien til ' + to.name + ' …', 'Finding the way to ' + to.name + ' …', H + 10 / 60); drFetch(o, [{a:here.p, ap:here.port, b:to.p, bp:to.id}]); return true; }
  const pts = (L.w || []).map(z => ({x:z[0], y:z[1]})), dur = Math.max(1, L.h || 1), all = [here.p].concat(pts, [to.p]), at0 = plan2WxPts(o, {pts:all, wps:all.slice(1)}, here.p), wx = plan2WxAhead(o, H, Math.min(dur, DRP2.fcH), at0);
  if (!wx.ok){ const at = plan2WxFirstOk(o, H, dur, at0), t1 = at != null ? at : H + DRP2.late, why = ['sjøen på veien blir ' + fmt(wx.h, 1) + ' m, og grensen er ' + fmt(wx.lim, 1) + ' m', 'the sea on the way gets to ' + fmt(wx.h, 1) + ' m, and the limit is ' + fmt(wx.lim, 1) + ' m'];
    plan2Wait(o, 'wx', 'Du må hvile, og ' + (to.sell ? 'fisken må leveres først, i ' : 'nærmeste sted er ') + to.name + '. Venter på været: ' + why[0] + '. Prøver igjen kl. ' + driftClock(driftHod(t1)) + '.', 'You must rest, and ' + (to.sell ? 'the fish must be landed first, at ' : 'the nearest place is ') + to.name + '. Waiting for the weather: ' + why[1] + '. Trying again at ' + driftClock(driftHod(t1)) + '.', t1); r.replan = true; return true; }
  if (r.day && !r.replan && r.closed !== r.t0){ r.closed = r.t0; plan2CostDay(o, r); } r.i = r.day ? r.day.steps.length : 0; r.day = null; r.trip = null; r.replan = true;
  const wps = pts.map(z => ({x:z.x, y:z.y, port:null, fish:0, leia:true})).concat([{x:to.p.x, y:to.p.y, port:to.id, fish:0}]);
  S.plan = {wps, idx:0, speed:BOAT.vmax, full:true, returning:true, ops:true, opsK:'ly', unsafe:wps.map(() => false), p2:{from:r.i, to:r.i, ly:true, start:{x:here.p.x, y:here.p.y, port:here.port}}};
  // (ice, fuel and a jig as before a trip when the money for the bed is left after it; else only fuel, for what is over (plan2BedKeep), or on credit)
  const pt = portById(here.port) || {}, keep = to.rorbu && !to.credit ? RORBU.kr : 0, room = Math.max(0, BOAT.fuelCap - b.fuel), left = spendable() - keep;
  if (left >= plan2StockKr(pt)) autoRestock(); else if (pt.fuel && room > 0.5 && left / fuelPrice() >= 1) startFueling(true);
  plan2FuelTab(o);
  if (to.sell) plan2Wait(o, 'mehome', 'Du må hvile, og ' + lack[0] + '. Går til ' + to.name + ' og leverer fisken først.', 'You must rest, and ' + lack[1] + '. Going to ' + to.name + ' to land the fish first.', null);
  else plan2Wait(o, 'mehome', 'Du må hvile før neste tur, og her får du ikke det. Går til ' + (to.rorbu ? plan2BedName(to)[0] + '.' : to.name + ' og hviler der.'), 'You must rest before the next trip, and there is no rest for you here. Going to ' + (to.rorbu ? plan2BedName(to)[1] + '.' : to.name + ' to rest.'), null);
  if (!depart() && !(S.plan && S.plan.depAt)){ S.plan = null; plan2Wait(o, 'cant', 'Båten kom ikke av sted. Prøver igjen om en halv time.', 'The boat could not leave. Trying again in half an hour.', H + 0.5); }
  return true;
}
// you alone aboard at sea, asleep or with no more energy than the way in and an hour to spare (tilbakemelding #1364 and #1367,
// 16.12.2026): asleep alone she only drifts (05-vessels.js sleepAlone), with no haul and no turning from the weather, and plan2Cut's
// hauls within three hours came before the way home. On a trip the work left is dropped and she goes on to where the day laid the trip
// to end (the plant, home, the rest anchorage), so the day goes on from there as laid; lying at sea between trips, home (plan2WxHome).
// True when she was sent in
const plan2MeCan = b => meAboard() && !crewAboard().length && !p2Lag() && S.energy != null && !energyOff() && !skipOn() && !resting() && !b.anch && !b.hove && BOAT.cls !== 'hav' && ['idle', 'fishing', 'sailing'].includes(b.status);
// the plan will take her in when you fall asleep alone (the sleep screen and the log, 05b-work.js and 15-energy.js)
function plan2TakesIn(){ const o = plan2Ops(); return !!(o && o.on && !o.held && !o.paused && plan2MeCan(S.boat)); }
function plan2MeIn(o, b, H){
  if (!plan2MeCan(b) || (!asleep() && (b.gop || plan2HandJig()))) return false;   // (awake, a set or a haul in hand and your own jigging are finished first; asleep alone they stand still anyway)
  const pl = S.plan, work = w => !w.port && !w.anchor && !w.leia && (w.act || w.fish > 0), rest = pl && pl.ops ? pl.wps.slice(pl.idx) : null, end = rest && rest[rest.length - 1];
  if (shelterBusy() || (pl && pl.returning) || (rest && !rest.some(work))) return false;   // (on her way in already)
  if (o.run && o.run.wait && ['route', 'cant', 'noway'].includes(o.run.wait.k) && H < o.hold) return false;   // (the way home is being found, or she could not leave)
  const low = h => asleep() || S.energy <= DRP2.enH * h + DRP2.enMin / 3;
  if (rest){
    if (!end || !(end.port || end.anchor)) return false;   // (a trip that ends at sea: plan2Cut's way, as before)
    let km = 0, p = b.pos; for (const w of rest){ km += kmTrue(p, w); p = w; } if (!low(km / (Math.max(1, BOAT.vcruise || 7) * NM))) return false;
    if (b.gop) gopAbort('return');
    planStrike(pl, w => work(w) ? null : w.fish > 0 ? Object.assign({}, w, {fish:0}) : w);   // (a route point's bend stays, its wait from plan2Cut goes)
    pl.noJig = true; pl.cut = pl.cut || 'energy'; if (b.status === 'fishing') endFishing('move');
    const to = end.port ? (portById(end.port) || {name:'?'}).name : null, no = 'Du er for sliten til å fortsette alene. Redskapet står, og båten går ' + (to ? 'til ' + to : 'til ankerplassen') + ' som dagen var lagt.', en = 'You are too tired to go on alone. The gear stands, and she goes ' + (to ? 'to ' + to : 'to the anchorage') + ' as the day was laid.';
    plan2Say(o, no, en); plan2Note(o, 'wait', 'mehome', no, en); return true;
  }
  const home = portById(o.home); if (!home || !low(plan2LegH(o, b.pos, null, home.p, home.id))) return false;
  return plan2WxHome(o, H, null);
}
// the day is cut short (you are out of energy, the crew are tired): no more jigging, the hauls that are due are still done, the rest stands
// ('worn': tired already, and near the end of their strength when a string is in: the strings that are left stand till they have rested. A
// string of nets full of fish takes three hands five or six hours, and before 31.12.2026 they hauled all that was due, up to ten hours more).
// What stands is what they have not the strength for: p2WornLeft gives the hauls they still do, in the day's order. With
// nothing hauled the last three hours the first is always done (they waited beside it: two short lines were left four minutes before the
// soak was up, driftsplan2test S5), the next only when the wait, the way and the haul end before they are spent (100). A haul is reckoned at DRP2.wornF times the books, as with a deck
// full of fish (measured 31.12.2026, 46 strings of 40 nets with three hands: 1.0 to 3.2 times, the slowest with the bleeding tub full)
function p2WornLeft(o, pl, H){
  const A = pl.wps.slice(pl.idx), max = H + Math.max(0, 100 - drFat()) / DRP2.fatH, keep = new Set(); let t = H, at = S.boat.pos, any = (S.gearLog || []).some(e => e.vid === S.cur && e.tHaul != null && e.tHaul > S.t - DRP2.cutH * 60);
  for (const w of A){ if (!w.act) continue; if (w.act.only !== 'haul' || (w.act.due && w.act.due > H + DRP2.cutH)) continue;
    const e = Math.max(t + plan2LegH(o, at, null, w, null), w.act.due || 0) + (w.act.n || 1) * (DRP2.work.trekk[w.act.kind] || 0) * DRP2.wornF; if (any && e > max) break; keep.add(w); any = true; t = e; at = w; }
  return keep;
}
function plan2Cut(o, why){
  const b = S.boat, pl = S.plan, H = S.t / 60, worn = why === 'worn'; if (!pl || (pl.cut && !(worn && pl.cut === 'tired'))) return; pl.cut = why;
  // (a haul due within three hours is still done: she waits by the gear for it, without the jig; the rest stands until tomorrow)
  const left = worn ? p2WornLeft(o, pl, H) : null, act = w => w.act && (worn ? left.has(w) : w.act.only === 'haul' && (!w.act.due || w.act.due <= H + DRP2.cutH));
  // (the plant is on the way in also with an empty hold when there is a string to haul first)
  const rest = pl.wps.slice(pl.idx), fish = holdTotal() >= 0.5 || rest.some(act), keep = rest.filter(w => w.leia || w.anchor || (w.port && (w.port !== o.M || fish || w.port === o.home)) || act(w));
  // (the points of a way the new Autonav found are not stopped at, 17b-bane.js banePass: there the wait is a stop of its own at the gear, as the day's plan has it. Before 02.01.2027 she hauled at once)
  const kept = new Set(keep), wait = new Map();
  for (let i = 0; i < keep.length; i++){ const w = keep[i]; if (w.act || w.port || w.anchor) continue; const nx = keep[i + 1], h = nx && nx.act && nx.act.due && nx.act.due > H ? Math.round((nx.act.due - H) * 10) / 10 : 0; if (w.bane){ if (h > 0) wait.set(nx, h); } else w.fish = h; }
  if (wait.size || keep.some(w => w.fish > 0)) pl.noJig = true;
  planStrike(pl, w => !kept.has(w) ? null : wait.has(w) ? [{x:w.x, y:w.y, port:null, fish:wait.get(w)}, w] : w);
  if (b.status === 'fishing' && !b.gop && b.fishUntil != null) b.fishUntil = S.t;
  const whole = !planOn() && pl.b2 && pl.b2.len === pl.wps.length;   // (planStrike: the ways she has stand, and what is put in after them is sailed as the old one sails)
  const last = pl.wps[pl.wps.length - 1]; if (!last || (!last.port && !last.anchor)){ const Hp = plan2P(o, 'H'), hp = plan2Port(o, 'H'); const from = last ? {x:last.x, y:last.y} : {x:b.pos.x, y:b.pos.y}; const L = drLeg(o, from, null, Hp, hp); if (L) for (const z of L.w) pl.wps.push({x:z[0], y:z[1], port:null, fish:0, leia:true}); pl.wps.push(hp ? {x:Hp.x, y:Hp.y, port:hp, fish:0} : {x:Hp.x, y:Hp.y, port:null, fish:0, anchor:true}); }
  if (whole) pl.b2.len = pl.wps.length;
  if (worn){ if (left.size) log('Mannskapet er utslitt. De trekker ' + (left.size > 1 ? left.size + ' lenker' : 'ei lenke') + ' til, resten av redskapet står til de har hvilt.', 'The crew are worn out. They haul ' + (left.size > 1 ? left.size + ' more strings' : 'one more string') + ', the rest of the gear stands until they have rested.');
    else log('Mannskapet er utslitt. Resten av redskapet står til de har hvilt, og båten går inn.', 'The crew are worn out. The rest of the gear stands until they have rested, and the boat goes in.'); return; }
  log(why === 'energy' ? 'Du er tom for energi. Avslutter fisket, trekker det som skal trekkes og går inn.' : 'Mannskapet er slitne. Avslutter juksinga, trekker det som skal trekkes og går inn.', why === 'energy' ? 'You are out of energy. Stopping the fishing, hauling what is due and going in.' : 'The crew are tired. Stopping the jigging, hauling what is due and going in.');
}
// what the plan has left to bring in before it waits for an opening: fish in the hold, or gear in the sea that it hauls (its own fields', and
// what plan2Old takes; not the wrasse pots or a string she cannot haul, which would keep her from ever saying that it is closed)
function plan2ToBring(o, H){ if (holdTotal() >= 0.5) return true; if (!mySets().length) return false; const st = plan2State(o);
  return st.sets.some(s => !s.found && o.places.some(q => q.id === String(s.fid || '').split('#')[0])) || plan2Old(o, st, H).some(q => !q.no); }
// the first of the plan's fields closed by the rules of the place at H (n, its number, and why), or null: one of them closed closes the plan
function plan2AreaWhy(o, H){ const kind = p2Kind(o); let n = 0;
  for (const f of o.places){ if (f.k !== 'felt') continue; n++; const why = ruBlockMsg({p:f, len:BOAT.len, gear:o.rig === 'teiner' ? 'teiner' : kind, sp:kind === 'teine' ? potSp(undefined, undefined, f) : null, H}); if (why) return {n, why}; }
  return null; }
// the rules at an hour: a closed place, or the cod quota used up (as drRulesWhy in 06d-plan-felles.js, with the quota), and the first day within a month a closed place opens
function plan2RulesWhy(o, H, placesOnly){
  const kind = p2Kind(o), hand = !(S.equip && S.equip.jukse > 0), F = o.places.filter(q => q.k === 'felt'), J = o.places.filter(q => q.k === 'juks');
  // (with gear of hers standing she hauls it first, and sets nothing again, and what is in the hold is landed: planDay, p2Shut)
  const done = () => placesOnly || !plan2ToBring(o, H);
  { const w = plan2AreaWhy(o, H); if (w && done()) return {k:'closed', fix:'places', no:'Felt ' + w.n + ' er stengt: ' + w.why, en:'Field ' + w.n + ' is closed: ' + w.why}; }
  // (monkfish nets in the closed season: when no field can be set, nothing of hers stands and there is no jig besides, 06g-plan2.js P2BRF)
  if (kind === 'garn' && F.length && !(p2Jig(o) && J.length)){ const T = p2NetTys(o, placesOnly ? [] : mySets(), H); if (F.every(f => (T[f.id] === 'breiflabb' || (placesOnly && !T[f.id] && mySets().some(s => netTy(s) === 'breiflabb'))) && p2BrfShut(f, H, o)) && done()) return {k:'closed', fix:'places', no:P2BRF[0][0].toUpperCase() + P2BRF[0].slice(1) + '.', en:P2BRF[1][0].toUpperCase() + P2BRF[1].slice(1) + '.'}; }
  // (a plan with gear and the jig besides, Driftsplan 3: a jig place closed by the rules stops nothing, the day passes it by, planDay; the
  // independent check 09.12.2026: one closed jig place held a line plan for up to a month with the line in the sea)
  if (p2Jig(o) && !(o.v === DRV3 && kind)) for (const [i, j] of J.entries()){ const why = ruBlockMsg({p:j, len:BOAT.len, gear:'juksa', sp:null, hand, H}); if (why) return {k:'closed', fix:'places', no:'Juksplass ' + (i + 1) + ' er stengt: ' + why, en:'Jig place ' + (i + 1) + ' is closed: ' + why}; }
  // (the cod quota is not the plan's business, Jonas 27.10.2026: a used-up quota stopped a halibut line plan. Cod over the bycatch share is confiscated at the landing, as the rules say, and the statistics show it)
  return null;
}
// the date it opens again, within a year: one closed the year round has none, and the plan stops and asks for another place. (31 days until
// D4-1b: the monkfish's five months, or a coastal cod closing of three, stopped the plan as if it were for good)
function plan2RulesOpenAt(o, H){ for (let k = 1; k <= 366; k++) if (!plan2RulesWhy(o, H + 24 * k, true)) return H + 24 * k; return null; }
// the wait for the opening, at both the places that ask: the date, and how long it is on the player's own clock when it is long
function plan2ClosedWait(o, st, at, H){ const d = gDate(at + 1), dd = d.getUTCDate() + '.' + (d.getUTCMonth() + 1) + '.', D = Math.round((at - H) / 144), l = D >= 2;   // (144 game hours in a day on the clock)
  plan2Wait(o, 'closed', st.no + ' Planen venter til ' + dd + (l ? ', om ' + D + ' døgn på klokka. Endre planen om hun skal fiske noe annet imens.' : ''), st.en + ' The plan waits until ' + dd + (l ? ', ' + D + ' days from now on the clock. Change the plan if she is to fish something else meanwhile.' : ''), Math.min(at, H + 24), at); }
// ---- the engine: each minute, on each vessel (05-vessels.js calls it)
let P2_DEPTH = 0;
function plan2Step(H){
  const o = plan2Ops(), b = S.boat;
  // every vessel's minute (vesselStep): a boat on the halibut pilk in its closed season or without the halibut gear goes back to the fly hooks,
  // as the catch already counts it (targetF); else the halibut pilk wore and the rules asked for halibut, the chart red everywhere (#327, #291)
  if (S.target === 'kveite' && (!b.kgear || kveiteClosed(H))) S.target = 'mix';
  if (!o || !o.on) return;
  plan2Tick(o, H, plan2Minute(o, H, b));
}
// the plan's minute; says where the plan is for its log (#539): the silent states as they are, a wait as w:<its key>
function plan2Minute(o, H, b){
  if (!o.held && drTook()){ o.held = {t:S.t}; o.p3j = null; if (o.run) o.run.wait = null;   // (p3j: a jigging you took over is not the plan's to judge, 06k-plan3.js plan3JigWatch)
    log('Du har tatt over båten. Driftsplanen venter til du gir den tilbake.', 'You have taken the boat over. The plan waits until you give her back.');
    plan2Note(o, 'held', S.plan ? 'route' : 'helm', 'Du tok over båten, og planen venter til du gir den tilbake.', 'You took the boat over, and the plan waits until you give her back.'); }
  if (o.held) return 'held';
  if (b.hove) return 'hove';   // lying to in the storm (05-vessels.js lieTo): the plan waits until it eases and she goes on (H2c)
  if (typeof mobWater === 'function' && mobWater()) return 'mob';   // a man overboard: the plan waits until she is up (14b-sikkerhet.js)
  if (o.v === DRV3) plan3JigWatch(o);   // (a jig place whose catch fell is searched again, 06k-plan3.js)
  if (plan2MeIn(o, b, H)) return S.plan && S.plan.ops && !S.plan.returning ? 'sea' : 'w:' + o.run.wait.k;
  if (S.plan && S.plan.ops){ plan2Sea(o, H); return 'sea'; }
  const g = plan2Guard(b); if (g) return 'g:' + g;
  if (b.status === 'port' && b.landWait && b.port === b.landWait) return 'land';
  plan2MeRest(o, H);
  if (plan2Late(o)) return 'stop';
  if (o.hold && H < o.hold) return 'w:' + (o.run && o.run.wait ? o.run.wait.k : 'hold');
  if (!plan2Made(o)){ if (plan2Building(o)) return 'w:make'; const C = plan2Check(o); if (!C.ok){ plan2Stop(o, 'check', C.errors[0], C.errors[0]); return 'stop'; }
    plan2Wait(o, 'make', 'Lager planen på nytt …', 'Making the plan again …', H + 1 / 60); plan2Make(o, plan2MakeFail(o, S.cur)); return 'w:make'; }
  // a trip that ended where it should (at anchor), or anywhere else (a stop at sea, a takeover): the day goes on from here
  if (o.run && o.run.trip){ const tr = o.run.trip; o.run.trip = null; plan2Caught(o, tr); if (tr.sok) plan3SokEnd(o, tr, H); if (tr.anchor && b.anch) o.run.i = tr.to + 1; else o.run.replan = true; }
  P2_DEPTH = 0; plan2Decide(o, H);
  return 'act';
}
// a way that took longer to find than the time away waits for it (drWaiting, DRBUSY_MAX): the plan stops and says so, rather than play the
// rest of the time away «Finner veien …» (V3 A in docs/planer/fangst-lik.md). The search goes on, so the next Start has its way
function plan2Late(o){
  if (!DRLATE.has(S.cur)) return false; if (!DRBUSY.has(S.cur)){ DRLATE.delete(S.cur); return false; }
  if (!o.run || !o.run.wait || o.run.wait.k !== 'route') return false;
  DRLATE.delete(S.cur); plan2Stop(o, 'slow', 'Det tok for lang tid å finne veien på denne enheten. Vent litt og start planen igjen, så leter den videre.', 'It took too long to find the way on this device. Wait a little and start the plan again, and it goes on searching.'); return true;
}
// what keeps the plan from its day at the quay or lying still, in the order the engine asks it; null when nothing does
const plan2Guard = b => !['port', 'idle'].includes(b.status) ? 'st:' + b.status : shelterBusy() ? 'shelter' : S.plan ? 'route' : b.land ? 'landing' : b.shift ? 'shift' : b.status === 'port' && portBusy(b) ? 'busy' : null;
function plan2Decide(o, H){
  if (++P2_DEPTH > 40) return;
  const b = S.boat, r = o.run;
  if (!r || !r.day || r.replan || r.i >= r.day.steps.length) return plan2Boundary(o, H);
  const s = r.day.steps[r.i], here = plan2Here(o), atM = !!here.port && here.port === o.M, atH = here.port === o.home || (!!o.homeA && !here.port && dist(b.pos, o.homeA) < 0.4);
  const next = () => { r.i++; r.wait = null; o.hold = 0; plan2Decide(o, H); };
  switch (s.k){
    case 'avgang': if (P2_KAI.has(r)) return next(); return plan2Go(o, H, r.i + 1);   // (P2_KAI: only the chores at the plant where she lies, no trip, plan2NewDay)
    case 'sett': case 'trekk': case 'juks': case 'vent': case 'sok': return plan2Go(o, H, r.i);
    case 'lever':
      if (!atM) return plan2Go(o, H, r.i);
      if (holdTotal() < 0.5) return next();
      if (!mottakOpen(H)){ plan2Wait(o, 'open', 'Venter på at mottaket åpner.', 'Waiting for the plant to open.', H + 1); return; }
      if (startLanding(true)) return;   // the landing note comes with plan2Report, which steps on
      if (holdTotal() >= 0.5) o.landFail = S.t;   // (refused: the ocean vessel's day does not try again at once, planDayAuto)
      return next();
    case 'agn': if (!atM) return plan2Go(o, H, r.i); plan2Bait(o, s); return next();
    case 'behold': case 'vakt': case 'lagvakt': return next();
    case 'hjem': if (atH) return next(); return plan2Go(o, H, r.i);
    case 'egning': plan2Egn(o, s); return next();
    // (Skippertak: no rest, only the baiting when there is any, s.ready after s.t; at full speed she is home before the hour the day
    // reckoned with, and waiting for that hour was a rest of its own; Jonas 06.11.2026)
    case 'hvile': { const until = skipOn() ? (s.ready != null && s.ready > s.t + 1e-6 ? s.ready : H) : s.until == null ? H : s.until; if (H < until - 1 / 60 || !drRested()){ const at = Math.max(until, H); const me = meAboard(); plan2Wait(o, 'rest', (me ? 'Mannskapet og du hviler til kl. ' : 'Mannskapet hviler til kl. ') + driftClock(driftHod(at)) + '.', (me ? 'The crew and you rest until ' : 'The crew rest until ') + driftClock(driftHod(at)) + '.', H < until ? until : H + 0.5); return; } return next(); }
    case 'ut': r.i = r.day.steps.length; return plan2Boundary(o, H);
  }
  return next();
}
// you aboard and the plan lying a while where you can rest (the naust, a rorbu, the bunk at anchor): you go in by yourself, as Autonav
// does at a rorbu (dock), with the game open or closed (catchUp plays this minute by minute); the rorbu's night is paid as when you go in
// yourself (restStart, 15-energy.js), and without the money it is on credit. The departure ends the rest.
// (U11, Jonas 05.11.2026: «så lenge mannskapet og brukeren får den søvnen de trenger»)
function plan2MeRest(o, H){
  if (!meAboard() || S.tut || S.energy == null || S.energy >= 98 || resting() || asleep() || energyOff()) return;
  const r = o.run, w = r && r.wait, b = S.boat, where = restWhere(b);
  if (!where || (where === 'koye' && (p2Watch(o) || !b.anch))) return;   // (round the clock the watches have the bunk, plan2WatchTick)
  if (!w || !(w.k === 'energy' || (w.until != null && w.until - H >= 1))) return;   // (not for a wait of minutes: a rorbu night for nothing)
  if (!restStart(w.k === 'energy') && w.k === 'energy') o.hold = 0;   // (in: the departure reckons the hour again now, by the rest's rate)
}
// Skippertak given (15-energy.js giveSkip; Jonas 06.11.2026, «Døgnet rundt»): the plans of the whole fleet go on at once, without a reload:
// the holds and the waits for the rest, your energy and the hour are let go, and in port a day not yet begun (or one laid short for
// tired hands) is laid again, rested. A trip under way goes on, and the day is laid again where it ends, as always; a rest at the end
// of a day waits only for the baiting ('hvile', s.ready)
// (each vessel's own plan read where it lies, vget, without binding the vessel: a purchase must never fail on a vessel half made)
function plan2SkipGiven(){
  for (const v of S.fleet && S.fleet.length ? S.fleet : [{id:S.cur}]){
    const o = vget(v, 'ops'), pl = vget(v, 'plan'); if (!o || !p2IsPlan(o) || !o.on) continue;
    o.hold = 0; const r = o.run; if (!r) continue;
    if (r.wait && ['rest', 'energy', 'dep'].includes(r.wait.k)) r.wait = null;
    const s = r.day && r.day.steps[r.i]; if (!(pl && pl.ops) && !r.trip && !(s && s.k === 'hvile')) r.replan = true;
  }
}
// when the day is done: its end (the rest included), or with Skippertak on only the baiting's, else now (a day laid before it was bought
// had the rest in its end, and at full speed she is home before the hour the day reckoned with)
function p2DayEnd(d){ if (!skipOn()) return d.end; const h = d.steps.find(s => s.k === 'hvile'); return h && h.ready != null && h.ready > h.t + 1e-6 ? Math.min(d.end, h.ready) : 0; }   // (0: nothing to wait for, she goes now)
// the day's end: the next day at the hour (or now, round the clock, or when the day must be made again from where she lies)
function plan2Boundary(o, H){
  const r = o.run;
  if (r && r.day && !r.replan && r.closed !== r.t0){ r.closed = r.t0; plan2CostDay(o, r); }
  if (r && !r.day && !r.replan && r.wait && r.wait.k === 'wx' && H < (r.wait.until || 0) - 1 / 60) return;
  // the gear fetched (o.fetch, the page): the plan is off when nothing stands in the sea, else another day of hauls, from now
  // (what she cannot haul, plan2Old, is no reason to go on: said, and off; the snow crab strings, a field q.id#k each, are all its own day's, planDaySno)
  if (o.fetch && !p2Sno(o) && mySets().length && holdTotal() < 0.5 && !mySets().some(s => o.places.some(q => q.id === s.fid))){ const L = plan2Old(o, plan2State(o), H); if (!L.some(q => !q.no)){ const n = mySets().map(s => s.n + ' ' + unitName(s.kind, s.n)).join(', '), w = [...new Set(L.map(q => q.no))].join('; '), we = [...new Set(L.map(q => q.en))].join('; ');
    o.on = false; o.fetch = null; o.run = null; plan2Say(o, 'Planen kan ikke hente det som står igjen (' + n + ')' + (w ? ': ' + w : '') + '. Driftsplanen er av.', 'The plan cannot fetch what is left (' + n + ')' + (we ? ': ' + we : '') + '. The plan is off.'); return; } }
  if (o.fetch){ if (!mySets().length && holdTotal() < 0.5){ o.on = false; o.fetch = null; o.run = null; if (!o.retire) plan2Say(o, 'Redskapet er hentet. Driftsplanen er av.', 'The gear is fetched. The plan is off.'); return; } return plan2NewDay(o, H); }
  if (p2Watch(o)) return plan2NewDay(o, H);
  // a day made again from where she lies (a shelter, a takeover, a port that was not the step's): at once while the crew and you have
  // a day's work left, else after the rest and at the hour, like any day (GUI review F2: a day made again late at night went out again)
  const spent = r && r.replan ? plan2Spent(o, H) : 0;
  if (r && r.replan && !spent) return plan2NewDay(o, H);
  const from = spent ? H + spent : r && r.day ? p2DayEnd(r.day) : H, dep = plan2NextDep(o, H, from);
  // the rules at the next departure: a closed place waits for its date, a used-up quota stops the plan now, not tomorrow morning
  { const st = plan2RulesWhy(o, dep); if (st){ if (st.k === 'closed'){ const at = plan2RulesOpenAt(o, dep); if (at != null){ plan2ClosedWait(o, st, at, H); return; } } plan2Stop(o, st.k, st.no, st.en, st.fix); return; } }
  // (your rest is needed and she lies at sea, not at anchor: the plan gives you no bunk there (plan2MeRest), so home first; before, she
  // waited out there hour after hour, your energy ran down to 0 and the gear stood, tilbakemelding #1653)
  // (and lying at a quay with no rest for you: to the nearest place that has, plan2BedGo)
  if (spent && meAboard() && S.energy < DRP2.enMin + DRP2.enH * DRP2.minDay && !S.boat.anch && !resting() && (plan2WxHome(o, H, null) || plan2BedGo(o, H))) return;
  // (who rests: with you worn out it said the crew did, also alone aboard)
  const who = !spent ? ['', ''] : !(meAboard() && S.energy != null && S.energy < p2MeNeed() - 0.5) ? ['Mannskapet hviler. ', 'The crew rest. '] : crewAboard(null, true).length ? ['Mannskapet og du hviler. ', 'The crew and you rest. '] : ['Du hviler. ', 'You rest. '];
  if (H < dep - 1 / 60){ plan2Wait(o, 'dep', who[0] + 'Neste tur går kl. ' + driftClock(driftHod(dep)) + (dep - H > 20 ? ' i morgen' : '') + '.', who[1] + 'The next trip goes at ' + driftClock(driftHod(dep)) + (dep - H > 20 ? ' tomorrow' : '') + '.', dep); if (spent) r.replan = true; return; }
  plan2NewDay(o, H);
}
// the rest a day made again needs first (day rhythm): 0 while the crew and you have DRP2.minDay of work left, else the hours until the
// crew are rested (DRP2.rested) where she lies; your own energy is the departure's (plan2Go)
function plan2Spent(o, H){
  if (p2Watch(o) || skipOn()) return 0;
  const st = plan2State(o), here = plan2Here(o);
  const left = Math.min(...st.crew.map(c => (DRP2.tired - c.fat) / Math.max(1, c.rate || DRP2.fatH)), st.me.aboard ? (st.me.energy - DRP2.enMin) / DRP2.enH : Infinity);
  // (she went in for your rest, plan2WxHome and plan2BedGo, and there is rest here: slept out to a full day's energy also when a couple of
  // hours were left. Out again on just what the short day took, she was short of it at sea, turned in and paid another night, 31.12.2026)
  const w = o.run && o.run.wait, inn = w && w.k === 'mehome' && st.me.aboard && here.port ? p2MeRestH(st.me.energy, p2MeRate(here.port)) : 0;
  if (!(left < DRP2.minDay)) return inn ? Math.max(0.5, inn) : 0;
  const fat = st.crew.length ? Math.max(...st.crew.map(c => c.fat)) : 0, where = S.boat.anch ? 'anker' : here.port && plan2RestOk(here.port) ? 'bunks' : 'quay';
  const meH = st.me.aboard ? p2MeRestH(st.me.energy, S.boat.anch ? p2MeRate(null, true) : p2MeRate(here.port)) : 0;   // (and you, U11)
  return Math.max(0.5, (fat - DRP2.rested) / p2RestRate(where), meH);
}
const P2_KAI = new WeakSet();   // the runs that only do the chores at the quay (plan2NewDay); not saved
function plan2NewDay(o, H){
  const st = plan2State(o), timing = {}, day = planDay(o, H, st, timing), r0 = o.run;
  o.run = {day, i:0, t0:H, dayN:(r0 && r0.dayN || 0) + 1, cost0:S.stats.costs, trip:null, wait:day.auto && r0 && r0.wait && (r0.wait.k === 'wx' || (day.sno && r0.wait.k === 'idle')) ? r0.wait : null, closed:null};   // (the ocean vessel's wait for the weather is said once while it lasts, H2c; the snow crab's wait for the season, the quota or the soak too, H3c)
  if (o.t0 == null) o.t0 = S.t;
  // (the ocean vessel's hold past DRP2.hav.full when the day is laid, not in the middle of a trip (plan2Sea): the same word to the player, once
  // a full hold; o.fullSaid goes when she has landed)
  const full = day.auto && !day.sno && st.hold >= DRP2.hav.full * st.cap, M = (portById(o.M) || {name:'mottaket'}).name, pc = Math.round(100 * st.hold / st.cap);
  if (full && !o.fullSaid){ o.fullSaid = true; log('Lasten er ' + pc + ' % full. ' + (st.sets.length ? 'Trekker det som står inn på magasinene, så går skipet til ' : 'Skipet går til ') + M + '.', 'The hold is ' + pc + ' % full. ' + (st.sets.length ? 'Hauling what stands back to the magazines, then the ship goes to ' : 'The ship goes to ') + M + '.'); }
  else if (!full) o.fullSaid = null;
  // (round the clock, lying at the plant with nothing to sail: the chores there (a landing, bait, baiting) are done once, with no trip
  // (P2_KAI, plan2Decide), and then she waits. The mark is the run itself in P2_KAI, kept in this session only and never saved: a run
  // read from a save is not in it, so after a reload the chores may be tried once more. Before 20.12.2026 such a day was sailed: cast off, moored at the plant with an empty hold,
  // and the next day laid at once, every few minutes while the nets soaked or the line had no bait, B1 in docs/planer/balanse-redskap.md)
  const kai = p2Watch(o) && !day.auto && !day.sno && !!o.M && plan2Here(o).port === o.M && !day.steps.some(s => P2_SEA.includes(s.k));
  const chores = kai && !(r0 && P2_KAI.has(r0)) && (holdTotal() >= 0.5 || day.steps.some(s => s.k === 'agn' || s.k === 'egning'));
  if (chores) P2_KAI.add(o.run);
  // a day with nothing to sail waits for the next: the reasons are the day's own
  if ((kai && !chores) || !day.steps.some(s => ['sett', 'trekk', 'juks', 'vent', 'lever', 'agn'].includes(s.k) || (s.k === 'hjem' && !plan2Here(o).port))){
    // (the baiting the day holds at home is done now, where she lies: before, a line plan with the tubs unbaited and the bait aboard waited
    // for baited tubs and never baited them, «Ikke noe å gjøre i dag: lina er ikke egnet» every day, tilbakemelding #1419)
    const eg = day.steps.find(s => s.k === 'egning'); if (eg) plan2Egn(o, eg);
    // (round the clock she comes here without the look ahead in plan2Boundary: nothing to sail because the season is closed waits for its date)
    { const cl = p2Sno(o) ? null : plan2RulesWhy(o, H), at = cl && cl.k === 'closed' ? plan2RulesOpenAt(o, H) : null; if (at != null){ o.run.i = day.steps.length; plan2ClosedWait(o, cl, at, H); return; }
      if (cl && cl.k === 'closed'){ plan2Stop(o, cl.k, cl.no, cl.en, cl.fix); return; } }   // (closed the year round: another place is needed)
    const egn = p2Kind(o) === 'line' && !!S.pgear && S.pgear.shore.some(j => j.kind === 'egnself' || (j.kind === 'egn' && j.ready > S.t)), one = a => [...new Set(a)].join('; ');   // (the tubs away being baited; a reason once, not once a field)
    const why = one(day.skipped.map(x => x.no)) || day.why[0], whyEn = one(day.skipped.map(x => x.en)) || day.why[1];
    // Snow crab days already carry their own deadline. At the coastal quay, wake for the haul or the baiting, whichever comes first.
    const idleUntil = day.sno ? day.idleUntil : timing.idleUntil, done = kai && egn && jobsDone();
    const until = done ? Math.min(idleUntil ?? Infinity, Math.max(H + 5 / 60, done / 60 + 1 / 60)) : idleUntil ?? plan2NextDep(o, H + 0.5, H + 0.5);
    // (a day empty only because your energy is too low is a wait for your energy: you rest, and Skippertak lets it go, plan2SkipGiven)
    o.run.i = day.steps.length; plan2Wait(o, !egn && day.meShort && !day.skipped.length ? 'energy' : 'idle', egn ? 'Lina egnes nå, og settes på neste tur.' : 'Ikke noe å gjøre i dag: ' + why + '.', egn ? 'The line is being baited now, and goes out on the next trip.' : 'Nothing to do today: ' + whyEn + '.', until); return;
  }
  o.hold = 0; plan2Decide(o, H);
}
// the day's costs (diesel, bait, baiting, the crew's shares are in the landing) go to its date
function plan2CostDay(o, r){ const d = gDate(r.t0).toISOString().slice(0, 10), D = plan2StatDay(o, d), c = Math.max(0, Math.round(S.stats.costs - (r.cost0 || S.stats.costs))); D.cost += c; const M = o.stats.sum; M.cost = (Number.isFinite(M.cost) ? M.cost : o.stats.days.reduce((a, x) => a + (x.cost || 0), 0) - c) + c; }   // (a sum started as {fuel, bait, egn} by plan2New: made again from the days kept)
// what a trip caught, landed or kept aboard: the statistics count the catch on the day she comes in, not only the landings (a plan
// that lands when the hold is full, shows the days fished before the first landing)
function plan2Caught(o, tr){ if (!tr || tr.kg0 == null) return; const kg = Math.round(holdTotal() - tr.kg0); if (kg <= 0) return; const D = plan2StatDay(o, gDate(S.t / 60).toISOString().slice(0, 10)); for (const X of [D, o.stats.sum]){ X.caught = (X.caught || 0) + kg; X.out = (X.out || 0) + 1; } }
function plan2StatDay(o, d){ let D = o.stats.days.find(x => x.d === d); if (!D){ D = {d, trips:0, kg:0, kr:0, lott:0, cost:0, conf:0, sp:{}, port:{}}; o.stats.days.push(D); while (o.stats.days.length > 60) o.stats.days.shift(); } return D; }
// ---- a trip: the steps from i0 to the next port call, as waypoints on the kept legs
// the heading a string is tried on first where the place has none of its own: the way she comes in to it by the plan's own points, so it lies
// the same with the game open (the manoeuvring model brings her in on another course) and shut (docs/planer/fangst-lik.md, V1 A). A build
// from before does not know it and goes by the boat's course, as it did. Rounded to a degree; north when there is nothing to come from.
// It lies in the trip (S.plan.wps[].act.dir) and so in the player's save, kystfiske_v2: player data, `hoy` in tools/ci/risiko.py (Jonas said
// yes to the field and to the test address 31.12.2026; the release to the players waits for him)
function plan2SetDir(wps, from, a){
  for (let k = wps.length; k >= 0; k--){ const p = k ? wps[k - 1] : from; if (p && dist(p, a) > 0.05) return Math.round(Math.atan2(a.x - p.x, -(a.y - p.y)) * 180 / Math.PI) * Math.PI / 180; }
  return 0;
}
function plan2Trip(o, D, i0){
  const here = plan2Here(o), kind = p2Kind(o), auto = !!D.auto, wps = [], need = [], pts = here.port ? [here.p] : []; let prev = here.p, prevPort = here.port, h = 0, to = i0, kindK = 'fish', noJig = false, ended = false;
  // (out at sea the first leg begins where she lies, and the legs are kept by their ends to the metre (drLK): she drifts while it is
  // fetched, and the next try asked for a new leg from a new point, for ever: «Driftsplan sier "leter etter rute" i evigheter når man
  // prøver å starte den mens man ligger ute på havet», tilbakemelding #166, 18.11.2026. The point it was asked from is kept, o.seaFrom,
  // and used while she is within 300 m of it)
  if (!here.port){ const f = o.seaFrom; if (f && dist(here.p, f) < 0.3) prev = {x:f.x, y:f.y}; else o.seaFrom = {x:here.p.x, y:here.p.y}; }
  // (Driftsplan 3, DP3-2: the gear stands at the spot the search found, q.at, a straight hop in clean water from the field's fixed point,
  // whose legs are kept; she goes to the point, hops to the spot, and back to the point before the next leg. atQ: the place she is at the spot of)
  // (the autoline too since DP3-4; the snow crab's strings stand round the spot themselves, p2SnoLenke)
  const v5 = o.v === DRV3 && !D.sno, vv5 = Math.max(1, BOAT.vcruise || 7); let atQ = null, sokAt = null, sokIds = null, sokEnd = null;
  // (the spot is where the string starts, q.st, laid with its middle where the fish stood, q.at; a jig place has q.at only)
  const spot = q => q.st || q.at;
  // (at the far end of a field's string, where a haul ends and a trip cut after a haul that fell begins, plan3HaulWatch: back along the
  // string to its start, which is clean, rather than a straight line from out there)
  const endOf = q => q.st && q.at ? {x:2 * q.at.x - q.st.x, y:2 * q.at.y - q.st.y} : null;
  if (v5 && !here.port){ let q = o.places.find(x => spot(x) && dist(here.p, spot(x)) < 0.05); if (q){ atQ = q; prev = {x:spot(q).x, y:spot(q).y}; }
    else if ((q = o.places.find(x => endOf(x) && dist(here.p, endOf(x)) < 0.1))){ wps.push({x:q.st.x, y:q.st.y, port:null, fish:0, leia:true}); h += kmTrue(here.p, q.st) / (Math.max(1, BOAT.vcruise || 7) * NM); atQ = q; prev = {x:q.st.x, y:q.st.y}; } }
  const back = () => { if (!atQ) return 0; const q = atQ; atQ = null; if (dist(prev, q) < 0.005) return 0; wps.push({x:prev.x, y:prev.y, port:null, fish:0, leia:true}); const hh = kmTrue(prev, q) / (vv5 * NM); prev = {x:q.x, y:q.y}; prevPort = null; return hh; };
  // (a leg from a place at sea begins at the place itself: she has drifted off it while fishing, and the kept leg is safe from the place, not from wherever she lies)
  const leg = (p, port) => { const hb = back(); return hb + leg0(p, port); };
  const leg0 = (p, port) => { let L = drLeg(o, prev, prevPort, p, port);
    // (from where she lies at sea with no kept leg (the ocean vessel's day is laid where her last string ended, kilometres off the place,
    // H2c): straight over open water to the nearest place with a kept leg on, rather than a search out there)
    if (!L && !prevPort && auto){ const via = o.places.map(q => ({q, d:dist(q, prev)})).sort((x, y) => x.d - y.d).find(x => { if (!drLeg(o, x.q, null, p, port)) return false; try { return !groundCheck(prev, x.q); } catch (e){ return false; } });
      if (via){ if (wps.length) wps.push({x:prev.x, y:prev.y, port:null, fish:0, leia:true}); const h0 = drH(dist(prev, via.q)); prev = {x:via.q.x, y:via.q.y}; prevPort = null; L = drLeg(o, prev, null, p, port);
        wps.push({x:prev.x, y:prev.y, port:null, fish:0, leia:true}); for (const q of L.w) wps.push({x:q[0], y:q[1], port:null, fish:0, leia:true}); prev = p; prevPort = port || null; return h0 + L.h; } }
    if (!L){ need.push({a:prev, ap:prevPort, b:p, bp:port || null}); prev = p; prevPort = port || null; return 0; } if (!prevPort && wps.length) wps.push({x:prev.x, y:prev.y, port:null, fish:0, leia:true}); for (const q of L.w) wps.push({x:q[0], y:q[1], port:null, fish:0, leia:true}); prev = p; prevPort = port || null; return L.h; };
  // to a place: on its fixed point by the kept leg, then the hop to its spot; the point of the act is returned
  const goQ = q => { const a = v5 ? spot(q) : null; if (!a){ h += leg(q); return q; } if (atQ && atQ.id === q.id) return a; h += leg(q); wps.push({x:q.x, y:q.y, port:null, fish:0, leia:true}); h += kmTrue(q, a) / (vv5 * NM); prev = {x:a.x, y:a.y}; prevPort = null; atQ = q; return a; };
  const P = id => o.places.find(q => q.id === id) || plan2OldAt(id), jn = new Set(D.steps.slice(i0).filter(s => s.k === 'juks' && s.pid).map(s => s.pid)).size; let jc = 0;
  // (the snow crab vessel, H3c: the strings of a field lie a kilometre or so apart round its point, so she goes among them in straight
  // hops, to the field by its kept leg and away from it by its point again; fieldAt is the field she is among the strings of)
  const sno = !!D.sno, vv = Math.max(1, BOAT.vcruise || 7); let fieldAt = null;
  if (sno && !here.port){ const f = o.places.filter(q => q.k === 'felt').map(q => ({q, d:dist(q, prev)})).sort((a, c) => a.d - c.d)[0]; if (f && f.d < DRP2.sno.near) fieldAt = f.q; }
  const hop = (q, p) => { let hh = 0; if (!fieldAt || fieldAt.id !== q.id){ hh += leave(); hh += leg(q); fieldAt = q; } hh += kmTrue(prev, p) / (vv * NM); if (dist(prev, p) > 0.01) wps.push({x:prev.x, y:prev.y, port:null, fish:0, leia:true}); prev = {x:p.x, y:p.y}; prevPort = null; pts.push(p); return hh; };
  const leave = () => { if (!sno || !fieldAt) return 0; const c = {x:fieldAt.x, y:fieldAt.y}; let hh = 0; if (dist(prev, c) > 0.01){ wps.push({x:prev.x, y:prev.y, port:null, fish:0, leia:true}); hh = kmTrue(prev, c) / (vv * NM); prev = c; prevPort = null; } fieldAt = null; return hh; };
  const snoAt = s => { const x = s.fid ? mySets().find(z => z.fid === s.fid) : null; return x ? {x:x.a.x, y:x.a.y} : s.ln != null && P(s.pid) ? p2SnoLenke(P(s.pid), s.ln).a : null; };
  for (let i = i0; i < D.steps.length && !ended; i++){
    const s = D.steps[i]; to = i;
    if (sno && (s.k === 'sett' || s.k === 'trekk' || s.k === 'vent') && s.ln !== undefined){
      const q = P(s.pid) || o.places.find(z => z.k === 'felt'), pv = D.steps[i - 1];
      if (s.k === 'sett' && pv && pv.k === 'trekk' && pv.pid === s.pid && pv.ln === s.ln) continue;   // (set out again by the haul)
      const L = s.k === 'sett' && s.ln != null ? p2SnoLenke(q, s.ln) : null, p = L ? L.a : snoAt(s); if (!p || !q) continue;
      h += hop(q, p);
      if (s.k === 'sett'){ wps.push({x:p.x, y:p.y, port:null, fish:0, act:{op:'cycle', kind, n:s.n, fid:L.fid, final:true, only:'set', spec:null, hdg:L.hdg}}); h += s.h; }
      else if (s.k === 'trekk'){ wps.push({x:p.x, y:p.y, port:null, fish:0, act:{op:'cycle', kind, n:s.n, fid:s.fid, final:!s.reset, only:'haul', due:s.now ? null : s.due != null ? s.due : s.t}}); h += s.h; }   // (s.now: hauled on arrival, before the soak is up)
      else { wps.push({x:p.x, y:p.y, port:null, fish:Math.max(0.1, Math.round((s.until - s.t) * 10) / 10)}); noJig = true; h += s.until - s.t; }
      continue;
    }
    if (sno && (s.k === 'lever' || s.k === 'agn' || s.k === 'hjem')) h += leave();
    // (Driftsplan 3: the haul and the set again are two visits, so a haul that fell can send her searching before the gear goes out, plan3HaulWatch)
    // (the autoline is set again by the haul from the hauling port as before, also on Driftsplan 3: a field is one string of up to 13 km,
    // and the haul that fell is not searched again on the ocean vessels)
    if (s.k === 'sett'){ const q = P(s.pid), pv = D.steps[i - 1]; if ((!v5 || auto) && pv && pv.k === 'trekk' && !pv.old && pv.pid === s.pid && (kind !== 'line' || s.again)) continue;   // nets, pots and the autoline are set again by the haul
      const a = goQ(q); pts.push(a); wps.push({x:a.x, y:a.y, port:null, fish:0, act:{op:'cycle', kind, n:s.n, fid:s.pid, final:true, only:'set', spec:kind === 'line' ? {lk:s.lk || q.lk || 'hyse'} : null, hdg:q.hdg != null ? q.hdg : null, ...(q.hdg == null ? {dir:plan2SetDir(wps, here.p, a)} : {})}}); h += s.h; }
    else if (s.k === 'trekk'){ const q = P(s.old || s.pid); if (!q) continue; const a = goQ(q); pts.push(a);   // (a string from before that is no longer in the sea, plan2OldAt)
      if (s.wait > 1 / 60){ wps.push({x:a.x, y:a.y, port:null, fish:Math.max(0.1, Math.round(s.wait * 10) / 10)}); if (!p2Jig(o)) noJig = true; h += s.wait; }   // she is there before the soak is up: jigs (or waits) by the gear until then
      wps.push({x:a.x, y:a.y, port:null, fish:0, act:{op:'cycle', kind:q.old ? q.kind : kind, n:s.n, fid:q.old ? q.fid : s.pid, final:q.old || (v5 && !auto) || !(s.reset && (kind !== 'line' || s.lk === 'auto')), only:'haul', due:s.due != null ? s.due : s.t, ...(q.old ? {old:s.old} : {})}}); h += s.h; }   // (old: the string itself; its own field id as well, for a build from before that takes the trip on from the save)
    else if (s.k === 'juks'){ const q = s.pid ? P(s.pid) : null; if (q){ const a = goQ(q); pts.push(a); } const w = {x:prev.x, y:prev.y, port:null, fish:Math.max(0.1, Math.round(s.h * 10) / 10)}; if (jn > 1 && q){ w.jc = ++jc; w.jn = jn; } wps.push(w); h += s.h; }
    else if (s.k === 'vent'){ const q = P(s.old || s.pid); if (!q) continue; const a = goQ(q); pts.push(a); wps.push({x:a.x, y:a.y, port:null, fish:Math.max(0.1, Math.round((s.until - s.t) * 10) / 10)}); noJig = true; h += s.until - s.t; }
    // (Driftsplan 3, DP3-2: the search, a trip of its own that ends in the ring when the pattern is sailed; plan3SokEnd reads it there)
    else if (s.k === 'sok'){ const K = o.sok, A0 = o.places[0], tk = K && K.track[s.tier] ? s.tier : 'basic', tr0 = K && K.track[tk], E = plan3SokEnd0(o, tk); if (!A0 || !tr0) continue;
      h += leg(A0); pts.push(A0); wps.push({x:A0.x, y:A0.y, port:null, fish:0, leia:true}); sokAt = wps.length; let p0 = A0;
      for (const c of tr0){ const p = {x:c[0], y:c[1]}; wps.push({x:p.x, y:p.y, port:null, fish:0, leia:true}); h += kmTrue(p0, p) / (vv5 * NM); pts.push(p); p0 = p; }
      wps[wps.length - 1].sok = true; prev = {x:E.x, y:E.y}; prevPort = null; sokIds = s.pids.slice(); sokEnd = E.id; ended = true; }
    else if (s.k === 'lever' || s.k === 'agn'){ const M = plan2P(o, 'M'); if (!M) continue; h += leg(M, o.M); pts.push(M); wps.push({x:M.x, y:M.y, port:o.M, fish:0}); kindK = wps.some(w => w.act || w.fish > 0) ? 'fish' : 'land'; ended = true; }
    else if (s.k === 'hjem'){ const Hp = plan2P(o, 'H'), hp = plan2Port(o, 'H'); h += leg(Hp, hp); pts.push(Hp); wps.push(hp ? {x:Hp.x, y:Hp.y, port:hp, fish:0} : {x:Hp.x, y:Hp.y, port:null, fish:0, anchor:true}); kindK = wps.some(w => w.act || w.fish > 0) ? 'fish' : 'home'; ended = true; }
    else if (s.k === 'hvile' && s.where === 'anker'){ const A = plan2P(o, 'A'); if (A){ h += leg(A); pts.push(A); wps.push({x:A.x, y:A.y, port:null, fish:0, anchor:true}); } kindK = wps.some(w => w.act || w.fish > 0) ? 'fish' : 'rest'; ended = true; }
    else if (s.k === 'hvile' && s.where === 'kai'){ const M = plan2P(o, 'M'); if (M){ h += leg(M, o.M); pts.push(M); wps.push({x:M.x, y:M.y, port:o.M, fish:0}); } kindK = wps.some(w => w.act || w.fish > 0) ? 'fish' : 'rest'; ended = true; }
    else if (s.k === 'ut'){ ended = true; to = i - 1; }
  }
  if (!wps.some(w => w.act || w.fish > 0 || w.port || w.anchor || w.sok)) return null;
  if (need.length) return {need};
  // (the weather is read where the trip works and ends, pts: not where she lies when she is already out, Jonas 17.11.2026: «det er viktig
  // at vi lager et system som sørger for at brukerne får fisket så mye som mulig ved hjelp av driftsplanen uten å bli stoppet av dumme
  // feil». Lying out in a sea over the limit, a ring in shelter let her go in to it rather than wait out there; in port the harbour counts
  // as before. A trip with no place in it reads where she is)
  if (!pts.length) pts.push(here.p);
  if (sokIds) return {wps, h, pts, to, kind:'fish', noJig:true, sok:sokAt, sokIds, sokEnd};
  // a trip with no port call after the fishing (the day ends at sea): home, or the plant round the clock
  const last = wps[wps.length - 1];
  // (the ocean vessel's day ends at sea, by her gear: the next is laid from there, planDayAuto)
  if (!last.port && !last.anchor && !auto){ if (p2Watch(o)){ const M = plan2P(o, 'M'); h += leg(M, o.M); wps.push({x:M.x, y:M.y, port:o.M, fish:0}); } else { const Hp = plan2P(o, 'H'), hp = plan2Port(o, 'H'); h += leg(Hp, hp); wps.push(hp ? {x:Hp.x, y:Hp.y, port:hp, fish:0} : {x:Hp.x, y:Hp.y, port:null, fish:0, anchor:true}); } if (need.length) return {need}; }
  return {wps, h, pts, to, kind:kindK, noJig};
}
// the queue holds the plan where its jobs can be done: at the quay, or at sea with hands free for them (10b-gearcare.js seaWork). At sea
// alone the crew's jobs wait for port (05-vessels.js jobWait), so waiting for them there waited for good (the independent check
// 02.12.2026: a save with the loading and landing still in the queue at sea, alone at anchor; they are done at the next quay)
function plan2JobsHold(){ return jobsLive().length > 0 && (S.boat.status === 'port' || (typeof seaWork === 'function' && seaWork())); }
// she is free and the step is a trip: the crew, the yard, the rules, the rig, the way and the weather, then off
// A way that was looked for and is not there (DR_NOWAY, drLegPut). Before 31.12.2026 the plan asked for it again every ten minutes for good and
// said nothing: players' boats stood so for up to seven days (D4-1b no. 5). Now, in this order:
// 1. she lies on the land or in water too shallow for her: pulled out to the nearest water where she floats, as a tap on the chart does it
//    (refloatSpot), or out to safe water, as «Sitter båten fast?» (unstuckSpot), and the plan goes on from there
// 2. round by another of the plan's places, when there is a way there and on from there (plan2Trip's first stop in a ring is its first
//    place, where the search begins; the others are a straight hop from it, but the way to them was never asked for)
// 3. she lies at sea and finds no way home either: she is shut in where she lies, and out to safe water as in 1
// 4. a place of the plan: left out of the day, which says so, and tried again the next day (plan2NoWayTo, planDay)
// 5. a harbour: said, and tried again every hour (the ice goes, the tide comes)
// Moved twice in a day at most (P2_OFF, this session only). True when it is dealt with: the caller is done for this minute
const P2_OFF = new WeakMap(), P2_RELAY = new WeakMap(), P2_NOWAY = {h:1, off:2};   // (P2_RELAY: the minute and the number of places left out when the day was last laid without them)
const plan2Dead = (o, q) => { const L = o.legs[drLK(q.a, q.ap, q.b, q.bp)]; return !!(L && L.none && DR_NOWAY.has(L) && S.t - (L.t || 0) < 60); };
function plan2Afloat(o, H, far){
  const m = P2_OFF.get(o) || [], n = m.filter(t => S.t - t >= 0 && S.t - t < 1440); if (n.length >= P2_NOWAY.off) return false;
  const near = far ? null : refloatSpot(), p0 = {x:S.boat.pos.x, y:S.boat.pos.y}, at0 = S.unstuckAt;
  if (near){ if (unstuck(near)) return false; } else { S.unstuckAt = 0; const why = unstuck(); S.unstuckAt = at0; if (why) return false; }   // (and «Sitter båten fast?» is not held back by it)
  P2_OFF.set(o, n.concat(S.t)); o.seaFrom = null; for (const k in o.legs) if (o.legs[k].none && k.split('>').some(c => { const z = c.split(','); return z.length === 2 && Math.hypot(z[0] - p0.x, z[1] - p0.y) < 0.35; })) delete o.legs[k];
  plan2Note(o, 'err', far ? 'shut' : 'land', 'Båten lå der hun ikke kom fra, og planen dro henne ut på dypt vann.', 'She lay where she could not get away, and the plan pulled her out into deep water.');
  o.hold = 0; return true;
}
function plan2NoWay(o, H, need){
  const q = need.find(x => plan2Dead(o, x)); if (!q) return false; let shut = false;
  const b = S.boat, here = plan2Here(o), mine = !here.port && b.status === 'idle' && !b.anch && !q.ap && dist(q.a, here.p) < 0.31;
  if (mine){ let dry = false; try { dry = isLand(b.pos) || (!inHarbour(b.pos) && depthF(b.pos) + tideCD(H, b.pos) < BOAT.draft); } catch (e){} if (dry && plan2Afloat(o, H, false)) return true; }
  const key = drLK(q.a, q.ap, q.b, q.bp), ask = [], vias = []; for (const c of o.places){ if (dist(c, q.a) < 0.05 || dist(c, q.b) < 0.05) continue; const A = drLeg(o, q.a, q.ap, c, null), B = drLeg(o, c, null, q.b, q.bp), d = (A && A.d != null ? A.d : dist(q.a, c)) + (B && B.d != null ? B.d : dist(c, q.b)); if (d > 3 * dist(q.a, q.b) + 10) continue;
    if (A && B) vias.push({w:A.w.concat([[+c.x.toFixed(4), +c.y.toFixed(4)]], B.w), d:Math.round(d * 1000) / 1000}); else { const l = A ? {a:{x:c.x, y:c.y}, ap:null, b:q.b, bp:q.bp} : {a:q.a, ap:q.ap, b:{x:c.x, y:c.y}, bp:null}, K = drLK(l.a, l.ap, l.b, l.bp); if ((A || B) && !o.legs[K]) ask.push({d, l}); } }
  if (vias.length){ o.legs[key] = Object.assign(vias.sort((x, y) => x.d - y.d)[0], {t:S.t}); return false; }
  if (mine){ const Hp = plan2P(o, 'H'), hp = plan2Port(o, 'H'), hq = {a:q.a, ap:null, b:Hp, bp:hp || null}, to = drLK(q.a, null, Hp, hp);
    if (key !== to && !plan2Dead(o, hq) && (!o.legs[to] || o.legs[to].none)){ plan2Wait(o, 'route', 'Finner veien …', 'Finding the way …', H + 10 / 60); drFetch(o, [hq]); return true; }
    shut = key === to || plan2Dead(o, hq); if (shut && plan2Afloat(o, H, true)) return true; }
  // (half of a way round is there: the other half is asked for, the three nearest)
  if (!shut && ask.length){ plan2Wait(o, 'route', 'Finner veien …', 'Finding the way …', H + 10 / 60); drFetch(o, ask.sort((x, y) => x.d - y.d).slice(0, 3).map(x => x.l)); return true; }
  if (!shut && (o.places.some(p => plan2NoWayTo(o, p)) || (o.run && o.run.day && o.run.day.steps.some(s => { const z = s.k === 'trekk' && plan2OldAt(s.old); return z && plan2OldNoWay(o, z); })))){
    const k = S.t + '|' + o.places.filter(p => plan2NoWayTo(o, p)).length; if (o.run && o.run.day && P2_RELAY.get(o) !== k){ P2_RELAY.set(o, k); plan2NewDay(o, H); return true; } }
  const nm = (p, id) => id ? (portById(id) || {name:'?'}).name : null, to = nm(q.b, q.bp), no = 'Planen finner ingen vei ' + (to ? 'til ' + to : 'videre') + ' for denne båten nå. Den prøver igjen hver time.', en = 'The plan finds no way ' + (to ? 'to ' + to : 'on') + ' for this boat now. It tries again every hour.';
  plan2Wait(o, 'noway', no, en, H + P2_NOWAY.h); return true;
}
function plan2Go(o, H, i0){
  const r = o.run, D = r.day, b = S.boat;
  // (the skipper or the mate has signed off: who is left aboard and fit for it is appointed, as when the plan is made, plan3Roles, and it is
  // said; before, the plan stopped with others aboard and the boat lay there until you came, D4-1b no. 6)
  const worked = D.steps.slice(i0).some(s => s.k === 'sett' || s.k === 'trekk'); let cw = plan2CrewWhy(o, worked);
  if (cw && cw.k === 'roles'){ const was = [crewSkipper(), crewMate()], R = plan3Roles(), sk = crewSkipper(), mt = crewMate();
    if (R){ const got = [sk !== was[0] ? [sk.name + ' er skipper', sk.name + ' is skipper'] : null, mt !== was[1] ? [mt.name + ' er styrmann', mt.name + ' is mate'] : null].filter(Boolean), nn = got.map(g => g[0]).join(' og '), ne = got.map(g => g[1]).join(' and ');
      plan2Note(o, 'roles', null, 'Planen utnevnte nye om bord: ' + nn + '.', 'The plan appointed new ones aboard: ' + ne + '.'); plan2Say(o, nn + ' nå. Du kan bytte under Om bord › Mannskap og drift.', ne + ' now. You can change it under Aboard › Crew and plan.'); cw = plan2CrewWhy(o, worked); } }
  if (cw){ if (cw.wait) plan2Wait(o, cw.k, cw.no, cw.en, H + 1); else plan2Stop(o, cw.k, cw.no, cw.en, cw.fix); return; }
  // (the crew's own jobs at anchor too: a string of nets mended while she rests is back aboard before she sets, 10b-gearcare.js)
  if (plan2JobsHold()){ const until = Math.max(H + 5 / 60, (jobsDone() || S.t) / 60 + 1 / 60); plan2Wait(o, 'jobs', jobsFreight() ? 'Lasta tas om bord eller i land. Går kl. ' + driftClock(driftHod(until)) + '.' : jobsCrewOnly() ? 'Mannskapet gjør ferdig arbeidet ' + (S.boat.status === 'port' ? 'på kaia' : 'om bord') + '. Går kl. ' + driftClock(driftHod(until)) + '.' : 'Verkstedet jobber på båten, så den venter.', jobsFreight() ? 'The freight goes aboard or ashore. Leaving at ' + driftClock(driftHod(until)) + '.' : jobsCrewOnly() ? 'The crew finish the work ' + (S.boat.status === 'port' ? 'at the quay' : 'aboard') + '. Leaving at ' + driftClock(driftHod(until)) + '.' : 'The yard is working on the boat, so she waits.', until); return; }
  // (the rest of the day with no fishing in it, the landing and the way home, is never held by a closed place: she waited at the plant)
  if (!p2Sno(o) && D.steps.slice(i0).some(s => P2_SEA.includes(s.k))){ const st = plan2RulesWhy(o, H); if (st){   // (the snow crab's day keeps the season and the rules itself: a string held by the ice must still come in, H3c)
      if (st.k === 'closed'){ const at = plan2RulesOpenAt(o, H); if (at != null){ plan2ClosedWait(o, st, at, H); return; } }
      plan2Stop(o, st.k, st.no, st.en, st.fix); return; } }
  // the day was laid for an earlier departure (the weather, the quay): it is made again from now, so the soak and the hours are right
  if (i0 === 1 && D.t0 < H - 0.5 && !r.remade){ r.remade = true; return plan2NewDay(o, H); }
  // with you aboard the day needs your energy: 15 % left when she is home, at 4.2 % an hour (15-energy.js ENERGY.sea)
  // (round the clock a day laid while she lies at sea, after the search in the ring or a stop out there, waits for no energy: there is
  // no rest to wait for, and the watches give you the bunk once she works again, plan2WatchTick; before, the plan stood there for days)
  if (i0 === 1 && meAboard() && S.energy != null && !(p2Watch(o) && b.status !== 'port' && restWhere(b) === 'koye')){ const seaH = D.home != null ? D.home - D.t0 : DRP2.watch, need = Math.min(100, DRP2.enMin + DRP2.enH * seaH);   // (round the clock: your watch, you sleep in the bunk the other)
    // (at sea she does not turn in for the minutes the way or a search took: half an hour's energy, out of the 15 % that is to be left)
    if (S.energy < need - (b.status === 'port' || b.anch ? 0.5 : DRP2.enH / 2)){ if (!b.anch && !resting() && plan2WxHome(o, H, null)) return;   // (no rest at sea: home first, #1653)
      const here = plan2Here(o), rate = resting() ? restRate(b) * 60 : Math.max(restRate(b) * 60, b.anch ? p2MeRate(null, true) : p2MeRate(here.port)), hours = rate > 0 ? (need - S.energy) / rate : null;   // (you go in to rest by yourself, plan2MeRest)
      if (hours == null && plan2BedGo(o, H)) return;
      if (hours == null){ plan2Wait(o, 'energy', 'Du har ' + Math.round(S.energy) + ' % energi og trenger ' + Math.round(need) + ' % til dagen. Hvil i naustet, på en rorbu eller i køya først.', 'You have ' + Math.round(S.energy) + ' % energy and need ' + Math.round(need) + ' % for the day. Rest in the boathouse, at a rorbu or in the bunk first.', H + 1); return; }
      const at = H + hours; plan2Wait(o, 'energy', 'Du må hvile til kl. ' + driftClock(driftHod(at)) + ' før dagen kan begynne (' + Math.round(S.energy) + ' % energi, dagen trenger ' + Math.round(need) + ' %).', 'You must rest until ' + driftClock(driftHod(at)) + ' before the day can begin (' + Math.round(S.energy) + ' % energy, the day needs ' + Math.round(need) + ' %).', at); return; } }
  // (a jig plan needs no rig: the jig is worked on any rig, with nets, lines or pots in the sea too (05-vessels.js), so it goes on rigged
  // as she is when she cannot re-rig; it stopped for good with nets in the sea, #627)
  if (rigOf() !== o.rig){ const why = rigSet(o.rig); if (why && RIGS[o.rig] && RIGS[o.rig].kind){ plan2Stop(o, 'rig', 'kan ikke rigge om til ' + rigName(o.rig).toLowerCase() + ': ' + why[0], 'cannot re-rig for ' + rigName(o.rig).toLowerCase() + ': ' + why[0], 'rig'); return; } }
  const T = plan2Trip(o, D, i0);
  if (!T){ r.i = D.steps.length; return plan2Boundary(o, H); }
  // (no way to or from a string that is on no place of the plan: the day is laid again without it, plan2Old)
  if (T.need && D.steps.some(s => { const q = s.k === 'trekk' && plan2OldAt(s.old); return q && plan2OldNoWay(o, q); })) return plan2NewDay(o, H);
  if (T.need){ if (plan2NoWay(o, H, T.need)) return; plan2Wait(o, 'route', 'Finner veien …', 'Finding the way …', H + 10 / 60); drFetch(o, T.need); return; }
  // the ocean vessel (H2c): out of port in anything under her lying-to limits (the grounds are many hours off); at sea the gear is worked
  // only under the plan's working limits at the places of the coming hours, else she waits by the gear, hour by hour
  if (D.auto){ const h0 = plan2Here(o), atSea = !h0.port, wx = atSea ? plan2WxAhead(o, H, Math.min(Math.max(1, T.h), 3), T.pts) : plan2WxAhead(o, H, 2, [h0.p], {wind:windLim(), hs:seaLim()});
    if (!wx.ok){ plan2WorkWait(o, H, wx, atSea ? T.pts : [h0.p], !atSea); return; } }
  // (she goes out on the next hours' forecast, DRP2.fcH; a gale later in the day sends her to shelter when it comes, plan2Shelter)
  // (and where the weather last turned her, while the trip passes it: plan2WxPts)
  const fc = Math.min(Math.max(1, T.h), DRP2.fcH), pts = D.auto ? T.pts : plan2WxPts(o, T, plan2Here(o).p), wx = D.auto ? {ok:true} : plan2WxAhead(o, H, fc, pts);
  if (!wx.ok){
    if (plan2WxHome(o, H, wx)) return;
    // (only the way holds her, the grounds are fine: said, so «Nå» does not read as wrong against the forecast for the field)
    const way = pts !== T.pts && plan2WxAhead(o, H, fc, T.pts).ok ? ['på veien ', 'on the way '] : ['', ''];
    const at = plan2WxFirstOk(o, H, Math.max(1, T.h), pts), why = wx.w > wx.wind ? ['vinden ' + way[0] + 'blir ' + fmt(wx.w, 0) + ' m/s, og grensen er ' + wx.wind + ' m/s', 'the wind ' + way[1] + 'gets to ' + fmt(wx.w, 0) + ' m/s, and the limit is ' + wx.wind + ' m/s'] : ['sjøen ' + way[0] + 'blir ' + fmt(wx.h, 1) + ' m, og grensen er ' + fmt(wx.lim, 1) + ' m', 'the sea ' + way[1] + 'gets to ' + fmt(wx.h, 1) + ' m, and the limit is ' + fmt(wx.lim, 1) + ' m'];
    if (at != null){ plan2Wait(o, 'wx', 'Venter på været: ' + why[0] + '. Går kl. ' + driftClock(driftHod(at)) + '.', 'Waiting for the weather: ' + why[1] + '. Leaving at ' + driftClock(driftHod(at)) + '.', at); return; }
    // the day is lost to the weather: the next one at the hour
    const dep = plan2NextDep(o, H + DRP2.late + 0.01, H + 1); r.i = D.steps.length; r.day = null;
    plan2Wait(o, 'wx', 'Dagen går ut: ' + why[0] + '. Neste tur går kl. ' + driftClock(driftHod(dep)) + (dep - H > 20 ? ' i morgen' : '') + '.', 'The day is lost: ' + why[1] + '. The next trip goes at ' + driftClock(driftHod(dep)) + (dep - H > 20 ? ' tomorrow' : '') + '.', dep); return;
  }
  // (a tank that does not last the trip, and no pump here: there first)
  if (plan2PumpGo(o, H, plan2WayKm(T, plan2Here(o).p), plan2LastKm(T))) return;
  if (plan3Tackle(o) !== plan3Tackle(o, true)) plan3JigWatch(o);   // (right after a landing, before the plan's next minute: the mackerel quota was taken, #1644)
  const tk = plan3Target(o);   // (#340: a plan with its own jig tackle fishes it on every trip; the halibut pilk below only for a plan without)
  if (tk) S.target = tk === 'kveite' && kveiteClosed(H) ? 'mix' : tk; else if (!meAboard() && !S.lic && b.kgear && !kveiteClosed(H)) S.target = 'kveite';
  const here = plan2Here(o);
  if (S.rest && S.rest.w === 'koye' && !p2Watch(o)) restEnd();   // up from the bunk at anchor (ashore the departure ends the rest, depart)
  S.plan = {wps:T.wps, idx:0, speed:BOAT.vmax, full:true, returning:false, depAt:null, ops:true, opsK:T.kind, unsafe:[], noJig:!!T.noJig, p2:{from:i0, to:T.to, start:{x:here.p.x, y:here.p.y, port:here.port}}};
  autoRestock(); plan2FuelTab(o);
  if (T.sokIds){ S.plan.sok = T.sok; S.plan.speed = Math.min(BOAT.vmax, BOAT.vcruise || BOAT.vmax); }   // (the first waypoint of the search's pattern, for «Nå»; the search at cruising speed, as the day reckons it)
  r.trip = {from:i0, to:T.to, t0:S.t, kg0:holdTotal(), anchor:!!T.wps[T.wps.length - 1].anchor}; if (T.sokIds){ r.trip.sok = T.sokIds; r.trip.sokEnd = T.sokEnd; } r.wait = null; o.hold = 0; o.stop = null;
  if (T.kind === 'home') log('Går hjem til ' + (portById(o.home) || {name:'?'}).name + (o.homeA && T.wps[T.wps.length - 1].anchor ? ' og legger seg til ankers' : '') + '.', 'Going home to ' + (portById(o.home) || {name:'?'}).name + (o.homeA && T.wps[T.wps.length - 1].anchor ? ' to lie at anchor' : '') + '.');
  else if (T.kind === 'land') log('Går til ' + (portById(o.M) || {name:'mottaket'}).name + ' for å levere.', 'Going to ' + (portById(o.M) || {name:'the plant'}).name + ' to land.');
  else if (T.kind === 'rest') log('Går for å hvile om bord.', 'Going to rest aboard.');
  else if (!(D.auto && !here.port)) log(meAboard() ? 'Gikk ut på driftsplanen med deg som skipper.' : (p2SkName() || '?') + ' gikk ut på driftsplanen.', meAboard() ? 'Went out on the plan with you as skipper.' : (p2SkName() || '?') + ' went out on the plan.');
  // (depart defers the departure itself while the quay is busy, S.plan.depAt; 05-vessels.js casts off then)
  if (!depart() && !(S.plan && S.plan.depAt)){ S.plan = null; r.trip = null; plan2Wait(o, 'cant', 'Båten kom ikke av sted. Prøver igjen om en halv time.', 'The boat could not leave. Trying again in half an hour.', H + 0.5); }
  else if (plan2Turn[S.cur]) delete plan2Turn[S.cur];   // (she is off: the forecast let her past where she turned)
}
// out on a trip: the soak is kept (a haul never starts before its hour), and a hold that fills lands before the day is over
// on the way to a rorbu the pump fills for what is left when the night is paid, not for all of it (Codex' review of #1186, 31.12.2026)
function plan2BedKeep(pl){ const f = S.boat.fueling, w = pl.wps[pl.wps.length - 1]; if (!f || !f.ops || !pl.returning || !pl.p2.ly || !w || !isRorbu(w.port) || rorbuPoor()) return;   // (no money for the night: it is on credit, and what there is goes on the fuel)
  // (never less than the way there takes: then it is the night that is on credit)
  const most = Math.max(f.done + Math.max(0, spendable() - RORBU.kr) / Math.max(0.1, fuelPrice()), f.done + fuelTripL(plan2FuelNm(plan2Ops(), pl)) - S.boat.fuel); if (f.liters > most + 1e-6){ f.liters = most; f.until = Math.max(S.t, f.pumpAt) + (most - f.done) / f.lpm + PUMP.stow; } }
function plan2Sea(o, H){
  const b = S.boat, pl = S.plan; if (!pl || !pl.p2) return; if (b.fueling) plan2BedKeep(pl);
  if (o.v === DRV3 && !p2Auto(o) && !p2Sno(o) && plan3HaulWatch(o, H)) return;   // (Driftsplan 3, DP3-2: a haul that fell, searched again before the set)
  if (pl.opsK === 'fish' && !pl.cut && !pl.returning && !p2Watch(o)){ if (meAboard() && S.energy != null && S.energy <= DRP2.enMin) plan2Cut(o, 'energy'); else if (drTired()) plan2Cut(o, 'tired'); }   // (round the clock: the watches rest, you in the bunk, plan2WatchTick)
  if (pl.opsK === 'fish' && pl.cut === 'tired' && !pl.returning && !b.gop && b.status === 'sailing' && !p2Watch(o) && !skipOn() && drFat() >= DRP2.worn && pl.wps.slice(pl.idx).some(w => w.act) && pl.wps.slice(pl.idx).filter(w => w.act).length > p2WornLeft(o, pl, H).size) plan2Cut(o, 'worn');
  const nx = pl.wps[pl.idx];
  // (the jig before a haul ends when the soak is up, whether she came to the grounds early or late: the haul starts at its hour)
  // (Driftsplan 3, the jig besides the gear, 09.12.2026: the haul may lie beyond the route's points from a jig place in the ring, so the
  // next stop is looked for past them, and the way to it is the route's. Before, the rule saw a route point next and let the jig run its
  // hours from when she came: at Egersund the line stood 45 minutes over its soak, played closed)
  let hx = nx, legKm = nx && b.status === 'fishing' ? kmTrue(b.pos, nx) : 0;
  if (o.v === DRV3 && b.status === 'fishing' && nx && !nx.act && !(nx.fish > 0) && !nx.port){ let a = nx; for (let k = pl.idx + 1; k < pl.wps.length; k++){ const w = pl.wps[k]; legKm += kmTrue(a, w); a = w; if (w.act || w.fish > 0 || w.port){ hx = w; break; } } }
  if (hx && hx.act && hx.act.due && b.status === 'fishing' && b.fishUntil != null && !b.gop && !b.deckStop){ const legMin = legKm / (Math.max(1, BOAT.vcruise || 7) * NM) * 60; const at = Math.max(S.t, Math.round(hx.act.due * 60 - legMin + 6)); if (Math.abs(b.fishUntil - at) > 2) b.fishUntil = at; }   // (six minutes to spare: she is never early)
  const auto = !!(o.run && o.run.day && o.run.day.auto);
  if (auto && !pl.returning){
    // the ocean vessel's gear in the weather (H2c): over the plan's working limit where she is, the haul or the set in hand stops with what
    // is over the side (the rest stands, gopAbort) and she waits by the gear; the way to the plant goes on (over her own limits she lies to)
    const W = windAt(H, b.pos), hs = hsAt(b.pos, H), over = W > o.wx.wind || hs > Math.min(o.wx.hs, seaLim());
    const work = !!b.gop || (nx && nx.act && dist(b.pos, nx) < 1) || (b.status === 'fishing' && pl.wps.slice(pl.idx).some(w => w.act));
    if (over && work){ plan2WorkStop(o, H, W, hs); return; }
    // (the snow crab vessel, H3c: the tanks of a live trip or the hold full between two hauls: the strings stand, and the day is laid
    // again from where she lies, which is the way to the plant, planDaySno)
    // (and the oldest crab of a live trip in the tanks for DRP2.sno.age days: seen in the season, the trip ran a day over while the day
    // was laid only at its end)
    if (o.run.day.sno){ const full = holdLoad() >= DRP2.sno.full * capHold(), tf = snoLive() && tankCap() > 0 && tankLoad() >= DRP2.sno.tank * tankCap();
      const old = snoLive() ? S.hold.filter(x => x.tank && x.kg > 0.5).reduce((a, x) => Math.min(a, x.hr), Infinity) : Infinity, aged = isFinite(old) && H - old >= DRP2.sno.age * 24;
      if (!b.gop && pl.wps.slice(pl.idx).some(w => w.act) && (full || tf || aged)){
        const tr = o.run.trip; if (tr) plan2Caught(o, tr); plan2Abort(o); b.status = 'idle'; b.v = 0; o.run.replan = true;
        log(tf ? 'Tankene er fulle (' + fmt(tankLoad() / 1000, 1) + ' t levende krabbe). Lenkene står, og skipet går til mottaket.' : aged ? 'Den eldste krabben har vært ' + DRP2.sno.age + ' døgn i tankene. Lenkene står, og skipet går til mottaket.' : 'Lasten er full. Lenkene står, og skipet går til mottaket.', tf ? 'The tanks are full (' + (tankLoad() / 1000).toFixed(1) + ' t of live crab). The strings stand, and the ship goes to the plant.' : aged ? 'The oldest crab has been ' + DRP2.sno.age + ' days in the tanks. The strings stand, and the ship goes to the plant.' : 'The hold is full. The strings stand, and the ship goes to the plant.'); }
      return; }
    // the hold at DRP2.hav.full: nothing more is set, the lenker standing are hauled home to the magazines, and the next day is the way to
    // the plant (planDayAuto). A haul in hand finishes without setting again
    if (!pl.full && holdLoad() >= DRP2.hav.full * capHold() && (b.gop || pl.wps.slice(pl.idx).some(w => w.act))){
      pl.full = true; o.fullSaid = true; if (b.gop && b.gop.op === 'haul') b.gop.reset = false;
      planStrike(pl, w => !w.act ? w : w.act.only === 'set' ? null : Object.assign({}, w, {act:Object.assign({}, w.act, {final:true})}));
      log('Lasten er ' + Math.round(100 * holdLoad() / capHold()) + ' % full. Trekker det som står inn på magasinene, så går skipet til ' + (portById(o.M) || {name:'mottaket'}).name + '.', 'The hold is ' + Math.round(100 * holdLoad() / capHold()) + ' % full. Hauling what stands back to the magazines, then the ship goes to ' + (portById(o.M) || {name:'the plant'}).name + '.');
    }
    return;
  }
  // the hold over the limit on a trip that would not land: the rest of the trip is the way to the plant
  if (!pl.full && pl.opsK === 'fish' && o.land && p2LandAs(o) !== 'trip' && holdLoad() >= DRP2.full * capHold() && !pl.wps.slice(pl.idx).some(w => w.port === o.M)){
    const M = plan2P(o, 'M'); if (!M) return;
    let from = null, fp = null; for (let i = pl.idx - 1; i >= 0; i--){ const w = pl.wps[i]; if (w.act || w.fish > 0 || w.jc){ from = {x:w.x, y:w.y}; break; } }
    const L = from ? drLeg(o, from, null, M, o.M) : null; if (!L) return;
    pl.full = true; if (b.status === 'fishing' && !b.gop) b.fishUntil = S.t;
    pl.wps.splice(pl.idx); if (pl.unsafe) pl.unsafe.splice(pl.idx);
    if (dist(b.pos, from) > 0.05) pl.wps.push({x:from.x, y:from.y, port:null, fish:0, leia:true});
    for (const q of L.w) pl.wps.push({x:q[0], y:q[1], port:null, fish:0, leia:true});
    pl.wps.push({x:M.x, y:M.y, port:o.M, fish:0}); pl.opsK = 'fish';
    log('Lasten er ' + Math.round(100 * holdLoad() / capHold()) + ' % full. Går til ' + (portById(o.M) || {name:'mottaket'}).name + ' for å levere.', 'The hold is ' + Math.round(100 * holdLoad() / capHold()) + ' % full. Going to ' + (portById(o.M) || {name:'the plant'}).name + ' to land.');
  }
}
// the ocean vessel stops working the gear in the weather (H2c, plan2Sea): what the trip caught is counted, the haul or set in hand stops
// (gopAbort: the rest stands in the sea), the trip is cut where she is, and she waits by the gear for the weather (plan2WorkWait)
function plan2WorkStop(o, H, W, hs){
  const b = S.boat, tr = o.run && o.run.trip, g = b.gop; if (tr) plan2Caught(o, tr);
  const what = g ? (g.op === 'haul' ? ['Stopper draget, og resten av lenka står i sjøen', 'Stops the haul, and the rest of the string stands in the sea'] : ['Stopper settingen', 'Stops the set']) : ['Venter med redskapet', 'Holds off the gear'];
  plan2Abort(o); b.status = 'idle'; b.v = 0;
  const why = W > o.wx.wind ? ['Vinden er ' + fmt(W, 0) + ' m/s, over grensen for arbeidet (' + o.wx.wind + ' m/s)', 'The wind is ' + fmt(W, 0) + ' m/s, over the working limit (' + o.wx.wind + ' m/s)'] : ['Sjøen er ' + fmt(hs, 1) + ' m, over grensen for arbeidet (' + fmt(o.wx.hs, 1) + ' m)', 'The sea is ' + fmt(hs, 1) + ' m, over the working limit (' + fmt(o.wx.hs, 1) + ' m)'];
  log(why[0] + '. ' + what[0] + '.', why[1] + '. ' + what[1] + '.');
  plan2WorkWait(o, H, plan2WxAhead(o, H, 2, [{x:b.pos.x, y:b.pos.y}]), [{x:b.pos.x, y:b.pos.y}], false);
}
// the ocean vessel waits for the weather (H2c): at sea by her gear (lying to over her own limits, 05-vessels.js), or in port over those
// limits; tried again at the first hour within DRP2.hav.look the forecast allows, else in three hours. The day is laid anew then, from
// where she lies, so the soak and the hauls are right
function plan2WorkWait(o, H, wx, pts, port){
  const L = port ? {wind:windLim(), hs:seaLim()} : null; let at = null;
  for (let k = 1; k <= DRP2.hav.look; k++) if (plan2WxAhead(o, H + k, 2, pts, L).ok){ at = H + k; break; }
  const until = at != null ? at : H + 3, lim = port ? ['for å gå ut', 'for going out'] : ['for arbeidet', 'for the work'];
  const why = wx.w > wx.wind ? ['vinden er ' + fmt(wx.w, 0) + ' m/s, og grensen ' + lim[0] + ' er ' + fmt(wx.wind, 0) + ' m/s', 'the wind is ' + fmt(wx.w, 0) + ' m/s, and the limit ' + lim[1] + ' is ' + fmt(wx.wind, 0) + ' m/s']
    : ['sjøen er ' + fmt(wx.h, 1) + ' m, og grensen ' + lim[0] + ' er ' + fmt(wx.lim, 1) + ' m', 'the sea is ' + fmt(wx.h, 1) + ' m, and the limit ' + lim[1] + ' is ' + fmt(wx.lim, 1) + ' m'];
  const c = driftClock(driftHod(until)), more = until - H > 20 ? [' i morgen', ' tomorrow'] : ['', ''];
  plan2Wait(o, 'wx', (port ? 'Venter i havn på været: ' : 'Venter ved redskapet på været: ') + why[0] + '. ' + (at != null ? 'Går igjen kl. ' : 'Ser på det igjen kl. ') + c + more[0] + '.', (port ? 'Waiting in port for the weather: ' : 'Waiting by the gear for the weather: ') + why[1] + '. ' + (at != null ? 'Going again at ' : 'Looking again at ') + c + more[1] + '.', until);
  if (o.run) o.run.replan = true;
}
// she has come in (05-vessels.js dock): the port call's own step runs next, and a port that is not the step's means the day is made again from here
function plan2Landed(pid, k){
  const o = plan2Ops(); if (!o || !o.run) return; const r = o.run, tr = r.trip; r.trip = null;
  if (tr) r.i = tr.to;
  plan2Caught(o, tr);
  const s = r.day && r.day.steps[r.i], want = s ? (s.k === 'lever' || s.k === 'agn' ? o.M : s.k === 'hjem' ? o.home : s.k === 'hvile' && s.where === 'kai' ? o.M : null) : null;
  // (back in shelter, the trip's work not done: the day is made again from here, also when the shelter is the quay the step was to end
  // at; before, the day went on from there as if the haul was made, and in day rhythm the gear stood till the next morning without a word)
  // (and what the day has cost till now goes into the plan's statistics first: a day made again starts its count anew, plan2NewDay)
  if (!s || k === 'ly' || (want && want !== pid)){ if (r.day && !r.replan && r.closed !== r.t0){ r.closed = r.t0; plan2CostDay(o, r); } r.replan = true; }
  o.hold = 0;
}
// the landing note is in (07-harbours.js finishLanding): the statistics, the report, and the day steps on
function plan2Report(pid, kg, total, landed){
  const o = plan2Ops(); if (!o) return; const port = portById(pid), sale = (S.sales || [])[S.sales.length - 1], L = S.lastSale || {};
  // (you aboard with no rest at this quay, and not the money for the stores and a night at a rorbu both: the stores wait for the next
  // departure, which buys them (plan2Go), or leaves the night's price when it is to a bed (plan2BedGo))
  if (!plan2NoBed(pid) || spendable() - RORBU.kr >= plan2StockKr(port)) autoRestock();
  const sk = p2SkName();
  if (landed){
    const d = gDate(S.t / 60).toISOString().slice(0, 10), D = plan2StatDay(o, d), M = o.stats.sum, lott = L.t === S.t ? (L.lott || 0) : 0, conf = L.t === S.t ? Math.round(L.confKg || 0) : 0;
    for (const X of [D, M]){ X.trips++; X.kg += Math.round(kg); X.kr += Math.round(total); X.lott += Math.round(lott); X.conf += conf; X.port[pid] = (X.port[pid] || 0) + Math.round(kg); if (sale && sale.t === S.t) for (const [sp, k] of sale.sp || []) X.sp[sp] = (X.sp[sp] || 0) + k; }
    // (steg 161, V-C: what the plan fished on purpose over the quota is confiscated without compensation, and the report says so)
    const vt = L.t === S.t ? Math.round(L.vtKg || 0) : 0;
    msg(sk || gL('Driftsplan', 'Operations plan'), 'Driftsrapport: ' + fmt(kg, 0) + ' kg levert i ' + port.name + ', ' + kr(Math.round(total)) + ' etter lott' + (conf ? ', ' + conf + ' kg inndratt' : '') + (vt ? ', av det ' + vt + ' kg uten vederlag (' + TI_WHY[0] + ')' : '') + '.', 'Operations report: ' + fmt(kg, 0) + ' kg landed at ' + port.name + ', ' + kr(Math.round(total)) + ' after shares' + (conf ? ', ' + conf + ' kg confiscated' : '') + (vt ? ', ' + vt + ' kg of it without compensation (' + TI_WHY[1] + ')' : '') + '.');
  }
  const r = o.run; if (r && r.day && r.day.steps[r.i] && r.day.steps[r.i].k === 'lever'){ r.i++; r.wait = null; o.hold = 0; }
}
// bait at the plant: for the pots aboard, and for the tubs the crew bait at home (buyGear asks buyGate and the plant)
function plan2Bait(o, s){
  const pg = S.pgear, kind = p2Kind(o); if (!pg || !kind) return;
  // the autoline (H2c): the trip's bait, as the autoline fleet baits, half squid (akkar, blekksprut) and half saury (HI report 24-2013)
  // (the snow crab vessel, H3c: akkar, half a kilo a pot, by the tonne)
  if (p2Sno(o)){ const kg = Math.ceil((s && s.kg) || 0); if (kg < 1) return; const c0 = S.cash, why = buyGear('bait', 'blekksprut', kg);
    if (why) log('Fikk ikke kjøpt agn: ' + why[0], 'Could not buy bait: ' + (why[1] || why[0])); else log('Kjøpte ' + fmt(kg / 1000, 1) + ' t akkar til teinene for ' + kr(Math.round(c0 - S.cash)) + '.', 'Bought ' + (kg / 1000).toFixed(1) + ' t of squid for the pots for ' + kr(Math.round(c0 - S.cash)) + '.'); return; }
  if (p2Auto(o)){ const kg = Math.ceil((s && s.kg) || 0); if (kg < 1) return; const c0 = S.cash, half = Math.ceil(kg / 2), got = [];
    for (const [k, n] of [['blekksprut', half], ['saury', kg - half]]){ if (n < 1) continue; const why = buyGear('bait', k, n); if (why) log('Fikk ikke kjøpt agn: ' + why[0], 'Could not buy bait: ' + why[0]); else got.push(n + ' kg ' + BAITS[k].no.toLowerCase()); }
    if (got.length) log('Kjøpte agn for turen: ' + got.join(' og ') + ' for ' + kr(Math.round(c0 - S.cash)) + '.', 'Bought bait for the trip: ' + kg + ' kg for ' + kr(Math.round(c0 - S.cash)) + '.'); return; }
  // An older day can still have a bait stop even though the shed supplies the bait.
  if (kind === 'line' && o.run?.day?.steps?.some(step => step.k === 'egning' && step.where === 'egnebu')) return;
  const k = BAITS[pg.baitPref] ? pg.baitPref : 'makrell', have = baitOf(pg)[k] || 0;
  const potsSea = mySets().filter(x => x.kind === 'teine' && !isLepSet(x)).reduce((a, x) => a + x.n, 0);   // (not the wrasse pots, which take no bait, S5)
  const need = kind === 'teine' ? (potsAboard(pg) + potsSea) * potBaitKg(potK()) * 2 - have : kind === 'line' ? DRP2.egn.missing(pg, egnFreeAuto(pg.lines.hyse), egnFreeAuto(pg.lines.bank)) : 0;
  if (need <= 0.01) return;
  const c0 = S.cash, why = buyGear('bait', k, Math.ceil(need));
  if (why) log('Fikk ikke kjøpt agn: ' + why[0], 'Could not buy bait: ' + why[0]);
  else { const kr0 = Math.round(c0 - S.cash); log('Kjøpte ' + Math.ceil(need) + ' kg ' + BAITS[k].no.toLowerCase() + ' for ' + kr(kr0) + '.', 'Bought ' + Math.ceil(need) + ' kg of ' + BAITS[k].en.toLowerCase() + ' for ' + kr(kr0) + '.'); }
}
// the baiting where she lies for the night: the shed when there is one, else the crew (10-gear.js egnSelf, a job that takes its hours)
function plan2Egn(o, s){
  const pg = S.pgear, p = portById(S.boat.port); if (!pg || S.boat.status !== 'port') return;
  for (const lk of ['hyse', 'bank']){ const un = egnFreeAuto(pg.lines[lk]); if (un < 1) continue;
    const why = s.where === 'egnebu' && egnPort(p) ? egnOrder(lk, un) : egnSelf(lk, un);
    if (why) log('Lina ble ikke egnet: ' + why[0], 'The line was not baited: ' + why[0]); }
}
// round the clock: who sleeps this hour (04-crew.js crewTick): the watch off sleeps in the bunks
function plan2WatchTick(H){
  const o = plan2Ops(), me = meAboard(), ab = crewAboard(null, true), on = !!o && o.on && p2Watch(o) && (S.crew.length + (me ? 1 : 0) >= 4 || p2Lag());   // (an ocean vessel's teams, H2c)
  if (!on){ for (const c of S.crew) if (c.sleepW) delete c.sleepW; return; }
  // you keep the day watch (06-18) and sleep in the bunk the night watch (Jonas 26.10.2026); the bunk is the game's own (15-energy.js restStart)
  if (me && S.boat.status !== 'port' && S.plan && S.plan.ops){ const mine = plan2Watch(H).w === 'A', r = o.run || (o.run = {});
    // out of energy on your own watch: six hours in the bunk, the mate has the deck (said once)
    if (mine && S.energy != null && S.energy <= DRP2.enMin && !resting() && restWhere(S.boat) === 'koye' && !S.sleep){ r.nap = H + 6; restStart(); plan2Say(o, 'Du er tom for energi midt i vakta og går i køya seks timer. Styrmannen har dekket.', 'You are out of energy in your watch and take six hours in the bunk. The mate has the deck.'); }
    else if (!mine && !resting() && restWhere(S.boat) === 'koye' && !S.sleep) restStart();
    else if (mine && resting() && S.rest && S.rest.w === 'koye' && !(r.nap && H < r.nap)){ r.nap = null; restEnd(); } }
  const sk = meAboard() ? null : crewSkipper(), m0 = crewMate(), mate = m0 && m0 !== sk && ab.includes(m0) ? m0 : ab.find(c => c !== sk) || null, deck = ab.filter(c => c !== sk && c !== mate);   // (those aboard: with one ashore the others are shared between the watches)
  const A = [sk].filter(Boolean).concat(deck.filter((c, i) => i % 2 === 0)), B = [mate].filter(Boolean).concat(deck.filter((c, i) => i % 2 === 1)), off = plan2Watch(H).w === 'A' ? B : A;
  for (const c of S.crew){ if (off.includes(c)) c.sleepW = true; else delete c.sleepW; }
}
