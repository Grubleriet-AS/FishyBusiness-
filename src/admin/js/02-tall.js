// ---------- the numbers ----------
// an answer for a period no longer chosen is dropped (Codex on #1012: back and forward between two periods before the first answer
// came let a slow 7-day answer overwrite the 90 days the address and the picker showed); the newer load draws. LOAD_LAG lets
// admintest delay the demo's answer per period, as a slow network does
let LOAD_LAG = null;
async function load(){ const want = DAYS;
  try { let r; if (DEMO){ r = demo(); if (LOAD_LAG) await new Promise(ok => setTimeout(ok, LOAD_LAG(want))); } else r = await rpc('admin_dashboard', {days:want});
    if (want !== DAYS) return; DATA = r; render(); }
  catch (e){ if (want !== DAYS) return; if (SES){ const slow = e.message === SLOW;   // a slow database is no reason to sign in again: try again comes first
    $('#app').innerHTML = '<main><div class="card warn">' + esc(e.message) + '</div>' + (slow ? '<button class="p" id="again">Prøv igjen</button> ' : '') + '<button id="reLogin">Logg inn på nytt</button></main>';
    if (slow) $('#again').onclick = () => { DATA = null; render(); };
    $('#reLogin').onclick = () => { sesClear(); TR = null; FN = null; render(); }; } }   // (no onclick in the HTML: the page's CSP allows only its own script)
}
const TABS = [['status', 'Status'], ['oversikt', 'Nøkkeltall'], ['trakt', 'Trakt'], ['tid', 'Spilletid'], ['frafall', 'Frafall'], ['bruk', 'Spillbruk'], ['okonomi', 'Økonomi i spillet'], ['penger', 'Penger'], ['teknikk', 'Teknikk'], ['geo', 'Geografi'], ['tilbake', 'Tilbakemeldinger'], ['agent', 'Agent'], ['discord', 'Discord'], ['lansering', 'Lansering'], ['logoer', 'Logoer'], ['navn', 'Brukernavn'], ['lag', 'Fiskarlag'], ['pubprat', 'Pubpraten'], ['vhf', 'VHF'], ['avis', 'Kystposten'], ['merker', 'Merker'], ['avgjor', 'Til avgjørelse'], ['juks', 'Juks'], ['korr', 'Korrigering'], ['kapplop', 'Kappløp'], ['kommer', 'Kommer'], ['sponsorer', 'Sponsorer'], ['mediekort', 'Mediekort']];
function render(){
  for (const k in CH) delete CH[k];
  if (!DEMO && !SES) return loginView();
  if (!DATA) { $('#app').innerHTML = '<main class="note">Henter …</main>'; return load(); }
  const live = DATA.overview && DATA.overview.active_now != null ? '<span class="live" title="Spillere med en åpen økt nå"><i></i>' + nf(DATA.overview.active_now, 0) + ' spiller nå</span>' : '';
  $('#app').innerHTML = '<div class="shell"><aside class="side"><div class="brand">' + LOGO + '<div><b>Det Store Blå</b><small>Admin</small></div></div>' + navHtml() + '</aside><div class="body">' +
    (DEMO ? '<div class="demo">Demo: tallene er oppdiktet. Med Supabase-nøklene og innlogging vises de ekte.</div>' : '') +
    '<header><span class="ht">' + esc((INTRO[TAB] || [Object.fromEntries(TABS)[TAB] || ''])[0]) + '</span><span class="sp"></span>' + live + '<span class="upd">Oppdatert ' + new Date(DATA.generated).toLocaleTimeString('nb-NO', {hour:'2-digit', minute:'2-digit'}) + '</span>' +
    '<select id="days" aria-label="Periode">' + [1, 7, 30, 90, 365].map(d => '<option value="' + d + '"' + (d === DAYS ? ' selected' : '') + '>' + (d === 1 ? 'Siste døgn' : 'Siste ' + d + ' dager') + '</option>').join('') + '</select>' +
    '<label class="hele" title="I dag er ikke ferdig: uten den sammenlignes hele dager med hele dager"><input type="checkbox" id="hele"' + (HELE ? ' checked' : '') + '> Bare hele dager</label>' +
    '<button id="thm" class="ib" title="Lys eller mørk" aria-label="Bytt mellom lys og mørk"><svg viewBox="0 0 20 20" width="16" height="16" aria-hidden="true"><circle cx="10" cy="10" r="7" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="M10 3a7 7 0 0 1 0 14z" fill="currentColor"/></svg></button>' + (DEMO ? '' : '<button id="out">Logg ut</button>') + '</header><main>' + avBanner() + introHtml(TAB) + (VIEW[TAB] || (() => ''))(DATA) + '</main></div></div>';
  $('#thm').onclick = () => { themeFlip(); };
  helpWire(); chWire();
  $('#days').onchange = e => { DAYS = +e.target.value; DATA = null; TR = null; render(); };
  $('#hele').onchange = e => { HELE = e.target.checked; try { localStorage.setItem('dsbAdminHele', HELE ? '1' : '0'); } catch (x){} render(); };   // (Status has the rows for both: no new request)
  document.querySelectorAll('nav button').forEach(b => b.onclick = () => { TAB = b.dataset.t; render(); scrollTo(0, 0); });
  if ($('#out')) $('#out').onclick = () => { auth('logout', {}, SES.access_token).catch(() => {}); sesClear(); TR = null; FN = null; render(); };
  if (TAB === 'tilbake') fbWire();
  if (TAB === 'agent') agWire();
  if (TAB === 'discord') dcWire();
  if (TAB === 'logoer') lgWire();
  if (TAB === 'lansering') lnWire();
  if (TAB === 'sponsorer') spWire();
  if (TAB === 'mediekort' && $('#mkPrint')) $('#mkPrint').onclick = () => window.print();
  if (TAB === 'navn') nmWire();
  if (TAB === 'lag') l2Wire();
  if (TAB === 'pubprat') cpWire();
  if (TAB === 'vhf') vhWire();
  if (TAB === 'juks') jkWire();
  avWire();   // (the strip over every tab, and the tab Til avgjørelse)
  if (TAB === 'korr') krWire();
  if (TAB === 'penger') sgWire();
  if (TAB === 'avis') nwWire();
  if (TAB === 'merker' && $('#acR')) $('#acR').onclick = () => { AC = null; render(); };
  if (TAB === 'okonomi') havWire();
  if (TAB === 'trakt' && $('#fnR')) $('#fnR').onclick = () => { FN = null; FNF = null; OPN = null; TU = null; HBF = null; OVM = null; RGF = null; INS = null; ANA = null; render(); };
  if (TAB === 'trakt'){ fnWire(); anaWire(); }
  ruteSkriv();   // (the tab and its picks in the address: js/98-ruter.js)
}

