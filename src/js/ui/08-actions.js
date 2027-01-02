// actions
panel.addEventListener('pointerdown', () => { pressHold = true; });
// a swipe that scrolls the panel ends in pointercancel, not pointerup, and the panel shall go on showing the clock after it too
for (const k of ['pointerup', 'pointercancel']) window.addEventListener(k, () => { setTimeout(() => { pressHold = false; }, 250); });
panel.addEventListener('click', e => { const el = e.target.closest('[data-act]'); if (el && !el.disabled) doAct(el); });
// a leg is Autonav's when it ends at a point Autonav put there (the fairway, a way round, a harbour's way out or in), as runAground's
// «how» reads it (core/01-world.js); its legs may count on the tide, which the yellow of the route list does not
function autonavLeg(w){ return !!(w && (w.leia || w.obs || w.auto)); }
// the leg into stop i is Autonav's when it ends at a point it put there, or begins at one: the last leg into the player's own stop
// after Autonav's way (draftToLeia keeps the stop as it is). It was counted as the player's, yellow, and she was put aground 4 m after
// Autonav's last point into Rørvik, tilbakemelding #155, 17.11.2026
// (not when the stop itself lies shallower than the safe depth: a stop the player put there on purpose, a ground of 2 m, is the player's
// risk to take, asked about and marked as before; the independent check 18.11.2026)
function autonavLegAt(D, i){ if (autonavLeg(D[i])) return true; if (!(i > 0 && autonavLeg(D[i - 1]))) return false;
  let d = Infinity; try { d = depthF(D[i]); } catch (e){} return !(d < safeDepth()); }
