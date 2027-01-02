// A route the player has drawn by hand with the new Autonav (S.plan.manual, ui/08-actions.js) is sailed into a harbour as with the old one (core/01-world.js
// groundCheck, legHazard): its depth is not asked there. A port's point lies at the quay and is dry by the chart's own depths at Finnsnes, and she ran
// aground on it, 0 m from her berth (tests/obstest.py, steg 146, 02.01.2027). On a window made here: a flat that dries west of 200 m, 3 m to 300, 10 m beyond.
import {deflateRawSync, inflateRawSync} from 'node:zlib';
const N = 360;
export default async function (t){
  globalThis.fflate = {inflateSync:b => new Uint8Array(inflateRawSync(b))};
  const K = t.K, SJO = K.get('SJO'), S0 = K.get('S'), at = (x, z) => ({x:x / 1000, y:z / 1000}), names = ['isLand', 'mapSimAt', 'offDepth', 'inHarbour', 'isLandHarbour', 'onUnitGround', 'coastSegHit', 'rocksIn', 'rocksAlong', 'tideH', 'tidePlace'];
  const was = names.map(n => [n, K.get(n)]), raw = new Uint8Array(2 * N * N);
  for (let j = 0; j < N; j++) for (let i = 0; i < N; i++){ const x = (i + 0.5) * 5 - 400, d = x < 200 ? -1.4 : x < 300 ? 3 : 10, p = j * N + i; raw[p] = Math.round((d + 5) / 0.2); raw[N * N + p] = d < 0 ? 3 : 1; }
  const b = deflateRawSync(raw), W = {file:'sjo-t.wasm', hash:'t', kind:'sjo', tile:[0, 0], mid:[500, 500], zc:1.2, buf:new Uint8Array(b), idx:new Map([['sjo:0:0', [0, b.length, N]]])};
  try {
    for (const [n, f] of Object.entries({isLand:p => p.x < 0.1, mapSimAt:() => false, offDepth:() => 20, inHarbour:p => p.y < 0.6, isLandHarbour:() => false, onUnitGround:() => false, coastSegHit:() => false, rocksIn:() => [], rocksAlong:() => [], tideH:() => 0, tidePlace:() => ({zc:0})})) K.set(n, f);
    const S = K.newState(); K.set('S', S); S.boat.type = 'sjark'; K.applyVessel(); SJO.on = true; SJO.list.length = 0; SJO.cell.clear(); SJO.lk = NaN; SJO.ver++; K.sjoFile(W);
    const sea = at(900, 500), quay = at(150, 500), inn = () => K.groundCheck(sea, quay);
    t.ok(K.depthNav(quay) < 0, 'punktet ved kaia tørrfaller i sjøkartet (' + K.depthNav(quay).toFixed(1) + ' m)');
    S.plan = {wps:[], idx:0}; const g = inn(); t.ok(g && g.x < 0.21, 'Autonavs egen vei får aldri gå dit (' + (g && Math.round(g.x * 1000)) + ')'); S.plan = null; t.ok(!!inn(), 'og heller ikke en båt uten rute');
    S.plan = {wps:[], idx:0, manual:true}; t.eq(inn(), null, 'en rute spilleren har tegnet, går til kai som i dag');
    t.ok(!!K.groundCheck(at(900, 900), at(150, 900)), 'utenfor havna går hun på grunn på den, som i dag'); S.plan = null;
    t.eq([K.legHazard(sea, quay, 4).unsafe, K.legHazard(at(900, 900), at(150, 900), 4).unsafe], [false, true], 'etappen inn i havna er ikke gul, den over grunna utenfor er det');
    SJO.on = false; const h = [!!inn(), K.legHazard(sea, quay, 4).unsafe]; t.eq(h, [false, false], 'uten sjøkartets dybder: som før');
  } finally { for (const [n, f] of was) K.set(n, f); K.set('S', S0); SJO.on = false; SJO.list.length = 0; SJO.cell.clear(); SJO.lk = NaN; SJO.ver++; }
}
