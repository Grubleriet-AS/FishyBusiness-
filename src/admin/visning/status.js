// ---------- the status page: the direction of the game (supabase/migrations/20261117120000_admin_trend.sql), with the funnel's cohorts for
// coming back. Without the migration it falls back on the dashboard's own days (active, sessions, hours) and says so ----------
let TR = null, TRD = 0, TRQ = 0;
// one request per period at a time; the old numbers stay on the screen until the new ones come (the refresh every minute),
// and a reply for a period that is no longer chosen is dropped
// «Bare hele dager»: one request per period, always one day more than the two periods need (n + 1 asked for: 2n + 2 rows, the
// last the server's today); the switch only picks the rows (trRows), so flipping it draws again without a new request
async function trLoad(){ await null; const want = DAYS, n = Math.max(7, want) + 1; if (TRQ === want) return; TRQ = want;
  let r; try { r = DEMO ? trDemo(n) : await rpc('admin_trend', {days:n}); } catch (e){ r = {err:e.message, missing:/admin_trend|PGRST202|404/.test(e.message)}; }
  if (TRQ === want) TRQ = 0; if (want !== DAYS || !SES && !DEMO) return; TR = r; TRD = want;
  if ((!FN || FN.err) && (DEMO || SES)) fnLoad(); if (TR_TABS.includes(TAB)) render(); }
const TR_TABS = ['status', 'oversikt', 'mediekort', 'tid', 'penger'];   // the tabs that draw from admin_trend (and so fetch it again with the refresh)
// the accounts, all of them, with or without consent (issue #1006): admin_trend's base (the accounts before the first day) and the
// new ones per day, today included, whatever the period. The one exact count of people; overview.players is every guest id and
// account in the database (one person can have several guest ids), and what comes from sessions counts only those who share
// statistics. null until admin_trend has answered (asked for here when another tab needs it), or without the migration
function kontoer(){ const P = spillere(); if (P) return +P.all.accounts || 0;   // (admin_players first, the same count as «Spillere»; admin_trend without it)
  if ((!TR || TRD !== DAYS) && (DEMO || SES)) trLoad();   // (again after the refresh, which sets TRD = -1, and so after an error)
  if (!TR || TR.err || !TR.base || !Array.isArray(TR.rows)) return null;
  return (+TR.base.reg || 0) + TR.rows.reduce((a, r) => a + (+r.reg || 0), 0); }
// who is a player, not a bot (issue #1006; supabase/migrations/20261224140000_spillere.sql): an account, or «Ta over» pressed on
// the letter (or a landing in a game from before the letter's marks), counted from the saves for everyone, consent or not. A row per
// start is a hit (link previews and crawlers too, several guest ids per person). One request per period, as admin_trend; again with
// the refresh every minute, and after an error. null without the migration (SPL.missing), and the pages fall back on the accounts
let SPL = null, SPLD = 0, SPLQ = 0;
async function splLoad(){ await null; const want = DAYS; if (SPLQ === want) return; SPLQ = want;
  let r; try { r = DEMO ? splDemo() : await rpc('admin_players', {days:want}); } catch (e){ r = {err:e.message, missing:/admin_players|PGRST202|404/.test(e.message)}; }
  if (SPLQ === want) SPLQ = 0; if (want !== DAYS || !SES && !DEMO) return; SPL = r; SPLD = want;
  if (TAB === 'status' || TAB === 'oversikt' || TAB === 'mediekort') render(); }
function spillere(){ if ((!SPL || SPLD !== DAYS) && (DEMO || SES)) splLoad(); return SPL && !SPL.err && SPL.all ? SPL : null; }
function splDemo(){ return {days:DAYS, generated:new Date().toISOString(), all:{rows:412, accounts:150, saved:330, started:205, players:236, guest_players:86, unsure:9},
  new:{rows:120, accounts:40, saved:95, started:60, players:70, guest_players:30, unsure:2}}; }
