// ---------- sponsors (M6, supabase/migrations/20261102130000_sponsors.sql; docs/planer/butikker-og-sponsorer.md) ----------
// A partner comes in only with a written agreement (CLAUDE.md): the reference to it is required. A placement says where it shows: kind
// 'item' with an equipment key (garnhaler, jukse, radar …) and the model's name; the game shows it marked «Samarbeid», beside the generic
// item at the same price and with the same numbers. Switching off takes it out of the game within the hour (sp_now).
let SPN = null;
let SPR = null;
async function sprLoad(){ await null; try { SPR = DEMO ? [{week:'2026-W45', pl:1, sponsor:'Nordlys Utstyr', kind:'sign:all', players:12, rendered:58, imp:41, nonview:14, undet:3, measured:0.948, viewable:0.745, re:22, sec:412.6, med:6.4, mean:9.1, clicks:3, buys:1}, {week:'2026-W44', pl:1, sponsor:'Nordlys Utstyr', kind:'sign:all', players:9, rendered:37, imp:25, nonview:10, undet:2, measured:0.946, viewable:0.714, re:11, sec:240.2, med:5.8, mean:8.2, clicks:1, buys:0}] : await rpc('admin_sp_report', {days:DAYS}); } catch (e){ SPR = {err:e.message}; } if (TAB === 'sponsorer') render(); }
async function spLoad(){ await null; try { SPN = DEMO ? [{id:1, name:'Nordlys Utstyr', kind:'founding', site:'https://example.org/nordlys', agreement:'Demo', active:true, placements:[{id:1, kind:'item', target:'garnhaler', data:{model:'Nordlys GH-200'}, active:true}]}] : await rpc('sp_admin_list', {}); } catch (e){ SPN = {err:e.message}; } if (TAB === 'sponsorer') render(); }
VIEW.sponsorer = () => {
  if (!SPN){ spLoad(); return '<p class="note">Henter …</p>'; }
  if (SPN.err) return card('Sponsorer', '<p class="warn">' + esc(SPN.err) + '</p>', 'Er migreringen supabase/migrations/20261102130000_sponsors.sql kjørt?');
  const on = SPN.filter(s => s.active), pl = SPN.reduce((a, s) => a + s.placements.filter(p => p.active).length, 0);
  const row = s => '<div class="card"><h3>' + esc(s.name) + ' <span class="note">' + esc(s.kind) + (s.active ? '' : ' · av') + '</span></h3>' +
    '<p class="note">Avtale: ' + esc(s.agreement) + (s.site ? ' · <a href="' + esc(s.site) + '" target="_blank" rel="noopener">' + esc(s.site) + '</a>' : '') + (s.to ? ' · til ' + new Date(s.to).toLocaleDateString('nb-NO') : '') + '</p>' +
    (s.placements.length ? '<table><tr><th>Plassering</th><th>Mål</th><th>Data</th><th></th></tr>' + s.placements.map(p => '<tr><td>' + esc(p.kind) + '</td><td>' + esc(p.target) + '</td><td>' + esc(JSON.stringify(p.data)) + '</td><td><button data-spon="p" data-id="' + p.id + '" data-v="' + (p.active ? 0 : 1) + '">' + (p.active ? 'Slå av' : 'Slå på') + '</button></td></tr>').join('') + '</table>' : '<p class="note">Ingen plasseringer.</p>') +
    '<div class="sprow"><select data-spk><option value="item">Utstyr (item)</option><option value="sign">Skilt (sign)</option><option value="event">Hendelse (event)</option><option value="press">Kystposten (press)</option><option value="look">Klær og maling (look)</option><option value="broker">Megler (broker)</option><option value="gift">Gave (gift)</option><option value="link">Lenke (link)</option></select>' +
    '<input data-spt placeholder="mål, f.eks. garnhaler" maxlength="40"><input data-spm placeholder="modellnavn, eller data som JSON" maxlength="400"><button data-spadd="' + s.id + '">Legg til plassering</button></div>' +
    '<button data-spon="s" data-id="' + s.id + '" data-v="' + (s.active ? 0 : 1) + '">' + (s.active ? 'Slå av sponsoren' : 'Slå på sponsoren') + '</button></div>';
  return '<div class="grid">' + kpi('Aktive sponsorer', nf(on.length, 0)) + kpi('Aktive plasseringer', nf(pl, 0)) + '</div>' +
    '<div class="card"><h3>Ny sponsor</h3><p class="note">Bare med skriftlig avtale. Navnet vises i spillet merket «Samarbeid». Logoen (valgfri) hentes av spillet med CORS og sjekkes her før den lagres. Forhåndsvis i spillet med #sptest (testsponsoren) før en ekte legges inn. Et malingsdesign i Malerverkstedet er plasseringen «Klær og maling» med målet <code>paint</code> og data som JSON: <code>{"name":"…","hull":"petrol","house":"hvit","ripe":"gul","vann":"hvit"}</code> (fargene er nøklene i Malerverkstedets palett; merket på skroget er sponsorens logo).</p>' +
    '<div class="sprow"><input id="spN" placeholder="Navn" maxlength="60"><select id="spK"><option value="founding">Founding partner</option><option value="vare">Vare</option><option value="sted">Sted</option><option value="sesong">Sesong</option><option value="megler">Megler</option></select>' +
    '<input id="spS" placeholder="https://… (nettsiden)" maxlength="200"><input id="spL" placeholder="https://… (logoen, valgfri)" maxlength="300"><input id="spA" placeholder="Avtalen (hvor den ligger)" maxlength="200"><button id="spNew">Legg til</button></div></div>' +
    (SPN.length ? SPN.map(row).join('') : '<p class="note">Ingen sponsorer ennå.</p>') + spReport() + '<p class="note"><a href="../#sptest" target="_blank" rel="noopener">Forhåndsvis spillet med testsponsoren ›</a></p>';
};
// the report per placement and week (4.4, after IAB/MRC 2.0, steg 66; 20261108231000_sp_view_iab.sql): per session and placement one
// rendered impression in one of three buckets (viewable, not viewable, undetermined), the measured share (measured / rendered), the
// viewable share (viewable / measured), the distribution, re-views, and the median and mean seconds of a viewable session; the CSV for
// the partner has the same columns
const SPCOLS = [['week', 'Uke'], ['sponsor', 'Sponsor'], ['kind', 'Plassering'], ['players', 'Unike spillere'], ['rendered', 'Gjengitt'], ['imp', 'Synlige'], ['nonview', 'Ikke synlige'], ['undet', 'Ubestemte'],
  ['measured', 'Målt andel'], ['viewable', 'Synlig andel'], ['re', 'Gjensyn'], ['sec', 'Sekunder sett'], ['med', 'Median synlig tid (s)'], ['mean', 'Snitt synlig tid (s)'], ['clicks', 'Klikk ut'], ['buys', 'Kjøp']];
