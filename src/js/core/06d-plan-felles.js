// ===== The plan's shared parts (Ø12 C, 08.11.2026). The old operations plan (23.10.2026: its engine and its page, DRIFTUI) was
// taken out when Driftsplan 2 had replaced it (Jonas 05.11.2026: «Ja, rydd bort den gamle»). What Driftsplan 2 (06g-plan2.js,
// 06h-plan2-engine.js, ui/05d-plan2.js, ui/03g-planmap.js) and the rest of the game still use from it is kept here: the clock, the legs
// between the places found along the fairways, the crew's rest, the rules at the places and the player's own catch marks.
// A save with a plan of v3 or older is switched off with a word by plan2Ops (06g-plan2.js); the gear in the sea stays where it is.
// The callers go straight to Driftsplan 2 (plan2Step, plan2Landed, plan2Wx); who sails her when you are not aboard is actingSkipper in
// 13-work.js (Ø12 D, 12.11.2026).
const DRP = {bigLen:24, legsMax:240};
const PLAN_KIND = {line:'line', garn:'garn', teiner:'teine'};
const drKind = o => PLAN_KIND[o.rig] || null;
const drJig = o => !drKind(o) || !!o.jig;
const driftHod = H => { const g = gDate(H); return g.getUTCHours() + g.getUTCMinutes() / 60; };
const driftClock = h => { const x = ((h % 24) + 24) % 24, hh = Math.floor(x), mm = Math.round((x - hh) * 60); return String(mm === 60 ? (hh + 1) % 24 : hh).padStart(2, '0') + ':' + String(mm === 60 ? 0 : mm).padStart(2, '0'); };

// ---- what a place gives: only what the player knows (Jonas 09.10.2026: the plan shows no expected catch; where the fish stand is found by
// fishing). His own catch marks near the place (S.marks: the jig's kg an hour, the gear's kg a unit and its soak) from the last PLAN_MEMO
// days; a place he has not fished is reckoned at an ordinary rate (HEATG.fair), so the plan never tells where the fish are.
const PLAN_MEMO = 14 * 1440, PLAN_NEAR = 1.5;
function planMark(p, g){ let best = null, bd = PLAN_NEAR; for (const m of (S.marks || [])){ if ((m.g || null) !== (g || null) || S.t - m.t > PLAN_MEMO) continue; const d = dist(m, p); if (d < bd){ bd = d; best = m; } } return best; }
function planJigRate(p){ const m = planMark(p, null); return m && m.kgph > 0 ? m.kgph : HEATG.fair.jig * heatRigFactor(); }

