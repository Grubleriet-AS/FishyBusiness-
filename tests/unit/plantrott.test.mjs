// On the plan with a crew, lying at sea outside any anchorage, you too tired for a new trip (tilbakemelding #1653, 22.12.2026). A day
// made again out there (a stop, a takeover, a trip that ended at sea) waited for your rest, but the plan gives you a bunk only at anchor
// or in a watch, so it waited for a new hour again and again, your energy ran down to 0 overnight, and the gear was never hauled. Now
// she goes home to rest, as you alone aboard do (energihjem.test.mjs).
export const scripts = ['js/ui/02-format-state.js'];
export default function (t){
  const K = t.K; K.set('S', K.newState()); const S = K.get('S'), b = S.boat;
  const keep = {}; for (const n of ['drLeg', 'drFetch', 'depart', 'isLand']) keep[n] = K.get(n);
  try {
    globalThis.fmt = globalThis.fmt || String; globalThis.kr = globalThis.kr || String; globalThis.hm = globalThis.hm || String;
    S.lang = 'no'; S.me = S.cur; S.tut = 0; S.cash = 1e6; b.type = 'sjark'; K.applyVessel(); K.ensureFleet();
    // (Senja, and the plants farthest north, in the middle and farthest south: the rule asks for no place)
    const M = K.PORTS.filter(p => p.mottak).sort((p, q) => p.p.y - q.p.y);
    for (const id of ['husoy', M[0].id, M[M.length >> 1].id, M[M.length - 1].id]){
      const home = K.portById(id), F = {x:home.p.x + 30, y:home.p.y};
      K.set('isLand', () => false); K.set('drFetch', () => {});
      K.set('drLeg', (o, a) => ({w:[[(a.x + home.p.x) / 2, home.p.y]], d:K.kmTrue(a, home.p), h:2}));
      let departed = 0; K.set('depart', () => { departed++; b.status = 'sailing'; return true; });
      const atSea = (energy, fat, rhythm = 'day') => {
        S.crew = [{name:'A B', fatigue:fat, attr:{sjo:5}}, {name:'C D', fatigue:fat, attr:{sjo:5}}]; S.energy = energy; S.sleep = null; S.rest = null; S.plan = null; departed = 0;
        S.hold = []; S.jobs = []; S.pgear = K.newPGear();
        S.ops = K.plan2New({v:K.get('DRV3'), home:id, M:id, rig:'line', jig:false, places:[{id:'f1', k:'felt', x:F.x, y:F.y, n:4, soak:12, lk:'bank'}], dep:5, rhythm:'day', wx:{wind:99, hs:9}, land:{mode:'near', port:null, when:'full'}});
        S.sets = [{vid:S.cur, kind:'line', lk:'bank', n:4, hooks:1200, fid:'f1', id:'w1', a:{x:F.x, y:F.y}, b:{x:F.x + 0.3, y:F.y}, tSet:S.t - 14 * 60}];
        const o = K.plan2Ops(); o.rhythm = rhythm; o.on = true; o.made = {key:K.plan2Key(o)}; o.run = {day:null, i:0, trip:null, wait:null, replan:true};
        b.status = 'idle'; b.port = null; b.shift = null; b.fueling = null; b.after = null; b.anch = null; b.gop = null; b.hove = null; b.fishUntil = null; b.pos = {x:F.x, y:F.y}; return o; };
      const night = () => { for (let i = 0; i < 480 && !S.plan; i++){ K.energyMinute(); K.plan2Step(S.t / 60); S.t++; } };
      const home1 = () => !!(S.plan && S.plan.returning && S.plan.wps[S.plan.wps.length - 1].port === id);

      let o = atSea(22, 20); night();
      t.ok(home1() && departed === 1 && S.energy > 20, id + ': du er sliten ute med mannskap: hjem for å hvile (før: ventet på sjøen, og energien gikk mot 0)', {e:S.energy, wait:o.run.wait && o.run.wait.no});
      t.ok(/hviler der, og redskapet står/.test(o.run.wait && o.run.wait.no) && !/alene/.test(o.run.wait.no), '«Nå» sier hvorfor, og ikke at du er alene', o.run.wait && o.run.wait.no);
      // home: rested at the quay, and out again to the line that stands
      b.status = 'port'; b.port = id; b.pos = {...home.p}; S.plan = null; K.plan2Landed(id); for (let i = 0; i < 1440 && !S.plan; i++){ K.energyMinute(); for (const c of S.crew) c.fatigue = Math.max(0, c.fatigue - 0.2); K.plan2Step(S.t / 60); S.t++; }
      t.ok(S.plan && !S.plan.returning && S.plan.wps.some(w => w.act && w.act.fid === 'f1') && S.energy > 60, id + ': etter hvilen hjemme går hun ut igjen til lina', {e:S.energy, plan:S.plan && S.plan.wps, wait:o.run.wait});
      o = atSea(90, 80); K.plan2Step(S.t / 60);
      t.ok(!S.plan && o.run.wait && o.run.wait.k === 'dep', id + ': mannskapet er slitent, du er uthvilt: de hviler i køyene ute som før', o.run.wait);
      o = atSea(22, 20); S.rest = {port:null, w:'koye', t0:S.t, paid:0}; K.plan2Step(S.t / 60);
      t.ok(!S.plan && departed === 0, id + ': du har selv gått i køya ute: du får hvile der', o.run.wait);
      o = atSea(22, 20, 'multi'); night();
      t.ok(home1(), id + ': turer over flere døgn: også hjem', o.run.wait && o.run.wait.no);
      // the departure's own demand on your energy, met at sea (plan2Go)
      o = atSea(40, 0); o.run = {day:{t0:S.t / 60, home:S.t / 60 + 12, end:S.t / 60 + 20, steps:[{t:S.t / 60, k:'avgang'}, {t:S.t / 60, k:'trekk', pid:'f1', n:4, kind:'line'}, {k:'hjem'}], why:['', ''], skipped:[]}, i:1, t0:S.t / 60, trip:null, wait:null}; K.plan2Go(o, S.t / 60, 1);
      t.ok(home1(), id + ': dagen krever mer energi enn du har, ute: hjem, ikke «hvil i naustet» time etter time', o.run.wait && o.run.wait.no);
      // she could not leave: tried again in half an hour, not left at sea till the next morning
      o = atSea(22, 20); K.set('depart', () => false); K.plan2Step(S.t / 60); const w0 = o.run.wait && o.run.wait.k; K.set('depart', () => { departed++; b.status = 'sailing'; return true; }); S.t += 31; K.plan2Step(S.t / 60);
      t.ok(w0 === 'cant' && home1(), id + ': kom ikke av sted: nytt forsøk etter en halv time', {w0, wait:o.run.wait});
      // as before: at anchor the plan rests aboard, and rested she goes on with the day
      o = atSea(22, 20); b.anch = {x:F.x, y:F.y, t0:S.t}; const e0 = S.energy; night();
      t.ok(S.energy > e0 + 20 && !(S.plan && S.plan.returning), id + ': til ankers hviler du i køya som før, og går ikke hjem', {e0, e:S.energy});
      o = atSea(95, 0); K.plan2Step(S.t / 60);
      t.ok(!(S.plan && S.plan.returning), id + ': uthvilt ute: ikke hjem for å hvile', o.run.wait && o.run.wait.no);
    }
  } finally { for (const n in keep) K.set(n, keep[n]); S.ops = null; S.plan = null; S.sleep = null; S.rest = null; S.crew = []; S.sets = []; }
}
