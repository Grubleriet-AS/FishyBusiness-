// ===== STYRINGEN: SHE IS CARRIED ALONG THE BANE WHILE THE GAME IS LOOKED AT (Autonav 2.0 F3, steg 143, 27.11.2026) =====
// Jonas 27.11.2026: «Vi må bare fikse denne autonav-funksjonen slik at den fungerer for alle hver gang. Den må funke 100% feilfritt»,
// and his choice 10 the same day: «Ført langs banen» (in place of choice 3, «Fysikk med hjelp»). The bane (17b-bane.js) is what
// the planner checked her whole hull along (17c-plan.js). The minute step follows it by the clock when the game is shut (baneSail);
// here the boat model's tick does the same while it is open (baneTick): the same place, heading and speed at the same time, so what
// was checked free is what is sailed, whichever of the two moves her. The manoeuvring model (16b-dyn.js dynAuto: the rudder, the
// propeller, the wind's push) has her only where the plan has no bane, and when the player steers himself.
// One call in 16b-dyn.js dynTick, before dynAuto; the minute's books while the model has her leave a plan with a bane as it is
// (dynMinute: no detours laid into it, obsSail and landSail, which would make it a plan without a bane).
const STYR = {job:0, hold:30, had:[12, 1], kept:40, ask:[3, 20], stay:2, free:[160, 4, 4], stuck:180000, swept:new WeakMap(), asks:new WeakMap(), found:new WeakMap(), low:0.1, eps:0.02, q:null, look:{t:-1, s:-1, hit:null, since:0, told:false, again:-1e9}, mem:new WeakMap()};   // (asks: how often a plan at sea has asked for its banes, and when last; found: the game minute a plan's banes were found; hold: game minutes she waits for her banes before she sails as before; had: how many plotted ways are kept for the next plot, and the game hours one is good for; low, eps: m of water that are no news to a way that was swept, the tide's and the sweep's own rounding, styrClearG; snap: m from where a way starts within which she is set on it; kept: how many ways the trips that begin by themselves keep for the next one, styrSure; stay: m she goes between two stops in the same place, styrStay; free: how far off a place a vessel lies at one is looked for, in what steps (m), and how many are asked, styrFree; ask: how many times a plan at sea is asked a bane for, and the game minutes between, styrAsk; stuck: ms after which a search that has said nothing is given up at the quay, styrFirst)
function styrTick(b, d, dtG){ const pl = S.plan; if (!pl) return false;
  styrAsk(pl, b);
  if (styrAlt(pl, b)){ d.u = d.v = d.r = 0; b.v = 0; return true; }
  if (pl.b2w && styrWait(pl)){ d.u = d.v = d.r = 0; b.v = 0; return true; }   // (her banes are being found: she lies where she is)
  if (!pl.b2) return false;
  const g = baneLeg(pl);
  if (g && baneAdrift(pl, g, b.pos.x * 1000, b.pos.y * 1000)){
    if (!styrDrift(pl, g, b)) return false;
    d.u = d.v = d.r = 0; return true;
  }
  if (g && styrTurned(pl, g, b)){ d.u = d.v = d.r = 0; return true; }
  const x0 = d.X, y0 = d.Y, W = styrWatch(pl, b, d); if (!baneTick(pl, b, d, dtG, W)) return false;
  DYN.nm = (DYN.nm || 0) + Math.hypot(d.X - x0, d.Y - y0) / 1852; return true; }
// whether the plan has a bane where she is (the minute's books and the views ask)
function styrOn(pl){ if (!pl || !pl.b2) return false; const g = baneLeg(pl); return !!(g && baneOf(g)); }   // (and the bane can be built again: where it cannot, the minute's books lay their detours as before)
// whether she waits for her banes: the search this page started is still at it, and no longer than STYR.hold game minutes. A plan
// saved while it waited (the game shut right after «Kast loss») has nobody searching for it when it is loaded: it sails as before
function styrWait(pl){ const w = pl.b2w; if (!w) return false; if (STYR_PENDING.has(w) && S.t - w.t <= STYR.hold && S.t >= w.t) return true; delete pl.b2w; return false; }
// A route turned to another place than it was laid to (pl.alt, 06c-steder.js shallowOut): its points do not lead there, so she goes by a bane or not at all. She lies still while it
// is searched, however long, and stops with the reason when STYR.ask[0] searches gave none, or the new Autonav was taken out meanwhile
function styrAlt(pl, b){ if (!pl.alt) return false; if (pl.b2){ delete pl.alt; return false; } const N = STYR.asks.get(pl), P = pl.b2w && STYR_PENDING.get(pl.b2w);
  if (P && Date.now() - P.ms < STYR.stuck) return true; if (P) STYR.q = null; delete pl.b2w;
  if (planOn() && !(N && N.n >= STYR.ask[0])) return true;
  sailStop(pl, b, ['Autonav fant ingen trygg vei dit nå.', 'Autonav found no safe way there now.']); return true; }
// Catch-up runs many minutes in one call. Give a live search time to finish, as sailWaiting
// does for the old pilot. The wait is bounded even if the worker never answers. A saved
// plan has no live search on reload. Every search is here, by its job (the plan's b2w), with
// when it last got somewhere; a way asked for with no plan yet (autoVei) has a job of its own.
const STYR_PENDING = new Map();
function styrWaiting(){
  const now = Date.now();
  for (const [job, start] of STYR_PENDING){
    if (start.pl && job !== start.pl.b2w){ STYR_PENDING.delete(job); continue; }
    if (now - start.ms < 20000) return true;
  }
  return false;
}
// Only the current leg needs a new start. Never fall back to unchecked samples after
// a fishing stop on a plotted route. Two failed attempts return the remaining goals. A trip that
// began by itself has nobody to give them to: the rest of it is searched anew (styrAsk).
function styrDrift(pl, g, b){
  if ((g.tries || 0) >= 2){
    if (planOn() && (pl.ops || pl.returning)){ styrBare(pl); styrAsk(pl, b); if (!pl.b2w) return false; b.v = 0; return true; }
    if (!pl.b2.plot){ baneDrop(pl, g); return false; }
    const wps = pl.wps.slice(pl.idx).filter(w => !w.bane);
    sailStop({...pl, wps, idx:0}, b, ['Autonav fant ingen trygg vei etter avdrift. Sjekk resten av ruta i kartplotteren.',
      'Autonav found no safe route after drifting. Check the remaining route on the chart plotter.']);
    return true;
  }
  if (!pl.b2w){ g.tries = (g.tries || 0) + 1; styrLeg(pl, g); }
  b.v = 0; return true;
}
// She goes on from a place at sea and has turned since she came there (the fishing), so she cannot come round to the way on: it is found again with the heading she has, once. Where there is
// none the way she has stands. True while it is looked for
const STYR_TURNED = new WeakSet();
function styrTurned(pl, g, b){ if (!g.sea || pl.idx !== g.i0 || pl.b2.at === g.i0 || STYR_TURNED.has(g) || pl.b2w) return false; STYR_TURNED.add(g); const Y = planOn() && baneOf(g); if (!Y || !styrSwing(b.type, g.q[0][0], g.q[0][1], b.heading, Y.B, S.t / 60)) return false;
  styrLeg(pl, g, null, true); b.v = 0; return true; }
// On the vessel a search was begun for, also when the fleet's loop or the player has another one bound when the answer comes
function styrBound(vid, fn){ const v = vid !== S.cur && S.fleet && S.fleet.length ? vesselById(vid) : null; return v ? onVessel(v, fn) : fn(); }
// The places a plan is sent to, from where she is in it: its stops, the points the player drew, its end. The rest is the shape of the way between them (the old
// Autonav's points, leia, its ways round, obs, and a bane's own), which the search finds itself. A trip that looks for the fish goes along its pattern
// (pl.sok, 06h-plan2-engine.js): those points are places too. On the way home only the harbour is (the points are the ones she came over, 06-services.js startReturn). A route the player plotted has leia on the points he drew (styrPlot): there the bane's own are told by bane
function styrGoals(pl){ const drawn = !pl.ops && pl.wps.some(w => w.bane), n = pl.wps.length, out = [];
  for (let i = pl.idx; i < n; i++){ const w = pl.wps[i]; if (i === n - 1 || wpStop(w) || !(w.bane || w.obs || pl.returning || w.leia && !drawn) || pl.sok != null && i >= pl.sok - 1 && !w.bane) out.push(i); }
  return out; }
// the plan with its places alone, ready to be searched again
function styrBare(pl){ const on = pl.idx, W = pl.wps, keep = W.map((w, i) => i < on || !w.bane), n = k => keep.slice(0, k).filter(Boolean).length; if (pl.sok != null) pl.sok = n(pl.sok); pl.wps = W.filter((w, i) => keep[i]); if (pl.unsafe) pl.unsafe = pl.wps.map(() => false); delete pl.b2; }
// the map round a harbour, for her berth there (planEnd has none before it is in)
async function styrMap(pid){ try { await mapNeed(portById(pid).p, 1.5); } catch (e){} }
// The plan onto checked banes, at «Kast loss» (06-services.js depart, with #autonav2; Jonas' choices 2 and 10: a route is put on the
// nearest safe bane, and that bane is what she sails). Each way she is sent, to a stop or to a point the player drew himself, is
// searched with her whole hull (17c-plan.js planBane), from her berth and to her berth where the end is a harbour, and put into the
// plan in place of the route's own points (planInto) when all are searched and the plan is as it was. A way with no bane keeps the
// route it had unless her hull lacks water at a sea point (styrShallowStop). She waits at the quay meanwhile (styrWait): the search takes seconds, the lines minutes.
// (find: the search, planBane; the unit tests give their own. A plain function that hands back the promise, so the tests can ask for it by name)
// One search at a time: the planner's worker holds one job, and a second search begun while the first is at it would take its
// job from it and could be handed its way (the control 28.11.2026). And a bane is taken only where it starts and ends where it was
// asked to. Older searches can use the harbour point if no manoeuvre was found.
function styrFind(find, a, z, ty, o){ const holds = R => { const Q = R && R.bane && R.bane.Q;
    // Plot coordinates are rounded to centimetres. The plotted path must reach both ends.
    const limit = o.exact ? 0.02 : 150;
    return Q && Q.length >= 2 && Math.hypot(Q[0][0] - a.x * 1000, Q[0][1] - a.y * 1000) < limit && Math.hypot(Q[Q.length - 1][0] - z.x * 1000, Q[Q.length - 1][1] - z.y * 1000) < limit ? R : null; };
  const run = async () => { let R = null; try { R = await find(a, z, ty, o); } catch (e){} return R && !R.bane && R.shallowEnd ? R : holds(R); };
  const p = (STYR.q || Promise.resolve()).then(run, run); STYR.q = p.catch(() => null); return p; }
