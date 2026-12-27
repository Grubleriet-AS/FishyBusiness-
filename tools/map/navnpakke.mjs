// The chart's place names in one small pack of their own (issue #1082, 26.12.2026). The search in the chart plotter (ui/03f-search.js)
// fetched every chart pack of the coast to read their names (62 packs, 12.1 MB, kart-og-terreng.md); the names are about a tenth of
// a chart pack. build.mjs calls navnPakke(dir, man) on the map it copies to dist/map: the 'names' entry of every chart tile is copied
// byte for byte (still deflated) into a pack of the same KMP1 form as the others (01b-mapdata.js mapLoad), listed in the manifest
// with kind 'navn' and the tiles it holds, so the page reads a tile's names from it by the same mapVec and chartNamesOf as from the
// tile's own chart pack.
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { createHash } from 'node:crypto';

// a KMP1 pack's head and bytes: 'KMP1', the head's length (u32, little-endian), the head as JSON ({blocks:[[name, bx, by, at, len, n], …]}),
// then the entries, each at 8 + head length + at
export function lesPakke(b){
  if (b.subarray(0, 4).toString('latin1') !== 'KMP1') throw new Error('navnpakke: not a map pack');
  const hl = b.readUInt32LE(4); return {head:JSON.parse(b.subarray(8, 8 + hl).toString('utf8')), at:8 + hl, b};
}
// the pack of names for the chart packs a manifest lists (dir: the folder its files are in); null when no chart tile has names
export function navnPakke(dir, man){
  const T = man.tile / man.block, blocks = [], parts = [], tiles = []; let at = 0;
  for (const p of man.packs.filter(p => p.kind === 'chart')){
    const P = lesPakke(readFileSync(join(dir, p.file)));
    for (const t of p.tiles || [p.tile]){
      const e = P.head.blocks.find(e => e[0] === 'names' && e[1] === t[0] * T && e[2] === t[1] * T);
      if (!e) continue;
      const bytes = P.b.subarray(P.at + e[3], P.at + e[3] + e[4]);
      blocks.push(['names', e[1], e[2], at, e[4], e[5] || 0]); parts.push(bytes); tiles.push([t[0], t[1]]); at += e[4];
    }
  }
  if (!tiles.length) return null;
  const head = Buffer.from(JSON.stringify({blocks}), 'utf8'), len = Buffer.alloc(4); len.writeUInt32LE(head.length);
  const buf = Buffer.concat([Buffer.from('KMP1', 'latin1'), len, head, ...parts]);
  const hash = createHash('sha256').update(buf).digest('hex').slice(0, 12), file = 'navn-' + hash + '.wasm';
  return {buf, entry:{file, hash, kind:'navn', tiles, box:null, bytes:buf.length}};
}
