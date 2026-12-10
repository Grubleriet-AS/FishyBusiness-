// ---------- the VHF talk (steg 210, V4; supabase/migrations/20261208200000_vhf_rapport.sql, docs/planer/vhf-tale.md): the reported
// players with each report's sound (the last 60 s the reporter heard from that player, played here without the VHF's crackle), the
// reasons, and what is done: three reporters within a day have already silenced the player on the VHF for 24 h by themselves.
// «Sett» takes the reports out of the count; «Sett og opphev» also lifts that silence; «Demp 7 d»/«30 d» is the pub's silence (the
// pub, the lag's channel and the VHF; admin_chat_mute), «Steng kontoen» is the ban (admin_ban_new, the tab «Juks»). And the relay's
// numbers per day (vhf_stats_put, once an hour from tools/server/vhf/server.mjs). Everything from the players goes through esc().
let VH = null;
const VH_WHY = ['Plaging', 'Stygt språk', 'Seksuelt', 'Annet'];
function vhDemo(){ const t = h => new Date(Date.now() - h * 36e5).toISOString(), day = d => new Date(Date.now() - d * 864e5).toISOString().slice(0, 10);
  return {rows:[{who:'a1b2c3d4e5', user:'<b>Havfisker88</b>', n:3, by:3, why:[2, 0, 1, 0], last:t(1), open:3, vhf_until:t(-23), chat_until:null, banned:false,
      reps:[{id:3, why:0, by:'0a0a0a0a0a', at:t(1), secs:42.6, ch:16, guest:false, seen:false, clip:31000}, {id:2, why:2, by:'0b0b0b0b0b', at:t(2), secs:60, ch:16, guest:false, seen:false, clip:44000}, {id:1, why:0, by:'0c0c0c0c0c', at:t(3), secs:12, ch:16, guest:true, seen:false, clip:0}]}],
    stats:[0, 1, 2, 3].map(d => ({day:day(d), talk_min:[84.5, 120, 96.2, 40][d], overs:[310, 402, 350, 160][d], chans:[6, 9, 7, 3][d], peak:[44, 61, 52, 20][d], reports:[3, 0, 1, 0][d], per_1000:[35.5, 0, 10.4, 0][d]}))}; }
async function vhLoad(){ await null;
  try { VH = DEMO ? vhDemo() : {rows:await rpc('admin_vhf_reports', {lim:300}), stats:await rpc('admin_vhf_stats', {days:30})}; } catch (e){ VH = {err:e.message}; }
  if (TAB === 'vhf') render(); }
