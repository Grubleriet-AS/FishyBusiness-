// The roads and the fine coastline (core/01-world.js loadRoads, loadFine) inflate where Blob reads fail (klynge:8dead4b1, 04.12.2026):
// iOS Safari can throw NotReadableError («The I/O read operation failed.») when a Blob is read as a stream, and both made a Blob of
// their bytes to get a stream for the DecompressionStream; the start then wrote the error to the console (11-boot.js) and the 3D view
// went without roads or the fine coast. Here they run with a Blob whose stream fails that way, and must still give the same result.
export default async function (t){
  const loadRoads = t.K.get('loadRoads'), loadFine = t.K.get('loadFine');   // (async functions are not among t.K's names)
  const roads = await loadRoads(), fine = await loadFine();
  t.ok(roads.length > 0 && fine.length > 0, 'veiene og den fine kysten pakkes ut (' + roads.length + ' veier, ' + fine.length + ' polygoner)');
  // a Blob as WebKit's when its read fails: made fine, its stream errors
  class IOSBlob extends Blob { stream(){ return new ReadableStream({start(c){ c.error(new DOMException('The I/O read operation failed.', 'NotReadableError')); }}); } }
  const real = globalThis.Blob; globalThis.Blob = IOSBlob;
  const run = async f => { try { return await f(); } catch (e){ return String(e); } };
  let r2, f2;
  try { r2 = await run(loadRoads); f2 = await run(loadFine); } finally { globalThis.Blob = real; }
  t.ok(Array.isArray(r2) && r2.length === roads.length, 'veiene pakkes ut også der Blob-lesing feiler som på iOS (' + (Array.isArray(r2) ? r2.length + ' veier' : r2) + ')');
  t.ok(Array.isArray(f2) && f2.length === fine.length, 'den fine kysten pakkes ut også der Blob-lesing feiler som på iOS (' + (Array.isArray(f2) ? f2.length + ' polygoner' : f2) + ')');
}
