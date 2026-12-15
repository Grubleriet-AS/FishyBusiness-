// ---------- «Til avgjørelse» (15.12.2026, Jonas: «Menneske avgjør, men for at dette skal fanges opp må vi få et slags varslingspanel i
// dashboardet på detstorebla.no/admin som viser slike avgjørelser som må tas, med begrunnelse og vurdering») ----------
// What waits for a person, on one page: the marks nobody has looked at, the shadow's hits (the rules being tried, which mark nobody)
// and the proposals to close. Each with what happened (jkWhy, the same text as the tab Juks), the judgement (vurdering.js) and the
// buttons, the recommended one first. A strip over every tab says how many wait. A closing is always a person's: the buttons call
// the same functions as the tab Juks (admin_cheat_clear, admin_cheat_keep, admin_ban_new, admin_ban_set) and admin_shadow_seen.
let AV = null, AVL = false, AVT = 0;   // (AVT: when AV was read; the strip reads again after a minute, so a mark handled in Juks leaves it)
function avDemo(){ const t = h => new Date(Date.now() - h * 36e5).toISOString(), day = n => new Date(Date.now() - n * 864e5).toISOString().slice(0, 10);
  return {todo:{start:2000, marks:[
      {id:266, who:'7c1e0a9b42', name:'', boat:'Gullfisken', guest:true, kind:'bok', over:555550000, n:2, at:t(240), last:t(240), kept:null, data:{v:1, n:3, cash:534931602, drift0:null, drift1:555552000, restore:'none', breaks:[{i:7, jump:5550000}, {i:17, jump:50000000}, {i:39, jump:500000000}]}, others:['cash'], shadow:[], audit:null, created:t(300), first_land:t(299), days:[]},
      {id:489, who:'3fa8c21d07', name:'Nordkapp', boat:'Vesthav', guest:false, kind:'cash', over:10076383, n:5, at:t(96), last:t(96), kept:null, data:{v:2, cash0:565717, cash1:565717, bank0:1607011, bank1:6083517, debt0:0, debt1:0, w0:2172728, w1:6649234, 'in':0, out:0, rise:4476506, hours:0.01, land:0, ledger:0, cap:1626, bucket:36910, unexplained:4437970, day:10376383, base:'prev', types0:'sjark', types1:'sjark'}, others:[], shadow:[], audit:{drift:2000, bdrift:null, books:true}, created:t(900), first_land:t(890), days:[]},
      {id:269, who:'9b20e4f1c3', name:'', boat:'Plasta', guest:true, kind:'cash', over:23062, n:1, at:t(240), last:t(240), kept:null, data:{v:2, cash0:15000, cash1:41582, bank0:0, bank1:131825, debt0:0, debt1:527573, w0:15000, w1:-354166, 'in':850000, out:45000, rise:435834, hours:0.07, land:0, ledger:0, cap:7772, bucket:105000, unexplained:323062, day:323062, base:'new', types0:'trebat', types1:'plastsjark'}, others:[], shadow:[], audit:{drift:2000, bdrift:0, books:true}, created:t(260), first_land:t(250), days:[]},
      {id:481, who:'5d7a0b9e21', name:'Fjordfisk', boat:'Måsen', guest:false, kind:'land', over:997, n:6, at:t(150), last:t(150), kept:null, data:{why:'fleet', kg:447, hold:1000, had:0}, others:[], shadow:[], audit:{drift:2000, bdrift:0, books:true}, created:t(150.01), first_land:t(150), days:[{d:day(5), l:3100, c:3050}]},
      {id:270, who:'e03c6b8a14', name:'', boat:'Havørn', guest:false, kind:'land', over:3878, n:20, at:t(220), last:t(220), kept:null, data:{why:'catch', landed4d:10995, caught4d:2581, hold:500}, others:[], shadow:[], audit:{drift:2000, bdrift:0, books:true}, created:t(240), first_land:t(239),
        days:[{d:day(4), l:3646, c:3602}, {d:day(3), l:14275, c:14363}, {d:day(2), l:3796, c:3852}]}],
    shadow:[{who:'c84d2e61f0', kind:'land3t', name:'', over:657, n:1, at:t(25), last:t(25), seen:null, data:{landed4d:5055, caught4d:466, fleet:1, hold:6500}, marked:false, banned:false}]},
    ban:{cfg:{from_at:'infinity', max_strikes:2}, bans:[]}}; }
async function avLoad(){ if (AVL) return; AVL = true; await 0;   // (after the render that asked: it is still building the page)
  try { if (DEMO) AV = avDemo(); else { const todo = await rpc('admin_juks_todo', {}); let ban = null; try { ban = await rpc('admin_ban_list', {}); } catch (e){} AV = {todo, ban}; } }
  catch (e){ AV = {err:/admin_juks_todo|PGRST202|404/.test(e.message) ? 'missing' : e.message}; }
  AVL = false; AVT = Date.now();
  // (on another tab only the strip is drawn again: a whole render would take what is being typed in that tab)
  if (TAB === 'avgjor') render(); else avPaint(); }
