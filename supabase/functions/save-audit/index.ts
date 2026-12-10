// The audit of the books in the saves (steg 176, 30.11.2026; supabase/migrations/20261130150000_bokrevisjon.sql, audit.mjs).
//
//   POST -> reads the saves that wait (audit_next), a few at a time, checks the chain of balances and the drift of each (auditCode) and
//           hands the answer to the database (audit_done), which decides what follows: a mark, and with the switch on the save set back
//
//   and then (steg 180 U2, 20261201210000_utestenging_epost.sql) the e-mail of a closed account as a keyed hash, and a new account
//           held against those hashes (ban_mail_next, ban_mail_set, ban_mail_check; supabase/functions/_shared/epost.mjs). Only with
//           both secrets set: BAN_HMAC_KEY (any long random text, set by Jonas, never in the repository) and WORKOS_API_KEY (the one
//           account-delete has). The address is read from WorkOS, hashed here and never kept or sent anywhere
//
// pg_cron calls it every minute (every five before #511, with rounds of up to 40 s). It needs no caller's token (deployed with verify_jwt off, as push-send): a call from anyone
// only starts a round that would have come anyway. It never writes a save and never sends one anywhere: it reads, counts and answers
// with numbers. SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY are given to every Edge Function by Supabase.
import { createClient } from 'npm:@supabase/supabase-js@2';
import { serveReported } from '../_shared/report.ts';
import { auditCode, auditRound } from './audit.mjs';
import { epostHmac, workosEpost } from '../_shared/epost.mjs';

const CORS = {'Access-Control-Allow-Origin': '*', 'Access-Control-Allow-Methods': 'POST, OPTIONS', 'Access-Control-Allow-Headers': 'content-type'};
const json = (o: unknown, status = 200) => new Response(JSON.stringify(o), {status, headers: {...CORS, 'Content-Type': 'application/json'}});

// the e-mail of the closings with no hash yet, and the accounts made since the last check held against the list; a failure here is
// counted, never thrown (the audit above has done its round)
// deno-lint-ignore no-explicit-any
async function banMail(sb: any){   // (any: the client has no Database types here, so its rpc arguments would be typed as nothing)
  const KEY = Deno.env.get('BAN_HMAC_KEY') || '', WK = Deno.env.get('WORKOS_API_KEY') || '';
  if (!KEY || !WK) return 'off';
  const out = {set: 0, checked: 0, match: 0, err: 0};
  const {data, error} = await sb.rpc('ban_mail_next', {n: 10});
  if (error) return /ban_mail_next/.test(error.message || '') || error.code === 'PGRST202' ? 'no migration' : 'error';
  for (const b of (data && data.bans) || []){
    try { const h = await epostHmac(KEY, await workosEpost(WK, b.p)); await sb.rpc('ban_mail_set', {bid: b.id, h}); if (h) out.set++; } catch (_e){ out.err++; }
  }
  for (const n of (data && data.new) || []){
    try { const h = await epostHmac(KEY, await workosEpost(WK, n.p)); const {data: r} = await sb.rpc('ban_mail_check', {p: n.p, h, at_: n.at}); out.checked++; if (r && r.match) out.match++; }
    catch (_e){ out.err++; break; }   // (WorkOS down: the clock stays, and the same accounts are checked next round)
  }
  return out;
}

serveReported('save-audit', async (req) => {
  if (req.method === 'OPTIONS') return new Response(null, {headers: CORS});
  if (req.method !== 'POST') return json({ok: false, why: 'POST'}, 405);
  const sb = createClient(Deno.env.get('SUPABASE_URL')!, Deno.env.get('SUPABASE_SERVICE_ROLE_KEY')!, {auth: {persistSession: false}});
  const t0 = Date.now();
  // (first: a round stopped by the runtime must not take the e-mail check with it, as it did in most rounds before #511)
  const mail = await banMail(sb);
  let noMigration = false;
  const round = await auditRound({
    now: () => Date.now(),
    next: async (n: number) => {
      const {data: rows, error} = await sb.rpc('audit_next', {n});
      // (a database without the migration yet, between the function going out and the release: nothing to do, and no error to report)
      if (error && (error.code === 'PGRST202' || /audit_next/.test(error.message || ''))){ noMigration = true; return []; }
      if (error) throw new Error('audit_next: ' + error.message);
      return rows;
    },
    audit: auditCode,
    // deno-lint-ignore no-explicit-any
    done: async (r: any, res: unknown) => {
      const {data: out, error: e2} = await sb.rpc('audit_done', {p: r.p, rv: r.rev, at_: r.at, res});
      if (!e2) return out;
      // (an answer the database will not take must not hold the queue: the save is noted as not read, and the round goes on)
      const again = await sb.rpc('audit_done', {p: r.p, rv: r.rev, at_: r.at, res: {ok: false, why: 'error'}});
      if (again.error) throw new Error('audit_done: ' + e2.message);
      return again.data;
    },
  });
  if (noMigration) return json({ok: true, why: 'no migration'});
  console.log(JSON.stringify({...round, mail, ms: Date.now() - t0}));   // (the numbers to the function's log; the caller is anyone)
  return json({ok: true});
});
