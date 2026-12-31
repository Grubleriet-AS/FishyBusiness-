// The game's core in Node over the whole coast's chart, for the measurements that ask the game about real places (steg 278 and 279:
// snurrevad_lov.mjs and snurrevad_fangst.mjs). Needs the whole coast: python3 tools/map/release.py && python3 tools/map/game.py
//   const K = core(['P', 'rulesAt', …]);  K.set('S', K.newState());  await K.mapStart();  for await (const L of tiles(K, casts, 3)) …
import { readFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import zlib from 'node:zlib';
import { utvid } from '../ci/byggmerke.mjs';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..', '..'), SRC = join(ROOT, 'src'), GAME = join(ROOT, 'tools', 'map', 'out', 'game');
const NEED = ['MAPD', 'mapStart', 'mapNeed', 'mapSimAt', 'P', 'LL', 'EPOCH', 'newState'];

// the core as tests/unit/run.mjs puts it together, and a fetch that reads the packs. K.set(name, value) assigns to a name of the core,
// K.S() is the state now, and K has the names asked for besides NEED
export function core(names = []){
  const files = [...readFileSync(join(SRC, 'index.html'), 'utf8').matchAll(/@include\((js\/core\/[^)]+)\)/g)].map(m => m[1]);
  const src = files.map(f => `// ---- ${f}\n` + utvid(SRC, f)).join('\n'), noop = () => {};
  // (the world's own draws when the core is read are the same each time, so a measurement is too)
  let frø = 17; const w = {Math:Object.assign(Object.create(Math), {random:() => (frø = frø * 16807 % 2147483647) / 2147483647}), document:{getElementById:() => null, querySelector:() => null, querySelectorAll:() => [], createElement:() => ({style:{}, getContext:() => null}), addEventListener:noop, readyState:'complete', hidden:false, body:{}, documentElement:{}},
    localStorage:{getItem:() => null, setItem:noop, removeItem:noop}, navigator:{userAgent:'node', language:'nb'}, location:undefined, addEventListener:noop, matchMedia:() => ({matches:false, addEventListener:noop}),
    requestAnimationFrame:() => 0, setInterval:() => 0, Worker:undefined, Image:function (){}, Audio:function (){}, screen:{width:1280, height:800},
    fetch:async url => { const b = readFileSync(join(GAME, String(url).split('?')[0].replace(/^map\//, ''))); return {ok:true, status:200, body:new Blob([b]).stream(), json:async () => JSON.parse(b.toString('utf8')), arrayBuffer:async () => b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength)}; }};
  w.window = w.self = w; globalThis.fflate = {inflateSync:b => new Uint8Array(zlib.inflateRawSync(b))};
  const P = Object.keys(w), all = [...new Set([...NEED, ...names])];
  return new Function(...P, src + `\nconst K = {set:(n, v) => { K.v = v; eval(n + ' = K.v'); }}; for (const n of ${JSON.stringify(all)}) { try { K[n] = eval(n); } catch (e) {} } K.S = () => S; return K;`)(...P.map(k => w[k]));
}
// Norwegian clock time of an instant in UTC, as the game's own hour (gDate reads its fields as UTC)
const OSLO = new Intl.DateTimeFormat('sv-SE', {timeZone:'Europe/Oslo', year:'numeric', month:'2-digit', day:'2-digit', hour:'2-digit', minute:'2-digit'});
export const localMs = iso => Date.parse(OSLO.format(new Date(iso)).replace(' ', 'T') + 'Z');
// what the chart has loaded, let go again: the whole coast is more than the memory holds
export function mapFree(K){
  const {MAPD} = K, drop = pk => { pk.buf = null; pk.idx = null; pk.vec = null; pk.load = null; pk.coast = null; pk.coastQ = null; };
  for (const pk of MAPD.packs) if (pk.kind !== 'core' && pk.buf) drop(pk);
  for (const pk of MAPD.byTile.values()) if (pk.buf) drop(pk);
  MAPD.blk.clear(); MAPD.bytes = 0; for (const n in MAPD.L){ const l = MAPD.L[n]; l.bx = l.by = l.ox = l.oy = NaN; l.b = null; }
}
// the things with a place (.p, km in the grid) a tile of the chart at a time, with the chart loaded r km round each of them. del: [i, n],
// every n-th tile, so several run side by side
export async function* tiles(K, list, r, del = [1, 1]){
  const T = K.MAPD.man.tile, groups = new Map(); let i = 0;
  for (const c of list){ const k = Math.floor(c.p.x / T) + ':' + Math.floor(c.p.y / T); (groups.get(k) || groups.set(k, []).get(k)).push(c); }
  for (const [, L] of [...groups].sort()){ if (i++ % del[1] !== del[0] - 1) continue; for (const c of L) await K.mapNeed(c.p, r); yield L; mapFree(K); }
}
