# Driftsplan 4, D4-1a (docs/planer/driftsplan-4.md, 30.12.2026): the shared harness of the measurements of the operations plan as it is:
# plandekning.py (every boat with every gear), planflaate.py (1 to 10 boats: the time away, the hard cases) and planreder.py (from one boat
# to two). It changes nothing in the game: it wraps the game's own functions from outside and counts. On D2 (driftsplan2test.py: a fixed
# date, a seeded Math.random, the game's loop held).
#   the money    every bookAll (the one place S.cash moves, 03-simulation.js), by boat and account, through the whole run: the statement
#                keeps only 250 rows (LEDGER_N). S.cash moved by anything else is an error in the books
#   the minutes  plan2Tick's own state of every minute the plan is on, the same words as plan_day from the players' games
#   the fish     what came aboard (addCatch and the crab's own way in), what was landed (sell), and what left the hold otherwise
#   the quota    at every landing: the cod landed = on the vessel quota + bycatch + the fresh-fish scheme + the caps in the south +
#                confiscated, by landConf, the game's own rule, against what quotaState() moved
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))   # tests/: _env.py, driftsplan2test.py
from driftsplan2test import D2

LAB = r"""window.LAB = (() => {
  // the gear a boat can have on the plan: what she is rigged for, with room for it and a hauler that fits her (or by hand)
  const rigsOf = t => { const V = VESSELS[t]; return Object.keys(RIGS).filter(r => (V.rigs || []).includes(r)); };
  const boats = () => Object.keys(VESSELS).filter(k => !VESSELS[k].lock);
  // the right a boat of this length sails with (LIC_OFFERS by the boat, else by the length), an ocean vessel's permit
  function right(t){
    const V = VESSELS[t]; if (V.cls === 'hav') return t === 'autoliner' ? {id:'konv', hav:true, kf:3.49, hl:'Konvensjonell havfisketillatelse'} : {id:'krab', hav:true, kf:1, hl:'Snøkrabbetillatelse'};
    const id = {u7:7, h7:8, h8:9, h9:10, h10:11, h14:15, h20:21.5}, O = LIC_OFFERS.find(o => o.ves === t) || LIC_OFFERS.find(o => V.len < id[o.id]);
    return {id:O.id, hl:O.hl, cod:O.cod, hyse:O.hyse, sei:O.sei, kpk:O.kpk};
  }
  const NAMES = ['Ole Hansen', 'Per Berg', 'Kari Nilsen', 'Jan Olsen', 'Roger Strand', 'Rune Lie'];
  // the boat bound now made into a fresh one of type t at the port: full tanks, her crew (all the bunks' hands), rested, her right (lic) or none
  function boat(t, pid, me, lic, crewN){
    const V = VESSELS[t], n = V.cls === 'hav' ? 0 : crewN == null ? V.crewMax : crewN;
    const b = S.boat, home = portById(pid);
    b.type = t; applyVessel(); b.status = 'port'; b.port = pid; b.pos = {...home.p}; b.anch = null; b.berth = 'main'; S.plan = null; S.draft = []; S.hold = []; b.fuel = BOAT.fuelCap; b.ice = BOAT.iceCap || 0; b.gear = V.cls !== 'hav';
    b.land = b.landWait = b.gop = b.fishUntil = b.shift = b.fueling = b.after = b.landQ = b.hove = b.tow = b.trip = b.byc = null; b.v = 0;
    S.lic = lic ? right(t) : null; S.quota = null; S.equip = {}; for (const k of V.std || []) S.equip[k] = true;
    S.crew = Array.from({length:n}, (_, i) => Object.assign(genCrew(), {bi:false, off:false, fatigue:10, traits:[], known:[true, true], name:NAMES[i] || 'Mann ' + i, attr:Object.assign(genCrew().attr || {}, {erf:3, sjo:3, sty:3})}));
    if (n){ setSkipper(S.crew[0].id); if (n > 1) setMate(S.crew[1].id); }
    if (me) S.me = S.cur; S.pgear = newPGear(); S.ops = null; S.jobs = [];
    if (V.cls === 'hav'){ S.lag = null; if (typeof lagOf === 'function') lagOf(); }
  }
  // the gear for a rig: as much as she has room for (gearMax), whole and baited, with the hauler where it fits
  function gear(rig, share, net){
    const V = VESSELS[S.boat.type], pg = S.pgear, G = V.gearMax || {}, f = n => Math.max(1, Math.round((n || 0) * (share || 1))); let n = 0;
    if (V.cls === 'hav'){ b0(); return n; }
    pg.kits.n = 8;
    if (rig === 'juksa'){ n = f(V.jukseMax); S.equip.jukse = n; }
    if (rig === 'line'){ n = f(G.stamp); S.equip.linehaler = true; const L = pg.lines.hyse; L.n = n; L.baited = n; L.bt = {makrell:n}; pg.bait = {makrell:60}; }
    if (rig === 'garn'){ n = f(G.garn); if (equipFits('garnhaler', S.boat.type)) S.equip.garnhaler = true; const per = Math.max(1, Math.ceil(n / Math.min(4, Math.ceil(n / 12)))); pg.nets = []; for (let i = 0, left = n; left > 0; i++){ const k = Math.min(per, left); pg.nets.push(Object.assign({id:'n' + S.cur + i, mesh:180, ty:'bunn', n:k, cond:1, max:0.95}, net || {})); left -= k; } }   // (net: another kind, {ty, mesh} of NETOPT)
    if (rig === 'kveite'){ n = f(V.jukseMax); S.equip.jukse = n; S.boat.kgear = true; }
    if (rig === 'teiner' || rig === 'kreps'){ pg.potRig = rig === 'kreps' ? 'kreps' : null; n = f(G.teine); S.equip.teinehaler = true; pg.pots.big = n; pg.bait = {makrell:n * GPRICE.potBait * 4}; }
    return n;
    function b0(){
      if (S.boat.type === 'autoliner'){ autoL(pg); careInit(pg); baitOf(pg).saury = 3000; baitOf(pg).blekksprut = 3000; pg.hooks = 30000; n = 8; }
      else { pg.pots.sno = 8000; pg.kits.n = 40; if (pg.kits.heavy !== undefined) pg.kits.heavy = 80; pg.bait = {blekksprut:8000}; n = 8000; } }
  }
  // the ring: the first water near the port the plan can be made in, 3-14 km out and on to 50 km for a boat of 15 m and more (the fjord
  // lines keep them out of the fjords), 0-60 km round the ground given for an ocean vessel; or the last reason
  // what a boat with no right to cod, haddock and saithe may land all of: the anglerfish on its own nets, the halibut on the jig, the Norway lobster
  const PLANRIG = {breiflabb:'garn', kveite:'juksa', kreps:'teiner'};
  async function plan(want, pid, c0, ocean){
    const rig = PLANRIG[want] || want;
    const c = c0 || portById(pid).p, big = VESSELS[S.boat.type].len > 14 || (rig === 'garn' && ownedUnits('garn') > 80), R = ocean ? [0, 60, 7] : big ? [3.5, 50, 3.5] : [3.5, 15, 1.5]; let why = null, tries = 0;
    await mapNeed(c, ocean ? 65 : big ? 55 : 20);
    for (let r = R[0]; r <= R[1]; r += R[2]) for (let a = 0; a < 12; a++){ const q = {x:c.x + r * Math.sin(a * 0.5236), y:c.y - r * Math.cos(a * 0.5236)};
      // (within the fjord lines at most 80 nets and 5 000 hooks: a boat with more has her ring outside them, as a player must)
      try { if (isLand(q) || depthF(q) < 25) continue; const F = fjordLimits(q); if (F && ((rig === 'garn' && ownedUnits('garn') > F.nets) || (rig === 'line' && F.hooks && ownedUnits('line') * (LINE_KINDS.hyse.hooks || 0) > F.hooks))) continue; } catch (e){ continue; }
      const o = S.ops = plan3New(q, rig, rig === 'line' ? {lk:'hyse', bait:'makrell'} : rig === 'juksa' ? {tackle:want === 'kveite' ? 'kveite' : 'mark'} : {}); o.sokSeed = 4711;
      let S3 = []; try { S3 = plan3Spots(o); } catch (e){} if (S3.length < 4){ why = plan3RingWhy(o, S3) || why; continue; }
      const e = await new Promise(res => plan3Make(o, x => res(x || null))); tries++;
      if (!e) return {q, tries, home:o.home, M:o.M, rhythm:o.rhythm, n:o.places.map(p => p.n || 0)}; why = e; S.ops = null; if (tries >= 8) break; }
    return {why:(Array.isArray(why) ? why[0] : why) || 'ingen sjø å fiske i nær mottaket', tries};
  }
  // ---- the count
  let C = null; const ORIG = {};
  const vC = id => C.v[id] || (C.v[id] = {book:{}, st:{}, fuelKr:0, liters:0, fish:0, sail:0, inn:0, land:0, conf:0, gone:0, codIn:0, trips:0, late:[], lateWx:0, lateH:0, wxH:0, wxs:{}, red:{n:0, kr:0, found:0, foundKr:0, h:0, risk:0, list:[]}, stops:[], notes:{}, hyre:0, sea:{}, rel:{}, relN:0, lost:{}, days:[], still:0, stillMin:0, empty:0, adrift:0, fuelMin:1e9, full:null});
  // a game day's line of the boat: [net kr, landed kg, let go alive kg, confiscated kg, minutes fishing, cod phase]; the phase:
  // 0 the year's ordinary quota is not taken, 1 it is taken (landed and aboard: the line the order V5 goes by) and she fishes on the 10 % of the next
  // year's, 2 that is taken too, 3 she has no right to the cod (bycatch only)
  // (the clock goes on before the minute is played, step: the first of them is minute 1, and the last of the day minute 1440. The company's
  // interest and prizes have no boat of their own and are not in a boat's day: COMMON)
  const COMMON = ['renter', 'rente', 'regnskap', 'annet'];
  const dayOf = X => { const d = Math.max(0, Math.floor((S.t - C.t0 - 1) / 1440)); while (X.days.length <= d) X.days.push([0, 0, 0, 0, 0, 0]); return X.days[d]; };
  const codPhase = H => { if (access() === 'none') return 3; const q = quotaState().torsk || 0, ab = Math.max(0, S.hold.reduce((a, x) => a + (x.sp === 'torsk' ? x.kg : 0), 0) - sorCodAboard()); return q >= codLimitNow(H) - 1 ? 2 : q + ab >= codQuotaNow(H) - 0.5 ? 1 : 0; };
  const isNet = k => (ACCT[k] || {}).s === 'in' || (ACCT[k] || {}).s === 'out';
  function count(){
    C = {t0:S.t, cash0:S.cash, booked:0, v:{}, err:[], qErr:[], cashErr:[], last:{}, dbl:[]};
    for (const v of S.fleet){ const h = vget(v, 'hold') || []; C.last[v.id] = {hold:h.reduce((a, x) => a + x.kg, 0), fuel:vget(v, 'boat').fuel, hold0:h.reduce((a, x) => a + x.kg, 0)}; vC(v.id); }
    if (ORIG.on) return; ORIG.on = true;
    const w = (k, f) => { ORIG[k] = window[k]; window[k] = f(ORIG[k]); };
    w('bookAll', f => function(parts, no, en, vid){ const c0 = S.cash, r = f.apply(this, arguments); if (C && !C.off){ C.booked += S.cash - c0; const V0 = vC(vid != null ? vid : S.cur), X = V0.book; if (parts.mannskap && /^Bestmannshyre/.test(no)) V0.hyre += Math.round(parts.mannskap); for (const k in parts){ const kr = Math.round(parts[k] || 0); if (kr){ X[k] = (X[k] || 0) + kr; if (isNet(k) && !COMMON.includes(k)) dayOf(vC(vid != null ? vid : S.cur))[0] += kr; } }
      if (Math.abs(S.cash - c0 - (r || 0)) > 0.01) C.cashErr.push(['bookAll', S.t - C.t0, S.cash - c0, r]);
      const key = S.t + '|' + (vid != null ? vid : S.cur) + '|' + no + '|' + r; C.seen = C.seenT === S.t ? C.seen : {}; C.seenT = S.t; if (r < 0 && C.seen[key]) C.dbl.push([S.t - C.t0, vid != null ? vid : S.cur, no, r]); C.seen[key] = 1; }
      return r; });
    w('addCatch', f => function(){ const h0 = holdTotal(), r = f.apply(this, arguments); if (C && !C.off){ const d = holdTotal() - h0; vC(S.cur).inn += d; C.last[S.cur].hold += d; } return r; });
    // a fish let go alive over the quota or the bycatch share (relLive, 02-species-gear.js): caught, but never aboard
    // (kg out of each layer of the sea, takeStock in 03-simulation.js: 'stock' is the one all the fish but the Greenland halibut share)
    w('takeStock', f => function(p, kg, sp, npc){ if (C && !C.off && !npc){ const s = sp && SPECIES[sp], k = s && s.nostk ? 'ingen' : s && (s.stk || s.shell) ? s.stk || 'cstk' : 'stock', X = vC(S.cur); X.sea[k] = (X.sea[k] || 0) + kg; } return f.apply(this, arguments); });
    w('relNote', f => function(sp, kg){ if (C && !C.off){ const X = vC(S.cur); X.rel[sp] = (X.rel[sp] || 0) + kg; X.relN++; dayOf(X)[2] += kg; } return f.apply(this, arguments); });
    // the ways fish leaves the hold besides the landing: over the rail, with a sea shipped, as bait. What none of them explains is an error
    const lost = (k, kg) => { if (C && !C.off && kg > 0){ const L = vC(S.cur).lost; L[k] = (L[k] || 0) + kg; } };
    w('railLost', f => function(kg){ lost('ripa', kg); return f.apply(this, arguments); });
    w('bycLost', f => function(fr, sp){ if (!sp && fr > 0 && fr < 1) lost('sjø', holdTotal() * fr / (1 - fr)); return f.apply(this, arguments); });
    w('baitFromHold', f => function(){ const g = f.apply(this, arguments); lost('agn', g); return g; });
    w('plan2Tick', f => function(o, H, s){ if (C && !C.off){ const V = vC(S.cur), X = V.st; X[s] = (X[s] || 0) + 1; if (S.t % 60 === 0) dayOf(V)[5] = codPhase(H); if (s === 'w:wx') for (const z of mySets()){ const q = o.places.find(p => p.id === z.fid); if (q && q.soak && S.t > z.tSet + q.soak * 60) V.wxs[z.id] = (V.wxs[z.id] || 0) + 1; } } return f.apply(this, arguments); });
    // the gear the weather takes (gearAdrift, 10-gear.js): how often, its worth, and how far it stood from the middle of the plan's field; and what the
    // hour's own risk adds up to (the formula of gearHour, without the dice), so that two ways to play can be compared without luck
    w('gearAdrift', f => function(s, kr){ if (C && !C.off){ const R = vC(s.vid).red, v = vesselById(s.vid), o = v && vget(v, 'ops'), q = o && (o.places || []).find(p => p.id === s.fid); R.n++; R.kr += kr; R.list.push([Math.round((S.t - C.t0) / 6) / 10, s.kind, s.n, Math.round(kr), q ? Math.round(dist(setMid(s), q) * 100) / 100 : null]); } return f.apply(this, arguments); });
    // (a radar of the company's finds it within GDRIFT.life hours: in the sea again, so its worth is taken back)
    w('gearFound', f => function(s, k){ const D = s.drift; if (C && !C.off && D){ const R = vC(s.vid).red; R.found++; R.foundKr += D.kr || 0; } return f.apply(this, arguments); });
    w('gearHour', f => function(H){ if (C && !C.off) for (const s of S.sets || []){ if (s.lost || s.hauling) continue; const m = setMid(s), R = vC(s.vid).red; R.h++;
        R.risk += ((0.0002 + 0.008 * sstep(2.5, 5, hsAt(m, H)) * (depthF(m) < 20 ? 1.3 : 0.8) * {garn:1, line:0.6, teine:0.8}[s.kind]) * (s.heavy ? 0.35 : 1) + (s.kind === 'garn' ? 0.001 * sstep(0.25, 0.45, tideRate(H)) : 0)) * ((POTS[s.pot] || {}).sno ? SNOC.lossF : 1); }
      return f.apply(this, arguments); });
    w('plan2Note', f => function(o, kind, k, no){ if (C && !C.off){ const N = vC(S.cur).notes, z = kind + ':' + (k || ''); (N[z] = N[z] || {n:0, no:String(no || '').slice(0, 220), t:S.t - C.t0}).n++; } return f.apply(this, arguments); });
    w('sell', f => function(){
      if (!C || C.off) return f.apply(this, arguments);
      const h0 = holdTotal(), n0 = S.landN || 0, H = S.t / 60, q = quotaState(), wk = weekOfH(H); if (q.ffW !== wk){ q.ffW = wk; q.ffTot = 0; q.ffCod = 0; }
      const cod = S.hold.reduce((a, x) => a + (x.sp === 'torsk' ? x.kg : 0), 0), acc = access(), L = h0 > 0 ? landConf(H, q, acc) : null, a = {torsk:q.torsk, byCod:q.byCod || 0, ffCod:q.ffCod || 0, conf:q.conf || 0};
      const r = f.apply(this, arguments); if ((S.landN || 0) === n0) return r;
      const X = vC(S.cur), z = quotaState(); X.land += h0 - holdTotal(); X.trips++; X.codIn += cod; X.conf += (z.conf || 0) - a.conf; C.last[S.cur].hold -= h0 - holdTotal(); { const D = dayOf(X); D[1] += h0 - holdTotal(); D[3] += (z.conf || 0) - a.conf; if (X.full == null && z.torsk >= codLimitNow(H) - 1) X.full = Math.floor((S.t - C.t0 - 1) / 1440); }   // (the day the cod quota with its 10 % was full)
      if (L){ const south = cod - L.codKg, sum = L.codQ + L.byCod + L.codFF + L.codConf + south, got = (z.torsk - a.torsk) + ((z.byCod || 0) - a.byCod);
        if (Math.abs(sum - cod) > 0.5) C.qErr.push(['sum', S.cur, S.t - C.t0, Math.round(sum), Math.round(cod)]);
        if (Math.abs(got - L.codQ - L.byCod) > 0.5) C.qErr.push(['kvote', S.cur, S.t - C.t0, Math.round(got), Math.round(L.codQ + L.byCod)]);
        X.q = {torsk:(X.q ? X.q.torsk : 0) + L.codQ, by:(X.q ? X.q.by : 0) + L.byCod, ff:(X.q ? X.q.ff : 0) + L.codFF, conf:(X.q ? X.q.conf : 0) + L.codConf, sor:(X.q ? X.q.sor : 0) + south}; }
      return r; });
    // a haul begun: the hours the gear stood over the plan's soak for its field
    w('startHaul', f => function(sid){ const r = f.apply(this, arguments), o = S.ops, g = S.boat.gop; if (C && !C.off && !r && g && o && o.places){ const s = S.sets.find(x => x.id === sid), q = s && o.places.find(p => p.id === s.fid); if (q && q.soak){ const X = vC(S.cur), l = Math.round((g.soak - q.soak) * 10) / 10; X.late.push(l); if (l > 3){ const wx = Math.min(l, (X.wxs[sid] || 0) / 60); X.lateH += l; X.wxH += wx; if (l - wx <= 3) X.lateWx++; } } } return r; });
    w('step', f => function(){ const r = f.apply(this, arguments); if (C && !C.off) minute(); return r; });
  }
  function minute(){
    for (const v of S.fleet){ const b = vget(v, 'boat'), h = (vget(v, 'hold') || []).reduce((a, x) => a + x.kg, 0), X = vC(v.id), L = C.last[v.id] || (C.last[v.id] = {hold:h, fuel:b.fuel, hold0:h});
      if (b.status === 'fishing'){ X.fish++; dayOf(X)[4]++; }
      // work with no progress: gear in hand and neither the gear, the hold nor the fish on deck changed (the longest spell, and the minutes past an hour)
      const g = b.gop, sig = g ? g.sid + '|' + g.done + '|' + (g.prog || 0).toFixed(5) + '|' + h.toFixed(2) + '|' + (vget(v, 'hold') || []).reduce((a, x) => a + (x.gut ? x.kg : 0) + (x.iced ? x.kg : 0), 0).toFixed(2) : null;
      if (sig && sig === L.sig){ L.still = (L.still || 0) + 1; if (L.still > X.still) X.still = L.still; if (L.still > 60) X.stillMin++; } else { L.still = 0; L.sig = sig; }
      if (b.fuel < X.fuelMin) X.fuelMin = b.fuel; if (b.fuel <= 0.01) X.empty++; if (b.status === 'adrift') X.adrift++;
       if (b.status === 'sailing') X.sail++;
      if (b.fuel < L.fuel) X.liters += L.fuel - b.fuel; L.fuel = b.fuel;
      const d = L.hold - h; if (Math.abs(d) > 1e-6){ X.gone += d; L.hold = h; }
      const o = vget(v, 'ops'); if (o && o.stop && L.stop !== o.stop.k){ L.stop = o.stop.k; X.stops.push([Math.round((S.t - C.t0) / 6) / 10, o.stop.k, String(o.stop.no || '').slice(0, 160)]); } if (o && !o.stop) L.stop = null; }
  }
  const TAXK = ['skatt', 'skattekonto', 'spare', 'laan', 'avdrag', 'baat'];
  // the answer for one boat: per game day, kroner before tax and moves between the accounts
  function answer(id, days){
    const X = vC(id), v = vesselById(id), h = (vget(v, 'hold') || []).reduce((a, x) => a + x.kg, 0), L = C.last[id], b = X.book, net = Object.keys(b).filter(isNet).reduce((a, k) => a + b[k], 0);
    const st = {}; for (const k in X.st) st[k] = Math.round(X.st[k] / 6) / 10; const late = X.late.filter(x => x > 3); const o = vget(v, 'ops') || {}, mine = (S.sets || []).filter(s => s.vid === id), over = mine.filter(s => !s.lost).map(s => { const q = (o.places || []).find(p => p.id === s.fid); return q && q.soak ? [Math.round((S.t - s.tSet) / 6 - q.soak * 10) / 10, Math.round((X.wxs[s.id] || 0) / 60)] : [0, 0]; }).filter(x => x[0] > 3);   // (hours over the soak at the end, and how many of them she lay waiting for the weather)
    return {net:Math.round(net), perDay:Math.round(net / days), book:b, landed:Math.round(X.land), conf:Math.round(X.conf), trips:X.trips, fishH:Math.round(X.fish / 6) / 10, sailH:Math.round(X.sail / 6) / 10, liters:Math.round(X.liters),
      hauls:X.late.length, late:late.length, lateWx:X.lateWx, lateH:Math.round(X.lateH), wxH:Math.round(X.wxH), over, drift:mine.filter(s => s.lost && s.drift).length, driftKr:Math.round(mine.reduce((a, s) => a + (s.lost && s.drift ? s.drift.kr || 0 : 0), 0)), red:{...X.red, kr:Math.round(X.red.kr), foundKr:Math.round(X.red.foundKr), risk:Math.round(X.red.risk * 1e5) / 1e5}, lateMax:late.length ? Math.max(...late) : 0, state:st, stops:X.stops, notes:X.notes, fishErr:Math.round((L.hold0 + X.inn - X.land - X.gone - h) * 100) / 100, gone:Math.round(X.gone * 10) / 10, lost:X.lost, odd:Math.round((X.gone - Object.values(X.lost).reduce((a, x) => a + x, 0)) * 10) / 10, q:X.q || null,
      inn:Math.round(X.inn), sea:X.sea, hyre:X.hyre, rel:X.rel, relKg:Math.round(Object.values(X.rel).reduce((a, x) => a + x, 0)), relN:X.relN, hold0:Math.round(L.hold0), hold1:Math.round(h), stillH:Math.round(X.still / 6) / 10, stillSum:Math.round(X.stillMin / 6) / 10, empty:X.empty, adrift:X.adrift, fuelMin:Math.round(X.fuelMin), full:X.full, dag:X.days.map(d => d.map(Math.round)),
      gear:(vget(v, 'sets') || (S.sets || []).filter(s => s.vid === id)).length, on:!!(vget(v, 'ops') || {}).on};
  }
  const books = () => ({cash:Math.round((S.cash - C.cash0 - C.booked) * 100) / 100, cashErr:C.cashErr.slice(0, 5), qErr:C.qErr.slice(0, 8), dbl:C.dbl.slice(0, 8)});
  // play n minutes, 'open' (the page let go every ten minutes) or 'closed' (playMinutes as catchUp plays them, a night at a time)
  const NAT = window.NATRND || (window.NATRND = Math.random);
  async function play(n, mode, seed, chunk){
    let s = (seed || 1) >>> 0; const RNG = () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
    const T1 = S.t + n; let idle = 0; const free = async ms => { Math.random = NAT; await new Promise(r => setTimeout(r, ms)); Math.random = RNG; };
    Math.random = RNG; const w0 = performance.now(); let busy = 0;
    try { while (S.t < T1 && idle < 400){ const t0 = S.t, p0 = performance.now(); DYN.on = false;
        if (mode === 'closed'){ playMinutes(Math.min(chunk || 2880, T1 - S.t), true, 250); CATCH_LEFT = 0; } else for (let i = 0; i < 10 && S.t < T1 && simAreaReady() && !(sailWaiting() || drWaiting() || styrWaiting()); i++) step();   // (a way being found is waited for: in the game a minute is ten real seconds, here ten go in a few milliseconds)
        busy += performance.now() - p0; if (S.t === t0){ idle++; await free(25); } else { idle = 0; await free(0); } } }
    finally { Math.random = NAT; }
    return {ms:Math.round(performance.now() - w0), busy:Math.round(busy), left:T1 - S.t};
  }
  // S put back as it was at the start, as a save is loaded: nothing of the run before is in the next (tests/fangstlik.py, fresh)
  let SNAP = null;
  function fresh(seed, t){
    D2.reset(seed); Math.random = NAT;
    if (!SNAP){ storeVessel(curVessel()); SNAP = JSON.stringify(S); }
    else { const S0 = JSON.parse(SNAP); for (const k of Object.keys(S)) if (!(k in S0)) delete S[k]; Object.assign(S, S0); bindVessel(curVessel()); applyVessel(); }
    // what the game keeps of the fleet's pressure on the cod for an hour is worked out with the boat's own quota (trkMonth, 03g-trykk.js): the last
    // run's lay there still, and a run gave up to 0.6 % more or less by what was played before it in the page (31.12.2026)
    TRKM.clear(); LOKC.clear(); DENT.H = NaN;
    DRBUSY.clear(); DRBUSY_T.clear(); SAIL_RP.wait = 0; S.lang = S.settings.lang = 'no'; S.stock = initStock(); S.me = 'ashore'; achState().seed = 7;   // (the badges' own seed draws who falls overboard: the same in every run)
    if (t != null) S.t = t; S.cash = 3e6;
  }
  const plantAt = (la, lo, t) => { const c = P(la, lo); return PORTS.filter(q => (q.mottak || q.havOnly) && !portWhy(q, t)).sort((a, b) => dist(a.p, c) - dist(b.p, c))[0]; };
  const seedRnd = sd => { let s = sd >>> 0; Math.random = () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; };
  // one boat with one gear at one place for `days` game days, from the plan made in port to the answer
  // the save at the start, a number for each field (the hired hands, the gear and the plan are in it): the same for two seeds, or luck is not all that differs
  // (not the log, what was last said aboard, the count of saves, the badges had already (the first run on a page gets three for the boat, the crew and the gear), the clock of the machine or the places' names, which plan2Sid makes of it; the plan field by field; a field with nothing in it is the same as no field: bindVessel makes them all from the second run on a page)
  const mark = () => { const O = {}, put = (k, v) => { if (v == null || (Array.isArray(v) && !v.length)) return; let h = 0; for (const c of (JSON.stringify(v) || '').replace(/p[0-9a-z]{5,8}(?=["|:])/g, 'p')) h = Math.imul(h, 31) + c.charCodeAt(0) | 0; O[k] = h; };
    for (const k in S) if (k === 'ops') for (const q in S.ops) put('ops.' + q, S.ops[q]); else if (!['log', 'lastReal', 'psayLast', 'seq'].includes(k)) put(k, k === 'ach' && S.ach ? S.ach.seed : S[k]); return O; };
  // (the seed is the luck of the run alone. The hands are the same ones in every run, J.mann: drawn with the seed, two runs differed in the
  // hands' skill, endurance and share too; found by Codex 31.12.2026)
  async function job(J){
    const w0 = performance.now(), hav = VESSELS[J.t].cls === 'hav'; fresh(J.seed || 1, J.date ? Math.round((Date.UTC(...J.date) - EPOCH) / 6e4) : null);
    const M = plantAt(J.la, J.lo, J.t); seedRnd(J.mann || 5); S.home = M.id; boat(J.t, M.id, !!J.me, J.lic !== false && !(J.me && VESSELS[J.t].len < 11), J.crew); if (!J.me) S.me = 'ashore'; const n = gear(J.rig === 'breiflabb' ? 'garn' : J.rig, J.share, J.rig === 'breiflabb' ? {ty:'breiflabb', mesh:360} : null); Math.random = NAT;
    S.energy = 100; const c = J.gla != null ? P(J.gla, J.glo) : null, pl = await plan(J.rig, M.id, c, hav); if (pl.why || !S.ops) return {M:M.name, n, why:pl.why || '?'};
    plan2Start(S.ops); const start = mark(); count(); const T = await play(J.days * 1440, J.mode || 'closed', J.seed || 1); C.off = true;
    const legs = Object.entries(S.ops.legs || {}); if (T.left === 0 && (vC(S.cur).st['w:route'] || 0) > 300) console.error('w:route', J.t, J.rig, legs.filter(x => x[1].none).length + '/' + legs.length);
    return Object.assign({M:M.name, n, start, rhythm:pl.rhythm, none:legs.filter(x => x[1].none).map(x => x[0]).slice(0, 4), tries:pl.tries, ms:T.ms, busy:T.busy, left:T.left, wall:Math.round(performance.now() - w0), books:books()}, answer(S.cur, J.days));
  }
  // ---- a company of several boats: [{t, rig, la, lo, lic, me, crew, share}], each at the plant nearest her point with her own gear, plan
  // and right; followed one after the other as a player goes through them to make their plans (vfollow, ui/phone/14-act.js)
  const follow = id => { storeVessel(curVessel()); bindVessel(vesselById(id)); };
  async function fleet(L, seed, t){
    fresh(seed, t); const out = [], used = {};
    for (let i = 0; i < L.length; i++){ const J = L[i], c = P(J.la, J.lo), near = PORTS.filter(q => q.mottak && !portWhy(q, J.t)).sort((a, b) => dist(a.p, c) - dist(b.p, c)); let M = J.same ? near[0] : near.find(q => !used[q.id]) || near[0]; used[M.id] = 1;
      if (i){ const v = newVesselObj(J.t, M.id, null); follow(v.id); }
      seedRnd((J.mann || 5) + 100 * i); boat(J.t, M.id, !!J.me, J.lic !== false, J.crew); gear(J.rig, J.share); Math.random = NAT;
      if (J.me) S.me = S.cur; S.boatName = 'Båt ' + (i + 1); let pl = J.noplan ? {} : await plan(J.rig, M.id, null, false);
      // (a plant with no ground a boat can have within reach: the next one, as a player would)
      for (const q of near){ if (!pl.why || J.noplan) break; if (used[q.id]) continue; used[q.id] = 1; S.boat.port = q.id; S.boat.pos = {...q.p}; pl = await plan(J.rig, q.id, null, false); M = q; } if (S.ops && !J.noplan) plan2Start(S.ops); out.push({id:S.cur, M:M.id, why:pl.why || null}); }
    if (!L.some(J => J.me)) S.me = 'ashore'; follow(S.fleet[0].id); return out;
  }
  // the whole company's answer: the boats one by one and the books
  const all = days => ({v:S.fleet.map(v => Object.assign({id:v.id, t:vget(v, 'boat').type, rig:vget(v, 'boat').rig, status:vget(v, 'boat').status, wait:(((vget(v, 'ops') || {}).run || {}).wait || {}).k || null}, answer(v.id, days))), cash:Math.round(S.cash), books:books()});
  return {NAT, fresh, plantAt, seedRnd, job, follow, fleet, all, rigsOf, boats, right, boat, gear, plan, count, answer, books, play, off:v => { if (C) C.off = v; }, get C(){ return C; }};
})();"""

