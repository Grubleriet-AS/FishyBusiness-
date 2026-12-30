// Steg 309 (28.12.2026): a narrow step on deck. The snurrevad11's step up to her starboard side deck goes between a post and the corner of
// the gutting table, 23.6 cm apart, and someone side on is 24 cm deep: pushed off the one he was in the other, and he walked with his chest
// or his back through one of them (deckcrew.js unclip, now turned). Here one of the crew walks every step on her deck both ways, from and to
// the cells round its ends, and his shoulders, chest and back are clear of everything the whole way (CREW3D.bodyHits).
// And the feet: footOk says no to a foot in a line tub. The check stood behind a comment on its own line from 16.11.2026 and never ran.
export const scripts = ['js/figpose.js', 'js/vessel3d.js', 'js/deckcrew.js'];
export const data = true;
export default function (t){
  const K = t.K; K.set('S', K.newState()); const S = K.get('S'), {VESSELS, CREW3D, applyVessel, GROUNDS, deckComp, newPGear} = K, b = S.boat, g0 = GROUNDS[2].p;
  K.set('hsWork', () => 0.3); K.set('hsAt', () => 0.3);
  const board = vt => { S.tut = 0; S.me = S.cur; b.type = vt; applyVessel(); CREW3D.reset(); if (!CREW3D.on()) return false;
    S.crew = []; S.hold = []; b.status = 'fishing'; b.port = null; b.pos = {...g0}; b.gop = null; b.deckStop = false; b.rig = 'juksa'; b.fishUntil = S.t + 6000; CREW3D.tick(0.05); return true; };
  { const vt = 'snurrevad11', seen = [], bad = []; t.ok(board(vt), 'snurrevad 10,99 m har mannskap på dekk');
    const ST = CREW3D._st, M = ST.M, C = deckComp(M), N = M.nx * M.nz, a = CREW3D.agents().find(q => q.me);
    const round = k => { const p = M.at(k), L = []; for (let q = 0; q < N; q++){ if (C[q] < 0 || !M.ok(q)) continue; const c = M.at(q), d = Math.hypot(c[0] - p[0], c[2] - p[2]); if (d <= 0.85 && Math.abs(c[1] - p[1]) < 0.1) L.push(q); } return L.filter((q, i) => i % 4 === 1); };   // (every fourth of them: the two sides take some seconds)
    for (const [u, v] of M.links) for (const [from, to] of [[u, v], [v, u]]){ let hits = 0, walked = 0;
      for (const s of round(from)) for (const g of round(to)){ const q = M.at(s); Object.assign(a, {x:q[0], y:q[1], z:q[2], h:0, cell:s, mode:'at', path:null, sub:null, put:null, relief:null, out:0, door:0, sqA:0, sqW:0, v:0, goal:{k:g, h:0, task:'look', idle:true, until:1e12}});
        for (let i = 0; i < 120; i++){ ST.ctxT = ST.clk; CREW3D.tick(0.05); if (a.mode !== 'walk'){ if (i > 2) break; continue; } walked++; if ((CREW3D.bodyHits() || []).some(h => h.id === a.id)) hits++; } }
      const n = p => p.map(w => w.toFixed(1)).join('/'); seen.push(walked); if (hits) bad.push(n(M.at(from)) + ' til ' + n(M.at(to)) + ': ' + hits + ' av ' + walked); }
    t.ok(seen.length >= 2 && seen.every(n => n > 0) && !bad.length, 'hvert trinn på dekket gås begge veier uten at kroppen går gjennom noe (' + seen.length + ' veier, ' + seen.reduce((q, w) => q + w, 0) + ' målinger' + (bad.length ? '; treffer: ' + bad.join(', ') : '') + ')'); }
  // (every boat that carries line tubs: a foot in the middle of one, on the deck it stands on, is a foot in a tub)
  { const seen = [], bad = []; for (const vt of Object.keys(VESSELS)){ const GM = VESSELS[vt].gearMax || {}; if (!(VESSELS[vt].rigs || []).includes('line') || !GM.stamp || !board(vt)) continue;
      const pg = S.pgear = newPGear(); pg.lines.hyse.n = Math.min(24, GM.stamp); pg.lines.hyse.baited = pg.lines.hyse.n; b.rig = 'line'; for (let i = 0; i < 12; i++) CREW3D.tick(0.1);   // (over a second: the kit's boxes are made again once a second, so with 0.3 s none of the tubs was among them and the check only ever met the crew's stools, steg 304)
      const ST = CREW3D._st, a = CREW3D.agents().find(q => q.me); if (!a) continue; let n = 0, inn = 0; const LT = (CREW3D.lineTubs() || {}).T || [];
      for (const [x, z, hx, hz, , pd, gear] of ST.KB || []){ if (!gear || !LT.some(q => Math.hypot(q.p[0] - x, q.p[2] - z) < 0.05)) continue; const k = ST.M0.cellOf(x, z); if (!ST.M0.ok(k)) continue; Object.assign(a, {x, z, y:ST.M0.at(k)[1], goal:null, relief:null, put:null}); n++; if (CREW3D.footOk(a, x, z)) inn++; }
      if (n) seen.push(vt); if (inn) bad.push(vt + ': ' + inn + ' av ' + n); }
    t.ok(seen.length >= 8 && !bad.length, 'ingen fot settes i en linestamp (' + seen.join(', ') + (bad.length ? '; satt i: ' + bad.join(', ') : '') + ')'); }
}
