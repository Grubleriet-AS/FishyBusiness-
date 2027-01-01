// ---------- estimates ----------
function estimate(){
  const b = S.boat, H = S.t / 60, W = windAt(H);
  let km = 0, fishH = 0, bad = -1, a = quayPos(b);   // from where she lies (at Father's naust its berth, not the plant's harbour point)
  const own = planOn() && draftPlotCurrent();   // (checked with all of her hull by Autonav 2.0: the straight lines between its points are not asked about land again, 03b-route.js)
  S.draft.forEach((w, i) => { km += kmTrue(a, w); if (!own && bad < 0 && !legClearMemo(a, w)) bad = i; fishH += w.fish || 0; a = w; });
  const v = Math.min(S.draftSpeed, speedCap(hsAt(b.pos, H)));
  // (the hours with the stream along the way at the time she is there, Ø9 F8b: curLegH, 16b-dyn.js; nm / v where none runs)
  let hours = 0; { let q = quayPos(b); const H0 = (S.draftDep && S.draftDep > S.t ? S.draftDep : S.t) / 60; for (const w of S.draft){ hours += curLegH(q, w, Math.max(1, v), H0 + hours) + (w.fish || 0); q = w; } hours -= fishH; }
  const nm = km / NM, fuel = fuelLph(v, W) * hours;
  return {nm, hours, fishH, fuel, bad, v};
}

// ---------- panels ----------
const TABS = ['route', 'fish', 'hold', 'wx', 'port', 'log'];
function renderTabs(){
  $('tabs').innerHTML = TABS.map(k => '<button type="button" role="tab" data-tab="' + k + '" aria-selected="' + (k === tab) + '">' + t('tab_' + k) + '</button>').join('');
}
function setTab(k){ tab = k; renderTabs(); panelDirty = true; renderPanel(); panel.scrollTop = 0; }
$('tabs').addEventListener('click', e => { const bt = e.target.closest('[data-tab]'); if (bt) setTab(bt.dataset.tab); });

function statusText(){
  const b = S.boat;
  if (b.halt) return GL('Ligger i ro etter en feil', 'At rest after a fault');   // (core/03-simulation.js vesselHalt: «Start igjen» under Company)
  if (S.plan && planOn() && (S.plan.b2w || styrHeld(S.plan))) return GL('Autonav finner veien', 'Autonav is finding the way');   // (she lies still till it is found, 17d-styr.js)
  if (S.plan && S.plan.depAt) return t('st_waiting', hm(S.plan.depAt / 60));
  if (b.status === 'aground') return t('st_aground');
  if (b.status === 'port') return t(b.land ? 'st_landing' : b.shift ? 'st_shift' : b.fueling ? 'st_fueling' : 'st_port', portById(b.port).name);
  if (b.anch && b.anch.up != null) return GL('Hiver anker', 'Weighing anchor');   // (a route waits for it: 06e-anchor.js)
  if (b.status === 'sailing') return t(S.plan && S.plan.returning ? 'st_returning' : 'st_sailing', fmt(b.v, 0));
  if (b.gop){ const g = gopText(); return GL(g[2], g[3]); }
  if (b.slep && b.status === 'fishing'){ const x = trwText(); return GL(x[2], x[3]); }
  if (b.status === 'fishing' && b.deckEnd) return GL('Tar unna fangsten', 'Seeing to the catch');   // after the gear work, not «Fisker» (F4)
  if (gopAfter(b)) return t('st_idle');
  if (b.anch && b.status === 'idle') return GL(b.anch.out != null && b.anch.out < b.anch.rode ? 'Kaster anker' : 'Ligger til ankers', b.anch.out != null && b.anch.out < b.anch.rode ? 'Anchoring' : 'At anchor');
  if (b.hove && b.status === 'idle') return GL('Ligger bi i uværet', 'Lying to in the storm');   // (core/05-vessels.js lieTo)
  if (b.status === 'tow' && b.tow) return t('st_tow_' + b.tow.ph, fmt(b.v, 0));
  return t('st_' + b.status);
}
// the most imminent event for the boat you are looking at: what and when (game minutes)
function nextEvent(){
  const b = S.boat, T = S.t, ev = [], L = (no, en) => S.lang === 'no' ? no : en; if (b.halt) return null;   // (nothing comes till she is started again)
  const add = (t, txt) => { if (t != null && Number.isFinite(t) && t >= T) ev.push({t, txt}); };
  if (S.plan && S.plan.depAt && !styrHeld(S.plan) && (b.status === 'port' || b.status === 'idle')) add(S.plan.depAt, L('Avgang', 'Departure'));
  if (b.land) add(b.land.until, L('Sluttseddelen', 'The landing note'));
  if (b.fueling) add(b.fueling.until, L('Bunkringen er ferdig', 'Fuelling done'));
  if (b.shift) add(b.shift.until, L('Forhalingen er ferdig', 'Shifting done'));
  if (b.slep) add(b.slep.hd ? null : T + trwLeft(b.slep), L('Halet er om bord', 'The haul is aboard'));
  else if (b.status === 'fishing' && b.fishUntil != null && !b.deckEnd && !gopAfter(b)) add(b.fishUntil, L('Fisket er ferdig', 'Fishing ends'));
  if (b.status === 'port' && jobsDone()) add(jobsDone(), jobsFreight() ? (S.jobs.every(j => j.out) ? L('Lasta er i land', 'Freight ashore') : S.jobs.some(j => j.out) ? L('Lasta er på plass', 'Freight in place') : L('Lasta er om bord', 'Freight aboard')) : jobsCrewOnly() ? L('Mannskapet er ferdig', 'The crew is done') : L('Verkstedet er ferdig', 'The yard is done'));   // (freight alone says so: «Mannskapet er ferdig» said nothing of what they did, feedback #2 from the test edition)
  if (b.status === 'sailing' && S.plan && S.plan.idx < S.plan.wps.length){
    const wps = S.plan.wps; let a = b.pos, km = 0, stop = null;
    for (let i = S.plan.idx; i < wps.length; i++){ km += kmTrue(a, wps[i]); a = wps[i]; if (wpStop(wps[i]) || i === wps.length - 1){ stop = wps[i]; break; } }
    const kn = Math.max(4, b.v || S.plan.speed || 10);
    if (stop) add(T + km / (kn * NM) * 60, stop.port ? L('Fremme i ', 'Arriving at ') + portById(stop.port).name : stop.fish > 0 ? L('Fremme på feltet', 'On the grounds') : L('Fremme ved neste stopp', 'At the next stop'));
  }
  ev.sort((x, y) => x.t - y.t); return ev[0] || null;
}
// innerHTML only when the markup has changed (the tick writes the boxes five times a second); el.dataset.v counts the changes
function setHtml(el, h){ if (el._h === h) return false; el._h = h; el.innerHTML = h; el.dataset.v = (+el.dataset.v || 0) + 1; return true; }
let hudV = '', hudT = 0, hudCard = false;   // hudCard: the whole box open as a card over the little chart (a tap on the strip)
// UI 2, U2-1 (docs/planer/ui-2-staaende.md 4.1–4.2, Jonas 06.11.2026, V1 A: the phone upright is the measure). Upright, the strip is the
// normal state and the whole box is a card a tap away; on its side the whole box stands as before, and the strip is what «–» folds it
// to (S.settings.hudMin). The little chart has a fixed place under either (styles.css), whatever the box holds
// the phone's layout: upright, and a phone on its side too (no higher than 520 px; Jonas 07.11.2026: «Telefon liggende må jo ha minikartet på
// samme måte som stående … Og det skal være likt i alle formater»): the chart on top, the strip under it, a tap gives the card
// D6 (designombyggingen, 13.11.2026: «HUD-en er lik i begge formater»): a tablet upright has the whole box as a tablet on its side has
// (the gauges and «Regler ✓ Lov her» stood only behind a tap there); only a phone (upright up to 560 px wide, or on its side) keeps the
// strip. While the drawer's sheet is open upright, and in the chart plotter upright, the strip stands as before (the sheet starts under
// the strip's fixed height, and the plotter's layout is made for it: U2-8)
const HUDMQ = typeof matchMedia === 'function' ? matchMedia('(orientation: portrait) and (max-width: 560px), (max-height: 520px)') : null;
const HUDUP = typeof matchMedia === 'function' ? matchMedia('(orientation: portrait)') : null;
const hudPortrait = () => !!(HUDMQ && HUDMQ.matches);
const hudSheet = () => !!(HUDUP && HUDUP.matches) && (document.body.classList.contains('dk-open') || !document.body.classList.contains('v3d'));
// the strip's second line: diesel, hold, energy and sea as an icon (the dock's stroke icons' kin) and a figure
const HICON = {fuel:'<svg viewBox="0 0 24 24"><path d="M5 20V5.5A1.5 1.5 0 0 1 6.5 4h6A1.5 1.5 0 0 1 14 5.5V20"/><path d="M4 20h11"/><path d="M7 7.5h5V12H7z"/><path d="M14 11h2a2 2 0 0 1 2 2v3.5a1.5 1.5 0 0 0 3 0V9l-2.5-2.5"/></svg>',
  // the hold: a fish (Jonas 07.11.2026: «gjør ikonet som står for last i statusboksen om til en fisk. Det er mye mer forståelig»; the box
  // before was Om bord's button in the dock): the body as two arcs that cross into the tail, and the eye
  hold:'<svg viewBox="0 0 24 24"><path data-fish d="M22.5 12Q15.5 1.5 8.5 12L2.5 17.5v-11L8.5 12Q15.5 22.5 22.5 12z"/><circle cx="17" cy="10.3" r="1.5" fill="currentColor" stroke="none"/></svg>',
  en:'<svg viewBox="0 0 24 24"><path d="M13 2.5L5 13.5h6L10 21.5l9-11h-6z"/></svg>',
  sea:'<svg viewBox="0 0 24 24"><path d="M2 10c3.3-1.6 6.7-1.6 10 0s6.7 1.6 10 0"/><path d="M2 16c3.3-1.6 6.7-1.6 10 0s6.7 1.6 10 0"/></svg>',
  // the wind: an arrow the way it blows, turned by hudWindIcon (north up, as the little chart)
  wind:'<svg viewBox="0 0 24 24"><path d="M12 21V4"/><path d="M6 10l6-6 6 6"/></svg>',
  // the bleeding tub (Tony 06.11.2026): a tub with its water line
  kar:'<svg viewBox="0 0 24 24"><path d="M3 7h18l-2 13H5z"/><path d="M6 13c2-1 4-1 6 0s4 1 6 0"/></svg>'};
