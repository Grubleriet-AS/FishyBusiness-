// The rescue service's membership is paid by the game year (Jonas 15.12.2026, steg 245: «Ta betalt hvert år»; core/06-services.js
// memberTick): renewed at the year's first midnight when the money is there, lapsed with a message when it is not; a save from before
// (no year) counts as paid for the year it is in. Seen red before memberTick was there (memberTick is not a function).
export default function (t){
  const K = t.K;
  t.ok(typeof K.memberTick === 'function', 'kjernen har memberTick');
  if (typeof K.memberTick !== 'function') return;
  const S0 = K.newState(); K.set('S', S0);
  const H = (y, d) => K.hOfDoy(y, d || 0);
  // a save from before: a member with no year counts as paid for the year it is in, and nothing is taken
  S0.member = true; S0.cash = 100000; delete S0.memberY;
  K.memberTick(H(2026, 40)); t.eq([S0.member, S0.memberY, S0.cash], [true, 2026, 100000], 'en lagring uten år regnes som betalt for året den står i');
  K.memberTick(H(2026, 300)); t.eq([S0.member, S0.memberY, S0.cash], [true, 2026, 100000], 'samme år: ingenting skjer');
  // the new year: renewed, the price taken once, a message
  const n0 = S0.msgs.length;
  K.memberTick(H(2027, 0)); t.eq([S0.member, S0.memberY, S0.cash], [true, 2027, 100000 - K.PRICE.member], 'nyttår: fornyet, prisen trukket én gang');
  t.ok(S0.msgs.length === n0 + 1 && /fornyet for 2027/.test(S0.msgs[S0.msgs.length - 1].no) && /renewed for 2027/.test(S0.msgs[S0.msgs.length - 1].en), 'og en melding på begge språk', S0.msgs[S0.msgs.length - 1]);
  K.memberTick(H(2027, 1)); t.eq(S0.cash, 100000 - K.PRICE.member, 'ikke trukket to ganger samme år');
  // the next new year without the money: lapsed, nothing taken, a message
  S0.cash = 10; t.ok(K.spendable() < K.PRICE.member, 'uten kassekreditt: for lite å fornye med', K.spendable());
  K.memberTick(H(2028, 0)); t.eq([S0.member, S0.memberY, S0.cash], [false, null, 10], 'uten penger: medlemskapet går ut, ingenting trekkes');
  t.ok(/gikk ut ved nyttår/.test(S0.msgs[S0.msgs.length - 1].no), 'og spilleren får vite det', S0.msgs[S0.msgs.length - 1].no);
  // not a member: nothing at all
  const c = S0.cash, m = S0.msgs.length; K.memberTick(H(2029, 0)); t.eq([S0.member, S0.cash, S0.msgs.length], [false, c, m], 'ikke medlem: ingenting skjer');
}
