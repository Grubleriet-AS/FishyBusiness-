// ---------- Korrigering (26.11.2026, supabase/migrations/20261126120000_fixes.sql; the game's ui/10w-fix.js): a correction to one
// player's game, done by the game itself the next time it asks (within ten minutes while it is open, else at the next start). Nothing
// on the server reads or writes the save. The one kind now: a vessel purchase undone (core/03-simulation.js undoBuyApply)
let KR = null, KRW = '';
async function krLoad(w){ KRW = w; KR = {busy:true}; render(); try { KR = DEMO ? {found:true, id:'user_demo', pub:'a1b2c3d4e5', save:{summary:{type:'kyst21', cash:-4268, boat:'H H', day:311}}, types:[{type:'plastsjark', first:'2026-11-20', last:'2026-11-24T11:18:26Z'}], buys:['2026-11-24T11:19:01Z'], fixes:[]} : await rpc('admin_fix_find', {who:w}); }
  catch (e){ KR = {err:e.message}; } render(); }
const KR_WHY = {lic:'venter: båten spilleren følger, har ikke den hjemmelen', port:'venter: båten er ikke i havn', hold:'venter: mer fisk om bord enn det gamle rommet tar', type:'venter: spilleren følger en annen båt', done:'gjort i spillet før, lagret nå', bad:'kan ikke gjøres (ukjent type)'};
VIEW.korr = () => {
  const f = '<div class="card"><label>Konto (WorkOS-ID «user_…» eller den offentlige ID-en fra Juks og Brukernavn) <input id="krWho" value="' + esc(KRW) + '" style="min-width:22em"></label> <button id="krFind" class="p">Finn</button></div>';
  if (!KR) return f; if (KR.busy) return f + '<p class="note">Henter …</p>'; if (KR.err) return f + card('Feil', '<p class="warn">' + esc(KR.err) + '</p>', 'Er migreringen supabase/migrations/20261126120000_fixes.sql kjørt?');
  if (!KR.found) return f + '<p class="note">Ingen konto med den ID-en.</p>';
  const sm = (KR.save || {}).summary || {}, when = v => v ? esc(new Date(v).toLocaleString('nb-NO')) : '', nkr = v => nf(+v || 0, 0) + ' kr';
  const open = (KR.fixes || []).find(x => !x.done && !x.revoked), types = KR.types || [];
  return f + '<div class="grid">' + kpi('Båten nå', esc(sm.type || '–'), sm.boat ? '«' + esc(sm.boat) + '»' : '') + kpi('Kassa', sm.cash != null ? nkr(sm.cash) : '–', 'dag ' + esc(sm.day || '–')) + kpi('Båtkjøp siste 30 dager', nf((KR.buys || []).length, 0), (KR.buys || []).slice(0, 3).map(when).join(', ')) + '</div>' +
    card('Typer seilt siste 14 dager', types.length ? '<table><tr><th>Type</th><th>Første</th><th>Siste</th></tr>' + types.map(t => '<tr><td>' + esc(t.type) + '</td><td>' + when(t.first) + '</td><td>' + when(t.last) + '</td></tr>').join('') + '</table>' : '<p class="note">Ingen turer med Autonav.</p>', 'Fra turene med Autonav. Typen før kjøpet er den som slutter rett før båtkjøpet.') +
    (open ? card('Åpen korrigering', '<p>' + esc(open.kind) + ' ' + esc(JSON.stringify(open.data)) + ', lagt inn ' + when(open.at) + (open.result ? '<br><span class="note">Spillet sa: ' + esc(KR_WHY[open.result.why] || JSON.stringify(open.result)) + ' (' + when(open.result.at) + ')</span>' : '<br><span class="note">Spillet har ikke spurt ennå.</span>') + '</p><button data-krrev="' + (+open.id) + '">Trekk tilbake</button>')
    : card('Angre et båtkjøp', '<p><label>Båten nå (type) <input id="krTo" value="' + esc(sm.type || '') + '"></label> <label>Tilbake til (type) <input id="krFrom" list="krTypes" value="' + esc((types.find(t => t.type !== sm.type) || {}).type || '') + '"></label>' +
        '<datalist id="krTypes">' + types.map(t => '<option value="' + esc(t.type) + '">').join('') + '</datalist></p>' +
        '<p><label>Tilbakebetaling (kr, tomt = prisen på båten nå minus 70 % av prisen på den gamle, som innbyttet ga) <input id="krKr" inputmode="numeric" placeholder="automatisk"></label></p>' +
        '<p><label>Hjemmel kjøpt med båten (f.eks. h20, tomt = ingen) <input id="krLic" placeholder="ingen"></label> <label>Kjøpt (tidspunkt, for hjemmelens pris da) <input id="krAt" value="' + esc((KR.buys || [])[0] || '') + '"></label></p>' +
        '<p><label><input type="checkbox" id="krInn"> Toppfinansieringen fra Innovasjon Norge kan brukes igjen (kjøpet brukte den)</label></p>' +
        '<p><label><input type="checkbox" id="krSea"> Ta krabbeteinene opp av sjøen og betal dem (båten har ikke plass til teiner)</label></p>' +
        '<p><label>Ombygginger tilbake på båten (f.eks. dry:1, cabin:1) <input id="krUpg" placeholder="ingen"></label> <label>Utstyr betalt tilbake (kr) <input id="krGear" inputmode="numeric" placeholder="0"></label></p>' +
        '<p><label>Melding til spilleren (tomt = spillets egen) <input id="krNote" style="min-width:30em"></label></p>' +
        '<div class="card" style="border:2px solid #c9861a"><p><b>Riktig konto?</b> WorkOS-ID-en er <code>' + esc(KR.id) + '</code>. Slå den opp i WorkOS (Users), og skriv e-posten som står der. Den må være den samme som spilleren skrev fra, og en spiller kan ha flere kontoer.</p>' +
        '<p><label>E-posten i WorkOS for ' + esc(KR.id) + ' <input id="krMail" type="email" autocomplete="off" style="min-width:22em"></label> <label>Spilleren skrev fra <input id="krFromMail" type="email" autocomplete="off" style="min-width:22em"></label></p>' +
        '<p><label><input type="checkbox" id="krSeen"> Jeg har sett i WorkOS at ID-en over hører til denne e-posten</label></p></div>' +
        '<button id="krAdd" class="p" disabled>Legg inn</button> <span id="krGate" class="note">Fyll inn begge e-postene og kryss av først.</span>',
      'For et innbytte på verftet (ikke et kjøp til flåten, og ikke havflåten). Spillet gjør det selv neste gang det spør (innen ti minutter når det er åpent, ellers ved neste start), i havn og på båten det gjelder. Båten blir den gamle typen som levert fra verftet: verftsarbeid og kniv- og håvtrinn fulgte det gamle skroget og er ikke i lagringen lenger; verftsjobber bestilt til det nye skroget betales tilbake. En hjemmel innbyttet tok med, er solgt og blir solgt, og pengene for den står i kassa. Ble båten kjøpt med hjemmel (Båthandelens tilbud i lukket gruppe), fyll inn hjemmelen: den går tilbake til registeret, og spillet betaler prisen den hadde da den ble kjøpt (tidspunktet). Bare hjemmelen: la båttypene stå tomme. Tilbakebetalingen innfrir lånene først og resten går til kontoen, så rederiet er verdt det samme som før kjøpet, minus rentene som er betalt siden. Kassa hopper, så Juks kan sette et merke: fjern det der.')) +
    (open ? '' : card('Sett rederiet tilbake etter juks', '<p><label>Båten rederiet skal ha (type) <input id="krRType" list="krTypes" placeholder="sjark"></label> <label>Kassa (kr) <input id="krRCash" inputmode="numeric" placeholder="118200"></label> <label>Lån i Kystbanken (kr, tomt = ingen) <input id="krRLoan" inputmode="numeric" placeholder="0"></label></p>' +
        '<p><label>Melding til spilleren (tomt = spillets egen) <input id="krRNote" style="min-width:30em"></label></p>' +
        '<p><label>Skriv kontoens offentlige ID fra fanen Juks for å bekrefte <input id="krRWho" autocomplete="off" style="min-width:12em"></label></p><button id="krRAdd" class="p">Sett tilbake</button>',
        'For en konto med merket «Regnskapet» eller «Kronene» som ikke har noen bevart lagring fra før juksen. Les av båten, kassa og lånet rett før første brudd i regnskapet. Alle båtene går ut av rederiet (hjemlene tilbake til registeret, redskapet og mannskapet med dem), én båt av typen ligger som levert i hjemhavna, sparekontoen og skattekontoen tømmes, og spilleren får beskjed. Fjern merkene på kontoen i fanen Juks etterpå.')) +
    krSaves(open) +
    ((KR.fixes || []).length ? card('Korrigeringer på kontoen', '<table><tr><th>Lagt inn</th><th>Hva</th><th>Status</th></tr>' + KR.fixes.map(x => '<tr><td>' + when(x.at) + '</td><td>' + esc(x.kind) + ' ' + esc(JSON.stringify(x.data)) + '</td><td>' + (x.revoked ? 'trukket ' + when(x.revoked) : x.done ? 'ferdig ' + when(x.done) + (x.result && x.result.ok ? ': ' + nkr(x.result.kr) + ' tilbake, ' + nkr(x.result.off) + ' til lånene, kassa ' + nkr(x.result.cash) : x.result ? ': ' + esc(KR_WHY[x.result.why] || '') : '') : 'åpen') + '</td></tr>').join('') + '</table>') : '');
};
// steg 197 (supabase/migrations/20261206120000_lagring_side.sql): the account's kept saves (the history, the version the player did not
// choose, a device's game the account replaced) and one put back for the player. The game loads it at once (a row 'tilbake', why
// 'admin'), and the save it replaces is kept first as 'conflict', so a restore can be undone the same way. The same account check as above
const KR_KIND = {auto:'historikk', conflict:'ikke valgt / erstattet', local:'enhetens spill'};
function krSaves(open){
  const S2 = KR.saves, when = v => v ? esc(new Date(v).toLocaleString('nb-NO')) : '–', sum = m => { m = m || {}; return 'dag ' + esc(m.day != null ? m.day : '–') + ', ' + (m.cash != null ? nf(+m.cash, 0) + ' kr' : '–') + ', ' + esc(m.type || '–') + (m.boat ? ' «' + esc(m.boat) + '»' : ''); };
  const help = 'Det spilleren ser under Innstillinger › Tidligere lagringer, og mer: de ti siste vanlige lagringene, og i 30 dager utgaven spilleren ikke valgte og spillet en enhet hadde da kontoens spill ble lastet. «Sett tilbake» gjør lagringen til kontoens; spillet laster den med en gang (innen ti minutter når det er åpent, ellers ved neste start) og sier at support har gjort det. «Fra enheten, ikke sjekket»: spillet kom fra enheten slik den sendte det, serveren har ikke sjekket kronene i det, og de sjekkes heller ikke når det settes tilbake.';
  if (!S2) return card('Lagringer', '<button id="krSList">Vis lagringene</button>', help);
  if (S2.busy) return card('Lagringer', '<p class="note">Henter …</p>', help);
  if (S2.err) return card('Lagringer', '<p class="warn">' + esc(S2.err) + '</p>', 'Er migreringen supabase/migrations/20261206120000_lagring_side.sql kjørt?');
  const cur = S2.cur || {}, list = S2.list || [];
  return card('Lagringer', '<p>Kontoens lagring nå: ' + sum(cur.summary) + ', lagret ' + when(cur.saved_at) + (cur.device_name ? ' fra ' + esc(cur.device_name) : '') + '.</p>' +
    (list.length ? '<table><tr><th>Kom inn</th><th>Hva</th><th>Enhet</th><th>Spillet</th><th>Lagret i spillet</th><th></th></tr>' + list.map(x => '<tr><td>' + when(x.at) + '</td><td>' + esc(KR_KIND[x.kind] || x.kind) + (x.src === 'side' ? ' <span class="warn">fra enheten, ikke sjekket</span>' : '') + '</td><td>' + esc(x.device_name || '–') + '</td><td>' + sum(x.summary) + '</td><td>' + when(x.saved_at) + '</td><td>' +
      (open ? '' : '<button class="krsave" data-krsave="' + esc(x.src + ':' + x.id) + '" disabled>Sett tilbake</button>') + '</td></tr>').join('') + '</table>' : '<p class="note">Ingen bevarte lagringer.</p>') +
    (open ? '<p class="note">Kontoen har en åpen korrigering. Den må være ferdig eller trukket før en lagring kan settes tilbake.</p>' : list.length ?
      '<div class="card" style="border:2px solid #c9861a"><p><b>Riktig konto?</b> WorkOS-ID-en er <code>' + esc(KR.id) + '</code>. Slå den opp i WorkOS (Users), og skriv e-posten som står der. Den må være den samme som spilleren skrev fra.</p>' +
      '<p><label>E-posten i WorkOS for ' + esc(KR.id) + ' <input id="krSMail" type="email" autocomplete="off" style="min-width:22em"></label> <label>Spilleren skrev fra <input id="krSFromMail" type="email" autocomplete="off" style="min-width:22em"></label></p>' +
      '<p><label><input type="checkbox" id="krSSeen"> Jeg har sett i WorkOS at ID-en over hører til denne e-posten</label></p><p><label>Notat (bare her) <input id="krSNote" style="min-width:30em"></label></p><span id="krSGate" class="note">Fyll inn begge e-postene og kryss av først.</span></div>' : ''), help);
}
async function krSavesLoad(){ KR.saves = {busy:true}; render();
  try { KR.saves = DEMO ? {cur:{saved_at:'2026-12-06T10:12:00Z', summary:{day:12, cash:4100, type:'sjark', boat:'Ny start'}, device_name:'iPhone'}, list:[
      {src:'side', id:4, kind:'local', at:'2026-12-06T10:11:00Z', saved_at:'2026-12-06T10:05:00Z', device_name:'iPhone', summary:{day:3, cash:900, type:'sjark'}},
      {src:'hist', id:31, kind:'conflict', at:'2026-12-05T21:00:00Z', saved_at:'2026-12-05T20:58:00Z', device_name:'PC', summary:{day:311, cash:412300, type:'kyst21', boat:'H H'}},
      {src:'hist', id:30, kind:'auto', at:'2026-12-05T20:30:00Z', saved_at:'2026-12-05T20:29:00Z', device_name:null, summary:{day:310, cash:409800, type:'kyst21', boat:'H H'}}]}
    : await rpc('admin_save_list', {who:KR.id}) || {cur:null, list:[]}; }
  catch (e){ KR.saves = {err:e.message}; } render(); }