// the queue holds her at the quay: the freight going aboard or ashore, the crew's work or the yard's (05-vessels.js vesselStep waits for it
// on a planned departure). Every way off the quay asks this: «Start», «Gå nå», «Returner samme vei», «Kjør dit» (05f-turer.js turSail)
// and «Kast loss» at the helm (10d-helm.js); before, the last two did not, and the loading and landing jobs went to sea and stood there (Discord 02.12.2026)
function jobsHold(){
  if (S.boat.status !== 'port' || !jobsLive().length) return false;   // (a crew job on pause does not hold her: 06-services.js jobHeld)
  const L = (no, en) => S.lang === 'no' ? no : en;
  toast(jobsFreight() ? L('Lasta er ikke på plass før kl. ' + hm((jobsDone() || S.t) / 60) + '.', 'The freight is not in place until ' + hm((jobsDone() || S.t) / 60) + '.') : t(jobsCrewOnly() ? 'crew_busy' : 'yard_busy', hm((jobsDone() || S.t) / 60)));
  return true;
}
// The rest of your own route becomes the draft again when you stop her under way, or stop the fishing at one of its places (07.12.2026,
// a player's wish on Discord: «Når man har plottet en rute og satt båten på kurs … men har glemt å legge til losseplass, kan dere legge
// til muligheten for å legge til flere punkt på den eksisterende ruten?»). Before, the stop threw the route away, and the places still
// ahead had to be drawn again. As a draft the rest is changed with the tools there are (a point more, Autonav, move, delete, the bin),
// and «Kast loss» takes her on. Not the plan's trips, a way back or to shelter, a planned departure, the man overboard or the first trip.
function routeRest(skip){
  const pl = S.plan; if (!pl || pl.ops || pl.returning || pl.mob || pl.halt || pl.depAt || S.draft.length || tutOn()) return null;
  // (skip: the plain points the easing off passes; a place with fishing hours, a gear act or a harbour is kept though it is that near)
  const rest = pl.wps.slice(pl.idx).filter((w, i) => i >= (skip || 0) || w.fish > 0 || w.act || w.port).map(w => ({...w})); return rest.length ? {wps:rest, speed:pl.speed, full:!!pl.full} : null;
}
function routeKeep(rest){
  if (!rest || S.draft.length) return;
  S.draft = rest.wps; if (rest.speed) S.draftSpeed = rest.speed; S.draftFull = rest.full; S.draftDep = null; if (typeof draftForget === 'function') draftForget();
  log('Resten av ruta ligger i kartet. Legg til eller endre punkter, og kast loss igjen når du vil.', 'The rest of the route lies on the chart. Add or change points, and cast off again when you like.');
  if (typeof routeChanged === 'function') routeChanged();
}
function doAct(el, checkedPlot){
  const act = el.dataset.act, i = +el.dataset.i, b = S.boat, L = (no, en) => S.lang === 'no' ? no : en;
  if (act === 'gset' || act === 'ghaul' || act === 'gstop') gearDoAct(act, el);
  // every change to the draft is a step in the route history (03b-route.js)
  else if (act === 'gwp'){ draftEdit(() => gearDoAct(act, el)); const rb = ruWpMsg(S.draft[i]); if (rb) toast(rb); }
  // − and + beside the speed slider: one knot a tap, the same path as dragging it
  else if (act === 'spdstep'){ const r = $(el.dataset.id); if (r){ r.value = clamp(+r.value + +el.dataset.d, +r.min, +r.max); panelInput({target:r}); panelChange({target:r}); } return; }
  else if (act === 'fp' || act === 'fm'){ const w = S.draft[i], f0 = w ? w.fish || 0 : 0; draftEdit(() => { if (w) w.fish = clamp((w.fish || 0) + (act === 'fp' ? 1 : -1), 0, 12); });
    if (w && !f0 && w.fish > 0){ const rb = ruWpMsg(w); if (rb) toast(rb + L(' Båten vil vente der uten å fiske.', ' The boat will wait there without fishing.')); } }
  else if (act === 'rm') draftEdit(() => draftRemove(i));
  else if (act === 'undo') draftUndo();
  else if (act === 'redo') draftRedo();
  else if (act === 'clear') draftEdit(() => { S.draft = []; });
  else if (act === 'start'){
    if (!S.draft.length || !['port', 'idle'].includes(b.status)) return;
    if (!tutAllow('start') || planOn() && LEIA_BUSY) return;
    const plotted = planOn() && S.draft.some(w => w.leia || w.bane);
    if (plotted && (!checkedPlot || checkedPlot !== draftPlotCurrent())) return draftPlotStart(el, draftPlotCurrent());
    if (!el.dataset.ruok && !tutOn()){ const bad = S.draft.map((w, k) => [k, ruWpMsg(w)]).filter(x => x[1]);
      if (bad.length){ modal('<h3>' + L('Reglene stopper båten på ruta', 'The rules stop the boat on the route') + '</h3>' + bad.map(([k, m]) => '<p class="bad"><b>' + wpName(wpNos(S.draft)[k]) + ':</b> ' + m + '</p>').join('') +
        '<p class="note">' + L('Der venter båten uten å fiske eller sette redskap. Flytt punktet, eller kast loss likevel.', 'There the boat waits without fishing or setting gear. Move the point, or cast off anyway.') + '</p>' +
        '<div class="btns"><button class="btn primary" data-close>' + L('Endre ruta', 'Change the route') + '</button><button class="btn" id="ruGo">' + L('Kast loss likevel', 'Cast off anyway') + '</button></div>');
        $('ruGo').onclick = () => { $('modal').hidden = true; doAct({dataset:{act:'start', ruok:'1'}, disabled:false}); }; return; } }
    // yellow legs (the drawn legs over water shallower than the safe depth or close by rocks, draftHazards): on those she does not
    // steer round a shoal and can ground (core/05-vessels.js sailReplan). Before 17.11.2026 only a line in the route panel said so, and
    // two new players grounded on such legs on the first day (#122-#124; Jonas: «varsler bedre ved start av utrygge ruter»): now the
    // start asks, with Autonav's safe way through the same stops as the first choice
    // (only from the button itself: code that starts a route, the tests among them, passes a plain object and is not asked)
    // (Autonav's own yellow legs are not asked about: the dialog would only offer Autonav again, and on them she is held back and taken
    // round, see autonavLeg; tilbakemelding #126)
    if (!el.dataset.hzok && !tutOn() && typeof Element !== 'undefined' && el instanceof Element){ const sd = safeDepth(), bad = draftHazards().map((q, k) => [q, k]).filter(x => x[0].unsafe && !autonavLegAt(S.draft, x[1]));
      if (bad.length){ modal('<h3>' + L('Ruta går over grunt vann', 'The route crosses shallow water') + '</h3>' +
        '<p class="warn">' + bad.slice(0, 4).map(([q, k]) => L('Etappe ', 'Leg ') + legName(k) + ' (' + [q.minD < sd ? fmt(q.minD, 1) + ' m' : '', q.rocks ? L('skjær', 'rocks') : ''].filter(Boolean).join(', ') + ')').join(', ') + (bad.length > 4 ? ' …' : '') + '</p>' +
        '<p>' + L('På de gule etappene er det grunnere enn sikker dybde (' + sd + ' m) eller skjær tett ved. Der styrer ikke båten unna grunner selv, og hun kan gå på grunn.', 'On the yellow legs the water is shallower than the safe depth (' + sd + ' m) or there are rocks close by. There the boat does not steer clear of shoals herself, and she can run aground.') + '</p>' +
        '<p class="note">' + L('Autonav kan legge ruta i trygt vann gjennom de samme stoppene.', 'Autonav can lay the route in safe water through the same stops.') + '</p>' +
        '<div class="btns"><button class="btn primary" id="hzLeia">' + L('La Autonav legge ruta', 'Let Autonav lay the route') + '</button><button class="btn" data-close>' + L('Endre ruta selv', 'Change it myself') + '</button><button class="btn" id="hzGo">' + L('Kast loss likevel', 'Cast off anyway') + '</button></div>');
        $('hzLeia').onclick = () => { $('modal').hidden = true; draftToLeia(); };
        $('hzGo').onclick = () => { $('modal').hidden = true; doAct({dataset:{act:'start', ruok:'1', hzok:'1'}, disabled:false}); }; return; } }
    if (!meAboard() && !crewAboard().length){ toast(L(...noCrewText())); return; }
    const later = S.draftDep && S.draftDep > S.t ? S.draftDep : null;
    if (!later && jobsHold()) return;
    // (unsafe: only the player's own yellow legs, not Autonav's: its legs may count on the tide, which the yellow of the route list does
    // not, and on such a leg she was put aground on a skerry instead of held back and taken round it, as on any leg Autonav made
    // (05-vessels.js sailReplan, 16b-dyn.js); a leg is Autonav's when it ends at a point it put there (the fairway, a way round, a
    // harbour's way out or in), as runAground's «how» reads it (core/01-world.js). Tilbakemelding #126, 17.11.2026, Røst, in the first trip)
    S.plan = {wps:S.draft.map(w => ({...w})), idx:0, speed:S.draftSpeed, full:!!S.draftFull, returning:false, depAt:later, unsafe:draftHazards().map((h, i) => h.unsafe && !autonavLegAt(S.draft, i)), from:{x:b.pos.x, y:b.pos.y}};
    if (plotted){ S.plan.b2 = checkedPlot.b2; DRAFT_PLOT = null; }
    else if (planOn()) S.plan.manual = true;   // an explicit drawing, including «Cast off anyway»
    S.draft = []; S.draftDep = null; draftForget();
    if (later) log('Avgang planlagt ' + dayStr(later / 60) + ' kl. ' + hm(later / 60) + '.', 'Departure planned for ' + dayStr(later / 60) + ' at ' + hm(later / 60) + '.');
    else { if (b.status === 'idle') log('Ny rute satt.', 'New route set.'); depart();
      // (the wind's turn-back setting is gone, 17.11.2026: nothing to say about it at departure)
    }
    // the chart plotter stays open: the skipper goes back to 3D himself (the user's wish 02.10.2026)
  }
  else if (act === 'depnow'){ if (!S.plan) return; if (jobsHold()) return; if (!meAboard() && !crewAboard().length){ toast(L(...noCrewText())); return; } depart(); if (!G3.isActive()) G3.show(true, true); }
  else if (act === 'cn'){ S.settings.chartNight = el.dataset.m; renderBase(); scheduleStatic(); if (typeof MINIP !== 'undefined') MINIP.key = ''; }
  else if (act === 'rl'){ S.settings.ruleLayer = el.dataset.m === 'on'; renderBase(); scheduleStatic(); paintChart(1); }
  else if (act === 'cm'){ const m = el.dataset.m; if (m === 'fish' && !S.equip.plotter){ toast(t('need_plotter')); PHONE.open('utstyrb'); return; } S.settings.chart = m; renderBase(); scheduleStatic(); }
  else if (act === 'echo' || act === 'sonar'){ S.settings[act] = el.dataset.on === '1'; heatReset(); if (typeof heatPaint === 'function') heatPaint(); INSTR.show(); }
  else if (act === 'radar'){ S.settings.radar = el.dataset.on === '1'; if (typeof radarPaint === 'function') radarPaint(); }   // (steg 181: the radar's picture on the chart)
  else if (act === 'hsp'){ S.settings.heatSp = el.dataset.s; if (typeof heatPaint === 'function') heatPaint(true); }
  else if (act === 'sd-' || act === 'sd+'){ S.settings.safeDepth = clamp(safeDepth() + (act === 'sd+' ? 1 : -1), 1, 30); hzCache.k = ''; renderBase(); scheduleStatic(); }
  else if (act === 'jigg'){ window.JIGG.toggle(); renderActs(); return; }
  else if (act === 'pub'){ PUB3.open(); return; }
  else if (act === 'target'){ if (kveiteClosed(S.t / 60)){ S.target = 'mix'; toast(L('Kveita er fredet fra 20. desember til og med 20. april.', 'Halibut is closed from 20 December to 20 April.')); } else S.target = S.target === 'kveite' ? 'mix' : 'kveite'; renderActs(); return; }
  else if (act === 'depcancel'){ S.plan = null; log('Avgangen er avlyst.', 'Departure cancelled.'); }
  else if (act === 'stop'){
    if (S.plan && typeof DSB_ERRTRAP !== 'undefined') DSB_ERRTRAP.spor('autonav-stopp');   // (steg 260 FS3: the trace, errtrap.js)
    // on a route she slacks off and stops a little ahead on it (core haltPlan); by hand, or already slacking off, she stops here.
    // Held while the anchor comes up (06e-anchor.js), she has no way on: she stops at once and the anchor goes on coming up
    // (tilbakemelding #120: the route waited for the anchor, and «Stopp båten» only made a halt that waited for it too)
    // (and at once, with no easing off, where she lies waiting for a way round shallow water, or where the easing off itself would run onto
    // land or a shoal: before, the net under Autonav took her round that too, «Går videre» after «Stopp», up against the shore again, and
    // every further tap did nothing while she was easing off; discord:97, 30.12.2026)
    const held = !!b.anch; let h = !held && !helmOn() && S.plan && !S.plan.halt && !S.plan.replan ? haltPlan(G3.haltNeed()) : null;
    if (h) try { if (h.wps.some((w, k) => groundCheck(k ? h.wps[k - 1] : b.pos, w))) h = null; } catch (e){}   // (the map not in: she eases off as always)
    const rest = routeRest(h ? h.wps.length - 1 : 0);   // (the points the easing off passes are behind her when she lies still)
    if (h){ S.plan = h; log('Slakker av og stopper.', 'Easing off to a stop.'); routeKeep(rest); }
    else { S.plan = null; helmOff(); b.status = 'idle'; b.v = 0; log('Stoppet båten.', 'Stopped the boat.'); routeKeep(rest); }
  }
  else if (act === 'retrace'){ if (tutOn() || jobsHold()) return; startReturn(false); }   // (from the quay too, the independent check 02.12.2026)
  else if (act === 'tow') rescue(true);
  else if (act === 'fh+' || act === 'fh-') S.fishPlanH = clamp(S.fishPlanH + (act === 'fh+' ? 1 : -1), 1, 12);
  else if (act === 'startfish'){
    if (!vesselJigs()){ toast(L('Et havfiskefartøy fisker ikke med juksa.', 'An ocean vessel does not fish with the jig.')); return; }
    // there is no rod: without a hand jig, reels or halibut gear for halibut nobody can fish
    if (!b.gear && !(S.equip && S.equip.jukse > 0) && !(S.target === 'kveite' && b.kgear)){ toast(L('Du har ingen juksa. Kjøp håndjuksa i butikken på kaia.', 'You have no jig. Buy a hand jig in the shop on the quay.')); return; } { const rb = ruBlockMsg({p:b.pos, len:BOAT.len, gear:'juksa', sp:S.target === 'kveite' ? 'kveite' : null, hand:!(S.equip && S.equip.jukse > 0)}); if (rb){ toast(rb); return; } } b.status = 'fishing'; b.fishUntil = S.t + S.fishPlanH * 60; log('Starter fiske i ' + S.fishPlanH + ' t.', 'Fishing for ' + S.fishPlanH + ' h.'); }
  else if (act === 'planedit'){ const pl = S.plan; if (b.status !== 'fishing' || !pl || pl.ops || pl.returning || pl.mob || pl.halt || pl.depAt || tutOn()) return; const rest = routeRest(0); S.plan = null; if (rest) routeKeep(rest); else if (typeof routeChanged === 'function') routeChanged(); }   // (the route's rest, or none on its last place, as the draft while she fishes on: fishUntil stands, and she lies still after it; the independent check 12.12.2026)
  else if (act === 'tralset'){ trwSetStart(); return; }   // the tow drawn in the chart (ui/03i-trawl.js)
  else if (act === 'stopfish'){ if (b.gop) gopAbort('stop'); const rest = routeRest(0); b.fishUntil = S.t; S.plan = null; endFishing('done'); routeKeep(rest); }
  else if (act === 'deckstop'){ if (b.status === 'fishing'){ b.deckStop = true; log('Stopper fisket for å sløye og ise.', 'Stopping fishing to gut and ice.'); } }
  else if (act === 'deckgo'){ b.deckStop = false; b.deckEnd = null; }
  else if (act === 'sell'){ if (!tutAllow('sell')) return; if (berthKind(b) === 'naust'){ toast(L(NAUST_SAIL[0], NAUST_SAIL[1])); return; } if (!mottakOpen(S.t / 60)){ toast(L('Mottaket er stengt. Det åpner ', 'The plant is closed. It opens ') + mottakWhen(S.t / 60, S.lang === 'no') + '.'); return; } startLanding(false); }
  else if (act === 'landq0'){ landQueueEnd(); toast(L('Du gikk ut av køen. Fisken er fortsatt om bord.', 'You left the queue. The fish is still aboard.')); }
  else if (act === 'landgo'){ const q = portById(el.dataset.pid); if (!q) return; landQueueEnd(); if (typeof DOCK !== 'undefined' && DOCK.close) DOCK.close(); if (S.draft.length) draftEdit(() => { S.draft = []; }); openPlotter(); view.cx = q.p.x; view.cy = q.p.y;
    toast(L('Autonav til ' + q.name + ', ' + fmt(dist(b.pos, q.p) / NM, 1) + ' nm. Trykk «Kast loss» når ruta ligger.', 'Autonav to ' + q.name + ', ' + fmt(dist(b.pos, q.p) / NM, 1) + ' nm. Tap «Cast off» once the route is there.'), 8000); setTimeout(() => leiaTo({x:q.p.x, y:q.p.y}), 450); return; }
  else if (act === 'rest'){ const why = restStart(); if (why){ toast(L(why[0], why[1])); return; } }
  else if (act === 'restend') restEnd();
  else if (act === 'fuel'){ if (berthKind(b) === 'naust'){ toast(L(NAUST_SAIL[0], NAUST_SAIL[1])); return; }
    // (no money and too little in the tank for a trip out and in: that much on credit, fuelTabL in core/02-species-gear.js)
    const tab = fuelTabL(); if (!tab && spendable() <= 0){ toast(BOAT.cls === 'hav' ? t('no_cash') : L('Ikke nok penger, men tanken holder til en kort tur. Lever fisk først.', 'Not enough money, but the tank lasts for a short trip. Land some fish first.')); return; }
    if (startFueling(false) && tab) toast(L('Du får ' + fmt(tab, 0) + ' L, nok til en tur ut og inn. Det pengene ikke rekker til, er på kreditt, og neste levering dekker det.', 'You get ' + fmt(tab, 0) + ' L, enough for a trip out and in. What the money does not last to is on credit, and the next landing covers it.'), 7000); }
  else if (act === 'ice'){ const why = shopBuy('ice', +el.dataset.kg || 50); if (why){ toast(L(why[0], why[1])); return; } }
  else if (act === 'gear' || act === 'kgear'){ PHONE.open('fiske'); return; }
  else if (act === 'reset'){ if (confirm(t('reset_q'))){ const lang = S.lang; S = newState(); S.lang = lang; S.op = 0; S.draft = []; draftForget(true); ensureFleet(); LETTER.read = true; save(); refreshAll(); if (typeof PHONE !== 'undefined' && PHONE.show) PHONE.show(false); showIntro(); } return; }
  renderPanel(); renderDyn(); renderHud(); renderClock(); renderActs(); renderRouteTools(); save();
}
function panelInput(e){
  // (the top step is «Full fart»: the top speed she has now, and it follows it, core speedPin)
  if (e.target.id === 'spd'){ const v = +e.target.value; S.draftFull = v >= spdTop(); S.draftSpeed = S.draftFull ? BOAT.vmax : v; $('spdOut').textContent = spdTxt(S.draftSpeed, S.draftFull) + ', ' + t('lpnm', fmt(fuelLph(S.draftSpeed, windAt(S.t / 60)) / S.draftSpeed, 2)); }
  if (e.target.id === 'spdLive' && S.plan){ const v = +e.target.value; S.plan.full = v >= spdTop(); S.plan.speed = S.plan.full ? BOAT.vmax : v; $('spdLiveOut').textContent = spdTxt(S.plan.speed, S.plan.full); }
  if (e.target.id === 'autoW'){ S.settings.autoW = +e.target.value; $('autoWOut').textContent = S.settings.autoW + ' m/s'; }
}
function panelChange(e){
  const id = e.target.id;
  if (id === 'setDeckFirst') S.settings.deckFirst = e.target.checked;
  // round or gutted, per boat (R1, core/13-work.js catchGut): undefined guts aboard, as old saves and the fleet do
  if (id === 'setGut'){ if (e.target.checked) delete S.boat.gutAboard; else S.boat.gutAboard = false; }
  if (id === 'setIce') S.settings.ice = e.target.checked;
  if (id === 'setAuto') S.settings.autoOn = e.target.checked;
  if (id === 'autoTo') S.settings.autoTo = e.target.value === 'home' ? 'home' : 'near';
  if (id === 'dep'){ S.draftDep = e.target.value ? +e.target.value : null; e.target.blur(); }
  e.target.blur && e.target.type === 'range' && e.target.blur();
  panelDirty = true; save();
}
panel.addEventListener('input', panelInput);
panel.addEventListener('change', panelChange);
// a vertical swipe over a slider scrolls its panel, but the browser has already moved the thumb to the finger on touch down: when the
// swipe turns into a scroll (pointercancel) the slider gets its value back (spilltest 2: the speed slider caught swipes). The panel may
// have been drawn anew under the finger, so the slider is found again by its id; the cancel can come to whatever lies under the finger
// then, so it is matched by the pointer
let rangeTouch = null;
document.addEventListener('pointerdown', e => { const r = e.target; rangeTouch = e.pointerType === 'touch' && r && r.type === 'range' ? {r, v:r.value, id:e.pointerId} : null; }, true);
document.addEventListener('pointercancel', e => { const q = rangeTouch; rangeTouch = null; if (!q || e.pointerId !== q.id) return;
  const r = q.r.isConnected ? q.r : q.r.id && document.getElementById(q.r.id); if (!r || r.value === q.v) return; r.value = q.v; r.dispatchEvent(new Event('input', {bubbles:true})); }, true);
