// The cod by main area (COD_AREA in core/03f-fiske.js, 05.11.2026): the landing notes per vessel-day give Finnmark about twice Senja in
// the skrei season (boats under 11 m with jig, March 2025-2026: West Finnmark 892 kg a day, East Finnmark 664, Senja 430). The table
// lifts only Finnmark, the skrei more than the resident cod, and leaves Senja and Lofoten as they were. The levels by month for Lofoten and
// Helgeland are AREA_MON's (AR4, 30.11.2026), tested at the end.
export default function (t){
  const K = t.K, P = K.P, H = (m, d) => (Date.UTC(2028, m, d, 8) - K.EPOCH) / 3.6e6;
  K.set('S', K.newState()); t.ok(K.fkBuild() && K.FK.af.torsk, 'fiske.json leses');
  const at = (lat, lon, h) => { const p = P(lat, lon), T = {H:h, fk:K.fkMonth(h), skf:{}}; T.torsk = {av:K.seasonal(K.SPECIES.torsk.av, h), sf:1}; return K.fkAvail('torsk', {p, d:100, E:0.8, skr:1, c:K.lokOfCell(p)}, T); };
  const lok = (lat, lon) => { const c = K.lokOfCell(P(lat, lon)); return c.l >= 0 ? K.RU.lok[c.l].c : '-'; };
  const GJE = [71.15, 25.40], VARDO = [70.40, 31.20], LOF = [68.13, 14.45], HUS = K.natLL(K.GROUNDS[0].p);
  t.ok(lok(...GJE).startsWith('04') && lok(...VARDO).startsWith('03') && lok(...LOF).startsWith('00') && lok(HUS.lat, HUS.lon).startsWith('05'), `stedene ligger i 04, 03, 00 og 05: ${lok(...GJE)}, ${lok(...VARDO)}, ${lok(...LOF)}, ${lok(HUS.lat, HUS.lon)}`);
  const mar = H(2, 10), keep = {...K.COD_AREA};
  const g1 = at(...GJE, mar), v1 = at(...VARDO, mar), l1 = at(...LOF, mar), h1 = at(HUS.lat, HUS.lon, mar);
  for (const k in K.COD_AREA) K.COD_AREA[k] = [1, 1];
  const g0 = at(...GJE, mar), v0 = at(...VARDO, mar), l0 = at(...LOF, mar), h0 = at(HUS.lat, HUS.lon, mar);
  Object.assign(K.COD_AREA, keep);
  t.ok(g1 / g0 > 1.4 && g1 / g0 < 2, `Vest-Finnmark i mars løftes (${(g1 / g0).toFixed(2)}×)`);
  t.ok(v1 / v0 > 1.4 && v1 / v0 < 2.3, `Øst-Finnmark i mars løftes (${(v1 / v0).toFixed(2)}×)`);
  // COD_AREA leaves Lofoten and Senja as they were; AR4 (30.11.2026) moves a main area's level by month in AREA_MON instead: the cod in
  // Vestfjorden and Lofoten (00) up in January-March and down in April-June, Helgeland's (06) up in both, the saithe in 00 down in the
  // winter and up in the autumn (the notes' kilos per jig landing against Senja; the figures by the table in 03f-fiske.js)
  t.ok(l1 === l0 && h1 === h0, 'COD_AREA rører ikke Lofoten og Senja');
  { const A = K.AREA_MON, keepA = JSON.parse(JSON.stringify(A)), may = H(4, 15), feb = H(1, 15), HEL = [66.0, 12.3];
    t.ok(lok(...HEL).startsWith('06'), 'Helgeland-punktet ligger i 06: ' + lok(...HEL));
    const a1 = [at(...LOF, feb), at(...LOF, may), at(...HEL, feb), at(HUS.lat, HUS.lon, feb)];
    for (const sp in A) for (const k in A[sp]) A[sp][k] = A[sp][k].map(() => 1);
    const a0 = [at(...LOF, feb), at(...LOF, may), at(...HEL, feb), at(HUS.lat, HUS.lon, feb)];
    for (const sp in A) Object.assign(A[sp], keepA[sp]);
    t.near(a1[0] / a0[0], 1.5, 0.1, 'torsk i Lofoten midt i februar × 1,5'); t.near(a1[1] / a0[1], 0.8, 0.05, 'og × 0,8 midt i mai');
    t.near(a1[2] / a0[2], 2.0, 0.15, 'torsk på Helgeland midt i februar × 2,0'); t.ok(a1[3] === a0[3], 'Senja er som før');
    const fk = K.fkMonth(feb), cL = K.lokOfCell(P(...LOF)); t.near(K.areaMon('sei', cL.l, fk), 0.35, 1e-9, 'seien i Lofoten midt i februar × 0,35'); t.near(K.areaMon('sei', K.lokOfCell(P(HUS.lat, HUS.lon)).l, fk), 1, 1e-9, 'seien ved Senja × 1');
    t.near(K.areaMon('sei', cL.l, K.fkMonth(H(9, 15))), 1.3, 0.03, 'og × 1,3 midt i oktober i Lofoten'); }
  t.ok(K.COD_AREA['04'][1] > K.COD_AREA['04'][0] && K.COD_AREA['03'][1] > K.COD_AREA['03'][0], 'skreien løftes mer enn den stedegne torsken');
}
