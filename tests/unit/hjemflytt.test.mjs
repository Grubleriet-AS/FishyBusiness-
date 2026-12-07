// Moving the home (core/07c-naust.js homeMoveKr, homeMoveWhy, homeMoved; Jonas 07.12.2026: «Flytt når som helst mot spillpenger», after a
// player had spent the one move there was without knowing): the first move is free, each later one costs HOME_MOVE.kr of game money,
// booked as a cost ashore; a save from before the count (S.moved true) has made one move; the place she is based at is no move.
export default function (t){
  const K = t.K; K.set('S', K.newState()); const S = K.get('S'), {homeMoveKr, homeMoveWhy, homeMoved, HOME_MOVE} = K;
  S.lang = 'no'; S.cash = 100000; S.home = 'senjahopen'; S.moved = undefined;
  S.cash = -500; t.eq(homeMoveWhy('husoy'), null, 'den gratis flyttingen går også når kassa står under null'); S.cash = 100000;
  t.eq([homeMoveKr(), homeMoveWhy('husoy')], [0, null], 'første flytting er gratis');
  t.eq(homeMoveWhy('senjahopen'), 'same', 'stedet du holder til på, er ingen flytting');
  let c0 = S.cash; const k1 = homeMoved('Husøy');
  t.eq([k1, S.cash - c0, S.moved, homeMoveKr()], [0, 0, 1, HOME_MOVE.kr], 'den første koster ingenting og telles; den neste koster flyttelasset');
  c0 = S.cash; const led0 = (S.ledger || []).length, k2 = homeMoved('Botnhamn');
  const last = (S.ledger || [])[(S.ledger || []).length - 1] || {};
  t.eq([k2, Math.round(S.cash - c0), S.moved], [HOME_MOVE.kr, -HOME_MOVE.kr, 2], 'andre flytting: spillpengene trekkes');
  t.ok((S.ledger || []).length === led0 + 1 && last.kr === -HOME_MOVE.kr && last.p && last.p.land === -HOME_MOVE.kr, 'og føres som en kostnad på land i regnskapet', last);
  // a save from before the count
  S.moved = true; t.eq([K.homeMoves(), homeMoveKr()], [1, HOME_MOVE.kr], 'en lagring med S.moved true har flyttet én gang');
  // not enough money (the overdraft counts, as for every other purchase)
  S.cash = 0; S.moved = 1; const room = K.spendable();
  t.eq(homeMoveWhy('husoy'), room >= HOME_MOVE.kr ? null : 'money', 'uten nok penger sier spillet det i stedet for å flytte', room);
  S.cash = -1e9; t.eq(homeMoveWhy('husoy'), 'money', 'og langt under null går det aldri');
}
