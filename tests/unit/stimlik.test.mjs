// The fish at a place and hour are the same whoever was asked about before (D4-1b, 31.12.2026). The heading of the schools and of the good
// spots is kept per node, period and species (migNode, 03f-fiske.js), and the key had room for 16 species. The game has 19: the anglerfish
// shared the cod's place a period later, the wrasse the haddock's and the beaked redfish the saithe's, and the first one asked about decided for
// both. A jig boat asks about them all every minute, so the cod's schools went the anglerfish's way and not along the skrei's migration, and the
// same trip gave another catch by what the page had shown before. Here every species is asked about alone, and after all the others.
export default function (t){
  const K = t.K; K.set('S', K.newState()); const ALLSP = K.get('ALLSP'), MIGN = K.get('MIGN'), SCH = K.get('SCHOOL').T, HOT = K.get('HOT').T, H0 = 8904.4;
  const forget = () => { MIGN.a.clear(); K.get('LOKC').clear(); K.get('TRKM').clear(); K.get('DENT').H = NaN; };
  const places = {Lindesnes:[57.9, 7.0], Bergen:[60.4, 5.0], Lofoten:[68.2, 14.5], Senja:[69.4, 17.2], Vardø:[70.4, 31.2]};
  const bad = new Set(); let n = 0;
  for (const [name, [la, lo]] of Object.entries(places)){ const p = K.P(la, lo);
    for (const [kind, T, mw] of [[0, SCH, 1], [1, HOT, 0.7]]) for (const H of [H0, H0 + 61 * 24, H0 + 200 * 24]){ const k = Math.floor(H / T);
      for (const sp of ALLSP){ forget(); const own = K.migDir(sp, p, k, T, mw, kind);
        forget(); for (const d of [-256, -1, 0, 1, 256]) for (const s2 of ALLSP) for (const [k2, T2, m2] of [[0, SCH, 1], [1, HOT, 0.7]]) if (s2 !== sp || d || k2 !== kind) K.migDir(s2, p, Math.floor(H / T2) + d, T2, m2, k2);
        const after = K.migDir(sp, p, k, T, mw, kind); n++; if (own[0] !== after[0] || own[1] !== after[1]) bad.add(sp); } } }
  t.eq([...bad], [], 'stimene og de gode plassene går samme vei uansett hvilken art det ble spurt om før (' + ALLSP.length + ' arter, ' + n + ' svar)');
  // (Node has no map: water, 90 m and open sea everywhere)
  K.set('isLand', () => false); K.set('depthF', p => 90 + 20 * Math.sin(p.x)); K.set('expoFar', () => 160);
  // the skrei goes south-west through Lofoten in February also on a boat that jigs, which asks about every species every minute
  const lof = K.P(68.2, 14.5), Hf = (Date.UTC(2028, 1, 14) - +K.gDate(0)) / 36e5; forget(); for (let h = 0; h < 48; h++) for (const sp of ALLSP) K.density(sp, lof, Hf - 48 + h);
  let e = 0, no = 0; for (let j = 0; j < 8; j++){ const d = K.migDir('torsk', lof, Math.floor(Hf / SCH) - j, SCH, 1, 0); e += d[0]; no += d[1]; } const deg = (Math.atan2(e, no) * 180 / Math.PI + 360) % 360;
  t.ok(Math.abs(deg - 225) < 35, 'skreistimene i Lofoten går sørvest i februar også når alle artene er regnet ut hele tiden (' + deg.toFixed(0) + '°)');
  // and all of it together: the fish there, for every species, asked about first and after two days all along the coast
  const diff = new Set(); for (const [name, [la, lo]] of Object.entries(places)){ const p = K.P(la, lo); forget(); const a = ALLSP.map(sp => K.density(sp, p, H0));
    forget(); for (const [, [l2, o2]] of Object.entries(places)) for (const dx of [0, 0.7, 9]) for (let h = -48; h <= 12; h += 5) for (const sp of ALLSP) K.density(sp, {x:K.P(l2, o2).x + dx, y:K.P(l2, o2).y - dx}, H0 + h);
    ALLSP.forEach((sp, i) => { if (K.density(sp, p, H0) !== a[i]) diff.add(name + ' ' + sp); }); }
  t.eq([...diff].slice(0, 6), [], 'like mye fisk av hver art på samme sted og time, uansett hva som er regnet ut før');
}
