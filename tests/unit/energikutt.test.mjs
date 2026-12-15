// tilbakemelding #1245 (15.12.2026): a line and jig plan with you alone aboard, played closed for hours; you fell asleep at the helm and
// the boat drifted toward the land. The plan cuts the day when your energy is at DRP2.enMin (15 %, 3.6 hours left), but it still kept a
// haul due within three hours (DRP2.cutH) and waited by the gear for it: the wait and the haul outran the energy, you fell asleep at 0,
// nobody worked the gear, and she drifted (15-energy.js sleepDrift). Alone aboard, the cut keeps only the hauls your energy still covers.
export default function (t){
  const K = t.K, {newState, PORTS, plan2Cut, DRP2} = K;
  K.set('S', newState()); const S = K.get('S'), b = S.boat; S.lang = 'no'; S.tut = 0; b.type = 'sjark'; K.applyVessel(); S.me = S.cur;
  K.ensureFleet();
  const M = PORTS.find(p => p.mottak), F = {x:M.p.x + 3, y:M.p.y};
  const o = {v:4, on:true, home:M.id, M:M.id, places:[], run:{}};
  // fishing by the field, a line haul of n tubs due in dueH hours, then home
  const cut = (dueH, n, crew) => {
    S.crew = crew ? [Object.assign(K.genCrew(), {off:false, sleepW:false})] : []; S.energy = DRP2.enMin; S.sleep = null; S.rest = null;
    b.status = 'fishing'; b.port = null; b.pos = {x:F.x, y:F.y}; b.gop = null; b.fishUntil = S.t + 600; S.hold = []; S.ops = o;
    const H = S.t / 60;
    S.plan = {ops:true, opsK:'fish', p2:{from:0, to:3}, idx:0, unsafe:[], wps:[{x:F.x, y:F.y, port:null, fish:4}, {x:F.x + 0.2, y:F.y, port:null, fish:0, act:{op:'cycle', kind:'line', n, fid:'f1', final:true, only:'haul', due:H + dueH}}, {x:M.p.x, y:M.p.y, port:M.id, fish:0}]};
    plan2Cut(o, 'energy');
    return S.plan.wps.some(w => w.act && w.act.only === 'haul');
  };
  // 15 % lasts 3.6 hours at sea: a haul of 8 tubs (2.7 h, slower when tired) due in 2.9 hours does not fit
  t.ok(!cut(2.9, 8, false), 'alene om bord, 15 % energi: lina som skal trekkes om 2,9 t (8 stamper) venter ikke, båten går inn før du sovner');
  // one that fits is still hauled
  t.ok(cut(0.5, 3, false), 'alene om bord, 15 % energi: lina som skal trekkes om en halvtime (3 stamper) trekkes før hun går inn');
  // with a hand aboard the trip goes on while you sleep (fallAsleep): the haul within three hours is kept, as before
  t.ok(cut(2.9, 8, true), 'med mannskap om bord: lina innen tre timer trekkes som før');
}
