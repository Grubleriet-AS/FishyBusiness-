// Gear of the plan's kind that stands in the sea but belongs to none of the plan's places (discord:79, 29.12.2026): set by hand, or by the
// plan before its ring, gear or bait was changed (the places get new ids then). The plan counted it as its own (plan3Split), but only a
// string with the id of a place was ever hauled, so with all the pots out she lay at the quay day after day, «ingen teiner om bord».
// Now it is hauled as a field is, once, and the pots go out at the plan's own places the next day.
export const scripts = ['js/ui/02-format-state.js'];
export default function (t){
  const K = t.K; K.set('S', K.newState()); const S = K.get('S'), b = S.boat; K.ensureFleet();
  S.lang = 'no'; S.me = S.cur; S.tut = 0; S.cash = 1e6; S.crew = []; S.energy = 100; b.type = 'hurtigsjark'; K.applyVessel();
  const ks = d => d.steps.map(s => s.k), H = Math.ceil(S.t / 60 / 24) * 24 + 5;
  const string = (M, id, fid, dx, old = 60, kind = 'teine') => { const a = {x:M.p.x + dx, y:M.p.y}; return Object.assign({id, vid:S.cur, kind, n:6, tSet:(H - old) * 60, a, b:{x:a.x, y:a.y + 0.2}, cond:1, bait:'makrell'}, kind === 'teine' ? {pot:'big'} : {}, fid ? {fid} : {}); };
  const fresh = (M, sets, over) => {
    b.status = 'port'; b.port = M.id; b.pos = {...M.p}; b.gop = null; b.land = null; b.shift = null; S.plan = null; S.hold = []; S.jobs = [];
    S.sets = sets; S.pgear = K.newPGear(); S.pgear.pots = {big:0}; S.pgear.bait = {makrell:40}; S.pgear.kits = {n:2};
    S.ops = K.plan2New({v:K.get('DRV3'), home:M.id, M:M.id, rig:'teiner', jig:false, dep:5, rhythm:'day', land:{mode:'near', port:null, when:'trip'},
      places:[{id:'f1', k:'felt', x:M.p.x + 4, y:M.p.y, n:6, soak:48}, {id:'f2', k:'felt', x:M.p.x + 5, y:M.p.y + 1, n:6, soak:48}]});
    const o = K.plan2Ops(); Object.assign(o, over || {}); return o;
  };
  const day = (o, h = H) => K.planDay(o, h, Object.assign(K.plan2State(o), {H:h}));
  // along the coast: the plan is the same everywhere (south, middle, north)
  for (const id of ['botnhamn', ...K.PORTS.filter(p => p.mottak && p.id !== 'botnhamn').sort((a, c) => a.p.y - c.p.y).filter((p, i, A) => [0, A.length >> 1, A.length - 1].includes(i)).map(p => p.id)]){
    const M = K.portById(id);
    for (const [how, f1, f2] of [['satt for hånd', null, null], ['fra før ringen ble flyttet', 'gml1', 'gml2']]) for (const rhythm of ['day', 'watch']){
      const o = fresh(M, [string(M, 's1', f1, 3), string(M, 's2', f2, 4)], {rhythm}), d = day(o), T = d.steps.filter(s => s.k === 'trekk');
      t.eq([T.map(s => s.pid), T.some(s => s.reset)], [[f1 || 's1', f2 || 's2'], false], M.name + ', ' + rhythm + ', teiner ' + how + ': planen trekker begge lenkene', ks(d)); }
  }
  const M = K.portById('botnhamn');
  // hauled, they are aboard, and the next day they go out at the plan's own places
  { const o = fresh(M, []); S.pgear.pots.big = 12; const d = day(o, H + 24); t.eq(d.steps.filter(s => s.k === 'sett').map(s => s.pid), ['f1', 'f2'], 'dagen etter settes teinene på planens egne felt', ks(d)); }
  // the text names it, and no field «?»
  { const o = fresh(M, [string(M, 's1', null, 3)]), x = K.planDayText(o, day(o)).map(q => q[1]).join(' | '); t.ok(/Trekker redskapet som sto fra før/.test(x) && !/felt \?/.test(x), 'dagen som tekst sier det', x); }
  // the soak is kept: a string set yesterday stands, and says so
  { const o = fresh(M, [string(M, 's1', null, 3, 20)]), d = day(o); t.ok(!ks(d).includes('trekk') && d.skipped.some(x => x.id === 's1' && /ståtida/.test(x.no)), 'en lenke som har stått 20 timer, blir stående til ståtida er ute', d.skipped); }
  // hauled within the day when the soak is up before its end, and never set again where it stood
  { const o = fresh(M, [string(M, 's1', null, 3, 40)]), T = day(o).steps.filter(s => s.k === 'trekk'); t.eq([T.length, T[0] && T[0].reset], [1, false], 'er ståtida ute i løpet av dagen, trekkes den da, og settes ikke igjen der'); }
  // not its business: another kind of gear, the wrasse pots, a string far off (but fetched when the player asks), one with no safe way
  { const lep = Object.assign(string(M, 's2', null, 3.5), {pot:'lep'}), o = fresh(M, [string(M, 's1', null, 3, 60, 'garn'), lep]); t.ok(!ks(day(o)).includes('trekk'), 'garn og leppefiskteiner i sjøen røres ikke av en teineplan'); }
  { const o = fresh(M, [string(M, 's1', null, 300)]), d = day(o); t.ok(!ks(d).includes('trekk') && d.skipped.some(x => /langt unna/.test(x.no)), 'en lenke langt unna hentes ikke på en dagstur', d.skipped);
    o.fetch = true; t.ok(ks(day(o)).includes('trekk'), 'men «Hent redskapet» henter den'); }
  { const o = fresh(M, [string(M, 's1', null, 3)]), a = S.sets[0].a; o.legs = {[K.drLK(M.p, M.id, a, null)]:{none:true, t:S.t}}; const d = day(o);
    t.ok(!ks(d).includes('trekk') && d.skipped.some(x => /ingen trygg vei/.test(x.no)), 'finnes det ingen trygg vei dit, holder den ikke planen igjen', d.skipped); }
  // the engine's trip goes to where the string stands and hauls just that one; gone since the day was laid, it is passed by
  { const o = fresh(M, [string(M, 's1', null, 3), string(M, 's2', null, 3.1)]), d = day(o), at = S.sets.map(s => s.a);
    const leg = (a, ap, c, cp) => { o.legs[K.drLK(a, ap, c, cp)] = {w:[], d:1, t:S.t}; }; o.legs = {};
    for (const a of at){ leg(M.p, M.id, a, null); leg(a, null, M.p, M.id); for (const c of at) if (c !== a) leg(a, null, c, null); }
    const A = K.plan2Trip(o, d, 1), acts = (A.wps || []).filter(w => w.act);
    t.eq(acts.map(w => [w.x, w.act.fid, w.act.only, w.act.final]), [[at[0].x, 's1', 'haul', true], [at[1].x, 's2', 'haul', true]], 'turen går til hver lenke der den står, og tar teinene om bord', A);
    t.eq(S.sets.map(s => s.fid), ['s1', 's2'], 'og trekket finner akkurat den lenka');
    S.sets = [S.sets[1]]; const B = K.plan2Trip(o, d, 1); t.eq((B.wps || []).filter(w => w.act).map(w => w.act.fid), ['s2'], 'en lenke som er borte siden dagen ble lagt, hoppes over'); }
  S.sets = []; S.ops = null;
}
