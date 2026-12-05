// #358: the season and the place (denAv) is one function that the sea (denSp) and the Fiskeguide both ask. A species without its own
// table has the coast's season, and the redfish outside its open months (June-August) stands at 0.15 of it.
export default function (t){
  const K = t.K, q = {c:{l:-1, lat:69.3}, p:{x:860, y:350}, d:80, E:0.5, edge:0.5, h:1}, at = (y, m) => (Date.UTC(y, m, 15, 12) - K.EPOCH) / 36e5;
  const Hj = at(2027, 6), Ho = at(2027, 9), Tj = K.denTime(Hj), krabbe = K.denAv('krabbe', q, Hj, Tj);
  t.near(krabbe, Tj.krabbe.av, 1e-12, 'kongekrabben: kystens sesong (stedet er kingArea, ikke sesongen)');
  const uj = K.denAv('uer', q, Hj, Tj), To = K.denTime(Ho), uo = K.denAv('uer', q, Ho, To), uo1 = (() => { const T = {...To, uerOpen:true}; return K.denAv('uer', q, Ho, T); })();
  t.ok(uj > 0 && Tj.uerOpen, 'uer i juli: åpen, sesongen står (' + uj.toFixed(3) + ')');
  t.near(uo, 0.15 * uo1, 1e-12, 'uer i oktober: 0,15 av det den ville hatt åpen');
}
