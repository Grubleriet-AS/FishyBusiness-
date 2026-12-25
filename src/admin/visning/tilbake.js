// ---------- the players' feedback (the game's Tilbakemelding app, supabase/migrations/20261005180000_feedback.sql) ----------
// A list of its own, newest first, filtered by topic and status; a picture is fetched when asked for; the status and the answer are
// saved per row, and the player sees them in the app. Not refreshed by the minute, so an answer being written is not lost.
const FBT = {bug:'Feil', ui:'Knapper og skjerm', perf:'Grafikk og fart', fish:'Fiske og fangst', econ:'Penger og priser', boat:'Båter og utstyr', world:'Kart, vær og verden', tut:'Første tur', idea:'Idé eller ønske', other:'Annet'};
const FBS = {new:'Ny', seen:'Lest', planned:'Kommer', fixed:'Fikset', no:'Ikke nå'};
// the list opens on the new ones (09.12.2026, Magnus: less time on what needs nothing done), with the batches above it
let FB = null, FBDONE = null; const FBF = {topic:'', status:'new'}, FBIMG = {}, FBVID = {};
// a video in the private bucket: a signed link for an hour, to play here; deleting goes through Storage, then the row
const store = async (path, opt) => { await fresh(); return fetch(CFG.supabaseUrl.replace(/\/$/, '') + '/storage/v1/object/' + path, {...opt, headers:{'Content-Type':'application/json', apikey:CFG.supabaseAnon, Authorization:'Bearer ' + SES.access_token}}); };
const encPath = p => p.split('/').map(encodeURIComponent).join('/');
async function vidSign(p){ const r = await store('sign/feedback-media/' + encPath(p), {method:'POST', body:JSON.stringify({expiresIn:3600})}); const j = await r.json().catch(() => ({}));
  if (!r.ok || !j.signedURL) throw new Error(j.message || j.error || ('HTTP ' + r.status)); return CFG.supabaseUrl.replace(/\/$/, '') + '/storage/v1' + j.signedURL; }
async function vidDel(paths){ const r = await store('feedback-media', {method:'DELETE', body:JSON.stringify({prefixes:paths})}); if (!r.ok) throw new Error('HTTP ' + r.status + ' ' + (await r.text()).slice(0, 120)); }
// an answer for a topic or status no longer chosen is dropped (Codex on #1012: back and forward between two picks let a slow answer
// fill FB with the other topic, and the batches act on FB); the newer load draws. FB_LAG lets admintest delay the demo's answer
let FB_LAG = null;
async function fbLoad(){
  await null;   // after the render that asked for it (in the demo nothing else waits, and a render inside a render is lost)
  // 500 is admin_feedback's own ceiling: the batches need the whole pile of new ones, not the newest 200
  // admin_feedback2 (20261209120000_fb_case.sql) leaves out, under «Ny», the feedback in a case; admin_feedback until that file has run
  FBPICK.clear();
  const args = {lim:500, topic_f:FBF.topic || null, status_f:FBF.status || null}, key = FBF.topic + '|' + FBF.status;
  let r; try { if (DEMO){ r = fbDemoFiltered(); if (FB_LAG) await new Promise(ok => setTimeout(ok, FB_LAG(args))); }
    else r = await rpc('admin_feedback2', {...args, free:FBF.status === 'new'}).catch(e => /admin_feedback2|PGRST202|404/.test(e.message) ? rpc('admin_feedback', args) : Promise.reject(e)); }
  catch (e){ r = {err:e.message}; }
  if (key !== FBF.topic + '|' + FBF.status) return;
  FB = r;
  await fcLoad();
  INB.d = null; INB.busy = false;   // (the inbox again, from the same state)
  if (TAB === 'tilbake') render();
}
const opts = (o, cur, all) => '<option value="">' + all + '</option>' + Object.entries(o).map(([k, v]) => '<option value="' + k + '"' + (k === cur ? ' selected' : '') + '>' + esc(v) + '</option>').join('');
function fbMeta(m){
  // the place only as two numbers: meta comes from the player, and text here would run with the admin session (Ø6 funn 1, 05.11.2026)
  m = m || {}; const la = Array.isArray(m.pos) ? Number(m.pos[0]) : NaN, lo = Array.isArray(m.pos) ? Number(m.pos[1]) : NaN;
  const pos = Number.isFinite(la) && Number.isFinite(lo) ? '<a href="https://www.norgeskart.no/#!?zoom=12&lat=' + la + '&lon=' + lo + '&project=norgeskart&layers=1002&sok=' + la + ',' + lo + '" target="_blank" rel="noopener">' + la + ', ' + lo + '</a>' : '–';
  return esc([m.version, m.platform + '/' + m.browser + (m.pwa ? ' (app)' : ''), m.w + '×' + m.h + ' @' + m.dpr, m.view + (m.lvl != null ? ' nivå ' + m.lvl : '') + (m.fps ? ' · ' + m.fps + ' fps' : '') + ' · ' + m.quality].join(' · ')) +
    '<br>' + esc([m.boat, m.st, m.port, 'dag ' + Math.floor((m.t || 0) / 1440), m.tut ? 'veiledning: ' + m.tut : null].filter(Boolean).join(' · ')) + ' · ' + pos;
}
// one report's card (the list, and the inbox with its badges in extra)
const fbCard = (r, extra) => '<div class="card fbrow" data-id="' + r.id + '"><h3>' + (Array.isArray(FBC) ? '<label class="fbtick"><input type="checkbox" data-fbpick="' + r.id + '"' + (FBPICK.has(r.id) ? ' checked' : '') + '> #' + r.id + '</label>' : '#' + r.id) + (caseOf(r.id) ? ' <span class="fcmark">Sak #' + caseOf(r.id) + '</span>' : '') + (extra || '') + ' · ' + esc(FBT[r.topic] || r.topic) + (r.rating ? ' · ' + '★'.repeat(r.rating) + '<span class="note">' + '★'.repeat(5 - r.rating) + '</span>' : '') +
      ' <span class="note">· ' + new Date(r.ts).toLocaleString('nb-NO') + ' · ' + esc(String(r.player).slice(-8)) + '</span>' + (r.rewarded ? ' <span class="note">· 🎁 takk-haill sendt</span>' : '') + '</h3><p class="fbbody">' + esc(r.body) + '</p>' +
      (r.img ? (FBIMG[r.id] ? FBIMG[r.id].map(u => '<img class="fbimg" src="' + u + '" alt="">').join('') : '<button data-fbimg="' + r.id + '">' + ((r.nimg || 1) > 1 ? 'Vis ' + r.nimg + ' bilder' : 'Vis bilde (' + r.kb + ' kB)') + '</button>') : '') +
      (r.vids || []).map(v => !v.done ? '<p class="note">Video som ikke kom fram (' + nf(v.mb, 1) + ' MB)</p>' : FBVID[v.path] ? '<video class="fbimg" controls playsinline src="' + esc(FBVID[v.path]) + '"></video><button data-fbvdel="' + esc(v.path) + '">Slett videoen</button>'
        : '<button data-fbvid="' + esc(v.path) + '">Spill av video (' + nf(v.secs, 0) + ' s, ' + nf(v.mb, 1) + ' MB)</button> ').join('') +
      '<p class="note">' + fbMeta(r.meta) + '</p>' + fbAi(r) + '<div class="fbset"><select data-fbst>' + Object.entries(FBS).map(([k, v]) => '<option value="' + k + '"' + (k === r.status ? ' selected' : '') + '>' + v + '</option>').join('') + '</select>' +
      '<textarea data-fbre rows="2" placeholder="Svar til spilleren (vises i appen)">' + esc(r.reply || '') + '</textarea><button data-fbsave="' + r.id + '">Lagre</button></div>' +
      (r.rewarded ? '' : '<p class="note">«Kommer» eller «Fikset» gir spilleren 12 timer med fullt haill som takk (én gang).</p>') + '</div>';
// ---- the inbox (AT5, docs/planer/admin-tilbakemeldinger.md; 20261209250000_fb_inbox.sql): the open cases and the loose reports in
// one list by importance (the weight halved for every week since the newest report; a case weighs as its heaviest report), 50 a
// page. The search asks the database 300 ms after the last key (Magnus: «Remember to add debounce for the search»), and an answer
// older than the newest asked for is thrown away. Status and topic are the ones the batches use (FBF). Until the migration has
// run, the list is the one before.
const INB_KIND = {teknisk:'Feil', 'ønske':'Ønske', balanse:'Balanse', ros:'Ros', 'grunnstøting':'Grunnstøting', uklar:'Uklar'};
const INB_AREA = ['navigasjon', 'grunnstøting', 'fiske', 'båt og utstyr', 'handel og økonomi', 'kart og verden', 'grafikk og ytelse', 'knapper og skjerm', 'veiledning', 'lagring og konto', 'kjøp', 'annet'];
const INB_GH = {none:'Uten issue', open:'Issue åpen', pr:'PR flettet, ikke ute', fixed:'Rettet og ute'};
const INB = {f:{q:'', kind:'', area:'', gh:'', jonas:false}, live:'', pg:0, per:50, d:null, seq:0, busy:false, t:null, focus:false, lag:null};
const inbNk = r => r.kind || ((r.ai && r.ai.note || '').toLowerCase().match(/^\s*([a-zæøå]+)/) || [])[1] || null;
const inbArgs = () => ({q:INB.f.q || null, topic_f:FBF.topic || null, kind_f:INB.f.kind || null, area_f:INB.f.area || null, status_f:FBF.status || null, gh_f:INB.f.gh || null,
  jonas:INB.f.jonas, skip:inbSkip(), pg:INB.pg, per:INB.per});
