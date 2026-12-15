// Steg 176 (30.11.2026): the server reads the books of a save (supabase/functions/save-audit/audit.mjs, the same file the Edge Function
// runs). A save the game has made itself has no break in the chain of balances and a drift that never moves, whatever is bought, sold,
// borrowed or moved between the accounts; a krone written into S.cash from the console is a break, also a small one, and money written
// in together with a false posting is still a drift that has risen.
import { auditSave, auditCode, AUDIT_TOL, BANK_ACCT } from '../../supabase/functions/save-audit/audit.mjs';
import { gzipSync } from 'node:zlib';
export default async function (t){
  const K = t.K, {newState, ensureFleet, book, bookAll, bankS, bankMove, takeLoan} = K, START = K.get('START_KR');
  const mk = () => { const S = newState(); S.qseed = K.get('WORLD_SEED'); K.set('S', S); ensureFleet(); return S; };
  let S = mk(); const a0 = auditSave(S);
  t.eq([a0.ok, a0.drift, a0.breaks.length], [true, START, 0], 'et nytt spill: ingen brudd, og kassa minus det bokførte er startkapitalen (' + START + ' kr)');
  // ---- the game's own money: landings, costs, the accounts, a loan and an instalment, 300 postings (the ledger keeps the last 250)
  bankS(); for (let i = 0; i < 300; i++){ S.t += 137;
    if (i % 7 === 0) bookAll({fisk:41233 + i, tillegg:1203, trekk:-2117, mannskap:-9000}, 'Levering, prøve', 'Landing');
    else if (i % 7 === 1) book('diesel', -1830 - i); else if (i % 7 === 2) bankMove('spare', 5000 + i); else if (i % 7 === 3) bankMove('spare', -3000);
    else if (i % 7 === 4) book('redskap', -2500.4); else if (i % 7 === 5 && i < 20) takeLoan(250000, 120); else book('avdrag', -1000); }
  const a1 = auditSave(S);
  t.eq([a1.drift, a1.breaks.length, a1.n], [START, 0, 250], '300 posteringer med levering, kostnader, sparekonto, lån og avdrag: fortsatt ingen brudd og samme drift');
  { const o = JSON.parse(JSON.stringify(S)), a = auditSave(o); t.eq([a.drift, a.breaks.length], [START, 0], 'det samme lest fra lagringen slik den ligger lagret'); }
  // ---- written in from the console
  const cash0 = S.cash; S.cash += 3722; const a2 = auditSave(S);
  t.eq([a2.breaks.length, a2.breaks[0].jump, a2.breaks[0].tail, a2.drift - START, a2.up], [1, 3722, true, 3722, 3722], '3 722 kr skrevet rett i kassa: ett brudd etter siste postering, og driften er 3 722 kr høyere');
  S.t += 60; book('diesel', -900); const a3 = auditSave(S);
  t.eq([a3.breaks.length, a3.breaks[0].jump, !!a3.breaks[0].tail, a3.drift - START], [1, 3722, false, 3722], 'etter neste postering står bruddet i rekka, like stort');
  S.cash = cash0 - 900; S.ledger[S.ledger.length - 1].bal = Math.round(S.cash);
  t.eq(auditSave(S).breaks.length, 0, 'tatt ut igjen: rekka er hel');
  S.cash += 1; t.eq(auditSave(S).breaks.length, 0, 'én krone er innenfor avrundingen (' + AUDIT_TOL + ' kr)'); S.cash += 2; t.eq(auditSave(S).breaks.length, 1, 'tre kroner er et brudd'); S.cash -= 3;
  // ---- written in with a false posting to hide it: the chain is whole, the drift has risen
  { const L = S.ledger, last = L[L.length - 1]; S.cash += 500000; L.push({t:S.t, kr:500000, no:'Levering, falsk', en:'x', p:{fisk:500000}, v:S.cur, bal:Math.round(S.cash)});
    const a = auditSave(S); t.eq([a.breaks.length, a.drift - START], [0, 500000], 'en falsk postering uten at årssummen følger med: ingen brudd i rekka, men driften er 500 000 kr høyere');
    L.pop(); S.cash -= 500000; t.ok(last === L[L.length - 1], 'ryddet'); }
  // ---- a save from before the books, a save with no ledger, and what cannot be read
  { const o = {cash:123456.5, stats:{}}; const a = auditSave(o); t.eq([a.ok, a.drift, a.breaks.length, a.n], [true, 123457, 0, 0], 'en lagring uten regnskap: ingen rekke å lese, driften er kassa'); }
  { const a = auditSave({cash:10, stats:{y:{2026:{fisk:100, _dep:5000, _tax:900}}}}); t.eq(a.drift, -90, 'summer som ikke flytter penger (_dep, _tax), telles ikke'); }
  t.eq([auditSave({}).ok, auditSave(null).ok, auditSave({cash:'x'}).why], [false, false, 'no cash'], 'uten kasse kan den ikke leses');
  // ---- found by the independent check: a save from before the books says so (its drift moves when the books are made), a number no
  // account can hold is not read, the last break carries no time (it is the same break when the next posting comes), and a packed bomb
  // is stopped before it takes the memory
  t.eq([auditSave({cash:5, stats:{}}).books, auditSave({cash:5, stats:{y:{}}}).books, a1.books], [false, true, true], 'lagringen sier om den har regnskapet');
  t.eq([auditSave({cash:1e22, stats:{y:{}}}).why, auditSave({cash:5, stats:{y:{2026:{fisk:-1e30}}}}).why], ['range', 'range'], 'en kasse eller en sum ingen konto kan ha, leses ikke');
  { const o = JSON.parse(JSON.stringify(S)); o.cash += 9000; const a = auditSave(o); t.eq([a.breaks.length, a.breaks[0].t, a.breaks[0].jump], [1, null, 9000], 'bruddet etter siste postering har ingen tid'); }
  { const { readFileSync } = await import('node:fs'), sql = readFileSync(new URL('../../supabase/migrations/20261130150000_bokrevisjon.sql', import.meta.url), 'utf8'), m = sql.match(/function public\.bok_start\(\)[^$]*\$\$ select (\d+)::bigint/);
    t.eq(m && +m[1], START, 'bok_start() i migreringen er START_KR i spillet'); }
  { const bomb = 'KYST2:' + gzipSync(Buffer.alloc(40e6, 32)).toString('base64'), r = await auditCode(bomb); t.eq(r.why, 'size', '40 MB mellomrom pakket til ' + Math.round(bomb.length / 1000) + ' kB stoppes ved grensa'); }
  // ---- the save as it is stored
  const code = 'KYST2:' + gzipSync(Buffer.from(JSON.stringify(S))).toString('base64'), ac = await auditCode(code);
  t.eq([ac.ok, ac.drift, ac.breaks.length], [true, START, 0], 'lagringskoden (KYST2, gzip, base64) pakkes ut og leses likt');
  t.eq([(await auditCode('KYST1:abc')).why, (await auditCode('KYST2:ikke-gzip')).why, (await auditCode(null)).why], ['format', 'unreadable', 'format'], 'en kode som ikke kan pakkes ut, sier det og kaster ikke');
  // ---- the savings and the tax account (15.12.2026): the cash's chain never sees them. A game's own moves, the interest, the
  // set-aside after a landing and the tax paid from the tax account keep what they hold plus what is booked to them at 0; 4.5 million
  // written into the savings from the console (as an account did 11.12.2026, the cash untouched) is a bank drift of 4.5 million
  { const ACCT = K.get('ACCT'); t.eq(BANK_ACCT.map(k => ACCT[k] && ACCT[k].s), ['bal', 'bal'], 'kategoriene for sparekontoen og skattekontoen finnes i spillets hovedbok (' + BANK_ACCT.join(', ') + ')'); }
  S = mk(); bankS(); book('fisk', 900000, 'Levering', 'Landing');
  t.eq([auditSave(S).bank, auditSave(S).bdrift], [0, 0], 'et nytt spill: ingenting på sparekontoen og skattekontoen, avvik 0');
  { const {bankAfterIncome, taxPay, bankDay} = K, B = S.bank; B.spPct = 0.2; B.auto = false; B.pct = 0.3; let skMax = 0;
    for (let i = 0; i < 40; i++){ S.t += 1440; book('fisk', 31337 + i, 'Levering', 'Landing'); bankAfterIncome(31337 + i); bankDay(S.t / 60 + 24 * i);
      if (i % 9 === 0) bankMove('spare', -7000); if (i % 13 === 0) taxPay(12345.6, 'Skatt', 'Tax'); if (i % 17 === 0) bankMove('skatt', -Math.round(B.skatt / 2), 'Overskudd tilbake', 'Surplus back'); skMax = Math.max(skMax, B.skatt); }
    for (let d = 0; d < 70; d++) bankDay(24 * (40 + d));   // (the first of a month: the interest is paid to the savings)
    const a = auditSave(S); t.ok(B.spare > 100000 && skMax > 100000, 'sparekontoen og skattekontoen har hatt penger underveis (' + Math.round(B.spare) + ' og høyst ' + Math.round(skMax) + ' kr)');
    t.eq([a.bdrift, a.breaks.length, a.drift], [0, 0, START], 'fast sparing, skatteavsetning, uttak, renter og skatt betalt fra skattekontoen: avviket på kontoene er 0, og kontantregnskapet er helt');
    const o = JSON.parse(JSON.stringify(S)); t.eq(auditSave(o).bdrift, 0, 'det samme lest fra lagringen slik den ligger lagret');
    o.bank.spare += 4476506; const w = auditSave(o);
    t.eq([w.breaks.length, w.drift, w.bdrift, w.bank - a.bank], [0, START, 4476506, 4476506], '4 476 506 kr skrevet rett inn på sparekontoen: ingen brudd i kontantrekka og samme drift, men avviket på kontoene er like stort');
    o.bank.spare -= 4476506; o.bank.skatt += 3; t.eq(auditSave(o).bdrift, 3, 'tre kroner skrevet inn på skattekontoen synes også');
    { const r = auditSave({cash:5, stats:{y:{}}, bank:{spare:1e20}}); t.eq([r.ok, r.cash, r.bdrift], [true, 5, 9e14], 'en sparekonto ingen konto kan ha: kassa leses likevel, og bankavviket holdes på taket (et merke som alle andre)'); }
    t.eq(auditSave({cash:5, stats:{y:{}}}).bdrift, 0, 'en lagring uten bankkontoer har avvik 0'); }
}
