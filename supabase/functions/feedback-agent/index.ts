// The feedback agent's door (06.10.2026; supabase/migrations/20261006120000_feedback_agent.sql, tools/feedback/, docs/OVERLEVERING.md 4.22).
//
//   POST {op:'list', lim}                          -> agent_feedback(lim): the new feedback without who wrote it, and what was noted before
//   POST {op:'imgs', fid}                          -> the pictures of one feedback (JPEG data URLs)
//   POST {op:'note', fid, note, score, st, reply}  -> the agent's note, weight and suggested status and reply (Jonas sends the reply)
//   POST {op:'run', report, prs, n}                -> the run's report (Markdown) and the pull requests it opened
//   POST {op:'tech', days}                         -> agent_tech(days): the errors put together and the frame rate by device (20261006160000_device_data.sql)
//   POST {op:'tech2', days}                        -> agent_tech2(days): the same, and «save»: the save errors whatever their count (20261211150000_tech_save.sql)
//   POST {op:'watch'}                             -> agent_watch(): session and error counts over the same six hours (FS6)
//   POST {op:'fixed', fid, pr, ver}                -> agent_fixed: a fix of this feedback is out with the players; status «Fikset», a
//                                                     confirmation and the takk-haill once (20261118200000_agent_fixed.sql, live-drift fase 2)
//   POST {op:'uke'}                                -> agent_uke: the week's sessions without a crash, hang or severe 3D fault, and the
//                                                     crashes and hangs counted from the error list (20261118220000_agent_uke.sql)
//   POST {op:'autonav', days}                      -> agent_autonav(days): the players' Autonav trips, what their hulls touched and the groundings
//                                                     (20261118160000_autonav_treff.sql; tools/autonav/treff.py)
//   POST {op:'incidents', days}                    -> agent_incidents(days): every grounding, blow against a quay, pier, mole or mark, and
//                                                     collision, with place, boat, speed and who steered, never who (20261117160000_agent_incidents.sql)
//   POST {op:'cases', lim}                         -> agent_cases(lim): the open cases and the loose wishes and balance reports to group
//   POST {op:'case', fids, cid, title, kind}       -> agent_case_put: those reports into the open case cid, or into a new proposal with the
//                                                     title and kind ønske or balanse (20261209180000_fb_case_agent.sql, AT3)
//   POST {op:'note2', fid, note, score, st, reply, meta} -> agent_note2: the note with the schema's fields (tools/feedback/notatskjema.py)
//   POST {op:'meta', items:[{fid, meta}]}         -> agent_meta: the rules' fields where the model has not noted (klynge.py, AT3)
//   POST {op:'casegh'}                             -> agent_case_gh: {on, cases}: the open cases linked to a GitHub issue, none while the
//                                                     sync is switched off in admin (tools/triage/klynge.py --belonn)
//   POST {op:'casegh_set', cid, state, pr, out_, since} -> agent_case_gh_set: what GitHub says; out_ = the fix is with the players, so
//                                                     everyone in the case who wrote before since (the PR's merge) is answered once
//                                                     (20261209220000_fb_case_gh.sql, AT4/AT7)
//   POST {op:'list2', lim}                         -> agent_feedback2: as list, with the schema's fields on each noted row and a noted window
//                                                     without praise, groundings and what the agent answered itself
//   POST {op:'auto', lim, dry}                     -> agent_auto_run: the answers that go by themselves (praise, a grounding, a wish or
//                                                     balance report in an open case: fixed texts in the report's language) and the
//                                                     reports older than 30 days closed with no answer; dry writes nothing
//   POST {op:'svar', fid, reply, faq}              -> agent_auto_reply: the answer to a question from the FAQ paragraph faq
//                                                     (docs/spill-faq.md). The database refuses an answer that promises something, is
//                                                     about money, a purchase or the account, and everything while the switch auto_svar
//                                                     is off in admin (20261211120000_fb_auto.sql, G3 of docs/planer/grunnmuren.md)
//
// Only with «Authorization: Bearer <FEEDBACK_AGENT_TOKEN>». Jonas makes the token (a long random password) and sets it here as a secret
// and in the Claude Code environment; it never goes through a chat. Deployed with verify_jwt off, since the token is our own. It calls
// only the agent_* functions, so with the token nothing else in the database can be read or changed: no player, save or purchase.
// SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY are given to every Edge Function by Supabase.
import { createClient } from 'npm:@supabase/supabase-js@2';
import { serveReported } from '../_shared/report.ts';   // a throw or a 5xx goes to the game's error list (02.11.2026)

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

