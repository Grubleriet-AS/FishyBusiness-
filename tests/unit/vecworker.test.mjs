// The vec worker (core/01c-vec.js vecWorker) inflates a tile's entries where Blob reads fail (klynge:695a13c5, 02.12.2026): iOS Safari
// can throw NotReadableError («The I/O read operation failed.») when a Blob is read as a stream, and the worker made a Blob of every
// entry to get a stream for its DecompressionStream; each tile then went to the main thread with a console.error. Here the worker's own
// source runs with a Blob whose stream fails that way, and must still hand back the decoded tile, with no error.
import { resolveObjectURL } from 'node:buffer';
import { deflateRawSync } from 'node:zlib';

let workerUrl = null;
export const stubs = {Worker:function (url){ workerUrl = url; this.postMessage = () => {}; this.terminate = () => {}; }};

export default async function (t){
  const {vecWorker} = t.K;
  vecWorker();
  const src = workerUrl && await resolveObjectURL(workerUrl).text();
  t.ok(src && src.includes('onmessage'), 'vec-arbeideren lages fra sin egen kilde');
  if (!src) return;
  // a Blob as WebKit's when its read fails: made fine, its stream errors
  class IOSBlob extends Blob { stream(){ return new ReadableStream({start(c){ c.error(new DOMException('The I/O read operation failed.', 'NotReadableError')); }}); } }
  const run = async BlobImpl => {
    const posted = [];
    const onmessage = new Function('postMessage', 'Blob', 'var onmessage;\n' + src + '\nreturn onmessage;')(m => posted.push(m), BlobImpl);
    const J = {h:[{x:100, z:200, b:[[10.5, 4, 2, 5, 6, 90, 'Prøve']], g:[]}]};
    await onmessage({data:{id:7, tx:0, ty:0, T:50000, Q:[[0, 0], [1, 0], [1, 1], [0, 1]], keep:1, npc:new Uint8Array(deflateRawSync(Buffer.from(JSON.stringify(J)))), nn:1}});
    return posted[0] || {};
  };
  const ok = await run(Blob);
  t.ok(!ok.err && ok.r && ok.r.npc.length === 1 && ok.r.npc[0].boats[0].name === 'Prøve', 'arbeideren pakker ut og leser en flis (' + (ok.err || 'uten feil') + ')');
  const ios = await run(IOSBlob);
  t.ok(!ios.err && ios.r && ios.r.npc.length === 1 && ios.r.npc[0].boats[0].name === 'Prøve', 'arbeideren pakker ut en flis også der Blob-lesing feiler som på iOS (' + (ios.err || 'uten feil') + ')');
}
