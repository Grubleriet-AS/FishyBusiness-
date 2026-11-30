// The audit of the books in the saves (steg 176, 30.11.2026; supabase/migrations/20261130150000_bokrevisjon.sql, audit.mjs).
//
//   POST -> reads the saves that wait (audit_next), a few at a time, checks the chain of balances and the drift of each (auditCode) and
//           hands the answer to the database (audit_done), which decides what follows: a mark, and with the switch on the save set back
//
// pg_cron calls it every five minutes. It needs no caller's token (deployed with verify_jwt off, as push-send): a call from anyone
// only starts a round that would have come anyway. It never writes a save and never sends one anywhere: it reads, counts and answers
// with numbers. SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY are given to every Edge Function by Supabase.
import { createClient } from 'npm:@supabase/supabase-js@2';
import { serveReported } from '../_shared/report.ts';
import { auditCode } from './audit.mjs';

const CORS = {'Access-Control-Allow-Origin': '*', 'Access-Control-Allow-Methods': 'POST, OPTIONS', 'Access-Control-Allow-Headers': 'content-type'};
const json = (o: unknown, status = 200) => new Response(JSON.stringify(o), {status, headers: {...CORS, 'Content-Type': 'application/json'}});
const BATCH = 6, MAX_MS = 40000;   // (a save is 100–250 kB as stored and about a megabyte unpacked; six at a time keeps the memory small)

serveReported('save-audit', async (req) => {
  if (req.method === 'OPTIONS') return new Response(null, {headers: CORS});
  if (req.method !== 'POST') return json({ok: false, why: 'POST'}, 405);
  const sb = createClient(Deno.env.get('SUPABASE_URL')!, Deno.env.get('SUPABASE_SERVICE_ROLE_KEY')!, {auth: {persistSession: false}});
  const t0 = Date.now(); let read = 0, whole = 0, marked = 0, back = 0, unread = 0;
  while (Date.now() - t0 < MAX_MS){
    const {data: rows, error} = await sb.rpc('audit_next', {n: BATCH});
    // (a database without the migration yet, between the function going out and the release: nothing to do, and no error to report)
    if (error && (error.code === 'PGRST202' || /audit_next/.test(error.message || ''))) return json({ok: true, why: 'no migration'});
    if (error) throw new Error('audit_next: ' + error.message);
    if (!rows || !rows.length) break;
    for (const r of rows){
      const res = await auditCode(r.data);
      let {data: out, error: e2} = await sb.rpc('audit_done', {p: r.p, rv: r.rev, at_: r.at, res});
      // (an answer the database will not take must not hold the queue: the save is noted as not read, and the round goes on)
      if (e2){ const again = await sb.rpc('audit_done', {p: r.p, rv: r.rev, at_: r.at, res: {ok: false, why: 'error'}}); out = again.data; if (again.error) throw new Error('audit_done: ' + e2.message); }
      read++; if (!res.ok || (out && out.read === false)) unread++; else if (out && out.whole) whole++; else if (out && out.ok) { marked++; if (out.restore === 'ok') back++; }
    }
    if (rows.length < BATCH) break;
  }
  console.log(JSON.stringify({read, whole, marked, back, unread, ms: Date.now() - t0}));   // (the numbers to the function's log; the caller is anyone)
  return json({ok: true});
});