function trDemo(n){ const rows = [], now = Date.now(); let base = 300;
  for (let i = 2 * n - 1; i >= 0; i--){ const day = new Date(now - i * 864e5).toISOString().slice(0, 10), g = (2 * n - i) / (2 * n), wk = [0.8, 0.9, 1, 1, 1.05, 1.35, 1.3][new Date(now - i * 864e5).getDay()], w = (0.6 + g) * wk;
    const nw = Math.round((6 + Math.random() * 6) * w), rg = Math.round(nw * (0.35 + Math.random() * 0.2)), act = Math.round((30 + 40 * g + Math.random() * 10) * wk);
    rows.push({day, new:nw, reg:rg, active:act, sessions:Math.round(act * 1.7), hours:+(act * (0.45 + Math.random() * 0.2)).toFixed(1), sales:Math.round(act * 1.9), kr:Math.round(act * 1.9 * 6900), rev:0, payers:0}); const r = rows[rows.length - 1]; if (Math.random() < 0.6){ r.payers = 1 + Math.floor(Math.random() * 3); r.rev = r.payers * (1 + Math.floor(Math.random() * 3)) * 49; } base += 0; }
  return {generated:new Date().toISOString(), days:n, from:rows[0].day, to:rows[rows.length - 1].day, base:{players:base, reg:120}, rows}; }
// the rows drawn: without the server's today when only whole days are wanted, else all; the last 2n are the period and the one
// before, and the older rows only add to the running totals (from base)
const trRows = T => HELE && T.to ? T.rows.filter(x => String(x.day).slice(0, 10) !== String(T.to).slice(0, 10)) : T.rows;
const sum = (r, k) => r.reduce((a, x) => a + (+x[k] || 0), 0);
// the period and the one before from admin_trend (issue #1010): the same rows for Status, Penger and the hours a day, so «Bare hele
// dager» and the period give the same numbers on every tab. null until admin_trend has answered (asked for here), or without it
function trPer(){ if ((!TR || TRD !== DAYS) && (DEMO || SES)) trLoad(); if (!TR || TR.err || !Array.isArray(TR.rows)) return null;
  const n = Math.max(7, DAYS), all = trRows(TR), rows = all.slice(-n), prev = all.slice(-2 * n, -n), gx = prev.map(r => r.day);
  const col = k => rows.map(r => r[k] == null ? null : +r[k]), pcol = k => prev.map(r => +r[k] || 0);
  return {n, all, rows, prev, X:rows.map(r => r.day), col, pcol, gx, G:k => ({ghost:pcol(k), gx})}; }
const trCum = a => { let t = 0; return a.map(v => (t += +v || 0)); };
// a ratio a day (kroner per paying player): null on a day without any, so the line breaks there instead of falling to 0
const trPerDay = (a, b) => a.map((v, i) => +b[i] > 0 ? (+v || 0) / +b[i] : null);
const chCard = (title, note, big, body) => '<div class="card"><div class="chh"><h3>' + title + '</h3>' + (big ? '<span class="big">' + big + '</span>' : '') + '</div><p class="chn">' + note + '</p>' + body + '</div>';
function delta(cur, prev){ if (!(prev > 0)) return cur > 0 ? {t:'ny', c:'up', d:1} : {t:'–', c:'flat', d:0}; const d = (cur - prev) / prev;
  return {d, t:(d > 0 ? '+' : d < 0 ? '−' : '±') + nf(Math.abs(d) * 100, 0) + ' %', c:Math.abs(d) < 0.03 ? 'flat' : d > 0 ? 'up' : 'down'}; }