VIEW.vhf = () => {
  if (!VH){ vhLoad(); return '<p class="note">Henter …</p>'; }
  if (VH.err) return card('VHF', '<p class="warn">' + esc(VH.err) + '</p>', 'Er migreringen supabase/migrations/20261208200000_vhf_rapport.sql kjørt?');
  const R = VH.rows || [], S = VH.stats || [], open = R.filter(r => +r.open > 0), day = S[0] || {}, wk = S.slice(0, 7);
  const wkMin = wk.reduce((a, x) => a + (+x.talk_min || 0), 0), wkRep = wk.reduce((a, x) => a + (+x.reports || 0), 0);
  const when = v => v ? new Date(v).toLocaleString('nb-NO', {day:'numeric', month:'short', hour:'2-digit', minute:'2-digit'}) : '–';
  return '<div class="grid">' + kpi('Rapporterte spillere', nf(R.length, 0), nf(open.length, 0) + ' med rapporter som ikke er sett') + kpi('Minutter tale i dag', nf(+day.talk_min || 0, 1), nf(+day.overs || 0, 0) + ' sendinger') +
      kpi('Aktive kanaler', nf(+day.chans || 0, 0), 'flest i én time i dag') + kpi('Rapporter per 1 000 min', wkMin >= 1 ? nf(wkRep * 1000 / wkMin, 1) : '–', 'siste 7 dager: ' + nf(wkRep, 0) + ' rapporter, ' + nf(wkMin, 0) + ' min') + '</div>' +
    '<div class="card"><button id="vhR">Oppdater</button> <span class="note">Tre ulike spillere som rapporterer samme spiller på et døgn, demper spilleren på VHF-en i 24 timer med en gang. Lydklippet er det den som rapporterte, hørte de siste 60 sekundene fra spilleren. Rapportene og klippene slettes etter 90 dager.</span></div>' +
    (R.length ? card('Rapportene', '<table><tr><th>Spiller</th><th>Rapporter</th><th>Status</th><th>Lyd</th><th></th></tr>' + R.map(r => '<tr class="vhrow"><td>' + esc(r.user || '–') + '<br><span class="note">' + esc(r.who) + '</span></td>' +
      '<td>' + nf(+r.n || 0, 0) + ' fra ' + nf(+r.by || 0, 0) + '<br><span class="note">' + (r.why || []).map((n, i) => n ? VH_WHY[i] + ' ' + n : '').filter(Boolean).join(', ') + '<br>sist ' + when(r.last) + '</span></td>' +
      '<td>' + (r.banned ? '<span class="warn">Kontoen er stengt</span><br>' : '') + (r.vhf_until ? '<span class="warn">Dempet på VHF til ' + when(r.vhf_until) + '</span><br>' : '') + (r.chat_until ? '<span class="warn">Dempet overalt til ' + when(r.chat_until) + '</span><br>' : '') + (+r.open ? '<b>' + nf(+r.open, 0) + ' ikke sett</b>' : '<span class="note">Sett</span>') + '</td>' +
      '<td>' + (r.reps || []).map(x => '<div class="vhclip">' + (+x.clip ? '<button data-vhplay="' + (+x.id) + '">▶ ' + nf(+x.secs || 0, 0) + ' s</button>' : '<span class="note">uten lyd</span>') + ' <span class="note">' + esc(VH_WHY[+x.why] || '') + ' · ' + when(x.at) + ' · kanal ' + (x.ch === 255 ? 'laget' : esc(String(x.ch == null ? '–' : x.ch).padStart(2, '0'))) + ' · av ' + esc(x.by) + (x.guest ? ' (gjest)' : '') + (x.seen ? ' · sett' : '') + '</span></div>').join('') + '</td>' +
      '<td><input data-vhre maxlength="300" placeholder="Hvorfor (for deg)"><br><button data-vhseen="' + esc(r.who) + '" data-lift="0">Sett</button> ' + (r.vhf_until ? '<button data-vhseen="' + esc(r.who) + '" data-lift="1">Sett og opphev</button> ' : '') +
      '<button data-vhmute="' + esc(r.who) + '" data-d="7">Demp 7 d</button> <button data-vhmute="' + esc(r.who) + '" data-d="30">Demp 30 d</button>' + (r.chat_until ? ' <button data-vhmute="' + esc(r.who) + '" data-d="0">Opphev dempingen</button>' : '') + (r.banned ? '' : ' <button data-vhban="' + esc(r.who) + '">Steng kontoen</button>') + '</td></tr>').join('') + '</table>')
      : card('Rapportene', '<p class="note">Ingen rapporter ennå.</p>')) +
    card('Tallene per dag', table(S.slice(0, 14), [['day', 'Dag'], ['talk_min', 'Minutter tale', v => nf(+v || 0, 1)], ['overs', 'Sendinger', v => nf(+v || 0, 0)], ['chans', 'Aktive kanaler', v => nf(+v || 0, 0)], ['peak', 'Flest tilkoblet', v => nf(+v || 0, 0)],
      ['reports', 'Rapporter', v => nf(+v || 0, 0)], ['per_1000', 'Per 1 000 min', v => v == null ? '–' : nf(+v, 1)]]),
      'Fra talereléet én gang i timen (bare tall: ingen id, ingen posisjon). En aktiv kanal er en offentlig kanal i en rute på 60 km, eller et lags kanal, med minst én sending i timen. «Per 1 000 min» står når det er minst én time tale den dagen.');
};
// one report's sound: «VC1», then per frame the ms since the first (u32 LE), the length (u16 LE) and VHFA's frame (ui/10y-vhf.js
// clipOf); ADPCM decoded here, Opus with the browser's WebCodecs; played as it was heard, a long pause made short
const VH_IDX = [-1, -1, -1, -1, 2, 4, 6, 8, -1, -1, -1, -1, 2, 4, 6, 8];
const VH_STEP = [7, 8, 9, 10, 11, 12, 13, 14, 16, 17, 19, 21, 23, 25, 28, 31, 34, 37, 41, 45, 50, 55, 60, 66, 73, 80, 88, 97, 107, 118, 130, 143, 157, 173,
  190, 209, 230, 253, 279, 307, 337, 371, 408, 449, 494, 544, 598, 658, 724, 796, 876, 963, 1060, 1166, 1282, 1411, 1552, 1707, 1878, 2066, 2272, 2499,
  2749, 3024, 3327, 3660, 4026, 4428, 4871, 5358, 5894, 6484, 7132, 7845, 8630, 9493, 10442, 11487, 12635, 13899, 15289, 16818, 18500, 20350, 22385,
  24623, 27086, 29794, 32767];
