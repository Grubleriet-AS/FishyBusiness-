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
  } finally { SJO.on = on; INN.hjem = h0; if (sill === undefined) delete SILL.rbX; else SILL.rbX = sill; }
  // the file itself: only homes that exist, boats short enough to have one, and the three reasons
  const ids = new Set([...K.get('RORBUER').map(r => r.id), ...K.get('PORTS').map(p => p.id)]), bad = [];
  for (const [id, o] of Object.entries(h0 || {})){ if (!ids.has(id)) bad.push(id); for (const [k, w] of Object.entries(o)) if (!V[k] || V[k].len > 15 || !['trangt', 'grunt', 'bru'].includes(w)) bad.push(id + ' ' + k + ' ' + w); }
  t.eq(bad, [], 'innseiling.json «hjem»: stedene finnes, båtene er opp til 15 m, og grunnen er en av tre');
}