const arrow = c => c === 'up' ? '▲' : c === 'down' ? '▼' : '●';
VIEW.status = D => {
  if (!TR || TRD !== DAYS) trLoad();
  if (!TR) return '<p class="note">Henter …</p>';
  const o = D.overview || {}, n = Math.max(7, DAYS), P = spillere();
  let rows = TR.err ? [] : trRows(TR), prevRows = null, fb = '';
  if (TR.err){ // fallback: the dashboard's daily rows, the period only
    rows = heleDager(D.daily || []).map(x => ({day:x.day, active:x.players, sessions:x.sessions, hours:x.hours, new:null, reg:null, sales:null, rev:null}));
    fb = card('Grafene for nye spillere og registreringer mangler', '<p class="warn">' + esc(String(TR.err).slice(0, 160)) + '</p>', TR.missing ? 'Kjør migreringen supabase/migrations/20261117120000_admin_trend.sql. ' : 'Prøver igjen ved neste oppdatering (hvert minutt). Til da vises bare aktive, økter og spilletid.');
  } else { const T = trPer(); prevRows = T.prev; rows = T.rows; }
  const X = rows.map(r => r.day), col = k => rows.map(r => r[k] == null ? null : +r[k]), pcol = k => prevRows ? prevRows.map(r => +r[k] || 0) : null;
  const M = [['new', 'Nye spillere', 'sum', 's1'], ['reg', 'Registreringer', 'sum', 's2'], ['active', 'Aktive per dag', 'avg', 's1'], ['hours', 'Spilletid', 'sum', 's1'], ['sales', 'Leveringer', 'sum', 's1'], ['rev', 'Inntekt', 'sum', 's3']];
  const val = (r, k, how) => how === 'avg' ? (r.length ? sum(r, k) / r.length : 0) : sum(r, k);
  const st = {}; M.forEach(([k, , how]) => { const cur = rows.some(r => r[k] != null) ? val(rows, k, how) : null; st[k] = {cur, dl:cur != null && prevRows ? delta(cur, val(prevRows, k, how)) : null}; });
  // coming back after a week: the latest cohorts that have had seven days against the four before
  const wk = FN && FN.weeks ? FN.weeks.filter(w => +w.d7n > 0).map(w => ({wk:w.wk, r:+w.d7 / +w.d7n, n:+w.d7n})) : [];
  const avgR = a => { const nn = a.reduce((s, x) => s + x.n, 0); return nn ? a.reduce((s, x) => s + x.r * x.n, 0) / nn : null; };
  const r7 = avgR(wk.slice(0, 2)), r7p = avgR(wk.slice(2, 6)), r7d = r7 != null && r7p != null ? {d:r7 - r7p, t:(r7 - r7p >= 0 ? '+' : '−') + nf(Math.abs(r7 - r7p) * 100, 0) + ' pp', c:Math.abs(r7 - r7p) < 0.02 ? 'flat' : r7 > r7p ? 'up' : 'down'} : null;
  // the verdict: the players coming and staying weigh most
  const W8 = {new:2, active:2, hours:1, sales:1, reg:1}; let sc = 0, wt = 0; Object.entries(W8).forEach(([k, w]) => { const d = st[k] && st[k].dl; if (d){ sc += w * Math.max(-1, Math.min(1, d.d / 0.15)); wt += w; } });
  if (r7d){ sc += 2 * Math.max(-1, Math.min(1, r7d.d / 0.05)); wt += 2; }
  const s = wt ? sc / wt : 0, vd = !wt ? ['flat', 'For lite data til å si noe ennå'] : s > 0.2 ? ['up', 'Spillet går fremover'] : s < -0.2 ? ['down', 'Spillet går tilbake'] : ['flat', 'Spillet står omtrent stille'];
  const nm = {new:'Nye spillere', reg:'Registreringer', active:'Aktive spillere per dag', hours:'Spilletimer', sales:'Leveringer', rev:'Inntekt'};
  const sig = Object.keys(nm).filter(k => st[k].dl).map(k => '<li><span class="dot ' + st[k].dl.c + '">' + arrow(st[k].dl.c) + '</span><span><b>' + nm[k] + '</b> ' + (st[k].dl.c === 'flat' ? 'omtrent som før' : st[k].dl.c === 'up' ? 'opp ' + st[k].dl.t.replace('+', '') : 'ned ' + st[k].dl.t.replace('−', '')) + '</span></li>');
  if (r7d) sig.push('<li><span class="dot ' + r7d.c + '">' + arrow(r7d.c) + '</span><span><b>Kommer tilbake etter en uke</b> ' + pct(r7) + ' av de siste ukekullene (' + r7d.t + ')</span></li>');
  const per = 'siste ' + n + (HELE ? ' hele' : '') + ' dager' + (DAYS === n ? '' : ' (minst en uke)');
  const hero = '<div class="card hero"><div><div class="eyebrow">Retningen, ' + per + '</div><div class="vd v-' + vd[0] + '"><span class="ar">' + arrow(vd[0]) + '</span>' + vd[1] + '</div><p class="note" style="margin:0">Sammenlignet med de ' + n + ' dagene før.' + (HELE ? ' I dag er ikke med, siden dagen ikke er ferdig.' : ' I dag er med, selv om dagen ikke er ferdig.') + (TR.err ? ' Uten migreringen vises bare det som finnes.' : '') + '</p></div>' +
    (sig.length ? '<ul class="sig">' + sig.join('') + '</ul>' : '') +
    '<div class="heronums"><div><b>' + nf(o.active_now, 0) + '</b><span>spiller nå (deler statistikk)</span></div>' + (P ? '<div><b>' + nf(P.all.players, 0) + '</b><span>spillere (konto eller «Ta over»)</span></div>' : '') + '<div><b>' + nf(kontoer(), 0) + '</b><span>kontoer</span></div><div><b>' + nf(P ? P.all.rows : o.players, 0) + '</b><span>' + (P ? 'åpnet siden (med roboter)' : 'gjeste-ID-er og kontoer (ikke personer)') + '</span></div><div><b>' + nf(o.dau, 0) + ' / ' + nf(o.wau, 0) + ' / ' + nf(o.mau, 0) + '</b><span>aktive døgn / uke / måned (deler statistikk)</span></div><div><b>' + (o.mau ? pct(o.dau / o.mau) : '–') + '</b><span>daglig av månedlig (vane)</span></div></div></div>';
  const tile = (k, label, how, cls, fmt, help) => { const t = st[k]; if (t.cur == null) return '';
    return '<div class="card tile" data-help tabindex="0" role="button" aria-expanded="false"><span class="lbl">' + label + '</span><div class="tv"><b>' + (fmt || cmp)(t.cur) + '</b>' + (t.dl ? '<span class="dl ' + t.dl.c + '">' + arrow(t.dl.c) + ' ' + t.dl.t + '</span>' : '') + '</div><span class="vs">' + (how === 'avg' ? 'snitt per dag' : 'i alt') + (t.dl ? ', mot perioden før' : '') + '</span>' + spark(col(k), cls) + '<i class="q" aria-hidden="true">?</i><div class="help">' + esc(help) + '</div></div>'; };
  const kr = v => cmp(v) + ' kr', tm = v => cmp(v) + ' t';
  const tiles = '<div class="tiles">' + tile('new', 'Nye spillere', 'sum', 's1', null, 'Folk som åpnet spillet for første gang i perioden, blant dem som deler statistikk.') + tile('reg', 'Registreringer', 'sum', 's2', null, 'Nye kontoer i perioden, alle, med og uten samtykke (gjester som registrerte seg teller med).') +
    tile('active', 'Aktive spillere', 'avg', 's1', v => nf(v, 0), 'Ulike spillere som spilte en dag, i snitt over dagene i perioden, blant dem som deler statistikk.') + tile('hours', 'Spilletid', 'sum', 's1', tm, 'Aktive timer spilt i perioden.') +
    tile('sales', 'Leveringer', 'sum', 's1', null, 'Turer som endte med salg på et mottak.') + tile('rev', 'Inntekt', 'sum', 's3', kr, 'Ekte kroner betalt gjennom butikken i perioden.') + '</div>';
  const ch = chCard;
  const gx = prevRows ? prevRows.map(r => r.day) : null, G = k => ({ghost:pcol(k), gx});
  let charts = '';
  if (rows.some(r => r.new != null)) charts += ch('Nye spillere og registreringer per dag', 'Blå: første gang i spillet, bare de som deler statistikk. Oransje: alle nye kontoer. De teller ulike grupper, så gapet mellom dem er ikke antall gjester. Stiplet: samme farge i perioden før.', null,
    lineChart([{name:'Nye spillere', cls:'s1', v:col('new'), ghost:pcol('new')}, {name:'Registreringer', cls:'s2', v:col('reg'), ghost:pcol('reg')}], X, {area:false, gx}));
  // the period before's growth laid on this period's start: the total the day before the period, plus what the period before added by day i
  const same = c => c.length >= 2 * n + 1 ? c.slice(-2 * n, -n).map(v => c[c.length - n - 1] + v - c[c.length - 2 * n - 1]) : null;
  if (!TR.err){ let p = +TR.base.players || 0, g = +TR.base.reg || 0; const cp = [], cg = []; trRows(TR).forEach(r => { p += +r.new || 0; g += +r.reg || 0; cp.push(p); cg.push(g); });
    charts += ch('Spillere og kontoer totalt', 'Blå: alle som har prøvd spillet og deler statistikk. Oransje: alle kontoer, med og uten samtykke. De teller ulike grupper, så oransje er ikke en del av blå. Linjene skal bare gå opp; brattere er bedre. Stiplet: veksten i perioden før, fra samme start; ligger hel linje over stiplet, vokser det raskere nå.', nf(cp[cp.length - 1], 0),
      lineChart([{name:'Har prøvd (deler statistikk)', cls:'s1', v:cp.slice(-n), ghost:same(cp)}, {name:'Har konto', cls:'s2', v:cg.slice(-n), ghost:same(cg)}], X, {area:false, gx})); }
  charts += ch('Aktive spillere per dag', 'Hvor mange ulike spillere som var innom hver dag. Den grå linja er perioden før: ligger blått over grått, vokser spillet.', st.active.cur != null ? nf(st.active.cur, 0) + ' <span class="note">snitt</span>' : '',
    lineChart([{name:'Aktive', cls:'s1', v:col('active')}], X, G('active')));
  charts += ch('Spilletid per dag', 'Timer spilt, summert over alle spillerne. Stiger den raskere enn aktive spillere, spiller hver spiller lenger.', st.hours.cur != null ? tm(st.hours.cur) : '',
    lineChart([{name:'Timer', cls:'s1', v:col('hours')}], X, {...G('hours'), tfmt:v => nf(v, 1) + ' t'}));
  if (wk.length > 1){ const w = FN.weeks.slice().reverse(), r = (a, b) => w.map(x => +x[b] > 0 ? Math.round(1000 * x[a] / x[b]) / 10 : null);
    charts += ch('Kommer tilbake, per ukekull', 'For hver uke nye spillere startet: hvor mange som spilte igjen dagen etter (dag 1) og etter en uke (dag 7). Stigende linjer betyr at spillet holder bedre på folk.', null,
      lineChart([{name:'Dag 1', cls:'s1', v:r('d1', 'd1n')}, {name:'Dag 7', cls:'s2', v:r('d7', 'd7n')}], w.map(x => x.wk), {area:false, fmt:v => nf(v, 0) + ' %', tfmt:v => nf(v, 1) + ' %', min:10, xh:'Uke', xl:d => 'u. ' + isoWeek(d), xll:d => 'Uka fra ' + dm(d), xn:8})); }
  if (rows.some(r => r.sales != null)) charts += ch('Leveringer per dag', 'Turer som endte med fisk solgt på et mottak. Det er kjernen i spillet: flere leveringer betyr at folk faktisk fisker.', null, lineChart([{name:'Leveringer', cls:'s1', v:col('sales')}], X, G('sales')));
  if (rows.some(r => r.rev != null)){ const cum = trCum;
    charts += ch('Inntekt, samlet gjennom perioden', 'Ekte kroner betalt gjennom butikken, lagt sammen dag for dag. Enkeltdager hopper mye; ligger den grønne linja over den grå, tjener spillet mer enn i perioden før.', st.rev.cur != null ? kr(st.rev.cur) : '',
      lineChart([{name:'Inntekt hittil', cls:'s3', v:cum(col('rev'))}], X, {ghost:prevRows ? cum(pcol('rev')) : null, gx, tfmt:v => nf(v, 0) + ' kr'})); }
  return fb + hero + tiles + '<div class="charts">' + charts + '</div>';
};
function isoWeek(d){ const t = new Date(d + 'T12:00:00Z'), day = (t.getUTCDay() + 6) % 7; t.setUTCDate(t.getUTCDate() - day + 3); const f = new Date(Date.UTC(t.getUTCFullYear(), 0, 4)); return 1 + Math.round(((t - f) / 864e5 - 3 + ((f.getUTCDay() + 6) % 7)) / 7); }
