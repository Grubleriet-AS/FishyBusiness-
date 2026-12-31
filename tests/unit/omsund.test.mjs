// Autonav led into a sound too shallow between its cells (discord:116, 31.12.2026): the grid's search sees the depth in the middle of each cell
// alone, so the havsjark on her way to Dønna was sent through a spot 1.5 m deep. The check of the legs (leiaMend) found nothing round it, and the
// same search was made five times more, with the ends turned and all, before the answer was «Fant ingen trygg rute dit.»: 20 s on a fast machine.
// leiaRoute0 and leiaMend (core/11-route.js) themselves, with two sounds: the short one has the shoal, the long one is clear.
export default async function (t){
  const K = t.K, put = {}, set = (n, v) => { const o = K.get(n); K.set(n, v); if (!(n in put)) put[n] = o; };
  K.set('S', K.newState());
  const AV = K.get('LEIA_AVOID');
  try {
    const a = {x:0, y:0}, b = {x:9, y:0}, same = async P => P;
    // the sounds: a point each at x 4.5, at these y; shoal: the sounds the boat does not get through
    let sounds = [], shoal = [], asked = 0;
    const shut = y => AV.some(q => Math.abs(q.x - 4.5) < 0.075 && Math.abs(q.y - y) < 0.075);
    set('mapNeed', async () => {}); set('mapSimAt', () => false); set('harbDeep', () => true); set('leiaLegOk', () => false); set('clearLine', () => false);
    set('leiaStraighten', same); set('leiaPull', same); set('obsRoute', (p, W) => W); set('obsLoad', async () => {}); set('lnetLoad', async () => {}); set('lnetRoute', async () => null);
    set('isLand', () => true); set('depthF', () => 1.5); set('rockOnLeg', () => null); set('coastSegHit', () => false);   // (land to the sides: no point beside the spot helps)
    set('leiaFind1', async () => null);   // (nor a search between the leg's ends)
    // (a leg through a shoal sound: from its point, or past it)
    set('leiaLegFail', async (p, q) => { for (const y of shoal) if (Math.abs(p.y - y) < 1e-6 && p.x === 4.5 || Math.abs(q.y - y) < 1e-6 && q.x === 4.5 || p.x < 4.5 && q.x > 4.5) return {x:4.5, y}; return null; });
    set('leiaFind', async () => { asked++; const y = sounds.find(y => !shut(y)); return y === undefined ? null : [{x:4.5, y}]; });
    const go = async (S0, bad) => { sounds = S0; shoal = bad; asked = 0; const r = await K.get('leiaRoute0')(a, b, null, null, true, {reroute:true}); return [r.why ? r.why[0] : r.wps.map(q => q.y).join(','), asked]; };
    t.eq(await go([1, 3], []), ['1,0', 1], 'er det korte sundet dypt nok, tas det, og det letes én gang');
    t.eq(await go([1, 3], [1]), ['3,0', 2], 'er det for grunt, tas det andre sundet');
    t.eq(await go([1, 2, 3], [1, 2]), ['3,0', 3], 'og det tredje når to er for grunne');
    t.eq(await go([1], [1]), ['Fant ingen trygg rute dit.', 2], 'finnes det ikke noe annet sund, er svaret nei etter ett søk til');
    const many = Array.from({length:30}, (_, i) => 1 + i), r = await go(many, many);
    t.ok(/^Fant ingen/.test(r[0]) && r[1] <= 8, 'letingen tar slutt når alle sundene er for grunne', r);
    t.eq(AV.length, 0, 'ingenting er stengt for neste rute');
  } finally { AV.length = 0; for (const n in put) K.set(n, put[n]); }
}