// (landConf and CONF_PAY, what is confiscated if the hold is landed now, are in core/03l-room.js since steg 149: the unit tests reach the core only)
function sell(){
  const b = S.boat, port = portById(b.port); if (!port || !(port.mottak || port.havOnly)) return;
  { const why = portWhy(port, b.type); if (why){ HJQ.toastHvorfor(S.lang === 'en' ? why[1] : why[0], 'levering'); return; } }   // an ocean vessel: a plant that takes her (havsteget H0)
  if (typeof DSB_ERRTRAP !== 'undefined') DSB_ERRTRAP.spor('levering-start');   // (steg 260 FS3: the trace, errtrap.js)
  const H = S.t / 60, q = quotaState(), lines = {}, extra = [], acc = access(), kgOf = sp => S.hold.filter(x => x.sp === sp).reduce((a, x) => a + x.kg, 0);
  let kg = 0;
  const wk = weekOfH(H); if (q.ffW !== wk){ q.ffW = wk; q.ffTot = 0; q.ffCod = 0; }
  const {saleKg, codKg, so, confBy, codFF, codQ, codConf, byCod, bkOk, zConf, sConf, sBy, sOk} = landConf(H, q, acc);
  // The landing note lists each lot at its full value and takes what is confiscated off in rows of its own; every row is whole
  // kroner and the total is the sum of the rows, so the note adds up and the cash gets exactly the total less the crew's share.
  let confKr = 0, confKg = 0, crabKr = 0, ordKr = 0, crabSmall = 0, crabDead = 0, gutKr = 0, gutKg = 0;
  const confSp = {};   // what is confiscated per species, so the note says which and why (spilltest 3, F1)
  // the lots taken on purpose over the quota, at their full value (steg 161, x.ti): what of them is confiscated gets no compensation (confPay)
  const tiSp = {};
  const ordMiss = {};   // per order: the kilos of its species landed here below its quality, and their grades
  for (const x of S.hold){
    const sp = x.sp, sd = SPECIES[sp], c = x.cls != null ? x.cls : sd.ref, g = grade(x.fresh);
    // king crab is paid by class while it lives (no grades), and nothing once dead (Råfisklaget: dead crab 0 kr)
    const liveCrab = !!(sd.shell && sd.live), deadKC = liveCrab && (x.fresh || 0) < KC.dead;   // (the brown crab, MK2, and the lobster, S4, are landed and paid alive as the king crab)
    // (the snow crab, H3b: the clusters, the live crab by its size and the dead crab for meal at their own prices, 10e-krabbefabrikk.js)
    let ppk = liveCrab ? (deadKC ? 0 : clsPrice(port, sp, c, H, false)) : sp === 'snokrabbe' ? snoPrice(port, x, H) : g === 'V' ? 1 : clsPrice(port, sp, c, H, x.hook, x.frozen) * GM[g];   // (a frozen lot at the price of fish frozen at sea, pmF)
    if (x.gut && (sp === 'hyse' || sp === 'sei')) ppk += GUT_FEE;           // no gutting fee deducted
    // round haddock and saithe (R2): the line at the plant's price and the gutting charge in a row of its own, so the note says what
    // landing round cost (core/13-work.js gutFeeKg); the cash gets what it got before. What is confiscated goes off v, without the charge
    const gf = gutFeeKg(x); if (gf){ gutKr += x.kg * gf; gutKg += x.kg; }
    let v = x.kg * ppk, gross = v + x.kg * gf;
    if (x.ti){ const m = tiSp[sp] = tiSp[sp] || {kg:0, kr:0}; m.kg += x.kg; m.kr += v; }
    if (deadKC) crabDead += x.kg;
    const cs = confBy[sp] || 0; if (cs > 0){ confKr += v * cs; confKg += x.kg * cs; const z = confSp[sp] = confSp[sp] || {kg:0, kr:0}; z.kg += x.kg * cs; z.kr += v * cs; v *= 1 - cs; }
    // orders for this harbour take matching fish first, at their premium (confiscated fish does not count)
    const keptKg = x.kg * (1 - cs);
    // (fish of the species below the order's quality does not count: it is kept, so the landing can say why; tilbakemelding #803)
    if (v > 0) for (const o of ordState().active){ if (o.port !== port.id || o.sp !== sp || o.left <= 0.01) continue;
      if (!gradeOk(g, o.q)){ const z = ordMiss[o.id] = ordMiss[o.id] || {kg:0, g:{}}; z.kg += keptKg; z.g[g] = 1; continue; } const take = Math.min(keptKg - (x._used || 0), o.left); if (take <= 0.01) continue;
      x._used = (x._used || 0) + take; o.left -= take; const add = take / keptKg * v * o.prem; ordKr += add; o.saleKg = (o.saleKg || 0) + take; o.saleKr = (o.saleKr || 0) + add; }
    const k = sp + '|' + c + '|' + g + '|' + (x.gut ? 1 : 0) + (x.frozen ? '|f' : '');
    // (dead snow crab is landed round, H3b)
    lines[k] = lines[k] || {sp, c, g, gut:!!x.gut && !x.rund, fz:!!x.frozen, kg:0, sum:0, n:0}; lines[k].kg += x.kg; lines[k].sum += gross; lines[k].n += x.n || 0; kg += x.kg;
    // liver and roe from fish gutted on board
    if (x.gut && sd.liver){ const m = gDate(H).getUTCMonth(), roeF = sp === 'torsk' && m <= 3 ? 0.04 : 0.01;
      extra.push(['lever', x.kg * 0.05, sd.liver]); extra.push(['rogn', x.kg * roeF, sd.roe]); }
    S.market[port.id] = S.market[port.id] || {}; S.market[port.id][sp] = (S.market[port.id][sp] || 0) + x.kg;
  }
  for (const r of Object.values(lines)) r.sum = Math.round(r.sum);
  const roeCut = 0; confKr = Math.round(confKr); crabKr = Math.round(crabKr); gutKr = Math.round(gutKr);
  // the daily login bonus: a share on top of the fish itself (not on order premiums, liver or roe); the crew shares in it
  const stPct = streakPct(), fishKr = Object.values(lines).reduce((a, r) => a + r.sum, 0) - confKr - crabKr - roeCut - gutKr, stKr = stPct > 0 ? Math.round(fishKr * stPct / 100) : 0;
  // finished orders pay their bonus; the customer remembers
  const ordLines = []; { const O = ordState();
    for (const o of O.active.slice()){ if (!o.saleKg) continue; const c = CUSTOMERS.find(z => z.id === o.cust), done = o.left <= 0.5; let bonus = 0;
      if (done){ bonus = o.bonus; O.active.splice(O.active.indexOf(o), 1); O.done.unshift({...o, t:S.t, ok:true}); O.done = O.done.slice(0, 20);
        log('Oppdrag levert: ' + fmt(o.kg, 0) + ' kg ' + SPECIES[o.sp].no.toLowerCase() + ' til ' + c.no + ', bonus ' + kr(bonus) + '.', 'Order delivered: ' + fmt(o.kg, 0) + ' kg of ' + SPECIES[o.sp].en.toLowerCase() + ' to ' + c.no + ', bonus ' + kr(bonus) + '.'); S.rep[o.cust] = clamp(repOf(o.cust) + 8, 0, 100); msg(c.no, 'Takk for leveransen! Her er ' + kr(bonus) + ' ekstra for at alt kom i tide.', 'Thanks for the delivery! Here is ' + kr(bonus) + ' extra for having it all on time.'); }
      ordLines.push({cust:c.no, sp:o.sp, kg:o.saleKg, kr:o.saleKr, bonus, done, left:o.left}); ordKr += bonus; o.saleKg = 0; o.saleKr = 0; } }
  ordKr = Math.round(ordKr);
  // what of an order's species did not count for its quality, said by the plant, so a landing never leaves an order standing without a
  // word (tilbakemelding #803; the quality is the freshness, gradeOk in core/03-simulation.js)
  { const GL = {E:['Ekstra', 'Extra'], A:['A', 'A'], B:['B', 'B'], X:['skadd', 'damaged'], V:['vrak', 'reject']};
    for (const o of ordState().active){ const z = ordMiss[o.id]; if (!z || z.kg < 0.5 || o.left <= 0.5) continue; const c = CUSTOMERS.find(y => y.id === o.cust); if (!c) continue;
      const gs = Object.keys(z.g).sort((a, y) => 'EABXV'.indexOf(a) - 'EABXV'.indexOf(y)), gn = i => gs.map(x => GL[x] ? GL[x][i] : x).join('/'), spn = [SPECIES[o.sp].no.toLowerCase(), SPECIES[o.sp].en.toLowerCase()];
      msg(c.no, fmt(z.kg, 0) + ' kg ' + spn[0] + ' telte ikke på bestillingen: den krever kvalitet ' + QN[o.q].no + ', og fisken var ' + gn(0) + '. Kvaliteten er hvor fersk fisken er; blødd og i is holder den seg lengst.',
        fmt(z.kg, 0) + ' kg of ' + spn[1] + ' did not count on the order: it asks for quality ' + QN[o.q].en + ', and the fish was ' + gn(1) + '. The quality is how fresh the fish is; bled and in ice it keeps longest.');
      log('Bestillingen fra ' + c.no + ': ' + fmt(z.kg, 0) + ' kg ' + spn[0] + ' telte ikke, kvaliteten var ' + gn(0) + ' (krever ' + QN[o.q].no + ').', 'The order from ' + c.no + ': ' + fmt(z.kg, 0) + ' kg of ' + spn[1] + ' did not count, the quality was ' + gn(1) + ' (asks for ' + QN[o.q].en + ').'); } }
  const ex = {}; for (const [n, k2, pr] of extra){ ex[n] = ex[n] || {kg:0, sum:0}; ex[n].kg += k2; ex[n].sum += k2 * pr; }
  let exKr = 0; for (const n in ex){ ex[n].sum = Math.round(ex[n].sum); exKr += ex[n].sum; }
  // (§ 3: 20 % of what was confiscated, for landing it, when it was not taken on purpose; steg 161, core/03l-room.js confPay)
  const VP = confPay(confSp, tiSp), vedKr = Math.round(VP.ved), vtKg = Math.round(VP.tiKg), vtKr = Math.round(VP.tiKr);
  const total = fishKr + stKr + ordKr + exKr + vedKr;
  // (steg 298) the first cod landed over the vessel quota on the 10 % is said, with what it costs next year (codFlex, 03d-quota.js)
  if (acc === 'lukket' && q.coopT == null && !(S.lic.coop && S.lic.coop.y === yearH(H))) q.coopT = 0;   // (nothing so far this year is a partner's, if she gets one later)
  const flex0 = acc === 'lukket' ? codOverKg(S.lic, H, q) : 0;
  // quota cooperation (§ 31): cod landed beyond your own vessel quota goes on the partner's, and he takes his share of its value
  let coopKr = 0, coopKg = 0; if (acc === 'lukket' && S.lic.coop && S.lic.coop.y === yearH(H) && !S.lic.coop.end && codQ > 0){ const onP = coopPart(S.lic, H, q, codQ); q.coopT = coopDone(S.lic, H, q) + onP; if (S.lic.coop.srv != null) coopKg = onP;   // (coopPart, 03d-quota.js: her own first, with last year's)
    const codGross = Object.values(lines).filter(r => r.sp === 'torsk').reduce((a, r) => a + r.sum, 0); coopKr = Math.round(COOP.share * onP * codGross / Math.max(1, codKg)); }
  sorLanded(q, sOk);   // (Ø10c: the cod on the caps south of 62° N)
  q.torsk += codQ; q.hyse += Math.max(0, kgOf('hyse') * (1 - (confBy.hyse || 0)) - so.hyse); q.sei += Math.max(0, kgOf('sei') * (1 - (confBy.sei || 0)) - so.sei); q.makrell = (q.makrell || 0) + kgOf('makrell') * (1 - (confBy.makrell || 0)); q.byCod = (q.byCod || 0) + byCod;
  if (acc === 'lukket' && !(flex0 > 0) && codOverKg(S.lic, H, q) >= 1) codOverSay(codOverKg(S.lic, H, q), yearH(H));
  if (acc === 'lukket' && codQ + kgOf('hyse') * (1 - (confBy.hyse || 0)) + kgOf('sei') * (1 - (confBy.sei || 0)) > 0.5) S.lic.landY = yearH(H);   // the last game year with catch landed on the right (the operating requirement, KM1 in 03i-kvotemarked.js)
  // (snow crab: the live crab first on the extra quota, the rest on the vessel quota; H3a, H3b)
  const snoQ = kgOf('snokrabbe') > 0 && acc === 'lukket' && S.lic && S.lic.id === 'krab' ? snoLandQ(H, q) : null;
  if (snoQ){ q.snoTq = (q.snoTq || 0) + snoQ.tq; q.snokrabbe = (q.snokrabbe || 0) + snoQ.ord; }
  // (steg 32a: the beaked redfish on the trawler's vessel quota, core/03d-quota.js havVes)
  if (acc === 'lukket' && kgOf('snabeluer') > 0 && havVes(S.lic, 'snabeluer', H) != null) q.snabeluer = (q.snabeluer || 0) + kgOf('snabeluer') * (1 - (confBy.snabeluer || 0));
  if (acc !== 'none'){ q.ffTot += saleKg; q.ffCod += codFF; }
  // your landings count in the open group's catch (03d-quota.js); the cod landed on the coastal-fishing scheme's own tonnes has its own
  // set-aside and is not the group's (codGroupKg, KV1)
  const codGrp = acc === 'open' ? codGroupKg(q.torsk - codQ, codQ, codLimitNow(H), openAdd(H).kyst) : codQ;
  if (acc === 'open') qyAt(H).me += codGrp / 1000;
  bkLanded(H, bkOk || 0, holdTotal());   // the Greenland halibut's maximum quota and the week's 7 %
  { const ks = {}, kr = {}; for (const x of S.hold) ks[x.sp] = (ks[x.sp] || 0) + x.kg; for (const r of Object.values(lines)) kr[r.sp] = (kr[r.sp] || 0) + (r.sum || 0) * (1 - ((confBy && confBy[r.sp]) || 0));   /* (the confiscated part does not count) */ wshLand(port.id, H, acc === 'lukket' && S.lic.hav ? 'hav' : acc, ks, codGrp, kr, coopKg); if (WSH.rec) setTimeout(worldShare, 4000); }   // for the other players
  q.conf += confKg + crabSmall; q.confKr += confKr + crabKr;
  const arr = Object.values(lines).sort((a, c) => ALLSP.indexOf(a.sp) - ALLSP.indexOf(c.sp) || a.c - c.c || 'EABXV'.indexOf(a.g) - 'EABXV'.indexOf(c.g));
  // lott goes to those who were aboard; a crew member given time off gets none for this trip
  // the sales organisation's deductions (TREKK) come off the value first; the crew's share is reckoned on what is left
  const tk = trekkOf(total, BOAT.len || 0), net = total - tk.sum;
  // VAT on the sale once the business is in the VAT register: it comes with the settlement and goes straight on to the state
  mvaCheck(total); const mva = S.mva ? mvaOf(total, tk) : 0;
  // the share system (Økonomi 2, Ø2, core/04-crew.js LOTT): the value less the levies and the trip's common costs (fuel, ice, bait) is
  // the shared catch; the crew's part of it is split in their shares. Those aboard when the fish was caught share, though given time off
  // since (c.trip, set by addCatch). The common costs were paid when bought; they only come off before the sharing.
  const fk = tripCost(b), LS = lottSplit(net - fk.sum), lott = LS.crew;
  for (const p of LS.per){ const c = p.c; if (c.lag) continue; c.earn = (c.earn || []).filter(e => e[0] > S.t - 7 * 1440).concat([[S.t, p.kr]]); if (typeof lifeEarn === 'function') lifeEarn(c, p.kr); }
  // the trip's line (Ø8b S2, core/04-crew.js tripSum, tripWhy): on the note and in the deck log, and what it said to the cloud (slip_why)
  const tw = tripSum(b.trip), why = tripWhy(tw);
  b.trip = null;   // the next trip's common costs start now
  b.tankFull = null;   // (the snow crab's tanks are empty again, H3b)
  // back aboard after the trip they sat out; not at a landing that was still going when they were given time off, which put them
  // straight back aboard for the next trip (tilbakemelding #32)
  for (const c of S.crew){ delete c.trip; if (c.offTrip){ c.off = false; delete c.offTrip; } }
  if (meAboard()) fmLand(total);
  fsLand(total);   // sea time for the landing (core/09e-fartstid.js)
  nameNudge();     // naming the boat without the cloud, after the second landing (ui/10f-cloud.js)
  S.landN = (S.landN || 0) + 1;   // the landings, for a guest's papers (ui/10f-cloud.js: registering after the second)
  achSale(total, Object.values(lines).map(r => r.sp));   // the badges (core/09f-merker.js)
  { const by = {}; for (const r of arr) by[r.sp] = (by[r.sp] || 0) + r.kg; turSale(port.id, by); }   // missions (core/09g-turer.js)
  const cashBefore = S.cash;
  bookAll({fisk:fishKr, tillegg:stKr + ordKr + exKr + vedKr, trekk:-tk.sum, mannskap:-lott, kvote:-coopKr}, 'Levering, ' + port.name, 'Landing, ' + port.name);
  // the set-aside for the tax and the regular savings (core/03-simulation.js, Økonomi 2 Ø3), measured on the accounts so the landing note
  // and the deck log can say it (Discord 11.12.2026: «hvorfor fikk jeg bare 3 tusen kroner av 300kg fisk???»: it went to the tax account unseen)
  const bk0 = bankS(), sk0 = bk0.skatt, sp0 = bk0.spare;
  bankAfterIncome(net - lott - coopKr);
  const skKr = Math.round(bankS().skatt - sk0), spKr = Math.round(bankS().spare - sp0);
  if (coopKr > 0 && S.lic.coop.srv != null){ const nmC = S.lic.coop.name ? peerName(S.lic.coop.name) : null; log((nmC || 'Eieren') + ' får ' + kr(coopKr) + ' for torsken på kvoten sin (kvotesamarbeid, halve verdien).', (nmC || 'The owner') + ' gets ' + kr(coopKr) + ' for the cod on their quota (quota cooperation, half the value).'); if (typeof LAG2 !== 'undefined') setTimeout(() => { LAG2._CO.at = 0; LAG2.coFetch(true); }, 4000); }
  else if (coopKr > 0) log(S.lic.coop.name + ' fikk ' + kr(coopKr) + ' for torsken på kvoten hans.', S.lic.coop.name + ' got ' + kr(coopKr) + ' for the cod on his quota.'); S.stats.kg += kg; S.hold = []; delete b.byc;
  const fs = S.marks.length ? S.marks[S.marks.length - 1] : null, field = fieldCode(S.fsess || fs || b.pos);
  // the whole landing note goes with the sale, for the deck log's Salg tab (ui/06b-book-tabs.js)
  S.saleSeq = (S.saleSeq || 0) + 1;
  const det = {id:S.saleSeq, ln:arr.map(r => [r.sp, r.c, r.g, r.gut ? 1 : 0, Math.round(r.kg * 10) / 10, r.sum, Math.round(r.n || 0)].concat(r.fz ? [1] : [])), ex:Object.fromEntries(Object.entries(ex).map(([n, v]) => [n, [Math.round(v.kg * 10) / 10, v.sum]])),
    st:[stPct, stKr], ord:ordKr, conf:[Math.round(confKg), confKr, Math.round(crabSmall * 10) / 10, crabKr], roe:roeCut, gf:gutKr, ved:vedKr, vt:[vtKg, vtKr], crew:LS.per.map(p => [p.c.name, p.lots, p.kr].concat(p.sk ? [1, p.x] : [])), lott, fk:[Math.round(fk.fuelL), fk.fuelKr, Math.round(fk.iceKg), fk.iceKr, fk.baitKr, fk.havnKr, fk.gearKr], dl:[LS.D, LS.M, LS.n, LS.own, LS.f], fine:0, tk:[tk.lag, tk.pens, tk.prod, tk.forsk, tk.ress, tk.ktrl], mva};
  if (snoQ) det.sno = [Math.round(snoQ.tq), Math.round(snoQ.ord), Math.round(snoQ.live)];   // (the extra quota, the ordinary, the live crab; H3b)
  folkSold(port.id, kg);   // the plant's manager keeps count (09d-folk.js)
  S.sales.push({t:S.t, v:S.cur, port:port.id, kg:Math.round(kg), total, sp:ALLSP.map(sp => [sp, Math.round(arr.filter(r => r.sp === sp).reduce((a, r) => a + r.kg, 0))]).filter(r => r[1] > 0), d:det}); if (S.sales.length > 200) S.sales.shift();
  // older notes keep their sums only, so the save stays small
  for (let i = 0; i < S.sales.length - 60; i++) delete S.sales[i].d;
  if (lott > 0){ log('Mannskapet fikk ' + kr(lott) + ' i lott.', 'The crew received ' + kr(lott) + ' as their share.'); crewSay(null, 'payday'); }
  { const lp = LS.per.find(p => p.c.lag); if (lagOf()) lagLanded(lp ? lp.kr : 0); }   // an ocean vessel's crews change at the landing (core/04-crew.js, H2b)
  if (codFF > 0.5) log(Math.round(codFF) + ' kg torsk gikk på ferskfisktillegget.', Math.round(codFF) + ' kg of cod went on the fresh-fish allowance.');
  const vt = S.fleet && S.fleet.length > 1 ? '«' + S.boatName + '»: ' : '';
  // the Greenland halibut has a message of its own below; these speak of cod, haddock and saithe only (F1)
  const zKr = zConf > 0.5 && confSp.torsk ? Math.round(confSp.torsk.kr * zConf / confSp.torsk.kg) : 0;   // (Ø10b: the bycatch's part of the cod taken off)
  if (zConf > 0.5){ confSp.torsk.kg -= zConf; confSp.torsk.kr -= zKr;
    msg('Kystens Fiskesalgslag', vt + 'I Skagerrak utenfor grunnlinjen kan torsk bare være bifangst, høyst 5 % av fangsten der. ' + Math.round(zConf) + ' kg torsk var over grensen og er inndratt, verdi ' + kr(zKr) + '. All fangst skal landes (høstingsforskriften § 51).', vt + 'In the Skagerrak outside the baseline cod may only be a bycatch, at most 5% of the catch there. ' + Math.round(zConf) + ' kg of cod was over the limit and is confiscated, worth ' + kr(zKr) + '. All catch must be landed (høstingsforskriften § 51).'); }
  // Ø10c: the cod over a cap south of 62° N, with a message of its own; taken off the rows below as the Skagerrak bycatch is, and put back
  const sKr = sConf > 0.5 && confSp.torsk ? Math.round(confSp.torsk.kr * sConf / confSp.torsk.kg) : 0, sK = (sBy.nsjo || 0) >= (sBy.skag4 || 0) ? 'nsjo' : 'skag4';
  if (sConf > 0.5){ confSp.torsk.kg -= sConf; confSp.torsk.kr -= sKr;
    if (sK === 'nsjo') msg('Kystens Fiskesalgslag', vt + sorWhy(sorAcc())[0] + ', og da kan torsk bare være bifangst, høyst 15 % av fangsten derfra. ' + Math.round(sConf) + ' kg torsk var over og er inndratt, verdi ' + kr(sKr) + ' (' + SORQ.nsjo.ref + ').', vt + sorWhy(sorAcc())[1] + ', and then cod may only be a bycatch, at most 15% of the catch from there. ' + Math.round(sConf) + ' kg of cod was over and is confiscated, worth ' + kr(sKr) + ' (' + SORQ.nsjo.ref + ').');
    else msg('Kystens Fiskesalgslag', vt + 'Taket på 3 tonn torsk med juksa i Skagerrak utenfor grunnlinjen er nådd, og da kan torsk bare være bifangst, høyst 5 % av fangsten derfra. ' + Math.round(sConf) + ' kg torsk var over og er inndratt, verdi ' + kr(sKr) + ' (' + SORQ.skag4.ref + ').', vt + 'The cap of 3 tonnes of cod with jig in the Skagerrak outside the baseline is reached, and then cod may only be a bycatch, at most 5% of the catch from there. ' + Math.round(sConf) + ' kg of cod was over and is confiscated, worth ' + kr(sKr) + ' (' + SORQ.skag4.ref + ').'); }
  const thsKg = ['torsk', 'hyse', 'sei'].reduce((a, sp) => a + ((confSp[sp] || {}).kg || 0), 0), thsKr = Math.round(['torsk', 'hyse', 'sei'].reduce((a, sp) => a + ((confSp[sp] || {}).kr || 0), 0));
  if (acc === 'none' && thsKg > 0.5) msg('Kystens Fiskesalgslag', vt + 'Båten har ikke adgang til å fiske torsk, hyse og sei. Av disse kan bare 10 % av landingen være bifangst, og høyst ' + fmt(BYCATCH.cod / 1000, 0) + ' tonn torsk i året. ' + Math.round(thsKg) + ' kg er inndratt, verdi ' + kr(thsKr) + '.', vt + 'The boat has no access to fish cod, haddock and saithe. Only 10% of the landing may be bycatch of these, and at most ' + fmt(BYCATCH.cod / 1000, 0) + ' t of cod a year. ' + Math.round(thsKg) + ' kg has been confiscated, worth ' + kr(thsKr) + '.');
  else if (acc === 'lukket' && thsKg - codConf > 0.5) msg('Kystens Fiskesalgslag', vt + 'Maksimalkvoten for hyse eller sei er fisket, og etter den kan bare 30 % hyse og 20 % sei være bifangst i hver landing. ' + Math.round(thsKg - codConf) + ' kg er inndratt, verdi ' + kr(thsKr - Math.round((confSp.torsk || {}).kr || 0)) + '.', vt + 'The maximum quota for haddock or saithe is fished, and after it only 30 % haddock and 20 % saithe may be bycatch in each landing. ' + Math.round(thsKg - codConf) + ' kg is confiscated, worth ' + kr(Math.round(thsKr - ((confSp.torsk || {}).kr || 0))) + '.');
  else if (acc === 'open' && (confSp.sei || {}).kg > 0.5) msg('Kystens Fiskesalgslag', vt + 'Båten har landet de ' + fmt(openSeiMax(H) / 1000, 0) + ' tonnene sei hun kan ta i åpen gruppe i år. Etter det kan bare 20 % av hver landing være sei. ' + Math.round(confSp.sei.kg) + ' kg sei er inndratt, verdi ' + kr(Math.round(confSp.sei.kr)) + '.' + (codConf > 0.5 ? ' Du hadde heller ikke torskekvote igjen for ' + Math.round(codConf) + ' kg torsk, verdi ' + kr(Math.round((confSp.torsk || {}).kr || 0)) + ', som også er inndratt.' : ''),
    vt + 'The boat has landed the ' + fmt(openSeiMax(H) / 1000, 0) + ' t of saithe she may take in the open group this year. After it only 20% of each landing may be saithe. ' + Math.round(confSp.sei.kg) + ' kg of saithe has been confiscated, worth ' + kr(Math.round(confSp.sei.kr)) + '.' + (codConf > 0.5 ? ' Nor had you any cod quota left for ' + Math.round(codConf) + ' kg of cod, worth ' + kr(Math.round((confSp.torsk || {}).kr || 0)) + ', which has been confiscated too.' : ''));
  else if (codConf > 0.5) msg('Kystens Fiskesalgslag', vt + 'Du hadde ikke torskekvote igjen for ' + Math.round(codConf) + ' kg torsk. Verdien, ' + kr(Math.round((confSp.torsk || {}).kr || 0)) + ', er inndratt.', vt + 'You had no cod quota left for ' + Math.round(codConf) + ' kg of cod. Its value, ' + kr(Math.round((confSp.torsk || {}).kr || 0)) + ', has been confiscated.');
  if ((confSp.snabeluer || {}).kg > 0.5){ const z = confSp.snabeluer, v = havVes(S.lic, 'snabeluer', H) != null;
    msg('Kystens Fiskesalgslag', vt + (v ? 'Fartøykvoten for snabeluer er fisket. ' : 'Båten har ingen kvote på snabeluer. ') + Math.round(z.kg) + ' kg snabeluer er inndratt, verdi ' + kr(Math.round(z.kr)) + '.',
      vt + (v ? 'The vessel quota for beaked redfish is fished. ' : 'The boat has no quota of beaked redfish. ') + Math.round(z.kg) + ' kg of beaked redfish is confiscated, worth ' + kr(Math.round(z.kr)) + '.'); }
  if ((confSp.blakveite || {}).kg > 0.5){ const z = confSp.blakveite, dir = bkDirect(H, BOAT.len), v = havVes(S.lic, 'blakveite', H) != null;   // (v: an ocean permit's own vessel quota, all year)
    msg('Kystens Fiskesalgslag', vt + (dir ? (v ? 'Fartøykvoten' : 'Maksimalkvoten') + ' for blåkveite er fisket. ' : 'Direktefisket etter blåkveite er stengt, og da kan blåkveite bare være bifangst, høyst 7 % av ukas landinger. ') + Math.round(z.kg) + ' kg blåkveite er inndratt, verdi ' + kr(Math.round(z.kr)) + '.',
      vt + (dir ? 'The ' + (v ? 'vessel' : 'maximum') + ' quota for Greenland halibut is fished. ' : 'The direct fishery for Greenland halibut is closed, and then it can only be bycatch, at most 7 % of the week\'s landings. ') + Math.round(z.kg) + ' kg of Greenland halibut is confiscated, worth ' + kr(Math.round(z.kr)) + '.'); }
  // the rows of the note: one per species with the reason (spilltest 3, F1: all of it was called «cod over quota»)
  if (zConf > 0.5){ confSp.torsk.kg += zConf; confSp.torsk.kr += zKr; }
  if (sConf > 0.5){ confSp.torsk.kg += sConf; confSp.torsk.kr += sKr; }
  if (vedKr > 0) log('Vederlag for ilandføring av det inndratte: ' + kr(vedKr) + ' (20 % av verdien).', 'Compensation for landing what was confiscated: ' + kr(vedKr) + ' (20% of its value).');
  // (steg 161) what was taken on purpose over the quota: confiscated without compensation
  if (vtKg > 0.5) log(vtKg + ' kg var ' + TI_WHY[0] + '. Det inndras uten vederlag.', vtKg + ' kg was ' + TI_WHY[1] + '. It is confiscated without compensation.');
  const confRows = Object.keys(confSp).filter(sp => confSp[sp].kg > 0.5).sort((a, c) => ALLSP.indexOf(a) - ALLSP.indexOf(c)).map(sp => [sp, Math.round(confSp[sp].kg), Math.round(confSp[sp].kr),
    sp === 'snabeluer' ? (havVes(S.lic, sp, H) != null ? 'fartkv' : 'utenkv') : sp === 'blakveite' ? (havVes(S.lic, sp, H) != null ? 'fartkv' : bkDirect(H, BOAT.len) ? 'bkmax' : 'bk7') : sp === 'torsk' && sConf > 0.5 && sConf >= confSp.torsk.kg - sConf ? (sK === 'nsjo' ? 'nsjo3' : 'skag3') : sp === 'torsk' && zConf > 0.5 && zConf >= confSp.torsk.kg - zConf ? 'byc5' : acc === 'none' ? 'byc10' : sp === 'torsk' ? 'kvote' : 'byclukket']);
  { const d = confRows.reduce((a, r) => a + r[2], 0) - confKr; if (confRows.length && d) confRows[confRows.length - 1][2] -= d; }   // the rows add up to the total taken off
  const crabFine = 0;
  if (crabDead > 0.05) msg(port.name, vt + fmt(crabDead, 1) + ' kg av kongekrabben var død og er vraket. Død krabbe betales ikke. Et krabbekar med sjøvann holder den levende i flere døgn.', vt + fmt(crabDead, 1) + ' kg of the king crab was dead and has been discarded. Dead crab is not paid for. A live crab tank keeps it alive for days.');
  // confKg and confKr count all that was confiscated (crab too); codKg and codKr are the cod, haddock and saithe rows on the note
  S.lastSale = {skatt:[skKr, spKr], qcod:acc !== 'none' && isFinite(codLimitNow(H)) ? [Math.round(q.torsk), Math.round(codLimitNow(H) - (acc === 'lukket' ? codOver(S.lic, H) : 0)), ffPct(H) > 0 ? 1 : 0] : null, port:port.id, t:S.t, lines:arr, total, ex, confKg:confKg + crabSmall, confKr:confKr + crabKr, codKg:confKg, codKr:confKr, vedKr, vtKg, vtKr, confRows, crabKg:crabSmall, crabKr, crabDead, ordKr, gutKr, gutKg:Math.round(gutKg), ffKg:codFF, field, lott, tk, mva, fk, ls:{D:LS.D, M:LS.M, n:LS.n, own:LS.own, tot:LS.tot, f:LS.f, ref:LS.ref, pot:LS.pot, mask:(S.equip && S.equip.jukse) || 0, per:LS.per.map(p => ({name:p.c.name, lots:p.lots, kr:p.kr, sk:p.sk, x:p.x, appr:p.appr}))}, coopKr, ord:ordLines, acc, crabFine, roeCut, streak:{pct:stPct, kr:stKr}, gear:Object.keys(b.tripGear || {}), sno:snoQ ? {tq:snoQ.tq, ord:snoQ.ord, live:snoQ.live} : null, why}; b.tripGear = {};
  // (steg 153, the funnel: a landing with something confiscated, in three sizes and by the group; never the place or the boat. The share
  // of landings is this against the «sale» event every landing sends)
  { const ck = confKg + crabSmall; if (ck > 0.5 && typeof cloudEv === 'function') cloudEv('land_conf', {kg:ck < 100 ? 'u100' : ck < 500 ? 'u500' : 'o500', acc}); }   // (with the crab under the minimum size, as the note's own sum)
  tatLanding(port.id); checkTattoos();
  if (S.tut && S.tut.catch) S.tut.catch = false;   // the first-trip guarantee ends with the first landing
  for (const x of S.hold) delete x._used;
  log('Leverte ' + Math.round(kg) + ' kg i ' + port.name + ' for ' + kr(total) + '.', 'Landed ' + Math.round(kg) + ' kg at ' + port.name + ' for ' + kr(total) + '.');
  if (skKr < 0) log(kr(-skKr) + ' tilbake fra skattekontoen: mer var satt av enn skatten.', kr(-skKr) + ' back from the tax account: more was set aside than the tax.');
  if (skKr > 0 || spKr > 0) log((skKr > 0 ? kr(skKr) + ' satt av til skattekontoen' : '') + (skKr > 0 && spKr > 0 ? ' og ' : '') + (spKr > 0 ? kr(spKr) + ' til sparekontoen' : '') + '. Kontoene ser du under Bygd › Bank på kaia.', (skKr > 0 ? kr(skKr) + ' set aside on the tax account' : '') + (skKr > 0 && spKr > 0 ? ' and ' : '') + (spKr > 0 ? kr(spKr) + ' to the savings' : '') + '. You see the accounts under Bygd › Bank on the quay.');
  if (why){ log(why[0], why[1]);
    // (nothing of who: the jig's kilos an hour, a fair hour for the rig and the share the weather, the cold, the wear and the fishing down took; the hauls against fair ones)
    if (typeof cloudEv === 'function') cloudEv('slip_why', {kgph:tw.j ? Math.round(tw.j.kgph) : null, fair:tw.j ? Math.round(tw.j.fair) : null, pen:tw.j ? Math.round(tw.j.pen * 100) / 100 : null, gq:tw.g ? Math.round(tw.g.kg / tw.g.fair * 100) / 100 : null}); }
  { const ls = S.lastSale, pt = port; setTimeout(() => { try { plantSay(pt, ls); } catch (e){ console.error(e); } }, 900); }   // the plant's hands comment (core/09d-folk.js)
  cashFx(S.cash - cashBefore);   // the register rings and the sum counts into the account (ui/02-format-state.js)
  setTimeout(pushAsk, 3000);   // notifications, if the player has not been asked (10g-push.js)
  setTimeout(() => FEEDBACK.nudge('land'), 3500);   // the reminder of the feedback app and its thank-you, if no other window is up (06e-feedback.js)

}

