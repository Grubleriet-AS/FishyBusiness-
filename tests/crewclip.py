from _env import GAME, boot
# No limb through a wall, the rail or anything else (Jonas 23.10.2026: «Sørg også for at mannskapet aldri "clipper" gjennom vegger, rekka eller
# andre ting»). For every boat with a deck map: each break the game can choose (core/13-work.js idleAssign) forced on three hands in turn,
# then the work (jigging, gutting and icing, hauling the line), and for the places the crew are given (deckcrew.js) every limb of the pose
# tested against the model (vessel3d.js deckMap M.hit). Also how many of the rail places each break fits at (clipScan): a break that fits
# nowhere falls back to standing and looking out. Prints OK or FEIL per check.
import asyncio, json
from playwright.async_api import async_playwright

# the ocean boats as they are manned, the whole watch on deck and not three hands (25.12.2026, Jonas: «mannskapet kan løse arbeidsoppgavene
# ombord»): hauling, some stand on deck at it and no limb goes through her; seen red on the build from before (the trawler's third hauler had
# his hand through the bulwark, and on the 38 m seiner, whose net block hangs 7 m over the deck, everyone was inside)
WATCH = """((B) => { const R = {}, b = S.boat, t0 = b.type, g = GROUNDS[2].p; for (const [vt, kind] of Object.entries(B)){ b.type = vt; applyVessel(); S.crew = []; S.lag = null; lagOf(); S.hold = []; S.jobs = []; S.meal = null; b.port = null; b.land = null; b.pos = {...g}; b.v = 0; b.deckStop = false; b.deckT = null; b.status = 'fishing'; b.fishUntil = S.t + 600; b.rig = kind;
    b.gop = {op:'haul', kind, sid:'t', n:4, done:1, prog:0.4, auto:true, a:{...g}, b:{x:g.x + 1, y:g.y}, kg:0, rel:0, dead:0, hooksPer:5000, sub:0, sl:20, soak:8, fishAfter:0};
    CREW3D.reset(); CREW3D.on(); for (let i = 0; i < 400; i++) CREW3D.tick(0.1); const A = CREW3D.agents().filter(a => a.goal && !a.goal.inside);
    R[vt] = {hal:A.filter(a => a.goal.task === 'haul').length, dekk:A.length, bad:(CREW3D.clipNow() || []).filter(x => x.n > 0).map(x => x.task + ':' + x.segs.join('.'))}; }
  b.type = t0; applyVessel(); b.gop = null; S.crew = []; S.lag = null; CREW3D.reset(); return R; })"""

