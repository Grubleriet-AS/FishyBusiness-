// Her own pace under the hand (steg 292, S2 of docs/planer/styr-selv.md; core/16-helm.js boatRate, helmRun): real time by the quay and
// astern, the game's six times at speed, and up between them so slowly that she gathers way. The world's clock and Autonav are as they were
import fs from 'node:fs';
export default function (t){
  const K = t.K, KN = K.NM * 1000 / 3600, V = K.VESSELS, ALL = Object.keys(V), D = 180 / Math.PI, f = (x, d = 1) => x == null || !isFinite(x) ? '–' : x.toFixed(d);
  const E0 = {wE:0, wN:0, kT:1, kR:1, fe:0, fn:0, dq:0, cm:0, cx:0, cy:0, capF:1, cap:99, narrow:false}; let E = E0, SEA = 0, G = 0;
  globalThis.SIMREADY = true;
  const env = (b, d, cal, H, g) => { G += g; E = Object.assign({}, E0, {cap:K.BOAT.vmax * KN, dq:SEA ? 0.12 * SEA / 2 * 2.2 * (K.vn(G / 4, 991) - 0.5) : 0}); K.DYN.env = E; return E; };
  const keep = {}; for (const [k, v] of Object.entries({dynEnv:env, dynBank:() => {}, dynContact:() => {}, dynObsNear:() => ({boxes:[], units:[]}), isLand:() => false, coastSegHit:() => false, groundCheck:() => null, fuelUse:() => {}, gridScale:() => 1, tatAdd:() => {}, simAreaReady:() => true, anvTick:() => {}, stabLoad:() => ({hold:0, deck:0, gear:0, gp:{}, water:0, crew:[], pull:0})})){ keep[k] = K[k]; K.set(k, v); }
  // the boat under the hand through the game's own tick (dynTick), u0 knots from the start; one row a tick: real seconds, metres, tempo
  const DT = 0.25;
  function boat(type, u0 = 0, o = {}){
    const S = K.newState(); K.set('S', S); S.boat.type = type; K.applyVessel(); S.t = 600; const b = S.boat; SEA = o.sea || 0; G = 0;
    b.status = 'sailing'; b.port = null; b.pos = {x:100, y:100}; b.heading = o.hd || 0; b.v = u0; b.dyn = null; S.settings.manual = true; S.plan = null; K.HELM.pace = null; K.HELM.par = null; K.HELM.away = false; K.DYN.on = true;
    S.helm = {on:true, thr:0, rud:0, v:u0, yaw:0}; K.helmIdle(); const d = K.dynState(b); d.u = u0 * KN; if (u0){ const n = K.helmLever(K.helmPar(b, K.dynCalOf(b)), u0 * KN); S.helm.thr = n; K.HELM.sh = {n, g:1, t:99}; } return {S, b, d, h:S.helm};
  }
  function sail(B, s, by){
    const {b, d, h, S} = B, R = []; let T = 0, way = 0; if (by) by(h, 0, d);
    while (T < s && b.status === 'sailing'){ const X = d.X, Y = d.Y, r0 = K.boatRate ? K.boatRate() : 6; K.dynTick(DT); const m = Math.hypot(d.X - X, d.Y - Y); way += m; T += DT; R.push({T, m, way, r0, r:K.boatRate ? K.boatRate() : 6, u:d.u, psi:d.psi, w:Math.abs(d.r), X:d.X, Y:d.Y}); if (by && by(h, T, d) === false) break; }
    return R;
  }
  // the largest gain in speed on the screen over any second (m/s), as the eye has it: the metres of one second against the second before
  const gain = R => { let m = 0; for (let i = 8; i <= R.length; i++){ const q = (a, c) => R.slice(a, c).reduce((x, y) => x + y.m, 0); m = Math.max(m, q(i - 4, i) - q(i - 8, i - 4)); } return m; };
  const has = typeof K.boatRate === 'function'; t.ok(has, 'båten har sitt eget tempo (boatRate)'); const rate = has ? K.boatRate : () => 6;
  // 1. full ahead from still, every vessel
  const up = {}; for (const k of ALL){ const R = sail(boat(k), 160, h => { h.thr = 1; }), top = V[k].vmax * KN * 6, end = R[R.length - 1]; up[k] = {top, end:end.m / DT, r:end.r, t97:(R.find(q => q.m / DT > 0.97 * end.m / DT) || {}).T, g:gain(R), s2:R[7].way}; }
  const bad = (a, fn) => ALL.filter(k => !fn(a[k], k));
  t.eq(bad(up, q => q.r === 6 && Math.abs(q.end / q.top - 1) < 0.03), [], 'toppfarten på skjermen er den Autonav har, alle båttypene; avvik');
  t.ok(up.sjark.t97 >= 20 && up.sjark.t97 <= 30, 'havsjarken bruker 20–30 s fra stille til full fart på skjermen (' + f(up.sjark.t97, 0) + ' s)');
  t.eq(bad(up, q => q.g <= 6), [], 'ingen øker farten på skjermen med over 6 m/s i sekundet (mest: ' + f(Math.max(...ALL.map(k => up[k].g))) + '); avvik');
  // 2. in real time when slow (under 4 knots, or 35 % of top speed on the slow ones) and always astern
  const slow = {}, back = {}; for (const k of ALL){ const lo = Math.min(4, 0.35 * V[k].vmax) * 0.98; slow[k] = sail(boat(k, lo), 6).every(q => q.r === 1); const R = sail(boat(k), 40, h => { h.thr = -1; }); back[k] = R.every(q => q.r === 1) && R[R.length - 1].u < -0.3; }
  t.eq(bad(slow, q => q), [], 'under 4 knop (35 % av toppfarten på de trege) går hun i ekte tid; avvik');
  t.eq(bad(back, q => q), [], 'akterover går hun i ekte tid også på full bakk; avvik');
  // 3. the metres are the same whatever the tempo: the stop and the turn against the model run straight at six times
  const at6 = (B, s, by) => { const {d, h} = B; let T = 0, way = 0; const R = []; by(h, 0, d); while (T < s){ const X = d.X, Y = d.Y; K.dynHelm(d, 0.2); way += Math.hypot(d.X - X, d.Y - Y); T += 0.2; R.push({way, X:d.X, Y:d.Y, u:d.u}); if (by(h, T, d) === false) break; } return R; };
  const stopBy = h => { h.thr = -1; }, st = {}, tu = {}; for (const k of ['skiff', 'sjark', 'kyst21', 'bunntral']){ const u = V[k].vcruise, end = by => (h, T, d) => { by(h); return d.u > 0.02; };
    const a = at6(boat(k, u), 900, end(stopBy)), c = sail(boat(k, u), 900, end(stopBy)); st[k] = c[c.length - 1].way / a[a.length - 1].way;
    const w = R => { const xs = R.map(q => q.X); return Math.max(...xs) - Math.min(...xs); }, hard = h => { h.rud = 1; }; tu[k] = w(sail(boat(k, u), 90, hard)) / w(at6(boat(k, u), 400, hard)); }
  t.ok(Object.values(st).every(q => Math.abs(q - 1) < 0.03), 'stoppveien i meter er den samme (' + Object.entries(st).map(([k, q]) => k + ' ' + f(q, 3)).join(', ') + ')');
  t.ok(Object.values(tu).every(q => Math.abs(q - 1) < 0.03), 'svingen i meter er den samme (' + Object.entries(tu).map(([k, q]) => k + ' ' + f(q, 3)).join(', ') + ')');
  // 4. she can be steered at full speed: a helmsman who looks every half second, full rudder for 20 degrees off
  const man = (h, T, d) => { if (Math.abs(T / 0.5 - Math.round(T / 0.5)) < 1e-6){ const e = Math.atan2(Math.sin(-d.psi), Math.cos(-d.psi)); h.rud = Math.max(-1, Math.min(1, e / (20 / D))); } h.thr = 1; };
  const held = sea => { const o = {}; for (const k of ALL){ const R = sail(boat(k, 0.97 * V[k].vmax, {hd:15 / D, sea}), 70, man).filter(q => q.T > 35); o[k] = {off:Math.max(...R.map(q => Math.abs(Math.atan2(Math.sin(q.psi), Math.cos(q.psi))) * D)), u:Math.min(...R.map(q => q.u)) / KN / V[k].vmax, r:R.reduce((a, q) => a + q.r, 0) / R.length}; } return o; }, worst = o => ALL.reduce((a, k) => o[k].off > o[a].off ? k : a);
  const c0 = held(0), w0 = worst(c0); t.eq(bad(c0, q => q.off < 10 && q.u > 0.9), [], 'en rormann som ser hvert halve sekund holder kursen innen 10° i full fart, alle båttypene (verst ' + w0 + ' ' + f(c0[w0].off) + '°); avvik');
  const c1 = held(1.5), w1 = worst(c1); t.eq(bad(c1, q => q.off < 20 && q.u > 0.8), [], 'og innen 20° i halvannen meter sjø (verst ' + w1 + ' ' + f(c1[w1].off) + '°); avvik');
  { const o = {}; for (const k of ALL){ const R = sail(boat(k, 0.97 * V[k].vmax, {sea:1.5}), 60, h => { h.rud = 0; h.thr = 1; }); o[k] = R[R.length - 1].r; } t.eq(bad(o, q => q === 6), [], 'sjøen som gir båten sleng tar ikke tempoet fra henne når roret er midtskips; avvik'); }
  // hard over at full speed: the turn on the screen comes down to a rate the eye can follow, and the speed comes back without a leap
  { const o = {}; for (const k of ALL){ let on = true; const R = sail(boat(k, 0.97 * V[k].vmax), 40, (h, T) => { h.thr = 1; h.rud = T >= 1 && T < 4 ? 1 : 0; }); o[k] = {w:Math.max(...R.filter(q => q.T > 2.5 && q.T < 4).map(q => q.r > 1 ? q.w * q.r * D : 0)), g:gain(R)}; }
    t.eq(bad(o, q => q.w < 20 && q.g <= 6), [], 'hardt ror i full fart: etter halvannet sekund svinger hun i ekte tid eller under 20° i sekundet på skjermen (mest ' + f(Math.max(...ALL.map(k => o[k].w)), 0) + '°), og farten kommer tilbake uten hopp (' + f(Math.max(...ALL.map(k => o[k].g))) + ' m/s); avvik'); }
  // 5. to and from Autonav: her pace is the clock's to the bit while Autonav has her, and it slides over some seconds at the change of hands
  { const B = boat('sjark', 3), {S, b, h} = B; h.on = false; S.plan = {wps:[{x:100, y:90}], idx:0, speed:3}; const at = K.dynAuto, st2 = K.styrTick; let got = []; K.set('styrTick', () => false); K.set('dynAuto', (d, g) => { got.push(g); });
    K.dynTick(DT); t.ok(rate() === K.simRate() && got[0] === DT * K.simRate(), 'med Autonav går båten nøyaktig i klokkas tempo');
    K.helmTake(); const R = sail(B, 5), dr = R.map((q, i) => Math.abs(q.r - (i ? R[i - 1].r : 6))); t.ok(R.length && R[0].r0 === 6 && Math.max(...dr) <= 0.7 && R[R.length - 1].r === 1, 'du tar roret i 3 knop: tempoet glir ned til ekte tid over et par sekunder (' + R.filter((q, i) => i % 2 === 0).map(q => f(q.r)).join(' ') + ')');
    S.plan = {wps:[{x:100, y:90}], idx:0, speed:3}; got = []; const r2 = [rate()]; for (let i = 0; i < 40; i++){ K.dynTick(DT); r2.push(rate()); } t.ok(r2.every((q, i) => !i || (q >= r2[i - 1] && q - r2[i - 1] <= 0.3)) && r2[r2.length - 1] === K.simRate() && !K.HELM.pace && got[got.length - 1] === DT * K.simRate(), 'Autonav får henne tilbake: tempoet glir opp til klokkas, og er så klokkas igjen (' + r2.filter((q, i) => i % 4 === 0).map(q => f(q)).join(' ') + ')');
    K.set('dynAuto', at); K.set('styrTick', st2); }
  t.eq(K.simRate(), 6, 'verdensklokka (simRate) går som før');
  // 6. another player carries her on from her report to where she is (05-vessels.js ptPred), by the quay and at speed
  { const off = {}; for (const [nm, u, thr] of [['3 knop', 3, null], ['full fart', V.sjark.vmax * 0.985, 1]]){ const B = boat('sjark', u); sail(B, nm === '3 knop' ? 1 : 30, h => { if (thr) h.thr = thr; }); const {b, d} = B, q = {st:'sailing', v:K.seenKn ? K.seenKn(b) : b.v, x:d.X / 1000, y:d.Y / 1000, hd:d.psi}; const R = sail(B, 10), P = K.ptPred(q, 0, 10); off[nm] = {m:Math.hypot(P.x * 1000 - d.X, P.y * 1000 - d.Y), way:R[R.length - 1].way}; }
    t.ok(Object.values(off).every(q => q.m < 0.05 * q.way + 1), 'en annen spiller ser henne der hun er ti sekunder etter en melding (' + Object.entries(off).map(([k, q]) => k + ': ' + f(q.m) + ' m feil av ' + f(q.way, 0)).join(', ') + ')'); }
  // and one without the relay, who has only the reports of the world tick (ui/10h-world.js worldStart: every 15 s, or once worldSig is another
  // and three seconds have gone): full ahead from still, where the pace goes on rising long after the knots stand (Codex on PR #960)
  { const src = fs.readFileSync(new URL('../../src/js/ui/10h-world.js', import.meta.url), 'utf8').match(/^function worldSig\(\)\{.*\}$/m)[0], sigOf = new Function('S', 'seenKn', src + '; return worldSig();');
    const o = {}; for (const k of ['skiff', 'sjark', 'kyst21']){ const B = boat(k), {S, b, d, h} = B; let q = null, at = -99, sig = '', n = 0, off = 0, k4 = 0; const know = K.seenKn || (x => x.v);
      sail(B, 60, (h, T) => { h.thr = 1; if (k4++ % 4 === 0){ const s = sigOf(S, know); if (T - at >= 15 || (T - at > 3 && s !== sig)){ q = {st:'sailing', v:know(b), x:d.X / 1000, y:d.Y / 1000, hd:d.psi}; at = T; sig = s; n++; } }
        const P = K.ptPred(q, 0, T - at); off = Math.max(off, Math.hypot(P.x * 1000 - d.X, P.y * 1000 - d.Y)); }); o[k] = {off, n, top:V[k].vmax * KN * 6}; }
    t.ok(Object.values(o).every(q => q.off < 2 * q.top), 'uten direktekoblingen ser de andre henne innen to sekunders fart mens hun bygger fart (' + Object.entries(o).map(([k, q]) => k + ' ' + f(q.off, 0) + ' m, ' + q.n + ' meldinger på et minutt').join(', ') + ')'); }
  { const B = boat('sjark', 3); sail(B, 1); t.near(K.sjvOwn().v, B.b.v / 6, 0.02, 'varslene om sammenstøt regner med farten hun har i de andres tid'); }
  // rule 35 a and b: one prolonged blast when she makes way through the water, two when she lies still; by her own speed, not the others' time
  { const B = boat('sjark', 2), F = K.SJV, H = 10; sail(B, 1); F.sig.length = 0; F.fogT.clear(); for (let k = 0; k < 130; k++) K.sjvFogSigs(H + k / 3600, [], K.sjvOwn(), 1, 0.4, false);
    const s = F.sig.filter(x => x.own).map(x => x.pat); t.ok(s.length && s.every(x => x === 'L'), `i tåke gir hun ett langt støt i 2 knop for hånd, ikke de to for en båt som ligger stille (${s.join(' ') || 'ingen'})`); }
  // 7. the page hidden: the rudder amidships and the engine in neutral at once; the way off her, she is let go and drifts by the rules
  { const B = boat('sjark', 5), {b, h, S} = B; h.rud = 0.7; if (K.helmHidden) K.helmHidden(true); t.eq([h.thr, h.rud], [0, 0], 'skjult fane: roret midtskips og gassen i fri med en gang'); t.ok(K.helmOn(), 'hun glir videre med farten hun har');
    const R = sail(B, 400); t.ok(b.status === 'idle' && !S.helm.on && R[R.length - 1].way > 30, 'og slippes når farten er ute av henne (' + b.status + ', ' + f(R[R.length - 1].way, 0) + ' m)'); if (K.helmHidden) K.helmHidden(false); }
  // 8. the game closed with the hand on the helm: caught up by the minute step (the model off), she drifts and does not stand still
  { for (const [k, v] of Object.entries(keep)) K.set(k, v); const {S, b, h} = boat('sjark', 6); K.set('stabLoad', keep.stabLoad); h.thr = 0.8; const n = Object.assign({}, K.portById('finnsnes').p); b.pos = {x:n.x, y:n.y}; b.v = 6; b.dyn = null; K.DYN.on = false; K.DYN.b = null; S.tut = 0;
    // (a steady wind and open water: the rules are lieDrift's, tested in their own files)
    const w = {windAt:() => 9, isLand:() => false, groundCheck:() => null, hsParts:() => ({w:0.4, tp:3, dir:270, sw:0.2, swTp:8, swDir:270}), hullMinute:() => {}, depthNav:() => 60, coastDist:() => 3, curBoat:() => ({tx:0, ty:0})}, k2 = {}; for (const [k, v] of Object.entries(w)){ k2[k] = K[k]; K.set(k, v); }
    let err = null; try { for (let i = 0; i < 20; i++) K.step(); } catch (e){ err = e; } const m = Math.hypot(b.pos.x - n.x, b.pos.y - n.y) * 1000;
    t.ok(!err, 'tjue minutter tas igjen uten feil' + (err ? ' (' + err.stack.split('\n').slice(0, 6).join(' | ') + ')' : '')); t.eq([b.status, !!S.helm.on], ['idle', false], 'en lukket økt med hånda på roret: roret slippes'); t.ok(m > 20, 'og båten driver (' + f(m, 0) + ' m på tjue minutter)');
    t.ok(S.log.some(q => /Ingen står ved roret/.test(q.no)), 'dekksdagboka sier hvorfor'); for (const [k, v] of Object.entries(k2)) K.set(k, v); }
  delete globalThis.SIMREADY;
}
