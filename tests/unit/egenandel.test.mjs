// The share of one's own money in a boat purchase is the buyer's choice (Discord 18.12.2026, code-: «Bør rettes opp i at man selv kan
// bestemme egenandel»; the purchase emptied the savings). deal(price, ti, inn, pick): pick 1 is all one has (as before), 0 the least the
// bank asks, and the choice never makes the bank say no.
export default function (t){
  const K = t.K;
  const S = K.newState(); K.set('S', S); S.boat.type = 'sjark'; K.applyVessel(); S.cur = S.cur || 'v1'; S.fleet = [{id:S.cur}]; S.sales = [{}, {}, {}]; S.loan = null; S.loanIN = null;
  const price = 2000000, at = (cash, spare, pick) => { S.cash = cash; K.bankS().spare = spare; return K.deal(price, 0, false, pick); };
  // 300 000 kr in the account and 1 200 000 kr in savings: the bank asks 400 000 kr
  const all = at(300000, 1200000), min = at(300000, 1200000, 0), half = at(300000, 1200000, 0.5);
  t.eq(Math.round(all.loanNeed), 505000, 'alt jeg kan (standard): som før, alt utenom 5 000 kr går med');
  t.ok(min.ok && Math.round(min.own) === 400000 && Math.round(min.loanNeed) === 1600000, 'minst mulig: egenkapitalen banken krever, resten lån');
  t.ok(half.ok && half.own > min.own && half.own < all.own, 'halvparten ligger mellom');
  t.ok(Math.round(min.ownMin) === 400000 && Math.round(min.ownMax) === 1495000, 'spennet spilleren kan velge i');
  // enough to pay it all: the choice can still take a loan
  const rich = at(3000000, 0, 0);
  t.ok(rich.ok && Math.round(rich.loanNeed) === 1600000, 'nok til alt: minst mulig låner likevel 80 %');
  t.eq(at(3000000, 0).loanNeed, 0, 'nok til alt, standard: ingen lån');
  // fewer than three landing notes: no loan by choice, the purchase goes as before
  S.sales = [{}];
  const nn = at(3000000, 0, 0);
  t.ok(nn.ok && nn.loanNeed === 0 && nn.ownMin === nn.ownMax, 'uten tre sluttsedler: ingen valg, ingen lån');
  S.sales = [{}, {}, {}];
  // the debt cap: the least one may pay keeps all debt within 80 % of the fleet
  S.loan = {bal:1500000, rate:0.069, pay:1, next:0};
  const cap = at(300000, 1200000, 0);
  t.ok(cap.ok && cap.own >= cap.eqNeed, 'gjeldstaket: minst mulig holdes innenfor, kjøpet sier fortsatt ja (own ' + Math.round(cap.own) + ')');
  S.loan = null;
}