function krWire(){
  if ($('#krSList')) $('#krSList').onclick = krSavesLoad;
  { const sgate = () => { const a = ($('#krSMail') && $('#krSMail').value || '').trim().toLowerCase(), b = ($('#krSFromMail') && $('#krSFromMail').value || '').trim().toLowerCase(),
        ok = /^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(a) && a === b && !!$('#krSSeen') && $('#krSSeen').checked, g = $('#krSGate');
      document.querySelectorAll('.krsave').forEach(x => x.disabled = !ok);
      if (g) g.textContent = ok ? '' : !a || !b ? 'Fyll inn begge e-postene og kryss av først.' : a !== b ? 'E-postene er ikke like: dette er ikke kontoen spilleren skrev fra.' : 'Kryss av at du har sett det i WorkOS.'; return ok; };
    ['#krSMail', '#krSFromMail'].forEach(q => { if ($(q)) $(q).oninput = sgate; }); if ($('#krSSeen')) $('#krSSeen').onchange = sgate;
    document.querySelectorAll('.krsave').forEach(b => b.onclick = async () => { if (!sgate()) return; const [src, id] = b.dataset.krsave.split(':');
      if (!confirm('Konto ' + KR.id + ' (' + $('#krSMail').value.trim() + ').\nSette kontoens lagring tilbake til denne? Lagringen kontoen har nå, tas vare på som «ikke valgt / erstattet» i 30 dager.')) return;
      b.disabled = true; try { if (!DEMO) await rpc('admin_save_restore', {who:KR.id, src, sid:+id, note:$('#krSNote').value}); KR.saves = null; krLoad(KR.id); } catch (e){ b.disabled = false; alert(e.message); } }); }
  const go = () => { const w = ($('#krWho').value || '').trim(); if (w) krLoad(w); };
  if ($('#krFind')) $('#krFind').onclick = go; if ($('#krWho')) $('#krWho').onkeydown = e => { if (e.key === 'Enter') go(); };
  // the account check (28.11.2026, Jonas: «Du må ikke gjøre sånne feil, det er sykt viktig»: a correction was put on the wrong account,
  // found from the purchase instead of the e-mail): the button opens only with the e-mail WorkOS shows for this id, the same as the
  // one the player wrote from, and the box ticked. The e-mails are compared here and sent nowhere (the database keeps none)
  const gate = () => { const a = ($('#krMail') && $('#krMail').value || '').trim().toLowerCase(), b = ($('#krFromMail') && $('#krFromMail').value || '').trim().toLowerCase(),
      ok = /^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(a) && a === b && $('#krSeen') && $('#krSeen').checked, g = $('#krGate');
    if ($('#krAdd')) $('#krAdd').disabled = !ok;
    if (g) g.textContent = ok ? '' : !a || !b ? 'Fyll inn begge e-postene og kryss av først.' : a !== b ? 'E-postene er ikke like: dette er ikke kontoen spilleren skrev fra.' : 'Kryss av at du har sett det i WorkOS.'; return ok; };
  ['#krMail', '#krFromMail'].forEach(q => { if ($(q)) $(q).oninput = gate; }); if ($('#krSeen')) $('#krSeen').onchange = gate;
  const add = $('#krAdd'); if (add) add.onclick = async () => { if (!gate()) return; const to = $('#krTo').value.trim(), from = $('#krFrom').value.trim(), k = $('#krKr').value.replace(/\s/g, ''), note = $('#krNote').value,
      lic = ($('#krLic').value || '').trim(), at = ($('#krAt').value || '').trim(), boat = !!(to || from), inn = !!($('#krInn') && $('#krInn').checked), sea = !!($('#krSea') && $('#krSea').checked),
      upgTx = ($('#krUpg') && $('#krUpg').value || '').trim(), gear = ($('#krGear') && $('#krGear').value || '').replace(/\s/g, ''), upg = {};
    for (const part of upgTx ? upgTx.split(',') : []){ const m = /^\s*([a-z]+)\s*:\s*(\d)\s*$/.exec(part); if (!m){ alert('Ombyggingene skrives som dry:1, cabin:1.'); return; } upg[m[1]] = +m[2]; }
    if (gear && !(+gear > 0)){ alert('Utstyret må være et tall.'); return; }
    if (!boat && !lic && !inn && !upgTx && !gear && !sea){ alert('Fyll inn noe som skal rettes.'); return; }
    if (boat && (!to || !from || to === from)){ alert('Fyll inn to ulike båttyper, eller la begge stå tomme for bare hjemmelen.'); return; }
    if (k && !(+k >= 0)){ alert('Tilbakebetalingen må være et tall.'); return; } if (lic && at && !isFinite(Date.parse(at))){ alert('Tidspunktet forstås ikke.'); return; }
    const data = {}; if (boat){ data.from = from; data.to = to; if (k) data.kr = +k; } if (lic){ data.lic = lic; if (at) data.licAt = new Date(Date.parse(at)).toISOString(); } if (inn) data.inn = true; if (sea) data.sea = true; if (upgTx) data.upg = upg; if (gear) data.gearKr = +gear;
    if (!confirm('Konto ' + KR.id + ' (' + $('#krMail').value.trim() + ').\nAngre kjøpet:' + (boat ? ' ' + to + ' blir ' + from : '') + (lic ? (boat ? ',' : '') + ' hjemmelen ' + lic + ' tilbake til registeret' : '') + (sea ? ((boat || lic) ? ',' : '') + ' krabbeteinene opp av sjøen' : '') + (k ? ', og ' + nf(+k, 0) + ' kr for båten' : ', med tilbakebetalingen regnet av spillet') + '?')) return;
    add.disabled = true; try { if (!DEMO) await rpc('admin_fix_add', {who:KR.id, kind:'undo', data, note}); krLoad(KR.id); } catch (e){ add.disabled = false; alert(e.message); } };
  // (30.11.2026: the company set back after a save was written in, core resetApply; the public id typed once more, so it is the account in the tab Juks)
  const radd = $('#krRAdd'); if (radd) radd.onclick = async () => { const type = $('#krRType').value.trim(), cash = $('#krRCash').value.replace(/\s/g, ''), loan = $('#krRLoan').value.replace(/\s/g, ''), who = $('#krRWho').value.trim();
    if (!/^[a-z0-9]{2,16}$/.test(type) || !/^-?\d{1,10}$/.test(cash) || (loan && !/^\d{1,10}$/.test(loan))){ alert('Fyll inn båttypen og kassa (hele kroner), og lånet om det er noe.'); return; }
    if (!who || who !== KR.pub){ alert('ID-en stemmer ikke med kontoen som er funnet' + (KR.pub ? ' (' + KR.pub + ')' : '') + '.'); return; }
    if (!confirm('Konto ' + KR.pub + '.\nAlle båtene ut av rederiet, én ' + type + ' i hjemhavna, kassa ' + nf(+cash, 0) + ' kr' + (loan ? ', lån ' + nf(+loan, 0) + ' kr' : ', ingen lån') + '.\nDette kan ikke angres herfra.')) return;
    radd.disabled = true; try { if (!DEMO) await rpc('admin_fix_add', {who:KR.id, kind:'nullstill', data:Object.assign({type, cash:+cash}, loan ? {loan:+loan} : {}), note:$('#krRNote').value}); krLoad(KR.id); } catch (e){ radd.disabled = false; alert(e.message); } };
  document.querySelectorAll('[data-krrev]').forEach(b => b.onclick = async () => { b.disabled = true; try { if (!DEMO) await rpc('admin_fix_revoke', {fid:+b.dataset.krrev}); krLoad(KR.id); } catch (e){ b.disabled = false; alert(e.message); } });
}
