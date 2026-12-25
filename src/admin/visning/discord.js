// ---------- the findings from the Discord server (supabase/migrations/20261222140000_discord_funn.sql, tools/feedback/discord.py) ----------
// Every hour the routine reads what is new in the channels Jonas chose and stores each finding with the same fields as a note on a
// feedback from the game: type, area, severity 1–5, in the agent's own words. No message text, no Discord name and no user id is
// stored; «Åpne på Discord» goes to the first message, where the text stands. Sorted as the inbox of Tilbakemeldinger: the weight
// (severity × how many wrote × 1.5, tools/triage/viktighet.py of_funn) halved per week since the latest message.
// From fase 2b (20261223020000_discord_saker.sql) a finding goes where the feedback from the game goes: a wish or a balance finding into
// a case, a technical one that weighs 3 or more to the hourly routine's fix queue. The row says which, and what became of it.
let DC = null, DCF = 'open';
const DC_VIS = [['open', 'Åpne'], ['teknisk', 'Feil'], ['ønske', 'Ønsker'], ['balanse', 'Balanse'], ['ros', 'Ros'], ['all', 'Alle, også lukkede']];   // (the filter's choices, also what the address allows: js/98-ruter.js)
async function dcLoad(){ await null;
  // (the open cases for «Legg i sak» and the titles: without them the findings still stand)
  const [d, c] = await Promise.allSettled([DEMO ? dcDemo() : rpc('admin_discord', {lim:300}), DEMO ? fcDemo().list(false) : rpc('admin_cases', {closed:false})]);
  DC = d.status === 'fulfilled' ? {...d.value, saker:c.status === 'fulfilled' && Array.isArray(c.value) ? c.value : []} : {err:d.reason.message};
  if (TAB === 'discord') render(); }
