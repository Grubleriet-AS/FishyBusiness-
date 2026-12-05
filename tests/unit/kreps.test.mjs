// The Norway lobster in the crab pots set for it (S6, steg 190, 02.12.2026; Jonas: «Sjøkreps i teiner», «Valg når teina settes»;
// docs/planer/arter-i-sor.md S6). Where and when from the landing notes' pot fishery (krepsAv, fiske-arter.json), only in pots rigged for
// it (s.kr), the minimum size 13 cm (høstingsforskriften § 47 nr. 22), and the new file read without moving the other species' fish
// (fkBuild counts every species in fiske.json as the effort of a location; fiske-arter.json is read by fkaData alone).
export default function (t){
  const K = t.K, P = K.P, H = (m, d) => (Date.UTC(2028, m, d, 12) - K.EPOCH) / 3.6e6;
  K.set('S', K.newState()); t.ok(K.fkBuild(), 'fiske.json leses');
  const T = K.SPECIES.sjokreps; t.ok(T && T.shell && T.whole && T.tail && !T.live, 'sjøkrepsen er et skalldyr som landes rund (ikke levende), og står blant de siste i ALLSP');
  { const A = K.get('ALLSP'), i = A.indexOf('sjokreps'); t.eq(A.slice(i - 1, i + 1), ['taskekrabbe', 'sjokreps'], 'sjøkrepsen i ALLSP etter taskekrabben (og før hummeren, S4, og breiflabben, steg 192)'); }
  t.ok(K.get('PLAYSP').includes('sjokreps') && K.get('SHELL').includes('sjokreps'), 'den er spillerens');
  // the price from the notes (2025, boats under 28 m): 198 kr/kg over the year, 169-239 by month
  t.ok(Math.min(...T.pm) > 160 && Math.max(...T.pm) < 245 && T.cls[0][1] <= Math.min(...T.pm), `prisen per måned fra sedlene (${Math.min(...T.pm)}–${Math.max(...T.pm)} kr/kg), gulvet ikke over den laveste`);
  // where: the best place in a main area, a grid over the coast
  const best = (la0, la1, lo0, lo1, h) => { let v = 0; for (let la = la0; la <= la1; la += 0.05) for (let lo = lo0; lo <= lo1; lo += 0.1) v = Math.max(v, K.krepsAv(K.lokOfCell(P(la, lo)), h)); return v; };
  const MORE = [62.0, 63.1, 5.2, 8.0], SKAG = [58.0, 59.1, 7.0, 11.0], FIN = [70.3, 71.0, 22, 30], SEN = [69.0, 69.7, 16.5, 18.5];
  const mo = best(...MORE, H(2, 15)), sk = best(...SKAG, H(4, 15));
  t.ok(mo > 0.6, `Møre: sjøkreps i mars (${mo.toFixed(2)})`);
  t.ok(sk > 0.1 && sk < 0.6 * mo, `Skagerrak: mindre enn Møre (${sk.toFixed(2)} mot ${mo.toFixed(2)}), som sedlenes kilo per teinelanding (23 mot 97 kg)`);
  t.ok(best(...FIN, H(7, 15)) === 0 && best(...SEN, H(7, 15)) === 0, 'ingen i Finnmark eller ved Senja');
  // the lobster lives in its locations: in Møre a location without it in the notes has KREPS_AV.lo of the best
  { const L = K.KREPS_AV.lok, A = K.KREPS_AV; t.ok(L && L.some(v => v === 1) && L.some(v => Math.abs(v - A.nb) < 1e-6) && L.some(v => Math.abs(v - A.lo) < 1e-6), 'lokasjonene med sjøkreps i sedlene har alt, naboene halvparten, resten av hovedområdet litt'); }
  // only deeper than about 20 m (HI: 20-800 m)
  { const ar = K.AREAS.kreps; t.ok(ar(null, 10) === 0 && ar(null, 20) > 0.3 && ar(null, 20) < 0.7 && ar(null, 40) === 1, 'ikke grunnere enn rundt 20 m (HI: 20–800 m)'); }
  // the minimum size 13 cm (§ 47 nr. 22): the weight at it 35 g (SW Ireland's length-weight, 02-species-gear.js)
  t.ok(K.letGo('sjokreps', 0.03, P(62.5, 6.5), H(2, 15)) && !K.letGo('sjokreps', 0.06, P(62.5, 6.5), H(2, 15)), 'minstemålet: en kreps på 30 g slippes ut, 60 g holdes');
  // the pots: without the rig no lobster (it walks out of the vents); with it the lobster, and the crabs at KR.crab
  { const d0 = K.get('density'), luck0 = K.get('luck');
    // (little crab, so the pots do not fill)
    K.set('density', sp => sp === 'sjokreps' ? 1 : sp === 'krabbe' || sp === 'taskekrabbe' ? 0.002 : 0); K.set('luck', () => 1);
    try {
      const q = P(62.5, 6.5), soak = kr => { const s = {kind:'teine', pot:'big', n:12, a:q, b:q, tSet:0, acc:{}, dead:0, dry:true, bait:'makrell', cond:1}; if (kr) s.kr = 1;
        for (let h = 1; h <= 24; h++){ K.get('S').t = h * 60; K.soakHour(s, h); } return s.acc; };
      const a = soak(false), b = soak(true), kg = (A, sp) => (A[sp] || {}).kg || 0;
      t.ok(kg(a, 'sjokreps') === 0 && kg(b, 'sjokreps') > 0, `krabbeteinene tar ingen sjøkreps; satt for sjøkreps tar de ${kg(b, 'sjokreps').toFixed(1)} kg på et døgn`);
      t.near(kg(b, 'krabbe') / kg(a, 'krabbe'), K.KR.crab, 0.02, 'satt for sjøkreps tar de krabben med KR.crab av det krabbeteinene tar');
    } finally { K.set('density', d0); K.set('luck', luck0); K.get('S').t = 0; } }
  // the rig: the set's choice, else the last one chosen (the standing plan); never on the snow crab vessel's pots
  { const S = K.get('S'); S.pgear.pots.big = 12; S.pgear.bait = {makrell:50}; S.boat.pos = P(62.47, 6.4);   // (where the lobster is: the rig is offered only there)
    t.ok(!(K.cycleSpec('teine', null, 12) || {}).kr && K.potSp() === 'krabbe', 'uten valg: krabbeteiner');
    S.pgear.potRig = 'kreps';
    t.ok((K.cycleSpec('teine', null, 12) || {}).kr === true && K.potSp() === 'sjokreps', 'valgt sist for sjøkreps: driftsplanen setter dem for sjøkreps');
    t.ok(!(K.cycleSpec('teine', {kr:false}, 12) || {}).kr, 'valget på setningen går foran');
    // (the independent check) only where the Norway lobster is: in Finnmark the remembered rig sets them for crab, and the king crab's rules hold
    const b0 = S.boat.pos; S.pgear.potRig = 'kreps'; S.boat.pos = P(70.98, 25.97);
    t.ok(!(K.cycleSpec('teine', null, 12) || {}).kr && !(K.cycleSpec('teine', {kr:true}, 12) || {}).kr && K.potSp() === 'krabbe' && K.potSp(undefined, undefined, P(62.47, 6.4)) === 'sjokreps',
      'der det ikke er sjøkreps (Finnmark), settes teinene for krabbe også når sjøkreps ble valgt sist; reglene spør for krabbe der');
    S.boat.pos = b0; S.pgear.potRig = 'krabbe'; }
  // (the independent check) «haul and set again» puts the pots out as they were set: the lobster rig stays (startSet caught)
  { const S = K.get('S'), st0 = K.get('startSet'), q = P(69.4, 17.2); let cap = null;   // (at Senja, whose map the unit tests have; startSet is caught, so the place does not matter)
    if (!('fmt' in globalThis)) globalThis.fmt = (x, d) => (+x || 0).toFixed(d).replace('.', ',');   // (the UI's, ui/02-format-state.js)
    const hs0 = K.get('hsAt'); K.set('startSet', (kind, spec) => { cap = spec; return null; }); K.set('hsAt', () => 0.3);   // (the sea state needs the map's tiles)
    try { for (const kr of [true, false]){ cap = null; const s = {id:'t' + kr, kind:'teine', pot:'big', n:12, a:q, b:{x:q.x + 0.3, y:q.y}, tSet:0, acc:{}, dead:0, bait:'makrell', cond:1}; if (kr) s.kr = 1;
        S.sets.push(s); S.boat.pos = {...q}; S.boat.gop = {op:'haul', kind:'teine', sid:s.id, n:12, done:12, prog:0, reset:true, kg:0, rel:0, soak:24, dead:0, a:{...q}, b:{...q}};
        try { K.finishHaul(S.boat.gop, 1); } catch (e){ t.note('finishHaul: ' + e.message); }
        t.ok(cap && cap.pot === 'big' && !!cap.kr === kr, `trekk og sett ut igjen: teinene ut igjen ${kr ? 'for sjøkreps' : 'for krabbe'} (${JSON.stringify(cap)})`); } }
    finally { K.set('startSet', st0); K.set('hsAt', hs0); S.sets = []; S.boat.gop = null; } }
  // the rules: no quota, 13 cm, the release opening (vedlegg 3c), tended every seventh day (§§ 18, 29, 47)
  { const r = K.rulesAt({p:P(62.47, 6.4), H:H(2, 15), len:10, gear:'teiner', sp:'sjokreps'}), ids = (r.items || r.list || r.r || []).map(x => x.id || x.k || x[1]);
    t.ok(JSON.stringify(r).includes('kr47') && JSON.stringify(r).includes('13 cm'), `reglene for sjøkreps i teiner i Møre (kr47): ${ids.slice(0, 6).join(', ')}`); }
  // the effort: the other species' fish are the same whether fiske-arter.json is read or not (fkBuild does not count it): every table
  // fkBuild makes, built without the file and with it
  { const FK = K.FK, FKA = K.FKA, snap = () => { FK.af = undefined; const a = K.fkBuild(), o = {}; for (const k in a){ const v = a[k]; o[k] = v && v.length !== undefined && typeof v !== 'string' ? Array.from(v, x => Array.isArray(x) || (x && x.length !== undefined) ? Array.from(x) : x) : v; } return JSON.stringify(o); };
    FKA.d = false; const without = snap(); FKA.d = null; K.fkaData(); t.ok(K.krepsAv(K.lokOfCell(P(62.5, 6.4)), H(2, 15)) >= 0 && FKA.d && FKA.d.sp.sjokreps, 'fiske-arter.json leses');
    const withF = snap();
    t.ok(without.length > 1000 && without === withF, `tabellene fkBuild lager (innsatsen og tettheten for spillets arter fra fiske.json) er like med og uten fiske-arter.json (${(without.length / 1e6).toFixed(1)} MB)`); }
}
