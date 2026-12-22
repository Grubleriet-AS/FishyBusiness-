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