function avPaint(){ const old = $('#avGo'), h = avBanner(), main = document.querySelector('main');
  if (old) old.outerHTML = h; else if (h && main) main.insertAdjacentHTML('afterbegin', h);
  const go = $('#avGo'); if (go) go.onclick = () => { TAB = 'avgjor'; render(); scrollTo(0, 0); }; }
// the items that wait: marks nobody has looked at (not a closed account's, not «Utdatert spill»), the shadow's hits not seen (not a
// closed account's), and the proposals to close
function avItems(){
  if (!AV || AV.err) return [];
  const T = AV.todo || {}, out = [];
  for (const m of T.marks || []) if (!m.kept && !(m.others || []).includes('ban')) out.push({t:'mark', m, j:avJudge(m, T.start)});
  for (const s of T.shadow || []) if (!s.seen && !s.banned) out.push({t:'shadow', m:s, j:avJudgeShadow(s)});
  for (const b of ((AV.ban || {}).bans || [])) if (b.status === 'forslag') out.push({t:'ban', m:b, j:avJudgeBan(b)});
  const rank = {bevis:0, sannsynlig:1, uklart:2, falsk:3};
  return out.sort((a, b) => rank[a.j.lvl] - rank[b.j.lvl] || String(b.m.last || b.m.at || '').localeCompare(String(a.m.last || a.m.at || '')));
}
const AV_LVL = {bevis:['Bevis', 'av-bevis'], sannsynlig:['Sannsynlig juks', 'av-sann'], uklart:['Uklart', 'av-uklart'], falsk:['Trolig ekte', 'av-falsk']};
const AV_KIND = {bok:'Regnskapet', cash:'Kronene', land:'Landingene', lop:'Kappløpet', bank0:'Bankkontoene (prøves)', land3t:'Fangsten (prøves)'};
// the strip over every tab
function avBanner(){
  if (TAB === 'avgjor') return '';
  if (!AVL && (DEMO || SES) && (!AV || (!DEMO && Date.now() - AVT > 6e4))) avLoad();
  const n = avItems().length; if (!n) return '';
  const hard = avItems().filter(x => x.j.lvl === 'bevis').length;
  return '<button class="avbar" id="avGo">' + nf(n, 0) + (n === 1 ? ' avgjørelse venter' : ' avgjørelser venter') + (hard ? ', ' + nf(hard, 0) + ' med bevis' : '') + ' · Til avgjørelse →</button>';
}
VIEW.avgjor = () => {
  if (!AV){ avLoad(); return '<p class="note">Henter …</p>'; }
  if (AV.err) return card('Til avgjørelse', '<p class="warn">' + (AV.err === 'missing' ? 'Funksjonen admin_juks_todo finnes ikke ennå.' : esc(AV.err)) + '</p>', AV.err === 'missing' ? 'Kjør migreringen supabase/migrations/20261215180000_juks_raffinert.sql.' : '');
  const it = avItems(), when = v => v ? esc(new Date(v).toLocaleString('nb-NO')) : '';
  const btn = (act, x) => { const id = x.t === 'mark' ? +x.m.id : esc(x.m.who), rec = act === x.j.act ? ' class="p"' : '';
    if (act === 'steng') return x.t === 'ban' ? '<button' + rec + ' data-avbset="' + (+x.m.id) + '">Steng kontoen</button>' : '<button' + rec + ' data-avban="' + esc(x.m.who) + '">Steng kontoen</button>';
    if (act === 'fjern') return '<button' + rec + ' data-avclr="' + id + '">Fjern merket</button>';
    if (act === 'la') return '<button' + rec + ' data-avkeep="' + id + '">La stå</button>';
    if (act === 'avvis') return '<button data-avbno="' + (+x.m.id) + '">Avvis</button>';
    return '<button' + rec + ' data-avseen="' + esc(x.m.who) + '" data-avk="' + esc(x.m.kind) + '">Sett</button>'; };
  const acts = x => { const all = x.t === 'mark' ? ['fjern', 'la', 'steng'] : x.t === 'shadow' ? ['sett', 'steng'] : ['steng', 'avvis'];
    return [x.j.act].concat(all.filter(a => a !== x.j.act)).filter(a => all.includes(a) || a === x.j.act).map(a => btn(a, x)).join(' '); };
  const row = x => { const m = x.m, L = AV_LVL[x.j.lvl] || AV_LVL.uklart;
    const why = x.t === 'mark' ? jkWhy(m) : x.t === 'ban' ? 'Forslag om å stenge kontoen etter ' + nf(+m.strikes || 0, 0) + ' advarsler.' : '';
    return '<div class="card avit"><div class="avh"><span class="pill ' + L[1] + '">' + L[0] + '</span> <b>' + esc(x.t === 'ban' ? 'Stengning' : AV_KIND[m.kind] || m.kind) + '</b> · ' + esc(m.who) +
        (m.name || m.boat ? ' <span class="note">' + esc(m.name || '') + (m.name && m.boat ? ' · ' : '') + (m.boat ? '«' + esc(m.boat) + '»' : '') + (m.guest ? ' (gjest)' : '') + '</span>' : '') +
        '<span class="sp"></span><span class="note">' + when(m.last || m.at) + (+m.n > 1 ? ' · ' + nf(+m.n, 0) + ' ganger' : '') + '</span></div>' +
      (why ? '<p><span class="note">Hva skjedde:</span> ' + why + '</p>' : '') +
      '<p><span class="note">Vurdering:</span> ' + esc(x.j.txt) + '</p><div class="avb">' + acts(x) + '</div></div>'; };
  const B = (AV.ban || {}).cfg || {}, fromSet = B.from_at && B.from_at !== 'infinity';
  return '<div class="grid">' + kpi('Venter på deg', nf(it.length, 0), nf(it.filter(x => x.j.lvl === 'bevis').length, 0) + ' med bevis') +
      kpi('Advarslene', fromSet ? 'Teller' : 'Teller ikke ennå', fromSet ? 'fra ' + when(B.from_at) : 'vilkårene gjelder fra 15.01.2027') + '</div>' +
    '<div class="card"><button id="avR">Oppdater</button><p class="note">Det som venter på et menneske: merkene ingen har sett på, treffene til reglene som prøves (de gir ingen merke) og forslagene om å stenge. ' +
      'Vurderingen er serverens tall lest etter faste regler, ikke en avgjørelse: den anbefalte knappen er fylt. «La stå» holder kontoen ute av listene og tar saken bort herfra; «Fjern merket» tar den inn igjen. ' +
      'Stenging gjøres alltid av et menneske (vilkårene § 10, GDPR art. 22).</p></div>' +
    (it.length ? it.map(row).join('') : '<div class="card"><p>Ingenting venter.</p></div>');
};
function avWire(){
  const go = $('#avGo'); if (go) go.onclick = () => { TAB = 'avgjor'; render(); scrollTo(0, 0); };
  if (TAB !== 'avgjor') return;
  const done = () => { AV = DEMO ? AV : null; JK = null; render(); };
  const on = (sel, fn) => document.querySelectorAll(sel).forEach(b => b.onclick = async () => { b.disabled = true; try { await fn(b); done(); } catch (e){ b.disabled = false; alert(e.message); } });
  const demoDrop = (pred) => { const T = AV.todo; T.marks = T.marks.filter(m => !pred(m)); T.shadow = T.shadow.filter(s => !pred(s)); };
  if ($('#avR')) $('#avR').onclick = () => { AV = null; render(); };
  on('[data-avclr]', b => DEMO ? demoDrop(m => m.id === +b.dataset.avclr) : rpc('admin_cheat_clear', {fid:+b.dataset.avclr}));
  on('[data-avkeep]', b => DEMO ? demoDrop(m => m.id === +b.dataset.avkeep) : rpc('admin_cheat_keep', {fid:+b.dataset.avkeep}));
  on('[data-avseen]', b => DEMO ? demoDrop(s => s.who === b.dataset.avseen && s.kind === b.dataset.avk) : rpc('admin_shadow_seen', {who:b.dataset.avseen, k:b.dataset.avk}));
  document.querySelectorAll('[data-avban]').forEach(b => b.onclick = async () => { const why = prompt('Steng kontoen ' + b.dataset.avban + ' nå? Skriv begrunnelsen. Spilleren ser den i spillet og kan klage:'); if (!why) return; b.disabled = true;
    try { if (DEMO) demoDrop(m => m.who === b.dataset.avban); else { const r = await rpc('admin_ban_new', {who:b.dataset.avban, why}); if (!r || !r.ok) alert(r && r.why === 'already' ? 'Kontoen er stengt allerede.' : 'Fant ikke kontoen.'); } done(); } catch (e){ b.disabled = false; alert(e.message); } });
  document.querySelectorAll('[data-avbset],[data-avbno]').forEach(b => b.onclick = async () => { const ok = !!b.dataset.avbset, id = +(b.dataset.avbset || b.dataset.avbno);
    const why = prompt(ok ? 'Steng kontoen? Skriv begrunnelsen. Spilleren ser den i spillet og kan klage:' : 'Avvise forslaget? Skriv gjerne hvorfor:'); if (why === null || (ok && !String(why).trim())) return; b.disabled = true;
    try { if (!DEMO) await rpc('admin_ban_set', {bid:id, ok, why:why || null}); else AV.ban.bans = AV.ban.bans.filter(x => x.id !== id); done(); } catch (e){ b.disabled = false; alert(e.message); } });
}
