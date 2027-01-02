// Banen (core/17b-bane.js; Autonav 2.0 F2, steg 142): the way as straight pieces and arcs she can turn, the speed along it by her
// stopping distance, the points for a plan, the sweep of her hull along it, and the minute step that follows it.
export default function (t){
  const K = t.K, FARB = K.get('FARB'); K.set('S', K.newState());
  const far = {x:9e6, z:9e6}, at = (dx, dz) => [far.x + dx, far.z + dz];
  const sea = o => Object.assign({land:() => 0, coast:() => [1e9, 0], depth:() => 50, tide:() => 0, zc:() => 0, pocket:() => false, known:() => true}, o || {});
  // (a boat that turns on 20 m, sails 5 m/s and stops on v * v * 2 metres: 50 m from 5 m/s)
  const o = {R:20, vmax:5, stop:v => v * v * 2, end:true, start:false};
  try {
    // ---- a bane she can back and warp along (G2, steg 142, sixth session): a leg's sixth number says how she lies on it ----
    { const P5 = (dx, dz, f, r) => [far.x + dx, far.z + dz, r || 0, 0, 0, f || 0], nrm = a => ((a % (2 * Math.PI)) + 2 * Math.PI) % (2 * Math.PI);
      // astern 40 m east, then ahead west: her heading is west all the way, no arc where she changes (she stops there)
      let M = K.baneBuild([P5(0, 0), P5(40, 0, 1), P5(-60, 0, 0)], o);
      t.eq(M.P.map(p => p.k).join(''), 'll', 'der hun skifter fra akterover til forover, er det ingen bue');
      t.near(nrm(K.baneAt(M, 20).psi), 1.5 * Math.PI, 1e-9, 'akterover mot øst peker baugen mot vest'); t.near(nrm(K.baneAt(M, 80).psi), 1.5 * Math.PI, 1e-9, 'og forover mot vest etterpå: samme kurs');
      t.near(M.len, 140, 1e-9, 'lengden er de to stykkene'); t.ok(K.baneV(M, 40) <= 0.5 + 1e-6 && M.cusp.length === 1 && Math.abs(M.cusp[0] - 40) < 1e-6, 'hun stopper der hun skifter', [K.baneV(M, 40), M.cusp]);
      t.ok(M.P[0].vl <= K.get('BANE').vRev + 1e-9 && M.P[1].vl > M.P[0].vl, 'akterover går det sakte', [M.P[0].vl, M.P[1].vl]);
      // warped 10 m sideways off a quay (south), her bow east, then ahead east
      M = K.baneBuild([P5(0, 0), P5(0, 10, 3), P5(100, 10, 0)], o);
      t.eq(M.P.map(p => p.k).join(''), 'll', 'sidelengs ut fra kaia og så forover: ingen bue i hjørnet');
      t.near(nrm(K.baneAt(M, 5).psi), Math.PI / 2, 1e-9, 'sidelengs mot sør med baugen mot øst'); t.near(nrm(K.baneAt(M, 50).psi), Math.PI / 2, 1e-9, 'og samme kurs forover');
      t.ok(M.P[0].vl <= K.get('BANE').vSide + 1e-9, 'sidelengs går det saktest', M.P[0].vl);
      // an arc sailed astern: her heading is the tangent turned round
      M = K.baneBuild([P5(0, 0), P5(200, 0, 1), P5(200, 200, 1)], o); const qa = K.baneAt(M, 180 + 20 * Math.PI / 4);
      t.eq(M.P.map(p => p.k).join(''), 'lal', 'akterover gjennom et hjørne: en bue som forover'); t.near(nrm(qa.psi), nrm(Math.PI * 3 / 4 + Math.PI), 1e-9, 'med kursen snudd');
      // a corner whose legs were made for its radius (the harbour search's): the radius stands, though a leg is no longer than the cut
      const tt = 20 * Math.tan(Math.PI / 8); M = K.baneBuild([P5(0, 0), P5(tt, 0, 4, 20), P5(tt + tt * Math.SQRT1_2, tt * Math.SQRT1_2, 4)], o);
      t.near(M.P.find(p => p.k === 'a').r, 20, 1e-6, 'et hjørne laget for sin radius beholder den'); t.near(M.len, 20 * Math.PI / 4, 1e-6, 'og banen er bare buen');
      const M0 = K.baneBuild([P5(0, 0), P5(tt, 0, 0, 20), P5(tt + tt * Math.SQRT1_2, tt * Math.SQRT1_2)], o); t.near(M0.P.find(p => p.k === 'a').r, 10, 1e-6, 'uten merket halveres den som før'); }
    // a right-angle corner: east 200 m, then south 200 m
    let B = K.baneBuild([at(0, 0), at(200, 0), at(200, 200)], o);
    t.eq(B.P.map(p => p.k).join(''), 'lal', 'et hjørne blir et rett stykke, en bue og et rett stykke');
    t.near(B.P[1].r, 20, 1e-9, 'buen har hennes svingradius'); t.near(B.P[0].len, 180, 1e-9, 'det rette stykket slutter en radius før hjørnet (90°)');
    t.near(B.len, 180 + 20 * Math.PI / 2 + 180, 1e-9, 'lengden er stykkene og buen');
    let q = K.baneAt(B, 180 + 20 * Math.PI / 4);
    t.near(Math.hypot(q.X - (far.x + 180), q.Z - (far.z + 20)), 20, 1e-9, 'midt i buen er hun en radius fra buens sentrum');
    t.near(q.psi, Math.PI * 3 / 4, 1e-9, 'og kursen er midt mellom øst og sør (135°)');
    q = K.baneAt(B, B.len); t.near(Math.hypot(q.X - far.x - 200, q.Z - far.z - 200), 0, 1e-6, 'banen ender i siste punkt'); t.near(q.psi, Math.PI, 1e-9, 'med kurs sør');
    // a left turn: the centre on the other side
    B = K.baneBuild([at(0, 0), at(200, 0), at(200, -200)], o); q = K.baneAt(B, 180 + 20 * Math.PI / 4);
    t.near(Math.hypot(q.X - (far.x + 180), q.Z - (far.z - 20)), 20, 1e-9, 'en sving til babord har sentrum på den andre siden'); t.near(q.psi, Math.PI / 4, 1e-9, 'og kursen midt i er 45°');
    // legs too short for her radius: a tighter arc, and slower there
    B = K.baneBuild([at(0, 0), at(20, 0), at(20, 20)], o);
    t.near(B.P.find(p => p.k === 'a').r, 10, 1e-9, 'der leggene er korte, blir buen så stor som halve den korteste gir plass til'); t.ok(B.P.find(p => p.k === 'a').vl < o.vmax, 'og farten i den er lavere', B.P.find(p => p.k === 'a').vl);
    // the speed: full on the straight, down to the end by her stopping distance
    B = K.baneBuild([at(0, 0), at(1000, 0)], o);
    t.near(K.baneV(B, 500), 5, 1e-6, 'full fart midt på et langt rett stykke'); t.ok(K.baneV(B, 1000) <= 0.5 + 1e-6, 'og hun kommer fram i sakte fart', K.baneV(B, 1000));
    t.ok(K.baneV(B, 1000 - 60) > 4.9 && K.baneV(B, 1000 - 20) < 3.4, 'hun slakker av innenfor stopplengden (50 m fra 5 m/s): 20 m før er farten under 3,4 m/s', [K.baneV(B, 940), K.baneV(B, 980)]);
    t.ok(B.time > 1000 / 5 && B.time < 1000 / 5 + 40, 'tiden er litt mer enn lengden delt på farten', B.time);
    t.near(K.baneS(B, 100), 500, 1, 'etter 100 s er hun 500 m på vei'); t.eq(K.baneS(B, 1e6), 1000, 'og etter lang tid framme');
    const B2 = K.baneBuild([at(0, 0), at(1000, 0)], Object.assign({}, o, {end:false})); t.near(K.baneV(B2, 1000), 5, 1e-6, 'uten stopp i enden holder hun farten ut');
    const B4 = K.baneBuild([at(0, 0), at(1000, 0)], Object.assign({}, o, {start:true})); t.ok(K.baneV(B4, 0) <= 0.5 + 1e-6 && K.baneV(B4, 20) < 3.4 && K.baneV(B4, 60) > 4.9, 'fra kai tar hun fart slik hun mister den: sakte de første metrene, full fart etter stopplengden', [K.baneV(B4, 0), K.baneV(B4, 20), K.baneV(B4, 60)]);
    // a leg she may only have 2 m/s on (shallow water, her squat): slower there, full speed before and after
    const B5 = K.baneBuild([at(0, 0), at(400, 0), [far.x + 600, far.z, 0, 2], at(1000, 0)], Object.assign({}, o, {end:false}));
    t.ok(K.baneV(B5, 200) > 4.9 && K.baneV(B5, 500) <= 2 + 1e-6 && K.baneV(B5, 900) > 4.9 && K.baneV(B5, 390) < 3, 'et strekk med fartsgrense (grunt vann): sakte der, full fart før og etter, og hun slakker av før det', [K.baneV(B5, 200), K.baneV(B5, 390), K.baneV(B5, 500), K.baneV(B5, 900)]);
    // a tight arc between short legs (the control's case): slow in it wherever it lies between the places the speed is kept at
    for (const dx of [0, 1, 2, 3, 4]){ const B6 = K.baneBuild([at(0, 0), at(100 + dx, 0), at(100 + dx, 3), at(200, 3)], Object.assign({}, o, {end:false})), A6 = B6.P.filter(p => p.k === 'a');
      t.ok(A6.length === 2 && A6.every(p => K.baneV(B6, p.s0 + p.len / 2) <= p.vl + 1e-6) && A6[0].vl <= 1.5 + 1e-9, 'en krapp bue mellom korte strekk holder buens egen fart, hvor den enn ligger (' + dx + ' m)', A6.map(p => [p.r, p.vl, K.baneV(B6, p.s0 + p.len / 2)])); }
    // the points for a plan: the corner as chords, each with how far along it lies
    B = K.baneBuild([at(0, 0), at(200, 0), at(200, 200)], o); const pts = K.banePts(B);
    t.ok(pts.length >= 10 && Math.abs(pts[pts.length - 1].s - B.len) < 1e-6 && pts.every((p, i) => !i || p.s > pts[i - 1].s), 'punktene til planen ligger i rekkefølge langs banen, buen som korder', pts.length);
    t.near(pts[0].x * 1000 - far.x, 180, 1e-6, 'første punkt er der buen begynner');
    // the sweep of her hull along it
    const boat = {L:10, B:3, T:1.5, air:4};
    FARB.w = sea(); FARB.test = [{k:'c', what:'merke', id:'hjørne', x:far.x + 196, z:far.z + 4, r:0.5}];
    let h = K.baneFri(B, boat, 0); t.ok(h && h.id === 'hjørne' && h.i === 1, 'en stake innenfor hjørnet, der buen går, blir funnet i buen', h && [h.id, h.i]);
    FARB.test = [{k:'c', what:'merke', id:'ute', x:far.x + 200, z:far.z - 3, r:0.5}];
    t.eq(K.baneFri(B, boat, 0), null, 'en stake i selve hjørnepunktet (utenfor buen) er ikke i veien: banen går ikke dit');
    FARB.test = [{k:'c', what:'merke', id:'slutt', x:far.x + 200, z:far.z + 190, r:0.5}];
    { const e = B.P[B.P.length - 1], s0 = e.s0, only = (p, q) => K.baneFri(B, boat, 0, {part:[[p, q]]});   // (opt.part, steg 144: a long way over the net is swept at its ends only)
      const on = only(s0 + 1, B.len); t.ok(on && on.id === 'slutt', 'med bare siste del av banen: staken der blir funnet', on && on.id); t.eq(only(0, s0 - 1), null, 'med bare delen før: den ses ikke'); t.ok(K.baneFri(B, boat, 0, {part:[[0, 1], [s0 + 1, B.len]]}), 'to deler: funnet i den andre'); }
    h = K.baneFri(B, boat, 0); t.ok(h && h.id === 'slutt', 'en stake på det siste stykket blir funnet'); t.eq(K.baneFri(B, boat, 0, {skip:(q2, X, Z) => Math.hypot(q2.x - far.x - 200, q2.z - far.z - 200) < 15}), null, 'og ikke når det er det hun legger til ved (innen halvannen båtlengde fra enden)');
    // the minute step along it (05-vessels.js sail asks baneSail first): the plan holds the bane's points and what it is built again
    // from, and she comes to the end when the bane says she does
    const bb = K.baneBoat('sjark', 8), B3 = K.baneBuild([at(0, 0), at(600, 0), at(600, 900), at(900, 1200)], Object.assign({}, bb, {end:true})), S = K.get('S');
    const pl = {wps:[{x:0, y:0, port:null, fish:0, leia:true}], idx:0, speed:8}; K.planInto(pl, {pts:K.banePts(B3), bane:B3}, 0, 1);
    t.eq(pl.wps.length, K.banePts(B3).length, 'planen får banens punkter'); t.ok(pl.b2 && pl.b2.legs.length === 1 && !('bane' in pl) && JSON.stringify(pl).length < 4000, 'og en kort oppskrift på banen, ikke banen selv (planen lagres)', JSON.stringify(pl).length);
    const pl2 = JSON.parse(JSON.stringify(pl)); S.plan = pl2; S.boat.pos = {x:far.x / 1000, y:far.z / 1000}; S.boat.status = 'sailing';   // (as after a save and a load)
    let min = 0, at2 = null; while (pl2.idx < pl2.wps.length && min < 500){ if (!K.baneSail(pl2, S.boat, 99)) break; min++; if (min === 2) at2 = {x:S.boat.pos.x, y:S.boat.pos.y, h:S.boat.heading}; }
    t.ok(Math.abs(min * 60 - B3.time) < Math.max(60, B3.time * 0.02), 'hun er framme når banen sier det, innen 2 % (eller minuttet)', [min * 60, B3.time]);
    const q2 = K.baneAt(B3, K.baneS(B3, 120)); t.ok(at2 && Math.hypot(at2.x * 1000 - q2.X, at2.y * 1000 - q2.Z) < 12, 'og etter to minutter der banen sier hun er', at2 && Math.hypot(at2.x * 1000 - q2.X, at2.y * 1000 - q2.Z));
    t.near(S.boat.pos.x * 1000, far.x + 900, 0.01, 'turen ender i banens siste punkt');
    // moved on by something else (the boat model while the game was open, a jump): she goes on from the plan's own place, not back
    const pl5 = JSON.parse(JSON.stringify(pl)); S.plan = pl5; K.baneSail(pl5, S.boat, 99); pl5.idx = 22; const w21 = pl5.wps[21]; S.boat.pos = {x:w21.x, y:w21.y}; K.baneSail(pl5, S.boat, 0.05);
    t.ok(pl5.idx >= 22 && Math.hypot(S.boat.pos.x - w21.x, S.boat.pos.y - w21.y) < 0.06, 'flyttet fram av noe annet (båtmodellen, et hopp): hun går videre derfra, ikke tilbake', [pl5.idx, Math.hypot(S.boat.pos.x - w21.x, S.boat.pos.y - w21.y)]);
    t.ok(S.trail.length < 12, 'banens egne punkter fyller ikke sporet (ett hver 250 m)', S.trail.length);
    // a way with bends: the track is drawn through points that lie on it, and never more than a few metres from it (the way home follows it from point to point, core/06-services.js startReturn)
    { const Bt = K.baneBuild([[0, 0], [300, 0], [300, 260], [520, 260], [520, -200], [1400, -260]].map(q => [far.x + q[0], far.z + q[1], 60]), Object.assign({}, bb, {end:true})), pt = {wps:[{x:(far.x + 1400) / 1000, y:(far.z - 260) / 1000, port:null, fish:0}], idx:0, speed:8}; K.planInto(pt, {pts:K.banePts(Bt), bane:Bt}, 0, 1);
      S.plan = pt; S.boat.pos = {x:far.x / 1000, y:far.z / 1000}; S.boat.status = 'sailing'; S.trail = [{x:far.x / 1000, y:far.z / 1000, port:null}]; for (let k = 0; k < 60 && S.plan === pt && pt.idx < pt.wps.length; k++) K.baneSail(pt, S.boat, 99);
      const T = S.trail.map(q => [q.x * 1000, q.y * 1000]), off = (x, z) => Math.min(...T.slice(1).map((b, i) => { const a = T[i], dx = b[0] - a[0], dz = b[1] - a[1], u = Math.max(0, Math.min(1, ((x - a[0]) * dx + (z - a[1]) * dz) / (dx * dx + dz * dz || 1))); return Math.hypot(x - a[0] - dx * u, z - a[1] - dz * u); })); let w = 0; for (let u = 0; u <= Bt.len; u += 5){ const q = K.baneAt(Bt, u); w = Math.max(w, off(q.X, q.Z)); }
      t.ok(w < 4 && T.length < 30, 'sporet følger svingene i veien hun gikk, og er fortsatt kort', [+w.toFixed(1), T.length, K.banePts(Bt).length]); }
    // never faster than the minute's own speed (the weather): 0.1 km a minute at most
    const pl3 = JSON.parse(JSON.stringify(pl)); S.plan = pl3; S.boat.pos = {x:far.x / 1000, y:far.z / 1000}; K.baneSail(pl3, S.boat, 0.1);
    t.near(Math.hypot(S.boat.pos.x * 1000 - far.x, S.boat.pos.y * 1000 - far.z), 100, 0.5, 'og aldri fortere enn minuttets egen fart');
    // a plan whose points were changed after the bane was put in has none (it sails as before)
    const pl4 = JSON.parse(JSON.stringify(pl)); pl4.wps.splice(1, 1); t.eq(K.baneSail(pl4, S.boat, 99), false, 'en plan som er endret etterpå, har ingen bane og seiler som før');
    // ---- the boat model's tick along it (16b-dyn.js dynTick asks baneTick first; Jonas 27.11.2026: «Ført langs banen») ----
    { const pl6 = JSON.parse(JSON.stringify(pl)); S.plan = pl6; S.boat.pos = {x:far.x / 1000, y:far.z / 1000}; S.boat.status = 'sailing'; S.trail = [];
      const d = {u:0, v:0, r:0, psi:0, X:far.x, Y:far.z}; let sec = 0, at120 = null, u120 = 0;
      while (pl6.idx < pl6.wps.length && sec < 5000){ if (!K.baneTick(pl6, S.boat, d, 0.5)) break; sec += 0.5; if (sec === 120){ at120 = [d.X, d.Y, d.psi]; u120 = d.u; } }
      t.ok(Math.abs(sec - B3.time) < Math.max(3, B3.time * 0.02), 'ført langs banen i sanntid er hun framme når banen sier det, innen 2 %', [sec, B3.time]);
      const q6 = K.baneAt(B3, K.baneS(B3, 120)); t.ok(at120 && Math.hypot(at120[0] - q6.X, at120[1] - q6.Z) < 6 && Math.abs(Math.atan2(Math.sin(at120[2] - q6.psi), Math.cos(at120[2] - q6.psi))) < 0.05, 'etter to minutter er hun der banen sier, med banens kurs', at120 && [Math.hypot(at120[0] - q6.X, at120[1] - q6.Z), at120[2], q6.psi]);
      t.ok(Math.abs(u120 - K.baneV(B3, K.baneS(B3, 120))) < 0.3, 'og farten er banens', [u120, K.baneV(B3, K.baneS(B3, 120))]);
      t.near(S.boat.pos.x * 1000, far.x + 900, 0.01, 'turen ender i banens siste punkt, som bakgrunnsturen'); t.ok(S.trail.length < 12 && S.trail.length >= 3, 'og sporet får et punkt hver 250 m', S.trail.length);
      // the same place whichever of the two moved her: a minute step after some ticks goes on from where the ticks left her
      const pl7 = JSON.parse(JSON.stringify(pl)); S.plan = pl7; S.boat.pos = {x:far.x / 1000, y:far.z / 1000}; const d7 = {u:0, v:0, r:0, psi:0, X:far.x, Y:far.z}; for (let k = 0; k < 120; k++) K.baneTick(pl7, S.boat, d7, 0.5); const s60 = pl7.b2.s; K.baneSail(pl7, S.boat, 99);
      t.ok(s60 > 50 && pl7.b2.s > s60 + 100, 'et minuttsteg etter noen sekunder ført går videre derfra', [s60, pl7.b2.s]);
      // astern and sideways: her way through the water is astern (u under 0) or to the side (v), her heading the bane's
      const P5 = (dx, dz, f) => [far.x + dx, far.z + dz, 0, 0, 0, f || 0], Bm = K.baneBuild([P5(0, 0), P5(0, 10, 3), P5(-40, 10, 1), P5(300, 10, 0)], Object.assign({}, bb, {end:true})), plm = {wps:[{x:0, y:0, port:null, fish:0, leia:true}], idx:0, speed:8};
      K.planInto(plm, {pts:K.banePts(Bm), bane:Bm}, 0, 1); S.plan = plm; S.boat.pos = {x:far.x / 1000, y:far.z / 1000}; const dm = {u:0, v:0, r:0, psi:0, X:far.x, Y:far.z}; const seen = {side:0, astern:0, ahead:0};
      for (let k = 0; k < 2000 && plm.idx < plm.wps.length; k++){ if (!K.baneTick(plm, S.boat, dm, 0.5)) break; const hd = Math.abs(Math.atan2(Math.sin(dm.psi - Math.PI / 2), Math.cos(dm.psi - Math.PI / 2))) < 1e-6; if (!hd) seen.bad = (seen.bad || 0) + 1; if (Math.abs(dm.v) > 0.05 && Math.abs(dm.u) < 0.05) seen.side++; else if (dm.u < -0.05) seen.astern++; else if (dm.u > 0.05) seen.ahead++; }
      t.ok(seen.side > 5 && seen.astern > 5 && seen.ahead > 5 && !seen.bad, 'sidelengs, akterover og forover etter hverandre, med baugen mot øst hele veien', seen);
      // the same clock whichever moves her (steg 142 point 5): the minute step and the tick have the bane's speed and the same
      // limits besides (baneCap: the plan's own setting here), so a minute of ticks and one minute step leave her at the same place
      const pl8 = JSON.parse(JSON.stringify(pl)), pl9 = JSON.parse(JSON.stringify(pl)); pl8.speed = pl9.speed = 4; const d8 = {u:0, v:0, r:0, psi:0, X:far.x, Y:far.z};
      S.plan = pl8; S.boat.pos = {x:far.x / 1000, y:far.z / 1000}; for (let k = 0; k < 240; k++) K.baneTick(pl8, S.boat, d8, 0.5);
      S.plan = pl9; S.boat.pos = {x:far.x / 1000, y:far.z / 1000}; K.baneSail(pl9, S.boat, Infinity); K.baneSail(pl9, S.boat, Infinity);
      t.ok(pl8.b2.s > 150 && pl8.b2.s < 4 * 0.514444 * 120 + 1, 'planens fart (4 knop) holdes av den som føres i sanntid', [pl8.b2.s, 4 * 0.514444 * 120]);
      t.ok(Math.abs(pl8.b2.s - pl9.b2.s) < 3, 'to minutter i sanntid og to minuttsteg gir samme sted langs banen', [pl8.b2.s, pl9.b2.s]);
      const plA = JSON.parse(JSON.stringify(pl)); S.plan = plA; S.boat.pos = {x:far.x / 1000, y:far.z / 1000}; let mA = 0; while (plA.idx < plA.wps.length && mA < 500){ if (!K.baneSail(plA, S.boat, Infinity)) break; mA++; }
      t.ok(Math.abs(mA - B3.time / 60) <= 1, 'og bakgrunnsturen er framme i det minuttet banen sier', [mA, B3.time / 60]); 
      // the speed limits along the bane (baneCap, 22.12.2026): 5 knots from 400 m on. She is down to it when she comes there, not long
      // before, and a limit straight ahead that the bane turns away from is not hers (the tick had it alone, from fartCapMs)
      { const fk0 = K.fartAt, cal = v => B3.o.stop(v), vF = K.baneV(B3, 250), lim = 5 * 0.514444, brake = cal(vF) - cal(lim), cap = s => { plF.b2.cap = null; return K.baneCap(plF, B3, s); }, plF = JSON.parse(JSON.stringify(pl));
        const zone = K.baneAt(B3, 400).X; K.set('fartAt', p => p.x * 1000 >= zone ? {kn:5} : null);
        const near = cap(399), then = cap(405), early = cap(Math.max(0, 400 - 3 * brake - 40));
        t.ok(then <= lim + 1e-3 && near <= lim + 0.35, 'nede i fartsgrensa når hun kommer inn i den', [near, then, lim]);
        t.ok(early >= vF - 0.05 || early > lim + 0.5, 'og hun holder farten til hun trenger å bremse', [early, vF, brake]);
        const end = K.baneAt(B3, B3.len); K.set('fartAt', p => p.x * 1000 > end.X + 5 || Math.abs(p.y * 1000 - end.Z) > 400 ? {kn:5} : null);
        t.ok(cap(B3.len - 20) > lim + 0.5 || K.baneV(B3, B3.len - 20) < lim, 'en grense rett fram som banen ikke går inn i, gjelder henne ikke', cap(B3.len - 20));
        K.set('fartAt', () => null); const v0 = cap(200); K.set('fartAt', fk0);
        // the two engines ask at the same places along the bane, wherever they last asked, so a limit ends at the same metre for both (22.12.2026:
        // out of Finnsnes one had her 5 knots 6 s longer, and only that one came to give way for a vessel an hour on)
        { K.set('fartAt', p => p.x * 1000 < zone ? {kn:5} : null); const leaves = from => { plF.b2.cap = null; for (let q = from; q < 460; q += 1) if (K.baneCap(plF, B3, q) > lim + 0.5) return q; return null; }; const L = [300, 303.7, 308.2, 311.9].map(leaves);
          t.ok(L.every(q => Math.abs(q - L[0]) < 1.01), 'fartsgrensa slutter på samme sted uansett hvor det sist ble spurt', L); K.set('fartAt', () => null); plF.b2.cap = null; }
        // restricted visibility: the safe speed in both engines, once a game minute
        const vis0 = K.sjvVisAt, ih0 = K.inHarbour, F = K.styrMem(plF).fog; K.set('inHarbour', () => false); K.set('sjvVisAt', () => 0.02); F.t = -1; const fog = cap(200); K.set('sjvVisAt', vis0); K.set('inHarbour', ih0); F.t = -1;
        t.ok(fog < v0 && fog > 0.4, 'i tett tåke går hun i sikker fart, også når spillet er lukket (regel 6 og 19 b)', [fog, v0]); } }
  } finally { FARB.w = null; FARB.test = null; }
}
