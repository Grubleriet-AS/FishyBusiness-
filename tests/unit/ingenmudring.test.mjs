// Nothing is dug where the chart's own depths hold (steg 289, Jonas 22.12.2026: «Jeg vil ikke at vi endrer verden med å drive med utgraving av
// renner»): a harbour unit's basin (unitDredge) and the pocket by Father's naust and the rorbuer (siteDredge) are gone there, and only there; the
// naust's quay is built out to where the boats float instead (siteReach, siteOut), and a unit's side over the chart's own quay has the depth
// just outside it (quayFoot). On a window made here: land west of 300 m, the chart's quay to 306, then a metre deeper every 5 m, charted to 1000.
import {deflateRawSync, inflateRawSync} from 'node:zlib';
const N = 360;
function pack(id, mid, zc, cell){
  const raw = new Uint8Array(2 * N * N);
  for (let j = 0; j < N; j++) for (let i = 0; i < N; i++){ const [d, k] = cell(i, j), p = j * N + i; raw[p] = d == null ? 0 : d >= 46 ? 255 : Math.max(1, Math.round((d + 5) / 0.2)); raw[N * N + p] = k; }
  const b = deflateRawSync(raw); return {file:'sjo-' + id + '.wasm', hash:id, kind:'sjo', tile:[0, 0], mid, zc, buf:new Uint8Array(b), idx:new Map([['sjo:0:0', [0, b.length, N]]])};
}
export default async function (t){
  globalThis.fflate = {inflateSync:b => new Uint8Array(inflateRawSync(b))};
  const K = t.K, SJO = K.get('SJO'), S0 = K.get('S'), P0 = K.get('PCELL'), UA = K.get('UNITA'), U0 = UA.slice(), was = Object.fromEntries(['isLand', 'mapSimAt', 'offDepth', 'inHarbour'].map(k => [k, K.get(k)]).filter(q => q[1] !== undefined));
  const at = (x, z) => ({x:x / 1000, y:z / 1000}), X = i => (i + 0.5) * 5 - 400, ny = () => { K.set('PCELL', new Map()); K.get('UNITG').n = -1; K.get('SITE_OUT').clear(); };
  const A = pack('mmm', [500, 500], 1.2, i => { const x = X(i); return x < 306 ? [null, 0] : x > 1000 ? [null, 4] : [Math.min(30, (x - 306) / 5), 1]; });
  const reset = on => { SJO.on = on; SJO.list.length = 0; SJO.cell.clear(); SJO.lk = NaN; SJO.ver++; if (on){ A.win = null; K.sjoFile(A); } ny(); };
  try {
    K.set('isLand', p => p.x < 0.3); K.set('mapSimAt', () => false); K.set('offDepth', () => 2); K.set('S', {naust:{o:[304, 500], u:[0, -1]}}); UA.length = 0;
    const W = K.get('SITE_DRAFT') + 0.5, s = K.get('S').naust;   // (out to sea is east: n = [-u[1], u[0]] = [1, 0])
    reset(false); t.near(K.depthF(at(308, 500)), W, 1e-9, 'uten sjøkartets dybder: plassen foran naustet er gravd ut som før');
    reset(true); const d = K.depthF(at(312.5, 500)); t.near(d, 1.2, 0.11, 'med dem: naustets plass er kartets dybde, ikke gravd (' + d.toFixed(2) + ' m)');
    // the quay built out: the draughts in turn, by the water under a whole 15 m boat's side
    const r = K.siteReach(s, 0); t.eq(r.lim, K.get('SITE_DRAFT'), 'naustkaia bygges ut til der den dypeste av båtene opp til 15 m flyter'); t.ok(r.out > 14 && r.out < 24, 'og ikke lenger enn det trengs (' + r.out + ' m)');
    const f = K.depthFineM(304 + r.out + 0.5, 500); t.ok(K.sjoMix(f, 0) >= W - 0.21, 'der er det ' + K.sjoMix(f, 0).toFixed(1) + ' m ved laveste vann');
    // a flat that never gets deep enough: the smaller boats only, and none
    const flat = m => { SJO.list.length = 0; SJO.cell.clear(); SJO.lk = NaN; SJO.ver++; K.sjoFile(pack('f' + m, [500, 500], 1.2, i => X(i) < 306 ? [null, 0] : [m, 1])); ny(); return K.siteReach(s, 0); };
    t.eq([flat(2.2).lim, flat(1.2).lim, flat(0.4).lim], [1.6, 0.65, -1], 'grunt vann så langt kaia rekker: sjarken, bare de åpne båtene, ingen');
    // a unit with its face at x = 303, on the chart's quay
    K.set('S', {}); const U = {id:'x', o:[303, 500], u:[0, -1], n:[1, 0]}; UA.push(U);
    reset(false); const dry = K.depthF(at(312.5, 500)); t.ok(dry > 4.5, 'uten dybdene: havnebassenget er gravd ut (' + dry.toFixed(1) + ' m)');
    reset(true); t.near(K.depthF(at(312.5, 500)), 1.2, 0.11, 'med dem: ikke noe basseng, kartets 1,2 m'); t.near(K.depthF(at(322.5, 500)), 3.2, 0.21, 'og 3,2 m ti meter lenger ute');
    const q = K.depthF(at(304, 500)); t.ok(q > 0 && q < 1.3, 'under kartets egen kai, i rutene ved fronten, er det dybden like utenfor (' + q.toFixed(2) + ' m)');
    t.eq(K.depthF(at(1100, 500)), 2, 'der kartet ikke er målt: som før');
    // Father's naust: with a tidal flat round the whole plant it is looked for farther along the coast, only with the depths on
    { const V = ['shoreSpot', 'quayFace', 'siteFor'].map(k => [k, K.get(k)]), R = [], PO = K.get('PORTS'); PO.push({id:'mX', p:at(300, 500)}); try {
      K.set('quayFace', () => ({x:300, z:500})); K.set('siteFor', (out, pid, f) => { const sp = f(() => true); return [sp, sp ? 1.6 : null]; });
      K.set('shoreSpot', (cx, cz, r0, r1) => { R.push(r1); return r1 > 500 ? {o:[300, 1400], u:[0, -1]} : null; });
      const far = K.naustFind('mX'); t.ok(!!far.o && K.get('NAUST_LIM').get(far) === 1.6 && Math.max(...R) === K.get('NAUST_OUT'), 'naustet: finnes ingen strand med vann nok innen 500 m, letes det videre langs land (' + Math.max(...R) + ' m)');
      R.length = 0; SJO.on = false; t.ok(!K.naustFind('mX').o && Math.max(...R) === 500, 'uten dybdene letes det ikke lenger enn før'); SJO.on = true;
      t.eq(Object.keys(far).sort(), ['o', 'port', 'u', 'ver'], 'det som er målt av dybdene, står ikke i naustet, som er lagringen til spilleren');
    } finally { PO.pop(); for (const [k, v] of V) K.set(k, v); } }
    // a naust the player has, asked by the chart's own depths (naustSite): what they say of it is kept out of the save, and one no boat gets out
    // from (-1) is not offered to any, whatever the sill's file has, and a boat at it lies at the plant's quay (Codex' review of PR 1052)
    { const V = ['quayFace', 'quayOut', 'mapReadyAt', 'naustVecOk', 'naustWay', 'naustFind'].map(k => [k, K.get(k)]), PO = K.get('PORTS'), SS = K.get('SITE_SILL'); PO.push({id:'mX', p:at(300, 500)});
      const ask = m => { const R = flat(m), n = {port:'mX', ver:3, o:[304, 500], u:[0, -1], qk:'300,500'}; K.set('S', {home:'mX', naust:n, boat:{type:'skiff'}}); const s1 = K.naustSite(); return [R.lim, s1 === n, Object.keys(n).sort().join(' '), K.siteFits('skiff', 'mX'), K.siteFits('sjark', 'mX'), K.berthKind({type:'skiff', port:'mX', berth:'naust'})]; };
      try { K.set('quayFace', () => ({x:300, z:500})); K.set('quayOut', () => 0); K.set('mapReadyAt', () => true); K.set('naustVecOk', () => true); K.set('naustWay', () => ({})); K.set('naustFind', pid => ({port:pid, ver:3}));
        const F = 'o port qk u ver'; t.eq(ask(2.2), [1.6, true, F, true, true, 'naust'], 'naustet med vann nok for sjarken: tar henne, og ingenting nytt i lagringen');
        t.eq(ask(1.2), [0.65, true, F, true, false, 'naust'], 'bare for de åpne båtene: sjarken nektes');
        t.eq(ask(0.4), [-1, true, F, false, false, 'main'], 'uten vann nok for noen båt: ingen får tilbud om det, og båten ligger ved kaia til mottaket');
        // the window did not come at first (off the net) and comes at a later try: the naust is asked again by it, not kept as it was without it
        { const pk = pack('sen', [500, 500], 1.2, i => X(i) < 306 ? [null, 0] : [0.4, 1]), in_ = {buf:pk.buf, idx:pk.idx}, n = {port:'mX', ver:3, o:[304, 500], u:[0, -1], qk:'300,500'}, G = K.get('RBGRID'), ml = K.get('mapLoad'), g0 = G.get(0), R = {id:'rbX', cand:at(300, 500), site:{o:[304, 500], u:[0, -1]}}, R2 = {id:'rbY', cand:at(9000, 500), site:{o:[9004, 500], u:[0, -1]}};
          G.set(0, [R, R2]); try { SJO.list.length = 0; SJO.cell.clear(); SJO.lk = NaN; pk.buf = null; pk.bad = Date.now() - SJO.wait - 1; K.sjoFile(pk); ny(); K.set('S', {home:'mX', naust:n, boat:{type:'skiff'}});
            K.naustSite(); t.eq([K.siteFits('skiff', 'mX'), K.get('NAUST_LIM').get(n)], [true, null], 'uten dybdekartet: naustet som før'); K.get('BERTHPOSE')['mX|skiff|main'] = null; const v = K.get('RORBU').ver || 0;
            K.set('mapLoad', async q => Object.assign(q, in_)); await K.sjoEnsure(pk);
            t.eq([K.siteFits('skiff', 'mX'), K.get('NAUST_LIM').get(n), K.naustSite() === n], [false, -1, true], 'når dybdekartet kommer ved et nytt forsøk, måles naustet på nytt');
            t.eq([R.site === undefined, !!R2.site, (K.get('RORBU').ver || 0) - v], [true, true, 1], 'og rorbuene ved det letes fram på nytt, ikke de lenger unna');
            K.set('quayFace', () => ({x:304, z:500, ux:0, uz:-1, nx:1, nz:0, hl:8, depth:3, out:0})); t.ok(!!K.berthPose('mX', 'skiff'), 'og båtplassen regnes ut på nytt');
          } finally { K.set('mapLoad', ml); if (g0) G.set(0, g0); else G.delete(0); K.set('quayFace', () => ({x:300, z:500})); } flat(0.4); }
        SS.mX = 2; t.ok(!K.siteFits('skiff', 'mX'), 'også der terskelfila har et tall for stedet'); SJO.on = false; t.ok(K.siteFits('sjark', 'mX'), 'uten dybdene gjelder terskelfila som før'); SJO.on = true;
      } finally { PO.pop(); delete SS.mX; for (const [k, v] of V) K.set(k, v); } }
    // the cell under the quay's front, for the surf in the 3D sea: as deep as just outside, and only there
    t.near(K.wallDepth(291, 500, 28), K.depthF(at(311, 500)), 1e-9, 'ruta under kaifronten har dybden like utenfor, så sjøen ikke bryter mot en grunne der');
    t.eq([K.wallDepth(270, 500, 28), K.wallDepth(291, 650, 28), K.wallDepth(310, 500, 28)].map(v => v !== v), [true, true, true], 'men ikke lenger inn, ved siden av eller ute i sjøen');
  } finally { SJO.on = false; SJO.list.length = 0; SJO.cell.clear(); SJO.lk = NaN; SJO.ver++; UA.length = 0; UA.push(...U0); for (const k in was) K.set(k, was[k]); K.set('S', S0); K.set('PCELL', P0); K.get('SITE_OUT').clear(); K.get('UNITG').n = -1; }
}
