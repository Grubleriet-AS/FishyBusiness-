// ===== SOUND (the user's wish 03.10.2026) =====
// Made in the browser with Web Audio, nothing recorded: it starts at the first touch (the browsers allow no sound before one) and
// follows what the boat does and where she is, every 100 ms:
//   engine   two oscillators at the firing rate from the speed (an outboard revs high; a diesel low, with the chug of its strokes),
//            through a low-pass that opens with the load; idling when she lies still at sea, off in port, adrift or aground
//   sea      a soft hiss of the sea round you, the wash along the hull (louder and brighter with speed), small waves lapping now and
//            then, and slaps on the hull in a sea
//   weather  the wind in band-passed noise that wanders with the gusts; rain (snow falls silently: its hiss was a white noise, Jonas 05.10.2026)
//   gulls    a cry now and then round the boat, often while the catch is gutted
//   harbour  while the catch is landed the crane's whine and the forklift's reversing beeps; the pump while she is fuelled; the ice
//            chute's rumble when ice comes aboard
//   fishing  the hauler's hydraulic whine while gear is hauled; the jigging reel now and then while fishing
//   music    quiet ambient chords and a bell now and then, made as it plays (below; its own volume, S.settings.music)
//   signals  the whistle's short and long blasts and the bell of the rules of the road (Ø11.2): the fog signals of the vessels within
//            hearing and your own, the manoeuvring signals, the five short in doubt, and the horn's signals from the dock (SJV.sig)
// The volume and on or off are in the phone's settings (S.settings.vol, 0 to 1; S.settings.sound false is off). Under it each group of
// sounds has its own share (Magnus 13.12.2026, his own feedback: «separate audio sliders for more of the game's sounds»): a bus per group
// between the sounds and the master (SNDMIX), its share in S.settings.mix (0 to 1, 1 when not set).
// Where you hear it from (the user's wish 03.10.2026): in 3D the ear is the camera (G3.ear), and what has a place (your boat's engine,
// wash, hauler, reel and slaps, the gulls round her, the plant's crane, forklift and ice chute, the pump, the three nearest boats of
// the fleet; G3.sndSrc) is fainter with the distance, (ref / d)^0.9 from ref metres out, duller (a lower low-pass) and to the left or
// right as it lies from the camera. The wind, the rain and the sea round you are where the camera is, fading as it rises (gone well up
// in the air, where only the music is left). The bridge watch alarm is never under
// half. In the 2D chart the ear is aboard, as before.
const SNDMIX = ['eng', 'nat', 'work', 'npc', 'sig'];   // your engine; the sea, the weather, the gulls and the naust; the work aboard and in the harbour; the other boats (their engines and whistles) and the aircraft; your own signals and the alarms
const SNDREF = {eng:12, wash:10, haul:5, reel:4, slap:8, gull:12, crane:18, beep:20, chute:15, pump:6, alarm:8, npc:12, npcBig:30, air:350, kirke:260, jul:600};
const SND = (() => {
  let ac = null, master = null, BUS = null, LP = null, RB = null, dest = null, roomOn = false, roomO = {}, L = null, started = false, lastIce = null, craneT = 0, beepT = 0, alarmT = 0, warnT = 0, EAR = null, semiT = 0, tickAt = 0, tickGap = 0, kirkeT = 0, kirkeN = 0, julT = 0, julN = 0;
  const FIRES = [];   // the semi-diesel's firings ahead, as performance.now() times (the 3D view puffs black smoke at each)
  const LV = {};   // the levels set at the last tick (for the tests)
  const vol = () => S.settings.sound === false ? 0 : (S.settings.vol == null ? 0.6 : S.settings.vol);
  const mixV = k => { const v = S.settings.mix ? +S.settings.mix[k] : NaN; return Number.isFinite(v) ? clamp(v, 0, 1) : 1; };
  function noise(sec, pink){
    const n = Math.floor(ac.sampleRate * sec), b = ac.createBuffer(1, n, ac.sampleRate), d = b.getChannelData(0); let b0 = 0, b1 = 0, b2 = 0;
    for (let i = 0; i < n; i++){ const w = Math.random() * 2 - 1; if (pink){ b0 = 0.99765 * b0 + w * 0.099046; b1 = 0.963 * b1 + w * 0.2965164; b2 = 0.57 * b2 + w * 1.0526913; d[i] = (b0 + b1 + b2 + w * 0.1848) * 0.2; } else d[i] = w; }
    return b;
  }
  const loop = buf => { const s = ac.createBufferSource(); s.buffer = buf; s.loop = true; s.start(); return s; };
  const gain = (v, to) => { const g = ac.createGain(); g.gain.value = v; if (to) g.connect(to); return g; };
  const filt = (type, f, q) => { const x = ac.createBiquadFilter(); x.type = type; x.frequency.value = f; if (q) x.Q.value = q; return x; };
  const osc = (type, f) => { const o = ac.createOscillator(); o.type = type; o.frequency.value = f; o.start(); return o; };
  // a gain that reaches its group's bus through a stereo panner (left -1 to right 1), for what has a place
  const pgain = grp => { const g = gain(0), p = ac.createStereoPanner ? ac.createStereoPanner() : null, to = BUS[grp]; if (p){ g.connect(p); p.connect(to); } else g.connect(to); return {g, p}; };
  let PINK, WHITE;
  function build(){
    ac = new (window.AudioContext || window.webkitAudioContext)(); LP = filt('lowpass', 22000, 0.5); LP.connect(ac.destination); master = gain(0, LP); BUS = {}; for (const k of SNDMIX) BUS[k] = gain(mixV(k), master); RB = gain(0, ac.destination); PINK = noise(3, true); WHITE = noise(2, false); L = {};
    // the engine: a saw at the firing rate and a square an octave down, a ripple at the rate of the revolutions, through a low-pass
    { const {g, p} = pgain('eng'), f = filt('lowpass', 400, 2.5), am = gain(0.7, f), o1 = osc('sawtooth', 60), o2 = osc('square', 30), g2 = gain(0.35, am), lfo = osc('sine', 12), lg = gain(0.3);
      f.connect(g); o1.connect(am); o2.connect(g2); lfo.connect(lg); lg.connect(am.gain); L.eng = {g, p, f, o1, o2, lfo, lg}; }
    // the three nearest boats of the fleet: a diesel each, low and dull
    for (let k = 0; k < 3; k++){ const {g, p} = pgain('npc'), f = filt('lowpass', 260, 1.5), o1 = osc('sawtooth', 32), o2 = osc('square', 16), g2 = gain(0.4, f); o1.connect(f); o2.connect(g2); f.connect(g); L['npc' + k] = {g, p, f, o1, o2}; }
    // the nearest aircraft: pink noise through a low-pass with the propellers' hum, chopped at the blade rate for a helicopter
    { const {g, p} = pgain('npc'), f = filt('lowpass', 600, 0.8), am = gain(0.6, f), o = osc('sawtooth', 82), og = gain(0.12, f), lfo = osc('sine', 0.3), lg = gain(0.05);
      loop(PINK).connect(am); o.connect(og); lfo.connect(lg); lg.connect(am.gain); f.connect(g); L.air = {g, p, f, o, lfo, lg}; }
    // inside Father's naust (room(), below): the stove's low fire and the rain on the roof, on a bus of their own that the outdoors' low-pass does not take
    { const g = gain(0, RB), f = filt('lowpass', 380, 0.7); loop(PINK).connect(f); f.connect(g); L.fire = {g, f}; }
    { const g = gain(0, RB), f = filt('highpass', 1400, 0.5); loop(WHITE).connect(f); f.connect(g); L.roofrain = {g, f}; }
    // the wash and the sea round her
    // (a soft hiss through a band-pass, not the low rumble it was: Jonas 05.10.2026, «Jeg vil ikke at havet skal rumle så masse, heller
    // litt bølgeskvulp bare»; the lapping is single waves, below)
    { const g = gain(0, BUS.nat), f = filt('bandpass', 900, 0.7); loop(PINK).connect(f); f.connect(g); L.sea = {g, f}; }
    // the wind
    { const g = gain(0, BUS.nat), f = filt('bandpass', 700, 0.9); loop(PINK).connect(f); f.connect(g); L.wind = {g, f}; }
    // rain
    { const g = gain(0, BUS.nat), f = filt('highpass', 2500, 0.5); loop(WHITE).connect(f); f.connect(g); L.rain = {g, f}; }
    // the hydraulics (the hauler), the crane's motor and the fuel pump: hums through band-passes
    for (const [k, type, fr, bp, q] of [['haul', 'sawtooth', 165, 520, 3], ['crane', 'sawtooth', 118, 380, 2], ['pump', 'triangle', 50, 120, 1.5], ['reel', 'sawtooth', 340, 900, 4]]){
      const {g, p} = pgain('work'), f = filt('bandpass', bp, q), o = osc(type, fr), wob = osc('sine', k === 'reel' ? 13 : 0.7), wg = gain(fr * 0.02); wob.connect(wg); wg.connect(o.frequency); o.connect(f); f.connect(g); L[k] = {g, p, o};
    }
  }
  // (a value that is not finite, from an ear gone NaN, is skipped: setTargetAtTime throws on it; backlog 10.1, fixed in Ø11.2)
  const set = (k, v, tc) => { LV[k] = v; if (Number.isFinite(v)) L[k].g.gain.setTargetAtTime(v, ac.currentTime, tc || 0.25); };
  // where a sound at q ([x, y, z] m) is heard from the ear: {g (0-1), pan (-1 left to 1 right), lp (the low-pass's share), d}
  function at(q, ref){
    const e = EAR; if (!e || !q) return {g:1, pan:0, lp:1, d:0};
    const dx = q[0] - e.x, dy = q[1] - e.y, dz = q[2] - e.z, dh = Math.hypot(dx, dz), d = Math.hypot(dh, dy), fl = Math.hypot(e.fx, e.fz) || 1;
    const side = dh > 0.01 ? (dx * -e.fz / fl + dz * e.fx / fl) / dh : 0;
    return {g:Math.min(1, Math.pow(ref / Math.max(ref, d), 0.9)), pan:clamp(side * 0.85 * clamp(dh / 4, 0, 1), -0.85, 0.85), lp:clamp(1.15 - 0.25 * Math.log10(Math.max(d, 1)), 0.35, 1), d};
  }
  const place = (k, a) => { const P = L[k].p; LV[k + 'Pan'] = a.pan; if (P && Number.isFinite(a.pan)) P.pan.setTargetAtTime(a.pan, ac.currentTime, 0.1); };
  // a one-shot's own panner (the gull, the slap, the beeps, the chute, the alarm)
  const oneOut = (pan, grp) => { const out = dest || BUS[grp] || master; if (!pan || !ac.createStereoPanner) return out; const p = ac.createStereoPanner(); p.pan.value = pan; p.connect(out); return p; };
  // Christmas (steg 277; core/05c-air.js JULA): the nearest church's two bells, swung in turn, on Christmas Eve at five, and the small
  // bells on the reins as the sleigh goes by (the places from the 3D view: JULA.snd)
  function strike(f, parts, peak, t, pan){
    for (const [k, a, len] of parts){ const o = ac.createOscillator(), g = gain(0, oneOut(pan, 'nat')); o.type = 'sine'; o.frequency.value = f * k; o.connect(g);
      g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(Math.max(0.0002, peak * a), t + 0.006); g.gain.exponentialRampToValueAtTime(0.0001, t + len); o.start(t); o.stop(t + len + 0.05); }
  }
  const KIRKE = [[0.5, 0.5, 5.5], [1, 0.7, 4], [1.19, 0.5, 3], [1.5, 0.22, 2], [2, 0.6, 2.2], [2.66, 0.2, 1.1], [3.01, 0.14, 0.8]], BJELLE = [[1, 1, 0.16], [1.52, 0.5, 0.1], [2.24, 0.3, 0.07]];
  function julaSounds(SRC, now){
    LV.kirke = LV.jul = 0;
    if (SRC.kirke){ const a = at(SRC.kirke, SNDREF.kirke); LV.kirke = a.g; if (now > kirkeT - 0.15){ const t = Math.max(now + 0.02, kirkeT); strike(kirkeN++ % 2 ? 349 : 294, KIRKE, 0.09 * a.g, t, a.pan); kirkeT = t + 1.55 + Math.random() * 0.1; } }
    if (SRC.jul){ const a = at(SRC.jul, SNDREF.jul); LV.jul = a.g; if (julT < now) julT = now + 0.02;
      while (a.g > 0.05 && julT < now + 0.25){ strike(2500 + 1400 * Math.random(), BJELLE, 0.045 * a.g * (julN++ % 4 ? 0.55 : 1), julT, a.pan); julT += 0.115 + Math.random() * 0.02; } }
  }
  // a burst of noise through a filter, with an attack and a decay (a slap, the chute)
  function burst(type, f, q, peak, dur, att, pan, grp){
    const s = ac.createBufferSource(); s.buffer = PINK; const x = filt(type, f, q), g = gain(0, oneOut(pan, grp)), t = ac.currentTime;
    s.connect(x); x.connect(g); g.gain.linearRampToValueAtTime(peak, t + (att || 0.01)); g.gain.exponentialRampToValueAtTime(0.0005, t + dur);
    s.start(t, Math.random() * 2); s.stop(t + dur + 0.05);
  }
  // ---------- inside Father's naust (Jonas 09.10.2026: «Kjør på med lyd i naustet»; ui/09c-naust3d.js) ----------
  // The sea, the wind and the boats are what they were but through a wall: the outdoors' low-pass closes to 1.2 kHz and they sink under the
  // room's own sounds. The stove (when it is set up) is a low fire with crackles and now and then a louder pop; the roof drips where it leaks
  // (before the roof is made tight) and in the rain the roof drums, louder and brighter where it leaks; the timbers creak now and then.
  function room(on, o){ roomOn = !!on; roomO = o || {}; }
  function roomTick(){
    const now = ac.currentTime, v = vol(), up = roomOn && v > 0;
    LP.frequency.setTargetAtTime(roomOn ? 1200 : 22000, now, 0.35); RB.gain.setTargetAtTime(up ? v * 0.9 * mixV('nat') : 0, now, 0.3); LV.room = up ? 1 : 0;
    if (!up){ L.fire.g.gain.setTargetAtTime(0, now, 0.3); L.roofrain.g.gain.setTargetAtTime(0, now, 0.3); return; }
    const ovn = !!roomO.ovn, tak = !!roomO.tak, rain = precipAt(S.t / 60), wet = rain > 0.15 && airTemp(S.t / 60) >= 1 ? rain - 0.15 : 0;
    L.fire.g.gain.setTargetAtTime(ovn ? 0.05 * (0.75 + 0.5 * Math.random()) : 0, now, 0.15); LV.fire = ovn ? 1 : 0;
    L.roofrain.g.gain.setTargetAtTime(wet ? (tak ? 0.05 : 0.11) * wet * 1.5 : 0, now, 0.8); L.roofrain.f.frequency.setTargetAtTime(tak ? 1100 : 1900, now, 0.8); LV.roofrain = wet ? (tak ? 1 : 2) : 0;
    dest = RB;
    try {
      if (ovn){ const n = (Math.random() < 0.75 ? 1 : 0) + (Math.random() < 0.3 ? 1 : 0);
        for (let i = 0; i < n; i++){ const pop = Math.random() < 0.1; burst('highpass', 1500 + Math.random() * 3500, 0.7, (pop ? 0.13 : 0.02 + Math.random() * 0.05) * (0.7 + 0.6 * Math.random()), pop ? 0.05 : 0.012 + Math.random() * 0.02, 0.002, (Math.random() - 0.5) * 0.5); }
        if (Math.random() < 0.03) burst('bandpass', 700, 1.2, 0.05, 0.18, 0.01, (Math.random() - 0.5) * 0.4); }   // a log settling
      if (!tak && Math.random() < (wet ? 0.12 : 0.035)) drip((Math.random() - 0.5) * 1.2);
      if (Math.random() < 0.006){ const t = now, o = osc('sawtooth', 78 + Math.random() * 30), f = filt('bandpass', 170, 4), g = gain(0, RB);
        o.connect(f); f.connect(g); o.frequency.exponentialRampToValueAtTime(52, t + 0.7); g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(0.05, t + 0.12); g.gain.exponentialRampToValueAtTime(0.0005, t + 0.7); o.stop(t + 0.8); }
    } finally { dest = null; }
  }
  // a drop falling on the floor: a short falling sine and a tick of noise
  function drip(pan){
    const t = ac.currentTime, o = osc('sine', 1500 + Math.random() * 700), g = gain(0, oneOut(pan));
    o.connect(g); o.frequency.exponentialRampToValueAtTime(600, t + 0.07); g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(0.05, t + 0.004); g.gain.exponentialRampToValueAtTime(0.0005, t + 0.12); o.stop(t + 0.15);
    burst('bandpass', 2600, 1.5, 0.012, 0.03, 0.001, pan);
  }
  // a gull's cry: a falling, then rising and falling squeal, two or three calls
  function gull(near, pan){
    const t0 = ac.currentTime, n = 1 + Math.floor(Math.random() * 3), base = 1400 + Math.random() * 500, g = gain(0, oneOut(pan, 'nat')), f = filt('bandpass', 2200, 1.2), o = osc('sawtooth', base);
    o.connect(f); f.connect(g);
    for (let i = 0; i < n; i++){ const t = t0 + i * 0.32; o.frequency.setValueAtTime(base * 1.25, t); o.frequency.exponentialRampToValueAtTime(base * 0.7, t + 0.22);
      g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(0.05 * near, t + 0.03); g.gain.exponentialRampToValueAtTime(0.0005, t + 0.26); }
    o.stop(t0 + n * 0.32 + 0.1);
  }
  // The semi-diesel (VESSELS semi, the old wooden boat; Jonas 05.10.2026, from his video of a 1973 Sabb G at low revs): one firing
  // every two revolutions, 0.35 s apart at 340 rpm and 0.14 s at the most, 850 rpm (VESSELS rpm); each a low boom falling from 62 to 42 Hz with its
  // overtone near 75 Hz, the diesel knock (300-1200 Hz) and a short crack from the exhaust, and the softer clack of the valve gear;
  // harder as the throttle opens and the engine takes load
  // 0.37 of a cycle later (the video's 0.13 s of 0.35). Scheduled ahead from the tick, a little uneven, as old engines are.
  function thump(t, T, a, frac){
    const out = oneOut(a.pan, 'eng'), k = (0.85 + Math.random() * 0.3) * a.g * (0.8 + 0.4 * frac), f = filt('lowpass', (900 + 900 * frac) * a.lp, 0.7), g = gain(0, out); f.connect(g);
    const o = ac.createOscillator(); o.type = 'sine'; o.frequency.setValueAtTime(62, t); o.frequency.exponentialRampToValueAtTime(42, t + 0.12); o.connect(f);
    const o2 = ac.createOscillator(); o2.type = 'triangle'; o2.frequency.setValueAtTime(80, t); o2.frequency.exponentialRampToValueAtTime(70, t + 0.1); const g2 = gain(0.35, f); o2.connect(g2);
    g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(0.34 * k, t + 0.008); g.gain.exponentialRampToValueAtTime(0.001, t + 0.24); o.start(t); o2.start(t); o.stop(t + 0.26); o2.stop(t + 0.26);
    const nz = (buf, type, fq, q, peak, att, dur, at) => { const s = ac.createBufferSource(); s.buffer = buf; const x = filt(type, fq, q), gg = gain(0, out); s.connect(x); x.connect(gg);
      gg.gain.setValueAtTime(0, at); gg.gain.linearRampToValueAtTime(peak, at + att); gg.gain.exponentialRampToValueAtTime(0.0005, at + dur); s.start(at, Math.random() * 1.5); s.stop(at + dur + 0.02); };
    nz(PINK, 'bandpass', 650, 0.8, 0.17 * k, 0.004, 0.07, t);                         // the knock
    nz(WHITE, 'bandpass', 2200, 1.2, 0.05 * k * (0.6 + frac), 0.002, 0.025, t);        // the crack from the exhaust
    nz(PINK, 'bandpass', 950, 1.1, 0.07 * k, 0.003, 0.035, t + 0.37 * T);             // the valve gear's clack
    FIRES.push({at:performance.now() + (t - ac.currentTime) * 1000, frac}); if (FIRES.length > 24) FIRES.shift();
  }
  // the forklift reversing: three to six beeps
  function beeps(a){
    const t0 = ac.currentTime, n = 3 + Math.floor(Math.random() * 4), g = gain(0, oneOut(a.pan, 'work')), o = osc('square', 1040); o.connect(g);
    for (let i = 0; i < n; i++){ const t = t0 + i * 0.9; g.gain.setValueAtTime(0.025 * a.g, t); g.gain.setValueAtTime(0, t + 0.45); }
    o.stop(t0 + n * 0.9);
  }
  // ---------- the music (Jonas 05.10.2026: «rolig ambient instrumentaler som svak stemning i bakgrunnen. Må kunne skrus av i innstillinger») ----------
  // Made here as it plays and never quite the same: slow chords of soft pads in D (dorian by day, aeolian at night) over a low drone,
  // and now and then a few notes on a soft bell from the chord, through a long echo and a made-up room. Darker at night and when the
  // weather is bad, sparser in a storm. Its own volume in the settings (S.settings.music, 0 off to 1; it never gets loud) and its own way
  // out, so it plays with the sound effects off too.
  const musVol = () => S.settings.music == null ? 0.35 : S.settings.music;
  const MUS = {bus:null, out:null, bells:null, next:0, nextBell:0, ci:0, night:false, chord:null};
  const mtof = m => 440 * Math.pow(2, (m - 69) / 12);
  // the chords (MIDI notes, the drone first): by day Dm9, G6, Cmaj7, Am7, Dm9, Fmaj7, G6, Am7; at night Dm9, Bbmaj7, Fmaj7, Am7, Dm, Gm7, Bbmaj7, C
  const CH_DAY = [[38, 50, 57, 60, 64, 65], [43, 55, 59, 62, 64], [36, 48, 55, 59, 64], [45, 57, 60, 64, 67], [38, 50, 57, 60, 64, 65], [41, 53, 57, 60, 64], [43, 55, 59, 62, 64], [45, 57, 60, 64, 67]];
  const CH_NIGHT = [[38, 50, 57, 60, 64, 65], [46, 50, 57, 62, 65], [41, 53, 57, 60, 64], [45, 57, 60, 64, 67], [38, 50, 53, 57, 62], [43, 50, 55, 58, 65], [46, 50, 57, 62, 65], [36, 48, 55, 60, 64]];
  function musBuild(){
    const out = gain(0, ac.destination), bus = gain(1, out), bells = gain(1, out);
    // a made-up room: four seconds of noise dying away, a little different in each ear
    const n = Math.floor(ac.sampleRate * 4), ir = ac.createBuffer(2, n, ac.sampleRate);
    for (let c = 0; c < 2; c++){ const d = ir.getChannelData(c); for (let i = 0; i < n; i++) d[i] = (Math.random() * 2 - 1) * Math.pow(1 - i / n, 3.2); }
    const room = ac.createConvolver(); room.buffer = ir; const wet = gain(0.55, out); room.connect(wet); bus.connect(room); bells.connect(room);
    // a long echo on the bells, duller each time round
    const dl = ac.createDelay(2), fb = gain(0.38), lp = filt('lowpass', 1800, 0.5), dw = gain(0.4, out); dl.delayTime.value = 0.62; bells.connect(dl); dl.connect(lp); lp.connect(fb); fb.connect(dl); lp.connect(dw);
    Object.assign(MUS, {out, bus, bells});
  }
  function padNote(m, t, d, lvl, cut){
    const f = mtof(m), g = gain(0), lp = filt('lowpass', cut, 0.4); lp.connect(g); g.connect(MUS.bus);
    g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(lvl, t + d * 0.38); g.gain.setValueAtTime(lvl, t + d * 0.62); g.gain.linearRampToValueAtTime(0, t + d);
    for (const [type, det, a] of [['sine', 0, 1], ['triangle', 7, 0.3], ['sine', -5, 0.55]]){ const o = ac.createOscillator(); o.type = type; o.frequency.value = f; o.detune.value = det + (Math.random() - 0.5) * 4; o.connect(gain(a, lp)); o.start(t); o.stop(t + d + 0.1); }
  }
  function bellNote(m, t, lvl){
    const f = mtof(m), g = gain(0, MUS.bells); g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(lvl, t + 0.012); g.gain.exponentialRampToValueAtTime(0.0004, t + 4.5);
    for (const [k, a, len] of [[1, 1, 4.5], [2.005, 0.22, 2.2], [3.01, 0.06, 0.9]]){ const o = ac.createOscillator(); o.type = 'sine'; o.frequency.value = f * k; const og = gain(a, g); og.gain.setValueAtTime(a, t); og.gain.exponentialRampToValueAtTime(0.001, t + len); o.connect(og); o.start(t); o.stop(t + len + 0.05); }
  }
  function musTick(){
    const v = musVol(); if (!v && !MUS.out) return;
    if (!MUS.out) musBuild();
    const now = ac.currentTime, H = S.t / 60, sun = typeof sunAt === 'function' ? sunAt(H).el : 10, wind = typeof windAt === 'function' ? windAt(H) : 5;
    const storm = clamp((wind - 11) / 9, 0, 1), dark = sun < -3 ? 1 : sun < 4 ? (4 - sun) / 7 : 0;
    MUS.out.gain.setTargetAtTime(v * 0.2 * (1 - 0.35 * storm), now, 1.5); LV.music = v * 0.2 * (1 - 0.35 * storm);
    if (!v) return;
    if (now + 0.5 >= MUS.next){
      MUS.night = dark > 0.5; const list = MUS.night ? CH_NIGHT : CH_DAY; MUS.ci = (MUS.ci + (Math.random() < 0.15 ? 2 : 1)) % list.length;
      const ch = list[MUS.ci], t = Math.max(now + 0.1, MUS.next), d = 19 + Math.random() * 6, cut = 1150 - 520 * dark - 300 * storm; MUS.chord = ch;
      ch.forEach((m, i) => padNote(m, t, d, i === 0 ? 0.05 : 0.026 * (i > 3 ? 0.8 : 1), i === 0 ? 300 : cut));
      MUS.next = t + d * 0.7;
    }
    if (now >= MUS.nextBell && MUS.chord){
      // a short phrase of one to three notes from the chord, an octave or two up, less often in a storm
      const ch = MUS.chord.slice(1), k = 1 + Math.floor(Math.random() * 3); let t = now + 0.05;
      for (let i = 0; i < k; i++){ const m = ch[Math.floor(Math.random() * ch.length)] + (Math.random() < 0.6 ? 12 : 24); bellNote(m, t, 0.05 + Math.random() * 0.03); t += 0.5 + Math.random() * 0.9; }
      MUS.nextBell = now + (5 + Math.random() * 9) * (1 + 2 * storm);
    }
  }
  function tick(){
    if (!ac || ac.state !== 'running') return;
    // the longest wait between two ticks lately (on the audio clock, which stands still while the context is suspended): a busy
    // main thread on a slow phone holds the 100 ms tick back, and the semi-diesel's thumps (below) must reach past it
    { const t = ac.currentTime; tickGap = Math.max(tickAt ? t - tickAt : 0, tickGap * 0.995); tickAt = t; }
    musTick(); roomTick();
    for (const k of SNDMIX){ LV['mix_' + k] = mixV(k); BUS[k].gain.setTargetAtTime(LV['mix_' + k], ac.currentTime, 0.05); }
    const b = S.boat, H = S.t / 60, p3 = typeof G3 !== 'undefined' && G3.isActive(), mv = vol() * (p3 ? 1 : 0.6);
    master.gain.setTargetAtTime(mv, ac.currentTime, 0.3); LV.master = mv; if (!mv){ if (typeof SJV !== 'undefined') SJV.sig.length = 0; return; }
    // the ear and the places: the camera in 3D (or what a test sets), else aboard
    EAR = SND.testEar || (p3 && G3.ear ? G3.ear() : null);
    if (EAR && !Number.isFinite(EAR.x + EAR.y + EAR.z + EAR.fx + EAR.fz)) EAR = null;   // (a camera gone NaN: heard aboard, as in the chart)
    const SRC = SND.testSrc || (EAR && G3.sndSrc ? G3.sndSrc() : {}), boat = SRC.boat || null, now = ac.currentTime;
    sigTick(b, SRC);   // the whistles and bells of the rules of the road (Ø11.2)
    const aB = at(boat, SNDREF.eng); LV.engAtt = aB.g; LV.d = aB.d;
    // the bridge watch alarm: a shrill beep twice a second until it is acknowledged; never under half, wherever the camera is
    LV.alarm = typeof alarmOn === 'function' && alarmOn() ? 1 : 0;
    if (LV.alarm && now > alarmT){ const a = at(boat, SNDREF.alarm), t = Math.max(now, alarmT), g = gain(0, oneOut(a.pan, 'sig')), o = osc('square', 2900); o.connect(g); LV.alarmG = Math.max(0.5, a.g);
      g.gain.setValueAtTime(0.09 * LV.alarmG, t); g.gain.setValueAtTime(0, t + 0.22); o.stop(t + 0.25); alarmT = t + 0.5; }
    // the helm's warning of the land, the bottom or a rock (core/16-helm.js helmWatch), as a sounder's depth alarm: a pip every second and
    // a half at yellow, two quick ones twice a second at red; from the wheelhouse, never under half
    { const q = typeof helmWarn === 'function' ? helmWarn() : null; LV.warn = q ? q.lvl : 0; if (!q) warnT = 0;
      else if (now > warnT){ const a = at(boat, SNDREF.alarm), t = Math.max(now, warnT), red = q.lvl === 2, g = gain(0, oneOut(a.pan, 'sig')), o = osc('triangle', red ? 1760 : 1320), v = 0.12 * Math.max(0.5, a.g); o.connect(g);
        for (const k of red ? [0, 0.14] : [0]){ g.gain.setValueAtTime(v, t + k); g.gain.setValueAtTime(0, t + k + 0.09); } o.stop(t + 0.3); warnT = t + (red ? 0.6 : 1.5); LV.warnN = (LV.warnN || 0) + 1; } }
    const atSea = !['port', 'unmooring'].includes(b.status), v = b.status === 'sailing' || b.gop || b.slep ? (b.v || 0) : 0, frac = clamp(v / Math.max(1, BOAT.vmax), 0, 1);
    const W = windAt(H), hs = atSea ? hsAt(b.pos, H) : 0.1, rain = precipAt(H), snow = airTemp(H) < 1 || julaSnow();   // (24-26 December what falls is seen as snow, so it is heard as snow)
    // the engine
    const run = ['sailing', 'unmooring', 'fishing', 'idle'].includes(b.status) || !!b.gop, dsl = !!BOAT.diesel || !BOAT.planing;
    const rpm = dsl ? 650 + frac * 1500 : 900 + Math.pow(frac, 0.85) * 5100, fire = rpm / 60 * (dsl ? 3 : 2), E = L.eng;
    E.o1.frequency.setTargetAtTime(fire, now, 0.3); E.o2.frequency.setTargetAtTime(fire / 2, now, 0.3); E.lfo.frequency.setTargetAtTime(rpm / 60, now, 0.3);
    E.lg.gain.setTargetAtTime(dsl ? 0.45 : 0.15, now, 0.5); E.f.frequency.setTargetAtTime((220 + 1300 * frac + (dsl ? 0 : 300)) * aB.lp, now, 0.3);
    const semi = !!BOAT.semi; LV.semi = semi ? 1 : 0;
    set('eng', run && !semi ? (dsl ? 0.13 + 0.12 * frac : 0.08 + 0.17 * frac) * aB.g : 0, 0.4); place('eng', aB);
    if (semi) LV.eng = run ? 0.34 * (0.8 + 0.4 * frac) * aB.g : 0;   // the semi-diesel is its thumps (harder under load); its level is theirs
    if (semi && run && aB.g > 0.001){
      const R = BOAT.rpm || [340, 850], T = 120 / (R[0] + frac * (R[1] - R[0])); LV.semiT = T;
      // scheduled a quarter of a second ahead, and a quarter beyond the longest wait (up to a second) where the ticks have come later
      // than 150 ms: the engine is only these thumps, so a tick held back past them left it silent until the next (tilbakemelding
      // #690, 04.12.2026: the wooden boat's engine came and went on an iPhone at 25 fps). Ticks on time leave it as it was
      const ahead = tickGap > 0.15 ? Math.min(1, tickGap + 0.25) : 0.25; LV.semiLA = +ahead.toFixed(3);
      if (semiT < now) semiT = now + 0.03;
      while (semiT < now + ahead){ thump(semiT, T, aB, frac); semiT += T * (0.96 + Math.random() * 0.08); }
    } else semiT = 0;
    julaSounds(SND.testSrc || (EAR && p3 && JULA.snd) || {}, now);
    // the sea round you, and the wash along her hull from where she is; the wind, the rain
    // (the sea, the wind and the rain are round the ear when it is down by the water; up in the air they die away with the camera's
    // height, so far up only the music is left: Jonas 05.10.2026, «Det burde være nesten helt stille når jeg zoomer så langt unna»)
    const hF = ref => EAR ? Math.min(1, Math.pow(ref / Math.max(ref, EAR.y - 2), 1.4)) : 1; LV.hSea = hF(15);
    const aW = at(boat, SNDREF.wash);
    set('sea', (atSea ? (0.01 + Math.min(0.03, hs * 0.015)) * hF(15) + Math.min(0.16, v * 0.009) * aW.g : 0.004 * hF(15)), 0.4); L.sea.f.frequency.setTargetAtTime(850 + v * 50 * aW.lp + hs * 60, now, 0.5);
    // the lapping: single small waves against the hull or the quay, now and then, a little more often and louder in a sea
    LV.lapP = (atSea ? 0.06 + Math.min(0.08, hs * 0.04) : 0.035) * (hF(15) > 0.05 ? 1 : 0);
    if (Math.random() < LV.lapP){ const a = at(boat, SNDREF.wash), k = hF(15) * Math.max(a.g, 0.35);
      burst('bandpass', 520 + Math.random() * 900, 0.9, (atSea ? 0.035 + Math.min(0.05, hs * 0.025) : 0.025) * (0.4 + Math.random() * 0.6) * k, 0.35 + Math.random() * 0.5, 0.06 + Math.random() * 0.1, (Math.random() - 0.5) * 1.2, 'nat'); }
    set('wind', Math.pow(clamp((W - 2.5) / 22, 0, 1), 1.3) * (atSea ? 0.28 : 0.14) * hF(40), 0.6); L.wind.f.frequency.setTargetAtTime(450 + W * 30 + Math.random() * 300, now, 0.8);
    set('rain', rain > 0.15 && !snow ? (rain - 0.15) * 0.16 * hF(25) : 0, 1);
    // hull slaps at sea, more in a sea and under way
    if (atSea && Math.random() < 0.01 + Math.min(0.06, hs * 0.03 + v * 0.002)){ const a = at(boat, SNDREF.slap); burst('lowpass', (300 + Math.random() * 220) * a.lp, 1, (0.05 + Math.min(0.16, hs * 0.07 + v * 0.006) * Math.random()) * a.g, 0.3, 0.006, a.pan, 'nat'); }
    // gulls: now and then round the boat, often while the catch is gutted (the offal)
    const gut = atSea && S.hold && S.hold.some(x => !x.gut) && typeof catchGut === 'function' && catchGut();
    if (Math.random() < (gut ? 0.05 : b.status === 'port' ? 0.012 : atSea && v < 12 ? 0.006 : 0.002)){
      const r = 8 + Math.random() * 30, an = Math.random() * 6.28, q = boat ? [boat[0] + Math.sin(an) * r, boat[1] + 6 + Math.random() * 12, boat[2] + Math.cos(an) * r] : null, a = at(q, SNDREF.gull);
      if (a.g > 0.02) gull((0.5 + Math.random() * 0.5) * a.g, a.pan); }
    // the harbour: the crane and the forklift while landing (at the plant), the pump (at the bunker quay), the ice chute
    const land = b.status === 'port' && b.land, aC = at(SRC.crane, SNDREF.crane);
    if (land){ if (now > craneT){ craneT = now + 4 + Math.random() * 6; L.crane.on = !L.crane.on; } } else L.crane.on = false;
    set('crane', L.crane.on ? 0.06 * aC.g : 0, 0.3); place('crane', aC);
    if (land && now > beepT && Math.random() < 0.05){ beepT = now + 8; beeps(at(SRC.crane, SNDREF.beep)); }
    const f = b.fueling, aP = at(SRC.pump, SNDREF.pump); set('pump', f && S.t >= f.pumpAt ? 0.09 * aP.g : 0, 0.4); place('pump', aP);
    if (lastIce != null && b.ice > lastIce + 5 && b.status === 'port'){ const a = at(SRC.chute, SNDREF.chute); burst('bandpass', 320 * a.lp, 0.6, 0.18 * a.g, 3.5, 0.4, a.pan, 'work'); }
    lastIce = b.ice;
    // the hauler, the reel
    const aH = at(boat, SNDREF.haul);
    set('haul', ((b.gop && b.gop.op === 'haul') || (b.slep && b.slep.st === 'hal') ? 0.07 : b.gop || (b.slep && b.slep.st === 'skyt') ? 0.025 : 0) * aH.g, 0.3); place('haul', aH);
    if (b.status === 'fishing' && !b.gop && !b.slep && Math.random() < 0.02) L.reel.until = now + 2 + Math.random() * 2;
    const aR = at(boat, SNDREF.reel); set('reel', b.status === 'fishing' && L.reel.until > now ? 0.03 * aR.g : 0, 0.15); place('reel', aR);
    // the nearest aircraft (in 3D only), heard far: a drone that grows and fades as it passes
    const air = EAR && SRC.air ? SRC.air : null, aA = at(air, SNDREF.air);
    if (air){ const hl = !!air[3]; L.air.o.frequency.setTargetAtTime(hl ? 24 : 82, now, 0.5); L.air.lfo.frequency.setTargetAtTime(hl ? 21 : 0.3, now, 0.5); L.air.lg.gain.setTargetAtTime(hl ? 0.5 : 0.05, now, 0.5); L.air.f.frequency.setTargetAtTime((hl ? 480 : 700) * aA.lp, now, 0.5); }
    set('air', air ? 0.22 * aA.g : 0, 1.0); place('air', aA);
    // the three nearest boats of the fleet that are under way or idling (in 3D only: the 2D chart has no place to hear them from)
    const npc = (EAR && SRC.npc ? SRC.npc : []).map(n => ({n, a:at([n.x, 2, n.z], n.big ? SNDREF.npcBig : SNDREF.npc)})).filter(o => o.a.d < 2500).sort((x, y) => x.a.d - y.a.d);
    for (let k = 0; k < 3; k++){
      const o = npc[k], N = L['npc' + k]; if (!o){ set('npc' + k, 0, 0.6); continue; }
      const nv = o.n.v || 0, on = o.n.st !== 'port' || nv > 0.3, fr = (650 + Math.min(1, nv / 10) * 1100) / 60 * 3 * (o.n.big ? 0.6 : 1);
      N.o1.frequency.setTargetAtTime(fr, now, 0.5); N.o2.frequency.setTargetAtTime(fr / 2, now, 0.5); N.f.frequency.setTargetAtTime((200 + nv * 25) * o.a.lp, now, 0.5);
      set('npc' + k, on ? (o.n.big ? 0.16 : 0.1) * (nv > 0.5 ? 1 : 0.4) * o.a.g : 0, 0.6); place('npc' + k, o.a);
    }
  }
  // the cash register when a landing note is paid (Jonas 08.10.2026: «ka-ching»): the drawer's click (a short burst of noise through a
  // band-pass) and the bell struck twice (partials of a metal bell, each dying away), through the master so the volume is the player's.
  // coin(u) is one small tick of the count-up, higher as the count nears its end (u 0 to 1). Silent before the first touch or when off.
  // the anchor alarm: a two-tone siren, three times (a drag at anchor)
  function anchorAlarm(){
    if (!ac || ac.state !== 'running' || !vol()) return;
    const t = ac.currentTime;
    for (let i = 0; i < 6; i++){ const o = ac.createOscillator(), g = gain(0, BUS.sig), t0 = t + i * 0.32; o.type = 'square'; o.frequency.value = i % 2 ? 880 : 1175; o.connect(g);
      g.gain.setValueAtTime(0.0001, t0); g.gain.exponentialRampToValueAtTime(0.16, t0 + 0.02); g.gain.setValueAtTime(0.16, t0 + 0.24); g.gain.exponentialRampToValueAtTime(0.0001, t0 + 0.3); o.start(t0); o.stop(t0 + 0.32); }
  }
  // a slam (Fysikk 4 F2, view3d/24-cinema.js): the bow comes down on the sea, a heavy, low thud through the hull and the white water
  // after it, louder and with a crack in it the harder she hits (s: the slam as a share of her threshold, 1 to 3), heard from the bow (q,
  // [x, y, z] m) as the camera has it, like the slaps on the hull
  function slam(s, q){
    if (!ac || ac.state !== 'running' || !vol()) return;
    const k0 = EAR; let a;
    try { EAR = SND.testEar || (typeof G3 !== 'undefined' && G3.ear ? G3.ear() : null); if (EAR && !Number.isFinite(EAR.x + EAR.y + EAR.z + EAR.fx + EAR.fz)) EAR = null; a = at(q, SNDREF.slap); } finally { EAR = k0; }
    const k = clamp(0.45 + 0.25 * ((s || 1) - 1), 0.3, 1) * a.g, t = ac.currentTime; LV.slam = (LV.slam || 0) + 1; LV.slamG = k;
    if (!(k > 0.005)) return;
    const o = ac.createOscillator(), g = gain(0, oneOut(a.pan, 'nat')); o.type = 'sine'; o.frequency.setValueAtTime(95, t); o.frequency.exponentialRampToValueAtTime(42, t + 0.3); o.connect(g);
    g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(0.5 * k, t + 0.012); g.gain.exponentialRampToValueAtTime(0.0001, t + 0.4); o.start(t); o.stop(t + 0.45);
    burst('lowpass', 900 * a.lp, 0.7, 0.3 * k, 0.9, 0.02, a.pan, 'nat');
    if (s > 1.5) burst('bandpass', 2400 * a.lp, 1.2, 0.12 * k * Math.min(1, s - 1.5), 0.25, 0.004, a.pan, 'nat');
  }
  // man overboard (Ø11.6): a shrill two-tone alarm, then «O» on the horn, three long blasts (the code letter for man overboard)
  function mobAlarm(){
    if (!ac || ac.state !== 'running' || !vol()) return;
    const t = ac.currentTime; LV.mob = (LV.mob || 0) + 1;
    for (let i = 0; i < 10; i++){ const o = ac.createOscillator(), g = gain(0, BUS.sig), t0 = t + i * 0.25; o.type = 'square'; o.frequency.value = i % 2 ? 1480 : 990; o.connect(g);
      g.gain.setValueAtTime(0.0001, t0); g.gain.exponentialRampToValueAtTime(0.14, t0 + 0.015); g.gain.setValueAtTime(0.14, t0 + 0.2); g.gain.exponentialRampToValueAtTime(0.0001, t0 + 0.24); o.start(t0); o.stop(t0 + 0.25); }
    setTimeout(() => blasts('LLL', {k:1}), 2700);
  }
  function cash(kr){
    if (!ac || ac.state !== 'running' || !vol()) return;
    const t = ac.currentTime, big = Math.min(1, Math.log10(Math.max(10, kr)) / 6), amp = 0.28 + 0.22 * big;
    { const n = ac.createBufferSource(); n.buffer = WHITE; const f = filt('bandpass', 2600, 1.1), g = gain(0, BUS.work); n.connect(f); f.connect(g);
      g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(amp * 1.2, t + 0.004); g.gain.exponentialRampToValueAtTime(0.0001, t + 0.07); n.start(t, Math.random() * 0.5, 0.1); }
    for (const [dt, f0, a] of [[0.075, 1568, 1], [0.19, 2093, 0.8]]) for (const [ratio, pa, dec] of [[1, 1, 1.5], [2.41, 0.45, 0.9], [3.97, 0.22, 0.55], [5.6, 0.1, 0.3]]){
      const o = ac.createOscillator(), g = gain(0, BUS.work); o.type = 'sine'; o.frequency.value = f0 * ratio; o.connect(g);
      g.gain.setValueAtTime(0.0001, t + dt); g.gain.exponentialRampToValueAtTime(amp * a * pa * 0.5, t + dt + 0.006); g.gain.exponentialRampToValueAtTime(0.0001, t + dt + dec);
      o.start(t + dt); o.stop(t + dt + dec + 0.05);
    }
  }
  // ---------- the whistle and the bell (Ø11.2; sjøveisreglene FOR-1975-12-01-5 rules 32-35 and vedlegg III, read 06.11.2026) ----------
  // The note by the vessel's length (vedlegg III 1 b: «250-700 Hz for et fartøy på mindre enn 75 meters lengde», 130-350 Hz from 75 m,
  // 70-200 Hz from 200 m): 420 Hz under 20 m, 300 Hz to 75 m, 190 Hz to 200 m, 110 Hz over, with a third over it as the two-tone horns have
  const hornHz = L => L >= 200 ? 110 : L >= 75 ? 190 : L >= 20 ? 300 : 420;
  // one blast from t for dur seconds: two reedy notes through a low-pass (duller far off: lp), to the left or right (pan)
  function blast(t, dur, a, hz, pan, lp, grp){
    const f = filt('lowpass', (900 + 1100 * clamp(a / 0.22, 0, 1)) * (lp == null ? 1 : lp), 0.7), g = gain(0, oneOut(pan, grp || 'sig')); f.connect(g);
    for (const r of [1, 1.26]){ const o = ac.createOscillator(); o.type = 'sawtooth'; o.frequency.value = hz * r; o.connect(f); o.start(t); o.stop(t + dur + 0.1); }
    g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(a, t + 0.08); g.gain.setValueAtTime(a, t + dur - 0.12); g.gain.exponentialRampToValueAtTime(0.0001, t + dur + 0.05);
  }
  // the bell «hurtig … i om lag 5 sekunder» (35 g): a stroke every fifth of a second, a ship's bell's partials dying away
  function bellRing(t, a, pan, lp, grp){
    const out = oneOut(pan, grp || 'sig'), f0 = 620;
    for (let s = 0; s < 5; s += 0.17 + Math.random() * 0.06) for (const [r, pa, dec] of [[1, 1, 0.9], [2.76, 0.45, 0.45], [5.4, 0.2, 0.22]]){
      if (r > 3 && (lp == null ? 1 : lp) < 0.6) continue;
      const o = ac.createOscillator(), g = gain(0, out); o.type = 'sine'; o.frequency.value = f0 * r; o.connect(g);
      g.gain.setValueAtTime(0.0001, t + s); g.gain.exponentialRampToValueAtTime(a * pa * 0.6, t + s + 0.005); g.gain.exponentialRampToValueAtTime(0.0001, t + s + dec); o.start(t + s); o.stop(t + s + dec + 0.05); }
  }
  // a signal: L a long blast (4.5 s; 32 c «fra fire til seks sekunders varighet»), S a short (1 s; 32 b «om lag et sekunds varighet»), a
  // second between them and two between two long (35 b «om lag 2 sekunders mellomrom»), or the bell. o: {k (0-1), L (m), pan, lp}.
  // Returns how long it takes (s)
  function blasts(pat, o){
    if (!ac || ac.state !== 'running' || !vol() || !pat) return 0;
    o = o || {}; const a = 0.22 * clamp(o.k == null ? 1 : o.k, 0, 1), hz = hornHz(o.L || BOAT.len || 10), t0 = ac.currentTime + 0.05;
    if (pat === 'bell'){ bellRing(t0, a, o.pan, o.lp, o.grp); return 5; }
    let t = t0; for (let i = 0; i < pat.length; i++){ const dur = pat[i] === 'L' ? 4.5 : 1; blast(t, dur, a, hz, o.pan, o.lp, o.grp); t += dur + (pat[i] === 'L' && pat[i + 1] === 'L' ? 2 : 1); }
    return t - t0 - 1;
  }
  // a ship's horn (ui/10n-hail.js, the «Tut» to another player): one blast of a second and a half; k is how near (1 your own, less far off)
  function horn(k){
    if (!ac || ac.state !== 'running' || !vol()) return;
    const kk = clamp(k == null ? 1 : k, 0.1, 1); blast(ac.currentTime, 1.5, 0.22 * kk, hornHz(BOAT.len || 10), 0, 0.6 + 0.4 * kk);
  }
  // the signals the rules of the road queue (core/05e-sjovei.js SJV.sig): from where the vessel was when it began, fainter with the
  // distance from a reference that leaves a whistle at its range (vedlegg III 1 c: half a mile under 20 m, a mile to 75 m, …) a whisper,
  // duller and to the side as it lies; your own from your boat. In 3D the ear is the camera, in the chart it is aboard, facing ahead.
  // Older than eight seconds (the sound started late, the page was hidden) they are dropped
  function sigTick(b, SRC){
    if (typeof SJV === 'undefined' || !SJV.sig.length) return;
    const now = Date.now(), list = SJV.sig.splice(0), k0 = EAR;
    const e = EAR || (b && b.pos ? {x:b.pos.x * 1000, y:3, z:b.pos.y * 1000, fx:Math.sin(b.heading || 0), fz:-Math.cos(b.heading || 0)} : null);
    try {
      EAR = e;
      for (const q of list){
        if (now - q.t > 8000) continue;
        const ref = q.own ? 12 : Math.max(12, sjvHearNm(q.L) * NM * 1000 * 0.036), at3 = q.own && k0 && SRC && SRC.boat ? SRC.boat : [q.x * 1000, q.own ? 4 : 6, q.y * 1000], A = at(at3, ref);
        const g = Number.isFinite(A.g) ? A.g : q.own ? 1 : 0, pan = Number.isFinite(A.pan) ? A.pan : 0, lp = Number.isFinite(A.lp) ? A.lp : 1;
        if (!q.own && g < 0.03) continue;
        // (another vessel's whistle is with the other boats, your own with the signals and alarms: turning the others down keeps the alarms)
        blasts(q.pat, {k:(q.own ? 0.85 : 1) * g, L:q.L, pan, lp, grp:q.own ? 'sig' : 'npc'}); LV.sigGrp = q.own ? 'sig' : 'npc';
        LV.sig = q.pat; LV.sigG = g; LV.sigPan = pan; LV.sigOwn = q.own ? 1 : 0; LV.sigN = (LV.sigN || 0) + 1;
      }
    } finally { EAR = k0; }
  }
  // a nudge on the jig line before a bite, and now and then without one (spilltest 3, U12; Jonas 05.11.2026, V5 A): a soft low knock
  // and the line's faint creak, quiet enough to be felt more than heard
  function nudge(){
    if (!ac || ac.state !== 'running' || !vol()) return;
    const t = ac.currentTime, o = ac.createOscillator(), g = gain(0, BUS.work); o.type = 'sine'; o.frequency.setValueAtTime(190, t); o.frequency.exponentialRampToValueAtTime(95, t + 0.12); o.connect(g);
    g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(0.09, t + 0.01); g.gain.exponentialRampToValueAtTime(0.0001, t + 0.18); o.start(t); o.stop(t + 0.2);
    burst('bandpass', 1800, 6, 0.02, 0.09, 0.005, 0, 'work');
  }
  function coin(u){
    if (!ac || ac.state !== 'running' || !vol()) return;
    const t = ac.currentTime, o = ac.createOscillator(), g = gain(0, BUS.work); o.type = 'sine'; o.frequency.value = 1500 + 1500 * Math.min(1, Math.max(0, u)); o.connect(g);
    g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(0.07, t + 0.004); g.gain.exponentialRampToValueAtTime(0.0001, t + 0.05); o.start(t); o.stop(t + 0.07);
  }
  // the small bells when a parcel comes aboard or the nisse is found (steg 296, ui/06d-season-folk.js JULUI): five notes upward
  function jingle(){ if (!ac || ac.state !== 'running' || !vol()) return; const t = ac.currentTime + 0.02; [1568, 1976, 2349, 1976, 3136].forEach((f, i) => strike(f, BJELLE, 0.05, t + i * 0.11, 0)); }
  function start(){
    if (started || (!vol() && !musVol())) return;
    try { build(); started = true; setInterval(() => { watch(); tick(); }, 100); } catch (e){ console.warn('sound', e); }
  }
  // The iPhone may hand the audio back broken after the phone was used for something else (tilbakemelding #1735, 23.12.2026; reported to
  // WebKit as 276016, 281566 and 291892): the context says «running» while its clock stands still, or resume() never answers. Neither was
  // seen here, as the state was all that was asked. A clock that has stood for 15 ticks running (counted in ticks, so a stalled main
  // thread is not taken for it) gets one suspend and resume; if it still stands, or two seconds after a tap that was not answered, the
  // next tap builds the sound anew (at most every ten seconds: during a call no context may start)
  let clkT = -1, still = 0, kicked = false, dead = false, askedAt = 0, madeAt = -1e9;
  function watch(){
    if (document.hidden || ac.state !== 'running'){ still = 0; clkT = -1; return; }
    askedAt = 0;
    if (ac.currentTime !== clkT){ clkT = ac.currentTime; still = Math.min(still, 0) - 1; if (still < -10) kicked = dead = false; return; }   // (well again after a second of moving, not a twitch)
    still = Math.max(still, 0) + 1; if (still < 15) return;
    still = 0; if (kicked){ dead = true; return; }
    kicked = true; const a = ac; quiet(a.suspend().then(() => { if (!document.hidden && a === ac) return a.resume(); }));
  }
  function rebuild(){
    const old = ac; madeAt = performance.now();
    try { build(); } catch (e){ ac = old; console.warn('sound', e); return; }
    MUS.out = null; MUS.next = MUS.nextBell = craneT = beepT = alarmT = semiT = tickAt = kirkeT = julT = askedAt = still = 0; clkT = -1; kicked = dead = false;   // (the new clock starts at zero)
    old.gone = true; quiet(old.close()); quiet(ac.resume());   // (gone: the VHF lets go of it, ui/10y-vhf-audio.js, also when it never closes)
  }
  // a tap iOS counts
  function wake(){
    if (!started || document.hidden || ac.state === 'closed') return;
    const n = performance.now(), run = ac.state === 'running';
    if ((run ? dead : askedAt && n - askedAt > 2000) && n - madeAt > 10000) return rebuild();
    if (!run){ askedAt = askedAt || n; quiet(ac.resume()); }
  }
  // the first touch starts it; a hidden page is silent
  // (a tap at the sign-in gate comes before the game is there: the sound waits for it)
  // iOS refuses to resume outside a tap, after a call or with the phone's audio taken («Failed to start the audio device», seen in
  // the error log 05.10.2026), and may leave the context «interrupted»: such a refusal is quiet, and the next tap tries again
  const quiet = p => { if (p && p.catch) p.catch(() => {}); };
  document.addEventListener('pointerdown', () => { if (!started){ if (S && S.settings) start(); } else if (ac && ac.state !== 'running' && ac.state !== 'closed' && !document.hidden) quiet(ac.resume()); }, true);
  document.addEventListener('visibilitychange', () => { askedAt = 0; if (!ac || ac.state === 'closed') return; quiet(document.hidden ? ac.suspend() : ac.resume()); });
  // (Safari on the iPhone counts a touchend or a click as the tap that may start the audio, not always a pointerdown: after iOS took
  // the audio (a notification, a call, the silent switch) the sound stayed away until a tap it would take, tilbakemelding #162,
  // 18.11.2026: «Lyd kommer og går». The same resume on those too, quiet as above)
  for (const k of ['touchend', 'click']) document.addEventListener(k, wake, true);
  // testEar / testSrc (for the tests): an ear and the places, as G3.ear and G3.sndSrc give them in 3D
  return {start, cash, coin, jingle, nudge, horn, blasts, hornHz, room, anchorAlarm, mobAlarm, slam, FIRES, MUS, get started(){ return started; }, get state(){ return ac ? ac.state : 'none'; }, get ac(){ return ac; },   // (the VHF's talk plays from the same context, ui/10y-vhf-audio.js)
   suspendT(){ return ac ? ac.suspend() : null; }, LV, tick, mixGain:() => BUS ? Object.fromEntries(SNDMIX.map(k => [k, BUS[k].gain.value])) : null, at:(q, ref, e) => { const k = EAR; EAR = e; const r = at(q, ref); EAR = k; return r; }, testEar:null, testSrc:null};
})();