// ---------- modal ----------
// every [data-close] button closes the dialog (the cloud's consent and save dialogs have two); the first one gets the focus
function modal(html){ const m = $('modal'); m.innerHTML = '<div class="box" role="dialog" aria-modal="true">' + html + '</div>'; m.hidden = false; const bs = m.querySelectorAll('[data-close]'); bs.forEach(b => { b.onclick = () => { m.hidden = true; }; }); if (bs[0]) bs[0].focus(); }
// «#notut» in the address starts a new game without the first-trip tutorial (the automated tests use it)
// «#notut» skips «Første tur» for the tests only (served from this machine): a player cannot skip it (Jonas 05.10.2026: «Spillere skal ikke
// kunne hoppe over tutorial. Hvert steg må gjennomføres»)
const NOTUT = /notut/.test(location.hash) && /^(localhost|127\.0\.0\.1|\[::1\])$/.test(location.hostname);
// a new game: Father's letter first (ui/08b-letter.js; the tests with #notut go straight on), then where his boathouse stands, then the
// boat. She has no name yet (Jonas 07.10.2026: «La båten være navnløs inntil registrering. Det gir en følelse av eierskap når man får
// døpe en navnløs båt selv»): she goes by her registration mark until the player is in fiskermanntallet and names her (ui/10f-cloud.js).
// No company: a new player is a fisherman with a boat (Jonas 05.10.2026).
function boatUnnamed(){ S.unnamed = true; S.boatName = regText(regOf(S.boat)) || 'T-0-LK'; }
function boatChristen(nm){ nm = String(nm || '').trim().slice(0, 20); if (!nm) return false; const was = S.boatName; S.boatName = nm; delete S.unnamed;
  log('Døpte båten «' + nm + '». Navnet er malt på skroget.', 'Named the boat «' + nm + '». The name is painted on the hull.'); if (was !== nm) pressPut('name', {type:S.boat.type}); if (typeof loreRename === 'function') loreRename(nm); save(); refreshAll(); return was !== nm; }
