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
  } finally { for (const n in put) K.set(n, put[n]); }
}