// ---- a way that begins at sea begins with her heading (steg 146, 02.01.2027) ----
// From a berth the search has her heading in it (17c-plan.js planHavnG). From a place at sea it had not: the bane began the way it was to go, and she was set to that heading where she
// lay. In open water that is nothing; beside a quay it is her stern through it. The trawler of 60 m out from the yard at Finnøy had backed off the quay when a ferry came in and lay down
// across her way; the way found again from there went ahead, and she was turned half round through the quay and the ferry (the bench, the busy places, 02.01.2027).
// What she touches when she comes round on the spot at x, z (m), from hd to the heading the bane B begins with; null when she comes clear. The rule is the one by a berth (planSkip): as
// near the quay and the land as she is already, and the whole margin to a vessel. Where the map is not in, nothing is said of it (the net's open water: styrHead)
function styrSwing(ty, x, z, hd, B, hour){ const q = B && baneAt(B, 0); if (!q || !Number.isFinite(hd) || Math.abs(Math.atan2(Math.sin(q.psi - hd), Math.cos(q.psi - hd))) < 0.02) return null;
  const boat = planBoat(ty, x, z), own = BANE.own * boat.L, E = [x, z], ends = {from:{x:x / 1000, y:z / 1000, hd}, to:null, seaA:true}, zn = planZones(boat, hour, FARB.side, own, x, z, x, z, ends, true, false);
  const t = farbSweep({X:x, Z:z, psi:hd}, {X:x, Z:z, psi:q.psi}, boat, hour, planSweepOpt(boat, FARB.side, 0, null, (h, X, Z) => planSkip(h, X, Z, E, E, own, boat.L, zn, ends)));
  return t && t.what !== 'ukjent' ? t : null; }
// The way R from a (km) as it was found, where she comes round clear. Where she does not, one that leaves with the heading she has, as she leaves a berth: ahead, astern, sideways. With
// neither there is no way from there now: {why, cause, turn:true}
// (and where none was found and she lies nearer something than the search can begin, the margin and the cells it goes by, 3 m off the quay: the same, for she may be as near it as she is. 29 of 700 such places
// along the coast had «too narrow»)
async function styrHead(find, R, a, hd, z, ty, o){ const ok = !!(R && R.bane); if (!Number.isFinite(hd) || R && R.shallowEnd) return R; const x = a.x * 1000, y = a.y * 1000, N = HLED.net, H = q => q && q.Hmin != null ? q.Hmin : o.hour != null ? o.hour : S.t / 60;
  if (!farbKnown(x, y, 150) && !(N && N.sea && hledSeaAt(N.sea, x, y))) await farbNeed([{x:a.x, y:a.y}], 0.2);
  const t = ok ? styrSwing(ty, x, y, hd, R.bane, H(R)) : farbPose(x, y, hd, planBoat(ty, x, y), H(R), {m:FARB.side + 2 * PLAN.cell, keel:planKeel(), boats:true}); if (!t || t.what === 'ukjent') return R;
  const R2 = await styrFind(find, a, z, ty, Object.assign({}, o, {from:{x:a.x, y:a.y, hd}, seaA:true, later:false})); if (R2 && R2.bane && !styrSwing(ty, x, y, hd, R2.bane, H(R2))) return R2; if (!ok) return R;
  const cause = t.what === 'båt' ? 'båt' : 'trangt'; return {why:planWhy({why:'ingen vei', cause}), cause, at:[t.x, t.z], turn:true}; }
// (the same at a place at sea the plan has on the way, which she leaves as she came to it, hd: the end of the way there. With no such way the one there is stands, for it is days or miles on and she may fish there first)
async function styrHeadVia(find, R, a, hd, z, ty, o, first){ const Q = await styrHead(find, R, a, hd, z, ty, o); return Q && Q.turn && !first ? R : Q; }
const styrEndPsi = R => R && R.bane ? baneAt(R.bane, R.bane.len).psi : NaN;
// Plot before cast-off. The draft shows the samples of the same compact curves the two engines read.
// Keep the curves in memory until accepted. A draft loaded again has to be plotted again.
function styrOrigin(b){
  const port = b.status === 'port' && b.port, kind = port && berthKind(b) === 'naust' ? 'naust' : 'main';
  return {port:port || null, kind, point:port ? planEnd(port, b.type, kind) : {x:b.pos.x, y:b.pos.y}};
}
function styrAtOrigin(pl, b){
  const Y = pl.b2, g = Y.legs[0], a = styrOrigin(b);
  return !!(g && g.type === b.type && a.point && a.port === Y.plot.port && a.kind === Y.plot.kind &&
    Math.hypot(a.point.x * 1000 - g.q[0][0], a.point.y * 1000 - g.q[0][1]) <= (a.port ? 0.02 : 1));
}
function styrHours(B, speed){ return Math.max(B.time, B.len / Math.max(1, speed * KN_MS)) / 3600; }
// how.quick: the ways that are found at once; how.more is then set where the search for a shorter one is left (hledShorter), and the same plot asked
// again without quick makes it. how.off(): nobody waits any more. how.had: the ways plotted before, so a stop added to a route costs its own way and
// not all of them again; the caller checks the plan (styrClearG), so one of them that no longer holds is seen.
// how.strict: one that was shown did not hold when all of it was checked: what is laid beforehand and known to be open is swept now too, and she goes slower or round where it touches (kortWay)
// Two stops in the same place: the standing plan waits on the field and hauls there, one point after the other. A way with no length is none (planBane), and all of the trip was
// refused, half an hour at a time at the quay, until the wait was over (Bergen, tests/driftsplan2kyst.py, 02.01.2027). So she goes STYR.stay m on between them, the way she lies or
// else another: how far on from a that is, in km, with the way there
async function styrStay(find, a, hd, ty, o){ const h0 = Number.isFinite(hd) ? hd : 0; for (const t of [0, 1, -1, 2, -2, 3, -3, 4]){ const h = h0 + t * Math.PI / 4, z = {x:a.x + Math.sin(h) * STYR.stay / 1000, y:a.y - Math.cos(h) * STYR.stay / 1000}, R = await styrFind(find, a, z, ty, o); if (R && R.bane) return {z, R}; } return null; }
// A place at sea where a vessel lies still: the way went straight on to her, and she waited two lengths off for as long as the other lay there. So it did for a man overboard from another boat, where
// the mark is that boat: nobody came (tests/mobtest.py 7h, 02.01.2027). She goes to the nearest place clear of everything round her instead, on the side she comes from where there are two.
// {z, R}: as given where no vessel lies there, or nothing clear is found within STYR.free[0] m (four places asked)
async function styrFree(find, R, a, z, ty, o){ const as = {z, R}; if (o.to || !R || !R.bane && R.cause !== 'båt') return as;
  const boat = farbBoat(ty), on = B => { const q = baneAt(B, B.len); return farbPose(q.X, q.Z, q.psi, boat, S.t / 60, {m:FARB.side - 0.05, boats:true, trafficOnly:true}); }, room = Math.hypot(boat.L, boat.B) / 2 + FARB.side + 0.5, [far, by, asks] = STYR.free;
  if (R.bane && !on(R.bane)) return as;
  const h0 = Math.atan2(a.x - z.x, -(a.y - z.y)); let n = 0;
  for (let r = by; r <= far; r += by) for (let k = 0; k < 16; k++){ const h = h0 + Math.ceil(k / 2) * (k % 2 ? 1 : -1) * Math.PI / 8, q = {x:z.x + Math.sin(h) * r / 1000, y:z.y - Math.cos(h) * r / 1000};
    if (farbNearest(q.x * 1000, q.y * 1000, room, boat, {boats:true})) continue;
    if (n++ >= asks || o.off && o.off()) return as;
    const R2 = await styrFind(find, a, q, ty, o); if (R2 && R2.bane && !on(R2.bane)) return {z:q, R:R2}; }
  return as; }
// how.keep: the places as they are, for a plan (the plan reads leia as a point it may leave out, 06h-plan2-engine.js plan2Cut); how.any: a way plotted at any hour
// may be used, for one who sweeps all of it afterwards (styrSure; how.old says there was one); how.job: the search in STYR_PENDING, told as each way is found
async function styrPlot(goals, speed, hour, find, how = {}){
  const b = S.boat, vid = S.cur, ty = b.type, kn = BOAT.vmax, orig = styrOrigin(b), pl = {idx:0, speed, wps:[]}, hers = () => styrBound(vid, () => S.boat === b && b.type === ty), live = how.job && STYR_PENDING.get(how.job);
  let a = orig.point, from = orig.port && a;
  if (!a) return null;
  let hd = b.heading;
  for (let i = 0; i < goals.length; i++){
    const w = goals[i]; if (w.port) await styrMap(w.port);
    const to = w.port ? planEnd(w.port, ty, w.berth === 'naust' ? 'naust' : 'main') : null;
    if ((w.port && !to) || !hers()) return null;
    let z = to || w; const end = wpStop(w) || i === goals.length - 1, same = !from && !to && dist(a, w) < 0.001;
    let key = !same && how.had && JSON.stringify([ty, kn, a.x, a.y, z.x, z.y, from && from.id, to && to.id, end]), old0 = key && how.had.get(key), old = old0 && (how.any || Math.abs(old0.hour - hour) < STYR.had[1]) ? old0 : null;
    if (old) how.old = true;
    const o = {kn, from, to, end, hour, exact:true, later:!!how.quick, strict:!!how.strict, off:how.off}, off = () => how.off && how.off();
    if (off()) return null;
    const on = same && !old && await styrStay(find || planBane, a, hd, ty, o); if (on) z = on.z;
    let R = old ? old.R : on ? on.R : await styrFind(find || planBane, a, z, ty, o), R1 = R;
    if (R && R.more && !how.quick){ R = await styrFind(() => R1.more(how.off), a, z, ty, o) || R1; if (!off()) R1.more = null; }
    if (!off()){ const F = await styrFree(find || planBane, R, a, z, ty, o); if (F.z !== z){ z = F.z; R = F.R; key = null; } }
    if (!from) R = await styrHeadVia(find || planBane, R, a, hd, z, ty, o, !i);
    if (off()) return null;   // (what a search gives that was stopped is not its answer, and is not kept)
    if (live) live.ms = Date.now();
    if (!R || !R.bane) return R;
    if (R.more) how.more = true;
    if (key){ how.had.delete(key); how.had.set(key, {R, hour:old && R === R1 ? old.hour : hour}); if (how.had.size > (how.any ? STYR.kept : STYR.had[0])) how.had.delete(how.had.keys().next().value); }
    const i0 = pl.wps.length;
    pl.wps.push(Object.assign({...w}, how.keep ? null : {leia:true}));
    planInto(pl, R, i0, i0 + 1);
    const g = pl.b2.legs[i], built = baneOf(g);
    if (!built) return null;
    if (i && !from) g.sea = true;
    if (!(old && R === R1) && R.Hmin != null){ const [d, e] = R.bane.net ? R.swept || [] : [R.Hmin]; STYR.swept.set(g, [d == null ? NaN : farbTide(d, a.x * 1000, a.y * 1000), e == null ? NaN : farbTide(e, z.x * 1000, z.y * 1000)]); }
    hour += styrHours(built.B, speed) + (w.fish || 0);
    a = z; from = to; hd = styrEndPsi(R);
  }
  if (!pl.b2) return null;
  pl.b2.plot = {port:orig.port, kind:orig.kind};
  return pl;
}
// ---- the trips that begin by themselves (F5, steg 145): the standing plan's, a mission's, a way home ----
// A whole trip plotted and then checked as «Kast loss» checks one (styrClearG): from ways kept from the trips before where they still hold (the standing plan
// goes the same ones day after day, and a sweep takes a tenth of a search), else searched, else with what is laid beforehand swept too. The plan with its banes
// (b2.plot), or {why}, or null where nothing holds
const STYR_KEPT = new Map();
async function styrSure(goals, speed, o){ const b = S.boat, hour = S.t / 60, ask = how => styrPlot(goals, speed, hour, o.find, Object.assign(how, {keep:true, job:o.job}));
  const holds = async pl => { await styrNeed(pl); return farbRunA(styrClearG(pl, b, hour, true)); };
  const how = {quick:o.quick, had:STYR_KEPT, any:true}; let pl = await ask(how); if (!pl || !pl.b2 || await holds(pl)) return pl;
  STYR_KEPT.clear();
  if (how.old){ pl = await ask({quick:o.quick, had:STYR_KEPT, any:true}); if (!pl || !pl.b2 || await holds(pl)) return pl; STYR_KEPT.clear(); }
  pl = await ask({strict:true}); return !pl || !pl.b2 || await holds(pl) ? pl : null; }
