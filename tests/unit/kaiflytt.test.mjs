// The places moved to a real quay with water enough (steg 289, tools/steder/kaiflytt.py): an old save has the place by its id, so the id a
// shop or a yard had from where it stood before must give the new quay (steder.json's «was»), a plant its register id and one of Senja's own
// its own. Twelve that moved far, from the south to the north, with where they stood before 26.12.2026.
const OLD = [['sb309606_1596130', 'Mandal utstyrsbutikk', 309.989, 1596.389], ['sv221002_1532990', 'Hellvik verft', 221.002, 1532.99], ['mVA90', null, 306.124, 1594.115], ['sv497780_1406590', 'Nesbru verft', 497.78, 1406.59],
  ['mM294', null, 294.195, 1085.561], ['sv443667_978429', 'Melandsjø verft', 444.489, 978.044], ['sb565668_892303', 'Nord-Statland utstyrsbutikk', 565.668, 892.303], ['mST460', null, 439.02, 959.879],
  ['sv757611_517436', 'Engeløya verft', 757.611, 517.436], ['mN2350', null, 676.19, 496.42], ['sb970163_264504', 'Lauksletta utstyrsbutikk', 970.163, 264.504], ['mF69', null, 1304.991, 220.124]];
export default function (t){
  const K = t.K, d = (a, b) => 1000 * Math.hypot(a.x - b.x, a.y - b.y);
  for (const [id, name, x, y] of OLD){ const pt = K.portById(id), U = K.UNITS[id], f = K.quayFace(id, 'main'), was = {x, y};
    t.ok(!!pt && !!U && !!f, id + ': id-en fra en gammel lagring finner stedet'); if (!pt || !U || !f) continue; const m = d({x:U.o[0] / 1000, y:U.o[1] / 1000}, was);
    t.ok(m > 100 && m <= 900, id + ' ' + pt.name + ': og det står ved den nye kaia, ' + Math.round(m) + ' m unna'); if (name) t.eq(pt.name, name, id + ': med samme navn');
    t.ok(d(pt.p, {x:f.x / 1000, y:f.z / 1000}) < 60, id + ': punktet båten settes på når spillet lastes (11-boot.js), er foran den kaia'); }
  // none of the places has two entries, and every id the «was» list gives is one place
  const W = K.STEDER_D.was || {}, ids = K.PORTS.map(p => p.id); t.eq(ids.length, new Set(ids).size, 'ingen id to ganger'); t.eq(Object.values(W).filter(v => !ids.includes(v)), [], 'hver gammel id er et sted');
}
