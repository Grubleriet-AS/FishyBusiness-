// The detail map from Kartverket's terrain model, the layer 'dtm' (DTM D2, steg 186, 02.12.2026; core/01b-mapdata.js dtmBlock, dtmAt;
// tools/map/dtm.py writes it): 10 m texels, three bytes each as three planes through the median predictor ('u8x3p'), one pack per
// 10 km block. Checked with a real pack of the release dtm-16 (block 85,35 by Malangen, tests/unit/dtm-85-35.fasit.wasm) against what
// tools/map/dtm.py reads in it (the SHA-256 of the three planes, the texels with data, single texels):
//   the manifest files a block's pack under its block (MAPD.byBlock), not under a tile, and mapPacksIn('dtm') finds it by its box
//   the planes come out byte for byte as Python's (the median predictor, three planes, raw deflate)
//   dtmAt gives the normal and the sky at a texel, and null where there is no data (the sky's byte 0)
//   a block without a pack, a pack that has not come, and no layer at all give null, and none counts in MAPD.miss
//   (D3, steg 187) mapBlockWarm unpacks the three planes in a worker of their own (mapDecodeOff, DECW_MSG), byte for byte as mapBlock,
//   and without workers on the page's thread as before
import zlib from 'node:zlib';
import { readFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { resolveObjectURL } from 'node:buffer';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
const HERE = dirname(fileURLToPath(import.meta.url));
const FILE = 'dtm-85-35-b67c1c017a8f.wasm', BYTES = readFileSync(join(HERE, 'dtm-85-35.fasit.wasm'));
const LAYER = {c:0.01, ix0:-15000, iy0:-95000, nx:160000, ny:267000, n:1000, type:'u8x3p', kind:'dtm', dec:'nzs'};
const MAN = {v:2, frame:'utm33', block:10, tile:50, layers:{dc:{c:0.1, ix0:-1500, iy0:-9500, nx:16000, ny:26700, n:100, type:'f32', kind:'sim', dec:null}, dtm:LAYER},
  packs:[{file:FILE, hash:'b67c1c017a8f', kind:'dtm', tile:[17, 7], block:[85, 35], box:[850, 350, 860, 360], bytes:BYTES.length}]};
// a Worker that runs the blob's source here, as the browser would in its own thread (the messages go through setImmediate)
let WMSG = 0;
class FakeWorker {
  constructor(url){ this.ready = resolveObjectURL(url).text().then(src => { const self = {postMessage:d => setImmediate(() => this.onmessage({data:d}))}; new Function('self', src)(self); this.self = self; }); }
  postMessage(d){ WMSG++; this.ready.then(() => this.self.onmessage({data:d})); }
  terminate(){}
}
export const stubs = {fetch:async () => ({ok:true, status:200, json:async () => JSON.parse(JSON.stringify(MAN))}), Worker:FakeWorker};
export default async function (t){
  const K = t.K, MAPD = K.MAPD;
  t.ok(typeof K.dtmBlock === 'function' && typeof K.dtmAt === 'function', 'lasteren har dtmBlock og dtmAt');
  if (typeof K.dtmBlock !== 'function') return;
  globalThis.fflate = {inflateSync:b => new Uint8Array(zlib.inflateRawSync(b))};
  t.ok(K.dtmBlock(85, 35) === null && K.dtmAt(855000, 355000) === null, 'uten laget: null');
  await K.get('mapStart')();
  const pk = MAPD.byBlock.get('dtm:85:35');
  t.ok(!!pk && pk.file === FILE && ![...MAPD.byTile.keys()].some(k => k.startsWith('dtm:')), 'manifestet legger pakken under blokka (byBlock), ikke under flisa');
  t.eq(K.mapLayerK(MAPD.L.dtm), 1, 'laget leses som bytene er (k)');
  t.eq(K.mapPacksIn('dtm', 851, 351, 852, 352).map(p => p.file), [FILE], 'mapPacksIn finner blokkas pakke i en boks inne i den');
  t.eq(K.mapPacksIn('dtm', 845, 345, 849, 349).length + K.mapPacksIn('dtm', 861, 351, 869, 359).length, 0, 'og ingen pakke utenfor den');
  // not in yet: null, not an error
  MAPD.miss = 0;
  t.ok(K.dtmBlock(85, 35) === null && K.dtmAt(855000, 355000) === null && MAPD.miss === 0, 'pakken ikke hentet: null, ikke telt i MAPD.miss');
  // the pack as mapLoad would have it
  const b = new Uint8Array(BYTES), hl = b[4] | b[5] << 8 | b[6] << 16 | b[7] << 24, head = JSON.parse(new TextDecoder().decode(b.subarray(8, 8 + hl))), at = 8 + hl;
  pk.idx = new Map(head.blocks.map(e => [e[0] + ':' + e[1] + ':' + e[2], [at + e[3], e[4]]])); pk.buf = b; pk.vec = {};
  t.eq(head.block, [85, 35], 'pakkens hode har blokka');
  const B = K.dtmBlock(85, 35);
  t.ok(B instanceof Uint8Array && B.length === 3e6, 'blokka er tre plan, 3 MB');
  t.eq(createHash('sha256').update(B).digest('hex').slice(0, 16), '94343401d6103e90', 'planene er de samme som dtm.py leser (SHA-256)');
  let data = 0; for (let i = 2e6; i < 3e6; i++) if (B[i]) data++;
  t.eq(data, 89400, 'tekslene med data (himmelbyten over 0)');
  // texels: x = (85 * 1000 + i + 0.5) * 10 m, z likewise; the steepest one (907, 949) and the first (0, 0), as dtm.py decode reads them
  const X = i => (85000 + i + 0.5) * 10, Z = j => (35000 + j + 0.5) * 10;
  const s = K.dtmAt(X(907), Z(949));
  t.ok(!!s, 'den bratteste teksla har data');
  if (s){ t.near(s.nx, (41 - 128) / 127, 1e-9, 'normalens x'); t.near(s.nz, (172 - 128) / 127, 1e-9, 'normalens z'); t.near(s.ny, 0.6409, 5e-5, 'normalens y'); t.near(s.sky, (169 - 1) / 254, 1e-9, 'himmellyset'); }
  const f = K.dtmAt(X(0), Z(0));
  t.ok(!!f && Math.abs(f.nx - (185 - 128) / 127) < 1e-9 && Math.abs(f.sky - 196 / 254) < 1e-9, 'første teksel (185, 143, 197)');
  t.ok(K.dtmAt(X(130), Z(0)) === null, 'en teksel uten data (rad 0, kolonne 130) gir null');
  // a block with no pack (the open sea, beyond 5 km, Svalbard): null, and nothing counted
  MAPD.miss = 0;
  t.ok(K.dtmBlock(86, 35) === null && K.dtmAt(865000, 355000) === null && K.dtmBlock(-300, -300) === null && MAPD.miss === 0, 'en blokk uten pakke gir null, ikke telt i MAPD.miss');
  t.ok(MAPD.bytes >= 3e6, 'blokka står i kartbufferen (MAPD.bytes)');
  // D3: the block unpacked off the page's thread (mapBlockWarm: fflate's worker inflates, a worker of its own runs med8 on the three planes)
  t.ok(typeof K.mapDecodeOff === 'function', 'lasteren har mapDecodeOff');
  if (typeof K.mapDecodeOff !== 'function') return;
  const key = K.gridKey(85, 35) * 64 + MAPD.L.dtm.id, drop = () => { const a = MAPD.blk.get(key); if (a){ MAPD.blk.delete(key); MAPD.bytes -= a.byteLength; } };
  globalThis.fflate.inflate = (buf, o, cb) => setImmediate(() => cb(null, new Uint8Array(zlib.inflateRawSync(buf))));
  drop(); WMSG = 0; const bytes0 = MAPD.bytes;
  const ok1 = await K.mapBlockWarm(MAPD.L.dtm, 85, 35), W1 = MAPD.blk.get(key);
  t.ok(ok1 === true && W1 instanceof Uint8Array && W1.length === 3e6, 'mapBlockWarm legger blokka i kartbufferen');
  t.eq(W1 ? createHash('sha256').update(W1).digest('hex').slice(0, 16) : null, '94343401d6103e90', 'pakket ut i workeren: de samme planene');
  t.eq(WMSG, 1, 'planene ble pakket ut i workeren, ikke her (meldinger til den)');
  t.eq(MAPD.bytes - bytes0, 3e6, 'og telt i MAPD.bytes');
  t.ok(K.dtmBlock(85, 35) === W1, 'dtmBlock gir blokka som ligger der, uten å pakke ut igjen');
  // the other layers, and the dtm layer where workers failed (DECW false): unpacked here, as before
  const e0 = pk.idx.get('dtm:85:35'), raw = new Uint8Array(zlib.inflateRawSync(pk.buf.subarray(e0[0], e0[0] + e0[1])));
  WMSG = 0; const a2 = await K.mapDecodeOff({...MAPD.L.dtm, type:'u8p'}, raw.subarray(0, 1e6));
  t.ok(a2 instanceof Uint8Array && a2.length === 1e6 && WMSG === 0, 'de andre lagene pakkes ut her som før');
  K.set('DECW', false); WMSG = 0; const a3 = await K.mapDecodeOff(MAPD.L.dtm, raw);
  t.ok(WMSG === 0 && a3.length === 3e6 && createHash('sha256').update(a3).digest('hex').slice(0, 16) === '94343401d6103e90', 'uten worker: pakket ut her, de samme planene');
}