FLAGS = ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']

async def page(p, errs, boot):
    """A browser and a page with the game started, the harness in and the crew's private life off (its days off are chance, not the plan's)."""
    b = await p.chromium.launch(args=FLAGS); pg = await (await b.new_context(viewport={'width': 1000, 'height': 760})).new_page()
    # (after a reload with labhold set, the game's own tick is not started: the state is read as it was saved, then played by the harness)
    await pg.add_init_script("if (sessionStorage.getItem('labhold')){ const si = window.setInterval; window.setInterval = (f, t, ...a) => f && f.name === 'tick' && t === 200 ? 0 : si(f, t, ...a); }")
    pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.on('console', lambda m: errs.append('konsoll: ' + m.text[:300]) if m.type == 'error' and 'supabase' not in m.text and 'ERR_FAILED' not in m.text else None)
    await boot(pg); pg.set_default_timeout(900000)
    await inject(pg); return b, pg

async def inject(pg):
    """The harness into the page (again after a reload), the game's own loop held."""
    # (a build with only Senja has no way outside it: every plan there stood «Finner veien …», 31.12.2026)
    if await pg.evaluate("MAPD.packs.filter(k => k.kind === 'sim').length") < 100: raise SystemExit('Bygget har ikke hele kysten (KYST_DIST): python3 tools/map/release.py, tools/map/game.py og node build.mjs')
    await pg.evaluate(D2); await pg.evaluate(LAB); await pg.evaluate("lifeDay = () => {}; lifeInjury = () => {}; window.confirm = () => true;")
