// The monkfish's closed season on the plan (Driftsplan 4 D4-1b, 31.12.2026): no nets for it north of 62° N from 20 December to 20 May
// (høstingsforskriften § 39). The plan knew nothing of it: she went out every day, was told no at the field and sailed home. Now a string
// is set only when its soak ends before the season closes, what stands is hauled and not set again, and she waits at the quay with the date.
export default function (t){
  const K = t.K; K.set('S', K.newState()); K.ensureFleet(); const S = K.get('S'), b = S.boat, keep = {}, had = ['fmt', 'coordStr'].filter(n => !(n in globalThis));
  if (had.includes('fmt')) globalThis.fmt = (x, d) => (+x).toFixed(d || 0).replace('.', ','); if (had.includes('coordStr')) globalThis.coordStr = p => p.x.toFixed(2) + ', ' + p.y.toFixed(2);
  for (const n of ['isLand', 'depthF', 'ruBlockMsg', 'plan2TideMin', 'planJigRate', 'hsAt', 'hsWork', 'drLeg', 'windAt', 'plan2WxAhead', 'groundCheck']) keep[n] = K.get(n);
  const E0 = +K.gDate(0), at = (y, m, d, h) => { S.t = (Date.UTC(y, m - 1, d, h || 5) - E0) / 6e4; }, H = () => S.t / 60;
  try {
    S.lang = 'no'; S.tut = 0; S.cash = 1e6;
    K.set('isLand', () => false); K.set('depthF', () => 80); K.set('ruBlockMsg', () => null); K.set('plan2TideMin', () => 0); K.set('planJigRate', () => 1); K.set('hsAt', () => 0.4); K.set('hsWork', () => 0.4); K.set('windAt', () => 3); K.set('groundCheck', () => null); K.set('plan2WxAhead', () => null);
    K.set('drLeg', (o, a, ap, p) => ({w:[], h:K.kmTrue(a, p) / 13, d:K.kmTrue(a, p)}));
    const hands = [0, 1].map(i => Object.assign(K.genCrew(), {id:'h' + i, name:'A' + i + ' B', fatigue:5, bi:false, off:false, traits:[]})), PL = K.PORTS.filter(p => p.mottak && !p.rorbu).sort((a, c) => a.p.y - c.p.y), lat = p => K.natLL(p.p).lat;
    const north = [PL[3], PL.filter(p => lat(p) > 65)[0], PL.filter(p => lat(p) > 62.3 && lat(p) < 63.5)[0]], south = PL.filter(p => lat(p) < 61)[0], N = (id, ty, n) => ({id, mesh:ty === 'breiflabb' ? 360 : 180, ty, n, cond:1, max:0.95});
    const mk = (M, nets, soak = 48, x = {}) => { b.type = 'sjark'; K.applyVessel(); S.crew = hands.map(c => ({...c})); K.setSkipper('h0'); K.setMate('h1'); S.me = 'x'; S.energy = 100; b.status = 'port'; b.port = M.id; b.pos = {...M.p}; b.fuel = K.get('BOAT').fuelCap; b.gop = null; S.plan = null; S.hold = []; S.jobs = []; S.sets = []; S.gearLog = []; S.equip = {jukse:1}; S.pgear = K.newPGear(); S.pgear.kits.n = 8; S.pgear.nets = nets; b.rig = 'garn';
      const o = S.ops = K.plan2New({v:K.get('DRV3'), home:M.id, rig:'garn', jig:false, places:[0, 1].map(i => ({id:'f' + i, k:'felt', x:M.p.x + 3 + i, y:M.p.y, n:6, soak, lk:null, sokT:S.t})), dep:5, rhythm:'day', wx:{wind:99, hs:99}, land:{mode:'port', port:M.id, when:'trip'}, ...x}); o.M = M.id; o.legs = {}; o.made = {key:K.plan2Key(o)}; o.on = true; o.run = {day:null, i:0, trip:null, wait:null}; return o; };
    const set = (o, i, ty, hours) => { const q = o.places[i], s = {id:'s' + i, vid:S.cur, kind:'garn', ty, mesh:360, n:6, fid:q.id, a:{x:q.x, y:q.y}, b:{x:q.x + 0.4, y:q.y}, tSet:S.t - hours * 60, acc:{}, dead:0, lost:null, cond:0.9}; S.sets.push(s); return s; };
    const day = o => K.planDay(o, H(), K.plan2State(o)), n = (d, k) => d.steps.filter(s => s.k === k).length, bf = () => [N('a', 'breiflabb', 6), N('c', 'breiflabb', 6)];
    for (const M of north){
      at(2027, 11, 20); let o = mk(M, bf()); t.ok(n(day(o), 'sett') === 2 && !K.plan2RulesWhy(o, H()), M.name + ': i november settes breiflabbgarna som før');
      at(2027, 12, 16); o = mk(M, bf()); t.ok(n(day(o), 'sett') === 2, M.name + ': 16. desember rekker de å stå to døgn før det stenger');
      at(2027, 12, 18, 12); o = mk(M, bf()); let d = day(o); t.ok(!n(d, 'sett') && /20\. desember/.test((d.skipped[0] || {}).no), M.name + ': 18. desember settes de ikke, og dagen sier hvorfor', d.skipped.map(x => x.no));
      at(2028, 1, 10); o = mk(M, []); set(o, 0, 'breiflabb', 60); set(o, 1, 'breiflabb', 60); d = day(o); t.ok(n(d, 'trekk') === 2 && !n(d, 'sett') && d.steps.filter(s => s.k === 'trekk').every(s => !s.reset) && !K.plan2RulesWhy(o, H()), M.name + ': det som står når det stenger, trekkes og settes ikke på nytt', d.steps.map(s => s.k));
      o = mk(M, bf()); const w = K.plan2RulesWhy(o, H()), op = w && K.plan2RulesOpenAt(o, H()), g = op && K.gDate(op + 1); t.ok(w && w.k === 'closed' && g && g.getUTCMonth() === 4 && g.getUTCDate() === 21, M.name + ': alt om bord og stengt: åpner 21. mai', [w && w.no, g && g.toISOString()]);
      K.plan2Boundary(o, H()); const r = o.run.wait; t.ok(o.on && r && r.k === 'closed' && /21\.5\./.test(r.no) && /22 døgn på klokka/.test(r.no) && Math.abs(r.open - op) <= 24, M.name + ': planen venter ved kai og sier når, også på klokka', r);
      at(2028, 5, 21, 6); t.ok(!K.plan2RulesWhy(o, H()), M.name + ': og går videre av seg selv 21. mai'); }
    { at(2028, 1, 10); let o = mk(south, bf()); t.ok(!K.plan2RulesWhy(o, H()) && n(day(o), 'sett') === 2, south.name + ', sør for 62° N: ingen fredningstid');
      o = mk(north[1], [N('a', 'bunn', 6), N('c', 'bunn', 6)]); t.ok(!K.plan2RulesWhy(o, H()) && n(day(o), 'sett') === 2, 'torskegarn: ingen fredningstid');
      o = mk(north[1], [N('a', 'bunn', 6), N('c', 'breiflabb', 6)]); const d = day(o); const got = []; const ss = K.get('startSet'); K.set('startSet', (k, sp) => { got.push(S.pgear.nets.find(l => l.id === sp.nid).ty); return null; }); K.gearCycle({x:o.places[0].x, y:o.places[0].y, act:{op:'cycle', kind:'garn', n:6, fid:'f0', only:'set'}}, 0);
            t.ok(!K.plan2RulesWhy(o, H()) && n(d, 'sett') === 1 && d.skipped.some(x => x.id === 'f1' && /20\. desember/.test(x.no)) && got[0] === 'bunn', 'ei lenke av hvert slag: torskegarnet settes, breiflabbgarnet blir om bord', [d.steps.map(s => s.k + (s.pid || '')), d.skipped, got]);
      o = mk(north[1], [N('c', 'breiflabb', 6), N('a', 'bunn', 6)]); const d2 = day(o); got.length = 0; K.gearCycle({x:o.places[0].x, y:o.places[0].y, act:{op:'cycle', kind:'garn', n:6, fid:'f0', only:'set'}}, 0); t.ok(n(d2, 'sett') === 1 && d2.steps.find(s => s.k === 'sett').pid === 'f0' && got[0] === 'bunn', 'også når breiflabbgarnet ligger først', [d2.steps.map(s => s.k + (s.pid || '')), got]);
      at(2027, 11, 20); got.length = 0; o = mk(north[1], [N('c', 'breiflabb', 6), N('a', 'bunn', 6)]); K.gearCycle({x:o.places[0].x, y:o.places[0].y, act:{op:'cycle', kind:'garn', n:6, fid:'f0', only:'set'}}, 0); t.ok(got[0] === 'breiflabb', 'i sesongen tas de som før', got); K.set('startSet', ss); at(2028, 1, 10);
      const T = []; for (let k = 0; k < 5; k++){ const t0 = performance.now(); K.plan2RulesOpenAt(mk(north[0], bf()), H()); T.push(performance.now() - t0); } t.ok(Math.min(...T) < 60, 'å finne åpningsdatoen koster lite', T.map(x => +x.toFixed(1))); }
    // a place closed the year round: no season to wait for, the plan stops and asks for another
    { at(2028, 1, 10); const o = mk(north[1], [N('a', 'bunn', 6)]); K.set('ruBlockMsg', () => 'verneområde.'); t.ok(K.plan2RulesOpenAt(o, H()) === null, 'stengt hele året: ingen åpning å vente på'); K.plan2Boundary(o, H()); t.ok(!o.on && o.stop && /stengt/.test(o.stop.no), 'da stopper planen og ber om et nytt sted', o.stop && o.stop.no);
      // (one closed for three months, before a month was the longest it waited)
      const H1 = H() + 90 * 24, o2 = mk(north[1], [N('a', 'bunn', 6)]); K.set('ruBlockMsg', q => q.H < H1 ? 'fredet en tid.' : null); K.plan2Boundary(o2, H()); t.ok(o2.on && o2.run.wait && o2.run.wait.k === 'closed', 'stengt i tre måneder: planen venter til det åpner', o2.stop || o2.run.wait); K.set('ruBlockMsg', () => null); }
  } finally { for (const k in keep) K.set(k, keep[k]); for (const k of had) delete globalThis[k]; }
}
