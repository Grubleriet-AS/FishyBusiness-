// None of the game's own boats lies in the player's berth or in the way in to it (steg 145, «Ferdig når» 3; Jonas' choice 1, 22.11.2026: «NPC-er legger
// aldri til i spillerens kaiplass eller vei inn»). Behind #autonav2 only: core/07-harbours.js berthKept, asked by npcBerths (Senja's fleet, the ocean ships) and
// by moorFree (the coast's boats, 05-vessels.js moorHarbour: at a quay, a dock or a buoy). A quay of 240 m along x with the water to +z and the harbour's point
// at its middle: faceReserved keeps 35 m to each side of it, and a boat of 38 m comes in over 57 m of water astern of her berth, so they lay in it.
export default function (t){
  const K = t.K, PLAN = K.get('PLAN'), MOOR = K.get('MOOR'), VEC = K.get('VEC'); K.set('S', K.newState()); const S = K.get('S'); K.ensureFleet();
  const keep = {}, put = (n, f) => { keep[n] = K.get(n); K.set(n, f); }, was = PLAN.on, P = K.PORTS[0], X = P.p.x * 1000, Z = P.p.y * 1000;
  const f = {id:'q1', x:X, z:Z, ux:1, uz:0, nx:0, nz:1, hl:120, kind:2, depth:20, real:true, free:true, res:[[-35, 35]]}, tile = {quays:[f], npc:[], molos:[]};
  put('vecTilesIn', () => [tile]); put('isLand', p => p.y * 1000 < Z); put('obsSegHit', () => null); put('unitHit', () => null); put('rorbuIn', () => []); put('quayOut', () => 0); put('coastIndexAt', () => tile); put('depthF', () => 20);
  // her berth: alongside in the middle, heading east (the quay to starboard is west; to port east), as berthPose gives it
  const L = ty => K.VESSELS[ty].len, B = ty => K.get('BEAM')[ty] || 3;
  put('berthPose', (pid, ty, kind) => pid !== P.id || (kind || 'main') !== 'main' ? null : {x:P.p.x, y:(Z + B(ty) / 2 + 0.4) / 1000, hd:Math.PI / 2, side:-1, face:{x:X, z:Z, ux:1, uz:0, nx:0, nz:1}, a:0, Lb:L(ty), Bb:B(ty)});
  // how much of a boat lies in her berth or the way in: samples of the hull against the water from her side of the quay a beam past her side, from her bow to one and a half lengths astern
  const inWay = (m, l, b, ty) => { let n = 0; const s = Math.sin(m.hd), c = Math.cos(m.hd); for (let i = -4; i <= 4; i++) for (let j = -2; j <= 2; j++){ const x = m.p.x * 1000 + s * i * l / 8 + c * j * b / 4 - X, z = m.p.y * 1000 - c * i * l / 8 + s * j * b / 4 - Z; if (x > -2 * L(ty) && x < L(ty) / 2 && z < 2 * B(ty) + 0.4) n++; } return n; };
  const ships = [1, 2, 3, 4].map(i => ({key:'n' + i, L:15, B:5, T:2})), lay = g => K.npcBerths(g, P.p, ships), sum = (v, ty) => Object.values(v).reduce((a, m) => a + inWay(m, 15, 5, ty), 0);
  const harbour = () => ({x:P.p.x, y:P.p.y, grounds:[], docks:[], boats:[-50, -70, 60, -45].map((a, i) => ({id:'c' + i, L:12, B:4.5, T:2, p:{x:(X + a) / 1000, y:(Z + 3) / 1000}, hd:Math.PI / 2}))});
  const moor = () => { const h = harbour(); tile.npc = [h]; MOOR.ver = 1; K.moorHarbour(h); return h.boats.map(b => b.moored); };
  const hits = (M, ty) => M.reduce((a, m) => a + (m && !m.none ? inWay(m, 12, 4.5, ty) : 0), 0);
  try {
    S.boat.type = 'ringnot38'; PLAN.on = false; const v0 = lay('t0'), m0 = moor();
    t.ok(Object.keys(v0).length === 4 && sum(v0, 'ringnot38') > 0 && hits(m0, 'ringnot38') > 0, '(uten flagget ligger havnas båter der de lå før, og noen av dem i veien inn til en båt på 38 m)', [sum(v0, 'ringnot38'), hits(m0, 'ringnot38')]);
    PLAN.on = true; const v1 = lay('t1'), m1 = moor();
    t.eq([sum(v1, 'ringnot38'), hits(m1, 'ringnot38')], [0, 0], 'ingen av spillets båter ligger i kaiplassen hennes eller veien inn til den');
    t.ok(Object.keys(v1).length === 4 && m1.every(m => m && !m.none), 'og alle har fått en annen plass i havna', [Object.keys(v1).length, m1.map(m => !!m && !m.none)]);
    { const all = Object.values(v1).map(m => m.p.x * 1000).sort((a, b) => a - b); t.ok(all.every((x, i) => !i || x - all[i - 1] >= 16), 'uten å ligge over hverandre', all.map(x => Math.round(x - X))); }
    // the same group asked again when the company has another boat: the skiff's berth is small, and the places are fixed again
    { const a = lay('t2'); S.boat.type = 'skiff'; const b = lay('t2'), n = L('skiff'); t.ok(sum(b, 'skiff') === 0 && Object.values(b).some((m, i) => Math.abs(m.p.x - Object.values(a)[i].p.x) > 0.001) && n < 10, 'med en liten båt er plassen hun trenger, liten, og havna er lagt på nytt', [sum(b, 'skiff'), n]); }
    // a boat of the company that is not the one bound now has her berth too
    { const v2 = JSON.parse(JSON.stringify(K.curVessel())); v2.id = 'v2'; v2.boat = Object.assign({}, S.boat, {type:'ringnot38'}); S.fleet.push(v2); const b = lay('t2'); t.eq(sum(b, 'ringnot38'), 0, 'den store båten rederiet har ute, har sin plass'); const k = K.berthKeep(); K.onVessel(v2, () => t.eq(K.berthKeep(), k, 'og det skiftes ikke fram og tilbake når flåten går gjennom')); S.fleet.length = 1; }
    // the new Autonav taken out (the share set down) with a boat still on a way it found: her berth stays free until she is there, also where it has slid along the quay and is not where berthPose puts her
    // now that the game has been opened again; and for a boat of the company that is out while another is the one bound (Codex on #1245, 02.01.2027: the ferries; the same for these)
    { S.boat.type = 'ringnot38'; const pl0 = S.plan, trip = dx => { const a = [X + dx - 400, Z + B('ringnot38') / 2 + 0.4, 0, 0, 0, 0], z = [X + dx, a[1], 0, 0, 0, 0], bn = K.baneBuild([a, z], Object.assign(K.baneBoat('ringnot38', 9), {end:true})), pl = {wps:[{x:z[0] / 1000, y:z[1] / 1000, port:P.id, fish:0}], idx:0, speed:9}; return K.planInto(pl, {pts:K.banePts(bn), bane:bn}, 0, 1); };
      const at = (v, dx) => Object.values(v).reduce((a, m) => { const s = Math.sin(m.hd), c = Math.cos(m.hd); for (let i = -4; i <= 4; i++) for (let j = -2; j <= 2; j++){ const x = m.p.x * 1000 + s * i * 15 / 8 + c * j * 5 / 4 - X - dx, z = m.p.y * 1000 - c * i * 15 / 8 + s * j * 5 / 4 - Z; if (x > -2 * L('ringnot38') && x < L('ringnot38') / 2 && z < 1.5 * B('ringnot38')) a++; } return a; }, 0);
      PLAN.on = false; S.plan = trip(0); const u0 = lay('t4'); S.plan = trip(75); const u1 = lay('t5'), k1 = K.berthKeep(); K.onVessel(S.fleet[0], () => t.eq(K.berthKeep(), k1, 'og det skifter ikke når flåten går gjennom'));
      t.eq([at(v0, 0) > 0, at(u0, 0), at(v0, 75) > 0, at(u1, 75), Object.keys(u1).length >= 3], [true, 0, true, 0, true], 'andelen satt ned midt i en tur: kaiplassen hun er på vei til, holdes fri, også en som har glidd langs kaia');
      S.plan.idx = S.plan.wps.length; t.eq(K.berthKeep(), 0, 'og når turen er over, er havna som den var'); S.plan = pl0; }
    PLAN.on = false; t.eq(JSON.stringify(lay('t3')), JSON.stringify(v0), 'uten flagget igjen: plassene er nøyaktig som før'); t.eq(K.berthKeep(), 0, 'og versjonen havnene ligger på, er den gamle');
  } finally { PLAN.on = was; for (const n in keep) K.set(n, keep[n]); VEC.ver++; }
  // An express boat that slackened off for the player's boat is behind the timetable, and is shown where the timetable had her a while ago. What she does there
  // is from that hour as well: her speed, whether she lies at a quay, and the quay she is bound for. (The bench, 31.12.2026, bru-sorsund with the 75 m boat:
  // the timetable had her at the quay, so she was shown as moored at 0 knots while she came at 48, through the boat Autonav held still for nothing.)
  { const np0 = K.npcStates, T0 = 100, run = 36, km = run * K.NM / 60, way = H => { const m = (H - T0) * 60; return m < 10 ? {id:'j1', type:'ferry', name:'MS Prøve', p:{x:500, y:900 - km * m}, hd:0, v:run, L:27, B:9, dock:{x:500, y:900 - km * 10, t:(10 - m) / 60}} : {id:'j1', type:'ferry', name:'MS Prøve', p:{x:500, y:900 - km * 10}, hd:0, v:0, L:27, B:9}; };
    const E = {id:'j1', side:1, nx:1, ny:0, tgt:0.2, rate:40, t0:T0 + 7 / 60, t1:T0 + 10 / 60, why:'15', slow:true, ease:false, f:0.35, v:run}, at = m => { const H = T0 + m / 60, n = way(H); n.cls = K.colregCls(n); return K.sjvPose(n, E, H); };
    const seen = m => { const a = at(m), b = at(m + 0.05); return (a.p.y - b.p.y) / (0.05 / 60) / K.NM; };
    try { K.set('npcStates', H => [way(H)]); for (const on of [false, true]){ PLAN.on = on; const f = on ? ' (med flagget)' : '';
      const s = at(9), c = at(10.5), e = at(20);
      t.ok(seen(10.5) > 40 && Math.abs(c.v - seen(10.5)) < 0.5 && c.cls === 'pow', 'ei ferje som henter inn ruta, viser farten hun går i, ikke at hun ligger ved kai' + f, [c.v, seen(10.5), c.cls]);
      t.ok(Math.abs(s.v - seen(9)) < 0.5, 'og farten mens hun holder igjen' + f, [s.v, seen(9)]);
      t.ok(c.dock && Math.abs(c.p.y - c.v * K.NM * c.dock.t - c.dock.y) < 0.01, 'med kaia hun er på vei til, og når hun er der med den farten' + f, c.dock);
      t.ok(e.v === 0 && e.cls === 'moor' && !e.dock, 'når hun er i rute, ligger hun ved kaia' + f, [e.v, e.cls]); }
    } finally { K.set('npcStates', np0); PLAN.on = was; } }
}
