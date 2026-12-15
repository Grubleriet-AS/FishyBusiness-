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
// - Dual-watch (steg 211; Jonas 10.12.2026: «dual-watch der man lytter på feks lag-kanalen mens man også lytter på kanal 16», any
//   second channel, «16 går foran»): «Lytt også på» in the panel picks a second channel she hears too; she always sends on the first.
//   The button says both («L+16»), the line over the PTT says which channel the one talking is on, and «Svar på 16» swaps the two, so
//   the next press answers there. Shown only when the relay says it knows it (hi.dw), so a game on the test edition can meet the old relay.
// - The volume (steg 211; Jonas 10.12.2026, «Vi trenger også volumbryter»): a slider in the panel over the channels, 0-100 (70 the loudness
//   it had), per device in 'kystfiske_vhf'; VHFA.volume sets it on the sound at once. At 0 the button shows the sound off. The same
//   volume has a slider in Innstillinger → Lyd too (VHFR.vol, 13.12.2026).
// - Out for everyone since 10.12.2026 (vhfOn; before only with #vhf). The panel links to «VHF-tale» in the privacy policy (personvern.html#vhf).
// - Mute, block and report (steg 210, V4; Jonas 08.12.2026: «det må være mulig å rapportere, eller trykke mute på andre spillere»,
//   with one or two taps where the name stands): on the line over the PTT while one talks and eight seconds after, and in the panel
//   under «Hørt nylig» (the last five heard). Mute is for me only, at once, kept in the save (S.vhfMute: the plan's choice, so it follows
//   the player to her other devices); block is the pub's and the lag channel's (pub_block, chat_blocks: not heard here, not seen
//   there); a report (four reasons, as the pub's) sends the last 60 seconds of sound heard from that player (vhf_report) and mutes her
//   for me. A muted or blocked player's frames are dropped before VHFA.recv: not played, not kept.
// - The last 60 s heard from each of the last five who talked are held in memory only (R.heard: the frames as they came, never what
//   she herself says), for 30 minutes at most, and leave the phone only in a report. Turning the talk off forgets them.
//
// The game against the relay: /vhf?t=<ticket>&o=<1 when the browser has Opus both ways>; up 'P' (the position), 'C' (the channel), 'W'
// (the second channel, dual-watch; the relay then says each over's channel first, 'ov'), 'T'
// (a fresh ticket on {"t":"renew"}) and VHFA's frames; down the sound (id 5 bytes, the distance 1 byte, the frame) to VHFA.recv, and
// the short texts: busy, nosend, nopos and cut are shown beside the PTT; adpcm sets VHFA.adpcm (an Opus over sends ADPCM too).

// the talk is out for everyone (Jonas 10.12.2026, «Slå på VHF-talen for alle nå»; till then only with #vhf in the address). Kept as a
// function, so the handbook, the patch notes and the tests can still ask
function vhfOn(){ return true; }

