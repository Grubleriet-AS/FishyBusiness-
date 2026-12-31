// The plan and its own boat and people (Driftsplan 4 D4-1b no. 6, 31.12.2026). (1) The plan was made over many searches and map fetches, and
// after each S and BOAT were those of the boat you follow: with another boat chosen on the way the rest read the wrong boat's gear, crew and
// draught. Every slice is now bound to the plan's own boat (p2Bound, 06h-plan2-engine.js). (2) The skipper or the mate signed off with
// others left aboard: the plan stopped until you came. Now who is left is appointed and it is said; too few, and it says to hire. (3) Round
// the clock when the fourth has signed off: the watches ended and the plan went on without rest. Now the days are day trips till there are
// four again; with one only ashore for some days the watches go on with three (p2Watch, p2Hands4, p2LandAs, 06g-plan2.js).
export default async function (t){
  const K = t.K; K.set('S', K.newState()); K.ensureFleet(); const S = K.get('S'), keep = {}, had = ['fmt', 'coordStr'].filter(n => !(n in globalThis));
  if (had.includes('fmt')) globalThis.fmt = (x, d) => (+x).toFixed(d || 0).replace('.', ','); if (had.includes('coordStr')) globalThis.coordStr = p => p.x.toFixed(2) + ', ' + p.y.toFixed(2);
  const stub = (n, f) => { if (!(n in keep)) keep[n] = K.get(n); K.set(n, f); };
  try {
    S.lang = 'no'; S.tut = 0; S.cash = 1e6; S.t = 60 * 24 * 40 + 5 * 60; S.lic = {};
    for (const [n, f] of Object.entries({isLand:() => false, depthF:() => 80, ruBlockMsg:() => null, plan2TideMin:() => 0, planJigRate:() => 1, hsAt:() => 0.4, hsWork:() => 0.4, windAt:() => 3, groundCheck:() => null, plan2RulesWhy:() => null, plan2WxAhead:() => null, autoRestock:() => {}})) stub(n, f);
    const PL = K.PORTS.filter(p => p.mottak && !p.rorbu).sort((a, c) => a.p.y - c.p.y), pick = [PL[3], PL[PL.length >> 1], PL[PL.length - 4]];
    const man = i => Object.assign(K.genCrew(), {id:'h' + i, name:'ABCDEF'[i] + 'ne Berg', fatigue:5, bi:false, off:false, traits:[]});
    const boat = (M, type, rig, n) => { const b = S.boat; b.type = type; K.applyVessel(); S.crew = Array.from({length:n}, (_, i) => man(i)); if (n) K.setSkipper('h0'); if (n > 1) K.setMate('h1');
      b.status = 'port'; b.port = M.id; b.pos = {...M.p}; b.fuel = K.get('BOAT').fuelCap; b.gop = null; S.plan = null; S.hold = []; S.jobs = []; S.sets = []; S.gearLog = []; S.equip = {jukse:1, garnhaler:true, linehaler:true}; S.pgear = K.newPGear(); S.pgear.kits.n = 8; S.pgear.nets = [{n:12, cond:1, max:1}]; b.rig = rig; S.energy = 100; S.rest = null; };
    const plan = (M, rig, rhythm = 'day') => { const pl = {id:'ny', k:'felt', x:M.p.x + 3, y:M.p.y, n:6, soak:rig === 'garn' ? 24 : 8, lk:rig === 'line' ? 'hyse' : null, sokT:S.t};
      const o = S.ops = K.plan2New({v:K.get('DRV3'), home:M.id, rig, jig:false, places:[pl], dep:5, rhythm, wx:{wind:99, hs:99}, land:{mode:'port', port:M.id, when:rhythm === 'watch' ? 'full' : 'trip'}}); o.M = M.id; o.legs = {}; o.p3v = 4; return o; };

    // ---- 1. another boat followed while the plan is made
    boat(pick[0], 'sjark', 'line', 0); const v2 = K.newVesselObj('plastsjark', pick[0].id, null);
    t.eq(S.fleet.length, 2, 'rederiet har to båter');
    const A = S.cur, B = v2.id;
    for (const M of pick){
      const o = K.onVessel(v2, () => { boat(M, 'plastsjark', 'garn', 2); return plan(M, 'garn'); });
      const at = [], rec = n => { const f = keep[n] || K.get(n); keep[n] = f; K.set(n, (...a) => { at.push([n, S.cur, K.get('BOAT').draft]); return f(...a); }); };
      stub('mapNeed', () => Promise.resolve()); stub('leiaRoute', async (a, b) => ({wps:[{x:b.x, y:b.y, port:null, fish:0}]})); stub('drLeg', (o, a, ap, b, bp) => { const L = (o.legs || {})[K.drLK(a, ap, b, bp)]; at.push(['drLeg', S.cur]); return L || null; });
      rec('plan2Check'); rec('plan2LegOk'); rec('plan2Key');
      let cb = null, err; const job = K.onVessel(v2, () => K.get('plan2Make')(o, e => { cb = S.cur; err = e; })); t.eq(S.cur, A, M.name + ': båten du følger er bundet igjen mens planen lages'); await job;
      const wrong = [...new Set(at.filter(x => x[1] !== B).map(x => x[0]))];
      t.eq([at.length > 5, wrong], [true, []], M.name + ': hele planen lages med planens egen båt');
      t.eq([cb, err || null, S.cur], [B, null, A], M.name + ': svaret gis med planens båt, og du følger båten din etterpå');
      t.eq(K.onVessel(v2, () => K.plan2Made(o)), true, M.name + ': planen er laget for båten sin');
      for (const n of ['drLeg', 'plan2Check', 'plan2LegOk', 'plan2Key']) K.set(n, keep[n]);
    }
    { // she is sold while the plan is made, and the next boat bought takes her number: nothing more is made, and no answer comes
      const M = pick[0], o = K.onVessel(v2, () => { boat(M, 'plastsjark', 'garn', 2); return plan(M, 'garn'); }), i = S.fleet.indexOf(v2); let open, asked = 0, ans = 0; stub('mapNeed', () => { asked++; return asked > 1 ? Promise.resolve() : new Promise(r => { open = r; }); });
      for (const next of [null, Object.assign({}, v2)]){ asked = ans = 0; K.get('P2MAKING').delete(o); o.building = false; o.made = null; const job = K.onVessel(v2, () => K.get('plan2Make')(o, () => { ans++; })); t.eq(asked, 1, 'planen venter på kartet');
        if (next) S.fleet[i] = next; else S.fleet.splice(i, 1); open(); await job; t.eq([asked, ans, !!o.made, S.cur], [1, 0, false, A], next ? 'solgt, og en ny båt har nummeret hennes: ingenting lages for den' : 'solgt mens planen lages: resten regnes ikke med båten du følger'); if (next) S.fleet[i] = v2; else S.fleet.splice(i, 0, v2); }
      stub('mapNeed', () => Promise.resolve()); }
    { // Driftsplan 3's own part of it: the places are found, and put in, with the plan's boat
      const M = pick[1], o = K.onVessel(v2, () => { boat(M, 'plastsjark', 'garn', 2); const o = plan(M, 'garn'); o.ring = {x:M.p.x + 3, y:M.p.y, r:4}; return o; }), at = [];
      stub('plan3Split', () => ({k:'felt', n:[6]})); stub('plan3StrKm', () => 1); stub('plan3Derive', () => { at.push(S.cur); return null; }); stub('plan3Apply', () => { at.push(S.cur); return null; }); stub('plan2Check', () => ({ok:true, errors:[], warnings:[], go:[]}));
      stub('drLeg', (o, a, ap, b) => ({w:[], h:1, d:K.kmTrue(a, b)})); stub('plan2LegOk', () => true);
      let err = 'ikke svart'; await K.onVessel(v2, () => K.get('plan3Make')(o, e => { err = e; })); t.eq([at, err], [[B, B], null], 'Driftsplan 3 finner plassene og legger dem inn med planens egen båt');
      for (const n of ['plan3Split', 'plan3StrKm', 'plan3Derive', 'plan3Apply', 'plan2Check', 'plan2LegOk', 'drLeg']) K.set(n, keep[n]); }

    // ---- 2. the skipper or the mate has signed off (you aboard the other boat)
    stub('drLeg', (o, a, ap, p) => ({w:[], h:K.kmTrue(a, p) / 13, d:K.kmTrue(a, p)})); stub('drFetch', () => Promise.resolve()); S.me = A;
    const said = []; stub('msg', (f, no) => said.push(no));
    const go = (M, n, act, type = 'sjark') => K.onVessel(v2, () => { boat(M, type, 'garn', n); const o = plan(M, 'garn'); o.made = {key:K.plan2Key(o)}; o.on = true; act(S.crew); said.length = 0;
      o.run = {day:K.planDay(o, S.t / 60, K.plan2State(o)), i:0, trip:null, out:false, start:0}; K.plan2Go(o, S.t / 60);
      return {on:o.on, stop:o.stop && o.stop.no, wait:o.run && o.run.wait ? o.run.wait.no : null, sk:(K.crewSkipper() || {}).id || null, mt:(K.crewMate() || {}).id || null, said:said.join(' | ')}; });
    for (const M of pick){
      let r = go(M, 3, c => { c.splice(0, 1); });
      t.eq([r.on, r.stop || null, !!r.sk && !!r.mt && r.sk !== r.mt], [true, null, true], M.name + ': skipperen slutter med to igjen: planen utnevner og går videre'); t.ok(/er skipper/.test(r.said), M.name + ': og sier hvem som ble skipper');
      r = go(M, 3, c => { c.splice(1, 1); }); t.eq([r.on, r.stop || null, r.sk, r.mt], [true, null, 'h0', 'h2'], M.name + ': styrmannen slutter: skipperen blir, den andre blir styrmann'); t.ok(/er styrmann/.test(r.said) && !/er skipper/.test(r.said), M.name + ': og bare det sies');
      r = go(M, 2, c => { c.splice(0, 1); }); t.eq([r.on, /bare .* er igjen\. Ansett én på Mannskapsbørsen/.test(r.stop || '')], [false, true], M.name + ': én igjen: planen ber deg ansette én, ikke utnevne noen du ikke har');
      r = go(M, 1, c => { c.splice(0, 1); }); t.eq([r.on, /ingen i mannskapet\. Ansett to/.test(r.stop || '')], [false, true], M.name + ': ingen igjen: ansett to');
      r = go(M, 3, c => { c[1].off = true; c[1].offUntil = S.t + 2880; c[2].off = true; c[2].offUntil = S.t + 2880; delete c[1].mate; }); t.eq([r.on, r.stop || null, /venter til flere er tilbake/.test(r.wait || '')], [true, null, true], M.name + ': resten har fri: planen venter på dem');
    }

    // ---- 3. round the clock with fewer than four aboard
    for (const M of pick){
      const w = (n, act) => K.onVessel(v2, () => { boat(M, 'kyst15', 'garn', n); const o = plan(M, 'garn', 'watch'); S.sets = [{id:'g1', vid:S.cur, kind:'garn', n:6, fid:'ny', a:{x:M.p.x + 3, y:M.p.y}, b:{x:M.p.x + 3.4, y:M.p.y}, tSet:S.t - 1800, acc:{}, dead:0, lost:null, cond:0.9}]; o.made = {key:K.plan2Key(o)}; o.on = true; if (act) act(S.crew); const d = K.planDay(o, S.t / 60, K.plan2State(o)); K.plan2WatchTick(S.t / 60);
        return {ks:d.steps.map(s => s.k), sleep:S.crew.filter(c => c.sleepW).length, r:o.rhythm}; });
      let d = w(4); t.eq([d.ks.includes('hjem'), d.sleep > 0], [false, true], M.name + ': fire om bord: døgndrift med vaktene, som før');
      d = w(3); t.eq([d.ks.includes('lever'), d.ks.includes('hjem') || d.ks.includes('hvile'), d.sleep, d.r], [true, true, 0, 'watch'], M.name + ': den fjerde har sluttet: dagtur med levering og hvile, og døgndriften står i planen');
      d = w(4, c => { c[3].off = true; c[3].offUntil = S.t + 2880; }); t.eq([d.ks.includes('hjem'), d.sleep], [false, 1], M.name + ': en av fire har fri: vaktene går videre med tre, og den som er i land, regnes ikke med på dem');
      d = w(4, c => { for (const x of c.slice(2)){ x.off = true; x.offUntil = S.t + 2880; } }); t.eq([d.ks.includes('hjem') || d.ks.includes('hvile'), d.sleep], [true, 0], M.name + ': to av fire har fri: dagtur');
    }

    // ---- 4. worn out on a long haul: the rest of the strings stand till they have rested (before, all that was due was hauled, up to ten hours more)
    for (const M of pick){
      const P = k => ({x:M.p.x + 3 + k, y:M.p.y}), h = (fat, {crew = 3, rhythm = 'day', gop = null, status = 'sailing', cut = 'tired', skip = false} = {}) => K.onVessel(v2, () => { boat(M, 'kyst15', 'garn', crew); const o = plan(M, 'garn', rhythm), b = S.boat; o.on = true;
        o.run = {day:{t0:S.t / 60, steps:[], why:['', ''], skipped:[]}, i:0, trip:null, wait:null}; S.crew[1].fatigue = fat; b.status = status; b.port = null; b.gop = gop; b.pos = P(0); S.skip = skip ? {until:S.t + 600} : null;
        S.plan = {ops:true, p2:{}, opsK:'fish', idx:0, cut, wps:[{...P(1), port:null, fish:0, act:{op:'cycle', kind:'garn', n:6, fid:'ny', only:'haul', due:S.t / 60 - 2}}, {...P(2), port:null, fish:0, act:{op:'cycle', kind:'garn', n:6, fid:'ny2', only:'haul', due:S.t / 60 - 1}}, {x:M.p.x, y:M.p.y, port:M.id, fish:0}], unsafe:[false, false, false]};
        K.plan2Sea(o, S.t / 60); return [S.plan.cut, S.plan.wps.slice(S.plan.idx).filter(w => w.act).length, S.plan.wps[S.plan.wps.length - 1].port === M.id]; });
      t.eq(h(88), ['worn', 0, true], M.name + ': utslitte etter ei lenke: resten står til i morgen, og hun går inn');
      t.eq(h(78), ['tired', 2, true], M.name + ': slitne, men ikke utslitt: det som skal trekkes, trekkes som før');
      t.eq(h(88, {gop:{op:'haul', kind:'garn', n:6, done:2}, status:'fishing'}), ['tired', 2, true], M.name + ': midt i ei lenke trekkes den ferdig');
      t.eq(h(88, {crew:4, rhythm:'watch'})[1], 2, M.name + ': døgndrift med fire: vaktene hviler, og ingenting kuttes');
      t.eq(h(88, {skip:true})[1], 2, M.name + ': mens tida spoles uten slitasje, kuttes ingenting');
    }
  } finally { for (const n in keep) K.set(n, keep[n]); for (const n of had) delete globalThis[n]; }
}
