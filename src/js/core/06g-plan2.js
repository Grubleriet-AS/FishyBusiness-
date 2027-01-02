// ===== Driftsplan 2: the day is the plan (26.10.2026, docs/planer/driftsplan-2/02-design.md). Part 1: the model, the day and the check.
// A plan (S.ops v4, a vessel's own field) is the player's answers: home, rig, the places in the order they are worked (fields with units
// and soak, jig places), the weather limits, the departure hour, the rhythm and the landing rule. The DAY is reckoned from the answers and
// the gear in the sea by ONE function, planDay: the steps with their hours (out, set, jig, haul, land, home, baiting, rest, watches). The
// page shows that day, and the engine (part 2) follows it; there is no other sketch. Nothing here searches or waits: the legs are kept in
// o.legs when the plan is made (part 2), and a leg not known is reckoned straight with a fifth on.
// The plan in the game since 27.10.2026 (part 7): plan2Ops switches older plans off with a word (Jonas 26.10.2026, choice 5 C); the old
// plan's code was taken out in part 8 (Ø12 C, 08.11.2026) and its last names in Ø12 D (12.11.2026).
const DRV2 = 4;
// a plan the engine runs: Driftsplan 2's v4, or Driftsplan 3's v5 (06k-plan3.js), which is a v4 with its ring on it
const p2IsPlan = o => !!o && (o.v === DRV2 || o.v === DRV3);
const DRP2 = {
  dayMax:14, minDay:2, tired:72, worn:85, wornF:2.5, rested:25, late:8, fatH:5, enH:100 / 24, enMin:15,     // the day's length: 14 h, the crew at 72 with 5 an hour, you at 15 % with 4.2 an hour
  dayFrom:6, watch:12, watchN:4, watchMin:3,                                                       // the skipper's day watch 06–18, the mate's night (Jonas 26.10.2026); watchN: round the clock needs four aboard to begin with, you counted (plan2WatchWhy; the handbook's plan.dogn.folk); watchMin: and goes on with three aboard while the fourth is only ashore (p2Hands4)
  work:{sett:{line:5 / 60, garn:1 / 60, teine:1 / 60}, trekk:{line:10 / 60, garn:4.3 / 60, teine:1 / 60}},   // hours a unit, the engine's own pace (measured 26.10.2026; the line 20 → 10 min a tub 19.12.2026, issue #870: GEAR.line.haul was halved, and the plan set off twice the hours the haul takes; tests/unit/linebalanse.test.mjs holds the two together)
  landH:1, stockH:10 / 60, legF:1.25, full:0.8, freshLand:65, jigMin:0.5, placesMax:12, fcH:5, cutH:3,                     // the forecast she goes out on: the next 5 hours; a haul due within 3 hours is still done when the day is cut
  bedKm:60, bedKmPoor:200,                                                                           // how far she goes for a bed for you when the quay she lies at has none (plan2Bed): some 4–5 hours; bedKmPoor: to your own naust when you have no money and no rorbu takes the boat, if the tank takes her
  rest:{quay:8, night:12},                                                             // the crew's fatigue an hour of rest without bunks (04-crew.js crewTick); with bunks or a rorbu RORBU.rate (p2RestRate)
  egn:{selfH:1 / 3, coop:[0, 1, 2, 2.5, 3, 3.5, 4], shedH:3, shedPer:1 / 3,
    // Try the same order as plan2Egn on a copy. With two batches the preferred stock only needs to cover
    // the first, the second or both. Recheck at the plant, since the stock and the tubs may have changed.
    missing(pg, hyse, bank){
      const pref = BAITS[pg.baitPref] ? pg.baitPref : 'makrell', stock = baitOf(pg);
      const a = hyse * LINE_KINDS.hyse.baitKg, b = bank * LINE_KINDS.bank.baitKg;
      for (const target of [0, Math.min(a, b), Math.max(a, b), a + b]){
        const extra = Math.max(0, target - (stock[pref] || 0)), bait = {...stock, [pref]:(stock[pref] || 0) + extra};
        const enough = [a, b].every(kg => {
          if (!kg) return true;
          const key = baitPick({bait, baitPref:pref}, kg);
          if (!key) return false;
          bait[key] -= kg; return true;
        });
        if (enough) return extra;
      }
      return a + b;
    }},
  soak:{line:[4, 6, 20, 30], garn:[8, 12, 36, 60], teine:[18, 24, 60, 96]}, soakDef:{line:8, garn:24, teine:48},   // (the nets a day: 16 hours, tried with ST1 30.11.2026, sent a day plan out twice a day, in the
  // morning to set and at night to haul (driftsplan2kyst, Bodø and Hammerfest); at 24 hours she hauls and sets on one trip, and the nets
  // hold 99 % of their most then)
  // the ocean vessel (H2c of docs/planer/havsteget-h2-autoline.md, 05.11.2026): the autoline's soak (3-8 h in the plan, a warning outside
  // 3 and 12), the hold she turns for the plant at, the trip's longest by default (6-7 weeks, HI report 2024-11), the day's horizon at sea,
  // and the weather she works the gear in (the presets; over BOAT's own lying-to limits, 05-vessels.js windLim/seaLim, she lies to)
  hav:{soak:[3, 3, 8, 12], soakDef:6, full:0.95, days:42, look:24, endD:1, spare:1.15, slow:1.6, wxD:1, worn:0.5,   // (spare: the fuel for the ending, with a part more for the sea; slow: the hauling against the books' hours, in cold and sea (measured 27 hours for 16, off Ålesund in March); wxD: a day of weather held in hand; worn: the autoline's condition she goes in at when the hooks are used up)
    wx:{safe:{wind:15, hs:4}, normal:{wind:18, hs:5}, tough:{wind:21, hs:6}}}};
// an hour said from another: «i kveld kl. 21:00», «i natt kl. 01:45», «i morgen kl. 05:51», «om 3 døgn, kl. 07:00» (by the date, not by 24 hours)
function p2When(H, H0){
  const c = driftClock(driftHod(H)), h = driftHod(H), dd = Math.round((H - h - (H0 - driftHod(H0))) / 24);
  if (dd <= 0) return h >= 17 ? ['i kveld kl. ' + c, 'tonight at ' + c] : ['i dag kl. ' + c, 'today at ' + c];
  if (dd === 1) return h < 5 ? ['i natt kl. ' + c, 'in the night at ' + c] : ['i morgen kl. ' + c, 'tomorrow at ' + c];
  return ['om ' + dd + ' døgn, kl. ' + c, 'in ' + dd + ' days, at ' + c];
}
const p2RestRate = where => where === 'anker' ? RORBU.rate * 60 * 0.85 : where === 'bunks' ? RORBU.rate * 60 : DRP2.rest.quay;   // (RORBU is defined later in the build, so it is read when used)
// your own rest where the plan lies (U11, Jonas 05.11.2026: a day may run late «så lenge mannskapet og brukeren får den søvnen de trenger»):
// energy an hour for you at port pid (the engine takes you in by itself, plan2MeRest), or in the bunk at anchor; 0 where there is no
// rest for you (a quay without bunks, an open boat at anchor). A rorbu's night is to be had without the money too, on credit (rorbuTab,
// 15-energy.js)
function p2MeRate(pid, anchor){
  const V = VESSELS[S.boat.type] || {}, bk = (V.berths || 0) > 0;
  if (anchor) return bk ? ENERGY.quay * 60 * 0.85 : 0;
  if (!pid) return 0;
  if (isRorbu(pid)) return RORBU.rate * 60;
  if (pid === (S.home || HOME0)) return ENERGY.quay * 60 * (1 + (naustHas('tak') ? 0.25 : 0) + (naustHas('ovn') ? 0.25 : 0));
  return bk ? ENERGY.quay * 60 : 0;
}
// the hours you must rest after a day that leaves you at energy e, at rate (an hour), to have a full day's energy again (DRP2.dayMax
// hours with DRP2.enMin left); 0 when there is no rest to be had (the departure waits and says so, plan2Go)
const p2MeNeed = () => Math.min(100, DRP2.enMin + DRP2.enH * DRP2.dayMax);
function p2MeRestH(e, rate){ const need = p2MeNeed(), e0 = Math.max(0, e); return e0 >= need - 0.5 || !(rate > 0) ? 0 : (need - e0) / rate; }
const PLAN2_KIND = {line:'line', garn:'garn', teiner:'teine'};
const p2Kind = o => PLAN2_KIND[o.rig] || null;
// the units the boat owns of a kind (aboard, in the sea, ashore for baiting), for the line per kind (hyse or bank), and what is left for one
// field when the other fields of the same kind have theirs (the page and the chart clamp to it: a plan never asks for more than she owns)
function p2Units(kind, lk){
  if (kind === 'teine' && typeof snoVessel === 'function' && snoVessel()) return Math.floor(ownedUnits('teine') / SNOC.lenke);   // (H3c: the snow crab vessel's fields count strings of 200)
  if (kind !== 'line' || !lk) return ownedUnits(kind);
  const pg = S.pgear || newPGear(), sea = mySets().filter(x => x.kind === 'line' && (x.lk || 'hyse') === lk).reduce((a, x) => a + x.n, 0);
  const shore = (pg.shore || []).reduce((a, j) => a + ((j.kind === 'egn' || j.kind === 'egnself' || j.kind === 'stripself') && (j.lk || 'hyse') === lk ? j.n : 0), 0);
  return (pg.lines[lk] ? pg.lines[lk].n : 0) + sea + shore;
}
function p2Left(o, q){ const kind = p2Kind(o); if (!kind || !q || q.k !== 'felt') return 0; const own = p2Units(kind, kind === 'line' ? q.lk || 'hyse' : null); return own - o.places.filter(f => f !== q && f.k === 'felt' && (kind !== 'line' || (f.lk || 'hyse') === (q.lk || 'hyse'))).reduce((a, f) => a + f.n, 0); }
// the line's kind a new field gets: the one with the most tubs not yet on a field
function p2LineKind(o){ if (p2Auto(o)) return 'auto'; const k =['hyse', 'bank'].map(lk => [lk, p2Units('line', lk) - o.places.filter(f => f.k === 'felt' && (f.lk || 'hyse') === lk).reduce((a, f) => a + f.n, 0)]).sort((a, b) => b[1] - a[1]); return k[0][1] > 0 ? k[0][0] : (p2Units('line', 'hyse') >= p2Units('line', 'bank') ? 'hyse' : 'bank'); }
// the jig's gear, chosen under Beholdning (10b-gearcare.js jigKind): the plan fishes with it, and says so
const p2JigGear = () => (typeof jigKind === 'function' ? jigKind() : 'mark') === 'kveite' ? ['kveitepilk', 'halibut pilk'] : ['markkroker', 'mark hooks'];
const p2Jig = o => (!p2Kind(o) || !!o.jig) && (typeof vesselJigs !== 'function' || !S.boat || vesselJigs()) &&
  // (Driftsplan 3, a plan with gear and the jig besides: only while the boat has a jig aboard; one lost in the sea or sold after the plan was
  // made would send her to the jig places for nothing, and early to the gear, the independent check 09.12.2026)
  !(o.v === DRV3 && p2Kind(o) && typeof plan3JigAddOk === 'function' && !plan3JigAddOk(o));   // (an ocean vessel does not jig)