// what the batches over the list hold, by their rules and the admin's ticks (fbRest's opposite): left out of the inbox
const inbSkip = () => FBF.status === 'new' && FB && FB.rows ? FB.rows.filter(r => r.status === 'new' && !caseOf(r.id) && fbKind(r) && !FBROSOFF.has(r.id)).map(r => r.id) : null;
async function inbLoad(){
  const s = ++INB.seq, a = inbArgs(); INB.busy = true; let d;
  // (the demo answers after a timer like the network does, never inside the render that asked; INB.lag(a) lets admintest delay one)
  try { d = DEMO ? await new Promise(ok => setTimeout(() => ok(inbDemo(a)), INB.lag ? INB.lag(a) : 0)) : await rpc('admin_inbox', a); } catch (e){ d = {err:e.message, missing:/admin_inbox|PGRST202|404/.test(e.message)}; }
  if (s !== INB.seq) return;
  // (a page past the end after a save: the last page; a case made since the cases were read: read them again)
  if (!d.err && d.pg > 0 && !d.items.length && d.total){ INB.pg = Math.ceil(d.total / d.per) - 1; return inbLoad(); }
  if (!d.err && d.items.some(i => i.t === 'case' && !(Array.isArray(FBC) && FBC.some(c => c.id === i.id)))){ await fcLoad(); if (s !== INB.seq) return; }
  INB.busy = false; INB.d = d; if (TAB === 'tilbake') render();
}
// the GitHub state of a case in a few words: «PR #439 · flettet · ute»
function ghBadge(c){
  if (!c.gh_num) return '';
  const t = c.fixed_at ? (c.gh_pr ? 'PR #' + c.gh_pr + ' · flettet · ute' : 'Issue #' + c.gh_num + ' · rettet') : c.gh_pr ? 'PR #' + c.gh_pr + ' · flettet' : c.gh_state === 'not_planned' ? 'Issue #' + c.gh_num + ' · ikke planlagt'
    : c.gh_state === 'completed' ? 'Issue #' + c.gh_num + ' · lukket' : 'Issue #' + c.gh_num + ' · åpen';
  return ' <span class="fcmark inbgh">' + esc(t) + '</span>';
}
const inbBadges = (kind, area, imp) => (INB_KIND[kind] ? ' <span class="fcmark">' + INB_KIND[kind] + '</span>' : '') + (area ? ' <span class="fcmark">' + esc(area) + '</span>' : '') +
  ' <span class="fcmark inbimp" title="Vekten halvert for hver uke siden siste rapport">Viktighet ' + nf(imp, 1) + '</span>';
function inbView(oldBar){
  const o = (m, cur, all) => '<option value="">' + all + '</option>' + Object.entries(m).map(([k, v]) => '<option value="' + esc(k) + '"' + (k === cur ? ' selected' : '') + '>' + esc(v) + '</option>').join('');
  const bar = '<div class="card inbf" id="inb"><input id="inbQ" type="search" maxlength="200" placeholder="Søk i tekst, tittel og notat, eller #123" aria-label="Søk" value="' + esc(INB.live) + '">' + oldBar +
    '<select id="inbKind" aria-label="Type">' + o(INB_KIND, INB.f.kind, 'Alle typer') + '</select><select id="inbArea" aria-label="Område">' + o(Object.fromEntries(INB_AREA.map(a => [a, a])), INB.f.area, 'Alle områder') + '</select>' +
    '<select id="inbGh" aria-label="GitHub">' + o(INB_GH, INB.f.gh, 'GitHub: alle') + '</select><label class="inbj"><input type="checkbox" id="inbJ"' + (INB.f.jonas ? ' checked' : '') + '> Til Jonas: ønsker og balanse</label></div>';
  const d = INB.d;
  if (!d){ if (!INB.busy) inbLoad(); return bar + '<p class="note">Henter …</p>'; }
  if (d.err) return bar + card('Innboksen', '<p class="warn">' + esc(d.err) + '</p>');
  const pages = Math.max(1, Math.ceil(d.total / d.per)), rows = Object.fromEntries((d.rows || []).map(r => [r.id, r])), cs = Object.fromEntries((Array.isArray(FBC) ? FBC : []).map(c => [c.id, c]));
  const list = d.items.map(i => i.t === 'case' ? (cs[i.id] ? '<div class="card inbcase">' + fcCard(cs[i.id], inbBadges(null, null, i.imp) + ghBadge(cs[i.id])) + '</div>' : '')
    : rows[i.id] ? fbCard(rows[i.id], inbBadges(inbNk(rows[i.id]), rows[i.id].area, i.imp)) : '').join('');
  const pager = pages > 1 ? '<p class="fcbtn inbpg"><button data-inbpg="' + (d.pg - 1) + '"' + (d.pg ? '' : ' disabled') + '>Forrige</button> <span class="note">Side ' + (d.pg + 1) + ' av ' + pages + '</span> <button data-inbpg="' + (d.pg + 1) + '"' + (d.pg + 1 < pages ? '' : ' disabled') + '>Neste</button></p>' : '';
  const open = Array.isArray(FBC) ? FBC.length : 0, np = Array.isArray(FBC) ? FBC.filter(fcProp).length : 0;
  return bar + '<p class="note" id="inbN">' + nf(d.total, 0) + ' i innboksen · sortert etter viktighet' + (open ? ' · Saker: ' + nf(open, 0) + ' åpne' + (np ? ' · ' + nf(np, 0) + ' forslag fra agenten' : '') : '') +
    (INB.busy ? ' · henter …' : '') + '</p>' + fcSwitch() + (list || '<p class="note">Ingenting her med disse filtrene.</p>') + pager;
}
// what admin_inbox does, for the demo and admintest
function inbDemo(a){
  const D = fbDemo(), cs = fcDemo().list(false), inCase = new Set(cs.flatMap(c => c.fids)), w = r => r.ai && r.ai.score != null ? +r.ai.score : 2;
  const okR = r => (!a.topic_f || r.topic === a.topic_f) && (!a.area_f || r.area === a.area_f) && (!a.status_f || r.status === a.status_f);
  const qq = String(a.q || '').trim(), qid = /^#\d+$/.test(qq) ? +qq.slice(1) : null, txt = qid != null ? '' : qq.toLowerCase();
  if (qid != null) a = {...a, topic_f:null, kind_f:null, area_f:null, status_f:null, gh_f:null, jonas:false, skip:null};
  const hit = r => !txt || (r.body + ' ' + (r.ai && r.ai.note || '')).toLowerCase().includes(txt), J = k => !a.jonas || k === 'ønske' || k === 'balanse';
  const ghOk = c => !a.gh_f || (a.gh_f === 'none' ? !c.gh_num : a.gh_f === 'open' ? !!c.gh_num && (c.gh_state || 'open') === 'open' && !c.gh_pr && !c.fixed_at : a.gh_f === 'pr' ? !!c.gh_pr && !c.fixed_at : a.gh_f === 'fixed' && !!c.fixed_at);
  const items = [];
  cs.forEach(c => { const R = D.rows.filter(r => c.fids.includes(r.id)), F = c.discord.rows;
    if ((a.topic_f && !R.some(r => r.topic === a.topic_f)) || (a.area_f && !R.some(r => r.area === a.area_f) && !F.some(r => r.omraade === a.area_f)) || (a.status_f && a.status_f !== 'new' && !R.some(r => r.status === a.status_f) && !F.some(r => r.status === a.status_f))) return;
    if ((a.kind_f && c.kind !== a.kind_f) || !J(c.kind) || !ghOk(c)) return;
    if ((qid != null && c.id !== qid && !c.fids.includes(qid)) || (txt && !c.title.toLowerCase().includes(txt) && !String(c.note || '').toLowerCase().includes(txt) && !R.some(hit) && !F.some(r => r.kort.toLowerCase().includes(txt)))) return;
    items.push({t:'case', id:c.id, w:R.length || F.length ? Math.max(...R.map(w), ...F.map(dcVekt)) : 2, last:[...R.map(r => r.ts), ...F.map(r => r.siste)].sort().pop() || c.at || new Date().toISOString(), prop:fcProp(c)}); });
  D.rows.forEach(r => { const k = inbNk(r);
    if (inCase.has(r.id) || !okR(r) || (a.kind_f && k !== a.kind_f) || !J(k) || (a.gh_f && a.gh_f !== 'none')) return;
    if ((a.skip && a.skip.includes(r.id)) || (qid != null && r.id !== qid) || !hit(r)) return;
    items.push({t:'fb', id:r.id, w:w(r), last:r.ts, prop:false}); });
  const now = Date.now(); items.forEach(i => { i.imp = i.w * Math.pow(0.5, (now - Date.parse(i.last)) / 864e5 / 7); });
  items.sort((x, y) => y.prop - x.prop || y.imp - x.imp || (y.last > x.last ? 1 : y.last < x.last ? -1 : 0) || y.id - x.id);
  const per = Math.max(1, Math.min(a.per, 200)), page = items.slice(a.pg * per, a.pg * per + per);
  return {total:items.length, pg:a.pg, per, items:page.map(i => ({...i, w:Math.round(i.w * 10) / 10, imp:Math.round(i.imp * 100) / 100})),
    rows:page.filter(i => i.t === 'fb').map(i => { const r = D.rows.find(x => x.id === i.id); return {...r, kind:inbNk(r)}; })};
}
VIEW.tilbake = () => {
  if (!FB){ fbLoad(); return '<p class="note">Henter …</p>'; }
  if (FB.err) return card('Tilbakemeldinger', '<p class="warn">' + esc(FB.err) + '</p>', 'Er migreringen supabase/migrations/20261005180000_feedback.sql kjørt?');
  const all = Object.values(FB.topics || {}).reduce((a, b) => a + b, 0), inbOld = !!(INB.d && INB.d.missing);
  const oldBar = '<select id="fbT" aria-label="Emne">' + opts(FBT, FBF.topic, 'Alle emner') + '</select> <select id="fbS" aria-label="Status">' + opts(FBS, FBF.status, 'Alle statuser') + '</select> <button id="fbR">Oppdater</button>';
  return '<div class="grid">' + kpi('Tilbakemeldinger', nf(all, 0), nf((FB.status || {}).new || 0, 0) + ' nye') + kpi('Snittkarakter siste 30 dager', FB.rating == null ? '–' : nf(FB.rating, 2) + ' / 5') + kpi('Bilder', nf(FB.mb, 1) + ' MB') + kpi('Video i lagringen', nf(FB.vmb || 0, 1) + ' MB', 'av 1 024 MB på gratisplanen' + (FB.orphans ? ' · ' + FB.orphans + ' uten tilbakemelding <button id="fbOrph">Slett dem</button>' : '')) + '</div>' +
    card('Hva det gjelder', bars(Object.fromEntries(Object.entries(FB.topics || {}).map(([k, v]) => [FBT[k] || k, v])))) +
    (inbOld ? '<div class="card">' + oldBar + '</div>' : '') +
    fbBatches() + (FBDONE ? '<p class="note">' + esc(FBDONE) + '</p>' : '') + (inbOld ? fcView() : inbView(oldBar) + fcBar()) + (!inbOld ? '' :
    (fbRest().length ? fbRest().map(r => fbCard(r)).join('') : '<p class="note">' + (FB.rows.length ? 'Ingen igjen her: resten står i bunkene og sakene over.' : 'Ingen tilbakemeldinger her ennå.') + '</p>') + fcBar());
};
// ---- the batches (09.12.2026, docs/planer/admin-tilbakemeldinger.md AT5a): the game's own grounding reports and the praise that asks
// for nothing, taken out of the list and handled many at a time. Only among the new ones: under another status the list is as it was.
// What a message is: the agent's note decides when it says «grunnstøting», «ros» or «teknisk», «ønske», «balanse» (these stay in the
// list); with any other note («uklar: …» is klynge.py's word for one it could not place) or none, the rules below decide.
// Praise by the rules is a short message where every word is a word of praise or one of the plain words around it («spill», «veldig»,
// «game», «so»): a single other word («forsvant», «lags», «flere», «men») keeps it in the list. So praise in other words is left for a
// person, and a complaint wrapped in praise is never thanked for (the independent check, 09.12.2026, found a list of words to stop on
// letting «Fint spill, båten forsvant» through). The topics klynge.py reads as a fault, a wish or balance (TOPIC_TYPE) are never praise.
const GRUNN = /^\s*\[Grunnstøting\]/;
const ROS_WORD = /^(\p{L}*(bra|gøy|gøyt|gøyalt|morsom|morsomt|morsomme|herlig|digg|kjekt|flott|fantastisk|nydelig|vakker|vakkert|perfekt|koselig|kos)|fin|fint|fine|topp|kul|kult|kule|super|artig|elsker|elske|liker|likar|takk|tusen|nice|great|good|love|loving|lovely|loved|fun|awesome|amazing|cool|beautiful|perfect|excellent|enjoy|enjoying|enjoyed|best|thanks|thank|wow|like|likes|wonderful|brilliant)$/u;
const ROS_FILL = new Set(('spill spillet spel spelet game games det dette den er var blir så veldig kjempe skikkelig utrolig really so very much this it its is s a an the og and ' +
  'å i in to of for et en ei du dere you we vi jeg eg me my min mitt laget lagd made fiske fisking fishing her here havet sea coast kysten grafikk graphics ' +
  'med with nå now alt all keep up fortsett continue work jobb job gjort done arbeid what et ever ser ut look looks just bare helt totally').split(' '));