// the wind's arrow: it points the way the wind blows (from d, degrees, so to d + 180), north up
// ---- the cod meter (steg 150, K2 of docs/planer/regler-i-klartekst.md; Jonas 25.11.2026, V2 A: shown when it matters). The row is
// rmMeters' (core/03l-room.js): the cod quota of the boat you follow, or the bycatch cap of a boat without access. Worked out once a
// game minute and when the hold or the landings change (rmCod), never per frame. It matters from half the quota with what is aboard, or when
// something aboard would be confiscated
const hudQuota = () => rmCod();   // (kept for the game minute in the core, 03l-room.js)
const quotaShow = r => !!r && (r.conf > 0.5 || (r.kind !== 'by' && isFinite(r.limit) && r.limit > 0 && (r.used + r.aboard) / r.limit >= RM.half));
const quotaCls = r => r.conf > 0.5 || r.state === 'full' ? 'r2' : r.state === 'near' ? 'r1' : '';// the bar: landed, then what is aboard, against the limit
function quotaBar(r){ const lim = Math.max(1, r.limit), a = clamp(r.used / lim, 0, 1), b = clamp(r.aboard / lim, 0, 1 - a);
  return '<span class="qm ' + quotaCls(r) + '"><i style="width:' + (a * 100).toFixed(1) + '%"></i><i class="ab" style="width:' + (b * 100).toFixed(1) + '%"></i></span>'; }
// what it says: what is left once the hold is landed, or what would be confiscated
// the row's name: her cod quota, or just the cod for a boat that has none (her cod is bycatch, at most a tenth of a landing)
const quotaName = r => r.kind === 'by' ? (S.lang === 'no' ? 'Torsk' : 'Cod') : (S.lang === 'no' ? 'Torskekvote' : 'Cod quota');
function quotaTxt(r){ const no = S.lang === 'no', L = (a, c) => no ? a : c, t1 = kg => fmt(kg / 1000, 1) + ' t';
  if (r.conf > 0.5) return fmt(r.conf, 0) + (r.kind === 'by' ? L(' kg over 10 %', ' kg over 10%') : L(' kg over', ' kg over'));
  if (r.kind === 'by') return L('bare bifangst', 'bycatch only');
  return t1(Math.max(0, r.limit - r.used - r.aboard)) + L(' igjen', ' left'); }
// the rules for the strip's one line: rmNow without «the cod quota is full», which the quota's own mark says there, with the kilos and in
// its own colour. The box and the home screen have room for both and say both, so no two places disagree (Gemini 25.11.2026: «✓ Du kan
// fiske her» beside a full quota read as a contradiction)
function hudRules(){ const r = rmNow(), items = r.items.filter(i => i.k !== 'rmfull'), v = items.some(i => i.v === 'no') ? 'no' : items.some(i => i.v === 'warn') ? 'warn' : 'ok';
  return {v, items, top:r.top && r.top.k !== 'rmfull' ? r.top : items.find(i => i.v === v && i.v !== 'ok') || null}; }
// a tap on the quota opens Kvote on «Mine kvoter», whatever tab stood there last
function hudKvote(){ PHONE.open('kvote'); PHONE.dact('kvote', 'sub', {s:'mine'}); PHONE.render(); }
const hudWindIcon = d => HICON.wind.replace('<svg ', '<svg class="wdir" style="transform:rotate(' + Math.round(((d || 0) + 180) % 360) + 'deg)" ');
// the four figures the gauges and the strip show: the share 0–1, the text, and the class that colours a warning (yellow r1, red r2)
function hudFigures(){
  const b = S.boat, H = S.t / 60, W = windAt(H), hs = hsAt(b.pos, H), atSea = b.status !== 'port', lvl = riskHere(W, hs), L = (a, c) => S.lang === 'no' ? a : c;
  const fuelP = b.fuel / BOAT.fuelCap, HF = holdFmt(), holdP = HF.load / Math.max(1, capHold()), e = S.energy == null ? 100 : S.energy, full = holdP >= 0.995;
  return {W, hs, lvl, atSea, HF,
    // (an ocean vessel's tanks in cubic metres, as aboard: «398 794 L» ran into the hold's figure in the strip; steg 32a)
    fuel:{v:fuelP, txt:BOAT.fuelCap >= 1e5 ? fmt(b.fuel / 1000, 0) + ' m³' : fmt(b.fuel, 0) + ' L', tiny:BOAT.fuelCap >= 1e5 ? fmt(b.fuel / 1000, 0) + ' m³' : fmt(b.fuel, 0), cls:fuelP < 0.1 ? 'r2' : fuelP < 0.25 ? 'r1' : ''},
    // full is red with «Full», nearly full yellow (spilltest 3, U5); a freezer vessel's in tonnes of product (H2b); the strip says only «Full»;
    // vf and vi are the fish and the ice of the room, the gauge's two parts (14.12.2026)
    hold:{v:holdP, vf:(HF.load - HF.ice) / Math.max(1, capHold()), vi:HF.ice / Math.max(1, capHold()), txt:full ? L('Full', 'Full') + ' · ' + HF.short : HF.short, short:full ? L('Full', 'Full') : HF.short, tiny:full ? L('Full', 'Full') : HF.short.replace(/ kg$/, ''), cls:full ? 'r2' : holdP >= 0.9 ? 'r1' : ''},
    en:{v:energyOff() ? 1 : e / 100, txt:energyOff() ? L('av', 'off') : asleep() ? L('sover', 'asleep') : Math.round(e) + ' %', tiny:energyOff() ? L('av', 'off') : asleep() ? L('sover', 'asleep') : Math.round(e) + '%', cls:asleep() || (!energyOff() && e < ENERGY.dim) ? 'r2' : !energyOff() && e < ENERGY.warn ? 'r1' : ''},
    sea:{v:atSea ? (lvl + 1) / 3 : 0.15, txt:fmt(hs, 1) + ' m', tiny:fmt(hs, 1), cls:atSea ? 'r' + lvl : ''},
    // the wind where she is, from where and how hard (Jonas 16.11.2026: «Vindretning og styrke må vises i statusboks (har blitt borte)»: it
    // stood only behind the tap since Kystlys U3); yellow from strong breeze, red from gale. A narrow phone's strip has the figure alone
    // (the arrow gives the direction; at 360 px the strip was 16 px too wide with «NØ 12»)
    wind:(() => { const d = windDir(H), n = dirName(d) + ' ' + fmt(W, 0); return {d, v:clamp(W / 25, 0, 1), txt:n + ' m/s', short:n, tiny:fmt(W, 0), cls:W >= 17 ? 'r2' : W >= 11 ? 'r1' : ''}; })(),
    // the bleeding tub (Tony 06.11.2026: «nivå bløggekar må vises på en intuitiv måte»): kg in it of its size, yellow from half full
    // (the haul slows, core/10-gear.js haulSlow), red at 90 % (full stops the fishing to gut); shown while she fishes or something lies in it
    kar:(() => { const kg = deckPending(), cap = tubCap(), p = cap > 0 ? kg / cap : 0; return {v:p, txt:fmt(kg, 0) + ' / ' + fmt(cap, 0) + ' kg', short:fmt(kg, 0) + '/' + fmt(cap, 0), tiny:String(Math.round(p * 100)), cls:p >= 0.9 ? 'r2' : p >= 0.5 ? 'r1' : '', on:atSea && (b.status === 'fishing' || kg > 0.5)}; })()};
}
// the third line (U2-1, plan 4.2): the warning that applies now (the rules ✕ or !, a synchronous roll with the advice, the buoy a mile off
// with «Kjør dit»), or the next event («Fisket er ferdig 09:01 · om 30 min i ekte tid»); when neither, what the pill over the buttons used
// to say (10c-dock.js infoText): the work going on, the rest, and in harbour the place («Ved kaia · Finnsnes»); the cold last. The deck's
// kg stand at its end while she fishes. «Regler ✓» is not here: it is always true and belongs to the box. The box keeps its «now» rows
// with the warnings and the cold, so there the line is the next event and the pill's text alone (how: 'strip', 'box' or 'card'; the
// card has room for the deck's whole text, the box takes the short one so it stays inside its reserved height). The class «st nx»
// stays: the first trip points at it (07b-first-trip.js sail, deck, full, land, slip). Upright the line is empty only while she lies
// still with nothing on (U2-0: 6 of 48 samples), and its place stands
const HUD_SHORT = [['Fisket er ferdig', 'Ferdig'], ['Forhalingen er ferdig', 'Ferdig'], ['Bunkringen er ferdig', 'Ferdig'], ['Mannskapet er ferdig', 'Mannskapet ferdig'], ['Verkstedet er ferdig', 'Verkstedet ferdig'],
  ['Fishing ends', 'Done'], ['Shifting done', 'Done'], ['Fuelling done', 'Done'], ['The crew is done', 'Crew done'], ['The yard is done', 'Yard done']];
