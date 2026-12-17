"""Every place a boat can lie, with the older coastal vessel (13.11.2026; Jonas: «Test å start fra alle kaiplasser, butikker, verft, rorbuer,
fiskemottak med den eldre kystbåten å se om du kan starte en rute som går en eller annen plass. Å se at det faktisk fungerer både å ligge der
med båten med tanke på størrelse og dypgående, men også at det faktisk er mulig å seile videre der i fra … Jeg MÅ vite at alle stedene i
spillet fungerer som de skal og at spillere ikke blir stuck NOEN steder»).
kyst21 (21 m, 3.4 m draught) at each place along the whole coast: the harbours (PORTS: the plants, the tackle shops, the yards and Senja's
own), the rorbuer (src/data/rorbuer.json, where their shore is found) and Father's naust by each start plant. For each:
  - lie: where she lies, her hull is on water (berthPose, five points, isLand) with her draught under her at the lowest tide (depthF,
    chart datum). The rorbuer and the naust take boats up to 15 m (SITE_MAXLEN; Jonas 13.11.2026 «Grense ved 15 m»): there kyst15
    (14.99 m, 3.0 m) is sailed from, and kyst21 must not be offered the place (rorbuTarget, naustTarget, moorAll; berthKind);
  - route: Autonav finds a way from there to the nearest other harbour 2-200 km off or open water within 3 km (leiaRoute; up to three tried), no leg over land;
  - sail: «Kast loss», and she sails it with the boat model (dynTick, as the game's loop does when it is looked at, and the minute step)
    and lies in the harbour she was sent to, without running aground, within the time the route takes and a margin.
Needs the whole coast (dist-vec). LITE. Prints a FEIL line per place that fails (allesteder: kind name lat lon what), then OK or FEIL per check.
KYST_ALLE=ports,rorbu,naust,havn picks the kinds (the first three without it; havn: the coast's 3 300 harbours, the way out found from each, sailed from every
KYST_ALLE_SAIL-th, 10); KYST_ALLE_N=20 takes every n-th place only (a quick look); KYST_ALLE_ID=id,id those places; KYST_ALLE_H=hours starts the clock
so many hours later."""
import asyncio, json, os, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.environ['KYST_DIST'] = os.environ.get('KYST_DIST') or os.path.join(ROOT, 'dist-vec')
from _env import GAME, boot
from playwright.async_api import async_playwright

KINDS = [k for k in os.environ.get('KYST_ALLE', 'ports,rorbu,naust').split(',') if k]   # (the coast's 3 300 harbours take hours: only with KYST_ALLE=havn)
EVERY = int(os.environ.get('KYST_ALLE_N', '1'))
IDS = [s for s in os.environ.get('KYST_ALLE_ID', '').split(',') if s]
TYPE = os.environ.get('KYST_ALLE_TYPE', 'kyst21')
# the rorbuer and the naust take boats up to 15 m (SITE_MAXLEN, Jonas 13.11.2026 «Grense ved 15 m»): sailed from with the biggest of those,
# and the older coastal vessel must be turned away there
SMALL = os.environ.get('KYST_ALLE_SMALL', 'kyst15')
# the clock moved on so many hours from the start (a place that failed in the whole run, tried alone at the time it came up there)
HOURS = float(os.environ.get('KYST_ALLE_H', '0'))
PART = tuple(int(v) for v in os.environ['KYST_ALLE_PART'].split('/')) if os.environ.get('KYST_ALLE_PART') else None
# the tide held at chart datum the whole trip (Jonas 15.11.2026: «kjøre testen på kun laveste lavvann, fordi det sikrer at det faktisk
# fungerer under alle forhold»): tideH gives minus mean sea level above chart datum everywhere, so tideCD is 0, the charted depths are the
# water there is, and no tidal stream runs. Waiting for the flood to get out (tideBound) is then no way out but a finding.
# KYST_ALLE_TIDE=live keeps the tide as it runs (the run before 15.11.2026)
LOW = os.environ.get('KYST_ALLE_TIDE', 'cd') != 'live'
# and in (Jonas 15.11.2026: «Alle steder spillerens båt kan fortøye må være tilgjengelig via autonav både inn og ut av»): from a point
# 1-3 km out she sails back in and lies at the place again. KYST_ALLE_INN=0 only out
INN = os.environ.get('KYST_ALLE_INN', '1') != '0'
# KYST_ALLE_ROUTE=1: the routes only, out and in, not sailed (a quick look over the coast for where Autonav finds no way at all)
ROUTE = os.environ.get('KYST_ALLE_ROUTE') == '1'

