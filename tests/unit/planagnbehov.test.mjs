// The same four tubs must be left alone when planning the trip, buying bait and doing the work (#1419).
export default function (t){
  const K = t.K, S = K.newState(); K.set('S', S);
  S.lang = 'no'; S.me = S.cur; S.tut = 0; S.cash = 1e6; S.crew = []; S.energy = 100;
  const b = S.boat; b.type = 'sjark'; K.applyVessel(); S.plan = null; S.equip.linehaler = true;
  const home = K.portById('husoy'), M = K.PORTS.find(q => q.mottak && q.id !== home.id);
  const fresh = (bare, bait) => {
    b.status = 'port'; b.port = home.id; b.pos = {...home.p}; S.sets = []; S.hold = [];
    const pg = S.pgear = K.newPGear(); pg.bait = bait; pg.baitPref = 'sild';
    Object.assign(pg.lines.hyse, {n:8, baited:0, bare});
    S.ops = K.plan2New({v:K.get('DRV3'), home:home.id, M:M.id, rig:'line', jig:false, dep:5, rhythm:'day',
      land:{mode:'near', port:null, when:'trip'}, places:[{id:'f1', k:'felt', x:home.p.x + 4, y:home.p.y, n:4, soak:4, lk:'hyse'}]});
    return K.plan2Ops();
  };
  const steps = o => K.planDay(o, S.t / 60, K.plan2State(o)).steps;
  let o = fresh(4, {sild:20, makrell:20});
  const day = steps(o);
  t.ok(!day.some(s => s.k === 'agn'), 'fire av åtte holdes bare, 20 kg sild holder uten tur til mottaket');
  t.eq(day.find(s => s.k === 'egning')?.n, 4, 'dagen setter av tid til fire stamper');
  K.set('hsWork', () => 0); globalThis.fmt = globalThis.fmt || String;
  K.plan2Egn(o, {where:'mannskapet'});
  t.eq(S.pgear.lines.hyse.n, 4, 'de fire bare stampene ligger igjen');
  t.eq(S.pgear.lines.hyse.bare, 4, 'alle de gjenværende skal fortsatt være bare');
  t.eq(S.pgear.bait.makrell, 20, 'makrellen er urørt');
  o = fresh(8, {});
  t.ok(!steps(o).some(s => ['agn','egning'].includes(s.k)), 'alle holdes bare, ingen agntur eller egning');
  o = fresh(4, {sild:8, makrell:8});
  const stop = steps(o).find(s => s.k === 'agn');
  t.eq(stop?.kg, 12, 'planen mangler tolv kilo sild til fire stamper');
  const buy = K.get('buyGear'), orders = [];
  try {
    K.set('buyGear', (what, k, kg) => { orders.push([what, k, kg]); return ['test']; });
    K.plan2Bait(o, stop);
    t.eq(orders, [['bait','sild',12]], 'innkjøpet gjelder bare stampene som skal egnes');
    orders.length = 0;
    o = fresh(4, {sild:20, makrell:12});
    Object.assign(S.pgear.lines.bank, {n:6, baited:0, bare:2});
    const mix = steps(o);
    t.ok(!mix.some(s => s.k === 'agn'), 'fire bankstamper og fire hysestamper kan egnes med hvert sitt slag');
    t.eq(mix.find(s => s.k === 'egning')?.n, 8, 'begge linetypene trekker fra sine bare stamper');
    K.plan2Bait(o, stop);
    t.eq(orders, [], 'ny beregning ved mottaket kjøper ingenting når begge slag holder');
    S.pgear.bait = {sild:8, makrell:20};
    const topUp = steps(o).find(s => s.k === 'agn');
    t.eq(topUp?.kg, 4, '20 kg makrell til hyse og bare fire kg ekstra sild til bank');
    K.plan2Bait(o, topUp);
    t.eq(orders, [['bait','sild',4]], 'kjøper de fire som mangler');
    t.eq(S.pgear.bait, {sild:8, makrell:20}, 'planlegging og avvist kjøp forbruker ikke agn');
  } finally { K.set('buyGear', buy); }
}
