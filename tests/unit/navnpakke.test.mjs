// The chart's names in a pack of their own (tools/map/navnpakke.mjs, issue #1082): built from the map the build copies (src/data/map
// here, Senja; the whole coast the same way), every chart tile's 'names' entry is in it byte for byte under the same key, in the same
// KMP1 form as the other packs, and the pack is a small part of the chart packs the search used to fetch.
import { readFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { createHash } from 'node:crypto';
import { navnPakke, lesPakke } from '../../tools/map/navnpakke.mjs';

export default function (t){
  const DIR = join(dirname(fileURLToPath(import.meta.url)), '..', '..', 'src', 'data', 'map');
  const man = JSON.parse(readFileSync(join(DIR, 'manifest.json'), 'utf8')), T = man.tile / man.block;
  const charts = man.packs.filter(p => p.kind === 'chart'), N = navnPakke(DIR, man);
  t.ok(charts.length > 0 && N, 'kartet har sjøkartpakker, og navnepakken blir laget (' + charts.length + ' pakker)');
  const P = lesPakke(N.buf), e = N.entry;
  t.eq([e.kind, e.file, e.hash, e.bytes], ['navn', 'navn-' + createHash('sha256').update(N.buf).digest('hex').slice(0, 12) + '.wasm', e.file.slice(5, 17), N.buf.length],
    'oppføringen i manifestet: slaget navn, fila med hashen av innholdet i navnet, og størrelsen');
  // every chart tile: the same names, byte for byte, under the key mapVec asks for (names:<tile x · T>:<tile y · T>)
  const diff = [], tiles = [];
  for (const p of charts) for (const tl of p.tiles || [p.tile]){
    const C = lesPakke(readFileSync(join(DIR, p.file))), key = b => b[0] === 'names' && b[1] === tl[0] * T && b[2] === tl[1] * T;
    const a = C.head.blocks.find(key), b = P.head.blocks.find(key);
    if (!a){ if (b) diff.push(tl + ': navn som ikke fantes'); continue; }
    tiles.push(tl.join(','));
    if (!b){ diff.push(tl + ': mangler'); continue; }
    if (a[5] !== b[5] || !C.b.subarray(C.at + a[3], C.at + a[3] + a[4]).equals(P.b.subarray(P.at + b[3], P.at + b[3] + b[4]))) diff.push(tl + ': ulike bytes');
  }
  t.eq(diff, [], 'hver flis har de samme navnene, byte for byte, under samme nøkkel');
  t.eq(e.tiles.map(x => x.join(',')).sort(), tiles.sort(), 'manifestet lister nøyaktig flisene som har navn');
  t.eq(P.head.blocks.every(b => b[0] === 'names'), true, 'pakken har bare navn');
  const chartBytes = charts.reduce((s, p) => s + p.bytes, 0);
  t.ok(e.bytes < 0.2 * chartBytes, 'navnepakken er en liten del av sjøkartpakkene (' + e.bytes + ' av ' + chartBytes + ' bytes)');
  t.eq(navnPakke(DIR, {...man, packs:man.packs.filter(p => p.kind !== 'chart')}), null, 'uten sjøkartpakker blir det ingen navnepakke');
}
