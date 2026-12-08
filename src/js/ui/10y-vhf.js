// ===== VHF TALK, THE RADIO IN THE GAME (steg 209, VHF3; docs/planer/vhf-tale.md V3) =====
// Push-to-talk between the players over the boat's VHF. Jonas 08.12.2026: «Vi kjører på med fullverdig PTT voice chat over VHF», and
// for the whole track: «Det vi bygger må være intuitivt og rett og slett bare fungerer som det skal og er tiltenkt» and «vi ikke må
// plage brukerne med masse spørsmål og sånt». The sound is ui/10y-vhf-audio.js (VHFA, V1), the relay tools/server/vhf/server.mjs (V2,
// its protocol in the head of that file), the ticket vhf_ticket() and the birth year vhf_birth_year() (supabase/migrations/
// 20261208090000_vhf_ticket.sql, 20261208160000_vhf_alder.sql).
//
// - Off by default, per device (localStorage 'kystfiske_vhf': on and the channel; nothing in the save). A button over the phone opens
//   the panel: «VHF-tale» on or off, the channels 16, 06, 72, 77 and the lag's (only in a lag), who talks now, and why one cannot
//   talk when one cannot. With the talk on, the PTT button (76 px) stands where the radio button was, in the thumb's reach, and over
//   the throttle when the boat is steered by hand; the channel and who talks stand beside it.
// - The talk needs the VHF on the boat the player follows (S.equip.vhf: it comes with every boat with a wheelhouse, and an open boat
//   buys it in the tackle shop, which the panel says). The others' sound is heard where she is: the position goes to the relay once a
//   second from the boat she follows.
// - Nothing before the talk is turned on: no element but the button, no microphone, no ticket, no connection. The microphone is asked
//   for at the first press of PTT (VHFA). The connection is only from the page that has the game, seen and signed in, as rtWant
//   (ui/10h-world.js): closed when the talk is off, the page hidden, the game on another page, or the boat without a VHF.
// - The birth year is asked once, in the panel, only when the ticket says 'age' (no year known): kept by vhf_birth_year without the
//   consent to the measuring (Jonas 08.12.2026, «Eget fødselsår»); an answer under 13 is kept on this device only, so it is not asked again.
// - Who talks: the player's name and the boat's name, from the world's list (PEERS, pos_world), never haill.
// - Till the talk is out for everyone (V4 and V0, docs/planer/vhf-tale.md), the radio is only there with #vhf in the address (vhfOn).
//
// The game against the relay: /vhf?t=<ticket>&o=<1 when the browser has Opus both ways>; up 'P' (the position), 'C' (the channel), 'T'
// (a fresh ticket on {"t":"renew"}) and VHFA's frames; down the sound (id 5 bytes, the distance 1 byte, the frame) to VHFA.recv, and
// the short texts: busy, nosend, nopos and cut are shown beside the PTT; adpcm sets VHFA.adpcm (an Opus over sends ADPCM too).

