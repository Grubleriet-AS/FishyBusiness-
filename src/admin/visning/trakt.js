// ---------- the funnel (supabase/migrations/20261007150000_funnel.sql; docs/engasjement.md point 9) ----------
// From the envelope to the third landing and the registration, and how many come back: each step's count, its share of those who
// started and of the step before. The largest fall is marked; that is where the next change goes, and the weeks below show whether
// a change moved it (one change at a time).
let FN = null;
// CB4 (steg 236, The Cold Blue): the funnel for one address (detstorebla.no or thecoldbluegame.com) and/or one language, from the game's
// start event (ui/10f-cloud.js cloudBegin) by admin_funnel_split (supabase/migrations/20261214200000_cb4_felles.sql); '' is all. Before the
// migration, or for players who started before 236, the address is «ukjent». Without the migration the funnel is admin_funnel as before.
const FN_F = {site:'', lang:''};
const FN_SITE = [['', 'Alle adresser'], ['no', 'detstorebla.no'], ['com', 'thecoldbluegame.com'], ['ukjent', 'Ukjent (startet før 14.12.2026)']];
const FN_LANG = [['', 'Alle språk'], ['no', 'Norsk'], ['en', 'Engelsk'], ['ukjent', 'Ukjent']];
const FN_STEPS = [['start', 'Åpnet spillet (konvolutten)'], ['catch', 'Første fangst'], ['land1', 'Første levering'], ['land3', 'Tredje levering'], ['reg', 'Registrert']];
// FN is the funnel for every player, as before: the tabs Status and Mediekort read it too. A pick of the address or the language goes to
// FNF and is shown in this tab alone (the kontroll of steg 236: the other tabs showed the picked players as if they were everyone)
let FNF = null;
const fnPicked = () => !!(FN_F.site || FN_F.lang);
async function fnLoad(){ await null;
  try { FN = DEMO ? fnDemo({}) : await rpc('admin_funnel_split', {weeks:8, site_:null, lang_:null}); }
  catch (e){ try { FN = Object.assign(await rpc('admin_funnel', {weeks:8}), {nosplit:true}); } catch (e2){ FN = {err:e2.message}; } }
  if (TAB === 'trakt' || TAB === 'status') render(); }
async function fnfLoad(){ await null; const f = {site:FN_F.site, lang:FN_F.lang};
  try { FNF = DEMO ? fnDemo(f) : await rpc('admin_funnel_split', {weeks:8, site_:f.site || null, lang_:f.lang || null}); } catch (e){ FNF = {err:e.message, split:true}; }
  if (FN_F.site !== f.site || FN_F.lang !== f.lang) FNF = null;   // (the pick changed while it was fetched: fetched again)
  if (TAB === 'trakt') render(); }
