// ---------- the players' logos (Malerverkstedet; supabase/migrations/20261007110000_logos.sql) ----------
// Every uploaded picture, newest first. One that is offensive is taken away with a reason: the player reads it in the game and may put
// up another without paying again; the boats near show none until then.
let LG = null;
async function lgLoad(){ await null; try { LG = DEMO ? lgDemo() : await rpc('admin_logos', {lim:200}); } catch (e){ LG = {err:e.message}; } if (TAB === 'logoer') render(); }
VIEW.logoer = () => {
  if (!LG){ lgLoad(); return '<p class="note">Henter …</p>'; }
  if (LG.err) return card('Logoer', '<p class="warn">' + esc(LG.err) + '</p>', 'Er migreringen supabase/migrations/20261007110000_logos.sql kjørt?');
  const live = LG.filter(r => !r.removed);
  return '<div class="grid">' + kpi('Opplastede logoer', nf(live.length, 0), nf(LG.length - live.length, 0) + ' tatt bort') + '</div>' +
    '<div class="card"><button id="lgR">Oppdater</button> <span class="note">Spillerne ser logoene på skroget og i flagget til båtene i nærheten. Tar du en bort, får spilleren grunnen du skriver, og kan laste opp et nytt bilde uten å betale igjen.</span></div>' +
    (LG.length ? '<div class="lggrid">' + LG.map(r => '<div class="card lgrow' + (r.removed ? ' lgoff' : '') + '" data-who="' + esc(r.who) + '"><img class="lgimg" alt="" src="' + (/^data:image\/(webp|png|jpeg);base64,/.test(r.img || '') ? r.img : '') + '">' +
      '<p class="note">' + esc(r.who) + ' · v' + nf(r.ver, 0) + ' · ' + new Date(r.at).toLocaleString('nb-NO') + '</p>' +
      (r.removed ? '<p class="warn">Tatt bort ' + new Date(r.removed).toLocaleString('nb-NO') + (r.reason ? ': ' + esc(r.reason) : '') + '</p>'
        : '<textarea data-lgre rows="2" maxlength="300" placeholder="Hvorfor (spilleren ser dette)"></textarea><button data-lgdel="' + esc(r.who) + '">Ta bort</button>') + '</div>').join('') + '</div>'
      : '<p class="note">Ingen logoer ennå.</p>');
};
function lgWire(){
  if ($('#lgR')) $('#lgR').onclick = () => { LG = null; render(); };
  document.querySelectorAll('[data-lgdel]').forEach(b => b.onclick = async () => {
    const box = b.closest('.lgrow'), why = box.querySelector('[data-lgre]').value.trim();
    if (!why){ box.querySelector('[data-lgre]').focus(); return; }
    b.disabled = true; try { if (!DEMO) await rpc('admin_logo_remove', {who:b.dataset.lgdel, reason:why}); else { const r = LG.find(x => x.who === b.dataset.lgdel); r.removed = new Date().toISOString(); r.reason = why; } LG = DEMO ? LG : null; render(); }
    catch (e){ b.disabled = false; alert(e.message); } });
}
function lgDemo(){
  const cv = document.createElement('canvas'); cv.width = cv.height = 64; const g = cv.getContext('2d'); g.fillStyle = '#1d3b6b'; g.fillRect(0, 0, 64, 64); g.fillStyle = '#fff'; g.font = 'bold 26px sans-serif'; g.textAlign = 'center'; g.fillText('JH', 32, 42);
  return [{who:'a1b2c3d4e5', img:cv.toDataURL('image/png'), ver:2, at:new Date(Date.now() - 36e5).toISOString(), removed:null, reason:null}];
}