// the talk is there for this page (the flag till V4 and V0; a function, so the handbook and the patch notes can ask before this file runs)
// (read once: the sign-in's return and other changes of the address may take the hash away while the game runs, and the radio must
// not freeze half on)
function vhfOn(){ if (vhfOn.v == null) try { vhfOn.v = /[#,]vhf(?=[,#]|$)/.test(location.hash || ''); } catch (e){ vhfOn.v = false; } return vhfOn.v; }

const VHFR = (() => {
  const L = (no, en) => typeof S !== 'undefined' && S && S.lang === 'en' ? en : no;
  const esc = v => String(v == null ? '' : v).replace(/[&<>"]/g, c => ({'&':'&amp;', '<':'&lt;', '>':'&gt;', '"':'&quot;'})[c]);
  const KEY = 'kystfiske_vhf', CHS = [16, 6, 72, 77], LAGCH = 255;
  const R = {on:false, ch:16, ws:null, st:'off', tries:0, next:0, noFn:false, offUntil:0, send:false, why:null, until:null, lag:false, sentCh:-1, posAt:0,
    otok:0, tx:false, txAt:0, msg:null, msgUntil:0, rx:null, open:false, yearBusy:false, yearErr:null, ung:null, micNo:false, up:0, down:0, said:[]};
  // per device: on, the channel, and an answer under 13 (the year, for the signed-in account; never sent)
  function load(){ try { const o = JSON.parse(localStorage.getItem(KEY) || '{}'); R.on = !!o.on; R.ch = o.ch === LAGCH || CHS.includes(o.ch) ? o.ch : 16; R.ung = o.ung || null; } catch (e){} }
  function keep(){ try { localStorage.setItem(KEY, JSON.stringify({on:R.on, ch:R.ch, ung:R.ung})); } catch (e){} }
  const user = () => typeof CLOUD !== 'undefined' && CLOUD.on && CLOUD.user ? CLOUD.user : null;
  const hasVhf = () => typeof S !== 'undefined' && S && S.boat && S.equip && !!S.equip.vhf;
  const held = () => typeof TAB !== 'undefined' && (TAB.held || TAB.lost || TAB.wait);
  const hidden = () => typeof document !== 'undefined' && document.hidden;
  const nowY = () => new Date().getFullYear();
  function url(){
    if (typeof location === 'undefined' || typeof WebSocket === 'undefined') return null;
    // a stand-in relay for the tests (tests/vhfui.py), only on a local test server (as DSB_RT)
    if (typeof window !== 'undefined' && window.DSB_VHF && /^(127\.0\.0\.1|localhost|\[::1\])$/.test(location.hostname)) return String(window.DSB_VHF);
    return location.protocol === 'https:' && typeof CLOUD_CFG !== 'undefined' && CLOUD_CFG && (CLOUD_CFG.hosts || []).includes(location.hostname) ? 'wss://' + location.host + '/vhf' : null;
  }
  // the connection is wanted: the talk on, signed in, the page that has the game and is seen, the boat she follows with a VHF
  const want = () => vhfOn() && R.on && !!user() && !R.noFn && Date.now() >= R.offUntil && !held() && !hidden() && hasVhf() && !!url();

  // ---- the connection ----
  function retry(ms){ R.ws = null; R.st = 'off'; R.sentCh = -1; R.next = Date.now() + (ms != null ? ms : 1000 * Math.pow(2, Math.min(R.tries++, 6)) * (0.5 + Math.random())); }
  function close(code, ms){ const ws = R.ws; R.otok++; txStop(); R.rx = null; if (typeof VHFA !== 'undefined'){ VHFA.sendTo = null; VHFA.adpcm = false; } retry(ms); try { if (ws) ws.close(code || 1000); } catch (e){} }
  async function ticket(){
    const t = await cloudRpc('vhf_ticket', {});
    if (!t || typeof t.t !== 'string') throw new Error('vhf_ticket bad');
    R.send = !!t.send; R.why = t.why || null; R.until = t.until || null; R.lag = !!t.lag;
    if (!R.lag && R.ch === LAGCH){ R.ch = 16; keep(); }
    return t.t;
  }
  async function open(){
    const tok = ++R.otok; R.st = 'ticket'; render();
    let t = null;
    // a database without vhf_ticket (404) is not asked again this visit; without its secret (400, 'vhf off') again in ten minutes
    try { t = await ticket(); }
    catch (e){ if (tok !== R.otok) return; const m = String(e && e.message); if (/ 404$/.test(m)){ R.noFn = true; retry(); } else if (/ 4\d\d$/.test(m)){ R.offUntil = Date.now() + 600000; retry(600000); } else retry(); render(); return; }
    if (tok !== R.otok) return;
    if (!want()){ retry(1000); render(); return; }
    // the year given on this device under 13 last year may be 13 now: it is sent then, once, without asking again
    if (R.why === 'age' && ungMine() && ungMine() <= nowY() - 13) yearSend(ungMine(), true);
    let caps = {opusEnc:false, opusDec:false}; try { caps = await VHFA.caps(); } catch (e){}
    if (tok !== R.otok) return;
    if (!want()){ retry(1000); render(); return; }
    let ws; try { ws = new WebSocket(url() + '?t=' + encodeURIComponent(t) + '&o=' + (caps.opusEnc && caps.opusDec ? 1 : 0)); } catch (e){ retry(); render(); return; }
    ws.binaryType = 'arraybuffer'; R.ws = ws; R.st = 'connecting';
    ws.onopen = () => { if (R.ws !== ws) return; R.st = 'open'; R.tries = 0; R.sentCh = -1; VHFA.sendTo = b => { if (R.ws === ws && ws.readyState === 1){ ws.send(b); R.up++; } }; pos(true); chan(); render(); };
    ws.onmessage = ev => { if (R.ws === ws) recv(ev.data); };
    // 4001: the same player opened the talk on another page, which has it now; 4002: no fresh ticket in time; 1012: the relay restarts
    ws.onclose = ev => { if (R.ws !== ws) return; txStop(); R.rx = null; VHFA.sendTo = null; VHFA.adpcm = false;
      retry(ev.code === 4001 ? 60000 : ev.code === 4002 ? 500 : ev.code === 1012 ? 1000 + Math.random() * 9000 : null); render(); };
    ws.onerror = () => {};
    render();
  }
  const sendBin = b => { const ws = R.ws; if (ws && ws.readyState === 1){ ws.send(b); R.up++; } };
  // the position of the boat she follows, once a second: where she is now (livePose, as rtSend), else the minute's place
  function pos(force){
    const now = Date.now(); if (!force && now - R.posAt < 950) return; const b = S.boat; if (!b) return;
    let lp = null; try { lp = typeof livePose === 'function' ? livePose() : null; } catch (e){ lp = null; }
    const p = lp && lp.p && isFinite(lp.p.x) && isFinite(lp.p.y) && dist(lp.p, b.pos) < 2 ? lp.p : b.pos; if (!p || !isFinite(p.x) || !isFinite(p.y)) return;
    const d = new DataView(new ArrayBuffer(10)); d.setUint8(0, 0x50); d.setUint8(1, 0); d.setInt32(2, Math.round(p.x * 1e4), true); d.setInt32(6, Math.round(p.y * 1e4), true);
    sendBin(d.buffer); R.posAt = now;
  }
  function chan(){ const c = R.ch === LAGCH && !R.lag ? 16 : R.ch; if (c === R.sentCh) return; sendBin(new Uint8Array([0x43, c])); R.sentCh = c; }
  function recv(data){
    if (typeof data === 'string'){
      let m = null; try { m = JSON.parse(data); } catch (e){ return; } if (!m || typeof m.t !== 'string') return;
      R.said.push(m.t); if (R.said.length > 40) R.said.shift();
      // (a ticket fetched while this one was on its way, after the birth year, may talk: it goes to the relay at once)
      if (m.t === 'hi'){ R.lag = !!m.lag; if (!m.send && R.send) ticketAgain(); chan(); }
      else if (m.t === 'ch'){ if (m.ch === 0 && R.ch === LAGCH){ R.ch = 16; keep(); R.sentCh = -1; chan(); } else R.sentCh = m.ch; }
      else if (m.t === 'busy'){ txStop(); say(L('Opptatt: noen snakker på kanalen. Vent til de slipper.', 'Busy: someone is talking on the channel. Wait till they let go.'), 3500); }
      else if (m.t === 'nosend'){ txStop(); R.send = false; say(L('Du kan bare lytte nå.', 'You can only listen now.'), 4000); ticketAgain().then(() => { if (!R.send && whyText()) say(whyText(), 5000); }); }
      else if (m.t === 'nopos'){ txStop(); pos(true); say(L('Finner posisjonen. Trykk igjen om et øyeblikk.', 'Finding the position. Press again in a moment.'), 3000); }
      else if (m.t === 'cut'){ txStop(); say(L('30 sekunder er det lengste. Slipp og trykk igjen.', '30 seconds is the longest. Let go and press again.'), 4000); }
      else if (m.t === 'adpcm') VHFA.adpcm = !!m.on;
      else if (m.t === 'renew') ticketAgain(true);
      render(); return;
    }
    if (!(data instanceof ArrayBuffer) || data.byteLength < 12) return;
    const b = new Uint8Array(data); let id = ''; for (let k = 0; k < 5; k++) id += b[k].toString(16).padStart(2, '0');
    const fr = b.subarray(6); R.down++;
    try { VHFA.recv(fr, id, b[5] / 255); } catch (e){ console.warn('vhf recv', e); }
    const end = (fr[4] & 2) !== 0;
    if (end){ if (R.rx && R.rx.id === id) R.rx = null; } else { const was = R.rx && R.rx.id; R.rx = {id, at:performance.now()}; if (was !== id){ R.msg = null; render(); } }
    if (end) render();
  }
  // a fresh ticket on the open connection ('T'): when the relay asks, after the birth year, and after «nosend»
  async function ticketAgain(asked){
    try { const t = await ticket(); const enc = new TextEncoder().encode(t), b = new Uint8Array(1 + enc.length); b[0] = 0x54; b.set(enc, 1); sendBin(b); }
    catch (e){ if (asked && /404|4\d\d$/.test(String(e && e.message))) close(1000, 600000); }
    render();
  }

  // ---- the button ----
  async function press(){
    if (R.tx) return;
    if (R.st !== 'open'){ say(R.st === 'off' ? L('Ikke koblet til radioen ennå.', 'Not connected to the radio yet.') : L('Kobler til …', 'Connecting …'), 2500); return; }
    if (!R.send){ say(whyText() || L('Du kan bare lytte.', 'You can only listen.'), 4000); if (R.why === 'age' && !ungMine()) panel(true); return; }
    R.tx = true; R.txAt = performance.now(); R.micNo = false; R.msg = null; render();
    let ok = false; try { ok = await VHFA.ptt(true); } catch (e){ ok = false; }
    if (!ok && R.tx && !VHFA.state.mic){ R.tx = false; R.micNo = true; say(L('Mikrofonen er ikke tillatt. Slå den på for denne siden i nettleserens innstillinger.', 'The microphone is not allowed. Turn it on for this page in the browser’s settings.'), 6000); }
    render();
  }
  // a tap, not a hold: nothing was said, and the button says how it is used
  function release(){ if (!R.tx) return; const short = performance.now() - R.txAt < 350; txStop(); if (short) say(L('Hold knappen inne mens du snakker.', 'Hold the button down while you talk.'), 3000); render(); }
  function txStop(){ if (!R.tx && !(typeof VHFA !== 'undefined' && VHFA.state.tx)) return; R.tx = false; try { VHFA.ptt(false); } catch (e){} }
  function say(t, ms){ R.msg = t; R.msgUntil = performance.now() + (ms || 3000); render(); }

  // ---- why one cannot talk, and the birth year ----
  function ungMine(){ const u = user(); return R.ung && u && R.ung.u === u.id ? +R.ung.y : null; }
  function whyText(){
    switch (R.why){
      case 'guest': return L('Som gjest kan du lytte. Lag en konto for å snakke.', 'As a guest you can listen. Make an account to talk.');
      case 'banned': return L('Kontoen kan ikke snakke på VHF. Du kan lytte.', 'The account cannot talk on the VHF. You can listen.');
      case 'muted': return L('Du er dempet' + (R.until ? ' til ' + new Date(R.until).toLocaleString('nb-NO', {day:'numeric', month:'short', hour:'2-digit', minute:'2-digit'}) : '') + '. Du kan lytte.',
                             'You are muted' + (R.until ? ' till ' + new Date(R.until).toLocaleString('en-GB', {day:'numeric', month:'short', hour:'2-digit', minute:'2-digit'}) : '') + '. You can listen.');
      case 'age': return ungMine() ? L('Fra 13 år kan du snakke. Til da kan du lytte.', 'From 13 you can talk. Till then you can listen.') : L('Skriv fødselsåret ditt i VHF-panelet for å snakke.', 'Enter your birth year in the VHF panel to talk.');
      case 'name': return L('Velg et spillernavn i Profil for å snakke, så de andre ser hvem du er.', 'Choose a player name in Profile to talk, so the others see who you are.');
    }
    return null;
  }
  async function yearSend(y, quiet){
    if (R.yearBusy) return; R.yearBusy = true; R.yearErr = null; render();
    try {
      const r = await cloudRpc('vhf_birth_year', {y});
      if (r && r.ok || r && r.why === 'known'){ R.ung = null; keep(); await ticketAgain(); if (R.send && !quiet) say(L('Klart. Hold PTT for å snakke.', 'Done. Hold PTT to talk.'), 3000); }
      else if (r && r.why === 'young'){ const u = user(); R.ung = u ? {u:u.id, y} : null; keep(); }
      else if (r && r.why === 'bad') R.yearErr = L('Skriv året med fire sifre, for eksempel 1990.', 'Write the year with four digits, for example 1990.');
      else if (r && r.why === 'guest') R.why = 'guest';
    } catch (e){ R.yearErr = L('Fikk ikke lagret året. Prøv igjen.', 'Could not save the year. Try again.'); }
    finally { R.yearBusy = false; render(); }
  }

  // ---- what is seen ----
  let dock = null, pnl = null;
  const ICON = '<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="6" y="8" width="12" height="14" rx="2"/><path d="M9 8V2"/><path d="M9 12h6M9 15h6"/><circle cx="12" cy="19" r="0.6"/></svg>';
  const MIC = '<svg viewBox="0 0 24 24" width="26" height="26" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5 11a7 7 0 0 0 14 0M12 18v3"/></svg>';
  const chName = c => c === LAGCH ? L('Laget', 'Club') : String(c).padStart(2, '0');
  function who(id){
    const q = typeof PEERS !== 'undefined' ? PEERS.find(e => e.id === id) : null;
    const u = q && q.user ? peerName(q.user) : '', b = q && q.boat ? peerName(q.boat) : '';
    return u && b ? u + ' · ' + b : u || b || L('En båt', 'A boat');
  }
  function build(){
    if (dock) return;
    const host = document.getElementById('mapwrap') || document.body;
    dock = document.createElement('div'); dock.id = 'vhfDock';
    dock.innerHTML = '<div id="vhfLine" class="vhf-line" hidden></div><button id="vhfBtn" class="vhf-btn" type="button" aria-label="VHF">' + ICON + '<b></b></button>' +
      '<button id="vhfPtt" class="vhf-ptt" type="button" hidden aria-label="PTT: ' + L('hold inne for å snakke', 'hold down to talk') + '">' + MIC + '<b>PTT</b></button>';
    host.appendChild(dock);
    pnl = document.createElement('div'); pnl.id = 'vhfPanel'; pnl.className = 'vhf-panel'; pnl.hidden = true; host.appendChild(pnl);
    dock.querySelector('#vhfBtn').onclick = () => panel(!R.open);
    const ptt = dock.querySelector('#vhfPtt');
    const down = e => { e.preventDefault(); if (e.pointerId != null && ptt.setPointerCapture) try { ptt.setPointerCapture(e.pointerId); } catch (x){} press(); };
    const up = e => { e.preventDefault(); release(); };
    ptt.addEventListener('pointerdown', down); ptt.addEventListener('pointerup', up); ptt.addEventListener('pointercancel', up); ptt.addEventListener('lostpointercapture', up);
    ptt.addEventListener('contextmenu', e => e.preventDefault());
    pnl.addEventListener('click', e => {
      const t = e.target.closest('[data-v]'); if (!t) return; const v = t.dataset.v;
      if (v === 'x') panel(false);
      else if (v === 'on'){ R.on = !R.on; keep(); if (!R.on) close(1000, 0); else { R.offUntil = 0; R.noFn = false; R.next = 0; tick(); } }
      else if (v === 'ch'){ const c = +t.dataset.c; if (c === LAGCH && !R.lag) return; txStop(); R.ch = c; keep(); chan(); }
      else if (v === 'year'){ const inp = pnl.querySelector('#vhfYear'), y = parseInt(inp && inp.value, 10); if (!(y >= 1900 && y <= nowY())){ R.yearErr = L('Skriv året med fire sifre, for eksempel 1990.', 'Write the year with four digits, for example 1990.'); render(); return; } yearSend(y); }
      else if (v === 'reyear'){ R.ung = null; keep(); }   // (an answer under 13 written wrong: the question again)
      render();
    });
    pnl.addEventListener('keydown', e => { if (e.key === 'Enter' && e.target.id === 'vhfYear'){ e.preventDefault(); const b = pnl.querySelector('[data-v=year]'); if (b) b.click(); } });
    // a tap outside the panel closes it (not on the radio's own buttons)
    document.addEventListener('pointerdown', e => { if (R.open && pnl && !pnl.contains(e.target) && !dock.contains(e.target)) panel(false); }, true);
  }
  function panel(on){ build(); R.open = !!on; render(); }
  let lastHtml = '';
  function render(){
    if (!vhfOn()) return; build();
    const on = R.on, live = R.st === 'open', now = performance.now();
    if (R.rx && now - R.rx.at > 1500) R.rx = null;   // (an over whose end never came)
    const msg = R.msg && now < R.msgUntil ? R.msg : null;
    document.body.classList.toggle('vhf-on', on);
    const btn = dock.querySelector('#vhfBtn'), ptt = dock.querySelector('#vhfPtt'), line = dock.querySelector('#vhfLine');
    btn.querySelector('b').textContent = on ? chName(R.ch === LAGCH && !R.lag ? 16 : R.ch) : '';
    btn.classList.toggle('chip', on); btn.setAttribute('aria-expanded', R.open ? 'true' : 'false');
    btn.setAttribute('aria-label', on ? 'VHF ' + L('kanal', 'channel') + ' ' + chName(R.ch) : 'VHF');
    const pOn = on && hasVhf() && !!user();
    ptt.hidden = !pOn; ptt.classList.toggle('tx', R.tx); ptt.classList.toggle('dim', !live || !R.send);
    // (the line is hidden while the panel is open: the panel says it itself)
    const txt = msg || (R.tx ? L('Sender på ', 'Sending on ') + chName(R.ch) : R.rx ? who(R.rx.id) : null);
    line.hidden = !pOn || !txt || R.open; if (txt) line.textContent = txt; line.classList.toggle('rx', !msg && !R.tx && !!R.rx); line.classList.toggle('tx', !msg && R.tx);
    if (!R.open){ pnl.hidden = true; return; }
    pnl.hidden = false;
    // (the line over the PTT is hidden while the panel is open: the relay's answers and the hints stand at the top of the panel)
    const h = [(msg ? '<p class="vhf-msg" role="status">' + esc(msg) + '</p>' : '') + '<div class="vhf-hd"><b>VHF</b><span>' + (on ? L('Kanal ', 'Channel ') + chName(R.ch) : L('Av', 'Off')) + '</span><button type="button" class="vhf-x" data-v="x" aria-label="' + L('Lukk', 'Close') + '">✕</button></div>'];
    if (!hasVhf()) h.push('<p class="vhf-p">' + L('Båten du følger, har ingen VHF. VHF-en kjøpes i utstyrsbutikken, og følger med på alle båter med styrhus.', 'The boat you follow has no VHF. The VHF is bought at the tackle shop, and comes with every boat with a wheelhouse.') + '</p>');
    else if (!user()) h.push('<p class="vhf-p">' + L('Logg inn for å bruke VHF-tale.', 'Sign in to use VHF talk.') + '</p>');
    else {
      h.push('<button type="button" class="vhf-tog' + (on ? ' on' : '') + '" data-v="on" aria-pressed="' + on + '"><span>' + L('VHF-tale', 'VHF talk') + '</span><i>' + (on ? L('På', 'On') : L('Av', 'Off')) + '</i></button>');
      if (on){
        h.push('<div class="vhf-chs" role="group" aria-label="' + L('Kanal', 'Channel') + '">' + CHS.concat(R.lag ? [LAGCH] : []).map(c =>
          '<button type="button" class="vhf-ch' + (c === R.ch ? ' on' : '') + (c === LAGCH ? ' lag' : '') + '" data-v="ch" data-c="' + c + '" aria-pressed="' + (c === R.ch) + '">' + chName(c) + '</button>').join('') + '</div>');
        const st = R.noFn || Date.now() < R.offUntil ? L('VHF-tale er ikke tilgjengelig akkurat nå.', 'VHF talk is not available right now.')
          : live ? (R.rx ? '🔊 ' + esc(who(R.rx.id)) : L('Lytter på kanal ', 'Listening on channel ') + chName(R.ch)) : held() ? L('Spillet er åpent på en annen side.', 'The game is open on another page.') : L('Kobler til …', 'Connecting …');
        h.push('<p class="vhf-st">' + st + '</p>');
        if (live && !R.send && R.why === 'age' && !ungMine()){
          h.push('<div class="vhf-year"><label for="vhfYear">' + L('Hvilket år er du født? VHF-tale er for 13 år og eldre. Året brukes bare til aldersgrensen.', 'What year were you born? VHF talk is for 13 and older. The year is used only for the age limit.') + '</label>' +
            '<div class="vhf-yr"><input id="vhfYear" type="number" inputmode="numeric" min="1900" max="' + nowY() + '" placeholder="' + L('f.eks. 1990', 'e.g. 1990') + '"' + (R.yearBusy ? ' disabled' : '') + '>' +
            '<button type="button" class="vhf-save" data-v="year"' + (R.yearBusy ? ' disabled' : '') + '>' + L('Lagre', 'Save') + '</button></div>' + (R.yearErr ? '<p class="vhf-err">' + esc(R.yearErr) + '</p>' : '') + '</div>');
        } else if (live && !R.send && whyText()) h.push('<p class="vhf-p">' + esc(whyText()) + '</p>' + (R.why === 'age' && ungMine() ? '<button type="button" class="vhf-link" data-v="reyear">' + L('Skrev du feil år?', 'Wrong year?') + '</button>' : ''));
        if (R.micNo) h.push('<p class="vhf-err">' + L('Mikrofonen er ikke tillatt. Slå den på for denne siden i nettleserens innstillinger.', 'The microphone is not allowed. Turn it on for this page in the browser’s settings.') + '</p>');
        h.push('<p class="vhf-note">' + L('Hold PTT-knappen mens du snakker. Kanal 16, 06, 72 og 77 når båter innen 20–30 nautiske mil; lagets kanal når laget langs hele kysten.', 'Hold the PTT button while you talk. Channels 16, 06, 72 and 77 reach boats within 20–30 nautical miles; the club’s channel reaches the club along the whole coast.') + '</p>');
      } else h.push('<p class="vhf-note">' + L('Snakk med andre båter på VHF-en. Slå på, og hold PTT-knappen mens du snakker.', 'Talk with other boats on the VHF. Turn it on, and hold the PTT button while you talk.') + '</p>');
    }
    const html = h.join('');
    // (the year being typed is kept when the panel draws itself again)
    if (html !== lastHtml){ const inp = pnl.querySelector('#vhfYear'), val = inp ? inp.value : '', foc = inp && document.activeElement === inp; pnl.innerHTML = html; lastHtml = html;
      const n = pnl.querySelector('#vhfYear'); if (n && val){ n.value = val; } if (n && foc) n.focus(); }
  }

  // ---- once a second: open or close, the position, the channel ----
  function tick(){
    if (!vhfOn()) return;
    if (!want()){ if (R.ws || R.st !== 'off') close(1000, 1000); else if (R.tx) txStop(); }
    else if (!R.ws && R.st === 'off' && Date.now() >= R.next) open();
    else if (R.st === 'open'){ pos(); chan(); if (R.tx && !VHFA.state.tx && performance.now() - R.txAt > 1500 && VHFA.state.mic){ R.tx = false; say(L('30 sekunder er det lengste. Slipp og trykk igjen.', '30 seconds is the longest. Let go and press again.'), 4000); } }
    render();
  }
  function start(){
    if (!vhfOn() || start.done) return; start.done = true; load(); build(); render();
    setInterval(tick, 1000);
    document.addEventListener('visibilitychange', () => { if (document.hidden) tick(); });
  }
  if (vhfOn()){ if (document.readyState === 'complete') setTimeout(start, 0); else addEventListener('load', () => setTimeout(start, 0)); }

  // the dashboard's VHF in 3D (view3d/13-instruments.js paintVhf): the channel and TX/RX while the talk is on
  function dash(){ if (!vhfOn() || !R.on) return null; return {ch:R.ch === LAGCH ? 'L' : String(R.ch).padStart(2, '0'), tx:R.tx || (typeof VHFA !== 'undefined' && VHFA.state.tx), rx:!!(R.rx && performance.now() - R.rx.at < 1500), live:R.st === 'open'}; }
  return {dash, panel, press, release, tick, render, get state(){ return {on:R.on, ch:R.ch, st:R.st, send:R.send, why:R.why, lag:R.lag, tx:R.tx, rx:R.rx ? R.rx.id : null, msg:R.msg && performance.now() < R.msgUntil ? R.msg : null, up:R.up, down:R.down, said:R.said.slice(), open:R.open, ung:ungMine(), noFn:R.noFn}; }};
})();
