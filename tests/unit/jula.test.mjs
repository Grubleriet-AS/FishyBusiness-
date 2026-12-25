// Christmas on the coast (steg 277, core/05c-air.js JULA): the real Norwegian clock decides when the lights are up, when the snow lies and
// when Santa passes; every boat sees him in the same minute, wherever she is; and nothing the game reckons with changes.
export default function (t){
  const K = t.K, st = K.newState(); K.set('S', st);
  const J = K.JULA, cet = (y, m, d, h, mi = 0, s = 0) => Date.UTC(y, m - 1, d, h - 1, mi, s), hOf = ms => (ms - K.WORLD_T0) * K.GAME_RATE / 3600000 + (K.EPOCH_WORLD - K.EPOCH) / 36e5;   // (the tests' clock has a date of its own)
  J.off = false; J.at = null; if (!('fmt' in globalThis)) globalThis.fmt = (x, d) => (+x || 0).toFixed(d).replace('.', ',');   // (the UI's, ui/02-format-state.js)

  // ---- the days, on the real Norwegian clock ----
  t.ok(K.julaOn(cet(2026, 12, 23, 12)), 'pynten er oppe lille julaften');
  t.ok(K.julaOn(cet(2027, 1, 3, 23, 59)), 'pynten står ut 3. januar');
  t.ok(!K.julaOn(cet(2027, 1, 4, 0, 0)), 'pynten er borte 4. januar kl. 00');
  t.ok(!K.julaOn(cet(2026, 12, 1, 12)) && !K.julaOn(cet(2027, 12, 24, 12)), 'ikke før den kom, og ikke neste jul av seg selv');
  t.ok(!K.julaSnow(cet(2026, 12, 23, 23, 59)) && K.julaSnow(cet(2026, 12, 24, 0)) && K.julaSnow(cet(2026, 12, 26, 23, 59)) && !K.julaSnow(cet(2026, 12, 27, 0)), 'snøen ligger 24., 25. og 26. desember');
  t.ok(!K.julaBells(cet(2026, 12, 24, 16, 59, 59)) && K.julaBells(cet(2026, 12, 24, 17)) && K.julaBells(cet(2026, 12, 24, 17, 4, 59)) && !K.julaBells(cet(2026, 12, 24, 17, 5)), 'klokkene ringer julaften kl. 17 i fem minutter');

  // ---- the passes ----
  const T0 = J.trips[0], at = (ms, p, run) => K.julaSleigh(ms, run || {i:J.trips.findIndex(q => ms >= q.ms && ms < q.ms + 180e3), p0:p, side:1, dc:0, alt:0});
  t.eq(T0.ms, cet(2026, 12, 24, 19), 'første tur er julaften kl. 19 norsk tid');
  t.ok(Math.cos((T0.crs - 180) * Math.PI / 180) > 0.9, 'og den går sørover');
  const mid = T0.ms + J.lead * 1000, bodo = K.P(67.28, 14.37), bergen = K.P(60.4, 5.3), vardo = K.P(70.37, 31.1);
  const near = [bodo, bergen, vardo].map(p => { const s = at(mid, p); return s ? K.dist(s.p, p) : null; });
  t.ok(near.every(d => d != null && Math.abs(d - near[0]) < 0.01), 'Bodø, Bergen og Vardø har ham nærmest i samme sekund, like langt unna');
  t.ok(near[0] > 0.8 && near[0] < 2, 'og da er han mellom 0,8 og 2 km fra båten (' + near[0].toFixed(2) + ')');
  t.ok(at(mid, bodo).alt > 80 && at(mid, bodo).alt < 200, 'lavt nok til å ses');
  const sec = []; for (let s = 0; s < 180; s++) if (at(T0.ms + s * 1000, bodo)) sec.push(s);
  t.eq(sec.length, sec[sec.length - 1] - sec[0] + 1, 'han er på himmelen i ett strekk');
  t.ok(sec.length >= 90 && sec.length <= 110, 'i rundt hundre sekunder (' + sec.length + ')');
  t.ok(sec[0] >= 30, 'VHF-meldingen kommer minst et halvt minutt før han er å se (' + sec[0] + ' s)');
  t.near(at(T0.ms + sec[0] * 1000, bodo).v, 480, 15, 'han kommer inn i 480 knop');
  t.ok(at(mid, bodo).v < 60, 'og bremser ned over båten (' + at(mid, bodo).v.toFixed(0) + ' kn)');
  let jump = 0; for (let s = sec[0]; s < sec[sec.length - 1]; s++) jump = Math.max(jump, K.dist(at(T0.ms + s * 1000, bodo).p, at(T0.ms + s * 1000 + 1000, bodo).p));
  t.ok(jump < 1.5, 'uten hopp: høyst 1,5 km i sekundet (' + jump.toFixed(2) + ')');
  { const a = at(mid - 3000, bodo), b = at(mid + 3000, bodo), h = Math.atan2(b.p.x - a.p.x, -(b.p.y - a.p.y)), m = at(mid, bodo).hd; t.ok(Math.cos(h - m) > 0.99, 'sleden peker dit den flyr'); }

  // ---- the later ones: seldom, by night in the game, all while the lights are up ----
  t.ok(J.trips.length >= 5 && J.trips.length <= 10, 'noen få turer i alt (' + J.trips.length + ')');
  t.ok(J.trips.every(q => K.julaOn(q.ms) && K.julaOn(q.ms + 180e3)), 'alle mens pynten er oppe');
  const days = J.trips.slice(2).map(q => new Date(q.ms + 36e5).toISOString().slice(0, 10));
  t.eq(new Set(days).size, days.length, 'etter julaften høyst én om dagen');
  t.ok(J.trips.slice(1).every((q, i) => q.ms > J.trips[i].ms), 'turene står i rekkefølge');
  for (const [nm, p] of [['Vardø', vardo], ['Bodø', bodo], ['Bergen', bergen]]) t.ok(J.trips.every(q => K.sunAt(hOf(q.ms + J.lead * 1000), p).el < -3), 'sola er nede i ' + nm + ' på hver tur');

  // ---- the run: fixed to where the boat is when he comes, the same until he is gone; and the radar's target ----
  J.run = null;
  const r1 = K.julaRun(T0.ms + 5000, bodo), r2 = K.julaRun(mid, {x:bodo.x + 1, y:bodo.y});
  t.ok(r1 && r1 === r2, 'ruta ligger fast selv om båten flytter seg');
  t.ok(K.julaRun(mid, bergen) !== r1, 'men ikke når båten er en helt annen plass (byttet båt)');
  t.eq(K.julaRun(T0.ms - 1000, bodo), null, 'ingen rute før turen'); t.eq(K.julaRun(T0.ms + 200e3, bodo), null, 'ingen etter');
  // the aim: the side and the height with most of the pass in sight
  { const run = {i:0, p0:bodo, side:1, dc:0, alt:0}; const wall = (x, z) => x > bodo.x * 1000 + 300 ? 900 : 0;   // a wall of fells to the east
    K.julaAim(run, wall, mid); const s = at(mid, bodo, run); t.ok(s.p.x < bodo.x + 0.3, 'fjell i øst: han går vest for båten'); t.ok(run.aimed, 'og valget er gjort én gang'); }

  // ---- the radar's echo ----
  J.run = null;
  { const e = K.julaEcho(mid, bodo, 12, 1), f = K.julaEcho(T0.ms + sec[0] * 1000 + 500, bodo, 12, 1);
    t.ok(e && e.air && !e.risk && e.v === 480 && e.rng < 2 && e.id !== '_own', 'ekkoet: 480 knop, i lufta, ingen kollisjonsfare');
    t.eq(f, null, 'utenfor radarens rekkevidde er han ikke på skjermen'); t.eq(K.julaEcho(T0.ms - 5000, bodo, 48, 1), null, 'og ikke før han kommer');
    t.ok(!K.radarDanger(e, 1e9), 'radaren varsler ikke om fare for ham'); }

  // ---- the coast radio: once each, and not when it is old ----
  J.run = null;
  { const all = []; let a = cet(2026, 12, 24, 12); for (let m = a + 1000; m < cet(2027, 1, 4, 1); m += 1000 * 20){ for (const q of K.julaVhf(a, m)) all.push([m, q[2]]); a = m; }
    t.eq(all.length, 2, 'to meldinger i hele jula'); t.ok(Math.abs(all[0][0] - cet(2026, 12, 24, 17)) <= 20e3 && /klokkene/.test(all[0][1]), 'klokkene kl. 17'); t.ok(Math.abs(all[1][0] - T0.ms) <= 20e3 && /480 knop/.test(all[1][1]), 'og ekkoet kl. 19');
    t.eq(K.julaVhf(NaN, T0.ms + 10e3).length, 1, 'den som åpner spillet like etter, får den også'); t.eq(K.julaVhf(NaN, T0.ms + 10 * 60e3).length, 0, 'men ikke ti minutter etterpå'); }

  // ---- Kystposten ----
  { st.t = 200 * 1440; const list = ms => { J.at = ms; J.at0 = Date.now(); const L = K.pressJul(); J.at = null; return L; };
    t.eq(list(cet(2026, 12, 23, 12)).length, 0, 'ingen julesak før snøen'); const a = list(cet(2026, 12, 24, 12)); t.eq(a.length, 1, 'snøsaken 24. desember');
    t.near(st.t - a[0].t, 12 * 60 * 6, 2, 'datert da snøen kom, etter spillets klokke');
    t.eq(list(T0.ms + 60e3).length, 1, 'nissen står ikke i avisa før han har passert'); const b = list(T0.ms + 200e3); t.eq(b.length, 2, 'men like etter');
    t.ok(b.every(s => s.h.length === 2 && s.ing.length === 2 && s.body.every(q => q.length === 2 && q[0] && q[1]) && s.big && !s.me && s.t <= st.t), 'begge språk, stor sak, aldri datert fram i tid');
    t.eq(new Set(b.map(s => s.key)).size, 2, 'hver sin nøkkel'); t.eq(list(cet(2026, 12, 29, 12)).length, 0, 'gamle saker går ut av avisa');
    J.at = T0.ms + 200e3; J.at0 = Date.now(); t.ok(K.pressList(false).some(s => s.kind === 'jul') && !K.pressList(true).some(s => s.kind === 'jul'), 'på forsiden, ikke i lokalsidene'); J.at = null; }

  // ---- the parcels in the sea (steg 296) ----
  // (no maps here: a stand-in coast with a stripe of land every 5 km; the real one is held in the browser)
  const kyst = Q => { if (Q !== K) Q.set('S', Q.newState()); Q.set('farL', () => ({})); Q.set('isLandFar', p => (p.x % 5 + 5) % 5 < 2); Q.set('coastDistFar', p => { const u = (p.x % 5 + 5) % 5; return Math.max(0, Math.min(u - 2, 5 - u)); }); return Q; };
  t.eq(K.julaPakker(mid + 60e3, bodo, 40).length, 0, 'ingen pakker før kartet er inne'); const keepK = {}; for (const n of ['farL', 'isLandFar', 'coastDistFar']) keepK[n] = K.get(n); kyst(K);
  { const P = K.JULP, mids = J.trips.map(q => q.ms + J.lead * 1000), after = i => mids[i] + 60e3; delete st.jul;
    t.eq(K.julaTur(T0.ms - 1), -1, 'ingen pakker før første tur'); t.eq(K.julaTur(T0.ms + 30e3), -1, 'og ikke mens han er på vei'); t.eq(K.julaTur(after(0)), 0, 'de ligger der når han har passert'); t.eq(K.julaTur(J.trips[1].ms + 30e3), 0, 'til neste tur har passert');
    t.eq(K.julaTur(after(J.trips.length - 1)), J.trips.length - 1, 'også etter siste tur'); t.eq(K.julaTur(cet(2027, 1, 4, 0, 0)), -1, 'men ingen 4. januar');
    const spots = {Kristiansand:[58.05, 8.05], Bergen:[60.4, 5.15], Bodo:[67.28, 14.2], Finnsnes:[69.2, 17.9], Vardo:[70.4, 31.2]}, near = {};
    for (const n in spots){ const p = K.P(...spots[n]), L = near[n] = K.julaPakker(after(0), p, P.see); t.ok(L.length >= 4 && L.length <= 18, n + ': noen få pakker innen 40 km (' + L.length + ')'); t.ok(L.every(q => !K.get('isLandFar')(q.p) && K.dist(q.p, p) <= P.see), n + ': alle på sjøen');
      let lo = 1e9; for (const a of L) for (const c of L) if (a !== c) lo = Math.min(lo, K.dist(a.p, c.p)); t.ok(lo >= 6, n + ': aldri to ved siden av hverandre, minst 6 km mellom dem (' + lo.toFixed(1) + ')'); t.ok(L.every(q => !K.julaHavn(q.p, 4000)), n + ': og minst 4 km fra nærmeste havn, så man må ut og seile'); }
    const p = K.P(...spots.Bodo), ids = L => L.map(q => q.id + '@' + q.p.x.toFixed(4) + ',' + q.p.y.toFixed(4)).sort();
    t.eq(ids(kyst(t.fresh()).julaPakker(after(0), p, 40)), ids(near.Bodo), 'samme steder for alle spillere'); t.ok(ids(K.julaPakker(after(1), p, 40)).every(q => !ids(near.Bodo).includes(q)), 'nye steder etter neste tur');
    t.ok(near.Bodo.every(q => Math.abs(q.land - mids[0]) <= P.spread * 500), 'de lander mens han passerer');
    const q = near.Bodo[0], off = (dx, dy) => ({x:q.p.x + dx, y:q.p.y + dy}); t.eq((K.julaVed(after(0), off(-0.4, 0.02), off(0.4, 0.02), 10) || {}).id, q.id, 'en båt som går forbi 20 m unna, får den, også når den går langt på et sekund');
    t.ok(!K.julaVed(after(0), off(-0.4, 0.2), off(0.4, 0.2), 10), 'men ikke 200 m unna'); t.ok(!K.julaVed(q.land - 1000, off(0, 0), off(0, 0), 10), 'og ikke før den har landet');
    // the gift: only what there is room for
    J.at = after(0); J.at0 = Date.now(); const b = st.boat, set = (ice, fuel) => { b.ice = K.BOAT.iceCap - ice; b.fuel = K.BOAT.fuelCap - fuel; }, kinds = n => { const o = {}; for (let i = 0; i < 60; i++) o[K.julaGave(n + i).k] = 1; return Object.keys(o).sort().join(); };
    st.pgear = K.newPGear(); set(K.BOAT.iceCap, K.BOAT.fuelCap); t.eq(kinds('a'), K.BOAT.iceCap ? 'diesel,is' : 'diesel', 'uten line og teiner: is og drivstoff'); set(0, 0); t.eq(kinds('a'), 'kake', 'fullt om bord: pepperkaker'); st.pgear.lines.hyse.n = 1; t.eq(kinds('a'), 'agn', 'med line: agn');
    set(0, 6); let ok = true; for (let i = 0; i < 60; i++){ const g = K.julaGave('b' + i); if (g.k === 'diesel' && g.n > 6) ok = false; } t.ok(ok, 'aldri mer enn det er plass til'); t.eq(K.julaGave('b7'), K.julaGave('b7'), 'samme pakke gir det samme');
    // taken: at most three a trip, once each, no money
    set(K.BOAT.iceCap, K.BOAT.fuelCap); st.cash = 5000; const kr = st.cash, fu = b.fuel + (b.ice || 0) * 1e-9; let n = 0; for (const x of near.Bodo.concat(near.Bodo)) if (K.julaTa(x)) n++;
    t.eq(n, 3, 'høyst tre pakker per tur'); t.eq(st.jul.p.length, 3, 'og de tre står i lagringen'); t.eq(st.cash, kr, 'ingen penger'); t.ok(b.fuel + b.ice + Object.values(K.baitOf(st.pgear)).reduce((a, c) => a + c, 0) > fu, 'gaven er om bord');
    t.eq(K.julaPakker(after(0), p, 40).length, 0, 'etter tre er resten borte for deg'); t.ok(K.julaPakker(after(1), p, 40).length > 0, 'til neste tur'); t.ok(!K.julaTa(K.julaPakker(after(1), p, 40)[0]), 'en pakke fra en annen tur enn den som ligger ute, gis ikke'); J.at = null;
    // the way she has been: straight on, along the points passed, after a hop, and nothing for a route broken off or another boat
    { delete st.jul; const q0 = near.Bodo[0], q1 = near.Bodo[1], S0 = {plan:st.plan, trail:st.trail, status:b.status, port:b.port, pos:b.pos}, A = {x:q0.p.x - 9, y:q0.p.y}, E = {x:q1.p.x + 5, y:q1.p.y + 5}, W = [{...q0.p}, {...q1.p}, {...E, port:null}], N = W2 => W2.length;
      const route = () => { st.plan = {wps:W, idx:0}; b.status = 'sailing'; b.port = null; st.trail = [{...A, port:null}]; return K.julaFra(A); };
      let a = route(); t.eq(N(K.julaVei(a, {x:A.x + 0.3, y:A.y})), 2, 'rett fram siden sist'); t.eq(N(K.julaVei(a, {x:A.x + 5, y:A.y})), 2, 'også langt, på samme etappe'); st.plan = null; b.status = 'idle'; t.eq(N(K.julaVei(a, {x:A.x + 30, y:A.y})), 1, 'flyttet for hånd: bare der hun er');
      a = route(); st.plan = null; b.status = 'idle'; t.eq(N(K.julaVei(a, A)), 2, 'ruta avbrutt: ingenting på veien videre'); t.eq(N(K.julaVei(a, E)), 1, 'heller ikke om hun flyttes til enden av den');
      a = route(); st.plan = null; b.status = 'idle'; st.trail.push({...E, port:null}); const V = K.julaVei(a, E); t.eq(N(V), 5, 'hoppet til enden: hele ruta'); t.eq((K.julaPaa(after(0), V, 10) || {}).id, q0.id, 'og pakken på veien er med');
      a = route(); W[2].port = 'finnsnes'; b.status = 'port'; b.port = 'finnsnes'; st.plan = null; t.eq(N(K.julaVei(a, {x:E.x + 0.1, y:E.y})), 5, 'hoppet i havn: hele ruta'); a = route(); st.plan.idx = 1; t.eq(N(K.julaVei(a, q0.p)), 3, 'et punkt passert: gjennom det');
      a = route(); const cur = st.cur; st.cur = 'annen'; t.eq(N(K.julaVei(a, E)), 1, 'en annen båt i flåten: bare der den er'); st.cur = cur;
      t.eq(K.julaPaa(after(0), [A, {x:A.x, y:A.y + 0.1}], 10), null, 'ingenting der det ikke ligger noe');
      delete st.jul; J.at = after(1); J.at0 = Date.now(); t.ok(!K.julaTa(q0) && K.julaTa(q0, after(0)), 'tida borte: pakken som lå ute da'); K.julaTa(K.julaPakker(after(1), p, 40)[0]); t.ok(!K.julaTa(q1, after(0)), 'men aldri fra en tur før den hun har tatt fra'); J.at = null;
      Object.assign(st, {plan:S0.plan, trail:S0.trail}); Object.assign(b, {status:S0.status, port:S0.port, pos:S0.pos}); }
    K.JULPM.clear(); K.set('farL', () => null); t.eq(K.julaPakker(after(1), p, 40).length, 0, 'mens kartet hentes: ingen'); K.set('farL', () => ({})); delete st.jul; t.ok(K.julaPakker(after(1), p, 40).length > 0, 'og de kommer når det er inne');
    for (const n in keepK) K.set(n, keepK[n]); K.JULPM.clear(); }

  // ---- the nisse in the harbour ----
  { const HN = K.UNITA.map(U => [U.id, {x:U.o[0] / 1000, y:U.o[1] / 1000}]), D = [...Array(12)].map((_, i) => cet(2026, 12, 23 + i, 12)); delete st.jul; st.pgear = K.newPGear();
    t.ok(HN.length > 60 && K.julaHavn({x:56.04, y:53.6}, 1e9) && K.julaHavn(K.portById('finnsnes').p).id === 'finnsnes', 'han er i alle havnene, også Finnsnes, som har kai uten enhet');
    const all = D.map(d => HN.map(([id, p]) => K.julaNisse(id, p, d))), cnt = {}; for (const L of all) for (const N of L) cnt[N.k] = (cnt[N.k] || 0) + 1; t.ok(all.every(L => L.every(N => N && !N.found)), 'hver dag, i hver havn'); t.ok(cnt.tak && cnt.brygge && cnt.fyr, 'på tak, brygge og fyr (' + JSON.stringify(cnt) + ')');
    t.ok(HN.every((h, i) => all.every((L, d) => !d || L[i].r !== all[d - 1][i].r && (L[i].k !== all[d - 1][i].k || L[i].k === 'tak'))), 'et nytt sted hver dag'); t.ok(all.every(L => L.every(N => N.k !== 'fyr' || N.f && Number.isFinite(N.f[0]))), 'fyret er et ekte fyr i nærheten');
    t.eq(K.julaDag(cet(2026, 12, 27, 0, 0)), '2026-12-27', 'dagen skifter ved midnatt norsk tid'); t.eq(K.julaDag(cet(2026, 12, 26, 23, 59)), '2026-12-26', 'og ikke før'); t.eq(K.julaNisse(...HN[0], cet(2027, 1, 4, 0, 1)), null, 'borte 4. januar');
    J.at = D[2]; J.at0 = Date.now(); st.cash = 5000; const N = K.julaNisse(...HN[3]), kr = st.cash; t.ok(K.julaFant(N), 'funnet: en gave'); t.ok(!K.julaFant(N) && !K.julaFant(K.julaNisse(...HN[3])), 'én om dagen'); t.eq(K.julaNisse(...HN[4]), null, 'han er ikke i de andre havnene den dagen'); t.ok(K.julaNisse(...HN[3]).found, 'men der han ble funnet');
    t.eq(st.cash, kr, 'ingen penger'); J.at = D[3]; J.at0 = Date.now(); t.ok(!K.julaFant(N), 'gårsdagens nisse gir ingenting i dag'); t.ok(K.julaFant(K.julaNisse(...HN[4])), 'neste dag, et annet sted'); t.eq(st.jul.n, 2, 'to dager'); J.at = null; delete st.jul; }

  // ---- the red hats: only drawn ----
  { J.at = cet(2026, 12, 29, 12); J.at0 = Date.now(); const l = K.lookClean({ht:'sixpence', hk:3, g:'m'}), was = JSON.stringify(l), j = K.julaLook(l), set = st.settings;
    t.eq(j.ht, 'nisse', 'nisselua er på'); t.eq(JSON.stringify(l), was, 'og valget i garderoben er urørt'); t.eq(K.lookKit(j).hat, 'hat_nisse', 'med sin egen lue i 3D'); t.ok(!K.LOOK_HAT.some(h => h[0] === 'nisse'), 'den står ikke i garderobens hatter');
    st.settings = Object.assign({}, set, {jlue:false}); t.ok(K.julaLook(l) === l, 'slått av: som før'); st.settings = set; J.at = cet(2027, 1, 4, 0, 1); t.ok(K.julaLook(l) === l, 'og 4. januar er den gamle på igjen'); J.at = null; }

  // ---- the address: «jul=» on a test address only, and «bw0» goes before it ----
  { const at = (hash, hostname) => t.fresh({location:{hash, hostname, search:'', href:'https://' + hostname + '/' + hash}}).JULA;
    const a = at('#jul=2412-1859', 'test.detstorebla.no'); t.ok(!a.off && a.at === cet(2026, 12, 24, 18, 59), 'testadressen: juleklokka stilles'); t.eq(at('#jul=0301-1200', 'localhost').at, cet(2027, 1, 3, 12), 'januar er 2027');
    for (const h of ['detstorebla.no', 'www.detstorebla.no', 'thecoldbluegame.com', 'mintest.eksempel.no']) t.eq(at('#jul=2412-1859', h).at, null, h + ': den stilles ikke');
    for (const h of ['detstorebla.no', 'thecoldbluegame.com']){ const q = at('', h); t.ok(q.open && !q.off && q.at === null, h + ': jula er på for spillerne, etter den ekte klokka'); t.ok(!at('#julmaal', h).maal, h + ': ingen målelenke'); }
    t.ok(!at('', 'test.detstorebla.no').off, 'testadressen: jula er på'); const q = at('#julmaal', 'test.detstorebla.no'); t.ok(q.maal && q.at > cet(2026, 12, 24, 19) && q.at < cet(2026, 12, 24, 19, 2), 'målelenka: julaften, sleden er nær');
    const b = at('#qfix,bw0,seed=1,jul=2412-1859', 'localhost'); t.ok(b.off && b.at === null, 'bw0 slår av jula også når jul= står der'); }

  // ---- off, and nothing the game reckons with changes ----
  const H = hOf(cet(2026, 12, 24, 20)), look = () => JSON.stringify([bodo, bergen, vardo].map(p => [K.snowLineAt(H, p), K.airTemp(H, p), K.precipAt(H, p), K.windAt(H, p), K.seasonAt(H, p).grass]).concat([K.marketPrice('torsk', H)]));
  const on = look(); J.off = true; t.eq(look(), on, 'snøgrensen, været og torskeprisen er de samme med og uten jula');
  t.ok(!K.julaOn(cet(2026, 12, 24, 12)) && !K.julaSnow(cet(2026, 12, 24, 12)) && !K.julaBells(cet(2026, 12, 24, 17)) && !K.julaRun(mid, bodo) && !K.julaVhf(NaN, T0.ms + 1000).length && !K.pressJul().length, 'slått av: ingenting');
  J.off = false; J.run = null;
}
