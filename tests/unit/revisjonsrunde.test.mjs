// #511 (10.12.2026): one round of save-audit is bounded by the time spent reading saves, which is CPU and which the runtime stops at
// about two seconds, not by 40 s of the wall clock: in production 109 of 156 rounds a day were stopped («CPU Time exceeded»).
import { auditRound, ROUND_AUDIT_MS } from '../../supabase/functions/save-audit/audit.mjs';
export default async function (t){
  const queue = n => Array.from({length: n}, (_, i) => ({p: 'p' + i, rev: 1, at: null, data: 'KYST2:x'}));
  const fake = (waiting, costMs, answer = {ok: true, whole: true}) => {
    let now = 0; const done = [];
    const io = {now: () => now, next: async n => waiting.splice(0, n),
      audit: async () => { now += costMs; return {ok: true}; }, done: async r => { done.push(r.p); return answer; }};
    return {io, done, clock: () => now};
  };
  { const f = fake(queue(200), 150), r = await auditRound(f.io);
    t.ok(f.clock() <= ROUND_AUDIT_MS + 150 && r.more && r.read === f.done.length && r.read > 0 && r.read < 200,
      'en lang og dyr kø: runden stopper ved tidsbudsjettet for lesingen og sier at mer venter (' + r.read + ' lest, ' + f.clock() + ' ms)'); }
  { const f = fake(queue(9), 5), r = await auditRound(f.io);
    t.eq([r.read, r.whole, r.more], [9, 9, false], 'en kort kø: alle leses, og ingenting venter'); }
  { const f = fake(queue(3), 5, {ok: true, read: false}), r = await auditRound(f.io);
    t.eq([r.read, r.unread], [3, 3], 'det databasen ikke kunne lese, telles som ulest'); }
  { const f = fake(queue(2), 5, {ok: true, restore: 'ok'}), r = await auditRound(f.io);
    t.eq([r.marked, r.back], [2, 2], 'merket og satt tilbake telles som før'); }
}
