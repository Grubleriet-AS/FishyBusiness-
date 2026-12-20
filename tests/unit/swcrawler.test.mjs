// build.mjs, the app's registration of the service worker (klynge:c00449ac, 20.12.2026): Google's renderer (its crawler; the stack has
// «wrsParams.serviceWorkers.navigator.serviceWorker.register», SwiftShader, no game session) answers the registration with a bare
// «Error: Rejected». The page's catch handed it to console.warn, the error trap caught it as the game's, and it stood in the error list
// 68 times in a week («sw Error: Rejected»). The crawler's refusal is left out; a registration that fails at a player's is still told.
// The inline script is taken from build.mjs as it is written there and run with the browser stubbed.
import { readFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const BUILD = readFileSync(join(dirname(fileURLToPath(import.meta.url)), '..', '..', 'build.mjs'), 'utf8');
const m = /const reg = ([\s\S]*?);\n\s*const h = page\.indexOf/.exec(BUILD);
const REG = m ? new Function('return ' + m[1])() : '';
const BODY = (/<script>([\s\S]*?)<\/script>/.exec(REG) || [])[1] || '';

async function run(stack){
  const warns = [], on = {};
  const err = new Error('Rejected'); err.stack = stack;
  const navigator = {serviceWorker:{register:() => Promise.reject(err)}};
  new Function('navigator', 'addEventListener', 'console', BODY)(navigator, (k, f) => { on[k] = f; }, {warn:(...a) => warns.push(a)});
  if (on.load) on.load();
  for (let i = 0; i < 5; i++) await Promise.resolve();
  return warns.length;
}

export default async function (t){
  t.ok(BODY.includes('serviceWorker.register'), 'registreringen av service workeren finnes i build.mjs');
  t.eq(await run('Error: Rejected\n    at wrsParams.serviceWorkers.navigator.serviceWorker.register (<anonymous>:13:648)\n    at https://detstorebla.no/:30412:98'), 0,
    'Googles gjengiver (wrsParams) som nekter registreringen, meldes ikke som spillets feil');
  t.eq(await run('SecurityError: Failed to register a ServiceWorker\n    at https://detstorebla.no/:30412:98'), 1,
    'en registrering som feiler hos en spiller, meldes fortsatt');
  t.eq(await run(undefined), 1, 'en feil uten stakk meldes fortsatt');
}