SETUP = r"""([type, hh, low]) => { TAB.held = true; if (low){ tideH = (H, p) => -tideZC(p); window.ALS_LOW = true; } const b = S.boat; S.tut = 0; S.cash = Math.max(S.cash, 1e9);
  b.type = type; if (!S.owned.includes(type)) S.owned.push(type); applyVessel(); b.fuel = BOAT.fuelCap;
  // summer noon, light wind from the south-west: the weather is not what is tested
  S.t = Math.round((Date.UTC(2027, 5, 15, 11) - EPOCH) / 6e4) + Math.round(hh * 60); WX_FORCE = {w:3, d:225};
  window.ALS = {
    // the harbours a route may go to: the plants, shops and yards (the trade places), and Senja's
    dests:PORTS.filter(q => !q.havOnly),
    clear(){ for (const k in BERTHPOSE) delete BERTHPOSE[k]; },
    // the place by its id, its map loaded round it
    async place(kind, id){
      if (kind === 'rorbu'){ const R = RBID.get(id); await mapPreload([R.cand], [['sim', 3], ['chart', 3], ['vec', 1.5]]); rorbuSite(R); return R.site ? R : null; }
      const pt = portById(id); await mapPreload([pt.p], [['sim', 3], ['chart', 3], ['vec', 1.5]]); return pt; },
    // where she lies: the face, the fit, her hull on water and the water under it at the lowest tide
    lie(pid, kind){ const b = S.boat, V = VESSELS[b.type], f = quayFace(pid, kind), bp = berthPose(pid, b.type, kind), R = {fit:f ? quayFit(f, V.len, V.draft) : null, face:f ? [Math.round(f.hl * 2), f.depth == null ? null : +f.depth.toFixed(1)] : null};
      if (!bp){ R.pose = false; return R; } R.pose = true;
      const fx = Math.sin(bp.hd), fz = -Math.cos(bp.hd), sx = Math.cos(bp.hd), sz = Math.sin(bp.hd), X = bp.x * 1000, Z = bp.y * 1000;
      const pts = [[0, 0], [bp.Lb / 2 - 1, 0], [-bp.Lb / 2 + 1, 0], [0, bp.Bb / 2 - 0.3], [0, -bp.Bb / 2 + 0.3]].map(([l, s]) => ({x:(X + fx * l + sx * s) / 1000, y:(Z + fz * l + sz * s) / 1000}));
      R.land = pts.filter(p => isLand(p)).length; R.dmin = +Math.min(...pts.map(p => depthF(p))).toFixed(1); return R; },
    // Autonav from her berth to a harbour 2-40 km off (the nearest first, up to three tried), then sailed with the boat model
    async go(pid, noSail){ const b = S.boat, from = {...(typeof quayPos === 'function' && quayPos(b) || b.pos)}, R = {};
      const cands = ALS.dests.filter(q => q.id !== pid && dist(q.p, from) > 2 && dist(q.p, from) < 200).sort((a, c) => dist(a.p, from) - dist(c.p, from)).slice(0, 3);
      if (!cands.length){ R.why = 'no harbour 2-200 km off'; return R; }
      // or open water within 3 km (deeper than 15 m, 300 m from the coast): from there she goes on
      let open = null; for (let rr = 0.5; rr <= 3 && !open; rr += 0.25) for (let a = 0; a < 6.28; a += 0.26){ const c = {x:from.x + Math.cos(a) * rr, y:from.y + Math.sin(a) * rr}; try { if (!isLand(c) && depthF(c) > 15 && coastDist(c) > 0.3){ open = {p:c, id:null, name:'open water ' + rr + ' km'}; break; } } catch (e){} }
      if (open) cands.push(open);
      // now, and where the water is too shallow now, over the next tide (every 3 hours for 12): a place she leaves only near high water is
      // not one she is stuck at, but it is counted (tideBound)
      // (as a tap in the chart plotter asks it, ui/03b-route.js draftWay: from Father's naust with no harbour to leave by, and its fallbacks;
      // before 14.11.2026 the search alone, which found no way from the naust at Sørarnøy, Hidrasund, Tufjord and Gjesvær)
      const atN = b.status === 'port' && berthKind(b) === 'naust';
      let r = null, to = null; const T00 = S.t;
      for (let h = 0; h <= (window.ALS_LOW ? 0 : 12) && !to; h += 3){ S.t = T00 + h * 60;
        for (const q of cands){ await mapPreload([q.p], [['sim', 3], ['chart', 3]]); try { r = await draftWay(from, q.p, atN ? null : pid, q.id, atN, pid); } catch (e){ r = {why:[String(e && e.message)]}; } if (r && r.wps){ to = q; R.waitH = h; break; } } }
      if (!to){ S.t = T00; R.why = 'route: ' + String(r && r.why ? r.why[0] : 'none').slice(0, 90) + ' (to ' + cands.map(q => q.name).join(', ') + (window.ALS_LOW ? ', at chart datum)' : ', over 12 h)'); return R; }
      if (R.waitH) R.tideBound = R.waitH;
      R.to = to.name; R.nm = +r.nm.toFixed(1); if (noSail){ S.t = T00; return R; }
      S.plan = {wps:r.wps.map((q, i) => i === r.wps.length - 1 ? {x:to.p.x, y:to.p.y, port:to.id, fish:0} : {x:q.x, y:q.y, port:null, fish:0, leia:true}), idx:0, speed:BOAT.vcruise, returning:false};
      if (!to.id) S.plan.wps[S.plan.wps.length - 1].leia = true;   // (open water: she stops there)
      return ALS.sail(R, r, to, from); },
    // she sails S.plan with the boat model from where she is, as the game's loop does; to: {id, name, p, berth} where she must lie at the end
    async sail(R, r, to, from){ const b = S.boat;
      // no leg over land (the route panel's check)
      let a = from, bad = 0; for (const w of S.plan.wps){ if (!legClear(a, w)) bad++; a = w; } R.overLand = bad;
      const T0 = S.t, L0 = S.log[S.log.length - 1], C0 = SJV.nClash, H0 = DYN.hands || 0, HK0 = {...(DYN.handsK || {})}; if (depart() === false){ R.why = 'depart: ' + (S.msgs && S.msgs.length ? '' : '') + 'refused'; S.plan = null; return R; }
      // the game's loop (ui/08-actions.js): the model each frame, the minute step on the clock; she must lie in port at the end in time
      // Requesting Autonav 2 does not mean it steered the boat. A failed or
      // expired search can leave the old pilot at the helm.
      if (planOn()) R.styrTicks = 0;
      const limit = 60 + Math.ceil(r.nm / Math.max(3, BOAT.vcruise) * 60 * 1.6); let k = 0, best = 1e9, lastBest = S.t, stuck = null, lh = b.hits && b.hits.length ? b.hits[b.hits.length - 1] : null; const pl0 = S.plan;
      // (the game's own fraction of the minute, ui/08-actions.js acc and lastWall, as its loop keeps them: the views' clock, liveFrac, and the
      // look's (sjvClock) read it. With the loop held it stood at the end of the minute, and the other vessels were looked at where they
      // would be a minute later: the coastal vessel stopped for a ferry at Laukvik in the ferry's way a minute on, 14.11.2026, steg 126)
      acc = 0; lastWall = Date.now();
      while (S.t - T0 < limit){
        if (!simAreaReady()){ await mapNeed(b.pos, 4); await new Promise(r2 => setTimeout(r2, 20)); continue; }
        const waitingSince = S.plan && S.plan.b2w ? performance.now() : null;
        if (R.styrTicks != null && styrOn(S.plan) && dynLive()) R.styrTicks++;
        dynTick(0.25); acc += 0.25 * simRate() / 60; lastWall = Date.now(); while (acc >= 1){ step(); acc -= 1; }
        // what she struck, and where: every knock the model counts (b.hits), with her position then (the log says only «støt»)
        if (b.hits && b.hits.length && b.hits[b.hits.length - 1] !== lh){ const i0 = lh ? b.hits.indexOf(lh) + 1 : 0; for (const hh of b.hits.slice(i0)){ const l = natLL(b.pos); R.hits = (R.hits || []).concat([[hh.k, hh.kn, +l.lat.toFixed(5), +l.lon.toFixed(5), pl0 ? pl0.idx : -1]]).slice(-8); } lh = b.hits[b.hits.length - 1]; }
        // a collision with a vessel (sjvBlow, S.clashes): where, at what speed, in a harbour or not, and what Autonav's giving way and the warning stood at then
        if (SJV.nClash > C0 + (R.clash || []).length){ const c = S.clashes[S.clashes.length - 1], l = natLL(b.pos), O = SJV.own, W = SJV.warn, pl2 = S.plan; let left = 0; if (pl2) for (let j = pl2.idx; j < pl2.wps.length; j++) left += dist(j === pl2.idx ? b.pos : pl2.wps[j - 1], pl2.wps[j]);
          R.clash = (R.clash || []).concat([{name:c.name, kn:c.kn, ll:[+l.lat.toFixed(5), +l.lon.toFixed(5)], harb:inHarbour(b.pos), sit:c.sit, law:c.law, own:O ? [O.why, O.slow, O.t1 != null] : null, warn:W ? [W.sit, W.give, W.cpa, +W.tcpa.toFixed(2)] : null, left:+left.toFixed(2), oth:(() => { try { const n = npcStates(S.t / 60).find(q => String(q.id) === c.id); return n ? [n.type, n.cls, +(n.v || 0).toFixed(1), n.st || null, Math.round(dist(n.p, b.pos) * 1000)] : null; } catch (e){ return String(e).slice(0, 40); } })()}]); }
        // dynTick takes wall seconds. simRate already scales the game clock.
        // Only pace the pending Autonav 2 search in real time: 40 ms for a
        // 250 ms frame ran out its 30 game minutes at Narvik before it answered.
        if (S.plan && S.plan.b2w){
          const used = waitingSince == null ? 0 : performance.now() - waitingSince;
          await new Promise(resolve => setTimeout(resolve, Math.max(0, 250 - used)));
        }
        // Keep the separate sailReplan delay (Hestnes, steg 126).
        else if (S.plan && S.plan.replan) await new Promise(r2 => setTimeout(r2, 40));
        else if (++k % 400 === 0) await new Promise(r2 => setTimeout(r2, 0));
        if (!R.outPt && b.status === 'sailing' && dist(b.pos, from) >= 1.5){ R.outPt = {x:b.pos.x, y:b.pos.y}; }   // (where the way in starts: on her own way out, 1.5 km off)
        if (b.status === 'aground'){ stuck = 'aground'; break; }
        if (b.status === 'port' && !S.plan) break;
        if (!to.id && !S.plan && ['idle', 'fishing', 'sailing'].includes(b.status)) break;   // (at the open water point)
        // headway: what is left of the route (to the next point and on), not the straight line to the end (a route round an island goes away from it)
        const pl = S.plan; let d = 0; if (pl && pl.wps.length > pl.idx){ d = dist(b.pos, pl.wps[pl.idx]); for (let j = pl.idx + 1; j < pl.wps.length; j++) d += dist(pl.wps[j - 1], pl.wps[j]); }
        if (d < best - 0.03){ best = d; lastBest = S.t; } else if (S.t - lastBest > 40){ stuck = 'no headway for 40 min (' + b.status + ', at ' + JSON.stringify(natLL(b.pos)).slice(0, 60) + ', leg ' + (pl ? pl.idx + '/' + pl.wps.length : '-') + ')'; break; }
      }
      // The log drops old entries at the front. Its old length is not a stable offset.
      const lines = S.log.slice(S.log.lastIndexOf(L0) + 1).map(e => e.no || '');
      R.log = lines.filter(t => /Smell i |støt|grunn|traff|kollisjon|Kollisjon|støtte|Vann i båten|Motorrommet|slep|Slep|fast|venter|Venter|ly\b/i.test(t)).slice(0, 4);
      R.min = S.t - T0; R.end = b.status; if (to.berth && b.status === 'port' && b.berth !== to.berth) R.berthAt = b.berth; R.hands = (DYN.hands || 0) - H0; R.handsK = {}; for (const k in (DYN.handsK || {})) if (DYN.handsK[k] - (HK0[k] || 0)) R.handsK[k] = DYN.handsK[k] - (HK0[k] || 0);   /* (the hands took her along the line: stuck, or a sharp corner by a mark, 16b-dyn.js) */ R.at = b.port === to.id; R.left = +dist(b.pos, from).toFixed(2); R.km = +dist(b.pos, to.p).toFixed(2);
      if (!to.id) R.at = R.km < 0.3; if (to.berth && R.at && b.berth !== to.berth) R.at = false;
      R.dmg = typeof hullBad === 'function' && hullBad(b); if (R.dmg && !stuck){ const all = lines, why = all.filter(t => /støt|Støt|Smell|grunn|Grunn|Sammenstøt|skade|Skade|lekk/.test(t)); R.log = why.length ? why.slice(0, 6) : all.filter(t => !/^Kl\.|klokka|Posisjon/.test(t)).slice(-6); stuck = 'hull damaged on the way (' + (R.hits ? 'struck ' + JSON.stringify(R.hits) + ' ' : '') + R.log.join(' | ').slice(0, 300) + ')'; }
      if (typeof asleep === 'function' && asleep()) R.asleep = true;
      if (stuck) R.why = stuck + ' ' + R.left + ' km out'; else if (!R.at) R.why = 'not in ' + to.name + ' after ' + R.min + ' min (' + b.status + ', ' + R.km + ' km off)';
      S.plan = null; return R; },
    // the way in: from open water 1-3 km out (deeper than 15 m, 300 m from the coast, as the way out's open point) back to the place, as a
    // tap on it in the chart plotter asks it (ui/03b-route.js leiaTo: draftWay to the place's point, the naust's berth from naustTarget),
    // and sailed with the boat model till she lies there
    async back(kind, pid, at, outPt, only){ const b = S.boat, R = {}, pt = kind === 'rorbu' ? RBID.get(pid) : portById(pid);
      // (the point on her own way out 1.5 km off, where she sailed it; else open water 1-3 km off as the way out asks it, then any water
      // there deep enough for her, 150 m from the coast)
      let open = outPt || null; for (let rr = 1; rr <= 3 && !open; rr += 0.25) for (let a = 0; a < 6.28; a += 0.26){ const c = {x:at.x + Math.cos(a) * rr, y:at.y + Math.sin(a) * rr}; try { if (!isLand(c) && depthF(c) > 15 && coastDist(c) > 0.3){ open = c; break; } } catch (e){} }
      for (let rr = 1; rr <= 3 && !open; rr += 0.25) for (let a = 0; a < 6.28; a += 0.26){ const c = {x:at.x + Math.cos(a) * rr, y:at.y + Math.sin(a) * rr}; try { if (!isLand(c) && depthF(c) > BOAT.draft + 3 && coastDist(c) > 0.15){ open = c; break; } } catch (e){} }
      if (!open){ R.why = 'in: no water 1-3 km out'; return R; }
      S.plan = null; S.draft = []; b.status = 'idle'; b.port = null; b.berth = null; b.v = 0; b.dyn = null; b.anch = null; b.pos = {x:open.x, y:open.y}; b.fuel = BOAT.fuelCap; b.damage = 0; b.dmg = null; b.tow = null; b.hits = []; S.trail = [{x:open.x, y:open.y}]; DYN.line = null;
      await mapPreload([open, pt.p], [['sim', 3], ['chart', 3], ['vec', 1.5]]);
      const nt = kind === 'naust' ? naustTarget(berthPose(pid, b.type, 'naust') || pt.p, 0.5) : null;
      if (kind === 'naust' && !nt){ R.why = 'in: the naust is not a place to go for her (naustTarget)'; return R; }
      let r; try { r = await draftWay(open, pt.p, null, pid, false, null, nt); } catch (e){ r = {why:[String(e && e.message)]}; }
      if (!r || !r.wps){ R.why = 'in: route: ' + String(r && r.why ? r.why[0] : 'none').slice(0, 90); return R; }
      R.nm = +r.nm.toFixed(1); const last = nt ? {x:nt.x, y:nt.y, port:pid, berth:'naust', fish:0} : {x:pt.p.x, y:pt.p.y, port:pid, fish:0};
      S.plan = {wps:r.wps.map((q, i) => i === r.wps.length - 1 ? last : {x:q.x, y:q.y, port:null, fish:0, leia:true}), idx:0, speed:BOAT.vcruise, returning:false};
      const to = {id:pid, name:pt.name, p:nt ? {x:nt.x, y:nt.y} : pt.p, berth:kind === 'naust' ? 'naust' : null};
      if (only) return R; await ALS.sail(R, r, to, open); if (R.why) R.why = 'in: ' + R.why; return R; },
    // she is put at the place: in port, at its berth (main; the naust's for the naust)
    put(pid, kind){ const b = S.boat, pt = portById(pid); S.plan = null; S.draft = []; S.jobs = []; b.status = 'port'; b.port = pid; b.berth = kind; b.v = 0; b.land = null; b.landQ = null; b.anch = null; b.dyn = null; b.fuel = BOAT.fuelCap; b.damage = 0; b.dmg = null; b.tow = null; b.tripBad = false; b.engineUntil = null; b.prev = null; b.engH = 0; b.svcAt = 0; b.hits = [];   /* (one boat sails a thousand trips here: her engine hours are not what is tested) */
      S.energy = 100; S.sleep = null; S.drowsy = false; S.rest = null;   /* (nor the skipper's sleep: a thousand trips without rest put him to sleep at the helm, «Du sovnet av utmattelse», and the boat drifted: Ålesund 13.11.2026) */
      b.pos = {x:pt.p.x, y:pt.p.y}; S.trail = [{x:pt.p.x, y:pt.p.y, port:pid}]; ALS.clear(); DYN.line = null; }
  }; return true; }"""

