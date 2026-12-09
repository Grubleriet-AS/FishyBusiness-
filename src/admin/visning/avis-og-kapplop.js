// ---------- Kystposten's stories (supabase/migrations/20261007170000_news.sql; the game's core/09h-press.js) ----------
// What the players' games have put in the shared paper: the kind, the boat's and the company's names and the numbers. The words are
// written in each reader's game. One that should not be there is taken away for everyone.
let NW = null;
const NW_KIND = {boat:'Båtkjøp', name:'Båtdåp', aground:'Grunnstøting', rescue:'Redning', salv:'Berging', foto:'Fyrbilde', fish:'Storfisk', fs:'Fartstid', ach:'Merker', as:'Aksjeselskap'};
async function nwLoad(){ await null; try { NW = DEMO ? [{id:1, at:new Date(Date.now() - 36e5).toISOString(), kind:'aground', boat:'Havørn', company:'', d:{type:'sjark'}, removed:false, user:'Havfisker88'}] : await rpc('admin_news', {lim:200}); } catch (e){ NW = {err:e.message}; } if (TAB === 'avis') render(); }
// ---------- Kappløpet (KL3, steg 118; supabase/migrations/20261113200000_kapplop.sql admin_lop): the attempts of the period as sums,
// never names: registered (the event lop_start, only from players who share statistics), cast off, finished, broken and why, the
// average time per class, the share with a trim on during a leg (V7 A: trim is shown only here), the share that hopped to the start in the
// six hours before casting off, and the attempts the server flagged (who: the tab Juks). Read before anything in the race is adjusted
let LPA = null;
const LP_CLS = {sakte:'Sakte', middels:'Middels', rask:'Rask', hav:'Havfartøy'}, LP_WHY = {slep:'Slep', salg:'Båten solgt', bytte:'Båten byttet', avbrutt:'Avbrutt av spilleren', ny:'Nytt forsøk startet', maal:'Mål'},
  LP_FLAG = {fast:'For rask etappe eller tid', trk:'Sporet (sprang)', start:'Ikke fra kaia i Lindesnes', cp:'Ikke ved sjekkpunktet eller mållinja', hopp:'Hopp i løpet', seq:'Etappene henger ikke sammen', legs:'Mål uten alle etappene'};
async function lpaLoad(){ await null; try { LPA = DEMO ? {days:DAYS, reg:41, started:33, run:6, done:19, dnf:8, why:{avbrutt:4, slep:2, ny:1, salg:1}, cls:{sakte:{n:9, avg:9860}, middels:{n:6, avg:6930}, rask:{n:3, avg:3410}, hav:{n:1, avg:5280}}, trim:38, hop:21, flag:2, flags:{fast:1, trk:1}, weeks:{'2026-W46':8, '2026-W47':11}}
    : await rpc('admin_lop', {days:DAYS}); } catch (e){ LPA = {err:e.message}; } LPA.days = LPA.days || DAYS; LPA.at = DAYS; if (TAB === 'kapplop') render(); }