function fnWire(){ for (const [id, k] of [['fnSite', 'site'], ['fnLang', 'lang']]){ const el = $('#' + id); if (el) el.onchange = () => { FN_F[k] = el.value; FNF = null; render(); }; } }
function fnDemo(F){
  const W = [];
  for (let i = 0; i < 6; i++){ const s = 40 + i * 7, wk = new Date(Date.now() - i * 7 * 864e5).toISOString().slice(0, 10);
    W.push({wk, start:s, catch:Math.round(s * 0.9), land1:Math.round(s * 0.7), land3:Math.round(s * 0.45), reg:Math.round(s * 0.3), d1:Math.round(s * 0.4), d1n:i ? s : Math.round(s * 0.7),
      d7:i ? Math.round(s * 0.2) : 0, d7n:i ? s : 0, d30:i >= 5 ? Math.round(s * 0.08) : 0, d30n:i >= 5 ? s : 0,
      tier:i < 2 ? Math.round(s * 0.25) : 0, tier7:i === 1 ? Math.round(s * 0.25) : 0}); }
  // (the demo's split: the weeks scaled by the share of the groups chosen, so a pick shows in the numbers)
  const GF = [['no', 'no', 0.62], ['com', 'en', 0.22], ['ukjent', 'no', 0.13], ['no', 'en', 0.03]], gf = GF.filter(([si, la]) => (!F.site || si === F.site) && (!F.lang || la === F.lang)).reduce((a, g) => a + g[2], 0);
  if (F.site || F.lang) for (const w of W) for (const k of Object.keys(w)) if (k !== 'wk') w[k] = Math.round(w[k] * gf);
  const all = {}; for (const k of Object.keys(W[0]).filter(k => k !== 'wk')) all[k] = W.reduce((a, r) => a + r[k], 0);
  const tot = {}; for (const k of Object.keys(all)) tot[k] = Math.round(all[k] / (F.site || F.lang ? gf || 1 : 1));
  const groups = GF.map(([site, lang, f]) => {
    const g = {site, lang}; for (const k of ['start', 'catch', 'land1', 'land3', 'reg', 'd1', 'd1n', 'd7', 'd7n']) g[k] = Math.round(tot[k] * f * (site === 'com' && k !== 'start' && k !== 'd1n' && k !== 'd7n' ? 0.9 : 1)); return g; });
  return {all, weeks:W, groups, site:F.site || null, lang:F.lang || null};
}
VIEW.trakt = () => {
  if (!FN){ fnLoad(); return '<p class="note">Henter …</p>'; }
  const G = FN.groups;   // (every group side by side, from the funnel for everyone)
  if (fnPicked() && !FNF) fnfLoad();
  const FN0 = FN; { const FN = fnPicked() ? FNF || {wait:true} : FN0;
  // the address and the language to look at (CB4): the choice, and every group side by side under the funnel
  const sel = (id, opts, v) => '<select id="' + id + '">' + opts.map(([k, nm]) => '<option value="' + k + '"' + (k === v ? ' selected' : '') + '>' + esc(nm) + '</option>').join('') + '</select>';
  const pick = '<div class="card"><label>Adresse ' + sel('fnSite', FN_SITE, FN_F.site) + '</label> <label>Språk ' + sel('fnLang', FN_LANG, FN_F.lang) + '</label> <span class="note">' +
    (FN0.nosplit ? 'Delingen etter adresse og språk kommer når migreringen supabase/migrations/20261214200000_cb4_felles.sql er kjørt.' : 'Hele trakten under gjelder bare spillerne valgt her. Adressen er den spilleren kom inn på første gang.') + '</span></div>';
  if (FN.wait) return pick + '<p class="note">Henter …</p>';
  if (FN.err) return pick + card('Trakt', '<p class="warn">' + esc(FN.err) + '</p>', FN.split ? 'Er migreringen supabase/migrations/20261214200000_cb4_felles.sql kjørt?' : 'Er migreringen supabase/migrations/20261107160000_funnel_tier.sql (før den 20261007150000_funnel.sql) kjørt?');
  const A = FN.all || {}, s0 = Math.max(1, A.start || 0), r = (v, of) => of ? Math.round(v / of * 100) + ' %' : '–';
  let worst = null;
  for (let i = 1; i < FN_STEPS.length; i++){ const a = A[FN_STEPS[i - 1][0]] || 0, b = A[FN_STEPS[i][0]] || 0, fall = a ? 1 - b / a : 0; if (a && (!worst || fall > worst.fall)) worst = {i, fall}; }
  const rows = FN_STEPS.map(([k, nm], i) => { const n = A[k] || 0, prev = i ? A[FN_STEPS[i - 1][0]] || 0 : n, w = Math.round(n / s0 * 100);
    return '<tr' + (worst && worst.i === i ? ' class="worst"' : '') + '><td>' + esc(nm) + '</td><td>' + nf(n, 0) + '</td><td style="width:40%"><div class="bar"><i style="width:' + w + '%"></i></div></td><td class="note">' + w + ' %</td><td class="note">' + (i ? r(n, prev) : '') + '</td></tr>'; }).join('');
  const back = (k, nm) => kpi(nm, r(A[k] || 0, A[k + 'n'] || 0), nf(A[k] || 0, 0) + ' av ' + nf(A[k + 'n'] || 0, 0));
  // the upgrades (OPP4, 20261107160000_funnel_tier.sql): a tier bought within day 7 (shop_buy with lv, the yard's upg), of those who have
  // had seven days; how far the weeks not over have come stands under it. Before 07.11.2026 there were no tiers to buy, so the weeks
  // before are the zero to compare with
  const tierK = A.tier == null ? kpi('Kjøpt trinn innen dag 7', '–', 'migreringen 20261107160000_funnel_tier.sql er ikke kjørt')
    : kpi('Kjøpt trinn innen dag 7', r(A.tier7 || 0, A.d7n || 0), nf(A.tier7 || 0, 0) + ' av ' + nf(A.d7n || 0, 0) + ' som har hatt sju dager · så langt ' + nf(A.tier || 0, 0) + ' av ' + nf(A.start || 0, 0));
  const gName = g => (FN_SITE.find(x => x[0] === g.site) || [0, g.site])[1].replace(/ \(.*\)$/, '') + ' · ' + (FN_LANG.find(x => x[0] === g.lang) || [0, g.lang])[1];
  const groups = G ? card('Per adresse og språk', table(G, [['site', 'Adresse og språk', (v, x) => esc(gName(x))], ['start', 'Startet', v => nf(v, 0)], ['catch', 'Fangst', (v, x) => r(v, x.start)],
      ['land1', '1. levering', (v, x) => r(v, x.start)], ['land3', '3. levering', (v, x) => r(v, x.start)], ['reg', 'Registrert', (v, x) => r(v, x.start)], ['d1', 'Dag 1', (v, x) => r(v, x.d1n)], ['d7', 'Dag 7', (v, x) => r(v, x.d7n)]]),
      'Alle spillerne som deler bruksstatistikk, delt etter adressen de kom inn på første gang og språket de spiller på. «Ukjent» adresse er de som startet før 14.12.2026, da spillet begynte å sende den. Dag 1 og 7 regnes av dem som har hatt så lang tid.') : '';
  return pick + '<div class="grid">' + kpi('Åpnet spillet', nf(A.start || 0, 0), 'med statistikk') + back('d1', 'Tilbake etter 1 døgn') + back('d7', 'Tilbake etter 7 dager') + back('d30', 'Tilbake etter 30 dager') + tierK + '</div>' +
    '<div class="card"><button id="fnR">Oppdater</button> <span class="note">Fra konvolutten til tredje levering og registrering, og hvor mange som kommer tilbake. Bare spillere som deler bruksstatistikk. Endre én ting om gangen og se på tallene før neste.</span></div>' +
    card('Trakten', '<table><tr><th>Steg</th><th>Spillere</th><th></th><th>Av alle</th><th>Av forrige</th></tr>' + rows + '</table>',
      worst ? 'Størst frafall før «' + esc(FN_STEPS[worst.i][1]) + '»: ' + Math.round(worst.fall * 100) + ' % kommer ikke videre. Der er neste sted å gjøre noe.' : '') +
    card('Per uke de startet', table(FN.weeks, [['wk', 'Uke fra', v => esc(String(v).slice(0, 10))], ['start', 'Startet'], ['catch', 'Fangst', (v, x) => r(v, x.start)], ['land1', '1. levering', (v, x) => r(v, x.start)],
      ['land3', '3. levering', (v, x) => r(v, x.start)], ['reg', 'Registrert', (v, x) => r(v, x.start)], ['d1', 'Dag 1', (v, x) => r(v, x.d1n)], ['d7', 'Dag 7', (v, x) => r(v, x.d7n)], ['d30', 'Dag 30', (v, x) => r(v, x.d30n)],
      ['tier', 'Trinn ≤ dag 7', (v, x) => v == null ? '–' : r(v, x.start)]]),
      'Andel av dem som startet den uka. Dag 1, 7 og 30 regnes av dem som har hatt så lang tid. «Trinn ≤ dag 7» er kjøpt kniv, høtt eller et annet trinn innen sju dager (fra 07.11.2026); en uke som ikke er sju dager gammel, er ikke ferdig.') + groups + opView() + tuView() + ttView() + hbView() + ovView() + rgView() + inView() + anaView(); }
};
// ---------- the opening for every new player, from the saves (supabase/migrations/20261201230000_apning.sql; core/05-vessels.js openSum;
// Jonas 01.12.2026 «Tell fra lagringene») ----------
// The usage statistics see only those who consent, and the consent is asked after the letter and the boat's name, so the first minute is
// blind there. This is read from the summary every save carries: of the accounts made in the last days, how many saved at all, took over
// the boat, picked the start, got the naust, did each step of the first trip, got the first fish, landed and finished. Games begun before
// (no «op» in the summary) are left out. The link a game came by (?fra=, one per video or ad) gives the table under it.
let OPN = null; const OPN_DAYS = 14;
async function opLoad(){ await null; try { OPN = DEMO ? opDemo() : await rpc('admin_opening', {days:OPN_DAYS}); } catch (e){ OPN = {err:e.message}; } if (TAB === 'trakt') render(); }
function opDemo(){ const st = {}; let n = 640; for (const [id] of TUT_STEPS){ n = Math.round(n * 0.97); st[id] = n; }
  return {days:14, since:'2026-12-03', accounts:1400, nosave:114, old:3, saved:1286, tk:780, pk:700, mp:690, naust:640, no3d:22, f1:Math.round(st.sail * 0.99), ln1:Math.round(st.cast2 * 0.99), ln2:360, ln3:300, dn:st.goal, st,
    lm:900, lt:880, le:520, lr:470, ltk:430, o36:1100, o36_ln1:170, o36_ln2:100, o36_ln3:88,
    fra:[{fra:'tt-trailer', n:520, tk:330, pk:300, mp:296, naust:280, f1:240, ln1:220, dn:200}, {fra:'tt-nordlys', n:180, tk:100, pk:92, mp:91, naust:85, f1:70, ln1:60, dn:52}]}; }
