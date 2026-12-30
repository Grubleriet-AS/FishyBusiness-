// The places moved to a real quay with water enough (steg 289, tools/steder/kaiflytt.py): an old save has the place by its id, so the id a
// shop or a yard had from where it stood before must give the new quay (steder.json's «was»), a plant its register id and one of Senja's own
// its own. Twelve that moved far, from the south to the north, with where they stood before 26.12.2026.
const OLD = [['sb309606_1596130', 'Mandal utstyrsbutikk', 309.989, 1596.389], ['sv221002_1532990', 'Hellvik småbåtverft', 221.002, 1532.99], ['mVA2', null, 287.345, 1589.737], ['sv497780_1406590', 'Nesbru småbåtverft', 497.78, 1406.59],
  ['mM2047', null, 266.486, 1102.503], ['sv507351_938129', 'Stokkøy småbåtverft', 507.351, 938.129], ['sb565668_892303', 'Nord-Statland utstyrsbutikk', 565.668, 892.303], ['mST460', null, 439.02, 959.879],
  ['sv757611_517436', 'Engeløya småbåtverft', 757.611, 517.436], ['mN2350', null, 676.19, 496.42], ['sb970163_264504', 'Lauksletta utstyrsbutikk', 970.163, 264.504], ['mF69', null, 1304.991, 220.124]];
export default function (t){
  const K = t.K, d = (a, b) => 1000 * Math.hypot(a.x - b.x, a.y - b.y);
  for (const [id, name, x, y] of OLD){ const pt = K.portById(id), U = K.UNITS[id], f = K.quayFace(id, 'main'), was = {x, y};
    t.ok(!!pt && !!U && !!f, id + ': id-en fra en gammel lagring finner stedet'); if (!pt || !U || !f) continue; const m = d({x:U.o[0] / 1000, y:U.o[1] / 1000}, was);
    t.ok(m > 100 && m <= 900, id + ' ' + pt.name + ': og det står ved den nye kaia, ' + Math.round(m) + ' m unna'); if (name) t.eq(pt.name, name, id + ': med samme navn');
    t.ok(d(pt.p, {x:f.x / 1000, y:f.z / 1000}) < 60, id + ': punktet båten settes på når spillet lastes (11-boot.js), er foran den kaia'); }
  // none of the places has two entries, and every id the «was» list gives is one place
  const W = K.STEDER_D.was || {}, ids = K.PORTS.map(p => p.id); t.eq(ids.length, new Set(ids).size, 'ingen id to ganger'); t.eq(Object.values(W).filter(v => !ids.includes(v)), [], 'hver gammel id er et sted');
  // No ferry comes in where a boat lies at a quay (26.12.2026: the moves had put Vega, Kvitsøy, Stuvland and Strønstad on a ferry's own quay, and
  // Nordnesøya and Namsos yard had stood on one before; Autonav found no way past her). Her place there is half her length and 8 m off the end of
  // her leg, bow in (05b-ferje.js ferjeAt); the boat is one of 15 m by 5
  const F = K.ferjeInit(), P = [], box = (x, z, ux, uz, L, B) => [[1, 1], [1, -1], [-1, -1], [-1, 1]].map(([i, j]) => [x + ux * L / 2 * i - uz * B / 2 * j, z + uz * L / 2 * i + ux * B / 2 * j]);
  const gap = (A, C) => Math.max(...[A, C].flatMap(Q => [0, 1].map(i => { const e = [Q[i + 1][0] - Q[i][0], Q[i + 1][1] - Q[i][1]], n = Math.hypot(...e), r = R => { const v = R.map(q => (-e[1] * q[0] + e[0] * q[1]) / n); return [Math.min(...v), Math.max(...v)]; }, a = r(A), c = r(C); return Math.max(a[0] - c[1], c[0] - a[1]); })));
  for (const s of F.s) if (!s.lg) for (const p of s.pats) for (const R of p.R) for (const end of [0, 1]){ const o = Math.min(s.L / 2000 + 0.008, R.len * 0.25), a = K.atRoute(R, end ? R.len - o : o); P.push({x:a.p.x * 1000, z:a.p.y * 1000, b:box(a.p.x * 1000, a.p.y * 1000, Math.sin(a.hd), -Math.cos(a.hd), s.L, s.B), n:s.key}); }
  const hit = K.PORTS.filter(q => K.UNITS[q.id]).map(q => { const f = K.quayFace(q.id, 'main'), x = f.x + f.nx * 2.9, z = f.z + f.nz * 2.9, B = box(x, z, f.ux, f.uz, 15, 5), g = Math.min(99, ...P.filter(v => Math.hypot(v.x - x, v.z - z) < 160).map(v => gap(B, v.b))); return g < 4 ? q.name + ' ' + g.toFixed(1) + ' m' : null; }).filter(Boolean);
  t.ok(P.length > 1000, 'fergeplassene er lest: ' + P.length); t.eq(hit, [], 'ingen ferje ligger der en båt på 15 m ligger ved kaia');
}
