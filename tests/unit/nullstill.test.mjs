// An admin's correction after a save was written in (30.11.2026, core/03-simulation.js resetApply; Jonas: «A», the company back to what
// it was before the cheating): every vessel leaves, the rights go back to the register, one vessel of the type as delivered lies in the
// home port, the accounts are emptied, the loan and the cash are what the admin read from the books, the chain of balances stays whole
// (the server's audit, supabase/functions/save-audit/audit.mjs), and a row done is never done twice.
import { auditSave } from '../../supabase/functions/save-audit/audit.mjs';
export default function (t){
  const K = t.K, {newState, ensureFleet, newVesselObj, bindVessel, storeVessel, resetApply, resetWhy, bankS, bankMove, takeLoan, book, npcReg, debt, HJ, VESSELS, PORTS, portServices, yearH} = K;
  const S = newState(); S.qseed = K.get('WORLD_SEED'); K.set('S', S); ensureFleet(); S.me = S.cur;
  const port = PORTS.find(p => portServices(p).verft).id, y = yearH(S.t / 60), a0 = auditSave(S);
  // the account as it stood 30.11.2026: money written in, a 15 m vessel with a right and a second vessel bought for it
  book('fisk', 116200); S.cash += 777658416;   // (written in: no posting)
  const k15 = newVesselObj('kyst15', port, {id:'h14', hl:HJ.h14.hl, since:y, landY:y}); newVesselObj('breisjark', port, null);
  storeVessel(S.fleet[0]); S.me = k15.id; bindVessel(k15); S.boatName = 'the kingfisher'; book('baat', -267000000); bankS(); bankMove('spare', 4000000); bankMove('skatt', 500000); takeLoan(3000000, 120);
  S.turer = {board:[], act:[{k:'frakt', vid:k15.id, id:1}], done:[], seq:1, v:4};
  const reg0 = npcReg().h14, bad = auditSave(S);
  t.ok(bad.breaks.length === 1 && bad.drift - a0.drift === 777658416, 'utgangspunktet: ett brudd og 777 658 416 kr i drift');
  t.eq([resetWhy(null), resetWhy({type:'ukjent', cash:1}), resetWhy({type:'autoliner', cash:1}), resetWhy({type:'sjark', cash:NaN})], ['bad', 'bad', 'bad', 'bad'], 'en ukjent type, et havfartøy eller en kasse som ikke er et tall, avvises');
  const r = resetApply({id:41, type:'sjark', cash:118200, loan:912889});
  t.ok(r && r.ok && r.vessels === 3 && r.rights === 1, 'tre båter ut av rederiet og én hjemmel tilbake til registeret');
  t.eq([S.fleet.length, S.boat.type, S.boat.port, S.cur === S.me, S.boatName, !!S.lic], [1, 'sjark', K.portById(S.home || K.get('HOME0')).id, true, 'the kingfisher', false], 'én sjark som levert i hjemhavna, med navnet båten spilleren sto i hadde, uten hjemmel');
  t.eq([Math.round(S.cash), bankS().spare, bankS().skatt, Math.round(debt()), S.loanIN], [118200, 0, 0, 912889, null], 'kassa 118 200 kr, kontiene tomme, lånet 912 889 kr i Kystbanken');
  t.ok(S.loan.pay > 0 && S.loan.next > S.t, 'lånet har terminbeløp og neste forfall');
  t.eq(npcReg().h14, Math.min((reg0 || 0) + 1, npcReg().h14), 'hjemmelen 14–14,9 m er ledig i registeret igjen'); t.eq(S.turer.act.length, 0, 'oppdraget den gamle båten hadde tatt, er borte');
  const a1 = auditSave(S), last = S.ledger[S.ledger.length - 1];
  t.eq([a1.breaks.filter(b => b.tail).length, last.no, a1.drift], [0, 'Korrigering: rederiet satt tilbake', bad.drift], 'kassa er flyttet med én postering: ingen nytt brudd etter den, og driften er den samme (merket fjernes av admin)');
  t.eq(resetApply({id:41, type:'sjark', cash:5, loan:0}).why, 'done', 'den samme raden gjøres aldri to ganger'); t.eq(Math.round(S.cash), 118200, 'og kassa står');
  const r2 = resetApply({id:42, type:'trebat', cash:2000}); t.eq([r2.ok, S.boat.type, Math.round(S.cash), S.loan, S.fleet.length], [true, 'trebat', 2000, null, 1], 'uten lån: trebåt, 2 000 kr og ingen gjeld');
}