// the christening the player does (the cards, the account, the fleet): the server's word filter is asked first (CB5, steg 250, Jonas
// 14.12.2026: «Ja, i et eget steg»; boatNameAsk in ui/10f-cloud.js). A name it refuses is not painted on: bad() tells the player (else a
// toast), and she keeps the name she had; done() after she is named (at once without the cloud). boatChristen itself stays as it was
// (the names kept on the device are asked here too, namesApply)
// The answer is for the boat the name was asked for (Codex on #714, 15.12.2026): a player who follows another boat while the server
// answers (vfollow, ui/phone/14-act.js) would else paint the name on that one. Then nothing is named, and the player is told
function boatChristenAsk(nm, bad, done){ nm = String(nm || '').trim().slice(0, 20); if (!nm) return; const who = S.cur;
  const no = w => { if (bad) bad(w); else toast(w, 6000); };
  boatNameAsk(nm, () => { if (S.cur !== who){ no(S.lang === 'en' ? 'You changed boats before the name was ready, so it was not painted on. Try again.' : 'Du byttet båt før navnet var klart, så det ble ikke malt på. Prøv igjen.'); return; }
    boatChristen(nm); if (done) done(); }, no); }
function showIntro(namesOnly){
  const L = (no, en) => S.lang === 'no' ? no : en;
  if (!namesOnly && !NOTUT && !LETTER.read){ showLetter(() => { LETTER.read = true; showIntro(); }); return; }
  // then where Father's boathouse stands: the start along the coast (ui/08c-start.js)
  if (!namesOnly && !NOTUT && !S.intro && !S.home){ showStart(() => showIntro()); return; }
  if (!S.boatName || S.unnamed) boatUnnamed();
  // a guest is told now how the game is kept, and that registering comes later (Tony 06.11.2026: he was not asked for an account early,
  // and feared the first trip's progress was lost; the card after the first landing asks, ui/10f-cloud.js guestAsk)
  const guestNote = typeof isGuest === 'function' && isGuest() ? '<p class="note">' + L('Spillet lagres av seg selv i denne nettleseren mens du spiller. Etter første levering kan du registrere deg på ti sekunder, så følger båten, pengene og fangsten deg på alle enheter.', 'The game saves itself in this browser as you play. After the first landing you can register in ten seconds, and the boat, the money and the catch follow you on every device.') + '</p>' : '';
  modal('<div class="ob"><h2>' + L('Båten etter far', 'Father\'s boat') + '</h2><p>' + L('Hun ligger ved naustet slik han lot henne ligge. Hun er din nå.', 'She lies at the boathouse as he left her. She is yours now.') + '</p>' + guestNote +
    '<div class="btns"><button class="btn primary" data-close id="obGo">' + L('Ta over båten', 'Take over the boat') + '</button></div></div>');
  $('obGo').addEventListener('click', () => {
    // the tests' games (#notut) skip the start and keep the old Senja start: the boat and Father's naust in Finnsnes
    if (!S.intro && NOTUT && !S.home) S.home = 'finnsnes';
    if (!S.intro){ S.tut = NOTUT ? 0 : tutNew(); log('Tok over båten etter far.', 'Took over Father\'s boat.'); }
    S.intro = true; save(); refreshAll(); achCheck();   // «Tok over båten» (core/09f-merker.js)
  });
}
// ---------- «Mens du var borte» (Jonas 07.10.2026: «en følelse av instant-belønning») ----------
// What the time away brought, gains only: one big number counting up, and under it the few real things that happened. Jonas
// 16.11.2026: «det vises lite informasjon i den velkomstboksen … Kan den være kontekstuell? … den kan gi litt dopamin med en gang, og
// eventuelt stimulere til pengebruk», and «legg inn innloggingsbonusen»: the big number is the largest true thing (what was landed,
// the fish that came into the gear in the sea, the sea time, the hours rested), the tiles the rest that happened (the landings, the
// yard's work done, the cod's price, the season that began, the week's place, the messages, a haill in store), today's login bonus
// under them, and one quiet line to Kaiboden only where luck would work now (gear in the sea, or a trip under way). Nothing about what
// was missed, no countdown, nothing made up (docs/engasjement.md); a tap closes it. A short absence with nothing new shows nothing.
let AWAYR = null;
const awayGearKg = () => (S.sets || []).filter(s => !s.lost).reduce((a, s) => a + Object.values(s.acc || {}).reduce((b, x) => b + (x.kg || 0), 0), 0);
function awayStart(mins, realMs){ AWAYR = {mins, realMs, idx:S.log.length, t0:S.t, rev:S.stats.revenue, kg:S.stats.kg, cash:S.cash, fs:fsState().p, sk:Object.assign({}, fsSkills()), gear:awayGearKg(),
  jobs:(S.jobs || []).filter(j => j.until != null && j.until > S.t).map(j => ({no:j.no, en:j.en, until:j.until})), unread:(S.msgs || []).filter(m => !m.read).length,
  ev:typeof seasonNow === 'function' ? seasonNow(S.t / 60) : null};
  FS_AWAY = true; fsRested(realMs);
  try { if (typeof worldTop === 'function') worldTop(weekOf(S.t / 60), 'all', 'kg'); } catch (e){} }   // (the week's place, if it comes in time)
