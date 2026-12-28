// Tilbakemelding #1911: a line tub hung in the air over the deck beside the stack, the tubs under it gone. The account of the tubs
// (deckcrew.js STAMPER) lifted a tub out of the stack with others standing on it: the full one under a coiled one (the haul sets the
// coiled ones on top of the full ones left aboard, and the next set's first tub is then fetched from under them), the next one of a set
// from under the one the line runs from, and the empty ones by their number and not from the top.
// Every step of sets and hauls after each other, on boats with 2, 4, 6 and 8 tubs to a layer: a tub in the stack stands on the deck or
// on another tub, no two tubs have the same place, and the sets and hauls still end with the tubs where they belong.
export const scripts = ['js/figpose.js', 'js/vessel3d.js', 'js/deckcrew.js'];
export const data = true;

export default function (t){
  const {STAMPER: S} = t.K;
  const air = L => { const at = new Set(L.T.filter(q => q.at === 'slot').map(q => q.i)); return [...at].filter(i => i >= L.per && !at.has(i - L.per)); };
  const same = L => { const P = L.T.filter(q => q.at === 'slot').map(q => q.i); return P.length - new Set(P).size; };
  const deck = per => { const L = S.fresh(); L.per = per; L.pri = i => Math.floor(i / per) * 10 + (i % 2); return L; };
  // one carry from beginning to end; look: called each time a tub has left a place or come to one
  const carry = (L, o, now, look) => { const j = S.want(L, o); if (!j) return false; S.begin(L, j, 'c', now); S.take(L); look(j); S.put(L, now + 5); look(j); return true; };
  // full and coil the tubs at rest, then `rounds` of a set of n and its haul; slow: the carries there is time for each tenth of a tub
  function play(per, full, coil, n, W, slow, baits){
    const L = deck(per), tg = {full, coil, empty:0, op:null}, bad = {air:0, same:0}; let first = null, now = 0, carries = 0;
    const look = j => { const a = air(L); if (a.length){ bad.air++; if (!first) first = {plass:a, bar:j}; } if (same(L)) bad.same++; };
    const rest = stage => { L.stage = stage; L.Wk = stage ? 'set' : L.Wk; for (let k = 0; k < 60; k++){ S.sync(L, tg, W, now += 6); if (!carry(L, null, now, look)) return k; carries++; } return 60; };
    S.sync(L, tg, W, now); let stuck = 0;
    for (let r = 0; r < 3; r++){
      if (rest(true) === 60) stuck++;
      for (const kind of ['set', 'haul']){ const o = {key:kind + r, kind, n, done:0, prog:0}; tg[kind === 'set' ? 'full' : 'empty'] -= n; tg.op = o; L.stage = false; L.Wk = kind;
        for (; o.done < n; o.done++) for (let p = 0; p < 10; p++){ o.prog = p / 10; S.sync(L, tg, W, now += 6); look(null); for (let c = 0; c < slow; c++) if (carry(L, o, now, look)) carries++; }
        tg.op = null; tg[kind === 'set' ? 'empty' : 'coil'] += n; if (rest(false) === 60) stuck++; }
      // (baited again on deck: the coiled ones full where they stand)
      const b = Math.min(baits, tg.coil); tg.coil -= b; tg.full += b; S.sync(L, tg, W, now += 6); look(null);
      if (tg.full < n) break; }
    const w = S.where(L), ok = !bad.air && !bad.same && !stuck && !L.n.snap && carries > 0 && w.slot === full + coil && !w.hand && !w.nest && !w.work;
    t.ok(ok, per + ' i laget, ' + full + ' egnet og ' + coil + ' kveilet, setter ' + n + ', ' + W + ' plasser, ' + slow + ' båret per tidel: hver stamp står på dekket eller på en annen ('
      + JSON.stringify({bad, stuck, snap:L.n.snap, carries, w, first}) + ')'); }
  for (const per of [2, 4, 6, 8]) for (const W of [0, 1, 2]) for (const slow of [1, 3]){ play(per, 14, 0, 5, W, slow, 5); play(per, 10, 3, 4, W, slow, 2); }
  // the full one at the bottom, a coiled one on it, and the deck made ready for a set: the coiled one is moved to another place first
  { const L = deck(2); S.sync(L, {full:1, coil:1, empty:0, op:null}, 1); L.stage = true; L.T.find(q => q.k === 'full').i = 0; L.T.find(q => q.k === 'coil').i = 2;
    const j = S.want(L, null), q = j && S.by(L, j.id); t.ok(!!j && q.k === 'coil' && j.to.at === 'slot' && j.to.i === 1, 'en kveilet stamp oppå den egnede flyttes først, til en plass på dekket (' + JSON.stringify(j) + ')'); }
  // the line runs from the top one (set from the stack): the one under it stands until the top one is empty and carried off
  { const L = deck(2), o = {key:'s', kind:'set', n:3, done:0, prog:0.1}; S.sync(L, {full:3, coil:0, empty:0, op:null}, 1); S.sync(L, {full:0, coil:0, empty:0, op:o}, 1); L.pace = {key:'s', x:0.1, t:0, r:0.001};
    const top = S.by(L, L.op.ids[0]), under = S.by(L, L.op.ids[1]); top.i = 2; under.i = 0; const j = S.want(L, o); t.ok(!j || j.id !== under.id && j.id !== top.id, 'stampen under den lina går fra, blir stående (' + JSON.stringify(j) + ')'); }
  // the same as before where no tub would hang in the air: two accounts given the same all the way, one asked by the rule from before
  // (S.next: the carry with the stack not looked at) and one by want. They are the same in every step until the rule from before lifts a
  // tub with another on it; a play where it never does, is the same to its end. By how many tubs the boats have to a layer.
  { let seed = 1911; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647, int = n => Math.floor(rnd() * n);
    for (const per of [2, 4, 6, 8]){ let steps = 0, carries = 0, whole = 0, cut = 0, diff = null;
      for (let g = 0; g < 150; g++){ const low = g % 2 === 0, open = Array.from({length:per}, () => int(5)), shut = int(4) ? -1 : int(per), A = deck(per), B = deck(per);   // (low: few tubs, most often one layer)
        for (const L of [A, B]){ L.pri = i => Math.floor(i / per) * 10 + open[i % per]; L.slotOk = i => i % per !== shut; }
        const N = low ? per : per * 3, full = 1 + int(N), coil = int(N - full + 1), tg = {full, coil, empty:0, op:null}; let now = 0, hung = false, r = 0;
        for (let k = 0; k < 400 && !hung && !diff; k++){ now += 1 + int(6);
          if (!tg.op && int(8) === 0){ const set = tg.full > 0 && (tg.empty === 0 || int(2)), pool = set ? tg.full : tg.empty; if (pool){ const n = 1 + int(pool); tg[set ? 'full' : 'empty'] -= n; tg.op = {key:'g' + r++, kind:set ? 'set' : 'haul', n, done:0, prog:0}; } }
          else if (tg.op){ const o = tg.op; o.prog += rnd() * 0.3; if (o.prog >= 1){ o.prog = 0; o.done++; } if (o.done >= o.n){ tg[o.kind === 'set' ? 'empty' : 'coil'] += o.n; tg.op = null; } }
          else if (tg.coil && int(12) === 0){ tg.coil--; tg.full++; }
          const W = tg.op && tg.op.kind === 'haul' ? 1 + g % 2 : g % 3, wk = tg.op ? tg.op.kind : A.Wk || 'set', stage = !tg.op && tg.full > 0 && g % 5 > 0;
          for (const L of [A, B]){ L.Wk = wk; L.stage = stage; S.sync(L, tg, W, now); }
          if (A.job){ const w = int(12); for (const L of [A, B]){ if (w === 0) S.drop(L); else if (!L.job.took) S.take(L); else S.put(L, now); } }
          else { const a = S.next(A, tg.op), b = S.want(B, tg.op);
            if (a && a.from.at === 'slot' && A.T.some(q => q.at === 'slot' && q.i === a.from.i + per)) hung = true;
            else { if (JSON.stringify(a) !== JSON.stringify(b)) diff = {g, k, a, b}; else if (a && int(4)){ carries++; S.begin(A, a, 'c', now); S.begin(B, b, 'c', now); } } }
          steps++; if (!hung && !diff && JSON.stringify([A.T, A.op, A.job, A.n]) !== JSON.stringify([B.T, B.op, B.job, B.n])) diff = {g, k}; }
        if (hung) cut++; else whole++; }
      t.ok(!diff && carries > 500 && whole >= 75 && cut > 0, per + ' i laget: samme rekkefølge og samme bæringer som før til en stamp ville blitt hengende (' + JSON.stringify({steg:steps, 'båret':carries, 'like til slutten':whole, 'den gamle ville løftet ut under en annen':cut, ulik:diff}) + ')'); } }
  // the order itself is the one from before the rule: the set and the tub made ready at the stern take the full tub first in the deck's
  // order (L.pri), also where a coiled one stands on it (the coiled one is then moved first, want)
  { const mk = () => { const L = deck(2); S.sync(L, {full:2, coil:1, empty:0, op:null}, 1); const F = L.T.filter(q => q.k === 'full'); F[0].i = 0; F[1].i = 1; L.T.find(q => q.k === 'coil').i = 3; return L; };
    const L = mk(), M = mk(); S.sync(L, {full:0, coil:1, empty:0, op:{key:'o', kind:'set', n:2, done:0, prog:0}}, 1); M.stage = true; const r = L.op.ids.map(id => S.by(L, id).i), j = S.next(M, null);
    t.ok(JSON.stringify(r) === '[1,0]' && j.from.i === 1, 'rekkefølgen de egnede tas i, er dekkets som før, også med en kveilet stamp oppå (' + JSON.stringify([r, j]) + ')'); }
}
