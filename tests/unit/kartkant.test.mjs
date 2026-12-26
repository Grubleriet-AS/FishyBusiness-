// The map along a tile's edge, when the next tile has not come (25.12.2026; core/01b-mapdata.js mapViewReady): the views ask it whether the
// map under a box is in, and then read the depth all over the box. The depth is read from the cells beside the point too (depthWater), so
// with the box ending just inside the edge the answer was yes and the read threw «block … is not loaded», and the 3D frame was lost.
// Two tiles side by side with sea in both, the west one in and the east one not:
//   wherever mapViewReady says yes to a box, the depth can be read in every corner of it, for boxes ending from 1 m to 400 m from the edge
//   where it says no, it asks for the east tile's pack, and runs then() when that has come; then it says yes
//   a box well inside the west tile is answered yes without asking for anything
import zlib from 'node:zlib';
const LAY = {mask:{c:0.025, ix0:-6000, iy0:-38000, nx:64000, ny:106800, n:400, type:'u8', kind:'sim', dec:null}, depth:{c:0.05, ix0:-3000, iy0:-19000, nx:32000, ny:53400, n:200, type:'i16', kind:'sim', dec:'half'}};
// a pack as tools/map/pack.py writes it is not needed here: the blocks are zeros (no land; no depth in the cells, so depthWater looks two
// cells round the point, as far out as it ever reads), one stream for each layer
const Z = {mask:zlib.deflateRawSync(new Uint8Array(400 * 400)), depth:zlib.deflateRawSync(new Uint8Array(2 * 200 * 200))};
const BUF = new Uint8Array(Buffer.concat([Z.mask, Z.depth]));
export default async function (t){
  const K = t.K, MAPD = K.MAPD; globalThis.fflate = {inflateSync:b => new Uint8Array(zlib.inflateRawSync(b))};
  let id = 40; for (const n in LAY) MAPD.L[n] = Object.assign({name:n, id:id++, bx:NaN, by:NaN, ox:NaN, oy:NaN, b:null, k:K.mapLayerK(LAY[n])}, LAY[n]);
  MAPD.man = {tile:50, block:10}; const [TX, TY] = [8, 19], EDGE = (TX + 1) * 50, y = TY * 50 + 25;
  const fill = pk => { pk.idx = new Map(); for (let j = 0; j < 5; j++) for (let i = 0; i < 5; i++){ const at = (pk.tile[0] * 5 + i) + ':' + (pk.tile[1] * 5 + j); pk.idx.set('mask:' + at, [0, Z.mask.length]); pk.idx.set('depth:' + at, [Z.mask.length, Z.depth.length]); } pk.buf = BUF; return pk; };
  const mk = tx => { const pk = {file:'sim-' + tx + '.wasm', hash:'p' + tx, kind:'sim', tile:[tx, TY], bytes:1, buf:null, idx:null, vec:{}}; MAPD.byTile.set('sim:' + tx + ':' + TY, pk); return pk; };
  const west = fill(mk(TX)), east = mk(TX + 1), asked = []; let come = null;
  K.set('mapLoad', pk => { asked.push(pk.file); return new Promise(r => { come = () => { fill(pk); r(pk); }; }); });
  const read = (x0, x1) => { for (const p of [{x:x0, y:y - 1}, {x:x1, y:y - 1}, {x:x0, y:y + 1}, {x:x1, y:y + 1}]) K.depthWater(p); };
  const bad = []; let yes = 0, no = 0;
  for (let d = 0.001; d <= 0.4; d += 0.0085){ const x0 = EDGE - d - 2.2, x1 = EDGE - d; if (!K.mapViewReady(x0, y - 1, x1, y + 1, () => {})){ no++; continue; } yes++;
    try { read(x0, x1); } catch (e){ bad.push(Math.round(d * 1000) + ' m: ' + e.message); } }
  t.eq(bad, [], 'der kartet meldes inne, kan dybden leses i hele ruta, helt ut mot flisekanten');
  t.ok(yes > 10 && no > 5, 'både ja og nei er prøvd (' + yes + ' ja, ' + no + ' nei)');
  t.ok(asked.length === no && asked.every(f => f === east.file), 'der det sies nei, bes det om flisa på den andre sida');
  asked.length = 0; t.ok(K.mapViewReady(EDGE - 20, y - 1, EDGE - 10, y + 1, () => {}) && !asked.length, 'godt inne i flisa: ja, og ingenting hentes');
  let ran = 0; const r = K.mapViewReady(EDGE - 2.25, y - 1, EDGE - 0.05, y + 1, () => { ran++; }); come(); await new Promise(f => setImmediate(f));
  t.ok(!r && ran === 1 && K.mapViewReady(EDGE - 2.25, y - 1, EDGE - 0.05, y + 1, () => {}), 'når flisa er kommet, sies det fra, og svaret blir ja');
  read(EDGE - 2.25, EDGE - 0.001); t.ok(true, 'og dybden leses over kanten');
}
