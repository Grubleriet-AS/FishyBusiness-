// The middle versions made by tools/boats/mellom.mjs (steg 309, 28.12.2026): the other players' boats and the fleet within 150 m wear lodm,
// and Blender's Decimate gave it teeth along the paint's edges and crumpled walls. Each boat here must look like her own near model: the
// paint where it is there, the light on the walls as there, the stripes on the hull seen, nothing left out, and still a middle version.
// Seen red on the models from before 28.12.2026 (all five: colour 4.4-8.3 %, shade 14-27 %). A new export of one of them from Blender is
// red here until `node tools/boats/mellom.mjs <name>` has been run on it; a boat whose lodm that tool makes, is added to BOATS. The boats
// with a middle version built by their own script leave parts out on purpose and are not measured.
import fs from 'node:fs';
import { readGlb, readPart, avvik } from '../../tools/boats/mellom.mjs';

const BOATS = ['juksebat', 'teinekat', 'garnsjark', 'snurrevad11', 'snurrevad15'];
const MAX = {farge:2, skygge:5, borte:0.2, sunket:2.5};   // (% of the surface; 28.12.2026 the worst was snurrevad15: 1.2, 3.2, 0.03 and 0.9)

export default function (t){
  for (const nm of BOATS){
    const G = readGlb(Buffer.from(fs.readFileSync(new URL(`../../src/data/boat-${nm}.b64`, import.meta.url), 'utf8'), 'base64')), A = readPart(G, 'lod0'), B = readPart(G, 'lodm'), a = avvik(A, B, 12000);
    t.ok(B.idx.length / 3 <= 40000 && B.idx.length < A.idx.length, `${nm}: the middle version has at most 40 000 triangles (${B.idx.length / 3} of the near one's ${A.idx.length / 3})`);
    for (const [k, what] of [['farge', 'another colour than the near model'], ['skygge', 'light from another way than on the near model'], ['borte', 'nothing where the near model has a face'], ['sunket', 'a stripe or mark on the hull not seen']])
      t.ok(a[k] <= MAX[k], `${nm}: ${what} on at most ${MAX[k]} % (${a[k].toFixed(2)} %)`);
  }
}