// ---- the legs between the places, found along the fairways (11-route.js leiaRoute) and kept in o.legs: {w [[x, y] …] the points before
// the end, d km}; the hours are reckoned at the boat's cruising speed when the leg is used. A leg between two places at sea with clean
// water between them is straight and needs no search.
const drCK = (p, port) => port ? 'p:' + port : p.x.toFixed(3) + ',' + p.y.toFixed(3);
const drLK = (a, ap, b, bp) => drCK(a, ap) + '>' + drCK(b, bp);
const drLegD = (pts, from) => { let d = 0, a = from; for (const p of pts){ if (a) d += dist(a, p); a = p; } return d; };
const drH = d => d / (Math.max(1, BOAT.vcruise || 7) * NM);
function drLeg(o, a, ap, b, bp){
  if (!a || !b) return null;
  const key = drLK(a, ap, b, bp); if (drCK(a, ap) === drCK(b, bp) || dist(a, b) < 0.005) return {w:[], h:0};
  const L = o.legs[key]; if (L) return L.none ? null : {w:L.w, h:drH(L.d != null ? L.d : drLegD(L.w.map(q => ({x:q[0], y:q[1]})).concat([b]), a)), d:L.d};
  if (!ap && !bp){ let clean = false; try { clean = !groundCheck(a, b); } catch (e){} if (clean){ const d = dist(a, b); return {w:[], h:drH(d), d}; } }
  return null;
}
function drLegPut(o, key, r, a, b){
  o.legs[key] = r && r.wps && !r.why && r.wps.length ? {w:r.wps.slice(0, -1).map(q => [+q.x.toFixed(4), +q.y.toFixed(4)]), d:Math.round(drLegD(r.wps, a) * 1000) / 1000, t:S.t} : Object.assign({none:true, t:S.t}, r && r.why ? {why:1} : null);   // (why: searched for and not there; without it the search itself failed, the map was not in)
  const ks = Object.keys(o.legs); if (ks.length > DRP.legsMax){ ks.sort((x, y) => (o.legs[x].t || 0) - (o.legs[y].t || 0)); for (const k of ks.slice(0, ks.length - DRP.legsMax)) delete o.legs[k]; }
}
// a way for one boat of the company, with her own draught whichever boat is followed (11-route.js LEIA_B): begun while she is bound, after
// the searches under way for other boats have ended (15 s at most), and done again when one for another boat came on top of it
async function drRoute(vid, a, b, ap, bp){
  let r = null;
  for (let n = 0; n < 4; n++){
    for (const t0 = Date.now(); LEIA_RUN.some(q => q.vid !== vid) && Date.now() - t0 < 15000;) await new Promise(f => setTimeout(f, 20));
    r = await p2On(vid, () => leiaRoute(a, b, ap || null, bp || null)); if (!r || !r.mixed) break;
  }
  return r;
}
// every way asked for is there: the plan that stands «Finner veien …» goes on in this minute, not when its ten are over (V2 A in
// docs/planer/fangst-lik.md: they cost 2.3 % of the catch each time a way was missing, however fast it was found)
function drFound(o, pairs){ const w = o.run && o.run.wait; if (o.on && w && w.k === 'route' && o.hold && pairs.every(q => { const L = o.legs[drLK(q.a, q.ap, q.b, q.bp)]; return L && !L.none; })) o.hold = 0; }
// the legs still missing are found in the background, one vessel at a time (the plan waits for them meanwhile)
const DRBUSY = new Map();
function drFetch(o, pairs, vid){
  vid = vid || S.cur; if (DRBUSY.has(vid) || !pairs.length) return DRBUSY.get(vid) || Promise.resolve();
  const job = (async () => {
    for (const q of pairs){ const key = drLK(q.a, q.ap, q.b, q.bp), L0 = o.legs[key]; if (L0 && (!L0.none || S.t - (L0.t || 0) < 60)) continue;
      let r = null; try { r = await drRoute(vid, q.a, q.b, q.ap, q.bp); } catch (e){ console.error(e); }
      drLegPut(o, key, r, q.a, q.b); if (DRBUSY_T.has(vid)) DRBUSY_T.set(vid, Date.now()); }   // (the wait below is for one way at a time)
    drFound(o, pairs);
  })().finally(() => { DRBUSY.delete(vid); DRBUSY_T.delete(vid); DRLATE.delete(vid); });
  DRBUSY.set(vid, job); DRBUSY_T.set(vid, Date.now()); return job;
}
// (a plan waits for a leg being fetched: the catch-up while the game was closed stops until it is in, as for the sailing's replan,
// sailWaiting, so the boat does not lie «Finding the way …» for the rest of a chunk of up to 3000 minutes; DP3-4. DRBUSY_MAX for each way:
// 20 s for all of them until D4-1b, and a phone that took longer played the rest of the time away with her at the quay, V3 A in
// docs/planer/fangst-lik.md. One that takes longer than that is given up, and the plan says so and stops, plan2Late)
const DRBUSY_T = new Map(), DRBUSY_MAX = 120000, DRLATE = new Set();
function drWaiting(){ const now = Date.now(); for (const r of SHELTER.run.values()) if (now - r.t < SHELTER_MAX) return true; for (const [vid, t] of DRBUSY_T){ if (now - t < DRBUSY_MAX) return true; DRLATE.add(vid); } return false; }
// a way to shelter being found (06-services.js shelterReturn, S.shelter): the plan waits for it (plan2Guard), and so does the time away
// (drWaiting): before 20.12.2026 it did not, so the hours away played on with her lying idle in the sea she was to leave. S.shelter is
// saved with the state, and the search lives only in the page that began it: a page closed while it ran came back with the flag on and
// nothing to take it away, and a search that answered after she was no longer lying idle left it on too (shelterReturn's `still`). The
// plan then stood «På» and «Klar» at the quay for good, «båten venter på en vei i ly» in its log (a player by e-mail 18.12.2026; 41 of
// 406 plan players in nine days). So a search holds the plan and the time away only while this page runs it and for SHELTER_MAX at
// most, from when it began (as drWaiting and sailWaiting, and under the 30 s the catch-up screen waits, ui/11-boot.js catchTick). The
// searches this page runs are in SHELTER.run, by the boat (22.12.2026), so S.shelter with none running is a save's, and it goes. A search
// past the limit stays there: it holds nothing more, but its answer is still hers if she lies idle when it comes (`still`), as before.
// shelterBusy is the bound boat's own; the time away waits for any of them.
const SHELTER_MAX = 20000;
function shelterBusy(){
  if (S.shelter && !SHELTER.run.size) S.shelter = null;
  const r = SHELTER.run.get(S.cur); return !!r && Date.now() - r.t < SHELTER_MAX;
}
// a leg that was not found is tried again after an hour
function drLegsStale(o){ for (const k in o.legs) if (o.legs[k].none && S.t - (o.legs[k].t || 0) > 60) delete o.legs[k]; }