serveReported('feedback-agent', async (req) => {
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
  const num = (v: unknown) => Number.isFinite(Number(v)) ? Number(v) : null, str = (v: unknown) => typeof v === 'string' ? v : null;
  switch (b.op){
    case 'list': return call('agent_feedback', {lim: Math.max(1, Math.min(100, num(b.lim) || 40))});
    case 'imgs': return call('agent_feedback_imgs', {fid: num(b.fid)});
    case 'note': return call('agent_note', {fid: num(b.fid), note: str(b.note), score: num(b.score), st: str(b.st), reply: str(b.reply)});
    // the note with the schema's fields, and the rules' fields for the messages the model has not noted (20261209230000_fb_note_fields.sql, AT3)
    case 'note2': return call('agent_note2', {fid: num(b.fid), note: str(b.note), score: b.score == null || b.score === '' ? null : num(b.score), st: str(b.st), reply: str(b.reply),
                                              meta: b.meta && typeof b.meta === 'object' && !Array.isArray(b.meta) ? b.meta : null});
    case 'meta': return call('agent_meta', {items: Array.isArray(b.items) ? b.items : null});
    case 'tech': return call('agent_tech', {days: Math.max(1, Math.min(90, num(b.days) || 7))});
    // the same with the save errors by themselves, whatever their count (steg 227, 20261211150000_tech_save.sql)
    case 'tech2': return call('agent_tech2', {days: Math.max(1, Math.min(90, num(b.days) || 7))});
    case 'watch': return call('agent_watch', {});
    // the groundings, the blows and the collisions (20261117160000_agent_incidents.sql)
    case 'incidents': return call('agent_incidents', {days: Math.max(1, Math.min(90, num(b.days) || 30))});
    case 'fixed': return call('agent_fixed', {fid: num(b.fid), pr: str(b.pr), ver: str(b.ver)});
    case 'uke': return call('agent_uke', {});
    case 'autonav': return call('agent_autonav', {days: Math.max(1, Math.min(90, num(b.days) || 7))});
    case 'cases': return call('agent_cases', {lim: Math.max(1, Math.min(200, num(b.lim) || 60))});
    // (cid null or left out means a new proposal: num(null) is 0, which is no case; more than 200 ids is refused by the function, not cut)
    case 'case': return call('agent_case_put', {fids: Array.isArray(b.fids) ? b.fids.map(num).filter((x): x is number => x !== null) : [], cid: b.cid == null || b.cid === '' ? null : num(b.cid), title: str(b.title), kind: str(b.kind)});
    case 'casegh': return call('agent_case_gh', {});
    case 'casegh_set': return call('agent_case_gh_set', {cid: num(b.cid), state: str(b.state), pr: b.pr == null || b.pr === '' ? null : num(b.pr), out_: b.out_ === true, since: str(b.since)});
    // the proposed issue text per case (AT6, 09.12.2026; 20261209240000_fb_case_texts.sql)
    case 'drafts': return call('agent_case_drafts', {lim: Math.max(1, Math.min(20, num(b.lim) || 10))});
    case 'draft': return call('agent_case_draft', {cid: num(b.cid), draft: str(b.draft), of_: str(b.of)});
    // the answers that go by themselves (G3, 11.12.2026; 20261211120000_fb_auto.sql): what may go is decided in the database, not here
    case 'list2': return call('agent_feedback2', {lim: Math.max(1, Math.min(100, num(b.lim) || 40))});
    case 'auto': return call('agent_auto_run', {lim: Math.max(1, Math.min(100, num(b.lim) || 100)), dry: b.dry === true});
    case 'svar': return call('agent_auto_reply', {fid: num(b.fid), reply: str(b.reply), faq: str(b.faq)});
    case 'run': return call('agent_run', {report: str(b.report) || '(tom)', prs: Array.isArray(b.prs) ? b.prs : [], n: num(b.n) || 0});
    default: return json({ok: false, why: 'unknown op'}, 400);
  }
});
