// The coast's roads and fine land (core/01-world.js loadRoads, loadFine) and Senja's buildings (view3d/06-buildings-lights.js
// loadBuildings) are inflated where Blob reads fail (klynge:acc3c327, 03.12.2026): iOS Safari can fail to read a Blob as a stream
// (NotReadableError, «The I/O read operation failed.»), and each loader made a Blob of its bytes to get a stream for its
// DecompressionStream; the loader then threw, the roads, the fine coast or the buildings were left out, and the catch wrote a
// console.error («TypeError: NotReadableError: …»). Here they run with a Blob whose stream fails that way, and must still load.
import { readFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { deflateSync } from 'node:zlib';

// a Blob as WebKit's when its read fails: made fine, its stream errors
class IOSBlob extends Blob { stream(){ return new ReadableStream({start(c){ c.error(new DOMException('The I/O read operation failed.', 'NotReadableError')); }}); } }
const tryRun = async f => { try { return {v:await f()}; } catch (e){ return {e:String(e)}; } };

export default async function (t){
  const loadRoads = t.K.get('loadRoads'), loadFine = t.K.get('loadFine');   // (async functions: not in the harness's list of names)
  // the core looks Blob up as a global: Safari's for the time the loaders run
  const NodeBlob = globalThis.Blob;
  const ok = {roads:await tryRun(loadRoads), fine:await tryRun(loadFine)};
  globalThis.Blob = IOSBlob;
  let ios;
  try { ios = {roads:await tryRun(loadRoads), fine:await tryRun(loadFine)}; } finally { globalThis.Blob = NodeBlob; }
  for (const k of ['roads', 'fine']){
    const n = ok[k].v ? ok[k].v.length : 0;
    t.ok(n > 0, k + ' pakkes ut (' + (ok[k].e || n) + ')');
    t.ok(ios[k].v && ios[k].v.length === n, k + ' pakkes ut også der Blob-lesing feiler som på iOS (' + (ios[k].e || (ios[k].v && ios[k].v.length)) + ')');
  }

  // loadBuildings is a piece of G3 (view3d.js), not of the core: its own source, run with what it reads around it
  const SRC = join(dirname(fileURLToPath(import.meta.url)), '..', '..', 'src', 'js', 'view3d', '06-buildings-lights.js');
  const s = readFileSync(SRC, 'utf8'), a = s.indexOf('async function loadBuildings('), b = s.indexOf('\n  }\n', a);
  t.ok(a >= 0 && b > a, 'loadBuildings finnes i 06-buildings-lights.js');
  if (a < 0 || b < a) return;
  // one building: x, y (u16), then length, width, angle and type (u8), deflated as the page's bld element is
  const raw = new Uint8Array(8); new DataView(raw.buffer).setUint16(0, 100, true); new DataView(raw.buffer).setUint16(2, 200, true); raw.set([20, 12, 64, 3], 4);
  const el = {dataset:{n:'1', u:'1.3'}, textContent:deflateSync(raw).toString('base64')};
  const make = BlobImpl => new Function('document', 'Blob', 'b64bytes', 'LGm', 'LGrot', 'gridKey', 'bldOnUnit', 'DATAB',
    s.slice(a, b + 4) + '\nreturn loadBuildings;')({getElementById:id => id === 'bld' ? el : null}, BlobImpl, x => new Uint8Array(Buffer.from(x, 'base64')),
    p => p, () => 0, (x, z) => x + ':' + z, () => false, undefined);
  const bo = await tryRun(make(NodeBlob)), bi = await tryRun(make(IOSBlob));
  t.ok(bo.v && bo.v.n === 1 && Math.abs(bo.v.x[0] - 130) < 1e-9, 'bygningene pakkes ut (' + (bo.e || (bo.v && bo.v.x[0])) + ')');
  t.ok(bi.v && bi.v.n === 1 && Math.abs(bi.v.x[0] - 130) < 1e-9, 'bygningene pakkes ut også der Blob-lesing feiler som på iOS (' + (bi.e || (bi.v && bi.v.x[0])) + ')');
}