const spPct = v => v == null ? '–' : nf(v * 100, 0) + ' %';
// the three buckets as one bar: viewable (green), not viewable (grey), undetermined (striped)
const spBk = r => { const n = (+r.imp || 0) + (+r.nonview || 0) + (+r.undet || 0) || 1, w = v => (100 * (+v || 0) / n).toFixed(1) + '%';
  return '<span class="spbk" title="Synlige ' + (r.imp || 0) + ', ikke synlige ' + (r.nonview || 0) + ', ubestemte ' + (r.undet || 0) + '"><i style="width:' + w(r.imp) + ';background:#3fa66b"></i><i style="width:' + w(r.nonview) + ';background:#8a96a3"></i><i style="width:' + w(r.undet) + ';background:repeating-linear-gradient(45deg,#c9a23a 0 3px,transparent 3px 6px)"></i></span>'; };
function spReport(){
  if (!SPR){ sprLoad(); return card('Rekkevidde', '<p class="note">Henter …</p>'); }
  if (SPR.err) return card('Rekkevidde', '<p class="warn">' + esc(SPR.err) + '</p>', 'Er migreringene supabase/migrations/20261102140000_sp_report.sql og 20261108231000_sp_view_iab.sql kjørt?');
  const T = SPR.reduce((a, r) => { a.r += +r.rendered || 0; a.v += +r.imp || 0; a.n += +r.nonview || 0; a.u += +r.undet || 0; a.t += (+r.mean || 0) * (+r.imp || 0); return a; }, {r:0, v:0, n:0, u:0, t:0});
  const kp = SPR.length ? '<div class="grid">' + kpi('Gjengitte visninger', nf(T.r, 0), 'banneret tegnet innen 150 m, per økt') + kpi('Målt andel', spPct(T.r ? (T.v + T.n) / T.r : null), 'utenom ubestemte (WebGL 1)') +
    kpi('Synlig andel', spPct(T.v + T.n ? T.v / (T.v + T.n) : null), 'synlige av de målte') + kpi('Snitt synlig tid', T.v ? nf(T.t / T.v, 1) + ' s' : '–', 'per synlig visning') + '</div>' : '';
  const cols = SPCOLS.map(c => c[0] === 'measured' || c[0] === 'viewable' ? [c[0], c[1], v => spPct(v)] : c[0] === 'sec' || c[0] === 'med' || c[0] === 'mean' ? [c[0], c[1], v => v == null ? '–' : nf(v, 1)] : c);
  cols.splice(8, 0, ['bk', 'Fordelingen', (v, r) => spBk(r)]);
  return card('Rekkevidde per uke', kp + (SPR.length ? '<div class="sptw">' + table(SPR, cols) + '</div>' : '<p class="note">Ingen målinger ennå.</p>') +
    '<button id="spCsv"' + (SPR.length ? '' : ' disabled') + '>Last ned CSV</button>',
    'Målt etter IAB/MRC <i>Intrinsic In-Game Advertising Measurement Guidelines 2.0</i> (utkastet fra juni 2022; se docs/sponsor/mediekort.md). En gjengitt visning er ett banner i én økt, tegnet innen 150 m mens noen spiller. Synlig: minst 1,5 % av skjermen, under 55°, minst halvparten innenfor skjermen og ikke skjult av 3D eller av spillets egne vinduer, i sikt og ikke om natta, i ett sekund i strekk; høyst én per økt, senere sekunder i strekk er gjensyn. Ubestemt: telefoner med WebGL 1, der skjulingen ikke kan måles. Sekunder sett er all tid banneret møtte kravene, også før sekundet. Bare fra spillere som deler statistikk, og ingenting mens spillet står urørt i to minutter eller siden er skjult. Klikk ut og kjøp er våre egne tall; retningslinjen dekker dem ikke.');
}
function spWire(){
  if ($('#spCsv')) $('#spCsv').onclick = () => { const cols = SPCOLS.map(c => c[0]), q = v => '"' + String(v == null ? '' : v).replace(/"/g, '""') + '"';
    const csv = [cols.join(';')].concat(SPR.map(r => cols.map(c => q(r[c])).join(';'))).join('\n'), a = document.createElement('a');
    a.href = URL.createObjectURL(new Blob(['\ufeff' + csv], {type:'text/csv'})); a.download = 'sponsorer-rekkevidde.csv'; a.click(); };
  const go = async (fn, args) => { try { if (!DEMO) await rpc(fn, args); SPN = null; render(); } catch (e){ alert(e.message); } };
  if ($('#spNew')) $('#spNew').onclick = () => { const n = $('#spN').value.trim(), a = $('#spA').value.trim(); if (!n || a.length < 3){ alert('Navn og avtale må fylles inn.'); return; }
    // the logo (on the banner, the flag and a paint design's hull): the game fetches it with CORS, so it is tried the same way here first; one that cannot be fetched so would never show
    const lg = $('#spL').value.trim(), put = () => go('sp_admin_put', {id:null, name:n, kind:$('#spK').value, logo:lg || null, site:$('#spS').value.trim() || null, agreement:a});
    if (!lg){ put(); return; } if (!/^https:\/\//.test(lg)){ alert('Logoen må ha en adresse som begynner med https://.'); return; }
    const im = new Image(); im.crossOrigin = 'anonymous'; im.onload = put; im.onerror = () => alert('Logoen kan ikke hentes slik spillet henter den (med CORS). Serveren den ligger på, må sende Access-Control-Allow-Origin; ellers vises navnet i stedet på banneret, og ingenting på skroget. Legg den et annet sted og prøv igjen.'); im.src = lg; };
  document.querySelectorAll('[data-spon]').forEach(b => b.onclick = () => go('sp_admin_on', {what:b.dataset.spon, id:+b.dataset.id, on_:b.dataset.v === '1'}));
  document.querySelectorAll('[data-spadd]').forEach(b => b.onclick = () => { const r = b.closest('.sprow'), t = r.querySelector('[data-spt]').value.trim(), m = r.querySelector('[data-spm]').value.trim();
    if (!/^[A-Za-z0-9_:-]{1,40}$/.test(t)){ alert('Målet må være en nøkkel som garnhaler eller jukse.'); return; } // (the third field: a model's name, or the placement's data as JSON, as a paint design's: look, paint, {"name":"…","hull":"petrol","ripe":"gul"})
    let data = m ? {model:m} : {}; if (m[0] === '{'){ try { data = JSON.parse(m); } catch (e){ alert('Dataene er ikke gyldig JSON.'); return; } if (!data || typeof data !== 'object' || Array.isArray(data)){ alert('Dataene må være et objekt.'); return; } }
    // a paint design (look on paint): only the paint shop's own colours (the keys of HULLPAL in src/js/vessel3d.js, without the earned one), and at least one of them
    const kind = r.querySelector('[data-spk]').value;
    if (kind === 'look' && t === 'paint'){ const PAL = ['hvit', 'krem', 'lysgra', 'antrasitt', 'sort', 'marine', 'kobolt', 'himmel', 'petrol', 'flaske', 'mose', 'oksblod', 'rod', 'oransje', 'gul', 'oker'], CK = ['hull', 'house', 'deck', 'ripe', 'totone', 'vann', 'stripe'];
      const bad = CK.filter(k => k in data && !PAL.includes(data[k])); if (bad.length){ alert('Ukjent farge i ' + bad.join(', ') + '. Fargene er: ' + PAL.join(', ') + '.'); return; }
      if (!CK.some(k => k in data)){ alert('Et malingsdesign trenger minst én farge (hull, house, deck, ripe, totone, vann eller stripe).'); return; } }
    go('sp_admin_place', {sponsor:+b.dataset.spadd, kind, target:t, data}); });
}