// The plan pl she is to begin, put on its banes where she lies: all of it or nothing. While it is searched the plan has b2w and she waits (styrWait at sea,
// styrFirst at the quay), and so do the minutes of the time away (styrWaiting). Gives {} (it is done), {why:[no, en]}, or {gone:true} (the plan or the boat is
// no longer as it was when it was asked)
function styrWay(pl, find){ const b = S.boat, vid = S.cur, ty = b.type, W = pl.wps, n0 = W.length, at = styrGoals(pl), goals = at.map(i => W[i]), sok = pl.sok == null ? -1 : at.findIndex(i => i >= pl.sok), job = pl.b2w = {id:++STYR.job, t:S.t};
  STYR_PENDING.set(job, {pl, ms:Date.now()});
  const quick = typeof LANDQ !== 'undefined' && LANDQ.away;   // (the time away waits for it: the ways that are found at once)
  return (async () => { let R = null; try { R = await styrSure(goals, pl.speed, {quick, find, job}); } catch (e){ console.error(e); }
    return styrBound(vid, () => { STYR_PENDING.delete(job); const mine = pl.b2w === job; if (mine) delete pl.b2w;
      if (!mine || S.plan !== pl || S.boat !== b || b.type !== ty || pl.wps !== W || W.length !== n0 || pl.idx !== at[0] && pl.idx !== 0 || goals.some((w, k) => W[at[k]] !== w)) return {gone:true};
      if (!R || !R.b2) return {why:R && R.why || ['Autonav fant ingen trygg vei dit nå.', 'Autonav found no safe way there now.']};
      if (!styrAtOrigin(R, b)) return {gone:true};
      pl.wps = R.wps; pl.b2 = R.b2; STYR.found.set(pl.b2, S.t); pl.idx = 0; pl.unsafe = pl.wps.map(() => false); if (sok >= 0) pl.sok = R.b2.legs[sok].i0;
      return {}; }); })(); }
// At the quay (06-services.js depart, before anything of the departure is booked): whether her way is found. Where it is not, the search is begun, she lies
// where she is and the departure is asked again the next minute (depAt; STYR_HELD: held for the way and nothing else, so 05-vessels.js vesselStep does not ask the
// weather of it again), and the trip is counted and the stores are taken aboard once, when she goes. With no way the standing plan has the trip back and lays it
// again in half an hour (the tide turns, a vessel leaves her berth); a trip of the player's own goes back to the chart plotter
// (which plans are held is not on the plan: a save made while she waits would have it, and opened without the flag she cast off in a sea the weather check would have
// kept her in for. Codex on #1188, 31.12.2026)
const STYR_HELD = new WeakSet(), styrHeld = pl => !!pl && planOn() && STYR_HELD.has(pl);
function styrFirst(pl, b){ if (!planOn() || !pl || pl.manual || b.status !== 'port' || pl.b2 && pl.b2.len === pl.wps.length){ if (pl) STYR_HELD.delete(pl); return true; }
  const at = pl.b2w && STYR_PENDING.get(pl.b2w), vid = S.cur; pl.depAt = S.t + 1; STYR_HELD.add(pl);
  if (at && Date.now() - at.ms < STYR.stuck) return false;
  if (at) STYR.q = null;
  if (pl.b2) styrBare(pl);
  styrWay(pl).then(r => styrBound(vid, () => { if (S.plan === pl && b.status === 'port' && r.why) styrNone(pl, b, r.why); }));
  return false; }
function styrNone(pl, b, why){ const o = pl.ops && typeof plan2Ops === 'function' ? plan2Ops() : null;
  if (o){ S.plan = null; if (o.run) o.run.trip = null; plan2Wait(o, 'cant', 'Autonav fant ingen trygg vei nå. Prøver igjen om en halv time.', 'Autonav found no safe way now. Trying again in half an hour.', S.t / 60 + 0.5); return; }
  styrBare(pl); sailStop(pl, b, why); b.status = 'port'; }
// A trip the player sends her on that goes at once, with no route shown first (a mission, a race, «Fortøy», «Til blåsa», a man overboard). S.plan is set to it and,
// at sea, she is under way with it: she lies still till the way is there. null: it is, and she goes; else why there is none ([no, en], [] when something else has
// begun meanwhile), and the plan is taken away
async function styrTur(pl, find){ const b = S.boat, vid = S.cur, port = b.status === 'port'; if (port && pl.depAt == null){ pl.depAt = S.t + 1; STYR_HELD.add(pl); }
  let r = await styrWay(pl, find); if (r.gone && styrBound(vid, () => S.plan === pl && S.boat === b && !pl.b2)) r = await styrBound(vid, () => styrWay(pl, find));
  return styrBound(vid, () => { if (S.plan !== pl) return []; if (!r.why && !r.gone) return null; S.plan = null; if (!port){ b.status = 'idle'; b.v = 0; } return r.why || []; }); }
// At sea, each minute and tick she is under way (05-vessels.js sail, styrTick): a plan that has no bane where she is gets one before she goes on, whoever made it: a
// return, the way to shelter, the standing plan's trip or one it cut short, one saved while it waited. She lies still meanwhile. Where the search has none for a
// way she goes on by its points as before: a boat at sea must get somewhere. Asked again STYR.ask[1] minutes later, STYR.ask[0] times in all (STYR.asks, not in the save: a game opened again asks anew)
function styrAsk(pl, b){ if (!styrWants(pl, b)) return; const N = STYR.asks.get(pl); STYR.asks.set(pl, {n:(N ? N.n : 0) + 1, t:S.t});
  if (pl.b2) styrBare(pl);
  styrPlan(pl); }
// whether it is about to ask (the catch waits with telling who has her until it is known, 16e-anvtreff.js)
function styrWants(pl, b){ if (pl.b2w || pl.manual || pl.halt || !planOn() || b.port) return false; const Y = pl.b2; if (Y && Y.len === pl.wps.length && baneLeg(pl)) return false;
  const N = STYR.asks.get(pl); return !(N && (N.n >= STYR.ask[0] || S.t >= N.t && S.t - N.t < STYR.ask[1])); }
// ---- the one place the rest of the game asks for a way ----
// What the old Autonav gave (11-route.js leiaRoute): {wps, nm} from a to b (aPort, bPort: harbours at the ends), or {why:[no, en]}. With #autonav2 the way is
// the checked bane's, wps the few points it turns at (opt.fine: close along it, for something drawn along the way) and R the bane; she sails banes searched when
// she goes, so this is for how far it is, whether it can be reached, and what is shown. opt: quick (the ways found at once), type (another hull), last (nothing
// found: the old Autonav's way, for the rescue and a boat that must get somewhere). unsure: the search could not tell (the map was not in,
// it grew too large, a vessel lay in the way), which is not the same as no way there: the day plan pulls a boat out that finds none (06h-plan2-engine.js plan2NoWay)
function autoVei(a, b, aPort, bPort, opt){ if (!planOn()) return leiaRoute(a, b, aPort, bPort, opt); const o = opt || {}, B = S.boat, ty = o.type || B.type, kn = o.type ? undefined : BOAT.vmax, job = {}, A = {x:a.x, y:a.y}, Z = {x:b.x, y:b.y}, naust = aPort && B.port === aPort && berthKind(B) === 'naust';
  STYR_PENDING.set(job, {pl:null, ms:Date.now()});
  let said = null; const find = async (...q) => { const r = await planBane(...q); if (r && !r.bane) said = r; return r; };   // (styrFind keeps banes only: here its reason counts)
  return (async () => { let R = null; try { for (const q of [aPort, bPort]) if (q) await styrMap(q);
      const from = aPort ? planEnd(aPort, ty, naust ? 'naust' : 'main') : null, to = bPort ? planEnd(bPort, ty, o.berth === 'naust' ? 'naust' : 'main') : null, p = from || A, z = to || Z;
      R = await styrFind(find, {x:p.x, y:p.y}, {x:z.x, y:z.y}, ty, {kn, from, to, end:true, hour:S.t / 60, later:!!o.quick}); } catch (e){ console.error(e); } finally { STYR_PENDING.delete(job); }
    if (R && R.bane) return {wps:o.fine ? R.pts.map(q => ({x:q.x, y:q.y})) : styrThin(R.bane.Q), nm:R.nm, R};
    if (o.last) return leiaRoute(a, b, aPort, bPort);
    const N = R || said, no = {why:N && N.why || ['Autonav fant ingen trygg vei dit.', 'Autonav found no safe way there.']}; if (!N || N.far || !['land', 'grunt', 'bru', 'trangt'].includes(N.cause)) no.unsure = true; return no; })(); }
// a bane's corners in km, the ones less than 10 m off the line between their neighbours left out
function styrThin(Q){ const keep = new Uint8Array(Q.length), at = [[0, Q.length - 1]]; keep[Q.length - 1] = 1;
  while (at.length){ const [i, j] = at.pop(), dx = Q[j][0] - Q[i][0], dz = Q[j][1] - Q[i][1], L2 = dx * dx + dz * dz; let far = 10, m = -1;
    for (let k = i + 1; k < j; k++){ const u = L2 ? clamp(((Q[k][0] - Q[i][0]) * dx + (Q[k][1] - Q[i][1]) * dz) / L2, 0, 1) : 0, d = Math.hypot(Q[k][0] - Q[i][0] - u * dx, Q[k][1] - Q[i][1] - u * dz); if (d > far){ far = d; m = k; } }
    if (m > 0){ keep[m] = 1; at.push([i, m], [m, j]); } }
  return Q.filter((q, i) => keep[i]).map(q => ({x:q[0] / 1000, y:q[1] / 1000})); }
