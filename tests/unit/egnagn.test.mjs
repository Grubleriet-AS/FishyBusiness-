// The baiting shed remembers the bait you chose (found 29.11.2026 while the gear was read for the Fiskeguide: the line that keeps it,
// «A bait named is remembered for next time», had ended up behind the comment on the line before, so it never ran).
export default function (t){
  // (the shed's log line words the fee with the page's kr and hm, which the core does not have by itself)
  const had = ['kr', 'hm', 'fmt'].map(k => [k, globalThis[k]]); globalThis.kr = n => Math.round(n) + ' kr'; globalThis.hm = h => String(h); globalThis.fmt = n => String(n);
  const K = t.K; K.set('S', K.newState()); const S = K.get('S'), b = S.boat, p = K.PORTS.find(q => K.egnPort(q));
  t.ok(!!p, 'det finnes en havn med egnebu'); if (!p) return;
  S.tut = 0; S.cash = 1e6; b.status = 'port'; b.port = p.id; b.pos = {...p.p}; S.pgear = K.newPGear(); S.pgear.lines.hyse = {n:3, baited:0}; S.pgear.baitPref = 'makrell';
  const why = K.egnOrder('hyse', 2, 'sild');
  t.ok(!why, 'egnebua tar to stamper med sild', why);
  t.eq(S.pgear.baitPref, 'sild', 'og husker at du valgte sild til neste gang');
  for (const [k, v] of had){ if (v === undefined) delete globalThis[k]; else globalThis[k] = v; }
}