// a short funnel of its own under the opening (steg 254): each step's count and its share of the one before; nothing when the server's
// function is from before it (the field missing)
function opSub(title, steps, foot){
  if (steps[0][2] == null) return '';
  let prev = null;
  const rows = steps.map(([, nm, n]) => { n = n || 0; const of = prev ? Math.round(n / prev * 100) + ' %' : ''; prev = n; return '<tr><td>' + esc(nm) + '</td><td>' + nf(n, 0) + '</td><td class="note" style="white-space:nowrap">' + of + '</td></tr>'; }).join('');
  return card(title, '<table><tr><th>Steg</th><th>Spillere</th><th>Av forrige</th></tr>' + rows + '</table>', foot);
}
function opView(){
  if (!OPN){ opLoad(); return '<p class="note">Henter …</p>'; }
  if (OPN.err) return card('Åpningen for alle nye', '<p class="warn">' + esc(OPN.err) + '</p>', 'Er migreringen supabase/migrations/20261201230000_apning.sql kjørt?');
  const O = OPN, st = O.st || {}, base = Math.max(1, O.accounts || 0);
  const steps = [['accounts', 'Nye kontoer', O.accounts], ['saved', 'Første lagring', O.saved], ['tk', '«Ta over» (brevet lest)', O.tk], ['pk', '«Start her»', O.pk], ['mp', 'Kartet lastet', O.mp],
    ['naust', 'Naustet' + (O.no3d ? ' (' + nf(O.no3d, 0) + ' uten 3D)' : ''), O.naust]];
  // (the first fish comes aboard while the step «fish» is on, and the first landing before «land» is marked done: each goes before its step)
  for (const [id, nm] of TUT_STEPS){ if (id === 'fish') steps.push(['f1', 'Første fisk om bord', O.f1]); if (id === 'land') steps.push(['ln1', 'Første levering', O.ln1]); steps.push(['t_' + id, 'Første tur: ' + nm, st[id]]); }
  steps.push(['dn', 'Første tur ferdig', O.dn]); if (O.ln2 != null) steps.push(['ln2', 'Andre levering', O.ln2]); steps.push(['ln3', 'Tredje levering', O.ln3]);
  let prev = null, worst = null;
  const rows = steps.map(([k, nm, n], i) => { n = n || 0; const w = Math.round(n / base * 100), fall = prev ? 1 - n / prev : 0;
    if (prev && n < prev && k !== 'ln2' && k !== 'ln3' && (!worst || fall > worst.fall)) worst = {nm, fall};
    const of0 = k === 'ln3' && O.ln2 != null ? O.ln2 : prev, of = of0 ? Math.round(n / of0 * 100) + ' %' : ''; if (k !== 'ln2' && k !== 'ln3') prev = n || prev;   // (the third landing of the second)
    return '<tr><td>' + esc(nm) + '</td><td>' + nf(n, 0) + '</td><td style="width:30%"><div class="bar"><i style="width:' + Math.min(100, w) + '%"></i></div></td><td class="note" style="white-space:nowrap">' + w + ' %</td><td class="note" style="white-space:nowrap">' + of + '</td></tr>'; }).join('');
  const pct = (v, x) => nf(v || 0, 0) + (x.n ? ' <span class="note" style="white-space:nowrap">' + Math.round((v || 0) / x.n * 100) + ' %</span>' : '');
  return card('Åpningen for alle nye (fra lagringene)', '<p class="note">Kontoer laget de siste ' + (O.days || OPN_DAYS) + ' dagene' + (O.since ? ' (fra ' + esc(String(O.since).slice(0, 10)) + ', da den første nye starten kom)' : '') + ', også de som ikke deler statistikk. Lest fra sammendraget i lagringen, ingenting hentet fra enheten.' +
      (O.old ? ' ' + nf(O.old, 0) + ' spill begynt før dette er holdt utenfor.' : '') + '</p><table><tr><th>Steg</th><th>Spillere</th><th></th><th>Av nye</th><th>Av forrige</th></tr>' + rows + '</table>',
      (worst ? 'Størst frafall før ' + (/^«/.test(worst.nm) ? esc(worst.nm) : '«' + esc(worst.nm) + '»') + ': ' + Math.round(worst.fall * 100) + ' % kommer ikke videre. ' : '') + '«Første lagring» mangler for dem som gikk før spillet rakk å lagre. Første tur ferdig teller som alle trinnene.') +
    opSub('Brevet, steg for steg', [['lm', 'Spill med brevets målepunkter', O.lm], ['lt', 'Brevet vist', O.lt], ['le', 'Konvolutten åpnet', O.le], ['lr', '«Ta over» vist (brevet åpnet helt)', O.lr], ['ltk', '«Ta over» trykket', O.ltk]],
      'Bare spill fra utgaven med målepunktene i brevet (steg 254, 10.12.2026). Hvert trinn lagres med en gang, og lagringen går opp når siden legges bort eller lukkes.') +
    opSub('Fra første til tredje levering (spill eldre enn 36 timer)', [['o36', 'Spill begynt for minst 36 timer siden', O.o36], ['o36_ln1', 'Første levering', O.o36_ln1], ['o36_ln2', 'Andre levering', O.o36_ln2], ['o36_ln3', 'Tredje levering', O.o36_ln3]],
      'De yngre spillene har ikke rukket neste levering, så de er holdt utenfor her. Måltallet for Første uka (docs/planer/forste-uka.md) er andre levering av første.') +
    card('Per lenke (?fra=)', table(O.fra || [], [['fra', 'Lenke', v => esc(v)], ['n', 'Spill med lagring'], ['tk', '«Ta over»', pct], ['pk', '«Start her»', pct], ['mp', 'Kartet', pct], ['naust', 'Naustet', pct], ['f1', 'Første fisk', pct], ['ln1', 'Levert', pct], ['dn', 'Første tur ferdig', pct]]),
      'Én lenke per video eller annonse, for eksempel detstorebla.no/?fra=tt-fratil-v2. Lenka lagres i spillet når det begynner, så en konto som gikk før første lagring, har ingen lenke. Trinnene i første tur per lenke står ikke her, bare hovedstegene.');
}
// ---------- the first trip's steps (supabase/migrations/20261010100000_tut_steps.sql; the game's ui/07b-first-trip.js; docs/onboarding.md) ----------
// Each step of the guided first trip in the game's order: how many reached it of those who began the guide, and the median real
// seconds it took. Where the count falls off, or the seconds pile up, is where the guide is changed next.
// the steps of the first trip since Onboarding 2 (O2–O5, 27.10.2026, docs/planer/onboarding-2.md); the steps before it (n2, n3, chip,
// kino, cam, luck, haill, the look round on the way home, ice, crew …) are still in the events but no longer in the trip
const TUT_STEPS = [['n1', 'Naustet'], ['nout', 'Gå ut'], ['intro', 'Båten'], ['gps', 'Åpne kartplotteren'], ['route1', 'Rute til feltet'], ['fish2', 'Fisketid på punktet'], ['cast1', 'Kast loss'],
  ['sail', 'På vei ut'], ['fish', 'Juksa / jukse selv'], ['deck', 'Bløgging og sløying'], ['full', 'Fisket ferdig'], ['route2', 'Rute til mottaket'], ['cast2', 'Kast loss hjem'], ['land', 'Levert'],
  ['slip', 'Sluttseddelen'], ['reg', 'Registrering'], ['goal', 'Neste mål']];