// the ocean vessel in the plan (H2c): the autoline (the line on magazines, 10-gear.js autoL) and the teams that come with her (04-crew.js
// lagOf), the soak the page steps in and warns at, and the hours of a lenke's set and haul at the machine's pace (LINE_KINDS.auto)
const p2Auto = o => p2Kind(o) === 'line' && typeof autoL === 'function' && !!(BOAT && BOAT.autoHooks) && !!autoL();
const p2Lag = () => typeof lagOf === 'function' && !!lagOf();
// the large ocean vessels go round the clock only (Jonas 07.11.2026: «På de store havbåtene skal forresten mannskapet kun gå døgndrift. Det
// skal ikke være et alternativ med dagdrift.»): by the vessel's class, not by her teams, so no ocean vessel can get day trips on the plan
const p2Hav = () => typeof BOAT !== 'undefined' && !!BOAT && BOAT.cls === 'hav';
const p2Soak = o => p2Sno(o) ? DRP2.sno.soak : p2Auto(o) ? DRP2.hav.soak : DRP2.soak[p2Kind(o)];   // (the snow crab's in days, H3c, 06i-plan2-sno.js)
const p2SoakDef = o => p2Sno(o) ? DRP2.sno.soakDef : p2Auto(o) ? DRP2.hav.soakDef : DRP2.soakDef[p2Kind(o)];
// the plants the plan can land at: a fish plant, and for an ocean vessel one whose quay and plant take her (06b-coastports.js portGoWhy)
const p2PlantOk = pt => !!pt && !!(pt.mottak || (pt.havOnly && BOAT.cls === 'hav')) && !((BOAT.cls === 'hav' || SJO.on) && portGoWhy(pt, S.boat.type));
const p2Plants = () => PORTS.filter(p2PlantOk);
const p2AutoH = () => { const A = LINE_KINDS.auto; return {set:A.hooks * A.setH, haul:A.hooks * A.haulH, bait:A.baitKg}; };
let P2_SID = 0;
const plan2Sid = () => 'p' + Date.now().toString(36).slice(-4) + (P2_SID++).toString(36);
function plan2New(over){
  const b = S.boat, here = b.status === 'port' ? b.port : null, hav = p2Lag() || p2Hav(), sno = typeof snoVessel === 'function' && snoVessel();   // (H3c: frozen trips of about 20 days)
  // (an ocean vessel with her teams works round the clock in their watches, does not jig, works the gear to the ocean presets, and a
  // trip lasts until the hold, the bait, the fuel or the provisions are spent, or DRP2.hav.days at the most when the player chooses it)
  return Object.assign({v:DRV2, on:false, home:here, anchor:false, rig:RIGS[b.rig] ? b.rig : 'juksa', jig:!hav, places:[],
    wx:hav ? Object.assign({}, DRP2.hav.wx.normal) : {wind:13, hs:2.5}, dep:5, rhythm:hav ? 'watch' : 'day', days:3, land:{mode:'near', port:null, when:sno ? 'days' : 'full', days:sno ? DRP2.sno.days : hav ? DRP2.hav.days : 2},
    legs:{}, M:null, homeA:null, restA:null, made:null, err:null, t0:null, run:null, held:null, stop:null, hold:0,
    stats:{days:[], sum:{trips:0, kg:0, kr:0, lott:0, cost:0, conf:0, sp:{}, port:{}}}}, over || {});
}
// Attribute each expense immediately, including days starting from zero.
// plan2CostDay also settles the old company counter on days opened above
// zero. Advance that baseline on all running plans, preserving the opening
// zero (no deferred costs). A save from before the change may still have
// a pending balance when its first posting arrives.
function planBookCost(vid, before){
  for (const vessel of S.fleet || []){
    const o = vget(vessel,'ops'), r = o?.run;
    if (!o?.on || !r?.day || r.closed === r.t0 || !o.stats?.sum) continue;
    const pending = r.cost0 > 0 ? Math.max(0, before - r.cost0) : 0;
    if (r.cost0 > 0) r.cost0 = S.stats.costs;
    const cost = pending + (vessel.id === vid ? S.stats.costs - before : 0);
    if (!cost) continue;
    const d = plan2StatDay(o, gDate(r.t0).toISOString().slice(0,10));
    d.cost = (d.cost || 0) + cost;
    const M = o.stats.sum;
    M.cost = Number.isFinite(M.cost) ? M.cost + cost : o.stats.days.reduce((a,x) => a + (x.cost || 0),0);
  }
}
// the plan the engine runs: a v4, and an older plan is switched off with a word
function plan2Ops(){
  const o = S.ops; if (!o) return null;
  // (Driftsplan 3, 16.11.2026: a v5 plan is a v4 plan with its ring; with DRIFT3 on an older v4 plan is switched off, after it has fetched
  // its gear and landed when it runs, 06k-plan3.js plan3Retire)
  if (o.v === DRV2 && DRIFT3) return plan3Retire(o);
  if (o.v === DRV2 || o.v === DRV3){ if (o.rig === 'line' && o.places.some(q => q.k === 'felt' && !q.lk)){ for (const q of o.places) if (q.k === 'felt' && !q.lk){ q.lk = p2LineKind(o); q.n = Math.max(1, Math.min(q.n, p2Left(o, q))); } }   // (fields from before 27.10.2026: the line's kind and the tubs the boat owns)
    // (Driftsplan 3 on the coast, 17.11.2026: the wind is no limit, only the sea; a plan made before keeps its sea limit, plan3Wx)
    if (o.v === DRV3 && BOAT.cls !== 'hav' && o.wx && o.wx.wind < P3_NOWIND) o.wx.wind = P3_NOWIND;
    // (an ocean vessel, H2c: her teams' watches round the clock, no jig, and the fields of her autoline in lenker)
    if (p2Lag() || p2Hav()){ if (o.rhythm !== 'watch') o.rhythm = 'watch';   // (an ocean vessel round the clock only, Jonas 07.11.2026)
      if (o.jig && !p2Jig(o)) o.jig = false; if (o.land && o.land.when === 'trip') o.land.when = 'full';
      if (p2Auto(o)) for (const q of o.places) if (q.k === 'felt' && q.lk !== 'auto'){ q.lk = 'auto'; q.n = Math.max(1, Math.min(q.n, p2Left(o, q))); q.soak = clamp(q.soak, DRP2.hav.soak[0], DRP2.hav.soak[3]); }
      if (p2Sno(o) && o.land && o.land.when !== 'days'){ o.land.when = 'days'; o.land.days = DRP2.sno.days; }   // (H3c: a frozen trip lasts some 20 days at most)
      if (p2Sno(o)) for (const q of o.places) if (q.k === 'felt' && (q.soak < DRP2.sno.soak[0] || q.soak > DRP2.sno.soak[3])){ q.soak = clamp(Math.round(q.soak / 24) * 24, DRP2.sno.soak[0], DRP2.sno.soak[3]); q.n = Math.max(1, Math.min(q.n, p2Left(o, q))); } }   // (H3c: a field from before is strings of 200 and days)
    return o; }
  S.ops = null;
  msg(gL('Driftsplan', 'Operations plan'), 'Driftsplanen er laget på nytt. Den gamle planen for «' + S.boatName + '» er slått av. Lag en ny under Driftsplan. Redskapet i sjøen står der det står.', 'The operations plan has been made anew. The old plan for «' + S.boatName + '» is switched off. Make a new one under Operations plan. The gear in the sea stays where it is.');
  return null;
}
// ---- the places: a point, a port, or a key ('H' home, 'Q' the home quay, 'M' the plant, 'A' the rest anchorage)
function plan2P(o, k){
  if (k === 'H') return o.homeA || (portById(o.home) || {}).p || null;
  if (k === 'Q') return (portById(o.home) || {}).p || null;
  if (k === 'M') return (portById(o.M) || {}).p || null;
  if (k === 'A') return o.restA || null;
  const q = o.places.find(x => x.id === k); return q ? {x:q.x, y:q.y} : null;
}
const plan2Port = (o, k) => k === 'H' ? (o.homeA ? null : o.home) : k === 'Q' ? o.home : k === 'M' ? o.M : null;
// the hours of a leg: the kept leg (o.legs, 06d-plan-felles.js drLK) at cruising speed, else straight with a fifth on
function plan2LegH(o, a, ap, b, bp, v){
  if (!a || !b) return 0; v = Math.max(1, v || BOAT.vcruise || 7);
  if (drCK(a, ap) === drCK(b, bp) || dist(a, b) < 0.005) return 0;
  const L = o.legs && o.legs[drLK(a, ap, b, bp)];
  if (L && !L.none && L.d != null) return L.d / gridScale({x:(a.x + b.x) / 2, y:(a.y + b.y) / 2}) / (v * NM);   // (the way's grid km as true ones, H1b)
  return kmTrue(a, b) * DRP2.legF / (v * NM);
}
// ---- the state the day is reckoned from: where she lies, the hold, the gear in the sea and aboard, the crew, you. Tests pass their own
function plan2State(o){
  const b = S.boat, pg = S.pgear || newPGear(), hold = holdLoad();   // (as it fills the room: product weight for frozen fish, H2b)
  const at = b.status === 'port' || b.status === 'unmooring' ? {p:{x:portById(b.port).p.x, y:portById(b.port).p.y}, port:b.port}
    : o.homeA && dist(b.pos, o.homeA) < 0.4 ? {p:o.homeA, port:null} : o.restA && dist(b.pos, o.restA) < 0.4 ? {p:o.restA, port:null} : {p:{x:b.pos.x, y:b.pos.y}, port:null};
  const V = VESSELS[b.type] || {};
  return {H:S.t / 60, at, hold, cap:capHold(), fresh:S.hold.length ? Math.min(...S.hold.map(x => x.fresh)) : 100,
    sets:mySets().map(s => ({id:s.id, lep:isLepSet(s), found:!!s.found, fid:s.fid || null, kind:s.kind, lk:s.lk, ty:s.ty, hooks:s.hooks, n:s.n, tSet:s.tSet, x:setMid(s).x, y:setMid(s).y, a:{x:s.a.x, y:s.a.y}, b:{x:s.b.x, y:s.b.y}})),
    aboard:{line:{n:(pg.lines.hyse.n || 0) + (pg.lines.bank.n || 0), baited:(pg.lines.hyse.baited || 0) + (pg.lines.bank.baited || 0), kinds:{hyse:{n:pg.lines.hyse.n || 0, baited:pg.lines.hyse.baited || 0, bare:egnDeckBare(pg.lines.hyse)}, bank:{n:pg.lines.bank.n || 0, baited:pg.lines.bank.baited || 0, bare:egnDeckBare(pg.lines.bank)}}}, garn:pg.nets.reduce((a, l) => a + l.n, 0), teine:potsAboard(pg), bait:Object.values(baitOf(pg)).reduce((a, v) => a + v, 0)},
    crew:crewAboard(null, true).map(c => ({name:c.name, fat:c.fatigue || 0, sk:!!c.sk, mate:!!c.mate, rate:6 * (1.4 - 0.16 * ((c.attr && c.attr.uth) || 2.5)) * ((BOAT.fx && BOAT.fx.fat) || 1) * (V.fac && V.fac.house === 'open' ? 1.1 : 1)})),   // fatigue an hour of fishing (04-crew.js crewTick)
    me:{aboard:meAboard(), energy:S.energy == null ? 100 : S.energy, homeRate:p2MeRate(o.home, !!o.homeA), anchRate:p2MeRate(null, true)}, bunks:V.berths || 0, house:!!V.watch, crewMax:V.crewMax || 0, signed:S.crew.length, v:BOAT.vcruise || 7,
    homeRest:plan2RestOk(o.home), homeShed:!!(portById(o.home) || {}).mottak, dayIndex:o.t0 == null ? 0 : Math.floor((S.t - o.t0) / 1440),
    // (the gear the weather has taken: still adrift, with the hours a radar can find it, or lost and not reported, or reported: gone from S.sets)
    lost:(S.gearLog || []).filter(e => e.lost && !e.tHaul && e.vid === S.cur).map(e => { const s = (S.sets || []).find(x => x.id === e.id); return {x:e.x, y:e.y, kind:e.kind, n:e.n, t:e.lost, left:s && s.drift ? Math.max(0, GDRIFT.life - (S.t - s.drift.t0) / 60) : null, told:!s}; }), radar:fleetRadar(),
    // the ocean vessel (H2c): her teams (a number, not S.crew), the autoline on the magazines and the bait in the freezer, and at sea what
    // the trip has left (04-crew.js tripLeft: days of fuel after the way to a plant, of provisions, of room) and its days so far
    lag:p2Lag() ? lagN() : 0, auto:p2Auto(o) ? {n:autoL(pg).n, bait:baitKg(pg), hooks:pg.hooks || 0, cond:Math.min(1, ...mySets().filter(x => x.kind === 'line' && isAuto(x.lk) && x.cond != null).map(x => x.cond), ...(autoL(pg).n > 0 ? [autoL(pg).cond] : []))} : null,
    left:BOAT.cls === 'hav' && b.status !== 'port' && typeof tripLeft === 'function' ? tripLeft(b) : null, tripD:(b.trip && b.trip.seaM || 0) / 1440};   // (read only: tripOf makes a trip where none is, and the page reckons this too)
}
// the state with the snow crab trip's own (H3c, 06i-plan2-sno.js p2SnoState): the pots, the bait, the tanks, the quota and the season
function plan2StateOf(o){ const st = plan2State(o); if (p2Sno(o)) st.sno = p2SnoState(o, st); return st; }
function plan2RestOk(pid){ const p = portById(pid); if (!p) return false; return isRorbu(pid) || pid === (S.home || HOME0) || (VESSELS[S.boat.type].berths || 0) > 0; }
// the units ready to set, of the plan's kind
function plan2Ready(kind, st, lk){ return kind === 'line' ? (lk && st.aboard.line.kinds && st.aboard.line.kinds[lk] ? st.aboard.line.kinds[lk].baited : st.aboard.line.baited) : kind === 'garn' ? st.aboard.garn : kind === 'teine' ? Math.min(st.aboard.teine, Math.floor(st.aboard.bait / GPRICE.potBait + 1e-9)) : 0; }
// the game hour Skippertak lasts to (15-energy.js), 0 when it is not on: the hours before it the crew and you are rested and work on
const p2SkipH = () => skipOn() ? S.skip.until / 60 : 0;
// the next departure: today's hour if it has not passed by more than DRP2.late, else tomorrow's; never before `from`
function plan2NextDep(o, H, from){
  // Skippertak (Jonas 06.11.2026, «Døgnet rundt»): while it lasts the next trip goes as soon as the day is done, not at the hour
  { const t = Math.max(H, from == null ? H : from); if (p2SkipH() > t) return t; }
  const ds = H - driftHod(H); let dep = ds + o.dep;
  if (H > dep + DRP2.late) dep += 24;
  // not before `from` (the rest, the baiting): late the same day when it is within DRP2.late of the hour, else the next day's hour
  if (from != null && dep < from){ if (from <= dep + DRP2.late) dep = from; else { while (dep < from) dep += 24; } }
  return dep;
}
// the watch at an hour: 'A' the skipper's (06–18), 'B' the mate's (18–06), and when it changes
function plan2Watch(H){ const h = driftHod(H), a = h >= DRP2.dayFrom && h < DRP2.dayFrom + DRP2.watch; const next = a ? H - h + DRP2.dayFrom + DRP2.watch : (h < DRP2.dayFrom ? H - h + DRP2.dayFrom : H - h + 24 + DRP2.dayFrom); return {w:a ? 'A' : 'B', until:next}; }
function plan2Roles(st){
  const sk = st.me.aboard ? null : st.crew.find(c => c.sk) || null, mate = st.crew.find(c => c.mate && c !== sk) || st.crew.find(c => c !== sk) || null;
  const deck = st.crew.filter(c => c !== sk && c !== mate), A = (st.me.aboard ? ['deg'] : sk ? [sk.name] : []).concat(deck.filter((c, i) => i % 2 === 0).map(c => c.name)), B = (mate ? [mate.name] : []).concat(deck.filter((c, i) => i % 2 === 1).map(c => c.name));
  return {A, B};
}

// ---- the ocean vessel's day (H2c of docs/planer/havsteget-h2-autoline.md, 05.11.2026): the autoline in a loop on the fields, round the
// clock in the teams' watches. Each field's lenker are set, stand their soak, are hauled through the hauling port and set again at once
// (the machine baits them as they go out, with bait from the freezer), over the hours ahead (DRP2.hav.look). The trip ends when the hold,
// the bait, the fuel or the provisions are spent, after the days the player chose, or when the gear is fetched (p2AutoEnd): then the last
// hauls are final, nothing is set, and she goes to the plant. A day that ends at sea is laid again from where she lies (06h-plan2-engine.js
// plan2Boundary); at the plant with fish aboard, the day is the landing and the bait for the next trip, and the next day goes out from there.
// Steps as planDay's, and lagvakt {} (the teams' watches, said once) and lever {port, h} with the landing's hours (pallets, 07-harbours.js PALL).
// What ending an ocean trip takes (D4-1b no. 7, 31.12.2026): the hours to haul what the ending hauls (gear: true for all of it, else the
// strings that are named) and to sail between them and in to the plan's own plant, o.M. Before, the way in was the straight one to the
// nearest plant, and the gear standing out was not reckoned at all: a 45-metre autoliner ended her trip with a day's fuel to spare and four
// lines in the sea, a day and a half of hauling, and ran dry
function p2HavIn(o, st, gear, haulH){
  let at = st.at.p, ap = st.at.port, sail = 0, work = 0; const left = gear.map(s => ({p:o.places.find(q => q.id === s.fid) || s.a || s, n:s.n}));
  while (left.length){ left.sort((a, c) => dist(at, a.p) - dist(at, c.p)); const s = left.shift(); sail += plan2LegH(o, at, ap, s.p, null, st.v); work += haulH(s); at = s.p; ap = null; }
  const M = plan2P(o, 'M'); sail += M ? plan2LegH(o, at, ap, M, o.M, st.v) : st.left && st.left.home ? st.left.home.days * 24 : 0;
  work *= DRP2.hav.slow; return {sail, work, h:sail + work};
}
// is it time to go in? The fuel and the provisions must last the day that is laid now (its hours ahead and the hauls that run over them,
// dayH), a day of weather (D.wxD) and then the ending (I), the fuel with a part to spare for the sea. The reason, or null. L: tripLeft (04-crew.js), the fuel left in
// days after the straight way to the nearest plant (homeL litres of it), at burn litres a day; nmL litres a mile at the speed she goes in
function p2HavShort(o, st, I, dayH){
  const L = st.left; if (!L) return null; const D = DRP2.hav, E = Math.max(D.endD, dayH / 24) + D.wxD, M = portById(o.M), to = M ? M.name : null, inD = I.h / 24;
  const fuel = L.burn > 0 && L.nmL > 0 ? (L.fuel * L.burn + (L.homeL || 0) - (I.sail * st.v * L.nmL + I.work / 24 * L.burn) * D.spare) / L.burn : L.fuel - inD * D.spare + (L.home ? L.home.days : 0);
  const no = (I.work > 0 ? 'å trekke redskapet og ' : '') + 'å gå inn' + (to ? ' til ' + to : ''), en = (I.work > 0 ? 'to haul the gear and ' : '') + 'to go in' + (to ? ' to ' + to : '');
  if (fuel < E) return ['drivstoffet trengs snart til ' + no + ' (om lag ' + fmt(inD, 1) + ' døgn)', 'the fuel is soon needed ' + en + ' (about ' + fmt(inD, 1) + ' days)'];
  if (L.prov != null && L.prov < inD + E) return ['provianten rekker ' + fmt(L.prov, 1) + ' døgn til, og det tar om lag ' + fmt(inD, 1) + ' døgn ' + no, 'the provisions last ' + fmt(L.prov, 1) + ' days more, and it takes about ' + fmt(inD, 1) + ' days ' + en];
  return null;
}
// the autoline worn down with no hooks left to change with (10b-gearcare.js autoFixSpend): in before the lenker break, and not out again until
// there are hooks for a week. need: the hooks a trip takes
const p2HookDay = () => (BOAT.autoHooks || 0) * AUTOFIX.day, p2HookNeed = o => Math.ceil(p2HookDay() * ((o.land || {}).when === 'days' ? o.land.days || DRP2.hav.days : DRP2.hav.days) / 1000) * 1000;
const p2AutoWorn = (o, st) => { const a = st.auto; if (!a || a.cond == null || a.cond >= DRP2.hav.worn || a.hooks >= p2HookDay() * (st.at.port == null ? 1 : 7)) return null; const pc = Math.round(100 * a.cond), n = fmt(p2HookNeed(o), 0);
  return st.at.port == null ? ['autolina er slitt (' + pc + ' %), og krokene å bytte med er brukt opp', 'the autoline is worn (' + pc + ' %), and the hooks to change with are used up']
    : ['autolina er slitt (' + pc + ' %), og det er for få kroker om bord å bytte med. Kjøp kroker i utstyrsbutikken: en slik tur bruker rundt ' + n, 'the autoline is worn (' + pc + ' %), and there are too few hooks aboard to change with. Buy hooks in the tackle shop: such a trip takes about ' + n]; };
