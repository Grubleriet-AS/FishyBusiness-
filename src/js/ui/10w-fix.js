// ---- an admin's correction, delivered to this game (26.11.2026; supabase/migrations/20261126120000_fixes.sql, the tab «Korrigering» in
// /admin). The server never touches the save: the game asks for its open corrections (fix_pending) a little after start, every ten
// minutes while it is shown and when it is shown again, does each in its own state and tells the server what it did (fix_done). Only the
// page that has the game asks (TAB.held / TAB.lost: a page that has passed it on sends nothing). One that must wait (not in port, too much
// fish aboard, another vessel followed) is told as a wait and asked again, and the player is told once (S.fixTold, kept in the save).
// A row done is kept in the save (S.fixDone, core undoBuyApply), and the server is told done only once the save with it has reached the
// account (CLOUD.lastSave is the save's own time): a save that fails leaves the row open, and the next round saves and tells again.
// Kinds: 'undo_buy' (core/03-simulation.js undoBuyApply), and 'tilbake' (steg 176: the account's save was set back by the server).
const ADMFIX = {busy:false};
// the kinds and the fields this version knows (27.11.2026: a page of the version before closed a row with fields it did not know as
// «bad»). A row of another kind, or with a field not here, is left open for a newer version: never done, never closed from here
const ADMFIX_KINDS = ['undo_buy', 'undo'], ADMFIX_KEYS = ['from', 'to', 'kr', 'lic', 'licKr', 'licAt', 'inn', 'upg', 'gearKr', 'sea'];
const ADMFIX_WAIT = {
  port:['Kystmegleren har en melding til deg om båtkjøpet: gå til kai, så ordnes det.', 'The broker has word about your vessel purchase: go alongside, and it will be put right.'],
  hold:['Kystmegleren har en melding til deg om båtkjøpet: lever fangsten først, så ordnes det.', 'The broker has word about your vessel purchase: land the catch first, and it will be put right.'],
  type:['Kystmegleren har en melding til deg om båtkjøpet: ta roret på båten det gjelder, i havn, så ordnes det.', 'The broker has word about your vessel purchase: take the helm of the vessel it is about, in port, and it will be put right.']
};
// the save with the correction on the account: true once it is there. A save made at or after t0 has reached it (CLOUD.lastSave is the
// time of the save that did); not S.lastReal after the wait, which the game's own saves move on meanwhile (Julian 26.11.2026: the
// correction was done and saved, and the server was never told). A save that did not go (another one under way, the network) asks
// again in half a minute rather than in ten
async function admfixSaved(){
  const t0 = Date.now();
  try { await cloudSaveSoon(false, true); } catch (e){ console.error(e); }
  if (CLOUD.lastSave >= t0) return true;
  setTimeout(fixClaim, 30000); return false;
}
// the account's save was set back by the server: this game goes on from it. True when it is loaded (cloudTake reloads the page and never
// comes back); false, with nothing told and nothing changed, when there is no save to load or the load failed
async function fixBack(f){
  let cs = null; try { cs = await cloudRpc('save_get', {}); } catch (e){ return false; }
  if (!cs || !cs.data) return false;
  const off0 = SAVE_OFF;
  try {
    // (steg 197: a save support put back for the player, admin_save_restore, is said as that, in a box of its own)
    if (f.data && f.data.why === 'admin') sessionStorage.setItem('dsb_info', cloudL('Support har satt spillet ditt tilbake til en tidligere lagring, slik du ba om. Spillet du hadde, er tatt vare på under Innstillinger › Tidligere lagringer i 30 dager.',
      'Support has set your game back to an earlier save, as you asked. The game you had is kept under Settings › Earlier saves for 30 days.'));
    else {
      const said = cloudL('Lagringen på kontoen var endret utenfor spillet. Spillet er satt tilbake til den siste lagringen der regnskapet stemte.', 'The save on the account had been changed outside the game. The game is set back to the last save whose books were whole.'), sn = strikeNote(f.data);
      // (a warning is a box the player closes, after the start: cloudStart; without one, the short note as before)
      if (sn) sessionStorage.setItem('dsb_warn', said + sn); else sessionStorage.setItem('dsb_note', said);
    }
    SAVE_OFF = true; cloudRpc('fix_done', {fid:f.id, res:{ok:true, at:new Date().toISOString()}, done:true}).catch(e => console.error(e));
    await cloudTake(Object.assign({}, cs, {device:null}), false); return true;
  } catch (e){ console.error(e); SAVE_OFF = off0; try { sessionStorage.removeItem('dsb_note'); sessionStorage.removeItem('dsb_warn'); sessionStorage.removeItem('dsb_info'); } catch (e2){} return false; }
}
// steg 180 (20261201170000_utestenging.sql): the server counts each new breach as one warning and gives its number with the row
// ('strike' of 'max'); the one past the last warning is put to a person, who may close the account. Nothing when the row has no number
function strikeNote(d){
  const n = d && Number(d.strike), m = d && Number(d.max);
  if (!(n > 0) || !(m >= 0)) return '';
  if (n <= m) return ' ' + cloudL('Dette er advarsel ' + n + ' av ' + m + '. Skjer det igjen etter ' + m + ' advarsler, kan kontoen bli stengt.', 'This is warning ' + n + ' of ' + m + '. If it happens again after ' + m + ' warnings, the account may be closed.');
  return ' ' + cloudL('Det har skjedd ' + n + ' ganger, etter ' + m + ' advarsler, og saken er sendt til vurdering. Et menneske ser på den før kontoen eventuelt stenges. Du kan svare under Tilbakemelding.', 'It has happened ' + n + ' times, after ' + m + ' warnings, and the case has been sent for review. A person looks at it before the account is closed, if it is. You can reply under Feedback.');
}
// the warning laid by fixBack, shown once the game is up and no other box is open (asked again every two seconds, at most a minute)
function strikeShow(text, tries, head){
  const m = typeof $ === 'function' && $('modal');
  if (!m || !m.hidden || (typeof booting === 'function' && booting())){ if ((tries || 0) < 30) setTimeout(() => strikeShow(text, (tries || 0) + 1, head), 2000); else toast(text, 15000); return; }
  modal('<div class="ob"><h2>' + (head || cloudL('Advarsel', 'Warning')) + '</h2><p>' + String(text).replace(/[&<>"]/g, c => ({'&':'&amp;', '<':'&lt;', '>':'&gt;', '"':'&quot;'})[c]) + '</p><div class="btns"><button class="btn primary" data-close>' + cloudL('Jeg forstår', 'I understand') + '</button></div></div>');
}
// a closed account (bans 'aktiv'): the server refuses its saves and what it writes to the shared world (ban_block). The game says so
// once per page, with the way to appeal, and stops sending saves (CLOUD.banned, cloudSaveSoon); it can still be played on the device.
// Asked with the corrections (start and every ten minutes) and when a save is refused (cloudSaveSoon, 400); a database without the
// migration answers 404, and nothing follows
const BAN = {at:0, shown:false};
async function banCheck(now, startup = false){
  if (typeof CLOUD === 'undefined' || !CLOUD.on || !CLOUD.user) return;   // (a guest's save is read too, and can be closed)
  if (!now && Date.now() - BAN.at < 9 * 60000) return;
  BAN.at = Date.now();
  let r; try { r = await cloudRpc('ban_state', {}); } catch (e){ if (startup) throw e; return; }
  if (!r || r.ok !== true || typeof r.banned !== 'boolean') return;
  CLOUD.banned = r.banned;
  BAN.notice = r.banned ? r : null;
  if (!CLOUD.banned) return;
  cloudStatus('banned');
  // (Codex 19.12.2026: the strip promised the account for up to 5 s after the closure, until the next failed save drew it again)
  if (typeof syncBanner === 'function') syncBanner();
  if (!startup) banShow();   // on a refused claim cloudStart shows it after bootGame
}
function banShow(){
  const r = BAN.notice;
  if (!r || BAN.shown || typeof modal !== 'function') return;
  const m = $('modal');
  if (!m || !m.hidden || (typeof booting === 'function' && booting())){
    if (!BAN.timer) BAN.timer = setTimeout(() => { BAN.timer = null; banShow(); }, 500);
    return;
  }
  BAN.shown = true;
  const at = r.at ? new Date(r.at).toLocaleDateString(cloudL('nb-NO', 'en-GB')) : '', mx = Number(r.max) > 0 ? Number(r.max) : 0;
  const after = mx ? cloudL(' etter ' + (mx === 1 ? 'én advarsel' : mx + ' advarsler'), ' after ' + (mx === 1 ? 'one warning' : mx + ' warnings')) : '';
  modal('<div class="ob"><h2>' + cloudL('Kontoen er stengt', 'The account is closed') + '</h2><p>' +
    (r.why === 'epost' ? cloudL('Kontoen er laget med samme e-postadresse som en konto som er stengt, og den er derfor stengt' + (at ? ' fra ' + at : '') + '.', 'The account was made with the e-mail address of an account that is closed, so it is closed' + (at ? ' from ' + at : '') + '.')
      : r.why === 'admin' ? cloudL('Kontoen er stengt' + (at ? ' fra ' + at : '') + ' etter brudd på vilkårene (§ 10).', 'The account is closed' + (at ? ' from ' + at : '') + ' after a breach of the terms (§ 10).')
      : cloudL('Lagringen på denne kontoen er endret utenfor spillet' + after + ', og kontoen er stengt' + (at ? ' fra ' + at : '') + '.', 'The save on this account was changed outside the game' + after + ', and the account is closed' + (at ? ' from ' + at : '') + '.')) +
    (r.note ? ' ' + cloudL('Begrunnelse: ', 'Reason: ') + String(r.note).replace(/[&<>"]/g, c => ({'&':'&amp;', '<':'&lt;', '>':'&gt;', '"':'&quot;'})[c]) : '') + ' ' +
    cloudL('Spillet lagres ikke lenger i skyen, og rederiet er ute av topplistene og markedene. Du kan fortsatt spille på denne enheten.',
      'The game is no longer saved to the cloud, and the company is out of the leaderboards and the markets. You can still play on this device.') + '</p><p>' +
    cloudL('Mener du at dette er feil, skriv til oss under Tilbakemelding. Et menneske ser på saken.', 'If you think this is wrong, write to us under Feedback. A person looks at the case.') + '</p>' +
    '<div class="btns"><button class="btn" data-close>' + cloudL('Lukk', 'Close') + '</button><button class="btn primary" id="banFb" data-close>' + cloudL('Skriv tilbakemelding', 'Write feedback') + '</button></div></div>');
  const b = $('banFb'); if (b) b.addEventListener('click', () => { try { PHONE.open('tilbake'); } catch (e){ console.error(e); } });
}
// asked by cloudConflict (ui/10f-cloud.js) before it offers the choice between two games: a save the server set back is not a game
// played on on another device, and «Spillet på denne enheten» would write the old state over it
async function fixBackNow(){
  if (typeof CLOUD === 'undefined' || !CLOUD.on || !CLOUD.user || CLOUD.guest) return false;
  let list; try { list = await cloudRpc('fix_pending', {}); } catch (e){ return false; }
  const f = (list || []).find(x => x.kind === 'tilbake'); return f ? await fixBack(f) : false;
}
async function fixClaim(){
  if (ADMFIX.busy || typeof CLOUD === 'undefined' || !CLOUD.on || !CLOUD.user || CLOUD.guest || typeof S === 'undefined' || !S || !S.boat) return;
  if (typeof TAB !== 'undefined' && (TAB.held || TAB.lost)) return;
  banCheck();
  ADMFIX.busy = true;
  try {
    let list; try { list = await cloudRpc('fix_pending', {}); } catch (e){ return; }   // (a server without the migration answers 404: nothing to do)
    if (!Array.isArray(list)) return;   // (an answer that is not the rows, an empty one or a stand-in's {ok:true}: nothing to do, never a page error; klynge:75a1a575)
    for (const f of list){
      // steg 176 (20261130150000_bokrevisjon.sql): the server read the books of the account's save, found them written in, and put the
      // last whole save in its place. This game goes on from that one: the server is told, the note is laid for the start, and the
      // account's save is loaded (cloudTake reloads the page). A version that does not know the kind leaves the row open
      if (f.kind === 'tilbake'){ await fixBack(f); return; }   // (nothing else is done on a save that is about to be replaced)
      // an account with no kept save from before it was written in (30.11.2026, core resetApply): the company back to the vessel, the
      // cash and the loan the admin read from the books. Done once, saved, and the server told when the save is on the account
      if (f.kind === 'nullstill'){
        const d = f.data || {}; if (Object.keys(d).some(k => !['type', 'cash', 'loan', 'port'].includes(k))) continue;
        const r = resetApply({id:f.id, type:d.type, cash:+d.cash, loan:d.loan == null ? 0 : +d.loan, port:d.port || null});
        if (!r.ok && r.why !== 'done'){ cloudRpc('fix_done', {fid:f.id, res:{ok:false, why:r.why, at:new Date().toISOString()}, done:r.why === 'bad'}).catch(e => console.error(e)); continue; }
        if (r.ok){ const V = VESSELS[d.type], no = f.note || ('Lagringen var endret utenfor spillet. Rederiet er satt tilbake til slik det var før: ' + V.name.no + ', ' + kr(r.cash) + ' på kontoen' + (r.loan ? ' og et lån på ' + kr(r.loan) : '') + '.'),
            en = 'The save had been changed outside the game. The company is set back to what it was before: ' + V.name.en + ', ' + kr(r.cash) + ' in the account' + (r.loan ? ' and a loan of ' + kr(r.loan) : '') + '.';
          log(no, en); msg('Kystbanken', no, en); if (typeof G3 !== 'undefined') try { G3.vesselChanged(); } catch (e){ console.error(e); } try { refreshAll(); } catch (e){}
          toast(S.lang === 'no' ? no : en); }
        if (await admfixSaved()) await cloudRpc('fix_done', {fid:f.id, res:{...S.fixDone[f.id], at:new Date().toISOString()}, done:true}).catch(e => console.error(e));
        continue;
      }
      if (!ADMFIX_KINDS.includes(f.kind) || Object.keys(f.data || {}).some(k => !ADMFIX_KEYS.includes(k))) continue;   // a kind or a field this version does not know waits for one that does
      const d = f.data || {}, r = undoBuyApply({id:f.id, from:d.from, to:d.to, kr:d.kr == null ? null : +d.kr, lic:d.lic || null, licKr:d.licKr == null ? null : +d.licKr, licAt:d.licAt || null, inn:!!d.inn, upg:d.upg || null, gearKr:d.gearKr == null ? null : +d.gearKr, sea:!!d.sea});
      if (!r.ok && r.why === 'done'){
        // done here before, the server not told (the save had not reached the account, or the answer was lost): save and tell now
        if (await admfixSaved()) await cloudRpc('fix_done', {fid:f.id, res:{...S.fixDone[f.id], from:d.from, to:d.to, at:new Date().toISOString()}, done:true}).catch(e => console.error(e));
        continue;
      }
      if (!r.ok){
        const told = S.fixTold || (S.fixTold = {});
        const w = ADMFIX_WAIT[r.why === 'lic' ? 'type' : r.why];
        if (w && !told[f.id]){ told[f.id] = 1; msg('Kystmegleren', w[0], w[1]); }
        cloudRpc('fix_done', {fid:f.id, res:{ok:false, why:r.why, type:S.boat.type, at:new Date().toISOString()}, done:r.why === 'bad'}).catch(e => console.error(e));
        continue;
      }
      const V = d.from ? VESSELS[d.from] : null, back = r.off > 0 ? [' (' + kr(r.off) + ' av det gikk til lånene)', ' (' + kr(r.off) + ' of it paid off the loans)'] : ['', ''];
      const what = [V ? V.name.no + ' er din igjen' : '', r.licKr > 0 ? 'hjemmelen er gitt tilbake til registeret' : '', r.inn ? 'toppfinansieringen fra Innovasjon Norge kan brukes igjen' : '', r.upgs && r.upgs.length ? 'ombyggingene er tilbake på båten (' + r.upgs.map(k => UPGS[k].steps[(S.boat.upg[k] || 1) - 1].no.toLowerCase()).join(', ') + ')' : '',
          r.seaN > 0 ? r.seaN + ' teiner er tatt opp av sjøen' : '', r.offKr > 0 ? 'utstyret som ikke passer båten, er kjøpt tilbake' : ''].filter(Boolean).join(', '),
        whatEn = [V ? 'the ' + V.name.en + ' is yours again' : '', r.licKr > 0 ? 'the right has gone back to the register' : '', r.inn ? 'the top-up from Innovasjon Norge can be used again' : '', r.upgs && r.upgs.length ? 'the rebuilds are back on the boat' : '',
          r.seaN > 0 ? r.seaN + ' pots have been taken up from the sea' : '', r.offKr > 0 ? 'the gear that does not suit the boat has been bought back' : ''].filter(Boolean).join(', ');
      const paidNo = r.kr > 0 ? ', og ' + kr(r.kr) + ' er betalt tilbake' + back[0] : '', paidEn = r.kr > 0 ? ', and ' + kr(r.kr) + ' has been paid back' + back[1] : '';
      const no = f.note || ('Båtkjøpet er angret' + (what ? ': ' + what : '') + paidNo + '.'),
        en = 'The vessel purchase is undone' + (whatEn ? ': ' + whatEn : '') + paidEn + '.';
      log(no, en); msg('Kystmegleren', no, en);
      if (typeof G3 !== 'undefined') try { G3.vesselChanged(); } catch (e){ console.error(e); }
      try { refreshAll(); } catch (e){}
      toast(S.lang === 'no' ? 'Båtkjøpet er angret' + (what ? ': ' + what : '') + '.' : 'The vessel purchase is undone' + (whatEn ? ': ' + whatEn : '') + '.');
      if (typeof cloudEv === 'function') cloudEv('fix_done', {k:f.kind, kr:r.kr});
      if (await admfixSaved()) await cloudRpc('fix_done', {fid:f.id, res:{...r, from:d.from, to:d.to, at:new Date().toISOString()}, done:true}).catch(e => console.error(e));
    }
  } finally { ADMFIX.busy = false; }
}
setTimeout(fixClaim, 20000);
setInterval(() => { if (document.visibilityState === 'visible') fixClaim(); }, 10 * 60000);
document.addEventListener('visibilitychange', () => { if (document.visibilityState === 'visible') setTimeout(fixClaim, 3000); });
