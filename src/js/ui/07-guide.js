function renderClock(){
  $('clock').textContent = clockStr(S.t / 60);
  const c = $('cash'); c.textContent = kr(cashShown()); c.classList.toggle('neg', S.cash < 0);
}

// the fishing chart needs the plotter on the vessel you follow; the wish is kept, so it comes back on a vessel that has one
// the plant is closed: when it opens. There is no button to wait for it: every player is on the same clock, and nothing moves it on
// for one of them (Jonas 05.10.2026: «alle spillerne skal gå på samme klokke og dato i spillet så da kan man under ingen
// omstendigheter tulle med tiden»)
function mottakShut(){ const no = S.lang === 'no'; return '<button class="btn" disabled>' + (no ? 'Mottaket er stengt · åpner ' : 'The plant is closed · opens ') + mottakWhen(S.t / 60, no) + '</button>'; }
function chartMode(){ return S.settings.chart === 'fish' && S.equip.plotter ? 'fish' : 'nav'; }
// the chart's night colours (the user's list 04.10.2026): on, off, or by the sun where the boat is (below 4 degrees under the horizon)
function chartNight(){ const m = S.settings.chartNight || 'auto'; if (m !== 'auto') return m === 'night'; try { return sunAt(S.t / 60, S.boat.pos).el < -4; } catch (e){ return false; } }
// the echo sounder and the sonar, on or off, and the species they show (only CHIRP and sonar tell the species apart)
function echoSettings(){
  const L = (no, en) => S.lang === 'no' ? no : en, st = S.settings, tier = heatTier(), sp = heatSpecies();
  const onoff = (act, on) => '<div class="seg sm"><button type="button" data-act="' + act + '" data-on="1" class="' + (on ? 'on' : '') + '">' + L('På', 'On') + '</button><button type="button" data-act="' + act + '" data-on="0" class="' + (on ? '' : 'on') + '">' + L('Av', 'Off') + '</button></div>';
  let h = '<div class="kv ek"><span>' + (S.equip.chirp ? L('CHIRP-ekkolodd', 'CHIRP echo sounder') : L('Ekkolodd', 'Echo sounder')) + '</span>' + onoff('echo', st.echo !== false) + '</div>';
  if (S.equip.sonar) h += '<div class="kv ek"><span>' + L('Sonar', 'Sonar') + '</span>' + onoff('sonar', st.sonar !== false) + '</div>';
  // the radar's picture over the chart (steg 181, ui/03h-radar.js): only its picture; Autonav uses the radar whether it is shown or not
  const rk = typeof radarKind === 'function' ? radarKind() : null;
  if (rk) h += '<div class="kv ek"><span>' + L('Radarbilde', 'Radar picture') + ' · ' + RADAR.kinds[rk].nm + ' nm</span>' + onoff('radar', st.radar !== false) + '</div>';
  // what the picture shows (Discord 10.12.2026: «Hva er egentlig greia med den store radaren? Gjør ho bare alt oransj?»): the colours in a line
  if (rk && st.radar !== false){ const C = RADV.COL, sw = c => '<i class="rdk" style="background:' + c + '"></i>';
    h += '<p class="note rdleg">' + sw(C.land) + L('land', 'land') + ' · ' + sw(C.echo) + L('båter', 'boats') + ' · ' + sw(C.danger) + L('rød ring: fare for sammenstøt', 'red ring: risk of collision') + ' · ' + sw(C.bird) + L('sjøfugl over fisk (godt for juksa, ikke om vinteren)', 'seabirds over fish (good for the jig, not in winter)') + ' · ' + sw(C.buoyEdge) + L('egne bøyer', 'your buoys') + ' · ' + sw('rgb(' + radarRainCol().c.join(',') + ')') + L('byger, regn og snø (driver med vinden)', 'showers, rain and snow (drifting with the wind)') + '</p>'; }
  if (tier && HEAT.tiers[tier].pick) h += '<div class="seg hsp">' + [['all', L('Alle', 'All')]].concat(HEAT.sp.map(k => [k, L(SPECIES[k].no, SPECIES[k].en)])).map(([k, n]) => '<button type="button" data-act="hsp" data-s="' + k + '" class="' + (sp === k ? 'on' : '') + '">' + n + '</button>').join('') + '</div>';
  else if (tier) h += '<p class="note">' + L('Artsvalg krever CHIRP-ekkolodd eller sonar.', 'Choosing the species needs a CHIRP echo sounder or a sonar.') + '</p>';
  return h;
}
function chartSettings(){
  const L = (no, en) => S.lang === 'no' ? no : en, fish = chartMode() === 'fish', sd = safeDepth();
  return '<div class="ecs"><div class="seg"><button type="button" data-act="cm" data-m="nav" class="' + (fish ? '' : 'on') + '">' + L('Navigasjon', 'Navigation') + '</button><button type="button" data-act="cm" data-m="fish" class="' + (fish ? 'on' : '') + '">' + L('Fiskekart', 'Fishing chart') + (S.equip.plotter ? '' : ' 🔒') + '</button></div>' +
    (fish ? '' : '<div class="seg">' + [['auto', 'Auto', 'Auto'], ['day', 'Dag', 'Day'], ['night', 'Natt', 'Night']].map(([k, no, en]) => '<button type="button" data-act="cn" data-m="' + k + '" class="' + ((S.settings.chartNight || 'auto') === k ? 'on' : '') + '">' + L(no, en) + '</button>').join('') + '</div>') +
    '<div class="seg">' + [['on', 'Regellag på', 'Rule layer on'], ['off', 'Av', 'Off']].map(([k, no, en]) => '<button type="button" data-act="rl" data-m="' + k + '" class="' + ((S.settings.ruleLayer !== false) === (k === 'on') ? 'on' : '') + '">' + L(no, en) + '</button>').join('') + '</div>' +
    '<div class="kv"><span>' + L('Sikker dybde', 'Safety depth') + '</span><span class="sdv"><button type="button" data-act="sd-">−</button><b>' + sd + ' m</b><button type="button" data-act="sd+">+</button></span></div>' +
    '<p class="note">' + (fish ? L('Havbunnen i farger med dybdekoter. Bruk den til å finne kanter og grunner med fisk.', 'The seabed in colour with depth contours. Use it to find edges and banks holding fish.') : L('Blått er grunnere enn sikker dybde. Båten stikker ', 'Blue is shallower than the safety depth. The boat draws ') + fmt(BOAT.draft, 1) + ' m.') + '</p>' + echoSettings() + '</div>';
}
// the speed slider (Jonas 06.11.2026, full speed by default): its top step is «Full fart», the top speed the boat has now (core speedPin);
// the top step is the top speed rounded up, so a top speed of 10.5 knots is reached (with steps of a knot from 2 it was not)
const spdTop = () => 2 + Math.ceil(Math.max(0, (BOAT.vmax || 2) - 2) - 1e-9);
const spdVal = (kn, full) => full ? spdTop() : Math.min(Math.round(kn), spdTop() - 1);
const spdTxt = (kn, full) => full ? (S.lang === 'en' ? 'Full speed ' : 'Full fart ') + fmt(BOAT.vmax, BOAT.vmax % 1 ? 1 : 0) + ' kn' : fmt(kn, 0) + ' kn';
function panelRoute(){
  const b = S.boat, h = [];
  // the chart's and the echo sounder's settings are under «Innstillinger» in the top bar (08-actions.js plotSetRender)
  if (b.status === 'tow' && b.tow){
    const tw = b.tow, no = S.lang === 'no', port = portById(tw.port);
    h.push('<h3>' + statusText() + '</h3><p>' + (no ? 'Redningsskøyta fra ' + tw.base + ' sleper deg til ' + port.name + '.' : 'The rescue boat from ' + tw.base + ' tows you to ' + port.name + '.') + '</p>');
    // no fast forward: the tow takes the time it takes on the clock everyone shares
    return h.join('');
  }
  if (b.status === 'adrift'){
    h.push('<h3>' + t('st_adrift') + '</h3><p class="bad">' + t('adrift_msg') + '</p>');
    h.push('<div class="btns"><button class="btn primary" data-act="tow">' + t('tow', kr(PRICE.tow)) + '</button></div>');
    return h.join('');
  }
  if (S.plan && S.plan.depAt){
    const H1 = S.plan.depAt / 60, rest = S.plan.wps.slice(S.plan.idx), nos = wpNos(S.plan.wps), way = styrHeld(S.plan);   // (way: held only till Autonav has the way, 17d-styr.js styrFirst: no hour is set, and she casts off by herself)
    h.push(way ? '<h3>' + statusText() + '</h3><p>' + GL('Båten kaster loss når veien er klar.', 'The boat casts off when the way is ready.') + '</p>' : '<h3>' + t('dep_planned') + '</h3><p>' + dayStr(H1) + ' ' + hm(H1) + ' <small class="note">' + inReal(S.plan.depAt - S.t) + '</small> · ' + dirName(windDir(H1)) + ' ' + fmt(fcWind(H1, S.t / 60), 0) + ' m/s</p>');
    h.push('<ul class="wps">' + rest.map((w, i) => wpMid(w, i, rest) ? '' : '<li' + (w.auto ? ' class="auto"' : '') + '><span class="n' + (w.fish > 0 ? ' f' : '') + '">' + wpName(nos[S.plan.idx + i]) + '</span><span class="lbl">' + (w.port ? portById(w.port).name : coordStr(w)) + '<small>' + (w.port ? '' : w.auto ? wpTag(w) : (w.fish > 0 ? t('fish_h', w.fish) : t('no_fish'))) + '</small></span></li>').join('') + '</ul>');
    h.push('<div class="btns">' + (way ? '' : '<button class="btn primary" data-act="depnow">' + t('dep_go') + '</button>') + '<button class="btn" data-act="depcancel">' + t('dep_cancel') + '</button></div>');
    return h.join('');
  }
  if (S.plan && b.status !== 'idle'){
    const rest = S.plan.wps.slice(S.plan.idx), nos = wpNos(S.plan.wps);
    h.push('<h3>' + (S.plan.returning ? t('ret_active') : t('active')) + '</h3>');
    h.push('<ul class="wps">' + rest.map((w, i) => wpMid(w, i, rest) ? '' : '<li' + (w.auto ? ' class="auto"' : '') + '><span class="n' + (w.fish > 0 ? ' f' : '') + '">' + wpName(nos[S.plan.idx + i]) + '</span><span class="lbl">' + (w.port ? portById(w.port).name : coordStr(w)) + '<small>' + (w.port ? '' : w.auto && !w.act && !(w.fish > 0) ? wpTag(w) : (w.act ? wpActLabel(w.act) + (w.fish > 0 ? ', ' : '') : '') + (w.fish > 0 ? t('fish_h', w.fish) : w.act ? '' : t('no_fish'))) + '</small></span></li>').join('') + '</ul>');
    h.push('<div class="range step2"><button class="sb" data-act="spdstep" data-id="spdLive" data-d="-1" aria-label="−">−</button><input type="range" min="2" max="' + spdTop() + '" step="1" value="' + spdVal(S.plan.speed, S.plan.full) + '" id="spdLive" aria-label="' + t('speed') + '"><button class="sb" data-act="spdstep" data-id="spdLive" data-d="1" aria-label="+">+</button><output id="spdLiveOut">' + spdTxt(S.plan.speed, S.plan.full) + '</output></div>');
    if (b.status === 'sailing' && b.v < S.plan.speed - 0.5) h.push('<p class="note">' + t('speed_live') + ': ' + fmt(b.v, 0) + ' kn (' + t('waves').toLowerCase() + ')</p>');
    h.push('<div class="btns">' + (S.plan.returning || tutOn() ? '' : '<button class="btn" data-act="retrace">' + (planOn() ? (S.lang === 'no' ? 'Tilbake til havna' : 'Back to the harbour') : t('retrace')) + '</button>') + (b.status === 'sailing' ? '<button class="btn" data-act="stop">' + t('stop') + '</button>' : '') +
      // (fishing on one of the route's places: its rest becomes the draft to change, and she fishes on; Discord 12.12.2026)
      (b.status === 'fishing' && !S.plan.ops && !S.plan.returning && !S.plan.mob && !S.plan.halt && !tutOn() ? '<button class="btn" data-act="planedit">' + (S.lang === 'no' ? 'Endre ruta' : 'Change the route') + '</button>' : '') + '</div>');
    return h.join('');
  }
  h.push('<p class="note">' + t('route_hint') + (S.marks.some(markLive) ? ' ' + t('marks_n') : '') + '</p>');
  if (LEIA_BUSY || LEIA_ARM) h.push('<p class="leiahint">' + (LEIA_BUSY ? (S.lang === 'no' ? 'Finner leia …' : 'Finding the fairway …') : (S.lang === 'no' ? 'Autonav: trykk i kartet der du vil. Båten holder seg unna land, grunner og skjær. Så trykker du «Kast loss».' : 'Autonav: tap the chart where you want to go. The boat keeps off land, shallows and rocks. Then tap «Cast off».')) + '</p>');
  if (!S.draft.length){ h.push('<p>' + t(b.status === 'port' && b.port === 'finnsnes' && !(S.tut && S.tut.f) ? 'route_empty_fs' : 'route_empty') + '</p>');
    return h.join(''); }
  const tl = draftTimeline(), L = (no, en) => S.lang === 'no' ? no : en, when = T => hm(T / 60) + ' <small>' + inReal(T - S.t) + '</small>';
  const nos = wpNos(S.draft); let nmWay = 0, mids = 0;   // (the way along the bane's own points, on the card of the stop they lead to)
  h.push('<ul class="wps wpcards"><li class="wpc wp0"><div class="wh"><span class="n">' + wpName(0) + '</span><span class="lbl">' + (b.status === 'port' ? portById(b.port).name : L('Båten', 'The boat')) + '<small>' + coordStr(b.pos) + '</small></span></div><div class="wg"><span>' + L('Avgang ', 'Departs ') + '<b>' + (tl.dep - S.t < 1 ? L('nå', 'now') : when(tl.dep)) + '</b></span></div></li>' + S.draft.map((w, i) => {
    if (wpMid(w, i, S.draft)){ nmWay += tl.legs[i].nm; mids++; return ''; }
    const lg = tl.legs[i], nm = nmWay + lg.nm, bent = mids > 0, lbl = w.port ? portById(w.port).name : coordStr(w);
    const ctl = w.port ? '' : '<span class="step"><button data-act="fm" data-i="' + i + '" aria-label="−">−</button><output>' + (w.fish > 0 ? t('fish_h', w.fish) : t('no_fish')) + '</output><button data-act="fp" data-i="' + i + '" aria-label="+">+</button></span>';
    const gch = w.port ? '' : '<button class="gchip' + (w.act ? ' on' : '') + '" data-act="gwp" data-i="' + i + '">' + wpActLabel(w.act) + '</button>';
    nmWay = mids = 0;
    return '<li class="wpc' + (w.auto ? ' auto' : '') + '" data-i="' + i + '"><div class="wh"><span class="n' + (wpStop(w) && !w.port ? ' f' : '') + '">' + wpName(nos[i]) + '</span><span class="lbl">' + lbl + (w.auto ? '<small>' + wpTag(w) + '</small>' : w.port ? '' : '') + '</span><button class="x" data-act="rm" data-i="' + i + '" aria-label="×">×</button></div>' +
      '<div class="wg"><span>' + (bent ? 'Autonav' : L('Kurs ', 'Course ') + '<b>' + deg3s(lg.crs) + '</b>') + '</span><span><b>' + fmt(nm, nm < 10 ? 2 : 1) + '</b> nm</span><span>ETA <b>' + when(lg.arrive) + '</b></span></div>' +
      (w.port ? '' : '<div class="wf">' + ctl + gch + '</div>') + ((rb => rb ? '<p class="bad wrule">✕ ' + rb + '</p>' : '')(ruWpMsg(w))) + '</li>';
  }).join('') + '</ul>');
  const e = tl.plot || estimate();
  h.push('<div class="range step2"><button class="sb" data-act="spdstep" data-id="spd" data-d="-1" aria-label="−">−</button><input type="range" min="2" max="' + spdTop() + '" step="1" value="' + spdVal(S.draftSpeed, S.draftFull) + '" id="spd" aria-label="' + t('speed') + '"><button class="sb" data-act="spdstep" data-id="spd" data-d="1" aria-label="+">+</button><output id="spdOut">' + spdTxt(S.draftSpeed, S.draftFull) + ', ' + t('lpnm', fmt(fuelLph(S.draftSpeed, windAt(S.t / 60)) / S.draftSpeed, 2)) + '</output></div>');
  { const H0 = S.t / 60, opts = ['<option value="">' + t('dep_now') + '</option>'];
    for (let k = 1; k <= 36; k++){ const m = (Math.floor(H0) + k) * 60, H1 = m / 60; opts.push('<option value="' + m + '"' + (S.draftDep === m ? ' selected' : '') + '>' + (gDate(H1).getUTCDate() !== gDate(H0).getUTCDate() ? dayStr(H1).split(' ')[0] + ' ' : '') + hm(H1) + ' · ' + dirName(windDir(H1)) + ' ' + fmt(fcWind(H1, H0), 0) + ' m/s</option>'); }
    h.push('<div class="kv"><span>' + t('departure') + '</span><span><select id="dep" class="depsel">' + opts.join('') + '</select></span></div>'); }
  h.push('<div class="kv"><span>' + t('dist') + '</span><span>' + fmt(e.nm, 1) + ' nm</span></div>');
  h.push('<div class="kv"><span>' + t('sail_time') + '</span><span>' + dur(e.hours) + ' <small class="note">' + t('real', realDur(e.hours * 60)) + '</small></span></div>');
  if (e.fishH) h.push('<div class="kv"><span>' + t('fish_time') + '</span><span>' + dur(e.fishH) + '</span></div>');
  h.push('<div class="kv"><span>' + t('fuel_est') + '</span><span>' + fmt(e.fuel, 0) + ' L <small class="note">' + t('onboard', fmt(b.fuel, 0)) + '</small></span></div>');
  h.push('<div class="kv"><span>' + L('Turen er ferdig', 'Trip done') + '</span><span>' + when(tl.end) + '</span></div>');
  { const c = leiaCompare();
    if (S.draft.every(w => w.leia || w.port || w.auto) && S.draft.some(w => w.leia)) h.push('<p class="note leiacmp">' + (draftSeeking() ? L('Ser etter en kortere vei …', 'Looking for a shorter way …') : L('Ruta følger leia.', 'The route follows the fairway.')) + '</p>');
    else if (c){ const hrs = c.nm / e.v, fl = fuelLph(e.v, windAt(S.t / 60)) * hrs, sg = v => (v < 0 ? '−' : '+') + fmt(Math.abs(v), 1), sgm = m => (m < 0 ? '−' : '+') + Math.round(Math.abs(m)) + ' min';
      h.push('<p class="note leiacmp">' + L('Autonav: ', 'Autonav: ') + fmt(c.nm, 1) + ' nm · ' + dur(hrs) + ' · ' + fmt(fl, 1) + ' L. ' + L('Din rute: ', 'Your route: ') + sg(e.nm - c.nm) + ' nm, ' + sgm((e.hours - hrs) * 60) + ', ' + sg(e.fuel - fl) + ' L.</p>'); } }
  let can = !(planOn() && LEIA_BUSY);
  if (e.bad >= 0){ h.push('<p class="bad">' + t('crosses', legName(e.bad)) + '</p>'); can = false; }
  { const hz = draftHazards(), sd = safeDepth(), bad = legJoin(hz.map((q, i) => [q, i]).filter(x => x[0].unsafe), hzJoin); if (bad.length) h.push('<p class="warn">' + (S.lang === 'no' ? 'Gult: ' : 'Yellow: ') + bad.slice(0, 4).map(([q, i]) => (S.lang === 'no' ? 'etappe ' : 'leg ') + legName(i) + ' ('  + (q.minD < sd ? fmt(q.minD, 1) + ' m' : '') + (q.minD < sd && q.rocks ? ', ' : '') + (q.rocks ? (S.lang === 'no' ? 'skjær' : 'rocks') : '') + ')').join(', ') + '. ' + (S.lang === 'no' ? 'Sikker dybde er ' + sd + ' m, båten stikker ' + fmt(BOAT.draft, 1) + ' m. Du kan kjøre ruten, men da på egen risiko.' : 'Safety depth is ' + sd + ' m, the boat draws ' + fmt(BOAT.draft, 1) + ' m. You can run the route, at your own risk.') + '</p>'); }
  if (false){ let rk = 0, a0 = b.pos; for (const w of S.draft){ rk += rocksNear(a0, w, 0.03); a0 = w; } if (rk) h.push('<p class="warn">' + (S.lang === 'no' ? 'Ruten går tett forbi ' + rk + (rk === 1 ? ' skjær eller båe' : ' skjær og båer') + '. Sjekk kartet.' : 'The route passes close to ' + rk + (rk === 1 ? ' rock' : ' rocks') + '. Check the chart.') + '</p>'); }
  if (e.fuel > b.fuel){ h.push('<p class="bad">' + t('nofuel') + '</p>'); can = false; }
  else if (e.fuel > b.fuel * 0.8) h.push('<p class="warn">' + t('lowres') + '</p>');
  // a route that ends out at sea (H1b R8, 05.11.2026): no fuel out there, so the tank must also bring her back to the nearest bunker
  // (a sjark to Sentralbanken burns half her tank on the way out); the straight line and a tenth more, at the same speed and wind
  { const end = S.draft[S.draft.length - 1];
    if (!(e.fuel > b.fuel) && end && !end.port){ const bk = placesNear(end, 'bunker', 1)[0];
      if (bk){ const nm = kmTrue(end, bk.pt.p) * 1.1 / NM, back = fuelLph(e.v, windAt(S.t / 60)) * nm / e.v;
        if (nm > 20 && e.fuel + back > b.fuel) h.push('<p class="warn">' + t('noback', bk.pt.name, fmt(nm, 0)) + '</p>'); } } }
  { const why = typeof tutStartWhy === 'function' ? tutStartWhy() : null; if (why){ h.push('<p class="note tutwhy">' + why + '</p>'); can = false; } }   // the first trip: what «Kast loss» waits for
  if (b.status === 'fishing'){ h.push('<p class="note">' + (S.lang === 'no' ? 'Båten fisker ferdig først. Kast loss når fisket er ferdig, eller trykk «' + t('stop_fish') + '».' : 'The boat finishes the fishing first. Cast off when it is done, or tap «' + t('stop_fish') + '».') + '</p>'); can = false; }
  h.push('<div class="btns rbar"><button class="btn primary" data-act="start"' + (can ? '' : ' disabled') + '>' + t('start') + '</button><button class="btn" data-act="clear">' + t('clear') + '</button></div>');
  return h.join('');
}