ONE = r"""async ([kind, id, type, big, inn, only]) => { const R = {kind, id, type}; let pt;
  if (S.boat.type !== type){ S.boat.type = type; if (!S.owned.includes(type)) S.owned.push(type); applyVessel(); }
  try { pt = await ALS.place(kind, id); } catch (e){ R.why = 'map: ' + String(e && e.message).slice(0, 80); return R; }
  if (!pt){ R.skip = 'no shore found for it'; return R; }
  R.name = pt.name; const ll = natLL(pt.p); R.ll = [+ll.lat.toFixed(4), +ll.lon.toFixed(4)];
  const berth = kind === 'naust' ? 'naust' : 'main', pid = kind === 'naust' ? id : pt.id;
  // the big boat is turned away at a rorbu and the naust: not offered as a place to lie, and the naust's berth reads as the plant's
  // (a site behind a sill, SITE_SILL in 07-harbours.js, tools/rorbu/siteout.py: kyst15 is turned away there too, and the biggest boat
  // that gets out from it at any tide is the one sailed from it; none, and nothing is sailed)
  const bigs = big ? [big] : [];
  if (big && SITE_SILL[pid] != null && !siteFits(type, pid)){ R.sill = SITE_SILL[pid]; bigs.push(type);
    const fit = Object.keys(VESSELS).filter(t => siteFits(t, pid)).sort((a, c) => VESSELS[c].draft - VESSELS[a].draft || VESSELS[c].len - VESSELS[a].len)[0];
    R.type = type = fit || null; R.why0 = siteWhy(bigs[1], pid, kind === 'naust'); }
  for (const bt of bigs){ const b = S.boat, t0 = b.type; b.type = bt; applyVessel(); const bp = kind === 'rorbu' ? berthPose(pid, b.type, 'main') : null;
    const at = kind === 'naust' ? (berthPose(pid, 'kyst15', 'naust') || pt.p) : (bp || pt.p);
    R.bigOffered = R.bigOffered || (kind === 'rorbu' ? !!rorbuTarget(at, 0.3) || moorAll(at, 0.3).some(m => m.id === pid) : !!naustTarget(at, 0.3) || moorAll(at, 0.3).some(m => m.berth === 'naust'));
    if (kind === 'naust'){ b.berth = 'naust'; b.port = pid; const k = berthKind(b); if (k !== 'main' || !R.bigNaustKind) R.bigNaustKind = k; }
    b.type = t0; applyVessel(); }
  if (R.sill != null){ if (!type){ R.noBoat = true; return R; } S.boat.type = type; if (!S.owned.includes(type)) S.owned.push(type); applyVessel(); }
  R.h = +((S.t - Math.round((Date.UTC(2027, 5, 15, 11) - EPOCH) / 6e4)) / 60).toFixed(2); ALS.put(pid, berth); R.lie = ALS.lie(pid, berth);
  try { Object.assign(R, await ALS.go(pid, only)); } catch (e){ R.why = 'error: ' + String(e && e.message).slice(0, 100); }
  // and back in from 1-3 km out, put at the place afresh first
  if (inn && !R.noBoat){ ALS.put(pid, berth); const at = {...S.boat.pos}; try { const I = await ALS.back(kind, pid, at, R.outPt, only); R.inn = {why:I.why, styrTicks:I.styrTicks, overLand:I.overLand, nm:I.nm, min:I.min, end:I.end, hands:I.hands, hits:I.hits, clash:I.clash, log:I.log, berthAt:I.berthAt}; if (I.why && !R.why) R.why = I.why; } catch (e){ R.inn = {why:'in: error: ' + String(e && e.message).slice(0, 100)}; if (!R.why) R.why = R.inn.why; } }
  return R; }"""