let TU = null;
async function tuLoad(){ await null; try { TU = DEMO ? tuDemo() : await rpc('admin_tut', {weeks:8}); } catch (e){ TU = {err:e.message}; } if (TAB === 'trakt') render(); }
function tuDemo(){ const st = {}; let n = 40; TUT_STEPS.forEach(([id], i) => { n = Math.max(12, n - (i % 4 === 0 ? 2 : 0)); st[id] = {n, med:20 + (i * 37) % 90, settled:i % 3}; }); return {started:40, steps:st, done:12, doneMed:1560}; }
function tuView(){
  if (!TU){ tuLoad(); return '<p class="note">Henter …</p>'; }
  if (TU.err) return card('Første tur', '<p class="warn">' + esc(TU.err) + '</p>', 'Er migreringen supabase/migrations/20261010100000_tut_steps.sql kjørt?');
  const all = Math.max(1, TU.started || 0), st = TU.steps || {}, mm = s => s == null ? '–' : s >= 90 ? Math.round(s / 60) + ' min' : Math.round(s) + ' s';
  let worst = null, prev = TU.started || 0;
  const rows = TUT_STEPS.map(([id, nm], i) => { const x = st[id] || {}, n = x.n || 0, w = Math.round(n / all * 100), fall = prev ? 1 - n / prev : 0;
    if (prev && n < prev && (!worst || fall > worst.fall)) worst = {i, fall}; const r = '<tr data-i="' + i + '"><td class="note">' + (i + 1) + '</td><td>' + esc(nm) + ' <span class="note">' + id + '</span></td><td>' + nf(n, 0) + '</td><td style="width:35%"><div class="bar"><i style="width:' + w + '%"></i></div></td><td class="note">' + w + ' %</td><td class="note">' + mm(x.med) + '</td></tr>';
    prev = n || prev; return r; }).join('');
  const body = '<table><tr><th></th><th>Trinn</th><th>Spillere</th><th></th><th>Av dem som begynte</th><th>Median tid</th></tr>' + rows + '</table>';
  return '<div class="grid">' + kpi('Begynte på Første tur', nf(TU.started || 0, 0), 'siste 8 uker, med statistikk') + kpi('Fullførte', nf(TU.done || 0, 0), Math.round((TU.done || 0) / all * 100) + ' % av dem som begynte') + kpi('Median tid, hele turen', mm(TU.doneMed), 'ekte tid') + '</div>' +
    card('Første tur, trinn for trinn', body, worst ? 'Størst frafall før «' + esc(TUT_STEPS[worst.i][1]) + '»: ' + Math.round(worst.fall * 100) + ' % kommer ikke videre. Tida er ekte sekunder på trinnet (trinn som ble avgjort av et senere trinn teller ikke).' : 'Tida er ekte sekunder på trinnet.');
}
// ---------- The first trip's clock (supabase/migrations/20261027120000_tut_time.sql; Onboarding 2, O0) ----------
// Per region of the start (the game's REGIONS in ui/08c-start.js) and for the whole coast: the time to the first fish from the letter's
// «Ta over» (the goal is five minutes), and how long the map and Father's naust took after «Start her». 'ukjent': steps sent before 27.10.2026.
const TT_REG = [['alle', 'Hele kysten'], ['ofin', 'Øst-Finnmark'], ['vfin', 'Vest-Finnmark'], ['troms', 'Troms'], ['lofv', 'Lofoten og Vesterålen'], ['hel', 'Helgeland og Salten'],
  ['tro', 'Trøndelag'], ['more', 'Møre og Romsdal'], ['vest', 'Vestlandet'], ['sor', 'Rogaland og Sørlandet'], ['ukjent', 'Uten landsdel (før 27.10)']];
let TT = null;
async function ttLoad(){ await null; try { TT = DEMO ? ttDemo() : await rpc('admin_tut_time', {weeks:8}); } catch (e){ TT = {err:e.message}; } if (TAB === 'trakt') render(); }
function ttDemo(){ const o = {}; TT_REG.forEach(([r], i) => { o[r] = {started:20 - i, fish:14 - i, done:9 - (i >> 1), fishMed:240 + i * 25, fishP90:520 + i * 30, fish5:8 - (i >> 1), fishBoatMed:150 + i * 20, loads:18 - i, mapMed:6 + i, mapP90:14 + i, naustMed:11 + i, naustP90:30 + i, noRoom:i % 3, letterMed:40}; }); return o; }
function ttView(){
  if (!TT){ ttLoad(); return '<p class="note">Henter …</p>'; }
  if (TT.err) return card('Tid til første fisk', '<p class="warn">' + esc(TT.err) + '</p>', 'Er migreringen supabase/migrations/20261027120000_tut_time.sql kjørt?');
  const mm = s => s == null ? '–' : s >= 90 ? (Math.round(s / 6) / 10).toString().replace('.', ',') + ' min' : Math.round(s) + ' s', a = TT.alle || {};
  const rows = TT_REG.filter(([r]) => TT[r]).map(([r, nm]) => { const x = TT[r];
    return '<tr><td>' + esc(nm) + '</td><td>' + nf(x.started || 0, 0) + '</td><td>' + nf(x.fish || 0, 0) + '</td><td>' + nf(x.done || 0, 0) + '</td><td>' + mm(x.fishMed) + '</td><td class="note">' + mm(x.fishP90) + '</td><td>' + (x.fish ? Math.round((x.fish5 || 0) / x.fish * 100) + ' %' : '–') + '</td><td>' + mm(x.mapMed) + '</td><td>' + mm(x.naustMed) + '</td><td class="note">' + mm(x.naustP90) + '</td><td class="note">' + nf(x.noRoom || 0, 0) + '</td></tr>'; }).join('');
  const body = '<table><tr><th>Landsdel</th><th>Begynte</th><th>Fikk fisk</th><th>Fullførte</th><th>Til første fisk</th><th>90 %</th><th>Under 5 min</th><th>Kartet</th><th>Naustet</th><th>90 %</th><th>Uten naust</th></tr>' + rows + '</table>';
  return '<div class="grid">' + kpi('Tid til første fisk', mm(a.fishMed), 'median fra brevets «Ta over»; målet er 5 min') + kpi('Første fisk innen 5 min', a.fish ? Math.round((a.fish5 || 0) / a.fish * 100) + ' %' : '–', 'av dem som fikk fisk') +
    kpi('Fra «Start her» til naustet', mm(a.naustMed), '90 %: ' + mm(a.naustP90)) + '</div>' +
    card('Første tur per landsdel', body, 'Ekte tid. «Kartet»: fra «Start her» til kartet er lastet. «Naustet»: fra «Start her» til fars naust er åpent i 3D. «Uten naust»: uten 3D, eller naustet ble ikke funnet innen 25 s.');
}
// ---------- Håndboka's drips (supabase/migrations/20261010120000_hb.sql; the game's ui/07c-handbook.js) ----------
// Each tip of chapters 2–6: how many read it («Skjønner») and how many put the chapter to rest from it («Jeg kan dette»). A tip many
// skip from is one that comes too early or says too little.
const HB_TIPS = [[2, 'Tur 2 og 3', [['is', 'Is før turen'], ['sloy', 'Sløying'], ['bok', 'Dekksdagboka'], ['status', 'Statusboksen'], ['beh', 'Beholdning'], ['rute', 'Egen rute'], ['guide', 'Fiskeguiden'], ['lykke', 'Fiskelykke og haill'], ['ekko', 'Ekkoloddet'], ['tide', 'Flo og fjære'], ['regler', 'Kan jeg fiske her?'], ['sesong', 'Sesongen'], ['post', 'Kystposten'], ['meld', 'Meldinger']]],
  [3, 'Kvelden og natta', [['mannskap', 'Mannskap'], ['vaer', 'Været'], ['redning', 'Redning'], ['energi', 'Hvile'], ['kulde', 'Kulda'], ['diesel', 'Diesel'], ['rorbu', 'Rorbua']]],
  [4, 'Rutinen', [['drift', 'Driftsplanen'], ['topp', 'Salgslaget og topplista'], ['merker', 'Milepæler'], ['tilbake', 'Si fra'], ['patch', 'Patchnotes']]],
  [5, 'Utstyr og båt', [['oppdrag', 'Oppdrag'], ['butikk', 'Utstyrsbutikken'], ['verft', 'Verftet'], ['neste', 'Neste båt']]],
  [6, 'Sosialt og økonomi', [['venner', 'Venner'], ['ais', 'Andre båter'], ['pub', 'Puben'], ['rederi', 'Rederiet'], ['kvote', 'Kvoten'], ['kvhalv', 'Halve torskekvoten'], ['kvover', 'Over kvoten'], ['kvstopp', 'Fisket på taket stoppes'], ['egenkvote', 'Egen kvote']]]];
