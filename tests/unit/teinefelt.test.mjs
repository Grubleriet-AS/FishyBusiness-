// discord:105 (31.12.2026): the pots brought clearly less than before #1137 on a ground that is worked. stockNear divided what is missing
// from the four cells as if it were one string's own hole, also where the whole ground is fished down evenly: at 0.6 all over, the
// pots got 0.27 on average and 0.1 in the corner between four cells. OLD is the code before #1137 (2dab35960^), run with the same strings.
export default function (t){
  const K = t.K, S = K.newState(); K.set('S', S); S.haill = null;
  const H0 = 1000, FEM = ['krabbe', 'taskekrabbe', 'sjokreps', 'hummer', 'leppefisk'], lag = sp => K.SPECIES[sp].stk || 'cstk';
  const clean = () => { S.stock = {}; S.bstk = {}; S.sstk = {}; S.cstk = {}; S.lstk = {}; S.wq = null; };
  const fangst = (p, sp) => K.stockAt(p, sp, H0) * K.stockNear(p, sp);
  // 1. a ground fished down evenly gives what is left on it, wherever in the cells the pots stand
  for (const sp of FEM) for (const v of [0.8, 0.6, 0.3]){ clean(); for (let x = 140; x < 160; x++) for (let y = 190; y < 210; y++) S[lag(sp)][K.gridKey(x, y)] = v;
    const L = []; for (let i = 0; i < 10; i++) for (let j = 0; j <= 10; j++) L.push(fangst({x:300 + i / 5, y:400 + j / 5}, sp));
    t.ok(Math.min(...L) > v - 1e-9 && Math.max(...L) < v + 1e-9, `${sp}: et felt fisket jevnt ned til ${v} gir teinene ${Math.min(...L).toFixed(2)}–${Math.max(...L).toFixed(2)} av en urørt plass`); }
  // 2. one string's own hole on an untouched ground is still emptied within its reach, also in the corner between four cells
  for (const p of [{x:301, y:401}, {x:300, y:400}]){ clean(); K.takeStock(p, 650, 'krabbe'); const f = fangst(p, 'krabbe'); t.ok(f < 0.4, `ei lenke som har tatt det en rute holder, har ${f.toFixed(2)} igjen ved (${p.x}, ${p.y})`); }
  // 3. five weeks with strings moved every day within a ground (ten draws each): the catch against the code before #1137
  const OLD = {'3 × 10 teiner, 6 km':[3, 10, 6, 25222], '5 × 6 teiner, 6 km':[5, 6, 6, 25413], '2 × 6 teiner, 4 km':[2, 6, 4, 11014], '1 × 6 teiner, 3 km':[1, 6, 3, 6214]};
  const d0 = K.get('density'), l0 = K.get('luck');
  try { K.set('luck', () => 1); K.set('density', (s, q, H) => s === 'krabbe' ? 0.6 * K.stockAt(q, s, H) : 0);
    for (const [nm, [ns, n, L, old]] of Object.entries(OLD)){ let kg = 0;
      for (let q = 0; q < 10; q++){ let seed = q * 77 + 5; const rnd = () => (seed = (seed * 1103515245 + 12345) % 2147483648) / 2147483648; for (let i = 0; i < 5; i++) rnd();
        const o = {x:300 + rnd() * 2, y:400 + rnd() * 2}; clean();
        for (let d = 0; d < 35; d++){ const sets = Array.from({length:ns}, () => { const a = {x:o.x + rnd() * L, y:o.y + rnd() * L}; return {id:'q', kind:'teine', pot:'big', n, a, b:a, depth:60, tSet:(H0 + d * 24) * 60, acc:{}, dead:0, bait:'makrell', cond:1}; });
          for (let h = 1; h <= 24; h++){ const H = H0 + d * 24 + h; S.t = H * 60; for (const s of sets) K.soakHour(s, H); K.stockHour(H); }
          for (const s of sets) kg += s.acc.krabbe.kg / 10; } }
      t.ok(kg / old > 0.92 && kg / old < 1.1, `${nm}, flyttet hver dag i fem uker: ${Math.round(kg)} kg, ${(kg / old).toFixed(2)} av det de ga før #1137`); }
  } finally { K.set('density', d0); K.set('luck', l0); S.t = 0; }
}
