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
  capBinds(t, cap, price);
  S.loan = null;
  moneyAddsUp(t);
}

// (added 18.12.2026 after a bug put in on purpose was not caught: without the cap in ownMin, «the least» fell back to «all» quietly and the
// check above was still green) the cap binds here: the least is more than the equity, the choice is used, not dropped back to «all», and
// all debt after the purchase is 80 % of the fleet with the new boat
function capBinds(t, cap, price){
  const K = t.K, S = K.get('S'), fleetCap = (K.vesselValue(S.fleet[0]) + price) * 0.8, debt = S.loan.bal + cap.loanNeed;
  t.ok(cap.ok && cap.ownMin > cap.eqNeed + 1000, 'gjeldstaket binder: det minste er mer enn egenkapitalen (' + Math.round(cap.ownMin) + ' mot ' + Math.round(cap.eqNeed) + ')');
  t.ok(Math.round(cap.own) === Math.round(cap.ownMin) && cap.own < cap.ownMax - 1000, 'gjeldstaket: «minst» gir det minste, ikke stille «alt» (own ' + Math.round(cap.own) + ', spennet ' + Math.round(cap.ownMin) + '–' + Math.round(cap.ownMax) + ')');
  t.ok(Math.abs(debt - fleetCap) <= 1, 'gjeldstaket: all gjeld etter kjøpet er akkurat 80 % av flåten (' + Math.round(debt) + ' mot ' + Math.round(fleetCap) + ')');
}

// The money adds up whatever is picked (Jonas 18.12.2026: «sikker på at alt av økonomi … stemmer»): a real purchase through finance(),
// with a trade-in that pays off an old loan and with Kystfondet's top-up, at the least, half way and all. The company's money (account
// and savings less all loans) after the purchase is the same for every pick, and equal to before less what the boat cost; the loans stay
// within 80 % of the price (and Kystfondet's 15 %), and nothing is refused.
function moneyAddsUp(t){
  const K = t.K, run = (pick, ti, inn, oldLoan) => {
    const S = K.newState(); K.set('S', S); S.boat.type = 'sjark'; K.applyVessel(); S.cur = S.cur || 'v1'; S.fleet = [{id:S.cur}]; S.sales = [{}, {}, {}]; S.loanIN = null;
    S.loan = oldLoan ? {bal:oldLoan, rate:0.069, pay:2000, next:S.t + 1e5} : null; S.cash = 900000; K.bankS().spare = 2600000;
    const price = 8000000, x = K.deal(price, ti, inn, pick), before = S.cash + K.bankS().spare - K.debt();
    if (!x.ok) return {ok:false, why:x.why};
    K.finance(x, 180);
    const after = S.cash + K.bankS().spare - K.debt();
    return {ok:true, own:x.own, after, before, cost:x.cost, payoff:x.payoff, bankL:x.bankL, inL:x.inL, cash:S.cash, spare:K.bankS().spare, price};
  };
  for (const [ti, inn, old, what] of [[0, false, 0, 'uten innbytte'], [600000, false, 400000, 'innbytte som innfrir et gammelt lån'], [0, true, 0, 'med Kystfondet'], [600000, true, 250000, 'innbytte og Kystfondet']]){
    const R = [0, 0.5, 1].map(p => run(p, ti, inn, old));
    t.ok(R.every(r => r.ok), what + ': alle tre valgene går (' + R.map(r => r.why || 'ok').join(', ') + ')');
    if (!R.every(r => r.ok)) continue;
    // the trade-in's money: ti pays off the old loan (payoff) and the rest goes into the price (cost = price - tiNet); the hull leaves the
    // fleet in switchVessel, not here, so the sum is the money and the loans only: before - cost + payoff (the debt paid off by the trade-in)
    t.ok(R.every(r => Math.abs(r.after - (r.before - r.cost + r.payoff)) <= 2), what + ': pengene minus gjelda etter kjøpet = før − mellomlegget + det innbyttet innfridde, for alle valg (' + R.map(r => Math.round(r.after)).join(' / ') + ')');
    t.ok(Math.abs(R[0].after - R[2].after) <= 2 && Math.abs(R[1].after - R[2].after) <= 2, what + ': rederiets penger er like uansett valg');
    t.ok(R[0].own < R[1].own && R[1].own < R[2].own, what + ': minst < halvparten < alt (' + R.map(r => Math.round(r.own)).join(' < ') + ')');
    t.ok(R.every(r => r.bankL <= r.price * 0.8 + 1 && r.inL <= (inn ? r.price * K.INN : 0) + 1), what + ': lånene innenfor 80 % og Kystfondets 15 %');
    t.ok(R.every(r => r.cash >= -1 && r.spare >= -1), what + ': ingen konto i minus');
  }
}