// The reason the trip ends, or null: [no, en]
function p2AutoEnd(o, st){
  const A = p2AutoH(), F = o.places.filter(q => q.k === 'felt'), round = F.reduce((a, q) => a + q.n, 0) * A.bait;
  if (o.fetch) return ['redskapet hentes', 'the gear is fetched'];
  if (st.hold >= DRP2.hav.full * st.cap) return ['lasten er ' + Math.round(100 * st.hold / st.cap) + ' % full', 'the hold is ' + Math.round(100 * st.hold / st.cap) + ' % full'];
  if (st.auto && round > 0 && st.auto.bait < round - 1e-6 && st.at.port == null) return ['agnet i frysen rekker ikke en runde til (' + fmt(st.auto.bait, 0) + ' kg)', 'the bait in the freezer is short of another round (' + fmt(st.auto.bait, 0) + ' kg)'];
  { const w = p2AutoWorn(o, st); if (w) return w; }
  { const out = st.sets.filter(x => x.kind === 'line'), I = p2HavIn(o, st, out, x => x.n * A.haul), w = p2HavShort(o, st, I, DRP2.hav.look + I.h + out.reduce((a, x) => a + x.n * A.set, 0)); if (w) return w; }
  { const w = p2Shut(o)({soak:DRP2.hav.look}, S.t / 60); if (w) return w; }   // (a field closes: in with it all, and the wait is at the quay)
  if ((o.land || {}).when === 'days' && st.tripD >= (o.land.days || DRP2.hav.days)) return ['turen har vart ' + Math.floor(st.tripD) + ' døgn', 'the trip has lasted ' + Math.floor(st.tripD) + ' days'];
  return null;
}
function planDayAuto(o, H0, st){
  const A = p2AutoH(), v = st.v, steps = [], skipped = [], F = o.places.filter(q => q.k === 'felt' && !(plan2NoWayTo(o, q) && skipped.push(Object.assign({id:q.id}, P2_NOWAYT)))), M = plan2P(o, 'M'), hp = PALL.kg / 1000 * PALL.lift / 60;
  let t = H0, at = st.at.p, atPort = st.at.port, n0 = st.auto ? st.auto.n : 0, bait = st.auto ? st.auto.bait : 0;
  const go = (q, port) => { t += plan2LegH(o, at, atPort, q, port, v); at = q; atPort = port || null; };
  const watches = () => { if (st.lag) steps.push({t, k:'lagvakt', me:!!st.me.aboard}); };
  // (the bait for a trip: the rounds a day the lenker allow, set and hauled one after the other (about 1.2 with eight), for the trip's days)
  const nF = F.reduce((a, q) => a + q.n, 0), round = nF * A.bait, perDay = round * Math.max(1, 24 / Math.max(1, nF * (A.haul + A.set)));
  const tripBait = () => Math.ceil(perDay * Math.max(7, ((o.land || {}).when === 'days' ? o.land.days : DRP2.hav.days)));
  // at the plant with fish aboard: the landing, the bait for the next trip, and the day ends at the quay (the next goes out empty)
  if (atPort && atPort === o.M && st.hold > 0.5 && !(o.landFail && S.t - o.landFail < 360)){   // (a landing the plant refused is not tried again for 6 hours)
    const h = Math.max(DRP2.landH, st.hold / 1000 * hp); steps.push({t, k:'lever', port:o.M, h}); t += h;
    if (!o.fetch && bait < tripBait() && !p2AutoWorn(o, st)){ steps.push({t, k:'agn', port:o.M, kg:Math.ceil(tripBait() - bait)}); t += DRP2.stockH; }
    if (o.fetch && o.home !== o.M){ go(plan2P(o, 'H'), plan2Port(o, 'H')); steps.push({t, k:'hjem', port:o.home, anchor:!!o.homeA}); }
    else steps.push({t, k:'ut'});
    return {t0:H0, steps, end:t, home:null, why:['leverer og gjør klar til neste tur', 'lands and makes ready for the next trip'], skipped, dayMax:24, auto:true};
  }
  const end = p2AutoEnd(o, st);
  // in port: the trip's bait, bought at the plant (by the tonne, 10b-gearcare.js) before she goes; from another port only when there is
  // not a round aboard (the way by the plant is then worth it)
  if (!end && atPort && M && (atPort === o.M ? bait < tripBait() * 0.9 : bait < round - 1e-6)){ if (atPort !== o.M){ steps.push({t, k:'avgang', from:atPort}); go(M, o.M); } steps.push({t, k:'agn', port:o.M, kg:Math.ceil(tripBait() - bait)}); t += DRP2.stockH; bait = Math.max(bait, tripBait()); }
  else if (!(end && atPort)) steps.push({t, k:'avgang', from:atPort});
  watches();
  // in port and the trip is over before it began (the gear fetched, nothing in the sea, the hold empty): home
  if (end && atPort && !st.sets.length){ if (atPort !== o.home && o.home){ go(plan2P(o, 'H'), plan2Port(o, 'H')); steps.push({t, k:'hjem', port:o.home, anchor:!!o.homeA}); }
    return {t0:H0, steps, end:t, home:null, why:end, skipped, dayMax:24, auto:true}; }
  // (Driftsplan 3, DP3-4: the search with the echo sounder in the ring before the lenker go out, as on the coast, planDay)
  if (o.v === DRV3 && !end && !o.fetch){ const ids = plan3SokNeed(o, st); if (ids.length){ const E = plan3SokEst(o); go(o.places[0]); steps.push({t, k:'sok', pids:ids, h:E.h, km:E.km, l:E.l, tier:E.tier, who:E.who}); t += E.h; const Q = plan3SokEnd0(o, E.tier); at = Q; atPort = null; } }
  const readyN = () => Math.min(n0, Math.floor(bait / A.bait + 1e-9)), cyc = [], until = H0 + DRP2.hav.look;
  // pass 1: the fields in the player's order: what stands is hauled when due (pass 2); an empty field gets its lenker, if any are ready
  // (the lenker on no field of the plan: hauled when due, back to the magazines, plan2Old)
  for (const q of plan2Old(o, st, H0)) if (q.no) skipped.push({id:q.id, no:q.no, en:q.en}); else cyc.push({q, due:q.due, n:q.n, set:q.s.tSet / 60, old:true});
  for (const q of F){
    const s = st.sets.find(x => x.fid === q.id && !x.found);
    if (s){ cyc.push({q, due:s.tSet / 60 + q.soak, n:s.n, set:s.tSet / 60}); continue; }
    if (end) continue;
    const n = Math.min(q.n, readyN());
    if (n < 1){ skipped.push({id:q.id, no:bait < A.bait ? 'ikke agn i frysen' : 'ingen lenker igjen på magasinene', en:bait < A.bait ? 'no bait in the freezer' : 'no lenker left on the magazines'}); continue; }
    go(q); steps.push({t, k:'sett', pid:q.id, n, kind:'line', lk:'auto', h:n * A.set}); t += n * A.set; n0 -= n; bait -= n * A.bait; cyc.push({q, due:t + q.soak, n, set:t});
  }
  // pass 2: the hauls in the order they fall due, never before the soak is up, over the hours ahead; each set again at once from the
  // hauling port while the trip goes on and there is bait for it (finishHaul with reset), else hauled home to the magazines
  for (let k = 0; k < 40 && cyc.length; k++){
    cyc.sort((a, c) => a.due - c.due); const p = cyc[0]; if (p.due > until && !end) break;
    go(p.q); const tArr = t; t = Math.max(t, p.due);
    if (t - tArr > 1 / 60) steps.push({t:tArr, k:'vent', ...plan2OldPid(o, p.q), until:t});
    const reset = !p.old && !end && bait >= p.n * A.bait - 1e-6;
    steps.push({t, k:'trekk', ...plan2OldPid(o, p.q), n:p.n, kind:'line', lk:'auto', h:p.n * A.haul, soakH:t - p.set, reset, wait:0, due:p.due});
    t += p.n * A.haul;
    if (reset){ steps.push({t, k:'sett', pid:p.q.id, n:p.n, kind:'line', lk:'auto', h:p.n * A.set, again:true}); t += p.n * A.set; bait -= p.n * A.bait; p.set = t; p.due = t + p.q.soak; }
    else { cyc.shift(); n0 += p.n; }
  }
  for (const p of cyc) if (p.due > until){ const w = p2When(p.due, H0); skipped.push({id:p.q.id, no:'står til ståtida er ute ' + w[0], en:'stays until the soak is up ' + w[1]}); }
  // the trip is over: to the plant to land (the next day there is the landing, above)
  if (end && M){ go(M, o.M); steps.push({t, k:'lever', port:o.M, h:Math.max(DRP2.landH, st.hold / 1000 * hp)}); }
  return {t0:H0, steps, end:t, home:null, why:end ? ['turen er over: ' + end[0], 'the trip is over: ' + end[1]] : ['døgndrift med lagene; turen går til lasten, agnet, drivstoffet eller provianten sier stopp', 'round the clock with the teams; the trip goes on until the hold, the bait, the fuel or the provisions say stop'], skipped, dayMax:24, auto:true};
}
// ---- the day. H0: the hour the day begins (the departure). Returns {t0, steps:[{t, k, …}], end, why:[no, en], skipped:[{id, no, en}]}.
// Steps: avgang {from}, sett {pid, n, kind, h}, trekk {pid, n, kind, h, reset, soakH}, juks {pid, h, until}, vent {pid, until},
// lever {port, h} or behold {kg}, agn {port, kg}, hjem {port, anchor}, egning {where, n, ready}, hvile {until, where}, vakt {w, who, until}, ut {}
// a trip of several days: its length in days, and whether the plan's day (0 from its first) is the trip's last, before home
function p2TripLen(o){ return Math.max(2, (o && o.days) || 2); }
function p2TripLast(o, dayIndex){ return dayIndex % p2TripLen(o) === p2TripLen(o) - 1; }
// the days «Levering hvert N. døgn» lands on, counted from the plan's first day (0): a day plan lands on the first day and every N after
// (0, N, 2N …). A trip of several days always lands on its last day, before she goes home, and besides every N days counted from the
// trip's first day when N is shorter than the trip (Jonas 08.11.2026, valg 13: «A», a trip as long as N lands on its last day; valg 14:
// «A», the same for any N. Before, a trip of three days landed on day 1 and 4 and came home on day 3 with two days' catch aboard)
function p2LandsToday(o, dayIndex){
  const N = Math.max(1, ((o && o.land) || {}).days || 2);
  if (!(o && o.rhythm === 'multi')) return dayIndex % N === 0;
  const T = p2TripLen(o), d = dayIndex % T;
  return d === T - 1 || (N < T && (d + 1) % N === 0);
}
const P2_SEA = ['sett', 'trekk', 'juks', 'vent', 'sok'];   // the steps that take her to sea
// A closed game cannot wait for a new chart search. Return along the
// string to its start, then via the field's saved route to the plant.
function planFullHold(){
  const o = S.ops, r = o?.run, pl = S.plan;
  if (!o?.on || !r?.trip || !r.day || r.day.auto || r.day.sno || !pl?.ops || !pl.p2 || pl.returning || !o.M) return;
  const rest = pl.wps.slice(pl.idx);
  if (!rest.some(w => w.act) && rest.some(w => w.port === o.M) && r.day.steps[r.trip.to]?.k === 'lever') return;
  // (a jig stop has hours and no act: the place nearest to where she lay, its legs are the ones kept)
  const last = pl.wps[pl.idx-1], q = last?.act ? plan2OldAt(last.act.old) || o.places.find(x => x.id === last.act.fid) : last?.fish > 0 ? o.places.slice().sort((a,b) => dist(a,last)-dist(b,last))[0] : null;
  const plant = plan2P(o, 'M'), leg = q && plant && drLeg(o, q, null, plant, o.M);
  const via = p => ({x:p.x, y:p.y, port:null, fish:0, leia:true});
  if (leg && !groundCheck(S.boat.pos, last) && !groundCheck(last, q)){
    const way = [];
    if (dist(S.boat.pos,last) > 0.005) way.push(via(last));
    if (dist(last,q) > 0.005) way.push(via(q));
    for (const [x,y] of leg.w) way.push(via({x,y}));
    way.push({x:plant.x, y:plant.y, port:o.M, fish:0});
    pl.wps.splice(pl.idx,rest.length,...way);
    if (pl.unsafe) pl.unsafe.splice(pl.idx,rest.length,...way.map(() => false));
    r.trip.anchor = false;
    const steps = r.day.steps, to = r.trip.to;
    if (steps[to]?.k !== 'lever') steps.splice(to,0,{k:'lever', t:S.t/60, port:o.M, h:DRP2.landH});
    const left = S.sets.length > 0;
    log('Full last. Går til ' + portById(o.M).name + ' for å levere.' + (left ? ' Redskap som står igjen hentes senere.' : ''), 'Full hold. Going to ' + portById(o.M).name + ' to land.' + (left ? ' Any gear left will be hauled later.' : ''));
  } else {
    // Keep all existing navigation points if the direct leg is unavailable.
    for (const w of rest){ delete w.act; w.fish = 0; }
  }
  pl.noJig = true;
}
// Reserve the actual units of each planned set, not whole fields. After the
// search q.st is the start of the string. A shorter string has a new midpoint.
function planFjord(kind, standing, H, o){
  if (kind !== 'line' && kind !== 'garn') return (q,n) => n;
  // The nets aboard, taken string by string as the fields are visited.
  // Monkfish nets are outside the limit (kvSums, gearRules), so it is
  // the string that goes out that decides, not all that is aboard.
  let nets = kind === 'garn' ? (S.pgear?.nets || []).map(l => ({...l})) : [];
  const monk = (q, n) => { const l = cycleNet(p2BrfNets(nets, q, H, o), null, n); return !!l && netTy(l) === 'breiflabb'; };
  const takeNet = (q, n) => {
    const l = cycleNet(p2BrfNets(nets, q, H, o), null, n);
    if (l && l.n > n) l.n -= n; else nets = nets.filter(x => x !== l);
  };
  // The original strings still in the sea change as we visit the fields.
  // New reservations count separately: hauling a new line today does not
  // restore its daily allowance. A net reset keeps its place in the sea.
  let reserved = 0;
  return (q,n,whole = false) => {
    if (!(n > 0)) return 0;
    if (kind === 'garn' && monk(q, n)){ takeNet(q, n); return n; }
    const lk = q.lk || 'hyse', line = kind === 'line', per = line ? LINE_KINDS[lk].hooks : 1;
    const k = line ? 'hooks' : 'nets', a = q.st || q.at || q;
    const limit = count => {
      const km = line ? lineKm(lk, count * per) : count * GEAR.garn.km;
      // Before the search there is only a field centre. Once the heading
      // is known the midpoint needs no depth or coastline tiles.
      const mid = q.hdg == null ? a : {x:a.x + Math.sin(q.hdg)*km/2, y:a.y - Math.cos(q.hdg)*km/2};
      return fjordLimits(mid,H)?.[k];
    };
    const cap = limit(n);
    if (!cap){ if (!line) takeNet(q, n); return n; }
    const used = fjordUse(standing,H)[k] + reserved;
    const take = Math.max(0, Math.min(n, Math.floor((cap - used)/per)));
    if (whole && take < n) return 0;
    // (a shorter string of nets may be another one, a monkfish string too)
    if (take && (line || !monk(q, take)) && (take === n || limit(take))) reserved += take * per;
    if (take && !line) takeNet(q, take);
    return take;
  };
}
// ---- gear of hers in the sea that is on no place of the plan (D4-1b no. 3): set by a plan before this one (the place or the gear changed,
// the plan deleted and made anew), found adrift somewhere else by a radar, or set by hand. Before, the day looked only for the string of
// each of its own places, so the others stood for good, and «Hent redskapet» never fetched them. Nothing is saved: the place is read from
// the string itself ('set:' and its id, plan2OldAt), and is gone when it is aboard. A string of a plan is hauled when its soak is up, what
// was set by hand once it has stood past the longest soak of its kind (until then it is the player's own), all of it when the gear is
// fetched. Not the wrasse pots (landed alive, by hand) nor the snow crab's strings (planDaySno has its own). no/en: why one stays
function plan2Old(o, st, H){
  if (p2Sno(o)) return [];
  const own = new Set(o.places.map(q => (st.sets || []).find(s => s.fid === q.id && !s.found)).filter(Boolean)), hands = (st.crew || []).length + (st.lag || 0) + (st.me && st.me.aboard ? 1 : 0), out = [];
  for (const s of st.sets || []){
    const K = DRP2.soak[s.kind]; if (own.has(s) || s.id == null || s.lep || !K || !s.a) continue;
    const q = {id:'set:' + s.id, k:'felt', x:s.a.x, y:s.a.y, n:s.n, kind:s.kind, lk:s.lk || null, old:true, s, due:s.found ? H : s.tSet / 60 + (s.fid ? DRP2.soakDef[s.kind] : K[3])};
    if (hands < (GEAR[s.kind].crewMin || 1)) Object.assign(q, {no:'garn krever to om bord', en:'nets need two aboard'});
    else if (s.kind === 'teine' && !hasHauler('teine')) Object.assign(q, {no:'båten har ingen teinehaler', en:'the boat has no pot hauler'});
    else if (plan2OldNoWay(o, q)) Object.assign(q, {no:'finner ingen vei derfra', en:'finds no way from there'});
    out.push(q);
  }
  return out;
}
// a kept way (its two ends, drLK) that a trip of the plan takes: to and from its home and its plant, and out of the harbour she lies in. Ways to
// others are looked for as well (the two nearest shelter ports of each place, plan2Make), and one of those missing says nothing of the place
const p2LegUsed = (o, a, b) => { const port = k => k.startsWith('p:'), own = k => k === 'p:' + o.home || k === 'p:' + o.M; return (!port(a) || own(a) || a === 'p:' + S.boat.port) && (!port(b) || own(b)); };
// ---- the monkfish's closed season (D4-1b, § 39: no nets for it north of 62° N from 20 December to 20 May, brfClosed): a string of monkfish
// nets is set only when its soak ends before the season closes, what stands is hauled when due and stays aboard, and when no field can be
// set the plan waits at the quay until it opens (plan2RulesWhy). Before, the plan knew nothing of it: she went out every day, was told no
// at the field and sailed home, 21 times in 14 days
const P2BRF = ['breiflabb kan ikke fiskes med garn nord for 62° N fra 20. desember til og med 20. mai', 'monkfish may not be fished with nets north of 62° N from 20 December to 20 May'];
// when a string whose setting begins at H on the field is hauled: set, soaked, and on a day plan not before the next departure when the soak
// is up in the evening or the night (what stands a night into the closed season is no use: the catch is let go)
function p2HaulAt(o, q, H){ const kind = o && p2Kind(o) || 'garn', due = H + (q.n || 0) * (DRP2.work.sett[kind] || 0) + (q.soak || (o ? p2SoakDef(o) : 0) || 24); if (!o || p2Watch(o) || p2Auto(o)) return due;
  const k = ((driftHod(due) - (o.dep == null ? 5 : o.dep)) % 24 + 24) % 24; return k <= DRP2.dayMax - 3 ? due : due + 24 - k + 1; }
