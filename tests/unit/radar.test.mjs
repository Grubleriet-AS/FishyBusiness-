// The radar (steg 181, core/12r-radar.js; docs/planer/radar.md): which radar a boat has, how far it sees a vessel, the land along a
// bearing with its shadow, the targets it sees with the plot (the ARPA's alarm), and rule 19 e and the safe speed with and without it
// (sjøveisreglene FOR-1975-12-01-5: 6 b iv and vi, 7 b, 19 e).
export default function (t){
  const K = t.K; K.set('S', K.newState());
  const NM = K.NM, R = Math.PI / 180;

  // ---- which radar: the bought ones where they fit, the open array first, the ship's own from 21 m ----
  t.eq(K.radarKind({}, 'sjark'), null, 'ingen radar uten kjøpt radar på en sjark');
  t.eq(K.radarKind({radar:true}, 'sjark'), 'radar', 'kuppelen på sjarken (styrhus, under 12 m)');
  t.eq(K.radarKind({radar:true}, 'trebat'), null, 'kuppelen passer ikke på den åpne trebåten, så den gir ingen radar');
  t.eq(K.radarKind({radar:true, radarA:true}, 'breisjark'), 'radarA', 'den åpne antennen før kuppelen');
  t.eq(K.radarKind({radarA:true}, 'kyst15'), 'radarA', 'åpen antenne på 14,99 m');
  t.eq(K.radarKind({}, 'autoliner'), 'ship', 'havbåten har sin egen radar som en del av skipet');
  t.eq(K.radarKind({}, 'kyst21'), null, 'kystbåten på 21 m kan få åpen antenne, så hun har ingen av seg selv');

  // ---- how far: the small boat far under the scale (6 b iv), the open array further than the dome, a big ship further than a small ----
  const d10 = K.radarSeesKm('radar', 10), a10 = K.radarSeesKm('radarA', 10);
  t.near(d10, 2.5 * NM, 0.01, 'kuppelen ser en båt på 10 m på 2,5 nm');
  t.ok(a10 > d10, 'den åpne antennen ser lenger enn kuppelen');
  t.ok(K.radarSeesKm('radar', 60) > d10 && K.radarSeesKm('radar', 60) <= K.radarRangeKm('radar') + 1e-9, 'et stort skip ses lenger, men aldri utenfor skalaen');
  t.ok(K.radarSeesKm('radar', 4) < d10, 'en liten båt ses kortere');
  t.near(K.radarHorizonKm(4, 4), 2.21 * 4 * NM, 1e-9, 'radarhorisonten: 2,21 nm × (√h + √ht)');
  t.eq(K.radarSeesKm('ingen', 10), 0, 'ingen radar ser ingenting');

  // ---- one bearing: the face of the first land echoes, the land behind it is in its shadow ----
  // land from 2 to 3 km north of the boat, and again from 4 to 6 km
  const land = q => (q.y <= -2 && q.y >= -3) || (q.y <= -4 && q.y >= -6);
  const sp = K.radarSpoke({x:0, y:0}, 0, 9.6, land), step = 9.6 / K.RADAR.bins, on = [...sp.e].map((v, i) => v ? i : -1).filter(i => i >= 0);
  t.ok(on.length > 0 && on.length <= K.RADAR.face, 'kysten forut gir ekko, høyst ' + K.RADAR.face + ' steg dypt');
  t.near(on[0] * step, 2, step * 1.01, 'ekkoet begynner der landet begynner (2 km)');
  t.ok(on.every(i => (i + 0.5) * step <= 3.01), 'landet bak (4–6 km) ligger i skyggen og gir ikke ekko');
  t.near(sp.sh, 2, step * 1.01, 'skyggen begynner ved kysten');
  const sp2 = K.radarSpoke({x:0, y:0}, 90 * R, 9.6, land);
  t.ok([...sp2.e].every(v => !v) && sp2.sh === Infinity, 'mot øst er det ikke land: ingen ekko, ingen skygge');

  // ---- the targets: within range, out of the shadow, with the plot; the ARPA's alarm ----
  const A = {p:{x:0, y:0}, hd:0, cog:0, v:8, cls:'pow', L:10};
  const head = {id:'a', p:{x:0, y:-3}, hd:Math.PI, cog:Math.PI, v:8, L:10};     // straight ahead, head-on, 3 km
  const far = {id:'b', p:{x:0, y:-6}, hd:0, cog:0, v:0, L:10};                    // 6 km: beyond what the dome sees a 10 m boat at
  const behind = {id:'c', p:{x:0, y:3}, hd:0, cog:0, v:8, L:10};                  // astern, same course and speed: no risk
  const hidden = {id:'d', p:{x:1, y:0}, hd:0, cog:0, v:5, L:10, hidden:true};
  let T = K.radarTargets(A, [head, far, behind, hidden], 'radar', null, 1);
  t.eq(T.map(q => q.id).sort(), ['a', 'c'], 'kuppelen ser de to innen 4,6 km, ikke den på 6 km og ikke en skjult');
  const ta = T.find(q => q.id === 'a'), tc = T.find(q => q.id === 'c');
  t.ok(ta.risk && K.radarDanger(ta, 10), 'den møtende med CPA 0 og TCPA foran gir alarm');
  t.ok(!tc.risk && !K.radarDanger(tc, 10), 'den som går samme kurs og fart akterut, gir ingen alarm');
  t.ok(!K.radarDanger(ta, ta.tcpa - 0.1), 'utenfor vinduet ingen alarm ennå');
  T = K.radarTargets(A, [head, far], 'radarA', null, 1);
  t.eq(T.length, 2, 'den åpne antennen ser også båten på 6 km');
  T = K.radarTargets(A, [head], 'radar', b => Math.abs(b) < 0.05 ? 2 : Infinity, 1);
  t.eq(T.length, 0, 'en båt bak land (skyggen fra 2 km) ses ikke');

  // ---- whether the radar sees one vessel (Autonav's rule 19): within the range and no land between ----
  const islet = q => q.y < -0.9 && q.y > -1.1 && Math.abs(q.x) < 0.2;   // an islet 1 km north of the boat
  t.ok(K.radarSeesTarget('radar', {x:0, y:0}, {p:{x:0, y:-3}, L:10}, 1, () => false), 'åpent hav: kuppelen ser båten på 3 km');
  t.ok(!K.radarSeesTarget('radar', {x:0, y:0}, {p:{x:0, y:-3}, L:10}, 1, islet), 'holmen mellom dem: radaren ser henne ikke (6 b iv, 7 c)');
  t.ok(K.radarSeesTarget('radar', {x:0, y:0}, {p:{x:1, y:-3}, L:10}, 1, islet), 'holmen ligger ikke på linja mot en båt lenger øst');
  t.ok(!K.radarSeesTarget('radar', {x:0, y:0}, {p:{x:0, y:-6}, L:10}, 1, () => false), 'utenfor rekkevidden for en båt på 10 m');
  t.ok(K.radarSeesTarget('radar', {x:0, y:0}, {p:{x:0, y:-3}, L:10}, 1, q => Math.hypot(q.x, q.y + 3) < 0.05), 'kaia hun ligger ved (de siste 60 m) skygger ikke');

  // ---- the seabird flocks on the radar (steg 182): the open array sees them further than the dome, the big ones a little further ----
  const fl = (x, y, n) => ({id:'f' + x + y, p:{x, y}, n, str:0.5});
  const FL = [fl(0, -3, 40), fl(0, -8, 40), fl(0, -10.5, 120)];
  t.eq(K.radarFlocks('radar', {x:0, y:0}, FL, null, 1).map(f => f.id), ['f0-3'], 'kuppelen ser flokken på 3 km, ikke de på 8 og 10,5 km (2,5 nm)');
  t.eq(K.radarFlocks('radarA', {x:0, y:0}, FL, null, 1).length, 3, 'den åpne antennen ser alle tre (6 nm, den store flokken lenger)');
  t.eq(K.radarFlocks('radarA', {x:0, y:0}, FL, () => 2, 1).length, 0, 'bak land: ingen');

  // ---- rule 19 e: without the radar a fog signal ahead slows her; with it only when the plot shows a risk ----
  const Rp = (cpa, rng, lim = 120) => ({cpa, rng, lim});
  t.ok(K.sjvE19Hit(Rp(140, 2000), true, false), 'uten radar: tåkesignal forut og CPA 140 m (over grensa 120): minste styrefart');
  t.ok(!K.sjvE19Hit(Rp(140, 2000), true, true), 'med radar: CPA over grensa, ingen fare, ingen minste styrefart (19 e «Unntatt når …»)');
  t.ok(K.sjvE19Hit(Rp(80, 2000), true, true), 'med radar: CPA under grensa, fare: minste styrefart');
  t.ok(K.sjvE19Hit(Rp(40, 800), false, true) && K.sjvE19Hit(Rp(40, 800), false, false), 'nærsituasjonen hun ikke kan unngå: med og uten radar');
  t.ok(!K.sjvE19Hit(Rp(80, 2000), false, false), 'uten tåkesignal og langt unna: ingenting');

  // ---- the safe speed's distance: the radar's range for a small boat when that is further than she sees (6 b iv, vi) ----
  t.eq(K.sjvSeenSafeM(1.2, null), 1200, 'uten radar: sikten');
  t.near(K.sjvSeenSafeM(1.2, 'radar'), 2.5 * NM * 1000, 0.01, 'med kuppel: der den ser en liten båt');
  t.eq(K.sjvSeenSafeM(20, 'radar'), 20000, 'i klart vær: sikten, når den er lenger');

  // ---- R3 (steg 183): the pole buoys' radar reflectors, under a boat's echo, shorter in a rough sea (sea clutter, rule 6 b iii) ----
  const rd = K.radarReflKm('radar', 1), ra = K.radarReflKm('radarA', 1), rs = K.radarReflKm('ship', 1);
  t.ok(rd > 0 && rd < K.radarSeesKm('radar', 10), 'kuppelen ser bøyestanga kortere enn en båt på 10 m (' + (rd / NM).toFixed(2) + ' nm)');
  t.ok(ra > rd && rs >= ra, 'den åpne antennen ser bøyestanga lenger enn kuppelen, skipets egen radar lengst');
  t.ok(K.radarReflKm('radar', 5) < 0.7 * rd, 'i 5 m sjø drukner stanga i sjøekkoet nær båten');
  t.eq(K.radarReflKm('ingen', 1), 0, 'ingen radar ser ingen stang');
  t.ok(K.radarSeesBuoy('radar', {x:0, y:0}, {x:0, y:-0.9 * rd}, 1, 1, () => false), 'åpent hav: stanga innen rekkevidden ses');
  t.ok(!K.radarSeesBuoy('radar', {x:0, y:0}, {x:0, y:-1.1 * rd}, 1, 1, () => false), 'utenfor rekkevidden: ikke');
  t.ok(!K.radarSeesBuoy('radar', {x:0, y:0}, {x:0, y:-2}, 1, 1, islet), 'holmen mellom: ikke');
  t.ok(K.radarSeesBuoy('radarA', {x:0, y:0}, {x:0, y:-1.1 * rd}, 1, 1, () => false), 'den åpne antennen ser den kuppelen ikke når');

  // the buoys in the picture: both ends of the gear in the sea, a set that drifts where it drifts, not one that is lost for good
  const SETS = [
    {id:'g1', kind:'garn', a:{x:0, y:-1}, b:{x:0.5, y:-1}},                                    // own nets 1 km north
    {id:'g2', kind:'line', a:{x:0, y:-9}, b:{x:0.5, y:-9}},                                    // beyond the range
    {id:'g3', kind:'garn', a:{x:-1, y:0}, b:{x:-1, y:0.3}, lost:5},                            // lost for good (the ice, or the drift ended)
    {id:'g4', kind:'teine', a:{x:1, y:1}, b:{x:1.2, y:1}, lost:5, drift:{t0:5, a:{x:2, y:0}, b:{x:2.2, y:0}}}];  // adrift east
  const B = K.radarBuoys('radar', {x:0, y:0}, SETS, null, 1, 1);
  t.eq(B.length, 4, 'fire stenger: begge ender av garna og av teinene som driver');
  t.ok(B.every(q => q.id !== 'g2' && q.id !== 'g3'), 'ikke lina utenfor rekkevidden, ikke det som er tapt for godt');
  t.ok(B.filter(q => q.id === 'g4').every(q => q.drift && Math.abs(q.p.y) < 1e-9 && q.p.x >= 2), 'teinene som driver, står der de har drevet, ikke der de sto');
  t.eq(K.radarBuoys('radar', {x:0, y:0}, SETS, b => Math.abs(b) < 0.3 ? 0.5 : Infinity, 1, 1).filter(q => q.id === 'g1').length, 1, 'bak land i nord: bare enden lenger øst (utenfor skyggens sektor)');

  // ---- R4 (steg 184): the precipitation as echoes. The field round the boat (radarWxField) from the weather at the boat, frozen and
  // carried with the wind (what lies upwind is what comes), the showers' pattern carried with it; it hides what lies in and behind it ----
  const P0 = {x:0, y:0}, W12 = {pr:() => 0.6, w:12, dir:270, snow:false};   // steady rain, wind from the west (grid) 12 m/s
  const F0 = K.radarWxField(P0, 1000, 11, 1, W12);
  t.ok(F0 && F0.G >= 32 && F0.cell >= 0.2 && F0.cell <= 0.6, 'feltet: et rutenett på noen hundre meter per celle (' + (F0 && F0.cell * 1000).toFixed(0) + ' m)');
  const lit = F => { let n = 0; for (const v of F.v) if (v > 0) n++; return n / F.v.length; };
  t.ok(lit(F0) > 0.5, 'jevnt regn: mesteparten av feltet gir ekko (' + (lit(F0) * 100).toFixed(0) + ' %)');
  const Fd = K.radarWxField(P0, 1000, 11, 1, {...W12, pr:() => 0});
  t.eq(lit(Fd), 0, 'oppholdsvær: ingen ekko');
  const Fl = K.radarWxField(P0, 1000, 11, 1, {...W12, pr:() => 0.22});
  t.ok(lit(Fl) > 0.03 && lit(Fl) < 0.6 * lit(F0), 'lett nedbør: flekkete, færre celler med ekko (' + (lit(Fl) * 100).toFixed(0) + ' %)');
  const mean = F => { let s = 0, n = 0; for (const v of F.v) if (v > 0){ s += v; n++; } return n ? s / n : 0; };
  t.ok(mean(Fl) < 0.7 * mean(F0), 'og svakere der det er ekko');
  const Fs = K.radarWxField(P0, 1000, 11, 1, {...W12, snow:true});
  t.ok(mean(Fs) < 0.8 * mean(F0), 'snø gir svakere ekko enn regn (isens dielektriske faktor, 0,18 mot vannets 0,93)');
  // a front: dry until H 1000.5, then rain. From the west at 12 m/s (43 km/h) it is about 21 km off now: nothing inside 11 km; 18 minutes
  // later it has come 13 km closer and stands in the west of the picture, not in the east
  const front = {...W12, pr:H => H >= 1000.5 ? 0.9 : 0};
  const Ff0 = K.radarWxField(P0, 1000, 11, 1, front), Ff1 = K.radarWxField(P0, 1000.3, 11, 1, front);
  const side = (F, west) => { let n = 0; for (let j = 0; j < F.G; j++) for (let i = 0; i < F.G; i++){ const x = F.x0 + (i + 0.5) * F.cell; if ((west ? x < -3 : x > 3) && F.v[j * F.G + i] > 0) n++; } return n; };
  t.eq(side(Ff0, true) + side(Ff0, false), 0, 'fronten er utenfor bildet ennå');
  t.ok(side(Ff1, true) > 20 && side(Ff1, false) === 0, '18 spillminutter senere står den i vest, på vei inn (' + side(Ff1, true) + ' celler), ikke i øst');
  // the showers move with the wind: the pattern a few game minutes later is the same pattern carried downwind (east)
  const Wsh = {...W12, pr:() => 0.35}, Fa = K.radarWxField(P0, 1000.2, 11, 1, Wsh), Fb = K.radarWxField(P0, 1000.3, 11, 1, Wsh);
  let best = -1, bs = 0;
  for (let s = -6; s <= 12; s++){ let c = 0; for (let j = 0; j < Fa.G; j++) for (let i = 12; i < Fa.G - 12; i++) c += Fa.v[j * Fa.G + i] * Fb.v[j * Fa.G + i + s]; if (c > bs){ bs = c; best = s; } }
  const want = 12 * 3.6 * 0.1 / Fa.cell;
  t.near(best, want, 1.6, 'bygene flytter seg med vinden: ' + (best * Fa.cell).toFixed(2) + ' km østover på seks spillminutter (vinden ' + (want * Fa.cell).toFixed(2) + ')');
  // the wind turns under the showers (from the west until H 1000.25, then from the north): the showers of a window keep the wind they
  // began with, so they go on east at an even pace and do not slide south when the wind turns (the kontroll of steg 184)
  const turn = {pr:() => 0.35, snow:false, wf:H => H < 1000.25 ? {w:12, dir:270} : {w:12, dir:0}};
  const Ta = K.radarWxField(P0, 1000.2, 11, 1, turn), Tb = K.radarWxField(P0, 1000.3, 11, 1, turn);
  let tb = null, ts = 0;
  for (let sy = -10; sy <= 10; sy++) for (let sx = -10; sx <= 10; sx++){ let c = 0;
    for (let j = 10; j < Ta.G - 10; j++) for (let i = 10; i < Ta.G - 10; i++) c += Ta.v[j * Ta.G + i] * Tb.v[(j + sy) * Ta.G + i + sx];
    if (c > ts){ ts = c; tb = [sx, sy]; } }
  t.ok(Math.abs(tb[0] * Ta.cell - 4.32) < 0.8 && Math.abs(tb[1] * Ta.cell) < 0.8, 'vinden snur: bygene går jevnt videre østover og glir ikke sørover (' + (tb[0] * Ta.cell).toFixed(2) + ' km øst, ' + (tb[1] * Ta.cell).toFixed(2) + ' km sør)');
  // the dome and the open array see the rain differently far
  t.ok(K.radarRainKm('radarA', 0.5) > 1.3 * K.radarRainKm('radar', 0.5), 'den åpne antennen ser regnet lenger enn kuppelen');
  t.ok(K.radarRainKm('radar', 1) > K.radarRainKm('radar', 0.2), 'kraftig nedbør ses lenger enn lett');
  // heavy rain near the boat hides what is in and behind it (rule 6 b iii): a pole 1.5 km off and a 10 m boat 2.5 km off in heavy rain
  // are hidden from the dome; without rain they are seen; the open array (narrower beam, less rain clutter) sees the boat through it
  const Fh = K.radarWxField(P0, 1000, 11, 1, {...W12, pr:() => 1}), Fn = K.radarWxField(P0, 1000, 11, 1, {...W12, pr:() => 0});
  const pole = {x:0, y:-1.5}, boat = {x:0, y:-2.5};
  t.ok(K.radarWxAt(Fh, pole) > 0.6 && K.radarWxAt(Fh, boat) > 0.6, 'kraftig regn der de står');
  t.ok(!K.radarWxHide('radar', Fn, P0, pole, 1, K.RADAR.refl) && !K.radarWxHide('radar', Fn, P0, boat, 1, 10), 'uten regn: stanga og båten ses');
  t.ok(K.radarWxHide('radar', Fh, P0, pole, 1, K.RADAR.refl), 'i kraftig regn skjuler regnet bøyestanga (6 b iii)');
  t.ok(K.radarWxHide('radar', Fh, P0, boat, 1, 10), 'og en liten båt for kuppelen');
  t.ok(!K.radarWxHide('radarA', Fh, P0, {x:0, y:-1.2}, 1, 10), 'den åpne antennen ser båten gjennom regnet nærmere (smalere stråle, mindre regnekko)');
  t.ok(K.radarWxPath(Fh, P0, boat, 1) < K.radarWxPath(Fn, P0, boat, 1) && K.radarWxPath(Fn, P0, boat, 1) === 1, 'regnet på veien demper ekkoet bak (X-båndet, ITU-R P.838)');
  t.eq(K.radarTargets(A, [{id:'r', p:boat, hd:0, cog:0, v:0, L:10}], 'radar', null, 1, Fh).length, 0, 'radarTargets: båten i regnet males ikke');
  t.eq(K.radarTargets(A, [{id:'r', p:boat, hd:0, cog:0, v:0, L:10}], 'radar', null, 1, Fn).length, 1, 'uten regn males hun');
  t.eq(K.radarBuoys('radar', P0, [{id:'w', a:pole, b:{x:0.1, y:-1.5}}], null, 1, 1, Fh).length, 0, 'radarBuoys: stengene i regnet males ikke');
  // heavy rain round the boat only (a band about 2.6 km each way along the wind), a 10 m boat 5.5 km east in the dry behind it: the
  // open array sees her at 6.5 km in clear air, but the rain on the way takes so much that she is beyond its reach
  const band = {pr:H => Math.abs(H - 1000) < 0.06 ? 1 : 0, w:12, dir:270, snow:false}, Fb2 = K.radarWxField(P0, 1000, 11, 1, band), lee = {x:5.5, y:0};
  t.ok(K.radarWxAt(Fb2, {x:0, y:0}) > 0.6 && K.radarWxAt(Fb2, lee) === 0, 'kraftig regn rundt båten, opphold der båten bak står');
  t.ok(!K.radarWxHide('radarA', Fn, P0, lee, 1, 10, K.radarSeesKm('radarA', 10)), 'uten regn ser den åpne antennen båten på 5,5 km');
  t.ok(K.radarWxHide('radarA', Fb2, P0, lee, 1, 10, K.radarSeesKm('radarA', 10)), 'med regnet rundt båten er hun skjult bak det (dempingen på veien), selv i opphold der hun står');

  // ---- the drift: the gear goes with the wind (its anchors dragging) and the current, and stops at land ----
  const st = K.gearDriftStep({x:0, y:0}, {x:0.4, y:0}, 15, 270, {x:0, y:0}, 1, () => false);
  t.near(st.a.x, K.GDRIFT.lee * 15 * 3.6, 1e-9, 'vind fra vest 15 m/s: driver øst ' + (K.GDRIFT.lee * 15 * 3.6).toFixed(2) + ' km i timen');
  t.near(st.a.y, 0, 1e-9, 'ikke nord eller sør');
  const sc = K.gearDriftStep({x:0, y:0}, {x:0.4, y:0}, 0, 0, {x:0, y:0.5}, 1, () => false);
  t.near(sc.b.y, K.GDRIFT.cur * 0.5 * 3.6, 1e-9, 'strømmen sørover 0,5 m/s tar den med seg');
  t.eq(K.gearDriftStep({x:0, y:0}, {x:0.4, y:0}, 15, 270, {x:0, y:0}, 1, q => q.x > 0.6), null, 'land der den ville drevet: den blir stående');

  // ---- lost in the weather: it drifts from where it stood; found by the radar it is gear in the sea again ----
  K.set('S', K.newState()); K.ensureFleet(); const S = K.get('S'); S.t = 6000;
  S.boat.type = 'sjark'; S.boat.status = 'sailing'; S.equip = S.equip || {}; S.equip.radar = true; K.storeVessel(K.curVessel());
  const g = {id:'gx', vid:S.cur, kind:'garn', n:10, a:{x:0, y:-1}, b:{x:0.5, y:-1}, tSet:S.t, depth:50, acc:{}, dead:0, lost:null, rep:false, warn:0, cond:0.8};
  S.sets = [g]; K.tripOf(S.boat).lostKr = 0;
  K.gearAdrift(g, 9000);
  t.ok(g.lost === S.t && g.drift && g.drift.t0 === S.t, 'tapt i været: tapt som før, men driver');
  t.eq(K.mySets().length, 0, 'uten funn er det tapt som før (ikke i lista over redskap i sjøen)');
  t.eq(K.tripOf(S.boat).lostKr, 9000, 'tapet føres på turen som før');
  g.drift.a = {x:3, y:-1}; g.drift.b = {x:3.5, y:-1};
  S.boat.pos = {x:3.2, y:-1 + 1.3 * K.radarReflKm('radar', 0) * K.gridScale({x:3.2, y:-1})};   // beyond its reach in the calmest sea
  t.eq(K.radarGearScan(() => false), 0, 'utenfor rekkevidden finner radaren ingenting');
  S.equip.radar = false; S.boat.pos = {x:3.2, y:-0.5}; S.t += K.RADAR.notice;
  t.ok(!K.fleetRadar(), 'ingen radar i rederiet');
  t.eq(K.radarGearScan(() => false), 0, 'uten radar finner den ingenting, selv rett ved (som før)');
  S.equip.radar = true; t.ok(K.fleetRadar(), 'radar i rederiet');
  S.t -= K.RADAR.notice; t.eq(K.radarGearScan(() => false), 0, 'ikke i de første ' + K.RADAR.notice + ' minuttene: det må ha drevet fra plassen før ekkoet sier noe');
  S.t += K.RADAR.notice;
  t.eq(K.radarGearScan(() => false), 1, 'med radar innen rekkevidden: funnet');
  t.ok(!g.lost && !g.drift && g.found === S.t, 'funnet: redskap i sjøen igjen');
  t.ok(Math.abs(g.a.x - 3) < 1e-9 && Math.abs(g.b.x - 3.5) < 1e-9, 'der det drev til, ikke der det sto');
  t.eq(K.mySets().length, 1, 'i lista over redskap i sjøen, kan trekkes');
  t.eq(K.tripOf(S.boat).lostKr, 0, 'tapet er tatt av turen igjen');
  t.ok(g.cond < 0.8, 'garna er filtret av driften');

  // ---- the deadline: the buoys go under after GDRIFT.life hours, and it is lost for good ----
  const G0 = K.GROUNDS[0].p;   // (a real ground off Senja, so the weather, the current and the land are the game's own)
  const h = {id:'gy', vid:S.cur, kind:'line', lk:'hyse', n:4, a:{x:G0.x, y:G0.y}, b:{x:G0.x + 0.3, y:G0.y}, tSet:S.t, depth:50, acc:{}, dead:0, lost:null, rep:false, warn:0};
  S.sets.push(h); K.gearAdrift(h, 100);
  const d0 = {x:h.drift.a.x, y:h.drift.a.y}; K.gearDriftHour(h, S.t / 60, () => false);   // (open sea: the unit tests have no map packs)
  t.ok(Math.hypot(h.drift.a.x - d0.x, h.drift.a.y - d0.y) > 0, 'en time med vær og strøm flytter endene (' + (h.drift.km * 1000).toFixed(0) + ' m)');
  t.ok(h.drift && Math.abs(h.a.x - G0.x) < 1e-9 && Math.abs(h.a.y - G0.y) < 1e-9, 'mens det driver, står det i kartet der det sto (siste kjente posisjon)');
  S.t += K.GDRIFT.life * 60; K.gearDriftHour(h, S.t / 60, () => false);
  t.ok(h.lost && !h.drift, 'etter fristen er bøyestengene borte: tapt for godt');
  S.boat.pos = {x:G0.x + 0.1, y:G0.y}; t.eq(K.radarGearScan(() => false), 0, 'og radaren finner det ikke lenger');
}