// Penger's charts (issue #1010): the revenue a day as bars, the running total, the paying players a day and kroner per paying player
// a day, each with the period before; from admin_trend through trPer, so «Bare hele dager» and the period count as on Status
function pgCharts(){ const T = trPer(); if (!T) return TR && TR.err ? card('Grafene for inntekten mangler', '<p class="warn">' + esc(String(TR.err).slice(0, 160)) + '</p>', TR.missing ? 'Kjør migreringen supabase/migrations/20261117120000_admin_trend.sql.' : 'Prøver igjen ved neste oppdatering (hvert minutt).') : '<p class="note">Henter grafene …</p>';
  const kr = v => cmp(v) + ' kr', rev = T.col('rev'), pay = T.col('payers'), prev = T.pcol('rev'), ppay = T.pcol('payers'), rs = sum(T.rows, 'rev'), rp = sum(T.prev, 'rev'), ps = sum(T.rows, 'payers'), pp = sum(T.prev, 'payers');
  const big = (v, w, f) => { const d = delta(v, w); return f(v) + ' <span class="dl ' + d.c + '">' + arrow(d.c) + ' ' + d.t + '</span>'; };
  const per = 'siste ' + T.n + (HELE ? ' hele' : '') + ' dager' + (DAYS === T.n ? '' : ' (minst en uke)'), o = {gx:T.gx, tfmt:v => nf(v, 0) + ' kr'};
  return '<p class="note">Grafene: ' + per + ', mot de ' + T.n + ' dagene før (grå).</p><div class="charts">' +
    chCard('Inntekt per dag', 'Ekte kroner betalt gjennom butikken hver dag. Mange dager er tomme og noen store, så søylene hopper; den grå linja er samme dag i perioden før.', big(rs, rp, kr),
      lineChart([{name:'Inntekt', cls:'s3', v:rev}], T.X, {...o, ghost:prev, bars:true})) +
    chCard('Inntekt, samlet gjennom perioden', 'Dagene lagt sammen. Ligger den grønne linja over den grå, tjener spillet mer enn i perioden før.', kr(rs),
      lineChart([{name:'Inntekt hittil', cls:'s3', v:trCum(rev)}], T.X, {...o, ghost:trCum(prev)})) +
    chCard('Betalende per dag', 'Ulike spillere som betalte noe den dagen. Flere betalende er et sunnere tegn enn noen få store kjøp.', big(ps, pp, v => nf(v, 0)),
      lineChart([{name:'Betalende', cls:'s1', v:pay}], T.X, {ghost:ppay, gx:T.gx})) +
    chCard('Inntekt per betalende per dag', 'Kroner delt på de betalende den dagen. En høy søyle betyr at én spiller kjøpte mye: det første tegnet på en hval. Dager uten kjøp står tomme.', ps ? big(rs / ps, pp ? rp / pp : 0, kr) + ' <span class="note">snitt</span>' : '',
      lineChart([{name:'Per betalende', cls:'s2', v:trPerDay(rev, pay)}], T.X, {...o, ghost:trPerDay(prev, ppay), bars:true})) + '</div>'; }