// Recheck the saved curves, never search for an unannounced replacement. The chart or the tide can have changed,
// vessels can have moved, and a scheduled departure may have been delayed or loaded on another device.
// (fresh: right after the plot. An end or a way the search has just swept her hull along, STYR.swept: the water it was swept for by each end, is not swept again
// where the lowest she meets is within STYR.low m of that: it was a third of the wait for the route. At «Kast loss» all of it is, for the hour it then is)
// (due: a departure set for later. Nothing fetches the map then, and what is not in was checked when the way was plotted: her own surroundings and what is in are swept, styrIn)
function* styrClearG(pl, b, hour, fresh, due){
  const Y = pl.b2;
  if (!Y || !Y.plot || pl.idx !== 0 || !styrAtOrigin(pl, b) || Y.len !== pl.wps.length) return false;
  const orig = styrOrigin(b);
  let from = orig.port && orig.point, i = 0, prev = null, hd = b.heading;
  planFresh();
  for (const g of Y.legs){
    const last = pl.wps[i + g.n - 1], built = baneOf(g);
    if (!built || !last || g.i0 !== i || g.type !== b.type) return false;
    const B = built.B, a = g.q[0], z = g.q[g.q.length - 1], pts = banePts(B);
    if (prev && Math.hypot(prev[0] - a[0], prev[1] - a[1]) > 0.02) return false;
    for (const p of pts){
      const w = pl.wps[i++];
      if (!w || Math.hypot(p.x - w.x, p.y - w.y) > 0.00002) return false;
    }
    const to = last.port ? planEnd(last.port, b.type, last.berth === 'naust' ? 'naust' : 'main') : null;
    if (last.port && (!to || Math.hypot(to.x * 1000 - z[0], to.y * 1000 - z[1]) > 0.02)) return false;
    const boat = planBoat(b.type, a[0], a[1]), own = BANE.own * boat.L, side = FARB.side, here = !from && Number.isFinite(hd) ? {x:a[0] / 1000, y:a[1] / 1000, hd} : null, ends = {from:from || here, to, past:true, seaA:!!here};   // (here: she begins at sea, as near what is there as she lies, styrHead. past: a vessel that lies close by her berth now is the watch's, styrTraffic, as one that comes later is: planBane)
    // (a way over the baked net: only its two ends are swept, 17e-hovedled.js, and never one laid on another edition of it)
    const net = g.net; if (net && net.v !== hledVer()) return false;
    const hrs = styrHours(B, pl.speed), {Hmin, lv} = planLowWater(hour, (net ? hrs * net.s0 / B.len : hrs) * 1.5 + 0.25, a[0], a[1]), swept = fresh && STYR.swept.get(g) || [];
    const zn = planZones(boat, Hmin, side, own, a[0], a[1], z[0], z[1], ends, !!ends.from, !!to);
    const skip = (h, X, Z) => planSkip(h, X, Z, a, z, own, boat.L, zn, ends);
    const opt = planSweepOpt(boat, side, 0, dynCal(b.type).P, skip); opt.keel -= STYR.eps;
    if (due) opt.part = styrIn(B, net ? net.s0 + 1 : B.len); else if (net) opt.part = [[0, net.s0 + 1]];
    if (!(lv >= swept[0] - STYR.low) && (yield* baneFriG(B, boat, Hmin, opt))) return false;
    if (here && !prev && styrSwing(b.type, a[0], a[1], hd, B, Hmin)) return false;
    if (net && !(yield* styrFarG(B, boat, side, own, g, ends, hour + hrs, swept[1]))) return false;
    hour += hrs + (last.fish || 0);
    prev = z; from = to; hd = baneAt(B, B.len).psi;
  }
  return i === pl.wps.length;
}
// the stretches of a bane's first v m that the map is in for, and always the first HLED.swept m, where she lies
function styrIn(B, v){ const out = []; for (let s = 0; s < v; s += 250){ const e = Math.min(v, s + 250), p = baneAt(B, s), q = baneAt(B, e); if (s >= HLED.swept && !(farbKnown(p.X, p.Z, 300) && farbKnown(q.X, q.Z, 300))) continue; const l = out[out.length - 1]; if (l && l[1] === s) l[1] = e; else out.push([s, e]); } return out; }
// The map along what styrClearG sweeps, fetched. A way laid over water that is known to be open has not asked for it (kortWay), and a place it is not in for is one she cannot be let over:
// Vardø to Båtsfjord was shown and then refused, 29.12.2026
async function styrNeed(pl){ for (const g of pl && pl.b2 ? pl.b2.legs : []){ const h = baneOf(g), B = h && h.B, n = g.net, km = p => ({x:p.X / 1000, y:p.Z / 1000}); if (!B) return; for (const [u, v] of n ? [[0, n.s0 + 1], [n.s1 - 1, B.len]] : [[0, B.len]]) for (let s = Math.max(0, u); s < v; s += 500){ const p = baneAt(B, s), q = baneAt(B, Math.min(B.len, v, s + 500)); if (!(farbKnown(p.X, p.Z, 300) && farbKnown(q.X, q.Z, 300)) && !await farbNeed([km(p), km(q)], 0.25)) return; } } }
// The far end of a way over the net, days off at the most: where its map is in (it was when the way was plotted, and need not be when a
// departure set for later comes), swept as hledBane had it searched: at the lowest water of the tide's whole turn round the hour she
// comes there, and where that touches, of the hour itself. The vessels that lie there now are not asked: they will be gone, or others there,
// and the watch looks for them on the way in
function* styrFarG(B, boat, side, own, g, ends, eta, swept){ const z = g.q[g.q.length - 1], a = g.q[0], net = g.net, q = baneAt(B, net.s1);
  if (!farbKnown(z[0], z[1], 300) || !farbKnown(q.X, q.Z, 300)) return true;
  for (const [h, hrs] of [[eta - 3, 12.5], [eta - 0.5, 1.5]]){ const {Hmin, lv} = planLowWater(h, hrs, z[0], z[1]); if (lv >= swept - STYR.low) return true; const far = {from:null, to:ends.to}, zn = planZones(boat, Hmin, side, own, a[0], a[1], z[0], z[1], far, false, !!ends.to);
    const opt = planSweepOpt(boat, side, 0, dynCal(g.type).P, (t, X, Z) => planSkip(t, X, Z, a, z, own, boat.L, zn, far)); opt.boats = false; opt.keel -= STYR.eps; opt.part = [[net.s1 - 1, B.len]];
    const t = yield* baneFriG(B, boat, Hmin, opt); if (!t || t.what === 'ukjent') return true; if (t.what !== 'grunn') return false; }
  return false; }
// A scheduled cast-off is part of the synchronous minute step, also during catch-up.
function styrDue(pl, b){
  try {
    const check = styrClearG(pl, b, S.t / 60, false, true);
    let r; do { r = check.next(); } while (!r.done);
    if (r.value) return true;
  } catch (e){ console.error(e); }
  if (pl.ops && b.status === 'port'){ styrBare(pl); return true; }   // (the standing plan's trip is plotted again where she lies, styrFirst: nobody is there to look at the chart)
  const port = b.status === 'port';
  sailStop(pl, b, ['Autonav kunne ikke bekrefte ruta. Sjekk den i kartplotteren.', 'Autonav could not verify the route. Check it on the chart plotter.']);
  if (port) b.status = 'port';
  return false;
}
// Return the remaining route to the plotter through the ordinary stop. A renewed leg may already have hundreds of
// generated samples: leave those out and number the point as it will appear in the draft. Never take over a standing plan.
function styrShallowStop(pl, b, w){
  if (!planOn() || w.port || pl.halt || pl.ops || pl.returning || !meAboard()) return;
  const moored = b.port && (b.status === 'unmooring' || b.status === 'port');
  if (!moored && b.status !== 'sailing') return;
  const wps = pl.wps.slice(pl.idx).filter(p => !p.bane), n = wps.indexOf(w) + 1;
  if (!n) return;
  sailStop({...pl, wps, idx:0}, b, ['Autonav stoppet. For grunt ved WP' + n + '. Flytt punktet til dypere vann.',
    'Autonav stopped. Too shallow at WP' + n + '. Move the waypoint into deeper water.']);
  if (moored){ b.status = 'port'; b.castUntil = null; }
  return true;
}
function styrPlan(pl, find){ if (!pl || pl.b2 || pl.b2w || !planOn()) return Promise.resolve(false); const b = S.boat, vid = S.cur, ty = b.type, kn = BOAT.vmax, job = pl.b2w = {id:++STYR.job, t:S.t}, live = {pl, ms:Date.now()}; STYR_PENDING.set(job, live); find = find || planBane;
  const done = ok => { STYR_PENDING.delete(job); if (pl.b2w === job) delete pl.b2w; return ok; }, kind = w => w.berth === 'naust' ? 'naust' : 'main';
  return (async () => { try { const n0 = pl.wps.length, i00 = pl.idx, via = styrGoals(pl), inPort = (b.status === 'port' || b.status === 'unmooring') && b.port;
    let from = inPort ? planEnd(b.port, ty, berthKind(b) === 'naust' ? 'naust' : 'main') : null, a = from ? {x:from.x, y:from.y} : {x:b.pos.x, y:b.pos.y}, i0 = i00; const legs = []; let hd = b.heading;
    for (const i of via){ const w = pl.wps[i]; if (w.port) await styrMap(w.port); const to = w.port ? planEnd(w.port, ty, kind(w)) : null, z = to ? {x:to.x, y:to.y} : {x:w.x, y:w.y}, stop = wpStop(w) || i === n0 - 1;
      const o = {kn, from, to, end:stop}; let {z:z1, R} = await styrFree(find, await styrFind(find, a, z, ty, o), a, z, ty, o); if (!from) R = await styrHeadVia(find, R, a, hd, z1, ty, o, i0 === i00); live.ms = Date.now();
      // (on her, whichever vessel is bound now; the plan was changed or dropped meanwhile, or the place moved: nothing of it is used)
      if (!styrBound(vid, () => { if (S.plan !== pl || pl.b2w !== job || pl.wps.length !== n0 || pl.idx !== i00 || pl.b2) return false;
        if (S.boat !== b || b.type !== ty || w !== pl.wps[i] || (!to && (w.x !== z.x || w.y !== z.y))) return false;
        if (pl.alt && !(R && R.bane)) return false;   // (all of it or nothing, styrAlt)
        return !(R && R.shallowEnd && styrShallowStop(pl, b, w)); })) return done(false);
      if (R && R.bane) legs.push({i0, i1:i + 1, R, sea:!from && i0 > i00});
      a = z1; from = to; hd = styrEndPsi(R); i0 = i + 1; }
    for (let k = legs.length - 1; k >= 0; k--){ planInto(pl, legs[k].R, legs[k].i0, legs[k].i1); if (legs[k].sea) pl.b2.legs[pl.b2.legs.length - 1].sea = true; }
    return done(legs.length > 0); } catch (e){ return done(false); } })(); }
