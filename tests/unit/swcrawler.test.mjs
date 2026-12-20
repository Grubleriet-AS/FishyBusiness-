// build.mjs, the app's registration of the service worker (klynge:c00449ac, 20.12.2026): Google's renderer (its crawler; the stack has
// «wrsParams.serviceWorkers.navigator.serviceWorker.register», SwiftShader, no game session) answers the registration with a bare
// «Error: Rejected». The page's catch handed it to console.warn, the error trap caught it as the game's, and it stood in the error list
// 68 times in a week («sw Error: Rejected»). The crawler's refusal is left out; a registration that fails at a player's is still told.
// Read from build.mjs as text, nothing of it run: the catch of the registration must hand the error to console.warn only behind a test
// of its stack, and that pattern (compiled as a RegExp, not as code) must take the crawler's stack and none of a player's.
import { readFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const BUILD = readFileSync(join(dirname(fileURLToPath(import.meta.url)), '..', '..', 'build.mjs'), 'utf8');
// (the inline script is a single-quoted string in build.mjs: \' is a quote and \\ a backslash in the page)
const line = BUILD.split('\n').find(l => l.includes("serviceWorker.register(\\'sw.js\\')")) || '';
const page = line.replace(/\\\\/g, '\u0000').replace(/\\'/g, "'").replace(/\u0000/g, '\\');
const caught = /\.catch\(e => \{ if \(!\/((?:\\\/|[^/])+)\/\.test\(e && e\.stack\)\) console\.warn\('sw', e\); \}\)/.exec(page);
const re = caught ? new RegExp(caught[1]) : null;
const hit = stack => !!re && re.test(String(stack));

export default function (t){
  t.ok(line.length > 0, 'registreringen av service workeren finnes i build.mjs');
  t.ok(!!re, "catch-en sender feilen til console.warn bare bak en sjekk av stakken (if (!/…/.test(e && e.stack)) console.warn('sw', e))");
  t.ok(hit('Error: Rejected\n    at wrsParams.serviceWorkers.navigator.serviceWorker.register (<anonymous>:13:648)\n    at https://detstorebla.no/:30412:98'),
    'Googles gjengiver (wrsParams) som nekter registreringen, meldes ikke som spillets feil');
  t.ok(!!re && !hit('SecurityError: Failed to register a ServiceWorker\n    at https://detstorebla.no/:30412:98'),
    'en registrering som feiler hos en spiller, meldes fortsatt');
  t.ok(!!re && !hit(undefined), 'en feil uten stakk meldes fortsatt');
}
