// ---------- the radar (steg 181, docs/planer/radar.md) ----------
// Before 01.12.2026 the radar was only the antenna turning on the boat (EQUIP radar and radarA, 02-species-gear.js). Now it is an
// instrument: the picture over the chart plotter (ui/03h-radar.js: the sweep, the land's echoes with the shadow behind, the vessels'
// echoes, the targets with a risk of collision marked as an ARPA does), and Autonav uses it in restricted visibility by the rules of
// the road (sjøveisreglene FOR-1975-12-01-5, read on Lovdata 01.12.2026, sist endret FOR-2025-06-26-1372): rule 6 b (the safe speed
// of «fartøy som bruker radar», from the range it detects a small vessel at, 6 b iv and vi), 7 b (long-range scanning for an early
// warning: Autonav's manoeuvre under rule 19 begins further off) and 19 e («Unntatt når man er kommet til at det ikke er fare for
// sammenstøt …»: with the radar's plot she slows for a fog signal only when there is a risk). Without a radar everything is as before:
// the radar only adds (Jonas 01.12.2026: «slik at den faktisk har en oppgraderingsverdi»).
// The figures are estimates for a start (CLAUDE.md: the numbers are starting values): a 24" radome of about 4 kW has a beam of about
// 3.9 degrees and an open 4 ft array about 1.9 (the makers' data sheets give 3.5-5.2 and 1.8-2.0); the range a radar sees a small boat at
// is far under its scale, by the radar horizon and her small echo (rule 6 b iv), here 2.5 and 3.5 nautical miles for a 10 m boat.
// The sea-going ships have their own radar as part of the ship (EQUIP's note: they cannot fit the bought ones), 'ship' below.
const RADAR = {
  kinds:{
    radar:{nm:6, beam:3.9, h:3.5, small:2.5, bird:2.5},     // the radome on the wheelhouse roof (up to 12 m)
    radarA:{nm:8, beam:1.9, h:6, small:3.5, bird:6},      // the open array on the mast (10-21 m)
    ship:{nm:8, beam:1.2, h:12, small:4, bird:6}},        // the ship's own (from 21 m, where radarA no longer fits)
  // bird: how far (nm) the radar's bird mode sees a feeding flock of seabirds (steg 182): radomes 1.5-3 nm, open arrays 5-8 nm
  // (Furuno: 4-6 nm in good conditions, furuno.com/en/technology/radar/display; skippers in Salt Water Sportsman: a DRS4D-NXT radome
  // about 2 nm, an open array about 5 nm, «open arrays beat radomes»; Simrad Halo20+ radome 1.5 nm on diving gannets)        // the ship's own (from 21 m, where radarA no longer fits)
  rpm:24,          // the antenna's turns a minute (real time: the antenna is a thing on board, not a clock in the world)
  spokes:360,      // the picture's bearings (a degree each)
  bins:80,         // the steps out along a bearing
  face:4,          // how many steps of land the face of a coast echoes before the land shadows what is behind it
  rown:2.4,        // km: where Autonav's manoeuvre under rule 19 begins with a radar (7 b, the early warning; SJV.ROWNF 1.8 without),
                   // under the 2.5 km a manoeuvre ends at (sjvEval)
};
// the radar the boat has, or null: the bought ones where they fit her (the open array before the dome), the ship's own from 21 m
function radarKind(eq, type){
  eq = eq || (typeof S !== 'undefined' && S && S.equip) || {}; type = type || (typeof S !== 'undefined' && S && S.boat && S.boat.type);
  const V = VESSELS[type]; if (!V) return null;
  if (eq.radarA && equipFits('radarA', type)) return 'radarA';
  if (eq.radar && equipFits('radar', type)) return 'radar';
  const fA = EQUIP.radarA.fit; if (fA && fA.maxLen && V.len > fA.maxLen) return 'ship';
  return null;
}
// the radar horizon (km) between an antenna h m up and a target ht m up (the standard radio horizon, 2.21 nm × (√h + √ht))
function radarHorizonKm(h, ht){ return 2.21 * (Math.sqrt(Math.max(0, h)) + Math.sqrt(Math.max(0, ht))) * NM; }
// how far (km) the radar of kind k detects a vessel L m long: her small echo grows with her length (as the square root, an estimate),
// under the scale and the horizon (her height about a quarter of her length, at least 1.5 m)
function radarSeesKm(k, L){
  const R = RADAR.kinds[k]; if (!R) return 0; L = Math.max(4, L || 10);
  return Math.min(R.nm * NM, R.small * NM * Math.sqrt(L / 10), radarHorizonKm(R.h, Math.max(1.5, L / 4)));
}
// the scale the picture shows (km)
function radarRangeKm(k){ const R = RADAR.kinds[k]; return R ? R.nm * NM : 0; }
// One bearing of the picture: the land along it from the boat at p (grid km), bearing a (radians on the grid, 0 north), out to rk km in
// RADAR.bins steps. land(q) says whether q is land. The face of the first land echoes (at most RADAR.face steps deep), and everything
// behind it is in its shadow (a low coast hides what lies behind it; the mountains behind that a real radar sees over it are left out,
// an estimate). Returns {e: the echo in each step (0 or 1), sh: where the shadow begins (km; Infinity for none)}
function radarSpoke(p, a, rk, land){
  const n = RADAR.bins, e = new Uint8Array(n), dx = Math.sin(a), dy = -Math.cos(a), step = rk / n;
  let hit = -1, sh = Infinity;
  for (let i = 1; i < n; i++){
    const r = (i + 0.5) * step, q = {x:p.x + dx * r, y:p.y + dy * r};
    let L = false; try { L = !!land(q); } catch (err){ L = false; }
    if (L){ if (hit < 0){ hit = i; sh = i * step; } if (i - hit < RADAR.face) e[i] = 1; else break; }
    else if (hit >= 0) break;
  }
  return {e, sh};
}
// The vessels the radar sees from A (sjvOwn's shape: p, hd, cog, v knots, L) in list (npcStates' shape), with kind k: within the range
// it sees each at (radarSeesKm), not in the shadow of the land (shadowAt(bearing) the km the land's shadow begins on that bearing, or
// Infinity), not hidden, not herself. Each with the bearing (radians, grid), the range (km), and the plot (colregSit: the CPA in m, the
// time to it in game minutes, the risk and the limit), so the picture can mark a target with a risk (the ARPA). gs: the grid's scale.
function radarTargets(A, list, k, shadowAt, gs){
  const out = []; if (!RADAR.kinds[k] || !A || !A.p) return out; gs = gs || 1;
  for (const n of list || []){
    if (!n || n.hidden || !n.p || n.id === '_own') continue;
    const dx = n.p.x - A.p.x, dy = n.p.y - A.p.y, rng = Math.hypot(dx, dy) / gs;
    if (rng > radarSeesKm(k, n.L || 10) || rng < 0.02) continue;
    const brg = Math.atan2(dx, -dy);
    if (shadowAt && rng > shadowAt(brg)) continue;
    let R = null; try { R = colregSit(A, n, {gs}); } catch (err){ R = null; }
    out.push({id:n.id, p:n.p, L:n.L || 10, brg, rng, cog:n.cog != null ? n.cog : n.hd, v:n.v || 0, cpa:R ? R.cpa : Infinity, tcpa:R ? R.tcpa : -1, risk:!!(R && R.risk), lim:R ? R.lim : 0});
  }
  return out;
}
// Whether the radar of kind k at p (grid km) sees vessel n: within the range it sees her length at, and no land on the line between
// them (sampled every 100 m, the first and last 60 m left out: the quay she lies at, the shore round the boat). land(q) says whether q is
// land (radarLandCore by default: the coast where its pack is in, else the national core; a block not in counts as water). gs: the
// grid's scale. Autonav's rule 19 asks it, so a vessel in the shadow of an island is met as without a radar (6 b iv, 7 c)
function radarSeesTarget(k, p, n, gs, land){
  if (!RADAR.kinds[k] || !n || !n.p || !p) return false; gs = gs || 1; land = land || radarLandCore;
  const rng = Math.hypot(n.p.x - p.x, n.p.y - p.y) / gs; if (rng > radarSeesKm(k, n.L || 10)) return false;
  const st = Math.max(1, Math.ceil(rng / 0.1));
  for (let i = 1; i < st; i++){ const f = i / st, d = f * rng; if (d < 0.06 || rng - d < 0.06) continue;
    let L = false; try { L = !!land({x:p.x + (n.p.x - p.x) * f, y:p.y + (n.p.y - p.y) * f}); } catch (e){ L = false; } if (L) return false; }
  return true;
}
// land for the radar in the core: the coast with detail where its pack is in, else the national core's 200 m; never asks for a pack
function radarLandCore(q){
  if (!(q.x >= MAPB.x0 && q.y >= MAPB.y0 && q.x < MAPB.x1 && q.y < MAPB.y1)) return true;
  if (mapSimAt(q)){ try { return landNat0(q); } catch (e){ /* the block is not in: the core below */ } }
  return isLandFar(q);
}
// the flocks of seabirds the radar sees from p (steg 182, core/12s-fugl.js): within its bird range, the bigger flocks a little further
// (the range grows with the root of the flock's size against 40 birds), and not in the land's shadow (shadowAt as radarTargets)
function radarFlocks(k, p, flocks, shadowAt, gs){
  const R = RADAR.kinds[k], out = []; if (!R || !p) return out; gs = gs || 1;
  for (const f of flocks || []){
    const dx = f.p.x - p.x, dy = f.p.y - p.y, rng = Math.hypot(dx, dy) / gs, brg = Math.atan2(dx, -dy);
    if (rng > R.bird * NM * Math.min(1.3, Math.sqrt(Math.max(1, f.n) / 40))) continue;
    if (shadowAt && rng > shadowAt(brg)) continue;
    out.push({id:f.id, p:f.p, n:f.n, rng, brg, str:f.str});
  }
  return out;
}
// the ARPA's alarm: a target with a risk of collision within the window (game minutes; the warning's, SJV.TW, or SJV.TWF in fog)
function radarDanger(t, win){ return !!(t && t.risk && t.tcpa > 0 && t.tcpa <= win); }
// Rule 19 e with and without the radar (sjvEval asks it for a vessel not in sight, forward of the beam, closing, the CPA under 1.3 times
// the limit): heard, her fog signal heard within three game minutes; R, the plot (colregSit). Without the radar as before: a fog signal
// heard ahead, or close quarters she cannot keep out of (under a kilometre and the CPA under half the limit). With the radar she has
// «kommet til» whether there is a risk (7 b, the plot): a fog signal slows her only when the CPA is under the limit
function sjvE19Hit(R, heard, radar){
  const close = R.rng < 1000 && R.cpa < 0.5 * R.lim;
  return radar ? (heard && R.cpa < R.lim) || close : heard || close;
}
// the distance (m) Autonav's safe speed in restricted visibility is reckoned from (rule 6 b iv and vi with a radar, 19 b): what she
// sees (the visibility by day, a small boat's lanterns in the dark), or, with a radar, where it detects a small boat if that is further
function sjvSeenSafeM(seenKm, k){ return Math.max(seenKm, k ? radarSeesKm(k, 10) : 0) * 1000; }