// «Hvem er spillere» (issue #1006): from a hit to an account, all time and the rows made in the period; or, without the migration, why not
function spCard(P){ if (!P) return SPL && SPL.missing ? card('Hvem er spillere', '<p class="note">Mangler: kjør migreringen supabase/migrations/20261224140000_spillere.sql.</p>') : '';
  const A = P.all, N = P.new || {}, per = DAYS === 1 ? 'siste døgn' : 'siste ' + DAYS + ' dager', R = [['rows', 'Åpnet siden (med roboter)'], ['saved', 'Lagret et spill'], ['started', 'Startet spillet («Ta over» eller levert)'], ['players', 'Spillere (konto eller startet)'], ['accounts', 'Kontoer']];
  return card('Hvem er spillere', '<table><tr><th></th><th>I alt</th><th>Nye ' + per + '</th></tr>' + R.map(([k, nm]) => '<tr' + (k === 'players' ? ' class="worst"' : '') + '><td>' + nm + '</td><td>' + nf(A[k], 0) + '</td><td>' + nf(N[k], 0) + '</td></tr>').join('') + '</table>',
    'En rad lages ved hver start, også når en robot eller en lenkeforhåndsvisning åpner siden, og én person kan ha flere gjeste-ID-er. En spiller har logget inn eller trykket «Ta over» på brevet (for spill fra før brevet hadde merkene: levert fisk). Telles fra lagringene for alle, med og uten samtykke. ' + nf(A.unsure, 0) + ' gamle lagringer uten merker eller levering kan ikke avgjøres og telles ikke.'); }
const card = (title, body, note) => '<div class="card"><h3>' + title + '</h3>' + body + (note ? '<p class="note">' + note + '</p>' : '') + '</div>';
function bars(obj, fmt){ const e = Object.entries(obj || {}).sort((a, b) => b[1] - a[1]); if (!e.length) return '<p class="note">Ingen data ennå.</p>'; const m = Math.max(...e.map(x => +x[1])) || 1;
  return e.slice(0, 25).map(([k, v]) => '<div class="bar"><span style="min-width:120px">' + esc(k) + '</span><i style="width:' + Math.max(2, 60 * v / m) + '%"></i><em>' + (fmt ? fmt(v) : nf(v, 0)) + '</em></div>').join(''); }
function table(rows, cols){ if (!rows || !rows.length) return '<p class="note">Ingen data ennå.</p>'; return '<table><tr>' + cols.map(c => '<th>' + c[1] + '</th>').join('') + '</tr>' + rows.map(r => '<tr>' + cols.map(c => '<td>' + (c[2] ? c[2](r[c[0]], r) : esc(r[c[0]])) + '</td>').join('') + '</tr>').join('') + '</table>'; }
// the hours a day as a line (17.11.2026: was bars for the hours with dots for the sessions on a second scale); the sessions and players stand in the table under
// issue #1010: from admin_trend with the period before as a grey line when the period is a week or more, the same days as Status
function daily(d){ const T = DAYS >= 7 ? trPer() : null;
  if (T) return lineChart([{name:'Timer spilt', cls:'s1', v:T.col('hours')}], T.X, {...T.G('hours'), tfmt:v => nf(v, 1) + ' t'}) + '<p class="note">Den grå linja er perioden før. Snitt ' + nf(sum(T.rows, 'sessions') / T.n, 0) + ' økter og ' + nf(sum(T.rows, 'active') / T.n, 0) + ' spillere per dag i perioden.</p>';   // (the same days as the line, Codex on #1037)
  if (!d.length) return '<p class="note">' + (HELE && DATA && (DATA.daily || []).length ? 'Ingen hele dager i perioden. Velg en lengre periode, eller slå av «Bare hele dager».' : 'Ingen data ennå.') + '</p>';
  return lineChart([{name:'Timer spilt', cls:'s1', v:d.map(x => +x.hours || 0)}], d.map(x => x.day), {tfmt:v => nf(v, 1) + ' t'}) +
    '<p class="note">Snitt ' + nf(d.reduce((a, x) => a + (+x.sessions || 0), 0) / d.length, 0) + ' økter og ' + nf(d.reduce((a, x) => a + (+x.players || 0), 0) / d.length, 0) + ' spillere per dag i perioden.</p>'; }