let HBF = null;
async function hbLoad(){ await null; try { HBF = DEMO ? hbDemo() : await rpc('admin_hb', {weeks:8}); } catch (e){ HBF = {err:e.message}; } if (TAB === 'trakt') render(); }
function hbDemo(){ const t = {}; let k = 0; for (const [, , tips] of HB_TIPS) for (const [id] of tips){ t[id] = {seen:Math.max(2, 30 - k * 1), skip:(k * 7) % 5}; k++; } return {players:34, tips:t}; }
function hbView(){
  if (!HBF){ hbLoad(); return ''; }
  if (HBF.err) return card('Håndboka', '<p class="warn">' + esc(HBF.err) + '</p>', 'Er migreringen supabase/migrations/20261010120000_hb.sql kjørt?');
  const all = Math.max(1, HBF.players || 0), T = HBF.tips || {};
  const rows = HB_TIPS.map(([ch, nm, tips]) => '<tr><th colspan="5" style="text-align:left;padding-top:8px">' + ch + '. ' + esc(nm) + '</th></tr>' + tips.map(([id, t]) => { const x = T[id] || {}, n = x.seen || 0, w = Math.round(n / all * 100);
    return '<tr><td>' + esc(t) + ' <span class="note">' + id + '</span></td><td>' + nf(n, 0) + '</td><td style="width:35%"><div class="bar"><i style="width:' + w + '%"></i></div></td><td class="note">' + w + ' %</td><td class="note">' + (x.skip ? nf(x.skip, 0) + ' hoppet over her' : '') + '</td></tr>'; }).join('')).join('');
  return card('Håndboka, tips for tips', '<p class="note">' + nf(HBF.players || 0, 0) + ' spillere har sett minst ett tips de siste 8 ukene.</p><table><tr><th>Tips</th><th>Lest</th><th></th><th>Av dem</th><th>«Jeg kan dette»</th></tr>' + rows + '</table>',
    'Et tips mange hopper over fra, kommer for tidlig eller sier for lite.');
}
// ---------- Regelverket i klartekst (steg 153, K5 of docs/planer/regler-i-klartekst.md; supabase/migrations/20261125120000_regler.sql) ----------
// What the plan wanted to read before the next change: how often a landing has something confiscated, which reasons the grey buttons
// show, which «Mer» folds are opened, who turns «Vis alt» on, the purchases that took the quota from the boat, and the days from blad
// B to the first right. Sums and distinct players only, of those who share usage statistics.
const RG_WHY = {notes:'Banken vil se tre leveringer', eq:'For lite egenkapital', cap:'Banken låner ikke mer', cash:'Ikke nok penger', bladb:'Mangler blad B', hold:'Fisk i rommet ved innbytte', yard:'Ikke på verftet', order:'Bestilling venter', sale:'Noe til salgs', open:'Én båt i åpen gruppe', 'mb.bladb':'Megleren: mangler blad B', 'mb.open':'Megleren: én båt i åpen gruppe', 'mb.cash':'Megleren: ikke nok penger'};
const RG_MER = {kvote:'Kvote: resten av kvotesiden', papirer:'Kvote: de andre papirene', faner:'Kvote: sesongen, bestanden og markedet', regler:'Regler: større båter, Lofoten, havet, sør', baater:'Båthandel: større båter'};
const RG_ACC = {open:'åpen gruppe', lukket:'lukket gruppe', none:'uten adgang'}, RG_KG = {u100:'under 100 kg', u500:'100–500 kg', o500:'over 500 kg'};
let RGF = null;
async function rgLoad(){ await null; try { RGF = DEMO ? rgDemo() : await rpc('admin_regler', {weeks:8}); } catch (e){ RGF = {err:e.message}; } if (TAB === 'trakt') render(); }
function rgDemo(){ return {sales:412, sellers:58, conf:19, conf_players:11, conf_by:{'open:u100':9, 'open:u500':5, 'none:o500':3, 'lukket:u100':2}, why:{notes:{n:44, p:31}, eq:{n:21, p:14}, bladb:{n:17, p:12}, hold:{n:6, p:5}, open:{n:9, p:8}},
  mer:{kvote:{n:23, p:19}, faner:{n:15, p:12}, baater:{n:11, p:9}, regler:{n:4, p:4}, papirer:{n:3, p:3}}, vis_on:5, vis_off:1, noacc:1, noacc_players:1, bladb:9, right:4, days:3.5}; }
