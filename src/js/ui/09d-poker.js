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
// as explained, up to what the three there can have lost (poker_port: 3 × PK.HAND a harbour in two hours); more stands unexplained as
// any rise does. Jonas 04.12.2026, asked whether the evening's 30 000 kr the two could lose should stay: «Ingen tak, endre sjekken»:
// no cap on the stake (V2 B) and none on the evening.
// The two (FOLK.LOOKS in 09b-pub.js: cards0 69 years, cards1 58): Kåre never folds (the plan: «fisker-Kåre som aldri kaster»); Alf is
// careful one evening and loose the next (the evening and the harbour decide). Each brings 4 000-12 000 kr an evening (PK.HAND the
// most); what he wins stays in front of him, as table stakes everywhere (Jonas 09.12.2026: no cap; before, what he had over 12 000
// went into his pocket and was gone from the table), and one who has doubled what he sat down with gets up between hands and goes home
// with it («Reiser seg ved 2×», so what can pass through an NPC stays small); when none is left, the table is done for the evening. At closing time (03)
// the hand in play is played out and no new one is dealt (ui/09b-pub.js tick, inHand); before, she was stood up in the middle of it.
// Puben 2 P4 (steg 196; Jonas' answers 04.12.2026 in docs/planer/puben-2.md, Status): four chairs, the fourth to Ottar («stram og
// hard», POKER.TYPES.hard). Alone she plays here in the game as before; signed in, she holds her chair at the table in the database
// (pk_here) so another who sits down there is seen, and when someone does, her hand is played out, the sitting settled as above, and
// she moves to the database's table (supabase/migrations/20261205100000_poker_bord.sql: «Som i dag, bytt når noen kommer»). There the
// server shuffles and deals, she sees only her own cards, a move not made in 30 s is a fold and two in a row she is up; Alf, Kåre and
// Ottar take the free chairs and get up at once for a player. The money between the table and the save goes through the server's
// ledger (pk_pending, pk_done; applied once, S.pk.ld): what she brings is taken from the account as a cost on the pub ('land'), and
// what she takes up gives it back, the part over what she brought as 'annet' (the accounting «Som nå»). Only signed-in accounts with a
// name play others («Nei, bare innloggede»); the stakes as here («Som NPC-bordet»). A random id for this browser (localStorage
// dsb_pkdev) goes with her: the same device under two accounts is refused at the table.
const PKR = (() => {
  const L = (no, en) => S.lang === 'no' ? no : en, esc = v => String(v).replace(/[&<>"]/g, c => ({'&':'&amp;', '<':'&lt;', '>':'&gt;', '"':'&quot;'})[c]);
  const PK = {SB:50, BB:100, MIN:2000, BUY:[2000, 5000, 10000], PURSE:[4000, 12000, 500], HAND:12000 /* the most each brings an evening */, WAIT:[650, 1250], ITERS:160, POLL:1500, HERE:4000, TURN:30};
  const NPC = {cards0:{no:'Alf', en:'Alf'}, cards1:{no:'Kåre', en:'Kåre'}, cards2:{no:'Ottar', en:'Ottar'}};
  const NPCID = {alf:'cards0', kare:'cards1', ottar:'cards2'};
  const ME = 'me', IDS = [ME, 'cards0', 'cards1', 'cards2'];
  // the chairs round the table (ui/09b-pub.js PKC.ch): 0 Alf's, 1 hers at the table alone, 2 Kåre's, 3 Ottar's
  const CHAIR = {cards0:0, me:1, cards1:2, cards2:3};
  let el = null, T = null, fast = /pkfast/.test(typeof location !== 'undefined' ? location.hash || '' : ''), timer = 0;
  const wait = () => fast ? 20 : PK.WAIT[0] + Math.random() * (PK.WAIT[1] - PK.WAIT[0]);
  const H_ = () => S.t / 60, ev = () => pubEvening(H_());
  // the evening's state in the save: the two's stacks per harbour, what she has won and lost tonight (net), the sitting she is in
  // (sess: {buy, tbl, port}), and the sittings not yet told to the server (q, kept across evenings)
  function pkS(){
    // (the ledger's ids applied and a seat at the database's table go across evenings: a row applied once is never applied again)
    const e = ev(); if (!S.pk || S.pk.e !== e) S.pk = {e, st:{}, net:0, n:(S.pk && S.pk.n) || 0, sess:S.pk && S.pk.sess || null, q:S.pk && S.pk.q || [], ld:S.pk && S.pk.ld || [], srv:S.pk && S.pk.srv || null};
    const port = S.boat.port || '', st = S.pk.st;
    if (!st[port]){ const r = lookRng(lookHash('pk|' + e + '|' + port)), P = PK.PURSE, k = (P[1] - P[0]) / P[2] + 1;
      st[port] = {cards0:P[0] + Math.floor(r() * k) * P[2], cards1:P[0] + Math.floor(r() * k) * P[2], alf:r() < 0.5 ? 'forsiktig' : 'los'}; }
    // (Ottar since steg 196: an evening from before has him too)
    if (st[port].cards2 == null){ const r = lookRng(lookHash('pk3|' + e + '|' + port)), P = PK.PURSE, k = (P[1] - P[0]) / P[2] + 1; st[port].cards2 = P[0] + Math.floor(r() * k) * P[2]; }
    // (what each sat down with this evening, for getting up when he has doubled it; an evening from before 09.12.2026: what he has now)
    if (!st[port].in) st[port].in = {cards0:st[port].cards0, cards1:st[port].cards1, cards2:st[port].cards2};
    return st[port];
  }
  const typeOf = id => id === 'cards1' ? 'kare' : id === 'cards2' ? 'hard' : pkS().alf;
  const nameOf = id => id === ME ? L('Du', 'You') : L(NPC[id].no, NPC[id].en);
  const cashNow = () => Math.max(0, Math.floor(S.cash));
  // why she cannot sit down now (null: she can)
  function why(){
    if (!pubOpen(H_())) return L('Puben er stengt.', 'The pub is closed.');
    const st = pkS();
    if (st.cards0 <= 0 && st.cards1 <= 0 && st.cards2 <= 0 && !srvPlayers()) return L('Alf, Kåre og Ottar er ferdige ved kortbordet for i kveld.', 'Alf, Kåre and Ottar are done at the card table for tonight.');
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
    // one who has doubled what he sat down with gets up between hands and takes it with him, as players do (Jonas 09.12.2026: «Reiser
    // seg ved 2×»; before, what he had over 12 000 went into his pocket after every hand); he is gone for the evening
    const up = [];
    for (const id of T.order) if (id !== ME && st[id] > 0 && st[id] >= 2 * ((st.in && st.in[id]) || PK.HAND)){ up.push(L(NPC[id].no + ' reiser seg fra bordet med ' + kr(st[id]) + '.', NPC[id].en + ' gets up from the table with ' + kr(st[id]) + '.')); (st.home = st.home || {})[id] = st[id]; st[id] = 0; }
    T.up = up.join(' ');
    S.pk.n = (S.pk.n || 0) + 1; T.hands++; if (S.pk.sess) S.pk.sess.hands = (S.pk.sess.hands || 0) + 1; keep(true); save();   // (one save at the end of a hand)
    try { if (typeof PUB3 !== 'undefined' && PUB3.isOpen()) PUB3.refresh(); } catch (e){}
  }

  // ---------- a hand ----------
  function deal(){
    clearTimeout(timer); if (T && T.want){ switchSrv(); return; } const st = pkS();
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
    if (H.done){ settle(); T.msg = result() + (T.up ? ' ' + T.up : ''); render(); if (T.want) timer = setTimeout(() => { if (T && T.on && T.want) switchSrv(); }, fast ? 30 : 2500); return; }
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
  function raiseTo(k){ const H = T.H, g = POKER.legal(H); return g ? raiseOf(g, H.curBet, k) : 0; }
  // the raise for a size (half the pot, the pot, all in) from what the seat may do (POKER.legal, or the server's pk_legal)
  function raiseOf(g, cur, k){
    if (k === 'all') return g.maxTo;
    const step = PK.BB / 2, want = cur + Math.round((k === 'pot' ? g.pot + g.call : (g.pot + g.call) / 2) / step) * step;
    return Math.max(g.minTo, Math.min(g.maxTo, want));
  }

  // ---------- sitting down and getting up ----------
  function open(){
    if (!el) build();
    if (!T) T = {on:false, H:null, stack:0, btn:-1, hands:0, size:'pot'};
    if (!T.on && S.pk && S.pk.sess) pkPending();   // (a sitting left open by a page closed in the middle: settled first)
    el.hidden = false; el.classList.toggle('flat', !(typeof PUB3 !== 'undefined' && PUB3.isOpen())); document.body.classList.add('in-pk');   // (the game's toasts go up over the table, not over the buttons)
    render(); srvLook();
  }
  function sit(b){
    if (why() || !T || T.on) return; b = b === 'all' ? Math.floor(cashNow() / PK.SB) * PK.SB : Math.min(+b || 0, cashNow());
    if (b < PK.MIN) return;
    pkS(); S.pk.sess = {buy:b, tbl:b, port:S.boat.port || ''};
    T.on = true; T.stack = b; T.hands = 0; T.last = {}; T.want = false; save();
    try { if (typeof PUB3 !== 'undefined' && PUB3.isOpen()) PUB3.sit(true, CHAIR.me); } catch (e){}
    hereTick(true);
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
    if (SV.on){ srvLeave(); return; }
    if (T && T.on) hereFree();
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
  // whether she holds cards in a hand still in play, here or at the database's table (the pub waits for it at closing time, ui/09b-pub.js)
  function inHand(){
    if (SV.on){ const v = SV.v; if (!v || !v.live || v.done || v.me == null) return false; const x = (v.seats || []).find(s => s.me); return !!(x && x.in && !(v.folded || [])[v.me]); }
    const H = T && T.on && T.H; if (!H || H.done) return false; const i = T.order.indexOf(ME); return i >= 0 && !H.folded[i];
  }

  // ---------- the table with other players, in the database (Puben 2 P4, steg 196) ----------
  // SV: on (she sits there), room (the pub's room, as the chat's), v (the table as the server last gave it, with the time it came),
  // table (the table seen before she sits: who plays there), busy (a call out), err (the last refusal in words)
  const SV = {on:false, room:'', v:null, at:0, table:null, busy:false, err:'', tm:0, look:0, here:0, hereBusy:false, size:'pot', dev:''};
  const room = () => { try { return typeof PUBSOC !== 'undefined' && PUBSOC.chatRoom ? PUBSOC.chatRoom() : ''; } catch (e){ return ''; } };
  const srvOk = () => typeof CLOUD !== 'undefined' && CLOUD.on && CLOUD.user && !(typeof isGuest === 'function' && isGuest()) && typeof cloudRpc === 'function' && !!room();
  // (other players at the table: at the database's table, or alone at their own and holding a chair there; kontrollen 05.12.2026: B,
  // who came after A sat down alone, sat down alone too, and the two never met)
  const signedIn = () => typeof CLOUD !== 'undefined' && CLOUD.on && CLOUD.user && typeof cloudRpc === 'function' && !!room();
  const srvOthers = () => SV.table ? (SV.table.seats || []).filter(x => (x.mode === 'table' || x.mode === 'local') && !x.me) : [];
  const srvPlayers = () => srvOthers().length > 0;
  // this browser's id (not the account's): the same device under two accounts is refused at the table
  function dev(){
    try { let d = localStorage.getItem('dsb_pkdev'); if (!d || !/^[A-Za-z0-9_-]{8,64}$/.test(d)){ d = Array.from(crypto.getRandomValues(new Uint8Array(14)), b => (b % 36).toString(36)).join(''); localStorage.setItem('dsb_pkdev', d); } return d; }
    catch (e){ return SV.dev || (SV.dev = 'm' + Math.random().toString(36).slice(2, 16).padEnd(12, '0')); }
  }
  // what the server said, in words
  function srvWhy(e){
    const m = String((e && e.message) || e || ''), w = (m.match(/(?:^|[\s"'])(cash|device|full|seated|guest|name|banned|not signed in|bad buy|not out)(?:$|[\s"',.])/) || [])[1] || '';
    if (/ 404$/.test(m)) return L('Bordet med andre spillere er ikke åpent ennå.', 'The table with other players is not open yet.');
    return ({cash:L('Du har ikke så mye på brukskontoen nå. Prøv igjen om litt.', 'You do not have that much in the current account just now. Try again in a moment.'),
      device:L('Noen spiller alt ved bordet fra denne enheten med en annen konto.', 'Someone is already playing at the table from this device with another account.'),
      full:L('Bordet er fullt.', 'The table is full.'), seated:L('Du sitter alt ved et annet kortbord.', 'You already sit at another card table.'),
      guest:L('Logg inn for å spille mot andre spillere.', 'Sign in to play against other players.'), name:L('Velg et spillernavn for å spille mot andre spillere.', 'Choose a player name to play against other players.'),
      banned:L('Kontoen din er stengt.', 'Your account is closed.'), 'not signed in':L('Logg inn for å spille mot andre spillere.', 'Sign in to play against other players.')})[w] || L('Det gikk ikke nå. Prøv igjen.', 'It did not work just now. Try again.');
  }
  const seatName = x => !x ? '' : x.npc ? L(NPC[NPCID[x.npc]].no, NPC[NPCID[x.npc]].en) : x.me ? L('Du', 'You') : (x.user || L('Spiller', 'Player'));
  // the table before she sits (who plays there), and again every 4 s while the table's screen is open and she does not sit there
  async function srvLook(){
    clearTimeout(SV.look); if (!signedIn() || SV.on || !el || el.hidden) return;   // (a guest looks too: she sees who plays)
    try { const v = await cloudRpc('pk_state', {room:room()}); if (v && !SV.on){ SV.table = v; if (v.me != null && (v.seats || []).some(x => x.me && x.mode === 'table')){ SV.on = true; SV.room = room(); srvView(v); srvPoll(); try { if (typeof PUB3 !== 'undefined' && PUB3.isOpen()) PUB3.sit(true, v.me); } catch (e){} } render(); } }
    catch (e){ SV.table = null; }
    if (!SV.on && el && !el.hidden) SV.look = setTimeout(srvLook, 4000);
  }
  function srvView(v){
    if (!v) return;
    // (one of the three gone from his chair with kroner in front of him: he got up, doubled or for a player; said once, as at her own table)
    const was = SV.v && SV.v.room === v.room ? SV.v.seats || [] : [];
    for (const x of was) if (x.npc && x.stack > 0 && !(v.seats || []).some(y => y.npc === x.npc)) toast(L(NPC[NPCID[x.npc]].no + ' reiser seg fra bordet med ' + kr(x.stack) + '.', NPC[NPCID[x.npc]].en + ' gets up from the table with ' + kr(x.stack) + '.'));
    SV.v = v; SV.at = Date.now();
    if (SV.on && (v.me == null || !(v.seats || []).some(x => x.me && x.mode === 'table'))){   // (the server stood her up: two moves missed)
      srvEnd(); msg('Puben', 'Du ble reist fra kortbordet fordi du ikke svarte. Det som lå foran deg, er på brukskontoen.', 'You were stood up from the card table because you did not answer. What was in front of you is in your current account.');
    }
  }
  function srvPoll(){
    clearTimeout(SV.tm); if (!SV.on) return;
    SV.tm = setTimeout(async () => {
      if (!SV.on) return;
      if (!SV.busy && !(typeof document !== 'undefined' && document.hidden)){
        try { srvView(await cloudRpc('pk_state', {room:SV.room})); render(); } catch (e){}
      }
      srvPoll();
    }, fast ? 200 : PK.POLL);
  }
  // sit down at the database's table with b kroner
  async function srvSit(b, tries){
    if (SV.busy || !srvOk()) return false; SV.busy = true; SV.err = ''; render();
    let ok = false;
    try {
      const r = await cloudRpc('pk_sit', {room:room(), buy:b, device:dev()});
      pkS(); S.pk.srv = {room:room()}; SV.on = true; SV.room = room(); SV.table = null; save(); srvView(r.view); ok = true;
      try { if (typeof PUB3 !== 'undefined' && PUB3.isOpen()) PUB3.sit(true, r.view.me); } catch (e){}
    } catch (e){ SV.err = srvWhy(e); if (/cash/.test(String(e && e.message)) && (tries || 0) < 1){ SV.busy = false; await new Promise(f => setTimeout(f, fast ? 50 : 5000)); return srvSit(b, 1); } }
    finally { SV.busy = false; }
    if (ok){ await pkLedger(true); srvPoll(); }
    render(); return ok;
  }
  async function srvAct(t, to){
    const v = SV.v; if (!SV.on || !v || SV.busy) return; SV.busy = true;
    try { srvView(await cloudRpc('pk_act', {room:SV.room, hand:v.hand, mv:t, to_kr:to == null ? null : Math.round(to)})); } catch (e){ SV.err = srvWhy(e); }
    finally { SV.busy = false; } render();
  }
  async function srvRebuy(kr){
    if (!SV.on || SV.busy) return; SV.busy = true;
    try { const r = await cloudRpc('pk_rebuy', {room:SV.room, kr}); srvView(r.view); } catch (e){ SV.err = srvWhy(e); }
    finally { SV.busy = false; } await pkLedger(true); render();
  }
  function srvEnd(){
    SV.on = false; clearTimeout(SV.tm); SV.v = null; if (S.pk) S.pk.srv = null; save(); pkLedger(true);
    if (el) el.hidden = true; document.body.classList.remove('in-pk');
    try { if (typeof PUB3 !== 'undefined') PUB3.sit(false); } catch (e){}
    try { if (typeof PUB3 !== 'undefined' && PUB3.isOpen()) PUB3.refresh(); } catch (e){}
  }
  async function srvLeave(){
    const r = SV.room; srvEnd();
    try { await cloudRpc('pk_leave', {room:r}); } catch (e){}
    await pkLedger(true);
  }
  // alone at the table in the game: the chair held at the database's table, and asked whether someone wants to play
  async function hereTick(now){
    if (!T || !T.on || SV.on || !srvOk() || SV.hereBusy) return;
    if (!now && Date.now() - SV.here < PK.HERE) return; SV.here = Date.now(); SV.hereBusy = true;
    try { const r = await cloudRpc('pk_here', {room:room(), device:dev()}), seats = (r && r.view && r.view.seats) || [], mine = seats.find(x => x.me);
      // (two alone at their own tables at once, neither at the database's: the one in the higher chair goes over, and the other is asked)
      const alone = seats.filter(x => x.mode === 'local' && !x.me), first = mine && alone.length && alone.every(x => x.seat < mine.seat);
      if (r && (r.want || first) && T && T.on && !T.want){ T.want = true; T.wantWho = (r.want ? seats.filter(x => x.mode === 'table') : alone).map(seatName); render(); if (T.H && T.H.done) switchSrv(); } }
    catch (e){} finally { SV.hereBusy = false; }
  }
  function hereFree(){ if (srvOk()) cloudRpc('pk_leave', {room:room()}).catch(() => {}); }
  // someone sat down at the database's table: her sitting here is settled as always, and she sits down there with what was in front of her
  async function switchSrv(){
    if (!T || !T.on || SV.busy || T.moving) return; T.moving = true; clearTimeout(timer);
    const stake = Math.floor(T.stack / PK.SB) * PK.SB, sess = S.pk && S.pk.sess;
    if (sess) payOut(sess);
    T.on = false; T.H = null; T.want = false; save(); if (typeof cloudSaveSoon === 'function') cloudSaveSoon(true);
    const b = stake >= PK.MIN ? stake : cashNow() >= PK.MIN ? PK.MIN : 0;
    T.msg = ''; render();
    if (b && await new Promise(f => setTimeout(f, fast ? 30 : 2500)).then(() => srvSit(b))){ T.moving = false; return; }
    T.moving = false; hereFree();
    try { if (typeof PUB3 !== 'undefined') PUB3.sit(false); } catch (e){}
    render();
  }
  // the ledger into the save, once each (S.pk.ld keeps the ids also when pk_done did not reach the server)
  // (asked at the start, and every 30 s for ten minutes after she sat at or left the table: not every player every half minute)
  const LG = {busy:false, at:0, off:0, started:false, until:0};
  async function pkLedger(force){
    if (typeof CLOUD === 'undefined' || !CLOUD.on || !CLOUD.user || typeof cloudRpc !== 'function' || LG.busy || Date.now() < LG.off) return;
    if (force || SV.on) LG.until = Date.now() + 600000;
    if (!force && LG.started && (Date.now() - LG.at < 30000 || Date.now() > LG.until)) return; LG.busy = true; LG.at = Date.now(); LG.started = true;
    try {
      const rows = await cloudRpc('pk_pending', {}); if (!Array.isArray(rows) || !rows.length) return;
      pkS(); const D = S.pk.ld || (S.pk.ld = []), ids = [];
      for (const r of rows){
        if (!r || r.id == null) continue; ids.push(r.id); if (D.includes(r.id)) continue;
        const k = Math.round(+r.kr || 0), d = r.data || {};
        if (r.kind === 'buy') book('land', k, 'Poker på puben: til bordet', 'Poker at the pub: to the table');
        else if (r.kind === 'out'){ const back = Math.min(k, Math.max(0, Math.round(+d.buy || 0))), win = k - back;
          if (back > 0) book('land', back, 'Poker på puben: fra bordet', 'Poker at the pub: from the table'); if (win > 0) book('annet', win, 'Poker på puben', 'Poker at the pub');
          const net = k - Math.round(+d.buy || 0); S.pk.net = (S.pk.net || 0) + net;
          msg('Puben', 'Du gikk fra kortbordet ' + (net >= 0 ? 'med ' + kr(net) + ' i pluss' : 'med ' + kr(-net) + ' i minus') + ' etter ' + (d.hands || 0) + ((d.hands || 0) === 1 ? ' hånd.' : ' hender.'),
            'You left the card table ' + (net >= 0 ? kr(net) + ' up' : kr(-net) + ' down') + ' after ' + (d.hands || 0) + ((d.hands || 0) === 1 ? ' hand.' : ' hands.')); }
        D.push(r.id);
      }
      if (D.length > 80) D.splice(0, D.length - 80);
      // (done before the save goes up: the cash check counts a buy-in done since the save before back on the rise, so the save that
      // carries the fall must come after it)
      save(); try { await cloudRpc('pk_done', {ids}); } catch (e){}
      if (typeof cloudSaveSoon === 'function') cloudSaveSoon(true); if (typeof renderHud === 'function') renderHud();
    } catch (e){ if (/ 404$/.test(String(e && e.message))) LG.off = Date.now() + 600000; }
    finally { LG.busy = false; }
  }
  // (at the start: the ledger in, and a seat left at the database's table by a page closed in the middle given up)
  if (typeof setInterval === 'function') setInterval(() => { try {
    if (typeof S === 'undefined' || !S || typeof book !== 'function') return;
    pkLedger(false); if (T && T.on) hereTick(false);
    if (S.pk && S.pk.srv && !SV.on && typeof CLOUD !== 'undefined' && CLOUD.on && CLOUD.user){ const r = S.pk.srv.room; S.pk.srv = null; save(); cloudRpc('pk_leave', {room:r}).then(() => pkLedger(true)).catch(() => {}); }
  } catch (e){} }, 1000);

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
    const say = won ? L('vinner ', 'wins ') + kr(H.won[k]) + (H.show ? ', ' + clsName(H.score[k]).toLowerCase() : '') : !inH && id !== ME && st[id] <= 0 ? (st.home && st.home[id] ? L('gått for i kveld', 'gone for tonight') : L('tom for i kveld', 'out for tonight')) : inH && H.folded[k] ? L('kastet', 'folded') : q ? L(SAY[q.t][0], SAY[q.t][1]) + (q.t === 'raise' || q.t === 'bet' || q.t === 'call' || q.t === 'sb' || q.t === 'bb' ? ' ' + kr(q.x) : '') : '';
    const show = inH && H.done && H.show && !H.folded[k] && id !== ME ? '<span class="pk-hc">' + H.holes[k].map(c => cardHtml(c)).join('') + '</span>' : '';
    return '<div class="pk-tag' + (turn ? ' turn' : '') + (won ? ' won' : '') + (inH && H.dealer === k ? ' btn' : '') + '" data-id="' + id + '"><b>' + esc(nameOf(id)) + (inH && H.dealer === k ? ' <em>D</em>' : '') + '</b><small>' + esc(kr(stack)) + '</small>' + (say ? '<i>' + esc(say) + '</i>' : '') + show + '</div>';
  }
  function render(){
    if (!el || el.hidden) return; const b = el.querySelector('.pk-bot'), top = el.querySelector('.pk-top');
    if (SV.on && SV.v){ renderSrv(b, top); return; }
    if (!T.on){
      const w = why(), cash = cashNow(), st = pkS(), pl = srvOthers().map(seatName), may = srvOk();
      top.innerHTML = '';
      b.innerHTML = '<div class="pk-hd"><b>' + L('Kortbordet', 'The card table') + '</b><button data-k="x" class="pk-x" aria-label="' + L('Lukk', 'Close') + '">✕</button></div>' +
        (pl.length ? '<p>' + esc(L('Ved bordet spiller ' + pl.join(' og ') + ' Texas hold\'em om kronene' + (SV.table.seats.some(x => x.npc) ? ', med folk fra bygda på de ledige stolene' : '') + '. Blindene er ' + kr(PK.SB) + ' og ' + kr(PK.BB) + '. ' + (may ? 'Du setter deg sammen med dem.' : 'Logg inn med et spillernavn for å spille mot dem. Du kan spille mot Alf, Kåre og Ottar ved ditt eget bord.'),
            pl.join(' and ') + ' play' + (pl.length === 1 ? 's' : '') + ' Texas hold\'em for money at the table' + (SV.table.seats.some(x => x.npc) ? ', with people from the village in the free chairs' : '') + '. The blinds are ' + kr(PK.SB) + ' and ' + kr(PK.BB) + '. ' + (may ? 'You sit down with them.' : 'Sign in with a player name to play them. You can play Alf, Kåre and Ottar at a table of your own.'))) + '</p>'
          : '<p>' + esc(L('Alf, Kåre og Ottar spiller Texas hold\'em om kronene. Blindene er ' + kr(PK.SB) + ' og ' + kr(PK.BB) + '. ' + (st.alf === 'los' ? 'Alf har fått et par øl og spiller løst i kveld.' : 'Alf spiller forsiktig, som han pleier.') + ' Kåre kaster aldri. Ottar kaster mye, men høyner hardt når han har noe.',
          'Alf, Kåre and Ottar play Texas hold\'em for money. The blinds are ' + kr(PK.SB) + ' and ' + kr(PK.BB) + '. ' + (st.alf === 'los' ? 'Alf has had a couple of beers and plays loose tonight.' : 'Alf plays carefully, as he always does.') + ' Kåre never folds. Ottar folds a lot, but raises hard when he has something.')) + '</p>') +
        (SV.err ? '<p class="pk-why">' + esc(SV.err) + '</p>' : '') +
        (SV.busy || (T && T.moving) ? '<p class="pk-sub">' + esc(L('Setter deg ved bordet …', 'Sitting down at the table …')) + '</p>' :
         w ? '<p class="pk-why">' + esc(w) + '</p>' : '<p class="pk-sub">' + esc(L('Hvor mye tar du med til bordet? Du har ' + kr(cash) + '.', 'How much do you bring to the table? You have ' + kr(cash) + '.')) + '</p><div class="pk-row">' +
          PK.BUY.filter(v => v <= cash).map(v => '<button data-k="sit:' + v + '">' + esc(kr(v)) + '</button>').join('') + '<button data-k="sit:all" class="pri">' + esc(L('Alt', 'All') + ' · ' + kr(Math.floor(cash / PK.SB) * PK.SB)) + '</button></div>');
      return;
    }
    const H = T.H, me = H ? T.order.indexOf(ME) : -1;
    top.innerHTML = '<div class="pk-tags">' + tag('cards0') + tag('cards2') + tag('cards1') + '</div><div class="pk-pot">' + (H ? '<small>' + L('Pott', 'Pot') + '</small><b>' + esc(kr(H.total.reduce((a, c) => a + c, 0))) + '</b>' : '') +
      (H ? '<div class="pk-board">' + [0, 1, 2, 3, 4].map(k => H.board[k] != null ? cardHtml(H.board[k]) : '<span class="pk-c none"></span>').join('') + '</div>' : '') + '</div>' +
      (T.want ? '<p class="pk-note">' + esc(L((T.wantWho && T.wantWho.length ? T.wantWho.join(' og ') : 'En spiller') + ' vil spille. Etter denne hånda flytter du til bordet med spillerne.', (T.wantWho && T.wantWho.length ? T.wantWho.join(' and ') : 'A player') + ' wants to play. After this hand you move to the table with the players.')) + '</p>' : '');
    if (!H){
      const st = pkS(), gone = st.cards0 <= 0 && st.cards1 <= 0 && st.cards2 <= 0, cash = cashNow() - (S.pk.sess ? S.pk.sess.buy : 0);   // (what is not at the table already)
      b.innerHTML = '<div class="pk-hd"><b>' + esc(T.stack > 0 ? L('Bordet er tomt', 'The table is empty') : L('Du er tom', 'You are out')) + '</b></div><p class="pk-msg">' + esc(T.msg || '') + '</p><p>' +
        esc(gone ? L('Alf, Kåre og Ottar er ferdige ved kortbordet for i kveld.', 'Alf, Kåre and Ottar are done at the card table for tonight.') : T.stack > 0 ? L('Det er ingen igjen å spille mot.', 'There is no one left to play.') : cash >= PK.MIN ? L('Vil du ta mer med til bordet? Du har ' + kr(cash) + ' til.', 'Bring more to the table? You have ' + kr(cash) + ' more.') : L('Du har ikke mer penger å ta med til bordet.', 'You have no more money to bring to the table.')) + '</p>' +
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
  // ---------- the database's table on the screen: the others round it from her left, the pot and the board, her cards and the buttons ----------
  const tagBox = (name, stack, say, turn, won, btn, show, id) => '<div class="pk-tag' + (turn ? ' turn' : '') + (won ? ' won' : '') + (btn ? ' btn' : '') + '" data-id="' + esc(id) + '"><b>' + esc(name) + (btn ? ' <em>D</em>' : '') + '</b>' +
    (stack ? '<small>' + esc(stack) + '</small>' : '') + (say ? '<i>' + esc(say) + '</i>' : '') + (show || '') + '</div>';
  const sizeRow = sel => '<div class="pk-size"><span>' + L('Høyn med', 'Raise by') + '</span>' + [['half', L('½ pott', '½ pot')], ['pot', L('Pott', 'Pot')], ['all', L('Alt inn', 'All in')]].map(([k, t]) => '<button data-k="size:' + k + '"' + (sel === k ? ' class="on"' : '') + '>' + t + '</button>').join('') + '</div>';
  function srvResult(v){
    const by = {}; (v.seats || []).forEach(x => { by[x.seat] = x; }); const out = [];
    for (const p of v.pots || []){
      if (p.refund) continue; const ws = p.win.map(i => by[i]), nm = ws.map(x => x ? seatName(x) : L('en som gikk', 'one who left'));
      const how = v.score ? ' ' + L('med', 'with') + ' ' + clsName(v.score[p.win[0]]).toLowerCase() : '';
      out.push(nm.length > 1 ? L(nm.join(' og ') + ' deler ' + kr(p.amt) + how + '.', nm.join(' and ') + ' split ' + kr(p.amt) + how + '.')
        : ws[0] && ws[0].me ? L('Du vinner ' + kr(p.amt) + how + '.', 'You win ' + kr(p.amt) + how + '.') : L(nm[0] + ' vinner ' + kr(p.amt) + how + '.', nm[0] + ' wins ' + kr(p.amt) + how + '.'));
    }
    return out.join(' ');
  }
  function renderSrv(b, top){
    const v = SV.v, me = v.me, seats = v.seats || [], by = {}; seats.forEach(x => { by[x.seat] = x; });
    const meS = by[me] || {stack:0}, inHand = !!meS.in, left = v.left == null ? null : Math.max(0, v.left - Math.floor((Date.now() - SV.at) / 1000));
    const last = {}; for (const q of v.log || []) last[q.i] = q;
    const tagOf = x => {
      const i = x.seat, inH = x.in, turn = inH && v.live && !v.done && v.toAct === i, won = inH && v.done && v.won && v.won[i] - v.total[i] > 0, q = last[i];
      const say = x.mode === 'local' ? (x.want ? L('kommer etter hånda si', 'coming after this hand') : L('spiller alene', 'playing alone'))
        : won ? L('vinner ', 'wins ') + kr(v.won[i]) + (v.score ? ', ' + clsName(v.score[i]).toLowerCase() : '') : inH && v.folded[i] ? L('kastet', 'folded')
        : !inH && v.live ? L('med fra neste hånd', 'in from the next hand') : q && (q.s === v.street || q.t === 'allin' || q.t === 'sb' || q.t === 'bb') && SAY[q.t] ? L(SAY[q.t][0], SAY[q.t][1]) + (['raise', 'bet', 'call', 'sb', 'bb'].includes(q.t) ? ' ' + kr(q.x) : '') : '';
      const sh = v.done && v.shown && v.shown[i] ? '<span class="pk-hc">' + v.shown[i].map(c => cardHtml(c)).join('') + '</span>' : '';
      return tagBox(seatName(x), x.mode === 'local' ? '' : kr(x.stack), say + (turn && left != null && !x.npc ? ' · ' + left + ' s' : ''), turn, won, inH && v.dealer === i, sh, x.npc ? NPCID[x.npc] : 'p' + i);
    };
    const pot = v.live ? (v.total || []).reduce((a, c) => a + c, 0) : 0;
    top.innerHTML = '<div class="pk-tags">' + [1, 2, 3].map(k => by[(me + k) % 4]).filter(Boolean).map(tagOf).join('') + '</div><div class="pk-pot">' + (v.live ? '<small>' + L('Pott', 'Pot') + '</small><b>' + esc(kr(pot)) + '</b><div class="pk-board">' +
      [0, 1, 2, 3, 4].map(k => v.board[k] != null ? cardHtml(v.board[k]) : '<span class="pk-c none"></span>').join('') + '</div>' : '') + '</div>';
    const err = SV.err ? '<p class="pk-why">' + esc(SV.err) + '</p>' : '';
    if (!inHand){
      const waitLocal = seats.filter(x => x.mode === 'local' && x.want).map(seatName), cash = cashNow(), out = meS.stack <= 0;
      b.innerHTML = '<div class="pk-hd"><b>' + esc(L('Bordet med spillerne', 'The table with players')) + '</b><button data-k="up" class="pk-x">' + L('Reis deg', 'Get up') + '</button></div>' + err +
        '<p>' + esc(out ? (cash >= PK.MIN ? L('Du er tom. Vil du ta mer med til bordet? Du har ' + kr(cash) + '.', 'You are out. Bring more to the table? You have ' + kr(cash) + '.') : L('Du er tom og har ikke mer penger å ta med til bordet.', 'You are out and have no more money to bring.'))
          : waitLocal.length ? L('Venter på ' + waitLocal.join(' og ') + ', som spiller ferdig hånda si.', 'Waiting for ' + waitLocal.join(' and ') + ' to finish the hand.')
          : v.live ? L('Du er med fra neste hånd.', 'You are in from the next hand.') : L('Neste hånd begynner straks.', 'The next hand starts in a moment.')) + '</p>' +
        (out && cash >= PK.MIN ? '<div class="pk-row">' + PK.BUY.filter(x => x <= cash).map(x => '<button data-k="re:' + x + '">' + esc(kr(x)) + '</button>').join('') + '</div>' : '') +
        '<p class="pk-sub">' + esc(L('Foran deg: ', 'In front of you: ') + kr(meS.stack)) + '</p>';
      return;
    }
    const mine = v.mine || [], turn = v.live && !v.done && v.toAct === me, g = turn ? v.legal : null;
    const hn = mine.length < 2 ? '' : v.board.length >= 3 ? clsName(POKER.eval7(mine.concat(v.board))) : (mine[0] >> 2) === (mine[1] >> 2) ? L('Par på hånda', 'A pair in hand') : L('Høyt kort', 'High card');
    let acts;
    if (v.done) acts = '<p class="pk-msg">' + esc(srvResult(v)) + '</p><div class="pk-act wait"><span>' + esc(L('Neste hånd om litt …', 'Next hand in a moment …')) + '</span></div>';
    else if (turn && g){
      const answer = seats.some(x => x.in && x.seat !== me && !v.folded[x.seat] && !v.allin[x.seat]), rt = g.canRaise && answer ? raiseOf(g, v.curBet, SV.size) : 0, canR = rt > v.curBet;
      acts = (canR ? sizeRow(SV.size) : '') + '<div class="pk-act"><button data-k="fold" class="bad"' + (g.canCheck ? ' disabled' : '') + '>' + L('Kast', 'Fold') + '</button>' +
        (g.canCheck ? '<button data-k="check">' + L('Sjekk', 'Check') + '</button>' : '<button data-k="call">' + (g.call >= v.stacks[me] ? L('Syn, alt inn', 'Call, all in') : L('Syn', 'Call')) + ' <small>' + esc(kr(g.call)) + '</small></button>') +
        (canR ? '<button data-k="raise" class="pri">' + (rt >= g.maxTo ? L('Alt inn', 'All in') : v.curBet ? L('Høyn til', 'Raise to') : L('By', 'Bet')) + ' <small>' + esc(kr(rt)) + '</small></button>' : '') + '</div>' +
        (left != null ? '<p class="pk-clock">' + esc(L('Din tur: ' + left + ' s igjen', 'Your turn: ' + left + ' s left')) + '</p>' : '');
    } else { const who = by[v.toAct]; acts = '<div class="pk-act wait"><span>' + esc(who ? L(seatName(who) + ' tenker …', seatName(who) + ' is thinking …') : '') + '</span></div>'; }
    b.innerHTML = '<div class="pk-me"><span class="pk-mine">' + mine.map(c => cardHtml(c, true)).join('') + '</span><div class="pk-info"><b>' + esc(hn) + '</b><small>' + esc(L('Foran deg: ', 'In front of you: ') + kr(v.stacks[me])) + (v.dealer === me ? ' · <em>D</em>' : '') + '</small></div>' +
      '<button data-k="up" class="pk-x" aria-label="' + L('Reis deg', 'Get up') + '">' + L('Reis deg', 'Get up') + '</button></div>' + err + acts;
  }
  function build(){
    el = document.createElement('div'); el.id = 'pk'; el.hidden = true;
    el.innerHTML = '<div class="pk-top"></div><div class="pk-bot"></div>';
    (document.getElementById('mapwrap') || document.body).appendChild(el);
    el.addEventListener('click', e => {
      const b = e.target.closest('[data-k]'); if (!b || b.disabled) return; const k = b.dataset.k;
      if (k === 'x'){ leave(); return; }
      if (k === 'up'){ leave(); return; }
      if (SV.on){
        if (k.startsWith('re:')){ srvRebuy(+k.slice(3)); return; }
        if (k.startsWith('size:')){ SV.size = k.slice(5); render(); return; }
        const v = SV.v, g = v && v.legal;
        if (k === 'fold' || k === 'check' || k === 'call') srvAct(k); else if (k === 'raise' && g) srvAct('raise', raiseOf(g, v.curBet, SV.size));
        return;
      }
      if (k.startsWith('sit:')){ if (srvPlayers() && srvOk()){ const c = cashNow(), v = k.slice(4) === 'all' ? Math.floor(c / PK.SB) * PK.SB : Math.min(+k.slice(4) || 0, c); if (v >= PK.MIN) srvSit(v); } else sit(k.slice(4)); return; }
      if (k.startsWith('re:')){ rebuy(k.slice(3)); return; }
      if (k === 'next'){ if (!pubOpen(H_())) leave(); else deal(); return; }   // (after closing time no new hand: the last one is played out)
      if (k.startsWith('size:')){ T.size = k.slice(5); render(); return; }
      if (k === 'fold' || k === 'check' || k === 'call') play(k);
      else if (k === 'raise') play('raise', raiseTo(T.size));
    });
  }
  // what the pub's canvas draws on the table (ui/09b-pub.js): the board, and the hands face down, the others' face up at the showdown
  // (hands by chair, 0-3, and her own chair: me)
  function view(){
    if (SV.on && SV.v){ const v = SV.v; if (!v.live) return {board:[], hands:{}, me:v.me}; const hands = {};
      (v.seats || []).forEach(x => { if (!x.in || v.folded[x.seat]) return; hands[x.seat] = x.me ? [-1, -1] : v.done && v.shown && v.shown[x.seat] ? v.shown[x.seat].slice() : [-1, -1]; });
      return {board:v.board.slice(), hands, me:v.me}; }
    if (!T || !T.on || !T.H) return null; const H = T.H, hands = {};
    T.order.forEach((id, k) => { if (H.folded[k]) return; hands[CHAIR[id]] = id !== ME && H.done && H.show ? H.holes[k].slice() : [-1, -1]; });
    return {board:H.board.slice(), hands, me:CHAIR.me};
  }
  // who sits in each chair, for the pub's figures (ui/09b-pub.js): {npc: 'cards0' …} | {from, user, me} | null; null when she does not sit
  function chairs(){
    if (SV.on && SV.v){ const out = [null, null, null, null]; for (const x of SV.v.seats || []) out[x.seat] = x.npc ? {npc:NPCID[x.npc]} : {from:x.from, user:x.user || '', me:!!x.me}; return out; }
    if (T && T.on) return [{npc:'cards0'}, {me:true}, {npc:'cards1'}, {npc:'cards2'}];
    // (looking on with the table open: the players at the database's table in their chairs, and the bygd's three where they sit there)
    if (SV.table && (SV.table.seats || []).some(x => x.mode === 'table') && el && !el.hidden){ const out = [null, null, null, null];
      for (const x of SV.table.seats || []) out[x.seat] = x.npc ? {npc:NPCID[x.npc]} : {from:x.from, user:x.user || '', me:false}; return out; }
    return null;
  }
  return {open, leave, sit, rebuy, pending:pkPending, send:pkSend, isOn, inHand, view, chairs, get seated(){ return !!(T && T.on) || SV.on; }, why, PK, play, raiseTo, raiseOf, fast(v){ fast = !!v; },
    ledger:pkLedger, here:hereTick, get srv(){ return {on:SV.on, room:SV.room, v:SV.v ? JSON.parse(JSON.stringify(SV.v)) : null, table:SV.table, err:SV.err, busy:SV.busy, want:!!(T && T.want), moving:!!(T && T.moving)}; },
    get state(){ if (!T) return null; const H = T.H; return {on:T.on, stack:T.stack, net:sessNet(), sess:S.pk && S.pk.sess ? Object.assign({}, S.pk.sess) : null, hands:T.hands, order:T.order ? T.order.slice() : [], turn:H && !H.done ? T.order[H.toAct] : null, dealer:H ? H.dealer : null, done:H ? H.done : null,
      street:H ? H.street : null, board:H ? H.board.slice() : [], holes:H ? H.holes.map(h => h.slice()) : [], stacks:H ? H.stacks.slice() : [], total:H ? H.total.slice() : [], won:H ? H.won.slice() : [],
      folded:H ? H.folded.slice() : [], score:H ? H.score.slice() : [], show:H ? H.show : false, pots:H && H.pots ? H.pots.map(p => ({amt:p.amt, win:p.win.slice(), refund:!!p.refund})) : [], legal:H && !H.done ? POKER.legal(H) : null, msg:T.msg, pk:S.pk ? JSON.parse(JSON.stringify(S.pk)) : null}; },
    next(){ if (T && T.on) deal(); }};
})();
