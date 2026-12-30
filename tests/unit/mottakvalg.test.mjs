// Which fish plant stands where (steg 323, core/06b-coastports.js plantLooks): the building follows what the place takes in, no two
// neighbours have the same one, and the choice is the same every time.
export default function (t){
  const K = t.K, {UNITA, PORTS, natLL} = K, by = Object.fromEntries(PORTS.map(p => [p.id, p]));
  const R = UNITA.filter(U => by[U.id] && by[U.id].mottak || by[U.id] && by[U.id].mk).map(U => ({U, p:by[U.id], t:by[U.id].mk ? by[U.id].mk.tot / 1000 : 0, k:by[U.id].mk ? by[U.id].mk.kg / 1000 : 0, lat:natLL({x:U.o[0] / 1000, y:U.o[1] / 1000}).lat}));
  t.ok(R.length > 150 && R.every(r => 'abcdef'.includes(r.U.v) && r.U.v.length === 1 && r.U.c >= 0 && r.U.c < 4), 'hvert mottak har et av de seks byggene og en farge (' + R.length + ')');
  const top = R.slice().sort((a, b) => b.k - a.k)[0]; t.ok(top.p.name === 'Myre' && top.U.v === 'c', 'det største mottaket for kystbåtene (' + top.p.name + ', ' + Math.round(top.k) + ' tonn) har det største anlegget');
  const sild = R.filter(r => r.t > 20000); t.ok(sild.length > 5 && sild.every(r => 'fc'.includes(r.U.v)), 'sild- og makrellmottakene, som tar det meste fra havbåtene, har fabrikk: ' + sild.map(r => r.p.name).join(', '));
  const feil = R.filter(r => ('fc'.includes(r.U.v) && r.t < 3000) || ('de'.includes(r.U.v) && r.t >= 300) || ('ab'.includes(r.U.v) && (r.t < 100 || r.t > 4000)));
  t.ok(!feil.length, 'fabrikken står bare der det landes mye, det lille bruket der det landes lite' + (feil.length ? ': ' + feil.slice(0, 5).map(r => r.p.name + ' ' + r.U.v + ' ' + Math.round(r.t)).join(', ') : ''));
  const d = (a, b) => Math.hypot(a.U.o[0] - b.U.o[0], a.U.o[1] - b.U.o[1]), nn = r => R.filter(q => q !== r).sort((a, b) => d(a, r) - d(b, r))[0];
  const like = R.filter(r => nn(r).U.v === r.U.v); t.ok(!like.length, 'ingen har samme bygg som naboen' + (like.length ? ': ' + like.slice(0, 5).map(r => r.p.name + '/' + nn(r).p.name).join(', ') : ''));
  const n = {}; for (const r of R) n[r.U.v] = (n[r.U.v] || 0) + 1; t.ok('abcdef'.split('').every(v => n[v] >= 6), 'alle seks er i bruk: ' + JSON.stringify(n));
  const old = (lo, hi) => { const q = R.filter(r => r.lat >= lo && r.lat < hi); return q.filter(r => 'dbf'.includes(r.U.v)).length / q.length; };
  t.ok(old(57, 69) > old(70, 72), 'flere gamle bygg i sør og i Lofoten (' + Math.round(old(57, 69) * 100) + ' %) enn i Finnmark (' + Math.round(old(70, 72) * 100) + ' %)');
  const L = R.map(r => ({id:r.U.id, t:r.t, k:r.k, lat:r.lat, lon:20, x:r.U.o[0] / 1000, y:r.U.o[1] / 1000})), a = K.plantLooks(L), b = K.plantLooks(L.slice().reverse()); t.ok(JSON.stringify(L.map(q => a[q.id])) === JSON.stringify(L.map(q => b[q.id])), 'samme valg uansett rekkefølge');
  t.ok(K.portLabel(R.find(r => r.U.v === 'd').p).endsWith('fiskebruk'), 'et gammelt mottak heter fiskebruk');
}
