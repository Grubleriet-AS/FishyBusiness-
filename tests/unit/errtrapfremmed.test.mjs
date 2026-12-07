// js/errtrap.js (klynge:c889025a, 05.12.2026): a script an app or the browser puts into the page (on iOS an app's own browser) runs as
// if it were on the page's first line, where the game has nothing (line 1 is <!doctype html>). Its console.error («Error handling click
// event: … e.className.slice …», 21 times on iOS from 02.12.2026) was caught as the game's own. A console.error whose every place is
// the page's line 1 is left out; one from the game (a line after the first, or a file of its own) or with no stack is still caught.
// The trap runs here in a function of its own with the browser stubbed and an Error whose stack is the one WebKit gave.
import { readFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const SRC = readFileSync(join(dirname(fileURLToPath(import.meta.url)), '..', '..', 'src', 'js', 'errtrap.js'), 'utf8');

function trap(stack){
  const noop = () => {}, window = {}, document = {addEventListener:noop, hidden:false}, on = {};
  const console = {error:noop, warn:noop};
  // (errtrap drops the first two lines of the stack of a new Error: the Error and the trap's own console.error)
  class E extends Error { constructor(m){ super(m); this.stack = stack; } }
  new Function('window', 'addEventListener', 'document', 'console', 'Error', 'location', SRC)(window, (k, f) => { on[k] = f; }, document, console, E,
    {href:'https://detstorebla.no/?v=1#x'});
  return {T:window.DSB_ERRTRAP, console, on};
}
// a promise rejected and not handled, with an Error whose stack is the one given
function reject(r, stack, m){ const e = new Error(m); e.stack = stack; r.on.unhandledrejection({reason:e}); }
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

  // klynge:cfd1e53f (07.12.2026): a promise rejected in a script an iOS app's own browser puts into the page (WebKit names it
  // «user-script:<n>») was caught as the game's own, more than 1800 times on iOS. Every place in user-script (or the browser's own
  // [native code]): left out. One with a place in the game, or with no stack, is still caught.
  r = trap('');
  reject(r, '@user-script:978:1:2214\n@user-script:978:1:2380', 'fra et skript lagt inn i sida');
  t.eq(r.T.q.length, 0, 'en avvist promise fra et skript lagt inn i sida (user-script) fanges ikke');
  r = trap('');
  reject(r, 'send@user-script:978:12:40\npromiseReactionJob@[native code]', 'fra et skript lagt inn i sida');
  t.eq(r.T.q.length, 0, 'det samme med nettleserens egen [native code] i stakken fanges ikke');
  r = trap('');
  reject(r, '@user-script:978:1:2214\ncloudSave@https://detstorebla.no/:41230:9', 'spillets egen');
  t.eq(r.T.q.length, 1, 'en avvist promise med et sted i spillet fanges fortsatt');
  r = trap('');
  reject(r, 'promiseReactionJob@[native code]', 'bare native');
  t.eq(r.T.q.length, 1, 'en avvist promise med bare [native code] i stakken fanges fortsatt');
  r = trap('');
  r.on.unhandledrejection({reason:'en streng'});
  t.eq(r.T.q.length, 1, 'en avvist promise uten stakk fanges fortsatt');
  r = trap(HEAD + 'h@user-script:12:3:55');
  r.console.error('fra et skript lagt inn i sida');
  t.eq(r.T.q.length, 0, 'console.error fra et user-script fanges ikke');
}