// one way of the plan found again from where she is (she drifted from where it starts; a vessel has come to lie in it, styrWatch):
// The plotted route keeps its checked leg while waiting for a blocked passage. Only replace it on success.
// (keep: the leg stands also in a plan that was not plotted, where no other is found)
function styrLeg(pl, g, find, keep){ if (!pl || pl.b2w || !pl.b2) return Promise.resolve(false); const b = S.boat, id = ++STYR.job; pl.b2w = {id, t:S.t}; find = find || planBane;
  const i1 = g.i0 + g.n, w = pl.wps[i1 - 1], n0 = pl.wps.length, idx0 = pl.idx, to = w && w.port ? planEnd(w.port, b.type, w.berth === 'naust' ? 'naust' : 'main') : null;
  const ty = b.type, z = to ? {x:to.x, y:to.y} : {x:w.x, y:w.y};
  const exact = !!pl.b2.plot, pos = {x:b.pos.x, y:b.pos.y}, hd = b.heading, job = pl.b2w;
  const port = w.port, berth = w.berth;
  const vid = S.cur;
  STYR_PENDING.set(job, {pl, ms:Date.now()});
  const apply = R => {
    if (S.plan !== pl || pl.b2w !== job || pl.wps.length !== n0 || pl.idx !== idx0 || !pl.b2 || !pl.b2.legs.includes(g)
        || S.boat !== b || b.type !== ty || w !== pl.wps[i1 - 1] || (!to && (w.x !== z.x || w.y !== z.y))) return false;
    if (exact && (w.port !== port || w.berth !== berth || Math.hypot(b.pos.x - pos.x, b.pos.y - pos.y) > 0.00002 || baneLeg(pl) !== g)) return false;
    if (R && R.shallowEnd) styrShallowStop(pl, b, w);
    if (S.plan !== pl || ((exact || keep) && !(R && R.bane)) || R && R.turn) return false;   // (turn: she cannot come out from where she lies as it is now; she keeps the way she has and waits)
    const Y = pl.b2;
    Y.legs.splice(Y.legs.indexOf(g), 1);
    if (R && R.bane){ planInto(pl, R, idx0, i1); Y.legs[Y.legs.length - 1].sea = true; }
    Y.at = -1;
    return !!(R && R.bane);
  };
  return (async () => {
    try {
      const o = {kn:BOAT.vmax, to, end:g.end !== false, seaA:true, exact, past:false}, F = exact && w.port && !to ? null : await styrFree(find, await styrFind(find, pos, z, ty, o), pos, z, ty, o), R = F && await styrHead(find, F.R, pos, hd, F.z, ty, o);
      // The fleet loop may have switched back to the player's boat while this one waited.
      return styrBound(vid, () => apply(R));
    } finally {
      STYR_PENDING.delete(job);
      if (pl.b2w === job) delete pl.b2w;
    }
  })();
}
// At rest the watch keeps two hull lengths and ten metres clear. Both engines sample the
// actual curve, including its end. Only a berth may have a vessel alongside it.
function styrRoom(boat){ return 2 * boat.L + 10; }
function styrTraffic(pl, g, B, boat, start, end){
  const own = BANE.own * boat.L, e0 = g.q[0], e1 = g.q[g.q.length - 1], plot = pl.b2.plot;
  const from = !plot || (!g.sea && (g.i0 ? pl.wps[g.i0 - 1].port : plot.port));
  const to = !plot || pl.wps[g.i0 + g.n - 1].port;
  // (which of them is the berth's own: the planner's rule, planSkip. A vessel by her middle; a boat on a buoy by the edge of the circle she swings on. With a
  // vessel's own reach added, a ferry of 64 m that had come to her quay 40 m from the berth was let by, and sailed through: Dønna, 31.12.2026)
  // (and of those only the ones that touch her, or are within the margin, as she lies at that berth: planBeside, steg 146)
  const at = s => { const q = baneAt(B, s); return {by:planBeside(q.X, q.Z, q.psi, boat, S.t / 60, FARB.side)}; }; let z0 = null, z1 = null;
  const by = (h, e) => Math.hypot(h.x - e[0], h.z - e[1]) < own + (h.box ? 0 : h.R || 0), skip = h => h.what !== 'båt' || (from && by(h, e0) && planBoatBy(h, z0 || (z0 = at(0)))) || (to && by(h, e1) && planBoatBy(h, z1 || (z1 = at(B.len))));
  // (the margin the planner keeps, less 5 cm for the rounding of the bane's points: a vessel it knew of never stops her, and one that has come since does while there is still room to plan from. With 1 m
  // she stopped 1.6 m off a coaster at the quay in Lindesnes, nearer than any way may begin, and lay there, 30.12.2026)
  const opt = {m:FARB.side - 0.05, boats:true, trafficOnly:true, skip}, step = Math.max(0.5, Math.min(2, boat.L / 2));
  for (let s = start; s <= end; s = Math.min(end, s + step)){
    const q = baneAt(B, s), h = farbPose(q.X, q.Z, q.psi, boat, S.t / 60, opt);
    if (h && h.what === 'båt') return {s, step, hit:h};
    if (s >= end) break;
  }
  return null;
}
// One detour search at a time for a continuous obstruction during catch-up. If no route is found,
// keep the checked leg and test for clearance each minute without flooding the worker;
// where the other one stays, half an hour later there is another search.
// Keep the notice out of the save and independent of the clock speed and other boats in the fleet.
const STYR_WAITING = new WeakMap();
function styrMinute(pl, g, B, b, start, end){
  const boat = farbBoat(b.type), room = styrRoom(boat);
  const touch = styrTraffic(pl, g, B, boat, start, Math.min(B.len, end + room));
  if (!touch){ STYR_WAITING.delete(pl); return end; }
  let wait = STYR_WAITING.get(pl);
  if (!wait){
    wait = {since:null, tried:-1e9};
    STYR_WAITING.set(pl, wait);
    log('Autonav venter: et fartøy ligger i veien.', 'Autonav is waiting: a vessel lies in the way.');
  }
  // Stop on the sampling grid. Otherwise rounding the next contact up to the next sample
  // can move a waiting hull a fraction of a metre every minute.
  const limit = start + Math.max(0, Math.floor((touch.s - start - room) / touch.step)) * touch.step;
  if (limit > start) wait.since = null;
  else if (wait.since == null) wait.since = S.t;
  else if (S.t - wait.tried >= 30 && S.t - wait.since >= 2 && !pl.b2w){
    wait.tried = S.t;
    styrLeg(pl, g);
  }
  return limit;
}
// ---- giving way on the bane (22.12.2026) ----
// The look-out (05e-sjovei.js) looks only while the game is open, and takes her to hold the course she has. On a bane she turns with
// it, and where she will be is known. So the two are taken along the ways they go, she along the bane and the other straight on (to
// her quay, where she is bound for one): she keeps her speed where that takes them clear, else as much of it as does. Where a slower
// boat comes no farther off (head on, or the other lying still) she keeps it too: the bane is what was checked free. Looked at once a
// game minute, the same in the tick and in the minute step, so a trip takes as long whether the game is open or shut. (Measured on the
// bench: the look-out's 40 % through a whole encounter, in the tick only, was 2-5 minutes at Lindesnes, Vardø, Bokn and Tustna, for
// vessels fishing where they lay and one met head on.)
// f: the parts of her speed tried, in open water and in a harbour or with the other bound to run into her; T, dt: how far ahead (s) and
// in what steps; max: game minutes she gives way for the same vessel before she goes on past her, as long as SJV.TMAX lets a manoeuvre last
// quay: how far off (m) a ferry lying at her quay is asked when she leaves it: a fast one does 900 m in the minute between two looks (500 before 02.01.2027)
const GIVE = {open:[1, 0.7, 0.4], near:[1, 0.4, 0], T:480, dt:5, max:15, gain:20, quay:1500};
// a ferry or the coastal route's ship lying at her quay at minute t: {dep, trk}, the minute she leaves it within GIVE.T, by the
// timetable (Infinity: she does not), and where she is every VIK.dt seconds from then. A skipper sees the ramp go up; the look-out saw her as
// lying still till she was under way at seven knots, right across the bow of one who had just passed her (Gutvik, 22.12.2026). Each
// minute ahead is asked for once and kept (styrMem)
function styrLeaves(K, n, t){ const t0 = Math.floor(t), T = GIVE.T / 60; let m = K.lv.get(n.id);
  if (!m || m.to < t0 || m.from > t0 || m.dep < t0) K.lv.set(n.id, m = {from:t0, to:t0, dep:Infinity, trk:null});
  const at = k => npcStates(k / 60, n.id).find(q => q.id === n.id);
  // (the minute she goes in is looked at closer, and her way after it, every VIK.dt seconds: she turns off her quay within the first minute, and a straight line over that minute cut the
  // turn, so she was taken to pass where she did not, and to go up to a minute later than she did; steg 146, 02.01.2027)
  const N = Math.round(60 / VIK.dt);
  while (m.dep === Infinity && m.to < t0 + T){ m.to++; const q = at(m.to); if (!q || !q.p) break; if (q.v >= 1){ let j = N; while (j > 1 && !((at(m.to - (j - 1) / N) || {}).v >= 1)) j--; m.dep = m.to - j / N; m.trk = []; for (let k = 0; k <= T * N; k++){ const w = at(m.dep + k / N); if (!w || !w.p) break; m.trk.push(w.p); } if (m.trk.length < 2) m.trk = null; else { m.T = []; m.trk = styrBend(m.trk, VIK.dt, u => { const w = at(m.dep + u / 60); return w && w.p; }, m.T); } } }
  return m; }
// the way of a vessel given every dt s (P), with the points between where it is not straight (at(s): where she is then; T: filled with the time
// of each). A fast ferry does 300 m in the 20 s between two of them, and turned a hundred degrees off her quay in the middle of it: the straight line
// went a hundred metres outside where she went, and a trawler waiting for her at Bodø was told to go on, and was in the bend (steg 146, 02.01.2027)
function styrBend(P, dt, at, T){ const Q = [P[0]]; T.push(0);
  const split = (a, ta, b, tb) => { if (tb - ta <= 1.3) return; const t = (ta + tb) / 2, m = at(t); if (!m || Math.hypot(m.x - (a.x + b.x) / 2, m.y - (a.y + b.y) / 2) < 0.002) return; split(a, ta, m, t); Q.push(m); T.push(t); split(m, t, b, tb); };
  for (let i = 1; i < P.length; i++){ split(P[i - 1], (i - 1) * dt, P[i], i * dt); Q.push(P[i]); T.push(i * dt); }
  return Q; }
// where along such a way she is u seconds after it began: [the point before, how far on to the next]
function styrAlong(W, u){ const n = W.trk.length, T = W.T; if (!T){ const k = Math.min(n - 1, Math.max(0, u / (W.dt || 60))), i = Math.min(n - 2, Math.floor(k)); return [i, k - i]; }
  if (u <= 0) return [0, 0]; if (u >= T[n - 1]) return [n - 2, 1]; let a = 0, b = n - 1; while (b - a > 1){ const m = (a + b) >> 1; if (T[m] <= u) a = m; else b = m; } return [a, (u - T[a]) / (T[b] - T[a])]; }
