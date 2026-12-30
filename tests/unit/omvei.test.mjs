// Autonav's needless detours (discord:1, 30.12.2026): the way along the fairway net was kept whenever it was under 1.8 times the straight
// line, without asking the grid at all, so a boat bound for a plant 21.5 km off went 37 km round the islets where a way of 22 km, farther
// from land, was there. leiaRoute0 (core/11-route.js) itself, with the net's way and the grid's given.
export default async function (t){
  const K = t.K, put = {}, set = (n, v) => { const o = K.get(n); K.set(n, v); if (!(n in put)) put[n] = o; };
  K.set('S', K.newState());
  try {
    const a = {x:0, y:0}, b = {x:21.5, y:0}, same = async P => P;
    // a way of km kilometres from a to b by one point to the side
    const by = km => [{x:10.75, y:Math.sqrt((km / 2) ** 2 - 10.75 ** 2)}];
    set('mapNeed', async () => {}); set('mapSimAt', () => false); set('harbDeep', () => true); set('leiaLegOk', () => false); set('clearLine', () => false);
    set('leiaStraighten', same); set('leiaMend', same); set('leiaPull', same); set('obsRoute', (p, W) => W); set('obsLoad', async () => {}); set('lnetLoad', async () => {});
    let asked = 0, shore = -1; set('legRuns', (p, q) => [[0, Math.hypot(q.x - p.x, q.y - p.y)]]); set('inHarbour', () => false); set('coastDistM', () => shore);   // (shore: m to the fine coast along every way, -1 none near)
    const go = async (net, grid, opt) => { asked = 0;
      set('lnetRoute', async () => ({pre:[a, by(net)[0]], net:[by(net)[0], by(net)[0]], post:[by(net)[0], b], soft:0, preLane:false, postLane:false}));
      set('leiaFind', async () => { asked++; return grid ? by(grid) : null; });
      const r = await K.get('leiaRoute0')(a, b, null, null, false, opt); return r.why ? r.why[0] : r.st.by + ' ' + (r.nm * K.get('NM')).toFixed(1); };
    t.eq(await go(37.1, 21.6), 'grid 21.6', 'farleden går 37 km rundt holmene for 22: den korte veien tas');
    t.eq(await go(28, 22.5), 'grid 22.5', 'også når omveien er 28 km for 22,5');
    t.eq(await go(28, 26), 'net 28.0', 'er den andre veien nesten like lang, beholdes farleden');
    shore = 12; t.eq(await go(37.1, 21.6), 'net 37.1', 'går den korte veien for nær land, beholdes farleden'); shore = -1;
    t.eq(await go(37.1, null), 'net 37.1', 'finnes det ingen annen vei, beholdes farleden');
    t.eq([await go(24, 21.6), asked], ['net 24.0', 0], 'går farleden nesten rett, letes det ikke etter en annen vei');
    t.eq([await go(37.1, 21.6, {quick:true}), asked], ['net 37.1', 0], 'båten som søker ly, venter ikke på det ekstra søket');
    // every boat in the game by the same rule, from her own measures: the shorter way is taken, and kept back when it has a leg only her
    // own minimum allows (the check of the legs, leiaMend, counts it) and the fairway has none (unless it is little over half as long, the
    // rule from before: 24 km for 37 is not)
    const S = K.get('S'), V = K.get('VESSELS'), types = Object.keys(V), soft = new Set(), takes = new Set(), drafts = new Set();
    for (const type of types){ S.boat.type = type; K.get('applyVessel')(); drafts.add(K.get('BOAT').draft);
      set('leiaMend', same); if (await go(37.1, 24) === 'grid 24.0') takes.add(type);
      set('leiaMend', async (P, sd, st) => { if (P.length === 3 && P[1].y < 8) st.soft = (st.soft || 0) + 1; return P; }); if (await go(37.1, 24) === 'net 37.1') soft.add(type); }
    t.ok(types.length > 5 && drafts.size > 3, 'båtene er forskjellige', [types.length, drafts.size]);
    t.eq(takes.size, types.length, 'alle båtene slipper omveien'); t.eq(soft.size, types.length, 'og ingen tar den korte veien når den har en usikker etappe farleden ikke har');
    // the searches there were before, made because the fairway's way has a leg only her own minimum allows, keep their 20 %: a way of 60 km
    // and more in a straight line, and a boat that waits for her way to shelter (quick). One such leg on either way
    set('leiaMend', async (P, sd, st) => { if (P.length === 3) st.soft = (st.soft || 0) + 1; return P; });
    const softGo = async (line, net, grid, opt) => { const e = {x:line, y:0}, w = km => ({x:line / 2, y:Math.sqrt((km / 2) ** 2 - (line / 2) ** 2)});
      set('lnetRoute', async () => ({pre:[a, w(net)], net:[w(net), w(net)], post:[w(net), e], soft:1, preLane:false, postLane:false})); set('leiaFind', async () => { asked++; return [w(grid)]; }); asked = 0;
      const r = await K.get('leiaRoute0')(a, e, null, null, false, opt); return [r.why ? r.why[0] : r.st.by + ' ' + (r.nm * K.get('NM')).toFixed(1), asked]; };
    t.eq(await softGo(80, 100, 85), ['net 100.0', 1], 'en lang tur med en usikker etappe: 15 % kortere er ikke nok, som før');
    t.eq(await softGo(80, 100, 80.1), ['net 100.0', 1], 'og heller ikke så vidt under 20 %');
    t.eq(await softGo(70, 100, 78), ['grid 78.0', 1], 'men over 20 % kortere tas, som før');
    t.eq(await softGo(21.5, 27, 23), ['grid 23.0', 1], 'en kort tur med en usikker etappe slipper omveien på 15 %');
    t.eq(await softGo(21.5, 27, 23, {quick:true}), ['net 27.0', 1], 'men ikke båten som søker ly: hun velger som før');
  } finally { for (const n in put) K.set(n, put[n]); }
}
