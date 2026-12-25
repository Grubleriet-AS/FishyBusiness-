// The Discord listener's door to the database (22.12.2026; supabase/migrations/20261222140000_discord_funn.sql,
// tools/feedback/discord.py, docs/planer/discord-lytting.md fase 2a; the cases and the fix queue from 23.12.2026, fase 2b,
// supabase/migrations/20261223020000_discord_saker.sql, tools/triage/klynge.py and tools/feedback/agent.py).
//
//   POST {op:'les'}                -> agent_discord_les(): how far each channel is read, {"<channel id>": "<last message id>"}
//   POST {op:'list', days, lim}    -> agent_discord_list(days, lim): the findings whose latest message is newer than days
//   POST {op:'dag', fra, til}      -> agent_discord_dag(fra, til): the findings stored into in that window and what was added then (the
//                                     morning's report by hand)
//   POST {op:'rapport', til}       -> agent_discord_rapport(slutt): the report that waits, {fra, til, funn} for the time since the last
//                                     acknowledged report up to til (null when the reports have come that far). A read: asked again, it
//                                     gives the same until the report is acknowledged
//   POST {op:'kvitter', fra, til}  -> agent_discord_kvitter(fra, til): that report is sent to /admin; the reports have come to til
//   POST {op:'put', funn, les}     -> agent_discord_put(funn, les): new findings and the ones that grow, and the bookmarks moved in the
//                                     same transaction (a stale bookmark stores nothing, so a message is never counted twice)
//   POST {op:'koe', ids}           -> agent_discord_koe(ogsaa): the technical findings that wait for a fix, the ones with an outcome or a
//                                     cluster, and the ones with these ids ({funn}); and how many wishes and balance findings are
//                                     in no case ({loese}), and how many cases need a new issue text ({utkast})
//   POST {op:'utfall', fid, hva, nr, notat, ute, klynge} -> agent_discord_utfall(…): what became of a finding (pr, rettet, gitt_opp,
//                                     ikke_feil, klynge, ingen); true when it changed something
//   POST {op:'saker', lim}         -> agent_discord_saker(lim): the loose wishes and balance findings, and how much of each open case is
//                                     from Discord
//   POST {op:'sak', fids, cid, title, kind} -> agent_discord_sak(…): findings into an open case or a new one
//
// A door of its own, beside feedback-agent: with the token it reaches only the ten agent_discord_* functions, so nothing about a
// player, a feedback, a save or a purchase can be read or changed through it (a case it can make, with a title of the assistant's own). A finding holds no message text, no Discord name and no
// user id; the database checks its fields (fb_meta_ok).
//
// Only with «Authorization: Bearer <FEEDBACK_AGENT_TOKEN>», the same token as feedback-agent (a secret of the project; the Claude Code
// environment's proxy adds it for this host). Deployed with verify_jwt off, since the token is our own.
import { createClient } from 'npm:@supabase/supabase-js@2';
import { serveReported } from '../_shared/report.ts';   // a throw or a 5xx goes to the game's error list

const TOKEN = Deno.env.get('FEEDBACK_AGENT_TOKEN') || '';
const json = (o: unknown, status = 200) => new Response(JSON.stringify(o), {status, headers: {'Content-Type': 'application/json'}});
const enc = new TextEncoder();

// compare the hashes, so the time taken says nothing about how much of the token was right
async function same(a: string, b: string){
  const [x, y] = await Promise.all([a, b].map(s => crypto.subtle.digest('SHA-256', enc.encode(s))));
  const u = new Uint8Array(x), v = new Uint8Array(y); let d = 0;
  for (let i = 0; i < u.length; i++) d |= u[i] ^ v[i];
  return d === 0;
}

serveReported('discord-agent', async (req) => {
  if (req.method !== 'POST') return json({ok: false, why: 'POST only'}, 405);
  if (TOKEN.length < 32) return json({ok: false, why: 'FEEDBACK_AGENT_TOKEN is not set (32 characters or more)'}, 503);
  const got = (req.headers.get('authorization') || '').replace(/^Bearer\s+/i, '');
  if (!got || !(await same(got, TOKEN))) return json({ok: false, why: 'no'}, 401);
  let b: Record<string, unknown>;
  try { b = await req.json(); } catch { return json({ok: false, why: 'bad json'}, 400); }
  const sb = createClient(Deno.env.get('SUPABASE_URL')!, Deno.env.get('SUPABASE_SERVICE_ROLE_KEY')!, {auth: {persistSession: false}});
  const call = async (fn: string, args: Record<string, unknown>) => {
    const {data, error} = await sb.rpc(fn, args);
    if (error){ console.error(fn, error.message); return json({ok: false, why: error.message}, 400); }
    return json({ok: true, data});
  };
  const num = (v: unknown) => Number.isFinite(Number(v)) ? Number(v) : null;
  const obj = (v: unknown) => v && typeof v === 'object' && !Array.isArray(v) ? v : null;
  const ids = (v: unknown) => (Array.isArray(v) ? v : []).map(Number).filter(n => Number.isInteger(n) && n > 0);
  const txt = (v: unknown) => typeof v === 'string' ? v : null;
  const iso = (v: unknown) => typeof v === 'string' && Number.isFinite(Date.parse(v)) ? new Date(v).toISOString() : null;
  switch (b.op){
    case 'les': return call('agent_discord_les', {});
    case 'list': return call('agent_discord_list', {days: Math.max(1, Math.min(90, num(b.days) || 14)), lim: Math.max(1, Math.min(500, num(b.lim) || 200))});
    case 'dag': return call('agent_discord_dag', {fra: iso(b.fra), til: iso(b.til)});
    case 'rapport': return call('agent_discord_rapport', {slutt: iso(b.til)});
    case 'kvitter': return call('agent_discord_kvitter', {fra: iso(b.fra), til: iso(b.til)});
    // (what may be stored is decided in the database: the schema, the counts, the bookmark)
    case 'put': return call('agent_discord_put', {funn: Array.isArray(b.funn) ? b.funn : null, les: obj(b.les)});
    case 'koe': return call('agent_discord_koe', {ogsaa: ids(b.ids).slice(0, 1000)});
    // (and what an outcome may change: agent_discord_utfall)
    case 'utfall': return call('agent_discord_utfall', {fid: num(b.fid), hva: txt(b.hva), nr: b.nr == null ? null : num(b.nr), notat: txt(b.notat), ute: iso(b.ute), kl: txt(b.klynge)});
    case 'saker': return call('agent_discord_saker', {lim: Math.max(1, Math.min(200, num(b.lim) || 60))});
    case 'sak': return call('agent_discord_sak', {fids: ids(b.fids), cid: b.cid == null ? null : num(b.cid), title: txt(b.title), kind: txt(b.kind)});
    default: return json({ok: false, why: 'unknown op'}, 400);
  }
});
