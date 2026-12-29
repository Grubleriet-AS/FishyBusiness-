// The ready ways (core/17e-hovedled.js; Autonav 2.0, steg 142, the waiting time): the ways out of the harbours, the manoeuvres and the open water in the net's file, read back as they
// were written; which of them a boat may use; and a trip put together of them, where the planner's own search is not asked. And the real file: every place's ways lead from
// its berth to the net, with a manoeuvre for each boat they are for.
import { readFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
export default async function (t){
  const K = t.K, D = [1.2, 1.7, 2.6, 3.5, 4.5, 5.2, 6.5, 8, 9.4], file = p => join(dirname(fileURLToPath(import.meta.url)), '..', '..', p);

  // ---- a manoeuvre from its moves ----
  // the search's own, for three boats and berths turned each way, laid again from the moves alone: the same points
  { const bad = []; let n = 0, warp = 0; for (const [L, B] of [[5.9, 2.45], [10.99, 4.68], [21, 7.2]]) for (const hd of [0, 1.1, 2.9, -2]) for (const [dx, dz, psi, wall] of [[60, -40, 0.6, 0], [-50, -80, 5.4, 0], [30, 90, 3.1, 1]]){
      const free = (x, z) => !wall || x > -B * 0.4;   // (a quay close by: warped off it)
      const it = K.get('planHavnG')({x:0, z:0, hd}, {x:dx, z:dz, psi}, L, B, free, null); let r = it.next(); while (!r.done) r = it.next(); if (!r.value) continue; n++; const R = r.value; if (R.mv.some(c => c > 5)) warp++;
      const P = K.planHavnPts({x:0, z:0, hd}, L, B, R.mv), same = P.pts.length === R.pts.length && P.pts.every((p, i) => p.every((v, j) => Math.abs((v || 0) - (R.pts[i][j] || 0)) < 1e-6)); if (!same || Math.abs(P.len - R.len) > 1e-6) bad.push([L, hd, dx, P.pts.length, R.pts.length]); }
    t.ok(n >= 20 && !bad.length, 'manøveren lagt fra trekkene alene er den søket fant', [n, warp, bad.slice(0, 3)]); }

  // ---- the file ----
  const boat = (L, B, T, sq, R, v) => [L, B, T, sq, R, v];
  // the net's file with its ends as tools/leia/havn.py writes them: sea [rows of [first, one past the last] ...], L [{place, boat, leg, len, r, g, pts}], M [{place, type, g, k, mv}]
  const write = (P, L, boats, sea, ways, man, places, types) => { const m = L.length, W = new Uint8Array(m * D.length).fill(60), raw = a => Buffer.from(a.buffer, a.byteOffset, a.byteLength), O = [], num = v => { while (v > 127){ O.push(v & 127 | 128); v >>= 7; } O.push(v); };
    const rows = R => { for (const r of R){ num(r.length); let at = 0; for (const [a, b] of r){ num(a - at); num(b - a); at = b; } } }; rows(sea.rows); const on = O.length; if (sea.hid) rows(sea.hid);
    const w = [], u8 = v => w.push(v & 255), u16 = v => w.push(v & 255, v >> 8 & 255); let p = 0, q = 0;
    for (const e of ways){ p++; u16(places.indexOf(e.place)); u8(e.boat); u8(e.pts.length); u16(e.leg); u16(e.len); u8(e.r[0]); u8(e.r[1]); u8(e.g); const a = P[L[e.leg][0]]; for (const [x, z, r, v] of e.pts){ u16(Math.round((x - a[0]) * 4)); u16(Math.round((z - a[1]) * 4)); u8(r); u8(Math.round(v * 10)); } }
    for (const e of man){ q++; u16(places.indexOf(e.place)); u8(types.indexOf(e.type)); u8(e.g); u8(e.k); u8(e.mv.length); const b = new Array(Math.ceil(e.mv.length * 3 / 8)).fill(0); e.mv.forEach((c, j) => { const o = 3 * j; for (let k = 0; k < 3; k++) if (c >> k & 1) b[(o + k) >> 3] |= 1 << ((o + k) & 7); }); w.push(...b); }
    const h = Buffer.from(JSON.stringify({n:P.length, m, D, t:0, boats:[], o:{x0:sea.x0, y0:sea.y0, c:sea.c, w:sea.w, h:sea.rows.length, n:on}, ...(sea.hid ? {k:{x0:0, y0:0, c:100, w:600, h:sea.hid.length, n:O.length - on}} : {}), l:{n:p, q, p:places, t:types, b:boats}})), len = Buffer.alloc(4); len.writeUInt32LE(h.length); const pad = Buffer.alloc((4 - (8 + h.length) % 4) % 4);
    return new Uint8Array(Buffer.concat([Buffer.from('HLD1'), len, h, pad, raw(Int32Array.from(P.map(q => q[0]))), raw(Int32Array.from(P.map(q => q[1]))), raw(Uint16Array.from(L.map(l => l[0]))), raw(Uint16Array.from(L.map(l => l[1]))), raw(W), raw(new Uint8Array(m).fill(127)), raw(new Uint8Array(m).fill(255)), Buffer.from(O), Buffer.from(w)])); };
  // a fairway of three legs from 20 to 50 km east and one south from there, and two places: one 3 km north of the first leg's middle with a way to it, one by the third with a way of its
  // own. The sea south of the fairway is open from 1.6 km off it
  const P = [[20000, 0], [30000, 0], [40000, 0], [50000, 0], [50000, 6000]], L = [[0, 1], [1, 2], [2, 3], [3, 4]], SK = boat(5.9, 2.45, 0.6, 0, 12, 9.3), KY = boat(21, 7.2, 3.4, 0.4, 42, 5.1), SJ = boat(10.99, 4.68, 2.06, 0.35, 22, 5.1);
  const sea = {x0:0, y0:1600, c:400, w:200, rows:Array.from({length:100}, (_, j) => j === 10 ? [[0, 60], [70, 200]] : [[0, 200]]), hid:[[], [[300, 302]], [], [[1, 2], [500, 599]]]};   // (one row with a skerry in it, x 24 to 28 km, z 5.6 to 6 km)
  const ways = [{place:'nord', boat:0, leg:0, len:3100, r:[12, 20], g:0, pts:[[25000, 3000 * -1, 0, 0], [25000, -900, 30, 0], [25000, 0, 0, 0]]}, {place:'nord', boat:1, leg:0, len:3100, r:[255, 0], g:1, pts:[[25000, -3000, 0, 0], [25000, -900, 60, 2.5], [25000, 0, 0, 0]]},
    {place:'aust', boat:1, leg:2, len:2000, r:[50, 50], g:0, pts:[[45000, -2000, 0, 0], [45000, 0, 0, 0]]}, {place:'aust', boat:0, leg:2, len:2000, r:[13, 13], g:1, pts:[[45000, -2000, 0, 0], [45000, 0, 0, 0]]}];
  const mv = [6, 0, 0, 1, 2, 5, 3, 4, 7, 0], man = [{place:'nord', type:'skiff', g:0, k:2, mv}, {place:'nord', type:'skiff', g:128, k:0, mv:[3, 3]}, {place:'aust', type:'skiff', g:1, k:0, mv:[0]}, {place:'aust', type:'skiff', g:129, k:1, mv:[7, 1, 1]}];
  const N = K.hledRead(write(P, L, [SK, KY], sea, ways, man, ['nord', 'aust'], ['skiff', 'kyst21'])), nord = N.veier.get('nord');
  t.eq(JSON.stringify(nord.l.map(l => [l.b[0], l.i, l.len, l.r, l.g, l.n])), '[[5.9,0,3100,[12,20],0,3],[21,0,3100,[255,0],1,3]]', 'veiene fra et sted leses tilbake'); t.eq(JSON.stringify(nord.m), JSON.stringify({skiff:{0:{k:2, mv}, 128:{k:0, mv:[3, 3]}}}), 'og manøvrene, trekk for trekk');
  t.eq(JSON.stringify(K.hledLeadPts(N, nord.l[0], 12, 0.6, null)), '[[25000,-3000,0,0],[25000,-900,0,0],[25000,0,0,0]]', 'punktene, med hennes egen svingradius der den er mindre'); t.eq(JSON.stringify(K.hledLeadPts(N, nord.l[1], 90, 3.4, null)[1]), '[25000,-900,60,2.5]', 'og veiens radius og fart der hun trenger dem');
  { const S = N.sea, at = (x, z) => K.hledSeaAt(S, x, z); t.eq([at(1000, 1500), at(1000, 1700), at(25000, 5800), at(25000, 6100), at(79900, 5700), at(80100, 5700), at(-10, 5700), at(100, 41700)].map(v => v ? 1 : 0).join(''), '01011000', 'det åpne vannet, med skjæret i og kantene på');
    const ln = (...a) => JSON.stringify(K.hledSeaLine(S, ...a)); t.eq(ln(10000, 10000, 60000, 30000, 0), '[0,0]', 'en rett linje over åpent vann'); t.eq(ln(26000, 3000, 26000, 9000, 0), 'null', 'ikke over skjæret midt på'); t.ok(((a, b) => a > 1500 && a < 2000 && b === 0)(...K.hledSeaLine(S, 40000, 0, 40000, 9000, 2500)), 'og hvor mye ved enden som ikke er kjent', K.hledSeaLine(S, 40000, 0, 40000, 9000, 2500));
    t.eq(ln(40000, -3000, 40000, 9000, 2500), 'null', 'men ikke når det er mer enn hun kan sveipe'); }

  { const at = (x, z) => K.hledSeaAt(N.hid, x, z) ? 1 : 0; t.eq([at(30050, 150), at(30250, 150), at(30050, 250), at(150, 350), at(59850, 350), at(59950, 350), at(100, 4000)].join(''), '1001100', 'og rutene der det står noe kartets dybder ikke viser'); }

  // ---- which a boat may use ----
  { const open = new Uint8Array(4).fill(1), of = (id, ty, b, inn, sq = 0, v) => K.hledLeadsOf(N, id, ty, !!inn, b, sq, v, open).map(l => l.b[0] + ':' + l.g + (l.man ? 'm' + l.man.mv.length : '')).join(), S = {L:5.9, B:2.45, T:0.6}, J = {L:10.99, B:4.68, T:2.06}, Q = {L:24, B:7, T:3};
    t.eq(of('nord', 'skiff', S), '5.9:0m10', 'skiffen: veien hun har en manøver til'); t.eq(of('nord', 'skiff', S, true), '5.9:0m2', 'og inn igjen med den andre'); t.eq(of('nord', 'sjark', J), '21:1', 'sjarken, som ingen la noe for: den som er lagt for en større båt'); t.eq(of('nord', 'x', Q), '', 'en lengre båt enn de er lagt for: ingen');
    t.eq(of('nord', 'x', {L:21, B:7.2, T:3.4}, false, 1.2, () => 3), '21:1', 'en båt som setter seg mer i farten: sakte'); t.eq(K.hledLeadsOf(N, 'nord', 'x', false, {L:21, B:7.2, T:3.4}, 1.2, () => 3, open)[0].v, 3, 'og hvor sakte'); open[0] = 0; t.eq(of('nord', 'skiff', S), '', 'og ikke til en etappe hun ikke kan bruke'); t.eq(of('sør', 'skiff', S), '', 'et sted uten'); }

  // ---- a trip of them ----
  // (the planner's stand-in lays the way it is given and says no where it is told to; it notes what it was asked)
  { const names = ['planBane', 'farbNeed', 'lnetLoad', 'baneFriG', 'planSweepOpt', 'planLowWater', 'kortWay', 'kortSea'], was = names.map(n => [n, K.get(n)]), net0 = K.HLED.net, v0 = K.HLED.v, asked = []; let no = () => null, seek = false, full = 0, hit = () => null, swept = [];
    const bane = Q => { const B = K.baneBuild(Q.map(q => [q[0], q[1], q[2] || 0, q[3] || 0, 0, 0]), K.baneBoat('skiff', 18)); return {bane:B, havn:{dep:true, arr:true, n:0, drop:[], why:[], ban:0}, Hmin:0}; };
    try { for (const n of ['farbNeed', 'lnetLoad']) K.set(n, async () => true); K.set('planLowWater', () => ({Hmin:0, lv:0})); K.set('planSweepOpt', () => ({})); K.set('kortWay', async () => null); K.set('baneFriG', function* (B, b, H, o){ swept.push(o.part[0].map(Math.round)); return hit(B, o.part[0]); });
      K.set('planBane', async (a, b, ty, o) => { if (o.way && !no(o)){ asked.push((o.from ? 'ut' : 'inn') + (o.man ? '+manøver' : '')); return bane(o.way); } if (!o.way) full++; if (!o.way && o.near && seek){ asked.push((o.from ? 'ut' : 'inn') + ' søkt'); return bane([[a.x * 1000, a.y * 1000], [b.x * 1000, b.y * 1000]]); } return {why:['for trangt'], cause:'trangt'}; });
      K.HLED.net = N; const go = async (a, b, o = {}) => { asked.length = 0; swept = []; full = 0; const R = await K.get('hledFast')({x:a[0] / 1000, y:a[1] / 1000}, {x:b[0] / 1000, y:b[1] / 1000}, o.type || 'skiff', Object.assign({hour:0, kn:18}, o)); return R && {R, len:Math.round(R.bane.len), net:R.bane.net, x:R.bane.Q.map(q => Math.round(q[0]) + ',' + Math.round(q[1])).join(' ')}; };
      const nb = {from:{id:'nord', x:25, y:-3, hd:0}}, eb = {to:{id:'aust', x:45, y:-2, hd:0}};
      let r = await go([25000, -3000], [45000, -2000], {...nb, ...eb}); t.ok(r && Math.abs(r.len - 25000) < 60 && !full && asked.join() === 'ut+manøver,inn+manøver', 'fra kai til kai på ferdige veier, uten søk', r && [r.len, asked.join(), r.x]);
      t.ok(r.net.s0 <= K.HLED.swept && r.net.s0 > K.HLED.swept - 10 && r.net.s1 >= r.R.bane.len - K.HLED.swept && r.net.s1 < r.R.bane.len - K.HLED.swept + 10, 'sveipet nær kaiene, og resten er nettets', r.net);
      r = await go([10000, 20000], [60000, 30000]); t.ok(r && r.len === Math.round(Math.hypot(50000, 10000)) && !asked.length && !swept.length, 'mellom to steder på åpent hav: rett fram, og ingenting sveipes', r && [r.len, swept]);
      r = await go([25000, -3000], [60000, 9000], nb); t.ok(r && asked.join() === 'ut+manøver' && r.len > 40000 && r.len < 42500 && swept.length === 0 && r.net.s1 === Math.ceil(r.R.bane.len), 'fra kaia til et punkt på åpent hav: ut på leden og rett dit', [r && [r.len, r.x, r.net], swept]);
      // from a place in water nobody has said is open: her hull is swept from there to the leg
      r = await go([35000, 1200], [45000, -2000], eb); t.ok(r && swept.length && swept[0][0] === 0 && swept[0][1] >= 1000 && r.net.s0 >= swept[0][1] - 1, 'fra et punkt nær land: strekket inn til leden sveipes', r && [swept, r.net]);
      // she touches there: that way is dropped and the next taken
      let k = 0; hit = (B, p) => k++ < 2 ? {what:'grunn', x:35000, z:600, px:35000, pz:600} : null; r = await go([35000, 1200], [45000, -2000], eb); t.ok(!r || k > 1, 'tar hun borti noe der, prøves en annen vei', [k, r && r.x]); hit = () => null;
      // no manoeuvre holds today and there is no other way: nothing, and the planner searches
      no = o => !!o.from; r = await go([25000, -3000], [45000, -2000], {...nb, ...eb}); t.ok(r === null, 'er den ferdige veien stengt og ingen annen: ingen, så søkes det');
      seek = true; r = await go([25000, -3000], [45000, -2000], {...nb, ...eb}); t.ok(r && asked.join() === 'ut søkt,inn+manøver' && r.net.s0 > 3300 && swept.length === 1 && swept[0][0] > 2400 && swept[0][1] > 3300, 'finnes det en annen vei ut fra kaia: bare den enden søkes, og stedet de møtes sveipes', [asked.join(), swept, r && r.net]);
      no = o => !o.from; r = await go([25000, -3000], [45000, -2000], {...nb, ...eb}); t.ok(r && asked.join() === 'ut+manøver,inn søkt' && swept.length === 1 && swept[0][1] - swept[0][0] > 800 && swept[0][1] < r.len - 1400, 'og det samme inn', [asked.join(), swept, r && r.len]); seek = false; no = () => null;
      r = await go([25000, -3000], [45000, -2000], {from:{id:'sør', x:25, y:-3, hd:0}, ...eb}); t.ok(r === null, 'fra et sted uten ferdig vei: heller ingen');
      // clearly longer than the way by the chart: the search as well, and the shorter of the two
      const R1 = {bane:{len:4000}}, ask = async (h, len) => { full = 0; K.set('kortSea', async () => h); K.set('planBane', async (a, b, ty, o) => { full++; return len ? {bane:{len}, brief:o.brief, under:o.under, net:o.net} : {why:['for trangt']}; }); const R = await K.get('hledShorter')(R1, {x:0, y:0}, {x:1, y:0}, 'skiff', {}); return [R.bane.len, full, R.brief, R.under, R.net].join(); };
      t.eq([await ask(1900, 2000), await ask(1900, 0), await ask(1900, 5000), await ask(3600, 2000)].join(' | '), '2000,1,true,4000,false | 4000,1,,, | 4000,1,,, | 4000,0,,,', 'klart lengre enn sjøveien etter kartet: søket spørres også, og den korteste er hennes');
    } finally { for (const [n, f] of was) K.set(n, f); K.HLED.net = net0; K.HLED.v = v0; } }
  // when they are asked for: at the berth of a place or at sea, short or long; not for the net's own ends or the planner's second tries
  { const q = o => K.hledQuick({x:0, y:0}, {x:0.4, y:0}, o); t.eq([q({}), q({from:{id:'a'}}), q({from:{x:1}}), q({to:{}}), q({near:true}), q({soft:true}), q({keep:true}), q({net:false})].map(v => v ? 1 : 0).join(''), '11000000', 'når de ferdige veiene spørres'); }

  // ---- the planner given the way ----
  // no search and no worker: her manoeuvre laid from its moves, the way as it came with its radii, and her hull swept along the part nearest the berth, or all of it. A manoeuvre that
  // touches something today is searched for, and where there is none either she has no way
  { const names = ['farbNeed', 'baneFriG', 'planSweepOpt', 'planZones', 'planHavnG', 'planWorker', 'farbPose', 'planLowWater', 'hledFast', 'hledBane'], was = names.map(n => [n, K.get(n)]), PLAN = K.get('PLAN'), hv = K.get('planHavnG'); let sent = 0, sought = 0, parts = [], hit = () => null;
    try { K.set('farbNeed', async () => true); K.set('planSweepOpt', () => ({})); K.set('planZones', () => ({a:{r:50, n0s:0}, b:{r:50, n0s:0}})); K.set('farbPose', () => null); K.set('planLowWater', () => ({Hmin:0, lv:0})); K.set('hledFast', async () => null); K.set('hledBane', async () => null);
      K.set('planWorker', () => ({postMessage:() => { sent++; }})); K.set('planHavnG', (...x) => { sought++; return hv(...x); }); K.set('baneFriG', function* (B, b, H, o){ parts.push((o.part || []).map(p => p.map(Math.round))); return hit(B); });
      const way = [[500000, 500000, 0, 0], [500000, 499900, 0, 0], [502000, 499900, 20, 0], [502000, 496000, 0, 0]], a = {x:500, y:500}, b = {x:502, y:496}, from = {id:'a', x:500, y:500, hd:0}, mv = [0, 0, 0, 0, 0, 0];
      const go = async o => { sent = sought = 0; parts = []; PLAN.hvMemo = null; PLAN.hvOk = null; return K.get('planBane')(a, b, 'skiff', Object.assign({hour:0, kn:18, near:true, way, from, exact:true}, o)); };
      let R = await go({man:{d:{k:0, mv}}}); t.ok(R.bane && !sent && !sought && R.havn.n === 0 && R.havn.dep, 'med manøveren gitt: verken søk etter vei eller manøver', [sent, sought, R.why]); t.eq(JSON.stringify(parts), '[[[0,700]]]', 'og skroget sveipet bare nær kaia'); t.ok(R.bane && Math.abs(R.bane.len - 5960) < 40 && R.bane.Q.some(q => q[0] === 502000 && q[1] === 499900 && q[2] === 20), 'veien er den hun fikk, med radien', R.bane && R.bane.Q);
      const m0 = JSON.stringify(R.havn.man.d); R = await go({}); t.ok(R.bane && !sent && sought === 1, 'uten: manøveren søkes, veien ikke', [sent, sought]); const m1 = R.havn.man.d; R = await go({man:{d:m1}}); t.ok(R.bane && !sought && JSON.stringify(R.havn.man.d) === JSON.stringify(m1), 'og den som ble funnet, kan gis tilbake', [m0, m1]);
      R = await go({man:{d:{k:0, mv}}, whole:true}); t.ok(parts.length === 1 && parts[0].length === 1 && parts[0][0][0] === 0 && parts[0][0][1] === Math.round(R.bane.len), 'whole: hele veien sveipes', parts); await go({man:{d:{k:0, mv}}, whole:true, known:{d:1000, a:0, at:x => x > 501500}}); t.ok(parts.length === 1 && parts[0].length === 2 && parts[0][0][1] === 700 && parts[0][1][0] > 850 && parts[0][1][1] < 1650, 'known: det som er kjent, bare nær kaia', parts);
      let k = 0; hit = B => k++ < 3 ? {what:'båt', id:'x', x:500000, z:499990, px:500000, pz:499990, s:10, i:0} : null; R = await go({man:{d:{k:0, mv}}}); t.ok(R.bane && sought >= 1 && !sent, 'en båt ligger i manøveren: en ny søkes', [sought, R.why]);
      hit = () => ({what:'båt', id:'x', x:501000, z:499900, px:501000, pz:499900, s:1100, i:1}); R = await go({man:{d:{k:0, mv}}, whole:true}); t.ok(!R.bane && R.hit && R.hit.x === 501000 && !sent, 'noe i veien ute på den: ingen vei, og hvor hun tok borti', R.why);
      R = await K.get('planBane')(b, a, 'skiff', {hour:0, kn:18, near:true, way:way.slice().reverse(), to:from, exact:true, man:{a:{k:0, mv:[3, 3, 3, 3, 3, 3]}}}); t.ok(parts.length && parts[parts.length - 1][0][1] > parts[parts.length - 1][0][0] + 690, 'inn til kaia: den siste delen sveipes', parts[parts.length - 1]);
    } finally { for (const [n, f] of was) K.set(n, f); PLAN.hvMemo = null; PLAN.hvOk = null; } }

  // ---- the map asked for is the map the check wants ----
  { const bad = [], T = 50000; for (const [x, z, pad] of [[1290208, 148076, 250], [1289421, 149115, 250], [99, 49999, 0], [50001, 100, 400], [149800, 251, 250]]){ const had = new Set(K.farbTilesIn(x - pad, z - pad, x + pad, z + pad, 150, T).map(String)); for (const [dx, dz] of [[0, 0], [pad, pad], [-pad, pad], [pad, -pad], [-pad, -pad]]) for (const k of K.farbTilesIn(x + dx, z + dz, x + dx, z + dz, 150, T)) if (!had.has(String(k))) bad.push([x, z, k]); }
    t.ok(!bad.length, 'flisene som hentes, er de sjekken av skroget spør etter', bad); t.eq(K.farbTilesIn(1289975, 148699, 1289975, 148699, 150, T).length, 1, 'og ikke naboflisa 1,3 km unna (Båtsfjord)'); t.eq(K.farbTilesIn(49950, 25000, 49950, 25000, 150, T).length, 2, 'men den 50 m unna'); }

  // ---- the real file ----
  { const N = K.hledRead(new Uint8Array(Buffer.from(readFileSync(file('src/data/hovedled.b64'), 'utf8').trim(), 'base64'))), V = N.veier; t.ok(V && N.sea && N.hid, 'nettet har ferdige veier, åpent vann og det kartet ikke viser'); if (V && N.sea && N.hid){
      let n = 0, far = [], gate = [], legs = 0; for (const [id, e] of V){ for (const l of e.l){ n++; const Q = K.hledLeadPts(N, l, 1000, 99, null), p = Q[Q.length - 1], a = N.A[l.i], b = N.B[l.i], dx = N.X[b] - N.X[a], dz = N.Y[b] - N.Y[a], L2 = dx * dx + dz * dz, u = L2 ? Math.max(0, Math.min(1, ((p[0] - N.X[a]) * dx + (p[1] - N.Y[a]) * dz) / L2)) : 0, d = Math.hypot(p[0] - N.X[a] - dx * u, p[1] - N.Y[a] - dz * u); if (d > 1) far.push([id, Math.round(d)]); let s = 0; for (let k = 1; k < Q.length; k++) s += Math.hypot(Q[k][0] - Q[k - 1][0], Q[k][1] - Q[k - 1][1]); if (Math.abs(s - l.len) > 0.06 * l.len + 60) legs++; }
        for (const ty in e.m) for (const g in e.m[ty]){ const m = e.m[ty][g]; if (!e.l.some(l => l.g === (g & 127)) || !m.mv.length || m.k > 10) gate.push([id, ty, g]); } }
      t.ok(V.size >= 340 && n > 1500, 'veier fra stedene langs hele kysten', [V.size, n]); t.eq(far.length + '/' + legs, '0/0', 'hver ender på etappen sin, og er så lang som den sier', far.slice(0, 5)); t.eq(gate.length, 0, 'og hver manøver hører til en av dem', gate.slice(0, 5));
      const at = (lat, lon) => { const p = K.natP(lat, lon); return K.hledSeaAt(N.sea, p.x * 1000, p.y * 1000) ? 1 : 0; }; t.eq([at(66, 5), at(71.3, 25), at(58.5, 4.5), at(70.6, 31.5), at(60.39, 5.31), at(63.45, 9.0 + 2.2), at(69.65, 18.95), at(61.1, 7.5)].join(''), '11110000', 'åpent vann: Norskehavet, Barentshavet, Nordsjøen og utenfor Vardø; ikke Bergen havn, Trondheim, Tromsø eller Sognefjellet'); } }
}