// the least distance (m) between the two, centre to centre, she at f of her speed (vc at most, m/s) from s metres along the bane, and
// when (s). The other holds her course and speed; one who lies at her quay before it is over (a ferry, n.dock) goes there in the time
// she has said, and stays: she slows down on the way in, and at the speed she has now she would be taken past her own quay (a ferry at
// Stavanger, 22.12.2026: 7.2 knots, 2.5 five seconds later, and the coast boat had slowed to let her by)
function styrPass(B, s, f, vc, n, gs){ const c = n.cog != null ? n.cog : n.hd, k = (n.v || 0) * KN_MS * gs, x0 = n.p.x * 1000, z0 = n.p.y * 1000, D = n.dock, tD = D && D.t >= 0 ? Math.max(1, D.t * 3600) : Infinity, inn = tD <= GIVE.T;
  const vx = inn ? (D.x * 1000 - x0) / tD : Math.sin(c) * k, vz = inn ? (D.y * 1000 - z0) / tD : -Math.cos(c) * k;
  let u = s, d = Infinity, at = 0, w = s, gap = Infinity; const W = n.lv, trk = W && W.trk, end = baneEnd(B, s);   // (lv: she lies at her quay and leaves it in lv.wait s: no meeting till then, styrGive)
  const me = farbBoat(B.o.type), h = (me.L + (n.L || 10)) / 2, Bn = n.B || (n.L || 10) / 4; const A = B.ahead, cap = A ? x => baneAhead(B, x, A.free, A.t) : () => vc;   // (what she may have farther on, as styrGive found it: into a harbour she slows down)
  const where = t => { if (!trk){ const m = Math.min(t, tD); return [x0 + vx * m, z0 + vz * m, n.hd != null ? n.hd : c]; }
    const [i, k] = styrAlong(W, t - W.wait), a = trk[i], b = trk[i + 1], dx = b.x - a.x, dy = b.y - a.y; return [(a.x + dx * k) * 1000, (a.y + dy * k) * 1000, dx || dy ? Math.atan2(dx, -dy) : c]; };
  for (let t = 0; t <= GIVE.T; t += GIVE.dt){ const q = baneAt(B, u), [x, z] = where(t), e = trk && t < W.wait ? Infinity : Math.hypot(x - q.X, z - q.Z) / gs;
    if (e < d){ d = e; at = t; w = u; }
    // (the mean of her speed here and where that takes her: getting under way she gains speed all through the five seconds, and was seventeen metres farther on than this said)
    const v0 = f > 0 ? Math.max(BANE.vMin, f * Math.min(baneV(B, u), cap(u))) : 0, u1 = Math.min(end, u + v0 * GIVE.dt), v = v0 && (v0 + Math.max(BANE.vMin, f * Math.min(baneV(B, u1), cap(u1)))) / 2;
    // (near: the hulls themselves, second by second)
    if (e < h + 100) for (let k = 0; k < GIVE.dt; k++){ const qk = k ? baneAt(B, Math.min(end, u + v * k)) : q, [xk, zk, ck] = k ? where(t + k) : [x, z, where(t)[2]], ek = Math.hypot(xk - qk.X, zk - qk.Z) / gs; if (ek < d && !(trk && t + k < W.wait)){ d = ek; at = t + k; w = Math.min(end, u + v * k); } if (ek > h + VIK.side + 5) continue; gap = Math.min(gap, styrGap({x:qk.X / gs, z:qk.Z / gs, hd:qk.psi, L:me.L, B:me.B}, {x:xk / gs, z:zk / gs, hd:ck, L:n.L || 10, B:Bn})); }
    if (u >= B.len) break;   // (come to the end: what passes her there is no meeting under way)
    u = Math.min(end, u + v * GIVE.dt); }
  return {d, at, u:w, gap}; }   // (u: how far along she is then; gap: the least water between the two hulls, m)
// where a vessel is each game minute for GIVE.T from t, by the clock and with her own giving way laid over (null: she does not go on as
// she goes now, or it is not known). One met head on in a fairway follows it as she does: straight on from where the other is now, a
// ship on her way round the bend ahead was taken to pass clear, till she had turned and lay right ahead. Every VIK.dt seconds while the
// game is open: a minute's way is 350 m, and a straight line over it cuts a bend by forty (a ferry into Bodø). Shut, each minute
function styrTrack(n, t){ const E = SJV.E.get(n.id), live = sjvLive(), trk = [], dt = live ? VIK.dt : 60, at = k => { const H = (t + k / 60) / 60, q0 = npcStates(H, n.id).find(q => q.id === n.id), q = q0 && E ? sjvPose(q0, E, H) : q0; return q && q.p || null; };
  for (let k = 0; k <= GIVE.T; k += dt){ const q = at(k); if (!q) break; trk.push(q); }
  if (!(trk.length > 2 && Math.hypot(trk[1].x - n.p.x, trk[1].y - n.p.y) > 0.5 * (n.v || 0) * KN_MS * dt / 1000)) return null;
  if (!live) return {wait:0, trk, dt}; const T = []; return {wait:0, trk:styrBend(trk, dt, at, T), T, dt}; }
// the water between two hulls (m): a, b {x, z, hd, L, B}, each as the line between the middles of its two ends, half its beam round it
function styrGap(a, b){ const e = q => { const l = Math.max(0, q.L - q.B) / 2, x = Math.sin(q.hd) * l, z = -Math.cos(q.hd) * l; return [q.x - x, q.z - z, q.x + x, q.z + z]; }, A = e(a), C = e(b);
  const pt = (x, z, S) => { const dx = S[2] - S[0], dz = S[3] - S[1], l = dx * dx + dz * dz, u = l > 0 ? Math.max(0, Math.min(1, ((x - S[0]) * dx + (z - S[1]) * dz) / l)) : 0; return Math.hypot(x - S[0] - dx * u, z - S[1] - dz * u); };
  const t = (x0, z0, x1, z1, x, z) => (x1 - x0) * (z - z0) - (z1 - z0) * (x - x0), cross = t(...A, C[0], C[1]) * t(...A, C[2], C[3]) < 0 && t(...C, A[0], A[1]) * t(...C, A[2], A[3]) < 0;
  return (cross ? 0 : Math.min(pt(A[0], A[1], C), pt(A[2], A[3], C), pt(C[0], C[1], A), pt(C[2], C[3], A))) - (a.B + b.B) / 2; }
// Met head on, or come up with from astern, on the line she follows herself: no speed of hers opens the distance, and the other turns
// only where there is water enough for a turn of hers, and never in a harbour (05e-sjovei.js sjvRoom; two ships in the fairway at
// Tromsdalen had none, slackened off and were sailed through, the bench, 31.12.2026). Rule 14 a: «skal begge forandre sin kurs til
// styrbord slik at de vil passere hverandre på babord side». So she goes beside the bane to starboard (B.vik, 17b-bane.js
// baneBeside), as far as there is room for, till the other is past, and back on it: only where her hull is swept free the whole of
// that way, with the margin the planner keeps. Where there is no room now she begins later, or takes the way off her so they meet where
// there is, and goes to port only for one who has no room or no wish to turn. How far along she is, and so the time, is the bane's
// own. One who comes after the first is met on the same way beside, held on longer. A slower one ahead on the same line is passed so as
// well (over), to port of it first, and that way back begins where she is past. The part of her speed the two pass clear at, 0 for none
// off: metres between them the first there is room for, the least of them between the sides; ramp: the way over in parts of what she
// goes over; dt: how often the others' way is asked for (s); job: the map being fetched; lay, ms, calm, lead: the ways beside being worked
// out, how long at a time (ms), how far off the meeting must be for that and how far on such a way begins (s; styrVikStep)
const VIK = {off:[60, 15, 0], side:15, f:[1, 0.7, 0.4], ramp:3, step:20, dt:20, past:30, most:1500, turn:45 * Math.PI / 180, ms:4, calm:90, lead:20, job:null, lay:new Map()};
// The exact map along the bane from u to v metres: at sea it need not be in (styrNeed fetches the ends). Fetched as soon as one is seen
// coming, three or four game minutes before they meet (half a minute of real time), and only while the game is open
function styrVikMap(B, u, v){ const P = []; let ok = true; for (let x = u; ; x = Math.min(v, x + 400)){ const q = baneAt(B, x); P.push({x:q.X / 1000, y:q.Z / 1000}); if (!farbKnown(q.X, q.Z, 300)) ok = false; if (x >= v) break; }
  if (!ok && !VIK.job && sjvLive()){ const j = VIK.job = farbNeed(P, 0.35).catch(() => {}).finally(() => { if (VIK.job === j) VIK.job = null; }); }
  return ok; }
// Whether those she went over for are past, s metres along at the hour H: then she may go back to the bane, and not before, whatever
// they do with their speed (one that slackened off met her on her way back, Brønnøysund). No longer than a manoeuvre lasts. Asked each
// game minute, and when she has come to where the way back begins (17b-bane.js baneTick, baneSail)
function styrNow(){ return (S.t + (typeof liveFrac === 'function' ? liveFrac() : 0)) / 60; }
function styrPast(B, s, H){ const W = B.vik, q = baneAt(B, s), gs = gridScale({x:q.X / 1000, y:q.Z / 1000}), L = BOAT.len || 10;
  for (const id of W.ids){ const E = SJV.E.get(id), n0 = npcStates(H, id).find(k => k.id === id), n = n0 && n0.p && E ? sjvPose(n0, E, H) : n0; if (!n || !n.p || (n.v || 0) < 1){ W.ids.delete(id); continue; }
    const a = ((n.p.x * 1000 - q.X) * Math.sin(q.psi) - (n.p.y * 1000 - q.Z) * Math.cos(q.psi)) / gs, met = Math.cos((n.cog != null ? n.cog : n.hd) - q.psi) < 0; if ((met ? a < 0 : a > 0) && Math.abs(a) > (L + (n.L || 10)) / 2 + 5) W.ids.delete(id); }
  if (!W.ids.size || H * 60 - W.t > GIVE.max){ W.look = W.stay; W.stay = false; }   // (look: she goes back now, and was reckoned to lie there. Those near are looked at again before she does, styrGive)
  return !W.stay; }
// The hull swept along the way beside is 60-420 ms on a phone, most of it the depth under her, and the picture stood still for it. With the
// game open and the meeting VIK.calm seconds off or more it is worked out a few milliseconds a frame (VIK.lay, by the other's id: {B, W0, K, t, it,
// W, res, no, was}: res the way found, null for none; no: none from where she is either, and was: so it was the last time), and the minute looked at
// again as soon as it is there
function styrVikAll(it){ let r; do r = it.next(); while (!r.done); return r.value; }
function styrVikStep(){ let P = null; for (const q of VIK.lay.values()) if (q.res === undefined){ P = q; break; } if (!P) return; const B = P.B, was = B.vik, t0 = performance.now(); let r = null;
  try { B.vik = P.W; do r = P.it.next(); while (!r.done && performance.now() - t0 < VIK.ms); if (r.done) P.res = r.value; } catch (e){ P.res = null; }
  P.W = B.vik; B.vik = was; if (P.res !== undefined) P.K.t = -1; }   // (the bane she is on is as it was between the frames)
