// AT6 (09.12.2026, docs/planer/admin-tilbakemeldinger.md; Magnus: «group wishes … then make an issue based on the group»): a case in
// admin becomes a GitHub issue, from the title and the summary the admin writes. The repo is public, so nothing the players wrote goes
// there: a title or summary that repeats six of a player's words in a row is refused (the same rule as the notes,
// tools/feedback/notatskjema.py copies). The issue is linked to the case with admin_case_gh, and from there the hourly routine follows it
// back to the players (AT4/AT7). The logic is here so the unit tests run it (tests/unit/issue.test.mjs); admin-github/index.ts wires it.
export const OWN_WORDS = 6, TITLE_MIN = 5, TITLE_MAX = 120, BODY_MIN = 10, BODY_MAX = 3000;
export const REPO = 'Grubleriet-AS/FishyBusiness-';
const KIND = {teknisk: 'teknisk', 'ønske': 'ønske', balanse: 'balanse', uklar: 'uklar'};

// the words, lower case; numbers left out (a version or a price the player also wrote is not the player's text; any digit, as Python's
// isdigit in notatskjema.py: ² and ٣ too)
const words = s => (String(s || '').toLowerCase().match(/[\p{L}\p{N}_]+/gu) || []).filter(w => !/^[\p{Nd}\p{No}]+$/u.test(w));

export function copies(mine, theirs, n = OWN_WORDS){
  const a = words(mine), b = words(theirs);
  if (b.length >= 3 && b.length < n) n = b.length;
  if (a.length < n || b.length < n) return false;
  const grams = new Set(); for (let i = 0; i + n <= b.length; i++) grams.add(b.slice(i, i + n).join(' '));
  for (let i = 0; i + n <= a.length; i++) if (grams.has(a.slice(i, i + n).join(' '))) return true;
  return false;
}

// what stops the issue ([] when nothing does); c is the case as admin_cases gives it, texts the players' whole texts in it
// (admin_case_texts: admin_cases cuts each at 600 characters, and a summary could copy the rest)
export function check(c, title, body, texts){
  if (!c) return ['ingen åpen sak med det nummeret'];
  const err = [], t = String(title || '').trim(), s = String(body || '').trim();
  if (c.status !== 'open') err.push('saken er lukket');
  if (c.gh_num) err.push('saken har alt issue #' + c.gh_num);
  if (t.length < TITLE_MIN || t.length > TITLE_MAX) err.push('tittelen må være ' + TITLE_MIN + '–' + TITLE_MAX + ' tegn');
  if (s.length < BODY_MIN || s.length > BODY_MAX) err.push('sammendraget må være ' + BODY_MIN + '–' + BODY_MAX + ' tegn');
  for (const r of texts || c.rows || []){
    if (copies(t, r.body) || copies(s, r.body)){ err.push('gjentar spillerens ord fra #' + r.id + ': skriv det med egne ord (repoet er offentlig)'); break; }
  }
  return err;
}

// the issue's text: the admin's summary and one fixed line, never a player's words
export function text(c, body){
  const n = (c.fids || c.rows || []).length;
  return String(body || '').trim() + '\n\n---\nFra admin: sak #' + c.id + ' (' + (KIND[c.kind] || 'sak') + '), ' + n + (n === 1 ? ' rapport' : ' rapporter') + ' fra ' +
    (c.players || 0) + (c.players === 1 ? ' spiller' : ' spillere') + '. Spillernes tekst står i admin, ikke her. Når issuen lukkes av en PR som er sluppet, får alle i saken svar.';
}

const out = (status, o) => ({status, body: o});
const GH = (deps, path, init) => deps.fetch('https://api.github.com/repos/' + (deps.repo || REPO) + path, {...init,
  headers: {Authorization: 'Bearer ' + deps.token, Accept: 'application/vnd.github+json', 'X-GitHub-Api-Version': '2022-11-28', 'User-Agent': 'dsb-admin', 'Content-Type': 'application/json'}});
// an issue this case already got (its fixed line names the case): a retry after a failed link, or a second tab, links that one
// instead of making another
export const marker = cid => 'Fra admin: sak #' + cid + ' (';
async function made(deps, cid){
  const r = await GH(deps, '/issues?state=all&sort=created&direction=desc&per_page=50', {method: 'GET'});
  if (!r.ok) return null;
  const l = await r.json(); const m = Array.isArray(l) ? l.find(i => !i.pull_request && String(i.body || '').includes(marker(cid))) : null;
  return m ? {number: m.number, html_url: m.html_url} : null;
}

// one request: {method, auth, body}; deps: {token, repo, rpc(fn, args) -> {data, error} as the caller, fetch}
export async function handle(req, deps){
  if (req.method === 'GET') return out(200, {ready: !!deps.token});
  if (req.method !== 'POST') return out(405, {error: 'method'});
  // (the login and the admin first: nobody else reaches an answer that the error list would log)
  if (!/^Bearer \S+$/.test(req.auth || '')) return out(401, {error: 'ikke innlogget'});
  const a = req.body || {}, cid = a.cid;
  if (!Number.isInteger(cid) || cid < 1) return out(400, {error: 'saken mangler'});
  if (typeof a.title !== 'string' || typeof a.body !== 'string') return out(400, {error: 'tittelen og sammendraget må være tekst'});
  const adm = await deps.rpc('is_admin', {});
  if (adm.error || adm.data !== true) return out(403, {error: 'bare for admin med tofaktor'});
  if (!deps.token) return out(503, {error: 'GitHub-nøkkelen er ikke satt (GH_ISSUES_TOKEN)'});
  const cs = await deps.rpc('admin_cases', {closed: false});
  if (cs.error) return out(502, {error: 'sakene: ' + cs.error.message});
  const tx = await deps.rpc('admin_case_texts', {cid});
  if (tx.error) return out(502, {error: 'spillernes tekster i saken: ' + tx.error.message});
  const c = (cs.data || []).find(x => x.id === cid), err = check(c, a.title, a.body, tx.data || []);
  if (err.length) return out(400, {error: err.join('; ')});
  let g = await made(deps, cid);
  if (!g){
    const r = await GH(deps, '/issues', {method: 'POST', body: JSON.stringify({title: a.title.trim(), body: text(c, a.body)})});
    if (!r.ok) return out(502, {error: 'GitHub svarte ' + r.status + (r.status === 401 || r.status === 403 || r.status === 404 ? ' (nøkkelen mangler tilgang til Issues i repoet, eller er ikke godkjent)' : '')});
    g = await r.json();
  }
  const num = g && g.number, url = g && g.html_url;
  if (!Number.isInteger(num)) return out(502, {error: 'GitHub ga ikke et issue-nummer'});
  const l = await deps.rpc('admin_case_gh', {cid, num});
  if (l.error) return out(502, {error: 'issue #' + num + ' er laget, men ble ikke koblet til saken: koble den for hånd (' + l.error.message + ')', num, url});
  return out(200, {num, url});
}
