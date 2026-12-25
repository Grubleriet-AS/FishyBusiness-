// js/errtrap.js (klynge:74be896e, 19.12.2026): the dark-mode extension Dark Reader (on Safari for iOS and the Mac too) redraws the
// page's pictures, the logo's inline SVG among them, and loads each as an image of its own; when one will not load it rejects a promise
// with a bare string, «Unable to load image data:image/svg+xml;base64,…» (src/inject/dynamic-theme/image.ts, urlToImage). The
// promise is the extension's, but with no stack it falls on the page's window and the trap told it as the game's. The game never
// rejects with that text, so it is left out; any other rejection, a string or an Error, is still caught.
// The trap runs here in a function of its own with the browser stubbed, as in errtrapfremmed.test.mjs.
import { readFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const SRC = readFileSync(join(dirname(fileURLToPath(import.meta.url)), '..', '..', 'src', 'js', 'errtrap.js'), 'utf8');

function trap(){
  const noop = () => {}, window = {}, document = {addEventListener:noop, hidden:false}, on = {};
  new Function('window', 'addEventListener', 'document', 'console', 'location', SRC)(window, (k, f) => { on[k] = f; }, document,
    {error:noop, warn:noop}, {href:'https://detstorebla.no/'});
  return {T:window.DSB_ERRTRAP, on};
}
const rej = reason => { const r = trap(); r.on.unhandledrejection({reason}); return r.T.q.length; };

export default function (t){
  t.eq(rej('Unable to load image data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAxMzc2IDE2MjAiIHJvbGU9ImltZyI='), 0,
    'avvisningen fra Dark Reader (en bar streng, «Unable to load image …») fanges ikke');
  t.eq(rej('Unable to load image https://detstorebla.no/data/x.webp'), 0, 'det samme for et bilde med adresse');
  t.eq(rej('noe annet gikk galt'), 1, 'en annen avvisning med en streng fanges fortsatt');
  const e = new Error('Unable to load image data:image/png;base64,AAAA'); e.stack = 'Error: Unable to load image\nload@https://detstorebla.no/:9123:44';
  t.eq(rej(e), 1, 'en Error fra spillet med samme tekst fanges fortsatt');
  t.eq(rej(undefined), 1, 'en avvisning uten grunn fanges fortsatt');
}
