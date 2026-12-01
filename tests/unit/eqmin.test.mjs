// The equity a loan needs includes the 5 000 kr a loan leaves in the account (01.12.2026, Aron: 578 333 kr in the account against 577 919 kr
// in equity for Frøy Høvding's trade-in, refused as «all debt within 80 % of the fleet»; the loans ran 4 586 kr over Kystfondet's top-up).
export default function (t){
  const K = t.K;
  const S = K.newState(); K.set('S', S); S.boat.type = 'sjark'; K.applyVessel(); S.cur = S.cur || 'v1'; S.fleet = [{id:S.cur}]; S.sales = [{}, {}, {}]; S.loan = null; S.loanIN = null;
  const price = 27658380, ti = 805000;
  const at = cash => { S.cash = cash; K.bankS().spare = 0; return K.deal(price, ti, true); };
  const a = at(578333);
  t.eq(Math.round(a.eqNeed), 577919, 'egenkapitalen: 5 % av prisen minus innbyttet');
  t.eq(Math.round(a.eqMin), 582919, 'det som trengs: egenkapitalen og 5 000 kr på kontoen');
  t.eq(a.why, 'eq', 'Arons 578 333 kr gir «for lite egenkapital», ikke grensen på 80 % av flåten');
  const b = at(582919);
  t.ok(b.ok && b.inL <= price * K.INN + 1, 'med 582 919 kr (det kortet viser) går kjøpet, og Kystfondet låner innenfor 15 %');
}
