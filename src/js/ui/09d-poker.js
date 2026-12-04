// ---------- the card table in the pub: Texas hold'em against the bygd's card players (Puben 2 P3, steg 194; docs/planer/puben-2.md) ----------
// Jonas 02.12.2026: V1 C «Alle, spillkroner», V2 B «Ingen tak»; 03.12.2026 «Spillkroner nå». The player sits down in the third chair at
// the card table (SEATS[1] in ui/09b-pub.js; the camera moves there and the cards lie on the table in the pub's own canvas) and plays
// the two at cards, Alf and Kåre, for game money from the current account (S.cash): never haill, never anything bought, and no more
// to the table than is in the account (not the overdraft). What the account pays on its own while she sits (the harbour due, a plan)
// is not held back from it, so a sitting lost to the last krone can leave the account a little under zero when it is settled. She takes what she likes to the table, all of it if she wants (no cap); what she can win is what the two have with them.
// The engine is core/09q-poker.js (pure functions, tests/unit/poker.test.mjs).
// The money: what she takes to the table stays in the account while she plays; her stack at the table is kept in the save after every
// move (S.pk.sess: what she brought, what is in front of her now, a krone put in the pot gone from it at once), and when she gets up
// the account takes what she won or lost, as one posting (book 'annet' for a win, 'land', the pub's account, for a loss). A page
// closed or reloaded in the middle is settled the same way the next time the game runs (pkPending, a second after the save is in):
// what was in the pot of a hand not finished is lost, as a fold, so there is nothing to gain by it.
// Why one posting and not a posting a pot: the cash check on the server (cheat_cash) reads how the cash rose from one save in the cloud
// to the next (every 30 s) and counts no fall against a rise, so a pot of her own money won back would count as money from nowhere.
// One posting a sitting gives it only what she won from them. And each sitting goes to the server (poker_put, queued in the save as
// S.pk.q and sent like the landings; supabase/migrations/20261204100000_poker_ledger.sql), where the check takes what she won at a pub
// as explained, up to what the two there can have lost (poker_port: 2 × PK.HAND a harbour in two hours); more stands unexplained as
// any rise does. Jonas 04.12.2026, asked whether the evening's 30 000 kr the two could lose should stay: «Ingen tak, endre sjekken»:
// no cap on the stake (V2 B) and none on the evening.
// The two (FOLK.LOOKS in 09b-pub.js: cards0 69 years, cards1 58): Kåre never folds (the plan: «fisker-Kåre som aldri kaster»); Alf is
// careful one evening and loose the next (the evening and the harbour decide). Each brings 4 000-12 000 kr an evening and takes no
// more than 12 000 to a hand (what he has won over that he keeps in his pocket); when both have lost all, the table is done for the
// evening.
const PKR = (() => {
  const L = (no, en) => S.lang === 'no' ? no : en, esc = v => String(v).replace(/[&<>"]/g, c => ({'&':'&amp;', '<':'&lt;', '>':'&gt;', '"':'&quot;'})[c]);
  const PK = {SB:50, BB:100, MIN:2000, BUY:[2000, 5000, 10000], PURSE:[4000, 12000, 500], HAND:12000, WAIT:[650, 1250], ITERS:160};
  const NPC = {cards0:{no:'Alf', en:'Alf'}, cards1:{no:'Kåre', en:'Kåre'}};
  const ME = 'me', IDS = [ME, 'cards0', 'cards1'];
  let el = null, T = null, fast = /pkfast/.test(typeof location !== 'undefined' ? location.hash || '' : ''), timer = 0;
  const wait = () => fast ? 20 : PK.WAIT[0] + Math.random() * (PK.WAIT[1] - PK.WAIT[0]);
  const H_ = () => S.t / 60, ev = () => pubEvening(H_());
  // the evening's state in the save: the two's stacks per harbour, what she has won and lost tonight (net), the sitting she is in
  // (sess: {buy, tbl, port}), and the sittings not yet told to the server (q, kept across evenings)
  function pkS(){
    const e = ev(); if (!S.pk || S.pk.e !== e) S.pk = {e, st:{}, net:0, n:(S.pk && S.pk.n) || 0, sess:S.pk && S.pk.sess || null, q:S.pk && S.pk.q || []};
    const port = S.boat.port || '', st = S.pk.st;
    if (!st[port]){ const r = lookRng(lookHash('pk|' + e + '|' + port)), P = PK.PURSE, k = (P[1] - P[0]) / P[2] + 1;
      st[port] = {cards0:P[0] + Math.floor(r() * k) * P[2], cards1:P[0] + Math.floor(r() * k) * P[2], alf:r() < 0.5 ? 'forsiktig' : 'los'}; }
    return st[port];
  }
  const typeOf = id => id === 'cards1' ? 'kare' : pkS().alf;
  const nameOf = id => id === ME ? L('Du', 'You') : L(NPC[id].no, NPC[id].en);
  const cashNow = () => Math.max(0, Math.floor(S.cash));
  // why she cannot sit down now (null: she can)
  function why(){
    if (!pubOpen(H_())) return L('Puben er stengt.', 'The pub is closed.');
    const st = pkS();
    if (st.cards0 <= 0 && st.cards1 <= 0) return L('Alf og Kåre har spilt seg tomme for i kveld.', 'Alf and Kåre have nothing left to play with tonight.');
    if (cashNow() < PK.MIN) return L('Du har ikke penger nok til å sette deg. Det trengs minst ' + kr(PK.MIN) + ' på brukskontoen.', 'You do not have enough money to sit down. You need at least ' + kr(PK.MIN) + ' in the current account.');
    return null;
  }

  // ---------- the money ----------
  // her stack at the table into the save, after every move that changed it (a krone in the pot is gone from it at once)
  function keep(later){
    const H = T.H, i = H ? T.order.indexOf(ME) : -1; if (i >= 0) T.stack = H.stacks[i];
    if (S.pk && S.pk.sess && S.pk.sess.tbl !== T.stack){ S.pk.sess.tbl = T.stack; if (!later) save(); }
  }
  // the sitting into the account: what is in front of her less what she brought (sess), as one posting; tonight's sums with it
  function payOut(sess){
    const net = Math.round(sess.tbl - sess.buy);
    if (net > 0) book('annet', net, 'Poker på puben', 'Poker at the pub'); else if (net < 0) book('land', net, 'Poker på puben', 'Poker at the pub');
    if (S.pk){ S.pk.net = (S.pk.net || 0) + net; S.pk.sess = null; (S.pk.q = S.pk.q || []).push({kr:net, hands:sess.hands || 0, port:sess.port || ''}); if (S.pk.q.length > 50) S.pk.q.splice(0, S.pk.q.length - 50); }
    pkSend();
    return net;
  }
  function settle(){
    const H = T.H, st = pkS();
    T.order.forEach((id, k) => { if (id !== ME) st[id] = H.stacks[k]; });
    S.pk.n = (S.pk.n || 0) + 1; T.hands++; if (S.pk.sess) S.pk.sess.hands = (S.pk.sess.hands || 0) + 1; keep(true); save();   // (one save at the end of a hand)
    try { if (typeof PUB3 !== 'undefined' && PUB3.isOpen()) PUB3.refresh(); } catch (e){}
  }

  // ---------- a hand ----------
  function deal(){
    clearTimeout(timer); const st = pkS();
    for (const id of IDS) if (id !== ME && st[id] > PK.HAND) st[id] = PK.HAND;   // (what he won over 12 000 he keeps in his pocket)
    T.order = IDS.filter(id => id === ME ? T.stack > 0 : st[id] > 0);
    if (T.order.length < 2 || T.order[0] !== ME){ T.H = null; render(); return; }
    T.btn = (T.btn + 1) % T.order.length; T.msg = '';
    T.H = POKER.newHand({stacks:T.order.map(id => id === ME ? T.stack : st[id]), dealer:T.btn, sb:PK.SB, bb:PK.BB, rnd:Math.random});
    T.seen = 0; T.h0 = T.stack; keep(); step();
  }
  // the NPCs' moves, one at a time with a little pause, until it is her turn or the hand is done
  function step(){
    const H = T.H; clearTimeout(timer); if (!H) return render();
    note();
    if (H.done){ settle(); T.msg = result(); render(); return; }
    const id = T.order[H.toAct];
    if (id === ME){ render(); return; }
    render();
    timer = setTimeout(() => { if (!T || T.H !== H || H.done) return; POKER.act(H, POKER.npc(H, typeOf(id), Math.random, PK.ITERS)); keep(); step(); }, wait());
  }
  // the last thing each did, for the tags (from the engine's log)
  function note(){
    const H = T.H; T.last = T.last || {}; for (; T.seen < H.log.length; T.seen++){ const q = H.log[T.seen]; T.last[T.order[q.i]] = q; }
    if (H.street !== T.street){ T.street = H.street; if (H.street > 0) for (const id of T.order) if (T.last[id] && !H.folded[T.order.indexOf(id)] && T.last[id].t !== 'allin') T.last[id] = null; }
  }
  function result(){
    const H = T.H, sum = H.pots || [], out = [];
    for (const p of sum){ if (p.refund) continue; const ws = p.win.map(k => T.order[k]);
      const how = H.show ? ' ' + L('med', 'with') + ' ' + clsName(H.score[p.win[0]]).toLowerCase() : '';
      out.push(ws.length > 1 ? L(ws.map(nameOf).join(' og ') + ' deler ' + kr(p.amt) + how + '.', ws.map(nameOf).join(' and ') + ' split ' + kr(p.amt) + how + '.')
        : ws[0] === ME ? L('Du vinner ' + kr(p.amt) + how + '.', 'You win ' + kr(p.amt) + how + '.') : L(nameOf(ws[0]) + ' vinner ' + kr(p.amt) + how + '.', nameOf(ws[0]) + ' wins ' + kr(p.amt) + how + '.')); }
    return out.join(' ');
  }
  const clsName = v => L(...POKER.CLS[POKER.cls(v)]);
  // her move from the buttons
  function play(t, to){
    const H = T && T.H; if (!H || H.done || T.order[H.toAct] !== ME) return;
    POKER.act(H, {t, to}); keep(); step();
  }
  function raiseTo(k){
    const H = T.H, g = POKER.legal(H); if (!g) return 0;
    if (k === 'all') return g.maxTo;
    const step = PK.BB / 2, want = H.curBet + Math.round((k === 'pot' ? g.pot + g.call : (g.pot + g.call) / 2) / step) * step;
    return Math.max(g.minTo, Math.min(g.maxTo, want));
  }

  // ---------- sitting down and getting up ----------
  function open(){
    if (!el) build();
    if (!T) T = {on:false, H:null, stack:0, btn:-1, hands:0, size:'pot'};
    if (!T.on && S.pk && S.pk.sess) pkPending();   // (a sitting left open by a page closed in the middle: settled first)
    el.hidden = false; el.classList.toggle('flat', !(typeof PUB3 !== 'undefined' && PUB3.isOpen())); document.body.classList.add('in-pk');   // (the game's toasts go up over the table, not over the buttons)
    render();
  }
  function sit(b){
    if (why() || !T || T.on) return; b = b === 'all' ? Math.floor(cashNow() / PK.SB) * PK.SB : Math.min(+b || 0, cashNow());
    if (b < PK.MIN) return;
    pkS(); S.pk.sess = {buy:b, tbl:b, port:S.boat.port || ''};
    T.on = true; T.stack = b; T.hands = 0; T.last = {}; save();
    try { if (typeof PUB3 !== 'undefined' && PUB3.isOpen()) PUB3.sit(true); } catch (e){}
    deal();
  }
  // more to the table when she is out (from what is in the account and not at the table already)
  function rebuy(v){
    const sess = S.pk && S.pk.sess; if (!T || !T.on || !sess || T.stack > 0 || why()) return;
    v = Math.min(+v || 0, cashNow() - sess.buy); if (v < PK.MIN) return;
    sess.buy += v; sess.tbl += v; T.stack += v; save(); deal();
  }
  // up from the table: a hand in play is folded (what she put in stays lost; theirs goes back to them, the hand never finished), and
  // the sitting is settled into the account
  function leave(){
    clearTimeout(timer);
    if (T && T.H && !T.H.done){ const i = T.order.indexOf(ME); if (i >= 0 && T.H.total[i] > 0) T.hands++; T.order.forEach((id, k) => { if (id !== ME) pkS()[id] = T.H.stacks[k] + T.H.total[k]; }); }
    const sess = S.pk && S.pk.sess;
    if (T && T.on && sess){ const net = payOut(sess);
      msg('Puben', 'Du reiste deg fra kortbordet ' + (net >= 0 ? 'med ' + kr(net) + ' i pluss' : 'med ' + kr(-net) + ' i minus') + ' etter ' + T.hands + (T.hands === 1 ? ' hånd.' : ' hender.'),
        'You got up from the card table ' + (net >= 0 ? kr(net) + ' up' : kr(-net) + ' down') + ' after ' + T.hands + (T.hands === 1 ? ' hand.' : ' hands.'));
      if (typeof renderHud === 'function') renderHud(); }
    if (T){ T.on = false; T.H = null; }
    save();
    if (el) el.hidden = true; document.body.classList.remove('in-pk');
    try { if (typeof PUB3 !== 'undefined') PUB3.sit(false); } catch (e){}
    try { if (typeof PUB3 !== 'undefined' && PUB3.isOpen()) PUB3.refresh(); } catch (e){}
  }
  // a sitting in the save that no table on this page is playing (the page was closed or reloaded in the middle, or the save came from
  // another device): settled into the account as it stood
  function pkPending(){
    const sess = S && S.pk && S.pk.sess; if (!sess || (T && T.on)) return;
    const net = payOut(sess); save();
    msg('Puben', 'Kortspillet ble avbrutt. Du gikk fra bordet ' + (net >= 0 ? 'med ' + kr(net) + ' i pluss.' : 'med ' + kr(-net) + ' i minus.'), 'The card game was cut short. You left the table ' + (net >= 0 ? kr(net) + ' up.' : kr(-net) + ' down.'));
  }
  // the sittings to the server (poker_put), the oldest first, as the landings go (ui/10h-world.js worldShare): signed in and online;
  // a sitting the database refuses (400) is dropped so it does not hold the rest; a database without the function yet (404) or a
  // failure waits and tries again (10 min, 30 s); offline it all waits in the save
  const SEND = {busy:false, off:0};
  async function pkSend(){
    const q = S && S.pk && S.pk.q; if (!q || !q.length || SEND.busy || Date.now() < SEND.off) return;
    if (typeof cloudRpc !== 'function' || typeof CLOUD === 'undefined' || !CLOUD.on || !CLOUD.user) return;
    SEND.busy = true;
    try { while (q.length){ const o = q[0]; try { await cloudRpc('poker_put', {kr:o.kr, hands:o.hands, port:o.port}); } catch (e){ const m = String(e && e.message || '');
        if (/ 400$/.test(m)){ q.shift(); continue; } SEND.off = Date.now() + (/ 404$/.test(m) ? 600000 : 30000); break; } q.shift(); } }
    finally { SEND.busy = false; }
  }
  // (a second after the game has its save, and on: a save that comes from the cloud with a sitting in it is settled as well; the
  // sittings not yet told are sent)
  if (typeof setInterval === 'function') setInterval(() => { try { if (typeof S !== 'undefined' && S && S.pk && S.pk.sess && !(T && T.on) && typeof book === 'function') pkPending(); if (typeof S !== 'undefined' && S && S.pk && S.pk.q && S.pk.q.length) pkSend(); } catch (e){} }, 1000);
  const isOn = () => !!(el && !el.hidden);

  // ---------- the screen: the two at the top, her cards and the buttons at the bottom (in the thumb's reach), all 48 px or more ----------
  const SUIT = ['♣', '♦', '♥', '♠'];
  // the sitting so far, with the hand's bets back in (what she has won or lost in the hands finished)
  const sessNet = () => { const q = S.pk && S.pk.sess; if (!q) return 0; const H = T.H, i = H ? T.order.indexOf(ME) : -1; return (H && !H.done && i >= 0 ? T.h0 : T.stack) - q.buy; };
  const sessTxt = () => { const n = sessNet(); return n ? ' · ' + L('økta ', 'sitting ') + (n > 0 ? '+' : '−') + kr(Math.abs(n)) : ''; };
  const cardHtml = (c, big) => c == null || c < 0 ? '<span class="pk-c back' + (big ? ' big' : '') + '"></span>'
    : '<span class="pk-c' + ((c & 3) === 1 || (c & 3) === 2 ? ' red' : '') + (big ? ' big' : '') + '"><b>' + (POKER.RANKS[c >> 2] === 'T' ? '10' : POKER.RANKS[c >> 2]) + '</b><i>' + SUIT[c & 3] + '</i></span>';
  const SAY = {fold:['kaster', 'folds'], check:['sjekker', 'checks'], call:['syner', 'calls'], raise:['høyner til', 'raises to'], bet:['byr', 'bets'], allin:['all in', 'all in'], sb:['lilleblind', 'small blind'], bb:['storeblind', 'big blind']};
  function tag(id){
    const st = pkS(), H = T.H, k = T.order ? T.order.indexOf(id) : -1, inH = H && k >= 0;
    const stack = inH ? H.stacks[k] : id === ME ? T.stack : st[id], q = T.last && T.last[id], turn = inH && !H.done && H.toAct === k;
    const won = inH && H.done && H.won[k] - H.total[k] > 0;
    const say = won ? L('vinner ', 'wins ') + kr(H.won[k]) + (H.show ? ', ' + clsName(H.score[k]).toLowerCase() : '') : !inH && id !== ME && st[id] <= 0 ? L('tom for i kveld', 'out for tonight') : inH && H.folded[k] ? L('kastet', 'folded') : q ? L(SAY[q.t][0], SAY[q.t][1]) + (q.t === 'raise' || q.t === 'bet' || q.t === 'call' || q.t === 'sb' || q.t === 'bb' ? ' ' + kr(q.x) : '') : '';
    const show = inH && H.done && H.show && !H.folded[k] && id !== ME ? '<span class="pk-hc">' + H.holes[k].map(c => cardHtml(c)).join('') + '</span>' : '';
    return '<div class="pk-tag' + (turn ? ' turn' : '') + (won ? ' won' : '') + (inH && H.dealer === k ? ' btn' : '') + '" data-id="' + id + '"><b>' + esc(nameOf(id)) + (inH && H.dealer === k ? ' <em>D</em>' : '') + '</b><small>' + esc(kr(stack)) + '</small>' + (say ? '<i>' + esc(say) + '</i>' : '') + show + '</div>';
  }
  function render(){
    if (!el || el.hidden) return; const b = el.querySelector('.pk-bot'), top = el.querySelector('.pk-top');
    if (!T.on){
      const w = why(), cash = cashNow(), st = pkS();
      top.innerHTML = '';
      b.innerHTML = '<div class="pk-hd"><b>' + L('Kortbordet', 'The card table') + '</b><button data-k="x" class="pk-x" aria-label="' + L('Lukk', 'Close') + '">✕</button></div>' +
        '<p>' + esc(L('Alf og Kåre spiller Texas hold\'em om kronene. Blindene er ' + kr(PK.SB) + ' og ' + kr(PK.BB) + '. ' + (st.alf === 'los' ? 'Alf har fått et par øl og spiller løst i kveld.' : 'Alf spiller forsiktig, som han pleier.') + ' Kåre kaster aldri.',
          'Alf and Kåre play Texas hold\'em for money. The blinds are ' + kr(PK.SB) + ' and ' + kr(PK.BB) + '. ' + (st.alf === 'los' ? 'Alf has had a couple of beers and plays loose tonight.' : 'Alf plays carefully, as he always does.') + ' Kåre never folds.')) + '</p>' +
        (w ? '<p class="pk-why">' + esc(w) + '</p>' : '<p class="pk-sub">' + esc(L('Hvor mye tar du med til bordet? Du har ' + kr(cash) + '.', 'How much do you bring to the table? You have ' + kr(cash) + '.')) + '</p><div class="pk-row">' +
          PK.BUY.filter(v => v <= cash).map(v => '<button data-k="sit:' + v + '">' + esc(kr(v)) + '</button>').join('') + '<button data-k="sit:all" class="pri">' + esc(L('Alt', 'All') + ' · ' + kr(Math.floor(cash / PK.SB) * PK.SB)) + '</button></div>');
      return;
    }
    const H = T.H, me = H ? T.order.indexOf(ME) : -1;
    top.innerHTML = '<div class="pk-tags">' + tag('cards0') + '<div class="pk-pot">' + (H ? '<small>' + L('Pott', 'Pot') + '</small><b>' + esc(kr(H.total.reduce((a, c) => a + c, 0))) + '</b>' : '') +
      (H ? '<div class="pk-board">' + [0, 1, 2, 3, 4].map(k => H.board[k] != null ? cardHtml(H.board[k]) : '<span class="pk-c none"></span>').join('') + '</div>' : '') + '</div>' + tag('cards1') + '</div>';
    if (!H){
      const st = pkS(), gone = st.cards0 <= 0 && st.cards1 <= 0, cash = cashNow() - (S.pk.sess ? S.pk.sess.buy : 0);   // (what is not at the table already)
      b.innerHTML = '<div class="pk-hd"><b>' + esc(T.stack > 0 ? L('Bordet er tomt', 'The table is empty') : L('Du er tom', 'You are out')) + '</b></div><p class="pk-msg">' + esc(T.msg || '') + '</p><p>' +
        esc(gone ? L('Alf og Kåre har spilt seg tomme for i kveld.', 'Alf and Kåre are out for tonight.') : T.stack > 0 ? L('Det er ingen igjen å spille mot.', 'There is no one left to play.') : cash >= PK.MIN ? L('Vil du ta mer med til bordet? Du har ' + kr(cash) + ' til.', 'Bring more to the table? You have ' + kr(cash) + ' more.') : L('Du har ikke mer penger å ta med til bordet.', 'You have no more money to bring to the table.')) + '</p>' +
        '<div class="pk-row">' + (!gone && T.stack <= 0 && cash >= PK.MIN && !why() ? PK.BUY.filter(v => v <= cash).map(v => '<button data-k="re:' + v + '">' + esc(kr(v)) + '</button>').join('') : '') + '<button data-k="up" class="pri">' + L('Reis deg', 'Get up') + '</button></div>';
      return;
    }
    const mine = me >= 0 ? H.holes[me] : [], turn = !H.done && H.toAct === me, g = turn ? POKER.legal(H) : null;
    const hn = H.board.length >= 3 ? clsName(POKER.eval7(mine.concat(H.board))) : (mine[0] >> 2) === (mine[1] >> 2) ? L('Par på hånda', 'A pair in hand') : L('Høyt kort', 'High card');
    let acts;
    if (H.done) acts = '<div class="pk-act"><button data-k="up">' + L('Reis deg', 'Get up') + '</button><button data-k="next" class="pri">' + L('Neste hånd', 'Next hand') + '</button></div>';
    else if (turn){
      const answer = T.order.some((id, k) => k !== me && !H.folded[k] && !H.allin[k]), rt = g.canRaise && answer ? raiseTo(T.size) : 0, canR = rt > H.curBet;   // (a raise no one can answer means nothing)
      acts = (canR ? '<div class="pk-size"><span>' + L('Høyn med', 'Raise by') + '</span>' + [['half', L('½ pott', '½ pot')], ['pot', L('Pott', 'Pot')], ['all', L('Alt inn', 'All in')]].map(([k, t]) => '<button data-k="size:' + k + '"' + (T.size === k ? ' class="on"' : '') + '>' + t + '</button>').join('') + '</div>' : '') +
        '<div class="pk-act"><button data-k="fold" class="bad"' + (g.canCheck ? ' disabled' : '') + '>' + L('Kast', 'Fold') + '</button>' +
        (g.canCheck ? '<button data-k="check">' + L('Sjekk', 'Check') + '</button>' : '<button data-k="call">' + (g.call >= H.stacks[me] ? L('Syn, alt inn', 'Call, all in') : L('Syn', 'Call')) + ' <small>' + esc(kr(g.call)) + '</small></button>') +
        (canR ? '<button data-k="raise" class="pri">' + (rt >= g.maxTo ? L('Alt inn', 'All in') : H.curBet ? L('Høyn til', 'Raise to') : L('By', 'Bet')) + ' <small>' + esc(kr(rt)) + '</small></button>' : '') + '</div>';
    } else acts = '<div class="pk-act wait"><span>' + esc(L(nameOf(T.order[H.toAct]) + ' tenker …', nameOf(T.order[H.toAct]) + ' is thinking …')) + '</span></div>';
    b.innerHTML = '<div class="pk-me"><span class="pk-mine">' + mine.map(c => cardHtml(c, true)).join('') + '</span><div class="pk-info"><b>' + esc(hn) + '</b><small>' + esc(L('Foran deg: ', 'In front of you: ') + kr(H.stacks[me]) + sessTxt()) + (H.dealer === me ? ' · <em>D</em>' : '') + '</small></div>' +
      (H.done ? '' : '<button data-k="up" class="pk-x" aria-label="' + L('Reis deg', 'Get up') + '">' + L('Reis deg', 'Get up') + '</button>') + '</div>' + (H.done ? '<p class="pk-msg">' + esc(T.msg) + '</p>' : '') + acts;
  }
  function build(){
    el = document.createElement('div'); el.id = 'pk'; el.hidden = true;
    el.innerHTML = '<div class="pk-top"></div><div class="pk-bot"></div>';
    (document.getElementById('mapwrap') || document.body).appendChild(el);
    el.addEventListener('click', e => {
      const b = e.target.closest('[data-k]'); if (!b || b.disabled) return; const k = b.dataset.k;
      if (k === 'x'){ leave(); return; }
      if (k === 'up'){ leave(); return; }
      if (k.startsWith('sit:')){ sit(k.slice(4)); return; }
      if (k.startsWith('re:')){ rebuy(k.slice(3)); return; }
      if (k === 'next'){ deal(); return; }
      if (k.startsWith('size:')){ T.size = k.slice(5); render(); return; }
      if (k === 'fold' || k === 'check' || k === 'call') play(k);
      else if (k === 'raise') play('raise', raiseTo(T.size));
    });
  }
  // what the pub's canvas draws on the table (ui/09b-pub.js): the board, and the hands face down, the others' face up at the showdown
  function view(){
    if (!T || !T.on || !T.H) return null; const H = T.H, hands = {};
    T.order.forEach((id, k) => { if (H.folded[k]) return; hands[id] = id !== ME && H.done && H.show ? H.holes[k].slice() : [-1, -1]; });
    return {board:H.board.slice(), hands};
  }
  return {open, leave, sit, rebuy, pending:pkPending, send:pkSend, isOn, view, get seated(){ return !!(T && T.on); }, why, PK, play, raiseTo, fast(v){ fast = !!v; },
    get state(){ if (!T) return null; const H = T.H; return {on:T.on, stack:T.stack, net:sessNet(), sess:S.pk && S.pk.sess ? Object.assign({}, S.pk.sess) : null, hands:T.hands, order:T.order ? T.order.slice() : [], turn:H && !H.done ? T.order[H.toAct] : null, dealer:H ? H.dealer : null, done:H ? H.done : null,
      street:H ? H.street : null, board:H ? H.board.slice() : [], holes:H ? H.holes.map(h => h.slice()) : [], stacks:H ? H.stacks.slice() : [], total:H ? H.total.slice() : [], won:H ? H.won.slice() : [],
      folded:H ? H.folded.slice() : [], score:H ? H.score.slice() : [], show:H ? H.show : false, pots:H && H.pots ? H.pots.map(p => ({amt:p.amt, win:p.win.slice(), refund:!!p.refund})) : [], legal:H && !H.done ? POKER.legal(H) : null, msg:T.msg, pk:S.pk ? JSON.parse(JSON.stringify(S.pk)) : null}; },
    next(){ if (T && T.on) deal(); }};
})();