function echoSvg(){
  const b = S.boat, H = S.t / 60, dep = Math.max(0, depthAt(b.pos));   // (a flat that dries, with the chart's own depths: 0 m, as the sounder)
  let tot = 0; SP.forEach(sp => tot += density(sp, b.pos, H));
  const W = 320, Hh = 110, bottom = 12 + 84 * Math.min(1, dep / 260);
  const g = ['<svg viewBox="0 0 ' + W + ' ' + Hh + '" class="echo" role="img" aria-label="' + t('echo') + '">'];
  let path = 'M0,' + Hh + ' ';
  for (let x = 0; x <= W; x += 8) path += 'L' + x + ',' + (bottom + 6 * (vn((S.t / 3 + x) / 40, 9) - 0.5)).toFixed(1) + ' ';
  path += 'L' + W + ',' + Hh + ' Z';
  g.push('<path d="' + path + '" fill="#b04a16"/>');
  const n = Math.round(Math.min(60, tot * 26));
  for (let i = 0; i < n; i++){
    // the marks stand where the cod stands in the water now: near the bottom by day, higher by night (vertZ, 03f-fiske.js)
    const zc = vertZ('torsk', cellNight(lokOfCell(b.pos), H).nt), x = Math.random() * W, y = bottom * (1 - 0.03 - zc * 0.9 - 0.25 * Math.random() * (0.4 + zc));
    g.push('<ellipse cx="' + x.toFixed(1) + '" cy="' + (y - 4).toFixed(1) + '" rx="' + (2 + Math.random() * 3).toFixed(1) + '" ry="1.6" fill="' + (Math.random() < 0.3 ? '#f2d33a' : '#4fc0e8') + '"/>');
  }
  g.push('</svg>');
  const lvl = tot < 0.15 ? 0 : tot < 0.45 ? 1 : tot < 0.9 ? 2 : 3;
  return g.join('') + '<div class="kv"><span>' + t('depth', dep) + '</span><span>' + t('echo' + lvl) + '</span></div>';
}
function panelFish(){
  const b = S.boat, h = [];
  h.push('<h3>' + t('echo') + '</h3>');
  h.push(b.status === 'port' ? '<p class="note">' + t('echo_off') + '</p>' : echoSvg());
  // (steg 162: before the fish is taken, where a catch here would be taken on purpose over the quota; 03c-heat.js heatTi)
  { const tw = heatTi(); if (tw) h.push('<p class="ti-box tiwarn">' + GL(tw[0], tw[1]) + '</p>'); }
  h.push('<h3>' + t('fishing') + '</h3>');
  const tral = !!(VESSELS[b.type] || {}).tral; if (tral) h.push(trwPanel());   // (a trawler: her own start, stop and last haul, ui/03i-trawl.js)
  else h.push('<div class="kv"><span>' + t('gear') + '</span><span class="' + (b.gear ? 'r0' : 'r2') + '">' + (b.gear ? t('gear_ok') : t('gear_lost')) + '</span></div>');
  if (tral);
  else if (b.status === 'fishing' && b.gop){ h.push('<p class="note">' + GL('Redskapsarbeid, se under.', 'Gear work, see below.') + '</p>'); }
  else if (b.status === 'fishing'){
    const L = (no, en) => S.lang === 'no' ? no : en, dk = deckPending() > 0.5;
    h.push('<p>' + t('fish_left', dur((b.fishUntil - S.t) / 60)) + ' <small class="note">' + inReal(b.fishUntil - S.t) + '</small></p><div class="btns"><button class="btn" data-act="stopfish">' + t('stop_fish') + '</button>' +
      (b.deckStop && !b.deckEnd ? '<button class="btn" data-act="deckgo">' + L('Fisk videre', 'Fish on') + '</button>' : dk ? '<button class="btn" data-act="deckstop">' + L('Stopp og sløy', 'Stop and gut') + '</button>' : '') + '</div>');
  } else if (b.status === 'idle'){
    h.push('<div class="btns"><span class="step"><button data-act="fh-" aria-label="−">−</button><output>' + t('fish_h', S.fishPlanH) + '</output><button data-act="fh+" aria-label="+">+</button></span><button class="btn primary" data-act="startfish">' + t('start_fish') + '</button></div>');
  } else h.push('<p class="note">' + t('fish_where') + '</p>');
  h.push('<h3>' + t('handling') + '</h3>');
  h.push('<p class="note">' + (S.lang === 'no' ? 'Fisken blør du idet den kommer over ripa, og så ligger den i bløggekaret til den blir sløyd og iset.' : 'The fish is bled as it comes over the rail and lies in the bleeding tub until it is gutted and iced.') + '</p>');
  h.push(gutToggle(b));
  if (holdTotal() > 0.5) h.push('<p class="note"><b>' + deckText(false) + '</b></p>');
  // who guts and who ices is set in the crew menu (Mannskap), not here (the user's wish 03.10.2026)
  h.push('<p class="note">' + (S.lang === 'no' ? 'Hvem som sløyer og iser, setter du under «Mannskap».' : 'Who guts and who ices is set under «Crew».') + '</p>');
  h.push(gearPanel());
  return h.join('');
}
// round or gutted, the boat's own choice (R1, core/13-work.js catchGut; docs/planer/etter-tonys-test.md 1.3): here and on the boat's page
// in the operations plan (ui/05d-plan2.js). Not on the snow crab vessel or an ocean vessel (their factory sees to it), nor in the first
// trip, which lands round whatever is chosen
const GUT_WHY = ['Rund: mottaket sløyer, −0,30 kr/kg på hyse og sei, ingen lever og rogn. Sløyd: lever og rogn på seddelen (torsk 5 % lever, rogn 4 % i januar–april), og fisken tar mindre plass i rommet (sløyd torsk uten hode og innvoller er en tredel lettere).',
  'Whole, ungutted (round): the buyer guts, −0.30 kr/kg on haddock and saithe, no liver or roe. Gutted: liver and roe on the landing note (cod 5 % liver, roe 4 % in January–April), and the fish takes up less room in the hold (headed and gutted cod is a third lighter).'];
