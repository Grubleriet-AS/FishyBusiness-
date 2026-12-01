// The company's worth at book value (01.12.2026, Jonas: «Bokført verdi»; core/03-simulation.js companyWorth): the leaderboard's
// «Selskapsverdi», the profile and the balance in Bank → Regnskap. A boat bought on the bank's 80 % does not put it below zero (before,
// the fleet counted 70 % of the price, and 69 of 447 players stood below zero); the rights count at the valuation, the free ones too;
// the tax account does not count; the book value falls 14 % a year with the books.
export default function (t){
  const K = t.K, {newState, ensureFleet, vget, HJ, licExtra, licValue, yearH, saldoOf, companyWorth, vesselValue, VESSELS, TAX, bankS} = K;
  const S = newState(); K.set('S', S); ensureFleet(); S.me = S.cur;
  const v = S.fleet[0], type = 'kyst15', price = VESSELS[type].price; vget(v, 'boat').type = type; if (S.saldo) delete S.saldo[v.id];
  // a boat bought with 20 % of her own and the bank's 80 %
  S.cash = 50000; S.loanIN = null; S.loan = {bal:Math.round(price * 0.8), rate:0.069, pay:1, next:0}; bankS().spare = 0; bankS().skatt = 0;
  const W = companyWorth();
  t.eq(W.boats, Math.round(price * TAX.depF), 'en ny båt står til kjøpsprisen, som i regnskapet (saldoOf)');
  t.eq(W.worth, Math.round(price * 0.2) + 50000, 'kjøpt på lån: verdien er egenkapitalen og kontoen, ' + W.worth + ' kr');
  t.ok(W.worth > 0 && Math.round(vesselValue(v) + S.cash - S.loan.bal) < 0, 'over null, der 70 % av prisen ga under null (' + Math.round(vesselValue(v) + S.cash - S.loan.bal) + ' kr)');
  // the savings count, the tax account not
  bankS().spare = 100000; bankS().skatt = 70000; t.eq(companyWorth().worth, W.worth + 100000, 'sparekontoen teller, skattekontoen ikke');
  bankS().spare = 0; bankS().skatt = 0;
  // a right on the boat at the valuation, with its structure quotas; a free right too
  const y = yearH(S.t / 60), l = {id:'h14', hl:HJ.h14.hl, since:y, landY:y, st:[{id:'h14', kf:HJ.h14.kf * 0.9, from:y, until:y + 20}]}; licExtra(l); vget(v, 'lic') ? Object.assign(vget(v, 'lic'), l) : (S.cur === v.id ? (S.lic = l) : (v.lic = l));
  const lv = licValue(vget(v, 'lic')); t.ok(lv > 0, 'hjemmelen har en takst');
  t.eq(companyWorth().rights, lv, 'kvoteretten teller med full takst og strukturkvoten');
  S.licFree = [{id:'h9', flen:0, st:[], H0:0, until:1e9}]; t.eq(companyWorth().rights, lv + licValue({id:'h9'}), 'en hjemmel uten båt teller også');
  S.licFree = []; if (S.cur === v.id) S.lic = null; else v.lic = null;
  // a year on, the book value is 14 % less, as the books
  S.saldo[v.id] = Math.round(saldoOf(v) * (1 - TAX.dep)); t.eq(companyWorth().boats, Math.round(Math.round(price * TAX.depF) * (1 - TAX.dep)), 'et år senere: 14 % avskrevet');
  // an ocean vessel bought on the bank's 80 %: the permit at what the purchase paid for it (havValue in havPrice), not only its cod
  // (the kontroll 01.12.2026: the snow crab vessel stood 13 mill. kr below zero, the autoliner 13)
  for (const [ty, id] of [['snokrabbe', 'krab'], ['autoliner', 'konv']]){
    const H = S.t / 60, O = K.havOffer(id, H), hp = K.havPrice(ty, H); vget(v, 'boat').type = ty; delete S.saldo[v.id];
    const hl = {id, hav:true, hl:K.HAVLIC[id].no, kf:O.kf, since:yearH(H)}; if (S.cur === v.id) S.lic = hl; else v.lic = hl;
    S.cash = 0; S.loan = {bal:Math.round(hp * 0.8), rate:0.069, pay:1, next:0};
    t.near(companyWorth().worth, Math.round(hp * 0.2), 200000, ty + ' kjøpt på lån: verdien er egenkapitalen (' + companyWorth().worth + ' kr av ' + hp + ')');
  }
  if (S.cur === v.id) S.lic = null; else v.lic = null; vget(v, 'boat').type = type; delete S.saldo[v.id];
  // a vessel whose figures cannot be read is left out, not the whole worth
  S.loan = null; S.cash = 1000; const v2 = {id:'vX', boat:{type:'finnes-ikke'}}; S.fleet.push(v2); const w2 = companyWorth(); S.fleet.pop();
  t.eq(w2.worth, companyWorth().worth, 'en båt med ukjent type hoppes over, resten teller (' + w2.worth + ' kr)');
  // with no loans
  S.loan = null; t.eq(companyWorth().debt, 0, 'uten lån: ingen gjeld');
}
