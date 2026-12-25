// ===== VHF TALK, THE SOUND (steg 207, VHF1; docs/planer/vhf-tale.md V1) =====
// Push-to-talk between the players over the boat's VHF (Jonas 08.12.2026: «Vi kjører på med fullverdig PTT voice chat over VHF»).
// This file is only the sound in the browser: the microphone while the button is held, the codec, the frames, and the playing of
// what comes in through the sound of a VHF. The relay (V2, tools/server/vhf/) and the radio in the game (V3, ui/10y-vhf.js) come after.
//
// Nothing happens before the talk is used: no microphone, no audio nodes, no encoder, no file fetched. The microphone is asked for at
// the first press of the button (the browsers ask the player once), and is let go 20 s after the last release (MIC_KEEP_MS), so a
// conversation does not ask again and the phone's microphone light is not on for long. Only what is said while the button is held
// is encoded and sent.
//
// The codec: Opus at 8 kHz, 12 kbit/s, 60 ms a frame (WebCodecs AudioEncoder/AudioDecoder: Chrome, Firefox, Safari 26), and where
// the browser has no Opus, IMA ADPCM at 8 kHz in plain JS (32 kbit/s; every browser decodes it, so every frame can be heard by
// everyone; which one a sender uses when its listeners differ is the relay's, V2). 8 kHz is the band of a VHF (300-3000 Hz) and
// enough for speech.
//
// The frame a client sends (the relay, V2, puts the sender's public id, 5 bytes, and the distance, 1 byte 0-255, before it):
//   [0] 0x56 ('V')   [1] codec: 1 Opus, 2 ADPCM   [2-3] the frame's number in the over (uint16 LE)
//   [4] flags: 1 the first frame of an over, 2 the last (it may carry no sound)   [5] the over's number (uint8, so overs are told apart)
//   Opus: [6..] the packet (about 90 bytes)   ADPCM: [6-7] predictor (int16 LE) [8] step index [9..] 240 bytes (two samples a byte)
//
// What is heard: the voice band-passed 300-3000 Hz and softly clipped, as a VHF sounds; a hiss that grows with the distance (0 close,
// 1 at the edge of the range), the voice fading and breaking up near the edge, and the squelch's tail when the over ends.
const VHFA = (() => {
  const SR = 8000, FR = 480, FR_MS = 60, OPUS_BPS = 12000, MIC_KEEP_MS = 20000, LEAD = 0.12, MAXOVER_MS = 30000;
  // cur: the over being sent (its number, its frames' count, its codec and encoder); null when the button is not held
  const ST = {ac:null, mic:null, micP:null, src:null, proc:null, sink:null, chain:null, caps:null, cur:null, want:false, tok:0, over:0,
    acc:new Float32Array(FR), accN:0, rsPos:0, rsLast:0, micT:0, rx:{}, loop:false, loopDist:0, sendTo:null, pressAt:0, dual:false};
  const STATS = {overFrames:0, overBytes:0, frames:0, bytes:0, maxFrame:0, opus:0, adpcm:0, procMs:0, procN:0, pressToFrame:null, pressToPlay:null, played:0, late:0, codec:0};
  const T = {pcm:[], rate:SR, keep:false};   // for the tests (keep on): the last over decoded, at its rate

  // the audio context: the game's own (SND), so a phone plays from one, or one of our own when the game's sound has not started.
  // One that was closed, or that SND gave up (gone, #1735), takes what was built in it along (the chain, the microphone's nodes, the receivers)
  function ctx(){
    if (ST.ac && ST.ac.state !== 'closed' && !ST.ac.gone){ if (ST.ac.state !== 'running') ST.ac.resume().catch(() => {}); return ST.ac; }
    if (ST.ac){ ST.chain = null; micClose(); for (const k in ST.rx) drop(k); }
    ST.ac = (typeof SND !== 'undefined' && SND.ac) || new (window.AudioContext || window.webkitAudioContext)();
    if (ST.ac.state !== 'running') ST.ac.resume().catch(() => {});
    return ST.ac;
  }

  // what the browser has: Opus both ways (asked once)
  async function caps(){
    if (ST.caps) return ST.caps;
    const c = {opusEnc:false, opusDec:false, mic:!!(navigator.mediaDevices && navigator.mediaDevices.getUserMedia)};
    try { c.opusEnc = typeof AudioEncoder !== 'undefined' && (await AudioEncoder.isConfigSupported(opusCfg())).supported; } catch (e){}
    try { c.opusDec = typeof AudioDecoder !== 'undefined' && (await AudioDecoder.isConfigSupported({codec:'opus', sampleRate:SR, numberOfChannels:1})).supported; } catch (e){}
    return (ST.caps = c);
  }
  const opusCfg = () => ({codec:'opus', sampleRate:SR, numberOfChannels:1, bitrate:OPUS_BPS, bitrateMode:'constant', opus:{frameDuration:FR_MS * 1000, application:'voip', complexity:5}});

  // ---- IMA ADPCM (plain JS; the fallback every browser can play) ----
  const IDX = [-1, -1, -1, -1, 2, 4, 6, 8, -1, -1, -1, -1, 2, 4, 6, 8];
  const STEP = [7, 8, 9, 10, 11, 12, 13, 14, 16, 17, 19, 21, 23, 25, 28, 31, 34, 37, 41, 45, 50, 55, 60, 66, 73, 80, 88, 97, 107, 118, 130, 143, 157, 173,
    190, 209, 230, 253, 279, 307, 337, 371, 408, 449, 494, 544, 598, 658, 724, 796, 876, 963, 1060, 1166, 1282, 1411, 1552, 1707, 1878, 2066, 2272, 2499,
    2749, 3024, 3327, 3660, 4026, 4428, 4871, 5358, 5894, 6484, 7132, 7845, 8630, 9493, 10442, 11487, 12635, 13899, 15289, 16818, 18500, 20350, 22385,
    24623, 27086, 29794, 32767];
  // the encoder's state (p, i) is carried from frame to frame in its over; each frame also starts with it, so a lost frame is no harm
  function adpcmEnc(f32, ADP){
    const out = new Uint8Array(3 + FR / 2), dv = new DataView(out.buffer); dv.setInt16(0, ADP.p, true); out[2] = ADP.i;
    let p = ADP.p, i = ADP.i;
    for (let n = 0; n < FR; n++){
      const s = Math.max(-32768, Math.min(32767, Math.round(f32[n] * 32767))); let st = STEP[i], d = s - p, c = 0;
      if (d < 0){ c = 8; d = -d; }
      let dq = st >> 3; if (d >= st){ c |= 4; d -= st; dq += st; } st >>= 1; if (d >= st){ c |= 2; d -= st; dq += st; } st >>= 1; if (d >= st){ c |= 1; dq += st; }
      p = Math.max(-32768, Math.min(32767, c & 8 ? p - dq : p + dq)); i = Math.max(0, Math.min(88, i + IDX[c]));
      if (n & 1) out[3 + (n >> 1)] |= c << 4; else out[3 + (n >> 1)] = c;
    }
    ADP.p = p; ADP.i = i; return out;
  }
  function adpcmDec(b){
    const dv = new DataView(b.buffer, b.byteOffset, b.byteLength); let p = dv.getInt16(0, true), i = Math.min(88, b[2]);
    const n0 = (b.length - 3) * 2, out = new Float32Array(n0);
    for (let n = 0; n < n0; n++){
      const c = n & 1 ? b[3 + (n >> 1)] >> 4 : b[3 + (n >> 1)] & 15, st = STEP[i];
      let dq = st >> 3; if (c & 4) dq += st; if (c & 2) dq += st >> 1; if (c & 1) dq += st >> 2;
      p = Math.max(-32768, Math.min(32767, c & 8 ? p - dq : p + dq)); i = Math.max(0, Math.min(88, i + IDX[c])); out[n] = p / 32768;
    }
    return out;
  }

  // ---- the frames ----
  function frame(ov, codec, flags, payload){
    const b = new Uint8Array(6 + (payload ? payload.length : 0)); b[0] = 0x56; b[1] = codec; b[2] = ov.seq & 255; b[3] = (ov.seq >> 8) & 255; b[4] = flags; b[5] = ov.n;
    if (payload) b.set(payload, 6); ov.seq++; return b;
  }
  function emit(b){
    STATS.frames++; STATS.bytes += b.length; STATS.overFrames++; STATS.overBytes += b.length; STATS.maxFrame = Math.max(STATS.maxFrame, b.length);
    if (b[1] === 1) STATS.opus++; else if (b[1] === 2) STATS.adpcm++;
    if (STATS.pressToFrame == null && ST.pressAt) STATS.pressToFrame = Math.round(performance.now() - ST.pressAt);
    if (ST.sendTo) try { ST.sendTo(b); } catch (e){ console.warn('vhf send', e); }
    if (ST.loop) recv(b, 'self', ST.loopDist);   // the test panel's echo: what is sent is heard back
  }

  // ---- the encoder: Opus where the browser has it both ways, else ADPCM; one per over, so an over still being flushed when the
  // button is pressed again keeps its own number and its own end. While the relay asks for it (V3, {"t":"adpcm","on":true}: someone
  // who hears this sender cannot play Opus), an Opus over sends ADPCM too: the same over's number, one frame of each per 60 ms, their
  // numbers from the same count (so each codec's frames rise in order), the first of each codec flagged as first ----
  function overOpen(pref){
    const ov = {n:ST.over = (ST.over + 1) & 255, seq:0, ts:0, kind:2, enc:null, adp:{p:0, i:0}, first:true, firstA:true};
    if (pref !== 2 && ST.caps.opusEnc && ST.caps.opusDec) try {
      ov.enc = new AudioEncoder({output:ch => { const p = new Uint8Array(ch.byteLength); ch.copyTo(p); emit(frame(ov, 1, ov.first ? 1 : 0, p)); ov.first = false; },
        error:e => { console.warn('vhf opus', e); ov.kind = 2; ov.enc = null; }});   // the rest of the over goes as ADPCM
      ov.enc.configure(opusCfg()); ov.kind = 1;
    } catch (e){ console.warn('vhf opus', e); ov.enc = null; ov.kind = 2; }
    STATS.codec = ov.kind; return ov;
  }
  function encFrame(ov, f32){
    if (ov.kind === 1 && ov.enc && ov.enc.state === 'configured'){
      const ad = new AudioData({format:'f32', sampleRate:SR, numberOfFrames:FR, numberOfChannels:1, timestamp:ov.ts, data:f32}); ov.ts += FR_MS * 1000;
      try { ov.enc.encode(ad); } catch (e){ ov.kind = 2; } ad.close(); if (ov.kind === 1 && !ST.dual) return;
    }
    emit(frame(ov, 2, ov.firstA ? 1 : 0, adpcmEnc(f32, ov.adp))); ov.firstA = false;
  }

  // ---- the microphone: band-limited to the VHF's band, down to 8 kHz, cut in frames of 60 ms while the button is held ----
  // (asked once even when the button is pressed again while the browser asks: the second press waits for the same answer)
  function micOpen(){
    if (ST.mic){ ST.micT = performance.now(); return Promise.resolve(true); }
    return ST.micP || (ST.micP = (async () => {
      try {
        const st = await navigator.mediaDevices.getUserMedia({audio:{echoCancellation:true, noiseSuppression:true, autoGainControl:true, channelCount:1}});
        const ac = ctx(); ST.mic = st; ST.micT = performance.now(); ST.src = ac.createMediaStreamSource(st);
        const hp = ac.createBiquadFilter(), lp1 = ac.createBiquadFilter(), lp2 = ac.createBiquadFilter();
        hp.type = 'highpass'; hp.frequency.value = 300; lp1.type = lp2.type = 'lowpass'; lp1.frequency.value = lp2.frequency.value = 3200; lp1.Q.value = lp2.Q.value = 0.6;
        // (a ScriptProcessor, not an AudioWorklet: a worklet's module would need a script the page's policy does not let in; this runs
        // everywhere, and only while the microphone is open. 4096 samples, 85 ms at 48 kHz: a block the page has not taken before the next
        // is full is written over, and at 1024 (21 ms) the 3D view's own frames tore the voice, #1746)
        ST.proc = ac.createScriptProcessor(4096, 1, 1); ST.sink = ac.createGain(); ST.sink.gain.value = 0;
        ST.src.connect(hp); hp.connect(lp1); lp1.connect(lp2); lp2.connect(ST.proc); ST.proc.connect(ST.sink); ST.sink.connect(ac.destination);
        ST.proc.onaudioprocess = ev => { if (!ST.cur) return; const t0 = performance.now(); take(ev.inputBuffer.getChannelData(0), ac.sampleRate); STATS.procMs += performance.now() - t0; STATS.procN++; };
        return true;
      } finally { ST.micP = null; }
    })());
  }
  function micClose(){
    if (!ST.mic) return;
    try { ST.proc.onaudioprocess = null; ST.src.disconnect(); ST.proc.disconnect(); ST.sink.disconnect(); } catch (e){}
    ST.mic.getTracks().forEach(t => t.stop()); ST.mic = ST.src = ST.proc = ST.sink = null;
  }
  // linear resampling to 8 kHz (after the low-pass at 3.2 kHz, which keeps out what would fold back)
  function take(x, rate){
    const step = rate / SR; let pos = ST.rsPos, last = ST.rsLast;
    while (pos < x.length){
      const i = Math.floor(pos), f = pos - i, a = i === 0 ? last : x[i - 1], b = x[i];
      // (pos counts from one sample before this block: index 0 is the last sample of the block before)
      ST.acc[ST.accN++] = a + (b - a) * f;
      if (ST.accN === FR){ encFrame(ST.cur, ST.acc.slice()); ST.accN = 0; }
      pos += step;
    }
    ST.rsPos = pos - x.length; ST.rsLast = x[x.length - 1];
  }

  // the button: pressed, the over starts (the microphone is asked for the first time); released, the rest is sent and the over ends.
  // Gives true when an over started (pressed) or ended (released); false when the microphone was refused or the button was let go first
  let releaseT = null;
  async function ptt(on, pref){
    ST.want = !!on;
    if (on){
      if (ST.cur) return true;
      const tok = ++ST.tok; ST.pressAt = performance.now(); STATS.overFrames = STATS.overBytes = 0; STATS.pressToFrame = null; STATS.pressToPlay = null;
      ctx();   // (and resumed, when the phone stopped it)
      // (a microphone refused, by the player or the browser's settings, is no fault: a note in words, which the error trap leaves out
      // (klynge:806cc138, iOS); the radio says how it is turned on. A microphone that fails otherwise is still caught)
      try { await micOpen(); } catch (e){ if (e && e.name === 'NotAllowedError') console.warn('vhf mic refused'); else console.warn('vhf mic', e); return false; }
      await caps();
      if (!ST.want || tok !== ST.tok || ST.cur) return false;   // let go (or pressed again) while the microphone was asked for: no over from this press
      const ov = ST.cur = overOpen(pref); ST.accN = 0; clearTimeout(releaseT);
      ov.maxT = setTimeout(() => { if (ST.cur === ov) ptt(false); }, MAXOVER_MS);   // an over is at most 30 s, as a VHF's
      return true;
    }
    const ov = ST.cur; if (!ov) return false;
    ST.cur = null; clearTimeout(ov.maxT);
    if (ST.accN > 0){ ST.acc.fill(0, ST.accN); encFrame(ov, ST.acc.slice()); ST.accN = 0; }   // the last part frame, filled with silence
    if (ov.enc){ try { await ov.enc.flush(); } catch (e){} try { ov.enc.close(); } catch (e){} }
    emit(frame(ov, ov.kind, 2, null));   // the end of the over: the listeners' squelch closes
    ST.micT = performance.now(); clearTimeout(releaseT); releaseT = setTimeout(() => { if (!ST.cur && performance.now() - ST.micT >= MIC_KEEP_MS - 50) micClose(); }, MIC_KEEP_MS);
    return true;
  }
  // a page that is hidden or left sends nothing and lets the microphone go (the release may never come)
  const away = () => { if (ST.cur) ptt(false); micClose(); };
  document.addEventListener('visibilitychange', () => { if (document.hidden) away(); });
  addEventListener('pagehide', away);

  // ---- what is heard: the VHF's sound, built once in a context (also an OfflineAudioContext, for the tests) ----
  function chainIn(c){
    const out = c.createGain(), vol = c.createGain(), hp = c.createBiquadFilter(), lp = c.createBiquadFilter(), lp2 = c.createBiquadFilter(), sh = c.createWaveShaper(), sig = c.createGain(), inG = c.createGain();
    hp.type = 'highpass'; hp.frequency.value = 300; hp.Q.value = 0.7; lp.type = lp2.type = 'lowpass'; lp.frequency.value = lp2.frequency.value = 3000; lp.Q.value = lp2.Q.value = 0.7;
    const k = new Float32Array(1024); for (let i = 0; i < 1024; i++){ const x = i / 511.5 - 1; k[i] = Math.tanh(2.2 * x) / Math.tanh(2.2); } sh.curve = k;
    inG.gain.value = 1.4; inG.connect(hp); hp.connect(lp); lp.connect(lp2); lp2.connect(sh); sh.connect(sig); sig.connect(out);
    // the hiss: white noise in the band, louder with the distance, and as the squelch's tail
    const n = Math.floor(c.sampleRate * 2), nb = c.createBuffer(1, n, c.sampleRate), d = nb.getChannelData(0); for (let i = 0; i < n; i++) d[i] = Math.random() * 2 - 1;
    const ns = c.createBufferSource(); ns.buffer = nb; ns.loop = true; const nbp = c.createBiquadFilter(); nbp.type = 'bandpass'; nbp.frequency.value = 1800; nbp.Q.value = 0.5;
    const nG = c.createGain(); nG.gain.value = 0; ns.connect(nbp); nbp.connect(nG); nG.connect(out); ns.start();
    out.connect(vol); vol.gain.value = volGain(); vol.connect(c.destination);
    return {c, inG, sig, nG, vol};
  }
  const chain = () => ST.chain || (ST.chain = chainIn(ctx()));
  // the volume (steg 211; Jonas 10.12.2026, «Vi trenger også volumbryter»): 0-100 from the radio's panel, 70 the loudness it always
  // had (0.9), 100 louder (1.4: the loudest peaks may clip, as a real VHF turned up), 0 silent; a curve, so the steps sound even
  let volPct = 70;
  const volGain = () => volPct <= 0 ? 0 : 0.9 * Math.pow(volPct / 70, 1.25);
  function volSet(v){ volPct = Math.max(0, Math.min(100, Math.round(+v) || 0)); if (ST.chain) ST.chain.vol.gain.setTargetAtTime(volGain(), ST.chain.c.currentTime, 0.03); }
  // the distance (0-1) on the chain at a time: the hiss up, the voice down a little, and near the edge it fades in and out
  function setDist(ch, d, t){
    d = Math.max(0, Math.min(1, d || 0));
    const fl = d > 0.6 ? 1 - Math.random() * (d - 0.6) * 1.6 : 1;
    ch.nG.gain.setTargetAtTime(0.015 + 0.32 * d * d, t, 0.02); ch.sig.gain.setTargetAtTime((1 - 0.45 * d * d) * fl, t, 0.03);
  }
  function squelch(ch, t){ ch.nG.gain.cancelScheduledValues(t); ch.nG.gain.setValueAtTime(0.3, t); ch.nG.gain.setTargetAtTime(0, t + 0.14, 0.02); ch.sig.gain.setTargetAtTime(1, t + 0.2, 0.05); }

  // the decoded sound (8 kHz from ADPCM; Opus decoders give 48 kHz) to the context's rate (linear; the band-pass after takes the steps away)
  function up(f32, from, rate){
    const k = rate / from, n = Math.round(f32.length * k), o = new Float32Array(n);
    for (let i = 0; i < n; i++){ const p = i / k, j = Math.floor(p), f = p - j; o[i] = (f32[j] || 0) + ((f32[j + 1] == null ? f32[j] || 0 : f32[j + 1]) - (f32[j] || 0)) * f; }
    return o;
  }

  // a frame that came in: from whom (the relay's id), and the distance 0-1. Played in order, LEAD seconds behind, per sender. A frame
  // of an older over, or one older than the last played, is dropped; an over whose sender went quiet long ago may start at any number
  function drop(key){ const r = ST.rx[key]; if (!r) return; r.gone = true; r.nextT = 0; clearTimeout(r.idle); if (r.dec) try { r.dec.close(); } catch (e){} delete ST.rx[key]; }
  function recv(b, from, dist){
    if (!(b instanceof Uint8Array) || b.length < 6 || b[0] !== 0x56) return;
    const codec = b[1], flags = b[4], over = b[5], seq = b[2] | (b[3] << 8), key = String(from);
    let r = ST.rx[key];
    if (r && r.over !== over){
      const ahead = (over - r.over) & 255;
      if ((ahead === 0 || ahead > 127) && !(r.done && performance.now() - r.at > 5000)) return;   // a late frame of an over before
      drop(key); r = null;
    }
    // more of an over after its end: the relay ended it for her alone (16 broke in) and she hears the rest now; a fresh start, with a
    // fresh decoder (the old one is closed after the end)
    if (r && r.done && !(flags & 2)){ drop(key); r = null; }
    if (!r){ r = ST.rx[key] = {over, seq:0, nextT:0, dec:null, bad:false, dist, pcm:[], ts:0, at:performance.now(), done:false}; if (T.keep) T.pcm = r.pcm; }
    if (seq < r.seq) return;   // (over a WebSocket they come in order; this is for what does not)
    r.seq = seq + 1; r.dist = dist; r.at = performance.now();
    // near the edge of the range the over breaks up: a frame now and then is lost
    if (dist > 0.85 && Math.random() < (dist - 0.85) * 3 && !(flags & 2)) return;
    if (flags & 2){ const end = () => { clearTimeout(r.idle); if (r.done) return; r.done = true; const ac = ctx(); squelch(chain(), Math.max(ac.currentTime, r.nextT)); };
      if (r.dec && !r.bad){ const dc = r.dec; dc.flush().catch(() => {}).then(() => { end(); try { dc.close(); } catch (e){} }); } else end(); return; }
    const p = b.subarray(6);
    if (codec === 2) play(r, adpcmDec(p), SR);
    else if (codec === 1 && !r.bad){
      // (a browser without Opus cannot play this frame: the relay sends it ADPCM, V2)
      try {
        if (!r.dec){ r.dec = new AudioDecoder({output:ad => { const f = new Float32Array(ad.numberOfFrames); ad.copyTo(f, {planeIndex:0, format:'f32-planar'}); const sr = ad.sampleRate; ad.close(); play(r, f, sr); },
          error:e => { r.bad = true; console.warn('vhf opus dec', e); }});
          r.dec.configure({codec:'opus', sampleRate:SR, numberOfChannels:1}); }
        r.dec.decode(new EncodedAudioChunk({type:'key', timestamp:r.ts, data:p})); r.ts += FR_MS * 1000;
      } catch (e){ r.bad = true; console.warn('vhf opus dec', e); }
    }
  }
  function play(r, f32, rate){
    if (r.gone) return;   // (an over dropped while its decoder still gave sound)
    const ac = ctx(), ch = chain(), now = ac.currentTime; if (T.keep && T.pcm === r.pcm){ r.pcm.push(f32); T.rate = rate; }
    if (r.nextT < now){ if (r.nextT) STATS.late++; r.nextT = now + LEAD; }
    const u = up(f32, rate, ac.sampleRate), buf = ac.createBuffer(1, u.length, ac.sampleRate); buf.getChannelData(0).set(u);
    const s = ac.createBufferSource(); s.buffer = buf; s.connect(ch.inG); s.start(r.nextT); setDist(ch, r.dist, r.nextT);
    // (from the press to the sound out of the speaker: what is scheduled, and the output's own latency where the browser tells it)
    if (STATS.pressToPlay == null && ST.pressAt && r === ST.rx.self) STATS.pressToPlay = Math.round(performance.now() - ST.pressAt + (r.nextT - now + (ac.outputLatency || ac.baseLatency || 0)) * 1000);
    r.nextT += buf.duration; STATS.played++;
    // an over whose end never came (the line fell): the squelch closes 400 ms after the last frame played
    clearTimeout(r.idle); r.idle = setTimeout(() => { if (!r.done){ r.done = true; squelch(chain(), Math.max(ac.currentTime, r.nextT)); } }, (r.nextT - now) * 1000 + 400);
  }

  // ---- the test panel (#vhfekko only; the players have the radio, ui/10y-vhf.js) ----
  function panel(){
    if (document.getElementById('vhfTest')) return;
    const el = document.createElement('div'); el.id = 'vhfTest';
    el.style.cssText = 'position:fixed;right:12px;bottom:12px;z-index:9999;background:#0b2233;color:#e8f2f8;padding:12px;border-radius:12px;font:14px system-ui;width:240px;box-shadow:0 4px 18px #0008';
    el.innerHTML = '<b>VHF-test (ekko)</b><label style="display:block;margin:8px 0">Avstand <input id="vhfD" type="range" min="0" max="100" value="0" style="width:100%"></label>' +
      '<label style="display:block;margin:4px 0">Kodek <select id="vhfC"><option value="0">Auto</option><option value="2">ADPCM</option></select></label>' +
      '<button id="vhfEkPtt" style="width:100%;min-height:72px;font:600 18px system-ui;border-radius:12px;border:0;background:#c43;color:#fff;touch-action:none">Hold for å snakke</button>' +
      '<pre id="vhfS" style="font:11px ui-monospace,monospace;white-space:pre-wrap;margin:8px 0 0"></pre>';
    document.body.appendChild(el); ST.loop = true;
    const btn = el.querySelector('#vhfEkPtt'), dd = el.querySelector('#vhfD'), cc = el.querySelector('#vhfC');
    dd.oninput = () => { ST.loopDist = dd.value / 100; };
    const down = e => { e.preventDefault(); btn.setPointerCapture && e.pointerId != null && btn.setPointerCapture(e.pointerId); btn.style.background = '#2a7';
      ptt(true, +cc.value).then(ok => { if (!ok && !ST.mic){ btn.style.background = '#c43'; btn.textContent = 'Fikk ikke mikrofonen'; } }); };
    const upF = e => { e.preventDefault(); btn.style.background = '#c43'; ptt(false); };
    btn.addEventListener('pointerdown', down); btn.addEventListener('pointerup', upF); btn.addEventListener('pointercancel', upF);
    setInterval(() => { const s = el.querySelector('#vhfS'); s.textContent = JSON.stringify(stats(), null, 0).replace(/,/g, ', '); }, 500);
  }
  function stats(){ return Object.assign({}, STATS, {kbps:STATS.overFrames ? +(STATS.overBytes * 8 / (STATS.overFrames * FR_MS)).toFixed(1) : 0, procMsPerFrame:STATS.procN ? +(STATS.procMs / STATS.procN).toFixed(3) : 0, mic:!!ST.mic}); }

  // (#vhfekko since V3; the radio in the game, ui/10y-vhf.js, is out for everyone since 10.12.2026. Its PTT is #vhfPtt, so this panel's is #vhfEkPtt)
  if (/[#,]vhfekko(?=[,#]|$)/.test(location.hash || '')) addEventListener('load', panel);

  return {ptt, recv, caps, panel, stats, micClose,
    get state(){ return {ac:!!ST.ac, mic:!!ST.mic, chain:!!ST.chain, tx:!!ST.cur}; },
    set volume(v){ volSet(v); }, get volume(){ return volPct; }, get gain(){ return ST.chain ? ST.chain.vol.gain.value : volGain(); },
    set sendTo(f){ ST.sendTo = f; }, set adpcm(v){ ST.dual = !!v; }, get adpcm(){ return ST.dual; }, set loop(v){ ST.loop = !!v; }, set loopDist(v){ ST.loopDist = v; },
    // for the tests: a codec round trip on a sine, and the chain rendered offline
    test:{T, rx:key => { const r = ST.rx[String(key)]; return r ? {over:r.over, seq:r.seq, done:r.done, bad:r.bad} : null; }, adpcmEnc:f => adpcmEnc(f, {p:0, i:0}), adpcmDec, chainIn, setDist, frameBytes:FR, SR, opusCfg}};
})();