# the coast's harbours (07e-havn.js): every harbour of the vec packs, by tile; [tx, ty, hi, x, y]
HAVNS = r"""async () => { VEC.forceMain = true; const out = [];
  for (const pk of MAPD.packs.filter(pk => pk.kind === 'vec')){ await mapLoad(pk); const t = vecTile(pk.tile[0], pk.tile[1]); if (t && t.npc) t.npc.forEach((h, hi) => out.push([pk.tile[0], pk.tile[1], hi, h.x, h.y])); if (VEC.tiles.size > 12) vecPrune([S.boat.pos]); }
  return out; }"""
# a free berth for her in that harbour (havnBerths: a face as long as she is and two metres, her draught and half a metre at the lowest
# tide), put there, and the way out (and on every SAIL-th harbour, sailed)
ONE_HAVN = r"""async ([x, y, type, sail]) => { const R = {kind:'havn', type}; const p = {x, y};
  if (S.boat.type !== type){ S.boat.type = type; applyVessel(); }
  try { await mapPreload([p], [['sim', 3], ['chart', 3], ['vec', 1.5]]); } catch (e){ R.why = 'map: ' + String(e && e.message).slice(0, 80); return R; }
  const H = havnsNear(p, 0.02)[0]; if (!H){ R.skip = 'harbour not found'; return R; }
  if (typeof havnMoor === 'function') havnMoor(H.h);
  const L = havnBerths(H, type, S.cur, 1); const ll = natLL(p); R.ll = [+ll.lat.toFixed(4), +ll.lon.toFixed(4)];
  if (!L.length){ R.skip = 'no berth for her'; R.none = true; return R; }
  const pl = havnPlaceOf(H, L[0], type); R.name = pl.name; R.id = pl.id;
  ALS.put(pl.id, 'main'); R.lie = ALS.lie(pl.id, 'main');
  try { Object.assign(R, await ALS.go(pl.id, !sail)); } catch (e){ R.why = 'error: ' + String(e && e.message).slice(0, 100); }
  S.boat.status = 'idle'; S.boat.port = null; if (typeof havnFree === 'function') try { havnFree(pl.id); } catch (e){}
  return R; }"""
