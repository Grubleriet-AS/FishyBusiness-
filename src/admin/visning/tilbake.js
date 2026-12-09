// ---------- the players' feedback (the game's Tilbakemelding app, supabase/migrations/20261005180000_feedback.sql) ----------
// A list of its own, newest first, filtered by topic and status; a picture is fetched when asked for; the status and the answer are
// saved per row, and the player sees them in the app. Not refreshed by the minute, so an answer being written is not lost.
const FBT = {bug:'Feil', ui:'Knapper og skjerm', perf:'Grafikk og fart', fish:'Fiske og fangst', econ:'Penger og priser', boat:'Båter og utstyr', world:'Kart, vær og verden', tut:'Første tur', idea:'Idé eller ønske', other:'Annet'};
const FBS = {new:'Ny', seen:'Lest', planned:'Kommer', fixed:'Fikset', no:'Ikke nå'};
let FB = null; const FBF = {topic:'', status:''}, FBIMG = {}, FBVID = {};
// a video in the private bucket: a signed link for an hour, to play here; deleting goes through Storage, then the row
const store = async (path, opt) => { await fresh(); return fetch(CFG.supabaseUrl.replace(/\/$/, '') + '/storage/v1/object/' + path, {...opt, headers:{'Content-Type':'application/json', apikey:CFG.supabaseAnon, Authorization:'Bearer ' + SES.access_token}}); };
const encPath = p => p.split('/').map(encodeURIComponent).join('/');
async function vidSign(p){ const r = await store('sign/feedback-media/' + encPath(p), {method:'POST', body:JSON.stringify({expiresIn:3600})}); const j = await r.json().catch(() => ({}));
  if (!r.ok || !j.signedURL) throw new Error(j.message || j.error || ('HTTP ' + r.status)); return CFG.supabaseUrl.replace(/\/$/, '') + '/storage/v1' + j.signedURL; }
