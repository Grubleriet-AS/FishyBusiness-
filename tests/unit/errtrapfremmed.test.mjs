// js/errtrap.js (klynge:c889025a, 05.12.2026): a script an app or the browser puts into the page (on iOS an app's own browser) runs as
// if it were on the page's first line, where the game has nothing (line 1 is <!doctype html>). Its console.error («Error handling click
// event: … e.className.slice …», 21 times on iOS from 02.12.2026) was caught as the game's own. A console.error whose every place is
// the page's line 1 is left out; one from the game (a line after the first, or a file of its own) or with no stack is still caught.
// The trap runs here in a function of its own with the browser stubbed and an Error whose stack is the one WebKit gave.
// The same for the CSP (klynge:16329545, 14.12.2026): on iOS an app's own browser (Facebook, Instagram) puts in a script on line 1 that
// asks for connect.facebook.net/en_US/pcm.js; the CSP stops it, as it should, and the trap told it as the game's («csp: script-src-elem
// …», source «https://detstorebla.no/:1:339»). A breach from the page's line 1 is left out; one from a later line or a file of its own
// is still told.
import { readFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const SRC = readFileSync(join(dirname(fileURLToPath(import.meta.url)), '..', '..', 'src', 'js', 'errtrap.js'), 'utf8');

function trap(stack, on = {}){
  const noop = () => {}, window = {}, document = {addEventListener:noop, hidden:false};
  const add = (k, f) => { on[k] = f; };
  const console = {error:noop, warn:noop};
  // (errtrap drops the first two lines of the stack of a new Error: the Error and the trap's own console.error)
  class E extends Error { constructor(m){ super(m); this.stack = stack; } }
  new Function('window', 'addEventListener', 'document', 'console', 'Error', 'location', SRC)(window, add, document, console, E,
    {href:'https://detstorebla.no/?v=1#x'});
  return {T:window.DSB_ERRTRAP, console, on};
}
const HEAD = 'Error: console.error\nconsole@https://detstorebla.no/:310:20\n';

export default function (t){
  const msg = "Error handling click event: TypeError: e.className.slice is not a function. (In 'e.className.slice(0,500)', 'e.className.slice' is undefined)";
  let r = trap(HEAD + '@https://detstorebla.no/:1:15971\n@https://detstorebla.no/:1:13260\n@https://detstorebla.no/:1:10346');
  r.console.error(msg);
  t.eq(r.T.q.length, 0, 'console.error fra et skript lagt inn i sida (WebKit, alt på linje 1) fanges ikke');
  r = trap(HEAD + '    at https://detstorebla.no/:1:15971\n    at h (https://detstorebla.no/:1:13260)');
  r.console.error(msg);
  t.eq(r.T.q.length, 0, 'det samme i V8-formatet fanges ikke');
  r = trap(HEAD + 'tutFinish@https://detstorebla.no/:9123:44\n@https://detstorebla.no/:1:10346');
  r.console.error('spillets egen feil');
  t.eq(r.T.q.length, 1, 'console.error fra spillet (en linje etter den første) fanges fortsatt');
  r = trap(HEAD + '@https://detstorebla.no/data/worker-abc.js:1:200');
  r.console.error('fra en egen fil');
  t.eq(r.T.q.length, 1, 'console.error fra en egen fil (linje 1 der) fanges fortsatt');
  r = trap('');
  r.console.error('uten stakk');
  t.eq(r.T.q.length, 1, 'console.error uten stakk fanges fortsatt');
  const csp = (sourceFile, lineNumber, blockedURI) => { const x = trap(''); x.on.securitypolicyviolation({effectiveDirective:'script-src-elem',
    blockedURI, sourceFile, lineNumber, columnNumber:339}); return x.T.q.length; };
  t.eq(csp('https://detstorebla.no/', 1, 'https://connect.facebook.net/en_US/pcm.js'), 0, 'CSP-brudd fra et skript lagt inn på linje 1 (pcm.js) meldes ikke');
  t.eq(csp('https://detstorebla.no/?v=2', 1, 'https://connect.facebook.net/en_US/pcm.js'), 0, 'det samme med spørring i adressen');
  t.eq(csp('https://detstorebla.no/', 4100, 'https://x.example/a.js'), 1, 'CSP-brudd fra spillets egne linjer meldes fortsatt');
  t.eq(csp('https://detstorebla.no/data/worker-abc.js', 1, 'blob'), 1, 'CSP-brudd fra en egen fil (linje 1 der) meldes fortsatt');
  t.eq(csp('', 0, 'https://x.example/b.png'), 1, 'CSP-brudd uten kildefil meldes fortsatt');
  // klynge:a7a4444c (18.12.2026): a user script (a userscript manager, an app's or a browser's own script) puts an inline script into the
  // page; its source is «user-script», never the game's, on every platform
  t.eq(csp('user-script', 1, 'inline'), 0, 'CSP-brudd fra et brukerskript (user-script) meldes ikke');
  t.eq(csp('user-script:3', 1, 'inline'), 0, 'det samme med nummer i kilden');
  t.eq(csp('https://detstorebla.no/', 4100, 'inline'), 1, 'inline stoppet på spillets egne linjer meldes fortsatt');
}