function awayEnd(){ FS_AWAY = false; const A = AWAYR; AWAYR = null; if (A) showAway(A); }
function showAway(A){
  const en = S.lang === 'en', L2 = (no, e) => en ? e : no, F = fsState(), H = S.t / 60;
  const sales = S.sales.filter(s => s.t > A.t0), rev = Math.max(0, S.stats.revenue - A.rev), kg = Math.max(0, S.stats.kg - A.kg);
  const o0 = fsOf(A.fs), o1 = fsOf(F.p), days = (o1.y * 365 + o1.d) - (o0.y * 365 + o0.d), up = o1.y > o0.y, rest = Math.round(F.rest / 60);
  const gear = Math.max(0, awayGearKg() - A.gear), sets = (S.sets || []).filter(s => !s.lost && s.vid === S.cur), big0 = sets.slice().sort((a, b) => Object.values(b.acc || {}).reduce((x, y) => x + (y.kg || 0), 0) - Object.values(a.acc || {}).reduce((x, y) => x + (y.kg || 0), 0))[0];
  const gearAt = big0 && typeof nearestPlace === 'function' ? (pl => L2(pl.no, pl.en))(nearestPlace(setMid(big0))) : '';
  const done = A.jobs.filter(j => j.until <= S.t), evNow = typeof seasonNow === 'function' ? seasonNow(H) : null, evNew = evNow && evNow !== A.ev && evNow.post ? evNow.post[0] : null;
  let dP = 0; try { const p0 = marketPrice('torsk', A.t0 / 60), p1 = marketPrice('torsk', H); dP = p0 > 0 ? (p1 - p0) / p0 : 0; } catch (e){}
  const unread = Math.max(0, (S.msgs || []).filter(m => !m.read).length - A.unread);
  const inv = typeof haillStock === 'function' ? haillStock(S.haillInv, S.haillSrv, S.haillUsed) : {haill:0, luksus:0}, haillN = (inv.haill || 0) + (inv.luksus || 0);
  let rank = null; try { const T = worldTop(weekOf(H), 'all', 'kg'), m = T && T.data && T.data.mine; if (m && m.rank) rank = m.rank; } catch (e){}
  const bonus = STREAK.now && STREAK.now.day === dayKey() && !STREAK.now.shown ? STREAK.now : null;   // (today's, once: not again on every reload)
  if (!sales.length && !up && gear < 1 && !done.length && !evNew && !bonus && A.realMs < 5 * 60000) return;
  const best = sales.reduce((m, s) => !m || s.total > m.total ? s : m, null), ev = S.log.slice(A.idx).slice(-4).reverse();
  // the big number: the largest true thing
  const big = rev > 0 ? {v:rev, k:'kr', lbl:L2('levert mens du var borte', 'landed while you were away')}
    : gear >= 1 ? {v:Math.round(gear), k:'kg', lbl:L2('fisk i redskapet', 'fish in the gear') + (gearAt ? ' ' + gearAt : '')}   /* (the place's name has its «ved» already) */
    : days > 0 ? {v:days, k:'d', lbl:L2('døgn fartstid', 'days at sea')}
    : rest > 0 ? {v:rest, k:'t', lbl:L2('timer uthvilt: dobbel fartstid til sjøs', 'hours rested: double sea time at sea')}
    : bonus ? {v:bonus.pct, k:'%', lbl:L2('ekstra på fiskeprisen i dag', 'extra on the fish price today')} : {v:0, k:'d', lbl:L2('døgn fartstid', 'days at sea')};
  // the tiles: what else happened, the first three that are there
  const T = [];
  if (sales.length) T.push([fmt(Math.round(kg)) + ' kg', sales.length + L2(sales.length === 1 ? ' levering' : ' leveringer', sales.length === 1 ? ' landing' : ' landings')]);
  if (best) T.push([kr(best.total), L2('beste levering, ', 'best landing, ') + (portById(best.port) || {}).name]);
  if (gear >= 1 && big.k !== 'kg') T.push([fmt(Math.round(gear)) + ' kg', L2('i redskapet', 'in the gear')]);
  for (const j of done.slice(0, 1)) T.push(['✓', L2(j.no || 'Verftsjobben', j.en || 'The yard job') + L2(' er ferdig', ' is done')]);
  if (evNew) T.push(['★', L2(evNew[0], evNew[1])]);
  if (Math.abs(dP) >= 0.02) T.push([(dP > 0 ? '+' : '−') + fmt(Math.abs(dP) * 100, 0) + ' %', L2('torskeprisen siden sist', 'the cod price since last time')]);
  if (rank) T.push(['#' + rank, L2('på topplista denne uka', 'on the leaderboard this week')]);
  // a skill of yours that went over a whole number while you were away (RANK1-b)
  if (A.sk){ const sk = fsSkills(), up = FSK.keys.filter(k => Math.floor(sk[k]) > Math.floor(A.sk[k] || 0));
    for (const k of up.slice(0, 1)) T.push([String(Math.floor(sk[k])), L2(FSK_NAME[k][0].toLowerCase() + ': du har blitt flinkere', FSK_NAME[k][1].toLowerCase() + ': you have got better')]); }
  if (rest > 0 && big.k !== 't') T.push([rest + ' t', L2('uthvilt: dobbel fartstid til sjøs', 'rested: double sea time at sea')]);
  if (unread > 0) T.push([String(unread), L2(unread === 1 ? 'ny melding' : 'nye meldinger', unread === 1 ? 'new message' : 'new messages')]);
  if (haillN > 0) T.push([String(haillN), L2('haill klar til bruk', 'luck ready to use')]);
  const tile = (v, l) => '<div class="aw-t"><b>' + v + '</b><span>' + l + '</span></div>';
  // today's login bonus (03-simulation.js STREAK), only what it gives
  const bonusRow = bonus && big.k !== '%' ? '<div class="aw-bonus"><b>' + L2('Dagens innloggingsbonus', 'Today\'s login bonus') + '</b><span>+' + STREAK.step + ' % · ' + L2('nå ', 'now ') + bonus.pct + L2(' % ekstra på fiskeprisen', ' % extra on the fish price') + '</span></div>' : '';
  // one quiet line to Kaiboden where luck would work now: a haill in store first (it costs nothing more), else the shop when it is open
  const luckNow = !haillStage() && (sets.length || (S.plan && S.boat.status === 'sailing'));
  const shopLive = typeof shopMode === 'function' && shopMode() === 'live';
  const kb = !luckNow ? '' : haillN > 0 ? '<div class="aw-kb"><span>' + L2('Du har haill klar. Slått på nå fanger redskapet dobbelt de neste 4 timene.', 'You have luck ready. Switched on now, the gear catches double for the next 4 hours.') + '</span><button class="btn" id="awKb" data-a="haill">' + L2('Bruk haill', 'Use luck') + '</button></div>'
    : shopLive ? '<div class="aw-kb"><span>' + L2('Haill gir dobbel fangst i redskapet de neste 4 timene.', 'Luck gives double catch in the gear for the next 4 hours.') + '</span><button class="btn" id="awKb" data-a="kaiboden">Kaiboden</button></div>' : '';
  modal('<div class="aw"><p class="aw-h">' + t('away') + ' · ' + dur(A.mins / 60) + '</p>' +
    '<div class="aw-big"><span id="awNum">+0</span><small>' + big.lbl + '</small></div>' +
    '<div class="aw-fs"><div class="aw-fl"><b id="awYr">' + fsText(A.fs) + '</b><span>' + (days > 0 ? '+' + fmt(days) + L2(' døgn', ' days') : '') + '</span></div><div class="aw-bar"><i id="awBar" style="width:' + (o0.f * 100).toFixed(1) + '%"></i></div></div>' +
    (T.length ? '<div class="aw-ts">' + T.slice(0, 3).map(([v, l], k) => tile(v, l).replace('class="aw-t"', 'class="aw-t" style="animation-delay:' + (0.35 + k * 0.15).toFixed(2) + 's"')).join('') + '</div>' : '') + bonusRow + kb +
    (ev.length ? '<ul class="log aw-log">' + ev.map(e => '<li><time>' + hm(e.t / 60) + '</time><span>' + (en ? e.en : e.no) + '</span></li>').join('') + '</ul>' : '') +
    '<div class="btns"><button class="btn primary" data-close>' + L2('Til sjøs!', 'To sea!') + '</button></div></div>');
  if (bonus) bonus.shown = true;
  { const b = $('awKb'); if (b) b.onclick = () => { $('modal').hidden = true; if (typeof cloudEv === 'function') cloudEv('shop_view', {pg:'away'}); PHONE.open(b.dataset.a); }; }
  // the number counts up and the bar fills (a new year: to the end, then on from the start of the next)
  const el = $('awNum'), bar = $('awBar'), yr = $('awYr'), t0 = performance.now(), TT = 1300;
  const fmtBig = v => big.k === 'kr' ? '+' + kr(v) : big.k === 'kg' ? '+' + fmt(v) + ' kg' : big.k === '%' ? '+' + fmt(v) + ' %' : big.k === 't' ? '+' + fmt(v) + ' t' : '+' + fmt(v);
  const run = now => { const q = Math.min(1, (now - t0) / TT), e = 1 - Math.pow(1 - q, 3); if (!el || !el.isConnected) return; el.textContent = fmtBig(Math.round(big.v * e));
    if (q < 1) requestAnimationFrame(run); else if (navigator.vibrate && big.v > 0) try { navigator.vibrate(30); } catch (x){} };
  requestAnimationFrame(run);
  setTimeout(() => { if (!bar || !bar.isConnected) return; bar.style.width = (up ? 100 : o1.f * 100).toFixed(1) + '%';
    if (up) setTimeout(() => { if (!bar.isConnected) return; bar.style.transition = 'none'; bar.style.width = '0%'; yr.textContent = fsText(F.p); yr.parentNode.classList.add('aw-up');
      requestAnimationFrame(() => { bar.style.transition = ''; bar.style.width = (o1.f * 100).toFixed(1) + '%'; }); }, 900); }, 250);
}