// what the hold's room is made of, under the hold's bar (Magnus 14.12.2026: «add these findings as tooltips and guides in the game»)
const HOLD_WHY = ['Rommet fylles av fisken slik den ligger, sløyd uten hode og innvoller når den sløyes, og av isen på den (0,3 kg per kg fisk, mindre med isolert eller kjølt rom). Kvoten, prisen og bestillingene regnes i rund vekt.',
  'The room fills with the fish as it lies, gutted without head and guts when it is gutted, and with the ice on it (0.3 kg per kg of fish, less with an insulated or chilled hold). The quota, the price and the orders go by round weight.'];
const gutChoice = () => !snoVessel() && BOAT.cls !== 'hav' && !tutRound();
function gutToggle(b){
  if (!gutChoice()) return '';
  return '<label class="tog"><input type="checkbox" id="setGut"' + (b.gutAboard !== false ? ' checked' : '') + '><span>' + GL('Sløy om bord', 'Gut aboard') + '<small>' + GL(GUT_WHY[0], GUT_WHY[1]) + '</small></span></label>';
}
// what a kilo of the lot x is worth now, the mean of the nearest plants: by its own class, as sell() pays it (#2038: every king crab was
// priced as the class SPECIES.ref). Shellfish landed alive have no grades and are worth nothing dead; a wreck lot, V, is paid 1 kr/kg for
// meal, not 0
function valueEst(x){
  const sd = SPECIES[x.sp], live = !!(sd.shell && sd.live), g = grade(x.fresh); if (live ? (x.fresh || 0) < KC.dead : g === 'V') return live ? 0 : 1;
  const H = S.t / 60, c = x.cls != null ? x.cls : sd.ref, ps = plantsNear(S.boat.pos, 8).map(q => clsPrice(q.pt, x.sp, c, H, live ? false : x.hook, !live && x.frozen));
  return ps.reduce((a, v) => a + v, 0) / ps.length * (live ? 1 : GM[g]);
}
function panelHold(){
  const b = S.boat, HF = holdFmt(), tot = HF.round, h = [], L = (no, en) => S.lang === 'no' ? no : en;
  h.push('<div class="kv"><span>' + t('load') + '</span><span>' + HF.txt + (HF.fz ? ' ' + L('produkt', 'product') : '') + '</span></div>' + holdBar(HF));
  if (HF.ice > 0.5) h.push('<div class="kv hleg"><span><i class="hk"></i>' + L('Fisk', 'Fish') + ' ' + HF.fish + '</span><span><i class="hk ice"></i>' + L('Is på fisken', 'Ice on the fish') + ' ' + HF.iceTxt + '</span></div>');
  if (HF.round > 0.5) h.push('<div class="kv"><span>' + L('Rund vekt', 'Round weight') + '</span><span>' + HF.rnd + '</span></div>');
  if (HF.round > 0.5) h.push('<p class="note">' + L(HOLD_WHY[0], HOLD_WHY[1]) + '</p>');
  if (snoTanks()) h.push('<div class="kv"><span>' + L('Tankene', 'The tanks') + '</span><span>' + fmt(tankLoad() / 1000, 1) + ' / ' + fmt(tankCap() / 1000, 0) + ' t ' + L('levende', 'live') + (snoLive() ? '' : ' · ' + L('frysetur', 'frozen trip')) + '</span></div><div class="bar"><i style="width:' + (100 * tankLoad() / Math.max(1, tankCap())).toFixed(1) + '%"></i></div>');   // (H3b)
  if (BOAT.iceCap > 0) h.push('<div class="kv"><span>' + t('ice') + '</span><span>' + fmt(b.ice, 0) + ' / ' + BOAT.iceCap + ' kg</span></div>');
  h.push('<div class="kv"><span>' + t('fuel') + '</span><span>' + fmt(b.fuel, 0) + ' / ' + BOAT.fuelCap + ' L</span></div>');
  h.push(gutToggle(b));   // (R1: Om bord, Lasterom, where UI 2 shows the hold; the Fishing tab of the side panel has it too)
  if (!tot){ h.push('<p class="note">' + t('hold_empty') + '</p>'); return h.join(''); }
  const agg = {}, vk = {};   // (vk: the value a kilo of the lots alike, reckoned once a drawing)
  // (the snow crab by what it is: the clusters done and waiting, the live crab, the dead crab for meal; H3b)
  const sf = x => x.sp !== 'snokrabbe' ? null : x.tank ? 'lev' : x.rund ? 'rund' : x.frozen ? 'klor' : 'fab', SFN = {klor:L('klør, fryst', 'clusters, frozen'), fab:L('venter i fabrikken', 'waiting in the factory'), lev:L('levende', 'live'), rund:L('død, rund', 'dead, round')};
  for (const x of S.hold){ const g = grade(x.fresh), f = sf(x), k = x.sp + g + (f || ''); agg[k] = agg[k] || {sp:x.sp, g, kg:0, f, v:0}; agg[k].kg += x.kg; if (f){ const pt = (plantsNear(S.boat.pos, 1)[0] || {}).pt; agg[k].v += x.kg * snoPrice(pt, x, S.t / 60); }
    else { const q = [x.sp, x.cls, g, (x.fresh || 0) < KC.dead, x.hook, !!x.frozen].join('|'); if (vk[q] == null) vk[q] = valueEst(x); agg[k].v += x.kg * vk[q]; } }
  const rows = Object.values(agg).sort((a, c) => ALLSP.indexOf(a.sp) - ALLSP.indexOf(c.sp) || 'EABX'.indexOf(a.g) - 'EABX'.indexOf(c.g));
  let sum = 0;
  h.push('<table class="tbl"><thead><tr><th>' + t('species') + '</th><th>' + t('quality') + '</th><th>' + t('kg') + '</th><th>' + t('value') + '</th></tr></thead><tbody>');
  rows.forEach(r => { const v = r.v; sum += v; h.push('<tr><td>' + spName(r.sp) + '</td><td>' + (r.f ? SFN[r.f] : t('grade_' + r.g)) + '</td><td>' + fmt(r.kg, 0) + '</td><td>' + kr(v) + '</td></tr>'); });
  h.push('<tr class="sum"><td>' + t('total') + '</td><td></td><td>' + fmt(tot, 0) + '</td><td>' + kr(sum) + '</td></tr>');
  // (steg 150) what of the hold would be confiscated if it were landed now, per species, under the sum: the hold says it before the quay does
  try { const C = landConf(S.t / 60, quotaState(), access()); for (const sp of ALLSP){ const cs = C.confBy[sp] || 0; if (!cs) continue; const kg = rows.filter(r => r.sp === sp).reduce((a, r) => a + r.kg, 0) * cs, v = rows.filter(r => r.sp === sp).reduce((a, r) => a + r.v, 0) * cs;
      // (steg 161: what was taken on purpose over the quota, and the species § 3 leaves out, get no compensation; confPay in core/03l-room.js)
      const ved = confPay({[sp]:{kg, kr:v}}, {[sp]:{kg:C.tiKg[sp] || 0}}).ved;
      // (steg 162: the same words as the quay and the landing note, TI_WHY: the part taken on purpose by its name)
      const tk = Math.min(kg, C.tiKg[sp] || 0), why = tk > 0.5 ? (ved > 0.5 ? L('; ' + fmt(tk, 0) + ' kg ' + TI_WHY[0].split(':')[0] + ' uten vederlag, 20 % for resten', '; ' + fmt(tk, 0) + ' kg ' + TI_WHY[1].split(':')[0] + ' without compensation, 20% for the rest') : L('; ' + TI_WHY[0].split(':')[0] + ', uten vederlag', '; ' + TI_WHY[1].split(':')[0] + ', without compensation')) : ved > 0.5 ? L('; du får 20 %', '; you get 20%') : L(' uten vederlag', ' without compensation');
      if (kg > 0.5) h.push('<tr class="holdconf"><td colspan="2">' + spName(sp) + L(' du ikke får betalt for nå (inndras', ' you are not paid for now (confiscated') + why + ')</td><td>' + fmt(kg, 0) + '</td><td>−' + kr(v - ved) + '</td></tr>'); } } catch (e){}
  h.push('</tbody></table>');
  h.push('<p class="note">' + t('hold_n') + '</p>');
  return h.join('');
}
function fcChart(){
  const now = S.t / 60, W = 340, Hh = 130, l = 26, r = 8, top = 8, bot = 22, max = 25;
  const x = i => l + (W - l - r) * i / 48, y = w => top + (Hh - top - bot) * (1 - Math.min(w, max) / max);
  let d = '';
  for (let i = 0; i <= 48; i++) d += (i ? 'L' : 'M') + x(i).toFixed(1) + ',' + y(fcWind(now + i, now)).toFixed(1);
  const g = ['<svg viewBox="0 0 ' + W + ' ' + Hh + '" class="fc" role="img" aria-label="' + t('fc') + '">'];
  [[10.8, 'var(--warn)'], [13.9, 'var(--bad)']].forEach(([v, c]) => g.push('<line x1="' + l + '" x2="' + (W - r) + '" y1="' + y(v) + '" y2="' + y(v) + '" stroke="' + c + '" stroke-dasharray="3 3" stroke-width="1"/>'));
  g.push('<path d="' + d + 'L' + x(48) + ',' + y(0) + ' L' + x(0) + ',' + y(0) + ' Z" fill="var(--water)" opacity=".12"/>');
  g.push('<path d="' + d + '" fill="none" stroke="var(--ink)" stroke-width="1.8"/>');
  [0, 5, 10, 15, 20, 25].forEach(v => g.push('<text x="' + (l - 5) + '" y="' + (y(v) + 3.5) + '" font-size="10" text-anchor="end" fill="var(--muted)">' + v + '</text>'));
  for (let i = 0; i <= 48; i++){ if (Math.floor(now + i) % 6 === 0) g.push('<text x="' + x(i) + '" y="' + (Hh - 6) + '" font-size="10" text-anchor="middle" fill="var(--muted)">' + hm(Math.floor(now + i)).slice(0, 2) + '</text>'); }
  g.push('</svg>');
  return g.join('');
}
function panelWx(){
  const b = S.boat, H = S.t / 60, W = windAt(H), hs = hsAt(b.pos, H), h = [], L = (no, en) => S.lang === 'no' ? no : en;
  h.push('<h3>' + t('now') + '</h3>');
  h.push('<div class="kv"><span>' + t('wind') + '</span><span>' + dirName(windDir(H)) + ' ' + fmt(W, 1) + ' m/s, ' + BFN[S.lang][beaufort(W)] + '</span></div>');
  h.push('<div class="kv"><span>' + t('waves') + ', ' + t('here').toLowerCase() + '</span><span>' + fmt(hs, 1) + ' m <span class="r' + riskHere(W, hs) + '">' + t('risk' + riskHere(W, hs)) + '</span></span></div>');
  { const q = seaHere(b.pos, H), fra = L(' fra ', ' from ');
    h.push('<div class="kv"><span>' + L('Sjøgang her', 'Sea here') + '</span><span>' + SEAN[S.lang][q.code] + (q.krapp ? L(', krapp', ', short and steep') : '') + '</span></div>');
    // (the stream here, and the steep sea where the wind stands against it: Ø9 F8b, seaCur in 03b-sea.js)
    if (q.cur && q.cur.kn >= 0.5) h.push('<div class="kv"><span>' + L('Strøm her', 'Stream here') + '</span><span>' + fmt(q.cur.kn, 1) + ' kn' + L(' mot ', ' setting ') + dirName(q.cur.to) + (q.cur.krapp ? ' <span class="r2">' + L('krapp sjø i strømmen', 'short, steep sea in the stream') + '</span>' : '') + '</span></div>');
    h.push('<div class="kv"><span>' + L('Vindsjø · dønning', 'Wind sea · swell') + '</span><span>' + fmt(q.w, 1) + ' m' + (q.w >= 0.1 ? fra + dirName(q.dir) : '') + ' · ' + fmt(q.sw, 1) + ' m' + (q.sw >= 0.1 ? fra + dirName(q.swDir) + ', ' + fmt(q.swTp, 0) + ' s' : '') + '</span></div>');
    if (b.status !== 'port'){ const Z = motionHere(H, b), dg = r => Math.round(r * 180 / Math.PI), lv = Z.state.lvl;
      h.push('<div class="kv"><span>' + L('Stabilitet', 'Stability') + '</span><span class="r' + lv + '">GM ' + fmt(Z.St.GM, 2) + ' m · ' + L('rulleperiode ', 'roll period ') + fmt(Z.St.Tr, 1) + ' s · ' + L('ruller ±', 'rolls ±') + dg(Z.M.roll) + '°' + (dg(Z.M.heel) >= 1 ? L(', krenger ', ', heels ') + dg(Z.M.heel) + '°' : '') + ' · ' + [L('god', 'good'), L('redusert', 'reduced'), L('kritisk', 'critical')][lv] + '</span></div>'); }
    h.push('<p class="note">' + BFN[S.lang][beaufort(W)].replace(/^./, c => c.toUpperCase()) + L(' på havet: ', ' on the open sea: ') + BFS[S.lang][beaufort(W)].replace(/^./, c => c.toLowerCase()) + '</p>'); }
  h.push('<div class="kv"><span>' + t('waves') + ', ' + t('open').toLowerCase() + '</span><span>' + fmt(hsOpen(H), 1) + ' m <span class="r' + riskHere(W, hsOpen(H)) + '">' + t('risk' + riskHere(W, hsOpen(H))) + '</span></span></div>');
  const pr = precipAt(H), snow = airTemp(H) < 1;
  const prs = pr < 0.08 ? t('p_none') : (pr < 0.4 ? t('p_light') + ' ' : pr > 0.75 ? t('p_heavy') + ' ' : '') + t(snow ? 'p_snow' : 'p_rain');
  h.push('<div class="kv"><span>' + t('temp') + '</span><span>' + fmt(Math.round(airTemp(H)) || 0, 0) + ' °C</span></div>');
  h.push('<div class="kv"><span>' + t('precip') + '</span><span>' + prs + '</span></div>');
  h.push('<div class="kv"><span>' + t('vis') + '</span><span>' + fmt(visibility(H), 0) + ' km</span></div>');
  h.push('<p class="note">' + t('limits') + '</p>');
  h.push('<h3>' + t('fc') + '</h3>' + fcChart());
  h.push('<table class="tbl"><thead><tr><th>' + t('time') + '</th><th>' + t('wind') + '</th><th>' + t('open') + '</th><th>' + t('here') + '</th></tr></thead><tbody>');
  for (let i = 3; i <= 48; i += 3){
    const Hh = Math.floor(H / 3) * 3 + i, w = fcWind(Hh, H), ho = fcHsOpen(Hh, H), hh = hsAtFc(b.pos, Hh, H);
    const lab = (gDate(Hh).getUTCHours() < 3 ? dayStr(Hh) + ' ' : '') + hm(Hh);
    h.push('<tr><td>' + lab + '</td><td class="r' + riskLevel(w, 0) + '">' + dirName(windDir(Hh)) + ' ' + fmt(w, 0) + '</td><td class="r' + riskLevel(0, ho) + '">' + fmt(ho, 1) + ' m</td><td class="r' + riskHere(w, hh) + '">' + fmt(hh, 1) + ' m</td></tr>');
  }
  h.push('</tbody></table><p class="note">' + t('fc_n') + '</p>');
  // (the wind's turn-back setting is gone, 17.11.2026: the boat runs for shelter by herself on the sea, 05-vessels.js seaLim)
  return h.join('');
}
// where a landing has got to, for the action bar and the harbour panel
function landText(short){
  const L0 = S.boat.land; if (!L0) return '';
  const st = landState(L0, S.t), L = (no, en) => S.lang === 'no' ? no : en, u = L0.kind === 'tub' ? L('kar', 'tubs') : L0.kind === 'pall' ? (L0.kar ? L('paller og kar', 'pallets and tubs') : L('paller', 'pallets')) : L('kasser', 'boxes'), at = hm(L0.until / 60);
  // an open boat's own tubs: when the full ones are ashore, they are emptied, washed and set back aboard one by one
  if (L0.own && st.phase === 'lift' && st.up >= L0.n){ const k = st.up - L0.n;
    if (short) return [L('Kar om bord ', 'Tubs aboard ') + k + '/' + L0.n, k + '/' + L0.n + ' ' + u];
    return k ? L(k + ' av ' + L0.n + ' tomme kar er satt om bord igjen.', k + ' of ' + L0.n + ' empty tubs are back aboard.') : L('Karene tømmes og spyles, så kommer de om bord igjen.', 'The tubs are emptied and washed, then they come back aboard.'); }
  // the action bar: a line for wide screens and a short one for narrow
  if (short) return st.phase === 'prep' ? [L('Kranen svinger inn', 'The crane swings in'), L('Kran', 'Crane')] : st.phase === 'note' ? [L('Veier inn · seddel ', 'Weighing · note ') + at, L('Seddel ', 'Note ') + at] : [L('Losser ', 'Landing ') + st.units + '/' + L0.n + ' ' + u, st.units + '/' + L0.n + ' ' + u];
  return st.phase === 'prep' ? L('Mottaket gjør klar kranen og trucken.', 'The plant is getting the crane and the forklift ready.') : st.phase === 'note' ? L('Alt er på kaia. Fangsten veies inn.', 'Everything is ashore. The catch is being weighed in.')
    : L(st.units + ' av ' + L0.n + ' ' + u + ' er på kaia.', st.units + ' of ' + L0.n + ' ' + u + ' are ashore.') + (L0.kind === 'pall' || L0.lv ? L(' Sluttseddelen kommer ' + mottakWhen(L0.until / 60, true) + '.', ' The landing note comes ' + mottakWhen(L0.until / 60, false) + '.') : '');
}
// the bleeding tub: what lies in it and how long the work takes with the hands free for it now
function deckText(short){
  const L = (no, en) => S.lang === 'no' ? no : en, kg = deckPending(), hands = deckHands(), b = S.boat;
  if (kg < 0.5) return short ? '' : L('Karet er tomt. Alt er tatt unna.', 'The tub is empty. Everything is seen to.');
  // in real time (it said game minutes), and what is going on: gutting now and how long, or the tub filling towards the stop to gut
  // (Adrian 05.10.2026: «han begynne bare å sløye plutselig … Burde vært en timing på sløying og fiskinga så æ vet om det skjer nokka»)
  const eta = deckEta(hands), when = hands && eta < Infinity ? realDur(eta) : null;
  // what of it is still round and what is gutted and waits for the ice (Tony 06.11.2026: «hvor mye som må sløyes, hvor mye som er sløyd»)
  const gutting = catchGut(b), raw = gutting ? S.hold.reduce((a, x) => a + (!x.gut && !x.iced && !(SPECIES[x.sp] || {}).live ? x.kg : 0), 0) : 0, whole = S.hold.reduce((a, x) => a + ((SPECIES[x.sp] || {}).whole && !x.iced ? x.kg : 0), 0), done = Math.max(0, kg - raw - whole);   // (whole: the mackerel, not gutted, MK1)
  const split = gutting && kg >= 0.5 ? L(fmt(raw, 0) + ' kg å sløye, ' + fmt(done, 0) + ' kg sløyd' + (done >= 0.5 ? ' og venter på is' : ''), fmt(raw, 0) + ' kg to gut, ' + fmt(done, 0) + ' kg gutted' + (done >= 0.5 ? ' and waiting for ice' : '')) : '';
  if (short){
    // [the card's line, the strip's short word]: the strip has 47 vw on a phone upright, so the short one is a few words
    if (b.deckStop) return [L('Sløyer ', 'Gutting ') + fmt(kg, 0) + ' kg' + (split ? ' (' + split + ')' : '') + (when ? L(', ferdig om ', ', done in ') + when : '') + (b.deckEnd ? '' : L(', så fisker du videre', ', then you fish on')), L('Sløyer ', 'Gutting ') + fmt(raw >= 0.5 ? raw : kg, 0) + ' kg' + (when ? ' · ' + when : '')];
    if (!hands && b.status === 'fishing') return [L('Bløggekar ', 'Bleeding tub ') + fmt(kg, 0) + ' / ' + fmt(tubCap(), 0) + ' kg' + (split ? ' (' + split + ')' : '') + L(', sløyer når det er fullt', ', gutting when full'), L('Kar ', 'Tub ') + fmt(kg, 0) + '/' + fmt(tubCap(), 0) + ' kg'];
    if (hands) return [L('Sløyer og iser ', 'Gutting and icing ') + fmt(kg, 0) + ' kg' + (split ? ' (' + split + ')' : '') + (when ? L(', ferdig om ', ', done in ') + when : ''), L('Sløyer ', 'Gutting ') + fmt(raw >= 0.5 ? raw : kg, 0) + ' kg' + (when ? ' · ' + when : '')];
    return [L('Dekk: ', 'Deck: ') + fmt(kg, 0) + ' kg' + (split ? ' (' + split + ')' : ''), L('Dekk ', 'Deck ') + fmt(kg, 0) + ' kg'];
  }
  return L(fmt(kg, 0) + ' kg i bløggekaret' + (split ? ': ' + split : '') + '. ', fmt(kg, 0) + ' kg in the bleeding tub' + (split ? ': ' + split : '') + '. ') + (hands ? L(hands + (hands > 1 ? ' mann' : ' mann') + ' på dekk, ferdig om ' + when + '.', hands + (hands > 1 ? ' hands' : ' hand') + ' on deck, done in ' + when + '.')
    : b.status === 'fishing' ? L('Alene kan du ikke sløye og fiske samtidig.', 'Alone you cannot gut and fish at once.') : L('Alene kan du ikke sløye mens du kjører.', 'Alone you cannot gut while you steer.'));
}
// what is going on at the quay besides a landing: moving to the other quay, or the pump running
function quayText(short){
  const b = S.boat, L = (no, en) => S.lang === 'no' ? no : en;
  if (b.shift){ const to = b.shift.to === 'bunker'; return short ? [to ? L('Går til bunkerskaia', 'To the bunker quay') : L('Går til mottakskaia', 'To the plant\'s quay'), to ? L('Til bunkers', 'To bunker') : L('Til mottak', 'To plant')] : (to ? L('Båten går bort til bunkerskaia.', 'The boat is moving to the bunker quay.') : L('Båten går tilbake til mottakskaia.', 'The boat is moving back to the plant\'s quay.')); }
  if (b.fueling){ const f = b.fueling, n = fmt(f.done, 0) + ' / ' + fmt(f.liters, 0) + ' L'; return short ? [L('Fyller ', 'Filling ') + n, n] : L('Pumpa går: ' + n + (fuelOnTab() ? ' på kreditt' : '') + ', ferdig ca. kl. ' + whenTxt(f.until) + '.', 'The pump is running: ' + n + (fuelOnTab() ? ' on credit' : '') + ', done at about ' + whenTxt(f.until) + '.'); }
  return '';
}
function panelPort(){
  const b = S.boat, H = S.t / 60, h = [];
  if (b.status === 'port'){
    const p = portById(b.port), svc = [];
    if (p.fuel) svc.push(t('svc_fuel')); if (p.ice) svc.push(t('svc_ice')); if (plantFor(p, b.type)) svc.push(t('svc_mottak'));
    h.push('<h3>' + p.name + '</h3><div class="kv"><span>' + t('services') + '</span><span>' + svc.join(', ') + '</span></div>');
    const btn = [];
    const tot = holdTotal();
    if (b.shift || b.fueling) h.push('<p class="note">' + quayText(false) + '</p>');
    if (b.land) h.push('<p class="note"><b>' + (S.lang === 'no' ? 'Lossing: ' : 'Landing: ') + '</b>' + landText(false) + ' ' + (S.lang === 'no' ? 'Sluttseddelen kommer ca. kl. ' : 'The landing note comes at about ') + whenTxt(b.land.until) + '.</p>');
    else if (plantFor(p, b.type) && tot > 0 && !b.shift && !b.fueling) btn.push(mottakOpen(S.t / 60) ? '<button class="btn primary" data-act="sell">' + t('sell', fmt(tot, 0)) + '</button>' : mottakShut());
    if (p.fuel){ const need = BOAT.fuelCap - b.fuel; btn.push('<button class="btn" data-act="fuel"' + (need < 0.5 || portBusy(b) ? ' disabled' : '') + '>' + t('fill_fuel', fmt(need, 0), kr(need * fuelPrice())) + '</button>'); }
    { const kg = Math.min(50, shopIceRoom()); btn.push('<button class="btn" data-act="ice" data-kg="' + (kg || 50) + '"' + (kg < 1 || b.shift || b.land && berthKind(b) !== 'main' ? ' disabled' : '') + '>' + t('buy_ice', kg || 50, kr(Math.round((kg || 50) * shopIceKr()))) + '</button>'); }
    btn.push('<button class="btn' + (b.gear ? '' : ' primary') + '" data-act="gear">' + t('shop_open') + '</button>');
    h.push('<div class="btns">' + btn.join('') + '</div>');
    if (!plantFor(p, b.type)) h.push('<p class="note">' + t('no_mottak') + '</p>');
    if (p.mottak && !p.ice) h.push('<p class="note">' + (S.lang === 'no' ? 'Mottaket her har ingen isrenne, så det selger is i sekker og bærer den om bord.' : 'The plant here has no ice chute, so it sells bagged ice and carries it aboard.') + '</p>');
    h.push(portSlip());
  } else h.push('<p class="note">' + t('not_port') + '</p>');
  h.push('<h3>' + t('prices') + '</h3><div style="overflow-x:auto"><table class="tbl"><thead><tr><th>' + t('port_col') + '</th>' + SP.map(sp => '<th>' + spName(sp) + '</th>').join('') + '</tr></thead><tbody>');
  (b.status === 'port' && plantFor(portById(b.port), b.type) ? [portById(b.port)] : plantsNear(S.boat.pos, 3).map(x => x.pt)).forEach(p => h.push('<tr' + (b.port === p.id && b.status === 'port' ? ' class="here"' : '') + '><td>' + p.name + '</td>' + SP.map(sp => '<td>' + fmt(price(p, sp, H), 0) + '</td>').join('') + '</tr>'));
  h.push('</tbody></table></div><p class="note">' + t('prices_n') + '</p>');
  // (D4, Jonas 13.11.2026 «Enig»: the accounts stand in Kystbanken and Rederi only; the harbour has the prices where you are, and
  // Kvote › Priser the whole coast)
  // («Start på nytt» stood here under the accounts; it is in Innstillinger, in red, UI review 04.11.2026)
  return h.join('');
}
// the landing note of the last landing here, for a few hours after it. The first time it is shown it comes out of the printer row by
// row (UI-redesign U9, grep 8); a redraw in the meantime carries on where it was (--el is the time it has been out), so it never restarts
const SLIP_OUT = {};
function portSlip(){
  const b = S.boat, h = [];
  const ls = S.lastSale;
  // in the first trip it stays until the guide has shown it: a player who slept after landing was stuck on «Vis sluttseddelen»
  if (ls && ls.port === b.port && (S.t - ls.t < 240 || (tutOn() && !S.tut.m.slip))){
    const LN = (no, en) => S.lang === 'no' ? no : en;
    // the first landing is a moment, not a form (UI-redesign U9, grep 8): a stamp over the note with what came in and what it gave
    if (tutOn()){ const kg = ls.lines.reduce((a, r) => a + r.kg, 0), net = ls.total - ((ls.tk || {}).sum || 0) - (ls.lott || 0) - (ls.coopKr || 0);
      const k0 = SLIP_OUT[ls.port + ':' + ls.t], e0 = k0 ? Date.now() - k0 : 0;
      h.push('<div class="slip-first"' + (e0 ? ' style="animation-delay:-' + Math.min(e0, 5000) + 'ms"' : '') + '><span class="sf-st">' + LN('Første levering', 'First landing') + '</span><b>' + kr(Math.round(net)) + '</b><small>' + fmt(kg, 0) + ' kg ' + LN('levert i ', 'landed at ') + portById(ls.port).name + LN('. Pengene står på kontoen.', '. The money is in the account.') + '</small></div>'); }
    h.push('<h3>' + t('slip', portById(ls.port).name) + (ls.field ? ' · ' + LN('fangstfelt', 'field') + ' ' + ls.field : '') + (ls.gear && ls.gear.length ? ' · ' + ls.gear.map(k => k === 'juksa' ? LN('juksa', 'jig') : GEAR[k][S.lang].toLowerCase()).join(', ') : '') + '</h3><div style="overflow-x:auto"><table class="tbl slipt"><thead><tr><th>' + t('species') + '</th><th>' + LN('Størrelse', 'Size') + '</th><th>' + t('quality') + '</th><th>' + t('kg') + '</th><th>kr/kg</th><th>kr</th></tr></thead><tbody>');
    // every row is whole kilos and kroner, and the sums are the sums of the rows as shown
    const pkOf = r => Math.round(r.gut ? r.kg / SPECIES[r.sp].uh : r.kg), row = (a, kgc, sum, cls) => '<tr' + (cls ? ' class="' + cls + '"' : '') + '><td colspan="3">' + a + '</td><td>' + kgc + '</td><td></td><td>' + sum + '</td></tr>';
    ls.lines.forEach(r => { const sd = SPECIES[r.sp], cl = sd && sd.cls[r.c], pk = pkOf(r);
      // each line round or gutted (R2): the fish that can be gutted, not the crab
      h.push('<tr><td>' + spName(r.sp) + (r.gut && !(sd && sd.whole) ? ' <small>' + LN('sløyd u/h', 'gutted') + '</small>' : sd && (sd.uh > 1 || sd.whole) ? ' <small>' + LN('rund', 'round') + '</small>' : '') + '</td><td>' + (cl ? cl[2] : '') + '</td><td>' + t('grade_' + r.g) + '</td><td>' + fmt(pk, 0) + '</td><td>' + fmt(r.sum / Math.max(r.gut ? r.kg / sd.uh : r.kg, 0.01), 2) + '</td><td>' + fmt(r.sum, 0) + '</td></tr>'); });
    for (const n in (ls.ex || {})) if (ls.ex[n].kg > 0.05) h.push('<tr><td>' + (n === 'lever' ? LN('Lever', 'Liver') : LN('Rogn', 'Roe')) + '</td><td></td><td></td><td>' + fmt(ls.ex[n].kg, 1) + '</td><td></td><td>' + fmt(ls.ex[n].sum, 0) + '</td></tr>');
    const codKg = ls.codKg != null ? ls.codKg : ls.confKg, codKr = ls.codKr != null ? ls.codKr : ls.confKr;
    // one row per species with the reason (spilltest 3, F1); notes from before have only the sum
    const WHY = {kvote:['over kvoten', 'over the quota'], nsjo3:['over 3 tonn i Nordsjøen (15 % bifangst)', 'over 3 tonnes in the North Sea (15 % bycatch)'], skag3:['over 3 tonn med juksa i Skagerrak (5 % bifangst)', 'over 3 tonnes with jig in the Skagerrak (5 % bycatch)'], byc5:['over 5 % bifangst i Skagerrak', 'over 5 % bycatch in the Skagerrak'], byc10:['over bifangstgrensen på 10 %', 'over the 10 % bycatch limit'], byclukket:['over bifangstgrensen etter maksimalkvoten', 'over the bycatch limit after the maximum quota'],
      bk7:['over 7 % bifangst (direktefisket er stengt)', 'over 7 % bycatch (the direct fishery is closed)'], bkmax:['over maksimalkvoten', 'over the maximum quota'], fartkv:['over fartøykvoten', 'over the vessel quota'], utenkv:['båten har ingen kvote', 'the boat has no quota']};
    if (ls.confRows) for (const [sp, k, v, w] of ls.confRows) h.push(row(LN('Inndratt: ', 'Confiscated: ') + spName(sp).toLowerCase() + ' ' + LN(WHY[w][0], WHY[w][1]), fmt(k, 0), '−' + fmt(v, 0)));
    else if (codKg > 0.5) h.push(row(ls.acc === 'none' ? LN('Inndratt over bifangstgrensen', 'Over the bycatch limit, confiscated') : LN('Inndratt over kvote eller bifangstgrense', 'Over quota or bycatch limit, confiscated'), fmt(codKg, 0), '−' + fmt(codKr, 0)));
    // (steg 161) the catch taken on purpose over the quota is confiscated without compensation: a row with its kilos, and the compensation
    // says it is of the rest
    if (ls.vedKr > 0.5) h.push(row(ls.vtKg > 0.5 ? LN('Vederlag for ilandføring, 20 % av det inndratte som ikke var tilsiktet', 'Compensation for landing, 20 % of what was confiscated and not intended') : LN('Vederlag for ilandføring, 20 % av det inndratte', 'Compensation for landing, 20 % of what was confiscated'), '', fmt(ls.vedKr, 0)));
    if (ls.vtKg > 0.5) h.push(row(LN('Tilsiktet over kvoten (kvoten full, arten minst halvparten av fisken der): uten vederlag', 'Intended over the quota (quota full, the species at least half of the fish there): no compensation'), fmt(ls.vtKg, 0), '0'));
    if (ls.gutKr > 0.5) h.push(row(LN('Sløyd på mottaket: rund hyse og sei, 0,30 kr/kg', 'Gutted by the buyer: round haddock and saithe, 0.30 kr/kg'), fmt(ls.gutKg || 0, 0), '−' + fmt(ls.gutKr, 0)));   // (R2)
    if (ls.crabKg > 0.05) h.push(row(LN('Krabbe under minstemål, inndratt', 'Undersized crab, confiscated'), fmt(ls.crabKg, 1), '−' + fmt(ls.crabKr, 0)));
    if (ls.crabDead > 0.05) h.push(row(LN('Død kongekrabbe, vraket', 'Dead king crab, discarded'), fmt(ls.crabDead, 1), '0'));
    if (ls.roeCut > 0.5) h.push(row(LN('Trekk for rognkrabbe (dårlig sortering)', 'Deduction for berried crab (poor sorting)'), '', '−' + fmt(ls.roeCut, 0)));
    if (ls.ordKr > 0.5) h.push(row(LN('Tillegg for bestillinger', 'Order premiums'), '', fmt(ls.ordKr, 0)));
    if (ls.streak && ls.streak.kr > 0) h.push(row(LN('Innloggingsbonus +', 'Login bonus +') + fmt(ls.streak.pct, 0) + ' %', '', fmt(ls.streak.kr, 0)));
    h.push('<tr class="sum"><td>' + t('total') + '</td><td></td><td></td><td>' + fmt(ls.lines.reduce((a, r) => a + pkOf(r), 0), 0) + '</td><td></td><td>' + fmt(ls.total, 0) + '</td></tr>');
    // gutted lines weigh without head and guts (round / uh), the hold in round weight: the note says the round weight too, so a sjark with
    // 6.5 t in the hold does not seem to land 4.7 t (tilbakemelding #1215)
    if (ls.lines.some(r => pkOf(r) !== Math.round(r.kg))) h.push(row(LN('Rund vekt, som i lasterommet (sløyd u/h veies uten hode og innvoller)', 'Round weight, as in the hold (gutted fish is weighed without head and guts)'), fmt(ls.lines.reduce((a, r) => a + r.kg, 0), 0), ''));
    // the sales organisation's deductions (TREKK, 03-simulation.js), the crew's share of what is left, and what comes to the cash box
    const tk = ls.tk || {sum:0}, pc = v => fmt(v * 100, 2).replace(/0$/, '').replace(/[,.]0$/, '') + ' %';
    for (const [k, no, en] of [['lag', 'Lagsavgift til Fiskesalgslaget', 'Sales organisation levy'], ['pens', 'Pensjonstrekk, Fiskerkassa', 'Pension levy'], ['prod', 'Produktavgift til folketrygden', 'Product levy (social security)'],
      ['forsk', 'Fiskeriforskningsavgift', 'Fisheries research levy'], ['ress', 'Ressursavgift', 'Resource levy'], ['ktrl', 'Kontrollavgift', 'Control levy']])
      if (tk[k] > 0) h.push(row(LN(no, en) + ' ' + pc(TREKK[k]), '', '−' + fmt(tk[k], 0)));
    if (ls.mva > 0) h.push(row(LN('MVA 11,11 % på salget', 'VAT 11.11 % on the sale'), '', fmt(ls.mva, 0)) + row(LN('MVA videre til staten', 'VAT on to the state'), '', '−' + fmt(ls.mva, 0)));
    // the share settlement (Økonomi 2, Ø2): the trip's common costs come off before the sharing, the crew's part is split in shares
    const S2 = ls.ls, F = ls.fk;
    if (S2 && (S2.per.length || (F && F.sum > 0))){
      h.push(row('<b>' + LN('Netto etter trekk', 'Net after levies') + '</b>', '', '<b>' + fmt(ls.total - tk.sum, 0) + '</b>', 'sum'));
      if (F && F.fuelKr > 0) h.push(row(LN('Felleskostnad: drivstoff ', 'Common cost: fuel ') + fmt(F.fuelL, 0) + ' L', '', '−' + fmt(F.fuelKr, 0)));
      if (F && F.iceKr > 0) h.push(row(LN('Felleskostnad: is ', 'Common cost: ice ') + fmt(F.iceKg, 0) + ' kg', '', '−' + fmt(F.iceKr, 0)));
      if (F && F.baitKr > 0) h.push(row(LN('Felleskostnad: agn og egning', 'Common cost: bait and baiting'), '', '−' + fmt(F.baitKr, 0)));
      if (F && F.havnKr > 0) h.push(row(LN('Felleskostnad: havneavgift', 'Common cost: harbour dues'), '', '−' + fmt(F.havnKr, 0)));
      if (F && F.gearKr > 0) h.push(row(LN('Felleskostnad: juksautstyr og tapt redskap', 'Common cost: jig tackle and gear lost'), '', '−' + fmt(F.gearKr, 0)));
      h.push(row('<b>' + LN('Delingsfangst', 'Shared catch') + '</b>', '', '<b>' + fmt(S2.D, 0) + '</b>', 'sum'));
      if (S2.per.length){
        const FN = {juksa:['juksa', 'jig'], garn:['garn', 'nets'], line:['line', 'line'], teine:['krabbeteiner', 'crab pots'], hav:['havfiske', 'ocean fishing'], snokrabbe:['snøkrabbe', 'snow crab']}[S2.f || 'juksa'] || ['', ''];
        const NB = S2.f === 'juksa' ? [(S2.mask || 0) + ' juksamaskiner', (S2.mask || 0) + ' jigging machines'] : [fmt(S2.n, S2.n % 1 ? 1 : 0) + ' om bord', fmt(S2.n, S2.n % 1 ? 1 : 0) + ' aboard'];
        h.push(row(LN('Mannskapets del, ' + FN[0] + ' med ' + NB[0] + ': ' + fmt(S2.M * 100, 1) + ' % (oppgjørsavtalene ' + (S2.ref || '') + '), delt på ' + lotS(S2.tot), 'The crew\'s part, ' + FN[1] + ' with ' + NB[1] + ': ' + fmt(S2.M * 100, 1) + ' %, split in ' + lotS(S2.tot)), '', fmt(S2.pot != null ? S2.pot : Math.round(S2.D * S2.M), 0)));
        for (const p of S2.per) h.push(row(p.name + ' · ' + lotS(p.lots) + (p.appr ? LN(' (lærling)', ' (apprentice)') : '') + (p.sk ? LN(' + skippertillegg ', ' + skipper\'s extra ') + fmt(p.x, 2) + LN(' lott, betalt av rederiet', ' share, paid by the company') : ''), '', '−' + fmt(p.kr, 0)));
        if (S2.own) h.push(row(LN('Din lott og båtens del blir i kassa', 'Your share and the boat\'s part stay in the cash box'), '', ''));
      }
    } else if (ls.lott > 0) h.push(row(LN('Lott til mannskapet', 'The crew\'s share'), '', '−' + fmt(ls.lott, 0)));
    if (ls.coopKr > 0) h.push(row(LN('Kvotesamarbeid', 'Quota cooperation'), '', '−' + fmt(ls.coopKr, 0)));
    if (tk.sum > 0 || ls.lott > 0) h.push(row('<b>' + LN('Til kassa', 'To the cash box') + '</b>', '', '<b>' + fmt(ls.total - tk.sum - ls.lott - (ls.coopKr || 0), 0) + '</b>', 'sum'));
    // what the bank took of it: the set-aside for the tax and the regular savings, and what is left on the current account (Discord 11.12.2026)
    { const sk = ls.skatt || [0, 0], kassa = ls.total - tk.sum - ls.lott - (ls.coopKr || 0);
      if (sk[0] > 0) h.push(row(LN('Satt av til skattekontoen (Bygd › Bank)', 'Set aside on the tax account (Village › Bank)'), '', '−' + fmt(sk[0], 0)));
      else if (sk[0] < 0) h.push(row(LN('Tilbake fra skattekontoen, mer var satt av enn skatten', 'Back from the tax account, more was set aside than the tax'), '', '+' + fmt(-sk[0], 0)));
      if (sk[1] > 0) h.push(row(LN('Fast sparing', 'Regular savings'), '', '−' + fmt(sk[1], 0)));
      if (sk[0] || sk[1] > 0) h.push(row('<b>' + LN('På brukskontoen', 'On the current account') + '</b>', '', '<b>' + fmt(kassa - sk[0] - sk[1], 0) + '</b>', 'sum')); }
    h.push('</tbody></table></div>');
    if (codKg > 0.5 || ls.vtKg > 0.5) h.push(HJQ.hvorfor('inndratt'));   // (fish confiscated on the note: the page that says why, OV5)
    { const key = ls.port + ':' + ls.t, now = Date.now(), t0 = SLIP_OUT[key] || (SLIP_OUT[key] = now), el = now - t0;
      if (el < 4000){ const i0 = h.findIndex(x => x.indexOf('class="tbl slipt"') >= 0); let n = 0;
        for (let k = i0; k < h.length; k++) h[k] = h[k].replace(/<tr(?=[ >])/g, () => '<tr style="--i:' + Math.min(n++, 24) + '"');
        h[i0] = h[i0].replace('class="tbl slipt"', 'class="tbl slipt print" style="--el:' + el + 'ms"'); } }
    // the first landing: that others land here too (the shared world's last day at this plant, WSH.mkt, 10h-world.js), only when there are
    // any. (The line «what the jig gives here now», O4 and Ø8b S1, is gone: Jonas 09.11.2026, «En fisker skal på bakgrunn av erfaring og
    // tid finne ut hva som er gode fiskeplasser, ikke få servert data-potensiale rett i fanget»)
    // an ordinary trip: how it went and why (Ø8b S2, V2 A: core/04-crew.js tripWhy, made at the landing; the same line is in the deck log)
    if (!tutOn() && ls.why) h.push('<p class="note tripwhy">' + LN(ls.why[0], ls.why[1]) + '</p>');
    if (tutOn() && typeof WSH !== 'undefined' && WSH.mkt && WSH.mkt[ls.port]){ const m = Object.entries(WSH.mkt[ls.port]).sort((a, b) => b[1] - a[1]);
      if (m.length && SPECIES[m[0][0]]) h.push('<p class="note tutpeers">' + LN('Andre fiskere har også levert her det siste døgnet, mest ' + SPECIES[m[0][0]].no.toLowerCase() + '. Topplista står i Toppliste-appen.', 'Other fishermen have landed here in the last day too, mostly ' + SPECIES[m[0][0]].en.toLowerCase() + '. The leaderboard is in the Leaderboard app.') + '</p>'); }
    if (S2 && F && F.sum > 0) h.push('<p class="note">' + LN('Felleskostnadene ble betalt fra kontoen da de oppsto. Her trekkes de bare fra før fangsten deles, slik oppgjørsavtalene sier, og ikke fra kassa en gang til.', 'The common costs were paid from the account when they came. Here they only come off before the catch is shared, as the settlement agreements say, not from the cash box again.') + '</p>');
    if (ls.crabFine) h.push('<p class="note">' + LN('Overtredelsesgebyr fra Fiskeridirektoratet for krabbe under minstemålet: ', 'Fine from the Directorate of Fisheries for undersized crab: ') + kr(ls.crabFine) + LN('. Det står ikke på sluttseddelen, men er trukket fra kassa.', '. It is not on the landing note, but has been taken from the cash box.') + '</p>');
    for (const o of (ls.ord || [])) h.push('<p class="note">' + LN('Bestilling fra ' + o.cust + ': ' + fmt(o.kg, 0) + ' kg ' + SPECIES[o.sp].no.toLowerCase() + ', tillegg ' + kr(Math.round(o.kr)) + (o.done ? ', ferdig levert, bonus ' + kr(o.bonus) : ', ' + fmt(o.left, 0) + ' kg igjen') + '.', 'Order from ' + o.cust + ': ' + fmt(o.kg, 0) + ' kg ' + SPECIES[o.sp].en.toLowerCase() + ', premium ' + kr(Math.round(o.kr)) + (o.done ? ', fully delivered, bonus ' + kr(o.bonus) : ', ' + fmt(o.left, 0) + ' kg left') + '.') + '</p>');
    // (steg 150) what is left of the cod quota after this landing, from the first note: the quota is met here before it is ever full
    if (ls.qcod && ls.qcod[1] > 0) h.push('<p class="note slipq">' + LN('Igjen av torskekvoten: ', 'Left of the cod quota: ') + '<b>' + fmt(Math.max(0, ls.qcod[1] - ls.qcod[0]) / 1000, 1) + LN(' av ', ' of ') + fmt(ls.qcod[1] / 1000, 1) + ' t</b><span class="qm ' + (ls.qcod[0] >= ls.qcod[1] - 0.5 ? (ls.qcod[2] ? 'r1' : 'r2') : ls.qcod[0] >= RM.near * ls.qcod[1] ? 'r1' : '') + '"><i style="width:' + (clamp(ls.qcod[0] / ls.qcod[1], 0, 1) * 100).toFixed(1) + '%"></i></span>' + (ls.qcod[2] && ls.qcod[0] >= ls.qcod[1] - 0.5 ? LN(' Med ' + rmTerm('fresh', true) + ' kan en del av hver ferske levering fortsatt være torsk.', ' With ' + rmTerm('fresh', true) + ' a part of each fresh landing may still be cod.') : '') + '</p>');
    if (ls.ffKg > 0.5) h.push('<p class="note">' + LN(fmt(ls.ffKg, 0) + ' kg torsk gikk på ferskfiskordningen og belastes ikke kvoten.', fmt(ls.ffKg, 0) + ' kg of cod went on the fresh-fish scheme and does not count against the quota.') + '</p>');
  }
  return h.join('');
}
// the market's landing page: land the catch, what is in the hold, and the landing note afterwards
// R4: what the sales organisation will confiscate if the hold is landed here now (08-actions.js landConf), said before «Lever»
function landWarn(p){
  if (!S.hold.length) return '';
  const H = S.t / 60, acc = access(), C = landConf(H, quotaState(), acc), LN = (no, en) => S.lang === 'no' ? no : en;
  let kg = 0, sum = 0; const cm = {}, tm = {};
  for (const x of S.hold){ const cs = C.confBy[x.sp] || 0; if (!cs) continue; const c = x.cls != null ? x.cls : SPECIES[x.sp].ref, g = grade(x.fresh), v = x.kg * cs * (g === 'V' ? 1 : clsPrice(p, x.sp, c, H, x.hook) * GM[g]);
    kg += x.kg * cs; sum += v; const m = cm[x.sp] = cm[x.sp] || {kg:0, kr:0}; m.kg += x.kg * cs; m.kr += v; }
  // (steg 161: the compensation as sell pays it, only for what was not taken on purpose, and none for the species § 3 leaves out)
  for (const sp in C.tiKg) tm[sp] = {kg:C.tiKg[sp]};
  const VP = confPay(cm, tm);
  if (kg < 0.5) return '';
  const why = C.zConf > 0.5 && C.zConf >= kg / 2 ? LN('I Skagerrak utenfor grunnlinjen kan torsk bare være bifangst, høyst 5 % av fangsten der; ' + fmt(C.zConf, 0) + ' kg torsk er over.', 'In the Skagerrak outside the baseline cod may only be a bycatch, at most 5% of the catch there; ' + fmt(C.zConf, 0) + ' kg of cod is over.')
    : C.sConf > 0.5 && C.sConf >= kg / 2 ? ((C.sBy.nsjo || 0) >= (C.sBy.skag4 || 0)
      ? LN(sorWhy(sorAcc())[0] + ', så torsk kan bare være bifangst, høyst 15 % av fangsten derfra; ' + fmt(C.sConf, 0) + ' kg torsk er over.', sorWhy(sorAcc())[1] + ', so cod may only be a bycatch, at most 15% of the catch from there; ' + fmt(C.sConf, 0) + ' kg of cod is over.')
      : LN('Taket på 3 tonn torsk med juksa i Skagerrak er nådd, så torsk kan bare være bifangst, høyst 5 % av fangsten derfra; ' + fmt(C.sConf, 0) + ' kg torsk er over.', 'The cap of 3 tonnes of cod with jig in the Skagerrak is reached, so cod may only be a bycatch, at most 5% of the catch from there; ' + fmt(C.sConf, 0) + ' kg of cod is over.'))
    : acc === 'none' ? LN('Båten har ikke adgang til å fiske torsk, hyse og sei, så bare 10 % av landingen kan være bifangst.', 'The vessel has no access to fish cod, haddock and saithe, so only 10% of the landing may be bycatch.')
    : C.codConf > 0.5 ? LN('Du har ikke torskekvote igjen for ' + fmt(C.codConf, 0) + ' kg av torsken.', 'You have no cod quota left for ' + fmt(C.codConf, 0) + ' kg of the cod.')
    : LN('Maksimalkvoten for hyse eller sei er fisket, så bare 30 % hyse og 20 % sei kan være bifangst.', 'The maximum quota for haddock or saithe is fished, so only 30% haddock and 20% saithe may be bycatch.');
  // (steg 150: the cod meter beside it, so the player sees where on the quota the hold lands)
  const qr = hudQuota(), qm = qr && qr.kind !== 'by' && isFinite(qr.limit) ? '<p class="landq"><span>' + LN('Torsk, ', 'Cod, ') + rmTerm(qr.kind === 'vessel' ? 'vessel' : qr.stopped ? 'guar' : 'max', true) + '</span>' + quotaBar(qr) + '<b>' + LN('levert ' + fmt(qr.used / 1000, 1) + ' t, om bord ' + fmt(qr.aboard / 1000, 1) + ' t. Taket er ' + fmt(qr.limit / 1000, 1) + ' t' + (qr.used + qr.aboard > qr.limit + 0.5 ? ': ' + fmt((qr.used + qr.aboard - qr.limit) / 1000, 1) + ' t over.' : '.'), 'landed ' + fmt(qr.used / 1000, 1) + ' t, aboard ' + fmt(qr.aboard / 1000, 1) + ' t. The limit is ' + fmt(qr.limit / 1000, 1) + ' t' + (qr.used + qr.aboard > qr.limit + 0.5 ? ': ' + fmt((qr.used + qr.aboard - qr.limit) / 1000, 1) + ' t over.' : '.')) + '</b></p>' : '';
  return qm + '<p class="bad landwarn">' + LN('Leverer du nå, blir ca. ' + fmt(kg, 0) + ' kg inndratt, verdi ca. ' + kr(Math.round(sum)) + '. ', 'If you land now, about ' + fmt(kg, 0) + ' kg is confiscated, worth about ' + kr(Math.round(sum)) + '. ') + why +
    (VP.tiKg > 0.5 ? LN(' Ca. ' + fmt(VP.tiKg, 0) + ' kg av det er ' + TI_WHY[0] + '. Det inndras uten vederlag.', ' About ' + fmt(VP.tiKg, 0) + ' kg of it is ' + TI_WHY[1] + '. It is confiscated without compensation.') : '') +
    (VP.ved > 0.5 ? LN(' Du får ca. ' + kr(Math.round(VP.ved)) + ' i vederlag for å føre ' + (VP.tiKg > 0.5 ? 'resten' : 'den') + ' i land (20 % av verdien).', ' You get about ' + kr(Math.round(VP.ved)) + ' as compensation for landing ' + (VP.tiKg > 0.5 ? 'the rest' : 'it') + ' (20% of the value).') : '') + (C.sConf > 0.5 && C.sConf >= kg / 2 ? LN(' Se Kvote-appen.', ' See the Quota app.') : LN(' Se Kvote-appen.', ' See the Quota app.')) + '</p>' +
    // («Hvorfor?», OV5: the full quota's page when the cod over the quota is the reason, else the page about what is confiscated and why)
    HJQ.hvorfor(acc !== 'none' && C.codConf > 0.5 && !(C.zConf > 0.5 && C.zConf >= kg / 2) && !(C.sConf > 0.5 && C.sConf >= kg / 2) ? 'kvotefull' : 'inndratt');
}
// the queue at the plant (core/07-harbours.js LANDQ, K3): [the line, the short word]
function landQText(short){
  const Q = S.boat.landQ, L = (no, en) => S.lang === 'no' ? no : en; if (!Q) return ['', ''];
  const pt = portById(Q.pid), nm = pt ? pt.name : '', m = Q.wait != null ? Math.max(1, Math.round(Q.wait / 60)) : null;
  if (Q.ahead == null) return [L('Ber om plass ved kaia i ' + nm + ' …', 'Asking for a place at the quay in ' + nm + ' …'), L('Ber om plass …', 'Asking for a place …')];
  const ahead = Q.ahead === 0 ? L('kaia er opptatt', 'the quay is busy') : Q.ahead + L(Q.ahead === 1 ? ' båt foran' : ' båter foran', Q.ahead === 1 ? ' boat ahead' : ' boats ahead');
  return [L('Kø ved mottaket i ' + nm + ': ' + ahead + (m ? ', plass om ca. ' + m + ' min' : ''), 'Queue at the plant in ' + nm + ': ' + ahead + (m ? ', a place in about ' + m + ' min' : '')), L('Kø · ' + (Q.ahead === 0 ? 'opptatt' : Q.ahead + ' foran') + (m ? ' · ca. ' + m + ' min' : ''), 'Queue · ' + (Q.ahead === 0 ? 'busy' : Q.ahead + ' ahead') + (m ? ' · c. ' + m + ' min' : ''))];
}
// the plants near by with their queues now (land_look), for «Lever et annet sted»
function landQOthers(){
  const b = S.boat, L = (no, en) => S.lang === 'no' ? no : en, near = plantsNear(b.pos, 4).filter(x => x.pt.id !== b.port && plantFor(x.pt, b.type) && !(SJO.on && innWhy(x.pt, b.type))).slice(0, 3);
  if (!near.length) return '';
  landLook(near.map(x => x.pt));
  const by = LANDQ.look ? LANDQ.look.by : null;
  return '<h3>' + L('Lever et annet sted', 'Land elsewhere') + '</h3>' + near.map(x => { const q = by ? by[x.pt.id] : null, sl = landSlots(x.pt), busy = q ? q.active >= sl : false, w = q ? q.waiting : 0;
    const st = !by ? L('…', '…') : !q || (!busy && !w) ? L('ledig', 'free') : (w ? w + L(w === 1 ? ' i kø' : ' i kø', ' waiting') : L('opptatt', 'busy'));
    return '<div class="lq-row"><span>' + x.pt.name + ' · ' + fmt(x.d / NM, 1) + ' nm</span><b class="' + (st === L('ledig', 'free') ? 'ok' : 'busy') + '">' + st + '</b><button class="btn" data-act="landgo" data-pid="' + x.pt.id + '">' + L('Kjør dit', 'Go there') + '</button></div>'; }).join('');
}
function landPage(){
  const b = S.boat, h = [], LN = (no, en) => S.lang === 'no' ? no : en;
  // (at sea the page said «the price list below» with no list under it, UI review 04.11.2026: it says where the catch goes instead, and
  // the phone's page puts the nearest plant with Autonav under it, ui/phone/02-havn-last-agn-ordre.js lever)
  if (b.status !== 'port') return '<p class="note">' + LN('Du er ikke i havn. Fisken leveres på et fiskemottak.', 'You are not in harbour. The catch is landed at a fish plant.') + '</p>';
  const p = portById(b.port), tot = holdTotal();
  if (b.land) h.push('<p class="note"><b>' + LN('Lossing: ', 'Landing: ') + '</b>' + landText(false) + ' ' + LN('Sluttseddelen kommer ca. kl. ', 'The landing note comes at about ') + whenTxt(b.land.until) + '.</p>');
  else if (b.landQ) h.push('<p class="note"><b>' + LN('Kø: ', 'Queue: ') + '</b>' + landQText(false)[0] + '. ' + LN('Lossingen starter av seg selv når det blir din tur. Fisken ligger som i lasten imens.', 'The landing starts by itself when your turn comes. The fish keeps as in the hold meanwhile.') + '</p><div class="btns"><button class="btn" data-act="landq0">' + LN('Gå ut av køen', 'Leave the queue') + '</button></div>' + landQOthers());
  else if (b.shift || b.fueling) h.push('<p class="note">' + quayText(false) + '</p>');
  else if (!plantFor(p, b.type)) h.push('<p class="note">' + t('no_mottak') + '</p>');
  else if (tutOn() && p.id !== tutLand()) h.push('<p class="note">' + LN('På første tur leverer du i ' + tutLandN() + '.', 'On the first trip you land in ' + tutLandN() + '.') + '</p>');
  else if (tot > 0.5) h.push((typeof LAG2 !== 'undefined' ? LAG2.dockLine(p) : '') + landWarn(p) + '<div class="btns">' + (mottakOpen(S.t / 60) ? '<button class="btn primary" data-act="sell">' + t('sell', fmt(tot, 0)) + '</button>' : mottakShut()) + '</div>');
  h.push('<h3>' + LN('Last', 'Catch aboard') + '</h3>' + panelHold());
  h.push(portSlip());
  if (typeof LAG2 !== 'undefined') h.push(LAG2.slipLine());   // (what of the landing went on the lag's agreement here: ui/10x-lag.js)
  return h.join('');
}
function panelLog(){
  if (!S.log.length) return '<p class="note">' + t('empty_log') + '</p>';
  return '<ul class="log">' + S.log.slice().reverse().map(e => '<li><time>' + dayStr(e.t / 60) + ' ' + hm(e.t / 60) + '</time><span>' + (S.lang === 'no' ? e.no : e.en) + '</span></li>').join('') + '</ul>';
}
let panelHtml = '';
function renderPanel(){
  const f = {route:panelRoute, fish:panelFish, hold:panelHold, wx:panelWx, port:panelPort, log:panelLog}[tab], html = f();
  if (html === panelHtml) return; panelHtml = html; panel.innerHTML = html;
}
function panelBusy(){ const a = document.activeElement; return pressHold || (a && panel.contains(a) && (a.type === 'range' || a.tagName === 'SELECT')); }

