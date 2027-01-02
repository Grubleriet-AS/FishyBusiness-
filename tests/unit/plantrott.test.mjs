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
        b.status = 'idle'; b.port = null; b.shift = null; b.fueling = null; b.after = null; b.anch = null; b.gop = null; b.hove = null; b.fishUntil = null; b.pos = {x:F.x, y:F.y}; b.fuel = K.get('BOAT').fuelCap; return o; };   // (a full tank: this is about the rest; the tank out there has its own in drivstoffkreditt.test.mjs)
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

    // ---- every coastal boat, every rig she takes, every rhythm, with and without a crew (the check of PR #945: the rule asks for neither
    // boat nor gear). «before» is the engine as it was: the two new calls in plan2Boundary and plan2Go get no for an answer, while
    // plan2MeIn's own (you alone, nearly spent, 16.12.2026) and the weather's still get theirs. The whole trace, minute by minute, is held
    // against the engine as it is: the same to the letter when she is not lying out there with you in need of rest
    K.set('isLand', () => false); K.set('drFetch', () => {}); K.set('depart', () => { b.status = 'sailing'; return true; });
    const hid = 'husoy', H0 = K.portById(hid), FF = {x:H0.p.x - 30, y:H0.p.y}, T0 = 4585, real = K.get('plan2WxHome'), meIn = K.get('plan2MeIn');
    keep.plan2WxHome = real; keep.plan2MeIn = meIn;
    for (const n of ['hsAt', 'hsWork']){ keep[n] = K.get(n); K.set(n, () => 0.3); }   // (no map tiles here)
    let own = false, before = false; K.set('plan2MeIn', (o, q, H) => { own = true; try { return meIn(o, q, H); } finally { own = false; } });
    K.set('plan2WxHome', (o, H, wx) => before && !own && !wx ? false : real(o, H, wx));
    K.set('drLeg', (o, a) => ({w:[[(a.x + H0.p.x) / 2, H0.p.y]], d:K.kmTrue(a, H0.p), h:2}));
    const V = K.VESSELS, coast = Object.keys(V).filter(k => V[k].cls !== 'hav' && V[k].rigs && k !== 'snokrabbe'), kindOf = {line:'line', garn:'garn', teiner:'teine'};
    const hands = [0, 1, 2].map(i => Object.assign(K.genCrew(), {id:'h' + i, name:'A' + i + ' B', fatigue:20, bi:false, off:false, traits:[]}));
    for (const c of hands) for (const k of ['attr', 'gear']) for (const n in c[k]) c[k][n] = 3;   // (genCrew draws them: the same hands every time)
    const at = (type, rig, rhythm, crew, where, energy) => {
      S.t = T0; b.type = type; b.fuel = 1e4; K.applyVessel(); S.crew = hands.slice(0, crew).map(c => JSON.parse(JSON.stringify(c))); S.energy = energy; S.sleep = null; S.rest = null; S.restBack = null; S.plan = null; S.drowsy = false; S.enWarn = false;
      S.hold = []; S.jobs = []; S.pgear = K.newPGear(); S.home = null; S.log = []; S.cash = 1e6; S.stats.costs = 0;
      const k = kindOf[rig], place = k ? {id:'f1', k:'felt', x:FF.x, y:FF.y, n:4, soak:12, lk:k === 'line' ? 'hyse' : undefined} : {id:'f1', k:'juks', x:FF.x, y:FF.y};
      S.sets = k ? [{vid:S.cur, kind:k, lk:place.lk, n:4, hooks:1200, fid:'f1', id:'w1', a:{x:FF.x, y:FF.y}, b:{x:FF.x - 0.3, y:FF.y}, tSet:S.t - 14 * 60}] : [];
      S.ops = K.plan2New({v:K.get('DRV3'), home:hid, M:hid, rig, jig:!k, places:[place], dep:5, rhythm:'day', wx:{wind:99, hs:99}, land:{mode:'near', port:null, when:'full'}});
      b.rig = rig; const o = K.plan2Ops(); o.rhythm = rhythm; o.on = true; o.made = {key:K.plan2Key(o)}; o.run = {day:null, i:0, trip:null, wait:null, replan:true};
      for (const n of ['shift', 'fueling', 'after', 'land', 'landQ', 'landWait', 'gop', 'hove', 'fishUntil', 'anch']) b[n] = null;
      b.status = where === 'port' ? 'port' : 'idle'; b.port = where === 'port' ? hid : null; b.pos = where === 'port' ? {...H0.p} : {x:FF.x, y:FF.y};
      if (where === 'anchor') b.anch = {x:FF.x, y:FF.y, t0:S.t}; if (where === 'bunk') S.rest = {port:null, w:'koye', t0:S.t, paid:0};
      return o; };
    const stopped = new Set(); const play = (a, old) => { before = old; const o = at(...a), tr = []; let i = 0, low = S.energy, up = false;
      for (; i < 480 && !S.plan && o.on; i++){ K.energyMinute(); K.plan2Step(S.t / 60); S.t++; if (S.energy > low && low > 0) up = true; low = Math.min(low, S.energy); tr.push(JSON.stringify([S.energy, S.plan, o.run, o.hold, o.stop, S.rest, S.sleep, b.status])); }
      before = false; if (!o.on || o.stop || !tr.length) stopped.add(a.join('/')); return {tr:tr.join('\n'), min:i, e:S.energy, home:!!(S.plan && S.plan.returning), wait:o.run && o.run.wait, on:o.on, rested:up || !!S.rest, low}; };
    const cases = []; for (const type of coast) for (const rig of V[type].rigs) for (const rhythm of ['day', 'multi', 'watch']) for (const crew of rhythm === 'watch' ? [0, 2, 3] : [0, 2]) if ((rhythm !== 'multi' || V[type].berths > 0) && crew < (V[type].crewMax || 1) + 1) cases.push([type, rig, rhythm, crew]);
    t.ok(coast.length >= 9 && new Set(cases.map(c => c[1])).size === 4, cases.length + ' tilfeller: ' + coast.length + ' kystbåter, line, garn, teiner og juksa');
    // 1. not in need of rest out there: nothing is changed
    for (const [where, energy, no] of [['sea', 95, 'uthvilt ute'], ['port', 22, 'sliten ved kai'], ['port', 95, 'uthvilt ved kai'], ['anchor', 22, 'sliten til ankers'], ['bunk', 22, 'sliten, i køya ute']]){
      const L = cases.filter(c => where !== 'bunk' || (V[c[0]].berths > 0 && c[3] > 0)), diff = L.filter(c => play([...c, where, energy], true).tr !== play([...c, where, energy], false).tr);
      t.ok(L.length > 20 && !diff.length, no + ': nøyaktig som før, minutt for minutt i åtte timer, i alle ' + L.length + ' tilfeller' + (diff.length ? ' (ikke ' + diff.slice(0, 6).map(c => c.join('/')).join(', ') + ')' : '')); }
    // 2. in need of it: whoever goes home now had the fault before (no rest, the energy only falling, for as long as she lay there)
    { const L = [22, 40].flatMap(e => cases.map(c => [...c, 'sea', e])).map(a => ({a, n:play(a, false), o:play(a, true)})), sent = L.filter(x => x.n.home && x.n.tr !== x.o.tr), same = L.filter(x => x.n.tr === x.o.tr);
      const bad = sent.filter(x => x.o.rested || !(x.o.min > 30) || !(x.o.low < x.n.low - 2));
      t.ok(sent.length && !bad.length, 'sliten ute, hjem nå: i alle ' + sent.length + ' tilfeller lå hun før uten hvile mens energien bare falt' + (bad.length ? ' (ikke ' + bad.slice(0, 6).map(x => x.a.join('/') + ' ' + x.o.min + ' min').join(', ') + ')' : ''));
      t.eq(L.length - sent.length - same.length, 0, 'ellers er alt som før (' + same.length + ' tilfeller)');
      t.eq([...new Set(sent.map(x => x.a[0]))].sort(), coast.slice().sort(), 'feilen var der på alle kystbåtene');
      t.eq([...new Set(sent.map(x => x.a[1]))].sort(), ['garn', 'juksa', 'line', 'teiner'], 'og med alt redskap');
      // (the watches take four, you and three: with two beside you they do not go round and nobody rests, so she sails day trips and goes home
      // for the rest like the others, D4-1b no. 6. Until then she lay there round the clock with the energy falling, and this check held it for right)
      const W = L.filter(x => x.a[2] === 'watch' && V[x.a[0]].berths > 0), w4 = W.filter(x => x.a[3] === 3), w3 = W.filter(x => x.a[3] === 2);
      t.ok(w4.length > 5 && !w4.some(x => sent.includes(x)), 'døgndrift med køyer og nok til vaktene (deg og tre) sendes ikke hjem, i ' + w4.length + ' tilfeller');
      t.ok(w3.length > 5 && w3.every(x => sent.includes(x) || x.n.tr === x.o.tr) && w3.some(x => sent.includes(x)), 'med to ved siden av deg går ikke vaktene rundt: hun går hjem for å hvile, ' + w3.filter(x => sent.includes(x)).length + ' av ' + w3.length + ' tilfeller'); }
    t.ok(!stopped.size, 'ingen av planene stoppet underveis: sammenlikningen gjelder planer som går' + (stopped.size ? ' (' + [...stopped].slice(0, 5).join(', ') + ')' : ''));
    // 3. what «Nå» promises: rest at home only where there is rest for you (the naust, a rorbu, bunks aboard); your naust is out of reach here,
    // for with a bed in reach she goes there and not to such a home (plan2Bed, tests/unit/planhvile.test.mjs)
    { const quay = K.PORTS.find(p => p.mottak && !K.isRorbu(p.id) && p.id !== (S.home || K.HOME0)), far = K.PORTS.filter(p => p.mottak && K.kmTrue(p.p, FF) > 300)[0], say = (type, crew, hp, own) => { const o = at(type, 'juksa', 'day', crew, 'sea', 22); o.home = hp; if (own) S.home = own; o.made = {key:K.plan2Key(o)}; real(o, S.t / 60, null); return [o.run.wait.no, o.run.wait.en]; };
      for (const crew of [0, 1]){ const n = say('skiff', crew, quay.id, far.id), m = say('skiff', crew, quay.id, hid), y = say('sjark', crew, quay.id);
        t.ok(!/hviler der/.test(n[0]) && /får du ikke hvilt/.test(n[0]) && /no rest for you there/.test(n[1]), 'åpen båt, hjemmet er en vanlig kai, ' + (crew ? 'med mannskap' : 'alene') + ': lover ikke hvile der', n);
        t.ok(new RegExp('Går til ' + H0.name + ' og hviler der').test(m[0]), 'åpen båt, naustet ditt 30 km unna og hjemmet en kai uten hvile, ' + (crew ? 'med mannskap' : 'alene') + ': til naustet (31.12.2026)', m);
        t.ok(/ og hviler der/.test(y[0]), 'båt med køyer ved samme kai: hviler der', y); } }
  } finally { for (const n in keep) K.set(n, keep[n]); S.ops = null; S.plan = null; S.sleep = null; S.rest = null; S.crew = []; S.sets = []; }
}
