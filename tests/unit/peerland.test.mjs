// Another player's boat between her reports (core/05-vessels.js ptPred, tilbakemelding #1225, 13.12.2026): steered by hand (no route) she
// is carried on along her heading for up to two minutes, some 1.5 km at 8 kn. In a sound or among the islands that ran her over the land
// and through the other side till the next report pulled her back. Now she stops where the land begins, and lies still there till the
// next report comes; in open water and on her route she goes on as before.
export default function (t){
  const K = t.K, {ptPred, ptTake, PTRK, NM, GAME_RATE, newState} = K;
  K.set('S', newState());
  const keep = K.get('isLand'), spd = 8 * NM * GAME_RATE / 3600;   // km per real second at 8 kn
  try {
    // a sound running north and south: water for 10.0 <= x < 10.3, land east of it (Node has no map)
    K.set('isLand', p => p.x >= 10.3 || p.x < 9.7);
    const q = {id:'L', x:10, y:20, hd:Math.PI / 2, v:8, st:'sailing', at:0};   // east, across the sound, at 8 kn
    t.ok(spd * 60 > 0.3, 'forutsetning: på et minutt går hun lenger enn til land (' + (spd * 60 * 1000).toFixed(0) + ' m)');
    const P = ptPred(q, 0, 60);
    t.ok(P.x < 10.3, 'uten rute går hun ikke over land i sundet (x ' + P.x.toFixed(3) + ', land fra 10,300)');
    t.ok(P.x > 10.25, 'hun stopper der landet begynner, ikke før (x ' + P.x.toFixed(3) + ')');
    t.eq(ptPred(q, 0, 90).x, P.x, 'og blir liggende der til neste rapport');
    // turning into the land: the same
    const Pw = ptPred({id:'Lw', x:10, y:20, v:8, st:'sailing', at:0, hd:Math.PI / 2 - 0.4}, 0.02, 60);
    t.ok(Pw.x < 10.3, 'i en sving inn mot land: stopper ved land (x ' + Pw.x.toFixed(3) + ')');
    // the speed the other views read: 0 once she lies at the land
    PTRK.clear(); K.get('PEERS').length = 0; K.get('PEERS').push({id:'L', boat:'Snekka', vtype:'trebat', x:10, y:20, hd:Math.PI / 2, v:8, st:'sailing', at:Date.now() - 60000});
    const n = K.peerStates()[0];
    t.ok(n.p.x < 10.3, 'peerStates: båten står ikke på land (x ' + n.p.x.toFixed(3) + ')'); t.eq(n.v, 0, 'peerStates: farten er 0 når hun ligger ved land');
    K.get('PEERS').length = 0; PTRK.clear();
    // open water: as before
    K.set('isLand', () => false);
    t.near(ptPred({id:'O', x:10, y:20, hd:Math.PI / 2, v:8, st:'sailing', at:0}, 0, 60).x, 10 + spd * 60, 1e-9, 'åpent vann: som før');
    // reported on land (the far mask closes a narrow sound): not held, as before
    K.set('isLand', () => true);
    t.near(ptPred({id:'F', x:10, y:20, hd:Math.PI / 2, v:8, st:'sailing', at:0}, 0, 60).x, 10 + spd * 60, 1e-9, 'meldt på land i det grove kartet: som før');
    // on her route: the route is sea, as before
    K.set('isLand', p => p.x >= 10.3);
    t.near(ptPred({id:'R', x:10, y:20, hd:Math.PI / 2, v:8, st:'sailing', at:0, rt:'10.2,20;10.2,25'}, 0, 60).y, 20 + spd * 60 - 0.2, 1e-9, 'med rute: følger ruta som før');
  } finally { K.set('isLand', keep); PTRK.clear(); }
}
