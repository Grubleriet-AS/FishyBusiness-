// Tilbakemelding #1835 (26.12.2026): the deck of the breisjark stood empty while she fished. Someone inside (the packer ices below there)
// whose next work lies on a part of the deck the door does not open to goes through the house (deckcrew.js hopVia); he stood at the
// door already, so the errand through the house was never counted as begun, and he stayed inside for good. Here the one aboard ices
// below, then the fish is packed and the jigging takes him: he is out on deck at his place within half a minute, on every boat with a deck crew.
export const scripts = ['js/figpose.js', 'js/vessel3d.js', 'js/deckcrew.js'];
export const data = true;
export default function (t){
  const K = t.K; K.set('S', K.newState()); const S = K.get('S'), {VESSELS, CREW3D, applyVessel, GROUNDS} = K, b = S.boat, g0 = GROUNDS[2].p;
  K.set('hsWork', () => 0.3); K.set('hsAt', () => 0.3);
  const seen = [], bad = [];
  for (const vt of Object.keys(VESSELS)){ if (VESSELS[vt].cls === 'hav') continue; S.tut = 0; S.me = S.cur; b.type = vt; applyVessel(); CREW3D.reset(); if (!CREW3D.on()) continue;
    S.crew = []; b.status = 'fishing'; b.port = null; b.pos = {...g0}; b.gop = null; b.deckStop = false; b.rig = 'juksa'; S.settings.gut = true; S.settings.ice = true; b.ice = 300; b.fishUntil = S.t + 6000;
    const run = s => { for (let i = 0; i < s * 10; i++) CREW3D.tick(0.1); }, me = () => CREW3D.agents().find(a => a.me);
    // inside first, through the door, as the packer below is
    S.hold = [{sp:'torsk', kg:200, gut:true, iced:false}]; run(2); const D = CREW3D._st.PT.door, a = me(); if (!D || !a) continue;
    Object.assign(a, {goal:{k:D.k, h:D.h || 0, task:null, inside:'in'}, cell:D.k, mode:'in', path:null, sub:null, kind:'inne'});
    S.hold = []; run(30); const m = me(); seen.push(vt); if (m.st !== 'fiske' || m.mode === 'in') bad.push(vt + ':' + m.st + '/' + m.mode); }
  t.ok(seen.includes('breisjark') && seen.length >= 8 && !bad.length, 'den som var inne, er ute på dekk igjen når fisket tar ham (' + seen.length + ' båter' + (bad.length ? '; blir inne: ' + bad.join(', ') : '') + ')');

  // The others who go through the house, walking to the way in from elsewhere on deck, were never stuck, and come out where they did
  // before #1835: the nearest cell of the other part, gear or not (hopVia's choice, worked out here again without the gear). And the one
  // who stood at the door does not come out with his body in the gear on the snekke with her nets aboard (crewclip saw him in the net tub).
  const {deckComp, newPGear} = K, moved = [], tried = {}, inGear = [];
  for (const vt of Object.keys(VESSELS)) for (const rig of ['juksa', 'line', 'garn']){ if (!(VESSELS[vt].rigs || []).includes(rig) && rig !== 'juksa') continue;
    S.tut = 0; S.me = S.cur; b.type = vt; applyVessel(); CREW3D.reset(); if (!CREW3D.on()) continue; const GM = VESSELS[vt].gearMax || {}, pg = S.pgear = newPGear();
    if (rig === 'line'){ pg.lines.hyse.n = Math.min(24, GM.stamp || 4); pg.lines.hyse.baited = pg.lines.hyse.n >> 1; }
    if (rig === 'garn'){ const n = Math.min(60, GM.garn || 6); pg.nets = []; for (let i = 0; i < n; i += 6) pg.nets.push({id:'n' + i, mesh:180, ty:'bunn', n:Math.min(6, n - i), cond:1}); }
    S.crew = []; S.hold = []; b.rig = rig; b.status = 'fishing'; b.port = null; b.pos = {...g0}; b.gop = null; b.deckStop = false; b.fishUntil = S.t + 6000;
    for (let i = 0; i < 3; i++) CREW3D.tick(0.1); const ST = CREW3D._st, M = ST.M, C = deckComp(M), N = M.nx * M.nz, a = CREW3D.agents().find(q => q.me); if (!a) continue;
    const first = new Map(); for (let k = 0; k < N; k++) if (C[k] >= 0){ if (!first.has(C[k])) first.set(C[k], []); first.get(C[k]).push(k); }
    const door = ST.PT.door && M.ok(ST.PT.door.k) ? ST.PT.door.k : -1;
    const near = (c, P) => { let best = -1, bd = Infinity; for (const k of first.get(c)){ const q = M.at(k), d = Math.hypot(q[0] - P[0], (q[1] - P[1]) * 2, q[2] - P[2]); if (d < bd){ bd = d; best = k; } } return best; };
    const send = (k, to) => { const q = M.at(k); Object.assign(a, {x:q[0], y:q[1], z:q[2], cell:k, mode:'at', path:null, sub:null, put:null, relief:null, out:0, door:0, thru:null, goal:{k:to, h:0, task:'look', idle:true, until:1e12}}); ST.ctxT = ST.clk; CREW3D.tick(0.01); return a.sub; };
    for (const [ca, A] of first) for (const [cb, B] of first){ if (ca === cb) continue; const to = B[B.length >> 1], ex = door >= 0 && C[door] === ca ? door : near(ca, M.at(to)), en = door >= 0 && C[door] === cb ? door : near(cb, M.at(ex));
      const from = A.find(k => k !== ex); if (from != null){ const s = send(from, to); if (s && s.thru != null){ tried[vt] = (tried[vt] || 0) + 1; if (s.k !== ex || s.thru !== en) moved.push(vt + ' ' + rig); } }
      if (vt === 'snekke' && rig === 'garn'){ const s = send(ex, to); if (!s || s.thru == null) continue; const q = M.at(s.thru); Object.assign(a, {x:q[0], y:q[1], z:q[2], cell:s.thru, mode:'at', sub:null}); inGear.push((CREW3D.kitHits() || []).length); } } }
  t.ok(Object.keys(tried).length >= 2 && !moved.length, 'de som går til huset fra et annet sted på dekket, kommer ut der de alltid har gjort (' + JSON.stringify(tried) + (moved.length ? '; flyttet: ' + [...new Set(moved)].join(', ') : '') + ')');
  t.ok(inGear.length > 0 && inGear.every(n => !n), 'den som sto ved døra, kommer ikke ut i garnkaret på snekka (' + inGear.join() + ')');
}
