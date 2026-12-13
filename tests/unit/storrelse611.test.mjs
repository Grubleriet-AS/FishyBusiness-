// #611: the sizes of cod and saithe against the landing notes (Fiskeridirektoratet's open landing data 2024-2025, area 05 north of
// 62° N, vessels under 15 m, the size grades turned to round weight): in Q1 38 % of the cod's weight from nets was over 9 kg and 22 %
// from hooks; 61 % of the saithe's from nets was over 3.1 kg and 43 % from hooks. Measured here as what lands: the draw (sampleFish)
// through the gear's selection (sampleSel), the undersized put back, with the spawning cod's share of the cod (skreiShare) fixed.
export default function (t){
  const K = t.K; K.set('S', K.newState());
  const shr = {v:0}; K.set('skreiShare', () => shr.v);
  const p = K.P(68.2, 14.5), H = (Date.UTC(2028, 2, 10, 12) - K.EPOCH) / 36e5, N = 30000;
  const share = (sp, key, mesh, thr) => { let a = 0, b = 0; for (let i = 0; i < N; i++){ const w = K.sampleSel(sp, key, mesh, p, H); if (w < K.SPECIES[sp].minKg) continue; a += w; if (w >= thr) b += w; } return 100 * b / a; };
  shr.v = 0.7; const hook = share('torsk', 'line:bank', 0, 9), jig = share('torsk', 'jig', 0, 9);
  t.ok(hook > 17 && hook < 28, `skreitida, bankline: ${hook.toFixed(0)} % av torsken over 9 kg (sedlene: 22 % på krok)`);
  t.ok(jig > 17 && jig < 28, `skreitida, juksa: ${jig.toFixed(0)} % over 9 kg`);
  shr.v = 0.8; const net = share('torsk', 'garn', 200, 9), net180 = share('torsk', 'garn', 180, 9);
  t.ok(net > 28 && net < 45, `skreitida, garn 200 mm: ${net.toFixed(0)} % over 9 kg (sedlene: 38 % i garn)`);
  t.ok(net180 > 18 && net180 < net, `garn 180 mm tar mindre stor fisk enn 200 mm (${net180.toFixed(0)} %)`);
  shr.v = 0; const coast = share('torsk', 'garn', 180, 9);
  t.ok(coast < 8, `kysttorsken alene, garn 180 mm: ${coast.toFixed(1)} % over 9 kg (sedlene, 3. og 4. kvartal: 1-2 %)`);
  const sei = share('sei', 'garn', 156, 3.1), seiHook = share('sei', 'line:bank', 0, 3.1);
  t.ok(sei > 52 && sei < 72, `seien i garn 156 mm: ${sei.toFixed(0)} % over 3,1 kg (sedlene: 61 %)`);
  t.ok(seiHook > 35 && seiHook < 55, `seien på krok: ${seiHook.toFixed(0)} % over 3,1 kg (sedlene: 43 %)`);
  const hyse = share('hyse', 'garn', 156, 1.1);
  t.ok(hyse > 85, `hysa i garn 156 mm er som før: ${hyse.toFixed(0)} % over 1,1 kg`);
}