const p2BrfShut = (q, H, o = S.ops) => brfClosed(q, H) || brfClosed(q, p2HaulAt(o, q, H));
// the same for every field closed by the rules of the place (Borgundfjorden from 1 March to 31 May): nothing is set that would still stand when
// the plan closes, so she hauls the last of it and waits with all of it aboard. Until 31.12.2026 the strings stood in the closed field until
// it opened, or drifted off. A test of (field, hour) for one day's planning; the rules go by the date,
// asked for once a date (the calendar's: hour 0 of the game is six in the morning)
function p2Shut(o){ const D = {}, at = H => { const d = gDate(H).toISOString().slice(0, 10); if (!(d in D)){ let w = null; try { w = plan2AreaWhy(o, H); } catch (e){ w = null; } D[d] = w; } return D[d]; };
  return (q, H) => { const w0 = at(H), w = w0 || at(p2HaulAt(o, q, H)); return !w ? null : w0 ? ['felt ' + w.n + ' er stengt: ' + w.why, 'field ' + w.n + ' is closed: ' + w.why] : ['felt ' + w.n + ' stenger før ståtida er ute: ' + w.why, 'field ' + w.n + ' closes before the soak is up: ' + w.why]; }; }
// the kind of nets each field has or gets, in the plan's order, as the setting takes them (cycleNet): the string that stands there, else
// one of those aboard (more: those hauled today)
// (with other nets aboard besides, those go out while the monkfish is closed: the same choice in the day, in the fjord's count and at the field, gearCycle)
function p2BrfNets(L, q, H, o){ if (!L.some(l => netTy(l) === 'breiflabb') || !p2BrfShut(q, H, o)) return L; const ok = L.filter(l => netTy(l) !== 'breiflabb'); return ok.length ? ok : L; }
// (L: copies of the strings aboard. The one that goes out is taken from them; monkfish nets that stay aboard are still there for the next field)
function p2NetTake(o, L, q, H){ const l = L.length ? cycleNet(p2BrfNets(L, q, H, o), null, q.n) : null; if (!l) return null; const ty = netTy(l);
  if (ty !== 'breiflabb' || !p2BrfShut(q, H, o)){ if (l.n > q.n) l.n -= q.n; else L.splice(L.indexOf(l), 1); } return ty; }
const p2NetsNow = more => ((S.pgear || {}).nets || []).concat(more || []).map(l => ({...l}));
function p2NetTys(o, sets, H, more){ const L = p2NetsNow(more), out = {};
  for (const q of o.places){ if (q.k !== 'felt') continue; const s = sets.find(x => x.fid === q.id && !x.found), ty = s ? netTy(s) : p2NetTake(o, L, q, H); if (ty) out[q.id] = ty; }
  return out; }
