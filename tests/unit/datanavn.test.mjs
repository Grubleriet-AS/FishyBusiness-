// The data files' published names (klynge:5b3cae73, 16.12.2026): build.mjs puts each data element out as data/<id>-<hash>.bin, so
// the element id is in the URL. «fart» (Norwegian for speed) is a word on the keyword lists of school and office web filters: two
// players on Windows got HTTP 403 for data/fart-r-….bin and nothing else, 39 times over a week (our Caddy never answers 403), and
// lost the speed limits' areas. No id may hold such a word as a part of its own (between dashes), and the speed limits' element, the
// one that includes data/fart-r.b64, must be read by the same id in the boot (ui/11-boot.js) and in its reader (core/05e-sjovei.js).
import { readFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..', '..');
const read = p => readFileSync(join(ROOT, p), 'utf8');
// (whole parts only: «passasjer» holds «ass» and loads for everyone, so the filters match a word, not a substring)
const BLOCKED = ['fart', 'sex', 'porn', 'xxx', 'ass', 'piss', 'shit', 'crap', 'butt', 'poop', 'nude'];

export default function (t){
  const html = read('src/index.html');
  const els = [...html.matchAll(/<script id="([^"]+)" type="application\/octet-stream">@include\(([^)]+)\)/g)].map(m => ({id:m[1], src:m[2]}));
  t.ok(els.length > 50, 'malen har dataelementene (' + els.length + ')');
  const bad = els.filter(e => e.id.toLowerCase().split(/[-_.]/).some(w => BLOCKED.includes(w))).map(e => e.id);
  t.eq(bad.join(' '), '', 'ingen datafil har et ord nettfiltre stenger i adressen');
  const fg = els.find(e => e.src === 'data/fart-r.b64');
  t.ok(!!fg, 'fartsgrensenes element finnes i malen');
  if (!fg) return;
  const q = "'" + fg.id + "'", boot = read('src/js/ui/11-boot.js'), sj = read('src/js/core/05e-sjovei.js');
  t.eq(boot.split("el.id === " + q).length - 1, 2, 'oppstarten henter det tidlig og tåler at det ikke kommer (' + fg.id + ')');
  t.ok(sj.includes("DATAB.has(" + q + ")") && sj.includes("getElementById(" + q + ")") && sj.includes("MODELS.failed.includes(" + q + ")"), 'fartsgrensene leser det samme elementet');
  t.ok(read('tools/oppstart/budsjett.mjs').includes(q), 'budsjettet regner det med før brevet');
}