const VHFR = (() => {
  const L = (no, en) => typeof S !== 'undefined' && S && S.lang === 'en' ? en : no;
  const esc = v => String(v == null ? '' : v).replace(/[&<>"]/g, c => ({'&':'&amp;', '<':'&lt;', '>':'&gt;', '"':'&quot;'})[c]);
  const KEY = 'kystfiske_vhf', CHS = [16, 6, 72, 77], LAGCH = 255;
  const R = {on:false, ch:16, dw:0, dwOut:0, volDrag:false, vol:70, hasDw:false, sentDw:-1, ovCh:new Map(), ws:null, st:'off', tries:0, next:0, noFn:false, offUntil:0, send:false, why:null, until:null, lag:false, sentCh:-1, posAt:0,
    otok:0, tx:false, txAt:0, msg:null, msgUntil:0, rx:null, open:false, yearBusy:false, yearErr:null, ung:null, micNo:false, up:0, down:0, said:[],
    heard:[], last:null, act:null, blocks:new Set(), blockList:[], dropped:0, repBusy:false, words:0};
  const HEARD_N = 5, HEARD_MS = 30 * 60e3, CLIP_MS = 60000, FR_MS = 60, LAST_MS = 8000, MUTE_MAX = 100;
  // per device: on, the channel, and an answer under 13 (the year, for the signed-in account; never sent)
  function load(){ try { const o = JSON.parse(localStorage.getItem(KEY) || '{}'); R.on = !!o.on; R.ch = o.ch === LAGCH || CHS.includes(o.ch) ? o.ch : 16; R.dw = o.dw === LAGCH || CHS.includes(o.dw) ? o.dw : 0; R.vol = o.vol >= 0 && o.vol <= 100 ? Math.round(o.vol) : 70; R.ung = o.ung || null; } catch (e){} }
  function keep(){ try { localStorage.setItem(KEY, JSON.stringify({on:R.on, ch:R.ch, dw:R.dw, vol:R.vol, ung:R.ung})); } catch (e){} }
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
  function retry(ms){ R.ws = null; R.st = 'off'; R.sentCh = -1; R.sentDw = -1; R.dwOut = 0; R.hasDw = false; R.next = Date.now() + (ms != null ? ms : 1000 * Math.pow(2, Math.min(R.tries++, 6)) * (0.5 + Math.random())); }
  function close(code, ms){ const ws = R.ws; R.otok++; txStop(); R.rx = null; if (typeof VHFA !== 'undefined'){ VHFA.sendTo = null; VHFA.adpcm = false; } retry(ms); try { if (ws) ws.close(code || 1000); } catch (e){} }
  async function ticket(){
    const t = await cloudRpc('vhf_ticket', {});
    if (!t || typeof t.t !== 'string') throw new Error('vhf_ticket bad');
    R.send = !!t.send; R.why = t.why || null; R.until = t.until || null; R.lag = !!t.lag;
    if (!R.lag && R.ch === LAGCH){ R.ch = R.dw && R.dw !== LAGCH ? R.dw : 16; R.dw = 0; keep(); }
    if (!R.lag && R.dw === LAGCH){ R.dw = 0; keep(); }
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
    if (R.why === 'age' && ungMine() && ungMine() <= nowY() - 13){
      await yearSend(ungMine(), true); if (tok !== R.otok) return;
      if (!gated()){ try { t = await ticket(); } catch (e){ if (tok === R.otok){ retry(); render(); } return; } if (tok !== R.otok) return; }   // (the ticket that lets her talk)
    }
    // only accounts from 13 listen or talk (Jonas 10.12.2026, «Bare 13+ med konto»): a guest, or one whose age is not known to be 13,
    // gets no connection to the relay at all; the panel says why (and asks the year). Looked at again in ten minutes or when it changes
    if (gated()){ const u = user(); R.st = 'gate'; R.gateU = u ? u.id : null; R.next = Date.now() + 600000; render(); return; }
    let caps = {opusEnc:false, opusDec:false}; try { caps = await VHFA.caps(); } catch (e){}
    if (tok !== R.otok) return;
    if (!want()){ retry(1000); render(); return; }
    let ws; try { ws = new WebSocket(url() + '?t=' + encodeURIComponent(t) + '&o=' + (caps.opusEnc && caps.opusDec ? 1 : 0)); } catch (e){ retry(); render(); return; }
    ws.binaryType = 'arraybuffer'; R.ws = ws; R.st = 'connecting';
    ws.onopen = () => { if (R.ws !== ws) return; R.st = 'open'; R.tries = 0; R.sentCh = -1; R.sentDw = -1; VHFA.sendTo = b => { if (R.ws === ws && ws.readyState === 1){ ws.send(b); R.up++; } }; pos(true); chan(); blocksFetch(); render(); };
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
  const chNow = () => R.ch === LAGCH && !R.lag ? 16 : R.ch;
  function chan(){ const c = chNow(); if (c !== R.sentCh){ sendBin(new Uint8Array([0x43, c])); R.sentCh = c; } dwSend(); }
  // dual-watch: the second channel she hears, 0 when off, when the relay does not know it, or when it is the lag's without a lag
  const dwNow = () => R.hasDw && R.dw && R.dw !== chNow() && !(R.dw === LAGCH && !R.lag) ? R.dw : 0;
  function dwSend(){ if (!R.hasDw) return; const c = dwNow(); if (c === R.sentDw) return; sendBin(new Uint8Array([0x57, c])); R.sentDw = c; R.dwOut++; }
  // the channel an over is on: the relay says it first when she listens on two ('ov'), else hers
  const chOf = id => dwNow() && R.ovCh.has(id) ? R.ovCh.get(id) : chNow();
  // «Svar på 16», or a tap on the second channel's number among the first's: the two change places, so the next press answers there
  function swap(){ if (!R.dw) return; txStop(); const c = R.ch; R.ch = R.dw; R.dw = c; keep(); chan(); render(); }
  function recv(data){
    if (typeof data === 'string'){
      let m = null; try { m = JSON.parse(data); } catch (e){ return; } if (!m || typeof m.t !== 'string') return;
      R.said.push(m.t); if (R.said.length > 40) R.said.shift();
      // (a ticket fetched while this one was on its way, after the birth year, may talk: it goes to the relay at once)
      if (m.t === 'hi'){ R.lag = !!m.lag; R.hasDw = m.dw === true; R.sentDw = -1; R.dwOut = 0; if (!m.send && R.send) ticketAgain(); chan(); }
      else if (m.t === 'ch'){ if (m.ch === 0 && R.ch === LAGCH){ R.ch = 16; keep(); R.sentCh = -1; chan(); } else R.sentCh = m.ch; }
      // (the answer to the last 'W' sent, or a lag taken away: 0 for the lag's means the relay has no lag for her, so it is not asked again)
      else if (m.t === 'dw'){ const last = R.dwOut <= 1; R.dwOut = Math.max(0, R.dwOut - 1); if (last){ if (m.ch === 0 && R.dw === LAGCH){ R.dw = 0; keep(); } R.sentDw = m.ch; } }
      else if (m.t === 'ov'){ if (/^[0-9a-f]{10}$/.test(m.id || '') && (m.ch === LAGCH || CHS.includes(m.ch))){ R.ovCh.delete(m.id); R.ovCh.set(m.id, m.ch); if (R.ovCh.size > 40) R.ovCh.delete(R.ovCh.keys().next().value); } return; }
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
    if (gone(id)){ R.dropped++; return; }   // muted or blocked: not played and not kept
    try { VHFA.recv(fr, id, b[5] / 255); } catch (e){ console.warn('vhf recv', e); }
    keepHeard(id, fr);
    const end = (fr[4] & 2) !== 0;
    const ch = chOf(id);
    if (end){ if (R.rx && R.rx.id === id){ R.rx = null; R.last = {id, at:performance.now(), ch}; } } else { const was = R.rx && R.rx.id; R.rx = {id, at:performance.now(), ch}; R.last = {id, at:performance.now(), ch}; if (was !== id){ R.msg = null; R.act = null; render(); } }
    if (end) render();
  }
  // a fresh ticket on the open connection ('T'): when the relay asks, after the birth year, and after «nosend»
  async function ticketAgain(asked){
    try { const t = await ticket(); const enc = new TextEncoder().encode(t), b = new Uint8Array(1 + enc.length); b[0] = 0x54; b.set(enc, 1); sendBin(b); }
    catch (e){ if (asked && /404|4\d\d$/.test(String(e && e.message))) close(1000, 600000); }
    render();
  }

  // ---- mute, block and report (V4) ----
  const mutes = () => typeof S !== 'undefined' && S && Array.isArray(S.vhfMute) ? S.vhfMute : [];
  const muted = id => mutes().some(m => m.id === id);
  const gone = id => muted(id) || R.blocks.has(id);
  const persist = () => { try { if (typeof save === 'function') save(); } catch (e){} };
  function mute(id, on){
    if (typeof S === 'undefined' || !S) return;
    const rest = mutes().filter(m => m.id !== id);
    S.vhfMute = on ? [{id, n:nameOf(id), at:Date.now()}].concat(rest).slice(0, MUTE_MAX) : rest;
    if (on && R.rx && R.rx.id === id) R.rx = null;
    R.act = null; persist(); render();
  }
  function blocksFetch(){
    if (!user()) return;
    cloudRpc('pub_blocks', {}).then(r => { R.blockList = Array.isArray(r) ? r.filter(x => x && typeof x.who === 'string').slice(0, 200) : []; R.blocks = new Set(R.blockList.map(x => x.who)); render(); }).catch(() => {});
  }
  function block(id, on){
    R.act = null; const n = nameOf(id);
    cloudRpc('pub_block', {who:id, on_:!!on}).then(r => {
      if (r !== 'ok'){ say(L('Fikk ikke blokkert. Prøv igjen.', 'Could not block. Try again.'), 4000); return; }
      if (on){ R.blocks.add(id); if (R.rx && R.rx.id === id) R.rx = null; say(L(n + ' er blokkert: du hører ingenting fra ' + n + ' på VHF-en, og ser ingen meldinger derfra i puben og lagkanalen.', n + ' is blocked: you hear nothing from ' + n + ' on the VHF, and see no messages from there in the pub and the club channel.'), 6000); }
      else { R.blocks.delete(id); R.blockList = R.blockList.filter(x => x.who !== id); }
      blocksFetch();
    }).catch(() => say(L('Fikk ikke blokkert. Prøv igjen.', 'Could not block. Try again.'), 4000));
    render();
  }
  // the frames heard, as they came, per sender: the last five who talked, the last 60 s of sound each, 30 minutes at most
  function keepHeard(id, fr){
    const now = Date.now(); let h = R.heard.find(x => x.id === id);
    if (!h){ h = {id, n:null, at:now, fr:[], ms:0, ch:chOf(id)}; R.heard.unshift(h); if (R.heard.length > HEARD_N) R.heard.length = HEARD_N; }
    else if (R.heard[0] !== h){ R.heard.splice(R.heard.indexOf(h), 1); R.heard.unshift(h); }
    h.at = now; h.ch = chOf(id); const n = who(id, true); if (n) h.n = n;
    const end = (fr[4] & 2) !== 0; h.fr.push({t:now, b:fr.slice(), end}); if (!end) h.ms += FR_MS;
    // (the last 60 s of sound, and nothing older than 30 minutes even from one who talks often)
    while (h.fr.length && (h.ms > CLIP_MS || now - h.fr[0].t > HEARD_MS)){ const f = h.fr.shift(); if (!f.end) h.ms -= FR_MS; }
  }
  // the clip as it goes in a report: «VC1», then per frame the ms since the first (u32 LE), the length (u16 LE) and the frame as
  // VHFA made it (codec, number, flags, over, sound); the admin page (src/admin, «VHF») plays it. Base64 for the database.
  function clipOf(h){
    if (!h || !h.fr.length) return null;
    const t0 = h.fr[0].t; let n = 3; for (const f of h.fr) n += 6 + f.b.length;
    const out = new Uint8Array(n), dv = new DataView(out.buffer); out.set([0x56, 0x43, 0x31]); let o = 3;
    for (const f of h.fr){ dv.setUint32(o, Math.min(f.t - t0, 0xffffffff), true); dv.setUint16(o + 4, f.b.length, true); out.set(f.b, o + 6); o += 6 + f.b.length; }
    let bin = ''; for (let i = 0; i < out.length; i += 0x8000) bin += String.fromCharCode.apply(null, out.subarray(i, i + 0x8000));
    return {b64:btoa(bin), secs:Math.round(h.ms / 100) / 10, bytes:out.length};
  }
  const REP_WHY = [['Plaging', 'Bullying'], ['Stygt språk', 'Foul language'], ['Seksuelt', 'Sexual'], ['Annet', 'Other']];
  async function report(id, why){
    if (R.repBusy) return;
    const h = R.heard.find(x => x.id === id), c = clipOf(h), n = nameOf(id);
    R.act = null; R.repBusy = true; render();
    try {
      const r = await cloudRpc('vhf_report', {who:id, why, clip:c ? c.b64 : null, secs:c ? c.secs : 0, ch:h ? h.ch : R.ch});   // (the channel it was heard on)
      if (r && r.ok){
        if (h){ h.fr = []; h.ms = 0; }   // (sent: not held any more)
        mute(id, true);
        // three have reported this player within a day: the relay stops an over going on now (the signed word, 'M')
        if (r.m && typeof r.m === 'string'){ const enc = new TextEncoder().encode(r.m), b = new Uint8Array(1 + enc.length); b[0] = 0x4d; b.set(enc, 1); sendBin(b); R.words++; }
        say(L('Takk. Rapporten er sendt, og du hører ikke ' + n + ' lenger. Angres i VHF-panelet.', 'Thank you. The report is sent, and you no longer hear ' + n + '. Undo in the VHF panel.'), 6000);
      } else say(r && r.why === 'again' ? L('Du har rapportert ' + n + ' den siste timen.', 'You reported ' + n + ' within the last hour.')
               : r && r.why === 'many' ? L('Du har sendt mange rapporter. Prøv igjen senere.', 'You have sent many reports. Try again later.')
               : L('Fikk ikke sendt rapporten. Prøv igjen.', 'Could not send the report. Try again.'), 5000);
    } catch (e){ say(L('Fikk ikke sendt rapporten. Prøv igjen.', 'Could not send the report. Try again.'), 5000); }
    finally { R.repBusy = false; render(); }
  }
  // a tap on the line or in the panel: mute, unmute, block, unblock, report (the reasons), a reason, or back
  function act(v, id, i){
    if (!/^[0-9a-f]{10}$/.test(id || '')) return false;
    if (v === 'mute') mute(id, true);
    else if (v === 'unmute') mute(id, false);
    else if (v === 'block') block(id, true);
    else if (v === 'unblock') block(id, false);
    else if (v === 'rep') R.act = R.act && R.act.id === id ? null : {id, at:performance.now()};
    else if (v === 'why') report(id, Math.max(0, Math.min(3, +i || 0)));
    else return false;
    render(); return true;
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
  const gated = () => R.why === 'guest' || R.why === 'age';
  function ungMine(){ const u = user(); return R.ung && u && R.ung.u === u.id ? +R.ung.y : null; }
  function whyText(){
    switch (R.why){
      case 'guest': return L('VHF-tale er for kontoer fra 13 år. Lag en konto for å bruke den.', 'VHF talk is for accounts from 13. Make an account to use it.');
      case 'banned': return L('Kontoen kan ikke snakke på VHF. Du kan lytte.', 'The account cannot talk on the VHF. You can listen.');
      case 'muted': return L('Du er dempet' + (R.until ? ' til ' + new Date(R.until).toLocaleString('nb-NO', {day:'numeric', month:'short', hour:'2-digit', minute:'2-digit'}) : '') + '. Du kan lytte.',
                             'You are muted' + (R.until ? ' till ' + new Date(R.until).toLocaleString('en-GB', {day:'numeric', month:'short', hour:'2-digit', minute:'2-digit'}) : '') + '. You can listen.');
      case 'age': return ungMine() ? L('VHF-tale er fra 13 år. Da kan du både lytte og snakke.', 'VHF talk is from 13. Then you can both listen and talk.') : L('Skriv fødselsåret ditt i VHF-panelet for å bruke VHF-tale.', 'Enter your birth year in the VHF panel to use VHF talk.');
      case 'name': return L('Velg et spillernavn i Profil for å snakke, så de andre ser hvem du er.', 'Choose a player name in Profile to talk, so the others see who you are.');
    }
    return null;
  }
  async function yearSend(y, quiet){
    if (R.yearBusy) return; R.yearBusy = true; R.yearErr = null; render();
    try {
      const r = await cloudRpc('vhf_birth_year', {y});
      if (r && r.ok || r && r.why === 'known'){ R.ung = null; keep(); if (R.st === 'gate'){ R.st = 'off'; R.next = 0; tick(); return; } await ticketAgain(); if (R.send && !quiet) say(L('Klart. Hold PTT for å snakke.', 'Done. Hold PTT to talk.'), 3000); }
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
  const chShort = c => c === LAGCH ? 'L' : String(c).padStart(2, '0');   // (the button with two: «L+16»)
  const chIn = c => c === LAGCH ? L('laget', 'the club') : L('kanal ', 'channel ') + chName(c);
  function who(id, quiet){
    const q = typeof PEERS !== 'undefined' ? PEERS.find(e => e.id === id) : null;
    const u = q && q.user ? peerName(q.user) : '', b = q && q.boat ? peerName(q.boat) : '';
    if (u && b) return u + ' · ' + b;
    if (u || b) return u || b;
    const h = R.heard.find(x => x.id === id); if (h && h.n) return h.n;
    const m = mutes().find(x => x.id === id); if (m && m.n) return m.n;
    const k = R.blockList.find(x => x.who === id); if (k && k.user) return k.user;
    return quiet ? null : L('En båt', 'A boat');
  }
  // the short name in a sentence: the player's name, else the boat's
  function nameOf(id){ const w = who(id); return w.split(' · ')[0]; }
  const IC_MUTE = '<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M11 5 6 9H3v6h3l5 4z"/><path d="m16 9 5 6M21 9l-5 6"/></svg>';
  const IC_BLOCK = '<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><circle cx="12" cy="12" r="8.5"/><path d="m6 6 12 12"/></svg>';
  const IC_FLAG = '<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M5 21V4M5 4h11l-2 4 2 4H5"/></svg>';
  // the three on the line, or the four reasons after «report»
  function acts(id, line){
    const n = esc(nameOf(id)), g = R.why === 'guest';
    if (R.act && R.act.id === id) return (line ? '' : '<p class="vhf-whyq">' + L('Rapporter ' + n + ' for:', 'Report ' + n + ' for:') + '</p>') + '<div class="vhf-why" role="group" aria-label="' + L('Rapporter ' + n + ': hvorfor?', 'Report ' + n + ': why?') + '">' +
      REP_WHY.map((w, i) => '<button type="button" class="vhf-a why" data-v="why" data-id="' + id + '" data-i="' + i + '"' + (R.repBusy ? ' disabled' : '') + '>' + esc(L(w[0], w[1])) + '</button>').join('') +
      '<button type="button" class="vhf-a x" data-v="rep" data-id="' + id + '" aria-label="' + L('Avbryt', 'Cancel') + '">✕</button></div>';
    const m = muted(id), b = R.blocks.has(id);
    if (line) return '<span class="vhf-acts"><button type="button" class="vhf-a ic" data-v="mute" data-id="' + id + '" aria-label="' + L('Demp ' + n, 'Mute ' + n) + '" title="' + L('Demp', 'Mute') + '">' + IC_MUTE + '</button>' +
      (g ? '' : '<button type="button" class="vhf-a ic" data-v="block" data-id="' + id + '" aria-label="' + L('Blokker ' + n, 'Block ' + n) + '" title="' + L('Blokker', 'Block') + '">' + IC_BLOCK + '</button>') +
      '<button type="button" class="vhf-a ic" data-v="rep" data-id="' + id + '" aria-label="' + L('Rapporter ' + n, 'Report ' + n) + '" title="' + L('Rapporter', 'Report') + '">' + IC_FLAG + '</button></span>';
    return '<div class="vhf-acts">' + (m ? '<button type="button" class="vhf-a on" data-v="unmute" data-id="' + id + '">' + L('Dempet · opphev', 'Muted · undo') + '</button>'
                                         : '<button type="button" class="vhf-a" data-v="mute" data-id="' + id + '">' + IC_MUTE + L('Demp', 'Mute') + '</button>') +
      (g ? '' : b ? '<button type="button" class="vhf-a on" data-v="unblock" data-id="' + id + '">' + L('Blokkert · opphev', 'Blocked · undo') + '</button>'
                  : '<button type="button" class="vhf-a" data-v="block" data-id="' + id + '">' + IC_BLOCK + L('Blokker', 'Block') + '</button>') +
      '<button type="button" class="vhf-a" data-v="rep" data-id="' + id + '">' + IC_FLAG + L('Rapporter', 'Report') + '</button></div>';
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
    dock.querySelector('#vhfLine').addEventListener('click', e => { const t = e.target.closest('[data-v]'); if (!t) return; if (t.dataset.v === 'svar') swap(); else if (t.dataset.id) act(t.dataset.v, t.dataset.id, t.dataset.i); });
    pnl.addEventListener('click', e => {
      const t = e.target.closest('[data-v]'); if (!t) return; const v = t.dataset.v;
      if (t.dataset.id && act(v, t.dataset.id, t.dataset.i)) return;
      if (v === 'x') panel(false);
      else if (v === 'on'){ R.on = !R.on; keep(); if (!R.on){ close(1000, 0); R.heard = []; R.last = null; R.act = null; } else { R.offUntil = 0; R.noFn = false; R.next = 0; tick(); } }
      else if (v === 'ch'){ const c = +t.dataset.c; if (c === LAGCH && !R.lag) return; if (c === R.dw && dwNow()){ swap(); return; } txStop(); R.ch = c; if (R.dw === c) R.dw = 0; keep(); chan(); }
      else if (v === 'dw'){ const c = +t.dataset.c; if ((c === LAGCH && !R.lag) || c === R.ch) return; R.dw = c; keep(); chan(); }
      else if (v === 'year'){ const inp = pnl.querySelector('#vhfYear'), y = parseInt(inp && inp.value, 10); if (!(y >= 1900 && y <= nowY())){ R.yearErr = L('Skriv året med fire sifre, for eksempel 1990.', 'Write the year with four digits, for example 1990.'); render(); return; } yearSend(y); }
      else if (v === 'reyear'){ R.ung = null; keep(); }   // (an answer under 13 written wrong: the question again)
      render();
    });
    // the volume: heard at once while the slider moves, kept when it stops (the panel is not drawn again under the finger)
    // (while a finger is on the slider the panel is not drawn again: an over starting or ending changes the panel; the kontroll of steg 211)
    pnl.addEventListener('input', e => { if (e.target.id !== 'vhfVol') return; R.vol = Math.max(0, Math.min(100, Math.round(+e.target.value) || 0)); try { VHFA.volume = R.vol; } catch (x){} keep(); volShow(); });
    pnl.addEventListener('pointerdown', e => { if (e.target.id === 'vhfVol') R.volDrag = true; });
    const volUp = () => { if (R.volDrag){ R.volDrag = false; render(); } };
    document.addEventListener('pointerup', volUp, true); document.addEventListener('pointercancel', volUp, true);
    pnl.addEventListener('change', e => { if (e.target.id === 'vhfVol'){ R.volDrag = false; keep(); render(); } });
    pnl.addEventListener('keydown', e => { if (e.key === 'Enter' && e.target.id === 'vhfYear'){ e.preventDefault(); const b = pnl.querySelector('[data-v=year]'); if (b) b.click(); } });
    // a tap outside the panel closes it (not on the radio's own buttons)
    document.addEventListener('pointerdown', e => { if (R.open && pnl && !pnl.contains(e.target) && !dock.contains(e.target)) panel(false); }, true);
  }
  function panel(on){ build(); R.open = !!on; render(); }
  function volShow(){ const o = pnl && pnl.querySelector('#vhfVolV'); if (o) o.textContent = R.vol ? R.vol + ' %' : L('Lyd av', 'Sound off'); if (dock) dock.querySelector('#vhfBtn').classList.toggle('stille', R.on && R.vol === 0); }
  let lastHtml = '';
  function render(){
    if (!vhfOn()) return; build();
    const on = R.on, live = R.st === 'open', now = performance.now();
    // (the radio is hidden in the chart plotter, styles.css body.vplot: an over held when she goes there ends, as a PTT let go would)
    if (R.tx && document.body.classList.contains('vplot')) txStop();
    if (R.rx && now - R.rx.at > 1500) R.rx = null;   // (an over whose end never came)
    const msg = R.msg && now < R.msgUntil ? R.msg : null;
    document.body.classList.toggle('vhf-on', on);
    const btn = dock.querySelector('#vhfBtn'), ptt = dock.querySelector('#vhfPtt'), line = dock.querySelector('#vhfLine');
    const dw = dwNow();
    btn.querySelector('b').textContent = on ? (dw ? chShort(chNow()) + '+' + chShort(dw) : chName(chNow())) : '';
    btn.classList.toggle('chip', on); btn.setAttribute('aria-expanded', R.open ? 'true' : 'false'); volShow();
    btn.setAttribute('aria-label', on ? 'VHF ' + chIn(chNow()) + (dw ? L(', lytter også på ', ', also listening on ') + chIn(dw) : '') + (R.vol === 0 ? L(', lyden er av', ', sound off') : '') : 'VHF');
    const pOn = on && hasVhf() && !!user() && R.st !== 'gate';
    ptt.hidden = !pOn; ptt.classList.toggle('tx', R.tx); ptt.classList.toggle('dim', !live || !R.send);
    // (the line is hidden while the panel is open: the panel says it itself). The one who talks, and eight seconds after, with mute,
    // block and report beside the name (V4); a message or «Sending» in its place
    // (the reasons, once opened, stay till one is chosen or ✕, a minute at most: the kontroll of steg 210 found them gone after 8 s)
    if (R.act && now - R.act.at > 60000) R.act = null;
    const cur = !msg && !R.tx ? (R.rx ? R.rx.id : R.last && (now - R.last.at < LAST_MS || R.act && R.act.id === R.last.id) && !gone(R.last.id) ? R.last.id : null) : null;
    const txt = msg || (R.tx ? L('Sender på ', 'Sending on ') + chName(R.ch) : null);
    line.hidden = !pOn || !(txt || cur) || R.open;
    // with dual-watch the one talking stands with the channel she is on, and when that is the second, «Svar på 16» under (it swaps)
    const curCh = cur ? (R.rx && R.rx.id === cur ? R.rx.ch : R.last && R.last.ch) : null, svar = !!(cur && dw && curCh && curCh !== chNow() && !(R.act && R.act.id === cur));
    const lh = txt ? '<span class="vhf-who">' + esc(txt) + '</span>' : cur ? '<span class="vhf-who">' + (R.act && R.act.id === cur ? esc(L('Rapporter ' + nameOf(cur) + ' for:', 'Report ' + nameOf(cur) + ' for:')) : (dw && curCh ? '<i class="vhf-tag">' + esc(chShort(curCh)) + '</i>' : '') + esc(who(cur))) + '</span>' + acts(cur, true) +
      (svar ? '<button type="button" class="vhf-a svar" data-v="svar">' + esc(L('Svar på ', 'Answer on ') + (curCh === LAGCH ? L('laget', 'the club') : chName(curCh))) + '</button>' : '') : '';
    if (lh !== line.__h){ line.innerHTML = lh; line.__h = lh; }
    line.classList.toggle('svar', svar);
    line.classList.toggle('rx', !!cur && !!R.rx); line.classList.toggle('was', !!cur && !R.rx); line.classList.toggle('tx', !msg && R.tx); line.classList.toggle('acts', !!cur); line.classList.toggle('why', !!(cur && R.act && R.act.id === cur));
    if (!R.open){ pnl.hidden = true; return; }
    pnl.hidden = false;
    // (the line over the PTT is hidden while the panel is open: the relay's answers and the hints stand at the top of the panel)
    const h = [(msg ? '<p class="vhf-msg" role="status">' + esc(msg) + '</p>' : '') + '<div class="vhf-hd"><b>VHF</b><span>' + (on ? L('Kanal ', 'Channel ') + chName(R.ch) + (dw ? ' + ' + chName(dw) : '') : L('Av', 'Off')) + '</span><button type="button" class="vhf-x" data-v="x" aria-label="' + L('Lukk', 'Close') + '">✕</button></div>'];
    if (!hasVhf()) h.push('<p class="vhf-p">' + L('Båten du følger, har ingen VHF. VHF-en kjøpes i utstyrsbutikken, og følger med på alle båter med styrhus.', 'The boat you follow has no VHF. The VHF is bought at the tackle shop, and comes with every boat with a wheelhouse.') + '</p>');
    else if (!user()) h.push('<p class="vhf-p">' + L('Logg inn for å bruke VHF-tale.', 'Sign in to use VHF talk.') + '</p>');
    else {
      h.push('<button type="button" class="vhf-tog' + (on ? ' on' : '') + '" data-v="on" aria-pressed="' + on + '"><span>' + L('VHF-tale', 'VHF talk') + '</span><i>' + (on ? L('På', 'On') : L('Av', 'Off')) + '</i></button>');
      // (what is done with the voice, the year and a report's clip: told where the talk is turned on, GDPR art. 13; the page is Norwegian)
      h.push('<p class="vhf-note">' + L('Talen lagres ikke, bare et kort klipp når noen rapporterer. ', 'The talk is not stored, only a short clip when someone reports. ') + '<a class="vhf-link" href="' + legalHref('personvern', S.lang === 'en') + '#vhf" target="_blank" rel="noopener">' + L('Personvern for VHF-tale', 'Privacy for VHF talk') + '</a></p>');
      if (on){
        // the volume first: the thing turned most (its value is set after the panel is drawn, so a slider being moved is not drawn over)
        h.push('<div class="vhf-vol"><label for="vhfVol">' + L('Volum', 'Volume') + '</label><input id="vhfVol" type="range" min="0" max="100" step="1"><output id="vhfVolV" for="vhfVol"></output></div>');
        h.push('<div class="vhf-chs" role="group" aria-label="' + L('Kanal', 'Channel') + '">' + CHS.concat(R.lag ? [LAGCH] : []).map(c =>
          '<button type="button" class="vhf-ch' + (c === R.ch ? ' on' : '') + (c === LAGCH ? ' lag' : '') + '" data-v="ch" data-c="' + c + '" aria-pressed="' + (c === R.ch) + '">' + chName(c) + '</button>').join('') + '</div>');
        // dual-watch: a second channel heard too (16 first); off, or any but the one she sends on
        if (R.hasDw) h.push('<p class="vhf-lbl" id="vhfDwL">' + L('Lytt også på', 'Also listen on') + '</p><div class="vhf-chs dw" role="group" aria-labelledby="vhfDwL">' + [0].concat(CHS, R.lag ? [LAGCH] : []).filter(c => c !== chNow()).map(c =>
          '<button type="button" class="vhf-ch' + (c === dw ? ' on' : '') + (c === LAGCH ? ' lag' : '') + (c === 0 ? ' av' : '') + '" data-v="dw" data-c="' + c + '" aria-pressed="' + (c === dw) + '">' + (c ? chName(c) : L('Av', 'Off')) + '</button>').join('') + '</div>');
        const st = R.noFn || Date.now() < R.offUntil ? L('VHF-tale er ikke tilgjengelig akkurat nå.', 'VHF talk is not available right now.')
          : live ? (R.rx ? '🔊 ' + (dw ? esc(chName(R.rx.ch)) + ' · ' : '') + esc(who(R.rx.id)) : dw ? L('Lytter på ', 'Listening on ') + chIn(chNow()) + L(' og ', ' and ') + chIn(dw) + (chNow() === 16 || dw === 16 ? L('. 16 går foran.', '. 16 comes first.') : '') : L('Lytter på kanal ', 'Listening on channel ') + chName(R.ch)) : held() ? L('Spillet er åpent på en annen side.', 'The game is open on another page.') : L('Kobler til …', 'Connecting …');
        if (R.st !== 'gate') h.push('<p class="vhf-st">' + st + '</p>');
        const gate = R.st === 'gate';
        if ((live || gate) && !R.send && R.why === 'age' && !ungMine()){
          h.push('<div class="vhf-year"><label for="vhfYear">' + L('Hvilket år er du født? VHF-tale er for 13 år og eldre. Året brukes bare til aldersgrensen.', 'What year were you born? VHF talk is for 13 and older. The year is used only for the age limit.') + '</label>' +
            '<div class="vhf-yr"><input id="vhfYear" type="number" inputmode="numeric" min="1900" max="' + nowY() + '" placeholder="' + L('f.eks. 1990', 'e.g. 1990') + '"' + (R.yearBusy ? ' disabled' : '') + '>' +
            '<button type="button" class="vhf-save" data-v="year"' + (R.yearBusy ? ' disabled' : '') + '>' + L('Lagre', 'Save') + '</button></div>' + (R.yearErr ? '<p class="vhf-err">' + esc(R.yearErr) + '</p>' : '') + '</div>');
        } else if ((live || gate) && !R.send && whyText()) h.push('<p class="vhf-p">' + esc(whyText()) + '</p>' + (R.why === 'age' && ungMine() ? '<button type="button" class="vhf-link" data-v="reyear">' + L('Skrev du feil år?', 'Wrong year?') + '</button>' : ''));
        if (R.micNo) h.push('<p class="vhf-err">' + L('Mikrofonen er ikke tillatt. Slå den på for denne siden i nettleserens innstillinger.', 'The microphone is not allowed. Turn it on for this page in the browser’s settings.') + '</p>');
        h.push('<p class="vhf-note">' + L('Hold PTT-knappen mens du snakker. Kanal 16, 06, 72 og 77 når båter innen 20–30 nautiske mil; lagets kanal når laget langs hele kysten.', 'Hold the PTT button while you talk. Channels 16, 06, 72 and 77 reach boats within 20–30 nautical miles; the club’s channel reaches the club along the whole coast.') +
          (R.hasDw ? L(' Med «Lytt også på» hører du to kanaler, og 16 går foran. Du sender på kanalen øverst; «Svar på» bytter.', ' With «Also listen on» you hear two channels, and 16 comes first. You send on the channel at the top; «Answer on» swaps them.') : '') + '</p>');
        // «Hørt nylig»: the last five who talked, with mute, block and report; then the ones muted or blocked who are not among them
        if (R.heard.length){
          const ago = t => { const m = Math.floor((Date.now() - t) / 60000); return m < 1 ? L('nå', 'now') : m + ' min'; };
          h.push('<h4 class="vhf-h4">' + L('Hørt nylig', 'Heard lately') + '</h4><ul class="vhf-heard">' + R.heard.map(x =>
            '<li><div class="vhf-hn"><b>' + esc(who(x.id)) + '</b><span>' + ago(x.at) + '</span></div>' + acts(x.id, false) + '</li>').join('') + '</ul>');
        }
        const ids = new Set(R.heard.map(x => x.id)), off = mutes().filter(m => !ids.has(m.id)).map(m => [m.id, m.n, 'unmute', L('Dempet · opphev', 'Muted · undo')])
          .concat(R.blockList.filter(b => !ids.has(b.who)).map(b => [b.who, b.user, 'unblock', L('Blokkert · opphev', 'Blocked · undo')]));
        if (off.length) h.push('<details class="vhf-off"><summary>' + L('Dempet og blokkert', 'Muted and blocked') + ' (' + off.length + ')</summary><ul class="vhf-heard">' + off.slice(0, 40).map(o =>
          '<li><div class="vhf-hn"><b>' + esc(o[1] || L('En båt', 'A boat')) + '</b></div><div class="vhf-acts"><button type="button" class="vhf-a on" data-v="' + o[2] + '" data-id="' + esc(o[0]) + '">' + o[3] + '</button></div></li>').join('') + '</ul></details>');
      } else h.push('<p class="vhf-note">' + L('Snakk med andre båter på VHF-en. Slå på, og hold PTT-knappen mens du snakker.', 'Talk with other boats on the VHF. Turn it on, and hold the PTT button while you talk.') + '</p>');
    }
    const html = h.join('');
    // (the year being typed is kept when the panel draws itself again)
    if (html !== lastHtml && !R.volDrag){ const inp = pnl.querySelector('#vhfYear'), val = inp ? inp.value : '', foc = inp && document.activeElement === inp; pnl.innerHTML = html; lastHtml = html;
      const n = pnl.querySelector('#vhfYear'); if (n && val){ n.value = val; } if (n && foc) n.focus(); }
    const vi = pnl.querySelector('#vhfVol'); if (vi && document.activeElement !== vi && +vi.value !== R.vol) vi.value = R.vol; volShow();
  }

  // ---- once a second: open or close, the position, the channel ----
  function tick(){
    if (!vhfOn()) return;
    // (nothing heard is kept longer than 30 minutes: the old frames of one who still talks now and then go too; the kontroll 10.12.2026)
    if (R.heard.length){ const t = Date.now() - HEARD_MS; for (const h of R.heard) while (h.fr.length && h.fr[0].t < t){ const f = h.fr.shift(); if (!f.end) h.ms -= FR_MS; }
      if (R.heard.some(x => x.at < t)) R.heard = R.heard.filter(x => x.at >= t); }
    if (R.st === 'gate'){ const u = user(); if (!want() || Date.now() >= R.next || (u ? u.id : null) !== R.gateU){ R.st = 'off'; R.next = Date.now() + (want() ? 0 : 1000); } }
    if (!want()){ if (R.ws || (R.st !== 'off' && R.st !== 'gate')) close(1000, 1000); else if (R.tx) txStop(); }
    else if (!R.ws && R.st === 'off' && Date.now() >= R.next) open();
    else if (R.st === 'open'){ pos(); chan(); if (R.tx && !VHFA.state.tx && performance.now() - R.txAt > 1500 && VHFA.state.mic){ R.tx = false; say(L('30 sekunder er det lengste. Slipp og trykk igjen.', '30 seconds is the longest. Let go and press again.'), 4000); } }
    render();
  }
  function start(){
    if (!vhfOn() || start.done) return; start.done = true; load(); try { VHFA.volume = R.vol; } catch (e){} build(); render();
    setInterval(tick, 1000);
    document.addEventListener('visibilitychange', () => { if (document.hidden) tick(); });
  }
  if (vhfOn()){ if (document.readyState === 'complete') setTimeout(start, 0); else addEventListener('load', () => setTimeout(start, 0)); }

  // the dashboard's VHF in 3D (view3d/13-instruments.js paintVhf): the channel and TX/RX while the talk is on
  function dash(){ if (!vhfOn() || !R.on) return null; return {ch:R.ch === LAGCH ? 'L' : String(R.ch).padStart(2, '0'), dw:dwNow() ? chShort(dwNow()) : null, tx:R.tx || (typeof VHFA !== 'undefined' && VHFA.state.tx), rx:!!(R.rx && performance.now() - R.rx.at < 1500), live:R.st === 'open'}; }
  return {dash, panel, press, release, tick, render, act, get state(){ return {on:R.on, ch:R.ch, dw:R.dw, vol:R.vol, dwNow:dwNow(), hasDw:R.hasDw, st:R.st, send:R.send, why:R.why, lag:R.lag, tx:R.tx, rx:R.rx ? R.rx.id : null, rxCh:R.rx ? R.rx.ch : null, msg:R.msg && performance.now() < R.msgUntil ? R.msg : null, up:R.up, down:R.down, said:R.said.slice(), open:R.open, ung:ungMine(), noFn:R.noFn,
    heard:R.heard.map(x => ({id:x.id, n:x.n, frames:x.fr.length, ms:x.ms})), muted:mutes().map(m => m.id), blocks:[...R.blocks], dropped:R.dropped, words:R.words, act:R.act ? R.act.id : null}; },
    clip:id => clipOf(R.heard.find(x => x.id === id)), swap,
    // the volume from Innstillinger → Lyd (ui/phone/05-rigg-innst-admin.js): the same as the slider in the panel, kept on the device as it is
    get vol(){ return R.vol; }, set vol(v){ R.vol = Math.max(0, Math.min(100, Math.round(+v) || 0)); try { VHFA.volume = R.vol; } catch (e){} keep(); const vi = pnl && pnl.querySelector('#vhfVol'); if (vi) vi.value = R.vol; volShow(); }};
})();
