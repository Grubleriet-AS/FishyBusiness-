// A case in admin becomes a GitHub issue (AT6, 09.12.2026; docs/systemer/tilbakemelding-og-admin.md «Admin: issuen lages fra saken»).
//
//   GET   -> {ready, ai}: whether the GitHub and the Claude keys are set, so admin shows only the buttons that work
//   POST  {cid, draft: true} -> {text, repeats}: Claude's proposed summary from the case's texts (through agent_scrub), and which
//         players it repeats; nothing goes to GitHub
//   POST  {cid, title, body} -> {num, url}: only for an admin with two factors (is_admin, asked with the admin's own token), only an open
//         case without an issue, never the players' words; the issue is linked to the case with admin_case_gh
//
// The logic is in ../_shared/issue.mjs (tests/unit/issue.test.mjs). Deployed with verify_jwt off: the database checks the token.
// The secrets, set by Jonas: GH_ISSUES_TOKEN, a fine-grained token for Grubleriet-AS/FishyBusiness- with Issues read and write only;
// ANTHROPIC_API_KEY for the proposal.
import Anthropic from 'npm:@anthropic-ai/sdk@1.19.0';
import { createClient } from 'npm:@supabase/supabase-js@2';
import { serveReported } from '../_shared/report.ts';
import { handle, AI_MODEL } from '../_shared/issue.mjs';

const KEY = Deno.env.get('ANTHROPIC_API_KEY') || '';
const claude = KEY ? new Anthropic({apiKey: KEY, maxRetries: 0, timeout: 100_000}) : null;
// (low effort: a short summary; on a refusal the API itself tries the model its category routes to; one try of at most 100 s,
// inside the 150 s Supabase gives a request)
const ai = claude ? async (system: string, user: string) => {
  const m = await claude.beta.messages.create({model: AI_MODEL, max_tokens: 8000, output_config: {effort: 'low'}, betas: ['server-side-fallback-2026-07-01'], fallbacks: 'default',
    system, messages: [{role: 'user', content: user}]});
  return {refused: m.stop_reason === 'refusal', text: m.content.flatMap(b => b.type === 'text' ? [b.text] : []).join('')};
} : null;

const CORS = {'Access-Control-Allow-Origin': '*', 'Access-Control-Allow-Methods': 'GET, POST, OPTIONS', 'Access-Control-Allow-Headers': 'authorization, content-type, apikey, x-client-info'};

serveReported('admin-github', async (req) => {
  if (req.method === 'OPTIONS') return new Response(null, {headers: CORS});
  const auth = req.headers.get('Authorization') || '';
  const user = createClient(Deno.env.get('SUPABASE_URL')!, Deno.env.get('SUPABASE_ANON_KEY')!, {global: {headers: {Authorization: auth}}, auth: {persistSession: false}});
  let body = null;
  if (req.method === 'POST'){ try { body = await req.json(); } catch { body = null; } }
  const r = await handle({method: req.method, auth, body}, {token: Deno.env.get('GH_ISSUES_TOKEN') || '', rpc: (fn: string, args: Record<string, unknown>) => user.rpc(fn, args), fetch, ai});
  return new Response(JSON.stringify(r.body), {status: r.status, headers: {...CORS, 'Content-Type': 'application/json'}});
});