SAIL = int(os.environ.get('KYST_ALLE_SAIL', '10'))

# Father's naust by a start plant: the start (chooseStart) there, the naust found
NAUST = r"""async (id) => { const pt = portById(id); await mapPreload([pt.p], [['sim', 3], ['chart', 3], ['vec', 1.5]]); S.home = id; S.naust = null;
  let n = null; for (let i = 0; i < 80 && !(n = naustSite()); i++) await new Promise(r => setTimeout(r, 100)); return !!n; }"""


def report_contacts(rows):
    # Arrival and a clear route do not imply an untouched hull. Count legs,
    # not impacts: the model keeps a limited history and rounds the speed.
    legs = 0
    for row in rows:
        for direction, leg in (('ut', row), ('inn', row.get('inn') or {})):
            hits, clashes = leg.get('hits') or [], leg.get('clash') or []
            if not hits and not clashes: continue
            legs += 1
            print('kontakt:', row['kind'], row.get('id'), row.get('name'), direction,
                  'starttime', row.get('h'), 'treff', [(h[0], h[1]) for h in hits],
                  'fartøykollisjoner', len(clashes), leg.get('log') or [])
    print('Etapper med registrert kontakt:', legs)


async def main():
    failed = False

    def ok(condition):
        nonlocal failed
        if not condition: failed = True
        return 'OK  ' if condition else 'FEIL'

    if not os.path.isdir(os.path.join(ROOT, 'tools', 'map', 'out', 'game')):
        print('FEIL the whole coast is not in the build (tools/map/release.py, tools/map/game.py, KYST_VEC=1 node build.mjs)'); return 2
    async with async_playwright() as p:
        br = await p.chromium.launch()
        pg = await (await br.new_context(viewport={'width': 1280, 'height': 800})).new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg, GAME + ('' if 'no3d' in GAME else ',no3d'))
        # a slower machine (KYST_ALLE_CPU=4: four times slower): the model's step reads the wall clock between frames (dynCatch), so a
        # slow tablet is not the same as a fast one
        if os.environ.get('KYST_ALLE_CPU'): await (await pg.context.new_cdp_session(pg)).send('Emulation.setCPUThrottlingRate', {'rate': float(os.environ['KYST_ALLE_CPU'])})
        await pg.evaluate(SETUP, [TYPE, HOURS, LOW])
        todo = []
        if 'ports' in KINDS: todo += [('port', i) for i in await pg.evaluate("() => PORTS.filter(q => !q.havOnly).map(q => q.id)")]
        if 'rorbu' in KINDS: todo += [('rorbu', i) for i in await pg.evaluate("() => RORBUER.map(R => R.id)")]   # (not the ones taken away, rorbuer.json «gone»)
        if 'naust' in KINDS: todo += [('naust', i) for i in await pg.evaluate("() => PORTS.filter(q => q.mottak && !q.sted).map(q => q.id)")]
        if 'havn' in KINDS: todo += [('havn', h) for h in await pg.evaluate(HAVNS)]
        # Check names before sampling. A typo must not silently turn a two-place test into a one-place test.
        unknown = sorted(set(KINDS) - {'ports', 'rorbu', 'naust', 'havn'})
        missing = sorted(set(IDS) - {pid for _, pid in todo if isinstance(pid, str)})
        if unknown or missing:
            print('FEIL allesteder: unknown kinds', unknown, 'unknown place ids', missing)
            await br.close()
            return 2
        if IDS: todo = [t for t in todo if t[1] in IDS]
        todo = todo[::EVERY]
        # KYST_ALLE_PART=k/n: every n-th place from the k-th (0-based), so the coast runs in n processes at once (each its own browser);
        # the results go to allesteder<_type>_<k>.json (separate results, no automatic join)
        if PART:
            if len(PART) != 2 or not 0 <= PART[0] < PART[1]:
                print('FEIL allesteder: invalid part', PART)
                await br.close()
                return 2
            todo = todo[PART[0]::PART[1]]
        if not todo:
            print('FEIL allesteder: no places selected', KINDS, IDS, PART)
            await br.close()
            return 2
        res = []; t0 = time.time()
        for i, (kind, pid) in enumerate(todo):
            if kind == 'naust':
                if not await pg.evaluate(NAUST, pid): res.append({'kind': 'naust', 'id': pid, 'skip': 'no naust found'}); continue
            if kind == 'havn': r = await pg.evaluate(ONE_HAVN, [pid[3], pid[4], TYPE, i % SAIL == 0])
            else: r = await pg.evaluate(ONE, [kind, pid, TYPE if kind == 'port' else SMALL, None if kind == 'port' else TYPE, INN, ROUTE])
            res.append(r)
            bad = r.get('why') or (r.get('lie', {}).get('land') if r.get('lie') else None)
            # (KYST_ALLE_VIS=1: the line for every place, not only those that fail: the minutes out and in, the knocks and the hands, to
            # compare two builds at one place, 07.12.2026)
            if bad or os.environ.get('KYST_ALLE_VIS') == '1': print('allesteder:' if bad else 'sted:', kind, r.get('name'), r.get('ll'), json.dumps({k: r.get(k) for k in ('why', 'to', 'nm', 'min', 'end', 'log', 'hits', 'clash', 'asleep', 'h', 'hands', 'inn')}, ensure_ascii=False), flush=True)
            if i % 25 == 0: print('   ', i, '/', len(todo), round(time.time() - t0), 's', flush=True)
        json.dump(res, open(os.path.join(ROOT, 'tests', 'out', 'allesteder%s%s.json' % ('_' + TYPE if TYPE != 'kyst21' else '', '_%d' % PART[0] if PART else '')), 'w'), ensure_ascii=False, indent=0)
        done = [r for r in res if not r.get('skip')]
        print('Utvalg:', len(res), 'utelatt:', len(res) - len(done),
              'uten egnet båt:', sum(bool(r.get('noBoat')) for r in done))
        if not ROUTE: report_contacts(done)
        by = lambda k: [r for r in done if r['kind'] == k]
        print('places:', len(done), {k: len(by(k)) for k in ('port', 'rorbu', 'naust', 'havn')}, '| harbours with no berth for her:', sum(1 for r in res if r.get('none')), '| skipped:', [(r['kind'], r['id'], r['skip']) for r in res if r.get('skip')][:8])
        if not any(not r.get('noBoat') for r in done):
            print('FEIL allesteder: no eligible places to try', KINDS, IDS, PART)
            await br.close()
            return 2
        noroute = [r for r in done if r.get('why', '').startswith(('route', 'no harbour'))]
        unsailed = [r for r in done if r.get('why') and r not in noroute]
        onland = [r for r in done if r.get('lie', {}).get('land')]
        bigin = [r for r in done if r['kind'] != 'port' and (r.get('bigOffered') or r.get('bigNaustKind', 'main') != 'main')]
        shallow = [r for r in done if r.get('lie', {}).get('pose') and r['lie'].get('dmin', 99) < (3.4 if r['kind'] == 'port' else 3.0)]
        print(ok(not noroute), 'Autonav finds a route from every place to a harbour 2-200 km off or open water (%d without)' % len(noroute), [(r['kind'], r.get('name'), r.get('why')) for r in noroute[:6]])
        # In search-only mode there is no voyage to certify. The return search can still fail.
        voyages = [leg for r in done for leg in (r, r.get('inn', {})) if leg.get('end') is not None]
        sailed = len(voyages)
        if sailed and 'autonav2' in os.environ.get('KYST_MERKE', '').split(','):
            active = sum(1 for v in voyages if (v.get('styrTicks') or 0) > 0)
            print(ok(active == sailed), 'Autonav 2 aktiv i båtmodellen på', active, 'av', sailed, 'etapper')
        if not ROUTE and not sailed and not noroute and not unsailed:
            print('FEIL allesteder: no simulated voyage')
            await br.close()
            return 2
        trip = ('she sails it from every place and lies in the harbour at the end, without running aground'
                if sailed else 'route checks only, no voyage completed')
        print(ok(not unsailed), trip + ' (%d did not)' % len(unsailed), [(r['kind'], r.get('name'), r.get('why')) for r in unsailed[:6]])
        print(ok(not onland), 'where she lies, her hull is on water (%d with a hull point on land)' % len(onland), [(r['kind'], r.get('name')) for r in onland[:6]])
        print(ok(not bigin), 'the older coastal vessel (21 m) is not offered a rorbu or the naust, and the naust reads as the plant for her (%d were)' % len(bigin), [(r['kind'], r.get('name')) for r in bigin[:6]])
        print(ok(not shallow), 'her draught under her at the lowest tide where she lies (kyst21 3.4 m at the harbours, kyst15 3.0 m at the rorbuer and the naust; %d with less)' % len(shallow), [(r['kind'], r.get('name'), r['lie']['dmin']) for r in shallow[:6]])
        # ALS.sail checks both directions. Do not count unsailed legs as checked.
        if voyages:
            print(ok(all(v.get('overLand') == 0 for v in voyages)), 'no leg of a route over land', sailed, 'routes checked')
        hd = [r for r in done if r.get('hands')]
        kinds = {}
        for r in hd:
            for k, n in (r.get('handsK') or {}).items(): kinds[k] = kinds.get(k, 0) + n
        print('places where the hands took her along the line (the last way out, Jonas 14.11.2026; %d places, %d times, by kind %s):' % (len(hd), sum(r['hands'] for r in hd), json.dumps(kinds)), [(r['kind'], r.get('name'), r.get('handsK')) for r in hd[:30]])
        # (the hands are the last way out, «i enkelte situasjoner»: stuck or held is a place the model does not solve; a sharp corner by a
        # mark is the hands' own job. Red when the stuck and held ones are more than one place in a hundred)
        sh = [r for r in hd if (r.get('handsK') or {}).get('stuck') or (r.get('handsK') or {}).get('held')]
        print(ok(len(sh) <= max(1, len(done) // 100)), 'the hands took her on where she was stuck or held at no more than one place in a hundred (%d of %d)' % (len(sh), len(done)), [(r['kind'], r.get('name')) for r in sh[:12]])
        sl = [r for r in done if r.get('sill') is not None]
        print('places behind a sill (SITE_SILL, tools/rorbu/siteout.py): kyst15 turned away, sailed with the biggest boat that gets out (%d):' % len(sl), [(r['kind'], r.get('name'), r['sill'], r.get('type'), r.get('why0', [''])[0][:60] if r.get('why0') else None) for r in sl[:12]])
        print(ok(all(r.get('why0') for r in sl)), 'the game says why at each of them (siteWhy)')
        tb = [r for r in done if r.get('tideBound')]
        print('places she leaves only nearer high water (not stuck; %d):' % len(tb), [(r['kind'], r.get('name'), r['tideBound']) for r in tb[:12]])
        # the rorbuer taken away (07d-rorbu.js RORBU_GONE): no boat is offered them, and the game says why
        gone = await pg.evaluate("() => [...RBID.values()].filter(R => R.gone).map(R => [R.id, R.name, Object.keys(VESSELS).some(t => siteFits(t, R.id)), (siteWhy('kyst15', R.id) || [''])[0]])")
        print(ok(all(not g[2] and g[3] for g in gone)), 'the rorbuer taken away (%d) are offered no boat, and the game says why' % len(gone), [(g[0], g[1]) for g in gone])
        print('errors:', errs[:4]); await br.close()
        return int(failed or bool(errs))
raise SystemExit(asyncio.run(main()))
