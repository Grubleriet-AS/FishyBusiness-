// Ships of different crossings at one quay (tilbakemelding #677, 08.12.2026, core/05b-ferje.js ferjeNear): the express boats, the
// passenger ferries, the car ferries and the coastal route's ships lay one behind the other only within their own crossing, so where
// several crossings call at the same quay (Fiskepirkaien, Strandkaien, Prostneset, Florø …) two of them lay in each other. Through a
// week, at the hubs: no two lying still whose hulls overlap, and a ship asked for alone (npcStates(H, id): the AIS card, following
// her) lies where she lies in the whole list.
export default function (t){
  const K = t.K, S = K.newState(); K.set('S', S);
  const EPOCH = K.get('EPOCH'), H0 = (Date.UTC(2027, 10, 15) - EPOCH) / 3600000, F = K.ferjeInit(), dist = K.dist;
  // a hull as a rectangle (km), and whether two overlap (separating axes)
  const hull = n => { const s = Math.sin(n.hd), c = Math.cos(n.hd), L = n.L / 2000, B = n.B / 2000; return [[1, 1], [1, -1], [-1, -1], [-1, 1]].map(([a, b]) => ({x:n.p.x + s * a * L + c * b * B, y:n.p.y - c * a * L + s * b * B})); };
  const hit = (A, B) => { for (const P of [A, B]) for (let i = 0; i < 4; i++){ const p = P[i], q = P[(i + 1) % 4], nx = q.y - p.y, ny = p.x - q.x; let a0 = 1e9, a1 = -1e9, b0 = 1e9, b1 = -1e9;
    for (const v of A){ const d = v.x * nx + v.y * ny; a0 = Math.min(a0, d); a1 = Math.max(a1, d); } for (const v of B){ const d = v.x * nx + v.y * ny; b0 = Math.min(b0, d); b1 = Math.max(b1, d); } if (a1 < b0 || b1 < a0) return false; } return true; };
  const hubs = ['Fiskepirkaien', 'Strandkaien', 'Tromsø Prostneset', 'Florø', 'Hardbakke', 'Måløy', 'Bodø', 'Ålesund', 'Hammerfest havn'];
  for (const name of hubs){
    const q = F.q.find(e => e.name === name); if (!q){ t.ok(false, `kaia ${name} finnes i ferje.json`); continue; }
    S.boat.pos = {x:q.p.x + 0.3, y:q.p.y};
    let bad = 0, lying = 0, ex = '', alone = 0, aloneN = 0;
    for (let mi = 0; mi < 7 * 1440; mi += 20){
      const H = H0 + mi / 60, A = K.ferjeNear(H).filter(n => n.v === 0 && dist(n.p, q.p) < 0.6); lying += A.length;
      for (let i = 0; i < A.length; i++) for (let j = i + 1; j < A.length; j++) if (hit(hull(A[i]), hull(A[j]))){ bad++; if (!ex) ex = `${A[i].name} og ${A[j].name} ${Math.floor(mi / 60) % 24}:${String(mi % 60).padStart(2, '0')}`; }
      if (mi % 240 === 0) for (const n of A){ aloneN++; const o = K.ferjeNear(H, n.id)[0]; if (!o || dist(o.p, n.p) > 1e-6) alone++; }
    }
    t.ok(lying > 0 && bad === 0, `${name}: ingen to skip ved kaia ligger i hverandre gjennom en uke (${lying} ganger et skip ved kaia, ${bad} par i hverandre${ex ? ', f.eks. ' + ex : ''})`);
    t.ok(alone === 0, `${name}: et skip spurt om alene ligger der det ligger i hele lista (${aloneN} prøvd, ${alone} et annet sted)`);
  }
}