// Of the parts of her speed the first the hulls pass clear at of all those near, f before the others, else the one with the most water between them.
// The rule in styrGive measures from middle to middle, and one vessel at a time: out beside the bane it took her from 0.4 of her speed, 13 m clear,
// up to all of it and into the ferry she had slackened off for, and she slackened off for one ahead with another coming up right astern
function styrMost(B, s, f0, vc, list, gs){ let f = f0, g = -Infinity; for (const k of [f0, 1, 0.7, 0.4, 0]){ let e = VIK.side; for (const q of list){ e = Math.min(e, styrPass(B, s, k, vc, q, gs).gap); if (e <= g + 1) break; } if (e > g + 1){ g = e; f = k; } if (g >= VIK.side) break; } return f; }
function styrVik(pl, g, B, b, s, t, n, list, vc, gs, soon = true){ const boat = farbBoat(b.type), h = (boat.L + (n.L || 10)) / 2, bm = (boat.B + (n.B || (n.L || 10) / 4)) / 2 + VIK.side, W0 = B.vik || null, at = (q, f) => styrPass(B, s, f, vc, q, gs), ok = (q, f) => at(q, f).gap >= VIK.side;
  const q0 = baneAt(B, s), on = Math.cos((n.cog != null ? n.cog : n.hd) - q0.psi) > 0, over = on && (n.v || 0) * KN_MS < Math.min(Math.max(baneV(B, s), baneV(B, Math.min(B.len, s + 50))), vc);   // (over: she is the faster one, and goes past it: she never lies still out there for it to pass)
  const most = () => styrMost(B, s, 1, vc, list, gs) || -1;   // (out there with no part of her speed clear of them all; -1: she lies still)
  B.vik = null; const by = ok(n, 1); B.vik = W0; if (by) return !W0 ? 0 : ok(n, 1) ? 1 : most();   // (they pass clear along the bane itself: nothing to go over for)
  if (W0 && s > W0.c) return ok(n, 1) ? 1 : most();   // (on her way back to it)
  // (clear of her on the way beside that is laid, and past before she comes to the end of it. waits: she would lie there for it)
  const clear = W0 && ok(n, 1), waits = clear && at(n, 1).u >= W0.c - 1, keep = f => { if (!over){ W0.ids.add(n.id); W0.stay = true; } return f; }, who = W => over ? [...W] : [...W, n.id];
  if (clear && !waits) return keep(1);
  const begun = W0 && (clear || s > W0.a);   // (laid farther on for another, and not come to: it may be laid anew for both)
  const others = list.filter(q => q.id !== n.id).map(q => [q, Math.min(VIK.side, at(q, 1).gap)]), cal = dynCal(b.type).P;
  const H = planLowWater(t / 60, 0.5, q0.X, q0.Z).Hmin, o = planSweepOpt(boat, FARB.side, 0, cal, null); o.keel -= STYR.eps; o.squat = Math.max(o.sqV(B.o.vmax), o.sqV(vc), o.sqV(vc / 2));
  // (clear of this one, and no closer to any of the others than she was going, clear of them or not. Asked first, it costs least)
  const good = f => ok(n, f) && others.every(([q, g]) => at(q, f).gap >= g);
  const free = function* (W, from, f){ if (W.d > B.len - VIK.past || W.c - W.b > VIK.most) return false; B.vik = W; if (!good(f)) return false; for (let u = Math.max(from, W.a) + 40; u < W.d; u += 80){ const q = baneAt(B, u); if (farbPose(q.X, q.Z, q.psi, boat, H, o)) return false; yield; }   // (what is shut most often shows itself at a few places)
    let p = baneAt(B, from); for (let u = from; u < W.d; ){ u = Math.min(W.d, u + VIK.step); const q = baneAt(B, u); if (B.P[q.i].off || farbSweep(p, q, boat, H, o)) return false; p = q; yield; } return true; };
  // (how far along each side of the closest she must be out: as far as she goes while the two lie along each other)
  const reach = (f, u) => { const v = Math.max(1, f * Math.min(baneV(B, u), B.ahead ? baneAhead(B, u, B.ahead.free, B.ahead.t) : vc)), c = Math.cos((n.cog != null ? n.cog : n.hd) - q0.psi), r = Math.abs(v - (n.v || 0) * KN_MS * c); return h * Math.min(over ? 14 : 4, v / Math.max(0.5, r)) + VIK.past; };
  // (the ways beside in turn, no nearer than u0 metres along: the first there is room for, {W, f, sg}, or null)
  const lay = function* (u0){ const E = SJV.E.get(n.id), stands = E ? !!E.slow : inHarbour(n.p) || !sjvRoom(n, Math.cos(n.hd) * gs, Math.sin(n.hd) * gs, 0.15);
    for (const sg of over ? [-1, 1] : stands ? [1, -1] : [1]) for (const f of over ? [1] : VIK.f){ B.vik = null; const e = at(n, f), m = baneAt(B, e.u), k = reach(f, e.u); if (Math.abs(sjvWrap(m.psi - q0.psi)) > VIK.turn) continue;
      for (const off of VIK.off){ const w = (off ? h + off : bm + 5) * gs, r = Math.max(VIK.ramp * w, 1.1 * Math.sqrt(6 * w * B.o.R));
        for (const a of [u0, e.u - k - r]){ if (a < u0) continue; const b1 = a + r, c = Math.max(b1, e.u + k), W = {s, t, a, b:b1, c, d:c + r, stay:!over || !!W0 && W0.stay, ids:new Set(who(W0 ? W0.ids : [])), w, nx:Math.cos(m.psi) * sg, nz:Math.sin(m.psi) * sg};
          if (yield* free(W, a, f)) return {W, f, sg}; } } }
    return null; };
  const say = sg => { if (!sjvLive()) return; const no = sg > 0 ? 'styrbord' : 'babord', en = sg > 0 ? 'starboard' : 'port', nm = n.name ? '«' + n.name + '»' : '', no2 = nm || 'et fartøy', en2 = nm || 'a vessel';
    if (over) log('Autonav går forbi ' + no2 + ' til ' + no + '. Hun går tilbake på ruta når hun er forbi.', 'Autonav goes past ' + en2 + ' to ' + en + '. She goes back to the route once she is past.');
    else log('Autonav gir til ' + no + ' for ' + no2 + ', som kommer i samme lei. Hun går tilbake på ruta når de har passert.', 'Autonav alters course to ' + en + ' for ' + en2 + ', coming along the same way. She goes back to the route once they have passed.'); };
  // (held on longer, for one who comes after the first)
  const more = function* (){ for (const f of clear || over ? [1] : VIK.f){ B.vik = {...W0, stay:false}; const u = at(n, f).u, c = Math.max(W0.c, u + reach(f, u)), W = {...W0, c, d:c + W0.d - W0.c, stay:!over || W0.stay, ids:new Set(who(W0.ids))}; if (yield* free(W, W0.c, f)) return {W, f}; } return null; };
  const none = () => { B.vik = W0; return clear ? soon ? keep(1) : 1 : W0 ? most() : 0; };
  try {
    if (!styrVikMap(B, s, Math.min(B.len, at(n, 1).u + 600))) return none();
    const P = VIK.lay.get(n.id), mine = !!P && P.B === B && P.W0 === W0 && t - P.t < 3; VIK.lay.delete(n.id);
    if (mine && P.res && s <= (begun ? W0.c : P.res.W.a)){ B.vik = begun ? P.res.W : Object.assign(P.res.W, {s, t}); if (good(P.res.f)){ if (P.res.sg) say(P.res.sg); return P.res.f; } B.vik = W0; }   // (clear of them all still, and not come to)
    // (none for her that begins VIK.lead s on: asked again from where she is, in one go, and then not before the next minute)
    if (mine && P.no && t - P.t < 1 && P.res === null){ VIK.lay.set(n.id, P); return none(); }
    if (sjvLive() && at(n, 1).at >= VIK.calm && (!mine || t - P.t < 1 && P.res === undefined || P.no && t - P.t >= 1)){
      const no = !!(mine && P.no), v = Math.max(BANE.vMin, Math.min(baneV(B, s), vc)); VIK.lay.set(n.id, mine && P.res === undefined ? P : {B, W0, K:styrMem(pl), t, no:false, was:no, W:W0, it:begun ? more() : lay(s + VIK.lead * v)}); return no || mine && P.was || clear ? none() : 1; }
    const R = styrVikAll(begun ? more() : lay(s)); if (R){ if (R.sg) say(R.sg); return R.f; }
    if (sjvLive()) VIK.lay.set(n.id, {B, W0, t, no:true, res:null});
    return none();
  } catch (e){}
  B.vik = W0; return 0; }
