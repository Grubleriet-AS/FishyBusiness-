// Where a boat of up to 15 m has no way in to a rorbu or a naust by the chart's own depths (steg 146, 02.01.2027): innseiling.json «hjem», measured with the planner (tools/autonav/benk.py --hjem,
// grenser.py --hjem-data). siteFits turns her away there, siteWhy says why, and nothing is asked with the old Autonav (the depths off).
export default function (t){
  const K = t.K, INN = K.get('INNSEILING'), SJO = K.get('SJO'), V = K.get('VESSELS'), SILL = K.get('SITE_SILL'), on = SJO.on, h0 = INN.hjem, sill = SILL.rbX;
  try {
    INN.hjem = {rbX:{kyst15:'trangt', sjarkny:'grunt'}}; SJO.on = true;
    t.eq(['kyst15', 'sjarkny', 'sjark', 'skiff'].map(k => K.siteFits(k, 'rbX')), [false, false, true, true], 'siteFits: bare båtene som ikke kommer inn, avvises');
    t.ok(K.siteFits('kyst15', 'rbZ') && K.siteFits('kyst15'), 'siteFits: et annet sted, og uten sted, som før');
    const w = K.siteWhy('kyst15', 'rbX'), g = K.siteWhy('sjarkny', 'rbX'), n = K.siteWhy('kyst15', 'rbX', true);
    t.ok(w && /^Rorbua i .*tar ikke båten\. Innseilingen hit er for trang for en båt på 15 m\./.test(w[0]) && /too narrow for a 15 m/.test(w[1]), 'siteWhy: for trangt, på norsk og engelsk', w);
    t.ok(g && /for grunn for en dypgang på 2,1 m/.test(g[0]) && /too shallow for a draught of 2\.1 m/.test(g[1]), 'siteWhy: for grunt, på norsk og engelsk', g);
    t.ok(n && /^Naustet tar ikke båten/.test(n[0]), 'siteWhy: naustet', n);
    SILL.rbX = 1.6; t.ok(/1,6 m/.test(K.siteWhy('kyst15', 'rbX')[0]), 'siteWhy: terskelen sier mer og står først'); if (sill === undefined) delete SILL.rbX; else SILL.rbX = sill;
    SJO.on = false; t.ok(K.siteFits('kyst15', 'rbX') && K.siteWhy('kyst15', 'rbX') === null, 'med den gamle Autonaven er alt som før');
    SJO.on = true; INN.hjem = undefined; t.ok(K.siteFits('kyst15', 'rbX'), 'uten tabellen er alt som før');
    // what goes to such a rorbu goes to the nearest place that takes her, as from a quay that is too shallow (shallowOut, 06c-steder.js)
    const R = K.get('RORBUER').find(r => /^rb/.test(r.id) && K.siteFits('kyst15', r.id)), S0 = K.get('S'), T = K.newState(), way = () => [{x:1, y:1, leia:true}, {x:R.p.x, y:R.p.y, port:R.id}]; INN.hjem = {[R.id]:{kyst15:'trangt'}}; K.set('S', T); K.ensureFleet(); T.me = T.cur;
    try { Object.assign(T.boat, {status:'port', port:R.id, berth:'main', type:'kyst15', pos:{...R.p}}); T.boatName = 'Havella'; T.log = []; T.draft = way(); T.ops = {home:R.id, M:null, made:{key:'x'}};
      SJO.on = false; K.shallowOut(); t.eq([T.boat.port, T.ops.home, T.draft[1].port, T.log.length], [R.id, R.id, R.id, 0], 'med den gamle blir hun liggende ved rorbua');
      SJO.on = true; const q = K.portById(K.yardFor('kyst15', R.id)); K.shallowOut();
      t.ok(q && !q.rorbu && !K.placeWhy(q, 'kyst15') && K.get('PORTS').every(p => K.placeWhy(p, 'kyst15') || K.dist(p.p, R.p) >= K.dist(q.p, R.p) - 1e-9), 'det nærmeste stedet som tar henne', q && q.name);
      t.eq([T.boat.port, T.ops.home, T.ops.made.key, T.draft[1].port], [q.id, q.id, null, q.id], 'båten, driftsplanen og ruta i kartplotteren flyttes dit');
      t.ok(T.log.length === 2 && T.log.every(l => /^Rorbua i .*tar ikke båten\. Innseilingen hit er for trang/.test(l.no) && !/undefined|null/.test(l.no + l.en)), 'og loggen sier hvorfor', T.log.map(l => l.no));
      Object.assign(T.boat, {status:'sailing', port:null, pos:{x:1, y:1}}); T.plan = {wps:way(), idx:0, speed:6}; K.shallowOut(); t.eq([T.plan.wps[1].port, T.plan.alt], [q.id, true], 'på vei dit: ruta går til det som tar henne');
      Object.assign(T.boat, {type:'sjark', status:'port', port:R.id}); K.shallowOut(); t.eq(T.boat.port, R.id, 'sjarken blir liggende');
    } finally { K.set('S', S0); }
  } finally { SJO.on = on; INN.hjem = h0; if (sill === undefined) delete SILL.rbX; else SILL.rbX = sill; }
  // the file itself: only homes that exist, boats short enough to have one, and the three reasons
  const ids = new Set([...K.get('RORBUER').map(r => r.id), ...K.get('PORTS').map(p => p.id)]), bad = [];
  for (const [id, o] of Object.entries(h0 || {})){ if (!ids.has(id)) bad.push(id); for (const [k, w] of Object.entries(o)) if (!V[k] || V[k].len > 15 || !['trangt', 'grunt', 'bru'].includes(w)) bad.push(id + ' ' + k + ' ' + w); }
  t.eq(bad, [], 'innseiling.json «hjem»: stedene finnes, båtene er opp til 15 m, og grunnen er en av tre');
}
