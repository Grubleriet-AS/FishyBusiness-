// Hovedleden (core/17e-hovedled.js; Autonav 2.0 F4, steg 144): the net of fairways a long way is taken over. The search against a small
// net that is known: a boat too broad, too deep or too high for the short way goes the other, one that has the water only slowly goes
// slowly, none turns where she has no room to swing; the file read back as it was written; and the baked net itself, whole along the coast.
import { readFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
export default async function (t){
  const K = t.K, D = [1.2, 1.7, 2.6, 3.5, 4.5, 5.2, 6.5, 8, 9.4];
  // a net from places and legs [a, b, {w (m, the same at every depth down to dm, 0 below it), dm (m), u (m)}]
  const net = (P, L) => { const m = L.length, k = D.length, W = new Uint8Array(m * k), DM = new Uint8Array(m), U = new Uint8Array(m);
    L.forEach(([, , o = {}], i) => { const w = o.w == null ? 60 : o.w, dm = o.dm == null ? 12.7 : o.dm; for (let c = 0; c < k; c++) W[i * k + c] = D[c] <= dm ? w : 0; DM[i] = Math.floor(dm * 10); U[i] = o.u == null ? 255 : o.u * 4; });
    return K.hledNet({n:P.length, m, D, v:'t', X:Int32Array.from(P.map(p => p[0])), Y:Int32Array.from(P.map(p => p[1])), A:Uint16Array.from(L.map(l => l[0])), B:Uint16Array.from(L.map(l => l[1])), W, DM, U}); };
  const BOAT = {skiff:{L:5.9, B:2.45, T:0.6, R:12, sq:0, air:2.1}, kyst21:{L:21, B:7.2, T:3.4, R:42, sq:0.4, air:7.35}, pelagisk:{L:75, B:15.5, T:7.5, R:150, sq:1.1, air:16}};
  const way = (N, b, s = 0, g = 3) => { const q = K.hledNeeds(D, b, b.sq, 2, b.R, 3); q.t = K.hledTurns(N, q, b, b.sq); const open = K.hledOpen(N, q, () => b.air + 1), at = (p, c) => { const o = []; for (let a = N.off[p]; a < N.off[p + 1]; a++){ const i = N.adj[a]; if (open[i]) o.push({i, d:(N.A[i] === p) === (c === 's') ? 0 : 1, x:N.X[p], z:N.Y[p], c:0}); } return o; };
    const P = K.hledPath(N, q, open, at(s, 's'), at(g, 'g')); return P && {P, q, open, legs:P.legs.map(l => l[0]).join(','), pts:K.hledPts(N, q, open, P)}; };
  // from 0 to 3: the short way over 1 (legs 0, 1, 2), or the long one round over 4 and 5 (legs 3, 4, 5)
  const P = [[0, 0], [2000, 0], [4000, 0], [6000, 0], [1000, 3000], [5000, 3000]], ring = o => net(P, [[0, 1], [1, 2, o], [2, 3], [0, 4], [4, 5], [5, 3]]);
  const {skiff, kyst21, pelagisk} = BOAT;
  t.eq(way(ring({}), pelagisk).legs, '0,1,2', 'åpent: den korte veien, også for båten på 75 m');
  t.near(way(ring({}), pelagisk).P.len, 6000, 0.5, 'så lang som den er');
  // too broad: 7 m to each side takes the 21 m vessel (3.6 + 2), not the ship (7.75 + 2)
  t.eq(way(ring({w:7}), kyst21).legs, '0,1,2', 'smalt sund, 7 m til hver side: kystbåten på 21 m går gjennom');
  t.eq(way(ring({w:7}), pelagisk).legs, '3,4,5', 'og båten på 75 m, som er for bred, går utenom');
  t.eq(way(ring({w:5}), kyst21).legs, '3,4,5', '5 m til hver side: også kystbåten går utenom');
  t.eq(way(ring({w:5}), skiff).legs, '0,1,2', 'men skiffen går gjennom');
  // too deep
  t.eq(way(ring({dm:3.6}), kyst21).legs, '3,4,5', '3,6 m vann: kystbåten, som stikker 3,4 m, går utenom');
  t.eq(way(ring({dm:3.6}), skiff).legs, '0,1,2', 'og skiffen rett over');
  t.eq(way(ring({dm:8}), pelagisk).legs, '0,1,2', '8 m vann: båten som stikker 7,5 m har vannet når hun går sakte');
  const slow = way(ring({dm:8}), pelagisk); t.eq(Array.from(slow.open).join(','), '1,2,1,1,1,1', 'og bare sakte');
  t.ok(slow.pts.length === 4 && slow.pts[1][3] === 0 && slow.pts[2][3] === K.BANE.vSlow && slow.pts[3][3] === 0, 'farten er satt ned på etappen og bare der', slow.pts);
  t.eq(way(ring({dm:6.5}), pelagisk).legs, '3,4,5', '6,5 m: utenom');
  // too high
  t.eq(way(ring({u:12}), kyst21).legs, '0,1,2', 'bru på 12 m: kystbåten under');
  t.eq(way(ring({u:12}), pelagisk).legs, '3,4,5', 'og den høye båten utenom');
  t.eq(way(ring({u:8}), kyst21).legs, '3,4,5', 'bru på 8 m: ikke kystbåten heller, hun skal ha en meter klar');
  // no way at all
  const cut = net(P.slice(0, 4), [[0, 1], [1, 2, {w:5}], [2, 3]]); t.ok(way(cut, pelagisk) === null && way(cut, skiff) !== null, 'ingen vei utenom: ingen vei for den som er for bred');
  // a turn she has no room to swing in: a right angle between two legs 14 m wide to each side, the other way round it wide and longer
  const T = [[0, 0], [2000, 0], [2000, 2000], [0, 4500], [2000, 4500]], hook = w => net(T, [[0, 1, {w}], [1, 2, {w}], [0, 3], [3, 4], [4, 2]]);
  t.eq(way(hook(60), kyst21, 0, 2).legs, '0,1', 'rett vinkel i åpent vann: rundt hjørnet');
  t.eq(way(hook(60), pelagisk, 0, 2).legs, '0,1', 'også båten på 75 m');
  t.eq(way(hook(14), kyst21, 0, 2).legs, '0,1', 'rett vinkel i en renne 14 m til hver side: kystbåten svinger krappere');
  t.eq(way(hook(14), pelagisk, 0, 2).legs, '2,3,4', 'båten på 75 m får ikke svingt der, og går utenom');
  // (sailed: her whole outline along the one leg, the arc and the other, each point's distance to the nearest leg's line, 2 m to the sides to spare)
  { const out = (b, f, r) => { const T = r * Math.tan(f / 2), cx = -T, cz = r, legD = (x, z) => Math.min(Math.hypot(x - Math.max(-2000, Math.min(0, x)), z), (() => { const u = Math.max(0, Math.min(2000, x * Math.cos(f) + z * Math.sin(f))); return Math.hypot(x - u * Math.cos(f), z - u * Math.sin(f)); })()); let m = 0;
      for (let s = -b.L; s <= r * f + b.L; s += 1){ const a = Math.max(0, Math.min(f, s / r)), d = s < 0 ? s : Math.max(0, s - r * f), X = cx + r * Math.sin(a) + d * Math.cos(a), Z = cz - r * Math.cos(a) + d * Math.sin(a);
        for (let u = -b.L / 2; u <= b.L / 2 + 1e-9; u += b.L / 40) for (const v of [-b.B / 2, b.B / 2]) m = Math.max(m, legD(X + u * Math.cos(a) - v * Math.sin(a), Z + u * Math.sin(a) + v * Math.cos(a))); }
      return m; };
    let bad = [], got = 0, near = 9; for (const b of [skiff, kyst21, pelagisk]){ const q = K.hledNeeds(D, b, b.sq, 2, b.R, 3); for (const f of [0.05, 0.1, 0.2, 0.35, 0.5, 0.8, 1, 1.5, 2, 2.3]) for (let w = Math.ceil(q.clr); w <= 60; w += 3) for (const l of [20, 60, 1000]){ const r = K.hledTurn(q, f, w, l); if (!r) continue; got++; const o = out(b, f, r) + 2; near = Math.min(near, w - o); if (o > w + 0.05) bad.push([b.L, f, w, l, +r.toFixed(1), +o.toFixed(1)]); } }
    t.ok(!bad.length && got > 300, 'skroget med endene holder seg innenfor bredden i hver sving hun får', bad.length ? bad.slice(0, 5) : got); t.ok(near < 0.3, 'og svingen er ikke stengt når det er plass: den trangeste har under 0,3 m igjen', near);
    t.ok(K.hledTurn(K.hledNeeds(D, pelagisk, 1.1, 2, 150, 3), 3, 60, 1000) === 0, 'og hun snur aldri helt rundt i leden'); }
  // a turn the widths shut and the whole hull was swept free round (N.boats, TI, TJ, TK): hers when she is no bigger than the boat it was swept with
  { const N = hook(14), S = b => [b.L, b.B, b.T, b.sq, b.R], legs = (b, boats, k = 0) => { Object.assign(N, {boats, TI:Uint16Array.of(0), TJ:Uint16Array.of(1), TK:Uint8Array.of(k)}); const w = way(N, b, 0, 2); return w && w.legs; };
    t.eq(legs(pelagisk, []), '2,3,4', 'ingen svinger prøvd: utenom som før'); t.eq(legs(pelagisk, [S(pelagisk)], 3), '0,1', 'svingen prøvd fri med henne: rundt hjørnet');
    t.eq(legs(pelagisk, [S(kyst21)]), '2,3,4', 'prøvd med en mindre båt: ikke hennes'); t.eq(legs({...pelagisk, L:70}, [S(pelagisk)], 3), '0,1', 'prøvd med en større: også hennes');
    const q = K.hledNeeds(D, pelagisk, pelagisk.sq, 2, pelagisk.R, 3); legs(pelagisk, [S(pelagisk)], 3); t.near(K.hledTurns(N, q, pelagisk, pelagisk.sq).get(1), 150 / 8, 1e-9, 'med radien den ble prøvd med'); }
  // the way in from the net is a clear detour for her: another place is asked, and where there is none better the detour stands
  { const e = {far:[], S:[{x:0, z:0, c:1000, c0:1000}, {x:500, z:0, c:1400, c0:1400}, {x:9000, z:0, c:7000, c0:7000}]}, at = e.S[0];
    t.eq(K.hledFar(e, 3400, 1000, [0, 0], at), false, 'litt lenger enn kartet sa: hun tar den'); t.eq(e.S.map(q => q.c).join(','), '1000,1400,7000', 'og ingenting er dyrere');
    t.eq(K.hledFar(e, 9000, 1000, [0, 0], at), true, 'en klar omvei: spør på nytt'); t.eq(e.S.map(q => q.c).join(','), '9000,9400,7000', 'og stedene rundt koster det omveien koster, så det andre stedet er nærmest');
    t.eq(K.hledFar(e, 9000, 1000, [0, 0], at), false, 'samme sted en gang til: det finnes ikke noe kortere, og omveien står'); }
  // the chart has water through a sound she cannot take: every place whose way by the chart goes through it costs the detour, not only those by the one tried
  { const e = {far:[], S:[{x:0, z:9000, c:9000, c0:9000}, {x:0, z:14000, c:14000, c0:14000}, {x:12000, z:0, c:15000, c0:15000}]};
    K.hledFar(e, 42000, 9000, [0, 9000], e.S[0]); t.eq(e.S.map(q => q.c).join(','), '42000,47000,15000', 'stedene bak sundet koster omveien, også fem kilometer lenger bak; det på den andre siden av øya ikke');
    const c = {S:[1600, 5000, 9000].map(c0 => ({c0}))}, f = {S:[9000, 14000, 16000].map(c0 => ({c0}))};
    t.eq(K.hledClose(c, 6000) + ':' + c.S.length, 'true:2', 'nær kaia: de innenfor seks kilometer'); t.eq(K.hledClose(c, 6000), false, 'og ingen flere å ta bort andre gang');
    t.eq(K.hledClose(f, 6000) + ':' + f.S.length, 'false:3', 'ingen så nær: alle står'); }
  // on to the same leg and off it again, and never backwards along it
  { const N = net([[0, 0], [9000, 0]], [[0, 1]]), q = K.hledNeeds(D, skiff, 0, 2, 12, 3), o = K.hledOpen(N, q, () => 3), e = (x, d) => ({i:0, d, x, z:0, c:100}), both = x => [e(x, 0), e(x, 1)], a = K.hledPath(N, q, o, both(1000), both(8000)), b = K.hledPath(N, q, o, both(8000), both(1000));
    t.near(a.len, 7200, 0.5, 'av og på samme etappe'); t.near(b.len, 7200, 0.5, 'og motsatt vei'); t.eq([a.legs[0][1], b.legs[0][1]].join(','), '0,1', 'med riktig retning'); }
  // a leg cut in parts on one line is one straight way
  { const w = way(net([[0, 0], [1000, 333], [2000, 667], [3000, 1000]], [[0, 1], [1, 2], [2, 3]]), kyst21); t.eq(w.pts.length, 2, 'en etappe delt i tre er én rett strek'); }

  // on to the net and off it: how far it is over the water of the chart's cells (100 m): a chart of 80 x 40 cells with a wall of land
  // across it at 4000 m, open at its lower end, and a pond by the wall no way leads out of
  { const W = 80, H = 40, v = new Uint8Array(W * H).fill(1); for (let j = 0; j < 30; j++) v[j * W + 40] = 0; for (const [i, j] of [[8, 4], [9, 4], [10, 4], [8, 5], [10, 5], [8, 6], [9, 6], [10, 6]]) v[j * W + i] = 0;
    const co = {W, H, c:100, v, x0:0, z0:0}, F = K.hledField(co, 2050, 550, 300), straight = F.at(3550, 550), round = F.at(4550, 550);
    t.near(straight, 1500, 1, 'rett bort over åpent vann'); t.ok(round > 5000 && round < 6500, 'rundt enden av landet, ikke gjennom det', Math.round(round)); t.eq(F.at(4050, 550), Infinity, 'land er ikke vann'); t.eq(F.at(-50, 550), Infinity, 'og utenfor kartet vet det ingenting');
    t.ok(Math.abs(F.at(4050, 550, 200) - (1900 + 100)) < 60, 'en kai på land: fra vannet like ved', F.at(4050, 550, 200));
    t.eq(K.hledField(co, 950, 550, 40).at(3550, 550), Infinity, 'fra en innestengt lomme kommer hun ikke ut'); t.ok(K.hledField(co, 950, 550, 300).at(3550, 550) < 3000, 'med start fra vannet 300 m rundt gjør hun det');
    // a leg: every place on it by HLED.sample, both ways, none nearer than HLED.start
    const N = net([[2050, 3500], [7950, 3500]], [[0, 1]]), q = K.hledNeeds(D, skiff, 0, 2, 12, 3), S = K.hledNear(N, K.hledOpen(N, q, () => 3), co, F, 2050, 550, false, []);
    t.ok(S.length > 20 && S.every(e => Math.hypot(e.x - 2050, e.z - 550) >= K.HLED.start && e.c > 0 && e.c < Infinity) && S.some(e => e.d === 0) && S.some(e => e.d === 1), 'påkjøringene langs en etappe, begge veier', S.length);
    { const N2 = net([[50, 1550], [3950, 1550]], [[0, 1]]), S2 = K.hledNear(N2, K.hledOpen(N2, q, () => 3), co, F, 2050, 550, false, []); t.ok(S2.length > 4 && S2.every(e => Math.hypot(e.x - 2050, e.z - 550) >= K.HLED.start), 'en led som går forbi 1 km fra kaia: ikke på den før hun er 1,5 km unna', S2.length); }
    t.ok(K.hledNear(N, K.hledOpen(N, q, () => 3), co, F, 2050, 550, false, [[2050, 3500]]).every(e => Math.hypot(e.x - 2050, e.z - 3500) >= 1000), 'ikke ved et sted som er prøvd før');
    // out along the way as long as the way straight there is as short: from (2050, 550) over (2050, 3500) and on to the right
    const o = K.hledOut([[2050, 3500], [7950, 3500]], F, F.at(2050, 3500) * 0.96); t.ok(o.k === 0 && o.x > 2050 && o.d <= K.HLED.near, 'møtestedet flyttes utover leden, så hun ikke går inn til nærmeste sted først', o); }
  // where the ways meet: a turn near the place she comes on to the net is swept with the way there, the arc and all
  { const B = K.baneBuild([[0, 0, 0, 0], [600, 0, 0, 0], [600, 5000, 0, 0]], {R:200, vmax:10, stop:v => 10 * v, end:true}), c = B.P.find(p => p.k === 'a'), a = K.hledAlong(B, [600, 0], true), b = K.hledAlong(B, [600, 0], false);
    t.near(a, c.s0 + c.len, 0.1, 'på vei ut regnes svingen med til buen er ferdig'); t.near(b, c.s0, 0.1, 'på vei inn fra der den begynner'); t.near(K.hledAlong(B, [600, 5000], true), B.len, 0.1, 'og siste sted er enden'); }
  // when the net is asked: a long way first, a shorter one only where the planner's own search gives up, never for the net's own ends
  { const at = km => [{x:0, y:0}, {x:km, y:0}], w = (km, o) => K.hledWant(...at(km), o), m = (km, o) => K.hledMay(...at(km), o);
    t.eq([w(31), w(29), m(29), m(4), m(0.9)].join(), 'true,false,true,true,false', 'over 30 km nettet først, fra 1 km når planleggeren gir opp');
    t.ok([{near:true}, {net:false}, {soft:1}, {keep:true}].every(o => !w(100, o) && !m(100, o)), 'aldri for nettets egne ender eller planleggerens andre forsøk'); }

  // the way in from the net searched with a limit: where it stops there, a place nearer the quay is tried and the same search is not done over for another
  // hour or to its end. The chart here is all water; the fairway goes 20 km past the quay, 9 km off, and a branch leads to 4 km from it, a long way round
  { const was = ['planBane', 'planCoarseG', 'mapNeed', 'farbBlocks', 'hledJoin', 'lnetLoad'].map(n => [n, K.get(n)]), asked = [], net0 = K.HLED.net, quay = [60000, 9000];
    const nt = net([[2000, 0], [60000, 0], [80000, 0], [80000, 9000], [64000, 9000]], [[0, 1], [1, 2], [2, 3], [3, 4]]);
    try { K.set('mapNeed', async () => {}); K.set('farbBlocks', async () => {}); K.set('lnetLoad', async () => {});
      let wall = false; K.set('planCoarseG', function* (x, z, x2 = x, z2 = z){ const c = 200, W = 150 + Math.round(Math.max(Math.abs(x2 - x), Math.abs(z2 - z)) / c), x0 = Math.round(Math.min(x, x2) / c - 75) * c, v = new Uint8Array(W * W).fill(1); if (wall && x2 !== x) for (let j = 0; j < W; j++) v[j * W + Math.round((15000 - x0) / c)] = 2; return {x0, z0:Math.round(Math.min(z, z2) / c - 75) * c, c, W, H:W, v}; });
      // (the planner: a reef between the fairway and the quay, so from there the way in is 40 km and the search for it large; from the branch it is short)
      K.set('planBane', async (a, b, ty, o) => { const inn = !o.from && Math.hypot(b.x * 1000 - quay[0], b.y * 1000 - quay[1]) < 1, d = Math.hypot(a.x - b.x, a.y - b.y) * 1000, reef = inn && a.y * 1000 < 4000; if (inn) asked.push([Math.round(a.x), Math.round(a.y), !!o.brief]);
        if (reef && o.brief) return {why:['for stort'], cause:'grunt', far:true}; return {bane:{len:reef ? 40000 : d, time:1000, Q:[[a.x * 1000, a.y * 1000], [b.x * 1000, b.y * 1000]]}, havn:{drop:[], why:[], n:0, ban:0}, shut:[], tiles:0, tries:0, exp:0}; });
      K.set('hledJoin', async (Ra, pts, Rb) => { let l = Ra.bane.len + Rb.bane.len; for (let i = 1; i < pts.length; i++) l += Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]); return {bane:{len:l, P:[{k:'l', ax:0, az:0, bx:l, bz:0, psi:0, len:l, s0:0}], Q:[[0, 0], [l, 0]], net:{s0:0, s1:l}}}; });
      K.HLED.net = nt; const R = await K.get('hledBane')({x:0, y:0.5}, {x:quay[0] / 1000, y:quay[1] / 1000}, 'kyst21', {from:{x:0, y:0.5}, hour:0});
      t.ok(R.bane && R.bane.len > 95000 && R.bane.len < 110000, 'inn ved stikkveien, den lange veien rundt på nettet', R.bane ? R.bane.len : R.why); t.eq(asked.map(q => q[2] ? 'med tak' : 'uten').join(','), 'med tak,med tak', 'to innseilinger spurt, begge med taket: revet én gang, og så fra stikkveien', asked);
      // (the way in is the same whatever is asked about it: 40 km round for 9, with the limit and without, and at the hour she comes, where the water is next to the same. By Grimstad with the purse seiner it was asked for five times)
      { const low = K.get('planLowWater'), once = async rise => { const n = []; K.set('planLowWater', (H, hrs) => ({Hmin:H, lv:hrs < 2 ? rise : 0})); K.set('planBane', async (a, b, ty, o) => { const inn = !o.from && Math.hypot(b.x * 1000 - quay[0], b.y * 1000 - quay[1]) < 1, d = Math.hypot(a.x - b.x, a.y - b.y) * 1000; if (inn) n.push(Math.round(a.x) + ' ' + o.hrs); return {bane:{len:inn ? 40000 : d, time:1000, Q:[[a.x * 1000, a.y * 1000], [b.x * 1000, b.y * 1000]]}, havn:{drop:[], why:[], n:0, ban:0}, shut:[], tiles:0, tries:0, exp:0}; });
          const R = await K.get('hledBane')({x:0, y:0.5}, {x:quay[0] / 1000, y:quay[1] / 1000}, 'kyst21', {from:{x:0, y:0.5}, hour:0}); return [!!(R && R.bane), n.length, new Set(n).size, n.filter(s => s.endsWith(' 1.5')).length]; };
        try { const [a, b] = [await once(0.1), await once(2)]; t.ok(a[0] && a[1] === a[2] && !a[3], 'samme innseiling spørres det om én gang, og ikke for en annen time når vannet er det samme', a); t.ok(b[0] && b[1] === b[2] && b[3] > 0, 'men der tidevannet betyr noe, spørres det for timen hun kommer', b); } finally { K.set('planLowWater', low); } }
      // the whole way searched by the planner as well, where the net's is a clear detour: always with the limit before it has tried, and once it has given up
      // only against a way clearly longer than the chart's (30 km here, the net's 35 and 47). It took 110 s, Sommarøy to Husøy, for nothing
      const whole = async (up, late) => { const seen = []; K.set('planBane', async (a, b, ty, o) => { const near = !!o.near; if (!near) seen.push((o.brief ? 'med tak' : 'uten') + (o.turn ? ' fra den andre enden' : '') + (o.under > 1000 ? '' : ' uten å vite hvor lang nettets vei er')); const d = Math.hypot(a.x - b.x, a.y - b.y) * 1000; return near ? {bane:{len:d, time:1000, Q:[[a.x * 1000, a.y * 1000], [b.x * 1000, b.y * 1000]]}, havn:{drop:[], why:[], n:0, ban:0}, shut:[], tiles:0, tries:0, exp:0} : {why:['for stort'], cause:'grunt', far:true}; });
        K.HLED.net = net([[3000, 0], [3000, up], [27000, up], [27000, 0]], [[0, 1], [1, 2], [2, 3]]); const R = await K.get('hledBane')({x:0, y:0.5}, {x:30, y:0.5}, 'kyst21', {from:{x:0, y:0.5}, hour:0}, late); return [Math.round(R.bane.len / 1000), seen.join(',')]; };
      const W = [await whole(5000, false), await whole(5000, true), await whole(6500, true), await whole(11000, true)]; t.eq(W.map(w => w[1]).join('|'), 'med tak||med tak fra den andre enden|med tak fra den andre enden,uten', 'hele veien søkt også uten nettet: ' + W.map(w => w[0] + ' km').join(', '), W);
      // (and where the chart's cells see no way between the two at all, a sound narrower than they are: held against the straight line, with the limit only)
      wall = true; const Y = [await whole(1500, true), await whole(6500, true), await whole(11000, true)]; wall = false; t.eq(Y.map(w => w[1]).join('|'), '|med tak fra den andre enden|med tak fra den andre enden', 'kartets ruter ser ingen vei: hele veien søkt likevel, bare med tak: ' + Y.map(w => w[0] + ' km').join(', '), Y);
      // (in two rounds, opt.later: the net's way at once and nothing searched; the same search as above when R.more is asked, with its way of being stopped, and the net's again where that has nothing)
      { let n = 0, len = 0, o2 = null; K.set('planBane', async (a, b, ty, o) => { if (!o.near){ n++; o2 = o; return len ? {bane:{len}} : {why:['for stort'], cause:'grunt', far:true}; } const d = Math.hypot(a.x - b.x, a.y - b.y) * 1000; return {bane:{len:d, time:1000, Q:[[a.x * 1000, a.y * 1000], [b.x * 1000, b.y * 1000]]}, havn:{drop:[], why:[], n:0, ban:0}, shut:[], tiles:0, tries:0, exp:0}; });
        K.HLED.net = net([[3000, 0], [3000, 6500], [27000, 6500], [27000, 0]], [[0, 1], [1, 2], [2, 3]]); const go = later => K.get('hledBane')({x:0, y:0.5}, {x:30, y:0.5}, 'kyst21', {from:{x:0, y:0.5}, hour:0, later}, true), off = () => false, R = await go(true); t.ok(R.bane.len > 35000 && !n && typeof R.more === 'function', 'i to runder: nettets vei med en gang, uten å søke', [R.bane.len, n]);
        const Q = await R.more(off); t.ok(Q === R && n === 1 && o2.off === off && !o2.later && o2.under === R.bane.len, 'og søket når det bes om; finner det ingenting, er nettets hennes', [n, o2 && o2.later]); len = 31000; t.eq([(await R.more()).bane.len, (await go(false)).bane.len].join(), '31000,31000', 'og finner det en kortere, er den det, i én runde som i to');
        // (opt.than: only a way shorter than that, by the net's own count, is planned at all; and the ready ways and the search for less are not asked, for they have been)
        let ends = 0, ready = 0; const hr = K.get('hledReady'); K.set('hledReady', async () => { ready++; return null; }); n = 0; K.set('planBane', async (a, b, ty, o) => { if (o.near) ends++; else n++; const d = Math.hypot(a.x - b.x, a.y - b.y) * 1000; return {bane:{len:d, time:1000, Q:[[a.x * 1000, a.y * 1000], [b.x * 1000, b.y * 1000]]}, havn:{drop:[], why:[], n:0, ban:0}, shut:[], tiles:0, tries:0, exp:0}; });
        try { const at = than => K.get('hledBane')({x:0, y:0.5}, {x:30, y:0.5}, 'kyst21', {from:{x:0, y:0.5}, hour:0, than}), no = await at(33000), e0 = ends, yes = await at(60000); t.ok(no === null && e0 === 0 && yes && yes.bane && ends === 2 && !ready && !n, 'nettet spurt etter en kortere: ingenting planlagt der den ikke er det', [no && no.why, e0, ends, ready, n]); } finally { K.set('hledReady', hr); } }
      // once the planner has given up: the net round one end is a fjord of its own, shut to her at the mouth (Svelvik), so the places farther out are taken as well;
      // and where the two ends meet on the net's way (Arendal), all of that way is hers. Before the planner has tried it is asked instead
      const over = async (P, L, bx, late, no) => { const ends = []; K.set('planBane', async (a, b, ty, o) => { const d = Math.hypot(a.x - b.x, a.y - b.y) * 1000; if (!o.near) return {why:['for stort'], cause:'grunt', far:true}; ends.push(o.from ? [Math.round(b.x), Math.round(b.y)] : [Math.round(a.x), Math.round(a.y)]); if (no && d > no) return {why:['for trangt'], cause:'trangt', at:[0, 0]};
          return {bane:{len:d, time:1000, Q:[[a.x * 1000, a.y * 1000], [b.x * 1000, b.y * 1000]]}, havn:{drop:[], why:[], n:0, ban:0}, shut:[], tiles:0, tries:0, exp:0}; });
        K.HLED.net = net(P, L); const R = await K.get('hledBane')({x:0, y:0.5}, {x:bx, y:0.5}, 'kyst21', {from:{x:0, y:0.5}, hour:0}, late); return R && R.bane ? ends.join(' til ') + ', ' + Math.round(R.bane.len / 1000) + ' km' : 'ingen'; };
      t.eq(await over([[2000, 0], [4000, 0], [10000, 0], [50000, 0]], [[0, 1], [2, 3]], 52, true), '15,0 til 37,0, 52 km', 'fjorden innenfor er et nett for seg: ut til det utenfor');
      const loop = [[[1000, 0], [1000, -3000], [4000, -3000], [4000, 0]], [[0, 1], [1, 2], [2, 3]], 5]; t.eq(await over(...loop, true) + ' | ' + await over(...loop, false), '1,-1 til 4,-1, 11 km | ingen', 'endene møtes: hele nettveien når planleggeren har gitt opp');
      // no way for her from the place it was moved out to (more than 4 km from the end): the net's own place nearer is asked next, not the same one again
      t.eq(await over([[2000, 500], [26000, -3700], [50000, 500]], [[0, 1], [1, 2]], 52, false, 4000), '6,0 til 2,0 til 46,0 til 50,0, 53 km', 'ingen vei fra stedet lenger ute: nettets eget sted, ikke det samme en gang til');
    } finally { for (const [n, f] of was) K.set(n, f); K.HLED.net = net0; } }

  // a search with a limit that comes to it is not done over in two other ways, each as long: the net is asked at once. One that says «too shallow» has its second
  // and third as before, and as soon as one of those comes to its limit the net is asked
  { const PLAN = K.get('PLAN'), was = ['planWorker', 'mapNeed', 'farbBlocks', 'farbNeed', 'farbCoast', 'planCoarseG', 'planZones', 'hledBane'].map(n => [n, K.get(n)]);
    try { for (const n of ['mapNeed', 'farbBlocks', 'farbNeed']) K.set(n, async () => {}); K.set('farbCoast', () => 50); K.set('planCoarseG', function* (){ return null; }); K.set('planZones', () => null);
      const ask = async (opt, ...say) => { const log = []; K.set('hledBane', async () => { log.push('nettet'); return {bane:{len:1}}; });
        K.set('planWorker', () => ({postMessage:m => { let r = {}; if (m.op === 'start'){ log.push(m.J.soft ? m.J.side ? 'grunt vann koster' : 'uten ring' : 'søk'); r = Object.assign({cause:'grunt', at:[0, 0], exp:1}, {why:say[Math.min(say.length, log.length) - 1]}); } setTimeout(() => PLAN.wait.get(m.id)(r), 0); }}));
        await K.get('planBane')({x:500, y:500}, {x:512, y:500}, 'kyst21', Object.assign({hour:0}, opt)); return log.join(', '); };
      t.eq(await ask({}, 'for langt'), 'søk, nettet', 'taket nådd med en gang: rett til nettet'); t.eq(await ask({}, 'ingen vei', 'for langt'), 'søk, grunt vann koster, nettet', 'for grunt, og så taket: nettet, uten det tredje søket');
      t.eq(await ask({}, 'ingen vei'), 'søk, grunt vann koster, uten ring', 'for grunt i alle tre: ingen grunn til å spørre nettet'); t.eq(await ask({near:true, brief:true}, 'for langt'), 'søk', 'enden av en lang vei: ett søk, så et annet sted på nettet');
      t.eq(await ask({net:false}, 'for langt'), 'søk, grunt vann koster, uten ring', 'uten tak og uten nett: alle tre, som før');
      // a search that has ways and touches on each of them till it gives up (a shallow sound by Stavanger) has not seen all there is: the net is asked, also where it was the third
      { const more = ['baneFriG', 'planSweepOpt'].map(n => [n, K.get(n)]); try { K.set('farbNeed', async () => true); K.set('planSweepOpt', () => ({}));
        const gives = async (none, opt, net = true) => { const log = []; let n = 0; K.set('hledBane', async () => { log.push('nettet'); return net ? {bane:{len:1}} : null; }); let free = false; K.set('baneFriG', function* (B){ return free ? null : {what:'grunn', id:'10,' + n++, x:506000, z:500000, px:506000, pz:500000, s:B.len / 2, i:0, keel:-1}; });
          K.set('planWorker', () => ({postMessage:m => { let r = {}; const back = PLAN.J && PLAN.J.a[0] > PLAN.J.b[0]; if (m.op === 'start') log.push(back ? 'søk fra målet' : 'søk'); if (m.op === 'start' || m.op === 'block') r = log.length <= none ? {why:'ingen vei', cause:'trangt', at:[0, 0], exp:1} : {path:back ? [[512000, 500000], [500000, 500000]] : [[500000, 500000], [512000, 500000]], exp:1, h0:12000}; if (back && !net) free = true; setTimeout(() => PLAN.wait.get(m.id)(r), 0); }}));
          const R = await K.get('planBane')({x:500, y:500}, {x:512, y:500}, 'kyst21', Object.assign({hour:0}, opt)); return log.join(', ') + (R.bane ? '' : ': ' + R.cause); };
        t.eq([await gives(0), await gives(2), await gives(0, {net:false})].join(' | '), 'søk, nettet | søk, søk, søk, nettet | søk: grunt', 'gir opp etter seks berøringer: nettet spørres');
        // (and the net has none either: the whole search once more, from the other end. In to the yard on Bokn with the autoliner there was a way from the quay out and none from the sea in)
        t.eq([await gives(0, {}, false), await gives(1, {}, false), await gives(0, {net:false}, false)].join(' | '), 'søk, nettet, søk fra målet | søk, søk, nettet, søk fra målet | søk: grunt', 'nettet har heller ingen: hele søket en gang til, fra målet');
        // (the chart has none either, opt.hope.none: the end it is told to start from, and not once more from the other)
        t.eq([await gives(9, {net:false, hope:{none:true, rev:true}}), await gives(9, {net:false, hope:{none:true, rev:false}}), await gives(9, {net:false, hope:{none:false, rev:true}})].map(l => l.split(', ')[0].split(':')[0]).join(' | '), 'søk fra målet | søk | søk', 'kaia som er stengt inne: søket begynner der');
        // (the manoeuvre at a quay: ahead out and ahead in, and where every search comes to its cap, ahead and astern weigh the same. Out from the yard in Lebesby with the 38 m purse seiner:
        // 12 000 places looked at and none, and so in 1 571, 28.12.2026)
        const hv = K.get('planHavnG'); try { K.set('baneFriG', function* (){ return null; }); K.set('planZones', () => ({a:{r:50, n0s:0}, b:{r:50, n0s:0}})); K.set('planWorker', () => ({postMessage:m => setTimeout(() => PLAN.wait.get(m.id)({path:[[500000, 500000], [512000, 500000]], exp:1, h0:12000}), 0)}));
          const quay = async (opt, exact) => { const log = []; PLAN.hvMemo = null; PLAN.hvOk = null; PLAN.hvBig = 0; K.set('planHavnG', function* (bp, H, L, B, fr, o){ o = o || {}; log.push(['akter', 'likt', 'for'][1 + Math.sign((o.kAstern || 3) - (o.kAhead || 1))] + (o.maxN ? ' ' + o.maxN / PLAN.havn.maxN : '')); PLAN.hvWhy = 'taket:1'; return null; });
            await K.get('planBane')({x:500, y:500}, {x:512, y:500}, 'kyst21', Object.assign({hour:0, net:false, exact, near:true, brief:true}, opt)); return log.join(', '); };
          t.eq(await quay({from:{x:500, y:500, hd:1}}, true), 'for, for 2, for 2, for 6, likt 2', 'ut fra kaia: forover, og til sist likt begge veier'); t.eq(await quay({to:{x:512, y:500, hd:1}}, true), 'akter, akter 2, akter 2, akter 6, likt 2', 'inn til kaia (søkt fra kaia og ut): til sist likt begge veier');
        } finally { K.set('planHavnG', hv); K.set('planZones', () => null); PLAN.hvMemo = null; PLAN.hvOk = null; PLAN.hvBig = 0; } } finally { for (const [n, f] of more) K.set(n, f); K.set('farbNeed', async () => {}); } }
      // a shoal touched again ten metres on for each try: what is shut round it doubles, so the ways do not creep along it till she gives up; a touch elsewhere, and a thing, as before
      { const seen = new Map(), B = {B:2.4}, at = (what, x, n) => K.get('planBlockOf')({what, id:what + x, x, z:0, px:x, pz:0}, B, 2, 2, n, seen).r, R = [at('grunn', 0, 1), at('grunn', 10, 2), at('grunn', 21, 3), at('grunn', 33, 4), at('grunn', 400, 5), at('kai', 21, 5)].map(r => Math.round(r - at('kai', 900, 0)));
        t.eq(R.join(','), '2,6,12,22,10,10', 'samme grunne tatt borti igjen: det som stenges, dobles', R); }
      // the net has none either: the last search, with nothing left to ask, looks at three times as many places as the others (4 km by Hitra that are 12 by sea), up to a limit of its own. One that stopped at its limit is
      // not done over with the water costing; one that was done and found it too shallow is, twice, as before (steg 142, 29.12.2026: till then those too were done over, and never found a way)
      { let room = [], most = [], big = true; K.set('hledBane', async () => null); K.set('planWorker', () => ({postMessage:m => { let r = {}; if (m.op === 'start'){ room.push(m.J.room || 1); most.push(m.J.maxExp); r = {why:big || !m.J.room ? 'for langt' : 'ingen vei', cause:'grunt', at:[0, 0], exp:1}; } setTimeout(() => PLAN.wait.get(m.id)(r), 0); }}));
        await K.get('planBane')({x:500, y:500}, {x:504, y:500}, 'kyst21', {hour:0}); t.eq(room.join(), '1,3', 'nettet har heller ingen: det siste søket ser på tre ganger så mye'); t.eq(most.join(), [K.HLED.exp, PLAN.roomExp].join(), 'og ikke mer enn sin egen grense');
        room = []; big = false; await K.get('planBane')({x:500, y:500}, {x:504, y:500}, 'kyst21', {hour:0}); t.eq(room.join(), '1,3,3,3', 'er det ferdig, og for grunt: med vannet som kostnad også');
        // (first: a longer trip that is to be shown at once. The search stops much sooner, the net's way is shown, and all of the search is made behind it; where the net has none it is made at once. Into Grimstad with the 21 m vessel it was 27 s on a tablet before anything was shown, 30.12.2026)
        const F = K.HLED.first, trip = async (km, o) => { most = []; return K.get('planBane')({x:500, y:500}, {x:500 + km, y:500}, 'kyst21', Object.assign({hour:0}, o)); }, far = F[0] / 1000 + 1, near = F[0] / 1000 - 1; big = true; K.set('hledBane', async () => ({bane:{len:44000, time:4400}})); const fast = K.get('hledFast'); K.set('hledFast', async () => null);
        try { const R = await trip(far, {later:true}), a = most.join(); t.ok(R.bane.len === 44000 && a === String(F[1]) && typeof R.more === 'function', 'en lengre tur som skal vises med en gang: søket stopper tidlig, og ledens vei vises', a); K.set('hledBane', async (a, b, ty, o) => ({bane:{len:o.later ? 44000 : 42000, time:4200}})); most = []; const Q = await R.more(() => false); t.eq([Q.bane.len, most[0]].join(), [42000, K.HLED.exp].join(), 'og hele søket gjøres bak den');
          await trip(near, {later:true}); const n = most[0]; await trip(far, {}); t.eq([n, most[0]].join(), [K.HLED.exp, K.HLED.exp].join(), 'ikke på en kort tur, og ikke når hele svaret ventes på'); K.set('hledBane', async () => null); await trip(far, {later:true}); t.eq(most.slice(0, 2).join(), [F[1], K.HLED.exp].join(), 'har ikke leden noen, gjøres hele søket med en gang'); } finally { K.set('hledFast', fast); } }
    } finally { for (const [n, f] of was) K.set(n, f); } }

  // a harbour manoeuvre found for a way that then moved a little is kept for the new one: within a tenth of her length and a quarter of a radian, the nearest
  { const near = K.get('planHavnNear'), at = (x, psi) => ({x, z:0, psi}), kept = [{H:at(0, 0), R:'a'}, {H:at(4, 6.2), R:'b'}];
    t.eq([near(kept, at(1, 0.1), 52), near(kept, at(4.5, 0), 52), near(kept, at(12, 0), 52), near(kept, at(1, 0.5), 52), near(kept, at(1.5, 0), 6), near([{H:at(0, 0), R:'a'}], at(2.5, 0), 6), near(undefined, at(0, 0), 52)].map(String).join(), 'a,b,null,null,a,null,null', 'manøveren brukes om igjen bare tett ved der den møtte ruta');
  }

  // the file, written as tools/leia/led.py writes it
  const file = N => { const h = Buffer.from(JSON.stringify({n:N.n, m:N.m, D, t:N.TI.length, boats:N.boats})), len = Buffer.alloc(4); len.writeUInt32LE(h.length); const pad = Buffer.alloc((4 - (8 + h.length) % 4) % 4), raw = a => Buffer.from(a.buffer, a.byteOffset, a.byteLength);
    return new Uint8Array(Buffer.concat([Buffer.from('HLD1'), len, h, pad, raw(N.X), raw(N.Y), raw(N.A), raw(N.B), raw(N.TI), raw(N.TJ), raw(N.W), raw(N.DM), raw(N.U), raw(N.TK)])); };
  const N0 = Object.assign(ring({w:7, dm:8, u:12}), {boats:[[75, 15.5, 7.5, 1.1, 150]], TI:Uint16Array.of(0, 3, 4), TJ:Uint16Array.of(1, 4, 5), TK:Uint8Array.of(0, 2, 1)}), N1 = K.hledRead(file(N0)); t.ok(['X', 'Y', 'A', 'B', 'W', 'DM', 'U', 'len', 'adj', 'TI', 'TJ', 'TK', 'boats'].every(k => Array.from(N0[k]).join() === Array.from(N1[k]).join()), 'fila leses tilbake som den ble skrevet');
  t.throws(() => K.hledRead(file(N0).slice(0, 200)), 'en avkuttet fil er en feil'); t.throws(() => K.hledRead(new Uint8Array(40)), 'og en fil som ikke er nettet');

  // the baked net itself
  const N = K.hledRead(new Uint8Array(Buffer.from(readFileSync(join(dirname(fileURLToPath(import.meta.url)), '..', '..', 'src', 'data', 'hovedled.b64'), 'utf8').trim(), 'base64')));
  // at her top speed the biggest asks for more water than the deepest the net knows: as fast as her squat leaves her over it, never at three knots over deep water,
  // and the turns swept at the speed she is mostly sent at are hers, at that speed
  { const F = 0.514444; let named = [], none = [], lost = []; const B = N.boats, col = b => B.map((_, k) => k).filter(k => Array.from(N.TK).some(v => v >> 3 === k));
    for (const [ty, V] of Object.entries(K.VESSELS)) for (const kn of [V.vcruise, V.vmax]){ const P = K.dynCal(ty).P, v = kn * F, sq = K.dynSquat(P, v, false), boat = {L:V.len, B:V.beam, T:V.draft}, bb = K.baneBoat(ty, kn), vAt = m => K.hledV(P, v, m);
      const q = K.hledNeeds(N.D, boat, sq, 2, bb.R, v / 1.5, vAt), T = K.hledTurns(N, q, boat, sq, vAt), T0 = K.hledTurns(N, K.hledNeeds(N.D, boat, 0, 2, bb.R, 3), boat, 0);
      if (q.kf >= N.D.length) none.push(ty + ' ' + kn); if (q.vf) named.push(ty + ' ' + kn + ' kn: ' + (q.vf / F).toFixed(1)); if (q.vf && !(q.vf > 0.85 * v && K.dynSquat(P, q.vf, false) + boat.T + K.FARB.keel - K.FARB.eps <= N.D[N.D.length - 1] + 1e-6)) none.push(ty + ' for sakte eller for fort');
      if (T.size !== T0.size) lost.push(ty + ' ' + kn + ' ' + T.size + '/' + T0.size); for (const [k, u] of T.v) if (!(u >= 1.5 && u < v)) { lost.push(ty + ' fart ' + u); break; } }
    t.eq(none.join(', '), '', 'ingen båt går sakte over dypt vann, heller ikke i full fart'); t.ok(named.length === 1 && /^pelagisk 17/.test(named[0]), 'bare den på 75 m i full fart holdes litt igjen', named); t.eq(lost.join(', '), '', 'svingene som er prøvd, har hun i full fart også, med farten vannet gir'); }
  t.ok(N.n > 3000 && N.m > 4000 && N.D.join() === D.join(), 'nettet er hele kysten', [N.n, N.m]);
  t.ok(N.W.every(w => w <= 60) && N.DM.every(d => d <= 127) && N.len.every(l => l > 0.5), 'hver etappe har bredde, dybde og lengde');
  { let bad = 0; for (let i = 0; i < N.m; i++) for (let k = 1; k < D.length; k++) if (N.W[i * D.length + k] > N.W[i * D.length + k - 1]) bad++; t.eq(bad, 0, 'aldri bredere på dypere vann'); }
  t.ok(N.U.some(u => u < 255) && N.U.every(u => u >= 8), 'bruene er med, og ingen etappe ligger under en bru ingen kommer under');
  // she looks towards the goal and not all along the coast: as short a way as one that tries everything, over and over, also with many goals of which
  // the nearest is not the one with the least left from it
  { let s = 5, bad = [], ways = 0, seen = 0, all = 0; const rnd = () => (s = (s * 48271) % 2147483647) / 2147483647;
    for (let n = 0; n < 60; n++){ const P = [], L = []; for (let y = 0; y < 7; y++) for (let x = 0; x < 9; x++) P.push([Math.round(x * 900 + rnd() * 500), Math.round(y * 900 + rnd() * 500)]);
      for (let i = 0; i < 63; i++){ if (i % 9 < 8 && rnd() < 0.8) L.push([i, i + 1, {dm:rnd() < 0.15 ? 3.6 : 12}]); if (i < 54 && rnd() < 0.8) L.push([i, i + 9]); }
      const N = net(P, L), b = BOAT.kyst21, q = K.hledNeeds(D, b, b.sq, 2, b.R, 3); q.t = null; const open = K.hledOpen(N, q, () => 0), m = N.m, cost = (i, l) => open[i] === 2 ? l * q.slow : l, end = (i, d, c) => { const f = 0.2 + rnd() * 0.6, h = d ? N.B[i] : N.A[i], g = d ? N.A[i] : N.B[i]; return {i, d, x:N.X[h] + (N.X[g] - N.X[h]) * f, z:N.Y[h] + (N.Y[g] - N.Y[h]) * f, c}; };
      const S0 = [end(0, 0, 0), end(1, 1, 200)].filter(e => open[e.i]), G0 = [0, 1, 2, 3, 4].map(() => end(Math.floor(rnd() * m), rnd() < 0.5 ? 0 : 1, rnd() * 4000)).filter(e => open[e.i]); if (!S0.length || !G0.length) continue;
      const g = new Float64Array(2 * m).fill(Infinity), l0 = new Float64Array(2 * m), hd = s => s & 1 ? N.A[s >> 1] : N.B[s >> 1], tl = s => s & 1 ? N.B[s >> 1] : N.A[s >> 1]; let best = Infinity;
      for (const e of S0){ const s = 2 * e.i + e.d, l = Math.hypot(e.x - N.X[hd(s)], e.z - N.Y[hd(s)]); g[s] = e.c + cost(e.i, l); l0[s] = l; for (const z of G0) if (z.i === e.i && z.d === e.d){ const lz = Math.hypot(z.x - N.X[hd(s)], z.z - N.Y[hd(s)]); if (lz <= l) best = Math.min(best, e.c + cost(e.i, l - lz) + z.c); } }
      for (let more = true; more;){ more = false; for (let s = 0; s < 2 * m; s++){ if (g[s] === Infinity) continue; const i = s >> 1, h = hd(s), t0 = tl(s); for (let j = 0; j < m; j++){ if (j === i || !open[j] || N.A[j] !== h && N.B[j] !== h) continue; const s2 = 2 * j + (N.A[j] === h ? 0 : 1), h2 = hd(s2), f = Math.acos(Math.max(-1, Math.min(1, ((N.X[h] - N.X[t0]) * (N.X[h2] - N.X[h]) + (N.Y[h] - N.Y[t0]) * (N.Y[h2] - N.Y[h])) / (N.len[i] * N.len[j])))), r = K.hledTurnAt(N, q, open, i, j, f, Math.min(l0[s] || N.len[i], N.len[j]) / 2); if (!r) continue;
        const o = g[s] + (r < q.R ? (q.R - r) * f * 2 : 0); for (const z of G0) if (2 * z.i + z.d === s2) best = Math.min(best, o + cost(j, Math.hypot(z.x - N.X[h], z.z - N.Y[h])) + z.c); if (o + cost(j, N.len[j]) < g[s2] - 1e-9){ g[s2] = o + cost(j, N.len[j]); l0[s2] = 0; more = true; } } } }
      const w = K.hledPath(N, q, open, S0, G0); if (w){ ways++; seen += w.exp; all += 2 * m; } if ((w ? w.len : Infinity) !== best && !(w && Math.abs(w.len - best) < 1e-6)) bad.push([n, w && w.len, best]); }
    t.ok(!bad.length && ways > 40, 'veien er like kort som den et søk som prøver alt, finner', [ways, bad.slice(0, 4)]); t.ok(seen < all * 0.17, 'og hun ser mot målet, ikke like langt til alle kanter', [seen, all]); }
  // Oslo, Bergen, Tromsø, Kirkenes: one way for the smallest, the 21 m vessel and the biggest
  const near = (lat, lon) => { const p = K.natP(lat, lon); let b = 0, d = Infinity; for (let i = 0; i < N.n; i++){ const q = Math.hypot(N.X[i] - p.x * 1000, N.Y[i] - p.y * 1000); if (q < d){ d = q; b = i; } } return b; };
  for (const [name, b] of Object.entries(BOAT)){ const q = K.hledNeeds(N.D, b, b.sq, 2, b.R, 3); q.t = K.hledTurns(N, q, b, b.sq); const open = K.hledOpen(N, q, () => b.air + 1), from = p => { const o = []; const x = N.X[p], z = N.Y[p]; for (let i = 0; i < N.m; i++){ if (!open[i]) continue; for (const e of [N.A[i], N.B[i]]) if (Math.hypot(N.X[e] - x, N.Y[e] - z) < 8000) for (const d of [0, 1]) o.push({i, d, x:N.X[e], z:N.Y[e], c:0}); } return o; };
    const t0 = Date.now(), w = K.hledPath(N, q, open, from(near(59.0, 10.6)), from(near(69.85, 30.2))), ms = Date.now() - t0; t.ok(w && w.len > 2000000 && w.len < 3300000, 'ytre Oslofjord til Kirkenes med ' + name, w && [Math.round(w.len / 1852) + ' nm', ms + ' ms', w.legs.length]); t.ok(ms < 1000, 'søket under ett sekund (' + name + ')', ms); }
  // no detours: where the fairways do not go from one place to the next, the net has ways of its own (led.py tverr and quays), so a trip along the
  // coast is no longer than the way by sea is. South, middle and north; the lengths by sea are the planner's own, searched the whole way (km)
  for (const [name, a, b, sea] of [['utenfor Mandal', [305937, 1604130], [314427, 1597064], 12.5], ['vest for Frøya, fra Titran til Mausund', [405254, 961807], [433577, 954236], 31.1], ['Vega til Dønna, på vestsida', [618205, 762780], [634618, 718294], 54.8], ['utenfor Sørøya', [1026898, 186486], [1053412, 154458], 42.7]]) for (const ty of ['skiff', 'kyst21']){ const B = BOAT[ty], q = K.hledNeeds(N.D, B, B.sq, 2, B.R, 3); q.t = K.hledTurns(N, q, B, B.sq); const open = K.hledOpen(N, q, () => B.air + 1);
    const from = (p, end) => { const o = []; for (let i = 0; i < N.m; i++) if (open[i]) for (const [e, d] of end ? [[N.A[i], 1], [N.B[i], 0]] : [[N.A[i], 0], [N.B[i], 1]]){ const c = Math.hypot(N.X[e] - p[0], N.Y[e] - p[1]); if (c < 2500) o.push({i, d, x:N.X[e], z:N.Y[e], c}); } return o; };
    const w = K.hledPath(N, q, open, from(a, false), from(b, true)), L = w ? w.len : Infinity; t.ok(L < sea * 1000 * 1.1 + 500, name + ' med ' + ty + ': høyst 10 % over sjøveien (' + (w ? Math.round(L / 100) / 10 : '–') + ' av ' + sea + ' km)'); }
}