// ---------- time ----------
const CATCHUP_CAP = 72 * 60;
// Game minutes are played only while every vessel's waters are loaded (simAreaReady, 01b-mapdata.js): what is left waits in
// CATCH_LEFT and is played by the tick once the packs are in, so a slow network makes the clock wait, never guess.
let CATCH_LEFT = 0;
// While the loading screen stands over the time that is still played in, nothing under it is drawn (D4-1c, 02.01.2027): the chart, the
// instruments, the panels, the sounder's picture, the small chart in 3D and the 3D view itself were drawn for a boat that jumped hours
// between each bit, behind a screen that hid them, and took a quarter to nearly half of the time the player waited. All of it is drawn once
// when the last minute is played (tick), before the screen goes. The save goes on every five seconds, as before
function catchDark(){ return CATCH_LEFT > 0 && (booting() || CATCHS.on); }
// (the time away, away: also while Autonav finds a way round shallow water, sailWaiting in core/05-vessels.js)
// (ms, klynge:38184905: a time limit on the main thread; what is not played by then waits in CATCH_LEFT for the next tick. Two days away
// played in one stretch when a slept tab came back held a phone's page 15 s, «Heng: spillet sto stille» in the error list; the tick
// plays in bits of 250 ms, tests/hengkart.py, and so does the start, ui/11-boot.js, tests/hengboot.py. Called without it, as in the
// tests, all is played at once as before)
// (simMin: a minute, and Santa's parcels on the way she went in it, ui/06d-season-folk.js JULUI; left: the minutes still to be played after it)
function simMin(left){ const a = JULUI.fra(); step(); JULUI.minutt(a, left); }
function playMinutes(n, away, ms){ let i = 0; const end = ms ? performance.now() + ms : Infinity; LANDQ.away = !!away; try { for (; i < n; i++){ if (!simAreaReady() || (away && (sailWaiting() || drWaiting() || styrWaiting())) || (i && performance.now() > end)){ CATCH_LEFT += n - i; break; } simMin(CATCH_LEFT + n - i - 1); } } finally { LANDQ.away = false; } return i; }   // (LANDQ.away: no queue at the plants while the time away is played, core/07-harbours.js)
// on the world's clock (core/01-world.js) the time away is what the game is behind it, all of it; more than two weeks is skipped to the
// last two (the clock moves on, the simulation plays the last two weeks)
const WORLD_SIM_MAX = 14 * 24 * 60;
function catchUp(realMs, ms){   // (ms: from tick, a time limit on the main thread, playMinutes)
  let mins = Math.min(CATCHUP_CAP, Math.floor(realMs / 1000 / 60 * GAME_RATE));
  if (WCLOCK.on){ const w = worldT(); mins = Math.max(0, w - S.t); if (mins > WORLD_SIM_MAX){ S.t = w - WORLD_SIM_MAX; mins = WORLD_SIM_MAX; } realMs = mins / GAME_RATE * 60000; }
  if (mins < 1) return;
  if (mins >= 10) awayStart(mins, realMs);
  const c0 = performance.now(); playMinutes(mins, true, ms);
  try { if (window.DSB_ERRTRAP) DSB_ERRTRAP.spor('catchup', performance.now() - c0, mins - (CATCH_LEFT || 0)); } catch (e){}   // (steg 139: how long it took on the main thread, ms, and the game minutes played now; what waits for its waters, CATCH_LEFT, plays in tick)
  panelDirty = true;
  if (!CATCH_LEFT && AWAYR) awayEnd();
  if (realMs >= 5 * 60000) WAKE_BACK = true;
  // (more left after the first bit, a tab or a phone that slept: the loading screen covers what is played, O5, ui/11-boot.js catchWatch;
  // at the start the 3D view's ready asks for it, catchHold)
  catchWatch();
}
let lastWall = Date.now(), acc = 0, lastPanel = 0, lastSave = 0, WAKE_BACK = false;
function tick(){
  const now = Date.now(), dt = (now - lastWall) / 1000; lastWall = now;
  // a page that slept (a tab in the background, a phone in a pocket) asks first whether another page has the game now: it plays nothing
  if (TAB.lost || (dt > 2 && !tabMine())) return;
  // and whether another device has taken the game meanwhile (ui/10f-cloud.js): nothing plays while that is asked, or while it has it
  if (dt > 8 && typeof cloudWake === 'function') cloudWake();
  if (TAB.held || TAB.wait) return;
  // (until the simulation's data is in, the clock waits: 11-boot.js)
  if (SIMREADY){ if (CATCH_LEFT > 0){ DYN.on = false; const n = Math.min(CATCH_LEFT, 3000); CATCH_LEFT -= n; playMinutes(n, true, 250); panelDirty = true; if (!CATCH_LEFT && AWAYR) awayEnd(); catchWatch(); }
  else if (WCLOCK.on){
    // one clock for everyone: step on to the world's minute; more than ten minutes behind (the tab slept) is time away; a save from
    // before that is ahead goes at half pace until the world has caught up with it
    const wf = worldTf(), gap = wf - S.t;
    if (gap > 10){ DYN.on = false; catchUp(0, 250); }   // (time caught up plays the kinematic minute step: she keeps the world's clock, and the model takes over again from where that put her)
    else { const jul = JULUI.fra(); let n = 0;
      // (the seconds she has not been moved since the last minute and its part, acc: more than the tick's own when the page waited for the
      // account, TAB.wait. The model moves her twenty at most in a tick, 16b-dyn.js dynTick, so a phone back after a minute or two found
      // her where she was, tilbakemelding #1246: over twenty she is moved a minute at a time, each followed by its minute step. By hand
      // the lever is in neutral then, and a boat held for her map makes it up herself, DYN.hold: as before)
      let miss = (gap - acc) * 60 / GAME_RATE;
      if (miss > 20 && S.boat.status === 'sailing' && !helmOn() && !DYN.hold){
        for (let s = (1 - acc) * 60 / GAME_RATE; miss > 0 && !DYN.hold; miss -= s, s = 60 / GAME_RATE){ dynTry(Math.min(s, miss)); if (S.t + 1 <= wf && simAreaReady()){ step(); n++; } }
      } else dynTry(dt);   // (jul: Santa's parcels on the way she went, the model's metres too)
      if (gap >= 0){ while (S.t + 1 <= wf && n < 3000 && simAreaReady()){ step(); n++; } acc = clamp(wf - S.t, 0, 0.999); }
      else { acc += dt * GAME_RATE / 120; while (acc >= 1 && n < 3000 && simAreaReady()){ step(); acc -= 1; n++; } }
      JULUI.minutt(jul, 0); if (n) panelDirty = true; }
  }
  // (as on the world's clock: a real stall of more than ten game minutes is caught up with the kinematic minute step; a shorter one is
  // stepped as usual, with the model moving her through it, so no game time is lost and she is not moved under the 3D view; the admin
  // tempo, S.mult, makes a tick worth many minutes and is stepped, never caught up: catchUp counts real time at the base rate)
  else if (dt > 6 && dt * simRate() / 60 > 10){ DYN.on = false; catchUp(dt * 1000, 250); acc += (dt * simRate() / 60) % 1; } else { const jul = JULUI.fra(); dynTry(dt); acc += dt * simRate() / 60; let n = 0; while (acc >= 1 && n < 3000 && simAreaReady()){ step(); acc -= 1; n++; } JULUI.minutt(jul, 0); } }
  if (WAKE_BACK && !CATCH_LEFT){ WAKE_BACK = false; if (asleep()) wakeEarly(true); }
  if (catchDark()){ if (now - lastSave > 5000){ save(); lastSave = now; } return; }
  heatTick();
  if (!G3.isActive()){ renderDyn(); if (AISSEL) renderAisCard(); heatPaint(); } renderHud(); renderClock(); renderActs(); DOCK.tick(); showroomTick(); HUI.tick(); OWNEYES.tick(); energyUi(); turFotoUi(); lopUi(); hopUi(); INSTR.renderGPS(); renderRouteTools(); tutUpdate(); PHONE.status(); PHONE.tickHome();
  if (S.order) deliverOrder();
  // the chart's night colours follow the sun: drawn again when they change
  if (S.t !== CHN.t){ CHN.t = S.t; if (chartNight() !== CHN.v && document.body.classList.contains('vplot')) renderBase(); }
  const pnow = performance.now();
  if ((panelDirty || pnow - lastPanel > 1000) && !panelBusy()){ renderPanel(); lastPanel = pnow; panelDirty = false; }
  if (now - lastSave > 5000){ save(); lastSave = now; if (streakTouch()) refreshAll(); ruTips(); }
}
// the yard hands over a new build in Finnsnes: in exchange for the vessel it was ordered against (once she is moored there), or as an
// extra vessel for the fleet (vid null)
// (no building time since 13.10.2026: a new build is delivered when it is bought; an order from before is delivered now, the vessel it
// replaces swapped wherever she lies in port, and a vessel for the fleet at the harbour of the one followed, or Finnsnes)
function deliverOrder(){
  const o = S.order, k = o.type, tv = o.vid === null ? null : vesselById(o.vid || S.cur);
  if (!tv){ S.order = null; const v = newVesselObj(k, yardFor(k, S.boat.status === 'port' && S.boat.port ? S.boat.port : 'finnsnes')); log('Overtok ' + VESSELS[k].name.no + ' fra verftet. Hun heter «' + v.boatName + '» og ligger i ' + portById(vget(v, 'boat').port).name + '.', 'Took delivery of the ' + VESSELS[k].name.en + ' from the yard. She is called «' + v.boatName + '» and lies at ' + portById(vget(v, 'boat').port).name + '.');
    msg('Verftet', 'Den nye båten, «' + v.boatName + '», er levert og ligger klar.', 'The new vessel, the «' + v.boatName + '», has been delivered and is ready.'); save(); return; }
  const b = vget(tv, 'boat'); if (b.status !== 'port' || !b.port) return;
  S.order = null; onVessel(tv, () => PHONE.switchVessel(k)); save();
}
// (the hand off the helm first, so the save has the engine in neutral: core/16-helm.js helmHidden)
document.addEventListener('visibilitychange', () => { helmHidden(document.hidden); if (document.hidden) save(); else tabMine(); });
window.addEventListener('pagehide', () => { helmHidden(true); save(); });
window.addEventListener('pageshow', () => helmHidden(document.hidden));

