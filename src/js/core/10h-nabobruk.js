// ---------- Fishing side by side (steg 349, docs/systemer/redskap.md 5.31b): your own string against the others' gear in the sea ----------
// Points are km in the game's frame; a heading is atan2(dx, -dy) as everywhere else. Nothing here stops a set: the sea is shared.
const NABO = {gap:0.1, par:2};   // km: closer than this to another string warns; within this of a friend's string yours starts parallel
function nbCross(a, b, c, d){
  const o = (p, q, r) => (q.x - p.x) * (r.y - p.y) - (q.y - p.y) * (r.x - p.x), o1 = o(a, b, c), o2 = o(a, b, d), o3 = o(c, d, a), o4 = o(c, d, b);
  return o1 * o2 < 0 && o3 * o4 < 0;
}
const nbGap = (a, b, c, d) => nbCross(a, b, c, d) ? 0 : Math.min(segDist(a, c, d), segDist(b, c, d), segDist(c, a, b), segDist(d, a, b));
// the set of the others' that the string a-b crosses or lies closest to within km, or null: {s, d, cross}
function nbHit(a, b, sets, km){
  let best = null;
  for (const s of sets){ if (!s || !s.a || !s.b) continue; const d = nbGap(a, b, s.a, s.b); if (d < km && (!best || d < best.d)) best = {s, d, cross:d === 0}; }
  return best;
}
// an owner with no name (the admin took it away) is nobody's friend
const nbKey = v => { const n = peerName(v); return n === '–' ? '' : n.toLowerCase(); };
function nbFriend(s, names){ const k = nbKey(s && s.user); return !!k && (names || []).some(n => nbKey(n) === k); }
// the heading along the nearest of the sets within km of p, turned the way that lies closest to h0; null when none is near
function nbHdg(p, h0, sets, km){
  let best = null, bd = km;
  for (const s of sets){ if (!s || !s.a || !s.b || dist(s.a, s.b) < 1e-6) continue; const d = segDist(p, s.a, s.b); if (d < bd){ bd = d; best = s; } }
  if (!best) return null;
  const h = Math.atan2(best.b.x - best.a.x, -(best.b.y - best.a.y));
  return Math.cos(h - (h0 || 0)) >= 0 ? h : h + Math.PI;
}
// the line for the set bar and the plan's chart: whose gear the string a-b crosses or crowds, or null. Only what tangles is said
function nbWarn(a, b, names){
  const hit = nbHit(a, b, PEERGEAR.concat(NPCGEAR), NABO.gap); if (!hit) return null;
  const peer = PEERGEAR.includes(hit.s), fr = peer && nbFriend(hit.s, names), who = fr ? peerName(hit.s.user) : null;
  const no = fr ? 'bruket til ' + who : peer ? 'bruket til en annen spiller' : 'bruket til et fiskefartøy', en = fr ? who + '’s gear' : peer ? 'another player’s gear' : 'a fishing vessel’s gear';
  return hit.cross ? gL('Strengen krysser ' + no + '.', 'The string crosses ' + en + '.')
    : gL('Strengen ligger under ' + Math.round(NABO.gap * 1000) + ' m fra ' + no + '.', 'The string lies less than ' + Math.round(NABO.gap * 1000) + ' m from ' + en + '.');
}