ok = lambda c: 'OK  ' if c else 'FEIL'
BREAKS = ['lean', 'back', 'look', 'coffee', 'sit', 'chat', 'sweep', 'hose', 'knife', 'lunch', 'phone', 'binoc', 'aurora', 'seasick', 'gear', 'smoke', 'snus']
JS = """((breaks) => { const R = {}, b = S.boat, t0 = b.type, g = GROUNDS[2].p; S.tut = 0; S.settings.autoOn = false; S.me = S.cur;
  const orig = idleAssign; let FORCE = null;
  window.idleAssign = (P, ctx) => { orig(P, ctx); if (!FORCE) return; let i = 0; for (const p of P){ if (p.st !== 'pause' || !p.c) continue; p.idle = FORCE[i % FORCE.length]; p.with = null; i++; }
    const ch = P.filter(p => p.idle === 'chat' && p.c); for (let i = 0; i + 1 < ch.length; i += 2){ ch[i].with = ch[i + 1].c.id; ch[i + 1].with = ch[i].c.id; } };
  const settle = () => { CREW3D._st.ctxT = -1e9; CREW3D._st.lastSim = null; CREW3D.tick(0.05); CREW3D._st.ctxT = -1e9; CREW3D.tick(0.05); };
  const bad = () => (CREW3D.clipNow() || []).filter(x => x.n > 0).map(x => x.task + ':' + x.n + (x.segs ? '[' + x.segs.join('.') + ']' + JSON.stringify(x.rail) : ''));
  // (22.12.2026: each boat draws her own hands, and the crew's own dice, deckcrew.js ST.seed, start anew with her. With one run of numbers
  // for all, a new boat type gave every boat after her other hands, and what was red moved about from run to run)
  const RND = Math.random, dice = vt => { let a = hashStr(vt + ':' + location.hash); return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; };
  for (const vt of Object.keys(VESSELS)){ Math.random = dice(vt); CREW3D._st.seed = hashStr(vt); b.type = vt; applyVessel(); CREW3D.reset(); if (!CREW3D.on()){ R[vt] = null; continue; }
    S.crew = [0, 1, 2].map(i => Object.assign(genCrew(), {bi:false, off:false, fatigue:10, morale:62, age:[30, 66, 45][i]}));
    const r = R[vt] = {idle:[], work:{}, given:{}};
    // the jigging places on her rails, as the view gives them every frame (cinema: CREW3D.setJig(jigRail)); without them the hands jigged
    // at the crew spots, and the snekke's place 2 with the hard top's post through it was never tried (OB6 09.11.2026, F15)
    CREW3D.setJig(G3._debug.jigRail(vt)); r.jigs = (G3._debug.jigRail(vt) || []).length;
    // the breaks, lying still at sea, three at a time
    b.status = 'idle'; b.port = null; b.pos = {...g}; b.gop = null; S.plan = null; S.hold = []; b.deckStop = false;
    for (let i = 0; i < breaks.length; i += 3){ FORCE = breaks.slice(i, i + 3); S.t += 13; settle(); r.idle.push(...bad()); for (const a of CREW3D.agents()) if (a.goal && a.c) r.given[a.goal.task] = (r.given[a.goal.task] || 0) + 1; }
    FORCE = null;
    // the work: jigging, the tub stopped to gut, the line coming in
    // (every jigging place taken: as many machines as she may carry and everyone aboard at them)
    S.equip.jukse = Math.max(1, VESSELS[vt].jukseMax || 3); b.status = 'fishing'; b.fishUntil = S.t + 600; S.t += 1; settle(); r.work.jig = bad();
    r.jigAt = CREW3D.agents().filter(a => a.goal && a.goal.task === 'jig').length;
    addCatch('torsk', tubCap(), null, true); b.deckStop = true; S.t += 1; settle(); r.work.deck = bad();
    // (F19, OB8 10.11.2026: two at the same table or tub stand side by side, not inside each other: the hands at the deck work once they
    // have walked to their places, the two nearest each other's middles)
    for (let i = 0; i < 200; i++) CREW3D.tick(0.1);
    // (pairs at the same task only: two gutting, two packing, two bleeding; null when no two share one, printed as such)
    { const A = CREW3D.agents().filter(a => a.mode === 'at' && a.goal && ['gut', 'pack', 'bleedst'].includes(a.goal.task)); let m = 9, n = 0;
      for (let i = 0; i < A.length; i++) for (let j = i + 1; j < A.length; j++) if (A[i].goal.task === A[j].goal.task){ n++; m = Math.min(m, Math.hypot(A[i].x - A[j].x, A[i].z - A[j].z)); }
      r.pair = n ? +m.toFixed(2) : null; }
    S.hold = []; b.deckStop = false; S.equip.linehaler = true; b.gop = {op:'haul', kind:'line', n:10, done:0, prog:0, a:{...g}, b:{x:g.x + 0.2, y:g.y}}; addCatch('torsk', 20, null, true); S.t += 1; settle(); r.work.haul = bad(); b.gop = null;
    // (OB3 11.11.2026, F15 and F4: every place in every pose. The nets coming in (the hauler and the one picking), the line and the nets
    // going out (the one paying the gear out at the stern and the one handing it to him), the pots where she takes them; and that the
    // one setting has a place of his own in the setting pose, not the hauler's)
    const V = VESSELS[vt], gop = (op, kind) => { b.gop = {op, kind, n:10, done:2, prog:0, hooksPer:300, a:{...g}, b:{x:g.x + 0.2, y:g.y}}; S.t += 1; CREW3D.reset(); CREW3D.on(); CREW3D.setJig(G3._debug.jigRail(vt)); settle(); };
    r.sett = {};
    if ((V.rigs || []).includes('garn')){ S.equip.garnhaler = true; gop('haul', 'garn'); r.work.haulG = bad(); }
    for (const kind of ['line', 'garn']) if ((V.rigs || []).includes(kind) && !V.autoHooks){ gop('set', kind); r.work['set_' + kind] = bad();
      r.sett[kind] = CREW3D.agents().filter(a => a.role === 'sett' && a.goal && a.goal.task === 'sett').length + '/' + CREW3D.agents().filter(a => a.st === 'haling' && a.goal && a.goal.task === 'haul').length; }
    if ((V.rigs || []).includes('teiner') && !V.pot){ S.equip.teinehaler = true; gop('haul', 'teine'); r.work.pots = bad();
      // (the two sorting the crab, each a place of their own: they stood 0.40 m apart in a clump by the hauler)
      { const T = CREW3D.agents().filter(a => a.goal && a.goal.task === 'tend' && !a.goal.inside).map(a => CREW3D._st.M.at(a.goal.k)); let m = 9; for (let i = 0; i < T.length; i++) for (let j = i + 1; j < T.length; j++) m = Math.min(m, Math.hypot(T[i][0] - T[j][0], T[i][2] - T[j][2])); if (T.length > 1) r.pairPots = +m.toFixed(2); }
      gop('set', 'teine'); r.work.potsSet = bad(); }
    // (OB4 11.11.2026, F10, F11, F23: the boat's own hands at the quay. While the plant's crane lands her tubs, one hooks the sling on
    // beside the tub that goes next and one gives the signs at the rail to the quay; the ice from the silo is taken aboard by one at the
    // ice box; her own crane is driven by one beside it while the other hooks on. Every pose of it against the model, on the coast boats:
    // an ocean vessel's pallets have their own gang at the hatch)
    if ((V.hold || {}).kind === 'rom' || V.kar){ const q = portById('husoy'), own = !!V.kar, K0 = geoOf(vt).kit || {}, M = () => CREW3D._st.M, at = a => M().at(a.goal.k);
      b.gop = null; b.status = 'port'; b.port = 'husoy'; b.berth = 'main'; b.pos = {...q.p}; b.moorT = S.t - 90; S.hold = []; S.jobs = []; S.cargo = [];
      b.land = {pid:'husoy', t0:S.t, until:S.t + 20, kind:'tub', n:2, lifts:own ? 4 : 2, kg:800, own, wash:own ? LANDING.wash : 0}; b.iceUntil = S.t + 30; S.t += 0.4;
      CREW3D.reset(); CREW3D.on(); settle(); r.work.loss = bad();
      const A = CREW3D.agents(), hk = A.find(a => a.role === 'hekt' && a.goal && a.goal.dyn), lk = A.find(a => a.role === 'luke' && a.goal && a.goal.dyn), ic = A.find(a => a.role === 'isrom' && a.goal && a.goal.ice);
      const Ls = CREW3D.landSlots ? CREW3D.landSlots() : [], T = own ? (K0.tubs || [])[0] : Ls[0], sd = CREW3D.quaySide ? CREW3D.quaySide() : 1;
      r.loss = {slots:own ? 1 : Ls.length, hekt:hk && T ? +Math.hypot(at(hk)[0] - T[0], at(hk)[2] - T[2]).toFixed(2) : null, luke:lk ? +(at(lk)[0] * sd).toFixed(2) : null, is:!!ic, pose:hk ? [0.36, 0.5].map(u => { S.t = b.land.t0 + LANDING.prep + u * LANDING.lift; CREW3D.tick(0.05); return hk.task; }).join('+') : null};
      if (V.crane > 0 && K0.crane){ b.land = null; b.iceUntil = 0; S.cargo = [{tur:'t1', kg:500, no:'proviant', en:'provisions'}]; S.jobs = [{kind:'last', crew:true, h:2, until:S.t + 120, no:'Lasting av proviant', en:'Loading the provisions'}]; S.t += 1; settle(); r.work.kran = bad();
        const A2 = CREW3D.agents(), kr = A2.find(a => a.role === 'kran' && a.goal && a.goal.task === 'remote'); r.loss.kran = kr ? +Math.hypot(at(kr)[0] - K0.crane.at[0], at(kr)[2] - K0.crane.at[2]).toFixed(2) : null;
        r.loss.kranHekt = A2.filter(a => a.role === 'hekt' && a.goal && a.goal.dyn === 'kai').length; S.jobs = []; S.cargo = []; }
      b.land = null; b.iceUntil = 0; b.status = 'idle'; b.port = null; b.pos = {...g}; }
    // (OB14 11.11.2026, F12, F13, F14: the deck washed down as a role once the gutting has stopped (the hose turned to where the fish
    // were gutted, a second with the brush), the cold on those standing still on a break (the arms beaten, the hands rubbed), and the
    // packed lunch and the coffee on the boats with no galley, seated or standing; every pose of it against the model)
    { b.gop = null; b.status = 'idle'; b.port = null; b.pos = {...g}; S.hold = []; b.deckStop = false; b.land = null; S.meal = null; FORCE = null;
      const WS = typeof WASH !== 'undefined' ? WASH : {after:2, lunch:7};   /* (a build from before OB14 has none: the checks below are then red) */
      b.deckT = S.t - WS.after; S.t += 0.4; CREW3D.reset(); CREW3D.on(); settle(); r.work.vask = bad();
      const who = k => { const a = CREW3D.agents().find(a => a.role === k && a.goal); return a ? (a.goal.inside ? 'inne' : a.goal.task) : null; };
      r.ob14 = {spyl:who('spyl'), kost:who('kost'), cold:0}; b.deckT = null;
      const cp0 = coldPen; window.coldPen = () => 0.3; r.work.kulde = [];
      for (let i = 0; i < 8; i++){ S.t += 12; settle(); r.work.kulde.push(...bad()); r.ob14.cold += CREW3D.agents().filter(a => a.role === 'frys' && a.goal && a.goal.task === 'cold').length; }
      window.coldPen = cp0; S.t += 1;
      if (((V.fac || {}).galley) === 'none'){ S.meal = {due:S.t + 300, cook:null, hist:[2], last:{t:S.t - 1, q:2, by:null, nm:'middag'}}; S.t += 0.2; settle(); r.work.mat = bad();
        const E = () => CREW3D.agents().filter(a => a.role === 'mat' && a.goal && !a.goal.inside).map(a => a.task).sort().join('+'); r.ob14.mat = E();
        S.meal.last.t = S.t - WS.lunch - 0.5; CREW3D.tick(0.05); r.ob14.kaffe = E(); S.meal = null; } }
    // (OB10 runde 4, 12.11.2026: rigged with all the line or all the nets she may carry, lying still with the breaks changing and the
    // crew walking between them: no body standing in the tubs. The tubs are out of the walking map, but the map holds only where a
    // body's middle may be: kitHits rings each body and counts the cells the kit took out; seen red on the build from before)
    r.kit = {}; const pg0 = S.pgear, rig0 = b.rig;   /* (put back after: the next boat's checks run on what was there) */
    for (const kind of ['line', 'garn']){ if (!(V.rigs || []).includes(kind) || geoOf(vt).hand || V.autoHooks) continue; const pg = S.pgear = newPGear(), GM = V.gearMax || {};
      if (kind === 'line'){ pg.lines.hyse.n = Math.min(24, GM.stamp || 4); pg.lines.hyse.baited = Math.round(pg.lines.hyse.n / 2); }
      else { const n = Math.min(60, GM.garn || 6); pg.nets = []; for (let i = 0; i < n; i += 6) pg.nets.push({id:'n' + i, mesh:180, ty:'bunn', n:Math.min(6, n - i), cond:1}); }
      b.rig = kind; b.gop = null; b.status = 'idle'; b.port = null; b.pos = {...g}; S.hold = []; b.deckStop = false; b.deckT = null; S.meal = null; S.jobs = [];
      CREW3D.reset(); CREW3D.on(); CREW3D.setJig(G3._debug.jigRail(vt)); settle(); const hits = []; let gone = 0;
      for (let i = 0; i < 300; i++){ if (i % 30 === 0){ FORCE = [breaks[(i / 30) % breaks.length], breaks[(i / 30 + 4) % breaks.length], breaks[(i / 30 + 9) % breaks.length]]; S.t += 13; CREW3D._st.lastSim = S.t; }
        CREW3D.tick(0.1); for (const h of (CREW3D.kitHits ? CREW3D.kitHits() || [] : [{task:'ingen kitHits'}])) hits.push(h.mode + ':' + h.task);
        gone += CREW3D.agents().filter(a => !a.goal).length; }   /* (nobody without a place: a break that finds none clear of the gear stands and looks on, lookClear) */
      FORCE = null; r.kit[kind] = hits.length ? hits.length + ' ' + [...new Set(hits)].slice(0, 6).join(',') : 0; if (gone) (r.gone = r.gone || {})[kind] = gone; }
    S.pgear = pg0; b.rig = rig0;
    b.gop = null; CREW3D.reset(); CREW3D.on(); CREW3D.setJig(G3._debug.jigRail(vt));
    // walking between them: the breaks changing every three seconds for a minute, the bodies tested every tenth of a second
    b.status = 'idle'; b.gop = null; S.hold = []; b.deckStop = false; r.walk = 0; r.walked = 0; CREW3D._st.ctxT = -1e9; CREW3D._st.lastSim = null; CREW3D.tick(0.05);
    // (FB3, steg 121: the feet walking, deckcrew.js footStep as the view runs it for each of them: every foot put down is on the deck
    // with nothing through the shin there (footOk), not on his other foot and not on anyone else's. A build from before has no footStep: red)
    r.feet = 0; r.feetBad = []; const FQ = new Map(), fstep = typeof footStep === 'function' ? () => { const down = [];
      for (const a of CREW3D.visible()){ if (a.mode === 'helm') continue; let q = FQ.get(a.id); if (!q) FQ.set(a.id, q = {s:footState(), was:[true, true]}); const go = CREW3D.walkOff(a), x = a.x + go[0], z = a.z + go[1];
        const o = footStep(q.s, {x, z, h:a.h + (a.sqA || 0) * Math.PI / 2, dt:0.1, w:[0.12, 0.12], reach:0.357, carry:a.task === 'carry', ok:(fx, fz) => CREW3D.footOk(a, fx, fz), avoid:[...FQ].filter(([id]) => id !== a.id).flatMap(([, w]) => footSpots(w.s)), y:a.y, fy:(fx, fz) => CREW3D.footY(a, fx, fz)});
        // (walking, or a last step at a place where his feet standing square are clear: the gait's own; at a place whose square stance is
        // in something already, the place's, which is the pose's and the guards' above, not the gait's)
        const hq = a.h + (a.sqA || 0) * Math.PI / 2, sqOk = () => [-1, 1].every(sg => CREW3D.footOk(a, x + Math.cos(hq) * sg * 0.12, z + Math.sin(hq) * sg * 0.12)), mine = () => o.v > FOT.VMIN || sqOk();
        for (const k of [0, 1]){ const f = q.s.f[k]; if (o.plant[k] && !q.was[k]){ if (mine()) down.push({a, k, f, w:o.v > FOT.VMIN}); else r.feetPlace = (r.feetPlace || 0) + 1; r.feet++; if (!CREW3D.footOk(a, f.x, f.z) && mine()) r.feetBad.push(a.id + ':i ting:' + f.x.toFixed(2) + ',' + f.z.toFixed(2) + ':' + (() => { const M = CREW3D._st.M, fy = CREW3D.footY(a, f.x, f.z); if (fy == null) return 'uten dekk'; if (M.hit([f.x, fy + 0.45, f.z], [f.x, fy + 0.06, f.z]) >= 0) return 'leggen'; const y0 = Math.max(a.y, fy); if (M.hit([x, y0 + 0.3, z], [f.x, y0 + 0.3, f.z]) >= 0) return 'mellom'; return 'utstyr'; })() + ':' + a.mode + ':' + (a.task || '-') + ':' + o.v.toFixed(2));
            const g = q.s.f[1 - k], d = Math.hypot(f.x - g.x, f.z - g.z); if (o.plant[1 - k] && d < FOT.SEP - 0.03 && mine()) r.feetBad.push(a.id + ':på egen fot:' + d.toFixed(3)); } q.was[k] = o.plant[k]; }
        // (and a foot on its way never through the one that stands: a boot is some 11 cm across)
        if (o.plant[0] !== o.plant[1]){ const m = Math.hypot(q.s.f[0].x - q.s.f[1].x, q.s.f[0].z - q.s.f[1].z); if (m < 0.11) r.feetBad.push(a.id + ':gjennom egen fot:' + m.toFixed(3)); } }
      for (const {a, f, w} of down) for (const [id, q] of FQ) if (id !== a.id) for (const g of q.s.f) if (!g.up && Math.hypot(f.x - g.x, f.z - g.z) < 0.11){ if (w) r.feetBad.push(a.id + ':på ' + id + 's fot'); else r.feetNear = (r.feetNear || 0) + 1; } } : () => r.feetBad.push('ingen footStep');
    for (let i = 0; i < 600; i++){ if (i % 30 === 0){ FORCE = [breaks[(i / 30) % breaks.length], breaks[(i / 30 + 5) % breaks.length], breaks[(i / 30 + 11) % breaks.length]]; S.t += 13; CREW3D._st.lastSim = S.t; }
      CREW3D.tick(0.1); fstep(); const h = (CREW3D.bodyHits() || []).concat((CREW3D.clipNow() || []).filter(x => x.n > 0 && CREW3D.agents().some(a => a.id === x.id && a.mode === 'at'))); r.walk += h.length; r.walked += CREW3D.agents().filter(a => a.mode === 'walk').length; if (h.length) (r.walkAt = r.walkAt || []).push(...h.map(x => x.which + ':' + x.near + ':' + x.mode)); }
    FORCE = null;
    // (FB4, steg 120, 13.11.2026: the sea legs at their furthest, the deck 15° either way and fore and aft: every break at every rail place it
    // fits, [clear, fits]; deckcrew.js seaScan. A build from before has none: red)
    r.sea = CREW3D.seaScan ? CREW3D.seaScan() : null;
    r.scan = CREW3D.clipScan(); }
  window.idleAssign = orig; Math.random = RND; b.type = t0; applyVessel(); CREW3D.reset(); return R; })"""