function rgView(){
  if (!RGF){ rgLoad(); return ''; }
  if (RGF.err) return card('Kvoter og regler i klartekst', '<p class="warn">' + esc(RGF.err) + '</p>', 'Er migreringen supabase/migrations/20261125120000_regler.sql kjørt?');
  const R = RGF, pc = (a, b) => b ? Math.round(a / b * 1000) / 10 + ' %' : '–', all = Math.max(1, R.sellers || 0);
  const tbl = (T, names, h1) => { const ks = Object.keys(T || {}).sort((a, b) => (T[b].p || 0) - (T[a].p || 0)); if (!ks.length) return '<p class="note">Ingen ennå.</p>';
    return '<table><tr><th>' + h1 + '</th><th>Spillere</th><th></th><th>Av dem som leverer</th><th>Ganger</th></tr>' + ks.map(k => { const w = Math.round((T[k].p || 0) / all * 100);
      return '<tr><td>' + esc(names[k] || k) + ' <span class="note">' + esc(k) + '</span></td><td>' + nf(T[k].p || 0, 0) + '</td><td style="width:30%"><div class="bar"><i style="width:' + Math.min(100, w) + '%"></i></div></td><td class="note">' + w + ' %</td><td class="note">' + nf(T[k].n || 0, 0) + '</td></tr>'; }).join('') + '</table>'; };
  const by = Object.entries(R.conf_by || {}).sort((a, b) => b[1] - a[1]).map(([k, n]) => { const [a, g] = k.split(':'); return '<tr><td>' + esc(RG_ACC[a] || a) + '</td><td>' + esc(RG_KG[g] || g) + '</td><td>' + nf(n, 0) + '</td></tr>'; }).join('');
  return card('Kvoter og regler i klartekst',
    '<table><tr><th>De siste 8 ukene</th><th></th></tr>' +
    '<tr><td>Leveringer med noe inndratt</td><td>' + nf(R.conf || 0, 0) + ' av ' + nf(R.sales || 0, 0) + ' · ' + pc(R.conf || 0, R.sales || 0) + '</td></tr>' +
    '<tr><td>Spillere som har fått noe inndratt</td><td>' + nf(R.conf_players || 0, 0) + ' av ' + nf(R.sellers || 0, 0) + ' · ' + pc(R.conf_players || 0, R.sellers || 0) + '</td></tr>' +
    '<tr><td>Kjøp som tok kvoten fra båten (etter spørsmålet)</td><td>' + nf(R.noacc || 0, 0) + ' · ' + nf(R.noacc_players || 0, 0) + ' spillere</td></tr>' +
    '<tr><td>Nådde blad B</td><td>' + nf(R.bladb || 0, 0) + ' spillere</td></tr>' +
    '<tr><td>Kjøpte båt med hjemmel på verftet</td><td>' + nf(R.right || 0, 0) + ' spillere</td></tr>' +
    '<tr><td>Fra blad B til første hjemmel (median)</td><td>' + (R.days != null ? nf(R.days, 1) + ' døgn' : '–') + '</td></tr>' +
    '<tr><td>Slo på «Vis alt» / gikk tilbake</td><td>' + nf(R.vis_on || 0, 0) + ' / ' + nf(R.vis_off || 0, 0) + ' spillere</td></tr></table>' +
    (by ? '<h4>Inndragningene</h4><table><tr><th>Gruppe</th><th>Størrelse</th><th>Leveringer</th></tr>' + by + '</table>' : '') +
    '<h4>Grunnene grå kjøpsknapper viste</h4>' + tbl(R.why, RG_WHY, 'Grunn') + '<h4>«Mer» som ble åpnet</h4>' + tbl(R.mer, RG_MER, 'Side'),
    'Andelen leveringer med inndragning skal gå ned, og kjøp som tar kvoten skal være nær null. En «Mer» mange åpner, ligger for dypt; en grunn mange møter, er der flyten stopper. Hendelsene sendes fra versjonen med steg 148b–153.');
}
// ---------- Håndboka as a reference work (OV7, steg 246, 15.12.2026; supabase/migrations/20261215120000_oppslag.sql admin_oppslag;
// docs/planer/handbok-oppslagsverk.md) ----------
// Which pages are read, which searches find nothing, how many found the answer on each page, which links into the handbook are used
// («?» in a menu, «Hvorfor?», «Les mer» in Ordboka, «Mer» on the item cards) and which grey «?» are pressed (a menu with no page yet,
// so the next page is written where players ask; Magnus 14.12.2026). A search is a player's own text: it is shown here only, escaped.
// The pages' titles and Ordboka's words are put in by the build (build.mjs, /*@oppslag*/), as this page fetches nothing but Supabase
const OV_NAVN = /*@oppslag*/null;
const OV_HVORFOR = {autonav:'Autonav sier nei', drift:'Driftsplanen stopper', kvotefull:'Kvota er full', inndratt:'Inndratt', levering:'Levering avvist', bolge:'Bølgegrensa'};
let OVM = null, OVH = false;
async function ovLoad(){ if (OVH) return; OVH = true; await null; try { OVM = DEMO ? ovDemo() : await rpc('admin_oppslag', {weeks:8}); } catch (e){ OVM = {err:e.message}; } OVH = false; if (TAB === 'trakt') render(); }
function ovDemo(){
  const ids = ['kvota-er-full', 'levere-fisken', 'line-staatid', 'hjemmel', 'torskekvoten', 'lott', 'driftsplanen-stopper', 'neste-baat', 'is-og-kvalitet', 'autonav-nei', 'blaakveite', 'spilltid'];
  return {weeks:8, players:57,
    sider:ids.map((id, i) => ({id, n:120 - i * 9, p:44 - i * 3, ja:Math.max(1, 15 - i), nei:1 + (i * 5) % 7, lenke:i < 3 ? 6 - i * 2 : 0, del:i % 5 ? 0 : 2})),
    sok:[{q:'hvordan få mer kvote', n:9, p:7, treff:1}, {q:'hvor er seien', n:6, p:5, treff:0}, {q:'<b>kan jeg selge båten</b>', n:3, p:3, treff:2}, {q:'garn natt', n:2, p:2, treff:0}],
    hjelp:[{s:'kvote', a:'torskekvoten', n:31, p:22}, {s:'hvorfor:kvotefull', a:'kvota-er-full', n:19, p:15}, {s:'ord:sløy', a:'lasterommet-fullt', n:12, p:10}, {s:'mer', a:'halere', n:8, p:7},
      {s:'hvorfor:autonav', a:'autonav-nei', n:6, p:5}, {s:'ord:hjemmel', a:'hjemmel', n:4, p:4}],
    mangler:[{s:'bank', n:14, p:11}, {s:'lag', n:9, p:8}, {s:'avis', n:3, p:3}]};
}
const ovHar = (o, k) => !!o && Object.prototype.hasOwnProperty.call(o, k);
const ovTittel = id => OV_NAVN && ovHar(OV_NAVN.t, id) ? esc(OV_NAVN.t[id]) + ' <span class="note" style="white-space:nowrap">' + esc(id) + '</span>' : esc(id);
// where a link was: the menu's id, «Hvorfor?» at a place, a word in Ordboka (its stem, ordNavn in ui/05k-ordbok.js), or «Mer» on an item card
function ovSted(s){ s = String(s || '');
  if (s === 'mer') return ['«Mer» på varekortene', ''];
  if (s.startsWith('hvorfor:')){ const k = s.slice(8); return ['«Hvorfor?»', esc(ovHar(OV_HVORFOR, k) ? OV_HVORFOR[k] : k) + ' <span class="note">' + esc(k) + '</span>']; }
  if (s.startsWith('ord:')){ const k = s.slice(4), w = OV_NAVN && ovHar(OV_NAVN.ord, k) ? OV_NAVN.ord[k] : null; return ['«Les mer» i Ordboka', '«' + esc(w || k) + '»' + (w && w !== k ? ' <span class="note">' + esc(k) + '</span>' : '')]; }
  return ['«?» i menyen', esc(s)]; }