const lpHm = m => { m = Math.round(m || 0); const d = Math.floor(m / 1440), h = Math.floor(m % 1440 / 60); return (d ? d + ' d ' : '') + h + ' t ' + (m % 60) + ' min'; };
VIEW.kapplop = () => {
  if (!LPA || (!LPA.loading && LPA.at !== DAYS)){ LPA = {loading:true}; lpaLoad(); return card('Kappløpet', '<p class="note">Henter …</p>'); }   // (again when the period changes)
  if (LPA.loading) return card('Kappløpet', '<p class="note">Henter …</p>');
  if (LPA.err) return card('Kappløpet', '<p class="warn">' + esc(LPA.err) + '</p>', 'Er migreringen supabase/migrations/20261113200000_kapplop.sql kjørt?');
  const A = LPA, ob = (o, names) => Object.entries(o || {}).sort((a, b) => b[1] - a[1]).map(([k, n]) => ({k:names[k] || k, n}));
  return '<div class="grid">' + kpi('Påmeldt', nf(A.reg, 0), 'hendelsen lop_start') + kpi('Kastet loss', nf(A.started, 0)) + kpi('I mål', nf(A.done, 0)) + kpi('Brutt', nf(A.dnf, 0)) + kpi('Underveis', nf(A.run, 0)) +
      kpi('Med trim i en etappe', A.trim == null ? '–' : nf(A.trim, 0) + ' %') + kpi('Hoppet til startstreken', A.hop == null ? '–' : nf(A.hop, 0) + ' %', 'de seks timene før') + kpi('Med merke', nf(A.flag, 0)) + '</div>' +
    card('Snittida per klasse (i mål, uten merke)', table(Object.keys(LP_CLS).filter(k => A.cls && A.cls[k]).map(k => ({cls:LP_CLS[k], n:A.cls[k].n, avg:A.cls[k].avg})), [['cls', 'Klasse'], ['n', 'I mål'], ['avg', 'Snittid (spilltid)', v => esc(lpHm(v))]])) +
    card('Hvorfor forsøkene ble brutt', table(ob(A.why, LP_WHY), [['k', 'Grunn'], ['n', 'Antall']])) +
    card('Forsøkene med merke', table(ob(A.flags, LP_FLAG), [['k', 'Sjekken'], ['n', 'Antall']]), 'Et forsøk med merke står aldri på tavla for andre (eieren ser sin egen tid og får ikke vite noe). Hvem som har merket, står under Juks, der «Fjern merket» setter forsøkene tilbake på tavla.') +
    card('I mål per uke', table(Object.entries(A.weeks || {}).sort().reverse().map(([w, n]) => ({w, n})), [['w', 'Uke'], ['n', 'I mål']]), 'Summer for de siste ' + nf(A.days, 0) + ' dagene, aldri navn. Trim vises bare her, aldri på tavla.');
};
VIEW.avis = () => {
  if (!NW){ nwLoad(); return '<p class="note">Henter …</p>'; }
  if (NW.err) return card('Kystposten', '<p class="warn">' + esc(NW.err) + '</p>', 'Er migreringen supabase/migrations/20261007170000_news.sql kjørt?');
  const live = NW.filter(r => !r.removed), by = {}; for (const r of live) by[r.kind] = (by[r.kind] || 0) + 1;
  return '<div class="grid">' + kpi('Saker', nf(live.length, 0), nf(NW.length - live.length, 0) + ' tatt bort') + Object.entries(by).map(([k, n]) => kpi(NW_KIND[k] || k, nf(n, 0), '')).join('') + '</div>' +
    '<div class="card"><button id="nwR">Oppdater</button> <span class="note">Sakene spillene har lagt i den felles avisa. Tar du en bort, forsvinner den for alle.</span></div>' +
    (NW.length ? card('Sakene', '<table><tr><th>Når</th><th>Sak</th><th>Båt</th><th>Rederi</th><th>Tall</th><th>Spiller</th><th></th></tr>' + NW.map(r => '<tr><td class="note">' + new Date(r.at).toLocaleString('nb-NO') + '</td><td>' + esc(NW_KIND[r.kind] || r.kind) + '</td><td>' + esc(r.boat) + '</td><td>' + esc(r.company) + '</td><td class="note">' + esc(JSON.stringify(r.d)) + '</td><td class="note">' + esc(r.user) + '</td><td>' +
      (r.removed ? '<span class="warn">Tatt bort</span>' : '<button data-nwdel="' + r.id + '">Ta bort</button>') + '</td></tr>').join('') + '</table>') : '<p class="note">Ingen saker ennå.</p>');
};
function nwWire(){
  if ($('#nwR')) $('#nwR').onclick = () => { NW = null; render(); };
  document.querySelectorAll('[data-nwdel]').forEach(b => b.onclick = async () => {
    b.disabled = true; try { if (!DEMO) await rpc('admin_news_remove', {id:+b.dataset.nwdel}); else NW.find(x => x.id === +b.dataset.nwdel).removed = true; NW = DEMO ? NW : null; render(); }
    catch (e){ b.disabled = false; alert(e.message); } });
}
