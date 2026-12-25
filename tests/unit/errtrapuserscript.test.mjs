// js/errtrap.js (klynge:a7a4444c, 25.12.2026): a user script (Tampermonkey and the like, or one an app's own browser puts in) that adds
// an inline <script> is stopped by the CSP, as it should be, and the trap told it as the game's («csp: script-src-elem inline», source
// «user-script:1:80670»). Its source file is «user-script» in Chromium (measured: any user-script: address is cut to its scheme, as
// chrome-extension: is); an address with something after the scheme is left out too. The game has no file of that name. An inline
// script stopped in the page itself, in a file of its own or with no source is still told.
import { readFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const SRC = readFileSync(join(dirname(fileURLToPath(import.meta.url)), '..', '..', 'src', 'js', 'errtrap.js'), 'utf8');

function csp(sourceFile, lineNumber, columnNumber){
  const noop = () => {}, window = {}, on = {};
  new Function('window', 'addEventListener', 'document', 'console', 'location', SRC)(window, (k, f) => { on[k] = f; },
    {addEventListener:noop, hidden:false}, {error:noop, warn:noop}, {href:'https://detstorebla.no/'});
  on.securitypolicyviolation({effectiveDirective:'script-src-elem', blockedURI:'inline', sourceFile, lineNumber, columnNumber});
  return window.DSB_ERRTRAP.q;
}

export default function (t){
  t.eq(csp('user-script', 1, 80670).length, 0, 'CSP-brudd fra et brukerskript (user-script, linje 1) meldes ikke');
  t.eq(csp('user-script:1', 1, 80670).length, 0, 'det samme med et nummer etter user-script');
  t.eq(csp('user-script', 214, 9).length, 0, 'det samme fra en senere linje i brukerskriptet');
  const q = csp('https://detstorebla.no/', 4100, 12);
  t.eq(q.length, 1, 'et inline-skript stoppet fra spillets egne linjer meldes fortsatt');
  t.eq(q[0] && q[0][0], 'csp: script-src-elem inline', 'og med samme melding som før');
  t.eq(csp('https://detstorebla.no/data/user-script-abc.js', 1, 5).length, 1, 'en egen fil med user-script i navnet meldes fortsatt');
  t.eq(csp('', 0, 0).length, 1, 'et inline-skript stoppet uten kildefil meldes fortsatt');
}
