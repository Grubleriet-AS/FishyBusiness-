// The tow goes to the yard with the shortest way by sea (tilbakemelding #1582; core/05-vessels.js towRoutes, towStep, TOW.left), not to
// the one nearest in a straight line, which between two fjords can lie behind a headland. The harbours are the game's own, off Burfjord;
// the route planner is a stand-in that gives each yard a way of the length the case asks for (there is no chart in Node), and also none,
// a refusal, a rejection and a throw. The planner itself has its own tests (autonavtest, the bench).
export default async function (t){
  const K = t.K, NM = K.NM, at = K.natP(70.024, 22.027);
  K.set('freeFirst', () => false);
  const yards = K.PORTS.filter(q => K.portKind(q) === 'verft').map(q => ({id:q.id, name:q.name, p:q.p, d:K.dist(at, q.p)})).sort((a, b) => a.d - b.d);
  // a way of `len` km from a to b by a point off to the side
  const bent = (a, b, len) => { const d = K.dist(a, b), h = Math.sqrt(Math.max(0, len * len - d * d)) / 2, ux = (b.x - a.x) / d, uy = (b.y - a.y) / d;
    return {wps:[{x:(a.x + b.x) / 2 - uy * h, y:(a.y + b.y) / 2 + ux * h}, {x:b.x, y:b.y}]}; };
  // plan[i]: what the planner says of the yard number i by the straight line: km, or a function; the yards not named go in a straight line
  const call = async plan => {
    K.set('S', K.newState()); const S = K.get('S'), b = S.boat, asked = []; S.cash = 1e6; S.lang = 'no'; S.tut = 0; K.ensureFleet();
    b.status = 'engine'; b.port = null; b.pos = {x:at.x, y:at.y};
    K.set('leiaRoute', (a, c, aPort, bPort) => { if (!bPort) return Promise.resolve(bent(a, c, K.dist(a, c) * 1.5));   // (the rescue boat's way out to her)
      const i = yards.findIndex(y => y.id === bPort); asked.push(i); const v = plan[i]; return typeof v === 'function' ? v() : Promise.resolve(bent(a, c, v || yards[i].d)); });
    K.rescue(true); for (let i = 0; i < 200 && !(b.tow.P1 && b.tow.P2); i++) await null;
    return {S, b, tow:b.tow, asked, nm:b.tow.P2 ? K.prepRoute(b.tow.P2).len / NM : null};
  };
  t.ok(yards.length > 8 && yards[1].d > yards[0].d && yards[2].d < 200, 'verftene ved Burfjord finnes', yards.slice(0, 3));
  const D = i => yards[i].d, far = D(7) * 2, no = () => Promise.resolve({why:['Fant ingen rute dit.', 'No way found.']});

  // the nearest in a straight line lies behind the headland
  const short = D(1) + (D(2) - D(1)) / 2, r = await call({0:far, 1:short});
  t.eq(r.tow.port, yards[1].id, 'langt rundt til det nærmeste i luftlinje: slepet går til det med kortest sjøvei');
  t.near(r.nm, short / NM, 0.01, 'slepet følger den korte veien (nm)');
  t.eq(r.asked, [0, 1], 'verft som ligger lenger unna i luftlinje enn den beste sjøveien, regnes ikke ut');
  // shorter further down the list, and the nearest by sea when it is also the nearest in a straight line
  t.eq((await call({0:far, 1:far * 0.9, 2:far * 0.8, 3:D(3) * 1.001})).tow.port, yards[3].id, 'det fjerde i luftlinje har kortest sjøvei: dit');
  const near = await call({0:D(0) * 1.0001}); t.eq([near.tow.port, near.asked], [yards[0].id, [0]], 'er det nærmeste i luftlinje også nærmest langs sjøen, går slepet dit etter ett søk');
  const six = await call(Object.fromEntries(yards.map((y, i) => [i, D(7) * 3 - i]))); t.eq([six.tow.port, six.asked], [yards[5].id, [0, 1, 2, 3, 4, 5]], 'høyst seks verft prøves');

  // the planner finds nothing, or fails, for the nearest: the next with a way, never the straight line over the land
  for (const [what, f] of [['null', () => Promise.resolve(null)], ['ingen rute', no], ['et avvist løfte', () => Promise.reject(new Error('x'))], ['en feil', () => { throw new Error('x'); }]]){
    const q = await call({0:f, 1:D(1) * 1.0001}); t.eq([q.tow.port, q.asked], [yards[1].id, [0, 1]], 'ruteplanleggeren gir ' + what + ' for det nærmeste: det neste med en vei'); }
  const none = await call(Object.fromEntries(yards.map((y, i) => [i, no])));
  t.eq(none.tow.port, yards[0].id, 'ingen vei til noe verft: det nærmeste i luftlinje, som før'); t.near(none.nm, D(0) / NM, 0.01, 'og i rett linje, så slepet aldri står fast (nm)');

  // the words and the paper, minute by minute to the quay
  const x = await call({0:far, 1:short}), S = x.S, b = x.b, name = yards[1].name, left = K.TOW.left || (() => ['', '']);
  const words = () => S.log.map(e => e.no).filter(s => /sleper deg til/i.test(s)), paper = () => K.pressState().own.filter(p => p.kind === 'rescue').map(p => p.d.port);
  t.eq([words(), paper()], [[], []], 'ved anropet, før verftet er kjent: verken loggen eller Kystposten nevner en havn');
  t.eq(left({P2:null, s:0}), ['', ''], 'TOW.left før veien er funnet: ingenting');
  const N = short / NM, q = Math.round(N / 6 * 60), time = (q >= 60 ? Math.floor(q / 60) + ' t ' : '') + q % 60 + ' min', len = N.toFixed(N < 10 ? 1 : 0).replace('.', ',');
  t.eq(left(x.tow), [' Slepet er ' + len + ' nautiske mil langs sjøveien, rundt ' + time + ' i 6 knop.', ' The tow is ' + len + ' nautical miles by sea, about ' + time.replace(' t ', ' h ') + ' at 6 knots.'], 'TOW.left: hele slepet');
  let n = 0, half = null; const go = () => { S.t++; n++; K.towStep(S.t / 60); };
  while (b.tow && n < 20000){ go(); if (b.tow && b.tow.ph === 'tow' && !half && b.tow.s > short / 2) half = {s:b.tow.s, w:left(b.tow)[0]}; }
  t.ok(half && half.w.startsWith(' Igjen: ' + ((short - half.s) / NM).toFixed((short - half.s) / NM < 10 ? 1 : 0).replace('.', ',') + ' nautiske mil'), 'TOW.left halvveis: det som er igjen', half);
  t.ok(words().length === 1 && words()[0].includes('sleper deg til ' + name + '.') && words()[0].includes(len + ' nautiske mil langs sjøveien, rundt ' + time), 'loggen sier én gang hvilket verft og hvor langt slepet er', words());
  t.eq(paper(), [yards[1].id], 'Kystposten har saken én gang, med verftet slepet gikk til');
  t.eq([b.status, b.port, b.tow], ['port', yards[1].id, null], 'hun ligger fortøyd ved det verftet');
}