const ROS_TOPIC_NOT = new Set(['bug', 'perf', 'idea', 'econ', 'fish']);
const ROS_EMOJI = /[👍❤😀😃😍🙂😊🥰]/u;
function rosByRules(b){
  if (b.length > 160 || /\?/.test(b)) return false;
  const w = b.toLowerCase().split(/[^\p{L}]+/u).filter(Boolean);
  return w.every(x => ROS_WORD.test(x) || ROS_FILL.has(x)) && (w.some(x => ROS_WORD.test(x)) || ROS_EMOJI.test(b));
}
function fbKind(r){
  const n = String((r.ai && r.ai.note) || '');
  if (GRUNN.test(String(r.body || '')) || /^\s*grunnst[øo]ting/i.test(n)) return 'grunn';
  if (/^\s*ros\b/i.test(n)) return 'ros';
  if (/^\s*(teknisk|ønske|onske|balanse)/i.test(n) || ROS_TOPIC_NOT.has(r.topic) || (r.rating != null && r.rating < 4) || r.img || (r.vids || []).length) return null;
  return rosByRules(String(r.body || '')) ? 'ros' : null;
}
const fbNew = () => FB.rows.filter(r => r.status === 'new' && !caseOf(r.id));
// the praise Magnus took the tick away from, kept in this browser so a reload does not put it back in the batch; it stands in the list
// as well, to be answered on its own
const FBROSOFF = new Set((() => { try { return JSON.parse(localStorage.getItem('dsbRosOff') || '[]'); } catch (e){ return []; } })());
const rosOffKeep = () => { try { localStorage.setItem('dsbRosOff', JSON.stringify([...FBROSOFF].slice(-2000))); } catch (e){} };
const fbRest = () => FBF.status === 'new' ? FB.rows.filter(r => r.status === 'new' && !caseOf(r.id) && (!fbKind(r) || FBROSOFF.has(r.id))) : FB.rows;
// the two replies to praise, kept in this browser once changed; the player gets the one in their language (meta.lang, else Norwegian)
const ROS0 = {no:'Tusen takk for de gode ordene! Det betyr mye for oss. God fangst!', en:'Thank you so much for the kind words! It means a lot to us. Tight lines!'};
const rosTxt = () => { try { return {...ROS0, ...JSON.parse(localStorage.getItem('dsbRos') || '{}')}; } catch (e){ return ROS0; } };
const rosLang = r => /^en/i.test(String((r.meta || {}).lang || '')) ? 'en' : 'no';
// the grounding report's fields: meta.ag from the game (ui/06e-feedback.js agSend); the words in the body for a report without it.
// The place only as two numbers within the earth's bounds: meta.ag comes from the player, and ag_put checks only that it is an object
const AGHOW = {leia:'Autonav i leia', route:'Ruta', 'return':'På vei hjem', ops:'Oppdrag', helm:'Ved roret', sleep:'Sov', drift:'Drev'};
const latLon = v => Array.isArray(v) && v.length === 2 && v.every(Number.isFinite) && Math.abs(v[0]) <= 90 && Math.abs(v[1]) <= 180 ? v : null;
function agOf(r){ const m = r.meta || {}, a = m.ag || {}, b = String(r.body || '');
  const ans = a.ans || (/Ja, spillets feil/.test(b) ? 'ja' : /Nei, min feil/.test(b) ? 'nei' : /Vet ikke/.test(b) ? 'vet' : 'ingen');
  const how = String(a.how || ((/Styrt av: (\w+)/.exec(b) || [])[1]) || '?');
  return {ans, how, at:latLon(a.at) || latLon(m.pos)}; }