// a way to or from it that was looked for and not found within the day (the trip must not wait for it, plan2Go; tried again the next day)
function plan2OldNoWay(o, q){ const c = drCK(q, null); return Object.entries(o.legs || {}).some(([k, L]) => L && L.none && S.t - (L.t || 0) < 1440 && (k.startsWith(c + '>') || k.endsWith('>' + c)) && p2LegUsed(o, ...k.split('>'))); }
// round the clock as the plan was made, while the four it takes are signed on: with one of them ashore for some days the watches go on with
// three, one alone on a watch, as before. Has the fourth signed off, or are fewer than three aboard, the days go as day trips till there are
// four again (D4-1b no. 6; before, plan2WatchTick took the watches away and the plan went on round the clock with nobody resting. Measured
// a week in June: with three for good the watches lost 27 000-56 000 kr, day trips earned). p2LandAs: the landing that goes with it, as
// plan3Derive sets it
const p2Hands4 = () => { const me = meAboard() ? 1 : 0; return S.crew.length + me >= DRP2.watchN && crewAboard(null, true).length + me >= DRP2.watchMin; };
const p2Watch = o => o.rhythm === 'watch' && (o.v !== DRV3 || p2Hav() || p2Lag() || p2Hands4());
const p2LandAs = o => o.rhythm === 'watch' && !p2Watch(o) ? 'trip' : (o.land || {}).when;
// a place of the plan with no way to it, or none from it in to a harbour the trip uses, looked for within the day: left out of the day, which says so, and
// tried again the next (plan2NoWay, 06h-plan2-engine.js). Its gear stands. Only a search that said so (why), not one that failed itself
function plan2NoWayTo(o, q){
  const c = drCK(q, null), D = [], out = new Set(), port = k => k.startsWith('p:');
  for (const k in o.legs || {}){ const L = o.legs[k]; if (L && L.none && DR_NOWAY.has(L) && S.t - (L.t || 0) < 1440 && p2LegUsed(o, ...k.split('>'))) D.push(k.split('>')); }
  // (no way between it and a harbour: it is the one shut in. Between two at sea it is the one she was to, unless the one she was from is
  // shut in itself: the way from a place that is shut in says nothing of the next)
  for (const [a, b] of D){ if (port(b) && !port(a)) out.add(a); if (port(a) && !port(b)) out.add(b); }
  return out.has(c) || D.some(([a, b]) => b === c && !port(a) && !out.has(a));
}
const P2_NOWAYT = {no:'finner ingen vei dit for denne båten nå', en:'finds no way there for this boat now'};
// a haul's place in the day: one of the plan's own, or a string from before, named in old. The day is kept in the save, and a build from
// before this (the emergency brake) looks up pid and falls on one it does not know: so pid is always a real place of the plan
const plan2OldPid = (o, q) => q.old ? {pid:(o.places[0] || {}).id, old:q.id} : {pid:q.id};
// the string a step names by 'set:' and its id, as a place, or null when it is no longer in the sea
function plan2OldAt(id){ const s = /^set:/.test(String(id)) && mySets().find(x => 'set:' + x.id === id); return s ? {id, k:'felt', x:s.a.x, y:s.a.y, n:s.n, kind:s.kind, lk:s.lk || null, old:true, fid:s.fid || null} : null; }
// why a field has no gear to set: adrift (a radar of the company's may find it, for how long), lost and to be reported, reported, or none aboard
function plan2NoGear(o, st, kind){
  const L = (st.lost || []).filter(e => e.kind === kind && !(st.H - e.t / 60 > 24 * 14)).sort((a, b) => (b.left || 0) - (a.left || 0) || a.told - b.told || b.t - a.t)[0], n = L ? L.n + ' ' : '', u = L ? unitName(kind, L.n) : '';
  if (L && L.left != null && st.radar) return ['redskapet slet seg i været og driver (' + n + u + '). En av båtene med radar kan finne det i ' + fmt(Math.max(1, L.left), 0) + ' timer til', 'the gear broke loose in the weather and is adrift (' + n + u + '). One of the boats with a radar can find it for ' + fmt(Math.max(1, L.left), 0) + ' more hours'];
  if (L && !L.told) return ['redskapet gikk tapt i været (' + n + u + '). Meld det til Kystvakten under Beholdning', 'the gear was lost in the weather (' + n + u + '). Report it to the Coast Guard under Inventory'];
  if (L) return ['redskapet gikk tapt i været (' + n + u + '). Kjøp nytt i utstyrsbutikken', 'the gear was lost in the weather (' + n + u + '). Buy new at the tackle shop'];
  if (kind === 'line') return ['lina er ikke egnet', 'the line is not baited'];
  if (kind === 'teine') return st.aboard.teine < 1 ? ['ingen teiner om bord', 'no pots aboard'] : ['ikke nok agn til teinene', 'not enough bait for the pots'];
  return ['ingen garn om bord', 'no nets aboard'];
}
function planDay(o, H0, st, timing){
  st = st || plan2StateOf(o);
  if (p2Sno(o)){ const s2 = Object.assign({}, st, {H:H0}); if (!s2.sno || Math.abs(st.H - H0) > 1) s2.sno = p2SnoState(o, s2); return planDaySno(o, H0, s2); }   // (the snow crab vessel's strings, H3c)
  if (p2Auto(o)) return planDayAuto(o, H0, st);   // (the ocean vessel's autoline, H2c)
  // o.fetch (the page's «Hent redskapet», choice 2 A): a day of hauls only, whatever the soak, nothing set again, no jig; the engine switches the plan off when nothing stands in the sea
  const fetch = !!o.fetch, kind = p2Kind(o), jig = p2Jig(o) && !fetch, v = st.v, W = DRP2.work, steps = [], skipped = [], nm = id => (portById(id) || {name:'?'}).name;
  const fat0 = st.crew.length ? Math.max(...st.crew.map(c => c.fat)) : 0, watch = p2Watch(o);
  // the day's length: 14 h, or shorter so nobody passes 72 and you keep 15 % (dagdrift; the watches take care of it round the clock)
  let dayMax = DRP2.dayMax, why = ['dagen er ' + DRP2.dayMax + ' t', 'the day is ' + DRP2.dayMax + ' h'], meShort = false;   // (meShort: your own energy is what ends the day)
  if (!watch){
    // (each hand tires at their own rate, by their stamina: the one who reaches 72 first sets the day)
    // (Skippertak: nobody tires before it runs out, so the hours it covers come first, sk; Jonas 06.11.2026, «Døgnet rundt»)
    // At the quay, budget the whole line trip before plan2Go checks the
    // owner's energy. Otherwise a short day drops both haul and landing,
    // so she leaves exhausted just to set, then comes straight back.
    const canRestFirst = kind === 'line' && !fetch && st.at.port === o.home && st.at.port && !st.sets.length && st.hold < 0.5 && plan2Ready(kind,st) > 0;
    const sk = Math.max(0, p2SkipH() - H0), cF = st.crew.map(c => ({c, h:sk + (DRP2.tired - c.fat) / Math.max(1, c.rate || DRP2.fatH)})).sort((a, b) => a.h - b.h)[0], bF = cF ? cF.h : Infinity, bE = st.me.aboard && !canRestFirst ? sk + (st.me.energy - DRP2.enMin) / DRP2.enH : Infinity;
    // (already past the limit: said as it is, never as negative hours; the engine rests first, plan2Spent, GUI review F7)
    if (bF < dayMax){ dayMax = bF; const c = cF.c, n = c.name.split(' ')[0]; why = bF > 0.05 ? [n + ' blir sliten (' + DRP2.tired + ') etter ' + fmt(bF, 1) + ' t', n + ' is tired (' + DRP2.tired + ') after ' + fmt(bF, 1) + ' h'] : [n + ' er sliten nå (' + Math.round(c.fat) + ') og må hvile først', n + ' is tired now (' + Math.round(c.fat) + ') and must rest first']; }
    if (bE < dayMax){ dayMax = bE; meShort = true; why = bE > 0.05 ? ['energien din holder ' + fmt(bE, 1) + ' t', 'your energy lasts ' + fmt(bE, 1) + ' h'] : ['energien din er nesten brukt opp (' + Math.round(st.me.energy) + ' %): du må hvile først', 'your energy is nearly spent (' + Math.round(st.me.energy) + ' %): you must rest first']; }
    dayMax = Math.max(DRP2.minDay, dayMax);
  }
  if (fetch) why = ['henter redskapet, så er planen av', 'fetches the gear, then the plan is off'];
  const endBy = H0 + dayMax, legH = (a, ap, b, bp) => plan2LegH(o, a, ap, b, bp, v);
  let t = H0, at = st.at.p, atPort = st.at.port, ready = kind ? plan2Ready(kind, st) : 0, setToday = 0;
  steps.push({t, k:'avgang', from:atPort});
  if (watch){ const w = plan2Watch(t), R = plan2Roles(st); steps.push({t, k:'vakt', w:w.w, who:w.w === 'A' ? R.A : R.B, until:w.until}); }
  const go = (q, port) => { const h = legH(at, atPort, q, port); t += h; at = q; atPort = port || null; return h; };
  // bait for the pots (two rounds, for those aboard and in the sea); short for a re-set today, she goes to the plant first
  const potsSea = kind === 'teine' ? st.sets.filter(x => x.kind === 'teine' && !isLepSet(x)).reduce((a, x) => a + x.n, 0) : 0, baitRound = kind === 'teine' ? (st.aboard.teine + potsSea) * GPRICE.potBait : 0;
  const dueSoon = kind === 'teine' ? st.sets.filter(x => x.kind === 'teine' && (() => { const q = o.places.find(y => y.id === x.fid); return q && x.tSet / 60 + q.soak <= H0 + dayMax; })()).reduce((a, x) => a + x.n, 0) : 0;
  // (and for the pots on no place of the plan that are hauled today and go out on its empty fields, plan2Old)
  const oldSoon = kind === 'teine' && !fetch ? Math.min(plan2Old(o, st, H0).reduce((a, q) => a + (!q.no && q.kind === 'teine' && q.due <= H0 + dayMax ? q.n : 0), 0), o.places.reduce((a, q) => a + (q.k === 'felt' && !st.sets.some(x => x.fid === q.id && !x.found) ? q.n : 0), 0)) : 0;
  if (kind === 'teine' && dueSoon + oldSoon > 0 && st.aboard.bait < (dueSoon + oldSoon) * GPRICE.potBait - 1e-6 && plan2P(o, 'M')){ go(plan2P(o, 'M'), o.M); steps.push({t, k:'agn', port:o.M, kg:Math.ceil(baitRound * 2 - st.aboard.bait)}); t += DRP2.stockH; st = Object.assign({}, st, {aboard:Object.assign({}, st.aboard, {bait:baitRound * 2})}); }
  // (nothing can be set any more before the plan closes: no search, what is hauled is landed the same day, and a trip of several days ends
  // today, so she waits for the opening at home with an empty hold)
  const area = p2Shut(o), closing = !!kind && !fetch && (() => { const F = o.places.filter(q => q.k === 'felt'), T = kind === 'garn' ? p2NetTys(o, st.sets, H0) : {}, no = q => (T[q.id] === 'breiflabb' && p2BrfShut(q, H0, o)) || area(q, H0);
    return F.some(no) && F.every(q => no(q) || (kind === 'garn' && !T[q.id])); })();
  // Driftsplan 3 (DP3-2, 06k-plan3.js): the search with the echo sounder in the ring before the gear goes out, when a field has never been
  // searched or its haul fell. She sails the pattern from the first place to the nearest place it ends by; the engine reads it there (plan3SokEnd) and lays
  // the day again with the spots found, so the sets after it in this day stand at the fixed points as an estimate
  if (o.v === DRV3 && !fetch && !closing){ const ids = plan3SokNeed(o, st); if (ids.length){ const E = plan3SokEst(o), A0 = o.places[0]; go(A0); steps.push({t, k:'sok', pids:ids, h:E.h, km:E.km, l:E.l, tier:E.tier, who:E.who}); t += E.h; at = plan3SokEnd0(o, E.tier); atPort = null; } }
  // pass 1: the places in the player's order (Jonas 27.10.2026: the order is the player's). A field: haul what is due by arrival (and
  // set again), set what is empty if gear of its kind is ready, remember what is not yet due. The jig places before the first field get
  // the day's free hours first (jig most of the day, set the line before going home); those after the fields get the hours until the
  // first haul is due and the rest of the day, as before. A line field names its kind (lk, hyse or bank): its tubs, not the other's
  const cut = new Set(o.places.filter(q => plan2NoWayTo(o, q))), pending = [], jigs = [], preJigs = []; { let seen = false; for (const q of o.places){ if (q.k === 'juks'){ if (!seen && kind && !cut.has(q)) preJigs.push(q); } else seen = true; } }
  const standing = new Set(st.sets), reserve = planFjord(kind, standing, H0, o);
  const setTodayK = {}, readyOf = q => kind === 'line' ? plan2Ready(kind, st, q.lk) - (setTodayK[q.lk || 'hyse'] || 0) : ready - setToday;
  // (gear3: a Driftsplan 3 plan with gear and the jig besides, 09.12.2026: a jig place gets no more than is left to `until`, and one with
  // too little left after the leg to it is passed by, so the gear is never hauled late for the jig; the floor of half the least jig let
  // the second place run past it when the places' rates differed, 13 minutes in the independent check)
  const gear3 = o.v === DRV3 && !!kind;
  const jigAt = (list, until) => { const hours = until - (t + legH(at, atPort, list[0], null)); if (hours < DRP2.jigMin) return false;
    const R = list.map(j => Math.max(1, planJigRate(j))), Rs = R.reduce((a, r) => a + r, 0);
    list.forEach((j, i) => { if (gear3 && t + legH(at, atPort, j, null) + DRP2.jigMin / 2 > until) return;
      const share = hours * (0.5 / list.length + 0.5 * R[i] / Rs); go(j); let h = Math.max(DRP2.jigMin / 2, Math.min(share, until - t)); if (gear3) h = Math.min(h, until - t); steps.push({t, k:'juks', pid:j.id, h, until:t + h}); t += h; });
    return true; };
  // the strings on no place of the plan first, the nearest first: hauled aboard, not set again there. One a trip at the least when the day is
  // short, the rest on the next; one too far for the tank, or for the day, stays, and the day says so
  const olds = []; let oldReady = 0;
  { const L = plan2Old(o, st, H0), E = plan2P(o, 'H') || at, ep = plan2Port(o, 'H');
    for (;;){ const q = L.filter(x => !x.seen).sort((a, b) => legH(at, atPort, a, null) - legH(at, atPort, b, null))[0]; if (!q) break; q.seen = true;
      const h = legH(at, atPort, q, null), w = q.n * W.trekk[q.kind], hb = legH(q, null, E, ep), due = p2When(q.due, H0), far = (h + hb) * fuelLph(Math.max(1, v), 6) > 0.8 * BOAT.fuelCap || (!fetch && !watch && h + w + hb > DRP2.dayMax);
      const no = q.no ? [q.no, q.en] : far ? ['for langt unna for en tur med planen', 'too far off for a trip of the plan'] : !fetch && q.due > t + h ? ['står til ståtida er ute ' + due[0], 'stays until the soak is up ' + due[1]] : olds.length && !fetch && t + h + w + hb > endBy ? ['trekkes neste tur', 'is hauled on the next trip'] : null;
      if (no){ skipped.push({id:q.id, no:no[0], en:no[1]}); continue; }
      go(q); steps.push({t, k:'trekk', ...plan2OldPid(o, q), n:q.n, kind:q.kind, h:w, soakH:t - q.s.tSet / 60, reset:false, due:Math.min(t, q.due)}); t += w; standing.delete(q.s); olds.push(q); if (q.kind === kind && kind !== 'line') oldReady += q.n; } }
  // the jig places before the fields: the day less the fields' work (legs, sets, hauls), the landing and the way home, estimated in list order
  if (jig && preJigs.length){ const fixed = (() => { let h = 0, a = at, ap = atPort; for (const q of o.places){ if (q.k !== 'felt' || cut.has(q)) continue; const s = st.sets.find(x => x.fid === q.id && !x.found); h += legH(a, ap, q, null) + Math.max(1, q.n) * (s ? W.trekk[kind] + (kind !== 'line' ? W.sett[kind] : 0) : W.sett[kind]); a = q; ap = null; }
      const M = plan2P(o, 'M'); if (M && p2LandAs(o) === 'trip'){ h += legH(a, ap, M, o.M) + DRP2.landH; a = M; ap = o.M; } return h + (watch ? 0 : legH(a, ap, plan2P(o, 'H'), plan2Port(o, 'H'))); })();
    if (!jigAt(preJigs, t + Math.max(0, endBy - t - fixed))) for (const j of preJigs) skipped.push({id:j.id, no:'ingen tid til juksa før redskapet i dag', en:'no time for the jig before the gear today'}); }
  // (the kind of nets at each field: as the day begins, and at a field to be set the string she has aboard as she comes there, netsNow)
  const oldNets = kind === 'garn' ? olds.filter(q => q.kind === 'garn').map(q => ({ty:q.s.ty, mesh:q.s.mesh, n:q.n})) : [], tys = kind === 'garn' ? p2NetTys(o, st.sets, H0, oldNets) : {}, netsNow = kind === 'garn' ? p2NetsNow(oldNets) : null;
  const shut = (q, H) => tys[q.id] === 'breiflabb' && p2BrfShut(q, H, o) ? P2BRF : area(q, H);
  for (const q of o.places){
    if (cut.has(q)){ skipped.push(Object.assign({id:q.id}, P2_NOWAYT)); continue; }
    if (q.k === 'juks'){ if (gear3){ let why = null; try { why = ruBlockMsg({p:q, len:BOAT.len, gear:'juksa', sp:null, hand:!(S.equip && S.equip.jukse > 0), H:t}); } catch (e){ why = null; } if (why){ skipped.push({id:q.id, no:'stengt for juksa: ' + why, en:'closed to the jig: ' + why}); continue; } }   // (plan2RulesWhy does not stop the plan for it)
      if (!preJigs.includes(q)) jigs.push(q); continue; }
    if (!kind){ skipped.push({id:q.id, no:'båten fisker bare med juksa', en:'the boat fishes with the jig only'}); continue; }
    const s = st.sets.find(x => x.fid === q.id && !x.found);
    if (s){
      const due = s.tSet / 60 + q.soak, hArr = legH(at, atPort, q, null);
      if (fetch || due <= t + hArr){ go(q); const soakH = t - s.tSet / 60; steps.push({t, k:'trekk', pid:q.id, n:s.n, kind, h:s.n * W.trekk[kind], soakH, reset:false, due:fetch ? t : due}); t += s.n * W.trekk[kind];
        standing.delete(s);
        pending.push({q, s, due:null, hauled:true}); }
      else pending.push({q, due, s});
    } else if (fetch) skipped.push({id:q.id, no:'ingenting står her', en:'nothing stands here'});
    else {
      const tA = t + legH(at, atPort, q, null); if (netsNow) tys[q.id] = p2NetTake(o, netsNow, q, tA);
      const w = shut(q, tA); if (w){ skipped.push({id:q.id, no:w[0], en:w[1]}); continue; }
      // (the nets or pots just hauled go out here the same day, at a place already searched)
      const readyN = Math.min(q.n, readyOf(q) + (o.v !== DRV3 || q.sokT != null ? oldReady : 0), kind === 'teine' ? Math.max(0, Math.floor(st.aboard.bait / GPRICE.potBait + 1e-9) - setToday) : Infinity), n = reserve(q,readyN);
      if (timing?.fjord){ timing.fjord.total += readyN; timing.fjord.fits += n; }
      if (n < readyN) skipped.push({id:q.id, no:'grensen innenfor fjordlinja gir plass til ' + n + ' av ' + readyN, en:'the fjord limit leaves room for ' + n + ' of ' + readyN});
      if (n >= 1){ go(q); steps.push({t, k:'sett', pid:q.id, n, kind, lk:q.lk || null, h:n * W.sett[kind]}); t += n * W.sett[kind]; setToday += n; if (kind === 'line') setTodayK[q.lk || 'hyse'] = (setTodayK[q.lk || 'hyse'] || 0) + n; pending.push({q, due:t + q.soak, setToday:true, n}); }
      else if (!readyN){ const w = plan2NoGear(o, st, kind); skipped.push({id:q.id, no:w[0], en:w[1]}); }
    }
  }
  // what the day must still hold after the fishing: the hauls due today, the landing (decided now, from the rule and the hold) and the way home
  const dueToday = pending.filter(p => p.due != null && p.due <= endBy).sort((a, b) => a.due - b.due);
  const mustFresh = st.hold > 0.5 && keepF(keepDay(st.fresh) + 1) < DRP2.freshLand, L = o.land || {when:'full'};
  const willFish = steps.some(s => s.k === 'trekk') || (jig && (jigs.length || preJigs.length || dueToday.length)) || dueToday.length > 0;
  const land = watch ? false : fetch ? (st.sets.length > 0 || st.hold > 0.5) : closing || p2LandAs(o) === 'trip' ? (willFish || st.hold > 0.5) : L.when === 'days' ? (p2LandsToday(o, st.dayIndex) && (willFish || st.hold > 0.5)) || st.hold >= DRP2.full * st.cap || mustFresh : st.hold >= DRP2.full * st.cap || mustFresh;
  const multi = o.rhythm === 'multi', last = multi && (closing || p2TripLast(o, st.dayIndex));
  const shed = st.homeShed && !(multi && !last);
  // A stripped tub the player wants to keep bare is never part of an automatic order (#1419).
  let lineUn = 0, lnK = 0;
  if (kind === 'line'){
    const L = st.aboard.line, K = L.kinds;
    const un = K ? {hyse:egnFreeAuto(K.hyse), bank:egnFreeAuto(K.bank)} : {hyse:egnFreeAuto(L), bank:0};
    // Count each haul once for both the purchase and tonight's work, using the actual size of a partial set.
    for (const p of pending) if (p.hauled || p.due <= endBy){
      const lk = (p.s && p.s.lk) || p.q.lk;
      un[lk === 'bank' ? 'bank' : 'hyse'] += p.s ? p.s.n : p.n;
    }
    for (const q of olds) if (q.kind === 'line') un[q.lk === 'bank' ? 'bank' : 'hyse'] += q.n;
    lineUn = un.hyse + un.bank;
    // (round the clock she never comes home to a shed: the crew bait at the plant, with bait bought there, 20.12.2026)
    if (lineUn && (watch || !shed) && !fetch) lnK = DRP2.egn.missing(S.pgear || newPGear(), un.hyse, un.bank);
  }
  const needBait = (kind === 'teine' && (st.aboard.teine + potsSea) >= 1 && st.aboard.bait < baitRound - 1e-6) || lnK > 0, toM = (land || needBait) && !!plan2P(o, 'M');
  const tailH = () => { let h = 0, a = at, ap = atPort; for (const p of dueToday){ if (p.done) continue; h += legH(a, ap, p.q, null) + p.q.n * (W.trekk[kind] + W.sett[kind]); a = p.q; ap = null; }
    if (toM){ h += legH(a, ap, plan2P(o, 'M'), o.M) + (land ? DRP2.landH : 0) + (needBait ? DRP2.stockH : 0); a = plan2P(o, 'M'); ap = o.M; }
    return h + (watch ? 0 : legH(a, ap, plan2P(o, 'H'), plan2Port(o, 'H'))); };
  // the jig: until the first haul is due, or the day's end less what remains; the hours shared by the player's own numbers (06d-plan-felles.js planJigRate)
  // (the hours until the first haul is due are free whatever the day's length: the haul cannot come sooner, so the jig has them)
  let jigTo = dueToday.length ? dueToday[0].due : watch ? H0 + 24 : endBy - tailH();
  // (gear3, round the clock: a haul due after the day's end but within the 24 hours ends the jig too; before, the day jigged to H0 + 24 and
  // the gear stood hours over its soak, the independent check 09.12.2026)
  if (gear3 && !dueToday.length){ const nd = pending.filter(p => p.due != null).map(p => p.due); if (nd.length) jigTo = Math.min(jigTo, Math.min(...nd)); }
  // (Driftsplan 3, the jig besides the gear, 09.12.2026: the jig ends early enough to sail back to the first haul by its time, so the gear
  // never stands longer for the jig; before, the leg back came on top of the soak)
  const jigBack = gear3 && jigs.length && dueToday.length ? legH(jigs[jigs.length - 1], null, dueToday[0].q, null) : 0;
  // (by the gear: from where she is to the field hauled first; she was at the last field set, and the way to the first came on top)
  const byBack = gear3 && dueToday.length ? legH(at, atPort, dueToday[0].q, null) : 0;
  if (jig && jigs.length) jigAt(jigs, jigTo - jigBack);
  else if (jig && dueToday.length && jigTo - byBack - t >= DRP2.jigMin){ steps.push({t, k:'juks', pid:null, h:jigTo - byBack - t, until:jigTo - byBack}); t = jigTo - byBack; }
  else if (!jig && dueToday.length && dueToday[0].due > t){ go(dueToday[0].q); steps.push({t, k:'vent', pid:dueToday[0].q.id, until:dueToday[0].due}); t = Math.max(t, dueToday[0].due); }
  // pass 2: the hauls in the order they fall due, never before the soak is up; nets and pots are set again, the line only when baited
  // tubs are left and the soak fits before the day ends
  for (const p of dueToday){
    go(p.q); const tArr = t; t = Math.max(t, p.due);
    const n = p.s ? p.s.n : p.setToday ? p.n : Math.min(p.q.n, kind === 'line' ? readyOf(p.q) : ready); const soakH = p.s ? t - p.s.tSet / 60 : p.q.soak, wait = t - tArr;   // (a string set today is hauled whole: its units, not the tubs left aboard)
    if (kind === 'line' && p.s) standing.delete(p.s);
    // (with fewer baited tubs aboard than the string had, those go out: m)
    const open = !shut(p.q, t + n * W.trekk[kind]); let reset = kind !== 'line' && open, m = n; if (kind === 'line' && open){ m = Math.min(n, readyOf(p.q)); reset = m >= 1 && t + n * W.trekk.line + p.q.soak + n * W.trekk.line + DRP2.landH + 2 <= endBy && reserve(p.q,m,true) === m; }
    steps.push({t, k:'trekk', pid:p.q.id, n, kind, h:n * W.trekk[kind], soakH, reset, wait, due:p.due}); t += n * W.trekk[kind];
    if (reset){ steps.push({t, k:'sett', pid:p.q.id, n:m, kind, lk:p.q.lk || null, h:m * W.sett[kind]}); t += m * W.sett[kind]; if (kind === 'line'){ setToday += m; setTodayK[p.q.lk || 'hyse'] = (setTodayK[p.q.lk || 'hyse'] || 0) + m; } }
    p.done = true;
  }
  // (when the soak is up, by the clock and the date: «i kveld», «i natt», «i morgen»; before, a haul the next morning was «i kveld», F7)
  for (const p of pending) if (p.due != null && p.due > endBy){ const w = p2When(p.due, H0); skipped.push({id:p.q.id, no:'står til ståtida er ute ' + w[0], en:'stays until the soak is up ' + w[1]}); }
  // the rest of the day by the gear, with the jig
  if (!watch && jig && dueToday.length){ const left = endBy - tailH() - t; if (left >= DRP2.jigMin){ const j = jigs.length ? jigs[jigs.length - 1] : null; if (j) go(j); steps.push({t, k:'juks', pid:j ? j.id : null, h:left, until:t + left}); t += left; } }
  // the landing: every trip, when the hold is full or the fish must go, or every N days (the engine lands sooner when the hold fills)
  // (round the clock the day ends at the plant: the bait short is bought there and the crew bait the unbaited tubs, as the day rhythm
  // does at home. Before 20.12.2026 a plan in watches had neither, and a line or pot plan fished what was baited once, B1)
  // The time budget can drop every jig stop, in particular after an early
  // return. A landing requires cargo or an actual fishing step. Keep bait calls.
  const deliver = land && (st.hold >= 0.5 || steps.some(s => s.k === 'trekk' || s.k === 'juks'));
  if (watch){ steps.push({t:null, k:'lever', port:o.M, full:true});
    if (needBait && plan2P(o, 'M')) steps.push({t:null, k:'agn', port:o.M, kg:Math.ceil(kind === 'teine' ? baitRound * 2 - st.aboard.bait : lnK)});
    if (kind === 'line' && lineUn >= 1 && !fetch) steps.push({t:null, k:'egning', where:'mannskapet', n:lineUn, ready:H0 + 24});
    steps.push({t:null, k:'ut'}); }
  else if (toM && (deliver || needBait)){ const M = plan2P(o, 'M'); { go(M, o.M); if (deliver){ steps.push({t, k:'lever', port:o.M, h:DRP2.landH}); t += DRP2.landH; } if (needBait){ steps.push({t, k:'agn', port:o.M, kg:Math.ceil(kind === 'teine' ? baitRound * 2 - st.aboard.bait : lnK)}); t += DRP2.stockH; } } }
  else if (st.hold > 0.5) steps.push({t, k:'behold', kg:Math.round(st.hold)});
  // home (or the night aboard on a long trip), the baiting, the rest
  if (!watch){
    if (multi && !last){ const A = plan2P(o, 'A'), M = plan2P(o, 'M'); if (A){ go(A); steps.push({t, k:'hvile', where:'anker', until:null}); } else if (M){ go(M, o.M); steps.push({t, k:'hvile', where:'kai', until:null}); } }
    else { const H = plan2P(o, 'H'), hp = plan2Port(o, 'H'); go(H, hp); steps.push({t, k:'hjem', port:o.home, anchor:!!o.homeA}); }
    const home = t;
    let ready2 = home;
    if (kind === 'line'){ const un = lineUn; if (un >= 1){ const hands = Math.max(1, st.crew.length + (st.me.aboard ? 1 : 0)), coop = DRP2.egn.coop[Math.min(hands, DRP2.egn.coop.length - 1)];
      const where = shed ? 'egnebu' : 'mannskapet', h = where === 'egnebu' ? DRP2.egn.shedH + un * DRP2.egn.shedPer : un * DRP2.egn.selfH / coop; ready2 = home + h; steps.push({t:home, k:'egning', where, n:un, ready:ready2}); } }
    // (Skippertak: tired only by the hours after it runs out, from rested; skH the hour it ends)
    const skH = p2SkipH(), seaH = home - H0, awakeH = skH > H0 ? Math.max(0, home - skH) : seaH, fatEnd = (skH > H0 ? 0 : fat0) + awakeH * (st.crew.length ? Math.max(...st.crew.map(c => c.rate || DRP2.fatH)) : DRP2.fatH), rate = multi && !last ? p2RestRate('anker') : st.homeRest ? p2RestRate('bunks') : p2RestRate('quay');
    // (you too: the night must give you a full day's energy again, at the home's or the anchorage's rest, U11)
    const meH = st.me.aboard ? p2MeRestH((skH > H0 ? 100 : st.me.energy) - DRP2.enH * awakeH, multi && !last ? st.me.anchRate : st.me.homeRate) : 0;
    const restH = Math.max(0, (fatEnd - DRP2.rested) / rate), until = Math.max(home + restH, home + meH, ready2);
    if (seaH > dayMax + 0.1) why = ['dagen blir ' + fmt(seaH, 1) + ' t: ståtida' + (land ? ', leveringen' : '') + ' og veien hjem gir ikke kortere dag', 'the day comes to ' + fmt(seaH, 1) + ' h: the soak' + (land ? ', the landing' : '') + ' and the way home allow no shorter day'];
    steps.push({t:home, k:'hvile', where:multi && !last ? 'anker' : 'hjem', until, fat:Math.round(fatEnd), ready:ready2});
    for (const s of steps) if (s.k === 'hvile' && s.until == null) s.until = until;
    return {t0:H0, steps, end:until, home, why, skipped, dayMax, meShort};
  }
  // round the clock: the watches of the coming 24 hours
  { let w = plan2Watch(H0); const R = plan2Roles(st); for (let k = 0; k < 2; k++){ const nw = plan2Watch(w.until + 0.01); steps.push({t:w.until, k:'vakt', w:nw.w, who:nw.w === 'A' ? R.A : R.B, until:nw.until}); w = nw; } }
  steps.sort((a, b) => (a.t == null ? 1e9 : a.t) - (b.t == null ? 1e9 : b.t));
  // Only the engine needs the departure for the first haul. Keep it off the day saved in the coastal vessel's ops.run.
  if (timing && !steps.some(s => P2_SEA.includes(s.k))){
    const due = pending.filter(p => p.due != null);
    if (due.length) timing.idleUntil = Math.max(H0 + 5 / 60, Math.min(...due.map(p => p.due - legH(at, atPort, p.q, null))) - 0.1);
  }
  return {t0:H0, steps, end:H0 + 24, home:null, why:['døgndrift: to vakter à ' + DRP2.watch + ' t', 'round the clock: two watches of ' + DRP2.watch + ' h'], skipped, dayMax:24};
}
// ---- the day as text: [[clock, no, en], …], one line a step, the skipped places and the reason last
function planDayText(o, day){
  const nm = id => (portById(id) || {name:'?'}).name, pl = id => { if (/^set:/.test(String(id))) return ['redskapet fra før', 'the gear from before']; const q = o.places.find(x => x.id === id), i = q ? o.places.filter(x => x.k === q.k).indexOf(q) + 1 : '?'; return q && q.k === 'juks' ? ['juksplass ' + i, 'jig place ' + i] : ['felt ' + i, 'field ' + i]; };
  const kind = p2Kind(o), U = kind ? GEAR[kind].u : ['', '', '', ''], un = (n, lang) => U[lang === 'no' ? (n === 1 ? 0 : 1) : (n === 1 ? 2 : 3)];
  const ck = t => t == null ? '–' : driftClock(driftHod(t)), out = [];
  // a time in the text with its day (GUI review P4): «kl. 16:05» the day she went, «i morgen kl. 16:05» after midnight, «om 2 døgn, kl. …» later
  const dd = t => Math.round(((t - driftHod(t)) - (day.t0 - driftHod(day.t0))) / 24);
  const kl = t => { const d = t == null ? 0 : dd(t); return d <= 0 ? 'kl. ' + ck(t) : d === 1 ? 'i morgen kl. ' + ck(t) : 'om ' + d + ' døgn, kl. ' + ck(t); };
  const at = t => { const d = t == null ? 0 : dd(t); return d <= 0 ? ck(t) : d === 1 ? 'tomorrow at ' + ck(t) : 'in ' + d + ' days, at ' + ck(t); };
  for (const s of day.steps){
    const c = ck(s.t); let no = '', en = '';
    const sn = day.sno ? p2SnoText(o, s, pl, kl, at) : null;   // (the snow crab vessel's strings, H3c)
    if (sn){ no = sn[0]; en = sn[1]; }
    else if (s.k === 'avgang'){ no = 'Går fra ' + (s.from ? nm(s.from) : 'der båten ligger'); en = 'Leaves ' + (s.from ? nm(s.from) : 'where the boat lies'); }
    else if (s.k === 'sett' && s.lk === 'auto'){ const u = unitName('line', s.n, 'auto'); no = s.again ? 'Setter ' + (s.n === 1 ? 'lenka' : 'de ' + s.n + ' lenkene') + ' ut igjen på ' + pl(s.pid)[0] + ' (egnemaskinen)' : 'Setter ' + s.n + ' ' + u + ' autoline på ' + pl(s.pid)[0]; en = s.again ? 'Sets ' + (s.n === 1 ? 'the lenke' : 'the ' + s.n + ' lenker') + ' out again at ' + pl(s.pid)[1] + ' (the baiting machine)' : 'Sets ' + s.n + ' ' + u + ' of autoline at ' + pl(s.pid)[1]; }
    else if (s.k === 'sett'){ const lk = s.lk && LINE_KINDS[s.lk] ? ' ' + LINE_KINDS[s.lk].no.toLowerCase() : '', lke = s.lk && LINE_KINDS[s.lk] ? ' ' + LINE_KINDS[s.lk].en.toLowerCase() : ''; no = 'Setter ' + s.n + ' ' + un(s.n, 'no') + lk + ' på ' + pl(s.pid)[0]; en = 'Sets ' + s.n + ' ' + un(s.n, 'en') + lke + ' at ' + pl(s.pid)[1]; }
    else if (s.k === 'trekk'){ const rs = s.reset && s.lk !== 'auto'; no = 'Trekker ' + pl(s.old || s.pid)[0] + ' (sto ' + fmt(s.soakH, 1) + ' t)' + (rs ? ', setter på nytt' : s.lk === 'auto' && !s.reset ? ', inn på magasinene' : ''); en = 'Hauls ' + pl(s.old || s.pid)[1] + ' (stood ' + fmt(s.soakH, 1) + ' h)' + (rs ? ', sets again' : s.lk === 'auto' && !s.reset ? ', back to the magazines' : ''); }
    else if (s.k === 'lagvakt'){ const G = typeof lagOf === 'function' ? lagOf() : null, sh = G ? lagShName(G.on) : 'A'; no = 'Lagene går seks og seks: 1. vakt 00–06 og 12–18, 2. vakt 06–12 og 18–24 (skift ' + sh + ' om bord, ' + lagN() + ' mann' + (s.me ? ', og du' : '') + ')'; en = 'The teams go six and six: 1st watch 00–06 and 12–18, 2nd watch 06–12 and 18–24 (crew ' + sh + ' aboard, ' + lagN() + ' men' + (s.me ? ', and you' : '') + ')'; }
    else if (s.k === 'juks'){ no = 'Jukser ' + (s.pid ? 'på ' + pl(s.pid)[0] : 'ved redskapet') + ' til ' + kl(s.until) + ' (' + fmt(s.h, 1) + ' t)'; en = 'Jigs ' + (s.pid ? 'at ' + pl(s.pid)[1] : 'by the gear') + ' until ' + at(s.until) + ' (' + fmt(s.h, 1) + ' h)'; }
    else if (s.k === 'vent'){ no = 'Venter ved ' + pl(s.old || s.pid)[0] + ' til ståtida er ute ' + kl(s.until); en = 'Waits by ' + pl(s.old || s.pid)[1] + ' until the soak is up at ' + at(s.until).replace(/^tomorrow at /, 'tomorrow, '); }
    else if (s.k === 'lever'){ const ph = day.auto && s.h ? ' (paller, om lag ' + fmt(s.h, 0) + ' t)' : '', phe = day.auto && s.h ? ' (pallets, about ' + fmt(s.h, 0) + ' h)' : ''; no = s.full ? 'Leverer i ' + nm(s.port) + ' når lasten er full' : 'Leverer i ' + nm(s.port) + ph; en = s.full ? 'Lands at ' + nm(s.port) + ' when the hold is full' : 'Lands at ' + nm(s.port) + phe; }
    else if (s.k === 'behold'){ no = 'Beholder ' + s.kg + ' kg om bord til i morgen'; en = 'Keeps ' + s.kg + ' kg aboard until tomorrow'; }
    else if (s.k === 'agn'){ const w = s.kg >= 1000 ? fmt(s.kg / 1000, 1) + ' t' : s.kg + ' kg', we = s.kg >= 1000 ? (s.kg / 1000).toFixed(1) + ' t' : s.kg + ' kg'; no = day.auto ? 'Kjøper ' + w + ' agn for turen i ' + nm(s.port) + ' (blekksprut og saury)' : 'Kjøper ' + s.kg + ' kg agn i ' + nm(s.port); en = day.auto ? 'Buys ' + we + ' of bait for the trip at ' + nm(s.port) + ' (squid and saury)' : 'Buys ' + s.kg + ' kg of bait at ' + nm(s.port); }
    else if (s.k === 'hjem'){ no = 'Hjem til ' + nm(s.port) + (s.anchor ? ', til ankers' : ''); en = 'Home to ' + nm(s.port) + (s.anchor ? ', at anchor' : ''); }
    else if (s.k === 'egning'){ no = (s.where === 'egnebu' ? 'Egnebua egner ' + s.n + ' stamper, klar ' + kl(s.ready) : 'Mannskapet egner ' + s.n + ' stamper underveis eller ved kai, klar senest ' + kl(s.ready)); en = (s.where === 'egnebu' ? 'The shed baits ' + s.n + ' tubs, ready at ' + at(s.ready) : 'The crew bait ' + s.n + ' tubs under way or at the quay, ready by ' + at(s.ready)); }
    else if (s.k === 'hvile'){ no = (s.where === 'anker' ? 'Hviler om bord' : s.where === 'kai' ? 'Hviler ved kaia' : 'Hviler') + ' til ' + kl(s.until); en = (s.where === 'anker' ? 'Rests aboard' : s.where === 'kai' ? 'Rests at the quay' : 'Rests') + ' until ' + at(s.until); }
    else if (s.k === 'vakt'){ no = 'Vakt ' + s.w + ' til ' + kl(s.until) + ': ' + s.who.join(', '); en = 'Watch ' + s.w + ' until ' + at(s.until) + ': ' + s.who.join(', '); }
    else if (s.k === 'ut'){ no = 'Ut igjen'; en = 'Out again'; }
    else if (s.k === 'sok'){ const T = P3TIER[s.tier] || P3TIER.basic, m = Math.max(1, Math.round(s.h * 60)), fu = BOAT.diesel === false ? ['bensin', 'petrol'] : ['diesel', 'diesel'];
      no = 'Søker etter fisken ' + (o.ring2 ? 'i ringene' : 'i ringen') + ' med ' + T[0] + ': ' + fmt(s.km, 1) + ' km, om lag ' + m + ' min og ' + fmt(s.l, 0) + ' l ' + fu[0] + ' (' + (s.who ? s.who + ' leser bildet' : 'du leser bildet') + ')';
      en = 'Searches ' + (o.ring2 ? 'the rings' : 'the ring') + ' for the fish with ' + T[1] + ': ' + (+s.km).toFixed(1) + ' km, about ' + m + ' min and ' + Math.round(s.l) + ' l of ' + fu[1] + ' (' + (s.who ? s.who + ' reads the picture' : 'you read the picture') + ')'; }
    out.push([c, no, en]);
  }
  const cap = x => x.charAt(0).toUpperCase() + x.slice(1);   // («Field 1: …», not «field 1: …», GUI review P6)
  for (const x of day.skipped) out.push(['', cap(pl(x.id)[0]) + ': ' + x.no, cap(pl(x.id)[1]) + ': ' + x.en]);
  out.push(['', cap(day.why[0]) + '.', cap(day.why[1]) + '.']);   // («Dagen er 14 t.», not «Dagen: dagen er 14 t.», P4)
  return out;
}
// ---- the check: errors keep the plan from being switched on, warnings only inform (as driftCheck; the rhythm's rules from Jonas 26.10.2026)
// why round the clock cannot be (GUI review U2): the boat's own limits first (no bunks or wheelhouse, too few places or bunks for four), so a
// boat that can never do it says so; then what is missing aboard (four hands, you included; a bunk each). short: the button's words.
// A String with .k ('boat' or 'crew'), or null
function plan2WatchWhy(st, aboard, short){
  const no = gL, cap = (st.crewMax || 0) + 1, w = (k, a, b) => Object.assign(new String(no(a, b)), {k});
  if (!st.house || !(st.bunks > 0)) return w('boat', short ? (st.house ? 'Båten har ingen køyer' : 'Båten har verken styrhus eller køyer') : 'Døgndrift krever styrhus og køyer om bord, og båten har ' + (st.house ? 'ingen køyer.' : 'verken styrhus eller køyer.'), short ? (st.house ? 'The boat has no bunks' : 'The boat has neither a wheelhouse nor bunks') : 'Round the clock needs a wheelhouse and bunks aboard, and the boat has ' + (st.house ? 'no bunks.' : 'neither.'));
  if (cap < DRP2.watchN) return w('boat', short ? 'Båten har plass til bare ' + cap + ' om bord' : 'Døgndrift krever fire om bord, og båten har plass til bare ' + cap + ', deg medregnet.', short ? 'The boat has room for only ' + cap + ' aboard' : 'Round the clock needs four aboard, and the boat has room for only ' + cap + ', you included.');
  if (st.bunks < DRP2.watchN) return w('boat', short ? 'Båten har bare ' + st.bunks + ' køyer' : 'Døgndrift krever fire om bord med hver sin køye, og båten har bare ' + st.bunks + '.', short ? 'The boat has only ' + st.bunks + ' bunks' : 'Round the clock needs four aboard with a bunk each, and the boat has only ' + st.bunks + '.');
  // (the crew's places are taken, tilbakemelding #1710: with you on another boat a boat for three in the crew cannot get a fourth, and one ashore
  // for a while keeps the place. Then: as many as there are places for, you aboard, and the wait for those ashore. st.signed: all on the crew list)
  { const need = DRP2.watchN - aboard, free = st.signed == null ? need : Math.max(0, (st.crewMax || 0) - st.signed), self = st.me && !st.me.aboard ? 1 : 0;
    if (need > free){ const wait = need - free - self, does = [free && ['ansett ' + free + ' til', 'hire ' + free + ' more'], self && ['gå om bord selv', 'go aboard yourself'], wait > 0 && ['vent til ' + wait + ' som er i land, er tilbake', 'wait until ' + wait + ' now ashore ' + (wait > 1 ? 'are' : 'is') + ' back']].filter(Boolean);
      const j = i => does.map(d => d[i]).join(i ? ' and ' : ' og '), up = x => x.charAt(0).toUpperCase() + x.slice(1), n = st.crewMax;
      return w('crew', short ? 'Krever fire om bord (nå ' + aboard + '), og båten har plass til ' + n + ' i mannskapet: ' + j(0) : 'Døgndrift krever fire om bord: skipper, styrmann og to på dekk. Nå er det ' + aboard + ' om bord, og båten har plass til ' + n + ' i mannskapet. ' + up(j(0)) + '.',
        short ? 'Needs four aboard (now ' + aboard + '), and the boat has room for ' + n + ' in the crew: ' + j(1) : 'Round the clock needs four aboard: a skipper, a mate and two on deck. There are ' + aboard + ' aboard now, and the boat has room for ' + n + ' in the crew. ' + up(j(1)) + '.'); } }
  if (aboard < DRP2.watchN) return w('crew', short ? 'Krever fire om bord, deg medregnet (dere er ' + aboard + '): ansett ' + (DRP2.watchN - aboard) + ' til' : 'Døgndrift krever fire om bord, deg medregnet: skipper, styrmann og to på dekk. Dere er ' + aboard + '; ansett ' + (DRP2.watchN - aboard) + ' til på Mannskap-siden.', short ? 'Needs four aboard, you included (you are ' + aboard + '): hire ' + (DRP2.watchN - aboard) + ' more' : 'Round the clock needs four aboard, you included: a skipper, a mate and two on deck. You are ' + aboard + '; hire ' + (DRP2.watchN - aboard) + ' more on the Crew page.');
  if (st.bunks < aboard) return w('boat', short ? 'Krever køyer til alle om bord (' + st.bunks + ' av ' + aboard + ')' : 'Døgndrift krever køyer til alle om bord: båten har ' + st.bunks + ', dere er ' + aboard + '.', short ? 'Needs bunks for everyone aboard (' + st.bunks + ' of ' + aboard + ')' : 'Round the clock needs bunks for everyone aboard: the boat has ' + st.bunks + ', you are ' + aboard + '.');
  return null;
}
// the buoy sets the plan has: those aboard and those on the gear in the sea (they come back aboard with the haul)
function p2Kits(){ const pg = S.pgear; return ((pg && pg.kits ? pg.kits.n : 0) || 0) + (typeof mySets === 'function' ? mySets().length : 0); }
// no access to cod, haddock and saithe without you aboard (the open group, J-30-2026 § 35; a second vessel: none): bycatch at most, and with
// halibut gear the plan fishes halibut. What becomes of the rest goes by the gear (relLive, 02-species-gear.js): alive back from the jig and
// mostly from the line, confiscated from the nets. [no, en] or null; the page says it as soon as the gear is chosen (check3, D4-1b: before, only
// once the places were found, and «confiscated» whatever the gear)
function plan2AccessWarn(o, me){
  if (S.lic || !RIGS[o.rig] || o.rig === 'teiner' || (S.cur === openVesselId() && me) || (S.boat.kgear && !kveiteClosed(S.t / 60))) return null;
  const k = p2Kind(o), rest = !k ? ['resten slippes levende ut igjen', 'the rest goes back alive'] : k === 'line' ? ['det meste av resten slippes levende ut igjen, og det som er dødt, blir inndratt', 'most of the rest goes back alive, and what is dead is confiscated'] : ['resten blir inndratt', 'the rest is confiscated'];
  const free = [' Arter uten kvote, som lange, brosme og breiflabb, kan hun levere som vanlig.', ' Species without a quota, such as ling, tusk and anglerfish, she lands as usual.'];
  return S.cur !== openVesselId() ? ['Båten har ikke adgang til å fiske torsk, hyse og sei. De kan bare være bifangst, høyst 10 % av landingen, og ' + rest[0] + '.' + free[0] + ' Med kveiteutstyr fisker planen kveite.', 'The boat has no access to fish cod, haddock and saithe. They can only be bycatch, at most 10% of the landing, and ' + rest[1] + '.' + free[1] + ' With halibut gear the plan fishes halibut.']
    : ['I åpen gruppe må du være om bord for å fiske torsk, hyse og sei. Uten deg kan de bare være bifangst, høyst 10 % av landingen, og ' + rest[0] + '. Kjøp kveiteutstyr i butikken, så fisker planen kveite når du ikke er med.', 'In the open group you must be aboard to fish cod, haddock and saithe. Without you they can only be bycatch, at most 10% of the landing, and ' + rest[1] + '. Buy halibut gear at the shop, and the plan fishes halibut when you are not along.'];
}
// «Trekk og flytt» (D4-2, Jonas 30.12.2026; the page's askOrder, ui/05d-plan2.js): the plan moved while it runs. n is a copy of it made at the
// new place (plan3Make) while the old one went on; what it found goes into the plan, which keeps its log, its figures and whether it is on,
// and the day is laid again from where she is. What stands at the old place is hauled when due (plan2Old). Held by you, it waits as before
const P2KEEP = ['on', 'log', 'stats', 'dag', 't0', 'held', 'hold', 'stop', 'paused', 'fetch', 'run', 'building', 'blk', 'tiDay'];
function p2MoveTo(o, n){
  const hm = o.home; if (o.on && !o.held) plan2Abort(o); for (const k in n) if (!P2KEEP.includes(k)) o[k] = n[k];
  o.p3h = o.p3j = null; if (o.on){ o.hold = 0; o.fetch = null; o.blk = null; o.run = {day:null, i:0, trip:null, wait:null, replan:true, dayN:(o.run && o.run.dayN) || 0}; }
  if (hm !== o.home && isBerth(hm)) havnFree(hm);
  plan2Note(o, 'order', 'flytt', 'Du flyttet planen til et nytt sted.', 'You moved the plan to a new place.');
}
// «Trekk, lever og stopp», and «Hent redskapet» of a plan that is off: the boat hauls all that stands out, lands, goes home, and the plan is
// off (plan2Minute, o.fetch). Given at the helm or on a route of your own it gives her back first, as Start does
function p2FetchAll(o){
  const was = o.on; if (drTook() || plan2HandJig()) plan2Resume(o); plan2Abort(o);
  o.fetch = true; o.on = true; o.stop = null; o.held = null; o.hold = 0; o.run = null; o.paused = null;
  if (was) plan2Note(o, 'order', 'hent', 'Du ba båten trekke redskapet, levere og stoppe.', 'You told the boat to haul the gear, land and stop.');
  return was;
}
// What it costs to go aboard another boat of yours (D4-2, Jonas 30.12.2026: «Båtbyttet sier hva det koster før du går»): the boat you leave
// without you and the boat you come to with you, each asked by the rules her plan goes by, so the dialog never says something else than what
// happens. [no, en] lines; none when the change costs her nothing. Both boats lie in port (vboard, ui/phone/14-act.js)
function p2AsAboard(me, fn){ const m0 = S.me, t0 = S.tripOwner; S.me = me ? S.cur : '-'; S.tripOwner = me; try { return fn(); } finally { S.me = m0; S.tripOwner = t0; } }
function boardLeave(){
  const o = plan2Ops(), on = !!o && o.on, out = [], ab = crewAboard(null, true), q = o && o.rig ? o : {rig:rigOf(), places:[]};
  // her plan: it waits or stops for want of people (the plan appoints a skipper and a mate itself when there are two to choose from, plan3Roles)
  let w = on && !p2AsAboard(true, () => plan2CrewWhy(o)) ? p2AsAboard(false, () => plan2CrewWhy(o)) : null; if (w && w.k === 'roles' && ab.filter(c => c.attr).length >= 2) w = null;
  if (w){ const s = mySets(), up = s.length ? [' ' + s.map(x => x.n + ' ' + unitName(x.kind, x.n)).join(', ') + ' blir stående i sjøen så lenge.', ' ' + s.map(x => x.n + ' ' + unitName(x.kind, x.n)).join(', ') + ' will stand in the sea meanwhile.'] : ['', ''];
    const t = w.k === 'one' ? ['Planen venter til du er om bord igjen: båten har plass til bare én i mannskapet.', 'The plan waits until you are aboard again: the boat has room for only one in the crew.'] : w.wait ? [w.no, w.en] : [w.no + ' Planen stopper.', w.en + ' The plan stops.'];
    out.push([t[0] + up[0], t[1] + up[1]]); return out; }   // (and nothing of what she would have fished without you)
  if (on && o.rhythm === 'watch' && p2AsAboard(true, () => p2Watch(o)) && !p2AsAboard(false, () => p2Watch(o))){ const n = ab.length, N = [['ingen', 'nobody'], ['én', 'one'], ['to', 'two'], ['tre', 'three']][Math.min(3, n)];
    out.push(S.crew.length < DRP2.watchN ? ['Uten deg er det ' + N[0] + ' om bord. Døgndrift krever fire, så skipperen går over til dagturer.', 'Without you there ' + (n === 1 ? 'is ' : 'are ') + N[1] + ' aboard. Round the clock needs four, so the skipper goes over to day trips.']
      : ['Uten deg er det ' + N[0] + ' om bord nå, og døgndrift krever minst tre. Skipperen går dagturer til flere er tilbake.', 'Without you there ' + (n === 1 ? 'is ' : 'are ') + N[1] + ' aboard now, and round the clock needs at least three. The skipper goes on day trips until more are back.']); }
  // what she may land without the owner aboard (the open group): nobody in the crew, and she goes nowhere without you
  if (S.crew.length && RIGS[q.rig]){ const acc = me => p2AsAboard(me, access), nsjo = () => { const p = q.places[0] || q.ring || S.boat.pos; try { return /^nsjo/.test(ruByc({p:{x:p.x, y:p.y}, H:S.t / 60, len:BOAT.len, gear:p2Kind(q) || q.rig}) || ''); } catch (e){ return false; } };
    if (acc(true) !== 'none' && acc(false) === 'none'){ if (plan2AccessWarn(q, false)) out.push(['Uten deg om bord kan hun bare levere torsk, hyse og sei som bifangst: i åpen gruppe må eieren være med.', 'Without you aboard she can land cod, haddock and saithe as bycatch only: in the open group the owner must be along.']); }
    else if (nsjo() && sorRoom('nsjo', quotaState(), p2AsAboard(true, sorAcc)) > 0 && p2AsAboard(false, sorAcc) === 'none') out.push(['Uten deg om bord kan hun bare levere torsk fra Nordsjøen som bifangst: der må eieren være med.', 'Without you aboard she can land cod from the North Sea as bycatch only: there the owner must be along.']);
    if (on && o.v === DRV3 && p2AsAboard(true, () => plan3Tackle(o)) === 'makrell' && p2AsAboard(false, () => plan3Tackle(o)) !== 'makrell') out.push(['Uten deg om bord fisker hun ikke makrell: makrellkvoten krever at eieren er med.', 'Without you aboard she does not fish mackerel: the mackerel quota needs the owner along.']); }
  return out;
}
function boardJoin(){
  const o = plan2Ops(), out = []; if (!o || !o.on) return out;
  // a bunk each round the clock (plan2WatchWhy): a plan under way goes on, and one started again is laid in day trips (asNow, ui/05d-plan2.js)
  if (o.v === DRV3 && o.rhythm === 'watch' && p2AsAboard(false, () => plan3Rhythm(o)) === 'watch' && p2AsAboard(true, () => plan3Rhythm(o)) !== 'watch') out.push(['Båten har ' + (VESSELS[S.boat.type].berths || 0) + ' køyer, og med deg blir dere ' + (crewAboard(null, true).length + 1) + ' om bord. Døgndriften går videre, men stopper du planen, starter den igjen med dagturer.', 'The boat has ' + (VESSELS[S.boat.type].berths || 0) + ' bunks, and with you there will be ' + (crewAboard(null, true).length + 1) + ' aboard. Round the clock goes on, but if you stop the plan, it starts again with day trips.']);
  // your own rest counts once you are aboard, as the departure asks it (plan2Go): the hours of the day that is laid, your watch round the
  // clock, or a full day's; a day not laid yet is no longer than you can keep up (planDay), and round the clock there is no shorter one
  const r = o.run, D = r && r.i < 2 && r.day, w = D ? D.home == null : p2AsAboard(true, () => p2Watch(o)), need = Math.min(100, DRP2.enMin + DRP2.enH * (w ? DRP2.watch : D ? D.home - D.t0 : DRP2.dayMax));
  if (S.energy != null && S.energy < need - 0.5) out.push(['Du har ' + Math.round(S.energy) + ' % energi. Med deg om bord venter planen til du har hvilt' + (w ? '.' : ', eller tar en kortere tur.'), 'You have ' + Math.round(S.energy) + '% energy. With you aboard the plan waits until you have rested' + (w ? '.' : ', or takes a shorter trip.')]);
  return out;
}
// v: the boat you would go to. {from, to, n}: the boat you are aboard now and what it costs her, and the same for v
function boardCost(v){ const m = vesselById(S.me), from = m && m !== v ? withVessel(m, boardLeave) : [], to = withVessel(v, boardJoin); return {from, to, n:from.length + to.length}; }
function plan2Check(o, st){
  st = st || plan2StateOf(o); const E = [], Wn = [], G = [], kind = p2Kind(o), no = gL, hp = portById(o.home), sno = p2Sno(o);
  // each reason has the place that mends it (GUI review U13): a row of the page, the Crew page, the quota, or the way to the shop or the yard
  const ER = (m, go) => { E.push(m); G.push(go || null); };
  if (!hp) ER(no('Velg hvor båten skal ligge hjemme.', 'Choose where the boat lies at home.'), 'home');
  if (!RIGS[o.rig]) ER(no('Velg hva båten skal fiske med.', 'Choose what the boat fishes with.'), 'rig');
  else if (!rigHas(o.rig)) ER(no('Båten mangler haleren til ' + rigName(o.rig).toLowerCase() + '. Den kjøpes og monteres i Butikk › Elektronikk og haler.', 'The boat has no hauler for ' + rigName(o.rig).toLowerCase() + '. Buy and fit one at Shop › Electronics and haulers.'), 'butikk');   // (the haulers are sold at the tackle shop, docs/handelssteder.md; the button went to the yard, OV5 14.12.2026)
  const F = o.places.filter(q => q.k === 'felt'), J = o.places.filter(q => q.k === 'juks');
  if (kind && !F.length) ER(no('Legg ut minst ett felt for ' + rigName(o.rig).toLowerCase() + '.', 'Put out at least one field for the ' + rigName(o.rig).toLowerCase() + '.'), 'places');
  if (!kind && !J.length) ER(no('Velg minst én juksplass.', 'Choose at least one jig place.'), 'places');
  if (o.places.length > DRP2.placesMax) ER(no('Høyst ' + DRP2.placesMax + ' plasser.', 'At most ' + DRP2.placesMax + ' places.'), 'places');
  if (sno) p2SnoCheck(o, st, ER, Wn);   // (the snow crab vessel's strings, the season and the quota, H3c)
  else if (kind){ const own = ownedUnits(kind), want = F.reduce((a, f) => a + f.n, 0), sk = p2Soak(o);
    // the buoy sets: none for a field is an error (the line would stay aboard, GUI review U9 A); fewer than the fields, a warning.
    // (the sets of the gear standing in the sea come back aboard when it is hauled, and the plan hauls before it sets)
    { const k = p2Kits(); if (F.length && k < 1){ ER(no('Hver lenke i sjøen trenger et blåsesett, og båten har ingen. Blåsesett kjøpes i utstyrsbutikken.', 'Every string in the sea needs a buoy set, and the boat has none. Buoy sets are bought at the tackle shop.'), 'butikk'); }
      else if (F.length > k) Wn.push(no('Hver lenke i sjøen trenger et blåsesett, og båten har ' + k + ' til ' + F.length + ' felt. Kjøp i utstyrsbutikken.', 'Every string in the sea needs a buoy set, and the boat has ' + k + ' for ' + F.length + ' fields. Buy them at the gear shop.')); }
    if (want > own) Wn.push(no('Feltene vil ha ' + want + ' ' + unitName(kind, want) + ', men båten eier ' + own + '. De første feltene får det som finnes.', 'The fields want ' + want + ' ' + unitName(kind, want) + ', but the boat owns ' + own + '. The first fields get what there is.'));
    // (Driftsplan 3 lays the string itself, from f.st with its middle on the fish, plan3Lay: asked from the field's fixed point it said there was no
    // room for strings that stood there, D4-1b)
    for (const [i, f] of F.entries()){ const p0 = o.v === DRV3 && f.st && f.hdg != null ? f.st : f, us = {garn:['garna', 'nets'], teine:['teinene', 'pots']}[kind] || ['stampene', 'tubs'], km = kind === 'line' ? lineKm(f.lk || 'hyse', f.n * LINE_KINDS[f.lk || 'hyse'].hooks) : f.n * GEAR[kind].km; let room = true; try { room = !!(f.hdg != null ? setGeomExact(p0, f.hdg, km) : setGeom(p0, 0, km)); } catch (e){}
      if (!room) Wn.push(no('Lenka på felt ' + (i + 1) + ' er ' + fmt(km, 1) + ' km og får ikke plass der' + (f.hdg != null ? ' i den retningen' : ' i noen retning') + (o.v === DRV3 ? '. Velg et sted lenger ut i kartplotteren.' : '. Flytt feltet lenger ut, gi lenka en annen retning i kartet, eller del ' + us[0] + ' på flere felt.'), 'The string at field ' + (i + 1) + ' is ' + fmt(km, 1) + ' km and has no room there' + (f.hdg != null ? ' on that heading' : ' in any direction') + (o.v === DRV3 ? '. Choose a place further out in the chart plotter.' : '. Move the field further out, give the string another heading in the chart, or split the ' + us[1] + ' over more fields.'))); }
    if (kind === 'line') for (const lk of p2Auto(o) ? ['auto'] : ['hyse', 'bank']){ const w = F.filter(f => (f.lk || 'hyse') === lk).reduce((a, f) => a + f.n, 0), ow = p2Units('line', lk); if (w > ow) Wn.push(no('Feltene vil ha ' + w + ' stamper ' + LINE_KINDS[lk].no.toLowerCase() + ', men båten eier ' + ow + '.', 'The fields want ' + w + ' tubs of ' + LINE_KINDS[lk].en.toLowerCase() + ', but the boat owns ' + ow + '.')); }
    for (const f of F){ if (f.soak < sk[0]) Wn.push(no('Ståtiden ' + f.soak + ' t er kort for ' + GEAR[kind].no.toLowerCase() + '.', 'A soak of ' + f.soak + ' h is short for ' + GEAR[kind].en.toLowerCase() + '.')); else if (f.soak > sk[3]) Wn.push(no('Ståtiden ' + f.soak + ' t er lang for ' + GEAR[kind].no.toLowerCase() + '. Fangsten forringes og redskapet kan gå tapt.', 'A soak of ' + f.soak + ' h is long for ' + GEAR[kind].en.toLowerCase() + '. The catch spoils and the gear can be lost.')); }
    if (kind === 'garn' && st.crewMax < 1) ER(no('Garn krever to om bord, og båten har ikke plass til flere.', 'Nets need two aboard, and the boat has no room for more.'), 'rig'); }
  // (the snow crab's fields are checked at the season's next open hour: the close season is the plan's to wait out, H3c)
  { const r = drRulesWhy({fields:F, jigs:J, rig:o.rig, jig:o.jig}, sno ? p2SnoSeason(S.t / 60, 0).openAt : S.t / 60, true); if (r) ER(gL(r.no, r.en), r.fix === 'quota' ? 'quota' : 'places'); }
  { const w = plan2AccessWarn(o, st.me.aboard); if (w) Wn.push(no(w[0], w[1])); }
  if (!st.me.aboard && !st.lag){ if (st.crewMax < 2) Wn.push(no('Båten har plass til bare én i mannskapet, så planen går bare når du er om bord.', 'The boat has room for only one crew, so the plan runs only when you are aboard.'));
    // (both named, one ashore for a while, time off or a second job: the engine waits for them, so Start is not refused as if nobody were
    // named, and the page says who is away; tilbakemelding #1500)
    else if (!st.crew.some(c => c.sk) || !st.crew.some(c => c.mate && !c.sk)){ const cw = plan2CrewWhy(o, false), sk = crewSkipper(), mt = crewMate(); if (cw && cw.k === 'off' && sk && mt && sk !== mt) Wn.push(no(cw.no, cw.en) + crewBiOff()); else ER(no('Når du ikke er om bord, må både en skipper og en styrmann være utnevnt. Gjør det under mannskapet i Om bord › Mannskap og drift.', 'When you are not aboard, both a skipper and a mate must be appointed. Do it with the crew under Aboard › Crew and plan.'), 'mannskap'); } }
  const aboard = st.crew.length + st.lag + (st.me.aboard ? 1 : 0);
  if (o.rhythm === 'watch'){ const w = plan2WatchWhy(st, aboard); if (w) ER(String(w), w.k === 'crew' ? 'mannskap' : 'rhythm'); }
  if (o.rhythm === 'multi' && !(st.bunks > 0)) ER(no('Turer over flere døgn krever køyer om bord.', 'Trips of several days need bunks aboard.'), 'rhythm');
  if (hp && !p2Watch(o) && st.crew.length && !st.homeRest) Wn.push(no('Båten har ingen køyer, og ' + hp.name + ' er en vanlig kai. Mannskapet hviler dårlig der.', 'The boat has no bunks, and ' + hp.name + ' is an ordinary quay. The crew rest poorly there.'));
  if (o.anchor && (BOAT.len || 0) < DRP.bigLen) ER(no('Bare båter fra ' + DRP.bigLen + ' m kan ligge til ankers hjemme.', 'Only boats from ' + DRP.bigLen + ' m can lie at anchor at home.'), 'home');
  if (o.land && o.land.mode === 'port' && !p2PlantOk(portById(o.land.port))) ER(no('Velg et fiskemottak å levere på' + (BOAT.cls === 'hav' ? ' som tar imot fra havbåten.' : '.'), 'Choose a fish plant to land at' + (BOAT.cls === 'hav' ? ' that takes the ocean vessel.' : '.')), 'land');
  // (the ocean vessel, H2c: the bait for a round of the fields is bought at the plant before she goes, so none aboard is no error)
  // (the hooks to change with are the player's to buy: said before a trip of weeks, not after the line is worn down)
  if (p2Auto(o) && st.auto && F.length && st.auto.hooks != null && st.auto.hooks < p2HookNeed(o)) Wn.push(no('Kroker til krokbyttet: ' + fmt(st.auto.hooks, 0) + ' om bord, og en slik tur bruker rundt ' + fmt(p2HookNeed(o), 0) + '. Kjøp i utstyrsbutikken. Når de er brukt opp og lina er slitt, går båten inn.', 'Hooks for the hook change: ' + fmt(st.auto.hooks, 0) + ' aboard, and such a trip takes about ' + fmt(p2HookNeed(o), 0) + '. Buy them in the tackle shop. When they are used up and the line is worn, she goes in.'));
  if (p2Auto(o) && st.auto && F.length && st.auto.bait < F.reduce((a, f) => a + f.n, 0) * p2AutoH().bait) Wn.push(no('Agnet i frysen (' + fmt(st.auto.bait, 0) + ' kg) rekker ikke en runde på feltene. Planen kjøper agn for turen på mottaket før den går ut.', 'The bait in the freezer (' + fmt(st.auto.bait, 0) + ' kg) is short of a round on the fields. The plan buys bait for the trip at the plant before she goes out.'));
  // Preview the same sequence as the engine, including hauls before sets.
  if (!E.length && o.places.length){
    const watch = p2Watch(o), fjord = {total:0, fits:0};
    const H = watch ? st.H : Math.max(st.H, plan2NextDep(o, st.H));
    try {
      const d = planDay(o,H,st,{fjord}), seaH = d.home - d.t0;
      if (!watch && seaH > d.dayMax + 1) Wn.push(no('Dagen blir ' + fmt(seaH, 1) + ' t med disse plassene og mottaket ' + (o.M ? fmt(dist(plan2P(o, 'M'), plan2P(o, 'H')) / NM, 0) + ' nm unna' : 'så langt unna') + '. Mannskapet blir slitne.', 'The day comes to ' + fmt(seaH, 1) + ' h with these places and the plant ' + (o.M ? fmt(dist(plan2P(o, 'M'), plan2P(o, 'H')) / NM, 0) + ' nm away' : 'so far away') + '. The crew get tired.'));
    } catch (e){}
    const {total, fits} = fjord;
    if (fits < total) Wn.push(no('Fjordgrensen gir plass til ' + fits + ' av ' + total + ' ' + unitName(kind,total) + ' på turen. Resten blir om bord.', 'The fjord limit allows ' + fits + ' of ' + total + ' ' + unitName(kind,total) + ' on this trip. The rest stay aboard.'));
  }
  if (BOAT.cls === 'hav'){ if (o.wx.wind > windLim() || o.wx.hs > seaLim()) Wn.push(no('Over ' + fmt(windLim(), 0) + ' m/s eller ' + fmt(seaLim(), 1) + ' m sjø ligger skipet bi, så den grensen gjelder.', 'Over ' + fmt(windLim(), 0) + ' m/s or ' + fmt(seaLim(), 1) + ' m of sea the ship lies to, so that limit holds.')); }
  else if (o.wx.hs > BOAT.risk[1] * 0.95) Wn.push(no('Båten tåler ikke mer enn ' + fmt(BOAT.risk[1] * 0.95, 1) + ' m sjø, så den grensen gjelder.', 'The boat takes no more than ' + fmt(BOAT.risk[1] * 0.95, 1) + ' m of sea, so that limit holds.'));
  return {ok:!E.length, errors:E, warnings:Wn, go:G};
}