async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--disable-gpu-compositing'])
        pg = await (await br.new_context(viewport={'width': 1000, 'height': 760})).new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await boot(pg)
        # (22.12.2026, steg 272: the boat models come after the start, and before that the deck is the kit model's: wait for every one, so
        # the poses are tried on the boats as they are drawn)
        await pg.evaluate("bootDataLate()"); await pg.evaluate("Promise.all(Object.keys(VESSELS).map(t => glbWant(t)))")
        print(ok(await pg.evaluate("Object.keys(VESSELS).filter(t => document.getElementById('glb-' + t) && !glbHas(t)).length === 0")), 'every boat has her own model in')
        R = await pg.evaluate(JS, BREAKS)
        idleBad, workBad, boats = {}, {}, []
        for vt, r in R.items():
            if not r: continue
            boats.append(vt)
            print('%-11s idle %s  work %s  jig %d/%d  fits %s' % (vt, r['idle'] or '-', {k: v for k, v in r['work'].items() if v} or '-', r['jigAt'], r['jigs'], ' '.join('%s %d/%d' % (k, v[0], v[1]) for k, v in r['scan'].items())))
            if r['idle']: idleBad[vt] = r['idle']
            if any(r['work'].values()): workBad[vt] = r['work']
        print(ok(len(boats) >= 10), 'every boat with a deck has its crew on it', len(boats))
        print(ok(not idleBad), 'no break, on any boat, puts a limb through a wall, the rail or anything else', idleBad)
        print(ok(not workBad), 'nor does the work at its places (jigging, gutting, icing, hauling, setting, landing, ice and the crane at the quay, and washing down, the cold and the lunch)', workBad)
        sett = {vt: r['sett'] for vt, r in R.items() if r and any(v != '1/0' for v in r.get('sett', {}).values())}
        print(ok(not sett and sum(len(r.get('sett', {})) for r in R.values() if r) >= 16), 'setting line and nets, one stands where the gear goes over in the setting pose and nobody in the hauling pose (F4; set/haul per kind)', sett)
        # (OB4 11.11.2026, F10, F11, F23; seen red on the build from before: no one had a place at the tubs, the rail or the ice box)
        LO = {vt: r['loss'] for vt, r in R.items() if r and r.get('loss')}
        lossBad = {vt: l for vt, l in LO.items() if not l['slots'] or l['hekt'] is None or not 0.55 <= l['hekt'] <= 1.45 or l['luke'] is None or l['luke'] <= 0 or not l['is'] or l['pose'] != 'unhook+guide'}
        print(ok(not lossBad and len(LO) >= 8), 'landing at the plant, one hooks the sling on beside the tub (0.55-1.45 m from its middle, hooking on with the hook down), one gives the signs at the rail to the quay, and one takes the ice at the ice box (F10, F11; %d boats)' % len(LO), lossBad)
        kranBad = {vt: l for vt, l in LO.items() if 'kran' in l and (l['kran'] is None or not 0.8 <= l['kran'] <= 2.4 or l['kranHekt'] != 1)}
        print(ok(not kranBad and sum(1 for l in LO.values() if 'kran' in l) >= 4), 'her own crane on the freight: one drives it from beside its foot, one hooks on at the freight (F23)', kranBad)
        # (OB14 11.11.2026, F12-F14; seen red on the build from before: nobody had the hose as a role, nobody beat his arms, nobody ate)
        COAST = ('snekke', 'plastsjark', 'sjark', 'hurtigsjark', 'teinekat', 'juksebat', 'garnsjark', 'sjarkny', 'breisjark', 'snurrevad11', 'kyst15', 'snurrevad15', 'kyst21')
        O = {vt: R[vt].get('ob14') for vt in COAST if R.get(vt)}
        print('ob14', json.dumps({vt: r.get('ob14') for vt, r in R.items() if r}))
        vaskBad = {vt: o for vt, o in O.items() if not o or o['spyl'] not in ('hose', 'inne') or o['kost'] not in ('sweep', 'inne', None)}
        print(ok(not vaskBad and len(O) == len(COAST)), 'the deck is washed down as part of the work: one of those free has the hose, turned to where the fish were gutted (out of sight under a shelter deck), a second the brush (F12)', vaskBad)
        coldBad = [vt for vt, o in O.items() if not o or not o['cold']]
        print(ok(not coldBad), 'the cold is seen: someone standing still on a break beats his arms and rubs his hands (F14)', coldBad)
        matBad = {vt: o for vt, o in O.items() if o and 'mat' in o and (not o['mat'] or any(k not in ('sitmat', 'lunch') for k in o['mat'].split('+')) or not o['kaffe'] or any(k not in ('sitkaffe', 'coffee') for k in o['kaffe'].split('+')))}
        print(ok(not matBad and any(o and 'mat' in o for o in O.values())), 'no galley: the packed lunch on deck, seated or standing, and the coffee after it (F13)', matBad)
        # (F19: the boats revised on board so far, OB5-OB11; the others are their phases' to put right, printed so they are seen)
        near = {vt: r['pair'] for vt, r in R.items() if r and r.get('pair') is not None and r['pair'] < 0.55}
        near.update({vt + ':teiner': r['pairPots'] for vt, r in R.items() if r and r.get('pairPots') is not None and r['pairPots'] < 0.55})
        unm = [vt for vt in ('snekke', 'plastsjark', 'sjark', 'hurtigsjark', 'sjarkny', 'breisjark') if R.get(vt) and R[vt].get('pair') is None]
        # (OB3 11.11.2026: every boat now, deckcrew.js deckAt: the third at a table took the second's side and stood 0.40 m from him on the
        # 15 m and the 21 m boats, the snow crab vessel and the trawler; seen red on the build from before)
        print(ok(not near), 'two at the same table or tub stand side by side, 0.55 m or more between their middles (F19; every boat; no pair to measure: %s)' % (unm or '-'), near)
        kit = {vt: r['kit'] for vt, r in R.items() if r and any(v for v in r.get('kit', {}).values())}
        gone = {vt: r['gone'] for vt, r in R.items() if r and r.get('gone')}
        print(ok(not gone), 'rigged with all of it, everyone has a place on deck or inside (nobody without one; OB10 runde 4)', gone)
        print(ok(not kit and sum(len(r.get('kit', {})) for r in R.values() if r) >= 10), 'rigged with all the line or the nets she carries, nobody stands in the gear on deck (the tubs, the nets, the pots), at a break or on the way (kitHits; OB10 runde 4)', kit)
        seaBad = {vt: ({k: v for k, v in r['sea'].items() if v[0] != v[1]} if r.get('sea') else 'ingen seaScan') for vt, r in R.items() if r and (not r.get('sea') or any(v[0] != v[1] for v in r['sea'].values()))}
        print(ok(not seaBad), 'nor with the sea legs at their furthest, the deck 15° either way: no leg, spine, shoulder or head through anything at any break\'s place (FB4; %d places)' % sum(v[1] for r in R.values() if r and r.get('sea') for v in r['sea'].values()), seaBad)
        walk = {vt: [r['walk'], r['walked'], r.get('walkAt')] for vt, r in R.items() if r and r['walk']}
        # (walked: the walking was tried on every boat with places for the breaks on deck; one with none, the autoliner (fits 0/0, her
        # crew are inside off watch), has no way to walk, and is named here; steg 125f)
        idleOnly = [vt for vt, r in R.items() if r and not any(v[1] for v in r['scan'].values())]
        print(ok(not walk and all(r['walked'] > 50 for vt, r in R.items() if r and vt not in idleOnly)), 'nor a body on the way between them (shoulders, chest and back, every tenth of a second; no break places on deck, so no walking: %s)' % idleOnly, walk)
        fb = {vt: r['feetBad'][:4] + [len(r['feetBad'])] for vt, r in R.items() if r and r.get('feetBad')}
        print(ok(not fb and sum(r.get('feet', 0) for r in R.values() if r) > 200), 'no foot walking put down in a wall, a tub or the kit, nor on his other foot or anyone else\'s (FB3; %d feet put down on every boat)' % sum(r.get('feet', 0) for r in R.values() if r), fb, 'ved plasser der han står i noe fra før:', {vt: r.get('feetPlace') for vt, r in R.items() if r and r.get('feetPlace')}, 'stående tett inntil andres føtter ved faste plasser (plassenes, ikke gangens):', {vt: r.get('feetNear') for vt, r in R.items() if r and r.get('feetNear')})
        given = {}
        for r in R.values():
            if r:
                for k, n in r['given'].items(): given[k] = given.get(k, 0) + n
        shown = [k for k in BREAKS if given.get(k)]
        print(ok(len(shown) >= len(BREAKS) - 2), 'nearly every break finds a place clear of everything somewhere (the rest stand and look out)', len(shown), [k for k in BREAKS if not given.get(k)])
        W = await pg.evaluate(WATCH + "(%s)" % json.dumps({'autoliner': 'line', 'snokrabbe': 'teine', 'bunntral': 'tral', 'pelagisk': 'not', 'ringnot38': 'not'}))
        print(ok(all(r['hal'] >= 1 and not r['bad'] for r in W.values())), 'hauling with the whole watch on the five ocean boats, one or more stand at it on deck, and no limb goes through her', W)
        print('errors:', errs[:3])
        await br.close()

asyncio.run(main())
