// ---------- towing between players (Jonas 09.10.2026; supabase/migrations/20261009260000_tows.sql) ----------
// The one who needs help: with the boat broken down (adrift, engine stopped, aground), the Redning app has «Spør andre spillere om slep».
// Players within 30 nm see the ask on the chart and in their messages. When one takes it, she comes; when she has made the line fast,
// this boat follows her (status 'ptow', placed behind her as she reports, carried on along her heading between reports) until she moors,
// and then lies in that harbour. Free for the one towed. If nobody takes the ask in 20 minutes, or the one who took it has not come in
// 20 minutes, the rescue boat is called instead (as the plan said: the rescue boat as the fallback).
// The helper: a red mark «Trenger slep» on the chart (a tap gives the card with «Hjelp»), the same as a card on the board in the Oppdrag
// app (ui/05f-turer.js turAskCards, 30.10.2026), Autonav there, and «Ta slep» among the boat's
// buttons once she lies still within 150 m. Towing caps the speed and costs fuel as the tow trips do (03-simulation.js speedCap, fuelLph).
// Mooring in a harbour ends it, and the game pays PTOW_PAY when the server allows (once a day for the same player, three a day).
const PTOW_PAY = 25000, PTOW_WAIT = 20 * 60000, PTOW_BACK = 0.05;   // kr; real ms before the rescue boat; km behind the helper
// the reward by the way towed (16.11.2026, the economy check before the launch: two friends could make 25 000 kr by a tow of 200 m off
// the quay, three a day): 2 500 kr a nautical mile from where she lay to the harbour, nothing under one mile, at most PTOW_PAY
const PTOW_NM = 2500, ptowPay = nm => nm < 1 ? 0 : Math.min(PTOW_PAY, Math.round(nm * PTOW_NM / 100) * 100);
// (S.ptowH is the company's; the boat that made the line fast tows, not every boat the fleet loop binds: tilbakemelding #404. A tow
// made fast before the boat was kept goes with the boat you are aboard)
function ptowTowing(){ const H = S && S.ptowH; return !!(H && H.st === 'tow' && (H.vid || S.me || S.cur) === S.cur); }
// the towed boat each game minute: behind where the helper is now, carried on from her last report
function ptowStep(){
  const b = S.boat, t = S.ptow, h = t && t.h; if (!h) return;
  const dt = Math.min(60, Math.max(0, (Date.now() - h.at) / 1000)), km = (h.v || 0) * NM / 3600 * dt * GAME_RATE;
  const hx = h.x + Math.sin(h.hd) * km, hy = h.y - Math.cos(h.hd) * km;
  b.pos = {x:hx - Math.sin(h.hd) * PTOW_BACK, y:hy + Math.cos(h.hd) * PTOW_BACK}; b.heading = h.hd; b.v = h.v || 0;
}
const PTOW = (() => {
  const L = (no, en) => S.lang === 'no' ? no : en, esc = v => String(v == null ? '' : v).replace(/[&<>"]/g, c => ({'&':'&amp;', '<':'&lt;', '>':'&gt;', '"':'&quot;'})[c]);
  const cloudOn = () => typeof CLOUD !== 'undefined' && CLOUD.on && CLOUD.user && !(typeof isGuest === 'function' && isGuest());
  const distress = () => ['adrift', 'engine', 'aground'].includes(S.boat.status);
  const P = {open:[], busy:false, off:false, at:0, seen:{}, sel:null};
  // the helper lying still with the tow on (moored with her tow_done lost, or gone from the game): within LIE_KM of a harbour the tow
  // ended there after LIE_MS; at sea the line is let go after PTOW_WAIT (tilbakemelding #1416: left off the plant's quay for a day)
  const LIE_KM = 0.5, LIE_MS = 2 * 60000;
  // the other boat among the players' boats (core/05-vessels.js peerStates), the nearest to where she is said to be: for the line in 3D
  const peersHeard = peerStates, peerAt = (x, y) => { let best = null, bd = 0.5; for (const n of peersHeard()){ const d = dist(n.p, {x, y}); if (d < bd){ bd = d; best = n.id; } } return best; };
  // The boat in your tow whose player has closed the game: the server gives a player's boat for two minutes after her last report
  // (pos_world2), so she and the line were gone from the 3D view and the chart for the rest of the tow (tilbakemelding #2241). Until she
  // is heard again she is kept here among the players' boats, astern of yours (drawNPC lays her on the line, as it does one heard), as she
  // last looked; never heard in this session, she is the boat type peerStates falls back on. hidden: no traffic to the rules of the road
  // and Autonav (05e-sjovei.js sjvSkip), which would steer for the boat on her own line; the chart and the 3D view show her. NOPID: the tow was made with her not heard
  const NOPID = 'pslep'; let look = null;
  peerStates = function(){
    const out = peersHeard(); if (!ptowTowing()) return out;
    const H = S.ptowH, b = S.boat; if (!H.pid) H.pid = NOPID;
    const on = out.find(n => n.id === H.pid); if (on){ look = on; return out; }
    const o = look && look.id === H.pid ? look : {type:'sjark', vtype:'trebat', L:VESSELS.trebat.len, B:VESSELS.trebat.beam, liv:'', lk:'', ck:'', fs:0};
    const hd = b.heading || 0, back = 0.03 + (o.L + (BOAT.len || 7)) / 2000;
    out.push(Object.assign({}, o, {id:H.pid, name:peerBoat(H.boat), user:H.user ? peerName(H.user).slice(0, 20) : '', player:true, st:'out', hidden:true,
      p:{x:b.pos.x - Math.sin(hd) * back, y:b.pos.y + Math.cos(hd) * back}, hd, cog:hd, v:b.status === 'sailing' ? b.v || 0 : 0}));
    return out;
  };
  const nm = o => o && o.user ? peerName(o.user) : L('en spiller', 'a player'), bt = o => o && o.boat ? '«' + peerName(o.boat) + '»' : '';
  function rpc(fn, a){ return cloudRpc(fn, a).catch(e => { if (/ 404$/.test(e.message)) P.off = true; throw e; }); }
  // ---- the one who needs help
  function ask(){
    if (!cloudOn() || P.off || !distress()) return;
    rpc('tow_ask', {x:+S.boat.pos.x.toFixed(4), y:+S.boat.pos.y.toFixed(4)}).then(id => {
      if (!id) { toast(L('Fikk ikke sendt spørsmålet.', 'Could not send the ask.')); return; }
      S.ptow = {id:+id, t0:Date.now(), st:'ask'}; save();
      msg('Slep', 'Spørsmålet om slep er sendt til spillere i nærheten. Tar ingen det innen 20 minutter, kommer redningsskøyta.', 'The ask for a tow has gone to players near by. If nobody takes it within 20 minutes, the rescue boat comes.');
      if (typeof PHONE !== 'undefined' && PHONE.isOpen()) PHONE.render();
    }).catch(() => toast(L('Fikk ikke kontakt. Prøv igjen.', 'No connection. Try again.')));
  }
  function giveUp(why){
    const t = S.ptow; if (!t) return; S.ptow = null; rpc('tow_cancel', {id:t.id}).catch(() => {});
    if (S.boat.status === 'ptow'){ S.boat.status = 'adrift'; S.boat.v = 0; }
    if (why === 'rescue'){ msg('Slep', 'Ingen spiller kom i tide. Redningsskøyta er tilkalt.', 'No player came in time. The rescue boat is called.'); rescue(true); }
    save(); if (typeof refreshAll === 'function') refreshAll();
  }
  function onMine(m){
    const t = S.ptow, b = S.boat;
    // gone or called off (by the server, or a newer ask): back to waiting for help the old way
    if (!m || m.role !== 'needer' || m.id !== t.id || m.st === 'cancel'){ S.ptow = null; if (b.status === 'ptow'){ b.status = 'adrift'; b.v = 0; } return; }
    const o = m.other;
    if (m.st === 'ask' && Date.now() - t.t0 > PTOW_WAIT) return giveUp('rescue');
    if (m.st === 'come'){
      if (t.st !== 'come'){ t.st = 'come'; t.took = Date.now(); msg('Slep', nm(o) + ' kommer for å slepe deg' + (o && o.boat ? ' med ' + bt(o) : '') + '.', nm(o) + ' is coming to tow you' + (o && o.boat ? ' with ' + bt(o) : '') + '.'); }
      else if (Date.now() - (t.took || t.t0) > PTOW_WAIT) return giveUp('rescue');
      if (!distress() && b.status !== 'ptow') return giveUp();   // the engine came back by itself
    }
    // she has left the tow herself (the rescue boat called, «Sitter båten fast?»): not taken back into it at the next poll (#1416)
    if (m.st === 'tow' && b.status !== 'ptow' && (t.st === 'tow' || !distress())) return giveUp();
    if (m.st === 'tow' && o && o.x != null){
      if (b.status !== 'ptow'){ if (typeof helmOff === 'function') helmOff(); S.plan = null; b.status = 'ptow'; b.fishUntil = null; t.st = 'tow';
        msg('Slep', nm(o) + ' har tatt deg på slep.', nm(o) + ' has taken you in tow.'); }
      t.pid = peerAt(o.x, o.y) || t.pid;
      t.h = {x:o.x, y:o.y, hd:o.hd || 0, v:(o.age || 0) < 120 ? o.v || 0 : 0, at:Date.now() - Math.min(60, o.age || 0) * 1000};
    }
    if (m.st === 'tow' && b.status === 'ptow'){ const h = t.h;
      if (h && h.v > 0 && o && o.x != null) t.still = 0; else if (!t.still) t.still = Date.now();
      else { const lie = Date.now() - t.still, np = h ? nearestPort(h) : null;
        if (np && dist(np.p, h) < LIE_KM && lie > LIE_MS){ S.ptow = null; b.status = 'idle'; dock(np.id);
          const q = b.port !== np.id && portById(b.port);   // (a small yard that does not take her: dock laid her at the one that does)
          msg('Slep', nm(o) + ' har fortøyd i ' + np.name + ', og båten din ligger ' + (q ? 'i ' + q.name : 'der') + ' nå.', nm(o) + ' has moored in ' + np.name + ', and your boat lies ' + (q ? 'at ' + q.name : 'there') + ' now.');
          save(); if (typeof refreshAll === 'function') refreshAll(); return; }
        if (lie > PTOW_WAIT){ giveUp(); msg('Slep', 'Den som slepte deg, har ligget stille i 20 minutter, og slepet er sluppet. Du kan ringe etter redningsskøyta.', 'The one towing you has lain still for 20 minutes, and the tow is let go. You can call the rescue boat.'); return; }
      }
    }
    if (m.st === 'done' && m.port && portById(m.port)){
      S.ptow = null; b.status = 'idle'; dock(m.port); const pt = portById(b.port);
      msg('Slep', nm(o) + ' slepte deg inn til ' + pt.name + '. Takk for hjelpen!', nm(o) + ' towed you in to ' + pt.name + '. Thanks for the help!');
      if (typeof refreshAll === 'function') refreshAll();
    }
  }
  // ---- the helper
  function take(o){
    if (!cloudOn() || !o) return;
    rpc('tow_take', {id:o.id}).then(r => {
      if (r !== 'ok'){ toast(r === 'taken' ? L('Noen andre har alt tatt slepet.', 'Someone else has already taken the tow.') : L('Du kan ikke ta dette slepet nå.', 'You cannot take this tow now.')); return; }
      S.ptowH = {id:o.id, st:'come', x:o.x, y:o.y, user:o.user, boat:o.boat}; save(); close();
      msg('Slep', 'Du har tatt slepet for ' + nm(o) + ' ' + bt(o) + '. Gå dit, ligg stille nær båten og trykk «Ta slep».', 'You have taken the tow for ' + nm(o) + ' ' + bt(o) + '. Go there, lie still near the boat and tap «Take the tow».');
      if (typeof leiaTo === 'function'){ if (typeof openPlotter === 'function') openPlotter(); leiaTo({x:o.x, y:o.y}); }
    }).catch(() => toast(L('Fikk ikke kontakt. Prøv igjen.', 'No connection. Try again.')));
  }
  function hook(){
    const H = S.ptowH, vid = S.cur; if (!H) return;
    rpc('tow_hook', {id:H.id}).then(r => {
      if (r === 'ok'){ H.st = 'tow'; H.vid = vid; H.pid = peerAt(H.x, H.y); save(); msg('Slep', 'Slepet er festet. Gå til en havn og fortøy, så er jobben gjort. Farten er begrenset mens du sleper.', 'The tow is made fast. Go to a harbour and moor, and the job is done. Your speed is limited while towing.'); if (typeof refreshAll === 'function') refreshAll(); }
      else toast(r === 'far' ? L('Du må ligge nærmere båten.', 'You must lie closer to the boat.') : L('Slepet finnes ikke lenger.', 'The tow is gone.'));
    }).catch(() => toast(L('Fikk ikke kontakt. Prøv igjen.', 'No connection. Try again.')));
  }
  function drop(){
    const H = S.ptowH; if (!H) return; S.ptowH = null; save(); rpc('tow_cancel', {id:H.id}).catch(() => {});
    msg('Slep', 'Du ga fra deg slepet. Andre kan ta det.', 'You gave up the tow. Others can take it.'); if (typeof refreshAll === 'function') refreshAll();
  }
  // moored in a harbour with a tow (core/05-vessels.js dock): the boat that tows, not another of the fleet
  function docked(pid){
    const H = S.ptowH; if (!ptowTowing()) return;
    rpc('tow_done', {id:H.id, port:String(pid)}).then(r => {
      S.ptowH = null; save(); if (!r || !r.ok) return;
      const pt = portById(pid), who = nm(H) + ' ' + bt(H), pay = ptowPay(pt && H.x != null ? dist({x:H.x, y:H.y}, pt.p) / NM : 0);
      if (r.pay && pay > 0){ book('annet', pay, 'Slep av en annen båt', 'Towing another boat'); if (typeof achAdd === 'function') achAdd('ptow');
        msg('Slep', 'Du slepte ' + who + ' inn til ' + (pt ? pt.name : 'havn') + '. Belønning ' + kr(pay) + '.', 'You towed ' + who + ' in to ' + (pt ? pt.name : 'harbour') + '. Reward ' + kr(pay) + '.'); }
      else if (r.pay) msg('Slep', 'Du slepte ' + who + ' inn til ' + (pt ? pt.name : 'havn') + '. Takk! Belønningen gis for slep på minst én nautisk mil.', 'You towed ' + who + ' in to ' + (pt ? pt.name : 'harbour') + '. Thanks! The reward is for tows of at least one nautical mile.');
      else msg('Slep', 'Du slepte ' + who + ' inn til ' + (pt ? pt.name : 'havn') + '. Takk! (Belønningen gis én gang i døgnet for samme spiller, og for tre slep i døgnet.)', 'You towed ' + who + ' in to ' + (pt ? pt.name : 'harbour') + '. Thanks! (The reward is given once a day for the same player, and for three tows a day.)');
      if (typeof refreshAll === 'function') refreshAll();
    }).catch(() => {});
  }
  function onMineH(m){
    const H = S.ptowH; if (!m || m.role !== 'helper' || m.id !== H.id){ if (!m || m.id === H.id){ S.ptowH = null; msg('Slep', 'Slepet ble avlyst.', 'The tow was called off.'); } return; }
    if (m.other && m.other.x != null && (m.other.age || 0) < 180){ H.x = m.other.x; H.y = m.other.y; if (H.st === 'tow' && (!H.pid || H.pid === NOPID)) H.pid = peerAt(H.x, H.y) || H.pid; }
    // moored with the tow on and her tow_done lost (no connection, or moored on the shared clock before the cloud was up): sent again (#1416)
    if (H.st === 'tow' && S.boat.status === 'port' && S.boat.port) docked(S.boat.port);
  }
  // the dock's «Ta slep» (ui/10c-dock.js): lying still within 150 m of the boat
  function dockItem(I){
    const H = S.ptowH, b = S.boat; if (!H || H.st !== 'come' || !(b.status === 'idle' || b.status === 'fishing') || (b.v || 0) > 1.5) return null;
    if (dist(b.pos, {x:H.x, y:H.y}) > 0.15) return null;
    return I('ptow', 'hjelp', 'Ta slep', 'Take the tow', {run:hook, pri:true});
  }
  // the asks from members of my fiskarlag (the ids LAG2 last got): marked «Fra laget» in the chart and on the card
  function lagMark(){ const ids = typeof LAG2 !== 'undefined' && LAG2.towIds ? LAG2.towIds() : []; for (const o of P.open) o.lag = ids.includes(o.id); }
  // ---- the polling
  function tick(){
    if (!S || !S.boat || !cloudOn() || P.off || P.busy || (typeof document !== 'undefined' && document.hidden)) return;   // (!S: signed in, the map still loading, ui/11-boot.js)
    if (S.ptow && S.ptow.id){ P.busy = true; rpc('tow_mine', {}).then(onMine).catch(() => {}).finally(() => { P.busy = false; }); return; }
    if (S.ptowH && S.ptowH.id){ P.busy = true; rpc('tow_mine', {}).then(onMineH).catch(() => {}).finally(() => { P.busy = false; }); return; }
    if (Date.now() - P.at < 30000 || S.boat.status === 'port' || distress()) { if (S.boat.status === 'port') P.open = []; return; }
    P.busy = true; P.at = Date.now();
    rpc('tow_open', {x:+S.boat.pos.x.toFixed(3), y:+S.boat.pos.y.toFixed(3), r:30 * NM}).then(list => {
      P.open = Array.isArray(list) ? list : []; lagMark();
      // (a call from a member of her fiskarlag is said so, ui/10x-lag.js towFetch, steg 205: the lag's calls are asked for first, so the
      // message of a call seen for the first time has it too)
      const say = () => { lagMark(); for (const o of P.open) if (!P.seen[o.id]){ P.seen[o.id] = 1; const d = dist(S.boat.pos, o);
        msg(o.lag ? 'Slep · Fra laget' : 'Slep', nm(o) + ' ' + bt(o) + ' trenger slep ' + fmt(d / NM, 1) + ' nm unna. Belønning opptil ' + kr(PTOW_PAY) + ' (' + kr(PTOW_NM) + ' per nautisk mil). Trykk på merket i kartet eller på tavla i Oppdrag-appen for å hjelpe.', nm(o) + ' ' + bt(o) + ' needs a tow ' + fmt(d / NM, 1) + ' nm away. Reward up to ' + kr(PTOW_PAY) + ' (' + kr(PTOW_NM) + ' a nautical mile). Tap the mark on the chart or the board in the Orders app to help.'); }
        if (typeof renderDyn === 'function' && document.body.classList.contains('vplot')) renderDyn(); };
      if (P.open.length && typeof LAG2 !== 'undefined' && LAG2.towFetch) LAG2.towFetch(say); else say();
    }).catch(() => {}).finally(() => { P.busy = false; });
  }
  // ---- the chart: the asks near, and the card
  function svg(u){
    const g = [], list = P.open.slice(); if (S.ptowH && S.ptowH.st === 'come') list.push({id:S.ptowH.id, x:S.ptowH.x, y:S.ptowH.y, user:S.ptowH.user, boat:S.ptowH.boat, mine:true});
    for (const o of list){ const s = 6 * u;
      g.push('<path d="M' + o.x + ',' + (o.y - s) + 'l' + (s * 0.9) + ',' + (s * 1.5) + 'h' + (-s * 1.8) + 'z" class="ptow' + (o.mine ? ' mine' : '') + '" stroke-width="' + (1.4 * u) + '"/>');
      g.push(txt({x:o.x + 8 * u, y:o.y + 4 * u}, (o.mine ? L('Slep: ', 'Tow: ') : (o.lag ? L('Fra laget · ', 'From the club · ') : '') + L('Trenger slep: ', 'Needs a tow: ')) + esc(o.boat ? peerName(o.boat) : nm(o)), 'lbl-ptow', 10.5 * u, 'stroke-width="' + (2.5 * u) + '"')); }
    return g.join('');
  }
  const card = (() => { if (typeof document === 'undefined') return null; const c = document.createElement('div'); c.id = 'ptCard'; c.hidden = true; const a = document.getElementById('aisCard'); if (a) a.after(c); return c; })();
  function close(){ P.sel = null; if (card) card.hidden = true; }
  function open(o){
    P.sel = o; const mine = !!o.mine, d = dist(S.boat.pos, o);
    card.innerHTML = '<div class="ai-h"><b>' + (mine ? L('Ditt slep', 'Your tow') : L('Trenger slep', 'Needs a tow')) + '</b><button type="button" data-p="x" aria-label="' + L('Lukk', 'Close') + '">×</button></div>' +
      '<div class="ai-t">' + (o.lag && !mine ? '<b class="lg-fra">' + L('Fra laget', 'From the club') + '</b> ' : '') + esc(nm(o)) + ' ' + esc(bt(o)) + ' · ' + fmt(d / NM, 1) + ' nm</div>' +
      '<div class="ai-t">' + (mine ? L('Ligg stille nær båten og trykk «Ta slep».', 'Lie still near the boat and tap «Take the tow».') : L(kr(PTOW_NM) + ' per nautisk mil, opptil ' + kr(PTOW_PAY) + ', når du har slept båten til en havn.', kr(PTOW_NM) + ' a nautical mile, up to ' + kr(PTOW_PAY) + ', when you have towed the boat to a harbour.')) + '</div>' +
      '<div class="pin-b">' + (mine ? '<button type="button" data-p="go">' + L('Rute dit', 'Route there') + '</button><button type="button" data-p="drop">' + L('Gi fra deg', 'Give up') + '</button>'
        : '<button type="button" data-p="take"' + (S.ptowH ? ' disabled' : '') + '>' + L('Hjelp', 'Help') + '</button>') + '</div>';
    card.hidden = false;
    card.onclick = e => { const b = e.target.closest('[data-p]'); if (!b || b.disabled) return; const k = b.dataset.p;
      if (k === 'x') close(); else if (k === 'take') take(o); else if (k === 'drop'){ close(); drop(); } else if (k === 'go'){ close(); leiaTo({x:o.x, y:o.y}); } };
  }
  function tap(mp, rr){
    const list = P.open.slice(); if (S.ptowH && S.ptowH.st === 'come') list.push({id:S.ptowH.id, x:S.ptowH.x, y:S.ptowH.y, user:S.ptowH.user, boat:S.ptowH.boat, mine:true});
    let best = null, bd = rr * 1.2; for (const o of list){ const d = dist(o, mp); if (d < bd){ bd = d; best = o; } }
    if (!best){ if (P.sel) close(); return false; }
    open(best); return true;
  }
  // the Redning app's card (ui/05-phone.js redning)
  function card4phone(){
    if (!cloudOn() || P.off) return '';
    const t = S.ptow;
    if (t){ const left = Math.max(0, Math.ceil((PTOW_WAIT - (Date.now() - (t.st === 'come' ? t.took || t.t0 : t.t0))) / 60000));
      return '<div class="ph-card"><h4>' + L('Slep fra en annen spiller', 'Tow from another player') + '</h4><p>' + (t.st === 'tow' ? L('Du er på slep. Båten følger den som sleper deg til havn.', 'You are under tow. The boat follows the one towing you to harbour.')
        : t.st === 'come' ? L('En spiller er på vei til deg. Kommer hun ikke innen ' + left + ' min, tilkalles redningsskøyta.', 'A player is on the way to you. If she has not come within ' + left + ' min, the rescue boat is called.')
        : L('Venter på at noen tar slepet. Om ' + left + ' min tilkalles redningsskøyta.', 'Waiting for someone to take the tow. In ' + left + ' min the rescue boat is called.')) + '</p>' +
        (t.st !== 'tow' ? '<button class="ph-btn alt" data-pa="ptCancel">' + L('Avbryt spørsmålet', 'Cancel the ask') + '</button>' : '') + '</div>';
    }
    if (!distress()) return '';
    return '<div class="ph-card"><h4>' + L('Spør andre spillere', 'Ask other players') + '</h4><p>' + L('Spillere innenfor 30 nm får se at du trenger slep. Det er gratis for deg. Tar ingen det innen 20 minutter, kommer redningsskøyta.', 'Players within 30 nm see that you need a tow. It is free for you. If nobody takes it within 20 minutes, the rescue boat comes.') +
      '</p><button class="ph-btn p" data-pa="ptAsk">' + L('Spør om slep', 'Ask for a tow') + '</button></div>';
  }
  function act(a){ if (a === 'ptAsk') ask(); else if (a === 'ptCancel') giveUp(); return false; }
  setInterval(tick, 15000);
  return {ask, giveUp, take, hook, drop, docked, dockItem, svg, tap, card4phone, act, tick, _P:P};
})();
