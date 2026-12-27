// tilbakemelding #1911: a line tub hung in the air by the stack while the ones under it were gone. The account of the tubs (deckcrew.js
// STAMPER) is played through weeks of setting, hauling and baiting, with a carrier who walks with the tubs, on the decks the boats
// have (work spots at the stern and by the hauler, tubs in a layer; the sjarkny: 0, 1 and 4), and at every step each tub in an upper
// layer of the stack has a tub under it. Seen red 27.12.2026 before the fix on the sjarkny, the snekke, the plastsjark and the breisjark,
// and in the two cases at the end.
export const scripts = ['js/figpose.js', 'js/vessel3d.js', 'js/deckcrew.js'];
export const data = true;

export default function (t){
  const {STAMPER: S} = t.K, DT = 0.5;
  const hangs = L => { const s = new Set(L.T.filter(q => q.at === 'slot').map(q => q.i)); return [...s].some(i => i >= L.per && !s.has(i - L.per)); };
  function weeks(name, setW, haulW, per){
    let hung = 0, twice = 0, snap = 0, left = 0, carried = 0, stuck = 0, first = '';
    for (let seed = 1; seed <= 40; seed++){
      let r = seed * 7919; const rnd = () => (r = (r * 1103515245 + 12345) % 2147483648) / 2147483648;
      const L = S.fresh(), tg = {full:5, coil:0, empty:0, op:null}, out = []; L.per = per; L.pri = i => Math.floor(i / per) * 10 + (i % per) % 4; L.Wk = 'set';
      let now = 0, c = null, k = 0, was = false;
      const run = (what, s) => { for (const end = now + s; now < end;){ now += DT; const o = tg.op;
        if (o){ o.prog += 0.012; if (o.prog >= 1){ o.prog = 0; if (++o.done >= o.n){ tg.op = null; if (o.kind === 'set'){ tg.empty += o.n; out.push(o.n); } else tg.coil += o.n; } } }
        L.stage = !tg.op && tg.full > 0 && !L.T.some(q => q.at === 'work' && (q.wk || L.Wk) === 'haul'); L.Wk = tg.op ? tg.op.kind : L.stage ? 'set' : L.Wk;
        S.sync(L, tg, L.Wk === 'haul' ? haulW : setW, now); if (!L.job) c = null;
        if (c == null){ const j = S.want(L, tg.op); if (j){ S.begin(L, j, 'c', now); c = now; } } else { if (now - c > 3) S.take(L); if (now - c > 7){ S.put(L, now); c = null; } }
        const h = hangs(L); if (h && !was){ hung++; first = first || what + ' (' + seed + ')'; } was = h;
        const at = L.T.filter(q => q.at === 'slot').map(q => q.i); if (new Set(at).size !== at.length) twice++; } };
      run('i ro', 10);
      for (let m = 0; m < 12; m++){ const p = rnd(), op = (kind, n) => { tg.op = {key:'k' + k++, kind, n, done:0, prog:0}; };
        if (tg.full && p < 0.4){ const n = 1 + Math.floor(rnd() * tg.full); tg.full -= n; op('set', n); run('setting', n * 42 + rnd() * 60); }
        else if (out.length && p < 0.8){ const n = out.shift(); tg.empty -= n; op('haul', n); run('haling', n * 42 + rnd() * 60); }
        else if (tg.coil){ const n = 1 + Math.floor(rnd() * tg.coil); tg.coil -= n; tg.full += n; run('egning', 30); }
        for (let g = 0; tg.op && g < 50; g++) run('resten', 10); if (tg.op) stuck++; }
      run('til slutt', 200); snap += L.n.snap; carried += L.n.carried; if (S.want(L, null)) left++; }
    t.ok(!hung && !twice && !left && !stuck && carried > 0, name + ': ingen stamp svever over en tom plass i stabelen (' + JSON.stringify({hung, first, twice, snap, left, stuck, carried}) + ')'); }
  weeks('sjarkny, setting fra stabelen', 0, 1, 4);
  weeks('snekke og plastsjark, ingen plasser', 0, 0, 4);
  weeks('sjark', 0, 2, 6);
  weeks('hurtigsjark', 2, 1, 8);
  weeks('breisjark', 2, 0, 4);
  weeks('kyst21', 2, 2, 8);
  // a full tub under a coiled one, with no other full: the coiled one is set down beside first, then the full one is taken
  { const L = S.fresh(); L.per = 2; L.pri = i => Math.floor(i / 2) * 10; S.sync(L, {full:1, coil:2, empty:0, op:null}, 1);
    const place = {full:[0], coil:[2, 1]}; for (const q of L.T) q.i = place[q.k].shift(); L.stage = true;
    const a = S.want(L, null), under = L.T.find(q => q.k === 'full').id; S.begin(L, a, 'c', 0); S.take(L); S.put(L, 5); const b = S.want(L, null);
    t.ok(a.from.i === 2 && a.to.at === 'slot' && a.to.i === 3 && b.id === under && b.to.at === 'work', 'stampen oppå flyttes først, så tas den under (' + JSON.stringify([a, b]) + ')'); }
  // another boat, with fewer tubs in a layer: laid out anew on her deck, not left where the old boat's layers were
  { const L = S.fresh(); L.per = 8; S.sync(L, {full:3, coil:0, empty:0, op:null}, 0); [0, 1, 6].forEach((i, n) => { L.T[n].i = i; }); L.per = 4; S.sync(L, {full:3, coil:0, empty:0, op:null}, 0);
    t.ok(!hangs(L), 'en annen båt med færre i laget: stabelen står på dekket hennes'); }
}
