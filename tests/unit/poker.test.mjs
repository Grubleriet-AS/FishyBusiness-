// The pub's poker (Puben 2 P3, steg 194, docs/planer/puben-2.md): Texas hold'em against the bygd's card players, its engine as pure
// functions in core/09q-poker.js. The hands are ranked right (all ten classes, the kickers, the wheel), equal hands split the pot, three
// all-ins make a main pot and a side pot with the uncalled rest back, the betting goes round as hold'em's does, and no krone is made or
// lost on the way: what the seats hold at the end is what they held at the start.
export default function (t){
  const P = t.K.POKER;
  t.ok(P && typeof P.eval7 === 'function', 'motoren finnes (POKER.eval7)');
  if (!P || typeof P.eval7 !== 'function') return;
  const C = s => s.split(' ').map(P.card), cls = s => P.cls(P.eval7(C(s))), sc = s => P.eval7(C(s));

  // ---- the ten classes ----
  const TEN = [
    ['As Ks Qs Js Ts 2d 3c', 9, 'kongeflush'],
    ['9h 8h 7h 6h 5h Ac Kd', 8, 'straight flush'],
    ['7c 7d 7h 7s Kd 2c 3h', 7, 'fire like'],
    ['Qc Qd Qh 4s 4d 2c 9h', 6, 'hus'],
    ['Ad Jd 8d 5d 2d Kc Qh', 5, 'flush'],
    ['5c 6d 7h 8s 9d Kc 2h', 4, 'straight'],
    ['8c 8d 8h Ks 3d 2c 6h', 3, 'tre like'],
    ['Jc Jd 4h 4s Ad 2c 6h', 2, 'to par'],
    ['Tc Td 4h 7s Ad 2c 6h', 1, 'ett par'],
    ['Ac Qd 9h 7s 4d 3c 2h', 0, 'høyt kort']];
  for (const [h, k, nm] of TEN) t.eq(cls(h), k, 'klassen: ' + nm + ' (' + h + ')');
  for (let i = 0; i + 1 < TEN.length; i++) t.ok(sc(TEN[i][0]) > sc(TEN[i + 1][0]), TEN[i][2] + ' slår ' + TEN[i + 1][2]);
  t.eq(P.CLS.length, 10, 'ti navn på klassene');

  // ---- within a class ----
  t.eq(cls('Ac 2d 3h 4s 5d Kc Kh'), 4, 'hjulet (A-2-3-4-5) er en straight');
  t.ok(sc('Ac 2d 3h 4s 5d 9c Jh') < sc('2c 3d 4h 5s 6d 9c Jh'), 'hjulet taper for straighten til seks');
  t.ok(sc('Ac Ad Kh 7s 4d 3c 2h') > sc('Ac Ad Qh 7s 4d 3c 2h'), 'ess-par med konge slår ess-par med dame');
  t.ok(sc('Kc Kd 9h 9s 4d 3c 2h') > sc('Kc Kd 8h 8s Ad 3c 2h'), 'to par: det andre paret teller før kickeren');
  t.ok(sc('Qc Qd Qh 4s 4d 2c 9h') < sc('Qc Qd Qh 5s 5d 2c 9h'), 'hus: parets høyde teller');
  t.ok(sc('7c 7d 7h Ks Kd Kh 2c') === sc('Kc Kd Kh 7s 7d 3h 2c'), 'to treere er et hus av den høyeste');
  t.eq(cls('7c 7d 7h 7s Kd Kh Kc'), 7, 'fire like med tre like ved siden av er fire like');
  t.ok(sc('Ad Jd 8d 5d 3d 2d Kh') === sc('Ad Jd 8d 5d 3d 2c Kh'), 'flush: de fem høyeste i fargen teller');
  t.eq(cls('9h 8h 7h 6h 5h 4h Ac'), 8, 'seks i rekke i samme farge: straight flush');
  t.ok(sc('Th 9h 8h 7h 6h 5h 2c') > sc('9h 8h 7h 6h 5h Kh 2c'), 'straight flush: den høyeste rekka');

  // ---- the deck and the shuffle ----
  const rng = seed => { let a = seed >>> 0; return () => { a = a + 0x6D2B79F5 | 0; let x = Math.imul(a ^ a >>> 15, 1 | a); x = x + Math.imul(x ^ x >>> 7, 61 | x) ^ x; return ((x ^ x >>> 14) >>> 0) / 4294967296; }; };
  const d1 = P.shuffle(rng(7)), d2 = P.shuffle(rng(7)), d3 = P.shuffle(rng(8));
  t.eq(new Set(d1).size, 52, 'stokkingen gir 52 ulike kort');
  t.ok(d1.every(c => c >= 0 && c < 52), 'kortene er 0–51');
  t.eq(d1.join(','), d2.join(','), 'samme frø gir samme stokk');
  t.ok(d1.join(',') !== d3.join(','), 'et annet frø gir en annen stokk');

  // ---- the pots: three all-in for 100, 300 and 600 ----
  const pots = P.pots([100, 300, 600], [false, false, false]);
  t.eq(JSON.stringify(pots), JSON.stringify([{amt:300, elig:[0, 1, 2]}, {amt:400, elig:[1, 2]}, {amt:300, elig:[2]}]), 'side-pottene: 300 til alle tre, 400 til de to, resten (300) tilbake til den største');
  const pf = P.pots([50, 200, 200], [true, false, false]);
  t.eq(JSON.stringify(pf), JSON.stringify([{amt:450, elig:[1, 2]}]), 'den som kastet, er med i potten, men kan ikke vinne den');

  // a whole hand: three all-in preflop with the cards set, the shortest stack has the best hand, the middle the second
  const play = (stacks, holes, board, acts) => {
    const H = P.newHand({stacks, dealer:0, sb:50, bb:100, holes:holes.map(C), board:C(board)});
    for (const a of acts){ if (H.done) break; P.act(H, a); }
    let guard = 0; while (!H.done && guard++ < 50){ const g = P.legal(H); P.act(H, g.call ? {t:'call'} : {t:'check'}); }
    return H;
  };
  // seat 0 dealer, 1 small blind, 2 big blind; preflop seat 0 acts first
  const H3 = play([100, 300, 600], ['As Ah', 'Ks Kh', 'Qs Qh'], '2c 7d 9h 3s 4c', [{t:'call'}, {t:'raise', to:300}, {t:'raise', to:600}]);
  t.ok(H3.done, 'tre all-in: hånda er ferdig');
  t.eq(JSON.stringify(H3.stacks), JSON.stringify([300, 400, 300]), 'tre all-in: essene tar hovedpotten (300), kongene sidepotten (400), damene får sine 300 tilbake');
  t.eq(H3.stacks.reduce((a, b) => a + b, 0), 1000, 'tre all-in: ingen krone skapt eller borte');
  t.eq(H3.board.length, 5, 'tre all-in: bordet blir lagt ut til femte kort');

  // ---- an equal hand splits the pot (the board plays) ----
  const Hs = play([1000, 1000, 1000], ['2c 3d', '2h 3s', '4c 5c'], 'As Ks Qs Js Ts', []);
  t.ok(Hs.done, 'kongeflush på bordet: hånda er ferdig');
  t.eq(JSON.stringify(Hs.stacks), JSON.stringify([1000, 1000, 1000]), 'kongeflush på bordet: potten deles likt (alle har bordet)');
  const Hs2 = play([1000, 1000, 1000], ['Ac 3d', 'Ad 3s', '4c 5h'], 'Kh Kd 8s 8c 2h', [{t:'raise', to:300}, {t:'call'}, {t:'fold'}]);
  t.eq(JSON.stringify(Hs2.stacks), JSON.stringify([1050, 1050, 900]), 'to like hender deler potten, den som kastet, mister blinden');

  // ---- the betting goes round ----
  const Hb = P.newHand({stacks:[1000, 1000, 1000], dealer:0, sb:50, bb:100, rnd:rng(3)});
  t.eq(Hb.toAct, 0, 'tre ved bordet: knappen handler først før floppen');
  let g = P.legal(Hb);
  t.eq(g.call, 100, 'knappen må betale storeblinden for å være med');
  t.eq(g.minTo, 200, 'minste høyning er til det dobbelte av storeblinden');
  t.eq(g.maxTo, 1000, 'høyst hele stakken (ingen tak)');
  P.act(Hb, {t:'call'}); P.act(Hb, {t:'call'});
  g = P.legal(Hb); t.eq(Hb.toAct, 2, 'storeblinden får sin sjanse'); t.ok(g.canCheck, 'storeblinden kan sjekke');
  P.act(Hb, {t:'check'}); t.eq(Hb.street, 1, 'alle har betalt: floppen'); t.eq(Hb.board.length, 3, 'tre kort på bordet');
  t.eq(Hb.toAct, 1, 'etter floppen handler lilleblinden først');
  P.act(Hb, {t:'raise', to:200}); t.eq(Hb.log[Hb.log.length - 1].t, 'bet', 'det første budet i en runde står som et bud, ikke som en høyning'); P.act(Hb, {t:'fold'}); g = P.legal(Hb);
  t.eq(Hb.toAct, 0, 'etter en høyning og et kast går turen videre');
  P.act(Hb, {t:'fold'});
  t.ok(Hb.done, 'alle andre kastet: hånda er ferdig');
  t.eq(JSON.stringify(Hb.stacks), JSON.stringify([900, 1200, 900]), 'den siste igjen tar potten uten å vise kortene');
  t.eq(Hb.board.length, 3, 'ingen flere kort blir lagt ut når alle andre har kastet');

  // ---- heads-up: the dealer is the small blind and acts first before the flop ----
  const Hh = P.newHand({stacks:[500, 500], dealer:1, sb:50, bb:100, rnd:rng(4)});
  t.eq(Hh.bets[1], 50, 'to igjen: knappen er lilleblinden'); t.eq(Hh.toAct, 1, 'to igjen: knappen handler først før floppen');
  // a short all-in blind: a stack of 30 posts what it has
  const Hq = P.newHand({stacks:[1000, 30, 1000], dealer:0, sb:50, bb:100, rnd:rng(5)});
  t.eq(Hq.bets[1], 30, 'en stakk på 30 betaler 30 av lilleblinden'); t.ok(Hq.allin[1], 'og er all-in');
  let n = 0; while (!Hq.done && n++ < 50){ const q = P.legal(Hq); P.act(Hq, q.call ? {t:'call'} : {t:'check'}); }
  t.eq(Hq.stacks.reduce((a, b) => a + b, 0), 2030, 'en kort blind: ingen krone skapt eller borte');

  // ---- the NPCs: always a legal move, and the one who never folds never does ----
  let bad = 0, folds = {kare:0, forsiktig:0, los:0}, hands = 0, tot = 0;
  for (let s = 1; s <= 40; s++){
    const r = rng(100 + s), H = P.newHand({stacks:[2000, 2000, 2000], dealer:s % 3, sb:50, bb:100, rnd:r}), types = ['kare', 'forsiktig', 'los'];
    let k = 0; while (!H.done && k++ < 80){ const i = H.toAct, a = P.npc(H, types[i], r, 60), q = P.legal(H);
      if (a.t === 'check' && !q.canCheck) bad++; if (a.t === 'raise' && (a.to < Math.min(q.minTo, q.maxTo) || a.to > q.maxTo)) bad++;
      if (a.t === 'fold') folds[types[i]]++; P.act(H, a); }
    hands++; tot += H.stacks.reduce((a, b) => a + b, 0) === 6000 ? 1 : 0;
  }
  t.eq(bad, 0, 'NPC-ene gjør bare lovlige trekk (40 hender)');
  t.eq(tot, hands, 'NPC-ene: ingen krone skapt eller borte (40 hender)');
  t.eq(folds.kare, 0, 'den som aldri kaster, kaster aldri');
  t.ok(folds.forsiktig > folds.los, 'den forsiktige kaster oftere enn den løse (' + folds.forsiktig + ' mot ' + folds.los + ')');
  // the fourth at the table (Puben 2 P4, steg 196; Jonas 04.12.2026 «Ny NPC, stram og hard»): folds more than the careful one and
  // raises bigger; four at a table, every move legal and no krone made or lost
  const Hd = P.TYPES.hard, Fo = P.TYPES.forsiktig;
  t.ok(!!Hd && Hd.margin > Fo.margin && Hd.size > Fo.size && !Hd.never, 'den stramme og harde: strammere enn den forsiktige og høyner større');
  let bad4 = 0, tot4 = 0, f4 = {kare:0, forsiktig:0, los:0, hard:0};
  for (let s = 1; s <= 40; s++){
    const r = rng(300 + s), H = P.newHand({stacks:[3000, 3000, 3000, 3000], dealer:s % 4, sb:50, bb:100, rnd:r}), types = ['forsiktig', 'los', 'kare', 'hard'];
    let k = 0; while (!H.done && k++ < 120){ const i = H.toAct, a = P.npc(H, types[i], r, 60), q = P.legal(H);
      if (a.t === 'check' && !q.canCheck) bad4++; if (a.t === 'raise' && (a.to < Math.min(q.minTo, q.maxTo) || a.to > q.maxTo)) bad4++;
      if (a.t === 'fold') f4[types[i]]++; P.act(H, a); }
    tot4 += H.done && H.stacks.reduce((a, b) => a + b, 0) === 12000 ? 1 : 0;
  }
  t.eq(bad4, 0, 'fire ved bordet: bare lovlige trekk (40 hender)'); t.eq(tot4, 40, 'fire ved bordet: ingen krone skapt eller borte');
  t.ok(f4.hard > f4.los, 'den stramme kaster oftere enn den løse (' + f4.hard + ' mot ' + f4.los + ')');
  // hand strength: a pair of aces beats a random hand most of the time, seven-two rarely
  const eq = (h, b) => P.equity(C(h), b ? C(b) : [], 1, rng(9), 400);
  t.ok(eq('As Ah') > 0.8, 'ess-par mot én tilfeldig hånd vinner over 80 % (' + eq('As Ah').toFixed(2) + ')');
  t.ok(eq('7c 2d') < 0.4, 'sju-to mot én tilfeldig hånd vinner under 40 % (' + eq('7c 2d').toFixed(2) + ')');
  t.ok(eq('7c 2d', '7h 7s 2c') > 0.95, 'hus på floppen vinner nesten alltid');
}
