// The time away is played faster, and it is the same time (D4-1c, docs/planer/start/D4-1c.md, 02.01.2027): the weather, the climate, the
// swell and the tide keep what they have reckoned for each cell of the coast and each day (wxPlace, seasonal, climW, tidePlace), and the
// breaking sea is asked about the cheap things first (brottQuick). Here each is asked beside the plain rule, which keeps nothing and is
// written out below as it stood before: the same number to the last bit, whatever was asked before it, along the whole coast and the year.
export default function (t){
  // (by name each time: the plain rules set below stand in for the core's own)
  const by = Q => new Proxy(Q, {get:(o, k) => k === 'set' || k === 'get' ? o[k] : o.get(k)}), K = by(t.K), R = by(t.fresh()); K.set('S', K.newState()); R.set('S', R.newState());
  // ---- the plain rules ----
  R.set('seasonal', (arr, H) => { const d = R.gDate(H), mf = d.getUTCMonth() + (d.getUTCDate() - 1) / 31 - 0.5, i0 = Math.floor(mf), f = mf - i0, i = ((i0 % 12) + 12) % 12; return arr[i] * (1 - f) + arr[(i + 1) % 12] * f; });
  R.set('wxPlace', p => { const T = R.wxTrack(), cq = {x:Math.round(p.x / 5) * 5, y:Math.round(p.y / 5) * 5}, m = R.wxMeasure(cq); return {s:m.s, c:m.c, dt:(m.s - T.ref.s) / R.WX_SYN, q:cq}; });
  const T = R.wxTrack(), SP = R.STORM_P, clamp = R.clamp, vn = R.vn, h2 = R.h2;
  R.set('stormsNear', (H, p) => { const q = R.wxPlace(p), k0 = Math.floor((H - q.dt) / 24), out = [];
    for (let k = k0 - 3; k <= k0 + 3; k++){ if (!(h2(k, 101) < SP[R.gDate(k * 24).getUTCMonth()])) continue; const v = 38 + h2(k, 105) * 30, o = -120 + h2(k, 106) * 520;
      out.push({c:k * 24 + h2(k, 102) * 24 + (q.s - T.ref.s) / v, amp:(5 + h2(k, 103) * 9) * R.wxLowShape(k, q) * T.norm, w:5 + h2(k, 104) * 7, right:q.c < o ? 1 : -1, side:clamp((o - q.c) / 150, -1, 1)}); }
    return out; });
  R.set('windAt', (H, p) => { const q = R.wxPlace(p), Hl = H - q.dt, base = R.seasonal(R.WIND_MEAN, Hl), n = 0.55 * vn(Hl / 30, 11) + 0.30 * vn(Hl / 9, 23) + 0.15 * vn(Hl / 3, 37);
    let storm = 0; for (const s of R.stormsNear(H, p)) storm += s.amp * Math.exp(-(((H - s.c) / s.w) ** 2)); return Math.max(0.3, (base * (0.1 + 1.8 * n) + storm) * R.wxWindF(H, q.q)); });
  R.set('windDir', (H, p) => { const q = R.wxPlace(p), Hl = H - q.dt, base = ((225 + 400 * (vn(Hl / 40, 55) - 0.5)) % 360 + 360) % 360; let sx = 0, sy = 0, sa = 0;
    for (const s of R.stormsNear(H, p)){ const u = (H - s.c) / s.w, a = s.amp * Math.exp(-u * u), r = 0.5 + 0.5 * s.side, th = Math.tanh(1.3 * u), dR = (235 + 65 * th) * Math.PI / 180, dL = (85 - 65 * th) * Math.PI / 180;
      sx += a * (r * Math.sin(dR) + (1 - r) * Math.sin(dL)); sy += a * (r * Math.cos(dR) + (1 - r) * Math.cos(dL)); sa += a; }
    if (sa < 0.05) return base; const f = clamp(sa / R.windAt(H, p), 0, 1), b = base * Math.PI / 180, x = (1 - f) * Math.sin(b) + f * sx / sa, y = (1 - f) * Math.cos(b) + f * sy / sa;
    return ((Math.atan2(x, y) * 180 / Math.PI) % 360 + 360) % 360; });
  const C = R.get('CLIM'), TP = R.get('TIDEP');
  R.set('climW', p => { const cx = Math.round(p.x / 5) * 5, cy = Math.round(p.y / 5) * 5, near = C.pts.map(c => [c, Math.hypot(c.at.x - cx, c.at.y - cy)]).sort((a, b) => a[1] - b[1]).slice(0, 3);
    const own = near.find(([c]) => Math.round(c.at.x / 5) * 5 === cx && Math.round(c.at.y / 5) * 5 === cy), w = own ? [[own[0], 1]] : near.map(([c, d]) => [c, 1 / (d * d)]), s = w.reduce((a, x) => a + x[1], 0); return w.map(([c, x]) => [c, x / s]); });
  R.set('climV', (key, H, p) => { let v = 0, s = 0; for (const [c, x] of R.climW(p)){ const a = c[key]; if (!a || a.some(x => x == null)) continue; v += R.seasonal(a, H) * x; s += x; } return s ? v / s : null; });
  R.set('weAt', (H, p) => 0.6 * R.windAt(H, p) + 0.4 * R.windAt(H - 3, p)); R.set('wdAt', (H, p) => R.windDir(H, p));
  R.set('swellOpen', (H, p) => { const Hl = H - R.wxPlace(p).dt, base = R.seasonal(R.SWELL, Hl) * (0.1 + 1.8 * vn(Hl / 50, 77)); let rem = 0;
    for (const k of R.SWELL_K){ const west = Math.max(0, -Math.sin(R.windDir(H - k, p) * Math.PI / 180)); rem = Math.max(rem, R.hsWMO(R.weAt(H - k, p)) * Math.exp(-k / 24) * west); }
    const hs = Math.hypot(base, rem); return {hs, dir:300 + 50 * (vn(Hl / 60, 313) - 0.5), tp:clamp(8.5 + 1.1 * hs, 9, 14)}; });
  R.set('tidePlace', p => { const cx = Math.round(p.x), cy = Math.round(p.y), near = TP.map(q => [(q.x - cx) ** 2 + (q.y - cy) ** 2, q]).sort((a, b) => a[0] - b[0]).slice(0, 3), N = R.TIDE_N; let W = 0, zc = 0; const re = N.map(() => 0), im = N.map(() => 0);
    for (const [d2, q] of near){ const w = 1 / Math.max(d2, 1); W += w; zc += w * q.zc; for (let i = 0; i < N.length; i++){ re[i] += w * q.re[i]; im[i] += w * q.im[i]; } }
    return {zc:zc / W, C:N.map((n, i) => [Math.hypot(re[i], im[i]) / W, Math.atan2(im[i], re[i]) / R.RAD])}; });
  // ---- the places and the hours: a coast of boats and their gear asked by turns, each minute's own places, in no order ----
  let s = 7; const rnd = () => { s = Math.imul(s ^ (s >>> 15), 0x2c1b3c6d) + 0x9e3779b9 | 0; return (s >>> 0) / 4294967296; };
  const at = [[57.98, 7.05], [58.9, 5.4], [60.4, 4.9], [62.2, 5.0], [63.4, 7.9], [65.9, 11.9], [67.9, 14.0], [68.9, 15.2], [69.4, 17.3], [70.66, 23.68], [71.1, 27.6], [70.3, 31.3]].map(([a, b]) => K.P(a, b));
  const ask = (Q, H, p) => [Q.windAt(H, p), Q.windDir(H, p), Q.weAt(H, p), Q.wdAt(H, p), Q.swellOpen(H, p).hs, Q.swellOpen(H, p).dir, Q.swellOpen(H, p).tp, Q.airTemp(H, p), Q.precipAt(H, p), Q.cloudAt(H, p), Q.seaTemp(H, p), Q.tideH(H, p), Q.tideCD(H, p)];
  const NAVN = ['vind', 'retning', 'vinden sjøen kjenner', 'retningen sjøen kjenner', 'dønning', 'dønningens retning', 'dønningens periode', 'luft', 'nedbør', 'skyer', 'sjøtemperatur', 'flo', 'nivå'];
  const bad = {}; let n = 0;
  for (let day = 0; day < 380; day += 4){ const H0 = day * 24 + rnd() * 24;
    for (let m = 0; m < 4; m++){ const H = Math.round((H0 + m / 60) * 60) / 60;
      for (let i = 0; i < 9; i++){ const c = at[Math.floor(rnd() * at.length)], p = {x:c.x + (rnd() - 0.5) * 40, y:c.y + (rnd() - 0.5) * 40}, h = rnd() < 0.3 ? H - Math.floor(rnd() * 40) : H, A = ask(K, h, p), B = ask(R, h, p); n++;
        A.forEach((v, j) => { if (v !== B[j]) bad[NAVN[j]] = (bad[NAVN[j]] || 0) + 1; }); } } }
  t.eq(bad, {}, 'været, klimaet, dønningen og floa er til siste desimal det samme som regelen uten lager (' + n + ' steder og tider fra Lindesnes til Vardø, et helt år)');
  // the day's own border, minute by minute and a hair to each side: the calendar's share is the same number
  const dag = []; for (let d = 0; d < 800; d++) for (const dm of [-1, -1e-7, 0, 1e-7, 1]){ const H = d * 24 - 6 + dm / 60; if (K.seasonal(K.SWELL, H) !== R.seasonal(R.SWELL, H)) dag.push(H); }
  t.eq(dag.slice(0, 3), [], 'ved hvert døgnskille i over to år er månedens andel den samme');
  // ---- held still by a test, and let go: nothing of it is kept ----
  const p0 = at[4], H1 = 5000.5; K.set('WX_FORCE', {w:31, d:10}); const held = [K.windAt(H1, p0), K.weAt(H1, p0), K.wdAt(H1, p0), K.swellOpen(H1, p0).hs]; K.set('WX_FORCE', null);
  t.ok(Math.abs(held[0] - 31) < 1e-9 && Math.abs(held[1] - 31) < 1e-9 && held[2] === 10 && JSON.stringify(ask(K, H1, p0)) === JSON.stringify(ask(R, H1, p0)), 'været holdt fast i en test blir ikke liggende etterpå');
  // ---- the breaking sea: the quick question and the whole rule, over every kind of water ----
  const felt = p => { const h = Math.sin(p.x * 12.9898 + p.y * 78.233) * 43758.5453; return h - Math.floor(h); };
  for (const Q of [K, R]){ Q.set('isLandFar', p => felt(p) < 0.05); Q.set('expoFar', p => 255 * felt({x:p.y, y:p.x})); Q.set('coastDistFar', p => 0.2 + 8 * felt({x:p.x + 1, y:p.y})); Q.set('fetchField', p => 0.5 + 900 * felt({x:p.x, y:p.y + 1}) ** 2); }
  const st = K.get('STROM').s.slice().sort((a, b) => b.A / (b.w * b.d) - a.A / (a.w * a.d)).slice(0, 40); let ja = 0, nei = 0, stille = 0, strom = 0; const ulik = [];
  let spurt = 0; { const f = K.brottSea; K.set('brottSea', (p, H) => { spurt++; return f(p, H); }); }
  for (let i = 0; i < 24000; i++){ const H = Math.round(rnd() * 8760 * 60) / 60, q = st[Math.floor(rnd() * st.length)], c = at[Math.floor(rnd() * at.length)], ved = i % 3 === 0, p = ved ? {x:q.x + (rnd() - 0.5) * 0.3, y:q.y + (rnd() - 0.5) * 0.3} : {x:c.x + (rnd() - 0.5) * 60, y:c.y + (rnd() - 0.5) * 60};
    const s0 = spurt, a = JSON.stringify(K.brottQuick(p, H)); if (spurt === s0) stille++; const b = JSON.stringify(R.brottCond(p, H)); if (a !== b) ulik.push([p, H, a, b]); if (b === 'null') nei++; else { ja++; if (/strom/.test(b)) strom++; } }
  t.eq(ulik.slice(0, 2), [], 'brottsjøen: den raske regelen svarer som den hele, også i sundene (' + ja + ' ja, av dem ' + strom + ' mot strøm, ' + nei + ' nei)');
  t.ok(ja > 200 && strom > 20, 'og prøven har begge slag', [ja, strom]);
  t.ok(stille > 0.5 * nei, 'de fleste nei sies uten å måle det åpne havet rundt (' + stille + ' av ' + nei + ')');
  // ---- the groups round a boat, kept from minute to minute (brottNear), beside all of them asked anew: three boats by turns on their way
  // over the cells' borders, the minutes going on, standing still, jumping ahead and back, and a minute that failed, the map not in ----
  let feil = false; const sjo = (p, H) => { if (feil && felt({x:p.y, y:H}) < 0.3) throw new Error('kartet er ikke inne'); return felt({x:p.x + H, y:p.y}) < 0.5 ? null : {hs:5, w:4, sw:3, dir:200, swDir:300, tp:9, swTp:12, why:'kryss'}; };
  K.set('brottQuick', sjo); K.get('BRT_MEMO').clear(); for (const Q of [K, R]){ Q.BRT.B *= 20; Q.BRT.rmax *= 20; }   // (many of them, for the sake of the test)
  let grupper = 0, kast = 0; const skilt = [], B3 = [at[3], at[8], at[11]].map(q => ({...q}));
  for (let i = 0, T = 5e5; i < 900; i++){ T += i % 90 === 89 ? 400 : i % 70 === 69 ? -50 : i % 11 === 5 ? 0 : 1; const q = B3[i % 3]; q.x += 0.06; q.y -= 0.02; const TT = T + (i % 4) / 4;
    if (i % 25 === 7){ feil = true; try { K.brottNear(q, TT + 1); } catch (e){ kast++; } feil = false; }
    const a = JSON.stringify(K.brottNear(q, TT)), b = JSON.stringify(R.brottNear(q, TT, sjo)); if (a !== b) skilt.push([i, a.length, b.length]); grupper += JSON.parse(b).length; }
  t.eq(skilt.slice(0, 3), [], 'brottsjøene rundt båten: de som er tatt vare på, er de samme og i samme rekkefølge som når alle spørres på nytt (' + grupper + ' brottsjøer, ' + kast + ' minutter som feilet)');
  t.ok(grupper > 300 && kast > 5, 'og prøven har både brottsjøer og minutter som feiler', [grupper, kast]);
}