function ovView(){
  if (!OVM){ ovLoad(); return ''; }
  if (OVM.err) return card('Håndboka som oppslagsverk', '<p class="warn">' + esc(OVM.err) + '</p>', 'Er migreringen supabase/migrations/20261215120000_oppslag.sql kjørt?');
  const O = OVM, all = Math.max(1, O.players || 0), wk = O.weeks || 8, S = O.sider || [], pc = (a, b) => b ? Math.round(a / b * 100) + ' %' : '–';
  const jaT = S.reduce((a, x) => a + (x.ja || 0), 0), svT = S.reduce((a, x) => a + (x.ja || 0) + (x.nei || 0), 0), seT = S.reduce((a, x) => a + (x.n || 0), 0);
  const side = x => { const w = Math.round((x.p || 0) / all * 100), sv = (x.ja || 0) + (x.nei || 0);
    return '<tr><td>' + ovTittel(x.id) + '</td><td>' + nf(x.n || 0, 0) + '</td><td>' + nf(x.p || 0, 0) + '</td><td style="width:20%;min-width:70px"><div class="bar"><i style="width:' + Math.min(100, w) + '%"></i></div></td><td class="note" style="white-space:nowrap">' + w + ' %</td>' +
      '<td>' + (sv ? pc(x.ja || 0, sv) + ' <span class="note" style="white-space:nowrap">' + nf(x.ja || 0, 0) + ' av ' + nf(sv, 0) + ' svar</span>' : '<span class="note">–</span>') + '</td><td class="note">' + (x.lenke ? nf(x.lenke, 0) : '') + '</td><td class="note">' + (x.del ? nf(x.del, 0) : '') + '</td></tr>'; };
  const sHead = '<tr><th>Side</th><th>Åpnet</th><th>Spillere</th><th colspan="2">Av alle som brukte boka</th><th>Fant svaret</th><th>Fra nettsiden</th><th>Delt</th></tr>';
  const lest = S.filter(x => x.n || x.p), topp = lest.slice(0, 15), rest = lest.slice(15);
  const svak = S.filter(x => (x.ja || 0) + (x.nei || 0) >= 3).sort((a, b) => (a.ja || 0) / ((a.ja || 0) + (a.nei || 0)) - (b.ja || 0) / ((b.ja || 0) + (b.nei || 0))).slice(0, 5);
  const sok = (O.sok || []).length ? '<table><tr><th>Søk</th><th>Ganger</th><th>Spillere</th><th>Sider vist</th></tr>' + O.sok.map(x => '<tr><td>' + esc(String(x.q || '').slice(0, 60)) + '</td><td>' + nf(x.n || 0, 0) + '</td><td>' + nf(x.p || 0, 0) + '</td><td class="note">' + (x.treff == null ? '–' : nf(x.treff, 1)) + '</td></tr>').join('') + '</table>' : '<p class="note">Ingen ennå.</p>';
  const lenker = (O.hjelp || []).length ? '<table><tr><th>Lenke</th><th>Hvor</th><th>Side</th><th>Trykk</th><th>Spillere</th></tr>' + O.hjelp.map(x => { const [t, h] = ovSted(x.s);
    return '<tr><td style="white-space:nowrap">' + t + '</td><td>' + (h || '<span class="note">–</span>') + '</td><td>' + (x.a ? ovTittel(x.a) : '–') + '</td><td>' + nf(x.n || 0, 0) + '</td><td>' + nf(x.p || 0, 0) + '</td></tr>'; }).join('') + '</table>' : '<p class="note">Ingen ennå.</p>';
  const graa = (O.mangler || []).length ? '<table><tr><th>Lenke</th><th>Hvor</th><th>Trykk</th><th>Spillere</th></tr>' + O.mangler.map(x => { const [t, h] = ovSted(x.s);
    return '<tr><td style="white-space:nowrap">' + t + '</td><td>' + (h || '–') + '</td><td>' + nf(x.n || 0, 0) + '</td><td>' + nf(x.p || 0, 0) + '</td></tr>'; }).join('') + '</table>' : '<p class="note">Ingen ennå.</p>';
  return '<div class="grid">' + kpi('Brukte Håndboka', nf(O.players || 0, 0), 'spillere, siste ' + wk + ' uker, med statistikk') + kpi('Sider åpnet', nf(seT, 0), nf(S.filter(x => x.n).length, 0) + ' ulike sider') +
      kpi('Fant svaret', svT ? pc(jaT, svT) : '–', nf(jaT, 0) + ' «Ja» av ' + nf(svT, 0) + ' svar') + kpi('Søk uten treff', nf((O.sok || []).reduce((a, x) => a + (x.n || 0), 0), 0), 'de 30 vanligste tekstene') + '</div>' +
    card('Håndboka: de mest leste sidene', (topp.length ? '<table>' + sHead + topp.map(side).join('') + '</table>' : '<p class="note">Ingen ennå.</p>') +
      (rest.length ? '<details class="tvw"><summary style="padding:12px 0;cursor:pointer">De andre sidene (' + rest.length + ')</summary><div class="scroll"><table>' + sHead + rest.map(side).join('') + '</table></div></details>' : '') +
      (svak.length ? '<h4>Svarer dårligst (minst tre svar)</h4><table>' + sHead + svak.map(side).join('') + '</table>' : ''),
      '«Åpnet»: siden vist i Håndboka, fra en lenke («?», «Hvorfor?», «Les mer», «Mer») eller fra nettsiden. «Fant svaret»: «Ja» på «Fant du svaret?» av alle svar på siden (én gang per side og økt). «Fra nettsiden»: trykk på sidens «Åpne i spillet», også fra dem som ikke hadde begynt et spill (da åpnes ikke siden). «Delt»: «Del lenke» på siden. En side mange leser og få finner svaret på, er den neste som skrives om.') +
    card('Håndboka: søk uten treff', sok, 'Det spillerne skrev og ikke fant et godt svar på, de 30 vanligste (store og små bokstaver telles likt). «Sider vist» er hvor mange sider søket likevel viste, i snitt. Teksten er spillerens egen og vises bare her. Et søk som går igjen, trenger en side eller et ord til en side som finnes.') +
    card('Håndboka: lenkene som brukes', lenker, '«?» i telefonens og skuffens overskrift, «Hvorfor?» ved avslagene og trekkene, «Les mer» på et ord i Ordboka og «Mer» på varekortene. «Hvor» for «?» i menyen er menyens navn i koden (appen i telefonen eller siden i skuffen).') +
    card('Håndboka: grå «?» (ingen side ennå)', graa, 'Menyene og lenkene spillerne trykket på før det fantes en side; «Hvor» er menyens navn i koden. Den øverste er neste side å skrive.');
}

// ---------- the app on the home screen (steg PWA1, 15.12.2026; supabase/migrations/20261215160000_admin_install.sql admin_install) ----------
// Per platform: how many play from the icon, of all and of those who came back, and the install card's way: shown, «Senere», the button,
// the drawing tapped, an iPhone guest registering first, installed (Android's event or the first start from the icon), the 5 000 kr.
let INS = null;
async function inLoad(){ await null; try { INS = DEMO ? inDemo() : await rpc('admin_install', {weeks:8}); } catch (e){ INS = {err:e.message}; } if (TAB === 'trakt') render(); }
function inDemo(){ return {weeks:8, sessions:{ios:{players:876, app:168, back:448, back_app:160}, android:{players:440, app:128, back:238, back_app:124}},
  events:{'ios:install_ask':{n:800, p:400}, 'ios:install_later':{n:210, p:180}, 'ios:install_go':{n:40, p:38}, 'ios:install_pic':{n:25, p:22}, 'ios:install_reg':{n:31, p:30}, 'ios:install_app':{n:61, p:60}, 'ios:install_gift':{n:58, p:58},
    'android:install_ask':{n:282, p:194}, 'android:install_later':{n:60, p:55}, 'android:install_go':{n:124, p:118}, 'android:install_done':{n:208, p:121}, 'android:install_app':{n:118, p:117}, 'android:install_gift':{n:110, p:110}}}; }
function inView(){
  if (!INS){ inLoad(); return ''; }
  const T = 'Appen på hjemskjermen';
  if (INS.err) return card(T, '<p class="warn">' + esc(INS.err) + '</p>', 'Er migreringen supabase/migrations/20261215160000_admin_install.sql kjørt?');
  const S = INS.sessions || {}, E = INS.events || {}, pc = (a, b) => b ? Math.round(a / b * 1000) / 10 + ' %' : '–';
  const P = [['ios', 'iPhone og iPad'], ['android', 'Android']], ev = (o, k) => (E[o + ':' + k] || {}).p || 0;
  const row = (lbl, f) => '<tr><td>' + lbl + '</td>' + P.map(([o]) => '<td>' + f(o) + '</td>').join('') + '</tr>';
  const asked = o => ev(o, 'install_ask'), of = (o, k) => nf(ev(o, k), 0) + ' <span class="note">' + pc(ev(o, k), asked(o)) + '</span>';
  return card(T,
    '<table><tr><th>De siste ' + nf(INS.weeks || 8, 0) + ' ukene, spillere</th>' + P.map(([, n]) => '<th>' + n + '</th>').join('') + '</tr>' +
    row('Spiller fra appen', o => { const x = S[o] || {}; return nf(x.app || 0, 0) + ' av ' + nf(x.players || 0, 0) + ' <span class="note">' + pc(x.app || 0, x.players || 0) + '</span>'; }) +
    row('… av dem med 3+ økter', o => { const x = S[o] || {}; return nf(x.back_app || 0, 0) + ' av ' + nf(x.back || 0, 0) + ' <span class="note">' + pc(x.back_app || 0, x.back || 0) + '</span>'; }) +
    row('Fikk kortet', o => nf(asked(o), 0)) + row('Trykket «Senere»', o => of(o, 'install_later')) + row('Trykket knappen', o => of(o, 'install_go')) +
    row('Trykket på tegningen', o => of(o, 'install_pic')) + row('Gjest: registrerte seg først', o => of(o, 'install_reg')) +
    row('Installerte (Android sier fra)', o => of(o, 'install_done')) + row('Første start fra ikonet', o => nf(ev(o, 'install_app'), 0)) + row('Fikk 5 000 kr', o => nf(ev(o, 'install_gift'), 0)) + '</table>',
    'Andelen som spiller fra appen skal opp, mest blant dem som kommer tilbake. Prosenten bak hvert trinn er av dem som fikk kortet. «Første start fra ikonet» er det eneste installeringstallet fra iPhone, som ikke sier fra selv, og regnes ikke av kortet (mange installerer uten det). En iPad med vanlig nettleseroppsett står som Mac i øktene, så de to første radene er iPhone; hendelsene tar med iPad. Hendelsene for «Senere», tegningen, gjestene, første start og gaven sendes fra versjonen med steg PWA1.');
}

