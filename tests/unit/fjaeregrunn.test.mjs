// The dry foreshore stops the boat (tilbakemelding #2205, 01.01.2027): groundCheck (core/01-world.js) asks the ground the 3D view draws out
// from the coast's line, not only the line; a boat that starts on it may leave. An islet of 2 m at x = 100.05 km, its ramp 1 in 3 from 2 m up
export default function (t){
  const K = t.K; K.set('S', K.newState()); const M0 = {x:100.05, y:100}, m = p => Math.max(0, Math.hypot(p.x - M0.x, p.y - M0.y) * 1000 - 2);
  const keep = {}, man = K.get('MAPD').man; let pit = false;
  for (const [n, f] of [['isLand', p => m(p) === 0], ['depthF', () => 20], ['inHarbour', () => false], ['coastSegHit', () => false], ['rocksIn', () => []], ['mapSimAt', () => true],
    ['coastDistM', (p, cap) => Math.min(cap, m(p))], ['farbDepth', (x, z) => { const d = m({x:x / 1000, y:z / 1000}); return pit || d >= 13.5 ? 20 : -(2 - d / 3) - K.get('tideCD')(K.get('S').t / 60, {x:x / 1000, y:z / 1000}); }]]){ keep[n] = K.get(n); K.set(n, f); }
  K.get('MAPD').man = man || {tile:50};
  try {
    const at = (x, y) => ({x:100 + x / 1000, y:100 + y / 1000}), g = (a, b) => K.groundCheck(a, b);
    const h = g(at(0, 4), at(100, 4)); t.ok(!!h && h.shore === true && m(h) > 0 && m(h) < 6, '4 m fra midten av en holme på 4 m: stoppet av fjæra som står tørr');
    t.ok(!g(at(0, 10), at(100, 10)), '10 m fra midten: fjæra er under vann, fri');
    t.ok(!g(at(50, 5), at(50, 60)), 'en båt som ligger på fjæra, kommer ut');
    t.ok(!!g(at(50, 60), at(50, 5)), 'og ikke inn på den igjen');
    pit = true; t.ok(!g(at(0, 4), at(100, 4)), 'der fjæra er gravd bort foran en kai: fri');
  } finally { K.get('MAPD').man = man; for (const n in keep) K.set(n, keep[n]); }
}
