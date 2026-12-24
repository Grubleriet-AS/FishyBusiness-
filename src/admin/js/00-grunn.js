// The admin dashboard of Det Store Blå (04.10.2026; docs/lansering.md E): only Jonas. He signs in with Supabase Auth and a TOTP
// code (aal2); the numbers come from one call, admin_dashboard() in supabase/migrations/, which refuses anyone else. Nothing secret
// is in this page: the project's address and public key only. Without them, or with ?demo on a local address, it shows made-up numbers to see the layout.
const CFG = /*@cloud*/null;
// ?demo only on this machine or the local network, for a tablet (Magnus 09.12.2026: «demo mode is online in prod and probably test too.
// That should not be the case»): on detstorebla.no and test.detstorebla.no the page asks for the sign-in whatever the address says
const LOCAL_HOST = /^(localhost|127\.\d+\.\d+\.\d+|\[::1\]|10\.\d+\.\d+\.\d+|192\.168\.\d+\.\d+|172\.(1[6-9]|2\d|3[01])\.\d+\.\d+)$/;
const LOCAL = LOCAL_HOST.test(location.hostname);
const DEMO = !CFG || !CFG.supabaseUrl || LOCAL && /[?&]demo/.test(location.search);
const $ = s => document.querySelector(s), esc = v => String(v == null ? '–' : v).replace(/[&<>"]/g, c => ({'&':'&amp;', '<':'&lt;', '>':'&gt;', '"':'&quot;'})[c]);
const nf = (v, d) => v == null || isNaN(v) ? '–' : Number(v).toLocaleString('nb-NO', {maximumFractionDigits:d == null ? 1 : d});
const pct = v => v == null ? '–' : nf(v * 100, 1) + ' %';
// the sign-in is kept for 14 days (Jonas 17.11.2026: «jeg tenker den kan være åpen i sånn 14 dager»): the session in localStorage, so it
// outlives the tab, and the access token renewed with the refresh token before it runs out (Supabase gives an hour; the renewed token keeps
// the second factor, aal2). After 14 days from the code it asks for the password and the code again. Only a session that has passed the
// second factor (t0) is kept; one that stopped after the password is dropped on the next load.
const SES_KEY = 'dsbAdmin', SES_DAYS = 14;
function sesRead(){ try { const s = JSON.parse(localStorage.getItem(SES_KEY) || 'null'); if (s && s.t0 && s.refresh_token && Date.now() - s.t0 < SES_DAYS * 864e5) return s;
  if (s) localStorage.removeItem(SES_KEY); return null; } catch (e){ return null; } }
function sesClear(){ SES = null; try { localStorage.removeItem(SES_KEY); sessionStorage.removeItem(SES_KEY); } catch (e){} }
let SES = sesRead(), DATA = null, TAB = 'status', DAYS = 30;
// «Bare hele dager» (issue #1003, 24.12.2026): today is not over, so its numbers are left out of the days and of the comparison with
// the period before, which then ends yesterday (and the cut first day of a rolling window); on by default and kept in the browser. Only what is drawn per day follows it: the
// dashboard's own totals over the period (sessions, DAU/WAU/MAU) are counted on the server up to now
let HELE = (() => { try { return localStorage.getItem('dsbAdminHele') !== '0'; } catch (e){ return true; } })();
const osloDay = t => new Date(t == null ? Date.now() : t).toLocaleDateString('sv-SE', {timeZone:'Europe/Oslo'});
// the dashboard's day rows (admin_dashboard) are a rolling window, from (generated − days × 24 h) to generated: both its first and
// its last Norwegian day are cut, so both go when only whole days are wanted (Codex on #1004: at 15.00 «Siste døgn» had only
// yesterday from 15.00). Counted from when the server made the numbers (the cache can be 15 minutes old), not the browser's clock
const heleDager = rows => { if (!HELE) return rows;
  const g = DATA && DATA.generated ? Date.parse(DATA.generated) : Date.now(), n = DATA && DATA.days ? +DATA.days : DAYS, cut = [osloDay(g), osloDay(g - n * 864e5)];
  return rows.filter(r => !cut.includes(String(r.day).slice(0, 10))); };

async function auth(path, body, tok){
  const r = await fetch(CFG.supabaseUrl.replace(/\/$/, '') + '/auth/v1/' + path, {method:body ? 'POST' : 'GET', headers:{'Content-Type':'application/json', apikey:CFG.supabaseAnon, ...(tok ? {Authorization:'Bearer ' + tok} : {})}, body:body ? JSON.stringify(body) : undefined});
  const j = await r.json().catch(() => ({})); if (!r.ok) throw new Error(j.msg || j.error_description || j.message || ('HTTP ' + r.status)); return j;
}
async function rpc(fn, args){
  await fresh(); const {__retry, __slow, ...body} = args || {};
  const r = await fetch(CFG.supabaseUrl.replace(/\/$/, '') + '/rest/v1/rpc/' + fn, {method:'POST', headers:{'Content-Type':'application/json', apikey:CFG.supabaseAnon, Authorization:'Bearer ' + SES.access_token}, body:JSON.stringify(body)});
  if (r.status === 401){ if (!args || !args.__retry){ try { await refresh(true); return rpc(fn, {...args, __retry:1}); } catch (e){} } sesClear(); render(); throw new Error('utlogget'); }
  // a function that returns nothing (admin_feedback_set) answers 204 with an empty body: that is a success, not bad JSON
  const tx = await r.text();
  if (!r.ok){
    // the database stopped the statement after the API's 8 s (57014): it was rolled back, so asking once more is safe, and the second
    // time the tables are in memory (admin_dashboard took 5.9 s cold and 1.2 s warm, 01.12.2026); a second stop says so in words
    if (/57014|statement timeout/.test(tx)){ if (!__slow) return rpc(fn, {...args, __slow:1}); throw new Error(SLOW); }
    throw new Error(tx.slice(0, 200)); }
  return tx ? JSON.parse(tx) : null;
}
const SLOW = 'Databasen brukte for lang tid på å svare. Prøv igjen om litt.';
// t0: when the second factor was passed (set by mfa); a renewal keeps it, so the 14 days run from the code, not from the last renewal
function keep(s, t0){ s.t0 = t0 || (SES && SES.t0) || 0; if (s.expires_in && !s.expires_at) s.expires_at = Math.floor(Date.now() / 1000) + s.expires_in; SES = s;
  try { if (s.t0) localStorage.setItem(SES_KEY, JSON.stringify(s)); } catch (e){} }
// the token renewed when less than five minutes are left (or when the server said 401); one renewal at a time, and a newer session that
// another tab has saved is taken instead (the refresh token is used once, so two tabs must not both spend it)
let REN = null;
async function refresh(force){ if (REN) return REN;
  REN = (async () => { const o = sesRead(); if (o && SES && o.refresh_token !== SES.refresh_token && o.expires_at > SES.expires_at){ SES = o; if (!force) return; }
    if (!SES || !SES.refresh_token || !SES.t0 || Date.now() - SES.t0 >= SES_DAYS * 864e5) throw new Error('utlogget');
    keep(await auth('token?grant_type=refresh_token', {refresh_token:SES.refresh_token})); })();
  try { await REN; } finally { REN = null; } }
async function fresh(){ if (SES && SES.t0 && (!SES.expires_at || SES.expires_at - Date.now() / 1000 < 300)){ try { await refresh(); } catch (e){ sesClear(); render(); throw e; } } }
addEventListener('storage', e => { if (e.key === SES_KEY){ const o = sesRead(); if (o) SES = o; else if (SES && SES.t0){ SES = null; render(); } } });