// ---------- Autonav 2.0: the players' share of it, and the two beside each other (steg 146, docs/planer/start/146.md; supabase/migrations/
// 20270102150000_autonav_andel.sql admin_autonav, admin_autonav_set) ----------
// The switch: 0, 10, 50 or 100 % of the players have the new one (core/17c-plan.js planShare), and only Jonas moves it. What he reads before each next
// step stands over it: what the hulls touched per 1000 trips by which Autonav steered, and the hops of the two groups with how much of the
// difference can be chance
let ANA = null;
async function anaLoad(){ await null; try { ANA = DEMO ? anaDemo(10) : await rpc('admin_autonav', {days_:14}); } catch (e){ ANA = {err:e.message}; } if (TAB === 'trakt') render(); }
function anaDemo(p){ const g = (players, buyers, hopp, kr, kr2, over3, hopp_del, aground) => ({players, buyers, hopp, kr, kr2, over3, hopp_del, aground});
  return {share:p, at:'2027-01-02T12:00:00Z', from:'2027-01-02T12:00:00Z', log:[{at:'2027-01-02T12:00:00Z', p}],
    motor:{ny:{trips:p ? 21400 : 0, hits:p ? {kai:12, 'båt':3} : {}}, gml:{trips:198000, hits:{kai:3100, grunn:1900, land:700, brygge:240, 'båt':60}}},
    grp:{inn:p ? g(212, 14, 118, 3020, 912000, 2900, 74, 1) : g(0, 0, 0, 0, 0, 0, 0, 0), ut:g(1905, 128, 1010, 29800, 8850000, 26100, 640, 31)}}; }
// kroner per player in the new one's group against the other's: the difference in per cent, and how far it can be off by chance (95 %, the spread between the
// players by their sums of squares). null where a group has nobody or nobody has bought
function anaDiff(a, b){ if (!(a && b && a.players > 1 && b.players > 1 && b.kr > 0)) return null; const m = g => g.kr / g.players, v = g => Math.max(0, g.kr2 / g.players - m(g) * m(g)) / (g.players - 1), q = m(a) / m(b);
  return {d:q - 1, pm:1.96 * Math.sqrt(v(a) / (m(b) * m(b)) + q * q * v(b) / (m(b) * m(b)))}; }
function anaView(){
  const T = 'Autonav 2.0: andelen av spillerne';
  if (!ANA){ anaLoad(); return ''; }
  if (ANA.err) return card(T, '<p class="warn">' + esc(ANA.err) + '</p>', 'Er migreringen supabase/migrations/20270102150000_autonav_andel.sql kjørt?');
  const p = +ANA.share || 0, M = ANA.motor || {}, G = ANA.grp || {}, I = G.inn || {}, U = G.ut || {}, when = v => new Date(v).toLocaleDateString('nb-NO', {day:'numeric', month:'short', year:'numeric'}), per = (a, b, k, d) => b ? nf(a / b * k, d) : '–';
  const KIND = {kai:'kai', land:'land', grunn:'grunt vann', brygge:'brygge', flytebrygge:'flytebrygge', molo:'molo', naustkai:'naustkai', rorbukai:'rorbukai', merke:'sjømerke', vindturbin:'vindturbin', brupilar:'brupilar', brudekke:'brudekke', 'båt':'båt som lå stille'};
  const hits = m => Object.values(m && m.hits || {}).reduce((a, v) => a + +v, 0), kinds = m => Object.entries(m && m.hits || {}).sort((a, b) => b[1] - a[1]).slice(0, 4).map(([k, v]) => esc(KIND[k] || k) + ' ' + nf(v, 0)).join(', ') || '–';
  const row = (l, a, b) => '<tr><td>' + l + '</td><td>' + a + '</td><td>' + b + '</td></tr>', N = M.ny || {trips:0}, O = M.gml || {trips:0}, D = anaDiff(I, U);
  return card(T,
    '<p>Nå: <b>' + p + ' %</b>' + (ANA.at ? ' siden ' + when(ANA.at) : '') + '. Sett til ' + [0, 10, 50, 100].map(v => '<button class="anaSet" data-p="' + v + '"' + (v === p ? ' disabled' : '') + '>' + v + ' %</button>').join(' ') + '</p>' +
    '<table><tr><th>Hva Autonav traff, fra ' + esc(when(ANA.from)) + '</th><th>Den nye</th><th>Dagens</th></tr>' +
    row('Turer', nf(N.trips, 0), nf(O.trips, 0)) + row('Treff per 1000 turer', '<b>' + per(hits(N), N.trips, 1000, 1) + '</b>', '<b>' + per(hits(O), O.trips, 1000, 1) + '</b>') + row('Mest', kinds(N), kinds(O)) + '</table>' +
    '<table><tr><th>Hopp, spillerne i hver gruppe</th><th>Har den nye</th><th>Har dagens</th></tr>' +
    row('Spillere', nf(I.players || 0, 0), nf(U.players || 0, 0)) + row('… som har kjøpt hopp', nf(I.buyers || 0, 0), nf(U.buyers || 0, 0)) + row('Hopp per spiller', per(I.hopp, I.players, 1, 2), per(U.hopp, U.players, 1, 2)) +
    row('Kroner per spiller', per(I.kr, I.players, 1, 1), per(U.kr, U.players, 1, 1)) + row('Hopp per 100 turer over 3 nautiske mil', per(I.hopp_del, I.over3, 100, 2), per(U.hopp_del, U.over3, 100, 2)) + row('Grunnstøtinger', nf(I.aground || 0, 0), nf(U.aground || 0, 0)) + '</table>' +
    '<p>' + (D ? 'Kroner per spiller med den nye: <b>' + (D.d >= 0 ? '+' : '−') + nf(Math.abs(D.d) * 100, 0) + ' %</b>, og ± ' + nf(D.pm * 100, 0) + ' prosentpoeng av det kan være tilfeldig. ' + (Math.abs(D.d) <= D.pm ? 'Forskjellen er ikke større enn det tilfeldigheter gir.' : 'Forskjellen er større enn det tilfeldigheter gir.') : 'Forskjellen i hopp kan først regnes ut når begge gruppene har spillere og noen har kjøpt.') + '</p>',
    'Andelen gjelder fra neste gang spilleren åpner spillet. Settes den ned, får spilleren dagens Autonav igjen innen en halv time, og en tur som er i gang, seiles ferdig. Tallene er fra siste 14 dager, og aldri fra før andelen sist ble endret. Turene, treffene, grunnstøtingene og hopp per 100 turer er bare fra spillere som deler bruksstatistikk; kjøpene er alles. Hopp per 100 turer er regnet av alle turene det går an å hoppe på, også ruter spilleren tegnet selv, men ikke driftsplanens. Gå ikke videre før den nye har klart færre treff per 1000 turer enn dagens.');
}
function anaWire(){ document.querySelectorAll('.anaSet').forEach(b => b.onclick = async () => { const p = +b.dataset.p, was = +(ANA && ANA.share) || 0;
  if (!confirm(p > was ? 'Gi den nye Autonav til ' + p + ' % av spillerne?' : p ? 'Sette andelen ned til ' + p + ' %?' : 'Ta den nye Autonav tilbake fra alle spillerne?')) return;
  document.querySelectorAll('.anaSet').forEach(x => x.disabled = true); try { if (DEMO) ANA = anaDemo(p); else { await rpc('admin_autonav_set', {share_:p}); ANA = null; } } catch (e){ alert(e.message); } render(); }); }