// ---------- chrome ----------
function applyLang(){
  document.documentElement.lang = S.lang === 'no' ? 'no' : 'en'; document.title = gameName(S.lang);   // (the tab's name follows the language, steg 233)
  document.querySelectorAll('[data-t]').forEach(el => el.textContent = t(el.dataset.t));
  { const o = $('pace').options; o[0].textContent = t('pace1'); for (let i = 1; i < o.length; i++) o[i].textContent = fmt(GAME_RATE * +o[i].value) + '×'; }
  $('lang').textContent = S.lang === 'no' ? 'EN' : 'NO';
  $('bkToday').textContent = t('today'); $('logbook').setAttribute('aria-label', S.lang === 'no' ? 'Dekksdagbok' : 'Deck log'); { const tb = document.querySelector('#logbook .lbk-tab'); if (tb) tb.textContent = S.lang === 'no' ? 'DEKKSDAGBOK' : 'DECK LOG'; }   // (the tab on its spine, steg 233)
  document.querySelector('#plotTop .pt-title').textContent = S.lang === 'no' ? 'Kartplotter' : 'Chart plotter';
  $('view3d').textContent = (typeof G3 !== 'undefined' && G3.isActive()) ? t('view_chart') : '3D';
  $('lang').setAttribute('aria-label', S.lang === 'no' ? 'Switch to English' : 'Bytt til norsk');
  if ($('zin')) $('zin').setAttribute('aria-label', t('zin')); if ($('zout')) $('zout').setAttribute('aria-label', t('zout')); $('zboat').setAttribute('aria-label', t('zboat'));
  svg.setAttribute('aria-label', S.lang === 'no' ? 'Sjøkart' : 'Sea chart');
}
$('view3d').onclick = () => G3.toggle();
// ---------- screens: full-screen 3D, or the chart plotter for route planning ----------
function setBodyView(v3d){ if (v3d && typeof KK !== 'undefined' && KK.on) kkChart(false);   // Kystkartet off with the chart (ui/05h-kystkart.js)
  document.body.classList.remove('drawer'); if (v3d) plotSetOpen(false); document.body.classList.toggle('v3d', v3d); document.body.classList.toggle('vplot', !v3d);
  if (v3d) chartWant(null);   // discard waiting chart loads as soon as the plotter closes
  if (!v3d && typeof HJQ !== 'undefined') HJQ.feste($('ecSet'), 'kartplotter');   // («?» before Innstillinger, OV8)
  if (S && S.boat && typeof renderHud === 'function') renderHud(); }   // (D6: a tablet upright has the whole box in 3D and the strip in the plotter, at once and not on the next tick)
// the chart plotter opens on the boat, PLOT_KM km of chart from top to bottom (the user's wish 02.10.2026); it is opened from the
// little chart in 3D (#miniPlot, ui/03e-miniplot.js), the dock's Auto-nav and the tutorial
const PLOT_KM = 6;
function openPlotter(){
  const p = S.boat.pos; view.cx = p.x; view.cy = p.y; view.z = MAP_H / PLOT_KM;
  if (G3.isActive()) G3.show(false); else { setBodyView(false); tab = 'route'; renderPanel(); applyView(); renderStatic(); renderDyn(); }
}
// «Innstillinger» in the top bar: the chart's and the echo sounder's settings, which were at the top of the side panel
function plotSetRender(){
  const el = $('plotSet'); if (el.hidden) return;
  el.innerHTML = '<div class="ps-h"><b>' + (S.lang === 'no' ? 'Kartplotter og ekkolodd' : 'Chart plotter and echo sounder') + '</b><button type="button" data-x aria-label="Lukk">✕</button></div>' + chartSettings() + heatReadout();
}
function plotSetOpen(on){ const el = $('plotSet'); el.hidden = !on; $('ecSet').classList.toggle('on', on); plotSetRender(); }
$('ecSet').onclick = () => plotSetOpen($('plotSet').hidden);
$('plotSet').addEventListener('click', e => { if (e.target.closest('[data-x]')){ plotSetOpen(false); return; } const el = e.target.closest('[data-act]'); if (el && !el.disabled){ doAct(el); plotSetRender(); } });
// «Lukk» after the 3D view was lost in play (tilbakemelding #1157, a Tab S7 FE): a lost context the browser did not give back, or one lost
// with the 3D view on the screen (view3d.js does not build it again without a reload, and reloads by itself at most once in ten minutes),
// left G3.show saying only that the device had no 3D, and the chart could not be closed. The player's own tap saves and loads the page,
// which builds the view anew; a tap cannot loop. (This listener is added before the view's own, so it sees the 3D still on the screen.)
{ let lost = false, in3d = false;
  $('gl').addEventListener('webglcontextlost', () => { lost = true; in3d = in3d || document.body.classList.contains('v3d'); });
  const close3d = () => {
    const c = $('gl'), g = lost ? (c.getContext('webgl2') || c.getContext('webgl')) : null;
    if (lost && !G3.isActive() && ((g && g.isContextLost()) || in3d)){ toast(S.lang === 'en' ? 'The 3D view was lost. The game is saved and loads again …' : '3D-visningen ble borte. Spillet lagres og lastes på nytt …'); save(); setTimeout(() => location.reload(), 600); return; }
    G3.show(true); };
  $('plotClose').onclick = close3d; $('ecClose').onclick = close3d; }
// the camera's left and right on a drag, as the player chose (#501, Innstillinger -> Spill): one switch for the mouse, one for a finger,
// read by the 3D view (view3d/25-controls.js), the pub and the naust; up and down are never turned
function camTurnSign(e){ const st = S.settings || {}; return (e && e.pointerType === 'touch' ? st.camInvTouch : st.camInvMus) ? -1 : 1; }
// Esc on a keyboard (Discord 10.12.2026: «lukke kart/navigasjons-visningen med ESC»): one press closes the topmost layer, and only it.
// Taken on the window before the layers' own listeners (the phone, the book and the dock each had one, so one Esc could close two);
// a text field and the search box keep their own, and a dialog keeps the key from what is under it. Last the chart plotter goes back to 3D, as
// «Lukk» does (not when 3D could not start: on3dFail hides «Lukk»)
window.addEventListener('keydown', e => {
  if (e.key !== 'Escape' || e.defaultPrevented) return;
  const ae = document.activeElement, m = $('modal'), bc = document.body.classList;
  if ((ae && /^(INPUT|TEXTAREA|SELECT)$/.test(ae.tagName)) || (SRCH.el && !SRCH.el.hidden)) return;
  // (a dialog over the rest: Esc closes nothing under it; the card over the little chart is closed alone, the independent check 12.12.2026)
  let done = true;
  if (m && !m.hidden){ /* the dialog's own buttons decide */ }
  else if (hudCard) hudCardOpen(false);
  else if (!$('plotSet').hidden) plotSetOpen(false);
  else if (PHONE.isOpen()) PHONE.show(false);
  else if (BOOK.isOpen()) BOOK.close();
  else if (DOCK.page) DOCK.close();
  else if (bc.contains('drawer')) bc.remove('drawer');
  else if (bc.contains('vplot') && !$('plotClose').hidden && SIMREADY) G3.show(true);
  else done = false;
  if (done){ e.preventDefault(); e.stopImmediatePropagation(); }
}, true);
$('ecRoute').onclick = () => document.body.classList.toggle('drawer');
// the route list's tab: sideways the list slides off to the right, upright it goes down (and back); the map is laid out again
{ const tab = document.createElement('button'); tab.id = 'sideTab'; tab.type = 'button'; tab.setAttribute('aria-label', 'Rute');
  tab.innerHTML = '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"><path d="M9 5l7 7-7 7"/></svg><span class="st-t"></span>';
  $('side').prepend(tab);
  tab.onclick = e => { e.stopPropagation(); const b = document.body; if (window.innerWidth <= 700) b.classList.toggle('drawer'); else { b.classList.toggle('sidehide'); applyView(); scheduleStatic(); } }; }
$('camBtn').onclick = () => { if (G3.kino()) G3.kino(false); OWNEYES.next(); kinoUi(); updateMapButtons(); OWNEYES.tick(); };
// the cinema (view3d.js KINO): the camera films the trip by itself; «Skjul» hides everything on the screen but these two buttons
function kinoUi(){ const on = G3.kino(); $('kinoBtn').classList.toggle('on', on); $('kinoHud').hidden = !on; if (!on) document.body.classList.remove('kino-clean');
  $('kinoHud').textContent = document.body.classList.contains('kino-clean') ? (S.lang === 'no' ? 'Vis' : 'Show') : (S.lang === 'no' ? 'Skjul' : 'Hide'); }
$('kinoBtn').onclick = () => { G3.kino(!G3.kino()); kinoUi(); };
$('kinoHud').onclick = () => { document.body.classList.toggle('kino-clean'); kinoUi(); };
$('fotoBtn').onclick = () => turFotoShoot(null);
$('phoneFab').onclick = () => PHONE.toggle();
$('plotStyle').onclick = () => {};
hooks.on3dFail = () => { setBodyView(false); catchHold(loaderGone); $('plotClose').hidden = true; tab = 'route'; renderPanel(); applyView(); renderStatic(); renderDyn(); };