function vhAdpcm(b){
  const dv = new DataView(b.buffer, b.byteOffset, b.byteLength); let p = dv.getInt16(0, true), i = Math.min(88, b[2]);
  const n0 = (b.length - 3) * 2, out = new Float32Array(n0);
  for (let n = 0; n < n0; n++){ const c = n & 1 ? b[3 + (n >> 1)] >> 4 : b[3 + (n >> 1)] & 15, st = VH_STEP[i];
    let dq = st >> 3; if (c & 4) dq += st; if (c & 2) dq += st >> 1; if (c & 1) dq += st >> 2;
    p = Math.max(-32768, Math.min(32767, c & 8 ? p - dq : p + dq)); i = Math.max(0, Math.min(88, i + VH_IDX[c])); out[n] = p / 32768; }
  return out;
}
async function vhDecode(b64){
  const raw = Uint8Array.from(atob(b64), c => c.charCodeAt(0));
  if (raw.length < 3 || raw[0] !== 0x56 || raw[1] !== 0x43 || raw[2] !== 0x31) throw new Error('Ukjent lydformat');
  const out = [], decs = {}; let o = 3;
  while (o + 6 <= raw.length){
    const dv = new DataView(raw.buffer, o, 6), t = dv.getUint32(0, true), n = dv.getUint16(4, true), b = raw.subarray(o + 6, o + 6 + n); o += 6 + n;
    if (b.length < 7 || b[0] !== 0x56 || (b[4] & 2)) continue;
    const p = b.subarray(6);
    if (b[1] === 2 && p.length > 3) out.push({t, pcm:vhAdpcm(p), rate:8000});
    else if (b[1] === 1 && typeof AudioDecoder !== 'undefined'){
      let d = decs[b[5]];
      if (!d){ d = decs[b[5]] = new AudioDecoder({output:a => { const f = new Float32Array(a.numberOfFrames); a.copyTo(f, {planeIndex:0, format:'f32-planar'}); out.push({t:a.timestamp / 1000, pcm:f, rate:a.sampleRate}); a.close(); }, error:() => {}});
        d.configure({codec:'opus', sampleRate:8000, numberOfChannels:1}); }
      try { d.decode(new EncodedAudioChunk({type:'key', timestamp:t * 1000, data:p})); } catch (e){}
    }
  }
  for (const d of Object.values(decs)){ try { await d.flush(); d.close(); } catch (e){} }
  return out.sort((a, b) => a.t - b.t);
}
let VH_AC = null;
async function vhPlay(b64){
  const parts = await vhDecode(b64); if (!parts.length) throw new Error('Ingen lyd i klippet');
  VH_AC = VH_AC || new (window.AudioContext || window.webkitAudioContext)(); if (VH_AC.state !== 'running') await VH_AC.resume();
  let at = VH_AC.currentTime + 0.1, prev = null;
  for (const x of parts){
    if (prev != null && x.t - prev > 1500) at += 0.6;   // (a long pause between two overs made short)
    const buf = VH_AC.createBuffer(1, x.pcm.length, x.rate); buf.getChannelData(0).set(x.pcm);
    const s = VH_AC.createBufferSource(); s.buffer = buf; s.connect(VH_AC.destination); s.start(at); at += buf.duration; prev = x.t + buf.duration * 1000;
  }
  return {parts:parts.length, secs:Math.round((at - VH_AC.currentTime) * 10) / 10};
}
function vhWire(){
  if ($('#vhR')) $('#vhR').onclick = () => { VH = null; render(); };
  const go = async (b, fn) => { b.disabled = true; try { if (!DEMO) await fn(); VH = DEMO ? VH : null; render(); } catch (e){ b.disabled = false; alert(e.message); } };
  document.querySelectorAll('[data-vhplay]').forEach(b => b.onclick = async () => { b.disabled = true;
    try { if (DEMO){ alert('Demo: ingen lyd.'); return; } const c = await rpc('admin_vhf_clip', {rid:+b.dataset.vhplay}); if (!c) throw new Error('Klippet er slettet.'); await vhPlay(c); }
    catch (e){ alert(e.message); } finally { b.disabled = false; } });
  document.querySelectorAll('[data-vhseen]').forEach(b => b.onclick = () => go(b, () => rpc('admin_vhf_seen', {who:b.dataset.vhseen, lift:b.dataset.lift === '1'})));
  document.querySelectorAll('[data-vhmute]').forEach(b => b.onclick = () => { const why = b.closest('.vhrow').querySelector('[data-vhre]').value.trim();
    go(b, async () => { await rpc('admin_chat_mute', {who:b.dataset.vhmute, days:+b.dataset.d, reason:why ? 'VHF: ' + why : 'VHF'}); await rpc('admin_vhf_seen', {who:b.dataset.vhmute, lift:false}); }); });
  document.querySelectorAll('[data-vhban]').forEach(b => b.onclick = async () => { const why = prompt('Steng kontoen ' + b.dataset.vhban + ' nå? Skriv begrunnelsen. Spilleren ser den i spillet og kan klage:'); if (!why) return; b.disabled = true;
    try { if (!DEMO){ const r = await rpc('admin_ban_new', {who:b.dataset.vhban, why}); if (!r || !r.ok) alert(r && r.why === 'already' ? 'Kontoen er stengt allerede.' : 'Fant ikke kontoen.'); else await rpc('admin_vhf_seen', {who:b.dataset.vhban, lift:false}); } VH = DEMO ? VH : null; render(); } catch (e){ b.disabled = false; alert(e.message); } });
}