// ---- the crew: rested, and had enough (Driftsplan 2's limits, DRP2 in 06g-plan2.js)
// (those resting in a bunk at sea count, Mannskapsstyring S3: the rest at anchor waits for them too; the kontroll 09.12.2026)
function drFat(){ const C = crewAboard(null, true).filter(c => !c.sleepW); return C.length ? Math.max(...C.map(c => c.fatigue || 0)) : null; }
function drRested(){ if (skipOn()) return true; const f = drFat(); return f == null || f <= DRP2.rested; }
function drTired(){ if (skipOn()) return false; const f = drFat(); return f != null && f >= DRP2.tired; }
// you took the boat over: your own route, Autonav, «Stopp» or the wheel by hand. The plan waits until you give her back («Fortsett planen»)
const drTook = () => !!(S.plan && !S.plan.ops) || (typeof helmOn === 'function' && helmOn());

// ---- a closed place at the hour H (Jonas 23.10.2026); o: {fields, jigs, rig, jig}. (plan2Check asks it; the quota is not the plan's
// business in Driftsplan 2: the landing confiscates what goes over, 06h-plan2-engine.js plan2RulesWhy)
function drRulesWhy(o, H){
  const kind = drKind(o), hand = !(S.equip && S.equip.jukse > 0);
  // (the pots' own species, potSp: the snow crab vessel's conical pots take snow crab, H3c; the hour H the plan asks for)
  for (const [i, f] of o.fields.entries()){ const why = ruBlockMsg({p:f, len:BOAT.len, gear:o.rig === 'teiner' ? 'teiner' : kind, sp:kind === 'teine' ? potSp(undefined, undefined, f) : null, H}); if (why) return {k:'closed', fix:'places', no:'Felt ' + (i + 1) + ' er stengt: ' + why, en:'Field ' + (i + 1) + ' is closed: ' + why}; }
  if (drJig(o)) for (const [i, j] of o.jigs.entries()){ const why = ruBlockMsg({p:j, len:BOAT.len, gear:'juksa', sp:null, hand, H}); if (why) return {k:'closed', fix:'places', no:'Juksplass ' + (i + 1) + ' er stengt: ' + why, en:'Jig place ' + (i + 1) + ' is closed: ' + why}; }
  return null;
}
