// You aboard an open boat on the plan (no bunks), lying at a quay with no rest for you: in shelter from the weather at a small harbour, at
// a home quay with no bed (Driftsplan 4 D4-1b no. 2, measured 30.12.2026: four of eighteen weeks
// with the trebåt stood still like this, one of them ten days with fish aboard and the nets 178 hours over time). The hours of rest came
// out as 0 where there is no rest to be had, so the departure was put off half an hour at a time for good, and the way home (plan2WxHome)
// is not for a boat in port. Now she goes to the nearest bed: your naust or a rorbu (Jonas 21.12.2026 and 26.12.2026: «Nærmeste rorbu»).
export default function (t){
  const K = t.K; K.set('S', K.newState()); const S = K.get('S'), b = S.boat, KM = K.get('DRP2').bedKm || 60;
  const keep = {}; for (const n of ['drLeg', 'drFetch', 'depart', 'mapReadyAt', 'plan2JobsHold', 'mapNeed', 'hsAt', 'plan2NewDay', 'startLanding']) keep[n] = K.get(n);
  // (the rorbuer's shores are found from the map's blocks, which are not in here: every one found, or none)
  const RR = K.get('RORBUER'), site0 = RR.map(R => R.site), beds = on => RR.forEach(R => { R.site = on ? {o:[R.cand.x * 1000, R.cand.y * 1000], u:[1, 0]} : null; }), MD = K.get('MAPD'), man0 = MD.man;
  try {
    S.lang = 'no'; S.me = S.cur; S.tut = 0; b.type = 'trebat'; K.applyVessel(); S.crew = [];
    let fetched = [], sea = 0.5, laid = 0;
    K.set('mapReadyAt', () => true); MD.man = man0 || {tile:8, block:8}; beds(true); K.set('hsAt', () => sea); K.set('plan2NewDay', () => { laid++; });
    K.set('drFetch', (o, pairs) => { fetched = fetched.concat(pairs); }); K.set('drLeg', (o, a, ap, p) => ({w:[[(a.x + p.x) / 2, (a.y + p.y) / 2]], h:2, d:K.kmTrue(a, p)}));
    K.set('depart', () => { b.status = 'sailing'; b.port = null; return true; });
    // an ordinary harbour with a rorbu within the reach, and your home far away: south, middle and north
    const lie = (pid, home, en, money) => { const p = K.portById(pid); S.home = home; S.rest = null; S.sleep = null; S.energy = en; S.cash = money; sea = 0.5; fetched = [];
      b.status = 'port'; b.port = pid; b.pos = {x:p.p.x, y:p.p.y}; b.anch = null; b.gop = null; S.plan = null;
      S.ops = K.plan2New({v:K.get('DRV3'), home:pid, rig:'juksa', jig:true, places:[{id:'a', k:'juks', x:p.p.x + 3, y:p.p.y}], dep:5, wx:{wind:99, hs:2.4}, land:{mode:'near', port:null, when:'trip'}});
      const o = K.plan2Ops(); o.made = {key:K.plan2Key(o)}; o.on = true; o.held = null; o.hold = 0; o.run = {day:null, i:0, trip:null, wait:null, replan:true}; return o; };
    const nearR = pid => K.rorbuNear(K.portById(pid).p, KM).filter(e => K.siteFits(b.type, e.R.id))[0], end = () => S.plan && S.plan.wps[S.plan.wps.length - 1];
    const PL = K.PORTS.filter(q => !q.rorbu && q.mottak && nearR(q.id) && nearR(q.id).d > 0.5).sort((a, q) => a.p.y - q.p.y), pick = [PL[2], PL[PL.length >> 1], PL[PL.length - 3]];
    t.ok(pick.length === 3 && pick[2].p.y - pick[0].p.y > 800, 'tre havner spredt langs kysten: ' + pick.map(q => q.name).join(', '));
    for (const q of pick){
      const far = pick.find(z => z !== q).id, H = S.t / 60;
      // 1. the day is made again (she came in from the weather), 10 % energy: before, half an hour at a time for good
      let o = lie(q.id, far, 10, 50000); K.plan2Boundary(o, H); const R = nearR(q.id).R;
      t.ok(end() && end().port === R.id && S.plan.ops && S.plan.returning && b.status === 'sailing', q.name + ': ingen seng ved kaia, hun går til nærmeste rorbu (' + R.name + ')', {end:end() && end().port, wait:o.run.wait && o.run.wait.no});
      t.ok(o.run.wait && o.run.wait.k === 'mehome' && o.run.wait.no.includes(R.name) && /150 kr/.test(o.run.wait.no.replace(/\s/g, ' ')) && !/Mannskapet hviler/.test(o.run.wait.no), q.name + ': planen sier hvor hun går, hva natta koster og hvorfor', o.run.wait && o.run.wait.no);
      t.ok(o.run.replan && o.run.day === null, q.name + ': dagen legges på nytt derfra');
      // 2. a save that already stood like this: the wait is over within half an hour, and she goes
      o = lie(q.id, far, 0, 50000); o.run.wait = {k:'dep', t:S.t, no:'Mannskapet hviler. Neste tur går …', en:'', until:H + 0.5}; o.hold = H + 0.5; S.t += 31; K.plan2Step(S.t / 60);
      t.ok(end() && end().port === R.id, q.name + ': en lagring som alt står slik, kommer seg løs av seg selv', {end:end() && end().port, wait:o.run.wait && o.run.wait.no});
      // 3. the departure's own check, the day laid (a home quay with no bed)
      o = lie(q.id, far, 20, 50000); o.run = {day:{t0:S.t / 60, end:S.t / 60 + 12, home:S.t / 60 + 12, steps:[{k:'ut'}, {k:'juks', pid:'a', h:6}, {k:'hjem'}]}, i:1, trip:null, wait:null, t0:S.t / 60}; K.plan2Go(o, S.t / 60, 1);
      t.ok(end() && end().port === R.id, q.name + ': dagen krever mer energi enn du har, og kaia gir ingen hvile: samme vei', {end:end() && end().port, wait:o.run.wait && o.run.wait.no});
    }
    const q = pick[1], H = () => S.t / 60, far = pick[0].id;
    // 4. your naust nearer than any rorbu: there, for nothing
    { const o = lie(q.id, far, 10, 50000), N = K.PORTS.filter(z => !z.rorbu && z.id !== q.id).map(z => ({z, d:K.kmTrue(z.p, q.p)})).sort((a, c) => a.d - c.d)[0]; S.home = N.z.id; beds(false); K.plan2Boundary(o, H());
      t.ok(N.d <= KM && end() && end().port === N.z.id && /hviler der/.test(o.run.wait.no), 'naustet ditt når ingen rorbu tar båten: ' + N.z.name + ', ' + N.d.toFixed(0) + ' km', o.run.wait && o.run.wait.no); beds(true); }
    // 5. no money: the same bed, and the night is on credit (Jonas 26.12.2026 and 31.12.2026; until then she lay there and the plan waited for
    // the money); the same words but for that
    { let o = lie(q.id, far, 10, 5000); K.plan2Boundary(o, H()); const rich = end() && end().port, no1 = o.run.wait.no; o = lie(q.id, far, 10, 0); K.plan2Boundary(o, H());
      t.ok(K.isRorbu(rich) && end() && end().port === rich && o.run.wait.k === 'mehome' && o.run.wait.no.replace(', på kreditt', '') === no1 && o.run.wait.no !== no1, 'uten penger og naustet langt unna: samme rorbu, på kreditt', o.run.wait.no); }
    // no rorbu takes the boat and the naust is far off: she lies there, and the plan says what is missing
    { const o = lie(q.id, far, 10, 0); beds(false); K.plan2Boundary(o, H()); t.ok(!S.plan && o.run.wait.k === 'energy' && /ingen rorbu i nærheten/.test(o.run.wait.no) && o.hold > H() + 0.9, 'ingen seng å få: hun blir liggende, og planen sier hvorfor', o.run.wait.no); beds(true); }
    // 5b. no money, but fish aboard: landed first, at the plan's plant or where she lies, so the bed can be paid (a beginner without a krone
    // lay there for good with the catch in the hold)
    { const Q = K.PORTS.filter(z => !z.rorbu && !z.mottak && !z.havOnly && K.rorbuNear(z.p, 30).length).sort((a, c) => K.kmTrue(a.p, q.p) - K.kmTrue(c.p, q.p))[0], M = q; let o = lie(Q.id, far, 10, 0); o.M = M.id; S.hold = [{sp:'torsk', kg:80, t:S.t}]; let landed = 0; K.set('startLanding', () => { landed++; return true; });
      K.plan2Boundary(o, H()); t.ok(end() && end().port === M.id && /leverer fisken først/.test(o.run.wait.no), 'uten penger, med fisk om bord: hun går til mottaket og leverer først', o.run.wait && o.run.wait.no);
      o = lie(q.id, far, 10, 0); o.M = q.id; K.plan2Boundary(o, H()); t.ok(!S.plan && landed === 1 && /Leverer fisken her først/.test(o.run.wait.no) && o.run.replan, 'ligger hun ved et mottak, leverer hun der', o.run.wait && o.run.wait.no);
      // (Codex on #1186: the money for the bed, but an empty tank and not the fuel there: the fish aboard is what pays for the way)
      for (const pump of [true, false]){ const qq = K.portById(q.id), had = qq.fuel; qq.fuel = pump; o = lie(q.id, far, 10, 150); o.M = q.id; b.fuel = 0; landed = 0; S.hold = [{sp:'torsk', kg:80, t:S.t}]; K.plan2Boundary(o, H()); const no = o.run.wait && o.run.wait.no;
        t.ok(!S.plan && landed === 1 && o.run.replan && /Leverer fisken her først/.test(no) && /tanken/.test(no) && !/har ikke 150/.test(no), 'penger til senga, men ikke til drivstoffet dit: fisken leveres først' + (pump ? '' : ' (uten pumpe ved kaia)'), no); qq.fuel = had; }
      o = lie(Q.id, far, 10, 150); o.M = M.id; b.fuel = 5; { const pt = K.portById(Q.id), had = pt.fuel; pt.fuel = false; const lph = K.plan2BedKm(0) / b.fuel; b.fuel = K.kmTrue(Q.p, M.p) * 1.45 / lph; const B = K.plan2Bed(o); K.plan2Boundary(o, H());
        t.ok(B.to || (B.dry && end() && end().port === M.id && /leverer fisken først/.test(o.run.wait.no) && /tanken/.test(o.run.wait.no)), 'tanken rekker til mottaket, men ikke til en seng: dit først', {to:B.to && B.to.id, dry:B.dry, no:o.run.wait && o.run.wait.no}); pt.fuel = had; }
      b.fuel = K.get('BOAT').fuelCap;
      K.set('startLanding', keep.startLanding); S.hold = []; }
    // 5c. no money, no fish, no rorbu that takes her, and the naust 60 km off or more: there, when the tank takes her, else not
    { beds(false); let o = lie(q.id, q.id, 10, 0); const N = K.PORTS.filter(z => !z.rorbu).map(z => ({z, d:K.kmTrue(z.p, q.p)})).filter(z => z.d > 90 && z.d < 130)[0]; S.home = N.z.id; o.home = far; b.fuel = K.get('BOAT').fuelCap; K.plan2Boundary(o, H()); const full = end() && end().port;
      o = lie(q.id, q.id, 10, 0); S.home = N.z.id; o.home = far; b.fuel = 0; const pt = K.portById(q.id), had = pt.fuel; pt.fuel = false; K.plan2Boundary(o, H()); t.ok(full === N.z.id && !S.plan && o.run.wait.k === 'energy', 'uten penger: naustet ' + N.d.toFixed(0) + ' km unna når tanken holder, ellers venter hun', [full, N.z.id, o.run.wait && o.run.wait.no]);
      // (with a pump where she lies the fuel there is on credit, Jonas 31.12.2026: 3 L in the tank, and she waits no longer; what the way takes, not a full tank)
      pt.fuel = true; o = lie(q.id, q.id, 10, 0); S.home = N.z.id; o.home = far; b.fuel = 3; b.fueling = b.shift = b.after = null; const dep = K.get('depart'); K.set('depart', () => { if (!K.portBusy(b)) return dep(); S.plan.depAt = S.t + 1; return false; }); K.plan2Boundary(o, H()); for (let n = 0; n < 600 && (b.shift || b.fueling); n++){ S.t++; K.quayMinute(); } const v = K.get('BOAT').vmax, km = b.fuel / K.fuelLph(v, 6) * v * K.get('NM'); K.set('depart', dep);
      t.ok(end() && end().port === N.z.id && km >= N.d * 1.2 && S.cash < 0 && Math.abs(S.cash + (b.fuel - 3) * K.fuelPrice(H(), q.id)) < 3, '3 liter og pumpe ved kaia: drivstoff på kreditt, og hun går til naustet ' + N.d.toFixed(0) + ' km unna', [end() && end().port, km, b.fuel, S.cash]); pt.fuel = had; b.fueling = b.shift = b.after = null;
      b.fuel = K.get('BOAT').fuelCap; beds(true); }
    // 5c2. little money (Codex' review of #1186): the pump leaves the price of the bed, with the real bunkering at the quay, and she is never
    // sent out on a tank that does not take her there, however near it is
    { const pt = K.portById(q.id), f0 = pt.fuel, i0 = pt.ice, dep = K.get('depart'), cap = K.get('BOAT').fuelCap; pt.ice = false;
      K.set('depart', () => { if (K.portBusy(b)){ S.plan.depAt = S.t + 1; return false; } b.status = 'sailing'; b.port = null; return true; });
      const run = (money, fuel, sells) => { pt.fuel = sells; const o = lie(q.id, far, 10, money); b.gear = true; b.fuel = fuel; b.fueling = null; b.shift = null; b.after = null; K.plan2Boundary(o, H()); const g = end() && end().port; let n = 0; for (; n < 600 && (b.shift || b.fueling); n++){ S.t++; K.quayMinute(); K.plan2Step(H()); } const x = {g, bed:!!g && K.isRorbu(g), cash:S.cash, fuel:b.fuel, no:o.run.wait && o.run.wait.no}; b.fueling = null; b.shift = null; b.after = null; return x; };
      const a = run(200, cap - 20, true); t.ok(a.bed && a.cash >= 150 && a.cash < 165 && a.fuel > cap - 20, '200 kr og 20 liter ledig på tanken: hun fyller for det som er over, og har til rorbua', a);
      const c = run(500, 0.2, true); t.ok(c.bed && c.cash >= 150 && c.cash < 165 && c.fuel > 20, '500 kr og tom tank: hun fyller for 350 kr og går', c);
      const d = run(5000, 0.2, true); t.ok(d.bed && d.fuel > cap - 0.6, 'penger nok: full tank som før', d);
      const e = run(5000, 0.2, false); t.ok(!e.g && /tanken holder ikke/.test(e.no), 'tom tank der det ikke selges drivstoff: hun blir liggende, og planen sier det', e);
      const N = K.PORTS.filter(z => !z.rorbu && z.id !== q.id).map(z => ({z, d:K.kmTrue(z.p, q.p)})).filter(z => z.d > 5 && z.d < 55).sort((x, y) => x.d - y.d)[0], home = fuel => { pt.fuel = false; const o = lie(q.id, N.z.id, 10, 0); o.home = N.z.id; b.fuel = fuel; K.plan2Boundary(o, H()); return {g:end() && end().port, no:o.run.wait && o.run.wait.no}; };
      beds(false); const u = home(0.2), v = home(cap); beds(true); t.ok(!u.g && /tanken holder ikke/.test(u.no) && v.g === N.z.id, 'uten penger, naustet ' + N.d.toFixed(0) + ' km unna: hjem med full tank, aldri ut med tom', [u, v]);
      // (the whole of it in one, Codex' fourth review: the fish that is to pay for the bed is landed, and the pump leaves the price of the
      // night then too, before there is a way to a bed to leave it for)
      const chain = (paid, fuel, money = 0) => { pt.fuel = true; const o = lie(q.id, far, 10, money); o.M = q.id; b.gear = true; b.fuel = fuel; b.fueling = null; b.shift = null; b.after = null; S.hold = [{sp:'torsk', kg:80, t:S.t}]; globalThis.sell = () => { S.hold = []; S.cash += paid; }; let ls = 0; K.set('startLanding', () => { ls++; b.land = {pid:q.id, kg:80, ops:true, until:S.t + 20}; return true; });
        K.plan2Boundary(o, H()); let n = 0; for (; n < 900 && !(b.status === 'sailing'); n++){ S.t++; if (b.land && S.t >= b.land.until) K.finishLanding(); K.quayMinute(); K.plan2Step(H()); } const g = end() && end().port, x = {ls, g, bed:!!g && K.isRorbu(g), cash:Math.round(S.cash), fuel:Math.round(b.fuel), n, no:o.run && o.run.wait && o.run.wait.no}; b.fueling = null; b.shift = null; b.after = null; b.land = null; S.hold = []; return x; };
      const l1 = chain(500, 0.2); t.ok(l1.ls === 1 && l1.bed && l1.cash >= 150 && l1.cash < 165 && l1.fuel > 20, 'levert for 500 kr med tom tank: pumpa lar natta stå igjen, og hun går til rorbua', l1);
      const l2 = chain(500, 0.2, 150); t.ok(l2.ls === 1 && l2.bed && l2.cash >= 150 && l2.cash < 165, '150 kr og tom tank, så 500 kr for fisken: samme vei', l2);
      const l3 = chain(9000, 0.2); t.ok(l3.ls === 1 && l3.bed && l3.fuel > cap - 1.6, 'godt betalt: full tank med en gang, som før', l3);
      delete globalThis.sell; K.set('startLanding', keep.startLanding);
      pt.fuel = f0; pt.ice = i0; b.fuel = cap; K.set('depart', dep); }
    // 5d. the map's index not in yet (a game just opened, the other unit tests): no rorbu can be judged, and nothing falls over
    { const o = lie(q.id, far, 10, 50000), m = MD.man; MD.man = null; let err = null; try { K.plan2Boundary(o, H()); } catch (e){ err = String(e); } MD.man = m; t.ok(!err && !S.plan && o.run.wait, 'kartets innhold ikke hentet ennå: hun venter, og ingenting faller', err || (o.run.wait && o.run.wait.no)); }
    // 6. the weather on the way over her limit: she waits for it, and says it is the way to the bed that holds her
    { const o = lie(q.id, far, 10, 50000); sea = 3; K.plan2Boundary(o, H()); t.ok(!S.plan && o.run.wait.k === 'wx' && /nærmeste sted er/.test(o.run.wait.no) && o.run.replan, 'for høy sjø på veien dit: hun venter på været', o.run.wait.no);
      sea = 0.5; S.t = o.hold * 60 + 1; K.plan2Step(H()); t.ok(end() && K.isRorbu(end().port), 'været slipper: hun går', end() && end().port); }
    // 7. the way not known yet: fetched first; none found: the next nearest
    { const o = lie(q.id, far, 10, 50000), leg = K.get('drLeg'); K.set('drLeg', () => null); K.plan2Boundary(o, H()); const R1 = fetched[0] && fetched[0].bp;
      t.ok(!S.plan && o.run.wait.k === 'route' && fetched.length === 1 && fetched[0].ap === q.id && K.isRorbu(R1), 'veien dit hentes først', o.run.wait.no);
      K.drLegPut(o, K.drLK(fetched[0].a, q.id, fetched[0].b, R1), null, fetched[0].a, fetched[0].b); K.set('drLeg', leg); S.t += 11; K.plan2Step(H());
      t.ok(end() && end().port && end().port !== R1, 'ingen vei dit: nest nærmeste', [R1, end() && end().port]); }
    // 8. what stays as it was: rested, a boat with bunks, the rest under way, Skippertak, and a quay that gives you rest
    { let o = lie(q.id, far, 90, 50000); K.plan2Boundary(o, H()); t.ok(!S.plan && laid > 0, 'uthvilt: dagen legges med en gang, som før');
      o = lie(q.id, q.id, 10, 50000); K.plan2Boundary(o, H()); t.ok(!S.plan && o.run.wait.k === 'dep' && /^Du hviler\. Neste tur/.test(o.run.wait.no), 'ved ditt eget naust: hun blir liggende, og du hviler der, som før', o.run.wait && o.run.wait.no);
      b.type = 'sjark'; K.applyVessel(); o = lie(q.id, far, 10, 50000); K.plan2Boundary(o, H()); t.ok(!S.plan && o.run.wait.k === 'dep', 'båt med køyer: du hviler om bord ved kaia, som før', o.run.wait && o.run.wait.no); b.type = 'trebat'; K.applyVessel(); }
  } finally { MD.man = man0; for (const n in keep) K.set(n, keep[n]); RR.forEach((R, i) => { R.site = site0[i]; }); b.type = 'sjark'; K.applyVessel(); S.ops = null; S.plan = null; S.hold = []; }
}
