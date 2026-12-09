// ---------- the pub's chat (supabase/migrations/20261203100000_pub_chat.sql; Jonas 03.12.2026 «Fritekst nå»): the reports, one row per
// line with the reasons counted; «Skjul» or «Vis» the line, silence its writer for 7 or 30 days (or lift it), and the word list. Two
// reports from two accounts have already hidden a line by themselves. Everything from the players goes through esc().
let CP = null;
const CP_WHY = ['Plaging', 'Stygt språk', 'Seksuelt', 'Annet'];
async function cpLoad(){ await null;
  try { CP = DEMO ? {rows:[{line:7, room:'finnsnes', body:'<b>stygg</b> melding', who:'a1b2c3d4e5', user:'Havfisker88', n:2, why:[1, 1, 0, 0], hidden:true, muted:null, at:new Date(Date.now() - 36e5).toISOString(), seen:false}], words:[{word:'fite', stem:true}]}
    : {rows:await rpc('admin_chat_reports', {lim:300}), words:await rpc('admin_chat_word', {})}; } catch (e){ CP = {err:e.message}; }
  if (TAB === 'pubprat') render(); }
VIEW.pubprat = () => {
  if (!CP){ cpLoad(); return '<p class="note">Henter …</p>'; }
  if (CP.err) return card('Pubpraten', '<p class="warn">' + esc(CP.err) + '</p>', 'Er migreringen supabase/migrations/20261203100000_pub_chat.sql kjørt?');
  const R = CP.rows || [], open = R.filter(r => !r.seen);
  return '<div class="grid">' + kpi('Rapporterte meldinger', nf(R.length, 0), nf(open.length, 0) + ' ikke sett') + '</div>' +
    '<div class="card"><button id="cpR">Oppdater</button> <span class="note">To rapporter fra to kontoer skjuler en melding med en gang. Meldingene slettes etter 30 dager, rapportene etter 180.</span></div>' +
    (R.length ? card('Rapportene', '<table><tr><th>Melding</th><th>Skrevet av</th><th>Rapporter</th><th>Status</th><th></th></tr>' + R.map(r => '<tr class="cprow"><td>' + esc(r.body) + '<br><span class="note">' + esc(r.room) + ' · ' + new Date(r.at).toLocaleString('nb-NO') + '</span></td>' +
      '<td>' + esc(r.user || '–') + '<br><span class="note">' + esc(r.who) + '</span></td><td>' + nf(+r.n || 0, 0) + '<br><span class="note">' + (r.why || []).map((n, i) => n ? CP_WHY[i] + ' ' + n : '').filter(Boolean).join(', ') + (r.by && r.by.length ? '<br>av ' + r.by.map(esc).join(', ') : '') + '</span></td>' +
      '<td>' + (r.line < 0 ? 'Lagkanal (se «Fiskarlag»)' : r.hidden ? '<span class="warn">Skjult</span>' : 'Synlig') + (r.muted ? '<br><span class="warn">Dempet til ' + new Date(r.muted).toLocaleDateString('nb-NO') + '</span>' : '') + (r.seen ? '' : '<br><b>Ikke sett</b>') + '</td>' +
      '<td>' + (r.line < 0 ? '' : '<button data-cphide="' + r.line + '" data-v="' + (r.hidden ? 0 : 1) + '">' + (r.hidden ? 'Vis' : 'Skjul') + '</button> ') + '<input data-cpre maxlength="300" placeholder="Hvorfor (for deg)"> ' +
      '<button data-cpmute="' + esc(r.who) + '" data-d="7">Demp 7 d</button> <button data-cpmute="' + esc(r.who) + '" data-d="30">Demp 30 d</button>' + (r.muted ? ' <button data-cpmute="' + esc(r.who) + '" data-d="0">Opphev</button>' : '') + '</td></tr>').join('') + '</table>')
      : card('Rapportene', '<p class="note">Ingen rapporter ennå.</p>')) +
    card('Ordlista', '<p class="note">Ordene sjekkes etter at teksten er gjort om til små bokstaver, tall som bokstaver (0→o, 1→i, 3→e …) og doble bokstaver som én. «Også starten på et ord» stopper også lengre ord som begynner slik.</p>' +
      '<p><input id="cpW" maxlength="30" placeholder="Nytt ord"> <label><input type="checkbox" id="cpS"> også starten på et ord</label> <button id="cpAdd">Legg til</button></p>' +
      '<p>' + (CP.words || []).map(w => '<span class="chip">' + esc(w.word) + (w.stem ? '*' : '') + ' <button data-cpdel="' + esc(w.word) + '" aria-label="Ta bort">✕</button></span>').join(' ') + '</p>');
};
function cpWire(){
  if ($('#cpR')) $('#cpR').onclick = () => { CP = null; render(); };
  const go = async (b, fn) => { b.disabled = true; try { if (!DEMO) await fn(); CP = DEMO ? CP : null; render(); } catch (e){ b.disabled = false; alert(e.message); } };
  document.querySelectorAll('[data-cphide]').forEach(b => b.onclick = () => go(b, () => rpc('admin_chat_hide', {line:+b.dataset.cphide, hide:b.dataset.v === '1'})));
  document.querySelectorAll('[data-cpmute]').forEach(b => b.onclick = () => { const why = b.closest('.cprow').querySelector('[data-cpre]').value.trim();
    go(b, () => rpc('admin_chat_mute', {who:b.dataset.cpmute, days:+b.dataset.d, reason:why})); });
  if ($('#cpAdd')) $('#cpAdd').onclick = () => { const w = $('#cpW').value.trim(); if (!w) return; go($('#cpAdd'), async () => { CP.words = await rpc('admin_chat_word', {word:w, stem:$('#cpS').checked, on_:true}); }); };
  document.querySelectorAll('[data-cpdel]').forEach(b => b.onclick = () => go(b, () => rpc('admin_chat_word', {word:b.dataset.cpdel, on_:false})));
}
