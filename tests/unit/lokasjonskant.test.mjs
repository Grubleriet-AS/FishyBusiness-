// discord:54 (31.12.2026): hard squares and steps on the echo sounder's map, last seen north of Andøya. What a species has in a place (the
// location's level in the landing notes, its grounds' mean lift, the fleet's baseline) was read from the one 2 km cell the point lies in, so
// where two locations meet the fish changed by up to three times across the cell's side. It is read between the four nearest cells, as the
// stock is (stockW). Checked across every 2 km line round five places from Bergen to Båtsfjord, at one depth and openness (the unit
// tests have no map), so only what hangs on the place can jump. The Greenland halibut's area lines in eggaArea the same.
// Seen red 01.01.2027 against the working branch before the fix: 53-100 % at the five places and 0.6 for the Greenland halibut.
export default function (t){
  const K = t.K, S = K.newState(); S.qseed = K.get('WORLD_SEED'); K.set('S', S); const sps = ['torsk', 'hyse', 'sei', 'lyr', 'lange', 'brosme', 'uer', 'kveite', 'breiflabb', 'taskekrabbe'];
  const inBasin = K.get('inBasin'), d0 = K.get('depthF'), l0 = K.get('isLand'), e0 = K.get('exposure'), s0 = K.get('slopeAt'), k0 = K.get('skreiSpot'), h0 = K.get('hotspot');
  try {
    K.set('isLand', () => false); K.set('depthF', () => 120); K.set('exposure', () => 0.8); K.set('slopeAt', () => 5); K.set('skreiSpot', () => 0.6); K.set('hotspot', () => 1);
    for (const [navn, lat, lon] of [['nord for Andøya', 69.5, 15.9], ['Bergen', 60.4, 4.9], ['Bodø', 67.25, 13.9], ['Hammerfest', 70.75, 23.4], ['Båtsfjord', 70.75, 29.9]]){
      const c = K.P(lat, lon), X = Math.floor(c.x / 2) * 2, Y = Math.floor(c.y / 2) * 2; let worst = 0, hva = '', n = 0, uten = 0;
      for (const mnd of [2, 6, 11]){ const H = (Date.UTC(2028, mnd, 20, 8) - K.EPOCH) / 3.6e6;
        for (let k = -8; k <= 8; k++) for (let j = -8; j < 8; j++) for (const ax of [0, 1]){
          const o = (ax ? X : Y) + j * 2 + 0.7, L = (ax ? Y : X) + k * 2, a = ax ? {x:o, y:L - 0.002} : {x:L - 0.002, y:o}, b = ax ? {x:o, y:L + 0.002} : {x:L + 0.002, y:o};
          if (inBasin(a) !== inBasin(b)) continue; if (K.lokOfCell(a).l !== K.lokOfCell(b).l) uten++;
          for (const sp of sps){ const va = K.density(sp, a, H), vb = K.density(sp, b, H), m = Math.max(va, vb); if (!(m > 0.02)) continue; n++;
            const v = Math.abs(va - vb) / m; if (v > worst){ worst = v; hva = `${sp} i måned ${mnd + 1}`; } } } }
      t.ok(n > 1000 && uten > 20 && worst < 0.05, `${navn}: fisken hopper høyst ${(worst * 100).toFixed(1)} % over en rutekant (${hva}; ${n} sammenligninger, ${uten} av kantene mellom to lokasjoner)`);
    }
    // a gap between the locations (two cells of none in the Vestfjord, 68° N): the step had moved from the cell's side to the line through
    // its middle, where the others' weight runs out. Every kilometre line round it, along and across. Seen red against 1d7ceace
    { const c = K.P(68, 14.5), X = Math.floor(c.x / 2) * 2, Y = Math.floor(c.y / 2) * 2, H = (Date.UTC(2027, 1, 15, 12) - K.EPOCH) / 3.6e6; let hull = 0, n = 0, worst = 0, hva = '';
      for (let k = -4; k <= 4; k++) for (let j = -4; j <= 4; j++) if (K.lokOfCell({x:X + k * 2 + 1, y:Y + j * 2 + 1}).l < 0) hull++;
      for (let k = -8; k <= 8; k++) for (let j = -16; j < 16; j++) for (const ax of [0, 1]){ const o = (ax ? X : Y) + j / 2 + 0.3, L = (ax ? Y : X) + k, a = ax ? {x:o, y:L - 0.002} : {x:L - 0.002, y:o}, b = ax ? {x:o, y:L + 0.002} : {x:L + 0.002, y:o};
        for (const sp of sps){ const va = K.density(sp, a, H), vb = K.density(sp, b, H), m = Math.max(va, vb); if (!(m > 0.02)) continue; n++; const v = Math.abs(va - vb) / m; if (v > worst){ worst = v; hva = sp; } } }
      t.ok(hull > 0 && n > 1000 && worst < 0.05, `Vestfjorden: fisken hopper høyst ${(worst * 100).toFixed(1)} % ved et hull mellom lokasjonene (${hva}; ${hull} ruter uten lokasjon, ${n} sammenligninger)`); }
    // the Greenland halibut: along 17° E over the line at 70.5° N, no step of note in 20 m
    const H = 4000, egga = K.get('eggaArea'); let w = 0, lo = 9, hi = 0, p = null;
    for (let i = -400; i <= 400; i++){ const q = K.P(70.5, 17), v = egga({x:q.x, y:q.y + i / 50}, 600, H, 1); if (p !== null) w = Math.max(w, Math.abs(v - p)); p = v; lo = Math.min(lo, v); hi = Math.max(hi, v); }
    t.ok(w < 0.05 && lo < 0.5 * hi, `blåkveita: grensa ved 70,5° N er myk (høyst ${w.toFixed(3)} på 20 m), og nivåene på hver side står (${lo.toFixed(2)} og ${hi.toFixed(2)})`);
    // and in January along 13° E over 70° N, where the winter moves the fish north (0.55 south of it, 1.3 north of it): seen red against 1d7ceace (0.750)
    const Hj = (Date.UTC(2027, 0, 10, 12) - K.EPOCH) / 3.6e6; w = 0; lo = 9; hi = 0; p = null;
    for (let i = -400; i <= 400; i++){ const q = K.P(70, 13), v = egga({x:q.x, y:q.y + i / 50}, 600, Hj, 1); if (p !== null) w = Math.max(w, Math.abs(v - p)); p = v; lo = Math.min(lo, v); hi = Math.max(hi, v); }
    t.ok(w < 0.05 && lo < 0.5 * hi, `blåkveita i januar: grensa ved 70° N er myk (høyst ${w.toFixed(3)} på 20 m), og nivåene på hver side står (${lo.toFixed(2)} og ${hi.toFixed(2)})`);
    // the Fiskeguide reads the season at the boat with denAv on a copy of the place, the skrei at its mean spot (hereAv in ui/06f-fishguide.js): the same
    // four cells as the sea, no step at a border (found 01.01.2027 in the kontroll: saithe 0.64 in the guide against 2.06 in the sea). And
    // the sea is smoothed once: its sum is the four cells' own, by their weights. Seen red against 47acf396, where denAv read one cell
    const wd = K.get('tempDepthK'), wl = K.get('feltWl'); try { K.set('tempDepthK', () => 1); K.set('feltWl', c => 1 + (c.l + 1) % 4);   // (a lift that differs by location: with the same everywhere a second smoothing would not show)
      const H15 = (Date.UTC(2027, 7, 15, 12) - K.EPOCH) / 3.6e6, T15 = K.denTime(H15), guide = (p, sp, H, T) => K.denAv(sp, Object.assign({}, K.denPlace(p), {skr:0.6}), H, T);
      const one = (q, c) => Object.assign({}, q, {c, n:null});
      const pv = K.P(69.0089, 16.3521), qv = Object.assign({}, K.denPlace(pv), {skr:0.6}), vil = qv.n.reduce((a, [c, w]) => a + w * K.denAv('sei', one(qv, c), H15, T15), 0), fikk = guide(pv, 'sei', H15, T15);
      t.ok(Math.abs(fikk - vil) < 1e-9 && qv.c === K.lokOfCell(pv), `guiden ved Andfjorden i august: sei ${fikk.toFixed(2)}, de fire rutene gir ${vil.toFixed(2)}`);
      for (const [navn, lat, lon] of [['Andfjorden', 69.0089, 16.3521], ['Bergen', 60.4, 4.9], ['Båtsfjord', 70.75, 29.9]]){
        const c = K.P(lat, lon), X = Math.floor(c.x / 2) * 2, Y = Math.floor(c.y / 2) * 2; let worst = 0, hva = '', n = 0, skjev = 0;
        for (let k = -8; k <= 8; k++) for (let j = -8; j < 8; j++) for (const ax of [0, 1]){
          const o = (ax ? X : Y) + j * 2 + 0.7, L = (ax ? Y : X) + k * 2, a = ax ? {x:o, y:L - 0.002} : {x:L - 0.002, y:o}, b = ax ? {x:o, y:L + 0.002} : {x:L + 0.002, y:o};
          if (K.lokOfCell(a).l === K.lokOfCell(b).l) continue;
          for (const sp of sps){ const va = guide(a, sp, H15, T15), vb = guide(b, sp, H15, T15), m = Math.max(va, vb); if (!(m > 0.02)) continue; n++; const v = Math.abs(va - vb) / m; if (v > worst){ worst = v; hva = sp; }
            const q = K.denPlace(a), hel = K.denSp(sp, q, H15, T15), sum = q.n.reduce((s, [c, w]) => s + w * K.denSp(sp, one(q, c), H15, T15), 0); skjev = Math.max(skjev, Math.abs(hel - sum) / Math.max(1e-6, sum)); } }
        t.ok(n > 50 && worst < 0.05, `guiden ved ${navn}: sesongen hopper høyst ${(worst * 100).toFixed(1)} % mellom to lokasjoner (${hva}; ${n} sammenligninger)`);
        t.ok(skjev < 1e-9, `sjøen ved ${navn}: jevnet ut én gang (avvik fra de fire rutenes sum ${skjev.toExponential(1)})`);
      }
    } finally { K.set('tempDepthK', wd); K.set('feltWl', wl); }
  } finally { K.set('isLand', l0); K.set('depthF', d0); K.set('exposure', e0); K.set('slopeAt', s0); K.set('skreiSpot', k0); K.set('hotspot', h0); }
}