function hudShortEv(txt){ for (const [a, b] of HUD_SHORT) if (txt === a) return b; return txt; }
// the gear work's progress as a thin bar (Discord 14.12.2026): the whole share of the string, set or hauled, in whole per cent so the box
// is not written anew for every fraction; nothing when no gear is being worked
function hudBar(){ const g = S.boat.gop; if (!g) return ''; const p = Math.round(gopFrac(g) * 100);
  return '<i class="gopbar" role="progressbar" aria-valuemin="0" aria-valuemax="100" aria-valuenow="' + p + '"><b style="width:' + p + '%"></b></i>'; }
function hudLine3(how){
  const strip = how === 'strip';
  const b = S.boat, H = S.t / 60, atSea = b.status !== 'port', no = S.lang === 'no', L = (a, c) => no ? a : c, I = typeof DOCK !== 'undefined' ? DOCK.info() : {};
  let cls = '', go = '', h = '', hs = '';
  // the rules of the road first (Ø11.1, core/05e-sjovei.js): a risk of collision within a few minutes, who gives way and the CPA, in the
  // strip (the short words: it is 47 vw on a phone and 250 px on a tablet), the box (in the place of the next event, so it does not grow
  // over the little chart) and the card (with the other's name and when, in real time)
  if (atSea){ const w = sjvWarn(); if (w){ cls = w.sev; h = sjvSay(w, strip ? 'tiny' : how === 'card' ? 'box' : 'strip'); if (strip) hs = '· CPA ' + w.cpa + ' m'; else h += ' <small>· CPA ' + w.cpa + ' m ' + sjvWhen(w) + '</small>'; } }
  // the hull (core/16c-hull.js, Fysikk 3; Jonas 07.11.2026 after Tony's test: «viste ikke om det var noe å være bekymret for»): red while
  // the water rises, with the minutes to a full engine room and «Verft ›» (the nearest yard by Autonav); yellow while the pump keeps up
  if (!h && atSea){ const hw = hullWarn(b); if (hw){ cls = hw.cls; go = 'yard'; h = hw.short; } }
  // the fairway (Ø11.8, core/05e-sjovei.js): over the speed limit, or on the wrong side of a cardinal mark, when she steers herself (after the hull: water in the boat comes first)
  if (!h && atSea){ const fw = farvWarn(); if (fw){ cls = 'r1'; h = farvSay(fw, strip ? 'tiny' : 'strip'); } }
  // the gear going out or coming in (Discord 14.12.2026: on a phone the player saw the roll here, not the setting, and stopped it): the work
  // stands before a yellow warning (the rules' «!», a yellow roll) and the next event; a red one keeps its place. The strip's bar says how far
  const busy = strip && atSea && !!(b.gop || b.slep) && !!I.on;
  if (strip && atSea){
    if (!h && RU.ok){ const r = hudRules(); if (r.v !== 'ok' && !(busy && r.v !== 'no')){ const it = r.top || r.items.find(i => i.v === r.v); cls = r.v === 'no' ? 'r2' : 'r1'; h = (r.v === 'no' ? '✕ ' : '! ') + (it ? (it.short && window.innerWidth <= 560 ? L(it.short[0], it.short[1]) : ruShort(it)) : L('Regler', 'Rules')); } }   // (rmNow: the rules with the boat's group and quota on top, steg 150)
    if (!h){ const M = motionHere(H, b), z = M.state; if (z.lvl && !(busy && z.lvl < 2)){ cls = 'r' + z.lvl; h = {gm:L('Rank båt', 'Tender boat'), res:stabStill(b) ? L('Synkronrulling · rull ', 'Synchronous roll · rolls ') + Math.round((M.M.roll + M.M.heel) * 180 / Math.PI) + '°' : L('Synkronrulling · endre kurs eller fart', 'Synchronous roll · change course or speed'), roll:L('Kraftig rulling · ta det rolig', 'Heavy rolling · ease off')}[z.why] || ''; } }
    if (!h && b.status !== 'sailing' && typeof gearBuoyNear === 'function'){ const nb = gearBuoyNear(b.pos); if (nb && nb.d > GEARLIE.alarm){ cls = 'r2'; go = String(nb.s.id); h = L('Blåsa ', 'Buoy ') + fmt(nb.d / NM, 1) + L(' nm unna · Kjør dit ›', ' nm off · Go there ›'); } }
  }
  // the cod quota on the strip (V2 A): a mark on line 3, after the stability and the buoy. Red (something aboard would be confiscated) it
  // stands before the next event; yellow it gives way to the next event and the work, so «Ferdig 19:30» is never lost for a quota at 80 %
  if (strip && atSea && !h){ const qr = hudQuota(); if (quotaShow(qr) && (qr.conf > 0.5 || (quotaCls(qr) && !nextEvent() && !I.on))){ cls = quotaCls(qr); go = 'kvote'; h = quotaName(qr) + ': ' + quotaTxt(qr) + ' ›'; } }
  let on = I.on || '';   // the work going on; in the box a row of its own under the event, in the strip only when there is no event
  if (busy && !h){ h = on; on = ''; cls = 'q'; }
  // the next event: in the box «⏱ Fisket er ferdig 09:01 · om 27 min i ekte tid»; in the strip the real time stands in a span of its own
  // (.l3s) that gives way first when the line is short, so the event and its hour are never cut before it, and the narrow phone drops
  // the clock sign («Fisket er ferdig 19:30» and «Dekk 81 kg» on one line at 10 px in 47 vw of 390 px)
  // the narrow phone (Jonas 06.11.2026: «Bare å fjerne ordet "fisket" så får du masse plass»): line 1 says what she does («Fisker»,
  // «Forhaler», «Bunkrer»), so line 3 says only «Ferdig 19:30» beside the deck's kg; the crew and the yard keep their word, the place
  // its name («Fremme i Botnhamn»)
  const narrow = strip && window.innerWidth <= 560;
  if (!h){ const nx = nextEvent(); if (nx){ h = (narrow ? hudShortEv(nx.txt) : '⏱ ' + nx.txt) + ' ' + hm(nx.t / 60); if (strip) hs = '· ' + (no ? 'om ' : 'in ') + realDur(nx.t - S.t); else h += ' <small>· ' + inReal(nx.t - S.t) + '</small>'; } }
  if (!h && (on || I.place)){ h = on || I.place; on = ''; cls = 'q'; }
  if (!h && strip && atSea){ const cp = coldPen(H); if (cp > 0.03){ cls = 'cold'; h = L('Kulde −', 'Cold −') + Math.round(cp * 100) + ' % · ' + Math.round(effTemp(H)) + ' °C'; } }
  const tail = [strip ? '' : on, I.reels, I.deck ? (how === 'card' ? I.deck[0] : I.deck[1]) : ''].filter(Boolean).join(' · ');   // (the deck's short text says what goes on: «Sløyer 90 kg · 4 min», «Kar 90/150 kg»)
  if (!h && tail) return '<div class="st nx q"><span class="l3">' + tail + '</span></div>';   // only the deck (or the work): the line itself
  if (!h && !tail && !strip) return '';
  return '<div class="st nx' + (cls ? ' ' + cls : '') + '"' + (go ? ' data-hgo="' + go + '"' : '') + '><span class="l3">' + h + '</span>' + (hs ? '<span class="l3s">' + hs + '</span>' : '') + (tail ? '<span class="l3d">' + tail + '</span>' : '') + '</div>';
}
// the leak as the strip and the box say it: null when the hull is whole. Red and the minutes left while the water rises (the pump cannot
// keep up), yellow while the pump keeps up with it (core/16c-hull.js hullMinute has the same arithmetic)
function hullWarn(b){
  const d = b.dmg; if (!d || !(d.A > 0 || d.w > 0) || d.flood) return null;
  const L = (no, en) => S.lang === 'no' ? no : en, Q = hullLeak(b), P = hullPump(b), rise = Q > P && d.w > 0;
  if (rise){ const left = Math.max(0, Math.round((hullFlood(b) - d.w) / (Q - P))); return {cls:'r2', short:L('VANN I BÅTEN · fullt om ' + left + ' min · Verft ›', 'WATER IN THE BOAT · full in ' + left + ' min · Yard ›'), long:L('Vann stiger · fullt om ' + left + ' min', 'Water rising · full in ' + left + ' min')}; }
  if (Q > 0) return {cls:'r1', short:L('Lekkasje · pumpa holder unna · Verft ›', 'Leak · the pump keeps up · Yard ›'), long:L('Lekkasje ' + Math.round(Q) + ' l/min · pumpa holder unna', 'Leak ' + Math.round(Q) + ' l/min · pump keeps up')};
  if (d.w > 0) return {cls:'r1', short:L('Vann i båten · pumpa lenser · Verft ›', 'Water in the boat · pumping out · Yard ›'), long:L('Lenser ' + Math.round(d.w) + ' l', 'Pumping out ' + Math.round(d.w) + ' l')};
  return null;
}
// «Kjør til verft»: Autonav to the nearest yard that takes her (a small yard does not take an ocean vessel, steg 326), as the dock's «Kjør dit» to a buoy (10c-dock.js goTo)
function hudGoYard(){
  const b = S.boat, L = (no, en) => S.lang === 'no' ? no : en, y = nearestYard(b.pos, b.type) || nearestYard(b.pos); if (!y){ toast(L('Fant ikke noe verft.', 'No yard found.')); return; }
  if (b.status === 'sailing'){ S.plan = null; b.status = 'idle'; b.v = 0; }
  if (!['idle', 'port'].includes(b.status) || (S.plan && S.plan.depAt)){ toast(L('Båten er opptatt. Stopp det den holder på med først.', 'The boat is busy. Stop what it is doing first.')); return; }
  if (S.draft.length) draftEdit(() => { S.draft = []; });
  hudCardOpen(false); if (typeof DOCK !== 'undefined' && DOCK.close) DOCK.close(); openPlotter();
  toast(L('Autonav til ' + y.name + ', ' + fmt(dist(b.pos, y.p) / NM, 1) + ' nm. Trykk «Kast loss» når ruta ligger.', 'Autonav to ' + y.name + ', ' + fmt(dist(b.pos, y.p) / NM, 1) + ' nm. Tap «Cast off» once the route is there.'), 8000);
  leiaTo({x:y.p.x, y:y.p.y});
}
function renderHud(){
  const b = S.boat, H = S.t / 60, no = S.lang === 'no', L = (a, c) => no ? a : c, F = hudFigures(), {W, hs, lvl, atSea, HF} = F;
  const dot = b.status === 'adrift' || b.status === 'engine' ? 'bad' : (b.status === 'sailing' || b.status === 'fishing') ? 'go' : '';
  document.body.classList.toggle('sailing', b.status === 'sailing');
  const v3 = document.body.classList.contains('v3d'), up = hudPortrait(), strip = up || hudSheet() || !!S.settings.hudMin;
  if (hudCard && !(strip && v3)) hudCard = false;   // the card belongs to the strip in 3D; the plotter and the whole box have none
  const card = strip && hudCard;
  hudClasses(strip && !card, card);
  if (strip && !card){
    // the strip (U2-1; before it, Jonas 05.10.2026: «bare basisinformasjonen vises på en tynn stripe»): three lines of fixed height.
    // 1: the clock, the state with its dot, the till. 2: diesel, hold, energy and sea as an icon and a figure, coloured when they warn.
    // 3: hudLine3. Upright a tap gives the whole box as a card over the chart; on its side, where the whole box is the normal state, a
    // tap opens it again for good, and the strip has no «+» (Jonas 07.11.2026: «Fjern plusstegnet fra den øverste statusboksen slik at
    // den fungerer bare ved å trykke på stripa»: it stood on the sea's figure, and the little chart's «+» stands to the left)
    // a phone upright (47 vw, as wide as the little chart, Jonas 06.11.2026): the figures without their units (the icons say what they
    // are; the card has them whole), and «I havn» without the place, which stands on line 3
    const narrow = up && window.innerWidth <= 560;
    // (with the bleeding tub and the wind there are seven figures: on a phone up to 380 px the sea is its icon alone then, in its risk colour)
    const g2 = (k, f, lbl) => '<span class="g2 g-' + k + (f.cls ? ' ' + f.cls : '') + '" title="' + lbl + '">' + (k === 'wind' ? hudWindIcon(f.d) : HICON[k]) + '<b>' + (narrow ? (f.tiny || f.short || f.txt) : (f.short || f.txt)) + '</b></span>';
    const stTxt = narrow && b.status === 'port' && !b.land && !b.shift && !b.fueling && !(S.plan && S.plan.depAt) ? L('I havn', 'In port') : statusText();
    setHtml(hud, '<div class="hs1"><span class="ht">' + hm(H) + '</span><i class="dot ' + dot + '"></i><span class="hs">' + stTxt + '</span><b class="hc' + (S.cash < 0 ? ' r2' : '') + '">' + kr(cashShown()) + '</b></div>' +
      '<div class="hs2">' + g2('fuel', F.fuel, 'Diesel') + g2('hold', F.hold, L('Last', 'Hold')) + (F.kar.on ? g2('kar', F.kar, L('Bløggekar', 'Bleeding tub')) : '') + g2('en', F.en, L('Energi', 'Energy')) + g2('sea', narrow && F.kar.on && window.innerWidth <= 380 ? {...F.sea, tiny:'\u200b'} : F.sea, L('Sjø', 'Sea')) + g2('wind', F.wind, L('Vind', 'Wind')) + '</div>' + hudLine3('strip') + hudBar());
  } else {
  // «Kystlys» U3 (docs/planer/ui-redesign.md, V5 A, 04.11.2026): the status box is instruments, not a table of eleven rows. Four gauges
  // on one row (diesel, hold, energy, sea), under them only what matters now (the rules at sea, a roll, the cold, the luck, the fleet),
  // and a tap on the gauges gives the whole table as before (S.settings.hudFull). As a card (U2-1) the table is open and the gauges are
  // no button; the ✕ closes it
  const gauge = (k, lbl, f) => '<span class="g g-' + k + (f.cls ? ' ' + f.cls : '') + '"><span class="gl">' + lbl + '</span><i style="--v:' + Math.round(clamp(f.vf != null ? f.vf : f.v, 0, 1) * 100) + '%' + (f.vi > 0.005 ? ';--vi:' + Math.round(clamp(f.vi, 0, 1) * 100) + '%' : '') + '"></i><b>' + f.txt + '</b></span>';
  const gs = gauge('fuel', 'Diesel', F.fuel) + gauge('hold', L('Last', 'Hold'), F.hold) + gauge('en', L('Energi', 'Energy'), F.en) + gauge('sea', L('Sjø', 'Sea'), F.sea), showAll = card || !!S.settings.hudFull;
  const gauges = card ? '<div class="gauges open">' + gs + '</div>' : '<button type="button" class="gauges' + (showAll ? ' open' : '') + '" data-hfull aria-label="' + L('Vis alle tallene', 'Show all the figures') + '">' + gs + '</button>';
  // what matters now, as rows with what to do
  const now = [];
  // the wind first, always (Jonas 16.11.2026): from where and how hard, the arrow the way it blows
  now.push('<div class="row hwind"><span>' + t('wind') + '</span><b class="' + F.wind.cls + '">' + hudWindIcon(F.wind.d) + ' ' + F.wind.txt + '</b></div>');
  // water in the boat (Fysikk 3): the leak and the pump, red while it rises, with «Kjør til verft»
  if (atSea){ const hw = hullWarn(b); if (hw) now.push('<div class="row warn"><span>' + L('Skroget', 'The hull') + '</span><b class="' + hw.cls + '">' + hw.long + '</b><button type="button" class="hgo" data-hgo="yard">' + L('Verft', 'Yard') + '</button></div>'); }
  if (S.fleet && S.fleet.length > 1) now.push('<div class="row"><span>' + L('Båt', 'Vessel') + '</span><b>' + S.boatName + (meAboard() ? ' ⚓' : '') + '</b></div>');
  // her own gear in the sea (spilltest 3, U2; Jonas 05.11.2026, V2 B): how far to the nearest buoy and how she moves; red with «Kjør dit»
  // a mile off
  if (atSea && b.status !== 'sailing' && typeof gearBuoyNear === 'function'){ const nb = gearBuoyNear(b.pos);
    if (nb){ const dv = b.drv, kn = dv ? Math.hypot(dv.x, dv.y) * 60 / NM : 0, far = nb.d > GEARLIE.alarm;
      const mv = dv && dv.up ? L('kjører opp', 'running up') : kn >= 0.1 ? L('driver ', 'drifting ') + fmt(kn, 1) + ' kn ' + dirName(trueDeg(Math.atan2(dv.x, -dv.y), b.pos)) : '';
      now.push('<div class="row' + (far ? ' warn' : '') + '"><span>' + L('Blåsa', 'Buoy') + '</span><b class="' + (far ? 'r2' : '') + '">' + fmt(nb.d / NM, 1) + ' nm' + (mv ? ' · ' + mv : '') + '</b>' +
        (far ? '<button type="button" class="hgo" data-hgo="' + nb.s.id + '">' + L('Kjør dit', 'Go there') + '</button>' : '') + '</div>'); } }
  if (atSea){ const z = motionHere(H, b).state; if (z.lvl) now.push('<div class="row warn"><span>' + L('Stabilitet', 'Stability') + '</span><b class="r' + z.lvl + '">' + {gm:L('rank', 'tender'), res:stabStill(b) ? L('synkronrulling · rull ', 'synchronous roll · rolls ') + Math.round((motionHere(H, b).M.roll + motionHere(H, b).M.heel) * 180 / Math.PI) + '°' : L('synkronrulling · endre kurs eller fart', 'synchronous roll · change course or speed'), roll:L('kraftig rulling · ta det rolig', 'heavy rolling · ease off')}[z.why] + '</b></div>'); }
  // the rules where you are (03e-rules.js ruNow): a tap opens the Regler app
  if (atSea){ const qr = hudQuota(); if (quotaShow(qr)) now.push('<div class="row qlink' + (quotaCls(qr) ? ' warn' : '') + '"><span>' + quotaName(qr) + '</span><b class="' + quotaCls(qr) + '">' + quotaBar(qr) + quotaTxt(qr) + ' ›</b></div>');
    // a live cod taken now would go back to the sea (relNow, the release's own test): said under the quota, a tap opens Kvote too
    if (rmRel()) now.push('<div class="row qlink qrel">' + L(REL_RULE.short[0], REL_RULE.short[1]) + '</div>'); }
  if (atSea && RU.ok){ const r = rmNow(), it = r.top || r.items.find(i => i.v === r.v && i.v !== 'ok'); now.push('<div class="row rlink"><span>' + L('Regler', 'Rules') + '</span><b class="' + (r.v === 'no' ? 'r2' : r.v === 'warn' ? 'r1' : 'r0') + '">' + (r.v === 'no' ? '✕ ' : r.v === 'warn' ? '! ' : '✓ ') + (it ? ruShort(it) : L('Lov her', 'Allowed here')) + ' ›</b></div>'); }
  // the bunk (UI 2, U2-2, plan 4.3): «Hvil i køya» is in the dock row only when the energy warns or she lies at anchor; else, at sea with a
  // berth and a watch, it is this row in the box behind the strip (10c-dock.js restShow has the rule)
  if (atSea && !resting() && !asleep() && !b.anch && S.energy >= ENERGY.warn && restWhere(b) === 'koye') now.push('<div class="row"><span>' + L('Køya', 'The bunk') + '</span><b>' + Math.round(S.energy) + ' %</b><button type="button" class="hgo" data-hrest>' + L('Hvil i køya', 'Rest in the bunk') + '</button></div>');
  { const cp = coldPen(S.t / 60); if (cp > 0.03) now.push('<div class="row"><span>' + L('Kulde', 'Cold') + '</span><b class="cold">−' + Math.round(cp * 100) + ' % · ' + Math.round(effTemp(S.t / 60)) + ' °C</b></div>'); }
  if (haillStage()) now.push('<div class="row"><span>' + L('Haill', 'Luck') + '</span><b class="haill">' + haillStage()[S.lang] + ' +' + Math.round(haillBoost() * 100) + ' %</b></div>');
  // the whole table behind the tap: the figures the gauges round off, the wind, the bonus and the bank's other accounts
  const full = !showAll ? '' : '<div class="hfull">' +
    '<div class="row"><span>' + t('waves') + '</span><b>' + fmt(hs, 1) + ' m' + (atSea ? ' <span class="r' + lvl + '">' + t('risk' + lvl) + '</span>' : '') + '</b></div>' +
    '<div class="row"><span>' + t('fuel') + '</span><b>' + fmt(b.fuel, 0) + ' / ' + BOAT.fuelCap + ' L</b></div>' +
    '<div class="row"><span>' + t('hold') + '</span><b>' + HF.txt + (HF.fz ? ' ' + L('produkt', 'product') : '') + '</b></div>' + (Math.abs(HF.round - HF.load) > 0.5 ? '<div class="row"><span>' + L('Rund vekt', 'Round weight') + '</span><b>' + HF.rnd + '</b></div>' : '') +
    (streakPct() > 0 ? '<div class="row"><span>Bonus</span><b>+' + fmt(streakPct(), 0) + ' %</b></div>' : '') +
    (S.bank && (S.bank.skatt >= 1 || S.bank.spare >= 1) ? '<div class="row"><span>' + L('Skatt · spart', 'Tax · saved') + '</span><b>' + kr(Math.round(S.bank.skatt)) + ' · ' + kr(Math.round(S.bank.spare)) + '</b></div>' : '') + '</div>';
  // («?», OV8, steg 249: the strip's page, in the card the strip opens and in the whole box; the strip itself is one button already)
  setHtml(hud, '<div class="hd"><span>' + dayStr(H) + ' ' + hm(H) + '</span><b class="' + (S.cash < 0 ? 'r2' : '') + '">' + kr(cashShown()) + '</b>' +
    (typeof HJQ !== 'undefined' ? HJQ.flateKnapp('stripa', true) : '') + (card ? '<button type="button" class="hmin" data-hcard aria-label="' + L('Lukk', 'Close') + '">✕</button>' : '') + '</div>' +   // (no «–» on the whole box: a tap on it folds it, Jonas 07.11.2026)
    '<div class="st"><i class="dot ' + dot + '"></i>' + statusText() + '</div>' + hudBar() + hudLine3(card ? 'card' : 'box') + gauges + (now.length ? '<div class="hnow">' + now.join('') + '</div>' : '') + full);
  }
  // the compass and the plotter's instruments take their room from the box (--hudW, --gpsTop): measured when its content has changed and
  // every 2 s (setting them on the chart's parent every tick restyled the whole chart), never while the card is open (it is wider, and
  // nothing under it moves). In 3D the little chart has a fixed place of its own (styles.css, U2-1), whatever the box's height
  if (!card && (hud.dataset.v !== hudV || performance.now() - hudT > 2000)){ hudV = hud.dataset.v; hudT = performance.now(); requestAnimationFrame(() => { const mw = $('mapwrap').style, hr = hud.getBoundingClientRect(), top = Math.round(hr.bottom - $('mapwrap').getBoundingClientRect().top + 6) + 'px', w = Math.round(hr.width) + 'px'; if (mw.getPropertyValue('--gpsTop') !== top) mw.setProperty('--gpsTop', top); if (mw.getPropertyValue('--hudW') !== w) mw.setProperty('--hudW', w); }); }   // (on its side the chart stands on top since 07.11.2026, so the box's height (--bHm) is not measured for it any more)
}
// position/heading between simulation steps, so instruments and 3D move smoothly
function liveFrac(){ return clamp(acc + (wallNow() - lastWall) / 1000 * simRate() / 60, 0, 0.999); }
function livePose(frac){
  if (frac === undefined) frac = liveFrac();
  const b = S.boat, q0 = quayPos(b); let p = {x:q0.x, y:q0.y}, hd = b.heading, idx = S.plan ? S.plan.idx : 0;   // at the naust, its berth
  // at anchor: along the minute's swing round it (core/06e-anchor.js anchorSwing)
  if (b.anch && b.status !== 'port'){ const m = b.anch.mv; return m && m.t === S.t ? {p:{x:b.pos.x + m.x * frac, y:b.pos.y + m.y * frac}, hd:b.heading + dynAng(b.heading || 0, m.hd) * frac, frac, idx} : {p:{x:b.pos.x, y:b.pos.y}, hd:b.heading, frac, idx}; }
  if (dynLive()) return dynLivePose(frac);   // the manoeuvring model's own pose, a little on from its last tick (core/16b-dyn.js)
  if (helmOn()) return helmPose(frac);
  if (b.status === 'tow'){ const q = towPose(frac); if (q && q.b) return {p:q.b.p, hd:q.b.hd, frac}; }
  // setting or hauling: along the string at the minute's pace (core/10-gear.js gearOpMinute)
  if (b.gop && b.gop.mv && b.gop.mv.t === S.t) return {p:{x:b.pos.x + b.gop.mv.x * frac, y:b.pos.y + b.gop.mv.y * frac}, hd:b.heading, frac, idx};
  if (b.slep && b.slep.mv && b.slep.mv.t === S.t) return {p:{x:b.pos.x + b.slep.mv.x * frac, y:b.pos.y + b.slep.mv.y * frac}, hd:b.heading, frac, idx};   // (towing by herself, core/10f-trawl.js trwMinute)
  // lying still, she drifts along the minute's drift (core/16b-dyn.js lieDrift)
  // (turning slowly with the wind over the minute, from where she lay: core/16b-dyn.js lieTurn)
  const lh = b.lieHd && b.lieHd.t === S.t ? b.lieHd.h0 + dynAng(b.lieHd.h0, b.lieHd.h1) * frac : b.heading;
  if (b.drv && b.drv.st === b.status && b.drv.t === S.t) return {p:{x:b.pos.x + b.drv.x * frac, y:b.pos.y + b.drv.y * frac}, hd:b.drv.up ? Math.atan2(b.drv.x, -b.drv.y) : lh, frac, idx};
  if (b.lieHd && b.lieHd.t === S.t && ['fishing', 'idle', 'adrift'].includes(b.status)) hd = lh;
  // (held for a hop, core/06j-hopp.js, or at rest after a fault: she lies where she is, never crept on along the route between the minute steps)
  if (b.status === 'sailing' && S.plan && !b.halt && !(b.hopHold && typeof hopHeld === 'function' && hopHeld(b))){
    let left = sailV(S.t / 60) * NM / 60 * frac * sailSogF(b);   // (over the ground: the stream's share of the last minute, Ø9 F8b)
    while (left > 1e-9 && idx < S.plan.wps.length){
      const w = S.plan.wps[idx], d = dist(p, w);
      if (d > 1e-6) hd = Math.atan2(w.x - p.x, -(w.y - p.y));
      if (d <= left){ p = {x:w.x, y:w.y}; left -= d; if (wpStop(w)) break; idx++; }
      else { p = {x:p.x + (w.x - p.x) / d * left, y:p.y + (w.y - p.y) / d * left}; left = 0; }
    }
  }
  return {p, hd, frac, idx};   // idx: the next waypoint from there
}
function vnoise2(x, y, s){
  const ix = Math.floor(x), iy = Math.floor(y), fx = x - ix, fy = y - iy, ux = fx * fx * (3 - 2 * fx), uy = fy * fy * (3 - 2 * fy);
  const h = (a, c) => hash(Math.imul(a, 374761393) ^ Math.imul(c + s * 7919, 668265263));
  return (h(ix, iy) * (1 - ux) + h(ix + 1, iy) * ux) * (1 - uy) + (h(ix, iy + 1) * (1 - ux) + h(ix + 1, iy + 1) * ux) * uy;
}
// small-scale bottom texture on top of the 50 m model (finer data is classified in Norway)
function microBottom(p, d){ return (vnoise2(p.x * 40, p.y * 40, 3) - 0.5) * Math.min(4, 0.06 * d) + (vnoise2(p.x * 140, p.y * 140, 5) - 0.5) * Math.min(1.2, 0.02 * d); }

