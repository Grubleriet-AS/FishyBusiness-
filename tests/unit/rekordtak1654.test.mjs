// tilbakemelding #1654: the lag's records did not show a player's own saithe of 34.8 kg, only a smaller one of another member. The
// server takes no record over the species' ceiling (lag2_rec_cap, lagRecCap in core/09r-lag.js: five spreads over the middle fish), and
// the game does not send one (recSync, ui/10x-lag.js), but the sea's own draw (sampleFish, 03-simulation.js) went to the end of the
// normal draw (gauss floors its first number at 1e-9: about 6.4 spreads), so a saithe of up to 69 kg could come aboard and become a
// record no lag ever sees. The sea's heaviest fish of every species the records know is now at most its ceiling.
export default function (t){
  const K = t.K; K.set('S', K.newState());
  const shr = {v:0}; K.set('skreiShare', () => shr.v);   // the cod's two curves: the coastal cod (0) and the skrei (1)
  const p = K.P(68.2, 14.5), H = (Date.UTC(2028, 2, 10, 12) - K.EPOCH) / 36e5;
  const zTop = K.gauss(0, 0);   // the largest number the draw itself can give
  t.ok(zTop > 6, `trekningen kan gi ${zTop.toFixed(2)} standardavvik over midten`);
  K.set('gauss', () => zTop);
  const over = [];
  for (const v of [0, 1]) for (const sp of Object.keys(K.SPECIES)){
    shr.v = v;
    const cap = K.lagRecCap(sp); if (!cap) continue;
    const kg = Math.round(K.sampleFish(sp, p, H) * 10) / 10;   // a record is kept to a tenth (recCatch, 09b-records.js)
    if (kg > cap && !(K.SPECIES[sp].maxKg && kg > K.SPECIES[sp].maxKg) && !over.includes(sp + ' ' + kg + ' > ' + cap)) over.push(sp + ' ' + kg + ' > ' + cap);
  }
  t.eq(over.join(', '), '', 'havets tyngste fisk av hver art er aldri over taket for lagets rekorder (sei ' + Math.round(K.sampleFish('sei', p, H) * 10) / 10 + ' kg, tak ' + K.lagRecCap('sei') + ' kg)');
}