const tally = (l, f) => l.reduce((o, x) => { const k = f(x); o[k] = (o[k] || 0) + 1; return o; }, {});
const mapLink = (la, lo, t) => '<a href="https://www.norgeskart.no/#!?zoom=12&lat=' + la + '&lon=' + lo + '&project=norgeskart&layers=1002&sok=' + la + ',' + lo + '" target="_blank" rel="noopener">' + esc(t) + '</a>';
// one batch saving at a time; its button says how far it has come, also when the page is drawn again meanwhile
let FBRUN = null;
const runBtn = (id, label, n) => '<button class="p" id="' + id + '"' + (FBRUN || !n ? ' disabled' : '') + '>' + (FBRUN && FBRUN.id === id ? 'Lagrer ' + FBRUN.k + ' av ' + FBRUN.n + ' …' : label) + '</button>';
function fbBatches(){
  if (FBF.status !== 'new') return '';
  const nw = fbNew(), ag = nw.filter(r => fbKind(r) === 'grunn'), ros = nw.filter(r => fbKind(r) === 'ros'), on = ros.filter(r => !FBROSOFF.has(r.id)), t = rosTxt();
  let h = FB.rows.length >= 500 ? '<p class="note">Viser de 500 nyeste nye (taket i databasekallet). Når bunkene er tatt, gir «Oppdater» de neste.</p>' : '';
  if (ag.length){ const A = ag.map(agOf), by = tally(A, a => a.ans), how = tally(A, a => a.how), game = A.filter(a => a.ans === 'ja');
    // the places to about a kilometre (two decimals), the five with the most
    const pl = Object.entries(tally(A.filter(a => a.at), a => a.at[0].toFixed(2) + ',' + a.at[1].toFixed(2))).sort((x, y) => y[1] - x[1]).slice(0, 5);
    h += card('Grunnstøtinger: ' + nf(ag.length, 0) + ' nye',
      '<p class="note">Spillet sender dem selv etter hver grunnstøting, med spillerens svar. De besvares ikke én og én; stedene hører til Autonav og kartet.</p>' +
      '<div class="grid">' + kpi('Spillets feil', nf(by.ja || 0, 0), nf(game.filter(a => a.how === 'leia' || a.how === 'route').length, 0) + ' av dem med Autonav eller ruta') +
        kpi('Min feil', nf(by.nei || 0, 0)) + kpi('Vet ikke eller ikke svart', nf((by.vet || 0) + (by.ingen || 0), 0)) + '</div>' +
      '<h3>Styrt av</h3>' + bars(Object.fromEntries(Object.entries(how).sort((x, y) => y[1] - x[1]).map(([k, v]) => [AGHOW[k] || k, v]))) +
      '<h3>Flest på samme sted</h3><p>' + (pl.length ? pl.map(([k, n]) => { const [la, lo] = k.split(','); return mapLink(la, lo, la + ', ' + lo) + ' · ' + n; }).join('<br>') : '–') + '</p>' +
      '<p>' + runBtn('fbAgAll', 'Merk alle ' + nf(ag.length, 0) + ' lest', ag.length) + '</p>');
  }
  if (ros.length) h += card('Ros: ' + nf(ros.length, 0) + ' nye',
    '<p class="note">Funnet av agentens notat, eller av reglene: god karakter eller ingen, ikke en feil, et ønske eller balanse, ingen bilder, og bare rosende ord og småord, uten spørsmål. Ta bort haken på det som ikke hører hjemme her; det blir stående i lista under, også etter at siden er lastet på nytt. Svaret går med status «Lest», uten takk-haill og uten push.</p>' +
    '<div class="fbset"><label class="note">Norsk</label><textarea id="rosNo" rows="2">' + esc(t.no) + '</textarea></div>' +
    '<div class="fbset"><label class="note">English</label><textarea id="rosEn" rows="2">' + esc(t.en) + '</textarea></div>' +
    '<div class="fbros">' + ros.map(r => '<label><input type="checkbox" data-rosid="' + r.id + '"' + (FBROSOFF.has(r.id) ? '' : ' checked') + '> <span class="note">#' + r.id + ' · ' + rosLang(r) + (r.rating ? ' · ' + r.rating + '★' : '') + '</span> ' + esc(r.body) + '</label>').join('') + '</div>' +
    '<p>' + runBtn('rosSend', 'Svar ' + nf(on.length, 0), on.length) + '</p>');
  return h;
}
// many at once through the same call as one (admin_feedback_set), four at a time; a row that fails stays new, and the count says so
async function fbBulk(id, list, st, answerOf){
  if (FBRUN) return; FBRUN = {id, n:list.length, k:0}; let i = 0, done = 0, bad = 0; render();
  const one = async () => { while (i < list.length){ const r = list[i++], a = answerOf(r);
    try { if (!DEMO) await rpc('admin_feedback_set', {fid:r.id, st, answer:a}); fbPut(r, st, a); done++; } catch (e){ bad++; }
    FBRUN.k = done + bad; const b = $('#' + id); if (b) b.textContent = 'Lagrer ' + FBRUN.k + ' av ' + FBRUN.n + ' …'; } };
  try { await Promise.all([0, 1, 2, 3].map(one)); } finally { FBRUN = null; }
  FBDONE = nf(done, 0) + ' lagret' + (bad ? ', ' + nf(bad, 0) + ' feilet og står fortsatt som nye' : '') + '.'; INB.d = null; INB.busy = false; render();
}
// what the feedback agent noted (tools/feedback/RUTINE.md): its weight and note, and the status and reply it suggests; «Bruk forslaget»
// only fills them in, Jonas saves
// the links to the pull requests the agent opened, clickable (the text is escaped first; only github.com links)
const links = t => t.replace(/https:\/\/github\.com\/[\w.\/#-]+/g, u => '<a href="' + u + '" target="_blank" rel="noopener">' + u.replace(/^https:\/\/github\.com\/[^/]+\/FishyBusiness-\/pull\//, 'PR #') + '</a>');
function fbAi(r){
  const a = r.ai; if (!a) return '';
  return '<div class="fbai"><b>Agenten</b>' + (a.score != null ? ' · vekt ' + nf(a.score, 1) : '') + (a.status ? ' · foreslår «' + esc(FBS[a.status] || a.status) + '»' : '') +
    '<p class="fbbody">' + links(esc(a.note || '')) + '</p>' + (a.reply ? '<p class="fbbody note">Svarforslag: ' + esc(a.reply) + '</p>' : '') +
    (a.reply || a.status ? '<button data-fbai="' + r.id + '">Bruk forslaget</button>' : '') + '</div>';
}
// ---- the cases (09.12.2026, AT1 of docs/planer/admin-tilbakemeldinger.md; supabase/migrations/20261209120000_fb_case.sql): feedback
// about the same thing gathered under a title, so it is handled once (and, from AT6 on, given one GitHub issue). Tick feedback in the
// list, then «Lag sak» or «Legg i sak»; a feedback in a case leaves the loose list under «Ny» and stands under its case above it.
// admin_feedback does not know the cases: the page puts them on the rows from admin_cases' fids.
let FBC = null; const FBPICK = new Set(), FCKIND = {teknisk:'Feil', 'ønske':'Ønske', balanse:'Balanse', uklar:'Uklar'};
let FBSW = null;   // the switches (admin_switches_get, 20261209220000_fb_case_gh.sql); null before that migration
// a case becomes a GitHub issue through the Edge Function admin-github (AT6): the button only when its key is set (GET ready), «Foreslå
// tekst» only when the Claude key is (GET ai); FBDR the routine's proposals (admin_case_drafts), which the summary opens with
let GHREADY = false, GHAI = false, FBDR = {};
async function ghFn(method, body){
  await fresh(); const r = await fetch(CFG.supabaseUrl.replace(/\/$/, '') + '/functions/v1/admin-github', {method, headers:{'Content-Type':'application/json', apikey:CFG.supabaseAnon, Authorization:'Bearer ' + SES.access_token}, body:body ? JSON.stringify(body) : undefined});
  const j = await r.json().catch(() => ({})); if (!r.ok) throw new Error(j.error || ('HTTP ' + r.status)); return j;
}
async function fcLoad(){
  // (side by side: the function's start-up does not hold up the cases)
  const t = f => Promise.resolve().then(f);
  const [sw, gh, cs, dr] = await Promise.allSettled([t(() => DEMO ? fcDemo().switches() : rpc('admin_switches_get', {})), t(() => DEMO ? {ready:true, ai:true} : ghFn('GET')),
    t(() => DEMO ? fcDemo().list(false) : rpc('admin_cases', {closed:false})), t(() => DEMO ? fcDemo().drafts() : rpc('admin_case_drafts', {}))]);
  FBSW = sw.status === 'fulfilled' ? sw.value : null;
  GHREADY = gh.status === 'fulfilled' && !!gh.value.ready; GHAI = gh.status === 'fulfilled' && !!gh.value.ai;
  FBDR = dr.status === 'fulfilled' && dr.value || {};
  FBC = cs.status === 'fulfilled' ? cs.value : {err:cs.reason.message, missing:/admin_cases|PGRST202|404/.test(cs.reason.message)};
}
let FCOF = null, FCOFsrc = null;
// what was saved, on the row shown and, in the demo, on the demo's own row (its list is copies, as the database's is)
function fbPut(r, st, answer){ const v = {status:st, reply:String(answer || '').trim() || null}; Object.assign(r, v); if (DEMO){ const d = fbDemo().rows.find(x => x.id === r.id); if (d) Object.assign(d, v); } }
function caseOf(fid){ if (!Array.isArray(FBC)) return null; if (FCOFsrc !== FBC){ FCOF = {}; FBC.forEach(c => c.fids.forEach(f => { FCOF[f] = c.id; })); FCOFsrc = FBC; } return FCOF[fid] || null; }
const fcCall = (fn, args) => DEMO ? fcDemo()[fn === 'admin_switch_set' ? 'switch' : fn.replace('admin_case_', '')](args) : rpc(fn, args);
// one case's card (the list of cases, and the inbox with its badges in extra); prop: an agent's proposal the admin has not taken
const fcProp = c => c.by === 'agent' && !c.ok_at;
// the findings from Discord in it stand by themselves (fase 2b of docs/planer/discord-lytting.md): their writers are never added to the
// players, since the one who wrote there may be one of them
const fcDc = c => c.discord || {n:0, meldinger:0, skrivere:0, last:null, rows:[]};
function fcCard(c, extra){
  const prop = fcProp, L = Array.isArray(FBC) ? FBC : [], D = fcDc(c), last = [c.last, D.last].filter(Boolean).sort((a, b) => Date.parse(a) - Date.parse(b)).pop();
  return '<details class="fbcase' + (prop(c) ? ' prop' : '') + '" data-fc="' + c.id + '"><summary><b>Sak #' + c.id + ' · ' + esc(c.title) + '</b> <span class="fcmark">' + esc(FCKIND[c.kind] || c.kind) + '</span>' + (prop(c) ? ' <span class="fcmark fcprop">Forslag</span>' : '') + (c.gh_num ? ' <span class="fcmark">GitHub #' + c.gh_num + '</span>' : '') + (extra || '') + ' <span class="note">· ' +
      (c.fids.length || !D.n ? nf(c.fids.length, 0) + ' meldinger fra ' + nf(c.players, 0) + ' spillere' + (D.n ? ' · ' : '') : '') + (D.n ? 'fra Discord: ' + nf(D.n, 0) + ' funn, ' + dcAntall(D) : '') + (last ? ' · sist ' + new Date(last).toLocaleDateString('nb-NO') : '') + '</span></summary>' +
    '<div class="fbset"><input data-fctitle value="' + esc(c.title) + '" maxlength="200" aria-label="Tittel"><select data-fckind>' + Object.entries(FCKIND).map(([k, v]) => '<option value="' + k + '"' + (k === c.kind ? ' selected' : '') + '>' + v + '</option>').join('') + '</select></div>' +
    '<div class="fbset"><textarea data-fcnote rows="2" maxlength="4000" placeholder="Notat: hva saken gjelder, uten spillernes ord (blir teksten i GitHub-saken)">' + esc(c.note || '') + '</textarea></div>' +
    '<p class="fcbtn">' + (prop(c) ? '<button class="p" data-fcok="' + c.id + '">Godta</button> <button data-fcdrop="' + c.id + '">Løs opp</button> ' : '') + '<button data-fcsave="' + c.id + '">Lagre</button> <button data-fcclose="' + c.id + '">Lukk saken</button>' +
      (L.length > 1 && 'ok_at' in c ? ' <span class="fcmerge"><select data-fcinto aria-label="Slå sammen med">' + L.filter(o => o.id !== c.id).map(o => '<option value="' + o.id + '">Sak #' + o.id + ' ' + esc(o.title.slice(0, 40)) + '</option>').join('') + '</select> <button data-fcmerge="' + c.id + '">Flytt alt dit</button></span>' : '') + '</p>' + fcGhBox(c) + fcReplyBox(c) +
    '<div class="fcrows">' + c.rows.map(r => '<div class="fcrow"><label class="fbtick"><input type="checkbox" data-fbpick="' + r.id + '"' + (FBPICK.has(r.id) ? ' checked' : '') + '><span class="note">#' + r.id + ' · ' + esc(FBS[r.status] || r.status) + ' · ' + esc(FBT[r.topic] || r.topic) + '</span></label> ' + (fcOdd(c, r) ? '<span class="fcmark fcodd">Notert: ' + esc(r.nk) + '</span> ' : '') + esc(r.body) +
      ' <button data-fctake="' + r.id + '">Ta ut</button></div>').join('') +
      D.rows.map(r => '<div class="fcrow fcbtn"><span class="fcmark">Discord</span> <span class="note">#' + esc(r.kanal) + ' · ' + esc(FBS[r.status] || r.status) + ' · alvor ' + nf(r.alvor, 0) + ' · ' + dcAntall(r) + '</span> ' + esc(r.kort) + ' ' + dcLenke(r) +
        ' <button data-fcdcut="' + r.id + '">Ta ut</button></div>').join('') + '</div></details>';
}
function fcView(){
  if (!FBC) return '';
  if (FBC.err) return card('Saker', '<p class="note">' + (FBC.missing ? 'Sakene kommer når migreringen supabase/migrations/20261209120000_fb_case.sql er kjørt.' : esc(FBC.err)) + '</p>');
  const sw = fcSwitch();
  if (!FBC.length) return sw ? card('Saker', sw) : '';
  // (the agent's proposals first, since they wait for the admin; 20261209180000_fb_case_agent.sql)
  const prop = fcProp, L = [...FBC].sort((a, b) => prop(b) - prop(a)), np = L.filter(prop).length;
  return card('Saker: ' + nf(FBC.length, 0) + ' åpne' + (np ? ' · ' + nf(np, 0) + ' forslag fra agenten' : ''), sw + L.map(c => fcCard(c)).join(''));
}
// the case's GitHub issue (AT4/AT7, 20261209220000_fb_case_gh.sql): made from the case (AT6) or linked by hand; every hour
// tools/triage/klynge.py --belonn reads it, and when the PR that closed it is on main everyone in the case is answered «fixed» once
const GH_REPO = 'https://github.com/Grubleriet-AS/FishyBusiness-';
// the GitHub sync on or off (Magnus 09.12.2026: «Id like tooling to stop and start the gihub sync too»): off, the database gives the
// routine no cases and refuses its answers; on again, what happened on GitHub meanwhile is taken at the next hour
function fcSwitch(){
  const g = FBSW && FBSW.gh_sync; if (!g) return '';
  const when = g.at ? ' siden ' + new Date(g.at).toLocaleString('nb-NO', {dateStyle:'short', timeStyle:'short'}) : '';
  return '<p class="fcsw fcbtn">GitHub-synk: <b class="' + (g.on ? 'good' : 'bad') + '">' + (g.on ? 'på' : 'av') + '</b><span class="note">' + when +
    (g.on ? ' · hver time følges sakenes issues, og alle i en sak får svar når rettingen er hos spillerne' : ' · ingen saker følges, og ingen får svar fra GitHub') + '</span> ' +
    '<button id="ghSw" data-on="' + (g.on ? '0' : '1') + '">' + (g.on ? 'Slå av' : 'Slå på') + '</button></p>' + fcAutoSwitch();
}
// the answers that go by themselves on or off (G3, 11.12.2026; 20261211120000_fb_auto.sql): off, the database answers and closes nothing
// whatever the routine does, and no deploy is needed. The line is not drawn before that migration has run (no auto_svar in the answer)
function fcAutoSwitch(){
  const g = FBSW && FBSW.auto_svar; if (!g) return '';
  const when = g.at ? ' siden ' + new Date(g.at).toLocaleString('nb-NO', {dateStyle:'short', timeStyle:'short'}) : '';
  return '<p class="fcsw fcbtn">Automatiske svar: <b class="' + (g.on ? 'good' : 'bad') + '">' + (g.on ? 'på' : 'av') + '</b><span class="note">' + when +
    (g.on ? ' · ros, grunnstøtinger, ønsker i en sak og spørsmål med svar i FAQ-en besvares av rutinen, og meldinger eldre enn 30 dager lukkes uten svar; penger, kjøp, konto og alt som lover noe, venter på deg'
          : ' · rutinen svarer ingen og lukker ingenting; alle svar venter på deg') + '</span> ' +
    '<button id="autoSw" data-on="' + (g.on ? '0' : '1') + '">' + (g.on ? 'Slå av' : 'Slå på') + '</button></p>';
}
function fcGhState(c){
  if (!c.gh_num) return 'Ikke koblet til GitHub.';
  const is = '<a href="' + GH_REPO + '/issues/' + c.gh_num + '" target="_blank" rel="noopener">Issue #' + c.gh_num + '</a>';
  if (c.gh_state === 'completed' && c.gh_pr) return is + ' · lukket av <a href="' + GH_REPO + '/pull/' + c.gh_pr + '" target="_blank" rel="noopener">PR #' + c.gh_pr + '</a> · på testadressen, ikke hos spillerne ennå. Alle i saken får svar når den er sluppet.';
  if (c.gh_state === 'completed') return is + ' · lukket uten en flettet PR: svar alle for hånd under.';
  return is + ' · åpen. Når den lukkes av en PR som er sluppet, får alle i saken svar («rettet nå») og takk-haill én gang per spiller.';
}
function fcGhBox(c){
  if (!('gh_pr' in c)) return '';
  const dr = FBDR[c.id];
  const make = GHREADY && !c.gh_num ? '<details class="fcis"><summary>Lag issue på GitHub</summary><p class="note">Repoet er offentlig: skriv med egne ord, aldri spillernes tekst. Issuen kobles til saken, og alle i saken får svar når den er rettet og sluppet.</p>' +
    '<div class="fbset"><input data-fcist maxlength="120" value="' + esc(String(c.title || '').slice(0, 120)) + '" aria-label="Tittel på issuen"></div>' +
    '<div class="fbset"><textarea data-fcisb rows="6" maxlength="3000" placeholder="Hva spillerne melder eller ønsker, med egne ord" aria-label="Sammendrag">' + esc(dr ? dr.text : '') + '</textarea></div>' +
    '<p class="note" data-fcair>' + (dr ? 'Forslag fra rutinen ' + new Date(dr.at).toLocaleString('nb-NO') + ', ut fra meldingene i saken: les det og rett det før du sender.' : '') + '</p>' +
    '<p class="fcbtn"><button class="p" data-fcis="' + c.id + '">Lag issuen</button>' + (GHAI ? ' <button data-fcai="' + c.id + '">Foreslå tekst</button>' : '') + '</p></details>' : '';
  return '<div class="fcgh"><span class="note">' + fcGhState(c) + '</span>' + make + '<p class="fcbtn"><input data-fcghn type="number" min="1" inputmode="numeric" placeholder="Issue-nummer" value="' + (c.gh_num || '') + '" aria-label="GitHub-issue">' +
    ' <button data-fcgh="' + c.id + '">' + (c.gh_num ? 'Endre' : 'Koble') + '</button>' + (c.gh_num ? ' <button data-fcghoff="' + c.id + '">Fjern koblingen</button>' : '') + '</p></div>';
}
// a report the routine noted as something else than the case is (noted again after it was grouped): the admin sees it and moves it
const fcOdd = (c, r) => (c.kind === 'ønske' || c.kind === 'balanse') && r.nk && !['ønske', 'onske', 'balanse'].includes(r.nk);
// the same answer to everyone in the case (admin_case_reply, 20261209180000_fb_case_agent.sql): the English one to a player whose game is
// in English; «Kommer» and «Fikset» give the takk-haill once per player. The texts are kept in the browser as for the praise (dsbCaseSvar).
const FCSVAR = (() => { try { return JSON.parse(localStorage.getItem('dsbCaseSvar')) || {}; } catch (e){ return {}; } })();
function fcReplyBox(c){
  if (!('ok_at' in c)) return '';
  const D = fcDc(c), dn = D.rows.filter(r => r.status !== 'no').length;
  if (!c.rows.length && D.n) return '<div class="fcreply"><span class="note">Saken har bare funn fra Discord, så ingen kan få svar i spillet. Det må sies i kanalen.</span></div>';
  const n = c.rows.filter(r => r.status !== 'no').length, en = c.rows.filter(r => r.status !== 'no' && /^en/.test(r.lang || '')).length;
  return '<div class="fcreply"><b>Svar alle i saken</b> <span class="note">' + nf(n, 0) + ' meldinger, ' + nf(en, 0) + ' på engelsk</span>' +
    '<div class="fbset"><textarea data-fcnb rows="2" maxlength="2000" placeholder="Svaret på norsk">' + esc(FCSVAR.nb || '') + '</textarea></div>' +
    '<div class="fbset"><textarea data-fcen rows="2" maxlength="2000" placeholder="The answer in English (empty: the Norwegian one to everyone)">' + esc(FCSVAR.en || '') + '</textarea></div>' +
    '<p class="fcbtn"><select data-fcst aria-label="Status"><option value="seen">Lest</option><option value="planned">Kommer</option><option value="fixed">Fikset</option></select> <button class="p" data-fcreply="' + c.id + '"' + (n ? '' : ' disabled') + '>Svar ' + nf(n, 0) + '</button>' +
    ' <span class="note">«Kommer» og «Fikset» gir takk-haill én gang per spiller.' + (dn ? ' Funnene fra Discord får samme status, men ingen der får svaret.' : '') + '</span></p></div>';
}
function fcBar(){
  if (!Array.isArray(FBC)) return '';
  return '<div class="fbpick" id="fbPick"' + (FBPICK.size ? '' : ' hidden') + '><b id="fcN">' + nf(FBPICK.size, 0) + ' valgt</b>' + ' <button id="fcClr">Fjern valget</button>' +
    '<input id="fcTitle" maxlength="200" placeholder="Tittel på en ny sak"><select id="fcKind">' + Object.entries(FCKIND).map(([k, v]) => '<option value="' + k + '">' + v + '</option>').join('') + '</select><button class="p" id="fcNew">Lag sak</button>' +
    (FBC.length ? '<select id="fcTo" aria-label="Sak">' + FBC.map(c => '<option value="' + c.id + '">Sak #' + c.id + ' ' + esc(c.title.slice(0, 40)) + '</option>').join('') + '</select><button id="fcAdd">Legg i sak</button>' : '') +
    // (AT5: status and reply for all of them at once; an empty reply keeps each one's own)
    '<span class="fbpickst"><select id="fbPickSt" aria-label="Status for de valgte">' + Object.entries(FBS).map(([k, v]) => '<option value="' + k + '"' + (k === 'seen' ? ' selected' : '') + '>' + v + '</option>').join('') + '</select>' +
    '<input id="fbPickRe" maxlength="2000" placeholder="Svar til alle de valgte (tomt: hvert sitt svar står)" aria-label="Svar til de valgte"><button id="fbPickSave">Lagre status og svar</button></span>' +
    '</div>';
}
// (the list again too: closing a case marks its new feedback seen, and a case taken apart gives the loose list its feedback back)
async function fcDo(fn, args){ try { await fcCall(fn, args); FB = null; DC = null; } catch (e){ alert(e.message); } render(); }
function fcWire(){
  const bar = $('#fbPick'), cnt = () => { if (!bar) return; bar.hidden = !FBPICK.size; $('#fcN').textContent = nf(FBPICK.size, 0) + ' valgt'; };
  document.querySelectorAll('[data-fbpick]').forEach(c => c.onchange = () => { const id = +c.dataset.fbpick; if (c.checked) FBPICK.add(id); else FBPICK.delete(id); cnt(); });
  if ($('#fcNew')) $('#fcNew').onclick = () => { const t = $('#fcTitle').value.trim(); if (!t){ $('#fcTitle').focus(); return; } fcDo('admin_case_new', {title:t, kind:$('#fcKind').value, fids:[...FBPICK]}); };
  if ($('#fcAdd')) $('#fcAdd').onclick = () => fcDo('admin_case_add', {cid:+$('#fcTo').value, fids:[...FBPICK]});
  if ($('#fbPickSave')) $('#fbPickSave').onclick = async () => {
    const st = $('#fbPickSt').value, re = $('#fbPickRe').value.trim(), ids = [...FBPICK], n = ids.length;
    if (!n || !confirm('Sett «' + FBS[st] + '» på ' + nf(n, 0) + (n === 1 ? ' tilbakemelding' : ' tilbakemeldinger') + (re ? ' med samme svar' : '') + '?' +
      (st === 'planned' || st === 'fixed' ? ' Hver spiller som ikke har fått det, får 12 timer med fullt haill som takk.' : ''))) return;
    // (an empty reply keeps each one's own, read from the database: a report in a case or on another page is not loaded here)
    let had = {};
    if (!re) try { had = DEMO ? Object.fromEntries(ids.map(i => [i, (fbDemo().rows.find(r => r.id === i) || {}).reply || null])) : await rpc('admin_feedback_replies', {ids}); } catch (e){ alert(e.message); return; }
    const pool = [...((INB.d && INB.d.rows) || []), ...((FB && FB.rows) || [])], list = ids.map(id => pool.find(r => r.id === id) || {id});
    await fbBulk('fbPickSave', list, st, r => re || had[r.id] || '');
    FBPICK.clear(); render(); };
  if ($('#fcClr')) $('#fcClr').onclick = () => { FBPICK.clear(); document.querySelectorAll('[data-fbpick]').forEach(c => { c.checked = false; }); cnt(); };
  document.querySelectorAll('[data-fcsave]').forEach(b => b.onclick = () => { const d = b.closest('.fbcase');
    fcDo('admin_case_set', {cid:+b.dataset.fcsave, title:d.querySelector('[data-fctitle]').value, kind:d.querySelector('[data-fckind]').value, note:d.querySelector('[data-fcnote]').value}); });
  document.querySelectorAll('[data-fcclose]').forEach(b => b.onclick = () => { if (confirm('Lukke saken? De nye tilbakemeldingene og funnene i den merkes lest, uten svar.')) fcDo('admin_case_set', {cid:+b.dataset.fcclose, status:'closed'}); });
  document.querySelectorAll('[data-fctake]').forEach(b => b.onclick = () => fcDo('admin_case_take', {fids:[+b.dataset.fctake]}));
  document.querySelectorAll('[data-fcdcut]').forEach(b => b.onclick = () => { fcDo('admin_discord_ut', {fid:+b.dataset.fcdcut}); });
  document.querySelectorAll('[data-fcreply]').forEach(b => b.onclick = async () => { const d = b.closest('.fbcase'), nb = d.querySelector('[data-fcnb]').value.trim(), en = d.querySelector('[data-fcen]').value.trim(), st = d.querySelector('[data-fcst]').value;
    if (!nb){ d.querySelector('[data-fcnb]').focus(); return; }
    if (!confirm('Sende svaret til alle i sak #' + b.dataset.fcreply + ' med status «' + FBS[st] + '»?')) return;
    FCSVAR.nb = nb; FCSVAR.en = en; try { localStorage.setItem('dsbCaseSvar', JSON.stringify(FCSVAR)); } catch (e){}
    b.disabled = true; b.textContent = 'Sender …';
    try { const r = await fcCall('admin_case_reply', {cid:+b.dataset.fcreply, st, nb, en:en || null}); FBDONE = 'Sak #' + b.dataset.fcreply + ': svarte ' + nf(r.n, 0) + ' meldinger fra ' + nf(r.players, 0) + ' spillere.' + (r.discord ? ' ' + nf(r.discord, 0) + ' funn fra Discord fikk samme status.' : ''); FB = null; DC = null; }
    catch (e){ alert(e.message); } render(); });
  if ($('#ghSw')) $('#ghSw').onclick = () => { const on = $('#ghSw').dataset.on === '1';
    if (confirm(on ? 'Slå på GitHub-synken? Det som har skjedd på GitHub imens, tas ved neste time.' : 'Slå av GitHub-synken? Ingen saker følges, og ingen får svar fra GitHub før den slås på.'))
      fcDo('admin_switch_set', {name:'gh_sync', on_:on}); };
  if ($('#autoSw')) $('#autoSw').onclick = () => { const on = $('#autoSw').dataset.on === '1';
    if (confirm(on ? 'Slå på de automatiske svarene? Rutinen svarer igjen fra neste time.' : 'Slå av de automatiske svarene? Rutinen svarer ingen og lukker ingenting før de slås på.'))
      fcDo('admin_switch_set', {name:'auto_svar', on_:on}); };
  document.querySelectorAll('[data-fcgh]').forEach(b => b.onclick = () => { const v = +b.closest('.fcgh').querySelector('[data-fcghn]').value;
    if (!(v >= 1)){ b.closest('.fcgh').querySelector('[data-fcghn]').focus(); return; } fcDo('admin_case_gh', {cid:+b.dataset.fcgh, num:Math.floor(v)}); });
  document.querySelectorAll('[data-fcghoff]').forEach(b => b.onclick = () => fcDo('admin_case_gh', {cid:+b.dataset.fcghoff, num:null}));
  document.querySelectorAll('[data-fcis]').forEach(b => b.onclick = async () => { const box = b.closest('.fcis'), cid = +b.dataset.fcis,
      title = box.querySelector('[data-fcist]').value, body = box.querySelector('[data-fcisb]').value;
    b.disabled = true;
    try { const r = DEMO ? fcDemo().issue({cid, title, body}) : await ghFn('POST', {cid, title, body}); FBDONE = 'Sak #' + cid + ': issue #' + r.num + (r.reused ? ' fantes alt (laget for noen minutter siden) og er koblet til saken.' : ' er laget på GitHub og koblet til saken.'); FB = null; }
    catch (e){ alert(e.message); b.disabled = false; return; }
    render(); });
  // Claude's proposal (admin-github with draft): into the summary, with which players it repeats; never sent by itself
  document.querySelectorAll('[data-fcai]').forEach(b => b.onclick = async () => { const box = b.closest('.fcis'), cid = +b.dataset.fcai, ta = box.querySelector('[data-fcisb]'), t0 = b.textContent;
    if (ta.value.trim() && !confirm('Bytte ut sammendraget med et nytt forslag fra Claude?')) return;
    b.disabled = true; b.textContent = 'Claude skriver …';
    try { const r = DEMO ? fcDemo().propose({cid}) : await ghFn('POST', {cid, draft:true}); ta.value = r.text;
      box.querySelector('[data-fcair]').textContent = (r.repeats || []).length ? 'Forslaget gjentar ord fra ' + r.repeats.map(i => '#' + i).join(', ') + ': skriv om de delene, ellers blir issuen avvist.' : 'Forslag fra Claude, ut fra meldingene i saken: les det og rett det før du sender.'; }
    catch (e){ alert(e.message); }
    b.disabled = false; b.textContent = t0; });
  // (the note under the summary is about the proposal: gone once the admin writes it over)
  document.querySelectorAll('[data-fcisb]').forEach(t => t.oninput = () => { const n = t.closest('.fcis').querySelector('[data-fcair]'); if (n) n.textContent = ''; });
  document.querySelectorAll('[data-fcok]').forEach(b => b.onclick = () => fcDo('admin_case_ok', {cid:+b.dataset.fcok}));
  document.querySelectorAll('[data-fcdrop]').forEach(b => b.onclick = () => { if (confirm('Løse opp forslaget? Meldingene går tilbake i lista, og agenten legger dem ikke i en sak igjen.')) fcDo('admin_case_drop', {cid:+b.dataset.fcdrop}); });
  document.querySelectorAll('[data-fcmerge]').forEach(b => b.onclick = () => { const into = +b.closest('.fbcase').querySelector('[data-fcinto]').value;
    if (confirm('Flytte alle meldingene i sak #' + b.dataset.fcmerge + ' til sak #' + into + ' og ta bort sak #' + b.dataset.fcmerge + '?')) fcDo('admin_case_merge', {into_id:into, from_id:+b.dataset.fcmerge}); });
}
// the demo's cases, doing what the database functions do (and refusing what they refuse), on the demo's pile; one case to start with
let FCD = null;
function fcDemo(){
  if (FCD) return FCD;
  const rows = () => fbDemo().rows, of = new Map(), skip = new Set(), cases = [], when = () => new Date().toISOString(), SW = {on:true, at:null, by:null}, SWA = {on:false, at:null, by:'migrering'}, DR = {}; let next = 1;
  const open = cid => cases.find(c => c.id === cid && c.status === 'open'), funn = cid => dcDemo().rows.filter(r => r.case === cid), F = fid => dcDemo().rows.find(r => r.id === fid);
  FCD = {
    list:closed => cases.filter(c => closed || c.status === 'open').map(c => { const R = rows().filter(r => of.get(r.id) === c.id);
      return {gh_pr:null, ...c, fids:R.map(r => r.id), players:new Set(R.map(r => r.player)).size, last:R.length ? R[0].ts : null, ok_at:c.ok_at, rows:R.map(r => ({id:r.id, ts:r.ts, status:r.status, topic:r.topic, rating:r.rating, body:r.body, reply:r.reply, lang:(r.meta || {}).lang || null,
        nk:((r.ai && r.ai.note || '').toLowerCase().match(/^\s*([a-zæøå]+)/) || [])[1] || null})),
        discord:(L => ({n:L.length, meldinger:L.reduce((a, r) => a + r.meldinger, 0), skrivere:L.reduce((a, r) => a + r.skrivere, 0), last:L.map(r => r.siste).sort().pop() || null, rows:L.map(r => ({...r}))}))(funn(c.id))}; }),
    admin_discord_ut:({fid}) => { const r = F(fid); if (!r || !r.case) return false; r.case = null; return true; },
    admin_discord_inn:({fid, cid}) => { if (!open(cid)) throw new Error('no open case ' + cid); const r = F(fid); if (!r) throw new Error('no finding ' + fid); r.case = cid; return true; },
    admin_discord_set:({fid, st}) => { const r = F(fid); if (st === 'new' && r.utfall === 'ikke_feil') Object.assign(r, {type:'teknisk', case:null, utfall:null, utfall_notat:null}); r.status = st; r.handled_at = when(); },
    inCase:id => of.has(id),
    new:({title, kind, fids}) => { title = String(title || '').trim(); if (!title || title.length > 200) throw new Error('tittelen mangler'); if (!FCKIND[kind]) throw new Error('ukjent type');
      const c = {id:next++, title, kind, note:'', status:'open', gh_num:null, gh_state:null, by:'admin', at:when(), ok_at:null}; cases.push(c); (fids || []).forEach(f => of.set(f, c.id)); return c.id; },
    add:({cid, fids}) => { if (!open(cid)) throw new Error('no open case ' + cid); (fids || []).forEach(f => of.set(f, cid)); return (fids || []).length; },
    take:({fids}) => (fids || []).filter(f => of.delete(f) && skip.add(f)).length,
    ok:({cid}) => { const c = cases.find(x => x.id === cid); if (!c) throw new Error('no case ' + cid); c.ok_at = c.ok_at || when(); },
    drop:({cid}) => { const k = cases.findIndex(x => x.id === cid); if (k < 0) throw new Error('no case ' + cid); let n = 0;
      of.forEach((v, f) => { if (v === cid){ of.delete(f); skip.add(f); n++; } }); funn(cid).forEach(r => { r.case = null; n++; }); cases.splice(k, 1); return n; },
    merge:({into_id, from_id}) => { if (into_id === from_id) throw new Error('same case'); if (!open(into_id)) throw new Error('no open case ' + into_id); const k = cases.findIndex(x => x.id === from_id);
      if (k < 0) throw new Error('no case ' + from_id); let n = 0; of.forEach((v, f) => { if (v === from_id){ of.set(f, into_id); n++; } }); funn(from_id).forEach(r => { r.case = into_id; n++; }); cases.splice(k, 1); FCD.ok({cid:into_id}); return n; },
    gh:({cid, num}) => { const c = cases.find(x => x.id === cid && !x.fixed_at); if (!c) throw new Error('no case ' + cid + ' that is not answered from GitHub already');
      c.gh_num = num; c.gh_state = num ? 'open' : null; c.gh_pr = null; },
    // what admin-github does (supabase/functions/_shared/issue.mjs), without GitHub and without the check of the players' words
    issue:({cid, title, body}) => { const c = open(cid); if (!c || c.gh_num) throw new Error('ingen åpen sak uten issue');
      if (String(title || '').trim().length < 5 || String(title).trim().length > 120) throw new Error('tittelen må være 5–120 tegn');
      if (String(body || '').trim().length < 10 || String(body).trim().length > 3000) throw new Error('sammendraget må være 10–3000 tegn');
      const num = 900 + cid; FCD.gh({cid, num}); return {num, url:GH_REPO + '/issues/' + num}; },
    // the routine's proposals (admin_case_drafts; draftSet is what agent_case_draft does), and Claude's on demand, without Claude
    drafts:() => Object.fromEntries(Object.entries(DR).filter(([cid]) => { const c = open(+cid); return c && !c.gh_num; })),
    draftSet:(cid, text) => { if (!open(cid)) throw new Error('no open case ' + cid); DR[cid] = {text, at:when()}; },
    propose:({cid}) => { const c = open(cid); if (!c || c.gh_num) throw new Error('ingen åpen sak med det nummeret');
      return {text:'Spillerne i saken «' + c.title + '» ber om det samme (forslag i demoen).', repeats:[]}; },
    switches:() => ({gh_sync:{...SW}, auto_svar:{...SWA}}), switch:({name, on_}) => { if (name !== 'gh_sync' && name !== 'auto_svar') throw new Error('no switch ' + name); Object.assign(name === 'gh_sync' ? SW : SWA, {on:!!on_, at:when(), by:'demo'}); },
    // what agent_case_gh_set does, for the test (the routine's side: klynge.py --belonn)
    ghSet:(cid, state, pr, out) => { if (!SW.on) throw new Error('the GitHub sync is off (admin_switches)'); const c = cases.find(x => x.id === cid); c.gh_state = state; c.gh_pr = pr || null; const R = rows().filter(r => of.get(r.id) === cid);
      if (state === 'not_planned'){ R.forEach(r => { if (r.status === 'new' || r.status === 'seen') r.status = 'no'; }); c.status = 'closed'; funn(cid).forEach(r => { if (r.status === 'new' || r.status === 'seen') r.status = 'no'; }); return; }
      if (state !== 'completed' || !out) return; const seen = new Set();
      const had = new Set(R.filter(r => r.rewarded).map(r => r.player));
      R.filter(r => r.status !== 'no' && r.status !== 'fixed').sort((a, b) => b.ts < a.ts ? -1 : 1).forEach(r => { r.status = 'fixed'; r.reply = 'Takk! Feilen du meldte, er rettet i spillet nå.'; if (!seen.has(r.player)){ seen.add(r.player); if (!had.has(r.player)) r.rewarded = true; } });
      funn(cid).filter(r => r.status !== 'no').forEach(r => Object.assign(r, {status:'fixed', utfall:'rettet', utfall_nr:pr || null, utfall_notat:'sak #' + cid, utfall_at:when()}));
      c.fixed_at = when(); c.status = 'closed'; },
    // what agent_case_put does, for the demo's two proposals
    agent:(title, kind, fids) => { const c = {id:next++, title, kind, note:'', status:'open', gh_num:null, gh_state:null, by:'agent', at:when(), ok_at:null}; cases.push(c);
      const isNew = new Set(rows().filter(r => r.status === 'new').map(r => r.id));
      const put = fids.filter(f => isNew.has(f) && !of.has(f) && !skip.has(f)); if (!put.length){ cases.pop(); next--; return null; } put.forEach(f => of.set(f, c.id)); return c.id; },
    reply:({cid, st, nb, en}) => { if (!cases.some(x => x.id === cid)) throw new Error('no case ' + cid); if (!String(nb || '').trim()) throw new Error('the answer is 1 to 2000 characters');
      const seen = new Set(); let n = 0; rows().filter(r => of.get(r.id) === cid && r.status !== 'no').sort((a, b) => b.ts < a.ts ? -1 : 1).forEach(r => {
        const a = /^en/.test((r.meta || {}).lang || '') && en ? en : nb; r.status = st; r.reply = String(a).trim(); if (!seen.has(r.player)){ seen.add(r.player); if (st === 'planned' || st === 'fixed') r.rewarded = true; } n++; });
      const D = funn(cid).filter(r => r.status !== 'no' && r.status !== st); D.forEach(r => { r.status = st; });
      return {n, players:seen.size, discord:D.length}; },
    set:({cid, title, kind, note, status}) => { const c = cases.find(x => x.id === cid); if (!c) throw new Error('no case ' + cid);
      if (title != null){ title = String(title).trim(); if (!title) throw new Error('tittelen mangler'); c.title = title; } if (kind != null) c.kind = kind; if (note != null) c.note = note; if (status != null) c.status = status;
      if (status === 'closed'){ rows().forEach(r => { if (of.get(r.id) === cid && r.status === 'new') r.status = 'seen'; }); funn(cid).forEach(r => { if (r.status === 'new') r.status = 'seen'; }); } }};
  FCD.new({title:'Garnet forsvinner etter ny innlogging', kind:'teknisk', fids:rows().filter(r => /^Garnet forsvant/.test(r.body)).map(r => r.id)});
  FCD.agent('Større båt å spare mot', 'ønske', rows().filter(r => /^Ønsker meg en større båt/.test(r.body)).map(r => r.id));
  FCD.agent('Sei med dorg', 'ønske', rows().filter(r => /sei med dorg/.test(r.body)).map(r => r.id));
  return FCD;
}
function fbWire(){
  fcWire();
  if ($('#fbAgAll')) $('#fbAgAll').onclick = () => { const l = fbNew().filter(r => fbKind(r) === 'grunn');
    if (confirm('Merke ' + l.length + ' grunnstøtingsrapporter som lest?')) fbBulk('fbAgAll', l, 'seen', r => r.reply || ''); };
  const rosKeep = () => { try { localStorage.setItem('dsbRos', JSON.stringify({no:$('#rosNo').value, en:$('#rosEn').value})); } catch (e){} };
  if ($('#rosNo')) $('#rosNo').oninput = $('#rosEn').oninput = rosKeep;
  document.querySelectorAll('[data-rosid]').forEach(c => c.onchange = () => { const id = +c.dataset.rosid; if (c.checked) FBROSOFF.delete(id); else FBROSOFF.add(id); rosOffKeep();
    const n = fbNew().filter(r => fbKind(r) === 'ros' && !FBROSOFF.has(r.id)).length, b = $('#rosSend'); if (!FBRUN){ b.textContent = 'Svar ' + nf(n, 0); b.disabled = !n; } });
  if ($('#rosSend')) $('#rosSend').onclick = e => { const t = {no:$('#rosNo').value.trim(), en:$('#rosEn').value.trim()}, l = fbNew().filter(r => fbKind(r) === 'ros' && !FBROSOFF.has(r.id));
    if (!t.no || !t.en){ alert('Skriv begge svarene først.'); return; }
    if (confirm('Svare ' + l.length + ' spillere og merke dem lest?')) fbBulk('rosSend', l, 'seen', r => t[rosLang(r)]); };
  document.querySelectorAll('[data-fbai]').forEach(b => b.onclick = () => { const row = b.closest('.fbrow'), r = FB.rows.find(x => x.id === +b.dataset.fbai), a = (r && r.ai) || {};
    if (a.status) row.querySelector('[data-fbst]').value = a.status; if (a.reply) row.querySelector('[data-fbre]').value = a.reply; });
  if ($('#fbT')) $('#fbT').onchange = e => { FBF.topic = e.target.value; INB.pg = 0; FB = null; render(); };
  if ($('#fbS')) $('#fbS').onchange = e => { FBF.status = e.target.value; INB.pg = 0; FB = null; render(); };
  // the inbox: the search waits 300 ms after the last key; what is typed meanwhile stays in the field (INB.live), and the field keeps
  // the focus through the render the answer gives
  const iq = $('#inbQ');
  if (iq){ iq.oninput = () => { INB.live = iq.value; clearTimeout(INB.t); INB.t = setTimeout(() => { INB.f.q = INB.live.trim(); INB.pg = 0; INB.focus = !!document.activeElement && document.activeElement.id === 'inbQ'; inbLoad(); }, 300); };
    if (INB.focus){ INB.focus = false; iq.focus(); iq.setSelectionRange(iq.value.length, iq.value.length); } }
  [['inbKind', 'kind'], ['inbArea', 'area'], ['inbGh', 'gh']].forEach(([id, k]) => { if ($('#' + id)) $('#' + id).onchange = e => { INB.f[k] = e.target.value; INB.pg = 0; inbLoad(); }; });
  if ($('#inbJ')) $('#inbJ').onchange = e => { INB.f.jonas = e.target.checked; INB.pg = 0; inbLoad(); };
  document.querySelectorAll('[data-inbpg]').forEach(b => b.onclick = async () => { INB.pg = +b.dataset.inbpg; await inbLoad(); const e = $('#inb'); if (e) e.scrollIntoView(); });
  if ($('#fbR')) $('#fbR').onclick = () => { FB = null; render(); };
  document.querySelectorAll('[data-fbimg]').forEach(b => b.onclick = async () => { const id = +b.dataset.fbimg; b.disabled = true;
    try { FBIMG[id] = DEMO ? [] : await rpc('admin_feedback_imgs', {fid:id}).catch(async e => { if (!/404|admin_feedback_imgs/.test(e.message)) throw e; return [await rpc('admin_feedback_img', {fid:id})]; }); } catch (e){ alert(e.message); } render(); });
  document.querySelectorAll('[data-fbvid]').forEach(b => b.onclick = async () => { b.disabled = true; try { FBVID[b.dataset.fbvid] = await vidSign(b.dataset.fbvid); } catch (e){ alert(e.message); } render(); });
  document.querySelectorAll('[data-fbvdel]').forEach(b => b.onclick = async () => { if (!confirm('Slette videoen for godt?')) return; const p = b.dataset.fbvdel; b.disabled = true;
    try { await vidDel([p]); await rpc('admin_media_gone', {path:p}); delete FBVID[p]; FB = null; } catch (e){ alert(e.message); b.disabled = false; } render(); });
  if ($('#fbOrph')) $('#fbOrph').onclick = async () => { if (!confirm('Slette videoene som ikke lenger hører til en tilbakemelding?')) return;
    try { const l = await rpc('admin_media_orphans', {}); if (l.length) await vidDel(l); FB = null; } catch (e){ alert(e.message); } render(); };
  document.querySelectorAll('[data-fbsave]').forEach(b => b.onclick = async () => { const id = +b.dataset.fbsave, row = b.closest('.fbrow'), st = row.querySelector('[data-fbst]').value, re = row.querySelector('[data-fbre]').value;
    b.disabled = true; try { if (!DEMO) await rpc('admin_feedback_set', {fid:id, st, answer:re}); const r = FB.rows.find(x => x.id === id); if (r) fbPut(r, st, re); const ri = INB.d && (INB.d.rows || []).find(x => x.id === id); if (ri && ri !== r) fbPut(ri, st, re); b.textContent = 'Lagret'; } catch (e){ alert(e.message); b.disabled = false; } });
}
function fbDemoBase(){
  const now = Date.now(), m = {version:'p34', platform:'android', browser:'chrome', pwa:true, w:412, h:915, dpr:2.6, view:'3d', lvl:1, fps:38, quality:'auto', boat:'trebat', st:'fishing', port:null, t:4380, pos:[69.512, 17.693]};
  return {rows:[{id:3, ts:new Date(now - 36e5).toISOString(), player:'user_01HDEMO0003', topic:'bug', rating:4, body:'Båten la seg på land ved Gibostad da jeg brukte Autonav.', img:true, kb:212, nimg:3, vids:[{path:'user_01HDEMO0003/3-1-demo.mp4', mime:'video/mp4', mb:18.4, secs:41, done:true}], meta:m, status:'new', reply:null,
      ai:{score:6.5, status:'seen', note:'Autonav legger leia for nær land ved Gibostad (som #5). Sannsynlig årsak: avstanden til land i leia.', reply:'Takk! Vi ser på Autonav ved Gibostad.', at:new Date(now - 7e6).toISOString()}},
    {id:2, ts:new Date(now - 864e5).toISOString(), player:'user_01HDEMO0002', topic:'idea', rating:5, body:'Kunne det vært mulig å fiske sei med dorg?', img:false, kb:0, meta:{...m, st:'port', port:'botnhamn'}, status:'planned', reply:'God idé, den kommer!'}],
    topics:{bug:7, idea:4, perf:3, ui:2}, status:{new:9, seen:4, planned:2, fixed:1}, rating:4.1, mb:3.2, vmb:18.4, orphans:0};
}
// the demo's pile in the shape of the real one (Magnus 09.12.2026: «well over 500 open … probably 400 grunnstøting»): made once, with a
// fixed seed so admintest sees the same every time, and kept, so what the batches save stays saved until the page is reloaded
let FBD = null;
function fbDemo(){
  if (FBD) return FBD;
  const B = fbDemoBase(), now = Date.now(), m = B.rows[0].meta; let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647, pick = a => a[Math.floor(rnd() * a.length)];
  const ts = i => new Date(now - 2 * 36e5 - i * 41 * 6e4).toISOString(), lang = () => rnd() < 0.2 ? 'en' : 'nb', rows = [...B.rows];
  // places along the coast, each grounding within a few hundred metres of one
  const SPOT = [[69.354, 18.087], [69.229, 17.981], [69.536, 17.669], [69.48, 17.62], [69.53, 17.95], [68.234, 14.568], [67.28, 14.4], [62.472, 6.15], [60.39, 5.32], [69.65, 18.96]];
  const ANS = [['ja', 'Ja, spillets feil'], ['nei', 'Nei, min feil'], ['vet', 'Vet ikke'], ['ingen', 'ikke svart']], HOW = ['route', 'route', 'leia', 'helm', 'helm', 'drift', 'return', 'sleep'];
  for (let k = 0; k < 400; k++){ const a = rnd() < 0.35 ? ANS[0] : rnd() < 0.62 ? ANS[1] : pick(ANS.slice(2)), how = pick(HOW), sp = pick(SPOT), at = [+(sp[0] + (rnd() - 0.5) * 0.006).toFixed(5), +(sp[1] + (rnd() - 0.5) * 0.012).toFixed(5)], v = Math.round(rnd() * 80) / 10;
    rows.push({id:1000 + k, ts:ts(k * 0.3), player:'user_01HDEMOG' + (k % 60), topic:'bug', rating:null, body:'[Grunnstøting] Spillerens svar: ' + a[1] + '. Båt: Demo. Styrt av: ' + how + '. ' + v + ' knop.', img:true, kb:40, nimg:1,
      meta:{...m, lang:lang(), pos:at, ag:{ans:a[0], how, v, at}}, status:'new', reply:null}); }
  // praise, a few of it noted «ros:» by the agent; and the traps: praise with a complaint or a question in it, which must stay in the list
  const ROS = {nb:['Fantastisk spill!', 'Kjempebra spill, takk!', 'Elsker det 😍', 'Så gøy å fiske her', 'Veldig fint laget', 'Herlig spill 👍', 'Supergøy!', 'Nydelig grafikk', 'Topp!', 'Koselig spill', 'Flott spill', 'Morsomt!'],
    en:['Great game!', 'Love it, thanks!', 'Awesome game 👍', 'So much fun', 'Beautiful coast', 'Best fishing game']};
  const TRAP = [['Bra spill, men båten henger ved kaia', 'nb'], ['Fint spill. Kan dere legge til sei?', 'nb'], ['Gøy, men jeg savner flere båter', 'nb'], ['Love it but it crashes on my iPad', 'en'], ['Great game, please add more fish', 'en'], ['Kjempebra! Hvorfor koster garn så mye?', 'nb']];
  for (let k = 0; k < 44; k++){ const lg = k % 4 ? 'nb' : 'en';
    rows.push({id:2000 + k, ts:ts(k * 9 + 3), player:'user_01HDEMOR' + k, topic:pick(['other', 'world', 'boat', 'ui']), rating:pick([5, 5, 4, null]), body:pick(ROS[lg]), img:false, kb:0,
      meta:{...m, lang:lg}, status:'new', reply:null, ai:k % 11 === 0 ? {note:'ros: spilleren liker spillet', score:0.2, at:ts(k)} : k % 7 === 0 ? {note:'uklar: roser spillet', score:0.5, at:ts(k)} : null}); }
  TRAP.forEach(([b, lg], k) => rows.push({id:2100 + k, ts:ts(k * 13 + 5), player:'user_01HDEMOT' + k, topic:'other', rating:5, body:b, img:false, kb:0, meta:{...m, lang:lg}, status:'new', reply:null}));
  // wishes, balance and bugs that need a person
  const REST = [['idea', 'Kunne dere lagt til sei med dorg?'], ['idea', 'Ønsker meg en større båt å spare mot'], ['econ', 'Torsken betaler for lite i Bodø'], ['ui', 'Knappen for å selge er for liten på mobil'], ['perf', 'Hakker når jeg er i havna i Tromsø'], ['bug', 'Garnet forsvant etter at jeg logget inn igjen'], ['fish', 'Fikk aldri kveite på linja'], ['tut', 'Skjønte ikke hvor jeg skulle levere første gang']];
  for (let k = 0; k < 60; k++){ const [t, b] = pick(REST); const kind = {idea:'ønske', econ:'balanse', fish:'balanse'}[t] || 'teknisk', area = {ui:'knapper og skjerm', perf:'grafikk og ytelse', econ:'handel og økonomi', fish:'fiske', boat:'båt og utstyr', world:'kart og verden', tut:'veiledning'}[t] || 'annet';
    // (two of three noted the way agent.py notes them: the type and the area in the fields, the weight from the severity)
    rows.push({id:3000 + k, ts:ts(k * 7 + 1), player:'user_01HDEMOW' + k, topic:t, rating:pick([2, 3, 4, 5, null]), body:b, img:false, kb:0, meta:{...m, lang:'nb'}, status:'new', reply:null,
      ...(k % 3 ? {kind, area, ai:{note:kind + ': ' + b.toLowerCase().slice(0, 50), score:kind === 'teknisk' ? 2 + k % 5 : 1, at:ts(k * 7)}} : {})}); }
  rows.sort((x, y) => y.ts < x.ts ? -1 : 1);
  return (FBD = {...B, rows, topics:tally(rows, r => r.topic), status:tally(rows, r => r.status)});
}
// the demo answers the filters as the database does (admin_feedback topic_f, status_f)
function fbDemoFiltered(){ const D = fbDemo(); return {...D, rows:D.rows.filter(r => (!FBF.topic || r.topic === FBF.topic) && (!FBF.status || r.status === FBF.status) && !(FBF.status === 'new' && fcDemo().inCase(r.id))).map(r => ({...r})), status:tally(D.rows, r => r.status)}; }
