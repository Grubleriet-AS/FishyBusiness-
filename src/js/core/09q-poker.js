// ===== The pub's poker, the engine (Puben 2 P3, steg 194; docs/planer/puben-2.md, Jonas 02.12.2026 V1 C «Alle, spillkroner», V2 B «Ingen tak») =====
// Texas hold'em at the card table in the pub, against the bygd's card players, for game money (S.cash) only: never haill, never anything
// bought (ui/09d-poker.js books what goes in and out). Here only pure functions, the same on every device and in the unit tests
// (tests/unit/poker.test.mjs): the deck shuffled with the random numbers it is given (the game's Math.random, which a test seeds), the
// betting rounds as hold'em has them (blinds, the button acting first before the flop when two are left, a raise at least the size of
// the one before, a short all-in that reopens the betting: the one simplification), the side pots, the ranking of the best five of seven
// cards, and the NPCs, who play by their hand's strength against the players still in (a Monte Carlo of the cards not seen) and by the
// table's picture: the pot's odds, how many have raised in this round, their own type (careful, loose, or Kåre, who never folds), with a
// little bluff.
// A card is a number 0-51: its rank (0 = two … 12 = ace) times four plus its suit (0-3: clubs, diamonds, hearts, spades).
const POKER = (() => {
  const RANKS = '23456789TJQKA', SUITS = 'cdhs';
  const card = s => RANKS.indexOf(s[0]) * 4 + SUITS.indexOf(s[1]);
  const name = c => RANKS[c >> 2] + SUITS[c & 3];
  // the ten classes, low to high (the royal flush is the ace-high straight flush)
  const CLS = [['Høyt kort', 'High card'], ['Ett par', 'One pair'], ['To par', 'Two pair'], ['Tre like', 'Three of a kind'], ['Straight', 'Straight'],
    ['Flush', 'Flush'], ['Hus', 'Full house'], ['Fire like', 'Four of a kind'], ['Straight flush', 'Straight flush'], ['Kongeflush', 'Royal flush']];
  // ---------- the ranking: the best five of five to seven cards as one number, higher better ----------
  // class × 16^5, then up to five ranks of 4 bits each in the order they count (the pair before its kickers)
  const pack = (cat, k) => { let v = cat; for (let i = 0; i < 5; i++) v = v * 16 + (k[i] != null ? k[i] : 0); return v; };
  // the top rank of a straight in a mask of ranks (bit r for rank r), the wheel (A-2-3-4-5) as five high; -1 for none
  function straightTop(m){
    for (let top = 12; top >= 4; top--) if (((m >> (top - 4)) & 31) === 31) return top;
    return (m & 0x100F) === 0x100F ? 3 : -1;
  }
  const topBits = (m, n) => { const o = []; for (let r = 12; r >= 0 && o.length < n; r--) if (m & (1 << r)) o.push(r); return o; };
  function eval7(cs){
    const cnt = new Array(13).fill(0), sm = [0, 0, 0, 0], sc = [0, 0, 0, 0]; let rm = 0;
    for (const c of cs){ const r = c >> 2, s = c & 3; cnt[r]++; sm[s] |= 1 << r; sc[s]++; rm |= 1 << r; }
    const fs = sc.findIndex(n => n >= 5);
    if (fs >= 0){ const t = straightTop(sm[fs]); if (t >= 0) return pack(8, [t]); }
    const quads = [], trips = [], pairs = [];
    for (let r = 12; r >= 0; r--){ if (cnt[r] === 4) quads.push(r); else if (cnt[r] === 3) trips.push(r); else if (cnt[r] === 2) pairs.push(r); }
    if (quads.length) return pack(7, [quads[0], topBits(rm & ~(1 << quads[0]), 1)[0]]);
    if (trips.length && (trips.length > 1 || pairs.length)) return pack(6, [trips[0], trips.length > 1 ? Math.max(trips[1], pairs[0] != null ? pairs[0] : -1) : pairs[0]]);
    if (fs >= 0) return pack(5, topBits(sm[fs], 5));
    const st = straightTop(rm); if (st >= 0) return pack(4, [st]);
    if (trips.length) return pack(3, [trips[0], ...topBits(rm & ~(1 << trips[0]), 2)]);
    if (pairs.length >= 2) return pack(2, [pairs[0], pairs[1], topBits(rm & ~(1 << pairs[0]) & ~(1 << pairs[1]), 1)[0]]);
    if (pairs.length) return pack(1, [pairs[0], ...topBits(rm & ~(1 << pairs[0]), 3)]);
    return pack(0, topBits(rm, 5));
  }
  const cls = v => { const cat = Math.floor(v / 1048576), k0 = Math.floor(v / 65536) % 16; return cat === 8 && k0 === 12 ? 9 : cat; };
  // ---------- the deck ----------
  function shuffle(rnd){ const d = []; for (let i = 0; i < 52; i++) d.push(i); for (let i = 51; i > 0; i--){ const j = Math.floor(rnd() * (i + 1)); const x = d[i]; d[i] = d[j]; d[j] = x; } return d; }
  // ---------- the pots: what each put in (folded or not) as a main pot and side pots, each with the seats that can win it ----------
  // A pot no one else can win (the uncalled rest of the largest) has one seat in it and goes back to that seat.
  function pots(contrib, folded){
    const lv = [...new Set(contrib.filter((c, i) => c > 0 && !folded[i]))].sort((a, b) => a - b), out = []; let prev = 0, got = 0;
    for (const L of lv){ let amt = 0; contrib.forEach(c => { amt += Math.min(c, L) - Math.min(c, prev); }); const elig = contrib.map((c, i) => i).filter(i => !folded[i] && contrib[i] >= L);
      if (amt > 0) out.push({amt, elig}); got += amt; prev = L; }
    const rest = contrib.reduce((a, b) => a + b, 0) - got; if (rest > 0 && out.length) out[out.length - 1].amt += rest;   // (what a folded seat put in over the largest still in)
    return out;
  }
  // ---------- a hand ----------
  // o: {stacks, dealer, sb, bb, rnd} (or the cards set: holes [[c, c] …] and board [5 cards], for the tests). Every stack over 0.
  function newHand(o){
    const n = o.stacks.length, H = {n, dealer:o.dealer % n, sb:o.sb, bb:o.bb, stacks:o.stacks.slice(), bets:new Array(n).fill(0), total:new Array(n).fill(0),
      folded:new Array(n).fill(false), allin:new Array(n).fill(false), acted:new Array(n).fill(false), street:0, board:[], curBet:0, minRaise:o.bb, raises:0,
      toAct:-1, done:false, show:false, won:new Array(n).fill(0), score:new Array(n).fill(0), log:[]};
    if (o.holes){ H.holes = o.holes.map(h => h.slice()); H.five = o.board.slice(); }
    else { const d = shuffle(o.rnd || Math.random); H.holes = []; for (let i = 0; i < n; i++) H.holes.push([d[i], d[i + n]]); H.five = d.slice(2 * n, 2 * n + 5); }
    const heads = n === 2, sbI = heads ? H.dealer : (H.dealer + 1) % n, bbI = heads ? (H.dealer + 1) % n : (H.dealer + 2) % n;
    H.sbI = sbI; H.bbI = bbI; put(H, sbI, o.sb); put(H, bbI, o.bb); H.curBet = o.bb;
    H.log.push({i:sbI, t:'sb', x:H.bets[sbI]}, {i:bbI, t:'bb', x:H.bets[bbI]});
    H.toAct = next(H, heads ? (H.dealer + n - 1) % n : bbI, true);
    if (H.toAct < 0 || (canAct(H).length <= 1 && canAct(H).every(j => H.bets[j] >= maxBet(H, j)))) runOut(H);
    return H;
  }
  function put(H, i, x){ x = Math.max(0, Math.min(x, H.stacks[i])); H.stacks[i] -= x; H.bets[i] += x; H.total[i] += x; if (H.stacks[i] <= 0) H.allin[i] = true; return x; }
  const live = H => H.folded.map((f, i) => i).filter(i => !H.folded[i]);
  const canAct = H => live(H).filter(i => !H.allin[i]);
  const maxBet = (H, j) => Math.max(0, ...H.bets.filter((b, i) => i !== j));
  // the next seat after i that still has to act this round (or any that can act, with all = true); -1 for none
  function next(H, i, all){
    for (let k = 1; k <= H.n; k++){ const j = (i + k) % H.n; if (H.folded[j] || H.allin[j]) continue; if (all || !H.acted[j] || H.bets[j] < H.curBet) return j; }
    return -1;
  }
  // what the seat to act may do: call (0 when it can check), the raise from minTo to maxTo (its whole stack: no cap)
  function legal(H){
    const i = H.toAct; if (i < 0 || H.done) return null;
    const owe = Math.max(0, H.curBet - H.bets[i]), call = Math.min(owe, H.stacks[i]), maxTo = H.bets[i] + H.stacks[i];
    let minTo = H.curBet > 0 ? H.curBet + H.minRaise : H.bb; if (minTo > maxTo) minTo = maxTo;
    return {i, call, canCheck:owe === 0, minTo, maxTo, canRaise:maxTo > H.curBet, pot:H.total.reduce((a, b) => a + b, 0)};
  }
  // a move by the seat to act: {t:'fold' | 'check' | 'call' | 'raise', to} (a raise is to a total bet this round; a check that cannot be
  // made is a fold, a raise not over the bet a call)
  function act(H, a){
    if (H.done || H.toAct < 0) return H;
    const i = H.toAct, g = legal(H); let t = a && a.t;
    if (t === 'check' && !g.canCheck) t = 'fold';
    if (t === 'raise'){ const to = Math.max(g.minTo, Math.min(g.maxTo, Math.round(+a.to || 0))); if (to <= H.curBet) t = 'call';
      else { const first = H.curBet === 0, size = to - H.curBet; if (size >= H.minRaise) H.minRaise = size; H.curBet = to; put(H, i, to - H.bets[i]); H.raises++;
        for (let j = 0; j < H.n; j++) if (j !== i) H.acted[j] = false; H.log.push({i, t:H.allin[i] ? 'allin' : first ? 'bet' : 'raise', x:to, s:H.street}); } }
    if (t === 'call'){ const x = put(H, i, g.call); H.log.push({i, t:x === 0 ? 'check' : H.allin[i] ? 'allin' : 'call', x, s:H.street}); }
    else if (t === 'check') H.log.push({i, t:'check', x:0, s:H.street});
    else if (t !== 'raise'){ H.folded[i] = true; H.log.push({i, t:'fold', x:0, s:H.street}); }
    H.acted[i] = true;
    const L = live(H); if (L.length === 1){ settle(H); return H; }
    const A = canAct(H), owes = A.some(j => !H.acted[j] || H.bets[j] < H.curBet);
    // one left who can act, already level with the rest: nothing to bet against
    const lone = A.length === 1 && H.bets[A[0]] >= maxBet(H, A[0]);
    if (!owes || A.length === 0 || lone){ nextStreet(H); return H; }
    H.toAct = next(H, i, false); if (H.toAct < 0) nextStreet(H);
    return H;
  }
  function nextStreet(H){
    for (;;){
      H.bets.fill(0); H.curBet = 0; H.minRaise = H.bb; H.raises = 0; H.acted.fill(false); H.street++;
      if (H.street >= 4){ settle(H); return; }
      H.board = H.five.slice(0, H.street === 1 ? 3 : H.street === 2 ? 4 : 5);
      if (canAct(H).length >= 2){ H.toAct = next(H, H.dealer, true); return; }
    }
  }
  function runOut(H){ H.toAct = -1; nextStreet(H); }
  // the pots to the best hands; a split goes evenly, the odd kroner one at a time from the first seat after the button
  function settle(H){
    H.toAct = -1; H.done = true; const L = live(H);
    if (L.length === 1){ const w = L[0], pot = H.total.reduce((a, b) => a + b, 0); H.won[w] = pot; H.stacks[w] += pot; H.pots = [{amt:pot, win:[w]}]; return; }
    H.board = H.five.slice(0, 5); H.show = true;
    for (const i of L) H.score[i] = eval7(H.holes[i].concat(H.board));
    H.pots = [];
    for (const p of pots(H.total, H.folded)){
      const best = Math.max(...p.elig.map(i => H.score[i])), win = p.elig.filter(i => H.score[i] === best).sort((a, b) => ((a - H.dealer - 1 + H.n) % H.n) - ((b - H.dealer - 1 + H.n) % H.n));
      const each = Math.floor(p.amt / win.length); let odd = p.amt - each * win.length;
      for (const w of win){ const x = each + (odd > 0 ? 1 : 0); if (odd > 0) odd--; H.won[w] += x; H.stacks[w] += x; }
      H.pots.push({amt:p.amt, win, refund:p.elig.length === 1});
    }
  }
  // ---------- the strength of a hand: the share it wins against n hands not seen, on the cards still to come ----------
  function equity(hole, board, nOpp, rnd, iters){
    const seen = new Set(hole.concat(board)), rest = []; for (let c = 0; c < 52; c++) if (!seen.has(c)) rest.push(c);
    const need = 5 - board.length, take = need + 2 * nOpp; let sum = 0; iters = iters || 200; nOpp = Math.max(1, nOpp);
    for (let it = 0; it < iters; it++){
      for (let k = 0; k < take; k++){ const j = k + Math.floor(rnd() * (rest.length - k)); const x = rest[k]; rest[k] = rest[j]; rest[j] = x; }
      const b = board.concat(rest.slice(0, need)), me = eval7(hole.concat(b)); let beat = false, ties = 0;
      for (let o = 0; o < nOpp; o++){ const v = eval7([rest[need + 2 * o], rest[need + 2 * o + 1]].concat(b)); if (v > me){ beat = true; break; } if (v === me) ties++; }
      if (!beat) sum += 1 / (ties + 1);
    }
    return sum / iters;
  }
  // ---------- the NPCs ----------
  // Their types (V1 C; the plan: «ulike typer (forsiktig, løs, fisker-Kåre som aldri kaster)»): how much over the pot's odds a call
  // needs, how far over the average hand a raise needs (as a share of the way to a sure win), the raise as a share of the pot, and how
  // often a bluff. Each raise this round asks a little more of a hand (the table's picture: someone is strong).
  const TYPES = {
    forsiktig:{margin:0.07, raise:0.42, size:0.6, bluff:0.03, press:0.05},
    los:{margin:-0.07, raise:0.26, size:0.85, bluff:0.12, press:0.02},
    kare:{margin:-1, raise:0.5, size:0.7, bluff:0.02, press:0, never:true},
    // Ottar, the fourth at the table (Puben 2 P4, steg 196; Jonas 04.12.2026 «Ny NPC, stram og hard»): folds more than the careful one
    // and raises bigger when he plays (the same numbers as the server's pk_npc_move in 20261205100000_poker_bord.sql)
    hard:{margin:0.12, raise:0.3, size:1.1, bluff:0.03, press:0.04}
  };
  function npc(H, type, rnd, iters){
    const g = legal(H); if (!g) return {t:'check'};
    const T = TYPES[type] || TYPES.forsiktig, i = g.i, opp = live(H).length - 1;
    const e = equity(H.holes[i], H.board, opp, rnd, iters || 160), base = 1 / (opp + 1), thr = base + (1 - base) * T.raise + T.press * H.raises;
    const pot = g.pot, odds = g.call / Math.max(1, pot + g.call), bluff = rnd() < T.bluff;
    const raiseTo = k => { const step = H.bb / 2, to = H.curBet + Math.max(H.minRaise, Math.round(pot * T.size * k / step) * step); return Math.min(g.maxTo, Math.max(g.minTo, g.maxTo - to < H.bb ? g.maxTo : to)); };
    const canR = g.canRaise && canAct(H).length > 1;
    if (g.canCheck){
      if (canR && (e > thr || (bluff && H.street > 0))) return {t:'raise', to:raiseTo(e > thr + 0.2 ? 1 : 0.6)};
      return {t:'check'};
    }
    if (canR && e > thr + 0.05 && H.raises < 3) return {t:'raise', to:raiseTo(1)};
    if (T.never || e >= odds + T.margin + T.press * H.raises) return {t:'call'};
    if (canR && bluff && H.raises === 0) return {t:'raise', to:raiseTo(0.7)};
    return {t:'fold'};
  }
  return {card, name, CLS, eval7, cls, shuffle, pots, newHand, legal, act, equity, npc, TYPES, RANKS, SUITS};
})();