// what is remembered from minute to minute, by the plan: two boats of the fleet may both be on banes, played in turn. on: the vessels
// she gives way for, by id: {t0, t, give}
function styrMem(pl){ let m = STYR.mem.get(pl); if (!m) STYR.mem.set(pl, m = {leg:null, t:-1, f:1, on:new Map(), lv:new Map(), fog:{t:-1, v:1e9}}); return m; }
// which of the others are giving way, and how: one who begins to, or is done with it, is looked at again there and then. Her way is another from that moment, and a fast boat goes 770 m in the minute
// between two looks: one at her gear off Tromsø went to starboard for the line she had, which the bane turned off 400 m on, and was run into (a player's own route on the bench, steg 146, 02.01.2027)
function styrStir(){ let c = ''; if (sjvLive()) for (const [id, E] of SJV.E) if (E.t1 == null) c += id + E.side + (E.slow ? 's' : '') + Math.round((E.tgt || 0) * 100) + ';'; return c; }
// the part of her speed she has this game minute, s metres along the leg's bane (0: she lies still)
function styrGive(pl, g, B, b, s, t = S.t){ const K = styrMem(pl), stir = styrStir(); if (K.leg === g && K.t === t && K.stir === stir && !(B.vik && B.vik.look)) return K.f; if (B.vik) B.vik.look = false; K.stir = stir;
  if (t < K.t) K.on.clear();
  if (K.leg !== g) VIK.lay.clear();
  K.leg = g; K.t = t; K.f = 1;
  // (looked at in the middle of a minute, a way beside worked out or a new leg begun: the others are where they are now, as she is, and not where they were when it began, up to 700 m of their closing)
  if (sjvLive()){ const dt = styrNow() * 60 - t; if (dt > 0.05 && dt < 1.5) t += dt; }
  if (B.vik && (s >= B.vik.d || s < B.vik.s - 1 || t < B.vik.t)) B.vik = null;   // (it is behind her, or was laid from farther on than she is)
  try { const H = t / 60, q = baneAt(B, s), p = {x:q.X / 1000, y:q.Z / 1000}, gs = gridScale(p), harb = inHarbour(p), vc = baneCap(pl, B, s, t), L = BOAT.len || 10; const fr = pl.b2.cap && BANE.free.get(pl.b2.cap); B.ahead = fr > 0 ? {free:fr, t} : null;
    const v = Math.min(vc, Math.max(baneV(B, s), baneV(B, Math.min(B.len, s + 50)))) / KN_MS, A = {p, hd:q.psi, cog:q.psi, v, L, cls:colregOwnCls(b)}, vis = sjvVisAt(H, p), dark = sjvDark(H, p);
    // (those near, with where they will be along the way they follow: styrTrack)
    const far = n => (n.p.x - p.x) ** 2 + (n.p.y - p.y) ** 2, all = npcStates(H).filter(n => n.p).sort((a, c) => far(a) - far(c)), way = new Map();
    for (const n of all) if (n.v > 0.3 && !sjvSkip(n) && Math.abs(n.p.x - p.x) <= 2.5 * gs && Math.abs(n.p.y - p.y) <= 2.5 * gs){ const lv = styrTrack(n, t); way.set(n.id, lv ? Object.assign({}, n, {lv}) : n); }
    const met = [...way.values()];
    if (B.vik && B.vik.stay) styrPast(B, s, H);
    for (let n of all){   // (the nearest first: the way beside is laid for the one she meets first, and held on for the next)
      // (one lying at her quay is 'moor', which sjvSkip passes over: asked before it)
      // (under way from 0.3 knots, where the vessels that lie still, fixBoats, leave off: between the two one creeping over the bane was seen by neither)
      if (!(n.v > 0.3)){ if (n.type !== 'ferry' && n.type !== 'coastal' || n.hidden || Math.hypot(n.p.x - p.x, n.p.y - p.y) > GIVE.quay / 1000 * gs) continue; const W = styrLeaves(K, n, t); if (!W.trk) continue; n = Object.assign({}, n, {lv:{wait:(W.dep - t) * 60, trk:W.trk, T:W.T, dt:VIK.dt}}); }
      else if (sjvSkip(n)) continue;
      if (Math.abs(n.p.x - p.x) > 2.5 * gs || Math.abs(n.p.y - p.y) > 2.5 * gs) continue;
      // (coming the other way, or up from astern: where the two would come on the same line she goes beside it, on the way in to a harbour
      // as well. A ship out from Rørvik was met so, and a ferry into Bodø came up from astern and over her as she stopped for it)
      const m = !n.lv && way.get(n.id) || n; let tail = false;   // (tail: a slower one ahead on the line she follows)
      if (!n.lv && way.has(n.id)){ const e = styrPass(B, s, 1, vc, m, gs), T = m.lv && m.lv.trk, k = T ? styrAlong(m.lv, e.at)[0] : 0, c = T ? Math.atan2(T[k + 1].x - T[k].x, -(T[k + 1].y - T[k].y)) : n.cog != null ? n.cog : n.hd, rel = Math.cos(c - baneAt(B, e.u).psi);
        const line = rel < -0.5 || rel > 0.5 && Math.abs(n.v - v) > 1, on = line && e.gap < VIK.side, soon = e.at <= 60 * sjvLead({lim:colregLim(L, n.L)}, v); if (!soon && !B.vik){ if (on) styrVikMap(B, s, Math.min(B.len, e.u + 600)); } else if (B.vik && line || on){ const f = styrVik(pl, g, B, b, s, t, m, met, vc, gs, soon); if (f){ K.f = Math.min(K.f, Math.max(0, f)); continue; } }
        tail = rel > 0.5 && n.v < v && e.gap < VIK.side; }
      const M = K.on.get(n.id), rng = Math.hypot(n.p.x - p.x, n.p.y - p.y) / gs, R = colregSit(A, n, {gs, fog:vis < SJV.FOG && rng > sjvSeenKm(n.L || 10, vis, dark)});
      if (M && t - M.t <= 3) R.give = M.give;   // (the roles stay as they were when she began: rule 17 a)
      const must = R.give === 'a' || R.give === 'both' || R.dk || !!n.lv, hull = (L + (n.L || 10)) / 2;
      // (overtaking she may pass closer than she may cross ahead: 40 m between the hulls, or she would lie behind a slower boat all the way)
      const one = styrPass(B, s, 1, vc, m, gs), want = harb || !must || n.lv ? hull + ((harb || n.lv) && must ? 40 : 15) : R.sit === '13a' ? hull + 40 : R.lim;
      // (begun within the look-out's own reach, 1.2 km or the time a manoeuvre takes, and for no less than a tenth under the distance)
      if (one.d >= 0.9 * want || one.at > (must ? 60 * sjvLead(R, v) : 180) && (!must || rng > SJV.ROWN)) continue;
      // (a slower one ahead that there was no room to pass: behind it for as long as it takes, for she still gets on)
      if (M && !tail && t - M.t0 >= GIVE.max){ if (t - M.t0 < 2 * GIVE.max) continue; K.on.delete(n.id); }
      let f = 1, d = one.d;
      for (const k of harb || !must || n.lv ? GIVE.near : GIVE.open){ if (k === 1) continue; const e = styrPass(B, s, k, vc, m, gs).d; if (e > d + GIVE.gain){ d = e; f = k; } if (d >= 0.9 * want) break; }
      // (she would still touch the other, or nearly: she stops, where that is better; rule 8 e)
      if (f > 0 && d < hull + 15){ const e = styrPass(B, s, 0, vc, m, gs).d; if (e > d + 5){ d = e; f = 0; } }
      // (a ferry about to leave her quay along the line she comes in on: the middles say little there, 43 m between them is 32 m of water where she waits and none where she
      // goes on. The water between the hulls decides then, so she waits outside till the ferry is past: Gutvik, steg 146, 02.01.2027)
      if (n.lv){ let g = f === 1 ? one.gap : styrPass(B, s, f, vc, m, gs).gap; if (g < VIK.side) for (const k of GIVE.near){ if (k === f) continue; const e = styrPass(B, s, k, vc, m, gs).gap; if (e > g + 5){ g = e; f = k; } } }
      if (f === 1) continue;
      const w = M && K.on.has(n.id) ? M : {t0:t, give:n.lv ? 'a' : R.give}; w.t = t;
      if (!K.on.has(n.id)){ K.on.set(n.id, w); if (sjvLive()) log('Autonav slakker av for å vike' + (n.name ? ' for «' + n.name + '»' : '') + '. Hun tar opp farten igjen når det er klart.', 'Autonav slows down to give way' + (n.name ? ' to «' + n.name + '»' : '') + '. She picks up speed again when it is clear.'); }
      K.f = Math.min(K.f, f); }
    if (K.f < 1 && met.length > 1) K.f = styrMost(B, s, K.f, vc, met, gs);   // (slackened off for one: not into another)
    for (const [id, m] of K.on) if (t - m.t > 2 * GIVE.max) K.on.delete(id);
  } catch (e){}
  return K.f; }
// the safe speed in restricted visibility (m/s, 1e9 for none; rule 6 and 19 b), outside a harbour: the look-out's own (05e-sjovei.js
// sjvEval, SJV.cap), for both engines. Once a game minute
function styrFogV(pl, p, t){ const F = styrMem(pl).fog, H = t / 60; if (F.t === t) return F.v; F.t = t; F.v = 1e9;
  const vis = sjvVisAt(H, p); if (!(vis < SJV.FOG) || inHarbour(p)) return F.v;
  const eye = sjvSeenKm(10, vis, sjvDark(H, p)) * 1000, rk = typeof radarKind === 'function' ? radarKind() : null;
  return F.v = sjvSafeMs(rk ? sjvSeenSafeM(eye / 1000, rk) : eye); }
// The watch (valg 1, «Liggende er hindre», and what was not there when the plan was made): what she may do along the bane now.
// - A vessel she must keep clear of: she does not leave the bane, which is what was checked free; she slackens where that opens the
//   distance (styrGive, the same as in the minute step). After a fog signal ahead, heard only while the game is open, no more than
//   the minimum steerage speed (sjvFogCapV, rule 19 e).
// - A vessel lying still in the bane ahead (it came after the plan was made: the planner goes round those that lie there then):
//   looked for at intervals of at most two metres as far as she needs to stop and two lengths more. She waits for
//   it, and after two game minutes the way is found again from where she is, round it.
// Gives baneTick's o: {hold, v (m/s at most)}. Only while the game is looked at: the minute step has the bane's own speeds.
function styrWatch(pl, b, d){ const o = {hold:false, v:1e9}, K = STYR.look;
  try { sjvFresh(true); const cap = sjvFogCapV(); if (cap < 1e8){ if (cap > 0) o.v = cap; else o.hold = true; } } catch (e){}
  const g = baneLeg(pl), Y = g && baneOf(g); if (!Y) return o; const B = Y.B, s = pl.b2.at === g.i0 ? pl.b2.s : 0;
  o.f = styrGive(pl, g, B, b, s); if (!(o.f > 0)) o.hold = true;
  styrVikStep();
  if (K.pl !== pl || K.leg !== g || K.t !== S.t || Math.abs(s - K.s) > 3){
    if (K.pl !== pl) K.again = -1e9;
    if (K.pl !== pl || K.leg !== g){ K.since = 0; K.told = false; }
    const was = K.pl === pl && K.leg === g && K.hit ? K.hit.s - s : 0; K.pl = pl; K.leg = g; K.t = S.t; K.s = s; K.hit = null;
    // (one she has seen is looked for until it is gone, however slowly she goes by then: with the way she needs to stop alone, she lost sight of it as she stopped, went on, and stopped)
    try { const boat = farbBoat(b.type), v = Math.abs(d.u) + Math.abs(d.v), look = Math.min(B.len - s, Math.max(v * v / 0.4, was) + styrRoom(boat));
      K.hit = styrTraffic(pl, g, B, boat, s, s + look);
      // (sea ice ahead stops her as it does in the minute step, baneSail: the planner's map knows the land and the water, not the ice)
      if (typeof groundCheck === 'function' && look > 1){ const q0 = baneAt(B, s), q1 = baneAt(B, s + Math.min(look, 60)); let gp = null; try { gp = groundCheck({x:q0.X / 1000, y:q0.Z / 1000}, {x:q1.X / 1000, y:q1.Z / 1000}, 0); } catch (e){} if (gp && gp.ice){ sailStop(pl, b, iceWhy(gp)); o.hold = true; return o; } } } catch (e){} }
  // (she slows down for it and lies still at the room styrMinute keeps, and from there the two minutes are counted)
  if (K.hit){ const left = K.hit.s - s - styrRoom(farbBoat(b.type)); if (left > K.hit.step){ o.v = Math.min(o.v, Math.sqrt(0.4 * left)); return o; }
    o.hold = true; if (!K.since) K.since = S.t; if (!K.told){ K.told = true; log('Autonav venter: et fartøy ligger i veien.', 'Autonav is waiting: a vessel lies in the way.'); }
    if (S.t - K.since >= 2 && S.t - K.again >= 5 && !pl.b2w){ K.again = S.t; styrLeg(pl, g); } }
  else { K.since = 0; K.told = false; }
  return o; }