const DC_DOK = {sterk:'Godt belagt', middels:'Flere eller konkret', svak:'Én melding uten detaljer'};
const dcReach = n => 1 + Math.log2(Math.max(1, n));   // as reach() in tools/triage/viktighet.py
const DC_TUNG = 1.5, DC_KOE = 3;                      // VETERAN there, and MIN_FIX in tools/triage/klynge.py
const dcVekt = r => r.alvor * dcReach(r.skrivere) * DC_TUNG;
const dcImp = (r, now) => dcVekt(r) * Math.pow(0.5, (now - Date.parse(r.siste)) / 864e5 / 7);
const dcOpen = r => r.status === 'new' || r.status === 'seen' || r.status === 'planned';
// a finding set to «Fikset» that got new messages is opened again by the database (status new, handled_at kept from when it was closed)
const dcAgain = r => r.status === 'new' && r.handled_at && Date.parse(r.siste) > Date.parse(r.handled_at);
const dcLenke = r => '<a href="https://discord.com/channels/' + encodeURIComponent(r.server) + '/' + encodeURIComponent(r.kanal_id) + '/' + encodeURIComponent(r.msg_id) + '" target="_blank" rel="noopener">Åpne på Discord</a>';
const dcAntall = r => nf(r.meldinger, 0) + (r.meldinger === 1 ? ' melding' : ' meldinger') + ' fra ' + nf(r.skrivere, 0) + (r.skrivere === 1 ? ' skriver' : ' skrivere');
// what became of a finding, in the words an admin needs (agent_discord_utfall says when each is set); '' when nothing has happened
function dcUtfall(r){
  const gh = (k, t) => '<a href="' + GH_REPO + '/' + k + '/' + (+r.utfall_nr) + '" target="_blank" rel="noopener">' + t + ' #' + (+r.utfall_nr) + '</a>', nt = r.utfall_notat ? esc(r.utfall_notat) : '';
  if (r.utfall === 'pr') return 'Rettes i ' + gh('pull', 'PR') + ', som ikke er ute hos spillerne ennå.';
  if (r.utfall === 'rettet' && r.status === 'new') return (r.utfall_nr ? gh('pull', 'PR') + ' er ute hos spillerne' : 'Rettet (' + nt + ')') + ', men noen har skrevet om det etterpå: funnet er åpent igjen.';
  if (r.utfall === 'rettet') return r.utfall_nr ? 'Rettet i ' + gh('pull', 'PR') + ', som er ute hos spillerne. Ingen på Discord har fått beskjed: det gjør du.' : 'Rettet: ' + nt + '.';
  if (r.utfall === 'gitt_opp') return 'Rutinen ga opp: ' + gh('issues', 'sak') + ' på GitHub venter på deg.';
  if (r.utfall === 'ikke_feil') return 'Ikke en feil, mente rutinen: ' + nt + '. Derfor står det som et ønske.';
  if (r.klynge && dcOpen(r)) return 'Feillista viser det samme (klynge ' + esc(r.klynge) + '): funnet følger rettingen av den.';
  if (r.type === 'teknisk' && r.status === 'new' && dcVekt(r) >= DC_KOE) return 'Venter i rettekøen, sammen med feilene fra spillet.';
  return '';
}
function dcSak(r){
  const L = DC.saker || [], c = L.find(x => x.id === r.case);
  if (r.case) return '<span class="note">' + (c ? 'I sak #' + (+r.case) + ' · ' + esc(c.title) : 'I sak #' + (+r.case) + ', som er lukket') + '</span> <button data-dcut="' + r.id + '">Ta ut av saken</button>';
  if (!L.length || !dcOpen(r) || (r.type !== 'ønske' && r.type !== 'balanse')) return '';
  return '<select data-dcto aria-label="Sak">' + L.map(x => '<option value="' + x.id + '">Sak #' + x.id + ' ' + esc(x.title.slice(0, 40)) + '</option>').join('') + '</select> <button data-dcinn="' + r.id + '">Legg i sak</button>';
}
VIEW.discord = () => {
  if (!DC){ dcLoad(); return '<p class="note">Henter …</p>'; }
  if (DC.err) return card('Discord', '<p class="warn">' + esc(DC.err) + '</p>', 'Er migreringen supabase/migrations/20261222140000_discord_funn.sql kjørt?');
  const now = Date.now(), all = DC.rows || [], open = all.filter(dcOpen), stop = open.filter(r => r.alvor >= 4);
  const last = (DC.les || []).map(l => l.at).sort().pop();
  const L = all.filter(r => DCF === 'all' || (DCF === 'open' ? dcOpen(r) : r.type === DCF && dcOpen(r))).map(r => ({...r, imp:dcImp(r, now)})).sort((a, b) => (b.alvor >= 4 && dcOpen(b)) - (a.alvor >= 4 && dcOpen(a)) || b.imp - a.imp || b.id - a.id);   // what stops the game stands first from one message
  const opt = DC_VIS;
  // the counts are the database's, of every finding; the rows are every open one and the newest closed ones (an old open one is
  // never cut away by newer closed ones). The demo has no counts and counts its rows
  const T = DC.tall || {aapne:open.length, stopper:stop.length, alle:all.length}, closed = all.length - open.length, cut = T.alle - T.aapne - closed;
  return '<div class="grid">' + kpi('Åpne funn', nf(T.aapne, 0), nf(T.alle, 0) + ' i alt') +
    kpi('Stopper spillet', nf(T.stopper, 0), T.stopper ? 'Alvor 4 eller 5, ikke lukket' : 'Ingen åpne') +
    kpi('Sist lest', last ? new Date(last).toLocaleString('nb-NO') : '–', (DC.les || []).length ? (DC.les || []).map(l => '#' + esc(l.kanal)).join(' ') : 'Ingen kanal lest ennå') + '</div>' +
    '<div class="card"><div class="inbf"><select id="dcF" aria-label="Vis">' + opt.map(([k, v]) => '<option value="' + k + '"' + (k === DCF ? ' selected' : '') + '>' + v + '</option>').join('') + '</select>' +
    '<button id="dcR">Oppdater</button></div><p class="note">Assistenten leser det nye i kanalene hver time og skriver hvert funn med egne ord. Ingen navn og ingen meldingstekst lagres her: «Åpne på Discord» viser meldingen der den står. Skriverne telles per lesing, så samme person kan være talt flere ganger. En feil som veier 3 eller mer, går til retting av seg selv, som feilene fra spillet; ønsker og balanse legges i sakene under Tilbakemeldinger.</p></div>' +
    (L.length ? L.map(r => { const ut = dcUtfall(r), sak = dcSak(r); return '<div class="card fbrow" data-dc="' + r.id + '"><p><span class="fcmark">Discord</span> <span class="fcmark">' + esc(INB_KIND[r.type] || r.type) + '</span> <span class="fcmark">' + esc(r.omraade) +
        '</span> <span class="fcmark' + (r.alvor >= 4 ? ' inbimp' : '') + '">Alvor ' + nf(r.alvor, 0) + '</span> <span class="fcmark inbimp" title="Vekten halvert for hver uke siden siste melding">Viktighet ' + nf(r.imp, 1) + '</span></p>' +
        '<div class="fbbody">' + esc(r.kort) + '</div>' + (ut ? '<p data-dcut-tekst>' + ut + (r.utfall === 'ikke_feil' && r.status !== 'no' ? ' <button data-dcfeil="' + r.id + '">Jo, det er en feil</button>' : '') + '</p>' : '') + (dcAgain(r) && r.utfall !== 'rettet' ? '<p class="warn">Åpnet igjen: nye meldinger etter at funnet ble satt til Fikset ' + new Date(r.handled_at).toLocaleDateString('nb-NO') + '.</p>' : '') +
        '<p class="note">' + dcAntall(r) + (r.enige ? ' · ' + nf(r.enige, 0) + ' reaksjoner' : '') +
        ' · #' + esc(r.kanal) + ' · først ' + new Date(r.ts).toLocaleString('nb-NO') + ' · sist ' + new Date(r.siste).toLocaleString('nb-NO') + ' · ' + esc(DC_DOK[r.dok] || r.dok) + '</p>' +
        (sak ? '<div class="fbset">' + sak + '</div>' : '') + '<div class="fbset">' + dcLenke(r) + ' ' +
        '<select data-dcst aria-label="Status">' + Object.entries(FBS).map(([k, v]) => '<option value="' + k + '"' + (k === r.status ? ' selected' : '') + '>' + v + '</option>').join('') + '</select> ' +
        '<button data-dcsave="' + r.id + '">Lagre status</button></div></div>'; }).join('')
      : '<p class="note">Ingen funn her ennå.</p>') +
    (DCF === 'all' && cut > 0 ? '<p class="note">' + nf(cut, 0) + ' eldre lukkede funn vises ikke her. Alle åpne funn vises alltid.</p>' : '');
};
function dcWire(){
  if ($('#dcR')) $('#dcR').onclick = () => { DC = null; render(); };
  if ($('#dcF')) $('#dcF').onchange = e => { DCF = e.target.value; render(); };
  document.querySelectorAll('[data-dcsave]').forEach(b => b.onclick = async () => { const id = +b.dataset.dcsave, st = b.closest('.fbrow').querySelector('[data-dcst]').value;
    b.disabled = true;
    try { if (DEMO) DC.rows.find(r => r.id === id).status = st; else { await rpc('admin_discord_set', {fid:id, st}); DC = null; } } catch (e){ alert(e.message); }
    render(); });
  const go = async (b, fn, args) => { b.disabled = true; try { await fcCall(fn, args); DC = null; FB = null; } catch (e){ alert(e.message); } render(); };   // (the cases are read again under Tilbakemeldinger too)
  document.querySelectorAll('[data-dcut]').forEach(b => b.onclick = () => go(b, 'admin_discord_ut', {fid:+b.dataset.dcut}));
  document.querySelectorAll('[data-dcinn]').forEach(b => b.onclick = () => go(b, 'admin_discord_inn', {fid:+b.dataset.dcinn, cid:+b.parentElement.querySelector('[data-dcto]').value}));
  document.querySelectorAll('[data-dcfeil]').forEach(b => b.onclick = () => go(b, 'admin_discord_set', {fid:+b.dataset.dcfeil, st:'new'}));   // (the database makes it technical again)
}
let DCD = null;   // the demo's findings, the same ones here and in the demo's cases
function dcDemo(){
  if (DCD) return DCD;
  const h = n => new Date(Date.now() - n * 36e5).toISOString(), row = (id, type, omraade, alvor, kort, meldinger, skrivere, enige, kanal, first, lastH, dok, status, mer) =>
    ({id, type, omraade, alvor, kort, meldinger, skrivere, enige, kanal, server:'100000000000000001', kanal_id:'100000000000000002', msg_id:String(100000000000000100 + id), ts:h(first), siste:h(lastH), dok, status:status || 'new',
      handled_at:id === 2 ? h(30) : null, case:null, utfall:null, utfall_nr:null, utfall_notat:null, utfall_at:null, klynge:null, ...mer});
  return DCD = {rows:[
    row(1, 'teknisk', 'lagring og konto', 4, 'Kastet ut av spillet; etter ny innlogging er vennelista tom og plassen i fiskarlaget borte', 1, 1, 0, 'feil-og-hjelp', 5, 5, 'svak'),
    row(2, 'teknisk', 'fiske', 3, 'Teiner satt før oppdateringen lar seg ikke trekke fra små båter uten haler', 6, 3, 2, 'feil-og-hjelp', 60, 3, 'middels'),
    row(3, 'balanse', 'handel og økonomi', 1, 'Garn og line lønner seg ikke mot juksa', 14, 8, 6, 'generell-chat', 200, 8, 'middels'),
    row(4, 'ønske', 'båt og utstyr', 1, 'En større båt å spare mot enn den største i butikken i dag', 4, 3, 3, 'forslag-og-ønsker', 90, 30, 'middels', 'new', {case:2}),
    row(5, 'ros', 'grafikk og ytelse', 1, 'Motorlyden som følger zoomen, og det nye havet', 5, 4, 4, 'generell-chat', 70, 40, 'middels'),
    row(6, 'teknisk', 'navigasjon', 3, 'Driftsplanen la til kai igjen med en gang', 3, 2, 0, 'feil-og-hjelp', 400, 300, 'middels', 'fixed', {utfall:'rettet', utfall_nr:1187, utfall_at:h(200)})],
    les:[{kanal:'feil-og-hjelp', at:h(0.2)}, {kanal:'forslag-og-ønsker', at:h(0.2)}, {kanal:'generell-chat', at:h(0.2)}, {kanal:'triks-og-tips', at:h(1.2)}]};
}
