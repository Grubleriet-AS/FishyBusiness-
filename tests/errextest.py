"""The error trap (js/errtrap.js) and a browser extension's own scripts (klynge:9010219f, 09.12.2026): an extension that puts its script
into the page (chrome-extension://, moz-extension://, safari-web-extension://) and lets a promise fall, or throws, is not the game's
fault and is not caught; a rejection or a throw from the game's own page still is, also one with no stack and one where an extension
frame sits on top of the game's own. Prints OK or FEIL."""
from _env import GAME, boot
import asyncio, json
from playwright.async_api import async_playwright


def check(ok, what, extra=''):
    print(('OK  ' if ok else 'FEIL') + ' ' + what + (('  ' + json.dumps(extra, ensure_ascii=False, default=str)[:600]) if extra != '' else ''))


FIRE = """() => {
  const got = []; const T = window.DSB_ERRTRAP, to = T.to;
  T.to = (m, s, st, k) => got.push(m);
  const page = String(location.href).split(/[?#]/)[0];
  function rej(msg, stack){
    const e = new TypeError(msg); if (stack !== undefined) Object.defineProperty(e, 'stack', {value: stack});
    const p = Promise.reject(e); p.catch(() => {});
    dispatchEvent(new PromiseRejectionEvent('unhandledrejection', {promise: p, reason: e}));
  }
  function thr(msg, file, stack){
    const e = new Error(msg); Object.defineProperty(e, 'stack', {value: stack});
    dispatchEvent(new ErrorEvent('error', {message: 'Uncaught Error: ' + msg, filename: file, lineno: 2, colno: 5, error: e}));
  }
  rej('errextest chrome', 'TypeError: errextest chrome\\n    at chrome-extension://dicejkhgnmmcjacnmljbblebljabbpnn/base.js:2:208673');
  rej('errextest moz', 'f@moz-extension://0b1c2d3e-aaaa-bbbb-cccc-111122223333/content.js:4:10\\n@moz-extension://0b1c2d3e-aaaa-bbbb-cccc-111122223333/content.js:9:1\\n');
  rej('errextest safari', 'g@safari-web-extension://ABCDEF/inject.js:1:200');
  thr('errextest throw ext', 'chrome-extension://dicejkhgnmmcjacnmljbblebljabbpnn/base.js', 'Error: errextest throw ext\\n    at chrome-extension://dicejkhgnmmcjacnmljbblebljabbpnn/base.js:2:5');
  rej('errextest game', 'TypeError: errextest game\\n    at sell (' + page + ':4100:12)');
  rej('errextest mixed', 'TypeError: errextest mixed\\n    at chrome-extension://abc/hook.js:1:9\\n    at sell (' + page + ':4100:12)');
  rej('errextest bare', '');
  dispatchEvent(new PromiseRejectionEvent('unhandledrejection', {promise: (() => { const p = Promise.reject('errextest string'); p.catch(() => {}); return p; })(), reason: 'errextest string'}));
  thr('errextest throw game', page, 'Error: errextest throw game\\n    at f (' + page + ':4100:12)');
  T.to = to;
  return got;
}"""


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        ctx = await br.new_context(viewport={'width': 1100, 'height': 800}); pg = await ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)) if 'errextest' not in str(e) else None)
        await boot(pg, GAME)
        got = await pg.evaluate(FIRE)
        ext = [m for m in got if any(w in m for w in ('chrome', 'moz', 'safari', 'throw ext'))]
        check(not ext, "an extension's own rejection or throw (Chrome, Firefox, Safari) is not caught as the game's", got)
        own = ['TypeError: errextest game', 'TypeError: errextest mixed', 'TypeError: errextest bare', 'errextest string', 'Uncaught Error: errextest throw game']
        check(all(o in got for o in own), "the game's own rejections and throws are still caught (with no stack, a bare string, an extension frame on top)", got)
        check(not errs, 'sidefeil', errs)
        await br.close()


asyncio.run(main())