// ---------- instruments: GPS and echo sounder ----------
const INSTR = (() => {
  // the GPS's readings in the chart plotter's top bar (#ecdisTop); the GPS box and the little echogram box beside it went on
  // 02.10.2026 (the user's wishes: the box's lines are in the bar, the echo sounder's fish shows on the chart with its scale in the
  // bar). WPT and ETA show while a route is sailed (body.navon). echoOn: the echo sounder's setting, which the heat map and
  // the skiff's console follow
  const echoOn = () => !S.settings || S.settings.echo !== false;
  function show(){ renderGPS(); }
  // the echogram on the skiff's console screen (view3d/13-instruments.js paintPlotter draws #echo on the right of its live plotter;
  // tilbakemelding #1494: the canvas went with the little echogram box on 02.10.2026, and the console's sounder stood empty but for the
  // depth): the bottom and the fish under the boat, a column each half second with the newest on the right, the fish in the heat map's
  // colours from the same cells (03c-heat.js), high in the water by night and near the bottom by day as echoSvg has them (07-guide.js)
  const ECV = Object.assign(document.createElement('canvas'), {id:'echo', width:190, height:276, hidden:true}), ECH = [];
  document.body.appendChild(ECV);
  let ECT = 0;
  function echoPaint(p, H){
    const now = performance.now(); if (now - ECT < 450 || !echoOn()) return; ECT = now;
    const g = ECV.getContext('2d'), W = ECV.width, Hc = ECV.height, tier = heatTier(); let i = 0, z = 0.1;
    if (tier && S.boat.status !== 'port'){ const v = heatAt(p); i = v ? heatIndex(heatShown(v, heatSpecies()), tier === 'basic') : 0; try { z = vertZ('torsk', cellNight(lokOfCell(p), H).nt); } catch (e){ z = 0.1; } }
    let d; try { d = depthSound(p, H); } catch (e){ return; }   // (a map block not yet in: the next half second)
    ECH.push({d, i, z, s:ECH.length ? ECH[ECH.length - 1].s + 1 : 0}); if (ECH.length > W / 3) ECH.shift();
    const mx = Math.max(...ECH.map(e => e.d)), R = [5, 10, 20, 30, 50, 100, 150, 200, 300, 500, 1000, 2000, 4000].find(v => v >= mx * 1.15) || Math.ceil(mx * 1.15), ky = Hc / R;
    g.fillStyle = '#021628'; g.fillRect(0, 0, W, Hc);
    ECH.forEach((e, k) => { const x = W - (ECH.length - k) * 3, yb = e.d * ky;
      g.fillStyle = '#b04a16'; g.fillRect(x, yb, 3, Hc - yb); g.fillStyle = '#f2d33a'; g.fillRect(x, yb, 3, 2);
      if (!e.i) return; const j = e.i * 4; g.fillStyle = 'rgb(' + HEATPAL[j] + ',' + HEATPAL[j + 1] + ',' + HEATPAL[j + 2] + ')';
      for (let q = 0, n = 1 + (e.i >> 6); q < n; q++){ const f = Math.abs(Math.sin(e.s * 12.9898 + q * 78.233) * 43758.5453 % 1); g.fillRect(x, yb * (1 - 0.03 - e.z * 0.9 - 0.25 * f * (0.4 + e.z)) - 4, 3, 3); } });
    g.fillStyle = '#9fc3d6'; g.font = '600 13px ui-monospace, monospace'; g.textAlign = 'right'; g.fillText(R + ' m', W - 5, Hc - 6); g.textAlign = 'left';
  }
  // a grid heading (radians) as the true bearing the instruments show
  const deg3 = (r, p) => String(Math.round(trueDeg(r, p || S.boat.pos)) % 360).padStart(3, '0') + '°';
  function gpsLL(p){
    const {lat, lon} = LL(p), f = (v, w, hh) => { const a = Math.abs(v), dd = Math.floor(a); let m = ((a - dd) * 60).toFixed(3).padStart(6, '0'); if (S.lang === 'no') m = m.replace('.', ','); return String(dd).padStart(w, '0') + '°' + m + "'" + hh; };
    return [f(lat, 2, 'N'), f(lon, 3, (lon < 0 ? (S.lang === 'no' ? 'V' : 'W') : (S.lang === 'no' ? 'Ø' : 'E')))];
  }
  // the route's numbers: the next point (number, distance, bearing, time), the cross-track error and the time at the end
  function navOf(pose, H, sog){
    const b = S.boat; if (!(S.plan && S.plan.idx < S.plan.wps.length && b.status !== 'port')) return null;
    const wps = S.plan.wps.slice(S.plan.idx), w = wps[0], dw = kmTrue(pose.p, w), brg = Math.atan2(w.x - pose.p.x, -(w.y - pose.p.y));
    let tot = 0, a = pose.p, fishH = 0; wps.forEach((q, i) => { tot += kmTrue(a, q); a = q; if (i && q.fish > 0) fishH += q.fish; });
    const v = (sog || S.plan.speed || 10) * NM, last = wps[wps.length - 1], H0 = S.plan.depAt ? Math.max(H, S.plan.depAt / 60) : H;
    return {n:S.plan.idx + 1, wpt:fmt(dw / NM, 2) + ' nm ' + deg3(brg), at:hm(H0 + dw / v),
      dest:last.port ? portById(last.port).name : 'WPT ' + wpNos(S.plan.wps).at(-1), eta:hm(H0 + tot / v + fishH)};
  }
  // the water under the keel (m) when it is under 10 m (Ø9 F5: the depth with the tide, less her draught and her squat), else null
  function keelUi(){ try { const k = keelClear(); return k < 10 ? Math.max(0, k) : null; } catch (e){ return null; } }
  // the box under the little chart in 3D (the user's wish 02.10.2026): the same width and look as the status box over it
  function render3d(pose, H, sog, ll, nv){
    const el = $('gps3d'), no = S.lang === 'no', on = S.boat.status !== 'port';
    const cg = cogUi(pose, sog);   // (her course over the ground where a stream sets her off her heading, F8b)
    // (the race clock while a leg is sailed, ui/05l-kapplop.js lopClock, KL2)
    const lc = typeof lopClock === 'function' ? lopClock() : null, lop = lc ? {t:lopHmS(lc.min), leg:lc.leg + '/' + lc.n} : null;
    GPS3D = {kn:fmt(sog, 1) + ' kn', crs:deg3(pose.hd), ll, nv, ukc:on ? keelUi() : null, cog:cg, lop};   // the little chart's foot (03e-miniplot.js)
    if (!el) return;
    if (S.settings.plotMin){ if (el.hidden) el.hidden = false; const pm = $('plotMin'); if (pm.textContent !== '+'){ pm.textContent = '+'; pm.setAttribute('aria-label', no ? 'Vis kartplotteren' : 'Show the chart plotter'); }
      setHtml(el, '<div class="gstrip"><b>' + fmt(sog, 1) + ' kn</b><b>' + deg3(pose.hd) + '</b>' + (cg ? '<b>COG ' + cg + '</b>' : '') + (lop ? '<b class="glop">⏱ ' + lop.t + '</b>' : '') + '<span>' + ll[0] + ' ' + ll[1] + '</span></div>'); return; }
    { const pm = $('plotMin'); if (pm.textContent !== '–'){ pm.textContent = '–'; pm.setAttribute('aria-label', no ? 'Minimer kartplotteren' : 'Minimise the chart plotter'); } }
    if (el.hidden === on) el.hidden = !on; if (!on) return;
    const row = (k, v) => '<div class="row"><span>' + k + '</span><b>' + v + '</b></div>';
    setHtml(el, row(no ? 'Fart' : 'Speed', fmt(sog, 1) + ' kn') + row(no ? 'Kurs' : 'Course', deg3(pose.hd)) + (cg ? row('COG', cg) : '') + (GPS3D.ukc == null ? '' : row(no ? 'Under kjølen' : 'Under the keel', fmt(GPS3D.ukc, 1) + ' m')) + row('POS', ll[0]) + row('', ll[1]) +
      (nv ? row('WPT ' + nv.n, nv.wpt) + row(no ? 'Neste' : 'Next', nv.at) + row('ETA ' + nv.dest, nv.eta) : '') + (lop ? row((no ? 'Kappløp ' : 'Race ') + lop.leg, lop.t) : ''));
  }
  // the course over the ground (COG) when it is 3 degrees or more off the heading at half a knot or more over the ground (a stream
  // across her, or a drift): else null, and the heading says it all (COG was taken off the bar 2026 when it only ever repeated it)
  let COGNOW = null;
  function cogUi(pose, sog){ const g = COGNOW; if (!g || !(sog >= 0.5)) return null; let d = (g.cog - pose.hd) % (2 * Math.PI); if (d > Math.PI) d -= 2 * Math.PI; if (d < -Math.PI) d += 2 * Math.PI; return Math.abs(d) >= 3 * Math.PI / 180 ? deg3(g.cog) : null; }
  const GPSC = {k:'', nx:null, st:null};
  function renderGPS(){
    const v3 = document.body.classList.contains('v3d'); if (!v3 && !document.body.classList.contains('vplot')) return;
    const pose = livePose(), b = S.boat, H = (S.t + pose.frac) / 60, g0 = COGNOW = b.status === 'tow' || b.status === 'port' ? null : dynSog(b), sog = g0 ? g0.kn : b.status === 'tow' && b.tow && b.tow.ph === 'tow' ? b.v : 0, ll = gpsLL(pose.p), no = S.lang === 'no', nv = navOf(pose, H, b.status === 'sailing' ? Math.max(sog, 1) : 0);   // (the route's times from her way over the ground under way, never from a drift)
    if (v3){ echoPaint(pose.p, H); render3d(pose, H, sog, ll, nv); return; }
    const nav = !!nv;
    chartRose(pose.hd);
    if (document.body.classList.contains('navon') !== nav) document.body.classList.toggle('navon', nav);
    if (nav){
      $('ecWptL').textContent = 'WPT ' + nv.n + ' · ' + nv.at; $('ecWpt').textContent = nv.wpt;
      $('ecEtaL').textContent = 'ETA · ' + nv.dest.toUpperCase(); $('ecEta').textContent = nv.eta;
    }
    $('ecHdg').textContent = deg3(pose.hd); { const cg = cogUi(pose, sog); setHtml($('ecSog'), fmt(sog, 1) + ' kn' + (cg ? '<br><small>COG ' + cg + '</small>' : '')); } $('ecPos').innerHTML = ll[0] + '<br>' + ll[1]; $('ecDepL').textContent = no ? 'DYBDE' : 'DEPTH';
    // (and the water under her keel in shallow water, with her squat at the way she has: Ø9 F5, 16b-dyn.js keelClear)
    { const ukc = b.status === 'port' ? null : keelUi(); setHtml($('ecDep'), b.status === 'port' ? '–' : fmt(Math.max(0, depthNav(pose.p) + tideCD(H)), 1) + ' m' + (ukc == null ? '' : '<br><small' + (ukc < 1 ? ' class="warn"' : '') + '>' + fmt(ukc, 1) + (no ? ' m u. kjølen' : ' m under keel') + '</small>')); }
    // the next tide and the sun's day change slowly: worked out again every 10 game minutes or km
    const tk = Math.floor(S.t / 10) + ':' + Math.round(pose.p.x) + ':' + Math.round(pose.p.y);
    if (GPSC.k !== tk){ GPSC.k = tk; GPSC.nx = tideEvents(H, 14)[0]; GPSC.st = sunTimes(H); }
    const th = tideH(H), up = tideH(H + 0.25) > th, nx = GPSC.nx && GPSC.nx.t > H ? GPSC.nx : (GPSC.nx = tideEvents(H, 14)[0]), st = GPSC.st;
    $('ecTideL').textContent = no ? 'TIDEVANN' : 'TIDE'; $('ecTide').textContent = (th >= 0 ? '+' : '') + fmt(th, 1) + ' m ' + (up ? '↑' : '↓') + (nx ? ' ' + (nx.kind === 'high' ? (no ? 'flo ' : 'HW ') : (no ? 'fjære ' : 'LW ')) + hm(nx.t) : '');
    $('ecSunL').textContent = no ? 'SOL' : 'SUN'; $('ecSun').textContent = st.always ? (no ? 'Midnattssol' : 'Midnight sun') : st.never ? (no ? 'Mørketid' : 'Polar night') : '↑' + (st.up ? hm(st.up) : '–') + ' ↓' + (st.dn ? hm(st.dn) : '–');
  }
  document.addEventListener('visibilitychange', () => { if (!document.hidden) show(); });
  return {show, renderGPS, echoOn};
})();
// a tap in the box: «Kjør dit» to the buoy, the card's ✕, the whole table, the rules line (the Regler app); on the strip itself, the whole
// box as a card upright (U2-1), and on its side the whole box again (the strip there is the box folded); and on its side a tap anywhere
// else on the whole box folds it to the strip (Jonas 07.11.2026: «Fjern plusstegnet fra den øverste statusboksen slik at den fungerer
// bare ved å trykke på stripa», and of the box's «–»: «Du har ikke fjernet dette minustegnet»), but not in the first trip, where a tap on
// the box does nothing as before (the guide's rings stand round its third line)
hud.addEventListener('click', e => {
  const go = e.target.closest('[data-hgo]'); if (go){ e.stopPropagation(); if (go.dataset.hgo === 'yard'){ hudGoYard(); return; } if (go.dataset.hgo === 'kvote'){ hudKvote(); return; } const s = mySets().find(x => String(x.id) === go.dataset.hgo); if (s) DOCK.goTo(s); return; }
  if (e.target.closest('[data-hrest]')){ e.stopPropagation(); hudCardOpen(false); doAct({dataset:{act:'rest'}, disabled:false}); return; }   // the bunk from the box (U2-2)
  if (e.target.closest('[data-hcard]')){ e.stopPropagation(); hudCardOpen(false); return; }
  if (e.target.closest('[data-hfull]')){ e.stopPropagation(); S.settings.hudFull = !S.settings.hudFull; save(); renderHud(); return; }
  if (e.target.closest('.rlink')){ PHONE.open('regler'); return; }
  if (e.target.closest('.qlink')){ hudKvote(); return; }
  if (document.body.classList.contains('hudcard')){ e.stopPropagation(); hudCardOpen(false); return; }   // a tap on the card itself closes it, as the ✕ does
  if (document.body.classList.contains('hudstrip')){ e.stopPropagation(); if (!hudPortrait() && !hudSheet() && S.settings.hudMin) hudFold('hud'); else hudCardOpen(true); return; }
  if (!hudPortrait() && document.body.classList.contains('v3d') && !tutOn() && !e.target.closest('button,a,input,select,label')){ e.stopPropagation(); hudFold('hud'); }
});
// the card over the chart: a tap outside or on the card closes it (as the dock's fans close), so do Escape and a turn of the screen,
// and the first trip when it points at something under it (07b-first-trip.js tutTip)
function hudCardOpen(on){ on = !!on; if (hudCard === on) return; hudCard = on; renderHud(); }
// (not a touch in the phone over it: its «?» opened a handbook page there, and ‹ closes the phone back to the card, OV8)
document.addEventListener('pointerdown', e => { if (hudCard && !hud.contains(e.target) && !e.target.closest('#phone')) hudCardOpen(false); }, true);
document.addEventListener('keydown', e => { if (e.key === 'Escape' && hudCard) hudCardOpen(false); });
window.addEventListener('resize', () => { if (hudCard) hudCardOpen(false); });
// (D6: the box or the strip follows the way the screen stands, at once and not on the next tick: the sheet upright starts under the strip)
if (HUDUP && HUDUP.addEventListener) HUDUP.addEventListener('change', () => { if (S && S.boat) renderHud(); });
// the status box and the little chart each fold to a strip (S.settings.hudMin, plotMin), and «Vis HUD» in the settings takes them all
// The compass rose on the chart plotter (07.12.2026, a player's wish on Discord: «Er det mulig å få kompass ved navigasjonsskjermen
// (kartet)?»). The chart's «up» is the grid's north (UTM 33), which is true north only near 15° E: the rose is turned to true north where
// the chart is looked at (gridGamma at the view's centre, some 14° in Varanger and -8° in Rogaland), and the needle is the way the bow
// points. Built once; only the two turns are set, and only when they have moved a fifth of a degree.
const CROSE = {el:null, g:NaN, h:NaN};
function chartRose(hd){
  const el = CROSE.el || (CROSE.el = $('chartRose')); if (!el) return;
  if (!el.firstChild){ const tk = [45, 90, 135, 180, 225, 270, 315].map(a => '<line x1="36" y1="' + (a % 90 ? 9 : 7) + '" x2="36" y2="' + (a % 90 ? 12 : 14) + '" transform="rotate(' + a + ' 36 36)" stroke="#cfe6f2" stroke-width="' + (a % 90 ? 1 : 1.8) + '"/>').join('');
    el.innerHTML = '<svg viewBox="0 0 72 72"><circle cx="36" cy="36" r="33" fill="rgba(8,20,30,.78)" stroke="#3b6f8c" stroke-width="1.4"/><g id="crN">' + tk + '<path d="M36 5 L40.5 15 L31.5 15 Z" fill="#ff5a5f"/><text x="36" y="26" text-anchor="middle" font-size="10" font-weight="700" fill="#f2fbf7" font-family="sans-serif">N</text></g>' +
      '<g id="crH"><path d="M36 14 L41 44 L36 39 L31 44 Z" fill="#ffd166" fill-opacity=".9" stroke="#0a1620" stroke-width="1" stroke-linejoin="round"/></g><circle cx="36" cy="36" r="2" fill="#0a1620"/></svg>'; }
  let g = 0; try { g = gridGamma({x:view.cx, y:view.cy}) || 0; } catch (e){ g = 0; }
  const h = (hd || 0) * 180 / Math.PI;
  if (!(Math.abs(g - CROSE.g) < 0.2)){ CROSE.g = g; const n = el.querySelector('#crN'); if (n) n.setAttribute('transform', 'rotate(' + (-g).toFixed(1) + ' 36 36)'); }
  if (!(Math.abs(h - CROSE.h) < 0.2)){ CROSE.h = h; const k = el.querySelector('#crH'); if (k) k.setAttribute('transform', 'rotate(' + h.toFixed(1) + ' 36 36)'); }
}
// away (hudOff): the status box, the little chart, its GPS strip and the compass. hudstrip and hudcard say what the box is right now
// (renderHud: upright it is always the strip); without them the classes stand as they are
function hudClasses(stripOn, cardOn){
  const st = S.settings || {}, c = document.body.classList, set = (k, v) => { if (v !== undefined && c.contains(k) !== !!v) c.toggle(k, !!v); };
  set('hudmin', st.hudMin); set('plotmin', st.plotMin); set('hudoff', st.hudOff); set('hudstrip', stripOn); set('hudcard', cardOn);
}
function hudFold(which){
  if (which === 'hud'){ S.settings.hudMin = !S.settings.hudMin; hudCard = false; } else S.settings.plotMin = !S.settings.plotMin;
  save(); renderHud(); if (typeof renderGPS === 'function') renderGPS();
}
$('plotMin').addEventListener('click', e => { e.stopPropagation(); hudFold('plot'); });
