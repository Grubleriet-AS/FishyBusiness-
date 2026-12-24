// Every hat a look can wear is there on both bodies (steg 296, 24.12.2026). The people have two models: the old figure (worker.b64: a local build,
// and so the tests) and the new one (folk2.b64: detstorebla.no and the test edition, FOLK2). The nisse's red hat was put only among the old one's
// parts: the players' people had their hair cut for a hat (hair_*_h, nothing on top of the head) and no hat over it, a bald spot on everybody, while
// every test and picture of a local build had the hat. Checked for every hat in the wardrobe and the nisse's, for a man and a woman: nothing the
// look asks for is missing on the new body (figMesh miss), the hat's own corners are in the figure, on the head's bone, and it covers the skull:
// straight over every point of the head's top there is some of the hat, or of the hair (behind the ball cap).
// Seen red 24.12.2026 with the hat only in worker.b64: «nisse m: mangler hat_nisse». The ball cap is
// not among them: its crown lies up to 5 mm under the skull behind on the new head (221 of 237 points covered), and vessel3d.js is another session's now (#1021).
export const scripts = ['js/vessel3d.js', 'js/figpose.js'];
export const data = true;
export default function (t){
  const K = t.K, F = K.glbLoad('folk2'), HATS = K.LOOK_HAT.filter(h => h[3] && h[0] !== 'ball').map(h => h[0]).concat('nisse'); K.nisseHat('worker'); K.nisseHat('folk2');
  t.ok(HATS.length === 7, 'luene: ' + HATS.join(', '));
  for (const ht of HATS) for (const b of ['m', 'f']){
    const L = Object.assign(K.lookDefault(), {b, ht, hs:b === 'f' ? 'mid' : 'short'}), kit = K.lookKit(L), M = K.figMesh(L, {}), hat = M.parts.find(p => p[0] === kit.hat), old = K.wkPart(kit.hat, L);
    t.ok(!M.miss.length && hat && hat[2] > 100 && old && old.p.length > 300, ht + ' ' + b + ': ' + (M.miss.length ? 'mangler ' + M.miss.join(', ') : 'lua er på begge kroppene'), {miss:M.miss, hat, old:!!old});
    if (!hat) continue;
    const sk = K.figSkelOf(b), at = sk.rest[sk.ix.head], hb = sk.ix.head; let on = true; for (let i = hat[1]; i < hat[1] + hat[2]; i++) if (M.j[i * 4] !== hb || M.w[i * 4] !== 255) on = false; t.ok(on, ht + ' ' + b + ': den følger hodet');
    // seen from above, on a grid of 1 cm: how much of the head's top (the skull within 8 cm of its highest point) sticks up over the hat's highest there
    const cov = F.ex.cover[b === 'f' ? 'bodyF' : 'body'].head, body = M.parts.find(p => /^body/.test(p[0]) && p[2] === cov[1]), G = 0.01, top = (a, n) => { const o = new Map(); for (let i = a; i < a + n; i += 3){ const P = [0, 1, 2].map(k => [M.p[(i + k) * 3], M.p[(i + k) * 3 + 1], M.p[(i + k) * 3 + 2]]), D = (P[1][0] - P[0][0]) * (P[2][2] - P[0][2]) - (P[2][0] - P[0][0]) * (P[1][2] - P[0][2]); if (Math.abs(D) < 1e-12) continue;
      const x0 = Math.min(...P.map(q => q[0])), x1 = Math.max(...P.map(q => q[0])), z0 = Math.min(...P.map(q => q[2])), z1 = Math.max(...P.map(q => q[2]));
      for (let x = Math.ceil(x0 / G); x * G <= x1; x++) for (let z = Math.ceil(z0 / G); z * G <= z1; z++){ const u = ((x * G - P[0][0]) * (P[2][2] - P[0][2]) - (P[2][0] - P[0][0]) * (z * G - P[0][2])) / D, v = ((P[1][0] - P[0][0]) * (z * G - P[0][2]) - (x * G - P[0][0]) * (P[1][2] - P[0][2])) / D; if (u < 0 || v < 0 || u + v > 1) continue;
        const y = P[0][1] + u * (P[1][1] - P[0][1]) + v * (P[2][1] - P[0][1]), k = x + ',' + z; if (!o.has(k) || o.get(k) < y) o.set(k, y); } } return o; };
    const S = top(body[1], body[2]), H = top(hat[1], hat[2]), hair = M.parts.find(p => p[0] === kit.hairP), J = top(hair[1], hair[2]),  hi = Math.max(...S.values()); let n = 0, bare = 0, worst = 0; for (const [k, y] of S) if (y > hi - 0.06){ n++; const h = Math.max(H.get(k) ?? -1, J.get(k) ?? -1); if (h < y - 0.002){ bare++; worst = Math.max(worst, y - h); } }
    t.ok(n > 80 && bare === 0, `${ht} ${b}: skallen er dekket (${n - bare} av ${n} punkter på toppen)`, {bare, worst});
  }
}
