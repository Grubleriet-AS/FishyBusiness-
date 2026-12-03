// The dither in the pub's and the naust's shaders (ui/09b-pub.js, ui/09c-naust3d.js), worked out as a GPU that keeps mediump as 16-bit
// floats (Apple's: iPhone, iPad) works it out. In the hash before, sin(dot(gl_FragCoord.xy, (12.9898, 78.233))) · 43758.5453, the dot
// product went past 65 504 in the upper part of a tall screen: infinity, then NaN, and the room black above a slanting line (players on Discord
// 02.12.2026: «Puben har vært slik hos meg siden jeg startet»). Every pixel of a screen up to 2048 × 2048 drawing-buffer pixels must
// give a finite dither within ±½.
import { readFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const HERE = dirname(fileURLToPath(import.meta.url)), UI = join(HERE, '..', '..', 'src', 'js', 'ui');
const F16 = 65504;
// a number rounded to a 16-bit float (round to nearest; past the largest finite one it is infinity)
function f16(x){
  if (!Number.isFinite(x) || x === 0) return x;
  const a = Math.abs(x); if (a >= 65520) return Math.sign(x) * Infinity;
  const e = Math.max(-14, Math.floor(Math.log2(a))), st = Math.pow(2, e - 10);
  return Math.sign(x) * Math.round(a / st) * st;
}
const fract = x => f16(x - Math.floor(x));
// the dither of one pixel as the shader's text has it, in 16-bit steps; null when the text has neither the old nor the new form
function dither(fs, x, y){
  let m = fs.match(/fract\(sin\(dot\(gl_FragCoord\.xy,vec2\(([\d.]+),([\d.]+)\)\)\)\*([\d.]+)\)-0\.5/);
  if (m){ const d = f16(f16(x * +m[1]) + f16(y * +m[2])); return fract(f16(f16(Math.sin(d)) * +m[3])) - 0.5; }
  m = fs.match(/vec2 q=mod\(gl_FragCoord\.xy,([\d.]+)\);float n=fract\(([\d.]+)\*fract\(dot\(q,vec2\(([\d.]+),([\d.]+)\)\)\)\)-0\.5/);
  if (m){ const N = +m[1], q = [f16(x % N), f16(y % N)], d = f16(f16(q[0] * +m[3]) + f16(q[1] * +m[4])); return fract(f16(+m[2] * fract(d))) - 0.5; }
  return null;
}

export default function (t){
  for (const file of ['09b-pub.js', '09c-naust3d.js']){
    const src = readFileSync(join(UI, file), 'utf8'), m = src.match(/const FS = '(precision mediump float;[^\n]*?gl_FragColor[^\n]*?)';/s) || src.match(/const FS = '(precision mediump float;[\s\S]*?gl_FragColor=[^']*)';/);
    t.ok(!!m, file + ': skyggeleggeren for rommet er funnet');
    if (!m) continue;
    const fs = m[1].replace(/'\s*\+\s*'/g, '');
    t.ok(dither(fs, 10.5, 10.5) !== null, file + ': støyen har en form testen kjenner');
    if (dither(fs, 10.5, 10.5) === null) continue;
    let bad = 0, first = null, lo = 1, hi = -1;
    for (let y = 0.5; y < 2048; y += 3) for (let x = 0.5; x < 2048; x += 5){
      const n = dither(fs, x, y);
      if (!Number.isFinite(n) || n < -0.5 || n > 0.5){ bad++; if (!first) first = [x, y]; } else { lo = Math.min(lo, n); hi = Math.max(hi, n); }
    }
    t.ok(bad === 0, file + ': støyen er endelig og innenfor ±½ i 16-biters tall over hele skjermen' + (bad ? ' (' + bad + ' piksler gale, første i ' + first + ')' : ''));
    t.ok(hi - lo > 0.9, file + ': støyen spenner fortsatt over hele trinnet (' + lo.toFixed(2) + ' til ' + hi.toFixed(2) + ')');
  }
}