function heat(hm){ const g = {}; let m = 0; (hm || []).forEach(x => { g[x.dow + ':' + x.hour] = x.hours; m = Math.max(m, x.hours); }); const days = ['Man', 'Tir', 'Ons', 'Tor', 'Fre', 'Lør', 'Søn'];
  let s = '<svg viewBox="0 0 760 200" width="100%">'; for (let d = 1; d <= 7; d++){ s += '<text x="0" y="' + (d * 24 + 4) + '">' + days[d - 1] + '</text>';
    for (let h = 0; h < 24; h++){ const v = g[d + ':' + h] || 0, a = m ? v / m : 0; s += '<rect x="' + (34 + h * 30) + '" y="' + (d * 24 - 12) + '" width="28" height="22" rx="3" class="m1" fill-opacity="' + (0.06 + 0.94 * a).toFixed(2) + '"><title>' + days[d - 1] + ' kl. ' + h + ': ' + nf(v) + ' t</title></rect>'; } }
  for (let h = 0; h < 24; h += 3) s += '<text x="' + (34 + h * 30 + 8) + '" y="196">' + h + '</text>'; return s + '</svg>'; }
const VIEW = {
  oversikt: D => { const o = D.overview, P = spillere(); return '<div class="grid">' + (P ? kpi('Spillere', nf(P.all.players, 0), nf(P.all.accounts, 0) + ' kontoer · ' + nf(P.all.guest_players, 0) + ' gjester') + kpi('Åpnet siden', nf(P.all.rows, 0), 'med roboter · ' + nf(o.consented, 0) + ' deler statistikk')
      : kpi('Kontoer', nf(kontoer(), 0), nf(o.players, 0) + ' gjeste-ID-er og kontoer · ' + nf(o.consented, 0) + ' deler statistikk')) + kpi('Aktive nå', nf(o.active_now, 0)) + kpi('Daglig / ukentlig / månedlig', nf(o.dau, 0) + ' / ' + nf(o.wau, 0) + ' / ' + nf(o.mau, 0)) +
    kpi('Spilletid registrert', nf(o.play_total_h) + ' t') + kpi('Økter (avsluttet)', nf(o.sessions, 0) + ' (' + nf(o.sessions_ended, 0) + ')') + kpi('Snitt / median økt', nf(o.avg_min) + ' / ' + nf(o.median_min) + ' min') +
    kpi('Kommer tilbake', pct(o.return_ratio), 'spilte to dager eller flere') + kpi('Snitt innloggingsrekke', nf(o.streak_avg) + ' dager') + kpi('Installert som app', pct(o.pwa_share)) + '</div>' + spCard(P) + card('Spilletid per dag', daily(heleDager(D.daily || []))); },
  tid: D => card('Spilletid per dag', daily(heleDager(D.daily || []))) + card('Ukedag og time (Norge)', heat(D.heatmap)) + card('Per måned', bars(D.months, v => nf(v) + ' t')) +
    card('Svingdørindeksen', '<p class="note">Spredningen i øktlengde delt på medianen per spiller kommer når det er nok økter. Mange korte økter og få lange gir høy indeks.</p>'),
  frafall: D => card('Churn-indeks (0–100), de 200 sist aktive', table(D.churn, [['player', 'Spiller'], ['index', 'Indeks', v => '<b style="color:' + (v >= 70 ? 'var(--bad)' : v >= 40 ? 'var(--acc)' : 'var(--good)') + '">' + v + '</b>'], ['days_since', 'Dager siden'], ['min_7d', 'Min siste 7 d'], ['min_prev_7d', 'Min uka før']]),
    'Indeksen: 60 % fra dager siden sist (full ved 14 dager), 40 % fra fallet i spilletid fra uka før til siste uke.') +
    card('Rage quit', '<p>Andel økter som sluttet mindre enn ett minutt etter en grunnstøting eller en dårlig levering: <b>' + pct(D.rage.share) + '</b></p>' + bars(D.rage.after)) +
    card('Død sone: hvor de slutter i sinne', table((D.rage.where || []).slice(0, 30), [['x', 'x (km)'], ['y', 'y (km)'], ['n', 'Antall']])),
  bruk: D => card('Appene og knappene som brukes', bars(D.features)) + card('Redskap', bars(D.gear)) + card('Båtene spillerne har nå', bars(D.boats)) +
    card('Grunnstøtinger', '<p>I perioden: <b>' + nf(D.groundings.count, 0) + '</b></p>' + bars(D.groundings.by_boat) + table((D.groundings.where || []).slice(0, 20), [['x', 'x'], ['y', 'y'], ['v', 'Fart (kn)']])) +
    card('Turene', '<div class="grid">' + kpi('Leveringer', nf(D.trips.count, 0)) + kpi('Snitt kast loss → levering', nf(D.trips.avg_trip_min, 0) + ' min spilltid') + kpi('Snitt per levering', nf(D.trips.avg_kr, 0) + ' kr') + '</div><h3>Mottak</h3>' + bars(D.trips.ports) + '<h3>Fangstfelt</h3>' + bars(D.trips.fields)),
  okonomi: D => '<p class="note" id="okMeldt">Meldt av spillet: kassa, flåten og flåtens verdi regnes i hvert spill og sendes hit, så tallene her er det spillene sier. Lagringer og landinger som ikke kan være ekte, står under Juks.</p>' + '<div class="grid">' + kpi('Gini for kassa', nf(D.economy.gini_cash, 3), '0 er likt, 1 er alt hos én') + kpi('Gini for flåten', nf(D.economy.gini_fleet, 3)) + kpi('Median kasse', nf(D.economy.cash_p50, 0) + ' kr', 'meldt av spillet') + kpi('90-persentil kasse', nf(D.economy.cash_p90, 0) + ' kr', 'meldt av spillet') + '</div>' + turCards() + havCards() + kmCards(),
  penger: D => { const m = D.money; return sgCard() + hvCard() + pgCharts() + whCard() + '<div class="grid">' + kpi('Inntekt i perioden', nf(m.revenue_nok, 0) + ' kr', 'de siste ' + (DAYS === 1 ? '24 timene' : DAYS + ' døgnene') + ' fram til nå; grafene teller hele datoer') + kpi('Betalende', nf(m.payers, 0)) + kpi('ARPU', nf(m.arpu, 2) + ' kr') + kpi('Konvertering', pct(m.conversion)) +
    kpi('Gjenkjøp', pct(m.repurchase)) + kpi('Tid til første kjøp', nf(m.ttfp_days) + ' dager') + kpi('Refusjoner', pct(m.refund_rate)) + kpi('Forlatt kasse', pct(m.abandon_rate)) + '</div>' +
    card('Boostere', bars(m.boosters)) + card('Transaksjonslogg (Stripe)', table(m.log, [['at', 'Tid', v => esc(new Date(v).toLocaleString('nb-NO'))], ['player', 'Spiller'], ['product', 'Produkt'], ['nok', 'Kr'], ['status', 'Status'], ['id', 'Stripe-økt']]), 'Fylles når Stripe-webhooken er koblet på.'); },
  teknikk: D => card('Feil og krasj', table(D.tech.errors, [['msg', 'Melding'], ['n', 'Antall'], ['last', 'Sist', v => esc(new Date(v).toLocaleString('nb-NO'))], ['versions', 'Versjoner', v => esc((v || []).join(', '))]])) +
    card('Bildetakt', table(D.tech.fps, [['platform', 'Plattform'], ['quality', 'Kvalitet'], ['fps', 'Snitt'], ['low', 'Lavest'], ['drops', 'Hakk (< 20)'], ['n', 'Målinger']])) + card('Nettlesere', bars(D.tech.browsers)) + card('Plattformer', bars(D.tech.platforms)) + devCard(),
  geo: D => card('Land (fra nettverket, IP-adressen lagres ikke)', bars(D.geo.countries)) + card('Tidssoner', bars(D.geo.timezones)) + card('Hjemhavn i spillet', bars(D.geo.homes)),
  kommer: () => card('Venter på funksjoner i spillet', '<ul><li>Push-varsler: åpningsrate</li><li>Venner og deling: sosial klyngedynamikk, nettverkskoeffisient, viralitet, invite-to-churn og den sosiale utløseren for kjøp</li><li>Betalte boostere: bruken (tabellen er klar)</li></ul>', 'Se docs/lansering.md E.')
};
// made-up numbers in the same shape as admin_dashboard(), to see the layout before there are players
function demo(){
  const R = (a, b) => a + Math.random() * (b - a), now = Date.now(), d = [];
  for (let i = DAYS - 1; i >= 0; i--){ const day = new Date(now - i * 864e5).toISOString().slice(0, 10), s = Math.round(R(20, 90)); d.push({day, hours:+(s * R(0.3, 0.9)).toFixed(1), sessions:s, players:Math.round(s * 0.6), browsers:{chrome:Math.round(s * 0.6), samsung:Math.round(s * 0.25), safari:Math.round(s * 0.15)}}); }
  const hm = []; for (let w = 1; w <= 7; w++) for (let h = 0; h < 24; h++) hm.push({dow:w, hour:h, sessions:0, hours:+(Math.max(0, Math.sin((h - 6) / 24 * Math.PI * 2 - 1) + (w > 5 ? 0.6 : 0)) * R(2, 6)).toFixed(1)});
  return {generated:new Date().toISOString(), days:DAYS, overview:{players:412, consented:301, active_window:188, dau:57, wau:143, mau:188, active_now:9, play_total_h:2310.4, sessions:1840, sessions_ended:1795, avg_min:31.2, median_min:22.5, return_ratio:0.46, streak_avg:3.8, pwa_share:0.38},
    daily:d, heatmap:hm, months:{'2026-08':310, '2026-09':980, '2026-10':1020},
    churn:Array.from({length:12}, (_, i) => ({player:'user_01H' + (1000 + i), index:Math.round(R(5, 95)), days_since:+R(0, 20).toFixed(1), min_7d:Math.round(R(0, 400)), min_prev_7d:Math.round(R(0, 400))})),
    rage:{share:0.031, after:{aground:41, sale:9}, where:[{x:821, y:381, n:7}, {x:842, y:376, n:4}]},
    features:{'redskap':420, 'kart':390, 'regler':160, 'pa:sell':350, 'pa:depart':330, 'pa:grbuy':120}, gear:{garn:210, line:180, teine:60}, boats:{skiff:200, snekke:90, trebat:60, sjark:40, breisjark:12},
    groundings:{count:63, by_boat:{skiff:30, snekke:18, sjark:15}, where:[{x:'821.4', y:'381.2', v:'9.0'}]}, trips:{count:880, avg_trip_min:410, avg_kr:6900, ports:{husoy:300, senjahopen:240, botnhamn:120}, fields:{'05-08':200, '05-12':140}},
    economy:{gini_cash:0.62, gini_fleet:0.55, cash_p50:84000, cash_p90:1450000},
    money:{revenue_nok:18450, payers:61, arpu:98.1, conversion:0.032, repurchase:0.28, ttfp_days:4.5, refund_rate:0.01, abandon_rate:0.22, boosters:{}, log:[{at:new Date().toISOString(), player:'user_01H1004', product:'skin-rodt-skrog', nok:49, status:'paid', id:'cs_test_a1'}]},
    tech:{errors:[{msg:'TypeError: Cannot read properties of null', n:12, last:new Date().toISOString(), versions:['p15']}], fps:[{platform:'android', quality:'auto', fps:41.2, low:18, drops:3.1, n:220}, {platform:'windows', quality:'high', fps:58.9, low:44, drops:0.2, n:140}], browsers:{chrome:1100, samsung:450, safari:250, firefox:40}, platforms:{android:1200, windows:380, ios:220, mac:40}},
    geo:{countries:{NO:380, SE:14, DE:9}, timezones:{'Europe/Oslo':388, 'Europe/Stockholm':14}, homes:{husoy:160, senjahopen:120, finnsnes:80, mN69:42, mF201:21, mM317:18, mSF98:9, mR40:6}}};
}
