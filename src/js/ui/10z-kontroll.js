// ===== THE KEYBOARD AND A CONTROLLER AT THE HELM (S3 of docs/planer/styr-selv.md, 23.12.2026; Jonas: «PC tastatur … ps5 og xbox kontroller») =====
// They give the orders the finger gives on the screen (core/16-helm.js, ui/10d-helm.js HUI), and no others: she moves the same whatever
// gives them. Both only while the helm is there to be steered (HUI.live), and never while the player writes, or has a dialog, the phone,
// the book or the search open.
// The keys go by their place on the keyboard (e.code), one press one order; the wheel goes on a notch at a time while held:
//   W/S or up/down   a step on the telegraph     A/D or left/right   the wheel     X  amidships     space  stop
//   Q/E the bow thruster, Z/C the stern's (held)  R the course lock, comma and full stop a degree of it, ten with shift
//   F moor and cast off      H the horn
// A PS5 or Xbox controller (the browser's «standard» layout; nothing else can be known to be right):
//   R2/L2 (RT/LT) a step on the telegraph        the left stick the wheel (it stays, as on the screen)    the right stick the camera
//   L1/R1 the bow thruster, the cross left and right the stern's (held); with the course lock on they are ten degrees and one of the course
//   ✕ (A) moor and cast off   □ (X) amidships   △ (Y) the course lock   ○ (B) the horn   the cross down stop   the right stick pressed the bridge
// The letters on the screen's buttons follow what was used last (HUI.hint): a keyboard's where there is a mouse, none under a finger.
const KTR = (() => {
  const L = (no, en) => S.lang === 'en' ? en : no;
  const HINTS = {
    tast:{opp:'W', ned:'S', stopp:' ', babord:'A', styrbord:'D', midt:'X', laas:'R', fortoy:'F', bb:'Q', bs:'E', hb:'Z', hs:'C', 'l-10':'⇧ ,', 'l-1':',', l1:'.', l10:'⇧ .'},
    ps:{opp:'R2', ned:'L2', stopp:'✚↓', babord:'L', styrbord:'L', midt:'□', laas:'△', fortoy:'✕', bb:'L1', bs:'R1', hb:'✚←', hs:'✚→', 'l-10':'L1', 'l-1':'✚←', l1:'✚→', l10:'R1'},
    xbox:{opp:'RT', ned:'LT', stopp:'✚↓', babord:'LS', styrbord:'LS', midt:'X', laas:'Y', fortoy:'A', bb:'LB', bs:'RB', hb:'✚←', hs:'✚→', 'l-10':'LB', 'l-1':'✚←', l1:'✚→', l10:'RB'}};
  const open = id => { const e = $(id); return !!e && !e.hidden; };
  const typing = () => { const a = document.activeElement; return !!a && (/^(INPUT|TEXTAREA|SELECT)$/.test(a.tagName) || a.isContentEditable); };
  // nobody else has the keys: the page has the game, and nothing lies over it
  const free = () => SIMREADY && !TAB.held && !TAB.wait && !document.hidden && !typing() && !open('modal') && !PHONE.isOpen() && !BOOK.isOpen() && !(SRCH.el && !SRCH.el.hidden);
  const ready = () => free() && HUI.live();
  let kind = null; const say = k => { if (kind !== k){ kind = k; HUI.hint(HINTS[k] || null); } };
  const used = (who, k) => { HUI.hand(who); say(k); };
  // moored or by a quay: the button over the controls
  const act = () => { const b = HUI.act; if (!b || !b.offsetParent) return false; b.click(); return true; };

  // ---- the keys ----
  const held = new Map(), REP = {first:320, next:120};   // (code: {off} or a timer for the wheel)
  const let_ = c => { const h = held.get(c); if (!h) return; held.delete(c); clearTimeout(h.t); if (h.off) h.off(); };
  const letAll = () => { for (const c of [...held.keys()]) let_(c); };
  const wheel = (c, k) => { const h = {}; held.set(c, h); helmWheelBy(k); const go = () => { if (!ready()) return let_(c); helmWheelBy(k); HUI.show(); h.t = setTimeout(go, REP.next); }; h.t = setTimeout(go, REP.first); };
  const push = (c, bow, stern) => { if (helmThrusters() < (stern ? 2 : 1)) return false; held.set(c, {off:() => HUI.side(c, 0, 0)}); HUI.side(c, bow, stern); };
  const KEYS = {KeyW:() => helmStepBy(1), ArrowUp:() => helmStepBy(1), KeyS:() => helmStepBy(-1), ArrowDown:() => helmStepBy(-1),
    KeyA:c => wheel(c, -1), ArrowLeft:c => wheel(c, -1), KeyD:c => wheel(c, 1), ArrowRight:c => wheel(c, 1), KeyX:() => helmWheel(0), Space:() => helmOrder(0),
    KeyQ:c => push(c, -1, 0), KeyE:c => push(c, 1, 0), KeyZ:c => push(c, 0, -1), KeyC:c => push(c, 0, 1),
    KeyR:() => helmLock(), Comma:(c, e) => helmLocked() && helmLockBy(e.shiftKey ? -10 : -1), Period:(c, e) => helmLocked() && helmLockBy(e.shiftKey ? 10 : 1), KeyH:() => { SND.horn(1); return false; }};
  // (a button reached with the tab key keeps its space; one the mouse has pressed does not, though it still has the focus: the space is the
  // engine's stop, and it did nothing after a click on the little chart, tests/kontrolltest.py)
  let tabbed = false, mine = false; const ownSpace = () => { const a = document.activeElement; return tabbed && !!a && a.matches('button,a,summary,[role=button]'); };
  window.addEventListener('pointerdown', () => { tabbed = false; }, true);
  window.addEventListener('keydown', e => {
    if (e.code === 'Tab') tabbed = true;
    const fn = KEYS[e.code]; if (!fn && e.code !== 'KeyF' || e.defaultPrevented || e.ctrlKey || e.metaKey || e.altKey || !(S && S.settings && S.settings.manual)) return;   // (no S yet: a key on the loading screen, tests/tastboot.py)
    if (e.code === 'Space'){ mine = false; if (ownSpace()) return; }
    if (e.code === 'KeyF'){ if (e.repeat || !free()) return; if (act()){ e.preventDefault(); used('tast', 'tast'); } return; }
    if (!ready()) return; e.preventDefault(); if (e.code === 'Space') mine = true; if (e.repeat || held.has(e.code)) return;
    say('tast'); if (fn(e.code, e) !== false) HUI.hand('tast'); HUI.show();   // (no order given, the helm is still whose it was)
  });
  window.addEventListener('keyup', e => { if (e.code === 'Space' && mine){ mine = false; e.preventDefault(); } let_(e.code); });
  window.addEventListener('blur', letAll);

  // ---- a controller ----
  // on, off: a trigger is pulled at half and let go under a third, so one pull is one step; dead: the sticks' middle; the wheel goes a notch
  // at once and then one every slow to fast seconds as the stick leans; over: the course lock lets go only of a stick meant for it
  const PAD = {on:0.5, off:0.3, dead:0.25, over:0.6, slow:0.34, fast:0.09, cam:420};
  let G = null, raf = 0, told = null;   // G {id, index, kind, was: the buttons down, w: the stick's own time, t}
  const pads = () => { try { return navigator.getGamepads ? [...navigator.getGamepads()].filter(p => p && p.connected !== false) : []; } catch (e){ return []; } };
  const kindOf = id => /054c|dualsense|dualshock|playstation|wireless controller/i.test(id || '') && !/xbox/i.test(id || '') ? 'ps' : 'xbox';
  // gone, or this page no longer the one in front: what it held is let go, and if it had the helm, so is that (core/16-helm.js helmSlip)
  function drop(){
    if (!G) return; G = null; HUI.side('kb', 0, 0); HUI.side('kh', 0, 0); const had = HUI.hand() === 'kontroll' && helmOn(); if (had) helmSlip(); if (kind !== 'tast') say(null);
    if (S.settings && S.settings.manual) toast(had ? L('Kontrolleren er koblet fra. Motoren står i fri.', 'The controller is disconnected. The engine is in neutral.') : L('Kontrolleren er koblet fra.', 'The controller is disconnected.')); HUI.show();
  }
  function take(p){
    if (p.mapping !== 'standard'){ if (told !== p.id){ told = p.id; toast(L('Nettleseren kjenner ikke knappene på denne kontrolleren. Prøv Chrome eller Edge.', 'The browser does not know this controller\'s buttons. Try Chrome or Edge.')); } return; }
    G = {id:p.id, index:p.index, kind:kindOf(p.id), was:p.buttons.map(b => b.pressed || b.value > PAD.off), w:0, t:performance.now()};
    toast(G.kind === 'ps' ? L('Kontrolleren er klar: R2 og L2 er gassen, venstre stikke er roret.', 'The controller is ready: R2 and L2 are the engine, the left stick the wheel.') : L('Kontrolleren er klar: RT og LT er gassen, venstre stikke er roret.', 'The controller is ready: RT and LT are the engine, the left stick the wheel.')); say(G.kind);
  }
  // one look at it, dt seconds after the last
  function poll(p, dt){
    const now = p.buttons.map((b, i) => { const v = Math.max(b.value || 0, b.pressed ? 1 : 0); return G.was[i] ? v > PAD.off : v > PAD.on; }), hit = i => now[i] && !G.was[i], ok = ready(), lk = helmLocked();
    const x = p.axes[0] || 0, cx = p.axes[2] || 0, cy = p.axes[3] || 0, lean = Math.abs(x), any = now.some((v, i) => v && !G.was[i]) || lean > PAD.dead;
    if (any || Math.abs(cx) > PAD.dead || Math.abs(cy) > PAD.dead){ if (typeof DOCK !== 'undefined' && DOCK.wake) DOCK.wake('kontroll'); if (ok || any && free()) say(G.kind); }
    if (hit(0) && free() && act()) HUI.hand('kontroll');
    else if (ok){
      const order = fn => { if (fn() !== false) HUI.hand('kontroll'); HUI.show(); };
      if (hit(7)) order(() => helmStepBy(1)); if (hit(6)) order(() => helmStepBy(-1)); if (hit(13)) order(() => helmOrder(0));
      if (hit(2)) order(() => helmWheel(0)); if (hit(3)) order(() => helmLock()); if (hit(1)) SND.horn(1); if (hit(11)) $('camBtn').click();
      if (lk) for (const [i, k] of [[4, -10], [5, 10], [14, -1], [15, 1]]) if (hit(i)) order(() => helmLockBy(k));
      // the wheel: the stick turns it, and it stays where the stick lets go
      if (lean > (lk ? PAD.over : PAD.dead)){ if ((G.w -= dt) <= 0){ const f = clamp((lean - PAD.dead) / (1 - PAD.dead), 0, 1); G.w = Math.max(0, G.w + PAD.slow + (PAD.fast - PAD.slow) * f); order(() => helmWheelBy(Math.sign(x))); } } else if (lean < PAD.dead) G.w = 0;
      const c = v => Math.abs(v) < PAD.dead ? 0 : (v - Math.sign(v) * PAD.dead) / (1 - PAD.dead); if ((c(cx) || c(cy)) && typeof G3 !== 'undefined' && G3.look) G3.look(c(cx) * PAD.cam * dt, c(cy) * PAD.cam * dt);
    }
    // (held: let go when the button is, or when something comes over the game)
    const n = helmThrusters(), b = ok && !lk && n ? (now[5] ? 1 : 0) - (now[4] ? 1 : 0) : 0, h = ok && !lk && n > 1 ? (now[15] ? 1 : 0) - (now[14] ? 1 : 0) : 0;
    if (b || h) HUI.hand('kontroll'); HUI.side('kb', b, 0); HUI.side('kh', 0, h);
    G.was = now;
  }
  function look(){
    raf = 0; if (!(S && S.settings && S.settings.manual)) return;   // (tick looks again when the game is there)
    const all = pads(), p = G && all.find(q => q.index === G.index && q.id === G.id);
    if (G && !p) drop(); if (!G && all.length){ const q = all.find(a => a.mapping === 'standard') || all[0]; take(q); }
    if (G && p){ const t = performance.now(), dt = Math.min(0.25, (t - G.t) / 1000); G.t = t; if (!document.hidden) poll(p, dt); }
    if (G) raf = requestAnimationFrame(look);
  }
  let seen = false;   // (the browser tells of a controller the first time a button is pressed on it)
  window.addEventListener('gamepadconnected', () => { seen = true; if (!raf) look(); });
  window.addEventListener('gamepaddisconnected', () => { if (G && !pads().some(q => q.index === G.index && q.id === G.id)) drop(); });
  // five times a second from HUI.tick: the setting turned on with a controller already there; the keys' letters where there is a mouse
  function tick(on){ if (!on) return; if (seen && !raf) look(); if (kind == null) say(typeof matchMedia === 'function' && matchMedia('(pointer:fine)').matches ? 'tast' : ''); }
  return {tick, get kind(){ return kind; }, get pad(){ return G; }, PAD};
})();
