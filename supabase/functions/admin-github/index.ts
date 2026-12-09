// A case in admin becomes a GitHub issue (AT6, 09.12.2026; docs/systemer/tilbakemelding-og-admin.md «Admin: issuen lages fra saken»).
//
//   GET   -> {ready}: whether the key is set, so admin shows the button only when it works
//   POST  {cid, title, body} -> {num, url}: only for an admin with two factors (is_admin, asked with the admin's own token), only an open
//         case without an issue, never the players' words; the issue is linked to the case with admin_case_gh
//
// The logic is in ../_shared/issue.mjs (tests/unit/issue.test.mjs). Deployed with verify_jwt off: the database checks the token.
// The secret, set by Jonas: GH_ISSUES_TOKEN, a fine-grained token for Grubleriet-AS/FishyBusiness- with Issues read and write only.
import { createClient } from 'npm:@supabase/supabase-js@2';
import { serveReported } from '../_shared/report.ts';
import { handle } from '../_shared/issue.mjs';

const CORS = {'Access-Control-Allow-Origin': '*', 'Access-Control-Allow-Methods': 'GET, POST, OPTIONS', 'Access-Control-Allow-Headers': 'authorization, content-type, apikey, x-client-info'};

serveReported('admin-github', async (req) => {
  if (req.method === 'OPTIONS') return new Response(null, {headers: CORS});
  const auth = req.headers.get('Authorization') || '';
  const user = createClient(Deno.env.get('SUPABASE_URL')!, Deno.env.get('SUPABASE_ANON_KEY')!, {global: {headers: {Authorization: auth}}, auth: {persistSession: false}});
  let body = null;
  if (req.method === 'POST'){ try { body = await req.json(); } catch { body = null; } }
  const r = await handle({method: req.method, auth, body}, {token: Deno.env.get('GH_ISSUES_TOKEN') || '', rpc: (fn: string, args: Record<string, unknown>) => user.rpc(fn, args), fetch});
  return new Response(JSON.stringify(r.body), {status: r.status, headers: {...CORS, 'Content-Type': 'application/json'}});
});
