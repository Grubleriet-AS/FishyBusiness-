// discord:54 (31.12.2026): hard squares and steps on the echo sounder's map, last seen north of Andøya. What a species has in a place (the
// location's level in the landing notes, its grounds' mean lift, the fleet's baseline) was read from the one 2 km cell the point lies in, so
// where two locations meet the fish changed by up to three times across the cell's side. It is read between the four nearest cells, as the
// stock is (stockW). Checked across every 2 km line round five places from Bergen to Båtsfjord, at one depth and openness (the unit
// tests have no map), so only what hangs on the place can jump. The Greenland halibut's area lines in eggaArea the same.
// Seen red 01.01.2027 against the working branch before the fix: 53-100 % at the five places and 0.6 for the Greenland halibut.
export default function (t){
  const K = t.K, S = K.newState(); K.set('S', S); const sps = ['torsk', 'hyse', 'sei', 'lyr', 'lange', 'brosme', 'uer', 'kveite', 'breiflabb', 'taskekrabbe'];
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
    // the Greenland halibut: along 17° E over the line at 70.5° N, no step of note in 20 m
    const H = 4000, egga = K.get('eggaArea'); let w = 0, lo = 9, hi = 0, p = null;
    for (let i = -400; i <= 400; i++){ const q = K.P(70.5, 17), v = egga({x:q.x, y:q.y + i / 50}, 600, H, 1); if (p !== null) w = Math.max(w, Math.abs(v - p)); p = v; lo = Math.min(lo, v); hi = Math.max(hi, v); }
    t.ok(w < 0.05 && lo < 0.5 * hi, `blåkveita: grensa ved 70,5° N er myk (høyst ${w.toFixed(3)} på 20 m), og nivåene på hver side står (${lo.toFixed(2)} og ${hi.toFixed(2)})`);
  } finally { K.set('isLand', l0); K.set('depthF', d0); K.set('exposure', e0); K.set('slopeAt', s0); K.set('skreiSpot', k0); K.set('hotspot', h0); }
}