async function vidDel(paths){ const r = await store('feedback-media', {method:'DELETE', body:JSON.stringify({prefixes:paths})}); if (!r.ok) throw new Error('HTTP ' + r.status + ' ' + (await r.text()).slice(0, 120)); }
async function fbLoad(){
  await null;   // after the render that asked for it (in the demo nothing else waits, and a render inside a render is lost)
  try { FB = DEMO ? fbDemo() : await rpc('admin_feedback', {lim:200, topic_f:FBF.topic || null, status_f:FBF.status || null}); } catch (e){ FB = {err:e.message}; }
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
VIEW.tilbake = () => {
  if (!FB){ fbLoad(); return '<p class="note">Henter …</p>'; }
  if (FB.err) return card('Tilbakemeldinger', '<p class="warn">' + esc(FB.err) + '</p>', 'Er migreringen supabase/migrations/20261005180000_feedback.sql kjørt?');
  const all = Object.values(FB.topics || {}).reduce((a, b) => a + b, 0);
  return '<div class="grid">' + kpi('Tilbakemeldinger', nf(all, 0), nf((FB.status || {}).new || 0, 0) + ' nye') + kpi('Snittkarakter siste 30 dager', FB.rating == null ? '–' : nf(FB.rating, 2) + ' / 5') + kpi('Bilder', nf(FB.mb, 1) + ' MB') + kpi('Video i lagringen', nf(FB.vmb || 0, 1) + ' MB', 'av 1 024 MB på gratisplanen' + (FB.orphans ? ' · ' + FB.orphans + ' uten tilbakemelding <button id="fbOrph">Slett dem</button>' : '')) + '</div>' +
    card('Hva det gjelder', bars(Object.fromEntries(Object.entries(FB.topics || {}).map(([k, v]) => [FBT[k] || k, v])))) +
    '<div class="card"><select id="fbT">' + opts(FBT, FBF.topic, 'Alle emner') + '</select> <select id="fbS">' + opts(FBS, FBF.status, 'Alle statuser') + '</select> <button id="fbR">Oppdater</button></div>' +
    (FB.rows.length ? FB.rows.map(r => '<div class="card fbrow" data-id="' + r.id + '"><h3>#' + r.id + ' · ' + esc(FBT[r.topic] || r.topic) + (r.rating ? ' · ' + '★'.repeat(r.rating) + '<span class="note">' + '★'.repeat(5 - r.rating) + '</span>' : '') +
      ' <span class="note">· ' + new Date(r.ts).toLocaleString('nb-NO') + ' · ' + esc(String(r.player).slice(-8)) + '</span>' + (r.rewarded ? ' <span class="note">· 🎁 takk-haill sendt</span>' : '') + '</h3><p class="fbbody">' + esc(r.body) + '</p>' +
      (r.img ? (FBIMG[r.id] ? FBIMG[r.id].map(u => '<img class="fbimg" src="' + u + '" alt="">').join('') : '<button data-fbimg="' + r.id + '">' + ((r.nimg || 1) > 1 ? 'Vis ' + r.nimg + ' bilder' : 'Vis bilde (' + r.kb + ' kB)') + '</button>') : '') +
      (r.vids || []).map(v => !v.done ? '<p class="note">Video som ikke kom fram (' + nf(v.mb, 1) + ' MB)</p>' : FBVID[v.path] ? '<video class="fbimg" controls playsinline src="' + esc(FBVID[v.path]) + '"></video><button data-fbvdel="' + esc(v.path) + '">Slett videoen</button>'
        : '<button data-fbvid="' + esc(v.path) + '">Spill av video (' + nf(v.secs, 0) + ' s, ' + nf(v.mb, 1) + ' MB)</button> ').join('') +
      '<p class="note">' + fbMeta(r.meta) + '</p>' + fbAi(r) + '<div class="fbset"><select data-fbst>' + Object.entries(FBS).map(([k, v]) => '<option value="' + k + '"' + (k === r.status ? ' selected' : '') + '>' + v + '</option>').join('') + '</select>' +
      '<textarea data-fbre rows="2" placeholder="Svar til spilleren (vises i appen)">' + esc(r.reply || '') + '</textarea><button data-fbsave="' + r.id + '">Lagre</button></div>' +
      (r.rewarded ? '' : '<p class="note">«Kommer» eller «Fikset» gir spilleren 12 timer med fullt haill som takk (én gang).</p>') + '</div>').join('') : '<p class="note">Ingen tilbakemeldinger her ennå.</p>');
};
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
function fbWire(){
  document.querySelectorAll('[data-fbai]').forEach(b => b.onclick = () => { const row = b.closest('.fbrow'), r = FB.rows.find(x => x.id === +b.dataset.fbai), a = (r && r.ai) || {};
    if (a.status) row.querySelector('[data-fbst]').value = a.status; if (a.reply) row.querySelector('[data-fbre]').value = a.reply; });
  if ($('#fbT')) $('#fbT').onchange = e => { FBF.topic = e.target.value; FB = null; render(); };
  if ($('#fbS')) $('#fbS').onchange = e => { FBF.status = e.target.value; FB = null; render(); };
  if ($('#fbR')) $('#fbR').onclick = () => { FB = null; render(); };
  document.querySelectorAll('[data-fbimg]').forEach(b => b.onclick = async () => { const id = +b.dataset.fbimg; b.disabled = true;
    try { FBIMG[id] = DEMO ? [] : await rpc('admin_feedback_imgs', {fid:id}).catch(async e => { if (!/404|admin_feedback_imgs/.test(e.message)) throw e; return [await rpc('admin_feedback_img', {fid:id})]; }); } catch (e){ alert(e.message); } render(); });
  document.querySelectorAll('[data-fbvid]').forEach(b => b.onclick = async () => { b.disabled = true; try { FBVID[b.dataset.fbvid] = await vidSign(b.dataset.fbvid); } catch (e){ alert(e.message); } render(); });
  document.querySelectorAll('[data-fbvdel]').forEach(b => b.onclick = async () => { if (!confirm('Slette videoen for godt?')) return; const p = b.dataset.fbvdel; b.disabled = true;
    try { await vidDel([p]); await rpc('admin_media_gone', {path:p}); delete FBVID[p]; FB = null; } catch (e){ alert(e.message); b.disabled = false; } render(); });
  if ($('#fbOrph')) $('#fbOrph').onclick = async () => { if (!confirm('Slette videoene som ikke lenger hører til en tilbakemelding?')) return;
    try { const l = await rpc('admin_media_orphans', {}); if (l.length) await vidDel(l); FB = null; } catch (e){ alert(e.message); } render(); };
  document.querySelectorAll('[data-fbsave]').forEach(b => b.onclick = async () => { const id = +b.dataset.fbsave, row = b.closest('.fbrow'), st = row.querySelector('[data-fbst]').value, re = row.querySelector('[data-fbre]').value;
    b.disabled = true; try { if (!DEMO) await rpc('admin_feedback_set', {fid:id, st, answer:re}); const r = FB.rows.find(x => x.id === id); if (r){ r.status = st; r.reply = re.trim() || null; } b.textContent = 'Lagret'; } catch (e){ alert(e.message); b.disabled = false; } });
}
function fbDemo(){
  const now = Date.now(), m = {version:'p34', platform:'android', browser:'chrome', pwa:true, w:412, h:915, dpr:2.6, view:'3d', lvl:1, fps:38, quality:'auto', boat:'trebat', st:'fishing', port:null, t:4380, pos:[69.512, 17.693]};
  return {rows:[{id:3, ts:new Date(now - 36e5).toISOString(), player:'user_01HDEMO0003', topic:'bug', rating:4, body:'Båten la seg på land ved Gibostad da jeg brukte Autonav.', img:true, kb:212, nimg:3, vids:[{path:'user_01HDEMO0003/3-1-demo.mp4', mime:'video/mp4', mb:18.4, secs:41, done:true}], meta:m, status:'new', reply:null,
      ai:{score:6.5, status:'seen', note:'Autonav legger leia for nær land ved Gibostad (som #5). Sannsynlig årsak: avstanden til land i leia.', reply:'Takk! Vi ser på Autonav ved Gibostad.', at:new Date(now - 7e6).toISOString()}},
    {id:2, ts:new Date(now - 864e5).toISOString(), player:'user_01HDEMO0002', topic:'idea', rating:5, body:'Kunne det vært mulig å fiske sei med dorg?', img:false, kb:0, meta:{...m, st:'port', port:'botnhamn'}, status:'planned', reply:'God idé, den kommer!'}],
    topics:{bug:7, idea:4, perf:3, ui:2}, status:{new:9, seen:4, planned:2, fixed:1}, rating:4.1, mb:3.2, vmb:18.4, orphans:0};
}
