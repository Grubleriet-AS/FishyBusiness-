// The fog in the world's shaders (AIR's fin() in view3d/01-shaders.js) takes length() of the eye-to-point vector in metres. A GPU that
// keeps mediump as 16-bit floats (Apple's: iPhone, iPad) gets dot(v, v) past 65 504 at 256 m: infinity, the fog's mix at 1, and the
// thing drawn in the fog's colour. So every fragment shader that takes in AIR asks for highp (literally, or through FS_HP, which falls
// back to mediump only where the GPU has no highp in the fragment stage). Found 02.12.2026: the textured shader (TEX_FS, 12-skiff.js:
// signs, flags, name boards, buoys, gauges) was mediump.
import { readFileSync, readdirSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const DIR = join(dirname(fileURLToPath(import.meta.url)), '..', '..', 'src', 'js', 'view3d');

export default function (t){
  // the bound itself: 256 m along one axis is 65 536 squared
  t.ok(256 * 256 > 65504 && 255 * 255 < 65504, 'dot(v, v) går over 16-biters tall ved 256 m');
  let n = 0;
  for (const file of readdirSync(DIR).filter(f => f.endsWith('.js')).sort()){
    const src = readFileSync(join(DIR, file), 'utf8');
    // one statement each: from «const NAME = » to the semicolon that ends the line
    for (const m of src.matchAll(/const (\w+_?FS\w*) = ([\s\S]*?);\n/g)){
      if (!/\bAIR\b/.test(m[2]) || /^\s*(?:function|\()/.test(m[2])) continue;
      n++;
      const hp = /precision highp float/.test(m[2]) || /\bFS_HP\b/.test(m[2]);
      t.ok(hp, file + ': ' + m[1] + ' har tåka (AIR) og ber om highp');
    }
  }
  t.ok(n >= 5, 'testen fant skyggeleggerne med tåka (' + n + ')');
}
