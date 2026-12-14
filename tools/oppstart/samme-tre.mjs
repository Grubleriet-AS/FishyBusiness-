// O2a's proof (docs/planer/oppstart.md): every inline script of a built page, as it is and through krymp, parsed by acorn (an
// independent parser) into the same syntax tree, positions left out. acorn is not a dependency of the game: install it where you
// like and point at it.
//   npm install --prefix tmp/verktoy acorn@8
//   ACORN=tmp/verktoy/node_modules/acorn/dist/acorn.mjs node tools/oppstart/samme-tre.mjs dist/index.html
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';
import { krymp } from './krymp.mjs';

const { parse } = await import(pathToFileURL(resolve(process.env.ACORN || 'tmp/verktoy/node_modules/acorn/dist/acorn.mjs')).href);
const page = readFileSync(process.argv[2] || 'dist/index.html', 'utf8');
const POS = new Set(['start', 'end', 'loc', 'range']);
const tree = code => JSON.stringify(parse(code, {ecmaVersion: 'latest', sourceType: 'script'}), (k, v) => POS.has(k) ? undefined : v);
let n = 0, bad = 0, before = 0, after = 0;
for (const m of page.matchAll(/<script>([\s\S]*?)<\/script>/g)){
  const a = m[1], b = krymp(a); n++; before += Buffer.byteLength(a); after += Buffer.byteLength(b);
  if (tree(a) !== tree(b)){ bad++; console.log('FEIL script %d (%d bytes): the tree differs', n, a.length); }
}
console.log(`${bad ? 'FEIL' : 'OK'} ${n} scripts, ${bad ? 'not all' : 'all'} the same tree; ${(before / 1e6).toFixed(2)} MB -> ${(after / 1e6).toFixed(2)} MB (${Math.round(100 * after / before)} %)`);
process.exit(bad ? 1 : 0);
